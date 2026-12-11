"""Ochiq manbalardan AJ ma'lumotini yig'ish.

Manbalar:
- Openinfo (new-api.openinfo.uz): AJlar reestri (STIR, OKPO, SOATO, holat) va moliyaviy hisobotlar (Excel).
- Markaziy bank (cbu.uz): banklar kesimida aktiv, kredit, kapital, depozit, muammoli kreditlar (NPL).
- NAPP (napp.uz): sug'urta kompaniyalari kesimida mukofot, qayta sug'urta, to'lovlar.
- UZSE (uzse.uz): listing ro'yxati (ticker, ISIN).

Natija — `snapshot` lug'ati (services.ingest_snapshot qabul qiladi). Har bir son manbasi, davri va birligi bilan.
Tarmoq so'rovlari `cache_dir` ga yoziladi, qayta ishga tushirishda qaytadan yuklanmaydi.
"""
import datetime as dt
import hashlib
import html
import io
import json
import logging
import re
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import openpyxl

log = logging.getLogger(__name__)

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"
OPENINFO_API = "https://new-api.openinfo.uz/api/v2"
CBU_BANKSTATS = "https://cbu.uz/uz/statistics/bankstats/"
NAPP_STATS = "https://napp.uz/uz/pages/statistics-and-analysis-for-im"
UZSE_LISTING = "https://uzse.uz/isu_infos/?locale=uz"

REGIONS = {  # SOATO birinchi 4 raqami
    "1703": "Andijon viloyati", "1706": "Buxoro viloyati", "1708": "Jizzax viloyati",
    "1710": "Qashqadaryo viloyati", "1712": "Navoiy viloyati", "1714": "Namangan viloyati",
    "1718": "Samarqand viloyati", "1722": "Surxondaryo viloyati", "1724": "Sirdaryo viloyati",
    "1726": "Toshkent shahri", "1727": "Toshkent viloyati", "1730": "Farg'ona viloyati",
    "1733": "Xorazm viloyati", "1735": "Qoraqalpog'iston Respublikasi",
}


class Fetcher:
    def __init__(self, cache_dir, delay=0.3, refresh=False):
        self.cache = Path(cache_dir)
        self.cache.mkdir(parents=True, exist_ok=True)
        self.delay = delay
        self.refresh = refresh

    def get(self, url, binary=False):
        key = hashlib.sha1(url.encode()).hexdigest()
        path = self.cache / key
        if path.exists() and not self.refresh:
            data = path.read_bytes()
        else:
            last = None
            for attempt in range(3):
                try:
                    req = urllib.request.Request(url, headers={"User-Agent": UA})
                    with urllib.request.urlopen(req, timeout=90) as r:
                        data = r.read()
                    break
                except Exception as e:  # noqa: BLE001 - tarmoq xatosi qayta uriniladi
                    last = e
                    time.sleep(2 * (attempt + 1))
            else:
                raise last
            path.write_bytes(data)
            time.sleep(self.delay)
        return data if binary else data.decode("utf-8", errors="ignore")

    def json(self, url):
        return json.loads(self.get(url))


# ---------------- yordamchi ----------------

def _num(v):
    if v is None or v == "":
        return None
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return float(str(v).replace(" ", "").replace(",", "."))
    except ValueError:
        return None


def norm_name(s):
    """Nomlarni solishtirish uchun: tirnoq, tashkiliy shakl va umumiy so'zlarsiz."""
    s = (s or "").lower()
    s = re.sub(r"[«»\"“”„'‘’ʼʻ`´<>()]", " ", s)
    s = s.replace("o‘", "o").replace("g‘", "g")
    s = re.sub(r"([a-z])bank\b", r"\1 bank", s)  # "Trastbank" = "Trast bank"
    stop = {"aj", "atb", "xatb", "atib", "aitb", "at", "xab", "ab", "aо", "ао", "ak", "mchj", "xk", "qk", "jsc",
            "bank", "banki", "банк", "aksiyadorlik", "jamiyati", "tijorat", "kompaniyasi", "kompaniya", "sug", "urta",
            "sugurta", "insurance", "eisk", "chet", "el", "kapitali", "ishtirokidagi", "ochiq", "turdagi", "uzbekistan",
            "o", "zbekiston", "ozbekiston", "acб", "ао", "mmt", "mikromoliya", "tashkiloti"}
    words = [w for w in re.split(r"[^a-z0-9а-яё]+", s) if w and w not in stop]
    return " ".join(words)


def _match(name, candidates):
    """name -> eng mos nomzod (normallashgan so'zlar to'plami bo'yicha)."""
    a = set(norm_name(name).split())
    if not a:
        return None
    best, best_score = None, 0.0
    for c, cname in candidates:
        b = set(norm_name(cname).split())
        if not b:
            continue
        score = len(a & b) / len(a | b)
        if score > best_score:
            best, best_score = c, score
    return best if best_score >= 0.5 else None


def _rows(ws):
    for r in ws.iter_rows(values_only=True):
        yield [c for c in r]


# ---------------- Openinfo ----------------

def openinfo_orgs(f):
    out, page = [], 1
    while True:
        d = f.json(f"{OPENINFO_API}/organizations/organizations/?page_size=100&page={page}")
        out += d["results"]
        if not d.get("next"):
            return out
        page += 1


def openinfo_reports(f, org_id):
    d = f.json(f"{OPENINFO_API}/reports/unified-financial-reports/?page=1&page_size=40&organization={org_id}")
    return d.get("results") or []


def pick_report(reports, kind):
    """Eng yangi NSBU hisobot: kind='annual' yoki 'quarter' yoki 'any'."""
    for r in reports:  # API sanasi bo'yicha kamayish tartibida beradi
        p = r.get("properties") or {}
        if r.get("report_type") != "NSBU" or not r.get("excel_url"):
            continue
        if kind == "any" or p.get("report_type") == kind:
            return r
    return None


def parse_coded_report(data):
    """Openinfo AJ/sug'urta hisobot Excel'i: qator kodi -> qiymatlar.

    Balans (form 1): code -> (boshi, oxiri). Moliyaviy natija (form 2): code -> (o'tgan yil, joriy) — daromad minus xarajat.
    """
    ws = openpyxl.load_workbook(io.BytesIO(data), data_only=True, read_only=True).worksheets[0]
    meta, bal, pnl, section = {}, {}, {}, None
    for r in _rows(ws):
        cells = [c for c in r if c not in (None, "")]
        if not cells:
            continue
        first = str(cells[0])
        if "ГОДОВОЙ ОТЧЕТ" in first:
            meta["annual"] = True
        if first.startswith("Дата отчетности") and len(cells) > 1:
            meta["date"] = str(cells[1])[:10]
        if first.startswith("Период квартала") and len(cells) > 1:
            meta["quarter"] = int(_num(cells[1]) or 0)
        if "форма № 1" in first:
            section = "bal"
        elif "форма № 2" in first:
            section = "pnl"
        if len(cells) < 3 or not re.fullmatch(r"\d{3,4}", str(cells[1]).strip()):
            continue
        code, nums = str(cells[1]).strip(), [_num(x) for x in cells[2:]]
        if section == "bal" and len(nums) >= 2:
            bal[code] = (nums[0], nums[1])
        elif section == "pnl" and len(nums) >= 4:
            pnl[code] = ((nums[0] or 0) - (nums[1] or 0), (nums[2] or 0) - (nums[3] or 0))
    return meta, bal, pnl


def parse_bank_report(data):
    """Openinfo bank hisobot Excel'i (ruscha yorliqlar bo'yicha)."""
    ws = openpyxl.load_workbook(io.BytesIO(data), data_only=True, read_only=True).worksheets[0]
    meta, vals = {}, {}
    labels = {
        "assets": "14. Итого активов", "equity": "30. Итого собственного капитала",
        "nii": "3. ЧИСТЫЕ ПРОЦЕНТНЫЕ ДОХОДЫ ДО", "nonint_inc": "е. Итого беспроцентных доходов",
        "nonint_exp": "е. Итого беспроцентных расходов", "opex": "з. Итого операционных расходов",
        "net_profit": "11. ЧИСТАЯ ПРИБЫЛЬ",
    }
    for r in _rows(ws):
        cells = [c for c in r if c not in (None, "")]
        if not cells:
            continue
        first = str(cells[0]).strip()
        if "ГОДОВОЙ ОТЧЕТ" in first:
            meta["annual"] = True
        if first.startswith("Дата отчетности") and len(cells) > 1:
            meta["date"] = str(cells[1])[:10]
        if first.startswith("Период квартала") and len(cells) > 1:
            meta["quarter"] = int(_num(cells[1]) or 0)
        for k, lab in labels.items():
            if k not in vals and first.startswith(lab):
                vals[k] = [_num(x) for x in cells[1:] if _num(x) is not None]
    return meta, vals


def _months(meta):
    if meta.get("annual"):
        return 12
    q = meta.get("quarter") or 0
    return 3 * q if q in (1, 2, 3, 4) else None


def _pct(a, b):
    return round(a / b * 100, 2) if a is not None and b not in (None, 0) else None


def _avg(a, b):
    xs = [x for x in (a, b) if x is not None]
    return sum(xs) / len(xs) if xs else None


def nonfin_indicators(meta, bal, pnl, k=1.0):
    """Nomoliyaviy model ko'rsatkichlari (milliy standart, ming so'm).

    Qaytaradi: (ko'rsatkichlar {kod: qiymat}, flaglar [matn], xom satrlar, tekshiruv izohlari [matn]).
    Tekshiruv o'tmasa ko'rsatkichlar bo'sh qaytadi (NULL), izohda sababi yoziladi.
    k — choraklik hisobot oqimlarini (tushum, foyda, foizlar) yillikka keltirish koeffitsiyenti.
    """
    g = lambda c, i=1: (bal.get(c) or (None, None))[i]  # noqa: E731
    p = lambda c, i=1: (pnl.get(c) or (None, None))[i]  # noqa: E731
    rev, rev_prev = p("010"), p("010", 0)
    op = p("100")
    interest = -(p("180") or 0) if p("180") is not None else None
    np_ = p("270")
    if k != 1.0:
        op = op * k if op is not None else None
        interest = interest * k if interest is not None else None
        np_ = np_ * k if np_ is not None else None
        rev = rev * k if rev is not None else None
        rev_prev = rev_prev * k if rev_prev is not None else None
    eq, eq0 = g("480"), g("480", 0)
    assets, liab_eq = g("400"), g("780")
    liab = g("770")
    debt = sum(x or 0 for x in (g("570"), g("580"), g("730"), g("740"), g("750")))
    ca, cl = g("390"), g("600")
    cash = (g("320") or 0) + (g("370") or 0)
    raw = {"revenue": rev, "revenue_prev": rev_prev, "operating_profit": op, "interest_expense": interest,
           "net_profit": np_, "equity": eq, "debt": debt, "total_assets": assets, "liabilities": liab,
           "current_assets": ca, "current_liabilities": cl, "unit": "ming so'm"}
    checks = []
    if not any(v for v in (assets, rev, eq, np_)):
        checks.append("Hisobot to'ldirilmagan (asosiy satrlar nol yoki bo'sh)")
    elif assets and liab_eq and abs(assets - liab_eq) > max(1.0, 0.01 * abs(assets)):
        checks.append("Aktivlar passivga teng emas (balans tekshiruvi o'tmadi)")
    if checks:
        return {}, [], raw, checks

    out, flags = {}, []
    if op is not None:
        if debt == 0 and op > 0:
            out["debt_ebit"] = 0.0
        elif op > 0:
            out["debt_ebit"] = round(debt / op, 2)
    if op is not None and interest:
        out["interest_cover"] = round(op / interest, 2)
    if eq is not None and eq > 0:
        out["debt_capital"] = _pct(debt, debt + eq)
    if rev and np_ is not None and rev > 0:
        out["net_margin"] = _pct(np_, rev)
    if np_ is not None and eq and eq > 0:
        out["roe"] = _pct(np_, eq)
    if ca is not None and cl:
        out["current_ratio"] = round(ca / cl, 2)
        out["abs_liq"] = round(cash / cl, 3)
    if rev is not None and rev_prev and rev_prev > 0:
        ratio = rev / rev_prev
        if ratio > 10 or ratio < 0.1:
            checks.append("Tushum o'tgan yilga nisbatan 10 baravardan ko'p o'zgargan (o'sish ko'rsatkichi qo'lda ko'riladi)")
        else:
            out["revenue_growth"] = round((ratio - 1) * 100, 2)

    # G'ayritabiiy nisbatlar (juda kichik maxraj) ballga kirmaydi, qo'lda ko'riladi
    bounds = {"net_margin": 500, "roe": 500, "current_ratio": 50, "abs_liq": 20, "interest_cover": 1000, "debt_ebit": 100}
    for k, lim in bounds.items():
        if k in out and abs(out[k]) > lim:
            checks.append(f"{k} = {out.pop(k)}: g'ayritabiiy qiymat (kichik maxraj), qo'lda ko'riladi")
    if "debt_capital" in out and out["debt_capital"] < 0:
        checks.append("Qarz satrlari manfiy: qarz/kapital hisoblanmadi")
        out.pop("debt_capital")

    if np_ is not None and np_ < 0:
        flags.append("Sof zarar")
    if op is not None and op < 0:
        flags.append("Asosiy faoliyatdan zarar")
    if assets and liab is not None and liab / assets > 0.85:
        flags.append("Majburiyatlar aktivlarning 85% idan ortiq")
    if eq is not None and eq < 0:
        flags.append("Xususiy kapital manfiy")
    return out, flags, raw, checks


# ---------------- CBU ----------------

def _cbu_file(f, title_part):
    """Bank statistikasi ro'yxati oy filtri bilan chiqadi: joriy oydan orqaga qarab qidiriladi."""
    today = dt.date.today()
    y, m = today.year, today.month
    for _ in range(4):
        url = (f"{CBU_BANKSTATS}?arFilter_ff%5BSECTION_ID%5D=3504&year={y}&month={m}&set_filter=Y")
        found = _cbu_find(f, f.get(url), title_part)
        if found:
            return found
        y, m = (y, m - 1) if m > 1 else (y - 1, 12)
    raise RuntimeError(f"CBU: '{title_part}' jadvali topilmadi")


def _cbu_find(f, page, title_part):
    for href, text in re.findall(r'href="(/uz/statistics/bankstats/\d+/)"[^>]*>(.*?)</a>', page, re.S):
        t = html.unescape(re.sub(r"<[^>]+>|\s+", " ", text))
        if title_part.lower() in t.lower():
            detail = f.get("https://cbu.uz" + href)
            m = re.search(r'href="([^"]+\.xlsx)"', detail, re.I)
            if m:
                return "https://cbu.uz" + m.group(1), "https://cbu.uz" + href
    return None


def _date_from_title(title):
    m = re.search(r"(\d{4})-yil (\d{1,2})-(\w+)", title or "")
    months = {"yanvar": 1, "fevral": 2, "mart": 3, "aprel": 4, "may": 5, "iyun": 6, "iyul": 7, "avgust": 8,
              "sentabr": 9, "oktabr": 10, "noyabr": 11, "dekabr": 12}
    if m and m.group(3).lower() in months:
        return dt.date(int(m.group(1)), months[m.group(3).lower()], int(m.group(2))).isoformat()
    return None


def cbu_banks(f):
    """{bank nomi: {assets, loans, capital, deposits, npl_amount, npl_share, date, url}} (mlrd. so'm)."""
    banks = {}
    url, page = _cbu_file(f, "Tijorat banklari faoliyatining asosiy ko")
    ws = openpyxl.load_workbook(io.BytesIO(f.get(url, binary=True)), data_only=True).worksheets[0]
    rows = list(_rows(ws))
    date = _date_from_title(str(rows[0][0]))
    for r in rows:
        if isinstance(r[0], (int, float)) and r[1]:
            banks[str(r[1]).strip()] = {"assets": _num(r[2]), "loans": _num(r[4]), "capital": _num(r[6]),
                                       "deposits": _num(r[8]), "date": date, "url": page}
    url2, page2 = _cbu_file(f, "Tijorat banklarining muammoli kreditlari")
    ws = openpyxl.load_workbook(io.BytesIO(f.get(url2, binary=True)), data_only=True).worksheets[0]
    for r in _rows(ws):
        if isinstance(r[0], (int, float)) and r[1]:
            name = _match(str(r[1]), [(k, k) for k in banks]) or str(r[1]).strip()
            b = banks.setdefault(name, {"date": date})
            b.update({"npl_amount": _num(r[3]), "npl_share": _num(r[4]), "npl_url": page2})
    return banks


# ---------------- NAPP ----------------

def napp_insurers(f):
    """{kompaniya nomi: {gross, ceded, net, payouts, date, url}} (mln. so'm, yil boshidan)."""
    page = f.get(NAPP_STATS)
    links = re.findall(r'href="([^"]+\.xlsx)"', page)
    if not links:
        raise RuntimeError("NAPP: xlsx topilmadi")
    href = html.unescape(links[-1])  # sahifada eng oxirgi davr pastda turadi
    url = "https://napp.uz" + urllib.parse.quote(href) if href.startswith("/") else href
    wb = openpyxl.load_workbook(io.BytesIO(f.get(url, binary=True)), data_only=True)
    out, date = {}, None

    def add(sheet, fields):
        nonlocal date
        ws = wb[sheet]
        for r in _rows(ws):
            if date is None:
                ds = [c for c in r if isinstance(c, dt.datetime)]
                if len(ds) >= 2:
                    date = ds[1].date()
            if isinstance(r[0], (int, float)) and r[1]:
                name = re.sub(r"\s+", " ", str(r[1]).replace("*", "")).strip()
                name = next((k for k in out if norm_name(k) == norm_name(name)), name)
                d = out.setdefault(name, {"gross": 0.0, "ceded": 0.0, "net": 0.0, "payouts": 0.0})
                for k, col in fields.items():
                    d[k] += _num(r[col]) or 0.0

    for sh in ("2.1", "2.2"):  # umumiy va hayot sohasi mukofotlari: joriy yil ustunlari
        add(sh, {"net": 3, "ceded": 6, "gross": 12})
    for sh in ("2.5", "2.6"):  # to'lovlar
        add(sh, {"payouts": 3})
    for d in out.values():
        d["date"] = date.isoformat() if date else None
        d["url"] = NAPP_STATS
    return out


# ---------------- UZSE ----------------

def uzse_listing(f):
    page = f.get(UZSE_LISTING)
    table = re.findall(r"<table.*?</table>", re.sub(r"<script.*?</script>", "", page, flags=re.S), re.S)
    out = []
    if not table:
        return out
    for tr in re.findall(r"<tr.*?</tr>", table[0], re.S)[1:]:
        c = [html.unescape(re.sub(r"<[^>]+>|\s+", " ", x)).strip() for x in re.findall(r"<t[hd].*?</t[hd]>", tr, re.S)]
        if len(c) >= 9:
            out.append({"name": c[1], "category": c[2], "ticker": c[3], "isin": c[4], "listing_date": c[5]})
    return out


# ---------------- yig'ish ----------------

BANK_OKONX = {96120, 96130}
INS_OKONX = {96210, 96220}


def collect(cache_dir, workers=4, limit=None, progress=print):
    f = Fetcher(cache_dir)
    asof = dt.date.today().isoformat()

    progress("Openinfo: AJlar reestri...")
    orgs = [o for o in openinfo_orgs(f) if o.get("status_from_stat_uz") == "active"]
    if limit:
        orgs = orgs[:limit]
    progress(f"  faol AJlar: {len(orgs)}")

    progress("Markaziy bank: banklar kesimidagi ko'rsatkichlar...")
    banks = cbu_banks(f)
    progress(f"  banklar: {len(banks)}")
    progress("NAPP: sug'urta kompaniyalari...")
    insurers = napp_insurers(f)
    progress(f"  sug'urtachilar: {len(insurers)}")
    progress("UZSE: listing...")
    listing = uzse_listing(f)
    by_ticker = {x["ticker"]: x for x in listing}
    progress(f"  listing qog'ozlari: {len(listing)}")

    org_cands = [(o["id"], o.get("full_name_text") or o.get("short_name_text")) for o in orgs]
    org_by_id = {o["id"]: o for o in orgs}
    bank_org = {b: _match(b, [(o["id"], o.get("short_name_text") or "") for o in orgs
                              if (o.get("okonx") in BANK_OKONX or "bank" in (o.get("short_name_text") or "").lower())]
                          ) for b in banks}
    ins_org = {i: _match(i, [(o["id"], o.get("short_name_text") or "") for o in orgs
                             if o.get("okonx") in INS_OKONX or "sug" in (o.get("short_name_text") or "").lower()
                             or "insur" in (o.get("short_name_text") or "").lower()]) for i in insurers}
    used = {v for v in list(bank_org.values()) + list(ins_org.values()) if v}

    def reports_for(oid):
        try:
            return oid, openinfo_reports(f, oid)
        except Exception as e:  # noqa: BLE001
            log.warning("Openinfo hisobotlar %s: %s", oid, e)
            return oid, []

    progress("Openinfo: hisobotlar ro'yxati...")
    with ThreadPoolExecutor(workers) as ex:
        reports = dict(ex.map(reports_for, [o["id"] for o in orgs]))

    def org_fields(o):
        tick = (o.get("exchange_ticket_name") or "").replace(";", ",").split(",")[0].strip()
        if not re.fullmatch(r"[A-Z0-9]{2,12}", tick):  # ba'zan maydonga matn yozilgan ("listingdan chiqarilgan" va h.k.)
            tick = ""
        lst = by_ticker.get(tick)
        soato = str(o.get("soato") or "")
        return {
            "stir": str(o.get("inn") or ""), "ticker": tick if tick not in ("-", "0", "None") else "",
            "isin": (lst or {}).get("isin", ""), "region": REGIONS.get(soato[:4], ""),
            "okonx": o.get("okonx"), "openinfo_id": o["id"], "listed": bool(o.get("is_listing")),
        }

    def ind(key, value, source, period, url, unit="", standard=""):
        return {"key": key, "value": value, "source_type": source, "period": period, "source_url": url,
                "unit": unit, "standard": standard, "fetched_at": asof}

    companies = []

    # Banklar: CBU + Openinfo bank hisobotidan daromadlilik
    for name, b in banks.items():
        oid = bank_org.get(name)
        o = org_by_id.get(oid)
        rec = {"code": f"CBU-{norm_name(name).replace(' ', '-')[:20] or 'bank'}", "name": name, "type": "bank",
               "sector": "Bank xizmatlari", "status": "Faol", "data_date": b.get("date"), "indicators": [], "flags": []}
        if o:
            rec.update(org_fields(o))
            rec["code"] = f"OI-{o['id']}"
            rec["name"] = o.get("short_name_text") or name
            rec["sector"] = "Bank xizmatlari" + (f" · {rec['region']}" if rec.get("region") else "")
        d = b.get("date")
        if b.get("assets"):
            rec["indicators"].append(ind("total_assets", round(b["assets"], 1), "Real", d, b["url"], "mlrd. so'm"))
        if b.get("assets") and b.get("capital"):
            rec["indicators"].append(ind("equity_assets", _pct(b["capital"], b["assets"]), "Hisoblangan", d, b["url"], "%"))
        if b.get("loans") and b.get("deposits"):
            rec["indicators"].append(ind("loans_deposits", _pct(b["loans"], b["deposits"]), "Hisoblangan", d, b["url"], "%"))
        if b.get("npl_share") is not None:
            rec["indicators"].append(ind("npl", round(b["npl_share"] * 100, 2), "Real", d, b.get("npl_url"), "%"))
        if o:
            rep = pick_report(reports.get(o["id"], []), "any")
            if rep and (rep.get("properties") or {}).get("org_type") == "bank":
                try:
                    meta, v = parse_bank_report(f.get(rep["excel_url"], binary=True))
                    months = _months(meta)
                    k = 12 / months if months else None
                    period = meta.get("date")
                    url = rep.get("report_link") or rep["excel_url"]
                    a = v.get("assets") or []
                    e = v.get("equity") or []
                    npf = (v.get("net_profit") or [None])[-1]
                    if k and npf is not None and a:
                        rec["indicators"].append(ind("roa", _pct(npf * k, _avg(a[0], a[-1])), "Hisoblangan", period, url, "%", "Milliy"))
                    if k and npf is not None and e and _avg(e[0], e[-1]) and _avg(e[0], e[-1]) > 0:
                        rec["indicators"].append(ind("roe", _pct(npf * k, _avg(e[0], e[-1])), "Hisoblangan", period, url, "%", "Milliy"))
                    inc = sum(x for x in ((v.get("nii") or [0])[-1], (v.get("nonint_inc") or [0])[-1]) if x) - ((v.get("nonint_exp") or [0])[-1] or 0)
                    if inc > 0 and v.get("opex"):
                        rec["indicators"].append(ind("cost_income", _pct(v["opex"][-1], inc), "Hisoblangan", period, url, "%", "Milliy"))
                except Exception as ex_:  # noqa: BLE001
                    log.warning("Bank hisobot %s: %s", name, ex_)
        companies.append(rec)

    # Sug'urta: NAPP + Openinfo yillik hisobotidan ROE
    for name, s in insurers.items():
        oid = ins_org.get(name)
        o = org_by_id.get(oid)
        clean = re.sub(r"\s+", " ", name.replace('"', "")).strip()
        rec = {"code": f"NAPP-{norm_name(name).replace(' ', '-')[:20] or 'ins'}", "name": clean, "type": "insurer",
               "sector": "Sug'urta", "status": "Faol", "data_date": s.get("date"), "indicators": [], "flags": []}
        if o:
            rec.update(org_fields(o))
            rec["code"] = f"OI-{o['id']}"
            rec["name"] = o.get("short_name_text") or clean
            rec["sector"] = "Sug'urta" + (f" · {rec['region']}" if rec.get("region") else "")
        d, url = s.get("date"), s.get("url")
        if s["gross"] > 0:
            rec["indicators"].append(ind("premiums", round(s["gross"], 1), "Real", d, url, "mln. so'm"))
            rec["indicators"].append(ind("reinsurance_share", _pct(s["ceded"], s["gross"]), "Hisoblangan", d, url, "%"))
        if s["net"] > 0:
            rec["indicators"].append(ind("loss_ratio", _pct(s["payouts"], s["net"]), "Hisoblangan", d, url, "%"))
        if o:
            rep = pick_report(reports.get(o["id"], []), "annual")
            if rep:
                try:
                    meta, bal, pnl = parse_coded_report(f.get(rep["excel_url"], binary=True))
                    np_ = (pnl.get("320") or (None, None))[1]
                    eq = bal.get("570") or (None, None)
                    avg_eq = _avg(*eq)
                    if np_ is not None and avg_eq and avg_eq > 0:
                        rec["indicators"].append(ind("roe", _pct(np_, avg_eq), "Hisoblangan", meta.get("date"),
                                                     rep.get("report_link") or rep["excel_url"], "%", "Milliy"))
                except Exception as ex_:  # noqa: BLE001
                    log.warning("Sug'urta hisobot %s: %s", name, ex_)
        companies.append(rec)

    # Qolgan faol AJlar: Openinfo yillik hisobotidan nomoliyaviy model
    rest = [o for o in orgs if o["id"] not in used
            and o.get("okonx") not in BANK_OKONX | INS_OKONX]

    def nonfin(o):
        rec = {"code": f"OI-{o['id']}", "name": o.get("short_name_text") or o.get("full_name_text"), "type": "nonfin",
               "status": "Faol", "indicators": [], "flags": [], **org_fields(o)}
        rec["sector"] = " · ".join(x for x in (f"OKONX {o['okonx']}" if o.get("okonx") else "", rec.get("region")) if x)
        reps = reports.get(o["id"], [])
        rep = pick_report(reps, "annual")
        quarter = pick_report(reps, "quarter")
        if not (rep or quarter):
            rec["status"] = "Hisobot yo'q"
            return rec
        note = None
        try:
            meta, bal, pnl = parse_coded_report(f.get(rep["excel_url"], binary=True)) if rep else ({}, {}, {})
            year = int((meta.get("date") or "0")[:4] or 0)
            if quarter and year < int(asof[:4]) - 2:
                # Yillik hisobot eski: oxirgi choraklik hisobot yillikka keltirib ishlatiladi
                qmeta, qbal, qpnl = parse_coded_report(f.get(quarter["excel_url"], binary=True))
                if _months(qmeta):
                    note = (f"Yillik hisobot eski ({meta.get('date') or 'yo`q'}): {qmeta.get('date')} holatidagi "
                            f"choraklik hisobot yillikka keltirildi")
                    rep, meta, bal, pnl = quarter, qmeta, qbal, qpnl
        except Exception as e:  # noqa: BLE001
            log.warning("Hisobot %s: %s", o["id"], e)
            rec["status"] = "Hisobotni o'qib bo'lmadi"
            return rec
        if not rep or (rep.get("properties") or {}).get("org_type") != "jsc":
            rec["status"] = "Hisobot yo'q"
            return rec
        months = _months(meta) or 12
        values, flags, raw, checks = nonfin_indicators(meta, bal, pnl, k=12 / months)
        if note:
            checks.insert(0, note)
        url = rep.get("report_link") or rep["excel_url"]
        period = meta.get("date")
        rec["data_date"] = period
        rec["raw"] = raw
        rec["checks"] = checks
        rec["report"] = {"url": url, "excel_url": rep["excel_url"], "published": rep.get("pub_date")}
        units = {"net_margin": "%", "roe": "%", "revenue_growth": "%", "debt_capital": "%"}
        for k, v in values.items():
            if v is not None:
                rec["indicators"].append(ind(k, v, "Hisoblangan", period, url, units.get(k, "x"), "Milliy"))
        if not any(r.get("report_type") == "Audition" for r in reports.get(o["id"], [])):
            flags.append("Audit xulosasi Openinfo'da e'lon qilinmagan")
        rec["flags"] = [[t, "R"] for t in flags]
        if checks and not rec["indicators"]:
            rec["status"] = "Tekshirish kerak"
            return rec
        rec["status"] = "Baholangan" if rec["indicators"] else "Ko'rsatkich yo'q"
        return rec

    progress(f"Openinfo: {len(rest)} ta AJ yillik hisoboti...")
    with ThreadPoolExecutor(workers) as ex:
        companies += list(ex.map(nonfin, rest))

    return {
        "asof": asof,
        "model": "aj_scoring v1",
        "sources": {
            "openinfo": OPENINFO_API, "cbu": CBU_BANKSTATS, "napp": NAPP_STATS, "uzse": UZSE_LISTING,
        },
        "notes": [
            "Openinfo hisobotlari milliy standart (NSBU) bo'yicha, birlik ming so'm.",
            "Bank ROA/ROE oxirgi choraklik hisobotdan yillikka keltirilgan.",
            "Audit xulosasi PDF ko'rinishida, avtomatik o'qilmaydi (Boshqaruv omili hisobga kirmaydi).",
        ],
        "companies": companies,
    }
