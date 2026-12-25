package com.noinvincibilityframes.config;

import com.noinvincibilityframes.nativebridge.NativeBridge;
import net.neoforged.neoforge.common.ModConfigSpec;

/**
 * NeoForge ModConfigSpec (COMMON, config/noinvincibilityframes-common.toml).
 * The same SPEC drives the Mods screen -> Config screen via ConfigurationScreen.
 */
public final class NoInvincibilityFramesConfig {
    public static final ModConfigSpec SPEC;

    public static final ModConfigSpec.BooleanValue ENABLED;
    public static final ModConfigSpec.BooleanValue AFFECT_PLAYER_ATTACK;
    public static final ModConfigSpec.BooleanValue AFFECT_TACZ_GUNS;
    public static final ModConfigSpec.BooleanValue AFFECT_ALL_DAMAGE;
    public static final ModConfigSpec.BooleanValue AFFECT_PLAYERS;
    public static final ModConfigSpec.IntValue POST_HIT_INVULNERABILITY_TICKS;

    static {
        ModConfigSpec.Builder builder = new ModConfigSpec.Builder();

        ENABLED = builder
                .comment("Master switch for the mod. true = manage invulnerability frames.",
                        "总开关：true = 启用无敌帧控制。")
                .translation("noinvincibilityframes.configuration.enabled")
                .define("enabled", true);
        AFFECT_PLAYER_ATTACK = builder
                .comment("Cancel invulnerability frames for minecraft:player_attack (melee and player attacks).",
                        "对 minecraft:player_attack（近战 / 玩家攻击）取消受击无敌帧。")
                .translation("noinvincibilityframes.configuration.affectPlayerAttack")
                .define("affect_player_attack", true);
        AFFECT_TACZ_GUNS = builder
                .comment("Cancel invulnerability frames for TACZ gun damage (all tacz:bullet* damage types).",
                        "对 TACZ 枪械伤害（所有 tacz:bullet* 伤害类型）取消受击无敌帧。")
                .translation("noinvincibilityframes.configuration.affectTaczGuns")
                .define("affect_tacz_guns", true);
        AFFECT_ALL_DAMAGE = builder
                .comment("If true, every damage source (mobs, fire, fall, other mods, ...) matches. Overrides the two options above.",
                        "如果为 true，则所有伤害来源（生物、火焰、摔落、其他模组等）都匹配，并覆盖上面两项。")
                .translation("noinvincibilityframes.configuration.affectAllDamage")
                .define("affect_all_damage", false);
        AFFECT_PLAYERS = builder
                .comment("If true, the mod also affects player targets. Set false to leave player hurt cooldowns untouched.",
                        "如果为 true，模组同样作用于玩家目标；设为 false 则不改玩家受击冷却。")
                .translation("noinvincibilityframes.configuration.affectPlayers")
                .define("affect_players", true);
        POST_HIT_INVULNERABILITY_TICKS = builder
                .comment("Invulnerability ticks left on the target after a matched hit. 0 = completely cancel. Range 0..20.",
                        "匹配的伤害命中后，目标保留的无敌帧 tick 数。0 = 完全取消；范围 0..20。",
                        "Selected damage sources always bypass existing cooldown; this value controls the cooldown left for other damage.",
                        "被选中的伤害来源始终无视已有冷却；此值控制命中后留给其他伤害的无敌帧。")
                .translation("noinvincibilityframes.configuration.postHitInvulnerabilityTicks")
                .defineInRange("post_hit_invulnerability_ticks", 0, 0, 20);
        SPEC = builder.build();
    }

    private NoInvincibilityFramesConfig() {
    }

    /** Pack the current config into the bit flags shared with the Rust core. */
    public static int flags() {
        int flags = 0;
        if (ENABLED.get()) flags |= NativeBridge.FLAG_ENABLED;
        if (AFFECT_PLAYER_ATTACK.get()) flags |= NativeBridge.FLAG_AFFECT_PLAYER_ATTACK;
        if (AFFECT_TACZ_GUNS.get()) flags |= NativeBridge.FLAG_AFFECT_TACZ_GUNS;
        if (AFFECT_ALL_DAMAGE.get()) flags |= NativeBridge.FLAG_AFFECT_ALL_DAMAGE;
        if (AFFECT_PLAYERS.get()) flags |= NativeBridge.FLAG_AFFECT_PLAYERS;
        return flags;
    }
}
