from fastapi import UploadFile

from app.enums import AccountTypeEnum


class UserAccountTestData:
    @property
    def existing_individual(self):
        return {
            "id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "phone": "+233570000000",
            "email": "user@example.com",
            "password": "String@123",
            "type": AccountTypeEnum.individual,
        }

    @property
    def admin_acc(self):
        return {
            "id": "2fa85f64-5717-4562-b3fc-2c963f66afa6",
            "phone": "+233570001000",
            "email": "admin1@example.com",
            "password": "String@123",
            "type": AccountTypeEnum.admin,
        }

    @property
    def existing_business(self):
        return {
            "id": "80930778-fa3f-45d9-843e-222786455291",
            "phone": "0249000000",
            "email": "user1@example.com",
            "password": "String@123",
            "type": AccountTypeEnum.business,
        }

    @property
    def existing_individual_profile(self):
        return {
            "user_id": self.existing_individual.get("id"),
            "first_name": "first name",
            "last_name": "last name",
            "created_by": self.existing_individual.get("id"),
            "updated_by": self.existing_individual.get("id"),
        }

    @property
    def existing_business_profile(self):
        return {
            "user_id": self.existing_business.get("id"),
            "bus_name": "testing",
            "created_by": self.existing_individual.get("id"),
            "updated_by": self.existing_individual.get("id"),
        }

    @property
    def account_without_role(self):
        return {
            "id": "4fa85f64-5717-4562-b3fc-2c963f66afa3",
            "phone": "0249000400",
            "email": "user2@example.com",
            "password": "String@123",
            "type": AccountTypeEnum.individual,
        }

    @property
    def admin_account(self):
        return {
            "id": "3fa85f64-5717-4562-b3fc-2c963f66afa3",
            "first_name": "string",
            "last_name": "string",
            "other_phone": "0249000001",
            "other_email": "admin@example.com",
            "user_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
        }

    @property
    def existing_admin(self):
        return {
            "username": "string1",
            "id": "3fa85f64-5717-4562-b3fc-2c963f66afa2",
            "phone": "0249000001",
            "email": "admin@example.com",
            "password": "String@12345",
            "type": AccountTypeEnum.admin,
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
    def register_business(self):
        return {
            "phone": "0500000000",
            "email": "usser@example.com",
            "password": "String@123",
            "bus_name": "string",
        }

    @property
    def register_admin(self):
        return {
            "username": "admin",
            "phone": "0500000000",
            "email": "usser@example.com",
            "password": "String@123",
            "first_name": "string",
            "last_name": "string",
        }

    @property
    def login_admin(self):
        return {
            "username": "string1",
            "password": "String@12345",
        }

    @property
    def user_login(self):
        return {
            "phone": self.existing_individual.get("phone"),
            "password": self.existing_individual.get("password"),
        }

    @property
    def non_existing_user_login(self):
        return {"phone": "string5363", "password": "123"}

    @property
    def update_individual_profile(self):
        return {"first_name": "string", "last_name": "string"}

    @property
    def update_business_profile(self):
        return {"bus_name": "string", "bus_category": "string"}

    def profile_avatar(self, file, filename):
        return UploadFile(
            file=file,
            filename=filename,
            headers={"content-type": "image/jpg"},
        )
