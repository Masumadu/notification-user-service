from fastapi_pagination.ext.sqlalchemy import paginate

from app import constants
from app.core.exceptions import AppException
from app.repositories import PlanSubscriptionRepository
from app.utils import Params


class PlanSubscriptionController:
    def __init__(self, plan_subscription_repository: PlanSubscriptionRepository):
        self.plan_subscription_repository = plan_subscription_repository

    def activate_plan_subscription(self, auth_user: dict, obj_data: dict):
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL

        user_id: str = auth_user.get("id")
        obj_data["is_active"] = True
        obj_data["user_id"] = user_id
        obj_data["created_by"] = user_id
        obj_data["updated_by"] = user_id
        result = self.plan_subscription_repository.create(obj_in=obj_data)
        return result

    def get_all_plan_subscriptions(self, page_params: Params) -> paginate:
        result = self.plan_subscription_repository.pagination(page_params=page_params)
        return result

    def get_plan_subscription(self, auth_user: dict, obj_id: str):
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL
        assert obj_id, constants.ASSERT_OBJECT_IS_NULL

        try:
            result = self.plan_subscription_repository.find_by_id(obj_id)
        except AppException.NotFoundException:
            raise AppException.NotFoundException(
                error_message=constants.EXC_NOT_FOUND.format("plan_subscription")
            )
        return result
