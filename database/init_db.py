"""
Database initialization script
Creates tables and inserts sample data
"""

import psycopg2
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def initialize_database():
    """
    Initialize database with schema and sample data
    """
    
    print("\n" + "="*60)
    print("🚀 INITIALIZING DATABASE")
    print("="*60 + "\n")
    
    try:
        # Connect to database
        print("📡 Connecting to database...")
        conn = psycopg2.connect(
            user=os.getenv('DB_USER'),
            password=os.getenv('DB_PASSWORD'),
            host=os.getenv('DB_HOST'),
            port=os.getenv('DB_PORT'),
            database=os.getenv('DB_NAME')
        )
        
        cursor = conn.cursor()
        print("✅ Connected successfully!\n")
        
        # Read and execute schema file
        print("📋 Creating database schema...")
        with open('database/schema.sql', 'r', encoding='utf-8') as schema_file:
            cursor.execute(schema_file.read())
        print("✅ Schema created!\n")
        
        # Insert sample cuisines
        print("🍽️  Inserting cuisines...")
        cuisines = [
            ('Desi BBQ', 'Traditional Pakistani BBQ dishes - Tikka, Kababs, Karahi'),
            ('Fast Food', 'Burgers, fries, sandwiches, and quick bites'),
            ('Continental', 'Western cuisine - steaks, pasta, grills'),
            ('Chinese', 'Chinese and Asian fusion dishes'),
            ('Beverages', 'Fresh juices, sodas, tea, coffee'),
            ('Desserts', 'Sweet treats and traditional desserts')
        ]
        
        cursor.executemany(
            "INSERT INTO cuisines (cuisine_name, description) VALUES (%s, %s)",
            cuisines
        )
        print(f"✅ Inserted {len(cuisines)} cuisines\n")
        
        # Insert sample tables
        print("🪑 Inserting restaurant tables...")
        tables = [
            ('T1', 4), ('T2', 4), ('T3', 6), ('T4', 2),
            ('T5', 8), ('T6', 4), ('T7', 4), ('T8', 6)
        ]
        
        cursor.executemany(
            "INSERT INTO tables (table_number, seating_capacity) VALUES (%s, %s)",
            tables
        )
        print(f"✅ Inserted {len(tables)} tables\n")
        
        # Insert sample menu items
        print("🍔 Inserting menu items...")
        menu_items = [
            # Desi BBQ (cuisine_id = 1)
            ('Chicken Tikka', 'Grilled marinated chicken pieces', 450.00, 1, True, None, 4.5),
            ('Seekh Kabab', 'Minced meat kababs', 500.00, 1, True, None, 4.3),
            ('Chicken Biryani', 'Aromatic rice with chicken', 350.00, 1, True, None, 4.7),
            ('Mutton Karahi', 'Traditional mutton curry', 850.00, 1, True, None, 4.6),
            ('Chicken Karahi', 'Spicy chicken karahi', 650.00, 1, True, None, 4.4),
            ('Reshmi Kabab', 'Soft minced chicken kabab', 480.00, 1, True, None, 4.2),
            
            # Fast Food (cuisine_id = 2)
            ('Beef Burger', 'Classic beef burger with fries', 400.00, 2, True, None, 4.2),
            ('Zinger Burger', 'Spicy crispy chicken burger', 450.00, 2, True, None, 4.4),
            ('Club Sandwich', 'Triple decker sandwich', 380.00, 2, True, None, 4.0),
            ('Chicken Nuggets', '8 pieces with sauce', 320.00, 2, True, None, 4.1),
            ('French Fries', 'Crispy golden fries', 200.00, 2, True, None, 4.3),
            
            # Continental (cuisine_id = 3)
            ('Pasta Alfredo', 'Creamy pasta with chicken', 550.00, 3, True, None, 4.1),
            ('Grilled Steak', 'Premium beef steak', 1200.00, 3, True, None, 4.6),
            ('Fish & Chips', 'Battered fish with fries', 680.00, 3, True, None, 4.2),
            ('Chicken Steak', 'Grilled chicken with sauce', 750.00, 3, True, None, 4.3),
            
            # Chinese (cuisine_id = 4)
            ('Chicken Fried Rice', 'Chinese style fried rice', 400.00, 4, True, None, 4.0),
            ('Sweet & Sour Chicken', 'Crispy chicken in sauce', 500.00, 4, True, None, 4.2),
            ('Chowmein', 'Stir-fried noodles', 380.00, 4, True, None, 4.1),
            ('Manchurian', 'Chicken manchurian', 450.00, 4, True, None, 4.3),
            
            # Beverages (cuisine_id = 5)
            ('Mango Juice', 'Fresh mango juice', 150.00, 5, True, None, 4.5),
            ('Cold Coffee', 'Iced coffee blend', 200.00, 5, True, None, 4.3),
            ('Fresh Lime', 'Fresh lemon soda', 120.00, 5, True, None, 4.2),
            ('Mint Margarita', 'Refreshing mint drink', 180.00, 5, True, None, 4.4),
            
            # Desserts (cuisine_id = 6)
            ('Gulab Jamun', 'Traditional sweet', 180.00, 6, True, None, 4.4),
            ('Ice Cream', 'Assorted flavors', 200.00, 6, True, None, 4.2),
            ('Kheer', 'Rice pudding', 150.00, 6, True, None, 4.3)
        ]
        
        cursor.executemany(
            """INSERT INTO menu_items 
               (item_name, description, price, cuisine_id, is_available, image_url, average_rating) 
               VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            menu_items
        )
        print(f"✅ Inserted {len(menu_items)} menu items\n")
        
        # Commit all changes
        conn.commit()
        cursor.close()
        conn.close()
        
        print("="*60)
        print("🎉 DATABASE INITIALIZATION COMPLETED!")
        print("="*60)
        print(f"\n📊 Summary:")
        print(f"   • {len(cuisines)} cuisines")
        print(f"   • {len(tables)} tables")
        print(f"   • {len(menu_items)} menu items\n")
        
    except Exception as error:
        print(f"\n❌ Error: {error}\n")

if __name__ == "__main__":
    initialize_database()