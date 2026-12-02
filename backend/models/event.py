from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, CheckConstraint
from sqlalchemy.sql import func

from backend.database import Base


class Event(Base):

    __tablename__ = "events"

    __table_args__ = (
        CheckConstraint("capacity > 0", name="check_event_capacity"),
    )

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(150), nullable=False)

    description = Column(String(500))

    capacity = Column(Integer, nullable=False)

    created_by = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )