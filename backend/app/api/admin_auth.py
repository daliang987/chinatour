import secrets
from datetime import datetime, timedelta, timezone

import bcrypt
from fastapi import APIRouter, HTTPException, Request, Response
from fastapi.responses import JSONResponse
from sqlalchemy import select

from ..models import AdminSession, AdminUser, get_session
from ..schemas import ChangePasswordRequest, LoginRequest

router = APIRouter(prefix="/api/admin", tags=["admin-auth"])


def _now_utc():
    """Return naive UTC datetime (matches MariaDB TIMESTAMP behavior)."""
    from datetime import timezone as dtz

    return datetime.now(dtz.utc).replace(tzinfo=None)


def _hash_password(password: str) -> str:
    return bcrypt.hashpw(
        password.encode("utf-8"), bcrypt.gensalt()
    ).decode("utf-8")


def _verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(
        password.encode("utf-8"), hashed.encode("utf-8")
    )


@router.post("/login")
async def login(req: LoginRequest, response: Response):
    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        user = session.execute(
            select(AdminUser).where(AdminUser.username == req.username)
        ).scalar_one_or_none()

        if not user or not _verify_password(req.password, user.password_hash):
            return JSONResponse(
                status_code=401, content={"detail": "Invalid credentials"}
            )

        # Create session token
        token = secrets.token_urlsafe(64)
        expires_at = _now_utc() + timedelta(hours=24)

        session.add(AdminSession(token=token, user_id=user.id, expires_at=expires_at))
        session.commit()

        # Clean expired sessions
        session.execute(
            AdminSession.__table__.delete().where(AdminSession.expires_at < _now_utc())
        )
        session.commit()

        response.set_cookie(
            key="session_token",
            value=token,
            httponly=True,
            samesite="lax",
            max_age=86400,
            path="/",
        )
        return {"ok": True, "username": user.username}
    finally:
        session.close()


@router.get("/me")
async def get_me(request: Request):
    """Check if currently logged in. Returns 401 if not."""
    token = request.cookies.get("session_token")
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")

    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        session_rec = session.execute(
            select(AdminSession).where(AdminSession.token == token)
        ).scalar_one_or_none()

        if not session_rec or session_rec.expires_at < _now_utc():
            raise HTTPException(status_code=401, detail="Session expired")

        user = session.execute(
            select(AdminUser).where(AdminUser.id == session_rec.user_id)
        ).scalar_one_or_none()

        return {"username": user.username}
    finally:
        session.close()


@router.delete("/logout")
async def logout(request: Request):
    token = request.cookies.get("session_token")
    if token:
        from sqlalchemy import delete as sa_delete
        from sqlalchemy.orm import Session

        session: Session = get_session()
        try:
            session.execute(sa_delete(AdminSession).where(AdminSession.token == token))
            session.commit()
        finally:
            session.close()

    resp = Response()
    resp.delete_cookie(key="session_token", path="/")
    return {"ok": True}


@router.put("/change-password")
async def change_password(req: ChangePasswordRequest, request: Request):
    """Change the logged-in admin's password. Requires valid session + current password."""
    from sqlalchemy.orm import Session

    token = request.cookies.get("session_token")
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")

    session: Session = get_session()
    try:
        session_rec = session.execute(
            select(AdminSession).where(AdminSession.token == token)
        ).scalar_one_or_none()
        if not session_rec or session_rec.expires_at < _now_utc():
            raise HTTPException(status_code=401, detail="Session expired")

        user = session.execute(
            select(AdminUser).where(AdminUser.id == session_rec.user_id)
        ).scalar_one_or_none()

        if not user or not _verify_password(req.old_password, user.password_hash):
            raise HTTPException(status_code=400, detail="Current password is incorrect")

        if len(req.new_password) < 6:
            raise HTTPException(status_code=400, detail="New password must be at least 6 characters")

        user.password_hash = _hash_password(req.new_password)
        session.commit()
        return {"ok": True}
    finally:
        session.close()
