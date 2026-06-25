import pytest

from oss_storage.exceptions import DeleteError, StorageError, UploadError

pytestmark = pytest.mark.smoke


class TestStorageError:
    def test_is_exception(self):
        assert issubclass(StorageError, Exception)

    def test_message_preserved(self):
        e = StorageError("something wrong")
        assert str(e) == "something wrong"


class TestUploadError:
    def test_extends_storage_error(self):
        assert issubclass(UploadError, StorageError)


class TestDeleteError:
    def test_extends_storage_error(self):
        assert issubclass(DeleteError, StorageError)
