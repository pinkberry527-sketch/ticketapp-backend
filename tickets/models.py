
import uuid
import qrcode

from io import BytesIO

from django.db import models
from django.core.files.base import ContentFile
from django.conf import settings

from events.models import Event


class TicketType(models.Model):
    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name="ticket_types"
    )

    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    # Prices are stored in kobo
    price = models.PositiveBigIntegerField()
    quantity = models.PositiveIntegerField()

    sold_count = models.PositiveIntegerField(default=0)
    reserved_count = models.PositiveIntegerField(default=0)

    is_active = models.BooleanField(default=True)

    sales_start = models.DateTimeField(null=True, blank=True)
    sales_end = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["price"]
        constraints = [
            models.UniqueConstraint(
                fields=["event", "name"],
                name="unique_ticket_name_per_event"
            )
        ]

    def __str__(self):
        return f"{self.name} - {self.event.title}"

    @property
    def available_quantity(self):
        return self.quantity - self.sold_count - self.reserved_count


class Order(models.Model):

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        PAID = "PAID", "Paid"
        FAILED = "FAILED", "Failed"
        CANCELLED = "CANCELLED", "Cancelled"

    reference = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    event = models.ForeignKey(
        Event,
        on_delete=models.PROTECT,
        related_name="orders"
    )

    customer_name = models.CharField(max_length=150)
    customer_email = models.EmailField()

    total_amount = models.PositiveBigIntegerField(
        help_text="Amount stored in kobo"
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Order {self.reference} - {self.customer_email}"


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items"
    )

    ticket_type = models.ForeignKey(
        TicketType,
        on_delete=models.PROTECT,
        related_name="order_items"
    )

    quantity = models.PositiveIntegerField()

    unit_price = models.PositiveBigIntegerField(
        help_text="Ticket price at the time of purchase, stored in kobo"
    )

    subtotal = models.PositiveBigIntegerField(
        help_text="Quantity multiplied by unit price, stored in kobo"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.quantity} x {self.ticket_type.name}"


class Ticket(models.Model):

    class Status(models.TextChoices):
        VALID = "VALID", "Valid"
        USED = "USED", "Used"
        CANCELLED = "CANCELLED", "Cancelled"

    ticket_number = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    order_item = models.ForeignKey(
        OrderItem,
        on_delete=models.PROTECT,
        related_name="tickets"
    )

    attendee_name = models.CharField(max_length=150)
    attendee_email = models.EmailField()

    qr_code = models.ImageField(
        upload_to="ticket_qr_codes/",
        blank=True,
        null=True
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.VALID
    )

    checked_in_at = models.DateTimeField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Ticket {self.ticket_number}"

    def generate_qr_code(self):
        qr_data = str(self.ticket_number)

        qr = qrcode.make(qr_data)

        buffer = BytesIO()
        qr.save(buffer, format="PNG")

        self.qr_code.save(
            f"{self.ticket_number}.png",
            ContentFile(buffer.getvalue()),
            save=False
        )
