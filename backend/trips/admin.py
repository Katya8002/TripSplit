from django.contrib import admin

from .models import Trip, TripMember


class TripMemberInline(admin.TabularInline):
    model = TripMember
    extra = 0


@admin.register(Trip)
class TripAdmin(admin.ModelAdmin):
    list_display = ("title", "start_date", "end_date", "reminders_enabled")
    readonly_fields = ("invite_code", "created_at")
    inlines = [TripMemberInline]


@admin.register(TripMember)
class TripMemberAdmin(admin.ModelAdmin):
    list_display = ("trip", "user", "role", "joined_at")
    list_filter = ("role",)