"""Input Validation Service for NutriChem Clinical Platform.

Validates medication and dietary substrate entities to strictly reject nonsense,
arbitrary strings (e.g. 'Laptop', 'Facebook', 'Keyboard', 'Monitor'), or out-of-domain terms
before analysis or explorer search.
"""
from typing import Tuple, Optional, Set
import re

from app.services.theme_prediction_service import (
    DRUG_ALIASES,
    FOOD_ALIASES,
    normalize_key,
)
from app.services.descriptor_service import (
    DRUG_SMILES_REGISTRY,
    FOOD_BIOACTIVE_REGISTRY,
)

# Explicit nonsense / non-pharmacological / non-dietary blacklist
NONSENSE_TOKENS: Set[str] = {
    "laptop", "facebook", "keyboard", "monitor", "computer", "mouse", "screen",
    "chair", "desk", "phone", "table", "car", "truck", "window", "door",
    "python", "java", "html", "code", "google", "microsoft", "pencil", "paper",
    "book", "pen", "shoes", "shirt", "pants", "hat", "watch", "clock",
    "television", "tv", "radio", "software", "hardware", "cpu", "gpu", "ram",
    "server", "cloud", "internet", "website", "app", "browser", "house",
    "building", "road", "street", "city", "country", "test", "testing",
    "asdf", "qwerty", "xyz", "abc", "foo", "bar", "baz", "none", "null",
    "undefined", "n/a", "na", "sample", "example", "dummy", "fake"
}

# Common pharmacological drug stem suffixes
DRUG_STEMS = (
    "statin", "olol", "pril", "sartan", "floxacin", "cycline", "cillin",
    "prazole", "tidine", "gliptin", "glitazone", "dipine", "triptan",
    "xaban", "mab", "nib", "zepam", "azolam", "pam", "lam", "mycin",
    "micin", "dopa", "sone", "olone", "caine", "semide", "thiazide",
    "lukast", "coxib", "setron", "navir", "tide", "stine", "barbital",
    "terol", "gliflozin", "vastatin", "grel", "parin", "xetine", "pramine"
)

# Common clinical medications (generic + brand names)
EXTENDED_DRUGS: Set[str] = {
    "warfarin", "coumadin", "jantoven", "atorvastatin", "lipitor", "simvastatin",
    "zocor", "rosuvastatin", "crestor", "pravastatin", "pravachol", "lovastatin",
    "lisinopril", "prinivil", "zestril", "enalapril", "losartan", "cozaar",
    "valsartan", "diovan", "amlodipine", "norvasc", "felodipine", "metoprolol",
    "lopressor", "toprol", "atenolol", "carvedilol", "ciprofloxacin", "cipro",
    "levofloxacin", "levaquin", "doxycycline", "vibramycin", "amoxicillin",
    "augmentin", "azithromycin", "zithromax", "clarithromycin", "cephalexin",
    "levothyroxine", "synthroid", "eltroxin", "thyroxine", "ferrous sulfate",
    "ferrous_sulfate", "iron", "feosol", "metformin", "glucophage", "glycomet",
    "glipizide", "glucotrol", "glimepiride", "insulin", "ibuprofen", "advil",
    "motrin", "naproxen", "aleve", "aspirin", "bayer", "acetaminophen", "tylenol",
    "paracetamol", "sertraline", "zoloft", "fluoxetine", "prozac", "escitalopram",
    "lexapro", "citalopram", "duloxetine", "cymbalta", "venlafaxine", "effexor",
    "phenelzine", "nardil", "tranylcypromine", "selegiline", "digoxin", "lanoxin",
    "spironolactone", "aldactone", "furosemide", "lasix", "hydrochlorothiazide",
    "hctz", "lithium", "eskalith", "theophylline", "alendronate", "fosamax",
    "clopidogrel", "plavix", "apixaban", "eliquis", "rivaroxaban", "xarelto",
    "dabigatran", "pradaxa", "methotrexate", "trexall", "tacrolimus", "prograf",
    "cyclosporine", "neoral", "sandimmune", "prednisone", "dexamethasone",
    "omeprazole", "prilosec", "pantoprazole", "protonix", "esomeprazole",
    "nexium", "famotidine", "pepcid", "ranitidine", "zantac", "gabapentin",
    "neurontin", "pregabalin", "lyrica", "tramadol", "sildenafil", "viagra",
    "tadalafil", "cialis", "zolpidem", "ambien", "allopurinol", "zyloprim"
}

# Common dietary items (foods, fruits, vegetables, beverages, botanicals, nutrients)
EXTENDED_FOODS: Set[str] = {
    "grapefruit", "grapefruit juice", "pomelo", "seville orange", "spinach",
    "kale", "collard greens", "broccoli", "cabbage", "cauliflower", "brussels sprouts",
    "lettuce", "milk", "whole milk", "skim milk", "dairy", "yogurt", "curd",
    "cheese", "aged cheese", "cheddar", "parmesan", "gouda", "swiss cheese",
    "cottage cheese", "ricotta", "mozzarella", "coffee", "espresso", "latte",
    "cappuccino", "black coffee", "tea", "black tea", "green tea", "matcha",
    "herbal tea", "earl grey", "alcohol", "wine", "red wine", "white wine",
    "beer", "spirits", "liquor", "vodka", "whiskey", "apple", "apples",
    "gala apples", "orange", "oranges", "sweet oranges", "sweet navel oranges",
    "citrus", "lemon", "lime", "banana", "bananas", "plantain", "oats", "oatmeal",
    "porridge", "blueberries", "blueberry", "strawberries", "raspberries",
    "blackberries", "pomegranate", "pomegranate juice", "cranberry", "cranberry juice",
    "garlic", "ginger", "turmeric", "curcumin", "black licorice", "licorice",
    "salt substitute", "potassium chloride", "charbroiled meat", "grilled meat",
    "bbq", "cured meat", "salami", "pepperoni", "bacon", "st johns wort",
    "st. johns wort", "hypericum", "kombucha", "ginseng", "ginkgo biloba",
    "water", "plain water", "mineral water", "avocado", "soy", "soy milk",
    "tofu", "edamame", "calcium supplement", "iron supplement", "vitamin c",
    "vitamin d", "vitamin k", "magnesium", "potassium", "omega 3", "fish oil"
}


def is_valid_drug_name(term: str) -> Tuple[bool, Optional[str]]:
    """
    Validates medication input.
    Rejects nonsense/non-drug tokens (e.g. Laptop, Facebook, Keyboard, Monitor).
    Returns (True, canonical_display_name) or (False, None).
    """
    if not term:
        return False, None
    clean = term.strip().lower()
    if len(clean) < 2 or len(clean) > 80:
        return False, None

    # Check blacklist
    tokens = re.findall(r'[a-zA-Z0-9]+', clean)
    if any(t in NONSENSE_TOKENS for t in tokens):
        return False, None

    # Check aliases and registry
    if clean in DRUG_ALIASES:
        return True, DRUG_ALIASES[clean].replace("_", " ").title()

    if clean.replace(" ", "_") in DRUG_SMILES_REGISTRY:
        meta = DRUG_SMILES_REGISTRY[clean.replace(" ", "_")]
        return True, meta.get("name", clean.title())

    canonical = normalize_key(clean, DRUG_ALIASES)
    if canonical:
        return True, canonical.replace("_", " ").title()

    # Check extended list
    if clean in EXTENDED_DRUGS or clean.replace("-", " ") in EXTENDED_DRUGS:
        return True, clean.title()

    # Check drug stem suffixes
    for token in tokens:
        if len(token) >= 5 and token.endswith(DRUG_STEMS):
            return True, clean.title()

    # Dynamic Compound Resolution check (supports any prescription/OTC chemical compound)
    from app.services.compound_resolution_service import CompoundResolutionService
    resolved = CompoundResolutionService.resolve_drug(clean)
    if resolved and resolved.get("smiles"):
        return True, resolved.get("name", clean.title())

    return False, None


def is_valid_food_name(term: str) -> Tuple[bool, Optional[str]]:
    """
    Validates food/dietary substrate input.
    Rejects non-food nonsense items.
    Returns (True, canonical_display_name) or (False, None).
    """
    if not term:
        return False, None
    clean = term.strip().lower()
    if len(clean) < 2 or len(clean) > 80:
        return False, None

    # Check blacklist
    tokens = re.findall(r'[a-zA-Z0-9]+', clean)
    if any(t in NONSENSE_TOKENS for t in tokens):
        return False, None

    # Check aliases and registry
    if clean in FOOD_ALIASES:
        return True, FOOD_ALIASES[clean].replace("_", " ").title()

    if clean.replace(" ", "_") in FOOD_BIOACTIVE_REGISTRY:
        meta = FOOD_BIOACTIVE_REGISTRY[clean.replace(" ", "_")]
        return True, meta.get("name", clean.title())

    canonical = normalize_key(clean, FOOD_ALIASES)
    if canonical:
        return True, canonical.replace("_", " ").title()

    # Check extended list
    if clean in EXTENDED_FOODS or clean.replace("-", " ") in EXTENDED_FOODS:
        return True, clean.title()

    # Check if any food token matches
    for token in tokens:
        if token in EXTENDED_FOODS:
            return True, clean.title()

    # Dynamic Compound Resolution check (supports any food/bioactive substrate)
    from app.services.compound_resolution_service import CompoundResolutionService
    resolved = CompoundResolutionService.resolve_food(clean)
    if resolved and (resolved.get("smiles") or resolved.get("name")):
        return True, resolved.get("name", clean.title())

    return False, None
