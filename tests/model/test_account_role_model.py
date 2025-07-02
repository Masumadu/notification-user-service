import pytest

from app.models import AccountRoleModel
from tests.base_test_case import BaseTestCase, get_db_session


class TestAccountRoleModels(BaseTestCase):
    @pytest.mark.model
    def test_account_role_model(self, test_app):
        with get_db_session() as db_session:
            result = db_session.query(AccountRoleModel).get(
                self.business_admin_account_role_model.id
            )
        assert result
        assert hasattr(result, "id")
        assert hasattr(result, "user_id")
        assert hasattr(result, "role_id")
        assert hasattr(result, "role")
        assert hasattr(result, "created_at")
        assert hasattr(result, "updated_by")
        assert hasattr(result, "updated_at")
        assert hasattr(result, "is_deleted")
        assert hasattr(result, "deleted_by")
        assert hasattr(result, "deleted_at")

    @pytest.mark.model
    def test_get_account_role(self, test_app):
        account_role = AccountRoleModel.get_account_role(
            self.individual_account_model.id
        )
        assert account_role is not None
