from datetime import timedelta

from django.db import transaction
from django.utils import timezone
from rest_framework import serializers

from .models import TicketType, Order, OrderItem


class OrderItemInputSerializer(serializers.Serializer):
    ticket_type_id = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1)


class OrderCreateSerializer(serializers.Serializer):
    customer_name = serializers.CharField(max_length=150)
    customer_email = serializers.EmailField()
    items = OrderItemInputSerializer(many=True)

    def validate(self, attrs):
        event = self.context["event"]
        items = attrs["items"]

        if not items:
            raise serializers.ValidationError({
                "items": "Your order must contain at least one ticket."
            })

        ticket_ids = [item["ticket_type_id"] for item in items]

        if len(ticket_ids) != len(set(ticket_ids)):
            raise serializers.ValidationError({
                "items": "A ticket type can only appear once in an order."
            })

        tickets = TicketType.objects.filter(
            id__in=ticket_ids,
            event=event,
            is_active=True,
        )

        if tickets.count() != len(ticket_ids):
            raise serializers.ValidationError({
                "items": "One or more ticket types are invalid."
            })

        attrs["ticket_ids"] = ticket_ids

        return attrs

    @transaction.atomic
    def create(self, validated_data):
        event = self.context["event"]
        ticket_ids = validated_data["ticket_ids"]

        # Lock ticket records to prevent simultaneous reservations.
        tickets = TicketType.objects.select_for_update().filter(
            id__in=ticket_ids,
            event=event,
            is_active=True,
        ).order_by("id")

        ticket_map = {
            ticket.id: ticket for ticket in tickets
        }

        if len(ticket_map) != len(ticket_ids):
            raise serializers.ValidationError({
                "items": "One or more ticket types are no longer available."
            })

        now = timezone.now()
        total_amount = 0

        # Check availability while holding the database locks.
        for item in validated_data["items"]:
            ticket = ticket_map[item["ticket_type_id"]]
            quantity = item["quantity"]

            if ticket.available_quantity < quantity:
                raise serializers.ValidationError({
                    "items": f"Not enough {ticket.name} tickets available."
                })

            if ticket.sales_start and now < ticket.sales_start:
                raise serializers.ValidationError({
                    "items": f"Sales for {ticket.name} have not started."
                })

            if ticket.sales_end and now > ticket.sales_end:
                raise serializers.ValidationError({
                    "items": f"Sales for {ticket.name} have ended."
                })

            total_amount += ticket.price * quantity

        # Create the order with a 15-minute reservation period.
        order = Order.objects.create(
            event=event,
            customer_name=validated_data["customer_name"],
            customer_email=validated_data["customer_email"],
            total_amount=total_amount,
            expires_at=now + timedelta(minutes=15),
        )

        # Create order items and reserve the tickets.
        for item in validated_data["items"]:
            ticket = ticket_map[item["ticket_type_id"]]
            quantity = item["quantity"]

            OrderItem.objects.create(
                order=order,
                ticket_type=ticket,
                quantity=quantity,
                unit_price=ticket.price,
                subtotal=ticket.price * quantity,
            )

            ticket.reserved_count += quantity
            ticket.save(update_fields=["reserved_count"])

        return order