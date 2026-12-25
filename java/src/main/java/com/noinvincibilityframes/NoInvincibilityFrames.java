package com.noinvincibilityframes;

import com.mojang.logging.LogUtils;
import com.noinvincibilityframes.client.ClientConfigScreen;
import com.noinvincibilityframes.config.NoInvincibilityFramesConfig;
import com.noinvincibilityframes.nativebridge.NativeBridge;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.config.ModConfig;
import net.neoforged.fml.loading.FMLEnvironment;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import org.slf4j.Logger;

/**
 * No Invincibility Frames — NeoForge 1.21.1 port of the invulnerability-frame removal mod.
 *
 * <p>The Java layer is deliberately small: it registers the ModConfigSpec +
 * ConfigurationScreen, listens to NeoForge's LivingIncomingDamageEvent and
 * delegates every decision to the Rust native core through JNI. The Rust core
 * decides which damage types match and directly clears the target's
 * invulnerableTime via JNI; this class then writes the returned post-hit tick
 * value into the damage container so NeoForge's own hurt logic honours it.</p>
 */
@Mod(NoInvincibilityFrames.MOD_ID)
public final class NoInvincibilityFrames {
    public static final String MOD_ID = "noinvincibilityframes";
    public static final Logger LOGGER = LogUtils.getLogger();

    public NoInvincibilityFrames(ModContainer modContainer) {
        modContainer.registerConfig(ModConfig.Type.COMMON, NoInvincibilityFramesConfig.SPEC);

        if (FMLEnvironment.dist.isClient()) {
            ClientConfigScreen.register(modContainer);
        }

        boolean nativeLoaded = NativeBridge.init();
        LOGGER.info("[No Invincibility Frames] Native core loaded={} ({}) ; config=COMMON ; Mods screen config screen={}",
                nativeLoaded, NativeBridge.loadError(), FMLEnvironment.dist.isClient());

        NeoForge.EVENT_BUS.addListener(NoInvincibilityFrames::onIncomingDamage);
    }

    private static void onIncomingDamage(LivingIncomingDamageEvent event) {
        LivingEntity target = event.getEntity();
        DamageSource source = event.getSource();

        String damageTypeId = source.typeHolder().unwrapKey()
                .map(key -> key.location().toString())
                .orElseGet(source::getMsgId);
        boolean targetIsPlayer = target instanceof Player;

        int flags = NoInvincibilityFramesConfig.flags();
        int postHitTicks = NoInvincibilityFramesConfig.POST_HIT_INVULNERABILITY_TICKS.get();
        int result = NativeBridge.evaluate(target, damageTypeId, targetIsPlayer, flags, postHitTicks);

        if (result >= 0) {
            // Rust already clears the field through JNI when the native core is
            // available. Also clear it here so the Java fallback path and any
            // failed JNI field lookup behave identically.
            target.invulnerableTime = 0;
            event.setInvulnerabilityTicks(result);
        }
    }
}
