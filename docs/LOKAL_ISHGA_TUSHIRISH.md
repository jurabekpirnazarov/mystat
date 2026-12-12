# MyStat: lokal ishga tushirish

Holat: 2026-12-12, branch `claude/gallant-carson-p4mfe4`.

Bu yo'riqnoma MyStat'ni istalgan kompyuterda (macOS, Linux, Windows) ishga tushirib, ikki bo'limni ko'rish uchun yozilgan:

- **Korxona scoring (AJ)**: ochiq manbalardan olingan 662 ta AJ. Ma'lumot repoda bor, internet kerak emas.
- **Shaxsiy scoring**: to'qima (sintetik) shaxslar bilan demo.

Baza sifatida SQLite ishlatiladi, PostgreSQL o'rnatish shart emas.

> Bu faylda faqat **lokal ishlab chiqish** uchun qiymatlar bor. Server, DWH, GitLab, SSH parollari va tokenlari ataylab yozilmagan. Ular chatga tushgan bo'lsa, almashtiring.

---

## 1. Talablar

| Dastur | Versiya | Tekshirish |
|---|---|---|
| Python | **3.12** (3.11–3.13 ham bo'ladi; 3.14+ emas) | `python3.12 --version` |
| Node.js | 20 LTS yoki yangiroq | `node --version` |
| Git | ixtiyoriy (arxivdan ham bo'ladi) | `git --version` |

Python 3.14 va undan yangi versiyalarda `numpy`, `pandas`, `psycopg2` uchun tayyor paketlar hali yo'q, shuning uchun `pip install` ularni kompilyatsiya qilishga urinib yiqiladi.

Yuklab olish:
- Python: https://www.python.org/downloads/ (macOS uchun "universal2 installer")
- Node.js: https://nodejs.org (LTS)

## 2. Kodni olish

Git orqali:
```bash
git clone https://github.com/jurabekpirnazarov/mystat.git
```
```bash
cd mystat && git checkout claude/gallant-carson-p4mfe4
```

Yoki `mystat.zip` arxividan:
```bash
unzip -o mystat.zip && cd mystat
```

## 3. Backend sozlamasi (`backend/.env`)

`backend/.env` faylini quyidagi matn bilan yarating. Ichida haqiqiy parol yo'q: to'lov va tashqi xizmatlar uchun `x` qiymatlari qo'yilgan, chunki bu bo'limlar ularni ishlatmaydi, lekin Django ishga tushishi uchun maydonlar bo'lishi kerak.

```bash
cd backend && cat > .env <<EOF
DJANGO_SETTINGS_MODULE=core.settings.base
DEBUG=True
USE_REDIS=False
SECRET_KEY=$(python3 -c "import secrets;print(secrets.token_urlsafe(40))")
ADMIN_URL=markaz
DB_ENGINE=django.db.backends.sqlite3
DB_NAME=db.sqlite3
CLICK_URL=x
CLICK_SECRET_KEY=x
MERCHANT_ID=x
MERCHANT_SERVICE_ID=x
MERCHANT_USER_ID=x
RETURN_URL=http://localhost
EOF
```

Windows'da (PowerShell) bu `cat > .env <<EOF` ishlamaydi. Faylni bloknotda yarating va `SECRET_KEY` ga istalgan uzun tasodifiy qatorni yozing.

| O'zgaruvchi | Ma'nosi |
|---|---|
| `DEBUG=True` | Ishlab chiqish rejimi. Shaxsiy scoring demo va Korxona scoring demo rejimi faqat shunda ochiladi |
| `USE_REDIS=False` | Redis va Celery shart emas |
| `DB_ENGINE` / `DB_NAME` | SQLite fayli `backend/db.sqlite3` |
| `ADMIN_URL=markaz` | Django admin manzili: `/markaz/` |
| `CLICK_*`, `MERCHANT_*` | To'lov tizimi; lokal ishlatilmaydi, lekin bo'sh qoldirib bo'lmaydi |

PostgreSQL bilan ishlatmoqchi bo'lsangiz, `DB_*` qatorlarini almashtiring:
```
DB_ENGINE=django.db.backends.postgresql
DB_NAME=mystat
DB_USER=<foydalanuvchi>
DB_PASSWORD=<parol>
DB_HOST=localhost
DB_PORT=5432
```

## 4. Backend'ni ishga tushirish

```bash
python3.12 -m venv .venv
```
macOS/Linux:
```bash
source .venv/bin/activate
```
Windows: `.venv\Scripts\activate`

```bash
pip install -r requirements/develop.txt
```
```bash
python manage.py migrate
```
Korxona scoring ma'lumotini bazaga yuklang (repodagi snapshot, internet kerak emas):
```bash
python manage.py load_aj_open_data
```
Kutilgan natija: `{'companies': 662, ... 'scores_written': ...}`.

Ixtiyoriy: Korxona scoring demo rejimi uchun sintetik panel (90 ta `SYN_` kompaniya):
```bash
python manage.py seed_aj_demo
```

Admin foydalanuvchi (faqat lokal, parolni o'zingiz tanlang):
```bash
python manage.py createsuperuser
```

Serverni ishga tushiring (terminal ochiq qolsin):
```bash
python manage.py runserver 8000
```

## 5. Frontend'ni ishga tushirish

Ikkinchi terminal oynasida:
```bash
cd frontend && npm install && npm run dev
```
Vite `/api` va `/media` so'rovlarini `http://localhost:8000` ga o'tkazadi. Backend boshqa manzilda bo'lsa: `VITE_PROXY_TARGET=http://host:port npm run dev`.

## 6. Natijalarni ko'rish

| Sahifa | Manzil |
|---|---|
| Korxona scoring | http://localhost:5173/aj-scoring |
| Shaxsiy scoring kabineti | http://localhost:5173/personal-scoring |
| Shaxsiy scoring: tahlilchi sahifasi | http://localhost:5173/personal-scoring/platform |
| Django admin | http://localhost:8000/markaz/ |

### Shaxsiy scoring: demo kirish ma'lumotlari

Barcha shaxslar to'qima. Haqiqiy pasport kiritmang.

| Pasport | Tug'ilgan sana | Kutilgan reyting |
|---|---|---|
| AA0000001 | 1958-04-18 | A |
| AA0000002 | 1971-05-26 | B |
| AA0000003 | 1959-04-05 | C |
| AA0000004 | 1986-11-09 | D |
| AA0000005 | 1989-04-26 | E |
| AA0000006 | 1959-07-18 | E |

### API orqali tekshirish

```bash
curl -s http://localhost:8000/api/aj-scoring/companies/ | python3 -m json.tool | head -30
```
```bash
curl -s http://localhost:8000/api/aj-scoring/companies/OI-372/ | python3 -m json.tool | head -40
```
```bash
curl -s http://localhost:8000/api/personal-scoring/analytics/summary/
```
```bash
curl -s http://localhost:8000/api/personal-scoring/methodology/ | python3 -m json.tool | head -30
```

Kutilgan natijalar (2026-12-12 holatidagi snapshot, faqat real ma'lumot rejimi):

| Bo'lim | Natija |
|---|---|
| Korxona scoring | 662 kompaniya; 540 tasi reyting harfi bilan, 30 tasi indikativ; o'rtacha 54,4; A 76, B 81, C 121, D 109, E 153 |
| Shaxsiy scoring (to'qima) | 300 shaxs; o'rtacha 80,8; A 126, B 125, C 38, D 9, E 2 |

## 7. Testlar

```bash
cd backend && python manage.py test apps.aj_scoring apps.personal_scoring
```
Kutilgan: 26 test, `OK`.

## 8. Korxona ma'lumotini yangidan yig'ish (ixtiyoriy)

Snapshot o'rniga manbalardan yangi ma'lumot olish uchun internet kerak: `new-api.openinfo.uz`, `openinfo.uz`, `cbu.uz`, `napp.uz`, `uzse.uz`. Yig'ish bir necha daqiqa davom etadi, natija snapshot fayliga yoziladi va bazaga yuklanadi:
```bash
python manage.py collect_aj_open_data
```
Faqat faylga yozish uchun (bazaga yuklamasdan): `--no-load`. Sinov uchun kamroq kompaniya: `--limit 50`.

Manbalarning foydalanish shartlari hali tekshirilmagan; ommaviy yig'ishdan oldin tekshiring.

## 9. Muammolar

| Belgi | Sabab va yechim |
|---|---|
| `SSL certificate problem: unable to get local issuer certificate` (git, pip, npm) | Tarmoq HTTPS trafikni o'z sertifikati bilan qayta imzolaydi. Boshqa tarmoq (hotspot) ishlating yoki IT'dan tashkilot sertifikatini olib, `git config --global http.sslCAInfo`, `pip config set global.cert`, `npm config set cafile` ga ko'rsating. Tekshiruvni o'chirmang |
| `pip install` da `numpy`/`pandas` kompilyatsiya xatosi | Python versiyasi juda yangi. Python 3.12 bilan venv yarating |
| `ImproperlyConfigured` yoki `KeyError` ishga tushishda | `backend/.env` yo'q yoki `CLICK_*`/`MERCHANT_*` qatorlari tushib qolgan |
| `ERR_CONNECTION_REFUSED` brauzerda | Backend (8000) yoki frontend (5173) ishlamayapti; ikkala terminal ochiq bo'lishi kerak |
| Sahifada "Kompaniya topilmadi" | `python manage.py load_aj_open_data` bajarilmagan |
| Shaxsiy scoring "faqat demo muhitda" deydi | `.env` da `DEBUG=True` emas. Production'da yoqish uchun `PERSONAL_SCORING_DEMO=True` |
| Port band | `runserver 8001` va `VITE_PROXY_TARGET=http://localhost:8001 npm run dev` |
