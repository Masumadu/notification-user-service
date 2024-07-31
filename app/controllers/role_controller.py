from quantum_notify_auth.util import AccountRoleEnum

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

    def add_role(self, user_id: dict, obj_data: dict):
        obj_data["created_by"] = user_id
        obj_data["updated_by"] = user_id
        return self.role_repository.create(obj_in=obj_data)

    def view_all_roles(self):
        return self.role_repository.index()

    def view_role(self, auth_user: dict, obj_id: str):
        return self.role_repository.find_by_id(obj_id)

    def update_user_role(self, auth_user: dict, obj_data: dict):
        user_id: str = obj_data.get("user_id")
        role = self.get_role(obj_data.get("role_id"))
        self.account_role_repository.update(
            filter_params={"user_account_id": user_id},
            obj_in={
                "role_id": obj_data.get("role_id"),
                "updated_by": auth_user.get("id"),
            },
        )
        self.user_account_repository.redis_service.delete(user_id)
        assignee = self.user_account_repository.get_by_id(user_id)
        assigner = self.user_account_repository.find_by_id(user_id)
        if role.name in [AccountRoleEnum.super_admin, AccountRoleEnum.admin]:
            self._alert_super_admins(assignee=assignee, assigner=assigner)
        return role

    def get_role(self, role_id: str):
        return self.role_repository.find_by_id(obj_id=role_id)

    def assign_role(
        self,
        auth_user: dict,
        role_id: str,
        user_account_id: str = None,
        business_user_id: str = None,
    ):
        return self.account_role_repository.create(
            obj_in={
                "user_account_id": user_account_id,
                "business_user_id": business_user_id,
                "role_id": role_id,
                "created_by": auth_user.get("id"),
                "updated_by": auth_user.get("id"),
            }
        )

    def _alert_super_admins(
        self, assignee: UserAccountModel, assigner: UserAccountModel
    ):
        super_admins = UserAccountModel.get_super_admin_accounts()
        mail_addresses = [admin.email for admin in super_admins]
        self._send_email(
            obj_data={
                "email": mail_addresses,
                "template_name": "new_super_admin.html",
                "metadata": {
                    "assignee_email": assignee.email,
                    "assigner_email": assigner.email,
                    "subject": "New Super Admin Account",
                },
            }
        )

    def _send_email(self, obj_data: dict):
        self.notify(
            EmailNotificationHandler(
                recipients=obj_data.get("email"),
                template_name=obj_data.get("template_name"),
                metadata=obj_data.get("metadata"),
            )
        )
        return None
