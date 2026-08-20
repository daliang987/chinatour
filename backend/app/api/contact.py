from fastapi import APIRouter

from ..email import notify_guide, send_confirmation
from ..models import ContactMessage, get_session
from ..schemas import ContactRequest

router = APIRouter(prefix="/api", tags=["contact"])


@router.post("/contact")
async def submit_contact(req: ContactRequest):
    """Handle contact form submission."""
    session = get_session()
    try:
        record = ContactMessage(
            name=req.name,
            email=req.email,
            phone=req.phone,
            destination=req.destination,
            travel_date=req.travel_date,
            group_size=req.group_size,
            message=req.message,
        )
        session.add(record)
        session.commit()

        # Send emails (fire-and-forget pattern — don't block on failure)
        try:
            await send_confirmation(req.email, req.name, req.destination)
        except Exception:
            pass  # Don't fail the request if confirmation email bounces
        try:
            await notify_guide(req.name, req.email, req.destination, req.group_size, req.travel_date, req.message)
        except Exception:
            pass

        return {"ok": True, "message": "Inquiry received! We will get back to you soon."}
    finally:
        session.close()
