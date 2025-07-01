from quantum_notify_auth.constants import AccountRoleEnum


class RoleTestData:
    @property
    def existing_user_role(self):
        return {
            "id": "5b187010-ccb8-4e97-9875-b11caf9f401f",
            "name": AccountRoleEnum.user.value,
            "description": "string",
            "created_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "created_at": "2023-07-19T13:42:55.550Z",
            "updated_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "updated_at": "2023-07-19T13:42:55.550Z",
            "is_deleted": True,
            "deleted_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "deleted_at": "2023-07-19T13:42:55.550Z",
        }

    @property
    def existing_super_admin_role(self):
        return {
            "id": "7be04229-cbf9-4b92-8f88-5f3e2027ad64",
            "name": AccountRoleEnum.super_admin.value,
            "description": "string",
            "created_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "created_at": "2023-07-19T13:42:55.550Z",
            "updated_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "updated_at": "2023-07-19T13:42:55.550Z",
            "is_deleted": True,
            "deleted_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "deleted_at": "2023-07-19T13:42:55.550Z",
        }

    @property
    def existing_admin_role(self):
        return {
            "id": "7be04229-cbf9-4b92-8f88-5f3e2027ad69",
            "name": AccountRoleEnum.admin.value,
            "description": "string",
            "created_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "created_at": "2023-07-19T13:42:55.550Z",
            "updated_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "updated_at": "2023-07-19T13:42:55.550Z",
            "is_deleted": True,
            "deleted_by": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "deleted_at": "2023-07-19T13:42:55.550Z",
        }

    @property
    def add_role(self):
        return {"name": "new role", "description": "string"}
