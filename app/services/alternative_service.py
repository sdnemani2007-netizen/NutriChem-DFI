"""
Dynamic Mechanism-Specific Safe Alternative Generation Service for NutriChem.
Generates tailored dietary and pharmacological alternatives dynamically derived from:
- Target medication
- Queried food / dietary item
- Interaction mechanism & biological pathways
- Clinical severity & risk classification
- Active bioactive compounds

Rules:
1. Never recommend the queried food (case-insensitive substring & alias filtering).
2. If interaction is already considered safe, returns "No safer alternatives required."
3. Generates mechanism-specific alternatives:
   - Warfarin + Spinach/Greens -> Low Vitamin K produce
   - Atorvastatin + Grapefruit -> Non-furanocoumarin fruits
   - Levothyroxine + Coffee -> Hydration & Chronotherapy spacing
   - Divalent chelation (Cipro/Doxy/Iron + Dairy) -> Unfortified plant beverages & spacing
   - Hyperkalemia (ACEi/ARBs + Bananas/Salt substitutes) -> Low-potassium produce
   - NSAIDs/Metformin + Alcohol -> Non-alcoholic soothing alternatives
   - MAOIs + Aged Cheese -> Fresh unaged proteins
4. Explains clearly why alternatives are safer in simple, accessible language.
"""
import re
from typing import List, Dict, Any, Optional

class AlternativeGenerationService:
    @staticmethod
    def _is_same_food(candidate_name: str, queried_food: str) -> bool:
        """Checks if an alternative candidate refers to the same food being queried."""
        if not candidate_name or not queried_food:
            return False
        c_clean = candidate_name.strip().lower()
        q_clean = queried_food.strip().lower()

        # Direct string equality or inclusion
        if c_clean == q_clean or q_clean in c_clean or c_clean in q_clean:
            return True

        # Semantic synonym groups
        synonyms = {
            "groundnut": "peanut", "groundnuts": "peanut", "peanut": "peanut", "peanuts": "peanut",
            "orange": "orange", "oranges": "orange", "sweet orange": "orange", "sweet oranges": "orange",
            "sweet navel orange": "orange", "sweet navel oranges": "orange", "navel orange": "orange",
            "apple": "apple", "apples": "apple", "gala apple": "apple", "gala apples": "apple",
            "spinach": "spinach", "palak": "spinach",
        }
        c_syn = synonyms.get(c_clean)
        q_syn = synonyms.get(q_clean)
        if c_syn and q_syn and c_syn == q_syn:
            return True

        # Strip common adjectives (sweet, navel, fresh, raw, whole, gala, green, black)
        noise_words = {"sweet", "navel", "fresh", "raw", "whole", "gala", "green", "black", "aged", "ripe", "plain", "organic"}
        c_tokens = set(re.findall(r"\b\w+\b", c_clean)) - noise_words
        q_tokens = set(re.findall(r"\b\w+\b", q_clean)) - noise_words

        if c_tokens and q_tokens and (c_tokens & q_tokens):
            return True

        return False

    @classmethod
    def generate_alternatives(
        cls,
        drug_name: str,
        food_name: str = "",
        risk: str = "neutral",
        severity: str = "",
        mechanism: str = "",
        pathways: Optional[List[str]] = None,
        drug_class: str = "",
        food_bioactive: str = "",
        queried_food: Optional[str] = None,
        interaction_category: str = "",
        **kwargs
    ) -> List[Dict[str, str]]:
        if queried_food:
            food_name = queried_food
        """
        Dynamically constructs mechanism-tailored alternatives based on the clinical interaction.
        """
        drug_disp = (drug_name or "Medication").strip().title()
        food_disp = (food_name or "Food").strip().title()
        r_lower = (risk or "").strip().lower()
        sev_upper = (severity or "").strip().upper()

        # RULE 2: If the pairing is already considered safe, no alternatives are required
        if r_lower == "safe" or "COMPATIBLE" in sev_upper:
            return [
                {
                    "name": "No safer alternatives required",
                    "bioactive": "Compatible Dietary Profile",
                    "reason": f"{food_disp} is already considered safe to consume with {drug_disp}. No dietary substitution is needed."
                }
            ]

        # Combine text context for mechanism detection
        path_text = " ".join(pathways or [])
        context_blob = f"{drug_name} {food_name} {mechanism} {path_text} {drug_class} {food_bioactive}".lower()

        candidates: List[Dict[str, str]] = []

        # -------------------------------------------------------------
        # MECHANISM 1: Vitamin K / VKORC1 Antagonism (Anticoagulants)
        # -------------------------------------------------------------
        if any(w in context_blob for w in ["warfarin", "coumadin", "vkorc1", "vitamin k", "phylloquinone", "prothrombin", "inr"]):
            candidates.extend([
                {
                    "name": "Cucumbers (Peeled)",
                    "bioactive": "Low-Vitamin K Cucurbitacin (< 8 mcg/100g)",
                    "reason": "Very low Vitamin K content; provides refreshing crunch without counteracting Warfarin or destabilizing your INR."
                },
                {
                    "name": "Carrots (Raw or Cooked)",
                    "bioactive": "Beta-Carotene & Dietary Fiber (~13 mcg/100g Vitamin K)",
                    "reason": "Contains negligible Vitamin K; supplies essential vitamins without stimulating liver clotting factor synthesis."
                },
                {
                    "name": "Iceberg Lettuce",
                    "bioactive": "Mild Hydration (~24 mcg/100g Vitamin K)",
                    "reason": "Contains a small fraction of the Vitamin K found in dark leafy greens like spinach or kale, keeping blood thinning levels steady."
                },
                {
                    "name": "Bell Peppers (Red or Yellow)",
                    "bioactive": "Ascorbic Acid & Carotenoids (~7 mcg/100g Vitamin K)",
                    "reason": "Rich in Vitamin C and antioxidants with virtually zero Vitamin K interference with your anticoagulation therapy."
                },
                {
                    "name": "Fresh Blueberries",
                    "bioactive": "Anthocyanins & Soluble Fiber (~19 mcg/100g Vitamin K)",
                    "reason": "Safe low-Vitamin K fruit option that does not promote hepatic clotting factor production."
                }
            ])

        # -------------------------------------------------------------
        # MECHANISM 2: CYP3A4 Suicide Inhibition / Furanocoumarins
        # -------------------------------------------------------------
        elif any(w in context_blob for w in ["furanocoumarin", "bergamottin", "cyp3a4", "grapefruit", "pomelo", "seville"]):
            candidates.extend([
                {
                    "name": "Sweet Navel Oranges",
                    "bioactive": "Ascorbic Acid & Hesperidin (Furanocoumarin-Free)",
                    "reason": "Completely free of furanocoumarins; preserves normal gut CYP3A4 enzyme activity, preventing statin blood levels from spiking."
                },
                {
                    "name": "Gala Apples",
                    "bioactive": "Soluble Pectin Fiber & Quercetin",
                    "reason": "Does not inhibit intestinal CYP3A4 enzymes; allows normal statin metabolism and protects against muscle pain and damage."
                },
                {
                    "name": "Fresh Strawberries",
                    "bioactive": "Ellagic Acid & Vitamin C",
                    "reason": "Packed with antioxidants but zero furanocoumarin compounds, ensuring your cholesterol medicine clears safely."
                },
                {
                    "name": "Ripe Bananas",
                    "bioactive": "Potassium & Vitamin B6",
                    "reason": "Heart-healthy fruit option that bypasses intestinal cytochrome P450 pathways entirely."
                }
            ])

        # -------------------------------------------------------------
        # MECHANISM 3: Divalent / Multivalent Cation Chelation
        # -------------------------------------------------------------
        elif any(w in context_blob for w in ["chelat", "divalent", "cation", "calcium", "magnesium", "ca2+", "fe2+", "dmt1", "cipro", "doxy", "tetra", "ferrous"]):
            candidates.extend([
                {
                    "name": "Unfortified Almond Milk",
                    "bioactive": "Plant Emulsion (Low Free Ionic Calcium)",
                    "reason": "Contains minimal free ionic calcium, preventing the formation of unabsorbable mineral-antibiotic complexes in your stomach."
                },
                {
                    "name": "Pure Spring Water",
                    "bioactive": "Neutral H2O Vehicle",
                    "reason": "The ideal beverage to take with medications; ensures full tablet dissolution without binding to antibiotic molecules."
                },
                {
                    "name": "Dosing Separation Window (2h Before / 4h After)",
                    "bioactive": "Dosing Chronotherapy Schedule",
                    "reason": "Allows your medication to be fully absorbed into your bloodstream before you enjoy dairy or calcium-rich foods."
                },
                {
                    "name": "Oat Milk (Unfortified)",
                    "bioactive": "Beta-Glucan Plant Beverage",
                    "reason": "Provides creamy texture without high levels of dissolved calcium ions that trap antibiotic molecules."
                }
            ])

        # -------------------------------------------------------------
        # MECHANISM 4: Renal Potassium Retention / Hyperkalemia
        # -------------------------------------------------------------
        elif any(w in context_blob for w in ["potassium", "hyperkalemia", "aldosterone", "ace inhibitor", "arb", "lisinopril", "losartan", "spironolactone", "k+"]):
            candidates.extend([
                {
                    "name": "Gala Apples",
                    "bioactive": "Soluble Pectin Fiber (~107 mg K/100g)",
                    "reason": "Naturally low in potassium; avoids overloading your bloodstream when medications reduce kidney potassium excretion."
                },
                {
                    "name": "Fresh Blueberries",
                    "bioactive": "Flavonoid Antioxidants (~77 mg K/100g)",
                    "reason": "Very low potassium density; protects cardiovascular health without increasing hyperkalemia or arrhythmia risks."
                },
                {
                    "name": "Watermelon Slices",
                    "bioactive": "Lycopene & High Water Content (~112 mg K/100g)",
                    "reason": "Hydrating fruit with low potassium concentration per serving that is easily managed by the kidneys."
                },
                {
                    "name": "Garlic & Herb Seasoning (Zero KCl)",
                    "bioactive": "Culinary Herbs (No Added Potassium)",
                    "reason": "Delicious alternative to potassium chloride 'No-Salt' substitutes, protecting your heart rhythm."
                }
            ])

        # -------------------------------------------------------------
        # MECHANISM 5: MAOI Tyramine Hypertensive Crisis
        # -------------------------------------------------------------
        elif any(w in context_blob for w in ["tyramine", "maoi", "phenelzine", "nardil", "pressor amine", "aged cheese"]):
            candidates.extend([
                {
                    "name": "Fresh Cottage Cheese or Ricotta",
                    "bioactive": "Fresh Dairy Protein (< 1 mg Tyramine/100g)",
                    "reason": "Unaged and unfermented dairy with virtually no tyramine, completely preventing dangerous blood pressure surges."
                },
                {
                    "name": "Fresh Mozzarella",
                    "bioactive": "Unfermented Curd",
                    "reason": "Prepared fresh without bacterial aging; free from the biogenic amines that interact with MAO inhibitors."
                },
                {
                    "name": "Fresh Roasted Chicken Breast",
                    "bioactive": "Lean Fresh Protein (Non-aged)",
                    "reason": "Freshly cooked meat that does not undergo curing or fermentation, keeping blood pressure stable."
                }
            ])

        # -------------------------------------------------------------
        # MECHANISM 6: Gastric Erosion, Alcohol & Hepatic Stress
        # -------------------------------------------------------------
        elif any(w in context_blob for w in ["ethanol", "alcohol", "gastric", "mucosal", "lactic acidosis", "nsaid", "ibuprofen", "metformin"]):
            candidates.extend([
                {
                    "name": "Sparkling Apple Cider (0.0% Alcohol)",
                    "bioactive": "Carbonated Fruit Essence (Zero Ethanol)",
                    "reason": "Refreshing festive drink with zero alcohol, preventing stomach lining erosion and liver metabolic stress."
                },
                {
                    "name": "Whole Grain Oatmeal",
                    "bioactive": "Beta-Glucan Mucosal Buffer",
                    "reason": "Forms a protective coating over your stomach lining to buffer against medication irritation."
                },
                {
                    "name": "Iced Chamomile or Peppermint Tea",
                    "bioactive": "Apigenin & Soothing Terpenes",
                    "reason": "Gentle on the stomach and does not interfere with liver clearance enzymes or blood sugar control."
                }
            ])

        # -------------------------------------------------------------
        # MECHANISM 7: Thyroid Hormone Absorption Interference
        # -------------------------------------------------------------
        elif any(w in context_blob for w in ["levothyroxine", "synthroid", "thyroid", "coffee", "espresso", "caffeine", "chlorogenic"]):
            candidates.extend([
                {
                    "name": "Full Glass of Plain Water",
                    "bioactive": "Pure H2O Solvent",
                    "reason": "Allows your thyroid tablet to dissolve and absorb completely in the stomach without coffee acids binding to it."
                },
                {
                    "name": "Separated Timing Schedule (60+ Min Delay)",
                    "bioactive": "Chronotherapy Dosing Interval",
                    "reason": "Wait 60 minutes after taking your levothyroxine tablet before having coffee, ensuring 100% absorption before caffeine or chlorogenic acids enter the gut."
                },
                {
                    "name": "Herbal Peppermint Infusion (Post 1-Hour)",
                    "bioactive": "Mild Herbal Beverage",
                    "reason": "Warm comforting beverage that can be safely enjoyed once your morning medication has already absorbed."
                }
            ])

        # -------------------------------------------------------------
        # MECHANISM 8: General Dietary & Fruit Alternatives Fallback
        # -------------------------------------------------------------
        else:
            # If food looks like a fruit or beverage, provide non-interacting options
            candidates.extend([
                {
                    "name": "Gala Apples",
                    "bioactive": "Soluble Pectin & Mild Polyphenols",
                    "reason": f"A widely compatible, low-reactivity fruit that does not disrupt {drug_disp} metabolism or gut transit."
                },
                {
                    "name": "Fresh Strawberries",
                    "bioactive": "Ellagic Acid & Vitamin C",
                    "reason": f"Gentle on digestion and free of enzyme-blocking compounds that could alter {drug_disp} levels."
                },
                {
                    "name": "Pure Spring Water",
                    "bioactive": "Neutral Hydration",
                    "reason": f"Optimal beverage to accompany {drug_disp}, eliminating beverage-related absorption delays."
                },
                {
                    "name": "Peeled Cucumbers",
                    "bioactive": "Hydration & Mineral Balance",
                    "reason": f"Neutral, easily tolerated dietary choice with minimal enzymatic interaction potential."
                }
            ])

        # RULE 1: Never recommend the queried food
        filtered: List[Dict[str, str]] = []
        for cand in candidates:
            if not cls._is_same_food(cand["name"], food_name):
                filtered.append(cand)

        # Return top 2-3 distinct, mechanism-specific alternatives
        return filtered[:3] if filtered else [
            {
                "name": "Pure Spring Water",
                "bioactive": "Neutral Vehicle",
                "reason": f"Safe neutral fluid that ensures complete absorption of {drug_disp} without dietary interference."
            }
        ]
