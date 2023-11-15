import uuid

import pinject
from fastapi import APIRouter, Depends, status

from app.controllers import PlanSubscriptionController
from app.enums import AccountRoleEnum
from app.repositories import PlanSubscriptionRepository
from app.schema import CreatePlanSubscriptionSchema, PlanSubscriptionSchema
from app.utils import KeycloakJwtAuthentication, Page, Params

plan_subscription_router = APIRouter()
plan_subscription_base_url = "/user/api/v1/users/plan/subscription"

obj_graph = pinject.new_object_graph(
    modules=None,
    classes=[PlanSubscriptionController, PlanSubscriptionRepository],
)
plan_subscription_controller: PlanSubscriptionController = obj_graph.provide(
    PlanSubscriptionController
)


@plan_subscription_router.get("", response_model=Page[PlanSubscriptionSchema])
def get_all_plan_subscriptions(
    pagination: Params = Depends(),  # noqa
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.user.value])
    ),
):
    result = plan_subscription_controller.get_all_plan_subscriptions(
        page_params=pagination
    )
    return result


@plan_subscription_router.get("/{id}", response_model=PlanSubscriptionSchema)
def get_plan_subscription(
    id: uuid.UUID,
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.user.value])
    ),
):
    result = plan_subscription_controller.get_plan_subscription(
        auth_user=current_user, obj_id=str(id)
    )
    return result


@plan_subscription_router.post(
    "",
    response_model=PlanSubscriptionSchema,
    status_code=status.HTTP_201_CREATED,
)
def activate_plan_subscription(
    payload: CreatePlanSubscriptionSchema,
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.user.value])
    ),
):
    result = plan_subscription_controller.activate_plan_subscription(
        auth_user=current_user, obj_data=payload.dict()
    )
    return result
