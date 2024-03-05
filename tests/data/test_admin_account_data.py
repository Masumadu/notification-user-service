from fastapi import UploadFile
import uuid
from app.enums import AccountTypeEnum, AccountRoleEnum


class AdminAccountTestData:
    @property
    def existing_super_admin(self):
        return {
            "username": "super_admin",
            "id": "20a306e2-8357-4bfa-8bbe-c8a264ce8d3d",
            "phone": "+233249000001",
            "email": "superadmin@example.com",
            "password": "String@12345",
            "type": AccountTypeEnum.admin,
            "is_default": True
        }

    @property
    def register_admin(self):
        return {
            "username": "admin",
            "id": "c60eca6b-4da5-4951-98d0-0efbea8f4395",
            "phone": "+233249000098",
            "email": "admins@example.com",
            "password": "String@12345",
            "type": AccountTypeEnum.admin.value,
            "first_name": "admin",
            "last_name": "admin",
        }

    @property
    def login_admin(self):
        return {
            "username": self.existing_super_admin.get("username"),
            "password": self.existing_super_admin.get("password")
        }

    @property
    def update_admin(self):
        return {
            "first_name": "string",
            "last_name": "string",
            "other_phone": "0249000001",
            "other_email": "admin@example.com",
            "user_id": self.existing_super_admin.get("id"),
        }
