# No Invincibility Frames 1.1.0 — Test Record (2026-12-25)

Chinese version: [测试记录.md](测试记录.md)

Environment:

- Rust: `stable-x86_64-pc-windows-gnu`, rustc 1.100.1 / cargo 1.100.1 (`E:\rust`)
- JDK 21: `E:\mc\_jdk\jdk-21.0.13.1+2`
- Minecraft 1.21.1 / NeoForge 21.1.268 dedicated server (official installer, offline; libraries from `.minecraft/libraries` and the USTC BMCLAPI mirror)
- TACZ: `tacz-neoforge-1.21.1-1.2.0-hotfix2.jar`
- Artifact: `noinvincibilityframes-neoforge-1.21.1-1.1.0.jar` (529,041 bytes; SHA-256 `d3e83ff4aa12709f68fb0a6874685c7a6bbaeceddae9a9b3018065c617d1cb1e`)

## 1. Rust unit tests

Run `cargo test` in `rust-core` (with `CARGO_TARGET_DIR` on an ASCII-only path). Result:

```
test result: ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out
```

Coverage: master switch, default scope (`player_attack` + four TACZ damage types), non-matching types, all-damage scope, player-target filter, post-tick clamping, TACZ prefix detection.

## 2. Standalone JNI harness (DLL field mutation)

Source: `tests/jni-harness/com/noinvincibilityframes/nativebridge/NativeBridge.java` (same class/package name as the real bridge, declares the native methods directly; **not part of the shipped jar**).

Output (`docs/test-evidence/jni-harness-output.txt`):

```
ABI=10000
tacz:bullet -> r=0 invulnerableTime=0
tacz:bullet_ignore_armor -> r=0 invulnerableTime=0
minecraft:fall (scope=melee+tacz) -> r=-1 invulnerableTime=20
player_attack on player -> r=5 invulnerableTime=0
player_attack on player without FLAG_AFFECT_PLAYERS -> r=-1 invulnerableTime=20
minecraft:fall (all damage) -> r=0 invulnerableTime=0
JNI_HARNESS_OK
```

Conclusion: an ordinary JVM can load the Rust DLL; `nativeEvaluate` changes `Dummy.invulnerableTime` (same name and type as MC `Entity.invulnerableTime`) from 20 to 0 through JNI; non-matching damage leaves the field untouched; the post-tick return value is correct.

## 3. NeoForge 21.1.268 dedicated server

Server directory: `E:\mc\noinvincibilityframes_nf_server`; started with:

```powershell
java '@user_jvm_args.txt' '@libraries/net/neoforged/neoforge/21.1.268/win_args.txt' nogui
```

Startup log (`docs/test-evidence/server-1.1.0.log`):

```
Found mod file "noinvincibilityframes-neoforge-1.21.1-1.1.0.jar" ...
No Invincibility Frames 1.1.0 (noinvincibilityframes)
[16:38:18] [modloading-worker-0/INFO] [co.no.NoInvincibilityFrames/]: [No Invincibility Frames] Native core loaded=true (loaded) ; config=COMMON ; Mods screen config screen=false
...
Done (3.156s)!
RCON running on 0.0.0.0:25576
```

The generated default config is kept at `docs/test-evidence/noinvincibilityframes-common.toml`. The DLL is extracted to `config/noinvincibilityframes/native/no_invincibility_frames_core-1.1.0.dll`.

### 3.1 Test datapack

`docs/test-evidence/iframes_test/` (copy to the server's `world/datapacks/iframes_test`, then `/reload`).  
Before each test, `function iframes_test:summon` removes the old test zombie and summons a NoAI zombie at 0 100 0 with 20 health. Each test function runs two `/damage` commands in the same tick; then RCON runs `data get entity @e[type=minecraft:zombie,tag=iframes_test,limit=1] Health`.

Actual RCON output excerpt (full file: `docs/test-evidence/rcon-test-results-1.1.0.txt`):

```
===== twice_player_attack =====
  Zombie has the following entity data: 10.16f
===== twice_fall =====
  Zombie has the following entity data: 15.0f
===== player_attack_then_fall =====
  Zombie has the following entity data: 10.08f
===== fall_then_player_attack =====
  Zombie has the following entity data: 10.08f
===== twice_tacz =====
  Zombie has the following entity data: 10.16f
===== tacz_then_fall =====
  Zombie has the following entity data: 10.08f
===== config: post_hit_invulnerability_ticks=20 =====
===== twice_player_attack =====
  Zombie has the following entity data: 10.16f
===== player_attack_then_fall =====
  Zombie has the following entity data: 15.08f
===== config: affect_all_damage=true, post=0 =====
===== twice_fall =====
  Zombie has the following entity data: 10.0f
===== player_attack_then_fall =====
  Zombie has the following entity data: 10.08f
```

The zombie's 2 armor points make `player_attack` / `tacz:bullet` deal 4.92 per hit; `fall` deals 5.0.

| Test | Config | Health after | Conclusion |
|---|---|---:|---|
| `twice_player_attack` | default | **10.16** | both player_attack hits landed |
| `twice_fall` | default | **15.0** | unselected fall still had vanilla cooldown for the second hit |
| `player_attack_then_fall` | default | **10.08** | no invulnerability frames left after player_attack |
| `fall_then_player_attack` | default | **10.08** | player_attack bypassed existing fall cooldown |
| `twice_tacz` | default + TACZ 1.2.0-hotfix2 | **10.16** | both TACZ hits landed |
| `tacz_then_fall` | default + TACZ | **10.08** | TACZ bullet left no invulnerability frames |
| `twice_player_attack` | post ticks=20 | **10.16** | selected player_attack still landed consecutively |
| `player_attack_then_fall` | post ticks=20 | **15.08** | configured 20-tick cooldown left for other damage; fall blocked |
| `twice_fall` | affect_all_damage=true | **10.0** | all-damage scope: both fall hits landed |

Config evidence logs: `docs/test-evidence/server-post20-1.1.0.log`, `docs/test-evidence/server-alldamage-1.1.0.log`.

## 4. Client (1.1.0, full 78+ mod instance)

After 1.1.0 was installed into the main NeoForge instance, the client was restarted at 16:45 local time and loaded the renamed jar together with the full 78+ mod pack. `logs/latest.log` (`docs/test-evidence/client-1.1.0-startup.txt`):

```
[2512月2026 16:45:33.000] [main/INFO] [...ModDiscoverer/SCAN]: Found mod file "noinvincibilityframes-neoforge-1.21.1-1.1.0.jar" ...
		No Invincibility Frames 1.1.0 (noinvincibilityframes)
[2512月2026 16:45:41.918] [modloading-worker-0/INFO] [com.noinvincibilityframes.NoInvincibilityFrames/]: [No Invincibility Frames] Native core loaded=true (loaded) ; config=COMMON ; Mods screen config screen=true
```

No WARN/ERROR lines mentioning the mod were present. The new config file `config/noinvincibilityframes-common.toml` was generated with all defaults, and the native DLL was extracted to `config/noinvincibilityframes/native/no_invincibility_frames_core-1.1.0.dll`. The earlier 1.0.0 build (previous name) had also started on the same full client.

**Config screen**: the client log above confirms that the screen factory was registered (`Mods screen config screen=true`); labels/tooltips come from `assets/noinvincibilityframes/lang/zh_cn.json` and `en_us.json`. Automated UI click/screenshot verification was not performed (CUA access to the Java process timed out); config values were proven effective through server restarts and the `/damage` tests above.

## 5. Rename regression checks

- Source scan: no remaining old package/native symbol/mod id references (`rustiframes`, `RustIFrames`, etc.).
- `cargo test`: 6/6. JNI harness passed with the new exported symbols (`Java_com_noinvincibilityframes_...`; `JNI_HARNESS_OK`).
- Dedicated server loaded `No Invincibility Frames 1.1.0 (noinvincibilityframes)` with `Native core loaded=true`.
- New config path `config/noinvincibilityframes-common.toml` was generated and read (post ticks=20 test).

## 6. Reproduction

1. Build the jar following `README.md` / `README.zh-CN.md`.
2. Copy `docs/test-evidence/iframes_test` to the test world's `datapacks`, then `/reload`.
3. Run the functions from section 3 via RCON and read `data get ... Health`.
4. Compare with `docs/test-results.json`; regenerate the promo images with `python scripts/make_promo.py`.
