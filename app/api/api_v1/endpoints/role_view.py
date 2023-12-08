import uuid
from typing import List, Union

import pinject
from fastapi import APIRouter, Depends

from app.controllers import RoleController
from app.enums import AccountRoleEnum
from app.repositories import AccountRoleRepository, RoleRepository, UserAccountRepository
from app.schema import AssignAccountRoleSchema, RoleSchema
from app.services import RedisService
from app.utils import KeycloakJwtAuthentication

role_router = APIRouter()
role_base_url = "/user/api/v1/roles"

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


@role_router.get("", response_model=List[RoleSchema])
def view_all_roles(
    auth_user: dict = Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.super_admin.value])
    ),
):
    return role_controller.view_all_roles()


@role_router.get("/{id}", response_model=Union[List[RoleSchema], RoleSchema])
def view_role(
    id: uuid.UUID,  # noqa
    auth_user: dict = Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.super_admin.value])
    ),
):
    return role_controller.view_role(auth_user=auth_user, obj_id=str(id))


@role_router.post("/users", response_model=RoleSchema)
def assign_user_role(
    payload: AssignAccountRoleSchema,
    auth_user: dict = Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.super_admin.value])
    ),
):
    return role_controller.assign_user_role(auth_user=auth_user, obj_data=payload.dict())
