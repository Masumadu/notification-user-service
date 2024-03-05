import uuid
from typing import List

import pinject
from fastapi import APIRouter, Depends, Request
from quantum_notify_auth.authentication import JwtAuthentication

from app.controllers import RoleController
from app.enums import AccountRoleEnum, AccountTypeEnum
from app.repositories import AccountRoleRepository, RoleRepository, UserAccountRepository
from app.schema import AssignAccountRoleSchema, RoleSchema
from app.services import RedisService
from app.utils import AuthorizeRequest

role_router = APIRouter()
role_base_url = "/user/api/v1/role"

obj_graph = pinject.new_object_graph(
    modules=None,
    classes=[
        RoleController,
        RoleRepository,
        AccountRoleRepository,
        UserAccountRepository,
        RedisService,
    ],
)

role_controller: RoleController = obj_graph.provide(RoleController)


@role_router.get(
    "",
    response_model=List[RoleSchema],
    dependencies=[
        Depends(JwtAuthentication(raise_exception=True)),
        Depends(
            AuthorizeRequest(
                allowed_roles=[AccountRoleEnum.super_admin.value],
                allowed_accounts=[AccountTypeEnum.admin.value],
            )
        ),
    ],
)
def view_all_roles():
    return role_controller.view_all_roles()


@role_router.get(
    "/{role_id}",
    response_model=RoleSchema,
    dependencies=[
        Depends(JwtAuthentication(raise_exception=True)),
        Depends(
            AuthorizeRequest(
                allowed_roles=[AccountRoleEnum.super_admin.value],
                allowed_accounts=[AccountTypeEnum.admin.value],
            )
        ),
    ],
)
def view_role(role_id: uuid.UUID, request: Request):
    return role_controller.view_role(
        auth_user=request.state.jwt_payload, obj_id=str(role_id)
    )


@role_router.patch(
    "/assign",
    response_model=RoleSchema,
    dependencies=[
        Depends(JwtAuthentication(raise_exception=True)),
        Depends(
            AuthorizeRequest(
                allowed_roles=[AccountRoleEnum.super_admin.value],
                allowed_accounts=[AccountTypeEnum.admin.value],
            )
        ),
    ],
)
def assign_user_role(payload: AssignAccountRoleSchema, request: Request):
    return role_controller.assign_user_role(
        auth_user=request.state.jwt_payload, obj_data=payload.model_dump()
    )
