import uuid

import pinject
from fastapi import APIRouter, Depends, Request, status
from fastapi_pagination import Page, Params
from quantum_notify_auth.authentication import JwtAuthentication
from quantum_notify_auth.util import AccountRoleEnum, AccountTypeEnum

from app.controllers import ProjectAccountController
from app.repositories import (
    AccountRoleRepository,
    ObjectStorageLogRepository,
    ProjectAccountRepository,
    RoleRepository,
    UserAccountRepository,
)
from app.schema import (
    AddProjectSchema,
    ProjectAccountSchema,
    ProjectApiKeySchema,
    ProjectApiKeyStatusSchema,
    UpdateProjectSchema,
)
from app.services import KeycloakAuthService, ObjectStorageService, RedisService
from app.utils import AuthorizeRequest, query_responses

project_router = APIRouter()
project_base_url = "/user/api/v1/project"

obj_graph = pinject.new_object_graph(
    modules=None,
    classes=[
        ProjectAccountController,
        UserAccountRepository,
        RoleRepository,
        AccountRoleRepository,
        ObjectStorageLogRepository,
        ProjectAccountRepository,
        RedisService,
        KeycloakAuthService,
        ObjectStorageService,
    ],
)
project_controller: ProjectAccountController = obj_graph.provide(
    ProjectAccountController
)


@project_router.get(
    "",
    response_model=Page[ProjectAccountSchema],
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
def get_all_projects(pagination: Params = Depends()):  # noqa
    return project_controller.get_projects(page_params=pagination)


@project_router.get(
    "/{project_id}",
    response_model=ProjectAccountSchema,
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
def get_project(project_id: uuid.UUID):
    return project_controller.get_project(obj_id=str(project_id))


@project_router.post(
    "",
    response_model=ProjectAccountSchema,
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
def add_project(payload: AddProjectSchema, request: Request):
    return project_controller.add_project(
        auth_user=request.state.jwt_payload, obj_data=payload.model_dump()
    )


@project_router.patch(
    "/{project_id}/apikey/generate",
    response_model=ProjectApiKeySchema,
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
def generate_api_key(project_id: uuid.UUID) -> dict:
    return project_controller.generate_api_key(obj_id=str(project_id))


@project_router.get(
    "/apikey/{api_key}",
    response_model=ProjectAccountSchema,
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
def get_project_by_apikey(api_key: str):  # noqa
    return project_controller.get_project_by_api_key(api_key=api_key)


@project_router.patch(
    "/{project_id}/apikey/toggle-status",
    response_model=ProjectApiKeyStatusSchema,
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
def toggle_api_key_status(project_id: uuid.UUID):
    return project_controller.toggle_api_key_status(obj_id=str(project_id))


@project_router.patch(
    "/{project_id}",
    status_code=status.HTTP_200_OK,
    response_model=ProjectAccountSchema,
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
def update_project(
    payload: UpdateProjectSchema, project_id: uuid.UUID, request: Request
):
    return project_controller.update_project(
        auth_user=request.state.jwt_payload,
        obj_id=str(project_id),
        obj_data=payload.model_dump(),
    )


@project_router.delete(
    "/{project_id}",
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
def delete_project(project_id: uuid.UUID):
    return project_controller.delete_project(obj_id=str(project_id))
