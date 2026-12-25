# MC百科（mcmod.cn）收录/投稿材料 — 无无敌帧

> 本文件是给「MC百科 → 添加模组 → https://www.mcmod.cn/class/add/」准备的投稿内容。
> MC百科 的添加/编辑页要求登录；未登录时只会显示「尚未登录，请登录后再操作~」。

## 基本信息

- 中文名：**无无敌帧**
- 英文名：**No Invincibility Frames**
- 别称/搜索词：无无敌帧, No Invincibility Frames, No Invincibility-Frames, noinvincibilityframes
- Mod ID：`noinvincibilityframes`
- 作者：deng-bo-tao
- 原创声明：**本人 deng-bo-tao 原创开发**；本项目（含 Rust 原生核心、JNI 桥接、NeoForge 接入、数据宣传图与文档）为原创作品，不是其他模组的 fork、反编译复制或重新打包移植；不包含其他模组代码或资源，可选的 TACZ 兼容只使用公开的 `tacz:bullet*` 伤害类型 ID。1.0.0 的 Rust IFrames 是本人同一项目的早期本地版本，**未单独公开**（公共 Git 历史从 1.1.0 开始，首个提交 `d487455` 已是 1.1.0 全量内容；公开历史本身不能核实 1.0.0）。原始 1.0.0 jar 已作为存档保存在仓库 `history/rustiframes-1.0.0/`（SHA-256 `1FCF86EF5CA2AF07C7309C8DE9F269BC065887B5DB39F8E47F4133686D56BF58`）。完整中英文原创声明见 https://github.com/deng-bo-tao/NoInvincibilityFrames-NeoForge-1.21.1/blob/main/ORIGINALITY.md 。
- 版本：`1.1.0`
- 开源协议：MIT
- 语言：English / 简体中文
- 运行环境：Minecraft 1.21.1；NeoForge 21.1.268+；Java 21+
- 模组类型/元素：辅助 / 实用（受击无敌帧控制；可通过模组界面配置）
- 开发语言：Rust（原生核心，cdylib + JNI）+ 极薄 Java 接入层

## 链接

- GitHub 仓库：https://github.com/deng-bo-tao/NoInvincibilityFrames-NeoForge-1.21.1
- GitHub Release v1.1.0：https://github.com/deng-bo-tao/NoInvincibilityFrames-NeoForge-1.21.1/releases/tag/v1.1.0
- 下载（jar，GitHub Release）：
  https://github.com/deng-bo-tao/NoInvincibilityFrames-NeoForge-1.21.1/releases/download/v1.1.0/noinvincibilityframes-neoforge-1.21.1-1.1.0.jar
- 说明文档：
  - https://github.com/deng-bo-tao/NoInvincibilityFrames-NeoForge-1.21.1/blob/main/README.zh-CN.md
  - https://github.com/deng-bo-tao/NoInvincibilityFrames-NeoForge-1.21.1/blob/main/README.md
- 源码下载（zip）：https://github.com/deng-bo-tao/NoInvincibilityFrames-NeoForge-1.21.1/archive/refs/heads/main.zip
- SHA-256（jar）：`d3e83ff4aa12709f68fb0a6874685c7a6bbaeceddae9a9b3018065c617d1cb1e`

## 一句话简介

**无无敌帧（No Invincibility Frames）** — 用 Rust 原生核心取消 Minecraft 1.21.1 / NeoForge 21.1.268 的受击无敌帧；默认支持玩家近战与 TACZ 枪械，并可在「模组」界面配置。

原创作者：**deng-bo-tao**（GitHub [@deng-bo-tao](https://github.com/deng-bo-tao)）。

## 详细简介（中文，可直接粘贴）

无无敌帧（No Invincibility Frames）是由 **deng-bo-tao 原创开发**的、面向 Minecraft 1.21.1 / NeoForge 21.1.268 的受击无敌帧控制模组。规则判断与无敌帧清除由 Rust 原生核心（cdylib + JNI）完成，Java 层只负责接入 NeoForge 的事件与配置界面。本项目不是其他模组的 fork、反编译复制或重新打包移植；不包含其他模组的代码或资源（TACZ 兼容仅匹配公开的伤害类型 ID）。本项目的公开 Git 历史从 1.1.0 的初始提交 `d487455` 开始；更早的 1.0.0（当时名为 Rust IFrames）是本地、未单独公开的早期版本，原 1.0.0 jar 存档于仓库 `history/rustiframes-1.0.0/`，公开 Git 历史本身不能独立核实它。

默认配置下，玩家近战 / 玩家归属攻击（`minecraft:player_attack`）以及全部 TACZ 枪械子弹伤害（`tacz:bullet`、`tacz:bullet_ignore_armor`、`tacz:bullet_void`、`tacz:bullet_void_ignore_armor`）会无视已有受击冷却，并在命中后不留下受击无敌帧；同一 tick 内的连续命中可以全部结算。其他未被选中的伤害（例如原版摔落伤害）仍保留原版无敌帧。

在游戏内依次打开「模组（Mods）→ No Invincibility Frames → 配置（Config）」，即可使用 NeoForge 自带的配置界面修改选项；配置文件为 `config/noinvincibilityframes-common.toml`。配置项包括：

- 总开关 `enabled`（默认 true）
- 玩家近战 `affect_player_attack`（默认 true）
- TACZ 枪械 `affect_tacz_guns`（默认 true）
- 所有伤害来源 `affect_all_damage`（默认 false；开启后生物、火焰、摔落、其他模组等全部匹配）
- 玩家目标 `affect_players`（默认 true；设为 false 则只影响生物）
- 命中后留给其他伤害的无敌帧 tick 数 `post_hit_invulnerability_ticks`（默认 0，范围 0..20）

配置界面与提示支持中英文；模组的英文名为 No Invincibility Frames，中文名为无无敌帧。不需要 Mixin，只使用 NeoForge 官方事件与配置 API。TACZ 为可选支持；不安装 TACZ 时玩家近战功能仍然可用。

## 实测数据（宣传图依据）

NeoForge 21.1.268 专用服，同一 tick 内执行两次 `/damage`（20 点生命 NoAI 僵尸，2 点护甲）：

| 同 tick 测试 | 配置 | 之后生命值 |
|---|---|---:|
| 2 × `minecraft:player_attack` | 默认 | 10.16 |
| `player_attack` → `fall` | 默认 | 10.08 |
| `fall` → `player_attack` | 默认 | 10.08 |
| 2 × `tacz:bullet`（+ TACZ 1.2.0-hotfix2） | 默认 | 10.16 |
| `tacz:bullet` → `fall` | 默认 | 10.08 |
| 2 × `minecraft:fall`（对照） | 默认 | 15.00 |
| `player_attack` → `fall` | `post_hit_invulnerability_ticks=20` | 15.08 |
| 2 × `minecraft:fall` | `affect_all_damage=true` | 10.00 |

## 图片

- 中文数据宣传图：`promo/promo-zh_CN.png`（1600×900）
  - GitHub raw：https://raw.githubusercontent.com/deng-bo-tao/NoInvincibilityFrames-NeoForge-1.21.1/main/promo/promo-zh_CN.png
  - Release asset：https://github.com/deng-bo-tao/NoInvincibilityFrames-NeoForge-1.21.1/releases/download/v1.1.0/promo-zh_CN.png
- 英文数据宣传图：`promo/promo-en_US.png`（1600×900）
  - Release asset：https://github.com/deng-bo-tao/NoInvincibilityFrames-NeoForge-1.21.1/releases/download/v1.1.0/promo-en_US.png
- 模组图标：`java/src/main/resources/assets/noinvincibilityframes/icon.png`（256×256）

两张宣传图都是按实际 RCON 测试数据渲染的「数据截图」式卡片：20.00 → 10.16 / 10.08 / 15.00，底部标注了实测证据文件。

## 提交状态

- GitHub 仓库、Release v1.1.0、jar 与两张宣传图已上传（2026-12-25）。
- MC百科页面提交 **等待登录**：未登录 `https://www.mcmod.cn/class/add/` 时页面提示「尚未登录，请登录后再操作~」。自动化浏览器在登录前被中断；需要用户先登录 mcmod.cn（或由用户完成提交），然后选择本文件中的简介/图片/链接进行投稿。
