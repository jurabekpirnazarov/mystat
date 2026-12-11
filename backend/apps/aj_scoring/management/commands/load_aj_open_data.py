"""Oldin yig'ilgan snapshotni (collect_aj_open_data natijasi) internetsiz bazaga yuklaydi.

    python manage.py load_aj_open_data [--snapshot FILE] [--keep]
"""
import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from apps.aj_scoring.services import ingest_snapshot

from .collect_aj_open_data import DEFAULT_SNAPSHOT


class Command(BaseCommand):
    help = "AJ scoring: ochiq ma'lumot snapshotini yuklash"

    def add_arguments(self, parser):
        parser.add_argument("--snapshot", default=str(DEFAULT_SNAPSHOT))
        parser.add_argument("--keep", action="store_true", help="Snapshotda yo'q kompaniyalarni o'chirmaydi")

    def handle(self, *args, **o):
        path = Path(o["snapshot"])
        if not path.exists():
            raise CommandError(f"Fayl topilmadi: {path}")
        report = ingest_snapshot(json.loads(path.read_text(encoding="utf-8")), replace=not o["keep"])
        self.stdout.write(self.style.SUCCESS(str(report)))
