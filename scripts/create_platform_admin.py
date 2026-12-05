from getpass import getpass

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.database.session import SessionLocal
from app.models.tables import PlatformAdmin
from app.core.security import hash_password


def create_first_platform_admin():

    db = SessionLocal()

    try:
        existing_admin = db.scalar(
            select(PlatformAdmin.id).limit(1)
        )

        if existing_admin is not None:
            print("A Platform Admin already exists")
            print("Bootstrap account creation is disabled.")
            return

        admin_name = input("Enter administrator name: ").strip()

        email = input("Enter administrator email: ").strip().lower()

        password = getpass("Enter administrator password: ")

        confirm_password = getpass("Confirm administrator password: ")

        if not admin_name:
            print("Administrator name cannot be empty.")
            return

        if not email or "@" not in email:
            print("Please enter a valid email address.")
            return

        if len(password) < 12:
            print("Password must contain at least 12 characters.")
            return

        if password != confirm_password:
            print("Passwords do not match.")
            return

        hashed_password = hash_password(password)

        new_admin = PlatformAdmin(
            admin_name=admin_name,
            email=email,
            password_hash=hashed_password,
            is_active=True
        )

        db.add(new_admin)

        db.commit()

        print("\nPlatform Admin created successfully")
        print(f"Administrator: {admin_name}")
        print(f"Email: {email}")

    except IntegrityError:
        db.rollback()
        print("Database constraint error. Check whether the email already exists.")

    except SQLAlchemyError as error:
        db.rollback()
        print("Database error occurred.")
        print(error)

    finally:
        db.close()


create_first_platform_admin()
