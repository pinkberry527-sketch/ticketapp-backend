from rest_framework import generics

from .models import Event
from .serializers import EventSerializer


class EventListView(generics.ListAPIView):
    serializer_class = EventSerializer

    queryset = (
        Event.objects
        .filter(status=Event.Status.PUBLISHED)
        .select_related("organiser")
        .prefetch_related("ticket_types")
    )


class EventDetailView(generics.RetrieveAPIView):
    serializer_class = EventSerializer
    lookup_field = "slug"

    queryset = (
        Event.objects
        .filter(status=Event.Status.PUBLISHED)
        .select_related("organiser")
        .prefetch_related("ticket_types")
    )