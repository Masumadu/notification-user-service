import pytest

from app.models import RoleModel, UserAccountModel
from tests.base_test_case import BaseTestCase, get_db_session


class TestUserAccountModels(BaseTestCase):
    @pytest.mark.model
    def test_user_model(self, test_app):
        with get_db_session() as db_session:
            result = db_session.query(UserAccountModel).get(
                self.individual_account_model.id
            )
        assert result
        assert hasattr(result, "id")
        assert hasattr(result, "email")
        assert hasattr(result, "phone")
        assert hasattr(result, "password")
        assert hasattr(result, "_password")
        assert hasattr(result, "verify_password")
        assert hasattr(result, "avatar_id")
        assert hasattr(result, "auth_provider_id")
        assert hasattr(result, "is_email_verified")
        assert hasattr(result, "is_phone_verified")
        assert hasattr(result, "api_key")
        assert hasattr(result, "api_key_enabled")
        assert hasattr(result, "last_active")
        assert hasattr(result, "type")
        assert hasattr(result, "comment")
        assert hasattr(result, "security_token")
        assert hasattr(result, "security_token_expiration")
        assert hasattr(result, "status")
        assert hasattr(result, "created_at")
        assert hasattr(result, "updated_by")
        assert hasattr(result, "updated_at")
        assert hasattr(result, "is_deleted")
        assert hasattr(result, "deleted_by")
        assert hasattr(result, "deleted_at")

    @pytest.mark.model
    def test_get_super_admin_role(self, test_app):
        super_admin_role = RoleModel.get_super_admin_role()

        assert super_admin_role is not None

    @pytest.mark.model
    def test_get_account(self, test_app):
        account = UserAccountModel.get_account(self.individual_account_model.id)
        assert account is not None
        assert isinstance(account, UserAccountModel)

    @pytest.mark.model
    def test_get_super_admin_account(self, test_app):
        account = UserAccountModel.get_default_super_admin_account()
        assert account is not None
        assert isinstance(account, UserAccountModel)
