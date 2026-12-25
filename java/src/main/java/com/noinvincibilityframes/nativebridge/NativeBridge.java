package com.noinvincibilityframes.nativebridge;

import com.noinvincibilityframes.NoInvincibilityFrames;
import net.neoforged.fml.loading.FMLPaths;

import java.io.IOException;
import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Locale;

/**
 * Thin JNI bridge to the Rust cdylib in this jar.
 *
 * <p>The Rust library owns the rule evaluation and clears the Minecraft
 * target's {@code invulnerableTime} field via JNI. This class only locates and
 * loads the native library and falls back to an equivalent Java rule engine
 * if the native library is unavailable (for example on an unsupported OS).</p>
 */
public final class NativeBridge {
    public static final int ABI_VERSION = 10_000;

    public static final int FLAG_ENABLED = 1 << 0;
    public static final int FLAG_AFFECT_PLAYER_ATTACK = 1 << 1;
    public static final int FLAG_AFFECT_TACZ_GUNS = 1 << 2;
    public static final int FLAG_AFFECT_ALL_DAMAGE = 1 << 3;
    public static final int FLAG_AFFECT_PLAYERS = 1 << 4;

    private static final String NATIVE_RESOURCE = "/native/windows-x86_64/no_invincibility_frames_core.dll";
    private static final String NATIVE_VERSION = "1.1.0";

    private static boolean loadAttempted;
    private static volatile boolean loaded;
    private static String loadError = "not attempted";

    private NativeBridge() {
    }

    public static synchronized boolean init() {
        if (loadAttempted) {
            return loaded;
        }
        loadAttempted = true;

        try {
            String os = System.getProperty("os.name", "").toLowerCase(Locale.ROOT);
            String arch = System.getProperty("os.arch", "").toLowerCase(Locale.ROOT);
            if (!os.contains("win") || !(arch.equals("amd64") || arch.equals("x86_64"))) {
                loadError = "unsupported platform: " + os + " / " + arch;
                return false;
            }

            Path nativeDir = FMLPaths.CONFIGDIR.get().resolve("noinvincibilityframes").resolve("native");
            Files.createDirectories(nativeDir);
            Path dll = nativeDir.resolve("no_invincibility_frames_core-" + NATIVE_VERSION + ".dll");

            try (InputStream in = NativeBridge.class.getResourceAsStream(NATIVE_RESOURCE)) {
                if (in == null) {
                    throw new IOException("missing bundled native library " + NATIVE_RESOURCE);
                }
                byte[] bytes = in.readAllBytes();
                if (!Files.exists(dll) || Files.size(dll) != bytes.length) {
                    Files.write(dll, bytes);
                }
            }

            System.load(dll.toAbsolutePath().toString());
            int abi = nativeInit();
            if (abi != ABI_VERSION) {
                loadError = "ABI mismatch: got " + abi + ", expected " + ABI_VERSION;
                return false;
            }

            loaded = true;
            loadError = "loaded";
            return true;
        } catch (Throwable t) {
            loadError = t.getClass().getSimpleName() + ": " + t.getMessage();
            NoInvincibilityFrames.LOGGER.warn("[No Invincibility Frames] Rust native core failed to load; using Java fallback: {}", loadError);
            return false;
        }
    }

    public static boolean isLoaded() {
        return loaded;
    }

    public static String loadError() {
        return loadError;
    }

    /**
     * Evaluate one incoming damage event. A non-negative return value means the
     * event matched; the Java event bridge must clear the target's current
     * invulnerable time and set this value as the post-hit invulnerability ticks.
     * A value of -1 means "leave this damage alone".
     */
    public static int evaluate(Object target, String damageTypeId, boolean targetIsPlayer,
                               int flags, int postHitTicks) {
        if (loaded) {
            try {
                int result = nativeEvaluate(target, damageTypeId, targetIsPlayer, flags, postHitTicks);
                if (result >= -1) {
                    return result;
                }
            } catch (Throwable t) {
                loaded = false;
                loadError = t.getClass().getSimpleName() + ": " + t.getMessage();
                NoInvincibilityFrames.LOGGER.warn("[No Invincibility Frames] Rust native call failed; switching to Java fallback: {}", loadError);
            }
        }
        return evaluateFallback(damageTypeId, targetIsPlayer, flags, postHitTicks);
    }

    /** Java mirror of the Rust rules, only used when the native core is unavailable. */
    static int evaluateFallback(String damageTypeId, boolean targetIsPlayer, int flags, int postHitTicks) {
        if ((flags & FLAG_ENABLED) == 0) {
            return -1;
        }
        if (targetIsPlayer && (flags & FLAG_AFFECT_PLAYERS) == 0) {
            return -1;
        }
        boolean tacz = damageTypeId != null && (damageTypeId.startsWith("tacz:bullet_") || damageTypeId.equals("tacz:bullet"));
        boolean playerAttack = "minecraft:player_attack".equals(damageTypeId);
        boolean allDamage = (flags & FLAG_AFFECT_ALL_DAMAGE) != 0 && damageTypeId != null && !damageTypeId.isEmpty();
        boolean selected = allDamage
                || (playerAttack && (flags & FLAG_AFFECT_PLAYER_ATTACK) != 0)
                || (tacz && (flags & FLAG_AFFECT_TACZ_GUNS) != 0);
        if (!selected) {
            return -1;
        }
        return Math.max(0, Math.min(20, postHitTicks));
    }

    private static native int nativeInit();

    private static native int nativeEvaluate(Object entity, String damageTypeId, boolean targetIsPlayer,
                                             int flags, int postHitTicks);
}
