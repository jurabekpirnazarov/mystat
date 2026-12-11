"""AJ scoring metodologiyasi (versiyalangan).

Uch tur uchun alohida model: bank (CAMELS tuzilishi), sug'urta (Solvency II yondashuvi),
nomoliyaviy (Moody's scorecard tuzilishi). Vaznlar va chegaralar DASTLABKI: mutaxassis tasdiqlashi kerak.

Ko'rsatkich turi:
  linear   — `lo` va `hi` orasida chiziqli 0–100 (`hi` tomonda 100). lo > hi bo'lsa — "kamroq yaxshi".
  rank     — o'z turi ichida foizli o'rin (miqyos omili uchun).
  category — `levels` lug'atidagi qiymat bo'yicha ball.
`standard` — chegaraning manbasi; standartga tayanmagan chegaralar `expert=True` ("dastlabki ekspert chegarasi").
"""

MODEL_VERSION = "v1"

# Reyting harflari: (quyi chegara, harf)
LETTERS = [(85, "A"), (70, "B"), (55, "C"), (40, "D"), (0, "E")]
MIN_COVERAGE = 0.60          # vazn qamrovi shundan kam bo'lsa harf berilmaydi
FLAG_PENALTY = 3.0           # har bir red flag uchun
FLAG_PENALTY_MAX = 15.0

TYPES = {
    "bank": {
        "label": "Bank",
        "basis": "CAMELS tuzilishi, chegaralar Basel III dan",
        "factors": [
            ("capital", "Kapital", 25, "CAMELS: Capital adequacy"),
            ("assets", "Aktivlar sifati", 25, "CAMELS: Asset quality"),
            ("earnings", "Daromadlilik", 20, "CAMELS: Earnings"),
            ("liquidity", "Likvidlik", 20, "CAMELS: Liquidity"),
            ("scale", "Miqyos", 10, "Aktivlar hajmi bo'yicha o'rin"),
        ],
        "indicators": {
            "car": dict(label="Kapital yetarliligi (CAR), %", factor="capital", kind="linear", lo=8, hi=18,
                        standard="Basel III: minimal 8%, buferlar bilan ~13%"),
            "equity_assets": dict(label="Kapital / aktivlar, %", factor="capital", kind="linear", lo=4, hi=15,
                                  standard="Basel III leverage: minimal 3%", expert=True),
            "npl": dict(label="Muammoli kreditlar ulushi (NPL), %", factor="assets", kind="linear", lo=10, hi=2,
                        standard="Dastlabki ekspert chegarasi", expert=True),
            "roa": dict(label="Aktivlar rentabelligi (ROA), %", factor="earnings", kind="linear", lo=0, hi=2,
                        standard="Dastlabki ekspert chegarasi", expert=True),
            "roe": dict(label="Kapital rentabelligi (ROE), %", factor="earnings", kind="linear", lo=0, hi=20,
                        standard="Dastlabki ekspert chegarasi", expert=True),
            "cost_income": dict(label="Xarajat / daromad, %", factor="earnings", kind="linear", lo=80, hi=40,
                                standard="Dastlabki ekspert chegarasi", expert=True),
            "lcr": dict(label="Likvidlikni qoplash (LCR), %", factor="liquidity", kind="linear", lo=100, hi=150,
                        standard="Basel III: minimal 100%"),
            "loans_deposits": dict(label="Kreditlar / depozitlar, %", factor="liquidity", kind="linear", lo=130, hi=80,
                                   standard="Dastlabki ekspert chegarasi", expert=True),
            "total_assets": dict(label="Aktivlar, mlrd so'm", factor="scale", kind="rank",
                                 standard="O'z turi ichida foizli o'rin"),
        },
    },
    "insurer": {
        "label": "Sug'urta",
        "basis": "Solvency II yondashuvi",
        "factors": [
            ("solvency", "To'lov qobiliyati", 30, "Solvency II: SCR qoplanishi"),
            ("underwriting", "Anderrayting", 30, "Kombinatsiyalangan koeffitsiyent"),
            ("earnings", "Daromadlilik", 20, "ROE"),
            ("scale", "Miqyos", 10, "Mukofotlar hajmi bo'yicha o'rin"),
            ("reinsurance", "Qayta sug'urta", 10, "Qayta sug'urtaga bog'liqlik"),
        ],
        "indicators": {
            "solvency": dict(label="To'lov qobiliyati koeffitsiyenti, %", factor="solvency", kind="linear", lo=100, hi=200,
                             standard="Solvency II: SCR ≥ 100%"),
            "combined": dict(label="Kombinatsiyalangan koeffitsiyent, %", factor="underwriting", kind="linear", lo=110, hi=90,
                             standard="100% dan past — anderrayting foydali", expert=True),
            "loss_ratio": dict(label="To'lovlar / mukofotlar, %", factor="underwriting", kind="linear", lo=80, hi=30,
                               standard="Dastlabki ekspert chegarasi", expert=True),
            "roe": dict(label="Kapital rentabelligi (ROE), %", factor="earnings", kind="linear", lo=0, hi=20,
                        standard="Dastlabki ekspert chegarasi", expert=True),
            "premiums": dict(label="Jami mukofotlar, mlrd so'm", factor="scale", kind="rank",
                             standard="O'z turi ichida foizli o'rin"),
            "reinsurance_share": dict(label="Qayta sug'urtaga berilgan ulush, %", factor="reinsurance", kind="linear",
                                      lo=60, hi=10, standard="Dastlabki ekspert chegarasi", expert=True),
        },
    },
    "nonfin": {
        "label": "Nomoliyaviy",
        "basis": "Moody's scorecard tuzilishi, chegaralar S&P jadvalidan",
        "factors": [
            ("leverage", "Qarz yuki va qoplash", 35, "Moody's: Leverage and coverage"),
            ("profitability", "Rentabellik", 20, "Moody's: Profitability"),
            ("liquidity", "Likvidlik", 15, "Joriy likvidlik"),
            ("growth", "O'sish", 10, "Daromad o'sishi"),
            ("governance", "Boshqaruv va shaffoflik", 20, "Audit xulosasi"),
        ],
        "indicators": {
            "debt_ebit": dict(label="Qarz / operatsion foyda, x", factor="leverage", kind="linear", lo=5, hi=1.5,
                              standard="S&P: <1,5x minimal, >5x yuqori qarz yuki (EBITDA o'rniga operatsion foyda)"),
            "interest_cover": dict(label="Foizlarni qoplash, x", factor="leverage", kind="linear", lo=1, hi=13,
                                   standard="S&P: >13x minimal, <1x yuqori risk"),
            "debt_equity": dict(label="Qarz / kapital, x", factor="leverage", kind="linear", lo=2, hi=0.3,
                                standard="Dastlabki ekspert chegarasi", expert=True),
            "net_margin": dict(label="Sof foyda marjasi, %", factor="profitability", kind="linear", lo=0, hi=15,
                               standard="Dastlabki ekspert chegarasi", expert=True),
            "roe": dict(label="Kapital rentabelligi (ROE), %", factor="profitability", kind="linear", lo=0, hi=20,
                        standard="Dastlabki ekspert chegarasi", expert=True),
            "current_ratio": dict(label="Joriy likvidlik, x", factor="liquidity", kind="linear", lo=0.8, hi=2,
                                  standard="Dastlabki ekspert chegarasi", expert=True),
            "revenue_growth": dict(label="Daromad o'sishi, %", factor="growth", kind="linear", lo=-10, hi=20,
                                   standard="Dastlabki ekspert chegarasi", expert=True),
            "audit": dict(label="Audit xulosasi", factor="governance", kind="category",
                          levels={"ijobiy": 100, "shartli": 50, "salbiy": 0, "rad etilgan": 0},
                          standard="Ijobiy 100, shartli 50, salbiy yoki rad etilgan 0"),
        },
    },
}

# Red flag qoidalari: (tur, ko'rsatkich, shart, matn)
FLAG_RULES = [
    ("bank", "car", lambda v: v < 8, "CAR Basel III minimumidan (8%) past"),
    ("bank", "npl", lambda v: v > 10, "NPL 10% dan yuqori"),
    ("bank", "roa", lambda v: v < 0, "Zarar bilan ishlagan (ROA manfiy)"),
    ("bank", "loans_deposits", lambda v: v > 150, "Kreditlar depozitlardan 1,5 baravar ko'p"),
    ("insurer", "solvency", lambda v: v < 100, "To'lov qobiliyati 100% dan past"),
    ("insurer", "combined", lambda v: v > 110, "Anderrayting zararli (kombinatsiyalangan koeff. > 110%)"),
    ("insurer", "roe", lambda v: v < 0, "Zarar bilan ishlagan"),
    ("nonfin", "debt_equity", lambda v: v < 0, "Manfiy kapital"),
    ("nonfin", "net_margin", lambda v: v < 0, "Zarar bilan ishlagan"),
    ("nonfin", "current_ratio", lambda v: v < 1, "Joriy likvidlik 1 dan past"),
    ("nonfin", "interest_cover", lambda v: v < 1, "Foizlar operatsion foyda bilan qoplanmaydi"),
    ("nonfin", "audit", lambda v: v in ("salbiy", "rad etilgan"), "Audit xulosasi salbiy yoki rad etilgan"),
]


def letter_for(score):
    for threshold, letter in LETTERS:
        if score >= threshold:
            return letter
    return "E"


def public_methodology():
    """API uchun: JSON'ga o'tadigan ko'rinish (lambda'larsiz)."""
    return {
        "version": MODEL_VERSION,
        "letters": [{"min": t, "letter": l} for t, l in LETTERS],
        "min_coverage": MIN_COVERAGE,
        "flag_penalty": FLAG_PENALTY,
        "flag_penalty_max": FLAG_PENALTY_MAX,
        "types": {
            key: {
                "label": t["label"],
                "basis": t["basis"],
                "factors": [{"key": k, "label": lb, "weight": w, "basis": b} for k, lb, w, b in t["factors"]],
                "indicators": {
                    ik: {k: v for k, v in spec.items()} for ik, spec in t["indicators"].items()
                },
                "flags": [text for tt, _, _, text in FLAG_RULES if tt == key],
            }
            for key, t in TYPES.items()
        },
    }
