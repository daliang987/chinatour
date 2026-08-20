from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .api.admin_auth import router as admin_auth_router, _now_utc
from .api.admin_messages import router as admin_messages_router
from .api.content import router as content_router
from .api.contact import router as contact_router
from .api.theme import router as theme_router
from .api.upload import router as upload_router
from .config import ALLOWED_ORIGINS, UPLOAD_DIR

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIST = BASE_DIR / ".." / "frontend" / "dist"

app = FastAPI(title="Wendy's China Tour API", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check
@app.get("/health")
async def health():
    return {"status": "ok"}


# ============================================================
# Admin auth dependency
# ============================================================

def _require_admin(request: Request):
    from sqlalchemy import select
    from sqlalchemy.orm import Session

    token = request.cookies.get("session_token")
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")

    session: Session = get_session()
    try:
        from .models import AdminSession
        rec = session.execute(
            select(AdminSession).where(AdminSession.token == token)
        ).scalar_one_or_none()
        if not rec or rec.expires_at < _now_utc():
            raise HTTPException(status_code=401, detail="Session expired")
        return rec
    finally:
        session.close()


def get_session():
    from .models import get_session as _gs
    return _gs()


# --- Public APIs (no auth) ---
app.include_router(contact_router)          # POST /api/contact
app.include_router(admin_auth_router)       # POST/GET/DELETE /api/admin/*

# Authenticated APIs
auth_dep = Depends(_require_admin)

app.include_router(admin_messages_router)   # GET/PUT/DELETE /api/admin/messages
app.include_router(theme_router)            # mix of public + auth endpoints

# Content API — write operations require auth
for route in content_router.routes:
    if route.methods and route.methods & {"POST", "PUT", "DELETE"}:
        route.dependencies.append(auth_dep)
app.include_router(content_router)          # all routes together (GETs free, writes gated)

# Upload API — requires auth
for route in upload_router.routes:
    if route.methods and route.methods & {"POST", "PUT", "DELETE"}:
        route.dependencies.append(auth_dep)
app.include_router(upload_router)           # POST/DELETE /api/upload/*


# Serve uploaded files
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")

# Serve frontend static files (after `npm run build`)
if FRONTEND_DIST.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIST), html=True), name="frontend")
