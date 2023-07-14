from app.enums import AccountTypeEnum


class UserAccountTestData:
    @property
    def existing_individual(self):
        return {
            "phone": "+233570000000",
            "email": "user@example.com",
            "password": "1234",
            "type": AccountTypeEnum.individual,
        }

    @property
    def existing_business(self):
        return {
            "phone": "0249000000",
            "email": "user1@example.com",
            "password": "1234",
            "type": AccountTypeEnum.business,
        }

    @property
    def register_user(self):
        return {
            "phone": "0500000000",
            "email": "usser@example.com",
            "password": "1234",
        }

    @property
    def user_login(self):
        return {
            "phone": self.existing_individual.get("phone"),
            "password": self.existing_individual.get("password"),
        }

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
            "bus_phone": "0245000000",
            "bus_email": "user@example.com",
            "bus_category": "string",
            "bus_address": {},
            "bus_cert": "string",
        }
