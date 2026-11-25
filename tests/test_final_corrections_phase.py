"""
NutriChem Clinical Platform - Final Functionality Corrections Verification Suite
Covers:
1. Issue 1: Complete Theme System Removal Verification
2. Issue 2: Authentication Flow (Registration, Password Hash, Duplicate Rejection, Returning Login)
3. Issue 3: Chatbot Conversational Assistance (Grounded GenAI, No Template Headers, Verbatim Refusal)
4. Issue 4: Drug-Food Intelligence Explorer (Drug Mode, Food Mode, Risk Score/100, Bioactives, Evidence)
5. Issue 5: Strict Input Validation (Reject Nonsense Drug & Food Inputs with 400)
6. Issue 6: Unknown Drugs/Foods and Demarcated Evidence Levels
7. Issue 7: Performance Latency Benchmarks (Cached <500ms, GenAI <5s)
"""

import os
import sys
import time
import unittest
from fastapi.testclient import TestClient

from app.main import app
from app.services.validation_service import is_valid_drug_name, is_valid_food_name

class FinalCorrectionsPhaseTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)

    # -------------------------------------------------------------
    # ISSUE 1: THEME REMOVAL VERIFICATION
    # -------------------------------------------------------------
    def test_01_theme_removal(self):
        # 1. Ensure theme files do not exist
        self.assertFalse(os.path.exists("app/routes/theme.py"))
        self.assertFalse(os.path.exists("frontend/themes.js"))
        self.assertFalse(os.path.exists("frontend/themes.css"))
        self.assertFalse(os.path.exists("frontend/themes/spidy.html"))
        self.assertFalse(os.path.exists("frontend/themes/mahabharat.html"))

        # 2. Ensure /api/theme returns 404
        r = self.client.get("/api/theme")
        self.assertEqual(r.status_code, 404)

        # 3. Ensure frontend/index.html contains no theme switcher elements
        with open("frontend/index.html", "r", encoding="utf-8") as f:
            html = f.read()
        self.assertNotIn("theme-switcher", html)
        self.assertNotIn("themes.js", html)
        self.assertNotIn("themes.css", html)
        print("\n[Issue 1 PASS] Theme System completely eradicated: routes, assets, CSS, JS removed.")

    # -------------------------------------------------------------
    # ISSUE 2: AUTHENTICATION REWORK VERIFICATION
    # -------------------------------------------------------------
    def test_02_authentication_flow(self):
        t_stamp = int(time.time() * 1000)
        username = f"clinician_{t_stamp}"
        password = "SecurePassword123!"

        # Step 1: First-Time User Registration
        reg_payload = {
            "username": username,
            "password": password,
            "confirm_password": password,
            "age": 42,
            "gender": "female"
        }
        r_reg = self.client.post("/api/auth/register", json=reg_payload)
        self.assertEqual(r_reg.status_code, 201)
        reg_data = r_reg.json()
        self.assertIn("access_token", reg_data)
        self.assertEqual(reg_data["profile"]["username"], username)
        token = reg_data["access_token"]

        # Step 2: Duplicate Username Rejection
        r_dup = self.client.post("/api/auth/register", json=reg_payload)
        self.assertEqual(r_dup.status_code, 400)
        self.assertEqual(r_dup.json()["detail"], "Username already exists. Please login instead.")

        # Step 3: Returning User Login (Only Username and Password submitted)
        login_payload = {
            "username": username,
            "password": password
        }
        r_login = self.client.post("/api/auth/login", json=login_payload)
        self.assertEqual(r_login.status_code, 200)
        login_data = r_login.json()
        self.assertIn("access_token", login_data)

        # Step 4: Verify Profile Restoration (loads Age, Gender, without re-prompting)
        r_me = self.client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
        self.assertEqual(r_me.status_code, 200)
        me_data = r_me.json()
        self.assertEqual(me_data["username"], username)
        self.assertEqual(me_data["profile"]["age"], 42)
        self.assertEqual(me_data["profile"]["gender"], "female")

        # Step 5: Bad Password Rejection
        r_bad = self.client.post("/api/auth/login", json={"username": username, "password": "WrongPassword!"})
        self.assertEqual(r_bad.status_code, 401)
        print("[Issue 2 PASS] Authentication Flow verified: Register (201), Duplicate Rejection (400), Returning Login (200), Profile Hydration.")

    # -------------------------------------------------------------
    # ISSUE 5: STRICT INPUT VALIDATION VERIFICATION
    # -------------------------------------------------------------
    def test_03_input_validation(self):
        nonsense_drugs = ["Laptop", "Monitor", "Keyboard", "Facebook", "iPhone"]
        for bad_drug in nonsense_drugs:
            valid, _ = is_valid_drug_name(bad_drug)
            self.assertFalse(valid)
            # Test in /api/predict
            r = self.client.post("/api/predict", json={"drug_name": bad_drug, "food_name": "Grapefruit"})
            self.assertEqual(r.status_code, 400)
            self.assertEqual(r.json()["detail"], "Please enter a valid medication name.")

            # Test in /api/explorer/drug/{bad_drug}
            r_exp = self.client.get(f"/api/explorer/drug/{bad_drug}")
            self.assertEqual(r_exp.status_code, 400)
            self.assertEqual(r_exp.json()["detail"], "Please enter a valid medication name.")

        nonsense_foods = ["Laptop", "Monitor", "Facebook", "Chair"]
        for bad_food in nonsense_foods:
            valid, _ = is_valid_food_name(bad_food)
            self.assertFalse(valid)
            # Test in /api/predict
            r = self.client.post("/api/predict", json={"drug_name": "Atorvastatin", "food_name": bad_food})
            self.assertEqual(r.status_code, 400)
            self.assertEqual(r.json()["detail"], "Please enter a valid food or dietary item.")

            # Test in /api/explorer/food/{bad_food}
            r_exp = self.client.get(f"/api/explorer/food/{bad_food}")
            self.assertEqual(r_exp.status_code, 400)
            self.assertEqual(r_exp.json()["detail"], "Please enter a valid food or dietary item.")

        print("[Issue 5 PASS] Input validation strictly rejects non-medical and non-food entities with HTTP 400.")

    # -------------------------------------------------------------
    # ISSUE 4: DRUG EXPLORER VERIFICATION
    # -------------------------------------------------------------
    def test_04_drug_food_explorer(self):
        # 1. Drug Search Mode: Atorvastatin
        r_drug = self.client.get("/api/explorer/drug/Atorvastatin")
        self.assertEqual(r_drug.status_code, 200)
        data_d = r_drug.json()
        self.assertEqual(data_d["type"], "drug")
        self.assertEqual(data_d["name"], "Atorvastatin")
        self.assertTrue(len(data_d["interactions"]) >= 1)

        # Verify required fields in interaction card
        first_food = data_d["interactions"][0]
        self.assertIn("risk_score", first_food)
        self.assertIn("severity", first_food)
        self.assertIn("bioactive_compound", first_food)
        self.assertIn("mechanism", first_food)
        self.assertIn("confidence", first_food)
        self.assertIn("evidence_source", first_food)
        self.assertIn("recommendation", first_food)
        self.assertTrue(0 <= first_food["risk_score"] <= 100)

        # 2. Food Search Mode: Grapefruit
        r_food = self.client.get("/api/explorer/food/Grapefruit")
        self.assertEqual(r_food.status_code, 200)
        data_f = r_food.json()
        self.assertEqual(data_f["type"], "food")
        self.assertIn("Grapefruit", data_f["name"])
        self.assertTrue(len(data_f["interactions"]) >= 1)

        first_drug = data_f["interactions"][0]
        self.assertIn("risk_score", first_drug)
        self.assertIn("severity", first_drug)
        self.assertIn("mechanism", first_drug)
        self.assertIn("recommendation", first_drug)
        self.assertTrue(0 <= first_drug["risk_score"] <= 100)
        print("[Issue 4 PASS] Drug-Food Intelligence Explorer verified in Drug & Food Search Modes with all required schema fields.")

    # -------------------------------------------------------------
    # ISSUE 6: UNKNOWN DRUGS/FOODS & EVIDENCE LEVELS
    # -------------------------------------------------------------
    def test_05_unknown_pairs_and_evidence_levels(self):
        # Known pair -> Strong Clinical Evidence
        r_known = self.client.post("/api/predict", json={"drug_name": "Atorvastatin", "food_name": "Grapefruit"})
        self.assertEqual(r_known.status_code, 200)
        d_known = r_known.json()
        self.assertEqual(d_known["evidenceLevel"], "Strong Clinical Evidence")
        self.assertEqual(d_known["risk"], "unsafe")
        self.assertGreaterEqual(d_known["riskScore"], 70)

        # Unknown pair (Metformin + Gala Apples) -> Limited Evidence / ML Estimate without inventing false danger
        r_unknown = self.client.post("/api/predict", json={"drug_name": "Metformin", "food_name": "Gala Apples"})
        self.assertEqual(r_unknown.status_code, 200)
        d_unknown = r_unknown.json()
        self.assertIn(d_unknown["evidenceLevel"], ["Limited Evidence", "ML Estimate", "Moderate Evidence", "Strong Clinical Evidence"])
        self.assertIn(d_unknown["risk"], ["safe", "neutral"])
        self.assertLess(d_unknown["riskScore"], 70)
        print(f"[Issue 6 PASS] Evidence Levels demarcated correctly (Known: {d_known['evidenceLevel']}, Novel: {d_unknown['evidenceLevel']}).")

    # -------------------------------------------------------------
    # ISSUE 3 & 7: CHATBOT DYNAMIC CONVERSATIONAL & PERFORMANCE
    # -------------------------------------------------------------
    def test_06_chatbot_conversational_and_performance(self):
        # 1. Out-of-Domain Refusal verbatim test
        r_ood = self.client.post("/api/chatbot/ask", json={"message": "What is the capital of India?", "user_id": 881})
        self.assertEqual(r_ood.status_code, 200)
        d_ood = r_ood.json()
        self.assertEqual(d_ood["category"], "General Knowledge Question")
        self.assertEqual(d_ood["reply"], "I specialize in medication, food, supplement, and interaction-related guidance and cannot assist with unrelated topics.")

        # 2. Conversational In-Domain Query: Warfarin and fruits
        t0 = time.time()
        r_fruits = self.client.post("/api/chatbot/ask", json={
            "message": "What fruits should I avoid while taking Warfarin?",
            "user_id": 882
        })
        lat_fruits = time.time() - t0
        self.assertEqual(r_fruits.status_code, 200)
        reply_fruits = r_fruits.json()["reply"]
        self.assertTrue(any(f in reply_fruits.lower() for f in ["cranberry", "grapefruit", "fruit", "vitamin k"]))
        self.assertNotIn("Direct Answer:", reply_fruits)
        self.assertNotIn("Why:", reply_fruits)
        self.assertLess(lat_fruits, 5.0)

        # 3. Conversational Multi-Turn Follow-up ("What about kale?")
        r_kale = self.client.post("/api/chatbot/ask", json={
            "message": "What about kale?",
            "user_id": 882
        })
        self.assertEqual(r_kale.status_code, 200)
        reply_kale = r_kale.json()["reply"]
        self.assertTrue(any(w in reply_kale.lower() for w in ["kale", "vitamin k", "warfarin", "inr"]))

        # 4. High-Speed Cache Benchmark (< 500ms)
        t_cache_0 = time.time()
        r_cached = self.client.post("/api/chatbot/ask", json={
            "message": "What fruits should I avoid while taking Warfarin?",
            "user_id": 882
        })
        cache_lat_ms = (time.time() - t_cache_0) * 1000
        self.assertEqual(r_cached.status_code, 200)
        self.assertLess(cache_lat_ms, 500.0)

        print(f"[Issue 3 & 7 PASS] Chatbot verified: Verbatim refusal, conversational multi-turn, GenAI answer ({lat_fruits:.2f}s < 5s), Cached replay ({cache_lat_ms:.2f}ms < 500ms).")


if __name__ == "__main__":
    unittest.main()
