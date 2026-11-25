# Raft Toolkit (a Raft mod)

A small mod for **Raft**, built for [Raft Mod Loader (RML)](https://www.raftmodding.com/).

## Features
| Key / command | What it does |
|---|---|
| **F7** or `godmode` | Toggle God Mode: health, hunger, thirst and oxygen stay full |
| **F8** | Heal, feed and water once |
| `heal` | Restore health |
| `feed` | Fill hunger and thirst |
| `give <item> [amount]` | Add an item, e.g. `give Plank 20`, `give Scrap 50` |

Commands are typed in the RML console (**F10** in game).

## Install
1. Install Raft Mod Loader from raftmodding.com and launch Raft through it.
2. Run `./build.sh` (or use the included `RaftToolkit.rmod`).
3. Copy `RaftToolkit.rmod` into `Raft/mods/` (next to `Raft.exe`).
4. In game, open the mod manager and load **Raft Toolkit**.

RML compiles the `.cs` source when it loads the mod, so no Visual Studio is needed.

## Editing
All code is in `RaftToolkit/RaftToolkit.cs`. Change it, run `./build.sh` again, and reload the mod in game.
