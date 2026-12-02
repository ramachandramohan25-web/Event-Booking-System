
from pydantic import BaseModel, EmailStr, Field, ConfigDict


# Data required when a user registers
class UserCreate(BaseModel):

    name: str = Field(min_length=2, max_length=100)

    email: EmailStr

    password: str = Field(min_length=8, max_length=128)

# Data required when a user logs in
class UserLogin(BaseModel):

    email: EmailStr

    password: str


# Data returned after registration or login
class UserResponse(BaseModel):

    id: int

    name: str

    email: EmailStr

    role: str

    is_active: bool

    model_config = ConfigDict(from_attributes=True)
