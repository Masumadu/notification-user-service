import os
import uuid

from app.core.database import get_db_session
from app.enums import AccountRoleEnum, AccountTypeEnum
from app.models import AccountRoleModel, RoleModel, UserAccountModel
from app.utils import validate_phone_number


def seed_role(account_id: uuid.UUID, db_session):
    super_admin = None
    for role in AccountRoleEnum:
        model_obj = RoleModel(name=role, created_by=account_id, updated_by=account_id)
        db_session.add(model_obj)
        db_session.commit()
        db_session.refresh(model_obj)
        if role == AccountRoleEnum.super_admin:
            super_admin = model_obj
    return super_admin


def super_admin_account(db_session):
    model_obj = UserAccountModel(
        username=os.getenv("SUPER_ADMIN_USERNAME", "admin@quantum.com"),
        email=os.getenv("SUPER_ADMIN_EMAIL", "admin@quantum.com"),
        phone=validate_phone_number(
            phone_number=os.getenv("SUPER_ADMIN_PHONE", "0247049596")
        ),
        password=os.getenv("SUPER_ADMIN_PASSWORD", "Super@dm1n"),
        temporal_password=True,
        is_verified=True,
        type=AccountTypeEnum.admin,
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
        if not UserAccountModel.get_super_admin_account():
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
