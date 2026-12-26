# Changelog

All notable changes to this project will be documented in this file.

## [v0.1.2] - December 2026

### Changed
- CI now calls the shared TanaT-Lab reusable workflows pinned `@v1` (lint with ruff, tests, publish, release). `scripts/extract_changelog.sh` was removed: the release workflow brings its own (refs #12).

## [v0.1.1] - December 2026

### Fixed
- `check_latest_version`: read timeouts and HTTP errors no longer escape the function (refs #1).
- `scripts/extract_changelog.sh`: release notes now hold only the tagged version's section (exact version match, stop at the next `##` header); aligned with TanaT's copy (refs #11).

### Added
- `TANAT_NO_VERSION_CHECK=1` and `CI` (when defined) skip the version check.

## [v0.1.0] - June 2026

**Version check utility**

### Added
- `check_latest_version(package_name)`: warns when a newer version is available on PyPI.

### Notes
- Bumped to v0.1.0 to align with tanat versioning convention

## [v0.0.6] - June 2026 - Internal simplification

### Changed
- `settings_dataclass`: unknown-field warning moved to a native `model_validator(mode='before')`
- `Cachable._lock` is now a plain `threading.RLock` (was `_LazyRLock`)
- `Registrable.get_registered()`: `retry_with_reload` parameter removed

### Removed
- `_LazyRLock` class, `RegistryImportError` exception
- `Registrable` filesystem lazy-reload infrastructure (`_find_modules`, `_import_types`,
  `register_subtypes`, `reload`, `_try_reload_and_get`, `_TYPE_SUBMODULE`)

## [v0.0.5] - Remove shadow dispatch

### Added

- `SettingsMixin._resolve_settings(overrides)`: returns a settings copy with overrides applied (unknown keys silently ignored)

### Removed

- `shadow_dispatch` decorator and all shadow cache machinery (`_get_or_create_shadow`, `_shadow_cache`, `SHADOW_CACHE_SIZE`)
- `CachableSettings._get_or_create_shadow` override
- `test_shadow_isolation.py` (entire file)
- All shadow-related tests in `test_settings_mixin.py`, `test_lru_eviction.py`, `test_serialization.py`

### Changed

- `SettingsMixin.update_settings` no longer clears `_shadow_cache` (removed)
- `CachableSettings.update_settings` docstring simplified
- `from_config` simplified: single constructor call path
- Test fixtures updated to use direct constructor kwargs instead of `settings=` parameter

## [v0.0.4] - Mixin refactor

### Added

- `SettingsMixin`: standalone settings management (no cache dependency)
- `shadow_dispatch` decorator with optional field targeting

### Changed

- Extract `Cachable` from `CachableSettings` (cache-only mixin, no settings)
- `CachableSettings` now composes `SettingsMixin` + `Cachable`
- `_get_or_create_shadow` filters non-settings keys automatically

## [v0.0.3] - Add pretty-format utilities

### Added

- `format_header`, `format_section`, `format_kv`, `format_bullet`, `format_feature_section`

## [v0.0.2] - Add DisplayMixin

### Added

- `DisplayMixin` with box-drawing progress output
- `DisplayIndentManager` for nested component display

## [v0.0.1] - Initial release

### Added

- `CachableSettings` mixin with LRU cache and thread-safe operations
- `Registrable` mixin for class registry with automatic registration via `__init_subclass__`
- Pydantic validation for `Registrable` types (string, dict, or instance)
- `@cached_method` decorator with `shadow_on` and `ignore` parameters
- `@cached_property` decorator with double-check locking
- `to_config()` / `from_config()` methods for serialization/deserialization
- `update_settings()` method with automatic cache clearing
- `@settings_dataclass` decorator combining frozen dataclass + Pydantic validation
- `fingerprint()` function for deterministic settings hashing
