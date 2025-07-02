import pytest

from app.models import BusinessAccountUserModel
from tests.base_test_case import BaseTestCase, get_db_session


class TestBusinessAccountUserModels(BaseTestCase):
    @pytest.mark.model
    def test_business_account_user_model(self, test_app):
        with get_db_session() as db_session:
            result = db_session.query(BusinessAccountUserModel).get(
                self.business_user_account_model.id
            )
        assert result
        assert isinstance(result, BusinessAccountUserModel)
        assert hasattr(result, "id")
        assert hasattr(result, "user_id")
        assert hasattr(result, "business_id")
        assert hasattr(result, "created_at")
        assert hasattr(result, "updated_by")
        assert hasattr(result, "updated_at")
        assert hasattr(result, "is_deleted")
        assert hasattr(result, "deleted_by")
        assert hasattr(result, "deleted_at")

    @pytest.mark.model
    def test_get_account(self, test_app):
        result = BusinessAccountUserModel.get_account(
            account_id=self.business_user_account_model.id
        )
        assert result
        assert isinstance(result, BusinessAccountUserModel)
