"""Content management API — public GET + auth-protected CRUD."""

from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy.orm import joinedload

from ..models import (
    Destination,
    Feature,
    Itinerary,
    ItineraryDay,
    ItineraryService,
    Review,
    SiteSettings,
    Tour,
    TourHighlight,
    get_session,
)
from ..schemas import (
    DestinationCreate,
    DestinationResponse,
    DestinationUpdate,
    FeatureCreate,
    FeatureResponse,
    FeatureUpdate,
    ItineraryCreate,
    ItineraryDayCreate,
    ItineraryDayResponse,
    ItineraryFullResponse,
    ItineraryServiceCreate,
    ItineraryServiceResponse,
    ItineraryServiceUpdate,
    ItineraryUpdate,
    ReviewCreate,
    ReviewResponse,
    ReviewUpdate,
    SiteSettingsResponse,
    SiteSettingsUpdate,
    TourCreate,
    TourHighlightCreate,
    TourHighlightResponse,
    TourUpdate,
    TourWithHighlightsResponse,
)
from .admin_auth import _now_utc  # noqa: F401 — needed for type annotations above

router = APIRouter(prefix="/api/content", tags=["content"])


# --- Helpers ---

def _ensure_single_row(session):
    """Ensure site_settings has a row with id=1."""
    row = session.query(SiteSettings).filter_by(id=1).first()
    if not row:
        row = SiteSettings(id=1)
        session.add(row)
        session.commit()
    return row


def _tour_with_highlights_dict(tour_obj):
    """Serialize Tour ORM object + its highlights to dict for response."""
    from ..schemas import TourHighlightResponse, TourWithHighlightsResponse

    highlights = [
        TourHighlightResponse(
            id=h.id,
            tour_id=h.tour_id,
            title=h.title,
            description=h.description,
            image_url=h.image_url,
            order_index=h.order_index,
        )
        for h in (tour_obj.highlights or [])
    ]
    return TourWithHighlightsResponse(
        id=tour_obj.id,
        slug=tour_obj.slug,
        label=tour_obj.label,
        tagline=tour_obj.tagline,
        description=tour_obj.description,
        image_url=tour_obj.image_url,
        order_index=tour_obj.order_index,
        active=tour_obj.active,
        highlights=highlights,
    ).model_dump()


def _itinerary_with_days_dict(itin_obj):
    """Serialize Itinerary ORM object + its days_list to dict for response."""
    from ..schemas import ItineraryDayResponse, ItineraryFullResponse

    days = [
        ItineraryDayResponse(
            id=d.id,
            itinerary_id=d.itinerary_id,
            day_label=d.day_label,
            title=d.title,
            items=d.items if isinstance(d.items, list) else [],
            order_index=d.order_index,
        )
        for d in (itin_obj.days_list or [])
    ]
    return ItineraryFullResponse(
        id=itin_obj.id,
        title=itin_obj.title,
        tag=itin_obj.tag,
        days=itin_obj.days,
        price_text=itin_obj.price_text,
        includes=itin_obj.includes if isinstance(itin_obj.includes, list) else [],
        excludes=itin_obj.excludes if isinstance(itin_obj.excludes, list) else [],
        published=itin_obj.published,
        order_index=itin_obj.order_index,
        days_list=days,
    ).model_dump()


# ============================================================
# Public endpoints — no auth required
# ============================================================


@router.get("/site-settings", response_model=SiteSettingsResponse)
def get_site_settings():
    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        return _ensure_single_row(session)
    finally:
        session.close()


@router.get("/destinations", response_model=list[DestinationResponse])
def list_destinations(include_inactive: bool = False):
    """Public destination list. Only active destinations shown by default."""
    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        q = session.query(Destination)
        if not include_inactive:
            q = q.filter_by(active=True)
        return q.order_by(Destination.order_index).all()
    finally:
        session.close()


@router.get("/features", response_model=list[FeatureResponse])
def list_features(include_inactive: bool = False):
    """Public feature list. Only active features shown by default."""
    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        q = session.query(Feature)
        if not include_inactive:
            q = q.filter_by(active=True)
        return q.order_by(Feature.order_index).all()
    finally:
        session.close()


@router.get("/reviews", response_model=list[ReviewResponse])
def list_reviews(all_items: bool = False):
    """Public: active only. With all_items=true (admin): include inactive."""
    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        q = session.query(Review)
        if not all_items:
            q = q.filter_by(active=True)
        return q.order_by(Review.order_index).all()
    finally:
        session.close()


@router.get("/tours", response_model=list[TourWithHighlightsResponse])
def list_tours(all_items: bool = False):
    """Public: active only. With all_items=true (admin): include inactive."""
    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        q = session.query(Tour).options(joinedload(Tour.highlights))
        if not all_items:
            q = q.filter_by(active=True)
        rows = q.order_by(Tour.order_index).all()
        return rows
    finally:
        session.close()


@router.get("/itineraries", response_model=list[ItineraryFullResponse])
def list_itineraries(all_items: bool = False):
    """Public: published only. With all_items=true (admin): include unpublished."""
    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        q = session.query(Itinerary).options(joinedload(Itinerary.days_list))
        if not all_items:
            q = q.filter_by(published=True)
        rows = q.order_by(Itinerary.order_index).all()
        return rows
    finally:
        session.close()


@router.get("/itinerary-services", response_model=list[ItineraryServiceResponse])
def list_itinerary_services(include_inactive: bool = False):
    """Public list of travel services. Only active services shown by default."""
    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        q = session.query(ItineraryService)
        if not include_inactive:
            q = q.filter_by(active=True)
        return q.order_by(ItineraryService.order_index).all()
    finally:
        session.close()


# ============================================================
# Authenticated endpoints — PUT/POST/DELETE require admin
# ============================================================

_admin_depends = None  # placeholder; actual guard added in main.py


def _require_admin():
    """Dependency that checks session cookie. Used via FastAPI dependency injection."""
    raise NotImplementedError("This should be injected as a dependency in main.py")


@router.put("/site-settings")
def update_site_settings(data: SiteSettingsUpdate):
    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        row = _ensure_single_row(session)
        for key, value in data.model_dump().items():
            if value is not None:
                setattr(row, key, value)
        session.commit()
        return {"ok": True}
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        session.close()


# Destinations CRUD

@router.post("/destinations", response_model=DestinationResponse)
def create_destination(data: DestinationCreate):
    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        obj = Destination(**data.model_dump())
        session.add(obj)
        session.commit()
        session.refresh(obj)
        return obj
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        session.close()


@router.put("/destinations/{item_id}")
def update_destination(item_id: int, data: DestinationUpdate):
    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        obj = session.query(Destination).get(item_id)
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


@router.delete("/destinations/{item_id}")
def delete_destination(item_id: int):
    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        obj = session.query(Destination).get(item_id)
        if not obj:
            raise HTTPException(status_code=404, detail="Not found")
        session.delete(obj)
        session.commit()
        return {"ok": True}
    except HTTPException:
        raise
    finally:
        session.close()


# Features CRUD (same pattern)

@router.post("/features", response_model=FeatureResponse)
def create_feature(data: FeatureCreate):
    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        obj = Feature(**data.model_dump())
        session.add(obj)
        session.commit()
        session.refresh(obj)
        return obj
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        session.close()


@router.put("/features/{item_id}")
def update_feature(item_id: int, data: FeatureUpdate):
    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        obj = session.query(Feature).get(item_id)
        if not obj:
            raise HTTPException(status_code=404, detail="Not found")
        for key, value in data.model_dump().items():
            if value is not None:
                setattr(obj, key, value)
        session.commit()
        return {"ok": True}
    except HTTPException:
        raise
    finally:
        session.close()


@router.delete("/features/{item_id}")
def delete_feature(item_id: int):
    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        obj = session.query(Feature).get(item_id)
        if not obj:
            raise HTTPException(status_code=404, detail="Not found")
        session.delete(obj)
        session.commit()
        return {"ok": True}
    except HTTPException:
        raise
    finally:
        session.close()


# Reviews CRUD

@router.post("/reviews", response_model=ReviewResponse)
def create_review(data: ReviewCreate):
    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        obj = Review(**data.model_dump())
        session.add(obj)
        session.commit()
        session.refresh(obj)
        return obj
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        session.close()


@router.put("/reviews/{item_id}")
def update_review(item_id: int, data: ReviewUpdate):
    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        obj = session.query(Review).get(item_id)
        if not obj:
            raise HTTPException(status_code=404, detail="Not found")
        for key, value in data.model_dump().items():
            if value is not None:
                setattr(obj, key, value)
        session.commit()
        return {"ok": True}
    except HTTPException:
        raise
    finally:
        session.close()


@router.delete("/reviews/{item_id}")
def delete_review(item_id: int):
    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        obj = session.query(Review).get(item_id)
        if not obj:
            raise HTTPException(status_code=404, detail="Not found")
        session.delete(obj)
        session.commit()
        return {"ok": True}
    except HTTPException:
        raise
    finally:
        session.close()


# Tours CRUD

@router.post("/tours", response_model=TourWithHighlightsResponse)
def create_tour(data: TourCreate):
    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        tour = Tour(**{k: v for k, v in data.model_dump().items() if k != "highlights"})
        session.add(tour)
        session.flush()

        for h_data in data.highlights:
            hl = TourHighlight(tour_id=tour.id, **h_data.model_dump())
            session.add(hl)

        session.commit()
        session.refresh(tour, ["highlights"])
        return _tour_with_highlights_dict(tour)
    except Exception as e:
        session.rollback()
        err_msg = str(e)
        # Handle duplicate slug — catches both SQLAlchemy and pymysql IntegrityError
        if "Duplicate" in err_msg or "duplicate" in err_msg or "UNIQUE constraint" in err_msg:
            raise HTTPException(status_code=409, detail="This slug already exists. Please choose another.")
        raise HTTPException(status_code=500, detail=err_msg)
    finally:
        session.close()


@router.put("/tours/{tour_id}")
def update_tour(tour_id: int, data: TourUpdate):
    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        tour = session.query(Tour).get(tour_id)
        if not tour:
            raise HTTPException(status_code=404, detail="Not found")

        for key, value in data.model_dump().items():
            if key == "highlights":
                continue
            if value is not None:
                setattr(tour, key, value)

        # Update highlights
        if data.highlights is not None:
            session.query(TourHighlight).filter_by(tour_id=tour_id).delete()
            for h_data in data.highlights:
                hl = TourHighlight(tour_id=tour.id, **h_data.model_dump())
                session.add(hl)

        session.commit()

        # Explicitly load highlights for response serialization
        tour.highlights = (
            session.query(TourHighlight)
            .filter_by(tour_id=tour_id)
            .order_by(TourHighlight.order_index)
            .all()
        )
        return _tour_with_highlights_dict(tour)
    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        session.close()


@router.delete("/tours/{tour_id}")
def delete_tour(tour_id: int):
    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        tour = session.query(Tour).get(tour_id)
        if not tour:
            raise HTTPException(status_code=404, detail="Not found")
        session.delete(tour)
        session.commit()
        return {"ok": True}
    except HTTPException:
        raise
    finally:
        session.close()


# Itineraries CRUD

@router.post("/itineraries", response_model=ItineraryFullResponse)
def create_itinerary(data: ItineraryCreate):
    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        itin = Itinerary(**{k: v for k, v in data.model_dump().items() if k != "days_list"})
        session.add(itin)
        session.flush()

        for d_data in data.days_list:
            day = ItineraryDay(itinerary_id=itin.id, **d_data.model_dump())
            session.add(day)

        session.commit()
        session.refresh(itin)
        return _itinerary_with_days_dict(itin)
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        session.close()


@router.put("/itineraries/{itin_id}")
def update_itinerary(itin_id: int, data: ItineraryUpdate):
    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        itin = session.query(Itinerary).get(itin_id)
        if not itin:
            raise HTTPException(status_code=404, detail="Not found")

        for key, value in data.model_dump().items():
            if key == "days_list":
                continue
            if value is not None:
                setattr(itin, key, value)

        if data.days_list is not None:
            session.query(ItineraryDay).filter_by(itinerary_id=itin_id).delete()
            for d_data in data.days_list:
                day = ItineraryDay(itinerary_id=itin.id, **d_data.model_dump())
                session.add(day)

        session.commit()
        session.refresh(itin)
        return _itinerary_with_days_dict(itin)
    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        session.close()


@router.delete("/itineraries/{itin_id}")
def delete_itinerary(itin_id: int):
    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        itin = session.query(Itinerary).get(itin_id)
        if not itin:
            raise HTTPException(status_code=404, detail="Not found")
        session.delete(itin)
        session.commit()
        return {"ok": True}
    except HTTPException:
        raise
    finally:
        session.close()


# Itinerary services CRUD

@router.post("/itinerary-services", response_model=ItineraryServiceResponse)
def create_itinerary_service(data: ItineraryServiceCreate):
    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        obj = ItineraryService(**data.model_dump())
        session.add(obj)
        session.commit()
        session.refresh(obj)
        return obj
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        session.close()


@router.put("/itinerary-services/{item_id}")
def update_itinerary_service(item_id: int, data: ItineraryServiceUpdate):
    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        obj = session.query(ItineraryService).get(item_id)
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


@router.delete("/itinerary-services/{item_id}")
def delete_itinerary_service(item_id: int):
    from sqlalchemy.orm import Session

    session: Session = get_session()
    try:
        obj = session.query(ItineraryService).get(item_id)
        if not obj:
            raise HTTPException(status_code=404, detail="Not found")
        session.delete(obj)
        session.commit()
        return {"ok": True}
    except HTTPException:
        raise
    finally:
        session.close()
