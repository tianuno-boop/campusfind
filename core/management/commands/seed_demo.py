"""Optional: fill the site with the prototype's sample items so you can try it right away."""
from datetime import timedelta
from io import BytesIO

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone
from PIL import Image, ImageDraw

from core.models import Item, ItemPhoto

SAMPLES = [
    ("lost", "Blue tumbler", "Bottle / Tumbler", "Blue", "Blue insulated tumbler with a cat sticker", "Library", 30, ""),
    ("found", "Scientific calculator", "Calculator", "Black", "Black scientific calculator in a hard cover", "Engineering Building", 20, "Initials scratched inside the cover"),
    ("found", "Folding umbrella", "Umbrella", "Red", "Small red folding umbrella", "Canteen", 8, "One bent rib"),
    ("lost", "ID lace with keys", "Keys", "Red", "Red lanyard with two keys", "Gymnasium", 50, ""),
    ("found", "Gray jacket", "Clothing", "Gray", "Gray hooded jacket left on a bench", "Open Grounds", 5, "Name tag sewn on the inside"),
    ("lost", "Black wallet", "Wallet", "Black", "Black leather wallet, folded", "Canteen", 26, ""),
]


def placeholder(text):
    img = Image.new("RGB", (400, 300), "#f3ebe7")
    ImageDraw.Draw(img).text((20, 140), text, fill="#7c0c16")
    buf = BytesIO()
    img.save(buf, "JPEG")
    return buf.getvalue()


class Command(BaseCommand):
    def handle(self, *args, **opts):
        user, _ = User.objects.get_or_create(username="sample@g.batstate-u.edu.ph", defaults={
            "email": "sample@g.batstate-u.edu.ph", "first_name": "Sample Student"})
        for kind, name, cat, color, desc, loc, hours, secret in SAMPLES:
            item = Item.objects.create(kind=kind, name=name, category=cat, color=color, description=desc,
                                       location=loc, secret=secret, reporter=user,
                                       happened_at=timezone.now() - timedelta(hours=hours))
            ItemPhoto.objects.create(item=item, data=placeholder(name))
        self.stdout.write("Sample items added.")
