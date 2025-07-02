import pytest

from app import create_app
from app.services import RedisService


@pytest.fixture
def app():
    app = create_app()
    yield app


@pytest.fixture
def redis_instance():
    redis = RedisService()
    yield redis
