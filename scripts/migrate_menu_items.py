"""
Database migration script to add missing fields to menu_items,
create restaurant_info table, and populate realistic culinary data.
"""

from database.connection import execute_query, execute_query_dict

def run_migration():
    print("🚀 Starting database migration...")

    # 1. Add missing columns to menu_items
    alter_sql = """
    ALTER TABLE menu_items 
    ADD COLUMN IF NOT EXISTS badge_label VARCHAR(100),
    ADD COLUMN IF NOT EXISTS dietary_tags TEXT[],
    ADD COLUMN IF NOT EXISTS heritage_recipe_note TEXT,
    ADD COLUMN IF NOT EXISTS prep_time VARCHAR(50),
    ADD COLUMN IF NOT EXISTS serves VARCHAR(50),
    ADD COLUMN IF NOT EXISTS spice_level VARCHAR(50);
    """
    execute_query(alter_sql)
    print("✅ Columns added to menu_items")

    # 2. Add restaurant_info table
    restaurant_table_sql = """
    CREATE TABLE IF NOT EXISTS restaurant_info (
        restaurant_id SERIAL PRIMARY KEY,
        restaurant_name VARCHAR(200) NOT NULL,
        tagline VARCHAR(200),
        platform_name VARCHAR(100) DEFAULT 'SmartDine',
        logo_url VARCHAR(255) DEFAULT '/branding/logo.png',
        tax_rate DECIMAL(5, 4) DEFAULT 0.18,
        service_charge_rate DECIMAL(5, 4) DEFAULT 0.05,
        address TEXT,
        contact_number VARCHAR(50),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """
    execute_query(restaurant_table_sql)
    print("✅ restaurant_info table created/verified")

    # Seed restaurant_info if empty
    res_count = execute_query_dict("SELECT COUNT(*) FROM restaurant_info;")
    if res_count and res_count[0]['count'] == 0:
        execute_query("""
            INSERT INTO restaurant_info 
            (restaurant_name, tagline, platform_name, logo_url, tax_rate, service_charge_rate)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            "The Royal Mughal Court",
            "Dine Digital · Authentic Flavors & Royal Heritage",
            "SmartDine",
            "/branding/logo.png",
            0.18,
            0.05
        ))
        print("✅ restaurant_info seeded")

    # 3. Populate culinary details for all 34 menu items
    # Dictionary mapping item_id to authentic culinary characteristics
    dish_specs = {
        1: { # Chicken Tikka
            "badge_label": "HOUSE SPECIAL",
            "dietary_tags": ["100% Halal Certified", "Charcoal Smoked", "High Protein"],
            "heritage_recipe_note": "Succulent chicken thigh chunks marinated for 12 hours in hung curd, Kashmiri red chilies, roasted cumin, and royal garam masala. Skewered and grilled over slow glowing coal embers.",
            "prep_time": "15-20 mins",
            "serves": "Serves 1-2",
            "spice_level": "Medium Spice"
        },
        2: { # Seekh Kabab
            "badge_label": "BEST SELLER",
            "dietary_tags": ["100% Halal Certified", "Hand-minced Beef", "Charcoal Grilled"],
            "heritage_recipe_note": "Tender minced beef combined with fresh green herbs, chopped onions, and our secret blend of 14 aromatic herbs. Flame-kissed on traditional iron skewers.",
            "prep_time": "15-20 mins",
            "serves": "Serves 1-2",
            "spice_level": "Medium Spice"
        },
        3: { # Chicken Biryani
            "badge_label": "BEST SELLER",
            "dietary_tags": ["100% Halal Certified", "Long-grain Basmati", "Gluten-friendly Option"],
            "heritage_recipe_note": "Aromatic sella basmati rice layered with tender spiced chicken, golden saffron milk, caramelized shallots, fresh mint leaves, and dried plums, dum-cooked in sealed clay degs.",
            "prep_time": "10-15 mins",
            "serves": "Serves 1-2",
            "spice_level": "Medium Spice"
        },
        4: { # Mutton Karahi
            "badge_label": "CHEF SIGNATURE",
            "dietary_tags": ["100% Halal Certified", "Pure Desi Ghee", "High Protein"],
            "heritage_recipe_note": "Prime baby mutton braised in its own rich juices with freshly crushed ginger, garlic, ripe vine tomatoes, and coarsely crushed black peppercorns in a heavy cast-iron wok.",
            "prep_time": "25-35 mins",
            "serves": "Serves 2-3",
            "spice_level": "Hot"
        },
        5: { # Chicken Karahi
            "badge_label": "HOUSE SPECIAL",
            "dietary_tags": ["100% Halal Certified", "Gluten-friendly Option", "Wok Sizzled"],
            "heritage_recipe_note": "Our signature heritage karahi prepared in pure butter with fresh vine tomatoes, aromatic freshly ground spices, roasted cumin, and hand-crushed black peppercorns. Served sizzling.",
            "prep_time": "20-25 mins",
            "serves": "Serves 2",
            "spice_level": "Hot"
        },
        6: { # Reshmi Kabab
            "badge_label": "MELT IN MOUTH",
            "dietary_tags": ["100% Halal Certified", "Fresh Cream Marinated"],
            "heritage_recipe_note": "Silky-smooth minced chicken blended with heavy cream, white pepper, saffron threads, and mild royal spices. Delicately grilled to perfection.",
            "prep_time": "15-20 mins",
            "serves": "Serves 1-2",
            "spice_level": "Mild"
        },
        7: { # Dal Makhani
            "badge_label": "SLOW COOKED",
            "dietary_tags": ["Vegetarian", "Rich Butter Cream"],
            "heritage_recipe_note": "Whole black lentils and red kidney beans slow-simmered overnight over tandoor embers, finished with churned butter and dairy fresh cream.",
            "prep_time": "10-15 mins",
            "serves": "Serves 2",
            "spice_level": "Mild"
        },
        8: { # Naan
            "badge_label": "TANDOOR FRESH",
            "dietary_tags": ["Vegetarian", "Clay Oven Baked"],
            "heritage_recipe_note": "Traditional refined flour flatbread leavened naturally, slapped against red-hot clay tandoor walls and brushed with golden melted butter.",
            "prep_time": "5-8 mins",
            "serves": "1 Piece",
            "spice_level": "Mild"
        },
        9: { # Beef Burger
            "badge_label": "CHEF CHOICE",
            "dietary_tags": ["100% Halal Certified", "Prime Beef Patty"],
            "heritage_recipe_note": "Char-grilled prime beef patty layered with aged cheddar, caramelized onions, house pickle relish, and secret sauce on a toasted artisanal brioche bun.",
            "prep_time": "15-20 mins",
            "serves": "Serves 1",
            "spice_level": "Mild"
        },
        10: { # Zinger Burger
            "badge_label": "BEST SELLER",
            "dietary_tags": ["100% Halal Certified", "Crispy Fried"],
            "heritage_recipe_note": "Thick whole chicken breast marinated in hot pepper brine, double-dredged in seasoned crust, fried golden crispy and topped with garlic mayo.",
            "prep_time": "12-15 mins",
            "serves": "Serves 1",
            "spice_level": "Medium Spice"
        },
        11: { # Club Sandwich
            "badge_label": "CLASSIC DELIGHT",
            "dietary_tags": ["100% Halal Certified", "Toasted Brioche"],
            "heritage_recipe_note": "Triple-decker toasted bread filled with shredded roast chicken, crisp beef bacon, hard-boiled egg, sliced cheese, lettuce, and herb mayo.",
            "prep_time": "10-15 mins",
            "serves": "Serves 1",
            "spice_level": "Mild"
        },
        12: { # Chicken Nuggets
            "badge_label": "KIDS FAVORITE",
            "dietary_tags": ["100% Halal Certified", "All White Meat"],
            "heritage_recipe_note": "Bite-sized chicken breast nuggets in a delicate seasoned crumb coating, fried until crisp and served with honey mustard and tangy ketchup.",
            "prep_time": "8-12 mins",
            "serves": "6 Pieces",
            "spice_level": "Mild"
        },
        13: { # French Fries
            "badge_label": "CRUNCHY GOLD",
            "dietary_tags": ["Vegetarian", "Hand Cut Potatoes"],
            "heritage_recipe_note": "Crispy golden russet potato fries tossed in aromatic sea salt or house peri-peri seasoning, served piping hot.",
            "prep_time": "5-10 mins",
            "serves": "Serves 1-2",
            "spice_level": "Mild"
        },
        14: { # Mini Burger
            "badge_label": "SNACK SIZE",
            "dietary_tags": ["100% Halal Certified", "Artisan Slider"],
            "heritage_recipe_note": "Juicy mini slider patty on a soft glazed bun with melted cheddar, diced gherkins, and house tomato relish.",
            "prep_time": "10-15 mins",
            "serves": "Serves 1",
            "spice_level": "Mild"
        },
        15: { # Pasta Alfredo
            "badge_label": "CREAMY DELIGHT",
            "dietary_tags": ["100% Halal Certified", "Imported Parmesan", "Rich Cream Sauce"],
            "heritage_recipe_note": "Fettuccine pasta tossed in a velvety sauce of heavy cream, aged Parmesan, roasted garlic, and Italian herbs, topped with sliced grilled chicken breast.",
            "prep_time": "15-20 mins",
            "serves": "Serves 1",
            "spice_level": "Mild"
        },
        16: { # Grilled Steak
            "badge_label": "PREMIUM CUT",
            "dietary_tags": ["100% Halal Certified", "Grass-fed Tenderloin", "High Protein"],
            "heritage_recipe_note": "Hand-trimmed prime beef tenderloin seasoned with crushed peppercorns and sea salt, seared over cast-iron grill grates and napped with rich creamy mushroom demi-glace.",
            "prep_time": "20-25 mins",
            "serves": "Serves 1",
            "spice_level": "Mild"
        },
        17: { # Fish and Chips
            "badge_label": "CRISPY BATTERED",
            "dietary_tags": ["100% Halal Certified", "Fresh Catch"],
            "heritage_recipe_note": "Fresh saltwater fish fillet dipped in a light airy batter, fried crisp and golden, accompanied by thick cut fries and caper tartar dip.",
            "prep_time": "15-20 mins",
            "serves": "Serves 1",
            "spice_level": "Mild"
        },
        18: { # Chicken Steak
            "badge_label": "CHEF SIGNATURE",
            "dietary_tags": ["100% Halal Certified", "Flame Grilled", "High Protein"],
            "heritage_recipe_note": "Boneless butterfly chicken breast marinated in Dijon mustard and rosemary, char-grilled and served with sauteed seasonal veggies and pepper sauce.",
            "prep_time": "18-22 mins",
            "serves": "Serves 1",
            "spice_level": "Mild"
        },
        19: { # Caesar Salad
            "badge_label": "FARM FRESH",
            "dietary_tags": ["Healthy Choice", "Crisp Greens", "Gluten-friendly Option"],
            "heritage_recipe_note": "Crisp romaine hearts tossed in classic garlic Caesar dressing with toasted garlic croutons and shaved Parmesan.",
            "prep_time": "8-10 mins",
            "serves": "Serves 1",
            "spice_level": "Mild"
        },
        20: { # Chicken Fried Rice
            "badge_label": "WOK TOSSED",
            "dietary_tags": ["100% Halal Certified", "Gluten-friendly Option"],
            "heritage_recipe_note": "Aromatic jasmine rice flash-fried in a searing wok with scrambled eggs, tender chicken dices, green scallions, and light toasted sesame oil.",
            "prep_time": "10-15 mins",
            "serves": "Serves 1-2",
            "spice_level": "Mild"
        },
        21: { # Sweet and Sour Chicken
            "badge_label": "CANTONESE STYLE",
            "dietary_tags": ["100% Halal Certified", "Tangy & Sweet"],
            "heritage_recipe_note": "Crispy chicken bites coated in vibrant pineapple glaze with sweet bell peppers, red onion chunks, and sesame sprinkles.",
            "prep_time": "15-18 mins",
            "serves": "Serves 1-2",
            "spice_level": "Mild"
        },
        22: { # Chowmein
            "badge_label": "STREET WOK",
            "dietary_tags": ["100% Halal Certified", "Egg Noodles"],
            "heritage_recipe_note": "Fresh wok-tossed wheat egg noodles tossed with shredded chicken, crunchy cabbage, carrots, bell peppers, and savory dark soy broth.",
            "prep_time": "12-16 mins",
            "serves": "Serves 1-2",
            "spice_level": "Medium Spice"
        },
        23: { # Manchurian
            "badge_label": "INDOC-CHINESE",
            "dietary_tags": ["100% Halal Certified", "Zesty Gravy"],
            "heritage_recipe_note": "Tender chicken meatballs simmered in a tangy ginger, garlic, green chili, and soy glaze sauce with diced spring onions.",
            "prep_time": "15-20 mins",
            "serves": "Serves 1-2",
            "spice_level": "Medium Spice"
        },
        24: { # Spring Rolls
            "badge_label": "CRUNCHY BITES",
            "dietary_tags": ["Vegetarian", "Crispy Wrapper"],
            "heritage_recipe_note": "Delicate handmade pastry sheets rolled with julienned cabbage, carrots, bean sprouts, and mild spices, flash-fried till golden crisp.",
            "prep_time": "8-10 mins",
            "serves": "4 Pieces",
            "spice_level": "Mild"
        },
        25: { # Mango Juice
            "badge_label": "FRESH PRESSED",
            "dietary_tags": ["100% Natural", "No Added Preservatives", "Chilled"],
            "heritage_recipe_note": "Pure pulp of ripe Pakistani Chaunsa and Sindhri mangoes gently blended chilled with crushed ice.",
            "prep_time": "4-6 mins",
            "serves": "350 ml",
            "spice_level": None
        },
        26: { # Cold Coffee
            "badge_label": "ARTISAN BREW",
            "dietary_tags": ["Vegetarian", "Rich Dairy Blend", "Chilled"],
            "heritage_recipe_note": "Double-strength dark roast espresso cold-blended with creamy milk, brown sugar, and dark chocolate shavings, served over ice.",
            "prep_time": "5-7 mins",
            "serves": "350 ml",
            "spice_level": None
        },
        27: { # Fresh Lime Soda
            "badge_label": "ZESTY REFRESHER",
            "dietary_tags": ["100% Vegan", "Electrolyte Rich", "Chilled"],
            "heritage_recipe_note": "Fresh squeezed sour Persian limes with effervescent club soda, sweet simple syrup, and a pinch of pink Himalayan rock salt.",
            "prep_time": "3-5 mins",
            "serves": "300 ml",
            "spice_level": None
        },
        28: { # Mint Margarita
            "badge_label": "HOUSE SIGNATURE",
            "dietary_tags": ["100% Vegan", "Farm-fresh Mint", "Chilled"],
            "heritage_recipe_note": "Fresh garden mint leaves crushed with tangy lemon juice, clear soda, and mountain rock salt, served in a chilled salt-rimmed glass.",
            "prep_time": "4-6 mins",
            "serves": "350 ml",
            "spice_level": None
        },
        29: { # Soft Drink
            "badge_label": "CHILLED",
            "dietary_tags": ["Chilled Beverage"],
            "heritage_recipe_note": "Choice of chilled carbonated refreshment served with lemon slice and ice cubes.",
            "prep_time": "1-2 mins",
            "serves": "250 ml Can",
            "spice_level": None
        },
        30: { # Mineral Water
            "badge_label": "PURE & CLEAR",
            "dietary_tags": ["Natural Mineral Springs"],
            "heritage_recipe_note": "Naturally filtered spring drinking water, bottled at source and served at your preferred temperature.",
            "prep_time": "1-2 mins",
            "serves": "500 ml Bottle",
            "spice_level": None
        },
        31: { # Gulab Jamun
            "badge_label": "ROYAL DESSERT",
            "dietary_tags": ["Vegetarian", "Pure Desi Ghee", "Warm Sweet"],
            "heritage_recipe_note": "Soft condensed milk dumplings fried in desi ghee and steeped warm in fragrant green cardamom and saffron rose syrup.",
            "prep_time": "3-5 mins",
            "serves": "2 Pieces",
            "spice_level": None
        },
        32: { # Ice Cream
            "badge_label": "KULFA DELIGHT",
            "dietary_tags": ["Vegetarian", "Rich Cream", "Chilled"],
            "heritage_recipe_note": "Rich slow-churned dairy ice cream available in Royal Kulfa, Pista, or Belgian Chocolate.",
            "prep_time": "2-4 mins",
            "serves": "2 Scoops",
            "spice_level": None
        },
        33: { # Kheer
            "badge_label": "TRADITIONAL POT",
            "dietary_tags": ["Vegetarian", "Slow Simmered Rice", "Clay Bowl"],
            "heritage_recipe_note": "Basmati rice slow-simmered in buffalo milk with pulverized almonds, pistachio slivers, and fragrant kewra water, served in an unglazed earthen pot.",
            "prep_time": "5-8 mins",
            "serves": "Serves 1-2",
            "spice_level": None
        },
        34: { # Brownie
            "badge_label": "WARM INDULGENCE",
            "dietary_tags": ["Vegetarian", "Belgian Chocolate"],
            "heritage_recipe_note": "Dense, fudgy dark Belgian chocolate brownie served warm with a drizzle of hot chocolate fudge and a scoop of vanilla bean gelato.",
            "prep_time": "5-8 mins",
            "serves": "Serves 1",
            "spice_level": None
        }
    }

    for item_id, spec in dish_specs.items():
        execute_query("""
            UPDATE menu_items
            SET badge_label = %s,
                dietary_tags = %s,
                heritage_recipe_note = %s,
                prep_time = %s,
                serves = %s,
                spice_level = %s,
                updated_at = CURRENT_TIMESTAMP
            WHERE item_id = %s
        """, (
            spec["badge_label"],
            spec["dietary_tags"],
            spec["heritage_recipe_note"],
            spec["prep_time"],
            spec["serves"],
            spec["spice_level"],
            item_id
        ))

    print(f"✅ Populated culinary characteristics for {len(dish_specs)} menu items.")

if __name__ == "__main__":
    run_migration()

