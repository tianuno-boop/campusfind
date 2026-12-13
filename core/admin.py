from django.contrib import admin

from .models import Item, Match


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ("name", "kind", "category", "location", "status", "reporter", "code")
    list_filter = ("kind", "status", "category")
    search_fields = ("name", "description", "code", "reporter__username")


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ("lost", "found", "percent", "created_at")
