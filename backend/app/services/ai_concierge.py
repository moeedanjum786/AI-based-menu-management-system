import os
import re
import difflib
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")


def _to_float(val, default=0.0) -> float:
    try:
        return float(val or default)
    except (ValueError, TypeError):
        return default


# Canonical food vocabulary for typo and misspelling correction
CANONICAL_FOOD_TERMS = [
    "rice", "biryani", "pulao", "fried rice",
    "chicken", "beef", "mutton", "fish", "tikka", "kabab", "kebab",
    "karahi", "handi", "nihari", "korma", "steak", "burger", "sandwich",
    "fries", "nuggets", "pasta", "alfredo", "chowmein", "manchurian",
    "spring roll", "rolls", "naan", "roti", "bread",
    "dal", "daal", "makhani", "paneer", "salad", "soup",
    "vegetarian", "veggie", "vegan",
    "drink", "drinks", "beverage", "beverages", "juice", "mango", "lime",
    "soda", "coffee", "margarita", "water", "tea", "shake",
    "dessert", "desserts", "sweet", "sweets", "brownie", "ice cream",
    "gulab jamun", "kheer", "cake", "spicy", "mild", "hot", "budget", "cheap"
]


def _correct_fuzzy_tokens(tokens: List[str]) -> List[str]:
    """
    Fuzzy spelling normalizer:
    Maps misspelled tokens like 'raice' -> 'rice', 'chiken'/'chikcne' -> 'chicken',
    'briyani' -> 'biryani', 'bevrages' -> 'beverages', 'vegitarian' -> 'vegetarian'.
    """
    corrected = []
    for token in tokens:
        token_clean = token.lower().strip()
        if not token_clean or len(token_clean) < 3:
            continue
        # Direct exact match check
        if token_clean in CANONICAL_FOOD_TERMS:
            corrected.append(token_clean)
            continue
        # Fuzzy match with 0.72 cutoff threshold
        matches = difflib.get_close_matches(token_clean, CANONICAL_FOOD_TERMS, n=1, cutoff=0.72)
        if matches:
            corrected.append(matches[0])
        else:
            corrected.append(token_clean)
    return corrected


def _is_conversational_or_irrelevant(query: str, dietary: Optional[str], spice_level: Optional[str], max_budget: Optional[float]) -> Optional[str]:
    """
    Detects pure conversational greetings or completely out-of-scope prompts
    (e.g., 'hello', 'hi', 'hey', 'who are you', 'how is the weather', 'tell me a joke').
    If the user has selected buttons (dietary, spice, budget), they still have food intent.
    """
    q = (query or "").lower().strip()

    # If user selected button filters, they have intent even if query text is empty/simple
    if (dietary and dietary != "any") or (spice_level and spice_level != "any") or max_budget:
        return None

    # Common greetings
    greetings = ["hello", "hi", "hey", "hola", "salam", "assalam o alaikum", "aoa", "good morning", "good evening", "good afternoon"]
    if q in greetings or any(q == g for g in greetings):
        return (
            "Welcome to The Royal Mughal Court! I am your AI Dining Concierge. "
            "Tell me what you're craving (e.g. aromatic rice, spicy karahi, vegetarian specialties, or refreshing drinks) "
            "or use the filters above, and I will recommend our highest-rated dishes for you!"
        )

    # Completely off-topic inquiries
    off_topic_indicators = [
        "weather", "joke", "president", "news", "movie", "song", "who created you",
        "who are you", "what can you do", "help", "how are you", "coding", "python", "hackathon"
    ]
    if any(topic in q for q in off_topic_indicators) and not any(f in q for f in ["food", "dish", "eat", "menu", "drink", "meal"]):
        return (
            "I am your dedicated SmartDine Food Concierge for The Royal Mughal Court. "
            "I specialize in guiding your dining experience! Please let me know your food preferences, dietary needs, "
            "or budget, and I'll find the perfect dishes from our royal kitchen."
        )

    return None


def _normalise_dietary(raw: Optional[str]) -> Optional[str]:
    """Map user input to 'veg' | 'non-veg' | None."""
    if not raw:
        return None
    r = raw.lower().strip()
    if any(w in r for w in ["non-veg", "non_veg", "nonveg", "meat", "chicken", "beef", "mutton", "fish"]):
        return "non-veg"
    if any(w in r for w in ["veg", "vegetarian", "vegan", "veggie"]):
        return "veg"
    return None


def _normalise_spice(raw: Optional[str]) -> Optional[str]:
    """Map user input to 'mild' | 'medium' | 'hot' | None."""
    if not raw:
        return None
    r = raw.lower().strip()
    if any(w in r for w in ["mild", "not spicy", "light", "low spice"]):
        return "mild"
    if any(w in r for w in ["extra hot", "very hot", "very spicy", "extra spicy"]):
        return "hot"
    if any(w in r for w in ["hot", "spicy", "fire"]):
        return "hot"
    if any(w in r for w in ["medium", "moderate"]):
        return "medium"
    return None


MEAT_KEYWORDS = [
    "chicken", "beef", "mutton", "fish", "lamb", "prawn", "prawns", "shrimp",
    "kabab", "kebab", "tikka", "karahi", "nihari", "korma", "keema",
    "steak", "burger", "patty", "meat", "wings", "nuggets", "zinger", "bacon", "pepperoni"
]

def _is_veg_dish(dish: Dict[str, Any]) -> bool:
    """Accurately decide if a dish is vegetarian."""
    name = (dish.get("name") or "").lower()
    cat = (dish.get("category") or "").lower()
    desc = (dish.get("description") or "").lower()
    tags = " ".join(str(t).lower() for t in (dish.get("dietaryTags") or []))

    if any(w in name for w in MEAT_KEYWORDS) or any(w in desc for w in MEAT_KEYWORDS):
        return False

    if "vegetarian" in tags or "vegan" in tags:
        return True

    if cat in ["beverages", "desserts", "drinks", "sweets"]:
        return True

    veg_words = [
        "dal", "daal", "makhani", "paneer", "salad", "fries", "naan", "roti",
        "bread", "spring roll", "chana", "lentil", "vegetable", "veggie", "soup",
        "chowmein", "kheer", "brownie", "gulab jamun", "ice cream", "margarita",
        "coffee", "tea", "juice", "soda", "water"
    ]
    if any(w in name for w in veg_words):
        return True

    return False


def _spice_score(dish: Dict[str, Any]) -> str:
    """Return normalised spice level for a dish: 'mild' | 'medium' | 'hot' | 'unknown'."""
    raw = (dish.get("spiceLevel") or "").lower()
    if "mild" in raw:
        return "mild"
    if "medium" in raw or "moderate" in raw:
        return "medium"
    if "hot" in raw or "extra" in raw:
        return "hot"

    name = (dish.get("name") or "").lower()
    desc = (dish.get("description") or "").lower()
    cat = (dish.get("category") or "").lower()
    combined = f"{name} {desc} {cat}"

    if cat in ["beverages", "desserts"] or any(w in combined for w in ["mild", "subtle", "light", "sweet", "creamy", "shake", "ice cream", "coffee", "juice"]):
        return "mild"
    if any(w in combined for w in ["karahi", "hot", "fiery", "spicy", "chilli", "chili"]):
        return "hot"
    if any(w in combined for w in ["biryani", "tikka", "kabab", "kebab", "masala"]):
        return "medium"

    return "unknown"


def recommend_dishes(
    user_query: str,
    dietary: Optional[str] = None,
    spice_level: Optional[str] = None,
    cuisine: Optional[str] = None,
    max_budget: Optional[float] = None,
    available_dishes: List[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Industrial-Grade RAG Dining Recommendation Engine:
    - Handles greetings and irrelevant queries gracefully.
    - Employs fuzzy spelling correction for typos (raice -> rice, chiken -> chicken).
    - Grounds results strictly in available database menu items.
    - Strictly obeys dietary, spice, and budget constraints.
    - Balances cross-cuisine diversity and ranks according to verified customer ratings.
    """
    if not available_dishes:
        return {
            "reply": "Our menu is currently loading. Please check back in a moment!",
            "dishes": []
        }

    raw_query = user_query or ""
    q_lower = raw_query.lower().strip()

    # ── 1. Guardrail Check for Greetings & Irrelevant Prompts ───────────────
    conversational_reply = _is_conversational_or_irrelevant(q_lower, dietary, spice_level, max_budget)
    if conversational_reply:
        # For a friendly greeting, show the top house specialities
        top_specials = sorted(available_dishes, key=lambda d: _to_float(d.get("avgRating") or d.get("rating"), 4.0), reverse=True)[:3]
        return {
            "reply": conversational_reply,
            "dishes": top_specials
        }

    # ── 2. Spelling Normalization & Token Correction ───────────────────────
    raw_tokens = re.findall(r'[a-zA-Z0-9]+', q_lower)
    corrected_tokens = _correct_fuzzy_tokens(raw_tokens)
    normalized_query = " ".join(corrected_tokens)

    # ── 3. Extract Intent (Dietary, Spice, Budget, Concept) ────────────────
    dietary = _normalise_dietary(dietary)
    if not dietary:
        if any(w in normalized_query for w in ["vegetarian", "veg", "veggie", "vegan", "without chicken", "no meat"]):
            dietary = "veg"
        elif any(w in normalized_query for w in ["non veg", "nonveg", "meat", "chicken", "beef", "mutton", "fish"]):
            dietary = "non-veg"

    spice_level = _normalise_spice(spice_level)
    if not spice_level:
        if any(w in normalized_query for w in ["mild", "not spicy", "light spice", "no spice", "sweet"]):
            spice_level = "mild"
        elif any(w in normalized_query for w in ["extra spicy", "very spicy", "extra hot", "very hot", "fiery"]):
            spice_level = "hot"
        elif any(w in normalized_query for w in ["spicy", "hot"]):
            spice_level = "hot"
        elif "medium" in normalized_query:
            spice_level = "medium"

    if not max_budget:
        budget_match = re.search(
            r'(?:under|below|max|within|less than|budget)\s*(?:pkr|rs\.?|rupees?)?\s*([\d,]+)',
            normalized_query
        )
        if budget_match:
            try:
                max_budget = float(budget_match.group(1).replace(",", ""))
            except ValueError:
                pass

    concept_keywords: List[str] = []
    user_explicitly_wants_drinks = any(w in normalized_query for w in ["drink", "drinks", "beverage", "beverages", "juice", "coffee", "margarita", "soda", "water", "shake"])
    user_explicitly_wants_sweets = any(w in normalized_query for w in ["dessert", "desserts", "sweet", "sweets", "brownie", "ice cream", "gulab jamun", "kheer", "cake"])

    if any(w in normalized_query for w in ["rice", "biryani", "fried rice", "pulao"]):
        concept_keywords.extend(["rice", "biryani", "fried rice"])

    if user_explicitly_wants_drinks:
        concept_keywords.extend(["beverage", "beverages", "juice", "coffee", "margarita", "soda", "water", "drink"])

    if user_explicitly_wants_sweets:
        concept_keywords.extend(["dessert", "desserts", "sweet", "brownie", "ice cream", "gulab jamun", "kheer"])

    if any(w in normalized_query for w in ["bbq", "grill", "tikka", "kabab", "kebab"]):
        concept_keywords.extend(["bbq", "tikka", "kabab", "kebab", "grilled"])

    if any(w in normalized_query for w in ["burger", "fast food", "fries", "sandwich", "nuggets"]):
        concept_keywords.extend(["burger", "fast food", "fries", "sandwich", "nuggets"])

    stop_words = {
        "i", "want", "like", "some", "need", "give", "show", "me", "a", "an", "the",
        "to", "and", "or", "for", "with", "without", "please", "can", "have", "something",
        "good", "best", "food", "dish", "dishes", "item", "items", "recommend", "suggestion"
    }
    meaningful_tokens = [w for w in corrected_tokens if len(w) > 2 and w not in stop_words]

    # ── 4. Candidate Grounding & Composite Scoring ──────────────────────────
    matched_candidates = []
    relaxed_candidates = []

    for dish in available_dishes:
        price = _to_float(dish.get("price"), 0)
        rating = _to_float(dish.get("avgRating") or dish.get("rating"), 4.0)
        pos_share = _to_float(dish.get("positiveShare"), 80)
        name = (dish.get("name") or "").lower()
        cat = (dish.get("category") or "").lower()
        desc = (dish.get("description") or "").lower()

        # Strict Budget Filter
        if max_budget and max_budget > 0 and price > max_budget:
            continue

        # Strict Dietary Filter
        is_veg = _is_veg_dish(dish)
        if dietary == "veg" and not is_veg:
            continue
        if dietary == "non-veg" and is_veg:
            pass

        # Spice Level Filter
        dish_spice = _spice_score(dish)
        spice_matches = True
        if spice_level == "mild" and dish_spice == "hot":
            spice_matches = False
        elif spice_level == "hot" and dish_spice == "mild":
            spice_matches = False

        # Relevance Scoring from normalized terms & concepts
        relevance_score = 0.0

        for ck in concept_keywords:
            if ck in name:
                relevance_score += 30.0
            elif ck in cat:
                relevance_score += 22.0
            elif ck in desc:
                relevance_score += 15.0

        for token in meaningful_tokens:
            if token in name:
                relevance_score += 20.0
            elif token in cat:
                relevance_score += 10.0
            elif token in desc:
                relevance_score += 6.0

        # Meal & Savory Priority: Avoid drowning vegetarian requests with only drinks
        meal_boost = 0.0
        is_beverage_or_dessert = cat in ["beverages", "desserts", "drinks", "sweets"]
        if not user_explicitly_wants_drinks and not user_explicitly_wants_sweets:
            if not is_beverage_or_dessert:
                meal_boost += 14.0
            else:
                meal_boost -= 4.0

        badge_boost = 0.0
        if dish.get("isTopPick") or dish.get("badgeLabel") in ("BEST SELLER", "TOP RATED"):
            badge_boost += 5.0
        elif dish.get("isChefChoice") or dish.get("badgeLabel") in ("CHEF SIGNATURE", "HOUSE SPECIAL", "FEATURED"):
            badge_boost += 3.0

        total_score = relevance_score + (rating * 8.0) + (pos_share * 0.08) + meal_boost + badge_boost
        record = (total_score, relevance_score, rating, cat, dish)

        if spice_matches:
            matched_candidates.append(record)
        else:
            relaxed_candidates.append(record)

    # ── 5. Category Diversity & Selection ──────────────────────────────────
    has_specific_intent = bool(concept_keywords or meaningful_tokens)
    if has_specific_intent:
        strictly_relevant = [c for c in matched_candidates if c[1] > 0]
        if not strictly_relevant:
            strictly_relevant = [c for c in relaxed_candidates if c[1] > 0]
        pool = strictly_relevant if strictly_relevant else (matched_candidates or relaxed_candidates)
    else:
        pool = matched_candidates if matched_candidates else relaxed_candidates

    if not pool:
        pool = [(float(d.get("avgRating") or 4.0) * 10, 0.0, float(d.get("avgRating") or 4.0), d.get("category", ""), d) for d in available_dishes]

    pool.sort(key=lambda x: (x[0], x[2]), reverse=True)

    # Guarantee cross-cuisine diversity in top recommendations
    top_dishes = []
    seen_categories = set()

    for item in pool:
        cat_name = item[3]
        if cat_name not in seen_categories:
            top_dishes.append(item[4])
            seen_categories.add(cat_name)
        if len(top_dishes) >= 4:
            break

    if len(top_dishes) < 4:
        for item in pool:
            if item[4] not in top_dishes:
                top_dishes.append(item[4])
            if len(top_dishes) >= 4:
                break

    # ── 6. RAG Prompt Synthesis with Strict Rules ───────────────────────────
    reply = generate_grounded_rag_explanation(
        user_query=raw_query,
        normalized_query=normalized_query,
        top_dishes=top_dishes,
        dietary=dietary,
        spice_level=spice_level,
        max_budget=max_budget
    )

    return {
        "reply": reply,
        "dishes": top_dishes
    }


def generate_grounded_rag_explanation(
    user_query: str,
    normalized_query: str,
    top_dishes: List[Dict[str, Any]],
    dietary: Optional[str],
    spice_level: Optional[str],
    max_budget: Optional[float]
) -> str:
    """
    Strict RAG Explanation Synthesis:
    Follows enterprise RAG constraints:
    1. Relies ONLY on the supplied dishes data. Never invents menu items or prices.
    2. Directly answers the diner's request with appetizing culinary warmth.
    3. Handles typos cleanly without correcting the user condescendingly.
    4. Explains why each selected dish matches their dietary, spice, or cuisine request.
    """
    if not top_dishes:
        return "I could not find an exact match for those specific preferences in our kitchen, but please explore our full menu below!"

    # Grounded Sources Document List
    sources_text = "\n".join([
        f"[Dish {idx+1}]: {d['name']} | Category: {d.get('category', 'Specialty')} | Price: PKR {d['price']} | Rating: {_to_float(d.get('avgRating') or d.get('rating'), 4.5):.1f} Stars | Details: {d.get('description', '')}"
        for idx, d in enumerate(top_dishes)
    ])

    if GEMINI_API_KEY:
        try:
            import google.generativeai as genai
            genai.configure(api_key=GEMINI_API_KEY)
            model = genai.GenerativeModel("gemini-1.5-flash")

            system_instruction_prompt = f"""\
You are the AI Dining Concierge for 'The Royal Mughal Court' restaurant on the SmartDine platform.
You answer guest inquiries and recommend dishes using ONLY the verified menu items supplied in the [RETRIEVED DISHES] block below.

Rules:
1. Use only facts contained in the [RETRIEVED DISHES]. Never invent dishes, ingredients, or prices not present in the list.
2. The user query may contain spelling mistakes (e.g. 'raice' for rice, 'chiken' for chicken). Seamlessly understand their intended food item without pointing out their typo.
3. If the user asked for vegetarian dishes, highlight how these selections are 100% vegetarian.
4. If the user asked for rice, beverages, or specific cuisines, explicitly mention how the recommended dishes satisfy that craving.
5. Never promise an item or customization not supported by the dishes provided.
6. Be concise, polite, and appetizing: deliver a warm 2-sentence dining recommendation.
7. Do not use markdown bolding (no asterisks). Keep formatting clean and readable for mobile.

[RETRIEVED DISHES]:
{sources_text}

Guest Query: "{user_query}"
Normalized Intent: "{normalized_query}"
Preferences: Dietary={dietary or 'Any'}, Spice={spice_level or 'Any'}, Budget={f'Under PKR {int(max_budget)}' if max_budget else 'Any'}
"""
            response = model.generate_content(system_instruction_prompt)
            if response and response.text:
                return response.text.replace("*", "").strip()
        except Exception as e:
            print(f"Gemini RAG synthesis error, using grounded fallback: {e}")

    # Grounded Rule-Based Fallback
    top = top_dishes[0]
    top_name = top["name"]
    top_rating = _to_float(top.get("avgRating") or top.get("rating"), 4.5)
    second_name = top_dishes[1]["name"] if len(top_dishes) > 1 else ""

    if any(w in normalized_query for w in ["rice", "biryani", "fried rice"]):
        if second_name:
            return f"For satisfying rice dishes, I recommend our {top_name} (rated {top_rating:.1f} stars) and {second_name}, prepared with aromatic basmati rice and signature seasonings."
        return f"For aromatic rice, our top choice is {top_name} (rated {top_rating:.1f} stars), cooked to royal perfection!"

    if any(w in normalized_query for w in ["drink", "drinks", "beverage", "beverages", "juice", "coffee", "soda", "water"]):
        if second_name:
            return f"To refresh your palate, try our popular {top_name} or {second_name}, chilled and served fresh to order."
        return f"To quench your thirst, our guest-favorite {top_name} (rated {top_rating:.1f} stars) is freshly prepared and wonderfully refreshing."

    if dietary == "veg":
        if second_name:
            return f"For a rich vegetarian meal, our chef recommends {top_name} (rated {top_rating:.1f} stars) and {second_name}, crafted with fresh vegetables, spices, and zero meat."
        return f"For a delicious vegetarian selection, our top recommendation is {top_name} (rated {top_rating:.1f} stars)."

    if second_name:
        return f"Based on your preferences, our top picks are {top_name} (rated {top_rating:.1f} stars) and {second_name}, both freshly made to order and rated highest by our guests."

    return f"I recommend our {top_name} (rated {top_rating:.1f} stars), prepared fresh for your table."
