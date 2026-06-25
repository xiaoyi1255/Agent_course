from unittest.mock import MagicMock, patch

import pytest

from oss_storage.base import UploadPolicy
from oss_storage.exceptions import DeleteError
from oss_storage.providers.aliyun import AliyunStorage
from oss_storage.strategies import DateTokenStrategy

pytestmark = pytest.mark.smoke


class TestAliyunStorageInit:
    def test_default_bucket_domain(self):
        s = AliyunStorage(
            endpoint="oss-cn-hangzhou.aliyuncs.com",
            access_key_id="test-id",
            access_key_secret="test-secret",
            bucket_name="my-bucket",
        )
        assert s._bucket_domain == "my-bucket.oss-cn-hangzhou.aliyuncs.com"

    def test_custom_bucket_domain(self):
        s = AliyunStorage(
            endpoint="oss-cn-hangzhou.aliyuncs.com",
            access_key_id="test-id",
            access_key_secret="test-secret",
            bucket_name="my-bucket",
            bucket_domain="cdn.example.com",
        )
        assert s._bucket_domain == "cdn.example.com"

    def test_custom_key_strategy(self):
        strategy = DateTokenStrategy(prefix="test")
        s = AliyunStorage(
            endpoint="oss-cn-hangzhou.aliyuncs.com",
            access_key_id="test-id",
            access_key_secret="test-secret",
            bucket_name="my-bucket",
            key_strategy=strategy,
        )
        assert s._key_strategy is strategy


@pytest.fixture
def mock_bucket():
    with patch("oss_storage.providers.aliyun.Bucket") as MockBucket:
        mock = MagicMock()
        MockBucket.return_value = mock
        yield mock


@pytest.fixture
def storage(mock_bucket):
    return AliyunStorage(
        endpoint="oss-cn-hangzhou.aliyuncs.com",
        access_key_id="test-id",
        access_key_secret="test-secret",
        bucket_name="my-bucket",
    )


class TestGenerateUploadUrl:
    @pytest.mark.asyncio
    async def test_returns_upload_policy(self, storage, mock_bucket):
        mock_bucket.sign_url.return_value = "https://signed-url.example.com/put"

        policy = await storage.generate_upload_url("photo.jpg", content_type="image/jpeg")

        assert isinstance(policy, UploadPolicy)
        assert policy.upload_url == "https://signed-url.example.com/put"
        assert policy.expires_in == 3600

    @pytest.mark.asyncio
    async def test_calls_sign_url_with_correct_params(self, storage, mock_bucket):
        mock_bucket.sign_url.return_value = "https://signed-url.example.com/put"

        await storage.generate_upload_url("photo.jpg", content_type="image/jpeg", expires=600)

        mock_bucket.sign_url.assert_called_once()
        args, kwargs = mock_bucket.sign_url.call_args
        assert args[0] == "PUT"
        assert ".jpg" in args[1]
        assert args[2] == 600
        assert kwargs.get("headers") == {"Content-Type": "image/jpeg"}

    @pytest.mark.asyncio
    async def test_no_content_type(self, storage, mock_bucket):
        mock_bucket.sign_url.return_value = "https://signed-url.example.com/put"

        await storage.generate_upload_url("photo.jpg")

        args, kwargs = mock_bucket.sign_url.call_args
        assert kwargs.get("headers") == {}

    @pytest.mark.asyncio
    async def test_max_size_header(self, storage, mock_bucket):
        mock_bucket.sign_url.return_value = "https://signed-url.example.com/put"

        policy = await storage.generate_upload_url(
            "photo.jpg",
            max_size=10485760,
        )

        args, kwargs = mock_bucket.sign_url.call_args
        assert kwargs["headers"]["x-oss-meta-max-size"] == "10485760"
        assert policy.max_size == 10485760

    @pytest.mark.asyncio
    async def test_content_type_and_max_size_combined(self, storage, mock_bucket):
        mock_bucket.sign_url.return_value = "https://signed-url.example.com/put"

        policy = await storage.generate_upload_url(
            "photo.jpg",
            content_type="image/jpeg",
            max_size=5242880,
        )

        args, kwargs = mock_bucket.sign_url.call_args
        assert kwargs["headers"]["Content-Type"] == "image/jpeg"
        assert kwargs["headers"]["x-oss-meta-max-size"] == "5242880"
        assert policy.max_size == 5242880


class TestGetPublicUrl:
    def test_default_domain(self, mock_bucket):
        s = AliyunStorage(
            endpoint="oss-cn-hangzhou.aliyuncs.com",
            access_key_id="id",
            access_key_secret="secret",
            bucket_name="my-bucket",
        )
        url = s.get_public_url("uploads/2026/01/01/test.jpg")
        assert url == "https://my-bucket.oss-cn-hangzhou.aliyuncs.com/uploads/2026/01/01/test.jpg"

    def test_custom_domain(self, mock_bucket):
        s = AliyunStorage(
            endpoint="oss-cn-hangzhou.aliyuncs.com",
            access_key_id="id",
            access_key_secret="secret",
            bucket_name="my-bucket",
            bucket_domain="static.example.com",
        )
        url = s.get_public_url("key.jpg")
        assert url == "https://static.example.com/key.jpg"


class TestDelete:
    @pytest.mark.asyncio
    async def test_calls_delete_object(self, storage, mock_bucket):
        await storage.delete("some/key.jpg")
        mock_bucket.delete_object.assert_called_once_with("some/key.jpg")

    @pytest.mark.asyncio
    async def test_ignores_no_such_key(self, storage, mock_bucket):
        import oss2

        mock_bucket.delete_object.side_effect = oss2.exceptions.NoSuchKey(404, {}, "body", {})
        await storage.delete("nonexistent.jpg")

    @pytest.mark.asyncio
    async def test_raises_delete_error_on_oss_error(self, storage, mock_bucket):
        import oss2

        mock_bucket.delete_object.side_effect = oss2.exceptions.OssError(500, {}, "body", {})
        with pytest.raises(DeleteError):
            await storage.delete("some/key.jpg")


class TestExists:
    @pytest.mark.asyncio
    async def test_returns_true(self, storage, mock_bucket):
        mock_bucket.object_exists.return_value = True
        result = await storage.exists("some/key.jpg")
        assert result is True
        mock_bucket.object_exists.assert_called_once_with("some/key.jpg")

    @pytest.mark.asyncio
    async def test_returns_false(self, storage, mock_bucket):
        mock_bucket.object_exists.return_value = False
        result = await storage.exists("missing.jpg")
        assert result is False
