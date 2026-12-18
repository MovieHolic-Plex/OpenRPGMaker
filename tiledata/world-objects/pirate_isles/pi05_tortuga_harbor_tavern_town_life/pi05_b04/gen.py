#!/usr/bin/env python3
"""PI05 pi05_b04 generator — Anchor Chain Bollard, Bubbling Conch Tidepool Basin & 2 Walkable Harbor Decals."""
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
    grounded_shadow,
    new_canvas,
    rope_coil_34,
    tex_cluster,
    tex_plank,
    water_ellipse_34,
)

PALETTE = REPO_ROOT / "harness/object-gen-v2/palettes/pirate-isles.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def draw_anchor_chain_bollard() -> None:
    c = new_canvas(2, 2, PALETTE)
    grounded_shadow(c, 3, 28, 26, 3)
    # Coral-stone pier collar + thick iron-capped timber mooring bollard on left
    coral_plinth(c, 4, 23, 12, 2, 4, mat="stone", seed=401)
    c.cyl3(10, 10, 4, 2, 14, "darkwood", top_t=4, seed=403)
    # Domed cast-iron mushroom bollard cap with 3/4 top highlight
    for dy in range(-2, 3):
        for dx in range(-5, 6):
            if (dx / 5.0) ** 2 + (dy / 2.2) ** 2 <= 1.05:
                c.P(10 + dx, 10 + dy, "steel" if (dx <= 0 and dy <= 0) else "kuro", 5 if (dx < 0 and dy <= 0) else 3)
    # Rusted iron anchor chain wrapped twice around bollard waist & trailing across pier
    for cy0 in (15, 19):
        for dx in range(-5, 6):
            rust = (dx + cy0) % 3 == 0
            c.P(10 + dx, cy0 + (1 if abs(dx) < 3 else 0), "brick" if rust else "kuro", 5 if rust else 4)
    for step, (cx0, cy0) in enumerate(((13, 22), (15, 24), (17, 25), (19, 25), (21, 24))):
        mat = "maple" if step % 2 == 0 else "steel"
        c.R(cx0, cy0, 2, 2, mat, 4)
    # Heavy barnacled cast-iron Admiralty ship anchor leaning on right (x=15..29, y=4..27)
    # Top iron shackle ring
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if 2 <= dx * dx + dy * dy <= 6:
                c.P(21 + dx, 5 + dy, "steel", 5 if dy <= 0 else 3)
    # Wooden anchor stock crossbar (3/4 angled timber beam)
    c.tube(15, 28, 8, "cedar", t=5, th=3)
    c.VL(20, 8, 3, "kuro", 4)
    c.VL(22, 8, 3, "kuro", 3)
    # Heavy diagonal cast-iron anchor shank
    for sy in range(8, 25):
        sx = 21 + (sy - 8) // 6
        c.HL(sx - 1, sy, 3, "kuro", 5 if sy < 16 else 4)
        c.P(sx - 1, sy, "steel", 6 if sy < 18 else 5)
    # Wide curved twin iron anchor arms & pointed flukes at bottom-right
    for dx in range(-7, 8):
        curve_y = 25 - int(round((abs(dx) ** 1.45) * 0.42))
        c.P(22 + dx, curve_y, "steel", 6 if dx < 0 else 5)
        c.P(22 + dx, curve_y + 1, "kuro", 4 if dx < 0 else 3)
    # Pointed triangular anchor flukes at tips
    for fx, fy, ft in ((15, 19, 6), (29, 19, 5)):
        c.R(fx - 1, fy, 3, 3, "steel", ft)
    # Pale barnacle clusters & emerald sea-moss clinging to anchor flukes & bollard foot
    for bx, by, bm, bt in (
        (20, 22, "cream", 6), (21, 23, "white", 5), (25, 22, "moss", 4),
        (26, 23, "foliage", 4), (7, 23, "moss", 4), (8, 24, "cream", 5),
    ):
        c.P(bx, by, bm, bt)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "pi-pi05-anchor-chain-bollard.png")


def draw_bubbling_tidepool_conch_basin() -> None:
    c = new_canvas(2, 2, PALETTE)
    grounded_shadow(c, 3, 28, 26, 3)
    # Sculpted irregular coral-limestone reef basin rim (3/4 top + pitted front rock wall)
    for y in range(8, 28):
        for x in range(3, 29):
            dx = (x - 15.5) / 12.5
            dy = (y - 18.0) / 9.5
            wob = 0.12 * math.sin(x * 0.6 + y * 0.4)
            d = dx * dx + dy * dy + wob
            if d <= 1.05:
                mat = "kinari" if (y < 15 and x < 18) else "stone"
                base_t = 5 if y < 14 else (4 if x < 16 else 2)
                _, t = tex_cluster(x, y, mat, base_t, s=411, scale=2)
                c.P(x, y, mat, max(1, min(c.ramp_len(mat) - 1, t)))
    # Crystal-clear bubbling turquoise seawater inside tidepool depression
    water_ellipse_34(c, 15.5, 17.2, 9.2, 5.2, deep_mat="blue", ripple_mat="teal", foam=True, seed=413)
    # Popping white seafoam bubbles across the tidepool water
    for bx, by, bt in ((10, 16, 6), (11, 18, 5), (13, 15, 6), (15, 19, 5), (9, 17, 5)):
        c.P(bx, by, "white", bt)
    # Giant pink-and-cream spiral Queen Conch shell resting partly in the turquoise tidepool!
    for dy in range(-3, 5):
        for dx in range(-4, 6):
            px, py = 20 + dx, 13 + dy
            if abs(dx) + abs(dy) <= 6:
                if dx <= 0 and dy >= 0:
                    # Glossy flared pink inner conch aperture lip
                    c.P(px, py, "pink", 5 if (dx + dy) <= 0 else 4)
                else:
                    # Cream-and-coral spiral spire whorls toward top-right
                    whorl = (dx + dy) % 2 == 0
                    c.P(px, py, "cream" if whorl else "kinari", 6 if dy <= 0 else 4)
    c.P(18, 15, "pink", 3)  # deep conch aperture shadow
    # Reef life accents on coral rim: crimson coral polyp cluster (top-left), orange starfish (front-right) & kelp
    for cx0, cy0 in ((7, 10), (8, 9), (9, 10), (8, 11)):
        c.P(cx0, cy0, "red" if (cx0 + cy0) % 2 == 0 else "pink", 5)
    for sx, sy in ((24, 23), (23, 23), (25, 23), (24, 22), (24, 24)):
        c.P(sx, sy, "orange", 5 if sx <= 24 and sy <= 23 else 4)
    for kx, ky in ((5, 19), (6, 20), (6, 21), (26, 16), (27, 17)):
        c.P(kx, ky, "foliage", 4)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "pi-pi05-bubbling-tidepool-conch-basin.png")


def draw_wet_dock_puddle_decal() -> None:
    c = new_canvas(2, 2, PALETTE)
    # Walkable organic patch of wet weathered pier deck planks (zero hard bounding box!)
    for y in range(4, 28):
        plank_row = (y - 4) // 5
        x_in_l = 3 + ((plank_row * 3 + 1) % 4)
        x_in_r = 28 - ((plank_row * 2 + 2) % 4)
        for x in range(x_in_l, x_in_r + 1):
            is_seam = (y - 4) % 5 == 0 or x == (15 + (plank_row % 3) * 3)
            if is_seam:
                c.P(x, y, "darkwood", 2)
            else:
                # Damp darkened wood near center puddle, sun-bleached floorwood at outer ends
                dist_c = math.hypot((x - 16.0) / 11.0, (y - 16.0) / 8.0)
                mat = "wood" if dist_c < 1.05 else "floorwood"
                _, t = tex_plank(x, y, mat, 3 if mat == "wood" else 4, pitch=5, s=421)
                c.P(x, y, mat, max(1, min(c.ramp_len(mat) - 1, t)))
        # Iron deck nails & green sea-moss flecks along plank seams
        c.P(x_in_l + 2, y, "steel", 3)
        if (y - 4) % 5 == 0 and y > 5:
            c.P(x_in_l + 4, y, "moss", 3)
            c.P(x_in_r - 3, y, "moss", 4)
    # Shimmering two-lobed turquoise seawater puddle pooled over the middle planks
    water_ellipse_34(c, 16.5, 15.5, 9.2, 5.8, deep_mat="blue", ripple_mat="teal", foam=True, seed=423)
    water_ellipse_34(c, 10.5, 19.0, 4.8, 3.3, deep_mat="blue", ripple_mat="teal", foam=True, seed=425)
    # Tiny washed-up pink shell & white seafoam sparkle
    c.P(23, 19, "pink", 5)
    c.P(24, 19, "cream", 5)
    cleanup_and_selout(c, decal=True)
    c.save(OUT_DIR / "pi-pi05-wet-dock-puddle-decal.png")


def draw_spilled_gold_rope_decal() -> None:
    c = new_canvas(2, 2, PALETTE)
    # Irregular weathered dark dock tarpaulin / flagstone scatter mat beneath loot
    for y in range(6, 27):
        for x in range(4, 28):
            dx = (x - 16.0) / 12.0
            dy = (y - 16.5) / 10.0
            wob = 0.16 * math.sin(x * 0.5 - y * 0.4)
            if dx * dx + dy * dy + wob <= 0.90:
                _, t = tex_cluster(x, y, "flagstone", 2, s=431, scale=2)
                c.P(x, y, "flagstone", max(1, min(4, t)))
    # Flat 3/4 coiled hemp hawser rope on left-center + snaking loose rope tail
    rope_coil_34(c, 10, 15, 6, 4, mat="straw", seed=433)
    for rx, ry in ((14, 19), (16, 21), (19, 22), (22, 22), (24, 21), (26, 19)):
        c.P(rx, ry, "straw", 5)
        c.P(rx, ry + 1, "cha", 4)
    # Gleaming mound & scatter of Spanish gold doubloons across center-right & foreground!
    for dy in range(-3, 4):
        for dx in range(-4, 5):
            if (dx / 4.2) ** 2 + (dy / 3.2) ** 2 <= 1.0:
                px, py = 18 + dx, 17 + dy
                coin_mod = (px * 3 + py * 2) % 4
                mat = "yellow" if coin_mod in (0, 1) else ("orange" if coin_mod == 2 else "cha")
                tone = 5 if mat != "cha" else 7
                c.P(px, py, mat, tone)
    # Open round brass pocket compass at upper-right (x=19..25, y=10..15)
    for dy in range(-2, 3):
        for dx in range(-3, 3):
            px, py = 22 + dx, 12 + dy
            if abs(dx) == 3 or abs(dy) == 2:
                c.P(px, py, "cha", 7 if dy <= 0 else 5)
            else:
                c.P(px, py, "white", 6)
    c.P(22, 11, "red", 5)    # compass north needle
    c.P(21, 13, "kuro", 3)   # south needle
    c.R(24, 8, 2, 2, "cha", 7)  # hinged brass compass lid
    # Loose spilled gold doubloon discs & crimson/emerald gems around the coil & compass
    coins = ((7, 8), (11, 7), (15, 9), (16, 12), (25, 16), (26, 13), (12, 22), (8, 21), (19, 23))
    for cx0, cy0 in coins:
        c.P(cx0, cy0, "yellow", 5)
        c.P(cx0 + 1, cy0, "orange", 5)
        c.P(cx0, cy0 + 1, "cha", 6)
    c.R(15, 15, 2, 2, "red", 5)     # faceted ruby gem
    c.P(20, 19, "teal", 5)          # emerald gem
    cleanup_and_selout(c, decal=True)
    c.save(OUT_DIR / "pi-pi05-spilled-gold-rope-decal.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    draw_anchor_chain_bollard()
    draw_bubbling_tidepool_conch_basin()
    draw_wet_dock_puddle_decal()
    draw_spilled_gold_rope_decal()
    print(f"[pi05_b04] Generated 4 sprites -> {OUT_DIR}")


if __name__ == "__main__":
    main()
