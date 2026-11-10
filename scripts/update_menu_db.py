import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))

from database.connection import execute_query, execute_query_dict

def update_menu_flags():
    # 1. Reset all flags first
    execute_query("UPDATE menu_items SET is_best_seller = FALSE, is_featured = FALSE, is_available = TRUE;")

    # 2. Assign 2-3 items per category as best seller / chef signature (featured)
    
    # Desi BBQ:
    # Best Sellers: Chicken Biryani, Chicken Karahi
    # Chef Signature: Chicken Tikka
    execute_query("UPDATE menu_items SET is_best_seller = TRUE WHERE item_name IN ('Chicken Biryani', 'Chicken Karahi');")
    execute_query("UPDATE menu_items SET is_featured = TRUE WHERE item_name = 'Chicken Tikka';")

    # Fast Food:
    # Best Seller: Zinger Burger
    # Chef Signature: Beef Burger
    execute_query("UPDATE menu_items SET is_best_seller = TRUE WHERE item_name = 'Zinger Burger';")
    execute_query("UPDATE menu_items SET is_featured = TRUE WHERE item_name = 'Beef Burger';")

    # Continental:
    # Best Seller: Pasta Alfredo
    # Chef Signature: Grilled Steak
    execute_query("UPDATE menu_items SET is_best_seller = TRUE WHERE item_name = 'Pasta Alfredo';")
    execute_query("UPDATE menu_items SET is_featured = TRUE WHERE item_name = 'Grilled Steak';")

    # Chinese:
    # Best Seller: Chicken Fried Rice
    # Chef Signature: Manchurian
    execute_query("UPDATE menu_items SET is_best_seller = TRUE WHERE item_name = 'Chicken Fried Rice';")
    execute_query("UPDATE menu_items SET is_featured = TRUE WHERE item_name = 'Manchurian';")

    # Beverages:
    # Best Seller: Mint Margarita
    # Chef Signature: Cold Coffee
    execute_query("UPDATE menu_items SET is_best_seller = TRUE WHERE item_name = 'Mint Margarita';")
    execute_query("UPDATE menu_items SET is_featured = TRUE WHERE item_name = 'Cold Coffee';")

    # Desserts:
    # Best Seller: Brownie
    # Chef Signature: Gulab Jamun
    execute_query("UPDATE menu_items SET is_best_seller = TRUE WHERE item_name = 'Brownie';")
    execute_query("UPDATE menu_items SET is_featured = TRUE WHERE item_name = 'Gulab Jamun';")

    # Make sure all items are is_available = True
    execute_query("UPDATE menu_items SET is_available = TRUE;")

    # Check and print summary
    items = execute_query_dict("""
        SELECT mi.item_id, mi.item_name, c.cuisine_name, mi.is_available, mi.is_best_seller, mi.is_featured
        FROM menu_items mi
        JOIN cuisines c ON mi.cuisine_id = c.cuisine_id
        ORDER BY c.cuisine_name, mi.item_name;
    """)

    from collections import defaultdict
    by_cat = defaultdict(list)
    for it in items:
        by_cat[it['cuisine_name']].append(it)

    print(f"Total menu items in DB: {len(items)}")
    for cat, cat_items in by_cat.items():
        bs_count = sum(1 for x in cat_items if x['is_best_seller'])
        feat_count = sum(1 for x in cat_items if x['is_featured'])
        avail_count = sum(1 for x in cat_items if x['is_available'])
        print(f"Category: {cat} ({len(cat_items)} items) -> Available: {avail_count}/{len(cat_items)}, Best Sellers: {bs_count}, Chef Signatures: {feat_count}")
        for x in cat_items:
            badges = []
            if x['is_best_seller']: badges.append('BEST SELLER')
            if x['is_featured']: badges.append('CHEF SIGNATURE')
            badge_str = f" [{', '.join(badges)}]" if badges else ""
            print(f"   - {x['item_name']}{badge_str}")

if __name__ == "__main__":
    update_menu_flags()
