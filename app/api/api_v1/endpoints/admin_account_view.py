import uuid
from typing import Dict, List

import pinject
from fastapi import APIRouter, Depends, status

from app.controllers import AdminAccountController
from app.enums import AccountRoleEnum
from app.repositories import AdminAccountRepository, UserAccountRepository
from app.schema import (
    AdminAccountSchema,
    AdminChangePasswordSchema,
    AdminLoginSchema,
    AdminPasswordRequestSchema,
    AdminPasswordResetSchema,
    AdminProfileSchema,
    AdminRegistrationSchema,
    AdminUpdateSchema,
    AuthTokenSchema,
    RefreshTokenSchema,
    UserAccountIdSchema,
    UserAccountSchema,
)
from app.services import KeycloakAuthService, RedisService
from app.utils import KeycloakJwtAuthentication, query_responses

admin_router = APIRouter()
admin_base_url = "/api/v1/admins"

obj_graph = pinject.new_object_graph(
    modules=None,
    classes=[
        AdminAccountController,
        UserAccountRepository,
        AdminAccountRepository,
        RedisService,
        KeycloakAuthService,
    ],
)
admin_account_controller: AdminAccountController = obj_graph.provide(
    AdminAccountController
)


@admin_router.get("", response_model=List[AdminAccountSchema], responses=query_responses)
def get_all_accounts(
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.super_admin])
    ),
):
    result = admin_account_controller.get_all_accounts()
    return result


@admin_router.get("/{user_id}", responses=query_responses)
def get_account(
    user_id: uuid.UUID,
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.super_admin])
    ),
) -> AdminAccountSchema:
    result = admin_account_controller.get_account(obj_id=str(user_id))
    return result


@admin_router.post(
    "",
    response_model=UserAccountSchema,
    status_code=status.HTTP_201_CREATED,
    responses=query_responses,
)
def create_account(
    payload: AdminRegistrationSchema,
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.super_admin])
    ),
) -> AdminAccountSchema:
    result = admin_account_controller.create_account(obj_data=payload.dict())
    return result


@admin_router.post("/login", response_model=AuthTokenSchema, responses=query_responses)
def login_account(payload: AdminLoginSchema) -> dict:
    result = admin_account_controller.login_account(obj_data=payload.dict())
    return result


@admin_router.post(
    "/refresh-token", response_model=AuthTokenSchema, responses=query_responses
)
def refresh_access_token(payload: RefreshTokenSchema) -> dict:
    result = admin_account_controller.refresh_access_token(obj_data=payload.dict())
    return result


@admin_router.put("", response_model=AdminProfileSchema, responses=query_responses)
def update_account(
    payload: AdminUpdateSchema,
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(
            roles=[AccountRoleEnum.super_admin, AccountRoleEnum.admin]
        )
    ),
) -> AdminProfileSchema:
    result = admin_account_controller.update_account(
        auth_user=current_user, obj_data=payload.dict()
    )
    return result


@admin_router.post(
    "/password/reset-request",
    response_model=UserAccountIdSchema,
    responses=query_responses,
)
def reset_password_request(
    payload: AdminPasswordRequestSchema,
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.super_admin])  # noqa
    ),
) -> dict:
    result = admin_account_controller.reset_password_request(obj_data=payload.dict())
    return result


@admin_router.post(
    "/password/reset", response_model=UserAccountIdSchema, responses=query_responses
)
def reset_account_password(payload: AdminPasswordResetSchema) -> dict:
    result = admin_account_controller.reset_account_password(obj_data=payload.dict())
    return result


@admin_router.post(
    "/password/change", response_model=UserAccountIdSchema, responses=query_responses
)
def change_account_password(
    payload: AdminChangePasswordSchema,
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(
            roles=[AccountRoleEnum.super_admin, AccountRoleEnum.admin]
        )
    ),
) -> Dict:
    result = admin_account_controller.change_account_password(
        auth_user=current_user, obj_data=payload.dict()
    )
    return result


@admin_router.delete(
    "", status_code=status.HTTP_204_NO_CONTENT, responses=query_responses
)
def deactivate_account(
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.super_admin])
    ),
) -> None:
    admin_account_controller.deactivate_account(auth_user=current_user)
    return None
