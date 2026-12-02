from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
    CheckConstraint,
    UniqueConstraint
)
from sqlalchemy.sql import func

from backend.database import Base


class Booking(Base):

    __tablename__ = "bookings"

    __table_args__ = (
        CheckConstraint(
            "quantity > 0",
            name="check_booking_quantity"
        ),
        CheckConstraint(
            "status IN ('confirmed', 'cancelled')",
            name="check_booking_status"
        ),
        UniqueConstraint(
            "hold_id",
            name="unique_booking_hold"
        ),
        UniqueConstraint(
            "user_id",
            "idempotency_key",
            name="unique_user_idempotency_key"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    hold_id = Column(
        Integer,
        ForeignKey("holds.id"),
        nullable=False
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    event_id = Column(
        Integer,
        ForeignKey("events.id"),
        nullable=False
    )

    quantity = Column(Integer, nullable=False)

    idempotency_key = Column(
        String(100),
        nullable=False
    )

    status = Column(
        String(20),
        default="confirmed",
        nullable=False
    )

    booked_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    cancelled_at = Column(
        DateTime(timezone=True),
        nullable=True
    )