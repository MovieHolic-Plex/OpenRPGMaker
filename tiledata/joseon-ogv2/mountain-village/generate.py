#!/usr/bin/env python3
"""
Pure 1-Pass Carbon Medium Pixel-Art Generator for Joseon/Baram Mountain Village,
Post-Station & Rural Life Objects (tiledata/joseon-ogv2/mountain-village/).

Locked 100% to harness/object-gen-v2/palettes/fable-city.json:
- palette_violations == 0
- alpha_violations == 0 (strictly 0 or 255)
- pure_black (#000000) == 0
- Authentic 3/4 top-down RPG perspective (25-45% top plane visible),
  material-colored dark contours, rich pixel textures, bottom-right contact shadows.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image


HERE = Path(__file__).resolve().parent
PALETTE_PATH = (HERE / "../../../harness/object-gen-v2/palettes/fable-city.json").resolve()
PIECES_DIR = HERE / "pieces"


def hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    s = hx.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, colors in raw["ramps"].items():
        ramp_rgba = [hex_to_rgba(c) for c in colors]
        ramps[name] = ramp_rgba
        for r, g, b, _ in ramp_rgba:
            allowed.add((r, g, b))
    return ramps, allowed


def h2d(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer hash in 0..255 for crisp organic pixel grain."""
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) >> 8) & 0xFF


class Canvas:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def put(self, x: int, y: int, c: tuple[int, int, int, int] | None) -> None:
        if c is None:
            return
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def put_under(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        """Place pixel only if currently transparent (great for contact shadows)."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.put(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.put(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse_under(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.put_under(x, y, c)

    def draw_cobble(
        self,
        cx: int,
        cy: int,
        rx: int,
        ry: int,
        ramp: list[tuple[int, int, int, int]],
        seed: int = 0,
    ) -> None:
        """Sculpted rounded river/mountain stone with top-left highlight & dark crevice rim."""
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                nx = dx / max(1.0, rx + 0.35)
                ny = dy / max(1.0, ry + 0.35)
                d2 = nx * nx + ny * ny
                if d2 > 1.0:
                    continue
                x, y = cx + dx, cy + dy
                if d2 > 0.72:
                    # Outline / underside rim
                    col = ramp[1] if (dx + dy < 0) else ramp[0]
                else:
                    light = -0.55 * nx - 0.65 * ny + (h2d(x, y, seed) / 255.0 - 0.5) * 0.25
                    if light > 0.32:
                        col = ramp[min(len(ramp) - 1, 5)]
                    elif light > 0.05:
                        col = ramp[min(len(ramp) - 1, 4)]
                    elif light > -0.22:
                        col = ramp[3]
                    else:
                        col = ramp[2]
                self.put(x, y, col)


# ==============================================================================
# 1. js-ogv2-mtn-shingle-hut.png (5x5 = 80x80px)
#    산골 너와집·귀틀집 (Shingle roof weighted with river stones, notched log cabin
#    walls, small hanji lattice door, fieldstone foundation, wooden chimney)
# ==============================================================================
def gen_shingle_hut(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(80, 80)
    wood = R["wood"]
    dwood = R["darkwood"]
    cedar = R["cedar"]
    cha = R["cha"]
    stone = R["stone"]
    flag = R["flagstone"]
    kinari = R["kinari"]
    cream = R["cream"]
    straw = R["straw"]
    kuro = R["kuro"]
    moss = R["moss"]
    ink = R["ink"]
    orange = R["orange"]
    red = R["red"]

    # 1) Ground contact shadow (bottom-right offset)
    for y in range(69, 79):
        for x in range(8, 77):
            # Soft rounded shadow footprint
            in_main = (10 <= x <= 74 and 71 <= y <= 77)
            in_step = (29 <= x <= 48 and 73 <= y <= 78)
            in_right = (68 <= x <= 76 and 69 <= y <= 76)
            if in_main or in_step or in_right:
                edge = (x == 74 or x == 76 or y == 77 or y == 78 or x == 10)
                c.put_under(x, y, ink[1] if edge else ink[0])

    # 2) Fieldstone foundation (막돌 기단, y=64..75, x=8..71)
    for y in range(64, 75):
        for x in range(8, 72):
            if (x in (8, 71)) and y in (64, 74):
                continue
            if y == 64:
                c.put(x, y, stone[1])
            elif y == 74:
                c.put(x, y, stone[0])
            elif x == 8:
                c.put(x, y, stone[1])
            elif x == 71:
                c.put(x, y, stone[0])
            else:
                c.put(x, y, stone[2] if (x + y) % 2 == 0 else flag[1])

    # Sculpt individual fitted foundation boulders across 2 courses
    stones_row1 = [(12, 67, 4, 2), (20, 67, 4, 2), (28, 67, 4, 2), (49, 67, 4, 2), (57, 67, 4, 2), (66, 67, 4, 2)]
    stones_row2 = [(11, 71, 3, 2), (17, 71, 4, 2), (25, 71, 4, 2), (51, 71, 4, 2), (59, 71, 4, 2), (67, 71, 3, 2)]
    for idx, (cx, cy, rx, ry) in enumerate(stones_row1 + stones_row2):
        rmp = stone if idx % 2 == 0 else flag
        c.draw_cobble(cx, cy, rx, ry, rmp, seed=idx * 17 + 3)
        # Occasional mountain moss in mortar crevices
        if idx in (0, 4, 7, 10):
            c.put(cx - rx + 1, cy + ry, moss[2])
            c.put(cx - rx + 2, cy + ry, moss[3])

    # Front stone doorstep (섬돌, x=29..46, y=67..76)
    for y in range(67, 76):
        for x in range(29, 47):
            if y == 67 or x == 29:
                c.put(x, y, stone[1])
            elif y == 75 or x == 46:
                c.put(x, y, stone[0])
            elif y in (68, 69):
                c.put(x, y, stone[5] if (h2d(x, y, 9) > 90 and x < 43) else stone[4])
            elif y in (70, 71):
                c.put(x, y, stone[3] if x < 42 else stone[2])
            elif y == 72:
                c.put(x, y, stone[1])  # Lower step riser seam
            elif y == 73:
                c.put(x, y, stone[4] if x < 42 else stone[3])
            else:
                c.put(x, y, stone[2])

    # 3) Stacked notched log cabin walls (귀틀집 통나무 벽, y=42..65, x=10..69)
    # 5 horizontal log courses, 4-5px tall each, with pale mud chinking between courses
    log_courses = [
        (42, 46),
        (47, 51),
        (52, 56),
        (57, 61),
        (62, 65),
    ]
    for ci, (ly0, ly1) in enumerate(log_courses):
        for y in range(ly0, ly1 + 1):
            rel = y - ly0
            for x in range(10, 70):
                n = h2d(x // 3, ci * 7 + rel, 41)
                # Eave shadow on top course
                if ci == 0 and rel <= 2:
                    col = dwood[1] if rel == 0 else dwood[2]
                elif rel == 0:
                    # Mud/lime chinking line + top highlight of log
                    if ci > 0 and (x + ci) % 3 != 0:
                        col = kinari[2] if x > 54 else kinari[3]
                    else:
                        col = wood[5] if n > 150 else wood[4]
                elif rel == 1:
                    col = cedar[4] if (n > 175 and x < 55) else (wood[4] if x < 58 else wood[3])
                elif rel == 2:
                    col = wood[3] if n > 90 else wood[2]
                elif rel == 3:
                    col = wood[2] if x < 56 else dwood[2]
                else:
                    col = dwood[1]
                # Vertical outline of cabin body
                if x == 10:
                    col = dwood[1]
                elif x == 69:
                    col = dwood[0]
                c.put(x, y, col)

        # Interlocking protruding log ends (귀틀 마구리) on left (x=5..12) and right (x=67..74)
        # Alternate slightly in length for authentic hand-hewn carpentry
        lx_start = 5 if ci % 2 == 0 else 6
        rx_end = 74 if ci % 2 == 0 else 73
        cy_mid = (ly0 + ly1) // 2
        # Left log end: short barrel side + circular pale end-grain face
        for y in range(ly0, ly1 + 1):
            for x in range(lx_start, 13):
                dy = abs(y - cy_mid)
                if dy >= 2 and x in (lx_start, lx_start + 1):
                    continue
                if x <= lx_start + 3:
                    # Cut end-grain circle
                    is_rim = (x == lx_start or x == lx_start + 3 or y == ly0 or y == ly1)
                    if is_rim:
                        c.put(x, y, dwood[1])
                    else:
                        c.put(x, y, cedar[6] if (x == lx_start + 1 and y <= cy_mid) else cedar[5])
                else:
                    # Notched neck shadow
                    c.put(x, y, dwood[1] if y == ly1 else (wood[4] if y == ly0 + 1 else wood[2]))

        # Right log end
        for y in range(ly0, ly1 + 1):
            for x in range(67, rx_end + 1):
                dy = abs(y - cy_mid)
                if dy >= 2 and x in (rx_end, rx_end - 1):
                    continue
                if x >= rx_end - 3:
                    is_rim = (x == rx_end or x == rx_end - 3 or y == ly0 or y == ly1)
                    if is_rim:
                        c.put(x, y, dwood[0])
                    else:
                        c.put(x, y, cedar[5] if (x == rx_end - 2 and y <= cy_mid) else cedar[4])
                else:
                    c.put(x, y, dwood[0] if y == ly1 else (wood[3] if y == ly0 + 1 else dwood[2]))

    # Vertical corner lock timber shadow inside the notches
    c.vline(13, 43, 65, dwood[1])
    c.vline(66, 43, 65, dwood[1])

    # 4) Small Hanji lattice door (한지 살창 방문, x=31..44, y=46..65)
    for y in range(46, 66):
        for x in range(31, 45):
            if x in (31, 44) or y in (46, 65):
                c.put(x, y, dwood[0] if (x == 44 or y == 65) else dwood[1])
            elif x in (32, 43) or y in (47, 64):
                # Warm chestnut doorframe (문틀)
                c.put(x, y, cha[4] if (x == 32 or y == 47) else cha[2])
            elif y >= 61:
                # Kickplate bottom wood panel (머름/문하단 판재)
                c.put(x, y, cha[3] if (x + y) % 2 == 0 else wood[3])
            else:
                # Lattice grid over warm creamy hanji paper
                is_muntin = (x in (35, 38, 41)) or (y in (50, 54, 58))
                if is_muntin:
                    c.put(x, y, cha[3])
                else:
                    # Warm lantern glow inside center-lower panes
                    dist_glow = abs(x - 37.5) + abs(y - 55.0)
                    if dist_glow < 4.5:
                        c.put(x, y, orange[5])
                    elif dist_glow < 7.5:
                        c.put(x, y, cream[6])
                    else:
                        c.put(x, y, cream[5] if y < 54 else cream[4])
    # Iron ring handle (문고리) on right side of hanji door
    c.put(41, 55, kuro[1])
    c.put(41, 56, kuro[3])
    c.put(42, 56, kuro[0])

    # 5) Small mountain lattice window (봉창, x=17..25, y=48..56) on left wall
    for y in range(48, 57):
        for x in range(17, 26):
            if x in (17, 25) or y in (48, 56):
                c.put(x, y, dwood[1])
            elif x in (18, 24) or y in (49, 55):
                c.put(x, y, cha[3])
            else:
                if x in (20, 22):
                    c.put(x, y, wood[4])
                else:
                    c.put(x, y, cream[4] if y < 52 else cream[3])

    # Hanging dried corn / mountain herbs bundle under right eave (처마 밑 옥수수·마늘 다발, x=52..62, y=45..56)
    c.hline(51, 63, 45, straw[2])
    for bx, col_top, col_bot in [(53, orange[4], orange[3]), (56, orange[5], orange[4]), (59, cream[5], straw[4]), (61, red[4], red[2])]:
        c.put(bx, 46, straw[4])
        for by in range(47, 55 if bx != 56 else 56):
            c.put(bx, by, col_top if by < 51 else col_bot)
            c.put(bx + 1, by, col_bot if by < 52 else dwood[2])

    # 6) Wooden bark/plank chimney (너와 목제 굴뚝) rising at back-right (x=55..65, y=2..24)
    # Drawn BEFORE lower roof courses or integrated cleanly with roof slope!
    # Wait: let's draw the roof first and then place the chimney emerging out of the upper-right roof slope (y=2..21) with a snug collar!

    # 7) Split-pine shingle roof (너와지붕, x=3..76, y=7..44)
    # 3/4 top-down gabled roof:
    # - Ridge line at y=9..11 (x=9..70)
    # - Short far-side north slope peek at y=6..8 (x=10..69)
    # - Generous south-facing main slope from y=11..43, flaring slightly from x=8..71 at top to x=3..76 at bottom eaves!
    for y in range(6, 9):
        inset = 10 + (8 - y)
        for x in range(inset, 79 - inset):
            if y == 6:
                c.put(x, y, dwood[1])
            else:
                sh_idx = x // 5
                c.put(x, y, wood[2] if sh_idx % 2 == 0 else dwood[3])

    # Main south slope split-pine shingles (6 overlapping courses, y=10..43)
    shingle_rows = [
        (10, 15, 0),
        (15, 21, 2),
        (21, 27, 4),
        (27, 33, 1),
        (33, 38, 3),
        (38, 43, 0),
    ]
    for ri, (ry0, ry1, x_off) in enumerate(shingle_rows):
        for y in range(ry0, ry1 + 1):
            t = (y - 10) / 33.0
            left_x = int(round(8 - 5 * t))
            right_x = int(round(71 + 5 * t))
            rel_y = y - ry0
            row_h = ry1 - ry0

            for x in range(left_x, right_x + 1):
                # Gable bargeboard (박공 풍판) at leftmost & rightmost 2px
                if x == left_x:
                    c.put(x, y, dwood[1])
                    continue
                if x == right_x:
                    c.put(x, y, dwood[0])
                    continue
                if x == left_x + 1:
                    c.put(x, y, wood[5] if rel_y < row_h else dwood[2])
                    continue
                if x == right_x - 1:
                    c.put(x, y, wood[2] if rel_y < row_h else dwood[0])
                    continue

                # Individual split-pine shingle board (5px wide)
                sx = x + x_off
                board_id = sx // 5
                bx = sx % 5
                b_hash = h2d(board_id, ri * 13 + 5, 77)
                px_hash = h2d(x, y, 103)

                # Slight staggered bottom step per shingle (+0 or -1px)
                jag = 1 if (b_hash % 3 == 0 and rel_y == row_h - 1) else 0

                # Choose weathered pine vs warm cedar vs lichen-grey board family
                if b_hash < 85:
                    fam = cedar  # Fresh/warm split pine
                    hi, mid, lo = fam[5], fam[4], fam[2]
                elif b_hash < 185:
                    fam = wood   # Aged brown pine
                    hi, mid, lo = fam[6], fam[4], fam[3]
                else:
                    fam = stone  # Sun-bleached silver-brown bark shingle
                    hi, mid, lo = fam[4], fam[3], dwood[3]

                # Sunlit top-left to shaded bottom-right across roof
                shade_bias = -1 if x > 56 else (1 if (x < 30 and ri < 3) else 0)

                if bx == 0:
                    # Vertical split crack between shingles
                    col = dwood[2] if rel_y < row_h - 1 else dwood[0]
                elif rel_y == row_h or jag:
                    # Thick overlapping shingle butt edge shadow!
                    col = dwood[0] if ri == len(shingle_rows) - 1 else dwood[1]
                elif rel_y == 0:
                    col = dwood[2] if ri > 0 else hi
                elif bx == 1 and rel_y <= 2 and shade_bias >= 0:
                    col = hi
                else:
                    # Vertical wood-grain streak inside shingle
                    if px_hash > 195 and shade_bias >= 0:
                        col = hi
                    elif px_hash < 65 or shade_bias < 0:
                        col = lo
                    else:
                        col = mid
                c.put(x, y, col)

    # Jagged individual shingle tips overhanging at y=44 (처마 끝 너와 단차)
    for x in range(4, 76):
        board_id = x // 5
        bx = x % 5
        if bx in (1, 2, 3) and (board_id % 2 == 0):
            c.put(x, 44, dwood[1])
        else:
            c.put(x, 44, dwood[0] if 10 <= x <= 69 else None)

    # Ridge beam & split-log cap (용마루 눌림목, y=8..10, x=8..71)
    for x in range(8, 72):
        if x in (8, 71):
            c.put(x, 8, dwood[1])
            c.put(x, 9, cedar[5])
            c.put(x, 10, dwood[0])
        else:
            c.put(x, 8, cedar[5] if x % 7 != 0 else dwood[2])
            c.put(x, 9, wood[5] if h2d(x, 9, 12) > 90 else wood[4])
            c.put(x, 10, dwood[1])

    # Horizontal wind-weight poles (눌림목 / 길마가지) across roof at y=20..21 and y=32..33
    for py, lx, rx in [(20, 7, 72), (32, 5, 74)]:
        for x in range(lx, rx + 1):
            # Skip chimney footprint on upper pole
            if py == 20 and 55 <= x <= 66:
                continue
            if x in (lx, rx):
                c.put(x, py, cedar[5])
                c.put(x, py + 1, dwood[1])
            else:
                # Rope tie every 14px
                if (x - lx) % 14 in (4, 5):
                    c.put(x, py, straw[4])
                    c.put(x, py + 1, straw[2])
                else:
                    c.put(x, py, cedar[4] if x < 54 else wood[4])
                    c.put(x, py + 1, dwood[1])

    # River stones weighting down the shingles (너와지붕 돌멩이, iconic detail!)
    roof_stones = [
        # Along upper pole & ridge
        (16, 18, 3, 2, stone), (28, 18, 3, 2, flag), (41, 18, 3, 2, stone), (50, 19, 2, 2, flag),
        # Mid-slope scattered river cobbles
        (22, 25, 3, 2, flag), (35, 25, 2, 2, stone), (47, 25, 3, 2, stone), (67, 26, 2, 2, flag),
        # Along lower pole
        (13, 30, 3, 2, stone), (25, 30, 3, 2, flag), (38, 30, 3, 2, stone),
        (51, 30, 3, 2, flag), (63, 30, 3, 2, stone),
        # Near lower eaves
        (19, 37, 2, 2, flag), (44, 37, 3, 2, stone), (58, 37, 2, 2, stone),
    ]
    for idx, (cx, cy, rx, ry, rmp) in enumerate(roof_stones):
        # Soft drop shadow on bottom-right of each stone on the roof
        for sx in range(cx - rx + 1, cx + rx + 2):
            c.put(sx, cy + ry + 1, dwood[0])
        c.draw_cobble(cx, cy, rx, ry, rmp, seed=200 + idx * 11)
        if idx % 4 == 1:
            c.put(cx - 1, cy, moss[3])

    # 8) Wooden plank/bark chimney (굴뚝, x=56..65, y=2..21) emerging through upper-right roof
    # 3/4 top rim (y=2..6) showing hollow dark soot flue + wooden board walls (y=6..20)
    for y in range(2, 22):
        for x in range(56, 66):
            if y <= 6:
                # 3/4 top opening of wooden box flue
                if y == 2 or y == 6 or x == 56 or x == 65:
                    c.put(x, y, dwood[1] if (x < 65 and y < 6) else dwood[0])
                elif y == 3 or x == 57:
                    c.put(x, y, cedar[4])
                elif x == 64 or y == 5:
                    c.put(x, y, wood[3])
                else:
                    # Deep soot-blackened flue interior
                    c.put(x, y, kuro[0] if x > 59 else kuro[1])
            else:
                # Vertical boarded chimney shaft (left 6px lit front face, right 4px shaded side)
                if x == 56:
                    c.put(x, y, dwood[1])
                elif x == 65:
                    c.put(x, y, dwood[0])
                elif y == 21:
                    # Clay/stone flashing collar where chimney meets shingles
                    c.put(x, y, stone[2] if x < 62 else stone[1])
                elif y in (10, 16):
                    # Wooden binding collar / peg band
                    c.put(x, y, cha[4] if x < 62 else cha[2])
                else:
                    if x in (59, 62):
                        c.put(x, y, dwood[2])  # Vertical board seam
                    elif x < 62:
                        # Slight soot darkening near top
                        c.put(x, y, kuro[2] if (y == 7 and x in (58, 60)) else (wood[4] if h2d(x, y, 55) > 90 else wood[3]))
                    else:
                        c.put(x, y, dwood[2] if y > 8 else kuro[1])
    # Cast shadow of chimney onto roof shingles to its bottom-right (x=66..69, y=13..22)
    for y in range(13, 23):
        for x in range(66, min(71, 66 + (y - 11) // 2 + 1)):
            c.put(x, y, dwood[0])

    return c


# ==============================================================================
# 2. js-ogv2-mtn-charcoal-kiln.png (4x3 = 64x48px)
#    산촌 흙 숯가마 & 장작더미 (Domed mud-and-stone charcoal kiln with glowing
#    arched hearth mouth, stacked split firewood logs, straw charcoal sacks)
# ==============================================================================
def gen_charcoal_kiln(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(64, 48)
    soil = R["soil"]
    earth = R["earth"]
    cha = R["cha"]
    stone = R["stone"]
    flag = R["flagstone"]
    ibushi = R["ibushi"]
    kuro = R["kuro"]
    wood = R["wood"]
    dwood = R["darkwood"]
    cedar = R["cedar"]
    cream = R["cream"]
    straw = R["straw"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]
    ink = R["ink"]

    # 1) Ground contact shadow + soot/ash apron in front of hearth
    c.ellipse_under(24, 37, 21, 9, ink[0])
    c.ellipse_under(50, 38, 12, 7, ink[0])
    c.ellipse_under(9, 40, 7, 5, ink[0])
    for y in range(38, 46):
        for x in range(14, 34):
            d = ((x - 23.5) / 9.5) ** 2 + ((y - 41.5) / 4.2) ** 2
            if d <= 1.0:
                n = h2d(x, y, 31)
                if d < 0.35:
                    # Warm orange hearth bounce on ash floor
                    c.put(x, y, soil[3] if n > 120 else orange[1])
                elif d < 0.72:
                    c.put(x, y, ibushi[2] if n > 110 else kuro[2])
                else:
                    c.put(x, y, kuro[0])

    # 2) Domed baked-mud & stone charcoal kiln (황토 돌 숯가마, x=4..42, y=4..40)
    # Sculpted 3D ellipsoid dome in 3/4 view: sunlit upper-left baked clay crown,
    # cracked ochre/terracotta mud plaster, and rough fieldstone retaining skirt around base
    cx_k, cy_k = 23.0, 23.5
    rx_k, ry_k = 18.5, 17.5
    for y in range(5, 41):
        for x in range(4, 43):
            nx = (x - cx_k) / rx_k
            # Flatten bottom skirt slightly in 3/4 view
            ny = (y - cy_k) / (ry_k if y < cy_k else 15.5)
            d2 = nx * nx + ny * ny
            if d2 > 1.0:
                continue

            n = h2d(x, y, 88)
            # Outer material-colored contour
            if d2 > 0.87:
                c.put(x, y, soil[0] if (nx + ny > 0) else soil[1])
                continue

            # Lower retaining wall ring (stone skirt around y >= 27 or outer lower flanks)
            skirt_line = 27 + int(4.0 * (1.0 - nx * nx))
            if y >= skirt_line - 3:
                c.put(x, y, stone[2] if (x + y) % 2 == 0 else flag[2])
            else:
                # 3D clay dome directional lighting from top-left (-0.55, -0.65)
                light = -0.55 * nx - 0.68 * ny + (n / 255.0 - 0.5) * 0.22
                # Subtle baked-earth crack lines
                is_crack = (
                    (x + y * 2) % 17 == 0 and 10 <= y <= 24 and 11 <= x <= 34 and n > 120
                ) or ((x * 2 - y) % 19 == 0 and 12 <= y <= 25 and n > 140)
                if is_crack:
                    col = soil[2] if light > 0 else soil[1]
                elif light > 0.42:
                    col = soil[5] if n > 90 else cream[2]
                elif light > 0.16:
                    col = earth[3] if n > 120 else soil[4]
                elif light > -0.12:
                    col = soil[3] if n > 100 else cha[4]
                elif light > -0.36:
                    col = soil[2]
                else:
                    col = soil[1]
                c.put(x, y, col)

    # Rear-top clay smoke chimney hole (배연 구멍, x=17..23, y=4..9) with soot collar
    for y in range(4, 10):
        for x in range(17, 24):
            dx = (x - 20.0) / 3.2
            dy = (y - 6.5) / 2.6
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if y == 4 or d2 > 0.58:
                    c.put(x, y, kuro[2] if y <= 6 else soil[1])
                else:
                    c.put(x, y, kuro[0] if y >= 6 else kuro[1])

    # Fieldstone buttress boulders around kiln skirt (돌 축대)
    kiln_stones = [
        (8, 28, 3, 2), (11, 33, 3, 2), (14, 36, 3, 2),
        (38, 28, 3, 2), (36, 33, 3, 2), (33, 36, 3, 2),
        (7, 23, 2, 2), (39, 23, 2, 2),
    ]
    for idx, (scx, scy, srx, sry) in enumerate(kiln_stones):
        c.draw_cobble(scx, scy, srx, sry, stone if idx % 2 == 0 else flag, seed=300 + idx * 9)

    # 3) Arched stone hearth mouth (불문 / 아궁이, x=15..31, y=23..40) with glowing embers!
    # Stone arch voussoirs around opening
    arch_stones = [
        (23, 24, 3, 2),  # Keystone (soot-stained)
        (19, 25, 3, 2), (27, 25, 3, 2),
        (17, 29, 2, 2), (29, 29, 2, 2),
        (16, 33, 2, 2), (30, 33, 2, 2),
        (16, 37, 2, 2), (30, 37, 2, 2),
    ]
    for idx, (scx, scy, srx, sry) in enumerate(arch_stones):
        rmp = ibushi if idx < 3 else stone
        c.draw_cobble(scx, scy, srx, sry, rmp, seed=400 + idx * 7)
    # Soot darkening right above arch keystone
    for x in range(20, 27):
        c.put(x, 22, kuro[1] if 21 <= x <= 25 else soil[1])
        c.put(x, 23, kuro[0] if 22 <= x <= 24 else kuro[2])

    # Deep arched fire tunnel + glowing charcoal bed (x=18..28, y=26..39)
    for y in range(26, 40):
        half_w = 5 if y >= 30 else int(round(math.sqrt(max(0.0, 25.0 - (30 - y) ** 2 * 1.4))))
        for x in range(23 - half_w, 23 + half_w + 1):
            if abs(x - 23) == half_w or y == 26:
                c.put(x, y, kuro[0])
                continue
            # Upper vault is smoky dark brick/soot; lower bed is incandescent red-orange-gold coals!
            n = h2d(x, y, 505)
            if y <= 29:
                c.put(x, y, red[0] if y == 29 else kuro[0])
            elif y <= 31:
                c.put(x, y, red[2] if abs(x - 23) <= 2 else red[1])
            elif y <= 34:
                if abs(x - 23) <= 2 and n > 80:
                    c.put(x, y, orange[4] if n > 170 else orange[3])
                else:
                    c.put(x, y, red[3] if n > 100 else red[2])
            elif y <= 37:
                # White-gold & bright orange glowing charcoal chunks
                if (x + y) % 3 == 0:
                    c.put(x, y, kuro[1])  # Dark silhouette of a glowing charcoal log chunk!
                elif abs(x - 23) <= 2:
                    c.put(x, y, yellow[5] if n > 150 else yellow[4])
                elif abs(x - 23) <= 3:
                    c.put(x, y, orange[4])
                else:
                    c.put(x, y, red[3])
            else:
                # Stone hearth threshold sill warmed by firelight
                c.put(x, y, orange[2] if abs(x - 23) <= 2 else stone[2])

    # 4) Stacked split oak firewood pile (참나무 장작더미, x=42..60, y=12..34)
    # 3/4 top receding bark logs (y=12..20) + front circular/half-round cut ends (y=19..33)
    # Back/top receding logs (slanted slightly up-left to down-right in 3/4)
    for row_x in range(44, 59, 3):
        for t in range(0, 8):
            lx = row_x - t // 2
            ly = 19 - t
            c.put(lx, ly, dwood[1])
            c.put(lx + 1, ly, wood[4] if t < 5 else wood[5])
            c.put(lx + 2, ly, wood[3] if t < 6 else dwood[2])
            c.put(lx + 3, ly, dwood[1])

    # Packed front face of cut firewood log ends (4 staggered tiers, y=19..33, x=43..59)
    log_tiers = [
        (20, [45, 48, 51, 54, 57]),
        (23, [44, 47, 50, 53, 56, 58]),
        (26, [44, 47, 50, 53, 56, 58]),
        (29, [43, 46, 49, 52, 55, 58]),
        (32, [43, 46, 49, 52, 55, 58]),
    ]
    for ty, xs in log_tiers:
        for lx in xs:
            # 3x3 cut log face with dark bark rim & pale heartwood core
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    px_x, px_y = lx + dx, ty + dy
                    if abs(dx) == 1 and abs(dy) == 1:
                        c.put(px_x, px_y, dwood[1])
                    elif dy == 1 or dx == 1:
                        c.put(px_x, px_y, dwood[2] if (dx + dy == 1) else dwood[0])
                    elif dx == 0 and dy == 0:
                        c.put(px_x, px_y, cream[4] if (lx + ty) % 2 == 0 else cedar[6])
                    else:
                        c.put(px_x, px_y, cedar[5])

    # Two upright wooden retaining stakes holding the firewood stack (x=42 and x=59)
    for sx in (42, 59):
        for sy in range(16, 35):
            c.put(sx, sy, wood[4] if sx == 42 else wood[3])
            c.put(sx + 1, sy, dwood[1] if sx == 42 else dwood[0])
        c.put(sx, 15, cedar[5])

    # 5) Woven straw charcoal sacks (숯섬 / 숯가마니)
    # Left sack (leaning by kiln, x=4..13, y=30..43) — open top showing glossy black charcoal!
    # Right foreground sacks (x=44..57, y=31..45)
    def draw_charcoal_sack(x0: int, y0: int, w: int, h: int, open_top: bool, seed: int) -> None:
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                # Rounded sack corners
                if (y in (y0, y0 + h - 1)) and (x in (x0, x0 + w - 1)):
                    continue
                is_edge = (
                    x == x0 or x == x0 + w - 1 or y == y0 or y == y0 + h - 1
                )
                if open_top and y <= y0 + 4 and x0 + 1 <= x <= x0 + w - 2:
                    # Glossy lump charcoal mound inside open straw collar!
                    if y == y0 + 4:
                        c.put(x, y, straw[4] if x < x0 + w - 3 else straw[2])  # Rolled straw rim
                    else:
                        ch = h2d(x, y, seed + 9)
                        c.put(x, y, kuro[5] if ch > 210 else (kuro[3] if ch > 140 else (kuro[1] if ch > 60 else kuro[0])))
                    continue
                if is_edge:
                    c.put(x, y, straw[0] if (x == x0 + w - 1 or y == y0 + h - 1) else straw[1])
                else:
                    # Rope binding bands across sack
                    if y in (y0 + h // 2 - 1, y0 + h - 4):
                        c.put(x, y, wood[3] if (x % 2 == 0) else straw[2])
                    else:
                        weave = (x + y) % 2 == 0
                        shade = (x > x0 + (w * 2) // 3) or (y > y0 + h - 3)
                        if shade:
                            c.put(x, y, straw[2] if weave else straw[1])
                        else:
                            c.put(x, y, straw[4] if weave else straw[3])

    draw_charcoal_sack(4, 30, 10, 13, open_top=True, seed=11)
    draw_charcoal_sack(43, 32, 9, 13, open_top=True, seed=22)
    # Tied closed sack leaning beside it
    draw_charcoal_sack(51, 33, 9, 12, open_top=False, seed=33)
    # Top tied straw knot on closed sack
    c.hline(54, 56, 32, straw[4])
    c.hline(53, 57, 33, straw[3])

    return c


# ==============================================================================
# 3. js-ogv2-mtn-herb-rack.png (3x2 = 48x32px)
#    약초 건조대 & 멍석 (Woven straw mat with red/green/golden drying medicinal
#    herbs + A-frame bamboo drying rack with hanging herb bundles)
# ==============================================================================
def gen_herb_rack(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(48, 32)
    straw = R["straw"]
    cream = R["cream"]
    wood = R["wood"]
    dwood = R["darkwood"]
    cedar = R["cedar"]
    foliage = R["foliage"]
    moss = R["moss"]
    midori = R["midori"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]
    cha = R["cha"]
    ink = R["ink"]

    # 1) Ground contact shadow beneath straw mat & rear bamboo feet
    for y in range(15, 31):
        for x in range(3, 46):
            if 4 <= x <= 45 and 16 <= y <= 30:
                c.put_under(x, y, ink[0])

    # 2) Large woven rice-straw mat (멍석, x=3..44, y=13..29) in 3/4 top-down
    # Slightly trapezoidal / rounded braided border for crisp 3/4 perspective
    for y in range(13, 30):
        inset = 1 if y <= 15 else 0
        lx = 3 + inset
        rx = 44 - inset
        for x in range(lx, rx + 1):
            if (y in (13, 29)) and (x in (lx, rx)):
                continue
            # Dark outer material contour
            if y == 13 or x == lx:
                c.put(x, y, straw[1])
            elif y == 29 or x == rx:
                c.put(x, y, straw[0])
            elif y == 14 or y == 28 or x == lx + 1 or x == rx - 1:
                # Braided straw rope border (멍석 굵은 테두리)
                twist = (x + y) % 3
                if y == 28 or x == rx - 1:
                    c.put(x, y, straw[3] if twist == 0 else straw[2])
                else:
                    c.put(x, y, cream[4] if twist == 0 else straw[4])
            else:
                # Herringbone straw weave interior
                pat = ((x // 2) + y) % 3
                n = h2d(x, y, 61)
                if pat == 0:
                    c.put(x, y, straw[5] if (n > 150 and x < 34) else straw[4])
                elif pat == 1:
                    c.put(x, y, straw[3])
                else:
                    c.put(x, y, straw[4] if n > 110 else straw[2])

    # Corner tie loops on mat (멍석 귀 매듭)
    for kx, ky in [(3, 28), (44, 28), (4, 14), (43, 14)]:
        c.put(kx, ky, straw[3])

    # Cast shadow from overhead hanging herbs onto back half of mat (y=15..19, x=9..38)
    for y in range(15, 20):
        for x in range(10, 38):
            if (x // 4) % 2 == 0 and y <= 18:
                c.put(x, y, straw[1] if (x + y) % 2 == 0 else straw[2])

    # 3) Sorted medicinal herbs drying on the straw mat (y=17..27)
    # (A) Left pile (x=6..17, y=18..26): Crimson dried chili / goji / jujube (붉은 약재·구기자·대추)
    for y in range(18, 27):
        for x in range(6, 18):
            dx = (x - 11.5) / 5.8
            dy = (y - 22.2) / 4.2
            if dx * dx + dy * dy <= 1.0:
                n = h2d(x, y, 71)
                if dx * dx + dy * dy > 0.78 and (dx + dy > 0.2):
                    c.put(x, y, red[0])  # Contact shadow of berries on mat
                elif n > 215:
                    c.put(x, y, foliage[3])  # Tiny green calyx stem accent
                elif n > 155:
                    c.put(x, y, red[4] if y < 23 else orange[3])
                elif n > 85:
                    c.put(x, y, red[3])
                else:
                    c.put(x, y, red[2] if y < 24 else red[1])

    # (B) Center round bamboo winnowing tray (대나무 채반, x=19..29, y=18..27) filled with pale ginseng/peony roots
    for y in range(18, 28):
        for x in range(19, 30):
            dx = (x - 24.0) / 5.3
            dy = (y - 22.5) / 4.5
            d2 = dx * dx + dy * dy
            if d2 <= 1.05:
                if d2 > 0.72:
                    # Raised woven bamboo rim of tray
                    if dy > 0.3 or dx > 0.5:
                        c.put(x, y, dwood[1] if d2 > 0.9 else cedar[2])
                    else:
                        c.put(x, y, cedar[5] if (x + y) % 2 == 0 else cedar[4])
                else:
                    # Sliced white/golden medicinal roots (도라지·인삼·작약 절편)
                    n = h2d(x, y, 72)
                    if n > 165:
                        c.put(x, y, cream[6])
                    elif n > 105:
                        c.put(x, y, yellow[4] if (x + y) % 3 == 0 else cream[4])
                    elif n > 55:
                        c.put(x, y, cedar[5])
                    else:
                        c.put(x, y, straw[2])

    # (C) Right pile (x=31..41, y=18..26): Aromatic mountain mugwort & angelica leaves (산당귀·약쑥)
    for y in range(18, 27):
        for x in range(31, 42):
            dx = (x - 36.0) / 5.5
            dy = (y - 22.2) / 4.2
            if dx * dx + dy * dy <= 1.0:
                n = h2d(x, y, 73)
                if dx * dx + dy * dy > 0.78 and (dx + dy > 0.2):
                    c.put(x, y, foliage[0])
                elif n > 180:
                    c.put(x, y, foliage[5] if (x + y) % 2 == 0 else moss[4])
                elif n > 110:
                    c.put(x, y, foliage[4] if y < 23 else moss[3])
                elif n > 55:
                    c.put(x, y, foliage[3])
                else:
                    c.put(x, y, foliage[1])

    # 4) A-frame bamboo drying rack (대나무 약초 건조대, x=4..43, y=1..20)
    # Back legs (slanted inward toward top y=2) + Front legs (reaching down to y=20 at mat sides)
    # Draw back legs first so hanging bundles sit cleanly in between!
    def draw_bamboo_pole(x0: int, y0: int, x1: int, y1: int, bright: bool) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            px_x = int(round(x0 + (x1 - x0) * s / steps))
            px_y = int(round(y0 + (y1 - y0) * s / steps))
            is_node = (s % 5 == 2)
            hi = moss[4] if bright else moss[3]
            sh = moss[1] if bright else foliage[0]
            if is_node:
                hi = straw[4]
            c.put(px_x, px_y, hi)
            c.put(px_x + 1, px_y, sh)

    # Left & right rear A-frame legs
    draw_bamboo_pole(7, 2, 10, 15, bright=False)
    draw_bamboo_pole(39, 2, 36, 15, bright=False)

    # Upper rear bamboo crossbar (y=3..4, x=5..42)
    for x in range(5, 43):
        is_node = (x % 7 == 3)
        c.put(x, 3, straw[4] if is_node else moss[4])
        c.put(x, 4, moss[1] if not is_node else moss[2])

    # Hanging bundles from rear crossbar (y=5..13)
    rear_bundles = [
        (12, moss[4], moss[2], foliage[1]),
        (17, red[4], red[2], red[0]),
        (22, cream[5], straw[4], straw[2]),
        (27, foliage[4], foliage[2], foliage[0]),
        (32, cha[5], cha[3], dwood[1]),
    ]
    for bx, c_hi, c_mid, c_lo in rear_bundles:
        c.put(bx, 4, straw[5])  # Twine tie
        c.put(bx, 5, straw[3])
        for by in range(6, 13):
            spread = 1 if by >= 8 else 0
            for dx in range(-spread, spread + 2):
                if by == 12 and dx in (-1, 2) and (bx + dx) % 2 == 0:
                    continue
                col = c_hi if dx <= 0 and by < 10 else (c_mid if dx <= 0 else c_lo)
                c.put(bx + dx, by, col)

    # Lower front bamboo crossbar (3/4 forward bar at y=7..8, x=4..43)
    for x in range(4, 44):
        is_node = (x % 7 == 0)
        c.put(x, 7, cream[4] if is_node else moss[5])
        c.put(x, 8, moss[2])

    # Hanging foreground herb bundles from front bar (y=8..16, staggered between rear bundles!)
    front_bundles = [
        (9, red[5], red[3], red[1]),         # Dried red berries/peppers
        (15, foliage[5], foliage[3], foliage[1]),  # Green mountain herbs
        (20, yellow[4], straw[4], wood[2]),   # Golden dried roots / chrysanthemum
        (25, moss[5], midori[4], midori[1]),  # Sage / mugwort bundle
        (30, red[4], orange[3], red[1]),      # Jujube / schisandra cluster
        (35, cream[6], cream[4], straw[2]),   # White ginseng root bundle
    ]
    for bx, c_hi, c_mid, c_lo in front_bundles:
        c.put(bx, 7, straw[5])  # Hemp twine knot over front bamboo bar
        c.put(bx, 8, straw[4])
        for by in range(9, 16):
            spread = 1 if by >= 11 else 0
            for dx in range(-spread, spread + 2):
                if by == 15 and (dx == -spread or dx == spread + 1):
                    continue  # Tapered leafy/root tips!
                col = c_hi if (dx <= 0 and by <= 12) else (c_mid if dx <= 0 else c_lo)
                c.put(bx + dx, by, col)

    # Front A-frame bamboo legs (drawn in front of bars at left x=4..8 and right x=39..43)
    draw_bamboo_pole(7, 2, 4, 20, bright=True)
    draw_bamboo_pole(39, 2, 42, 20, bright=True)

    # Hemp rope cross-lashings at top apexes (x=6..8, y=2..4 and x=38..40, y=2..4)
    for ax in (6, 38):
        for dy in range(2, 5):
            c.put(ax + 1, dy, straw[5] if dy == 2 else straw[4])
            c.put(ax + 2, dy, straw[3])
        # Short crossed bamboo tips poking 1px above apex
        c.put(ax, 1, moss[4])
        c.put(ax + 3, 1, moss[3])

    return c


# ==============================================================================
# 4. js-ogv2-mtn-rope-bridge.png (5x3 = 80x48px)
#    산골 절벽 출렁다리 (Wooden suspension plank bridge with thick hemp rope
#    handrails and twin timber anchor posts at left & right ends)
#    Walkable row y=1 (y=16..31) aligned cleanly to the wide 3/4 plank walkway!
# ==============================================================================
def gen_rope_bridge(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(80, 48)
    wood = R["wood"]
    dwood = R["darkwood"]
    cedar = R["cedar"]
    cha = R["cha"]
    straw = R["straw"]
    cream = R["cream"]
    stone = R["stone"]
    flag = R["flagstone"]
    moss = R["moss"]
    ink = R["ink"]

    def sag(x: int) -> int:
        """Gentle natural suspension catenary sag (0px at ends, +3px at center x=39.5)."""
        t = (x - 39.5) / 31.5
        t = max(-1.0, min(1.0, t))
        return int(round(3.2 * (1.0 - t * t)))

    # 1) Ground / cliff-edge anchor shadows & suspended bridge drop shadow
    c.ellipse_under(8, 17, 7, 4, ink[0])
    c.ellipse_under(72, 17, 7, 4, ink[0])
    c.ellipse_under(8, 39, 8, 5, ink[0])
    c.ellipse_under(72, 39, 8, 5, ink[0])
    for x in range(11, 69):
        sy = 33 + sag(x)
        c.put_under(x, sy, ink[0])
        c.put_under(x, sy + 1, ink[1] if x % 2 == 0 else ink[0])

    # 2) Rear cliff stone cairns & rear twin timber anchor posts (y=2..21, x=4..11 & x=68..75)
    for idx, (scx, scy) in enumerate([(5, 16), (10, 17), (69, 17), (74, 16)]):
        c.draw_cobble(scx, scy, 3, 2, stone if idx % 2 == 0 else flag, seed=600 + idx)

    def draw_anchor_post(x0: int, y0: int, y1: int, seed: int) -> None:
        """Heavy peeled pine anchor post (5px wide) with 3/4 cut top & coiled hemp rope wrap."""
        w = 5
        for y in range(y0, y1 + 1):
            for x in range(x0, x0 + w):
                if y == y0 and x in (x0, x0 + w - 1):
                    continue
                if y == y0:
                    c.put(x, y, dwood[1])
                elif y in (y0 + 1, y0 + 2):
                    # 3/4 oval cut log top
                    if x in (x0, x0 + w - 1):
                        c.put(x, y, dwood[1])
                    else:
                        c.put(x, y, cedar[6] if (x == x0 + 1 and y == y0 + 1) else cedar[5])
                elif y == y0 + 3:
                    c.put(x, y, dwood[2] if x not in (x0, x0 + w - 1) else dwood[0])
                elif y0 + 5 <= y <= y0 + 9:
                    # Thick coiled hemp rope lashing around post!
                    if x == x0:
                        c.put(x, y, straw[1])
                    elif x == x0 + w - 1:
                        c.put(x, y, dwood[0])
                    else:
                        twist = (x + y) % 2 == 0
                        c.put(x, y, cream[4] if (x == x0 + 1 and twist) else (straw[4] if twist else straw[2]))
                else:
                    if x == x0:
                        c.put(x, y, dwood[1])
                    elif x == x0 + w - 1:
                        c.put(x, y, dwood[0])
                    elif x == x0 + 1:
                        c.put(x, y, wood[5] if h2d(x, y, seed) > 80 else cedar[4])
                    elif x == x0 + 2:
                        c.put(x, y, wood[4])
                    else:
                        c.put(x, y, wood[2])

    # Back-left & back-right anchor posts (y=2..19)
    draw_anchor_post(5, 2, 19, seed=610)
    draw_anchor_post(70, 2, 19, seed=620)
    # Angled guy-ropes anchoring posts back onto cliff edge (x=1..5 and x=74..78)
    c.line(1, 15, 5, 7, straw[3])
    c.line(2, 15, 5, 8, dwood[1])
    c.line(78, 15, 74, 7, straw[3])
    c.line(77, 15, 74, 8, dwood[1])
    c.draw_cobble(2, 16, 2, 2, flag, seed=625)
    c.draw_cobble(77, 16, 2, 2, flag, seed=626)

    # 3) Rear handrail rope + vertical hanger ropes (y=6..18, behind/framing upper edge of deck)
    for x in range(9, 71):
        ry = 6 + sag(x)
        # Vertical knotted support rope every 6px down to rear plank edge
        if (x - 12) % 6 == 0 and 11 <= x <= 68:
            deck_top = 15 + sag(x)
            for vy in range(ry + 2, deck_top + 1):
                c.put(x, vy, straw[3] if vy % 2 == 0 else straw[2])
                c.put(x + 1, vy, dwood[1])
        # Braided 2px thick rear hemp handrail cable
        c.put(x, ry, cream[4] if x % 3 == 0 else straw[4])
        c.put(x, ry + 1, straw[2] if x % 2 == 0 else dwood[2])

    # 4) Main longitudinal underside support cables (주 버팀 밧줄 2줄)
    for x in range(6, 74):
        s = sag(x)
        # Upper underside cable & lower underside cable visible in the 1px gaps between planks
        for cy in (16 + s, 29 + s):
            c.put(x, cy, straw[3])
            c.put(x, cy + 1, dwood[1])

    # 5) 3/4 Wooden suspension plank walkway (나무 발판 13장, x=8..71, y=15..32)
    # Centered right along walkable row y=1 (y=16..31)!
    # Each plank is 4px wide with a 1px gap showing the suspension ropes underneath,
    # 13px deep 3/4 top surface + 3px thick front vertical plank edge!
    plank_xs = list(range(9, 70, 5))  # 13 planks: 9..12, 14..17, ..., 69..72 -> let's fit 9..70 cleanly
    plank_xs = [9 + i * 5 for i in range(12)] + [69]  # 12 planks x 4px + end sill
    for pi, px0 in enumerate(range(9, 69, 5)):  # 12 planks: x=9..12, 14..17, ..., 64..67 + end 69..71
        pw = 4 if px0 < 64 else 5
        p_seed = h2d(pi, 19, 701)
        # Slight natural height jitter (0 or 1px) + weathered plank variation
        y_jit = 1 if pi in (4, 8) else 0
        top_y = 15 + sag(px0 + 1) + y_jit
        front_y = top_y + 13  # 13px of crisp 3/4 top walkable surface!
        bot_y = front_y + 3   # 3px front plank thickness!

        # Pick warm pine vs aged cedar vs repaired lighter plank (plank #7 is a fresh cedar replacement!)
        if pi == 7:
            rmp = cedar
            hi_c, mid_c, lo_c = rmp[5], rmp[4], rmp[3]
        elif p_seed > 130:
            rmp = wood
            hi_c, mid_c, lo_c = rmp[6], rmp[5], rmp[4]
        else:
            rmp = cha
            hi_c, mid_c, lo_c = rmp[6], wood[4], wood[3]

        for y in range(top_y, bot_y + 1):
            for dx in range(pw):
                x = px0 + dx
                if y == top_y:
                    # Back bevel outline of plank
                    c.put(x, y, dwood[1])
                elif y < front_y:
                    # 3/4 Top walkable plank face
                    if dx == 0:
                        c.put(x, y, hi_c if y < front_y - 2 else mid_c)
                    elif dx == pw - 1:
                        c.put(x, y, dwood[2] if y > top_y + 1 else mid_c)
                    else:
                        g = h2d(x, y, 710 + pi)
                        # Wood grain & peg nails near top/bottom rope seats
                        if y in (top_y + 2, front_y - 2) and dx == 1:
                            c.put(x, y, dwood[2])  # Rope lashing / treenail peg
                        elif g > 190:
                            c.put(x, y, hi_c)
                        elif g < 65:
                            c.put(x, y, lo_c)
                        else:
                            c.put(x, y, mid_c)
                elif y == front_y:
                    # Crisp front top-lip highlight / bevel
                    c.put(x, y, hi_c if dx < pw - 1 else wood[3])
                elif y < bot_y:
                    # 3D front vertical thickness of plank!
                    c.put(x, y, wood[2] if dx < pw - 1 else dwood[1])
                else:
                    # Dark underside contour of plank
                    c.put(x, y, dwood[0])

    # Threshold timber sills at left (x=6..8) and right (x=69..72) cliff approaches
    for sx0, sx1 in [(6, 8), (69, 72)]:
        for y in range(15, 31):
            for x in range(sx0, sx1 + 1):
                if y in (15, 30):
                    c.put(x, y, dwood[0])
                elif y >= 28:
                    c.put(x, y, dwood[2])
                else:
                    c.put(x, y, wood[4] if (x + y) % 2 == 0 else cedar[3])

    # 6) Front handrail rope + vertical knotted drop ropes + Front twin anchor posts!
    # Vertical drop-ropes from front handrail cable down to front edge of planks
    for x in range(11, 69):
        ry = 20 + sag(x)
        if (x - 11) % 6 == 0:
            front_edge = 28 + sag(x)
            for vy in range(ry + 2, front_edge + 2):
                c.put(x, vy, straw[4] if vy % 2 == 0 else straw[2])
                c.put(x + 1, vy, dwood[1])
            # Rope knot on front plank edge
            c.put(x, front_edge + 1, cream[4])

    # Thick braided front hemp handrail cable (y=20..22 + sag, spanning between front posts)
    for x in range(8, 72):
        ry = 20 + sag(x)
        c.put(x, ry - 1, dwood[1] if x % 3 == 1 else None)
        c.put(x, ry, cream[5] if x % 3 == 0 else straw[4])
        c.put(x, ry + 1, straw[3] if x % 2 == 0 else straw[2])
        c.put(x, ry + 2, dwood[0])

    # Front cliff stone cairns & front twin timber anchor posts (x=4..9, y=15..40 & x=70..75, y=15..40)
    draw_anchor_post(4, 15, 39, seed=630)
    draw_anchor_post(71, 15, 39, seed=640)
    # Guy-ropes & stone cairns anchoring the front posts firmly at bottom-left & bottom-right
    c.line(1, 37, 4, 23, straw[4])
    c.line(2, 37, 4, 24, dwood[1])
    c.line(78, 37, 75, 23, straw[3])
    c.line(77, 37, 75, 24, dwood[1])
    for idx, (scx, scy, rmp) in enumerate([
        (3, 39, stone), (8, 40, flag), (12, 39, stone),
        (68, 39, flag), (72, 40, stone), (76, 39, flag),
    ]):
        c.draw_cobble(scx, scy, 3, 2, rmp, seed=650 + idx)
        if idx in (1, 4):
            c.put(scx - 1, scy, moss[3])
            c.put(scx, scy + 1, moss[2])

    return c


# ==============================================================================
# 5. js-ogv2-mtn-post-stable.png (5x4 = 80x64px)
#    역참 목조 마구간 & 여물통 (Open-front thatched-roof wooden horse shelter,
#    timber stall dividers, golden hay bales, hollowed wooden water trough)
# ==============================================================================
def gen_post_stable(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(80, 64)
    straw = R["straw"]
    cream = R["cream"]
    wood = R["wood"]
    dwood = R["darkwood"]
    cedar = R["cedar"]
    cha = R["cha"]
    stone = R["stone"]
    flag = R["flagstone"]
    glass = R["glass"]
    steel = R["steel"]
    yellow = R["yellow"]
    orange = R["orange"]
    earth = R["earth"]
    ink = R["ink"]

    # 1) Ground contact shadow under shelter floor, pillars, and front troughs
    for y in range(47, 62):
        for x in range(6, 76):
            in_barn = (7 <= x <= 74 and 47 <= y <= 55)
            in_trough1 = (14 <= x <= 48 and 54 <= y <= 61)
            in_trough2 = (51 <= x <= 68 and 53 <= y <= 60)
            if in_barn or in_trough1 or in_trough2:
                c.put_under(x, y, ink[0])

    # 2) Stable interior floor (packed earth + golden straw bedding, x=8..71, y=38..52)
    for y in range(38, 53):
        for x in range(8, 72):
            n = h2d(x, y, 801)
            # Stall straw bedding in left stall (11..37) and right stall (42..67)
            in_straw = (11 <= x <= 37 or 42 <= x <= 67) and y <= 50
            if in_straw and (n > 85 or y < 46):
                if y < 42:
                    c.put(x, y, straw[2] if n > 140 else straw[1])  # Shaded back straw
                else:
                    c.put(x, y, straw[4] if n > 170 else (straw[3] if n > 100 else straw[2]))
            else:
                c.put(x, y, earth[1] if (x + y) % 2 == 0 else dwood[3])

    # 3) Shaded rear timber wall & stall equipment (x=8..71, y=26..41)
    for y in range(26, 42):
        for x in range(8, 72):
            if x in (8, 71):
                c.put(x, y, dwood[0])
            elif y <= 28:
                c.put(x, y, dwood[0])  # Deep eave shadow under thatch
            else:
                # Vertical plank wall in shadow
                if x % 4 == 0:
                    c.put(x, y, dwood[1])
                else:
                    c.put(x, y, dwood[3] if (y > 32 and h2d(x, y, 805) > 120) else dwood[2])

    # Wall-mounted wooden hay manger rack in left bay (건초 구유 시렁, x=15..32, y=29..36)
    c.hline(15, 32, 30, wood[4])
    c.hline(15, 32, 35, wood[3])
    for mx in range(16, 32, 2):
        for my in range(31, 35):
            c.put(mx, my, wood[4] if mx % 4 == 0 else straw[4])  # Hay peeking between wooden bars!
            if mx + 1 <= 31:
                c.put(mx + 1, my, straw[3] if my < 34 else straw[2])

    # Hanging leather saddle/bridle & iron horseshoe in right bay (말안장·고삐·편자, x=46..63, y=29..38)
    # Iron horseshoe on beam
    for hx, hy in [(47, 30), (49, 30), (47, 31), (49, 31), (48, 32)]:
        c.put(hx, hy, steel[4] if hx == 47 else steel[3])
    # Hanging leather harness / saddle blanket on wooden peg (x=54..62, y=30..38)
    c.hline(54, 61, 30, wood[5])
    for y in range(31, 38):
        for x in range(55, 61):
            if x in (55, 60) and y >= 36:
                continue
            c.put(x, y, cha[5] if (x <= 57 and y <= 34) else (cha[4] if y < 36 else cha[2]))
    c.vline(57, 31, 39, straw[4])  # Hanging coiled lead rope

    # 4) Bound hay bales inside left stall (건초 더미, x=12..28, y=37..48) & water bucket in right stall
    def draw_hay_bale(x0: int, y0: int, w: int, h: int, seed: int) -> None:
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                if (y in (y0, y0 + h - 1)) and (x in (x0, x0 + w - 1)):
                    continue
                if x == x0 or y == y0:
                    c.put(x, y, straw[1])
                elif x == x0 + w - 1 or y == y0 + h - 1:
                    c.put(x, y, dwood[1])
                elif x in (x0 + w // 3, x0 + (w * 2) // 3):
                    # Twine binding cords
                    c.put(x, y, wood[3] if y < y0 + h // 2 else wood[2])
                elif y <= y0 + 2:
                    # 3/4 sunlit top of hay bale
                    c.put(x, y, cream[4] if h2d(x, y, seed) > 150 else straw[5])
                else:
                    n = h2d(x, y, seed)
                    c.put(x, y, straw[4] if n > 140 else (yellow[3] if n > 90 else straw[3]))

    draw_hay_bale(12, 39, 10, 8, seed=810)
    draw_hay_bale(21, 40, 9, 8, seed=811)
    draw_hay_bale(15, 35, 9, 6, seed=812)  # Top stacked hay bale!

    # Coopered wooden bucket in right stall (나무 물동이, x=59..66, y=41..49)
    for y in range(41, 50):
        for x in range(59, 67):
            if y in (41, 49) and x in (59, 66):
                continue
            if y in (41, 42):
                if x in (59, 66):
                    c.put(x, y, dwood[1])
                else:
                    c.put(x, y, glass[3] if 61 <= x <= 64 and y == 42 else cedar[4])
            elif y in (44, 47):
                c.put(x, y, steel[2] if x < 65 else steel[1])  # Iron barrel hoops
            else:
                c.put(x, y, dwood[1] if x in (59, 66) else (cedar[4] if x < 63 else wood[3]))

    # 5) 3/4 Stall divider rails & 3 main upright timber pillars on granite plinths!
    # Center wooden stall partition receding from front center post (x=38..41, y=38..52) to back wall
    for y in range(34, 49):
        c.put(39, y, wood[4] if y % 4 != 0 else dwood[2])
        c.put(40, y, wood[2])
    # Side fence rails at left (x=8..11) and right (x=68..71)
    for sx in (8, 38, 68):
        # Granite plinth stone (주춧돌, y=50..54)
        c.draw_cobble(sx + 1, 52, 3, 2, stone, seed=820 + sx)
        # Heavy square timber post (y=26..51)
        for y in range(26, 52):
            c.put(sx, y, dwood[1])
            c.put(sx + 1, y, wood[5] if y > 28 else dwood[2])
            c.put(sx + 2, y, wood[4] if y > 28 else dwood[1])
            c.put(sx + 3, y, dwood[0])
        # Diagonal knee braces under front lintel beam (까치발 보강목)
        if sx in (8, 38):
            c.line(sx + 3, 31, sx + 7, 27, wood[4])
            c.line(sx + 3, 32, sx + 7, 28, dwood[1])
        if sx in (38, 68):
            c.line(sx, 31, sx - 4, 27, wood[3])
            c.line(sx, 32, sx - 4, 28, dwood[1])

    # Horizontal front lintel beam right under thatch eaves (도리/보, y=26..28, x=7..72)
    for x in range(7, 73):
        c.put(x, 26, dwood[1])
        c.put(x, 27, wood[4] if x < 60 else wood[3])
        c.put(x, 28, dwood[0])

    # 6) Thick golden-brown thatched roof (역참 초가지붕 / 이엉, x=3..76, y=2..26)
    # 3/4 perspective: braided straw ridge roll (용마름, y=2..6) + bundled thatch courses + shaggy 3D eaves!
    for y in range(5, 26):
        t = (y - 5) / 20.0
        lx = int(round(9 - 6 * t))
        rx = int(round(70 + 6 * t))
        for x in range(lx, rx + 1):
            if x == lx:
                c.put(x, y, straw[1])
                continue
            if x == rx:
                c.put(x, y, dwood[0])
                continue

            n = h2d(x, y, 850)
            # Woven straw rope hold-down grid (새끼줄 얽기) at y=11, 17, 22 and every 10px horizontally
            is_rope_h = y in (11, 17)
            is_rope_v = ((x - lx) % 11 == 5) and (6 <= y <= 22)

            if y >= 23:
                # Thick shaggy 3D cut straw eave lip (처마 두께 단면)!
                if y == 23:
                    c.put(x, y, cream[4] if x % 2 == 0 else straw[4])
                elif y == 24:
                    c.put(x, y, straw[2] if (x + n) % 2 == 0 else wood[3])
                else:
                    # Ragged straw fringe overhang
                    c.put(x, y, dwood[1] if x % 3 != 0 else straw[1])
            elif is_rope_h or is_rope_v:
                c.put(x, y, cream[4] if (x + y) % 2 == 0 else straw[3])
            else:
                # Layered straw thatch courses (vertical straw stalk texture!)
                stalk = h2d(x, y // 3, 855)
                right_shade = -1 if x > 58 else (1 if (x < 34 and y < 15) else 0)
                if stalk > 185 and right_shade >= 0:
                    c.put(x, y, straw[5] if y < 16 else straw[4])
                elif stalk > 110:
                    c.put(x, y, straw[4] if right_shade >= 0 else straw[3])
                elif stalk > 55:
                    c.put(x, y, straw[3] if right_shade >= 0 else cedar[3])
                else:
                    c.put(x, y, straw[2] if right_shade >= 0 else straw[1])

    # Braided ridge roll cap (용마름, x=8..71, y=2..6)
    for y in range(2, 7):
        for x in range(8, 72):
            if y == 2 and x in (8, 71):
                continue
            if y == 2 or x == 8:
                c.put(x, y, straw[1])
            elif x == 71 or y == 6:
                c.put(x, y, dwood[1] if x == 71 else straw[2])
            else:
                # Chevron braided ridge pattern
                chev = (x + (y - 3)) % 4
                if chev in (0, 1):
                    c.put(x, y, cream[5] if y == 3 and x < 55 else straw[5])
                else:
                    c.put(x, y, straw[3] if y == 5 else straw[4])

    # 7) Foreground hollowed wooden water trough (통나무 구유·여물통, x=15..46, y=48..59)
    # Crisp 3/4 top rim showing sparkling cool mountain water + thick carved log front!
    for y in range(48, 60):
        for x in range(15, 47):
            if (y in (48, 59)) and (x in (15, 46)):
                continue
            if y == 48 or x == 15:
                c.put(x, y, dwood[1])
            elif y == 59 or x == 46:
                c.put(x, y, dwood[0])
            elif 49 <= y <= 53:
                # 3/4 Top plane of trough: 2px thick wooden rim around clear blue water!
                if x in (16, 17, 44, 45) or y == 49:
                    c.put(x, y, cedar[5] if (y == 49 or x == 16) else cha[4])
                elif y == 53:
                    c.put(x, y, cha[5] if x < 42 else cha[4])  # Front wooden rim lip
                else:
                    # Cool clean water inside trough with diagonal glint!
                    if (x + y * 2) in (122, 123, 134, 135) and y <= 51:
                        c.put(x, y, glass[6])  # Crisp water surface sparkle
                    elif y == 50:
                        c.put(x, y, glass[3] if x < 20 else glass[4])
                    else:
                        c.put(x, y, glass[5] if (x + y) % 3 != 0 else glass[4])
            else:
                # Carved round log front face of trough (y=54..58) with wooden chock feet
                if x in (19, 20, 41, 42) and y >= 55:
                    c.put(x, y, dwood[2] if x in (20, 42) else wood[4])  # Saddle support blocks
                elif y == 54:
                    c.put(x, y, wood[5] if h2d(x, y, 880) > 90 else cha[4])
                elif y <= 56:
                    c.put(x, y, wood[4] if x < 42 else wood[3])
                else:
                    c.put(x, y, wood[2] if y == 57 else dwood[1])

    # Smaller round fodder tub with chopped hay/beans on right front (여물 바가지/통, x=52..65, y=49..58)
    for y in range(49, 59):
        for x in range(52, 66):
            if (y in (49, 58)) and (x in (52, 53, 64, 65)):
                continue
            if y == 49 or x == 52:
                c.put(x, y, dwood[1])
            elif y == 58 or x == 65:
                c.put(x, y, dwood[0])
            elif y <= 53:
                if x in (53, 64) or y == 53:
                    c.put(x, y, cha[4])
                else:
                    # Chopped golden fodder / oats inside!
                    n = h2d(x, y, 890)
                    c.put(x, y, yellow[4] if n > 160 else (straw[5] if n > 90 else straw[3]))
            elif y == 55:
                c.put(x, y, steel[2])  # Iron hoop around fodder tub
            else:
                c.put(x, y, wood[4] if (x < 61 and y == 54) else wood[2])

    return c


# ==============================================================================
# 6. js-ogv2-mtn-oxcart.png (4x2 = 64x32px)
#    조선 짐 실은 우마차 (Two-wheeled traditional wooden cart loaded with rice sacks
#    & timber crates, spoked wooden wheels, front pulling shafts, 3/4 top deck)
# ==============================================================================
def gen_oxcart(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(64, 32)
    wood = R["wood"]
    dwood = R["darkwood"]
    cedar = R["cedar"]
    cha = R["cha"]
    straw = R["straw"]
    cream = R["cream"]
    kuro = R["kuro"]
    steel = R["steel"]
    orange = R["orange"]
    ink = R["ink"]

    # 1) Solid ground contact shadow under cart bed, wheels, and front shaft prop
    for y in range(25, 31):
        for x in range(4, 61):
            in_cart = (5 <= x <= 45 and 26 <= y <= 30)
            in_wheel = (16 <= x <= 35 and 25 <= y <= 31)
            in_shaft = (45 <= x <= 60 and 27 <= y <= 30)
            if in_cart or in_wheel or in_shaft:
                c.put_under(x, y, ink[0] if y < 30 else ink[1])

    # 2) Far-side (back) spoked wheel peek at top (y=2..5, x=20..30) for genuine 3/4 axle depth!
    for y in range(2, 6):
        for x in range(20, 31):
            dx = (x - 25.0) / 5.2
            dy = (y - 6.0) / 4.2
            d2 = dx * dx + dy * dy
            if 0.55 <= d2 <= 1.05:
                c.put(x, y, kuro[1] if d2 > 0.8 else dwood[3])

    # 3) Far-side pulling shaft & wooden ox yoke (멍에와 뒤쪽 끌채, x=42..60, y=10..25)
    # Far shaft (slightly higher & receding in 3/4: y=11..14 -> y=14..17)
    c.line(42, 11, 58, 14, dwood[1])
    c.line(42, 12, 58, 15, wood[4])
    c.line(42, 13, 58, 16, dwood[2])

    # 4) 3/4 Wooden cart deck & rear slatted side-rail (x=3..44, y=6..23)
    # Slatted back rail along y=5..9
    c.hline(4, 43, 5, dwood[1])
    c.hline(4, 43, 6, wood[5])
    for sx in range(5, 44, 5):
        c.vline(sx, 6, 10, wood[4])
        c.vline(sx + 1, 6, 10, dwood[2])

    # Visible 3/4 wooden plank deck floor (y=8..19, x=4..44) around/under cargo
    for y in range(8, 20):
        for x in range(4, 45):
            if x in (4, 44):
                c.put(x, y, dwood[1])
            elif y % 3 == 0:
                c.put(x, y, dwood[2])  # Longitudinal floorboard seam
            else:
                c.put(x, y, wood[4] if (x + y) % 2 == 0 else wood[3])

    # 5) Loaded Cargo on the 3/4 Cart Bed:
    # (A) Left side (x=6..24, y=3..18): 3 plump woven rice straw sacks (쌀가마니) stacked in 3/4!
    def draw_rice_sack(x0: int, y0: int, w: int, h: int, seed: int) -> None:
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                if (y in (y0, y0 + h - 1)) and (x in (x0, x0 + w - 1)):
                    continue
                if x == x0 or y == y0:
                    c.put(x, y, straw[1])
                elif x == x0 + w - 1 or y == y0 + h - 1:
                    c.put(x, y, dwood[1])
                elif x in (x0 + 3, x0 + w - 4):
                    # Tight straw rope bands cinching the sack!
                    c.put(x, y, wood[3] if y > y0 + 2 else straw[3])
                elif y <= y0 + 2:
                    # Sunlit 3/4 top surface of rice sack
                    c.put(x, y, cream[5] if (x + y) % 2 == 0 else straw[5])
                else:
                    weave = (x + y) % 2 == 0
                    if y >= y0 + h - 2:
                        c.put(x, y, straw[2] if weave else straw[1])
                    else:
                        c.put(x, y, straw[4] if weave else straw[3])
        # Straw ear knots at left/right ends
        c.put(x0 - 1, y0 + h // 2, straw[4])
        c.put(x0 + w, y0 + h // 2, straw[2])

    draw_rice_sack(6, 9, 10, 8, seed=901)
    draw_rice_sack(15, 9, 10, 8, seed=902)
    draw_rice_sack(9, 3, 12, 8, seed=903)  # Upper stacked rice sack!

    # (B) Right-center of bed (x=26..42, y=5..18): Nailed pine cargo crates (목재 궤짝 2개)
    def draw_crate(x0: int, y0: int, w: int, h: int, top_h: int) -> None:
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                # Iron corner brackets
                is_corner = (x in (x0, x0 + 1, x0 + w - 2, x0 + w - 1)) and (
                    y in (y0, y0 + top_h, y0 + h - 1)
                )
                if x in (x0, x0 + w - 1) or y in (y0, y0 + h - 1):
                    c.put(x, y, kuro[1] if is_corner else dwood[1])
                elif y < y0 + top_h:
                    # 3/4 Top lid of crate!
                    c.put(x, y, cedar[6] if (y == y0 + 1 and x < x0 + w - 2) else (cedar[4] if y % 2 == 0 else cedar[5]))
                elif y == y0 + top_h:
                    c.put(x, y, cedar[6] if not is_corner else kuro[2])  # Front rim bevel
                else:
                    # Front planked crate face + diagonal brace
                    if (x - x0) == (y - (y0 + top_h)) + 1:
                        c.put(x, y, cedar[5])  # Diagonal wooden crate batten
                    elif y % 2 == 0:
                        c.put(x, y, cedar[4] if x < x0 + w - 3 else cedar[3])
                    else:
                        c.put(x, y, wood[4] if x < x0 + w - 3 else wood[3])

    draw_crate(25, 5, 10, 12, top_h=4)
    draw_crate(34, 8, 9, 10, top_h=3)

    # Diagonal hemp tie-down rope lashed tightly over both rice sacks and crates!
    c.line(8, 17, 20, 4, orange[4])
    c.line(20, 4, 33, 17, orange[4])
    c.line(27, 17, 39, 8, straw[5])

    # 6) Front cart side-rail & heavy chassis beam (y=17..22, x=3..45)
    # Slatted low front rail (y=15..18)
    c.hline(4, 44, 16, cedar[5])
    c.hline(4, 44, 17, wood[3])
    for sx in range(5, 44, 5):
        c.put(sx, 18, wood[5])
        c.put(sx + 1, 18, dwood[1])
    # Heavy side frame beam (멍에보 / 장틀, y=19..22, x=3..45)
    for x in range(3, 46):
        if x in (3, 45):
            c.put(x, 19, cedar[5])
            c.put(x, 20, wood[4])
            c.put(x, 21, dwood[0])
        else:
            c.put(x, 19, wood[5] if x % 6 != 0 else kuro[2])  # Iron bolt studs every 6px
            c.put(x, 20, wood[3])
            c.put(x, 21, dwood[1])
            c.put(x, 22, dwood[0])

    # Dark undercarriage axle block beneath bed
    for y in range(23, 26):
        for x in range(12, 36):
            if 18 <= x <= 32 or y == 23:
                c.put(x, y, dwood[0] if y == 25 else dwood[1])

    # 7) Near pulling shaft, curved wooden ox yoke (멍에), and wooden support prop leg (x=44..61, y=14..28)
    # Near shaft extending from front of chassis (x=44, y=19..21) to (x=61, y=21..23)
    for dx in range(0, 18):
        sx = 44 + dx
        sy = 19 + dx // 7
        c.put(sx, sy, dwood[1])
        c.put(sx, sy + 1, cedar[5] if dx < 14 else cedar[6])
        c.put(sx, sy + 2, wood[3])
        c.put(sx, sy + 3, dwood[0])

    # Curved wooden ox yoke crossbar (멍에) connecting far shaft (57, 14) to near shaft (59, 21)
    yoke_pts = [(56, 12), (57, 13), (57, 14), (58, 15), (58, 16), (59, 17), (59, 18), (59, 19), (59, 20), (58, 21)]
    for yx, yy in yoke_pts:
        c.put(yx - 1, yy, dwood[1])
        c.put(yx, yy, cha[5] if yy < 18 else cha[4])
        c.put(yx + 1, yy, cha[3])
        c.put(yx + 2, yy, dwood[0])
    # Rope lashing knots where yoke meets both shafts
    for kx, ky in [(57, 14), (58, 15), (58, 20), (59, 21)]:
        c.put(kx, ky, cream[4])

    # Small wooden prop stand under near shaft (받침 다리, x=50..52, y=22..28) so cart rests naturally!
    for py in range(22, 29):
        c.put(50, py, dwood[1])
        c.put(51, py, wood[4] if py < 27 else wood[2])
        c.put(52, py, dwood[0])

    # 8) Prominent Front Spoked Wooden Wheel (전통 나무 수레바퀴, cx=24, cy=21, r=9px, y=12..30)!
    wcx, wcy = 24, 21
    # First clear/darken wheel interior shadow slightly so spokes read unmistakably!
    for y in range(wcy - 9, wcy + 10):
        for x in range(wcx - 9, wcx + 10):
            dist = math.hypot(x - wcx, y - wcy)
            if dist <= 9.35:
                if dist >= 7.8:
                    # Outer forged-iron tire rim (쇠테)
                    c.put(x, y, kuro[3] if (x - wcx + y - wcy < -2) else (kuro[1] if y < wcy + 6 else kuro[0]))
                elif dist >= 6.2:
                    # Thick wooden felloe ring (바퀴 테두리 나무)
                    light = -(x - wcx) - (y - wcy)
                    c.put(x, y, cedar[5] if light > 3 else (wood[4] if light > -4 else wood[2]))
                elif dist >= 5.3:
                    # Inner dark bevel of wooden rim
                    c.put(x, y, dwood[1])
                elif dist > 2.4:
                    # Open gaps between spokes: show dark undercarriage / shadow behind wheel!
                    if y <= 22:
                        c.put(x, y, dwood[1] if y < 20 else dwood[0])
                    else:
                        c.put(x, y, ink[0] if y >= 26 else (0, 0, 0, 0))

    # Draw 8 crisp wooden spokes (바퀴살: N, S, E, W + 4 diagonals)
    spoke_dirs = [
        (0, -1), (0, 1), (-1, 0), (1, 0),
        (-1, -1), (1, -1), (-1, 1), (1, 1),
    ]
    for sdx, sdy in spoke_dirs:
        for step in range(2, 7):
            if sdx != 0 and sdy != 0 and step >= 5:
                continue
            sx = wcx + sdx * step
            sy = wcy + sdy * step
            c.put(sx, sy, cedar[5] if (sdx + sdy <= 0) else wood[4])

    # Protruding 3D wooden axle hub & iron linchpin (바퀴통과 비녀장, r <= 2.4)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) == 2 and abs(dy) == 2:
                continue
            hx, hy = wcx + dx, wcy + dy
            if abs(dx) == 2 or abs(dy) == 2:
                c.put(hx, hy, dwood[0] if (dx + dy > 0) else dwood[1])
            elif dx == 0 and dy == 0:
                c.put(hx, hy, steel[5])  # Bright iron linchpin cap
            elif dx == 1 and dy == 1:
                c.put(hx, hy, kuro[2])
            else:
                c.put(hx, hy, cedar[5] if (dx + dy <= 0) else wood[3])

    return c


def validate_canvas(name: str, c: Canvas, allowed: set[tuple[int, int, int]]) -> dict[str, int]:
    pv = 0
    av = 0
    pure_black = 0
    opaque = 0
    for y in range(c.h):
        for x in range(c.w):
            r, g, b, a = c.get(x, y)
            if a == 0:
                continue
            if a != 255:
                av += 1
            opaque += 1
            if (r, g, b) == (0, 0, 0):
                pure_black += 1
            if (r, g, b) not in allowed:
                pv += 1
    assert pv == 0, f"{name}: palette_violations={pv}"
    assert av == 0, f"{name}: alpha_violations={av}"
    assert pure_black == 0, f"{name}: pure_black={pure_black}"
    return {"w": c.w, "h": c.h, "opaque": opaque, "pv": pv, "av": av, "black": pure_black}


def main() -> None:
    ramps, allowed = load_palette()
    PIECES_DIR.mkdir(parents=True, exist_ok=True)

    targets = [
        ("js-ogv2-mtn-shingle-hut.png", gen_shingle_hut),
        ("js-ogv2-mtn-charcoal-kiln.png", gen_charcoal_kiln),
        ("js-ogv2-mtn-herb-rack.png", gen_herb_rack),
        ("js-ogv2-mtn-rope-bridge.png", gen_rope_bridge),
        ("js-ogv2-mtn-post-stable.png", gen_post_stable),
        ("js-ogv2-mtn-oxcart.png", gen_oxcart),
    ]

    for filename, fn in targets:
        canvas = fn(ramps)
        stats = validate_canvas(filename, canvas, allowed)
        out_path = PIECES_DIR / filename
        canvas.img.save(out_path, format="PNG")
        print(
            f"[OK] {filename:32s} {stats['w']:2d}x{stats['h']:2d} "
            f"opaque={stats['opaque']:4d} pv={stats['pv']} av={stats['av']} black={stats['black']}"
        )


if __name__ == "__main__":
    main()
