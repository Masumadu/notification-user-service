from app.core.repository import SQLBaseRepository
from app.models import IndividualAccountModel


class IndividualAccountRepository(SQLBaseRepository):
    """
    Repository class for IndividualAccountModel.

    :param SQLBaseRepository: The base repository class for SQL operations.
    :type SQLBaseRepository: class
    :ivar model: The IndividualAccountModel class to be used for database operations.
    :vartype model: class
    """

    model = IndividualAccountModel
