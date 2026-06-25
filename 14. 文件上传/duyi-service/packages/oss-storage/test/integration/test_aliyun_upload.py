"""
阿里云 OSS 集成测试 — 真实上传一个小文件并验证、清理

使用前请填写下方的 OSS 配置信息，留空则跳过测试。
"""

import tempfile
from pathlib import Path

import httpx
import pytest

from oss_storage.providers.aliyun import AliyunStorage
from oss_storage.strategies import FlatUUIDStrategy

# ============================================================
# OSS 配置（请填写）
# ============================================================
OSS_ENDPOINT = ""  # 例如 oss-cn-hangzhou.aliyuncs.com
OSS_ACCESS_KEY_ID = ""  # RAM 用户的 AccessKey ID
OSS_ACCESS_KEY_SECRET = ""  # RAM 用户的 AccessKey Secret
OSS_BUCKET_NAME = ""  # Bucket 名称
OSS_BUCKET_DOMAIN = (
    ""  # 可选：自定义域名 / CDN 域名，留空则使用默认 {bucket}.{endpoint}
)
# ============================================================

_REQUIRED = [
    OSS_ENDPOINT.strip(),
    OSS_ACCESS_KEY_ID.strip(),
    OSS_ACCESS_KEY_SECRET.strip(),
    OSS_BUCKET_NAME.strip(),
]


def _all_filled() -> bool:
    return all(_REQUIRED)


pytestmark = [
    pytest.mark.skipif(not _all_filled(), reason="OSS 配置未填写，跳过集成测试"),
    pytest.mark.smoke,
]


def _make_storage():
    domain = OSS_BUCKET_DOMAIN.strip() or None
    return AliyunStorage(
        endpoint=OSS_ENDPOINT.strip(),
        access_key_id=OSS_ACCESS_KEY_ID.strip(),
        access_key_secret=OSS_ACCESS_KEY_SECRET.strip(),
        bucket_name=OSS_BUCKET_NAME.strip(),
        bucket_domain=domain,
        key_strategy=FlatUUIDStrategy(),
    )


@pytest.mark.asyncio
async def test_upload_small_file():
    storage = _make_storage()

    # 生成临时测试文件
    with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as f:
        f.write(b"Hello, Aliyun OSS integration test!\n")
        tmp_path = Path(f.name)

    policy = None
    try:
        # 获取预签名上传 URL
        policy = await storage.generate_upload_url(
            tmp_path.name,
            content_type="text/plain",
            expires=300,
        )

        # 通过预签名 URL 直传文件
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.put(
                policy.upload_url,
                content=tmp_path.read_bytes(),
                headers={"Content-Type": "text/plain"},
            )
        assert resp.status_code == 200, f"上传失败: {resp.status_code} {resp.text}"

        # 验证文件存在
        exists = await storage.exists(policy.object_key)
        assert exists, f"上传后 OSS 中未找到文件: {policy.object_key}"

        # 验证公开访问 URL
        public_url = storage.get_public_url(policy.object_key)
        assert public_url.startswith("https://"), f"公开 URL 不合法: {public_url}"
        print(f"\nobject_key: {policy.object_key}")
        print(f"public_url: {public_url}")

    finally:
        tmp_path.unlink(missing_ok=True)
        if policy is not None:
            try:
                await storage.delete(policy.object_key)
            except Exception:
                pass
