"""AJ scoring hisoblash yadrosi: sof funksiyalar, bazaga tegmaydi.

Qoidalar (hujjat 2.3):
  * ko'rsatkich chegaralar orasida chiziqli 0–100 ga o'tkaziladi;
  * omil bali = uning mavjud ko'rsatkichlari o'rtachasi;
  * yakuniy ball = mavjud omillarning vaznli o'rtachasi − red flaglar (har biri 3, ko'pi bilan 15);
  * yetishmayotgan ko'rsatkich nol deb olinmaydi, tashlab ketiladi;
  * vazn qamrovi 60% dan kam bo'lsa reyting harfi berilmaydi ("indikativ ball"), 30% dan kam bo'lsa ball yo'q;
  * `real_share` — ballning real (Real/Hisoblangan) ma'lumotga tayangan qismi.
"""
from bisect import bisect_left, bisect_right

from . import methodology as M

REAL_SOURCES = ("Real", "Hisoblangan")


def _clamp(x):
    return max(0.0, min(100.0, x))


def score_indicator(spec, value, peer_values=None):
    """Bitta ko'rsatkich bali (0–100) yoki None."""
    if value is None:
        return None
    kind = spec["kind"]
    if kind == "category":
        return spec["levels"].get(str(value).strip().lower())
    try:
        v = float(value)
    except (TypeError, ValueError):
        return None
    if kind == "rank":
        peers = sorted(float(p) for p in (peer_values or []) if p is not None)
        if len(peers) < 2:
            return None
        # O'rta foizli o'rin: teng qiymatlar o'rtasiga qo'yiladi
        below = bisect_left(peers, v)
        equal = bisect_right(peers, v) - below
        return _clamp((below + 0.5 * equal - 0.5) / (len(peers) - 1) * 100)
    if spec.get("points"):
        pts = sorted((float(x), float(y)) for x, y in spec["points"])
        if v <= pts[0][0]:
            return _clamp(pts[0][1])
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if v <= x1:
                return _clamp(y0 + (y1 - y0) * (v - x0) / (x1 - x0))
        return _clamp(pts[-1][1])
    lo, hi = float(spec["lo"]), float(spec["hi"])
    if lo == hi:
        return None
    return _clamp((v - lo) / (hi - lo) * 100)


def compute(type_key, values, peers=None, extra_flags=None, mode="real"):
    """Kompaniya balini hisoblaydi.

    values: {ko'rsatkich: {"value": ..., "source": "Real"|"Hisoblangan"|"Sintetik", ...}}
    peers:  {ko'rsatkich: [shu turdagi kompaniyalar qiymatlari]} — `rank` ko'rsatkichlar uchun
    extra_flags: [(matn, "R"|"S")] — tashqi manbadan kelgan red flaglar
    mode: "real" — sintetik qiymatlar va sintetik flaglar hisobga olinmaydi; "demo" — hammasi.
    """
    t = M.TYPES[type_key]
    peers = peers or {}
    indicators = []
    by_factor = {f[0]: [] for f in t["factors"]}
    real_by_factor = {f[0]: [] for f in t["factors"]}

    for key, spec in t["indicators"].items():
        item = values.get(key)
        source = (item or {}).get("source")
        usable = item is not None and item.get("value") is not None and (mode == "demo" or source in REAL_SOURCES)
        s = score_indicator(spec, item["value"], peers.get(key)) if usable else None
        if s is not None:
            by_factor[spec["factor"]].append(s)
            real_by_factor[spec["factor"]].append(source in REAL_SOURCES)
        indicators.append({
            "key": key, "label": spec["label"], "factor": spec["factor"],
            "value": (item or {}).get("value"), "score": None if s is None else round(s, 1),
            "source": source, "source_url": (item or {}).get("source_url"), "period": (item or {}).get("period"),
            "unit": (item or {}).get("unit"), "fetched_at": (item or {}).get("fetched_at"),
            "standard": spec["standard"], "expert": bool(spec.get("expert")),
            "used": s is not None,
        })

    total_w = sum(w for _, _, w, _ in t["factors"])
    covered_w = 0.0
    weighted = 0.0
    real_w = 0.0
    factors = []
    for fkey, flabel, weight, basis in t["factors"]:
        scores = by_factor[fkey]
        fscore = sum(scores) / len(scores) if scores else None
        if fscore is not None:
            covered_w += weight
            weighted += fscore * weight
            flags_real = real_by_factor[fkey]
            real_w += weight * sum(flags_real) / len(flags_real)
        factors.append({"key": fkey, "label": flabel, "weight": weight, "basis": basis,
                        "score": None if fscore is None else round(fscore, 1), "contribution": None})

    coverage = covered_w / total_w if total_w else 0.0
    base = weighted / covered_w if covered_w else None
    if base is not None:
        for f in factors:
            if f["score"] is not None:
                # Hissa = omil vazni (mavjudlar ichida) × omil bali
                f["contribution"] = round(f["score"] * f["weight"] / covered_w, 1)

    flags = []
    for tkey, ikey, rule, text in M.FLAG_RULES:
        item = values.get(ikey)
        if tkey != type_key or not item or item.get("value") is None:
            continue
        if mode == "real" and item.get("source") not in REAL_SOURCES:
            continue
        try:
            hit = rule(item["value"] if ikey == "audit" else float(item["value"]))
        except (TypeError, ValueError):
            hit = False
        if hit:
            flags.append({"text": text, "source": "R" if item.get("source") in REAL_SOURCES else "S"})
    seen = {f["text"] for f in flags}
    for text, src in extra_flags or []:
        if text in seen or (mode == "real" and src != "R"):
            continue
        flags.append({"text": text, "source": src})
        seen.add(text)

    penalty = min(M.FLAG_PENALTY * len(flags), M.FLAG_PENALTY_MAX)
    if coverage < M.MIN_SCORE_COVERAGE:
        base = None  # qamrov juda kam: ball chiqmaydi
    score = None if base is None else round(max(0.0, base - penalty), 1)
    rated = score is not None and coverage >= M.MIN_COVERAGE
    return {
        "model_version": M.MODEL_VERSION,
        "mode": mode,
        "score": score,
        "base_score": None if base is None else round(base, 1),
        "penalty": penalty,
        "coverage": round(coverage, 3),
        "real_share": round(real_w / covered_w, 3) if covered_w else None,
        "letter": M.letter_for(score) if rated else None,
        "indicative": score is not None and not rated,
        "factors": factors,
        "indicators": indicators,
        "flags": flags,
    }
