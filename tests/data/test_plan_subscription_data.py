from tests.data.test_user_account_data import UserAccountTestData


class PlanSubscriptionTestData(UserAccountTestData):
    @property
    def existing_plan_subscription_test_data(self):
        return {
            "id": "3fa85f64-5717-4562-b3fc-2c963f66afa1",
            "user_id": self.existing_individual.get("id"),
            "sms_plan_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "email_plan_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "push_plan_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "is_daily": False,
            "is_monthly": False,
            "is_yearly": False,
            "is_active": True,
            "effective_date": "2023-08-25T12:00:11.093338+00:00",
            "expiration_date": "2023-08-25T12:00:11.093338+00:00",
            "created_by": "80930778-fa3f-45d9-843e-222786455291",
            "created_at": "2023-08-25T12:00:11.093338+00:00",
            "updated_by": "80930778-fa3f-45d9-843e-222786455291",
            "updated_at": "2023-08-25T12:00:11.093338+00:00",
        }

    @property
    def create_plan_subscription_test_data(self):
        return {
            "sms_plan_id": "3fa85f64-5717-4562-b3fc-2c963f66afa3",
            "email_plan_id": "3fa85f64-5717-4562-b3fc-2c963f66afa4",
            "push_plan_id": "3fa85f64-5717-4562-b3fc-2c963f66afa5",
        }
