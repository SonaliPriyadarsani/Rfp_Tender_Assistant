from sqlalchemy import inspect, select, func

from app.database.connection import engine
from app.database.session import SessionLocal

from app.models.tables import (
    PlatformAdmin,
    Organization,
    User,
    Document,
    RFPProject,
    RFPQuestion,
    GeneratedAnswer,
    OrganizationCustomField,   
)


def test_models():

    print("\nChecking database tables...\n")

    inspector = inspect(engine)
    existing_tables = inspector.get_table_names()

    expected_tables = [
        "platform_admins",
        "organizations",
        "users",
        "documents",
        "rfp_projects",
        "rfp_questions",
        "generated_answers",
        "organization_custom_fields",
    ]

    for table in expected_tables:
        if table in existing_tables:
            print(f"SUCCESS: {table}")
        else:
            print(f"MISSING: {table}")

    print("\nTesting SQLAlchemy model queries...\n")

    try:
        with SessionLocal() as session:

            organization_count = session.scalar(
                select(func.count()).select_from(Organization)
            )

            print(
                "Organization model working!",
                organization_count,
            )

            admin_count = session.scalar(
                select(func.count()).select_from(PlatformAdmin)
            )

            print(
                "Platform Admin model working!",
                admin_count,
            )

        print("\nSQLAlchemy model test completed!")

    except Exception as error:
        print("\nModel test failed!")
        print("Error:", error)


test_models()
