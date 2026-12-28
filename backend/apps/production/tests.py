"""MAHSULOT_SAHIFA_DIZAYN.md XH-02, XH-10, XH-11: mahsulot sahifasi API va hamyondan ochish."""
from copy import deepcopy
from datetime import timedelta
from decimal import Decimal
from unittest import mock

from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from apps.credits import service as credits
from apps.credits.models import CreditLedger, CreditPrice
from apps.credits.tests import make_wallet

from . import catalog, service

SLUG = "gipsokarton-12-5"
CONTACTS = {"gips-toshi": {"importers": [{"name": "Namuna MChJ", "stir": "300000002", "region": "Toshkent shahri",
                                          "phone": "+998 71 000-00-00"}]}}


def with_contacts():
    data = deepcopy(catalog.load())
    next(p for p in data["products"] if p["slug"] == SLUG)["contacts"] = CONTACTS
    return mock.patch.object(catalog, "load", return_value=data)


class CatalogApiTests(TestCase):
    def setUp(self):
        self.api = APIClient()

    def test_list_has_ready_products(self):
        r = self.api.get("/api/production/products/")
        self.assertEqual(r.status_code, 200)
        self.assertGreaterEqual(r.data["ready_count"], 1)
        self.assertIn(SLUG, [p["slug"] for p in r.data["results"]])

    def test_detail_hides_contacts_and_asks_login(self):
        with with_contacts():
            r = self.api.get(f"/api/production/products/{SLUG}/")
        self.assertEqual(r.status_code, 200)
        self.assertNotIn("contacts", r.data)
        self.assertEqual(r.data["contacts_count"], 1)
        self.assertEqual(r.data["unlock"]["reason"], "login")
        self.assertEqual(r.data["unlock"]["price"], 30000.0)

    def test_unknown_product_404(self):
        self.assertEqual(self.api.get("/api/production/products/yoq/").status_code, 404)

    def test_import_shares_not_over_100(self):
        for p in catalog.products():
            top = ((p.get("kpi") or {}).get("imports") or {}).get("top") or []
            self.assertLessEqual(sum(c["share"] for c in top), 100, p["slug"])


class UnlockTests(TestCase):
    def setUp(self):
        self.user, self.wallet = make_wallet(plan="", amount=50000)
        CreditPrice.objects.filter(action_code=service.ACTION_CODE).update(credits=30000)
        self.api = APIClient()
        self.api.force_authenticate(self.user)

    def test_contacts_locked_before_unlock(self):
        with with_contacts():
            self.assertEqual(self.api.get(f"/api/production/products/{SLUG}/contacts/").status_code, 403)
            self.assertEqual(self.api.get(f"/api/production/products/{SLUG}/estimate.xlsx").status_code, 403)

    def test_unlock_charges_once_for_24h(self):
        with with_contacts():
            r = self.api.post(f"/api/production/products/{SLUG}/unlock/")
            self.assertEqual(r.status_code, 200, r.data)
            self.assertEqual(r.data["charged"], 30000.0)
            again = self.api.post(f"/api/production/products/{SLUG}/unlock/")
            self.assertEqual(again.data["charged"], 0.0)
            self.assertEqual(credits.balance(self.wallet), Decimal("20000"))
            c = self.api.get(f"/api/production/products/{SLUG}/contacts/")
            self.assertEqual(c.status_code, 200)
            self.assertEqual(c.data["contacts"], CONTACTS)
            x = self.api.get(f"/api/production/products/{SLUG}/estimate.xlsx")
            self.assertEqual(x.status_code, 200)
            self.assertTrue(x.content.startswith(b"PK"))

    def test_unlock_expires_after_window(self):
        with with_contacts():
            self.api.post(f"/api/production/products/{SLUG}/unlock/")
        CreditLedger.objects.filter(action_code=service.ACTION_CODE).update(
            created_at=timezone.now() - timedelta(hours=service.UNLOCK_HOURS + 1))
        self.assertIsNone(service.unlocked_until(self.wallet, SLUG))

    def test_no_contacts_no_charge(self):
        r = self.api.post(f"/api/production/products/{SLUG}/unlock/")
        self.assertEqual(r.status_code, 409)
        self.assertEqual(r.data["code"], "no_contacts")
        self.assertEqual(credits.balance(self.wallet), Decimal("50000"))

    def test_insufficient_balance(self):
        user, wallet = make_wallet(username="poor", tin="300000009", plan="", amount=1000)
        self.api.force_authenticate(user)
        with with_contacts():
            d = self.api.get(f"/api/production/products/{SLUG}/")
            self.assertEqual(d.data["unlock"]["reason"], "insufficient")
            r = self.api.post(f"/api/production/products/{SLUG}/unlock/")
        self.assertEqual(r.status_code, 402)
        self.assertEqual(credits.balance(wallet), Decimal("1000"))
