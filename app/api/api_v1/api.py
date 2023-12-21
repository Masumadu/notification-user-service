from fastapi import FastAPI

from .endpoints import (
    admin_base_url,
    admin_router,
    business_account_base_url,
    business_account_router,
    role_base_url,
    role_router,
)


def init_api_v1(app: FastAPI):
    app.include_router(
        router=business_account_router,
        tags=["Business Account Management"],
        prefix=business_account_base_url,
    )
    app.include_router(router=role_router, tags=["RoleManagement"], prefix=role_base_url)
    app.include_router(
        router=admin_router, tags=["AdminManagement"], prefix=admin_base_url
    )
