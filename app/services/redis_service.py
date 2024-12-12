import redis
from redis.exceptions import RedisError

from app.core.exceptions import HTTPException
from app.core.service_interfaces import CacheServiceInterface
from config import settings

redis_conn = redis.Redis(
    host=settings.redis_server,
    port=settings.redis_port,
    db=0,
    password=f"{settings.redis_password}",
    decode_responses=True,
)


class RedisService(CacheServiceInterface):
    def set(self, name: str, value: str, ex: int = None):
        try:
            redis_conn.set(name=self.stringify(name), value=value, ex=ex)
        except RedisError as exc:
            raise HTTPException(
                status_code=500, error_message=str(exc), context=f"RedisError({exc})"
            )

    def get(self, name: str):
        try:
            data = redis_conn.get(self.stringify(name))
            return data if data else None
        except RedisError as exc:
            raise HTTPException(
                status_code=500, error_message=str(exc), context=f"RedisError({exc})"
            )

    def delete(self, name: str):
        try:
            redis_conn.delete(self.stringify(name))
        except RedisError as exc:
            raise HTTPException(
                status_code=500, error_message=str(exc), context=f"RedisError({exc})"
            )

    # noinspection PyMethodMayBeStatic
    def stringify(self, key: str):
        if not isinstance(key, str):
            return str(key)
        return key
