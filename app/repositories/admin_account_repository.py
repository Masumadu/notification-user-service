from app.core.repository import SQLBaseRepository
from app.models import AdminAccountModel


class AdminAccountRepository(SQLBaseRepository):
    model = AdminAccountModel
    object_name = "admin_account"
