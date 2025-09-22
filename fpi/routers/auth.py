from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..schemas import UserCreate, UserResponse, OTPVerify, TokenResponse
from ..crud import ItemCrud
from ..utils.security import verify_password, create_access_token, has_password
from datetime import datetime, timedelta

router = APIRouter(prefix="/auth", tags=["auth"])

action = ItemCrud(Depends(get_db))


@router.post("/register", response_model=UserResponse)
def register(user: UserCreate, db: Session = Depends(get_db)):
    if not user.email and not user.phone:
        raise HTTPException(
            status_code=400, detail="Either email or phone is required!!!"
        )
    if user.email and action.get_user_by_email(user.email):
        raise HTTPException(status_code=400, detail="Email already registered")
    if user.phone and action.get_user_by_phone(user.phone):
        raise HTTPException(status_code=400, detail="Phone number already registered")

    password_hash = has_password(user.password) if user.password else None
    user = action.create_user(
        {
            "email": user.email,
            "phone": user.phone,
            "password_hash": password_hash,
            "user_type": user.user_type,
        }
    )
    return user


@router.post("/send-otp")
def send_otp(phone: str):
    user = action.get_user_by_phone(phone)
    if not user:
        raise HTTPException(status_code=400, detail="User not found")
    attempts = action.otp_attempts_count(user.id)
    if attempts >= 3:
        raise HTTPException(status_code=400, detail="Too many attempts")

    otp = action.create_otp({"user_id": user.id})
    return {"otp_code": otp.otp_code, "expires_at": otp.expires_at}


@router.post("/verify-otp")
def verify_otp(data: OTPVerify):
    user = action.get_user_by_phone(data.phone)
    if not user:
        raise HTTPException(status_code=400, detail="User not found")

    valid = action.verify_otp(user.id, data.otp_code)
    if not valid:
        raise HTTPException(status_code=400, detail="Invalid OTP")

    return {"detail": "Phone verified successfully"}


@router.post("/login", response_model=TokenResponse)
def login(email_or_phone: str, password: str):
    import re

    if re.match(r"[^@]+@[^@]+\.[^@]+", email_or_phone):
        user = action.get_user_by_email(email=email_or_phone)
    else:
        user = action.get_user_by_phone(phone=email_or_phone)

    if not user:
        raise HTTPException(status_code=400, detail="User not found")

    if not user.password_hash:
        raise HTTPException(
            status_code=400, detail="User has no password set. Please set a password"
        )

    if not verify_password(password, user.password_hash):
        raise HTTPException(status_code=400, detail="Invalid password")

    if not user.is_verified:
        raise HTTPException(status_code=403, detail="User not verified")

    token_data = {"sub": str(user.id), "user_type": user.user_type.value}
    access_token = create_access_token(token_data, expires_delta=timedelta(minutes=60))

    return {"access_token": access_token, "token_type": "bearer"}


# will continue from 7
