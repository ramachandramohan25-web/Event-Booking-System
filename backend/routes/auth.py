
from secrets import compare_digest

from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.utils.dependencies import get_current_user
from backend.database import get_db
from backend.config import settings
from backend.models.user import User

from backend.schemas.user_schema import (
    UserCreate,
    UserLogin,
    UserResponse
)

from backend.utils.security import (
    hash_password,
    verify_password,
    create_access_token
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


def create_user_account(user_data: UserCreate, role: str, db: Session):
    existing_user = db.query(User).filter(
        User.email == user_data.email
    ).first()

    if existing_user:
        raise HTTPException(status_code=409, detail="Email already registered")

    new_user = User(
        name=user_data.name,
        email=user_data.email,
        password_hash=hash_password(user_data.password),
        role=role,
    )
    db.add(new_user)

    try:
        db.commit()
        db.refresh(new_user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Email already registered")

    return new_user


# =====================================
# USER REGISTRATION API
# =====================================

@router.post("/register", response_model=UserResponse, status_code=201)
def register_user(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    # Public sign-up always creates a customer, regardless of extra fields.
    return create_user_account(user_data, "customer", db)


@router.post(
    "/register-organiser",
    response_model=UserResponse,
    status_code=201,
)
def register_organiser(
    user_data: UserCreate,
    setup_token: str | None = Header(
        default=None,
        alias="X-Organiser-Setup-Token",
    ),
    db: Session = Depends(get_db),
):
    configured_token = settings.ORGANISER_SETUP_TOKEN
    if (
        not configured_token
        or not setup_token
        or not compare_digest(setup_token, configured_token)
    ):
        raise HTTPException(
            status_code=403,
            detail="Organiser setup is disabled or the setup token is invalid",
        )

    return create_user_account(user_data, "organiser", db)


# =====================================
# USER LOGIN API
# =====================================

@router.post("/login")
def login_user(
    user_data: UserLogin,
    db: Session = Depends(get_db)
):

    # Find user by email
    user = db.query(User).filter(
        User.email == user_data.email
    ).first()

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    # Verify password
    if not verify_password(
        user_data.password,
        user.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    # Check account status
    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Account is inactive"
        )

    # Generate JWT access token
    access_token = create_access_token(
        data={"sub": str(user.id)}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role
        }
    }


# =====================================
# GET CURRENT LOGGED-IN USER
# =====================================

@router.get("/me", response_model=UserResponse)
def get_my_profile(
    current_user: User = Depends(get_current_user)
):

    return current_user
