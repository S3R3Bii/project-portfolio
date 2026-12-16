"""Arithmetic anchors and failure cases, independent of the historical download."""
import math
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from dataclasses import replace

import numpy as np
from openpyxl import load_workbook
import pandas as pd

from finance import (BASE, CASES, CLOSE, Plant, breakeven, bridge, export_finance, joint_paths,
                     statement, stress)
from workbook import build


class FinanceTest(unittest.TestCase):
    def test_cme_reference_guide_page_five(self):
        pounds = 1000 / 0.45359237
        x = statement([9.44 * pounds / 60, 304 * pounds / 2000, .3358 * pounds])
        self.assertAlmostEqual(x["spread"], .9418)
        self.assertEqual(round(x["spread"], 2), .94)
        self.assertAlmostEqual(x["overtime"], 30_000)
        self.assertAlmostEqual(x["variable_cost"], 1_030_000)
        self.assertAlmostEqual(x["operating_profit"], -426_560)

    def test_bridge_and_cost_interactions(self):
        budget = statement([420, 380, 1010], BASE)
        actual = statement([412, 365, 997], CLOSE)
        b = {item["driver"]: item["usd"] for item in bridge(budget, actual)}
        self.assertAlmostEqual(sum(list(b.values())[:-1]), b["Actual"])
        self.assertAlmostEqual(b["Variable cost"], -37500)
        self.assertAlmostEqual(b["Fixed cost"], -10000)
        self.assertGreater(b["Bean cost"], 0)
        self.assertLess(b["Oil price"], 0)
        with self.assertRaises(ValueError):
            bridge(budget, {**actual, "month": "2018-04"})

    def test_zero_volume_and_nonpositive_unit_economics(self):
        x = statement([320, 420, 1100], Plant(utilization=0))
        self.assertEqual(x["operating_profit"], -150000)
        self.assertEqual(x["revenue"], 0)
        self.assertIsNone(x["breakeven_spread"])
        for s in [-1, 1.25, 1.35, 1.40]:
            self.assertIsNone(breakeven(s))
        for s, q in [(1.475, 800000), (1.50, 600000), (1.55, 500000)]:
            self.assertAlmostEqual(breakeven(s), q, places=5)
        self.assertEqual(breakeven(-1, Plant(fixed=0)), 0)

    def test_invalid_prices_and_drivers(self):
        for bad in [0, -1, np.nan, math.inf]:
            with self.assertRaises(ValueError):
                statement([bad, 100, 100])
        for invalid in [dict(labor=-1), dict(fixed=np.nan), dict(disruption=1.2),
                        dict(fx=-1.2), dict(utilization=-.1), dict(exposure=1.01)]:
            with self.assertRaises(ValueError):
                Plant(**invalid)

    def test_returns_and_joint_shocks(self):
        # Synthetic fixtures isolate a known quote discontinuity and perfect dependence.
        months = pd.period_range("2015-01", periods=132, freq="M").astype(str)
        index = np.arange(len(months))
        v = np.where(index >= 72, 7, 1) * np.where(index >= 120, 3, 1)
        data = pd.DataFrame(dict(month=months, beans=v, meal=v, oil=v))
        center = [320, 390, 1020]
        p, n = joint_paths(data, center, h=3, draws=200)
        self.assertEqual(n, len(months) - 4 - 8)
        np.testing.assert_allclose(p, np.tile(center, (200, 1)))
        data["oil"] = data.oil * (1 + np.sin(index) * .03)
        data["beans"] = data.oil * 2
        p, _ = joint_paths(data, center, h=6, draws=100)
        again, _ = joint_paths(data, center, h=6, draws=100)
        np.testing.assert_allclose(p, again)
        np.testing.assert_allclose(p.mean(axis=0), center)
        self.assertAlmostEqual(np.corrcoef(p[:, 0], p[:, 2])[0, 1], 1)
        for shocks in CASES.values():
            cfg = replace(BASE, **shocks)
            risk = stress(p, cfg, 0)
            self.assertAlmostEqual(risk["mean_profit"], statement(center, cfg)["operating_profit"])
            self.assertLessEqual(risk["worst_draw_profit"], risk["tail_mean_profit"])
            self.assertLessEqual(risk["tail_mean_profit"], risk["p05_profit"])
        with self.assertRaises(ValueError):
            joint_paths(data.drop(index=1), center, 1)
        with self.assertRaises(ValueError):
            joint_paths(pd.concat([data, data.iloc[-1:]]), center, 1)

    def test_workbook_round_trip_and_origin_check(self):
        # A constant-price fixture isolates the freight, fixed-cost and utilization effects.
        months = pd.period_range("2018-01", "2026-11", freq="M").astype(str)
        data = pd.DataFrame(dict(month=months, beans=400, meal=375, oil=1050))
        spread = (44 * 375 + 11 * 1050 - 60 * 400) * .00045359237
        components = pd.DataFrame([
            dict(origin=origin, target=str(pd.Period(origin, freq="M") + h), h=h,
                 beans=400, meal=375, oil=1050, spread=spread)
            for origin, h in [("2026-08", 3), ("2026-12", 1), ("2026-12", 3), ("2026-12", 6)]
        ])
        with TemporaryDirectory() as folder:
            result = export_finance(data, components, folder)
            target = Path(folder, "Planning.xlsx")
            build(result, target)
            windows = pd.read_csv(Path(folder, "finance_window.csv"))
            scarce = windows.loc[windows.start == "2025-01"]
            self.assertEqual(scarce.blocks.tolist(), [21, 19, 16])
            self.assertTrue(scarce["p_loss"].isna().all())
            self.assertTrue((scarce.status == "too few blocks").all())
            with target.open("rb") as stream:
                wb = load_workbook(stream, data_only=True)
            sheet = wb["Overview"]
            self.assertEqual(sheet["E8"].value.date().isoformat(), "2027-01-01")
            self.assertAlmostEqual(sheet["E18"].value, 800_000 * spread - 1_180_000)
            self.assertAlmostEqual(sheet["D18"].value, 750_000 * spread - 1_157_500)
            self.assertAlmostEqual(sheet["D30"].value, -37_500)
            self.assertAlmostEqual(sum(sheet[f"D{i}"].value for i in range(25, 32)), sheet["D32"].value)
            self.assertEqual(wb["Assumptions"]["D17"].value, .40)
            self.assertTrue(wb["Prices"]["B25"].hyperlink.target.startswith("https://www.cmegroup.com/"))
            with target.open("rb") as stream:
                formulas = load_workbook(stream, data_only=False)
            self.assertEqual(formulas["Overview"]["E18"].value, "=Forecast!E48")
            self.assertEqual(formulas["Forecast"]["E48"].value, "=E47-E22")
            self.assertTrue(all(c.data_type != "e" for s in wb for row in s for c in row))
            components.loc[0, "origin"] = "2026-09"
            with self.assertRaisesRegex(ValueError, "misaligned"):
                export_finance(data, components, folder)
