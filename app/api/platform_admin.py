from sqlalchemy.exc import SQLAlchemyError

from app.schemas.organization import (
    PendingOrganizationResponse,
    OrganizationRejectionRequest,
    OrganizationDecisionResponse,
)

from app.services.organization_approval_service import (
    get_pending_organizations,
    approve_organization,
    reject_organization,
)
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
import jwt
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.models.tables import PlatformAdmin
from app.schemas.platform_admin import (
    PlatformAdminLogin,
    PlatformAdminLoginResponse,
)
from app.core.security import (
    verify_password,
    create_access_token,
    ACCESS_TOKEN_EXPIRE_MINUTES,
)
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.schemas.platform_admin import PlatformAdminResponse
from app.core.security import decode_access_token


router = APIRouter(
    prefix="/api/platform-admin",
    tags=["Platform Admin"]
)

bearer_scheme = HTTPBearer()

def get_current_platform_admin(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db)
):
    token = credentials.credentials

    try:
        payload = decode_access_token(token)

        if payload.get("account_type") != "platform_admin":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid administrator token"
            )

        admin_id = int(payload["sub"])

    except (ValueError, KeyError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    admin = db.get(PlatformAdmin, admin_id)

    if admin is None or not admin.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Administrator account is unavailable",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return admin



@router.get(
    "/organizations/pending",
    response_model=list[PendingOrganizationResponse]
)
def list_pending_organizations(
    db: Session = Depends(get_db),
    current_admin: PlatformAdmin = Depends(
        get_current_platform_admin
    )
):
    try:
        organizations = get_pending_organizations(db)

        return [
            PendingOrganizationResponse(
                id=org.id,
                organization_name=org.organization_name,
                slug=org.slug,
                industry=org.industry,
                website=org.website,
                status=org.status,
                created_at=org.created_at
            )
            for org in organizations
        ]

    except SQLAlchemyError:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve pending organizations."
        )



@router.patch(
    "/organizations/{organization_id}/approve",
    response_model=OrganizationDecisionResponse
)
def approve_organization_endpoint(
    organization_id: int,
    db: Session = Depends(get_db),
    current_admin: PlatformAdmin = Depends(
        get_current_platform_admin
    )
):
    try:
        organization, result = approve_organization(
            organization_id,
            current_admin,
            db
        )

        if result == "not_found":
            raise HTTPException(
                status_code=404,
                detail="Organization not found."
            )

        if result == "not_pending":
            raise HTTPException(
                status_code=409,
                detail="Only pending organizations can be approved."
            )

        return OrganizationDecisionResponse(
            message="Organization approved successfully.",
            organization_id=organization.id,
            organization_name=organization.organization_name,
            status=organization.status
        )

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to approve organization."
        )



@router.patch(
    "/organizations/{organization_id}/reject",
    response_model=OrganizationDecisionResponse
)
def reject_organization_endpoint(
    organization_id: int,
    request: OrganizationRejectionRequest,
    db: Session = Depends(get_db),
    current_admin: PlatformAdmin = Depends(
        get_current_platform_admin
    )
):
    try:
        organization, result = reject_organization(
            organization_id,
            request.rejection_reason,
            db
        )

        if result == "not_found":
            raise HTTPException(
                status_code=404,
                detail="Organization not found."
            )

        if result == "not_pending":
            raise HTTPException(
                status_code=409,
                detail="Only pending organizations can be rejected."
            )

        return OrganizationDecisionResponse(
            message="Organization rejected successfully.",
            organization_id=organization.id,
            organization_name=organization.organization_name,
            status=organization.status
        )

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to reject organization."
        )



@router.get(
    "/me",
    response_model=PlatformAdminResponse
)
def get_platform_admin_profile(
    current_admin: PlatformAdmin = Depends(
        get_current_platform_admin
    )
):
    return current_admin


@router.post(
    "/login",
    response_model=PlatformAdminLoginResponse)
def platform_admin_login(
    login_data: PlatformAdminLogin,
    db: Session = Depends(get_db)):

    admin = db.scalar(
        select(PlatformAdmin).where(
            PlatformAdmin.email == login_data.email.lower().strip()
        )
    )

    if admin is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    if not admin.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This administrator account is inactive"
        )

    password_is_valid = verify_password(
        login_data.password,
        admin.password_hash
    )

    if not password_is_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    admin.last_login_at = datetime.utcnow()

    db.commit()
    db.refresh(admin)

    access_token = create_access_token(admin.id)

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        "admin": admin
    }
