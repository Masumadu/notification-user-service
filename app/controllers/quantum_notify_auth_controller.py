from quantum_notify_auth.util import encrypt_string
from app import constants
from app.core.exceptions import AppException
from app.core.notifications import Notifier
from app.models import UserAccountModel
from app.repositories import UserAccountRepository


class QuantumNotifyAuthController(Notifier):
    def __init__(self, user_account_repository: UserAccountRepository):
        self.user_account_repository = user_account_repository

    def get_account(self, obj_id: str) -> UserAccountModel:
        assert obj_id, constants.ASSERT_OBJECT_IS_NULL

        try:
            return self.user_account_repository.get_by_id(obj_id)
        except AppException.NotFoundException:
            raise AppException.NotFoundException(error_message="account not found")

    def get_account_by_api_key(self, api_key: str) -> UserAccountModel:
        assert api_key, constants.ASSERT_OBJECT_IS_NULL

        try:
            _, _, encrypted_string = encrypt_string(api_key)
            result = self.user_account_repository.find(
                filter_param={"api_key": UserAccountModel.hash_apikey(value=api_key)}
            )
            self.user_account_repository.cache_object(
                obj_in=result, key=encrypted_string
            )
            return result
        except AppException.NotFoundException:
            raise AppException.NotFoundException(error_message="account not found")
