"""To'qima uy xo'jaliklari va shaxslar generatori (faqat prototip).

Barcha odamlar va qiymatlar tasodifiy, real odamga mos kelmaydi. Urug'lar qat'iy:
uy xo'jaligi qatlami 20261211, shaxs qatlami 20261212. Real ma'lumot ulanganda bu modul o'chiriladi;
sintetik va real yozuvlar bir jadvalda saqlanmaydi.
"""
import math
import random
from datetime import date
from functools import lru_cache

from . import methodology as M
from .engine import compute, work_pattern

HH_SEED, PERSON_SEED, N_HOUSEHOLDS = 20261211, 20261212, 300
ASOF = "2026-12-11"
REGIONS = ["Toshkent shahri", "Toshkent viloyati", "Samarqand", "Farg'ona", "Andijon", "Namangan", "Qashqadaryo",
           "Surxondaryo", "Buxoro", "Xorazm", "Navoiy", "Jizzax", "Sirdaryo", "Qoraqalpog'iston Respublikasi"]
INDUSTRIES = [("Ta'lim", "Davlat sektori", 5200), ("Sog'liqni saqlash", "Davlat sektori", 5600),
              ("Davlat boshqaruvi", "Davlat sektori", 7200), ("Energetika", "Davlat sektori", 8000),
              ("Savdo", "Xususiy sektor", 5000), ("Qurilish", "Xususiy sektor", 6200),
              ("Sanoat", "Xususiy sektor", 6500), ("Qishloq xo'jaligi", "Xususiy sektor", 3600),
              ("Transport", "Xususiy sektor", 5800), ("IT va aloqa", "Xususiy sektor", 11000),
              ("Moliya", "Xususiy sektor", 9500), ("Xizmatlar", "Xususiy sektor", 4300)]
PENSION = 1900  # ming so'm
DEMO_LOGINS = [("AA0000001", "1958-04-18", "A"), ("AA0000002", "1971-05-26", "B"), ("AA0000003", "1959-04-05", "C"),
               ("AA0000004", "1986-11-09", "D"), ("AA0000005", "1989-04-26", "E"), ("AA0000006", "1959-07-18", "E")]


def _clip(x, lo, hi):
    return max(lo, min(hi, x))


def _poisson(r, lam):
    lam = max(lam, 0.0)
    L, k, p = math.exp(-lam), 0, 1.0
    while True:
        p *= r.random()
        if p <= L:
            return k
        k += 1


def _members(r, head_age=None):
    urban = r.random() < 0.51
    age = head_age if head_age is not None else r.randint(24, 72)
    mem = [["Oila boshlig'i", age]]
    if r.random() < 0.85:
        mem.append(["Turmush o'rtog'i", _clip(age + r.randint(-6, 3), 20, 80)])
    for _ in range(r.choice([0, 1, 1, 2, 2, 3, 3, 4] if not urban else [0, 1, 1, 2, 2, 3])):
        if age < 22:
            break
        mem.append(["Farzandi", _clip(age - r.randint(20, 34) + r.randint(0, 6), 0, 40)])
    if r.random() < 0.18:
        mem.append(["Ota-onasi", _clip(age + r.randint(22, 30), 55, 92)])
    out = []
    for role, a in mem:
        if a < 7:
            status, ind, inc = "Bola", None, 0
        elif a < 18:
            status, ind, inc = "O'quvchi", None, 0
        elif a >= 62 or (a >= 57 and r.random() < 0.6):
            status, ind, inc = "Pensioner", None, round(PENSION * r.uniform(0.8, 1.5))
        elif a < 23 and r.random() < 0.5:
            status, ind, inc = "Talaba", None, 0
        else:
            p_work = 0.9 if role == "Oila boshlig'i" else 0.55
            if r.random() < p_work:
                ind = r.choice(INDUSTRIES)
                mult = 1.25 if urban else 0.8
                inc = round(ind[2] * mult * math.exp(r.gauss(0, 0.45)))
                status = "Ishlaydi"
            else:
                status, ind, inc = ("Ishsiz" if r.random() < 0.4 else "Uy bekasi/xo'jalik"), None, 0
        out.append({"role": role, "age": a, "status": status, "sector": ind[1] if ind else None,
                    "industry": ind[0] if ind else None, "income": inc})
    return urban, out


def _person_facts(r, members, urban):
    workers = [m for m in members if m["status"] == "Ishlaydi"]
    earners = workers or [m for m in members if m["income"] > 0] or members
    main = max(earners, key=lambda m: m["income"])
    hh_income = sum(m["income"] for m in members)
    inc = max(main["income"], 1) * 1000  # so'm/oy
    size = len(members)
    d = r.gauss(0, 1) + 0.35 * math.log(max(hh_income, 300) / size / 1500)
    f = {"employed": main["status"] == "Ishlaydi", "income_month": inc, "hh_income": hh_income * 1000}
    # kredit tarixi
    f["has_credit"] = r.random() < (0.78 if main["age"] >= 23 else 0.4)
    if f["has_credit"]:
        f["history_years"] = round(_clip(r.uniform(0.3, 14), 0.3, max(main["age"] - 18, 0.5)), 1)
        active = r.choice([0, 1, 1, 1, 2, 2, 3])
        f["active_loans"], f["closed_loans"] = active, _poisson(r, f["history_years"] / 3)
        f["dsti"] = round(_clip(r.gauss(27 - 9 * d, 12), 3, 95), 1) if active else 0.0
        f["monthly_payment"] = round(inc * f["dsti"] / 100)
        f["debt_income"] = round(f["dsti"] / 100 * r.uniform(6, 26), 2) if active else 0.0
        bad = r.random() < 1 / (1 + math.exp(2.2 + 1.6 * d))
        f["max_dpd"] = int(_clip(r.expovariate(1 / (70 if bad else 4)) if r.random() < 0.6 or bad else 0, 0, 240))
        f["current_dpd"] = int(f["max_dpd"] * r.uniform(0.3, 1)) if bad and r.random() < 0.55 and active else 0
        f["overdue_amount"] = round(f["monthly_payment"] * max(1, f["current_dpd"] // 30)) if f["current_dpd"] else 0
        f["overdue_income"] = round(f["overdue_amount"] / inc, 2)
        f["late_share"] = round(_clip(r.expovariate(1 / (14 if bad else 2)), 0, 60), 1) if f["max_dpd"] else 0.0
        f["inquiries_6m"] = _poisson(r, _clip(1.3 - 0.8 * d, 0.2, 6))
        f["micro_share"] = round(r.uniform(10, 100), 0) if r.random() < _clip(0.25 - 0.12 * d, 0.03, 0.7) else 0.0
    else:
        f.update({"dsti": 0.0, "debt_income": 0.0, "current_dpd": 0, "overdue_amount": 0, "active_loans": 0,
                  "monthly_payment": 0})
    # majburiy ijro, soliq, kommunal, jarimalar
    f["open_cases"] = _poisson(r, math.exp(-3.4 - 1.2 * d))
    f["alimony_case"] = bool(f["open_cases"] and r.random() < 0.15)
    f["enf_amount"] = round(inc * r.uniform(0.2, 3)) if f["open_cases"] else 0
    f["enf_income"] = round(f["enf_amount"] / inc, 2)
    f["closed_cases_3y"] = _poisson(r, math.exp(-1.8 - 0.8 * d))
    f["tax_debt"] = round(inc * r.uniform(0.05, 1.2)) if r.random() < _clip(0.06 - 0.05 * d, 0.01, 0.3) else 0
    f["tax_income"] = round(f["tax_debt"] / inc, 2)
    f["utility_months"] = _poisson(r, _clip(0.35 - 0.45 * d, 0.03, 4))
    f["fines"] = _poisson(r, _clip(0.45 - 0.35 * d, 0.05, 3))
    # bandlik (asosiy daromad topuvchi)
    age = main["age"]
    total = round(_clip(r.uniform(0.3, 1.0) * (age - 19), 0, 45), 1) if age > 19 else 0.0
    if f["employed"]:
        emp5 = int(_clip(round(r.expovariate(1 / _clip(1.2 - 0.5 * d, 0.3, 3))) + 1, 1, 7))
        gap = int(_clip(r.expovariate(1 / _clip(2 - 2 * d, 0.3, 12)) if r.random() < 0.4 else 0, 0, 30))
        f.update({"tenure_total": total, "tenure_current": round(_clip(total * r.uniform(0.1, 1) / emp5 * 1.5, 0.1, total or 0.1), 1),
                  "employers_5y": emp5, "unemployed_36m": gap,
                  "contract": r.choices(list(M.CONTRACTS), weights=[60 + 10 * d, 10, 20, 10])[0],
                  "contrib_months": int(_clip(12 - _poisson(r, _clip(0.6 - 0.6 * d, 0.05, 6)) - gap // 3, 0, 12)),
                  "income_volatility": round(_clip(r.gauss(15 - 5 * d, 10), 2, 90), 1),
                  "employer_sector": main["sector"], "employer_industry": main["industry"]})
    else:
        f.update({"tenure_total": total, "tenure_current": None, "employers_5y": None,
                  "unemployed_36m": int(r.uniform(6, 36)) if main["status"] != "Pensioner" else None,
                  "contract": None, "contrib_months": None, "income_volatility": None})
    # zaxira va mol-mulk
    f["savings_months"] = round(_clip(math.exp(r.gauss(0.2 + 0.6 * d, 0.9)) - 1, 0, 24), 1)
    f["housing"] = r.choices(list(M.HOUSING), weights=[55 if not urban else 45, 10 if urban else 3, 25, 12 if urban else 3])[0]
    f["property_count"] = (1 if f["housing"] in ("own", "mortgage") else 0) + (1 if r.random() < _clip(0.15 + 0.1 * d, 0.02, 0.5) else 0)
    f["car"] = r.random() < _clip(0.35 + 0.15 * d, 0.05, 0.8)
    # uy xo'jaligi
    f["income_ratio"] = round(hh_income * 1000 / size / M.MIN_CONSUMPTION, 2)
    working_age = [m for m in members if 18 <= m["age"] < 62 and m["status"] not in ("Talaba",)]
    f["members_employed"] = round(100 * sum(m["status"] == "Ishlaydi" for m in working_age) / len(working_age), 0) if working_age else None
    no_income = sum(1 for m in members if m["income"] == 0)
    f["dependents_per_worker"] = round(no_income / len(workers), 2) if workers else 4.0
    return main, f


def _blocks(f, main):
    m = lambda v: None if v is None else round(v / 1000)  # ming so'm
    return [
        {"t": "Kredit tarixi", "src": "Kredit byurosi", "rows": [
            ["Kredit tarixi", "bor" if f["has_credit"] else "yo'q (omil tashlab ketiladi)"],
            ["Faol kreditlar", f.get("active_loans", 0)], ["Yopilgan kreditlar", f.get("closed_loans", 0)],
            ["Oylik to'lov, ming so'm", m(f.get("monthly_payment"))],
            ["Hozirgi kechikish, kun", f.get("current_dpd", 0)], ["24 oyda eng uzun kechikish, kun", f.get("max_dpd")],
            ["6 oyda so'rovlar", f.get("inquiries_6m")]]},
        {"t": "Majburiy ijro", "src": "Majburiy ijro byurosi (MIB)", "rows": [
            ["Ochiq ijro ishlari", f["open_cases"]], ["Shundan aliment", "ha" if f["alimony_case"] else "yo'q"],
            ["Ijrodagi qarz, ming so'm", m(f["enf_amount"])], ["3 yilda yopilgan ishlar", f["closed_cases_3y"]]]},
        {"t": "Soliq, kommunal, jarimalar", "src": "Soliq organlari; elektr, gaz, suv; jarimalar reyestri", "rows": [
            ["Soliq qarzi, ming so'm", m(f["tax_debt"])], ["Kommunal qarz, oy", f["utility_months"]],
            ["To'lanmagan jarimalar", f["fines"]]]},
        {"t": "Daromad va bandlik", "src": "Soliq organlari, mehnat organlari, INPS", "rows": [
            ["Oylik daromad, ming so'm", m(f["income_month"])],
            ["Ish beruvchi sektori", f.get("employer_sector") or "—"], ["Soha", f.get("employer_industry") or "—"],
            ["Ishlash tartibi", work_pattern(f)], ["Joriy ish joyidagi staj, yil", f.get("tenure_current")],
            ["Umumiy staj, yil", f.get("tenure_total")], ["Badal to'langan oylar (12 oyda)", f.get("contrib_months")]]},
        {"t": "Mol-mulk va jamg'arma", "src": "Kadastr, transport reyestri, banklar (rozilik bilan)", "rows": [
            ["Turar joy", M.HOUSING[f["housing"]][0]], ["Ko'chmas mulk soni", f["property_count"]],
            ["Avtomobil (ballga kirmaydi)", "bor" if f["car"] else "yo'q"],
            ["Jamg'arma, oylik xarajatga nisbatan", f["savings_months"]]]},
    ]


def _person(code, r_hh, r_p, head_age=None):
    urban, members = _members(r_hh, head_age)
    region = r_hh.choice(REGIONS[:1] if urban and r_hh.random() < 0.15 else REGIONS)
    main, f = _person_facts(r_p, members, urban)
    card = compute(f)
    size = len(members)
    return {
        "id": code, "type": "Shahar" if urban else "Qishloq", "region": region, "data_date": ASOF,
        "score": card["score"], "letter": card["letter"], "coverage": card["coverage"],
        "per_capita": round(f["hh_income"] / size / 1000), "income_ratio": f["income_ratio"],
        "has_credit": f["has_credit"], "open_cases": f["open_cases"], "capped": bool(card["cap"]),
        "main_role": main["role"], "main_age": main["age"], "work_pattern": work_pattern(f),
        "household": [["Oila a'zolari", size], ["Ishlovchilar", sum(m["status"] == "Ishlaydi" for m in members)],
                      ["Uy xo'jaligi daromadi, ming so'm/oy", round(f["hh_income"] / 1000)],
                      ["Jon boshiga daromad, ming so'm/oy", round(f["hh_income"] / size / 1000)],
                      ["Minimal iste'molga nisbati", f["income_ratio"]],
                      ["Turi", "Shahar" if urban else "Qishloq"], ["Hudud (ballga kirmaydi)", region]],
        "members": members, "blocks": _blocks(f, main), "card": card, "synthetic": True,
    }


@lru_cache(maxsize=1)
def sample():
    """300 ta to'qima uy xo'jaligi (asosiy daromad topuvchi bo'yicha)."""
    r_hh, r_p = random.Random(HH_SEED), random.Random(PERSON_SEED)
    people = [_person(f"SH-{i:04d}", r_hh, r_p) for i in range(1, N_HOUSEHOLDS + 1)]
    for t in ("Shahar", "Qishloq"):
        peers = sorted((p for p in people if p["type"] == t and p["score"] is not None), key=lambda p: -p["score"])
        for i, p in enumerate(peers, 1):
            p["rank"], p["rank_of"] = i, len(peers)
    return people


@lru_cache(maxsize=1)
def cabinet_people():
    """Kabinet uchun 6 ta to'qima shaxs: har biri jadvaldagi reytingga mos keladi."""
    r = random.Random(PERSON_SEED)
    out = {}
    for n, (passport, birth, target) in enumerate(DEMO_LOGINS, 1):
        b = date.fromisoformat(birth)
        age = 2026 - b.year - ((12, 11) < (b.month, b.day))
        for attempt in range(5000):
            p = _person(f"KB-{n:04d}", random.Random(r.random()), random.Random(r.random()), head_age=age)
            if p["letter"] == target and p["main_role"] == "Oila boshlig'i":
                break
        p["birth_date"], p["age"] = birth, age
        out[passport] = p
    return out
