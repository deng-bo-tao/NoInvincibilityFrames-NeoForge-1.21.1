# 无无敌帧（No Invincibility Frames）

[English README](README.md)

![无无敌帧 — 实测数据](promo/promo-zh_CN.png)

**无无敌帧**是一个面向 Minecraft **1.21.1 / NeoForge 21.1.268** 的模组：对指定的伤害来源取消受击无敌帧。规则判断与无敌帧清除由 **Rust** 实现（原生 cdylib，通过 JNI 调用）；极薄的 Java 层只负责接入 NeoForge 的事件、配置和模组界面。

- Mod ID：`noinvincibilityframes`
- 版本：`1.1.0`
- 要求：Minecraft 1.21.1、NeoForge 21.1.268+、Java 21+
- TACZ 为可选依赖；存在时默认支持
- 开源协议：MIT
- 下载：[release/noinvincibilityframes-neoforge-1.21.1-1.1.0.jar](release/noinvincibilityframes-neoforge-1.21.1-1.1.0.jar)

## 原创声明

**无无敌帧（No Invincibility Frames）** 是 **deng-bo-tao**（GitHub: [@deng-bo-tao](https://github.com/deng-bo-tao)）于 2026-12-25 首次创建的原创项目，不是其他模组的 fork 或重新打包复制。1.0.0 的旧名称 *Rust IFrames* 是本人同一项目的早期版本，但该 1.0.0 **未单独公开**在公共仓库中——公开 Git 历史从 1.1.0（`d487455`）开始。原始 1.0.0 jar 已存档在 [history/rustiframes-1.0.0/](history/rustiframes-1.0.0/)。项目不包含其他模组的代码或资源；可选的 TACZ 兼容只使用公开的 `tacz:bullet*` 伤害类型 ID。完整的中英文声明（包括公开 Git 历史能核实到什么程度）见 [ORIGINALITY.md](ORIGINALITY.md)。

## 功能

- **玩家近战 / 玩家归属攻击**（`minecraft:player_attack`）：无视已有受击冷却，命中后不留无敌帧。
- **TACZ 枪械**（`tacz:bullet`、`tacz:bullet_ignore_armor`、`tacz:bullet_void`、`tacz:bullet_void_ignore_armor`）：同样生效。
- **不使用 Mixin**：只使用 NeoForge 官方的 `LivingIncomingDamageEvent` 与 `ModConfigSpec` API，兼容面更宽。
- **模组界面配置**：通过 NeoForge 自带 `ConfigurationScreen`（`IConfigScreenFactory`）接入「模组」界面的配置入口；也可直接编辑 `config/noinvincibilityframes-common.toml`。
- **中英文双语**：配置界面（`en_us` / `zh_cn`）、README、宣传图均提供中英文。
- **Rust 原生核心**：Windows x64 上加载随 jar 打包的 Rust DLL；不可用平台走等价的 Java 规则镜像 fallback。

## 安装

1. 把 [noinvincibilityframes-neoforge-1.21.1-1.1.0.jar](release/noinvincibilityframes-neoforge-1.21.1-1.1.0.jar) 放进 NeoForge 1.21.1 实例的 `mods` 目录。
2. 启动游戏，会自动生成 `config/noinvincibilityframes-common.toml`。
3. 游戏内：**模组 → No Invincibility Frames → 配置（Config）**（主菜单和暂停菜单的模组按钮里都有）。

Rust DLL 会解压到 `config/noinvincibilityframes/native/no_invincibility_frames_core-1.1.0.dll`。

## 配置

| 配置键 | 默认 | 说明 |
|---|---:|---|
| `enabled` | `true` | 总开关；关闭后完全不干预。 |
| `affect_player_attack` | `true` | 匹配 `minecraft:player_attack`（玩家近战 / 玩家归属攻击）。 |
| `affect_tacz_guns` | `true` | 匹配全部 TACZ 子弹伤害类型（`tacz:bullet*`，包括穿甲与虚空变体）。 |
| `affect_all_damage` | `false` | 匹配所有伤害来源（生物、火焰、摔落、其他模组等），覆盖上面两项。 |
| `affect_players` | `true` | 是否同样作用于玩家目标；`false` 则只影响生物。 |
| `post_hit_invulnerability_ticks` | `0` | 匹配的伤害命中后，留给**其他**伤害的无敌帧 tick 数（0..20）。`0` = 完全取消。 |

被本模组选中的伤害来源始终会先无视已有冷却；命中后再留下 `post_hit_invulnerability_ticks` 给其他伤害。例如设为 `20` 时，未选中的伤害仍会被 1 秒无敌帧挡住，而玩家攻击 / TACZ 子弹仍可连续命中。

### 多语言说明

- 配置界面标签与提示：`assets/noinvincibilityframes/lang/zh_cn.json`、`en_us.json`。
- 文档：中文（本文件）与 [English README](README.md)。
- 宣传图：中文 [promo-zh_CN.png](promo/promo-zh_CN.png) 与英文 [promo-en_US.png](promo/promo-en_US.png)；16:10 的 MC百科封面：中文 [cover-16x10-zh_CN.png](promo/cover-16x10-zh_CN.png) 与英文 [cover-16x10-en_US.png](promo/cover-16x10-en_US.png)。
- NeoForge 21.1 的模组列表会把 `displayName` 按字面显示，因此游戏内列表中的名字在两种语言下都是英文名 **No Invincibility Frames**；**无无敌帧** 是本模组的中文名，用于中文 README、MC百科条目与中文宣传图。

## 实现原理

NeoForge 只加载 JVM 字节码，无法直接加载纯 Rust 模组，因此采用标准的原生模组结构：

1. `rust-core/src/lib.rs` 编译为 Rust `cdylib`（Windows x64 下为 `no_invincibility_frames_core.dll`）。
2. Java 的 `LivingIncomingDamageEvent` 监听器从 `DamageSource` 取出伤害类型 id，并把配置打包成标志位。
3. 通过 JNI 进入 Rust 的 `NativeBridge.nativeEvaluate(...)`。Rust 判断伤害类型是否匹配；匹配时通过 JNI 把目标的 `invulnerableTime` 字段直接设为 `0`。
4. Rust 返回配置的命中后 tick 数；Java 用 `event.setInvulnerabilityTicks(...)` 写入。

NeoForge 21.1 中，`LivingEntity.hurt` 会在原版无敌帧检查之前触发 `LivingIncomingDamageEvent`，并在之后读取 `DamageContainer.getPostAttackInvulnerabilityTicks()` 来设置 `invulnerableTime`，因此不需要 Mixin。

主要源码：

- [rust-core/src/lib.rs](rust-core/src/lib.rs)：Rust 规则、JNI 导出、字段写入
- [NativeBridge.java](java/src/main/java/com/noinvincibilityframes/nativebridge/NativeBridge.java)：DLL 解压/加载、ABI 检查、Java fallback
- [NoInvincibilityFrames.java](java/src/main/java/com/noinvincibilityframes/NoInvincibilityFrames.java)：NeoForge 入口与事件监听
- [NoInvincibilityFramesConfig.java](java/src/main/java/com/noinvincibilityframes/config/NoInvincibilityFramesConfig.java)：`ModConfigSpec`
- [ClientConfigScreen.java](java/src/main/java/com/noinvincibilityframes/client/ClientConfigScreen.java)：模组列表配置入口

## 实测数据

以下数字全部来自 **1.1.0 在 NeoForge 21.1.268 专用服**的真实测试：同一函数在同一 tick 内对 20 点生命的 NoAI 僵尸发两次 `/damage`，再用 RCON 的 `data get ... Health` 读取结果。僵尸有 2 点护甲，因此每次 `minecraft:player_attack` / `tacz:bullet` 实际减少 4.92；`minecraft:fall` 每次都减少 5.0。

| 测试（同一 tick） | 配置 | 之后生命值 | 含义 |
|---|---|---:|---|
| 2 × `minecraft:player_attack` | 默认 | **10.16** | 两次都命中 |
| `player_attack` → `fall` | 默认 | **10.08** | 玩家攻击之后没有留下无敌帧 |
| `fall` → `player_attack` | 默认 | **10.08** | 玩家攻击无视已有的摔落无敌帧 |
| 2 × `tacz:bullet`（加装 TACZ 1.2.0-hotfix2） | 默认 | **10.16** | 两次 TACZ 子弹都命中 |
| `tacz:bullet` → `fall` | 默认 | **10.08** | TACZ 子弹之后没有留下无敌帧 |
| 2 × `minecraft:fall`（对照） | 默认 | **15.00** | 未被选中的摔落伤害仍保留原版无敌帧 |
| `player_attack` → `fall` | `post_hit_invulnerability_ticks=20` | **15.08** | 命中的玩家攻击仍生效，其他伤害按配置看到 20 tick 无敌帧 |
| 2 × `minecraft:fall` | `affect_all_damage=true` | **10.00** | 全部伤害范围也取消了摔落无敌帧 |

其他验证：

- `rust-core` 的 `cargo test`：**6 项全部通过**（规则选择、开关、TACZ 前缀、post ticks 钳制）。
- 独立 JNI harness：DLL 加载成功（ABI 10000）；`tacz:bullet` 命中时 Java 对象的 `invulnerableTime` 从 20 变成 0，非匹配的 `minecraft:fall` 保持 20；玩家目标、`affect_players`、post ticks 返回值均正确（`JNI_HARNESS_OK`）。
- 专用服日志：`No Invincibility Frames 1.1.0 (noinvincibilityframes)`、`Native core loaded=true (loaded) ; config=COMMON`。
- 重命名并安装后，1.1.0 在完整 78+ 模组主实例客户端上启动成功：`logs/latest.log` 含 `Found mod file "noinvincibilityframes-neoforge-1.21.1-1.1.0.jar"`、`No Invincibility Frames 1.1.0 (noinvincibilityframes)` 以及 `Native core loaded=true (loaded) ; config=COMMON ; Mods screen config screen=true`；没有提到本模组的 WARN/ERROR 行。新的 `config/noinvincibilityframes-common.toml` 已按默认值生成，DLL 解压到 `config/noinvincibilityframes/native/no_invincibility_frames_core-1.1.0.dll`。（此前的 1.0.0 构建也曾在同一完整客户端启动成功。）

完整记录：[docs/测试记录.md](docs/测试记录.md) · RCON 原始输出：[docs/test-evidence/rcon-test-results-1.1.0.txt](docs/test-evidence/rcon-test-results-1.1.0.txt) · JNI 输出：[docs/test-evidence/jni-harness-output.txt](docs/test-evidence/jni-harness-output.txt)

## 从源码构建

本机开发环境：

- Rust `stable-x86_64-pc-windows-gnu`（rustc 1.100.1、cargo 1.100.1），位于 `E:\rust`
- JDK 21，位于 `E:\mc\_jdk\jdk-21.0.13.1+2`
- NeoForge 21.1.268 与 Minecraft 1.21.1 Mojmap 库在 `E:\mc\.minecraft\libraries`；Mojmap 命名 jar 在 `E:\mc\_mc_named.jar`

构建 jar 并运行 Rust 测试：

```powershell
python scripts/build_mod.py
```

脚本会：对 `rust-core` 执行 `cargo build --release` 和 `cargo test` → 用 `javac` 编译 Java 层 → 把类文件、资源与原生 DLL 打进 `release/`。路径可用 `RUST_CARGO`、`JDK_HOME`、`MC_LIBRARIES`、`MC_NAMED_JAR`、`RUST_TARGET_DIR`、`NOINVINCIBILITYFRAMES_BUILD` 覆盖（见脚本开头的说明）。

重新生成两张基于实测数据的宣传图：

```powershell
python scripts/make_promo.py
```

在 Windows GNU 工具链上，Cargo 目标目录必须是纯 ASCII 路径（MinGW 链接器无法写入含中文字符的路径）。

## 仓库结构

```
rust-core/                 Rust crate（cdylib + rlib），包含 JNI 导出和测试
java/                      极薄的 NeoForge 21.1 Java 层和资源
scripts/build_mod.py       Rust + javac + jar 构建脚本
scripts/make_promo.py      中英文数据宣传图渲染脚本
docs/TEST_RECORD.md        英文测试记录
docs/测试记录.md           中文测试记录
docs/test-results.json     宣传图所用的实测数据
docs/test-evidence/        原始日志、RCON 输出、测试数据包
promo/                     基于实测数据的宣传图
release/                   构建出的 jar 与 SHA-256
tests/jni-harness/         独立 JNI 测试 harness（同名类）
```

## 链接

- GitHub：https://github.com/deng-bo-tao/NoInvincibilityFrames-NeoForge-1.21.1
- GitHub Release v1.1.0：https://github.com/deng-bo-tao/NoInvincibilityFrames-NeoForge-1.21.1/releases/tag/v1.1.0
- MC百科：https://www.mcmod.cn/ — 收录条目中文名 **无无敌帧**，英文名 **No Invincibility Frames**
- MC百科投稿材料（中文）：[docs/MCMOD_SUBMISSION.md](docs/MCMOD_SUBMISSION.md)
- 实测数据源：[docs/test-results.json](docs/test-results.json)

## 许可证

MIT — 见 [LICENSE](LICENSE)。
