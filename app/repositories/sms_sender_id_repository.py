from app.core.repository import SQLBaseRepository
from app.models import SmsSenderIdModel


class SmsSenderIdRepository(SQLBaseRepository):
    """
    Repository class for SmsSenderIdRepository.

    :param SQLBaseRepository: The base repository class for SQL operations.
    :type SQLBaseRepository: class
    :ivar model: The SmsSenderIdRepository class to be used for database operations.
    :vartype model: class
    """

    model = SmsSenderIdModel
