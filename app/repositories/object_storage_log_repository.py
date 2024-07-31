from app.core.repository import SQLBaseRepository
from app.models import ObjectStorageLogModel


class ObjectStorageLogRepository(SQLBaseRepository):
    model = ObjectStorageLogModel
    object_name = "storage_log"
