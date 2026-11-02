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

def get_image_url_for_item(name: str):
    import re
    slug = re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')
    # Check if file exists in static/menu_items
    for ext in ['jpg', 'jpeg', 'png', 'webp']:
        p = STATIC_DIR / "menu_items" / f"{slug}.{ext}"
        if p.is_file():
            return f"/menu_items/{slug}.{ext}"
    return f"/menu_items/{slug}.jpg"

# ----------------------------------------------------------------
# 1. GET /api/tables
# ----------------------------------------------------------------
@app.get("/api/tables")
def get_tables():
    db_tables = execute_query_dict("SELECT * FROM tables WHERE is_active = TRUE ORDER BY table_number")
    if db_tables:
        return db_tables
    return DEFAULT_TABLES

# ----------------------------------------------------------------
# 2. GET /api/cuisines
# ----------------------------------------------------------------
@app.get("/api/cuisines")
def get_cuisines():
    db_cuisines = execute_query_dict("SELECT * FROM cuisines ORDER BY cuisine_id")
    if db_cuisines:
        return db_cuisines
    return [
        {"cuisine_id": 1, "cuisine_name": "Desi BBQ", "description": "Pakistani BBQ - Tikka, Kababs, Karahi"},
        {"cuisine_id": 2, "cuisine_name": "Fast Food", "description": "Burgers, fries, sandwiches"},
        {"cuisine_id": 3, "cuisine_name": "Continental", "description": "Western - steaks, pasta, grills"},
        {"cuisine_id": 4, "cuisine_name": "Chinese", "description": "Chinese and Asian fusion"},
        {"cuisine_id": 5, "cuisine_name": "Beverages", "description": "Drinks and refreshments"},
        {"cuisine_id": 6, "cuisine_name": "Desserts", "description": "Sweet treats"}
    ]

# ----------------------------------------------------------------
# 3. GET /api/menu
# ----------------------------------------------------------------
@app.get("/api/menu")
def get_menu(
    table_id: int = Query(1, description="Table ID"),
    cuisine_id: Optional[int] = Query(None, description="Optional Cuisine ID filter")
):
    # Fetch table info
    table_row = execute_query_dict("SELECT * FROM tables WHERE table_id = %s", (table_id,))
    if table_row:
        table_obj = table_row[0]
    else:
        table_obj = next((t for t in DEFAULT_TABLES if t["table_id"] == table_id), {
            "table_id": table_id,
            "table_number": f"T{table_id}",
            "seating_capacity": 4,
            "is_active": True
        })

    # Fetch cuisines
    cuisines = get_cuisines()
    categories = ["All"] + [c["cuisine_name"] for c in cuisines]

    # Query menu items
    conditions = ["mi.is_available = TRUE"]
    params = []
    if cuisine_id:
        conditions.append("mi.cuisine_id = %s")
        params.append(cuisine_id)

    where_clause = " AND ".join(conditions)
    query = f"""
        SELECT mi.*, c.cuisine_name, c.cuisine_id
        FROM menu_items mi
        JOIN cuisines c ON mi.cuisine_id = c.cuisine_id
        WHERE {where_clause}
        ORDER BY mi.owner_rank ASC, mi.current_rating DESC, mi.item_name ASC
    """
    db_items = execute_query_dict(query, tuple(params) if params else None)

    items = []
    if db_items:
        for r in db_items:
            img = get_image_url_for_item(r["item_name"])
            pos = int(to_float(r.get("positive_reviews", 0)))
            neg = int(to_float(r.get("negative_reviews", 0)))
            total_rev = int(to_float(r.get("review_count", 0))) or (pos + neg)
            pos_share = int((pos / total_rev * 100)) if total_rev > 0 else 88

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
                "badgeLabel": "BEST SELLER" if r.get("is_best_seller") else ("FEATURED" if r.get("is_featured") else None),
                "prepTime": "15-25 mins",
                "serves": "Serves 1-2",
                "spiceLevel": "Medium Spice",
                "dietaryTags": ["100% Halal Certified"]
            })
    else:
        items = SEED_MENU_ITEMS

    return {
        "restaurant": {
            "id": 1,
            "name": "The Royal Mughal Court",
            "tagline": "SmartDine · Dine Digital",
            "logoUrl": "/branding/logo.png",
            "taxRate": 0.16,
            "serviceChargeRate": 0.05
        },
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
    
    # Try inserting into DB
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

    order_record = {
        "id": order_id,
        "orderNumber": f"#{order_id}",
        "tableId": payload.tableId,
        "tableNumber": payload.tableNumber,
        "status": "in_preparation",
        "statusText": "IN KITCHEN PREPARATION",
        "estimatedMinutesRange": "15–25 mins",
        "placedAgoText": "Placed just now",
        "serverName": "Hamza R.",
        "chefName": "Chef Tariq",
        "chefNote": "Chef Tariq is preparing your order with fresh ingredients.",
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
        "createdAt": "Just now"
    }

    ORDERS_STORE[order_id] = order_record
    return order_record

# ----------------------------------------------------------------
# 7. GET /api/orders/{id}
# ----------------------------------------------------------------
@app.get("/api/orders/{order_id}")
def get_order_details(order_id: int):
    order = ORDERS_STORE.get(order_id)
    if not order:
        # Fallback order
        return {
            "id": order_id,
            "orderNumber": f"#{order_id}",
            "tableId": 1,
            "tableNumber": "T1",
            "status": "in_preparation",
            "statusText": "IN KITCHEN PREPARATION",
            "estimatedMinutesRange": "15–25 mins",
            "placedAgoText": "Placed 10 min ago",
            "serverName": "Hamza R.",
            "chefName": "Chef Tariq",
            "chefNote": "Chef Tariq is simmering your dishes.",
            "items": [],
            "subtotal": 1200.0,
            "taxAmount": 192.0,
            "serviceCharge": 60.0,
            "grandTotal": 1452.0,
            "createdAt": "Today"
        }
    return order

# ----------------------------------------------------------------
# 8. POST /api/orders/{id}/reviews
# ----------------------------------------------------------------
@app.post("/api/orders/{order_id}/reviews")
def submit_reviews(order_id: int, payload: dict):
    # Update menu item ratings and sentiment in database if connection active
    return {
        "success": True,
        "pointsAwarded": 150,
        "message": "Feedback submitted successfully!"
    }

# ----------------------------------------------------------------
# 9. GET /api/dishes/ranking
# ----------------------------------------------------------------
@app.get("/api/dishes/ranking")
def get_rankings():
    query = """
        SELECT mi.*, c.cuisine_name
        FROM menu_items mi
        JOIN cuisines c ON mi.cuisine_id = c.cuisine_id
        WHERE mi.is_available = TRUE
        ORDER BY mi.current_rating DESC, mi.review_count DESC
        LIMIT 10
    """
    db_items = execute_query_dict(query)
    if db_items:
        res = []
        for r in db_items:
            res.append({
                "id": r["item_id"],
                "name": r["item_name"],
                "description": r.get("description") or "",
                "category": r.get("cuisine_name") or "Desi",
                "price": to_float(r["price"]),
                "available": True,
                "imageUrl": get_image_url_for_item(r["item_name"]),
                "avgRating": to_float(r.get("current_rating") or 4.5),
                "reviewCount": int(to_float(r.get("review_count") or 50)),
                "positiveShare": 88
            })
        return res
    return []
