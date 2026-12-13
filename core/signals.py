from django.db.models.signals import post_save
from django.dispatch import receiver

from .matching import find_matches
from .models import Item


@receiver(post_save, sender=Item)
def item_saved(sender, instance, created, **kwargs):
    if created:
        find_matches(instance)
