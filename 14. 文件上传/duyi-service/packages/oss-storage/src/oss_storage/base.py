from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class UploadPolicy:
    """预签名上传策略，包含上传地址、对象标识、有效期及文件大小约束"""

    upload_url: str
    object_key: str
    expires_in: int
    max_size: int | None = None


class KeyStrategy(ABC):
    """文件 Key 生成策略，负责将用户传入的文件名转换为存储对象 Key"""

    @abstractmethod
    def generate(self, file_name: str) -> str:
        ...


class AbstractStorage(ABC):
    """对象存储抽象基类，定义存储服务应具备的能力契约"""

    def __init__(self, key_strategy: KeyStrategy | None = None):
        if key_strategy is None:
            from oss_storage.strategies import DateUUIDStrategy

            key_strategy = DateUUIDStrategy()
        self._key_strategy = key_strategy

    async def generate_upload_url(
        self,
        file_name: str,
        *,
        content_type: str | None = None,
        expires: int = 3600,
        max_size: int | None = None,
    ) -> UploadPolicy:
        """生成预签名上传 URL，先通过策略将 file_name 转为 object_key，再委托子类签发"""
        object_key = self._key_strategy.generate(file_name)
        return await self._generate_upload_url(
            object_key,
            content_type=content_type,
            expires=expires,
            max_size=max_size,
        )

    @abstractmethod
    async def _generate_upload_url(
        self,
        object_key: str,
        *,
        content_type: str | None = None,
        expires: int = 3600,
        max_size: int | None = None,
    ) -> UploadPolicy:
        """由子类实现，使用存储服务的 SDK 签发预签名上传 URL，可将约束条件纳入签名"""
        ...

    @abstractmethod
    def get_public_url(self, object_key: str) -> str:
        """根据 object_key 返回公开访问地址（仅字符串拼接，无网络请求）"""
        ...

    @abstractmethod
    async def delete(self, object_key: str) -> None:
        """删除指定的存储对象"""
        ...

    @abstractmethod
    async def exists(self, object_key: str) -> bool:
        """判断指定 object_key 的对象是否存在"""
        ...
