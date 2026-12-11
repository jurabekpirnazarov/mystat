"""AJ scoring API. Ballar serverda hisoblanadi: metodologiya bitta joyda turadi."""
from collections import Counter

from django.conf import settings
from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.common.synthetic import synthetic_enabled

from .. import methodology as M
from ..models import AJCompany, AJScore
from ..services import simulate, synthetic_overview


def demo_allowed(request):
    """Demo rejim va simulyatsiya: ichki foydalanuvchilar (staff), dev muhit yoki sozlama bilan ochiq."""
    user = getattr(request, "user", None)
    return bool((user and user.is_staff) or synthetic_enabled()
                or getattr(settings, "AJ_SCORING_DEMO_PUBLIC", False))


def _mode(request):
    mode = request.query_params.get("mode", "real")
    return "demo" if mode == "demo" and demo_allowed(request) else "real"


def _row(c, s):
    return {
        "id": c.code, "name": c.name, "type": c.company_type, "type_label": M.TYPES[c.company_type]["label"],
        "sector": c.sector, "region": (c.meta or {}).get("region") or "", "ticker": c.ticker,
        "data_date": c.data_date, "status": c.status, "listed": bool((c.meta or {}).get("listed")),
        "synthetic_company": c.is_synthetic,
        "score": s.score if s else None, "letter": (s.letter or None) if s else None,
        "coverage": s.coverage if s else 0, "indicative": s.indicative if s else False,
        "real_share": (s.details or {}).get("real_share") if s else None,
        "rank_in_type": s.rank_in_type if s else None, "rated_in_type": s.rated_in_type if s else None,
    }


def _scores(mode, companies):
    return {s.company_id: s for s in AJScore.objects.filter(
        company__in=companies, mode=mode, model_version=M.MODEL_VERSION)}


class CompanyListView(APIView):
    """GET /api/aj-scoring/companies/?q=&type=bank|insurer|nonfin&sector=&region=&ordering=-score|score|name&mode="""
    permission_classes = [AllowAny]

    def get(self, request):
        mode = _mode(request)
        qs = AJCompany.objects.all()
        if mode != "demo":
            qs = qs.filter(is_synthetic=False)
        q = (request.query_params.get("q") or "").strip()
        if q:
            qs = qs.filter(Q(name__icontains=q) | Q(ticker__icontains=q) | Q(stir=q) | Q(code__iexact=q))
        t = request.query_params.get("type")
        if t in M.TYPES:
            qs = qs.filter(company_type=t)
        sector = (request.query_params.get("sector") or "").strip()
        if sector:
            qs = qs.filter(sector__icontains=sector)
        region = (request.query_params.get("region") or "").strip()
        if region:
            qs = qs.filter(meta__region=region)
        companies = list(qs)
        scores = _scores(mode, companies)
        rows = [_row(c, scores.get(c.pk)) for c in companies]
        ordering = request.query_params.get("ordering", "-score")
        if ordering == "name":
            rows.sort(key=lambda r: r["name"].lower())
        else:
            rev = ordering != "score"
            # Ballsizlar har doim oxirida
            # Tartib: reyting harfi borlar, keyin indikativ ballar, oxirida ballsizlar
            rows.sort(key=lambda r: (r["score"] is None, not r["letter"],
                                     -(r["score"] or 0) if rev else (r["score"] or 0)))

        # Real rejimda to'qima kompaniyalar ro'yxatga umuman kirmaydi (yuqorida filtrlangan)
        real = rows
        rated = [r for r in real if r["letter"]]
        summary = {
            "companies": len(real),
            "scored": sum(1 for r in real if r["score"] is not None),
            "rated": len(rated),
            "avg_score": round(sum(r["score"] for r in rated) / len(rated), 1) if rated else None,
            "letters": dict(Counter(r["letter"] for r in rated)),
            "indicative": sum(1 for r in real if r["indicative"]),
            "by_type": {k: {"label": v["label"], "count": sum(1 for r in real if r["type"] == k),
                            "scored": sum(1 for r in real if r["type"] == k and r["score"] is not None)}
                        for k, v in M.TYPES.items()},
        }
        regions = sorted({r["region"] for r in rows if r["region"]})
        return Response({"mode": mode, "demo_allowed": demo_allowed(request), "model_version": M.MODEL_VERSION,
                         "summary": summary, "regions": regions, "results": rows})


class CompanyDetailView(APIView):
    """GET /api/aj-scoring/companies/<id>/?mode= — ball kartasi: omillar, ko'rsatkichlar, red flaglar, turdagi o'rni."""
    permission_classes = [AllowAny]

    def get(self, request, code):
        mode = _mode(request)
        qs = AJCompany.objects.all() if mode == "demo" else AJCompany.objects.filter(is_synthetic=False)
        c = get_object_or_404(qs, code=code)
        s = AJScore.objects.filter(company=c, mode=mode, model_version=M.MODEL_VERSION).first()
        peers_qs = AJScore.objects.filter(company__company_type=c.company_type, mode=mode,
                                          model_version=M.MODEL_VERSION, score__isnull=False)
        if mode != "demo":
            peers_qs = peers_qs.filter(company__is_synthetic=False)
        peers = [{"id": p.company.code, "name": p.company.name, "score": p.score, "letter": p.letter or None}
                 for p in peers_qs.select_related("company").order_by("-score")]
        return Response({
            "mode": mode, "demo_allowed": demo_allowed(request),
            "company": _row(c, s), "stir": c.stir, "isin": c.isin,
            "checks": (c.meta or {}).get("checks") or [], "report": (c.meta or {}).get("report"),
            "raw": (c.meta or {}).get("raw"),
            "card": s.details if s else None,
            "peers": peers,
        })


class SimulateView(APIView):
    """POST /api/aj-scoring/companies/<id>/simulate/ — sintetik ko'rsatkichlar bilan hisoblash (saqlanmaydi)."""
    permission_classes = [AllowAny]

    def post(self, request, code):
        if not demo_allowed(request):
            return Response({"detail": "Simulyatsiya faqat ichki foydalanuvchilar uchun."}, status=403)
        c = get_object_or_404(AJCompany, code=code)
        try:
            variant = max(1, int(request.data.get("variant") or request.query_params.get("variant") or 1))
        except (TypeError, ValueError):
            variant = 1
        return Response({"company": c.code, "card": simulate(c, variant)})


class CompanySourcesView(APIView):
    """GET /api/aj-scoring/companies/<id>/sources/ — har bir qiymatning manbasi: havola, davr, birlik, olingan sana."""
    permission_classes = [AllowAny]

    def get(self, request, code):
        c = get_object_or_404(AJCompany.objects.filter(is_synthetic=False), code=code)
        items = [{"key": i.key, "label": M.TYPES[c.company_type]["indicators"].get(i.key, {}).get("label", i.key),
                  "value": i.value, "unit": i.unit, "currency": i.currency, "period": i.period,
                  "source_type": i.source_type, "source_url": i.source_url or None, "standard": i.standard,
                  "fetched_at": i.fetched_at, "status": i.check_status}
                 for i in c.indicators.order_by("key")]
        urls = sorted({x["source_url"] for x in items if x["source_url"]})
        return Response({"company": c.code, "items": items, "sources": urls,
                         "report": (c.meta or {}).get("report"), "checks": (c.meta or {}).get("checks") or []})


class SyntheticView(APIView):
    """GET /api/aj-scoring/synthetic/ — sintetik ustunlar va generator tavsifi (faqat ichki)."""
    permission_classes = [AllowAny]

    def get(self, request):
        if not demo_allowed(request):
            return Response({"detail": "Faqat ichki foydalanuvchilar uchun."}, status=403)
        return Response(synthetic_overview())


class MethodologyView(APIView):
    """GET /api/aj-scoring/methodology/ — omillar, vaznlar, chegaralar, red flag qoidalari."""
    permission_classes = [AllowAny]

    def get(self, request):
        return Response(M.public_methodology())
