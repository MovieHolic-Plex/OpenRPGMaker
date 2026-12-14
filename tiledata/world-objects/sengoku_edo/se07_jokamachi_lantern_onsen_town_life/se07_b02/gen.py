#!/usr/bin/env python3
"""SE07 se07_b02 generator — Outdoor Onsen Bath, Shishi-Odoshi Tsukubai, Katana Tatara Hearth & Yatai Stall."""
from __future__ import annotations

import math
import sys
from pathlib import Path

CAT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CAT_DIR))

from _craft import (  # noqa: E402
    REPO_ROOT,
    cleanup_and_selout,
    flame_cluster_34,
    grounded_shadow,
    new_canvas,
    stone_plinth,
    tex_brick,
    tex_cluster,
    water_ellipse_34,
)

PALETTE = REPO_ROOT / "harness/object-gen-v2/palettes/sengoku-edo.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def draw_outdoor_onsen_bath() -> None:
    c = new_canvas(4, 3, PALETTE)
    grounded_shadow(c, 4, 42, 56, 3)
    # Hinoki cypress front deck step & outer rim + natural mossy onsen boulders around back/left/right
    c.box3(8, 13, 48, 17, 11, "cedar", tt=5, ft=3, seed=101)
    # Steaming turquoise-azure mineral hot-spring water filling the bath
    water_ellipse_34(c, 32.0, 22.0, 20.5, 7.6, deep_mat="teal", ripple_mat="blue", seed=103)
    # Sculpted natural granite boulders & moss cushions framing back-left and right corners
    boulders = ((12, 13, 7, 5, 6), (22, 10, 6, 4, 5), (46, 11, 7, 5, 6), (53, 17, 6, 5, 7), (9, 21, 5, 5, 7))
    for bx, by, rx, ry, fh in boulders:
        for dy in range(-ry, ry + fh):
            for dx in range(-rx, rx + 1):
                d = (dx / float(rx)) ** 2 + (max(-ry, min(ry, dy)) / float(ry)) ** 2
                if d <= 1.0:
                    _, t = tex_cluster(bx + dx, by + dy, "stone", 5 if dy <= 0 else 3, s=107, scale=3)
                    c.P(bx + dx, by + dy, "stone", max(1, min(6, t)))
        # Emerald moss cap on boulder top
        for dx in range(-rx + 2, rx - 1):
            c.P(bx + dx, by - ry + 1, "moss", 4 if dx < 0 else 3)
    # Bamboo hot-spring inflow pipe pouring warm water on back-left
    c.tube(14, 24, 11, "midori", t=5, th=2)
    for py in range(13, 19):
        c.P(24, py, "teal", 5 if py % 2 == 0 else 4)
        c.P(25, py, "coolwhite", 5)
    # Floating hinoki wood sake tray with white tokuri flask & cup on water!
    c.R(36, 21, 7, 4, "cha", 6)
    c.HL(36, 24, 7, "wood", 3)
    c.R(38, 19, 2, 3, "white", 6)
    c.P(41, 21, "white", 5)
    # Rising white hot-spring steam wisps
    for sx, sy in ((27, 15), (28, 13), (33, 17), (34, 15), (20, 21)):
        c.P(sx, sy, "coolwhite", 5)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "se-se07-outdoor-onsen-bath.png")


def draw_shishiodoshi_tsukubai() -> None:
    c = new_canvas(3, 2, PALETTE)
    grounded_shadow(c, 5, 27, 38, 3)
    # Mossy river-pebble drain bed beneath basin
    for y in range(19, 28):
        for x in range(8, 41):
            if ((x - 24) / 16.5) ** 2 + ((y - 23.5) / 4.8) ** 2 <= 1.0:
                mat = "moss" if (x + y) % 4 == 0 else "flagstone"
                c.P(x, y, mat, 4 if (x * 3 + y) % 3 == 0 else 2)
    # Carved round mossy granite tsukubai water basin on right-center
    c.cyl3(29, 13, 9, 3, 9, "stone", top_t=5, seed=121)
    c.HL(22, 16, 6, "moss", 4)
    water_ellipse_34(c, 29.0, 13.0, 6.6, 2.1, deep_mat="blue", ripple_mat="teal", seed=123)
    # Upright bamboo water standpipe + tilted shishi-odoshi bamboo rocker arm on left
    c.post(9, 4, 24, "foliage", w=3, t=4)
    c.HL(9, 10, 3, "yellow", 4)
    c.HL(9, 17, 3, "yellow", 4)
    c.tube(11, 18, 6, "foliage", t=5, th=2)
    # Pivot posts & tilted green bamboo rocker tube pouring blue water stream into basin
    c.post(17, 13, 25, "wood", w=2, t=4)
    c.line(12, 17, 23, 11, "green", 4)
    c.line(12, 18, 23, 12, "foliage", 3)
    for py in range(8, 14):
        c.P(18 if py < 11 else 24, py, "blue", 5 if py % 2 == 0 else 4)
    # Resting bamboo hishaku water ladle across basin rim
    c.line(26, 10, 38, 15, "yellow", 5)
    c.R(25, 9, 3, 3, "yellow", 4)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "se-se07-shishiodoshi-tsukubai.png")


def draw_katana_tatara_hearth() -> None:
    c = new_canvas(3, 3, PALETTE)
    grounded_shadow(c, 3, 42, 42, 3)
    # Clay-plastered & stone-footed Edo tatara charcoal trough hearth (right-center)
    c.box3(16, 17, 28, 8, 18, "stone", tt=4, ft=3, seed=131)
    c.F(17, 25, 26, 16, lambda wx, wy, lx, ly: tex_brick(wx, wy, "concrete", 3, course=4, blen=8, s=13))
    # Dark pine-charcoal trough bed + roaring orange-amber katana forge fire
    c.R(20, 18, 20, 6, "kuro", 1)
    c.HL(22, 22, 16, "red", 3)
    flame_cluster_34(c, 30, 23, 7, 10, seed=137)
    # Glowing curved tamahagane katana blade heated in coals + iron tongs
    c.line(21, 21, 38, 19, "orange", 5)
    c.line(22, 22, 37, 20, "yellow", 5)
    c.line(37, 19, 44, 15, "kuro", 3)
    # Left: traditional Japanese rectangular cedar box-bellows (fuigo) with push-piston rod
    c.box3(3, 24, 13, 5, 11, "cedar", tt=5, ft=3, seed=139)
    c.VL(7, 29, 9, "darkwood", 2)
    c.VL(11, 29, 9, "darkwood", 2)
    c.tube(1, 5, 28, "wood", t=5, th=2)  # T-handle piston rod
    c.VL(1, 26, 5, "darkwood", 3)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "se-se07-katana-tatara-hearth.png")


def draw_yatai_ramen_glow_stall() -> None:
    c = new_canvas(3, 3, PALETTE)
    grounded_shadow(c, 4, 42, 40, 3)
    # Sloped shingled cedar yatai roof eave
    for ry in range(4, 13):
        ins = max(0, 8 - ry)
        c.HL(3 + ins, ry, 42 - ins * 2, "wood" if ry % 2 == 0 else "cedar", 5 if ry < 8 else 3)
    c.HL(3, 12, 42, "darkwood", 2)
    # Corner timber posts & indigo-navy split noren shop valance under roof
    c.post(6, 13, 38, "wood", w=3, t=4)
    c.post(39, 13, 38, "wood", w=3, t=3)
    for panel in range(4):
        px0 = 10 + panel * 7
        c.R(px0, 13, 6, 7, "navy", 4 if panel % 2 == 0 else 3)
        c.R(px0 + 2, 15, 2, 2, "white", 6)  # white mon crest on each valance flap
    # Cedar serving counter + simmering iron broth cauldron & 3-color hanami dango skewers
    c.box3(6, 25, 36, 5, 11, "cedar", tt=5, ft=3, seed=151)
    c.cyl3(16, 22, 5, 2, 5, "kuro", top_t=3, seed=153)
    c.HL(13, 22, 7, "yellow", 4)  # golden ramen broth
    c.P(15, 19, "coolwhite", 5)
    # Dango skewers (pink-white-green) & porcelain ramen bowl on counter
    for dx, col in ((26, "pink"), (27, "white"), (28, "green")):
        c.P(dx, 24, col, 5)
        c.P(dx, 25, col, 4)
    c.HL(32, 25, 5, "white", 6)
    c.HL(33, 26, 3, "red", 4)
    # Spoked wooden yatai cart wheel at bottom center
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            d2 = dx * dx + dy * dy
            if 15 <= d2 <= 26:
                c.P(24 + dx, 38 + dy, "darkwood", 3)
            elif d2 <= 2 or ((dx == 0 or dy == 0) and d2 < 15):
                c.P(24 + dx, 38 + dy, "wood", 4)
    # Softly glowing warm paper yatai lamp hanging on right eave (tones 3..4 for smooth glow pulse!)
    for dy in range(9):
        py = 14 + dy
        for dx in range(-3, 4):
            if abs(dx) == 3 and dy in (0, 8):
                continue
            tone = 4 if (abs(dx) <= 1 and 2 <= dy <= 6) else 3
            mat = "orange" if (abs(dx) <= 1 and 3 <= dy <= 5) else "yellow"
            c.P(42 + dx, py, mat, tone)
    c.HL(40, 13, 5, "kuro", 2)
    c.HL(40, 23, 5, "kuro", 2)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "se-se07-yatai-ramen-glow-stall.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    draw_outdoor_onsen_bath()
    draw_shishiodoshi_tsukubai()
    draw_katana_tatara_hearth()
    draw_yatai_ramen_glow_stall()
    print(f"[se07_b02] Generated 4 sprites -> {OUT_DIR}")


if __name__ == "__main__":
    main()
