from typing import Dict

from fastapi import APIRouter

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

    return {"id": "string"}
