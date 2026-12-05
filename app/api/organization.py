from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from app.database.dependencies import get_db
from app.services.organization_service import register_organization
from app.models.tables import User, Organization
from app.core.dependencies import get_current_organization_admin

from app.schemas.organization import (
    OrganizationRegistrationRequest,
    OrganizationRegistrationResponse,
    OrganizationAdminLoginRequest,
    OrganizationAdminLoginResponse,
    CustomFieldCreateRequest,
    CustomFieldUpdateRequest,
    CustomFieldResponse,
    )

from app.services.organization_custom_field_service import (
    create_custom_field,
    get_organization_custom_fields,
    update_custom_field,
    delete_custom_field,
)

from app.core.security import (
    verify_password,
    create_access_token,
    ACCESS_TOKEN_EXPIRE_MINUTES
    )


router = APIRouter(
    prefix="/api/organizations",
    tags=["Organizations"]
    )


def custom_field_to_response(custom_field):
    return CustomFieldResponse(
        id=custom_field.id,
        field_key=custom_field.field_key,
        field_label=custom_field.field_label,
        field_type=custom_field.field_type,
        is_required=custom_field.is_required,
        field_options=custom_field.field_options,
        sort_order=custom_field.sort_order,
        created_at=custom_field.created_at,
    )
@router.post("/register",response_model=OrganizationRegistrationResponse,status_code=status.HTTP_201_CREATED)
def organization_registration(registration_data: OrganizationRegistrationRequest,db: Session = Depends(get_db)):

    try:
        organization, user = register_organization(
            registration_data,
            db
        )

        return OrganizationRegistrationResponse(
            message="Organization registered successfully. Awaiting Platform Admin approval.",
            organization_id=organization.id,
            organization_name=organization.organization_name,
            status=organization.status,
            admin_email=user.email
        )

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Please check the organization details and try again."
        )

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="A database error happened during registration."
        )


@router.post(
    "/login",
    response_model=OrganizationAdminLoginResponse
)
def organization_admin_login(
    login_data: OrganizationAdminLoginRequest,
    db: Session = Depends(get_db)
):

    try:
        organization = db.scalar(
            select(Organization).where(
                Organization.slug == login_data.organization_slug
            )
        )

        if organization is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid organization slug, email or password"
            )

        user = db.scalar(
            select(User).where(
                User.organization_id == organization.id,
                User.email == str(login_data.email).lower().strip()
            )
        )

        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid organization slug, email or password"
            )

        password_is_valid = verify_password(
            login_data.password,
            user.password_hash
        )

        if not password_is_valid:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid organization slug, email or password"
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Your user account is inactive"
            )

        if organization.status != "approved":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Your organization is not approved for workspace access"
            )

        user.last_login_at = datetime.now(timezone.utc)

        db.commit()
        db.refresh(user)

        access_token = create_access_token(
            user_id=user.id,
            account_type="organization_admin",
            organization_id=organization.id
        )

        return OrganizationAdminLoginResponse(
            access_token=access_token,
            token_type="bearer",
            expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user_id=user.id,
            full_name=user.full_name,
            email=user.email,
            organization_id=organization.id,
            organization_name=organization.organization_name,
            organization_slug=organization.slug
        )

    except HTTPException:
        raise

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="A database error occurred during login"
        )

@router.get("/me")
def get_organization_admin_profile(
    current_user: User = Depends(
        get_current_organization_admin
    ),
    db: Session = Depends(get_db)
):

    organization = db.get(
        Organization,
        current_user.organization_id
    )

    return {
        "user_id": current_user.id,
        "full_name": current_user.full_name,
        "email": current_user.email,
        "organization_id": organization.id,
        "organization_name": organization.organization_name,
        "organization_slug": organization.slug,
        "organization_status": organization.status
    }

@router.post(
    "/custom-fields",
    response_model=CustomFieldResponse,
    status_code=status.HTTP_201_CREATED
)
def create_organization_custom_field(
    field_data: CustomFieldCreateRequest,
    current_user: User = Depends(get_current_organization_admin),
    db: Session = Depends(get_db)
):
    try:
        custom_field = create_custom_field(
            organization_id=current_user.organization_id,
            field_data=field_data,
            db=db
        )

        return custom_field_to_response(custom_field)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A custom field with this key already exists."
        )

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to create custom field."
        )


@router.get(
    "/custom-fields",
    response_model=list[CustomFieldResponse]
)
def list_organization_custom_fields(
    current_user: User = Depends(get_current_organization_admin),
    db: Session = Depends(get_db)
):
    try:
        custom_fields = get_organization_custom_fields(
            organization_id=current_user.organization_id,
            db=db
        )

        return [
            custom_field_to_response(field)
            for field in custom_fields
        ]

    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to retrieve custom fields."
        )


@router.patch(
    "/custom-fields/{field_id}",
    response_model=CustomFieldResponse
)
def update_organization_custom_field(
    field_id: int,
    field_data: CustomFieldUpdateRequest,
    current_user: User = Depends(get_current_organization_admin),
    db: Session = Depends(get_db)
):
    try:
        custom_field = update_custom_field(
            field_id=field_id,
            organization_id=current_user.organization_id,
            field_data=field_data,
            db=db
        )

        if custom_field is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Custom field not found."
            )

        return custom_field_to_response(custom_field)

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to update custom field."
        )


@router.delete("/custom-fields/{field_id}")
def remove_organization_custom_field(
    field_id: int,
    current_user: User = Depends(get_current_organization_admin),
    db: Session = Depends(get_db)
):
    try:
        deleted = delete_custom_field(
            field_id=field_id,
            organization_id=current_user.organization_id,
            db=db
        )

        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Custom field not found."
            )

        return {
            "message": "Custom field deleted successfully."
        }

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to delete custom field."
        )