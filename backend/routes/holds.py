
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from backend.database import get_db
from backend.models.event import Event
from backend.models.hold import Hold
from backend.models.booking import Booking
from backend.models.user import User

from backend.schemas.hold_schema import (
    HoldCreate,
    HoldResponse
)

from backend.utils.dependencies import get_current_user


router = APIRouter(
    prefix="/holds",
    tags=["Seat Holds"]
)


# =====================================
# CREATE SEAT HOLD API
# =====================================

@router.post("/", response_model=HoldResponse, status_code=201)
def create_hold(
    hold_data: HoldCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    try:
        # Lock the event row.
        # Other hold requests for this event must wait
        # until this transaction finishes.
        event = db.query(Event).filter(
            Event.id == hold_data.event_id
        ).with_for_update().first()

        if event is None:
            raise HTTPException(
                status_code=404,
                detail="Event not found"
            )

        current_time = datetime.now(timezone.utc)

        # Mark expired holds before calculating availability
        db.query(Hold).filter(
            Hold.event_id == event.id,
            Hold.status == "active",
            Hold.expires_at <= current_time
        ).update(
            {"status": "expired"},
            synchronize_session=False
        )

        # Count currently active held seats
        held_seats = db.query(
            func.coalesce(func.sum(Hold.quantity), 0)
        ).filter(
            Hold.event_id == event.id,
            Hold.status == "active",
            Hold.expires_at > current_time
        ).scalar()

        # Count confirmed booking seats
        booked_seats = db.query(
            func.coalesce(func.sum(Booking.quantity), 0)
        ).filter(
            Booking.event_id == event.id,
            Booking.status == "confirmed"
        ).scalar()

        # Calculate available seats
        available_seats = (
            event.capacity
            - int(held_seats)
            - int(booked_seats)
        )

        # Check requested quantity
        if hold_data.quantity > available_seats:
            raise HTTPException(
                status_code=409,
                detail=f"Only {available_seats} seats available"
            )

        # Create temporary hold for 2 minutes
        new_hold = Hold(
            user_id=current_user.id,
            event_id=event.id,
            quantity=hold_data.quantity,
            status="active",
            expires_at=current_time + timedelta(minutes=2)
        )

        db.add(new_hold)

        db.commit()
        db.refresh(new_hold)

        return new_hold

    except Exception:
        db.rollback()
        raise

@router.delete("/{hold_id}")
def cancel_hold(
    hold_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Find the hold
    hold = db.query(Hold).filter(
        Hold.id == hold_id
    ).first()

    if hold is None:
        raise HTTPException(status_code=404, detail="Hold not found")

    # Check ownership
    if hold.user_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You cannot cancel another user's hold"
        )

    # Lock the event before changing inventory
    event = db.query(Event).filter(
        Event.id == hold.event_id
    ).with_for_update().first()

    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")

    # Lock the hold
    hold = db.query(Hold).filter(
        Hold.id == hold_id
    ).with_for_update().first()

    if hold.status != "active":
        raise HTTPException(
            status_code=400,
            detail="Only active holds can be cancelled"
        )

    hold.status = "cancelled"

    db.commit()

    return {
        "message": "Hold cancelled successfully",
        "hold_id": hold.id,
        "status": hold.status
    }


# =====================================
# GET MY ACTIVE HOLDS API
# =====================================

@router.get("/my", response_model=list[HoldResponse])
def get_my_holds(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    current_time = datetime.now(timezone.utc)

    # Mark this user's expired holds as expired
    db.query(Hold).filter(
        Hold.user_id == current_user.id,
        Hold.status == "active",
        Hold.expires_at <= current_time
    ).update(
        {"status": "expired"},
        synchronize_session=False
    )

    db.commit()

    # Return only this user's active holds
    holds = db.query(Hold).filter(
        Hold.user_id == current_user.id,
        Hold.status == "active",
        Hold.expires_at > current_time
    ).order_by(
        Hold.expires_at.asc()
    ).all()

    return holds
