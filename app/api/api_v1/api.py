from fastapi import FastAPI

from .endpoints import account_base_url, account_router


def init_api_v1(app: FastAPI):
    app.include_router(
        router=account_router, tags=["UserAccountManagement"], prefix=account_base_url
    )
