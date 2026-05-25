# Kabar Saham Telegram Bot

Panduan ini menjelaskan tahapan menjalankan project secara lokal: backend FastAPI, database PostgreSQL via Docker, RSS/news scraper collector, Telegram sender, dan dashboard Next.js.

## Prasyarat

Pastikan sudah tersedia:

- Python 3.14+
- Node.js 22+
- npm
- Docker dan Docker Compose
- Heroku CLI, jika ingin deploy backend ke Heroku

Struktur utama:

```text
kabar-saham-telegram-bot/
├── backend/
├── frontend/
├── README.md
└── README_kabar_saham_bot.md
```

## Deploy Backend Saja ke Heroku

Project ini adalah monorepo. Untuk Heroku, deploy hanya isi folder `backend` sebagai aplikasi Python.

File deploy Heroku ada di:

```text
backend/Procfile
backend/.python-version
backend/requirements.txt
```

`backend/Procfile` menjalankan API FastAPI:

```Procfile
web: uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

Setelah app Heroku dibuat dan remote sudah terhubung:

```bash
heroku git:remote -a kabar-saham-api
```

Tambahkan Postgres:

```bash
heroku addons:create heroku-postgresql:essential-0 -a kabar-saham-api
```

Heroku akan membuat `DATABASE_URL` otomatis. Backend sudah menyesuaikan format URL Heroku `postgres://` ke driver SQLAlchemy `postgresql+psycopg://`, jadi tidak perlu mengubah `DATABASE_URL` manual.

Set config vars:

```bash
heroku config:set TELEGRAM_BOT_TOKEN=token_bot_kamu -a kabar-saham-api
heroku config:set NEWS_FETCH_INTERVAL_MINUTES=10 -a kabar-saham-api
heroku config:set NEWS_RETENTION_DAYS=7 -a kabar-saham-api
heroku config:set FRONTEND_ORIGINS=http://localhost:3000,http://127.0.0.1:3000,http://localhost:3001,http://127.0.0.1:3001 -a kabar-saham-api
heroku config:set APP_BASE_URL=https://kabar-saham-api-5112a53f8769.herokuapp.com -a kabar-saham-api
heroku config:set TELEGRAM_WEBHOOK_SECRET=secret_random_kamu -a kabar-saham-api
```

Deploy folder backend saja dari root repo:

```bash
git subtree push --prefix backend heroku master
```

Setelah deploy, jalankan migration dan seed:

```bash
heroku run "alembic upgrade head" -a kabar-saham-api
heroku run "python -m app.workers.seed_sources" -a kabar-saham-api
heroku run "python -m app.workers.set_telegram_webhook" -a kabar-saham-api
```

Test API:

```text
https://kabar-saham-api.herokuapp.com/health
https://kabar-saham-api.herokuapp.com/docs
https://kabar-saham-api.herokuapp.com/api/news
```

Ambil dan kirim berita sekali dari Heroku:

```bash
heroku run "python -m app.workers.run_once --send-limit 5" -a kabar-saham-api
```

Telegram sender hanya mengirim artikel `pending` dalam 24 jam terakhir. Untuk RSS, waktu efektif memakai `published_at`. Untuk scraper yang tidak punya `published_at`, waktu efektif memakai `collected_at`. Artikel pending yang lebih lama akan ditandai `skipped` saat sender berjalan.

Setiap user Telegram memiliki preference default:

```text
quiet_start_hour = 21
quiet_end_hour = 7
max_news_per_day = 10
```

News tidak dikirim ke user saat quiet hours 21:00-07:00 WIB atau setelah user menerima limit berita hariannya. Default limit adalah 10 berita per hari. Maksimum limit adalah 720 berita per hari, sesuai kapasitas scheduler saat ini: 5 berita tiap 10 menit. Heroku Scheduler tetap berjalan tiap 10 menit; kode backend yang menentukan user mana yang boleh menerima pesan.

Telegram command seperti `/start`, `/help`, `/status`, `/settings`, `/quiet`, `/limit`, dan `/stop` diproses lewat webhook FastAPI:

```text
/api/telegram/webhook/{TELEGRAM_WEBHOOK_SECRET}
```

Setelah `set_telegram_webhook` berhasil, user Telegram lain bisa mengetik `/start` tanpa menjalankan worker polling 24 jam.

Untuk update backend berikutnya, commit perubahan lalu deploy ulang:

```bash
git add .
git commit -m "Update backend"
git subtree push --prefix backend heroku master
```

## 1. Setup Backend

Masuk ke folder backend:

```bash
cd "/home/kahfismith/Kahfi/Project/Web Developement/kabar-saham-telegram-bot/backend"
```

Buat dan aktifkan virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install dependency:

```bash
pip install -r requirements.txt
```

Kalau prompt terminal sudah diawali `(.venv)`, virtualenv sudah aktif.

## 2. Setup Environment Backend

File lokal backend:

```text
backend/.env
```

Minimal isi untuk local development:

```env
APP_NAME=Kabar Saham Bot
APP_ENV=development
APP_DEBUG=true
API_V1_PREFIX=/api
FRONTEND_ORIGINS=http://localhost:3000,http://127.0.0.1:3000,http://localhost:3001,http://127.0.0.1:3001

DATABASE_URL=postgresql+psycopg://kabar_saham:kahfismith@localhost:5432/kabar_saham

TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=your_test_chat_id
TELEGRAM_USE_POLLING=true
TELEGRAM_WEBHOOK_SECRET=change_this_to_a_random_secret

NEWS_FETCH_INTERVAL_MINUTES=10
NEWS_RETENTION_DAYS=7
ANNOUNCEMENT_CHECK_INTERVAL_MINUTES=1
APP_BASE_URL=http://localhost:8000

LOG_LEVEL=INFO
```

Catatan:

- Jangan commit token Telegram asli.
- PostgreSQL berjalan lewat Docker container `kabar-saham-postgres`.
- Image PostgreSQL yang dipakai: `postgres:16-alpine`.
- Data database tersimpan di Docker volume `postgres_data`.

## 3. Setup Database PostgreSQL

Dari root project, jalankan container database:

```bash
docker compose up -d postgres
```

Jika Docker context masih mengarah ke Docker Desktop yang tidak aktif, pindahkan ke context default:

```bash
docker context use default
```

Jika Docker service belum hidup, jalankan:

```bash
sudo systemctl enable --now docker
```

Cek status container:

```bash
docker compose ps
```

Koneksi database lokal:

```text
Host: localhost
Port: 5432
Database: kabar_saham
Username: kabar_saham
Password: kahfismith
```

DBeaver bisa memakai koneksi database lokal di atas. Buat koneksi DBeaver setelah container Postgres sudah jalan.

Dari folder `backend`, jalankan migration:

```bash
alembic upgrade head
```

Cek tabel:

```bash
docker exec -it kabar-saham-postgres psql -U kabar_saham -d kabar_saham -c "\dt"
```

Tabel yang harus ada antara lain:

```text
articles
deliveries
error_logs
sources
telegram_users
announcements
```

Data `announcements` hanya memakai `type`, `message`, `status`, `created_at`, dan `sent_at`. Form dashboard tidak memakai field title. Announcement history bisa dihapus manual dari dashboard lewat tombol `Delete`.

Urutan first run database:

```bash
cd "/home/kahfismith/Kahfi/Project/Web Developement/kabar-saham-telegram-bot"
docker context use default
docker compose up -d postgres

cd backend
source .venv/bin/activate
alembic upgrade head
python -m app.workers.seed_sources
```

## 4. Seed News Sources

Masukkan default news sources ke database:

```bash
python -m app.workers.seed_sources
```

Output contoh:

```text
Seeded sources: created=8 skipped=0
```

Default sources:

```text
RSS:
- CNBC Indonesia Market
- Kontan Investasi
- Bisnis Market
- Mikirduit

Scraper:
- EmitenNews
- Indo Premier Sekuritas
- Investor.id
- Bursa Efek Indonesia
```

Cek source:

```bash
docker exec -it kabar-saham-postgres psql -U kabar_saham -d kabar_saham -c "SELECT id, name, type, url, is_active, status FROM sources;"
```

Jika salah satu source RSS error terus, bisa nonaktifkan sementara:

```bash
docker exec -it kabar-saham-postgres psql -U kabar_saham -d kabar_saham -c "UPDATE sources SET is_active = false, status = 'inactive' WHERE name = 'Bisnis Market';"
```

## 5. Fetch News

Ambil berita dari RSS/scraper dan simpan ke PostgreSQL:

```bash
python -m app.workers.fetch_news
```

Output contoh:

```text
Fetch news complete: sources=2 collected=125 filtered=20 inserted=105 duplicates=0 errors=0
```

Worker hanya menyimpan artikel yang terdeteksi terkait saham/pasar modal. Filter ini memakai keyword eksplisit seperti `saham`, `IHSG`, `IDX`, `BEI`, `emiten`, `dividen`, `IPO`, `buyback`, `LQ45`, serta beberapa kode saham umum seperti `BBCA`, `BBRI`, `BMRI`, `TLKM`, dan lainnya.

Untuk ticker saham, filter hanya menganggap ticker valid saat ditulis uppercase sebagai kata utuh, misalnya `BBCA` atau `BMRI`. Ini menghindari false positive dari kata umum seperti `data`.

Jalankan kedua kali untuk memastikan dedupe berjalan:

```bash
python -m app.workers.fetch_news
```

Output kedua biasanya:

```text
Fetch news complete: sources=2 collected=125 filtered=20 inserted=0 duplicates=105 errors=0
```

Cek artikel:

```bash
docker exec -it kabar-saham-postgres psql -U kabar_saham -d kabar_saham -c "SELECT id, title, source, status FROM articles LIMIT 10;"
```

Artikel news otomatis dibersihkan oleh `run_once` berdasarkan `NEWS_RETENTION_DAYS`. Default project ini menyimpan artikel selama 7 hari, lalu menghapus artikel lama berdasarkan `collected_at`.

Cleanup manual:

```bash
python -m app.workers.cleanup_old_news --retention-days 7
```

Cek error log:

```bash
docker exec -it kabar-saham-postgres psql -U kabar_saham -d kabar_saham -c "SELECT id, module, error_message, detail FROM error_logs ORDER BY id DESC LIMIT 10;"
```

## 6. Dapatkan Telegram Bot Token

Buka Telegram dan chat `@BotFather`.

1. Kirim:

```text
/newbot
```

2. Ikuti instruksi nama bot dan username bot.
3. BotFather akan memberikan token.
4. Simpan token ke `backend/.env`:

```env
TELEGRAM_BOT_TOKEN=token_dari_botfather
```

Jika token pernah dibagikan ke orang lain atau masuk chat publik, revoke token di BotFather:

```text
/mybots
```

Pilih bot, buka **API Token**, lalu pilih **Revoke current token**.

## 7. Dapatkan Telegram Chat ID

Untuk private chat:

1. Buka bot kamu di Telegram.
2. Klik **Start** atau kirim:

```text
/start
```

3. Kirim pesan test ke bot, misalnya:

```text
test
```

4. Buka URL ini di browser, ganti token:

```text
https://api.telegram.org/bot<TOKEN_KAMU>/getUpdates
```

5. Cari bagian:

```json
"chat": {
  "id": 123456789,
  "type": "private"
}
```

6. Simpan `id` ke `.env` hanya jika masih ingin melakukan test kirim ke satu chat secara manual:

```env
TELEGRAM_CHAT_ID=123456789
```

Untuk pengiriman normal, news dan announcement dikirim ke semua user Telegram dengan status `active` di dashboard Users. User menjadi active setelah mengetik `/start` ke bot.

Default preference user baru:

```text
Quiet hours: 21:00-07:00 WIB
Limit berita harian: 10
```

Untuk channel:

- Tambahkan bot sebagai admin channel.
- Kirim pesan baru ke channel setelah bot jadi admin.
- Buka `getUpdates`.
- Chat ID channel biasanya negatif, contoh `-1001234567890`.

## 8. Test Telegram Token dan Chat ID

Dari folder `backend`, test token:

```bash
python -c "import asyncio; from telegram import Bot; from app.core.config import settings; me = asyncio.run(Bot(settings.telegram_bot_token).get_me()); print(me.username)"
```

Jika token benar, output adalah username bot.

Test kirim pesan manual:

```bash
python -c "import asyncio; from telegram import Bot; from app.core.config import settings; asyncio.run(Bot(settings.telegram_bot_token).send_message(chat_id=settings.telegram_chat_id, text='Test Kabar Saham Bot'))"
```

Jika pesan masuk ke Telegram, token dan chat ID sudah benar.

## 9. Kirim Pending News ke Telegram

Sebelum mengirim, cek status artikel:

```bash
docker exec -it kabar-saham-postgres psql -U kabar_saham -d kabar_saham -c "SELECT status, COUNT(*) FROM articles GROUP BY status;"
```

Kirim 1 artikel dulu agar tidak spam:

```bash
python -m app.workers.send_pending_news --limit 1
```

Jika sukses, output contoh:

```text
Send pending news complete: pending=125 sent=1 failed=0 skipped=0
```

Kirim beberapa artikel:

```bash
python -m app.workers.send_pending_news --limit 5
```

Sender Telegram hanya mengirim artikel yang masih baru:

- `status = pending`
- waktu efektif dalam 24 jam terakhir
- RSS memakai `published_at`; scraper tanpa `published_at` memakai `collected_at`
- jumlah kirim mengikuti `--limit`
- user target harus `active`
- user target tidak sedang quiet hours
- user target belum mencapai `max_news_per_day`

Artikel pending yang lebih lama dari 24 jam akan diubah menjadi `skipped` agar antrean tidak menumpuk berita lama.

Kirim semua pending artikel:

```bash
python -m app.workers.send_pending_news
```

Jika sebelumnya artikel gagal dan status menjadi `failed`, reset ke `pending`:

```bash
docker exec -it kabar-saham-postgres psql -U kabar_saham -d kabar_saham -c "UPDATE articles SET status='pending' WHERE status='failed';"
```

## 10. Jalankan Telegram Bot Command Worker

Worker ini membuat bot bisa menerima command dari Telegram. Saat user mengetik `/start`, user akan disimpan ke tabel `telegram_users` dan muncul di dashboard Users.

Jalankan dari folder `backend`:

```bash
python -m app.workers.telegram_bot
```

Command yang tersedia:

```text
/start - Aktifkan bot
/help - Lihat daftar command
/status - Cek status subscribe
/settings - Lihat pengaturan notifikasi
/quiet - Atur jam senyap, contoh /quiet 21 7
/limit - Atur batas berita harian, contoh /limit 10
/stop - Nonaktifkan subscribe
```

Balasan `/start` langsung berisi welcome message, penjelasan fungsi bot, disclaimer bahwa informasi bukan rekomendasi beli/jual, daftar command, dan tombol cepat untuk `/status`, `/settings`, `/help`, dan `/stop`. Saat worker start atau webhook diregister, command menu Telegram juga diregister otomatis dari kode Python.

Kalau user sudah pernah klik **Start** sebelumnya, tombol Start besar biasanya tidak muncul lagi. Ketik `/start` manual untuk menjalankan ulang command start.

Catatan:

- Command bot diatur di kode Python: `backend/app/workers/telegram_bot.py`.
- Di Heroku, command bot diproses lewat webhook FastAPI sehingga tidak perlu worker polling 24 jam.
- Worker ini tidak mengambil berita manual. Untuk deploy, berita dikirim otomatis dari scheduler setiap 10 menit dengan batas 5 artikel per cycle.
- News dan announcement dikirim ke semua user dengan status `active`. User yang `/stop` berubah menjadi `inactive` dan tidak menerima broadcast.
- `/status` menampilkan status subscribe user: active atau inactive.
- `/settings` menampilkan preference notifikasi user tanpa status subscribe.
- `/quiet 21 7` mengubah quiet hours menjadi 21:00-07:00 WIB.
- `/limit 10` mengubah batas berita harian menjadi 10. Nilai valid 1 sampai 720.
- Preference user juga bisa diubah dari dashboard Users. Perubahan tersimpan di database dan dipakai oleh scheduler berikutnya tanpa perlu register webhook ulang.
- UI command menu Telegram tidak perlu diatur manual lewat BotFather untuk development ini. Kode Python mendaftarkan command menu saat worker `telegram_bot` berhasil start.

Cek user yang sudah `/start`:

```bash
docker exec -it kabar-saham-postgres psql -U kabar_saham -d kabar_saham -c "SELECT id, telegram_user_id, username, first_name, status FROM telegram_users ORDER BY joined_at DESC;"
```

## 11. Jalankan Fetch + Send Sekali Jalan

Kalau tidak mau menjalankan fetch dan send satu per satu, pakai worker ini:

```bash
python -m app.workers.run_once --send-limit 5
```

Worker ini akan:

1. fetch RSS news
2. filter artikel saham
3. simpan artikel baru
4. dedupe by URL
5. kirim pending news ke Telegram sesuai `--send-limit`
6. hapus artikel lama sesuai `NEWS_RETENTION_DAYS`
7. keluar setelah selesai

Ini cocok untuk manual run atau cron karena tidak hidup terus-menerus.

Contoh untuk cron setiap 10 menit:

```cron
*/10 * * * * cd "/home/kahfismith/Kahfi/Project/Web Developement/kabar-saham-telegram-bot/backend" && .venv/bin/python -m app.workers.run_once --send-limit 5 >> /tmp/kabar-saham-run.log 2>&1
```

## 12. Jalankan Scheduler Interval

Kalau ingin satu process yang hidup dan menjalankan fetch+send berkala:

```bash
python -m app.workers.scheduler --run-immediately --interval-minutes 10 --send-limit 5
```

Artinya:

- langsung jalan satu cycle saat start
- lalu ulangi setiap 10 menit
- maksimal kirim 5 artikel per cycle

Stop scheduler dengan:

```bash
Ctrl+C
```

Catatan: scheduler memang harus hidup terus selama kamu ingin bot otomatis berjalan. Kalau tidak ingin process hidup terus, gunakan `run_once` dengan cron.

## 13. Jalankan Backend API

Dari folder `backend`:

```bash
source .venv/bin/activate
uvicorn app.main:app --reload
```

Backend berjalan di:

```text
http://127.0.0.1:8000
```

Catatan: `GET /` akan mengembalikan `404 Not Found` karena backend ini tidak punya route home. Itu normal. Gunakan `/health`, `/docs`, atau endpoint `/api/...`.

Cek health:

```bash
curl http://127.0.0.1:8000/health
```

API docs:

```text
http://127.0.0.1:8000/docs
```

Endpoint penting:

```text
GET http://127.0.0.1:8000/api/news?limit=15&offset=0
GET http://127.0.0.1:8000/api/sources
GET http://127.0.0.1:8000/api/errors
GET http://127.0.0.1:8000/api/overview
```

Get data berita dari terminal:

```bash
curl "http://127.0.0.1:8000/api/news?limit=15&offset=0"
```

Response `/api/news` berbentuk paginated:

```json
{
  "items": [],
  "total": 0,
  "limit": 15,
  "offset": 0
}
```

Kalau `items` kosong, isi artikel dulu:

```bash
python -m app.workers.fetch_news
```

## 14. Jalankan Frontend Dashboard

Buka terminal baru, masuk ke folder frontend:

```bash
cd "/home/kahfismith/Kahfi/Project/Web Developement/kabar-saham-telegram-bot/frontend"
```

Install dependency jika belum:

```bash
npm install
```

Frontend memakai Tailwind CSS 4. Konfigurasi PostCSS ada di:

```text
frontend/postcss.config.js
```

Design token Tailwind seperti `accent`, `surface`, dan `line` didefinisikan di:

```text
frontend/app/globals.css
```

Type declaration global frontend ada di:

```text
frontend/global.d.ts
```

Frontend membaca backend API dari `frontend/.env.local`:

```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

Untuk memakai backend Heroku dari frontend lokal:

```env
NEXT_PUBLIC_API_BASE_URL=https://kabar-saham-api-5112a53f8769.herokuapp.com
```

Frontend otomatis menambahkan `/api`, jadi env boleh memakai domain root backend. Setelah mengubah `.env.local`, restart `npm run dev`.

Jalankan dashboard:

```bash
npm run dev
```

Buka:

```text
http://localhost:3000
```

Halaman penting:

```text
http://localhost:3000/news
http://localhost:3000/settings
http://localhost:3000/errors
```

Halaman `http://localhost:3000/news` memakai pagination 15 baris per halaman.

Tanggal di dashboard diformat dengan timezone `Asia/Jakarta`, contoh:

```text
18 Apr 2026, 22:30
```

Dashboard memakai aksen gradient hijau ringan pada area konten kanan setelah sidebar. Page container dan cards tetap tanpa wrapper tambahan agar grid data tetap clean.

Tab browser frontend memakai favicon dari:

```text
frontend/app/icon.ico
```

Logo sidebar frontend memakai asset:

```text
frontend/public/brand/kabar-saham.svg
```

## 15. Workflow Harian Local Development

Urutan umum saat development:

```bash
cd "/home/kahfismith/Kahfi/Project/Web Developement/kabar-saham-telegram-bot/backend"
source .venv/bin/activate
cd ..
docker compose up -d postgres
cd backend
alembic upgrade head
python -m app.workers.seed_sources
python -m app.workers.run_once --send-limit 1
uvicorn app.main:app --reload
```

Di terminal lain:

```bash
cd "/home/kahfismith/Kahfi/Project/Web Developement/kabar-saham-telegram-bot/frontend"
npm run dev
```

Telegram bot command worker di terminal lain:

```bash
cd "/home/kahfismith/Kahfi/Project/Web Developement/kabar-saham-telegram-bot/backend"
source .venv/bin/activate
python -m app.workers.telegram_bot
```

## 16. Checks

Backend tests:

```bash
cd backend
source .venv/bin/activate
python -m pytest
```

Frontend checks:

```bash
cd frontend
npm run typecheck
npm run lint
npm run build
```

## 17. Troubleshooting

### `GET /` 404 di log backend

Ini normal:

```text
GET / HTTP/1.1" 404 Not Found
GET /favicon.ico HTTP/1.1" 404 Not Found
GET /health HTTP/1.1" 200 OK
```

Backend tidak punya route `/` dan favicon. Pakai endpoint ini:

```text
http://127.0.0.1:8000/health
http://127.0.0.1:8000/docs
http://127.0.0.1:8000/api/news
```

### Docker daemon belum jalan

Jika muncul error seperti:

```text
failed to connect to the docker API
Cannot connect to the Docker daemon
```

Jalankan:

```bash
docker context use default
sudo systemctl enable --now docker
systemctl is-active docker
```

Jika output sudah `active`, ulangi:

```bash
docker compose up -d postgres
```

### Permission denied ke Docker socket

Jika muncul:

```text
permission denied while trying to connect to the Docker daemon socket
```

Tambahkan user ke group Docker:

```bash
sudo usermod -aG docker $USER
```

Lalu logout/login atau restart session terminal.

### Tabel PostgreSQL kosong

Pastikan sudah menjalankan:

```bash
cd "/home/kahfismith/Kahfi/Project/Web Developement/kabar-saham-telegram-bot"
docker compose up -d postgres
cd backend
alembic upgrade head
python -m app.workers.seed_sources
python -m app.workers.fetch_news
```

### `articles` kosong

Cek fetch output dan error log:

```bash
python -m app.workers.fetch_news
docker exec -it kabar-saham-postgres psql -U kabar_saham -d kabar_saham -c "SELECT id, module, error_message, detail FROM error_logs ORDER BY id DESC LIMIT 10;"
```

### `Unauthorized` saat Telegram

Token salah, sudah direvoke, atau bukan token bot yang sama.

Fix:

1. Revoke token di BotFather.
2. Buat token baru.
3. Update `TELEGRAM_BOT_TOKEN` di `backend/.env`.
4. Test lagi:

```bash
python -c "import asyncio; from telegram import Bot; from app.core.config import settings; me = asyncio.run(Bot(settings.telegram_bot_token).get_me()); print(me.username)"
```

### `Chat not found`

Bot belum pernah menerima `/start` dari chat target, atau user masih `inactive`.

Fix:

1. Kirim `/start` ke bot.
2. Pastikan user muncul di dashboard Users dengan status `active`.
3. Copy ulang `chat.id`.

### `Forbidden`

Biasanya bot tidak boleh mengirim ke target:

- Untuk private chat: user belum klik `/start`.
- Untuk channel: bot belum jadi admin channel.

### `pending=0`

Tidak ada artikel dengan status `pending`.

Cek:

```bash
docker exec -it kabar-saham-postgres psql -U kabar_saham -d kabar_saham -c "SELECT status, COUNT(*) FROM articles GROUP BY status;"
```

Jika semua `failed`, reset untuk testing:

```bash
docker exec -it kabar-saham-postgres psql -U kabar_saham -d kabar_saham -c "UPDATE articles SET status='pending' WHERE status='failed';"
```

## 18. Catatan Production

Database project ini sudah diarahkan ke PostgreSQL. Untuk production nanti, tambahkan:

- scheduler process
- admin authentication
- retry policy
- source management dari dashboard
- deployment process
