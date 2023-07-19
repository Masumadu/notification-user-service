from app.core.repository import SQLBaseRepository
from app.models import AdminAccountModel


class AdminAccountRepository(SQLBaseRepository):
    """
    Repository class for AdminAccountModel.

    :param SQLBaseRepository: The base repository class for SQL operations.
    :type SQLBaseRepository: class
    :ivar model: The UserAccountModel class to be used for database operations.
    :vartype model: class
    """

    model = AdminAccountModel
