from app.core.exceptions import HTTPException
from app.core.repository import SQLBaseRepository
from app.models import UserAccountModel
from app.schema import AccountDetailSchema, UserAccountSchema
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
            result: UserAccountModel = self.cache_object(
                obj_in=server_data, key=str(server_data.id)
            )
            return result
        except HTTPException:
            return server_data

    def get_by_id(self, obj_id: str):
        try:
            data_in_cache: str = self.redis_service.get(obj_id)
            if data_in_cache:
                model_object: UserAccountModel = UserAccountModel(
                    **UserAccountSchema.parse_raw(data_in_cache).dict()
                )
                return model_object
            result: UserAccountModel = self.cache_object(
                obj_in=super().find_by_id(obj_id), key=obj_id
            )
            return result
        except HTTPException:
            return super().find_by_id(obj_id)

    def update_by_id(self, obj_id: str, obj_in: dict):
        server_data: UserAccountModel = super().update_by_id(obj_id, obj_in)
        try:
            data_in_cache: str = self.redis_service.get(obj_id)
            if data_in_cache:
                self.redis_service.delete(obj_id)
            self.cache_object(obj_in=server_data, key=obj_id)
            return server_data
        except HTTPException:
            return server_data

    def cache_object(self, obj_in: UserAccountModel, key: str) -> UserAccountModel:
        self.redis_service.set(
            name=key, value=AccountDetailSchema.from_orm(obj_in).json()
        )
        return obj_in
