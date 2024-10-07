from quantum_notify_auth.util import AccountStatusEnum, AccountTypeEnum


class ProjectAccountTestData:
    @property
    def existing_project(self):
        return {
            "id": "9b0f799e-186e-494d-a2dc-9a67009fd279",
            "name": "test project",
            "description": "test project",
            "type": AccountTypeEnum.project.value,
            "is_active": False,
            "status": AccountStatusEnum.inactive.value,
            "created_by": "9b0f799e-186e-494d-a2dc-9a67009fd279",
            "updated_by": "9b0f799e-186e-494d-a2dc-9a67009fd279",
        }

    @property
    def add_project(self):
        return {"name": "new project", "description": "project description"}

    @property
    def update_project(self):
        return {"description": "new project"}
