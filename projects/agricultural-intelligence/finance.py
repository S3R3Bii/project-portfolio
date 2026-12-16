"""One-month plant income statements and a joint commodity shock library.

Run from the repository root after the component forecasts. All parameters other
than units, the CME conversion and quoted/forecast prices are simulation inputs.
"""
from dataclasses import asdict, dataclass, replace
from pathlib import Path
import json
import math

import numpy as np
import pandas as pd

TONNES_PER_POUND = 0.00045359237
PRICES = ["beans", "meal", "oil"]
BREAKS = {"2007-12", "2021-01", "2025-01"}
HORIZONS = (1, 3, 6)
DRAWS = 2000
SEED = 339609
MIN_BLOCKS = 60


@dataclass(frozen=True)
class Plant:
    cap: float = 1_000_000
    utilization: float = 0.80
    fixed: float = 150_000
    kwh: float = 3.0
    electric: float = 0.08
    therms: float = 0.20
    fuel: float = 0.65
    freight: float = 0.35
    labor: float = 0.26
    other: float = 0.21
    inventory_basis: float = 12.0
    annual_rate: float = 0.06
    days: float = 30.0
    threshold: float = 600_000
    premium: float = 0.15
    exposure: float = 0.30
    disruption: float = 0.0
    bean_shock: float = 0.0
    meal_shock: float = 0.0
    oil_shock: float = 0.0
    meal_demand: float = 0.0
    oil_demand: float = 0.0
    fx: float = 0.0
    export_demand: float = 0.0

    def __post_init__(self):
        for name, value in asdict(self).items():
            rate = name in {"utilization", "disruption", "exposure"}
            shock = name.endswith(("_shock", "_demand")) or name == "fx"
            if (not math.isfinite(value) or (rate and value > 1)
                    or value < (-1 if shock else 0)):
                raise ValueError(f"Invalid plant input {name}={value}")

    @property
    def volume(self):
        return self.cap * self.utilization * (1 - self.disruption)

    @property
    def direct(self):
        return self.kwh * self.electric + self.therms * self.fuel + self.labor + self.other

    @property
    def variable(self):
        return self.direct + self.freight + self.inventory_basis * self.annual_rate * self.days / 360

    def overtime(self, volume):
        return max(volume - self.threshold, 0.0) * self.premium


BASE = Plant()
# Budget, close and stress assumptions are deliberately separate from the price panel.
CLOSE = replace(BASE, utilization=0.75, freight=0.40, fixed=160_000)
CASES = {
    "Base": {},
    "Squeeze": dict(bean_shock=0.08, meal_shock=-0.04, oil_shock=-0.08),
    "Supply cut": dict(disruption=0.20, bean_shock=0.05, freight=0.45),
    "Export drag": dict(export_demand=-0.15, fx=-0.05, meal_demand=-0.03),
    "High costs": dict(electric=0.12, fuel=0.975, labor=0.32, freight=0.50, annual_rate=0.10),
}


def unit_values(prices, cfg=BASE):
    """Accept a triple or a matrix of USD/metric ton prices in PRICES order."""
    values = np.asarray(prices, dtype=float)
    if values.ndim not in (1, 2) or values.shape[-1] != 3:
        raise ValueError("Expected beans, meal and oil in order")
    if not np.isfinite(values).all() or np.any(values <= 0):
        raise ValueError("Missing, nonpositive or invalid market quote")
    beans, meal, oil = values.T * TONNES_PER_POUND
    # Two explicit pass-through assumptions. Do not infer elasticities from price data.
    market = (1 + cfg.exposure * cfg.fx) * (1 + cfg.exposure * cfg.export_demand)
    return (
        beans * 60 * (1 + cfg.bean_shock),
        meal * 44 * (1 + cfg.meal_shock) * (1 + cfg.meal_demand) * market,
        oil * 11 * (1 + cfg.oil_shock) * (1 + cfg.oil_demand) * market,
    )


def breakeven(spread, cfg=BASE):
    """Minimum theoretical bushels covering fixed cost, before capacity screening."""
    if cfg.fixed == 0:
        return 0.0
    margin = spread - cfg.variable
    if margin <= 0:
        return None
    if cfg.fixed <= margin * cfg.threshold:
        return cfg.fixed / margin
    if margin <= cfg.premium:
        return None
    return cfg.threshold + (cfg.fixed - margin * cfg.threshold) / (margin - cfg.premium)


def statement(prices, cfg=BASE, month=""):
    beans, meal, oil = map(float, unit_values(prices, cfg))
    volume = cfg.volume
    spread = meal + oil - beans
    overtime = cfg.overtime(volume)
    revenue = (meal + oil) * volume
    procurement = beans * volume
    processing = cfg.direct * volume + overtime
    variable = volume * cfg.variable + overtime
    contribution = revenue - procurement - variable
    req = breakeven(spread, cfg)
    return dict(
        **dict(zip(PRICES, map(float, prices))), month=month, volume=volume,
        bean_per_bu=beans, meal_per_bu=meal, oil_per_bu=oil,
        revenue_per_bu=meal + oil, spread=spread, variable_per_bu=cfg.variable,
        overtime=overtime, revenue=revenue, procurement_cost=procurement,
        processing_cost=processing, variable_cost=variable,
        gross_profit=revenue - procurement - processing, contribution=contribution,
        fixed=cfg.fixed, operating_profit=contribution - cfg.fixed, breakeven_bu=req,
        breakeven_feasible=req is not None and req <= cfg.cap * (1 - cfg.disruption),
        breakeven_spread=(variable + cfg.fixed) / volume if volume else None,
        downside=max(0.0, cfg.fixed - contribution),
    )


def bridge(before, after, plan=BASE):
    """Reconcile plan to close, booking price-volume interaction to volume."""
    if before["month"] != after["month"]:
        raise ValueError("Use a common budget and close month")
    q0, q1 = before["volume"], after["volume"]
    premium_at_q1 = plan.overtime(q1)
    amounts = {
        "Budget": before["operating_profit"],
        "Meal price": (after["meal_per_bu"] - before["meal_per_bu"]) * q0,
        "Oil price": (after["oil_per_bu"] - before["oil_per_bu"]) * q0,
        "Bean cost": (before["bean_per_bu"] - after["bean_per_bu"]) * q0,
        "Volume": (q1 - q0) * (after["spread"] - before["variable_per_bu"])
                  + before["overtime"] - premium_at_q1,
        "Variable cost": q1 * (before["variable_per_bu"] - after["variable_per_bu"])
                         + premium_at_q1 - after["overtime"],
        "Fixed cost": before["fixed"] - after["fixed"],
        "Actual": after["operating_profit"],
    }
    if not math.isclose(math.fsum(list(amounts.values())[:-1]), amounts["Actual"], abs_tol=1e-6):
        raise ArithmeticError("Budget bridge does not reconcile")
    return [dict(driver=k, usd=v) for k, v in amounts.items()]


def return_blocks(history, h):
    """Joint changes across h+1 months, excluding price-definition transitions."""
    if h not in HORIZONS:
        raise ValueError("Unsupported horizon")
    periods = pd.PeriodIndex(history["month"], freq="M")
    if not np.all(np.diff(periods.asi8) == 1):
        raise ValueError("Historical months must be consecutive and unique")
    raw = history[PRICES].to_numpy(float)
    unit_values(raw)
    width = h + 1
    # Cumulative log differences are equivalent to terminal/start price ratios.
    changes = raw[width:] / raw[:-width]
    transitions = np.r_[0, np.cumsum(periods.astype(str).isin(BREAKS))]
    keep = transitions[width+1:] == transitions[1:-width]
    return changes[keep]


def joint_paths(history, center, h, draws=DRAWS, seed=SEED):
    """Sample complete adjacent blocks, then anchor each terminal price mean.

    h is measured from the planning month. The latest quote is one month older,
    so a one-month forecast spans two observed-to-target monthly changes.
    """
    if draws < 2:
        raise ValueError("Too few draws")
    center = np.asarray(center, dtype=float)
    if center.shape != (3,):
        raise ValueError("Need exactly three price forecasts")
    unit_values(center)
    valid = return_blocks(history, h)
    if len(valid) < MIN_BLOCKS:
        raise ValueError(f"Fewer than {MIN_BLOCKS} usable historical shock blocks")
    rng = np.random.default_rng(seed + h)
    ratios = valid[rng.integers(0, len(valid), size=draws)]
    paths = ratios / ratios.mean(axis=0) * center
    np.testing.assert_allclose(paths.mean(axis=0), center, rtol=1e-11)
    return paths, len(valid)


def stress(paths, cfg, reference):
    """Terminal-month P&L. The probability denominator is the simulation count."""
    beans, meal, oil = unit_values(paths, cfg)
    spread = meal + oil - beans
    pnl = cfg.volume * (spread - cfg.variable) - cfg.overtime(cfg.volume) - cfg.fixed
    p05, p95 = np.quantile(pnl, [0.05, 0.95])
    return dict(
        mean_spread=float(spread.mean()), p_negative_spread=float((spread < 0).mean()),
        p_loss=float((pnl < 0).mean()), p_below_budget=float((pnl < reference).mean()),
        mean_profit=float(pnl.mean()), p05_profit=float(p05), p95_profit=float(p95),
        tail_mean_profit=float(pnl[pnl <= p05].mean()), worst_draw_profit=float(pnl.min()),
        expected_shortfall_to_plan=float(np.maximum(reference - pnl, 0).mean()),
    )


def window_check(history, forecast, reference):
    """Explore how much the simulated downside changes with the lookback."""
    rows = []
    for start in (history.month.iloc[0], "2007-12", "2015-01", "2025-01"):
        subset = history.loc[history.month >= start]
        if subset.empty or subset.month.iloc[0] != start:
            continue
        for h in HORIZONS:
            count = len(return_blocks(subset, h))
            row = dict(start=start, horizon=h, blocks=count, status="too few blocks")
            if count >= MIN_BLOCKS:
                center = [forecast[str(h)][key] for key in PRICES]
                paths, _ = joint_paths(subset, center, h)
                row.update(status="simulated", **stress(paths, BASE, reference["operating_profit"]))
            rows.append(row)
    return rows


def export_finance(history, components, output):
    """Materialize the latest planning vintage and separate the realized close."""
    output = Path(output)
    output.mkdir(exist_ok=True, parents=True)
    latest = history.iloc[-1]
    month = str(latest["month"])
    origin = str(pd.Period(month, freq="M") + 1)
    forecast, paths, risk, block_counts = {}, {}, [], {}

    def component_row(target, h):
        rows = components[(components.target == target) & (components.h == h)]
        if len(rows) != 1 or rows.iloc[0].origin != str(pd.Period(target, freq="M") - h):
            raise ValueError(f"Missing, duplicated or misaligned component forecast for {target}, h={h}")
        row = rows.iloc[0]
        prices = row[PRICES].to_numpy(float)
        if not np.isclose(statement(prices)["spread"], row.spread, atol=0.00001):
            raise ValueError("Published spread disagrees with forecast prices")
        return prices

    budget = statement(component_row(month, 3), BASE, month)
    actual = statement(latest[PRICES], CLOSE, month)
    reference = statement(latest[PRICES], BASE, month)
    effects = bridge(budget, actual)
    for h in HORIZONS:
        target = str(pd.Period(origin, freq="M") + h)
        center = component_row(target, h)
        forecast[str(h)] = statement(center, BASE, target)
        prices, n = joint_paths(history, center, h)
        paths[str(h)] = prices.tolist()
        block_counts[str(h)] = n
        for name, shocks in CASES.items():
            cfg = replace(BASE, **shocks)
            risk.append(dict(horizon=h, scenario=name,
                             **stress(prices, cfg, reference["operating_profit"])))
    near = [forecast["1"][k] for k in PRICES]
    heatmap = []
    for b in range(-20, 21, 5):
        for o in range(-20, 21, 5):
            cfg = replace(BASE, bean_shock=b / 100, oil_shock=o / 100)
            heatmap.append(dict(bean_shock=b / 100, oil_shock=o / 100,
                                operating_profit=statement(near, cfg)["operating_profit"]))
    one_way = []
    for field, change in {"bean_shock": .01, "meal_shock": .01, "oil_shock": .01,
                          "electric": .01, "fuel": .10, "labor": .10, "freight": .10,
                          "utilization": .01, "days": 10, "fixed": 10000}.items():
        cfg = replace(BASE, **{field: getattr(BASE, field) + change})
        one_way.append(dict(driver=field, increment=change, usd=statement(near, cfg)["operating_profit"]
                            - forecast["1"]["operating_profit"]))
    replay = [statement(row[PRICES], BASE, row.month) for _, row in history.iterrows()]
    snapshots = [s for s in replay if s["month"] in {"2008-10", "2012-08", "2020-04", "2022-03"}]
    data = dict(origin=origin, defaults=asdict(BASE), close_inputs=asdict(CLOSE),
                scenarios=CASES, forecast=forecast, budget=budget, actual=actual,
                reference=reference, paths=paths, risk=risk, bridge=effects,
                history=snapshots, heatmap=heatmap, sensitivity=one_way, seed=SEED,
                draws=DRAWS, eligible_blocks=block_counts)
    tables = {"bridge": effects, "heatmap": heatmap, "risk": risk, "sensitivity": one_way,
              "window": window_check(history, forecast, reference),
              "historical": replay, "forecast": list(forecast.values()),
              "close": [dict(kind=k, **data[k]) for k in ["budget", "actual", "reference"]]}
    for name, rows in tables.items():
        pd.DataFrame(rows).to_csv(output / f"finance_{name}.csv", index=False, lineterminator="\n")
    (output / "finance.json").write_text(
        json.dumps(data, allow_nan=False, separators=(",", ":")) + "\n", encoding="utf-8"
    )
    return data


if __name__ == "__main__":
    export_finance(pd.read_csv("data/prices.csv"), pd.read_csv("results/components.csv"), "results")
