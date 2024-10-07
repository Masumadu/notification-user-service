import pytest

from app.api.api_v1.endpoints import system_base_url
from tests.base_test_case import BaseTestCase


class TestSystemAccountView(BaseTestCase):
    @pytest.mark.view
    def test_get_systems(self, test_app):
        with test_app as test_client:
            response = test_client.get(f"{system_base_url}", headers=self.headers)
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_get_system(self, test_app):
        with test_app as test_client:
            response = test_client.get(
                f"{system_base_url}/{self.system_account_model.id}",
                headers=self.headers,
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_add_system(self, test_app):
        with test_app as test_client:
            response = test_client.post(
                f"{system_base_url}",
                headers=self.headers,
                json=self.system_account_test_data.add_system,
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 201
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_generate_api_key(self, test_app):
        with test_app as test_client:
            response = test_client.patch(
                f"{system_base_url}/{self.system_account_model.id}/apikey/generate",
                headers=self.headers,
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_get_account_by_apikey(self, test_app):
        with test_app as test_client:
            api_key = test_app.patch(
                f"{system_base_url}/{self.system_account_model.id}/apikey/generate",
                headers=self.headers,
            )
            response = test_client.get(
                f"{system_base_url}/apikey/{api_key.json().get('key')}",
                headers=self.headers,
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_toggle_api_key_status(self, test_app):
        with test_app as test_client:
            test_client.patch(
                f"{system_base_url}/{self.system_account_model.id}/apikey/generate",
                headers=self.headers,
            )
            response = test_client.patch(
                f"{system_base_url}/{self.system_account_model.id}/apikey/toggle-status",
                headers=self.headers,
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_update_system(self, test_app):
        with test_app as test_client:
            response = test_client.patch(
                f"{system_base_url}/{self.system_account_model.id}",
                headers=self.headers,
                json=self.system_account_test_data.update_system,
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_delete_system(self, test_app):
        with test_app as test_client:
            response = test_client.delete(
                f"{system_base_url}/{self.system_account_model.id}", headers=self.headers
            )
        assert response.status_code == 204
