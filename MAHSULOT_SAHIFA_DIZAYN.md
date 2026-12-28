# "Ishlab chiqarish: xomashyo va hamkorlar" — mahsulot sahifasi dizayni

> **Sana:** 2026-12-28 · **Manba:** my.stat.uz ekran rasmi, "Gipsokarton 12,5 mm" sahifasi (`mahsulot_sahifa/namuna_gipsokarton.jpg`)
> **Bog'liq hujjatlar:** `HIBRID_DIZAYN.md` (tokenlar 3-bo'lim, komponentlar 4-bo'lim, `ServicePage` 5.4), `TRADEINT_DIZAYN.md` (TI-03 raqamlar, TI-07 xaridorlar ro'yxati, TI-08 natija kartasi), `KORXONA_SCORING.md`, `BARCHA_XIZMATLAR.md`, `ISH_REJASI.md` (2–3-bo'lim umumiy qoidalar).
> **Holat (2026-12-28):** XH-01…XH-12 kodda bajarildi (`feat/mahsulot-sahifasi`). Real ma'lumot manbasi va korxonalar ro'yxati hali ulanmagan.
> **Qanday ishlatiladi:** har bir `XH-xx` alohida kichik topshiriq. Claude Code'ga "`MAHSULOT_SAHIFA_DIZAYN.md` dagi `XH-05` ni bajar" deyish yetarli. `payment/` ga tegilmaydi: pullik blok (XH-10) mavjud to'lov oqimini chaqiradi, xolos.

---

## 0. Qisqacha

1. **Bu sahifa nima uchun:** "Men X mahsulotni ishlab chiqarmoqchiman. Bozor qancha, xomashyo nima, kimdan olaman, tannarx qancha?" degan savolga bitta sahifada javob beradi. Mahsulot katalogi (hozir 55 ta mahsulot, ekranda 8 tasi tayyor) bo'yicha har mahsulotga bitta sahifa.
2. **Tuzilishi (yuqoridan pastga):** xizmat sarlavhasi → navigatsiya va yuklab olish tugmalari → mahsulot chiplari → mahsulot hero'si (narx bilan) → 4 ta KPI kartasi → bo'lim tablari → tannarx (qulflangan) → "1 m² uchun nima kerak" xomashyo kartalari → tanlangan xomashyo narxi va ishlab chiqaruvchilar soni → "kimdan olish mumkin" 4 ta yetkazib beruvchi kartasi → pullik kontaktlar bloki → "boshqa mahsulot" bloki.
3. **Bepul va pullik chegarasi aniq:** sonlar, ulushlar, narxlar va manbalar bepul ko'rinadi. Korxona nomi, STIR, telefon, manzil va tannarx hisob-kitobi qulf bilan yopiq, bitta to'lov (30 000 so'm) bilan hammasi ochiladi.
4. **Uslub:** ekrandagi ranglar (moviy-yashil `teal` sarlavha, yalpiz, sariq, och ko'k kartalar) `HIBRID_DIZAYN.md` 3.1 dagi to'q ko'k `--ds-brand` dan farq qiladi. Shu sahifa uchun alohida "xizmat aksenti" tokenlari qo'shiladi (XH-01), umumiy tokenlar o'zgarmaydi.

---

## 1. Sahifa bloklari (ekrandan, yuqoridan pastga)

| # | Blok | Nima bor (ekrandagi namuna) |
|---|---|---|
| 1 | Xizmat sarlavhasi | Ikonka, kichik yozuv "Sanoat", sarlavha "Ishlab chiqarish: xomashyo va hamkorlar", belgi "Tasdiqlangan: dev_test", o'ngda yopish (×) tugmasi |
| 2 | Navigatsiya qatori | "← Boshqa mahsulot" tugmasi, non uvoqlari "› Gipsokarton 12,5 mm". O'ngda: **Biznes pasport (PDF)** (asosiy, qulf ikonkali), **Xomashyo smetasi (Excel)** (ikkinchi darajali, qulf ikonkali) |
| 3 | Mahsulot tanlash | "Sanoat yo'nalishini tanlang" + o'ngda "Ana mo'ljal tayyor 8 ta mahsulot". Ikonkali chiplar: Gipsokarton 12,5 mm (faol), Portlandsement qo'shimchasiz (M500 D0), Pishgan g'isht (yaxlit), Gazbeton blok D500 (avtoklav), PE-100 suv quvuri, Shakarli pechenye «Yubileynoye», Paxta paypoq, Shisha idish (banka, butilka) |
| 4 | Mahsulot hero'si | Belgi "Kirish bepul, viloyatlar va hisob pullik". Katta ikonka + "Gipsokarton 12,5 mm", bir qatorli tavsif, MXIK kodi nusxa olish tugmasi bilan. O'ngda shaffof karta: "E'lonlardagi narx, o'rtacha — **75 000 so'm**", izoh (1 m² uchun, nechta e'lon, oraliq, sana), manba havolasi |
| 5 | Standart qatori | "Standart: GOST 6266-97. O'zbekistonda amal qilishini standart.uz dan tekshiring. MXIK manbasi: tasnif.soliq.uz" |
| 6 | 4 ta KPI kartasi | **Ishlab chiqaruvchilar** (yalpiz fon): "123 ta faol korxona, 27.12.2026", viloyatlar bo'yicha kichik ustunli grafik, "Eng ko'pi: Toshkent shahri, 61 ta". **Bozor sig'imi** (to'q moviy): "—, hali yuklanmagan". **Import hajmi** (sariq): "109 ming $, chetdan olib kelindi, 2025", 3 davlat progress chizig'i bilan (Xitoy 62%, Qozog'iston 62%, Turkiya 14%). **Tannarx va chakana** (oq): "—", qulfli chiplar: Xomashyo, Elektr va gaz, Ish haqi, Boshqa xarajatlar |
| 7 | Bo'lim tablari | Xomashyo va yetkazib beruvchilar (faol) · Zavodlar va raqobat · Mablag' va qoplanish · Tashish · Hududlar |
| 8 | "Tannarx: 1 m² qanchaga tushadi" | Sariq ogohlantirish qatori, qulf ikonkasi: "Tannarx tarkibi: xomashyo, elektr va gaz, ish haqi, sof foyda…", o'ngda **Ochish** tugmasi |
| 9 | "1 m² uchun nima kerak" | Izoh "Kartani bosing: shu xomashyoni kimdan olish mumkinligi pastda ochiladi". 4 ta raqamlangan karta: 1) Gips toshi 7,5 kg, 96% (tanlangan, to'q fon), 2) Karton qog'oz 0,3 kg, 4%, 3) Modifikatsiyalangan kraxmal 0,1 kg, 1%, 4) Ko'pirtiruvchi modda — "Birga hisoblangan". Har kartada progress chizig'i, import 2025 summasi va asosiy davlat. Ostida yig'iluvchi "Miqdorlar qayerdan olingan" |
| 10 | Tanlangan xomashyo: narx va ishlab chiqaruvchilar | Chapda (oq): "Gips toshi, ichki bozorda — **320 000 so'm / t**", manba havolasi va sana. O'ngda (yalpiz): faoliyat turi nomi (OKED), "**123** faol korxona", viloyatlar ro'yxati (Toshkent sh. 61, Toshkent vil. 30, Andijon 23) |
| 11 | "Gips toshi: kimdan olish mumkin" | 2×2 karta: **O'zimizda ishlab chiqaruvchilar** (och ko'k) · **Chetdan olib keluvchilar** (och sariq, summa va hajm, "Davlatlar va yillar" chipi) · **Ulgurji sotuvchilar** (yalpiz, "123 ta faol korxona") · **Tashish va ombor** (kulrang-ko'k, "246 ta"). Har kartada qulfli qatorlar (nomi, STIR, telefon, manzil) va **Ochish** tugmasi. Ostida izoh va yig'iluvchi "Mutaxassislar uchun: kodlar" |
| 12 | Pullik blok | To'q fon, o'ngda "30 000 so'm". "Kimdan olish: nomi va telefoni", 5 ta ✓ qator (nima ochiladi), izoh "Avval nechta korxona borligi ko'rsatiladi… Natija 24 soat davomida ochiq turadi", to'liq kenglikdagi sariq tugma **To'lash va ochish: 30 000 so'm** |
| 13 | "Boshqa mahsulot ishlab chiqarmoqchimisiz?" | Izoh (55 ta mahsulot katalogi), tugmalar: **Katalogdan qidirish**, **Shu mahsulot pasporti (PDF)** |
| 14 | Sahifa oxiri | "Oxirgi o'zgartirilgan sana", "Sahifadagi kontent sizga ma'qul keldimi? Ha / Yo'q" (mavjud fikr vidjeti), umumiy footer |

---

## 2. Bajariladigan qismlar

| Kod | Qism | Ustuvorlik |
|---|---|---|
| XH-01 | Xizmat aksenti tokenlari | P1 |
| XH-02 | Sahifa qolipi va URL | P1 |
| XH-03 | Mahsulot chiplari | P1 |
| XH-04 | Mahsulot hero'si va narx kartasi | P1 |
| XH-05 | 4 ta KPI kartasi | P1 |
| XH-06 | Bo'lim tablari | P1 |
| XH-07 | Xomashyo kartalari ("1 m² uchun nima kerak") | P1 |
| XH-08 | Xomashyo narxi va ishlab chiqaruvchilar paneli | P1 |
| XH-09 | "Kimdan olish mumkin" kartalari | P1 |
| XH-10 | Qulflangan qator va pullik blok | P1 |
| XH-11 | Yuklab olish: Biznes pasport (PDF), smeta (Excel) | P2 |
| XH-12 | "Boshqa mahsulot" bloki va mobil ko'rinish | P2 |

---

## 3. Har bir qism batafsil

### XH-01 · Xizmat aksenti tokenlari · **P1**

Ekrandan olingan taxminiy ranglar (JPEG'dan, aniq qiymat dizaynerdan tasdiqlanadi). Umumiy `--ds-*` tokenlariga tegilmaydi, yangilari `--xh-*` prefiksi bilan `theme/tokens.css` ga qo'shiladi.

| Token | Taxminiy qiymat | Qayerda |
|---|---|---|
| `--xh-brand` | `#016C90` | Xizmat sarlavhasi, asosiy tugmalar ("Ochish", "Biznes pasport"), faol tab |
| `--xh-brand-deep` | `#005A7C` | Mahsulot hero'si, "Bozor sig'imi" kartasi, tanlangan xomashyo kartasi |
| `--xh-ink` | `#0A3345` | Pullik blok foni, faol chip |
| `--xh-mint` | `#D0F1EA` | Ishlab chiqaruvchilar KPI, ulgurji sotuvchilar, viloyatlar paneli |
| `--xh-sky` | `#DDF1F8` | "O'zimizda ishlab chiqaruvchilar" kartasi |
| `--xh-sand` | `#F8E4B1` | "Chetdan olib keluvchilar" kartasi |
| `--xh-slate` | `#E3E7EF` | "Tashish va ombor" kartasi |
| `--xh-amber` | `#EAAE29` | "Import hajmi" KPI foni, qulf ikonkasi foni, pullik tugma, narx yozuvi |
| `--xh-amber-soft` | `#FFF7E0` | Tannarx ogohlantirish qatori |

**Qoidalar:** sariq fonda matn `--ds-text` (oq emas). To'q fonlarda oq matn. Kartalar radiusi 16 px (umumiy 10 px dan katta, ekranda shunday), chip va belgi 999 px. Kontrast H1 dagi kabi axe bilan tekshiriladi.

**Qabul mezonlari:** komponentlarda `#hex` yo'q; tungi rejimda `--xh-*` uchun ham qiymat bor.

---

### XH-02 · Sahifa qolipi va URL · **P1**

**Joylashuv:** G zona, `ServicePage` qolipi ichida (HIBRID 5.4). Xizmat sarlavhasi (1-blok) qolipdan keladi, ichki kontent bitta oq-kulrang (`--ds-bg`) panelda, 1200 px kenglikda.

**URL:** `/production/<slug>`, masalan `/production/gipsokarton-12-5` (xizmat № 903; `/service/903` pasport sahifasi shu yerga olib boradi). Tab `?tab=xomashyo|zavodlar|mablag|tashish|hududlar`, tanlangan xomashyo `?input=gips-toshi`. Hammasi URL'da, sahifani ulashsa o'sha holat ochiladi.

**Fayllar:** `pages/production/ProductPage.tsx` (yangi), `components/production/` papkasi (quyidagi komponentlar).

**Ma'lumot:** `GET /api/production/products/` (ro'yxat, chiplar uchun), `GET /api/production/products/<slug>/` (hero, KPI, xomashyo), `GET /api/production/products/<slug>/inputs/<input>/suppliers/` (4 ta karta, faqat sonlar). Pullik ro'yxat alohida endpointda, to'lovdan keyin.

---

### XH-03 · Mahsulot chiplari · **P1**

1. Sarlavha "Sanoat yo'nalishini tanlang", o'ngda "Hozircha tayyor N ta mahsulot" (N API'dan).
2. Har chip: kichik ikonka + mahsulot nomi. Faol chip to'q fon (`--xh-ink`), oq matn. Qolganlari oq fon, chegara bilan.
3. Chiplar qatorga sig'masa keyingi qatorga o'tadi (ekranda 2 qator). Mobilda gorizontal aylantiriladi.
4. Chip bosilganda sahifa o'sha mahsulotga o'tadi, tab va scroll saqlanadi.

**Qabul mezonlari:** `role="tablist"` emas, oddiy havolalar ro'yxati (`<nav aria-label>`); faol chipda `aria-current="page"`.

---

### XH-04 · Mahsulot hero'si va narx kartasi · **P1**

1. Fon `--xh-brand-deep`, yumshoq gradient va o'ng tomonda nozik doira bezagi.
2. Chap tomon: kichik belgi ("Kirish bepul, viloyatlar va hisob pullik"), 56 px ikonka katagi, sarlavha (40 px, 700), bir qatorli tavsif, "MXIK: 06809001002" + nusxa olish tugmasi (bosilganda "Nusxa olindi" bildirishi).
3. O'ng tomon: shaffof karta (oq 10% fon, oq 20% chegara). "E'lonlardagi narx, o'rtacha", katta narx, ostida izoh: birlik, e'lonlar soni, oraliq, sana; "Manba: …" havolasi.
4. Hero ostida oq qator: standart raqami (havola), standart.uz ga eslatma, MXIK manbasi (tasnif.soliq.uz).

**Qoida:** narx va e'lonlar soni qattiq yozilmaydi, API'dan. Narx yo'q bo'lsa karta "Narx hali to'planmagan" deb chiqadi, yashirilmaydi.

---

### XH-05 · 4 ta KPI kartasi · **P1**

To'rtta bir xil balandlikdagi karta, har birida: ikonka katagi + sarlavha, katta raqam (`--ds-font-kpi`), kichik izoh, pastda chiziq bilan ajratilgan manba/izoh qatori.

| Karta | Fon | Ichida |
|---|---|---|
| Ishlab chiqaruvchilar | `--xh-mint` | Faol korxonalar soni va sana, viloyatlar bo'yicha 14 ustunli mini grafik (eng ko'pdan kamga, bo'shlari chiziqcha), "Eng ko'pi: …" |
| Bozor sig'imi | `--xh-brand-deep`, oq matn | Qiymat yoki "—" + "hali yuklanmagan", manba "Milliy statistika qo'mitasi" |
| Import hajmi | `--xh-amber` | Summa ($), yil, top-3 davlat progress chizig'i va foiz bilan, izoh "Mahalliy mahsulot o'rnini bosishi mumkin bo'lgan hajm. Jami N ta davlatdan" |
| Tannarx va chakana | oq | Qiymat yoki "—", "Hisob to'lovdan keyin ochiladi", 4 ta qulfli chip, izoh |

**Qoidalar:** ma'lumot yo'q bo'lsa "—" va sababi yoziladi (karta yashirilmaydi). Foizlar yig'indisi 100% ga teng bo'lishi shart emas, lekin izohda nimadan ulush ekanligi aytiladi (ekranda Xitoy va Qozog'iston ikkalasi 62% — bu ma'lumot xatosi bo'lishi mumkin, 6-bo'lim, 2-savol).

**Mobil:** 2×2, 360 px da 1 ustun.

---

### XH-06 · Bo'lim tablari · **P1**

1. Oq fondagi segment qatori, 5 ta teng tab. Faol tab `--xh-brand` fon, oq matn, radius 10 px.
2. Tablar: Xomashyo va yetkazib beruvchilar · Zavodlar va raqobat · Mablag' va qoplanish · Tashish · Hududlar.
3. Tab almashganda faqat ostidagi kontent almashadi, hero va KPI o'z joyida.
4. Hozir faqat birinchi tab to'liq chizilgan. Qolganlari uchun kontent tayyor bo'lmaguncha "Tez orada" holati, tab o'chirilmaydi.

**Qabul mezonlari:** `role="tablist"`, chap/o'ng strelka bilan almashadi, URL'da `?tab=`.

---

### XH-07 · Xomashyo kartalari ("1 m² uchun nima kerak") · **P1**

1. Bo'lim sarlavhasi `--ds-font-h2`, birlik mahsulotga qarab ("1 m²", "1 t", "1 dona").
2. Har xomashyo uchun karta: tartib raqami katagi, nomi, miqdor (katta) + birlik (kichik), progress chizig'i, "umumiy vaznning N% qismi", chiziq, "Import 2025: X $, asosan <davlat> (N%)". Ichki narx bo'lsa uchinchi qator.
3. Miqdorsiz xomashyo (masalan ko'pirtiruvchi modda) "Birga hisoblangan" va qaysi xomashyo bilan birga ekanligi yoziladi.
4. **Tanlash:** karta tugma kabi ishlaydi. Tanlangan karta `--xh-brand-deep` fon, oq matn. Tanlanganda pastdagi XH-08 va XH-09 o'sha xomashyoga o'tadi.
5. Ostida yig'iluvchi "Miqdorlar qayerdan olingan" (manba: standart, texnologik karta va h.k.).

**Mobil:** gorizontal aylantiriladigan qator, karta kengligi 260 px.

**Qabul mezonlari:** kartalar `role="radiogroup"` / `role="radio"`, `aria-checked`; birinchi xomashyo default tanlangan.

---

### XH-08 · Xomashyo narxi va ishlab chiqaruvchilar paneli · **P1**

Ikki ustun (chap kengroq):

- **Chap (oq):** "<Xomashyo>, ichki bozorda", katta narx "320 000 so'm / t" (`--xh-brand` rang), mahsulot turi, manba havolasi, sana va qo'shimcha narx (masalan ishlab chiqaruvchi narxi).
- **O'ng (`--xh-mint`):** xomashyoga mos faoliyat turi (OKED) nomi, katta son "123", "faol korxona, sana holatiga", eng ko'p 3 viloyat va soni (o'ngga tekislangan raqamlar, `tabular-nums`).

**Qoida:** narx manbasi har doim ko'rinadi. Bir nechta manba bo'lsa eng yangisi ko'rsatiladi, qolganlari "Boshqa manbalar" ichida.

---

### XH-09 · "Kimdan olish mumkin" kartalari · **P1**

Sarlavha "<Xomashyo>: kimdan olish mumkin". 2×2 to'r, har karta o'z fonida, o'ng yuqorida oq katakda ikonka.

| Karta | Fon | Bepul ko'rinadi | Qulflangan qatorlar |
|---|---|---|---|
| O'zimizda ishlab chiqaruvchilar | `--xh-sky` | "Ochiq manbada N ta zavod topildi" | Zavodlar nomi va aloqasi (telefon, manzil, sayt); Reyestrdagi korxonalar (nomi, STIR, viloyat va tuman) |
| Chetdan olib keluvchilar | `--xh-sand` | Import summasi, o'tgan yilga nisbatan o'zgarish, vazn va o'rtacha narx izohi, "Davlatlar va yillar" chipi (bosilsa jadval ochiladi) | Olib kelgan korxonalar ro'yxati (nomi, STIR, hududi va aloqasi) |
| Ulgurji sotuvchilar | `--xh-mint` | "Kichik hajmda olish uchun", faol korxonalar soni, eng ko'p hudud | Korxonalar ro'yxati (nomi, STIR, telefoni va manzili) |
| Tashish va ombor | `--xh-slate` | "Yetkazib berish xizmati", soni, eng ko'p hudud | Korxonalar ro'yxati (nomi, STIR, telefoni va manzili) |

Har qulflangan qatorda "Ma'lumotlar ombordan keladi" belgisi (ma'lumot manbasi ichki). Karta ostida umumiy izoh: "Eng kam buyurtma hajmi va sifat belgisi rasmiy manbalarda yo'q, ularni korxonaning o'zidan so'rang." va yig'iluvchi "Mutaxassislar uchun: kodlar" (OKED, HS, MXIK kodlari).

**Mobil:** 1 ustun, tartib: o'zimizda → chetdan → ulgurji → tashish.

---

### XH-10 · Qulflangan qator va pullik blok · **P1**

**`LockedRow` komponenti** (XH-04, XH-05, XH-08, XH-09 da qayta ishlatiladi):
- Oq fon, 12 px radius; chapda `--xh-amber` fondagi qulf ikonkasi; qalin sarlavha + oddiy matnda nima ochilishi; ixtiyoriy kichik belgi; o'ngda **Ochish** tugmasi (`--xh-brand`).
- "Ochish" pastdagi pullik blokka silliq scroll qiladi (alohida to'lov oynasi ochmaydi), shunda foydalanuvchi bitta narx va bitta ro'yxatni ko'radi.

**Pullik blok (`UnlockOffer`):**
1. Fon `--xh-ink`, oq matn; chap yuqorida sariq ikonka, o'ng yuqorida narx (`--xh-amber`).
2. Sarlavha "Kimdan olish: nomi va telefoni", ✓ ro'yxat (nima ochiladi): import qilgan korxonalar; ichki ishlab chiqaruvchilar va raqobatchilar (qayerga sotishi, tumanlar kesimi); ulgurji, tashuvchi va omborlar; tannarx, boshlang'ich mablag' va qoplanish hisobi (o'z sonlaringiz bilan); Biznes pasport (PDF) va xomashyo smetasi (Excel).
3. Izoh: "Avval nechta korxona borligi ko'rsatiladi va to'lov oynasida aytiladi. Natija 24 soat davomida ochiq turadi."
4. To'liq kenglikdagi tugma `--xh-amber` fon, to'q matn: "To'lash va ochish: 30 000 so'm".

**Qoidalar:** narx va muddat (24 soat) konfiguratsiyadan keladi, qattiq yozilmaydi. To'lov mavjud to'lov oqimi orqali, `payment/` kodiga tegilmaydi. To'langandan keyin qulflar yo'qoladi, blok o'rniga "Ochiq: HH:MM gacha" belgisi chiqadi. Kirmagan foydalanuvchi "To'lash" bosganda avval kirish sahifasiga, keyin shu joyga qaytadi.

---

### XH-11 · Yuklab olish: Biznes pasport (PDF), smeta (Excel) · **P2**

1. Navigatsiya qatorida ikki tugma: "Biznes pasport (PDF)" (asosiy) va "Xomashyo smetasi (Excel)" (ikkinchi darajali). To'lovgacha ikkalasida qulf ikonkasi, bosilsa XH-10 ga scroll.
2. Sahifa oxiridagi "Shu mahsulot pasporti (PDF)" ham shu faylga olib boradi.
3. PDF tarkibi: hero ma'lumotlari, KPI, xomashyo jadvali, tannarx hisobi, yetkazib beruvchilar ro'yxati, manbalar va sana. Excel: xomashyo × miqdor × narx × summa, foydalanuvchi o'z narxini kiritsa qayta hisoblanadigan formulalar bilan.

---

### XH-12 · "Boshqa mahsulot" bloki va mobil ko'rinish · **P2**

1. Oq karta: "Boshqa mahsulot ishlab chiqarmoqchimisiz?", izoh "Milliy katalogdagi N ta mahsulotdan birini qidiring: bozori, importi, texnologiyasi bo'yicha xomashyo tarkibi va korxonalar soni ochiladi." Tugmalar: "Katalogdan qidirish" (ikkinchi darajali), "Shu mahsulot pasporti (PDF)" (asosiy).
2. **Mobil (360–768 px):** navigatsiya tugmalari ikonkaga qisqaradi; hero'da narx kartasi sarlavha ostiga tushadi; KPI 2×2 → 1 ustun; tablar gorizontal aylantiriladi; pullik blokda tugma ekran pastiga yopishadi (sticky), faqat blok ko'rinib turganda.

---

## 4. Olinmaydigan / tuzatiladigan narsalar

| Ekranda | Nima qilinadi |
|---|---|
| Matnda "sh/ch" o'rniga "ş/ç" ("Işlab çiqariş", "qançaga tuşadi") | Shrift yoki matn konvertatsiyasi xatosi. Lotin o'zbek imlosi saqlanadi: sh, ch, o', g' (`HIBRID_DIZAYN.md` 3.5) |
| O'ng chetdagi suzuvchi sariq tugma | Bu yordam vidjeti bo'lsa umumiy joyida qoladi, kontentni yopmasligi kerak |
| "Tasdiqlangan: dev_test" | Test muhiti belgisi, prod'da ko'rinmaydi |
| Chap tomondagi 3 ta vertikal ustun ("Sanoat", "Xizmatlar", "Ishlab chiqarish…") | Ichma-ich ochilgan panellar izi. Bitta non uvoqlari qatoriga almashtiriladi (2-blok) |

---

## 5. Bajarish tartibi

1. XH-01 (tokenlar) → XH-02 (qolip, URL, API sxemasi).
2. XH-03, XH-04, XH-05 (sahifaning yuqori qismi, bepul).
3. XH-06, XH-07, XH-08 (birinchi tab, xomashyo tanlash).
4. XH-09, XH-10 (yetkazib beruvchilar va pullik ochish).
5. XH-11, XH-12 (fayllar, mobil).

Har qadamdan keyin `HIBRID_DIZAYN.md` 9.1 dagi buyruqlar va namuna ekran bilan solishtirish.

---

## 6. Ochiq savollar (javob bo'lmasa default ishlatiladi)

1. **Sahifa qaysi xizmat raqamiga tegishli?** Default: yangi xizmat raqami `BARCHA_XIZMATLAR.md` dagi "Sanoat" guruhiga qo'shiladi.
2. **Import foizlari:** ekranda Xitoy 62%, Qozog'iston 62%, Turkiya 14% (yig'indi 138%). Default: ulush jami importdan hisoblanadi, yig'indi ≤ 100% bo'lishi tekshiriladi.
3. **Narx 30 000 so'm bir mahsulot uchunmi yoki bitta xomashyo uchunmi?** Default: bir mahsulot sahifasidagi hamma qulf, 24 soatga.
4. **Ranglar:** ekrandagi teal palitra faqat shu xizmat uchunmi yoki butun G zona uchun yangi yo'nalishmi? Default: faqat shu xizmat (`--xh-*`), umumiy tokenlar o'zgarmaydi.
5. **"Bozor sig'imi" manbasi:** ishlab chiqarish + import − eksport formulasi bilan hisoblansinmi? Default: ha, ma'lumot yetarli bo'lmasa "—".
