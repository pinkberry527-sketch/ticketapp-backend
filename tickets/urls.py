from django.urls import path

from .views import EventTicketListView, OrderCreateView


urlpatterns = [
    path(
        "events/<slug:event_slug>/",
        EventTicketListView.as_view(),
        name="event-ticket-list",
    ),
    path(
        "orders/events/<slug:event_slug>/",
        OrderCreateView.as_view(),
        name="order-create",
    ),
]