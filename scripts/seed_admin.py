from sqlalchemy import select

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.user import User


def main():
    db = SessionLocal()
    try:
        existing = db.scalar(select(User).where(User.email == "admin@college.edu"))
        if existing:
            print("Admin already exists")
            return
        db.add(
            User(
                email="admin@college.edu",
                hashed_password=hash_password("admin123"),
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
