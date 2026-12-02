
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime


# Data required to hold seats
class HoldCreate(BaseModel):

    event_id: int = Field(gt=0)

    quantity: int = Field(gt=0)


# Data returned after creating a hold
class HoldResponse(BaseModel):

    id: int

    user_id: int

    event_id: int

    quantity: int

    status: str

    expires_at: datetime

    model_config = ConfigDict(from_attributes=True)
