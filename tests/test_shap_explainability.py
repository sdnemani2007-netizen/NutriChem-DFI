
import unittest
import math
from unittest.mock import patch

from app.routes.explorer import compute_shap_explanation


class TestSHAPExplainability(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.result = compute_shap_explanation(
            "Atorvastatin", "Grapefruit"
        )

    def test_01_explanation_available(self):
        self.assertTrue(self.result["available"])

    def test_02_genuine_treeshap_method(self):
        self.assertEqual(self.result["method"], "TreeSHAP")

    def test_03_descriptor_count(self):
        self.assertEqual(
            len(self.result["all_descriptors"]), 18
        )

    def test_04_top_descriptor_count(self):
        self.assertEqual(
            len(self.result["top_descriptors"]), 3
        )

    def test_05_group_count(self):
        self.assertEqual(len(self.result["groups"]), 5)

    def test_06_valid_predicted_class(self):
        self.assertIn(
            self.result["predicted_class"], [0, 1, 2]
        )

    def test_07_additivity_flag(self):
        self.assertTrue(
            self.result["additivity_verified"]
        )

    def test_08_mathematical_additivity(self):
        total = sum(
            d["shap_value"]
            for d in self.result["all_descriptors"]
        )

        calculated = self.result["baseline"] + total

        self.assertTrue(
            math.isclose(
                calculated,
                self.result["raw_score"],
                rel_tol=1e-5,
                abs_tol=1e-6
            )
        )

    def test_09_valid_contribution_percentages(self):
        for d in self.result["all_descriptors"]:
            self.assertTrue(
                math.isfinite(d["shap_value"])
            )
            self.assertGreaterEqual(d["impact_pct"], 0)
            self.assertLessEqual(d["impact_pct"], 100)

    def test_10_group_percentage_total(self):
        total = sum(
            g["impact_pct"]
            for g in self.result["groups"]
        )

        self.assertAlmostEqual(
            total, 100.0, delta=0.2
        )

    def test_11_descriptor_ranking(self):
        values = [
            abs(d["shap_value"])
            for d in self.result["all_descriptors"]
        ]

        self.assertEqual(
            values, sorted(values, reverse=True)
        )

    def test_12_unknown_drug(self):
        result = compute_shap_explanation(
            "xyzunknown123", "Grapefruit"
        )

        self.assertFalse(result["available"])
        self.assertEqual(result["top_descriptors"], [])
        self.assertEqual(result["groups"], [])

    def test_13_unknown_food(self):
        result = compute_shap_explanation(
            "Atorvastatin", "xyzunknown123"
        )

        self.assertFalse(result["available"])
        self.assertEqual(result["top_descriptors"], [])
        self.assertEqual(result["groups"], [])

    def test_14_calculation_failure(self):
        with patch(
            "app.routes.explorer.compute_18_descriptors",
            side_effect=RuntimeError("Simulated failure")
        ):
            result = compute_shap_explanation(
                "Atorvastatin", "Grapefruit"
            )

        self.assertFalse(result["available"])
        self.assertEqual(result["top_descriptors"], [])
        self.assertEqual(result["groups"], [])

    def test_15_group_contribution_consistency(self):
        group_total = sum(
            g["shap_value"]
            for g in self.result["groups"]
        )

        descriptor_total = sum(
            d["shap_value"]
            for d in self.result["all_descriptors"]
        )

        self.assertAlmostEqual(
            group_total, descriptor_total, places=6
        )


if __name__ == "__main__":
    unittest.main()
