import os

from sqlalchemy import select

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.user import User


def main():
    email = os.environ.get("ADMIN_EMAIL", "admin@college.edu")
    password = os.environ.get("ADMIN_PASSWORD", "")
    if len(password) < 12:
        raise SystemExit("Set ADMIN_PASSWORD (at least 12 characters) first")
    db = SessionLocal()
    try:
        if db.scalar(select(User).where(User.email == email)):
            print("Admin already exists")
            return
        db.add(
            User(
                email=email,
                hashed_password=hash_password(password),
                role="admin",
                is_active=True,
            )
        )
        db.commit()
        print("Admin created")
    finally:
        db.close()


if __name__ == "__main__":
    main()
