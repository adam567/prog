"""Adam's usual-foods library for PH3, built from his MyFitnessPal diary
2024-2026 (what he logged and how often), with the duplicates merged and the
"close enough" entries replaced by USDA or label numbers. Fiber added.

Reads the 2026 foods (python mfp_import.py > foods2026.json) and writes the
merged library: python usual_foods.py foods2026.json > foods.json
Then tools/cooked_meat.py switched every meat to cooked numbers (he weighs
meat cooked); the live foods doc is now the source of truth.

Each row: name, brand, src, basis ('g' = per 100 g, 'u' = per unit), unit,
unitG, kcal, p, c, f, fb (fiber, None = unknown), uses in 2024-25,
lastQty, lastN, ids of 2026 foods it replaces (their uses add in).
src: USDA = USDA FoodData Central; label = package label; his = his own
recipe or entry, kept as he entered it; MFP = MFP number, not checked.
"""
import json, sys, hashlib

def fid(name):
    return 'f' + hashlib.md5(name.lower().encode()).hexdigest()[:8]

G, U = 'g', 'u'
# name, brand, src, basis, unit, unitG, kcal, p, c, f, fb, uses2425, lastQty, lastN, absorbs
LIB = [
    # ---- breakfast staples ----
    ('Egg, large', '', 'USDA', G, 'egg', 50, 143, 12.6, 0.7, 9.5, 0, 145, 150, 3, ['f44e8e703']),
    ('Kirkland Liquid Egg Whites', 'Kirkland', 'label', G, None, None, 54, 10.9, 0.7, 0, 0, 115, 250, None, ['f9a1fa38e']),
    ('Egg white, large', '', 'USDA', G, 'white', 33, 52, 10.9, 0.7, 0.2, 0, 9, 264, 8, []),
    ('Fage Total 0% Greek Yogurt', 'Fage', 'label', G, None, None, 53, 10.6, 2.9, 0, 0, 90, 454, None, ['f4601ad39']),
    ('Mission Carb Balance Tortilla (soft taco)', 'Mission', 'label', U, 'tortilla', None, 70, 5, 19, 3, 15, 106, 2, None, ['ff29dae93']),
    ('Mission Carb Balance Burrito Tortilla', 'Mission', 'MFP', U, 'tortilla', None, 110, 9, 30, 4, None, 5, 1, None, []),
    ('Transform Chocolate Shake', 'Everyday Transform', 'MFP', U, 'scoop', None, 170, 20, 11, 6, None, 51, 1, None, ['f68eb17b9', 'ff4bbe955']),
    ('Transform Chocolate Peanut Butter Shake', 'Everyday Transform', 'MFP', U, 'scoop', None, 170, 20, 10, 6, None, 12, 1, None, []),
    ('Psyllium Fiber, Sugar-Free', 'Kirkland', 'label', G, 'rounded tsp', 5.8, 260, 0, 86, 0, 52, 2, 17.4, 3, ['f90b31cee']),
    ('Wonder Whey Unflavored', 'Wonder Whey', 'MFP', U, 'scoop', None, 60, 12, 1.2, 1.2, 0, 4, 1, None, []),
    # ---- chicken ----
    ('Chicken breast, cooked (no oil)', '', 'USDA', G, None, None, 165, 31, 0, 3.6, 0, 105, 300, None,
     ['f06473df1', 'fb7338a27', 'f89c67a07', 'fe17008c0', 'fd6675c98']),
    ('Chicken tenderloin, raw (Tyson)', 'Tyson', 'USDA', G, None, None, 120, 22.5, 0, 2.6, 0, 31, 155, None, []),
    ('Chicken Tenderloin w/ Wishbone Italian Marinade', 'Homemade', 'his', G, None, None, 142, 24, 1.8, 4.2, 0, 32, 341, None, ['f3149e09d']),
    ('Chicken thigh, cooked, skinless', '', 'USDA', G, None, None, 179, 24.8, 0, 8.2, 0, 6, 250, None, ['f0266b305']),
    ('Rotisserie chicken breast, skinless', '', 'USDA', G, None, None, 144, 28, 0, 3.6, 0, 3, 384, None, []),
    ('Rotisserie Chicken - No Skin - Mixed 62% Light/38% Dark Meat', 'Costco', 'his', G, None, None, 156, 30, 0, 6, 0, 4, 400, None, ['f89f74460']),
    ('Rotisserie Chicken - Skinless - Dark and Light (45% dark/55% light)', 'Walmart', 'his', G, None, None, 174, 29.35, 0, 5.61, 0, 2, 554, None, ['f2ebf1463']),
    ('Ground chicken, raw', '', 'USDA', G, None, None, 143, 17.4, 0, 8.1, 0, 14, 250, None, []),
    ('Ground chicken breast, raw', '', 'label', G, None, None, 120, 23, 0, 2.6, 0, 6, 500, None, []),
    ('Chicken roasted with skin', '', 'USDA', G, None, None, 239, 27.3, 0, 13.6, 0, 0, 235, None, ['f81ba989c']),
    # ---- beef / pork / lamb ----
    ('Ground beef 92-93% lean, raw', '', 'USDA', G, None, None, 152, 20.4, 0, 8, 0, 43, 300, None, ['fb9942804']),
    ('Ground beef 90% lean, raw', '', 'USDA', G, None, None, 176, 20, 0, 10, 0, 6, 325, None, []),
    ('Ground turkey 93% lean, raw', 'Butterball', 'label', G, None, None, 152, 18.8, 0, 8, 0, 14, 675, None, []),
    ('Ground turkey 93% lean, cooked', '', 'USDA', G, None, None, 213, 27.1, 0, 11.6, 0, 0, 450, None, ['f88e5d694']),
    ('Ground turkey 99% lean, raw', '', 'label', G, None, None, 106, 24.8, 0, 1.3, 0, 5, 333, None, []),
    ('Flank steak, raw', '', 'USDA', G, None, None, 155, 21, 0, 7.3, 0, 25, 204, None, ['ff2f07915']),
    ('Flank steak, cooked', '', 'USDA', G, None, None, 192, 27.6, 0, 8.2, 0, 8, 302, None, []),
    ('Skirt Steak, Cooked', '', 'MFP', G, None, None, 243, 29.1, 0, 14, 0, 0, 335, None, ['fe259e1f4']),
    ('Chuck roast, braised', '', 'USDA', G, None, None, 213, 30, 0, 9.5, 0, 9, 400, None, ['fcdb0570c']),
    ('Leg of lamb, roasted', '', 'USDA', G, None, None, 258, 25.6, 0, 16.5, 0, 7, 200, None, []),
    ('Prime ribeye, raw', '', 'MFP', G, None, None, 353, 18.5, 0, 31, 0, 6, 595, None, []),
    ('Prime NY strip, raw', '', 'MFP', G, None, None, 274, 18.5, 0, 22, 0, 4, 595, None, []),
    ('Eye of round, raw', '', 'MFP', G, None, None, 167, 21, 0, 9, 0, 4, 200, None, []),
    ('Pork Shoulder - Smoked (No Oil)', 'Homemade', 'his', G, None, None, 264, 18, 0, 21, 0, 5, 364, None, ['fb669023b']),
    ('Pork shoulder, cooked', '', 'MFP', G, None, None, 209, 26.6, 0, 10.5, 0, 13, 364, None, ['f031b60ed']),
    ('Pork loin, roasted', '', 'USDA', G, None, None, 173, 27.3, 0, 6.5, 0, 2, 200, None, ['fd924821c']),
    ('Bacon, thick cut, cooked', '', 'USDA', G, 'slice', 12, 541, 37, 1.4, 42, 0, 19, 24, 2, []),
    ('Beef kafta', 'Halal', 'MFP', G, None, None, 176, 19.6, 0, 9.8, 0, 12, 102, None, []),
    # ---- sausage / deli ----
    ('Niman Ranch Sweet Italian Sausage', 'Niman Ranch', 'label', G, None, None, 298, 14.4, 4.7, 24.9, 0, 13, 147, None, ['f31d32118']),
    ("Gilbert's Sweet Pepper & Onion Chicken Sausage", "Gilbert's", 'his', G, 'link', 71, 141, 17, 1.4, 7, 0, 12, 284, 4, ['f203f58c4']),
    ("Gilbert's Smoked Gouda Chicken Sausage", "Gilbert's", 'label', G, 'link', 71, 169, 18.3, 1.4, 11.3, 0, 9, 142, 2, []),
    ("Gilbert's Chicken Breakfast Sausage", "Gilbert's", 'MFP', G, None, None, 141, 16.8, 1.2, 6.9, 0, 5, 173, None, []),
    ('Applegate Chicken & Maple Breakfast Sausage', 'Applegate', 'label', U, 'patty', None, 60, 5, 2, 4, 0, 6, 1, None, ['f221cdcaa']),
    ('Deli ham (Hillshire honey, black forest)', 'Hillshire Farm', 'MFP', G, None, None, 124, 16, 7.5, 5, 0, 4, 80, None, []),
    ('Roasted turkey breast (deli)', '', 'MFP', G, None, None, 141, 25.6, 0, 0.9, 0, 3, 227, None, []),
    ('Amylu Chicken Meatballs', 'Amylu', 'label', U, 'meatball', None, 40, 4.3, 0.6, 2.3, 0, 2, 7, None, []),
    ('StarKist Tuna Creations, Sweet & Spicy', 'StarKist', 'label', U, 'packet', None, 90, 16, 4, 0.7, 0, 2, 3, None, []),
    # ---- his recipes ----
    ('Chicken Soup - Chicken Breast', 'Homemade', 'his', G, None, None, 91, 15.12, 2.88, 1.77, None, 39, 500, None, ['fa482cec3']),
    ('Chicken Soup - Chicken Tenderloin', 'Homemade', 'his', G, None, None, 80, 8.8, 7.3, 0.5, None, 3, 500, None, ['f001dd0f1']),
    ('White Chicken Chili', 'Homemade', 'his', G, None, None, 210, 25, 22, 4.5, None, 18, 400, None, ['ff230b35d']),
    ('Chicken Tenderloins in Ortega Mild Taco Sauce', 'Homemade', 'his', G, None, None, 85, 16, 1.4, 0.8, None, 5, 500, None, ['fc1179d6c']),
    ('Meat Sauce - Pork Shoulder and Beef Chuck', 'Homemade', 'his', G, None, None, 120, 8, 3.6, 7, None, 4, 500, None, ['f99189ad8']),
    ('Homemade Meat Sauce', 'Homemade', 'his', G, None, None, 96, 9.7, 3.5, 5.4, None, 4, 500, None, ['f6a201302']),
    ('Meatballs and French Onion Soup', 'Homemade', 'his', G, None, None, 152, 16, 6, 7, None, 4, 513, None, ['f0bfa0ea6']),
    ('Turkey Meatballs', 'Homemade', 'his', G, None, None, 198, 26.1, 9.78, 6.2, None, 3, 490, None, ['fbaa87e61']),
    ('Chicken Meatballs - carrots, scallions, panko', 'Homemade', 'his', G, None, None, 178, 27, 3.8, 3.5, None, 3, 491, None, ['fce53ef14', 'f1de5bfa2']),
    ('Beef Chili, 93%', 'Homemade', 'his', G, None, None, 109, 6.2, 6.6, 3.8, None, 2, 600, None, ['f348b15e5']),
    ('Pork Shoulder Ragu w/ no vegetables', 'Homemade', 'his', G, None, None, 205, 22, 2, 11, 0, 0, 500, None, ['fbba802ff']),
    # ---- fats / dairy ----
    ('Avocado oil', '', 'USDA', G, 'tsp', 4.5, 884, 0, 0, 100, 0, 77, 4.5, 1, ['f3795635a']),
    ('Avocado oil spray', 'Spectrum', 'MFP', U, 'second', None, 3.3, 0, 0, 0.37, 0, 29, 3, None, []),
    ('Olive oil', '', 'USDA', G, 'tbsp', 13.5, 884, 0, 0, 100, 0, 3, 13.5, 1, []),
    ('Sesame oil', '', 'USDA', G, 'tsp', 4.5, 884, 0, 0, 100, 0, 0, 2.3, 0.5, ['fa7225fdc']),
    ('Butter (Kerrygold)', 'Kerrygold', 'USDA', G, 'tbsp', 14, 717, 0.9, 0.1, 81, 0, 16, 14, 1, ['f54886cfb']),
    ('Provolone', '', 'USDA', G, 'slice', 21, 351, 25.6, 2.1, 26.6, 0, 3, 126, 6, []),
    ('Mozzarella, part-skim, shredded', '', 'USDA', G, None, None, 254, 24.3, 2.8, 15.9, 0, 4, 45, None, []),
    ('Cheddar', '', 'USDA', G, None, None, 403, 22.9, 3.1, 33.1, 0, 2, 100, None, []),
    ("Mayonnaise (Hellmann's)", "Hellmann's", 'label', G, 'tbsp', 13, 714, 1, 0.6, 79, 0, 6, 26, 2, []),
    # ---- vegetables ----
    ('Onion, raw', '', 'USDA', G, None, None, 40, 1.1, 9.3, 0.1, 1.7, 70, 31, None, ['fddb067cd']),
    ('Tomatoes (grape, cherry, regular)', '', 'USDA', G, None, None, 18, 0.9, 3.9, 0.2, 1.2, 83, 100, None, []),
    ('Poblano pepper', '', 'USDA', G, None, None, 20, 0.9, 4.6, 0.2, 1.7, 42, 25, None, []),
    ('Spring mix', '', 'USDA', G, None, None, 20, 1.8, 3.5, 0.2, 2, 12, 100, None, []),
    ('Romaine', '', 'USDA', G, None, None, 17, 1.2, 3.3, 0.3, 2.1, 2, 94, None, []),
    ('Spaghetti squash, cooked', '', 'USDA', G, None, None, 27, 0.7, 6.5, 0.3, 1.4, 5, 300, None, ['f08be3c4e']),
    ('Carrots, cooked', '', 'USDA', G, None, None, 35, 0.8, 8.2, 0.2, 3, 5, 100, None, ['f41c5f315']),
    ('Baby carrots, raw', '', 'USDA', G, None, None, 35, 0.6, 8.2, 0.1, 2.9, 2, 85, None, []),
    ('Broccoli, steamed', '', 'USDA', G, None, None, 35, 2.4, 7.2, 0.4, 3.3, 3, 189, None, []),
    ('Cabbage, cooked', '', 'USDA', G, None, None, 23, 1.3, 5.5, 0.1, 1.9, 0, 250, None, ['f7797f172']),
    ('Sweet potato, baked', '', 'USDA', G, None, None, 90, 2, 20.7, 0.2, 3.3, 3, 150, None, []),
    ('Crushed tomatoes, canned', '', 'USDA', G, None, None, 32, 1.6, 7.3, 0.3, 1.9, 8, 390, None, []),
    ("Salsa, mild chunky (Newman's Own)", "Newman's Own", 'label', G, None, None, 31, 0, 6.3, 0, 1.6, 12, 60, None, []),
    ('Pico de gallo', '', 'USDA', G, None, None, 17, 0.8, 3.9, 0.1, 1, 2, 140, None, []),
    ("Aladdin's Lebanese Salata", "Aladdin's", 'MFP', U, 'salad', None, 286, 4, 21, 20, None, 9, 1, None, []),
    ('Panera Chicken Cobb Salad (No Dressing)', 'Panera', 'MFP', G, None, None, 70.5, 9.6, 2.5, 3, None, 9, 397, None, ['f8099ffc8']),
    # ---- carbs / fruit ----
    ('Rice, white or jasmine, cooked', '', 'USDA', G, 'cup', 158, 130, 2.7, 28.2, 0.3, 0.4, 17, 237, 1.5, ['fb2e93b26', 'f0d712960']),
    ('Jasmine rice, uncooked', '', 'USDA', G, 'cup', 185, 365, 7.1, 80, 0.7, 1.3, 0, 92.5, 0.5, ['fe6620790']),
    ('Sourdough bread', '', 'USDA', G, 'slice', 37, 272, 10.8, 51.9, 2.4, 2.2, 5, 37, 1, ['f1db7e35e']),
    ('Pasta, dry (Barilla etc.)', 'Barilla', 'label', G, None, None, 357, 12.5, 75, 1.8, 5.4, 2, 171, None, ['f81bcc003']),
    ('Pasta, cooked', '', 'USDA', G, None, None, 158, 5.8, 31, 0.9, 1.8, 0, 250, None, []),
    ('Egg noodles, cooked', '', 'USDA', G, None, None, 138, 4.5, 25, 2.1, 1.2, 0, 30, None, ['ff9c59014']),
    ('Banana', '', 'USDA', G, None, None, 89, 1.1, 22.8, 0.3, 2.6, 4, 118, None, ['f72b302bf', 'f29a8662b']),
    ('Strawberries', '', 'USDA', G, None, None, 32, 0.7, 7.7, 0.3, 2, 2, 84, None, []),
    ('Raspberries', '', 'USDA', G, None, None, 52, 1.2, 11.9, 0.7, 6.5, 2, 150, None, ['f744187bf']),
    ('Avocado', '', 'USDA', G, None, None, 160, 2, 8.5, 14.7, 6.7, 2, 100, None, []),
    ('Apple', '', 'USDA', G, 'apple', 150, 52, 0.3, 13.8, 0.2, 2.4, 0, 300, 2, ['f1b1f4aec']),
    ('Peanut butter', '', 'USDA', G, 'tbsp', 16, 588, 25, 20, 50, 6, 0, 32, 2, ['f102d51d0']),
    # ---- sauces / dressings ----
    ('Wishbone House Italian Dressing', 'Wishbone', 'label', U, 'tbsp', None, 35, 0, 1.5, 3.5, 0, 16, 1, None, []),
    ('Champagne vinaigrette', '', 'MFP', U, 'tbsp', None, 49, 0, 2.1, 4.6, 0, 7, 2.4, None, []),
    ("Bachan's Japanese Barbecue Sauce", "Bachan's", 'label', U, 'tbsp', None, 35, 0, 8, 0, 0, 7, 1, None, []),
    ('Ortega Mild Taco Sauce', 'Ortega', 'MFP', G, None, None, 63, 0, 12.7, 0, None, 2, 260, None, []),
    ('Ketchup', '', 'USDA', G, 'tbsp', 17, 101, 1, 27, 0.1, 0.3, 3, 34, 2, []),
    ('Hummus', '', 'USDA', G, 'tbsp', 15, 166, 7.9, 14.3, 9.6, 6, 2, 15, 1, ['f4c33fdd1']),
    # ---- added from the 2024-25 one-offs (several versions of the same thing) ----
    ("Bilinski's Chicken Sausage (any flavor)", "Bilinski's", 'label', U, 'link', None, 80, 13, 1, 2.6, 0, 2, 5, None, []),
    ("Aidells Chicken & Apple Sausage", 'Aidells', 'MFP', U, 'link', None, 180, 12, 3, 12, 0, 0, 2, None, []),
    ('Ground beef 95% lean, raw', '', 'USDA', G, None, None, 137, 21.4, 0, 5, 0, 0, 400, None, []),
    ('Ground beef 80/20, raw', '', 'USDA', G, None, None, 254, 17.2, 0, 20, 0, 2, 230, None, []),
    ('Ground chicken, cooked', '', 'USDA', G, None, None, 189, 23.3, 0, 10.9, 0, 0, 275, None, []),
    ('Parmesan, grated', '', 'USDA', G, 'tbsp', 5, 431, 38, 4, 29, 0, 0, 20, 4, []),
    ("Mayonnaise, light (Hellmann's)", "Hellmann's", 'label', U, 'tbsp', None, 35, 0, 1, 3.5, 0, 0, 2, None, []),
    ('Beans, white or mixed, canned, drained', '', 'USDA', G, None, None, 114, 7.3, 21, 0.3, 4.8, 0, 130, None, []),
    ('Hot dog, beef', '', 'USDA', G, 'frank', 45, 290, 10.4, 4.2, 26, 0, 0, 90, 2, []),
    ('Starbucks Bacon & Gruyere Egg Bites', 'Starbucks', 'label', U, 'pair', None, 300, 19, 9, 20, 0, 0, 1, None, []),
]
# One-offs from 2024-25 that were another version of a food above (whatever
# entry let him log grams); they count toward that food's use.
ONE_OFFS = {
    'Egg, large': 5,                      # Nellie's x3, boiled egg, scrambled eggs
    'Egg white, large': 3,                # large white only, large egg white, boiled white
    'Kirkland Liquid Egg Whites': 3,      # All Whites, Kirkland liquid, egg white 283 g
    'Fage Total 0% Greek Yogurt': 2,
    'Mission Carb Balance Tortilla (soft taco)': 1, 'Mission Carb Balance Burrito Tortilla': 1,
    'Transform Chocolate Shake': 2, 'Psyllium Fiber, Sugar-Free': 1,  # Metamucil orange SF
    'Wonder Whey Unflavored': 1,
    'Chicken breast, cooked (no oil)': 6,  # grilled no oil x2, JLH, brined, Heinen's herb x2
    'Chicken tenderloin, raw (Tyson)': 2, 'Rotisserie chicken breast, skinless': 3,
    'Chicken thigh, cooked, skinless': 2, 'Ground chicken, cooked': 3,
    'Ground turkey 93% lean, cooked': 2, 'Ground beef 92-93% lean, raw': 1,
    'Ground beef 95% lean, raw': 2, 'Ground beef 80/20, raw': 2,
    'Flank steak, raw': 2, 'Prime ribeye, raw': 1, 'Prime NY strip, raw': 2, 'Chuck roast, braised': 2,
    'Pork shoulder, cooked': 1, 'Pork Shoulder - Smoked (No Oil)': 1, 'Pork Shoulder Ragu w/ no vegetables': 1,
    'Bacon, thick cut, cooked': 6, "Bilinski's Chicken Sausage (any flavor)": 5, 'Aidells Chicken & Apple Sausage': 3,
    "Gilbert's Smoked Gouda Chicken Sausage": 1, "Gilbert's Sweet Pepper & Onion Chicken Sausage": 1,
    'Chicken Meatballs - carrots, scallions, panko': 1, 'Hot dog, beef': 6, 'Starbucks Bacon & Gruyere Egg Bites': 3,
    'Deli ham (Hillshire honey, black forest)': 4, 'Roasted turkey breast (deli)': 1,
    'Avocado oil': 1, 'Sesame oil': 1, 'Provolone': 1, 'Mozzarella, part-skim, shredded': 2,
    'Parmesan, grated': 2, "Mayonnaise, light (Hellmann's)": 2,
    'Spring mix': 1, 'Romaine': 2, 'Tomatoes (grape, cherry, regular)': 1, 'Carrots, cooked': 3,
    'Broccoli, steamed': 2, 'Spaghetti squash, cooked': 1, 'Rice, white or jasmine, cooked': 1,
    'Jasmine rice, uncooked': 2, 'Pasta, dry (Barilla etc.)': 4, 'Pasta, cooked': 3, 'Egg noodles, cooked': 1,
    'Beans, white or mixed, canned, drained': 5, 'Raspberries': 2, 'Apple': 3, 'Peanut butter': 1,
    'Wishbone House Italian Dressing': 1, "Salsa, mild chunky (Newman's Own)": 2, 'Ortega Mild Taco Sauce': 1,
    'Panera Chicken Cobb Salad (No Dressing)': 2,
}
assert set(ONE_OFFS) <= {r[0] for r in LIB}, set(ONE_OFFS) - {r[0] for r in LIB}

# He wants one entry per food wherever versions are close: fold these together.
# (kept row, new name, rows folded in, field overrides, extra 2026 ids folded in)
F = dict(zip(['name', 'brand', 'src', 'basis', 'unit', 'unitG', 'kcal', 'p', 'c', 'f', 'fb', 'uses', 'lastQty', 'lastN', 'absorbs'], range(15)))
MERGE = [
    ('Kirkland Liquid Egg Whites', 'Egg whites (liquid or from large eggs)', ['Egg white, large'], {'brand': '', 'unit': 'white', 'unitG': 33, 'kcal': 52, 'lastN': None}, []),
    ('Transform Chocolate Shake', 'Transform shake (chocolate or choc PB)', ['Transform Chocolate Peanut Butter Shake'], {}, []),
    ('Rotisserie Chicken - No Skin - Mixed 62% Light/38% Dark Meat', 'Rotisserie chicken, no skin, light + dark',
     ['Rotisserie Chicken - Skinless - Dark and Light (45% dark/55% light)'], {'brand': '', 'kcal': 165, 'p': 29.7, 'f': 5.8}, []),
    ('Ground beef 92-93% lean, raw', 'Lean ground beef 90-95%, raw', ['Ground beef 90% lean, raw', 'Ground beef 95% lean, raw'], {}, []),
    ('Prime ribeye, raw', 'Prime steak (ribeye, NY strip), raw', ['Prime NY strip, raw'], {'kcal': 313, 'f': 26.5}, []),
    ('Pork Shoulder - Smoked (No Oil)', 'Pork shoulder, smoked or roasted (no oil)', ['Pork shoulder, cooked'], {}, []),
    ("Gilbert's Sweet Pepper & Onion Chicken Sausage", "Gilbert's chicken sausage (sweet pepper, breakfast)", ["Gilbert's Chicken Breakfast Sausage"], {}, []),
    ('Avocado oil', 'Oil (avocado, olive, sesame)', ['Olive oil', 'Sesame oil'], {}, []),
    ('Spring mix', 'Salad greens (spring mix, romaine, lettuce)', ['Romaine'], {'kcal': 18, 'p': 1.5, 'c': 3.4}, []),
    ('Carrots, cooked', 'Carrots', ['Baby carrots, raw'], {}, []),
    ("Salsa, mild chunky (Newman's Own)", 'Salsa or pico de gallo', ['Pico de gallo'], {'brand': ''}, []),
    ('Pasta, cooked', 'Pasta or egg noodles, cooked', ['Egg noodles, cooked'], {}, []),
    ('Rice, white or jasmine, cooked', 'Rice, white or jasmine, cooked', [], {}, ['f28112f7f']),  # Panda Express rice
    ('Sourdough bread', 'Sourdough bread', [], {}, ['f892eb113']),  # his homemade sourdough entry
    ('Turkey Meatballs', 'Turkey Meatballs', [], {}, ['fedc60887']),  # the 0-protein "Meatball" entry
    ("Bilinski's Chicken Sausage (any flavor)", "Lean chicken sausage (Bilinski's, spinach & greens)", [], {'brand': ''}, ['fed9a2b3c']),
    ("Aidells Chicken & Apple Sausage", 'Chicken sausage (Aidells, Amylu)', [], {'brand': ''}, ['fab3a712c', 'f1c5befe2']),
]
rows = {r[0]: list(r) for r in LIB}
_ab = [i for r in LIB for i in r[14]] + [i for m in MERGE for i in m[4]]
assert len(_ab) == len(set(_ab)), 'a 2026 food is folded in twice'
for keep, new, others, over, extra in MERGE:
    r = rows.pop(keep)
    for o in others:
        x = rows.pop(o); r[F['uses']] += x[F['uses']] + ONE_OFFS.pop(o, 0); r[F['absorbs']] = r[F['absorbs']] + x[F['absorbs']]
    r[F['uses']] += ONE_OFFS.pop(keep, 0)
    r[F['absorbs']] = r[F['absorbs']] + extra
    for k, v in over.items(): r[F[k]] = v
    r[0] = new; rows[new] = r
rows['Fun-size candy bar (Snickers, Kit Kat)'] = ['Fun-size candy bar (Snickers, Kit Kat)', '', 'label', U, 'bar', None, 80, 1, 10, 4, 0.4, 0, 2, None, ['f5741222b', 'f9f870afe']]
LIB = [tuple(r) for r in rows.values()]

old = {f['id']: f for f in json.load(open(sys.argv[1], encoding='utf-8'))}
out, absorbed = [], set()
for (name, brand, src, b, unit, unitG, kcal, p, c, f, fb, uses, lq, ln, ab) in LIB:
    fo = {'id': fid(name), 'name': name, 'brand': brand, 'src': src, 'custom': src == 'his', 'basis': b,
          'kcal': kcal, 'p': p, 'c': c, 'f': f, 'fb': fb}
    if b == 'u': fo['unit'] = unit
    elif unit: fo['unit'], fo['unitG'] = unit, unitG
    for i in ab:
        assert i in old, (name, i)
        absorbed.add(i); uses += old[i].get('uses') or 0
    uses += ONE_OFFS.get(name, 0)
    if uses: fo['uses'] = uses
    if lq: fo['lastQty'] = lq
    if ln and b == 'g' and unit: fo['lastN'] = ln
    out.append(fo)
# 2026 foods not merged above stay as they were (fiber unknown).
for i, f in old.items():
    if i not in absorbed:
        out.append({**f, 'src': 'his' if f.get('custom') else 'MFP', 'fb': f.get('fb')})
assert len({f['id'] for f in out}) == len(out)
json.dump(out, sys.stdout, indent=1)
