import uuid

import pinject
from fastapi import APIRouter, Depends, Request, status
from fastapi_pagination import Page, Params
from quantum_notify_auth.authentication import JwtAuthentication
from quantum_notify_auth.util import AccountRoleEnum, AccountTypeEnum

from app.controllers import SystemAccountController
from app.repositories import (
    AccountRoleRepository,
    ObjectStorageLogRepository,
    RoleRepository,
    SystemAccountRepository,
    UserAccountRepository,
)
from app.schema import (
    AddSystemSchema,
    SystemAccountSchema,
    SystemApiKeySchema,
    SystemApiKeyStatusSchema,
    UpdateSystemSchema,
)
from app.services import KeycloakAuthService, ObjectStorageService, RedisService
from app.utils import AuthorizeRequest, query_responses

system_router = APIRouter()
system_base_url = "/user/api/v1/system"

obj_graph = pinject.new_object_graph(
    modules=None,
    classes=[
        SystemAccountController,
        UserAccountRepository,
        RoleRepository,
        AccountRoleRepository,
        ObjectStorageLogRepository,
        SystemAccountRepository,
        RedisService,
        KeycloakAuthService,
        ObjectStorageService,
    ],
)
system_controller: SystemAccountController = obj_graph.provide(SystemAccountController)


@system_router.get(
    "",
    response_model=Page[SystemAccountSchema],
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication()),
        Depends(
            AuthorizeRequest(
                allowed_roles=[
                    AccountRoleEnum.super_admin.value,
                    AccountRoleEnum.admin.value,
                ],
                allowed_accounts=[AccountTypeEnum.admin.value],
            )
        ),
    ],
)
def get_all_accounts(pagination: Params = Depends()):  # noqa
    return system_controller.get_systems(page_params=pagination)


@system_router.get(
    "/{system_id}",
    response_model=SystemAccountSchema,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication()),
        Depends(
            AuthorizeRequest(
                allowed_roles=[
                    AccountRoleEnum.super_admin.value,
                    AccountRoleEnum.admin.value,
                ],
                allowed_accounts=[AccountTypeEnum.admin.value],
            )
        ),
    ],
)
def get_account(system_id: uuid.UUID):
    return system_controller.get_system(obj_id=str(system_id))


@system_router.post(
    "",
    response_model=SystemAccountSchema,
    status_code=status.HTTP_201_CREATED,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication()),
        Depends(
            AuthorizeRequest(
                allowed_roles=[
                    AccountRoleEnum.super_admin.value,
                    AccountRoleEnum.admin.value,
                ],
                allowed_accounts=[AccountTypeEnum.admin.value],
            )
        ),
    ],
)
def add_account(payload: AddSystemSchema, request: Request):
    return system_controller.add_system(
        auth_user=request.state.jwt_payload, obj_data=payload.model_dump()
    )


@system_router.patch(
    "/{system_id}/apikey/generate",
    response_model=SystemApiKeySchema,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication()),
        Depends(
            AuthorizeRequest(
                allowed_roles=[
                    AccountRoleEnum.super_admin.value,
                    AccountRoleEnum.admin.value,
                ],
                allowed_accounts=[AccountTypeEnum.admin.value],
            )
        ),
    ],
)
def generate_api_key(system_id: uuid.UUID) -> dict:
    return system_controller.generate_api_key(obj_id=str(system_id))


@system_router.get(
    "/apikey/{api_key}",
    response_model=SystemAccountSchema,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication()),
        Depends(
            AuthorizeRequest(
                allowed_roles=[
                    AccountRoleEnum.super_admin.value,
                    AccountRoleEnum.admin.value,
                ],
                allowed_accounts=[AccountTypeEnum.admin.value],
            )
        ),
    ],
)
def get_account_by_apikey(api_key: str):  # noqa
    return system_controller.get_system_by_api_key(api_key=api_key)


@system_router.patch(
    "/{system_id}/apikey/toggle-status",
    response_model=SystemApiKeyStatusSchema,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication()),
        Depends(
            AuthorizeRequest(
                allowed_roles=[
                    AccountRoleEnum.super_admin.value,
                    AccountRoleEnum.admin.value,
                ],
                allowed_accounts=[AccountTypeEnum.admin.value],
            )
        ),
    ],
)
def toggle_api_key_status(system_id: uuid.UUID):
    return system_controller.toggle_api_key_status(obj_id=str(system_id))


@system_router.patch(
    "/{system_id}",
    status_code=status.HTTP_200_OK,
    response_model=SystemAccountSchema,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication()),
        Depends(
            AuthorizeRequest(
                allowed_roles=[
                    AccountRoleEnum.super_admin.value,
                    AccountRoleEnum.admin.value,
                ],
                allowed_accounts=[AccountTypeEnum.admin.value],
            )
        ),
    ],
)
def update_account(payload: UpdateSystemSchema, system_id: uuid.UUID, request: Request):
    return system_controller.update_system(
        auth_user=request.state.jwt_payload,
        obj_id=str(system_id),
        obj_data=payload.model_dump(),
    )


@system_router.delete(
    "/{system_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=query_responses,
    dependencies=[
        Depends(JwtAuthentication()),
        Depends(
            AuthorizeRequest(
                allowed_roles=[
                    AccountRoleEnum.super_admin.value,
                    AccountRoleEnum.admin.value,
                ],
                allowed_accounts=[AccountTypeEnum.admin.value],
            )
        ),
    ],
)
def delete_account(system_id: uuid.UUID):
    return system_controller.delete_system(obj_id=str(system_id))
