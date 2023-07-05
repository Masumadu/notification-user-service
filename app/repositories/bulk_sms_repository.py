from app.core.repository import SQLBaseRepository
from app.models import BulkSmsModel


class BulkSmsRepository(SQLBaseRepository):
    """
    Repository class for BulkSmsModel.

    :param SQLBaseRepository: The base repository class for SQL operations.
    :type SQLBaseRepository: class
    :ivar model: The BulkSmsModel class to be used for database operations.
    :vartype model: class
    """

    model = BulkSmsModel
