package com.noinvincibilityframes.client;

import net.neoforged.fml.ModContainer;
import net.neoforged.neoforge.client.gui.ConfigurationScreen;
import net.neoforged.neoforge.client.gui.IConfigScreenFactory;

/**
 * Client-only integration. Keeping all references to client GUI classes here
 * means the common mod class can stay safe on a dedicated server.
 */
public final class ClientConfigScreen {
    private ClientConfigScreen() {
    }

    public static void register(ModContainer container) {
        // Makes the built-in NeoForge ConfigurationScreen available from the
        // Mods screen's Config button for this mod.
        container.registerExtensionPoint(IConfigScreenFactory.class,
                (modContainer, parentScreen) -> new ConfigurationScreen(modContainer, parentScreen));
    }
}
