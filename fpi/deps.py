from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from fpi.utils import security
from .database import get_db
from sqlalchemy.orm import Session
from .crud import ItemCrud

oauth2_schema = OAuth2PasswordBearer(tokenUrl="/auth/login")
action = ItemCrud(Depends(get_db))


def get_current_user(
    token: str = Depends(oauth2_schema), db: Session = Depends(get_db)
):
    payload = security.decode_access_token(token)

    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid auth credentials"
        )

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid auth token"
        )

    user = action.get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found"
        )
    return user
