from fastapi import FastAPI

from .endpoints import (
    account_base_url,
    account_router,
    admin_base_url,
    admin_router,
    plan_subscription_base_url,
    plan_subscription_router,
    role_base_url,
    role_router,
)


def init_api_v1(app: FastAPI):
    app.include_router(
        router=account_router, tags=["UserAccountManagement"], prefix=account_base_url
    )
    app.include_router(router=role_router, tags=["RoleManagement"], prefix=role_base_url)
    app.include_router(
        router=admin_router, tags=["AdminManagement"], prefix=admin_base_url
    )
    app.include_router(
        router=plan_subscription_router,
        tags=["PlanSubscription"],
        prefix=plan_subscription_base_url,
    )
