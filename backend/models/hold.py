from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
    CheckConstraint
)
from sqlalchemy.sql import func

from backend.database import Base


class Hold(Base):

    __tablename__ = "holds"

    __table_args__ = (
        CheckConstraint("quantity > 0", name="check_hold_quantity"),
        CheckConstraint(
            "status IN ('active', 'confirmed', 'cancelled', 'expired')",
            name="check_hold_status"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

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

    status = Column(
        String(20),
        default="active",
        nullable=False
    )

    expires_at = Column(
        DateTime(timezone=True),
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )