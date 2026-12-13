"""Compatibility score, ported from the prototype: category 25, words 35, color 15, location 15, timing 10."""
import math
import re

from django.conf import settings

from .campus import LOC

STOP = set("a an the with and or of in on at my it its is has i to near one item color colored".split())
SAME = {"flask": "tumbler", "bottle": "tumbler", "aquaflask": "tumbler", "backpack": "bag", "pouch": "bag",
        "tote": "bag", "calc": "calculator", "earbuds": "earphones", "airpods": "earphones",
        "headset": "earphones", "cellphone": "phone", "smartphone": "phone", "hoodie": "jacket",
        "sweater": "jacket", "keychain": "key", "keys": "key", "flashdrive": "usb", "purse": "wallet"}


def word_set(item):
    words = re.findall(r"[a-z0-9]+", f"{item.name} {item.description}".lower())
    return {SAME.get(w, w) for w in words if w not in STOP}


def score(lost, found):
    a, b = word_set(lost), word_set(found)
    word = min(len(a & b) / min(len(a), len(b)) / 0.6, 1) if a and b else 0
    a, b = LOC.get(lost.location), LOC.get(found.location)
    if lost.location == found.location:
        place = 1
    elif a and b:   # distance in pixels on the official map; ~540 px is more than half of the campus length
        place = max(0, 1 - math.hypot(a[0] - b[0], a[1] - b[1]) / 540)
    else:           # an older place name with no spot on the map
        place = 0
    gap_ms = (found.happened_at - lost.happened_at).total_seconds() * 1000
    timing = 0 if gap_ms < -7200000 else max(0, 1 - max(gap_ms, 0) / 86400000 / 7)
    category, color = lost.category == found.category, lost.color == found.color
    total = 25 * category + 35 * word + 15 * color + 15 * place + 10 * timing
    if not category:
        total = min(total, 45)
    reasons = [r for r in [
        category and "Same category", word >= 0.5 and "Similar description", color and "Same color",
        "Same location" if place == 1 else (place >= 0.6 and "Nearby location"),
        timing >= 0.7 and "Timing fits"] if r]
    return int(total + 0.5), reasons


def find_matches(item):
    """Compare a new report with every open report of the other kind; save and email good matches."""
    from .models import Item, Match
    from .notifications import notify_match

    for other in Item.objects.filter(status="open").exclude(kind=item.kind):
        lost, found = (item, other) if item.kind == "lost" else (other, item)
        percent, reasons = score(lost, found)
        if percent >= settings.MATCH_THRESHOLD:
            match, created = Match.objects.get_or_create(lost=lost, found=found,
                                                         defaults={"percent": percent, "reasons": reasons})
            if created:
                notify_match(match)
