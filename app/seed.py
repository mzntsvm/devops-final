"""Создаёт администратора из ADMIN_EMAIL / ADMIN_PASSWORD (идемпотентно)."""
from sqlalchemy import select

from app.core.config import settings
from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models import User


def main() -> None:
    if not (settings.admin_email and settings.admin_password):
        print("ADMIN_EMAIL/ADMIN_PASSWORD not set, skipping seed")
        return
    with SessionLocal() as db:
        email = settings.admin_email.lower()
        if db.scalar(select(User).where(User.email == email)):
            print("Admin already exists")
            return
        db.add(User(email=email, hashed_password=hash_password(settings.admin_password), role="admin"))
        db.commit()
        print(f"Admin {email} created")


if __name__ == "__main__":
    main()
