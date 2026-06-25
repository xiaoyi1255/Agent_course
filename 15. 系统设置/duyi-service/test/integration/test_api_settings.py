import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.schema.setting import SettingGroupUpdate, SettingUpdateItem
from app.service.setting_service import SETTINGS_DTO, SettingService

SETTINGS_URL = "/api/settings"


class TestGetSettings:
    @pytest.mark.smoke
    async def test_get_settings_after_init(
        self, db_session: AsyncSession, async_client: AsyncClient
    ):
        await SettingService(db_session).initialize()

        response = await async_client.get(SETTINGS_URL)
        assert response.status_code == 200
        body = response.json()
        assert body["code"] == "0"
        data = body["data"]
        assert len(data) == len(SETTINGS_DTO)

        dto_keys = {g.key for g in SETTINGS_DTO}
        for group in data:
            assert group["key"] in dto_keys
            assert "display_name" in group
            assert "description" in group
            assert "settings" in group
            assert len(group["settings"]) > 0

            for setting in group["settings"]:
                assert "key" in setting
                assert "value" in setting
                assert "display_name" in setting
                assert "description" in setting

    async def test_get_settings_empty(
        self, async_client: AsyncClient
    ):
        response = await async_client.get(SETTINGS_URL)
        assert response.status_code == 200
        body = response.json()
        assert body["code"] == "0"
        assert body["data"] == []

    async def test_get_settings_structure_matches_dto(
        self, db_session: AsyncSession, async_client: AsyncClient
    ):
        await SettingService(db_session).initialize()

        response = await async_client.get(SETTINGS_URL)
        data = response.json()["data"]

        for group in data:
            dto_group = next(g for g in SETTINGS_DTO if g.key == group["key"])
            assert group["display_name"] == dto_group.display_name
            assert group["description"] == dto_group.description

            dto_setting_keys = {s.key for s in dto_group.settings}
            actual_setting_keys = {s["key"] for s in group["settings"]}
            assert actual_setting_keys == dto_setting_keys

            for setting in group["settings"]:
                dto_setting = next(
                    s for s in dto_group.settings if s.key == setting["key"]
                )
                assert setting["display_name"] == dto_setting.display_name
                assert setting["description"] == dto_setting.description
                assert setting["value"] == dto_setting.value

    async def test_get_settings_preserves_order(
        self, db_session: AsyncSession, async_client: AsyncClient
    ):
        await SettingService(db_session).initialize()

        response = await async_client.get(SETTINGS_URL)
        data = response.json()["data"]

        dto_keys_in_order = [g.key for g in SETTINGS_DTO]
        actual_keys = [g["key"] for g in data]
        assert actual_keys == dto_keys_in_order


class TestUpdateSettings:
    @pytest.mark.smoke
    async def test_update_all_settings_in_group(
        self, db_session: AsyncSession, async_client: AsyncClient
    ):
        await SettingService(db_session).initialize()

        payload = {
            "settings": [
                {"key": "oss_endpoint", "value": "oss-cn-beijing.aliyuncs.com"},
                {"key": "oss_access_key_id", "value": "LTAI5tTestKey"},
                {"key": "oss_access_key_secret", "value": "test-secret-123"},
                {"key": "oss_bucket_name", "value": "my-test-bucket"},
                {"key": "oss_bucket_domain", "value": "cdn.test.com"},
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
            updated = next(
                s for s in payload["settings"] if s["key"] == setting["key"]
            )
            assert setting["value"] == updated["value"]

    async def test_update_partial_settings(
        self, db_session: AsyncSession, async_client: AsyncClient
    ):
        await SettingService(db_session).initialize()

        payload = {"settings": [{"key": "oss_endpoint", "value": "new-endpoint.com"}]}
        response = await async_client.put(
            f"{SETTINGS_URL}/aliyun_oss", json=payload
        )
        assert response.status_code == 200
        data = response.json()["data"]

        for setting in data["settings"]:
            if setting["key"] == "oss_endpoint":
                assert setting["value"] == "new-endpoint.com"
            else:
                assert setting["value"] == ""

    async def test_update_nonexistent_group(
        self, async_client: AsyncClient
    ):
        from app.exception.not_found import NotFoundException

        payload = {"settings": [{"key": "some_key", "value": "some_value"}]}
        with pytest.raises((NotFoundException, BaseException)):
            await async_client.put(
                f"{SETTINGS_URL}/nonexistent", json=payload
            )

    async def test_update_persists_across_requests(
        self, db_session: AsyncSession, async_client: AsyncClient
    ):
        await SettingService(db_session).initialize()

        payload = {"settings": [{"key": "oss_bucket_name", "value": "persistent-bucket"}]}
        await async_client.put(f"{SETTINGS_URL}/aliyun_oss", json=payload)

        response = await async_client.get(SETTINGS_URL)
        data = response.json()["data"]
        oss_group = next(g for g in data if g["key"] == "aliyun_oss")
        bucket = next(s for s in oss_group["settings"] if s["key"] == "oss_bucket_name")
        assert bucket["value"] == "persistent-bucket"

    async def test_update_only_modifies_value_field(
        self, db_session: AsyncSession, async_client: AsyncClient
    ):
        await SettingService(db_session).initialize()

        before = (await async_client.get(SETTINGS_URL)).json()["data"]
        oss_group = next(g for g in before if g["key"] == "aliyun_oss")
        setting_before = next(
            s for s in oss_group["settings"] if s["key"] == "oss_access_key_id"
        )

        payload = {"settings": [{"key": "oss_access_key_id", "value": "changed-value"}]}
        response = await async_client.put(f"{SETTINGS_URL}/aliyun_oss", json=payload)
        data = response.json()["data"]
        setting_after = next(
            s for s in data["settings"] if s["key"] == "oss_access_key_id"
        )

        assert setting_after["value"] == "changed-value"
        assert setting_after["display_name"] == setting_before["display_name"]
        assert setting_after["description"] == setting_before["description"]


class TestValidation:
    async def test_update_with_empty_settings_list(
        self, async_client: AsyncClient
    ):
        payload = {"settings": []}
        response = await async_client.put(
            f"{SETTINGS_URL}/aliyun_oss", json=payload
        )
        assert response.status_code == 422

    async def test_update_with_missing_key(
        self, async_client: AsyncClient
    ):
        payload = {"settings": [{"value": "no-key"}]}
        response = await async_client.put(
            f"{SETTINGS_URL}/aliyun_oss", json=payload
        )
        assert response.status_code == 422

    async def test_update_with_missing_value(
        self, async_client: AsyncClient
    ):
        payload = {"settings": [{"key": "oss_endpoint"}]}
        response = await async_client.put(
            f"{SETTINGS_URL}/aliyun_oss", json=payload
        )
        assert response.status_code == 422

    async def test_update_with_empty_key(
        self, async_client: AsyncClient
    ):
        payload = {"settings": [{"key": "", "value": "val"}]}
        response = await async_client.put(
            f"{SETTINGS_URL}/aliyun_oss", json=payload
        )
        assert response.status_code == 422

    async def test_update_with_missing_settings_field(
        self, async_client: AsyncClient
    ):
        response = await async_client.put(
            f"{SETTINGS_URL}/aliyun_oss", json={}
        )
        assert response.status_code == 422


class TestSchemaResponse:
    async def test_response_code_is_zero_on_success(
        self, db_session: AsyncSession, async_client: AsyncClient
    ):
        await SettingService(db_session).initialize()

        response = await async_client.get(SETTINGS_URL)
        assert response.json()["code"] == "0"

    async def test_update_response_has_correct_structure(
        self, db_session: AsyncSession, async_client: AsyncClient
    ):
        await SettingService(db_session).initialize()

        payload = {"settings": [{"key": "oss_endpoint", "value": "ep.com"}]}
        response = await async_client.put(
            f"{SETTINGS_URL}/aliyun_oss", json=payload
        )
        body = response.json()
        assert "code" in body
        assert "data" in body
        assert body["code"] == "0"
        data = body["data"]
        assert "key" in data
        assert "display_name" in data
        assert "description" in data
        assert "settings" in data
        assert isinstance(data["settings"], list)
