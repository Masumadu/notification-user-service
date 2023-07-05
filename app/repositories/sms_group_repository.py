from app.core.repository import SQLBaseRepository
from app.models import SmsGroupModel


class SmsGroupRepository(SQLBaseRepository):
    """
    Repository class for SmsGroupRepository.

    :param SmsGroupRepository: The base repository class for SQL operations.
    :type SmsGroupRepository: class
    :ivar model: The SmsGroupRepository class to be used for database operations.
    :vartype model: class
    """

    model = SmsGroupModel
