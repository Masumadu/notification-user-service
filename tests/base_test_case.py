import pytest
from fastapi.testclient import TestClient
from quantum_notify_auth import constants

from app.controllers import (
    AdminAccountController,
    BusinessAccountController,
    IndividualAccountController,
    QuantumNotifyAuthController,
    RoleController,
    SystemAccountController,
)
from app.core.database import Base, engine, get_db_session
from app.models import (
    AccountRoleModel,
    BusinessAccountModel,
    BusinessAccountUserModel,
    IndividualAccountModel,
    RoleModel,
    SystemAccountModel,
    UserAccountModel,
)
from app.repositories import (
    AccountRoleRepository,
    AdminAccountRepository,
    BusinessAccountRepository,
    BusinessAccountUserRepository,
    IndividualAccountRepository,
    RoleRepository,
    SystemAccountRepository,
    UserAccountRepository,
)
from app.services import RedisService
from config import settings
from tests.data import (
    AccountRoleTestData,
    AdminAccountTestData,
    BusinessAccountTestData,
    IndividualAccountTestData,
    RoleTestData,
    SystemAccountTestData,
)
from tests.utils import MockKeycloakAuthService, MockSideEffects


@pytest.mark.usefixtures("app")
class BaseTestCase(MockSideEffects):
    @pytest.fixture
    def test_app(self, app, mocker):
        assert settings.app_env == constants.TESTING_ENVIRONMENT, "set APP_ENV=testing"
        self.access_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c"  # noqa: E501
        self.refresh_token = self.access_token
        self.headers = {"Authorization": f"Bearer {self.access_token}"}
        Base.metadata.drop_all(bind=engine)
        test_client = TestClient(app)
        self.setup_test_data()
        self.setup_patches(mocker)
        self.instantiate_classes()
        yield test_client
        Base.metadata.drop_all(bind=engine)

    def setup_test_data(self):
        Base.metadata.create_all(bind=engine)
        self.role_data = RoleTestData()
        self.individual_account_test_data = IndividualAccountTestData()
        self.business_account_test_data = BusinessAccountTestData()
        self.admin_account_test_data = AdminAccountTestData()
        self.account_role_test_data = AccountRoleTestData()
        self.system_account_test_data = SystemAccountTestData()
        self.user_role_model = RoleModel(**self.role_data.existing_user_role)
        self.commit_data_model(self.user_role_model)
        self.super_admin_role_model = RoleModel(
            **self.role_data.existing_super_admin_role
        )
        self.commit_data_model(self.super_admin_role_model)
        self.admin_role_model = RoleModel(**self.role_data.existing_admin_role)
        self.commit_data_model(self.admin_role_model)
        self.super_admin_account_model = UserAccountModel(
            **self.admin_account_test_data.existing_super_admin
        )
        self.commit_data_model(self.super_admin_account_model)
        self.super_admin_account_role_model = AccountRoleModel(
            **self.account_role_test_data.existing_super_admin_account_role
        )
        self.commit_data_model(self.super_admin_account_role_model)
        self.individual_account_model = UserAccountModel(
            **self.individual_account_test_data.existing_individual
        )
        self.commit_data_model(self.individual_account_model)
        self.individual_account_profile_model = IndividualAccountModel(
            **self.individual_account_test_data.existing_profile
        )
        self.commit_data_model(self.individual_account_profile_model)
        self.individual_account_role_model = AccountRoleModel(
            **self.account_role_test_data.existing_individual_account_role
        )
        self.commit_data_model(self.individual_account_role_model)
        self.business_account_model = BusinessAccountModel(
            **self.business_account_test_data.existing_business
        )
        self.commit_data_model(self.business_account_model)
        self.business_user_account_model = UserAccountModel(
            **self.business_account_test_data.existing_business_user
        )
        self.commit_data_model(self.business_user_account_model)
        self.business_user_profile_model = BusinessAccountUserModel(
            **self.business_account_test_data.existing_business_user_profile
        )
        self.commit_data_model(self.business_user_profile_model)
        self.business_user_account_role_model = AccountRoleModel(
            **self.account_role_test_data.existing_business_user_account_role
        )
        self.commit_data_model(self.business_user_account_role_model)
        self.business_admin_account_model = UserAccountModel(
            **self.business_account_test_data.existing_business_admin
        )
        self.commit_data_model(self.business_admin_account_model)
        self.business_admin_account_role_model = AccountRoleModel(
            **self.account_role_test_data.existing_business_admin_account_role
        )
        self.commit_data_model(self.business_admin_account_role_model)
        self.system_account_model = SystemAccountModel(
            **self.system_account_test_data.existing_system
        )
        self.commit_data_model(self.system_account_model)

    def commit_data_model(self, model):
        with get_db_session() as db_session:
            db_session.add(model)
            db_session.commit()
            db_session.refresh(model)

    def instantiate_classes(self):
        self.redis_service = RedisService()
        self.user_account_repository = UserAccountRepository(
            redis_service=self.redis_service
        )
        self.admin_account_repository = AdminAccountRepository()
        self.account_role_repository = AccountRoleRepository()
        self.role_repository = RoleRepository()
        self.individual_account_repository = IndividualAccountRepository()
        self.business_account_repository = BusinessAccountRepository()
        self.mock_keycloak_auth = MockKeycloakAuthService(self.redis_service)
        self.business_user_repository = BusinessAccountUserRepository(self.redis_service)
        self.system_account_repository = SystemAccountRepository(self.redis_service)
        self.individual_account_controller = IndividualAccountController(
            user_account_repository=self.user_account_repository,
            individual_account_repository=self.individual_account_repository,
            keycloak_auth_service=self.mock_keycloak_auth,
            role_repository=self.role_repository,
            account_role_repository=self.account_role_repository,
        )
        self.business_account_controller = BusinessAccountController(
            user_account_repository=self.user_account_repository,
            business_account_repository=self.business_account_repository,
            keycloak_auth_service=self.mock_keycloak_auth,
            role_repository=self.role_repository,
            account_role_repository=self.account_role_repository,
            business_account_user_repository=self.business_user_repository,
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
        self.quantum_notify_auth_controller = QuantumNotifyAuthController(
            user_account_repository=self.user_account_repository,
            keycloak_auth_service=self.mock_keycloak_auth,
            role_repository=self.role_repository,
            account_role_repository=self.account_role_repository,
            system_account_repository=self.system_account_repository,
        )

        self.system_account_controller = SystemAccountController(
            system_account_repository=self.system_account_repository,
            user_account_repository=self.user_account_repository,
            keycloak_auth_service=self.mock_keycloak_auth,
            role_repository=self.role_repository,
            account_role_repository=self.account_role_repository,
        )

    def setup_patches(self, mocker, **kwargs):
        # self.redis = mocker.patch(
        #     "app.services.redis_service.RedisService",
        #     fakeredis.FakeStrictRedis(decode_responses=True),
        # )
        mocker.patch(
            "app.notifications.email_notification_handler.http_request_with_exc_handler"
        )
        mocker.patch(
            "app.notifications.sms_notification_handler.http_request_with_exc_handler"
        )
        self.jwt_decode = mocker.patch(
            "quantum_notify_auth.utils.util.jwt.decode",
            return_value=self.mock_decode_token(str(self.super_admin_account_model.id)),
        )
        mocker.patch(
            "app.controllers.user_management_controller.choices", self.random_choices
        )
