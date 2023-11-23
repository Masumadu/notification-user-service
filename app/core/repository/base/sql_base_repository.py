from typing import Dict, List

import sqlalchemy as sa
from fastapi_pagination import Params
from fastapi_pagination.ext.sqlalchemy import paginate
from sqlalchemy import inspect
from sqlalchemy.orm import Query

from app.core.database import Base, get_db_session
from app.core.exceptions import AppException
from app.enums import SortOrderEnum

from .crud_repository_interface import CRUDRepositoryInterface


class SQLBaseRepository(CRUDRepositoryInterface):
    model: Base

    def __init__(self):
        """
        Base class to be inherited by all repositories. This class comes with
        base crud functionalities attached

        :param model: base model of the class to be used for queries
        """
        self.table = inspect(self.model)

    def index(
        self,
        columns: List[str] = None,
        paginate_data: bool = False,
        page_params: Params = None,
    ) -> [Base]:
        """

        :return: {list} returns a list of objects of type model
        """
        with get_db_session() as db_session:
            if not columns:
                query = db_session.query(self.model)
            else:
                query = db_session.query(self.model).with_entities(
                    *self._query_columns(columns)
                )
            return self._result(
                query=query, paginated=paginate_data, page_params=page_params
            )

    def create(self, obj_in) -> Base:
        """

        :param obj_in: the data you want to use to create the model
        :return: {object} - Returns an instance object of the model passed
        """
        assert obj_in, "Missing data to be saved"

        with get_db_session() as db_session:
            obj_data = dict(obj_in)
            db_obj = self.model(**obj_data)
            db_session.add(db_obj)
            db_session.commit()
            db_session.refresh(db_obj)
        return db_obj

    def update_by_id(self, obj_id, obj_in) -> Base:
        """
        :param obj_id: {int} id of object to update
        :param obj_in: {dict} update data. This data will be used to update
        any object that matches the id specified
        :return: model_object - Returns an instance object of the model passed
        """
        assert obj_id, "Missing id of object to update"
        assert obj_in, "Missing update data"
        assert isinstance(obj_in, dict), "Update data should be a dictionary"

        db_obj = self.find_by_id(obj_id)
        with get_db_session() as db_session:
            for field in obj_in:
                if hasattr(db_obj, field):
                    setattr(db_obj, field, obj_in[field])
            db_session.add(db_obj)
            db_session.commit()
            db_session.refresh(db_obj)
        return db_obj

    def update(self, filter_params, obj_in):
        """
        :param filter_params: {dict}
        :param obj_in: {dict}
        :return: model_object - Returns an instance object of the model passed
        """
        db_obj = self.find(filter_params)
        with get_db_session() as db_session:
            for field in obj_in:
                if hasattr(db_obj, field):
                    setattr(db_obj, field, obj_in[field])
            db_session.add(db_obj)
            db_session.commit()
            db_session.refresh(db_obj)
        return db_obj

    def delete_by_id(self, obj_id):
        """
        :param obj_id:
        :return:
        """

        db_obj = self.find_by_id(obj_id)
        with get_db_session() as db_session:
            db_session.delete(db_obj)
            db_session.commit()
        return None

    def delete(self, filter_params: dict):
        """
        :param filter_params:
        :return:
        """

        db_obj = self.find(filter_params)
        with get_db_session() as db_session:
            db_session.delete(db_obj)
            db_session.commit()
        return None

    def find_by_id(self, obj_id) -> Base:
        """
        returns an object matching the specified id if it exists in the database
        :param obj_id: id of object to query
        :return: model_object - Returns an instance object of the model passed
        """
        assert obj_id, "Missing id of object for querying"

        with get_db_session() as db_session:
            db_obj = db_session.query(self.model).get(obj_id)
            if not db_obj:
                raise AppException.NotFoundException(error_message=None)
        return db_obj

    def find(self, filter_param: dict, columns: List[str] = None) -> Base:
        """
        This method returns the first object that matches the query parameters specified
        :param filter_param {dict}. Parameters to be filtered by
        :param columns {dict}. Columns to be returned
        """
        assert filter_param, "Missing filter parameters"
        assert isinstance(
            filter_param, dict
        ), "Filter parameters should be of type dictionary"
        with get_db_session() as db_session:
            if not columns:
                db_obj = db_session.query(self.model).filter_by(**filter_param).first()
            else:
                db_obj = (
                    db_session.query(self.model)
                    .with_entities(*self._query_columns(columns))
                    .filter_by(**filter_param)
                    .first()
                )
            if not db_obj:
                raise AppException.NotFoundException(error_message=None)
        return db_obj

    def find_all(
        self,
        filter_param: dict,
        columns: List[str] = None,
        paginate_data: bool = False,
        page_params: Params = None,
    ) -> Base:
        """
        This method returns all objects that matches the query
        parameters specified
        """
        assert isinstance(
            filter_param, dict
        ), "Filter parameters should be of type dictionary"

        with get_db_session() as db_session:
            if not columns:
                db_obj = db_session.query(self.model).filter_by(**filter_param)
            else:
                db_obj = (
                    db_session.query(self.model)
                    .with_entities(*self._query_columns(columns))
                    .filter_by(**filter_param)
                )
            return self._result(
                query=db_obj, paginated=paginate_data, page_params=page_params
            )

    def find_in(
        self,
        contains: Dict[str, List[str]],
        columns: List[str] = None,
        search: str = None,
        filter_params: dict = None,
        sort_column: str = None,
        sort_order: SortOrderEnum = None,
        paginate_data: bool = False,
        page_params: Params = None,
    ) -> Base:
        _in_clause = set()
        for col, value in contains.items():
            _in_clause.add(getattr(self.model, col).in_(value))
        with get_db_session() as db_session:
            if not columns:
                db_obj = db_session.query(self.model).filter(*_in_clause)
            else:
                db_obj = (
                    db_session.query(self.model)
                    .with_entities(*self._query_columns(columns))
                    .filter(*_in_clause)
                )
            if not db_obj:
                raise AppException.NotFoundException(error_message=None)
        return self._result(
            query=db_obj, paginated=paginate_data, page_params=page_params
        )

    def search(
        self,
        keyword: str,
        columns: List[str] = None,
        paginate_data: bool = False,
        page_params: Params = None,
    ):
        with get_db_session() as db_session:
            if not columns:
                search_query = db_session.query(self.model).filter(
                    sa.or_(*self._build_search_query(keyword))
                )
            else:
                search_query = (
                    db_session.query(self.model)
                    .with_entities(*self._query_columns(columns))
                    .filter(sa.or_(*self._build_search_query(keyword)))
                )
            return self._result(
                query=search_query, paginated=paginate_data, page_params=page_params
            )

    def _build_search_query(self, keyword: str):
        search_query = []
        for column in self.table.columns:
            if self._is_string_column(column) and keyword:
                search_query.append(
                    getattr(self.model, column.name).ilike(f"%{keyword}%")
                )
        return search_query

    # noinspection PyMethodMayBeStatic
    def _is_string_column(self, column):
        return type(column.type) in [sa.String, sa.Text, sa.Column]

    def sort(
        self,
        column_name: str = None,
        sort_order: SortOrderEnum = None,
        paginate_data: bool = False,
        page_params: Params = None,
    ):
        with get_db_session() as db_session:
            sort_query = db_session.query(self.model).order_by(
                self._get_sort_order(sort_order=sort_order, sort_column=column_name)
            )
            return self._result(
                query=sort_query, paginated=paginate_data, page_params=page_params
            )

    def _get_sort_order(self, sort_order: SortOrderEnum, sort_column: str):
        if sort_order == SortOrderEnum.asc and sort_column:
            return sa.asc(
                getattr(
                    self.model,
                    self._is_column_available(column_name=sort_column.strip()),
                )
            )
        elif sort_order == SortOrderEnum.desc and sort_column:
            return sa.desc(
                getattr(
                    self.model,
                    self._is_column_available(column_name=sort_column.strip()),
                )
            )
        return None

    def _is_column_available(self, column_name: str):
        if column_name in self.table.columns.keys():
            return column_name
        raise AppException.BadRequestException(
            error_message=f"column {column_name} does not exist"
        )

    def search_filter_sort(
        self,
        search: str = None,
        filter_params: dict = None,
        contains: Dict[str, List[str]] = None,
        columns: List[str] = None,
        sort_column: str = None,
        sort_order: SortOrderEnum = None,
        paginate_data: bool = False,
        page_params: Params = None,
    ):
        with get_db_session() as db_session:
            if columns:
                result = (
                    db_session.query(self.model)
                    .with_entities(*self._query_columns(attrs=columns))
                    .filter(*self._in_columns(contains))
                    .filter(sa.or_(*self._build_search_query(keyword=search)))
                    .filter_by(**filter_params)
                    .order_by(
                        self._get_sort_order(
                            sort_order=sort_order, sort_column=sort_column
                        )
                    )
                )
            else:
                result = (
                    db_session.query(self.model)
                    .filter(*self._in_columns(contains))
                    .filter(sa.or_(*self._build_search_query(keyword=search)))
                    .filter_by(**filter_params)
                    .order_by(
                        self._get_sort_order(
                            sort_order=sort_order, sort_column=sort_column
                        )
                    )
                )
            return self._result(
                query=result, paginated=paginate_data, page_params=page_params
            )

    def _in_columns(self, contains: Dict[str, List[str]]) -> Base:
        in_clause = set()
        contains = contains or {}
        for col, value in contains.items():
            in_clause.add(getattr(self.model, col).in_(value))
        return in_clause

    def _query_columns(self, attrs: List[str]):
        columns = set()
        attrs = attrs or []
        for attr in attrs:
            self._is_column_available(attr)
            columns.add(getattr(self.model, attr))
        return columns

    # noinspection PyMethodMayBeStatic
    def _result(self, query: Query, paginated: bool = False, page_params: Params = None):
        if paginated and page_params:
            return paginate(query, params=page_params)
        return query.all()
