from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):

    list_display = (
        "reference",
        "order",
        "amount",
        "currency",
        "provider",
        "status",
        "created_at",
    )

    list_filter = ("status", "provider", "created_at")

    search_fields = (
        "reference",
        "order__customer_email",
    )

    readonly_fields = (
        "reference",
        "created_at",
        "updated_at",
        "paid_at",
    )