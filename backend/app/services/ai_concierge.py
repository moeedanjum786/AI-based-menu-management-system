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
    if any(w in r for w in ["non-veg", "non_veg", "nonveg", "meat", "chicken", "beef", "mutton"]):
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


def _is_veg_dish(dish: Dict[str, Any]) -> bool:
    """Decide if a dish is vegetarian using name, category and tags."""
    name = (dish.get("name") or "").lower()
    cat = (dish.get("category") or "").lower()
    tags = " ".join(t.lower() for t in (dish.get("dietaryTags") or []))
    desc = (dish.get("description") or "").lower()

    meat_words = ["chicken", "beef", "mutton", "fish", "lamb", "prawn", "shrimp",
                  "kabab", "tikka", "biryani", "nihari", "korma", "karahi",
                  "steak", "burger", "keema", "bun kebab", "bun kabab"]
    if any(w in name or w in desc for w in meat_words):
        return False

    veg_indicators = ["veg", "vegetarian", "vegan", "dal", "chana", "lentil",
                      "salad", "fries", "naan", "bread", "rice plain", "dessert",
                      "beverage", "juice", "coffee", "tea", "cake", "ice cream"]
    if any(w in name or w in cat or w in tags or w in desc for w in veg_indicators):
        return True

    # Desserts/beverages are generally veg
    if cat in ["desserts", "beverages", "drinks", "sweets"]:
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
    # Infer from name/description
    name = (dish.get("name") or "").lower()
    desc = (dish.get("description") or "").lower()
    combined = name + " " + desc
    if any(w in combined for w in ["mild", "subtle", "light", "sweet", "creamy"]):
        return "mild"
    if any(w in combined for w in ["spicy", "hot", "fiery", "extra", "peri"]):
        return "hot"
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
    Hybrid Recommendation Engine grounded in live database dishes.
    Filters → Scores → Ranks → Explains (via Gemini or rule-based fallback).
    """
    if not available_dishes:
        return {
            "reply": "Our menu is currently loading. Please check back in a moment!",
            "dishes": []
        }

    q_lower = (user_query or "").lower()

    # ── Normalise / extract intent ──────────────────────────────────────────
    dietary = _normalise_dietary(dietary)
    if not dietary:
        if any(w in q_lower for w in ["vegetarian", " veg ", "vegan", "veggie", "no meat"]):
            dietary = "veg"
        elif any(w in q_lower for w in ["chicken", "beef", "mutton", "meat", "non-veg", "nonveg"]):
            dietary = "non-veg"

    spice_level = _normalise_spice(spice_level)
    if not spice_level:
        if any(w in q_lower for w in ["mild", "not spicy", "light spice", "no spice"]):
            spice_level = "mild"
        elif any(w in q_lower for w in ["extra spicy", "very spicy", "extra hot", "very hot"]):
            spice_level = "hot"
        elif any(w in q_lower for w in ["spicy", "hot", "fiery"]):
            spice_level = "hot"
        elif "medium" in q_lower:
            spice_level = "medium"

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

    # ── Keyword extraction for text-boost ──────────────────────────────────
    boost_words = [w for w in q_lower.split() if len(w) > 2 and w not in
                   {"the", "and", "for", "with", "that", "want", "like", "some", "give", "best",
                    "top", "good", "dish", "food", "meal", "menu", "please", "recommend"}]

    # ── Build candidates with scores ───────────────────────────────────────
    hard_pass = []   # all constraints satisfied
    soft_pass = []   # only budget satisfied (dietary/spice relaxed)

    for dish in available_dishes:
        price = _to_float(dish.get("price"), 0)
        rating = _to_float(dish.get("avgRating"), 4.0)
        pos_share = _to_float(dish.get("positiveShare"), 80)
        name = (dish.get("name") or "").lower()
        cat = (dish.get("category") or "").lower()
        desc = (dish.get("description") or "").lower()

        # ── Budget filter (hard) ────────────────────────────────────────
        if max_budget and max_budget > 0 and price > max_budget:
            continue  # always exclude over-budget

        # ── Dietary filter ──────────────────────────────────────────────
        dietary_ok = True
        if dietary == "veg":
            dietary_ok = _is_veg_dish(dish)
        elif dietary == "non-veg":
            dietary_ok = not _is_veg_dish(dish)

        # ── Spice filter ────────────────────────────────────────────────
        spice_ok = True
        dish_spice = _spice_score(dish)
        if spice_level == "mild":
            # Only pass dishes explicitly mild or unknown (don't block unknown)
            spice_ok = dish_spice in ("mild", "unknown")
        elif spice_level == "medium":
            spice_ok = dish_spice in ("medium", "mild", "unknown")
        elif spice_level == "hot":
            spice_ok = dish_spice in ("hot", "medium", "unknown")

        # ── Cuisine filter ──────────────────────────────────────────────
        cuisine_ok = True
        if cuisine and cuisine.lower() not in ("all", "any"):
            cuisine_ok = cuisine.lower() in cat

        # ── Text boost from freeform query ──────────────────────────────
        text_boost = sum(2 for w in boost_words if w in name or w in cat or w in desc)

        # ── Badge boosts ────────────────────────────────────────────────
        badge_boost = 0
        if dish.get("isTopPick") or dish.get("badgeLabel") in ("BEST SELLER", "TOP RATED"):
            badge_boost = 5
        elif dish.get("isChefChoice") or dish.get("badgeLabel") in ("CHEF'S CHOICE", "HOUSE SPECIAL"):
            badge_boost = 3

        score = (rating * 10) + (pos_share * 0.1) + badge_boost + text_boost

        entry = (score, dish)
        if dietary_ok and spice_ok and cuisine_ok:
            hard_pass.append(entry)
        else:
            soft_pass.append(entry)

    # ── Choose candidate pool ───────────────────────────────────────────────
    if len(hard_pass) >= 2:
        pool = hard_pass
    elif hard_pass:
        # Pad with soft-pass to reach at least 3
        pool = hard_pass + soft_pass[:max(0, 3 - len(hard_pass))]
    elif soft_pass:
        # All filters relaxed
        pool = soft_pass
    else:
        pool = [(0, d) for d in available_dishes]

    pool.sort(key=lambda x: x[0], reverse=True)
    top_dishes = [item[1] for item in pool[:4]]

    # ── Generate explanation ────────────────────────────────────────────────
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
    """Generate a warm, personalised recommendation note."""
    if not top_dishes:
        return "I couldn't find an exact match for those preferences, but please explore our menu below!"

    # ── Gemini natural language generation ─────────────────────────────────
    if GEMINI_API_KEY:
        try:
            import google.generativeai as genai
            genai.configure(api_key=GEMINI_API_KEY)
            model = genai.GenerativeModel("gemini-1.5-flash")

            dish_summaries = "; ".join([
                f"{d['name']} (PKR {d['price']}, ⭐{_to_float(d.get('avgRating'), 4.0):.1f}"
                f"{', ' + d['spiceLevel'] if d.get('spiceLevel') else ''})"
                for d in top_dishes
            ])
            prefs = []
            if dietary:
                prefs.append(f"dietary: {dietary}")
            if spice_level:
                prefs.append(f"spice: {spice_level}")
            if max_budget:
                prefs.append(f"budget under PKR {int(max_budget)}")

            pref_str = ", ".join(prefs) if prefs else "no specific filters"
            prompt = (
                f"You are the friendly AI dining concierge at 'The Royal Mughal Court' on SmartDine. "
                f"A guest asked: \"{user_query or 'What do you recommend?'}\". "
                f"Guest preferences: {pref_str}. "
                f"You selected these dishes from the live menu: {dish_summaries}. "
                f"Write a warm, inviting 2-sentence recommendation explaining why these dishes suit their taste. "
                f"Be appetizing and concise. Do not use markdown bold or asterisks."
            )
            response = model.generate_content(prompt)
            if response and response.text:
                return response.text.strip()
        except Exception as e:
            print(f"Gemini API call failed, using rule-based fallback: {e}")

    # ── Rule-based fallback ─────────────────────────────────────────────────
    top = top_dishes[0]
    top_name = top["name"]
    top_rating = _to_float(top.get("avgRating"), 4.0)

    reasons = []
    if dietary == "veg":
        reasons.append("vegetarian-friendly options")
    elif dietary == "non-veg":
        reasons.append("rich non-veg selections")
    if spice_level:
        reasons.append(f"{spice_level} spice level")
    if max_budget:
        reasons.append(f"within your PKR {int(max_budget)} budget")

    reason_str = f" for {', '.join(reasons)}" if reasons else ""

    if len(top_dishes) == 1:
        return (
            f"Based on your preference{reason_str}, I recommend our {top_name} "
            f"(rated {top_rating:.1f} stars) — freshly prepared and a true guest favourite!"
        )

    second_name = top_dishes[1]["name"]
    return (
        f"Based on your preference{reason_str}, our top picks are {top_name} "
        f"(rated {top_rating:.1f} stars) and {second_name} — both freshly made and highly praised by guests!"
    )
