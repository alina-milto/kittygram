"""Admin site settings for cats and achievements."""
from django.contrib import admin

from .models import Achievement, AchievementCat, Cat


class AchievementCatInline(admin.TabularInline):
    """Show a cat's achievements on the cat page."""

    model = AchievementCat
    extra = 1


@admin.register(Cat)
class CatAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'color', 'birth_year', 'owner')
    list_filter = ('color',)
    search_fields = ('name', 'owner__username')
    list_select_related = ('owner',)
    inlines = (AchievementCatInline,)


@admin.register(Achievement)
class AchievementAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)
