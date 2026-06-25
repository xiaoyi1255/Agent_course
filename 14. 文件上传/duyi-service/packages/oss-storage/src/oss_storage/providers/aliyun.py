import asyncio

import oss2
from oss2 import Auth, Bucket

from oss_storage.base import AbstractStorage, KeyStrategy, UploadPolicy
from oss_storage.exceptions import DeleteError


class AliyunStorage(AbstractStorage):
    """阿里云 OSS 存储实现"""

    def __init__(
        self,
        endpoint: str,
        access_key_id: str,
        access_key_secret: str,
        bucket_name: str,
        *,
        bucket_domain: str | None = None,
        key_strategy: KeyStrategy | None = None,
    ):
        super().__init__(key_strategy=key_strategy)
        auth = Auth(access_key_id, access_key_secret)
        self._bucket = Bucket(auth, endpoint, bucket_name)
        self._bucket_domain = bucket_domain or f"{bucket_name}.{endpoint}"

    async def _generate_upload_url(
        self,
        object_key: str,
        *,
        content_type: str | None = None,
        expires: int = 3600,
        max_size: int | None = None,
    ) -> UploadPolicy:
        headers = {}
        if content_type:
            headers["Content-Type"] = content_type
        if max_size is not None:
            headers["x-oss-meta-max-size"] = str(max_size)

        upload_url = await asyncio.to_thread(
            self._bucket.sign_url, "PUT", object_key, expires, headers=headers
        )

        return UploadPolicy(
            upload_url=upload_url,
            object_key=object_key,
            expires_in=expires,
            max_size=max_size,
        )

    def get_public_url(self, object_key: str) -> str:
        return f"https://{self._bucket_domain}/{object_key}"

    async def delete(self, object_key: str) -> None:
        try:
            await asyncio.to_thread(self._bucket.delete_object, object_key)
        except oss2.exceptions.NoSuchKey:
            pass
        except oss2.exceptions.OssError as e:
            raise DeleteError(str(e))

    async def exists(self, object_key: str) -> bool:
        return await asyncio.to_thread(self._bucket.object_exists, object_key)
