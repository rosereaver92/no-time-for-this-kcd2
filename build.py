"""Build one KCD2 timing mod from a local, unmodified game installation."""
from __future__ import annotations

import argparse
import io
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from collections.abc import Callable
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, ZIP_STORED, BadZipFile, ZipFile, ZipInfo

MOD_ID = "zz_no_time_for_this"
VERSION = "0.1.0"
ADB_DIR = "Animations/Mannequin/ADB/"
TABLE_DIR = "Libs/Tables/combat/"
LADDER = "Scripts/Entities/Others/Ladder.lua"
DOOR = "Scripts/Entities/Doors/AnimDoor.lua"
STASH = "Scripts/Entities/WH/Stash/AnimStash.lua"
ADB_MAIN = "kcd_male_database"
ADB_FEMALE = "wh_female_database"
ADB_CAMERAS = "kcd_dialog_cameras"
ADB_FORGE = "kcd_male_blacksmithing"
ADB_ALCHEMY = "male_alchemy"
ADB_COMBAT = "kcd_male_combat_generated"
FORGE_ACTIONS = {
    "BlacksmithingFinishedReturnHammer", "BlacksmithingFlipWorkpiece",
    "BlacksmithingFlipWorkpieceBack", "BlacksmithingForgeInspection",
    "BlacksmithingForgeInspectionStop", "BlacksmithingGrabWorkpiece",
    "BlacksmithingToAnvil", "BlacksmithingToForge", "BlacksmithingToHardening",
}
COMBAT_ACTIONS = {
    "CombatAttackGen", "CombatAttackStartGen", "CombatAttackRiposteGen",
    "CombatBlockGen", "CombatDodgeGen", "CombatHitGen",
}
RPG_FORGE_PATH = f"Libs/Tables/rpg/rpg_param__{MOD_ID}.xml"
FORGE_PARAM = "BlacksmithingMaxCompletionGainFactor"


def xml_bytes(root: ET.Element) -> bytes:
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def fragments(doc: ET.Element) -> ET.Element:
    section = doc.find("FragmentList")
    if section is None:
        raise ValueError("Animation database lacks FragmentList.")
    return section


def scaled(value: str, factor: float) -> str:
    return f"{float(value) * factor:.7f}".rstrip("0").rstrip(".")


def retime_fragment(
    fragment: ET.Element, rate: float, matches: Callable[[str], bool], *,
    include_loop: bool = False, scale_layers: bool = False,
) -> int:
    changed = 0
    for animation in fragment.iter("Animation"):
        name = animation.get("name", "")
        is_loop = "Loop" in animation.get("flags", "").split("+")
        if name != "blank" and matches(name) and (not is_loop or include_loop):
            animation.set("speed", scaled(animation.get("speed", "1"), rate))
            changed += 1
    if scale_layers and changed:
        for blend in fragment.iter("Blend"):
            for key in ("ExitTime", "Duration"):
                value = blend.get(key)
                if value is not None and float(value) > 0:
                    blend.set(key, scaled(value, 1 / rate))
        blend_out = fragment.get("BlendOutDuration")
        if blend_out is not None and float(blend_out) > 0:
            fragment.set("BlendOutDuration", scaled(blend_out, 1 / rate))
    return changed


def retime_activities(
    source: ZipFile, files: dict[str, bytes], counts: Counter[str],
) -> None:
    for leaf in (ADB_MAIN, ADB_FEMALE, ADB_CAMERAS, ADB_ALCHEMY, ADB_FORGE):
        path = f"{ADB_DIR}{leaf}.adb"
        doc = ET.fromstring(source.read(path))
        changed = 0
        for group in fragments(doc):
            for fragment in group.findall("Fragment"):
                category, rate = None, 1.0
                if leaf in (ADB_MAIN, ADB_FEMALE) and group.tag in {"LadderGetOn", "LadderGetOff"}:
                    category, rate = "ladder transitions", 2.0
                elif leaf == ADB_MAIN and group.tag in {"Load", "LoadToIdle"}:
                    amount = retime_fragment(
                        fragment, 5.0, lambda name: "crossbow" in name and "charging" in name,
                        include_loop=True,
                    )
                    counts["crossbow reload"] += amount
                    changed += amount
                elif leaf in (ADB_MAIN, ADB_FEMALE, ADB_CAMERAS) and group.tag in {"PickingHerbs", "PickingRose"}:
                    category, rate = "herb picking", 3.0
                elif leaf in (ADB_MAIN, ADB_CAMERAS) and group.tag == "ShortButchering":
                    category, rate = "butchering", 3.0
                elif leaf in (ADB_MAIN, ADB_FEMALE) and group.tag in {"MotionMovement", "LadderClimb"}:
                    amount = retime_fragment(fragment, 1.3, lambda name: name.startswith(("1d_stairs_", "stairs_steep_")), include_loop=True)
                    counts["stairs gait clips"] += amount
                    changed += amount
                elif leaf == ADB_FORGE and group.tag in FORGE_ACTIONS:
                    category, rate = "smithing transitions", 2.5
                elif leaf in (ADB_ALCHEMY, ADB_MAIN) and group.tag.startswith("Alchemy") and "Idle" not in group.tag:
                    category, rate = "alchemy", 2.5
                if category:
                    amount = retime_fragment(fragment, rate, bool, scale_layers=True)
                    counts[category] += amount
                    changed += amount
        if changed:
            files[path] = xml_bytes(doc)


def retime_combat(
    source: ZipFile, tables: ZipFile, files: dict[str, bytes], counts: Counter[str],
) -> None:
    rate = 1.15
    path = f"{ADB_DIR}{ADB_COMBAT}.adb"
    doc = ET.fromstring(source.read(path))
    combat_tables = {}
    referenced_guids = set()
    for table in tables.namelist():
        if not table.startswith(f"{TABLE_DIR}combat_action_") or not table.endswith(".xml"):
            continue
        params = ET.fromstring(tables.read(table))
        combat_tables[table] = params
        referenced_guids.update(row.get("mn_fragment_guid", "").lower() for row in params.iter())

    changed_guids = set()
    for group in fragments(doc):
        if group.tag not in COMBAT_ACTIONS:
            continue
        for fragment in group.findall("Fragment"):
            guid = fragment.get("GUID", "").lower()
            if not guid or guid not in referenced_guids:
                continue
            changed = retime_fragment(fragment, rate, bool, scale_layers=True)
            if changed:
                changed_guids.add(guid)
                counts["regular combat clips"] += changed
    for table, params in combat_tables.items():
        row_count = 0
        for row in params.iter():
            if row.get("mn_fragment_guid", "").lower() not in changed_guids:
                continue
            row_count += 1
            for key, value in list(row.attrib.items()):
                is_timer = key in {"animation_duration", "fade_in"} or "_time_to_" in key
                if is_timer and value and float(value) > 0:
                    row.set(key, scaled(value, 1 / rate))
        if row_count:
            files[table] = xml_bytes(params)
            counts["combat timing rows"] += row_count
    files[path] = xml_bytes(doc)

def replace_once(text: str, anchor: str, replacement: str, path: str) -> str:
    if text.count(anchor) != 1:
        raise ValueError(f"Unexpected layout in {path}. This game build needs review.")
    return text.replace(anchor, replacement, 1)


def patch_scripts(
    scripts: ZipFile, files: dict[str, bytes], counts: Counter[str], *, lockpicking: bool,
) -> None:
    ladder = scripts.read(LADDER).decode("utf-8")
    speeds = {
        "movementAcceleration": "8", "movementSpeedUpwards": "4.5", "movementSpeedDownwards": "4",
    }
    for key, value in speeds.items():
        ladder, matches = re.subn(rf"(\b{key}\s*=\s*)\d+(?:\.\d+)?", rf"\g<1>{value}", ladder)
        if matches != 1:
            raise ValueError(f"Unexpected ladder setting {key}.")
        counts["ladder movement settings"] += 1
    files[LADDER] = ladder.encode("utf-8")

    door = scripts.read(DOOR).decode("utf-8").replace("\r\n", "\n")
    signature = "function AnimDoor:DoPlayAnimation(direction, forceTime, useSound, customAnim, usePlayerAnim, userId)\n"
    shortcut = '''    if usePlayerAnim and player and userId == player.id
        and not customAnim and self.Properties.Lock.bSendMessage == false then
        usePlayerAnim = false
    end
'''
    door = replace_once(door, signature, signature + shortcut, DOOR)
    counts["door animation hooks"] += 1

    if lockpicking:
        anchor = "Minigame.StartLockPicking(self.id)"
        door_shortcut = '''if user == player and self:IsInteractive() and not self:IsInUse()
            and self.Properties.Lock.bSendMessage == false
            and user.soul:HaveSkill("thievery") and not user.soul:IsInTenseCircumstance() then
            self:Unlock()
            self:OnUsed(user, slot)
            return
        end
        '''
        door = replace_once(door, anchor, door_shortcut + anchor, DOOR)
        stash = scripts.read(STASH).decode("utf-8").replace("\r\n", "\n")
        stash_shortcut = '''if user == player and self.nUserId == 0
                and self.Properties.Lock.bSendMessage == false
                and self.Properties.Script.bTutorial == false and self.bOpenAfterUnlock ~= 1
                and user.soul:HaveSkill("thievery") and not user.soul:IsInTenseCircumstance() then
                self:Unlock()
                self:OnLockpicked()
                return
            end
            '''
        stash = replace_once(stash, anchor, stash_shortcut + anchor, STASH)
        files[STASH] = stash.encode("utf-8")
        counts["lockpicking hooks"] += 2

    files[DOOR] = door.encode("utf-8")


def manifest() -> bytes:
    root = ET.Element("kcd_mod")
    info = ET.SubElement(root, "info")
    for key, value in {
        "name": "No Time for This",
        "modid": MOD_ID,
        "version": VERSION,
        "description": "Faster everyday actions and selected combat timings for KCD2.",
        "author": "rosereaver92",
        "modifies_level": "false",
    }.items():
        ET.SubElement(info, key).text = value
    ET.SubElement(ET.SubElement(root, "supports"), "kcd_version").text = "1.5"
    ET.indent(root, space="  ")
    return xml_bytes(root)


def forge_patch() -> dict[str, bytes]:
    db = ET.Element("database", {
        "name": "barbora",
        "xmlns:xsi": "http://www.w3.org/2001/XMLSchema-instance",
        "xsi:noNamespaceSchemaLocation": "../database.xsd",
    })
    table = ET.SubElement(db, "rpg_params", {"version": "1"})
    ET.SubElement(table, "rpg_param", {"rpg_param_key": FORGE_PARAM, "rpg_param_value": "6.0"})
    bellows = (Path(__file__).parent / "forge_bellows.lua").read_bytes()
    return {RPG_FORGE_PATH: xml_bytes(db), f"Scripts/Mods/{MOD_ID}.lua": bellows}


def write_entries(archive: ZipFile, files: dict[str, bytes], *, compression: int) -> None:
    for path, payload in sorted(files.items()):
        info = ZipInfo(path, (2026, 1, 1, 0, 0, 0))
        info.compress_type = compression
        archive.writestr(info, payload)


def build(game_dir: Path, output: Path, args: argparse.Namespace) -> Counter[str]:
    if output.is_relative_to(game_dir / "Data") or output.is_relative_to(game_dir / "Mods"):
        raise ValueError("Choose an output folder outside the game's Data and Mods directories.")
    data = game_dir / "Data"
    files: dict[str, bytes] = {}
    counts: Counter[str] = Counter()
    with ZipFile(data / "Animations.pak") as animations, ZipFile(data / "Scripts.pak") as scripts:
        retime_activities(animations, files, counts)
        patch_scripts(scripts, files, counts, lockpicking=not args.keep_lockpicking)
        if not args.keep_combat:
            with ZipFile(data / "Tables.pak") as tables:
                retime_combat(animations, tables, files, counts)
    required = {
        "ladder movement settings", "ladder transitions", "crossbow reload", "alchemy",
        "smithing transitions", "herb picking", "butchering", "door animation hooks", "stairs gait clips",
    }
    if not args.keep_combat:
        required.update(("regular combat clips", "combat timing rows"))
    if not args.keep_lockpicking:
        required.add("lockpicking hooks")
    missing = [category for category in sorted(required) if counts[category] == 0]
    if missing:
        raise ValueError(f"No matches for {', '.join(missing)}. This game build needs review.")
    if args.fast_forging:
        files.update(forge_patch())

    blob = io.BytesIO()
    with ZipFile(blob, "w") as pak:
        write_entries(pak, files, compression=ZIP_STORED)
    members = {f"{MOD_ID}/mod.manifest": manifest(), f"{MOD_ID}/Data/{MOD_ID}.pak": blob.getvalue()}
    if args.fast_holds:
        members[f"{MOD_ID}/mod.cfg"] = b"wh_ui_HoldCursorDuration = 0.15\n"
    output.mkdir(parents=True, exist_ok=True)
    suffix = "".join(label for selected, label in (
        (args.keep_lockpicking, "-vanilla-locks"), (args.keep_combat, "-vanilla-combat"),
        (args.fast_forging, "-forge"), (args.fast_holds, "-short-holds"),
    ) if selected)
    target = output / f"No-Time-for-This-{VERSION}{suffix}.zip"
    with NamedTemporaryFile(dir=output, suffix=".tmp", prefix=f".{MOD_ID}-", delete=False) as scratch:
        partial = Path(scratch.name)
    try:
        with ZipFile(partial, "w") as ready:
            write_entries(ready, members, compression=ZIP_DEFLATED)
        partial.replace(target)
    finally:
        partial.unlink(missing_ok=True)
    print(f"Built {target}")
    return counts


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game_dir", type=Path, help="KCD2 game folder containing Data")
    parser.add_argument("--output", type=Path, default=Path(__file__).parent / "dist")
    parser.add_argument("--keep-lockpicking", action="store_true", help="Keep the stock lockpicking minigame")
    parser.add_argument("--keep-combat", action="store_true", help="Keep stock combat timing")
    parser.add_argument("--fast-forging", action="store_true", help="Add one-hit progress and one-tap bellows")
    parser.add_argument("--fast-holds", action="store_true", help="Reduce the general hold timer")
    args = parser.parse_args()
    try:
        counts = build(args.game_dir.resolve(), args.output.resolve(), args)
    except (OSError, KeyError, ValueError, BadZipFile, ET.ParseError) as error:
        print(f"Build stopped. {error}", file=sys.stderr)
        return 1
    for name in sorted(counts):
        print(f"  {name}: {counts[name]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
