from django.core.management.base import BaseCommand

from apps.aj_scoring.services import recompute_all


class Command(BaseCommand):
    help = "AJ scoring ballarini joriy metodologiya bilan qayta hisoblaydi"

    def handle(self, *args, **o):
        self.stdout.write(self.style.SUCCESS(f"Yozilgan ballar: {recompute_all()}"))
