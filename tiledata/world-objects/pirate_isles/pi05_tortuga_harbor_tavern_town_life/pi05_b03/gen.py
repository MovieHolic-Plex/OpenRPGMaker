#!/usr/bin/env python3
"""PI05 pi05_b03 generator — Outdoor Rum-Punch Tiki Bar, Shipwright Tar Cauldron, Spyglass Bell Post & Parrot Fruit Stall."""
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
    horiz_cask_34,
    new_canvas,
    rope_coil_34,
    tex_cluster,
    wooden_crate_34,
)

PALETTE = REPO_ROOT / "harness/object-gen-v2/palettes/pirate-isles.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def draw_outdoor_rumpunch_tiki_bar() -> None:
    c = new_canvas(3, 2, PALETTE)
    grounded_shadow(c, 3, 28, 42, 3)
    # 3/4 salvaged ship-plank & bamboo counter body
    c.box3(5, 13, 38, 5, 15, "wood", tt=5, ft=3, seed=301)
    # Polished teak bar counter top with plank seams + bright 1px front bevel + 1px overhang lip
    for px in range(4, 44):
        for py in range(12, 17):
            t = 5 if py < 15 else 4
            if py == 14 and px % 5 != 0:
                t = 3
            c.P(px, py, "floorwood", t)
    c.HL(4, 17, 40, "cedar", 6)     # 1px top-lit front bevel
    c.HL(5, 18, 38, "darkwood", 1)  # 1px under-counter lip shadow
    # Vertical golden-bamboo stalk front paneling + dark hemp lashing rails
    for px in range(11, 37):
        stalk = (px - 11) % 3
        mat = "straw" if stalk == 0 else ("cha" if stalk == 1 else "midori")
        tone = 4 if stalk == 0 else (5 if stalk == 1 else 3)
        for py in range(19, 28):
            c.P(px, py, mat, tone if py < 25 else max(1, tone - 1))
    c.HL(10, 21, 28, "darkwood", 2)
    c.HL(10, 25, 28, "darkwood", 2)
    # Carved wooden tiki totem corner posts on left (x=5..10) & right (x=37..42)
    for tx in (5, 37):
        c.R(tx, 18, 6, 10, "wood", 4 if tx == 5 else 3)
        c.HL(tx + 1, 19, 4, "cedar", 5)  # tiki brow ridge
        c.P(tx + 1, 21, "teal", 5)       # turquoise inlaid tiki eyes
        c.P(tx + 4, 21, "teal", 5)
        c.HL(tx + 1, 24, 4, "cream", 5)  # grinning tiki teeth
        c.HL(tx + 1, 25, 4, "darkwood", 2)
    # Left counter top: horizontal tapped spiced-rum barrel on timber chocks + brass spigot
    horiz_cask_34(c, 6, 4, 12, 4, wood_mat="maple", hoop_mat="cha", seed=305)
    c.P(19, 9, "cha", 7)   # brass tap spigot
    c.P(19, 10, "red", 4)  # ruby rum drop
    # Center counter top: wide carved rum-punch bowl brimming with crimson punch & citrus slice
    c.cyl3(25, 8, 5, 2, 5, "cedar", top_t=5, seed=307)
    for dx in range(-3, 4):
        c.P(25 + dx, 9, "red", 5 if dx <= 0 else 4)
        c.P(25 + dx, 10, "red", 4)
    c.P(24, 9, "yellow", 5)  # floating lime/lemon wheel
    c.line(27, 8, 30, 5, "cha", 6)  # punch ladle handle
    # Right counter top: frothy pewter pirate tankard & carved emerald tiki mug with red parasol
    c.R(33, 9, 3, 5, "steel", 4)
    c.HL(33, 8, 3, "white", 6)
    c.P(36, 10, "steel", 5)
    c.R(39, 9, 3, 5, "teal", 4)
    c.P(40, 7, "red", 5)
    c.HL(39, 6, 3, "red", 4)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "pi-pi05-outdoor-rumpunch-tiki-bar.png")


def draw_shipwright_tar_cauldron_fire() -> None:
    c = new_canvas(2, 2, PALETTE)
    grounded_shadow(c, 4, 28, 24, 3)
    # Ring of coral hearth stones + charred driftwood logs & crackling campfire
    for ang_i in range(14):
        ang = ang_i * (2.0 * math.pi / 14.0)
        sx = int(round(16.0 + 10.0 * math.cos(ang)))
        sy = int(round(25.0 + 3.2 * math.sin(ang)))
        c.R(sx - 1, sy - 1, 3, 2, "stone", 4 if sy < 25 else 3)
    c.line(7, 26, 24, 23, "darkwood", 3)
    c.line(8, 23, 25, 26, "wood", 4)
    flame_cluster_34(c, 16, 26, 8, 7, seed=313)
    # Heavy bulbous cast-iron shipwright pitch cauldron
    for dy in range(11):
        py = 11 + dy
        u = dy / 10.0
        rx = int(round(8.5 * math.sin(u * math.pi * 0.78 + 0.35)))
        for dx in range(-rx, rx + 1):
            px = 16 + dx
            nx = dx / max(1.0, float(rx))
            if -0.75 <= nx <= -0.35 and 2 <= dy <= 6:
                mat, t = "steel", 5
            elif nx < 0.25:
                mat, t = "kuro", 4 if nx < -0.15 else 3
            else:
                mat, t = "kuro", 2
            if dy >= 8 and abs(dx) < 6 and (px + py) % 2 == 0:
                c.P(px, py, "orange" if dy == 10 else "aka", 4 if dy == 10 else 5)
            else:
                c.P(px, py, mat, t)
    # Wrought-iron side ring handles
    for hx, ht in ((6, 5), (25, 3)):
        c.R(hx, 13, 2, 4, "steel", ht)
    # 3/4 elliptical cauldron rim + glossy bubbling black-purple marine tar/pitch
    for dy in range(-3, 4):
        for dx in range(-8, 9):
            d = (dx / 8.0) ** 2 + (dy / 3.0) ** 2
            if 0.72 <= d <= 1.08:
                c.P(16 + dx, 11 + dy, "steel", 6 if (dy <= 0 and dx <= 0) else 4)
            elif d < 0.72:
                c.P(16 + dx, 11 + dy, "tarmac", 3 if (dx + dy) % 3 == 0 else 1)
    for bx, by, bm, bt in ((12, 10, "rooftile", 5), (13, 10, "orange", 4), (18, 11, "rooftile", 4), (15, 12, "rooftile", 5)):
        c.P(bx, by, bm, bt)
    # Long cedar caulking-paddle resting diagonally in boiling tar + rising vapor wisps
    c.line(18, 11, 26, 3, "cedar", 5)
    c.line(19, 11, 27, 4, "wood", 3)
    for vx, vy, vt in ((12, 6, 5), (14, 4, 5), (15, 2, 4), (11, 3, 4)):
        c.P(vx, vy, "coolwhite", vt)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "pi-pi05-shipwright-tar-cauldron-fire.png")


def draw_harbor_spyglass_bell_post() -> None:
    c = new_canvas(2, 3, PALETTE)
    grounded_shadow(c, 3, 43, 26, 3)
    # Wide stepped stone & ship-plank lookout base spanning both bottom cells
    coral_plinth(c, 4, 37, 24, 3, 6, mat="stone", seed=321)
    # Left tall carved teak watch-bell gallows post + top bracket arm
    c.post(7, 5, 38, "darkwood", w=4, t=4)
    for ry in (14, 24, 33):
        c.HL(7, ry, 4, "cha", 5)
    c.HL(7, 4, 4, "cha", 6)
    c.P(8, 3, "yellow", 5)
    c.tube(6, 20, 6, "wood", t=4, th=2)
    c.line(11, 12, 16, 8, "cedar", 4)
    # Gleaming flared polished-brass harbor watch-bell + clapper + braided white lanyard
    c.VL(16, 8, 2, "steel", 4)
    for dy in range(8):
        py = 10 + dy
        rx = 2 if dy < 2 else (3 if dy < 6 else 4)
        for dx in range(-rx, rx + 1):
            px = 16 + dx
            mat = "yellow" if (dx <= 0 and dy < 6) else "cha"
            tone = 5 if (dx < 0) else (6 if mat == "cha" and dx <= 1 else 4)
            c.P(px, py, mat, tone)
    c.P(16, 18, "kuro", 5)  # bell clapper ball
    c.VL(18, 18, 6, "cream", 6)  # braided bell-pull rope
    # Right shorter navigator stanchion + brass swivel gimbal + angled 3-draw brass spyglass!
    c.post(22, 23, 38, "wood", w=4, t=4)
    c.HL(22, 22, 4, "cha", 6)
    c.VL(23, 19, 3, "cha", 6)
    c.VL(24, 19, 3, "cha", 4)
    # Stepped brass telescope barrel tilted skyward toward right (x=15..29, y=14..20)
    for step in range(15):
        tx = 15 + step
        ty = 20 - int(round(step * 0.42))
        thick = 2 if step < 5 else (3 if step < 11 else 4)
        for dy in range(thick):
            mat = "yellow" if (dy == 0 and step % 4 != 0) else "cha"
            tone = 5 if mat == "yellow" else (7 if dy == 0 else (5 if dy == 1 else 3))
            c.P(tx, ty + dy, mat, tone)
    # Sparkling sea-glass objective lens at front of spyglass!
    c.VL(29, 14, 3, "glass", 6)
    c.P(29, 14, "white", 6)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "pi-pi05-harbor-spyglass-bell-post.png")


def draw_parrot_tropical_fruit_stall() -> None:
    c = new_canvas(3, 2, PALETTE)
    grounded_shadow(c, 2, 28, 44, 3)
    # Timber stall legs & crate counter body (left + center, x=4..35)
    c.box3(4, 15, 31, 4, 12, "wood", tt=5, ft=3, seed=331)
    c.F(5, 19, 29, 8, lambda wx, wy, lx, ly: ("cedar", 4 if (lx // 4 + ly // 3) % 2 == 0 else 3))
    # Support poles + slanted crimson-and-cream striped canvas sun canopy (y=2..10)
    c.post(5, 8, 16, "darkwood", w=2, t=4)
    c.post(33, 8, 16, "darkwood", w=2, t=3)
    for py in range(2, 10):
        x0 = 4 - (1 if py >= 6 else 0)
        x1 = 35 + (1 if py >= 6 else 0)
        for px in range(x0, x1 + 1):
            stripe = ((px + (9 - py) // 2) // 3) % 2 == 0
            if py == 9 and px % 3 == 1:
                continue  # scalloped canvas valance fringe
            mat = "red" if stripe else "cream"
            tone = (4 if py < 6 else 3) if stripe else (6 if py < 6 else 4)
            c.P(px, py, mat, tone)
    # 3 tilted wooden fruit crates overflowing with pineapples, mangoes/papayas & bananas
    for cx0 in (5, 15, 25):
        c.box3(cx0, 12, 9, 4, 4, "cedar", tt=5, ft=3, seed=330 + cx0)
    # Crate 1 (x=6..13): Golden pineapples with emerald spiky crowns
    for px0 in (7, 11):
        c.R(px0, 11, 3, 4, "yellow", 5)
        c.P(px0 + 1, 12, "orange", 4)
        c.P(px0 + 1, 9, "foliage", 5)
        c.HL(px0, 10, 3, "green", 4)
    # Crate 2 (x=16..23): Blushing red-orange mangoes, papayas & green limes
    for fx, fy, fm, ft in (
        (16, 12, "orange", 5), (18, 11, "red", 4), (20, 12, "orange", 4),
        (22, 11, "red", 5), (17, 13, "green", 4), (21, 13, "yellow", 5),
    ):
        c.R(fx, fy, 2, 2, fm, ft)
    # Crate 3 (x=26..33): Curved bunches of bright yellow Caribbean bananas
    for bx in (26, 29, 31):
        c.P(bx, 11, "yellow", 5)
        c.P(bx + 1, 12, "yellow", 5)
        c.P(bx + 1, 13, "yellow", 4)
        c.P(bx, 10, "green", 4)
    # Right side (x=36..45): Wooden T-perch stand + vivid Scarlet-and-Blue Pirate Macaw Parrot!
    wooden_crate_34(c, 36, 21, 9, 3, 6, mat="cedar", trim="darkwood", seed=339)
    c.post(40, 12, 22, "darkwood", w=2, t=4)
    c.HL(37, 13, 8, "cedar", 5)  # T-perch crossbar
    # Scarlet Macaw perched proudly facing 3/4 left:
    c.R(39, 6, 3, 3, "red", 5)       # scarlet head
    c.P(38, 7, "cream", 6)           # white facial patch & curved upper beak
    c.P(37, 8, "kuro", 4)            # hooked lower beak tip
    c.P(39, 7, "kuro", 2)            # bright dark eye
    c.R(39, 9, 4, 5, "red", 4)       # scarlet breast
    c.HL(41, 10, 3, "yellow", 5)     # gold wing band
    c.R(41, 11, 3, 3, "blue", 4)     # cobalt wing feathers
    c.P(40, 13, "cha", 6)            # claws gripping perch
    # Long trailing scarlet-and-azure macaw tail feathers!
    c.VL(41, 14, 7, "red", 4)
    c.VL(42, 14, 8, "blue", 4)
    c.P(42, 22, "teal", 5)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "pi-pi05-parrot-tropical-fruit-stall.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    draw_outdoor_rumpunch_tiki_bar()
    draw_shipwright_tar_cauldron_fire()
    draw_harbor_spyglass_bell_post()
    draw_parrot_tropical_fruit_stall()
    print(f"[pi05_b03] Generated 4 sprites -> {OUT_DIR}")


if __name__ == "__main__":
    main()
