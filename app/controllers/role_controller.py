from app import constants
from app.core.exceptions import AppException
from app.core.notifications import Notifier
from app.models import UserAccountModel
from app.notifications import EmailNotificationHandler
from app.repositories import AccountRoleRepository, RoleRepository, UserAccountRepository


class RoleController(Notifier):
    def __init__(
        self,
        role_repository: RoleRepository,
        account_role_repository: AccountRoleRepository,
        user_account_repository: UserAccountRepository,
    ):
        self.role_repository = role_repository
        self.account_role_repository = account_role_repository
        self.user_account_repository = user_account_repository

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
            raise AppException.NotFoundException(error_message="role does not exist")
        return result

    def assign_user_role(self, auth_user: dict, obj_data: dict):
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL

        user_id: str = auth_user.get("id")
        role = self._get_role(obj_data.get("role_id"))
        try:
            self.account_role_repository.update(
                filter_params={"user_account_id": obj_data.get("user_id")},
                obj_in={"role_id": obj_data.get("role_id"), "updated_by": user_id},
            )
            self.user_account_repository.redis_service.delete(
                str(obj_data.get("user_id"))
            )
            assignee = self.user_account_repository.get_by_id(
                str(obj_data.get("user_id"))
            )
            assigner = self.user_account_repository.find_by_id(user_id)
            self._alert_super_admins(assignee=assignee, assigner=assigner)
            return role
        except AppException.NotFoundException:
            raise AppException.NotFoundException(error_message="user does not exist")

    def _get_role(self, role_id: str):
        try:
            return self.role_repository.find_by_id(obj_id=role_id)
        except AppException.NotFoundException:
            raise AppException.NotFoundException(error_message="role does not exist")

    def _alert_super_admins(
        self, assignee: UserAccountModel, assigner: UserAccountModel
    ):
        super_admins = UserAccountModel.get_super_admin_accounts()
        for admin in super_admins:
            self._send_email(
                obj_data={
                    "email": admin.email,
                    "template_name": "super_admin_account.html",
                    "metadata": {
                        "email": admin.email,
                        "assignee_email": assignee.email,
                        "assigner_email": assigner.email,
                        "subject": "New Super Admin Account",
                    },
                }
            )

    def _send_email(self, obj_data: dict):
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT

        self.notify(
            EmailNotificationHandler(
                recipients=[obj_data.get("email")],
                template_name=obj_data.get("template_name"),
                plain_text=None,
                metadata=obj_data.get("metadata"),
            )
        )
        return None
