from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.tables import Organization, PlatformAdmin

def get_pending_organizations(db: Session):
    statement = (
        select(Organization)
        .where(Organization.status == "pending")
        .order_by(Organization.created_at.asc())
    )

    return db.scalars(statement).all()

def approve_organization(organization_id: int,admin: PlatformAdmin,db: Session):

    organization = db.scalar(
    select(Organization)
    .where(Organization.id == organization_id)
    .with_for_update()
    )
    if organization is None:
        return None, "not_found"

    if organization.status != "pending":
        return organization, "not_pending"

    organization.status = "approved"
    organization.approved_by_admin = admin.id
    organization.approved_at = datetime.now(timezone.utc)
    organization.rejection_reason = None

    db.commit()
    db.refresh(organization)

    return organization, "approved"


def reject_organization(organization_id: int,rejection_reason: str,db: Session):
    organization = db.get(Organization, organization_id)

    if organization is None:
        return None, "not_found"

    if organization.status != "pending":
        return organization, "not_pending"

    organization.status = "rejected"
    organization.rejection_reason = rejection_reason

    organization.approved_by_admin = None
    organization.approved_at = None

    db.commit()
    db.refresh(organization)

    return organization, "rejected"
