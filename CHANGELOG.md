# Changelog

## 1.1.0 — 2026-12-25

- Renamed the mod to **No Invincibility Frames** (Chinese name: **无无敌帧**); new mod id `noinvincibilityframes` (was `rustiframes`).
- Renamed the Java package (`com.noinvincibilityframes`), native crate/DLL (`no_invincibility_frames_core`), JNI symbols, config file (`config/noinvincibilityframes-common.toml`) and native extraction folder.
- Added complete English / Chinese config UI translations (`en_us.json`, `zh_cn.json`), English and Chinese READMEs, and bilingual data-card promotional images based on real test results.
- Added `docs/test-evidence` for the 1.1.0 dedicated-server tests, `docs/test-results.json`, `CHANGELOG.md`, `LICENSE`, `.gitignore` and release checksums.
- Re-ran Rust unit tests (6/6), the standalone JNI harness, and NeoForge 21.1.268 dedicated-server tests (including TACZ 1.2.0-hotfix2 and config changes).

## 1.0.0 — 2026-12-25

- Initial release: Rust native core (`cdylib` via JNI) that clears `invulnerableTime` for selected incoming damage, plus a thin NeoForge 21.1 Java layer.
- Default scope: `minecraft:player_attack` and TACZ `tacz:bullet*` damage types.
- NeoForge `ModConfigSpec` + built-in `ConfigurationScreen` via `IConfigScreenFactory`; six config options.
- Java fallback mirror for platforms where the Windows x64 DLL is unavailable.
