import re
from datetime import date

import pytest

from oss_storage.strategies import (
    DateTokenStrategy,
    DateUUIDStrategy,
    FlatTokenStrategy,
    FlatUUIDStrategy,
)

pytestmark = pytest.mark.smoke

UUID_RE = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$"
)
SHORT_ID_RE = re.compile(r"^[0-9a-f]{16}$")


class TestDateUUIDStrategy:
    def test_default_prefix(self):
        s = DateUUIDStrategy()
        key = s.generate("photo.jpg")
        today = date.today()
        assert key.startswith(f"uploads/{today:%Y/%m/%d}/")
        assert key.endswith(".jpg")

    def test_custom_prefix(self):
        s = DateUUIDStrategy(prefix="avatars")
        key = s.generate("img.png")
        assert key.startswith("avatars/")

    def test_contains_valid_uuid(self):
        s = DateUUIDStrategy()
        key = s.generate("doc.pdf")
        stem = key.rsplit("/", 1)[-1].rsplit(".", 1)[0]
        assert UUID_RE.match(stem), f"Expected UUID, got {stem}"

    def test_no_extension(self):
        s = DateUUIDStrategy()
        key = s.generate("README")
        assert "." not in key.rsplit("/", 1)[-1]

    def test_multiple_dots_in_filename(self):
        s = DateUUIDStrategy()
        key = s.generate("archive.tar.gz")
        assert key.endswith(".gz")

    def test_unique_keys(self):
        s = DateUUIDStrategy()
        keys = {s.generate("file.jpg") for _ in range(50)}
        assert len(keys) == 50


class TestDateTokenStrategy:
    def test_default_prefix(self):
        s = DateTokenStrategy()
        key = s.generate("photo.jpg")
        today = date.today()
        assert key.startswith(f"uploads/{today:%Y/%m/%d}/")
        assert key.endswith(".jpg")

    def test_contains_short_id(self):
        s = DateTokenStrategy()
        key = s.generate("doc.pdf")
        stem = key.rsplit("/", 1)[-1].rsplit(".", 1)[0]
        assert len(stem) == 16
        assert SHORT_ID_RE.match(stem), f"Expected 16-char hex, got {stem}"

    def test_no_extension(self):
        s = DateTokenStrategy()
        key = s.generate("noext")
        assert "." not in key.rsplit("/", 1)[-1]


class TestFlatUUIDStrategy:
    def test_flat_key(self):
        s = FlatUUIDStrategy()
        key = s.generate("img.jpg")
        assert "/" not in key
        assert key.endswith(".jpg")

    def test_valid_uuid(self):
        s = FlatUUIDStrategy()
        key = s.generate("f")
        stem = key.rsplit(".", 1)[0]
        assert UUID_RE.match(stem)

    def test_no_extension(self):
        s = FlatUUIDStrategy()
        key = s.generate("nofile")
        assert UUID_RE.match(key)


class TestFlatTokenStrategy:
    def test_flat_key(self):
        s = FlatTokenStrategy()
        key = s.generate("img.jpg")
        assert "/" not in key
        assert key.endswith(".jpg")

    def test_short_id(self):
        s = FlatTokenStrategy()
        key = s.generate("f")
        stem = key.rsplit(".", 1)[0]
        assert len(stem) == 16
        assert SHORT_ID_RE.match(stem)

    def test_no_extension(self):
        s = FlatTokenStrategy()
        key = s.generate("nofile")
        assert SHORT_ID_RE.match(key)
