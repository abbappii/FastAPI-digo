from fastapi import Depends, HTTPException, status, APIRouter
from sqlalchemy.orm import Session
from ..schemas import BankAccountCreate, BankAccountResponse
from ..database import get_db
from ..deps import get_current_user
from ..crud import ItemCrud

action = ItemCrud(Depends(get_db))
router = APIRouter(prefix="/bank", tags=["bank"])


@router.post(
    "/add", response_model=BankAccountResponse, status_code=status.HTTP_201_CREATED
)
def bank_account(payload: BankAccountCreate, current_user=Depends(get_current_user)):
    bank = action.create_bank_account(
        user_id=current_user.id,
        account_number=payload.account_number,
        bank_name=payload.bank_name,
        ific_code=payload.ifsc_code,
    )
    return bank


@router.put("/{bank_id}", response_model=BankAccountResponse)
def update_bank_account(
    bank_id: int, payload=BankAccountCreate, current_user=Depends(get_current_user)
):
    bank_acc = action.get_bank_account_by_id(bank_id)

    if not bank_acc:
        raise HTTPException(status_code=404, detail="Bank account not found")

    if bank_acc.user_id != current_user.id:
        raise HTTPException(
            status_code=403, detail="You are not authorized to update this bank account"
        )

    bank = action.update_bank_account(bank_id, payload)
    return bank


@router.get("/me", response_model=BankAccountResponse)
def get_my_bank_account(current_user=Depends(get_current_user)):
    bank = action.get_my_bank_account(current_user.id)
    return bank
