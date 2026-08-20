from datetime import datetime, date

from pydantic import BaseModel, EmailStr


# ============================================================
# Contact form
# ============================================================


class ContactRequest(BaseModel):
    name: str
    email: EmailStr
    phone: str | None = None
    destination: str
    travel_date: str | None = None
    group_size: int | None = None
    message: str


# ============================================================
# Auth
# ============================================================


class LoginRequest(BaseModel):
    username: str
    password: str


class AdminMe(BaseModel):
    username: str


class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str


# ============================================================
# Site settings (singleton row id=1)
# ============================================================


class SiteSettingsUpdate(BaseModel):
    site_name: str | None = None
    site_tagline: str | None = None
    footer_text: str | None = None
    contact_wechat: str | None = None
    contact_whatsapp: str | None = None
    contact_email: str | None = None
    response_time: str | None = None
    about_photo_url: str | None = None
    about_bio: str | None = None
    about_philosophy: str | None = None
    about_languages: str | None = None


class SiteSettingsResponse(BaseModel):
    id: int
    site_name: str
    site_tagline: str | None
    footer_text: str | None
    contact_wechat: str | None
    contact_whatsapp: str | None
    contact_email: str | None
    response_time: str | None
    about_photo_url: str | None
    about_bio: str | None
    about_philosophy: str | None
    about_languages: str | None


# ============================================================
# Destinations / Features / Reviews
# ============================================================


class DestinationCreate(BaseModel):
    name: str
    icon: str | None = None
    description: str
    order_index: int = 0
    active: bool = True


class DestinationUpdate(BaseModel):
    name: str | None = None
    icon: str | None = None
    description: str | None = None
    order_index: int | None = None
    active: bool | None = None


class DestinationResponse(BaseModel):
    id: int
    name: str
    icon: str | None
    description: str
    order_index: int
    active: bool


class FeatureCreate(BaseModel):
    icon: str | None = None
    title: str
    description: str
    order_index: int = 0
    active: bool = True


class FeatureUpdate(BaseModel):
    icon: str | None = None
    title: str | None = None
    description: str | None = None
    order_index: int | None = None
    active: bool | None = None


class FeatureResponse(BaseModel):
    id: int
    icon: str | None
    title: str
    description: str
    order_index: int
    active: bool


class ReviewCreate(BaseModel):
    platform: str | None = None
    username: str | None = None
    rating: int | None = 5
    text: str
    source_name: str | None = None
    source_url: str | None = None
    show_rating: bool = True
    order_index: int = 0
    active: bool = True


class ReviewUpdate(BaseModel):
    platform: str | None = None
    username: str | None = None
    rating: int | None = None
    text: str | None = None
    source_name: str | None = None
    source_url: str | None = None
    show_rating: bool | None = None
    order_index: int | None = None
    active: bool | None = None


class ReviewResponse(BaseModel):
    id: int
    platform: str | None
    username: str | None
    rating: int | None
    text: str
    source_name: str | None
    source_url: str | None
    show_rating: bool
    order_index: int
    active: bool


# ============================================================
# Tours + Highlights
# ============================================================


class TourHighlightCreate(BaseModel):
    title: str
    description: str
    image_url: str | None = None
    order_index: int = 0


class TourHighlightResponse(BaseModel):
    id: int
    tour_id: int
    title: str
    description: str
    image_url: str | None
    order_index: int


class TourCreate(BaseModel):
    slug: str
    label: str
    tagline: str | None = None
    description: str
    image_url: str | None = None
    order_index: int = 0
    active: bool = True
    highlights: list[TourHighlightCreate] = []


class TourUpdate(BaseModel):
    slug: str | None = None
    label: str | None = None
    tagline: str | None = None
    description: str | None = None
    image_url: str | None = None
    order_index: int | None = None
    active: bool | None = None
    highlights: list[TourHighlightCreate] | None = None


class TourWithHighlightsResponse(BaseModel):
    id: int
    slug: str
    label: str
    tagline: str | None
    description: str
    image_url: str | None
    order_index: int
    active: bool
    highlights: list[TourHighlightResponse]


# ============================================================
# Itineraries + Days
# ============================================================


class ItineraryDayCreate(BaseModel):
    day_label: str
    title: str
    items: list[str]
    order_index: int = 0


class ItineraryDayResponse(BaseModel):
    id: int
    itinerary_id: int
    day_label: str
    title: str
    items: list[str]
    order_index: int


class ItineraryCreate(BaseModel):
    title: str
    tag: str | None = None
    days: int | None = None
    price_text: str | None = None
    includes: list[str]
    excludes: list[str]
    published: bool = False
    order_index: int = 0
    days_list: list[ItineraryDayCreate] = []


class ItineraryUpdate(BaseModel):
    title: str | None = None
    tag: str | None = None
    days: int | None = None
    price_text: str | None = None
    includes: list[str] | None = None
    excludes: list[str] | None = None
    published: bool | None = None
    order_index: int | None = None
    days_list: list[ItineraryDayCreate] | None = None


class ItineraryFullResponse(BaseModel):
    id: int
    title: str
    tag: str | None
    days: int | None
    price_text: str | None
    includes: list[str]
    excludes: list[str]
    published: bool
    order_index: int
    days_list: list[ItineraryDayResponse]


# ============================================================
# Itinerary services (food / hotel / transfer / tickets)
# ============================================================


class ItineraryServiceCreate(BaseModel):
    title: str
    icon: str | None = None
    description: str
    image_url: str | None = None
    order_index: int = 0
    active: bool = True


class ItineraryServiceUpdate(BaseModel):
    title: str | None = None
    icon: str | None = None
    description: str | None = None
    image_url: str | None = None
    order_index: int | None = None
    active: bool | None = None


class ItineraryServiceResponse(BaseModel):
    id: int
    title: str
    icon: str | None
    description: str
    image_url: str | None
    order_index: int
    active: bool


# ============================================================
# Theme
# ============================================================


class ThemeSettingUpdate(BaseModel):
    primary_color: str | None = None
    primary_dark_color: str | None = None
    text_color: str | None = None
    text_light_color: str | None = None
    bg_color: str | None = None
    bg_alt_color: str | None = None
    border_color: str | None = None
    hero_gradient_start: str | None = None
    hero_gradient_end: str | None = None


class ThemeSettingResponse(BaseModel):
    id: int
    preset_name: str
    slug: str
    primary_color: str
    primary_dark_color: str
    text_color: str
    text_light_color: str
    bg_color: str
    bg_alt_color: str
    border_color: str
    hero_gradient_start: str
    hero_gradient_end: str
    is_active: bool


# ============================================================
# Contact messages (admin view)
# ============================================================


from datetime import date as date_type


class MessageResponse(BaseModel):
    id: int
    name: str
    email: str
    phone: str | None
    destination: str
    travel_date: date_type | str | None
    group_size: int | None
    message: str
    created_at: datetime
    read: bool
    priority: str
    ignored: bool

    model_config = {"from_attributes": True}


class MessageUpdate(BaseModel):
    read: bool | None = None
    priority: str | None = None
    ignored: bool | None = None
