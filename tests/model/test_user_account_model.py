import pytest

from app.models import UserAccountModel
from tests.base_test_case import BaseTestCase, get_db_session


class TestUserAccountModels(BaseTestCase):
    @pytest.mark.model
    def test_user_model(self, test_app):
        with get_db_session() as db_session:
            result = db_session.query(UserAccountModel).get(self.user_account_model.id)
        assert result
        assert hasattr(result, "id")
        assert hasattr(result, "phone")
