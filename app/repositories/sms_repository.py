from app.core.repository import SQLBaseRepository
from app.models import SmsModel


class SmsRepository(SQLBaseRepository):
    """
    Repository class for SmsModel.

    :param SQLBaseRepository: The base repository class for SQL operations.
    :type SQLBaseRepository: class
    :ivar model: The SmsModel class to be used for database operations.
    :vartype model: class
    """

    model = SmsModel
