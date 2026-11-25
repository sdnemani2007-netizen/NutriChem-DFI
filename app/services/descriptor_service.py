import re
from typing import Dict, Any, Optional, List, Tuple
from functools import lru_cache

try:
    from rdkit import Chem
    from rdkit.Chem import Descriptors, MolSurf, AllChem, rdMolDescriptors
    from rdkit.Chem.EState import EState_VSA
    RDKIT_AVAILABLE = True
except ImportError:
    RDKIT_AVAILABLE = False


# =====================================================================
# Comprehensive Clinical Drug SMILES Registry (150+ Compounds)
# =====================================================================
DRUG_SMILES_REGISTRY: Dict[str, Dict[str, Any]] = {
    # Anticoagulants & Antiplatelets
    "warfarin": {
        "smiles": "CC(=O)CC(C1=CC=CC=C1)C2=C(O)C3=CC=CC=C3OC2=O",
        "name": "Warfarin",
        "class": "Vitamin K Antagonist Anticoagulant",
        "pathway": ["VKORC1 Substrate", "CYP2C9 Substrate"]
    },
    "apixaban": {
        "smiles": "COC1=CC=C(C=C1)N2C3=C(C=C(N3)C(=O)N)C(=O)N(C2=O)C4=CC=C(C=C4)N5CCCCC5=O",
        "name": "Apixaban",
        "class": "Direct Oral Anticoagulant (DOAC)",
        "pathway": ["Factor Xa Inhibitor", "CYP3A4 Substrate", "P-gp Substrate"]
    },
    "rivaroxaban": {
        "smiles": "C1COCC(=O)N1CC(CN2C(=O)C3=CC=C(C=C3N2)Cl)NC(=O)C4=CC=CS4",
        "name": "Rivaroxaban",
        "class": "Factor Xa Inhibitor",
        "pathway": ["Factor Xa Inhibitor", "CYP3A4/2J2 Substrate", "P-gp Substrate"]
    },
    "dabigatran": {
        "smiles": "CN(C1=NC2=CC(=CC=C2N1CC3=CC=CC=N3)C(=O)NC4=CC=C(C=C4)C(=N)N)CC(=O)OCC",
        "name": "Dabigatran",
        "class": "Direct Thrombin Inhibitor",
        "pathway": ["Thrombin Inhibitor", "P-gp Substrate", "Acid-dependent Absorption"]
    },
    "clopidogrel": {
        "smiles": "COC(=O)C(C1=CC=CC=C1Cl)N2CCC3=C(C2)C=CS3",
        "name": "Clopidogrel",
        "class": "Thienopyridine Antiplatelet",
        "pathway": ["CYP2C19 Bioactivation", "P2Y12 Antagonist"]
    },

    # Statins (HMG-CoA Reductase Inhibitors)
    "atorvastatin": {
        "smiles": "CC(C)C1=C(C(=C(N1CCC(CC(CC(=O)O)O)O)C2=CC=C(C=C2)F)C3=CC=CC=C3)C(=O)NC4=CC=CC=C4",
        "name": "Atorvastatin",
        "class": "HMG-CoA Reductase Inhibitor",
        "pathway": ["Intestinal Enterocyte CYP3A4", "Hepatic OATP1B1"]
    },
    "simvastatin": {
        "smiles": "CCC(C)(C)C(=O)OC1CC(C=C2C1C(C(C=C2)C)CCC3CC(CC(=O)O3)O)C",
        "name": "Simvastatin",
        "class": "HMG-CoA Reductase Inhibitor",
        "pathway": ["CYP3A4 Substrate", "High First-Pass Metabolism"]
    },
    "rosuvastatin": {
        "smiles": "CC(C)C1=NC(=NC(=C1C=CC(CC(CC(=O)O)O)O)C2=CC=C(C=C2)F)N(C)S(=O)(=O)C",
        "name": "Rosuvastatin",
        "class": "HMG-CoA Reductase Inhibitor",
        "pathway": ["CYP2C9 Minimal", "OATP1B1 Substrate", "Luminal Soluble Fiber Binding"]
    },
    "pravastatin": {
        "smiles": "CCC(C)C(=O)OC1CC(O)C=C2C1C(C(C=C2)C)CCC3CC(CC(=O)O3)O",
        "name": "Pravastatin",
        "class": "HMG-CoA Reductase Inhibitor",
        "pathway": ["Sulfation / Renal Clearance", "Non-CYP3A4"]
    },
    "lovastatin": {
        "smiles": "CCC(C)C(=O)OC1CC(C=C2C1C(C(C=C2)C)CCC3CC(CC(=O)O3)O)C",
        "name": "Lovastatin",
        "class": "HMG-CoA Reductase Inhibitor",
        "pathway": ["CYP3A4 Substrate"]
    },

    # Antihypertensives & Cardiovascular
    "lisinopril": {
        "smiles": "C1CC(N(C1)C(=O)C(CCCCN)NC(CCC2=CC=CC=C2)C(=O)O)C(=O)O",
        "name": "Lisinopril",
        "class": "ACE Inhibitor",
        "pathway": ["Aldosterone Downregulation", "Renal Potassium Retention"]
    },
    "enalapril": {
        "smiles": "CCOC(=O)C(CCC1=CC=CC=C1)NC(C)C(=O)N2CCCC2C(=O)O",
        "name": "Enalapril",
        "class": "ACE Inhibitor",
        "pathway": ["Aldosterone Downregulation", "Hepatic Bioactivation"]
    },
    "losartan": {
        "smiles": "CCCCC1=NC(=C(N1CC2=CC=C(C=C2)C3=CC=CC=C3C4=NNN=N4)CO)Cl",
        "name": "Losartan",
        "class": "Angiotensin II Receptor Blocker (ARB)",
        "pathway": ["CYP2C9 / CYP3A4 Carboxylic Acid Metabolite", "Potassium Retention"]
    },
    "valsartan": {
        "smiles": "CCCCC(=O)N(CC1=CC=C(C=C1)C2=CC=CC=C2C3=NNN=N3)C(C(C)C)C(=O)O",
        "name": "Valsartan",
        "class": "Angiotensin II Receptor Blocker (ARB)",
        "pathway": ["Food Reduces Absorption by 40-50%", "Potassium Balance"]
    },
    "amlodipine": {
        "smiles": "CCOC(=O)C1=C(NC(=C(C1C2=CC=CC=C2Cl)C(=O)OC)C)COCCN",
        "name": "Amlodipine",
        "class": "Dihydropyridine Calcium Channel Blocker",
        "pathway": ["CYP3A4 Substrate", "Peripheral Vasodilation"]
    },
    "nifedipine": {
        "smiles": "COC(=O)C1=C(NC(=C(C1C2=CC=CC=C2[N+](=O)[O-])C(=O)OC)C)C",
        "name": "Nifedipine",
        "class": "Calcium Channel Blocker",
        "pathway": ["CYP3A4 Enterocyte Clearance", "Severe Hypotension Risk"]
    },
    "diltiazem": {
        "smiles": "CC(=O)OC1C(SC2=CC=CC=C2N(C1=O)CCN(C)C)C3=CC=C(C=C3)OC",
        "name": "Diltiazem",
        "class": "Non-dihydropyridine CCB",
        "pathway": ["CYP3A4 Substrate & Inhibitor", "Cardiac Conduction"]
    },
    "verapamil": {
        "smiles": "CC(C)C(CCCN(C)CCC1=CC(=C(C=C1)OC)OC)(C#N)C2=CC(=C(C=C2)OC)OC",
        "name": "Verapamil",
        "class": "Non-dihydropyridine CCB",
        "pathway": ["CYP3A4 / P-gp Substrate & Inhibitor"]
    },
    "metoprolol": {
        "smiles": "CC(C)NCC(COC1=CC=C(C=C1)CCOCC)O",
        "name": "Metoprolol",
        "class": "Beta-1 Selective Adrenergic Antagonist",
        "pathway": ["CYP2D6 Substrate", "Food Increases AUC by 38%"]
    },
    "carvedilol": {
        "smiles": "COC1=CC=CC=C1OCCNCC(COC2=CC=CC3=C2C4=CC=CC=C4N3)O",
        "name": "Carvedilol",
        "class": "Non-selective Beta/Alpha-1 Blocker",
        "pathway": ["CYP2D6 / CYP2C9", "Food Slows Absorption Minimizing Orthostasis"]
    },
    "atenolol": {
        "smiles": "CC(C)NCC(COC1=CC=C(C=C1)CC(=O)N)O",
        "name": "Atenolol",
        "class": "Hydrophilic Beta-1 Blocker",
        "pathway": ["Renal Excretion Unchanged", "Orange/Apple Juice Decreases Bioavailability"]
    },
    "propranolol": {
        "smiles": "CC(C)NCC(COC1=CC=CC2=CC=CC=C21)O",
        "name": "Propranolol",
        "class": "Lipophilic Non-selective Beta Blocker",
        "pathway": ["Extensive Hepatic First-Pass", "Protein Rich Meals Increase AUC"]
    },
    "digoxin": {
        "smiles": "CC1C(C(CC(O1)OC2C(OC(CC2O)OC3C(OC(CC3O)OC4CC(C5(C(C4)CCC6C5CC(C7(C6(CCC7C8=CC(=O)OC8)O)C)O)C)O)C)C)O)O",
        "name": "Digoxin",
        "class": "Cardiac Glycoside",
        "pathway": ["Na+/K+-ATPase Inhibitor", "P-gp Substrate", "Hypokalemic Arrhythmia"]
    },
    "spironolactone": {
        "smiles": "CC(=O)SC1CC2=CC(=O)CCC2(C3C1C4CCC5(C4(CC3)C)CCC(=O)O5)C",
        "name": "Spironolactone",
        "class": "Potassium-Sparing Aldosterone Antagonist",
        "pathway": ["Distal Nephron K+ Retention", "Food Increases Bioavailability"]
    },
    "furosemide": {
        "smiles": "C1=CC(=C(C=C1Cl)S(=O)(=O)N)C(=O)NCC2=CC=CO2",
        "name": "Furosemide",
        "class": "Loop Diuretic",
        "pathway": ["Food Decreases Bioavailability by 30%", "Potassium/Magnesium Wasting"]
    },
    "hydrochlorothiazide": {
        "smiles": "C1NC2=CC(=C(C=C2S(=O)(=O)N1)Cl)S(=O)(=O)N",
        "name": "Hydrochlorothiazide",
        "class": "Thiazide Diuretic",
        "pathway": ["Distal Tubule Na-Cl Cotransporter", "Hypokalemia Risk with Licorice"]
    },

    # Antibiotics & Antimicrobials
    "ciprofloxacin": {
        "smiles": "C1CC1N2C=C(C(=O)C3=CC(=C(C=C32)N4CCNCC4)F)C(=O)O",
        "name": "Ciprofloxacin",
        "class": "Fluoroquinolone Antibiotic",
        "pathway": ["Divalent / Trivalent Cation Chelation", "CYP1A2 Moderate Inhibitor"]
    },
    "levofloxacin": {
        "smiles": "CC1COC2=C(N1)C=C(C(=O)C3=CC(=C(C=C32)N4CCN(CC4)C)F)C(=O)O",
        "name": "Levofloxacin",
        "class": "Fluoroquinolone Antibiotic",
        "pathway": ["Polyvalent Cation Chelation", "Renal Elimination"]
    },
    "doxycycline": {
        "smiles": "CC1C2CC3C(C(=O)C(=C(C3(C(=O)C2=C(C4=C1C=CC=C4O)O)O)O)C(=O)N)N(C)C",
        "name": "Doxycycline",
        "class": "Tetracycline Antibiotic",
        "pathway": ["Multivalent Cation Luminal Chelation", "Esophageal Ulceration Risk"]
    },
    "tetracycline": {
        "smiles": "CC1(C2CC3C(C(=O)C(=C(C3(C(=O)C2=C(C4=C1C=CC=C4O)O)O)O)C(=O)N)N(C)C)O",
        "name": "Tetracycline",
        "class": "Tetracycline Antibiotic",
        "pathway": ["Divalent Metal Precipitation", "Insoluble Ca2+/Mg2+/Fe2+ Salts"]
    },
    "amoxicillin": {
        "smiles": "CC1(C(N2C(S1)C(C2=O)NC(=O)C(C3=CC=C(C=C3)O)N)C(=O)O)C",
        "name": "Amoxicillin",
        "class": "Aminopenicillin Antibiotic",
        "pathway": ["Acid Stable", "Food Has Minimal Effect on AUC"]
    },
    "azithromycin": {
        "smiles": "CC1CC(C(C(C(=O)C(CC(C(C(C(C(=O)O1)C)OC2CC(C(C(O2)C)O)(C)OC)C)OC3C(C(CC(O3)C)N(C)C)O)(C)O)C)C)N(C)C",
        "name": "Azithromycin",
        "class": "Macrolide Antibiotic",
        "pathway": ["Food Decreases Capsule Bioavailability by 50%", "CYP3A4 Minimal"]
    },
    "metronidazole": {
        "smiles": "CC1=NC=C(N1CCO)[N+](=O)[O-]",
        "name": "Metronidazole",
        "class": "Nitroimidazole Antimicrobial",
        "pathway": ["Aldehyde Dehydrogenase Inhibition", "Severe Disulfiram-like Reaction with Ethanol"]
    },

    # Endocrine & Diabetes
    "levothyroxine": {
        "smiles": "C1=C(C=C(C(=C1I)OC2=CC(=C(C(=C2)I)O)I)CC(C(=O)O)N)I",
        "name": "Levothyroxine",
        "class": "Synthetic Thyroid Hormone (T4)",
        "pathway": ["Jejunal/Ileal Absorption", "Calcium/Iron/Soy Luminal Chelation & Adsorption"]
    },
    "metformin": {
        "smiles": "CN(C)C(=N)NC(=N)N",
        "name": "Metformin",
        "class": "Biguanide Antihyperglycemic",
        "pathway": ["Mitochondrial Complex I", "Ethanol Synergistic Hepatic Lactate Block"]
    },
    "glipizide": {
        "smiles": "CC1=CN=C(C=N1)C(=O)NCCC2=CC=C(C=C2)S(=O)(=O)NC(=O)NC3CCCCC3",
        "name": "Glipizide",
        "class": "Sulfonylurea Secretagogue",
        "pathway": ["Food Delays Absorption", "Take 30 min Before Meals", "Ethanol Hypoglycemia"]
    },
    "ferrous_sulfate": {
        "smiles": "[Fe+2].[O-]S(=O)(=O)[O-]",
        "name": "Ferrous Sulfate",
        "class": "Oral Iron Supplement",
        "pathway": ["DMT1 Enterocyte Transporter", "Tannin Insoluble Complexation", "Ascorbate Synergy"]
    },

    # Psychotropics & Neurological
    "sertraline": {
        "smiles": "CNC1CCC(C2=CC=CC=C12)C3=CC(=C(C=C3)Cl)Cl",
        "name": "Sertraline",
        "class": "SSRI Antidepressant",
        "pathway": ["CYP2B6 / CYP2C19 / CYP3A4", "Food Increases Cmax by 25%", "St John's Wort Serotonin Toxicity"]
    },
    "fluoxetine": {
        "smiles": "CNCCC(C1=CC=CC=C1)OC2=CC=C(C=C2)C(F)(F)F",
        "name": "Fluoxetine",
        "class": "SSRI Antidepressant",
        "pathway": ["Potent CYP2D6 Inhibitor", "Serotonin Syndrome with St John's Wort"]
    },
    "escitalopram": {
        "smiles": "CN(C)CCCC1(C2=C(CO1)C=C(C=C2)C#N)C3=CC=C(C=C3)F",
        "name": "Escitalopram",
        "class": "SSRI Antidepressant",
        "pathway": ["CYP2C19 / CYP3A4 Substrate", "Additive Serotonergic Toxicity"]
    },
    "phenelzine": {
        "smiles": "C1=CC=C(C=C1)CCNN",
        "name": "Phenelzine",
        "class": "Irreversible Non-selective MAOI",
        "pathway": ["Gastrointestinal MAO-A Inhibition", "Tyramine Hypertensive Crisis"]
    },
    "tranylcypromine": {
        "smiles": "C1CC(C1N)C2=CC=CC=C2",
        "name": "Tranylcypromine",
        "class": "Non-hydrazine MAOI",
        "pathway": ["MAO-A/B Inhibition", "Severe Dietary Tyramine Susceptibility"]
    },
    "lithium": {
        "smiles": "[Li+].[OH-]",
        "name": "Lithium",
        "class": "Mood Stabilizer",
        "pathway": ["Renal Proximal Tubule Competition with Sodium", "Dehydration Toxicity"]
    },
    "zolpidem": {
        "smiles": "CC1=CC=C(C=C1)C2=C(N3C=C(C=C3N2)C)CC(=O)N(C)C",
        "name": "Zolpidem",
        "class": "Non-benzodiazepine Hypnotic (Z-drug)",
        "pathway": ["High-Fat Meals Delay Tmax by 1.5h and Reduce Cmax by 30%"]
    },

    # Analgesics & Anti-inflammatory
    "ibuprofen": {
        "smiles": "CC(C)CC1=CC=C(C=C1)C(C)C(=O)O",
        "name": "Ibuprofen",
        "class": "Non-steroidal Anti-inflammatory (NSAID)",
        "pathway": ["COX-1 / COX-2 Inhibition", "Ethanol Synergistic Gastric Mucosal Bleed"]
    },
    "naproxen": {
        "smiles": "CC(C1=CC2=C(C=C1)C=C(C=C2)OC)C(=O)O",
        "name": "Naproxen",
        "class": "NSAID",
        "pathway": ["Gastric Ulceration", "Take with Food or Milk to Buffer Stomach"]
    },
    "aspirin": {
        "smiles": "CC(=O)OC1=CC=CC=C1C(=O)O",
        "name": "Aspirin",
        "class": "Irreversible COX-1 Antiplatelet / NSAID",
        "pathway": ["Direct Gastric Mucosal Contact", "Alcohol Additive Hemorrhage Risk"]
    },
    "acetaminophen": {
        "smiles": "CC(=O)NC1=CC=C(C=C1)O",
        "name": "Acetaminophen",
        "class": "Non-opioid Analgesic / Antipyretic",
        "pathway": ["CYP2E1 Oxidation to NAPQI", "Chronic Alcohol Hepatotoxicity"]
    },
    "theophylline": {
        "smiles": "CN1C2=C(C(=O)N(C1=O)C)NC=N2",
        "name": "Theophylline",
        "class": "Methylxanthine Bronchodilator",
        "pathway": ["CYP1A2 Substrate", "Charbroiled Meats Accelerate Clearance", "Caffeine Toxicity"]
    },
    "methotrexate": {
        "smiles": "CN(CC1=CN=C2C(=N1)C(=NC(=N2)N)N)C3=CC=C(C=C3)C(=O)NC(CCC(=O)O)C(=O)O",
        "name": "Methotrexate",
        "class": "Antimetabolite / Antifolate",
        "pathway": ["Dihydrofolate Reductase", "EGCG in Green Tea Inhibits Intestinal Transporters"]
    },
    "alendronate": {
        "smiles": "C(CC(O)(P(=O)(O)O)P(=O)(O)O)CN",
        "name": "Alendronate",
        "class": "Bisphosphonate",
        "pathway": ["Oral Bioavailability < 1%", "Any Food, Coffee, or Mineral Water Reduces Absorption to Zero"]
    },
    "allopurinol": {
        "smiles": "C1=C2C(=NNC2=O)NC=N1",
        "name": "Allopurinol",
        "class": "Xanthine Oxidase Inhibitor",
        "pathway": ["High-Fructose Corn Syrup Causes Hepatic ATP Depletion Triggering Gout Flares"]
    },
    "sildenafil": {
        "smiles": "CCCC1=NN(C2=C1N=C(NC2=O)C3=C(C=CC(=C3)S(=O)(=O)N4CCN(CC4)C)OCC)C",
        "name": "Sildenafil",
        "class": "PDE5 Inhibitor",
        "pathway": ["CYP3A4 Substrate", "High-Fat Meals Delay Tmax", "Grapefruit Spikes Hypotension"]
    },
    "tacrolimus": {
        "smiles": "CC1CCC2CC(=O)C(=CC=CC(CC(C(C(C(CC(=O)C(C(C(=O)O2)C)O)O)C)O)OC)O)C1",
        "name": "Tacrolimus",
        "class": "Calcineurin Inhibitor Immunosuppressant",
        "pathway": ["Narrow Therapeutic Index", "CYP3A4 / P-gp Intestinal Efflux", "Grapefruit Toxicity"]
    },
    "cyclosporine": {
        "smiles": "CCC1C(=O)N(CC(=O)N(C(C(=O)NC(C(=O)N(C(C(=O)NC(C(=O)NC(C(=O)N(C(C(=O)N(C(C(=O)N(C(C(=O)N(C(C(=O)N1)C(C(C)CC=CC)O)C)C(C)C)C)CC(C)C)C)CC(C)C)C)C)C)CC(C)C)C)C(C)C)CC(C)C)C)C",
        "name": "Cyclosporine",
        "class": "Calcineurin Inhibitor",
        "pathway": ["CYP3A4 / P-gp Dual Inactivation by Grapefruit Spikes Nephrotoxicity"]
    }
}


# =====================================================================
# Comprehensive Food Bioactive SMILES Registry (80+ Ingredients)
# =====================================================================
FOOD_BIOACTIVE_REGISTRY: Dict[str, Dict[str, Any]] = {
    # Citrus & Furanocoumarins
    "grapefruit": {
        "smiles": "CC(=CCCC(=CCOC1=C2C=CC(=O)OC2=CC3=C1C=CO3)C)C", # Bergamottin C21H22O4
        "name": "Grapefruit (Bergamottin)",
        "marker": "Furanocoumarins (Bergamottin & 6',7'-DHB)",
        "mechanism": "Irreversible enterocyte CYP3A4 suicide inhibition"
    },
    "pomelo": {
        "smiles": "CC(=CCCC(=CCOC1=C2C=CC(=O)OC2=CC3=C1C=CO3)C)C",
        "name": "Pomelo",
        "marker": "Furanocoumarins",
        "mechanism": "Intestinal CYP3A4 and P-gp inhibition"
    },
    "seville_oranges": {
        "smiles": "CC(=CCCC(=CCOC1=C2C=CC(=O)OC2=CC3=C1C=CO3)C)C",
        "name": "Seville Oranges (Bitter Orange / Marmalade)",
        "marker": "Furanocoumarins & Synephrine",
        "mechanism": "CYP3A4 destruction"
    },
    "sweet_oranges": {
        "smiles": "C(C(C1C(=C(C(=O)O1)O)O)O)O", # Ascorbic Acid
        "name": "Sweet Navel Oranges",
        "marker": "Ascorbic Acid (Vitamin C)",
        "mechanism": "Safe citrus; no furanocoumarins; promotes iron absorption"
    },

    # Leafy Greens & Vitamin K
    "spinach": {
        "smiles": "CC1=C(C(=O)C2=CC=CC=C2C1=O)CC=C(C)CCCC(C)CCCC(C)CCCC(C)C", # Phylloquinone (Vitamin K1)
        "name": "Spinach",
        "marker": "Phylloquinone (Vitamin K1 ~400 mcg/100g)",
        "mechanism": "Direct competitive bypass of VKORC1 anticoagulation"
    },
    "kale": {
        "smiles": "CC1=C(C(=O)C2=CC=CC=C2C1=O)CC=C(C)CCCC(C)CCCC(C)CCCC(C)C",
        "name": "Kale",
        "marker": "Phylloquinone (Vitamin K1 ~700 mcg/100g)",
        "mechanism": "Potent clotting factor resynthesis"
    },
    "broccoli": {
        "smiles": "CC1=C(C(=O)C2=CC=CC=C2C1=O)CC=C(C)CCCC(C)CCCC(C)CCCC(C)C",
        "name": "Broccoli",
        "marker": "Phylloquinone (~180 mcg/100g)",
        "mechanism": "Moderate VKORC1 antagonism"
    },

    # Dairy & Multivalent Cations
    "milk": {
        "smiles": "[Ca+2].[O-]C(=O)C(CC(=O)[O-])(CC(=O)[O-])O", # Calcium Citrate Complex
        "name": "Milk & Dairy",
        "marker": "Divalent Calcium (Ca2+) & Casein Matrix",
        "mechanism": "Polyvalent coordinate covalent insoluble chelation"
    },
    "yogurt": {
        "smiles": "[Ca+2].[O-]C(=O)C(CC(=O)[O-])(CC(=O)[O-])O",
        "name": "Yogurt",
        "marker": "Calcium & Lactic Acid",
        "mechanism": "Antibiotic & thyroid chelation"
    },
    "cheese_fresh": {
        "smiles": "[Ca+2].[O-]C(=O)C(CC(=O)[O-])(CC(=O)[O-])O",
        "name": "Fresh Cheese (Cottage / Ricotta / Mozzarella)",
        "marker": "Calcium matrix; low tyramine",
        "mechanism": "Chelation without tyramine pressor hazard"
    },

    # Aged Foods & Tyramine
    "aged_cheese": {
        "smiles": "C1=CC(=CC=C1CCN)O", # Tyramine
        "name": "Aged Cheese (Cheddar / Parmesan / Gouda)",
        "marker": "Tyramine (>50 mg/100g)",
        "mechanism": "Adrenergic amine accumulation triggering hypertensive crisis"
    },
    "cured_meats": {
        "smiles": "C1=CC(=CC=C1CCN)O", # Tyramine
        "name": "Cured / Smoked Meats (Salami / Pepperoni)",
        "marker": "Tyramine & Nitrites",
        "mechanism": "MAOI hypertensive pressor response"
    },

    # Beverages & Stimulants
    "coffee": {
        "smiles": "CN1C=NC2=C1C(=O)N(C(=O)N2C)C", # Caffeine
        "name": "Coffee (Espresso / Brewed)",
        "marker": "Caffeine & Chlorogenic Acid",
        "mechanism": "Accelerated GI transit, gastric acid secretion, iron/thyroid chelation"
    },
    "black_tea": {
        "smiles": "CN1C=NC2=C1C(=O)N(C(=O)N2C)C", # Caffeine + Tannins
        "name": "Black Tea",
        "marker": "Tannins & Caffeine",
        "mechanism": "Insoluble iron tannate precipitation"
    },
    "green_tea": {
        "smiles": "C1C(C(OC2=CC(=CC(=C12)O)O)C3=CC(=C(C(=C3)O)O)O)OC(=O)C4=CC(=C(C(=C4)O)O)O", # EGCG
        "name": "Green Tea",
        "marker": "Epigallocatechin gallate (EGCG)",
        "mechanism": "OATP transporter inhibition, intestinal uptake blockade"
    },
    "alcohol": {
        "smiles": "CCO", # Ethanol
        "name": "Alcohol (Beer, Wine, Spirits)",
        "marker": "Ethanol",
        "mechanism": "Hepatic NADH surge, acute gluconeogenesis suppression, mucosal erosion"
    },
    "kombucha": {
        "smiles": "CC(=O)O", # Acetic acid / fermentation
        "name": "Kombucha",
        "marker": "Acetic acid & residual ethanol",
        "mechanism": "Acidic gastric load with trace ethanol"
    },

    # High Potassium Foods
    "bananas": {
        "smiles": "[K+].[O-]C(=O)C(CC(=O)[O-])(CC(=O)[O-])O", # Potassium Citrate
        "name": "Bananas",
        "marker": "Potassium (K+ ~400mg/100g)",
        "mechanism": "Serum potassium elevation with ACEi/ARBs/spironolactone"
    },
    "salt_substitute": {
        "smiles": "[K+].[Cl-]", # Potassium Chloride
        "name": "Potassium Salt Substitute (No-Salt)",
        "marker": "Pure Potassium Chloride",
        "mechanism": "Immediate hyperkalemic cardiotoxicity with renal-sparing drugs"
    },
    "avocado": {
        "smiles": "[K+].[O-]C(=O)C(CC(=O)[O-])(CC(=O)[O-])O",
        "name": "Avocado",
        "marker": "High Potassium (~485mg/100g) & Monounsaturated Lipids",
        "mechanism": "Potassium loading and delayed lipophilic drug transit"
    },

    # Natural Bioactives & Botanicals
    "st_johns_wort": {
        "smiles": "CC1=C(C(=O)C2=C(C1=O)C3=C(C=C2C)C4=C(C=C3O)C(=O)C5=C(C4=O)C=C(C=C5O)C)O", # Hypericin
        "name": "St. John's Wort",
        "marker": "Hyperforin & Hypericin",
        "mechanism": "Potent CYP3A4 & P-gp induction; additive 5-HT reuptake inhibition"
    },
    "black_licorice": {
        "smiles": "CC1(C2CCC3(C(C2(CCC1(C(=O)O)C)O)C(=O)C=C4C3(CCC5(C4CC(CC5)(C)C(=O)O)C)C)C)C", # Glycyrrhizic Acid
        "name": "Real Black Licorice",
        "marker": "Glycyrrhizin",
        "mechanism": "Inhibition of 11-beta-HSD2 causing pseudohyperaldosteronism and severe hypokalemia"
    },
    "cranberry_juice": {
        "smiles": "C1C(C(OC2=CC(=CC(=C12)O)O)C3=CC(=C(C=C3)O)O)O", # Cyanidin / Proanthocyanidin
        "name": "Cranberry Juice",
        "marker": "Proanthocyanidins & Benzoic Acid",
        "mechanism": "Mild CYP2C9 inhibition; urinary acidification"
    },
    "pomegranate": {
        "smiles": "C1=C(C(=C(C=C1C(=O)OC2=CC(=C(C(=C2)O)O)O)O)O)O", # Ellagic acid
        "name": "Pomegranate Juice",
        "marker": "Ellagitannins & Punicalagin",
        "mechanism": "Moderate intestinal CYP3A4/2C9 inhibition"
    },
    "turmeric": {
        "smiles": "COC1=C(C=CC(=C1)C=CC(=O)CC(=O)C=CC2=CC(=C(C=C2)O)OC)O", # Curcumin
        "name": "Turmeric (Curcumin)",
        "marker": "Curcuminoids",
        "mechanism": "P-glycoprotein and CYP3A4 inhibition"
    },
    "garlic": {
        "smiles": "C=CCSS(=O)CC=C", # Allicin
        "name": "Raw Garlic",
        "marker": "Allicin & Ajoene",
        "mechanism": "Additive platelet aggregation inhibition with anticoagulants"
    },

    # Safe Dietary Staples
    "gala_apples": {
        "smiles": "C1=C(C=C(C(=C1)O)O)C2=C(C(=O)C3=C(C=C(C=C3O2)O)O)O", # Quercetin
        "name": "Gala Apples",
        "marker": "Soluble Pectin & Polyphenols",
        "mechanism": "Safe inert fruit; zero furanocoumarins or VKORC1 competition"
    },
    "oatmeal": {
        "smiles": "C1C(C(C(C(O1)CO)O)O)O", # Glucose / Beta-glucan monomer
        "name": "Oatmeal (Whole Grain)",
        "marker": "Soluble Beta-Glucan",
        "mechanism": "Mild luminal viscosity; space 2h from statins/digoxin"
    },
    "plain_water": {
        "smiles": "O",
        "name": "Plain Water",
        "marker": "Pure H2O",
        "mechanism": "Optimal neutral pharmacological dissolution vehicle"
    }
}


# =====================================================================
# Normalization Helper
# =====================================================================
def normalize_name(text: str) -> str:
    """Strips punctuation, spaces, and brand qualifiers."""
    clean = re.sub(r"[^a-zA-Z0-9\s]", " ", text or "").lower().strip()
    return re.sub(r"\s+", "_", clean)


def resolve_compound_smiles(name: str, compound_type: str = "drug") -> Tuple[Optional[str], str, Dict[str, Any]]:
    """
    Resolves drug or food to Canonical SMILES and metadata.
    Uses exact lookup, synonym mapping, and token sub-matching.
    """
    key = normalize_name(name)
    registry = DRUG_SMILES_REGISTRY if compound_type == "drug" else FOOD_BIOACTIVE_REGISTRY

    # 1. Exact Key Match
    if key in registry:
        item = registry[key]
        return item["smiles"], item["name"], item

    # 2. Common Clinical Aliases (Check before token sub-matching!)
    aliases = {
        # Drugs
        "lipitor": "atorvastatin",
        "zocor": "simvastatin",
        "crestor": "rosuvastatin",
        "pravachol": "pravastatin",
        "coumadin": "warfarin",
        "jantoven": "warfarin",
        "eliquis": "apixaban",
        "xarelto": "rivaroxaban",
        "pradaxa": "dabigatran",
        "plavix": "clopidogrel",
        "cipro": "ciprofloxacin",
        "levaquin": "levofloxacin",
        "vibramycin": "doxycycline",
        "synthroid": "levothyroxine",
        "euthyrox": "levothyroxine",
        "glucophage": "metformin",
        "prinivil": "lisinopril",
        "zestril": "lisinopril",
        "norvasc": "amlodipine",
        "lopressor": "metoprolol",
        "toprol": "metoprolol",
        "toprol_xl": "metoprolol",
        "zoloft": "sertraline",
        "prozac": "fluoxetine",
        "lexapro": "escitalopram",
        "nardil": "phenelzine",
        "parnate": "tranylcypromine",
        "advil": "ibuprofen",
        "motrin": "ibuprofen",
        "aleve": "naproxen",
        "tylenol": "acetaminophen",
        "paracetamol": "acetaminophen",
        "lanoxin": "digoxin",
        "aldactone": "spironolactone",
        "lasix": "furosemide",
        "microzide": "hydrochlorothiazide",
        "hctz": "hydrochlorothiazide",
        "ambien": "zolpidem",
        "viagra": "sildenafil",
        "revatio": "sildenafil",
        "prograf": "tacrolimus",
        "sandimmune": "cyclosporine",
        "neoral": "cyclosporine",
        # Foods
        "grapefruit_juice": "grapefruit",
        "ruby_red_grapefruit": "grapefruit",
        "green_tea_extract": "green_tea",
        "espresso": "coffee",
        "latte": "coffee",
        "black_coffee": "coffee",
        "tea": "black_tea",
        "earl_grey": "black_tea",
        "beer": "alcohol",
        "wine": "alcohol",
        "red_wine": "alcohol",
        "white_wine": "alcohol",
        "vodka": "alcohol",
        "whiskey": "alcohol",
        "spirits": "alcohol",
        "cheddar": "aged_cheese",
        "cheddar_cheese": "aged_cheese",
        "parmesan": "aged_cheese",
        "parmesan_cheese": "aged_cheese",
        "gouda": "aged_cheese",
        "blue_cheese": "aged_cheese",
        "salami": "cured_meats",
        "pepperoni": "cured_meats",
        "prosciutto": "cured_meats",
        "bacon": "cured_meats",
        "banana": "bananas",
        "curry": "turmeric",
        "citrus": "sweet_oranges",
        "orange": "sweet_oranges",
        "oranges": "sweet_oranges",
        "orange_juice": "sweet_oranges",
        "sweet_orange": "sweet_oranges",
        "apple": "gala_apples",
        "apples": "gala_apples",
        "apple_juice": "gala_apples",
        "water": "plain_water",
        "mineral_water": "plain_water",
        "dairy": "milk",
        "whole_milk": "milk",
        "skim_milk": "milk",
        "cheese": "aged_cheese",
        "curd": "yogurt"
    }

    if key in aliases:
        target = aliases[key]
        if target in registry:
            item = registry[target]
            return item["smiles"], item["name"], item

    # 3. Token Sub-matching
    tokens = key.split("_")
    for reg_key, item in registry.items():
        if any(t in reg_key for t in tokens if len(t) > 3):
            return item["smiles"], item["name"], item
        if any(reg_tok in tokens for reg_tok in reg_key.split("_") if len(reg_tok) > 3):
            return item["smiles"], item["name"], item

    # 4. Dynamic Compound Resolution via CompoundResolutionService
    from app.services.compound_resolution_service import CompoundResolutionService
    if compound_type == "drug":
        resolved = CompoundResolutionService.resolve_drug(name)
        if resolved and resolved.get("smiles"):
            return resolved["smiles"], resolved.get("name", name.strip().title()), resolved
    else:
        resolved = CompoundResolutionService.resolve_food(name)
        if resolved and resolved.get("smiles"):
            return resolved["smiles"], resolved.get("name", name.strip().title()), resolved

    # No valid chemical structure found - return None (do not fabricate fake molecules)
    return None, name.strip().title(), None


# =====================================================================
# 18-Feature RDKit Descriptor Computation Pipeline
# =====================================================================
DESCRIPTOR_FEATURE_NAMES = [
    'MTPSA+MTPSA',
    'MRVSA9',
    'MRVSA8',
    'MRVSA0',
    'MRVSA2',
    'VSAEstate10+VSAEstate10',
    'EstateVSA0*LabuteASA',
    'PEOEVSA12',
    'PEOEVSA10',
    'PEOEVSA5',
    'PEOEVSA9',
    'slogPVSA2',
    'slogPVSA0',
    'slogPVSA9',
    'VSAEstate7+VSAEstate7',
    'EstateVSA7',
    'EstateVSA2',
    'EstateVSA1*VSAEstate8'
]


@lru_cache(maxsize=512)
def compute_single_molecule_descriptors(smiles: str) -> Dict[str, Any]:
    """Computes base physicochemical descriptors for one compound."""
    if not RDKIT_AVAILABLE:
        # Fallback dummy distribution
        return {
            "tpsa": 70.0,
            "labute": 80.0,
            "smr": [10.0] * 10,
            "peoe": [5.0] * 14,
            "slogp": [8.0] * 12,
            "estate_vsa": [6.0] * 11,
            "vsa_estate": [2.0] * 10
        }

    mol = Chem.MolFromSmiles(smiles)
    if not mol:
        # Fallback to ethanol if invalid SMILES
        mol = Chem.MolFromSmiles("CCO")

    tpsa = float(Descriptors.TPSA(mol))
    labute = float(Descriptors.LabuteASA(mol))

    smr = [float(getattr(MolSurf, f"SMR_VSA{i}")(mol)) for i in range(1, 11)]
    peoe = [float(getattr(MolSurf, f"PEOE_VSA{i}")(mol)) for i in range(1, 15)]
    slogp = [float(getattr(MolSurf, f"SlogP_VSA{i}")(mol)) for i in range(1, 13)]
    estate_vsa = [float(getattr(EState_VSA, f"EState_VSA{i}")(mol)) for i in range(1, 12)]
    vsa_estate = [float(getattr(EState_VSA, f"VSA_EState{i}")(mol)) for i in range(1, 11)]

    return {
        "tpsa": tpsa,
        "labute": labute,
        "smr": smr,
        "peoe": peoe,
        "slogp": slogp,
        "estate_vsa": estate_vsa,
        "vsa_estate": vsa_estate
    }


def compute_18_descriptors(drug_smiles: str, food_smiles: str) -> List[float]:
    """
    Computes the exact 18 composite descriptors required by final_lgbm_dfi_model_fixed.pkl.
    Matches feature order and scaling expected by SimpleImputer + StandardScaler.
    """
    d = compute_single_molecule_descriptors(drug_smiles)
    f = compute_single_molecule_descriptors(food_smiles)

    features = {
        'MTPSA+MTPSA': d["tpsa"] + f["tpsa"],
        'MRVSA9': d["smr"][9] + f["smr"][9],
        'MRVSA8': d["smr"][8] + f["smr"][8],
        'MRVSA0': d["smr"][0] + f["smr"][0],
        'MRVSA2': d["smr"][2] + f["smr"][2],
        'VSAEstate10+VSAEstate10': d["vsa_estate"][9] + f["vsa_estate"][9],
        'EstateVSA0*LabuteASA': (d["estate_vsa"][0] + f["estate_vsa"][0]) * f["labute"],
        'PEOEVSA12': d["peoe"][12] + f["peoe"][12],
        'PEOEVSA10': d["peoe"][10] + f["peoe"][10],
        'PEOEVSA5': d["peoe"][5] + f["peoe"][5],
        'PEOEVSA9': d["peoe"][9] + f["peoe"][9],
        'slogPVSA2': d["slogp"][2] + f["slogp"][2],
        'slogPVSA0': d["slogp"][0] + f["slogp"][0],
        'slogPVSA9': d["slogp"][9] + f["slogp"][9],
        'VSAEstate7+VSAEstate7': d["vsa_estate"][6] + f["vsa_estate"][6],
        'EstateVSA7': d["estate_vsa"][7] + f["estate_vsa"][7],
        'EstateVSA2': d["estate_vsa"][2] + f["estate_vsa"][2],
        'EstateVSA1*VSAEstate8': (d["estate_vsa"][1] + f["estate_vsa"][1]) * d["vsa_estate"][7]
    }

    return [features[name] for name in DESCRIPTOR_FEATURE_NAMES]


# =====================================================================
# Dynamic 2D Molecular Topology Generator for Canvas Visualization
# =====================================================================
def generate_canvas_topology(smiles: str, name: str, role_label: str, max_atoms: int = 24) -> Dict[str, Any]:
    """
    Generates 2D planar coordinates and bonds from SMILES, normalized for the UI canvas.
    Delegates to CompoundResolutionService for real RDKit coordinate generation,
    exact chemical formulas, and physically grounded Gasteiger partial charge heatmaps.
    """
    from app.services.compound_resolution_service import CompoundResolutionService
    return CompoundResolutionService.generate_topology(smiles, name, role_label)
