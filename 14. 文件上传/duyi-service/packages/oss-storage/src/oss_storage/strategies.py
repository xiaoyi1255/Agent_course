from datetime import date
from secrets import token_hex
from uuid import uuid4

from oss_storage.base import KeyStrategy


def _extract_ext(file_name: str) -> str:
    """从文件名中提取后缀（不含点），无后缀返回空字符串"""
    idx = file_name.rfind(".")
    return file_name[idx + 1 :] if idx != -1 else ""


def _short_id() -> str:
    """生成 16 位十六进制短标识符"""
    return token_hex(8)


class DateUUIDStrategy(KeyStrategy):
    """按日期分目录 + UUID + 原后缀，例如 uploads/2026/06/24/550e8400-e29b-41d4-a716-446655440000.jpg"""

    def __init__(self, prefix: str = "uploads"):
        self._prefix = prefix

    def generate(self, file_name: str) -> str:
        ext = _extract_ext(file_name)
        today = date.today()
        suffix = f".{ext}" if ext else ""
        return f"{self._prefix}/{today:%Y/%m/%d}/{uuid4()}{suffix}"


class DateTokenStrategy(KeyStrategy):
    """按日期分目录 + 短标识符 + 原后缀，例如 uploads/2026/06/24/a1b2c3d4e5f6a7b8.jpg"""

    def __init__(self, prefix: str = "uploads"):
        self._prefix = prefix

    def generate(self, file_name: str) -> str:
        ext = _extract_ext(file_name)
        today = date.today()
        suffix = f".{ext}" if ext else ""
        return f"{self._prefix}/{today:%Y/%m/%d}/{_short_id()}{suffix}"


class FlatUUIDStrategy(KeyStrategy):
    """纯 UUID + 原后缀，无目录层级，例如 550e8400-e29b-41d4-a716-446655440000.jpg"""

    def generate(self, file_name: str) -> str:
        ext = _extract_ext(file_name)
        suffix = f".{ext}" if ext else ""
        return f"{uuid4()}{suffix}"


class FlatTokenStrategy(KeyStrategy):
    """纯短标识符 + 原后缀，无目录层级，例如 a1b2c3d4e5f6a7b8.jpg"""

    def generate(self, file_name: str) -> str:
        ext = _extract_ext(file_name)
        suffix = f".{ext}" if ext else ""
        return f"{_short_id()}{suffix}"
