from .test_role_data import RoleTestData
from .test_user_account_data import UserAccountTestData


class AccountRoleTestData(UserAccountTestData, RoleTestData):
    @property
    def existing_account_role(self):
        return {
            "id": "3fa85f64-5717-4562-b3fc-2c963f66afa1",
            "user_id": self.existing_individual.get("id"),
            "role_id": self.existing_role.get("id"),
            "created_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "created_at": "2023-07-19T13:42:55.550Z",
            "updated_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "updated_at": "2023-07-19T13:42:55.550Z",
        }

    @property
    def new_account_role(self):
        return {
            "id": "3fa85f64-5717-4562-b3fc-2c963f66afa9",
            "user_id": self.existing_business.get("id"),
            "role_id": self.existing_role.get("id"),
            "created_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "created_at": "2023-07-19T13:42:55.550Z",
            "updated_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "updated_at": "2023-07-19T13:42:55.550Z",
        }

    @property
    def existing_admin_role(self):
        return {
            "id": "3fa85f64-5717-4562-b3fc-2c963f66afa4",
            "user_id": self.existing_admin.get("id"),
            "role_id": self.existing_role_admin.get("id"),
            "created_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "created_at": "2023-07-19T13:42:55.550Z",
            "updated_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "updated_at": "2023-07-19T13:42:55.550Z",
        }

    @property
    def new_acc(self):
        return {
            "id": "8fa85f64-5717-4562-b3fc-2c963f66afa4",
            "user_id": self.account_without_role.get("id"),
            "role_id": self.existing_role_admin.get("id"),
            "created_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "created_at": "2023-07-19T13:42:55.550Z",
            "updated_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "updated_at": "2023-07-19T13:42:55.550Z",
        }

    @property
    def role_acc(self):
        return {
            "id": "8fa85f64-5717-4562-b3fc-2c963f66afa3",
            "user_id": "8fa85f64-5717-4562-b3fc-2c963f66afa3",
            "role_id": "8fa85f64-5717-4562-b3fc-2c963f66afa3",
            "created_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "created_at": "2023-07-19T13:42:55.550Z",
            "updated_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "updated_at": "2023-07-19T13:42:55.550Z",
        }
