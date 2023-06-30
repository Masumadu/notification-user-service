from typing import Dict

from fastapi import APIRouter

from app.controllers.user_account_controller import UserAccountController
from app.utils import query_responses

account_router = APIRouter()
account_base_url = "/api/v1/users"


@account_router.get("/", responses=query_responses)
def get_all_accounts() -> Dict:
    """
    Method for retrieving all accounts in the system based on the provided queries

    :return: A dictionary containing the status of the operation
    :rtype: dict
    :raises: None
    """

    UserAccountController.get_all_accounts()

    return {"status": "success"}


@account_router.post("/register", responses=query_responses)
def register_user() -> Dict:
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

    return {"id": "string"}


@account_router.post("/verify/{token}", responses=query_responses)
def verify_account(token: str) -> Dict:
    """
    Verify user account based on the provided token.

    :param token: The verification token associated with the user account.
    :type token: str

    :return: A dictionary containing the verification result.
    :rtype: dict

    :raises HTTPException: If the verification fails or the token is invalid.
    """

    UserAccountController.verify_account(token)

    verification_result = {
        "status": "success",
        "message": "Account successfully verified.",
    }

    return verification_result


@account_router.post("/login", responses=query_responses)
def login_user() -> Dict:
    """
    Register a new user account.

    :param payload: The user registration payload.
    :type payload: UserRegistrationPayload

    :return: The registration response containing the user ID, access token, and refresh token.
    :rtype: UserRegistrationResponse

    :raises HTTPException: If the registration fails or the payload is invalid.
    """

    UserAccountController.login_user()

    login_details = {
        "id": "string",
        "access_token": "string",
        "refresh_token": "string",
    }
    return login_details


@account_router.post("/otp", responses=query_responses)
def one_time_password() -> Dict:
    """
    Send a one-time password (OTP) to the user.

    :param payload: The OTP payload containing user information.
    :type payload: SendOTPPayload

    :return: The OTP response containing the OTP ID.
    :rtype: SendOTPResponse
    """
    UserAccountController.send_one_time_password()
    return {"id": "string"}


@account_router.post("/otp/confirm", responses=query_responses)
def confirm_one_time_password() -> Dict:
    """
    Confirm the one-time password (OTP) for a user.

    :param payload: The OTP confirmation payload.
    :type payload: ConfirmOTPPayload

    :return: The confirmation response containing the ID and security token.
    :rtype: ConfirmOTPResponse
    """
    UserAccountController.confirm_one_time_password()
    return {"id": "string", "sec_token": "string"}


@account_router.post("/profile/individual", responses=query_responses)
def setup_individual_profile() -> Dict:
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
    return {"id": "string"}


@account_router.post("/profile/business", responses=query_responses)
def setup_business_profile() -> Dict:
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
    return {"id": "string"}


@account_router.post("/password/reset", responses=query_responses)
def reset_password() -> Dict:
    """
    Reset the password for a user.

    :param payload: The password reset payload.
    :type payload: ResetPasswordPayload

    :return: The password reset response containing the user ID.
    :rtype: ResetPasswordResponse
    """
    UserAccountController.reset_password()
    return {"id": "string"}


@account_router.get("/api-keyapi-key", responses=query_responses)
def generate_api_key() -> Dict:
    """
    Generate an API key.

    :param authorization: The bearer token for authentication.
    :type authorization: str

    :return: The API key response containing the generated API key.
    :rtype: GenerateAPIKeyResponse
    """
    UserAccountController.generate_api_key()
    return {"api_key": "string"}


@account_router.get("/api-key/toggle-status", responses=query_responses)
def toggle_api_key_status() -> Dict:
    """
    Enable or disable an API key.

    :param authorization: The bearer token for authentication.
    :type authorization: str

    :return: The API key status response indicating the updated status.
    :rtype: APIKeyToggleStatusResponse
    """
    UserAccountController.toggle_api_key_status()
    return {"api_key_status": "string"}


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
def change_password_request() -> Dict:
    """
    Request a change of password.

    :param authorization: The bearer token for authentication.
    :type authorization: str

    :return: The change password request response containing the user ID.
    :rtype: ChangePasswordRequestResponse
    """
    UserAccountController.change_password_request()
    return {"id": "string"}


@account_router.get("/password/reset-request", responses=query_responses)
def reset_password_request() -> Dict:
    """
    Request a reset of password

    :return: The reset password request response containing the user ID.
    :rtype: ResetPasswordRequestResponse
    """
    UserAccountController.reset_password_request()
    return {"id": "string"}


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
def refresh_access_token() -> Dict:
    """
    Refresh the access token for the specified user account.

    :param payload: The refresh token request payload.
    :type payload: RefreshTokenRequest

    :return: The refresh token response containing the new access token and refresh token.
    :rtype: RefreshTokenResponse
    """
    UserAccountController.refresh_access_token()
    return {"id": "string", "access_token": "string", "refresh_token": "string"}


@account_router.get("/profile", responses=query_responses)
def get_profile() -> Dict:
    """
    Retrieve the user's profile.

    :param authorization: The bearer token for authentication.
    :type authorization: str

    :return: The profile response containing the user's profile details.
    :rtype: ProfileResponse
    """
    UserAccountController.get_profile()
    return {"profile": "response"}


@account_router.get("/{user_id}", responses=query_responses)
def get_account(user_id: str):
    """
    Retrieve a single user account from the system.

    :param user_id: The ID of the user account to retrieve.
    :type user_id: str
    :param authorization: The bearer token for authentication.
    :type authorization: str

    :return: The account response containing the user account details.
    :rtype: AccountResponse
    """
    UserAccountController.get_account()
    return {"account": "account_details"}
