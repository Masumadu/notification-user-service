from dataclasses import dataclass

from app.services import ObjectStorageService


@dataclass
class MockObjectStorage(ObjectStorageService):
    def pre_signed_get(self, *arg, **kwargs):
        pre_signed_get = "https://server.url:port/bucket-name/46fe38d8-70ef-44ea-9c91-f77a67bc1c6d.png?AWSAccessKeyId=S63I9MN2UB43276SLAEY&Signature=paF1YlruiylCOadaZvXp2%2BYI5z4%3D&Expires=1653652111"  # noqa
        return pre_signed_get

    def pre_signed_post(self, *arg, **kwargs):
        return self.pre_signed_get()

    def upload(self, *args, **kwargs):
        return True

    def download(self, *args, **kwargs):
        return True

    def list(self):
        return []

    def delete(self, *args):
        return True
