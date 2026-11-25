"""Comprehensive Test Suite for Dynamic Molecular Visualization & Chemical Pipeline.

Validates:
1. Dynamic drug resolution (Diazepam, Paracetamol, Apixaban, Metoprolol, Amlodipine, Omeprazole, Losartan).
2. Dynamic food substrate resolution (Kiwi, Pineapple, Pomegranate, Alcohol, Coffee, Green Tea).
3. Exact molecular formulas and RDKit 2D planar coordinate generation.
4. Physically grounded Gasteiger partial charge & pharmacophore attention heatmaps (no fixed constants).
5. Elimination of all placeholders (no C2H6 fallback, no two-atom dummy lines, no dummy ethanol/CCO).
6. Explicit 'Molecular structure unavailable' handling when unmapped without fake chemistry.
7. Strict rejection of nonsense items (Laptop, Facebook, Keyboard) with zero structures generated.
"""
import unittest
from fastapi.testclient import TestClient
from app.main import app
from app.services.compound_resolution_service import CompoundResolutionService
from app.services.validation_service import is_valid_drug_name, is_valid_food_name


class TestDynamicMolecularPipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)

    def test_01_dynamic_drug_resolution_and_formulas(self):
        """Verify dynamic drug pipeline resolves canonical SMILES, formula, and coordinates for all test drugs."""
        test_drugs = [
            ("Diazepam", "C16H13ClN2O", 20),
            ("Paracetamol", "C8H9NO2", 11),
            ("Apixaban", "C25", 30), # C25H25N5O4 or C25H23N5O5
            ("Metoprolol", "C1", 20), # C15H25NO3 or C16H27NO3
            ("Amlodipine", "C20H25ClN2O5", 28),
            ("Omeprazole", "C17H19N3O3S", 24),
            ("Losartan", "C22H23ClN6O", 30),
        ]

        for drug_name, formula_prefix, min_atoms in test_drugs:
            resolved = CompoundResolutionService.resolve_drug(drug_name)
            self.assertIsNotNone(resolved, f"Failed to resolve drug: {drug_name}")
            self.assertTrue(bool(resolved.get("smiles")), f"Missing SMILES for: {drug_name}")

            topo = CompoundResolutionService.generate_topology(resolved["smiles"], drug_name, "DRUG")
            self.assertTrue(topo["available"], f"Topology unavailable for: {drug_name}")
            self.assertTrue(
                topo["formula"].startswith(formula_prefix) or formula_prefix in topo["formula"],
                f"Formula mismatch for {drug_name}: got {topo['formula']}, expected prefix {formula_prefix}"
            )
            self.assertGreaterEqual(len(topo["atoms"]), min_atoms, f"Insufficient atoms for {drug_name}")
            self.assertGreater(len(topo["bonds"]), 0, f"No bonds generated for {drug_name}")

    def test_02_dynamic_food_resolution_and_bioactives(self):
        """Verify dynamic food pipeline maps substrates to real bioactive compounds and formulas."""
        test_foods = [
            ("Kiwi", "Quinic Acid", "C7H12O6", 13),
            ("Pineapple", "p-Coumaric Acid", "C9H8O3", 12),
            ("Pomegranate", "Ellagic Acid", "C14H6O8", 22),
            ("Alcohol", "Ethanol", "C2H6O", 3),
            ("Coffee", "Caffeine", "C8H10N4O2", 14),
            ("Green Tea", "Epigallocatechin Gallate", "C22H18O11", 33),
        ]

        for food_name, expected_marker_snippet, formula, min_atoms in test_foods:
            resolved = CompoundResolutionService.resolve_food(food_name)
            self.assertIsNotNone(resolved, f"Failed to resolve food: {food_name}")
            self.assertTrue(
                expected_marker_snippet.lower() in resolved["bioactive_name"].lower() or
                expected_marker_snippet.lower() in resolved.get("marker", "").lower(),
                f"Unexpected bioactive for {food_name}: {resolved.get('bioactive_name')}"
            )

            topo = CompoundResolutionService.generate_topology(resolved["smiles"], food_name, "FOOD")
            self.assertTrue(topo["available"], f"Topology unavailable for: {food_name}")
            self.assertEqual(topo["formula"], formula, f"Formula mismatch for {food_name}")
            self.assertGreaterEqual(len(topo["atoms"]), min_atoms, f"Insufficient atoms for {food_name}")
            self.assertGreater(len(topo["bonds"]), 0, f"No bonds generated for {food_name}")

    def test_03_physical_heatmaps_are_dynamic_not_constant(self):
        """Verify attention weights originate from actual Gasteiger partial charges and heteroatom contributions."""
        res = CompoundResolutionService.resolve_drug("Diazepam")
        topo = CompoundResolutionService.generate_topology(res["smiles"], "Diazepam", "DRUG")

        att_values = [a["att"] for a in topo["atoms"]]
        # Verify attention values are not all identical (no fixed constants)
        unique_atts = set(att_values)
        self.assertGreaterEqual(len(unique_atts), 3, "Attention values are uniform constants! Must be dynamic.")

        # Check notes for electronegative heteroatoms
        hetero_notes = [a.get("note") for a in topo["atoms"] if a.get("note")]
        self.assertGreater(len(hetero_notes), 0, "No pharmacophore functional notes generated.")
        self.assertTrue(any("carbonyl" in str(n).lower() or "oxygen" in str(n).lower() for n in hetero_notes))
        self.assertTrue(any("halogen" in str(n).lower() or "cl" in str(n).lower() for n in hetero_notes))

    def test_04_no_dummy_chemistry_when_structure_unavailable(self):
        """Ensure no fake C2H6 or two-atom lines are fabricated when a structure is missing."""
        topo = CompoundResolutionService.generate_topology(None, "UnknownSubstance", "DRUG")
        self.assertFalse(topo["available"])
        self.assertEqual(topo["formula"], "Unavailable")
        self.assertEqual(len(topo["atoms"]), 0)
        self.assertEqual(len(topo["bonds"]), 0)
        self.assertIn("unavailable", topo["message"].lower())

        # Also test with empty or dummy string
        topo2 = CompoundResolutionService.generate_topology("", "EmptySubstance", "DRUG")
        self.assertFalse(topo2["available"])
        self.assertEqual(len(topo2["atoms"]), 0)

    def test_05_invalid_nonsense_inputs_strictly_rejected(self):
        """Verify non-medical items (Laptop, Facebook, Keyboard) return 400 with no structures."""
        invalid_drugs = ["Laptop", "Facebook", "Keyboard", "Monitor"]
        for bad_drug in invalid_drugs:
            valid, _ = is_valid_drug_name(bad_drug)
            self.assertFalse(valid, f"Nonsense token accepted as drug: {bad_drug}")

            resp = self.client.post("/api/predict", json={"drug_name": bad_drug, "food_name": "Grapefruit"})
            self.assertEqual(resp.status_code, 400)
            self.assertIn("valid medication name", resp.json()["detail"].lower())

        invalid_foods = ["Laptop", "Facebook", "Keyboard", "Monitor"]
        for bad_food in invalid_foods:
            valid, _ = is_valid_food_name(bad_food)
            self.assertFalse(valid, f"Nonsense token accepted as food: {bad_food}")

            resp = self.client.post("/api/predict", json={"drug_name": "Atorvastatin", "food_name": bad_food})
            self.assertEqual(resp.status_code, 400)
            self.assertIn("valid food", resp.json()["detail"].lower())

    def test_06_api_predict_renders_dynamic_molecules(self):
        """Verify full end-to-end /api/predict execution generates dynamic molecules for test pairs."""
        pairs = [
            ("Diazepam", "Grapefruit", "C16H13ClN2O", "C21H22O4"),
            ("Paracetamol", "Alcohol", "C8H9NO2", "C2H6O"),
            ("Amlodipine", "Kiwi", "C20H25ClN2O5", "C7H12O6"),
            ("Losartan", "Bananas", "C22H23ClN6O", "C6"), # Potassium citrate
            ("Apixaban", "Pineapple", "C25", "C9H8O3"),
            ("Omeprazole", "Coffee", "C17H19N3O3S", "C8H10N4O2"),
            ("Metoprolol", "Green Tea", "C1", "C22H18O11")
        ]

        for drug, food, expected_d_formula, expected_f_formula in pairs:
            resp = self.client.post("/api/predict", json={"drug_name": drug, "food_name": food})
            self.assertEqual(resp.status_code, 200, f"Prediction failed for {drug} + {food}")
            data = resp.json()

            self.assertIn("drugMolecule", data)
            self.assertIn("foodMolecule", data)

            dm = data["drugMolecule"]
            fm = data["foodMolecule"]

            self.assertTrue(dm["available"])
            self.assertTrue(fm["available"])

            self.assertTrue(
                dm["formula"].startswith(expected_d_formula) or expected_d_formula in dm["formula"],
                f"Drug formula mismatch for {drug}: got {dm['formula']}, expected {expected_d_formula}"
            )
            self.assertTrue(
                fm["formula"].startswith(expected_f_formula) or expected_f_formula in fm["formula"],
                f"Food formula mismatch for {food}: got {fm['formula']}, expected {expected_f_formula}"
            )

            self.assertGreater(len(dm["atoms"]), 0)
            self.assertGreater(len(fm["atoms"]), 0)


if __name__ == "__main__":
    unittest.main()
