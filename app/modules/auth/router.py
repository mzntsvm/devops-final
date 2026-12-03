from fastapi import APIRouter, Depends, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.limiter import limiter
from app.deps import get_current_user
from app.models import User
from app.modules.auth import service
from app.modules.auth.schemas import RegisterRequest, TokenResponse
from app.modules.users.schemas import UserOut

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    return service.register_user(db, data.email, data.password)


@router.post("/login", response_model=TokenResponse)
@limiter.limit(settings.rate_limit_login)  # rate limiting на входе
def login(request: Request, form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    # OAuth2 Password Flow: поле username содержит email
    return TokenResponse(access_token=service.authenticate(db, form.username, form.password))


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user
