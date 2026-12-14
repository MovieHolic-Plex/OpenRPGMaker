#!/usr/bin/env python3
"""SE07 se07_b04 generator — Samurai Weapon Stand, Drying Persimmon Rack, Moss Puddle Decal & Sakura Street Decal."""
from __future__ import annotations

import math
import sys
from pathlib import Path

CAT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CAT_DIR))

from _craft import (  # noqa: E402
    REPO_ROOT,
    cleanup_and_selout,
    grounded_shadow,
    new_canvas,
    stone_plinth,
    tex_cluster,
    water_ellipse_34,
)

PALETTE = REPO_ROOT / "harness/object-gen-v2/palettes/sengoku-edo.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def draw_samurai_weapon_stand() -> None:
    c = new_canvas(3, 2, PALETTE)
    grounded_shadow(c, 4, 27, 40, 3)
    # Left: black-lacquered katanakake horizontal sword stand displaying 2 curved katanas
    c.box3(5, 23, 22, 3, 4, "kuro", tt=3, ft=1, seed=301)
    c.post(9, 10, 24, "kuro", w=2, t=3)
    c.post(21, 10, 24, "kuro", w=2, t=2)
    # Upper crimson-saya katana & lower black-and-gold wakizashi with tsuba guards
    for sy, saya_mat, saya_t, len_w in ((13, "red", 4, 22), (18, "kuro", 3, 19)):
        for dx in range(len_w):
            curve = 1 if 5 <= dx <= 15 else 0
            c.P(5 + dx, sy + curve, saya_mat, saya_t)
            c.P(5 + dx, sy + 1 + curve, saya_mat, max(1, saya_t - 1))
        c.VL(9, sy - 1, 4, "cha", 6)  # golden tsuba handguard
        c.HL(5, sy, 4, "white", 5)    # diamond tsuka-ito grip wrap
    # Right: cedar spear rack holding 3 upright samurai yari / naginata polearms
    c.box3(29, 22, 15, 3, 5, "wood", tt=5, ft=3, seed=305)
    c.tube(29, 44, 14, "wood", t=4, th=2)
    for sx, blade_h in ((32, 5), (36, 6), (40, 5)):
        c.VL(sx, 7, 17, "cedar", 4)
        c.VL(sx, 2, blade_h, "steel", 6)
        c.P(sx + 1, 4, "steel", 4)
        c.P(sx, 7, "red", 4)  # red tassel collar below spearhead
    cleanup_and_selout(c)
    c.save(OUT_DIR / "se-se07-samurai-weapon-stand.png")


def draw_drying_persimmon_rack() -> None:
    c = new_canvas(3, 2, PALETTE)
    grounded_shadow(c, 4, 27, 40, 3)
    # Rustic cedar posts + mini thatched/bark rooflet & horizontal bamboo poles
    c.post(5, 6, 28, "wood", w=3, t=4)
    c.post(40, 6, 28, "wood", w=3, t=3)
    c.HL(3, 4, 42, "cedar", 5)
    c.HL(2, 5, 44, "wood", 4)
    c.tube(5, 43, 8, "yellow", t=4, th=2)
    c.tube(7, 41, 17, "yellow", t=4, th=1)
    # Hanging strings of plump bright-orange hoshigaki (peeled persimmons)
    for col in range(6):
        sx = 10 + col * 5
        c.VL(sx + 1, 9, 15, "straw", 4)
        for row_y in (11, 15, 20):
            # 3x3 plump orange persimmon with green calyx cap & sunlit highlight
            c.R(sx, row_y, 3, 3, "orange", 4)
            c.P(sx, row_y, "orange", 5)
            c.P(sx + 2, row_y + 2, "aka", 4)
            c.P(sx + 1, row_y - 1, "foliage", 3)
    # Woven bamboo harvest basket of fresh persimmons beneath rack on left
    c.cyl3(13, 23, 4, 2, 4, "cha", top_t=5, seed=315)
    c.P(12, 22, "orange", 5)
    c.P(14, 22, "orange", 4)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "se-se07-drying-persimmon-rack.png")


def draw_decal_moss_puddle() -> None:
    c = new_canvas(2, 2, PALETTE)
    # Lush emerald garden moss bed & rainwater puddle around 3 flat granite tobi-ishi stepping stones
    for y in range(4, 28):
        for x in range(4, 28):
            d = ((x - 16.0) / 12.0) ** 2 + ((y - 16.0) / 10.5) ** 2 + 0.12 * math.sin(x * 0.5 - y * 0.4)
            if d <= 1.0:
                _, t = tex_cluster(x, y, "moss", 4 if y < 16 else 3, s=321, scale=2)
                c.P(x, y, "moss", max(1, min(5, t)))
    water_ellipse_34(c, 17.0, 16.5, 8.8, 6.2, deep_mat="blue", ripple_mat="teal", seed=323)
    # Three flat wet granite tobi-ishi stepping stones emerging from puddle
    for sx, sy, rx, ry in ((10, 11, 4.2, 2.8), (21, 14, 4.6, 3.0), (13, 21, 4.5, 2.8)):
        for y in range(int(sy - ry - 1), int(sy + ry + 2)):
            for x in range(int(sx - rx - 1), int(sx + rx + 2)):
                dd = ((x - sx) / rx) ** 2 + ((y - sy) / ry) ** 2
                if dd <= 1.0:
                    c.P(x, y, "stone", 5 if (y <= sy and x <= sx) else (4 if dd < 0.7 else 2))
    cleanup_and_selout(c, decal=True)
    c.save(OUT_DIR / "se-se07-decal-moss-puddle.png")


def draw_decal_sakura_street_mat() -> None:
    c = new_canvas(2, 2, PALETTE)
    # 2 weathered castle-town flagstone pavers + chunky 3-6px wind-drifted sakura petal mounds (ZERO 1px checkerboard dither!)
    for sx, sy, rx, ry in ((12, 17, 6.5, 4.2), (21, 13, 5.8, 3.8)):
        for y in range(int(sy - ry - 1), int(sy + ry + 2)):
            for x in range(int(sx - rx - 1), int(sx + rx + 2)):
                dd = ((x - sx) / rx) ** 2 + ((y - sy) / ry) ** 2
                if dd <= 1.0:
                    c.P(x, y, "stone", 4 if (y <= sy and x <= sx) else (3 if dd < 0.72 else 2))
    # Sculpted 3-6px overlapping sakura blossom petal clusters with top-left white highlights & deep pink shadows
    petal_drifts = (
        (7, 19, 6, 4, 5),
        (11, 21, 7, 4, 4),
        (16, 19, 6, 4, 5),
        (20, 16, 6, 4, 4),
        (14, 11, 5, 3, 5),
        (9, 13, 4, 3, 4),
        (22, 21, 4, 3, 4),
    )
    for px0, py0, pw, ph, pt in petal_drifts:
        for dy in range(ph):
            for dx in range(pw):
                if pw >= 5 and ((dx == 0 and dy == 0) or (dx == pw - 1 and dy == ph - 1)):
                    continue
                if dy == 0 and dx < pw - 2:
                    c.P(px0 + dx, py0 + dy, "white", 6)
                elif dy == ph - 1 or dx == pw - 1:
                    c.P(px0 + dx, py0 + dy, "pink", max(2, pt - 2))
                else:
                    c.P(px0 + dx, py0 + dy, "pink", pt)
    # 2x2 warm lantern-gold petal accents
    c.R(13, 20, 2, 2, "yellow", 5)
    c.R(21, 17, 2, 1, "white", 6)
    cleanup_and_selout(c, decal=True)
    c.save(OUT_DIR / "se-se07-decal-sakura-street-mat.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    draw_samurai_weapon_stand()
    draw_drying_persimmon_rack()
    draw_decal_moss_puddle()
    draw_decal_sakura_street_mat()
    print(f"[se07_b04] Generated 4 sprites -> {OUT_DIR}")


if __name__ == "__main__":
    main()
