import re
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.models.tables import Organization, User
from app.core.security import hash_password


def generate_unique_slug(organization_name: str,db: Session) -> str:

    slug = organization_name.lower()
    slug = re.sub(r"[^a-z0-9]+", "-", slug)
    slug = slug.strip("-")
    slug = slug[:150].strip("-")
    if not slug:
        slug = "organization"
    base_slug = slug
    counter = 1

    while db.scalar(
        select(Organization.id).where(
            Organization.slug == slug
        )
    ) is not None:

        suffix = f"-{counter}"
        slug = base_slug[:150 - len(suffix)] + suffix
        counter += 1

    return slug


def register_organization(registration_data,db: Session):

    try:
        organization_name = registration_data.organization_name
        industry = registration_data.industry
        website = registration_data.website
        full_name = registration_data.full_name
        email = str(registration_data.email).lower()
        password = registration_data.password

        organization_slug = generate_unique_slug(organization_name,db)
        hashed_password = hash_password(password)
        new_organization = Organization(
            organization_name=organization_name,
            slug=organization_slug,
            industry=industry,
            website=website,
            status="pending"
        )

        db.add(new_organization)
        db.flush()

        new_user = User(
            organization_id=new_organization.id,
            full_name=full_name,
            email=email,
            password_hash=hashed_password,
            is_active=True
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_organization)
        db.refresh(new_user)

        return new_organization, new_user

    except IntegrityError:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise
