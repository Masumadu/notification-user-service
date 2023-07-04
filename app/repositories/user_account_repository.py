from app.core.repository import SQLBaseRepository
from app.models import UserAccountModel
from app.services import RedisService


class UserAccountRepository(SQLBaseRepository):
    """
    Repository class for UserAccountModel.

    :param SQLBaseRepository: The base repository class for SQL operations.
    :type SQLBaseRepository: class
    :ivar model: The UserAccountModel class to be used for database operations.
    :vartype model: class
    """

    model = UserAccountModel

    def __init__(self, redis_service: RedisService):
        self.redis_service = redis_service
        super().__init__()
