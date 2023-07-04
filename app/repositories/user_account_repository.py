from app.core.repository import SQLBaseRepository
from app.models import UserAccountModel
from app.services import RedisService


class UserAccountRepository(SQLBaseRepository):
    """
    Repository class for UserAccountModel.

    :param SQLBaseRepository: The base repository class for SQL operations.
    :type SQLBaseRepository: class
    :ivar model: The UserAccountModel class to be used for database operations.
    :vartype model: class
    """

    model = UserAccountModel

    def __init__(self, redis_service: RedisService):
        self.redis_service = redis_service
        super().__init__()
        #     cache_object(
        #         obj_data=order_details,
        #         obj_schema=self.retail_order_schema,
        #         redis_instance=self.redis_service,
        #         cache_key=SINGLE_RECORD_CACHE_KEY.format(db_server_obj.order_id),
        #         exp=60 * 60 * 24 * 3,
        #     )
        #     return db_server_obj
        # except HTTPException:
        #     return db_server_obj
