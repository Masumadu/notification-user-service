import redis
from redis.exceptions import RedisError

from app.core.exceptions import HTTPException
from app.core.service_interfaces import CacheServiceInterface
from config import settings

REDIS_SERVER = settings.redis_server
REDIS_PASSWORD = settings.redis_password
REDIS_PORT = settings.redis_port

redis_conn = redis.Redis(
    host=REDIS_SERVER,
    port=REDIS_PORT,
    db=0,
    password=REDIS_PASSWORD,
    decode_responses=True,
)


class RedisService(CacheServiceInterface):
    def set(self, name: str, value: str, ex: int = None):
        try:
<<<<<<< HEAD
            redis_conn.set(name=key, value=value, ex=ex)
            return True
=======
            redis_conn.set(name=name, value=value, ex=ex)
            return value
>>>>>>> daff00b (feature:)
        except RedisError as exc:
            raise HTTPException(status_code=500, description=exc)

    def get(self, name: str):
        try:
            data = redis_conn.get(name)
            return data if data else None
        except RedisError:
            raise HTTPException(status_code=500, description="error getting from cache")

    def delete(self, name: str):
        try:
            redis_conn.delete(name)
        except RedisError:
            raise HTTPException(status_code=500, description="error deleting from cache")
