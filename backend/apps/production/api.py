"""MAHSULOT_SAHIFA_DIZAYN.md XH-02, XH-10, XH-11: "Ishlab chiqarish: xomashyo va hamkorlar" API.

- `GET  /api/production/products/` — mahsulotlar ro'yxati (chiplar uchun) va katalog hajmi;
- `GET  /api/production/products/<slug>/` — mahsulot sahifasi (bepul qism) + qulf holati (`unlock`);
- `POST /api/production/products/<slug>/unlock/` — hamyondan ochish (24 soat);
- `GET  /api/production/products/<slug>/contacts/` — ochilgan bo'lsa korxonalar ro'yxati;
- `GET  /api/production/products/<slug>/estimate.xlsx` — xomashyo smetasi (ochilgan bo'lsa).
"""
from io import BytesIO

from django.http import Http404, HttpResponse
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.credits.service import CreditError

from . import catalog, service

TAG = ["Ishlab chiqarish"]


def _product(slug):
    product = catalog.get(slug)
    if product is None:
        raise Http404("Mahsulot topilmadi")
    return product


class ProductListView(APIView):
    permission_classes = (AllowAny,)

    @extend_schema(tags=TAG, summary="Mahsulotlar ro'yxati", responses={200: OpenApiTypes.OBJECT})
    def get(self, request):
        data = catalog.load()
        items = [catalog.summary(p) for p in catalog.products()]
        return Response({"updated_at": data.get("updated_at"), "catalog_total": data.get("catalog_total"),
                         "ready_count": sum(1 for p in items if p["ready"]), "results": items})


class ProductDetailView(APIView):
    permission_classes = (AllowAny,)

    @extend_schema(tags=TAG, summary="Mahsulot sahifasi (bepul qism va qulf holati)", responses={200: OpenApiTypes.OBJECT})
    def get(self, request, slug):
        product = _product(slug)
        data = catalog.public(product)
        data["updated_at"] = catalog.load().get("updated_at")
        data["unlock"] = service.state(request.user, product)
        return Response(data)


class ProductUnlockView(APIView):
    permission_classes = (IsAuthenticated,)

    @extend_schema(tags=TAG, summary="Mahsulot sahifasidagi qulfli ma'lumotni hamyondan ochish (24 soat)",
                   request=None, responses={200: OpenApiTypes.OBJECT, 402: OpenApiTypes.OBJECT, 409: OpenApiTypes.OBJECT})
    def post(self, request, slug):
        product = _product(slug)
        try:
            result = service.unlock(request.user, product)
        except CreditError as exc:
            return Response(exc.as_dict(), status=exc.status)
        return Response({"slug": slug, **result})


class ProductContactsView(APIView):
    permission_classes = (IsAuthenticated,)

    @extend_schema(tags=TAG, summary="Ochilgan mahsulot: korxonalar ro'yxati", responses={200: OpenApiTypes.OBJECT})
    def get(self, request, slug):
        product = _product(slug)
        if not service.can_view(request.user, product):
            return Response({"code": "locked", "detail": "Avval sahifani oching."}, status=403)
        return Response({"slug": slug, "contacts": product.get("contacts") or {}})


class ProductEstimateView(APIView):
    permission_classes = (IsAuthenticated,)

    @extend_schema(tags=TAG, summary="Xomashyo smetasi (Excel)", responses={(200, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"): OpenApiTypes.BINARY})
    def get(self, request, slug):
        product = _product(slug)
        if not service.can_view(request.user, product):
            return Response({"code": "locked", "detail": "Avval sahifani oching."}, status=403)
        body = build_estimate(product)
        resp = HttpResponse(body, content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        resp["Content-Disposition"] = f'attachment; filename="smeta-{slug}.xlsx"'
        return resp


def build_estimate(product):
    """XH-11: xomashyo × miqdor × narx × summa. Narx katagi foydalanuvchi o'z narxini yozsa qayta hisoblanadi."""
    from openpyxl import Workbook
    from openpyxl.styles import Font

    wb = Workbook()
    ws = wb.active
    ws.title = "Smeta"
    ws.append([f"Xomashyo smetasi: {product['name']}"])
    ws["A1"].font = Font(bold=True, size=13)
    ws.append([f"Hisob birligi: {product.get('unit') or ''}. «Narx» ustuniga o'z narxingizni yozsangiz summa qayta hisoblanadi."])
    ws.append([])
    ws.append(["Xomashyo", "Miqdor", "Birlik", "Narx (so'm / t)", "Summa (so'm)"])
    for c in ws[4]:
        c.font = Font(bold=True)
    first = 5
    for i, inp in enumerate(product.get("inputs") or []):
        row = first + i
        detail = (product.get("input_details") or {}).get(inp["slug"]) or {}
        p = (detail.get("price") or {}).get("value") or (inp.get("inner_price") or {}).get("value")
        ws.append([inp["name"], inp.get("qty"), inp.get("unit"), p, None])
        # kg -> t: miqdor / 1000 * narx (so'm/t)
        ws.cell(row=row, column=5, value=f'=IF(AND(ISNUMBER(B{row}),ISNUMBER(D{row})),B{row}/1000*D{row},"")')
    last = first + max(len(product.get("inputs") or []), 1) - 1
    ws.append([])
    ws.append(["Jami xomashyo", None, None, None, f"=SUM(E{first}:E{last})"])
    ws.cell(row=ws.max_row, column=1).font = Font(bold=True)
    ws.column_dimensions["A"].width = 44
    for col in "BCDE":
        ws.column_dimensions[col].width = 16
    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()
