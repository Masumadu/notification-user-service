import pytest

from app.api.api_v1.endpoints.role_view import role_base_url
from tests.base_test_case import BaseTestCase


class TestRoleView(BaseTestCase):
    @pytest.mark.view
    def test_add_role(self, test_app, mocker):
        self.jwt_decode = mocker.patch(
            "app.utils.auth.jwt.decode",
            return_value=self.mock_decode_token(self.admin_account_model.id),
        )
        response = test_app.post(
            f"{role_base_url}",
            headers=self.headers,
            json={"name": "admin", "description": "user1"},
        )
        response_data = response.json()
        print(response_data)
        assert response_data
        assert response.status_code == 201

    @pytest.mark.view
    def test_view_role(self, test_app, mocker):
        self.jwt_decode = mocker.patch(
            "app.utils.auth.jwt.decode",
            return_value=self.mock_decode_token(self.admin_account_model.id),
        )
        response = test_app.get(
            f"{role_base_url}/{self.account_role_model.role_id}", headers=self.headers
        )
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        print(response)
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_assign_user_role(self, test_app, mocker):
        self.jwt_decode = mocker.patch(
            "app.utils.auth.jwt.decode",
            return_value=self.mock_decode_token(self.admin_account_model.id),
        )
        response = test_app.post(
            f"{role_base_url}/users",
            headers=self.headers,
            json={
                "user_id": "4fa85f64-5717-4562-b3fc-2c963f66afa3",
                "role_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            },
        )
        response_data = response.json()
        assert response
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_view_all_roles(self, test_app, mocker):
        self.jwt_decode = mocker.patch(
            "app.utils.auth.jwt.decode",
            return_value=self.mock_decode_token(self.admin_account_model.id),
        )
        response = test_app.get(f"{role_base_url}", headers=self.headers)
        response_data = response.json()
        assert response
        print(response_data)
        assert response.status_code == 200
        assert isinstance(response_data, list)
