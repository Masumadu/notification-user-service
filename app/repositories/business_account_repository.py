from app.core.repository import SQLBaseRepository
from app.models import BusinessAccountModel


class BusinessAccountRepository(SQLBaseRepository):
    """
    Repository class for BusinessAccountModel.

    :param SQLBaseRepository: The base repository class for SQL operations.
    :type SQLBaseRepository: class
    :ivar model: The BusinessAccountModel class to be used for database operations.
    :vartype model: class
    """

    model = BusinessAccountModel
    object_name = "business_account"
