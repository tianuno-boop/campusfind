"""Campus data taken from the original LostAndFoundApp prototype (settings.js)."""

CATEGORIES = ["Bag", "Bottle / Tumbler", "Calculator", "Clothing", "Documents / ID", "Electronics",
              "Keys", "School Supplies", "Umbrella", "Wallet", "Other"]
COLORS = ["Black", "White", "Gray", "Silver", "Red", "Orange", "Yellow", "Green", "Blue", "Purple",
          "Pink", "Brown", "Multicolor"]
# The 29 numbered locations of the Master Development Plan legend (names exactly as printed there).
# x, y = where the number sits on core/static/core/campus-map.png (pixels of the 877 x 1240 image);
# they place the clickable markers on the interactive map and judge how close two locations are when matching.
MAP_LOCATIONS = [
    (1, "PEDESTRIAN ENTRANCE", 327, 941), (2, "VEHICULAR ENTRANCE", 382, 942), (3, "GUARD HOUSE", 270, 930),
    (4, "CIT BUILDING", 343, 888), (5, "AUTOMOTIVE SHOP", 363, 875), (6, "STUDENT SERVICES CENTER", 264, 868),
    (7, "STUDENT CENTER", 294, 851), (8, "CEAFA BUILDING", 136, 742), (9, "STEER HUB BUILDING", 338, 797),
    (10, "PROPOSED AMPHITHEATRE", 272, 797), (11, "FITNESS DEVELOPMENT CENTER", 287, 757),
    (12, "ROTC BUILDING", 366, 752), (13, "CICS BUILDING", 283, 690), (14, "STUDENT CENTER", 261, 708),
    (15, "RECTO BUILDING", 232, 637), (16, "STUDENT CENTER", 189, 650), (17, "UIIT", 124, 672),
    (18, "FOOD INNOVATION", 106, 663), (19, "STUDENT CENTER", 147, 672), (20, "CAFAD BUILDING", 149, 620),
    (21, "MRF", 184, 574), (22, "KIST PARK GATE", 219, 595), (23, "PROPOSED DESIGN INNOVATION BUILDING", 284, 600),
    (24, "PROPOSED CONVENTION CENTER", 232, 503), (25, "PROPOSED TECHNOLOGY HUB", 366, 499),
    (26, "PROPOSED KIST MRF", 372, 608), (27, "PROPOSED DATA CENTER AND INFORMATION TECHNOLOGY", 328, 379),
    (28, "PROPOSED KIST HOTEL", 211, 379), (29, "PROPOSED KIST WATERPARK", 180, 334),
]
# Stored in the database and shown in forms as e.g. "7. STUDENT CENTER" (the number tells the Student Centers apart).
LOCATIONS = [(f"{n}. {name}", x, y) for n, name, x, y in MAP_LOCATIONS]
LOC = {label: (x, y) for label, x, y in LOCATIONS}
MAP_W, MAP_H = 877, 1240   # size of campus-map.png in pixels
# Place names used by reports saved before the official map; kept so old records still display.
LEGACY_LOCATIONS = ["Main Gate", "Parking Area", "OSO Office", "Library", "Engineering Building",
                    "Computer Laboratory", "Classroom Building", "Canteen", "Gymnasium", "Open Grounds"]
ICONS = {"Bag": "🎒", "Bottle / Tumbler": "🥤", "Calculator": "🧮", "Clothing": "🧥",
         "Documents / ID": "🪪", "Electronics": "🎧", "Keys": "🔑", "School Supplies": "📚",
         "Umbrella": "☂️", "Wallet": "👛", "Other": "📦"}
