"""Offline regression tests for Drug Explorer extraction helpers."""
import unittest

from app.routes.explorer import (
    _extract_food_guidance,
    _is_combination_product,
    _paragraphs,
)


class ExplorerExtractionTests(unittest.TestCase):
    def test_paragraphs_splits_sentences(self):
        parts = _paragraphs(["Take with food. Avoid grapefruit juice."])
        self.assertEqual(len(parts), 2)

    def test_metformin_keeps_relevant_alcohol_and_meal_guidance(self):
        labels = [{
            "openfda": {
                "generic_name": ["METFORMIN HYDROCHLORIDE"],
                "brand_name": ["METFORMIN TABLET"],
            },
            "warnings": [
                "Alcohol is known to potentiate the effect of metformin on lactate metabolism. "
                "Excessive alcohol intake may increase the risk of lactic acidosis. "
                "Calcium channel blockers may interact with some medicines."
            ],
            "dosage_and_administration": [
                "Metformin tablets should be taken with meals to reduce gastrointestinal upset."
            ],
            "precautions": [
                "Inadequate intake of vitamin B12 or calcium may contribute to deficiency."
            ],
        }]
        result = _extract_food_guidance("metformin", labels, 10)
        self.assertEqual(len(result["cautions"]), 2)
        self.assertTrue(all(item["food"] == "Alcohol" for item in result["cautions"]))
        self.assertEqual(len(result["administration_guidance"]), 1)
        self.assertEqual(result["administration_guidance"][0]["category"], "administration_guidance")
        self.assertFalse(any(item["food"] == "Calcium" for item in result["cautions"]))

    def test_warfarin_vitamin_k_consistency_and_filters_genetic_text(self):
        labels = [{
            "openfda": {"generic_name": ["WARFARIN SODIUM"]},
            "warnings": [
                "Eat a normal, balanced diet to maintain a consistent intake of vitamin K. "
                "VKORC1 and CYP2C9 genotype information may affect dose response."
            ],
        }]
        result = _extract_food_guidance("warfarin", labels, 10)
        self.assertEqual(len(result["cautions"]), 1)
        self.assertEqual(result["cautions"][0]["food"], "Vitamin K")
        self.assertNotIn("VKORC1", result["cautions"][0]["effect"])

    def test_combination_product_filter(self):
        self.assertTrue(_is_combination_product(
            ["GLIPIZIDE AND METFORMIN HYDROCHLORIDE"], "metformin"
        ))
        self.assertFalse(_is_combination_product(
            ["METFORMIN HYDROCHLORIDE"], "metformin"
        ))

    def test_empty_result_is_not_claimed_safe(self):
        result = _extract_food_guidance("example", [], 0)
        self.assertEqual(result["food_statements_found"], 0)
        self.assertIn("does not establish", result["neutral"][0]["effect"])


class ExplorerEndpointsIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from fastapi.testclient import TestClient
        from app.main import app
        cls.client = TestClient(app)

    def test_search_endpoint_returns_drugs_and_foods(self):
        res = self.client.get("/api/explorer/search?q=atorv")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIn("results", data)
        self.assertTrue(any(r["name"] == "Atorvastatin" and r["type"] == "drug" for r in data["results"]))

        res_food = self.client.get("/api/explorer/search?q=grap")
        self.assertEqual(res_food.status_code, 200)
        data_food = res_food.json()
        self.assertTrue(any("Grapefruit" in r["name"] and r["type"] == "food" for r in data_food.get("results", [])))

    def test_drug_explorer_returns_all_known_food_interactions(self):
        target_drugs = ["Atorvastatin", "Warfarin", "Ciprofloxacin", "Levothyroxine", "Metformin"]
        for drug in target_drugs:
            res = self.client.get(f"/api/explorer/drug/{drug}")
            self.assertEqual(res.status_code, 200)
            data = res.json()
            self.assertEqual(data["type"], "drug")
            self.assertGreaterEqual(len(data["interactions"]), 3)
            # Verify required fields
            first = data["interactions"][0]
            self.assertIn("food_name", first)
            self.assertIn("bioactive_compound", first)
            self.assertIn("severity", first)
            self.assertIn("mechanism", first)
            self.assertIn("confidence", first)
            self.assertIn("recommendation", first)
            self.assertIn("has_shap", first)

    def test_food_explorer_returns_all_affected_drugs(self):
        target_foods = ["Grapefruit", "Spinach", "Milk", "Coffee", "Alcohol"]
        for food in target_foods:
            res = self.client.get(f"/api/explorer/food/{food}")
            self.assertEqual(res.status_code, 200)
            data = res.json()
            self.assertEqual(data["type"], "food")
            self.assertGreaterEqual(len(data["interactions"]), 3)
            # Verify required fields
            first = data["interactions"][0]
            self.assertIn("drug_name", first)
            self.assertIn("severity", first)
            self.assertIn("mechanism", first)
            self.assertIn("clinical_guidance", first)

    def test_interaction_detail_panel_payload(self):
        res = self.client.get("/api/explorer/interaction/Atorvastatin/Grapefruit")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        # 1. Food
        self.assertEqual(data["food_name"], "Grapefruit")
        # 2. Drug
        self.assertEqual(data["drug_name"], "Atorvastatin")
        # 3. Bioactive compound
        self.assertIn("Bergamottin", data["bioactive_compound"])
        # 4. Severity
        self.assertIn("HIGH", data["severity"])
        # 5. Why interaction occurs (Mechanism)
        self.assertIn("CYP3A4", data["mechanism"])
        # 6. Alternative foods
        self.assertGreaterEqual(len(data["alternative_foods"]), 1)
        # 7. Alternative medications
        self.assertGreaterEqual(len(data["alternative_medications"]), 1)
        # 8. Timing recommendations
        self.assertIn("Contraindication", data["timing_recommendations"])
        # SHAP explainability
        shap = data["shap_explanation"]
        self.assertIn("groups", shap)
        self.assertIn("top_descriptors", shap)
        self.assertIn("plain_english", shap)
        self.assertEqual(len(shap["groups"]), 5)
        self.assertTrue(all("impact_pct" in g for g in shap["groups"]))

    def test_all_knowledge_graph_endpoint(self):
        res = self.client.get("/api/explorer/all")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertGreaterEqual(data["total"], 20)
        self.assertIn("filters", data)
        self.assertIn("severities", data["filters"])
        self.assertIn("drug_classes", data["filters"])
        self.assertIn("food_categories", data["filters"])

    def test_legacy_endpoint_backward_compatibility(self):
        res = self.client.get("/api/explorer/Atorvastatin")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIn("positive", data)
        self.assertIn("negative", data)
        self.assertIn("neutral", data)
        self.assertIn("cautions", data)
        self.assertIn("administration_guidance", data)
        self.assertIsInstance(data["cautions"], list)


if __name__ == "__main__":
    unittest.main()
