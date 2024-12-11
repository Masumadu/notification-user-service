from app.core.repository import SQLBaseRepository
from app.models import BusinessAccountModel


class BusinessAccountRepository(SQLBaseRepository):
    model = BusinessAccountModel
    object_name = "business_account"
