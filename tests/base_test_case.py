import os

import fakeredis
import pytest
from fastapi.testclient import TestClient

from app import constants
from app.controllers import UserAccountController
from app.core.database import Base, engine, get_db_session
from app.models import UserAccountModel
from app.repositories import (
    BusinessAccountRepository,
    IndividualAccountRepository,
    UserAccountRepository,
)
from tests.data import UserAccountTestData
from tests.utils import MockKeycloakAuthService, MockSideEffects


@pytest.mark.usefixtures("app")
class BaseTestCase(MockSideEffects):
    @pytest.fixture
    def test_app(self, app, mocker):
        config_env = os.getenv("FASTAPI_CONFIG")
        assert config_env == constants.TESTING_ENVIRONMENT, constants.ENV_ERROR.format(
            config_env
        )
        self.access_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c"  # noqa: E501
        self.refresh_token = self.access_token
        self.headers = {"Authorization": f"Bearer {self.access_token}"}
        Base.metadata.drop_all(bind=engine)
        test_client = TestClient(app)
        self.setup_test_data()
        self.setup_patches(mocker)
        self.instantiate_classes(redis_instance=self.redis)
        yield test_client
        Base.metadata.drop_all(bind=engine)

    def setup_test_data(self):
        Base.metadata.create_all(bind=engine)
        self.user_account_test_data = UserAccountTestData()
        self.individual_account_model = UserAccountModel(
            **self.user_account_test_data.existing_individual
        )
        self.commit_data_model(self.individual_account_model)
        self.business_account_model = UserAccountModel(
            **self.user_account_test_data.existing_business
        )
        self.commit_data_model(self.business_account_model)

    def commit_data_model(self, model):
        with get_db_session() as db_session:
            db_session.add(model)
            db_session.commit()
            db_session.refresh(model)

    def instantiate_classes(self, redis_instance):
        self.user_account_repository = UserAccountRepository(
            redis_service=redis_instance
        )
        self.individual_account_repository = IndividualAccountRepository()
        self.business_account_repository = BusinessAccountRepository()
        self.mock_keycloak_auth = MockKeycloakAuthService()
        self.user_account_controller = UserAccountController(
            user_account_repository=self.user_account_repository,
            individual_account_repository=self.individual_account_repository,
            business_account_repository=self.business_account_repository,
            keycloak_auth_service=self.mock_keycloak_auth,
        )

    def setup_patches(self, mocker, **kwargs):
        self.redis = mocker.patch(
            "app.services.redis_service.redis_conn",
            fakeredis.FakeStrictRedis(decode_responses=True),
        )
        self.jwt_decode = mocker.patch(
            "app.utils.auth.jwt.decode",
            return_value=self.mock_decode_token(self.individual_account_model.id),
        )
