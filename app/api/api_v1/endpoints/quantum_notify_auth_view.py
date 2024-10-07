import uuid
from typing import Union

import pinject
from fastapi import APIRouter

from app.controllers import QuantumNotifyAuthController
from app.repositories import (
    AccountRoleRepository,
    ObjectStorageLogRepository,
    ProjectAccountRepository,
    RoleRepository,
    SystemAccountRepository,
    UserAccountRepository,
)
from app.schema import ProjectAccountSchema, SystemAccountSchema, UserAccountSchema
from app.services import KeycloakAuthService, ObjectStorageService, RedisService
from app.utils import query_responses

quantum_notify_auth_router = APIRouter()
quantum_notify_auth_base_url = "/user/api/v1/auth"

obj_graph = pinject.new_object_graph(
    modules=None,
    classes=[
        QuantumNotifyAuthController,
        UserAccountRepository,
        RoleRepository,
        AccountRoleRepository,
        ObjectStorageLogRepository,
        RedisService,
        ObjectStorageService,
        KeycloakAuthService,
        ProjectAccountRepository,
        SystemAccountRepository,
    ],
)
quantum_auth_controller: QuantumNotifyAuthController = obj_graph.provide(
    QuantumNotifyAuthController
)


@quantum_notify_auth_router.get(
    "/jwt/{account_id}",
    response_model=Union[UserAccountSchema, ProjectAccountSchema, SystemAccountSchema],
    responses=query_responses,
)
def get_account_by_jwt(account_id: uuid.UUID):
    return quantum_auth_controller.get_account(obj_id=str(account_id))


@quantum_notify_auth_router.get(
    "/apikey/{api_key}",
    response_model=Union[UserAccountSchema, ProjectAccountSchema, SystemAccountSchema],
    responses=query_responses,
)
def get_account_by_apikey(api_key):  # noqa
    return quantum_auth_controller.get_account_by_api_key(api_key=api_key)
