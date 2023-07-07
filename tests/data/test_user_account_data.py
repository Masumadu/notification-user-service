from app.enums import AccountTypeEnum


class UserAccountTestData:
    @property
    def existing_user1(self):
        return {
            "phone": "string",
            "email": "user@example.com",
            "hash_password": "string",
            "type": AccountTypeEnum.individual,
        }

    @property
    def existing_user2(self):
        return {
            "phone": "string123456",
            "email": "user1@example.com",
            "hash_password": "string",
            "type": AccountTypeEnum.business,
        }

    @property
    def register_user(self):
        return {"phone": "strsing", "email": "usser@example.com", "password": "string"}

    @property
    def user_login(self):
        return {"phone": "string", "password": "string"}

    @property
    def auth_user(self):
        return {"id": "5f9af1d3-8c0d-436a-8331-5d9e87d64e51"}

    @property
    def non_existing_user_login(self):
        return {"phone": "string5363", "password": "string344"}

    @property
    def setup_individual_profile(self):
        return {
            "first_name": "string",
            "last_name": "string",
            "date_of_birth": "2023-07-05T14:45:40.121Z",
            "address": {},
        }

    @property
    def setup_business_profile(self):
        return {
            "bus_name": "string",
            "bus_phone": "string",
            "bus_email": "user@example.com",
            "bus_category": "string",
            "bus_address": {},
            "bus_cert": "string",
        }

    @property
    def refresh_access_token(self):
        return {
            "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c",
            "id": "5f9af1d3-8c0d-436a-8331-5d9e87d64e51",
        }
