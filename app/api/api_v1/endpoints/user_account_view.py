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
