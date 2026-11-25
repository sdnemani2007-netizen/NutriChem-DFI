import unittest
from fastapi.testclient import TestClient
from app.main import app
from app.services.alternative_service import AlternativeGenerationService
from app.services.chatbot_service import chatbot_service

class TestPersonalizationAndSafeAlternatives(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)

    def test_01_queried_food_never_in_alternatives(self):
        """Rule 1: Never recommend the queried food (or its variants) as an alternative."""
        test_cases = [
            ("Ibuprofen", "Sweet Navel Oranges", "CYP2C9 enzyme interaction", "moderate", "NSAID"),
            ("Atorvastatin", "Grapefruit", "CYP3A4 inhibition by furanocoumarins", "high", "Statin"),
            ("Warfarin", "Spinach", "Vitamin K antagonism with VKORC1", "high", "Anticoagulant"),
            ("Levothyroxine", "Coffee", "Absorption reduction", "moderate", "Thyroid"),
            ("Ciprofloxacin", "Cow Milk", "Chelation with multivalent cations", "high", "Fluoroquinolone"),
        ]

        for drug, food, mech, sev, cat in test_cases:
            alts = AlternativeGenerationService.generate_alternatives(
                drug_name=drug,
                queried_food=food,
                mechanism=mech,
                severity=sev,
                interaction_category=cat,
                risk="unsafe"
            )
            food_lower = food.lower()
            for alt in alts:
                alt_name_lower = alt["name"].lower()
                self.assertNotIn(
                    food_lower,
                    alt_name_lower,
                    f"Queried food '{food}' should not appear in alternative '{alt['name']}' for {drug}"
                )

        # Test via /api/predict endpoint
        res = self.client.post("/api/predict", json={
            "drug_name": "Ibuprofen",
            "food_name": "Sweet Navel Oranges"
        })
        self.assertEqual(res.status_code, 200)
        data = res.json()
        alt_names = [a["name"].lower() for a in data.get("alternatives", [])]
        self.assertFalse(any("orange" in name for name in alt_names), "Orange should not be recommended when analyzing Oranges")

    def test_02_safe_interaction_returns_no_safer_alternatives_required(self):
        """Rule 2: If interaction is already considered safe, return 'No safer alternatives required'."""
        safe_pairs = [
            ("Paracetamol", "Pineapple"),
            ("Metformin", "Rice"),
            ("Amoxicillin", "Apples"),
        ]

        for drug, food in safe_pairs:
            alts = AlternativeGenerationService.generate_alternatives(
                drug_name=drug,
                queried_food=food,
                risk="safe",
                severity="COMPATIBLE"
            )
            self.assertEqual(len(alts), 1)
            self.assertEqual(alts[0]["name"], "No safer alternatives required")
            self.assertIn("already considered safe", alts[0]["reason"].lower())

        # Test via API predict
        res = self.client.post("/api/predict", json={
            "drug_name": "Paracetamol",
            "food_name": "Pineapple"
        })
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["risk"], "safe")
        self.assertEqual(len(data["alternatives"]), 1)
        self.assertEqual(data["alternatives"][0]["name"], "No safer alternatives required")

        # Test Metformin + Rice via API predict
        res2 = self.client.post("/api/predict", json={
            "drug_name": "Metformin",
            "food_name": "Rice"
        })
        self.assertEqual(res2.status_code, 200)
        data2 = res2.json()
        self.assertEqual(data2["risk"], "safe")
        self.assertEqual(data2["alternatives"][0]["name"], "No safer alternatives required")

    def test_03_mechanism_specific_alternatives_and_plain_language(self):
        """Rule 3 & 4: Alternatives must address the specific mechanism with plain language explanations."""
        # 1. Warfarin + Spinach (Vitamin K)
        alts_warfarin = AlternativeGenerationService.generate_alternatives(
            drug_name="Warfarin",
            queried_food="Spinach",
            mechanism="Dietary vitamin K antagonizes warfarin's inhibition of VKORC1, decreasing anticoagulant efficacy.",
            severity="HIGH",
            risk="unsafe"
        )
        names_warfarin = [a["name"] for a in alts_warfarin]
        self.assertTrue(any(n in names_warfarin for n in ["Cucumbers", "Carrots", "Iceberg Lettuce", "Bell Peppers"]))
        self.assertTrue(all("vitamin k" in a["reason"].lower() or "inr" in a["reason"].lower() for a in alts_warfarin))

        # 2. Atorvastatin + Grapefruit (CYP3A4 / Furanocoumarins)
        alts_statin = AlternativeGenerationService.generate_alternatives(
            drug_name="Atorvastatin",
            queried_food="Grapefruit",
            mechanism="Grapefruit furanocoumarins irreversibly inhibit intestinal CYP3A4, increasing systemic exposure.",
            severity="HIGH",
            risk="unsafe"
        )
        names_statin = [a["name"] for a in alts_statin]
        self.assertTrue(any(n in names_statin for n in ["Sweet Navel Oranges", "Gala Apples", "Strawberries"]))
        self.assertTrue(all("cyp3a4" in a["reason"].lower() or "furanocoumarin" in a["reason"].lower() for a in alts_statin))

        # 3. Levothyroxine + Coffee (Absorption)
        alts_thyroid = AlternativeGenerationService.generate_alternatives(
            drug_name="Levothyroxine",
            queried_food="Coffee",
            mechanism="Coffee reduces intestinal absorption of levothyroxine, leading to therapeutic failure.",
            severity="MODERATE",
            risk="unsafe"
        )
        names_thyroid = [a["name"] for a in alts_thyroid]
        self.assertTrue(any("water" in n.lower() or "separated timing" in n.lower() for n in names_thyroid))

    def test_04_explorer_alternatives_integration(self):
        """Explorer interaction endpoint returns dynamic alternatives."""
        # Unsafe interaction
        res = self.client.get("/api/explorer/interaction/Warfarin/Spinach")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        food_alts = data.get("alternative_foods", [])
        self.assertGreater(len(food_alts), 0)
        names = [a["name"].lower() for a in food_alts]
        self.assertNotIn("spinach", names)
        self.assertTrue(any(n in ["cucumbers", "carrots", "iceberg lettuce", "bell peppers"] for n in names))

        # Safe interaction
        res_safe = self.client.get("/api/explorer/interaction/Paracetamol/Pineapple")
        self.assertEqual(res_safe.status_code, 200)
        data_safe = res_safe.json()
        self.assertEqual(data_safe["alternative_foods"][0]["name"], "No safer alternatives required")

    def test_05_chatbot_personalization_with_patient_profile(self):
        """Chatbot naturally incorporates patient context and responds empathetically in plain language."""
        profile = {
            "id": 881,
            "username": "Alex",
            "age": 68,
            "gender": "Male",
            "conditions": "Type 2 Diabetes, Hypertension"
        }

        res = self.client.post("/api/chatbot/ask", json={
            "message": "Can I eat a small bowl of rice with Metformin?",
            "user_id": 881,
            "patient_profile": profile
        })
        self.assertEqual(res.status_code, 200)
        reply = res.json()["reply"]

        # Plain language and personalization checks
        self.assertNotIn("Direct Answer:", reply)
        self.assertNotIn("Pharmacodynamic modulation", reply)
        self.assertTrue(any(w in reply.lower() for w in ["rice", "metformin", "blood sugar", "portion", "carbohydrate"]))

    def test_06_chatbot_conversational_memory_fever_scenario(self):
        """Multi-turn test: User discusses Paracetamol + Pineapple, then asks 'What if I have fever?'"""
        uid = 882

        # Turn 1: User asks about Paracetamol and Pineapple
        r1 = self.client.post("/api/chatbot/ask", json={
            "message": "Can I take Paracetamol with Pineapple?",
            "user_id": uid
        }).json()
        reply1 = r1["reply"].lower()
        self.assertTrue(any(w in reply1 for w in ["paracetamol", "pineapple", "safe", "interact", "compatible"]))

        # Turn 2: User asks follow-up: "What if I have fever?"
        # The bot should NOT refuse this as a general knowledge query!
        # It must maintain context that user is taking Paracetamol for their fever.
        r2 = self.client.post("/api/chatbot/ask", json={
            "message": "What if I have fever?",
            "user_id": uid,
            "conversation_history": [
                {"role": "user", "text": "Can I take Paracetamol with Pineapple?"},
                {"role": "assistant", "text": r1["reply"]}
            ]
        }).json()

        reply2 = r2["reply"]
        self.assertNotEqual(r2.get("category"), "General Knowledge Question")
        self.assertNotIn("I specialize in medication, food, supplement, and interaction-related guidance and cannot assist with unrelated topics.", reply2)
        
        reply2_lower = reply2.lower()
        self.assertTrue(
            any(w in reply2_lower for w in ["paracetamol", "fever", "temperature", "dose", "pain", "doctor"]),
            f"Expected fever or paracetamol reference, got: {reply2}"
        )
        self.assertNotIn("Direct Answer:", reply2)
        self.assertNotIn("Why:", reply2)

    def test_07_all_required_evaluation_pairs(self):
        """Evaluate the five required test scenarios."""
        # 1. Paracetamol + Pineapple
        res1 = self.client.post("/api/predict", json={"drug_name": "Paracetamol", "food_name": "Pineapple"}).json()
        self.assertEqual(res1["risk"], "safe")
        self.assertEqual(res1["alternatives"][0]["name"], "No safer alternatives required")

        # 2. Metformin + Rice
        res2 = self.client.post("/api/predict", json={"drug_name": "Metformin", "food_name": "Rice"}).json()
        self.assertEqual(res2["risk"], "safe")
        self.assertEqual(res2["alternatives"][0]["name"], "No safer alternatives required")

        # 3. Ibuprofen + Groundnuts
        res3 = self.client.post("/api/predict", json={"drug_name": "Ibuprofen", "food_name": "Groundnuts"}).json()
        alt_names3 = [a["name"].lower() for a in res3["alternatives"]]
        self.assertNotIn("groundnuts", alt_names3)
        self.assertNotIn("peanut", alt_names3)

        # 4. Warfarin + Spinach
        res4 = self.client.post("/api/predict", json={"drug_name": "Warfarin", "food_name": "Spinach"}).json()
        self.assertIn(res4["risk"], ["unsafe", "warning"])
        alt_names4 = [a["name"] for a in res4["alternatives"]]
        self.assertNotIn("Spinach", alt_names4)
        self.assertTrue(any(n in alt_names4 for n in ["Cucumbers", "Carrots", "Iceberg Lettuce", "Bell Peppers"]))

        # 5. Atorvastatin + Grapefruit
        res5 = self.client.post("/api/predict", json={"drug_name": "Atorvastatin", "food_name": "Grapefruit"}).json()
        self.assertIn(res5["risk"], ["unsafe", "warning"])
        alt_names5 = [a["name"] for a in res5["alternatives"]]
        self.assertNotIn("Grapefruit", alt_names5)
        self.assertTrue(any(n in alt_names5 for n in ["Sweet Navel Oranges", "Gala Apples", "Strawberries"]))

if __name__ == "__main__":
    unittest.main()
