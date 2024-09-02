from .test_admin_account_data import AdminAccountTestData
from .test_business_account_data import BusinessAccountTestData
from .test_individual_account_data import IndividualAccountTestData
from .test_role_data import RoleTestData


class AccountRoleTestData(
    IndividualAccountTestData,
    RoleTestData,
    AdminAccountTestData,
    BusinessAccountTestData,
):
    @property
    def existing_individual_account_role(self):
        return {
            "id": "3fa85f64-5717-4562-b3fc-2c963f66afa1",
            "user_account_id": self.existing_individual.get("id"),
            "role_id": self.existing_user_role.get("id"),
            "created_by": "3fa85f64-5717-4562-b3fc-2c963f66afa7",
            "created_at": "2023-07-19T13:42:55.550Z",
            "updated_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "updated_at": "2023-07-19T13:42:55.550Z",
        }

    @property
    def existing_super_admin_account_role(self):
        return {
            "id": "3fa85f64-5717-4562-b3fc-2c963f66afa4",
            "user_account_id": self.existing_super_admin.get("id"),
            "role_id": self.existing_super_admin_role.get("id"),
            "created_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "created_at": "2023-07-19T13:42:55.550Z",
            "updated_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "updated_at": "2023-07-19T13:42:55.550Z",
        }

    @property
    def existing_business_user_account_role(self):
        return {
            "id": "3fa85f64-5717-4562-b3fc-2c963f88afa3",
            "business_user_id": self.existing_business_user.get("id"),
            "role_id": self.existing_user_role.get("id"),
            "created_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "created_at": "2023-07-19T13:42:55.550Z",
            "updated_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "updated_at": "2023-07-19T13:42:55.550Z",
        }

    @property
    def existing_business_admin_account_role(self):
        return {
            "id": "3fa85f64-5717-7762-b3fc-2c963f88afa3",
            "user_account_id": self.existing_business_admin.get("id"),
            "role_id": self.existing_admin_role.get("id"),
            "created_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "created_at": "2023-07-19T13:42:55.550Z",
            "updated_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "updated_at": "2023-07-19T13:42:55.550Z",
        }
