"""Lokal/dev uchun TO'QIMA AJ kompaniyalar (real nomlar ishlatilmaydi). Faqat demo rejimda ko'rinadi.

    python manage.py seed_aj_demo [--flush]
DEBUG=False bo'lsa faqat SYNTHETIC_DATA=True da ishlaydi.
"""
import datetime as dt
import random

from django.core.management.base import BaseCommand, CommandError

from apps.aj_scoring.models import AJCompany, AJFlag, AJIndicator
from apps.aj_scoring.services import SIM_RANGES, recompute_all
from apps.common.synthetic import synthetic_enabled

# (tur, soni, qaysi ko'rsatkichlar beriladi) — qamrovning turli holatlarini ko'rsatish uchun
PLAN = [
    ("bank", 12, None, "Namuna bank"),
    ("insurer", 8, ["combined", "loss_ratio", "premiums", "reinsurance_share"], "Namuna sug'urta"),  # ~50% qamrov
    ("nonfin", 6, None, "Namuna AJ"),
    ("nonfin", 5, [], "Namuna emitent"),  # ma'lumotsiz: faqat simulyatsiya
]
SECTORS = {"bank": "Bank xizmatlari", "insurer": "Sug'urta", "nonfin": "Sanoat"}


class Command(BaseCommand):
    help = "To'qima AJ scoring kompaniyalari (faqat demo uchun)"

    def add_arguments(self, parser):
        parser.add_argument("--flush", action="store_true", help="Faqat to'qima kompaniyalarni o'chiradi")

    def handle(self, *args, **o):
        if not synthetic_enabled():
            raise CommandError("DEBUG=False: sintetik ma'lumot o'chirilgan (SYNTHETIC_DATA=True kerak)")
        AJCompany.objects.filter(is_synthetic=True).delete()
        if o["flush"]:
            recompute_all()
            self.stdout.write(self.style.SUCCESS("To'qima kompaniyalar o'chirildi"))
            return
        rnd = random.Random(42)
        today = dt.date.today()
        n = 0
        for tkey, count, keys, prefix in PLAN:
            for i in range(1, count + 1):
                n += 1
                c = AJCompany.objects.create(
                    code=f"DEMO-{n:03d}", name=f"{prefix} {i:02d}", company_type=tkey, sector=SECTORS[tkey],
                    status="Namuna (to'qima)", data_date=today, is_synthetic=True)
                ranges = dict(SIM_RANGES[tkey])
                if tkey == "bank":
                    ranges["total_assets"] = (500, 90000)
                if tkey == "insurer":
                    ranges["premiums"] = (20, 1500)
                for k, rng in ranges.items():
                    if keys is not None and k not in keys:
                        continue
                    v = rnd.choice(rng) if isinstance(rng, list) else round(rnd.uniform(*rng), 2)
                    num, text = (None, v) if isinstance(v, str) else (v, "")
                    AJIndicator.objects.create(company=c, key=k, period=today, value_num=num, value_text=text,
                                               source_type="Sintetik")
                if tkey == "bank" and i == 3:
                    AJFlag.objects.create(company=c, text="Auditor xulosasida izoh bor (namuna)", source="S")
        self.stdout.write(self.style.SUCCESS(f"{n} ta to'qima kompaniya, ballar: {recompute_all()}"))
