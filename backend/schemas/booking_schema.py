from pydantic import BaseModel, ConfigDict
from datetime import datetime


class BookingResponse(BaseModel):
    id: int
    hold_id: int
    user_id: int
    event_id: int
    quantity: int
    idempotency_key: str
    status: str
    booked_at: datetime

    model_config = ConfigDict(from_attributes=True)