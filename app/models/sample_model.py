import uuid

import sqlalchemy as sa
from fastapi_pagination.ext.sqlalchemy import paginate

from app import constants
from app.core.database import Base, get_db_session
from app.enums import SortResultEnum, StatusEnum
from app.utils import GUID


class SampleModel(Base):
    __tablename__ = "sample_table"
    id = sa.Column(GUID, primary_key=True, default=uuid.uuid4)
    name = sa.Column(sa.String, nullable=False)
    country = sa.Column(sa.String, nullable=False)
    agent = sa.Column(sa.String, nullable=False)
    date = sa.Column(
        sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
    )
    balance = sa.Column(sa.Numeric(10, 2), nullable=False)
    status = sa.Column(
        sa.Enum(StatusEnum, name="status"),
        default=StatusEnum.proposal,
        nullable=False,
    )
    verified = sa.Column(sa.Boolean, nullable=False, default=False)
    is_deleted = sa.Column(sa.Boolean, nullable=False, default=False)

    @classmethod
    def obj_pagination(cls, search: str, filter_param, sort_in, sort_by, pagination):
        with get_db_session() as db_session:
            # reminder: build a query based on the search argument
            search_query = cls.search(keyword=search, db_session=db_session)
            # reminder: apply filters to the search query
            filter_query = cls.filter(
                query_result=search_query, filter_param=filter_param
            )
            # reminder: apply sorting to the filtered query
            sort_query = cls.sort(
                query_result=filter_query, sort_in=sort_in, sort_by=sort_by
            )
            # reminder: apply pagination to the query
            paginated_result = cls.paginate(
                query_result=sort_query, pagination=pagination
            )
        return paginated_result

    @classmethod
    def search(cls, keyword: str, db_session):
        result = db_session.query(SampleModel).filter(
            sa.or_(
                SampleModel.name.ilike(f"%{keyword}%"),
                SampleModel.country.ilike(f"%{keyword}%"),
                SampleModel.agent.ilike(f"%{keyword}%"),
                sa.cast(SampleModel.balance, sa.String).ilike(f"%{keyword}%"),
                sa.cast(SampleModel.status, sa.String).ilike(f"%{keyword}%"),
            )
        )

        return result

    @classmethod
    def filter(cls, query_result, filter_param: dict):
        assert isinstance(filter_param, dict), constants.ASSERT_DICT_OBJECT

        result = query_result.filter_by(**filter_param)

        return result

    @classmethod
    def sort(cls, query_result, sort_in: SortResultEnum, sort_by: str):
        assert query_result, constants.ASSERT_NULL_OBJECT
        assert sort_in, constants.ASSERT_NULL_OBJECT

        if sort_by and hasattr(SampleModel, sort_by):
            if sort_in == SortResultEnum.asc:
                query_result = query_result.order_by(
                    sa.asc(getattr(SampleModel, sort_by))
                )
            else:
                query_result = query_result.order_by(
                    sa.desc(getattr(SampleModel, sort_by))
                )
        return query_result

    @classmethod
    def paginate(cls, query_result, pagination):
        assert query_result, constants.ASSERT_NULL_OBJECT

        result = paginate(query_result, params=pagination)

        return result
