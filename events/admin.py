from django.contrib import admin

from .models import Event


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):

    list_display = [
        "title",
        "organiser",
        "category",
        "venue",
        "start_date",
        "status",
    ]

    list_filter = [
        "status",
        "start_date",
        "category",
    ]

    search_fields = [
        "title",
        "venue",
        "organiser__email",
    ]

    prepopulated_fields = {
        "slug": ("title",)
    }