from app.core.repository import SQLBaseRepository
from app.models import AccountRoleModel


class AccountRoleRepository(SQLBaseRepository):
    """
    Repository class for UserAccountModel.

    :param SQLBaseRepository: The base repository class for SQL operations.
    :type SQLBaseRepository: class
    :ivar model: The UserAccountModel class to be used for database operations.
    :vartype model: class
    """

    model = AccountRoleModel
