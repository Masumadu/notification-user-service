from app.core.repository import SQLBaseRepository
from app.models import IndividualAccountModel


class IndividualAccountRepository(SQLBaseRepository):
    model = IndividualAccountModel
    object_name = "individual_account"
