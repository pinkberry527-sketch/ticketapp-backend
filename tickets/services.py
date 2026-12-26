from django.db import transaction
from django.utils import timezone

from .models import Order, TicketType


@transaction.atomic
def release_expired_reservations():
    now = timezone.now()

    expired_orders = (
        Order.objects
        .select_for_update()
        .filter(
            status=Order.Status.PENDING,
            expires_at__lte=now,
        )
        .order_by("id")
    )

    released_count = 0

    for order in expired_orders:
        items = list(order.items.all())

        ticket_ids = [item.ticket_type_id for item in items]

        ticket_types = (
            TicketType.objects
            .select_for_update()
            .filter(id__in=ticket_ids)
            .order_by("id")
        )

        ticket_map = {
            ticket.id: ticket for ticket in ticket_types
        }

        for item in items:
            ticket = ticket_map[item.ticket_type_id]

            if ticket.reserved_count < item.quantity:
                raise ValueError(
                    f"Reservation count inconsistency for {ticket.name}."
                )

            ticket.reserved_count -= item.quantity

            ticket.save(update_fields=["reserved_count"])

        order.status = Order.Status.CANCELLED
        order.save(update_fields=["status", "updated_at"])

        released_count += 1

    return released_count