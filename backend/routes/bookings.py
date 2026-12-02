from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.database import get_db
from backend.models.event import Event
from backend.models.hold import Hold
from backend.models.booking import Booking
from backend.models.user import User
from backend.schemas.booking_schema import BookingResponse
from backend.utils.dependencies import get_current_user


router = APIRouter(prefix="/bookings", tags=["Bookings"])


@router.post("/confirm/{hold_id}", response_model=BookingResponse)
def confirm_booking(
    hold_id: int,
    idempotency_key: str = Header(..., alias="Idempotency-Key"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not idempotency_key.strip():
        raise HTTPException(
            status_code=400,
            detail="Idempotency-Key cannot be empty"
        )

    try:
        # Check whether this request was already processed.
        existing_booking = db.query(Booking).filter(
            Booking.user_id == current_user.id,
            Booking.idempotency_key == idempotency_key
        ).first()

        if existing_booking:
            if existing_booking.hold_id != hold_id:
                raise HTTPException(
                    status_code=409,
                    detail="This idempotency key was already used for another hold"
                )
            return existing_booking

        # Find the hold to identify its event.
        hold = db.query(Hold).filter(
            Hold.id == hold_id
        ).first()

        if hold is None:
            raise HTTPException(status_code=404, detail="Hold not found")

        # Verify ownership.
        if hold.user_id != current_user.id:
            raise HTTPException(
                status_code=403,
                detail="You cannot confirm another user's hold"
            )

        # Lock the event row before changing inventory.
        event = db.query(Event).filter(
            Event.id == hold.event_id
        ).with_for_update().first()

        if event is None:
            raise HTTPException(status_code=404, detail="Event not found")

        # Lock and refresh the hold.
        hold = db.query(Hold).filter(
            Hold.id == hold_id
        ).with_for_update().first()

        # Check idempotency again after obtaining the event lock.
        existing_booking = db.query(Booking).filter(
            Booking.user_id == current_user.id,
            Booking.idempotency_key == idempotency_key
        ).first()

        if existing_booking:
            if existing_booking.hold_id != hold_id:
                raise HTTPException(
                    status_code=409,
                    detail="This idempotency key was already used for another hold"
                )
            return existing_booking

        current_time = datetime.now(timezone.utc)

        if hold.status != "active":
            raise HTTPException(
                status_code=400,
                detail="This hold is not active"
            )

        if hold.expires_at <= current_time:
            hold.status = "expired"
            db.commit()
            raise HTTPException(
                status_code=400,
                detail="This hold has expired"
            )

        new_booking = Booking(
            hold_id=hold.id,
            user_id=current_user.id,
            event_id=event.id,
            quantity=hold.quantity,
            idempotency_key=idempotency_key,
            status="confirmed"
        )

        hold.status = "confirmed"

        db.add(new_booking)
        db.commit()
        db.refresh(new_booking)

        return new_booking

    except IntegrityError:
        db.rollback()

        existing_booking = db.query(Booking).filter(
            Booking.user_id == current_user.id,
            Booking.idempotency_key == idempotency_key
        ).first()

        if existing_booking and existing_booking.hold_id == hold_id:
            return existing_booking

        raise HTTPException(
            status_code=409,
            detail="Booking already exists or idempotency key conflict"
        )

    except Exception:
        db.rollback()
        raise

@router.get("/my", response_model=list[BookingResponse])
def get_my_bookings(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    bookings = db.query(Booking).filter(
        Booking.user_id == current_user.id
    ).order_by(
        Booking.booked_at.desc()
    ).all()

    return bookings

@router.delete("/{booking_id}")
def cancel_booking(
    booking_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Find booking
    booking = db.query(Booking).filter(
        Booking.id == booking_id
    ).first()

    if booking is None:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    # Check ownership
    if booking.user_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You cannot cancel another user's booking"
        )

    # Lock event before changing inventory
    event = db.query(Event).filter(
        Event.id == booking.event_id
    ).with_for_update().first()

    if event is None:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    # Lock booking
    booking = db.query(Booking).filter(
        Booking.id == booking_id
    ).with_for_update().first()

    if booking.status != "confirmed":
        raise HTTPException(
            status_code=400,
            detail="Only confirmed bookings can be cancelled"
        )

    booking.status = "cancelled"
    booking.cancelled_at = datetime.now(timezone.utc)

    db.commit()

    return {
        "message": "Booking cancelled successfully",
        "booking_id": booking.id,
        "status": booking.status
    }