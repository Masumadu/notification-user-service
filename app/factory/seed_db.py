import uuid

from quantum_notify_auth.constants import AccountRoleEnum, AccountTypeEnum
from quantum_notify_auth.utils import (
    validate_format_phone,
    validate_password,
    validate_required_field,
)

from app.core.database import get_db_session
from app.models import AccountRoleModel, RoleModel, UserAccountModel
from config import settings


def seed_role(account_id: uuid.UUID, db_session):
    super_admin = None
    for role in AccountRoleEnum:
        model_obj = RoleModel(
            name=role.value, created_by=account_id, updated_by=account_id
        )
        db_session.add(model_obj)
        db_session.commit()
        db_session.refresh(model_obj)
        if role == AccountRoleEnum.super_admin:
            super_admin = model_obj
    return super_admin


def super_admin_account(db_session):
    id_ = str(uuid.uuid4())
    model_obj = UserAccountModel(
        id=id_,
        username=validate_required_field(settings.super_admin_username),
        email=validate_required_field(settings.super_admin_email),
        phone=validate_format_phone(phone_number=settings.super_admin_phone),
        password=validate_password(settings.super_admin_password),
        temporal_password=True,
        is_default=True,
        is_email_verified=True,
        is_phone_verified=True,
        type=AccountTypeEnum.admin.value,
        created_by=id_,
        updated_by=id_,
    )
    db_session.add(model_obj)
    db_session.commit()
    db_session.refresh(model_obj)
    return model_obj


def assign_super_admin_role(user_id: uuid.UUID, role_id: uuid.UUID, db_session):
    model_obj = AccountRoleModel(
        user_id=user_id, role_id=role_id, created_by=user_id, updated_by=user_id
    )
    db_session.add(model_obj)
    db_session.commit()
    db_session.refresh(model_obj)
    return model_obj


def run_seed():
    with get_db_session() as db_session:
        if not UserAccountModel.get_default_super_admin_account():
            if db_session.query(RoleModel).count() == 0:
                account = super_admin_account(db_session=db_session)
                super_admin_role = seed_role(
                    account_id=account.id, db_session=db_session
                )
                assign_super_admin_role(
                    user_id=account.id,
                    role_id=super_admin_role.id,
                    db_session=db_session,
                )
            else:
                account = super_admin_account(db_session=db_session)
                super_admin_role = RoleModel.get_super_admin_role()
                assign_super_admin_role(
                    user_id=account.id,
                    role_id=super_admin_role.id,
                    db_session=db_session,
                )
    return None
