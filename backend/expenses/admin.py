from django.contrib import admin

from .models import Expense, ExpenseShare, Settlement

admin.site.register(Expense)
admin.site.register(ExpenseShare)
@admin.register(Settlement)
class SettlementAdmin(admin.ModelAdmin):
    list_display = (
        "trip",
        "from_member",
        "to_member",
        "amount",
        "created_at",
    )
    list_filter = ("trip", "created_at")
    ordering = ("-created_at",)
    readonly_fields = ("created_at",)