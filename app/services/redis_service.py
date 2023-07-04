import json

import redis
from redis.exceptions import RedisError

from app.core.exceptions import HTTPException
from app.core.service_interfaces import CacheServiceInterface
from config import settings

REDIS_SERVER = settings.redis_server
REDIS_PASSWORD = settings.redis_password
REDIS_PORT = settings.redis_port

redis_conn = redis.Redis(
    host=REDIS_SERVER, port=REDIS_PORT, db=0, password=REDIS_PASSWORD
)


class RedisService(CacheServiceInterface):
    def set(self, key: str, value: str, ex: int = None):
        try:
            redis_conn.set(name=key, value=value, ex=ex)
            return True
        except RedisError as exc:
            raise HTTPException(status_code=500, description=exc)

    def get(self, key: str):
        try:
            data = redis_conn.get(key)
            if data:
                return json.loads(data)
            return data
        except RedisError:
            raise HTTPException(status_code=500, description="error getting from cache")

    def delete(self, key: str):
        try:
            redis_conn.delete(key)
        except RedisError:
            raise HTTPException(status_code=500, description="error deleting from cache")
