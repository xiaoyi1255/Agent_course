import pytest

from app.service.setting_service import SETTINGS_DTO, SettingDef, SettingGroupDef


class TestSettinsgDTO:

    def test_dto_is_not_empty(self):
        assert len(SETTINGS_DTO) > 0

    def test_dto_entries_are_correct_types(self):
        for entry in SETTINGS_DTO:
            assert isinstance(entry, SettingGroupDef)
            for setting in entry.settings:
                assert isinstance(setting, SettingDef)

    def test_all_group_keys_are_unique(self):
        keys = [g.key for g in SETTINGS_DTO]
        assert len(keys) == len(set(keys))

    def test_all_group_display_names_and_descriptions_are_non_empty(self):
        for group in SETTINGS_DTO:
            assert group.key != "", f"Group key is empty for {group.display_name}"
            assert group.display_name != "", f"Group display_name is empty for {group.key}"
            assert group.description != "", f"Group description is empty for {group.key}"

    def test_all_setting_keys_are_unique_within_group(self):
        for group in SETTINGS_DTO:
            keys = [s.key for s in group.settings]
            assert len(keys) == len(set(keys)), (
                f"Duplicate setting keys in group '{group.key}': {keys}"
            )

    def test_all_setting_fields_are_non_empty(self):
        for group in SETTINGS_DTO:
            for setting in group.settings:
                assert setting.key != "", (
                    f"Setting key is empty in group '{group.key}'"
                )
                assert setting.display_name != "", (
                    f"Setting display_name is empty for '{setting.key}' in group '{group.key}'"
                )
                assert setting.description != "", (
                    f"Setting description is empty for '{setting.key}' in group '{group.key}'"
                )

    def test_default_values_are_empty_string(self):
        for group in SETTINGS_DTO:
            for setting in group.settings:
                assert setting.value == "", (
                    f"Default value for '{setting.key}' in group '{group.key}' should be empty string"
                )

    def test_every_setting_has_a_parent_group(self):
        for group in SETTINGS_DTO:
            assert len(group.settings) > 0, f"Group '{group.key}' has no settings"

    def test_aliyun_oss_group_exists(self):
        aliyun = next((g for g in SETTINGS_DTO if g.key == "aliyun_oss"), None)
        assert aliyun is not None, "aliyun_oss group not found in DTO"
        assert aliyun.display_name == "阿里云OSS上传设置"
        assert aliyun.description == "阿里云OSS对象存储上传配置"

    def test_aliyun_oss_settings_count(self):
        aliyun = next(g for g in SETTINGS_DTO if g.key == "aliyun_oss")
        assert len(aliyun.settings) == 5

    def test_aliyun_oss_required_setting_keys(self):
        aliyun = next(g for g in SETTINGS_DTO if g.key == "aliyun_oss")
        actual_keys = {s.key for s in aliyun.settings}
        expected_keys = {
            "oss_endpoint",
            "oss_access_key_id",
            "oss_access_key_secret",
            "oss_bucket_name",
            "oss_bucket_domain",
        }
        assert actual_keys == expected_keys

    @pytest.mark.parametrize(
        "setting_key,expected_display_name",
        [
            ("oss_endpoint", "OSS Endpoint"),
            ("oss_access_key_id", "AccessKey ID"),
            ("oss_access_key_secret", "AccessKey Secret"),
            ("oss_bucket_name", "Bucket名称"),
            ("oss_bucket_domain", "自定义域名"),
        ],
    )
    def test_aliyun_oss_setting_display_names(
        self, setting_key: str, expected_display_name: str
    ):
        aliyun = next(g for g in SETTINGS_DTO if g.key == "aliyun_oss")
        setting = next(s for s in aliyun.settings if s.key == setting_key)
        assert setting.display_name == expected_display_name
