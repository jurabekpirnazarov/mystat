"""Shaxsiy scoring metodologiyasi (model v1, 2026-12-11).

Barcha vaznlar va chegaralar dastlabki: ko'pi ekspert taxmini, real (shaxssizlantirilgan)
ma'lumotda tekshirilishi va mutaxassis tomonidan tasdiqlanishi kerak.
"""
MODEL_VERSION = "v1"
MIN_CONSUMPTION = 715_000  # minimal iste'mol xarajatlari, so'm/oy (2026)
FLAG_PENALTY, FLAG_PENALTY_MAX = 3.0, 15.0
LETTERS = [(85, "A"), (70, "B"), (55, "C"), (40, "D"), (0, "E")]

FACTORS = [
    {"key": "credit", "label": "Kredit tarixi", "weight": 25, "source": "Kredit byurosi",
     "basis": "Kechikishlar, tarix uzunligi, so'rovlar, mikroqarzlar"},
    {"key": "debt", "label": "Qarz yuki", "weight": 20, "source": "Kredit byurosi, soliq",
     "basis": "Markaziy bank me'yorlari: DSTI 50%, qarz 8 barobar"},
    {"key": "obligations", "label": "Majburiy to'lovlar va ijro", "weight": 15,
     "source": "MIB, soliq, kommunal, jarimalar", "basis": "Ochiq va yopilgan ijro ishlari, qarzlar"},
    {"key": "income", "label": "Daromad yetarliligi", "weight": 10, "source": "Soliq, uy xo'jaligi",
     "basis": "Jon boshiga daromad / minimal iste'mol xarajatlari"},
    {"key": "employment", "label": "Bandlik va daromad barqarorligi", "weight": 15,
     "source": "Mehnat organlari, INPS, soliq", "basis": "Ishlash tartibi, staj, badallar"},
    {"key": "reserves", "label": "Zaxira va mol-mulk", "weight": 10, "source": "Banklar, kadastr",
     "basis": "Jamg'arma, turar joy, ko'chmas mulk"},
    {"key": "dependency", "label": "Qaramlik yuki", "weight": 5, "source": "Uy xo'jaligi",
     "basis": "Bir ishlovchiga daromadsiz a'zolar"},
]

CONTRACTS = {
    "open_full": ("Muddatsiz, to'liq stavka", 100), "open_part": ("Muddatsiz, to'liqsiz", 75),
    "fixed_full": ("Muddatli, to'liq stavka", 65), "fixed_part": ("Muddatli, to'liqsiz", 45),
}
HOUSING = {"own": ("O'z uyi", 100), "mortgage": ("Ipoteka", 60), "relatives": ("Qarindoshlar bilan", 50),
           "rent": ("Ijara", 30)}

# key: (nomi, omil, birlik, chegaralar [(qiymat, ball)] yoki kategoriya lug'ati, asos, manba tizimi, boshqariladimi)
INDICATORS = {
    "max_dpd": ("24 oyda eng uzun kechikish", "credit", "kun", [(0, 100), (7, 85), (30, 55), (60, 30), (90, 0)],
                "Bank amaliyotidagi 30/60/90 kunlik toifalar", "Kredit byurosi", True),
    "late_share": ("Kechikkan to'lovlar ulushi", "credit", "%", [(0, 100), (5, 75), (15, 40), (30, 0)],
                   "Ekspert", "Kredit byurosi", True),
    "overdue_income": ("Muddati o'tgan qarz / oylik daromad", "credit", "x", [(0, 100), (0.25, 50), (1, 0)],
                       "Ekspert", "Kredit byurosi, soliq", True),
    "history_years": ("Kredit tarixi uzunligi", "credit", "yil", [(0, 30), (1, 50), (3, 80), (6, 100)],
                      "Ekspert", "Kredit byurosi", False),
    "inquiries_6m": ("6 oyda kredit so'rovlari", "credit", "ta", [(0, 100), (2, 85), (4, 55), (7, 0)],
                     "Ekspert", "Kredit byurosi", True),
    "micro_share": ("Mikroqarzlar ulushi", "credit", "%", [(0, 100), (50, 60), (100, 25)],
                    "Ekspert", "Kredit byurosi", True),
    "dsti": ("Oylik to'lov / daromad (DSTI)", "debt", "%", [(20, 100), (35, 70), (50, 35), (70, 0)],
             "Markaziy bank me'yori 50%", "Kredit byurosi, soliq", True),
    "debt_income": ("Jami qarz / oylik daromad", "debt", "x", [(1, 100), (3, 75), (5, 50), (8, 20), (12, 0)],
                    "Markaziy bank cheklovi 8 barobar", "Kredit byurosi, soliq", True),
    "open_cases": ("Ochiq ijro ishlari", "obligations", "ta", [(0, 100), (1, 30), (2, 10), (3, 0)],
                   "Ekspert", "MIB", True),
    "enf_income": ("Ijrodagi qarz / oylik daromad", "obligations", "x", [(0, 100), (0.5, 50), (2, 0)],
                   "Ekspert", "MIB, soliq", True),
    "closed_cases_3y": ("3 yilda yopilgan ijro ishlari", "obligations", "ta", [(0, 100), (1, 70), (3, 30)],
                        "Ekspert", "MIB", False),
    "tax_income": ("Soliq qarzi / oylik daromad", "obligations", "x", [(0, 100), (0.2, 50), (1, 0)],
                   "Ekspert", "Soliq organlari", True),
    "utility_months": ("Kommunal qarz", "obligations", "oy", [(0, 100), (1, 80), (3, 30), (6, 0)],
                       "Ekspert", "Elektr, gaz, suv yetkazuvchilar", True),
    "fines": ("To'lanmagan jarimalar", "obligations", "ta", [(0, 100), (2, 70), (5, 20)],
              "Ekspert", "Ma'muriy jarimalar reyestri", True),
    "income_ratio": ("Jon boshiga daromad / minimal iste'mol", "income", "x",
                     [(1, 0), (1.5, 40), (2.5, 75), (4, 100)],
                     "Minimal iste'mol xarajatlari (715 ming so'm, 2026)", "Soliq, uy xo'jaligi", False),
    "members_employed": ("A'zolar bandligi", "income", "%", [(0, 0), (50, 60), (100, 100)],
                         "Ekspert", "Mehnat organlari, uy xo'jaligi", False),
    "tenure_current": ("Joriy ish joyidagi staj", "employment", "yil", [(0, 0), (1, 40), (3, 70), (7, 100)],
                       "Ekspert", "Mehnat organlari", False),
    "tenure_total": ("Umumiy ish staji", "employment", "yil", [(0, 0), (2, 50), (5, 80), (10, 100)],
                     "Ekspert", "Mehnat organlari", False),
    "employers_5y": ("5 yilda ish beruvchilar soni", "employment", "ta", [(1, 100), (2, 85), (3, 60), (5, 20)],
                     "Ekspert", "Mehnat organlari", False),
    "unemployed_36m": ("36 oyda ishsiz oylar", "employment", "oy", [(0, 100), (3, 75), (12, 30), (24, 0)],
                       "Ekspert", "Mehnat organlari", False),
    "contract": ("Shartnoma turi va ish vaqti", "employment", "", {k: v[1] for k, v in CONTRACTS.items()},
                 "Ekspert", "Mehnat organlari", False),
    "contrib_months": ("Badal to'langan oylar (12 oyda)", "employment", "oy", [(0, 0), (6, 50), (12, 100)],
                       "Ekspert", "INPS", True),
    "income_volatility": ("Daromad o'zgaruvchanligi", "employment", "%", [(5, 100), (20, 70), (40, 35), (70, 0)],
                          "Ekspert", "Soliq organlari", False),
    "savings_months": ("Jamg'arma (oylik xarajatga nisbatan)", "reserves", "oy",
                       [(0, 0), (1, 40), (3, 75), (6, 100)], "3–6 oylik zaxira tavsiyasi",
                       "Banklar (rozilik bilan)", True),
    "housing": ("Turar joy", "reserves", "", {k: v[1] for k, v in HOUSING.items()}, "Ekspert", "Kadastr", False),
    "property_count": ("Ko'chmas mulk soni", "reserves", "ta", [(0, 30), (1, 80), (2, 100)], "Ekspert",
                       "Kadastr", False),
    "dependents_per_worker": ("Qaramog'dagilar / ishlovchi", "dependency", "kishi",
                              [(0, 100), (1, 75), (2, 45), (4, 0)], "Ekspert", "Uy xo'jaligi", False),
}

CAPS = [
    ("current_dpd", 90, 54, "Hozir 90 kundan ortiq kechikish bor: ball D dan oshmaydi"),
    ("enf_income", 1, 69, "Ijrodagi qarz bir oylik daromaddan ko'p: ball C dan oshmaydi"),
]

EXCLUDED = ["Jins", "Millat", "Din", "Yashash hududi", "Sog'liq va nogironlik", "Oilaviy holat",
            "Oila soni (o'zi alohida)", "Ijtimoiy yordam olish", "Sudlanganlik", "Ta'lim darajasi",
            "Avtomobil (kabinetda ko'rsatiladi, ballga kirmaydi)",
            "Ish beruvchi sektori: davlat yoki xususiy (ma'lumot sifatida ko'rsatiladi)"]

ADVICE = {
    "max_dpd": "Kreditlar bo'yicha to'lovlarni muddatida qiling; avtoto'lov yoqing.",
    "late_share": "Har oylik to'lov sanasidan 2–3 kun oldin eslatma qo'ying.",
    "overdue_income": "Muddati o'tgan qarzni birinchi navbatda yoping yoki bank bilan qayta tuzing.",
    "inquiries_6m": "Qisqa vaqtda ko'p bankka kredit so'rovi yubormang.",
    "micro_share": "Mikroqarzlarni kamaytiring, ularni arzonroq kredit bilan almashtiring.",
    "dsti": "Oylik to'lovlar daromadning 35% idan oshmasligi uchun yangi qarz olmang.",
    "debt_income": "Jami qarzni kamaytiring: avval eng qimmat qarzni yoping.",
    "open_cases": "MIBdagi ochiq ijro ishini yoping yoki to'lov jadvalini kelishing.",
    "enf_income": "Ijrodagi qarzni bo'lib to'lash bo'yicha MIB bilan kelishing.",
    "tax_income": "Soliq qarzini my.soliq.uz orqali tekshiring va to'lang.",
    "utility_months": "Kommunal qarzlarni yoping; avtoto'lov ulang.",
    "fines": "To'lanmagan jarimalarni to'lang (to'lov tizimlari orqali).",
    "contrib_months": "Pensiya badallari har oy tushayotganini INPS kabinetida tekshiring.",
    "savings_months": "Har oy daromadning 10% ini omonatga qo'ying: 3 oylik zaxira maqsad.",
}

FLAGS = {
    "overdue": "Hozir muddati o'tgan qarz bor", "dpd30": "Hozirgi kechikish 30 kundan ortiq",
    "dpd90": "Hozirgi kechikish 90 kundan ortiq", "inquiries": "Oxirgi 6 oyda 5 va undan ko'p kredit so'rovi",
    "open_case": "MIBda ochiq ijro ishi bor", "alimony": "Aliment bo'yicha ijro ishi bor",
    "tax_debt": "Soliq qarzi bor", "utility": "Kommunal to'lovlar 3 oy va undan ko'p kechikkan",
    "dsti": "Qarz yuki 50% dan yuqori", "debt8": "Qarz oylik daromadning 8 barobaridan ko'p",
    "poverty": "Jon boshiga daromad minimal iste'mol xarajatlaridan past",
    "gap12": "Oxirgi 36 oyda 12 oy va undan ko'p ishsiz davr", "job4": "Oxirgi 5 yilda 4 va undan ko'p ish beruvchi",
}


def letter_for(score):
    if score is None:
        return None
    return next(l for m, l in LETTERS if score >= m)


def public_methodology():
    return {
        "version": MODEL_VERSION, "min_consumption": MIN_CONSUMPTION,
        "letters": [{"min": m, "letter": l} for m, l in LETTERS],
        "flag_penalty": FLAG_PENALTY, "flag_penalty_max": FLAG_PENALTY_MAX,
        "factors": FACTORS,
        "indicators": [{"key": k, "label": v[0], "factor": v[1], "unit": v[2],
                        "thresholds": v[3] if isinstance(v[3], list) else None,
                        "categories": v[3] if isinstance(v[3], dict) else None,
                        "basis": v[4], "source": v[5]} for k, v in INDICATORS.items()],
        "caps": [{"rule": c[3], "max": c[2]} for c in CAPS],
        "flags": list(FLAGS.values()),
        "excluded": EXCLUDED,
        "note": ("Bu ball bank kredit reytingi emas va bank qarori o'rnini bosmaydi. Vaznlar va chegaralar dastlabki "
                 "ekspert taxmini; real ma'lumotda tekshirilishi kerak."),
    }
