import uuid
from typing import List

import pinject
from fastapi import APIRouter, Depends, status
from fastapi_pagination import Page, Params

from app.controllers import PlanSubscriptionController
from app.enums import AccountRoleEnum
from app.repositories import PlanSubscriptionRepository
from app.schema import (
    CreatePlanSubscriptionSchema,
    PlanSubscriptionQuerySchema,
    PlanSubscriptionSchema,
)
from app.utils import KeycloakJwtAuthentication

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
    query_params: PlanSubscriptionQuerySchema = Depends(),  # noqa
    pagination: Params = Depends(),  # noqa
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.user.value])
    ),
):
    result = plan_subscription_controller.get_all_plan_subscriptions(
        page_params=pagination, query_params=query_params.dict()
    )
    return result


@plan_subscription_router.get("/{user_id}", response_model=List[PlanSubscriptionSchema])
def get_user_plan_subscription(
    user_id: uuid.UUID,
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.user.value])
    ),
):
    result = plan_subscription_controller.get_plan_subscription(
        auth_user=current_user, obj_id=str(user_id)
    )
    return result


@plan_subscription_router.post(
    "/subscribe",
    response_model=PlanSubscriptionSchema,
    status_code=status.HTTP_201_CREATED,
)
def subscribe(
    payload: CreatePlanSubscriptionSchema,
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.user.value])
    ),
):
    result = plan_subscription_controller.subscribe(
        auth_user=current_user, obj_data=payload.dict()
    )
    return result


@plan_subscription_router.post(
    "/unsubscribe/{subscription_id}",
    response_model=PlanSubscriptionSchema,
    status_code=status.HTTP_201_CREATED,
)
def unsubscribe(
    subscription_id: uuid.UUID,
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.user.value])
    ),
):
    result = plan_subscription_controller.unsubscribe(
        auth_user=current_user, subscription_id=str(subscription_id)
    )
    return result
