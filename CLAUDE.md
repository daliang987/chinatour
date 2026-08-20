# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Wendy's China Tour — a personal website for a Beijing/Shanghai/Hong Kong tour guide, targeting foreign tourists in English. Pure showcase + inquiry form via WhatsApp/WeChat/email. No payment or booking functionality.

```
chinatour/
├── frontend/                # Vue 3 + Vite SPA
│   ├── src/
│   │   ├── main.js          # Entry: creates app, registers router
│   │   ├── App.vue           # Root: calls useTheme().loadActiveTheme() on mount, dynamic page title
│   │   ├── styles/main.css   # Global CSS: CSS custom properties (--color-primary, --color-bg-alt, etc.)
│   │   ├── components/       # Shared: Navigation.vue, Footer.vue
│   │   ├── composables/      # useTheme.js — loads active theme from API, applies CSS vars to documentElement
│   │   ├── views/            # Public: Home, Tours, Itineraries, About, Contact
│   │   └── views/admin/      # CMS: Login, Layout, Dashboard, SiteSettings, Themes, Messages, Destinations, Features, Reviews, Tours, ContentList.vue
│   ├── vite.config.js        # Dev proxy: /api → http://localhost:8002
│   ├── index.html            # Title: "Wendy's China Tour"
│   └── package.json
├── backend/                 # FastAPI REST API
│   ├── app/
│   │   ├── main.py           # App factory: CORSMiddleware, health check, router registration, StaticFiles mount for production
│   │   ├── config.py         # Env vars via python-dotenv: DB, SMTP, CORS
│   │   ├── models.py         # SQLAlchemy ORM: all tables + init_db() + get_session()
│   │   ├── schemas.py        # Pydantic request/response validation models
│   │   ├── email.py          # Lazy ConnectionConfig, send_confirmation + notify_guide
│   │   ├── api/
│   │   │   ├── contact.py    # POST /api/contact — form submission → MySQL + emails
│   │   │   ├── admin_auth.py # POST /api/admin/login, GET /api/admin/me, DELETE /api/admin/logout (bcrypt auth, session cookie)
│   │   │   ├── admin_messages.py # CRUD /api/admin/messages/*
│   │   │   ├── content.py    # Public GET + Auth-protected POST/PUT/DELETE for all content entities
│   │   │   └── theme.py      # Theme presets: GET /api/theme/active, PUT /api/theme/activate/{slug}, PUT /api/theme/custom/{id}
│   │   ├── requirements.txt  # fastapi, uvicorn, sqlalchemy, pymysql, alembic, passlib[bcrypt], fastapi-mail
│   │   └── .env              # Database credentials, SMTP settings, CORS origins
│   └── setup-db.sql          # Full database schema + seed data
└── README.md
```

## Common Commands

### Frontend (Vue 3 + Vite)
```bash
cd frontend
npm run dev          # Start dev server on :5173
npm run build        # Build static assets for production
```

### Backend (FastAPI)
```bash
cd backend
uvicorn app.main:app --host 0.0.0.0 --port 8002 --reload
```

Production deployment: serve frontend dist via FastAPI's StaticFiles mount at `/`.

### Database
```bash
mysql -u root -ptrsadmin < backend/setup-db.sql
```

## Architecture Notes

### Routing
- Frontend uses Vue Router 4 with `createWebHistory` (HTML5 mode).
- Public pages: `/`, `/tours`, `/itineraries`, `/about`, `/contact`.
- Admin panel: `/admin/*` with auth guard that calls `GET /api/admin/me` before each navigation.
- The auth guard must reference `router` **after** `createRouter()` is called — never before.

### Theme System
- `useTheme()` composable fetches active theme from `/api/theme/active` and maps DB fields to CSS custom properties (`--color-primary`, `--hero-gradient-start`, etc.) applied directly to `document.documentElement.style.setProperty()`.
- Theme changes are real-time, no rebuild needed.
- Preset themes include: Classic Red, Ocean Blue, Jade Green, Royal Gold.

### API Patterns
- Content APIs split into public GET endpoints and auth-gated writes (POST/PUT/DELETE).
- Auth enforced in `main.py` by appending `_require_admin` dependency to write routes.
- Session-based auth: cookies (HttpOnly), not JWT. Password hashing uses bcrypt via the `bcrypt` package directly (not passlib).
- All datetime comparisons use naive UTC (no tzinfo) to match MariaDB TIMESTAMP behavior.
- SQLAlchemy relationships requiring nested serialization (Tour→highlights, Itinerary→days_list) must use `joinedload()` to avoid DetachedInstanceError.

### Frontend-Backend Communication
- Dev: Vite dev server proxies `/api` requests to `http://localhost:8002`.
- Production: FastAPI serves built frontend files at `/` via StaticFiles mount.

### Admin Panel Structure
- Most admin sections (Destinations, Features, Reviews) share a generic `ContentList.vue` component with field definitions passed as props.
- Sites Settings has a preview-edit toggle pattern: read-only display view → edit form → save returns to preview.
- Themes page supports color pickers per preset with individual PATCH-like PUT updates.

### Key Files to Know
| File | Purpose |
|------|---------|
| `frontend/src/router/index.js` | Route definitions + auth guard |
| `frontend/src/composables/useTheme.js` | CSS variable theme application |
| `frontend/src/views/admin/Layout.vue` | Admin sidebar layout wrapper |
| `frontend/src/views/admin/ContentList.vue` | Reusable table+dialog CRUD |
| `backend/app/main.py` | App factory, middleware, router registration |
| `backend/app/api/content.py` | Core content API (need joinedload for relations) |
| `backend/app/api/admin_auth.py` | Login/logout/session management |
| `backend/app/models.py` | All SQLAlchemy model definitions |
| `backend/setup-db.sql` | Complete schema + seed data (uses standard SQL escaping: `''` for apostrophes) |
