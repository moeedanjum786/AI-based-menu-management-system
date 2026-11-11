import os
import re
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")


def _to_float(val, default=0.0) -> float:
    try:
        return float(val or default)
    except (ValueError, TypeError):
        return default


def _normalise_dietary(raw: Optional[str]) -> Optional[str]:
    """Map any user input to 'veg' | 'non-veg' | None."""
    if not raw:
        return None
    r = raw.lower().strip()
    if any(w in r for w in ["non-veg", "non_veg", "nonveg", "meat", "chicken", "beef", "mutton", "fish"]):
        return "non-veg"
    if any(w in r for w in ["veg", "vegetarian", "vegan", "veggie"]):
        return "veg"
    return None


def _normalise_spice(raw: Optional[str]) -> Optional[str]:
    """Map any user input to 'mild' | 'medium' | 'hot' | None."""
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


# Explicit meat / non-vegetarian keywords (if any is present in name or description, dish is non-veg)
MEAT_KEYWORDS = [
    "chicken", "beef", "mutton", "fish", "lamb", "prawn", "prawns", "shrimp",
    "kabab", "kebab", "tikka", "karahi", "nihari", "korma", "keema",
    "steak", "burger", "patty", "meat", "wings", "nuggets", "zinger", "bacon", "pepperoni"
]

def _is_veg_dish(dish: Dict[str, Any]) -> bool:
    """Accurately decide if a dish is vegetarian using name, category, description, and tags."""
    name = (dish.get("name") or "").lower()
    cat = (dish.get("category") or "").lower()
    desc = (dish.get("description") or "").lower()
    tags = " ".join(str(t).lower() for t in (dish.get("dietaryTags") or []))

    # Any explicit non-veg ingredients immediately make it non-veg
    if any(w in name for w in MEAT_KEYWORDS):
        return False
    if any(w in desc for w in MEAT_KEYWORDS):
        return False

    # Check for vegetarian indicators
    if "vegetarian" in tags or "vegan" in tags:
        return True

    if cat in ["beverages", "desserts", "drinks", "sweets"]:
        return True

    # Known classic vegetarian dishes / sides / staples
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
    Intelligent Recommendation Engine:
    1. Extracts intent from query (e.g. 'i want rice', 'something to drink', 'sweet/dessert', 'vegetarian').
    2. Strictly filters by dietary & budget if specified.
    3. Ranks candidates prioritizing keyword relevancy, ratings, and customer favorites.
    4. Generates an appetizing explanation.
    """
    if not available_dishes:
        return {
            "reply": "Our menu is currently loading. Please check back in a moment!",
            "dishes": []
        }

    q_lower = (user_query or "").lower().strip()

    # ── 1. Intent Extraction from Text Query ───────────────────────────────
    # Dietary intent
    dietary = _normalise_dietary(dietary)
    if not dietary:
        if any(w in q_lower for w in ["vegetarian", " veg ", "veggie", "vegan", "without chicken", "no meat", "without meat"]):
            dietary = "veg"
        elif any(w in q_lower for w in ["non-veg", "non veg", "nonveg", "meat", "chicken", "beef", "mutton", "fish"]):
            dietary = "non-veg"

    # Spice intent
    spice_level = _normalise_spice(spice_level)
    if not spice_level:
        if any(w in q_lower for w in ["mild", "not spicy", "light spice", "no spice", "sweet"]):
            spice_level = "mild"
        elif any(w in q_lower for w in ["extra spicy", "very spicy", "extra hot", "very hot"]):
            spice_level = "hot"
        elif any(w in q_lower for w in ["spicy", "hot", "fiery"]):
            spice_level = "hot"
        elif "medium" in q_lower:
            spice_level = "medium"

    # Budget intent from query string (e.g. "under 500", "below 1000", "max 800")
    if not max_budget:
        budget_match = re.search(
            r'(?:under|below|max|within|less than|budget)\s*(?:pkr|rs\.?|rupees?)?\s*([\d,]+)',
            q_lower
        )
        if budget_match:
            try:
                max_budget = float(budget_match.group(1).replace(",", ""))
            except ValueError:
                pass

    # Food Category & Ingredient Concept Matchers
    concept_keywords: List[str] = []

    # Rice intent
    if any(w in q_lower for w in ["rice", "biryani", "chawal", "pulao", "fried rice"]):
        concept_keywords.extend(["rice", "biryani", "fried rice"])

    # Drink / Beverage intent
    if any(w in q_lower for w in ["drink", "beverage", "juice", "coffee", "margarita", "soda", "water", "shake", "refreshing"]):
        concept_keywords.extend(["beverage", "beverages", "juice", "coffee", "margarita", "soda", "water", "drink"])

    # Dessert / Sweet intent
    if any(w in q_lower for w in ["dessert", "sweet", "ice cream", "brownie", "gulab jamun", "kheer", "cake"]):
        concept_keywords.extend(["dessert", "desserts", "sweet", "brownie", "ice cream", "gulab jamun", "kheer"])

    # BBQ / Grill intent
    if any(w in q_lower for w in ["bbq", "grill", "tikka", "kabab", "kebab", "charcoal"]):
        concept_keywords.extend(["bbq", "tikka", "kabab", "kebab", "grilled"])

    # Burger / Fast food intent
    if any(w in q_lower for w in ["burger", "fast food", "fries", "sandwich", "nuggets"]):
        concept_keywords.extend(["burger", "fast food", "fries", "sandwich", "nuggets"])

    # General search tokens from query
    stop_words = {
        "i", "want", "like", "some", "need", "give", "show", "me", "a", "an", "the",
        "to", "and", "or", "for", "with", "without", "please", "can", "have", "something",
        "good", "best", "food", "dish", "dishes", "item", "items", "recommend", "suggestion"
    }
    query_tokens = [w for w in re.findall(r'[a-zA-Z0-9]+', q_lower) if len(w) > 2 and w not in stop_words]

    # ── 2. Candidate Filtering & Relevance Scoring ──────────────────────────
    matched_candidates = []
    relaxed_candidates = []

    for dish in available_dishes:
        price = _to_float(dish.get("price"), 0)
        rating = _to_float(dish.get("avgRating") or dish.get("rating"), 4.0)
        pos_share = _to_float(dish.get("positiveShare"), 80)
        name = (dish.get("name") or "").lower()
        cat = (dish.get("category") or "").lower()
        desc = (dish.get("description") or "").lower()
        full_text = f"{name} {cat} {desc}"

        # ── Budget Filter (Strict) ───────────────────────────────────────────
        if max_budget and max_budget > 0 and price > max_budget:
            continue

        # ── Dietary Filter (Strict) ──────────────────────────────────────────
        is_veg = _is_veg_dish(dish)
        if dietary == "veg" and not is_veg:
            continue
        if dietary == "non-veg" and is_veg:
            # When customer specifically wants meat, don't show pure veg unless relaxing
            pass

        # ── Spice Match ──────────────────────────────────────────────────────
        dish_spice = _spice_score(dish)
        spice_matches = True
        if spice_level == "mild" and dish_spice == "hot":
            spice_matches = False
        elif spice_level == "hot" and dish_spice == "mild":
            spice_matches = False

        # ── Relevance Boost from Query & Concepts ────────────────────────────
        relevance_score = 0.0

        # High priority concept matches (e.g. 'rice', 'drink', 'biryani')
        for ck in concept_keywords:
            if ck in name:
                relevance_score += 25.0
            elif ck in cat:
                relevance_score += 20.0
            elif ck in desc:
                relevance_score += 12.0

        # Token matches from natural language
        for token in query_tokens:
            if token in name:
                relevance_score += 15.0
            elif token in cat:
                relevance_score += 8.0
            elif token in desc:
                relevance_score += 5.0

        # Badge and quality boosts
        badge_boost = 0.0
        if dish.get("isTopPick") or dish.get("badgeLabel") in ("BEST SELLER", "TOP RATED"):
            badge_boost += 6.0
        elif dish.get("isChefChoice") or dish.get("badgeLabel") in ("CHEF SIGNATURE", "HOUSE SPECIAL", "FEATURED"):
            badge_boost += 4.0

        # Total Composite Score:
        # High weighting on relevance + solid weight on customer rating and satisfaction
        total_score = relevance_score + (rating * 8.0) + (pos_share * 0.08) + badge_boost

        candidate_record = (total_score, relevance_score, rating, dish)

        if spice_matches:
            matched_candidates.append(candidate_record)
        else:
            relaxed_candidates.append(candidate_record)

    # ── 3. Candidate Pool Selection ─────────────────────────────────────────
    # If the user asked for a specific concept (e.g. 'rice' or 'drink'),
    # prioritize candidates that actually have relevance_score > 0!
    has_specific_concept = bool(concept_keywords or query_tokens)

    if has_specific_concept:
        # Filter pool to items with relevant keyword matches first
        strictly_relevant = [c for c in matched_candidates if c[1] > 0]
        if not strictly_relevant:
            strictly_relevant = [c for c in relaxed_candidates if c[1] > 0]

        if strictly_relevant:
            pool = strictly_relevant
        elif matched_candidates:
            pool = matched_candidates
        else:
            pool = relaxed_candidates
    else:
        pool = matched_candidates if matched_candidates else relaxed_candidates

    # If completely empty (e.g. no dishes under tiny budget), fallback to highest rated
    if not pool:
        pool = [(float(d.get("avgRating") or 4.0) * 10, 0.0, float(d.get("avgRating") or 4.0), d) for d in available_dishes]

    # Sort descending by total score, then rating
    pool.sort(key=lambda x: (x[0], x[2]), reverse=True)
    top_dishes = [item[3] for item in pool[:4]]

    # ── 4. Generate Engaging Explanation ───────────────────────────────────
    reply = generate_explanation(user_query, top_dishes, dietary, spice_level, max_budget)

    return {
        "reply": reply,
        "dishes": top_dishes
    }


def generate_explanation(
    user_query: str,
    top_dishes: List[Dict[str, Any]],
    dietary: Optional[str],
    spice_level: Optional[str],
    max_budget: Optional[float]
) -> str:
    """Generate an appetizing, context-aware dining recommendation."""
    if not top_dishes:
        return "I couldn't find an exact match for those specific preferences, but I invite you to explore our house specialties on the menu below!"

    # ── 1. Call Gemini if API Key Present ──────────────────────────────────
    if GEMINI_API_KEY:
        try:
            import google.generativeai as genai
            genai.configure(api_key=GEMINI_API_KEY)
            model = genai.GenerativeModel("gemini-1.5-flash")

            dish_summaries = "; ".join([
                f"{d['name']} ({d.get('category', 'Dish')}, PKR {d['price']}, ⭐{_to_float(d.get('avgRating') or d.get('rating'), 4.5):.1f})"
                for d in top_dishes
            ])

            prefs = []
            if dietary == "veg":
                prefs.append("pure vegetarian (no meat)")
            elif dietary == "non-veg":
                prefs.append("non-vegetarian")
            if spice_level:
                prefs.append(f"{spice_level} spice")
            if max_budget:
                prefs.append(f"budget under PKR {int(max_budget)}")

            pref_str = ", ".join(prefs) if prefs else "diner request"

            prompt = (
                f"You are the friendly AI dining concierge at 'The Royal Mughal Court'. "
                f"A guest asked: \"{user_query or 'What do you recommend?'}\". "
                f"Preferences: {pref_str}. "
                f"You picked these exact dishes from the menu: {dish_summaries}. "
                f"Write a warm, concise 2-sentence response directly addressing what they asked for "
                f"(e.g. if they asked for rice, mention the rice dishes; if drinks, mention the beverages; if vegetarian, highlight the vegetarian flavors). "
                f"Do not use markdown bolding (no asterisks). Keep it natural, polite, and appetizing."
            )
            response = model.generate_content(prompt)
            if response and response.text:
                cleaned = response.text.replace("*", "").strip()
                return cleaned
        except Exception as e:
            print(f"Gemini generation error, falling back to dynamic template: {e}")

    # ── 2. Dynamic Rule-Based Template Fallback ──────────────────────────────
    top = top_dishes[0]
    top_name = top["name"]
    top_rating = _to_float(top.get("avgRating") or top.get("rating"), 4.5)

    q_lower = (user_query or "").lower()

    if any(w in q_lower for w in ["rice", "biryani", "fried rice"]):
        if len(top_dishes) > 1:
            return f"For a satisfying rice dish, I highly recommend our {top_name} (rated {top_rating:.1f} stars) and {top_dishes[1]['name']}, both freshly prepared with fragrant basmati and rich seasoning."
        return f"For aromatic rice, our top choice is {top_name} (rated {top_rating:.1f} stars), cooked to royal perfection!"

    if any(w in q_lower for w in ["drink", "beverage", "juice", "coffee", "soda", "water"]):
        if len(top_dishes) > 1:
            return f"To refresh your palate, try our popular {top_name} or {top_dishes[1]['name']}, chilled and served fresh to order."
        return f"To quench your thirst, our guest-favorite {top_name} (rated {top_rating:.1f} stars) is freshly prepared and wonderfully refreshing."

    if dietary == "veg":
        if len(top_dishes) > 1:
            return f"Here are our top vegetarian specialties: {top_name} (rated {top_rating:.1f} stars) and {top_dishes[1]['name']}. Both are 100% vegetarian, authentic, and beloved by diners."
        return f"Our chef highly recommends {top_name} (rated {top_rating:.1f} stars) — delicious, 100% vegetarian, and crafted with fresh ingredients."

    if len(top_dishes) > 1:
        return f"Based on your preferences, our top recommendations are {top_name} (rated {top_rating:.1f} stars) and {top_dishes[1]['name']}, freshly made to order and rated best by our guests."

    return f"I recommend our {top_name} (rated {top_rating:.1f} stars), one of our finest royal dishes prepared fresh for your table."
