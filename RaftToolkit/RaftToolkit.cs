using System;
using UnityEngine;

// Raft Toolkit - a small quality-of-life mod for Raft Mod Loader (RML).
//
// Hotkeys:
//   F7  - toggle God Mode (health, hunger, thirst and oxygen stay full)
//   F8  - heal + feed + water once
//
// Console commands (open the RML console with F10):
//   heal                 - restore health
//   feed                 - fill hunger and thirst
//   godmode              - toggle God Mode
//   give <item> [amount] - add an item to your inventory, e.g. "give Plank 20"
public class RaftToolkit : Mod
{
    private static bool godMode;

    public void Start()
    {
        Debug.Log("<color=#4fc3f7>[Raft Toolkit]</color> loaded. F7 = God Mode, F8 = quick heal.");
    }

    public void OnModUnload()
    {
        godMode = false;
        Debug.Log("[Raft Toolkit] unloaded.");
    }

    public void Update()
    {
        if (Input.GetKeyDown(KeyCode.F7))
            ToggleGodMode();

        if (Input.GetKeyDown(KeyCode.F8))
        {
            Heal();
            Feed();
        }

        if (godMode)
        {
            Heal();
            Feed();
            RefillOxygen();
        }
    }

    // ---------- helpers ----------

    private static PlayerStats GetStats()
    {
        Network_Player player = RAPI.GetLocalPlayer();
        return player != null ? player.Stats : null;
    }

    private static void Heal()
    {
        PlayerStats stats = GetStats();
        if (stats == null) return;
        stats.stat_health.Value = stats.stat_health.Max;
    }

    private static void Feed()
    {
        PlayerStats stats = GetStats();
        if (stats == null) return;
        stats.stat_hunger.Normal.Value = stats.stat_hunger.Normal.Max;
        stats.stat_thirst.Normal.Value = stats.stat_thirst.Normal.Max;
    }

    private static void RefillOxygen()
    {
        PlayerStats stats = GetStats();
        if (stats == null) return;
        stats.stat_oxygen.Value = stats.stat_oxygen.Max;
    }

    private static void ToggleGodMode()
    {
        godMode = !godMode;
        Debug.Log("[Raft Toolkit] God Mode " + (godMode ? "ON" : "OFF"));
    }

    // ---------- console commands ----------

    [ConsoleCommand(name: "heal", docs: "Restore your health to full.")]
    public static void HealCommand(string[] args)
    {
        if (GetStats() == null) { Debug.Log("Load into a world first."); return; }
        Heal();
        Debug.Log("[Raft Toolkit] Healed.");
    }

    [ConsoleCommand(name: "feed", docs: "Fill your hunger and thirst.")]
    public static void FeedCommand(string[] args)
    {
        if (GetStats() == null) { Debug.Log("Load into a world first."); return; }
        Feed();
        Debug.Log("[Raft Toolkit] Fed and watered.");
    }

    [ConsoleCommand(name: "godmode", docs: "Toggle God Mode (also F7).")]
    public static void GodModeCommand(string[] args)
    {
        ToggleGodMode();
    }

    [ConsoleCommand(name: "give", docs: "give <itemName> [amount] - e.g. give Plank 20")]
    public static void GiveCommand(string[] args)
    {
        Network_Player player = RAPI.GetLocalPlayer();
        if (player == null) { Debug.Log("Load into a world first."); return; }
        if (args.Length < 1) { Debug.Log("Usage: give <itemName> [amount]"); return; }

        Item_Base item = ItemManager.GetItemByName(args[0]);
        if (item == null) { Debug.Log("[Raft Toolkit] Unknown item: " + args[0]); return; }

        int amount = 1;
        if (args.Length > 1 && !int.TryParse(args[1], out amount)) amount = 1;
        amount = Math.Max(1, Math.Min(amount, 999));

        player.Inventory.AddItem(item.UniqueName, amount);
        Debug.Log("[Raft Toolkit] Gave " + amount + "x " + item.UniqueName);
    }
}
