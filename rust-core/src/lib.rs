//! Rust native core for the No Invincibility Frames NeoForge mod.
//!
//! The mod's Java side is only a thin NeoForge event / config / UI bridge.
//! This library decides whether an incoming damage source should have its
//! invulnerability frames cancelled and, when it should, directly clears the
//! target's `invulnerableTime` field through JNI.

use jni::objects::{JClass, JObject, JString, JValue};
use jni::sys::{jboolean, jint};
use jni::JNIEnv;

/// ABI version checked by `NativeBridge` when the DLL is loaded.
pub const ABI_VERSION: jint = 10_000;

/// Flag bits shared with `com.noinvincibilityframes.nativebridge.NativeBridge`.
pub const FLAG_ENABLED: jint = 1 << 0;
pub const FLAG_AFFECT_PLAYER_ATTACK: jint = 1 << 1;
pub const FLAG_AFFECT_TACZ_GUNS: jint = 1 << 2;
pub const FLAG_AFFECT_ALL_DAMAGE: jint = 1 << 3;
pub const FLAG_AFFECT_PLAYERS: jint = 1 << 4;

pub const MAX_POST_HIT_TICKS: jint = 20;

/// Decide whether the damage event should have its invulnerability frames
/// cancelled. Returns `-1` when the damage type is not selected, otherwise
/// returns the configured number of post-hit invulnerability ticks (0..20).
pub fn evaluate(damage_type_id: &str, target_is_player: bool, flags: jint, post_hit_ticks: jint) -> jint {
    if flags & FLAG_ENABLED == 0 {
        return -1;
    }

    if target_is_player && flags & FLAG_AFFECT_PLAYERS == 0 {
        return -1;
    }

    let tacz = is_tacz_damage(damage_type_id);
    let player_attack = damage_type_id == "minecraft:player_attack";
    let all_damage = flags & FLAG_AFFECT_ALL_DAMAGE != 0 && !damage_type_id.is_empty();

    let selected = all_damage
        || (player_attack && flags & FLAG_AFFECT_PLAYER_ATTACK != 0)
        || (tacz && flags & FLAG_AFFECT_TACZ_GUNS != 0);

    if !selected {
        return -1;
    }

    post_hit_ticks.clamp(0, MAX_POST_HIT_TICKS)
}

/// TACZ 1.2.0 (NeoForge) uses these four bullet damage types. Matching the
/// prefix also keeps future `tacz:bullet_*` variants covered.
pub fn is_tacz_damage(damage_type_id: &str) -> bool {
    matches!(
        damage_type_id,
        "tacz:bullet" | "tacz:bullet_ignore_armor" | "tacz:bullet_void" | "tacz:bullet_void_ignore_armor"
    ) || damage_type_id.starts_with("tacz:bullet_")
}

#[no_mangle]
pub extern "system" fn Java_com_noinvincibilityframes_nativebridge_NativeBridge_nativeInit(
    _env: JNIEnv,
    _class: JClass,
) -> jint {
    ABI_VERSION
}

/// Called from `NativeBridge.evaluate` for every `LivingIncomingDamageEvent`.
///
/// When a damage source is selected, this clears the target's current
/// `invulnerableTime` so NeoForge's `LivingEntity.hurt` does not take the
/// "already invulnerable" branch. The returned tick count is then written to
/// the event's `DamageContainer` by the Java bridge, so an optional non-zero
/// post-hit cooldown is still honoured for other damage sources.
#[no_mangle]
pub extern "system" fn Java_com_noinvincibilityframes_nativebridge_NativeBridge_nativeEvaluate(
    mut env: JNIEnv,
    _class: JClass,
    entity: JObject,
    damage_type: JString,
    target_is_player: jboolean,
    flags: jint,
    post_hit_ticks: jint,
) -> jint {
    let id: String = match env.get_string(&damage_type) {
        Ok(value) => value.into(),
        Err(_) => return -1,
    };

    let result = evaluate(&id, target_is_player != 0, flags, post_hit_ticks);
    if result < 0 {
        return -1;
    }

    // Entity.invulnerableTime is a public int field on Entity (inherited by
    // LivingEntity). Clear it before NeoForge's cooldown check runs.
    let cleared = clear_invulnerable_time(&mut env, &entity);
    if !cleared {
        // The Java bridge also writes the field as a fallback. Returning the
        // decision anyway keeps the mod usable even if JNI field lookup fails.
    }

    result
}

fn clear_invulnerable_time(env: &mut JNIEnv, entity: &JObject) -> bool {
    env.set_field(entity, "invulnerableTime", "I", JValue::Int(0))
        .is_ok()
}

#[cfg(test)]
mod tests {
    use super::*;

    const ALL: jint = FLAG_ENABLED
        | FLAG_AFFECT_PLAYER_ATTACK
        | FLAG_AFFECT_TACZ_GUNS
        | FLAG_AFFECT_ALL_DAMAGE
        | FLAG_AFFECT_PLAYERS;

    #[test]
    fn disabled_never_matches() {
        assert_eq!(evaluate("minecraft:player_attack", false, FLAG_AFFECT_ALL_DAMAGE, 0), -1);
    }

    #[test]
    fn player_attack_and_tacz_are_selected_by_default_scope() {
        let flags = FLAG_ENABLED | FLAG_AFFECT_PLAYER_ATTACK | FLAG_AFFECT_TACZ_GUNS | FLAG_AFFECT_PLAYERS;
        assert_eq!(evaluate("minecraft:player_attack", false, flags, 0), 0);
        assert_eq!(evaluate("tacz:bullet", false, flags, 0), 0);
        assert_eq!(evaluate("tacz:bullet_ignore_armor", false, flags, 0), 0);
        assert_eq!(evaluate("tacz:bullet_void", false, flags, 0), 0);
        assert_eq!(evaluate("tacz:bullet_void_ignore_armor", false, flags, 0), 0);
        assert_eq!(evaluate("minecraft:mob_attack", false, flags, 0), -1);
        assert_eq!(evaluate("minecraft:fall", false, flags, 0), -1);
    }

    #[test]
    fn all_damage_can_be_selected() {
        let flags = FLAG_ENABLED | FLAG_AFFECT_ALL_DAMAGE | FLAG_AFFECT_PLAYERS;
        assert_eq!(evaluate("minecraft:fall", false, flags, 0), 0);
        assert_eq!(evaluate("minecraft:on_fire", false, flags, 0), 0);
        assert_eq!(evaluate("some_mod:laser", false, flags, 0), 0);
    }

    #[test]
    fn player_targets_respect_affect_players() {
        let flags = FLAG_ENABLED | FLAG_AFFECT_PLAYER_ATTACK;
        assert_eq!(evaluate("minecraft:player_attack", true, flags, 0), -1);
        assert_eq!(evaluate("minecraft:player_attack", false, flags, 0), 0);
        let flags_with_players = flags | FLAG_AFFECT_PLAYERS;
        assert_eq!(evaluate("minecraft:player_attack", true, flags_with_players, 0), 0);
    }

    #[test]
    fn post_hit_ticks_are_clamped() {
        assert_eq!(evaluate("tacz:bullet", false, ALL, -3), 0);
        assert_eq!(evaluate("tacz:bullet", false, ALL, 10), 10);
        assert_eq!(evaluate("tacz:bullet", false, ALL, 99), 20);
    }

    #[test]
    fn tacz_prefix_detection() {
        assert!(is_tacz_damage("tacz:bullet"));
        assert!(is_tacz_damage("tacz:bullet_future"));
        assert!(!is_tacz_damage("tacz:bulletproof"));
        assert!(!is_tacz_damage("minecraft:arrow"));
    }
}
