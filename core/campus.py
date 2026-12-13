"""Campus data taken from the original LostAndFoundApp prototype (settings.js)."""

CATEGORIES = ["Bag", "Bottle / Tumbler", "Calculator", "Clothing", "Documents / ID", "Electronics",
              "Keys", "School Supplies", "Umbrella", "Wallet", "Other"]
COLORS = ["Black", "White", "Gray", "Silver", "Red", "Orange", "Yellow", "Green", "Blue", "Purple",
          "Pink", "Brown", "Multicolor"]
# name, x, y  (x/y place each spot on the illustrative campus map, 0-100 by 0-70)
LOCATIONS = [("Main Gate", 11, 60), ("Parking Area", 33, 60), ("OSO Office", 14, 33), ("Library", 33, 14),
             ("Engineering Building", 55, 24), ("Computer Laboratory", 79, 13),
             ("Classroom Building", 80, 37), ("Canteen", 51, 49), ("Gymnasium", 77, 59),
             ("Open Grounds", 36, 37)]
LOC = {name: (x, y) for name, x, y in LOCATIONS}
ICONS = {"Bag": "🎒", "Bottle / Tumbler": "🥤", "Calculator": "🧮", "Clothing": "🧥",
         "Documents / ID": "🪪", "Electronics": "🎧", "Keys": "🔑", "School Supplies": "📚",
         "Umbrella": "☂️", "Wallet": "👛", "Other": "📦"}
