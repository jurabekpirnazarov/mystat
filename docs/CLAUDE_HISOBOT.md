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

- **"Ishlab chiqarish: xomashyo va hamkorlar" mahsulot sahifasi** (`MAHSULOT_SAHIFA_DIZAYN.md`, XH-01…XH-12), xizmat № 903, `/production/:slug`.
  - Backend: `backend/apps/production/` — katalog `data/products.json` dan, API `/api/production/products/…` (ro'yxat, sahifa, `unlock/`, `contacts/`, `estimate.xlsx`). Ochish hamyondan (`CreditPrice production_contacts`, standart 30 000 so'm, migratsiya `credits/0007`), 24 soat (`PRODUCTION_UNLOCK_HOURS`), alohida model yo'q — hamyondagi oxirgi `spend` yozuvi. Ro'yxat bo'sh bo'lsa pul yechilmaydi. 9 ta test.
  - Frontend: `--xh-*` tokenlari (`theme/tokens.css`, tungi rejim bilan), `pages/production/ProductPage.tsx`, `components/production/*`. Biznes pasport PDF — `exportElementToPdf`, smeta Excel — backend.

- **Scoring sahifalari mahsulot sahifasi dizayniga o'tkazildi.** Umumiy qismlar `frontend/src/components/xh/` (XhShell, XhHero, XhKpi, XhCard, XhTabs, tugma klasslari).
  - `/company/:stir` (korxona profili va bali): teal qobiq, hero'da ball kartasi, 4 ta KPI (ball, sinf, to'liqlik, real manbadan), segment tablar. `LockedSection` — to'q panel va sariq tugma.
  - `/check` (kontragentni tekshirish): yangi qobiq, hero ichida qidiruv.
  - **Shaxsiy scoring** `/my-score` (xizmat № 109): kirgan foydalanuvchining o'z korxonasi yoki YaTT STIR'i (`/organizations/me/prefill/` dagi `tin`) bo'yicha profil; backend egasiga hamma bo'limni bepul beradi. Boshqa shaxsning shaxsiy ma'lumoti ishlatilmaydi.

## 5. Qolgan ishlar
- Mockup'dagi soxta bloklar (jonli hodisalar lentasi, ko'rsatkichlar tikeri) ataylab olinmadi: ular uchun haqiqiy ma'lumot manbasi kerak.
- Ichki sahifalar (`/spheres`, `/service/:n`, `/check` va b.) yangi qobiq ichida ishlaydi, lekin kartalari hali eski uslubda. Birma-bir yangilash kerak.
- Mobil ko'rinish va tungi rejim brauzerda tekshirilmagan.
- Palitra tanlagich (18 variant) kiritilmagan, faqat "Bayroq ko'ki".
- Eski `HomePageV2`, `PublicLayout` fayllari hali o'chirilmagan.

- Mahsulot sahifasi: Gipsokarton raqamlari ekran rasmidan olingan namuna (`is_sample`). Qolgan 7 mahsulot faqat nomi bilan ("tez orada"). Korxonalar ro'yxati (`contacts`) hali yo'q, shuning uchun "To'lash" tugmasi "Ro'yxat hali yuklanmagan" holatida. Real manba (reyestr OKED bo'yicha, bojxona importyorlari) ulash kerak. "Zavodlar va raqobat", "Mablag' va qoplanish", "Tashish", "Hududlar" tablari "tez orada".
- Shaxsiy scoring faqat STIR'i bor subyekt (korxona, YaTT) uchun. Fuqaroning shaxsiy bali qilinmadi (shaxsiy ma'lumot qoidasi). `/my-score` kirgan holatda real ma'lumot bilan brauzerda tekshirilmagan (lokal bazada scoring ma'lumoti yo'q).

## 7. Sessiyalar jurnali
- **2026-11-03:** Variant P asosiy UI qilindi (4-bo'limga qarang). Commit qilinmagan, branch `feat/mobil-ilova-demo`.
- **2026-12-28:** Mahsulot sahifasi (XH-01…XH-12) qo'shildi, branch `feat/mahsulot-sahifasi`.
- **2026-12-28 (2):** Korxona va shaxsiy scoring sahifalari yangi dizaynga o'tkazildi, `/my-score` qo'shildi.
