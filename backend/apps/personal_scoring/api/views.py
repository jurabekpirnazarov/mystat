"""Shaxsiy scoring API. Ball serverda hisoblanadi; brauzerga faqat shu shaxsning natijasi yuboriladi.

Hozir faqat to'qima ma'lumot bilan ishlaydi va faqat demo muhitda ochiq (DEBUG, SYNTHETIC_DATA yoki
PERSONAL_SCORING_DEMO). Kabinetga pasport+tug'ilgan sana bilan kirish faqat demo uchun: real ishga tushirishda
faqat OneID.
"""
from collections import Counter

from django.conf import settings
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.common.synthetic import synthetic_enabled

from .. import methodology as M
from ..models import PersonalAccessLog, PersonalDispute
from ..synthetic import ASOF, cabinet_people, sample

SESSION_KEY = "personal_scoring_demo"


def demo_enabled():
    return bool(synthetic_enabled() or getattr(settings, "PERSONAL_SCORING_DEMO", False))


def analyst_allowed(request):
    user = getattr(request, "user", None)
    return bool(demo_enabled() and ((user and user.is_staff) or synthetic_enabled()))


def _ip(request):
    return (request.META.get("HTTP_X_FORWARDED_FOR") or request.META.get("REMOTE_ADDR") or "").split(",")[0].strip() or None


def _log(request, code, action):
    user = request.user if getattr(request, "user", None) and request.user.is_authenticated else None
    PersonalAccessLog.objects.create(user=user, subject_code=code, action=action, ip=_ip(request), synthetic=True)


class Base(APIView):
    authentication_classes = []  # sessiya kaliti faqat demo kabinet uchun; CSRF talab qilinmaydi
    permission_classes = []


def _closed(text="Shaxsiy scoring hozir faqat demo muhitda (to'qima ma'lumot bilan) ishlaydi.", status=403):
    return Response({"detail": text}, status=status)


def _me_payload(p):
    return {"asof": ASOF, "synthetic": True, "person": {k: p[k] for k in (
        "id", "type", "region", "age", "birth_date", "work_pattern", "household", "members", "blocks", "per_capita",
        "income_ratio")}, "card": p["card"], "rank_hint": _rank_hint(p["card"]["score"])}


def _rank_hint(score):
    if score is None:
        return None
    s = [x["score"] for x in sample() if x["score"] is not None]
    return {"better_than": round(100 * sum(v < score for v in s) / len(s)), "sample": len(s)}


class MethodologyView(Base):
    def get(self, request):
        return Response({**M.public_methodology(), "demo": demo_enabled()})


class CabinetLoginView(Base):
    def post(self, request):
        if not demo_enabled():
            return _closed("Kirish faqat OneID orqali; real ma'lumot manbalari hali ulanmagan.", 503)
        passport = str(request.data.get("passport", "")).strip().upper().replace(" ", "")
        birth = str(request.data.get("birth_date", "")).strip()
        p = cabinet_people().get(passport)
        if not p or p["birth_date"] != birth:
            return Response({"detail": "Demo shaxs topilmadi. Faqat demo kirish ma'lumotlaridan foydalaning."}, status=404)
        request.session[SESSION_KEY] = passport
        _log(request, p["id"], "cabinet_login")
        return Response({"authenticated": True, **_me_payload(p)})


class CabinetLogoutView(Base):
    def post(self, request):
        request.session.pop(SESSION_KEY, None)
        return Response({"ok": True})


def _me(request):
    if not demo_enabled():
        return None
    return cabinet_people().get(request.session.get(SESSION_KEY) or "")


class MeScoreView(Base):
    def get(self, request):
        p = _me(request)
        if not p:  # 401 emas: frontend 401 da OneID tokenini yangilashga urinadi
            return Response({"authenticated": False, "demo": demo_enabled()})
        _log(request, p["id"], "cabinet_view")
        return Response({"authenticated": True, **_me_payload(p)})


class MeSourcesView(Base):
    def get(self, request):
        p = _me(request)
        if not p:
            return Response({"detail": "Avval kiring."}, status=403)
        return Response({"asof": ASOF, "synthetic": True,
                         "sources": [{"block": b["t"], "system": b["src"], "fetched_at": ASOF, "origin": "Sintetik"}
                                     for b in p["blocks"]]})


class MeDisputeView(Base):
    def post(self, request):
        p = _me(request)
        if not p:
            return Response({"detail": "Avval kiring."}, status=403)
        block = str(request.data.get("block", ""))[:64]
        comment = str(request.data.get("comment", "")).strip()[:2000]
        blocks = {b["t"]: b["src"] for b in p["blocks"]}
        if block not in blocks or len(comment) < 5:
            return Response({"detail": "Blokni tanlang va izohni yozing (kamida 5 belgi)."}, status=400)
        d = PersonalDispute.objects.create(subject_code=p["id"], block=block, source_system=blocks[block],
                                           indicator=str(request.data.get("indicator", ""))[:64], comment=comment)
        return Response({"id": d.id, "status": d.get_status_display(), "source_system": d.source_system}, status=201)


def _row(p):
    return {k: p.get(k) for k in ("id", "type", "region", "score", "letter", "coverage", "per_capita", "income_ratio",
                                  "has_credit", "open_cases", "capped", "rank", "rank_of")}


class AnalyticsSummaryView(Base):
    """Umumlashtirilgan taqsimotlar (shaxssiz)."""
    def get(self, request):
        if not analyst_allowed(request):
            return _closed()
        s = sample()
        scored = [p for p in s if p["score"] is not None]
        return Response({
            "asof": ASOF, "synthetic": True, "persons": len(s), "scored": len(scored),
            "avg_score": round(sum(p["score"] for p in scored) / len(scored), 1) if scored else None,
            "letters": dict(sorted(Counter(p["letter"] for p in scored).items())),
            "no_credit_history": sum(not p["has_credit"] for p in s),
            "open_cases": sum(p["open_cases"] > 0 for p in s), "capped": sum(p["capped"] for p in s),
            "by_type": dict(Counter(p["type"] for p in s)), "regions": sorted({p["region"] for p in s}),
        })


class AnalyticsSampleView(Base):
    """Shaxssizlantirilgan kartalar ro'yxati: faqat ichki kod, ism va JShShIR yo'q."""
    def get(self, request):
        if not analyst_allowed(request):
            return _closed()
        q = request.query_params
        rows = sample()
        if q.get("type"):
            rows = [p for p in rows if p["type"] == q["type"]]
        if q.get("region"):
            rows = [p for p in rows if p["region"] == q["region"]]
        if q.get("q"):
            rows = [p for p in rows if q["q"].upper() in p["id"]]
        sort = q.get("sort", "score_desc")
        key = {"score_desc": lambda p: -(p["score"] or -1), "score_asc": lambda p: p["score"] or 999,
               "code": lambda p: p["id"], "per_capita": lambda p: -p["per_capita"]}.get(sort)
        rows = sorted(rows, key=key) if key else rows
        return Response({"asof": ASOF, "synthetic": True, "count": len(rows), "results": [_row(p) for p in rows]})


class AnalyticsCardView(Base):
    def get(self, request, code):
        if not analyst_allowed(request):
            return _closed()
        p = next((x for x in sample() if x["id"] == code.upper()), None)
        if not p:
            return Response({"detail": "Topilmadi."}, status=404)
        _log(request, p["id"], "analytics_card")
        return Response({"asof": ASOF, "synthetic": True, **{k: v for k, v in p.items()}})
