"""Matched-prefix solver switch and restart policies.

The original solver option dictionaries, objective and ledger stay unchanged.
Each call to core.local creates a new SciPy minimizer; Powell directions are
therefore reinitialized at the handoff instead of carried from stage one.
"""
import numpy as np
import core_bbob13 as core


POLICIES = ("powell", "lbfgsb_fd", "powell_to_lbfgsb", "powell_restart")


def optimize(policy, objective, ledger):
    if policy in ("powell", "lbfgsb_fd"):
        return core.optimize(policy, objective, ledger, 20261004), None
    if policy not in POLICIES or ledger.budget % 2:
        raise ValueError("Unknown policy or nonintegral equal-stage ceiling")
    half = ledger.budget // 2
    start = np.array(objective.start, copy=True)
    ledger.stage = "powell_stage1"
    ledger(start)
    reasons = []
    try:
        result = core.local("Powell", core.bounded_stage(ledger, half - 1, "powell_stage1"), start)
        reasons.append(str(result.message))
    except core.BudgetExhausted:
        reasons.append("powell_stage1 quota")
    handoff = {
        "calls": ledger.calls,
        "value": float(ledger.best),
        "vector": ledger.best_x.tolist(),
        "first_stage_ceiling": half,
        "second_stage_ceiling": half,
    }
    second_method = "L-BFGS-B" if policy == "powell_to_lbfgsb" else "Powell"
    label = "lbfgsb_stage2" if policy == "powell_to_lbfgsb" else "powell_stage2"
    # Always grant only the second half, even when the first solver stops early.
    # Passing just the best vector deliberately carries no Powell direction state.
    try:
        result = core.local(second_method, core.bounded_stage(ledger, half, label), ledger.best_x.copy())
        reasons.append(str(result.message))
    except core.BudgetExhausted:
        reasons.append(label + " quota")
    record = ledger.record()
    record.update(
        stopping={"reasons": reasons},
        target_auc=sum(0.0 if hit is None else (ledger.budget - hit + 1) / ledger.budget
                       for hit in ledger.hit.values()) / len(core.TARGETS),
        metadata=objective.metadata,
    )
    return record, handoff
