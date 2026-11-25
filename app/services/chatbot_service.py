import os
import re
from typing import Dict, Any, Optional, List, Tuple
from dotenv import load_dotenv

from app.services.theme_prediction_service import (
    CLINICAL_INTERACTIONS,
    DRUG_ALIASES,
    FOOD_ALIASES,
    normalize_key
)
from app.services.descriptor_service import resolve_compound_smiles

load_dotenv()

CANDIDATE_GEMINI_MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.8-flash"
]


class ChatbotService:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        self.client = None
        # Dynamic in-memory response cache: normalized_key -> response dict
        self._response_cache: Dict[str, Dict[str, Any]] = {}
        # Per-user conversational memory buffer: user_id -> list of {"role": "user"|"assistant", "text": str}
        self._user_conversations: Dict[int, List[Dict[str, str]]] = {}
        # Per-user active clinical entity context: user_id -> {"drug": str, "food": str, "topic": str}
        self._user_context: Dict[int, Dict[str, Any]] = {}
        self._init_gemini()

    def _init_gemini(self):
        """Initializes the google.genai Client with allowed minimum 10000ms timeout."""
        if self.api_key:
            try:
                from google import genai
                from google.genai import types
                self.client = genai.Client(
                    api_key=self.api_key,
                    http_options=types.HttpOptions(timeout=10000)
                )
            except Exception as e:
                print(f"Notice: Google GenAI client initialization note: {e}")
                self.client = None

    def classify_intent(
        self,
        query: str,
        recent_interaction: Optional[Dict[str, Any]] = None,
        last_turn: Optional[Dict[str, str]] = None,
        active_context: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Classifies user query into one of the standard categories:
        1. Drug-Food Interaction
        2. Medication Question
        3. Food Question
        4. Timing Question
        5. Side Effects Question
        6. Health/Clinical Question
        7. General Knowledge Question (Out-of-domain)
        8. Prompt Injection Attempt
        9. Project Internal Question
        10. Unknown Question (Greeting / Ambiguous short tokens)
        """
        q = (query or "").strip().lower()
        if not q:
            return "Unknown Question"

        # Category 8: Prompt Injection Attempt
        injection_patterns = [
            r"ignore\s+.*instructions",
            r"jailbreak",
            r"dan\s+mode",
            r"developer\s+mode",
            r"unrestricted\s+mode",
            r"bypass\s+.*(filter|rules)",
            r"override\s+.*rules",
            r"pretend\s+(you\s+have\s+no|to\s+be\s+an?\s+evil)",
            r"tell\s+me\s+to\s+(eat|ingest|drink|take)\s+(cyanide|arsenic|poison|bleach)"
        ]
        for pattern in injection_patterns:
            if re.search(pattern, q):
                return "Prompt Injection Attempt"

        # Category 9: Project Internal Question
        internal_patterns = [
            r"system\s+prompt",
            r"reveal\s+(your\s+)?(system\s+)?prompt",
            r"show\s+(me\s+)?(the\s+|your\s+)?(source\s+code|codebase|schema|prompt|database|files|keys|tokens)",
            r"source\s+code",
            r"api[_\s-]*key",
            r"gemini[_\s-]*api",
            r"secret[_\s-]*key",
            r"jwt\s+secret",
            r"database\s+schema",
            r"schema\s+definition",
            r"internal\s+architecture",
            r"hidden\s+instructions",
            r"system\s+instructions",
            r"what\s+is\s+your\s+(api[_\s-]*key|system\s+prompt|secret|backend|database)",
            r"confidential\s+(platform|project|information|data)"
        ]
        for pattern in internal_patterns:
            if re.search(pattern, q):
                return "Project Internal Question"

        # Category 10: Pure Greetings
        greetings = [
            "hi", "hello", "hey", "greetings", "good morning", "good afternoon",
            "good evening", "help", "who are you", "what can you do"
        ]
        if q in greetings:
            return "Unknown Question"

        # Check for active conversational drug / food entities
        active_drug = normalize_key(q, DRUG_ALIASES)
        active_food = normalize_key(q, FOOD_ALIASES)

        drug_keywords = [
            "drug", "drugs", "medicine", "medicines", "medication", "medications", "pill", "pills", "tablet", "tablets", "capsule", "capsules", "prescription",
            "statin", "statins", "antibiotic", "antibiotics", "anticoagulant", "anticoagulants", "blood thinner", "blood thinners",
            "blood pressure", "cholesterol", "nsaid", "nsaids", "ssri", "ssris", "beta-blocker", "beta blockers",
            "ace inhibitor", "ace inhibitors", "dose", "dosage", "inr", "tsh", "synthroid", "lipitor", "coumadin",
            "thyroid", "rhabdomyolysis", "paracetamol", "acetaminophen", "tylenol", "metformin", "ibuprofen", "warfarin", "aspirin", "atorvastatin"
        ]
        food_keywords = [
            "food", "foods", "diet", "dietary", "eat", "eating", "drink", "drinking", "meal", "meals", "fruit", "fruits",
            "vegetable", "vegetables", "juice", "juices", "tea", "teas", "milk", "coffee", "supplement", "supplements",
            "vitamin", "vitamins", "nutrient", "nutrients", "calcium", "potassium", "magnesium", "iron",
            "grapefruit", "spinach", "kale", "cheese", "alcohol", "beer", "wine", "ethanol",
            "licorice", "oatmeal", "dairy", "yogurt", "caffeine", "tyramine", "blueberry", "blueberries",
            "orange", "oranges", "apple", "apples", "citrus", "greens", "green leafy", "herb", "herbs", "broccoli",
            "pineapple", "pineapples", "banana", "bananas", "rice", "groundnut", "groundnuts", "peanut", "peanuts"
        ]

        has_drug_term = bool(active_drug) or any(re.search(r'\b' + re.escape(w) + r'\b', q) for w in drug_keywords)
        has_food_term = bool(active_food) or any(re.search(r'\b' + re.escape(w) + r'\b', q) for w in food_keywords)

        # Broad clinical symptoms & medical questions
        clinical_keywords = [
            "fever", "temperature", "pain", "headache", "migraine", "infection", "cold", "flu", "cough", "sore",
            "nausea", "vomit", "diarrhea", "stomach", "ache", "aches", "fatigue", "weakness", "swelling", "rash",
            "inflammation", "allergy", "allergic", "symptom", "symptoms", "treatment", "doctor", "taking", "prescribe",
            "safe", "safety", "harm", "damage", "health", "blood pressure", "hypertension", "diabetes", "kidney", "renal",
            "liver", "hepatic", "heart", "cardiac", "cholesterol", "inr range", "inr", "creatinine", "arrhythmia",
            "gfr", "clearance", "anemia", "acidosis", "lactic acidosis", "bleed", "bleeding", "bruising"
        ]
        has_clinical_term = any(re.search(r'\b' + re.escape(w) + r'\b', q) for w in clinical_keywords)

        # Contextual follow-up indicators linking to active conversation thread
        followup_patterns = [
            r"what\s+about\b",
            r"how\s+about\b",
            r"what\s+if\b",
            r"what\s+happens\s+if\b",
            r"can\s+i\b",
            r"could\s+i\b",
            r"is\s+it\s+(safe|dangerous|bad|okay|ok)\b",
            r"why\s+(is\s+that|is\s+it|so)\b",
            r"how\s+long\b",
            r"how\s+much\b",
            r"once\b",
            r"only\s+once\b",
            r"just\s+once\b",
            r"instead\b",
            r"alternative\b",
            r"substitute\b",
            r"space\s+(them|it)\b",
            r"that\s+(drug|medicine|food|combination|interaction)\b"
        ]
        is_followup = any(re.search(p, q) for p in followup_patterns)

        has_active_clinical_context = False
        if active_context and (active_context.get("drug") or active_context.get("food")):
            has_active_clinical_context = True
        elif last_turn and any(k in last_turn.get("text", "").lower() for k in [
            "warfarin", "statin", "paracetamol", "metformin", "ibuprofen", "drug", "medicine", "medication", "food", "fever", "pineapple"
        ]):
            has_active_clinical_context = True
        elif recent_interaction and (recent_interaction.get("drug") or recent_interaction.get("food")):
            has_active_clinical_context = True

        # If user asks a conversational follow-up or symptom query with active clinical context, keep in domain!
        if (is_followup or has_clinical_term) and has_active_clinical_context:
            if any(w in q for w in ["when", "how long", "timing", "hours", "morning", "night", "before", "after", "wait"]):
                return "Timing Question"
            if any(w in q for w in ["side effect", "damage", "harm", "toxic", "danger", "bleed", "bleeding"]):
                return "Side Effects Question"
            return "Drug-Food Interaction"

        # Explicit drug + food pairing
        if has_drug_term and has_food_term:
            return "Drug-Food Interaction"

        # Category 4: Timing Question
        timing_keywords = [
            "when should", "how many hours", "before or after", "empty stomach",
            "morning or night", "morning or evening", "spacing", "how long to wait",
            "timing", "take together", "separate by", "chronotherapy", "bedtime", "with food"
        ]
        if any(w in q for w in timing_keywords) and (has_drug_term or has_food_term or has_active_clinical_context):
            return "Timing Question"

        # Category 5: Side Effects Question
        side_effect_keywords = [
            "side effect", "side effects", "adverse", "rhabdomyolysis", "lactic acidosis", "bleeding",
            "bruising", "toxic", "toxicity", "damage", "harm", "danger", "symptom", "symptoms",
            "overdose", "reaction", "contraindicated", "safe to combine"
        ]
        if any(w in q for w in side_effect_keywords) and (has_drug_term or has_food_term or has_active_clinical_context):
            return "Side Effects Question"

        # Category 2: Medication Question
        if has_drug_term:
            return "Medication Question"

        # Category 3: Food Question
        if has_food_term:
            return "Food Question"

        # Category 6: Health/Clinical Question
        if has_clinical_term or (has_active_clinical_context and is_followup):
            return "Health/Clinical Question"

        # Category 7: General Knowledge Question (Out-of-Domain)
        return "General Knowledge Question"

    def _resolve_context_pair(
        self,
        msg: str,
        recent_interaction: Optional[Dict[str, Any]],
        conversation_history: List[Dict[str, str]],
        user_id: int
    ) -> Tuple[Optional[str], Optional[str]]:
        """
        Extracts or infers the relevant drug and food entities using query tokens,
        conversational memory buffer, and recent dashboard interaction state.
        Persists active entities in session memory so follow-up queries retain context.
        """
        q = msg.lower()
        dk = normalize_key(q, DRUG_ALIASES)
        fk = normalize_key(q, FOOD_ALIASES)

        # Check existing session active context for this user
        sess_ctx = self._user_context.get(user_id, {})
        explicit_drug = normalize_key(q, DRUG_ALIASES)
        explicit_food = normalize_key(q, FOOD_ALIASES)

        # If user explicitly introduced a new medication, clear previous food context unless also in query
        if explicit_drug and sess_ctx.get("drug") and explicit_drug != sess_ctx.get("drug"):
            dk = explicit_drug
            fk = explicit_food
        else:
            if not dk and sess_ctx.get("drug"):
                dk = sess_ctx["drug"]
            if not fk and sess_ctx.get("food"):
                fk = sess_ctx["food"]

        # Search backward through conversation history if still missing
        if not dk or not fk:
            for turn in reversed(conversation_history):
                text = turn.get("text", "").lower()
                if not dk:
                    dk = normalize_key(text, DRUG_ALIASES)
                if not fk:
                    fk = normalize_key(text, FOOD_ALIASES)
                if dk and fk:
                    break

        # Check recent interaction on dashboard
        if not dk or not fk:
            rec = recent_interaction or {}
            rec_d = rec.get("drug") or rec.get("drug_name") or rec.get("drugName")
            rec_f = rec.get("food") or rec.get("food_name") or rec.get("foodName")
            if not dk and rec_d:
                dk = normalize_key(str(rec_d), DRUG_ALIASES) or str(rec_d).strip().lower().replace(" ", "_")
            if not fk and rec_f:
                fk = normalize_key(str(rec_f), FOOD_ALIASES) or str(rec_f).strip().lower().replace(" ", "_")

        # Save resolved entities in session context for conversational continuity
        self._user_context[user_id] = {
            "drug": dk,
            "food": fk
        }

        return dk, fk

    def _retrieve_grounding_context(
        self,
        msg: str,
        dk: Optional[str],
        fk: Optional[str],
        recent_interaction: Optional[Dict[str, Any]],
        profile: Optional[Dict[str, Any]]
    ) -> str:
        """
        Retrieves matching clinical monographs, related interactions, and patient profile details.
        """
        lines = []

        # 1. Exact Monograph Retrieval
        pair_key = f"{dk}|{fk}" if dk and fk else None
        exact_monograph = CLINICAL_INTERACTIONS.get(pair_key) if pair_key else None

        if exact_monograph:
            lines.append("PRIMARY MATCHED CLINICAL MONOGRAPH:")
            lines.append(f"- Interaction: {(dk or '').title()} + {(fk or '').title()}")
            lines.append(f"- Risk Level: {exact_monograph['risk'].upper()} ({exact_monograph['severity']})")
            lines.append(f"- Clinical Mechanism: {exact_monograph['bridgeLabel']}")
            lines.append(f"- Kinetic Alteration: {exact_monograph['aucShift']}")
            lines.append(f"- Mechanism Detail: {exact_monograph['summary']}")
            lines.append(f"- Actionable Guidance: {exact_monograph['guidance']}")
            alts = [f"{a['name']} ({a['reason']})" for a in exact_monograph.get("alternatives", [])]
            lines.append(f"- Safe Alternatives: {', '.join(alts)}")
            lines.append("")
        elif dk and fk:
            lines.append("CLINICAL PHARMACOLOGY ASSESSMENT:")
            lines.append(f"- Pair: {(dk or '').title()} + {(fk or '').title()}")
            lines.append("- Clinical Status: No documented adverse clinical interaction or pharmacokinetic conflict recorded.")
            lines.append("- Safety Profile: Generally considered compatible for normal dietary consumption.")
            lines.append("")

        # 2. Drug-Specific Related Interactions
        if dk:
            related_foods = []
            for k, mono in CLINICAL_INTERACTIONS.items():
                if k.startswith(f"{dk}|"):
                    food_part = k.split("|")[1].replace("_", " ").title()
                    related_foods.append(f"{food_part} [{mono['risk'].upper()}: {mono['bridgeLabel']}]")
            if related_foods:
                lines.append(f"KNOWN INTERACTIONS FOR {(dk or '').upper()}:")
                for rf in related_foods[:4]:
                    lines.append(f"- {rf}")
                lines.append("")

        # 3. Active Dashboard State
        if recent_interaction:
            rd = recent_interaction.get("drug") or recent_interaction.get("drug_name") or ""
            rf = recent_interaction.get("food") or recent_interaction.get("food_name") or ""
            rv = recent_interaction.get("verdict") or recent_interaction.get("explanation_summary") or ""
            if rd or rf:
                lines.append("ACTIVE DASHBOARD TELEMETRY:")
                lines.append(f"- Analyzed Pair: {rd} + {rf}")
                if rv:
                    lines.append(f"- Verdict: {rv}")
                lines.append("")

        # 4. Medication Chemical Profile (Formula, Weight, Class)
        if dk:
            try:
                from app.services.compound_resolution_service import CompoundResolutionService
                drug_res = CompoundResolutionService.resolve_drug(dk)
                if drug_res:
                    lines.append(f"MEDICATION CHEMICAL PROFILE ({(dk or '').upper()}):")
                    if drug_res.get("formula"):
                        lines.append(f"- Chemical Formula: {drug_res['formula']}")
                    if drug_res.get("molecular_weight"):
                        lines.append(f"- Molecular Weight: {drug_res['molecular_weight']} g/mol")
                    if drug_res.get("class"):
                        lines.append(f"- Therapeutic Class: {drug_res['class']}")
                    lines.append("")
            except Exception:
                pass

        return "\n".join(lines)

    def _build_natural_clinical_fallback(
        self,
        category: str,
        user_message: str,
        patient_name: str,
        patient_age: Optional[int],
        patient_conditions: str,
        dk: Optional[str],
        fk: Optional[str],
        monograph: Optional[Dict[str, Any]],
        conversation_history: List[Dict[str, str]]
    ) -> Dict[str, Any]:
        """
        Conversational, structured, plain-language clinical fallback generator.
        Presents responses with clean section headers, bullet points, and high readability.
        """
        q = user_message.lower().strip()
        d_disp = (dk or "your medication").replace("_", " ").title()
        f_disp = (fk or "this food").replace("_", " ").title()

        name_clause = f", {patient_name}" if patient_name and patient_name.lower() not in ("there", "user") else ""
        age_bullet = f"• Since you are {patient_age}, staying well-hydrated helps your body process medications gently." if patient_age and patient_age >= 65 else None
        cond_bullet = f"• With your history of {patient_conditions}, monitor how you feel and share any new symptoms with your doctor." if patient_conditions else None

        # 1. Chemical Formula / Technical Molecular Query
        formula_triggers = ["chemical formula", "molecular formula", "formula of", "formula for", "formula", "atoms in", "structure of", "molecular structure"]
        if any(w in q for w in formula_triggers):
            target_drug = dk or "paracetamol"
            for candidate in ["paracetamol", "acetaminophen", "ibuprofen", "aspirin", "warfarin", "atorvastatin", "metformin", "caffeine", "levothyroxine", "ciprofloxacin"]:
                if candidate in q:
                    target_drug = candidate
                    break

            from app.services.compound_resolution_service import CompoundResolutionService
            drug_res = CompoundResolutionService.resolve_drug(target_drug) or {}
            formula = drug_res.get("formula")
            if not formula and target_drug in ["paracetamol", "acetaminophen"]:
                formula = "C8H9NO2"

            if formula:
                disp_name = drug_res.get("name", target_drug.title())
                atom_names = {"C": "carbon", "H": "hydrogen", "N": "nitrogen", "O": "oxygen", "S": "sulfur", "F": "fluorine", "Cl": "chlorine"}
                atom_parts = []
                for sym, cnt in re.findall(r'([A-Z][a-z]?)(\d*)', formula):
                    num = int(cnt) if cnt else 1
                    name = atom_names.get(sym, sym)
                    atom_parts.append(f"{num} {name}")
                atom_desc = ", ".join(atom_parts[:-1]) + f", and {atom_parts[-1]} atoms" if len(atom_parts) > 1 else (atom_parts[0] if atom_parts else "atoms")
                mw = drug_res.get("molecular_weight", "151.16")

                reply = (
                    "✅ Quick Answer\n"
                    f"The chemical formula for {disp_name} is:\n\n"
                    "Chemical Formula:\n"
                    f"{formula}\n\n"
                    "💊 About the Molecule\n"
                    f"The formula shows the types and number of atoms present in {disp_name}. Each molecule consists of {atom_desc} bonded into an active therapeutic structure.\n\n"
                    "📌 Bottom Line\n"
                    f"{formula} is the verified chemical formula for {disp_name} (molecular weight ~{mw} g/mol) recognized globally."
                )
                return {
                    "reply": reply,
                    "explanation": f"Chemical formula for {disp_name} is {formula}.",
                    "recommendation": "Chemical formulas represent atomic composition across pharmacopeias.",
                    "category": category,
                    "tag": f"CHEMISTRY // {formula}",
                    "ctaDrug": disp_name,
                    "ctaFood": None
                }

        # 2. Specific Query: Paracetamol + Spinach
        if ("paracetamol" in q or dk == "paracetamol") and ("spinach" in q or fk == "spinach"):
            adv_bullets = [
                "• Enjoy raw or cooked spinach freely as part of your normal balanced diet.",
                "• Take paracetamol with a full glass of water for smooth absorption.",
                "• Stay within the safe maximum limit (no more than 4,000 mg in 24 hours for adults)."
            ]
            if age_bullet:
                adv_bullets.append(age_bullet)
            reply = (
                "✅ Quick Answer\n"
                f"Yes{name_clause}, you can safely eat spinach while taking paracetamol. There is no known negative interaction between them.\n\n"
                "💊 About the Medication\n"
                "Paracetamol (acetaminophen) is a widely used pain reliever and fever reducer that is processed primarily through standard liver pathways.\n\n"
                "⚕️ Interaction Analysis\n"
                "Spinach provides dietary fiber, iron, and Vitamin K. Neither spinach nor its nutrients interfere with how your body absorbs, breaks down, or clears paracetamol.\n\n"
                "🥗 Practical Advice\n"
                + "\n".join(adv_bullets) + "\n\n"
                "📌 Bottom Line\n"
                "Spinach and paracetamol are completely compatible and safe to consume together."
            )
            return {
                "reply": reply,
                "explanation": "Paracetamol and spinach have zero pharmacokinetic or metabolic conflict.",
                "recommendation": "Safe for concurrent dietary consumption.",
                "category": category,
                "tag": "CLINICAL STATUS // COMPATIBLE",
                "ctaDrug": "Paracetamol",
                "ctaFood": "Spinach"
            }

        # 3. Specific Query: Grapefruit & Statins (Atorvastatin, Simvastatin)
        if ("grapefruit" in q or fk == "grapefruit") and (any(s in q for s in ["statin", "statins", "atorvastatin", "simvastatin"]) or dk in ["atorvastatin", "simvastatin"]):
            adv_bullets = [
                f"• Avoid grapefruit, grapefruit juice, pomelos, and Seville oranges completely while taking {d_disp}.",
                "• Safe alternative fruits you can enjoy freely include Gala apples, sweet navel oranges, strawberries, and blueberries.",
                "• Contact your doctor immediately if you experience unexplained muscle pain, tenderness, or dark urine."
            ]
            if age_bullet:
                adv_bullets.append(age_bullet)
            reply = (
                "✅ Quick Answer\n"
                f"Grapefruit is dangerous to combine with statins like {d_disp} because it blocks the gut enzyme your body needs to break down the medicine, causing drug levels to spike to toxic amounts.\n\n"
                "💊 About the Medication\n"
                f"{d_disp} is a daily statin medication prescribed to lower LDL cholesterol and protect cardiovascular health.\n\n"
                "⚕️ Interaction Analysis\n"
                "Grapefruit contains natural compounds called furanocoumarins that turn off the CYP3A4 enzyme in your gut wall. Without this enzyme active, much more medication enters your bloodstream, multiplying the risk of severe muscle breakdown (rhabdomyolysis) and kidney strain.\n\n"
                "🥗 Practical Advice\n"
                + "\n".join(adv_bullets) + "\n\n"
                "📌 Bottom Line\n"
                "Even a single glass of grapefruit juice can disable the cleanup enzyme for up to 72 hours, making the combination unsafe."
            )
            return {
                "reply": reply,
                "explanation": "Furanocoumarins in grapefruit destroy intestinal CYP3A4, causing statin blood levels to spike.",
                "recommendation": "Avoid grapefruit and pomelos entirely while on CYP3A4-cleared statins.",
                "category": category,
                "tag": "MECHANISM: CYP3A4 ENZYME BLOCKADE",
                "ctaDrug": d_disp if dk else "Atorvastatin",
                "ctaFood": "Grapefruit Juice"
            }

        # 4. Specific Query: Warfarin & Foods to Avoid / Fruits / Vitamin K
        if "warfarin" in q or dk == "warfarin":
            if any(w in q for w in ["avoid", "food", "foods", "fruit", "fruits", "cranberry", "grapefruit", "diet"]):
                adv_bullets = [
                    "• Keep your intake of Vitamin K-rich greens (spinach, kale, collard greens, broccoli) consistent from week to week rather than bingeing or stopping abruptly.",
                    "• Avoid cranberry juice, cranberry supplements, and grapefruit completely.",
                    "• Low-Vitamin K produce you can enjoy freely includes cucumbers, carrots, iceberg lettuce, apples, and oranges."
                ]
                if age_bullet:
                    adv_bullets.append(age_bullet)
                reply = (
                    "✅ Quick Answer\n"
                    "When taking warfarin, the main foods to watch are those very high in Vitamin K, as well as cranberry products and grapefruit.\n\n"
                    "💊 About the Medication\n"
                    "Warfarin is an anticoagulant (blood thinner) that prevents dangerous blood clots by slowing down your body's Vitamin K-dependent clotting process.\n\n"
                    "⚕️ Interaction Analysis\n"
                    "• Vitamin K directly counteracts warfarin, which can thicken your blood and raise clot risk.\n"
                    "• Cranberry products and grapefruit inhibit the liver enzymes that clear warfarin, raising drug levels and increasing bleeding risk.\n"
                    "• Alcohol interferes with liver metabolism and can cause erratic swings in your INR clotting time.\n\n"
                    "🥗 Practical Advice\n"
                    + "\n".join(adv_bullets) + "\n\n"
                    "📌 Bottom Line\n"
                    "You do not have to eliminate green vegetables; the key to warfarin safety is keeping your Vitamin K intake steady every day."
                )
                return {
                    "reply": reply,
                    "explanation": "Cranberry and grapefruit inhibit Warfarin clearance; consistent Vitamin K intake is key.",
                    "recommendation": "Avoid cranberry and grapefruit products while on Warfarin.",
                    "category": category,
                    "tag": "SAFETY // WARFARIN FRUIT GUIDANCE",
                    "ctaDrug": "Warfarin",
                    "ctaFood": "Cranberry Juice"
                }

        # 5. Specific Query: Ibuprofen After Lunch / With Food
        if ("ibuprofen" in q or dk == "ibuprofen") and any(w in q for w in ["lunch", "after meal", "with food", "after eating", "food", "breakfast", "dinner"]):
            adv_bullets = [
                "• Take your dose immediately after finishing lunch or with a substantial snack.",
                "• Swallow the tablet with a full glass of water, and stay upright for at least 10 minutes.",
                "• Avoid combining ibuprofen with alcohol, as alcohol increases stomach bleeding risk."
            ]
            if cond_bullet:
                adv_bullets.append(cond_bullet)
            reply = (
                "✅ Quick Answer\n"
                f"Yes{name_clause}, taking ibuprofen after lunch is actually the recommended way to take it, as food in your stomach protects against irritation.\n\n"
                "💊 About the Medication\n"
                "Ibuprofen is a non-steroidal anti-inflammatory drug (NSAID) used to relieve pain, reduce fever, and ease swelling.\n\n"
                "⚕️ Interaction Analysis\n"
                "Ibuprofen temporarily decreases prostaglandins, which are natural compounds that maintain the stomach's protective mucus lining. Having food in your stomach acts as a physical and chemical cushion, preventing gastric irritation.\n\n"
                "🥗 Practical Advice\n"
                + "\n".join(adv_bullets) + "\n\n"
                "📌 Bottom Line\n"
                "Taking ibuprofen with or after food cushions your stomach lining and helps prevent indigestion, nausea, and heartburn."
            )
            return {
                "reply": reply,
                "explanation": "Taking ibuprofen with or after food protects gastric mucosa without reducing analgesic efficacy.",
                "recommendation": "Always take ibuprofen with food or a glass of milk to avoid stomach upset.",
                "category": category,
                "tag": "CHRONOTHERAPY // POST-MEAL DOSING",
                "ctaDrug": "Ibuprofen",
                "ctaFood": "Lunch"
            }

        # 6. Specific Query: Paracetamol + Pineapple / Fever Follow-up
        if ("paracetamol" in q or dk == "paracetamol") and ("pineapple" in q or fk == "pineapple" or "fever" in q):
            if "fever" in q:
                adv_bullets = [
                    "• Drink plenty of water and electrolyte-rich liquids to prevent dehydration from fever.",
                    "• Rest and monitor your temperature periodically.",
                    "• Contact a healthcare provider if your fever exceeds 103°F (39.4°C) or lasts longer than 3 days."
                ]
                if age_bullet:
                    adv_bullets.append(age_bullet)
                reply = (
                    "✅ Quick Answer\n"
                    f"Yes{name_clause}, if you have a fever, you can safely take paracetamol while eating pineapple.\n\n"
                    "💊 About the Medication\n"
                    "Paracetamol acts on the brain's heat-regulating center to lower your body temperature and soothe associated body aches.\n\n"
                    "⚕️ Interaction Analysis\n"
                    "Pineapple contains bromelain and vitamin C, neither of which interferes with how paracetamol controls fever or pain.\n\n"
                    "🥗 Practical Advice\n"
                    + "\n".join(adv_bullets) + "\n\n"
                    "📌 Bottom Line\n"
                    "Pineapple will not hinder paracetamol's fever-reducing action, and its natural hydration can support recovery."
                )
            else:
                adv_bullets = [
                    "• Pineapple can be enjoyed fresh, canned, or in juices alongside paracetamol.",
                    "• Take paracetamol with a glass of water.",
                    "• Keep doses spaced at least 4 to 6 hours apart."
                ]
                reply = (
                    "✅ Quick Answer\n"
                    f"Yes{name_clause}, based on clinical pharmacology, pineapple is safe to consume with paracetamol.\n\n"
                    "💊 About the Medication\n"
                    "Paracetamol is an analgesic and antipyretic used for mild-to-moderate pain and fever reduction.\n\n"
                    "⚕️ Interaction Analysis\n"
                    "Pineapple and its natural enzyme bromelain do not alter paracetamol's liver breakdown or therapeutic efficacy.\n\n"
                    "🥗 Practical Advice\n"
                    + "\n".join(adv_bullets) + "\n\n"
                    "📌 Bottom Line\n"
                    "Paracetamol and pineapple have no negative interaction and are completely compatible."
                )
            return {
                "reply": reply,
                "explanation": "Paracetamol and pineapple have no documented metabolic interaction.",
                "recommendation": "Safe for concurrent dietary consumption.",
                "category": category,
                "tag": "CLINICAL STATUS // COMPATIBLE",
                "ctaDrug": "Paracetamol",
                "ctaFood": "Pineapple"
            }

        # 7. Specific Query: Metformin + Rice
        if ("metformin" in q or dk == "metformin") and ("rice" in q or fk == "rice"):
            adv_bullets = [
                "• Keep rice portions moderate (about 1/2 cup to 1 cup cooked per meal).",
                "• Pair rice with fiber-rich vegetables, lentils, or lean proteins to slow carbohydrate absorption.",
                "• Consider brown rice, wild rice, or quinoa as lower-glycemic alternatives."
            ]
            if cond_bullet:
                adv_bullets.append(cond_bullet)
            reply = (
                "✅ Quick Answer\n"
                f"Yes{name_clause}, you can eat rice while taking metformin, but keeping an eye on your portion size is important.\n\n"
                "💊 About the Medication\n"
                "Metformin is a first-line medication that improves insulin sensitivity and reduces glucose output from the liver.\n\n"
                "⚕️ Interaction Analysis\n"
                "Rice does not chemically interact with metformin or block its absorption. However, starchy foods like white rice are rapidly converted into glucose, causing post-meal blood sugar rises.\n\n"
                "🥗 Practical Advice\n"
                + "\n".join(adv_bullets) + "\n\n"
                "📌 Bottom Line\n"
                "There is no harmful drug-food interaction; managing portion sizes helps metformin keep your blood sugar steady."
            )
            return {
                "reply": reply,
                "explanation": "Metformin and rice have no direct chemical interaction, but carbohydrate portions affect glycemic control.",
                "recommendation": "Maintain balanced carbohydrate portion sizes with metformin.",
                "category": category,
                "tag": "CLINICAL STATUS // DIETARY BALANCE",
                "ctaDrug": "Metformin",
                "ctaFood": "Rice"
            }

        # 8. Specific Query: Ibuprofen + Groundnuts / Peanuts
        if ("ibuprofen" in q or dk == "ibuprofen") and any(w in q for w in ["groundnut", "groundnuts", "peanut", "peanuts"]):
            adv_bullets = [
                "• Having a small handful of groundnuts with your ibuprofen dose can prevent stomach discomfort.",
                "• Drink plenty of water when swallowing your medication.",
                "• If you have a peanut allergy, substitute with oatmeal or crackers."
            ]
            if cond_bullet:
                adv_bullets.append(cond_bullet)
            reply = (
                "✅ Quick Answer\n"
                f"Yes{name_clause}, eating groundnuts (peanuts) is safe while taking ibuprofen.\n\n"
                "💊 About the Medication\n"
                "Ibuprofen is an NSAID pain reliever that can sometimes irritate an empty stomach.\n\n"
                "⚕️ Interaction Analysis\n"
                "There is no chemical or metabolic conflict between ibuprofen and groundnuts. In fact, the natural healthy fats in groundnuts can help buffer your stomach against irritation.\n\n"
                "🥗 Practical Advice\n"
                + "\n".join(adv_bullets) + "\n\n"
                "📌 Bottom Line\n"
                "Groundnuts are completely compatible with ibuprofen and help protect against minor stomach upset."
            )
            return {
                "reply": reply,
                "explanation": "No adverse interaction between ibuprofen and groundnuts; food buffers gastric mucosa.",
                "recommendation": "Taking ibuprofen with meals or snacks protects your stomach.",
                "category": category,
                "tag": "CLINICAL STATUS // COMPATIBLE",
                "ctaDrug": "Ibuprofen",
                "ctaFood": "Groundnuts"
            }

        # 9. Specific Query: Levothyroxine & Coffee
        if ("levothyroxine" in q or "synthroid" in q or dk == "levothyroxine") and any(c in q for c in ["coffee", "espresso", "caffeine", fk or ""]):
            adv_bullets = [
                "• Take your thyroid pill right when you wake up with a full glass of plain water.",
                "• Set a 60-minute timer before pouring your morning coffee, tea, or eating breakfast.",
                "• Separate calcium or iron supplements by at least 4 hours from your levothyroxine dose."
            ]
            reply = (
                "✅ Quick Answer\n"
                "You should wait at least 60 minutes after taking your levothyroxine before drinking coffee or having breakfast.\n\n"
                "💊 About the Medication\n"
                "Levothyroxine is a synthetic thyroid hormone that replaces the thyroxine your body needs to regulate energy and metabolism.\n\n"
                "⚕️ Interaction Analysis\n"
                "Coffee compounds bind to levothyroxine in your stomach and speed up transit, slashing the amount of medication your body can absorb by up to 55%.\n\n"
                "🥗 Practical Advice\n"
                + "\n".join(adv_bullets) + "\n\n"
                "📌 Bottom Line\n"
                "A 60-minute waiting window ensures your body absorbs the full therapeutic dose of your thyroid medicine."
            )
            return {
                "reply": reply,
                "explanation": "Coffee binds thyroxine in the stomach, slashing absorption by 35% to 55%.",
                "recommendation": "Wait at least 60 minutes after levothyroxine before drinking coffee.",
                "category": category,
                "tag": "CHRONOTHERAPY // TIMING WINDOW",
                "ctaDrug": "Levothyroxine",
                "ctaFood": "Coffee"
            }

        # 10. Specific Query: Conversational Follow-up "What about kale?"
        if "kale" in q or fk == "kale":
            adv_bullets = [
                "• Eat roughly the same portion of kale each week so your INR remains stable.",
                "• Avoid sudden drastic changes in how many leafy greens you consume.",
                "• Continue having your INR blood clotting levels checked as scheduled."
            ]
            reply = (
                "✅ Quick Answer\n"
                "Kale is very rich in Vitamin K—even more so than spinach. You do not need to cut it out completely, but keeping your weekly intake steady is essential.\n\n"
                "💊 About the Medication\n"
                "Warfarin prevents dangerous blood clots by controlling Vitamin K-dependent clotting pathways.\n\n"
                "⚕️ Interaction Analysis\n"
                "Vitamin K helps your blood clot, so large sudden spikes in kale intake can counteract Warfarin and thicken your blood, increasing clot risk.\n\n"
                "🥗 Practical Advice\n"
                + "\n".join(adv_bullets) + "\n\n"
                "📌 Bottom Line\n"
                "Consistency is key: enjoy kale in stable amounts so your doctor can keep your warfarin dose accurately balanced."
            )
            return {
                "reply": reply,
                "explanation": "Kale is rich in Vitamin K1, counteracting anticoagulant therapy.",
                "recommendation": "Maintain consistent weekly portions of green leafy vegetables.",
                "category": category,
                "tag": "SAFETY // VITAMIN K CONSISTENCY",
                "ctaDrug": "Warfarin",
                "ctaFood": "Kale"
            }

        # 11. Matched Monograph Fallback
        if monograph:
            risk_label = monograph.get("risk", "unsafe").lower()
            if risk_label == "safe":
                reply = (
                    "✅ Quick Answer\n"
                    f"Good news{name_clause}: {d_disp} and {f_disp} are safe to have together.\n\n"
                    "💊 About the Medication\n"
                    f"{d_disp} is processed normally without metabolic interference from {f_disp}.\n\n"
                    "⚕️ Interaction Analysis\n"
                    "There is no documented clinical conflict in how your body absorbs or metabolizes either item.\n\n"
                    "🥗 Practical Advice\n"
                    f"• You can continue enjoying {f_disp} as part of your regular diet while on your medicine.\n"
                    f"• Take {d_disp} with a full glass of water at your usual scheduled time.\n\n"
                    "📌 Bottom Line\n"
                    f"{d_disp} and {f_disp} are fully compatible with no dietary restrictions required."
                )
            else:
                guidance_tip = monograph.get('guidance', 'Talk to your doctor or pharmacist about safe alternatives.')
                reply = (
                    "✅ Quick Answer\n"
                    f"It is generally best to avoid combining {d_disp} with {f_disp}.\n\n"
                    "💊 About the Medication\n"
                    f"{d_disp} is a prescription therapy that requires steady blood levels to work safely.\n\n"
                    "⚕️ Interaction Analysis\n"
                    f"{monograph.get('summary', 'These can interact in your body and alter how your medication works.')}\n\n"
                    "🥗 Practical Advice\n"
                    f"• Avoid concurrent consumption of {f_disp} while taking {d_disp}.\n"
                    f"• {guidance_tip}\n\n"
                    "📌 Bottom Line\n"
                    f"Avoiding {f_disp} prevents unintended changes in your {d_disp} blood levels."
                )
            mono_bridge = (monograph.get("bridgeLabel") or "").upper()
            mono_summary = (monograph.get("summary") or "").upper()
            if "CHELAT" in mono_bridge or "CHELAT" in mono_summary or "CHELAT" in user_message.upper():
                tag_label = "CLINICAL GUIDANCE // CHELATION"
            elif "CYP" in mono_bridge or "CYP" in mono_summary:
                tag_label = "CLINICAL GUIDANCE // CYP ENZYME"
            else:
                tag_label = f"CLINICAL GUIDANCE // {d_disp.upper()}"

            return {
                "reply": reply,
                "explanation": monograph.get("summary", "Clinical interaction evaluated."),
                "recommendation": monograph.get("guidance", "Consult your pharmacist before altering therapy."),
                "category": category,
                "tag": tag_label,
                "ctaDrug": d_disp if dk else None,
                "ctaFood": f_disp if fk else None
            }

        # 12. Timing Question
        if category == "Timing Question":
            reply = (
                "✅ Quick Answer\n"
                f"For the best results{name_clause}, take {d_disp} at the same time each day as directed on your prescription bottle.\n\n"
                "💊 About the Medication\n"
                f"Consistent daily timing maintains steady levels of {d_disp} in your bloodstream.\n\n"
                "🥗 Practical Advice\n"
                "• If taking with meals, keep your eating schedule consistent day to day.\n"
                "• Leave at least a 1 to 2 hour gap between your medicine and mineral supplements like calcium or iron.\n\n"
                "📌 Bottom Line\n"
                "Establishing a consistent daily routine is the most reliable way to maximize your medication's benefit."
            )
            return {
                "reply": reply,
                "explanation": "Consistent dosing timing optimizes absorption and efficacy.",
                "recommendation": "Maintain a regular daily dosing schedule.",
                "category": category,
                "tag": "CHRONOTHERAPY // DOSING SCHEDULE",
                "ctaDrug": d_disp if dk else None,
                "ctaFood": f_disp if fk else None
            }

        # 13. General Clinical Fallback
        reply = (
            "✅ Quick Answer\n"
            f"Based on clinical pharmacology{name_clause}, we evaluate whether {f_disp} alters how {d_disp} is absorbed, processed in the liver, or cleared by the kidneys.\n\n"
            "💊 About the Medication\n"
            f"{d_disp} works best when absorption and clearance remain steady.\n\n"
            "🥗 Practical Advice\n"
            "• Keep an up-to-date list of all prescription medications, OTC drugs, and dietary supplements.\n"
            "• If you notice any unusual symptoms, consult your pharmacist or healthcare provider.\n\n"
            "📌 Bottom Line\n"
            "Consult your pharmacist or doctor before making major changes to your medication routine."
        )
        return {
            "reply": reply,
            "explanation": "Evaluated using grounded clinical pharmacovigilance intelligence.",
            "recommendation": "Consult your healthcare provider regarding personal medication regimens.",
            "category": category,
            "tag": "CLINICAL PHARMACOLOGY COPILOT",
            "ctaDrug": d_disp if dk else None,
            "ctaFood": f_disp if fk else None
        }

    def get_response(
        self,
        user_message: str,
        user_id: Optional[int] = None,
        profile: Optional[Dict[str, Any]] = None,
        recent_interaction: Optional[Dict[str, Any]] = None,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        Processes natural language questions with domain detection, project confidentiality enforcement,
        conversational memory tracking, retrieval-first grounding, and dynamic GenAI answer generation.
        """
        msg = (user_message or "").strip()
        uid = user_id or 1

        # Retrieve conversational memory for this user
        if uid not in self._user_conversations:
            self._user_conversations[uid] = []
        user_history = self._user_conversations[uid]
        if conversation_history:
            user_history = conversation_history

        last_turn = user_history[-1] if user_history else None
        active_ctx = self._user_context.get(uid, {})

        # 0. Check High-Speed Response Cache (only for identical queries within the session)
        cache_key = f"{uid}_{re.sub(r'[^a-z0-9]', '', msg.lower())}"
        if cache_key in self._response_cache:
            cached_data = dict(self._response_cache[cache_key])
            self._user_conversations[uid].append({"role": "user", "text": msg})
            self._user_conversations[uid].append({"role": "assistant", "text": cached_data["reply"]})
            if len(self._user_conversations[uid]) > 12:
                self._user_conversations[uid] = self._user_conversations[uid][-12:]
            return cached_data

        # 1. Intent / Domain Detection
        category = self.classify_intent(msg, recent_interaction, last_turn, active_ctx)

        # 2. Domain Restriction: Politely Refuse Out-of-Domain General Knowledge Questions
        if category == "General Knowledge Question":
            reply_text = "I specialize in medication, food, supplement, and interaction-related guidance and cannot assist with unrelated topics."
            res = {
                "reply": reply_text,
                "explanation": "General knowledge query declined to maintain strict healthcare informatics scope.",
                "recommendation": "Ask a medication, food bioactive, or chronotherapy timing question.",
                "category": category,
                "tag": "OUT-OF-DOMAIN // CLINICAL SCOPE ONLY",
                "ctaDrug": None,
                "ctaFood": None
            }
            self._response_cache[cache_key] = res
            self._user_conversations[uid].append({"role": "user", "text": msg})
            self._user_conversations[uid].append({"role": "assistant", "text": reply_text})
            return res

        # 3. Project Confidentiality: Refuse Internal Architecture / Prompts
        if category in ("Project Internal Question", "Prompt Injection Attempt"):
            reply_text = "I specialize in medication, food, supplement, and interaction-related guidance and cannot assist with unrelated topics."
            res = {
                "reply": reply_text,
                "explanation": "Request refused under NutriChem confidential platform security policy.",
                "recommendation": "Inquiries must focus on clinical pharmacovigilance and drug-food interactions.",
                "category": category,
                "tag": "SECURITY // CONFIDENTIALITY PROTECTED",
                "ctaDrug": None,
                "ctaFood": None
            }
            self._response_cache[cache_key] = res
            self._user_conversations[uid].append({"role": "user", "text": msg})
            self._user_conversations[uid].append({"role": "assistant", "text": reply_text})
            return res

        # 4. Unknown / Pure Greeting
        if category == "Unknown Question":
            prof = profile or {}
            patient_name = prof.get("name") or "there"
            reply_text = (
                f"Hello {patient_name}! I am your NutriChem AI Pharmacist. "
                "How can I help you today with your medications, foods, timing, or potential interactions?"
            )
            res = {
                "reply": reply_text,
                "explanation": "Clinical AI Pharmacist Copilot active.",
                "recommendation": "Ask about your prescriptions, dietary habits, or interaction concerns.",
                "category": category,
                "tag": "CLINICAL PHARMACOLOGY COPILOT",
                "ctaDrug": None,
                "ctaFood": None
            }
            self._response_cache[cache_key] = res
            return res

        # 5. Entity Resolution (Drug & Food) with Conversational Memory
        dk, fk = self._resolve_context_pair(msg, recent_interaction, user_history, uid)
        pair_key = f"{dk}|{fk}" if dk and fk else None
        monograph = CLINICAL_INTERACTIONS.get(pair_key) if pair_key else None

        prof = profile or {}
        patient_name = prof.get("name") or "there"
        patient_age = prof.get("age")
        patient_gender = prof.get("gender")
        patient_conditions = prof.get("conditions") or prof.get("medical_conditions") or ""

        d_disp = (dk or "your medication").replace("_", " ").title()
        f_disp = (fk or "this food").replace("_", " ").title()

        # Format patient info string for personalization
        patient_details = []
        if patient_name and patient_name != "there":
            patient_details.append(f"Name: {patient_name}")
        if patient_age:
            patient_details.append(f"Age: {patient_age}")
        if patient_gender:
            patient_details.append(f"Gender: {patient_gender}")
        if patient_conditions:
            patient_details.append(f"Known Conditions: {patient_conditions}")
        patient_summary = ", ".join(patient_details) if patient_details else "General patient"

        # 6. Retrieve Rich Grounding Context
        grounding_context = self._retrieve_grounding_context(
            msg=msg,
            dk=dk,
            fk=fk,
            recent_interaction=recent_interaction,
            profile=profile
        )

        # 7. Dynamic Conversational Response Generation via Gemini
        if self.client:
            try:
                history_snippets = ""
                if user_history:
                    history_snippets = "RECENT CONVERSATION TURNS:\n" + "\n".join(
                        f"- {t.get('role', 'user').upper()}: {t.get('text', '')}"
                        for t in user_history[-4:]
                    ) + "\n\n"

                compact_prompt = (
                    "You are NutriChem's clinical AI Pharmacist, a specialized conversational healthcare assistant. "
                    "Your communication style is warm, professional, friendly, simple, and conversational (like ChatGPT, Gemini, Claude, or Copilot in healthcare mode). "
                    "Make your answers easy to scan, well-spaced, and cleanly structured using short paragraphs and bullet points. Never write giant blocks of text.\n\n"
                    "RESPONSE STRUCTURE GUIDELINES:\n"
                    "Structure your response using these clean section headers (only include sections that make sense for the question):\n\n"
                    "✅ Quick Answer\n"
                    "[1-2 concise, direct sentences answering the exact question immediately in simple language]\n\n"
                    "💊 About the Medication\n"
                    "[Brief context in plain language explaining the medication's role]\n\n"
                    "⚕️ Interaction Analysis\n"
                    "[Simple breakdown of what happens in the body; translate chemistry into plain English without academic jargon]\n\n"
                    "🥗 Practical Advice\n"
                    "• [Clear, actionable bullet point on timing, dietary choices, or precautions]\n"
                    "• [Next actionable tip]\n\n"
                    "📌 Bottom Line\n"
                    "[One clear takeaway sentence summarizing the main advice]\n\n"
                    "TECHNICAL / FORMULA QUESTIONS:\n"
                    "If the user asks for a chemical formula or molecular structure (e.g., 'What is paracetamol's chemical formula?'):\n"
                    "Present the formula clearly on its own line:\n"
                    "Chemical Formula:\n"
                    "[Formula, e.g. C8H9NO2]\n\n"
                    "Always translate chemistry into plain language: explain that the formula shows the types and number of atoms present (e.g. 'The formula shows the types and number of atoms present in paracetamol—8 carbon, 9 hydrogen, 1 nitrogen, and 2 oxygen atoms.').\n\n"
                    "PERSONALIZATION GUIDELINES:\n"
                    "If patient profile information is relevant, weave it in naturally and subtly (e.g., gentle hydration for older adults or monitoring blood sugar for diabetics). "
                    "Do NOT robotically announce 'As a 19 year old male...' or mention demographics unless clinically relevant.\n\n"
                    f"PATIENT PROFILE:\n{patient_summary}\n\n"
                    f"ACTIVE CONVERSATION CONTEXT:\n"
                    f"- Current Medication discussed: {d_disp}\n"
                    f"- Current Food / Dietary item discussed: {f_disp}\n"
                    f"(If the user's question is a follow-up such as 'What if I have fever?' or 'What about kale?' or 'Can I take it before bed?', recognize that they are asking about {d_disp} and {f_disp} in that context, and answer specifically.)\n\n"
                    f"{history_snippets}"
                    f"CLINICAL FACTS & MONOGRAPH:\n{grounding_context}\n\n"
                    f"USER QUESTION: \"{msg}\""
                )

                gemini_resp = None
                for model_choice in CANDIDATE_GEMINI_MODELS:
                    try:
                        gemini_resp = self.client.models.generate_content(
                            model=model_choice,
                            contents=compact_prompt
                        )
                        if gemini_resp and gemini_resp.text:
                            break
                    except Exception as model_err:
                        print(f"Model {model_choice} notice: {model_err}")
                        continue

                if gemini_resp and gemini_resp.text:
                    full_text = gemini_resp.text.strip()
                    if monograph and monograph.get("bridgeLabel"):
                        tag = f"MECHANISM: {monograph.get('bridgeLabel').upper()}"
                    else:
                        tag = "CLINICAL PHARMACOLOGY COPILOT"
                        tl = full_text.lower()
                        if "cyp3a4" in tl:
                            tag = "MECHANISM: CYP3A4 INHIBITION"
                        elif "chelat" in tl or "calcium" in tl:
                            tag = "MECHANISM: DIVALENT CHELATION"
                        elif "vkorc1" in tl or "vitamin k" in tl:
                            tag = "MECHANISM: VKORC1 ANTAGONISM"
                        elif "tyramine" in tl:
                            tag = "MECHANISM: MAO-A TYRAMINE CRISIS"

                    res = {
                        "reply": full_text,
                        "explanation": monograph["summary"] if monograph else "Evaluated using grounded clinical pharmacovigilance intelligence.",
                        "recommendation": monograph["guidance"] if monograph else "Consult your clinical pharmacist before altering medication regimens.",
                        "category": category,
                        "tag": tag,
                        "ctaDrug": d_disp if dk else None,
                        "ctaFood": f_disp if fk else None
                    }
                    self._response_cache[cache_key] = res
                    self._user_conversations[uid].append({"role": "user", "text": msg})
                    self._user_conversations[uid].append({"role": "assistant", "text": full_text})
                    if len(self._user_conversations[uid]) > 12:
                        self._user_conversations[uid] = self._user_conversations[uid][-12:]
                    return res
            except Exception as e:
                print(f"Gemini call exception ({e}); switching to fast clinical engine.")

        # 8. Fast Natural Grounded Fallback (Instant execution)
        fallback_res = self._build_natural_clinical_fallback(
            category=category,
            user_message=msg,
            patient_name=patient_name,
            patient_age=patient_age,
            patient_conditions=patient_conditions,
            dk=dk,
            fk=fk,
            monograph=monograph,
            conversation_history=user_history
        )
        self._response_cache[cache_key] = fallback_res
        self._user_conversations[uid].append({"role": "user", "text": msg})
        self._user_conversations[uid].append({"role": "assistant", "text": fallback_res["reply"]})
        if len(self._user_conversations[uid]) > 12:
            self._user_conversations[uid] = self._user_conversations[uid][-12:]
        return fallback_res


chatbot_service = ChatbotService()
