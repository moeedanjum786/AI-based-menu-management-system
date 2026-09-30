"""
Database initialization - Version 2.0
With budget tracking and extended menu data
"""

import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

def initialize_database():
    """Initialize complete database"""
    
    print("\n" + "="*60)
    print("🚀 INITIALIZING DATABASE v2.0")
    print("="*60 + "\n")
    
    try:
        conn = psycopg2.connect(
            user=os.getenv('DB_USER'),
            password=os.getenv('DB_PASSWORD'),
            host=os.getenv('DB_HOST'),
            port=os.getenv('DB_PORT'),
            database=os.getenv('DB_NAME')
        )
        
        cursor = conn.cursor()
        print("✅ Connected!\n")
        
        # Execute schema
        print("📋 Creating schema...")
        with open('database/schema.sql', 'r', encoding='utf-8') as f:
            cursor.execute(f.read())
        print("✅ Schema v2.0 created!\n")
        
        # ------------------------------------------------
        # CUISINES
        # ------------------------------------------------
        print("🍽️  Inserting cuisines...")
        cuisines = [
            ('Desi BBQ', 'Pakistani BBQ - Tikka, Kababs, Karahi'),
            ('Fast Food', 'Burgers, fries, sandwiches'),
            ('Continental', 'Western - steaks, pasta, grills'),
            ('Chinese', 'Chinese and Asian fusion'),
            ('Beverages', 'Drinks and refreshments'),
            ('Desserts', 'Sweet treats')
        ]
        cursor.executemany(
            "INSERT INTO cuisines (cuisine_name, description) VALUES (%s, %s)",
            cuisines
        )
        print(f"✅ {len(cuisines)} cuisines\n")
        
        # ------------------------------------------------
        # TABLES
        # ------------------------------------------------
        print("🪑 Inserting tables...")
        tables = [
            ('T1', 4), ('T2', 4), ('T3', 6), ('T4', 2),
            ('T5', 8), ('T6', 4), ('T7', 4), ('T8', 6)
        ]
        cursor.executemany(
            "INSERT INTO tables (table_number, seating_capacity) VALUES (%s, %s)",
            tables
        )
        print(f"✅ {len(tables)} tables\n")
        
        # ------------------------------------------------
        # MENU ITEMS - Varied prices for budget testing
        # Columns: name, desc, price, cuisine_id, available,
        #          image, base_rating, current_rating,
        #          review_count, pos_reviews, neg_reviews,
        #          owner_rank, calc_rank, featured, bestseller
        # ------------------------------------------------
        print("🍔 Inserting menu items...")
        menu_items = [
            
            # ---- DESI BBQ (cuisine_id=1) ----
            # Owner ranks these in priority order
            ('Chicken Tikka',
             'Tender grilled chicken marinated in spices',
             450.00, 1, True, None,
             4.5, 4.5, 0, 0, 0, 1, 1, False, True),
            
            ('Seekh Kabab',
             'Minced beef kababs grilled over charcoal',
             500.00, 1, True, None,
             4.3, 4.3, 0, 0, 0, 2, 2, False, True),
            
            ('Chicken Biryani',
             'Aromatic basmati rice with spiced chicken',
             350.00, 1, True, None,
             4.7, 4.7, 0, 0, 0, 3, 3, True, True),
            
            ('Mutton Karahi',
             'Slow-cooked mutton in tomato and spice gravy',
             850.00, 1, True, None,
             4.6, 4.6, 0, 0, 0, 4, 4, False, False),
            
            ('Chicken Karahi',
             'Spicy chicken cooked in karahi style',
             650.00, 1, True, None,
             4.4, 4.4, 0, 0, 0, 5, 5, False, False),
            
            ('Reshmi Kabab',
             'Soft and creamy minced chicken kabab',
             480.00, 1, True, None,
             4.2, 4.2, 0, 0, 0, 6, 6, False, False),
            
            ('Dal Makhani',
             'Slow-cooked black lentils with butter',
             250.00, 1, True, None,
             4.1, 4.1, 0, 0, 0, 7, 7, False, False),
            
            ('Naan',
             'Fresh tandoor bread',
             50.00, 1, True, None,
             4.3, 4.3, 0, 0, 0, 8, 8, False, False),
            
            # ---- FAST FOOD (cuisine_id=2) ----
            ('Beef Burger',
             'Juicy beef patty with lettuce, tomato, and cheese',
             400.00, 2, True, None,
             4.2, 4.2, 0, 0, 0, 1, 1, False, True),
            
            ('Zinger Burger',
             'Crispy spicy chicken fillet burger',
             450.00, 2, True, None,
             4.4, 4.4, 0, 0, 0, 2, 2, True, True),
            
            ('Club Sandwich',
             'Triple decker chicken and egg sandwich',
             380.00, 2, True, None,
             4.0, 4.0, 0, 0, 0, 3, 3, False, False),
            
            ('Chicken Nuggets',
             '8 crispy chicken nuggets with dipping sauce',
             320.00, 2, True, None,
             4.1, 4.1, 0, 0, 0, 4, 4, False, False),
            
            ('French Fries',
             'Crispy golden fries with ketchup',
             200.00, 2, True, None,
             4.3, 4.3, 0, 0, 0, 5, 5, False, False),
            
            ('Mini Burger',
             'Small chicken burger - great value',
             180.00, 2, True, None,
             4.0, 4.0, 0, 0, 0, 6, 6, False, False),
            
            # ---- CONTINENTAL (cuisine_id=3) ----
            ('Pasta Alfredo',
             'Creamy white sauce pasta with grilled chicken',
             550.00, 3, True, None,
             4.1, 4.1, 0, 0, 0, 1, 1, False, False),
            
            ('Grilled Steak',
             'Premium beef steak with mushroom sauce and vegetables',
             1200.00, 3, True, None,
             4.6, 4.6, 0, 0, 0, 2, 2, True, True),
            
            ('Fish and Chips',
             'Beer-battered fish fillet with crispy fries',
             680.00, 3, True, None,
             4.2, 4.2, 0, 0, 0, 3, 3, False, False),
            
            ('Chicken Steak',
             'Grilled chicken with pepper sauce',
             750.00, 3, True, None,
             4.3, 4.3, 0, 0, 0, 4, 4, False, False),
            
            ('Caesar Salad',
             'Fresh romaine lettuce with caesar dressing',
             300.00, 3, True, None,
             3.9, 3.9, 0, 0, 0, 5, 5, False, False),
            
            # ---- CHINESE (cuisine_id=4) ----
            ('Chicken Fried Rice',
             'Wok-fried rice with chicken and vegetables',
             400.00, 4, True, None,
             4.0, 4.0, 0, 0, 0, 1, 1, False, False),
            
            ('Sweet and Sour Chicken',
             'Crispy chicken in tangy sweet and sour sauce',
             500.00, 4, True, None,
             4.2, 4.2, 0, 0, 0, 2, 2, False, False),
            
            ('Chowmein',
             'Stir-fried noodles with mixed vegetables',
             380.00, 4, True, None,
             4.1, 4.1, 0, 0, 0, 3, 3, False, False),
            
            ('Manchurian',
             'Crispy chicken manchurian with gravy',
             450.00, 4, True, None,
             4.3, 4.3, 0, 0, 0, 4, 4, False, False),
            
            ('Spring Rolls',
             '4 crispy vegetable spring rolls',
             220.00, 4, True, None,
             4.0, 4.0, 0, 0, 0, 5, 5, False, False),
            
            # ---- BEVERAGES (cuisine_id=5) ----
            ('Mango Juice',
             'Chilled fresh mango juice',
             150.00, 5, True, None,
             4.5, 4.5, 0, 0, 0, 1, 1, False, False),
            
            ('Cold Coffee',
             'Blended iced coffee with cream',
             200.00, 5, True, None,
             4.3, 4.3, 0, 0, 0, 2, 2, False, False),
            
            ('Fresh Lime Soda',
             'Chilled lime with soda water',
             120.00, 5, True, None,
             4.2, 4.2, 0, 0, 0, 3, 3, False, False),
            
            ('Mint Margarita',
             'Refreshing blended mint drink',
             180.00, 5, True, None,
             4.4, 4.4, 0, 0, 0, 4, 4, False, False),
            
            ('Soft Drink',
             'Coke / Pepsi / Sprite / 7-Up',
             100.00, 5, True, None,
             4.0, 4.0, 0, 0, 0, 5, 5, False, False),
            
            ('Mineral Water',
             'Chilled mineral water bottle',
             60.00, 5, True, None,
             4.0, 4.0, 0, 0, 0, 6, 6, False, False),
            
            # ---- DESSERTS (cuisine_id=6) ----
            ('Gulab Jamun',
             'Soft milk dumplings in sugar syrup (2 pieces)',
             180.00, 6, True, None,
             4.4, 4.4, 0, 0, 0, 1, 1, False, False),
            
            ('Ice Cream',
             'Assorted flavors - 2 scoops',
             200.00, 6, True, None,
             4.2, 4.2, 0, 0, 0, 2, 2, False, False),
            
            ('Kheer',
             'Traditional creamy rice pudding',
             150.00, 6, True, None,
             4.3, 4.3, 0, 0, 0, 3, 3, False, False),
            
            ('Brownie',
             'Warm chocolate brownie with ice cream',
             280.00, 6, True, None,
             4.5, 4.5, 0, 0, 0, 4, 4, False, False)
        ]
        
        cursor.executemany(
            """INSERT INTO menu_items 
               (item_name, description, price, cuisine_id, is_available, image_url, 
                base_rating, current_rating, review_count, positive_reviews, negative_reviews,
                owner_rank, calculated_rank, is_featured, is_best_seller) 
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            menu_items
        )
        print(f"✅ {len(menu_items)} items\n")
        
        conn.commit()
        cursor.close()
        conn.close()
        
        print("="*60)
        print("🎉 DATABASE v2.0 INITIALIZED!")
        print("="*60)
        print(f"\n📊 Summary:")
        print(f"   • {len(cuisines)} cuisines")
        print(f"   • {len(tables)} tables")
        print(f"   • {len(menu_items)} menu items")
        print(f"   • Budget tracking ready")
        print(f"   • Sentiment analysis ready\n")
        
    except Exception as error:
        print(f"\n❌ Error: {error}\n")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    initialize_database()