from app.core.repository import SQLBaseRepository
from app.models import AccountOTPModel


class AccountOTPRepository(SQLBaseRepository):
    """
    Repository class for AccountOTPModel.

    :param SQLBaseRepository: The base repository class for SQL operations.
    :type SQLBaseRepository: class
    :ivar model: The AccountOTPModel class to be used for database operations.
    :vartype model: class
    """

    model = AccountOTPModel
