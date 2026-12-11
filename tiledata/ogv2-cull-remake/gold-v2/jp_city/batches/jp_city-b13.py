#!/usr/bin/env python3
"""Gold-Standard object-gen-v2 micro-batch generator for jp_city-b13 (10 office & lounge items).

Every sprite is authored with dedicated pixel-level 3/4 orthographic craftsmanship
using strictly locked colors from harness/object-gen-v2/palettes/fable-city.json
with binary alpha (0 or 255) and zero pure black (#000000).
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "jp_city-b13_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            s = h.lstrip("#")
            r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    """Exact integer RGBA pixel canvas enforcing binary alpha & palette safety."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.img.load()

    def put(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def hspan(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.put(x, y, col)

    def vspan(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.put(x, y, col)

    def fill(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, col)

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def outline_region(
        self,
        out_col: tuple[int, int, int, int],
        x0: int = 0,
        y0: int = 0,
        x1: int | None = None,
        y1: int | None = None,
        allowed: set[tuple[int, int, int, int]] | None = None,
    ) -> None:
        """Non-mutating 4-neighbor outline pass around opaque pixels (or `allowed` set)."""
        xmax = (self.w - 1) if x1 is None else x1
        ymax = (self.h - 1) if y1 is None else y1
        to_set: list[tuple[int, int]] = []
        for y in range(y0, ymax + 1):
            for x in range(x0, xmax + 1):
                if self.px[x, y][3] == 0:
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < self.w and 0 <= ny < self.h:
                            ncol = self.px[nx, ny]
                            if ncol[3] == 255 and (allowed is None or ncol in allowed):
                                to_set.append((x, y))
                                break
        for x, y in to_set:
            self.px[x, y] = out_col

    def save(self, path: Path) -> None:
        self.img.save(path, format="PNG")


# ---------------------------------------------------------------------------
# 1. jp-in-of-coat-rack (16x48)
# 검은 철제 옷걸이 스탠드 — 둥근 받침, 기둥, 위 갈고리에 남색 코트 한 벌과 회색 목도리.
# ---------------------------------------------------------------------------
def build_coat_rack() -> Canvas:
    c = Canvas(16, 48)
    kuro = R["kuro"]
    steel = R["steel"]
    navy = R["navy"]
    kaw = R["kawara"]
    ibushi = R["ibushi"]
    cw = R["coolwhite"]
    ink = R["ink"]

    # Ground shadow (bottom-right offset)
    c.hspan(5, 13, 46, ink[0])
    c.hspan(4, 14, 45, ink[0])

    # 3/4 Round Heavy Black-Iron Base (y=40..45, x=2..13)
    c.hspan(5, 10, 40, kuro[0])
    c.hspan(3, 12, 41, kuro[0])
    c.fill(2, 42, 13, 44, kuro[0])
    c.hspan(4, 11, 45, kuro[0])
    # Top elliptical iron disc face
    c.hspan(5, 10, 41, kuro[3])
    c.put(5, 41, kuro[5])
    c.put(6, 41, kuro[4])
    c.hspan(3, 12, 42, kuro[2])
    c.put(3, 42, kuro[4])
    c.put(4, 42, kuro[5])
    c.put(5, 42, kuro[4])
    c.put(11, 42, kuro[1])
    c.put(12, 42, kuro[1])
    # Front disc rim thickness
    c.hspan(3, 12, 43, kuro[2])
    c.put(3, 43, kuro[3])
    c.put(4, 43, kuro[3])
    c.hspan(9, 12, 43, kuro[1])
    c.hspan(4, 11, 44, kuro[1])

    # Center iron pole (x=7..8, outlined at x=6,9)
    c.fill(6, 4, 9, 42, kuro[0])
    c.vspan(7, 4, 41, kuro[4])
    c.vspan(8, 4, 41, kuro[2])
    c.vspan(7, 5, 10, steel[4])
    # Decorative iron collar ring near base
    c.put(7, 41, steel[4])
    c.put(8, 41, kuro[2])
    # Top finial knob (y=2..4)
    c.hspan(7, 8, 2, kuro[0])
    c.fill(6, 3, 9, 4, kuro[0])
    c.put(7, 3, steel[5])
    c.put(8, 3, kuro[3])
    c.put(7, 4, kuro[4])
    c.put(8, 4, kuro[2])

    # Curved wrought-iron top crown hooks (y=4..8)
    # Left upper hook arm with ball finial
    c.put(3, 4, kuro[0])
    c.put(2, 5, kuro[0])
    c.put(3, 5, steel[5])
    c.put(4, 5, kuro[0])
    c.hspan(3, 6, 6, kuro[3])
    c.put(4, 6, kuro[4])
    c.hspan(4, 6, 7, kuro[0])
    # Right upper hook arm with ball finial
    c.put(12, 4, kuro[0])
    c.put(13, 5, kuro[0])
    c.put(12, 5, steel[5])
    c.put(11, 5, kuro[0])
    c.hspan(9, 12, 6, kuro[2])
    c.put(11, 6, kuro[3])
    c.hspan(9, 12, 7, kuro[0])

    # Hanging Navy Wool Coat on left/front-left hook (x=2..9, y=8..35)
    c.fill(3, 8, 8, 34, navy[0])
    c.fill(2, 11, 8, 27, navy[0])
    c.fill(3, 24, 9, 34, navy[0])
    c.hspan(4, 8, 35, navy[0])

    # Coat collar & 3/4 draped shoulder volume (y=8..12)
    c.hspan(4, 7, 8, navy[3])
    c.put(5, 8, navy[4])
    c.put(6, 8, kaw[3])  # inner collar peek
    c.hspan(3, 7, 9, navy[3])
    c.put(4, 9, navy[5])
    c.put(5, 9, navy[4])
    c.put(7, 9, navy[2])
    c.hspan(3, 8, 10, navy[3])
    c.put(3, 10, navy[4])
    c.put(4, 10, navy[4])
    c.put(7, 10, navy[2])
    c.put(8, 10, navy[1])

    # Coat wool body & natural hanging sleeve (y=11..34)
    for y in range(11, 34):
        if y <= 26:
            c.put(3, y, navy[4] if y < 20 else navy[3])  # outer lit sleeve
            c.put(4, y, navy[3])
            c.put(5, y, navy[1] if 13 <= y <= 25 else navy[2])  # sleeve seam shadow
        else:
            c.put(4, y, navy[3])
            c.put(5, y, navy[3] if y < 31 else navy[2])
        c.put(6, y, navy[2])
        c.put(7, y, navy[2] if y < 23 else navy[1])
        if y >= 25:
            c.put(8, y, navy[1])

    # Sleeve cuff edge at y=25..26
    c.put(3, 25, navy[4])
    c.put(4, 25, navy[3])
    c.put(3, 26, navy[2])
    c.put(4, 26, navy[1])

    # Tailored lapel edge & subtle horn/silver buttons
    c.vspan(6, 11, 16, navy[3])
    c.put(6, 12, navy[4])
    c.put(7, 18, kaw[5])
    c.put(7, 22, kaw[5])
    c.put(7, 26, kaw[4])

    # Soft vertical wool drape folds at bottom hem (y=31..34)
    c.put(6, 31, navy[1])
    c.put(6, 32, navy[1])
    c.put(4, 33, navy[3])
    c.put(5, 33, navy[2])
    c.put(6, 33, navy[1])
    c.put(7, 33, navy[2])
    c.put(8, 33, navy[1])
    c.hspan(4, 8, 34, navy[1])
    c.put(4, 34, navy[2])

    # Cast shadow of coat onto iron pole
    c.vspan(8, 35, 37, kuro[1])

    # Cozy Grey Wool Scarf draped on right hook (x=8..13, y=7..24)
    c.fill(8, 7, 12, 12, kuro[0])
    c.fill(9, 11, 13, 21, kuro[0])
    c.fill(10, 20, 13, 24, kuro[0])
    # Top loop knot over hook (y=7..10)
    c.hspan(9, 11, 7, ibushi[6])
    c.put(9, 7, cw[5])
    c.hspan(8, 11, 8, ibushi[5])
    c.put(8, 8, ibushi[6])
    c.put(11, 8, ibushi[3])
    c.hspan(8, 12, 9, ibushi[4])
    c.put(9, 9, ibushi[6])
    c.put(12, 9, ibushi[2])
    c.hspan(9, 12, 10, ibushi[3])
    c.put(9, 10, ibushi[5])
    # Inner shorter scarf tail (x=9..10, y=11..19)
    for y in range(11, 19):
        c.put(9, y, ibushi[5])
        c.put(10, y, ibushi[3])
    c.hspan(9, 10, 17, kaw[3])  # woven stripe
    c.put(9, 19, ibushi[4])     # fringe tooth
    c.put(10, 19, kuro[0])

    # Outer longer scarf tail (x=11..12, y=11..23)
    for y in range(11, 22):
        c.put(11, y, ibushi[6] if y < 16 else ibushi[5])
        c.put(12, y, ibushi[4] if y < 16 else ibushi[3])
    c.hspan(11, 12, 19, kaw[3])  # woven stripe
    c.put(11, 19, kaw[4])
    c.put(11, 22, ibushi[5])
    c.put(12, 22, ibushi[3])
    c.put(11, 23, ibushi[4])     # fringe teeth
    c.put(12, 23, kuro[0])
    c.put(10, 24, CLEAR)
    c.put(13, 24, CLEAR)

    return c


# ---------------------------------------------------------------------------
# 2. jp-in-of-plant-big (16x48)
# 키 1.6m 의 큰 관엽 식물(드라세나) — 흰 원통 화분 위로 가는 줄기 셋과 길쭉한 잎 덩이가 솟는다.
# ---------------------------------------------------------------------------
def build_plant_big() -> Canvas:
    c = Canvas(16, 48)
    wh = R["white"]
    cw = R["coolwhite"]
    soil = R["soil"]
    cedar = R["cedar"]
    straw = R["straw"]
    wood = R["wood"]
    fol = R["foliage"]
    grn = R["green"]
    ink = R["ink"]

    # Ground shadow
    c.hspan(4, 14, 46, ink[0])
    c.hspan(5, 13, 47, ink[0])

    # --- White Ceramic Cylinder Planter (y=31..45, x=2..13) ---
    # 5px tall 3/4 Elliptical Top Cap (y=31..35)
    c.hspan(5, 10, 30, ink[0])
    c.hspan(3, 12, 31, ink[0])
    c.fill(2, 32, 13, 44, ink[0])
    c.hspan(3, 12, 45, ink[0])

    c.hspan(5, 10, 31, wh[6])
    c.put(9, 31, wh[5])
    c.put(10, 31, wh[4])
    c.hspan(3, 12, 32, wh[5])
    c.put(3, 32, wh[6])
    c.put(12, 32, cw[2])
    # Visible dark potting soil inside ellipse (x=4..11, y=32..34)
    c.hspan(5, 10, 32, soil[1])
    c.hspan(4, 11, 33, soil[2])
    c.put(5, 33, soil[3])
    c.put(8, 33, soil[1])
    c.put(10, 33, soil[0])
    c.hspan(5, 10, 34, soil[1])
    c.put(6, 34, soil[2])
    # Front lip of ceramic rim (y=34..35)
    c.put(3, 33, wh[6])
    c.put(12, 33, cw[2])
    c.put(3, 34, wh[6])
    c.put(4, 34, wh[6])
    c.put(11, 34, wh[4])
    c.put(12, 34, cw[1])
    c.hspan(4, 11, 35, wh[6])
    c.put(9, 35, wh[5])
    c.put(10, 35, wh[4])
    c.put(11, 35, cw[2])

    # Cylindrical white ceramic body (y=36..44, x=3..12)
    for y in range(36, 45):
        c.put(3, y, wh[5])
        c.put(4, y, wh[6])
        c.put(5, y, wh[6])
        c.put(6, y, wh[5])
        c.put(7, y, wh[5])
        c.put(8, y, wh[4])
        c.put(9, y, wh[3])
        c.put(10, y, cw[2])
        c.put(11, y, cw[1])
        c.put(12, y, cw[0])

    # Ceramic base saucer ring (y=42..44)
    c.hspan(3, 12, 42, cw[1])
    c.put(4, 42, wh[4])
    c.put(5, 42, wh[4])
    c.put(12, 42, ink[0])
    c.put(3, 44, ink[0])
    c.put(12, 44, ink[0])
    c.hspan(5, 10, 44, wh[4])
    c.put(5, 44, wh[6])
    c.put(6, 44, wh[5])
    c.put(9, 44, cw[2])
    c.put(10, 44, cw[1])

    # --- Three Slender Dracaena Woody Canes Emerging Separated from Soil ---
    cane_cols = {cedar[5], cedar[4], cedar[3], straw[4], wood[2]}
    # Cane A (left slender cane: x=5 -> x=4, y=20..33)
    for y in range(27, 34):
        c.put(5, y, straw[4] if y % 3 == 0 else cedar[5])
    for y in range(20, 28):
        c.put(4, y, straw[4] if y % 3 == 0 else cedar[5])
    # Cane B (tall center cane: x=7..8 slender, y=11..33)
    for y in range(11, 34):
        c.put(7, y, straw[4] if y % 3 == 1 else cedar[5])
        if y >= 22:
            c.put(8, y, cedar[3])
    # Cane C (right-front shorter cane: x=9 -> x=10, y=24..34)
    for y in range(29, 35):
        c.put(9, y, cedar[4])
    for y in range(24, 30):
        c.put(10, y, straw[4] if y % 3 == 2 else cedar[4])

    # Outline slender canes cleanly above pot rim (y <= 30)
    c.outline_region(wood[0], 0, 10, 15, 30, allowed=cane_cols)

    # --- Three Sculpted Rosettes of Arching Dracaena Sword Leaves ---
    # Painted with solid cohesive cores (zero trapped interior outline speckle!)
    leaf_cols = set(fol) | set(grn)

    # Rosette 1: Tall Upper Crown (centered around (7, 10), y=2..16)
    c.fill(5, 7, 9, 12, fol[2])
    c.fill(4, 8, 10, 11, fol[3])
    top_blades = [
        # Upright central spears
        (7, 9, fol[5]), (7, 7, fol[5]), (7, 5, fol[6]), (7, 3, fol[6]), (8, 2, fol[5]),
        (6, 7, fol[5]), (6, 5, fol[6]), (5, 4, fol[5]), (4, 3, fol[4]),
        (8, 7, fol[4]), (8, 5, fol[5]), (9, 4, fol[4]), (10, 4, fol[3]),
        # Graceful arching upper-left sword blades
        (6, 9, fol[5]), (5, 8, fol[6]), (4, 7, fol[6]), (3, 7, fol[5]), (2, 8, fol[4]),
        # Sweeping mid-left blades
        (5, 10, fol[5]), (4, 10, fol[5]), (3, 10, fol[5]), (2, 11, fol[4]), (1, 12, fol[3]),
        # Arching upper-right & mid-right blades
        (8, 9, fol[4]), (9, 8, fol[5]), (10, 7, fol[4]), (11, 7, fol[4]), (12, 8, fol[3]),
        (9, 10, fol[4]), (10, 10, fol[4]), (11, 10, fol[3]), (12, 11, fol[3]), (13, 12, fol[2]),
        # Front drooping blades overlapping center stem
        (6, 11, fol[4]), (5, 12, fol[5]), (4, 13, fol[4]), (3, 14, fol[3]),
        (7, 11, grn[4]), (7, 12, fol[5]), (7, 13, fol[4]), (6, 14, fol[2]),
        (8, 11, fol[3]), (9, 12, fol[4]), (10, 13, fol[3]), (11, 14, fol[2]),
    ]
    for bx, by, bcol in top_blades:
        c.put(bx, by, bcol)

    # Rosette 2: Mid-Left Tuft (centered around (4, 19), y=15..23)
    c.fill(3, 17, 6, 20, fol[2])
    left_blades = [
        (4, 18, fol[5]), (3, 16, fol[6]), (2, 16, fol[5]), (1, 17, fol[4]),
        (5, 17, fol[5]), (6, 16, fol[5]), (7, 17, fol[3]),
        (3, 18, fol[5]), (2, 19, fol[5]), (1, 20, fol[4]),
        (4, 19, grn[4]), (3, 20, fol[4]), (2, 21, fol[3]),
        (5, 19, fol[4]), (6, 20, fol[3]), (6, 21, fol[2]),
    ]
    for bx, by, bcol in left_blades:
        c.put(bx, by, bcol)

    # Rosette 3: Lower-Right Tuft (centered around (10, 23), y=19..28)
    c.fill(9, 21, 12, 24, fol[2])
    right_blades = [
        (10, 22, fol[5]), (9, 20, fol[5]), (8, 20, fol[4]),
        (11, 21, fol[5]), (12, 20, fol[5]), (13, 20, fol[4]), (14, 21, fol[3]),
        (11, 22, grn[4]), (12, 22, fol[4]), (13, 23, fol[4]), (14, 24, fol[3]),
        (9, 23, fol[4]), (8, 24, fol[4]), (8, 25, fol[3]),
        (10, 23, fol[4]), (11, 24, fol[3]), (12, 25, fol[3]), (13, 26, fol[2]),
    ]
    for bx, by, bcol in right_blades:
        c.put(bx, by, bcol)

    # Single clean outer outline around leaf silhouettes above the pot
    c.outline_region(fol[0], 0, 1, 15, 29, allowed=leaf_cols)
    return c


# ---------------------------------------------------------------------------
# 3. jp-in-of-vending (16x48)
# 빨간 음료 자판기(높이 1.8m) — 진열창에 색색 캔이 3단, 단마다 작은 버튼 점,
# 동전 투입구와 아래 꺼내는 칸. 글자·상표 없음.
# ---------------------------------------------------------------------------
def build_vending() -> Canvas:
    c = Canvas(16, 48)
    red = R["red"]
    aka = R["aka"]
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    glass = R["glass"]
    blue = R["blue"]
    grn = R["green"]
    org = R["orange"]
    yel = R["yellow"]
    teal = R["teal"]
    pink = R["pink"]
    cream = R["cream"]
    wood = R["wood"]
    ink = R["ink"]

    # Ground shadow & leveling feet (y=44..46)
    c.hspan(2, 14, 46, ink[0])
    c.fill(2, 44, 4, 45, kuro[0])
    c.fill(11, 44, 13, 45, kuro[0])
    c.put(3, 44, kuro[2])
    c.put(12, 44, kuro[1])

    # Outer machine cabinet silhouette (x=1..14, y=2..44)
    c.hspan(2, 13, 2, ink[0])
    c.fill(1, 3, 14, 44, ink[0])

    # --- 3/4 Top Roof Face (6px deep: y=3..8, x=2..13) ---
    c.fill(2, 3, 13, 7, red[3])
    c.hspan(2, 13, 3, red[4])
    c.put(2, 3, red[5])
    c.put(3, 3, red[5])
    c.vspan(2, 4, 7, red[4])
    c.vspan(13, 4, 7, red[2])
    c.hspan(4, 11, 5, red[2])
    c.hspan(4, 11, 6, red[4])
    # 1px Bright Front Roof Lip at y=8 + 1px Overhang Shadow at y=9
    c.hspan(2, 10, 8, red[5])
    c.hspan(11, 13, 8, red[4])
    c.hspan(2, 13, 9, red[0])

    # --- Front Red Body (y=10..43, x=2..13) ---
    for y in range(10, 44):
        c.put(2, y, red[4])
        c.hspan(3, 11, y, red[3])
        c.put(12, y, red[2])
        c.put(13, y, red[1])
    c.hspan(2, 13, 43, red[1])
    c.put(2, 43, red[2])

    # --- Illuminated Display Window (x=3..12, y=10..26) ---
    c.fill(3, 10, 12, 26, kuro[1])
    c.fill(4, 11, 11, 25, cw[4])
    c.put(4, 11, wh[6])
    c.put(5, 11, wh[6])
    c.put(4, 12, wh[6])

    # 3 Tiers of colorful drink cans + tiny selection button dots (zero text/logos)
    cans_t1 = [(4, blue[4], blue[5]), (6, grn[3], grn[5]), (8, org[3], org[5]), (10, cream[3], wh[6])]
    for cx, cbody, chi in cans_t1:
        c.vspan(cx, 11, 13, chi)
        c.vspan(cx + 1, 11, 13, cbody)
        c.put(cx, 11, steel[6])
    c.hspan(4, 11, 14, wh[6])
    for bx in (4, 6, 8, 10):
        c.put(bx, 15, kuro[2])
        c.put(bx + 1, 15, red[4] if bx >= 8 else blue[4])

    cans_t2 = [(4, red[3], red[5]), (6, yel[3], yel[5]), (8, teal[3], teal[5]), (10, pink[3], pink[5])]
    for cx, cbody, chi in cans_t2:
        c.vspan(cx, 16, 18, chi)
        c.vspan(cx + 1, 16, 18, cbody)
        c.put(cx, 16, steel[6])
    c.hspan(4, 11, 19, wh[6])
    for bx in (4, 6, 8, 10):
        c.put(bx, 20, kuro[2])
        c.put(bx + 1, 20, blue[4])

    cans_t3 = [(4, wood[3], cream[5]), (6, R["navy"][3], R["navy"][5]), (8, R["foliage"][4], R["foliage"][6]), (10, blue[3], glass[6])]
    for cx, cbody, chi in cans_t3:
        c.vspan(cx, 21, 23, chi)
        c.vspan(cx + 1, 21, 23, cbody)
        c.put(cx, 21, steel[6])
    c.hspan(4, 11, 24, wh[6])
    for bx in (4, 6, 8, 10):
        c.put(bx, 25, kuro[2])
        c.put(bx + 1, 25, red[4] if bx == 4 else grn[4])

    c.hspan(3, 12, 26, aka[2])
    c.hspan(4, 10, 26, red[4])

    # --- Mid Panel: Clean Graphic Accent Left + Coin/Bill Module Right (y=28..35) ---
    c.fill(3, 29, 7, 33, aka[2])
    c.fill(3, 29, 7, 32, wh[5])
    c.hspan(3, 7, 29, wh[6])
    c.hspan(3, 5, 31, red[4])  # clean two-tone geometric band, zero text
    c.hspan(3, 7, 32, wh[4])

    # Brushed steel coin & bill panel (x=9..12, y=28..35)
    c.fill(9, 28, 12, 35, steel[1])
    c.fill(9, 28, 11, 34, steel[4])
    c.vspan(9, 28, 34, steel[5])
    c.put(10, 29, kuro[0])
    c.put(11, 29, grn[4])
    c.hspan(10, 11, 31, kuro[0])
    c.put(11, 33, steel[6])
    c.put(10, 33, org[4])
    c.put(10, 34, kuro[1])

    # --- Lower Dispensing Pickup Chute (x=3..12, y=37..42) ---
    c.fill(3, 37, 12, 42, kuro[0])
    c.hspan(4, 11, 38, kuro[1])
    c.fill(4, 39, 11, 41, steel[2])
    c.hspan(4, 10, 39, steel[3])
    c.hspan(4, 11, 41, steel[4])
    c.hspan(3, 12, 42, red[1])

    return c


# ---------------------------------------------------------------------------
# 4. jp-in-of-lobby-sofa-n (32x32)
# 짙은 남흑색 가죽 2인 소파 — 등받이 두 쪽, 양 팔걸이, 크롬 다리. 로비 손님 대기용 (북향).
# ---------------------------------------------------------------------------
def build_lobby_sofa_n() -> Canvas:
    c = Canvas(32, 32)
    navy = R["navy"]
    kaw = R["kawara"]
    kuro = R["kuro"]
    steel = R["steel"]
    ink = R["ink"]

    # Ground shadow under suspended leather body & chrome legs
    c.fill(3, 27, 29, 29, ink[0])
    c.hspan(5, 28, 30, ink[0])

    # Recessed North outer chrome foot glints peeking at upper-side corners (y=21..24)
    c.fill(1, 21, 2, 24, kuro[0])
    c.vspan(2, 21, 23, steel[4])
    c.fill(29, 21, 30, 24, kuro[0])
    c.vspan(29, 21, 23, steel[2])

    # Foreground South Chrome Legs (x=4..5 and x=26..27, y=25..29)
    for lx in (4, 26):
        c.fill(lx - 1, 25, lx + 2, 29, kuro[0])
        c.vspan(lx, 25, 28, steel[6])
        c.vspan(lx + 1, 25, 28, steel[3])
    # Center chrome support foot peek
    c.fill(15, 25, 16, 27, kuro[0])
    c.put(15, 25, steel[4])
    c.put(16, 25, steel[2])

    # Sofa Body Silhouette:
    # North-extending armrests at left (x=2..6, y=5..24) & right (x=25..29, y=5..24),
    # North seat peek at y=6..7, and tall 2-section navy-black leather backrest in front (y=8..24)
    c.fill(2, 5, 29, 25, kuro[0])
    c.hspan(7, 24, 5, CLEAR)

    # --- Left & Right Boxy Navy-Black Leather Armrests (extending North at y=6..10) ---
    # Left armrest 3/4 top surface (x=3..6, y=6..11)
    c.fill(3, 6, 6, 11, kaw[1])
    c.hspan(3, 6, 6, kaw[3])
    c.vspan(3, 6, 11, kaw[2])
    c.put(3, 6, kaw[4])
    c.hspan(3, 5, 11, kaw[3])  # south top bevel of left armrest
    # Left armrest vertical south-facing pillar (x=3..5, y=12..23)
    for y in range(12, 24):
        c.put(3, y, kaw[2] if y < 19 else kaw[1])
        c.put(4, y, kuro[2] if y < 20 else kuro[1])
        c.put(5, y, navy[0])

    # Right armrest 3/4 top surface (x=25..28, y=6..11)
    c.fill(25, 6, 28, 11, kaw[1])
    c.hspan(25, 28, 6, kaw[2])
    c.vspan(25, 6, 11, kaw[2])
    c.vspan(28, 6, 11, kuro[1])
    c.hspan(26, 28, 11, kaw[2])  # south top bevel of right armrest
    # Right armrest vertical south-facing pillar (x=26..28, y=12..23)
    for y in range(12, 24):
        c.put(26, y, kuro[2] if y < 18 else kuro[1])
        c.put(27, y, kuro[1])
        c.put(28, y, navy[0])

    # Glimpse of North-facing leather seat cushions tucked ahead of backrest (x=7..24, y=7)
    c.hspan(7, 14, 7, kuro[2])
    c.put(15, 7, kuro[0])
    c.put(16, 7, kuro[0])
    c.hspan(17, 24, 7, kuro[1])
    c.hspan(7, 24, 8, kuro[0])

    # --- Two Plush Deep Navy-Black Leather Backrests: 3/4 Top Roll (y=9..13, 5px deep!) ---
    # Left backrest cushion top (x=7..15, y=9..13)
    c.fill(7, 9, 14, 13, kaw[1])
    c.hspan(7, 14, 9, kaw[3])
    c.put(7, 9, kaw[4])
    c.put(8, 9, kaw[4])
    c.hspan(7, 14, 10, kaw[2])
    c.hspan(7, 14, 11, kaw[2])
    c.hspan(7, 14, 12, kaw[1])
    c.hspan(7, 13, 13, kaw[3])  # subtle leather piping highlight along south upper edge
    c.put(14, 13, kaw[2])

    # Center seam between the two backrest cushions (x=15..16)
    c.vspan(15, 9, 23, kuro[0])
    c.vspan(16, 9, 13, kaw[2])

    # Right backrest cushion top (x=16..24, y=9..13)
    c.fill(16, 9, 24, 13, kaw[1])
    c.hspan(16, 24, 9, kaw[3])
    c.put(16, 9, kaw[4])
    c.hspan(16, 24, 10, kaw[2])
    c.hspan(16, 23, 11, kaw[2])
    c.hspan(16, 24, 12, kuro[2])
    c.hspan(16, 22, 13, kaw[2])
    c.hspan(23, 24, 13, kaw[1])

    # Armrest-to-backrest vertical recessed seams at x=6 and x=25
    c.vspan(6, 9, 23, kuro[0])
    c.vspan(25, 9, 23, kuro[0])

    # --- Tailored Rear Navy-Black Leather Upholstery Shell (x=7..24, y=14..23) ---
    for y in range(14, 24):
        # Left back panel (x=7..14)
        for x in range(7, 15):
            if y == 14:
                col = kuro[1]  # soft shadow right under piping roll
            elif x + y < 25:
                col = kaw[1]
            elif y < 21:
                col = kuro[2]
            else:
                col = navy[0]
            c.put(x, y, col)
        c.put(7, y, kaw[2] if (14 < y < 20) else kuro[2])

        # Right back panel (x=16..24)
        for x in range(16, 25):
            if y == 14:
                col = kuro[1]
            elif x + y < 34 and y < 19:
                col = kaw[1]
            elif y < 20:
                col = kuro[2]
            else:
                col = navy[0]
            c.put(x, y, col)
        c.put(16, y, kaw[2] if (14 < y < 19) else kuro[2])
        c.put(24, y, navy[0])

    # Subtle tailored horizontal upholstery seam at y=19
    c.hspan(7, 14, 19, kuro[1])
    c.hspan(16, 24, 19, kuro[1])
    c.hspan(7, 12, 20, kaw[1])
    c.hspan(16, 20, 20, kaw[1])

    # Sleek Brushed Chrome Structural Base Bar along y=24 (x=3..28)
    c.hspan(3, 18, 24, steel[5])
    c.hspan(4, 11, 24, steel[6])
    c.hspan(19, 28, 24, steel[3])
    c.put(15, 24, steel[4])

    return c


# ---------------------------------------------------------------------------
# 5. jp-in-ox-bar-stool (16x16)
# 높은 둥근 스툴 — 남색 천 타원 좌판을 위에서 보고(속 단추 주름),
# 검은 기둥 가운데에 은색 발 고리, 아래 둥근 받침.
# ---------------------------------------------------------------------------
def build_bar_stool() -> Canvas:
    c = Canvas(16, 16)
    navy = R["navy"]
    kuro = R["kuro"]
    steel = R["steel"]
    ink = R["ink"]

    # Ground shadow (bottom-right)
    c.hspan(5, 12, 15, ink[0])

    # Round Black Disc Base (y=12..14, x=4..11)
    c.hspan(5, 10, 12, kuro[0])
    c.hspan(4, 11, 13, kuro[0])
    c.hspan(5, 10, 14, kuro[0])
    c.put(5, 13, kuro[4])
    c.put(6, 13, kuro[3])
    c.put(7, 13, kuro[2])
    c.put(8, 13, kuro[2])
    c.put(9, 13, kuro[1])
    c.put(10, 13, kuro[1])

    # Black Central Column (x=7..8, y=7..12, cleanly narrower than ring & base!)
    c.fill(6, 7, 9, 12, kuro[0])
    c.vspan(7, 7, 12, kuro[4])
    c.vspan(8, 7, 12, kuro[2])

    # Silver Elliptical Footrest Ring around column (y=9..10, x=4..11)
    c.put(4, 9, kuro[0])
    c.put(5, 9, steel[5])
    c.put(10, 9, steel[3])
    c.put(11, 9, kuro[0])

    c.put(3, 10, kuro[0])
    c.put(4, 10, steel[6])
    c.put(5, 10, steel[6])
    c.put(6, 10, steel[5])
    c.put(7, 10, steel[5])
    c.put(8, 10, steel[4])
    c.put(9, 10, steel[3])
    c.put(10, 10, steel[3])
    c.put(11, 10, steel[2])
    c.put(12, 10, kuro[0])
    # Clean outline only under front center of ring so sides stay airy above base
    c.hspan(5, 10, 11, kuro[0])
    c.put(7, 11, kuro[3])
    c.put(8, 11, kuro[1])

    # 3/4 Elliptical Navy Fabric Seat (top y=1..5 + upholstered side rim y=5..6)
    c.hspan(5, 10, 1, navy[0])
    c.hspan(3, 12, 2, navy[0])
    c.fill(2, 3, 13, 6, navy[0])
    c.hspan(4, 11, 7, navy[0])

    # Seat top fabric surface (y=2..5, x=3..12)
    c.hspan(5, 10, 2, navy[4])
    c.put(5, 2, navy[5])
    c.put(6, 2, navy[5])
    c.put(10, 2, navy[3])

    c.hspan(3, 12, 3, navy[3])
    c.put(3, 3, navy[5])
    c.put(4, 3, navy[5])
    c.put(5, 3, navy[4])
    c.put(11, 3, navy[2])
    c.put(12, 3, navy[2])

    c.hspan(3, 12, 4, navy[3])
    c.put(3, 4, navy[4])
    c.put(4, 4, navy[4])
    c.put(11, 4, navy[2])
    c.put(12, 4, navy[1])

    # Center button tuft dimple + radiating pleat highlights
    c.put(7, 3, navy[1])
    c.put(8, 3, navy[2])
    c.put(6, 3, navy[5])
    c.put(8, 2, navy[5])
    c.put(7, 4, navy[4])
    c.put(9, 4, navy[2])

    # Seat front lip & padded thickness (y=5..6)
    c.hspan(4, 11, 5, navy[4])
    c.put(9, 5, navy[3])
    c.put(10, 5, navy[2])
    c.put(11, 5, navy[1])
    c.put(3, 5, navy[3])
    c.put(12, 5, navy[1])

    c.hspan(4, 11, 6, navy[2])
    c.put(4, 6, navy[3])
    c.put(5, 6, navy[2])
    c.hspan(8, 11, 6, navy[1])

    return c


# ---------------------------------------------------------------------------
# 6. jp-in-ox-trash-column (16x32)
# 로비의 스테인리스 원통 쓰레기통 — 위에서 보이는 둥근 쇠 뚜껑(가운데 둥근 투입구),
# 왼쪽이 밝고 오른쪽이 그늘진 몸통에 세로 결, 아래 검은 띠.
# ---------------------------------------------------------------------------
def build_trash_column() -> Canvas:
    c = Canvas(16, 32)
    steel = R["steel"]
    cw = R["coolwhite"]
    kuro = R["kuro"]
    ink = R["ink"]

    # Ground shadow (bottom-right)
    c.hspan(5, 13, 30, ink[0])
    c.hspan(4, 14, 29, ink[0])

    # Cylinder outline (x=3..12, y=4..29)
    c.hspan(5, 10, 4, steel[0])
    c.hspan(4, 11, 5, steel[0])
    c.fill(3, 6, 12, 28, steel[0])
    c.hspan(4, 11, 29, kuro[0])

    # --- 3/4 Elliptical Stainless Lid (6px tall cap: y=5..10) ---
    c.hspan(5, 10, 5, steel[5])
    c.put(5, 5, steel[6])
    c.put(6, 5, steel[6])
    c.put(10, 5, steel[4])

    c.hspan(4, 11, 6, steel[5])
    c.put(4, 6, steel[6])
    c.put(5, 6, cw[5])
    c.put(10, 6, steel[4])
    c.put(11, 6, steel[3])

    c.hspan(4, 11, 7, steel[5])
    c.put(4, 7, steel[6])
    c.put(11, 7, steel[3])

    c.hspan(4, 11, 8, steel[4])
    c.put(4, 8, steel[5])
    c.put(11, 8, steel[2])

    # Center round disposal hole (x=6..9, y=7..8)
    c.hspan(6, 9, 7, ink[0])
    c.hspan(6, 9, 8, kuro[0])
    c.put(6, 6, steel[3])
    c.put(7, 6, steel[3])
    c.put(8, 6, steel[2])
    c.put(9, 6, steel[2])
    c.put(7, 9, steel[6])  # inner rim catching top-left light
    c.put(8, 9, steel[5])
    c.put(9, 8, steel[4])

    # Front lip of elliptical lid (y=9..10) + curved collar seam (y=10..11)
    c.put(4, 9, steel[5])
    c.put(5, 9, steel[6])
    c.put(6, 9, steel[6])
    c.put(9, 9, steel[4])
    c.put(10, 9, steel[3])
    c.put(11, 9, steel[2])

    c.hspan(5, 10, 10, steel[4])
    c.put(5, 10, steel[5])
    c.put(6, 10, steel[5])
    c.put(9, 10, steel[3])
    c.put(10, 10, steel[2])
    c.put(4, 10, steel[2])
    c.put(11, 10, steel[1])
    c.hspan(5, 10, 11, steel[2])
    c.put(5, 11, steel[3])
    c.put(10, 11, steel[1])

    # --- Smooth Brushed Stainless Cylindrical Body with Clean Vertical Grain (y=11..26) ---
    for y in range(11, 27):
        if y == 11:
            c.put(4, y, steel[4])
            c.put(11, y, steel[1])
            continue
        c.put(4, y, steel[4])
        c.put(5, y, cw[5] if y not in (16, 22) else steel[6])   # bright vertical sheen
        c.put(6, y, steel[6])
        c.put(7, y, steel[4] if y in (14, 15, 20, 21, 25) else steel[5])  # vertical brushed grain
        c.put(8, y, steel[4])
        c.put(9, y, steel[3] if y not in (13, 18, 23) else steel[2])      # vertical brushed grain
        c.put(10, y, steel[2])
        c.put(11, y, steel[1])

    # --- Curved Bottom Black Bumper Band (y=26..28) ---
    c.put(4, 26, kuro[2])
    c.put(11, 26, kuro[1])
    c.put(4, 27, kuro[2])
    c.put(5, 27, kuro[4])
    c.put(6, 27, kuro[3])
    c.put(7, 27, kuro[2])
    c.put(8, 27, kuro[2])
    c.put(9, 27, kuro[1])
    c.put(10, 27, kuro[1])
    c.put(11, 27, kuro[0])

    c.put(3, 28, CLEAR)
    c.put(12, 28, ink[0])
    c.put(4, 28, kuro[0])
    c.put(5, 28, kuro[3])
    c.put(6, 28, kuro[3])
    c.put(7, 28, kuro[2])
    c.put(8, 28, kuro[2])
    c.put(9, 28, kuro[1])
    c.put(10, 28, kuro[1])
    c.put(11, 28, kuro[0])

    return c


# ---------------------------------------------------------------------------
# 7. jp-in-ox-coffee-counter (32x32)
# 급탕실 커피 카운터 — 밝은 나무 윗면에 검은 커피 머신(초록 등),
# 엎어 쌓은 흰 컵 두 줄, 은색 포트와 설탕 통. 앞은 흰 수납문 둘과 은색 손잡이.
# ---------------------------------------------------------------------------
def build_coffee_counter() -> Canvas:
    c = Canvas(32, 32)
    cedar = R["cedar"]
    wood = R["wood"]
    wh = R["white"]
    cw = R["coolwhite"]
    kuro = R["kuro"]
    steel = R["steel"]
    grn = R["green"]
    org = R["orange"]
    cream = R["cream"]
    glass = R["glass"]
    ink = R["ink"]

    # Ground shadow
    c.hspan(2, 30, 30, ink[0])
    c.put(30, 29, ink[0])

    # Counter outer block silhouette (x=1..30, y=7..29)
    c.fill(1, 7, 30, 16, wood[0])
    c.fill(2, 17, 29, 29, ink[0])

    # Low rear white backsplash rail (y=7..8, x=2..29)
    c.hspan(2, 29, 7, wh[6])
    c.hspan(2, 29, 8, cw[3])

    # --- 3/4 Blonde Wood Countertop (8px deep: y=9..15 + 1px front nose at y=16) ---
    for y in range(9, 16):
        for x in range(2, 30):
            col = cedar[5] if x < 23 else cedar[4]
            if (y in (10, 13)) and (x % 9 in (2, 3, 4)):
                col = cedar[6]
            elif y == 12 and (x % 11 in (6, 7)):
                col = cedar[4]
            c.put(x, y, col)
        c.put(2, y, cedar[6])
        c.put(29, y, cedar[3])

    # 1px Bright Front Wood Nose Bevel at y=16
    c.hspan(2, 22, 16, cedar[6])
    c.hspan(23, 29, 16, cedar[5])

    # --- White Front Cabinet Body (y=17..29, x=3..28) ---
    c.hspan(3, 28, 17, cw[1])  # 1px under-counter overhang shadow
    c.fill(3, 18, 28, 27, wh[5])
    # Center vertical door gap at x=15..16
    c.vspan(15, 18, 27, cw[0])
    c.vspan(16, 18, 27, wh[6])
    # Left door panel shading (x=4..14, y=18..26)
    c.hspan(4, 14, 18, wh[6])
    c.vspan(4, 18, 26, wh[6])
    c.hspan(4, 14, 27, cw[2])
    # Right door panel shading (x=17..27, y=18..26)
    c.fill(17, 19, 27, 26, wh[4])
    c.hspan(17, 27, 18, wh[5])
    c.vspan(28, 18, 27, cw[2])
    c.hspan(17, 27, 27, cw[2])

    # Two sleek silver vertical handles (x=13 and x=18, y=20..23)
    for hx in (13, 18):
        c.put(hx, 20, steel[6])
        c.vspan(hx, 21, 23, steel[4])
        c.vspan(hx + 1, 21, 23, cw[2])

    # Recessed dark kickplate plinth (y=28..29, x=3..28)
    c.hspan(3, 28, 28, kuro[1])
    c.hspan(4, 12, 28, kuro[2])

    # ===================================================================
    # Countertop Props (y=1..15)
    # ===================================================================

    # Prop 1: Black Espresso / Office Coffee Machine (x=3..11, y=1..14)
    c.vspan(12, 11, 14, cedar[3])
    c.fill(3, 2, 11, 14, kuro[0])
    c.hspan(4, 10, 1, kuro[0])
    c.fill(4, 2, 10, 4, kuro[3])
    c.hspan(4, 9, 2, kuro[4])
    c.hspan(5, 9, 3, steel[3])
    c.hspan(4, 10, 4, kuro[5])
    c.fill(4, 5, 10, 7, kuro[2])
    c.vspan(4, 5, 13, kuro[3])
    # Glowing GREEN power indicator LED + orange brew indicator
    c.put(5, 6, grn[5])
    c.put(6, 6, grn[3])
    c.put(9, 6, org[4])
    c.fill(5, 8, 9, 12, kuro[1])
    c.put(7, 8, steel[6])
    c.put(8, 8, steel[4])
    # White espresso cup under nozzle (x=6..8, y=10..11)
    c.hspan(6, 8, 10, wh[6])
    c.put(6, 11, wh[5])
    c.put(7, 11, cw[3])
    c.put(8, 11, wh[4])
    c.hspan(4, 10, 12, steel[5])
    c.hspan(4, 10, 13, kuro[2])

    # Prop 2: Two Distinct Tapered Stacks of Inverted White Cups (x=12..19, y=6..14)
    # Dark tray mat beneath cups
    c.fill(12, 12, 19, 14, kuro[1])
    # Stack A (left: x=13..14 core, y=6..13)
    c.fill(12, 6, 15, 13, kuro[0])
    c.put(12, 6, CLEAR)  # tapered top of inverted cup!
    c.put(15, 6, CLEAR)
    c.hspan(13, 14, 5, kuro[0])
    c.put(13, 6, wh[6])
    c.put(14, 6, wh[5])
    for cy in (7, 9, 11):
        c.put(13, cy, wh[6])
        c.put(14, cy, wh[4])
        c.put(13, cy + 1, cw[3])
        c.put(14, cy + 1, cw[1])
    # Stack B (right: x=17..18 core, y=7..14, cleanly separated by 1px gap at x=15..16!)
    c.fill(16, 7, 19, 14, kuro[0])
    c.put(16, 7, CLEAR)
    c.put(19, 7, CLEAR)
    c.hspan(17, 18, 6, kuro[0])
    c.put(17, 7, wh[6])
    c.put(18, 7, wh[5])
    for cy in (8, 10, 12):
        c.put(17, cy, wh[6])
        c.put(18, cy, wh[4])
        c.put(17, cy + 1, cw[3])
        c.put(18, cy + 1, cw[1])

    # Prop 3: Sleek Silver Thermal Carafe / Pot (x=20..25, y=5..14)
    c.fill(20, 6, 24, 14, kuro[0])
    c.hspan(21, 23, 5, kuro[0])
    # Pouring spout left + black lid & thumb lever
    c.put(20, 6, kuro[3])
    c.put(21, 6, kuro[4])
    c.put(22, 6, steel[5])
    c.put(23, 6, kuro[2])
    c.put(24, 6, kuro[3])  # thumb lever
    # Black handle loop on right
    c.put(25, 7, kuro[0])
    c.vspan(25, 8, 10, kuro[2])
    c.put(25, 11, kuro[0])
    c.vspan(24, 8, 10, cedar[4])
    # Gleaming stainless carafe body (x=21..23, y=7..13)
    for y in range(7, 13):
        c.put(21, y, cw[5] if y < 11 else steel[6])
        c.put(22, y, steel[4])
        c.put(23, y, steel[2])
    c.hspan(21, 23, 13, kuro[2])
    c.put(25, 13, cedar[3])

    # Prop 4: Sugar Jar / Canister (x=26..29, y=8..14)
    c.fill(26, 9, 29, 14, wood[0])
    c.hspan(27, 28, 8, wood[0])
    c.hspan(27, 28, 9, cedar[6])  # wood/copper lid
    c.put(27, 10, cedar[4])
    c.put(28, 10, wood[3])
    c.put(27, 11, glass[6])
    c.put(28, 11, glass[4])
    c.put(27, 12, wh[6])
    c.put(28, 12, cream[4])
    c.put(27, 13, wh[5])
    c.put(28, 13, cw[3])

    return c


# ---------------------------------------------------------------------------
# 8. jp-in-ox-lounge-sofa (32x32)
# 라운지의 회색 천 2인 소파 — 뒤로 솟은 등받이 윗면, 두툼한 양 팔걸이,
# 좌판 쿠션 두 장, 등받이에 기댄 겨자색·연녹색 쿠션, 짧은 나무 다리 (남향).
# ---------------------------------------------------------------------------
def build_lounge_sofa() -> Canvas:
    c = Canvas(32, 32)
    ib = R["ibushi"]
    pav = R["pavement"]
    yel = R["yellow"]
    straw = R["straw"]
    mid = R["midori"]
    cedar = R["cedar"]
    wood = R["wood"]
    kuro = R["kuro"]
    ink = R["ink"]

    # Ground shadow
    c.fill(3, 28, 29, 29, ink[0])
    c.hspan(5, 28, 30, ink[0])

    # Short Tapered Warm Wood Legs (y=25..28, left x=3..4, right x=27..28)
    for lx in (3, 27):
        c.fill(lx - 1, 25, lx + 2, 28, wood[0])
        c.vspan(lx, 25, 27, cedar[5])
        c.vspan(lx + 1, 25, 27, cedar[3])

    # Main Sofa Silhouette with soft chamfered corners
    c.hspan(5, 26, 3, kuro[0])
    c.fill(3, 4, 28, 14, kuro[0])
    c.put(3, 4, CLEAR)
    c.put(28, 4, CLEAR)
    c.fill(2, 9, 29, 25, kuro[0])
    c.fill(1, 10, 30, 24, kuro[0])

    # --- Tall Backrest: 3/4 Top Surface (y=4..7) + Visible Front Cushion Face (y=8..14) ---
    for y in range(4, 8):
        for x in range(4, 28):
            if y == 4 and x in (4, 27):
                c.put(x, y, kuro[0])
                continue
            col = ib[6] if y <= 5 and x < 22 else ib[5]
            if x >= 24:
                col = ib[4]
            c.put(x, y, col)
    c.vspan(15, 4, 7, ib[4])
    c.vspan(16, 4, 7, ib[6])
    c.hspan(4, 14, 7, ib[6])
    c.hspan(16, 26, 7, ib[6])

    # Backrest front fabric face (y=8..14, x=6..25)
    for y in range(8, 15):
        for x in range(6, 26):
            col = ib[4] if y < 12 else ib[3]
            if (x + y) % 5 == 0:
                col = ib[5] if y < 11 else pav[4]
            c.put(x, y, col)
        c.put(15, y, ib[2])
        c.put(16, y, ib[4])

    # --- Plump Left & Right Armrests (x=2..5 and x=26..29, y=10..24) ---
    c.fill(2, 10, 5, 15, ib[5])
    c.hspan(2, 5, 10, ib[6])
    c.vspan(2, 10, 15, ib[6])
    c.hspan(2, 5, 15, ib[6])
    c.vspan(6, 10, 20, ib[1])
    for y in range(16, 25):
        c.put(2, y, ib[5])
        c.put(3, y, ib[4])
        c.put(4, y, ib[4])
        c.put(5, y, ib[3])
    c.hspan(2, 5, 24, ib[2])

    c.fill(26, 10, 29, 15, ib[4])
    c.vspan(26, 10, 15, ib[5])
    c.hspan(26, 28, 10, ib[5])
    c.hspan(26, 28, 15, ib[5])
    c.vspan(25, 10, 14, ib[2])
    for y in range(16, 25):
        c.put(26, y, ib[4])
        c.put(27, y, ib[3])
        c.put(28, y, ib[2])
        c.put(29, y, ib[2])
    c.hspan(26, 29, 24, ib[1])

    # --- Two Deep Seat Cushions (x=7..15 & x=16..24) ---
    for y in range(15, 21):
        for x in range(7, 25):
            col = ib[5]
            if y == 15:
                col = ib[3]
            elif x >= 22:
                col = ib[4]
            elif (x + y) % 6 == 0:
                col = ib[4]
            c.put(x, y, col)
        c.put(15, y, ib[2])
        c.put(16, y, ib[5] if y > 15 else ib[3])

    # 1px Crisp Front Seat Cushion Piping Highlight at y=20
    c.hspan(7, 14, 20, ib[6])
    c.hspan(16, 23, 20, ib[6])
    c.put(24, 20, ib[5])

    # Seat front cushion thickness (y=21..22) + lower sofa base rail (y=23..24)
    c.fill(7, 21, 14, 22, ib[3])
    c.fill(16, 21, 24, 22, ib[3])
    c.vspan(15, 21, 22, kuro[1])
    c.vspan(24, 21, 22, ib[2])
    c.hspan(6, 25, 23, ib[1])
    c.hspan(6, 22, 24, ib[2])
    c.hspan(23, 25, 24, ib[1])

    # --- Plump Angled Throw Pillows Leaning Softly on Backrest (y=8..16) ---
    # 1. Mustard Yellow Throw Pillow on left (x=7..13, y=8..15, soft rounded corners)
    c.hspan(8, 11, 8, yel[1])
    c.fill(7, 9, 12, 14, yel[1])
    c.hspan(8, 12, 15, yel[0])
    c.vspan(13, 10, 14, ib[2])    # cast shadow of pillow onto grey backrest/seat
    # Plump mustard fabric interior
    c.hspan(8, 11, 9, yel[4])
    c.put(8, 9, yel[5])
    c.put(9, 9, yel[5])
    c.fill(8, 10, 11, 13, yel[3])
    c.put(8, 10, yel[5])
    c.put(9, 10, yel[4])
    c.put(8, 11, yel[4])
    c.put(12, 10, yel[2])
    c.vspan(12, 11, 14, yel[2])
    c.hspan(8, 11, 14, straw[2])  # soft tucked bottom fold
    c.hspan(8, 13, 16, ib[3])     # soft shadow on seat

    # 2. Soft Light-Green (Sage) Throw Pillow on right (x=19..24, y=8..15, slightly tilted)
    c.hspan(20, 23, 8, mid[2])
    c.fill(19, 9, 24, 14, mid[2])
    c.hspan(19, 23, 15, mid[1])
    # Plump sage fabric interior
    c.hspan(20, 23, 9, mid[6])
    c.put(20, 9, mid[7])
    c.fill(20, 10, 23, 13, mid[5])
    c.put(19, 10, mid[6])
    c.put(20, 10, mid[6])
    c.put(19, 11, mid[5])
    c.put(19, 12, mid[5])
    c.put(23, 12, mid[4])
    c.put(23, 13, mid[3])
    c.hspan(20, 23, 14, mid[3])
    c.hspan(19, 24, 16, ib[3])

    return c


# ---------------------------------------------------------------------------
# 9. jp-in-ox-planter-box (32x32)
# 자유석 사이를 나누는 긴 나무 화분 상자 — 위에서 상자 속 흙이 보이고
# 그 위로 잎 덩이가 셋 솟는다. 앞면은 가로 나무 판 결.
# ---------------------------------------------------------------------------
def build_planter_box() -> Canvas:
    c = Canvas(32, 32)
    cedar = R["cedar"]
    fw = R["floorwood"]
    wood = R["wood"]
    soil = R["soil"]
    fol = R["foliage"]
    grn = R["green"]
    kuro = R["kuro"]
    ink = R["ink"]

    # Ground shadow
    c.hspan(2, 30, 30, ink[0])
    c.put(30, 29, ink[0])

    # Wooden Trough Planter Box Outline (x=1..30, y=13..29)
    c.fill(1, 13, 30, 29, wood[0])

    # --- 3/4 Top Wooden Rim & Visible Potting Soil Bed (y=14..18) ---
    c.hspan(2, 29, 14, cedar[5])
    c.fill(2, 14, 3, 18, cedar[6])
    c.fill(28, 14, 29, 18, cedar[4])
    # Rich dark potting soil clearly visible inside trough (x=4..27, y=15..17)
    c.fill(4, 15, 27, 17, soil[1])
    c.hspan(4, 27, 15, soil[0])
    for sx in range(4, 28):
        if sx % 4 == 1:
            c.put(sx, 16, soil[2])
        elif sx % 3 == 0:
            c.put(sx, 17, soil[2])
        if sx in (10, 11, 20):
            c.put(sx, 16, soil[3])  # bark/mulch crumb in open soil patches!
    # Front wooden rim lip (y=18, bright top-lit wood bevel)
    c.hspan(2, 23, 18, cedar[6])
    c.hspan(24, 29, 18, cedar[5])

    # --- Front Horizontal Wood Plank Face (y=19..28, x=2..29) ---
    for y in range(19, 29):
        c.put(2, y, cedar[5])
        c.put(3, y, cedar[4])
        c.put(28, y, cedar[3])
        c.put(29, y, cedar[2])

    for y in range(19, 29):
        if y in (22, 25):
            c.hspan(4, 27, y, wood[2])
            c.put(2, y, cedar[4])
            c.put(29, y, wood[2])
            continue
        for x in range(4, 28):
            col = cedar[4] if x < 22 else cedar[3]
            if y in (19, 23, 26):
                col = cedar[5] if x < 20 else cedar[4]
            if (x + y * 3) % 11 in (0, 1):
                col = fw[4] if x < 22 else cedar[3]
            c.put(x, y, col)
    c.put(9, 20, wood[3])
    c.put(21, 24, wood[3])
    c.put(14, 27, wood[3])

    # Dark recessed plinth at y=29
    c.hspan(2, 29, 29, kuro[0])
    c.hspan(3, 5, 29, kuro[2])
    c.hspan(26, 28, 29, kuro[1])

    # --- Three Organic Sculpted Leafy Clumps Rising from Visible Soil ---
    # Open dark soil remains clearly visible at x=9..12 & x=19..22 (y=15..17)!
    leaf_cols = set(fol) | set(grn)

    # Clump 1 (Left, x=3..9, y=5..17: lush broad pothos/philodendron cluster)
    c.fill(5, 8, 8, 15, fol[2])
    clump1 = [
        (5, 6, fol[5]), (6, 5, fol[6]), (7, 6, fol[5]),
        (4, 8, fol[6]), (5, 7, fol[6]), (6, 7, fol[5]), (7, 8, fol[4]), (8, 8, fol[3]),
        (3, 10, fol[5]), (4, 9, fol[5]), (5, 9, fol[4]), (6, 9, fol[1]), (7, 9, fol[5]), (8, 9, fol[4]), (9, 10, fol[3]),
        (4, 11, fol[5]), (5, 11, grn[4]), (6, 10, fol[4]), (7, 10, fol[4]), (8, 11, fol[3]),
        (4, 12, fol[4]), (5, 12, fol[4]), (6, 12, fol[2]), (7, 12, fol[3]), (8, 12, fol[2]),
        (5, 13, fol[5]), (6, 13, fol[4]), (7, 13, fol[2]),
        (5, 14, fol[4]), (6, 15, fol[3]), (7, 16, fol[2]),
        # One charming trailing pothos leaf over front wood lip at x=5, y=18
        (5, 17, fol[4]), (5, 18, fol[5]), (6, 19, cedar[3]),
    ]
    for bx, by, bcol in clump1:
        c.put(bx, by, bcol)

    # Clump 2 (Center taller upright sansevieria/ficus tuft, x=12..19, y=3..17)
    c.fill(14, 6, 17, 15, fol[2])
    clump2 = [
        (15, 3, fol[6]), (16, 4, fol[5]),
        (14, 5, fol[6]), (15, 4, fol[6]), (16, 5, fol[5]), (17, 6, fol[4]),
        (13, 7, fol[5]), (14, 6, fol[5]), (15, 6, fol[4]), (16, 7, fol[1]), (17, 7, fol[5]), (18, 8, fol[3]),
        (12, 9, fol[5]), (13, 8, fol[6]), (14, 8, fol[5]), (15, 8, fol[3]), (16, 8, fol[5]), (17, 8, fol[4]), (18, 9, fol[3]),
        (13, 10, fol[4]), (14, 10, grn[4]), (15, 9, fol[4]), (16, 10, fol[4]), (17, 10, fol[3]), (18, 11, fol[2]),
        (13, 11, fol[4]), (14, 11, fol[3]), (15, 11, fol[1]), (16, 11, fol[4]), (17, 12, fol[3]),
        (14, 12, fol[5]), (15, 12, fol[4]), (16, 13, fol[3]), (17, 13, fol[2]),
        (14, 14, fol[4]), (15, 15, fol[3]), (16, 16, fol[2]),
    ]
    for bx, by, bcol in clump2:
        c.put(bx, by, bcol)

    # Clump 3 (Right bushy leaf mound, x=22..28, y=5..17)
    c.fill(23, 8, 26, 15, fol[2])
    clump3 = [
        (24, 5, fol[6]), (25, 6, fol[5]),
        (23, 7, fol[6]), (24, 6, fol[6]), (25, 7, fol[4]), (26, 7, fol[4]),
        (22, 9, fol[5]), (23, 8, fol[5]), (24, 8, fol[4]), (25, 8, fol[1]), (26, 8, fol[5]), (27, 9, fol[3]),
        (22, 10, fol[5]), (23, 10, grn[4]), (24, 9, fol[4]), (25, 9, fol[4]), (26, 10, fol[3]), (27, 10, fol[3]),
        (22, 11, fol[4]), (23, 11, fol[3]), (24, 11, fol[2]), (25, 11, fol[4]), (26, 11, fol[3]), (27, 12, fol[2]),
        (23, 12, fol[5]), (24, 13, fol[4]), (25, 13, fol[3]), (26, 13, fol[2]),
        (23, 14, fol[4]), (24, 15, fol[3]), (25, 16, fol[2]),
    ]
    for bx, by, bcol in clump3:
        c.put(bx, by, bcol)

    # Safe non-mutating 4-neighbor outline ONLY around upper foliage (y=1..12)
    c.outline_region(fol[0], 0, 1, 31, 12, allowed=leaf_cols)
    return c


# ---------------------------------------------------------------------------
# 10. jp-in-ox-bench-desk (48x16)
# 여럿이 마주 앉는 자유석 긴 나무 책상 — 밝은 나무 윗면 가운데로 은색 전선 덮개 줄이 지나고,
# 남쪽 자리에 노트북 둘과 머그, 북쪽 자리에 서류. 앞 모서리 두께와 짧은 쇠 다리.
# ---------------------------------------------------------------------------
def build_bench_desk() -> Canvas:
    c = Canvas(48, 16)
    cedar = R["cedar"]
    wood = R["wood"]
    steel = R["steel"]
    kuro = R["kuro"]
    wh = R["white"]
    cw = R["coolwhite"]
    glass = R["glass"]
    blue = R["blue"]
    red = R["red"]
    ink = R["ink"]

    # Ground shadow & short steel legs (y=12..15)
    c.hspan(3, 7, 15, ink[0])
    c.hspan(22, 26, 15, ink[0])
    c.hspan(41, 46, 15, ink[0])
    c.hspan(6, 22, 12, ink[0])
    c.hspan(25, 41, 12, ink[0])

    # Left steel leg (x=3..5, y=12..14)
    c.fill(2, 12, 6, 14, kuro[0])
    c.vspan(3, 12, 14, steel[5])
    c.vspan(4, 12, 14, steel[3])
    c.vspan(5, 12, 14, kuro[2])
    # Center recessed support leg (x=23..24, y=12..14)
    c.fill(22, 12, 25, 14, kuro[0])
    c.vspan(23, 12, 14, steel[4])
    c.vspan(24, 12, 14, steel[2])
    # Right steel leg (x=42..44, y=12..14)
    c.fill(41, 12, 45, 14, kuro[0])
    c.vspan(42, 12, 14, steel[5])
    c.vspan(43, 12, 14, steel[3])
    c.vspan(44, 12, 14, kuro[2])

    # --- 3/4 Long Blonde Wood Tabletop (x=1..46, y=1..11) ---
    c.fill(1, 1, 46, 11, wood[0])

    # 8px Deep Parallel Wood Surface (y=2..9, x=2..45)
    for y in range(2, 10):
        for x in range(2, 46):
            col = cedar[5] if x < 38 else cedar[4]
            if y in (3, 7) and (x % 10 in (2, 3, 4)):
                col = cedar[6]
            elif y == 8 and (x % 13 in (7, 8)):
                col = cedar[4]
            c.put(x, y, col)
        c.put(2, y, cedar[6])
        c.put(45, y, cedar[3])

    # Front Tabletop Thickness: 1px bright nose bevel (y=10) + 1px steel/wood under-rail (y=11)
    c.hspan(2, 35, 10, cedar[6])
    c.hspan(36, 45, 10, cedar[5])
    c.hspan(2, 45, 11, steel[2])
    c.hspan(3, 18, 11, cedar[3])
    c.hspan(19, 34, 11, cedar[2])

    # --- North Seats (y=2..4): Neat Documents & Folder ---
    # North-left document sheets (x=13..18, y=2..4)
    c.fill(13, 2, 18, 4, wh[6])
    c.hspan(14, 17, 3, cw[3])
    c.vspan(18, 2, 4, cw[2])
    # North-right open blue file folder + white report (x=25..32, y=2..4)
    c.fill(25, 2, 27, 4, blue[4])
    c.vspan(25, 2, 4, blue[5])
    c.fill(28, 2, 32, 4, wh[6])
    c.hspan(29, 31, 3, cw[3])
    c.vspan(32, 2, 4, cw[2])

    # --- Continuous Center Silver Cable-Cover Raceway Strip (y=5, x=4..43) ---
    c.hspan(4, 43, 5, steel[5])
    for sx in (6, 7, 16, 17, 27, 28, 39, 40):
        c.put(sx, 5, steel[6])
    for seam_x in (14, 24, 34):
        c.put(seam_x, 5, steel[2])
    # Tiny black charger plugs entering cable tray next to each laptop
    c.put(12, 5, kuro[1])
    c.put(33, 5, kuro[1])

    # --- South Seats (y=4..9): Two Laptops + Ceramic Mug ---
    # South Laptop 1 (left seat: x=5..11, y=4..9)
    c.fill(5, 4, 11, 7, kuro[0])
    c.fill(6, 5, 10, 6, glass[5])  # glowing cyan screen
    c.put(6, 5, glass[6])
    c.put(7, 5, wh[6])
    c.fill(5, 7, 11, 9, steel[4])  # aluminum keyboard deck
    c.hspan(6, 10, 8, kuro[2])     # dark keyboard Chiclet row
    c.hspan(7, 9, 9, steel[5])     # palmrest + trackpad
    c.put(12, 8, cedar[3])

    # Cozy Red Ceramic Mug next to Laptop 1 (x=16..18, y=6..8)
    c.fill(16, 6, 18, 8, red[4])
    c.put(16, 6, wh[6])
    c.put(17, 6, wood[1])          # dark coffee inside mug
    c.put(18, 7, red[2])
    c.put(19, 8, cedar[3])

    # South Laptop 2 (right seat: x=34..40, y=4..9)
    c.fill(34, 4, 40, 7, kuro[0])
    c.fill(35, 5, 39, 6, blue[5])  # blue workspace UI screen
    c.put(35, 5, glass[6])
    c.put(36, 5, wh[6])
    c.fill(34, 7, 40, 9, steel[5])
    c.hspan(35, 39, 8, kuro[2])
    c.hspan(36, 38, 9, steel[6])
    c.put(41, 8, cedar[3])
    # Tiny wireless mouse (x=42, y=7..8)
    c.put(42, 7, kuro[3])
    c.put(42, 8, kuro[1])

    return c


BUILDERS = [
    ("jp-in-of-coat-rack", build_coat_rack),
    ("jp-in-of-plant-big", build_plant_big),
    ("jp-in-of-vending", build_vending),
    ("jp-in-of-lobby-sofa-n", build_lobby_sofa_n),
    ("jp-in-ox-bar-stool", build_bar_stool),
    ("jp-in-ox-trash-column", build_trash_column),
    ("jp-in-ox-coffee-counter", build_coffee_counter),
    ("jp-in-ox-lounge-sofa", build_lounge_sofa),
    ("jp-in-ox-planter-box", build_planter_box),
    ("jp-in-ox-bench-desk", build_bench_desk),
]


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for item_id, fn in BUILDERS:
        canvas = fn()
        out_path = OUT_DIR / f"{item_id}.png"
        canvas.save(out_path)
        print(f"Wrote {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
