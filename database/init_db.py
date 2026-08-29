"""
Database initialization with sample data
"""

import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

def initialize_database():
    """Initialize database with schema and sample data"""
    
    print("\n" + "="*60)
    print("🚀 INITIALIZING DATABASE")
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
        print("✅ Schema created!\n")
        
        # Insert cuisines
        print("🍽️  Inserting cuisines...")
        cuisines = [
            ('Desi BBQ', 'Pakistani BBQ - Tikka, Kababs, Karahi'),
            ('Fast Food', 'Burgers, fries, sandwiches'),
            ('Continental', 'Western cuisine - steaks, pasta'),
            ('Chinese', 'Chinese and Asian fusion'),
            ('Beverages', 'Drinks and refreshments'),
            ('Desserts', 'Sweet treats')
        ]
        
        cursor.executemany(
            "INSERT INTO cuisines (cuisine_name, description) VALUES (%s, %s)",
            cuisines
        )
        print(f"✅ Inserted {len(cuisines)} cuisines\n")
        
        # Insert tables
        print("🪑 Inserting tables...")
        tables = [
            ('T1', 4), ('T2', 4), ('T3', 6), ('T4', 2),
            ('T5', 8), ('T6', 4), ('T7', 4), ('T8', 6)
        ]
        
        cursor.executemany(
            "INSERT INTO tables (table_number, seating_capacity) VALUES (%s, %s)",
            tables
        )
        print(f"✅ Inserted {len(tables)} tables\n")
        
        # Insert menu items with owner ranking
        print("🍔 Inserting menu items...")
        menu_items = [
            # Desi BBQ (cuisine_id=1) - Owner ranks these as best sellers
            ('Chicken Tikka', 'Grilled marinated chicken', 450.00, 1, True, None, 4.5, 4.5, 0, 0, 0, 1, 1, False, True),
            ('Seekh Kabab', 'Minced meat kababs', 500.00, 1, True, None, 4.3, 4.3, 0, 0, 0, 2, 2, False, True),
            ('Chicken Biryani', 'Aromatic rice with chicken', 350.00, 1, True, None, 4.7, 4.7, 0, 0, 0, 3, 3, True, True),
            ('Mutton Karahi', 'Traditional mutton curry', 850.00, 1, True, None, 4.6, 4.6, 0, 0, 0, 4, 4, False, False),
            ('Chicken Karahi', 'Spicy chicken karahi', 650.00, 1, True, None, 4.4, 4.4, 0, 0, 0, 5, 5, False, False),
            ('Reshmi Kabab', 'Soft minced chicken kabab', 480.00, 1, True, None, 4.2, 4.2, 0, 0, 0, 6, 6, False, False),
            
            # Fast Food (cuisine_id=2)
            ('Beef Burger', 'Classic beef burger', 400.00, 2, True, None, 4.2, 4.2, 0, 0, 0, 1, 1, False, True),
            ('Zinger Burger', 'Spicy crispy chicken', 450.00, 2, True, None, 4.4, 4.4, 0, 0, 0, 2, 2, True, True),
            ('Club Sandwich', 'Triple decker sandwich', 380.00, 2, True, None, 4.0, 4.0, 0, 0, 0, 3, 3, False, False),
            ('Chicken Nuggets', '8 pieces with sauce', 320.00, 2, True, None, 4.1, 4.1, 0, 0, 0, 4, 4, False, False),
            ('French Fries', 'Crispy fries', 200.00, 2, True, None, 4.3, 4.3, 0, 0, 0, 5, 5, False, False),
            
            # Continental (cuisine_id=3)
            ('Pasta Alfredo', 'Creamy pasta', 550.00, 3, True, None, 4.1, 4.1, 0, 0, 0, 1, 1, False, False),
            ('Grilled Steak', 'Premium beef steak', 1200.00, 3, True, None, 4.6, 4.6, 0, 0, 0, 2, 2, True, True),
            ('Fish & Chips', 'Battered fish', 680.00, 3, True, None, 4.2, 4.2, 0, 0, 0, 3, 3, False, False),
            ('Chicken Steak', 'Grilled chicken', 750.00, 3, True, None, 4.3, 4.3, 0, 0, 0, 4, 4, False, False),
            
            # Chinese (cuisine_id=4)
            ('Chicken Fried Rice', 'Chinese fried rice', 400.00, 4, True, None, 4.0, 4.0, 0, 0, 0, 1, 1, False, False),
            ('Sweet & Sour Chicken', 'Crispy chicken', 500.00, 4, True, None, 4.2, 4.2, 0, 0, 0, 2, 2, False, False),
            ('Chowmein', 'Stir-fried noodles', 380.00, 4, True, None, 4.1, 4.1, 0, 0, 0, 3, 3, False, False),
            ('Manchurian', 'Chicken manchurian', 450.00, 4, True, None, 4.3, 4.3, 0, 0, 0, 4, 4, False, False),
            
            # Beverages (cuisine_id=5)
            ('Mango Juice', 'Fresh mango juice', 150.00, 5, True, None, 4.5, 4.5, 0, 0, 0, 1, 1, False, False),
            ('Cold Coffee', 'Iced coffee', 200.00, 5, True, None, 4.3, 4.3, 0, 0, 0, 2, 2, False, False),
            ('Fresh Lime', 'Lemon soda', 120.00, 5, True, None, 4.2, 4.2, 0, 0, 0, 3, 3, False, False),
            ('Mint Margarita', 'Refreshing mint', 180.00, 5, True, None, 4.4, 4.4, 0, 0, 0, 4, 4, False, False),
            
            # Desserts (cuisine_id=6)
            ('Gulab Jamun', 'Traditional sweet', 180.00, 6, True, None, 4.4, 4.4, 0, 0, 0, 1, 1, False, False),
            ('Ice Cream', 'Assorted flavors', 200.00, 6, True, None, 4.2, 4.2, 0, 0, 0, 2, 2, False, False),
            ('Kheer', 'Rice pudding', 150.00, 6, True, None, 4.3, 4.3, 0, 0, 0, 3, 3, False, False)
        ]
        
        cursor.executemany(
            """INSERT INTO menu_items 
               (item_name, description, price, cuisine_id, is_available, image_url, 
                base_rating, current_rating, review_count, positive_reviews, negative_reviews,
                owner_rank, calculated_rank, is_featured, is_best_seller) 
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            menu_items
        )
        print(f"✅ Inserted {len(menu_items)} items\n")
        
        conn.commit()
        cursor.close()
        conn.close()
        
        print("="*60)
        print("🎉 DATABASE INITIALIZED!")
        print("="*60)
        print(f"\n📊 Summary:")
        print(f"   • {len(cuisines)} cuisines")
        print(f"   • {len(tables)} tables")
        print(f"   • {len(menu_items)} menu items")
        print(f"   • Extended schema with reviews & sentiment\n")
        
    except Exception as error:
        print(f"\n❌ Error: {error}\n")

if __name__ == "__main__":
    initialize_database()