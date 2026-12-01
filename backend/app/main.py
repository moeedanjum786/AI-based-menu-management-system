import os
import sys
from pathlib import Path
from typing import List, Optional
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(PROJECT_ROOT))

from utils.budget_manager import (
    calculate_subtotal,
    calculate_grand_total,
    check_budget_status,
    generate_alternative_suggestions,
    apply_alternative,
    to_float,
)
from database.connection import execute_query_dict, execute_query

app = FastAPI(
    title="SmartDine Restaurant API",
    description="Dynamic REST API supporting React Customer Frontend, KDS, and Owner Dashboard.",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

STATIC_DIR = PROJECT_ROOT / "static"
if STATIC_DIR.is_dir():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# Default tables fallback
DEFAULT_TABLES = [
    {"table_id": 1, "table_number": "T1", "seating_capacity": 4, "is_active": True},
    {"table_id": 2, "table_number": "T2", "seating_capacity": 4, "is_active": True},
    {"table_id": 3, "table_number": "T3", "seating_capacity": 6, "is_active": True},
    {"table_id": 4, "table_number": "T4", "seating_capacity": 2, "is_active": True},
    {"table_id": 5, "table_number": "T5", "seating_capacity": 8, "is_active": True},
    {"table_id": 6, "table_number": "T6", "seating_capacity": 4, "is_active": True},
    {"table_id": 7, "table_number": "T7", "seating_capacity": 4, "is_active": True},
    {"table_id": 8, "table_number": "T8", "seating_capacity": 6, "is_active": True},
]

SEED_MENU_ITEMS = [
    {"id": 1, "name": "Chicken Tikka", "description": "Tender grilled chicken marinated in spices", "category": "Desi BBQ", "cuisineId": 1, "price": 450.0, "available": True, "imageUrl": "/menu_items/chicken-tikka.jpg", "avgRating": 4.5, "reviewCount": 45, "positiveShare": 90, "badgeLabel": "BEST SELLER"},
    {"id": 2, "name": "Seekh Kabab", "description": "Minced beef kababs grilled over charcoal", "category": "Desi BBQ", "cuisineId": 1, "price": 500.0, "available": True, "imageUrl": "/menu_items/seekh-kabab.jpg", "avgRating": 4.3, "reviewCount": 38, "positiveShare": 86, "badgeLabel": "BEST SELLER"},
    {"id": 3, "name": "Chicken Biryani", "description": "Aromatic basmati rice with spiced chicken", "category": "Desi BBQ", "cuisineId": 1, "price": 350.0, "available": True, "imageUrl": "/menu_items/chicken-biryani.jpg", "avgRating": 4.7, "reviewCount": 110, "positiveShare": 94, "badgeLabel": "FEATURED"},
    {"id": 4, "name": "Chicken Karahi", "description": "Spicy chicken cooked in authentic karahi style", "category": "Desi BBQ", "cuisineId": 1, "price": 650.0, "available": True, "imageUrl": "/menu_items/chicken-karahi.jpg", "avgRating": 4.6, "reviewCount": 92, "positiveShare": 91, "badgeLabel": "BEST SELLER"},
    {"id": 5, "name": "Mutton Karahi", "description": "Slow-cooked mutton in tomato and spice gravy", "category": "Desi BBQ", "cuisineId": 1, "price": 850.0, "available": True, "imageUrl": "/menu_items/mutton-karahi.jpg", "avgRating": 4.6, "reviewCount": 54, "positiveShare": 92},
    {"id": 6, "name": "Beef Burger", "description": "Juicy beef patty with lettuce, tomato, and cheese", "category": "Fast Food", "cuisineId": 2, "price": 400.0, "available": True, "imageUrl": "/menu_items/beef-burger.jpg", "avgRating": 4.2, "reviewCount": 76, "positiveShare": 84, "badgeLabel": "BEST SELLER"},
    {"id": 7, "name": "Zinger Burger", "description": "Crispy spicy chicken fillet burger", "category": "Fast Food", "cuisineId": 2, "price": 450.0, "available": True, "imageUrl": "/menu_items/zinger-burger.jpg", "avgRating": 4.4, "reviewCount": 89, "positiveShare": 89, "badgeLabel": "FEATURED"},
    {"id": 8, "name": "Pasta Alfredo", "description": "Creamy white sauce pasta with grilled chicken", "category": "Continental", "cuisineId": 3, "price": 550.0, "available": True, "imageUrl": "/menu_items/pasta-alfredo.jpg", "avgRating": 4.3, "reviewCount": 42, "positiveShare": 86},
    {"id": 9, "name": "Grilled Steak", "description": "Premium beef steak with mushroom sauce and vegetables", "category": "Continental", "cuisineId": 3, "price": 1200.0, "available": True, "imageUrl": "/menu_items/grilled-steak.jpg", "avgRating": 4.6, "reviewCount": 68, "positiveShare": 93, "badgeLabel": "FEATURED"},
    {"id": 10, "name": "Chicken Fried Rice", "description": "Wok-fried rice with chicken and vegetables", "category": "Chinese", "cuisineId": 4, "price": 400.0, "available": True, "imageUrl": "/menu_items/chicken-fried-rice.jpg", "avgRating": 4.1, "reviewCount": 35, "positiveShare": 83},
    {"id": 11, "name": "Mint Margarita", "description": "Refreshing blended mint drink", "category": "Beverages", "cuisineId": 5, "price": 180.0, "available": True, "imageUrl": "/menu_items/mint-margarita.jpg", "avgRating": 4.8, "reviewCount": 62, "positiveShare": 96},
    {"id": 12, "name": "Cold Coffee", "description": "Blended iced coffee with cream", "category": "Beverages", "cuisineId": 5, "price": 200.0, "available": True, "imageUrl": "/menu_items/cold-coffee.jpg", "avgRating": 4.4, "reviewCount": 48, "positiveShare": 88},
    {"id": 13, "name": "Brownie", "description": "Warm chocolate brownie with ice cream", "category": "Desserts", "cuisineId": 6, "price": 280.0, "available": True, "imageUrl": "/menu_items/brownie.jpg", "avgRating": 4.7, "reviewCount": 55, "positiveShare": 95},
    {"id": 14, "name": "Gulab Jamun", "description": "Soft milk dumplings in sugar syrup (2 pieces)", "category": "Desserts", "cuisineId": 6, "price": 180.0, "available": True, "imageUrl": "/menu_items/gulab-jamun.jpg", "avgRating": 4.5, "reviewCount": 40, "positiveShare": 90},
]

# In-memory orders store
ORDERS_STORE = {}

def get_dish_characteristics(name: str, cuisine_name: str, desc: str = ""):
    """
    Returns dish-specific culinary characteristics (spiceLevel, dietaryTags, prepTime, serves)
    based on the dish's true identity, category, and preparation method.
    Prevents absurdities like spicy coffee or gluten-friendly plain water.
    """
    c_lower = (cuisine_name or "").lower()
    n_lower = (name or "").lower()
    d_lower = (desc or "").lower()

    # 1. Beverages
    if "beverage" in c_lower or any(w in n_lower for w in ["juice", "coffee", "margarita", "soda", "drink", "water"]):
        prep_time = "3–5 mins"
        serves = "1 Chilled Glass" if "water" not in n_lower else "1 Bottle"
        dietary_tags = ["Vegetarian", "Chilled Beverage"]
        if "coffee" in n_lower:
            dietary_tags = ["Contains Dairy", "Vegetarian", "Caffeine"]
        elif "water" in n_lower:
            dietary_tags = ["100% Pure Mineral", "Sugar Free"]
        elif "juice" in n_lower:
            dietary_tags = ["Fresh Fruit", "Vegetarian"]
        return {
            "spiceLevel": None,
            "dietaryTags": dietary_tags,
            "prepTime": prep_time,
            "serves": serves,
        }

    # 2. Desserts
    if "dessert" in c_lower or any(w in n_lower for w in ["brownie", "gulab jamun", "kheer", "ice cream"]):
        prep_time = "5–10 mins"
        serves = "1 Portion (Sweet)"
        dietary_tags = ["Vegetarian", "Contains Dairy"]
        if "brownie" in n_lower:
            dietary_tags = ["Contains Gluten", "Contains Dairy", "Chocolate Indulgence"]
        elif "kheer" in n_lower:
            dietary_tags = ["Gluten-Free Recipe", "Contains Dairy", "Traditional Desi"]
        elif "gulab jamun" in n_lower:
            dietary_tags = ["Contains Dairy", "Vegetarian", "House Special"]
        return {
            "spiceLevel": None,
            "dietaryTags": dietary_tags,
            "prepTime": prep_time,
            "serves": serves,
        }

    # 3. Breads & Accompaniments
    if "naan" in n_lower or "roti" in n_lower or "bread" in n_lower:
        return {
            "spiceLevel": "Mild",
            "dietaryTags": ["Fresh Tandoor Baked", "Contains Gluten", "100% Halal Certified"],
            "prepTime": "5–8 mins",
            "serves": "1 Piece",
        }

    # 4. Vegetarian mains/sides
    if "dal" in n_lower or "salad" in n_lower or "makhani" in n_lower or "spring roll" in n_lower:
        spice = "Mild" if "salad" in n_lower or "roll" in n_lower else "Medium Spice"
        dietary = ["Vegetarian", "100% Halal Certified"]
        if "salad" in n_lower:
            dietary.append("Crisp & Fresh")
        elif "dal" in n_lower:
            dietary.append("Protein Rich")
        return {
            "spiceLevel": spice,
            "dietaryTags": dietary,
            "prepTime": "10–15 mins",
            "serves": "Serves 1–2",
        }

    # 5. Fast Food
    if "fast food" in c_lower or any(w in n_lower for w in ["burger", "sandwich", "fries", "nuggets"]):
        spice = "Mild"
        if "zinger" in n_lower:
            spice = "Medium Spice"
        dietary = ["100% Halal Certified"]
        if "fries" in n_lower:
            dietary = ["Vegetarian", "Crispy Fried"]
        else:
            dietary.append("Contains Gluten")
        prep_time = "10–15 mins"
        serves = "Serves 1"
        return {
            "spiceLevel": spice,
            "dietaryTags": dietary,
            "prepTime": prep_time,
            "serves": serves,
        }

    # 6. Chinese / Asian
    if "chinese" in c_lower or any(w in n_lower for w in ["chowmein", "fried rice", "manchurian", "sweet and sour"]):
        spice = "Medium Spice" if any(w in n_lower for w in ["manchurian", "chowmein"]) else "Mild"
        prep_time = "15–20 mins"
        serves = "Serves 1–2"
        return {
            "spiceLevel": spice,
            "dietaryTags": ["Wok Tossed", "100% Halal Certified"],
            "prepTime": prep_time,
            "serves": serves,
        }

    # 7. Continental Steaks & Pastas
    if "continental" in c_lower or any(w in n_lower for w in ["steak", "pasta", "alfredo", "fish and chips"]):
        spice = "Mild"
        if "pepper" in d_lower or "steak" in n_lower:
            spice = "Mild"
        dietary = ["100% Halal Certified"]
        if "pasta" in n_lower:
            dietary.append("Rich Cream Sauce")
        elif "fish" in n_lower:
            dietary.append("Fresh Catch")
        elif "steak" in n_lower:
            dietary.append("High Protein")
        return {
            "spiceLevel": spice,
            "dietaryTags": dietary,
            "prepTime": "20–25 mins",
            "serves": "Serves 1",
        }

    # 8. Desi BBQ & Curries (Default for Karahi, Biryani, Tikka, Kababs)
    spice = "Medium Spice"
    if "karahi" in n_lower:
        spice = "Hot"
    elif "biryani" in n_lower or "tikka" in n_lower:
        spice = "Medium Spice"
    elif "reshmi" in n_lower:
        spice = "Mild"

    serves = "Serves 2–3" if "karahi" in n_lower else "Serves 1–2"
    dietary = ["100% Halal Certified", "Charcoal Grilled" if "bbq" in c_lower or "tikka" in n_lower or "kabab" in n_lower else "Clay Pot Simmered"]

    return {
        "spiceLevel": spice,
        "dietaryTags": dietary,
        "prepTime": "20–30 mins" if "karahi" in n_lower else "15–25 mins",
        "serves": serves,
    }

def get_image_url_for_item(name: str) -> str:
    import re
    slug = re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')
    # Check if file exists in static/menu_items
    for ext in ['jpg', 'jpeg', 'png', 'webp']:
        p = STATIC_DIR / "menu_items" / f"{slug}.{ext}"
        if p.is_file():
            return f"/menu_items/{slug}.{ext}"
    return f"/menu_items/{slug}.jpg"

# ----------------------------------------------------------------
# 1. GET /api/tables and /api/tables/{table_id}
# ----------------------------------------------------------------
@app.get("/api/tables")
def get_tables():
    db_tables = execute_query_dict("SELECT * FROM tables WHERE is_active = TRUE ORDER BY table_number")
    if db_tables:
        return db_tables
    return DEFAULT_TABLES

@app.get("/api/tables/{table_id}")
def get_table_by_id(table_id: int):
    db_table = execute_query_dict("SELECT * FROM tables WHERE table_id = %s", (table_id,))
    if db_table:
        t = db_table[0]
        return {
            "id": t["table_id"],
            "tableNumber": t["table_number"],
            "seatingCapacity": t.get("seating_capacity", 4),
            "isActive": bool(t.get("is_active", True)),
            "assignedServer": "Hamza R.",
            "areaName": f"Mughal Alcove #{t['table_number']}"
        }
    raise HTTPException(status_code=404, detail="Table not found")

# ----------------------------------------------------------------
# 1b. GET /api/restaurant
# ----------------------------------------------------------------
@app.get("/api/restaurant")
def get_restaurant_info():
    info = execute_query_dict("SELECT * FROM restaurant_info ORDER BY restaurant_id ASC LIMIT 1")
    if info:
        r = info[0]
        return {
            "id": r["restaurant_id"],
            "name": r["restaurant_name"],
            "tagline": r.get("tagline") or "Authentic Flavors & Royal Heritage",
            "platformName": r.get("platform_name") or "SmartDine",
            "logoUrl": r.get("logo_url") or "/branding/logo.png",
            "taxRate": to_float(r.get("tax_rate", 0.18)),
            "serviceChargeRate": to_float(r.get("service_charge_rate", 0.05))
        }
    return {
        "id": 1,
        "name": "The Royal Mughal Court",
        "tagline": "Authentic Flavors & Royal Heritage",
        "platformName": "SmartDine",
        "logoUrl": "/branding/logo.png",
        "taxRate": 0.18,
        "serviceChargeRate": 0.05
    }

# ----------------------------------------------------------------
# 2. GET /api/cuisines
# ----------------------------------------------------------------
@app.get("/api/cuisines")
def get_cuisines():
    db_cuisines = execute_query_dict("SELECT * FROM cuisines ORDER BY cuisine_name ASC")
    if db_cuisines:
        return db_cuisines
    return [
        {"cuisine_id": 5, "cuisine_name": "Beverages", "description": "Drinks and refreshments"},
        {"cuisine_id": 4, "cuisine_name": "Chinese", "description": "Chinese and Asian fusion"},
        {"cuisine_id": 3, "cuisine_name": "Continental", "description": "Western - steaks, pasta, grills"},
        {"cuisine_id": 1, "cuisine_name": "Desi BBQ", "description": "Pakistani BBQ - Tikka, Kababs, Karahi"},
        {"cuisine_id": 6, "cuisine_name": "Desserts", "description": "Sweet treats"},
        {"cuisine_id": 2, "cuisine_name": "Fast Food", "description": "Burgers, fries, sandwiches"},
    ]

# ----------------------------------------------------------------
# 3. GET /api/menu
# ----------------------------------------------------------------
@app.get("/api/menu")
def get_menu(
    table_id: int = Query(1, description="Table ID"),
    cuisine_id: Optional[int] = Query(None, description="Optional Cuisine ID filter")
):
    # Ensure raw primitive values if called directly as a Python function or FastAPI query
    from fastapi.params import Query as QueryParam
    tid = 1
    if not isinstance(table_id, QueryParam):
        try:
            tid = int(table_id)
        except (ValueError, TypeError):
            tid = 1

    cid = None
    if cuisine_id is not None and not isinstance(cuisine_id, QueryParam):
        try:
            cid = int(cuisine_id)
        except (ValueError, TypeError):
            cid = None

    # Fetch restaurant info
    rest_info = get_restaurant_info()

    # Fetch table info
    table_row = execute_query_dict("SELECT * FROM tables WHERE table_id = %s", (tid,))
    if table_row:
        table_obj = table_row[0]
    else:
        table_obj = next((t for t in DEFAULT_TABLES if t["table_id"] == tid), {
            "table_id": tid,
            "table_number": f"T{tid}",
            "seating_capacity": 4,
            "is_active": True
        })

    # Fetch cuisines
    cuisines = get_cuisines()
    categories = ["All"] + [c["cuisine_name"] for c in cuisines]

    # Query menu items
    conditions = ["mi.is_available = TRUE"]
    params = []
    if cid is not None:
        conditions.append("mi.cuisine_id = %s")
        params.append(cid)

    where_clause = " AND ".join(conditions)
    query = f"""
        SELECT mi.*, c.cuisine_name, c.cuisine_id
        FROM menu_items mi
        JOIN cuisines c ON mi.cuisine_id = c.cuisine_id
        WHERE {where_clause}
        ORDER BY mi.owner_rank ASC NULLS LAST, mi.current_rating DESC, mi.item_name ASC
    """
    db_items = execute_query_dict(query, tuple(params) if params else None)

    # Fetch rating distributions and reviews from DB for dynamic breakdown
    ratings_stats = execute_query_dict("""
        SELECT item_id, rating, COUNT(*) as cnt
        FROM reviews
        GROUP BY item_id, rating
    """)
    stats_by_item = {}
    if ratings_stats:
        for st in ratings_stats:
            iid = st["item_id"]
            if iid not in stats_by_item:
                stats_by_item[iid] = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0, "total": 0}
            r_val = int(st["rating"])
            cnt = int(st["cnt"])
            stats_by_item[iid][r_val] = cnt
            stats_by_item[iid]["total"] += cnt

    # Fetch recent reviews for featured reviews display
    recent_reviews_db = execute_query_dict("""
        SELECT r.*, mi.item_name, t.table_number
        FROM reviews r
        JOIN menu_items mi ON r.item_id = mi.item_id
        LEFT JOIN orders o ON r.order_id = o.order_id
        LEFT JOIN tables t ON o.table_id = t.table_id
        ORDER BY r.created_at DESC
        LIMIT 100
    """)
    reviews_by_item = {}
    if recent_reviews_db:
        for rev in recent_reviews_db:
            iid = rev["item_id"]
            if iid not in reviews_by_item:
                reviews_by_item[iid] = []
            reviews_by_item[iid].append({
                "id": str(rev["review_id"]),
                "author": f"Diner #{rev['review_id']}",
                "roleDescription": f"Verified Table {rev.get('table_number') or 'Dine-in'}",
                "rating": rev["rating"],
                "text": rev["review_text"] or "Great food and prompt service!",
                "avatarInitials": f"D{rev['review_id'] % 99}"
            })

    items = []
    if db_items:
        for r in db_items:
            iid = r["item_id"]
            img = get_image_url_for_item(r["item_name"])
            pos = int(to_float(r.get("positive_reviews", 0)))
            neg = int(to_float(r.get("negative_reviews", 0)))
            total_rev = int(to_float(r.get("review_count", 0))) or (pos + neg)

            # Calculate dynamic rating breakdown
            if iid in stats_by_item and stats_by_item[iid]["total"] > 0:
                tot = stats_by_item[iid]["total"]
                breakdown = {
                    "stars5": round((stats_by_item[iid][5] / tot) * 100),
                    "stars4": round((stats_by_item[iid][4] / tot) * 100),
                    "stars3": round((stats_by_item[iid][3] / tot) * 100),
                    "stars2": round((stats_by_item[iid][2] / tot) * 100),
                    "stars1": round((stats_by_item[iid][1] / tot) * 100),
                }
                pos_share = round(((stats_by_item[iid][4] + stats_by_item[iid][5]) / tot) * 100)
            elif total_rev > 0:
                # Fallback proportional model when reviews exist in summary count
                cr = float(to_float(r.get("current_rating") or r.get("base_rating") or 4.5))
                s5 = max(5, min(90, round((cr / 5.0) ** 2 * 85)))
                s4 = max(5, min(90 - s5, round((1.0 - (cr / 5.0) ** 2) * 50)))
                rem = max(0, 100 - (s5 + s4))
                s3 = round(rem * 0.6)
                s2 = round(rem * 0.3)
                s1 = rem - (s3 + s2)
                breakdown = {
                    "stars5": s5,
                    "stars4": s4,
                    "stars3": s3,
                    "stars2": s2,
                    "stars1": s1,
                }
                pos_share = round((pos / total_rev * 100))
            else:
                # No reviews given yet: empty breakdown
                breakdown = None
                pos_share = 0

            # Featured reviews for this dish
            item_featured_reviews = reviews_by_item.get(iid, [])

            badge = r.get("badge_label")
            if not badge:
                if r.get("is_best_seller"):
                    badge = "BEST SELLER"
                elif r.get("is_featured"):
                    badge = "CHEF SIGNATURE"

            items.append({
                "id": r["item_id"],
                "name": r["item_name"],
                "description": r.get("description") or "",
                "category": r.get("cuisine_name") or "Desi",
                "cuisineId": r.get("cuisine_id"),
                "price": to_float(r["price"]),
                "available": bool(r.get("is_available", True)),
                "imageUrl": img,
                "avgRating": to_float(r.get("current_rating") or r.get("base_rating") or 4.5),
                "reviewCount": total_rev,
                "positiveShare": pos_share,
                "positiveReviews": pos,
                "negativeReviews": neg,
                "isTopPick": bool(r.get("is_best_seller")),
                "isChefChoice": bool(r.get("is_featured")),
                "badgeLabel": badge,
                "prepTime": r.get("prep_time") or "15-20 mins",
                "serves": r.get("serves") or "Serves 1-2",
                "spiceLevel": r.get("spice_level"),
                "dietaryTags": r.get("dietary_tags") or ["100% Halal Certified"],
                "heritageRecipeNote": r.get("heritage_recipe_note") or r.get("description") or "",
                "ratingBreakdown": breakdown,
                "featuredReviews": item_featured_reviews
            })
    else:
        items = SEED_MENU_ITEMS

    return {
        "restaurant": rest_info,
        "table": {
            "id": table_obj["table_id"],
            "tableNumber": table_obj["table_number"],
            "seatingCapacity": table_obj.get("seating_capacity", 4),
            "isActive": table_obj.get("is_active", True),
            "assignedServer": "Hamza R.",
            "areaName": f"Mughal Alcove #{table_obj['table_number']}"
        },
        "items": items,
        "categories": categories
    }

# ----------------------------------------------------------------
# 4. POST /api/budget/validate
# ----------------------------------------------------------------
class BudgetValidationRequest(BaseModel):
    cart: dict  # {itemId: {name, price, quantity}}
    budget: float

@app.post("/api/budget/validate")
def validate_budget(req: BudgetValidationRequest):
    budget = to_float(req.budget)
    cart = req.cart

    subtotal = calculate_subtotal(cart)
    totals = calculate_grand_total(subtotal)
    status = check_budget_status(cart, budget)
    alternatives = []
    if status["is_over_budget"] and budget > 0:
        alternatives = generate_alternative_suggestions(cart, budget)

    return {
        "status": status,
        "totals": totals,
        "alternatives": alternatives
    }

# ----------------------------------------------------------------
# 5. POST /api/budget/swap
# ----------------------------------------------------------------
class SwapRequest(BaseModel):
    cart: dict
    replaceItemId: int
    alternativeId: int
    alternativeName: str
    alternativePrice: float

@app.post("/api/budget/swap")
def swap_cart_item(req: SwapRequest):
    new_cart = apply_alternative(
        req.cart,
        req.replaceItemId,
        req.alternativeId,
        req.alternativeName,
        req.alternativePrice
    )
    return {"cart": new_cart}

# ----------------------------------------------------------------
# 6. POST /api/orders
# ----------------------------------------------------------------
class CreateOrderInput(BaseModel):
    tableId: int
    tableNumber: str
    cart: dict
    budget: float = 0.0
    budgetExceeded: bool = False
    customerAcceptedOverbudget: bool = False
    specialInstructions: Optional[str] = ""

@app.post("/api/orders")
def place_new_order(payload: CreateOrderInput):
    subtotal = calculate_subtotal(payload.cart)
    totals = calculate_grand_total(subtotal)
    
    order_id = len(ORDERS_STORE) + 1042
    
    # Try inserting order into DB
    db_res = execute_query(
        """
        INSERT INTO orders
        (table_id, order_status, customer_budget, budget_exceeded,
         customer_accepted_overbudget, total_amount, tax_amount,
         service_charge, grand_total)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING order_id
        """,
        (
            payload.tableId, 'pending',
            payload.budget if payload.budget > 0 else None,
            payload.budgetExceeded, payload.customerAcceptedOverbudget,
            totals['subtotal'], totals['tax'],
            totals['service_charge'], totals['grand_total']
        ),
        fetch=True
    )
    if db_res and len(db_res) > 0:
        order_id = db_res[0][0]
        # Insert line items into order_items table
        for iid, data in payload.cart.items():
            try:
                execute_query(
                    """
                    INSERT INTO order_items
                    (order_id, item_id, quantity, item_price, subtotal)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (
                        order_id,
                        int(iid),
                        int(data["quantity"]),
                        to_float(data["price"]),
                        to_float(data["price"]) * int(data["quantity"])
                    )
                )
            except Exception as e:
                print(f"Error saving order_item {iid}: {e}")

    # Determine if order is beverages-only vs normal dishes for SLA & prep time
    categories_found = []
    for iid in payload.cart.keys():
        row = execute_query_dict("SELECT category FROM menu_items WHERE item_id = %s", (int(iid),))
        if row and row[0].get("category"):
            categories_found.append(str(row[0]["category"]).strip().lower())

    has_beverages_only = len(categories_found) > 0 and all("beverage" in c or "drink" in c for c in categories_found)
    est_prep_range = "10–15 mins" if has_beverages_only else "20–35 mins"
    sla_limit_minutes = 15 if has_beverages_only else 30

    from datetime import datetime, timezone
    now_iso = datetime.now(timezone.utc).isoformat()

    order_record = {
        "id": order_id,
        "orderNumber": f"#{order_id}",
        "tableId": payload.tableId,
        "tableNumber": payload.tableNumber,
        "status": "pending_confirmation",
        "statusText": "AWAITING KITCHEN CONFIRMATION",
        "estimatedMinutesRange": est_prep_range,
        "slaLimitMinutes": sla_limit_minutes,
        "hasBeveragesOnly": has_beverages_only,
        "placedAgoText": "Placed just now",
        "serverName": "Hamza R.",
        "chefName": "Chef Tariq",
        "chefNote": "Order sent to kitchen. Waiting for chef confirmation.",
        "items": [
            {
                "orderItemId": idx + 1,
                "itemId": int(iid),
                "name": data["name"],
                "priceSnapshot": to_float(data["price"]),
                "quantity": int(data["quantity"]),
                "subtotal": to_float(data["price"]) * int(data["quantity"]),
                "portionNotes": "Standard Portion"
            }
            for idx, (iid, data) in enumerate(payload.cart.items())
        ],
        "customerBudget": payload.budget if payload.budget > 0 else None,
        "budgetExceeded": payload.budgetExceeded,
        "customerAcceptedOverbudget": payload.customerAcceptedOverbudget,
        "subtotal": totals["subtotal"],
        "taxAmount": totals["tax"],
        "serviceCharge": totals["service_charge"],
        "grandTotal": totals["grand_total"],
        "specialInstructions": payload.specialInstructions,
        "createdAt": "Just now",
        "createdAtIso": now_iso,
        "confirmedAtIso": None,
    }

    ORDERS_STORE[order_id] = order_record
    return order_record

# ----------------------------------------------------------------
# 7. GET /api/orders/{id}
# ----------------------------------------------------------------
@app.get("/api/orders/{order_id}")
def get_order_details(order_id: int):
    order = ORDERS_STORE.get(order_id)
    if order:
        return _compute_order_timing(order)

    # Try querying from DB
    db_order = execute_query_dict("SELECT * FROM orders WHERE order_id = %s", (order_id,))
    if db_order:
        o = db_order[0]
        db_items = execute_query_dict(
            """
            SELECT oi.*, mi.item_name, mi.prep_time
            FROM order_items oi
            LEFT JOIN menu_items mi ON oi.item_id = mi.item_id
            WHERE oi.order_id = %s
            ORDER BY oi.order_item_id
            """,
            (order_id,)
        )
        items = []
        max_prep_minutes = 15
        if db_items:
            for idx, r in enumerate(db_items):
                # Calculate realistic prep time from items
                pt = r.get("prep_time") or "15 mins"
                try:
                    import re
                    nums = [int(n) for n in re.findall(r'\d+', pt)]
                    if nums:
                        max_prep_minutes = max(max_prep_minutes, max(nums))
                except Exception:
                    pass

                items.append({
                    "orderItemId": r.get("order_item_id", idx + 1),
                    "itemId": r.get("item_id"),
                    "name": r.get("item_name") or f"Item #{r.get('item_id')}",
                    "priceSnapshot": to_float(r.get("item_price")),
                    "quantity": int(r.get("quantity", 1)),
                    "subtotal": to_float(r.get("subtotal")),
                    "portionNotes": "Standard Portion"
                })

        table_id = o.get("table_id") or 1
        est_range = f"{max(5, max_prep_minutes - 5)}–{max_prep_minutes} mins"
        return {
            "id": order_id,
            "orderNumber": f"#{order_id}",
            "tableId": table_id,
            "tableNumber": f"T{table_id}",
            "status": o.get("order_status") or "in_preparation",
            "statusText": "IN KITCHEN PREPARATION",
            "estimatedMinutesRange": est_range,
            "placedAgoText": "Placed just now",
            "serverName": "Hamza R.",
            "chefName": "Chef Tariq",
            "chefNote": "Chef Tariq is simmering your dishes.",
            "items": items,
            "customerBudget": to_float(o.get("customer_budget")) if o.get("customer_budget") else None,
            "budgetExceeded": bool(o.get("budget_exceeded")),
            "customerAcceptedOverbudget": bool(o.get("customer_accepted_overbudget")),
            "subtotal": to_float(o.get("total_amount")),
            "taxAmount": to_float(o.get("tax_amount")),
            "serviceCharge": to_float(o.get("service_charge")),
            "grandTotal": to_float(o.get("grand_total")),
            "createdAt": str(o.get("created_at") or "Just now")
        }

    raise HTTPException(status_code=404, detail="Order not found")

# ----------------------------------------------------------------
# 8. POST /api/orders/{id}/reviews
# ----------------------------------------------------------------
@app.post("/api/orders/{order_id}/reviews")
def submit_reviews(order_id: int, payload: dict):
    """
    Submits ratings and reviews for dishes from an order.
    Dynamically persists to `reviews` table, updates `menu_items` rating statistics,
    and updates `orders.feedback_submitted = TRUE`.
    """
    dish_reviews = payload.get("dishReviews", [])
    service_rating = payload.get("serviceRating", 5)
    tip_amount = payload.get("tipAmount", 0)

    for item_rev in dish_reviews:
        item_id = item_rev.get("itemId")
        rating = item_rev.get("rating", 5)
        comment = item_rev.get("comment", "")
        impressions = item_rev.get("selectedImpressions", [])
        
        full_comment = comment
        if impressions:
            tag_text = ", ".join(impressions)
            full_comment = f"[{tag_text}] {comment}".strip()

        sentiment = "positive" if rating >= 4 else ("negative" if rating <= 2 else "neutral")
        sentiment_score = 0.9 if rating >= 4 else (0.2 if rating <= 2 else 0.5)

        # 1. Insert review into reviews table (safely handle orders foreign key)
        valid_order_id = order_id
        order_check = execute_query_dict("SELECT order_id FROM orders WHERE order_id = %s", (order_id,))
        if not order_check:
            valid_order_id = None

        execute_query("""
            INSERT INTO reviews (order_id, item_id, rating, review_text, sentiment, sentiment_score, is_processed)
            VALUES (%s, %s, %s, %s, %s, %s, TRUE)
        """, (valid_order_id, item_id, rating, full_comment, sentiment, sentiment_score))

        # 2. Recalculate dynamic statistics for menu item
        stats = execute_query_dict("""
            SELECT 
                COUNT(*) as rev_count,
                AVG(rating) as avg_rating,
                COUNT(*) FILTER (WHERE rating >= 4) as pos_count,
                COUNT(*) FILTER (WHERE rating <= 2) as neg_count
            FROM reviews
            WHERE item_id = %s
        """, (item_id,))

        if stats and stats[0]["rev_count"] > 0:
            rev_cnt = int(stats[0]["rev_count"])
            avg_rat = round(float(stats[0]["avg_rating"]), 2)
            pos_cnt = int(stats[0]["pos_count"])
            neg_cnt = int(stats[0]["neg_count"])

            execute_query("""
                UPDATE menu_items
                SET current_rating = %s,
                    review_count = %s,
                    positive_reviews = %s,
                    negative_reviews = %s,
                    updated_at = CURRENT_TIMESTAMP
                WHERE item_id = %s
            """, (avg_rat, rev_cnt, pos_cnt, neg_cnt, item_id))

    # 3. Mark feedback submitted on order
    execute_query("""
        UPDATE orders
        SET feedback_submitted = TRUE
        WHERE order_id = %s
    """, (order_id,))

    return {
        "success": True,
        "pointsAwarded": 150,
        "message": "Feedback recorded and ratings updated dynamically in database!"
    }

# ----------------------------------------------------------------
# 9. GET /api/dishes/ranking
# ----------------------------------------------------------------
@app.get("/api/dishes/ranking")
def get_rankings(time_range: str = Query("week", description="week, month, or all")):
    query = """
        SELECT mi.*, c.cuisine_name
        FROM menu_items mi
        JOIN cuisines c ON mi.cuisine_id = c.cuisine_id
        WHERE mi.is_available = TRUE
        ORDER BY mi.current_rating DESC, mi.review_count DESC, mi.item_name ASC
        LIMIT 10
    """
    db_items = execute_query_dict(query)
    if db_items:
        res = []
        for r in db_items:
            img = get_image_url_for_item(r["item_name"])
            pos = int(to_float(r.get("positive_reviews", 0)))
            neg = int(to_float(r.get("negative_reviews", 0)))
            total_rev = int(to_float(r.get("review_count", 0))) or (pos + neg)
            pos_share = int((pos / total_rev * 100)) if total_rev > 0 else 92

            badge = r.get("badge_label")
            if not badge:
                if r.get("is_best_seller"):
                    badge = "BEST SELLER"
                elif r.get("is_featured"):
                    badge = "CHEF SIGNATURE"

            res.append({
                "id": r["item_id"],
                "name": r["item_name"],
                "description": r.get("description") or "",
                "category": r.get("cuisine_name") or "Desi",
                "price": to_float(r["price"]),
                "available": True,
                "imageUrl": img,
                "avgRating": to_float(r.get("current_rating") or r.get("base_rating") or 4.5),
                "reviewCount": total_rev,
                "positiveShare": pos_share,
                "badgeLabel": badge,
                "isTopPick": bool(r.get("is_best_seller")),
                "isChefChoice": bool(r.get("is_featured")),
                "prepTime": r.get("prep_time") or "15-20 mins",
                "serves": r.get("serves") or "Serves 1-2",
                "spiceLevel": r.get("spice_level"),
                "dietaryTags": r.get("dietary_tags") or ["100% Halal Certified"]
            })
        return res
    return []

# ----------------------------------------------------------------
# 10. POST /api/ai/recommend (AI Dining Concierge)
# ----------------------------------------------------------------
class AIRecommendationRequest(BaseModel):
    query: Optional[str] = ""
    dietary: Optional[str] = None
    spiceLevel: Optional[str] = None
    cuisine: Optional[str] = None
    maxBudget: Optional[float] = None
    tableId: Optional[int] = 1

@app.post("/api/ai/recommend")
def get_ai_recommendations(req: AIRecommendationRequest):
    from backend.app.services.ai_concierge import recommend_dishes
    menu_data = get_menu(table_id=req.tableId or 1)
    available_dishes = menu_data.get("items", [])
    
    result = recommend_dishes(
        user_query=req.query or "",
        dietary=req.dietary,
        spice_level=req.spiceLevel,
        cuisine=req.cuisine,
        max_budget=req.maxBudget,
        available_dishes=available_dishes
    )
    return result

# ----------------------------------------------------------------
# 11. PAYPAL & PAYMENT INTEGRATION
# ----------------------------------------------------------------
class CreatePayPalOrderInput(BaseModel):
    orderId: int

class CapturePayPalOrderInput(BaseModel):
    orderId: int
    paypalOrderId: str

class SettlePaymentInput(BaseModel):
    orderId: int
    paymentMethod: str # 'cash' | 'card' | 'paypal'
    amount: float
    transactionReference: Optional[str] = None
    payerEmail: Optional[str] = None

@app.post("/api/payments/paypal/create-order")
def api_create_paypal_order(payload: CreatePayPalOrderInput):
    from backend.app.services.paypal_service import create_paypal_order
    # Fetch order total from DB or store
    db_order = execute_query_dict("SELECT grand_total FROM orders WHERE order_id = %s", (payload.orderId,))
    amount = 500.0
    if db_order and db_order[0].get("grand_total"):
        amount = to_float(db_order[0]["grand_total"])
    elif payload.orderId in ORDERS_STORE:
        amount = ORDERS_STORE[payload.orderId].get("grandTotal", 500.0)

    res = create_paypal_order(payload.orderId, amount)
    return res

@app.post("/api/payments/paypal/capture-order")
def api_capture_paypal_order(payload: CapturePayPalOrderInput):
    from backend.app.services.paypal_service import capture_paypal_order
    capture_res = capture_paypal_order(payload.paypalOrderId)
    
    if capture_res.get("success"):
        # Fetch order amount
        db_order = execute_query_dict("SELECT grand_total FROM orders WHERE order_id = %s", (payload.orderId,))
        amount = to_float(db_order[0]["grand_total"]) if db_order else 0.0

        # Update orders table
        execute_query("""
            UPDATE orders 
            SET payment_status = 'paid',
                payment_method = 'paypal'
            WHERE order_id = %s
        """, (payload.orderId,))

        # Record in payments table
        execute_query("""
            INSERT INTO payments (order_id, payment_method, amount, currency, payment_status, transaction_reference, payer_email)
            VALUES (%s, 'paypal', %s, 'USD', 'completed', %s, %s)
        """, (payload.orderId, amount, capture_res.get("captureId"), capture_res.get("payerEmail")))

        if payload.orderId in ORDERS_STORE:
            ORDERS_STORE[payload.orderId]["paymentStatus"] = "paid"
            ORDERS_STORE[payload.orderId]["paymentMethod"] = "paypal"

    return capture_res

@app.post("/api/payments/settle")
def api_settle_payment(payload: SettlePaymentInput):
    """Handles Cash and Card payment method selection."""
    method = payload.paymentMethod.lower()
    status = "completed" if method == "cash" else "pending"
    
    # Update orders table
    execute_query("""
        UPDATE orders 
        SET payment_status = %s,
            payment_method = %s
        WHERE order_id = %s
    """, (status, method, payload.orderId))

    # Insert into payments table
    execute_query("""
        INSERT INTO payments (order_id, payment_method, amount, currency, payment_status, transaction_reference, payer_email)
        VALUES (%s, %s, %s, 'PKR', %s, %s, %s)
    """, (payload.orderId, method, payload.amount, status, payload.transactionReference, payload.payerEmail))

    if payload.orderId in ORDERS_STORE:
        ORDERS_STORE[payload.orderId]["paymentStatus"] = status
        ORDERS_STORE[payload.orderId]["paymentMethod"] = method

    return {
        "success": True,
        "orderId": payload.orderId,
        "paymentMethod": method,
        "paymentStatus": status,
        "message": f"Payment method recorded as {method.capitalize()}."
    }


# ----------------------------------------------------------------
# 12. MODULE 4: STAFF AUTH, KITCHEN MANAGEMENT & CANCELLATION
# ----------------------------------------------------------------
class AdminLoginInput(BaseModel):
    username: str
    password: str


class UpdateOrderStatusInput(BaseModel):
    status: str  # 'in_preparation' | 'ready' | 'served'


@app.post("/api/admin/login")
def admin_login(payload: AdminLoginInput):
    expected_user = os.getenv("ADMIN_USERNAME", "admin")
    expected_pass = os.getenv("ADMIN_PASSWORD", "smartdine123")
    if payload.username.strip() == expected_user and payload.password == expected_pass:
        return {
            "success": True,
            "token": "smartdine-staff-session",
            "role": "manager",
            "username": expected_user,
        }
    raise HTTPException(status_code=401, detail="Invalid staff credentials")


def _compute_order_timing(order: dict) -> dict:
    from datetime import datetime, timezone
    now = datetime.now(timezone.utc)
    created_iso = order.get("createdAtIso")
    elapsed_seconds = 0
    if created_iso:
        try:
            created_dt = datetime.fromisoformat(created_iso)
            elapsed_seconds = max(0, int((now - created_dt).total_seconds()))
        except Exception:
            elapsed_seconds = 0

    elapsed_minutes = elapsed_seconds // 60
    sla_limit = order.get("slaLimitMinutes", 30)
    status = order.get("status", "pending_confirmation")
    is_delayed = status not in ("served", "cancelled") and elapsed_minutes >= sla_limit
    can_customer_cancel = status == "pending_confirmation" and elapsed_seconds <= 120
    remaining_cancel_seconds = max(0, 120 - elapsed_seconds) if can_customer_cancel else 0

    return {
        **order,
        "elapsedMinutes": elapsed_minutes,
        "elapsedSeconds": elapsed_seconds,
        "slaLimitMinutes": sla_limit,
        "isDelayed": is_delayed,
        "canCustomerCancel": can_customer_cancel,
        "remainingCancelSeconds": remaining_cancel_seconds,
    }


@app.post("/api/orders/{order_id}/cancel")
def cancel_order(order_id: int):
    order = ORDERS_STORE.get(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    timed = _compute_order_timing(order)
    if order["status"] != "pending_confirmation":
        raise HTTPException(status_code=400, detail="Order already confirmed by kitchen and cannot be cancelled")
    if not timed["canCustomerCancel"]:
        raise HTTPException(status_code=400, detail="2-minute cancellation window has expired")

    order["status"] = "cancelled"
    order["statusText"] = "CANCELLED BY CUSTOMER"
    order["chefNote"] = "Order was cancelled by the customer within the 2-minute window."
    execute_query("UPDATE orders SET order_status = %s WHERE order_id = %s", ("cancelled", order_id))

    return {"success": True, "order": _compute_order_timing(order)}


@app.get("/api/kitchen/orders")
def get_kitchen_orders():
    orders = [_compute_order_timing(o) for o in ORDERS_STORE.values()]
    orders.sort(key=lambda x: x["id"], reverse=True)
    return {"orders": orders}


@app.patch("/api/kitchen/orders/{order_id}/status")
def update_kitchen_order_status(order_id: int, payload: UpdateOrderStatusInput):
    order = ORDERS_STORE.get(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    if order["status"] == "cancelled":
        raise HTTPException(status_code=400, detail="Cannot update a cancelled order")

    from datetime import datetime, timezone
    new_status = payload.status
    status_meta = {
        "in_preparation": ("IN KITCHEN PREPARATION", "Chef Tariq is preparing your order with fresh ingredients."),
        "ready": ("READY FOR SERVICE", "Plating complete — ready for table delivery."),
        "served": ("SERVED & COMPLETED", "Delivered to table. Enjoy your meal!"),
    }
    if new_status not in status_meta:
        raise HTTPException(status_code=400, detail="Invalid status transition")

    order["status"] = new_status
    order["statusText"], order["chefNote"] = status_meta[new_status]
    if new_status == "in_preparation" and not order.get("confirmedAtIso"):
        order["confirmedAtIso"] = datetime.now(timezone.utc).isoformat()

    execute_query("UPDATE orders SET order_status = %s WHERE order_id = %s", (new_status, order_id))
    return {"success": True, "order": _compute_order_timing(order)}


ASSISTANCE_ALERTS: list[dict] = []


class AssistanceInput(BaseModel):
    tableId: int = 1
    tableNumber: str = "T1"


@app.post("/api/assistance")
def request_assistance(payload: AssistanceInput):
    from datetime import datetime, timezone
    alert = {
        "id": len(ASSISTANCE_ALERTS) + 1,
        "tableId": payload.tableId,
        "tableNumber": payload.tableNumber,
        "message": f"Table {payload.tableNumber} is calling for assistance",
        "createdAt": datetime.now(timezone.utc).isoformat(),
        "dismissed": False,
    }
    ASSISTANCE_ALERTS.append(alert)
    return {"success": True, "alert": alert}


@app.get("/api/kitchen/assistance")
def get_assistance_alerts():
    active = [a for a in ASSISTANCE_ALERTS if not a.get("dismissed")]
    active.sort(key=lambda x: x["id"], reverse=True)
    return {"alerts": active}


@app.post("/api/kitchen/assistance/{alert_id}/dismiss")
def dismiss_assistance_alert(alert_id: int):
    for a in ASSISTANCE_ALERTS:
        if a["id"] == alert_id:
            a["dismissed"] = True
            return {"success": True}
    raise HTTPException(status_code=404, detail="Alert not found")


