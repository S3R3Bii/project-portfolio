"""Compare fixed-size review lists. Never save individual records to the repository."""
import argparse
import hashlib
import io
import json
import shutil
import sqlite3
import subprocess
import tempfile
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

HERE = Path(__file__).resolve().parent
URL = "https://archive.ics.uci.edu/static/public/296/diabetes+130-us+hospitals+for+years+1999-2008.zip"
CSV_SHA = "0689e7ec031237dc63031b938805c48377748761a3b26acab621567afa24df97"
UTIL = ["number_inpatient", "number_outpatient", "number_emergency"]
COUNTS = UTIL + ["time_in_hospital", "num_lab_procedures", "num_procedures",
                 "num_medications", "number_diagnoses"]
CATS = ["discharge", "admission", "insulin", "diabetesMed", "med_change"]
BUDGETS = [5, 10, 20, 30]


def cohort(archive):
    if not archive:
        with urllib.request.urlopen(URL, timeout=90) as response:
            archive = io.BytesIO(response.read())
    with zipfile.ZipFile(archive) as z:
        raw = z.read("diabetic_data.csv")
    if hashlib.sha256(raw).hexdigest() != CSV_SHA:
        raise ValueError("Unexpected dataset version. Review before running.")
    cols = COUNTS + ["patient_nbr", "encounter_id", "readmitted", "discharge_disposition_id",
                     "admission_type_id", "insulin", "diabetesMed", "change"]
    df = pd.read_csv(io.BytesIO(raw), usecols=cols, keep_default_na=False)
    assert df.encounter_id.is_unique and df.patient_nbr.notna().all()
    assert set(df.readmitted) == {"<30", ">30", "NO"}
    assert not df.isin(["", "?"]).any().any() and (df[COUNTS] >= 0).all().all()
    with sqlite3.connect(":memory:") as con:
        df.to_sql("encounters", con, index=False)
        result = pd.read_sql_query((HERE / "cohort.sql").read_text(), con)
    home = df[df.discharge_disposition_id.isin([1, 6, 8])]
    reference = home.sort_values("encounter_id").drop_duplicates("patient_nbr").set_index("patient_nbr")
    assert result.patient_nbr.is_unique and len(result) == len(reference)
    ref = reference.loc[result.patient_nbr].reset_index()
    assert result[COUNTS].equals(ref[COUNTS])
    assert np.array_equal(result.early_return, (ref.readmitted == "<30").astype(int))
    return result, {"source_rows": len(df), "home_rows": len(home), "unique_people": len(result)}


def logistic(counts, categories):
    numeric = make_pipeline(FunctionTransformer(np.log1p), StandardScaler())
    features = ColumnTransformer([("counts", numeric, counts),
                                  ("labels", OneHotEncoder(handle_unknown="ignore"), categories)])
    return make_pipeline(features, LogisticRegression(C=1, solver="lbfgs", max_iter=1000, tol=1e-8))


def evaluate(d, flow, output, rscript):
    train, test = train_test_split(d, test_size=0.25, stratify=d.early_return, random_state=2703)
    assert set(train.patient_nbr).isdisjoint(test.patient_nbr)
    y = test.early_return.to_numpy()
    n = len(y)
    def predict(names, groups):
        model = logistic(names, groups)
        model.fit(train[names + groups], train.early_return)
        assert model[-1].n_iter_[0] < model[-1].max_iter
        return model.predict_proba(test[names + groups])[:, 1]
    scores = dict(prior=test.number_inpatient.to_numpy(), util=predict(UTIL, []),
                  model=predict(COUNTS, CATS))
    tie = np.random.default_rng(813).permutation(n)
    orders = {name: np.lexsort((tie, -score)) for name, score in scores.items()}
    metrics = {}
    for name, score in scores.items():
        metrics[name] = dict(auc=roc_auc_score(y, score), ap=average_precision_score(y, score))
        if name != "prior":
            metrics[name]["brier"] = brier_score_loss(y, score)
            metrics[name]["mean_prediction"] = float(score.mean())
    metrics["constant_brier"] = brier_score_loss(y, np.full(n, train.early_return.mean()))
    flow.update(train=len(train), train_events=int(train.early_return.sum()),
                test=n, test_events=int(y.sum()))
    rows = []
    for pct in BUDGETS:
        k = n * pct // 100
        counts = {name: int(y[idx[:k]].sum()) for name, idx in orders.items()}
        rows.append(dict(percent=pct, k=k, **counts))
    k = n // 10
    prior, util, model = (set(orders[key][:k]) for key in ("prior", "util", "model"))
    overlap = dict(shared=len(prior & model), model_only_positives=int(y[list(model - prior)].sum()),
                   prior_only_positives=int(y[list(prior - model)].sum()))
    # Resample held-out patients in pairs across methods. Refill each ranking
    # to exactly k slots, including partial copies of the last patient.
    def ranked_hits(order, weights):
        w = weights[order]
        c = w.cumsum()
        stop = int(np.searchsorted(c, k))
        return w[:stop+1] @ y[order[:stop+1]] - (c[stop] - k) * y[order[stop]]
    rng = np.random.default_rng(7402)
    boots = []
    for _ in range(2000):
        w = np.bincount(rng.integers(0, n, n), minlength=n)
        boots.append([ranked_hits(order, w) for order in orders.values()])
    m = np.asarray(boots)
    def interval(diff):
        return np.percentile(diff / k * 100, [2.5, 97.5]).tolist()
    ci = {"model_minus_prior_pp": interval(m[:, 2]-m[:, 0]),
          "model_minus_util_pp": interval(m[:, 2]-m[:, 1])}
    # Quantify the dependence of the primary comparator on the tie lottery.
    cutoff = scores["prior"][orders["prior"][k-1]]
    above = scores["prior"] > cutoff
    equal = scores["prior"] == cutoff
    tied = dict(cutoff=int(cutoff), slots=int(k-above.sum()), tied=int(equal.sum()),
                above_events=int(y[above].sum()), tied_events=int(y[equal].sum()),
                expected_events=float(y[above].sum()+(k-above.sum())*y[equal].mean()))
    p = scores["model"]
    groups = np.array_split(orders["model"][::-1], 10)
    calibration = [dict(decile=i+1, n=len(ix), predicted=float(p[ix].mean()),
                        observed=float(y[ix].mean())) for i, ix in enumerate(groups)]
    queue = dict(n=n, positives=int(y.sum()), rows=rows)
    data = dict(cohort=flow, queue=queue, metrics=metrics, overlap=overlap,
                precision_difference_95=ci, ties=tied, calibration=calibration)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        pd.DataFrame(dict(y=y, tie=tie, prior=scores["prior"], util=scores["util"],
                          prob=p)).to_csv(tmp/"scores.csv", index=False)
        pd.DataFrame(rows).assign(n=n, positives=y.sum(), auc=metrics["model"]["auc"],
                                  brier=metrics["model"]["brier"]).to_csv(tmp/"check.csv", index=False)
        if rscript:
            subprocess.run([rscript, "--vanilla", HERE/"validate.R", tmp/"scores.csv",
                            tmp/"check.csv"], check=True)
        else:
            print("R cross-check skipped. Use --rscript for the independent metric check.")
    output.mkdir(parents=True, exist_ok=True)
    (output/"results.json").write_text(json.dumps(data, indent=2)+"\n", encoding="utf8")
    pd.DataFrame(rows).to_csv(output/"queues.csv", index=False, lineterminator="\n")
    print(json.dumps({key: val for key, val in data.items() if key != "calibration"}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, help="Optional original UCI zip outside this project")
    parser.add_argument("--rscript", default=shutil.which("Rscript"))
    parser.add_argument("--output", type=Path, default=HERE/"results")
    args = parser.parse_args()
    frame, flow = cohort(args.input)
    evaluate(frame, flow, args.output, args.rscript)
