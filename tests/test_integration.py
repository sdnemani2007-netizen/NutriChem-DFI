"""
Integration test suite for NutriChem production API endpoints.
Tests:
- /api/predict (Clinical monographs, Molecule generation, Alternatives)
- /api/auth/login and /login (Password and guest login, JWT token issuance)
- /api/history/save and /api/history/{user_id} (Data persistence)
- /api/analytics/{user_id} (Risk distributions)
- /api/chatbot/ask (Grounded AI Pharmacist)
"""
import unittest
import time
from fastapi.testclient import TestClient
from app.main import app

class NutriChemIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)

    def test_health_check(self):
        resp = self.client.get("/health")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()["status"], "ok")

    def test_guest_login_persists_user(self):
        payload = {"name": "Test Patient", "age": 45, "gender": "Female"}
        resp = self.client.post("/api/auth/login", json=payload)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertIn("access_token", data)
        self.assertEqual(data["token_type"], "bearer")
        self.assertGreater(data["user_id"], 0)
        self.assertEqual(data["profile"]["name"], "Test Patient")
        self.assertEqual(data["profile"]["age"], 45)

    def test_predict_atorvastatin_grapefruit(self):
        payload = {"drug_name": "Atorvastatin", "food_name": "Grapefruit Juice"}
        resp = self.client.post("/api/predict", json=payload)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data["risk"], "unsafe")
        self.assertIn("CYP3A4", data["bridgeLabel"])
        self.assertGreater(len(data["alternatives"]), 0)
        self.assertEqual(data["drugMolecule"]["name"], "Atorvastatin")
        self.assertGreater(len(data["drugMolecule"]["atoms"]), 0)
        self.assertGreater(len(data["drugMolecule"]["bonds"]), 0)

    def test_predict_ciprofloxacin_milk(self):
        payload = {"drug_name": "Ciprofloxacin", "food_name": "Whole Milk"}
        resp = self.client.post("/api/predict", json=payload)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data["risk"], "unsafe")
        self.assertIn("Chelation", data["bridgeLabel"])
        self.assertGreater(len(data["alternatives"]), 0)

    def test_predict_ferrous_sulfate_sweet_oranges_synergy(self):
        payload = {"drug_name": "Ferrous Sulfate", "food_name": "Sweet Navel Oranges"}
        resp = self.client.post("/api/predict", json=payload)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data["risk"], "safe")
        self.assertIn("Ascorbate Synergy", data["bridgeLabel"])

    def test_history_save_and_retrieve(self):
        # 1. Login guest
        login_resp = self.client.post("/login", json={"name": "HistoryTester", "age": 50, "gender": "Male"})
        uid = login_resp.json()["user_id"]

        # 2. Save history item
        hist_payload = {
            "user_id": uid,
            "drug_name": "Warfarin",
            "food_name": "Spinach",
            "prediction_category": "unsafe",
            "score": 98.0,
            "colour": "red",
            "explanation_summary": "Major Antagonism - Drop in INR"
        }
        save_resp = self.client.post("/api/history/save", json=hist_payload)
        self.assertEqual(save_resp.status_code, 201)

        # 3. Retrieve history
        get_resp = self.client.get(f"/api/history/{uid}")
        self.assertEqual(get_resp.status_code, 200)
        history_data = get_resp.json()
        self.assertGreater(history_data["total_records"], 0)
        item = history_data["history"][0]
        self.assertEqual(item["drug"], "Warfarin")
        self.assertEqual(item["food"], "Spinach")
        self.assertEqual(item["risk"], "unsafe")

    def test_analytics_reflects_history(self):
        # Login unique user with timestamp to isolate test telemetry
        unique_name = f"AnalyticsUser_{int(time.time() * 1000)}"
        login_resp = self.client.post("/login", json={"name": unique_name, "age": 60, "gender": "Female"})
        uid = login_resp.json()["user_id"]

        # Save an unsafe and a safe record
        self.client.post("/api/history/save", json={
            "user_id": uid, "drug_name": "Atorvastatin", "food_name": "Grapefruit",
            "prediction_category": "unsafe", "colour": "red"
        })
        self.client.post("/api/history/save", json={
            "user_id": uid, "drug_name": "Atorvastatin", "food_name": "Gala Apples",
            "prediction_category": "safe", "colour": "green"
        })

        # Query analytics
        analytics_resp = self.client.get(f"/api/analytics/{uid}")
        self.assertEqual(analytics_resp.status_code, 200)
        stats = analytics_resp.json()
        self.assertEqual(stats["total_analyses"], 2)
        self.assertEqual(stats["unsafe_count"], 1)
        self.assertEqual(stats["safe_count"], 1)

    def test_chatbot_returns_grounded_answer(self):
        payload = {
            "message": "Can I drink milk with Ciprofloxacin?",
            "patient_profile": {"name": "Elena", "age": 42, "gender": "Female"}
        }
        resp = self.client.post("/api/chatbot/ask", json=payload)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertIn("reply", data)
        self.assertIn("tag", data)
        self.assertIn("CHELATION", data["tag"])

if __name__ == "__main__":
    unittest.main()
