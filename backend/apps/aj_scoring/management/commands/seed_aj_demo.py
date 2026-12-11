"""Sintetik ma'lumot (hujjat 5-bo'lim). Real jadvallarga tegmaydi, faqat demo rejimda ko'rinadi.

    python manage.py seed_aj_demo            # 5.1 to'qima panel (15 tarmoq × 6) + 5.2 real bank/sug'urta bo'shliqlari
    python manage.py seed_aj_demo --flush    # barcha sintetik ma'lumotni o'chiradi
DEBUG=False bo'lsa faqat SYNTHETIC_DATA=True da ishlaydi.
"""
from django.core.management.base import BaseCommand, CommandError

from apps.aj_scoring.models import AJCompany, AJSyntheticIndicator
from apps.aj_scoring.services import SYNTH_SEED, generate_real_gaps, generate_synthetic_panel, recompute_all
from apps.common.synthetic import synthetic_enabled


class Command(BaseCommand):
    help = "AJ scoring sintetik ma'lumoti: to'qima panel va real kompaniyalar bo'shliqlari (faqat demo)"

    def add_arguments(self, parser):
        parser.add_argument("--flush", action="store_true", help="Sintetik ma'lumotni o'chiradi")
        parser.add_argument("--seed", type=int, default=SYNTH_SEED)
        parser.add_argument("--no-gaps", action="store_true", help="Real bank/sug'urtachilarga sintetik ustun qo'shmaydi")

    def handle(self, *args, **o):
        if not synthetic_enabled():
            raise CommandError("DEBUG=False: sintetik ma'lumot o'chirilgan (SYNTHETIC_DATA=True kerak)")
        if o["flush"]:
            AJCompany.objects.filter(is_synthetic=True).delete()
            AJSyntheticIndicator.objects.all().delete()
            recompute_all()
            self.stdout.write(self.style.SUCCESS("Sintetik ma'lumot o'chirildi"))
            return
        n = generate_synthetic_panel(seed=o["seed"])
        g = 0 if o["no_gaps"] else generate_real_gaps(seed=o["seed"])
        self.stdout.write(self.style.SUCCESS(f"To'qima panel: {n} kompaniya; real kompaniyalar bo'shliqlari: {g} qiymat"))
