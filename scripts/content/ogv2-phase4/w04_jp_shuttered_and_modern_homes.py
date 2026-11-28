#!/usr/bin/env python3
"""OGv2 Phase 4 Worker P4-04 — Japanese Shuttered Storefronts, Zakkyo & Modern Homes (Pure 1-Pass).

Generates 6 authentic 3/4 top-down Japanese buildings strictly locked to
`harness/object-gen-v2/palettes/fable-city.json` (`pv=0, av=0, pure_black=0`, zero English):
  1. jp-ogv2-bld-shutter-sign.png       (64x96,  4x6) — シャッター街 (old たばこ sign kept, ribbed grey shutter & weeds)
  2. jp-ogv2-bld-shutter-tenanto.png    (64x96,  4x6) — テナント募集 (blank stripped sign frame + yellow/red テナント poster)
  3. jp-ogv2-bld-zakkyo-5f.png          (80x144, 5x9) — 駅前5階建雑居ビル (5袖看板: カラオケ/バル/サロン/しか/カフェ, dx=2)
  4. jp-ogv2-bld-house-katanagare-a.png (64x96,  4x6) — 金属片流れ屋根住宅 (solar galvalume roof, 2-tone siding, laundry, dx=2)
  5. jp-ogv2-bld-house-box-siding-b.png (64x96,  4x6) — キューブ型住宅 (flat metal parapet, charcoal/beige boxes, 機能門柱, dx=1)
  6. jp-ogv2-bld-kyosho-3f.png          (48x112, 3x7) — 3階建狭小住宅 (sloped silver metal roof, glass balconies, kei-car bay + dx=2)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "jp-city" / "ogv2-phase4-jp" / "pieces"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> Color:
    arr = R[ramp]
    return arr[max(0, min(len(arr) - 1, idx))]


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            row = self.px[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def box(self, x0: int, y0: int, x1: int, y1: int, border: Color, fill: Color) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.p(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([px for row in self.px for px in row])
        im.save(path, format="PNG")


# Crisp hand-crafted pixel kana glyphs (ZERO English characters)
GLYPHS_7: dict[str, list[str]] = {
    "た": [
        "..#.....",
        "#####...",
        "..#..###",
        ".#......",
        ".#......",
        "#....#..",
        "#.....##",
    ],
    "ば": [
        "....#..#.#",
        "#...#..#.#",
        "#.#####...",
        "#...#.....",
        "#..###....",
        "#.#..##...",
        ".#.###.#..",
    ],
    "こ": [
        ".......",
        ".#####.",
        ".....#.",
        ".......",
        ".#.....",
        ".#.....",
        "..#####",
    ],
    "テ": [
        ".#####.",
        ".......",
        "#######",
        "...#...",
        "...#...",
        "..#....",
        ".##....",
    ],
    "ナ": [
        "...#...",
        "...#...",
        "#######",
        "...#...",
        "...#...",
        "..#....",
        ".##....",
    ],
    "ン": [
        "##.....",
        ".##....",
        ".....#.",
        "....##.",
        "...##..",
        ".##....",
        "##.....",
    ],
    "ト": [
        ".#....",
        ".#....",
        ".##...",
        ".#.##.",
        ".#..##",
        ".#....",
        ".#....",
    ],
}

GLYPHS_6: dict[str, list[str]] = {
    "カ4": [
        ".#..",
        "####",
        ".#.#",
        ".#.#",
        "#..#",
        "#.#.",
    ],
    "ラ4": [
        "###.",
        "....",
        "####",
        "...#",
        "..#.",
        "##..",
    ],
    "オ4": [
        "..#.",
        "####",
        "..#.",
        ".##.",
        "#.#.",
        "..#.",
    ],
    "ケ4": [
        ".#..",
        "####",
        "#.#.",
        "..#.",
        "..#.",
        ".#..",
    ],
    "バ": [
        "...#.#",
        "...#.#",
        ".#.#..",
        ".#..#.",
        "#....#",
        "#....#",
    ],
    "ル": [
        ".#.#..",
        ".#.#..",
        ".#.#..",
        ".#.#.#",
        "#..#.#",
        "#...#.",
    ],
    "サ": [
        ".#.#.",
        "#####",
        ".#.#.",
        ".#.#.",
        "...#.",
        "..#..",
    ],
    "ロ": [
        ".....",
        "#####",
        "#...#",
        "#...#",
        "#...#",
        "#####",
    ],
    "ン": [
        "##...",
        ".#..#",
        "....#",
        "...#.",
        "..#..",
        "##...",
    ],
    "し": [
        ".#...",
        ".#...",
        ".#...",
        ".#...",
        ".#..#",
        "..##.",
    ],
    "か": [
        ".#....",
        "####.#",
        ".#.#.#",
        ".#.#..",
        "#..#..",
        "#.#...",
    ],
    "カ": [
        "..#..",
        "#####",
        "..#.#",
        ".#..#",
        ".#..#",
        "#..#.",
    ],
    "フ": [
        "#####",
        "....#",
        "....#",
        "...#.",
        "..#..",
        "##...",
    ],
    "ェ": [
        ".....",
        ".....",
        ".####",
        "..#..",
        "..#..",
        "#####",
    ],
}


def draw_glyphs(
    cv: Canvas,
    x: int,
    y: int,
    tokens: list[str],
    table: dict[str, list[str]],
    fg: Color,
    shadow: Color | None = None,
    gap: int = 1,
) -> None:
    cx = x
    for tok in tokens:
        rows = table[tok]
        gw = len(rows[0])
        for ry, row in enumerate(rows):
            for rx, ch in enumerate(row):
                if ch == "#":
                    if shadow is not None:
                        cv.p(cx + rx + 1, y + ry + 1, shadow)
                    cv.p(cx + rx, y + ry, fg)
        cx += gw + gap


def draw_ac_unit(
    cv: Canvas, x0: int, y0: int, w: int = 12, h: int = 9, rusty: bool = False
) -> None:
    body = C("cream", 4) if rusty else C("white", 5)
    top_hi = C("cream", 5) if rusty else C("white", 6)
    shade = C("stone", 3) if rusty else C("coolwhite", 3)
    rim = C("wood", 1) if rusty else C("steel", 1)

    cv.box(x0, y0, x0 + w - 1, y0 + h - 1, rim, body)
    cv.hline(x0 + 1, x0 + w - 2, y0 + 1, top_hi)
    cv.vline(x0 + w - 2, y0 + 1, y0 + h - 2, shade)

    # Dark circular fan grille on left side
    gx0, gy0 = x0 + 2, y0 + 2
    fsz = min(h - 4, w - 5)
    for dy in range(fsz):
        for dx in range(fsz):
            if (dx in (0, fsz - 1)) and (dy in (0, fsz - 1)):
                continue
            c = C("kuro", 0) if (dx + dy) % 2 == 0 else C("steel", 2)
            cv.p(gx0 + dx, gy0 + dy, c)
    if fsz >= 4:
        cv.p(gx0 + fsz // 2, gy0 + fsz // 2, C("steel", 4))

    # Side vents on right
    vx = x0 + w - 3
    for vy in range(y0 + 3, y0 + h - 2, 2):
        cv.p(vx, vy, C("steel", 2))

    if rusty:
        cv.p(x0 + 1, y0 + 1, C("rooftile", 3))
        cv.p(x0 + w - 2, y0 + 2, C("rooftile", 2))
        cv.p(x0 + w - 3, y0 + h - 2, C("orange", 2))


def draw_potted_weeds(cv: Canvas, cx: int, base_y: int, pot_ramp: str, seed: int) -> None:
    # Small weathered pot (5x4) + scraggly overgrown weeds above
    cv.hline(cx - 2, cx + 2, base_y - 3, C(pot_ramp, 4))
    cv.hline(cx - 2, cx + 2, base_y - 2, C(pot_ramp, 3))
    cv.hline(cx - 1, cx + 1, base_y - 1, C(pot_ramp, 2))
    cv.hline(cx - 1, cx + 1, base_y, C(pot_ramp, 1))
    for wy in range(base_y - 8, base_y - 3):
        span = 3 if wy > base_y - 6 else 2
        for wx in range(cx - span, cx + span + 1):
            n = _hnoise(wx, wy, seed)
            if n > 95:
                c = C("moss", 4) if n > 205 else (C("foliage", 4) if n > 150 else C("moss", 2))
                cv.p(wx, wy, c)
    if seed % 2 == 0:
        cv.p(cx - 1, base_y - 8, C("yellow", 4))


# ==============================================================================
# 1. jp-ogv2-bld-shutter-sign.png (64x96, 4x6 tiles)
#    Closed shotengai shopfront keeping faded retro "たばこ" sign & red awning
#    above a rolled-down ribbed grey steel slat shutter & potted weeds.
# ==============================================================================
def build_shutter_sign() -> Canvas:
    cv = Canvas(64, 96)

    # Small rusty rooftop TV antenna on upper right (x=47..55, y=0..6)
    cv.vline(51, 0, 6, C("steel", 3))
    cv.hline(47, 55, 2, C("steel", 4))
    cv.hline(48, 54, 4, C("steel", 2))

    # --- 3/4 WEATHERED STANDING-SEAM SHEET-METAL ROOF (y=3..30) ---
    cv.box(3, 3, 60, 6, C("steel", 1), C("steel", 4))
    cv.hline(4, 59, 4, C("steel", 5))
    cv.hline(4, 59, 5, C("tile", 3))

    for y in range(6, 29):
        inset = (28 - y) // 9
        x0 = 2 + inset
        x1 = 61 - inset
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                c = C("steel", 0)
            else:
                rel = (x - 4) % 5
                n = _hnoise(x, y, 11)
                if rel == 0:
                    c = C("steel", 1) if y > 20 else C("tile", 1)
                elif rel == 1:
                    c = C("steel", 5) if y < 14 else C("tile", 4)
                else:
                    c = C("tile", 3) if y < 18 else C("tile", 2)
                # Rust patches & moss near front eave
                if (14 <= x <= 23 and 10 <= y <= 17 and n > 140) or (
                    40 <= x <= 49 and 16 <= y <= 24 and n > 145
                ):
                    c = C("rooftile", 3) if n > 195 else C("cha", 3)
                elif y >= 24 and n > 215:
                    c = C("moss", 3) if n > 235 else C("moss", 2)
            cv.p(x, y, c)

    # Weathered metal eave gutter & fascia (y=29..31)
    cv.hline(2, 61, 29, C("steel", 4))
    cv.hline(2, 61, 30, C("steel", 2))
    cv.hline(3, 60, 31, C("kuro", 0))

    # --- 2F OLD SHOWA CLAPBOARD/MORTAR APARTMENT FACADE (y=32..55) ---
    for y in range(32, 56):
        for x in range(4, 60):
            if x in (4, 59):
                c = C("wood", 1)
            elif y == 32:
                c = C("cream", 2)
            elif (y - 32) % 4 == 0:
                c = C("cream", 2) if x < 44 else C("stone", 3)
            else:
                n = _hnoise(x, y, 23)
                c = C("cream", 4) if n > 90 else C("cream", 3)
                if x > 52:
                    c = C("cream", 2)
            cv.p(x, y, c)

    # 2F Wooden Amado Shutter Box (戸袋, x=7..13, y=35..50) + Curtained Window (x=14..38, y=35..50)
    cv.box(7, 35, 13, 50, C("wood", 1), C("wood", 4))
    for sy in range(37, 50, 2):
        cv.hline(8, 12, sy, C("wood", 2))
    cv.box(14, 35, 38, 50, C("wood", 1), C("glass", 1))
    # Half-drawn faded venetian blind & yellowed pleated curtain inside 2F window
    for wy in range(36, 43):
        c = C("straw", 4) if wy % 2 == 0 else C("cream", 3)
        cv.hline(15, 37, wy, c)
    for wy in range(43, 50):
        for wx in range(15, 38):
            if wx in (15, 16, 17, 35, 36, 37):
                cv.p(wx, wy, C("cream", 4) if wx % 2 == 0 else C("straw", 3))
            else:
                cv.p(wx, wy, C("glass", 2) if (wx + wy) % 5 == 0 else C("glass", 0))
    cv.vline(26, 35, 50, C("wood", 2))
    cv.hline(7, 39, 51, C("wood", 2))
    cv.hline(7, 39, 52, C("cream", 1))

    # Rusty 2F Outdoor AC Unit on wall bracket (x=42..54, y=38..47) + refrigerant pipe
    draw_ac_unit(cv, 42, 38, w=13, h=10, rusty=True)
    cv.hline(42, 54, 48, C("rooftile", 1))
    cv.vline(44, 48, 51, C("steel", 2))
    cv.vline(52, 48, 51, C("steel", 2))
    cv.vline(40, 41, 47, C("cream", 3))
    cv.hline(39, 41, 41, C("cream", 3))

    # --- FADED RETRO "たばこ" SIGNBOARD (y=55..65) & RED AWNING (y=66..72) ---
    cv.box(4, 55, 57, 65, C("brick", 1), C("red", 2))
    cv.hline(5, 56, 56, C("red", 4))
    cv.hline(5, 56, 64, C("brick", 1))
    # Subtle sun-faded weathering streaks across retro red fascia
    for sy in range(57, 64):
        for sx in range(6, 56):
            n = _hnoise(sx, sy, 37)
            if n > 200:
                cv.p(sx, sy, C("brick", 4))
            elif n < 45:
                cv.p(sx, sy, C("red", 1))
    # Corner mounting bolts
    cv.p(6, 60, C("steel", 4))
    cv.p(55, 60, C("steel", 4))
    # Crisp hiragana "たばこ" (8+1+10+1+7 = 27px centered at x=17..43, y=57..63)
    draw_glyphs(
        cv,
        17,
        57,
        ["た", "ば", "こ"],
        GLYPHS_7,
        fg=C("cream", 6),
        shadow=C("red", 0),
        gap=1,
    )

    # Sloped 3/4 Faded Red Shopfront Awning (テント軒, x=3..58, y=66..72)
    for ay in range(66, 72):
        x0 = 3 if ay >= 68 else 4
        x1 = 58 if ay >= 68 else 57
        for ax in range(x0, x1 + 1):
            if ax in (x0, x1):
                c = C("red", 0)
            elif ay == 66:
                c = C("brick", 5)
            elif ay == 67:
                c = C("red", 4) if (ax // 4) % 2 == 0 else C("brick", 4)
            elif ay < 70:
                c = C("red", 3) if (ax // 4) % 2 == 0 else C("red", 2)
            else:
                c = C("red", 1) if ax % 4 == 0 else C("red", 3)
            cv.p(ax, ay, c)
    # Scalloped valance bottom edge + deep shadow onto shutter hood
    for ax in range(3, 59):
        if ax % 4 != 0:
            cv.p(ax, 72, C("red", 2))
        cv.p(ax, 73, C("kuro", 0))

    # --- 1F OLD TILED PILASTERS & FULLY ROLLED-DOWN RIBBED GREY SHUTTER (y=74..93) ---
    # Retro green-teal ceramic tiled side columns (classic tabako shop tilework)
    for px0, px1 in ((4, 7), (55, 58)):
        for py in range(74, 94):
            for px in range(px0, px1 + 1):
                if px in (4, 58):
                    c = C("teal", 0)
                elif (px + py) % 3 == 0:
                    c = C("teal", 1)
                else:
                    c = C("teal", 3) if px < 55 else C("teal", 2)
                cv.p(px, py, c)

    # Shutter side guide rails (x=8, x=54) & ribbed horizontal steel slats (x=9..53, y=74..93)
    cv.vline(8, 74, 93, C("steel", 1))
    cv.vline(54, 74, 93, C("steel", 1))
    for sy in range(74, 92):
        mod = (sy - 74) % 3
        for sx in range(9, 54):
            n = _hnoise(sx, sy, 51)
            if mod == 0:
                c = C("steel", 2) if sy > 86 else C("steel", 1)
            elif mod == 1:
                c = C("steel", 5) if (sx < 44 and sy < 86) else C("steel", 4)
                if n > 230 and sy > 82:
                    c = C("cha", 3)
            else:
                c = C("steel", 4) if sx < 44 else C("steel", 3)
                if sy >= 89:
                    c = C("pavement", 3)
            cv.p(sx, sy, c)

    # Shutter lock plates & tiny yellowed closure notice paper
    for lx in (21, 41):
        cv.rect(lx, 85, lx + 2, 86, C("steel", 1))
        cv.p(lx + 1, 85, C("yellow", 3))
    cv.box(29, 78, 34, 83, C("cream", 3), C("cream", 5))
    cv.hline(30, 33, 80, C("stone", 3))
    cv.hline(30, 32, 81, C("stone", 3))

    # Heavy bottom steel shutter skirt bar (y=92..93)
    cv.hline(8, 54, 92, C("steel", 2))
    cv.hline(8, 54, 93, C("steel", 0))

    # Galvanized rain downspout along right edge (x=59..60, y=31..93)
    for py in range(31, 94):
        cv.p(59, py, C("steel", 5) if py % 10 != 0 else C("steel", 2))
        cv.p(60, py, C("steel", 2))

    # Ground threshold & bottom-right contact shadow (y=94..95)
    cv.hline(3, 61, 94, C("pavement", 2))
    cv.hline(4, 62, 95, C("asphalt", 0))

    # Forgotten potted weeds & sidewalk weeds in front of closed shutter
    draw_potted_weeds(cv, 8, 94, "brick", 71)
    draw_potted_weeds(cv, 14, 94, "cha", 73)
    draw_potted_weeds(cv, 51, 94, "blue", 79)
    cv.p(25, 93, C("moss", 3))
    cv.p(26, 94, C("foliage", 3))
    cv.p(38, 94, C("moss", 4))

    return cv


# ==============================================================================
# 2. jp-ogv2-bld-shutter-tenanto.png (64x96, 4x6 tiles)
#    Vacant shopfront for lease — 3/4 concrete roof, 2F empty office window,
#    blank stripped sign frame & rolled-down light-grey shutter with bright
#    yellow-and-red "テナント" lease poster pasted in center.
# ==============================================================================
def build_shutter_tenanto() -> Canvas:
    cv = Canvas(64, 96)

    # --- 3/4 FLAT REINFORCED CONCRETE PARAPET ROOF (y=3..29) ---
    # Right-side 3/4 return shadow column (x=59..61)
    cv.rect(59, 6, 61, 94, C("concrete", 1))
    cv.vline(61, 7, 94, C("concrete", 0))

    # Outer concrete parapet rim (x=3..59, y=3..28)
    cv.box(3, 3, 59, 28, C("concrete", 0), C("concrete", 5))
    cv.hline(4, 58, 4, C("concrete", 6))
    # Sunken waterproofed mortar roof deck (x=6..56, y=6..24)
    cv.box(6, 6, 56, 24, C("concrete", 1), C("pavement", 3))
    cv.hline(7, 55, 7, C("concrete", 1))
    cv.vline(7, 7, 23, C("concrete", 1))
    for ry in range(8, 24):
        for rx in range(8, 56):
            if (rx - 8) % 12 == 0 or (ry - 8) % 8 == 0:
                c = C("pavement", 2)
            else:
                c = C("concrete", 3) if _hnoise(rx, ry, 101) > 120 else C("pavement", 3)
            cv.p(rx, ry, c)

    # Rooftop galvanized mushroom vent hood (x=11..17, y=9..15) + corner drain grate
    cv.rect(12, 13, 18, 16, C("pavement", 1))
    cv.box(11, 9, 17, 13, C("steel", 1), C("steel", 5))
    cv.hline(12, 16, 10, C("steel", 6))
    cv.rect(13, 13, 15, 15, C("steel", 3))
    cv.box(49, 20, 53, 23, C("steel", 1), C("kuro", 1))

    # Front concrete parapet cornice & drip shadow (y=25..30)
    cv.hline(4, 58, 25, C("concrete", 6))
    cv.hline(4, 58, 26, C("concrete", 5))
    cv.hline(4, 58, 27, C("concrete", 4))
    cv.hline(3, 59, 28, C("concrete", 1))
    cv.hline(4, 58, 29, C("concrete", 2))

    # --- 2F VACANT COMMERCIAL OFFICE FACADE (y=30..54) ---
    for y in range(30, 55):
        for x in range(3, 59):
            if x in (3, 58):
                c = C("concrete", 1)
            elif (y - 30) % 6 == 0:
                c = C("concrete", 3)
            elif (x - 3) % 9 == 0:
                c = C("concrete", 4)
            else:
                c = C("concrete", 6) if x < 46 else C("concrete", 5)
            cv.p(x, y, c)

    # Wide 2F Empty Ribbon Window (x=7..54, y=34..49) in aluminum mullions
    cv.box(7, 34, 54, 49, C("steel", 1), C("glass", 0))
    cv.box(8, 35, 53, 48, C("steel", 4), C("glass", 1))
    for mx in (23, 38):
        cv.vline(mx, 35, 48, C("steel", 4))
        cv.vline(mx + 1, 35, 48, C("steel", 2))
    # Dark unlit interior + diagonal glass reflection + half-open vertical office louvers on left
    for wy in range(36, 48):
        for wx in range(9, 53):
            if wx in (23, 24, 38, 39):
                continue
            if wx < 18 and wx % 2 == 0:
                cv.p(wx, wy, C("coolwhite", 3) if wy < 44 else C("coolwhite", 2))
            elif (wx + wy) % 11 in (0, 1):
                cv.p(wx, wy, C("glass", 3))
            elif (wx + wy) % 11 == 2:
                cv.p(wx, wy, C("glass", 2))
            else:
                cv.p(wx, wy, C("glass", 0))
    cv.hline(6, 55, 50, C("concrete", 3))

    # --- BLANK STRIPPED SIGNBOARD FRAME (y=54..66) ---
    # Overhead disconnected lamp brackets (x=16, 31, 46)
    for lx in (16, 31, 46):
        cv.vline(lx, 52, 54, C("steel", 2))
        cv.hline(lx - 1, lx + 1, 52, C("steel", 4))
    # Exposed aluminum angle frame with stripped backing & ghost outline of old sign
    cv.box(5, 54, 57, 66, C("steel", 1), C("concrete", 4))
    cv.box(6, 55, 56, 65, C("steel", 4), C("concrete", 5))
    # Internal vertical steel mounting ribs where acrylic face was removed
    for rx in range(12, 55, 7):
        cv.vline(rx, 56, 64, C("steel", 3))
    cv.box(10, 57, 52, 63, C("concrete", 3), C("concrete", 4))
    for rx in range(12, 55, 7):
        cv.vline(rx, 57, 63, C("steel", 2))
    cv.hline(5, 57, 67, C("concrete", 2))

    # --- 1F ROLLED-DOWN LIGHT-GREY SHUTTER + "テナント" LEASE POSTER (y=68..93) ---
    # Concrete side piers (x=3..7 and x=55..58)
    cv.box(3, 68, 7, 93, C("concrete", 1), C("concrete", 4))
    cv.box(55, 68, 58, 93, C("concrete", 1), C("concrete", 3))
    # Empty tenant directory plate on left pier
    cv.box(4, 74, 6, 80, C("steel", 2), C("white", 5))

    # Overhead shutter coil box hood (x=8..54, y=68..70)
    cv.box(8, 68, 54, 70, C("steel", 1), C("steel", 4))
    cv.hline(9, 53, 69, C("coolwhite", 5))

    # Clean light-grey galvanized steel shutter slats (x=8..54, y=71..93)
    cv.vline(8, 71, 93, C("steel", 2))
    cv.vline(54, 71, 93, C("steel", 2))
    for sy in range(71, 92):
        mod = (sy - 71) % 3
        for sx in range(9, 54):
            if mod == 0:
                c = C("coolwhite", 2)
            elif mod == 1:
                c = C("coolwhite", 5) if sx < 46 else C("coolwhite", 4)
            else:
                c = C("coolwhite", 4) if sx < 46 else C("coolwhite", 3)
            cv.p(sx, sy, c)
    cv.hline(8, 54, 92, C("steel", 3))
    cv.hline(8, 54, 93, C("steel", 1))

    # BRIGHT YELLOW-AND-RED "テナント" LEASE POSTER PASTED IN CENTER (x=13..49, y=74..88)
    cv.box(13, 74, 49, 88, C("red", 2), C("yellow", 5))
    cv.hline(14, 48, 75, C("red", 3))
    cv.hline(14, 48, 76, C("red", 3))
    # Tiny white kana/dots hint inside top red header band ("募集" graphic motif, zero English)
    for tx in (25, 26, 28, 30, 33, 34, 36, 37):
        cv.p(tx, 75, C("white", 6))
    # Bold katakana "テナント" (7+1+7+1+7+1+6 = 30px at x=16..45, y=77..83)
    draw_glyphs(
        cv,
        16,
        77,
        ["テ", "ナ", "ン", "ト"],
        GLYPHS_7,
        fg=C("red", 2),
        shadow=C("yellow", 3),
        gap=1,
    )
    # Bottom red phone-number strip (y=85..87) with crisp white numeric rhythm dots
    cv.rect(14, 85, 48, 87, C("red", 3))
    for tx in range(17, 46):
        if tx not in (21, 22, 29, 30, 37, 38):
            cv.p(tx, 86, C("white", 6))
    # White corner tape tabs holding poster onto shutter
    for tx, ty in ((13, 74), (49, 74), (13, 88), (49, 88)):
        cv.p(tx, ty, C("white", 6))

    # Concrete threshold & bottom contact shadow (y=94..95)
    cv.hline(3, 61, 94, C("pavement", 3))
    cv.hline(4, 62, 95, C("concrete", 0))

    return cv


# ==============================================================================
# 3. jp-ogv2-bld-zakkyo-5f.png (80x144, 5x9 tiles)
#    Station-front 5F 雑居ビル: 3/4 flat roof w/ FRP water tank & AC bank,
#    narrow cream-tile facade, 5 colorful projecting sleeve signs on right edge
#    (カラオケ, バル, サロン, しか, カフェ), 1F directory lightbox & vestibule (dx=2).
# ==============================================================================
def build_zakkyo_5f() -> Canvas:
    cv = Canvas(80, 144)

    # --- 3/4 FLAT CONCRETE ROOF (x=4..58, y=6..37) + WATER TANK & AC BANK ---
    # 3/4 right-side return wall of narrow building (x=56..58, y=9..142)
    cv.rect(56, 9, 58, 142, C("cream", 1))
    cv.vline(58, 10, 142, C("stone", 1))

    # Concrete roof parapet (x=4..56, y=6..37)
    cv.box(4, 6, 56, 37, C("stone", 1), C("cream", 5))
    cv.hline(5, 55, 7, C("cream", 6))
    # Sunken tar/concrete roof deck (x=7..53, y=9..33)
    cv.box(7, 9, 53, 33, C("pavement", 1), C("pavement", 3))
    for ry in range(10, 33):
        for rx in range(8, 53):
            if (rx - 8) % 10 == 0 or (ry - 10) % 8 == 0:
                cv.p(rx, ry, C("pavement", 2))
            elif _hnoise(rx, ry, 211) > 150:
                cv.p(rx, ry, C("concrete", 3))

    # Elevated FRP Cuboid Water Tank (高置水槽, x=9..26, y=1..21) + steel frame & ladder
    cv.rect(11, 18, 28, 23, C("pavement", 1))
    for lx in (10, 17, 25):
        cv.vline(lx, 17, 22, C("steel", 1))
    cv.box(9, 2, 26, 17, C("cream", 1), C("cream", 5))
    cv.hline(10, 25, 3, C("white", 6))
    cv.hline(10, 25, 4, C("cream", 6))
    # FRP panel grid seams + blue water-level band + steel inspection ladder
    cv.hline(10, 25, 9, C("blue", 3))
    cv.hline(10, 25, 13, C("cream", 3))
    for px in (14, 20):
        cv.vline(px, 3, 16, C("cream", 3))
    cv.vline(16, 1, 18, C("steel", 2))
    cv.vline(18, 1, 18, C("steel", 2))
    for ly in range(3, 18, 3):
        cv.hline(16, 18, ly, C("steel", 4))

    # Rooftop Commercial AC Condenser Bank (3 units, x=31..51, y=12..30) + ducting
    cv.hline(28, 48, 11, C("steel", 4))
    cv.hline(28, 48, 12, C("steel", 2))
    draw_ac_unit(cv, 31, 14, w=10, h=8, rusty=False)
    draw_ac_unit(cv, 42, 14, w=10, h=8, rusty=False)
    draw_ac_unit(cv, 36, 23, w=11, h=8, rusty=False)

    # Front parapet cornice & deep shadow (y=34..38)
    cv.hline(5, 55, 34, C("cream", 6))
    cv.hline(5, 55, 35, C("cream", 4))
    cv.hline(4, 56, 36, C("stone", 2))
    cv.hline(4, 57, 37, C("stone", 0))
    cv.hline(5, 55, 38, C("cream", 2))

    # --- 5-STORY NARROW CREAM-TILE FACADE (x=4..56, y=39..142) ---
    for y in range(39, 142):
        for x in range(4, 56):
            if x in (4, 55):
                c = C("stone", 1)
            elif x in (5, 54):
                c = C("cream", 3)
            elif (x - 6) % 6 == 0:
                c = C("cream", 4)
            else:
                c = C("cream", 6) if (x < 44 and _hnoise(x, y, 223) > 70) else C("cream", 5)
            cv.p(x, y, c)

    # Floor divider spandrel bands (between 5F/4F/3F/2F/1F)
    for fy in (57, 76, 95, 115):
        cv.hline(5, 55, fy, C("cream", 3))
        cv.hline(5, 55, fy + 1, C("stone", 2))

    # Upper Floor Windows (5F: Karaoke, 4F: Bar, 3F: Salon, 2F: Dental Clinic)
    # Left narrow fire-escape access hatch on each floor (x=6..10) + main ribbon windows (x=13..51)
    floor_specs = [
        # (y0, y1, kind)
        (41, 54, "karaoke"),
        (60, 73, "bar"),
        (79, 92, "salon"),
        (98, 112, "dental"),
    ]
    for y0, y1, kind in floor_specs:
        # Fire-escape hatch & safety rail on left (避難器具)
        cv.box(6, y0 + 2, 10, y1, C("steel", 2), C("coolwhite", 4))
        cv.hline(6, 10, y1 - 3, C("red", 3))

        # 3-bay commercial window (x=13..51)
        cv.box(13, y0, 51, y1, C("steel", 1), C("glass", 1))
        for wy in range(y0 + 1, y1):
            for wx in range(14, 51):
                if wx in (25, 26, 38, 39):
                    cv.p(wx, wy, C("steel", 3) if wx in (25, 38) else C("steel", 1))
                    continue
                if kind == "karaoke":
                    # Colorful karaoke party rooms (pink / gold / purple-navy)
                    if wx < 25:
                        c = C("pink", 4) if wy > y0 + 4 else C("pink", 2)
                    elif wx < 38:
                        c = C("yellow", 4) if (wx + wy) % 3 != 0 else C("orange", 3)
                    else:
                        c = C("navy", 3) if wy < y0 + 6 else C("pink", 3)
                elif kind == "bar":
                    # Warm amber tavern glow + hanging lantern silhouettes
                    if wy < y0 + 4:
                        c = C("wood", 2)
                    elif (wx - 17) % 6 == 0 and wy < y0 + 8:
                        c = C("yellow", 5)
                    else:
                        c = C("orange", 4) if wy > y0 + 7 else C("orange", 3)
                elif kind == "salon":
                    # Chic bright airy hair salon + sheer curtain + plant
                    if wy > y1 - 4 and wx in (16, 17, 47, 48):
                        c = C("foliage", 4)
                    elif (wx + wy) % 7 == 0:
                        c = C("white", 6)
                    else:
                        c = C("glass", 5) if wy < y0 + 7 else C("cream", 5)
                else:
                    # Clean frosted blue-white dental clinic ("しか")
                    if wy >= (y0 + y1) // 2:
                        c = C("white", 6) if wy > (y0 + y1) // 2 else C("blue", 4)
                    else:
                        c = C("glass", 5) if (wx + wy) % 5 != 0 else C("glass", 6)
                cv.p(wx, wy, c)
        cv.hline(12, 52, y1 + 1, C("stone", 3))

    # --- 1F STREET LEVEL (y=117..142): CAFE + DIRECTORY LIGHTBOX + VESTIBULE (dx=2: x=32..47) ---
    # Left 1F Cozy Cafe Window & Green Awning (x=5..22, y=117..141)
    cv.rect(5, 117, 22, 121, C("green", 2))
    cv.hline(5, 22, 117, C("green", 4))
    for ax in range(5, 23, 2):
        cv.p(ax, 121, C("cream", 5))
    cv.box(6, 122, 21, 137, C("wood", 1), C("orange", 4))
    cv.rect(7, 123, 20, 129, C("yellow", 5))
    cv.hline(7, 20, 131, C("wood", 3))
    cv.rect(6, 137, 21, 141, C("brick", 2))
    # Tiny wooden A-frame cafe signboard (x=7..11, y=135..141)
    cv.box(7, 135, 11, 141, C("wood", 1), C("cedar", 4))
    cv.rect(8, 136, 10, 139, C("kuro", 1))
    cv.p(9, 137, C("cream", 5))

    # 1F Illuminated Tenant Directory Lightbox (案内板, x=23..30, y=119..139)
    cv.box(23, 119, 30, 139, C("steel", 1), C("white", 6))
    band_cols = [C("pink", 3), C("orange", 3), C("teal", 3), C("blue", 3), C("wood", 3)]
    for idx, bc in enumerate(band_cols):
        by = 121 + idx * 3
        cv.hline(25, 28, by, bc)
        cv.hline(25, 28, by + 1, C("coolwhite", 4))

    # Narrow Elevator & Stairway Vestibule at dx=2 (x=32..47, y=117..142)
    cv.box(31, 117, 48, 142, C("steel", 2), C("pavement", 1))
    cv.hline(32, 47, 118, C("steel", 5))
    # Bright vestibule ceiling LED strip
    cv.hline(34, 45, 120, C("yellow", 5))
    cv.hline(34, 45, 121, C("cream", 4))
    # Left half inside vestibule: ascending concrete stairs (x=33..38, y=124..139)
    for sy in range(124, 140):
        step_c = C("concrete", 4) if (sy - 124) % 3 == 0 else C("pavement", 2)
        cv.hline(33, 38, sy, step_c)
    # Right half inside vestibule: brushed stainless elevator door (x=40..46, y=123..140)
    cv.box(40, 123, 46, 140, C("steel", 1), C("steel", 4))
    cv.vline(43, 124, 139, C("steel", 2))
    cv.p(43, 122, C("orange", 4))
    # Vestibule threshold step centered on dx=2 (x=32..47, y=141..143)
    cv.hline(32, 47, 141, C("stone", 4))
    cv.hline(32, 47, 142, C("stone", 2))

    # Right 1F Pilaster w/ Stainless Tenant Mailboxes (集合ポスト, x=49..55, y=122..133)
    cv.box(49, 122, 54, 133, C("steel", 1), C("steel", 4))
    for my in range(124, 133, 3):
        cv.hline(50, 53, my, C("steel", 2))
    cv.vline(51, 123, 132, C("steel", 2))

    # --- VERTICAL STACK OF 5 PROJECTING SLEEVE SIGNS (袖看板, x=58..78, y=40..129) ---
    # Sign specs: (y0, border_c, fill_c, fg_c, shadow_c, tokens, start_x, gap)
    sleeve_signs = [
        # 5F: カラオケ (19px text: 4+1+4+1+4+1+4 = 19 -> x=59..77)
        (40, C("red", 1), C("pink", 3), C("yellow", 5), C("red", 0), ["カ4", "ラ4", "オ4", "ケ4"], 59, 1),
        # 4F: バル (14px text: 6+2+6 = 14 -> x=61..74)
        (59, C("navy", 0), C("navy", 2), C("orange", 5), C("navy", 0), ["バ", "ル"], 61, 2),
        # 3F: サロン (17px text: 5+1+5+1+5 = 17 -> x=60..76)
        (78, C("teal", 0), C("teal", 3), C("white", 6), C("teal", 1), ["サ", "ロ", "ン"], 60, 1),
        # 2F: しか (13px text: 5+2+6 = 13 -> x=62..74)
        (97, C("blue", 2), C("white", 6), C("blue", 2), C("coolwhite", 4), ["し", "か"], 62, 2),
        # 1F: カフェ (17px text: 5+1+5+1+5 = 17 -> x=60..76)
        (115, C("wood", 0), C("wood", 3), C("cream", 6), C("wood", 1), ["カ", "フ", "ェ"], 60, 1),
    ]
    for sy0, bdr, fill, fg, shd, toks, tx, gap in sleeve_signs:
        sy1 = sy0 + 13
        # Twin steel mounting brackets connecting building wall (x=56..58) to sign
        cv.hline(56, 58, sy0 + 2, C("kuro", 1))
        cv.hline(56, 58, sy0 + 3, C("steel", 3))
        cv.hline(56, 58, sy1 - 2, C("kuro", 1))
        cv.hline(56, 58, sy1 - 1, C("steel", 3))
        # Illuminated projecting sleeve lightbox (x=58..78, y=sy0..sy1) + 3/4 top thickness
        cv.hline(59, 78, sy0 - 1, C("steel", 4))
        cv.box(58, sy0, 78, sy1, bdr, fill)
        cv.vline(78, sy0, sy1, C("kuro", 1))
        cv.hline(59, 77, sy0 + 1, C("white", 5) if fill != C("white", 6) else C("blue", 4))
        draw_glyphs(cv, tx, sy0 + 4, toks, GLYPHS_6, fg=fg, shadow=shd, gap=gap)

    # Ground base & contact shadow (y=142..143)
    cv.hline(4, 59, 142, C("pavement", 2))
    cv.hline(32, 47, 142, C("stone", 3))
    cv.hline(5, 60, 143, C("asphalt", 0))

    return cv


# ==============================================================================
# 4. jp-ogv2-bld-house-katanagare-a.png (64x96, 4x6 tiles)
#    Modern Japanese 2F detached house (金属片流れ屋根): asymmetric single-slope
#    dark navy-charcoal galvalume standing-seam 3/4 roof w/ solar panels,
#    two-tone off-white & wood-grain siding, 2F balcony w/ laundry, slit windows,
#    red rectangular postbox & cedar front door (dx=2). ZERO curved tiles!
# ==============================================================================
def build_house_katanagare_a() -> Canvas:
    cv = Canvas(64, 96)

    def roof_top(x: int) -> int:
        return 2 + (x - 3) // 7

    def roof_front(x: int) -> int:
        return 25 + (x - 3) // 7

    # --- 2-TONE CERAMIC SIDING WALL BODY FIRST (below front eave down to y=92) ---
    # Right-side 3/4 wall depth (x=57..58)
    for x in range(5, 59):
        y_start = roof_front(x) + 1
        for y in range(y_start, 93):
            if x == 5:
                c = C("coolwhite", 1)
            elif x >= 57:
                c = C("wood", 1) if x == 58 else C("cedar", 1)
            elif y >= 90:
                # Concrete foundation plinth (基礎)
                c = C("concrete", 3) if y < 92 else C("concrete", 2)
            elif x < 31:
                # Off-white ceramic siding left volume
                if (y - 30) % 4 == 0:
                    c = C("coolwhite", 3)
                else:
                    c = C("white", 6) if x < 20 else C("white", 5)
            else:
                # Warm wood-grain ceramic siding right volume (housing dx=2 entrance)
                if x == 31:
                    c = C("cedar", 2)
                elif (y - 30) % 3 == 0:
                    c = C("cedar", 3)
                else:
                    c = C("cedar", 5) if _hnoise(x, y, 307) > 95 else C("cedar", 4)
            cv.p(x, y, c)

    # --- ASYMMETRIC SINGLE-SLOPE DARK GALVALUME STANDING-SEAM 3/4 ROOF (片流れ, y=2..34) ---
    for x in range(2, 61):
        yt = roof_top(x)
        yf = roof_front(x)
        for y in range(yt, yf + 1):
            if x in (2, 60) or y == yt:
                # Crisp sheet-metal rake / ridge flashing (破風・棟板金)
                c = C("steel", 4) if y == yt else C("kuro", 1)
            elif y == yt + 1:
                c = C("steel", 5)
            elif y == yf:
                c = C("kuro", 0)
            elif y == yf - 1:
                c = C("steel", 3)
            else:
                # Straight standing-seam galvalume ribs every 4px (NO curved tiles!)
                seam = (x - 3) % 4
                if seam == 0:
                    c = C("navy", 0)
                elif seam == 1:
                    c = C("navy", 2) if y < yt + 11 else C("kuro", 3)
                else:
                    c = C("kuro", 2) if (x + y) % 7 != 0 else C("navy", 1)
            cv.p(x, y, c)
        # Eave soffit shadow cast onto upper facade
        if 5 <= x <= 58:
            cv.p(x, yf + 1, C("kuro", 1))

    # Crystalline Rooftop Solar PV Panel Array (太陽光パネル, x=11..48, tilted with 片流れ slope!)
    for px in range(11, 49):
        py0 = roof_top(px) + 4
        py1 = py0 + 13
        for py in range(py0, py1 + 1):
            if px in (11, 48) or py in (py0, py1):
                c = C("steel", 5) if py == py0 or px == 11 else C("steel", 3)
            elif px in (23, 36) or py == py0 + 7:
                # Silver module grid dividers (2x3 solar array)
                c = C("coolwhite", 4)
            else:
                # Deep monocrystalline solar cells w/ sky glint
                diag = (px + py) % 9
                c = C("glass", 4) if diag == 0 else (C("blue", 3) if diag == 1 else C("navy", 2))
            cv.p(px, py, c)

    # --- 2F SLIM SLIT WINDOWS (x=9..21) & BALCONY WITH HANGING LAUNDRY (x=24..55) ---
    for sx in (9, 16):
        cv.box(sx, 34, sx + 4, 50, C("kuro", 1), C("glass", 2))
        cv.vline(sx + 1, 35, 49, C("glass", 5))
        cv.hline(sx, sx + 4, 51, C("coolwhite", 3))

    # 2F Balcony sliding glass door (x=27..50, y=36..51)
    cv.box(27, 36, 50, 51, C("kuro", 1), C("glass", 1))
    cv.vline(38, 36, 51, C("steel", 3))
    for wy in range(37, 50):
        for wx in range(28, 50):
            if wx == 38:
                continue
            if wx in (28, 29, 48, 49):
                cv.p(wx, wy, C("cream", 5))
            elif (wx + wy) % 6 == 0:
                cv.p(wx, wy, C("glass", 4))

    # Laundry pole (物干し竿, y=41) + colorful hanging laundry above balcony wall!
    cv.hline(26, 52, 41, C("steel", 5))
    # White shirt (x=29..33), pink towel (x=35..38), blue tee (x=40..44), yellow towel (x=46..49)
    cv.rect(29, 42, 33, 48, C("white", 6))
    cv.vline(33, 43, 48, C("coolwhite", 4))
    cv.rect(35, 42, 38, 47, C("pink", 4))
    cv.vline(38, 42, 47, C("pink", 3))
    cv.rect(40, 42, 44, 48, C("blue", 4))
    cv.vline(44, 43, 48, C("blue", 3))
    cv.rect(46, 42, 49, 47, C("yellow", 5))
    cv.vline(49, 42, 47, C("yellow", 3))

    # Modern 2F projecting balcony parapet box (x=24..55, y=49..59)
    cv.box(24, 49, 55, 59, C("coolwhite", 1), C("white", 5))
    cv.hline(24, 55, 49, C("steel", 5))
    cv.hline(25, 54, 50, C("white", 6))
    cv.hline(25, 54, 58, C("coolwhite", 3))
    cv.hline(25, 55, 60, C("kuro", 1))

    # --- 1F SLIT WINDOWS, COMPACT AC, RED POSTBOX & CEDAR DOOR AT dx=2 (x=32..47) ---
    # 3 modern horizontal slit windows on left off-white wall (x=9..23)
    for sy in (64, 70, 76):
        cv.box(9, sy, 23, sy + 3, C("kuro", 1), C("glass", 3))
        cv.hline(10, 22, sy + 1, C("glass", 5))
    # Compact white 1F AC outdoor unit on left base (x=9..20, y=82..90)
    draw_ac_unit(cv, 9, 82, w=12, h=9, rusty=False)

    # Flat minimalist metal entrance canopy at dx=2 (x=31..48, y=63..66)
    cv.box(31, 63, 48, 65, C("kuro", 0), C("kuro", 3))
    cv.hline(32, 47, 63, C("steel", 5))
    cv.hline(32, 47, 66, C("cedar", 1))
    cv.rect(39, 66, 40, 67, C("yellow", 5))

    # Insulated Cedar Front Door centered on dx=2 (x=35..45, y=67..90)
    cv.box(35, 67, 45, 90, C("wood", 0), C("cedar", 3))
    for dx in range(36, 45):
        c = C("cedar", 4) if dx % 2 == 0 else C("floorwood", 3)
        cv.vline(dx, 68, 89, c)
    # Slim frosted vision glass slit + brushed silver bar handle
    cv.vline(42, 70, 85, C("glass", 5))
    cv.vline(43, 70, 85, C("glass", 3))
    cv.vline(37, 76, 82, C("steel", 6))
    cv.p(37, 75, C("kuro", 1))
    cv.p(37, 83, C("kuro", 1))

    # Red Rectangular Postbox (赤い角型ポスト) on dark post beside door (x=27..32, y=74..92)
    cv.vline(29, 81, 92, C("kuro", 1))
    cv.vline(30, 81, 92, C("steel", 2))
    cv.box(27, 74, 32, 81, C("red", 1), C("red", 3))
    cv.hline(28, 31, 75, C("red", 4))
    cv.hline(28, 31, 76, C("white", 6))

    # Right narrow slit window & potted green bush (x=49..55)
    cv.box(50, 68, 54, 80, C("kuro", 1), C("glass", 3))
    cv.vline(51, 69, 79, C("glass", 5))
    draw_potted_weeds(cv, 52, 93, "brick", 313)

    # Grey granite entrance steps at dx=2 (x=32..47, y=91..94) + ground shadow
    cv.hline(5, 59, 93, C("pavement", 2))
    cv.hline(6, 60, 94, C("asphalt", 0))
    cv.box(32, 91, 47, 94, C("stone", 1), C("stone", 5))
    cv.hline(33, 46, 91, C("white", 5))
    cv.hline(33, 46, 93, C("stone", 4))

    return cv


# ==============================================================================
# 5. jp-ogv2-bld-house-box-siding-b.png (64x96, 4x6 tiles)
#    Contemporary Japanese cubic minimalist house: 3/4 flat dark-metal roof
#    parapet, interlocking charcoal-slate & warm-beige box volumes, square
#    casement windows, functional gatepost (機能門柱) & recessed wood entrance (dx=1).
# ==============================================================================
def build_house_box_siding_b() -> Canvas:
    cv = Canvas(64, 96)

    # --- LEFT/MAIN CHARCOAL-SLATE CUBIC BOX (x=4..56, y=4..92) ---
    # 3/4 Flat Dark-Metal Roof Parapet of main charcoal box (x=4..55, y=4..26)
    cv.box(4, 4, 55, 26, C("kuro", 0), C("kuro", 3))
    cv.hline(5, 54, 5, C("steel", 5))
    cv.box(7, 7, 52, 23, C("kuro", 1), C("asphalt", 3))
    for ry in range(8, 23):
        for rx in range(8, 52):
            if (rx - 8) % 8 == 0:
                cv.p(rx, ry, C("asphalt", 2))
            elif _hnoise(rx, ry, 401) > 165:
                cv.p(rx, ry, C("kuro", 3))
    # Low-profile metallic skylight hatch on charcoal roof deck (x=13..24, y=10..18)
    cv.box(13, 10, 24, 18, C("steel", 2), C("glass", 3))
    cv.hline(14, 23, 11, C("glass", 6))
    cv.hline(5, 54, 24, C("steel", 4))
    cv.hline(4, 55, 26, C("kuro", 0))

    # Left charcoal-slate ceramic panel facade (x=4..33, y=27..92)
    for y in range(27, 93):
        for x in range(4, 34):
            if x == 4:
                c = C("kuro", 0)
            elif y >= 90:
                c = C("concrete", 3) if y < 92 else C("concrete", 2)
            elif (y - 27) % 8 == 0 or (x - 4) % 10 == 0:
                c = C("kuro", 1)
            else:
                c = C("kuro", 3) if (x < 22 and _hnoise(x, y, 409) > 90) else C("kuro", 2)
            cv.p(x, y, c)

    # --- INTERLOCKING PROJECTING WARM-BEIGE CUBIC VOLUME ON RIGHT (x=33..59, y=9..92) ---
    # Vertical step-out shadow onto left charcoal wall (x=31..32, y=11..92)
    cv.vline(32, 11, 92, C("kuro", 0))
    cv.vline(59, 12, 93, C("stone", 1))

    # 3/4 Flat Dark-Metal Parapet Roof of projecting beige volume (x=33..58, y=9..30)
    cv.box(33, 9, 58, 30, C("kuro", 0), C("kuro", 3))
    cv.hline(34, 57, 10, C("steel", 5))
    cv.box(36, 12, 55, 27, C("kuro", 1), C("asphalt", 3))
    for rx in range(40, 53, 6):
        cv.vline(rx, 13, 26, C("asphalt", 2))
    cv.hline(34, 57, 28, C("steel", 5))
    cv.hline(33, 58, 30, C("stone", 1))

    # Warm-beige minimalist siding facade (x=33..58, y=31..92)
    for y in range(31, 93):
        for x in range(33, 59):
            if x in (33, 58):
                c = C("kinari", 1)
            elif y == 31:
                c = C("kinari", 2)
            elif y >= 90:
                c = C("concrete", 4) if y < 92 else C("concrete", 2)
            elif (y - 31) % 6 == 0:
                c = C("kinari", 3)
            else:
                c = C("cream", 6) if (x < 50 and _hnoise(x, y, 419) > 85) else C("kinari", 5)
            cv.p(x, y, c)

    # --- SQUARE CASEMENT WINDOWS (2F left, 2F right, 1F right) ---
    def draw_square_window(wx0: int, wy0: int, sz: int, frame: Color) -> None:
        wx1, wy1 = wx0 + sz - 1, wy0 + sz - 1
        cv.box(wx0, wy0, wx1, wy1, C("kuro", 0), frame)
        cv.box(wx0 + 1, wy0 + 1, wx1 - 1, wy1 - 1, frame, C("glass", 2))
        for wy in range(wy0 + 2, wy1 - 1):
            for wx in range(wx0 + 2, wx1 - 1):
                if (wx + wy) % 6 == 0:
                    cv.p(wx, wy, C("glass", 5))
                elif wy > wy1 - 4:
                    cv.p(wx, wy, C("cream", 4))
                else:
                    cv.p(wx, wy, C("glass", 1))
        cv.hline(wx0, wx1, wy1 + 1, C("stone", 2))

    # 2F Charcoal box square window (x=12..23, y=35..46) + 2 accent mini squares
    draw_square_window(12, 35, 12, C("steel", 5))
    draw_square_window(12, 50, 5, C("steel", 4))
    draw_square_window(19, 50, 5, C("steel", 4))
    # 2F & 1F Warm-beige box aligned square casement windows (x=40..51)
    draw_square_window(40, 37, 12, C("kuro", 2))
    draw_square_window(40, 64, 12, C("kuro", 2))

    # --- RECESSED WARM-WOOD ENTRANCE ALCOVE AT dx=1 (x=16..31, y=61..92) ---
    cv.box(15, 61, 31, 91, C("kuro", 0), C("cedar", 4))
    # Deep recessed timber soffit & side cheek shadow
    cv.rect(16, 62, 30, 65, C("wood", 2))
    cv.vline(16, 62, 90, C("wood", 2))
    cv.rect(22, 63, 24, 64, C("yellow", 5))
    for wy in range(66, 91):
        for wx in range(17, 31):
            cv.p(wx, wy, C("cedar", 5) if wy % 3 != 0 else C("cedar", 3))

    # Minimalist flush walnut/cedar door (x=19..28, y=67..90)
    cv.box(19, 67, 28, 90, C("wood", 0), C("wood", 4))
    for dx in range(20, 28):
        cv.vline(dx, 68, 89, C("wood", 5) if dx % 2 == 0 else C("wood", 3))
    cv.vline(26, 76, 82, C("kuro", 0))
    cv.vline(25, 76, 82, C("steel", 4))

    # Charcoal tile porch steps centered on dx=1 (x=16..31, y=91..94)
    cv.box(16, 91, 31, 94, C("pavement", 0), C("pavement", 3))
    cv.hline(17, 30, 91, C("pavement", 5))

    # --- FUNCTIONAL GATEPOST (機能門柱, x=9..13, y=70..93) BESIDE ENTRANCE ---
    cv.rect(9, 70, 13, 93, C("kuro", 1))
    cv.vline(10, 71, 92, C("cedar", 4))
    # Top LED porch lamp + silver nameplate + intercom lens + integrated parcel/mail box
    cv.hline(9, 13, 70, C("yellow", 5))
    cv.hline(11, 12, 74, C("white", 6))
    cv.p(11, 77, C("glass", 5))
    cv.box(10, 80, 13, 87, C("kuro", 0), C("steel", 4))
    cv.hline(11, 12, 81, C("white", 6))

    # Minimalist white gravel & architectural grass planter strip on right (x=36..55, y=87..93)
    cv.box(36, 89, 55, 93, C("stone", 2), C("stone", 6))
    for gx in (39, 44, 49, 53):
        cv.vline(gx, 85, 89, C("foliage", 4))
        cv.p(gx - 1, 87, C("foliage", 3))
        cv.p(gx + 1, 86, C("foliage", 5))

    # Ground line & contact shadow (y=93..95)
    cv.hline(4, 59, 93, C("pavement", 2))
    cv.hline(17, 30, 93, C("pavement", 4))
    cv.hline(5, 60, 94, C("asphalt", 0))

    return cv


# ==============================================================================
# 6. jp-ogv2-bld-kyosho-3f.png (48x112, 3x7 tiles)
#    Urban Tokyo 3F narrow 狭小住宅 ("pencil house"): 3/4 sloped silver-metal
#    roof, 3F & 2F compact glass-railing balconies w/ AC unit, and 1F built-in
#    open carport bay sheltering nose of a white kei-car beside narrow door (dx=2).
# ==============================================================================
def build_kyosho_3f() -> Canvas:
    cv = Canvas(48, 112)

    # Right-side 3/4 return wall edge (x=44..45, y=8..110)
    cv.rect(44, 8, 45, 110, C("coolwhite", 1))
    cv.vline(45, 9, 110, C("kuro", 1))

    # --- 3/4 SLOPED SILVER-METAL GALVALUME ROOF (y=2..30, ZERO curved tiles!) ---
    for y in range(2, 31):
        inset = (30 - y) // 9
        x0 = 2 + inset
        x1 = 44 - inset
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                c = C("steel", 1)
            elif y == 2:
                c = C("steel", 2)
            elif y in (3, 4):
                c = C("white", 6) if y == 3 else C("steel", 5)
            elif y == 30:
                c = C("kuro", 1)
            elif y == 29:
                c = C("steel", 3)
            else:
                # Crisp standing-seam silver galvalume sheet ribs every 4px
                seam = (x - 3) % 4
                if seam == 0:
                    c = C("steel", 3)
                elif seam == 1:
                    c = C("white", 6) if y < 16 else C("coolwhite", 5)
                else:
                    c = C("coolwhite", 4) if y < 21 else C("steel", 5)
            cv.p(x, y, c)

    # Low-profile rooftop vent cap (x=31..37, y=7..12)
    cv.box(31, 7, 37, 11, C("steel", 2), C("steel", 6))
    cv.hline(32, 36, 12, C("steel", 3))

    # --- 3F & 2F NARROW MODERN SIDING FACADE (x=3..43, y=31..82) ---
    for y in range(31, 83):
        for x in range(3, 44):
            if x in (3, 43):
                c = C("kuro", 1)
            elif x in (4, 42):
                c = C("kuro", 2)
            elif (y - 31) % 4 == 0:
                c = C("coolwhite", 3)
            else:
                c = C("white", 5) if x < 34 else C("coolwhite", 4)
            cv.p(x, y, c)

    # 3F Sliding Window (x=8..36, y=34..47) + Compact Glass-Railing Balcony (x=5..41, y=45..54)
    cv.box(8, 34, 36, 47, C("kuro", 1), C("glass", 1))
    cv.vline(22, 34, 47, C("steel", 4))
    for wy in range(35, 46):
        for wx in range(9, 36):
            if wx == 22:
                continue
            if wx in (9, 10, 34, 35):
                cv.p(wx, wy, C("cream", 5))
            elif (wx + wy) % 6 == 0:
                cv.p(wx, wy, C("glass", 4))
    # 3F Tempered frosted cyan-glass balcony railing
    cv.hline(5, 41, 45, C("steel", 6))
    cv.box(5, 46, 41, 53, C("steel", 3), C("glass", 4))
    for bx in range(6, 41):
        for by in range(47, 53):
            if bx in (17, 29):
                cv.p(bx, by, C("steel", 4))
            elif (bx + by) % 5 == 0:
                cv.p(bx, by, C("glass", 6))
            else:
                cv.p(bx, by, C("teal", 4) if by > 49 else C("glass", 5))
    cv.hline(5, 41, 54, C("steel", 2))
    cv.hline(4, 42, 55, C("kuro", 1))

    # 2F Living Room Window (x=7..28, y=58..72) + Outdoor AC Unit (x=30..40, y=65..73)
    cv.box(7, 58, 28, 72, C("kuro", 1), C("orange", 3))
    cv.vline(17, 58, 72, C("steel", 4))
    for wy in range(59, 71):
        for wx in range(8, 28):
            if wx == 17:
                continue
            c = C("yellow", 5) if wy < 65 else C("orange", 4)
            if (wx + wy) % 7 == 0:
                c = C("white", 6)
            cv.p(wx, wy, c)
    draw_ac_unit(cv, 30, 64, w=11, h=9, rusty=False)

    # 2F Frosted Glass-Railing Balcony (x=5..41, y=71..79) + strong structural lintel beam (y=80..83)
    cv.hline(5, 41, 71, C("steel", 6))
    for by in range(72, 79):
        for bx in range(5, 42):
            if bx in (5, 17, 29, 41):
                c = C("steel", 3)
            elif bx >= 30 and by <= 74:
                # Subtle silhouette of AC unit behind frosted glass!
                c = C("glass", 3)
            elif (bx + by) % 5 == 0:
                c = C("glass", 6)
            else:
                c = C("glass", 5) if by < 76 else C("teal", 4)
            cv.p(bx, by, c)
    cv.hline(5, 41, 79, C("steel", 2))
    cv.rect(3, 80, 43, 83, C("kuro", 2))
    cv.hline(3, 43, 80, C("steel", 4))
    cv.hline(3, 43, 83, C("kuro", 0))

    # --- 1F BUILT-IN OPEN CARPORT BAY (x=3..31) + KEI-CAR + NARROW DOOR AT dx=2 (x=32..44) ---
    # Left RC pier (x=3..5) & center divider pier (x=30..32)
    cv.box(3, 84, 5, 110, C("kuro", 1), C("concrete", 4))
    cv.box(30, 84, 32, 110, C("kuro", 1), C("concrete", 4))
    # Slim red postbox & intercom on center divider pier
    cv.p(31, 92, C("glass", 5))
    cv.rect(30, 95, 32, 99, C("red", 3))
    cv.p(31, 96, C("white", 6))

    # Open Carport Interior Shadow & Overhead Rolled Shutter Hood (x=6..29, y=84..110)
    cv.rect(6, 84, 29, 86, C("steel", 3))
    cv.hline(6, 29, 86, C("steel", 1))
    cv.rect(6, 87, 29, 108, C("asphalt", 0))
    cv.hline(12, 23, 87, C("yellow", 4))
    cv.rect(6, 107, 29, 111, C("pavement", 2))

    # NOSE OF COMPACT BOXY WHITE KEI-CAR (軽自動車, x=8..27, y=89..109) INSIDE CARPORT!
    # 3/4 white roof top + dark windshield + side mirrors
    cv.hline(11, 24, 89, C("white", 6))
    cv.hline(10, 25, 90, C("white", 5))
    cv.box(9, 91, 26, 96, C("kuro", 1), C("glass", 1))
    for wy in range(92, 96):
        for wx in range(10, 26):
            if (wx + wy) % 5 == 0:
                cv.p(wx, wy, C("glass", 5))
            elif wx < 15:
                cv.p(wx, wy, C("glass", 2))
    cv.p(7, 94, C("white", 5))
    cv.p(8, 94, C("kuro", 1))
    cv.p(27, 94, C("kuro", 1))
    cv.p(28, 94, C("white", 5))
    # Boxy short white kei-car hood (x=8..27, y=97..100)
    cv.box(8, 97, 27, 100, C("coolwhite", 2), C("white", 6))
    cv.hline(9, 26, 100, C("coolwhite", 4))
    # Front bumper, rectangular LED headlights, grille & YELLOW KEI LICENSE PLATE!
    cv.box(8, 101, 27, 106, C("kuro", 1), C("white", 5))
    cv.rect(9, 101, 12, 103, C("glass", 6))
    cv.rect(23, 101, 26, 103, C("glass", 6))
    cv.rect(13, 101, 22, 103, C("kuro", 1))
    cv.hline(14, 21, 102, C("steel", 4))
    # Signature Japanese yellow kei-car plate (黄色ナンバー, x=13..17, y=104..106)
    cv.rect(13, 104, 17, 106, C("yellow", 5))
    cv.p(14, 105, C("kuro", 1))
    cv.p(16, 105, C("kuro", 1))
    cv.rect(19, 105, 24, 106, C("kuro", 1))
    # Front tires & dark chassis contact shadow (y=107..109)
    cv.rect(8, 107, 11, 109, C("kuro", 0))
    cv.rect(24, 107, 27, 109, C("kuro", 0))
    cv.hline(12, 23, 108, C("asphalt", 0))

    # Narrow Front Door at dx=2 (x=33..43, y=84..110)
    cv.rect(33, 84, 43, 109, C("coolwhite", 3))
    cv.p(38, 85, C("yellow", 5))
    cv.box(34, 87, 42, 108, C("wood", 0), C("cedar", 3))
    for dx in range(35, 42):
        cv.vline(dx, 88, 107, C("cedar", 4) if dx % 2 == 0 else C("wood", 4))
    cv.vline(39, 90, 103, C("glass", 5))
    cv.vline(36, 96, 100, C("steel", 6))

    # Entrance stone step centered in dx=2 (x=32..45, y=109..111) + driveway apron
    cv.hline(3, 45, 110, C("pavement", 3))
    cv.hline(4, 46, 111, C("asphalt", 0))
    cv.box(32, 109, 44, 111, C("stone", 1), C("stone", 5))
    cv.hline(33, 43, 109, C("white", 5))

    return cv


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    targets = [
        ("jp-ogv2-bld-shutter-sign.png", build_shutter_sign),
        ("jp-ogv2-bld-shutter-tenanto.png", build_shutter_tenanto),
        ("jp-ogv2-bld-zakkyo-5f.png", build_zakkyo_5f),
        ("jp-ogv2-bld-house-katanagare-a.png", build_house_katanagare_a),
        ("jp-ogv2-bld-house-box-siding-b.png", build_house_box_siding_b),
        ("jp-ogv2-bld-kyosho-3f.png", build_kyosho_3f),
    ]

    passed = 0
    failed = False
    print(
        f"{'Sprite':<36} {'Dim':<9} {'Opaque':>7} {'Colors':>6} "
        f"{'PV':>4} {'AV':>4} {'Black':>5} {'Status'}"
    )
    print("-" * 88)
    for filename, builder in targets:
        out_path = OUT_DIR / filename
        cv = builder()
        cv.save(out_path)
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        if rep.ok:
            passed += 1
            status = "PASS"
        else:
            failed = True
            status = f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{filename:<36} {f'{rep.width}x{rep.height}':<9} "
            f"{rep.opaque_pixels:>7} {rep.unique_colors:>6} "
            f"{rep.palette_violations:>4} {rep.alpha_violations:>4} "
            f"{rep.pure_black_pixels:>5} {status}"
        )
        print(f"  sha256: {rep.pixel_sha256}")

    print("-" * 88)
    print(f"Summary: {passed}/{len(targets)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
