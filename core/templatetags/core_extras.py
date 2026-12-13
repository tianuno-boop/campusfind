from django import template

from core.campus import ICONS

register = template.Library()


@register.filter
def icon(category):
    return ICONS.get(category, "📦")
