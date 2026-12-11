from collections import Counter

from django.test import TestCase, override_settings

from . import methodology as M
from .engine import compute, interp, work_pattern
from .synthetic import cabinet_people, sample

BASE = {"has_credit": True, "max_dpd": 0, "late_share": 0, "overdue_income": 0, "history_years": 6,
        "inquiries_6m": 0, "micro_share": 0, "dsti": 20, "debt_income": 1, "open_cases": 0, "enf_income": 0,
        "closed_cases_3y": 0, "tax_income": 0, "utility_months": 0, "fines": 0, "income_ratio": 4,
        "members_employed": 100, "tenure_current": 7, "tenure_total": 10, "employers_5y": 1, "unemployed_36m": 0,
        "contract": "open_full", "contrib_months": 12, "income_volatility": 5, "savings_months": 6,
        "housing": "own", "property_count": 2, "dependents_per_worker": 0, "employed": True}


class EngineTests(TestCase):
    def test_interp(self):
        self.assertEqual(interp(M.INDICATORS["max_dpd"][3], 0), 100)
        self.assertAlmostEqual(interp(M.INDICATORS["max_dpd"][3], 45), 42.5)
        self.assertEqual(interp(M.INDICATORS["dsti"][3], 80), 0)

    def test_perfect_profile(self):
        c = compute(BASE)
        self.assertEqual((c["score"], c["letter"], c["flags"], c["cap"]), (100.0, "A", [], None))

    def test_no_credit_history_not_penalised(self):
        c = compute({**BASE, "has_credit": False})
        self.assertEqual(c["score"], 100.0)
        self.assertIsNone(next(f for f in c["factors"] if f["key"] == "credit")["score"])
        self.assertAlmostEqual(c["coverage"], 0.75)

    def test_caps_and_flags(self):
        c = compute({**BASE, "current_dpd": 120, "overdue_amount": 1})
        self.assertLessEqual(c["score"], 54)
        self.assertEqual(c["letter"], "D")
        self.assertIn(M.FLAGS["dpd90"], c["flags"])
        c = compute({**BASE, "enf_income": 1.5, "open_cases": 1})
        self.assertLessEqual(c["score"], 69)
        self.assertIn("C dan oshmaydi", c["cap"]["reason"])

    def test_penalty_max(self):
        bad = {**BASE, "overdue_amount": 1, "current_dpd": 40, "inquiries_6m": 6, "open_cases": 1, "alimony_case": True,
               "tax_debt": 1, "utility_months": 4, "dsti": 60}
        self.assertEqual(compute(bad)["penalty"], M.FLAG_PENALTY_MAX)

    def test_work_pattern(self):
        self.assertEqual(work_pattern({"employed": True, "employers_5y": 1, "unemployed_36m": 0}), "Bir joyda uzluksiz")
        self.assertEqual(work_pattern({"employed": True, "employers_5y": 2, "unemployed_36m": 8}),
                         "Uzilishlar bilan (bo'lib-bo'lib)")


class SyntheticTests(TestCase):
    def test_deterministic_and_size(self):
        s = sample()
        self.assertEqual(len(s), 300)
        self.assertEqual(s[0]["id"], "SH-0001")
        self.assertTrue(all(p["synthetic"] for p in s))
        self.assertGreater(len(Counter(p["letter"] for p in s)), 3)

    def test_cabinet_targets(self):
        got = {k: p["letter"] for k, p in cabinet_people().items()}
        self.assertEqual(got, {"AA0000001": "A", "AA0000002": "B", "AA0000003": "C", "AA0000004": "D",
                               "AA0000005": "E", "AA0000006": "E"})


@override_settings(DEBUG=True)
class ApiTests(TestCase):
    def test_cabinet_flow(self):
        r = self.client.post("/api/personal-scoring/me/login/", {"passport": "AA0000002", "birth_date": "1971-05-26"},
                             content_type="application/json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["card"]["letter"], "B")
        self.assertEqual(self.client.get("/api/personal-scoring/me/score/").status_code, 200)
        r = self.client.post("/api/personal-scoring/me/dispute/", {"block": "Majburiy ijro", "comment": "Ish yopilgan"},
                             content_type="application/json")
        self.assertEqual(r.status_code, 201)
        self.client.post("/api/personal-scoring/me/logout/")
        self.assertFalse(self.client.get("/api/personal-scoring/me/score/").json()["authenticated"])

    def test_wrong_login(self):
        r = self.client.post("/api/personal-scoring/me/login/", {"passport": "AA0000002", "birth_date": "1971-01-01"},
                             content_type="application/json")
        self.assertEqual(r.status_code, 404)

    def test_analytics_has_no_identity(self):
        r = self.client.get("/api/personal-scoring/analytics/sample/?type=Shahar&sort=code").json()
        self.assertTrue(r["results"])
        self.assertFalse({"name", "pinfl", "passport", "address"} & set(r["results"][0]))
        card = self.client.get(f"/api/personal-scoring/analytics/sample/{r['results'][0]['id']}/").json()
        self.assertIn("members", card)
        from .models import PersonalAccessLog
        self.assertTrue(PersonalAccessLog.objects.filter(action="analytics_card").exists())


@override_settings(DEBUG=False, SYNTHETIC_DATA=False, PERSONAL_SCORING_DEMO=False)
class ClosedTests(TestCase):
    def test_closed_in_production(self):
        self.assertEqual(self.client.get("/api/personal-scoring/analytics/summary/").status_code, 403)
        r = self.client.post("/api/personal-scoring/me/login/", {"passport": "AA0000001", "birth_date": "1958-04-18"},
                             content_type="application/json")
        self.assertEqual(r.status_code, 503)
        self.assertEqual(self.client.get("/api/personal-scoring/methodology/").status_code, 200)
