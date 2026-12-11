"""Bazadagi ma'lumotdan ballarni hisoblash, saqlash va JSON importi."""
import datetime as dt
import random
from collections import defaultdict

from django.db import transaction

from . import methodology as M
from .engine import compute
from .models import AJCompany, AJFlag, AJIndicator, AJScore

MODES = ("real", "demo")


def _values_for(company):
    out = {}
    for ind in company.indicators.all():
        prev = out.get(ind.key)
        # Bir ko'rsatkichning bir nechta davri bo'lsa, eng yangisi olinadi
        if prev and prev["period"] and ind.period and ind.period <= dt.date.fromisoformat(prev["period"]):
            continue
        out[ind.key] = {"value": ind.value, "source": ind.source_type, "source_url": ind.source_url or None,
                        "period": ind.period.isoformat() if ind.period else None}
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
    companies = list(AJCompany.objects.prefetch_related("indicators", "flags"))
    by_type = defaultdict(list)
    for c in companies:
        by_type[c.company_type].append((c, _values_for(c)))

    written = 0
    for type_key, items in by_type.items():
        for mode in MODES:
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
            AJIndicator.objects.create(
                company=company, key=ik, period=company.data_date, value_num=num, value_text=text,
                source_type=sources.get((c.get("t"), ik), "Real"),
            )
            report["indicators"] += 1
        company.flags.all().delete()
        for fl in c.get("fl") or []:
            AJFlag.objects.create(company=company, text=str(fl[0])[:255], source=(fl[1] if len(fl) > 1 else "R")[:1])
    report["unknown_indicators"] = dict(report["unknown_indicators"])
    report["scores_written"] = recompute_all()
    return report


# ---------------- Simulyatsiya ----------------

SIM_RANGES = {
    "bank": {"car": (9, 25), "equity_assets": (6, 18), "npl": (1, 9), "roa": (0.2, 3), "roe": (3, 25),
             "cost_income": (35, 75), "lcr": (105, 220), "loans_deposits": (70, 140)},
    "insurer": {"solvency": (110, 260), "combined": (80, 112), "loss_ratio": (20, 70), "roe": (-2, 25),
                "reinsurance_share": (5, 60)},
    "nonfin": {"debt_ebit": (0.5, 6), "interest_cover": (0.8, 15), "debt_equity": (0.1, 2.2),
               "net_margin": (-3, 20), "roe": (-2, 25), "current_ratio": (0.7, 2.5), "revenue_growth": (-12, 30),
               "audit": ["ijobiy", "ijobiy", "ijobiy", "shartli", "salbiy"]},
}


def simulate(company, seed=None):
    """Ma'lumoti yo'q kompaniya uchun tasodifiy ko'rsatkichlar bilan hisob. Bazaga yozilmaydi."""
    rnd = random.Random(seed)
    values = {}
    for k, rng in SIM_RANGES[company.company_type].items():
        v = rnd.choice(rng) if isinstance(rng, list) else round(rnd.uniform(*rng), 2)
        values[k] = {"value": v, "source": "Sintetik"}
    result = compute(company.company_type, values, mode="demo")
    result["synthetic"] = True
    return result
