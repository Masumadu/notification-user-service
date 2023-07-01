from typing import Dict

from fastapi import APIRouter

from app.schema.user_account_schema import (
    AccountsDetails,
    APIKeyResponse,
    APIKeyToggleStatusResponse,
    BusinessProfileSetupPayload,
    BusinessProfileSetupResponse,
    ChangePasswordRequest,
    ChangePasswordRequestResponse,
    IndividualProfileSetupPayload,
    IndividualProfileSetupResponse,
    OTPConfirmationPayload,
    OTPConfirmationResponse,
    RefreshTokenRequest,
    RefreshTokenResponse,
    ResetPasswordPayload,
    ResetPasswordRequest,
    ResetPasswordRequestResponse,
    ResetPasswordResponse,
    SendOTPPayload,
    SendOTPResponse,
    UserLoginPayload,
    UserLoginResponse,
    UserRegistrationPayload,
    VerificationResponse,
)
from app.controllers.user_account_controller import UserAccountController
from app.utils import query_responses

account_router = APIRouter()
account_base_url = "/api/v1/users"


@account_router.get("/", responses=query_responses)
def get_all_accounts() -> AccountsDetails:
    """
    Method for retrieving all accounts in the system based on the provided queries

    :return: A dictionary containing the status of the operation
    :rtype: dict
    :raises: None
    """
    
    UserAccountController.get_all_accounts()

    return AccountsDetails


@account_router.post("/register", responses=query_responses)
def register_user(payload: UserRegistrationPayload) -> AccountsDetails:
    """
    Register a new user account.

    :param phone: The user's phone number.
    :type phone: str
    :param email: The user's email address.
    :type email: str
    :param password: The user's password.
    :type password: str

    :return: The registration response containing the user ID.
    :rtype: UserRegistrationResponse
    """
    
    UserAccountController.register_user()

    response = AccountsDetails
    
    return response


@account_router.post("/verify/{token}", responses=query_responses)
def verify_account(token: str) -> VerificationResponse:
    """
    Verify user account based on the provided token.

    :param token: The verification token associated with the user account.
    :type token: str

    :return: A dictionary containing the verification result.
    :rtype: dict

    :raises HTTPException: If the verification fails or the token is invalid.
    """

    UserAccountController.verify_account(token)

    return VerificationResponse
  

@account_router.post("/login", responses=query_responses)
def login_user(payload: UserLoginPayload) -> UserLoginResponse:
    """
    Register a new user account.

    :param payload: The user registration payload.
    :type payload: UserRegistrationPayload

    :return: The registration response containing the user ID, access token, and refresh token.
    :rtype: UserRegistrationResponse

    :raises HTTPException: If the registration fails or the payload is invalid.
    """

    UserAccountController.login_user()

    return UserLoginResponse


@account_router.post("/otp", responses=query_responses)
def one_time_password(payload: SendOTPPayload) -> SendOTPResponse:
    """
    Send a one-time password (OTP) to the user.

    :param payload: The OTP payload containing user information.
    :type payload: SendOTPPayload

    :return: The OTP response containing the OTP ID.
    :rtype: SendOTPResponse
    """

    UserAccountController.send_one_time_password()
    
    return SendOTPResponse


@account_router.post("/otp/confirm", responses=query_responses)
def confirm_one_time_password(
    payload: OTPConfirmationPayload,
) -> OTPConfirmationResponse:
    """
    Confirm the one-time password (OTP) for a user.

    :param payload: The OTP confirmation payload.
    :type payload: ConfirmOTPPayload

    :return: The confirmation response containing the ID and security token.
    :rtype: ConfirmOTPResponse
    """
    
    UserAccountController.confirm_one_time_password()
    
    return OTPConfirmationResponse


@account_router.post("/profile/individual", responses=query_responses)
def setup_individual_profile(
    payload: IndividualProfileSetupPayload,
) -> IndividualProfileSetupResponse:
    """
    Set up an individual profile.

    :param payload: The individual profile setup payload.
    :type payload: IndividualProfileSetupPayload
    :param authorization: The bearer token for authentication.
    :type authorization: str

    :return: The profile setup response containing the profile ID.
    :rtype: IndividualProfileSetupResponse
    """

    UserAccountController.setup_individual_profile()
    
    return IndividualProfileSetupResponse


@account_router.post("/profile/business", responses=query_responses)
def setup_business_profile(
    payload: BusinessProfileSetupPayload,
) -> BusinessProfileSetupResponse:
    """
    Set up a business profile.

    :param payload: The business profile setup payload.
    :type payload: BusinessProfileSetupPayload
    :param authorization: The bearer token for authentication.
    :type authorization: str

    :return: The profile setup response containing the profile ID.
    :rtype: BusinessProfileSetupResponse
    """

    UserAccountController.setup_business_profile()
    
    return BusinessProfileSetupResponse


@account_router.post("/password/reset", responses=query_responses)
def reset_password(payload: ResetPasswordPayload) -> ResetPasswordResponse:
    """
    Reset the password for a user.

    :param payload: The password reset payload.
    :type payload: ResetPasswordPayload

    :return: The password reset response containing the user ID.
    :rtype: ResetPasswordResponse
    """

    UserAccountController.reset_password()
    
    return ResetPasswordResponse


@account_router.get("/api-keyapi-key", responses=query_responses)
def generate_api_key() -> APIKeyResponse:
    """
    Generate an API key.

    :param authorization: The bearer token for authentication.
    :type authorization: str

    :return: The API key response containing the generated API key.
    :rtype: GenerateAPIKeyResponse
    """

    UserAccountController.generate_api_key()
    
    return APIKeyResponse


@account_router.get("/api-key/toggle-status", responses=query_responses)
def toggle_api_key_status() -> APIKeyToggleStatusResponse:
    """
    Enable or disable an API key.

    :param authorization: The bearer token for authentication.
    :type authorization: str

    :return: The API key status response indicating the updated status.
    :rtype: APIKeyToggleStatusResponse
    """

    UserAccountController.toggle_api_key_status()
    
    return APIKeyToggleStatusResponse


@account_router.delete("/", responses=query_responses)
def deactivate_account():
    """
    Deactivate the user account.

    :param authorization: The bearer token for authentication.
    :type authorization: str

    :raises HTTPException: If the account deactivation fails.

    :return: None
    :rtype: None
    """
    UserAccountController.deactivate_account()
    
    return None


@account_router.post("/password/change", responses=query_responses)
def change_password() -> Dict:
    """
    Change the user's password.

    :param payload: The change password payload.
    :type payload: ChangePasswordPayload
    :param authorization: The bearer token for authentication.
    :type authorization: str

    :return: The change password response containing the user ID.
    :rtype: ChangePasswordResponse
    """
    UserAccountController.change_password()
    
    return {"id": "string"}


@account_router.get("/password/change-request", responses=query_responses)
def change_password_request(
    payload: ChangePasswordRequest,
) -> ChangePasswordRequestResponse:
    """
    Request a change of password.

    :param authorization: The bearer token for authentication.
    :type authorization: str

    :return: The change password request response containing the user ID.
    :rtype: ChangePasswordRequestResponse
    """

    UserAccountController.change_password_request()
    
    return ChangePasswordRequestResponse


@account_router.get("/password/reset-request", responses=query_responses)
def reset_password_request(
    payload: ResetPasswordRequest,
) -> ResetPasswordRequestResponse:
    """
    Request a reset of password

    :return: The reset password request response containing the user ID.
    :rtype: ResetPasswordRequestResponse
    """
    
    UserAccountController.reset_password_request()
    
    return ResetPasswordRequestResponse


@account_router.get("/rbac", responses=query_responses)
def role_based_access_control():
    """
    Perform Role Based Access Control (RBAC).

    :param payload: The RBAC request payload.
    :type payload: RBACRequest
    :param authorization: The bearer token for authentication.
    :type authorization: str

    :return: The RBAC response containing whether access is granted.
    :rtype: RBACResponse
    """
    UserAccountController.role_based_access_control()
    
    return None


@account_router.post("/refresh-token", responses=query_responses)
def refresh_access_token(payload: RefreshTokenRequest) -> RefreshTokenResponse:
    """
    Refresh the access token for the specified user account.

    :param payload: The refresh token request payload.
    :type payload: RefreshTokenRequest

    :return: The refresh token response containing the new access token and refresh token.
    :rtype: RefreshTokenResponse
    """

    UserAccountController.refresh_access_token()
    
    return RefreshTokenResponse


@account_router.get("/profile", responses=query_responses)
def get_profile() -> AccountsDetails:
    """
    Retrieve the user's profile.

    :param authorization: The bearer token for authentication.
    :type authorization: str

    :return: The profile response containing the user's profile details.
    :rtype: ProfileResponse
    """

    UserAccountController.get_profile()
    
    return AccountsDetails


@account_router.get("/{user_id}", responses=query_responses)
def get_user_account() -> AccountsDetails:
    """
    Retrieve the user's account.

    :param authorization: The bearer token for authentication.
    :type authorization: str

    :return: The profile response containing the user's profile details based on user_id.
    :rtype: ProfileResponse
    """

    UserAccountController.get_account()
    
    return AccountsDetails
  