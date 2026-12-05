from sqlalchemy import (BigInteger,Integer,String,Text,Boolean,Enum,ForeignKey,UniqueConstraint,Index,JSON,TIMESTAMP,text,func)
from sqlalchemy.dialects.mysql import BIGINT , LONGTEXT
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime
from typing import Any

from app.database.base import Base


class PlatformAdmin(Base):
    __tablename__ = "platform_admins"

    id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=True
    )
    admin_name: Mapped[str] = mapped_column(String(50), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("1")
    )
    last_login_at: Mapped[object | None] = mapped_column(
        TIMESTAMP, nullable=True
    )
    created_at: Mapped[object] = mapped_column(
        TIMESTAMP, server_default=text("CURRENT_TIMESTAMP")
    )
    updated_at: Mapped[object] = mapped_column(
        TIMESTAMP,
        server_default=text("CURRENT_TIMESTAMP"),
        onupdate=func.current_timestamp(),
    )


class Organization(Base):
    __tablename__ = "organizations"

    id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=True
    )
    organization_name: Mapped[str] = mapped_column(
        String(255), nullable=False
    )
    slug: Mapped[str] = mapped_column(String(150), nullable=False, unique=True)
    industry: Mapped[str | None] = mapped_column(String(100), nullable=True)
    website: Mapped[str | None] = mapped_column(String(255), nullable=True)

    status: Mapped[str] = mapped_column(
        Enum("pending", "approved", "rejected", "suspended",
             name="organization_status"),
        nullable=False,
        server_default=text("'pending'"),
    )

    approved_by_admin: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey(
            "platform_admins.id",
            ondelete="SET NULL",
            onupdate="CASCADE",
        ),
        nullable=True,
    )

    approved_at: Mapped[object | None] = mapped_column(
        TIMESTAMP, nullable=True
    )
    rejection_reason: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[object] = mapped_column(
        TIMESTAMP, server_default=text("CURRENT_TIMESTAMP")
    )
    updated_at: Mapped[object] = mapped_column(
        TIMESTAMP,
        server_default=text("CURRENT_TIMESTAMP"),
        onupdate=func.current_timestamp(),
    )


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=True
    )
    organization_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "organizations.id",
            ondelete="RESTRICT",
            onupdate="CASCADE",
        ),
        nullable=False,
    )

    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)

    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("1")
    )
    last_login_at: Mapped[object | None] = mapped_column(
        TIMESTAMP, nullable=True
    )
    created_at: Mapped[object] = mapped_column(
        TIMESTAMP, server_default=text("CURRENT_TIMESTAMP")
    )
    updated_at: Mapped[object] = mapped_column(
        TIMESTAMP,
        server_default=text("CURRENT_TIMESTAMP"),
        onupdate=func.current_timestamp(),
    )

    __table_args__ = (
        UniqueConstraint(
            "organization_id", "email", name="uq_email"
        ),
    )


class Document(Base):
    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=True
    )
    organization_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "organizations.id",
            ondelete="RESTRICT",
            onupdate="CASCADE",
        ),
        nullable=False,
    )
    uploaded_by: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey(
            "users.id",
            ondelete="SET NULL",
            onupdate="CASCADE",
        ),
        nullable=True,
    )

    original_file_name: Mapped[str] = mapped_column(
        String(255), nullable=False
    )
    storage_path: Mapped[str] = mapped_column(
        String(1000), nullable=False
    )
    mime_type: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )
    file_size_bytes: Mapped[int | None] = mapped_column(
        BIGINT(unsigned=True), nullable=True
    )

    document_type: Mapped[str] = mapped_column(
        Enum(
            "company_policy",
            "technical",
            "security",
            "previous_proposal",
            "compliance",
            "other",
            name="document_type",
        ),
        nullable=False,
        server_default=text("'other'"),
    )

    processing_status: Mapped[str] = mapped_column(
        Enum(
            "uploaded",
            "processing",
            "processed",
            "failed",
            name="document_processing_status",
        ),
        nullable=False,
        server_default=text("'uploaded'"),
    )

    created_at: Mapped[object] = mapped_column(
        TIMESTAMP, server_default=text("CURRENT_TIMESTAMP")
    )
    updated_at: Mapped[object] = mapped_column(
        TIMESTAMP,
        server_default=text("CURRENT_TIMESTAMP"),
        onupdate=func.current_timestamp(),
    )

    __table_args__ = (
        Index("idx_documents_organization", "organization_id"),
    )


class RFPProject(Base):
    __tablename__ = "rfp_projects"

    id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=True
    )
    organization_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "organizations.id",
            ondelete="RESTRICT",
            onupdate="CASCADE",
        ),
        nullable=False,
    )
    uploaded_by: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey(
            "users.id",
            ondelete="SET NULL",
            onupdate="CASCADE",
        ),
        nullable=True,
    )

    project_name: Mapped[str] = mapped_column(
        String(255), nullable=False
    )
    original_file_name: Mapped[str] = mapped_column(
        String(255), nullable=False
    )
    storage_path: Mapped[str] = mapped_column(
        String(1000), nullable=False
    )

    status: Mapped[str] = mapped_column(
        Enum(
            "uploaded",
            "extracting",
            "ready",
            "generating",
            "completed",
            "failed",
            name="rfp_project_status",
        ),
        nullable=False,
        server_default=text("'uploaded'"),
    )

    created_at: Mapped[object] = mapped_column(
        TIMESTAMP, server_default=text("CURRENT_TIMESTAMP")
    )
    updated_at: Mapped[object] = mapped_column(
        TIMESTAMP,
        server_default=text("CURRENT_TIMESTAMP"),
        onupdate=func.current_timestamp(),
    )

    __table_args__ = (
        Index("idx_rfp_projects_organization", "organization_id"),
    )


class RFPQuestion(Base):
    __tablename__ = "rfp_questions"

    id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=True
    )
    organization_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "organizations.id",
            ondelete="RESTRICT",
            onupdate="CASCADE",
        ),
        nullable=False,
    )
    rfp_project_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "rfp_projects.id",
            ondelete="CASCADE",
            onupdate="CASCADE",
        ),
        nullable=False,
    )

    question_number: Mapped[int] = mapped_column(Integer, nullable=False)
    question_text: Mapped[str] = mapped_column( LONGTEXT, nullable=False)

    source_sheet: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )
    source_row: Mapped[int | None] = mapped_column(Integer, nullable=True)

    created_at: Mapped[object] = mapped_column(
        TIMESTAMP, server_default=text("CURRENT_TIMESTAMP")
    )

    __table_args__ = (
        UniqueConstraint(
            "rfp_project_id",
            "question_number",
            name="uq_question_per_project",
        ),
        Index("idx_questions_organization", "organization_id"),
    )


class GeneratedAnswer(Base):
    __tablename__ = "generated_answers"

    id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=True
    )
    organization_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "organizations.id",
            ondelete="RESTRICT",
            onupdate="CASCADE",
        ),
        nullable=False,
    )
    rfp_question_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "rfp_questions.id",
            ondelete="CASCADE",
            onupdate="CASCADE",
        ),
        nullable=False,
    )

    generated_answer: Mapped[str | None] = mapped_column(Text, nullable=True)
    final_answer: Mapped[str | None] = mapped_column(Text, nullable=True)
    evidence_references: Mapped[dict | list | None] = mapped_column(
        JSON, nullable=True
    )

    review_status: Mapped[str] = mapped_column(
        Enum(
            "pending",
            "approved",
            "needs_changes",
            name="answer_review_status",
        ),
        nullable=False,
        server_default=text("'pending'"),
    )

    reviewed_by: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey(
            "users.id",
            ondelete="SET NULL",
            onupdate="CASCADE",
        ),
        nullable=True,
    )
    reviewed_at: Mapped[object | None] = mapped_column(
        TIMESTAMP, nullable=True
    )

    created_at: Mapped[object] = mapped_column(
        TIMESTAMP, server_default=text("CURRENT_TIMESTAMP")
    )
    updated_at: Mapped[object] = mapped_column(
        TIMESTAMP,
        server_default=text("CURRENT_TIMESTAMP"),
        onupdate=func.current_timestamp(),
    )

    __table_args__ = (
        UniqueConstraint(
            "rfp_question_id", name="uq_answer_per_question"
        ),
        Index("idx_answers_organization", "organization_id"),
    )


class OrganizationCustomField(Base):
    __tablename__ = "organization_custom_fields"

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    organization_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("organizations.id", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False
    )

    field_key: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    field_label: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    field_type: Mapped[str] = mapped_column(
        Enum(
            "text",
            "number",
            "date",
            "boolean",
            "dropdown",
            "url",
            name="custom_field_type"
        ),
        nullable=False,
        server_default=text("'text'")
    )

    is_required: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("0")
    )

    field_options: Mapped[dict | list | None] = mapped_column(
        JSON,
        nullable=True
    )

    field_value: Mapped[Any | None] = mapped_column(
        JSON,
        nullable=True
    )

    sort_order: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=text("0")
    )

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP,
        server_default=text("CURRENT_TIMESTAMP")
    )

    updated_at: Mapped[datetime] = mapped_column(
        TIMESTAMP,
        server_default=text("CURRENT_TIMESTAMP"),
        onupdate=func.current_timestamp()
    )

    __table_args__ = (
        UniqueConstraint(
            "organization_id",
            "field_key",
            name="uq_org_custom_field"
        ),
        Index(
            "idx_custom_fields_organization",
            "organization_id"
        ),
    )
