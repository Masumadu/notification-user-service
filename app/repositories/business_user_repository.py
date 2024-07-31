from app.core.exceptions import HTTPException
from app.core.repository import SQLBaseRepository
from app.models import BusinessUserModel
from app.schema import BusinessUserSchema
from app.services import RedisService


class BusinessUserRepository(SQLBaseRepository):
    model = BusinessUserModel
    object_name = "business_user"

    def __init__(self, redis_service: RedisService):
        self.redis_service = redis_service
        super().__init__()

    def create(self, obj_in: dict):
        server_data: BusinessUserModel = super().create(obj_in)
        try:
            return self.cache_object(obj_in=server_data, key=str(server_data.id))
        except HTTPException:
            return server_data

    def get_by_id(self, obj_id: str):
        server_data: BusinessUserModel = super().find_by_id(obj_id)
        try:
            data_in_cache: str = self.redis_service.get(obj_id)
            if not data_in_cache:
                return self.cache_object(obj_in=server_data, key=obj_id)
            return server_data
        except HTTPException:
            return server_data

    def update_by_id(self, obj_id: str, obj_in: dict):
        server_data: BusinessUserModel = super().update_by_id(obj_id, obj_in)
        try:
            data_in_cache: str = self.redis_service.get(obj_id)
            if data_in_cache:
                self.redis_service.delete(obj_id)
            self.cache_object(obj_in=server_data, key=obj_id)
            return server_data
        except HTTPException:
            return server_data

    def cache_object(self, obj_in: BusinessUserModel, key: str) -> BusinessUserModel:
        self.redis_service.set(
            name=key, value=BusinessUserSchema.model_validate(obj_in).model_dump_json()
        )
        return obj_in
