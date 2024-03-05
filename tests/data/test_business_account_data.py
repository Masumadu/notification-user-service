from fastapi import UploadFile

from app.enums import AccountTypeEnum


class BusinessAccountTestData:
    @property
    def existing_business(self):
        return {
            "id": "d94f704a-83b2-4a63-b11e-4e7ddd472f0a",
            "legal_name": "string",
            "office_address": "string",
            "postal_address": "string",
            "head_office_address": "string",
            "telephone_numbers": [
                "0245670080"
            ],
            "country_of_head_office": "string",
            "email_addresses": [
                "user@example.com"
            ],
            "director_names": [
                "string"
            ],
            "contact_person": {
                "first_name": "string",
                "last_name": "string",
                "email": "user@example.com",
                "phone": "0246789900",
                "title": "string"
            },
            "business_nature": "string",
            "regulatory_bodies": [
                "string"
            ]
        }

    @property
    def existing_business_admin(self):
        return {
            "id": "3ba4ab1c-59c2-4544-9bed-d8e254001ad4",
            "phone": "+233246989709",
            "email": "admin@example.com",
            "password": "P@$$w0rd",
            "type": AccountTypeEnum.business,
        }

    @property
    def existing_business_user(self):
        return {
            "id": "fbb59276-24e2-4704-86d1-2764d7bce6f0",
            "business_id": self.existing_business.get("id"),
            "phone": "+233245678900",
            "email": "sampleemail@example.com",
            "password": "P@$$w0rd",
            "type": AccountTypeEnum.business,
        }

    @property
    def register_business(self):
        return {
            "legal_name": "new name",
            "office_address": "string",
            "postal_address": "string",
            "head_office_address": "string",
            "telephone_numbers": [
                "0245670080"
            ],
            "country_of_head_office": "string",
            "email_addresses": [
                "user@example.com"
            ],
            "director_names": [
                "string"
            ],
            "contact_person": {
                "first_name": "string",
                "last_name": "string",
                "email": "user@example.com",
                "phone": "0246789900",
                "title": "string"
            },
            "business_nature": "string",
            "regulatory_bodies": [
                "string"
            ]
        }

    @property
    def register_admin_account(self):
        return {
            "business_id": self.existing_business.get("id"),
            "email": "user@example.com",
            "phone": "0245678900",
            "password": "P@$$w0rd"
        }

    @property
    def register_user_account(self):
        return {
            "business_id": self.existing_business.get("id"),
            "email": "user@example.com",
            "phone": "0546578900",
            "password": "P@$$w0rd"
        }

    def avatar(self, file, filename):
        return UploadFile(
            file=file,
            filename=filename,
            headers={"content-type": "image/jpg"},
        )

    @property
    def account_login(self):
        return {
            "email": self.existing_business_admin.get("email"),
            "password": self.existing_business_admin.get("password"),
        }

    @property
    def reset_temporal_password(self):
        return {
            "email": self.existing_business_admin.get("email"),
            "temporal_password": self.existing_business_admin.get("password"),
            "new_password": "N3wp@$$w0rd"
        }
#
#     @property
#     def register_business(self):
#         return {
#             "phone": "0500000000",
#             "email": "usser@example.com",
#             "password": "String@123",
#             "bus_name": "string",
#         }
#
#     @property
#     def register_admin(self):
#         return {
#             "username": "admin",
#             "phone": "0500000000",
#             "email": "usser@example.com",
#             "password": "String@123",
#             "first_name": "string",
#             "last_name": "string",
#         }
#
#     @property
#     def login_admin(self):
#         return {
#             "username": "string1",
#             "password": "String@12345",
#         }
#
#     @property
#     def user_login(self):
#         return {
#             "phone": self.existing_individual.get("phone"),
#             "password": self.existing_individual.get("password"),
#         }
#
#     @property
#     def non_existing_user_login(self):
#         return {"phone": "string5363", "password": "123"}
#
#     @property
#     def update_individual_profile(self):
#         return {"first_name": "string", "last_name": "string"}
#
#     @property
#     def update_business_profile(self):
#         return {"bus_name": "string", "bus_category": "string"}
#
#     def profile_avatar(self, file, filename):
#         return UploadFile(
#             file=file,
#             filename=filename,
#             headers={"content-type": "image/jpg"},
#         )
