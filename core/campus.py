"""Campus data taken from the original LostAndFoundApp prototype (settings.js)."""

CATEGORIES = ["Bag", "Bottle / Tumbler", "Calculator", "Clothing", "Documents / ID", "Electronics",
              "Keys", "School Supplies", "Umbrella", "Wallet", "Other"]
COLORS = ["Black", "White", "Gray", "Silver", "Red", "Orange", "Yellow", "Green", "Blue", "Purple",
          "Pink", "Brown", "Multicolor"]
# The 29 numbered locations of the Master Development Plan legend (names exactly as printed there).
# x, y = where the number sits on core/static/core/campus-map.png (pixels of the 877 x 1240 image);
# they are only used to judge how close two locations are when matching.
MAP_LOCATIONS = [
    (1, "PEDESTRIAN ENTRANCE", 325, 939), (2, "VEHICULAR ENTRANCE", 378, 914), (3, "GUARD HOUSE", 270, 903),
    (4, "CIT BUILDING", 344, 887), (5, "AUTOMOTIVE SHOP", 364, 873), (6, "STUDENT SERVICES CENTER", 262, 860),
    (7, "STUDENT CENTER", 293, 851), (8, "CEAFA BUILDING", 136, 741), (9, "STEER HUB BUILDING", 336, 800),
    (10, "PROPOSED AMPHITHEATRE", 273, 799), (11, "FITNESS DEVELOPMENT CENTER", 286, 757),
    (12, "ROTC BUILDING", 364, 751), (13, "CICS BUILDING", 283, 664), (14, "STUDENT CENTER", 260, 709),
    (15, "RECTO BUILDING", 229, 637), (16, "STUDENT CENTER", 190, 651), (17, "UIIT", 121, 672),
    (18, "FOOD INNOVATION", 105, 662), (19, "STUDENT CENTER", 147, 670), (20, "CAFAD BUILDING", 149, 620),
    (21, "MRF", 184, 574), (22, "KIST PARK GATE", 219, 594), (23, "PROPOSED DESIGN INNOVATION BUILDING", 287, 603),
    (24, "PROPOSED CONVENTION CENTER", 238, 501), (25, "PROPOSED TECHNOLOGY HUB", 338, 497),
    (26, "PROPOSED KIST MRF", 371, 607), (27, "PROPOSED DATA CENTER AND INFORMATION TECHNOLOGY", 326, 382),
    (28, "PROPOSED KIST HOTEL", 200, 378), (29, "PROPOSED KIST WATERPARK", 181, 332),
]
# Stored in the database and shown in forms as e.g. "7. STUDENT CENTER" (the number tells the Student Centers apart).
LOCATIONS = [(f"{n}. {name}", x, y) for n, name, x, y in MAP_LOCATIONS]
LOC = {label: (x, y) for label, x, y in LOCATIONS}
# Place names used by reports saved before the official map; kept so old records still display.
LEGACY_LOCATIONS = ["Main Gate", "Parking Area", "OSO Office", "Library", "Engineering Building",
                    "Computer Laboratory", "Classroom Building", "Canteen", "Gymnasium", "Open Grounds"]
ICONS = {"Bag": "🎒", "Bottle / Tumbler": "🥤", "Calculator": "🧮", "Clothing": "🧥",
         "Documents / ID": "🪪", "Electronics": "🎧", "Keys": "🔑", "School Supplies": "📚",
         "Umbrella": "☂️", "Wallet": "👛", "Other": "📦"}
