from app.core.repository import SQLBaseRepository
from app.models import SmsDeliveryReportModel


class SmsDeliveryReportRepository(SQLBaseRepository):
    """
    Repository class for SmsDeliveryReportModel.

    :param SQLBaseRepository: The base repository class for SQL operations.
    :type SQLBaseRepository: class
    :ivar model: The SmsDeliveryReportModel class to be used for database operations.
    :vartype model: class
    """

    model = SmsDeliveryReportModel
