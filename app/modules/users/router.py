from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.deps import require_role
from app.modules.users import service
from app.modules.users.schemas import UserOut

# Весь модуль доступен только роли admin (RBAC)
router = APIRouter(prefix="/users", tags=["users"], dependencies=[Depends(require_role("admin"))])


@router.get("", response_model=list[UserOut])
def list_users(db: Session = Depends(get_db)):
    return service.list_users(db)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, db: Session = Depends(get_db)):
    service.delete_user(db, user_id)
