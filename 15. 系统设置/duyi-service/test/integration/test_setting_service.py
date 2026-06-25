import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.model.setting import Setting
from app.model.setting_group import SettingGroup
from app.schema.setting import SettingGroupUpdate, SettingUpdateItem
from app.service.setting_service import SETTINGS_DTO, SettingService


class TestInitialize:
    async def test_initialize_empty_db(self, db_session: AsyncSession):
        svc = SettingService(db_session)
        result = await svc.initialize()

        expected_groups = len(SETTINGS_DTO)
        expected_settings = sum(len(g.settings) for g in SETTINGS_DTO)

        assert result["groups_created"] == expected_groups
        assert result["groups_deleted"] == 0
        assert result["settings_created"] == expected_settings
        assert result["settings_deleted"] == 0

    async def test_initialize_idempotent(self, db_session: AsyncSession):
        svc = SettingService(db_session)
        await svc.initialize()
        result = await svc.initialize()

        assert result["groups_created"] == 0
        assert result["groups_deleted"] == 0
        assert result["settings_created"] == 0
        assert result["settings_deleted"] == 0

    async def test_initialize_removes_extra(self, db_session: AsyncSession):
        svc = SettingService(db_session)
        extra_group = SettingGroup(
            key="extra_group",
            display_name="ExtraGroup",
            description="ExtraDesc",
        )
        db_session.add(extra_group)
        await db_session.flush()

        extra_setting = Setting(
            key="extra_key",
            value="extra_val",
            display_name="ExtraSetting",
            description="ExtraDesc",
            group_id=extra_group.id,
        )
        db_session.add(extra_setting)
        await db_session.flush()

        result = await svc.initialize()
        assert result["groups_deleted"] >= 1
        assert result["settings_deleted"] >= 1

        all_data = await svc.get_all()
        group_keys = {g.key for g in all_data}
        assert "extra_group" not in group_keys

    async def test_initialize_syncs_display_name_and_description(
        self, db_session: AsyncSession
    ):
        svc = SettingService(db_session)
        await svc.initialize()

        all_data = await svc.get_all()
        group = all_data[0]
        setting = group.settings[0]

        group_db = (
            await db_session.execute(
                select(SettingGroup).where(SettingGroup.key == group.key)
            )
        ).scalar_one()
        group_db.display_name = "WrongName"
        group_db.description = "WrongDesc"
        await db_session.flush()

        setting_db = (
            await db_session.execute(
                select(Setting).where(
                    Setting.group_id == group_db.id, Setting.key == setting.key
                )
            )
        ).scalar_one()
        setting_db.display_name = "WrongName"
        setting_db.description = "WrongDesc"
        await db_session.flush()

        await svc.initialize()

        await db_session.refresh(group_db)
        await db_session.refresh(setting_db)

        assert group_db.display_name != "WrongName"
        assert group_db.description != "WrongDesc"
        assert setting_db.display_name != "WrongName"
        assert setting_db.description != "WrongDesc"

    async def test_initialize_preserves_existing_values(
        self, db_session: AsyncSession
    ):
        svc = SettingService(db_session)
        await svc.initialize()

        update_data = SettingGroupUpdate(
            settings=[
                SettingUpdateItem(key="oss_endpoint", value="https://custom.example.com"),
            ]
        )
        await svc.update_by_group("aliyun_oss", update_data)

        await svc.initialize()

        all_data = await svc.get_all()
        oss_group = next(g for g in all_data if g.key == "aliyun_oss")
        endpoint_setting = next(
            s for s in oss_group.settings if s.key == "oss_endpoint"
        )
        assert endpoint_setting.value == "https://custom.example.com"


class TestGetAll:
    async def test_get_all_after_initialize(self, db_session: AsyncSession):
        svc = SettingService(db_session)
        await svc.initialize()

        result = await svc.get_all()
        assert len(result) == len(SETTINGS_DTO)

        for group in result:
            dto_group = next(g for g in SETTINGS_DTO if g.key == group.key)
            assert group.display_name == dto_group.display_name
            assert group.description == dto_group.description
            assert len(group.settings) == len(dto_group.settings)

            for setting in group.settings:
                dto_setting = next(
                    s for s in dto_group.settings if s.key == setting.key
                )
                assert setting.key == dto_setting.key
                assert setting.value == dto_setting.value
                assert setting.display_name == dto_setting.display_name
                assert setting.description == dto_setting.description

    async def test_get_all_empty(self, db_session: AsyncSession):
        svc = SettingService(db_session)
        result = await svc.get_all()
        assert result == []


class TestUpdateByGroup:
    async def test_update_all_settings_in_group(self, db_session: AsyncSession):
        svc = SettingService(db_session)
        await svc.initialize()

        updates = SettingGroupUpdate(
            settings=[
                SettingUpdateItem(key="oss_endpoint", value="oss-cn-beijing.aliyuncs.com"),
                SettingUpdateItem(key="oss_access_key_id", value="LTAI5tA8T7KtWZx8prSF2TJj"),
                SettingUpdateItem(key="oss_access_key_secret", value="secret123"),
                SettingUpdateItem(key="oss_bucket_name", value="my-bucket"),
                SettingUpdateItem(key="oss_bucket_domain", value="cdn.example.com"),
            ]
        )
        result = await svc.update_by_group("aliyun_oss", updates)

        assert result is not None
        for setting in result.settings:
            updated = next(
                u for u in updates.settings if u.key == setting.key
            )
            assert setting.value == updated.value

    async def test_update_partial_settings(self, db_session: AsyncSession):
        svc = SettingService(db_session)
        await svc.initialize()

        updates = SettingGroupUpdate(
            settings=[
                SettingUpdateItem(key="oss_endpoint", value="new-endpoint.com"),
            ]
        )
        result = await svc.update_by_group("aliyun_oss", updates)

        assert result is not None
        for setting in result.settings:
            if setting.key == "oss_endpoint":
                assert setting.value == "new-endpoint.com"
            else:
                assert setting.value == ""

    async def test_update_nonexistent_group(self, db_session: AsyncSession):
        svc = SettingService(db_session)
        updates = SettingGroupUpdate(
            settings=[
                SettingUpdateItem(key="oss_endpoint", value="test"),
            ]
        )
        result = await svc.update_by_group("nonexistent", updates)
        assert result is None

    async def test_update_only_modifies_value(
        self, db_session: AsyncSession
    ):
        svc = SettingService(db_session)
        await svc.initialize()

        all_before = await svc.get_all()
        group_before = next(g for g in all_before if g.key == "aliyun_oss")
        setting_before = next(
            s for s in group_before.settings if s.key == "oss_endpoint"
        )

        original_display_name = setting_before.display_name
        original_description = setting_before.description

        updates = SettingGroupUpdate(
            settings=[
                SettingUpdateItem(key="oss_endpoint", value="changed-value"),
            ]
        )
        result = await svc.update_by_group("aliyun_oss", updates)

        assert result is not None
        updated = next(s for s in result.settings if s.key == "oss_endpoint")
        assert updated.value == "changed-value"
        assert updated.display_name == original_display_name
        assert updated.description == original_description
