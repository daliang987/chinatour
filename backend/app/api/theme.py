"""Theme management API."""

from fastapi import APIRouter, HTTPException

from ..models import ThemeSetting, get_session
from ..schemas import ThemeSettingResponse, ThemeSettingUpdate

router = APIRouter(prefix="/api/theme", tags=["theme"])


@router.get("/active", response_model=ThemeSettingResponse)
def get_active_theme():
    """Get currently active theme (public)."""
    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        row = session.query(ThemeSetting).filter_by(is_active=True).first()
        if not row:
            # Fallback to first preset
            row = session.query(ThemeSetting).order_by(ThemeSetting.id).first()
        return row or {}
    finally:
        session.close()


@router.get("/presets", response_model=list[ThemeSettingResponse])
def list_presets():
    """List all theme presets (public)."""
    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        rows = session.query(ThemeSetting).order_by(ThemeSetting.order_index if hasattr(ThemeSetting, 'order_index') else ThemeSetting.id).all()
        return rows
    finally:
        session.close()


@router.put("/activate/{slug}")
def activate_theme(slug: str):
    """Activate a theme preset by slug (auth required via main.py dependency)."""
    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        # Deactivate all
        session.query(ThemeSetting).update({ThemeSetting.is_active: False})

        # Activate target
        target = session.query(ThemeSetting).filter_by(slug=slug).first()
        if not target:
            raise HTTPException(status_code=404, detail="Theme not found")

        target.is_active = True
        session.commit()
        return {"ok": True, "slug": slug}
    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        session.close()


@router.put("/custom/{id}")
def update_theme(id: int, data: ThemeSettingUpdate):
    """Edit a theme's colors (auth required)."""
    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        row = session.query(ThemeSetting).get(id)
        if not row:
            raise HTTPException(status_code=404, detail="Theme not found")

        for key, value in data.model_dump().items():
            if value is not None:
                setattr(row, key, value)

        session.commit()
        return {"ok": True}
    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        session.close()
