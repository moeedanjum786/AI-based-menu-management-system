import os
import json
import re
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")

def recommend_dishes(
    user_query: str,
    dietary: Optional[str] = None,
    spice_level: Optional[str] = None,
    cuisine: Optional[str] = None,
    max_budget: Optional[float] = None,
    available_dishes: List[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Hybrid Recommendation Engine:
    1. Grounds query in available database dishes.
    2. Filters based on dietary, spice, cuisine, and budget constraints.
    3. Ranks remaining candidates by rating, positive share, and popularity badges.
    4. Provides natural language explanation (via Gemini if key exists, else rule-based).
    """
    if not available_dishes:
        return {
            "reply": "Our menu is currently loading. Please check back in a moment!",
            "dishes": []
        }

    q_lower = (user_query or "").lower()
    
    # Extract intent from text if not passed directly
    if not dietary:
        if any(w in q_lower for w in ["vegetarian", "veg", "vegan", "veggie"]):
            dietary = "Vegetarian"
        elif any(w in q_lower for w in ["meat", "chicken", "beef", "mutton", "non-veg"]):
            dietary = "Non-Vegetarian"

    if not spice_level:
        if any(w in q_lower for w in ["mild", "not spicy", "sweet"]):
            spice_level = "Mild"
        elif any(w in q_lower for w in ["extra spicy", "very spicy", "hot"]):
            spice_level = "Hot"
        elif "spicy" in q_lower:
            spice_level = "Medium Spice"

    # Extract price limit from natural language e.g. "under 800", "below 1000", "max 500"
    if not max_budget:
        budget_match = re.search(r'(?:under|below|max|within|less than)\s*(?:pkr|rs)?\s*(\d+)', q_lower)
        if budget_match:
            try:
                max_budget = float(budget_match.group(1))
            except ValueError:
                pass

    # 1. Filter dishes
    candidates = []
    for d in available_dishes:
        # Check budget
        price = float(d.get("price", 0))
        if max_budget and max_budget > 0 and price > max_budget:
            continue

        # Check dietary
        tags = [t.lower() for t in d.get("dietaryTags", [])]
        cat = (d.get("category") or "").lower()
        name = d.get("name", "").lower()

        if dietary == "Vegetarian":
            is_veg = any("veg" in t for t in tags) or cat in ["desserts", "beverages"] or any(w in name for w in ["dal", "naan", "salad", "fries", "rolls"])
            if not is_veg:
                continue
        elif dietary == "Non-Vegetarian":
            is_meat = any(w in name for w in ["chicken", "beef", "mutton", "fish", "tikka", "kabab", "steak", "burger"])
            if not is_meat and cat not in ["desi bbq", "fast food", "continental", "chinese"]:
                continue

        # Check spice level
        dish_spice = d.get("spiceLevel")
        if spice_level and dish_spice:
            if spice_level == "Mild" and dish_spice not in ["Mild", None]:
                continue
            elif spice_level in ["Hot", "Extra Hot"] and dish_spice == "Mild":
                continue

        # Check cuisine
        if cuisine and cuisine.lower() != "all":
            if cuisine.lower() not in cat:
                continue

        # Check keyword matches if freeform prompt provided
        text_boost = 0
        if q_lower:
            for word in q_lower.split():
                if len(word) > 2:
                    if word in name or word in cat or word in (d.get("description") or "").lower():
                        text_boost += 2

        candidates.append((d, text_boost))

    # If too restrictive, relax budget or spice filter
    if not candidates and available_dishes:
        candidates = [(d, 0) for d in available_dishes]

    # 2. Score and Rank candidates
    # Score = rating * 10 + positiveShare * 0.1 + best_seller_boost + text_boost
    scored = []
    for d, boost in candidates:
        rating = float(d.get("avgRating", 4.0))
        pos_share = float(d.get("positiveShare", 85))
        badge_boost = 5 if d.get("isTopPick") or d.get("badgeLabel") == "BEST SELLER" else (3 if d.get("isChefChoice") else 0)
        score = (rating * 10) + (pos_share * 0.1) + badge_boost + boost
        scored.append((score, d))

    scored.sort(key=lambda x: x[0], reverse=True)
    top_dishes = [item[1] for item in scored[:3]]

    # 3. Generate Natural Language Explanation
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
    """Generates a pleasant response explaining the recommendations."""
    if not top_dishes:
        return "I couldn't find an exact match for those specific preferences, but I'd love to help you explore our popular house specials!"

    names = [d["name"] for d in top_dishes]
    
    # Try calling Gemini if API key available
    if GEMINI_API_KEY:
        try:
            import google.generativeai as genai
            genai.configure(api_key=GEMINI_API_KEY)
            model = genai.GenerativeModel('gemini-1.5-flash')
            
            dish_summaries = ", ".join([f"{d['name']} (PKR {d['price']}, rated {d['avgRating']}⭐, {d.get('spiceLevel') or 'Not Spicy'})" for d in top_dishes])
            prompt = (
                f"You are the friendly, royal culinary AI concierge at 'The Royal Mughal Court' restaurant on the SmartDine platform. "
                f"A guest asked: '{user_query or 'What do you recommend?'}'. "
                f"Preferences noted: dietary={dietary}, spice={spice_level}, budget={max_budget}. "
                f"You selected these exact dishes: {dish_summaries}. "
                f"Write a warm, concise 2-sentence recommendation welcoming them and explaining why these dishes fit their taste. Be inviting and appetizing."
            )
            response = model.generate_content(prompt)
            if response and response.text:
                return response.text.strip()
        except Exception as e:
            print(f"Gemini API call failed, falling back to rule-based explanation: {e}")

    # Rule-based natural language template
    top_name = top_dishes[0]["name"]
    top_rating = top_dishes[0]["avgRating"]
    top_price = top_dishes[0]["price"]

    reasons = []
    if dietary:
        reasons.append(f"{dietary.lower()} options")
    if spice_level:
        reasons.append(f"{spice_level.lower()} flavor profile")
    if max_budget:
        reasons.append(f"within PKR {int(max_budget)}")

    reason_str = f" matching your preference for {', '.join(reasons)}" if reasons else ""

    if len(top_dishes) == 1:
        return f"Based on what you're craving{reason_str}, I highly recommend our **{top_name}** (⭐ {top_rating}) for PKR {int(top_price)}! It's freshly prepared with authentic spices."
    else:
        second_name = top_dishes[1]["name"]
        return f"Based on your taste{reason_str}, I recommend our top-rated **{top_name}** (⭐ {top_rating}) and **{second_name}**! Both are guest favorites and freshly made to order."

