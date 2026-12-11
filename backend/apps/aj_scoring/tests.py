from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from . import methodology as M
from .engine import compute, score_indicator
from .models import AJCompany, AJIndicator
from .services import import_json, recompute_all


class EngineTests(TestCase):
    def test_linear_both_directions(self):
        car = M.TYPES["bank"]["indicators"]["car"]          # 8 -> 0, 18 -> 100
        npl = M.TYPES["bank"]["indicators"]["npl"]          # 10 -> 0, 2 -> 100 (kamroq yaxshi)
        self.assertEqual(score_indicator(car, 13), 50)
        self.assertEqual(score_indicator(car, 30), 100)
        self.assertEqual(score_indicator(npl, 2), 100)
        self.assertEqual(score_indicator(npl, 12), 0)

    def test_rank_and_category(self):
        assets = M.TYPES["bank"]["indicators"]["total_assets"]
        self.assertEqual(score_indicator(assets, 30, [10, 20, 30]), 100)
        self.assertEqual(score_indicator(assets, 10, [10, 20, 30]), 0)
        self.assertIsNone(score_indicator(assets, 10, [10]))
        audit = M.TYPES["nonfin"]["indicators"]["audit"]
        self.assertEqual(score_indicator(audit, "Shartli"), 50)

    def test_missing_indicator_is_skipped_not_zero(self):
        r = compute("bank", {"car": {"value": 18, "source": "Real"}})
        self.assertEqual(r["score"], 100)            # faqat Kapital omili bor, u 100
        self.assertAlmostEqual(r["coverage"], 0.25)
        self.assertIsNone(r["letter"])               # qamrov < 60% -> harf yo'q
        self.assertTrue(r["indicative"])

    def test_real_mode_ignores_synthetic(self):
        values = {"car": {"value": 18, "source": "Real"}, "npl": {"value": 10, "source": "Sintetik"}}
        self.assertEqual(compute("bank", values, mode="real")["score"], 100)
        self.assertEqual(compute("bank", values, mode="demo")["score"], 50)

    def test_flags_penalty_and_letter(self):
        values = {k: {"value": v, "source": "Real"} for k, v in
                  {"car": 18, "equity_assets": 15, "npl": 12, "roa": 2, "roe": 20, "cost_income": 40,
                   "lcr": 150, "loans_deposits": 80}.items()}
        r = compute("bank", values)
        # Aktivlar sifati 0, qolganlari 100, miqyos yo'q: (25+20+20)*100/90 = 72.2; NPL flag -3
        self.assertEqual(r["base_score"], 72.2)
        self.assertEqual(r["score"], 69.2)
        self.assertEqual(r["letter"], "C")
        self.assertEqual([f["text"] for f in r["flags"]], ["NPL 10% dan yuqori"])

    def test_flag_penalty_capped(self):
        flags = [(f"flag {i}", "R") for i in range(10)]
        r = compute("bank", {"car": {"value": 18, "source": "Real"}}, extra_flags=flags)
        self.assertEqual(r["penalty"], 15)


@override_settings(DEBUG=False, SYNTHETIC_DATA=False, AJ_SCORING_DEMO_PUBLIC=False)
class ApiTests(TestCase):
    def setUp(self):
        self.data = {
            "asof": "2026-12-11",
            "types": {"Bank": {"factors": [], "ind": {"car": {"o": "Real"}, "npl": {"o": "Real"},
                                                      "roa": {"o": "Sintetik"}, "xyz": {"o": "Real"}}}},
            "companies": [
                {"id": "B01", "n": "Test bank 1", "t": "Bank", "s": "Bank", "d": "2026-11-01",
                 "v": {"car": [20, 0], "npl": [3, 0], "roa": [1, 0], "xyz": [5, 0]}, "fl": [["Qo'lda flag", "R"]]},
                {"id": "B02", "n": "Test bank 2", "t": "Bank", "v": {}},
            ],
        }

    def test_import_and_endpoints(self):
        r = import_json(self.data)
        self.assertEqual(r["companies"], 2)
        self.assertEqual(r["unknown_indicators"], {"xyz": 1})
        c = APIClient()
        res = c.get("/api/aj-scoring/companies/").json()
        self.assertFalse(res["demo_allowed"])
        self.assertEqual([x["id"] for x in res["results"]], ["B01", "B02"])  # ballsiz oxirida
        self.assertIsNone(res["results"][1]["score"])
        card = c.get("/api/aj-scoring/companies/B01/").json()["card"]
        roa = next(i for i in card["indicators"] if i["key"] == "roa")
        self.assertFalse(roa["used"])                     # sintetik real rejimda kirmaydi
        self.assertIn("Qo'lda flag", [f["text"] for f in card["flags"]])
        # demo so'ralsa ham ommaviy foydalanuvchiga real beriladi, simulyatsiya yopiq
        self.assertEqual(c.get("/api/aj-scoring/companies/?mode=demo").json()["mode"], "real")
        self.assertEqual(c.post("/api/aj-scoring/companies/B02/simulate/").status_code, 403)
        self.assertEqual(c.get("/api/aj-scoring/methodology/").json()["version"], M.MODEL_VERSION)

    def test_synthetic_company_hidden_in_real_mode(self):
        AJCompany.objects.create(code="DEMO-1", name="Namuna", company_type="bank", is_synthetic=True)
        recompute_all()
        res = APIClient().get("/api/aj-scoring/companies/").json()
        self.assertEqual(res["results"], [])
        self.assertEqual(APIClient().get("/api/aj-scoring/companies/DEMO-1/").status_code, 404)

    @override_settings(AJ_SCORING_DEMO_PUBLIC=True)
    def test_simulation_not_persisted(self):
        import_json(self.data)
        r = APIClient().post("/api/aj-scoring/companies/B02/simulate/").json()
        self.assertTrue(r["card"]["synthetic"])
        self.assertEqual(AJIndicator.objects.filter(company__code="B02").count(), 0)
