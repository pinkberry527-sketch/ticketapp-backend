from rest_framework import serializers
from .models import Event
from tickets.models import TicketType


class TicketTypeSerializer(serializers.ModelSerializer):
    available_quantity = serializers.ReadOnlyField()

    class Meta:
        model = TicketType
        fields = [
            "id",
            "name",
            "description",
            "price",
            "quantity",
            "available_quantity",
            "is_active",
            "sales_start",
            "sales_end",
        ]


class EventSerializer(serializers.ModelSerializer):
    ticket_types = TicketTypeSerializer(many=True, read_only=True)

    organiser_name = serializers.CharField(
        source="organiser.email",
        read_only=True
    )

    class Meta:
        model = Event
        fields = [
            "id",
            "title",
            "slug",
            "description",
            "category",
            "banner_url",
            "venue",
            "address",
            "start_date",
            "end_date",
            "status",
            "organiser_name",
            "ticket_types",
        ]