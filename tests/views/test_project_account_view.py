import pytest

from app.api.api_v1.endpoints import project_base_url
from tests.base_test_case import BaseTestCase


class TestProjectView(BaseTestCase):
    @pytest.mark.view
    def test_get_projects(self, test_app):
        with test_app as test_client:
            response = test_client.get(f"{project_base_url}", headers=self.headers)
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_get_project(self, test_app):
        with test_app as test_client:
            response = test_client.get(
                f"{project_base_url}/{self.project_account_model.id}",
                headers=self.headers,
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_add_project(self, test_app):
        with test_app as test_client:
            response = test_client.post(
                f"{project_base_url}",
                headers=self.headers,
                json=self.project_account_test_data.add_project,
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 201
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_generate_api_key(self, test_app):
        with test_app as test_client:
            response = test_client.patch(
                f"{project_base_url}/{self.project_account_model.id}/apikey/generate",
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
                f"{project_base_url}/{self.project_account_model.id}/apikey/generate",
                headers=self.headers,
            )
            response = test_client.get(
                f"{project_base_url}/apikey/{api_key.json().get('key')}",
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
                f"{project_base_url}/{self.project_account_model.id}/apikey/generate",
                headers=self.headers,
            )
            response = test_client.patch(
                f"{project_base_url}/{self.project_account_model.id}/apikey/toggle-status",
                headers=self.headers,
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_update_project(self, test_app):
        with test_app as test_client:
            response = test_client.patch(
                f"{project_base_url}/{self.project_account_model.id}",
                headers=self.headers,
                json=self.project_account_test_data.update_project,
            )
            response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_delete_project(self, test_app):
        with test_app as test_client:
            response = test_client.delete(
                f"{project_base_url}/{self.project_account_model.id}",
                headers=self.headers,
            )
        assert response.status_code == 204
