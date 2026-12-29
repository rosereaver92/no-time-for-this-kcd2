# No Time for This

![Original AI-generated cover art](cover.png)

A timing mod for **Kingdom Come: Deliverance II**. The door can open. Henry does not need to tell it twice.

### What it does 🪜

- Skips Henry’s reach animation on ordinary doors. The door still moves. Script-signalling doors use their normal interaction.
- Speeds up ladder climbing and getting on and off. Retimes the usual stair gait clips.
- Runs crossbow loading clips at 5×. It targets charging clips, so the aiming clips keep their original timing.
- Speeds up alchemy handling and book pages, herb picking, short butchering, and axe and sword smithing transitions.
- Shortens regular combat attacks, blocks, dodges and hit reactions, with matching timing changes where the combat tables reference those clips. Synchronized finishers and master strikes keep their stock timing.
- Skips the lockpicking minigame for eligible doors and stashes. Tutorial stashes and script-signalling locks keep the stock interaction.

Optional switches enable one-hit forge progress and one-tap bellows, or a shorter general button hold. The bellows option uses the existing Q/R2 action and requires starting KCD2 with **-devmode**.

### Install

1. Extract the builder ZIP. You need Python 3.10 or later.
2. On Windows, run **Build Mod.cmd** and paste the game folder containing **Data**. You can also run the command below.
3. Open **dist** and install the ZIP the builder made. With a manual install, put the **zz_no_time_for_this** folder from the ZIP in **Mods**. If you have a **mod_order.txt**, add **zz_no_time_for_this** as its own line. For Vortex, install the generated ZIP as a local mod.
4. Disable other mods that replace the same animation databases, regular combat tables or interaction scripts while trying this one. If you were using the old private **zz_animation_compat** bundle, disable that one as well.

~~~powershell
python build.py "C:\Path\To\Kingdom Come Deliverance II"
~~~

Add **--keep-lockpicking** or **--keep-combat** to keep those mechanics at stock settings. Add **--fast-forging** or **--fast-holds** for the optional tweaks. Each combination writes its own ZIP. To uninstall, disable the generated mod or remove its folder and load-order entry.

The download is the source and builder. It reads the scripts and databases from your own game installation and writes one installable mod ZIP. It doesn’t download anything or change your game folders. Build rules were checked against the PC release tagged **1.5**, executable **1.5.0.0**. This is **0.1.0**, a preview. See [validation](VALIDATION.md) for the checks and limits.

### Credits

These authored the mods we used in the earlier private setup. Their work informed the feature list. This public build uses original timing rules applied to stock KCD2 data and requires none of those downloads.

- **Magus / MagusTheMagician** — alchemy, smithing, butchering, herbalism, stairs and ladder transitions. [Instant Alchemy Blacksmithing Butchering Herbalism Animations](https://www.nexusmods.com/kingdomcomedeliverance2/mods/4?tab=description)
- **solleo95** — faster ladder movement and crossbow reloads. [Faster Ladder Climb](https://www.nexusmods.com/kingdomcomedeliverance2/mods/739?tab=description), [Faster Crossbow Reload](https://www.nexusmods.com/kingdomcomedeliverance2/mods/832?tab=files)
- **cpk** — Instant Door Opening. [SKYRIM Instant Interactions](https://www.nexusmods.com/kingdomcomedeliverance2/mods/3807?tab=files)
- **l1monk** — fast door and stash lockpicking. [Instant Lockpicking (No Minigame)](https://www.nexusmods.com/kingdomcomedeliverance2/mods/2915?tab=docs)
- **HornsGuy / AguyWithHorns** — the Nexus listing for the smithing finish mod. The local InstantSmithing manifest credits **Retr0**. [Less Waiting More Forging](https://www.nexusmods.com/kingdomcomedeliverance2/mods/2961?tab=posts)
- **Dehmaii** — faster combat animation work. [Faster Combat Animations](https://www.nexusmods.com/kingdomcomedeliverance2/mods/3231?tab=description)
- **Elfi0044** — the separate short-hold tweak in the earlier setup. [Faster button hold](https://www.nexusmods.com/kingdomcomedeliverance2/mods/3018?tab=description)
- **Warhorse Studios** — the game, its stock data, and the published modding format. [Official modding guide](https://www.deepsilver.com/games/kingdom-come-deliverance-ii/news/modding-in-kingdom-come-deliverance-2)

**Our additions** are the game-file builder, coordinated ladder and crossbow edits in one animation database, a single door edit that preserves the script-signalling path, matched regular combat timers, and the optional one-hit forge and bellows tweaks. This is an unofficial fan project.

**AI disclosure.** OpenAI Codex generated most of the Python builder and the Lua edits from the maintainer’s feature brief. It also drafted this page. OpenAI ImageGen generated the original cover illustration. The cover is promotional art. The source is included for inspection.
