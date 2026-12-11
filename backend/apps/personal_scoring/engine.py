"""Shaxsiy scoring hisoblash: sof funksiyalar, ma'lumot bazasiga bog'liq emas."""
from . import methodology as M


def interp(points, x):
    """Bo'lakli chiziqli: [(qiymat, ball)] chegaralar orasida, chetlarda kesiladi."""
    pts = sorted(points)
    if x <= pts[0][0]:
        return float(pts[0][1])
    if x >= pts[-1][0]:
        return float(pts[-1][1])
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return float(pts[-1][1])


def score_indicator(key, value):
    if value is None:
        return None
    rule = M.INDICATORS[key][3]
    if isinstance(rule, dict):
        return float(rule.get(value)) if value in rule else None
    return round(interp(rule, float(value)), 1)


def flags_for(f):
    """f — shaxs faktlari (dict). Ro'yxat: red flag kalitlari."""
    out = []
    dpd = f.get("current_dpd") or 0
    if (f.get("overdue_amount") or 0) > 0:
        out.append("overdue")
    if dpd > 90:
        out.append("dpd90")
    elif dpd > 30:
        out.append("dpd30")
    if (f.get("inquiries_6m") or 0) >= 5:
        out.append("inquiries")
    if (f.get("open_cases") or 0) > 0:
        out.append("open_case")
    if f.get("alimony_case"):
        out.append("alimony")
    if (f.get("tax_debt") or 0) > 0:
        out.append("tax_debt")
    if (f.get("utility_months") or 0) >= 3:
        out.append("utility")
    if (f.get("dsti") or 0) > 50:
        out.append("dsti")
    if (f.get("debt_income") or 0) > 8:
        out.append("debt8")
    if f.get("income_ratio") is not None and f["income_ratio"] < 1:
        out.append("poverty")
    if (f.get("unemployed_36m") or 0) >= 12:
        out.append("gap12")
    if (f.get("employers_5y") or 0) >= 4:
        out.append("job4")
    return out


def compute(f):
    """Faktlardan ball kartasi. Kredit tarixi yo'q bo'lsa (has_credit=False) shu omil tashlanadi."""
    indicators, by_factor = [], {x["key"]: [] for x in M.FACTORS}
    for key, (label, factor, unit, rule, basis, source, manageable) in M.INDICATORS.items():
        if factor == "credit" and not f.get("has_credit"):
            value = None
        else:
            value = f.get(key)
        sc = score_indicator(key, value)
        shown = value
        if key == "contract" and value:
            shown = M.CONTRACTS[value][0]
        if key == "housing" and value:
            shown = M.HOUSING[value][0]
        indicators.append({"key": key, "label": label, "factor": factor, "unit": unit, "value": shown,
                           "score": sc, "basis": basis, "source": source, "origin": "Sintetik",
                           "manageable": manageable})
        if sc is not None:
            by_factor[factor].append(sc)
    factors, total_w, acc = [], 0, 0.0
    for fx in M.FACTORS:
        vals = by_factor[fx["key"]]
        fs = round(sum(vals) / len(vals), 1) if vals else None
        if fs is not None:
            total_w += fx["weight"]
            acc += fx["weight"] * fs
        factors.append({**fx, "score": fs})
    base = acc / total_w if total_w else None
    for x in factors:
        x["contribution"] = round(x["weight"] * x["score"] / total_w, 1) if x["score"] is not None and total_w else None
    flag_keys = flags_for(f)
    penalty = min(M.FLAG_PENALTY * len(flag_keys), M.FLAG_PENALTY_MAX)
    score = None if base is None else max(0.0, base - penalty)
    cap = None
    if score is not None:
        for key, limit, max_score, text in M.CAPS:
            if (f.get(key) or 0) > limit and score > max_score:
                score, cap = float(max_score), {"max": max_score, "reason": text}
                break
    score = round(score, 1) if score is not None else None
    manageable = sorted((i for i in indicators if i["manageable"] and i["score"] is not None and i["score"] < 85
                         and i["key"] in M.ADVICE), key=lambda i: i["score"])[:3]
    return {
        "model_version": M.MODEL_VERSION, "score": score, "letter": M.letter_for(score),
        "base_score": round(base, 1) if base is not None else None, "penalty": penalty, "cap": cap,
        "coverage": total_w / 100, "factors": factors, "indicators": indicators,
        "flags": [M.FLAGS[k] for k in flag_keys],
        "advice": [{"key": i["key"], "label": i["label"], "score": i["score"], "text": M.ADVICE[i["key"]]}
                   for i in manageable],
    }


def work_pattern(f):
    """Ishlash tartibi: so'z bilan."""
    emp, gap = f.get("employers_5y") or 0, f.get("unemployed_36m") or 0
    if not f.get("employed"):
        return "Hozir ro'yxatdan o'tgan ish yo'q"
    if gap >= 6:
        return "Uzilishlar bilan (bo'lib-bo'lib)"
    if emp >= 4:
        return "Ish joyini tez-tez almashtirgan"
    if gap > 0:
        return "Qisqa uzilish bilan"
    if emp == 2:
        return "Bir marta almashtirgan"
    if emp <= 1:
        return "Bir joyda uzluksiz"
    return "Bir necha marta almashtirgan"
