# chinatour — Wendy's China Tour Website

A personal tour guide website for English-speaking visitors to China (Beijing, Shanghai, Hong Kong).

**Stack:** Vue 3 + Vite (frontend) / FastAPI (backend) / MySQL (database)

---

## Quick Start

```bash
# 1. Install frontend dependencies
cd frontend && npm install

# 2. Install backend dependencies
cd ../backend && pip install -r requirements.txt

# 3. Set up MySQL database
#    Run: mysql -u root -p < setup-db.sql
#    Or manually create the DB and user (see below)

# 4. Configure backend
cp .env.example .env
# Edit .env with your MySQL credentials and SMTP settings

# 5. Start backend
uvicorn app.main:app --reload --port 8000

# 6. In another terminal, start frontend dev server
cd ../frontend && npm run dev
```

Frontend: http://localhost:5173 (with `/api/*` proxied to backend)
Backend API docs: http://localhost:8000/docs

---

## Database Setup

### SQL file (run via CLI):

```bash
mysql -u root -p < backend/setup-db.sql
```

Or run the SQL manually in `backend/setup-db.sql`. It creates the database, an app user, and the `contact_messages` table.

### MariaDB / Windows users:
If you get `Authentication plugin not configured`, first set up a compatible MySQL user:

```bash
# Via MySQL CLI (may need sudo/admin on Windows)
mysql -u root
CREATE USER 'chinatour'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON chinatour.* TO 'chinatour'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

Then set `DB_USER=chinatour` and `DB_PASSWORD=your_password` in `.env`.

### Email (SMTP):
Update these in `.env` for contact form notifications:
- `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD` — your email provider's SMTP settings
- `GUIDE_EMAIL` — where inquiry notifications are sent

For Gmail: use [App Passwords](https://myaccount.google.com/apppasswords) (not your regular password).

---

## Production Build

```bash
# Build frontend
cd frontend && npm run build

# Serve everything from one process
cd ../backend
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

The backend auto-mounts the built frontend at `/`.

---

## Routes

| Path | Page |
|------|------|
| `/` | Home — Hero, destinations, features, reviews, CTA |
| `/tours` | Tours — Tabbed Beijing / Shanghai / Hong Kong |
| `/itineraries` | Itineraries — Expandable trip cards |
| `/about` | About Me — Bio, qualifications, languages |
| `/contact` | Contact — Info panel + inquiry form |

---

## What to Prepare Before Launch

1. **Personal photos** (About page hero + site background images)
2. **Destination photos** (10–20 per city)
3. **Your real info** — name, bio, qualifications, language skills
4. **Contact details** — WeChat ID, WhatsApp number, email address
5. **Trip copy** — refined itinerary descriptions for each route
6. **Client testimonials** (if available)

Current placeholder images come from Unsplash and should be replaced with your own photography before going live.

---

## Project Structure

```
chinatour/
├── frontend/               # Vue 3 SPA
│   ├── src/
│   │   ├── views/          # Home, Tours, Itineraries, About, Contact
│   │   ├── components/     # Navigation, Footer
│   │   └── styles/main.css # Global CSS variables & reset
│   ├── vite.config.js      # Dev proxy for /api → backend
│   └── package.json
├── backend/                # FastAPI
│   ├── app/
│   │   ├── main.py         # Entry point (StaticFiles + API routes)
│   │   ├── api/contact.py  # POST /api/contact handler
│   │   ├── models.py       # SQLAlchemy models
│   │   ├── schemas.py      # Pydantic request validation
│   │   ├── config.py       # Env-based configuration
│   │   └── email.py        # SMTP notification logic
│   ├── requirements.txt
│   ├── setup-db.sql        # Database initialization script
│   └── .env.example        # Environment variable template
└── README.md
```
