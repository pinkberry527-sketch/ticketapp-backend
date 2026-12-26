from django.core.management.base import BaseCommand

from tickets.services import release_expired_reservations


class Command(BaseCommand):
    help = "Release reservations for expired pending orders."

    def handle(self, *args, **options):
        released_count = release_expired_reservations()

        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully released {released_count} expired reservation(s)."
            )
        )