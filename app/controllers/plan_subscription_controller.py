from datetime import datetime, timedelta

from fastapi_pagination import Params
from fastapi_pagination.ext.sqlalchemy import paginate

from app import constants
from app.core.exceptions import AppException
from app.enums import PlanTypeEnum
from app.repositories import PlanSubscriptionRepository


class PlanSubscriptionController:
    def __init__(self, plan_subscription_repository: PlanSubscriptionRepository):
        self.plan_subscription_repository = plan_subscription_repository

    def get_all_plan_subscriptions(
        self, query_params: dict, page_params: Params
    ) -> paginate:
        search_keyword = query_params.pop("search", None)
        sort_order = query_params.pop("sort_order", None)
        sort_by = query_params.pop("order_by", None)
        result = self.plan_subscription_repository.search_filter_sort(
            search=search_keyword,
            filter_params=query_params,
            sort_column=sort_by,
            sort_order=sort_order,
            paginate_data=True,
            page_params=page_params,
        )
        return result

    def get_plan_subscription(self, auth_user: dict, obj_id: str):
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL
        assert obj_id, constants.ASSERT_OBJECT_IS_NULL

        return self.plan_subscription_repository.find_all(
            filter_param={"user_id": obj_id}
        )

    def subscribe(self, auth_user: dict, obj_data: dict):
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL

        user_id: str = auth_user.get("id")
        try:
            self.plan_subscription_repository.find(
                filter_param={
                    "user_id": user_id,
                    "plan_type": obj_data.get("plan_type"),
                    "service": obj_data.get("service"),
                    "is_active": True,
                }
            )
            raise AppException.BadRequestException(
                error_message="plan subscription exists"
            )
        except AppException.NotFoundException:
            return self.plan_subscription_repository.create(
                obj_in={
                    "user_id": user_id,
                    "plan_id": obj_data.get("plan_id"),
                    "plan_type": obj_data.get("plan_type"),
                    "service": obj_data.get("service"),
                    "is_active": True,
                    "expiration_date": self._plan_expiration(
                        plan_type=obj_data.get("plan_type")
                    ),
                    "created_by": user_id,
                    "updated_by": user_id,
                }
            )

    # noinspection PyMethodMayBeStatic
    def _plan_expiration(self, plan_type: str):
        if plan_type == PlanTypeEnum.daily.value:
            expiration = datetime.utcnow() + timedelta(days=1)
        elif plan_type == PlanTypeEnum.monthly.value:
            expiration = datetime.utcnow() + timedelta(days=30)
        else:
            expiration = datetime.utcnow() + timedelta(days=365)
        return expiration

    def unsubscribe(self, auth_user: dict, subscription_id: str):
        assert subscription_id, constants.ASSERT_OBJECT_IS_NULL
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL

        result = self.plan_subscription_repository.update_by_id(
            obj_id=subscription_id,
            obj_in={"is_active": False, "updated_by": auth_user.get("id")},
        )
        return result
