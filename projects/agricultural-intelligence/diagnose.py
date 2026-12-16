"""Secondary analyses. The locked forecast ledger is never rewritten here."""

import json
import numpy as np
import pandas as pd
from statsmodels.stats.diagnostic import acorr_ljungbox
from joblib import Parallel, delayed
from ingest import july_alternative
from forecast import (
    FEATURES,
    SEED,
    OUT,
    NOW,
    FIRST,
    frame,
    training,
    forest,
    load,
    payoff,
    save,
    LEVELS,
    LAST,
)


def read(k):
    return pd.read_csv(OUT / (k + ".csv"))


def score(y, p):
    _, c, r = payoff(y, p)
    return dict(mae=np.mean(abs(y - p)), regret=r.mean(), contribution=c.mean())


def effects(X, model, h):
    # ALE uses local intervals to limit extrapolation. PDP varies an entire column,
    # a deliberate diagnostic of unsupported combinations for correlated prices.
    rows = []
    for j, feature in enumerate(FEATURES):
        edges = np.unique(np.quantile(X[:, j], np.linspace(0, 1, 11)))
        groups = np.searchsorted(edges[1:-1], X[:, j], side="right")
        work = []
        for b, (left, right) in enumerate(zip(edges, edges[1:])):
            sub = X[groups == b].copy()
            if not len(sub):
                continue
            sub[:, j] = left
            low = model.predict(sub)
            sub[:, j] = right
            delta = (model.predict(sub) - low).mean()
            grid = X.copy()
            grid[:, j] = (right + left) / 2
            work.append([grid[0, j], delta, model.predict(grid).mean(), len(sub)])
        a = np.array(work)
        curve = a[:, 1].cumsum() - 0.5 * a[:, 1]
        curve -= np.average(curve, weights=a[:, 3])
        for (value, _, pdp, n), ale in zip(a, curve):
            rows.append(dict(h=h, feature=feature, value=value, n=int(n), ale=ale, pdp=pdp))
    return rows


def predictions(d, h, cfg, dates, lag=1, drop=None, component=False):
    x = frame(d, h, lag)
    cols = [k for k in FEATURES if k != drop]
    ys = ["y_" + k for k in LEVELS] if component else "y_spread"
    out = []
    for refit, g in dates.groupby("fit", sort=True):
        tr = training(x, pd.Period(refit, "M"), lag)
        train = tr[cols].to_numpy()
        xx = x.loc[pd.PeriodIndex(g.origin, freq="M"), cols].to_numpy()
        y = tr[ys].to_numpy()
        if component:
            pp = (
                np.column_stack([forest(cfg).fit(train, y[:, i]).predict(xx) for i in range(3)])
                @ np.array([-60, 44, 11])
                * 0.00045359237
            )
        else:
            pp = forest(cfg).fit(train, y).predict(xx)
        out.extend(pp)
    return np.array(out)


def challenge(d, h, cfg):
    x = frame(d, h)
    z = read("forecasts").query("h==@h and model=='ml' and actual==actual").copy()
    mon = read("monitor").query("h==@h and origin!='2026-12'").copy()
    assert z.origin.tolist() == mon.origin.tolist()
    a = read("shap").query("h==@h and origin!='2026-12'")
    y = z.actual.to_numpy()
    base = z.pred.to_numpy()
    X = x.loc[pd.PeriodIndex(z.origin, freq="M"), FEATURES].to_numpy()
    # Shift whole columns cyclically across test cases. This only diagnoses dependence
    # after scoring, never enters an operational feature or a decision rule.
    rng = np.random.default_rng(SEED + h)
    shifts = rng.choice(np.arange(1, len(z)), 20, replace=False)
    reps = [X]
    for col in range(len(FEATURES)):
        for offset in shifts:
            rep = X.copy()
            rep[:, col] = np.roll(X[:, col], offset)
            reps.append(rep)
    cube = np.array(reps)
    predicted = np.zeros(cube.shape[:2])
    first_model = None
    for when, idx in mon.groupby("fit").indices.items():
        train = training(x, pd.Period(when, "M"))
        m = forest(cfg).fit(train[FEATURES].to_numpy(), train.y_spread)
        if first_model is None:
            first_model = m
        predicted[:, idx] = m.predict(cube[:, idx, :].reshape(-1, len(FEATURES))).reshape(-1, len(idx))
    np.testing.assert_allclose(predicted[0], base, atol=1e-7)
    loss = np.mean(abs(predicted - y), axis=1)
    perm = loss[1:].reshape(len(FEATURES), -1).mean(axis=1) - loss[0]
    drivers = []
    for j, k in enumerate(FEATURES):
        part = a[a.feature == k]
        dropped = predictions(d, h, cfg, mon, drop=k)
        drivers.append(
            dict(
                h=h,
                feature=k,
                importance=part.phi.abs().mean(),
                permutation=perm[j],
                ablation=np.mean(abs(y - dropped)) - loss[0],
                stability=(np.sign(part.phi) == np.sign(part.previous_phi)).mean(),
            )
        )
    save("drivers_h" + str(h), drivers)
    tr = training(x, NOW)
    current = forest(cfg).fit(tr[FEATURES].to_numpy(), tr.y_spread)
    ale = effects(tr[FEATURES].to_numpy(), current, h)
    corr = tr[FEATURES].corr()
    pairs = [
        dict(h=h, feature=k, other=l, r=corr.loc[k, l])
        for i, k in enumerate(FEATURES)
        for l in FEATURES[:i]
    ]
    rows = []

    def add(scenario, truth, pred, naive):
        for model, v in [("ml", pred), ("naive", naive)]:
            rows.append(dict(h=h, scenario=scenario, model=model, n=len(truth), **score(truth, v)))

    naive = z.reference.to_numpy()
    add("locked", y, base, naive)
    add("frozen", y, first_model.predict(X), naive)
    add(
        "additional month lag",
        y,
        predictions(d, h, cfg, mon, lag=2),
        frame(d, h, 2).loc[pd.PeriodIndex(z.origin, freq="M"), "spread"].to_numpy(),
    )
    add("from Dec 2007", y, predictions(d[d.month >= "2007-12"], h, cfg, mon), naive)
    alt = d.copy()
    alt.loc[alt.month == "2026-07", LEVELS + ["spread"]] = july_alternative(d)
    xa = frame(alt, h).loc[pd.PeriodIndex(z.origin, freq="M")]
    add("July alternate", xa.y_spread.to_numpy(), predictions(alt, h, cfg, mon), xa.spread.to_numpy())
    add("component forests", y, predictions(d, h, cfg, mon, component=True), naive)
    for cost in (-0.50, 0.50):
        sel = z.target.ge("2025-01").to_numpy()
        add(f"Gulf realized basis {cost:+.2f}", y[sel] + cost, base[sel], naive[sel])
    for group in ["Europe", "Transition", "Gulf"]:
        sel = z.regime.eq(group).to_numpy()
        add(group, y[sel], base[sel], naive[sel])
    for name, start, end in [
        ("pandemic", "2020-03", "2020-12"),
        ("2022 shock", "2022-02", "2022-12"),
        ("Argentina drought", "2023-01", "2023-09"),
    ]:
        sel = z.target.between(start, end).to_numpy()
        add(name, y[sel], base[sel], naive[sel])
    return drivers, ale, pairs, rows


def policies():
    data = read("forecasts").dropna(subset=["actual"])
    costs = []
    resids = []
    history = []
    for (h, k), g in data.groupby(["h", "model"]):
        y = g.actual.to_numpy()
        p = g.pred.to_numpy()
        e = p - y
        lb = acorr_ljungbox(e, lags=[6], return_df=True).iloc[0]
        resids.append(
            dict(
                h=h,
                model=k,
                lag1=pd.Series(e).autocorr(),
                lb6=lb.lb_stat,
                p6=lb.lb_pvalue,
                median_error=np.median(e),
                p95_abs=np.percentile(abs(e), 95),
                early_mae=np.mean(abs(e[:-12])),
                last12_mae=np.mean(abs(e[-12:])),
            )
        )
        for cost, premium, over, under in [
            (1.25, 0.15, 1, 1),
            (1.0, 0.15, 1, 1),
            (1.50, 0.15, 1, 1),
            (1.25, 0.30, 1, 1),
            (1.25, 0.15, 2, 1),
            (1.25, 0.15, 1, 2),
        ]:
            q, c, reg = payoff(y, p, cost, premium)
            loss = (p - y) * q
            weighted_loss = over * np.maximum(loss, 0) + under * np.maximum(-loss, 0)
            costs.append(
                dict(
                    h=h,
                    model=k,
                    cost=cost,
                    premium=premium,
                    over=over,
                    under=under,
                    high_months=int((q == 800000).sum()),
                    regret=np.mean(reg * np.where(q == 800000, over, under)),
                    raw_regret=reg.mean(),
                    expected=c.mean(),
                    oracle=(c + reg).mean(),
                    loss=np.maximum(-c, 0).mean(),
                    budget_error=weighted_loss.mean(),
                    p05_contribution=np.percentile(c, 5),
                )
            )
    for h, g in data[data.model == "ml"].groupby("h"):
        naive = g.reference.to_numpy()
        ml = g.pred.to_numpy()
        y = g.actual.to_numpy()
        nonshap = np.array(
            [any(s and s != "unstable" for s in str(f).split("|")) for f in g["flags"].fillna("")]
        )
        trigger = g.review.to_numpy().astype(bool)
        for name, q in [
            ("no review", ml),
            ("without SHAP", np.where(nonshap, naive, ml)),
            ("all flags", np.where(trigger, naive, ml)),
            ("reverse signal", np.where(trigger, 2 * ml - naive, ml)),
        ]:
            _, _, reg = payoff(y, q)
            for t, u, v, w, l, j, f in zip(g.target, y, q, ml, reg, g.regret, g["flags"]):
                history.append(
                    dict(
                        h=h,
                        policy=name,
                        target=t,
                        actual=u,
                        pred=v,
                        mae=abs(u - v),
                        delta_abs=abs(u - v) - abs(u - w),
                        regret=l,
                        delta_regret=l - j,
                        flags=f,
                    )
                )
    save("residuals", resids)
    save("decision", costs)
    save("interventions", history)
    hist = pd.DataFrame(history)
    save(
        "review_value",
        hist.groupby(["h", "policy"])
        .agg(
            mae=("mae", "mean"),
            regret=("regret", "mean"),
            improved=("delta_abs", lambda x: (x < -1e-7).sum()),
            worse=("delta_abs", lambda x: (x > 1e-7).sum()),
            worse_decision=("delta_regret", lambda x: (x > 0.01).sum()),
        )
        .reset_index(),
    )


def run():
    policies()
    cfg = json.loads((OUT / "settings.json").read_text())
    d = load()
    res = Parallel(n_jobs=3)(delayed(challenge)(d, h, cfg[str(h)]) for h in (1, 3, 6))
    for i, key in enumerate(("drivers", "effects", "correlations", "sensitivity")):
        save(key, [row for trial in res for row in trial[i]])


if __name__ == "__main__":
    run()
