package com.noinvincibilityframes.nativebridge;

public final class NativeBridge {
    static native int nativeInit();
    static native int nativeEvaluate(Object entity, String damageTypeId, boolean targetIsPlayer, int flags, int postHitTicks);

    public static final class Dummy {
        public int invulnerableTime = 20;
    }

    public static void main(String[] args) {
        System.load(args[0]);
        System.out.println("ABI=" + nativeInit());
        int scope = 1 | 2 | 4 | 16; // enabled, player attack, TACZ, affect players
        Dummy d = new Dummy();
        int r = nativeEvaluate(d, "tacz:bullet", false, scope, 0);
        System.out.println("tacz:bullet -> r=" + r + " invulnerableTime=" + d.invulnerableTime);
        if (r != 0 || d.invulnerableTime != 0) throw new AssertionError("TACZ match failed");

        d = new Dummy();
        r = nativeEvaluate(d, "tacz:bullet_ignore_armor", false, scope, 0);
        System.out.println("tacz:bullet_ignore_armor -> r=" + r + " invulnerableTime=" + d.invulnerableTime);
        if (r != 0 || d.invulnerableTime != 0) throw new AssertionError("TACZ ignore armor match failed");

        d = new Dummy();
        r = nativeEvaluate(d, "minecraft:fall", false, scope, 0);
        System.out.println("minecraft:fall (scope=melee+tacz) -> r=" + r + " invulnerableTime=" + d.invulnerableTime);
        if (r != -1 || d.invulnerableTime != 20) throw new AssertionError("non-match must be untouched");

        d = new Dummy();
        r = nativeEvaluate(d, "minecraft:player_attack", true, scope, 5);
        System.out.println("player_attack on player -> r=" + r + " invulnerableTime=" + d.invulnerableTime);
        if (r != 5 || d.invulnerableTime != 0) throw new AssertionError("post ticks / player flags failed");

        d = new Dummy();
        r = nativeEvaluate(d, "minecraft:player_attack", true, 1 | 2, 0);
        System.out.println("player_attack on player without FLAG_AFFECT_PLAYERS -> r=" + r + " invulnerableTime=" + d.invulnerableTime);
        if (r != -1 || d.invulnerableTime != 20) throw new AssertionError("affect players false failed");

        d = new Dummy();
        r = nativeEvaluate(d, "minecraft:fall", false, 1 | 8 | 16, 0);
        System.out.println("minecraft:fall (all damage) -> r=" + r + " invulnerableTime=" + d.invulnerableTime);
        if (r != 0 || d.invulnerableTime != 0) throw new AssertionError("all damage failed");
        System.out.println("JNI_HARNESS_OK");
    }
}
