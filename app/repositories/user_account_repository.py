from app.core.exceptions import HTTPException
from app.core.repository import SQLBaseRepository
from app.models import UserAccountModel
from app.schema import UserAccountSchema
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

    def create(self, obj_in: dict):
        server_data: UserAccountModel = super().create(obj_in)
        try:
            self.redis_service.set(
                name=str(server_data.id),
                value=UserAccountSchema.from_orm(server_data).json(),
            )
            return server_data
        except HTTPException:
            return server_data

    def get_by_id(self, obj_id: str):
        try:
            data_in_cache = self.redis_service.get(name=str(obj_id))
            if data_in_cache:
                model_object = UserAccountModel(
                    **UserAccountSchema.parse_raw(data_in_cache).dict()
                )
                return model_object
            server_data = super().find_by_id(obj_id)
            self.redis_service.set(
                name=str(server_data.id),
                value=UserAccountSchema.from_orm(server_data).json(),
            )
            return server_data
        except HTTPException:
            return super().find_by_id(obj_id)

    def update_by_id(self, obj_id: str, obj_in: dict):
        server_data: UserAccountModel = super().update_by_id(obj_id, obj_in)
        cache_key: str = str(server_data.id)
        try:
            data_in_cache: str = self.redis_service.get(cache_key)
            if data_in_cache:
                self.redis_service.delete(cache_key)
            self.redis_service.set(
                name=cache_key, value=UserAccountSchema.from_orm(server_data).json()
            )
            return server_data
        except HTTPException:
            return server_data
