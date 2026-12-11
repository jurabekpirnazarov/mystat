"""Hujjatdagi JSON formatini (build_aj.py chiqargan aj.json) yuklaydi va ballarni qayta hisoblaydi.

    python manage.py load_aj_scoring --file aj.json [--replace]
"""
import json

from django.core.management.base import BaseCommand, CommandError

from apps.aj_scoring.services import import_json


class Command(BaseCommand):
    help = "AJ scoring ma'lumotini JSON'dan yuklaydi"

    def add_arguments(self, parser):
        parser.add_argument("--file", required=True)
        parser.add_argument("--replace", action="store_true", help="Avval real (sintetik bo'lmagan) kompaniyalarni o'chiradi")

    def handle(self, *args, **o):
        try:
            with open(o["file"], encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError) as e:
            raise CommandError(f"Faylni o'qib bo'lmadi: {e}")
        r = import_json(data, replace=o["replace"])
        self.stdout.write(self.style.SUCCESS(
            f"Kompaniyalar: {r['companies']}, ko'rsatkichlar: {r['indicators']}, ballar: {r['scores_written']}"))
        if r["unknown_indicators"]:
            self.stdout.write(self.style.WARNING(
                "Metodologiyada yo'q ko'rsatkichlar (saqlandi, ballga kirmaydi): "
                + ", ".join(f"{k}×{v}" for k, v in sorted(r["unknown_indicators"].items()))))
        if r["skipped"]:
            self.stdout.write(self.style.WARNING(f"O'tkazib yuborildi (id yoki nom yo'q): {r['skipped']}"))
