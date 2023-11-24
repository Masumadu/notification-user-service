from app import constants
from app.core.exceptions import AppException
from app.repositories import AccountRoleRepository, RoleRepository


class RoleController:
    def __init__(
        self,
        role_repository: RoleRepository,
        account_role_repository: AccountRoleRepository,
    ):
        self.role_repository = role_repository
        self.account_role_repository = account_role_repository

    def add_role(self, auth_user: dict, obj_data: dict):
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL

        user_id: str = auth_user.get("id")
        obj_data["created_by"] = user_id
        obj_data["updated_by"] = user_id
        result = self.role_repository.create(obj_in=obj_data)
        return result

    def view_all_roles(self):
        result = self.role_repository.index()
        return result

    def view_role(self, auth_user: dict, obj_id: str):
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL
        assert obj_id, constants.ASSERT_OBJECT_IS_NULL

        try:
            result = self.role_repository.find_by_id(obj_id)
        except AppException.NotFoundException:
            raise AppException.NotFoundException(
                error_message=constants.EXC_NOT_FOUND.format("role")
            )
        return result

    def assign_user_role(self, auth_user: dict, obj_data: dict):
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL

        user_id: str = auth_user.get("id")
        try:
            role = self.role_repository.find_by_id(obj_id=obj_data.get("role_id"))
            try:
                self.account_role_repository.update(
                    filter_params={"user_id": obj_data.get("user_id")},
                    obj_in={"role_id": obj_data.get("role_id"), "updated_by": user_id},
                )
            except AppException.NotFoundException:
                obj_data["created_by"] = user_id
                obj_data["updated_by"] = user_id
                self.account_role_repository.create(obj_in=obj_data)
            return role
        except AppException.NotFoundException:
            raise AppException.NotFoundException(error_message="role not found")
