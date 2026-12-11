from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from . import methodology as M
from .engine import compute, score_indicator
from .models import AJCompany, AJIndicator, AJSyntheticIndicator
from .services import generate_real_gaps, import_json, ingest_snapshot, recompute_all, simulate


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

    def test_piecewise_points(self):
        de = M.TYPES["nonfin"]["indicators"]["debt_ebit"]        # 1->100, 1.5->90, ... 7->0
        self.assertEqual(score_indicator(de, 0.5), 100)
        self.assertEqual(score_indicator(de, 1.5), 90)
        self.assertEqual(score_indicator(de, 2.5), 72.5)
        self.assertEqual(score_indicator(de, 9), 0)
        dc = M.TYPES["nonfin"]["indicators"]["debt_capital"]
        self.assertEqual(score_indicator(dc, 47.5), 55)

    def test_missing_indicator_is_skipped_not_zero(self):
        r = compute("bank", {"car": {"value": 18, "source": "Real"}, "npl": {"value": 2, "source": "Real"}})
        self.assertEqual(r["score"], 100)            # Kapital va aktivlar sifati bor, ikkalasi 100
        self.assertAlmostEqual(r["coverage"], 0.5)
        self.assertIsNone(r["letter"])               # qamrov < 60% -> harf yo'q
        self.assertTrue(r["indicative"])

    def test_low_coverage_no_score(self):
        r = compute("bank", {"car": {"value": 18, "source": "Real"}})   # 25% < 30%
        self.assertIsNone(r["score"])
        self.assertFalse(r["indicative"])

    def test_real_mode_ignores_synthetic(self):
        values = {"car": {"value": 18, "source": "Real"}, "roa": {"value": 2, "source": "Real"},
                  "npl": {"value": 10, "source": "Sintetik"}}
        self.assertEqual(compute("bank", values, mode="real")["score"], 100)
        demo = compute("bank", values, mode="demo")
        self.assertEqual(demo["score"], 64.3)        # (25*100 + 20*100 + 25*0) / 70
        self.assertEqual(demo["real_share"], 0.643)  # 45 / 70 vazn real ma'lumotda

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


class OpenDataTests(TestCase):
    SNAP = {
        "asof": "2026-12-11",
        "companies": [
            {"code": "OI-1", "name": "Test AJ", "type": "nonfin", "stir": "123", "data_date": "2025-12-31",
             "region": "Toshkent shahri", "status": "Baholangan",
             "indicators": [
                 {"key": "debt_ebit", "value": 1.5, "source_type": "Hisoblangan", "period": "2025-12-31",
                  "source_url": "https://openinfo.uz/reports/jsc/annual/1", "unit": "x", "fetched_at": "2026-12-11"},
                 {"key": "current_ratio", "value": 0.8, "source_type": "Hisoblangan", "period": "2025-12-31",
                  "source_url": "https://openinfo.uz/reports/jsc/annual/1", "unit": "x"},
                 {"key": "net_margin", "value": 10, "source_type": "Hisoblangan", "period": "2025-12-31"},
                 {"key": "revenue_growth", "value": 20, "source_type": "Hisoblangan", "period": "2025-12-31"},
             ],
             "flags": [["Sof zarar", "R"]]},
            {"code": "CBU-b", "name": "Test bank", "type": "bank",
             "indicators": [{"key": "npl", "value": 3, "source_type": "Real"},
                            {"key": "equity_assets", "value": 12, "source_type": "Hisoblangan"}]},
        ],
    }

    def test_ingest_scores_and_sources(self):
        r = ingest_snapshot(self.SNAP)
        self.assertEqual(r["companies"], 2)
        c = APIClient()
        card = c.get("/api/aj-scoring/companies/OI-1/").json()["card"]
        # Qarz 90; likvidlik 20 (0.8 -> (0.8-0.5)/1.5); rentabellik 66.7; o'sish 100 -> 80% qamrov
        self.assertEqual(card["coverage"], 0.8)
        self.assertEqual({f["text"] for f in card["flags"]}, {"Sof zarar", "Joriy likvidlik 1 dan past"})
        self.assertEqual(card["real_share"], 1.0)
        src = c.get("/api/aj-scoring/companies/OI-1/sources/").json()
        self.assertEqual(src["sources"], ["https://openinfo.uz/reports/jsc/annual/1"])
        self.assertEqual(next(i for i in src["items"] if i["key"] == "debt_ebit")["fetched_at"], "2026-12-11")
        res = c.get("/api/aj-scoring/companies/?region=Toshkent shahri").json()
        self.assertEqual([x["id"] for x in res["results"]], ["OI-1"])

    @override_settings(DEBUG=True)
    def test_synthetic_separate_and_dropped_when_real_arrives(self):
        ingest_snapshot(self.SNAP)
        n = generate_real_gaps()
        self.assertEqual(n, 5)                       # bank: car, roa, roe, cost_income, lcr
        self.assertEqual(AJIndicator.objects.filter(source_type="Sintetik").count(), 0)
        real = APIClient().get("/api/aj-scoring/companies/CBU-b/").json()["card"]
        demo = APIClient().get("/api/aj-scoring/companies/CBU-b/?mode=demo").json()["card"]
        self.assertLess(real["coverage"], demo["coverage"])
        snap = {**self.SNAP, "companies": [dict(self.SNAP["companies"][1], indicators=self.SNAP["companies"][1]["indicators"]
                                                + [{"key": "roa", "value": 1.2, "source_type": "Hisoblangan"}])]}
        ingest_snapshot(snap)
        self.assertFalse(AJSyntheticIndicator.objects.filter(company__code="CBU-b", key="roa").exists())

    def test_simulation_variant_is_deterministic(self):
        c = AJCompany.objects.create(code="X1", name="X", company_type="nonfin")
        a, b, other = simulate(c, 1), simulate(c, 1), simulate(c, 2)
        self.assertEqual(a["score"], b["score"])
        self.assertNotEqual(a["seed"], other["seed"])
