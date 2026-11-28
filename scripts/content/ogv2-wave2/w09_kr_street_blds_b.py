#!/usr/bin/env python3
"""OGv2 Wave-2 Agent 9: Korean Multi-Sangga Buildings B & Street/Alley Props (Pure 1-Pass).

Generates 6 1x pixel-art sprites locked to harness/object-gen-v2/palettes/fable-city.json:
  1. mc-bld-kr-pcnorae.png       (80x128) - 4F PC Bang, Coin Karaoke & Cafe Multi-Sangga
  2. mc-bld-kr-hagwon.png        (80x128) - 4F Cram-School (Hagwon) & Study Cafe Building
  3. mc-prop-kr-pyeongsang.png   (48x32)  - Alley Wooden Pyeongsang & Chili Planters
  4. mc-prop-kr-scooter-delivery.png (32x32) - Food-Delivery Scooter with Mint Box
  5. mc-prop-kr-bike-share.png   (48x32)  - Seoul Ttareungi Public Bike-Share Station
  6. mc-prop-kr-air-banner-pair.png (32x48) - Glowing Air-Sign Pillar & Cedar A-Board
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/art-beodeul-objects-tie-4a066dd020f46d0a")
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-kr-street" / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


P = load_ramps()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def dot(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        xa = max(0, x0)
        xb = min(self.w - 1, x1)
        ya = max(0, y0)
        yb = min(self.h - 1, y1)
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.rect(x, y0, x, y1, c)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        border: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def bitmap(
        self,
        x0: int,
        y0: int,
        rows: list[str],
        fg: tuple[int, int, int, int],
        shadow: tuple[int, int, int, int] | None = None,
    ) -> int:
        if shadow is not None:
            for dy, row in enumerate(rows):
                for dx, ch in enumerate(row):
                    if ch == "#":
                        self.dot(x0 + dx + 1, y0 + dy + 1, shadow)
                    elif ch == "+":
                        self.dot(x0 + dx + 1, y0 + dy + 1, shadow)
        w = 0
        for dy, row in enumerate(rows):
            w = max(w, len(row))
            for dx, ch in enumerate(row):
                if ch == "#":
                    self.dot(x0 + dx, y0 + dy, fg)
        return w


# Crisp 7..9 x 8 Hangul & ASCII pixel glyphs for Korean signboards
GLYPHS_8: dict[str, list[str]] = {
    "코": [
        ".#####.",
        ".....#.",
        ".#####.",
        ".....#.",
        "...#...",
        "...#...",
        "#######",
        ".......",
    ],
    "인": [
        ".###..#",
        "#...#.#",
        "#...#.#",
        ".###..#",
        "......#",
        ".#.....",
        ".#.....",
        ".######",
    ],
    "노": [
        ".#.....",
        ".#.....",
        ".#.....",
        ".#####.",
        "...#...",
        "...#...",
        "#######",
        ".......",
    ],
    "래": [
        "###.#.#",
        "..#.#.#",
        "###.#.#",
        "#...###",
        "###.#.#",
        "....#.#",
        "....#.#",
        "....#.#",
    ],
    "방": [
        "#..#.#.",
        "####.#.",
        "#..#.##",
        "####.#.",
        ".......",
        ".#####.",
        ".#...#.",
        ".#####.",
    ],
    "2": [
        ".####..",
        "#....#.",
        ".....#.",
        "...##..",
        ".##....",
        "#......",
        "######.",
        ".......",
    ],
    "4": [
        "....#..",
        "...##..",
        "..#.#..",
        ".#..#..",
        "######.",
        "....#..",
        "....#..",
        ".......",
    ],
    "시": [
        "..#...#",
        "..#...#",
        ".#.#..#",
        ".#.#..#",
        "#...#.#",
        "#...#.#",
        "......#",
        "......#",
    ],
    "P": [
        "#####..",
        "##..##.",
        "##..##.",
        "#####..",
        "##.....",
        "##.....",
        "##.....",
        ".......",
    ],
    "C": [
        ".#####.",
        "##...##",
        "##.....",
        "##.....",
        "##.....",
        "##...##",
        ".#####.",
        ".......",
    ],
    "카": [
        "####.#.",
        "...#.#.",
        "####.##",
        "...#.#.",
        "...#.#.",
        ".....#.",
        ".....#.",
        ".......",
    ],
    "페": [
        "####..#.#",
        ".#.#..#.#",
        ".#.#.##.#",
        ".#.#..#.#",
        "####..#.#",
        "......#.#",
        "......#.#",
        ".........",
    ],
    "수": [
        "...#...",
        "..#.#..",
        ".#...#.",
        ".......",
        "#######",
        "...#...",
        "...#...",
        "...#...",
    ],
    "학": [
        "..##..#.",
        "#####.#.",
        ".###..##",
        "#...#.#.",
        ".###..#.",
        ".#####..",
        ".....#..",
        ".....#..",
    ],
    "과": [
        "#####.#.",
        "....#.#.",
        "....#.#.",
        "..#...##",
        "#####.#.",
        "......#.",
        "......#.",
        "......#.",
    ],
    "원": [
        ".###..#.",
        "#...#.#.",
        ".###..#.",
        "#####.#.",
        "..#..##.",
        ".#....#.",
        ".#......",
        ".######.",
    ],
    "영": [
        ".##...#.",
        "#..#.##.",
        "#..#..#.",
        ".##..##.",
        "......#.",
        ".#####..",
        ".#...#..",
        ".#####..",
    ],
    "어": [
        ".##...#",
        "#..#..#",
        "#..#.##",
        "#..#..#",
        ".##...#",
        "......#",
        "......#",
        "......#",
    ],
    "스": [
        "...#...",
        "..#.#..",
        ".#...#.",
        "#.....#",
        ".......",
        "#######",
        ".......",
        ".......",
    ],
    "터": [
        "####..#",
        "#.....#",
        "####.##",
        "#.....#",
        "####..#",
        "......#",
        "......#",
        "......#",
    ],
    "디": [
        "####..#",
        "#.....#",
        "#.....#",
        "#.....#",
        "####..#",
        "......#",
        "......#",
        "......#",
    ],
    "·": [
        "..",
        "..",
        "..",
        "##",
        "##",
        "..",
        "..",
        "..",
    ],
    " ": [
        "..",
        "..",
        "..",
        "..",
        "..",
        "..",
        "..",
        "..",
    ],
}

# Compact 4x5 mini Hangul for vertical projecting side signboards
MINI_4X5: dict[str, list[str]] = {
    "코": ["###.", "..#.", "###.", ".#..", "####"],
    "노": ["#...", "#...", "###.", ".#..", "####"],
    "P": ["###.", "#..#", "###.", "#...", "#..."],
    "C": [".###", "#...", "#...", "#...", ".###"],
    "카": ["##.#", ".#.#", "##.#", "...#", "...#"],
    "페": ["##.#", "##.#", ".###", "##.#", "...#"],
    "수": [".#..", "#.#.", "####", ".#..", ".#.."],
    "학": [".##.", "####", ".##.", "###.", "..#."],
    "영": [".#.#", "#.##", ".#.#", ".##.", ".##."],
    "어": [".#.#", "#.##", "#..#", ".#.#", "...#"],
    "독": ["###.", "#...", "###.", "####", ".##."],
    "서": [".#.#", "#.##", "#..#", "...#", "...#"],
    "문": ["###.", "#.#.", "####", ".#..", ".###"],
    "구": ["###.", "..#.", "####", ".#..", ".#.."],
}


def draw_text_8(
    cv: Canvas,
    x: int,
    y: int,
    text: str,
    fg: tuple[int, int, int, int],
    shadow: tuple[int, int, int, int] | None = None,
    gap: int = 1,
) -> int:
    cx = x
    for ch in text:
        rows = GLYPHS_8[ch]
        w = cv.bitmap(cx, y, rows, fg, shadow=shadow)
        cx += w + gap
    return cx - gap


def draw_ac_unit(cv: Canvas, x: int, y: int) -> None:
    """Draw a 11x11 3/4 rooftop outdoor AC condenser unit with shadow."""
    # Drop shadow onto rooftop
    cv.rect(x + 2, y + 3, x + 12, y + 11, P["midori"][0])
    # Housing contour & 3/4 top lid
    cv.box(x, y, x + 10, y + 10, P["steel"][1], P["coolwhite"][4])
    cv.rect(x + 1, y + 1, x + 9, y + 2, P["white"][6])
    cv.hline(x + 1, x + 9, y + 3, P["coolwhite"][2])
    # Right side depth edge
    cv.vline(x + 10, y + 1, y + 9, P["steel"][2])
    cv.vline(x + 9, y + 3, y + 9, P["coolwhite"][3])
    # Circular fan grille (x+1..x+6, y+4..y+9)
    cv.rect(x + 2, y + 4, x + 5, y + 9, P["kuro"][1])
    cv.rect(x + 1, y + 5, x + 6, y + 8, P["kuro"][1])
    cv.dot(x + 2, y + 5, P["steel"][3])
    cv.dot(x + 5, y + 5, P["steel"][3])
    cv.dot(x + 3, y + 6, P["steel"][4])
    cv.dot(x + 4, y + 7, P["steel"][4])
    cv.dot(x + 2, y + 8, P["steel"][3])
    cv.dot(x + 5, y + 8, P["steel"][3])
    # Right vents + logo badge
    cv.dot(x + 8, y + 4, P["red"][3])
    cv.dot(x + 7, y + 4, P["blue"][3])
    for vy in (6, 8):
        cv.hline(x + 7, x + 8, y + vy, P["steel"][2])
    # Rubber feet
    cv.hline(x + 1, x + 2, y + 10, P["kuro"][0])
    cv.hline(x + 8, x + 9, y + 10, P["kuro"][0])


def draw_double_glass_doors(
    cv: Canvas,
    frame_top_col: tuple[int, int, int, int],
    mat_col: tuple[int, int, int, int],
    accent_led: tuple[int, int, int, int],
) -> None:
    """Draw central ground-floor double glass doors at x=32..47, y=108..127 (flush to y=127)."""
    # Outer architectural portal surrounding x=30..49, y=104..127
    cv.rect(30, 104, 49, 127, P["steel"][1])
    cv.rect(31, 105, 48, 126, P["steel"][3])
    # Overhead transom & LED welcome strip (y=105..107)
    cv.hline(31, 48, 105, frame_top_col)
    cv.hline(33, 46, 106, accent_led)
    cv.hline(31, 48, 107, P["steel"][2])

    # Exact double glass doors at x=32..47, y=108..127
    # Outer aluminum door frame & central meeting stiles (x=39, 40)
    cv.rect(32, 108, 47, 127, P["steel"][4])
    cv.vline(32, 108, 126, P["steel"][2])
    cv.vline(47, 108, 126, P["steel"][2])
    cv.vline(39, 108, 125, P["steel"][2])
    cv.vline(40, 108, 125, P["steel"][4])

    # Left glass leaf (x=33..38, y=109..123) & right glass leaf (x=41..46, y=109..123)
    for gx0, gx1 in ((33, 38), (41, 46)):
        cv.rect(gx0, 109, gx1, 123, P["glass"][1])
        # Interior lobby warm ceiling glow visible at top of glass
        cv.hline(gx0, gx1, 109, P["glass"][3])
        cv.hline(gx0 + 1, gx1 - 1, 110, P["cream"][5])
        # Deeper glass gradient toward bottom
        cv.rect(gx0, 117, gx1, 123, P["glass"][0])
        cv.rect(gx0 + 1, 113, gx1 - 1, 118, P["glass"][2])
        # Crisp diagonal glass sheen
        for d in range(5):
            cv.dot(gx0 + d, 115 - d, P["glass"][5])
            cv.dot(gx0 + d, 116 - d, P["glass"][4])
        for d in range(3):
            cv.dot(gx0 + 2 + d, 120 - d, P["glass"][4])

    # Horizontal push-bar / decal band + vertical stainless pull handles
    cv.hline(33, 38, 117, P["glass"][3])
    cv.hline(41, 46, 117, P["glass"][3])
    cv.vline(37, 115, 119, P["white"][6])
    cv.vline(42, 115, 119, P["white"][6])

    # Brushed steel kickplates (y=124..125)
    cv.rect(33, 124, 38, 125, P["steel"][4])
    cv.rect(41, 124, 46, 125, P["steel"][3])
    cv.hline(32, 47, 125, P["steel"][2])

    # Flush sidewalk entrance threshold & welcome mat at x=32..47, y=126..127
    cv.rect(32, 126, 47, 127, P["concrete"][5])
    cv.hline(32, 47, 127, P["concrete"][3])
    cv.rect(35, 126, 44, 126, mat_col)


# ==============================================================================
# 1. mc-bld-kr-pcnorae.png (80x128)
# ==============================================================================
def gen_bld_pcnorae() -> Canvas:
    cv = Canvas(80, 128)

    # --- 3/4 KOREAN GREEN URETHANE FLAT ROOFTOP (y=1..26, organic stepped x=2..77) ---
    # Main parapet wall footprint x=3..71, coping overhang x=2..72
    # Rear parapet wall (y=6..9)
    cv.rect(3, 6, 71, 6, P["concrete"][5])
    cv.hline(3, 71, 5, P["concrete"][1])
    cv.rect(5, 7, 69, 9, P["concrete"][2])
    cv.hline(5, 69, 9, P["concrete"][0])

    # Green urethane waterproof floor (x=6..68, y=10..23)
    cv.rect(6, 10, 68, 23, P["foliage"][3])
    cv.rect(6, 10, 68, 12, P["midori"][2])
    cv.rect(6, 21, 68, 23, P["foliage"][4])
    # Expansion joint grid lines on urethane floor
    for gx in (20, 35, 50, 63):
        cv.vline(gx, 10, 23, P["midori"][1])
    for gy in (14, 19):
        cv.hline(6, 68, gy, P["midori"][1])
    # Corner rainwater drains
    cv.rect(7, 22, 8, 23, P["kuro"][1])
    cv.rect(66, 22, 67, 23, P["kuro"][1])

    # Left & right side parapet walls in 3/4 perspective (x=3..5 and x=69..71)
    for sx in (3, 69):
        cv.rect(sx, 6, sx + 2, 24, P["concrete"][4])
        cv.vline(sx, 6, 24, P["concrete"][1])
        cv.vline(sx + 1, 6, 23, P["concrete"][5])
        cv.vline(sx + 2, 7, 23, P["concrete"][2])

    # Rooftop Elevator Bulkhead / Stair Penthouse (x=8..25, y=1..18) -> stepped top edge!
    cv.rect(11, 8, 28, 19, P["midori"][0])  # cast shadow on urethane
    cv.box(8, 1, 25, 5, P["concrete"][1], P["concrete"][5])  # 3/4 roof slab of bulkhead
    cv.hline(9, 24, 2, P["concrete"][6])
    cv.hline(8, 25, 5, P["concrete"][2])
    cv.box(9, 6, 24, 18, P["concrete"][1], P["concrete"][3])
    cv.vline(10, 6, 17, P["concrete"][4])
    # Rooftop steel access door on bulkhead + indicator lamp
    cv.box(14, 9, 20, 18, P["steel"][0], P["steel"][2])
    cv.vline(15, 10, 17, P["steel"][3])
    cv.dot(19, 13, P["white"][5])
    cv.dot(17, 7, P["orange"][4])
    # Small neon antenna rod on left of bulkhead (x=11, y=0..1 -> stepped!)
    cv.vline(11, 1, 2, P["steel"][2])

    # Twin Outdoor AC Condenser Units (x=29..39 and x=42..52, y=10..20)
    # Copper refrigerant pipe along rear parapet
    cv.hline(33, 55, 8, P["cream"][5])
    cv.hline(33, 55, 9, P["orange"][2])
    cv.rect(54, 7, 57, 10, P["steel"][3])
    draw_ac_unit(cv, 29, 10)
    draw_ac_unit(cv, 42, 10)

    # Tall Galvanized Kitchen/Ventilation Exhaust Stack on right-rear (x=58..65, y=2..19)
    cv.rect(61, 12, 68, 20, P["midori"][0])  # cast shadow
    cv.hline(58, 65, 2, P["steel"][4])
    cv.hline(57, 66, 3, P["steel"][5])
    cv.hline(58, 65, 4, P["steel"][1])
    for sy in range(5, 19):
        cv.dot(59, sy, P["steel"][1])
        cv.dot(60, sy, P["steel"][4])
        cv.dot(61, sy, P["steel"][6])
        cv.dot(62, sy, P["steel"][4])
        cv.dot(63, sy, P["steel"][2])
        cv.dot(64, sy, P["steel"][0])
    for fl_y in (8, 12, 16):
        cv.hline(58, 65, fl_y, P["steel"][5])
        cv.hline(58, 65, fl_y + 1, P["steel"][1])

    # Front parapet coping & cornice (y=24..26, x=2..72)
    cv.hline(2, 72, 24, P["concrete"][6])
    cv.hline(2, 72, 25, P["concrete"][3])
    cv.hline(3, 71, 26, P["kuro"][0])
    for jx in (16, 31, 46, 60):
        cv.vline(jx, 24, 25, P["concrete"][2])

    # --- DARK SLATE MULTI-SANGGA FACADE BODY (x=3..71, y=27..127) ---
    cv.rect(3, 27, 71, 127, P["kuro"][2])
    # Subtle ashlar panel lines
    for fy in range(30, 104, 6):
        cv.hline(4, 70, fy, P["kuro"][1])
    # Left & right structural pilasters
    cv.rect(3, 27, 5, 127, P["kuro"][3])
    cv.vline(3, 27, 127, P["kuro"][0])
    cv.rect(68, 27, 71, 127, P["kuro"][1])
    cv.vline(71, 27, 127, P["kuro"][0])
    # Vertical steel drainpipe along right pilaster (x=69..70)
    for py in range(27, 126):
        cv.dot(69, py, P["steel"][4])
        cv.dot(70, py, P["steel"][2])
    for band_y in (36, 52, 68, 84, 100, 116):
        cv.hline(68, 70, band_y, P["steel"][5])

    # --- 4F: COIN KARAOKE ("코인노래방", y=28..50) ---
    # 3 Neon-lit Karaoke Booth Windows (x=7..24, 27..45, 48..66, y=28..38)
    for idx, (wx0, wx1) in enumerate(((7, 24), (27, 45), (48, 66))):
        cv.box(wx0, 28, wx1, 38, P["steel"][3], P["ink"][0])
        cv.box(wx0 + 1, 29, wx1 - 1, 37, P["kuro"][0], P["ink"][1])
        # Neon ceiling tube inside booth (magenta/purple/pink)
        cv.hline(wx0 + 2, wx1 - 2, 30, P["pink"][4] if idx != 1 else P["pink"][5])
        cv.hline(wx0 + 3, wx1 - 3, 31, P["ink"][2])
        # Partitioned coin-karaoke booths inside window
        mid = (wx0 + wx1) // 2
        cv.vline(mid, 30, 36, P["kuro"][2])
        # Left booth lyric monitor + glowing mic stand
        cv.rect(wx0 + 3, 32, mid - 2, 34, P["blue"][4])
        cv.dot(wx0 + 4, 33, P["white"][6])
        cv.rect(wx0 + 3, 35, mid - 2, 36, P["pink"][2])
        # Right booth warm/magenta karaoke glow + disco sparkle
        cv.rect(mid + 2, 32, wx1 - 3, 34, P["pink"][3])
        cv.dot(mid + 3, 33, P["yellow"][5])
        cv.rect(mid + 2, 35, wx1 - 3, 36, P["red"][2])
        # Window sill
        cv.hline(wx0, wx1, 38, P["steel"][4])

    # 4F Horizontal Signboard: "코인노래방" (x=5..67, y=40..50)
    cv.box(5, 40, 67, 50, P["pink"][4], P["ink"][0])
    cv.hline(6, 66, 41, P["pink"][5])
    cv.hline(6, 66, 49, P["pink"][2])
    cv.rect(6, 42, 66, 48, P["ink"][1])
    # Microphone neon icon (x=8..14, y=42..48)
    cv.rect(10, 42, 12, 44, P["yellow"][5])
    cv.hline(9, 13, 43, P["yellow"][4])
    cv.vline(11, 45, 47, P["pink"][4])
    cv.hline(9, 13, 48, P["pink"][3])
    cv.dot(8, 42, P["pink"][5])
    cv.dot(14, 44, P["teal"][5])
    # Crisp Hangul "코인노래방"
    draw_text_8(cv, 17, 41, "코인노래방", P["white"][6], shadow=P["pink"][2], gap=1)
    # Musical eighth-note neon accent on right (x=61..65)
    cv.vline(63, 42, 46, P["yellow"][5])
    cv.hline(63, 65, 42, P["yellow"][5])
    cv.vline(65, 42, 45, P["yellow"][4])
    cv.rect(61, 46, 63, 47, P["pink"][4])
    cv.hline(4, 68, 51, P["kuro"][0])  # floor slab shadow

    # --- 3F: 24H PC BANG ("24시 PC방", y=52..76) ---
    # 3 Darkened Gaming Window Bays with RGB ceiling strips & dual monitors
    for wx0, wx1 in ((7, 24), (27, 45), (48, 66)):
        cv.box(wx0, 53, wx1, 63, P["steel"][3], P["navy"][0])
        cv.box(wx0 + 1, 54, wx1 - 1, 62, P["kuro"][0], P["glass"][0])
        # RGB LED strip across top of darkened gaming room (cyan + crimson)
        mid = (wx0 + wx1) // 2
        cv.hline(wx0 + 2, mid, 55, P["teal"][5])
        cv.hline(mid + 1, wx1 - 2, 55, P["red"][4])
        # Glowing widescreen curved gaming monitors + RGB keyboards
        for mx in (wx0 + 3, mid + 1):
            if mx + 4 <= wx1 - 2:
                cv.rect(mx, 57, mx + 4, 59, P["teal"][4])
                cv.rect(mx + 1, 57, mx + 3, 58, P["blue"][5])
                cv.dot(mx + 2, 58, P["white"][6])
                cv.dot(mx + 2, 60, P["steel"][2])
                cv.hline(mx + 1, mx + 3, 61, P["pink"][4] if mx % 2 == 0 else P["green"][4])
        # Glass reflection streak
        cv.dot(wx1 - 3, 56, P["glass"][4])
        cv.dot(wx1 - 2, 57, P["glass"][3])
        cv.hline(wx0, wx1, 63, P["steel"][4])

    # 3F Horizontal Signboard: "24시 PC방" (x=5..67, y=65..75)
    cv.box(5, 65, 67, 75, P["teal"][4], P["navy"][0])
    cv.hline(6, 46, 65, P["teal"][5])
    cv.hline(47, 66, 65, P["red"][4])
    cv.hline(47, 66, 75, P["red"][3])
    cv.rect(6, 66, 66, 74, P["navy"][1])
    cv.rect(6, 70, 66, 74, P["navy"][0])
    # "24" in glowing yellow/amber, "시 PC방" in crisp white
    nx = draw_text_8(cv, 8, 66, "24", P["yellow"][5], shadow=P["red"][1], gap=1)
    nx = draw_text_8(cv, nx + 1, 66, "시", P["teal"][5], shadow=P["navy"][0], gap=1)
    nx = draw_text_8(cv, nx + 3, 66, "PC방", P["white"][6], shadow=P["teal"][1], gap=1)
    # RGB gaming chevron >> on right (x=60..65)
    for d in range(3):
        cv.dot(60 + d, 68 + d, P["teal"][5])
        cv.dot(60 + d, 72 - d, P["teal"][4])
        cv.dot(63 + d, 68 + d, P["red"][4])
        cv.dot(63 + d, 72 - d, P["pink"][4])
    cv.hline(4, 68, 76, P["kuro"][0])

    # --- 2F: WARM ROASTERY CAFE TERRACE ("카페", y=77..102) ---
    # Warm wood-mullioned terrace windows (x=7..66, y=78..90)
    cv.box(7, 78, 66, 90, P["cedar"][3], P["wood"][1])
    for wx0, wx1 in ((8, 25), (27, 45), (47, 65)):
        cv.rect(wx0, 79, wx1, 88, P["wood"][2])
        cv.rect(wx0 + 1, 79, wx1 - 1, 87, P["cream"][4])
        cv.rect(wx0 + 1, 84, wx1 - 1, 87, P["cedar"][4])
        # Warm pendant cafe lamps hanging from ceiling
        for lx in (wx0 + 4, wx1 - 4):
            cv.vline(lx, 79, 80, P["wood"][1])
            cv.hline(lx - 1, lx + 1, 81, P["orange"][4])
            cv.dot(lx, 82, P["yellow"][5])
        # Indoor cafe greenery & customer silhouettes
        cv.rect(wx0 + 2, 85, wx0 + 4, 87, P["foliage"][4])
        cv.dot(wx0 + 3, 84, P["foliage"][5])
        cv.rect(wx1 - 5, 85, wx1 - 3, 87, P["wood"][1])
    # Wrought-iron 2F terrace railing & flower-boxes along y=87..90
    cv.hline(7, 66, 87, P["kuro"][0])
    for rx in range(8, 66, 3):
        cv.vline(rx, 87, 90, P["kuro"][1])
    cv.hline(6, 67, 90, P["cedar"][4])
    for fx in (12, 34, 54):
        cv.rect(fx, 88, fx + 5, 89, P["foliage"][4])
        cv.dot(fx + 1, 88, P["red"][4])
        cv.dot(fx + 4, 88, P["yellow"][5])

    # 2F Horizontal Signboard: Warm Espresso & Cream Cafe Sign (x=5..67, y=92..101)
    cv.box(5, 92, 67, 101, P["cedar"][4], P["darkwood"][1])
    cv.rect(6, 93, 66, 100, P["wood"][2])
    cv.hline(6, 66, 93, P["cedar"][5])
    # Steaming coffee cup emblem (x=10..17, y=94..99)
    cv.dot(12, 94, P["cream"][5])
    cv.dot(14, 94, P["cream"][4])
    cv.rect(11, 95, 15, 98, P["cream"][6])
    cv.rect(12, 96, 14, 97, P["wood"][3])
    cv.dot(16, 96, P["cream"][5])
    cv.hline(10, 16, 99, P["cedar"][5])
    # Crisp Hangul "카페" + warm decorative coffee-roastery bars
    cx_end = draw_text_8(cv, 21, 93, "카페", P["cream"][6], shadow=P["darkwood"][0], gap=2)
    # Mini English "CAFE" pixel badge on right (x=43..62, y=95..99)
    cv.rect(43, 95, 63, 99, P["darkwood"][1])
    cv.hline(44, 62, 96, P["yellow"][4])
    cv.hline(44, 58, 98, P["cedar"][5])
    cv.dot(61, 98, P["orange"][4])
    _ = cx_end
    # Warm downlights above 1F
    cv.hline(4, 68, 102, P["kuro"][0])
    for slx in (16, 39, 58):
        cv.hline(slx - 1, slx + 1, 103, P["yellow"][5])

    # --- VERTICAL PROJECTING SIDE SIGNBOARDS ("돌출간판", x=71..77) ---
    # 1) 4F Pink Coin-Noraebang vertical sign (x=72..77, y=29..48)
    cv.hline(71, 72, 32, P["steel"][2])
    cv.hline(71, 72, 45, P["steel"][2])
    cv.box(72, 29, 77, 48, P["pink"][3], P["ink"][1])
    cv.vline(73, 30, 47, P["pink"][1])
    cv.bitmap(73, 31, MINI_4X5["코"], P["white"][6])
    cv.bitmap(73, 38, MINI_4X5["노"], P["yellow"][5])
    cv.hline(73, 76, 45, P["pink"][4])

    # 2) 3F Cyan/Blue PC Bang vertical sign (x=72..77, y=52..72)
    cv.hline(71, 72, 55, P["steel"][2])
    cv.hline(71, 72, 69, P["steel"][2])
    cv.box(72, 52, 77, 72, P["teal"][4], P["navy"][1])
    cv.bitmap(73, 54, MINI_4X5["P"], P["white"][6])
    cv.bitmap(73, 61, MINI_4X5["C"], P["teal"][5])
    cv.hline(73, 76, 69, P["red"][4])

    # 3) 2F Warm Amber Cafe vertical sign (x=72..77, y=76..95)
    cv.hline(71, 72, 79, P["steel"][2])
    cv.hline(71, 72, 92, P["steel"][2])
    cv.box(72, 76, 77, 95, P["cedar"][4], P["wood"][2])
    cv.bitmap(73, 78, MINI_4X5["카"], P["cream"][6])
    cv.bitmap(73, 85, MINI_4X5["페"], P["yellow"][5])
    cv.hline(73, 76, 92, P["orange"][4])

    # --- 1F GROUND FLOOR: CAFE TAKEOUT, LOBBY ENTRANCE & DIRECTORY (y=104..127) ---
    cv.rect(4, 104, 70, 127, P["pavement"][1])
    cv.rect(4, 122, 70, 126, P["pavement"][0])
    cv.hline(3, 71, 126, P["pavement"][3])
    cv.hline(3, 71, 127, P["pavement"][1])

    # Left 1F Bay (x=6..28): Takeout Coffee Window & Pastry Showcase
    # Striped espresso-and-cream mini canopy (x=6..28, y=104..107)
    for ax in range(6, 29):
        c_top = P["cedar"][4] if (ax // 3) % 2 == 0 else P["cream"][5]
        c_bot = P["wood"][3] if (ax // 3) % 2 == 0 else P["cream"][3]
        cv.rect(ax, 104, ax, 106, c_top)
        cv.dot(ax, 107, c_bot)
    cv.box(7, 108, 27, 121, P["cedar"][3], P["wood"][1])
    cv.rect(8, 109, 26, 119, P["cream"][4])
    cv.rect(8, 115, 26, 119, P["wood"][3])
    # Espresso machine & pastry cakes in window
    cv.rect(10, 111, 14, 115, P["steel"][4])
    cv.dot(11, 112, P["red"][4])
    cv.rect(17, 112, 24, 115, P["glass"][5])
    cv.hline(18, 23, 114, P["orange"][4])
    cv.dot(19, 113, P["red"][4])
    cv.dot(22, 113, P["yellow"][5])
    cv.hline(6, 28, 120, P["cedar"][5])  # takeout counter ledge
    # Small illuminated sidewalk stand on far left (x=6..11, y=117..126)
    cv.box(6, 117, 11, 125, P["steel"][3], P["orange"][4])
    cv.hline(7, 10, 119, P["white"][6])
    cv.rect(7, 121, 10, 124, P["blue"][3])
    cv.hline(5, 12, 126, P["steel"][4])

    # Central Entrance Double Glass Doors (x=32..47, y=108..127, flush to y=127!)
    draw_double_glass_doors(
        cv,
        frame_top_col=P["steel"][5],
        mat_col=P["teal"][2],
        accent_led=P["teal"][5],
    )

    # Right 1F Bay (x=51..68): Multi-Floor Illuminated Directory + Drink Vending Alcove + Shrub
    # Illuminated Tenant Directory Board (x=51..58, y=107..120)
    cv.box(51, 107, 58, 120, P["steel"][4], P["kuro"][1])
    cv.hline(52, 57, 109, P["pink"][4])    # 4F Karaoke
    cv.hline(52, 57, 112, P["teal"][4])    # 3F PC Bang
    cv.hline(52, 57, 115, P["yellow"][4])  # 2F Cafe
    cv.hline(52, 57, 118, P["white"][5])   # 1F Lobby

    # Glowing Smart Vending / ATM Alcove (x=60..67, y=107..125)
    cv.box(60, 107, 67, 125, P["steel"][2], P["blue"][2])
    cv.rect(61, 109, 66, 115, P["coolwhite"][5])
    cv.hline(62, 65, 111, P["blue"][4])
    cv.hline(62, 65, 113, P["orange"][4])
    cv.rect(61, 117, 66, 120, P["kuro"][1])
    cv.dot(65, 118, P["green"][4])

    # Potted evergreen shrub at right corner (x=62..69, y=119..126)
    cv.rect(63, 123, 68, 126, P["brick"][4])
    cv.hline(62, 69, 122, P["brick"][5])
    cv.rect(63, 119, 68, 121, P["foliage"][3])
    cv.rect(64, 118, 67, 120, P["foliage"][5])
    cv.dot(65, 118, P["foliage"][6])

    return cv


# ==============================================================================
# 2. mc-bld-kr-hagwon.png (80x128)
# ==============================================================================
def gen_bld_hagwon() -> Canvas:
    cv = Canvas(80, 128)

    # --- 3/4 CLEAN CONCRETE ROOFTOP WITH YELLOW WATER TANK & BENCH (y=1..26) ---
    # Rear parapet wall (x=3..71, y=6..9)
    cv.rect(3, 6, 71, 6, P["stone"][6])
    cv.hline(3, 71, 5, P["stone"][2])
    cv.rect(5, 7, 69, 9, P["stone"][3])
    cv.hline(5, 69, 9, P["concrete"][1])

    # Clean light concrete rooftop slab (x=6..68, y=10..23)
    cv.rect(6, 10, 68, 23, P["concrete"][4])
    cv.rect(6, 10, 68, 12, P["concrete"][3])
    cv.rect(6, 21, 68, 23, P["concrete"][5])
    for gx in (21, 36, 51):
        cv.vline(gx, 10, 23, P["concrete"][2])
    for gy in (14, 19):
        cv.hline(6, 68, gy, P["concrete"][3])
    cv.rect(7, 22, 8, 23, P["pavement"][1])
    cv.rect(66, 22, 67, 23, P["pavement"][1])

    # Side parapet walls (x=3..5 and x=69..71)
    for sx in (3, 69):
        cv.rect(sx, 6, sx + 2, 24, P["stone"][5])
        cv.vline(sx, 6, 24, P["stone"][1])
        cv.vline(sx + 1, 6, 23, P["stone"][6])
        cv.vline(sx + 2, 7, 23, P["stone"][3])

    # Iconic Korean Yellow Cylindrical Rooftop Water Tank (x=8..22, y=1..20) -> organic stepped top!
    cv.rect(11, 13, 25, 21, P["concrete"][1])  # shadow on concrete slab
    # Top manhole cap (y=1..2) & 3/4 dome top (y=3..5)
    cv.hline(13, 17, 1, P["yellow"][2])
    cv.hline(12, 18, 2, P["yellow"][4])
    cv.hline(10, 20, 3, P["yellow"][5])
    cv.hline(9, 21, 4, P["yellow"][5])
    # Cylindrical tank body (x=9..21, y=5..15)
    for ty in range(5, 16):
        for tx in range(9, 22):
            if tx in (9, 21):
                c = P["yellow"][1]
            elif tx in (10, 11):
                c = P["yellow"][4]
            elif tx in (12, 13, 14):
                c = P["yellow"][5]
            elif tx in (15, 16, 17):
                c = P["yellow"][4]
            elif tx in (18, 19):
                c = P["yellow"][3]
            else:
                c = P["yellow"][2]
            cv.dot(tx, ty, c)
    # Reinforcement ribs & blue water-level sight tube
    for rib_y in (7, 10, 13):
        cv.hline(10, 20, rib_y, P["orange"][3])
    cv.vline(18, 6, 14, P["blue"][3])
    cv.dot(18, 9, P["red"][4])
    cv.hline(10, 20, 16, P["yellow"][2])
    # Steel support frame legs (y=17..20)
    for lx in (10, 13, 17, 20):
        cv.vline(lx, 17, 20, P["steel"][1])
        cv.dot(lx + 1, 17, P["steel"][3])
    cv.hline(10, 20, 18, P["steel"][2])

    # Compact AC unit next to rear parapet (x=26..35, y=8..15)
    cv.rect(28, 10, 37, 16, P["concrete"][2])
    cv.box(26, 8, 35, 15, P["steel"][2], P["coolwhite"][5])
    cv.rect(28, 10, 31, 13, P["kuro"][2])
    cv.dot(29, 11, P["steel"][4])
    cv.dot(33, 10, P["blue"][4])

    # Rooftop Wooden Break Bench + Potted Bush (x=28..46, y=16..22)
    cv.rect(29, 20, 42, 22, P["concrete"][2])
    cv.hline(28, 40, 16, P["cedar"][5])  # backrest top
    cv.hline(28, 40, 17, P["cedar"][3])
    cv.hline(28, 41, 19, P["cedar"][6])  # seat slats
    cv.hline(28, 41, 20, P["wood"][3])
    for blx in (29, 34, 39):
        cv.vline(blx, 21, 22, P["steel"][1])
    # Small rooftop shrub pot (x=43..47, y=16..22)
    cv.rect(43, 19, 47, 22, P["brick"][4])
    cv.rect(43, 16, 47, 18, P["foliage"][4])
    cv.hline(44, 46, 15, P["foliage"][5])

    # Right-rear Stairwell Penthouse (x=51..66, y=2..18) -> stepped skyline!
    cv.rect(54, 10, 68, 19, P["concrete"][2])
    cv.box(51, 2, 66, 6, P["tile"][1], P["tile"][5])
    cv.hline(52, 65, 3, P["tile"][6])
    cv.box(52, 6, 65, 18, P["stone"][2], P["stone"][5])
    cv.vline(53, 7, 17, P["stone"][6])
    cv.box(56, 9, 61, 18, P["tile"][1], P["tile"][3])
    cv.dot(60, 13, P["white"][6])

    # Front granite cornice & coping (y=24..26, x=2..72)
    cv.hline(2, 72, 24, P["stone"][6])
    cv.hline(2, 72, 25, P["stone"][4])
    cv.hline(3, 71, 26, P["stone"][1])
    for jx in (15, 30, 45, 60):
        cv.vline(jx, 24, 25, P["stone"][3])

    # --- GRANITE-CLAD 4-STORY FACADE (x=3..71, y=27..127, tile[2..6] / stone[2..5]) ---
    cv.rect(3, 27, 71, 127, P["stone"][5])
    # Subtle ashlar granite block courses
    for gy in range(30, 104, 5):
        cv.hline(4, 70, gy, P["stone"][4])
    # Pilasters & cool slate-tile spandrel accents
    cv.rect(3, 27, 6, 127, P["stone"][5])
    cv.vline(3, 27, 127, P["stone"][1])
    cv.vline(4, 27, 127, P["stone"][6])
    cv.rect(68, 27, 71, 127, P["stone"][3])
    cv.vline(71, 27, 127, P["stone"][1])
    # Cream rainwater downpipe along right pilaster (x=69)
    cv.vline(69, 27, 125, P["cream"][4])
    cv.vline(70, 27, 125, P["cream"][2])
    for by in (38, 56, 74, 92, 110):
        cv.hline(68, 70, by, P["steel"][3])

    # --- 4F: MATH & SCIENCE CRAM SCHOOL ("수학·과학 학원", y=28..51) ---
    # 3 Bright Study/Lecture Classroom Windows (x=7..25, 27..46, 48..66, y=28..39)
    for idx, (wx0, wx1) in enumerate(((7, 25), (27, 46), (48, 66))):
        cv.box(wx0, 28, wx1, 39, P["tile"][2], P["cream"][5])
        cv.hline(wx0 + 1, wx1 - 1, 29, P["white"][6])  # bright fluorescent ceiling tubes
        if idx < 2:
            # Green chalkboard with math geometry + teacher + student desks
            cv.rect(wx0 + 2, 31, wx1 - 6, 35, P["foliage"][2])
            cv.hline(wx0 + 2, wx1 - 6, 35, P["cedar"][4])
            # White chalk geometry triangle / equations
            cv.hline(wx0 + 4, wx0 + 7, 32, P["white"][6])
            cv.dot(wx0 + 10, 32, P["yellow"][5])
            cv.hline(wx0 + 9, wx0 + 11, 33, P["white"][6])
            # Teacher silhouette in navy
            cv.dot(wx1 - 4, 32, P["kuro"][1])
            cv.rect(wx1 - 5, 33, wx1 - 3, 36, P["navy"][2])
        else:
            # Science lab shelves & whiteboard
            cv.rect(wx0 + 2, 31, wx0 + 10, 35, P["blue"][3])
            cv.hline(wx0 + 4, wx0 + 8, 33, P["white"][6])
            cv.rect(wx1 - 6, 31, wx1 - 2, 36, P["cedar"][4])
            cv.dot(wx1 - 5, 32, P["teal"][4])
            cv.dot(wx1 - 3, 32, P["orange"][4])
        # Student heads & wooden desks along bottom of window
        for sx in range(wx0 + 3, wx1 - 4, 5):
            cv.dot(sx, 36, P["kuro"][1])
            cv.hline(sx - 1, sx + 1, 37, P["cedar"][4])
        cv.hline(wx0, wx1, 39, P["tile"][4])

    # 4F Horizontal Signboard: Crisp Navy/Blue "수학·과학 학원" (x=5..67, y=41..50)
    cv.box(5, 41, 67, 50, P["tile"][5], P["navy"][1])
    cv.rect(6, 42, 66, 49, P["navy"][2])
    cv.hline(6, 66, 42, P["blue"][3])
    cv.hline(6, 66, 49, P["navy"][0])
    draw_text_8(cv, 8, 42, "수학·과학 학원", P["white"][6], shadow=P["navy"][0], gap=1)
    cv.hline(4, 68, 51, P["stone"][2])

    # --- 3F: ENGLISH ACADEMY ("영어학원", y=52..76) ---
    # 3 Bright English Reading-Room Windows (y=53..64)
    for wx0, wx1 in ((7, 25), (27, 46), (48, 66)):
        cv.box(wx0, 53, wx1, 64, P["tile"][2], P["coolwhite"][5])
        cv.hline(wx0 + 1, wx1 - 1, 54, P["white"][6])
        # Cobalt whiteboard + colorful textbook bookcase
        cv.rect(wx0 + 2, 56, wx0 + 10, 59, P["blue"][3])
        cv.hline(wx0 + 3, wx0 + 8, 57, P["white"][6])
        cv.rect(wx1 - 6, 56, wx1 - 2, 61, P["cedar"][4])
        cv.dot(wx1 - 5, 57, P["red"][4])
        cv.dot(wx1 - 4, 57, P["yellow"][4])
        cv.dot(wx1 - 3, 57, P["blue"][4])
        cv.dot(wx1 - 5, 59, P["green"][3])
        cv.dot(wx1 - 3, 59, P["orange"][4])
        # Study desks + sky-blue window band
        for sx in range(wx0 + 3, wx1 - 6, 4):
            cv.dot(sx, 60, P["kuro"][2])
            cv.hline(sx - 1, sx + 1, 61, P["cedar"][5])
        cv.hline(wx0 + 1, wx1 - 1, 62, P["blue"][4])
        cv.hline(wx0, wx1, 64, P["tile"][4])

    # 3F Horizontal Signboard: Clean White & Blue English Hagwon Sign (x=5..67, y=66..75)
    cv.box(5, 66, 67, 75, P["blue"][3], P["white"][6])
    cv.hline(6, 66, 74, P["coolwhite"][3])
    # Royal-blue crest badge on left (x=8..16, y=68..73)
    cv.rect(8, 68, 16, 73, P["blue"][3])
    cv.hline(10, 14, 69, P["yellow"][5])
    cv.hline(9, 15, 71, P["white"][6])
    end_eng = draw_text_8(cv, 20, 67, "영어학원", P["navy"][1], shadow=P["coolwhite"][3], gap=1)
    # Neat English sub-stripe on right
    cv.rect(end_eng + 3, 68, 64, 70, P["blue"][4])
    cv.rect(end_eng + 3, 72, 61, 73, P["red"][3])
    cv.hline(4, 68, 76, P["stone"][2])

    # --- 2F: PREMIUM STUDY CAFE ("스터디카페", y=77..102) ---
    # Warm-lit quiet study-carrel lounge windows (y=78..90)
    for wx0, wx1 in ((7, 25), (27, 46), (48, 66)):
        cv.box(wx0, 78, wx1, 90, P["tile"][1], P["cream"][5])
        cv.rect(wx0 + 1, 79, wx1 - 1, 88, P["cream"][4])
        # Warm individual study-desk pendant lamps & wooden carrel partitions
        for cx_pos in range(wx0 + 3, wx1 - 3, 5):
            cv.dot(cx_pos + 1, 80, P["orange"][4])
            cv.dot(cx_pos + 1, 81, P["yellow"][5])
            cv.vline(cx_pos, 83, 88, P["cedar"][3])
            cv.rect(cx_pos + 1, 85, cx_pos + 3, 88, P["cedar"][5])
        # Indoor potted study plant on window right
        cv.rect(wx1 - 4, 85, wx1 - 2, 88, P["foliage"][4])
        cv.dot(wx1 - 3, 84, P["foliage"][5])
        cv.hline(wx0, wx1, 89, P["tile"][3])
        cv.hline(wx0, wx1, 90, P["stone"][3])

    # 2F Horizontal Signboard: Warm Slate & Gold "스터디카페" (x=5..67, y=92..101)
    cv.box(5, 92, 67, 101, P["yellow"][3], P["cha"][1])
    cv.rect(6, 93, 66, 100, P["kuro"][1])
    cv.hline(6, 66, 93, P["yellow"][4])
    # Open book + warm desk lamp icon (x=9..17, y=94..99)
    cv.hline(11, 15, 94, P["yellow"][5])
    cv.dot(13, 95, P["orange"][4])
    cv.rect(10, 97, 12, 99, P["cream"][6])
    cv.rect(14, 97, 16, 99, P["cream"][5])
    cv.vline(13, 97, 99, P["yellow"][3])
    draw_text_8(cv, 20, 93, "스터디카페", P["cream"][6], shadow=P["cha"][0], gap=1)
    cv.rect(62, 95, 64, 98, P["yellow"][4])
    cv.hline(4, 68, 102, P["stone"][1])

    # --- VERTICAL PILLAR DIRECTORY ("돌출 학원안내", x=71..77, y=29..99) ---
    plaques = [
        (29, 45, P["navy"][2], P["tile"][5], "수", "학", P["white"][6]),
        (47, 63, P["blue"][3], P["white"][5], "영", "어", P["white"][6]),
        (65, 81, P["cha"][1], P["yellow"][4], "독", "서", P["cream"][6]),
        (83, 99, P["red"][3], P["cream"][5], "문", "구", P["white"][6]),
    ]
    for py0, py1, bg_c, brd_c, ch1, ch2, fg_c in plaques:
        cv.hline(71, 72, py0 + 2, P["steel"][2])
        cv.hline(71, 72, py1 - 2, P["steel"][2])
        cv.box(72, py0, 77, py1, brd_c, bg_c)
        cv.bitmap(73, py0 + 2, MINI_4X5[ch1], fg_c)
        cv.bitmap(73, py0 + 9, MINI_4X5[ch2], fg_c)

    # --- 1F GROUND FLOOR: STATIONERY, BAKERY & CENTRAL LOBBY DOORS (y=103..127) ---
    cv.rect(4, 103, 70, 127, P["tile"][2])
    cv.rect(4, 104, 70, 121, P["stone"][4])
    cv.rect(4, 122, 70, 125, P["tile"][1])
    cv.hline(3, 71, 126, P["stone"][5])
    cv.hline(3, 71, 127, P["stone"][3])

    # Left 1F Bay (x=6..28): Colorful Stationery & Art Supply Shop ("문구·팬시")
    # Cheerful yellow/orange awning (x=6..28, y=104..107)
    for ax in range(6, 29):
        c_t = P["yellow"][4] if (ax // 3) % 2 == 0 else P["orange"][4]
        cv.rect(ax, 104, ax, 106, c_t)
        cv.dot(ax, 107, P["orange"][2])
    cv.box(7, 108, 27, 121, P["tile"][2], P["cream"][5])
    cv.vline(17, 109, 120, P["tile"][3])
    # Notebooks, sketchbooks, art supplies & trophy inside left/right panes
    cv.rect(9, 110, 12, 114, P["blue"][4])
    cv.rect(13, 111, 15, 114, P["pink"][4])
    cv.rect(9, 116, 15, 119, P["yellow"][5])
    cv.hline(10, 14, 117, P["red"][4])
    cv.rect(19, 110, 22, 113, P["yellow"][4])
    cv.rect(19, 115, 25, 119, P["cedar"][4])
    cv.dot(20, 116, P["green"][4])
    cv.dot(22, 116, P["red"][4])
    cv.dot(24, 116, P["blue"][4])
    # Tidy boxwood planter in front of stationery base (x=7..18, y=120..126)
    cv.rect(7, 123, 18, 126, P["stone"][5])
    cv.hline(6, 19, 122, P["stone"][6])
    cv.rect(8, 119, 17, 121, P["foliage"][4])
    cv.hline(9, 16, 118, P["foliage"][5])

    # Central Lobby Entrance Double Glass Doors (x=32..47, y=108..127, flush to y=127!)
    draw_double_glass_doors(
        cv,
        frame_top_col=P["stone"][6],
        mat_col=P["navy"][2],
        accent_led=P["yellow"][5],
    )

    # Right 1F Bay (x=51..68): Warm Bakery Showcase + Multi-Floor Hagwon Directory Plaque
    # Warm cedar bakery awning (x=51..61, y=104..107)
    cv.rect(51, 104, 61, 106, P["cedar"][4])
    cv.hline(51, 61, 107, P["wood"][2])
    cv.box(51, 108, 61, 120, P["wood"][2], P["cream"][5])
    cv.hline(52, 60, 113, P["cedar"][4])
    cv.hline(52, 60, 117, P["cedar"][4])
    # Golden baked loaves & croissants on shelves
    for bx in (53, 56, 59):
        cv.rect(bx, 111, bx + 1, 112, P["orange"][4])
        cv.rect(bx, 115, bx + 1, 116, P["yellow"][4])

    # Wall-mounted Navy Hagwon Honor-Roll / Directory Plaque (x=63..68, y=108..120)
    cv.box(63, 108, 68, 120, P["tile"][5], P["navy"][1])
    cv.hline(64, 67, 110, P["yellow"][5])
    for ry in (112, 114, 116, 118):
        cv.dot(64, ry, P["blue"][4])
        cv.hline(65, 67, ry, P["white"][6])

    # Right boxwood shrub planter (x=52..62, y=120..126)
    cv.rect(52, 123, 62, 126, P["stone"][5])
    cv.hline(51, 63, 122, P["stone"][6])
    cv.rect(53, 119, 61, 121, P["foliage"][4])
    cv.hline(54, 60, 118, P["foliage"][5])

    return cv


# ==============================================================================
# 3. mc-prop-kr-pyeongsang.png (48x32)
# ==============================================================================
def gen_prop_pyeongsang() -> Canvas:
    cv = Canvas(48, 32)

    # --- Ground Contact Shadow under Pyeongsang & Planters ---
    cv.rect(3, 27, 34, 29, P["pavement"][0])
    cv.rect(35, 27, 46, 29, P["pavement"][0])

    # --- Rear Timber Legs peeking beneath platform (y=24..27) ---
    cv.rect(6, 24, 8, 27, P["wood"][1])
    cv.rect(29, 24, 31, 27, P["wood"][1])

    # --- Weathered Slatted Timber Pyeongsang Top Plane (x=2..34, y=10..22) ---
    # Soft outer wood contour (not a harsh black rectangle; stepped corners)
    cv.rect(3, 10, 33, 22, P["wood"][0])
    cv.rect(2, 11, 34, 22, P["wood"][0])

    # Perimeter timber frame rails
    cv.hline(3, 33, 11, P["cedar"][5])
    cv.vline(3, 11, 21, P["cedar"][4])
    cv.vline(33, 11, 21, P["wood"][3])

    # 5 Horizontal weathered timber slats (y=12..21) with 1px dark slat gaps
    slat_rows = [
        (12, P["cedar"][5], P["cedar"][4]),
        (14, P["cedar"][4], P["wood"][5]),
        (16, P["cedar"][5], P["cedar"][3]),
        (18, P["wood"][5], P["wood"][4]),
        (20, P["cedar"][4], P["wood"][4]),
    ]
    for sy, c_left, c_right in slat_rows:
        cv.hline(4, 20, sy, c_left)
        cv.hline(21, 32, sy, c_right)
        # Slat gap / weathered woodgrain below each plank
        cv.hline(4, 32, sy + 1, P["wood"][2] if sy < 20 else P["cedar"][5])
        if sy < 20:
            for gx in (9, 16, 24, 29):
                cv.dot(gx, sy + 1, P["wood"][1])
        # Tiny iron nail dots along left/middle/right joists
        for nx in (5, 18, 31):
            cv.dot(nx, sy, P["wood"][2])

    # Front apron rail & 3 sturdy front legs (y=22..29)
    cv.hline(3, 33, 22, P["cedar"][5])
    cv.hline(3, 33, 23, P["wood"][4])
    cv.hline(3, 33, 24, P["wood"][1])
    # Clear alley daylight under bench between legs (re-clear y=25..26 between legs, keep shadow at 28..29)
    for lx in range(3, 34):
        for ly in (25, 26):
            cv.im.putpixel((lx, ly), (0, 0, 0, 0))
    for lx0, lx1 in ((3, 6), (17, 19), (30, 33)):
        cv.rect(lx0, 24, lx1, 29, P["wood"][0])
        cv.rect(lx0 + 1, 24, lx1 - 1, 28, P["wood"][4])
        cv.vline(lx0 + 1, 24, 28, P["cedar"][4])
        cv.hline(lx0, lx1, 29, P["wood"][1])

    # --- Prop 1 on Pyeongsang: Rolled Woven Reed Mat ("돗자리", x=5..11, y=9..19) ---
    cv.rect(6, 11, 12, 20, P["wood"][1])  # shadow on planks
    cv.rect(5, 9, 10, 19, P["straw"][1])
    cv.rect(6, 9, 9, 18, P["straw"][4])
    cv.vline(7, 9, 18, P["straw"][5])
    # Spiral roll end at bottom (y=17..19)
    cv.rect(6, 17, 9, 18, P["straw"][2])
    cv.dot(7, 18, P["straw"][5])
    # Traditional red/blue woven edge binding bands
    cv.hline(5, 10, 11, P["red"][3])
    cv.hline(5, 10, 16, P["blue"][3])

    # --- Prop 2 on Pyeongsang: Red Round Tray with Sliced Watermelon ("수박 쟁반", x=16..28, y=11..19) ---
    cv.rect(17, 13, 29, 20, P["wood"][1])  # tray shadow
    # Rounded red plastic tray
    cv.rect(17, 11, 27, 19, P["red"][1])
    cv.rect(16, 12, 28, 18, P["red"][1])
    cv.rect(17, 12, 27, 18, P["red"][3])
    cv.hline(18, 26, 12, P["red"][4])
    cv.rect(18, 13, 26, 17, P["aka"][2])
    # 2 Juicy red watermelon wedges with green rind & tiny seeds!
    # Left wedge (x=18..22, y=13..17)
    cv.hline(18, 21, 17, P["foliage"][4])
    cv.hline(18, 21, 16, P["white"][5])
    cv.rect(19, 14, 21, 15, P["red"][4])
    cv.dot(20, 13, P["red"][5])
    cv.dot(19, 15, P["kuro"][1])
    cv.dot(21, 15, P["kuro"][1])
    # Right wedge (x=22..26, y=13..17)
    cv.hline(23, 26, 17, P["foliage"][5])
    cv.hline(23, 26, 16, P["foliage"][6])
    cv.rect(23, 14, 25, 15, P["red"][4])
    cv.dot(24, 13, P["red"][5])
    cv.dot(24, 15, P["kuro"][1])
    # Silver fruit fork resting on tray
    cv.hline(25, 26, 13, P["white"][6])

    # Small yellow folding fan ("부채") at right corner of Pyeongsang (x=29..32, y=16..19)
    cv.rect(29, 16, 31, 18, P["yellow"][5])
    cv.dot(30, 17, P["red"][3])
    cv.dot(31, 19, P["wood"][3])

    # --- Right Alley Planters (x=35..46, y=8..29): Styrofoam Box + Terracotta Chili Pots ---
    # 1) Recycled White Styrofoam Box Planter (x=35..43, y=16..27)
    cv.box(35, 16, 43, 27, P["coolwhite"][1], P["white"][5])
    cv.hline(36, 42, 16, P["white"][6])
    cv.rect(36, 17, 42, 18, P["soil"][1])  # dark potting soil in 3/4 top opening
    cv.hline(37, 41, 17, P["soil"][2])
    cv.hline(36, 42, 19, P["white"][6])    # front lip of styrofoam box
    cv.vline(42, 19, 26, P["coolwhite"][3])
    cv.hline(36, 42, 22, P["blue"][4])     # blue packing-tape reinforcement band!
    cv.hline(36, 42, 26, P["coolwhite"][2])

    # Tall Chili-Pepper Plant rising from styrofoam box (x=35..43, y=8..17)
    cv.vline(39, 9, 17, P["straw"][4])     # bamboo garden stake
    # Layered green foliage canopy
    leaf_pts = [
        (37, 8, P["foliage"][5]), (38, 8, P["foliage"][6]), (40, 8, P["foliage"][4]),
        (36, 9, P["foliage"][4]), (37, 9, P["foliage"][5]), (38, 9, P["foliage"][4]),
        (40, 9, P["foliage"][5]), (41, 9, P["foliage"][3]),
        (35, 10, P["foliage"][2]), (36, 10, P["foliage"][5]), (37, 10, P["foliage"][3]),
        (38, 10, P["foliage"][4]), (40, 10, P["foliage"][4]), (41, 10, P["foliage"][5]),
        (42, 10, P["foliage"][2]),
        (36, 11, P["foliage"][3]), (38, 11, P["foliage"][2]), (40, 11, P["foliage"][3]),
        (41, 11, P["foliage"][4]),
        (35, 12, P["foliage"][3]), (37, 12, P["foliage"][5]), (38, 12, P["foliage"][4]),
        (40, 12, P["foliage"][5]), (42, 12, P["foliage"][3]),
        (36, 13, P["foliage"][2]), (38, 13, P["foliage"][3]), (41, 13, P["foliage"][2]),
        (37, 14, P["foliage"][4]), (38, 14, P["foliage"][3]), (40, 14, P["foliage"][4]),
        (38, 15, P["foliage"][2]), (40, 15, P["foliage"][2]),
        (38, 16, P["foliage"][1]),
    ]
    for lx, ly, lc in leaf_pts:
        cv.dot(lx, ly, lc)
    # Bright hanging red & green chili peppers ("빨간 고추 & 풋고추")
    cv.vline(36, 12, 14, P["red"][4])
    cv.dot(36, 12, P["red"][5])
    cv.vline(41, 12, 14, P["red"][4])
    cv.dot(41, 11, P["red"][3])
    cv.vline(38, 14, 15, P["foliage"][6])

    # 2) Front-Right Warm Terracotta Chili/Herb Pot (x=40..46, y=20..29)
    cv.rect(40, 20, 46, 22, P["brick"][1])
    cv.hline(40, 46, 20, P["rooftile"][5])
    cv.hline(41, 45, 21, P["soil"][1])     # 3/4 pot soil opening
    cv.hline(40, 46, 22, P["brick"][5])    # front terracotta rim
    cv.rect(41, 23, 45, 28, P["brick"][4])
    cv.vline(41, 23, 28, P["rooftile"][5])
    cv.vline(45, 23, 28, P["brick"][2])
    cv.hline(41, 45, 29, P["brick"][1])
    # Leafy chili bush in terracotta pot (x=41..46, y=14..20)
    cv.rect(42, 15, 45, 19, P["foliage"][3])
    cv.hline(43, 44, 14, P["foliage"][6])
    cv.dot(41, 17, P["foliage"][4])
    cv.dot(46, 17, P["foliage"][2])
    cv.dot(42, 16, P["foliage"][5])
    cv.vline(44, 17, 19, P["red"][4])      # ripe red chili pod
    cv.dot(42, 18, P["red"][5])

    return cv


# ==============================================================================
# 4. mc-prop-kr-scooter-delivery.png (32x32)
# ==============================================================================
def gen_prop_scooter_delivery() -> Canvas:
    cv = Canvas(32, 32)

    # Ground contact shadow (x=5..28, y=28..30)
    cv.hline(6, 27, 29, P["asphalt"][0])
    cv.hline(8, 25, 30, P["pavement"][0])
    cv.hline(7, 13, 28, P["asphalt"][1])
    cv.hline(20, 26, 28, P["asphalt"][1])

    # --- Front Wheel (x=4..11, y=21..29) ---
    cv.rect(5, 21, 10, 28, P["kuro"][0])
    cv.rect(4, 22, 11, 27, P["kuro"][0])
    cv.rect(5, 22, 10, 27, P["kuro"][1])
    # Alloy rim & brake rotor
    cv.rect(6, 23, 9, 26, P["steel"][4])
    cv.rect(7, 24, 8, 25, P["steel"][2])
    cv.dot(7, 23, P["white"][5])

    # --- Rear Wheel & Exhaust/CVT (x=20..27, y=20..28) ---
    cv.rect(21, 20, 26, 27, P["kuro"][0])
    cv.rect(20, 21, 27, 26, P["kuro"][0])
    cv.rect(21, 21, 26, 26, P["kuro"][1])
    cv.rect(22, 22, 25, 25, P["steel"][3])
    cv.dot(23, 23, P["steel"][5])
    # Exhaust muffler & crankcase
    cv.rect(18, 23, 25, 25, P["steel"][2])
    cv.hline(19, 26, 23, P["steel"][4])
    cv.dot(26, 23, P["kuro"][0])

    # --- Kickstand leaning down at center (x=15..17, y=25..29) ---
    cv.dot(16, 25, P["steel"][2])
    cv.dot(15, 26, P["steel"][3])
    cv.dot(15, 27, P["steel"][2])
    cv.hline(14, 15, 28, P["kuro"][0])

    # --- White Front Fender + Fork + Sleek 125cc Commuter Cowling (x=4..15, y=11..24) ---
    # White front fender curving over front wheel
    cv.hline(5, 10, 20, P["white"][6])
    cv.hline(4, 10, 21, P["coolwhite"][3])
    cv.vline(9, 18, 23, P["steel"][3])  # front fork shock

    # Front nose fairing in pearl white (x=5..13, y=12..20)
    cv.rect(6, 12, 12, 19, P["coolwhite"][1])
    cv.rect(6, 12, 11, 18, P["white"][5])
    cv.vline(7, 12, 17, P["white"][6])
    cv.vline(12, 13, 21, P["kuro"][1])  # black inner leg-shield panel
    cv.vline(11, 16, 21, P["kuro"][2])
    # Sharp LED headlight & amber turn indicator
    cv.hline(5, 8, 15, P["glass"][6])
    cv.hline(6, 8, 16, P["blue"][4])
    cv.dot(9, 16, P["orange"][4])
    # Lower floorboard & underbelly (x=10..19, y=21..24)
    cv.rect(10, 21, 18, 23, P["kuro"][2])
    cv.hline(11, 17, 21, P["asphalt"][3])
    cv.hline(10, 19, 24, P["kuro"][0])

    # --- Clear Windscreen & Twin Mirrors (x=3..14, y=5..12) ---
    # Windscreen (3/4 curved shield at x=6..11, y=5..12)
    cv.hline(7, 10, 5, P["coolwhite"][4])
    cv.rect(6, 6, 11, 11, P["glass"][4])
    cv.vline(6, 6, 11, P["coolwhite"][2])
    cv.vline(11, 6, 11, P["steel"][2])
    cv.vline(7, 6, 10, P["glass"][6])
    cv.dot(9, 8, P["white"][6])
    # Handlebars & instrument cluster
    cv.hline(5, 13, 11, P["kuro"][1])
    cv.dot(10, 10, P["teal"][5])  # digital speedometer glow
    # Left & right rear-view mirrors (extending to x=3..4 and x=13..14)
    cv.rect(3, 7, 4, 8, P["kuro"][1])
    cv.dot(5, 9, P["steel"][2])
    cv.rect(13, 6, 14, 7, P["kuro"][1])
    cv.dot(12, 8, P["steel"][2])

    # --- Stepped Black Seat & White Rear Side Bodywork (x=13..26, y=13..22) ---
    # Ergonomic 2-tier black saddle (3/4 top plane clearly visible!)
    cv.rect(13, 14, 20, 18, P["kuro"][1])
    cv.hline(14, 19, 14, P["kuro"][3])
    cv.hline(13, 17, 15, P["kuro"][2])
    cv.hline(17, 20, 13, P["kuro"][3])
    # Pearl-white rear side cowling + red taillight + Korean license plate
    cv.rect(15, 18, 25, 21, P["white"][5])
    cv.hline(16, 24, 18, P["white"][6])
    cv.hline(16, 25, 21, P["coolwhite"][2])
    cv.rect(26, 18, 27, 19, P["red"][4])       # taillight
    cv.rect(27, 20, 29, 22, P["white"][5])     # rear license plate
    cv.hline(27, 29, 20, P["blue"][3])

    # --- Iconic Boxy Mint/Teal Insulated Delivery Trunk ("배달통", x=18..29, y=6..17) ---
    # Steel rear carrier rack underneath trunk
    cv.hline(19, 28, 17, P["steel"][2])
    # Trunk outer soft teal contour
    cv.rect(19, 6, 28, 17, P["teal"][0])
    cv.rect(18, 7, 29, 16, P["teal"][0])
    # 3/4 Top lid plane (y=7..10) -> unmistakable mint 3/4 top surface!
    cv.rect(19, 7, 28, 10, P["teal"][5])
    cv.hline(20, 27, 7, P["coolwhite"][5])
    cv.hline(19, 28, 10, P["teal"][3])
    # Front-left sunlit face (x=19..24, y=11..16)
    cv.rect(19, 11, 24, 16, P["teal"][4])
    cv.vline(19, 10, 16, P["teal"][5])
    # Crisp white reflective wing/brand decal on mint box
    cv.hline(20, 23, 13, P["coolwhite"][5])
    cv.hline(21, 23, 14, P["white"][6])
    # Right/rear shaded face (x=25..28, y=10..16) with silver latch
    cv.rect(25, 10, 28, 16, P["teal"][2])
    cv.vline(25, 10, 16, P["teal"][1])
    cv.vline(27, 11, 13, P["coolwhite"][4])

    return cv


# ==============================================================================
# 5. mc-prop-kr-bike-share.png (48x32)
# ==============================================================================
def gen_prop_bike_share() -> Canvas:
    cv = Canvas(48, 32)

    # --- Ground Station Baseplate & Contact Shadow (x=2..45, y=26..29) ---
    cv.rect(2, 27, 45, 29, P["pavement"][0])
    cv.rect(3, 26, 44, 28, P["pavement"][2])
    cv.hline(3, 44, 26, P["steel"][3])

    # --- Left: Solar-Topped Green/Dark Rental Kiosk (x=2..10, y=4..29) ---
    # 3/4 Tilted Solar Panel Cap (x=2..10, y=4..8)
    cv.rect(2, 4, 10, 8, P["steel"][1])
    cv.hline(3, 9, 4, P["steel"][5])
    cv.rect(3, 5, 9, 7, P["navy"][2])
    cv.vline(5, 5, 7, P["glass"][3])
    cv.vline(7, 5, 7, P["glass"][3])
    cv.dot(4, 5, P["glass"][5])
    cv.dot(8, 6, P["glass"][4])
    # Kiosk support neck
    cv.rect(5, 8, 7, 9, P["steel"][2])

    # Kiosk main column (x=3..9, y=9..28)
    cv.box(3, 9, 9, 28, P["kuro"][1], P["steel"][2])
    cv.vline(9, 10, 27, P["kuro"][0])
    # Emerald Ttareungi kiosk header band (y=10..12)
    cv.rect(4, 10, 8, 12, P["foliage"][4])
    cv.hline(4, 8, 10, P["foliage"][5])
    cv.dot(5, 11, P["white"][6])
    cv.dot(7, 11, P["white"][6])
    # Glowing LCD touchscreen (x=4..8, y=13..17)
    cv.rect(4, 13, 8, 17, P["glass"][5])
    cv.hline(4, 8, 13, P["white"][6])
    cv.hline(5, 7, 15, P["blue"][3])
    # QR / T-money card reader pad (y=18..20)
    cv.rect(4, 18, 8, 20, P["kuro"][1])
    cv.dot(5, 19, P["green"][4])
    cv.dot(7, 19, P["yellow"][4])
    # Dark steel lower kiosk pedestal (y=21..27)
    cv.rect(4, 21, 8, 27, P["kuro"][2])
    cv.vline(4, 21, 27, P["steel"][3])
    cv.hline(2, 10, 28, P["steel"][3])
    cv.hline(2, 10, 29, P["kuro"][0])

    # --- Right: 3 Docked White-and-Emerald Ttareungi Commuter Bicycles (x=12..45, y=9..29) ---
    for i in range(3):
        bx = 12 + i * 11  # bx = 12, 23, 34 -> spans 12..45!

        # 1) Individual Green/Dark Docking Bollard Post (bx+1..bx+3, y=18..27)
        cv.rect(bx + 1, 18, bx + 3, 27, P["kuro"][1])
        cv.vline(bx + 2, 19, 26, P["steel"][2])
        cv.hline(bx + 1, bx + 3, 18, P["foliage"][4])
        cv.dot(bx + 2, 19, P["green"][4])  # green "available" LED!

        # 2) Front Spoked Wheel (bx..bx+4, y=20..28)
        cv.rect(bx + 1, 20, bx + 3, 28, P["kuro"][0])
        cv.rect(bx, 21, bx + 4, 27, P["kuro"][1])
        cv.rect(bx + 1, 22, bx + 3, 26, P["steel"][4])  # spokes/rim glint
        cv.dot(bx + 2, 24, P["kuro"][2])                 # hub
        # Emerald-green front fender
        cv.hline(bx + 1, bx + 4, 19, P["foliage"][5])
        cv.dot(bx, 20, P["foliage"][3])

        # 3) Rear Spoked Wheel (bx+6..bx+11, y=20..28)
        cv.rect(bx + 7, 20, bx + 10, 28, P["kuro"][0])
        cv.rect(bx + 6, 21, bx + 11, 27, P["kuro"][1])
        cv.rect(bx + 7, 22, bx + 10, 26, P["steel"][4])
        cv.dot(bx + 8, 24, P["steel"][2])
        # Signature Ttareungi emerald-green rear fender & chain guard!
        cv.hline(bx + 7, bx + 10, 19, P["foliage"][5])
        cv.dot(bx + 6, 20, P["foliage"][4])
        cv.dot(bx + 11, 20, P["foliage"][3])
        cv.hline(bx + 5, bx + 8, 24, P["foliage"][4])

        # 4) Crisp White Step-Through Commuter Frame (white[4..6])
        # Head tube & front fork
        cv.vline(bx + 3, 12, 19, P["white"][5])
        cv.dot(bx + 2, 18, P["white"][4])
        # Diagonal step-through down-tube
        cv.dot(bx + 4, 16, P["white"][6])
        cv.dot(bx + 4, 17, P["white"][5])
        cv.dot(bx + 5, 19, P["white"][6])
        cv.dot(bx + 5, 20, P["white"][5])
        cv.hline(bx + 5, bx + 7, 22, P["white"][5])
        # White seat-tube & rear stay
        cv.vline(bx + 7, 15, 22, P["white"][6])
        cv.dot(bx + 8, 18, P["white"][4])

        # 5) Front Emerald/Mesh Basket (bx..bx+3, y=12..16)
        cv.box(bx, 12, bx + 3, 16, P["steel"][2], P["foliage"][4])
        cv.hline(bx + 1, bx + 2, 13, P["foliage"][5])
        cv.dot(bx + 1, 14, P["white"][6])  # tiny white Ttareungi emblem on basket

        # 6) Handlebars (y=9..11) & Black Saddle (y=13..14)
        cv.hline(bx + 1, bx + 5, 10, P["steel"][5])
        cv.dot(bx + 1, 9, P["kuro"][1])    # left grip
        cv.dot(bx + 5, 9, P["kuro"][1])    # right grip
        cv.dot(bx + 3, 11, P["steel"][3])
        # Black cushioned seat
        cv.hline(bx + 6, bx + 9, 13, P["kuro"][1])
        cv.hline(bx + 7, bx + 9, 14, P["kuro"][2])

    return cv


# ==============================================================================
# 6. mc-prop-kr-air-banner-pair.png (32x48)
# ==============================================================================
def gen_prop_air_banner_pair() -> Canvas:
    cv = Canvas(32, 48)

    # --- Ground Contact Shadows (y=44..45) ---
    cv.rect(2, 44, 16, 45, P["pavement"][0])
    cv.rect(18, 44, 30, 45, P["pavement"][0])

    # ==========================================================================
    # LEFT (x=2..16, y=3..45): Glowing Korean Storefront Air-Sign Pillar ("에어간판")
    # ==========================================================================
    # 3/4 Cylindrical Domed Top Cap (x=3..15, y=3..8)
    cv.hline(6, 12, 3, P["red"][2])
    cv.hline(4, 14, 4, P["red"][3])
    cv.hline(3, 15, 5, P["red"][3])
    cv.hline(3, 15, 6, P["red"][4])
    cv.hline(3, 15, 7, P["red"][2])
    # 3/4 Top elliptical luminous core showing top plane of cylinder
    cv.hline(6, 12, 4, P["orange"][4])
    cv.hline(5, 13, 5, P["orange"][5])
    cv.hline(7, 11, 5, P["yellow"][5])
    cv.hline(5, 13, 6, P["orange"][4])

    # Illuminated Cylindrical Vinyl Body (x=3..15, y=8..38)
    for ay in range(8, 39):
        for ax in range(3, 16):
            d = abs(ax - 9)  # center at x=9
            if d == 6:
                c = P["red"][1]
            elif d == 5:
                c = P["red"][3]
            elif d == 4:
                c = P["orange"][3]
            elif d == 3:
                c = P["orange"][4]
            elif d == 2:
                c = P["yellow"][4]
            else:
                c = P["yellow"][5]
            cv.dot(ax, ay, c)

    # Upper & lower crimson banner collars (y=8..9 and y=37..38)
    for by in (8, 9, 37, 38):
        cv.hline(4, 14, by, P["red"][3])
        cv.hline(6, 12, by, P["red"][4])
    # Sparkling highlight dots on upper collar
    for sx in (6, 9, 12):
        cv.dot(sx, 8, P["yellow"][5])

    # Bold Korean Vertical Storefront Lettering Bands: "영" / "업" / "중" (x=6..12)
    air_glyphs = [
        (11, [
            ".##...#",
            "#..#.##",
            "#..#..#",
            ".##..##",
            "......#",
            ".#####.",
            ".#...#.",
            ".#####.",
        ]),
        (20, [
            ".##...#",
            "#..#.##",
            ".##...#",
            "......#",
            ".#...#.",
            ".#####.",
            ".#...#.",
            ".#####.",
        ]),
        (29, [
            ".#####.",
            "..#.#..",
            ".#...#.",
            "#######",
            "...#...",
            ".#####.",
            ".#...#.",
            ".#####.",
        ]),
    ]
    for gy0, rows in air_glyphs:
        # Subtle white backlit halo around strokes
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == "#":
                    for ox, oy in ((-1, 0), (1, 0)):
                        tx = 6 + dx + ox
                        ty = gy0 + dy + oy
                        if 5 <= tx <= 13:
                            cv.dot(tx, ty, P["cream"][6])
        cv.bitmap(6, gy0, rows, P["red"][0])

    # Heavy Black Electric Blower Base (x=2..16, y=39..45)
    cv.hline(3, 15, 39, P["kuro"][2])
    cv.hline(2, 16, 40, P["steel"][3])      # clamping ring
    cv.rect(2, 41, 16, 44, P["kuro"][1])
    cv.vline(2, 40, 44, P["kuro"][0])
    cv.vline(16, 40, 44, P["kuro"][0])
    cv.vline(4, 41, 43, P["kuro"][3])       # cylindrical highlight on blower
    cv.vline(5, 41, 43, P["kuro"][2])
    # Blower intake louvers & illuminated red/green power switch
    for lx in (7, 9, 11):
        cv.vline(lx, 41, 43, P["kuro"][0])
    cv.dot(13, 41, P["red"][4])
    cv.dot(14, 41, P["green"][4])
    # Base feet flush at y=45
    cv.hline(2, 16, 44, P["kuro"][0])
    cv.rect(3, 44, 5, 45, P["kuro"][0])
    cv.rect(13, 44, 15, 45, P["kuro"][0])

    # ==========================================================================
    # RIGHT (x=18..30, y=22..45): Warm Cedar A-Frame Chalkboard Menu Sign ("입간판")
    # ==========================================================================
    # Rear A-frame support legs & spreader chain (x=22..30, y=24..44) -> 3/4 depth!
    cv.vline(29, 25, 43, P["wood"][1])
    cv.vline(30, 29, 44, P["wood"][0])
    cv.vline(22, 41, 43, P["wood"][1])
    cv.hline(26, 29, 37, P["steel"][4])     # brass folding spreader bar

    # Top cedar hinge cap (x=19..28, y=22..23)
    cv.hline(19, 27, 22, P["cedar"][5])
    cv.dot(20, 22, P["yellow"][4])          # brass hinge pin
    cv.dot(26, 22, P["yellow"][4])
    cv.hline(18, 28, 23, P["cedar"][4])

    # Warm Cedar Front Frame (x=18..27, y=23..41)
    cv.box(18, 23, 27, 41, P["wood"][1], P["cedar"][4])
    cv.vline(19, 24, 40, P["cedar"][5])
    cv.vline(26, 24, 40, P["cedar"][3])
    cv.hline(19, 26, 24, P["cedar"][5])

    # Matte Dark Slate/Green Chalkboard Surface (x=20..25, y=25..39)
    cv.rect(20, 25, 25, 39, P["foliage"][0])
    # Colorful chalk menu art & text lines
    cv.hline(21, 24, 26, P["yellow"][5])    # "MENU" header
    # Cute chalk coffee mug / dish icon
    cv.rect(21, 28, 23, 30, P["cream"][6])
    cv.dot(24, 29, P["orange"][4])
    cv.hline(21, 24, 31, P["pink"][4])
    # Chalk price list items
    cv.hline(21, 24, 33, P["white"][6])
    cv.hline(21, 23, 35, P["teal"][5])
    cv.dot(24, 35, P["yellow"][4])
    cv.hline(21, 24, 37, P["white"][5])
    # Wooden chalk tray ledge + tiny white/pink chalk sticks at y=40
    cv.hline(19, 26, 40, P["cedar"][5])
    cv.dot(21, 39, P["white"][6])
    cv.dot(23, 39, P["pink"][5])

    # Front Cedar Legs touching sidewalk at y=41..45
    cv.rect(18, 41, 19, 45, P["cedar"][3])
    cv.vline(18, 41, 45, P["wood"][1])
    cv.rect(26, 41, 27, 45, P["cedar"][3])
    cv.vline(27, 41, 45, P["wood"][0])

    return cv


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    specs = [
        ("mc-bld-kr-pcnorae.png", gen_bld_pcnorae),
        ("mc-bld-kr-hagwon.png", gen_bld_hagwon),
        ("mc-prop-kr-pyeongsang.png", gen_prop_pyeongsang),
        ("mc-prop-kr-scooter-delivery.png", gen_prop_scooter_delivery),
        ("mc-prop-kr-bike-share.png", gen_prop_bike_share),
        ("mc-prop-kr-air-banner-pair.png", gen_prop_air_banner_pair),
    ]

    failed = False
    print(f"{'Sprite':<34} {'Size':<8} {'Opaque':>7} {'Colors':>7} {'PV':>4} {'AV':>4} {'Black':>6} {'Status'}")
    print("-" * 88)
    for filename, fn in specs:
        cv = fn()
        out_path = OUT_DIR / filename
        cv.im.save(out_path, format="PNG")
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{filename:<34} {f'{rep.width}x{rep.height}':<8} "
            f"{rep.opaque_pixels:>7} {rep.unique_colors:>7} "
            f"{rep.palette_violations:>4} {rep.alpha_violations:>4} "
            f"{rep.pure_black_pixels:>6} {status}  sha256={rep.pixel_sha256[:12]}"
        )
        if not rep.ok:
            failed = True

    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
