"""Execute and summarize the prospectively frozen matched-prefix experiment.

Fresh workers charge every objective call, including both separately executed
Powell prefixes. Summary generation uses saved values and never an objective.
"""
from pathlib import Path
from fractions import Fraction
import argparse
import csv
import datetime
import hashlib
import importlib.metadata
import json
import os
import subprocess
import sys
import time

BASE = Path(__file__).resolve().parent
POLICIES = ("powell", "lbfgsb_fd", "powell_to_lbfgsb", "powell_restart")
THREAD_ENV = ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS")


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, value):
    Path(path).write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def prefix_bytes(path):
    return b"".join(line for line in Path(path).read_bytes().splitlines(keepends=True)
                    if json.loads(line)["stage"] == "powell_stage1")


def area(record):
    budget = record["job"]["budget"]
    hits = record["result"]["target_first_hits"]
    if len(hits) != 11:
        raise ValueError("The frozen score has eleven targets")
    return sum((Fraction(budget - h + 1, budget) if h is not None else Fraction()) for h in hits.values()) / 11


def endpoint_metrics(record):
    result = record["result"]
    initial_gap = result["initial_value"] - result["fopt"]
    final_gap = max(0.0, result["best_value"] - result["fopt"])
    handoff = record["handoff"]
    handoff_gap = max(0.0, handoff["value"] - result["fopt"]) if handoff else None
    return {
        "initial_gap": initial_gap,
        "final_gap": final_gap,
        "final_relative_gap": final_gap / initial_gap if initial_gap > 0 else None,
        "handoff_gap": handoff_gap,
        "second_stage_absolute_improvement": handoff_gap - final_gap if handoff else None,
        "second_stage_new_target_hits": sum(h is not None and h > handoff["calls"] for h in result["target_first_hits"].values()) if handoff else None,
        "targets_reached": sum(h is not None for h in result["target_first_hits"].values()),
    }


def worker(job, output):
    started = time.monotonic()
    sys.path.insert(0, str(BASE / "source"))
    sys.path.insert(0, str(BASE))
    import core_bbob13 as core
    import budget_adapter as adapter
    import inspect_blas_threads
    import mechanism_policy
    pools = inspect_blas_threads.inspect()
    if len(pools["libraries"]) != 2 or any(p["configured_threads"] != 1 for p in pools["libraries"]):
        raise RuntimeError("Native thread-pool check failed")

    class FreshObjective(adapter.CapturedObjective):
        def __call__(self, x):
            if time.monotonic() - started > 118:
                raise RuntimeError("Worker execution ceiling reached")
            exact = core.np.asarray(x, dtype="<f8").copy(order="C")
            value = self.original(x)
            self.last_value = value
            self.last_x = exact.tolist()
            self.last_input_sha256 = hashlib.sha256(exact.tobytes(order="C")).hexdigest()
            return value

    objective = core.Objective(job["dimension"], "bbob-f" + str(job["function"]), job["instance"])
    captured = FreshObjective(objective)
    ledger = adapter.TraceLedger(captured, job["budget"], output / "objective_trace.jsonl", checkpoint=None)
    try:
        result, handoff = mechanism_policy.optimize(job["policy"], captured, ledger)
        ledger.close_trace()
        if result["admitted_objective_calls"] != result["completed_objective_calls"] or result["failed_objective_calls"] or result["pending_objective_calls"]:
            raise RuntimeError("Incomplete objective-call partition")
        if captured.native_evaluations != result["completed_objective_calls"]:
            raise RuntimeError("Native objective count mismatch")
        if result["completed_objective_calls"] > job["budget"]:
            raise RuntimeError("Global quota exceeded")
        raw = (output / "objective_trace.jsonl").read_bytes()
        prefix = prefix_bytes(output / "objective_trace.jsonl")
        if handoff:
            if len(prefix.splitlines()) != handoff["calls"]:
                raise RuntimeError("Prefix call count mismatch")
            counts = result["stage_admissions"]
            if any(count > job["budget"] // 2 for count in counts.values()):
                raise RuntimeError("Stage ceiling exceeded")
        record = {
            "schema": "matched-prefix-worker-1", "job": job, "status": "completed",
            "result": result, "handoff": handoff, "metadata": objective.metadata,
            "best_vector": ledger.best_x.tolist(), "last_vector": captured.last_x,
            "native_evaluations": captured.native_evaluations,
            "trace_sha256": hashlib.sha256(raw).hexdigest(),
            "first_stage_trace_sha256": hashlib.sha256(prefix).hexdigest() if handoff else None,
            "worker_elapsed_seconds": time.monotonic() - started,
            "objective_retries": 0, "checkpoint_persistence": False,
            "blas_threads": {"libraries": pools["libraries"]},
        }
        record["metrics"] = endpoint_metrics(record)
        record["area_exact"] = str(area(record))
        write(output / "worker_result.json", record)
    finally:
        ledger.close_trace()
        objective.close()


def csv_write(path, rows):
    with Path(path).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def summarize(records, output):
    indexed = {(r["job"]["dimension"], r["job"]["budget_per_dimension"], r["job"]["function"], r["job"]["instance"], r["job"]["policy"]): r for r in records}
    if len(indexed) != 480:
        raise RuntimeError("A complete summary requires all 480 unique jobs")
    runs = []
    for record in records:
        job = record["job"]
        runs.append(dict(job, area_exact=str(area(record)), **endpoint_metrics(record),
                         consumed_objective_calls=record["result"]["completed_objective_calls"],
                         ABNORMAL=any("ABNORMAL" in s for s in record["result"]["stopping"]["reasons"]),
                         termination_reasons=" | ".join(record["result"]["stopping"]["reasons"])))
    pairs = []
    for dimension in (5, 10, 20):
        for multiplier in (50, 100):
            for function in (2, 7, 8, 15):
                for instance in range(118, 123):
                    row = {p: indexed[(dimension, multiplier, function, instance, p)] for p in POLICIES}
                    switch, restart = row["powell_to_lbfgsb"], row["powell_restart"]
                    matched = switch["first_stage_trace_sha256"] == restart["first_stage_trace_sha256"] and switch["handoff"] == restart["handoff"]
                    if not matched:
                        raise RuntimeError("The controlled comparison requires exactly matched prefixes and handoffs")
                    scores = {p: area(r) for p, r in row.items()}
                    sm, rm = endpoint_metrics(switch), endpoint_metrics(restart)
                    pairs.append({"dimension": dimension, "budget_per_dimension": multiplier,
                                  "budget": dimension * multiplier, "function": function, "instance": instance,
                                  "switch_minus_restart_area_exact": str(scores["powell_to_lbfgsb"] - scores["powell_restart"]),
                                  "switch_minus_powell_area_exact": str(scores["powell_to_lbfgsb"] - scores["powell"]),
                                  "switch_minus_lbfgsb_area_exact": str(scores["powell_to_lbfgsb"] - scores["lbfgsb_fd"]),
                                  "switch_strict_win_over_both_parents": scores["powell_to_lbfgsb"] > max(scores["powell"], scores["lbfgsb_fd"]),
                                  "restart_strict_win_over_both_parents": scores["powell_restart"] > max(scores["powell"], scores["lbfgsb_fd"]),
                                  "prefix_calls_each": switch["handoff"]["calls"], "prefix_match": matched,
                                  "switch_final_relative_gap": sm["final_relative_gap"], "restart_final_relative_gap": rm["final_relative_gap"],
                                  "switch_second_stage_absolute_improvement": sm["second_stage_absolute_improvement"],
                                  "restart_second_stage_absolute_improvement": rm["second_stage_absolute_improvement"],
                                  "switch_second_stage_new_target_hits": sm["second_stage_new_target_hits"],
                                  "restart_second_stage_new_target_hits": rm["second_stage_new_target_hits"]})

    def group(rows, dimension=None, multiplier=None, function=None):
        selected = [r for r in rows if (dimension is None or r["dimension"] == dimension) and (multiplier is None or r["budget_per_dimension"] == multiplier) and (function is None or r["function"] == function)]
        contrasts = [Fraction(r["switch_minus_restart_area_exact"]) for r in selected]
        return {"dimension": dimension, "budget_per_dimension": multiplier,
                "function": function, "paired_problems": len(selected),
                "mean_switch_minus_restart_area_exact": str(sum(contrasts) / len(contrasts)),
                "switch_higher": sum(x > 0 for x in contrasts), "tie": sum(x == 0 for x in contrasts),
                "restart_higher": sum(x < 0 for x in contrasts),
                "switch_strict_wins_over_both_parents": sum(r["switch_strict_win_over_both_parents"] for r in selected),
                "restart_strict_wins_over_both_parents": sum(r["restart_strict_win_over_both_parents"] for r in selected)}

    strata = [group(pairs, d, b) for d in (5, 10, 20) for b in (50, 100)]
    function_strata = [group(pairs, d, b, f) for d in (5, 10, 20) for b in (50, 100) for f in (2, 7, 8, 15)]
    policy_totals = {}
    for policy in POLICIES:
        chosen = [r for r in runs if r["policy"] == policy]
        reasons = {}
        for record in records:
            if record["job"]["policy"] == policy:
                for reason in record["result"]["stopping"]["reasons"]:
                    reasons[reason] = reasons.get(reason, 0) + 1
        policy_totals[policy] = {"runs": len(chosen), "consumed_objective_calls": sum(r["consumed_objective_calls"] for r in chosen),
                                 "ABNORMAL_runs": sum(r["ABNORMAL"] for r in chosen),
                                 "undefined_relative_gap_runs": sum(r["final_relative_gap"] is None for r in chosen),
                                 "termination_reason_occurrences": reasons}
    summary = {"schema": "matched-prefix-summary-1", "status": "completed", "fresh_runs": len(records),
               "fresh_objective_calls": sum(r["consumed_objective_calls"] for r in runs),
               "matched_prefix_pairs": 120, "dimension_budget_strata": strata,
               "function_dimension_budget_strata": function_strata,
               "balanced_descriptive_overall": group(pairs), "policy_totals": policy_totals,
               "relative_gap_definition": "max(0,best-fopt)/(initial-fopt) if initial-fopt>0; otherwise null",
               "scope": "finite prospectively frozen mechanism panel; all strata reported; no confidence intervals or population inference"}
    write(output / "SUMMARY.json", summary)
    csv_write(output / "run_metrics.csv", runs)
    csv_write(output / "paired_contrasts.csv", pairs)
    csv_write(output / "dimension_budget_summary.csv", strata)
    csv_write(output / "function_dimension_budget_summary.csv", function_strata)
    return summary


def run(frozen_hash):
    freeze_path = BASE / "PREEXECUTION_FREEZE.json"
    if digest(freeze_path) != frozen_hash:
        raise RuntimeError("Specify the reviewed freeze hash")
    freeze = json.loads(freeze_path.read_text())
    for name, expected in freeze["files"].items():
        if digest(BASE / name) != expected:
            raise RuntimeError("Frozen input changed: " + name)
    if sys.version_info[:3] != (3, 11, 9):
        raise RuntimeError("Validated CPython 3.11.9 required")
    dependencies = {name: importlib.metadata.version(name) for name in freeze["dependencies"]}
    if dependencies != freeze["dependencies"]:
        raise RuntimeError("Frozen dependency version mismatch")
    jobs = json.loads((BASE / "jobs.json").read_text())["runs"]
    if len(jobs) != 480 or sum(j["budget"] for j in jobs) != 420000:
        raise RuntimeError("Frozen grid size or maximum allowance mismatch")
    output = BASE / "execution"
    output.mkdir(exist_ok=False)
    write(output / "EXECUTION_START.json", {"timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
          "freeze_sha256": frozen_hash, "python_version": sys.version.split()[0],
          "python_executable_sha256": digest(sys.executable), "dependencies": dependencies,
          "new_objective_calls_before_start": 0, "driver_sha256": digest(__file__)})
    started = time.monotonic()
    environment = dict(os.environ)
    environment.pop("PYTHONPATH", None)
    environment["PYTHONNOUSERSITE"] = "1"
    for name in THREAD_ENV:
        environment[name] = "1"
    records = []
    prefix_checks = []
    try:
        for index, job in enumerate(jobs, 1):
            remaining = 2700 - (time.monotonic() - started)
            if remaining <= 0:
                raise RuntimeError("The 45-minute complete-panel execution ceiling was reached")
            destination = output / job["run_id"]
            destination.mkdir()
            write(destination / "job.json", job)
            child = subprocess.run([sys.executable, "-I", "-B", str(BASE / "mechanism.py"), "worker",
                                    "--job", str(destination / "job.json"), "--output", str(destination)],
                                   env=environment, timeout=min(120, remaining), capture_output=True, text=True)
            if child.returncode:
                private = BASE.parent / "private"
                private.mkdir(exist_ok=True)
                (private / (job["run_id"] + "_stderr.txt")).write_text(child.stderr, encoding="utf-8")
                raise RuntimeError("Scientific worker failed; private diagnostic retained")
            record = json.loads((destination / "worker_result.json").read_text())
            records.append(record)
            if job["policy"] == "powell_restart":
                switch = records[-2]
                assert switch["job"]["policy"] == "powell_to_lbfgsb"
                bytes_equal = prefix_bytes(output / switch["job"]["run_id"] / "objective_trace.jsonl") == prefix_bytes(destination / "objective_trace.jsonl")
                starts_equal = all(r["metadata"] == record["metadata"] for r in records[-4:])
                exact = bytes_equal and switch["handoff"] == record["handoff"] and starts_equal
                prefix_checks.append({"switch": switch["job"]["run_id"], "restart": job["run_id"],
                                      "prefix_bytes_equal": bytes_equal, "all_four_starts_and_metadata_equal": starts_equal,
                                      "exact_prefix_and_handoff": exact})
                write(output / "PREFIX_COMPARISONS.json", prefix_checks)
                if not exact:
                    raise RuntimeError("Matched-prefix scientific requirement failed")
            progress = {"completed_jobs": index, "planned_jobs": 480,
                        "consumed_objective_calls": sum(r["result"]["completed_objective_calls"] for r in records),
                        "elapsed_seconds": time.monotonic() - started}
            write(output / "PROGRESS.json", progress)
            if index % 20 == 0:
                print(json.dumps(progress), flush=True)
        summary = summarize(records, output)
        write(output / "COMPLETE.json", {"status": "ALL_480_JOBS_COMPLETED", "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
              "fresh_objective_calls": summary["fresh_objective_calls"], "matched_prefix_pairs": len(prefix_checks),
              "elapsed_seconds": time.monotonic() - started, "scientific_retries": 0, "freeze_sha256": frozen_hash})
        print(json.dumps({"status": "completed", "runs": len(records), "calls": summary["fresh_objective_calls"], "primary": summary["dimension_budget_strata"]}), flush=True)
    except Exception as error:
        write(output / "FAILED_EXECUTION.json", {"status": "INCOMPLETE", "error_type": type(error).__name__,
              "error": "Scientific execution or frozen-control check failed; see retained private diagnostic and completed records.",
              "completed_jobs": len(records), "scientific_retries": 0,
              "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat()})
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("run", "worker", "summarize"))
    parser.add_argument("--frozen-hash")
    parser.add_argument("--job", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.mode == "worker":
        worker(json.loads(args.job.read_text()), args.output)
    elif args.mode == "summarize":
        output = BASE / "execution"
        summarize([json.loads(path.read_text()) for path in sorted(output.glob("*/worker_result.json"))], output)
    else:
        run(args.frozen_hash)
