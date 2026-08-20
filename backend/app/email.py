from fastapi_mail import ConnectionConfig, FastMail, MessageSchema

from .config import (
    FROM_EMAIL,
    GUIDE_EMAIL,
    SMTP_HOST,
    SMTP_PASSWORD,
    SMTP_PORT,
    SMTP_USER,
)


def _get_conf():
    """Lazily build SMTP config — only when actually needed."""
    if not SMTP_HOST:
        return None
    try:
        return ConnectionConfig(
            MAIL_USERNAME=SMTP_USER,
            MAIL_FROM=FROM_EMAIL,
            MAIL_PASSWORD=SMTP_PASSWORD,
            MAIL_PORT=SMTP_PORT,
            MAIL_SERVER=SMTP_HOST,
            MAIL_STARTTLS=True,
        )
    except Exception:
        return None


async def send_confirmation(to_email: str, name: str, destination: str):
    """Send auto-reply to the customer."""
    conf = _get_conf()
    if not conf:
        return

    subject = "Thank you for your inquiry — Wendy's China Tour"
    body = (
        f"Hi {name},\n\n"
        f"Thank you for reaching out! We have received your interest in our {destination} tour package.\n\n"
        f"We will get back to you within 24 hours with a personalized itinerary and pricing.\n\n"
        f"Best regards,\nWendy — Your China Tour Guide"
    )
    message = MessageSchema(subject, [to_email], body, subtype="plain")
    fm = FastMail(conf)
    await fm.send_message(message)


async def notify_guide(name: str, email: str, destination: str, group_size: int | None, travel_date: str | None, message_text: str):
    """Send notification to the guide."""
    conf = _get_conf()
    if not conf:
        return
    if not GUIDE_EMAIL:
        return

    subject = f"New Tour Inquiry — {destination}"
    body = (
        f"You have a new inquiry from {name}:\n\n"
        f"Email: {email}\n"
        f"Destination: {destination}\n"
        f"Travel Date: {travel_date or 'Not specified'}\n"
        f"Group Size: {group_size or 'Not specified'}\n\n"
        f"Message:\n{message_text}"
    )
    message = MessageSchema(subject, [GUIDE_EMAIL], body, subtype="plain")
    fm = FastMail(conf)
    await fm.send_message(message)
