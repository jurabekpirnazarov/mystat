# CLAUDE hisoboti

> CLAUDE.md shu faylni har sessiya boshida o'qishni talab qiladi. Fayl 2026-11-03 da yangidan yaratildi (oldin repoda yo'q edi).

## 0. Davom etish yo'riqnomasi
1. `git log` va `git status` ni ko'ring, 7-bo'limdagi oxirgi yozuv bilan solishtiring.
2. Frontend: `cd frontend && npx vite --host --port 5173`. Tekshiruv: `npx tsc --noEmit -p tsconfig.app.json`, `npx vitest run`.
3. Eski qobiq va bosh sahifani qaytarish: `VITE_LEGACY_UI=1`.

## 4. Bajarilgan ishlar
- **Variant P ("Shaffof xizmat pasporti") asosiy UI qilindi** (manba: `P — Shaffof xizmat pasporti (O asosida)-html.zip`, repo ildizida, git'ga kirmagan).
  - `frontend/src/theme/passport.css`: brend o'zgaruvchilari (`--btn`, `--p50…--p800`), animatsiyalar. Yuza/matn `--ds-*` dan, tungi rejim ishlaydi.
  - `frontend/src/components/passport/PassportShell.tsx`: bayroq chizig'i, yig'iladigan chap sidebar (`NAV_GROUPS` dan), header (6 bandli menyu, soat, qidiruv Ctrl+K, til, kirish/kabinet), footer. Mobilda `MobileSidebar`.
  - `frontend/src/pages/HomePassport.tsx`: hero + xizmat pasporti slayderi, eng ko'p foydalaniladigan 8 xizmat, barcha xizmatlar (soha tablari), hayotiy vaziyatlar, yordam bloki. Hammasi `serviceCatalog.ts` va `/portal/services/stats/` dan.
  - `MainLayout.tsx` va `HomePage.tsx` endi standart holatda yangi qobiq/sahifani beradi (`/cabinet` o'z qobig'ida qoladi).
  - `index.html`: Onest va IBM Plex Mono shriftlari qo'shildi.
- Tekshiruv: tsc va eslint toza, vitest 55/55, brauzerda `/` va `/spheres` ko'zdan kechirildi.

- **Tashqi savdo import/eksport tahlili (2026-11-19)**, kod o'zgartirilmadi:
  - Import 3 xil va bir-biriga mos emas: API `POST /trade-data/upload` (`trade_data_services.py`, `MONTH` ustuni + `year` parametri), admin `TradeDataExcelResource` (`GOD`='2022.M1', SITC level=4, product level=3, mavjud yil+davlat+mahsulot qatorlarini o'tkazib yuboradi), management command `trade_data` (`GOD`).
  - Eksport: `GET external-trade/trade-flows/export/?file=csv|xlsx` (10 000 qator limit, `X-Rows`/`X-Truncated`), frontend `api/tradeFlows.ts` ishlatadi. CSV/XLSX yaratilishi tekshirildi.
  - Lokal ishga tushirish: Postgres 16 (SQLite migratsiyada yiqiladi), `logs/` papkasi kerak, `.env` da `CLICK_*`, `MERCHANT_*`, `RETURN_URL` majburiy.

- **Tashqi savdo import/eksport tuzatildi (2026-11-27):**
  - `trade_data_services.py` qayta yozildi: kodlar matn sifatida o'qiladi (bosh nollar saqlanadi), CSV qo'llab-quvvatlanadi, yilni almashtirish bitta atomik transaksiyada (hamma qator rad etilsa eski ma'lumot saqlanadi), hisobotda `missing_codes` (qaysi kodlar topilmadi), `mode=replace|fill` (`fill`: bazada bor davr (oy+oqim) o'zgarmaydi, yo'qlari fayldan qo'shiladi).
  - `trade-flows/?compare_year=` : bir xil davr bo'yicha taqqoslash (`compare_value`, `compare_pct`, `compare.comparable`), `limit` 1000 gacha. Eksport: `year2` ustunlari, chegara 1 000 000 qator, XLSX `write_only`.
  - Frontend `TradeFlows.tsx`: taqqoslashda jadval, "Farq" ustuni, ogohlantirish, "Hammasi" tugmasi.

- **Korxona scoring (AJ) bo'limi qo'shildi (2026-12-11):**
  - Backend: `backend/apps/aj_scoring/` — `methodology.py` (Bank CAMELS, Sug'urta Solvency II, Nomoliyaviy Moody's/S&P; vaznlar, chegaralar, red flag qoidalari, `MODEL_VERSION=v1`), `engine.py` (sof hisoblash: chiziqli 0–100, foizli o'rin, kategoriya; yetishmagan ko'rsatkich tashlanadi; flag −3, ko'pi bilan −15; qamrov <60% bo'lsa harf yo'q), modellar `AJCompany/AJIndicator/AJFlag/AJScore` (ball model versiyasi bilan saqlanadi), 9 ta test.
  - API `/api/aj-scoring/`: `companies/`, `companies/<code>/`, `companies/<code>/simulate/` (POST, saqlanmaydi), `methodology/`. Real rejimda faqat Real/Hisoblangan manbalar hisobga olinadi, sintetik kompaniyalar ko'rinmaydi.
  - Buyruqlar: `load_aj_scoring --file aj.json [--replace]` (foydalanuvchi spetsifikatsiyasidagi JSON format), `aj_scoring_recompute`, `seed_aj_demo` (faqat DEBUG/SYNTHETIC_DATA da, "Namuna ..." to'qima kompaniyalar).
  - Frontend: `/aj-scoring` (`pages/AjScoring.tsx`, `api/ajScoring.ts`), katalogda xizmat 109. Demo rejim va simulyatsiya faqat staff yoki `AJ_SCORING_DEMO_PUBLIC=True` / DEBUG da.
- **AJ scoring: ochiq manbalardan real ma'lumot (2026-12-11):**
  - `collectors.py` + `collect_aj_open_data` buyrug'i: Openinfo API (`new-api.openinfo.uz/api/v2`, 653 faol AJ, yillik/choraklik Excel hisobotlar), CBU (banklar asosiy ko'rsatkichlari va NPL, 35 bank), NAPP (36 sug'urtachi, mukofot/to'lov/qayta sug'urta), UZSE (listing, ticker/ISIN). Snapshot `apps/aj_scoring/data/aj_open_data.json` (662 kompaniya), `load_aj_open_data` bilan bazaga.
  - Har bir qiymatda manba havolasi, davr, birlik, olingan sana; tekshiruvlar (balans tengligi, bo'sh hisobot, 10x o'zgarish, absurd qiymat) o'tmasa qiymat tashlanadi va "Tekshirish kerak". Yillik hisobot 2 yildan eski bo'lsa oxirgi choraklik yillikka keltiriladi.
  - Model spetsifikatsiya bo'yicha: bo'lakli chegaralar (debt/EBIT, foiz qoplash, qarz/kapital), mutlaq likvidlik, qamrov <30% ball yo'q, 30–59% indikativ; red flaglar kengaytirildi. `real_share` (ballning real qismi).
  - Sintetik: alohida `AJSyntheticIndicator` jadvali, `SYN_` panel (15 tarmoq × 6, seed 20261211), real kompaniyalarning bo'sh ko'rsatkichlari faqat demo rejimda; real qiymat kelganda sintetigi o'chadi. Simulyatsiya variantlari ("Boshqa variant"). API: `companies/<id>/sources/`, `synthetic/` (faqat ichki).
  - Natija (real rejim): bank 35 reyting (o'rtacha 65,7); sug'urta 31 reyting + 4 indikativ; nomoliyaviy 474 reyting + 26 indikativ + 91 ballsiz. 14 test o'tadi.
- **Shaxsiy scoring bo'limi (2026-12-11, faqat to'qima ma'lumot):**
  - Backend `apps/personal_scoring/`: `methodology.py` (7 omil, 27 ko'rsatkich, chegaralar, cheklovlar 90 kun → ≤54, ijro > 1 oylik daromad → ≤69, red flaglar, kiritilmagan belgilar), `engine.py` (sof hisoblash; kredit tarixi yo'q bo'lsa omil tashlanadi; tavsiyalar; ishlash tartibi), `synthetic.py` (300 uy xo'jaligi, urug'lar 20261211/20261212; kabinet uchun 6 demo shaxs A,B,C,D,E,E), modellar `PersonalAccessLog`, `PersonalDispute`. 12 test.
  - API `/api/personal-scoring/`: `methodology/`, `me/login|logout|score|sources|dispute/` (demo kirish sessiyada), `analytics/summary|sample|sample/<kod>/` (faqat ichki: ism/JShShIR yo'q, karta ochilishi jurnalga yoziladi). Faqat DEBUG, `SYNTHETIC_DATA` yoki `PERSONAL_SCORING_DEMO=True` da ochiq.
  - Frontend: `/personal-scoring` (kabinet, `PersonalScoringCabinet.tsx`), `/personal-scoring/platform` (tahlilchi sahifasi), katalogda xizmat 604.

## 5. Qolgan ishlar
- **AJ scoring:** audit xulosasi PDF'da, o'qilmaydi (Boshqaruv omili yo'q, nomoliyaviy qamrov 80%); bank CAR/LCR va sug'urta solvency/combined ochiq manbada topilmadi; stat.uz 403; tarmoq IFUT emas OKONX; qarzsiz kichik kompaniyalar 100 oladi (miqyos omili yo'q); alohida `sources`/`model_versions` jadvallari yo'q; davriy yangilash (cron), backtesting, mutaxassis tasdig'i, manbalar foydalanish shartlari, tarixiy dinamika, solishtirish, CSV/PDF eksport, `Ktut` ga STIR orqali ulash qolgan.
- **Shaxsiy scoring:** huquqiy xulosa (shaxsga doir ma'lumot, kredit axboroti, statistika siri); manba tizimlari bilan kelishuv va ulanish (kredit byurosi, MIB, soliq, INPS, kommunal, kadastr, banklar); OneID kirish va rozilik boshqaruvi; real jadvallar (persons, consents, person_facts, employment_history, credit_history, enforcement_cases, person_scores); real ma'lumotda vazn/chegaralarni tekshirish; guruhlar bo'yicha adolatlilik tekshiruvi; cheklov qoidalarini tasdiqlash; ball tarixi (oyma-oy); xavfsizlik tekshiruvi.
- `dwh` bazasiga (host `db`) cloud'dan ulanib bo'lmaydi, haqiqiy ma'lumot hali ko'rilmagan. Dump yoki kompyuter ulanishi kerak; keyin `mode=fill` bilan yuklash.
- Admin importi (`TradeDataExcelResource`) hali eski: kalit faqat (yil, davlat, mahsulot), `GOD` formati. Yagona servisga o'tkazish kerak.
- Import uchun avtomatik test yozilmagan (bosh nol, fill rejimi, atomiklik).
- Taqqoslashda `change_pct` (o'tgan yilga nisbatan) qisqartirilgan davr bilan hisoblanmaydi.
- **Xato:** `process_excel_file` `dtype_dict` ni ishlatmaydi, `pd.read_excel` kodlarni songa aylantiradi (`'010121'` -> `10121`), natijada barcha qatorlar `missing_map` bilan rad etiladi. `dtype=str` kerak.
- **Xato:** yil eski ma'lumotlari pool'dan oldin o'chiriladi va transaksiya yo'q: import yiqilsa, yil bo'sh qoladi. Xato qatorlar (noma'lum davlat) jimgina tashlanadi, fayl bo'yicha hisobot yo'q.
- `services/excel_to_sqlite.py` hech qayerda ishlatilmaydi va modellarga mos emas (`name_uz_lat`, `country_group` FK; modelda `name_uz`, M2M). O'chirish yoki tuzatish kerak.
- Admin: `admin/trade_data.py` ham `TradeData` ni ro'yxatdan o'tkazadi (ishlatilmaydi, `tradedata_admin.py` yuklanadi). Resource'da `print` va `skip_unchanged` ishlatilgan, kalit faqat (yil, davlat, mahsulot), shu sababli oy/yo'nalish/SITC farqli qatorlar yo'qoladi.
- `common.SiteSettings.main_server_client_id/secret` da `max_length` yo'q (SQLite check xatosi).
- Mockup'dagi soxta bloklar (jonli hodisalar lentasi, ko'rsatkichlar tikeri) ataylab olinmadi: ular uchun haqiqiy ma'lumot manbasi kerak.
- Ichki sahifalar (`/spheres`, `/service/:n`, `/check` va b.) yangi qobiq ichida ishlaydi, lekin kartalari hali eski uslubda. Birma-bir yangilash kerak.
- Mobil ko'rinish va tungi rejim brauzerda tekshirilmagan.
- Palitra tanlagich (18 variant) kiritilmagan, faqat "Bayroq ko'ki".
- Eski `HomePageV2`, `PublicLayout` fayllari hali o'chirilmagan.

## 7. Sessiyalar jurnali
- **2026-11-03:** Variant P asosiy UI qilindi (4-bo'limga qarang). Commit qilinmagan, branch `feat/mobil-ilova-demo`.
- **2026-11-19:** Tashqi savdo import/eksport tahlil qilindi, frontend (5173) va backend (8000, Postgres 16) lokal ishga tushirildi (4 va 5-bo'limlarga qarang).
- **2026-11-27:** Import servisi, `trade-flows` taqqoslash va eksport tuzatildi; dwh ulanishi bloklangan (5-bo'lim).
- **2026-12-02:** Server (`172.30.30.30`) cloud'dan ochilmaydi (8085, 8929 GitLab, `db`). Server kodi: GitHub `claude/wizardly-einstein-zhwkoi` (`f40e98c`, DWH asosi; DWH keyin `jurabekpirnazarov/dwh` ga ko'chgan, unga ruxsat yo'q). Siz bergan `dwh`/`prod` bazasi shu DWH stekiniki (tashqi port 5440). Umumiy tahlil va keyingi qadamlar suhbatda.
- **2026-12-11:** Korxona scoring (AJ) bo'limi qo'shildi (4-bo'lim), demo ma'lumot bilan lokal ishga tushirildi; real `aj.json` kutilmoqda.
- **2026-12-11 (2):** AJ scoring ochiq manbalardan (Openinfo, CBU, NAPP, UZSE) real ma'lumot bilan to'ldirildi, spetsifikatsiya qoidalari kiritildi (4 va 5-bo'lim).
- **2026-12-11 (3):** Korxona scoring statik nusxasi claude.ai artifact sifatida e'lon qilindi; Shaxsiy scoring bo'limi (to'qima ma'lumot bilan) qo'shildi (4 va 5-bo'lim).
- **2026-12-12:** Loyiha SQLite bilan ham ishlaydi (0026 migratsiya tuzatildi); lokal ishga tushirish yo'riqnomasi `docs/LOKAL_ISHGA_TUSHIRISH.md`.
