import pytest

from app.api.api_v1.endpoints.role_view import role_base_url
from tests.base_test_case import BaseTestCase


class TestRoleView(BaseTestCase):
    @pytest.mark.view
    def test_view_role(self, test_app):
        with test_app as test_client:
            response = test_client.get(
                f"{role_base_url}/{self.super_admin_role_model.id}",
                headers=self.headers,
            )
            response_data = response.json()
            assert response_data
            assert response.status_code == 200
            assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_assign_user_role(self, test_app):
        with test_app as test_client:
            response = test_client.patch(
                f"{role_base_url}/assign",
                headers=self.headers,
                json={
                    "user_id": str(self.individual_account_model.id),
                    "role_id": str(self.admin_role_model.id),
                },
            )
            response_data = response.json()
            assert response
            assert response.status_code == 200
            assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_view_all_roles(self, test_app):
        with test_app as test_client:
            response = test_client.get(f"{role_base_url}", headers=self.headers)
            response_data = response.json()
            assert response
            assert response.status_code == 200
            assert isinstance(response_data, list)
