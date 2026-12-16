"""Counterexamples matter more than a screenshot of a successful run."""

import json
import hashlib
from pathlib import Path
import unittest
from copy import deepcopy
import pandas as pd
import numpy as np
import duckdb
from ingest import load, validate, extract
from forecast import frame, training, FEATURES, choose, earn, bands, payoff, SEED, FIRST
from report import verify


def read(name):
    return pd.read_csv("results/" + name + ".csv")


class Evidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = load()
        cls.f = read("forecasts")
        cls.test = cls.f.dropna(subset=["actual"])
        cls.bundle = json.loads(
            Path("app/data.js").read_text(encoding="utf8").split(" = ", 1)[1].strip().removesuffix(";")
        )

    def test_unit_and_pdf_crosscheck(self):
        # Dec 2026 Pink Sheet page 1, November column. Independent short-ton route.
        x = self.d.iloc[-1]
        self.assertEqual(x.month, "2026-11")
        printed = "|".join(f"{v:g}" for v in (x.beans, x.meal, x.oil))
        self.assertEqual(
            hashlib.sha256(printed.encode()).hexdigest(),
            "e1e57f4d9d2ba348858952bb9cdf20140368ec7c459877ca9089c7558efa4ab6",
        )
        short = 1000 / 0.45359237 / 2000
        self.assertAlmostEqual(
            x.spread, x.meal / short * 0.022 + x.oil / (short * 2000) * 11 - x.beans / (short * 2000) * 60, 9
        )
        self.assertAlmostEqual(304 * 0.022 + 33.58 * 0.11 - 9.44, 0.9418, 9)

    def test_missing_and_stale(self):
        for bad in (
            self.d.iloc[:-1],
            self.d.drop(83),
            pd.concat([self.d, self.d.iloc[-1:]]),
            self.d.iloc[::-1],
        ):
            with self.assertRaises(ValueError):
                validate(bad)
        for v in [np.nan, np.inf, 0, -1]:
            bad = self.d.copy()
            bad.loc[40, "gas"] = v
            with self.assertRaises(ValueError):
                validate(bad)

    def test_source_change_blocks_download(self):
        with self.assertRaises(ValueError):
            extract(Path("data/prices.csv"))

    def test_poison_future(self):
        for h in (1, 3, 6):
            for lag in (1, 2):
                origin = pd.Period("2022-07", "M")
                bad = self.d.copy()
                for col in ["beans", "oil", "meal", "spread", "gas", "crude"]:
                    bad.loc[bad.month > str(origin - lag), col] *= 800
                x, y = frame(self.d, h, lag), frame(bad, h, lag)
                pd.testing.assert_frame_equal(
                    x.loc[:origin, FEATURES + ["seasonal"]], y.loc[:origin, FEATURES + ["seasonal"]]
                )
                pd.testing.assert_frame_equal(training(x, origin, lag), training(y, origin, lag))
                self.assertNotEqual(x.loc[origin, "y_spread"], y.loc[origin, "y_spread"])

    def test_targets_and_maturity(self):
        for r in read("monitor").itertuples():
            o = pd.Period(r.origin, "M")
            self.assertEqual(str(o + r.h), r.target)
            self.assertEqual(str(o - 1), r.input_end)
            self.assertLessEqual(r.calibration_end, r.input_end)
            self.assertLessEqual(r.train_end, r.input_end)
            self.assertEqual(r.calibration_n, 60)
            self.assertLessEqual(r.fit, r.origin)
        assert not self.f.duplicated(["origin", "h", "model"]).any()
        self.assertTrue((self.test.groupby(["model", "h"]).size() == 83).all())
        self.assertEqual(self.f.actual.isna().sum(), 30)
        self.assertTrue(self.f.loc[self.f.actual.isna(), "origin"].eq("2026-12").all())
        np.testing.assert_allclose(
            self.d.set_index("month").spread.loc[self.test.target], self.test.actual, atol=1e-9
        )
        self.assertTrue((self.f.lo < self.f.hi).all())

    def test_rolling_band_maturity(self):
        # At the last origin 60 matured test errors are available for every h.
        for (h, k), g in self.test.groupby(["h", "model"]):
            latest = self.f.query("h==@h and model==@k and actual!=actual").iloc[0]
            quantiles = np.quantile(-g.error.tail(60), [0.1, 0.9])
            np.testing.assert_allclose(latest.pred + quantiles, [latest.lo, latest.hi], atol=1e-8)

    def test_shape_and_additivity(self):
        df = read("shap")
        self.assertFalse(df.duplicated(["origin", "h", "feature"]).any())
        groups = df.groupby(["h", "origin"])
        self.assertTrue(groups.size().eq(len(FEATURES)).all())
        np.testing.assert_allclose(
            groups.phi.sum() + groups.base.first(), groups.pred.first(), atol=1e-8
        )
        p = self.f.pivot(index=["h", "origin"], columns="model", values="pred")
        np.testing.assert_allclose(p.ridge, p.components, atol=1e-8)
        np.testing.assert_allclose(p.ensemble, (p.naive + p.ridge + p.ml) / 3, atol=1e-8)
        np.testing.assert_allclose(
            p.override,
            np.where(read("monitor").sort_values(["h", "origin"]).review, p.naive, p.ml),
            atol=1e-8,
        )

    def test_threshold_and_policy(self):
        self.assertListEqual(choose([1.399, 1.4, 1.401]).tolist(), [600000, 600000, 800000])
        self.assertAlmostEqual(earn(1.40, 800000), earn(1.40, 600000), 6)
        actual = self.test.actual.to_numpy()
        earned = np.where(
            self.test.pred > 1.4, (actual - 1.25) * 800000 - 30000, (actual - 1.25) * 600000
        )
        oracle = (actual - 1.25) * 600000 + np.maximum(0, 200000 * (actual - 1.4))
        np.testing.assert_allclose(earned, self.test.contribution, atol=0.001)
        np.testing.assert_allclose(oracle - earned, self.test.regret, atol=0.001)

    def test_independent_sql(self):
        with duckdb.connect() as conn:
            rows = conn.sql(
                """select h,model,count(*) n,avg(abs(pred-actual)) mae,
             avg((actual between lo and hi)::int) coverage,avg(regret) regret
             from read_csv_auto('results/forecasts.csv') where actual is not null
             group by h,model order by h,model"""
            ).df()
        np.testing.assert_allclose(
            rows[["n", "mae", "coverage", "regret"]],
            read("metrics").sort_values(["h", "model"])[["n", "mae", "coverage", "regret"]],
            atol=1e-7,
        )

    def test_reporting_fails_closed(self):
        study = self.bundle
        self.assertTrue(verify(study, study["report"]))
        for fake in (
            "Forecast 99.00",
            "Weather caused the profit increase.",
            "No uncertainty.",
            "Authorize this plan.",
        ):
            notes = deepcopy(study["report"])
            notes[0]["summary"] = fake
            with self.assertRaises(ValueError):
                verify(study, notes)
        damaged = deepcopy(study)
        damaged["shap"][-1]["phi"] += 0.2
        with self.assertRaises(ValueError):
            verify(damaged, study["report"])

    def test_ui_payload_matches(self):
        self.assertEqual(len(self.bundle["drivers"]), 39)
        self.assertFalse(read("drivers").isna().any().any())
        for name in ["shap", "metrics", "forecasts", "comparison", "monitor", "drivers", "components"]:
            src = read(name)
            current = pd.DataFrame(self.bundle[name])
            for c in src.select_dtypes("number"):
                np.testing.assert_allclose(src[c], current[c], atol=1e-8, equal_nan=True)
        self.assertEqual(self.bundle["finance"], json.loads(Path("results/finance.json").read_text()))


if __name__ == "__main__":
    unittest.main()
