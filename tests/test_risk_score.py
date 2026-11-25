import unittest
from fastapi.testclient import TestClient
from app.main import app
from app.services.theme_prediction_service import compute_risk_score

class TestInteractionRiskScore(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)

    def test_compute_risk_score_function_ranges(self):
        # 1. Unsafe interactions (70-100)
        critical_score = compute_risk_score("unsafe", "CRITICAL", "99.5%")
        self.assertGreaterEqual(critical_score, 90)
        self.assertLessEqual(critical_score, 100)

        high_major_score = compute_risk_score("unsafe", "HIGH / MAJOR", "98.4%")
        self.assertGreaterEqual(high_major_score, 70)
        self.assertLessEqual(high_major_score, 100)
        self.assertEqual(high_major_score, 91)  # Exact prompt example match

        # 2. Neutral interactions (40-69)
        neutral_score = compute_risk_score("neutral", "MODERATE / CAUTION", "95.0%")
        self.assertGreaterEqual(neutral_score, 40)
        self.assertLessEqual(neutral_score, 69)
        self.assertEqual(neutral_score, 55)  # Exact prompt example match

        # 3. Safe interactions (0-39)
        safe_score = compute_risk_score("safe", "COMPATIBLE", "96.4%")
        self.assertGreaterEqual(safe_score, 0)
        self.assertLessEqual(safe_score, 39)
        self.assertEqual(safe_score, 12)  # Exact prompt example match

    def test_api_predict_monograph_risk_scores(self):
        # Unsafe pair: Atorvastatin + Grapefruit
        res = self.client.post("/api/predict", json={"drug_name": "Atorvastatin", "food_name": "Grapefruit Juice"})
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["risk"], "unsafe")
        self.assertIn("riskScore", data)
        self.assertIsInstance(data["riskScore"], int)
        self.assertGreaterEqual(data["riskScore"], 70)
        self.assertLessEqual(data["riskScore"], 100)
        self.assertEqual(data["severity"], "HIGH / MAJOR")
        self.assertTrue(data["confidence"].endswith("%"))

        # Neutral pair: Ibuprofen + Coffee
        res = self.client.post("/api/predict", json={"drug_name": "Ibuprofen", "food_name": "Coffee"})
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["risk"], "neutral")
        self.assertIn("riskScore", data)
        self.assertIsInstance(data["riskScore"], int)
        self.assertGreaterEqual(data["riskScore"], 40)
        self.assertLessEqual(data["riskScore"], 69)
        self.assertEqual(data["severity"], "MINOR")
        self.assertTrue(data["confidence"].endswith("%"))

        # Safe pair: Warfarin + Gala Apples
        res = self.client.post("/api/predict", json={"drug_name": "Warfarin", "food_name": "Gala Apples"})
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["risk"], "safe")
        self.assertIn("riskScore", data)
        self.assertIsInstance(data["riskScore"], int)
        self.assertGreaterEqual(data["riskScore"], 0)
        self.assertLessEqual(data["riskScore"], 39)
        self.assertEqual(data["severity"], "COMPATIBLE")
        self.assertTrue(data["confidence"].endswith("%"))

    def test_api_predict_ml_risk_scores(self):
        # Unknown pair processed by LightGBM
        res = self.client.post("/api/predict", json={"drug_name": "Aspirin", "food_name": "Blueberries"})
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIn("riskScore", data)
        self.assertIsInstance(data["riskScore"], int)
        if data["risk"] == "unsafe":
            self.assertGreaterEqual(data["riskScore"], 70)
            self.assertLessEqual(data["riskScore"], 100)
        elif data["risk"] == "neutral":
            self.assertGreaterEqual(data["riskScore"], 40)
            self.assertLessEqual(data["riskScore"], 69)
        else:
            self.assertGreaterEqual(data["riskScore"], 0)
            self.assertLessEqual(data["riskScore"], 39)

    def test_frontend_markup_contains_interaction_risk_score(self):
        with open("frontend/script.js", "r", encoding="utf-8") as f:
            script_content = f.read()
        self.assertIn("Interaction Risk Score", script_content)
        self.assertIn("/100", script_content)
        self.assertNotIn('<span class="gauge-metric-label">PK Shift</span>', script_content)
        # Ensure Severity and Model Conf are preserved
        self.assertIn('<span class="gauge-metric-label">Severity</span>', script_content)
        self.assertIn('<span class="gauge-metric-label">Model Conf.</span>', script_content)

if __name__ == "__main__":
    unittest.main()
