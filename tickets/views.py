from rest_framework import generics
from django.db import models
from .models import TicketType
from events.models import Event
from events.serializers import TicketTypeSerializer

from django.shortcuts import get_object_or_404
from rest_framework import generics
from rest_framework.response import Response
from rest_framework import status

from .serializers import OrderCreateSerializer


class EventTicketListView(generics.ListAPIView):
    serializer_class = TicketTypeSerializer

    def get_queryset(self):
        event_slug = self.kwargs["event_slug"]

        return TicketType.objects.filter(
            event__slug=event_slug,
            event__status=Event.Status.PUBLISHED,
            is_active=True,
        ).exclude(
            sold_count__gte=models.F("quantity")
        )


class OrderCreateView(generics.GenericAPIView):
    serializer_class = OrderCreateSerializer

    def post(self, request, event_slug):
        event = get_object_or_404(
            Event,
            slug=event_slug,
            status=Event.Status.PUBLISHED
        )

        serializer = self.get_serializer(
            data=request.data,
            context={"event": event}
        )

        serializer.is_valid(raise_exception=True)

        order = serializer.save()

        return Response(
            {
                "message": "Order created successfully.",
                "order_reference": str(order.reference),
                "customer_name": order.customer_name,
                "customer_email": order.customer_email,
                "total_amount": order.total_amount,
                "status": order.status,
            },
            status=status.HTTP_201_CREATED
        )