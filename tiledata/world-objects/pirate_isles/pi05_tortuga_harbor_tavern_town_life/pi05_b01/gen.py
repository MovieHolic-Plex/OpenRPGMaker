#!/usr/bin/env python3
"""PI05 pi05_b01 generator — 4 repeatable Tortuga harbor props."""
from __future__ import annotations

import math
import sys
from pathlib import Path

CAT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CAT_DIR))

from _craft import (  # noqa: E402
    REPO_ROOT,
    cleanup_and_selout,
    coral_plinth,
    flame_cluster_34,
    grounded_shadow,
    new_canvas,
    pirate_skull_34,
    rope_coil_34,
    rum_barrel_34,
    tex_cluster,
    water_ellipse_34,
    wooden_crate_34,
)

PALETTE = REPO_ROOT / "harness/object-gen-v2/palettes/pirate-isles.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def draw_harbor_rum_mooring_buoy() -> None:
    c = new_canvas(2, 2, PALETTE)
    # Rippling Caribbean turquoise water base spanning both bottom & mid rows
    water_ellipse_34(c, 16.0, 21.0, 14.2, 8.2, deep_mat="blue", ripple_mat="teal", foam=True, seed=11)
    # Bobbing banded oak rum-barrel buoy
    rum_barrel_34(c, 15, 7, 7, 13, wood_mat="wood", head_mat="cedar", hoop_mat="kuro", top_ry=3, seed=13)
    # Red painted buccaneer hazard band around barrel belly + white 'X' mark
    for dy in range(14, 18):
        for dx in range(-7, 8):
            px = 15 + dx
            if c.on(px, dy):
                t = 4 if dx < -1 else (3 if dx < 3 else 2)
                c.P(px, dy, "red", t)
    for ox, oy in ((-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)):
        c.P(15 + ox, 15 + oy, "cream", 6 if ox <= 0 else 4)
    # Barnacles & sea-moss along wet lower waterline + white seafoam collar
    for bx, by, bm, bt in (
        (8, 21, "moss", 4), (9, 22, "white", 5), (11, 22, "coolwhite", 5),
        (13, 23, "moss", 3), (16, 23, "coolwhite", 5), (19, 22, "cream", 5),
        (21, 21, "moss", 3), (22, 21, "coolwhite", 4),
    ):
        c.P(bx, by, bm, bt)
    # Heavy wrought-iron top eye-plate & upright circular mooring ring (reaches top cells (0,0) & (1,0))
    c.HL(13, 9, 5, "kuro", 5)
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            d2 = dx * dx + dy * dy
            if 5 <= d2 <= 11:
                c.P(15 + dx, 5 + dy, "steel", 6 if (dy <= 0 and dx <= 0) else (4 if dy <= 1 else 2))
    # Thick hemp mooring hawser tied to iron ring and trailing into turquoise water on right
    c.line(18, 6, 25, 16, "straw", 4)
    c.line(18, 7, 24, 16, "cha", 5)
    c.P(26, 17, "coolwhite", 5)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "pi-pi05-harbor-rum-mooring-buoy.png")


def draw_skull_torch_brazier() -> None:
    c = new_canvas(2, 2, PALETTE)
    grounded_shadow(c, 5, 28, 22, 3)
    # Stepped coral-limestone quay plinth
    coral_plinth(c, 6, 23, 20, 3, 5, mat="stone", seed=21)
    # Wrought-iron tripod claw legs gripping stone plinth
    c.line(10, 19, 7, 25, "kuro", 4)
    c.line(11, 19, 8, 25, "steel", 3)
    c.post(15, 20, 26, "kuro", w=2, t=4)
    c.line(21, 19, 24, 25, "kuro", 3)
    c.line(20, 19, 23, 25, "kuro", 2)
    # Flared wrought-iron brazier fire-basket with glowing coal slits
    for dy in range(9):
        py = 12 + dy
        rx = 9 if dy < 3 else (8 if dy < 6 else 6)
        for dx in range(-rx, rx + 1):
            px = 16 + dx
            nx = dx / max(1.0, float(rx))
            is_rim = dy in (0, 1, 8)
            is_rib = (dx % 3 == 0) or abs(dx) >= rx - 1
            if is_rim:
                c.P(px, py, "steel" if nx < 0.1 else "kuro", 5 if (dy == 0 and nx < 0) else 3)
            elif is_rib:
                c.P(px, py, "kuro", 4 if nx < 0 else 2)
            else:
                # Glowing red-orange pitch coals inside iron cage ribs
                c.P(px, py, "orange" if dy < 5 else "red", 4 if (px + py) % 2 == 0 else 3)
    # Projecting iron horn spikes on left & right of fire-basket
    for sx, dir_x, tone in ((6, -1, 5), (26, 1, 3)):
        c.P(sx, 12, "steel", tone)
        c.P(sx + dir_x, 11, "steel", min(6, tone + 1))
        c.P(sx + dir_x, 10, "steel", min(6, tone + 1))
    # Roaring flickering pitch flames rising into upper cells (0,0) & (1,0)
    flame_cluster_34(c, 16, 12, 6, 10, seed=27)
    c.P(12, 4, "orange", 5)
    c.P(20, 5, "aka", 6)
    # Bleached pirate skull crest with glowing ember eyes mounted on front cage
    pirate_skull_34(c, 16, 17, mat="cream", glow_eyes=True)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "pi-pi05-skull-torch-brazier.png")


def draw_buccaneer_pennant_pole() -> None:
    c = new_canvas(2, 4, PALETTE)
    grounded_shadow(c, 3, 59, 25, 3)
    # Coral-stone quay plinth + coiled mooring rope & iron cannonball weight on right (anchors cell (1,3)!)
    coral_plinth(c, 4, 51, 14, 3, 7, mat="stone", seed=31)
    coral_plinth(c, 6, 48, 10, 2, 3, mat="flagstone", seed=33)
    rope_coil_34(c, 22, 56, 5, 3, mat="straw", seed=35)
    # Heavy black-iron cannonball chock resting beside plinth
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if dx * dx + dy * dy <= 5:
                c.P(20 + dx, 52 + dy, "kuro", 6 if (dx <= 0 and dy <= 0) else 3)
    # Tall salvaged teak ship-mast pole + rope lashings + boarding-pike finial
    c.post(9, 7, 49, "wood", w=4, t=4)
    for ly in (16, 28, 40):
        c.HL(9, ly, 4, "straw", 4)
        c.HL(9, ly + 1, 4, "cha", 5)
    c.HL(9, 6, 4, "cha", 6)
    c.VL(10, 2, 4, "steel", 5)
    c.P(11, 3, "steel", 4)
    c.P(10, 1, "steel", 6)
    # Angled wooden gaff yardarm + rigging halyard line
    c.tube(7, 29, 8, "darkwood", t=4, th=2)
    c.P(29, 8, "cha", 6)
    c.line(12, 14, 18, 9, "cedar", 4)
    # Fluttering crimson-and-black Buccaneer war-pennant (y=10..45, spans cells (1,0), (1,1), (1,2))
    for dy in range(35):
        py = 10 + dy
        wave = 1 if (dy // 5) % 2 == 0 else 0
        x0 = 13 + wave
        bw = 15
        for dx in range(bw):
            px = x0 + dx
            # Deep swallowtail notch at bottom
            if dy >= 28 and abs(dx - 7.0) < (dy - 27) * 0.95:
                continue
            border = dx in (0, bw - 1) or dy in (0, 1)
            pleat = ((dx + dy // 4) % 4 == 0)
            if border:
                c.P(px, py, "cha", 6 if dx < 8 else 4)
            elif dy < 16:
                # Upper black-charcoal Jolly Roger canton
                c.P(px, py, "kuro", 3 if pleat else (2 if dx < 8 else 1))
            else:
                # Lower buccaneer crimson swallowtail field
                c.P(px, py, "red", 4 if pleat else (3 if dx < 8 else 2))
    # Bleached pirate skull & crossed steel cutlass blades on upper dark canton
    c.line(16, 22, 26, 14, "steel", 5)
    c.line(16, 14, 26, 22, "steel", 5)
    c.P(16, 22, "cha", 6)
    c.P(26, 22, "cha", 6)
    pirate_skull_34(c, 21, 17, mat="cream", glow_eyes=False)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "pi-pi05-buccaneer-pennant-pole.png")


def draw_smuggler_rum_crate_stack() -> None:
    c = new_canvas(2, 2, PALETTE)
    grounded_shadow(c, 2, 28, 28, 3)
    # Back-left large weathered smuggler cargo crate
    wooden_crate_34(c, 2, 5, 15, 5, 11, mat="cedar", trim="wood", seed=41)
    # Green sea-glass rum bottle corked atop back crate
    c.R(7, 3, 4, 4, "foliage", 4)
    c.P(8, 2, "foliage", 5)
    c.P(8, 1, "cha", 6)  # cork
    c.P(7, 4, "glass", 6)  # glass highlight
    # Front-left darkwood brass-bound treasure strongbox
    wooden_crate_34(c, 3, 16, 13, 4, 9, mat="darkwood", trim="cha", brass_corners=True, seed=43)
    # Gleaming gold padlock on strongbox front
    c.R(8, 20, 3, 3, "yellow", 5)
    c.P(9, 19, "cha", 7)
    # Right plump upright iron-hooped spiced-rum barrel
    rum_barrel_34(c, 22, 7, 6, 15, wood_mat="maple", head_mat="cedar", hoop_mat="kuro", top_ry=3, seed=47)
    # Parchment smuggler brand & crimson wax seal on barrel front
    for ox, oy in ((0, 0), (1, 0), (-1, 1), (0, 1), (1, 1)):
        c.P(22 + ox, 16 + oy, "cream", 5 if ox <= 0 else 4)
    c.P(22, 17, "red", 4)
    # Braided hemp hawser coil nestled at front-right foot
    rope_coil_34(c, 19, 25, 5, 3, mat="straw", seed=49)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "pi-pi05-smuggler-rum-crate-stack.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    draw_harbor_rum_mooring_buoy()
    draw_skull_torch_brazier()
    draw_buccaneer_pennant_pole()
    draw_smuggler_rum_crate_stack()
    print(f"[pi05_b01] Generated 4 sprites -> {OUT_DIR}")


if __name__ == "__main__":
    main()
