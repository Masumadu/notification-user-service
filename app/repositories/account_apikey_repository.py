from app.core.repository import SQLBaseRepository
from app.models import AccountApikeyModel


class AccountApikeyRepository(SQLBaseRepository):
    """
    Repository class for AccountApikeyModel.

    :param SQLBaseRepository: The base repository class for SQL operations.
    :type SQLBaseRepository: class
    :ivar model: The AccountApikeyModel class to be used for database operations.
    :vartype model: class
    """

    model = AccountApikeyModel
