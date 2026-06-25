import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.config import db_settings
from app.service.setting_service import SettingService

SETTINGS_URL = "/api/settings"


@pytest.fixture(autouse=True)
async def init_settings():
    """E2E 初始化设置数据（cleanup_db 在每个测试后会清空数据）"""
    url = (
        f"postgresql+asyncpg://{db_settings.user}:{db_settings.password}"
        f"@{db_settings.host}:{db_settings.port}/{db_settings.name}"
    )
    engine = create_async_engine(url, poolclass=NullPool)
    session_factory = async_sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )
    async with session_factory.begin() as session:
        await SettingService(session).initialize()
    await engine.dispose()


class TestGetSettings:
    @pytest.mark.smoke
    async def test_get_settings_returns_data(self, async_client: AsyncClient):
        response = await async_client.get(SETTINGS_URL)
        assert response.status_code == 200
        body = response.json()
        assert body["code"] == "0"
        data = body["data"]
        assert len(data) > 0
        assert any(g["key"] == "aliyun_oss" for g in data)

    async def test_get_settings_contains_aliyun_oss_group(
        self, async_client: AsyncClient
    ):
        response = await async_client.get(SETTINGS_URL)
        data = response.json()["data"]
        oss_group = next(g for g in data if g["key"] == "aliyun_oss")
        assert oss_group["display_name"] == "阿里云OSS上传设置"
        assert len(oss_group["settings"]) == 5


class TestUpdateSettings:
    @pytest.mark.smoke
    async def test_update_aliyun_oss_settings(self, async_client: AsyncClient):
        payload = {
            "settings": [
                {"key": "oss_endpoint", "value": "oss-cn-shanghai.aliyuncs.com"},
                {"key": "oss_bucket_name", "value": "my-prod-bucket"},
            ]
        }
        response = await async_client.put(
            f"{SETTINGS_URL}/aliyun_oss", json=payload
        )
        assert response.status_code == 200
        body = response.json()
        assert body["code"] == "0"
        data = body["data"]
        assert data["key"] == "aliyun_oss"

        for setting in data["settings"]:
            if setting["key"] == "oss_endpoint":
                assert setting["value"] == "oss-cn-shanghai.aliyuncs.com"
            elif setting["key"] == "oss_bucket_name":
                assert setting["value"] == "my-prod-bucket"

    async def test_update_persists(self, async_client: AsyncClient):
        payload = {"settings": [{"key": "oss_bucket_name", "value": "persistent-bucket"}]}
        await async_client.put(f"{SETTINGS_URL}/aliyun_oss", json=payload)

        response = await async_client.get(SETTINGS_URL)
        data = response.json()["data"]
        oss_group = next(g for g in data if g["key"] == "aliyun_oss")
        bucket = next(s for s in oss_group["settings"] if s["key"] == "oss_bucket_name")
        assert bucket["value"] == "persistent-bucket"

    async def test_update_nonexistent_group_returns_error(
        self, async_client: AsyncClient
    ):
        payload = {"settings": [{"key": "foo", "value": "bar"}]}
        response = await async_client.put(
            f"{SETTINGS_URL}/nonexistent", json=payload
        )
        assert response.status_code == 404
