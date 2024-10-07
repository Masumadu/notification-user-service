from quantum_notify_auth.util import AccountStatusEnum, AccountTypeEnum


class SystemAccountTestData:
    @property
    def existing_system(self):
        return {
            "id": "9b0f799e-186e-494d-a2dc-9a67009fd279",
            "name": "test syste",
            "description": "test system",
            "type": AccountTypeEnum.system.value,
            "is_active": True,
            "status": AccountStatusEnum.inactive.value,
            "created_by": "9b0f799e-186e-494d-a2dc-9a67009fd279",
            "updated_by": "9b0f799e-186e-494d-a2dc-9a67009fd279",
        }

    @property
    def add_system(self):
        return {"name": "new system", "description": "system description"}

    @property
    def update_system(self):
        return {"description": "new description"}
