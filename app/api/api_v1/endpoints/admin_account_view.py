import uuid

import pinject
from fastapi import APIRouter, Depends, Request, status
from fastapi_pagination import Page, Params
from quantum_notify_auth.authentication import JwtAuthentication
from quantum_notify_auth.util import AccountRoleEnum

from app.controllers import AdminAccountController
from app.repositories import (
    AccountRoleRepository,
    AdminAccountRepository,
    ObjectStorageLogRepository,
    RoleRepository,
    UserAccountRepository,
)
from app.schema import (
    AdminAccountSchema,
    AdminChangePasswordSchema,
    AdminLoginSchema,
    AdminPasswordRequestSchema,
    AdminPasswordResetSchema,
    AdminProfileSchema,
    AdminProfileUpdateSchema,
    AdminRegistrationSchema,
    UserAccountIdSchema,
    UserAccountSchema,
    UserApiKeySchema,
    UserApiKeyStatusSchema,
    UserAuthTokenSchema,
    UserRefreshTokenSchema,
)
from app.services import KeycloakAuthService, ObjectStorageService, RedisService
from app.utils import AuthorizeRequest, query_responses

admin_router = APIRouter()
admin_base_url = "/user/api/v1/admin"

obj_graph = pinject.new_object_graph(
    modules=None,
    classes=[
        AdminAccountController,
        UserAccountRepository,
        AdminAccountRepository,
        RoleRepository,
        AccountRoleRepository,
        RedisService,
        KeycloakAuthService,
        ObjectStorageService,
        ObjectStorageLogRepository,
    ],
)
admin_account_controller: AdminAccountController = obj_graph.provide(
    AdminAccountController
)


@admin_router.get(
    "",
    response_model=Page[AdminAccountSchema],
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication()),
        Depends(AuthorizeRequest(allowed_roles=[AccountRoleEnum.super_admin.value])),
    ],
)
def get_all_accounts(pagination: Params = Depends()):  # noqa
    return admin_account_controller.get_accounts(page_params=pagination)


@admin_router.get(
    "/{admin_id}",
    response_model=AdminAccountSchema,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication()),
        Depends(AuthorizeRequest(allowed_roles=[AccountRoleEnum.super_admin.value])),
    ],
)
def get_account(admin_id: uuid.UUID):
    return admin_account_controller.get_account(obj_id=str(admin_id))


@admin_router.post(
    "",
    response_model=UserAccountSchema,
    status_code=status.HTTP_201_CREATED,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication()),
        Depends(AuthorizeRequest(allowed_roles=[AccountRoleEnum.super_admin.value])),
    ],
)
def create_account(payload: AdminRegistrationSchema, request: Request):
    return admin_account_controller.create_account(
        auth_user=request.state.jwt_payload, obj_data=payload.model_dump()
    )


@admin_router.post(
    "/login", response_model=UserAuthTokenSchema, responses=query_responses
)
def login_account(payload: AdminLoginSchema) -> dict:
    return admin_account_controller.login(obj_data=payload.model_dump())


@admin_router.post(
    "/refresh-token", response_model=UserAuthTokenSchema, responses=query_responses
)
def refresh_access_token(payload: UserRefreshTokenSchema) -> dict:
    return admin_account_controller.refresh_token(obj_data=payload.model_dump())


@admin_router.patch(
    "",
    response_model=AdminProfileSchema,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication()),
        Depends(
            AuthorizeRequest(
                allowed_roles=[
                    AccountRoleEnum.super_admin.value,
                    AccountRoleEnum.admin.value,
                ]
            )
        ),
    ],
)
def update_account_profile(payload: AdminProfileUpdateSchema, request: Request):
    return admin_account_controller.update_account(
        auth_user=request.state.jwt_payload, obj_data=payload.model_dump()
    )


@admin_router.patch(
    "/apikey/generate",
    response_model=UserApiKeySchema,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication()),
        Depends(AuthorizeRequest(allowed_roles=[AccountRoleEnum.super_admin.value])),
    ],
)
def generate_api_key(request: Request) -> dict:
    return admin_account_controller.generate_api_key(auth_user=request.state.jwt_payload)


@admin_router.patch(
    "/apikey/toggle-status",
    response_model=UserApiKeyStatusSchema,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication()),
        Depends(AuthorizeRequest(allowed_roles=[AccountRoleEnum.super_admin.value])),
    ],
)
def toggle_apikey_status(request: Request):
    return admin_account_controller.toggle_api_key_status(
        auth_user=request.state.jwt_payload
    )


@admin_router.post(
    "/password/reset-request",
    response_model=UserAccountIdSchema,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication()),
        Depends(AuthorizeRequest(allowed_roles=[AccountRoleEnum.super_admin.value])),
    ],
)
def reset_password_request(payload: AdminPasswordRequestSchema):
    return admin_account_controller.reset_password_request(obj_data=payload.model_dump())


@admin_router.post(
    "/password/reset",
    response_model=UserAccountIdSchema,
    responses=query_responses,
)
def reset_account_password(payload: AdminPasswordResetSchema):
    return admin_account_controller.reset_account_password(obj_data=payload.model_dump())


@admin_router.post(
    "/password/change",
    response_model=UserAccountIdSchema,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication()),
        Depends(
            AuthorizeRequest(
                allowed_roles=[
                    AccountRoleEnum.super_admin.value,
                    AccountRoleEnum.admin.value,
                ]
            )
        ),
    ],
)
def change_account_password(payload: AdminChangePasswordSchema, request: Request):
    return admin_account_controller.change_account_password(
        auth_user=request.state.jwt_payload, obj_data=payload.model_dump()
    )


@admin_router.delete(
    "",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication()),
        Depends(AuthorizeRequest(allowed_roles=[AccountRoleEnum.super_admin.value])),
    ],
)
def deactivate_account(request: Request) -> None:
    return admin_account_controller.deactivate_account(
        auth_user=request.state.jwt_payload
    )
