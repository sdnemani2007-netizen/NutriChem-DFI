import os
import warnings
import joblib
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional

from app.services.descriptor_service import (
    resolve_compound_smiles,
    compute_18_descriptors,
    generate_canvas_topology,
    DESCRIPTOR_FEATURE_NAMES
)

# Define path to the pre-trained model
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MODEL_PATH = os.path.join(BASE_DIR, "models", "final_lgbm_dfi_model_fixed.pkl")


class ModelService:
    def __init__(self):
        self.model = None
        self.load_model()

    def load_model(self):
        """Loads the pre-trained scikit-learn/LightGBM pipeline and patches compatibility."""
        if os.path.exists(MODEL_PATH):
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    self.model = joblib.load(MODEL_PATH)
                # Patch sklearn 1.6 -> 1.9 compatibility for SimpleImputer if needed
                if hasattr(self.model, "named_steps") and "imputer" in self.model.named_steps:
                    imputer = self.model.named_steps["imputer"]
                    if hasattr(imputer, "_fit_dtype") and not hasattr(imputer, "_fill_dtype"):
                        imputer._fill_dtype = imputer._fit_dtype
                print(f"Successfully loaded ML model from {MODEL_PATH}")
            except Exception as e:
                print(f"Error loading ML model: {e}")
        else:
            print(f"Warning: Model file not found at {MODEL_PATH}.")

    def predict_pair(self, drug_name: str, food_name: str) -> Dict[str, Any]:
        """
        End-to-End ML Prediction Pipeline:
        1. Resolves drug and food names to Canonical SMILES.
        2. Generates the 18 composite RDKit cheminformatics descriptors.
        3. Executes inference through the LightGBM decision forest pipeline.
        4. Generates dynamic 2D planar molecular topologies for the canvas visualizer.
        5. Formats clinical explanation, severity, and alternatives.
        """
        if not self.model:
            raise ValueError("Machine learning model pipeline is not loaded.")

        # 1. Resolve to chemical SMILES
        drug_smiles, resolved_drug, drug_meta = resolve_compound_smiles(drug_name, "drug")
        food_smiles, resolved_food, food_meta = resolve_compound_smiles(food_name, "food")

        # 2. Compute 18 RDKit descriptors
        feats_18 = compute_18_descriptors(drug_smiles, food_smiles)
        df_features = pd.DataFrame([feats_18], columns=DESCRIPTOR_FEATURE_NAMES)

        # 3. Model Inference
        pred_class = int(self.model.predict(df_features)[0])
        probabilities = self.model.predict_proba(df_features)[0] if hasattr(self.model, "predict_proba") else [0.33, 0.33, 0.33]

        # Class 0: Negative/Unsafe, Class 1: Positive/Safe, Class 2: Neutral/Caution
        # LightGBM confidence
        conf_pct = float(probabilities[pred_class] * 100.0)
        conf_str = f"{conf_pct:.1f}%"

        # Calculate Interaction Risk Score out of 100 from LightGBM probabilities & predicted class
        p_unsafe = float(probabilities[0])
        p_safe = float(probabilities[1])
        p_neutral = float(probabilities[2])

        # 4. Map Risk Categories & Clinical Guidance
        if pred_class == 0:
            risk = "unsafe"
            severity = "HIGH / MAJOR"
            verdict = "DANGEROUS // BIOCHEMICAL CONFLICT DETECTED"
            auc_shift = "Significant PK Alteration Predicted"
            bridge_label = "Metabolic / Transporter Competition"
            pathways = drug_meta.get("pathway", ["CYP450 Pathway", "Transporter Efflux"]) + [food_meta.get("mechanism", "Dietary Bioactive Conflict")]
            summary = (
                f"LightGBM cheminformatics analysis predicts an adverse interaction between {drug_name.strip()} and {food_name.strip()} "
                f"(Class 0, Confidence: {conf_str}). The molecular descriptor profile (TPSA={feats_18[0]:.1f}, SMR_VSA={feats_18[1]:.1f}) "
                f"indicates significant likelihood of metabolic inhibition or pharmacokinetic disruption."
            )
            guidance = f"Clinical Action: Exercise caution. Avoid concurrent consumption of {food_name.strip()} with {drug_name.strip()} or consult a clinical pharmacist to establish an appropriate dosing separation window."
            att_scale = 1.0
        elif pred_class == 1:
            risk = "safe"
            severity = "COMPATIBLE"
            verdict = "SAFE // NO PHARMACOKINETIC INTERFERENCE"
            auc_shift = "1.00x AUC (Normal Bioavailability)"
            bridge_label = "Compatible Physicochemical Profile"
            pathways = ["Normal Hepatic First-Pass", "Intact Intestinal Transit", "No Divalent Chelation"]
            summary = (
                f"LightGBM cheminformatics screening predicts no adverse pharmacokinetic interference between {drug_name.strip()} and {food_name.strip()} "
                f"(Class 1, Confidence: {conf_str}). The combined molecular surface area and topological descriptors indicate compatible gastrointestinal absorption."
            )
            guidance = f"Clinical Action: Safe for normal dietary consumption alongside {drug_name.strip()} therapy."
            att_scale = 0.35
        else:
            risk = "neutral"
            severity = "MODERATE / CAUTION"
            verdict = "CAUTION // MONITOR TIMING INTERVAL"
            auc_shift = "Mild Kinetic Fluctuation"
            bridge_label = "Transient Absorption Modulation"
            pathways = ["Standard Clearance Pathway", "Mild GI Motility Variance"]
            summary = (
                f"LightGBM model classifies the combination of {drug_name.strip()} and {food_name.strip()} as neutral/moderate risk "
                f"(Class 2, Confidence: {conf_str}). While no catastrophic enzyme destruction is indicated, minor gastric transit variations may occur."
            )
            guidance = f"Clinical Action: Generally acceptable. If experiencing mild gastrointestinal symptoms, separate medication from meals by 1 to 2 hours."
            att_scale = 0.65

        # True Dynamic Risk Score Computation from ML probabilities, descriptors, and entity variance
        from app.services.theme_prediction_service import compute_risk_score
        risk_score = compute_risk_score(
            risk=risk,
            severity=severity,
            confidence=conf_str,
            drug_name=drug_name.strip(),
            food_name=food_name.strip(),
            probabilities=probabilities,
            descriptors=feats_18,
            evidence_level="ML Estimate"
        )

        # Dynamic Safe Alternatives Engine (Never static or fixed lists)
        from app.services.alternative_service import AlternativeGenerationService
        alternatives = AlternativeGenerationService.generate_alternatives(
            drug_name=drug_name.strip(),
            food_name=food_name.strip(),
            risk=risk,
            severity=severity,
            mechanism=summary,
            pathways=pathways,
            drug_class=drug_meta.get("class", ""),
            food_bioactive=food_meta.get("marker", "")
        )

        # 5. Dynamic 2D Canvas Topologies
        drug_topology = generate_canvas_topology(drug_smiles, drug_name.strip(), f"DRUG • {drug_meta.get('class', 'THERAPEUTIC AGENT')}")
        food_topology = generate_canvas_topology(food_smiles, food_name.strip(), f"FOOD BIOACTIVE • {food_meta.get('marker', 'NUTRIENT')}")

        return {
            "risk": risk,
            "verdict": verdict,
            "riskScore": risk_score,
            "aucShift": auc_shift,
            "severity": severity,
            "confidence": conf_str,
            "bridgeLabel": bridge_label,
            "pathways": pathways[:4],
            "summary": summary,
            "guidance": guidance,
            "drugAttScale": att_scale,
            "foodAttScale": att_scale,
            "drugName": drug_name.strip(),
            "foodName": food_name.strip(),
            "drugMolecule": drug_topology,
            "foodMolecule": food_topology,
            "alternatives": alternatives,
            "source": "ml_model_lgbm",
            "features_18": feats_18
        }


model_service = ModelService()
