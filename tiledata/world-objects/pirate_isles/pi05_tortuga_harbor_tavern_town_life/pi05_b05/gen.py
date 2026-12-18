#!/usr/bin/env python3
"""PI05 pi05_b05 generator — 8 distinct non-mirrored sibling variants (-v2 / -v3) locked to pi05_b01 cell masks."""
from __future__ import annotations

import math
import sys
from pathlib import Path

CAT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CAT_DIR))

from _craft import (  # noqa: E402
    REPO_ROOT,
    brass_lantern_34,
    cleanup_and_selout,
    coral_plinth,
    enforce_exact_base_mask,
    flame_cluster_34,
    grounded_shadow,
    horiz_cask_34,
    new_canvas,
    pirate_skull_34,
    rope_coil_34,
    rum_barrel_34,
    water_ellipse_34,
    wooden_crate_34,
)

PALETTE = REPO_ROOT / "harness/object-gen-v2/palettes/pirate-isles.json"
B01_DIR = CAT_DIR / "pi05_b01" / "pieces"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def draw_buoy_variants() -> None:
    base = B01_DIR / "pi-pi05-harbor-rum-mooring-buoy.png"

    # -v2: Rope-netted giant turquoise sea-glass spherical float + outrigger keg & brass warning bell
    c2 = new_canvas(2, 2, PALETTE)
    water_ellipse_34(c2, 16.0, 21.0, 14.2, 8.2, deep_mat="blue", ripple_mat="teal", foam=True, seed=501)
    # Spherical blown sea-glass buoy on left-center (cx=12, cy=14, r=6)
    for dy in range(-6, 7):
        for dx in range(-6, 7):
            d2 = dx * dx + dy * dy
            if d2 <= 36:
                px, py = 12 + dx, 14 + dy
                net = ((dx + dy) % 3 == 0)
                if net and d2 > 6:
                    c2.P(px, py, "straw", 5 if dy < 0 else 3)
                else:
                    t = 6 if (dx < -1 and dy < -1) else (5 if dy < 1 else 3)
                    c2.P(px, py, "glass", t)
    c2.R(9, 10, 2, 2, "white", 6)  # crisp glass specular glint
    # Outrigger horizontal rum keg + mini timber gallows holding a gleaming brass wave-bell on right
    horiz_cask_34(c2, 17, 13, 9, 3, wood_mat="maple", hoop_mat="kuro", seed=503)
    c2.post(19, 4, 15, "darkwood", w=2, t=4)
    c2.HL(18, 4, 6, "wood", 5)
    c2.R(22, 6, 3, 3, "yellow", 5)
    c2.HL(21, 9, 5, "cha", 6)
    cleanup_and_selout(c2)
    enforce_exact_base_mask(c2, base, fill_mat="blue")
    c2.save(OUT_DIR / "pi-pi05-harbor-rum-mooring-buoy-v2.png")

    # -v3: Twin lashed tarred-oak buoyancy kegs supporting a pyramidal iron beacon cage & glowing lamp
    c3 = new_canvas(2, 2, PALETTE)
    water_ellipse_34(c3, 16.0, 21.5, 14.2, 8.0, deep_mat="blue", ripple_mat="teal", foam=True, seed=507)
    horiz_cask_34(c3, 6, 14, 10, 3, wood_mat="darkwood", hoop_mat="steel", seed=509)
    horiz_cask_34(c3, 16, 15, 10, 3, wood_mat="wood", hoop_mat="kuro", seed=511)
    # Cross-lashed timber platform & tripod iron beacon tower
    c3.HL(8, 14, 16, "cedar", 5)
    c3.HL(10, 15, 12, "straw", 5)
    c3.line(10, 14, 14, 5, "kuro", 4)
    c3.line(22, 14, 18, 5, "kuro", 3)
    c3.VL(16, 14, 2, "kuro", 4)
    brass_lantern_34(c3, 16, 5, 3, 8, glow_mat="orange", frame_mat="cha")
    cleanup_and_selout(c3)
    enforce_exact_base_mask(c3, base, fill_mat="blue")
    c3.save(OUT_DIR / "pi-pi05-harbor-rum-mooring-buoy-v3.png")


def draw_brazier_variants() -> None:
    base = B01_DIR / "pi-pi05-skull-torch-brazier.png"

    # -v2: Crossed-cutlass pedestal bronze-rimmed cauldron brazier with horned golden skull & roaring pitch fire
    c2 = new_canvas(2, 2, PALETTE)
    grounded_shadow(c2, 5, 28, 22, 3)
    coral_plinth(c2, 5, 24, 22, 2, 4, mat="flagstone", seed=513)
    # Crossed steel cutlass blades with gleaming brass basket hilts forming the stand!
    c2.line(7, 25, 24, 15, "steel", 6)
    c2.line(24, 25, 7, 15, "steel", 5)
    c2.R(5, 13, 3, 3, "cha", 7)
    c2.R(24, 13, 3, 3, "cha", 6)
    # Wide riveted bronze-and-iron cauldron fire-bowl
    c2.cyl3(16, 12, 8, 2, 8, "kuro", top_t=5, seed=515)
    c2.HL(8, 13, 16, "cha", 6)
    # Central golden-brass horned skull medallion + roaring central pitch blaze
    pirate_skull_34(c2, 16, 17, mat="yellow", glow_eyes=False)
    c2.line(12, 15, 9, 12, "cream", 6)   # left curved horn
    c2.line(20, 15, 23, 12, "cream", 5)  # right curved horn
    flame_cluster_34(c2, 16, 12, 6, 10, seed=517)
    cleanup_and_selout(c2)
    enforce_exact_base_mask(c2, base, fill_mat="stone")
    c2.save(OUT_DIR / "pi-pi05-skull-torch-brazier-v2.png")

    # -v3: Square carved coral-stone harbour beacon pillar wrapped in iron chains with jawbone fire-cresset
    c3 = new_canvas(2, 2, PALETTE)
    grounded_shadow(c3, 5, 28, 22, 3)
    coral_plinth(c3, 6, 23, 20, 2, 5, mat="stone", seed=521)
    coral_plinth(c3, 9, 15, 14, 2, 9, mat="kinari", seed=523)
    # Heavy iron chain draped diagonally across stone beacon shaft
    c3.line(9, 18, 22, 22, "kuro", 3)
    c3.line(9, 21, 22, 18, "steel", 4)
    # Jawbone-and-iron rib fire basket crowning the stone pillar
    c3.HL(7, 14, 18, "kuro", 5)
    for bx in (8, 11, 14, 18, 21, 24):
        c3.VL(bx, 10, 5, "cream" if bx not in (8, 24) else "steel", 5)
    flame_cluster_34(c3, 16, 13, 7, 11, seed=527)
    cleanup_and_selout(c3)
    enforce_exact_base_mask(c3, base, fill_mat="stone")
    c3.save(OUT_DIR / "pi-pi05-skull-torch-brazier-v3.png")


def draw_pennant_variants() -> None:
    base = B01_DIR / "pi-pi05-buccaneer-pennant-pole.png"

    # -v2: Classic black Jolly Roger swallowtail mast banner with skull & golden hourglass emblem
    c2 = new_canvas(2, 4, PALETTE)
    grounded_shadow(c2, 3, 59, 25, 3)
    coral_plinth(c2, 4, 51, 14, 3, 7, mat="flagstone", seed=531)
    # Small iron anchor fluke & coiled rope beside plinth (fills cell (1,3))
    rope_coil_34(c2, 22, 55, 5, 3, mat="cha", seed=533)
    c2.line(19, 49, 25, 56, "steel", 5)
    c2.HL(18, 50, 5, "cedar", 5)
    # Darkwood iron-banded mast + brass trident finial
    c2.post(9, 7, 51, "darkwood", w=4, t=4)
    for ly in (15, 27, 39):
        c2.HL(9, ly, 4, "steel", 5)
    c2.VL(10, 2, 5, "cha", 6)
    c2.P(8, 3, "cha", 6)
    c2.P(12, 3, "cha", 5)
    c2.tube(7, 29, 8, "wood", t=4, th=2)
    # Waving charcoal-black Jolly Roger swallowtail banner with antique gold fringe
    for dy in range(34):
        py = 10 + dy
        wave = 0 if (dy // 6) % 2 == 0 else 1
        x0 = 13 + wave
        for dx in range(15):
            if dy >= 28 and abs(dx - 7.0) < (dy - 27) * 1.0:
                continue
            border = dx in (0, 14) or dy in (0, 1)
            pleat = ((dx + dy // 3) % 4 == 0)
            if border:
                c2.P(x0 + dx, py, "cha", 6 if dx < 8 else 4)
            else:
                c2.P(x0 + dx, py, "kuro", 3 if pleat else (2 if dx < 8 else 1))
    pirate_skull_34(c2, 19, 17, mat="white", glow_eyes=False)
    # Golden hourglass emblem beside/below skull ("time runs out")
    for hy, hw in ((22, 5), (23, 3), (24, 1), (25, 3), (26, 5)):
        c2.HL(22 - hw // 2, hy, hw, "yellow" if hw <= 3 else "cha", 5 if hw <= 3 else 6)
    cleanup_and_selout(c2)
    enforce_exact_base_mask(c2, base, fill_mat="stone")
    c2.save(OUT_DIR / "pi-pi05-buccaneer-pennant-pole-v2.png")

    # -v3: Gold-and-turquoise Privateer Corsair triple-streamer banner with crimson compass-rose seal
    c3 = new_canvas(2, 4, PALETTE)
    grounded_shadow(c3, 3, 59, 25, 3)
    coral_plinth(c3, 4, 52, 13, 3, 6, mat="stone", seed=541)
    # Small upright rum keg anchored beside mast foot (fills cell (1,3))
    rum_barrel_34(c3, 22, 47, 4, 10, wood_mat="maple", head_mat="cedar", hoop_mat="kuro", top_ry=2, seed=543)
    c3.post(9, 7, 52, "cedar", w=4, t=4)
    for ly in (17, 30, 43):
        c3.HL(9, ly, 4, "straw", 4)
    c3.P(10, 3, "yellow", 5)
    c3.HL(9, 4, 4, "cha", 6)
    c3.tube(7, 29, 8, "darkwood", t=4, th=2)
    # Tiered turquoise-and-gold striped corsair streamer banner with 3 fluttering tails
    for dy in range(34):
        py = 10 + dy
        x0 = 13 + (1 if (dy // 4) % 2 == 1 else 0)
        for dx in range(15):
            if dy >= 25 and dx in (4, 5, 9, 10):
                continue  # 3 distinct streamer tails!
            border = dx in (0, 14) or dy in (0, 1, 23)
            if border:
                c3.P(x0 + dx, py, "cha", 6 if dx < 8 else 4)
            else:
                band = (dy // 5) % 2 == 0
                c3.P(x0 + dx, py, "teal" if band else "yellow", 4 if dx < 8 else 3)
    # Crimson & white compass-rose medallion on upper banner
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            if abs(dx) + abs(dy) <= 4:
                cross = (dx == 0 or dy == 0)
                c3.P(21 + dx, 17 + dy, "red" if cross else "white", 4 if cross else 6)
    c3.P(21, 17, "yellow", 5)
    cleanup_and_selout(c3)
    enforce_exact_base_mask(c3, base, fill_mat="stone")
    c3.save(OUT_DIR / "pi-pi05-buccaneer-pennant-pole-v3.png")


def draw_smuggler_stack_variants() -> None:
    base = B01_DIR / "pi-pi05-smuggler-rum-crate-stack.png"

    # -v2: Rope-netted twin horizontal rum kegs on left + pried-open brass treasure chest glinting with gold!
    c2 = new_canvas(2, 2, PALETTE)
    grounded_shadow(c2, 2, 28, 28, 3)
    # Stacked horizontal rum casks under hemp cargo netting on left
    horiz_cask_34(c2, 3, 14, 12, 4, wood_mat="wood", hoop_mat="kuro", seed=551)
    horiz_cask_34(c2, 4, 6, 11, 4, wood_mat="maple", hoop_mat="kuro", seed=553)
    for rx in range(5, 14, 3):
        for ry in range(8, 22, 3):
            if c2.on(rx, ry):
                c2.P(rx, ry, "straw", 5)
    # Pried-open brass-strapped pirate contraband chest overflowing with gold doubloons on right!
    c2.box3(16, 16, 13, 3, 9, "darkwood", tt=4, ft=2, seed=555)
    for bx in (17, 22, 27):
        c2.VL(bx, 18, 7, "cha", 6 if bx < 25 else 4)
    # Tilted open arched chest lid at back-right (y=9..15)
    c2.box3(17, 9, 12, 3, 5, "wood", tt=5, ft=3, seed=557)
    c2.HL(17, 11, 12, "cha", 6)
    # Gleaming mound of gold coins + crimson ruby drape inside open chest mouth!
    for gx in range(18, 28):
        c2.P(gx, 15, "yellow", 5 if gx % 2 == 0 else 4)
        c2.P(gx, 16, "orange" if gx % 3 == 0 else "cha", 5 if gx % 3 == 0 else 7)
    c2.P(26, 17, "red", 5)
    c2.P(26, 18, "red", 4)
    cleanup_and_selout(c2)
    enforce_exact_base_mask(c2, base, fill_mat="wood")
    c2.save(OUT_DIR / "pi-pi05-smuggler-rum-crate-stack-v2.png")

    # -v3: Wicker-wrapped green sea-glass rum demijohn carboy on left + double-stacked East-Indies spice crates on right
    c3 = new_canvas(2, 2, PALETTE)
    grounded_shadow(c3, 2, 28, 28, 3)
    # Timber dock pallet skid underneath
    c3.box3(3, 23, 26, 2, 3, "floorwood", tt=4, ft=2, seed=561)
    # Double-stacked stenciled spice crates on right
    wooden_crate_34(c3, 16, 13, 13, 4, 9, mat="wood", trim="darkwood", seed=563)
    wooden_crate_34(c3, 17, 4, 11, 4, 8, mat="cedar", trim="cha", brass_corners=True, seed=565)
    # Plump green sea-glass rum demijohn carboy in woven wicker basket on left!
    c3.cyl3(9, 14, 5, 2, 9, "straw", top_t=5, seed=567)
    for wy in range(16, 22, 2):
        for wx in range(5, 14, 2):
            c3.P(wx, wy, "cha", 5)
    # Rounded blown green-teal glass shoulder & red-wax corked neck above wicker basket
    for dy in range(-3, 2):
        for dx in range(-4, 5):
            if dx * dx + dy * dy <= 16:
                c3.P(9 + dx, 12 + dy, "foliage" if dx >= 0 else "teal", 5 if (dx < 0 and dy <= 0) else 3)
    c3.P(7, 10, "white", 6)  # glass highlight
    c3.R(8, 7, 3, 2, "teal", 4)
    c3.HL(8, 6, 3, "red", 5)  # crimson wax cork seal
    rope_coil_34(c3, 13, 24, 4, 2, mat="straw", seed=569)
    cleanup_and_selout(c3)
    enforce_exact_base_mask(c3, base, fill_mat="wood")
    c3.save(OUT_DIR / "pi-pi05-smuggler-rum-crate-stack-v3.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    draw_buoy_variants()
    draw_brazier_variants()
    draw_pennant_variants()
    draw_smuggler_stack_variants()
    print(f"[pi05_b05] Generated 8 sibling variants -> {OUT_DIR}")


if __name__ == "__main__":
    main()
