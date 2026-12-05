from pydantic import BaseModel, EmailStr, Field, field_validator
from datetime import datetime
from typing import Literal
from pydantic import model_validator


class OrganizationRegistrationRequest(BaseModel):

    organization_name: str = Field(min_length=2,max_length=25)
    industry: str | None = Field(default=None,max_length=100)
    website: str | None = Field(default=None,max_length=255)
    full_name: str = Field(min_length=2,max_length=150)
    email: EmailStr
    password: str = Field(min_length=12,max_length=128)
    @field_validator("organization_name","full_name",mode="before")
    @classmethod
    def remove_extra_spaces(cls, value):
        if isinstance(value, str):
            return value.strip()

        return value

class OrganizationRegistrationResponse(BaseModel):
    message: str
    organization_id: int
    organization_name: str
    status: str
    admin_email: EmailStr


class OrganizationRejectionRequest(BaseModel):

    rejection_reason: str = Field(min_length=5,max_length=2000)
    @field_validator("rejection_reason")
    @classmethod
    def validate_rejection_reason(cls, value):
        value = value.strip()

        if len(value) < 5:
            raise ValueError(
                "Rejection reason must contain at least 5 meaningful characters."
            )

        return value

class PendingOrganizationResponse(BaseModel):
    id: int
    organization_name: str
    slug: str
    industry: str | None
    website: str | None
    status: str
    created_at: datetime


class OrganizationDecisionResponse(BaseModel):
    message: str
    organization_id: int
    organization_name: str
    status: str


class OrganizationAdminLoginRequest(BaseModel):
    organization_slug: str = Field(min_length=2,max_length=150)
    email: EmailStr
    password: str = Field( min_length=12,max_length=128)
    @field_validator("organization_slug", mode="before")
    @classmethod
    def normalize_organization_slug(cls, value):
        if isinstance(value, str):
            return value.strip().lower()

        return value


class OrganizationAdminLoginResponse(BaseModel):
    access_token: str
    token_type: str
    expires_in: int
    user_id: int
    full_name: str
    email: EmailStr
    organization_id: int
    organization_name: str
    organization_slug: str


CustomFieldType = Literal[
    "text",
    "number",
    "date",
    "boolean",
    "dropdown",
    "url"
]

class CustomFieldCreateRequest(BaseModel):
    field_key: str = Field(min_length=2,max_length=100,pattern=r"^[a-z][a-z0-9_]*$")
    field_label: str = Field(min_length=2,max_length=150)
    field_type: CustomFieldType = "text"
    is_required: bool = False
    field_options: dict | list | None = None
    sort_order: int = Field(default=0,ge=0)
    @field_validator("field_key", mode="before")
    @classmethod
    def normalize_field_key(cls, value):
        if isinstance(value, str):
            return value.strip().lower()
        return value

    @field_validator("field_label", mode="before")
    @classmethod
    def normalize_field_label(cls, value):
        if isinstance(value, str):
            return value.strip()
        return value

    @model_validator(mode="after")
    def validate_dropdown_options(self):

        if self.field_type == "dropdown":

            if not self.field_options:
                raise ValueError(
                    "Dropdown fields must contain options."
                )

        return self


class CustomFieldUpdateRequest(BaseModel):
    field_label: str = Field(min_length=2,max_length=150)
    field_type: CustomFieldType
    is_required: bool = False
    field_options: dict | list | None = None
    sort_order: int = Field(default=0,ge=0)
    @field_validator("field_label", mode="before")
    @classmethod
    def normalize_field_label(cls, value):
        if isinstance(value, str):
            return value.strip()
        return value

    @model_validator(mode="after")
    def validate_dropdown_options(self):
        if self.field_type == "dropdown":
            if not self.field_options:
                raise ValueError(
                    "Dropdown fields must contain options."
                )

        return self


class CustomFieldResponse(BaseModel):
    id: int
    field_key: str
    field_label: str
    field_type: str
    is_required: bool
    field_options: dict | list | None
    sort_order: int
    created_at: datetime
