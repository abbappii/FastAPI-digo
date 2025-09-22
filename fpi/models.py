from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Enum as SQLEnum
import enum
from fpi.database import Base
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship 


class UserType(str, enum.Enum):
    agent = "agent"
    seller = "seller"
    buyer = "buyer"

    @classmethod
    def choices(cls):
        return [(choice.name, choice.value) for choice in cls]


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=True)
    phone = Column(String, unique=True, index=True, nullable=True)
    password_hash = Column(String, nullable=True)
    user_type = Column(SQLEnum(UserType), default=UserType.seller, nullable=False)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=func.now())

    otps = relationship("Otp", back_populates="user") 
    bank_account = relationship("BankAccount", back_populates="user")

class BankAccount(Base):
    __tablename__ = "bank_accounts"

    id = Column(Integer, primary_key=True, index=True)
    bank_name = Column(String, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    account_number = Column(String, nullable=False)
    ifsc_code = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), default=func.now())

    user = relationship("User", back_populates="bank_account")



class OTP(Base):
    __tablename__ = "otps"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    otp_code = Column(String, nullable=False)
    is_used = Column(Boolean, default=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), default=func.now())
    user = relationship("User", back_populates="otps")


