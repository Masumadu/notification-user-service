from fastapi import FastAPI

from .endpoints import (
    admin_base_url,
    admin_router,
    business_account_base_url,
    business_account_router,
    individual_account_base_url,
    individual_account_router,
    project_base_url,
    project_router,
    quantum_notify_auth_base_url,
    quantum_notify_auth_router,
    role_base_url,
    role_router,
    system_base_url,
    system_router,
)


def init_api_v1(app: FastAPI):
    app.include_router(
        router=business_account_router,
        tags=["Business Account Management"],
        prefix=business_account_base_url,
    )
    app.include_router(
        router=admin_router, tags=["Admin Account Management"], prefix=admin_base_url
    )
    app.include_router(
        router=individual_account_router,
        tags=["Individual Account Management"],
        prefix=individual_account_base_url,
        include_in_schema=False,
    )
    app.include_router(
        router=project_router,
        tags=["Project Account Management"],
        prefix=project_base_url,
    )
    app.include_router(
        router=system_router,
        tags=["System Account Management"],
        prefix=system_base_url,
    )
    app.include_router(
        router=role_router, tags=["Role Management"], prefix=role_base_url
    )
    app.include_router(
        router=quantum_notify_auth_router,
        tags=["Quantum Notify Auth Integration"],
        prefix=quantum_notify_auth_base_url,
    )
