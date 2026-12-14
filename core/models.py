import random
from datetime import timedelta
from io import BytesIO

from django.conf import settings
from django.db import models
from django.db.models import Exists, OuterRef, Q
from django.urls import reverse
from django.utils import timezone
from PIL import Image, ImageOps


class ItemQuerySet(models.QuerySet):
    def visible(self):
        """Claimed items disappear after CLAIMED_VISIBLE_HOURS."""
        cutoff = timezone.now() - timedelta(hours=settings.CLAIMED_VISIBLE_HOURS)
        return (self.filter(Q(claimed_at__isnull=True) | Q(claimed_at__gte=cutoff))
                .annotate(photo_flag=Exists(ItemPhoto.objects.filter(item=OuterRef("pk")))))


def make_code():
    letters = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
    while True:
        code = "LF-" + "".join(random.choice(letters) for _ in range(6))
        if not Item.objects.filter(code=code).exists():
            return code


def shrink(file):
    """Keep uploads small: max 800px, JPEG."""
    img = ImageOps.exif_transpose(Image.open(file)).convert("RGB")
    img.thumbnail((800, 800))
    buf = BytesIO()
    img.save(buf, "JPEG", quality=80)
    return buf.getvalue()


class Item(models.Model):
    KINDS = [("lost", "Missing"), ("found", "Found")]
    STATUSES = [("open", "Open"), ("claimed", "Claimed")]

    kind = models.CharField(max_length=5, choices=KINDS)
    name = models.CharField(max_length=60)
    category = models.CharField(max_length=40)
    color = models.CharField(max_length=20)
    location = models.CharField(max_length=60)
    happened_at = models.DateTimeField()           # last seen (lost) or found at (found)
    description = models.CharField(max_length=300)
    # No longer used: the private detail was removed from the forms and pages. The column is kept so
    # existing records and the database are untouched (no data is deleted).
    secret = models.CharField(max_length=150, blank=True)
    reporter = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="items")
    code = models.CharField(max_length=12, unique=True, editable=False)
    status = models.CharField(max_length=7, choices=STATUSES, default="open")
    claimed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = ItemQuerySet.as_manager()

    class Meta:
        ordering = ["-happened_at"]

    def __str__(self):
        return f"{self.get_kind_display()}: {self.name} ({self.code})"

    def save(self, *args, **kwargs):
        if not self.code:
            self.code = make_code()
        super().save(*args, **kwargs)

    @property
    def photo_url(self):
        return reverse("photo", args=[self.pk])

    @property
    def has_photo(self):
        """Photos are optional for missing-item reports."""
        flag = getattr(self, "photo_flag", None)
        return flag if flag is not None else ItemPhoto.objects.filter(item_id=self.pk).exists()

    def mark_claimed(self):
        self.status = "claimed"
        self.claimed_at = timezone.now()
        self.save(update_fields=["status", "claimed_at"])


class Match(models.Model):
    lost = models.ForeignKey(Item, on_delete=models.CASCADE, related_name="matches")
    found = models.ForeignKey(Item, on_delete=models.CASCADE, related_name="found_matches")
    percent = models.PositiveSmallIntegerField()
    reasons = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-percent"]
        unique_together = ("lost", "found")

    def __str__(self):
        return f"{self.lost.name} ~ {self.found.name} ({self.percent}%)"


class ItemPhoto(models.Model):
    """The (already shrunk) photo, kept in the database so no file disk is needed."""
    item = models.OneToOneField(Item, on_delete=models.CASCADE, related_name="photo_row")
    data = models.BinaryField()


class FoundNotice(models.Model):
    """Someone pressed "Found it" on a missing-item report; the poster is told by email."""
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name="found_notices")
    finder = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="found_notices")
    message = models.CharField(max_length=300, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        unique_together = ("item", "finder")   # one notice per person per item, so nobody can spam the owner

    def __str__(self):
        return f"{self.finder} found {self.item}"
