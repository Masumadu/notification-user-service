import inspect
import os

import requests
from requests import RequestException, Response

from app.core.exceptions import AppException
from app.core.log import get_error_context, get_full_class_name


def create_directory(path: str, dir_name: str):
    dir_path = os.path.join(path, dir_name)
    return dir_path if os.path.exists(dir_path) else os.makedirs(dir_path)


def file_exist(path: str, file_name: str):
    file_path = os.path.join(path, file_name)
    return file_name if os.path.exists(file_path) else None


def http_request_with_exc_handler(url: str, method: str, **kwargs) -> Response:
    """
    Wrapper around requests.request that handles exceptions and returns a response object.
    """

    try:
        response = requests.request(method=method, url=url, **kwargs)
        if response.status_code >= 300:
            resp_content = (
                response.json()
                if response.headers.get("Content-Type") == "application/json"
                else response.text
            )
            raise AppException.InternalServerException(
                error_message=resp_content,
                context=get_error_context(
                    module=__name__,
                    method=inspect.currentframe().f_code.co_name,
                    calling_module=str(inspect.stack()[1]),
                    calling_method=inspect.currentframe().f_back.f_code.co_name,
                    error=resp_content,
                ),
            )
        return response
    except RequestException as exc:
        raise AppException.InternalServerException(
            error_message=f"request to {url} failed",
            context=get_error_context(
                exc_class=get_full_class_name(exc),
                module=__name__,
                method=inspect.currentframe().f_code.co_name,
                calling_module=inspect.stack()[1],
                calling_method=inspect.currentframe().f_back.f_code.co_name,
                error=f"request to {url} failed with error {exc}",
            ),
        )
