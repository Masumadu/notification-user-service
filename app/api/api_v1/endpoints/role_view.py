import uuid
from typing import List, Union

import pinject
from fastapi import APIRouter, Depends, status

from app.controllers import RoleController
from app.enums import AccountRoleEnum
from app.repositories import AccountRoleRepository, RoleRepository
from app.schema import AccountRoleSchema, CreateRoleSchema, RoleSchema
from app.utils import KeycloakJwtAuthentication

role_router = APIRouter()
role_base_url = "/user/api/v1/roles"

obj_graph = pinject.new_object_graph(
    modules=None,
    classes=[RoleController, RoleRepository, AccountRoleRepository],
)

role_controller: RoleController = obj_graph.provide(RoleController)


@role_router.post("", response_model=RoleSchema, status_code=status.HTTP_201_CREATED)
def add_role(
    payload: CreateRoleSchema,
    auth_user: dict = Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.super_admin.value])  # noqa
    ),
):
    result = role_controller.add_role(auth_user=auth_user, obj_data=payload.dict())
    return result


@role_router.get("", response_model=List[RoleSchema])
def view_all_roles(
    auth_user: dict = Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.super_admin.value])
    ),
):
    result = role_controller.view_all_roles()
    return result


@role_router.get("/{id}", response_model=Union[List[RoleSchema], RoleSchema])
def view_role(
    id: uuid.UUID,  # noqa
    auth_user: dict = Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.super_admin.value])
    ),
):
    result = role_controller.view_role(auth_user=auth_user, obj_id=str(id))
    return result


@role_router.post("/users", response_model=RoleSchema)
def assign_user_role(
    payload: AccountRoleSchema,
    auth_user: dict = Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.super_admin.value])
    ),
):
    result = role_controller.assign_user_role(
        auth_user=auth_user, obj_data=payload.dict()
    )
    return result
