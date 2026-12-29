# Validation for 0.1.0

Built against the Windows retail KCD2 **1.5.0.0** installation. The builder reads only the base game's **Animations.pak**, **Scripts.pak**, and **Tables.pak**. It writes a ZIP in the chosen output folder without touching the game installation.

- The same inputs produced the same output ZIP twice. The install ZIP, inner PAK, manifest and archive paths passed integrity checks. The inner PAK uses uncompressed entries.
- All generated XML and animation databases parsed. The three generated interaction scripts and the optional bellows script compiled in a standalone Lua VM.
- The built package retimes 33 ladder transitions, 38 stair gait clips, 33 crossbow reload clips, 67 alchemy clips, 22 smithing transitions, 8 herb-picking clips and 2 butchering clips. Regular combat changes affect 426 clips and 408 combat rows. Positive timer changes use the same 1.15 factor.
- Aiming, firing, NPC herb loops, forge idle, the hammer wind-up, master strikes and synchronized attack controls matched stock. The lock scripts retain the stock minigame paths for their detected scripted or tutorial cases.
- Keeping stock lockpicking and combat, enabling the forge and hold switches, and a missing path were checked.

This is build and file validation. The public 0.1.0 build still lacks a full in-game pass. The older private animation bundle's gameplay or startup checks don't carry over to this build. If reporting an issue, include your exact game version, the action, and any other mod that replaces its database or script.

Cover art was generated with the built-in OpenAI ImageGen tool. The final prompt is in [cover-prompt.txt](cover-prompt.txt).
