from app.core.config import settings
from app.core.security import hash_password
from app.db.enums import UserRole
from app.db.models import User
from app.db.session import SessionLocal
from app.modules.user.repository import lock_admin_management

# Import UserRole theo cấu trúc project của bạn


def seed_admin() -> None:
    if not settings.ADMIN_EMAIL or not settings.ADMIN_PASSWORD:
        raise ValueError("Admin credentials are not configured.")

    with SessionLocal() as db:
        try:
            lock_admin_management(db)

            existing_user = (
                db.query(User).filter(User.email == settings.ADMIN_EMAIL).one_or_none()
            )

            if existing_user is not None:
                if existing_user.role == UserRole.ADMIN and existing_user.is_active:
                    print("Admin already exists. Skipping.")
                    return

                raise ValueError("Email is already used by a non-active-admin account.")

            admin = User(
                email=settings.ADMIN_EMAIL,
                hashed_password=hash_password(
                    settings.ADMIN_PASSWORD.get_secret_value()
                ),
                full_name=settings.ADMIN_FULL_NAME,
                role=UserRole.ADMIN,
                is_active=True,
            )

            db.add(admin)
            db.commit()

            print("Admin created successfully.")

        except Exception:
            db.rollback()
            raise


if __name__ == "__main__":
    seed_admin()
