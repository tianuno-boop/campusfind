"""Campus data taken from the original LostAndFoundApp prototype (settings.js)."""

CATEGORIES = ["Bag", "Bottle / Tumbler", "Calculator", "Clothing", "Documents / ID", "Electronics",
              "Keys", "School Supplies", "Umbrella", "Wallet", "Other"]
COLORS = ["Black", "White", "Gray", "Silver", "Red", "Orange", "Yellow", "Green", "Blue", "Purple",
          "Pink", "Brown", "Multicolor"]
# The 20 numbered locations shown on the campus map (names as printed in the Master Development Plan legend).
# x, y = where the number sits on core/static/core/campus-map.png (pixels of the 1750 x 1999 image);
# they place the clickable markers on the interactive map and judge how close two locations are when matching.
# Number 11 is the building that houses the OSO Office (the map shows "OSO" and "RETURN HERE" next to it).
MAP_LOCATIONS = [
    (1, "PEDESTRIAN ENTRANCE", 1358, 1757),
    (2, "VEHICULAR ENTRANCE", 1650, 1757),
    (3, "GUARD HOUSE", 1060, 1700),
    (4, "CIT BUILDING", 1450, 1468),
    (5, "AUTOMOTIVE SHOP", 1552, 1402),
    (6, "STUDENT SERVICES CENTER", 1027, 1360),
    (7, "STUDENT CENTER", 1180, 1277),
    (8, "CEAFA BUILDING", 338, 688),
    (9, "STEER HUB BUILDING", 1423, 993),
    (10, "PROPOSED AMPHITHEATRE", 1065, 993),
    (11, "FITNESS DEVELOPMENT CENTER", 1148, 768),
    (12, "ROTC BUILDING", 1568, 742),
    (13, "CICS BUILDING", 1127, 408),
    (14, "STUDENT CENTER", 995, 503),
    (15, "RECTO BUILDING", 850, 122),
    (16, "STUDENT CENTER", 625, 192),
    (17, "UIIT", 272, 312),
    (18, "FOOD INNOVATION", 178, 262),
    (19, "STUDENT CENTER", 395, 312),
    (20, "CAFAD BUILDING", 405, 33),
]
# Stored in the database and shown in forms as e.g. "7. STUDENT CENTER" (the number tells the Student Centers apart).
LOCATIONS = [(f"{n}. {name}", x, y) for n, name, x, y in MAP_LOCATIONS]
LOC = {label: (x, y) for label, x, y in LOCATIONS}
MAP_W, MAP_H = 1750, 1999   # size of campus-map.png in pixels
# Place names used by reports saved before the official map; kept so old records still display.
LEGACY_LOCATIONS = ["Main Gate", "Parking Area", "OSO Office", "Library", "Engineering Building",
                    "Computer Laboratory", "Classroom Building", "Canteen", "Gymnasium", "Open Grounds",
                    # locations 21-29 of the earlier, larger map (not on the current map); old reports still show them
                    "21. MRF", "22. KIST PARK GATE", "23. PROPOSED DESIGN INNOVATION BUILDING", "24. PROPOSED CONVENTION CENTER", "25. PROPOSED TECHNOLOGY HUB", "26. PROPOSED KIST MRF", "27. PROPOSED DATA CENTER AND INFORMATION TECHNOLOGY", "28. PROPOSED KIST HOTEL", "29. PROPOSED KIST WATERPARK"]
ICONS = {"Bag": "🎒", "Bottle / Tumbler": "🥤", "Calculator": "🧮", "Clothing": "🧥",
         "Documents / ID": "🪪", "Electronics": "🎧", "Keys": "🔑", "School Supplies": "📚",
         "Umbrella": "☂️", "Wallet": "👛", "Other": "📦"}
