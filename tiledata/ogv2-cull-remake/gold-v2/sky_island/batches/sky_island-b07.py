#!/usr/bin/env python3
"""Bespoke object-gen-v2 pixel art generator for micro-batch sky_island-b07.

Items (5):
  1. si-tree-round  (32x48) - Celestial broadleaf tree with multi-lobed boughs & sky blossoms
  2. si-tree-young  (16x32) - Slender young sky-island sapling in carved alabaster curb ring
  3. si-wardrobe    (32x32) - Gilded sky-cabin double wardrobe (strict 3/4 top + front)
  4. si-well        (32x32) - Alabaster circular well with azure tiled 3/4 canopy & windlass
  5. si-windsock    (16x32) - Airship dock brass windsock mast with aether beacon & pedestal

All colors strictly locked to harness/object-gen-v2/palettes/sky-island.json (pv=0, av=0, pure_black=0).
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/sky-island.json"
OUT_DIR = Path(__file__).resolve().parent / "sky_island-b07_out"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            s = h.lstrip("#")
            r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


class Canvas:
    """Direct pixel authoring surface (no generic box templates)."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int] | None) -> None:
        if c is None:
            return
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0)

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hspan(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vspan(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def save(self, path: Path) -> None:
        self.img.save(path, format="PNG")


def paint_leaf_cluster(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    tones: list[tuple[int, int, int, int]],
    seed: int = 0,
) -> None:
    """Sculpt an organic serrated foliage bough cluster with directional upper-left lighting.

    tones: [deep_crevice, dark_shade, mid_dark, mid_leaf, bright_leaf, sun_tip]
    """
    for y in range(cy - ry - 1, cy + ry + 2):
        for x in range(cx - rx - 1, cx + rx + 2):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            dist2 = dx * dx + dy * dy
            notch = (((x * 7 + y * 13 + seed * 5) % 7) - 3) * 0.09
            tuft = (((x * 3 - y * 5 + seed * 11) % 5) - 2) * 0.065
            if dist2 + notch + tuft > 1.03:
                continue

            light = (-dx * 0.56 - dy * 0.74)
            leaf_grain = (((x // 2) * 5 + (y // 2) * 9 + seed) % 5 - 2) * 0.11
            edge_rim = dist2 > 0.78
            score = light + leaf_grain

            if edge_rim and (dy > 0.28 or dx > 0.42):
                col = tones[0]
            elif score < -0.45:
                col = tones[0]
            elif score < -0.15:
                col = tones[1]
            elif score < 0.16:
                col = tones[2]
            elif score < 0.46:
                col = tones[3]
            elif score < 0.75:
                col = tones[4]
            else:
                col = tones[5]
            cv.set(x, y, col)


# ---------------------------------------------------------------------------
# 1. si-tree-round (32 x 48) — 둥근 활엽수 (Celestial Sky-Island Broadleaf)
# ---------------------------------------------------------------------------
def build_si_tree_round(P: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cv = Canvas(32, 48)
    ink = P["ink"]
    fol = P["foliage"]
    teal = P["teal"]
    moss = P["moss"]
    cha = P["cha"]
    wood = P["wood"]
    white = P["white"]
    pink = P["pink"]
    glass = P["glass"]
    stone = P["stone"]

    # 1) 2-tier grounded shadow at base (y=40..46, shifted down-right for UL light)
    shadow_rows = {
        40: (10, 22, ink[1]),
        41: (7, 25, ink[1]),
        42: (6, 26, ink[0]),
        43: (5, 27, ink[0]),
        44: (6, 27, ink[0]),
        45: (8, 25, ink[0]),
        46: (11, 22, ink[1]),
    }
    for y, (x0, x1, col) in shadow_rows.items():
        cv.hspan(x0, x1, y, col)
    for x in (6, 9, 24, 26):
        cv.set(x, 41, ink[0])
    cv.set(27, 45, ink[1])

    # 2) Flared sky-island hardwood trunk, forked limbs & buttress roots (y=26..44)
    for y in range(28, 42):
        cv.set(13, y, wood[1])
        cv.set(14, y, cha[2] if y < 32 else cha[4])
        cv.set(15, y, cha[2] if y < 31 else cha[5])
        cv.set(16, y, cha[1] if y < 31 else cha[3])
        cv.set(17, y, wood[2] if y >= 32 else wood[1])
        cv.set(18, y, wood[0])
    # Visible forked limbs reaching up into boughs (keyaki-style branch architecture)
    for bx, by, c1, c2 in [
        (11, 28, cha[3], wood[1]),
        (12, 29, cha[3], cha[2]),
        (19, 29, wood[1], wood[0]),
        (20, 28, wood[1], wood[0]),
    ]:
        cv.set(bx, by, c1)
        cv.set(bx, by + 1, c2)

    # Sunlit left bark ridge & bark knot
    for y in (33, 34, 35, 38, 39):
        cv.set(14, y, cha[5])
    cv.set(16, 35, wood[1])
    cv.set(15, 36, cha[3])

    # Buttress root flare (y=41..44) + mossy sky-stone pebble
    cv.hspan(11, 13, 42, cha[4])
    cv.hspan(10, 12, 43, cha[3])
    cv.set(10, 44, wood[1])
    cv.hspan(14, 16, 42, cha[4])
    cv.hspan(14, 16, 43, cha[2])
    cv.set(15, 44, wood[1])
    cv.hspan(17, 19, 42, wood[2])
    cv.hspan(18, 20, 43, wood[1])
    cv.set(20, 44, wood[0])
    cv.set(11, 41, moss[3])
    cv.set(12, 41, moss[4])
    cv.set(9, 43, stone[4])
    cv.set(10, 42, stone[5])
    cv.set(19, 41, fol[2])

    # 3) Multi-lobed scalloped broadleaf canopy (distinct wide boughs, NOT an egg oval!)
    dark_bough = [fol[0], fol[0], fol[1], fol[2], fol[3], teal[3]]
    shade_bough = [fol[0], fol[1], fol[2], fol[3], fol[4], teal[4]]
    mid_bough = [fol[0], fol[1], fol[2], fol[3], fol[4], fol[5]]
    sun_bough = [fol[1], fol[2], fol[3], fol[4], fol[5], fol[6]]
    silver_bough = [fol[1], teal[1], teal[2], fol[4], teal[4], fol[6]]

    # Deep rear under-skirt lobes (left, center-back, right — separated so underside is scalloped!)
    paint_leaf_cluster(cv, 7, 23, 5, 5, dark_bough, seed=2)
    paint_leaf_cluster(cv, 24, 23, 5, 5, dark_bough, seed=3)
    paint_leaf_cluster(cv, 15, 25, 6, 4, dark_bough, seed=1)

    # Wide lateral boughs reaching x=2..29 for an authentic spreading broadleaf crown!
    paint_leaf_cluster(cv, 6, 17, 5, 5, sun_bough, seed=4)
    paint_leaf_cluster(cv, 25, 17, 5, 5, shade_bough, seed=5)

    # Mid-lower front bough puff (catches upper-left light on its top curve so lower crown has 3D volume!)
    paint_leaf_cluster(cv, 14, 20, 6, 5, mid_bough, seed=8)
    paint_leaf_cluster(cv, 21, 19, 5, 5, shade_bough, seed=6)

    # Upper-right & upper-left shoulder boughs
    paint_leaf_cluster(cv, 22, 11, 5, 5, silver_bough, seed=7)
    paint_leaf_cluster(cv, 9, 10, 5, 5, sun_bough, seed=11)

    # Distinct top crown puff (centered slightly left-of-center at x=15, y=6)
    paint_leaf_cluster(cv, 15, 6, 5, 4, sun_bough, seed=9)
    # Heart-of-crown sunlit front-upper bough
    paint_leaf_cluster(cv, 14, 13, 6, 5, silver_bough, seed=13)

    # Carve subtle silhouette notches between major boughs so each lobe reads crisply!
    silhouette_notches = [
        (9, 4), (10, 4),          # notch between top crown and upper-left lobe
        (21, 5), (21, 6),         # notch between top crown and upper-right lobe
        (2, 13), (3, 13),         # notch between upper-left and wide-left lobe
        (28, 13), (29, 13),       # notch between upper-right and wide-right lobe
        (10, 28), (11, 28),       # scalloped notch left of trunk
        (20, 28), (21, 28),       # scalloped notch right of trunk
    ]
    for nx, ny in silhouette_notches:
        cv.clear(nx, ny)

    # Crisp internal bough shadow pockets (separates overlapping 3D leaf masses)
    crevices = [
        (10, 14), (11, 15), (12, 15),
        (18, 14), (19, 15), (20, 15),
        (8, 20), (9, 21), (10, 21),
        (18, 21), (19, 22), (20, 21),
        (14, 17), (15, 18),
    ]
    for x, y in crevices:
        cv.set(x, y, fol[1])
        cv.set(x + 1, y + 1, fol[0])

    # Sunlit upper-left leaf platelet highlights on each front/side lobe
    sun_tufts = [
        (13, 2), (14, 2), (15, 2),
        (7, 6), (8, 6), (6, 7),
        (3, 15), (4, 14), (4, 15),
        (12, 10), (13, 10),
        (12, 17), (13, 17),       # lit top of mid-lower front bough!
        (19, 8), (20, 8),
    ]
    for x, y in sun_tufts:
        cv.set(x, y, fol[6])

    # Varied organic 2x2 / diagonal celestial blossoms (ivory-pearl + rose / cyan-aether dew, NO uniform T-stamps!)
    # Style A: 2x2 rounded rosette
    for bx, by, center in [(9, 8, pink[5]), (16, 5, glass[6]), (13, 15, pink[5])]:
        cv.set(bx, by, white[6])
        cv.set(bx + 1, by, center)
        cv.set(bx, by + 1, pink[4] if center == pink[5] else glass[4])
        cv.set(bx + 1, by + 1, white[4])
    # Style B: Petite 2-3px diagonal bud cluster
    for bx, by, accent in [(5, 16, pink[5]), (20, 11, glass[5]), (18, 18, white[5]), (24, 16, pink[4])]:
        cv.set(bx, by, white[6])
        cv.set(bx + 1, by + 1, accent)
        cv.set(bx, by + 1, teal[5])

    return cv.img


# ---------------------------------------------------------------------------
# 2. si-tree-young (16 x 32) — 어린 나무 (Young Sky-Island Sapling)
# ---------------------------------------------------------------------------
def build_si_tree_young(P: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cv = Canvas(16, 32)
    ink = P["ink"]
    fol = P["foliage"]
    teal = P["teal"]
    green = P["green"]
    cha = P["cha"]
    wood = P["wood"]
    white = P["white"]
    cool = P["coolwhite"]
    soil = P["soil"]
    glass = P["glass"]

    # 1) Grounded shadow (y=27..30, shifted right)
    cv.hspan(4, 12, 27, ink[1])
    cv.hspan(3, 13, 28, ink[0])
    cv.hspan(3, 13, 29, ink[0])
    cv.hspan(5, 12, 30, ink[1])

    # 2) Carved alabaster 3/4 elliptical nursery curb ring (y=24..29)
    cv.hspan(5, 10, 24, cool[3])
    cv.set(4, 25, cool[4])
    cv.set(11, 25, cool[1])
    cv.hspan(5, 10, 25, soil[1])
    cv.hspan(5, 10, 26, soil[2])
    cv.set(5, 26, fol[3])
    cv.set(10, 26, fol[2])
    # Front 3/4 alabaster stone collar rim (y=26..29)
    cv.set(3, 26, white[5])
    cv.set(4, 26, white[6])
    cv.set(11, 26, cool[2])
    cv.set(12, 26, cool[1])
    cv.set(4, 27, white[5])
    cv.hspan(5, 8, 27, white[4])
    cv.hspan(9, 10, 27, cool[3])
    cv.set(11, 27, cool[1])
    cv.set(4, 28, cool[3])
    cv.hspan(5, 7, 28, cool[2])
    cv.set(8, 28, cha[5])  # tiny brass keystone clasp
    cv.hspan(9, 10, 28, cool[1])
    cv.set(11, 28, cool[0])
    cv.hspan(5, 10, 29, ink[0])

    # 3) Slender young sapling stem + neat cedar nursery stake (y=16..26)
    for y in range(16, 27):
        cv.set(7, y, cha[5] if y > 18 else cha[3])
        cv.set(8, y, wood[2] if y > 18 else wood[1])
    cv.set(6, 25, cha[4])
    cv.set(6, 26, cha[3])
    cv.set(9, 26, wood[1])

    # Slim cedar support stake at x=9..10 (tucked cleanly beside trunk) + golden tie at y=21
    for y in range(20, 26):
        cv.set(10, y, wood[3] if y < 23 else wood[2])
    cv.set(10, 19, cha[5])
    cv.hspan(7, 10, 21, cha[6])

    # Delicate left & right young branchlets reaching into tufts
    cv.set(6, 17, cha[4])
    cv.set(5, 16, cha[3])
    cv.set(9, 17, wood[1])
    cv.set(10, 16, wood[1])

    # 4) Lively 3-lobe young sapling crown (connected organic sprout crown, y=3..17)
    sapling_shade = [fol[0], fol[1], fol[2], fol[3], fol[4], fol[5]]
    sapling_sun = [fol[1], fol[2], fol[3], fol[4], green[4], fol[6]]

    # Left sunlit branchlet puff & right shaded branchlet puff
    paint_leaf_cluster(cv, 4, 12, 3, 3, sapling_sun, seed=5)
    paint_leaf_cluster(cv, 11, 13, 3, 3, sapling_shade, seed=3)
    # Lower-center connecting foliage pocket
    paint_leaf_cluster(cv, 8, 13, 3, 3, sapling_shade, seed=12)
    # Upper central young crown puff
    paint_leaf_cluster(cv, 8, 8, 4, 4, sapling_sun, seed=9)

    # Crisp connected apical sprout leaves at y=3..5 (no stray detached pixel hook!)
    cv.set(7, 3, fol[6])
    cv.set(8, 3, fol[5])
    cv.set(6, 4, fol[6])
    cv.set(7, 4, fol[6])
    cv.set(8, 4, green[4])
    cv.set(9, 4, fol[4])

    # Crisp leaf notches & internal tuft separation shadows
    cv.clear(3, 8)
    cv.clear(12, 9)
    cv.set(6, 13, fol[1])
    cv.set(9, 11, fol[1])
    cv.set(10, 12, fol[0])
    cv.set(7, 16, fol[1])
    cv.set(8, 16, fol[0])

    # Sky-dew blossom buds
    cv.set(6, 7, white[6])
    cv.set(7, 7, glass[5])
    cv.set(4, 11, white[6])
    cv.set(11, 12, teal[5])

    return cv.img


# ---------------------------------------------------------------------------
# 3. si-wardrobe (32 x 32) — 옷장 (Celestial Sky-Cabin Double Wardrobe)
# ---------------------------------------------------------------------------
def build_si_wardrobe(P: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cv = Canvas(32, 32)
    ink = P["ink"]
    wood = P["wood"]
    dwood = P["darkwood"]
    cha = P["cha"]
    aka = P["aka"]
    blue = P["blue"]
    navy = P["navy"]
    white = P["white"]
    cool = P["coolwhite"]
    glass = P["glass"]
    yellow = P["yellow"]

    # Strict Class-A 3/4 Orthographic Cabinet (vertical outer walls x=5..26, ZERO trapezoid!)
    # 1) Grounded contact shadow (y=28..31, shifted right)
    cv.hspan(6, 28, 28, ink[1])
    cv.hspan(5, 29, 29, ink[0])
    cv.hspan(6, 28, 30, ink[0])
    cv.hspan(8, 27, 31, ink[1])

    # 2) Visible 3/4 Top Plane (y=2..8, 7px deep orthographic top + gilded corners!)
    cv.hspan(5, 26, 2, wood[1])
    for y in range(3, 8):
        cv.set(5, y, wood[1])
        cv.set(26, y, dwood[1])
        for x in range(6, 26):
            if y == 3:
                col = cha[6] if x < 20 else cha[5]
            elif y == 7:
                col = cha[6] if x < 22 else cha[5]
            else:
                if 8 <= x <= 23:
                    if y == 4:
                        col = cha[3]
                    elif y == 5 and x in (11, 19):
                        col = cha[6]  # subtle wood plank sheen
                    elif x < 16:
                        col = cha[5]
                    else:
                        col = cha[4]
                else:
                    col = cha[5] if x < 16 else cha[4]
            cv.set(x, y, col)

    # Gilded brass corner clasps on top plane
    for bx, by in [(6, 3), (7, 3), (6, 4), (25, 3), (24, 3), (25, 4), (6, 7), (25, 7)]:
        cv.set(bx, by, yellow[5] if bx < 16 else cha[6])

    # Projecting crown cornice lip (y=8..9, x=4..27) + eave shadow (y=10)
    cv.set(4, 8, wood[2])
    cv.hspan(5, 19, 8, cha[7])
    cv.hspan(20, 26, 8, cha[6])
    cv.set(27, 8, wood[1])

    cv.set(4, 9, wood[1])
    cv.hspan(5, 15, 9, aka[5])
    cv.hspan(16, 26, 9, cha[4])
    cv.set(27, 9, dwood[1])
    cv.hspan(5, 26, 10, dwood[1])

    # Winged gilded brass & cyan aether crest centered on crown molding (x=12..19, y=7..9)
    cv.set(12, 8, yellow[4])
    cv.set(13, 8, yellow[5])
    cv.set(13, 9, cha[6])
    cv.set(14, 7, cha[7])
    cv.set(14, 8, yellow[5])
    cv.set(14, 9, cha[7])
    cv.set(15, 7, white[6])
    cv.set(16, 7, glass[6])
    cv.set(15, 8, glass[6])
    cv.set(16, 8, glass[4])
    cv.set(15, 9, glass[5])
    cv.set(16, 9, glass[3])
    cv.set(17, 7, cha[6])
    cv.set(17, 8, yellow[5])
    cv.set(17, 9, cha[6])
    cv.set(18, 8, cha[7])
    cv.set(18, 9, cha[5])
    cv.set(19, 8, cha[6])

    # 3) Main Front Body — Twin Hinged Doors (y=11..23, x=5..26, strict vertical outer edges)
    for y in range(11, 24):
        cv.set(5, y, wood[1])
        cv.set(6, y, cha[5])
        cv.set(25, y, cha[3])
        cv.set(26, y, dwood[0])
        for x in range(7, 25):
            cv.set(x, y, cha[4] if x < 16 else cha[3])
        cv.set(15, y, cha[4])
        cv.set(16, y, dwood[1])

    cv.hspan(6, 15, 11, cha[5])
    cv.hspan(17, 25, 11, cha[4])
    cv.hspan(6, 14, 23, cha[3])
    cv.hspan(17, 25, 23, cha[2])

    # Twin recessed celestial royal-blue arched panels (Left x=8..13, Right x=18..23, y=12..22)
    for px0, px1, is_left in [(8, 13, True), (18, 23, False)]:
        for y in range(12, 23):
            for x in range(px0, px1 + 1):
                # Arched upper wooden spandrel corners at (px0, 12) and (px1, 12)
                if y == 12 and x in (px0, px1):
                    col = cha[3] if is_left else cha[2]
                elif y == 12 or x == px0:
                    col = navy[1]
                elif y == 22:
                    col = cha[5] if is_left else cha[4]
                elif x == px1:
                    col = blue[2] if is_left else blue[1]
                else:
                    if y < 16:
                        col = blue[4] if (is_left and x <= px0 + 2) else blue[3]
                    elif y < 20:
                        col = blue[3] if is_left else blue[2]
                    else:
                        col = blue[2] if is_left else navy[2]
                cv.set(x, y, col)

        # Crisp symmetric gilded celestial diamond-wing inlay centered in each door (y=15..19)
        cx_l = px0 + 2  # x=10 or x=20
        cx_r = px0 + 3  # x=11 or x=21
        cv.set(cx_l, 15, yellow[5] if is_left else cha[7])
        cv.set(cx_r, 15, cha[6] if is_left else cha[5])
        cv.set(cx_l - 1, 16, white[5] if is_left else cool[4])
        cv.set(cx_l, 16, glass[6] if is_left else glass[5])
        cv.set(cx_r, 16, glass[4] if is_left else glass[3])
        cv.set(cx_r + 1, 16, white[4] if is_left else cool[3])
        cv.set(cx_l, 17, cha[7] if is_left else cha[6])
        cv.set(cx_r, 17, cha[6] if is_left else cha[5])
        cv.set(cx_l, 19, blue[4] if is_left else blue[3])
        cv.set(cx_r, 19, blue[4] if is_left else blue[3])

    # Brass outer hinges (y=13, y=20) & center door handles (y=16..18)
    for hy in (13, 20):
        cv.set(6, hy, yellow[5])
        cv.set(7, hy, cha[6])
        cv.set(24, hy, cha[5])
        cv.set(25, hy, cha[6])
    for hy, col_l, col_r in [(16, yellow[5], cha[7]), (17, cha[7], cha[6]), (18, cha[5], cha[4])]:
        cv.set(14, hy, col_l)
        cv.set(17, hy, col_r)

    # 4) Lower Linen Drawer (y=24..27) & Carved Bracket Feet (y=28..29)
    cv.set(4, 24, wood[2])
    cv.hspan(5, 16, 24, cha[6])
    cv.hspan(17, 26, 24, cha[5])
    cv.set(27, 24, dwood[1])

    for y in (25, 26):
        cv.set(5, y, wood[1])
        cv.set(6, y, cha[4])
        cv.set(25, y, cha[2])
        cv.set(26, y, dwood[0])
        for x in range(7, 25):
            if x in (15, 16):
                cv.set(x, y, wood[2] if x == 15 else dwood[1])
            else:
                cv.set(x, y, cha[3] if y == 25 else wood[3])
    cv.set(10, 25, yellow[5])
    cv.set(11, 25, cha[6])
    cv.set(20, 25, cha[7])
    cv.set(21, 25, cha[5])

    cv.set(4, 27, wood[1])
    cv.hspan(5, 16, 27, cha[4])
    cv.hspan(17, 26, 27, wood[2])
    cv.set(27, 27, dwood[0])

    # Bracket feet
    cv.hspan(5, 8, 28, cha[5])
    cv.hspan(5, 7, 29, cha[3])
    cv.set(4, 28, wood[1])
    cv.set(4, 29, wood[0])
    cv.set(8, 29, dwood[1])
    cv.hspan(9, 22, 28, dwood[0])
    cv.hspan(23, 26, 28, cha[3])
    cv.hspan(24, 26, 29, wood[2])
    cv.set(23, 29, dwood[1])
    cv.set(27, 28, dwood[0])
    cv.set(27, 29, dwood[0])

    return cv.img


# ---------------------------------------------------------------------------
# 4. si-well (32 x 32) — 돌 우물(지붕) (Alabaster Stone Well with Canopy Roof)
# ---------------------------------------------------------------------------
def build_si_well(P: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cv = Canvas(32, 32)
    ink = P["ink"]
    white = P["white"]
    cool = P["coolwhite"]
    stone = P["stone"]
    tile = P["tile"]
    blue = P["blue"]
    navy = P["navy"]
    cha = P["cha"]
    wood = P["wood"]
    dwood = P["darkwood"]
    straw = P["straw"]
    glass = P["glass"]
    yellow = P["yellow"]

    # 1) Grounded elliptical contact shadow (y=26..30, shifted down-right)
    shadow_spans = {
        26: (5, 27, ink[1]),
        27: (4, 28, ink[0]),
        28: (4, 29, ink[0]),
        29: (6, 28, ink[0]),
        30: (9, 25, ink[1]),
    }
    for y, (x0, x1, col) in shadow_spans.items():
        cv.hspan(x0, x1, y, col)

    # 2) Lower Circular Alabaster Masonry Well Drum + True 3/4 Elliptical Open Mouth (y=16..29)
    plinth = {
        26: (5, 26),
        27: (5, 26),
        28: (7, 24),
        29: (10, 21),
    }
    for y, (x0, x1) in plinth.items():
        for x in range(x0, x1 + 1):
            t = (x - x0) / max(1, x1 - x0)
            if x == x0 or x == x1:
                col = stone[1]
            elif t < 0.3:
                col = cool[4] if y == 26 else cool[3]
            elif t < 0.68:
                col = cool[3] if y == 26 else stone[4]
            else:
                col = stone[2] if y == 26 else stone[1]
            cv.set(x, y, col)

    for y in range(20, 27):
        x0 = 6 if y < 26 else 7
        x1 = 25 if y < 26 else 24
        for x in range(x0, x1 + 1):
            t = (x - 6) / 19.0
            if x in (x0, x1):
                col = stone[1] if x == x0 else stone[0]
            elif y == 23:
                col = cool[2] if t < 0.45 else stone[2]
            else:
                joint = (y < 23 and x in (11, 17, 22)) or (y > 23 and x in (9, 14, 20))
                if joint:
                    col = cool[2] if t < 0.5 else stone[1]
                elif t < 0.25:
                    col = white[5]
                elif t < 0.55:
                    col = white[4] if y in (21, 24) else cool[4]
                elif t < 0.80:
                    col = cool[2]
                else:
                    col = stone[2]
            cv.set(x, y, col)

    # Carved gilded aether keystone emblem on front center masonry (x=15..16, y=24..25)
    cv.set(15, 24, cha[6])
    cv.set(16, 24, cha[5])
    cv.set(15, 25, glass[5])
    cv.set(16, 25, cha[4])

    # True 3/4 Elliptical Well Rim & Glowing Aether Water Mouth (y=16..21)
    rim_outer = {
        16: (9, 22),
        17: (7, 24),
        18: (6, 25),
        19: (6, 25),
        20: (7, 24),
        21: (9, 22),
    }
    water_inner = {
        17: (10, 21),
        18: (8, 23),
        19: (8, 23),
        20: (10, 21),
    }
    for y, (x0, x1) in rim_outer.items():
        for x in range(x0, x1 + 1):
            t = (x - 6) / 19.0
            if x in (x0, x1) and y in (18, 19):
                col = stone[1]
            elif y == 16:
                col = stone[2]
            elif y == 21:
                col = stone[2] if t > 0.65 else cool[3]
            elif y == 20:
                col = white[6] if t < 0.55 else white[4]
            else:
                col = white[5] if t < 0.5 else cool[4]
            cv.set(x, y, col)

    for y, (wx0, wx1) in water_inner.items():
        for x in range(wx0, wx1 + 1):
            if y == 17:
                col = stone[1] if x > 15 else stone[2]
            elif y == 18:
                col = glass[3] if x < 17 else glass[2]
            elif y == 19:
                col = glass[5] if 10 <= x <= 14 else glass[4]
            else:
                col = glass[4] if x < 16 else glass[3]
            cv.set(x, y, col)
    cv.hspan(10, 12, 19, glass[6])
    cv.set(19, 18, glass[5])

    # 3) Support Pillars, Windlass Spindle, Rope Coil, Hand Crank & Hanging Bucket (y=10..20)
    for y in range(10, 20):
        cv.set(6, y, stone[2] if y > 11 else stone[1])
        cv.set(7, y, white[5] if y > 11 else cool[2])
        cv.set(8, y, cool[3] if y > 11 else stone[2])
        cv.set(23, y, cool[4] if y > 11 else stone[2])
        cv.set(24, y, cool[2] if y > 11 else stone[1])
        cv.set(25, y, stone[1] if y > 11 else stone[0])
    for px in (7, 8):
        cv.set(px, 12, cha[6])
        cv.set(px, 19, cha[6])
    for px in (23, 24):
        cv.set(px, 12, cha[5])
        cv.set(px, 19, cha[4])

    # Windlass axle & rope coil (y=13..14)
    cv.hspan(9, 22, 13, cha[5])
    cv.hspan(9, 22, 14, wood[2])
    for rx in range(13, 18):
        cv.set(rx, 13, straw[5] if rx % 2 == 1 else straw[3])
        cv.set(rx, 14, straw[3] if rx % 2 == 1 else straw[2])
    # Hand crank on right post (x=26..27, y=13..16)
    cv.set(26, 13, cha[6])
    cv.set(26, 14, cha[5])
    cv.set(26, 15, cha[5])
    cv.set(27, 15, yellow[5])
    cv.set(27, 16, wood[2])

    # Hanging wooden & brass bucket with crisp dark outline separation (x=13..18, y=15..19)
    cv.set(15, 15, straw[5])
    cv.set(16, 15, straw[2])
    cv.set(13, 17, dwood[1])
    cv.set(18, 17, dwood[0])
    cv.set(13, 18, dwood[1])
    cv.set(18, 18, dwood[0])
    cv.hspan(14, 17, 16, yellow[5])
    cv.set(14, 17, cha[5])
    cv.set(15, 17, glass[6])
    cv.set(16, 17, glass[4])
    cv.set(17, 17, wood[2])
    cv.set(14, 18, cha[5])
    cv.set(15, 18, cha[7])
    cv.set(16, 18, cha[4])
    cv.set(17, 18, wood[1])
    cv.hspan(14, 17, 19, dwood[1])

    # 4) Stepped Celestial Azure Tile Canopy Roof + Front Gable Pediment (y=1..11)
    cv.set(15, 1, glass[6])
    cv.set(16, 1, glass[4])
    cv.set(14, 2, yellow[5])
    cv.set(15, 2, glass[5])
    cv.set(16, 2, glass[3])
    cv.set(17, 2, cha[5])

    # Gilded ridge beam with upturned celestial finials (y=3, x=8..23)
    cv.set(7, 2, yellow[5])
    cv.set(8, 3, cha[6])
    cv.hspan(9, 17, 3, yellow[5])
    cv.hspan(18, 22, 3, cha[6])
    cv.set(23, 3, cha[5])
    cv.set(24, 2, cha[5])

    # Deep 3/4 Hipped Azure Shingle Roof Slope (y=4..9)
    roof_rows = [
        (4, 7, 24),
        (5, 6, 25),
        (6, 5, 26),
        (7, 4, 27),
        (8, 3, 28),
        (9, 3, 28),
    ]
    for y, x0, x1 in roof_rows:
        for x in range(x0, x1 + 1):
            t = (x - x0) / max(1, x1 - x0)
            if x == x0:
                col = tile[2]
            elif x == x1:
                col = navy[0]
            elif x in (x0 + 1, x1 - 1) and y < 9:
                col = cha[6] if x == x0 + 1 else cha[4]
            else:
                rib = (x + (y % 2) * 2) % 4 == 0
                if y == 4:
                    col = tile[5] if t < 0.55 else tile[4]
                elif y in (5, 7):
                    if rib:
                        col = tile[2] if t > 0.5 else tile[3]
                    else:
                        col = tile[5] if t < 0.45 else (blue[3] if t < 0.78 else tile[2])
                else:
                    if rib:
                        col = blue[2] if t > 0.5 else tile[3]
                    else:
                        col = blue[4] if t < 0.4 else (blue[3] if t < 0.75 else blue[2])
            cv.set(x, y, col)

    # Small central celestial gable dormer crest over front eave (x=12..19, y=6..9)
    cv.hspan(14, 17, 6, cha[7])
    cv.set(13, 7, cha[7])
    cv.hspan(14, 17, 7, white[5])
    cv.set(18, 7, cha[5])
    cv.set(12, 8, yellow[5])
    cv.set(13, 8, white[6])
    cv.set(14, 8, white[5])
    cv.set(15, 8, glass[6])
    cv.set(16, 8, glass[4])
    cv.set(17, 8, cool[4])
    cv.set(18, 8, cool[3])
    cv.set(19, 8, cha[5])

    # Scalloped gilded eave trim & fascia (y=9..10) + under-eave shadow (y=11)
    cv.set(2, 9, yellow[5])
    cv.set(29, 9, cha[4])
    cv.set(3, 10, wood[2])
    for x in range(4, 28):
        if x % 3 == 0:
            cv.set(x, 10, cha[5] if x < 18 else cha[4])
        else:
            cv.set(x, 10, cha[7] if x < 17 else cha[5])
    cv.set(28, 10, wood[1])
    cv.hspan(5, 26, 11, navy[0])

    return cv.img


# ---------------------------------------------------------------------------
# 5. si-windsock (16 x 32) — 바람 자루 기둥 (Airship Dock Brass Windsock Mast)
# ---------------------------------------------------------------------------
def build_si_windsock(P: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cv = Canvas(16, 32)
    ink = P["ink"]
    white = P["white"]
    cool = P["coolwhite"]
    stone = P["stone"]
    steel = P["steel"]
    cha = P["cha"]
    wood = P["wood"]
    red = P["red"]
    orange = P["orange"]
    yellow = P["yellow"]
    blue = P["blue"]
    glass = P["glass"]

    # 1) Grounded contact shadow at base (y=28..30, trailing right under windsock)
    cv.hspan(3, 11, 28, ink[1])
    cv.hspan(2, 13, 29, ink[0])
    cv.hspan(3, 12, 30, ink[0])

    # 2) 3/4 Cylindrical Alabaster & Brass Airship Dock Mooring Pedestal (x=2..7, y=22..29)
    cv.hspan(3, 6, 22, white[6])
    cv.set(2, 23, white[5])
    cv.hspan(3, 5, 23, white[6])
    cv.set(6, 23, cool[4])
    cv.set(7, 23, cool[2])
    cv.set(4, 22, cha[7])
    cv.set(5, 22, cha[5])

    for y in range(24, 29):
        if y == 26:
            cv.set(2, y, cha[5])
            cv.set(3, y, yellow[5])
            cv.set(4, y, cha[7])
            cv.set(5, y, cha[6])
            cv.set(6, y, cha[4])
            cv.set(7, y, wood[1])
        else:
            cv.set(2, y, cool[2])
            cv.set(3, y, white[5])
            cv.set(4, y, white[4])
            cv.set(5, y, cool[3])
            cv.set(6, y, stone[3])
            cv.set(7, y, stone[1])
    cv.hspan(3, 6, 29, stone[1])

    # 3) Slender Brushed-Brass Mast + Weathervane Crossbar + Mooring Cleat (x=4..5, y=1..22)
    for y in range(4, 22):
        if y in (6, 12, 17):
            cv.set(4, y, yellow[5])
            cv.set(5, y, cha[5])
        else:
            cv.set(4, y, cha[6] if y % 6 != 0 else steel[5])
            cv.set(5, y, cha[3] if y % 6 != 0 else steel[2])

    # Glowing cyan aether wind-beacon finial & weathervane pointer at top (y=1..4)
    cv.set(4, 1, glass[6])
    cv.set(5, 1, glass[4])
    cv.set(4, 2, glass[5])
    cv.set(5, 2, glass[3])
    cv.set(2, 3, glass[5])   # tiny cyan wind-cup on left vane
    cv.set(3, 3, cha[6])
    cv.set(4, 3, yellow[5])
    cv.set(5, 3, cha[5])
    cv.set(6, 3, cha[7])
    cv.set(7, 3, yellow[5])  # crisp directional arrow tip on right vane

    # Neat brass halyard tie cleat on left/right of lower mast (y=17)
    cv.set(3, 17, cha[6])
    cv.set(6, 17, cha[4])

    # 4) Swivel Arm, 3/4 Open Intake Hoop & Billowing Striped Skyship Windsock (y=5..13, x=6..15)
    cv.set(6, 6, cha[7])
    cv.set(6, 11, cha[4])

    # 3/4 Open Elliptical Brass Intake Hoop (x=6..7, y=5..11) showing dark hollow throat!
    cv.set(7, 5, yellow[5])
    cv.set(6, 7, cha[6])
    cv.set(6, 8, cha[6])
    cv.set(6, 9, cha[5])
    cv.set(6, 10, cha[4])
    cv.set(7, 6, red[1])
    cv.set(7, 7, ink[1])
    cv.set(7, 8, ink[0])
    cv.set(7, 9, ink[1])
    cv.set(7, 10, red[0])
    cv.set(7, 11, cha[5])

    # Billowing tapered conical fabric sock streaming right (x=8..15)
    # Crisp 2px alternating Vermilion-Orange & Cloud-Ivory bands with gentle wave undulation
    sock_columns = [
        (8, 5, 11, "orange"),
        (9, 5, 11, "orange"),
        (10, 6, 11, "white"),
        (11, 6, 12, "white"),
        (12, 7, 12, "orange"),
        (13, 7, 11, "orange"),
        (14, 8, 11, "white"),
        (15, 8, 10, "orange"),
    ]
    for x, yt, yb, kind in sock_columns:
        span = max(1, yb - yt)
        for y in range(yt, yb + 1):
            rel = (y - yt) / span
            if kind == "orange":
                if y == yt:
                    col = orange[5]
                elif rel < 0.45:
                    col = orange[4]
                elif rel < 0.78:
                    col = red[4]
                elif y == yb:
                    col = red[1]
                else:
                    col = red[2]
            else:
                if y == yt:
                    col = white[6]
                elif rel < 0.48:
                    col = white[5]
                elif rel < 0.80:
                    col = cool[3]
                elif y == yb:
                    col = blue[1]
                else:
                    col = blue[3]
            cv.set(x, y, col)

    # Trailing lower ribbon tail tip at (15, 12) for lively wind flutter
    cv.set(14, 12, red[2])
    cv.set(15, 12, orange[4])

    return cv.img


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    palette = load_palette()

    builders = {
        "si-tree-round": (32, 48, build_si_tree_round),
        "si-tree-young": (16, 32, build_si_tree_young),
        "si-wardrobe": (32, 32, build_si_wardrobe),
        "si-well": (32, 32, build_si_well),
        "si-windsock": (16, 32, build_si_windsock),
    }

    for item_id, (w, h, fn) in builders.items():
        img = fn(palette)
        assert img.size == (w, h), f"{item_id}: expected {(w, h)}, got {img.size}"
        out_path = OUT_DIR / f"{item_id}.png"
        img.save(out_path, format="PNG")
        print(f"Wrote {out_path.name} ({w}x{h})")


if __name__ == "__main__":
    main()
