import inspect
from dataclasses import dataclass

import boto3
from botocore.client import Config
from botocore.exceptions import ClientError, ConnectionError

from app import constants
from app.core.exceptions import AppException
from app.core.log import get_error_context, get_full_class_name
from app.core.service_interfaces import StorageServiceInterface
from config import settings


@dataclass
class ObjectStorageService(StorageServiceInterface):
    """
    This class is an intermediary between this service and the object storage service
    It makes api calls to the server on behalf of the application.
    """

    boto3_config = Config(retries={"max_attempts": 3})
    s3_client = boto3.client(
        "s3",
        aws_access_key_id=settings.object_storage_access_key,
        aws_secret_access_key=settings.object_storage_secret_key,
        endpoint_url=settings.object_storage_url,
        config=boto3_config,
    )

    def pre_signed_post(self, key: str):
        assert key, constants.ASSERT_OBJECT_IS_NULL

        response = self.object_storage_request(
            method="generate_presigned_post",
            kwarg={"Bucket": settings.object_storage_bucket, "Key": key},
        )
        return response

    def pre_signed_get(self, key: str):
        assert key, constants.ASSERT_OBJECT_IS_NULL

        response = self.object_storage_request(
            method="generate_presigned_url",
            arg="get_object",
            kwarg={"Params": {"Bucket": settings.object_storage_bucket, "Key": key}},
        )
        return response

    def upload(self, key: str, file):
        assert key, constants.ASSERT_OBJECT_IS_NULL
        assert file, constants.ASSERT_OBJECT_IS_NULL

        self.object_storage_request(
            method="put_object",
            kwarg={"Body": file, "Bucket": settings.object_storage_bucket, "Key": key},
        )
        return key

    def download(self, key: str):
        assert key, constants.ASSERT_OBJECT_IS_NULL

        self.object_storage_request(
            method="download_file",
            kwarg={
                "Bucket": settings.object_storage_bucket,
                "Key": key,
                "Filename": key,
            },
        )
        return key

    def view(self, key: str):
        assert key, constants.ASSERT_OBJECT_IS_NULL

        response = self.object_storage_request(
            method="list_objects", kwarg={"Bucket": settings.object_storage_bucket}
        )
        contents = response.get("Contents")
        for obj in contents:
            if key == obj.get("Key"):
                return obj
        return None

    def list(self):
        response = self.object_storage_request(
            method="list_objects", kwarg={"Bucket": settings.object_storage_bucket}
        )
        contents = response.get("Contents")
        return contents if contents else None

    def delete(self, obj_id):
        assert obj_id, "missing id of object to delete"

        response = self.object_storage_request(
            method="delete_object",
            kwarg={"Bucket": settings.object_storage_bucket, "Key": obj_id},
        )
        return response

    def object_storage_request(self, method, kwarg: dict, arg=None):
        try:
            if arg:
                response = getattr(self.s3_client, method)(arg, **kwarg)
            else:
                response = getattr(self.s3_client, method)(**kwarg)
        except ClientError as exc:
            raise AppException.InternalServerException(
                error_message="invalid storage object operation",
                context=get_error_context(
                    exc_class=get_full_class_name(exc),
                    module=__name__,
                    method=inspect.currentframe().f_code.co_name,
                    calling_module=inspect.stack()[1],
                    calling_method=inspect.currentframe().f_back.f_code.co_name,
                    error=exc,
                ),
            )
        except ConnectionError as exc:
            raise AppException.InternalServerException(
                error_message="error connecting to object storage server",
                context=get_error_context(
                    exc_class=get_full_class_name(exc),
                    module=__name__,
                    method=inspect.currentframe().f_code.co_name,
                    calling_module=inspect.stack()[1],
                    calling_method=inspect.currentframe().f_back.f_code.co_name,
                    error=exc,
                ),
            )
        return response
