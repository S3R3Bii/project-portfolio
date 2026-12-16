"""Rebuild from a cryptographically pinned release or validate the compact snapshot."""

from pathlib import Path
import argparse, json, hashlib
from datetime import datetime, timezone
import pandas as pd
import numpy as np
import duckdb
import requests

D = Path("data")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def manifest():
    return json.loads((D / "manifest.json").read_text())


def validate(panel):
    if panel.month.duplicated().any():
        raise ValueError("Duplicate month")
    if panel.month.tolist() != list(pd.period_range("1999-01", "2026-11", freq="M").astype(str)):
        raise ValueError("Unexpected dates or stale release")
    v = panel[["beans", "meal", "oil", "gas", "crude"]].to_numpy(float)
    if not np.isfinite(v).all() or v.min() <= 0:
        raise ValueError("Missing or nonpositive price")
    np.testing.assert_allclose(
        panel.spread, 0.00045359237 * (44 * panel.meal + 11 * panel.oil - 60 * panel.beans), atol=1e-8
    )


def extract(path):
    if digest(path) != manifest()["sha256"]:
        raise ValueError("Workbook revision changed. Review and rebase separately.")
    raw = pd.read_excel(path, sheet_name="Monthly Prices", header=None, dtype=object)
    if raw.iloc[3, 0] != "Updated on December 02, 2026":
        raise ValueError("Release date changed")
    cols = [0, 24, 26, 25, 7, 1]
    if raw.iloc[4, cols[1:]].tolist() != [
        "Soybeans",
        "Soybean meal",
        "Soybean oil",
        "Natural gas, US",
        "Crude oil, average",
    ]:
        raise ValueError("Series moved")
    if raw.iloc[5, cols[1:]].tolist() != ["($/mt)"] * 3 + ["($/mmbtu)", "($/bbl)"]:
        raise ValueError("Units changed")
    obs = raw.iloc[6:, cols].copy()
    obs.columns = ["period", "beans", "meal", "oil", "gas", "crude"]
    obs = obs[obs.period >= "1999M01"]
    for k in obs.columns[1:]:
        obs[k] = pd.to_numeric(obs[k], errors="raise")
    with duckdb.connect() as db:
        db.register("monthly_quotes", obs)
        df = db.sql(Path("transform.sql").read_text()).df()
    validate(df)
    return df


def july_alternative(panel):
    """Read a provider-disclosed alternative directly from the pinned workbook."""
    path = Path(".local/worldbank.xlsx")
    if not path.is_file() or digest(path) != manifest()["sha256"]:
        raise ValueError("Run python run.py refresh --core-only to fetch the pinned source")
    sheet = pd.read_excel(path, sheet_name="Mismatch Details", header=3)
    names = ["Soybeans", "Soybean meal", "Soybean oil"]
    july = sheet.loc[sheet.Period.eq("2026M07") & sheet.Commodity.isin(names)]
    if len(july) != 3 or july.Commodity.duplicated().any():
        raise ValueError("Expected three distinct July comparator rows")
    rows = july.set_index("Commodity").loc[names]
    observed = panel.loc[panel.month.eq("2026-07"), ["beans", "meal", "oil"]].iloc[0]
    np.testing.assert_allclose(rows["Current Display"].astype(float), observed)
    b, m, o = rows["Uploaded Display"].astype(float)
    if min(b, m, o) <= 0 or not np.isfinite([b, m, o]).all():
        raise ValueError("Invalid July comparator")
    return [b, m, o, 0.00045359237 * (44 * m + 11 * o - 60 * b)]


def load():
    path = D / "prices.csv"
    if digest(path) != manifest()["panel_sha256"]:
        raise ValueError("Panel failed SHA-256")
    df = pd.read_csv(path)
    validate(df)
    return df


def audit(df):
    changes = df.set_index("month").drop(columns="spread").apply(np.log).diff()
    med = changes.median()
    score = (changes - med) / ((changes - med).abs().median() * 1.4826)
    check = score.stack().rename("robust_z").reset_index()
    check = check[check.robust_z.abs() >= 4].rename(columns={"level_1": "series"})
    check["treatment"] = "Retained as reported. Check against pinned workbook, no winsorization."
    check.to_csv("results/outliers.csv", index=False, float_format="%.6f", lineterminator="\n")
    return dict(
        rows=len(df),
        missing=int(df.isna().sum().sum()),
        duplicates=int(df.month.duplicated().sum()),
        flagged=len(check),
        start=df.month.iloc[0],
        last=df.month.iloc[-1],
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--download", action="store_true")
    args = ap.parse_args()
    if args.download:
        path = Path(".local/worldbank.xlsx")
        path.parent.mkdir(exist_ok=True)
        r = requests.get(manifest()["url"], timeout=60)
        r.raise_for_status()
        check = hashlib.sha256(r.content).hexdigest()
        receipt = dict(
            downloaded=datetime.now(timezone.utc).isoformat(),
            modified=r.headers.get("Last-Modified"),
            sha256=check,
        )
        with open(".local/downloads.jsonl", "a") as f:
            print(json.dumps(receipt), file=f)
        if check != manifest()["sha256"]:
            raise ValueError("Provider changed bytes. The pinned release is required for this study.")
        path.write_bytes(r.content)
        proposed = extract(path).to_csv(index=False, float_format="%.12f", lineterminator="\n").encode()
        if hashlib.sha256(proposed).hexdigest() != manifest()["panel_sha256"]:
            raise ValueError("Snapshot differs")
        (D / "prices.csv").write_bytes(proposed)
    panel = load()
    july_alternative(panel)
    print(audit(panel))
