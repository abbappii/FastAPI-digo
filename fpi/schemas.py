from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional

from enum import Enum

class UserType(str, Enum):
    agent = "agent"
    seller = "seller"
    buyer = "buyer"

class UserCreate(BaseModel):
    email: Optional[EmailStr]
    phone: Optional[str]
    user_type: UserType
    password: Optional[str] = Field(min_length=6)

class UserResponse(BaseModel):
    id: int
    email: Optional[EmailStr]
    phone: Optional[str]
    user_type: UserType
    is_verified: bool

    class config:
        orm_mode = True

class OTPVerify(BaseModel):
    otp: str
    phone: str


class BankAccountCreate(BaseModel):
    bank_name: str
    account_number: str
    ifsc_code: str


class BankAccountResponse(BankAccountCreate):
    id: int

    class config:
        orm_mode = True


class OtpResponse(BaseModel):
    id:int
    user_id: int
    otp_code: str
    is_used: bool
    created_at: str
    expires_at: str

    class config:
        orm_mode = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"