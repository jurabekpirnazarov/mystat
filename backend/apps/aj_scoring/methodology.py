"""AJ scoring metodologiyasi (versiyalangan).

Uch tur uchun alohida model: bank (CAMELS tuzilishi), sug'urta (Solvency II yondashuvi),
nomoliyaviy (Moody's scorecard tuzilishi). Vaznlar va chegaralar DASTLABKI: mutaxassis tasdiqlashi kerak.

Ko'rsatkich turi:
  linear   — `lo` va `hi` orasida chiziqli 0–100 (`hi` tomonda 100). lo > hi bo'lsa — "kamroq yaxshi".
             `points` berilsa — [(qiymat, ball), ...] nuqtalar orasida chiziqli (S&P jadvali kabi pog'onali chegara).
  rank     — o'z turi ichida foizli o'rin (miqyos omili uchun).
  category — `levels` lug'atidagi qiymat bo'yicha ball.
`standard` — chegaraning manbasi; standartga tayanmagan chegaralar `expert=True` ("dastlabki ekspert chegarasi").
"""

MODEL_VERSION = "v1"

# Reyting harflari: (quyi chegara, harf)
LETTERS = [(85, "A"), (70, "B"), (55, "C"), (40, "D"), (0, "E")]
MIN_COVERAGE = 0.60          # vazn qamrovi shundan kam bo'lsa harf berilmaydi ("indikativ ball")
MIN_SCORE_COVERAGE = 0.30    # shundan kam bo'lsa ball umuman chiqmaydi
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
            "premiums": dict(label="Jami mukofotlar (yil boshidan), mln so'm", factor="scale", kind="rank",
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
            ("liquidity", "Likvidlik", 15, "Joriy va mutlaq likvidlik"),
            ("growth", "O'sish", 10, "Daromad o'sishi"),
            ("governance", "Boshqaruv va shaffoflik", 20, "Audit xulosasi"),
        ],
        "indicators": {
            "debt_ebit": dict(label="Qarz / operatsion foyda, x", factor="leverage", kind="linear",
                              points=[(1, 100), (1.5, 90), (2, 80), (3, 65), (4, 45), (5, 25), (7, 0)],
                              standard="S&P qarz jadvali (EBITDA o'rniga asosiy faoliyat foydasi)"),
            "interest_cover": dict(label="Foizlarni qoplash, x", factor="leverage", kind="linear",
                                   points=[(1, 0), (2, 25), (3, 45), (6, 65), (10, 80), (15, 90), (20, 100)],
                                   standard="S&P qarz jadvali"),
            "debt_capital": dict(label="Qarz / (qarz + kapital), %", factor="leverage", kind="linear",
                                 points=[(10, 100), (25, 90), (35, 80), (45, 65), (50, 45), (60, 25), (80, 0)],
                                 standard="S&P qarz jadvali"),
            "net_margin": dict(label="Sof foyda marjasi, %", factor="profitability", kind="linear", lo=0, hi=15,
                               standard="Dastlabki ekspert chegarasi", expert=True),
            "roe": dict(label="Kapital rentabelligi (ROE), %", factor="profitability", kind="linear", lo=0, hi=20,
                        standard="Dastlabki ekspert chegarasi", expert=True),
            "current_ratio": dict(label="Joriy likvidlik, x", factor="liquidity", kind="linear", lo=0.5, hi=2,
                                  standard="Dastlabki ekspert chegarasi", expert=True),
            "abs_liq": dict(label="Mutlaq likvidlik, x", factor="liquidity", kind="linear", lo=0, hi=0.2,
                            standard="Dastlabki ekspert chegarasi", expert=True),
            "revenue_growth": dict(label="Daromad o'sishi, %", factor="growth", kind="linear", lo=-5, hi=20,
                                   standard="Dastlabki ekspert chegarasi", expert=True),
            "audit": dict(label="Audit xulosasi", factor="governance", kind="category",
                          levels={"ijobiy": 100, "shartli": 50, "salbiy": 0, "rad etilgan": 0},
                          standard="Ijobiy 100, shartli 50, salbiy yoki rad etilgan 0"),
        },
    },
}

# Red flag qoidalari: (tur, ko'rsatkich, shart, matn)
FLAG_RULES = [
    ("bank", "npl", lambda v: v > 10, "NPL 10% dan yuqori"),
    ("bank", "roa", lambda v: v < 0, "Zarar bilan ishlagan"),
    ("bank", "car", lambda v: v < 13, "Kapital yetarliligi Markaziy bank me'yoridan (13%) past"),
    ("insurer", "loss_ratio", lambda v: v > 100, "To'lovlar mukofotlardan ko'p"),
    ("insurer", "reinsurance_share", lambda v: v > 70, "Qayta sug'urtaga 70% dan ortiq bog'liqlik"),
    ("insurer", "solvency", lambda v: v < 100, "To'lov qobiliyati 100% dan past"),
    ("insurer", "combined", lambda v: v > 100, "Kombinatsiyalangan koeffitsiyent 100% dan yuqori"),
    ("nonfin", "current_ratio", lambda v: v < 1, "Joriy likvidlik 1 dan past"),
    ("nonfin", "audit", lambda v: v in ("shartli", "salbiy", "rad etilgan"), "Audit fikri shartli yoki salbiy"),
]
# Hisobot satrlaridan aniqlanadigan flaglar (yig'uvchi qo'shadi, manba "R"):
#   sof zarar; operatsion zarar; majburiyatlar aktivlarning 85% idan ortiq; xususiy kapital manfiy;
#   audit xulosasi e'lon qilinmagan.
COLLECTOR_FLAGS = [
    "Sof zarar", "Asosiy faoliyatdan zarar", "Majburiyatlar aktivlarning 85% idan ortiq",
    "Xususiy kapital manfiy", "Audit xulosasi Openinfo'da e'lon qilinmagan",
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
        "min_score_coverage": MIN_SCORE_COVERAGE,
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
                "flags": [text for tt, _, _, text in FLAG_RULES if tt == key]
                + (COLLECTOR_FLAGS if key == "nonfin" else []),
            }
            for key, t in TYPES.items()
        },
    }
