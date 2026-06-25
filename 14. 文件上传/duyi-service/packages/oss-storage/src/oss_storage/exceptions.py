class StorageError(Exception):
    """存储操作基础异常"""


class UploadError(StorageError):
    """上传操作异常"""


class DeleteError(StorageError):
    """删除操作异常"""
