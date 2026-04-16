# Kabar Saham Bot

Sistem ini adalah platform sederhana untuk:
- mengambil berita saham dari web dengan pendekatan **hybrid**:
  - RSS
  - API
  - scraping fallback
- mengirim berita ke **Telegram Bot / Channel**
- menyediakan **dashboard admin** untuk monitoring operasional

## Tujuan Project

Project ini dibuat untuk membantu:
- mengumpulkan berita saham dari beberapa sumber
- mengirimkan berita ke Telegram
- memantau user bot Telegram
- memantau pertumbuhan user
- memantau user aktif, idle, dan inactive
- memantau berita yang masuk / terupload
- memantau error log
- mengirim pengumuman global dari admin

---

# Tech Stack

## Backend
- **FastAPI**
- **SQLAlchemy 2.x**
- **Alembic**
- **Pydantic Settings**
- **APScheduler**
- **python-telegram-bot**
- **httpx**
- **feedparser**
- **BeautifulSoup4**
- **lxml**
- **Loguru**
- **python-dotenv**

## Frontend
- **Next.js**
- **TypeScript**
- **Tailwind CSS**
- **TanStack Query**
- **React Hook Form**
- **Zod**
- **Recharts**
- **Lucide React**
- **shadcn/ui** *(opsional, untuk UI component)*
- **clsx**
- **tailwind-merge**
- **class-variance-authority**

## Database
- **SQLite** untuk local development
- **PostgreSQL** untuk production

## Local Development
- **Uvicorn** untuk menjalankan FastAPI
- **Node.js** untuk menjalankan Next.js
- **Telegram polling mode** untuk testing bot di local

---

# Fitur Utama

## Telegram
- mencatat user baru saat `/start`
- update `last_active_at`
- mengirim berita ke Telegram
- menerima pengumuman admin

## News Collector
- ambil berita dari RSS
- ambil berita dari API
- scraping fallback jika perlu
- simpan berita ke database
- filter duplikat sederhana berdasarkan URL

## Dashboard Admin
- overview statistik sederhana
- monitoring users
- monitoring berita
- monitoring error logs
- announcements global
- settings source dasar

---

# Dashboard Menu

## 1. Overview
Menampilkan ringkasan:
- total users
- new users today
- active users
- idle users
- inactive users
- news today
- sent today
- errors today

Tambahan:
- recent news
- recent errors
- recent announcements *(opsional)*

## 2. Users
Menampilkan:
- total users
- user baru hari ini
- user baru 7 hari
- grafik pertumbuhan user
- daftar user
- status user:
  - active
  - idle
  - inactive

Kolom tabel user:
- Username
- Telegram ID
- Nama
- Join Date
- Last Active
- Status

## 3. News
Menampilkan:
- daftar berita masuk
- source
- published time
- collected time
- delivery status
- link artikel asli

Kolom tabel news:
- Title
- Source
- Published At
- Collected At
- Delivery Status
- URL

## 4. Error Logs
Menampilkan:
- waktu error
- module
- error message
- detail
- status resolved / unresolved

## 5. Announcements
Menampilkan:
- form pengumuman global
- histori pengumuman
- status pengiriman

Kolom:
- Title
- Message
- Type
- Status
- Sent At

## 6. Settings
Menampilkan:
- daftar source
- interval fetch
- status source
- konfigurasi sederhana

---

# Arsitektur Sistem

## Alur kerja utama
1. collector membaca source berita
2. berita dinormalisasi
3. berita disimpan ke database
4. dicek duplikat sederhana
5. berita baru dikirim ke Telegram
6. dashboard membaca data dari database
7. admin bisa kirim announcement dari dashboard

---

# Struktur Project

```text
kabar-saham-bot/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── routers/
│   │   │   │   ├── overview.py
│   │   │   │   ├── users.py
│   │   │   │   ├── news.py
│   │   │   │   ├── errors.py
│   │   │   │   ├── announcements.py
│   │   │   │   └── settings.py
│   │   │   └── deps.py
│   │   │
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── database.py
│   │   │   ├── logger.py
│   │   │   └── security.py
│   │   │
│   │   ├── models/
│   │   │   ├── telegram_user.py
│   │   │   ├── article.py
│   │   │   ├── delivery.py
│   │   │   ├── error_log.py
│   │   │   ├── announcement.py
│   │   │   └── source.py
│   │   │
│   │   ├── schemas/
│   │   │   ├── overview.py
│   │   │   ├── telegram_user.py
│   │   │   ├── article.py
│   │   │   ├── error_log.py
│   │   │   ├── announcement.py
│   │   │   └── source.py
│   │   │
│   │   ├── repositories/
│   │   │   ├── user_repository.py
│   │   │   ├── article_repository.py
│   │   │   ├── delivery_repository.py
│   │   │   ├── error_repository.py
│   │   │   ├── announcement_repository.py
│   │   │   └── source_repository.py
│   │   │
│   │   ├── services/
│   │   │   ├── overview_service.py
│   │   │   ├── user_service.py
│   │   │   ├── article_service.py
│   │   │   ├── delivery_service.py
│   │   │   ├── error_service.py
│   │   │   ├── announcement_service.py
│   │   │   ├── source_service.py
│   │   │   ├── telegram_service.py
│   │   │   └── dedupe_service.py
│   │   │
│   │   ├── collectors/
│   │   │   ├── base.py
│   │   │   ├── rss_collector.py
│   │   │   ├── api_collector.py
│   │   │   └── scraper_collector.py
│   │   │
│   │   ├── workers/
│   │   │   ├── fetch_news.py
│   │   │   ├── send_pending_news.py
│   │   │   └── send_announcements.py
│   │   │
│   │   └── main.py
│   │
│   ├── alembic/
│   ├── tests/
│   ├── requirements.txt
│   └── .env
│
├── frontend/
│   ├── app/
│   │   ├── layout.tsx
│   │   ├── page.tsx
│   │   ├── users/
│   │   │   └── page.tsx
│   │   ├── news/
│   │   │   └── page.tsx
│   │   ├── errors/
│   │   │   └── page.tsx
│   │   ├── announcements/
│   │   │   └── page.tsx
│   │   └── settings/
│   │       └── page.tsx
│   │
│   ├── components/
│   │   ├── layout/
│   │   │   ├── sidebar.tsx
│   │   │   ├── header.tsx
│   │   │   └── page-container.tsx
│   │   ├── cards/
│   │   │   ├── stat-card.tsx
│   │   │   └── status-card.tsx
│   │   ├── tables/
│   │   │   ├── users-table.tsx
│   │   │   ├── news-table.tsx
│   │   │   ├── errors-table.tsx
│   │   │   └── announcements-table.tsx
│   │   ├── charts/
│   │   │   └── user-growth-chart.tsx
│   │   └── forms/
│   │       └── announcement-form.tsx
│   │
│   ├── hooks/
│   │   ├── use-users.ts
│   │   ├── use-news.ts
│   │   ├── use-errors.ts
│   │   └── use-announcements.ts
│   │
│   ├── lib/
│   │   ├── api.ts
│   │   ├── utils.ts
│   │   ├── validators.ts
│   │   └── constants.ts
│   │
│   ├── types/
│   │   ├── user.ts
│   │   ├── article.ts
│   │   ├── error.ts
│   │   └── announcement.ts
│   │
│   └── package.json
│
└── README.md
```

---

# Struktur Backend

## `api/routers`
Berisi endpoint API untuk dashboard.

Contoh:
- `overview.py`
- `users.py`
- `news.py`
- `errors.py`
- `announcements.py`
- `settings.py`

## `core`
Berisi konfigurasi inti.

Contoh:
- koneksi database
- config `.env`
- logger
- helper security sederhana

## `models`
Berisi model database / ORM.

## `schemas`
Berisi schema request / response.

## `repositories`
Berisi query database agar tidak bercampur dengan business logic.

## `services`
Berisi logic utama aplikasi.

Contoh:
- hitung statistik overview
- simpan user Telegram
- kirim berita
- buat announcement
- catat error

## `collectors`
Berisi logic pengambilan berita dari source.

Jenis:
- RSS
- API
- Scraper fallback

## `workers`
Berisi job berkala.

Contoh:
- fetch berita
- kirim berita pending
- kirim announcement

---

# Struktur Frontend

## `app`
Berisi routing halaman dashboard.

Halaman:
- Overview
- Users
- News
- Error Logs
- Announcements
- Settings

## `components`
Komponen UI reusable.

Contoh:
- sidebar
- header
- stat card
- table
- chart
- form

## `hooks`
Custom hooks untuk fetch data dari backend.

## `lib`
Helper frontend.

Contoh:
- konfigurasi API
- validator
- util umum

## `types`
Tipe data TypeScript untuk response API.

---

# Database Schema Minimal

## `telegram_users`
Menyimpan data user Telegram.

Kolom:
- id
- telegram_user_id
- username
- first_name
- joined_at
- last_active_at
- status

## `articles`
Menyimpan berita yang masuk.

Kolom:
- id
- title
- url
- source
- published_at
- collected_at
- summary
- status

## `deliveries`
Menyimpan log pengiriman berita.

Kolom:
- id
- article_id
- target_type
- target_id
- status
- sent_at
- error_message

## `error_logs`
Menyimpan log error sistem.

Kolom:
- id
- module
- error_message
- detail
- created_at
- resolved

## `announcements`
Menyimpan pengumuman admin.

Kolom:
- id
- title
- message
- type
- status
- created_at
- sent_at

## `sources`
Menyimpan daftar sumber berita.

Kolom:
- id
- name
- type
- url
- is_active
- last_checked_at
- status

---

# Backend API Endpoints

## Overview
- `GET /api/overview`

## Users
- `GET /api/users`
- `GET /api/users/stats`

## News
- `GET /api/news`
- `GET /api/news/{id}`

## Error Logs
- `GET /api/errors`
- `PATCH /api/errors/{id}/resolve`

## Announcements
- `GET /api/announcements`
- `POST /api/announcements`
- `POST /api/announcements/{id}/send`

## Settings / Sources
- `GET /api/sources`
- `POST /api/sources`
- `PATCH /api/sources/{id}`

---

# Rekomendasi Backend Libraries

```txt
fastapi
uvicorn[standard]
sqlalchemy
alembic
pydantic-settings
httpx
feedparser
beautifulsoup4
lxml
python-telegram-bot
apscheduler
loguru
python-dotenv
pytest
pytest-asyncio
```

---

# Rekomendasi Frontend Libraries

```bash
next
react
react-dom
typescript
tailwindcss
@tanstack/react-query
axios
recharts
react-hook-form
zod
lucide-react
class-variance-authority
clsx
tailwind-merge
```

---

# Environment Variables

Contoh `.env` backend:

```env
APP_NAME=Kabar Saham Bot
APP_ENV=development
APP_DEBUG=true
API_V1_PREFIX=/api

DATABASE_URL=sqlite:///./kabar_saham.db

TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=your_test_chat_id
TELEGRAM_USE_POLLING=true

NEWS_FETCH_INTERVAL_MINUTES=5
ANNOUNCEMENT_CHECK_INTERVAL_MINUTES=1

LOG_LEVEL=INFO
```

Contoh `.env.local` frontend:

```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000/api
```

---

# Local Development

## Backend
Jalankan backend FastAPI dengan:
- Uvicorn
- database SQLite

## Frontend
Jalankan dashboard Next.js di local.

## Telegram
Untuk local testing:
- gunakan **polling**
- jangan webhook dulu

## Scheduler
Untuk awal:
- APScheduler atau cron sederhana

---

# Workflow Development

## Tahap 1
- setup backend FastAPI
- setup database
- setup model dasar
- setup endpoint Overview / Users / News / Errors

## Tahap 2
- setup collector RSS
- simpan berita ke database
- buat dedupe sederhana

## Tahap 3
- setup bot Telegram
- simpan user saat `/start`
- update `last_active_at`
- kirim berita test

## Tahap 4
- setup dashboard Next.js
- tampilkan overview
- tampilkan users
- tampilkan news
- tampilkan errors

## Tahap 5
- setup announcements
- setup settings source
- tambah scraping fallback

---

# Cara Menjalankan Project

## Backend

Masuk ke folder backend:

```bash
cd backend
```

Buat virtual environment lalu install dependency:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Jalankan migrasi database:

```bash
alembic upgrade head
```

Jalankan backend:

```bash
uvicorn app.main:app --reload
```

## Frontend

Masuk ke folder frontend:

```bash
cd frontend
```

Install dependency:

```bash
npm install
```

Jalankan frontend:

```bash
npm run dev
```

## Telegram Bot

Untuk local testing, jalankan bot dengan mode polling melalui worker/service terpisah.

Contoh:

```bash
python -m app.workers.send_pending_news
```

atau script khusus bot jika dipisah.

---

# Catatan Implementasi

- mulai dari **RSS dulu**
- API dipakai jika tersedia
- scraping dipakai sebagai fallback
- gunakan **SQLite** saat local
- gunakan **PostgreSQL** saat production
- gunakan **polling** untuk bot saat development local
- buat filter duplikat sederhana berdasarkan `url`
- simpan semua error penting ke `error_logs`

---

# MVP Scope

MVP project ini mencakup:
- collector RSS
- database sederhana
- Telegram bot user tracking
- pengiriman berita ke Telegram
- dashboard monitoring dasar
- user growth sederhana
- status user active / idle / inactive
- error logs
- admin announcements

---

# Future Improvement

Pengembangan selanjutnya bisa mencakup:
- PostgreSQL production
- auth admin
- role management
- scraper multi-source yang lebih kuat
- retry system
- queue system
- AI summarization
- tagging emiten otomatis
- channel + bot dual delivery
