
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional


# Data required to create an event
class EventCreate(BaseModel):

    name: str = Field(min_length=3, max_length=150)

    description: Optional[str] = Field(
        default=None,
        max_length=500
    )

    capacity: int = Field(gt=0)


# Data returned when an event is viewed
class EventResponse(BaseModel):

    id: int

    name: str

    description: Optional[str]

    capacity: int

    created_by: int

    model_config = ConfigDict(from_attributes=True)


# Event availability response
class EventAvailabilityResponse(BaseModel):

    event_id: int

    event_name: str

    capacity: int

    held_seats: int

    booked_seats: int

    available_seats: int
