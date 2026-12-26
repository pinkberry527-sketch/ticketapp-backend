from django.conf import settings
from django.db import models


class Event(models.Model):

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        PUBLISHED = "PUBLISHED", "Published"
        COMPLETED = "COMPLETED", "Completed"
        CANCELLED = "CANCELLED", "Cancelled"

    class Category(models.TextChoices):
        MUSIC = "MUSIC", "Music"
        BUSINESS = "BUSINESS", "Business"
        TECHNOLOGY = "TECHNOLOGY", "Technology"
        EDUCATION = "EDUCATION", "Education"
        SPORTS = "SPORTS", "Sports"
        ENTERTAINMENT = "ENTERTAINMENT", "Entertainment"
        RELIGION = "RELIGION", "Religion"
        GENERAL = "GENERAL", "General"

    organiser = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="events"
    )

    title = models.CharField(max_length=200)

    slug = models.SlugField(unique=True, max_length=220)

    description = models.TextField()

    category = models.CharField(
        max_length=30,
        choices=Category.choices,
        blank=True,
        default=""
    )

    banner_url = models.URLField(blank=True, null=True)

    venue = models.CharField(max_length=255)

    address = models.TextField(blank=True)

    start_date = models.DateTimeField()

    end_date = models.DateTimeField()

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title