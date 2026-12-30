"""Regressions for swapped errors."""

import json
import unittest
from pathlib import Path

from demoorderlens import analyze

ROOT = Path(__file__).resolve().parents[1] / "examples"


def example(name="swapped_errors"):
    return json.loads((ROOT / (name + ".json")).read_text(encoding="utf-8"))


class SwappedErrorsTests(unittest.TestCase):
    def test_published_report_and_input_stability(self):
        data = example()
        self.assertEqual(analyze(data, ROOT), example("swapped_errors.report"))
        self.assertEqual(data, example())

    def test_equal_accuracy_can_hide_regression(self):
        result = analyze(example(), ROOT)
        variant = result["details"]["variants"][0]
        self.assertEqual(variant["accuracy"], result["details"]["reference_accuracy"])
        self.assertEqual(variant["lost_correct"], ["q1"])
        self.assertEqual(variant["gained_correct"], ["q2"])
        self.assertEqual(variant["regression_rate"], 1)
        self.assertFalse(result["ok"])

    def test_wrong_to_wrong_does_not_change_denominator(self):
        data = example()
        data["truth"]["q3"] = "Z"
        data["reference"]["predictions"]["q3"] = "X"
        data["variants"][0]["predictions"]["q3"] = "Y"
        data["max_regression_rate"] = 1
        result = analyze(data, ROOT)
        self.assertTrue(result["ok"])
        self.assertEqual(result["details"]["variants"][0]["wrong_to_wrong"], ["q3"])
        self.assertEqual(result["summary"]["reference_correct"], 1)

    def test_original_flip_policy_still_applies(self):
        got = analyze(dict(example(), max_flip_rate=0, max_regression_rate=1), ROOT)
        self.assertFalse(got["ok"])

    def test_requires_truth_and_defined_denominator(self):
        for extra in [
            {"truth": None},
            {"truth": {"q1": "Z", "q2": "Z"}},
            {"max_regression_rate": True},
            {"max_regression_rate": -1},
        ]:
            with self.assertRaises(ValueError):
                analyze({**example(), **extra}, ROOT)
