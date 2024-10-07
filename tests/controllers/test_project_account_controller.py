import uuid

import pytest
from fastapi_pagination import Page, Params

from app.core.exceptions import AppException
from app.models import ProjectAccountModel
from tests.base_test_case import BaseTestCase


class TestProjectAccountController(BaseTestCase):
    @pytest.mark.controller
    def test_get_all_projects(self, test_app):
        result = self.project_account_controller.get_projects(page_params=Params())

        assert result
        assert isinstance(result, Page)
        assert isinstance(result.items, list)
        assert all([isinstance(obj, ProjectAccountModel) for obj in result.items])

    @pytest.mark.controller
    def test_get_project(self, test_app):
        result = self.project_account_controller.get_project(
            obj_id=str(self.project_account_model.id),
        )
        assert result
        assert isinstance(result, ProjectAccountModel)

    @pytest.mark.controller
    def test_get_project_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.project_account_controller.get_project(obj_id=str(uuid.uuid4()))
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_add_project(self, test_app):
        result = self.project_account_controller.add_project(
            auth_user=self.mock_decode_token(str(self.individual_account_model.id)),
            obj_data=self.project_account_test_data.add_project,
        )
        assert result
        assert isinstance(result, ProjectAccountModel)

    @pytest.mark.controller
    def test_update_project(self, test_app):
        result = self.project_account_controller.update_project(
            auth_user=self.mock_decode_token(str(self.individual_account_model.id)),
            obj_data=self.project_account_test_data.update_project,
            obj_id=str(self.project_account_model.id),
        )
        assert result
        assert isinstance(result, ProjectAccountModel)

    @pytest.mark.controller
    def test_update_project_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.project_account_controller.update_project(
                auth_user=self.mock_decode_token(
                    str(self.business_user_account_model.id)
                ),
                obj_data=self.project_account_test_data.update_project,
                obj_id=str(uuid.uuid4()),
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_generate_api_key(self, test_app):
        result = self.project_account_controller.generate_api_key(
            obj_id=self.project_account_model.id
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_get_project_by_apikey(self, test_app):
        response = self.project_account_controller.generate_api_key(
            obj_id=self.project_account_model.id
        )
        result = self.project_account_controller.get_project_by_api_key(
            api_key=response.get("key")
        )
        assert result
        assert isinstance(result, ProjectAccountModel)

    @pytest.mark.controller
    def test_get_project_by_apikey_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.project_account_controller.get_project_by_api_key(
                api_key="-Y-cU0FkQbx9SkWhcpSX6GKL8EvvwszrEc0SXXdHghk"
            )
        assert exception.value.status_code == 404

    @pytest.mark.cd
    def test_toggle_api_key_status(self, test_app):
        self.project_account_controller.generate_api_key(
            obj_id=self.project_account_model.id
        )
        result = self.project_account_controller.toggle_api_key_status(
            obj_id=self.project_account_model.id
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_toggle_api_key_status_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.project_account_controller.toggle_api_key_status(
                obj_id=str(uuid.uuid4())
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_delete_project(self, test_app):
        result = self.project_account_controller.delete_project(
            obj_id=str(self.project_account_model.id)
        )
        assert result is None

    @pytest.mark.controller
    def test_deactivate_account_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.project_account_controller.delete_project(obj_id=str(uuid.uuid4()))
        assert exception.value.status_code == 404
