"""Expanding direct forecasts and paired policy replay. See PROTOCOL.md."""

from pathlib import Path
from itertools import product
import json
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from statsmodels.tsa.holtwinters import SimpleExpSmoothing
import shap
from ingest import load

OUT = Path("results")
SEED = 339609
FIRST = pd.Period("2020-01", "M")
LAST = pd.Period("2026-11", "M")
NOW = LAST + 1
LEVELS = ["beans", "meal", "oil"]
FEATURES = [
    "spread",
    "mean3",
    "mean12",
    "change1",
    "change3",
    "vol6",
    *LEVELS,
    "gas",
    "crude",
    "sin",
    "cos",
]


def save(name, rows):
    pd.DataFrame(rows).to_csv(
        OUT / (name + ".csv"), index=False, float_format="%.10f", lineterminator="\n"
    )


def frame(panel, h, lag=1):
    """Index by planning month, not the month whose price we are predicting."""
    d = panel.set_index(pd.PeriodIndex(panel.month, freq="M"))
    x = d[["spread", *LEVELS, "gas", "crude"]].copy()
    for n in (3, 12):
        x[f"mean{n}"] = x.spread.rolling(n).mean()
    for n in (1, 3):
        x[f"change{n}"] = x.spread.diff(n)
    x["vol6"] = x.spread.rolling(6).std()
    x.index = x.index + lag
    angle = 2 * np.pi * (x.index + h).month / 12
    x["sin"], x["cos"] = np.sin(angle), np.cos(angle)
    x = x[FEATURES].dropna()
    # target is metadata only. Use an explicit feature allowlist when fitting.
    x["target"] = x.index + h
    for k in ["spread", *LEVELS]:
        x["y_" + k] = d[k].reindex(x.index + h).to_numpy()
    x["seasonal"] = d.spread.reindex(x.index + h - 12).to_numpy()
    return x


def training(x, origin, lag=1):
    train = x.loc[x.target <= origin - lag]
    assert train.y_spread.notna().all() and train.target.max() <= origin - lag
    return train


def forest(cfg):
    return RandomForestRegressor(
        n_estimators=100,
        min_samples_leaf=cfg["leaf"],
        max_depth=cfg["depth"],
        random_state=SEED,
        n_jobs=1,
    )


def ridge(alpha):
    return make_pipeline(StandardScaler(), Ridge(alpha=alpha))


def tune(x, h):
    scores = []
    for model, grid in [
        ("ridge", [dict(alpha=a) for a in (0.1, 1.0, 10.0, 100.0)]),
        ("ml", [dict(depth=d, leaf=l) for d, l in product([3, 6], [4, 12])]),
    ]:
        for params in grid:
            errs = []
            for yr in range(2013, 2019):
                val = x.loc[str(yr)]
                tr = training(x, val.index[0])
                assert val.target.max() <= FIRST - h - 1
                reg = forest(params) if model == "ml" else ridge(params["alpha"])
                reg.fit(tr[FEATURES], tr.y_spread)
                errs.extend(abs(reg.predict(val[FEATURES]) - val.y_spread))
            scores.append(dict(h=h, model=model, **params, mae=np.mean(errs), n=len(errs)))
    best = {}
    for k in ("ridge", "ml"):
        w = min((s for s in scores if s["model"] == k), key=lambda z: z["mae"])
        best.update({a: b for a, b in w.items() if a in ("alpha", "depth", "leaf")})
    return {**best, "trees": 100}, scores


def fit(train, cfg):
    X = train[FEATURES].to_numpy()
    y = train.y_spread.to_numpy()
    # One common penalty keeps the separate price route comparable with direct ridge.
    return (
        forest(cfg).fit(X, y),
        ridge(cfg["alpha"]).fit(X, y),
        ridge(cfg["alpha"]).fit(X, train[["y_" + k for k in LEVELS]].to_numpy()),
    )


def explain(model, X):
    e = shap.TreeExplainer(model, feature_perturbation="tree_path_dependent")
    vals = e.shap_values(X)
    base = float(np.ravel(e.expected_value)[0])
    np.testing.assert_allclose(base + vals.sum(axis=1), model.predict(X), atol=1e-7)
    return base, vals


def choose(p, threshold=1.40):
    return np.where(np.asarray(p) > threshold, 800000, 600000)


def earn(y, q, cost=1.25, premium=0.15):
    return (y - cost) * q - premium * np.maximum(q - 600000, 0)


def payoff(y, p, cost=1.25, premium=0.15):
    q = choose(p, cost + premium)
    c = earn(y, q, cost, premium)
    best = np.maximum(earn(y, 600000, cost, premium), earn(y, 800000, cost, premium))
    return q, c, best - c


def regime(t):
    return "Gulf" if str(t) >= "2025-01" else ("Transition" if str(t) >= "2021-01" else "Europe")


def bands(past, model, pred):
    residuals = [y - row[model] for y, row in past[-60:]]
    if not residuals:
        return np.nan, np.nan
    return pred + np.quantile(residuals, [0.1, 0.9])


def replay(panel, h, cfg):
    x = frame(panel, h)
    s = panel.set_index(pd.PeriodIndex(panel.month, freq="M")).spread
    forecasts = []
    shaps = []
    mon = []
    components = []
    models = []
    residual_bank = []
    current = None
    # Warm up intervals before the test. Do not release a residual until its target has matured.
    for t in pd.period_range("2013-01", NOW, freq="M"):
        target = t + h
        if target > LAST and t != NOW:
            continue
        past = [(y, ps) for date, y, ps in residual_bank if date <= t - 1]
        known = s.loc[: t - 1]
        f = x.loc[t]
        if current is None or t.month in (1, 4, 7, 10) or target == FIRST or t == NOW:
            tr = training(x, t)
            prev = current
            current = fit(tr, cfg)
            refit = t
        rf, rr, rc = current
        X = f[FEATURES].to_numpy(float).reshape(1, -1)
        ml = rf.predict(X)[0]
        price = rc.predict(X)[0]
        value = 0.00045359237 * np.dot([-60, 44, 11], price)
        base, at = explain(rf, X)
        old = explain(prev[0], X)[1][0] if prev else at[0]
        delta = np.abs(at[0] - old).sum()
        naive = f.spread
        smoothed = (
            SimpleExpSmoothing(known.to_numpy(), initialization_method="estimated").fit().forecast()[0]
        )
        pred = dict(
            naive=naive,
            seasonal=f.seasonal,
            mean3=f.mean3,
            ets=smoothed,
            ridge=rr.predict(X)[0],
            ml=ml,
            components=value,
            rule=0.5 * (naive + f.mean12),
        )
        pred["ensemble"] = np.mean([naive, ml, pred["ridge"]])
        lo, hi = bands(past, "ml", ml)
        errors = [ps["ml"] - y for y, ps in past[-6:]]
        recent_bias = np.mean(errors) if errors else 0.0
        change = any(
            0 <= ((t - 1) - pd.Period(b, "M")).n < 6 for b in ("2007-12", "2021-01", "2025-01")
        )
        flags = dict(
            wide=hi - lo > 2,
            unstable=delta > 0.50,
            relationship=abs(f.change1) > 2 * known.diff().std(),
            extreme=abs(naive - known.mean()) > 2 * known.std(),
            **{"break": change},
            disagreement=abs(ml - naive) > 0.50,
            drift=abs(recent_bias) > 0.50,
        )
        trigger = any(flags.values())
        pred["override"] = naive if trigger else ml
        y = f.y_spread
        residual_bank.append((target, y, pred))
        if target < FIRST:
            continue
        threshold = tr.vol6.quantile(0.75)
        identity = dict(origin=str(t), target=str(target), h=h)
        common = dict(
            flags="|".join(k for k, v in flags.items() if v),
            review=int(trigger),
            volatility="high" if f.vol6 > threshold else "normal",
            regime=regime(target),
        )
        mon.append(
            dict(
                **identity,
                **common,
                instability=delta,
                disagreement=abs(ml - naive),
                threshold=threshold,
                vol=f.vol6,
                train_end=str(tr.target.max()),
                fit=str(refit),
                input_end=str(t - 1),
                recent_bias=recent_bias,
                calibration_n=min(60, len(past)),
                calibration_end=str(residual_bank[len(past) - 1][0]),
            )
        )
        assert len(past) >= 60 and tr.target.max() <= t - 1
        components.append(dict(**identity, **dict(zip(LEVELS, price)), spread=value))
        for k, v, phi, last in zip(FEATURES, X[0], at[0], old):
            shaps.append(
                dict(**identity, feature=k, value=v, phi=phi, previous_phi=last, base=base, pred=ml)
            )
        scale = known.diff(12).abs().mean()
        for name, p in pred.items():
            a, b = bands(past, name, p)
            q, c, loss = payoff(y, p)
            forecasts.append(
                dict(
                    **identity,
                    **common,
                    model=name,
                    pred=p,
                    actual=y,
                    lo=a,
                    hi=b,
                    base=base if name == "ml" else np.nan,
                    action=int(q),
                    contribution=c,
                    regret=loss,
                    error=p - y,
                    reference=naive,
                    scale=scale,
                )
            )
        if t != NOW:
            models.append((t, refit, rf))
    return forecasts, shaps, mon, components, models


def metrics(g):
    e = g.error
    loss = lambda v, a: np.maximum(a * v, (a - 1) * v)
    return dict(
        n=len(g),
        mae=e.abs().mean(),
        rmse=np.sqrt(np.mean(e**2)),
        mase=(e.abs() / g.scale).mean(),
        bias=e.mean(),
        direction=(np.sign(g.pred - g.reference) == np.sign(g.actual - g.reference)).mean(),
        coverage=g.actual.between(g.lo, g.hi).mean(),
        pinball=(loss(g.actual - g.lo, 0.1) + loss(g.actual - g.hi, 0.9)).mean() / 2,
        weighted=(e.abs() * g.action).mean(),
        regret=g.regret.mean(),
        contribution=g.contribution.mean(),
        downside=np.maximum(-g.contribution, 0).mean(),
        negative=(g.contribution < 0).mean(),
    )


def compare(data, L):
    rows = []
    for h, g in data.groupby("h"):
        base = g[g.model == "naive"].sort_values("target")
        n = len(base)
        rng = np.random.default_rng(SEED + h + L)
        start = rng.integers(0, n, (2000, (n + L - 1) // L, 1))
        ix = ((start + np.arange(L)) % n).reshape(2000, -1)[:, :n]
        for k, z in g.groupby("model"):
            z = z.sort_values("target")
            assert list(z.target) == list(base.target)

            def contrast(a, b):
                dif = np.asarray(a) - np.asarray(b)
                return dif.mean(), *np.quantile(dif[ix].mean(axis=1), [0.025, 0.975])

            d, lo, hi = contrast(z.error.abs(), base.error.abs())
            r, rl, rh = contrast(z.regret, base.regret)
            rows.append(
                dict(
                    h=h,
                    model=k,
                    block=L,
                    delta_mae=d,
                    lower=lo,
                    upper=hi,
                    delta_regret=r,
                    r_lower=rl,
                    r_upper=rh,
                )
            )
    return rows


def core(panel, settings=None):
    ledger = []
    attrs = []
    monitor = []
    components = []
    fits = {}
    scores = []
    if settings is None:
        settings = {}
        for h in (1, 3, 6):
            settings[str(h)], grid = tune(frame(panel, h), h)
            scores.extend(grid)
        save("tuning", scores)
        (OUT / "settings.json").write_text(json.dumps(settings, indent=2))
    for h in (1, 3, 6):
        z, a, b, c, m = replay(panel, h, settings[str(h)])
        ledger.extend(z)
        attrs.extend(a)
        monitor.extend(b)
        components.extend(c)
        fits[h] = m
        print("Replayed horizon", h, flush=True)
    for name, items in [
        ("forecasts", ledger),
        ("shap", attrs),
        ("monitor", monitor),
        ("components", components),
    ]:
        save(name, items)
    df = pd.DataFrame(ledger).dropna(subset=["actual"])
    save("metrics", [dict(h=h, model=k, **metrics(g)) for (h, k), g in df.groupby(["h", "model"])])
    for col in ("volatility", "regime"):
        save(
            col,
            [
                dict(h=h, model=k, **{col: v}, **metrics(g))
                for (h, k, v), g in df.groupby(["h", "model", col])
            ],
        )
    save("comparison", compare(df, 12))
    save("block_sensitivity", compare(df, 6) + compare(df, 18))
    return fits, settings


if __name__ == "__main__":
    core(load())
