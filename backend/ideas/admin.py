from django.contrib import admin

from .models import Idea, IdeaReaction


@admin.register(Idea)
class IdeaAdmin(admin.ModelAdmin):
    list_display = ("title", "trip", "author", "category", "status", "created_at")
    list_filter = ("category", "status")
    search_fields = ("title", "address")


@admin.register(IdeaReaction)
class IdeaReactionAdmin(admin.ModelAdmin):
    list_display = ("idea", "user", "value", "created_at")
    list_filter = ("value",)
