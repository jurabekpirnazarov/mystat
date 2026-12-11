"""Bazadagi ma'lumotdan ballarni hisoblash, saqlash va JSON importi."""
import datetime as dt
import hashlib
import math
import random
from collections import defaultdict

from django.db import transaction

from . import methodology as M
from .engine import compute
from .models import AJCompany, AJFlag, AJIndicator, AJScore, AJSyntheticIndicator

MODES = ("real", "demo")


def _values_for(company, mode="real"):
    """Real ko'rsatkichlar; demo rejimda yetishmaganlari alohida sintetik jadvaldan qo'shiladi."""
    out = {}
    for ind in company.indicators.all():
        prev = out.get(ind.key)
        # Bir ko'rsatkichning bir nechta davri bo'lsa, eng yangisi olinadi
        if prev and prev["period"] and ind.period and ind.period <= dt.date.fromisoformat(prev["period"]):
            continue
        out[ind.key] = {"value": ind.value, "source": ind.source_type, "source_url": ind.source_url or None,
                        "period": ind.period.isoformat() if ind.period else None, "unit": ind.unit or None,
                        "fetched_at": ind.fetched_at.isoformat() if ind.fetched_at else None}
    if mode == "demo":
        for syn in company.synthetic_indicators.all():
            out.setdefault(syn.key, {"value": syn.value, "source": "Sintetik", "source_url": None, "period": None,
                                     "unit": None, "fetched_at": None, "generator": syn.generator})
    return out


def _peers(companies_values, type_key, mode):
    """`rank` ko'rsatkichlar uchun shu turdagi qiymatlar (rejimga mos manbalar bilan)."""
    peers = defaultdict(list)
    rank_keys = [k for k, s in M.TYPES[type_key]["indicators"].items() if s["kind"] == "rank"]
    for values in companies_values:
        for k in rank_keys:
            item = values.get(k)
            if item and item["value"] is not None and (mode == "demo" or item["source"] != "Sintetik"):
                peers[k].append(float(item["value"]))
    return peers


@transaction.atomic
def recompute_all():
    """Barcha kompaniyalar uchun ikki rejimda ballarni qayta hisoblaydi va tur ichidagi o'rinni qo'yadi."""
    companies = list(AJCompany.objects.prefetch_related("indicators", "flags", "synthetic_indicators"))
    by_type = defaultdict(list)
    for c in companies:
        by_type[c.company_type].append(c)

    written = 0
    for type_key, comps in by_type.items():
        for mode in MODES:
            items = [(c, _values_for(c, mode)) for c in comps]
            # Simulyatsiya va to'qima kompaniyalar real kompaniyalar o'rni va statistikasiga kirmaydi
            peer_pool = [v for c, v in items if not c.is_synthetic or mode == "demo"]
            peers = _peers(peer_pool, type_key, mode)
            results = []
            for c, values in items:
                flags = [(f.text, f.source) for f in c.flags.all()]
                r = compute(type_key, values, peers, flags, mode)
                results.append((c, r))
            ranked = sorted([(c, r) for c, r in results if r["letter"] and (mode == "demo" or not c.is_synthetic)],
                            key=lambda x: -x[1]["score"])
            ranks = {c.pk: i + 1 for i, (c, _) in enumerate(ranked)}
            for c, r in results:
                AJScore.objects.update_or_create(
                    company=c, mode=mode, model_version=M.MODEL_VERSION,
                    defaults=dict(score=r["score"], letter=r["letter"] or "", coverage=r["coverage"],
                                  indicative=r["indicative"], rank_in_type=ranks.get(c.pk),
                                  rated_in_type=len(ranked), details=r),
                )
                written += 1
    return written


# ---------------- JSON importi (hujjat 3.2 formati) ----------------

def _type_key(name):
    n = (name or "").lower()
    if n.startswith("bank"):
        return "bank"
    if "ug'urta" in n or "ugurta" in n or "insur" in n:
        return "insurer"
    return "nonfin"


def _date(s):
    try:
        return dt.date.fromisoformat(s) if s else None
    except ValueError:
        return None


@transaction.atomic
def import_json(data, replace=False):
    """{"asof", "types": {...}, "companies": [...]} -> bazaga. Ballar keyin serverda qayta hisoblanadi.

    `types[*].ind[*].o` — manba turi (Real/Hisoblangan/Sintetik); kompaniya `v` dagi ball e'tiborga olinmaydi.
    """
    asof = _date(data.get("asof"))
    sources = {}
    for tname, t in (data.get("types") or {}).items():
        for ik, meta in (t.get("ind") or {}).items():
            sources[(tname, ik)] = meta.get("o") or "Real"

    if replace:
        AJCompany.objects.filter(is_synthetic=False).delete()

    report = {"companies": 0, "indicators": 0, "unknown_indicators": defaultdict(int), "skipped": []}
    for c in data.get("companies") or []:
        if not c.get("id") or not c.get("n"):
            report["skipped"].append(c.get("id") or "?")
            continue
        tkey = _type_key(c.get("t"))
        company, _ = AJCompany.objects.update_or_create(
            code=c["id"],
            defaults=dict(name=c["n"], company_type=tkey, sector=c.get("s") or "", status=c.get("st") or "",
                          ticker=c.get("k") or "", isin=c.get("m") or "", stir=c.get("stir") or "",
                          data_date=_date(c.get("d")) or asof, is_synthetic=False),
        )
        report["companies"] += 1
        known = M.TYPES[tkey]["indicators"]
        company.indicators.all().delete()
        for ik, val in (c.get("v") or {}).items():
            if ik not in known:
                report["unknown_indicators"][ik] += 1
            raw = val[0] if isinstance(val, (list, tuple)) else val
            num, text = (None, str(raw)) if isinstance(raw, str) else (raw, "")
            src = sources.get((c.get("t"), ik), "Real")
            if src == "Sintetik":  # sintetik qiymat real jadvalga yozilmaydi
                AJSyntheticIndicator.objects.update_or_create(
                    company=company, key=ik, defaults=dict(value_num=num, value_text=text,
                                                           generator="import_json", seed=0))
                continue
            AJIndicator.objects.create(
                company=company, key=ik, period=company.data_date, value_num=num, value_text=text, source_type=src,
            )
            report["indicators"] += 1
        _drop_synthetic_with_real(company)
        company.flags.all().delete()
        for fl in c.get("fl") or []:
            AJFlag.objects.create(company=company, text=str(fl[0])[:255], source=(fl[1] if len(fl) > 1 else "R")[:1])
    report["unknown_indicators"] = dict(report["unknown_indicators"])
    report["scores_written"] = recompute_all()
    return report


def _drop_synthetic_with_real(company):
    """Real qiymati bor ko'rsatkichning sintetik yozuvi o'chiriladi."""
    real_keys = set(company.indicators.values_list("key", flat=True))
    company.synthetic_indicators.filter(key__in=real_keys).delete()


@transaction.atomic
def ingest_snapshot(snap, replace=True):
    """collectors.collect() natijasini bazaga yozadi va ballarni qayta hisoblaydi.

    replace=True: snapshotda yo'q real kompaniyalar o'chiriladi (to'qima kompaniyalarga tegilmaydi).
    """
    codes = set()
    report = {"companies": 0, "indicators": 0, "flags": 0, "by_type": defaultdict(int), "checks": 0}
    for c in snap.get("companies") or []:
        if not c.get("code") or not c.get("name"):
            continue
        codes.add(c["code"])
        meta = {k: c.get(k) for k in ("openinfo_id", "okonx", "region", "listed", "raw", "checks", "report") if c.get(k)}
        company, _ = AJCompany.objects.update_or_create(
            code=c["code"],
            defaults=dict(name=c["name"][:255], company_type=c["type"], sector=(c.get("sector") or "")[:255],
                          status=(c.get("status") or "")[:64], stir=c.get("stir") or "", ticker=c.get("ticker") or "",
                          isin=c.get("isin") or "", data_date=_date(c.get("data_date")), is_synthetic=False, meta=meta),
        )
        company.indicators.all().delete()
        company.flags.all().delete()
        known = M.TYPES[c["type"]]["indicators"]
        for i in c.get("indicators") or []:
            if i["key"] not in known or i.get("value") is None or i.get("source_type") == "Sintetik":
                continue
            v = i["value"]
            num, text = (None, str(v)) if isinstance(v, str) else (float(v), "")
            AJIndicator.objects.create(
                company=company, key=i["key"], period=_date(i.get("period")), value_num=num, value_text=text,
                source_type=i.get("source_type") or "Real", source_url=(i.get("source_url") or "")[:500],
                standard=i.get("standard") or "", unit=i.get("unit") or "", currency="UZS",
                fetched_at=_date(i.get("fetched_at")) or _date(snap.get("asof")),
                check_status="tekshirish kerak" if c.get("checks") else "tasdiqlangan",
            )
            report["indicators"] += 1
        for text, src in c.get("flags") or []:
            AJFlag.objects.create(company=company, text=str(text)[:255], source=(src or "R")[:1])
            report["flags"] += 1
        _drop_synthetic_with_real(company)
        report["companies"] += 1
        report["by_type"][c["type"]] += 1
        report["checks"] += bool(c.get("checks"))
    if replace:
        AJCompany.objects.filter(is_synthetic=False).exclude(code__in=codes).delete()
    report["by_type"] = dict(report["by_type"])
    report["scores_written"] = recompute_all()
    return report


# ---------------- Sintetik ma'lumot (5-bo'lim) ----------------

SYNTH_SEED = 20261211
SYNTH_GENERATOR = "aj_synth v1"
# 5.2: real bank va sug'urtachilarda real manbada topilmagan ustunlar
REAL_GAP_KEYS = {"bank": ["car", "roa", "roe", "cost_income", "lcr"], "insurer": ["solvency", "combined", "roe"]}


def _seed_for(*parts):
    return int(hashlib.sha1("|".join(str(p) for p in parts).encode()).hexdigest()[:12], 16)


def nonfin_sample(rnd):
    """Nomoliyaviy model uchun bitta tasodifiy to'plam (hujjat 5.3 taqsimotlari)."""
    q = rnd.gauss(0, 1)
    return {
        "debt_ebit": round(math.exp(rnd.gauss(0.9 - 0.4 * q, 0.5)), 2),
        "interest_cover": round(math.exp(rnd.gauss(1.6 + 0.5 * q, 0.6)), 2),
        "debt_capital": round(min(95, max(0, rnd.gauss(38 - 8 * q, 14))), 1),
        "net_margin": round(rnd.gauss(7 + 4 * q, 5), 2),
        "roe": round(rnd.gauss(12 + 5 * q, 7), 2),
        "current_ratio": round(math.exp(rnd.gauss(0.3 + 0.15 * q, 0.3)), 2),
        "abs_liq": round(max(0, rnd.gauss(0.12 + 0.05 * q, 0.08)), 3),
        "revenue_growth": round(rnd.gauss(9 + 3 * q, 10), 2),
        "audit": "ijobiy" if rnd.random() < 0.9 else "shartli",
    }


def _sample(type_key, rnd):
    if type_key == "nonfin":
        return nonfin_sample(rnd)
    out = {}
    for k, rng in SIM_RANGES[type_key].items():
        out[k] = rnd.choice(rng) if isinstance(rng, list) else round(rnd.uniform(*rng), 2)
    return out


@transaction.atomic
def generate_real_gaps(seed=SYNTH_SEED):
    """5.2: real bank/sug'urtachilarning real manbada yo'q ustunlariga sintetik qiymat (alohida jadvalga)."""
    n = 0
    for c in AJCompany.objects.filter(is_synthetic=False, company_type__in=REAL_GAP_KEYS.keys()):
        real = set(c.indicators.values_list("key", flat=True))
        c.synthetic_indicators.all().delete()
        s = _seed_for(seed, c.code)
        sample = _sample(c.company_type, random.Random(s))
        for k in REAL_GAP_KEYS[c.company_type]:
            if k in real:
                continue
            v = sample[k]
            AJSyntheticIndicator.objects.create(company=c, key=k, value_num=v, generator=SYNTH_GENERATOR, seed=s)
            n += 1
    recompute_all()
    return n


SYNTH_SECTORS = ["Energetika", "Neft va gaz", "Kon-metallurgiya", "Kimyo", "Qurilish materiallari", "Mashinasozlik",
                 "Yengil sanoat", "Oziq-ovqat", "Qishloq xo'jaligi", "Qurilish", "Savdo", "Transport", "Aloqa",
                 "Xizmatlar", "Ko'chmas mulk"]


@transaction.atomic
def generate_synthetic_panel(seed=SYNTH_SEED, per_sector=6):
    """5.1: to'qima kompaniyalar paneli (15 tarmoq × 6). Real nomlar ishlatilmaydi."""
    AJCompany.objects.filter(is_synthetic=True).delete()
    rnd = random.Random(seed)
    n = 0
    for si, sector in enumerate(SYNTH_SECTORS, 1):
        for i in range(1, per_sector + 1):
            c = AJCompany.objects.create(
                code=f"SYN_{si:02d}_{i:02d}", name=f"SYN_{si:02d}_{i:02d} (to'qima, {sector})", company_type="nonfin",
                sector=sector, status="To'qima (sinov)", is_synthetic=True,
                meta={"generator": SYNTH_GENERATOR, "seed": seed})
            for k, v in nonfin_sample(rnd).items():
                num, text = (None, v) if isinstance(v, str) else (v, "")
                AJSyntheticIndicator.objects.create(company=c, key=k, value_num=num, value_text=text,
                                                    generator=SYNTH_GENERATOR, seed=seed)
            n += 1
    recompute_all()
    return n


def synthetic_overview():
    """GET /synthetic uchun: qaysi ustunlar sintetik, generator tavsifi."""
    from django.db.models import Count
    by_key = (AJSyntheticIndicator.objects.values("company__company_type", "key", "generator")
              .annotate(n=Count("id")).order_by("company__company_type", "key"))
    return {
        "generator": SYNTH_GENERATOR,
        "seed": SYNTH_SEED,
        "panel_companies": AJCompany.objects.filter(is_synthetic=True).count(),
        "real_gap_keys": REAL_GAP_KEYS,
        "columns": [{"type": r["company__company_type"], "key": r["key"], "generator": r["generator"], "count": r["n"]}
                    for r in by_key],
        "nonfin_distributions": {
            "q": "N(0,1) — umumiy sifat omili",
            "debt_ebit": "lognormal(0,9 − 0,4q; 0,5)", "interest_cover": "lognormal(1,6 + 0,5q; 0,6)",
            "debt_capital": "N(38 − 8q; 14), %", "net_margin": "N(7 + 4q; 5), %", "roe": "N(12 + 5q; 7), %",
            "current_ratio": "lognormal(0,3 + 0,15q; 0,3)", "abs_liq": "N(0,12 + 0,05q; 0,08)",
            "revenue_growth": "N(9 + 3q; 10), %", "audit": "90% ijobiy, 10% shartli",
        },
        "rules": [
            "Sintetik qiymatlar real jadvalga yozilmaydi (alohida jadval).",
            "Faqat demo rejimda va simulyatsiyada ishlatiladi; real rejimda ballga kirmaydi.",
            "Demo rejim balli eksport qilinmaydi va tashqi API orqali berilmaydi.",
            "Real qiymat kelishi bilan shu ko'rsatkichning sintetik qiymati o'chiriladi.",
        ],
    }


# ---------------- Simulyatsiya ----------------

SIM_RANGES = {
    "bank": {"car": (9, 25), "equity_assets": (6, 18), "npl": (1, 9), "roa": (0.2, 3), "roe": (3, 25),
             "cost_income": (35, 75), "lcr": (105, 220), "loans_deposits": (70, 140)},
    "insurer": {"solvency": (110, 260), "combined": (80, 112), "loss_ratio": (20, 70), "roe": (-2, 25),
                "reinsurance_share": (5, 60)},
    # nomoliyaviy model uchun nonfin_sample() taqsimotlari ishlatiladi
}


def simulate(company, variant=1):
    """Ma'lumoti yo'q kompaniya uchun tasodifiy ko'rsatkichlar bilan hisob. Bazaga yozilmaydi.

    Urug' = kompaniya kodi + variant raqami: bir variant har doim bir xil natija beradi.
    """
    seed = _seed_for(company.code, variant)
    values = {k: {"value": v, "source": "Sintetik"} for k, v in _sample(company.company_type, random.Random(seed)).items()}
    result = compute(company.company_type, values, mode="demo")
    result["synthetic"] = True
    result["variant"] = variant
    result["seed"] = seed
    return result
