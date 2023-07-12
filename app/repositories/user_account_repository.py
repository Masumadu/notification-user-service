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
            result: UserAccountModel = self.cache_object(
                obj_in=server_data, key=server_data.id
            )
            return result
        except HTTPException:
            return server_data

    def get_by_id(self, obj_id: str):
        try:
            data_in_cache: str = self.get_data_in_cache(key=obj_id)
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

    # def update_by_id(self, obj_id: str, obj_in: dict):
    #     server_data: UserAccountModel = super().update_by_id(obj_id, obj_in)
    #     try:
    #         data_in_cache: str = self.get_data_in_cache(obj_id)
    #         if data_in_cache:
    #             self.delete_data_in_cache(obj_id)
    #         self.cache_object(obj_in=server_data, key=obj_id)
    #         return server_data
    #     except HTTPException:
    #         return server_data

    def cache_object(self, obj_in: UserAccountModel, key: str) -> UserAccountModel:
        self.set_data_in_cache(key=key, value=UserAccountSchema.from_orm(obj_in).json())
        return obj_in

    def set_data_in_cache(self, key: str, value: str, ex: int = None):
        return self.redis_service.set(
            name=self.stringify_cache_key(key), value=value, ex=ex
        )

    def get_data_in_cache(self, key: str):
        return self.redis_service.get(name=self.stringify_cache_key(key))

    def delete_data_in_cache(self, key: str):
        return self.redis_service.delete(name=self.stringify_cache_key(key))

    def stringify_cache_key(self, key):
        return key if isinstance(key, str) else str(key)
