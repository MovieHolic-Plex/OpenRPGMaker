"""Architectural 2-Tile-Tall Ground Floor (`W×2` Doors & Tall GF Windows) Upgrade Engine.

Solves the 1-tile (10px opening) squashed door scale mismatch in `mc-bgen-g2000-*` so every
ground-floor entrance reaches 25–27px tall (32px tile span), matching 24×32 RPG characters
and classic `mc-bld-*` / `building-gen` entrances while preserving 100% locked `fable-city.json`
palette compliance (pv=0, av=0, #000000=0px).
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from .assemble import _expand_macro
from .modern2000_lib import TRANSPARENT, ModernPartLibrary, rc, verify_modern_part
from .modern_art_primitives import _fill, _set, make_door_overlay

# Ground-floor architectural props that span the full ground-floor height (need h=2)
FULL_HEIGHT_GF_PROPS: frozenset[str] = frozenset({
    "cn_prop_arcade_col_1x1",
    "m084_prop_plaza_arcade_2x1",
    "m011_prop_piloti_bay_2x1",
    "m080_prop_cargo_bay_2x1",
    "m060_prop_stilt_pilings_2x1",
    "m014_porch_piloti_3x1",
    "m062_porch_plinth_arcade_3x1",
})

# Non-door props whose names happen to contain "_gate_"
NON_DOOR_GATE_PROPS: frozenset[str] = frozenset({
    "m024_prop_xiaoqu_gate_sign_3x1",
    "m077_prop_compound_gate_sign_2x1",
})


def tall_part_id(pid: str, kind: str) -> str:
    """Canonical 2-tile-tall part ID for upgraded doors, GF windows, and full-height GF props."""
    if kind == "door":
        if re.search(r"_\dx1$", pid):
            return re.sub(r"_(\d)x1$", r"_\1x2", pid)
        return f"{pid}_2t"
    if kind == "gf_win":
        return f"{pid}_gf2"
    if kind == "gf_prop":
        if re.search(r"_\dx1$", pid):
            return re.sub(r"_(\d)x1$", r"_\1x2", pid)
        return f"{pid}_gf2"
    return pid


def _is_dark(px: tuple[int, int, int, int]) -> bool:
    return px[3] > 0 and (int(px[0]) + int(px[1]) + int(px[2])) < 165


def _dominant_color(arr: np.ndarray, y0: int, y1: int, x0: int, x1: int) -> tuple[int, int, int, int] | None:
    sub = arr[max(0, y0):min(arr.shape[0], y1), max(0, x0):min(arr.shape[1], x1)]
    mask = sub[:, :, 3] == 255
    if not mask.any():
        return None
    vals, counts = np.unique(sub[mask].reshape(-1, 4), axis=0, return_counts=True)
    best = vals[int(np.argmax(counts))]
    return (int(best[0]), int(best[1]), int(best[2]), 255)


def expand_bespoke_door_to_2tile(src: Image.Image, pid: str) -> Image.Image:
    """Architecturally expand a bespoke Wx16 door sprite to a crisp Wx32 RPG-scale entrance.

    Preserves 100% of the source's exact locked palette colors, top arches/noren/lanterns/marquees,
    side columns/jambs, and grounded bottom threshold while cleanly extending the vertical door
    leaves, jambs, glazing, or shutter slats into a true 25–27px tall opening (zero blurry scaling!).
    """
    im = src.convert("RGBA")
    w, h = im.size
    if h >= 32:
        return im.copy()
    arr = np.asarray(im)
    lo = pid.lower()
    out = Image.new("RGBA", (w, 32), TRANSPARENT)
    oarr = np.asarray(out).copy()

    # Classify architectural door family from name & vertical structure
    is_shutter = any(k in lo for k in ("shutter", "garage", "loading", "firebay", "fire_bay", "freight", "tractor", "crane", "service_bay", "scooter_bay", "depot_bay"))
    is_noren_lantern = any(k in lo for k in ("noren", "chochin", "izakaya", "ryokan", "shrine", "temple", "wat", "bali"))
    is_stoop_steps = any(k in lo for k in ("stoop", "gangway", "hillside_stair", "baraza"))

    if is_shutter:
        # Keep top header/housing box y=0..5 (6px) crisp, repeat ribbed slat rhythm across y=6..28, keep bottom sill y=29..31
        oarr[0:6, :] = arr[0:6, :]
        slat_band = arr[6:10, :]
        for y in range(6, 28):
            oarr[y, :] = slat_band[(y - 6) % 4, :]
        oarr[28:32, :] = arr[12:16, :]
    elif is_stoop_steps:
        # Keep top cornice y=0..3 crisp, expand the tall doorway y=3..10 cleanly across y=4..25,
        # and keep the bottom stoop/steps/balustrade y=10..15 crisp 1:1 at y=26..31 (no stretched steps!)
        oarr[0:4, :] = arr[0:4, :]
        door_map = [
            3, 4, 4, 5, 5, 5, 6, 6, 6, 7, 7,
            7, 8, 8, 8, 8, 9, 9, 9, 9, 10, 10,
        ]  # 22 rows -> y=4..25
        for i, sy in enumerate(door_map):
            oarr[4 + i, :] = arr[sy, :]
        oarr[26:32, :] = arr[10:16, :]
    elif is_noren_lantern:
        # Keep ornate top roof/noren/lantern header y=0..8 (9px) crisp at y=0..8,
        # expand the wooden door / lattice / portal opening beneath (arr y=9..13) cleanly down to y=29,
        # keep grounded threshold y=14..15 at y=30..31!
        oarr[0:9, :] = arr[0:9, :]
        body_map = [
            9, 9, 10, 10, 10, 11, 11, 11, 11, 12, 12, 12, 12,
            10, 10, 11, 11, 12, 12, 13, 13,
        ]  # 21 rows -> y=9..29
        for i, sy in enumerate(body_map):
            oarr[9 + i, :] = arr[sy, :]
        oarr[30:32, :] = arr[14:16, :]
    else:
        # General bespoke portal / glass / revolving / colonnade / arch / wood / civic door:
        oarr[0:6, :] = arr[0:6, :]
        transom_map = [5, 6, 6, 7, 7]
        for i, sy in enumerate(transom_map):
            oarr[6 + i, :] = arr[sy, :]
        leaf_map = [
            8, 8, 8, 9, 9, 9, 10, 10, 10,
            10, 11,
            11, 11, 12, 12, 12, 12, 13, 13,
        ]
        for i, sy in enumerate(leaf_map):
            oarr[11 + i, :] = arr[sy, :]
        oarr[30:32, :] = arr[14:16, :]

    res = Image.fromarray(oarr, "RGBA")
    verify_modern_part(res, f"{pid}->2tile")
    return res


def expand_gf_window_to_2tile(src: Image.Image, pid: str) -> Image.Image:
    """Expand a 1-tile ground-floor window into a 2-tile-tall RPG ground-floor window.

    - Shopfront / display / garage / stall 2x1 windows -> 32x32 tall vitrine with upper transom,
      tall plate-glass display, and grounded masonry/wood stallriser kickplate at bottom (y=26..31).
    - 1x1 residential / civic / arched / sash / lattice windows -> 16x32 tall ground-floor parlor
      window occupying y=3..26 with transparent masonry wall revealed below the sill (y=27..31).
    """
    im = src.convert("RGBA")
    w, h = im.size
    if h >= 32:
        return im.copy()
    arr = np.asarray(im)
    lo = pid.lower()
    oarr = np.zeros((32, w, 4), dtype=np.uint8)

    is_garage = "garage" in lo
    is_shopfront = (w >= 32) or any(k in lo for k in ("shop", "vitrine", "counter", "stall", "boulangerie", "laundry", "steamer", "drive_thru", "gastronom", "ankara", "factory"))

    if is_garage:
        oarr[0:5, :] = arr[0:5, :]
        slat = arr[5:9, :]
        for y in range(5, 29):
            oarr[y, :] = slat[(y - 5) % 4, :]
        oarr[29:32, :] = arr[13:16, :]
    elif is_shopfront:
        # 2x2 tall shopfront display window (y=2..31):
        # y=0..1 transparent (clean gap under upper awning)
        # y=2..6 top header/fascia from arr[0..4]
        # y=7..24 tall display glass/goods from arr[4..12]
        # y=25..31 solid sill + masonry stallriser kickplate from arr[12..15]
        oarr[2:7, :] = arr[0:5, :]
        glass_map = [
            4, 5, 5, 6, 6, 7, 7, 8, 8,
            8, 9, 9, 10, 10, 11, 11, 12, 12,
        ]  # 18 rows -> y=7..24
        for i, sy in enumerate(glass_map):
            oarr[7 + i, :] = arr[sy, :]
        # Crisp stallriser dado below glass (y=25..31)
        sill_map = [12, 13, 13, 14, 14, 15, 15]
        for i, sy in enumerate(sill_map):
            oarr[25 + i, :] = arr[sy, :]
    else:
        # 1x2 tall ground-floor parlor window (y=4..25 = 22px tall, aligned with adjacent 2-tile door!)
        # Bottom y=26..31 stays transparent so the building's real GF masonry wall & plinth show underneath!
        oarr[4:8, :] = arr[0:4, :]
        pane_map = [
            4, 4, 5, 5, 6, 6, 7, 7,   # upper tall pane (y=8..15)
            8,                         # crisp 1px meeting rail (y=16)
            9, 9, 10, 10, 11, 11, 12,  # lower tall pane (y=17..23)
            13, 14, 15,                # projecting sill + cast shadow (y=24..26)
        ]  # 19 rows -> y=8..26
        for i, sy in enumerate(pane_map):
            oarr[8 + i, :] = arr[sy, :]

    res = Image.fromarray(oarr, "RGBA")
    verify_modern_part(res, f"{pid}->gf2")
    return res


def expand_gf_structural_prop_to_2tile(src: Image.Image, pid: str) -> Image.Image:
    """Expand a full-height ground-floor arcade column / piloti / cargo bay from Wx16 to Wx32."""
    im = src.convert("RGBA")
    w, h = im.size
    if h >= 32:
        return im.copy()
    arr = np.asarray(im)
    oarr = np.zeros((32, w, 4), dtype=np.uint8)
    # Keep top capital/beam y=0..4 (5px), extend vertical shaft/pillars across y=5..26 (22px), keep base y=27..31 (5px)
    oarr[0:5, :] = arr[0:5, :]
    shaft = arr[5:11, :]
    for y in range(5, 27):
        oarr[y, :] = shaft[(y - 5) % 6, :]
    oarr[27:32, :] = arr[11:16, :]
    res = Image.fromarray(oarr, "RGBA")
    verify_modern_part(res, f"{pid}->gf2")
    return res


def upper_gf_wall_counterpart(pid: str, lib: ModernPartLibrary) -> str:
    """Return the plinth-free upper wall part corresponding to a *_gf_* ground wall."""
    if "_gf_" in pid:
        cand = pid.replace("_gf_m", "_mA").replace("_gf_l", "_l").replace("_gf_r", "_r")
        if cand in lib.part_images:
            return cand
        cand2 = pid.replace("_gf_", "_")
        if cand2 in lib.part_images:
            return cand2
    return pid


def upgrade_building_spec_to_tall_gf(
    spec: dict[str, Any],
    lib: ModernPartLibrary,
    *,
    tall_door_map: dict[str, str],
    tall_win_map: dict[str, str],
    tall_prop_map: dict[str, str],
) -> dict[str, Any]:
    """Upgrade a 1-tile-GF building spec to a true 2-tile-tall ground floor (new_h = old_h + 1).

    Returns a new spec dict with expanded `height`, upgraded `stamps`, and flush bottom `doorEvents`.
    Idempotent if `spec.get("tallGroundFloor") is True`.
    """
    if spec.get("tallGroundFloor") is True:
        return spec

    old_h = int(spec["height"])
    new_h = old_h + 1
    new_stamps: list[dict[str, Any]] = []

    for op in spec["stamps"]:
        # Expand macros cleanly so every ground-floor cell gets exact upper/lower GF wall separation
        expanded = _expand_macro(op)
        is_macro = "macro" in op
        touches_bottom = False
        for st in expanded:
            pid = str(st["part"])
            im = lib.part_images.get(pid)
            ph = (im.height // 16) if im is not None else 1
            if int(st["y"]) + ph == old_h:
                touches_bottom = True
                break

        if not touches_bottom:
            # Upper rows (0 .. old_h - 2) stay 100% untouched!
            new_stamps.append(dict(op))
            continue

        # Handle bottom-touching wall_span macro cleanly (preserve concise macro form!)
        if is_macro and op.get("macro") in ("wall_span", "band_span") and int(op["y"]) == old_h - 1:
            up_op = dict(op)
            up_op["y"] = old_h - 1
            up_op["left"] = upper_gf_wall_counterpart(str(op["left"]), lib)
            up_op["mids"] = [upper_gf_wall_counterpart(str(m), lib) for m in op["mids"]]
            up_op["right"] = upper_gf_wall_counterpart(str(op["right"]), lib)
            lo_op = dict(op)
            lo_op["y"] = old_h
            new_stamps.append(up_op)
            new_stamps.append(lo_op)
            continue

        # Expand & process individual stamps touching the bottom row
        for st in expanded:
            pid = str(st["part"])
            sx, sy = int(st["x"]), int(st["y"])
            im = lib.part_images[pid]
            ph = im.height // 16
            role = lib.part_roles[pid]

            if sy + ph < old_h:
                new_stamps.append({"part": pid, "x": sx, "y": sy})
                continue

            if pid in FULL_HEIGHT_GF_PROPS and pid in tall_prop_map:
                new_stamps.append({"part": tall_prop_map[pid], "x": sx, "y": old_h - 1})
            elif role == "structural":
                if ph == 1:
                    # Upper half of 2-tile GF (plinth-free) + Lower half (grounded plinth)
                    new_stamps.append({"part": upper_gf_wall_counterpart(pid, lib), "x": sx, "y": old_h - 1})
                    new_stamps.append({"part": pid, "x": sx, "y": old_h})
                else:
                    new_stamps.append({"part": pid, "x": sx, "y": sy + 1})
            elif role == "door_cavity" and pid not in NON_DOOR_GATE_PROPS:
                tpid = tall_door_map.get(pid, pid)
                new_stamps.append({"part": tpid, "x": sx, "y": old_h - 1})
            elif role == "window":
                tpid = tall_win_map.get(pid, pid)
                new_stamps.append({"part": tpid, "x": sx, "y": old_h - 1})
            else:
                # Ground-level prop_addon:
                # Awning accidentally placed on bottom row stays at upper GF (old_h - 1);
                # all other ground props (vending, planters, stalls, 1x2 trees/stairs) shift down +1 to sit on sidewalk!
                if "_awning_" in pid.lower():
                    new_stamps.append({"part": pid, "x": sx, "y": old_h - 1})
                else:
                    new_stamps.append({"part": pid, "x": sx, "y": sy + 1})

    new_doors = []
    for dev in spec.get("doorEvents") or []:
        nd = dict(dev)
        nd["y"] = new_h - 1
        nd["h"] = 1
        new_doors.append(nd)

    out = dict(spec)
    out["height"] = new_h
    out["stamps"] = new_stamps
    out["doorEvents"] = new_doors
    out["tallGroundFloor"] = True
    return out
