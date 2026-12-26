
from django.contrib import admin
from .models import TicketType, Order, OrderItem, Ticket


@admin.register(TicketType)
class TicketTypeAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "event",
        "price",
        "quantity",
        "reserved_count",
        "sold_count",
        "is_active",
       
    )

    list_filter = ("is_active", "event")

    search_fields = ("name", "event__title")

    readonly_fields = ("sold_count", "created_at", "updated_at")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "reference",
        "customer_name",
        "customer_email",
        "event",
        "total_amount",
        "status",
        "created_at",
        "expires_at",

    )

    list_filter = ("status", "created_at")

    search_fields = (
        "reference",
        "customer_name",
        "customer_email",
        "event__title",
    )

    readonly_fields = (
        "reference",
        "created_at",
        "updated_at",
        "expires_at",
    )


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = (
        "order",
        "ticket_type",
        "quantity",
        "unit_price",
        "subtotal",
    )

    search_fields = (
        "order__customer_email",
        "ticket_type__name",
    )


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = (
        "ticket_number",
        "attendee_name",
        "attendee_email",
        "status",
        "created_at",
    )

    list_filter = ("status", "created_at")

    search_fields = (
        "ticket_number",
        "attendee_name",
        "attendee_email",
    )

    readonly_fields = (
        "ticket_number",
        "qr_code",
        "created_at",
        "checked_in_at",
    )
