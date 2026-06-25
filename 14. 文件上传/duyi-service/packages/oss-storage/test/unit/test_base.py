from abc import ABC
from dataclasses import fields

import pytest

from oss_storage.base import AbstractStorage, KeyStrategy, UploadPolicy

pytestmark = pytest.mark.smoke


class TestUploadPolicy:
    def test_fields(self):
        field_names = {f.name for f in fields(UploadPolicy)}
        assert field_names == {"upload_url", "object_key", "expires_in", "max_size"}

    def test_defaults(self):
        p = UploadPolicy(
            upload_url="https://example.com/upload",
            object_key="test/key.jpg",
            expires_in=1800,
        )
        assert p.max_size is None

    def test_with_constraints(self):
        p = UploadPolicy(
            upload_url="https://example.com/upload",
            object_key="test/key.jpg",
            expires_in=1800,
            max_size=10485760,
        )
        assert p.max_size == 10485760

    def test_creation(self):
        p = UploadPolicy(
            upload_url="https://example.com/upload",
            object_key="test/key.jpg",
            expires_in=1800,
        )
        assert p.upload_url == "https://example.com/upload"
        assert p.object_key == "test/key.jpg"
        assert p.expires_in == 1800


class TestKeyStrategy:
    def test_is_abstract(self):
        assert issubclass(KeyStrategy, ABC)

    def test_generate_is_abstract(self):
        with pytest.raises(TypeError):
            KeyStrategy()  # type: ignore[abstract]


class TestAbstractStorage:
    def test_default_strategy_is_date_uuid(self):
        """实例化子类时默认使用 DateUUIDStrategy"""
        from oss_storage.strategies import DateUUIDStrategy

        class _DummyStorage(AbstractStorage):
            async def _generate_upload_url(
                self, object_key, *, content_type=None, expires=3600, max_size=None,
            ):
                return UploadPolicy(
                    upload_url="",
                    object_key=object_key,
                    expires_in=expires,
                    max_size=max_size,
                )

            def get_public_url(self, object_key):
                return f"https://example.com/{object_key}"

            async def delete(self, object_key):
                pass

            async def exists(self, object_key):
                return True

        storage = _DummyStorage()
        assert isinstance(storage._key_strategy, DateUUIDStrategy)

    def test_custom_strategy(self):
        from oss_storage.strategies import FlatTokenStrategy

        class _DummyStorage(AbstractStorage):
            def __init__(self):
                super().__init__(key_strategy=FlatTokenStrategy())

            async def _generate_upload_url(
                self, object_key, *, content_type=None, expires=3600, max_size=None,
            ):
                return UploadPolicy(
                    upload_url="",
                    object_key=object_key,
                    expires_in=expires,
                    max_size=max_size,
                )

            def get_public_url(self, object_key):
                return f"https://example.com/{object_key}"

            async def delete(self, object_key):
                pass

            async def exists(self, object_key):
                return True

        storage = _DummyStorage()
        assert isinstance(storage._key_strategy, FlatTokenStrategy)

    @pytest.mark.asyncio
    async def test_generate_upload_url_passes_constraints(self):
        """generate_upload_url 将 max_size 透传给子类"""

        class _SpyStorage(AbstractStorage):
            def __init__(self):
                super().__init__()
                self.last_kwargs = {}

            async def _generate_upload_url(
                self, object_key, *, content_type=None, expires=3600, max_size=None,
            ):
                self.last_kwargs = {
                    "object_key": object_key,
                    "content_type": content_type,
                    "expires": expires,
                    "max_size": max_size,
                }
                return UploadPolicy(
                    upload_url="",
                    object_key=object_key,
                    expires_in=expires,
                    max_size=max_size,
                )

            def get_public_url(self, object_key):
                return f"https://example.com/{object_key}"

            async def delete(self, object_key):
                pass

            async def exists(self, object_key):
                return True

        storage = _SpyStorage()
        await storage.generate_upload_url(
            "photo.jpg",
            content_type="image/jpeg",
            expires=600,
            max_size=5242880,
        )
        assert storage.last_kwargs["content_type"] == "image/jpeg"
        assert storage.last_kwargs["expires"] == 600
        assert storage.last_kwargs["max_size"] == 5242880
