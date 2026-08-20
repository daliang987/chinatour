"""Admin endpoints for viewing contact form messages."""

from fastapi import APIRouter, HTTPException, Query

from ..models import ContactMessage, get_session
from ..schemas import MessageResponse, MessageUpdate

router = APIRouter(prefix="/api/admin", tags=["admin-messages"])


@router.get("/messages", response_model=list[MessageResponse])
def list_messages(
    include_ignored: bool = Query(False),
    read_status: bool | None = Query(None),
):
    """List contact form messages (auth required).

    - Default: show non-ignored only
    - include_ignored=true: also show ignored messages
    - read_status filter can further narrow results
    """
    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        q = session.query(ContactMessage)
        # By default exclude ignored
        if not include_ignored:
            q = q.filter_by(ignored=False)
        # read_status filter on top of the base query
        if read_status is not None:
            q = q.filter_by(read=read_status)
        return q.order_by(ContactMessage.created_at.desc()).all()
    finally:
        session.close()


@router.put("/messages/{msg_id}")
def update_message(msg_id: int, data: MessageUpdate):
    """Update read/priority/ignored status of a message."""
    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        obj = session.query(ContactMessage).get(msg_id)
        if not obj:
            raise HTTPException(status_code=404, detail="Not found")
        for key, value in data.model_dump().items():
            if value is not None:
                setattr(obj, key, value)
        session.commit()
        return {"ok": True}
    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        session.close()


@router.delete("/messages/{msg_id}")
def delete_message(msg_id: int):
    """Delete a message."""
    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        obj = session.query(ContactMessage).get(msg_id)
        if not obj:
            raise HTTPException(status_code=404, detail="Not found")
        session.delete(obj)
        session.commit()
        return {"ok": True}
    except HTTPException:
        raise
    finally:
        session.close()
