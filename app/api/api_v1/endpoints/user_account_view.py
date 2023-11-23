import os
import uuid
from typing import Dict

import pinject
from fastapi import APIRouter, Depends, Request, UploadFile, status
from fastapi.responses import HTMLResponse
from fastapi_pagination import Page, Params

from app.controllers import UserAccountController
from app.enums import AccountRoleEnum
from app.repositories import (
    AccountRoleRepository,
    BusinessAccountRepository,
    IndividualAccountRepository,
    ObjectStorageLogRepository,
    RoleRepository,
    UserAccountRepository,
)
from app.schema.user_account_schema import (
    AccountDetailSchema,
    AccountLoginSchema,
    ApiKeySchema,
    ApiKeyStatusSchema,
    AuthTokenSchema,
    BusinessAccountSchema,
    BusinessProfileSchema,
    BusinessProfileUpdateSchema,
    BusinessRegistrationSchema,
    ChangePasswordSchema,
    ConfirmOtpResponseSchema,
    ConfirmOtpSchema,
    IndividualAccountSchema,
    IndividualProfileSchema,
    IndividualProfileUpdateSchema,
    IndividualRegistrationSchema,
    RefreshTokenSchema,
    ResetPasswordRequestSchema,
    ResetPasswordSchema,
    SendOtpSchema,
    UserAccountIdSchema,
    UserAccountSchema,
)
from app.services import KeycloakAuthService, ObjectStorageService, RedisService
from app.utils import KeycloakJwtAuthentication, query_responses

account_router = APIRouter()
account_base_url = "/user/api/v1/users"

obj_graph = pinject.new_object_graph(
    modules=None,
    classes=[
        UserAccountController,
        UserAccountRepository,
        IndividualAccountRepository,
        BusinessAccountRepository,
        RoleRepository,
        AccountRoleRepository,
        ObjectStorageLogRepository,
        RedisService,
        KeycloakAuthService,
        ObjectStorageService,
    ],
)
user_account_controller: UserAccountController = obj_graph.provide(UserAccountController)


@account_router.get(
    "", response_model=Page[UserAccountSchema], responses=query_responses
)
def get_all_accounts(
    pagination: Params = Depends(),  # noqa
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(
            roles=[AccountRoleEnum.super_admin.value, AccountRoleEnum.admin.value]
        )
    ),
):
    """
    Retrieve all user accounts based on the provided pagination parameters.

    :param pagination: The pagination parameters.
    :type pagination: Params

    :return: The paginated results of user accounts.
    :rtype: paginate
    """
    result = user_account_controller.get_all_accounts(page_params=pagination)
    return result


@account_router.get(
    "/{user_id}", response_model=AccountDetailSchema, responses=query_responses
)
def get_user_account(
    user_id: uuid.UUID,
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(
            roles=[
                AccountRoleEnum.super_admin.value,
                AccountRoleEnum.admin.value,
                AccountRoleEnum.user.value,
            ]
        )
    ),
):
    """
    Retrieve a user account based on the provided user ID.

    :param user_id: The ID of the user account.
    :type user_id: uuid.UUID

    :return: The user account information.
    :rtype: UserAccountSchema
    """
    result = user_account_controller.get_account(obj_id=str(user_id))
    return result


@account_router.post(
    "/individual",
    response_model=UserAccountSchema,
    status_code=status.HTTP_201_CREATED,
    responses=query_responses,
)
def register_individual(payload: IndividualRegistrationSchema, request: Request):
    """
    Register a new user account.

    :param payload: The registration data for the new user account.
    :type payload: AccountRegistrationSchema
    :param request: The incoming request.
    :type request: Request

    :return: The created user account information.
    :rtype: UserAccountSchema
    """
    host_uri = os.getenv(
        "HOST_URI", f"{request.url.scheme}://{request.client.host}:{request.url.port}"
    )
    result = user_account_controller.register_individual(
        obj_data=payload.dict(), verification_url=f"{host_uri}/api/v1/users/verify"
    )
    return result


@account_router.post(
    "/business",
    response_model=UserAccountSchema,
    status_code=status.HTTP_201_CREATED,
    responses=query_responses,
)
def register_business(payload: BusinessRegistrationSchema, request: Request):
    """
    Register a new user account.

    :param payload: The registration data for the new user account.
    :type payload: AccountRegistrationSchema
    :param request: The incoming request.
    :type request: Request

    :return: The created user account information.
    :rtype: UserAccountSchema
    """
    host_uri = os.getenv(
        "HOST_URI", f"{request.url.scheme}://{request.client.host}:{request.url.port}"
    )
    result = user_account_controller.register_business(
        obj_data=payload.dict(), verification_url=f"{host_uri}/api/v1/users/verify"
    )
    return result


@account_router.get(
    "/verify/{token}", response_model=UserAccountIdSchema, responses=query_responses
)
def verify_account(token: str) -> HTMLResponse:
    """
    Verify a user account using a verification token.

    :param token: The verification token.
    :type token: str

    :return: A dictionary containing the verified user account ID.
    :rtype: dict
    """
    result = user_account_controller.verify_account(token=token)
    return HTMLResponse(content=result, status_code=200)


@account_router.get(
    "/verification/resend", response_model=UserAccountSchema, responses=query_responses
)
def send_verification_link(
    request: Request,
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.user.value])
    ),
) -> dict:
    host_uri = os.getenv(
        "HOST_URI", f"{request.url.scheme}://{request.client.host}:{request.url.port}"
    )
    result = user_account_controller.send_verification_link(
        auth_user=current_user, verification_url=f"{host_uri}/api/v1/users/verify"
    )
    return result


@account_router.patch(
    "/profile/individual",
    response_model=IndividualProfileSchema,
    responses=query_responses,
)
def update_individual_profile(
    payload: IndividualProfileUpdateSchema,
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.user.value])
    ),
) -> dict:
    """
    Set up an individual profile for a user.

    :param payload: The payload containing the individual account data.
    :type payload: IndividualAccountSchema

    :return: A dictionary containing the ID of the created individual profile.
    :rtype: dict
    """
    result = user_account_controller.update_individual_profile(
        auth_user=current_user, obj_data=payload.dict()
    )
    return result


@account_router.patch(
    "/profile/business", response_model=BusinessProfileSchema, responses=query_responses
)
def update_business_profile(
    payload: BusinessProfileUpdateSchema,
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.user.value])
    ),
) -> dict:
    """
    Set up a business profile for a user.

    :param payload: The payload containing the business account data.
    :type payload: BusinessAccountSchema

    :return: A dictionary containing the ID of the created business profile.
    :rtype: dict
    """
    result = user_account_controller.update_business_profile(
        auth_user=current_user, obj_data=payload.dict()
    )
    return result


@account_router.post(
    "/profile/avatar", response_model=UserAccountSchema, responses=query_responses
)
def setup_profile_avatar(
    file: UploadFile,
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.user.value])
    ),
) -> dict:
    result = user_account_controller.setup_profile_avatar(
        auth_user=current_user, file=file
    )
    return result


@account_router.post("/login", response_model=AuthTokenSchema, responses=query_responses)
def login_user(payload: AccountLoginSchema) -> dict:
    """
    Log in a user.

    :param payload: The payload containing the user login data.
    :type payload: AccountLoginSchema

    :return: A dictionary containing the login result.
    :rtype: dict
    """
    result = user_account_controller.login_user(obj_data=payload.dict())
    return result


@account_router.post(
    "/refresh-token", response_model=AuthTokenSchema, responses=query_responses
)
def refresh_access_token(payload: RefreshTokenSchema) -> dict:
    """
    Refreshes the access token.

    :param payload: The payload containing the refresh token data.
    :type payload: RefreshTokenSchema

    :return: A dictionary containing the refreshed access token.
    :rtype: dict
    """
    result = user_account_controller.refresh_access_token(obj_data=payload.dict())
    return result


@account_router.get(
    "/individual/account",
    response_model=IndividualAccountSchema,
    responses=query_responses,
)
def individual_account(
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.user.value])
    ),
) -> IndividualProfileSchema:
    """
    Retrieves the individual account profile.

    :return: The individual account profile.
    :rtype: IndividualProfileSchema
    """
    result = user_account_controller.individual_account_profile(auth_user=current_user)
    return result


@account_router.get(
    "/business/account", response_model=BusinessAccountSchema, responses=query_responses
)
def business_account(
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.user.value])
    ),
) -> BusinessProfileSchema:
    """
    Retrieves the business account profile.

    :return: The business account profile.
    :rtype: BusinessProfileSchema
    """
    result = user_account_controller.business_account_profile(auth_user=current_user)
    return result


@account_router.get(
    "/api-key/generate", response_model=ApiKeySchema, responses=query_responses
)
def generate_api_key(
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.user.value])
    ),
) -> dict:
    result = user_account_controller.generate_api_key(auth_user=current_user)
    return result


@account_router.get(
    "/api-key/account/{api_key}",
    response_model=AccountDetailSchema,
    responses=query_responses,
)
def get_account_by_apikey(api_key):  # noqa
    result = user_account_controller.get_account_by_api_key(api_key=api_key)
    return result


@account_router.get(
    "/api-key/toggle-status",
    response_model=ApiKeyStatusSchema,
    responses=query_responses,
)
def toggle_api_key_status(
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.user.value])
    ),
) -> dict:
    """
    Toggles the status of the API key for the authenticated user.

    :return: A dictionary containing the updated status of the API key.
    :rtype: dict
    """
    result = user_account_controller.toggle_api_key_status(auth_user=current_user)
    return result


@account_router.post(
    "/password/reset-request",
    response_model=UserAccountIdSchema,
    responses=query_responses,
)
def reset_password_request(payload: ResetPasswordRequestSchema) -> dict:
    """
    Sends a request to reset the password for the specified user account.

    :param payload: The payload containing the necessary data for the password reset request.
    :type payload: ResetPasswordRequestSchema
    :return: A dictionary containing the ID of the user account for which
    the password reset request was sent.
    :rtype: dict
    """
    result = user_account_controller.reset_password_request(obj_data=payload.dict())
    return result


@account_router.post(
    "/password/reset", response_model=UserAccountIdSchema, responses=query_responses
)
def reset_password(payload: ResetPasswordSchema) -> dict:
    """
    Resets the password for the specified user account.

    :param payload: The payload containing the necessary data for the password reset.
    :type payload: ResetPasswordSchema
    :return: A dictionary containing the ID of the user
    account for which the password was reset.
    :rtype: dict
    """
    result = user_account_controller.reset_password(obj_data=payload.dict())
    return result


@account_router.get(
    "/password/change-request",
    response_model=UserAccountIdSchema,
    responses=query_responses,
)
def change_password_request(
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.user.value])
    ),
) -> dict:
    """
    Sends a request to change the password for the authenticated user.

    :return: A dictionary containing the ID of the user account
    for which the password change request was sent.
    :rtype: dict
    """
    result = user_account_controller.change_password_request(auth_user=current_user)
    return result


@account_router.post(
    "/password/change", response_model=UserAccountIdSchema, responses=query_responses
)
def change_password(
    payload: ChangePasswordSchema,
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(roles=[AccountRoleEnum.user.value])
    ),
) -> Dict:
    """
    Changes the password for the authenticated user.

    :param payload: The payload containing the old and new passwords.
    :type payload: ChangePasswordSchema
    :return: A dictionary containing the ID of the
    user account for which the password was changed.
    :rtype: Dict
    """
    result = user_account_controller.change_password(
        auth_user=current_user, obj_data=payload.dict()
    )
    return result


@account_router.delete(
    "", status_code=status.HTTP_204_NO_CONTENT, responses=query_responses
)
def deactivate_account(
    current_user=Depends(  # noqa
        KeycloakJwtAuthentication(
            roles=[
                AccountRoleEnum.user.value,
                AccountRoleEnum.admin.value,
                AccountRoleEnum.super_admin.value,
            ]
        )
    ),  # noqa
) -> None:
    """
    Deactivates the account of the authenticated user.

    :return: None
    :rtype: None
    """
    user_account_controller.deactivate_account(auth_user=current_user)
    return None


@account_router.post(
    "/otp", response_model=UserAccountIdSchema, responses=query_responses
)
def send_one_time_password(payload: SendOtpSchema) -> dict:
    """
    Sends a one-time password to the specified user account.

    :param payload: The payload containing the necessary data to send the OTP.
    :type payload: SendOtpSchema

    :return: A dictionary containing the ID of the user account.
    :rtype: dict
    """
    result = user_account_controller.send_one_time_password(obj_data=payload.dict())
    return result


@account_router.post(
    "/otp/confirm", response_model=ConfirmOtpResponseSchema, responses=query_responses
)
def confirm_one_time_password(payload: ConfirmOtpSchema) -> dict:
    """
    Confirms the one-time password entered by the user.

    :param payload: The payload containing the OTP confirmation data.
    :type payload: ConfirmOtpSchema

    :return: A dictionary containing the ID of the user account.
    :rtype: dict
    """
    result = user_account_controller.confirm_one_time_password(obj_data=payload.dict())
    return result
