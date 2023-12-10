import pytest

from app.api.api_v1.endpoints.role_view import role_base_url
from tests.base_test_case import BaseTestCase


class TestRoleView(BaseTestCase):
    @pytest.mark.view
    def test_view_role(self, test_app, mocker):
        with test_app as test_client:
            self.jwt_decode = mocker.patch(
                "app.utils.auth.jwt.decode",
                return_value=self.mock_decode_token(self.admin_account_model.id),
            )
            response = test_client.get(
                f"{role_base_url}/{self.account_role_model.role_id}",
                headers=self.headers,
            )
            response_data = response.json()
            assert response_data
            assert response.status_code == 200
            assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_assign_user_role(self, test_app, mocker):
        with test_app as test_client:
            self.jwt_decode = mocker.patch(
                "app.utils.auth.jwt.decode",
                return_value=self.mock_decode_token(self.admin_account_model.id),
            )
            response = test_client.post(
                f"{role_base_url}/users",
                headers=self.headers,
                json={
                    "user_id": str(self.individual_account_model.id),
                    "role_id": str(self.role_admin_model.id),
                },
            )
            response_data = response.json()
            assert response
            assert response.status_code == 200
            assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_view_all_roles(self, test_app, mocker):
        with test_app as test_client:
            self.jwt_decode = mocker.patch(
                "app.utils.auth.jwt.decode",
                return_value=self.mock_decode_token(self.admin_account_model.id),
            )
            response = test_client.get(f"{role_base_url}", headers=self.headers)
            response_data = response.json()
            assert response
            assert response.status_code == 200
            assert isinstance(response_data, list)
