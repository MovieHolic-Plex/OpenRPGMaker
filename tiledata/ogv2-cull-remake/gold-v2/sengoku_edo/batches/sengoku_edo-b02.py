#!/usr/bin/env python3
"""Gold-standard 1-pass pixel art generator for micro-batch sengoku_edo-b02 (10 items).

Bespoke per-item 3/4 top-down orthographic pixel art using strictly the locked
sengoku-edo.json palette, binary alpha (0 or 255), and zero #000000 pixels.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/sengoku-edo.json"
OUT_DIR = Path(__file__).resolve().parent / "sengoku_edo-b02_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            s = h.lstrip("#")
            rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


class Canvas:
    """Direct RGBA pixel canvas with zero generic box templates."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px_access = self.img.load()

    def px(self, x: int, y: int, c: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = (0, 0, 0, 0) if c is None else c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px_access[x, y]
        return (0, 0, 0, 0)

    def hspan(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.px(x, y, c)

    def vspan(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.px(x, y, c)

    def save(self, name: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / f"{name}.png"
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. se-in-lantern-hang (16x32) - 걸린 초롱(붉은)
# ---------------------------------------------------------------------------
def draw_in_lantern_hang(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(16, 32)
    kuro = R["kuro"]
    red = R["red"]
    aka = R["aka"]
    org = R["orange"]
    yel = R["yellow"]
    cedar = R["cedar"]
    wood = R["wood"]

    # Ground drop shadow directly beneath suspended lantern
    c.hspan(5, 11, 30, kuro[0])
    c.hspan(6, 10, 31, kuro[0])

    # Ceiling hinoki bracket + iron hanging hook/cord (y=0..6)
    c.hspan(5, 10, 0, wood[0])
    c.hspan(5, 10, 1, cedar[3])
    c.px(5, 1, wood[0])
    c.px(10, 1, wood[0])
    c.px(6, 1, cedar[5])
    c.hspan(6, 9, 2, wood[1])
    # Iron chain & brass bail hook
    c.px(7, 2, kuro[2])
    c.px(8, 2, kuro[0])
    c.px(7, 3, kuro[4])
    c.px(8, 3, kuro[1])
    c.px(7, 4, kuro[2])
    c.px(8, 4, kuro[0])
    c.px(7, 5, yel[4])
    c.px(8, 5, org[3])
    c.hspan(6, 9, 6, kuro[1])
    c.px(7, 6, yel[3])

    # Top black-lacquered magewa collar with 3/4 elliptical top plane (y=6..9)
    c.hspan(5, 10, 6, kuro[0])
    c.px(6, 6, kuro[3])
    c.px(7, 6, yel[4])
    c.px(8, 6, kuro[2])
    row7 = [kuro[0], kuro[3], kuro[5], kuro[4], kuro[3], kuro[2], kuro[1], kuro[0]]
    for i, col in enumerate(row7):
        c.px(4 + i, 7, col)
    row8 = [kuro[0], kuro[2], yel[4], kuro[3], kuro[2], yel[3], kuro[1], kuro[0]]
    for i, col in enumerate(row8):
        c.px(4 + i, 8, col)
    c.hspan(4, 11, 9, kuro[0])
    c.hspan(5, 8, 9, kuro[1])

    # Plump barrel-pleated red paper chochin body (y=10..23), no lettering
    widths = {
        10: (3, 12),
        11: (2, 13),
        12: (2, 13),
        13: (2, 13),
        14: (1, 14),
        15: (1, 14),
        16: (1, 14),
        17: (1, 14),
        18: (1, 14),
        19: (1, 14),
        20: (2, 13),
        21: (2, 13),
        22: (2, 13),
        23: (3, 12),
    }
    for y, (x0, x1) in widths.items():
        for x in range(x0, x1 + 1):
            if x == x0:
                c.px(x, y, red[0])
                continue
            if x == x1:
                c.px(x, y, aka[0])
                continue
            # Distance from warm upper-left candle core at (6.2, 15.5)
            dx = (x - 6.2) / 5.2
            dy = (y - 15.5) / 6.2
            d = math.hypot(dx, dy)
            # Curved 3/4 horizontal bamboo ribs every 3px (dipping +1px near center)
            curve_y = y - (1 if 5 <= x <= 10 else 0)
            is_rib = curve_y in (11, 14, 17, 20)

            if d < 0.28:
                col = org[4] if is_rib else yel[5]
            elif d < 0.50:
                col = org[3] if is_rib else org[5]
            elif d < 0.72:
                col = aka[4] if is_rib else org[4]
            elif d < 0.94:
                col = red[2] if is_rib else red[3]
            elif d < 1.18:
                col = red[1] if is_rib else red[2]
            else:
                col = aka[1] if x < 8 else red[1]
            c.px(x, y, col)

    # Extra crisp warm rim highlights on upper-left paper swell
    c.px(3, 12, aka[5])
    c.px(2, 14, aka[5])
    c.px(2, 15, org[4])

    # Lower black-lacquered rim (y=24..25)
    row24 = [kuro[0], kuro[2], yel[3], kuro[2], kuro[1], yel[2], kuro[1], kuro[0]]
    for i, col in enumerate(row24):
        c.px(4 + i, 24, col)
    c.hspan(5, 10, 25, kuro[0])
    c.hspan(6, 8, 25, kuro[2])

    # Silk cord knot & crimson tassel fringe (y=26..29)
    c.px(7, 26, yel[4])
    c.px(8, 26, org[3])
    c.px(6, 27, red[3])
    c.px(7, 27, red[4])
    c.px(8, 27, red[2])
    c.px(9, 27, red[1])
    c.px(6, 28, red[2])
    c.px(7, 28, org[4])
    c.px(8, 28, red[2])
    c.px(9, 28, red[0])
    c.px(7, 29, red[1])

    c.save("se-in-lantern-hang")


# ---------------------------------------------------------------------------
# 2. se-in-scroll-shelf (32x48) - 두루마리 서가(벽 앞)
# ---------------------------------------------------------------------------
def draw_in_scroll_shelf(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(32, 48)
    wood = R["wood"]
    cedar = R["cedar"]
    dwood = R["darkwood"]
    fwood = R["floorwood"]
    kuro = R["kuro"]
    cream = R["cream"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    aka = R["aka"]
    navy = R["navy"]
    midori = R["midori"]
    cha = R["cha"]
    teal = R["teal"]

    # Grounded shadow under cabinet & extending right
    c.hspan(3, 30, 46, kuro[0])
    c.hspan(4, 30, 47, kuro[0])

    # --- Class A 3/4 Top Plane (y=4..10, 7px deep, strictly vertical sides x=2..29) ---
    c.hspan(3, 28, 4, dwood[0])
    for y in range(5, 10):
        c.px(2, y, dwood[0])
        c.px(29, y, dwood[0])
        for x in range(3, 29):
            base = cedar[4] if (x + y * 3) % 7 != 0 else cedar[3]
            if y == 5:
                base = cedar[5] if x < 22 else cedar[4]
            elif y == 9:
                base = fwood[4]
            if x >= 24:
                base = cedar[3]
            c.px(x, y, base)
    # Subtle hinoki wood-grain lines on top plane
    c.hspan(5, 11, 7, fwood[3])
    c.hspan(14, 20, 6, cedar[5])
    c.hspan(13, 18, 8, cedar[3])

    # Crisp 1px front lip highlight (y=10) + iron corner fittings
    c.px(2, 10, dwood[0])
    c.hspan(3, 28, 10, cedar[6])
    c.hspan(23, 28, 10, cedar[5])
    c.px(29, 10, dwood[0])
    # Iron corner clasps on top corners
    c.hspan(2, 4, 10, kuro[2])
    c.px(3, 10, yel[4])
    c.hspan(27, 29, 10, kuro[1])
    c.px(28, 10, yel[3])

    # Props resting on top plane to break boxy top silhouette!
    # (A) Stacked rolled scrolls on left-top (x=5..12, y=2..7)
    c.hspan(6, 11, 2, navy[1])
    c.hspan(6, 11, 3, navy[4])
    c.px(8, 3, yel[4])  # tying cord
    c.px(5, 3, cream[5])
    c.px(5, 4, yel[4])
    c.hspan(6, 11, 4, navy[2])
    c.hspan(5, 12, 5, aka[4])
    c.px(9, 5, yel[5])
    c.px(4, 5, cream[6])
    c.px(4, 6, dwood[1])
    c.hspan(5, 12, 6, aka[2])
    c.hspan(5, 12, 7, dwood[1])

    # (B) Small black-lacquer suzuribako (inkstone box) on right-top (x=20..26, y=3..8)
    c.hspan(20, 26, 3, kuro[0])
    c.hspan(20, 26, 4, kuro[3])
    c.px(22, 4, yel[4])
    c.px(23, 4, org[4])
    c.hspan(20, 26, 5, kuro[2])
    c.px(24, 5, yel[3])
    c.hspan(20, 26, 6, kuro[4])  # front lip of lid
    c.hspan(20, 26, 7, kuro[1])  # front face of box
    c.hspan(21, 26, 8, dwood[1])  # contact shadow on shelf top

    # --- Cabinet vertical frame & 3 recessed interior bays (y=11..44) ---
    for y in range(11, 45):
        # Left post (x=2..4)
        c.px(2, y, dwood[0])
        c.px(3, y, cedar[4] if y > 12 else cedar[2])
        c.px(4, y, wood[2])
        # Right post (x=27..29)
        c.px(27, y, wood[2])
        c.px(28, y, cedar[2] if y > 12 else wood[1])
        c.px(29, y, dwood[0])
        # Deep shadowed interior backwall (x=5..26)
        bg = dwood[0] if (y in (11, 12, 24, 35)) else dwood[1]
        c.hspan(5, 26, y, bg)

    # Top eave bar shadow (y=11..12)
    c.hspan(3, 28, 11, wood[1])
    c.px(3, 11, kuro[2])
    c.px(28, 11, kuro[1])

    # Horizontal shelves at y=22..23 and y=33..34
    for sy in (22, 33):
        c.hspan(4, 27, sy, cedar[5])
        c.hspan(22, 27, sy, cedar[4])
        c.hspan(4, 27, sy + 1, wood[2])
        c.px(15, sy + 1, kuro[2])
        c.px(16, sy + 1, yel[3])

    # Vertical bay dividers (asymmetric chigai-dana scholarly layout)
    for y in range(12, 22):
        c.px(15, y, cedar[3])
        c.px(16, y, wood[1])
    for y in range(24, 33):
        c.px(19, y, cedar[3])
        c.px(20, y, wood[1])

    # --- BAY 1 (y=12..21): Clean end-on makimono scroll rolls (left) + cradled scrolls (right) ---
    def scroll_end(cx: int, cy: int, wrap: tuple[int, int, int, int], pin: tuple[int, int, int, int]) -> None:
        # Clean 3x3 rolled washi scroll end with outer brocade edge & center wooden roller pin
        c.hspan(cx - 1, cx + 1, cy - 1, cream[5])
        c.px(cx - 1, cy - 1, wrap)
        c.px(cx - 1, cy, wrap)
        c.px(cx, cy, pin)
        c.px(cx + 1, cy, cream[6])
        c.hspan(cx - 1, cx + 1, cy + 1, yel[3])
        c.px(cx - 1, cy + 1, wrap)

    # Bottom row of 2 distinct scroll ends + 1 upper scroll end with dark 1px separation
    scroll_end(7, 20, navy[4], dwood[1])
    scroll_end(12, 20, red[3], yel[4])
    scroll_end(9, 16, midori[4], red[3])

    # Right cubby (x=17..26): 2 long horizontal silk-wrapped scrolls tied with cords
    # Lower scroll (indigo brocade)
    c.px(17, 19, cream[6])
    c.px(17, 20, yel[3])
    c.hspan(18, 25, 19, navy[4])
    c.hspan(18, 25, 20, navy[2])
    c.px(21, 19, yel[5])
    c.px(21, 20, org[4])
    c.px(26, 19, cha[6])
    c.px(26, 20, cha[3])
    # Upper scroll on small wooden rack (vermilion brocade)
    c.px(18, 15, cream[6])
    c.px(18, 16, cream[4])
    c.hspan(19, 25, 15, red[4])
    c.hspan(19, 25, 16, red[2])
    c.px(22, 15, yel[5])
    c.px(22, 16, yel[3])
    # Little wooden cradle legs under upper scroll
    c.vspan(19, 17, 18, wood[3])
    c.vspan(24, 17, 18, wood[3])

    # --- BAY 2 (y=24..32): Folded stitched wahon book stacks + brush/scroll pot ---
    # Stack 1 (x=5..11): Indigo wahon books tied with orange cord
    c.hspan(5, 11, 27, navy[4])  # 3/4 book cover top
    c.hspan(5, 11, 28, cream[5])  # paper fore-edge
    c.hspan(5, 11, 29, navy[3])
    c.hspan(5, 11, 30, cream[4])
    c.hspan(5, 11, 31, navy[2])
    c.hspan(5, 11, 32, cream[3])
    c.vspan(8, 27, 32, org[4])  # vertical tying cord

    # Stack 2 (x=12..18): Matcha & ochre accordion-folded orihon books
    c.hspan(13, 18, 26, midori[5])
    c.hspan(13, 18, 27, cream[6])
    c.hspan(13, 18, 28, midori[3])
    c.hspan(12, 18, 29, cha[6])
    c.hspan(12, 18, 30, yel[4])
    c.hspan(12, 18, 31, cha[4])
    c.hspan(12, 18, 32, cream[4])
    c.vspan(15, 29, 32, red[3])

    # Right narrow bay (x=21..26): Ceramic cylinder holding upright rolled map scrolls
    # Vertical scrolls poking out (y=24..28)
    c.vspan(22, 25, 28, cream[5])
    c.px(22, 24, red[4])
    c.vspan(24, 24, 28, yel[4])
    c.px(24, 26, navy[4])
    c.vspan(25, 25, 28, teal[4])
    # Celadon/bronze scroll pot (y=28..32)
    c.hspan(21, 26, 28, midori[4])
    for py in range(29, 33):
        c.px(21, py, midori[4])
        c.px(22, py, midori[5])
        c.px(23, py, midori[3])
        c.px(24, py, midori[2])
        c.px(25, py, midori[1])
        c.px(26, py, kuro[1])

    # --- BAY 3 (y=35..43): Lacquered kyobako scroll boxes + bound archival bundles ---
    # Left: Black & vermilion stacked scroll cases (x=5..14, y=37..43)
    c.hspan(6, 13, 37, aka[5])  # upper red case 3/4 top
    c.hspan(6, 13, 38, aka[3])
    c.px(9, 38, yel[5])  # gold clasp
    c.hspan(6, 13, 39, aka[1])
    c.hspan(5, 14, 40, kuro[4])  # lower black case 3/4 top
    c.hspan(5, 14, 41, kuro[2])
    c.hspan(5, 14, 42, kuro[1])
    c.hspan(5, 14, 43, kuro[0])
    c.vspan(10, 40, 43, red[4])  # crimson tying cord

    # Right: Tied scroll pyramid & ledger bundle (x=16..26, y=36..43)
    # Ledger base
    c.hspan(16, 26, 40, cha[5])
    c.hspan(16, 26, 41, cream[5])
    c.hspan(16, 26, 42, cha[3])
    c.hspan(16, 26, 43, cream[3])
    c.vspan(21, 40, 43, navy[3])
    # Two rolled scrolls resting on the ledger
    c.px(17, 38, cream[6])
    c.hspan(18, 25, 38, yel[4])
    c.hspan(18, 25, 39, yel[2])
    c.px(21, 38, red[3])
    c.px(18, 36, cream[6])
    c.hspan(19, 24, 36, midori[4])
    c.hspan(19, 24, 37, midori[2])
    c.px(22, 36, org[4])

    # --- Base rail & bracket feet (y=44..46) ---
    c.px(2, 44, dwood[0])
    c.hspan(3, 28, 44, cedar[5])
    c.hspan(22, 28, 44, cedar[4])
    c.px(29, 44, dwood[0])

    c.hspan(2, 29, 45, dwood[0])
    c.hspan(3, 6, 45, wood[3])
    c.hspan(25, 28, 45, wood[2])
    # Left & right feet at y=46
    c.px(2, 46, dwood[0])
    c.hspan(3, 5, 46, wood[2])
    c.px(6, 46, dwood[0])
    c.px(25, 46, dwood[0])
    c.hspan(26, 28, 46, wood[1])
    c.px(29, 46, dwood[0])

    c.save("se-in-scroll-shelf")


# ---------------------------------------------------------------------------
# 3. se-in-tea-kettle (16x32) - 차 가마(풍로 위 무쇠 솥)
# ---------------------------------------------------------------------------
def draw_in_tea_kettle(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(16, 32)
    kuro = R["kuro"]
    steel = R["steel"]
    cha = R["cha"]
    brick = R["brick"]
    dwood = R["darkwood"]
    aka = R["aka"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    cream = R["cream"]
    white = R["white"]
    cwhite = R["coolwhite"]

    # Delicate curling steam wisps rising above lid (y=1..7)
    steam_pts = [
        (7, 1, cwhite[3]),
        (6, 2, white[5]),
        (6, 3, white[6]),
        (7, 4, white[5]),
        (7, 5, cwhite[4]),
        (6, 6, white[6]),
        (10, 2, cwhite[3]),
        (11, 3, white[5]),
        (10, 4, white[4]),
        (9, 6, cwhite[4]),
        (10, 7, white[5]),
    ]
    for sx, sy, scol in steam_pts:
        c.px(sx, sy, scol)

    # Bronze kettle lid (futa) with 3/4 elliptical top disc & knob finial (y=8..12)
    c.px(7, 8, yel[5])
    c.px(8, 8, org[4])
    c.hspan(5, 10, 9, cha[2])
    c.hspan(6, 9, 9, yel[4])
    c.px(7, 9, cha[5])
    row10 = [cha[1], org[4], yel[4], org[4], cha[5], cha[3]]
    for i, col in enumerate(row10):
        c.px(5 + i, 10, col)
    row11 = [kuro[1], cha[5], org[4], cha[5], cha[3], kuro[1]]
    for i, col in enumerate(row11):
        c.px(5 + i, 11, col)

    # Cast-iron chagama kettle with arare hailstone texture & winged hagama flange (y=10..18)
    c.px(4, 10, kuro[2])
    c.px(11, 10, kuro[0])
    c.px(3, 11, kuro[2])
    c.px(4, 11, steel[4])
    c.px(11, 11, kuro[2])
    c.px(12, 11, kuro[0])

    # y=12..13 rounded iron upper body + side ring lugs (kan)
    row12 = [kuro[0], steel[4], steel[5], kuro[4], kuro[3], kuro[3], kuro[2], kuro[2], kuro[1], kuro[0]]
    for i, col in enumerate(row12):
        c.px(3 + i, 12, col)
    c.px(2, 13, kuro[3])  # left iron ring lug
    c.px(13, 13, kuro[1])  # right iron ring lug
    row13 = [kuro[1], kuro[4], steel[4], kuro[3], steel[3], kuro[2], kuro[3], kuro[1], kuro[1], kuro[0]]
    for i, col in enumerate(row13):
        c.px(3 + i, 13, col)

    # Signature horizontal hagama flange skirt (x=2..13, y=14..15)
    flange14 = [kuro[1], steel[5], steel[4], kuro[4], kuro[3], kuro[3], kuro[2], kuro[2], kuro[1], kuro[1], kuro[0], kuro[0]]
    for i, col in enumerate(flange14):
        c.px(2 + i, 14, col)
    c.hspan(3, 12, 15, kuro[0])
    c.hspan(4, 9, 15, kuro[2])
    c.px(5, 15, steel[3])

    # Lower kettle belly seated into brazier (y=16..17)
    row16 = [kuro[0], kuro[3], kuro[4], kuro[2], kuro[2], kuro[1], kuro[1], kuro[0]]
    for i, col in enumerate(row16):
        c.px(4 + i, 16, col)

    # Furo clay/bronze tea brazier (y=17..28, x=2..13)
    # 3/4 brazier upper collar rim wrapping kettle base
    c.px(3, 17, brick[1])
    c.px(4, 17, brick[5])
    c.hspan(5, 10, 17, kuro[1])
    c.px(11, 17, brick[3])
    c.px(12, 17, dwood[0])

    rim18 = [dwood[0], brick[4], brick[5], brick[4], brick[3], brick[3], brick[2], brick[2], brick[1], dwood[0]]
    for i, col in enumerate(rim18):
        c.px(3 + i, 18, col)

    # Plump rounded furo bowl (y=19..26, tapering at y=19 and y=25..26 for round bowl curve!)
    for y in range(19, 27):
        x0, x1 = (3, 12) if y in (19, 25, 26) else (2, 13)
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                c.px(x, y, dwood[0])
            elif x <= 4:
                c.px(x, y, brick[4] if y <= 22 else brick[3])
            elif x <= 7:
                c.px(x, y, brick[3] if y <= 23 else brick[2])
            elif x <= 10:
                c.px(x, y, brick[2] if y <= 23 else brick[1])
            else:
                c.px(x, y, brick[1] if y <= 21 else dwood[1])

    # Specular glaze highlight on upper-left brazier curve
    c.px(4, 19, brick[6])
    c.px(3, 20, brick[5])
    c.px(3, 21, brick[5])

    # Arched front fire-window (mae-kake, x=5..10, y=21..25) showing glowing charcoal embers!
    c.hspan(6, 9, 21, dwood[0])
    for fy in range(22, 26):
        c.hspan(5, 10, fy, dwood[0])
    # White ash bed & glowing binchotan charcoal inside fire window
    c.hspan(6, 9, 25, cream[3])
    c.px(7, 25, cream[5])
    c.px(6, 24, red[3])
    c.px(7, 24, org[5])
    c.px(8, 24, yel[5])
    c.px(9, 24, org[3])
    c.px(7, 23, yel[5])
    c.px(8, 23, org[4])
    c.px(6, 23, red[2])

    # Three short tripod brazier legs (y=27..28)
    c.px(3, 27, dwood[0])
    c.px(4, 27, brick[2])
    c.px(7, 27, brick[2])
    c.px(8, 27, dwood[1])
    c.px(11, 27, brick[1])
    c.px(12, 27, dwood[0])
    c.px(3, 28, dwood[1])
    c.px(4, 28, brick[1])
    c.px(7, 28, dwood[1])
    c.px(11, 28, dwood[1])
    c.px(12, 28, dwood[0])

    # Lacquered shiki-ita base board (x=1..14, y=28..30) + grounded shadow
    c.hspan(2, 13, 28, aka[2])
    c.px(3, 28, dwood[1])
    c.px(4, 28, brick[2])
    c.px(7, 28, brick[1])
    c.px(11, 28, dwood[1])
    c.px(1, 29, dwood[0])
    c.hspan(2, 13, 29, aka[3])
    c.hspan(9, 13, 29, aka[2])
    c.px(14, 29, dwood[0])
    c.px(1, 30, kuro[0])
    c.hspan(2, 13, 30, dwood[1])
    c.px(14, 30, kuro[0])
    c.px(15, 30, kuro[0])
    c.hspan(2, 15, 31, kuro[0])

    c.save("se-in-tea-kettle")


# ---------------------------------------------------------------------------
# 4. se-in-zabuton (16x16) - 방석(자부톤, 쪽빛)
# ---------------------------------------------------------------------------
def draw_in_zabuton(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(16, 16)
    navy = R["navy"]
    blue = R["blue"]
    cream = R["cream"]
    yel = R["yellow"]
    kuro = R["kuro"]

    # Grounded soft shadow (y=13)
    c.hspan(3, 13, 13, kuro[0])
    c.px(14, 12, kuro[0])

    # Gently convex plump cushion top outline (y=2) + subtle corner tassel knots at x=1/14
    c.hspan(3, 12, 2, navy[1])
    c.hspan(5, 10, 2, navy[2])

    # Plump 3/4 quilted indigo top face (y=3..10, x=2..13)
    for y in range(3, 11):
        for x in range(2, 14):
            if x == 2:
                c.px(x, y, navy[2] if y < 8 else navy[1])
            elif x == 13:
                c.px(x, y, navy[0])
            elif y == 3:
                c.px(x, y, blue[4] if x < 9 else navy[4])
            else:
                if x + y <= 10:
                    col = blue[4] if (x + y) % 2 == 0 else navy[4]
                elif x + y <= 15:
                    col = navy[4] if x < 10 else navy[3]
                elif x + y <= 19:
                    col = navy[3]
                else:
                    col = navy[2]
                c.px(x, y, col)

    # Four subtle silk corner tuft threads (sumi-busa) projecting horizontally 1px at corners
    c.px(1, 3, blue[4])
    c.px(14, 3, navy[3])
    c.px(1, 11, navy[3])
    c.px(14, 11, navy[2])

    # Subtle quilted crease dimples radiating from center tuft (x=7..8, y=6..7)
    c.px(6, 5, navy[2])
    c.px(9, 5, navy[2])
    c.px(6, 8, navy[2])
    c.px(9, 8, navy[1])
    c.px(7, 7, navy[1])
    c.px(8, 7, navy[1])
    # Center silk toji-ito tuft tassel
    c.px(7, 6, cream[6])
    c.px(8, 6, yel[4])

    # Piped front cushion seam highlight (y=10) + plump 2px front bolster thickness (y=11..12)
    c.hspan(3, 10, 10, blue[4])
    c.hspan(11, 12, 10, navy[3])

    c.px(2, 11, navy[0])
    c.hspan(3, 8, 11, navy[2])
    c.hspan(9, 12, 11, navy[1])
    c.px(13, 11, navy[0])

    c.hspan(3, 12, 12, navy[0])
    c.hspan(4, 9, 12, navy[1])

    c.save("se-in-zabuton")


# ---------------------------------------------------------------------------
# 5. se-incense (32x32) - 향로(청동 큰 향로, 다리 셋 + 연기)
# ---------------------------------------------------------------------------
def draw_incense(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(32, 32)
    cha = R["cha"]
    midori = R["midori"]
    teal = R["teal"]
    kuro = R["kuro"]
    stone = R["stone"]
    kinari = R["kinari"]
    cream = R["cream"]
    white = R["white"]
    cwhite = R["coolwhite"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    moss = R["moss"]

    # Grounded 3/4 elliptical shadow + three low stone coaster pads (y=26..30)
    for y in range(26, 31):
        for x in range(5, 29):
            dx = (x - 16.8) / 11.2
            dy = (y - 28.2) / 2.4
            if dx * dx + dy * dy <= 1.0:
                c.px(x, y, kuro[0])

    # Stone coaster pads under the 3 cabriole tripod legs
    c.hspan(5, 10, 29, stone[3])
    c.hspan(5, 10, 30, stone[1])
    c.hspan(21, 26, 29, stone[2])
    c.hspan(21, 26, 30, stone[1])
    c.hspan(13, 18, 27, stone[2])

    # Rear-center third leg (depth-offset higher & darker in the arch gap, y=22..26)
    for y in range(22, 27):
        c.px(14, y, kuro[0])
        c.px(15, y, cha[3] if y == 26 else cha[2])
        c.px(16, y, midori[2] if y == 26 else midori[1])
        c.px(17, y, kuro[0])

    # Bulbous antique bronze + verdigris cauldron belly (y=12..23)
    belly_spans = {
        12: (6, 25),
        13: (6, 25),
        14: (6, 25),
        15: (6, 25),
        16: (6, 25),
        17: (6, 25),
        18: (6, 25),
        19: (6, 25),
        20: (7, 24),
        21: (8, 23),
        22: (9, 22),
        23: (11, 20),
    }
    for y, (x0, x1) in belly_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                c.px(x, y, kuro[0])
                continue
            # Cylindrical + spherical antique bronze & verdigris patina shading
            nx = (x - 15.5) / 10.0
            ny = (y - 16.5) / 6.5
            if nx < -0.45 and ny < 0.25:
                col = cha[6] if (x + y) % 3 != 0 else midori[5]
            elif nx < -0.10 and ny < 0.45:
                col = midori[4] if y in (16, 19) else cha[5]
            elif nx < 0.25:
                col = cha[4] if (x + y) % 2 == 0 else midori[3]
            elif nx < 0.58:
                col = midori[2] if y % 2 == 0 else cha[2]
            else:
                col = cha[1] if y < 20 else kuro[1]
            c.px(x, y, col)

    # Raised bronze decorative belly band (y=17) & embossed temple lotus crest (x=13..18, y=16..20)
    for x in range(7, 25):
        c.px(x, 17, cha[5] if x < 16 else cha[3])
    # Embossed golden-bronze medallion in center
    c.hspan(14, 17, 16, cha[6])
    c.px(13, 17, yel[4])
    c.hspan(14, 17, 17, yel[4])
    c.px(15, 17, cha[3])
    c.px(18, 17, cha[4])
    c.hspan(14, 17, 18, cha[5])
    c.hspan(15, 16, 19, cha[4])

    # Ornate S-curved twin cloud/dragon ear handles (left x=2..6, right x=25..29, y=11..19)
    # Left handle (sunlit bronze + verdigris, open hole inside loop!)
    lh = [
        (3, 11, cha[4]), (4, 11, cha[6]), (5, 11, midori[4]),
        (2, 12, kuro[0]), (3, 12, cha[6]), (5, 12, cha[3]),
        (2, 13, kuro[0]), (3, 13, midori[5]),
        (2, 14, kuro[0]), (3, 14, cha[5]), (5, 14, kuro[0]),
        (2, 15, kuro[0]), (3, 15, cha[4]), (4, 15, cha[3]), (5, 15, cha[2]),
        (3, 16, kuro[0]), (4, 16, midori[4]), (5, 16, cha[3]),
        (3, 17, cha[5]), (4, 17, cha[3]),
        (2, 18, cha[4]), (3, 18, kuro[0]),
    ]
    for hx, hy, hcol in lh:
        c.px(hx, hy, hcol)

    # Right handle (shaded bronze, open hole inside loop!)
    rh = [
        (26, 11, midori[3]), (27, 11, cha[4]), (28, 11, kuro[0]),
        (26, 12, cha[2]), (28, 12, cha[3]), (29, 12, kuro[0]),
        (28, 13, midori[2]), (29, 13, kuro[0]),
        (26, 14, kuro[0]), (28, 14, cha[2]), (29, 14, kuro[0]),
        (26, 15, cha[1]), (27, 15, cha[2]), (28, 15, cha[2]), (29, 15, kuro[0]),
        (26, 16, cha[1]), (27, 16, midori[2]), (28, 16, kuro[0]),
        (27, 17, cha[2]), (28, 17, kuro[0]),
        (28, 18, kuro[0]), (29, 18, cha[2]),
    ]
    for hx, hy, hcol in rh:
        c.px(hx, hy, hcol)

    # Front two sculpted cabriole beast-paw tripod legs curving gracefully outward (y=21..28)
    # Front-left cabriole leg
    for y in range(21, 29):
        ox = -1 if y >= 24 else 0
        if y >= 27:
            ox = -2
        c.px(7 + ox, y, kuro[0])
        c.px(8 + ox, y, cha[5] if y < 26 else cha[6])
        c.px(9 + ox, y, midori[3] if y % 2 == 0 else cha[3])
        c.px(10 + ox, y, cha[1])
        c.px(11 + ox, y, kuro[0])
    c.hspan(5, 9, 28, cha[4])
    c.px(5, 28, kuro[0])
    c.px(9, 28, kuro[0])

    # Front-right cabriole leg
    for y in range(21, 29):
        ox = 1 if y >= 24 else 0
        if y >= 27:
            ox = 2
        c.px(20 + ox, y, kuro[0])
        c.px(21 + ox, y, cha[3])
        c.px(22 + ox, y, midori[2] if y % 2 == 0 else cha[2])
        c.px(23 + ox, y, cha[1])
        c.px(24 + ox, y, kuro[0])
    c.hspan(22, 26, 28, cha[2])
    c.px(22, 28, kuro[0])
    c.px(26, 28, kuro[0])

    # --- Deep 3/4 Elliptical Bronze Mouth & Temple Ash Bed (y=8..15, x=6..25) ---
    for y in range(8, 16):
        for x in range(6, 26):
            dx = (x - 15.5) / 9.6
            dy = (y - 11.5) / 3.6
            r2 = dx * dx + dy * dy
            if r2 <= 1.05:
                if r2 >= 0.72:
                    # Rolled cast-bronze lip
                    if dy < -0.35:
                        col = kuro[0] if r2 > 0.92 else cha[4]
                    elif dx < -0.2:
                        col = cha[6] if r2 < 0.90 else kuro[0]
                    elif dy > 0.45:
                        col = cha[5] if x < 17 else cha[3]
                    else:
                        col = midori[4] if x < 16 else cha[2]
                    c.px(x, y, col)
                else:
                    # Recessed pale incense ash bed
                    ash = kinari[4] if (x + y) % 3 != 0 else cream[3]
                    if dy < -0.15:
                        ash = kinari[2]  # inner back wall shadow
                    c.px(x, y, ash)

    # Outer dark outline around front lip underside (y=15) for crisp 3/4 separation
    c.hspan(9, 22, 15, cha[2])
    c.hspan(11, 20, 15, cha[5])
    c.hspan(10, 21, 16, kuro[1])

    # Upright burning incense sticks planted in center ash (x=14..17, y=7..11)
    c.vspan(14, 8, 11, moss[3])
    c.px(14, 7, org[5])
    c.vspan(15, 9, 12, teal[2])
    c.px(15, 8, yel[5])
    c.vspan(16, 8, 11, moss[2])
    c.px(16, 7, yel[5])
    c.vspan(17, 9, 11, cha[3])
    c.px(17, 8, red[4])

    # Fragrant swirling smoke wisps (y=1..6)
    smoke = [
        (14, 6, cwhite[4]), (13, 5, white[5]), (13, 4, white[6]), (14, 3, cwhite[4]), (15, 2, stone[5]), (14, 1, cwhite[3]),
        (16, 6, white[6]), (17, 5, white[5]), (18, 4, cwhite[4]), (17, 3, white[5]), (17, 2, white[6]), (18, 1, cwhite[3]),
    ]
    for sx, sy, scol in smoke:
        c.px(sx, sy, scol)

    c.save("se-incense")


# ---------------------------------------------------------------------------
# 6. se-stall-fish (32x32) - 생선 노점(나무 판 + 생선 줄)
# ---------------------------------------------------------------------------
def draw_stall_fish(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(32, 32)
    wood = R["wood"]
    cedar = R["cedar"]
    dwood = R["darkwood"]
    fwood = R["floorwood"]
    kuro = R["kuro"]
    tile = R["tile"]
    blue = R["blue"]
    glass = R["glass"]
    white = R["white"]
    cwhite = R["coolwhite"]
    cream = R["cream"]
    red = R["red"]
    aka = R["aka"]
    cha = R["cha"]
    yel = R["yellow"]
    midori = R["midori"]
    foliage = R["foliage"]

    # Grounded contact shadow (y=29..31)
    c.hspan(3, 30, 29, kuro[0])
    c.hspan(4, 30, 30, kuro[0])
    c.hspan(9, 23, 31, kuro[0])

    # --- Open wooden trestle legs & under-table cedar fish tub (y=21..30) ---
    # Left sawhorse legs (x=3..6)
    for y in range(22, 30):
        c.px(3, y, dwood[0])
        c.px(4, y, cedar[4])
        c.px(5, y, wood[2])
        c.px(6, y, dwood[0])
    # Rear depth-offset leg behind left trestle
    c.vspan(7, 22, 27, wood[1])
    c.vspan(8, 22, 27, dwood[0])

    # Right sawhorse legs (x=25..28)
    for y in range(22, 30):
        c.px(25, y, dwood[0])
        c.px(26, y, cedar[3])
        c.px(27, y, wood[1])
        c.px(28, y, dwood[0])
    c.vspan(23, 22, 27, wood[1])
    c.vspan(24, 22, 27, dwood[0])

    # Round cedar water tub (oke/tarai) underneath the board (x=10..21, y=22..30)
    # 3/4 water rim (y=22..25)
    c.hspan(11, 20, 22, cedar[4])
    c.px(10, 23, dwood[0])
    c.px(11, 23, cedar[5])
    c.hspan(12, 19, 23, glass[4])
    c.px(14, 23, glass[6])
    c.px(20, 23, cedar[3])
    c.px(21, 23, dwood[0])

    c.px(10, 24, dwood[0])
    c.px(11, 24, glass[5])
    c.hspan(12, 19, 24, glass[3])
    # Fish tail poking out of water tub!
    c.px(17, 22, tile[5])
    c.px(18, 21, tile[6])
    c.px(19, 22, tile[4])
    c.px(17, 23, tile[4])
    c.px(20, 24, glass[2])
    c.px(21, 24, dwood[0])

    c.hspan(11, 20, 25, cedar[5])
    # Cedar staves & braided bamboo hoop on tub front (y=26..29)
    for ty in range(26, 30):
        c.px(10, ty, dwood[0])
        for tx in range(11, 21):
            if ty == 27:
                col = cha[6] if tx < 16 else cha[4]  # bamboo hoop
            else:
                col = cedar[4] if (tx < 15 and tx % 2 == 0) else (cedar[3] if tx < 17 else wood[2])
            c.px(tx, ty, col)
        c.px(21, ty, dwood[0])
    c.hspan(11, 20, 30, dwood[0])

    # --- 3/4 Wet Cedar Fishmonger Plank Table (y=11..21, 9px top surface + 2px lip) ---
    c.hspan(2, 29, 11, dwood[0])
    for y in range(12, 20):
        c.px(1, y, dwood[0])
        c.px(30, y, dwood[0])
        for x in range(2, 30):
            # Horizontal plank seams at y=14 and y=17
            if y in (14, 17):
                col = wood[2] if x % 5 != 0 else wood[1]
            else:
                col = cedar[4] if x < 20 else cedar[3]
                if (x + y * 2) % 6 == 0:
                    col = fwood[4]
            c.px(x, y, col)

    # Plank front edge highlight (y=20) & front thickness (y=21)
    c.px(1, 20, dwood[0])
    c.hspan(2, 29, 20, cedar[6])
    c.hspan(21, 29, 20, cedar[5])
    c.px(30, 20, dwood[0])

    c.px(1, 21, dwood[0])
    c.hspan(2, 29, 21, wood[2])
    c.hspan(3, 12, 21, wood[3])
    c.px(30, 21, dwood[0])

    # Fresh green sasa bamboo leaf mat + crushed ice/salt on left/center of board (x=3..20, y=12..19)
    for y in range(12, 20):
        for x in range(3, 20):
            if (x - 11) ** 2 + ((y - 15.5) * 2.1) ** 2 <= 68:
                leaf = foliage[4] if (x + y) % 3 == 0 else foliage[3]
                if y >= 18:
                    leaf = foliage[2]
                c.px(x, y, leaf)
    # Crushed ice / coarse sea salt glints
    for ix, iy in [(4, 14), (6, 18), (11, 13), (14, 18), (19, 15), (9, 16)]:
        c.px(ix, iy, cwhite[5])

    # Fresh fish arranged cleanly with green sasa leaf separation on the board:
    # 1) Plump prized Red Sea Bream (Tai) at x=4..10, y=13..15
    c.hspan(5, 8, 13, red[4])
    c.px(4, 14, aka[5])
    c.px(5, 14, white[6])  # eye
    c.px(6, 14, red[5])
    c.px(7, 14, aka[5])
    c.px(8, 14, red[3])
    c.px(9, 13, red[3])   # forked tail top
    c.px(9, 15, red[2])   # forked tail bottom
    c.hspan(5, 8, 15, cream[5])  # silvery-pink belly

    # 2) Sleek Blue-Silver Bonito at x=12..19, y=13..15 (separated by sasa leaf x=10..11)
    c.hspan(13, 17, 13, blue[2])
    c.px(12, 14, tile[5])
    c.px(13, 14, white[6])
    c.hspan(14, 17, 14, tile[5])
    c.px(18, 13, tile[4])
    c.px(18, 15, tile[3])
    c.hspan(13, 16, 15, cwhite[4])

    # 3) Sleek Mackerel at x=8..16, y=17..19 (clean dark green sasa leaf gap at y=16!)
    c.hspan(9, 14, 17, blue[3])
    c.px(8, 18, tile[5])
    c.px(9, 18, white[6])
    c.hspan(10, 14, 18, tile[6])
    c.px(15, 17, tile[4])
    c.px(15, 19, tile[2])
    c.hspan(9, 13, 19, cwhite[4])

    # Woven round bamboo zaru basket on right of board (x=21..28, y=12..19) heaped with red prawns/clams
    for y in range(13, 19):
        for x in range(21, 29):
            dx = (x - 24.5) / 3.8
            dy = (y - 15.8) / 3.0
            r2 = dx * dx + dy * dy
            if r2 <= 1.05:
                if r2 > 0.68:
                    c.px(x, y, yel[4] if (x + y) % 2 == 0 else cha[5])
                else:
                    c.px(x, y, aka[4] if (x + y) % 2 == 0 else cream[5])
    c.px(24, 15, red[4])
    c.px(25, 16, R["orange"][4])

    # --- Upper Bamboo Drying Rack & Hanging Fish Line ("생선 줄", y=1..13) ---
    # Left & right green bamboo poles anchored onto the table corners (x=3..4 and x=27..28)
    for y in range(2, 14):
        c.px(3, y, midori[2])
        c.px(4, y, midori[5] if y % 4 != 0 else yel[3])
        c.px(27, y, midori[4] if y % 4 != 0 else yel[3])
        c.px(28, y, midori[1])
    # Straw rope lashings at top corners
    c.hspan(3, 5, 3, yel[4])
    c.hspan(26, 28, 3, yel[3])
    # Gently sagging straw fish-line across x=5..26 (y=3..4)
    for x in range(5, 27):
        ry = 4 if 9 <= x <= 22 else 3
        c.px(x, ry, yel[4] if x % 2 == 0 else cha[5])

    # 4 Hanging dried fish / squid along the line (y=4..10) with clean air gaps!
    # Fish 1 (x=6..8, y=4..9): silvery dried aji
    c.px(7, 4, cha[5])
    c.hspan(6, 8, 5, tile[4])
    c.px(6, 6, tile[6])
    c.px(7, 6, white[5])
    c.px(8, 6, tile[3])
    c.px(6, 7, tile[5])
    c.px(7, 7, tile[4])
    c.px(8, 7, tile[2])
    c.px(7, 8, tile[3])
    c.px(6, 9, tile[4])
    c.px(8, 9, tile[2])

    # Fish 2 (x=11..13, y=5..10): red split himono sea bream
    c.px(12, 5, red[3])
    c.hspan(11, 13, 6, aka[4])
    c.px(11, 7, red[4])
    c.px(12, 7, cream[5])
    c.px(13, 7, red[2])
    c.px(11, 8, aka[4])
    c.px(12, 8, aka[5])
    c.px(13, 8, red[1])
    c.px(12, 9, red[3])
    c.px(11, 10, red[3])
    c.px(13, 10, red[1])

    # Squid 3 (x=16..19, y=5..10): pale dried surume squid
    c.hspan(17, 18, 5, cream[6])
    c.hspan(16, 19, 6, cream[5])
    c.hspan(17, 18, 7, cha[6])
    c.px(16, 8, cream[4])
    c.px(17, 8, cream[5])
    c.px(18, 8, cha[5])
    c.px(19, 8, cream[3])
    c.px(16, 9, cream[4])
    c.px(18, 9, cream[4])

    # Fish 4 (x=22..24, y=4..9): blue-backed dried mackerel
    c.px(23, 4, cha[4])
    c.hspan(22, 24, 5, blue[3])
    c.px(22, 6, tile[5])
    c.px(23, 6, blue[4])
    c.px(24, 6, blue[1])
    c.px(22, 7, white[5])
    c.px(23, 7, tile[4])
    c.px(24, 7, blue[2])
    c.px(23, 8, tile[3])
    c.px(22, 9, tile[4])
    c.px(24, 9, tile[2])

    c.save("se-stall-fish")


# ---------------------------------------------------------------------------
# 7. se-stall-food (32x32) - 포장마차(작은 지붕 + 솥 + 그릇, 야타이)
# ---------------------------------------------------------------------------
def draw_stall_food(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(32, 32)
    wood = R["wood"]
    cedar = R["cedar"]
    dwood = R["darkwood"]
    fwood = R["floorwood"]
    kuro = R["kuro"]
    steel = R["steel"]
    navy = R["navy"]
    blue = R["blue"]
    red = R["red"]
    aka = R["aka"]
    org = R["orange"]
    yel = R["yellow"]
    cha = R["cha"]
    cream = R["cream"]
    white = R["white"]

    # Grounded shadow under yatai cart & wheel (y=29..31)
    c.hspan(5, 30, 29, kuro[0])
    c.hspan(5, 30, 30, kuro[0])
    c.hspan(17, 27, 31, kuro[0])

    # --- Small Pitched Cedar-Shingle Yatai Roof (y=1..8, x=3..29, strictly parallel vertical sides!) ---
    # Ridge pole (y=1..2) with dark iron/copper end caps
    c.hspan(4, 28, 1, dwood[0])
    c.px(3, 2, kuro[3])
    c.hspan(4, 28, 2, cedar[6])
    c.hspan(20, 28, 2, cedar[5])
    c.px(29, 2, kuro[2])

    # Pitched 3/4 shingle slope (y=3..7) with strictly parallel vertical sides x=3..29 (zero trapezoid!)
    for y in range(3, 8):
        x0, x1 = 3, 29
        c.px(x0, y, dwood[0])
        c.px(x1, y, dwood[0])
        for x in range(x0 + 1, x1):
            # Staggered vertical wood-shingle joints + horizontal course step at y=5
            shingle_edge = ((x + (2 if y >= 5 else 0)) % 4 == 0)
            if y == 5:
                col = wood[2] if shingle_edge else cedar[3]
            elif shingle_edge:
                col = wood[3] if x < 18 else wood[2]
            else:
                col = cedar[5] if (y <= 4 and x < 19) else (cedar[4] if x < 22 else fwood[3])
            c.px(x, y, col)

    # Scalloped shingle eaves lip (y=8)
    c.px(3, 8, dwood[0])
    for x in range(4, 29):
        c.px(x, 8, cedar[5] if x % 2 == 0 else wood[2])
    c.px(29, 8, dwood[0])

    # --- Asymmetric Hanging Red Mini-Lantern on Left Eave (x=0..4, y=9..16) ---
    c.px(2, 9, kuro[2])
    c.hspan(1, 3, 10, kuro[1])
    for ly in range(11, 15):
        c.px(0, ly, red[0])
        c.px(1, ly, red[4] if ly < 13 else red[3])
        c.px(2, ly, yel[5] if ly in (12, 13) else org[4])
        c.px(3, ly, red[3] if ly < 13 else red[2])
        c.px(4, ly, aka[0])
    c.hspan(1, 3, 15, kuro[1])
    c.px(2, 16, red[3])  # tiny tassel

    # --- Corner Posts & Split Indigo Noren Valance (y=9..12) ---
    for y in range(9, 14):
        c.px(5, y, cedar[4])
        c.px(6, y, wood[1])
        c.px(26, y, cedar[3])
        c.px(27, y, dwood[0])
        c.hspan(7, 25, y, dwood[0])

    # 3 Split indigo noren flaps (y=9..11) with white crest marks
    for fx0, fx1 in [(7, 12), (14, 18), (20, 25)]:
        c.hspan(fx0, fx1, 9, navy[2])
        c.hspan(fx0, fx1, 10, navy[4])
        c.hspan(fx0, fx1, 11, navy[3])
        mid = (fx0 + fx1) // 2
        c.px(mid, 10, cream[6])
        c.px(mid + 1, 10, cream[4])

    # --- Deep 3/4 Hinoki Counter Top with Simmering Pot & Bowls (y=13..20, 8px deep!) ---
    for y in range(13, 20):
        c.px(4, y, dwood[0])
        c.px(28, y, dwood[0])
        for x in range(5, 28):
            col = cedar[5] if (y >= 18 and x < 20) else (cedar[4] if x < 22 else fwood[3])
            if y == 13:
                col = wood[2]  # subtle noren shadow along rear edge
            c.px(x, y, col)

    # (A) Simmering cast-iron broth cauldron ("솥", x=6..15, y=12..19)
    for y in range(13, 19):
        for x in range(6, 16):
            dx = (x - 10.5) / 4.6
            dy = (y - 15.6) / 2.8
            r2 = dx * dx + dy * dy
            if r2 <= 1.08:
                if r2 >= 0.66:
                    c.px(x, y, steel[4] if (dx < 0 and dy < 0) else (kuro[2] if dy > 0 else kuro[0]))
                else:
                    # Half wooden lid on left, bubbling golden oden/broth on right!
                    if x <= 9:
                        c.px(x, y, cha[5] if y < 16 else cha[4])
                    else:
                        c.px(x, y, yel[5] if (x + y) % 3 == 0 else org[4])
    c.px(8, 15, cha[2])  # wooden lid handle bar
    c.px(8, 16, cha[6])
    c.px(12, 15, cream[6])  # tofu/daikon floating in broth
    c.px(11, 17, red[4])
    # Tiny rising steam pixels above cauldron!
    c.px(11, 11, white[6])
    c.px(12, 12, white[5])
    c.px(13, 10, cream[5])

    # (B) Bowls & skewers on right counter ("그릇", x=17..26, y=13..19)
    # Red lacquer noodle/rice bowl (x=17..20, y=15..18)
    c.hspan(17, 20, 15, red[3])
    c.px(17, 16, red[4])
    c.hspan(18, 19, 16, cream[6])  # rice/noodles inside bowl mouth
    c.px(20, 16, red[2])
    c.hspan(17, 20, 17, red[3])
    c.px(20, 17, red[1])
    c.hspan(18, 19, 18, kuro[1])

    # Stack of two white-and-blue porcelain donburi bowls (x=22..26, y=13..18)
    c.hspan(23, 25, 13, white[6])
    c.px(22, 14, white[6])
    c.hspan(23, 25, 14, cream[4])  # bowl interior
    c.px(26, 14, white[4])
    c.hspan(22, 26, 15, blue[4])  # blue ceramic pattern band
    c.hspan(22, 26, 16, white[5])
    c.hspan(22, 26, 17, blue[3])  # second stacked bowl rim
    c.hspan(23, 25, 18, cream[3])

    # Chopstick jar / dango skewers at x=19..21, y=12..14
    c.px(19, 12, yel[4])
    c.px(21, 12, aka[5])
    c.hspan(19, 21, 13, cha[5])
    c.hspan(19, 21, 14, cha[3])

    # Counter front lip (y=20) + eave shadow (y=21)
    c.px(4, 20, dwood[0])
    c.hspan(5, 27, 20, cedar[6])
    c.hspan(20, 27, 20, cedar[5])
    c.px(28, 20, dwood[0])
    c.hspan(4, 28, 21, dwood[0])
    c.hspan(5, 27, 21, wood[1])

    # --- Koshi Vertical-Slatted Lower Cart Body (y=22..27, x=5..27) ---
    for y in range(22, 28):
        c.px(5, y, dwood[0])
        c.px(27, y, dwood[0])
        for x in range(6, 27):
            if y == 25:
                col = wood[3] if x < 18 else wood[2]
            elif x % 2 == 0:
                col = cedar[4] if x < 18 else cedar[3]
            else:
                col = wood[1] if y > 22 else dwood[1]
            c.px(x, y, col)
    c.hspan(5, 27, 28, dwood[0])

    # Left sturdy support post/foot (x=6..8, y=28..30)
    c.hspan(6, 8, 28, wood[3])
    c.px(6, 29, dwood[0])
    c.px(7, 29, cedar[3])
    c.px(8, 29, dwood[0])
    c.px(7, 30, wood[1])

    # Spoked wooden yatai cart wheel mounted on lower-right (center ~ (21.5, 26.5), r=4)
    for y in range(22, 31):
        for x in range(17, 27):
            dx = x - 21.5
            dy = y - 26.5
            d = math.hypot(dx, dy)
            if 3.2 <= d <= 4.3:
                if d >= 3.85:
                    c.px(x, y, dwood[0])
                else:
                    c.px(x, y, cedar[5] if (dx < 0 and dy < 0) else wood[3])
            elif d <= 1.2:
                c.px(x, y, kuro[3] if dx < 0 else kuro[1])  # iron axle hub
            elif abs(dx) < 0.6 or abs(dy) < 0.6 or abs(abs(dx) - abs(dy)) < 0.55:
                if d < 3.2:
                    c.px(x, y, cedar[4] if dx <= 0 else wood[2])  # wooden spokes

    c.save("se-stall-food")


# ---------------------------------------------------------------------------
# 8. se-torii-small (48x48) - 작은 도리이(붉은, 폭 3)
# ---------------------------------------------------------------------------
def draw_torii_small(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(48, 48)
    kuro = R["kuro"]
    red = R["red"]
    aka = R["aka"]
    org = R["orange"]
    yel = R["yellow"]
    cha = R["cha"]
    stone = R["stone"]
    moss = R["moss"]
    white = R["white"]
    cwhite = R["coolwhite"]

    # Grounded cast shadows from twin pillar bases (central path x=20..29 kept clear!)
    c.hspan(8, 20, 45, kuro[0])
    c.hspan(9, 21, 46, kuro[0])
    c.hspan(30, 43, 45, kuro[0])
    c.hspan(31, 44, 46, kuro[0])

    # --- Twin Cylindrical Vermilion Pillars (Hashira, x=10..15 and x=32..37, y=10..40) ---
    for px0, shade_bias in [(10, 0), (32, 1)]:
        for y in range(10, 41):
            # Radial cylindrical shading across 6px width
            cols = [
                red[0],
                red[3] if shade_bias == 0 else red[2],
                org[4] if shade_bias == 0 else aka[4],
                aka[4] if shade_bias == 0 else red[3],
                red[2],
                aka[0],
            ]
            # Cast drop shadows right below shimaki (y=10..12) and nuki (y=20..21)
            if y in (10, 11, 20, 21):
                cols = [red[0], red[1], red[2], red[1], aka[1], aka[0]]
            for i, col in enumerate(cols):
                c.px(px0 + i, y, col)

    # --- Center Vertical Strut (Gakuzuka) & Sacred Framed Plaque (x=21..26, y=10..17) ---
    for y in range(10, 18):
        for x in range(21, 27):
            if x in (21, 26) or y in (10, 17):
                c.px(x, y, kuro[0])
            elif x in (22, 25) or y in (11, 16):
                c.px(x, y, yel[3] if (x + y) % 2 == 0 else kuro[2])
            else:
                c.px(x, y, kuro[1])
    # Symbolic gold emblem dot inside plaque (zero text!)
    c.px(23, 13, yel[5])
    c.px(24, 13, org[4])
    c.px(23, 14, org[4])
    c.px(24, 14, yel[3])

    # --- Penetrating Lower Tie-Beam (Nuki, x=5..42, y=16..19) with 3/4 Top Ledge! ---
    # Re-draw plaque front over nuki after nuki so plaque sits proud in front!
    for x in range(5, 43):
        c.px(x, 15, red[0])  # back edge outline
        # 3/4 visible top ledge of nuki beam (y=16)
        c.px(x, 16, org[4] if x < 28 else aka[4])
        # Front vertical face of nuki (y=17..18)
        c.px(x, 17, red[3] if x < 30 else red[2])
        c.px(x, 18, red[2] if x < 30 else red[1])
        c.px(x, 19, aka[0])
    c.vspan(5, 16, 18, red[0])
    c.vspan(42, 16, 18, aka[0])

    # Black wooden wedge keys (kusabi) where nuki pierces the two columns
    for wx in (9, 16, 31, 38):
        c.px(wx, 15, kuro[2])
        c.px(wx, 16, kuro[3])
        c.px(wx, 17, kuro[1])

    # Re-stamp proud gakuzuka plaque front (x=21..26, y=10..18)
    for y in range(10, 19):
        for x in range(21, 27):
            if x in (21, 26) or y in (10, 18):
                c.px(x, y, kuro[0])
            elif y == 11 or x == 22:
                c.px(x, y, yel[4])
            elif y == 17 or x == 25:
                c.px(x, y, cha[4])
            else:
                c.px(x, y, kuro[1])
    c.px(23, 13, yel[5])
    c.px(24, 14, yel[4])
    c.px(23, 15, org[4])

    # --- Braided Shimenawa Sacred Straw Rope & 3 White Zigzag Shide (y=20..25) ---
    for x in range(15, 33):
        sy = 21 if 19 <= x <= 28 else 20
        c.px(x, sy, yel[4] if x % 2 == 0 else cha[5])
        c.px(x, sy + 1, cha[4] if x % 2 == 0 else yel[3])
    # 3 crisp white shide lightning zigzags
    for sx in (17, 23, 29):
        c.px(sx, 22, white[6])
        c.px(sx + 1, 22, cwhite[4])
        c.px(sx + 1, 23, white[6])
        c.px(sx, 24, white[6])
        c.px(sx + 1, 24, cwhite[3])
        c.px(sx, 25, cwhite[4])

    # --- Curved Upper Lintel (Kasagi black 3/4 top cap + Shimaki vermilion beam, x=2..45) ---
    for x in range(2, 46):
        # Gentle Myojin upward curve (sori) at wingtips
        dist_center = abs(x - 23.5)
        if dist_center > 17.5:
            y_top = 2
        elif dist_center > 11.5:
            y_top = 3
        else:
            y_top = 4

        # Slanted wingtip cut: top cap is widest (x=2..45), shimaki tapers inward (x=4..43)
        c.px(x, y_top, kuro[0])  # back top outline
        # 3px deep visible 3/4 black-lacquered top surface!
        c.px(x, y_top + 1, kuro[5] if x < 26 else kuro[4])
        c.px(x, y_top + 2, kuro[4] if x < 30 else kuro[3])
        c.px(x, y_top + 3, kuro[2] if x < 30 else kuro[1])  # front edge of black cap

        if 4 <= x <= 43:
            # Vermilion shimaki secondary lintel underneath kasagi
            c.px(x, y_top + 4, org[4] if x < 28 else aka[4])
            c.px(x, y_top + 5, red[3] if x < 32 else red[2])
            c.px(x, y_top + 6, red[1])
            if 6 <= x <= 41:
                c.px(x, y_top + 7, red[0])

    # Clean beveled wingtip outlines
    c.vspan(2, 2, 4, kuro[0])
    c.vspan(45, 2, 4, kuro[0])
    c.px(3, 5, kuro[0])
    c.px(44, 5, kuro[0])
    c.px(4, 6, red[0])
    c.px(43, 6, aka[0])

    # --- Carved Kamebara Pillar Pedestal Bases (x=8..17 and x=30..39, y=38..45) ---
    for bx0 in (8, 30):
        # 3/4 curved stone collar top wrapping red pillar base (y=38..40)
        c.hspan(bx0 + 1, bx0 + 8, 38, kuro[0])
        c.px(bx0 + 2, 38, red[2])
        c.px(bx0 + 3, 38, aka[4])
        c.px(bx0 + 4, 38, red[3])
        c.px(bx0 + 5, 38, red[2])

        collar39 = [kuro[0], stone[4], stone[5], kuro[4], kuro[3], kuro[3], stone[2], kuro[1], kuro[1], kuro[0]]
        for i, col in enumerate(collar39):
            c.px(bx0 + i, 39, col)
        collar40 = [kuro[0], stone[3], stone[4], stone[4], kuro[3], kuro[2], kuro[2], kuro[1], kuro[1], kuro[0]]
        for i, col in enumerate(collar40):
            c.px(bx0 + i, 40, col)

        # Cylindrical granite/kuro pedestal drum (y=41..44)
        for y in range(41, 45):
            drum = [kuro[0], stone[3], stone[4], kuro[3], kuro[2], kuro[2], kuro[1], kuro[1], kuro[0], kuro[0]]
            for i, col in enumerate(drum):
                c.px(bx0 + i, y, col)
        # Touch of shrine moss at pedestal base
        c.px(bx0 + 2, 43, moss[3])
        c.px(bx0 + 3, 44, moss[2])
        c.px(bx0 + 6, 44, moss[1])
        c.hspan(bx0 + 1, bx0 + 8, 45, kuro[0])

    c.save("se-torii-small")


# ---------------------------------------------------------------------------
# 9. se-tree-cedar (32x64) - 삼나무(곧고 높은 원뿔, 가도 가로수)
# ---------------------------------------------------------------------------
def draw_tree_cedar(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(32, 64)
    fol = R["foliage"]
    mid = R["midori"]
    moss = R["moss"]
    wood = R["wood"]
    cedar = R["cedar"]
    dwood = R["darkwood"]
    brick = R["brick"]
    kuro = R["kuro"]

    # 2-step grounded canopy/root shadow (y=56..62) shifted slightly right/down
    for y in range(56, 63):
        for x in range(5, 29):
            dx = (x - 17.2) / 11.2
            dy = (y - 59.2) / 3.1
            r2 = dx * dx + dy * dy
            if r2 <= 0.78:
                c.px(x, y, kuro[0])
            elif r2 <= 1.02 and (x + y) % 2 == 0:
                c.px(x, y, fol[0])

    # --- Straight Fibrous Sugi Trunk & Mossy Buttress Roots (y=44..60) ---
    for y in range(44, 60):
        flare = max(0, y - 54)
        x0 = 12 - (flare * 3) // 4
        x1 = 19 + (flare * 3) // 4
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                c.px(x, y, dwood[0])
            elif x <= x0 + 2:
                c.px(x, y, cedar[4] if (x + y) % 3 != 0 else brick[3])
            elif x <= 15:
                c.px(x, y, wood[3] if x % 2 == 0 else brick[2])
            elif x == 16:
                c.px(x, y, wood[1])  # vertical bark fissure
            elif x <= x1 - 2:
                c.px(x, y, wood[2] if y % 2 == 0 else dwood[2])
            else:
                c.px(x, y, dwood[1])

    # Root toes & shrine moss pockets at y=56..60
    c.px(9, 59, dwood[0])
    c.px(10, 59, wood[3])
    c.px(11, 58, moss[3])
    c.px(12, 59, moss[2])
    c.px(15, 59, dwood[1])
    c.px(16, 60, dwood[0])
    c.px(19, 58, moss[2])
    c.px(20, 59, moss[1])
    c.px(22, 59, dwood[0])

    # --- 7 Overlapping Feathery Evergreen Cedar Bough Tiers (y=2..50) ---
    # Each tier is composed of clustered sub-lobes (cx, cy, rx, ry) so edges are ragged
    # cedar needle fronds and undersides cast deep 3/4 overlap valleys onto the tier below.
    tiers = [
        # (tier_index, list of (cx, cy, rx, ry))
        (6, [(8.0, 44.5, 6.2, 4.5), (15.5, 45.5, 6.8, 4.6), (23.2, 44.5, 6.2, 4.5), (12.0, 43.0, 6.5, 4.2), (19.5, 43.0, 6.5, 4.2)]),
        (5, [(9.2, 38.0, 5.8, 4.3), (15.5, 39.0, 6.2, 4.4), (22.0, 38.0, 5.8, 4.3), (13.0, 36.5, 5.8, 4.0), (18.5, 36.5, 5.8, 4.0)]),
        (4, [(10.2, 31.5, 5.3, 4.2), (15.8, 32.5, 5.8, 4.2), (21.0, 31.5, 5.3, 4.2), (13.5, 30.0, 5.2, 3.8)]),
        (3, [(11.5, 25.2, 4.8, 4.0), (15.8, 26.0, 5.2, 4.0), (19.8, 25.2, 4.8, 4.0)]),
        (2, [(12.6, 19.2, 4.3, 3.8), (15.8, 19.8, 4.6, 3.8), (18.8, 19.2, 4.2, 3.8)]),
        (1, [(13.8, 13.5, 3.6, 3.6), (16.0, 14.0, 3.8, 3.6), (17.8, 13.5, 3.5, 3.6)]),
        (0, [(15.5, 8.0, 3.0, 4.0), (15.5, 4.5, 1.8, 2.8)]),
    ]

    # Paint bottom-tier to top-tier so upper tiers naturally overhang and cast 3/4 shadow!
    for t_idx, lobes in tiers:
        y_min = max(1, int(min(cy - ry - 1 for _, cy, _, ry in lobes)))
        y_max = min(52, int(max(cy + ry + 1 for _, cy, _, ry in lobes)))
        for y in range(y_min, y_max + 1):
            for x in range(1, 31):
                best_v = 99.0
                best_lobe = lobes[0]
                for lobe in lobes:
                    cx, cy, rx, ry = lobe
                    # Deterministic feathery needle jag without noise speckles
                    jag = 0.12 * (((x * 7 + y * 13 + t_idx * 5) % 5) - 2)
                    v = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + jag
                    if v < best_v:
                        best_v = v
                        best_lobe = lobe
                if best_v <= 1.0:
                    cx, cy, rx, ry = best_lobe
                    nx = (x - 15.5) / max(3.5, (14.0 - t_idx * 1.4))
                    ny = (y - cy) / ry
                    # Soft evergreen outline on outer boundary / scalloped drooping bough undersides
                    if best_v > 0.78 and (ny > 0.22 or nx > 0.45 or nx < -0.78):
                        col = fol[0]
                    elif ny > 0.40:
                        # Scalloped shadowed bough underside creating organic tier separation!
                        col = fol[0] if (nx > -0.15 or best_v > 0.62) else fol[1]
                    elif nx < -0.25 and ny < 0.05:
                        # Sunlit upper-left cedar needle tuft
                        col = fol[5] if (x // 2 + y) % 3 == 0 else fol[4]
                    elif nx < 0.18 and ny < 0.25:
                        col = mid[4] if (x + y) % 4 == 0 else fol[3]
                    elif nx < 0.48:
                        col = fol[2] if (x // 2 + y) % 2 == 0 else mid[2]
                    else:
                        col = fol[1] if ny < 0.2 else fol[0]
                    c.px(x, y, col)

    # Crisp spire tip at y=2..3
    c.px(15, 2, fol[3])
    c.px(15, 3, fol[5])
    c.px(16, 3, fol[2])
    # Subtle inner trunk peek through boughs at y=41..42
    c.px(15, 41, dwood[1])
    c.px(16, 41, dwood[0])
    c.px(15, 42, wood[2])

    c.save("se-tree-cedar")


# ---------------------------------------------------------------------------
# 10. se-tree-cherry (48x48) - 벚나무(분홍 꽃 둥근 수관)
# ---------------------------------------------------------------------------
def draw_tree_cherry(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(48, 48)
    pink = R["pink"]
    red = R["red"]
    white = R["white"]
    cream = R["cream"]
    mid = R["midori"]
    dwood = R["darkwood"]
    wood = R["wood"]
    cedar = R["cedar"]
    kuro = R["kuro"]

    # Grounded opaque contact shadow (y=40..46, x=8..41)
    for y in range(40, 47):
        for x in range(8, 42):
            dx = (x - 25.0) / 15.5
            dy = (y - 43.2) / 3.2
            r2 = dx * dx + dy * dy
            if r2 <= 0.82:
                c.px(x, y, kuro[0])
            elif r2 <= 1.02 and (x + y) % 2 == 0:
                c.px(x, y, kuro[0])

    # --- Gnarled Dark Sakura Trunk & Spreading Upper Boughs (y=28..44) ---
    # Left spreading limb (x=15..22, y=28..34)
    for i in range(7):
        lx = 16 + i
        ly = 28 + i
        c.hspan(lx, lx + 3, ly, wood[2])
        c.px(lx, ly, dwood[0])
        c.px(lx + 1, ly, wood[4])
        c.px(lx + 3, ly, dwood[0])
    # Right spreading limb (x=25..33, y=28..34)
    for i in range(7):
        rx = 30 - i
        ry = 28 + i
        c.hspan(rx, rx + 3, ry, dwood[2])
        c.px(rx, ry, wood[3])
        c.px(rx + 3, ry, dwood[0])

    # Main cherry trunk with horizontal lenticel bark ticks & flared roots (y=33..44)
    for y in range(33, 45):
        flare = max(0, y - 39)
        x0 = 20 - flare
        x1 = 27 + flare
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                c.px(x, y, dwood[0])
            elif x <= x0 + 2:
                c.px(x, y, wood[4] if y % 3 != 0 else cedar[5])  # lenticel highlight
            elif x <= 24:
                c.px(x, y, wood[3] if (x + y) % 4 != 0 else cedar[4])
            elif x <= x1 - 2:
                c.px(x, y, dwood[2])
            else:
                c.px(x, y, dwood[1])
    # Root notches at bottom so roots grip the ground organically
    c.px(20, 44, kuro[0])
    c.px(21, 44, kuro[0])
    c.px(25, 44, kuro[0])
    c.px(26, 44, kuro[0])

    # --- 9 Multi-Layered Sakura Blossom Sub-Crowns (mc-c-city-tree-keyaki cluster grammar!) ---
    # Ordered back/lower-shaded puffs first, forward/upper-sunlit puffs last so overlap valleys read in 3/4!
    puffs = [
        # (cx, cy, rx, ry, brightness_bias)
        (36.0, 25.5, 8.2, 6.8, -1),  # lower-right shaded bough
        (11.5, 25.5, 7.8, 6.4, 0),   # lower-left drooping bough
        (23.5, 27.0, 8.0, 5.8, -1),  # lower-center belly puff
        (34.5, 14.5, 8.2, 6.8, 0),   # upper-right puff
        (9.8, 17.5, 7.6, 6.6, 1),    # mid-left puff
        (23.5, 8.8, 8.0, 6.4, 1),    # top apex crown
        (28.5, 19.0, 7.8, 6.4, 0),   # center-right puff
        (14.5, 11.2, 7.8, 6.4, 2),   # upper-left sunlit crown
        (19.5, 18.5, 8.2, 6.5, 1),   # central forward blossom cluster
    ]

    for p_idx, (cx, cy, rx, ry, bias) in enumerate(puffs):
        x_start = max(1, int(cx - rx - 2))
        x_end = min(46, int(cx + rx + 2))
        y_start = max(1, int(cy - ry - 2))
        y_end = min(35, int(cy + ry + 2))
        for y in range(y_start, y_end + 1):
            for x in range(x_start, x_end + 1):
                # 2-4px blossom-tuft scalloping around cluster perimeter
                tuft = 0.14 * (((x // 2) * 11 + (y // 2) * 17 + p_idx * 7) % 5 - 2)
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                r2 = dx * dx + dy * dy + tuft
                if r2 <= 1.0:
                    # Cluster-local + global upper-left lighting
                    lit = (-0.55 * dx - 0.65 * dy) + 0.16 * bias - 0.012 * (x - 18) - 0.014 * (y - 14)
                    clump = ((x // 2) * 5 + (y // 2) * 9 + p_idx) % 4

                    if r2 > 0.80 and (dy > 0.18 or dx > 0.42):
                        # Deep plum-rose valley shadow / outer underside outline separating puffs!
                        col = pink[0] if dy > 0.42 else pink[1]
                    elif r2 > 0.85:
                        col = pink[1] if x > 26 else pink[2]
                    elif lit > 0.62:
                        # Frothy 2-3px sakura petal clusters instead of a single white sheet
                        petal_tex = (x * 3 + y * 5 + p_idx) % 5
                        col = white[6] if petal_tex in (0, 1) else (pink[5] if petal_tex in (2, 3) else pink[4])
                    elif lit > 0.28:
                        col = pink[5] if clump in (1, 2) else (white[6] if clump == 0 and (x + y) % 2 == 0 else pink[4])
                    elif lit > -0.05:
                        col = pink[4] if clump != 3 else pink[3]
                    elif lit > -0.35:
                        col = pink[3] if clump != 0 else pink[2]
                    else:
                        col = pink[2] if dy < 0.35 else pink[1]
                    c.px(x, y, col)

    # Dark cherry twig peeks & 6 tiny fresh spring green leaf accents tucked in branch forks
    twig_pts = [(18, 28, dwood[1]), (19, 27, dwood[2]), (28, 28, dwood[1]), (27, 27, dwood[0])]
    for tx, ty, tcol in twig_pts:
        c.px(tx, ty, tcol)
    leaf_pts = [
        (14, 24, mid[5]), (15, 24, mid[4]),
        (26, 25, mid[4]), (27, 25, mid[3]),
        (31, 14, mid[5]), (11, 13, mid[5]),
    ]
    for lx, ly, lcol in leaf_pts:
        c.px(lx, ly, lcol)

    # Scattered fallen sakura petals around the root shadow on the ground (y=41..46)
    petals = [
        (11, 43, pink[5]), (14, 45, pink[4]), (18, 45, white[6]),
        (29, 45, pink[5]), (33, 44, pink[4]), (37, 43, pink[5]),
        (35, 41, pink[3]), (13, 41, pink[4]),
    ]
    for px_x, px_y, pcol in petals:
        c.px(px_x, px_y, pcol)

    c.save("se-tree-cherry")


def main() -> None:
    ramps = load_ramps()
    draw_in_lantern_hang(ramps)
    draw_in_scroll_shelf(ramps)
    draw_in_tea_kettle(ramps)
    draw_in_zabuton(ramps)
    draw_incense(ramps)
    draw_stall_fish(ramps)
    draw_stall_food(ramps)
    draw_torii_small(ramps)
    draw_tree_cedar(ramps)
    draw_tree_cherry(ramps)
    print(f"Generated 10 sprites in {OUT_DIR}")


if __name__ == "__main__":
    main()
