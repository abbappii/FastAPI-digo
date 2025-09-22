from sqlalchemy.orm import Session
from fpi.models import User, UserType, BankAccount, OTP
from datetime import datetime, timedelta
import random

OTP_EXPIRE_MINUTES = 2


class ItemCrud:
    def __init__(self, db: Session):
        self.db = db

    def create_user(self, data: dict):
        user = User(**data)
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def get_user_by_email(self, email: str):
        user = self.db.query(User).filter(User.email == email).first()
        return user

    def get_user_by_phone(self, phone: str):
        user = self.db.query(User).filter(User.phone == phone).first()
        return user

    def get_user_by_id(self, user_id):
        try:
            user = self.db.query(User).filter(User.id == user_id).first()
            return user
        except Exception as e:
            return None

    def create_otp(self, data: dict):
        otp_code = f"{random.randint(10000, 99999)}"
        expires_at = datetime.utcnow() + timedelta(minutes=OTP_EXPIRE_MINUTES)
        otp = OTP(
            user_id=data["user_id"],
            otp_code=otp_code,
            expires_at=expires_at,
        )
        self.db.add(otp)
        self.db.commit()
        self.db.refresh(otp)
        return otp

    def verify_otp(self, data: dict):
        otp = (
            self.db.query(OTP)
            .filter(
                OTP.user_id == data["user_id"],
                OTP.otp_code == data["otp_code"],
                OTP.is_used == False,
                OTP.expires_at > datetime.utcnow(),
            )
            .first()
        )
        if otp:
            otp.is_used = True
            user = self.db.query(User).filter(User.id == data["user_id"]).first()
            user.is_verified = True
            self.db.commit()
            return True
        return False

    def otp_attempts_count(self, user_id: int):
        since = datetime.utcnow() - timedelta(hours=24)
        return (
            self.db.query(OTP)
            .filter(OTP.user_id == user_id, OTP.created_at >= since)
            .count()
        )

    def create_bank_account(self, data: dict):
        bank = BankAccount(**data)
        self.db.add(bank)
        self.db.commit()
        self.db.refresh(bank)
        return bank

    def update_bank_account(self, bank_id: int, data: dict):
        bank = self.db.query(BankAccount).filter(BankAccount.id == bank_id).first()
        if bank:
            for key, value in data.items():
                setattr(bank, key, value)
            self.db.commit()
            self.db.refresh(bank)
        return bank

    def get_bank_account_by_id(self, bank_id: int):
        try:
            bank = self.db.query(BankAccount).filter(BankAccount.id == bank_id).first()
            return bank
        except Exception as e:
            return None

    def get_my_bank_account(self, user_id: int):
        try:
            bank = self.db.query(BankAccount).filter(BankAccount.user_id == user_id).all()
            return bank
        except Exception as e:
            return None

    def get_all_bank_account(self):
        try:
            bank = self.db.query(BankAccount).all()
            return bank
        except Exception as e:
            return None