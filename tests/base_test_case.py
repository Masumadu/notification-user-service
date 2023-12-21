import fakeredis
import pytest
from fastapi.testclient import TestClient

from app import constants
from app.controllers import (
    AdminAccountController,
    BusinessAccountController,
    RoleController,
)
from app.core.database import Base, engine, get_db_session
from app.models import (
    AccountRoleModel,
    BusinessAccountModel,
    IndividualAccountModel,
    RoleModel,
    UserAccountModel,
)
from app.repositories import (
    AccountRoleRepository,
    AdminAccountRepository,
    BusinessAccountRepository,
    BusinessUserRepository,
    IndividualAccountRepository,
    ObjectStorageLogRepository,
    RoleRepository,
    UserAccountRepository,
)
from config import settings
from tests.data import AccountRoleTestData, RoleTestData, UserAccountTestData
from tests.utils import MockKeycloakAuthService, MockObjectStorage, MockSideEffects


@pytest.mark.usefixtures("app")
class BaseTestCase(MockSideEffects):
    @pytest.fixture
    def test_app(self, app, mocker):
        app_config = settings.app_config
        assert (
            app_config == constants.TESTING_ENVIRONMENT
        ), f"invalid config {app_config}"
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
        self.role_data = RoleTestData()
        self.user_account_test_data = UserAccountTestData()
        self.account_role_test_data = AccountRoleTestData()
        self.role_model = RoleModel(**self.role_data.existing_role)
        self.role_admin_model = RoleModel(**self.role_data.existing_role_admin)
        self.individual_account_model = UserAccountModel(
            **self.user_account_test_data.existing_individual
        )
        self.individual_profile_model = IndividualAccountModel(
            **self.user_account_test_data.existing_individual_profile
        )
        self.business_account_model = UserAccountModel(
            **self.user_account_test_data.existing_business
        )
        self.business_profile_model = BusinessAccountModel(
            **self.user_account_test_data.existing_business_profile
        )
        self.admin_account_model = UserAccountModel(
            **self.user_account_test_data.existing_admin
        )
        self.account_role_model = AccountRoleModel(
            **self.account_role_test_data.existing_account_role
        )
        self.super_admin_account_role_model = AccountRoleModel(
            **self.account_role_test_data.new_account_role
        )
        self.admin_account_role_model = AccountRoleModel(
            **self.account_role_test_data.existing_admin_role
        )
        self.commit_data_model(self.business_account_model)
        self.commit_data_model(self.individual_account_model)
        self.commit_data_model(self.individual_profile_model)
        self.commit_data_model(self.business_profile_model)
        self.commit_data_model(self.role_model)
        self.commit_data_model(self.admin_account_model)
        self.commit_data_model(self.role_admin_model)
        self.commit_data_model(self.super_admin_account_role_model)
        self.commit_data_model(self.account_role_model)
        self.commit_data_model(self.admin_account_role_model)

    def commit_data_model(self, model):
        with get_db_session() as db_session:
            db_session.add(model)
            db_session.commit()
            db_session.refresh(model)

    def instantiate_classes(self, redis_instance):
        self.user_account_repository = UserAccountRepository(
            redis_service=redis_instance
        )
        self.admin_account_repository = AdminAccountRepository()

        self.account_role_repository = AccountRoleRepository()
        self.role_repository = RoleRepository()
        self.individual_account_repository = IndividualAccountRepository()
        self.business_account_repository = BusinessAccountRepository()
        self.mock_keycloak_auth = MockKeycloakAuthService()
        self.mock_object_storage = MockObjectStorage()
        self.object_storage_log_repository = ObjectStorageLogRepository()
        self.business_user_repository = BusinessUserRepository(redis_instance)
        # self.user_account_controller = UserAccountController(
        #     user_account_repository=self.user_account_repository,
        #     individual_account_repository=self.individual_account_repository,
        #     business_account_repository=self.business_account_repository,
        #     keycloak_auth_service=self.mock_keycloak_auth,
        #     role_repository=self.role_repository,
        #     account_role_repository=self.account_role_repository,
        #     object_storage_service=self.mock_object_storage,
        #     object_storage_log_repository=self.object_storage_log_repository,
        # )
        self.business_account_controller = BusinessAccountController(
            user_account_repository=self.user_account_repository,
            individual_account_repository=self.individual_account_repository,
            business_account_repository=self.business_account_repository,
            keycloak_auth_service=self.mock_keycloak_auth,
            role_repository=self.role_repository,
            account_role_repository=self.account_role_repository,
            object_storage_service=self.mock_object_storage,
            object_storage_log_repository=self.object_storage_log_repository,
            business_user_repository=self.business_user_repository,
        )
        self.admin_account_controller = AdminAccountController(
            user_account_repository=self.user_account_repository,
            admin_account_repository=self.admin_account_repository,
            keycloak_auth_service=self.mock_keycloak_auth,
            role_repository=self.role_repository,
            account_role_repository=self.account_role_repository,
        )
        self.role_controller = RoleController(
            role_repository=self.role_repository,
            account_role_repository=self.account_role_repository,
            user_account_repository=self.user_account_repository,
        )

    def setup_patches(self, mocker, **kwargs):
        self.redis = mocker.patch(
            "app.services.redis_service.redis_conn",
            fakeredis.FakeStrictRedis(decode_responses=True),
        )
        mocker.patch("app.notifications.email_notification_handler.publish_to_kafka")
        mocker.patch("app.notifications.sms_notification_handler.publish_to_kafka")
        self.jwt_decode = mocker.patch(
            "app.utils.auth.jwt.decode",
            return_value=self.mock_decode_token(str(self.individual_account_model.id)),
        )
