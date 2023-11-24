from app.core.repository import SQLBaseRepository
from app.models import UserAccountModel
from app.services import RedisService


class UserAccountRepository(SQLBaseRepository):
    model = UserAccountModel

    def __init__(self, redis_service: RedisService):
        self.redis_service = redis_service
        super().__init__()
