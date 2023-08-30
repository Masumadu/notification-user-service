import uuid

import pinject
from fastapi import APIRouter, Depends, Request, status

from app.controllers import PlanSubscriptionController
from app.repositories import PlanSubscriptionRepository
from app.schema import CreatePlanSubscriptionSchema, PlanSubscriptionSchema
from app.utils import Page, Params

plan_subscription_router = APIRouter()
plan_subscription_base_url = "/api/v1/user/plan/subscription"

current_user = {"id": "80930778-fa3f-45d9-843e-222786455291"}

obj_graph = pinject.new_object_graph(
    modules=None,
    classes=[PlanSubscriptionController, PlanSubscriptionRepository],
)
plan_subscription_controller: PlanSubscriptionController = obj_graph.provide(
    PlanSubscriptionController
)


@plan_subscription_router.get(
    "",
    response_model=Page[PlanSubscriptionSchema],
)
def get_all_plan_subscriptions(
    pagination: Params = Depends(),  # noqa
) -> Page[PlanSubscriptionSchema]:
    result = plan_subscription_controller.get_all_plan_subscriptions(
        pagination=pagination
    )
    return result


@plan_subscription_router.get(
    "/{id}",
    response_model=PlanSubscriptionSchema,
)
def get_plan_subscription(id: uuid.UUID, request: Request) -> PlanSubscriptionSchema:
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
    payload: CreatePlanSubscriptionSchema, request: Request
) -> PlanSubscriptionSchema:
    result = plan_subscription_controller.activate_plan_subscription(
        auth_user=current_user, obj_data=payload.dict()
    )
    return result
