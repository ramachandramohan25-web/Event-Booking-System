
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.event import Event
from backend.models.user import User

from datetime import datetime, timezone
from sqlalchemy import func

from backend.models.hold import Hold
from backend.models.booking import Booking

from backend.schemas.event_schema import EventAvailabilityResponse
from backend.schemas.event_schema import (
    EventCreate,
    EventResponse
)

from backend.utils.dependencies import require_organiser


router = APIRouter(
    prefix="/events",
    tags=["Events"]
)


# =====================================
# CREATE EVENT API
# =====================================

@router.post("/", response_model=EventResponse, status_code=201)
def create_event(
    event_data: EventCreate,
    current_user: User = Depends(require_organiser),
    db: Session = Depends(get_db)
):

    # Create a new event
    new_event = Event(
        name=event_data.name,
        description=event_data.description,
        capacity=event_data.capacity,
        created_by=current_user.id
    )

    # Save event in database
    db.add(new_event)

    db.commit()

    db.refresh(new_event)

    return new_event


# =====================================
# GET ALL EVENTS API
# =====================================

@router.get("/", response_model=list[EventResponse])
def get_all_events(
    db: Session = Depends(get_db)
):

    events = db.query(Event).all()

    return events


@router.get("/mine", response_model=list[EventResponse])
def get_my_events(
    current_user: User = Depends(require_organiser),
    db: Session = Depends(get_db),
):
    return db.query(Event).filter(
        Event.created_by == current_user.id
    ).order_by(Event.created_at.desc()).all()


@router.delete("/{event_id}")
def delete_event(
    event_id: int,
    current_user: User = Depends(require_organiser),
    db: Session = Depends(get_db),
):
    # Serialize deletion with hold creation and booking confirmation.
    event = db.query(Event).filter(
        Event.id == event_id
    ).with_for_update().first()

    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")

    has_confirmed_bookings = db.query(Booking.id).filter(
        Booking.event_id == event_id,
        Booking.status == "confirmed",
    ).first() is not None

    if has_confirmed_bookings:
        raise HTTPException(
            status_code=409,
            detail="Events with confirmed bookings cannot be deleted",
        )

    current_time = datetime.now(timezone.utc)
    has_active_holds = db.query(Hold.id).filter(
        Hold.event_id == event_id,
        Hold.status == "active",
        Hold.expires_at > current_time,
    ).first() is not None

    if has_active_holds:
        raise HTTPException(
            status_code=409,
            detail="This event has an active hold. Cancel it or wait for it to expire before deleting",
        )

    # No confirmed bookings or active holds remain. Remove cancelled booking
    # history and inactive holds so their foreign keys do not block deletion.
    db.query(Booking).filter(
        Booking.event_id == event_id,
        Booking.status == "cancelled",
    ).delete(synchronize_session=False)
    db.query(Hold).filter(
        Hold.event_id == event_id
    ).delete(synchronize_session=False)

    db.delete(event)
    db.commit()

    return {"message": "Event deleted successfully", "event_id": event_id}



# =====================================
# CHECK EVENT AVAILABILITY API
# =====================================

@router.get(
    "/{event_id}/availability",
    response_model=EventAvailabilityResponse
)
def check_event_availability(
    event_id: int,
    db: Session = Depends(get_db)
):

    # Lock the event row before changing inventory
    event = db.query(Event).filter(
        Event.id == event_id
    ).with_for_update().first()

    if event is None:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    # Current UTC time
    current_time = datetime.now(timezone.utc)

    # Mark expired holds as expired
    db.query(Hold).filter(
        Hold.event_id == event_id,
        Hold.status == "active",
        Hold.expires_at <= current_time
    ).update(
        {"status": "expired"},
        synchronize_session=False
    )

    # Count active holds
    held_seats = db.query(
        func.coalesce(func.sum(Hold.quantity), 0)
    ).filter(
        Hold.event_id == event_id,
        Hold.status == "active",
        Hold.expires_at > current_time
    ).scalar()

    # Count confirmed bookings
    booked_seats = db.query(
        func.coalesce(func.sum(Booking.quantity), 0)
    ).filter(
        Booking.event_id == event_id,
        Booking.status == "confirmed"
    ).scalar()

    # Calculate available seats
    available_seats = (
        event.capacity - int(held_seats) - int(booked_seats)
    )

    result = EventAvailabilityResponse(
        event_id=event.id,
        event_name=event.name,
        capacity=event.capacity,
        held_seats=int(held_seats),
        booked_seats=int(booked_seats),
        available_seats=available_seats
    )

    db.commit()

    return result
