from app.core.repository import SQLBaseRepository
from app.models import AccountRoleModel


class AccountRoleRepository(SQLBaseRepository):
    model = AccountRoleModel
    object_name = "account_role"
