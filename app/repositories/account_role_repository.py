from app.core.repository import SQLBaseRepository
from app.models import AccountRoleModel


class AccountRoleRepository(SQLBaseRepository):
    model = AccountRoleModel
