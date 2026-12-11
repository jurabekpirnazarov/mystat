"""Ochiq manbalardan (Openinfo, Markaziy bank, NAPP, UZSE) AJ ma'lumotini yig'ib, bazaga yozadi.

    python manage.py collect_aj_open_data [--cache DIR] [--snapshot FILE] [--no-load] [--limit N]

Tarmoq so'rovlari --cache papkasiga yoziladi (xom nusxa, qayta ishga tushirishda qaytadan yuklanmaydi).
Snapshot (JSON) keyin internetsiz yuklanadi: load_aj_open_data.
"""
import json
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from apps.aj_scoring.collectors import collect
from apps.aj_scoring.services import ingest_snapshot

DEFAULT_SNAPSHOT = Path(__file__).resolve().parents[2] / "data" / "aj_open_data.json"


class Command(BaseCommand):
    help = "AJ scoring: ochiq manbalardan ma'lumot yig'ish"

    def add_arguments(self, parser):
        parser.add_argument("--cache", default=str(Path(settings.BASE_DIR) / "logs" / "aj_cache"))
        parser.add_argument("--snapshot", default=str(DEFAULT_SNAPSHOT))
        parser.add_argument("--no-load", action="store_true", help="Faqat snapshot yozadi, bazaga yuklamaydi")
        parser.add_argument("--limit", type=int, default=None, help="Sinov uchun: faqat N ta AJ")
        parser.add_argument("--workers", type=int, default=4)

    def handle(self, *args, **o):
        snap = collect(o["cache"], workers=o["workers"], limit=o["limit"], progress=self.stdout.write)
        path = Path(o["snapshot"])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(snap, ensure_ascii=False, indent=1), encoding="utf-8")
        self.stdout.write(f"Snapshot: {path} ({len(snap['companies'])} kompaniya)")
        if not o["no_load"]:
            self.stdout.write(self.style.SUCCESS(str(ingest_snapshot(snap))))
