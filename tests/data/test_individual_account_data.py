from fastapi import UploadFile
from quantum_notify_auth.constants import AccountTypeEnum


class IndividualAccountTestData:
    @property
    def existing_individual(self):
        return {
            "id": "9b0f799e-186e-494d-a2dc-9a67009fd279",
            "phone": "+233570000000",
            "email": "individual@example.com",
            "password": "String@123",
            "type": AccountTypeEnum.individual.value,
            "created_by": "20a306e2-8357-4bfa-8bbe-c8a264ce8d3d",
            "updated_by": "20a306e2-8357-4bfa-8bbe-c8a264ce8d3d",
        }

    @property
    def account_login(self):
        return {
            "phone": self.existing_individual.get("phone"),
            "password": self.existing_individual.get("password"),
        }

    @property
    def register_individual(self):
        return {
            "phone": "0500000000",
            "email": "usser@example.com",
            "password": "String@123",
            "first_name": "string",
            "last_name": "string",
        }

    @property
    def existing_profile(self):
        return {
            "user_id": self.existing_individual.get("id"),
            "first_name": "first name",
            "last_name": "last name",
            "created_by": self.existing_individual.get("id"),
            "updated_by": self.existing_individual.get("id"),
        }

    @property
    def update_profile(self):
        return {"first_name": "string", "last_name": "string"}

    def avatar(self, file, filename):
        return UploadFile(
            file=file,
            filename=filename,
            headers={"content-type": "image/jpg"},
        )
