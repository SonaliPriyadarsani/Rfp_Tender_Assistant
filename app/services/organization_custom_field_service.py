from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.tables import OrganizationCustomField

def create_custom_field(organization_id: int,field_data,db: Session):

    custom_field = OrganizationCustomField(
        organization_id=organization_id,
        field_key=field_data.field_key,
        field_label=field_data.field_label,
        field_type=field_data.field_type,
        is_required=field_data.is_required,
        field_options=field_data.field_options,
        sort_order=field_data.sort_order
    )

    db.add(custom_field)
    db.commit()
    db.refresh(custom_field)

    return custom_field



def get_organization_custom_fields(organization_id: int,db: Session):

    statement = (
        select(OrganizationCustomField)
        .where(
            OrganizationCustomField.organization_id == organization_id
        )
        .order_by(
            OrganizationCustomField.sort_order.asc(),
            OrganizationCustomField.id.asc()
        )
    )

    return db.scalars(statement).all()


def get_custom_field_by_id(field_id: int,organization_id: int,db: Session):

    statement = select(OrganizationCustomField).where(
        OrganizationCustomField.id == field_id,
        OrganizationCustomField.organization_id == organization_id
    )

    return db.scalar(statement)

def update_custom_field(field_id: int,organization_id: int,field_data,db: Session):

    custom_field = get_custom_field_by_id(
        field_id,
        organization_id,
        db
    )

    if custom_field is None:
        return None

    custom_field.field_label = field_data.field_label
    custom_field.field_type = field_data.field_type
    custom_field.is_required = field_data.is_required
    custom_field.field_options = field_data.field_options
    custom_field.sort_order = field_data.sort_order

    db.commit()
    db.refresh(custom_field)

    return custom_field


def delete_custom_field(field_id: int,organization_id: int,db: Session):

    custom_field = get_custom_field_by_id(
        field_id,
        organization_id,
        db
    )

    if custom_field is None:
        return False

    db.delete(custom_field)
    db.commit()

    return True
