# No Invincibility Frames

**Chinese name: 无无敌帧** · [中文说明](README.zh-CN.md)

![No Invincibility Frames — real test data](promo/promo-en_US.png)

**No Invincibility Frames** is a Minecraft **1.21.1 / NeoForge 21.1.268** mod that removes hurt invulnerability frames for configurable damage sources. Its rule engine and invulnerability-frame clearing are implemented in **Rust** (native cdylib loaded through JNI); only a thin Java layer connects NeoForge's event and config system.

- Mod ID: `noinvincibilityframes`
- Version: `1.1.0`
- Requires: Minecraft 1.21.1, NeoForge 21.1.268+, Java 21+
- TACZ is optional; when present it is supported by default
- License: MIT
- Download: [release/noinvincibilityframes-neoforge-1.21.1-1.1.0.jar](release/noinvincibilityframes-neoforge-1.21.1-1.1.0.jar)

## Originality / 原创声明

**No Invincibility Frames (无无敌帧)** is an original project by **deng-bo-tao** (GitHub: [@deng-bo-tao](https://github.com/deng-bo-tao)), first created on 2026-12-25. It is not a fork or repackaged copy of another mod; the earlier local 1.0.0 build *Rust IFrames* was the author's own earlier version, but it was **not separately published** in a public repository — the public Git history starts with 1.1.0 (`d487455`). The original 1.0.0 jar is preserved in [history/rustiframes-1.0.0/](history/rustiframes-1.0.0/). No third-party mod code or assets are bundled; optional TACZ compatibility only uses the public `tacz:bullet*` damage-type identifiers. The full bilingual statement, including the limits of what the Git history can verify, is in [ORIGINALITY.md](ORIGINALITY.md).

## Features

- **Player melee / player-attributed damage** (`minecraft:player_attack`): bypasses existing hurt cooldown and leaves no invulnerability frames.
- **TACZ guns** (`tacz:bullet`, `tacz:bullet_ignore_armor`, `tacz:bullet_void`, `tacz:bullet_void_ignore_armor`): same effect.
- **No Mixins.** Uses NeoForge's `LivingIncomingDamageEvent` and `ModConfigSpec` only.
- **Configurable from the Mods screen** through NeoForge's built-in `ConfigurationScreen` (`IConfigScreenFactory`). Also editable in `config/noinvincibilityframes-common.toml`.
- **English and Chinese** config UI (`en_us` / `zh_cn`), documentation and promotional images.
- **Rust-native core** with a Java rule mirror fallback for platforms where the bundled Windows x64 DLL cannot be loaded.

## Installation

1. Put [noinvincibilityframes-neoforge-1.21.1-1.1.0.jar](release/noinvincibilityframes-neoforge-1.21.1-1.1.0.jar) into your NeoForge 1.21.1 instance's `mods` directory.
2. Start the game. The config file is generated at `config/noinvincibilityframes-common.toml`.
3. In game: **Mods → No Invincibility Frames → Config** (also available from the Mods button in the pause menu).

The bundled Windows x64 Rust DLL is extracted to `config/noinvincibilityframes/native/no_invincibility_frames_core-1.1.0.dll`.

## Configuration

| Key | Default | Description |
|---|---:|---|
| `enabled` | `true` | Master switch. When off, the mod does nothing. |
| `affect_player_attack` | `true` | Match `minecraft:player_attack` (player melee and player-attributed attacks). |
| `affect_tacz_guns` | `true` | Match all TACZ bullet types (`tacz:bullet*`, including armor-piercing and void variants). |
| `affect_all_damage` | `false` | Match every damage source (mobs, fire, fall, other mods, ...). Overrides the two scope switches above. |
| `affect_players` | `true` | Also apply to player targets. `false` leaves player hurt cooldown untouched while mobs still benefit. |
| `post_hit_invulnerability_ticks` | `0` | Invulnerability ticks left for **other** damage after a matched hit, range `0..20`. `0` = completely cancel. |

Matched damage sources always bypass the existing cooldown (Rust clears `invulnerableTime` before NeoForge's check) and then leave `post_hit_invulnerability_ticks` for other damage. For example, setting it to `20` leaves the normal 1-second window for unselected damage, while player attacks and TACZ bullets still land consecutively.

### Localization

- `assets/noinvincibilityframes/lang/en_us.json` and `zh_cn.json` contain all config labels and tooltips.
- README is available in English (this file) and [Chinese](README.zh-CN.md).
- Promotional images: [English](promo/promo-en_US.png) and [Chinese](promo/promo-zh_CN.png); 16:10 MC百科 covers: [English](promo/cover-16x10-en_US.png) and [Chinese](promo/cover-16x10-zh_CN.png).
- NeoForge 21.1's Mods list renders the metadata `displayName` literally, so the in-game list shows the English name **No Invincibility Frames** in both languages. **无无敌帧** is the Chinese name used in the Chinese README, the MC百科 entry and the Chinese promo image.

## How it works

NeoForge loads JVM bytecode only, so a pure Rust mod is not directly loadable. This project uses the standard native-mod architecture:

1. `rust-core/src/lib.rs` is compiled to a Rust `cdylib` (`no_invincibility_frames_core.dll` for Windows x64).
2. Java's `LivingIncomingDamageEvent` listener turns the `DamageSource` into its damage type id and packs the config into bit flags.
3. `NativeBridge.nativeEvaluate(...)` enters Rust through JNI. Rust decides whether the damage type matches, and — when it matches — sets the target's `invulnerableTime` field to `0` via JNI.
4. Rust returns the configured post-hit tick count; Java writes it with `event.setInvulnerabilityTicks(...)`.

Relevant NeoForge 21.1 behavior: `LivingEntity.hurt` fires `LivingIncomingDamageEvent` before the vanilla cooldown check and later reads `DamageContainer.getPostAttackInvulnerabilityTicks()` to set `invulnerableTime`. This is why no Mixin is required.

Source highlights:

- [rust-core/src/lib.rs](rust-core/src/lib.rs) — Rust rules, JNI exports, JNI field write
- [NativeBridge.java](java/src/main/java/com/noinvincibilityframes/nativebridge/NativeBridge.java) — DLL extraction/loading, ABI check, Java fallback
- [NoInvincibilityFrames.java](java/src/main/java/com/noinvincibilityframes/NoInvincibilityFrames.java) — NeoForge entry point and event listener
- [NoInvincibilityFramesConfig.java](java/src/main/java/com/noinvincibilityframes/config/NoInvincibilityFramesConfig.java) — `ModConfigSpec`
- [ClientConfigScreen.java](java/src/main/java/com/noinvincibilityframes/client/ClientConfigScreen.java) — Mods screen config integration

## Verified test data

All numbers below are from an actual **NeoForge 21.1.268 dedicated server** run of version 1.1.0. The test functions issue two `/damage` commands in the same tick against a NoAI zombie with 20 health; health is read via RCON (`data get ... Health`). `minecraft:player_attack` and `tacz:bullet` are reduced by the zombie's 2 armor points (4.92 per hit); `minecraft:fall` deals 5.0.

| Test (same tick) | Config | Health after | Meaning |
|---|---|---:|---|
| 2 × `minecraft:player_attack` | default | **10.16** | both hits landed |
| `player_attack` → `fall` | default | **10.08** | no invulnerability frames left after the player hit |
| `fall` → `player_attack` | default | **10.08** | player attack bypassed existing fall cooldown |
| 2 × `tacz:bullet` (with TACZ 1.2.0-hotfix2) | default | **10.16** | both TACZ hits landed |
| `tacz:bullet` → `fall` | default | **10.08** | TACZ hit left no invulnerability frames |
| 2 × `minecraft:fall` (control) | default | **15.00** | unselected fall damage kept vanilla cooldown |
| `player_attack` → `fall` | `post_hit_invulnerability_ticks=20` | **15.08** | matched hit still landed; other damage saw the configured cooldown |
| 2 × `minecraft:fall` | `affect_all_damage=true` | **10.00** | all-damage scope removes fall cooldown |

Other verification:

- `cargo test` in `rust-core`: **6 passed** (rule selection, toggles, TACZ prefix, post-tick clamping).
- Standalone JNI harness: DLL loads (ABI 10000); `tacz:bullet` sets a Java object's `invulnerableTime` from 20 to 0; non-matching `minecraft:fall` leaves it at 20; `player_attack` on a player, `affect_players`, and post ticks return the expected values (`JNI_HARNESS_OK`).
- Server log: `No Invincibility Frames 1.1.0 (noinvincibilityframes)` and `Native core loaded=true (loaded) ; config=COMMON`.
- The 1.1.0 client was started on the full 78+ mod instance after the rename. `logs/latest.log` shows `Found mod file "noinvincibilityframes-neoforge-1.21.1-1.1.0.jar"`, `No Invincibility Frames 1.1.0 (noinvincibilityframes)` and `Native core loaded=true (loaded) ; config=COMMON ; Mods screen config screen=true`; no WARN/ERROR lines mention the mod. The new `config/noinvincibilityframes-common.toml` was generated with defaults, and the DLL was extracted to `config/noinvincibilityframes/native/no_invincibility_frames_core-1.1.0.dll`. (The earlier 1.0.0 build had also started on the same full client.)

Full evidence: [docs/TEST_RECORD.md](docs/TEST_RECORD.md) · raw RCON output: [docs/test-evidence/rcon-test-results-1.1.0.txt](docs/test-evidence/rcon-test-results-1.1.0.txt) · JNI output: [docs/test-evidence/jni-harness-output.txt](docs/test-evidence/jni-harness-output.txt)

## Build from source

The environment used for development:

- Rust `stable-x86_64-pc-windows-gnu` (rustc 1.100.1, cargo 1.100.1) at `E:\rust`
- JDK 21 at `E:\mc\_jdk\jdk-21.0.13.1+2`
- NeoForge 21.1.268 jars and Minecraft 1.21.1 Mojmap libraries in `E:\mc\.minecraft\libraries`; a Mojmap-named 1.21.1 jar at `E:\mc\_mc_named.jar`

Build the jar and run the Rust tests:

```powershell
python scripts/build_mod.py
```

It runs `cargo build --release` and `cargo test` for `rust-core`, compiles the Java bridge with `javac`, then packages the classes, resources and native DLL into `release/`. The script's path variables can be overridden with `RUST_CARGO`, `JDK_HOME`, `MC_LIBRARIES`, `MC_NAMED_JAR`, `RUST_TARGET_DIR`, `NOINVINCIBILITYFRAMES_BUILD` (see the script docstring).

Regenerate the two data-based promotional images:

```powershell
python scripts/make_promo.py
```

The cargo target directory must be an ASCII-only path on Windows GNU because MinGW's linker cannot write into paths containing Chinese characters.

## Repository layout

```
rust-core/                 Rust crate (cdylib + rlib), JNI exports and tests
java/                      Thin NeoForge 21.1 Java bridge + resources
scripts/build_mod.py       Rust + javac + jar build
scripts/make_promo.py      Bilingual data-card promo image renderer
docs/TEST_RECORD.md        English test record
docs/测试记录.md           Chinese test record
docs/test-results.json     Numbers used by the promo images
docs/test-evidence/        Raw logs, RCON output and test datapack
promo/                     Data-based promotional images
release/                   Built jar + SHA-256 sums
tests/jni-harness/         Standalone JNI (same class name) test harness
```

## Links

- GitHub: https://github.com/deng-bo-tao/NoInvincibilityFrames-NeoForge-1.21.1
- GitHub Release v1.1.0: https://github.com/deng-bo-tao/NoInvincibilityFrames-NeoForge-1.21.1/releases/tag/v1.1.0
- MC百科 (Chinese Minecraft encyclopedia): https://www.mcmod.cn/ — submission entry uses the Chinese name **无无敌帧** / English name **No Invincibility Frames**
- MC百科 submission pack (Chinese): [docs/MCMOD_SUBMISSION.md](docs/MCMOD_SUBMISSION.md)
- Source of truth for test data: [docs/test-results.json](docs/test-results.json)

## License

MIT — see [LICENSE](LICENSE).
