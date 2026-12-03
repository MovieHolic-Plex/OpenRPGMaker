#!/usr/bin/env python3
"""
Pure 1-Pass Carbon Medium Pixel-Art Generator for Baram-ui Nara Hunting-Dungeon &
Biome Landmarks (tiledata/joseon-ogv2/biomes-props/).

Locked 100% to harness/object-gen-v2/palettes/fable-city.json:
- palette_violations == 0
- alpha_violations == 0 (strictly 0 or 255)
- pure_black (#000000) == 0
- Authentic 3/4 top-down Joseon RPG perspective (25-45% top plane visible),
  warm material-colored selective contours, rich pixel textures, bottom-right contact shadows.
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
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
        """Sculpted rounded stone with top-left highlight & dark crevice rim."""
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                nx = dx / max(1.0, rx + 0.35)
                ny = dy / max(1.0, ry + 0.35)
                d2 = nx * nx + ny * ny
                if d2 > 1.0:
                    continue
                x, y = cx + dx, cy + dy
                if d2 > 0.72:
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
# 1. js-ogv2-biome-haunted-house.png (5x5 = 80x80px)
#    조선 흉가 폐가 — Decrepit haunted Joseon giwa house with sagging/broken roof
#    tiles, torn hanji lattice doors, pale cobwebs, crooked wooden porch & mossy
#    stone base.
# ==============================================================================
def gen_haunted_house(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(80, 80)
    kawara = R["kawara"]
    ibushi = R["ibushi"]
    kuro = R["kuro"]
    wood = R["wood"]
    dwood = R["darkwood"]
    cedar = R["cedar"]
    stone = R["stone"]
    flag = R["flagstone"]
    moss = R["moss"]
    cream = R["cream"]
    kinari = R["kinari"]
    white = R["white"]
    cwhite = R["coolwhite"]
    ink = R["ink"]
    cha = R["cha"]
    teal = R["teal"]
    glass = R["glass"]

    # 1) Grounded bottom-right contact shadow
    for y in range(68, 79):
        for x in range(9, 77):
            in_main = (11 <= x <= 74 and 70 <= y <= 77)
            in_step = (28 <= x <= 49 and 73 <= y <= 78)
            in_right = (67 <= x <= 76 and 68 <= y <= 75)
            if in_main or in_step or in_right:
                edge = (x >= 74 or y >= 77 or x == 11)
                c.put_under(x, y, ink[1] if edge else ink[0])

    # 2) Mossy crumbled stone foundation (기단, y=64..75, x=9..70)
    for y in range(64, 75):
        for x in range(9, 71):
            if (x in (9, 70)) and y in (64, 74):
                continue
            if y == 64:
                c.put(x, y, stone[1])
            elif y == 74:
                c.put(x, y, stone[0])
            elif x == 9:
                c.put(x, y, stone[1])
            elif x == 70:
                c.put(x, y, stone[0])
            else:
                c.put(x, y, stone[2] if (x + y) % 2 == 0 else flag[1])

    # Sculpt dressed/cracked foundation stones & heavy creeping moss
    f_stones = [
        (14, 67, 4, 2), (23, 67, 4, 2), (53, 67, 4, 2), (63, 67, 5, 2),
        (13, 71, 4, 2), (22, 71, 4, 2), (52, 71, 4, 2), (61, 71, 4, 2), (68, 71, 2, 2),
    ]
    for i, (sx, sy, rx, ry) in enumerate(f_stones):
        c.draw_cobble(sx, sy, rx, ry, stone if i % 2 == 0 else flag, seed=41 + i * 7)

    # Damp creeping moss patches across foundation stones
    moss_patches = [
        (11, 66), (12, 66), (13, 67), (10, 70), (11, 71), (12, 71), (13, 72),
        (20, 65), (21, 66), (22, 66), (25, 72), (26, 72),
        (50, 66), (51, 66), (52, 67), (58, 71), (59, 72), (60, 72), (65, 66), (66, 67), (67, 68),
    ]
    for mx, my in moss_patches:
        c.put(mx, my, moss[3] if (mx + my) % 2 == 0 else moss[2])
        c.put(mx, my + 1, moss[1])

    # Crooked front stone steps (디딤돌, x=28..47, y=67..76)
    # Top step tilted slightly left, lower step shifted slightly right
    for y in range(67, 72):
        for x in range(28, 46):
            if y == 67:
                c.put(x, y, stone[4] if x < 40 else stone[3])
            elif y == 68:
                c.put(x, y, flag[4] if (x % 5 != 0) else stone[2])
            elif y == 71:
                c.put(x, y, stone[0])
            else:
                c.put(x, y, stone[2] if x < 42 else stone[1])
    for y in range(71, 76):
        for x in range(30, 48):
            if y == 71:
                c.put(x, y, stone[4] if x < 42 else stone[3])
            elif y == 72:
                c.put(x, y, stone[3] if (x % 4 != 0) else flag[2])
            elif y == 75:
                c.put(x, y, stone[0])
            else:
                c.put(x, y, stone[2] if x < 44 else stone[1])
    # Moss on step corners
    c.put(29, 68, moss[3])
    c.put(30, 69, moss[2])
    c.put(45, 72, moss[2])
    c.put(46, 73, moss[1])

    # 3) Crooked wooden porch (무너진 툇마루, x=10..69, y=58..66)
    def porch_sag(x: int) -> int:
        # Porch sags noticeably around x=52..62 where a support post rotted
        if x < 42:
            return 0
        return min(2, (x - 42) // 9)

    for x in range(10, 70):
        sy = porch_sag(x)
        # Missing/broken plank gap around x=55..59!
        is_gap = (55 <= x <= 59)
        # Top visible 3/4 plank deck (y=58+sy .. 62+sy)
        for dy in range(0, 5):
            py = 58 + sy + dy
            if is_gap and dy >= 1:
                c.put(x, py, ink[0] if dy < 4 else dwood[0])
                continue
            if dy == 0:
                c.put(x, py, dwood[2])
            elif dy == 4:
                c.put(x, py, dwood[1])
            else:
                plank_seam = (x % 6 == 0)
                if plank_seam:
                    c.put(x, py, dwood[2])
                else:
                    grain = h2d(x, py, 91)
                    c.put(x, py, wood[4] if (grain > 150 and x < 48) else (wood[3] if grain > 65 else dwood[3]))
        # Front vertical fascia & under-porch crawlspace shadow (y=63+sy .. 66)
        c.put(x, 63 + sy, wood[2] if not is_gap else dwood[1])
        for py in range(64 + sy, 67):
            if x in (11, 12, 26, 27, 47, 48, 67, 68):
                c.put(x, py, dwood[2] if x % 2 == 1 else dwood[0])
            else:
                c.put(x, py, ink[0] if py == 64 + sy else dwood[0])

    # Broken hanging splintered plank on right porch gap
    c.line(54, 60, 57, 64, wood[3])
    c.line(60, 61, 58, 65, wood[2])

    # Broken overturned Onggi jar shard at right corner of porch (x=63..69, y=69..74)
    for dy in range(-2, 3):
        for dx in range(-3, 4):
            if dx * dx + dy * dy <= 8:
                px, py = 66 + dx, 72 + dy
                if dx == 0 and dy >= 0:
                    c.put(px, py, ink[0])  # cracked hollow
                else:
                    c.put(px, py, cha[4] if (dx + dy < 0) else (cha[2] if dx + dy < 2 else cha[0]))

    # 4) Aged Cracked Mud-Plaster Facade & Weathered Timber Frame (y=39..59, x=12..67)
    for y in range(39, 59):
        for x in range(12, 68):
            # Shadow directly under deep eaves (y=39..42)
            if y <= 41:
                c.put(x, y, dwood[0] if y == 39 else dwood[1])
                continue
            # Aged grey-ochre Joseon mud/lime plaster
            n = h2d(x, y, 17)
            if y <= 43:
                col = stone[2]
            elif n > 195 and x < 45:
                col = cream[2]
            elif n > 110:
                col = flag[3]
            elif n > 45:
                col = stone[3]
            else:
                col = flag[2]
            c.put(x, y, col)

    # Dark branching wall cracks & damp stains on plaster
    cracks = [
        [(16, 44), (17, 45), (17, 46), (18, 47), (19, 48), (18, 49)],
        [(56, 44), (55, 45), (55, 46), (54, 47), (53, 48), (54, 50), (55, 51)],
        [(55, 46), (57, 47), (58, 48)],
        [(24, 53), (25, 54), (25, 56), (24, 57)],
    ]
    for cr in cracks:
        for cx, cy in cr:
            c.put(cx, cy, stone[1])
            c.put(cx + 1, cy, flag[1])

    # Timber columns (기둥) & horizontal lintel beams (인방)
    pillars_x = [(12, 14), (26, 28), (51, 53), (65, 67)]
    for px0, px1 in pillars_x:
        for y in range(40, 60):
            c.put(px0, y, wood[3] if y > 42 else dwood[1])
            c.put(px0 + 1, y, wood[2] if y > 42 else dwood[1])
            c.put(px1, y, dwood[1] if y > 42 else dwood[0])
    # Horizontal timber beams
    for x in range(12, 68):
        c.put(x, 42, dwood[1])
        c.put(x, 43, wood[2])
        c.put(x, 57, wood[2])
        c.put(x, 58, dwood[1])

    # Left side window (x=16..24, y=45..54) — dark void + crooked nailed boards!
    c.rect(16, 45, 24, 54, dwood[1])
    c.rect(17, 46, 23, 53, ink[0])
    # Broken vertical lattice bars inside window
    for lx in (19, 21):
        c.vline(lx, 46, 51, wood[2])
    # Torn scrap of hanji in top-left corner of window
    c.rect(17, 46, 18, 48, cream[3])
    # Two diagonal crooked wooden planks nailed across the window!
    for dx in range(0, 10):
        bx = 15 + dx
        by1 = 46 + dx // 3
        by2 = 52 - dx // 3
        c.put(bx, by1, cedar[4] if dx < 6 else cedar[3])
        c.put(bx, by1 + 1, wood[3])
        c.put(bx, by2, cedar[3])
        c.put(bx, by2 + 1, wood[2])
    c.put(16, 47, kuro[1])  # nail head
    c.put(23, 49, kuro[1])

    # Right side small latticed window (x=55..63, y=45..53) — half-torn hanji
    c.rect(55, 45, 63, 53, dwood[1])
    c.rect(56, 46, 62, 52, ink[0])
    for lx in (58, 60):
        c.vline(lx, 46, 52, wood[2])
    for ly in (48, 50):
        c.hline(56, 62, ly, wood[2])
    # Remnant yellowed hanji squares with ragged hole
    for hy in range(46, 50):
        for hx in range(56, 60):
            if (hx, hy) not in ((58, 48), (59, 49)):
                c.put(hx, hy, cream[2] if (hx + hy) % 2 == 0 else kinari[2])

    # 5) Central Torn Hanji Lattice Doors (찢어진 한지 문살짝, x=29..50, y=44..58)
    c.rect(29, 44, 50, 58, dwood[0])
    # Pitch-dark haunted interior gap in center where right door hangs ajar (x=38..42)
    c.rect(30, 45, 49, 57, ink[0])
    # Subtle eerie spectral wisp / dokkaebi glint peeking out from the dark gap!
    c.put(39, 50, teal[3])
    c.put(40, 49, glass[5])
    c.put(40, 50, teal[4])
    c.put(41, 51, teal[2])

    # Left door leaf (x=30..37, y=45..57) — intact frame, torn hanji & exposed lattice
    c.rect(30, 45, 37, 57, wood[2])
    c.rect(31, 46, 36, 56, cream[3])
    # Jagged dark tear across middle-lower left door
    tear_left = [
        (32, 49), (33, 49), (34, 50), (33, 50), (32, 51), (33, 51), (34, 51), (35, 52),
        (33, 52), (34, 53), (35, 53), (35, 54),
    ]
    for tx, ty in tear_left:
        c.put(tx, ty, ink[0])
    # Lattice grid over left door
    for lx in (33, 35):
        c.vline(lx, 46, 56, wood[3])
    for ly in (48, 51, 54):
        c.hline(31, 36, ly, wood[3])
    # Curled bright flap edge next to tear
    c.put(31, 50, cream[5])
    c.put(32, 48, cream[4])

    # Right door leaf (x=42..49, y=45..58) — unhinged & tilted +1px down on right!
    for y in range(45, 58):
        for x in range(42, 50):
            ry = y + (1 if x >= 46 else 0)
            if x in (42, 49) or y in (45, 57):
                c.put(x, ry, wood[2] if x < 48 else dwood[2])
            else:
                # Top half mostly torn dark void, bottom half tattered yellowed hanji
                if y <= 50 and (x + y) % 3 != 0:
                    c.put(x, ry, ink[0])
                else:
                    c.put(x, ry, kinari[2] if (x + y) % 2 == 0 else cream[2])
    for lx in (44, 47):
        c.vline(lx, 46, 57, wood[3])
    for ly in (49, 52, 55):
        c.hline(43, 48, ly + 1, wood[3])

    # 6) Sagging & Broken Joseon Giwa Roof (내려앉고 기와 깨진 지붕, y=8..41, x=4..75)
    def ridge_sag(x: int) -> int:
        # Roof ridge sags down by +3px near x=42, gently upturned at Joseon ridge ends
        dx = (x - 42) / 29.0
        sag = int(round(3.2 * max(0.0, 1.0 - dx * dx)))
        tip_lift = int(round(1.5 * max(0.0, abs(dx) - 0.78) / 0.22))
        return sag - tip_lift

    def eave_sag(x: int) -> int:
        dx = (x - 41) / 35.0
        sag = int(round(2.8 * max(0.0, 1.0 - dx * dx)))
        tip_lift = int(round(3.0 * max(0.0, abs(dx) - 0.72) / 0.28))
        return sag - tip_lift

    # Irregular stepped missing-giwa collapse patches aligned to tile courses (산자/서까래 노출)
    def in_roof_hole(x: int, y: int) -> bool:
        h1 = (22 <= x <= 29 and 19 <= y <= 24 and not (x <= 23 and y == 19) and not (x >= 28 and y == 24))
        h1_ext = (24 <= x <= 31 and 22 <= y <= 26)
        h2 = (50 <= x <= 57 and 26 <= y <= 31 and not (x == 50 and y >= 30) and not (x == 57 and y <= 27))
        h3 = (37 <= x <= 41 and 33 <= y <= 36 and not (x == 41 and y == 33))
        return h1 or h1_ext or h2 or h3

    # Draw main 3/4 sloped giwa roof surface
    for x in range(4, 76):
        # Horizontal span tapers outward from ridge (x=11..68) to wide eaves (x=4..75)
        y_top = 10 + ridge_sag(max(11, min(68, x)))
        y_bot = 37 + eave_sag(x)
        for y in range(y_top, y_bot + 1):
            t = (y - y_top) / max(1.0, float(y_bot - y_top))
            half_w = 29.0 + t * 7.2
            cx = 39.5
            if abs(x - cx) > half_w:
                continue

            # Outer side gable vergeboard / naerim-maru (박공/내림마루)
            dist_edge = half_w - abs(x - cx)
            if dist_edge < 1.3:
                c.put(x, y, kuro[0] if x > cx else kuro[1])
                continue
            elif dist_edge < 2.6:
                c.put(x, y, kawara[4] if x < cx else kawara[2])
                continue

            # Check broken giwa hole!
            if in_roof_hole(x, y):
                # Pitch dark attic void + criss-cross rotted rafters & bamboo laths
                if (x - 2) % 4 == 0:
                    c.put(x, y, wood[3] if (y % 2 == 0) else dwood[3])
                elif y % 3 == 0:
                    c.put(x, y, cedar[2] if (x % 2 == 0) else dwood[2])
                else:
                    c.put(x, y, ink[0] if (x + y) % 3 != 0 else dwood[0])
                continue

            # Broken jagged rim around holes
            if in_roof_hole(x - 1, y) or in_roof_hole(x + 1, y) or in_roof_hole(x, y - 1) or in_roof_hole(x, y + 1):
                c.put(x, y, ibushi[4] if (x + y) % 2 == 0 else kuro[1])
                continue

            # Authentic Joseon concave/convex giwa channels (암키와·수키와 골)
            # Tile columns follow slight perspective fan from center
            rel_x = x - 40
            col_phase = (rel_x + int((y - 20) * (rel_x / 95.0))) % 4
            row_lap = (y - y_top) % 4

            # Sunlit top-left vs weathered dim bottom-right
            light_bias = (1 if (x < 38 and y < 27) else (0 if x < 54 else -1))
            wobble = h2d(x, y, 73)

            if col_phase == 0:
                # Raised convex roll tile ridge (수키와 등)
                idx = 5 + light_bias if row_lap != 3 else 3 + light_bias
                col = kawara[max(1, min(6, idx))] if wobble > 80 else ibushi[max(1, min(6, idx))]
            elif col_phase == 1:
                # Shaded right side of roll tile
                idx = 2 + max(0, light_bias)
                col = kawara[idx] if wobble > 100 else kuro[idx]
            else:
                # Wide concave pan tile valley (암키와 바닥) with horizontal lap shadow
                if row_lap == 3:
                    col = kuro[1] if light_bias >= 0 else kuro[0]
                else:
                    idx = 3 + light_bias + (1 if row_lap == 0 else 0)
                    col = ibushi[max(1, min(5, idx))] if wobble > 120 else kawara[max(1, min(5, idx))]
            c.put(x, y, col)

        # Front eave lip (막새기와 / 수막새) & exposed rafter tails (서까래)
        if abs(x - 39.5) <= 36.2:
            ey = y_bot
            if not in_roof_hole(x, ey):
                is_round_end = (x % 4 == 0)
                c.put(x, ey, kawara[5] if is_round_end else kuro[1])
                c.put(x, ey + 1, kawara[3] if is_round_end else kuro[0])
                # Exposed weathered wooden rafter tail every 3px under eave
                if x % 3 == 0 and 8 <= x <= 71:
                    c.put(x, ey + 2, cedar[3] if x < 45 else wood[2])
                else:
                    c.put(x, ey + 2, dwood[0])

    # Sagging main roof ridge beam (용마루, x=11..68) with missing tiles & weeds!
    for x in range(11, 69):
        ry = 9 + ridge_sag(x)
        # Missing crumbled gap in ridge at x=42..45
        if 42 <= x <= 45:
            c.put(x, ry + 1, dwood[2])
            c.put(x, ry + 2, kuro[1])
            continue
        c.put(x, ry - 1, kuro[1] if x < 65 else kuro[0])
        c.put(x, ry, kawara[6] if (x < 40 and x % 3 != 0) else kawara[5])
        c.put(x, ry + 1, ibushi[3] if x % 2 == 0 else kawara[3])
        c.put(x, ry + 2, kuro[1])

    # Upturned Joseon mangwa end-caps (망와) on left (x=11..13) and right (x=66..68)
    for ox, dir_s in ((12, -1), (67, 1)):
        oy = 9 + ridge_sag(ox)
        c.rect(ox - 1, oy - 2, ox + 1, oy, kawara[4])
        c.put(ox - dir_s, oy - 2, kawara[6] if dir_s < 0 else kawara[5])
        c.put(ox + dir_s, oy - 2, kuro[1])

    # Overgrown roof moss & dry weeds sprouting from rotting giwa seams
    roof_moss = [
        (16, 15), (17, 16), (18, 16), (19, 17),
        (32, 14), (33, 14), (34, 15),
        (46, 14), (47, 15), (48, 15),
        (58, 21), (59, 22), (60, 22), (61, 23),
        (18, 33), (19, 34), (20, 34), (62, 34), (63, 35),
    ]
    for mx, my in roof_moss:
        c.put(mx, my, moss[3] if (mx + my) % 2 == 0 else moss[2])
        c.put(mx, my - 1, moss[4] if mx < 42 else moss[2])

    # 7) Pale Haunted Cobwebs (창백한 거미줄) under left eave & top-right of doorway!
    # Left eave cobweb (anchor at corner x=13, y=41)
    web1_spokes = [(13, 41, 22, 41), (13, 41, 21, 45), (13, 41, 18, 49), (13, 41, 13, 50)]
    for x0, y0, x1, y1 in web1_spokes:
        c.line(x0, y0, x1, y1, cwhite[3])
    # Delicate concentric web arcs
    for wx, wy in [(16, 42), (15, 43), (14, 44), (19, 42), (18, 44), (16, 46), (14, 47)]:
        c.put(wx, wy, white[5] if (wx + wy) % 2 == 0 else cwhite[4])

    # Doorway corner cobweb (anchor at x=50, y=43)
    web2_spokes = [(50, 43, 43, 43), (50, 43, 44, 47), (50, 43, 47, 50), (50, 43, 50, 51)]
    for x0, y0, x1, y1 in web2_spokes:
        c.line(x0, y0, x1, y1, cwhite[3])
    for wx, wy in [(47, 44), (48, 45), (49, 46), (45, 45), (46, 47), (48, 48)]:
        c.put(wx, wy, white[4] if (wx + wy) % 2 == 0 else cwhite[4])

    return c


# ==============================================================================
# 2. js-ogv2-biome-bone-altar.png (4x4 = 64x64px)
#    해골굴·유령굴 보스 제단 — Dark stone dungeon boss altar inlaid with pale
#    bone/skull carvings, twin eerie cyan dokkaebi-fire braziers, tattered yellow
#    talisman banners.
# ==============================================================================
def gen_bone_altar(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(64, 64)
    asphalt = R["asphalt"]
    pave = R["pavement"]
    kuro = R["kuro"]
    steel = R["steel"]
    stone = R["stone"]
    cream = R["cream"]
    kinari = R["kinari"]
    white = R["white"]
    cwhite = R["coolwhite"]
    teal = R["teal"]
    glass = R["glass"]
    blue = R["blue"]
    navy = R["navy"]
    yellow = R["yellow"]
    straw = R["straw"]
    red = R["red"]
    ink = R["ink"]

    # 1) Grounded bottom-right contact shadow
    for y in range(49, 62):
        for x in range(5, 61):
            in_base = (6 <= x <= 59 and 51 <= y <= 59)
            in_step = (20 <= x <= 45 and 55 <= y <= 61)
            if in_base or in_step:
                edge = (x >= 58 or y >= 60 or x == 6)
                c.put_under(x, y, ink[1] if edge else ink[0])

    # 2) Two-Tiered Dark Dungeon Stone Dais (3/4 octagonal platform, x=5..58, y=34..58)
    # Top visible 3/4 flagstone deck of lower dais (y=34..47, x=6..57)
    for y in range(34, 48):
        for x in range(6, 58):
            # Beveled corner cuts for dramatic dungeon dais silhouette
            corner = max(0, 11 - (x - 6) - (y - 34)) + max(0, 11 - (57 - x) - (y - 34))
            corner += max(0, 5 - (x - 6) - (47 - y)) + max(0, 5 - (57 - x) - (47 - y))
            if corner > 4:
                continue
            if y == 34 or corner == 4:
                c.put(x, y, kuro[1])
            elif y == 47:
                c.put(x, y, pave[4] if 18 <= x <= 45 else pave[3])
            else:
                # Dressed dark slate flagstones with subtle mortar grid & cyan brazier glow
                mortar = (y in (38, 43)) or ((x + (4 if y >= 39 else 0)) % 9 == 0)
                dist_brazier = min(abs(x - 11) + abs(y - 40), abs(x - 52) + abs(y - 40))
                if mortar:
                    c.put(x, y, asphalt[1])
                elif dist_brazier <= 7:
                    c.put(x, y, glass[2] if dist_brazier <= 4 else pave[3])
                else:
                    c.put(x, y, pave[3] if (x + y < 86 and h2d(x, y, 5) > 90) else asphalt[3])

    # Front vertical riser of dark stone dais (y=48..56, x=6..57)
    for y in range(48, 57):
        for x in range(6, 58):
            if (x in (6, 57)) and y >= 55:
                continue
            if y == 56 or x in (6, 57):
                c.put(x, y, kuro[0])
            elif y == 48:
                c.put(x, y, asphalt[4] if x < 42 else asphalt[3])
            else:
                joint = ((x + (3 if y >= 52 else 0)) % 8 == 0) or (y == 52)
                if joint:
                    c.put(x, y, kuro[1])
                else:
                    c.put(x, y, pave[2] if (x < 36 and y < 52) else asphalt[1])

    # Central Recessed Ritual Steps (x=21..42, y=47..59)
    for step_i, sy in enumerate((47, 51, 55)):
        sx0 = 22 - step_i
        sx1 = 41 + step_i
        for y in range(sy, sy + 4):
            for x in range(sx0, sx1 + 1):
                if x in (sx0, sx1):
                    c.put(x, y, kuro[0])
                elif y == sy:
                    # Pale bone-inlaid step nosing!
                    c.put(x, y, cream[3] if 25 <= x <= 38 else pave[4])
                elif y == sy + 1:
                    c.put(x, y, pave[3] if (x % 6 != 0) else asphalt[2])
                elif y == sy + 3:
                    c.put(x, y, kuro[0])
                else:
                    c.put(x, y, asphalt[2])

    # 3) Central Sacrificial Bone & Skull Boss Altar Block (x=17..46, y=16..45)
    # Altar base shadow on dais
    c.hline(17, 47, 45, kuro[0])
    c.hline(18, 47, 46, asphalt[0])

    # 3a) Visible 3/4 Top Sacrificial Slab (y=17..28, x=17..46)
    for y in range(17, 29):
        for x in range(17, 47):
            if (x in (17, 46)) and y in (17, 28):
                continue
            # Outer dark stone bevel + inlaid pale bone rib trim
            if y == 17 or x in (17, 46):
                c.put(x, y, kuro[1] if x < 46 else kuro[0])
            elif y == 28:
                c.put(x, y, cream[4] if 20 <= x <= 43 else stone[3])
            elif x in (18, 45) or y in (18, 27):
                #Segmented bone-vertebra border inlay!
                seg = ((x + y) % 3 != 0)
                c.put(x, y, cream[4] if (seg and x < 38) else (cream[2] if seg else stone[2]))
            elif 22 <= x <= 41 and 20 <= y <= 25:
                # Sunken spectral soul-pool basin in center of altar top!
                if y == 20 or x == 22:
                    c.put(x, y, kuro[0])
                else:
                    dist_c = abs(x - 31.5) / 9.0 + abs(y - 22.5) / 3.0
                    if dist_c < 0.45:
                        c.put(x, y, glass[6] if (x + y) % 2 == 0 else teal[5])
                    elif dist_c < 0.85:
                        c.put(x, y, teal[4] if (x + y) % 2 == 0 else glass[4])
                    else:
                        c.put(x, y, teal[2])
            else:
                c.put(x, y, pave[3] if x < 34 else asphalt[2])

    # 3b) Front Vertical Altar Face with Pale Skull & Rib Carvings (y=29..44, x=18..45)
    for y in range(29, 45):
        for x in range(18, 46):
            if y == 44 or x in (18, 45):
                c.put(x, y, kuro[0])
            elif y == 29:
                c.put(x, y, kuro[1])
            else:
                c.put(x, y, asphalt[2] if (x + y) % 2 == 0 else pave[1])

    # Bone rib-cage pilasters on left (x=19..21) and right (x=42..44) of altar front
    for rx in (20, 43):
        for ry in range(30, 44):
            if ry % 3 == 0:
                c.hline(rx - 1, rx + 1, ry, stone[1])
            else:
                c.put(rx - 1, ry, cream[4] if rx == 20 else cream[3])
                c.put(rx, ry, cream[2])
                c.put(rx + 1, ry, stone[2])

    # Sculpted Front Skull Relief in center of altar face (cx=31..32, y=31..42)
    # Cranium dome
    for dy in range(-4, 3):
        for dx in range(-4, 5):
            if dx * dx + dy * dy <= 18:
                px, py = 31 + dx, 35 + dy
                c.put(px, py, cream[5] if (dx + dy < -1) else (cream[3] if dx < 2 else kinari[2]))
    # Hollow eye sockets + nasal cavity + teeth
    c.rect(29, 35, 30, 36, ink[0])
    c.rect(33, 35, 34, 36, ink[0])
    c.put(29, 35, teal[4])  # eerie cyan eye spark
    c.put(33, 35, teal[4])
    c.put(31, 37, ink[0])
    c.put(32, 37, ink[0])
    # Cheekbones & jaw teeth
    c.hline(29, 34, 38, cream[4])
    for tx in range(29, 35):
        c.put(tx, 39, cream[5] if tx % 2 == 1 else stone[1])
        c.put(tx, 40, cream[2] if tx % 2 == 1 else kuro[1])

    # 3c) Towering Horned Boss Skull Crest crowning back of altar (cx=31..32, y=5..19)
    # Sweeping curved bone horns left (x=19..26) & right (x=37..44)
    for step in range(0, 9):
        lx = 26 - step
        rx = 37 + step
        hy = 13 - (step * step) // 9
        for thick in range(0, max(1, 3 - step // 3)):
            c.put(lx, hy + thick, cream[5] if thick == 0 else stone[3])
            c.put(rx, hy + thick, cream[4] if thick == 0 else stone[2])
        c.put(lx, hy - 1, stone[1])
        c.put(rx, hy - 1, stone[1])
        c.put(lx, hy + max(1, 3 - step // 3), kuro[1])
        c.put(rx, hy + max(1, 3 - step // 3), kuro[1])

    # Giant Boss Skull Cranium (x=25..38, y=5..18)
    for y in range(5, 19):
        for x in range(25, 39):
            nx = (x - 31.5) / 6.8
            ny = (y - 11.0) / 6.5
            d2 = nx * nx + ny * ny
            if y >= 14 and abs(x - 31.5) <= 4.6:
                # Jaw / teeth block
                pass
            elif d2 > 1.0:
                continue
            if d2 > 0.78 or (y == 18):
                c.put(x, y, stone[1] if x < 32 else kuro[1])
            else:
                light = -0.5 * nx - 0.6 * ny
                if light > 0.25:
                    c.put(x, y, white[6] if light > 0.48 else cream[5])
                elif light > -0.15:
                    c.put(x, y, cream[4])
                else:
                    c.put(x, y, kinari[2] if ny < 0.3 else stone[3])
    # Cranial suture crack
    c.line(31, 6, 30, 9, stone[2])
    c.line(30, 9, 32, 10, stone[2])
    # Giant glowing Dokkaebi eye sockets in crest skull!
    c.rect(27, 11, 29, 13, ink[0])
    c.rect(34, 11, 36, 13, ink[0])
    c.put(28, 12, glass[6])
    c.put(29, 12, teal[4])
    c.put(35, 12, glass[6])
    c.put(34, 12, teal[4])
    # Nasal triangle & fanged upper jaw resting on altar rim
    c.put(31, 14, ink[0])
    c.put(32, 14, ink[0])
    c.put(31, 13, kuro[0])
    for tx in range(28, 36):
        is_tooth = (tx % 2 == 0)
        c.put(tx, 16, cream[5] if is_tooth else stone[2])
        c.put(tx, 17, white[5] if tx in (28, 35) else (cream[3] if is_tooth else kuro[1]))

    # 4) Tattered Yellow Joseon Shamanic Talisman Banners (부적 깃발, left x=22..26 & right x=37..41, y=28..45)
    for bx in (22, 37):
        for dy in range(0, 15):
            y = 28 + dy
            # Tattered jagged bottom tail
            for dx in range(0, 5):
                if dy == 14 and dx in (0, 2, 4):
                    continue
                if dy == 13 and dx == 2:
                    continue
                x = bx + dx
                if dx in (0, 4) or dy == 0:
                    c.put(x, y, straw[1] if dx == 4 else yellow[1])
                else:
                    # Yellow talisman paper with crimson cinnabar seal script (주사 부적 글씨)!
                    is_seal = (dx == 2 and dy in (2, 3, 5, 6, 8, 10, 11)) or (
                        dx in (1, 3) and dy in (3, 6, 9, 11)
                    )
                    if is_seal:
                        c.put(x, y, red[3] if dy % 2 == 0 else red[2])
                    else:
                        c.put(x, y, yellow[4] if (dy < 7 and dx < 3) else yellow[3])

    # 5) Twin Eerie Cyan Dokkaebi-Fire Braziers (도깨비불 화로, cx=11 and cx=52)
    for bcx in (11, 52):
        # Pedestal foot & shaft (y=36..44)
        c.hline(bcx - 3, bcx + 3, 44, kuro[0])
        c.hline(bcx - 3, bcx + 3, 43, steel[2])
        c.hline(bcx - 2, bcx + 2, 42, steel[3])
        for py in range(36, 42):
            c.put(bcx - 1, py, steel[3])
            c.put(bcx, py, steel[2])
            c.put(bcx + 1, py, kuro[1])
        # Wide 3/4 iron cauldron bowl (y=30..36, x=bcx-5..bcx+5)
        for by in range(30, 37):
            hw = 5 if by <= 33 else (4 if by <= 35 else 3)
            for bx in range(bcx - hw, bcx + hw + 1):
                if bx in (bcx - hw, bcx + hw) or by == 36:
                    c.put(bx, by, kuro[0] if bx > bcx else kuro[1])
                elif by == 30:
                    c.put(bx, by, steel[4] if bx < bcx else steel[3])
                elif by in (31, 32) and abs(bx - bcx) <= 3:
                    # Glowing cyan embers inside 3/4 bowl top!
                    c.put(bx, by, teal[4] if abs(bx - bcx) <= 1 else teal[2])
                else:
                    c.put(bx, by, steel[3] if bx < bcx - 1 else (steel[2] if bx <= bcx + 1 else kuro[2]))

        # Swirling Cyan-Blue Dokkaebi Spirit Flame (y=15..31)
        flame_rows = [
            (30, -3, 3), (29, -4, 4), (28, -4, 4), (27, -4, 3),
            (26, -3, 4), (25, -3, 3), (24, -3, 3), (23, -2, 3),
            (22, -2, 2), (21, -2, 2), (20, -1, 2), (19, -1, 1),
            (18, -1, 1), (17, 0, 1), (16, 0, 0),
        ]
        for fy, fx0, fx1 in flame_rows:
            # Slight organic wave asymmetry
            shift = -1 if (bcx > 30 and fy < 22) else (1 if (bcx < 30 and fy < 21) else 0)
            for dx in range(fx0, fx1 + 1):
                fx = bcx + dx + shift
                dist_edge = min(dx - fx0, fx1 - dx)
                if fy <= 17:
                    col = teal[4] if fy == 17 else blue[3]
                elif dist_edge == 0:
                    col = blue[3] if fy < 24 else teal[3]
                elif dist_edge == 1 and fy < 26:
                    col = teal[4] if (fx + fy) % 2 == 0 else glass[5]
                else:
                    # Bright white-cyan dokkaebi core!
                    col = cwhite[5] if fy >= 25 else glass[6]
                c.put(fx, fy, col)

        # Floating eerie spirit sparks around braziers
        sparks = [(-4, 19, teal[5]), (4, 17, glass[6]), (-2, 13, teal[4]), (3, 14, blue[4])]
        for sdx, sy, scol in sparks:
            c.put(bcx + sdx, sy, scol)

    # Scattered bone & mini skull offering on bottom-left step corner (x=12..18, y=54..58)
    c.rect(13, 55, 15, 57, cream[4])
    c.put(13, 56, ink[0])
    c.put(15, 56, ink[0])
    c.line(16, 57, 19, 58, cream[3])

    return c


# ==============================================================================
# 3. js-ogv2-biome-ice-igloo.png (5x4 = 80x64px)
#    극지방 얼음 움막·설원 초소 — Polar Joseon-frontier snow-and-ice block dome
#    lodge with timber framed wooden doorway, fur-trimmed banner & hanging frost
#    lantern.
# ==============================================================================
def gen_ice_igloo(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(80, 64)
    white = R["white"]
    cwhite = R["coolwhite"]
    glass = R["glass"]
    tile = R["tile"]
    wood = R["wood"]
    dwood = R["darkwood"]
    cedar = R["cedar"]
    cha = R["cha"]
    cream = R["cream"]
    stone = R["stone"]
    steel = R["steel"]
    red = R["red"]
    navy = R["navy"]
    yellow = R["yellow"]
    orange = R["orange"]
    kuro = R["kuro"]

    # 1) Cold arctic bottom-right contact shadow (tile[0] & kuro[1], zero #000000)
    for y in range(47, 61):
        for x in range(8, 76):
            dx = (x - 41.0) / 33.0
            dy = (y - 51.0) / 7.5
            in_dome_sh = (dx * dx + dy * dy <= 1.05) and y >= 48
            in_porch_sh = (24 <= x <= 56 and 52 <= y <= 60)
            if in_dome_sh or in_porch_sh:
                edge = (x >= 72 or y >= 59 or dx * dx + dy * dy > 0.90)
                c.put_under(x, y, tile[1] if edge else tile[0])

    # 2) Packed Snowdrift Apron around Base (y=46..55, x=7..72)
    for x in range(8, 72):
        drift_h = 3 + int(1.8 * math.sin(x * 0.25))
        y_base = 52 + int(2.5 * math.sin((x - 10) * math.pi / 62.0))
        for y in range(y_base - drift_h, y_base + 2):
            if y == y_base + 1:
                c.put(x, y, tile[1] if x > 40 else cwhite[1])
            elif y == y_base - drift_h:
                c.put(x, y, white[6] if x < 45 else cwhite[4])
            else:
                c.put(x, y, cwhite[4] if x < 38 else (cwhite[3] if x < 56 else cwhite[2]))

    # 3) Main 3/4 Cut-Ice & Packed-Snow Block Dome (cx=39.5, y=5..52, x=9..70)
    cx, cy_base = 39.5, 49.0
    rx, ry_top = 30.0, 43.0
    for y in range(5, 53):
        for x in range(9, 71):
            nx = (x - cx) / rx
            # Elliptical dome above y=46, cylindrical skirt 46..51
            if y <= 46:
                ny = (y - 46.0) / 40.5  # -1.0 at top y=5.5, 0.0 at y=46
                r2 = nx * nx + ny * ny
            else:
                ny = (y - 46.0) / 18.0
                r2 = nx * nx * 0.96 + ny * ny
            if r2 > 1.0:
                continue

            # Compute 3D surface normal on dome (nx, ny_3d, nz)
            nz = math.sqrt(max(0.02, 1.0 - min(0.98, nx * nx + ((y - 44.0) / 40.0) ** 2)))
            ny_3d = (y - 42.0) / 40.0

            # Outer silhouette selective contour (icy slate-blue selout, never black!)
            if r2 > 0.905 or y == 52:
                c.put(x, y, cwhite[1] if (nx + ny_3d < -0.15) else (tile[2] if nx < 0.3 else tile[1]))
                continue

            # Latitude courses of cut snow/ice blocks (curved downward in 3/4 perspective!)
            curve_y = y - int(round(3.8 * (1.0 - nx * nx)))
            course_idx = (curve_y - 4) // 5
            course_mod = (curve_y - 4) % 5

            # Staggered vertical meridian joints between ice blocks (all the way up to crown!)
            angle = math.atan2(ny_3d + 0.35, nx)
            stagger = 0.25 if (course_idx % 2 == 1) else 0.0
            meridian_mod = abs(((angle + stagger) * 5.0) % 1.0)
            is_h_seam = (course_mod == 0 and y > 8)
            is_v_seam = (meridian_mod < 0.085 and y > 9 and r2 < 0.86)

            # Directional top-left polar sunlight + sky bounce
            light = -0.52 * nx - 0.58 * ny_3d + 0.35 * nz
            grain = (h2d(x, y, 31) / 255.0 - 0.5) * 0.10
            L = light + grain

            if is_h_seam:
                # Mortar snow-ice seam + bright top bevel right below seam
                col = cwhite[3] if L > 0.42 else (cwhite[2] if L > 0.12 else (tile[3] if L > -0.15 else tile[2]))
            elif course_mod == 1 and y > 9 and not is_v_seam:
                # Crisp 1px top highlight bevel on each ice block course!
                col = white[6] if L > 0.18 else (cwhite[5] if L > -0.10 else glass[5])
            elif is_v_seam:
                col = cwhite[3] if L > 0.38 else (cwhite[2] if L > 0.10 else tile[2])
            else:
                # Translucent glacial ice + packed snow block body
                if L > 0.58:
                    col = white[6]
                elif L > 0.34:
                    col = white[5] if (course_idx + int(nx * 4)) % 3 != 0 else cwhite[5]
                elif L > 0.12:
                    col = cwhite[4] if (x + y) % 4 != 0 else glass[6]
                elif L > -0.12:
                    col = cwhite[3] if (course_idx % 2 == 0) else glass[5]
                elif L > -0.32:
                    col = tile[5] if (x + y) % 3 == 0 else cwhite[2]
                else:
                    col = tile[3] if L > -0.48 else tile[2]
            c.put(x, y, col)

    # Spiral keystone snow-cap ring at very apex of igloo dome (y=6..12, x=30..48)
    for x in range(32, 47):
        c.put(x, 10 + (abs(x - 39) // 5), cwhite[3] if x < 41 else cwhite[2])

    # Stack of split frontier firewood & snow-dusted supply crate on right flank (x=60..73, y=42..54)
    for ly in range(45, 53):
        for lx in range(61, 72):
            if ly in (45, 52) or lx in (61, 71):
                c.put(lx, ly, dwood[1])
            else:
                # Log ends (장작 단면)
                is_end = ((lx - 62) % 3 != 2) and ((ly - 46) % 3 != 2)
                c.put(lx, ly, cedar[5] if is_end else dwood[2])
    # Snow cap on firewood pile
    c.hline(61, 71, 44, white[6])
    c.hline(60, 71, 45, cwhite[4])

    # 4) Protruding Timber-Framed Joseon Frontier Doorway Tunnel (x=25..52, y=26..58)
    # 3/4 Snow-laden Tunnel Roof Top Plane (y=26..35, x=24..53)
    for y in range(26, 36):
        t = (y - 26) / 9.0
        x0 = int(round(26 - t * 2.0))
        x1 = int(round(51 + t * 2.0))
        for x in range(x0, x1 + 1):
            if y == 26 or x in (x0, x1):
                c.put(x, y, cwhite[1] if y < 32 else dwood[1])
            elif y <= 32:
                # Thick snow blanket on porch tunnel roof
                c.put(x, y, white[6] if (x < 40 and y < 30) else (cwhite[5] if x < 45 else cwhite[3]))
            elif y == 33:
                c.put(x, y, cwhite[3] if x % 3 != 0 else tile[4])
            else:
                # Exposed heavy timber roof beam front edge
                c.put(x, y, cedar[4] if x < 42 else wood[3])

    # Glistening icicles (고드름) hanging along porch eave & dome brow!
    icicles = [(25, 35, 4), (28, 35, 3), (32, 35, 2), (46, 35, 3), (50, 35, 5), (53, 35, 3), (16, 40, 4), (62, 39, 4)]
    for ix, iy, ilen in icicles:
        for dy in range(0, ilen):
            c.put(ix, iy + dy, white[6] if dy == 0 else (glass[6] if dy < ilen - 1 else glass[4]))

    # Heavy notched timber posts & cross-lintel framing doorway (x=26..51, y=35..56)
    c.rect(26, 35, 51, 56, dwood[0])
    # Thick left & right timber posts (x=26..29 and x=48..51)
    for px0 in (26, 48):
        for y in range(35, 56):
            c.put(px0, y, dwood[1])
            c.put(px0 + 1, y, cedar[4] if px0 == 26 else wood[4])
            c.put(px0 + 2, y, wood[3] if px0 == 26 else wood[2])
            c.put(px0 + 3, y, dwood[1])
    # Heavy horizontal lintel beam (y=35..38) with rope lashings
    for y in range(35, 39):
        for x in range(26, 52):
            c.put(x, y, dwood[1] if y in (35, 38) else (wood[4] if y == 36 else wood[3]))
    for rx in (28, 29, 48, 49):
        c.vline(rx, 35, 38, cream[3])  # hemp rope lashing

    # Recessed Quilted Fur/Timber Frontier Door (x=31..46, y=39..54)
    for y in range(39, 55):
        for x in range(31, 47):
            if x == 38 or x == 39:
                # Center door seam & iron latch ring
                c.put(x, y, dwood[0])
            elif x in (31, 46) or y == 39:
                c.put(x, y, dwood[1])
            else:
                # Warm quilted hide & cedar planks with iron studs
                diag = (x + y) % 4 == 0
                c.put(x, y, cha[5] if (diag and x < 42) else (cha[4] if y < 48 else cha[3]))
    # Iron door knockers / studs & warm interior crack glow at threshold
    c.rect(36, 46, 37, 47, steel[5])
    c.rect(40, 46, 41, 47, steel[4])
    for sx in (33, 35, 42, 44):
        c.put(sx, 41, steel[4])
        c.put(sx, 52, steel[3])

    # Frosted stone threshold steps in front of door (x=25..52, y=54..59)
    for y in range(54, 59):
        for x in range(25, 53):
            if y == 54:
                c.put(x, y, white[6] if x % 5 != 0 else stone[4])
            elif y in (55, 56):
                c.put(x, y, stone[4] if x < 42 else stone[3])
            elif y == 58 or x in (25, 52):
                c.put(x, y, kuro[1])
            else:
                c.put(x, y, stone[2])

    # 5) Fur-Trimmed Northern Joseon Outpost Banner on Left (x=10..23, y=18..55)
    # Tall wooden flagpole planted in snowbank (x=21..22, y=17..54)
    c.vline(21, 18, 54, cedar[4])
    c.vline(22, 18, 54, dwood[1])
    c.rect(20, 16, 22, 18, steel[5])  # spearhead finial
    # Horizontal cross-arm (x=10..22, y=20..21)
    c.hline(10, 22, 20, cedar[4])
    c.hline(10, 22, 21, dwood[2])

    # Banner cloth with thick fluffy fur border (털 장식 북방 군기, x=11..20, y=22..41)
    for y in range(22, 42):
        wave = 1 if (27 <= y <= 33) else 0
        for dx in range(0, 9):
            if y >= 39 and dx in (0, 4, 8):
                continue
            x = 11 + dx + wave
            is_fur_trim = (dx in (0, 1, 7, 8)) or (y in (22, 23)) or (y >= 38)
            if is_fur_trim:
                # Fluffy spotted winter pelt trim!
                fur_t = h2d(x, y, 64)
                c.put(x, y, cream[5] if fur_t > 140 else (cha[5] if fur_t > 60 else cha[2]))
            else:
                # Deep crimson Joseon garrison field + golden emblem in center
                in_emblem = (3 <= dx <= 5 and 27 <= y <= 32 and (dx + y) % 2 == 0)
                c.put(x, y, yellow[4] if in_emblem else (red[3] if dx < 5 else red[2]))

    # 6) Hanging Frost/Amber Lantern on Right Timber Gallows (x=52..62, y=28..48)
    # Angled timber arm extending from doorway post
    c.hline(51, 59, 31, wood[4])
    c.hline(51, 59, 32, dwood[1])
    c.line(52, 36, 56, 32, wood[3])
    # Iron chain
    c.vline(57, 33, 35, steel[3])
    # Joseon hexagonal lantern roof & glowing warm amber core (warm beacon in blizzard!)
    c.hline(55, 59, 36, kuro[2])
    c.hline(54, 60, 37, kuro[1])
    c.put(55, 36, white[6])  # snow speck on lantern roof
    c.put(56, 36, cwhite[5])
    for ly in range(38, 43):
        for lx in range(55, 60):
            if lx in (55, 59):
                c.put(lx, ly, dwood[2])
            elif lx == 57 and ly in (39, 40):
                c.put(lx, ly, cream[6])
            else:
                c.put(lx, ly, yellow[5] if ly <= 40 else orange[4])
    c.hline(55, 59, 43, dwood[1])
    c.put(57, 44, red[3])  # lantern tassel

    # Warm golden lantern bounce on adjacent ice dome blocks
    for wy in range(37, 44):
        for wx in range(52, 55):
            if c.get(wx, wy)[3] == 255 and wx == 54:
                c.put(wx, wy, cream[4])

    return c


# ==============================================================================
# 4. js-ogv2-biome-dragon-gate.png (5x5 = 80x80px)
#    용궁 산호 패루·해저 문 — Underwater Dragon Palace ceremonial archway with
#    teal-jade curved eaves, vivid coral-red pillars, glowing pearl orb
#    centerpiece & stepped sea-stone base.
# ==============================================================================
def gen_dragon_gate(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(80, 80)
    teal = R["teal"]
    midori = R["midori"]
    green = R["green"]
    glass = R["glass"]
    red = R["red"]
    aka = R["aka"]
    pink = R["pink"]
    yellow = R["yellow"]
    orange = R["orange"]
    navy = R["navy"]
    blue = R["blue"]
    tile = R["tile"]
    white = R["white"]
    cwhite = R["coolwhite"]
    cream = R["cream"]
    kuro = R["kuro"]
    foliage = R["foliage"]

    # 1) Deep ocean-floor contact shadows under pedestals & central sea-steps
    c.ellipse_under(15, 73, 7, 3, navy[0])
    c.ellipse_under(65, 73, 7, 3, navy[0])
    for y in range(68, 78):
        for x in range(18, 64):
            if 20 <= x <= 61 and 70 <= y <= 76:
                c.put_under(x, y, tile[0] if (x >= 60 or y >= 75) else navy[0])

    # 2) Stepped Sea-Stone Threshold & Carved Lotus Drum Pedestals (y=63..75)
    # Central ceremonial underwater walkway steps (passable visual arch floor, x=26..53, y=66..75)
    for y in range(66, 76):
        for x in range(26, 54):
            if y in (66, 70, 74):
                c.put(x, y, glass[5] if (30 <= x <= 49 and y == 66) else tile[5])
            elif y == 75 or x in (26, 53):
                c.put(x, y, navy[1])
            else:
                seam = ((x + (3 if y >= 70 else 0)) % 7 == 0)
                c.put(x, y, tile[2] if seam else (tile[4] if x < 43 else tile[3]))

    # Four carved sea-stone pedestals: outer wings (cx=14, 65; y=63..72) & main inner (cx=24, 55; y=64..75)
    pedestals = [(14, 63, 71, 5), (65, 63, 71, 5), (24, 64, 74, 6), (55, 64, 74, 6)]
    for pcx, py0, py1, pr in pedestals:
        for y in range(py0, py1 + 1):
            w = pr if y >= py0 + 2 else pr - 1
            for x in range(pcx - w, pcx + w + 1):
                if x in (pcx - w, pcx + w) or y == py1:
                    c.put(x, y, navy[0] if x > pcx else tile[1])
                elif y == py0:
                    c.put(x, y, cwhite[5] if x <= pcx else tile[5])
                elif y == py0 + 1:
                    # Carved sea-lotus petal collar!
                    petal = ((x - pcx) % 2 == 0)
                    c.put(x, y, glass[6] if petal else teal[3])
                else:
                    sh = (x - pcx)
                    c.put(x, y, cwhite[4] if sh < -1 else (tile[5] if sh <= 1 else tile[3]))

    # Decorative giant pink sea-shells & coral tufts at pedestal bases
    for scx, scy in ((18, 70), (61, 70)):
        for dy in range(-2, 2):
            for dx in range(-2, 3):
                if abs(dx) + abs(dy) <= 3:
                    c.put(scx + dx, scy + dy, pink[5] if dy < 0 else (pink[3] if dx + dy <= 1 else pink[1]))

    # 3) Vivid Coral-Red Lacquer Pillars & Branched Sea-Corals (y=36..65)
    # Outer wing pillars (cx=14, 65, r=2, y=42..63) & grand inner pillars (cx=24, 55, r=3, y=35..64)
    pillars = [(14, 42, 63, 2), (65, 42, 63, 2), (24, 35, 64, 3), (55, 35, 64, 3)]
    for pcx, py0, py1, pr in pillars:
        for y in range(py0, py1 + 1):
            # Golden dragon-ring bands near top & bottom of pillar
            is_gold_band = (y in (py0 + 2, py0 + 3, py1 - 2))
            for dx in range(-pr, pr + 1):
                x = pcx + dx
                if dx == -pr:
                    c.put(x, y, red[1])
                elif dx == pr:
                    c.put(x, y, red[0])
                elif is_gold_band:
                    c.put(x, y, yellow[5] if dx <= 0 else (yellow[3] if dx == 1 else orange[2]))
                elif y <= py0 + 1:
                    # Shadow under bracket eaves
                    c.put(x, y, red[1])
                else:
                    # Vivid cylindrical vermilion-coral shading!
                    if dx == -pr + 1:
                        c.put(x, y, red[5] if (y % 5 != 0) else aka[6])
                    elif dx <= 0:
                        c.put(x, y, red[4])
                    elif dx == 1 and pr == 3:
                        c.put(x, y, red[3])
                    else:
                        c.put(x, y, red[2])

    # Sculpted branching sea-coral growths & swaying emerald kelp climbing pillars!
    coral_branches = [
        # Left outer coral
        [(11, 56), (10, 55), (9, 54), (8, 53), (9, 52), (10, 53), (7, 55)],
        [(11, 49), (10, 48), (9, 47), (10, 46)],
        # Right outer coral
        [(68, 55), (69, 54), (70, 53), (71, 52), (70, 51), (72, 54)],
        [(68, 48), (69, 47), (70, 46)],
        # Inner arch shoulder corals
        [(28, 46), (29, 47), (30, 46), (28, 48)],
        [(51, 46), (50, 47), (49, 46), (51, 48)],
    ]
    for br in coral_branches:
        for idx, (bx, by) in enumerate(br):
            c.put(bx, by, pink[4] if idx % 2 == 0 else red[4])
            c.put_under(bx, by + 1, red[1])

    # Swaying underwater kelp fronds at base of inner pillars
    for kx, sgn in ((20, -1), (59, 1)):
        for ky in range(55, 65):
            wx = kx + int(round(math.sin(ky * 0.6) * 1.2)) * sgn
            c.put(wx, ky, teal[4] if ky < 59 else teal[3])
            c.put(wx + 1, ky, teal[1])

    # 4) Lower Side Wing Teal-Jade Eaves (좌우 협칸 처마, x=4..23 and x=56..75, y=31..43)
    for side_x0, side_x1, is_left in ((4, 23, True), (56, 75, False)):
        for x in range(side_x0, side_x1 + 1):
            dist_out = (23 - x) if is_left else (x - 56)
            lift = int(round(3.2 * max(0.0, (dist_out - 11) / 8.0) ** 1.5))
            y_top = 33 - lift
            y_bot = 41 - lift
            for y in range(y_top, y_bot + 1):
                if y == y_top:
                    c.put(x, y, yellow[4] if dist_out >= 17 else teal[5])
                elif y == y_bot:
                    c.put(x, y, teal[4] if (x % 3 == 0) else teal[0])
                elif (x % 3 == 0):
                    c.put(x, y, glass[5] if is_left else teal[4])
                else:
                    c.put(x, y, teal[3] if y < y_top + 4 else midori[2])
            # Dancheong trim under wing eave
            if 9 <= x <= 22 or 57 <= x <= 70:
                c.put(x, y_bot + 1, red[3] if x % 2 == 0 else green[3])
                c.put(x, y_bot + 2, navy[1])

    # 5) Ceremonial Crossbeam, Dancheong Brackets (공포) & "용궁" Plaque (x=19..60, y=34..45)
    for y in range(35, 44):
        for x in range(20, 60):
            if y in (35, 43):
                c.put(x, y, navy[0])
            elif y in (36, 37):
                # Multi-hued jade & vermilion Dancheong bracket clusters!
                pat = x % 4
                c.put(x, y, yellow[4] if pat == 0 else (teal[4] if pat == 1 else (red[4] if pat == 2 else navy[1])))
            elif y in (38, 39):
                c.put(x, y, red[3] if y == 38 else red[2])
            elif 28 <= x <= 51:
                # Ornate central beam & curved arch soffit
                c.put(x, y, teal[3] if y == 40 else (yellow[3] if y == 41 and x % 3 == 0 else navy[1]))
            else:
                c.put(x, y, red[2])

    # Curved coral-gold arch brackets under main lintel (x=28..32 and x=47..51, y=44..47)
    for dy in range(0, 4):
        for dx in range(0, 4 - dy):
            c.put(28 + dx, 44 + dy, yellow[4] if dy == 0 else red[3])
            c.put(51 - dx, 44 + dy, yellow[4] if dy == 0 else red[2])

    # Grand Royal Plaque (현판, x=32..47, y=35..43) framed in gold with stylized Dragon Palace glyphs
    c.rect(32, 35, 47, 43, yellow[3])
    c.rect(33, 36, 46, 42, navy[0])
    # Crisp 2-glyph gold calligraphy strokes inside plaque
    for gx, gy in [
        (35, 37), (36, 37), (37, 37), (36, 38), (35, 39), (37, 39), (35, 40), (36, 41), (37, 40),
        (41, 37), (42, 37), (43, 37), (44, 37), (42, 38), (43, 38), (41, 40), (42, 40), (43, 40), (44, 40), (41, 41), (44, 41),
    ]:
        c.put(gx, gy, yellow[5])

    # 6) Magnificent Main 3/4 Teal-Jade Curved Dragon Palace Roof (y=12..35, x=9..70)
    for x in range(9, 71):
        dx = abs(x - 39.5) / 30.5
        eave_lift = int(round(5.0 * max(0.0, (dx - 0.55) / 0.45) ** 1.6))
        ridge_lift = int(round(2.5 * max(0.0, (abs(x - 39.5) - 14.0) / 10.0))) if abs(x - 39.5) <= 24 else 2
        y_top = 15 - ridge_lift
        y_bot = 35 - eave_lift

        for y in range(y_top, y_bot + 1):
            t = (y - y_top) / max(1.0, float(y_bot - y_top))
            half_w = 21.5 + t * 9.2
            if abs(x - 39.5) > half_w:
                continue

            dist_edge = half_w - abs(x - 39.5)
            # Sweeping golden/jade hipped roof vergeboards (사래/추녀마루)
            if dist_edge < 1.3:
                c.put(x, y, teal[0] if x > 39.5 else teal[1])
                continue
            elif dist_edge < 2.7:
                c.put(x, y, yellow[4] if (y % 2 == 0) else orange[3])
                continue

            # Glazed Sea-Jade Giwa Channels with shimmering underwater caustic highlights!
            rel_x = x - 40
            col_phase = (rel_x + int((y - 20) * (rel_x / 85.0))) % 4
            row_lap = (y - y_top) % 4
            sunny = (x < 42 and y < 27)
            caustic = (h2d(x, y, 108) > 222)

            if col_phase == 0:
                # Raised jade roll tile (청옥 수키와)
                if caustic and sunny:
                    col = glass[6]
                elif row_lap == 3:
                    col = teal[3]
                else:
                    col = teal[5] if sunny else teal[4]
            elif col_phase == 1:
                col = teal[2] if sunny else teal[1]
            else:
                if row_lap == 3:
                    col = teal[0]
                elif caustic:
                    col = teal[5] if sunny else glass[5]
                else:
                    col = teal[4] if (sunny and row_lap == 0) else (teal[3] if sunny else midori[3])
            c.put(x, y, col)

        # Curved jade eave end-tiles (막새) & golden wind-chime bells at corners!
        if abs(x - 39.5) <= 30.5:
            ey = y_bot
            c.put(x, ey, glass[6] if (x % 3 == 0) else teal[1])
            c.put(x, ey + 1, teal[3] if (x % 3 == 0) else teal[0])

    # Golden corner wind-bells (풍경) under upturned main eaves (x=10, x=69)
    for bx, by in ((10, 32), (69, 32)):
        c.put(bx, by, yellow[5])
        c.put(bx, by + 1, orange[3])
        c.put(bx, by + 2, glass[6])

    # Main roof ridge (용마루, x=17..62) with golden dragon-fin ornaments (취두) at ends!
    for x in range(17, 63):
        rl = int(round(2.0 * max(0.0, (abs(x - 39.5) - 13.0) / 9.0)))
        ry = 14 - rl
        c.put(x, ry - 1, teal[1])
        c.put(x, ry, glass[6] if x % 2 == 0 else teal[5])
        c.put(x, ry + 1, yellow[4] if x % 3 == 0 else teal[3])

    # Golden Dragon-Tail Ridge Finials (취두, x=15..19 and x=60..64)
    for fx, sgn in ((17, -1), (62, 1)):
        for dy in range(0, 6):
            c.put(fx + sgn * (dy // 2), 12 - dy, yellow[5] if dy >= 3 else yellow[4])
            c.put(fx + sgn * (dy // 2) - sgn, 12 - dy, orange[3] if dy < 4 else yellow[3])
            c.put_under(fx + sgn * (dy // 2) + sgn, 12 - dy, red[2])

    # 7) Centerpiece Glowing Sea-Dragon Pearl Orb (야광주, cx=39.5, cy=8, y=2..15)
    # Outer aqua luminescence halo (strictly opaque palette colors — crisp pixel aura rings + rising bubbles!)
    for y in range(2, 15):
        for x in range(33, 47):
            dx = x - 39.5
            dy = y - 8.0
            d = math.sqrt(dx * dx + dy * dy)
            if d <= 4.3:
                # Lustrous 3D sacred pearl orb!
                if d > 3.4:
                    c.put(x, y, teal[4] if (dx + dy > 0) else glass[5])
                elif dx < -0.5 and dy < -0.5:
                    c.put(x, y, white[6])
                elif dx + dy < 1.2:
                    c.put(x, y, cwhite[5])
                else:
                    c.put(x, y, glass[6])
            elif 4.3 < d <= 5.6 and ((x + y) % 2 == 0):
                # Radiant pixel shimmer crown around pearl
                c.put_under(x, y, glass[5] if dy < 0 else teal[4])

    # Golden dragon-claw / flame cradle gripping the pearl at ridge apex (x=34..45, y=10..15)
    claw_pts = [
        (34, 11, yellow[5]), (35, 12, yellow[5]), (36, 13, yellow[4]), (37, 13, orange[4]),
        (45, 11, yellow[4]), (44, 12, yellow[5]), (43, 13, yellow[4]), (42, 13, orange[3]),
        (38, 13, yellow[5]), (39, 13, yellow[5]), (40, 13, yellow[5]), (41, 13, yellow[4]),
        (37, 14, orange[2]), (38, 14, yellow[3]), (39, 14, yellow[4]), (40, 14, yellow[3]), (41, 14, orange[2]),
    ]
    for qx, qy, qcol in claw_pts:
        c.put(qx, qy, qcol)

    # Rising tiny underwater pearl bubbles around gate crown
    for bx, by, br in [(27, 8, 1), (31, 4, 0), (50, 5, 1), (54, 9, 0)]:
        if br == 0:
            c.put(bx, by, glass[6])
        else:
            c.put(bx, by - 1, white[6])
            c.put(bx - 1, by, glass[6])
            c.put(bx + 1, by, teal[4])
            c.put(bx, by + 1, teal[4])

    return c


# ==============================================================================
# 5. js-ogv2-biome-dungeon-stairs.png (3x3 = 48x48px)
#    사냥굴 1~10굴 계단 입구 — Recessed carved stone archway with descending
#    underground stone steps leading into shadow, flanked by iron wall torches.
# ==============================================================================
def gen_dungeon_stairs(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(48, 48)
    stone = R["stone"]
    flag = R["flagstone"]
    pave = R["pavement"]
    asphalt = R["asphalt"]
    kuro = R["kuro"]
    steel = R["steel"]
    moss = R["moss"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]
    cream = R["cream"]
    rooftile = R["rooftile"]
    ink = R["ink"]

    # 1) Grounded bottom-right contact shadow
    for y in range(38, 47):
        for x in range(4, 46):
            if (5 <= x <= 45 and 40 <= y <= 45) or (12 <= x <= 37 and 42 <= y <= 46):
                edge = (x >= 44 or y >= 45)
                c.put_under(x, y, ink[1] if edge else ink[0])

    # 2) Massive 3/4 Stone Bunker Roof Slab (윗면 y=3..16, x=4..43 — ~30% visible top!)
    for y in range(3, 17):
        t = (y - 3) / 13.0
        x0 = int(round(6 - t * 2.0))
        x1 = int(round(41 + t * 2.0))
        for x in range(x0, x1 + 1):
            if y == 3 or x in (x0, x1):
                c.put(x, y, stone[1] if x <= 24 else stone[0])
            elif y == 16:
                # Crisp front top cornice highlight
                c.put(x, y, stone[6] if x < 30 else stone[5])
            else:
                # Heavy cyclopean roof slabs with mortar lines
                mortar = (y in (7, 12)) or ((x + (5 if 7 < y <= 12 else 0)) % 10 == 0)
                if mortar:
                    c.put(x, y, stone[1])
                else:
                    n = h2d(x, y, 52)
                    if x < 28 and y < 11 and n > 140:
                        c.put(x, y, stone[5])
                    elif n > 85:
                        c.put(x, y, stone[4] if x < 34 else flag[3])
                    else:
                        c.put(x, y, flag[4] if x < 26 else stone[3])

    # Moss tufts tucked into top slab stone joints
    for mx, my in [(10, 7), (11, 7), (12, 8), (33, 12), (34, 12), (35, 11), (7, 14), (8, 15)]:
        c.put(mx, my, moss[3] if (mx + my) % 2 == 0 else moss[2])

    # 3) Front Stone Facade, Flanking Buttress Piers & Carved Arch Ring (y=17..44, x=4..43)
    for y in range(17, 44):
        for x in range(4, 44):
            if x in (4, 43) or y == 43:
                c.put(x, y, stone[0] if (x == 43 or y == 43) else stone[1])
                continue
            # Check if inside central archway opening (x=13..34, arched top y=19..26)
            dx_arch = (x - 23.5) / 11.0
            arch_top_y = 20.0 + 5.5 * (dx_arch * dx_arch)
            if 13 <= x <= 34 and y >= arch_top_y:
                continue

            # Carved Keystone & Voussoir Arch Ring around opening!
            ring_d = y - (arch_top_y - 3.2)
            if 11 <= x <= 36 and 0.0 <= ring_d <= 3.2 and y <= 28:
                is_keystone = (22 <= x <= 25 and y <= 21)
                c.put(x, y, stone[5] if is_keystone else (stone[4] if x < 24 else stone[3]))
                continue

            # Ashlar stone block courses on flanking piers (x=5..12 and x=35..42)
            joint = (y % 5 == 1) or ((x + (3 if (y // 5) % 2 == 1 else 0)) % 7 == 0)
            # Warm torchlight glow near torches at (9, 25) and (38, 25)!
            d_torch = min(abs(x - 9) + abs(y - 24), abs(x - 38) + abs(y - 24))
            if joint:
                c.put(x, y, stone[1])
            elif d_torch <= 5:
                c.put(x, y, rooftile[5] if d_torch <= 3 else cream[3])
            else:
                c.put(x, y, stone[4] if (x < 13 and y < 32) else (stone[3] if y < 37 else pave[2]))

    # Plinth base blocks on left (x=3..13, y=39..44) and right (x=34..44, y=39..44)
    for px0, px1 in ((3, 13), (34, 44)):
        for y in range(39, 45):
            for x in range(px0, px1 + 1):
                if x in (px0, px1) or y == 44:
                    c.put(x, y, stone[0])
                elif y == 39:
                    c.put(x, y, stone[5] if px0 == 3 else stone[4])
                else:
                    c.put(x, y, stone[3] if (x + y) % 3 != 0 else moss[2])

    # 4) Recessed Descending Underground Stone Steps into Abyss (x=13..34, y=20..44)
    # First fill interior with deep subterranean shadow + inner side cheek walls!
    for y in range(20, 45):
        for x in range(13, 35):
            dx_arch = (x - 23.5) / 11.0
            if y < 20.0 + 5.5 * (dx_arch * dx_arch):
                continue
            # Recessed inner side walls (x=13..15 and x=32..34) showing 3D tunnel thickness!
            if x <= 15:
                c.put(x, y, pave[1] if y > 32 else (asphalt[1] if y > 26 else ink[0]))
            elif x >= 32:
                c.put(x, y, asphalt[1] if y > 34 else (asphalt[0] if y > 28 else ink[0]))
            else:
                c.put(x, y, ink[0])

    # 6 Descending 3/4 Stone Steps!
    # Foreground bottom threshold step (y=41..44) is widest & brightest, narrowing & darkening inward!
    steps_spec = [
        # (y_top, y_bot, x0, x1, nosing_col, tread_col, riser_col)
        (25, 27, 17, 30, asphalt[2], asphalt[0], ink[0]),
        (28, 30, 16, 31, pave[2], asphalt[1], asphalt[0]),
        (31, 33, 16, 31, pave[3], pave[1], asphalt[0]),
        (34, 36, 15, 32, stone[3], pave[2], asphalt[1]),
        (37, 40, 14, 33, stone[4], stone[2], pave[1]),
        (41, 44, 13, 34, stone[5], stone[3], stone[1]),
    ]
    for y0, y1, sx0, sx1, c_nose, c_tread, c_riser in steps_spec:
        for y in range(y0, y1 + 1):
            for x in range(sx0, sx1 + 1):
                if x in (sx0, sx1) and y0 >= 37:
                    c.put(x, y, stone[1])
                elif y == y0:
                    # Bright step nosing edge (with subtle warm torchlight reflection at sides)
                    is_joint = ((x - 14) % 6 == 0)
                    c.put(x, y, c_riser if is_joint else c_nose)
                elif y == y1:
                    c.put(x, y, c_riser)
                else:
                    c.put(x, y, c_tread)

    # 5) Twin Blazing Iron Wall Torches on Flanking Stone Piers (cx=9 and cx=38, y=19..33)
    for tcx in (9, 38):
        # Iron wall ring & angled bracket (y=26..32)
        c.vline(tcx, 26, 32, kuro[1])
        c.put(tcx - 1, 29, steel[3])
        c.put(tcx + 1, 29, kuro[0])
        c.hline(tcx - 1, tcx + 1, 26, steel[4])
        c.hline(tcx - 2, tcx + 2, 25, kuro[2])
        # Flickering pixel fire (y=19..24)
        c.hline(tcx - 1, tcx + 1, 24, orange[4])
        c.put(tcx, 24, cream[6])
        c.hline(tcx - 2, tcx + 1, 23, orange[4])
        c.put(tcx, 23, yellow[5])
        c.put(tcx - 1, 23, yellow[5])
        c.hline(tcx - 1, tcx + 1, 22, yellow[4])
        c.put(tcx, 22, cream[6])
        c.put(tcx - 1, 21, orange[4])
        c.put(tcx, 21, yellow[5])
        c.put(tcx, 20, orange[3])
        c.put(tcx + (1 if tcx == 9 else -1), 19, red[3])

    return c


# ==============================================================================
# 6. js-ogv2-biome-seonang-tree.png (4x5 = 64x80px)
#    대형 성황당 부활 신목 — Massive gnarled ancient sacred tree wrapped with
#    vibrant Korean obangsaek (5-color) cloth ribbons, stone cairn (doltap)
#    altar at roots (the iconic Baram revival shrine!).
# ==============================================================================
def gen_seonang_tree(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(64, 80)
    foliage = R["foliage"]
    lawn = R["lawn"]
    moss = R["moss"]
    wood = R["wood"]
    dwood = R["darkwood"]
    cedar = R["cedar"]
    stone = R["stone"]
    flag = R["flagstone"]
    straw = R["straw"]
    blue = R["blue"]
    red = R["red"]
    yellow = R["yellow"]
    white = R["white"]
    navy = R["navy"]
    glass = R["glass"]
    orange = R["orange"]
    ink = R["ink"]

    # 1) Rich two-tone grounded contact shadow at base (y=66..78, x=6..59)
    c.ellipse_under(33, 72, 24, 5.5, ink[0])
    c.ellipse_under(18, 74, 11, 4.0, ink[0])
    for y in range(67, 79):
        for x in range(6, 60):
            if c.get(x, y) == (0, 0, 0, 0):
                # 1px outer feathered rim using ink[1]
                for ndx, ndy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    if c.get(x + ndx, y + ndy) == ink[0]:
                        c.put(x, y, ink[1])
                        break

    # 2) Massive Gnarled Ancient Zelkova Trunk, Upper Boughs & Sprawling Roots (y=32..74)
    # Upper fork branches reaching into canopy (y=31..44)
    branches = [
        (28, 43, 17, 34, 3),
        (34, 42, 31, 31, 3),
        (39, 43, 50, 35, 3),
    ]
    for x0, y0, x1, y1, rad in branches:
        steps = max(abs(x1 - x0), abs(y1 - y0))
        for i in range(steps + 1):
            bx = int(round(x0 + (x1 - x0) * i / steps))
            by = int(round(y0 + (y1 - y0) * i / steps))
            for dx in range(-rad, rad + 1):
                c.put(bx + dx, by, dwood[1] if abs(dx) == rad else (wood[4] if dx < 0 else dwood[3]))

    # Main twisted trunk body (y=41..72, x=22..44)
    for y in range(41, 73):
        t = (y - 41) / 31.0
        twist = math.sin(y * 0.22) * 1.3
        cx_t = 33.5 + twist * 0.6
        flare = 6.2 + (t ** 2.4) * 7.5
        x_left = int(round(cx_t - flare))
        x_right = int(round(cx_t + flare))
        for x in range(x_left, x_right + 1):
            nx = (x - cx_t) / max(1.0, flare)
            if x == x_left or x == x_right:
                c.put(x, y, dwood[0] if x == x_right else dwood[1])
                continue
            # Deep canopy cast shadow right under leaves (y=41..45)
            if y <= 44:
                c.put(x, y, dwood[1] if nx < 0 else dwood[0])
                continue
            # Flowing diagonal bark ridges
            ridge = int(round(x + twist * 1.5 + (y - 45) * 0.25)) % 4
            if ridge == 0:
                col = dwood[2] if nx < 0.2 else dwood[1]
            elif nx < -0.35:
                col = cedar[4] if (y % 3 != 0) else wood[5]
            elif nx < 0.15:
                col = wood[4] if ridge == 1 else wood[3]
            elif nx < 0.55:
                col = wood[2] if ridge == 2 else dwood[3]
            else:
                col = dwood[2]
            c.put(x, y, col)

    # Ancient gnarled bark hollow (옹이, x=32..36, y=56..61)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) + abs(dy) <= 3:
                px, py = 34 + dx, 59 + dy
                if abs(dx) <= 1 and abs(dy) <= 1:
                    c.put(px, py, ink[0] if dy >= 0 else dwood[0])
                else:
                    c.put(px, py, cedar[4] if (dx + dy < 0) else dwood[2])

    # Sprawling gnarled surface roots gripping earth (y=68..74)
    root_arms = [
        (27, 69, 21, 73), (31, 70, 28, 74), (36, 70, 38, 74), (40, 69, 48, 73), (42, 68, 51, 71)
    ]
    for rx0, ry0, rx1, ry1 in root_arms:
        c.line(rx0, ry0, rx1, ry1, wood[4])
        c.line(rx0, ry0 + 1, rx1, ry1 + 1, dwood[2])
        c.line(rx0, ry0 + 2, rx1, ry1 + 2, dwood[0])

    # 3) Multi-Layered Clustered Ancient Canopy (9 overlapping organic bough clusters, y=3..45)
    # Following mc-c-city-tree-keyaki.png gold standard: crisp 2-4px leaf tufts, soft bough pockets,
    # outer silhouette contour added cleanly after bough sculpting (zero hard broccoli rings inside!).
    canopy_mask: set[tuple[int, int]] = set()
    clusters = [
        # Back/lower shady boughs first: (cx, cy, rx, ry, tier_brightness)
        (14, 34, 11, 9, -1),
        (50, 35, 11, 9, -1),
        (32, 36, 15, 9, -1),
        # Mid canopy boughs
        (13, 23, 11, 10, 0),
        (50, 24, 11, 10, 0),
        (32, 25, 15, 11, 0),
        # Sunlit upper crown boughs
        (20, 15, 11, 9, 1),
        (43, 16, 11, 9, 1),
        (31, 11, 12, 8, 2),
    ]
    for idx, (ccx, ccy, crx, cry, tier) in enumerate(clusters):
        for y in range(ccy - cry - 2, ccy + cry + 3):
            for x in range(ccx - crx - 2, ccx + crx + 3):
                nx = (x - ccx) / float(crx)
                ny = (y - ccy) / float(cry)
                ang = math.atan2(ny, nx)
                scallop = 0.15 * math.sin(ang * 7.0 + idx * 1.7) + 0.08 * math.cos(ang * 11.0 - idx)
                d2 = nx * nx + ny * ny
                if d2 > 1.0 + scallop:
                    continue
                canopy_mask.add((x, y))

                # Soft underside bough pocket shadow only along bottom-right crescent of upper boughs!
                if d2 > 0.76 + scallop and (ny > 0.35 or (ny > 0.05 and nx > 0.45)):
                    c.put(x, y, foliage[1] if tier >= 1 else foliage[0])
                    continue

                # 2x2 / 3x2 clustered leaf-tuft lighting (not 1px noise!)
                tx, ty = (x + idx) // 2, (y + idx // 2) // 2
                tuft = (h2d(tx, ty, 200 + idx * 13) / 255.0 - 0.5) * 0.42
                local_leaf = 0.12 if (x % 2 == 0 and y % 2 == 0) else (-0.08 if (x % 2 == 1 and y % 2 == 1) else 0.0)
                global_light = -0.22 * ((x - 31.0) / 26.0) - 0.32 * ((y - 23.0) / 20.0)
                light = -0.36 * nx - 0.48 * ny + global_light + 0.14 * tier + tuft + local_leaf

                if light > 0.62:
                    col = foliage[6]
                elif light > 0.34:
                    col = foliage[5]
                elif light > 0.08:
                    col = foliage[4] if (tx + ty) % 3 != 0 else lawn[4]
                elif light > -0.18:
                    col = foliage[3]
                elif light > -0.42:
                    col = foliage[2]
                else:
                    col = foliage[1]
                c.put(x, y, col)

    # Outer foliage selective contour around canopy silhouette only (foliage[1] sunlit top-left, foliage[0] shaded)
    for (x, y) in list(canopy_mask):
        is_border = any((x + dx, y + dy) not in canopy_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_border:
            c.put(x, y, foliage[1] if (x < 34 and y < 22) else foliage[0])

    # Peek-through dark wood branch forks inside lower canopy pockets for authentic ancient tree depth!
    for bx, by in [(21, 35), (22, 36), (23, 37), (43, 36), (42, 37), (31, 34), (32, 35)]:
        c.put(bx, by, dwood[2] if bx < 33 else dwood[1])

    # Extra crisp individual leaf-tip highlights on sunlit upper-left crown
    sun_tufts = [
        (24, 6), (25, 6), (29, 4), (30, 4), (31, 5), (15, 12), (16, 11), (17, 12),
        (10, 19), (11, 18), (22, 12), (23, 11), (36, 8), (37, 9), (26, 19), (27, 18),
    ]
    for lx, ly in sun_tufts:
        c.put(lx, ly, foliage[6])
        c.put(lx + 1, ly + 1, foliage[5])

    # 4) Sacred Straw Rope (금줄) & Vibrant Obangsaek (오방색 5-Color) Cloth Ribbons!
    # Triple-wrapped golden straw Geumjul around trunk waist (x=25..41, y=47..53)
    for ry in (47, 50, 53):
        for rx in range(26, 42):
            braid = (rx + ry) % 3
            c.put(rx, ry, straw[5] if (braid == 0 and rx < 36) else (straw[4] if braid == 1 else straw[2]))
            c.put(rx, ry + 1, straw[2] if rx < 37 else straw[0])

    # White ritual folded Hanji paper strips (백지 고깔) tucked into Geumjul
    for hx in (28, 39):
        c.vline(hx, 51, 55, white[6])
        c.vline(hx + 1, 52, 56, white[4])

    # Five Obangsaek Ribbons hanging from trunk Geumjul (청·적·황·백·흑/남)
    trunk_ribbons = [
        (27, 52, 9, blue[4], blue[2]),      # 청 (Blue)
        (30, 53, 11, red[4], red[2]),       # 적 (Red)
        (33, 53, 10, yellow[5], yellow[3]), # 황 (Yellow)
        (36, 53, 11, white[6], white[3]),   # 백 (White)
        (39, 52, 9, navy[4], navy[2]),      # 흑/현 (Deep Indigo)
    ]
    for rx, ry0, rlen, c_hi, c_lo in trunk_ribbons:
        for dy in range(0, rlen):
            sway = 1 if (3 <= dy <= 6) else (2 if dy >= 8 else 0)
            c.put(rx + sway, ry0 + dy, c_hi if dy < rlen - 2 else c_lo)
            if dy < rlen - 1:
                c.put(rx + sway + 1, ry0 + dy, c_lo)

    # Flowing Obangsaek Canopy Streamers tied to outer lower branches (highly visible!)
    canopy_ribbons = [
        (12, 39, 12, red[4], red[2], -1),
        (16, 41, 10, yellow[5], yellow[3], -1),
        (20, 42, 9, blue[4], blue[2], -1),
        (46, 42, 10, white[6], white[3], 1),
        (50, 40, 12, blue[4], blue[2], 1),
        (53, 38, 11, red[4], red[2], 1),
    ]
    for rx, ry0, rlen, c_hi, c_lo, sdir in canopy_ribbons:
        # Knot on branch
        c.put(rx, ry0 - 1, straw[4])
        for dy in range(0, rlen):
            wave = int(round(math.sin(dy * 0.55) * 1.2)) + (dy // 5) * sdir
            px, py = rx + wave, ry0 + dy
            c.put(px, py, c_hi if dy % 3 != 2 else c_lo)
            if dy < rlen - 2:
                c.put(px + 1, py, c_lo)

    # 5) Iconic Conical Stone Cairn (성황당 돌탑, x=7..26, y=52..75) at Left Roots!
    cairn_stones = [
        # Bottom wide foundation course (y=72..74)
        (10, 73, 3, 2), (15, 73, 3, 2), (20, 73, 3, 2), (24, 72, 3, 2),
        # Course 2 (y=69..71)
        (11, 69, 3, 2), (16, 70, 3, 2), (21, 69, 3, 2),
        # Course 3 (y=65..67)
        (12, 66, 3, 2), (17, 66, 3, 2), (21, 66, 2, 2),
        # Course 4 (y=62..64)
        (14, 63, 3, 2), (18, 63, 3, 2),
        # Course 5 (y=59..61)
        (15, 60, 2, 2), (18, 60, 2, 2),
        # Course 6 & Pointed Wish Capstone (y=53..58)
        (16, 57, 3, 2),
        (16, 54, 2, 2),
    ]
    for i, (sx, sy, srx, sry) in enumerate(cairn_stones):
        rmp = stone if (i % 2 == 0) else flag
        c.draw_cobble(sx, sy, srx, sry, rmp, seed=301 + i * 11)
    # Pointed top wish pebble!
    c.put(16, 51, stone[5])
    c.put(16, 52, stone[5])
    c.put(17, 52, stone[2])
    # Tiny moss flecks on lower cairn stones
    c.put(10, 72, moss[3])
    c.put(22, 72, moss[2])

    # 6) Revival Shrine Stone Offering Table (상석) & Pure Water Bowl (정화수 사발) on Right Root (x=38..51, y=66..75)
    # Flat dressed granite offering slab
    for y in range(69, 75):
        for x in range(38, 51):
            if y == 69:
                c.put(x, y, stone[5] if x < 47 else stone[4])
            elif y == 70:
                c.put(x, y, stone[4])
            elif y == 74 or x in (38, 50):
                c.put(x, y, stone[0])
            else:
                c.put(x, y, stone[2] if x > 44 else stone[3])

    # White Joseon porcelain bowl filled with clear spring water (정화수, x=41..46, y=65..69)
    c.hline(42, 45, 65, white[6])
    c.hline(42, 45, 66, glass[5])  # clear water surface in 3/4 view!
    c.put(41, 66, white[6])
    c.put(46, 66, white[4])
    c.hline(41, 46, 67, white[5])
    c.hline(42, 45, 68, white[3])
    c.put(46, 67, white[2])

    # Small glowing ritual candle on right side of slab (x=48..49, y=65..69)
    c.vline(48, 67, 69, white[5])
    c.vline(49, 67, 69, white[3])
    c.put(48, 65, yellow[5])
    c.put(48, 66, orange[4])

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
        ("js-ogv2-biome-haunted-house.png", gen_haunted_house),
        ("js-ogv2-biome-bone-altar.png", gen_bone_altar),
        ("js-ogv2-biome-ice-igloo.png", gen_ice_igloo),
        ("js-ogv2-biome-dragon-gate.png", gen_dragon_gate),
        ("js-ogv2-biome-dungeon-stairs.png", gen_dungeon_stairs),
        ("js-ogv2-biome-seonang-tree.png", gen_seonang_tree),
    ]

    for filename, fn in targets:
        canvas = fn(ramps)
        stats = validate_canvas(filename, canvas, allowed)
        out_path = PIECES_DIR / filename
        canvas.img.save(out_path, format="PNG")
        print(
            f"[OK] {filename:36s} {stats['w']:2d}x{stats['h']:2d} "
            f"opaque={stats['opaque']:4d} pv={stats['pv']} av={stats['av']} black={stats['black']}"
        )


if __name__ == "__main__":
    main()
