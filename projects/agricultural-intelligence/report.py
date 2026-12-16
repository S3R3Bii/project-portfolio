"""Produce a bounded controller note from named result fields. Fail on any edit."""

import json
from pathlib import Path
import pandas as pd
import numpy as np
import ingest


def brief(study, h):
    def pick(table, model):
        return next(x for x in study[table] if x["h"] == h and x.get("model") == model)

    future = [r for r in study["forecasts"] if r["h"] == h and r["actual"] is None]
    x = next(r for r in future if r["model"] == "ml")
    m = pick("metrics", "ml")
    c = pick("comparison", "ml")
    prior = next(r for r in future if r["model"] == "naive")
    fs = [r for r in study["shap"] if r["h"] == h and r["origin"] == x["origin"]]
    leader = max(fs, key=lambda r: abs(r["phi"]))
    numbers = [x["pred"], x["lo"], x["hi"], m["coverage"], c["upper"], c["r_upper"], leader["phi"]]
    if not np.isfinite(numbers).all() or x["lo"] >= x["hi"] or not 0 <= m["coverage"] <= 1:
        raise ValueError("Invalid evidence")
    if not np.isclose(x["base"] + sum(a["phi"] for a in fs), x["pred"], atol=1e-6):
        raise ValueError("SHAP mismatch")
    decision = (
        "Consider a controlled pilot."
        if c["upper"] < 0 and c["r_upper"] < 0
        else "Keep the last spread as the benchmark."
    )
    labels = dict(
        spread="last spread",
        mean3="three-month mean",
        mean12="annual mean",
        change1="monthly change",
        change3="quarterly change",
        vol6="recent volatility",
        beans="soybean price",
        meal="meal price",
        oil="oil price",
        gas="US gas price",
        crude="crude price",
        sin="calendar sine",
        cos="calendar cosine",
    )
    text = (
        f"For {x['target']}, the forest estimates a gross spread of {x['pred']:.2f} USD/bu, "
        f"{x['pred']-prior['pred']:+.2f} versus the last observation. The {labels[leader['feature']]} contributes "
        f"{leader['phi']:+.2f} USD/bu relative to the forest baseline. This attribution does not establish cause. "
        f"The nominal 80% range is {x['lo']:.2f} to {x['hi']:.2f} USD/bu. Historical coverage was {m['coverage']:.0%}. "
        f"{decision} Confirm local basis, yield and the extra shift cost before acting."
    )
    return dict(h=h, summary=text, sources=["forecasts", "metrics", "comparison", "shap"])


def verify(study, notes):
    if notes != [brief(study, h) for h in (1, 3, 6)]:
        raise ValueError("Report deviates from verified template or inputs")
    return True


def records(frame):
    return json.loads(frame.to_json(orient="records", double_precision=12))


def package():
    prices = ingest.load()
    study = dict(
        prices=records(prices),
        metadata={
            **ingest.manifest(),
            **ingest.audit(prices),
            "n": len(prices),
            "settings": json.loads(Path("results/settings.json").read_text()),
        },
    )
    for name in ("forecasts", "monitor", "comparison", "metrics", "components", "drivers", "shap"):
        df = pd.read_csv("results/" + name + ".csv")
        if "flags" in df:
            df["flags"] = df["flags"].fillna("")
        study[name] = records(df)
    study["finance"] = json.loads(Path("results/finance.json").read_text())
    notes = [brief(study, h) for h in (1, 3, 6)]
    verify(study, notes)
    study["report"] = notes
    Path("results/briefs.json").write_text(json.dumps(notes, indent=2))
    Path("app/data.js").write_text(
        "window.STUDY = " + json.dumps(study, separators=(",", ":"), allow_nan=False) + ";\n",
        encoding="utf-8",
    )
    return study


if __name__ == "__main__":
    package()
