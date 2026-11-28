#!/usr/bin/env python3
"""Worker OGv2 P4-02: Japanese Kana-signboard fresh-produce, grocery & dagashiya shopfronts.

Pure 1-Pass Carbon Medium pixel architect script generating 6 authentic 16px-grid 3/4 top-down
Japanese neighborhood & shotengai shopfronts into `tiledata/jp-city/ogv2-phase4-jp/pieces/`
using the locked `fable-city.json` palette (pv=0, av=0, pure_black=0, zero English).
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

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


class PaletteBank:
    """Strict wrapper around fable-city.json color ramps (zero off-palette or #000000 pixels)."""

    def __init__(self, path: Path) -> None:
        raw = json.loads(path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        for name, hex_list in raw["ramps"].items():
            ramp: list[RGBA] = []
            for h in hex_list:
                s = h.strip()
                rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
                if rgb == (0, 0, 0):
                    raise ValueError(f"Pure black forbidden in ramp {name}")
                ramp.append((rgb[0], rgb[1], rgb[2], 255))
            self.ramps[name] = ramp

    def c(self, ramp: str, idx: int) -> RGBA:
        r = self.ramps[ramp]
        return r[max(0, min(len(r) - 1, idx))]


class Canvas:
    """Deterministic binary-alpha pixel canvas locked to PaletteBank colors."""

    def __init__(self, width: int, height: int) -> None:
        self.w = width
        self.h = height
        self.buf: list[list[RGBA]] = [[TRANSPARENT for _ in range(width)] for _ in range(height)]

    def px(self, x: int, y: int, color: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = color

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, color: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, color)

    def vline(self, x: int, y0: int, y1: int, color: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, color)

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, color)

    def box(self, x0: int, y0: int, x1: int, y1: int, border: RGBA, fill: RGBA | None = None) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.buf for px in row]
        im.putdata(flat)
        im.save(path, format="PNG")


# ---------------------------------------------------------------------------
# Crisp Japanese Hiragana & Katakana pixel glyphs (11px tall, zero English)
# ---------------------------------------------------------------------------
KANA_GLYPHS: dict[str, list[str]] = {
    "や": [
        "..##....##.",
        "..##.....##",
        "..##.......",
        "#########..",
        "#..##....##",
        "...##....##",
        "...##....##",
        "....##..##.",
        "....##.##..",
        "....##.....",
        ".....##....",
    ],
    "お": [
        "...##......",
        "...##...##.",
        "#######..##",
        "...##......",
        "...##......",
        "..#######..",
        ".#####..##.",
        "##.##....##",
        "##.##....##",
        ".####...##.",
        "......###..",
    ],
    "さ": [
        "....##.....",
        "....##.....",
        ".#########.",
        ".###.##....",
        ".....##....",
        "......##...",
        "....####...",
        ".##........",
        ".##........",
        "..###...##.",
        "...######..",
    ],
    "か": [
        "...##......",
        "...##......",
        "...##...##.",
        "#######..##",
        "..##..##.##",
        "..##..##.##",
        ".##...##..#",
        ".##...##...",
        "##....##...",
        "##..####...",
        "....###....",
    ],
    "な": [
        "..##.......",
        "..##...###.",
        "######...##",
        "..##.......",
        ".##...##...",
        ".##...##...",
        "##....##...",
        "##..#####..",
        "...##.##...",
        "...##.#####",
        "....####...",
    ],
    "に": [
        ".##........",
        ".##........",
        "##...#####.",
        "##......##.",
        "##.........",
        "##.........",
        "##.........",
        "##...##....",
        "##..##.....",
        ".##..######",
        ".##...#####",
    ],
    "く": [
        "......##..",
        ".....###..",
        "....##....",
        "...##.....",
        "..##......",
        ".###......",
        "..###.....",
        "...###....",
        "....###...",
        ".....###..",
        "......###.",
    ],
    "パ": [
        ".........##.",
        "........#..#",
        "...##...#..#",
        "...##....##.",
        "..##..##....",
        "..##..###...",
        ".##....###..",
        ".##.....###.",
        "##.......###",
        "##........##",
        "..........##",
    ],
    "ン": [
        "...........",
        ".###.......",
        "..###....##",
        "........###",
        ".......###.",
        "......###..",
        ".....###...",
        "...####....",
        ".#####.....",
        ".###.......",
        "...........",
    ],
    "だ": [
        "..##....#.#.",
        "..##....#.#.",
        "######...#.#",
        "..##........",
        ".##..#####..",
        ".##.....##..",
        ".##.........",
        "##...##.....",
        "##..##......",
        "##...######.",
        "#.....#####.",
    ],
    "が": [
        "...##....#.#",
        "...##....#.#",
        "...##.......",
        "#######.##..",
        "..##..##.##.",
        "..##..##.##.",
        ".##...##..#.",
        ".##...##....",
        "##....##....",
        "##..####....",
        "....###.....",
    ],
    "し": [
        "..##......",
        "..##......",
        "..##......",
        "..##......",
        "..##......",
        "..##......",
        "..##....##",
        "..##...###",
        "..###..##.",
        "...#####..",
        "....###...",
    ],
    "け": [
        ".......##..",
        ".##....##..",
        ".##....##..",
        "##..#######",
        "##.....##..",
        "##.....##..",
        "##.....##..",
        "##.....##..",
        ".##...##...",
        ".###..##...",
        ".....##....",
    ],
}

# Mini 5x5 vertical Kana glyphs for small side袖看板 on sake store
MINI_KANA: dict[str, list[str]] = {
    "さ": [
        "..#..",
        "#####",
        "...#.",
        ".#...",
        "..###",
    ],
    "け": [
        "#..#.",
        "#.###",
        "#..#.",
        "#..#.",
        "..#..",
    ],
}


def _validate_glyphs() -> None:
    for ch, rows in KANA_GLYPHS.items():
        w = len(rows[0])
        assert len(rows) == 11, f"Glyph {ch} height != 11"
        for r in rows:
            assert len(r) == w, f"Glyph {ch} jagged row width"


def kana_width(text: str, gap: int = 2) -> int:
    return sum(len(KANA_GLYPHS[ch][0]) for ch in text) + gap * max(0, len(text) - 1)


def draw_kana(
    cv: Canvas,
    text: str,
    x0: int,
    y0: int,
    fg_top: RGBA,
    fg_bot: RGBA,
    shadow: RGBA,
    *,
    gap: int = 2,
) -> None:
    """Render crisp Japanese Kana with 1px bottom-right drop shadow and subtle vertical sheen."""
    cx = x0
    for ch in text:
        rows = KANA_GLYPHS[ch]
        gh = len(rows)
        gw = len(rows[0])
        for ry, row in enumerate(rows):
            for rx, cell in enumerate(row):
                if cell == "#":
                    cv.px(cx + rx + 1, y0 + ry + 1, shadow)
                    cv.px(cx + rx, y0 + ry + 1, shadow)
        for ry, row in enumerate(rows):
            fg = fg_top if ry < gh // 2 else fg_bot
            for rx, cell in enumerate(row):
                if cell == "#":
                    cv.px(cx + rx, y0 + ry, fg)
        cx += gw + gap


# ---------------------------------------------------------------------------
# Shared Japanese architectural helpers (3/4 roofs, downspouts, signs, props)
# ---------------------------------------------------------------------------
def draw_ground_apron(cv: Canvas, pal: PaletteBank, x0: int, x1: int, y_base: int) -> None:
    """Draw grounded sidewalk threshold and bottom-right 3/4 contact shadow."""
    cv.rect(x0 + 2, y_base - 1, min(cv.w - 1, x1 + 2), y_base, pal.c("asphalt", 0))
    cv.rect(x0, y_base - 3, x1, y_base - 1, pal.c("pavement", 2))
    cv.hline(x0, x1, y_base - 3, pal.c("pavement", 4))
    for gx in range(x0 + 6, x1 - 3, 8):
        cv.vline(gx, y_base - 3, y_base - 1, pal.c("pavement", 1))
    # Subtle 1px right-side building cast shadow along right flank
    if x1 + 1 < cv.w:
        cv.vline(x1 + 1, y_base - 28, y_base, pal.c("pavement", 0))


def draw_downspout(cv: Canvas, pal: PaletteBank, x: int, y0: int, y1: int, *, ramp: str = "steel") -> None:
    """Draw Japanese rainwater downspout pipe (雨樋) with mounting bands."""
    for y in range(y0, y1 + 1):
        is_band = (y - y0) % 12 == 3
        if is_band:
            cv.px(x, y, pal.c(ramp, 2))
            cv.px(x + 1, y, pal.c(ramp, 0))
        else:
            cv.px(x, y, pal.c(ramp, 5))
            cv.px(x + 1, y, pal.c(ramp, 2))
    # Collector funnel at eave top
    cv.hline(x - 1, x + 1, y0, pal.c(ramp, 4))
    cv.hline(x - 1, x + 1, y0 + 1, pal.c(ramp, 1))


def draw_standing_seam_roof(
    cv: Canvas,
    pal: PaletteBank,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    ramp: str = "midori",
    seam_step: int = 5,
    weathered: bool = False,
) -> None:
    """Draw 3/4 pitched Japanese standing-seam / corrugated metal roof (瓦棒・トタン屋根)."""
    c0 = pal.c(ramp, 0)
    c1 = pal.c(ramp, 1)
    c2 = pal.c(ramp, 2)
    c3 = pal.c(ramp, 3)
    c4 = pal.c(ramp, 4)
    c5 = pal.c(ramp, 5)
    c6 = pal.c(ramp, 6)

    # Stepped ridge flashing cap (top 3px, chamfered corners for organic silhouette)
    cv.hline(x0 + 1, x1 - 1, y0, c0)
    cv.hline(x0 + 1, x1 - 1, y0 + 1, c6)
    cv.hline(x0, x1, y0 + 2, c4)
    cv.hline(x0, x1, y0 + 3, c1)
    for rx in range(x0 + 3, x1 - 2, seam_step):
        cv.px(rx, y0 + 1, c3)
        cv.px(rx + 1, y0 + 2, c6)
    # Ridge end-cap blocks
    cv.rect(x0 + 1, y0, x0 + 3, y0 + 2, c5)
    cv.rect(x1 - 3, y0, x1 - 1, y0 + 2, c3)
    cv.px(x0, y0 + 1, c0)
    cv.px(x1, y0 + 1, c0)

    # Sloped 3/4 metal deck with vertical standing seams and horizontal sheet laps
    for y in range(y0 + 4, y1 - 2):
        rel_y = y - (y0 + 4)
        span = max(1, (y1 - 3) - (y0 + 4))
        grad = 4 if rel_y < span // 3 else (3 if rel_y < (2 * span) // 3 else 2)
        is_lap = rel_y in (8, 16)
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                cv.px(x, y, c0)
                continue
            phase = (x - x0) % seam_step
            hval = (x * 7 + y * 13) % 23
            if phase == 0:
                col = c5 if rel_y < span // 2 else c4
            elif phase == 1:
                col = c1
            elif is_lap:
                col = c1 if phase % 2 == 0 else c2
            else:
                col = pal.c(ramp, grad)
                if hval == 0:
                    col = pal.c(ramp, min(6, grad + 1))
                elif hval == 1:
                    col = pal.c(ramp, max(1, grad - 1))
                if weathered and hval in (4, 5):
                    col = pal.c("cha", 4 if rel_y < 10 else 3)
                elif weathered and hval == 9:
                    col = pal.c("moss", 2)
            cv.px(x, y, col)

    # Eave drip edge + rain gutter
    cv.hline(x0, x1, y1 - 2, c5)
    cv.hline(x0, x1, y1 - 1, pal.c("steel", 3))
    cv.hline(x0, x1, y1, c0)
    for bx in range(x0 + 4, x1 - 3, 6):
        cv.px(bx, y1 - 1, pal.c("steel", 5))


def draw_kawara_tile_roof(
    cv: Canvas,
    pal: PaletteBank,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    ramp: str = "ibushi",
    moss_accents: bool = True,
) -> None:
    """Draw authentic 3/4 Japanese clay tile roof (いぶし瓦 / 陶器瓦) with oni-gawara finials."""
    c0 = pal.c(ramp, 0)
    c1 = pal.c(ramp, 1)
    c2 = pal.c(ramp, 2)
    c3 = pal.c(ramp, 3)
    c4 = pal.c(ramp, 4)
    c5 = pal.c(ramp, 5)
    c6 = pal.c(ramp, 6)

    # Main ridge course (棟瓦)
    cv.hline(x0 + 4, x1 - 4, y0 + 1, c0)
    cv.hline(x0 + 4, x1 - 4, y0 + 2, c6)
    cv.hline(x0 + 4, x1 - 4, y0 + 3, c3)
    for sx in range(x0 + 6, x1 - 5, 5):
        cv.px(sx, y0 + 2, c2)
    cv.hline(x0 + 1, x1 - 1, y0 + 4, c1)

    # Left & right Oni-gawara ridge finials (鬼瓦) protruding 1px higher for silhouette
    for ox in (x0 + 1, x1 - 4):
        cv.box(ox, y0, ox + 3, y0 + 4, c0, c3)
        cv.hline(ox + 1, ox + 2, y0 + 1, c6)
        cv.px(ox + 1, y0 + 2, pal.c("yellow", 4) if ramp == "ibushi" else c5)

    # Scalloped 3/4 tile courses (4px course height x 4px column wave)
    for y in range(y0 + 5, y1 - 2):
        ry = y - (y0 + 5)
        course_row = ry % 4
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                cv.px(x, y, c0)
                continue
            col_phase = (x - x0) % 4
            jitter = ((x // 4) * 5 + (ry // 4) * 11) % 13
            if course_row == 3:
                # Tile lip shadow line
                col = c1 if col_phase in (1, 2) else c0
            elif col_phase == 0:
                col = c5 if course_row == 0 else c4
            elif col_phase == 1:
                col = c6 if (course_row == 0 and jitter < 4) else (c4 if course_row < 2 else c3)
            elif col_phase == 2:
                col = c3 if course_row < 2 else c2
            else:
                col = c1
            if moss_accents and jitter == 0 and course_row in (2, 3) and ry > 8:
                col = pal.c("moss", 3 if col_phase < 2 else 2)
            cv.px(x, y, col)

    # Scalloped eave nose tiles (軒先瓦)
    for x in range(x0, x1 + 1):
        if x in (x0, x1):
            cv.px(x, y1 - 2, c0)
            cv.px(x, y1 - 1, c0)
        else:
            p = (x - x0) % 4
            cv.px(x, y1 - 2, c6 if p in (0, 1) else c2)
            cv.px(x, y1 - 1, c3 if p in (0, 1) else c0)
    cv.hline(x0, x1, y1, c0)


def draw_signband_box(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    outer: RGBA,
    trim_hi: RGBA,
    trim_lo: RGBA,
    bg_hi: RGBA,
    bg_mid: RGBA,
    bg_lo: RGBA,
) -> None:
    """Draw framed Japanese shop signband with bevel trim and subtle diagonal sheen."""
    cv.box(x0, y0, x1, y1, outer)
    cv.hline(x0 + 1, x1 - 1, y0 + 1, trim_hi)
    cv.hline(x0 + 1, x1 - 1, y1 - 1, trim_lo)
    cv.vline(x0 + 1, y0 + 1, y1 - 1, trim_hi)
    cv.vline(x1 - 1, y0 + 1, y1 - 1, trim_lo)

    for y in range(y0 + 2, y1 - 1):
        for x in range(x0 + 2, x1 - 1):
            d = (x + y * 2) % 17
            if y == y0 + 2:
                col = bg_hi if d < 11 else bg_mid
            elif y == y1 - 2:
                col = bg_lo
            elif d in (2, 3):
                col = bg_hi
            elif d in (12, 13):
                col = bg_lo
            else:
                col = bg_mid
            cv.px(x, y, col)


# ---------------------------------------------------------------------------
# 1. jp-ogv2-bld-yaoya.png (64x96, 4x6 tiles): Shotengai Greengrocer (やおや, dx=1..2)
# ---------------------------------------------------------------------------
def build_yaoya(pal: PaletteBank) -> Canvas:
    cv = Canvas(64, 96)
    draw_ground_apron(cv, pal, 2, 61, 95)

    # 3/4 Weathered Green-Patina Standing-Seam Metal Roof (y=1..28)
    draw_standing_seam_roof(cv, pal, 1, 1, 62, 28, ramp="midori", seam_step=5, weathered=False)

    # Rooftop galvanized rotary turbine vent (ベンチレーター) on upper-left (x=11..19, y=4..14)
    cv.rect(13, 10, 22, 15, pal.c("midori", 0))  # roof shadow
    cv.box(11, 5, 18, 12, pal.c("steel", 0), pal.c("steel", 3))
    cv.hline(12, 17, 4, pal.c("steel", 0))
    cv.hline(12, 17, 5, pal.c("steel", 6))
    for vx in range(12, 18, 2):
        cv.vline(vx, 6, 9, pal.c("steel", 5))
        cv.vline(vx + 1, 6, 9, pal.c("steel", 1))
    cv.rect(13, 10, 16, 13, pal.c("steel", 2))
    cv.hline(12, 17, 13, pal.c("steel", 0))

    # 2F Warm Mortar Residence Wall (y=29..50, x=2..61)
    for y in range(29, 51):
        for x in range(2, 62):
            if x in (2, 61):
                cv.px(x, y, pal.c("stone", 1))
            elif y <= 30:
                cv.px(x, y, pal.c("cream", 1 if y == 29 else 2))
            elif x == 3:
                cv.px(x, y, pal.c("cream", 6))
            elif x >= 59:
                cv.px(x, y, pal.c("cream", 2))
            else:
                v = (x * 7 + y * 13) % 19
                cv.px(x, y, pal.c("cream", 5 if v < 5 else (3 if v == 8 else 4)))

    # 2F Residence Sliding Window (x=13..45, y=32..45)
    cv.box(13, 32, 45, 45, pal.c("steel", 0), pal.c("glass", 1))
    cv.box(14, 33, 44, 44, pal.c("steel", 4))
    cv.vline(29, 33, 44, pal.c("steel", 4))
    cv.vline(28, 33, 44, pal.c("steel", 1))
    # Warm curtains & glass reflection inside 2F window
    for wx0, wx1 in ((15, 27), (30, 43)):
        cv.rect(wx0, 34, wx1, 37, pal.c("straw", 4))
        cv.hline(wx0, wx1, 34, pal.c("straw", 5))
        cv.rect(wx0, 38, wx1, 43, pal.c("glass", 2))
        cv.px(wx0 + 1, 39, pal.c("glass", 5))
        cv.px(wx0 + 2, 40, pal.c("glass", 4))
    # Window sill + 2 small potted greens on left sill
    cv.hline(12, 46, 46, pal.c("stone", 5))
    cv.hline(12, 46, 47, pal.c("stone", 1))

    # Authentic 2F Japanese Laundry Pole (物干し竿, x=7..52, y=37) + Hanging Laundry!
    # Iron wall brackets
    cv.vline(9, 35, 40, pal.c("steel", 1))
    cv.vline(50, 35, 40, pal.c("steel", 1))
    # Bamboo/steel laundry pole across front of window
    cv.hline(7, 52, 37, pal.c("teal", 4))
    cv.hline(7, 52, 38, pal.c("steel", 1))
    # Hanging white towel (x=15..20, y=38..44)
    cv.rect(16, 39, 21, 45, pal.c("stone", 2))  # shadow
    cv.box(15, 38, 20, 44, pal.c("white", 2), pal.c("white", 6))
    cv.hline(16, 19, 43, pal.c("blue", 4))
    # Hanging sky-blue T-shirt (x=24..32, y=38..45)
    cv.rect(25, 40, 33, 46, pal.c("glass", 0))
    cv.rect(24, 39, 32, 41, pal.c("blue", 4))  # sleeves
    cv.rect(26, 38, 30, 45, pal.c("blue", 5))
    cv.hline(27, 29, 38, pal.c("blue", 2))  # collar
    # Hanging yellow towel (x=36..41, y=38..44)
    cv.box(36, 38, 41, 44, pal.c("yellow", 1), pal.c("yellow", 5))
    cv.hline(37, 40, 42, pal.c("orange", 4))
    # Hanging pink hand cloth (x=44..48, y=38..43)
    cv.box(44, 38, 48, 43, pal.c("pink", 1), pal.c("pink", 4))
    cv.hline(45, 47, 39, pal.c("pink", 5))

    # Crisp Hiragana `やおや` Signband (x=3..57, y=50..64)
    draw_signband_box(
        cv,
        3,
        50,
        57,
        64,
        outer=pal.c("wood", 0),
        trim_hi=pal.c("cedar", 5),
        trim_lo=pal.c("wood", 2),
        bg_hi=pal.c("green", 2),
        bg_mid=pal.c("green", 1),
        bg_lo=pal.c("foliage", 1),
    )
    # Left Daikon radish emblem (x=6..10, y=53..62)
    cv.rect(7, 53, 9, 55, pal.c("foliage", 5))
    cv.px(6, 54, pal.c("foliage", 6))
    cv.px(10, 54, pal.c("foliage", 4))
    cv.rect(7, 56, 9, 60, pal.c("white", 6))
    cv.px(8, 61, pal.c("white", 5))
    cv.px(8, 62, pal.c("coolwhite", 4))

    # Centered Hiragana `やおや`
    tx = 13
    draw_kana(cv, "やおや", tx, 52, pal.c("white", 6), pal.c("cream", 6), pal.c("foliage", 0), gap=1)

    # Right Mikan orange emblem (x=49..54, y=55..61)
    cv.hline(51, 52, 54, pal.c("foliage", 5))
    cv.rect(49, 56, 54, 60, pal.c("orange", 4))
    cv.hline(50, 53, 55, pal.c("orange", 5))
    cv.hline(50, 53, 61, pal.c("orange", 2))
    cv.px(50, 57, pal.c("yellow", 5))

    # Green-and-White Striped Shotengai Awning (テント, x=1..61, y=65..72)
    for y in range(65, 71):
        shift = (y - 65) // 2
        for x in range(1, 62):
            if x in (1, 61):
                cv.px(x, y, pal.c("green", 0))
                continue
            stripe = ((x - 2 - shift) // 4) % 2 == 0
            if stripe:
                col = pal.c("green", 4 if y <= 66 else (3 if y <= 68 else 2))
            else:
                col = pal.c("white", 6 if y <= 66 else (5 if y <= 68 else 4))
            cv.px(x, y, col)
    # Scalloped awning valance (y=71..72)
    for x in range(1, 62):
        stripe = ((x - 2) // 4) % 2 == 0
        cv.px(x, 71, pal.c("green", 2) if stripe else pal.c("white", 4))
        if (x % 4) in (1, 2):
            cv.px(x, 72, pal.c("green", 0) if stripe else pal.c("white", 1))

    # Right-side downspout pipe (雨樋)
    draw_downspout(cv, pal, 59, 28, 92, ramp="steel")

    # 1F Open Shotengai Greengrocer Storefront (y=73..92, central entry dx=1..2 at x=25..37)
    cv.rect(2, 72, 58, 92, pal.c("wood", 1))
    # Side timber posts
    cv.rect(2, 72, 4, 92, pal.c("cedar", 3))
    cv.vline(2, 72, 92, pal.c("wood", 0))
    cv.rect(56, 72, 58, 92, pal.c("cedar", 2))
    cv.vline(58, 72, 92, pal.c("wood", 0))

    # Open shop interior ceiling bulb + Hanging Change Basket (吊り銭ざる!) at center dx=1..2
    cv.rect(5, 73, 55, 74, pal.c("darkwood", 0))
    # Warm incandescent bulb on left-center (x=21..23, y=74..76)
    cv.px(22, 74, pal.c("steel", 4))
    cv.rect(21, 75, 23, 76, pal.c("yellow", 5))
    cv.px(22, 77, pal.c("yellow", 4))
    # Hanging bamboo change basket on green rubber cord (x=31..35, y=73..79)
    cv.vline(33, 73, 76, pal.c("green", 4))
    cv.hline(31, 35, 77, pal.c("straw", 5))
    cv.hline(31, 35, 78, pal.c("straw", 3))
    cv.hline(32, 34, 79, pal.c("wood", 2))

    # Central open customer walkway (dx=1..2: x=26..36, y=75..92) with inner shelves
    cv.rect(26, 75, 36, 92, pal.c("darkwood", 1))
    cv.rect(26, 86, 36, 92, pal.c("pavement", 1))
    cv.hline(26, 36, 86, pal.c("pavement", 3))
    # Back shelf produce hint inside shop
    cv.hline(8, 25, 78, pal.c("cedar", 3))
    cv.hline(37, 53, 78, pal.c("cedar", 3))
    for px0, pramp in ((9, "red"), (14, "foliage"), (19, "orange"), (39, "yellow"), (44, "foliage"), (49, "red")):
        cv.rect(px0, 76, px0 + 3, 77, pal.c(pramp, 4))

    # --- Overflowing Produce Stalls: Tilted Cardboard Boxes & Woven Baskets ---
    # Left Stall Base (x=3..25, y=82..93): Blue plastic crate + wooden slant rack
    cv.box(3, 87, 14, 93, pal.c("navy", 0), pal.c("blue", 2))
    cv.hline(4, 13, 89, pal.c("blue", 1))
    cv.box(15, 87, 25, 93, pal.c("wood", 0), pal.c("cedar", 3))

    # 1) Left Tilted Cardboard Box of Crisp White Daikon Radishes (大根, x=3..14, y=80..89)
    cv.box(3, 82, 14, 89, pal.c("wood", 1), pal.c("cha", 5))
    cv.hline(4, 13, 82, pal.c("cha", 6))  # open cardboard flap
    cv.hline(4, 13, 88, pal.c("cha", 3))
    # Diagonal white daikon roots + lush green leafy tops spilling out left/top
    for dx_off, dy_off in ((4, 79), (7, 78), (10, 79)):
        # Leafy green crown
        cv.rect(dx_off, dy_off, dx_off + 2, dy_off + 1, pal.c("foliage", 5))
        cv.px(dx_off, dy_off, pal.c("foliage", 6))
        # Crisp white daikon cylinder
        cv.rect(dx_off + 1, dy_off + 2, dx_off + 2, dy_off + 6, pal.c("white", 6))
        cv.px(dx_off + 2, dy_off + 5, pal.c("coolwhite", 4))
    # White price card stuck in daikon box
    cv.rect(5, 76, 8, 78, pal.c("white", 6))
    cv.hline(6, 7, 77, pal.c("red", 3))

    # 2) Center-Left Woven Bamboo Basket of Plump Green Cabbages (キャベツ, x=15..25, y=80..89)
    cv.box(15, 83, 25, 89, pal.c("wood", 1), pal.c("straw", 3))
    for bx in range(16, 25, 2):
        cv.px(bx, 85, pal.c("straw", 5))
        cv.px(bx + 1, 87, pal.c("straw", 4))
    # 5 plump layered cabbage heads
    cabbages = [(16, 80), (20, 80), (15, 82), (19, 82), (22, 81)]
    for cx, cy in cabbages:
        cv.rect(cx, cy, cx + 3, cy + 2, pal.c("foliage", 5))
        cv.px(cx + 1, cy, pal.c("foliage", 6))
        cv.px(cx + 2, cy + 1, pal.c("green", 5))
        cv.px(cx + 3, cy + 2, pal.c("foliage", 3))

    # Right Stall Base (x=37..58, y=82..93): Tilted cardboard mikan boxes + woven basket
    cv.box(37, 87, 48, 93, pal.c("wood", 0), pal.c("cedar", 2))
    cv.box(49, 87, 58, 93, pal.c("foliage", 0), pal.c("green", 2))

    # 3) Tilted Cardboard Mikan Box (みかん箱, x=37..48, y=80..89) overflowing with bright oranges!
    cv.box(37, 82, 48, 89, pal.c("wood", 1), pal.c("cha", 5))
    cv.hline(38, 47, 82, pal.c("cha", 6))
    # Green mikan wave stripe printed on cardboard front
    cv.hline(38, 47, 86, pal.c("green", 3))
    cv.rect(42, 85, 44, 87, pal.c("orange", 4))
    # Pyramid of glowing Mikan oranges (y=78..83)
    mikans = [
        (38, 80), (40, 80), (42, 80), (44, 80), (46, 80),
        (39, 78), (41, 78), (43, 78), (45, 78),
        (41, 77), (43, 77),
    ]
    for mx, my in mikans:
        cv.rect(mx, my, mx + 1, my + 1, pal.c("orange", 4))
        cv.px(mx, my, pal.c("orange", 5))
    cv.px(42, 77, pal.c("yellow", 5))
    # Price card
    cv.rect(38, 75, 41, 77, pal.c("yellow", 5))
    cv.hline(39, 40, 76, pal.c("red", 3))

    # 4) Right Woven Basket of Red Apples / Persimmons & Mikan (x=49..58, y=81..89)
    cv.box(49, 83, 58, 89, pal.c("wood", 1), pal.c("straw", 3))
    cv.hline(50, 57, 84, pal.c("straw", 5))
    for ax, ay in ((50, 80), (53, 80), (55, 80), (51, 79), (54, 79)):
        cv.rect(ax, ay, ax + 2, ay + 2, pal.c("red", 3))
        cv.px(ax, ay, pal.c("red", 5))
        cv.px(ax + 1, ay, pal.c("foliage", 5))

    return cv


# ---------------------------------------------------------------------------
# 2. jp-ogv2-bld-sakana.png (64x96, 4x6 tiles): Town Fishmonger (さかな, dx=1..2)
# ---------------------------------------------------------------------------
def build_sakana(pal: PaletteBank) -> Canvas:
    cv = Canvas(64, 96)
    draw_ground_apron(cv, pal, 2, 61, 95)

    # 3/4 Dark Slate-Blue Kawara/Corrugated Roof (y=3..28)
    draw_kawara_tile_roof(cv, pal, 1, 3, 62, 28, ramp="kawara", moss_accents=False)

    # Rooftop Walk-in Freezer Chiller / Twin Condenser Unit (x=37..55, y=0..15)
    cv.rect(40, 10, 58, 17, pal.c("kawara", 0))  # cast shadow on roof tiles
    cv.box(37, 0, 55, 14, pal.c("steel", 0), pal.c("coolwhite", 4))
    # 3/4 top lid of chiller unit (y=1..3)
    cv.rect(38, 1, 54, 2, pal.c("coolwhite", 5))
    cv.hline(38, 54, 3, pal.c("coolwhite", 2))
    # Twin circular dark condenser fans on front face (y=5..11)
    for fx in (39, 47):
        cv.box(fx, 5, fx + 5, 11, pal.c("steel", 1), pal.c("kuro", 0))
        cv.px(fx, 5, pal.c("coolwhite", 4))
        cv.px(fx + 5, 5, pal.c("coolwhite", 4))
        cv.px(fx, 11, pal.c("coolwhite", 4))
        cv.px(fx + 5, 11, pal.c("coolwhite", 4))
        cv.rect(fx + 2, 7, fx + 3, 9, pal.c("steel", 4))
        cv.px(fx + 2, 7, pal.c("steel", 6))
    # Insulated copper/silver refrigerant pipes running left into roof deck
    cv.hline(29, 37, 11, pal.c("cha", 5))
    cv.hline(29, 37, 12, pal.c("steel", 5))
    cv.vline(29, 11, 15, pal.c("steel", 2))

    # 2F Horizontal Siding Facade (サイディング, x=2..61, y=29..50)
    for y in range(29, 51):
        ry = y - 29
        for x in range(2, 62):
            if x in (2, 61):
                cv.px(x, y, pal.c("kawara", 0))
            elif y == 29:
                cv.px(x, y, pal.c("coolwhite", 1))
            elif ry % 3 == 0:
                cv.px(x, y, pal.c("coolwhite", 2))
            elif ry % 3 == 1:
                cv.px(x, y, pal.c("coolwhite", 5 if x < 58 else 3))
            else:
                cv.px(x, y, pal.c("coolwhite", 4 if x < 58 else 2))

    # 2F Siding Window (x=15..44, y=32..45) + Wall-mounted AC unit (x=48..59, y=36..44)
    cv.box(15, 32, 44, 45, pal.c("steel", 0), pal.c("glass", 2))
    cv.box(16, 33, 43, 44, pal.c("steel", 5))
    cv.vline(29, 33, 44, pal.c("steel", 5))
    cv.vline(30, 33, 44, pal.c("steel", 1))
    # Crisp glass specular streaks & shoji blind
    for wx0, wx1 in ((17, 28), (31, 42)):
        cv.rect(wx0, 34, wx1, 36, pal.c("cream", 5))
        cv.rect(wx0, 37, wx1, 43, pal.c("glass", 3))
        cv.px(wx0 + 1, 38, pal.c("glass", 6))
        cv.px(wx0 + 2, 39, pal.c("glass", 5))
        cv.px(wx0 + 3, 40, pal.c("glass", 4))
    cv.hline(14, 45, 46, pal.c("steel", 3))
    # Wall AC condenser
    cv.box(48, 36, 59, 44, pal.c("steel", 0), pal.c("coolwhite", 4))
    cv.hline(49, 58, 37, pal.c("coolwhite", 5))
    cv.box(49, 38, 54, 42, pal.c("steel", 1), pal.c("kuro", 1))
    cv.px(51, 40, pal.c("steel", 4))
    cv.vline(56, 38, 42, pal.c("steel", 2))
    cv.vline(57, 38, 42, pal.c("steel", 2))

    # Left-side downspout pipe
    draw_downspout(cv, pal, 3, 28, 92, ramp="steel")

    # Cobalt-Blue Wave Signband with Hiragana `さかな` (x=5..60, y=50..64)
    draw_signband_box(
        cv,
        5,
        50,
        60,
        64,
        outer=pal.c("navy", 0),
        trim_hi=pal.c("coolwhite", 5),
        trim_lo=pal.c("blue", 2),
        bg_hi=pal.c("blue", 3),
        bg_mid=pal.c("blue", 2),
        bg_lo=pal.c("blue", 1),
    )
    # Decorative Japanese ocean wave crest pattern (青海波 / 波模様) along bottom of signband (y=60..62)
    for x in range(7, 59):
        wp = (x - 7) % 6
        if wp in (1, 2):
            cv.px(x, 61, pal.c("blue", 5))
            cv.px(x, 62, pal.c("blue", 4))
        elif wp == 0:
            cv.px(x, 61, pal.c("white", 5))
            cv.px(x, 62, pal.c("blue", 4))
        else:
            cv.px(x, 62, pal.c("blue", 3))

    # Crisp Hiragana `さかな` (x=9..45, y=52..62)
    draw_kana(cv, "さかな", 9, 52, pal.c("white", 6), pal.c("coolwhite", 5), pal.c("navy", 0), gap=2)

    # Sleek silver/sky-blue fish icon on right of signband (x=48..57, y=54..60)
    cv.hline(50, 54, 55, pal.c("glass", 6))
    cv.hline(49, 55, 56, pal.c("white", 6))
    cv.hline(48, 57, 57, pal.c("coolwhite", 5))
    cv.hline(49, 55, 58, pal.c("blue", 5))
    cv.px(56, 55, pal.c("white", 6))  # tail fin top
    cv.px(57, 56, pal.c("coolwhite", 4))
    cv.px(57, 58, pal.c("coolwhite", 4))
    cv.px(56, 59, pal.c("white", 5))  # tail fin bottom
    cv.px(49, 56, pal.c("navy", 0))  # fish eye

    # Narrow Tiled Pent Eave (庇, x=2..61, y=65..69)
    for x in range(2, 62):
        p = x % 3
        cv.px(x, 65, pal.c("kawara", 5 if p == 0 else 3))
        cv.px(x, 66, pal.c("kawara", 4 if p == 0 else 2))
        cv.px(x, 67, pal.c("kawara", 6 if p == 0 else 3))
        cv.px(x, 68, pal.c("kawara", 1))
        cv.px(x, 69, pal.c("kawara", 0))

    # 1F Fishmonger Open Wet Front (y=70..92):
    # Blue Noren Entrance at dx=1..2 (x=17..35, y=70..92) + Stainless Ice Trays (x=5..16 & x=36..60)
    cv.rect(5, 70, 60, 92, pal.c("tile", 0))
    # Dark wet interior behind noren (x=17..35, y=70..92)
    cv.rect(17, 70, 35, 92, pal.c("kuro", 1))
    # Warm fish-shop fluorescent ceiling light inside doorway
    cv.hline(20, 32, 81, pal.c("tile", 2))
    # Wooden sliding lattice door frame sides + wet tile threshold at dx=1..2
    cv.vline(17, 70, 92, pal.c("wood", 3))
    cv.vline(35, 70, 92, pal.c("wood", 3))
    cv.rect(18, 88, 34, 92, pal.c("tile", 2))
    for tx in range(19, 34, 3):
        cv.vline(tx, 88, 92, pal.c("tile", 1))

    # 3-Panel Cobalt-Indigo Noren (のれん, x=18..34, y=70..80)
    cv.hline(17, 35, 70, pal.c("cedar", 5))  # bamboo noren rod
    for px0, px1 in ((18, 22), (24, 28), (30, 34)):
        cv.rect(px0, 71, px1, 80, pal.c("blue", 2))
        cv.hline(px0, px1, 71, pal.c("blue", 3))
        cv.vline(px0, 71, 80, pal.c("blue", 3))
        cv.hline(px0, px1, 80, pal.c("navy", 1))
        # Crisp white wave crest mark on each noren panel
        cv.hline(px0 + 1, px1 - 1, 77, pal.c("white", 6))
        cv.px(px0 + 2, 76, pal.c("white", 6))
        cv.px(px0 + 1, 78, pal.c("blue", 5))

    # --- Left Stainless Crushed-Ice Tray (x=5..16, y=76..87): Red Boiled Octopus (たこ)! ---
    cv.box(5, 76, 16, 87, pal.c("steel", 1), pal.c("white", 5))
    cv.hline(5, 16, 76, pal.c("steel", 6))
    cv.hline(5, 16, 87, pal.c("steel", 4))
    # Sparkling crushed ice bed
    for iy in range(77, 86):
        for ix in range(6, 16):
            iv = (ix * 5 + iy * 9) % 7
            cv.px(ix, iy, pal.c("white", 6) if iv < 3 else (pal.c("glass", 6) if iv < 5 else pal.c("coolwhite", 4)))
    # Plump boiled red/pink Octopus (たこ, x=7..14, y=78..85)
    cv.rect(9, 78, 12, 80, pal.c("red", 4))  # round octopus head
    cv.px(10, 78, pal.c("red", 5))
    # Curled tentacles with pink suckers
    for tx, ty in ((7, 81), (8, 82), (8, 84), (10, 81), (10, 83), (12, 81), (13, 82), (13, 84)):
        cv.px(tx, ty, pal.c("red", 3))
    for sx, sy in ((7, 82), (9, 83), (11, 84), (14, 83)):
        cv.px(sx, sy, pal.c("pink", 5))
    # Blue plastic fish tub (トロ箱) under left counter (x=5..16, y=88..93)
    cv.box(5, 88, 16, 93, pal.c("navy", 0), pal.c("blue", 3))
    cv.hline(6, 15, 89, pal.c("blue", 5))

    # --- Main Right Stainless Crushed-Ice Showcase (x=36..60, y=74..87): Silver Mackerel & Red 鯛! ---
    # Overhead glass sneeze-guard + bright white lamp
    cv.hline(37, 59, 72, pal.c("white", 6))
    cv.hline(37, 59, 73, pal.c("glass", 5))
    # Stainless steel slanted ice tray
    cv.box(36, 75, 60, 87, pal.c("steel", 1), pal.c("white", 5))
    cv.hline(36, 60, 75, pal.c("steel", 6))
    cv.hline(36, 60, 86, pal.c("steel", 5))
    cv.hline(36, 60, 87, pal.c("steel", 2))
    # Crushed ice crystals
    for iy in range(76, 86):
        for ix in range(37, 60):
            iv = (ix * 7 + iy * 11) % 7
            cv.px(ix, iy, pal.c("white", 6) if iv < 3 else (pal.c("glass", 6) if iv < 5 else pal.c("coolwhite", 4)))

    # Top row on ice (y=77..80): 3 gleaming Silver Mackerel (さば) arranged diagonally!
    for mx in (38, 45, 52):
        # Blue-silver dorsal back + bright silver belly + forked tail
        cv.hline(mx + 1, mx + 4, 77, pal.c("tile", 3))
        cv.hline(mx, mx + 4, 78, pal.c("steel", 6))
        cv.hline(mx + 1, mx + 3, 79, pal.c("coolwhite", 5))
        cv.px(mx, 78, pal.c("kuro", 1))  # eye
        cv.px(mx + 5, 77, pal.c("steel", 4))  # forked tail
        cv.px(mx + 5, 79, pal.c("steel", 4))

    # Bottom row on ice (y=81..85): 2 plump prized Red Sea Bream (鯛 / Tai)!
    for rx in (39, 49):
        cv.hline(rx + 1, rx + 5, 81, pal.c("red", 4))
        cv.hline(rx, rx + 6, 82, pal.c("red", 5))
        cv.hline(rx, rx + 5, 83, pal.c("pink", 4))
        cv.hline(rx + 1, rx + 4, 84, pal.c("pink", 5))
        cv.px(rx + 1, 82, pal.c("kuro", 0))  # eye
        cv.px(rx + 7, 81, pal.c("red", 4))  # tail fin top
        cv.px(rx + 7, 83, pal.c("red", 3))  # tail fin bot
    # Crisp price tags stuck in ice
    cv.rect(46, 81, 47, 82, pal.c("yellow", 5))
    cv.rect(57, 81, 58, 82, pal.c("yellow", 5))

    # Tiled counter base + stacked white styrofoam fish boxes (発泡スチロール箱, x=36..60, y=88..93)
    for y in range(88, 94):
        for x in range(36, 61):
            cv.px(x, y, pal.c("tile", 4 if (x + y) % 2 == 0 else 3))
    cv.box(48, 87, 59, 93, pal.c("coolwhite", 2), pal.c("white", 6))
    cv.hline(49, 58, 90, pal.c("blue", 4))  # two stacked styrofoam boxes with blue tape band

    return cv


# ---------------------------------------------------------------------------
# 3. jp-ogv2-bld-oniku.png (64x96, 4x6 tiles): Butcher & Hot Croquette Shop (おにく, dx=2)
# ---------------------------------------------------------------------------
def build_oniku(pal: PaletteBank) -> Canvas:
    cv = Canvas(64, 96)
    draw_ground_apron(cv, pal, 2, 61, 95)

    # 3/4 Kanban-Kenchiku Dark Bronze-Slate Ribbed Roof (y=2..27) + Stepped Parapet Crest
    draw_standing_seam_roof(cv, pal, 1, 3, 62, 27, ramp="kuro", seam_step=4, weathered=False)
    # Stepped Kanban crown coping at top center (x=18..45, y=1..3)
    cv.box(18, 1, 45, 3, pal.c("stone", 0), pal.c("cream", 5))
    cv.hline(19, 44, 2, pal.c("cream", 6))

    # Rooftop Stainless Fryer Exhaust Hood & Duct (x=46..56, y=4..16)
    cv.rect(48, 11, 58, 18, pal.c("kuro", 0))
    cv.box(46, 4, 55, 15, pal.c("steel", 0), pal.c("steel", 4))
    cv.rect(47, 5, 54, 7, pal.c("steel", 6))
    cv.rect(48, 9, 53, 12, pal.c("kuro", 1))
    cv.hline(48, 53, 10, pal.c("steel", 3))

    # 2F Cream Ceramic Tile Facade (x=2..61, y=28..50)
    for y in range(28, 51):
        ry = y - 28
        for x in range(2, 62):
            if x in (2, 61):
                cv.px(x, y, pal.c("stone", 1))
            elif y == 28:
                cv.px(x, y, pal.c("cream", 2))
            elif ry % 4 == 0 or (x - 2) % 5 == 0:
                cv.px(x, y, pal.c("cream", 3))
            else:
                v = (x * 3 + y * 5) % 11
                cv.px(x, y, pal.c("cream", 6 if v < 4 else 5))

    # Two neat 2F Windows (x=9..25 & x=37..53, y=32..44) with warm curtains & flowerboxes
    for wx0, wx1 in ((9, 25), (37, 53)):
        cv.box(wx0, 32, wx1, 44, pal.c("wood", 1), pal.c("glass", 2))
        cv.vline((wx0 + wx1) // 2, 33, 43, pal.c("wood", 3))
        cv.rect(wx0 + 1, 33, wx1 - 1, 35, pal.c("yellow", 5))
        cv.px(wx0 + 2, 37, pal.c("glass", 6))
        cv.px(wx0 + 3, 38, pal.c("glass", 5))
        # Terracotta flowerbox on sill
        cv.box(wx0, 44, wx1, 47, pal.c("brick", 1), pal.c("brick", 4))
        for fx in range(wx0 + 2, wx1 - 1, 3):
            cv.px(fx, 43, pal.c("foliage", 5))
            cv.px(fx + 1, 43, pal.c("red", 4))

    draw_downspout(cv, pal, 59, 27, 92, ramp="steel")

    # Crimson & White Signband with Crisp Hiragana `おにく` (x=3..58, y=50..64)
    cv.box(3, 50, 58, 64, pal.c("maple", 0))
    # Crisp 2px pure-white inner frame around rich crimson field
    cv.box(4, 51, 57, 63, pal.c("white", 6))
    cv.box(5, 52, 56, 62, pal.c("white", 5))
    for y in range(53, 62):
        for x in range(6, 56):
            d = (x + y * 2) % 13
            cv.px(x, y, pal.c("red", 3 if d < 4 else (1 if y == 61 else 2)))

    # Marbled Wagyu slice emblem on left (x=8..14, y=54..60)
    cv.box(8, 54, 14, 60, pal.c("white", 6), pal.c("red", 3))
    cv.px(10, 56, pal.c("pink", 5))
    cv.px(11, 57, pal.c("white", 6))
    cv.px(12, 58, pal.c("pink", 5))
    cv.px(9, 58, pal.c("white", 5))

    # Crisp pure-white Hiragana `おにく` (x=17..52, y=52..62)
    draw_kana(cv, "おにく", 17, 52, pal.c("white", 6), pal.c("cream", 6), pal.c("maple", 0), gap=2)

    # Red-and-White Striped Valance Awning (x=2..59, y=65..70)
    for y in range(65, 70):
        for x in range(2, 60):
            if x in (2, 59):
                cv.px(x, y, pal.c("red", 0))
            else:
                stripe = ((x - 3) // 4) % 2 == 0
                cv.px(x, y, pal.c("red", 3 if y < 68 else 2) if stripe else pal.c("white", 6 if y < 68 else 4))
    cv.hline(2, 59, 70, pal.c("maple", 0))

    # --- 1F Storefront (y=71..93): Meat Case (x=3..31) | Door at dx=2 (x=32..45) | Hot Korokke Case (x=46..58) ---
    # 1) Left Bright Refrigerated Glass Meat Case (dx=0..1, x=3..31, y=71..93)
    cv.box(3, 71, 31, 86, pal.c("steel", 1), pal.c("kuro", 1))
    cv.hline(4, 30, 71, pal.c("steel", 6))
    # Bright top showcase tube light
    cv.hline(5, 29, 72, pal.c("white", 6))
    cv.hline(5, 29, 73, pal.c("cream", 6))
    # Upper shelf (y=75..79): Trays of marbled crimson Wagyu beef & pink pork + green garnish
    cv.hline(4, 30, 79, pal.c("steel", 5))
    for tx, mramp in ((5, "red"), (12, "pink"), (19, "red"), (25, "red")):
        cv.rect(tx, 76, tx + 4, 78, pal.c(mramp, 3))
        cv.px(tx + 1, 76, pal.c("white", 6))  # marbling
        cv.px(tx + 3, 77, pal.c("pink", 5))
        cv.px(tx + 4, 76, pal.c("foliage", 5))  # parsley leaf
    # Lower shelf (y=81..85): Sliced roasts, ground meat & yellow price cards
    cv.hline(4, 30, 85, pal.c("steel", 5))
    for tx in (5, 11, 17, 23):
        cv.rect(tx, 82, tx + 4, 84, pal.c("red", 4))
        cv.px(tx + 2, 82, pal.c("white", 5))
        cv.rect(tx + 1, 80, tx + 2, 81, pal.c("yellow", 5))
    # Glass reflection diagonal gleam
    cv.px(6, 74, pal.c("glass", 6))
    cv.px(7, 75, pal.c("glass", 6))
    # White & crimson tiled lower meat-counter apron (x=3..31, y=86..93)
    cv.box(3, 86, 31, 93, pal.c("stone", 1), pal.c("white", 6))
    cv.hline(4, 30, 88, pal.c("red", 3))
    cv.hline(4, 30, 89, pal.c("red", 2))
    for gx in range(7, 30, 4):
        cv.vline(gx, 87, 92, pal.c("white", 4))

    # 2) Center-Right Sliding Glass Entrance Door at dx=2 (x=32..45, y=71..93)
    cv.box(32, 71, 45, 93, pal.c("steel", 0), pal.c("glass", 2))
    cv.box(33, 72, 44, 92, pal.c("steel", 5))
    # Warm lit shop interior visible through upper glass + stainless kickplate
    cv.rect(34, 73, 43, 76, pal.c("cream", 5))
    cv.rect(34, 77, 43, 88, pal.c("glass", 3))
    cv.px(35, 79, pal.c("glass", 6))
    cv.px(36, 80, pal.c("glass", 5))
    cv.vline(34, 81, 85, pal.c("steel", 6))  # vertical door pull bar
    cv.rect(34, 89, 43, 91, pal.c("steel", 4))
    # Red entrance mat on threshold (dx=2)
    cv.rect(33, 93, 44, 94, pal.c("red", 1))

    # 3) Right Hot-Case Takeout Window: Golden Fried Korokke & Menchi-Katsu (dx=3, x=46..58, y=71..93)
    cv.box(46, 71, 58, 86, pal.c("wood", 1), pal.c("wood", 2))
    # Warm orange heat-lamp glow at top of hot-case
    cv.hline(47, 57, 72, pal.c("yellow", 5))
    cv.hline(47, 57, 73, pal.c("orange", 4))
    # Stainless wire rack heaped with golden-brown crispy Korokke & Menchi-katsu!
    cv.hline(47, 57, 79, pal.c("steel", 5))
    cv.hline(47, 57, 84, pal.c("steel", 5))
    for kx, ky in ((48, 76), (52, 76), (55, 77), (48, 81), (51, 81), (54, 81)):
        cv.rect(kx, ky, kx + 2, ky + 2, pal.c("orange", 4))
        cv.px(kx, ky, pal.c("yellow", 5))  # crispy golden breadcrumb highlight
        cv.px(kx + 2, ky + 2, pal.c("cha", 4))
    # Wooden takeout pickup shelf + stack of cream wax paper bags
    cv.hline(45, 59, 86, pal.c("cedar", 5))
    cv.hline(45, 59, 87, pal.c("cedar", 3))
    cv.rect(55, 83, 57, 85, pal.c("cream", 6))
    # Cream tile base under hot-case (x=46..58, y=88..93)
    cv.box(46, 88, 58, 93, pal.c("stone", 1), pal.c("cream", 5))
    cv.hline(47, 57, 90, pal.c("orange", 4))

    return cv


# ---------------------------------------------------------------------------
# 4. jp-ogv2-bld-pan-bakery.png (64x96, 4x6 tiles): Neighborhood `パン` Bakery (dx=1..2)
# ---------------------------------------------------------------------------
def build_pan_bakery(pal: PaletteBank) -> Canvas:
    cv = Canvas(64, 96)
    draw_ground_apron(cv, pal, 2, 61, 95)

    # 3/4 Warm Terracotta Tile Roof (y=2..28) + Brick Oven Chimney (x=46..53, y=0..13)
    draw_kawara_tile_roof(cv, pal, 1, 3, 62, 28, ramp="rooftile", moss_accents=False)
    # Warm brick bakery chimney protruding at top-right (y=0..13)
    cv.rect(49, 8, 56, 15, pal.c("rooftile", 0))  # shadow
    cv.box(46, 0, 53, 13, pal.c("brick", 0), pal.c("brick", 3))
    cv.hline(45, 54, 1, pal.c("stone", 5))
    cv.hline(47, 52, 0, pal.c("stone", 3))
    for cy in range(3, 13, 3):
        cv.hline(47, 52, cy, pal.c("stone", 3))
    cv.px(48, 4, pal.c("brick", 5))
    cv.px(50, 7, pal.c("brick", 5))

    # 2F Cream Stucco Wall + Warm Brick Corner Quoins (レンガ飾り, x=2..61, y=29..50)
    for y in range(29, 51):
        ry = y - 29
        for x in range(2, 62):
            if x in (2, 61):
                cv.px(x, y, pal.c("brick", 0))
            elif x <= 6 or x >= 57:
                # Staggered brick corner quoins
                is_quoin_long = ((ry // 3) % 2 == 0)
                in_brick = (x <= 6 if is_quoin_long else x <= 5) or (x >= 57 if is_quoin_long else x >= 58)
                if in_brick:
                    cv.px(x, y, pal.c("stone", 4) if ry % 3 == 0 else pal.c("brick", 4 if x < 30 else 3))
                else:
                    cv.px(x, y, pal.c("kinari", 5))
            else:
                v = (x * 5 + y * 9) % 17
                cv.px(x, y, pal.c("kinari", 5 if v < 7 else 4) if y > 30 else pal.c("kinari", 2))

    # 2F Wood-Mullioned Bakery Residence Window (x=18..45, y=32..45) + Geranium Flowerbox
    cv.box(18, 32, 45, 45, pal.c("wood", 1), pal.c("glass", 2))
    cv.box(19, 33, 44, 44, pal.c("cedar", 4))
    cv.vline(31, 33, 44, pal.c("cedar", 4))
    cv.vline(32, 33, 44, pal.c("wood", 2))
    for wx0, wx1 in ((20, 30), (33, 43)):
        cv.rect(wx0, 34, wx1, 37, pal.c("white", 6))  # lace curtain
        cv.hline(wx0, wx1, 37, pal.c("cream", 4))
        cv.rect(wx0, 38, wx1, 43, pal.c("yellow", 4 if wx0 == 20 else 3))
        cv.rect(wx0 + 2, 39, wx1 - 2, 43, pal.c("glass", 3))
        cv.px(wx0 + 3, 40, pal.c("glass", 6))
    # Wooden flowerbox with green leaves & red blooms
    cv.box(17, 45, 46, 48, pal.c("wood", 0), pal.c("wood", 4))
    for fx in range(19, 45, 3):
        cv.px(fx, 44, pal.c("foliage", 5))
        cv.px(fx + 1, 43, pal.c("red", 4) if fx % 2 == 1 else pal.c("yellow", 5))
        cv.px(fx + 2, 44, pal.c("foliage", 4))

    # Crisp Katakana `パン` Signboard with Croissant & Loaf Icons (x=5..58, y=50..63)
    draw_signband_box(
        cv,
        5,
        50,
        58,
        63,
        outer=pal.c("wood", 0),
        trim_hi=pal.c("cream", 6),
        trim_lo=pal.c("cedar", 4),
        bg_hi=pal.c("wood", 2),
        bg_mid=pal.c("wood", 1),
        bg_lo=pal.c("darkwood", 1),
    )
    # Left Icon: Golden Crescent Croissant (x=8..16, y=54..60)
    cv.hline(10, 14, 54, pal.c("yellow", 5))
    cv.hline(9, 15, 55, pal.c("orange", 5))
    cv.hline(8, 16, 56, pal.c("orange", 4))
    cv.px(8, 57, pal.c("orange", 4))
    cv.px(9, 58, pal.c("orange", 5))
    cv.px(15, 57, pal.c("orange", 4))
    cv.px(14, 58, pal.c("cha", 5))
    cv.px(11, 55, pal.c("cha", 3))  # croissant segment crease
    cv.px(13, 55, pal.c("cha", 3))

    # Center Katakana `パン` (x=19..43, y=51..61)
    draw_kana(cv, "パン", 19, 51, pal.c("cream", 6), pal.c("yellow", 5), pal.c("darkwood", 0), gap=2)

    # Right Icon: Yama-gata Shokupan Loaf (食パン, x=47..54, y=54..60)
    cv.hline(48, 49, 54, pal.c("orange", 4))  # twin loaf domes
    cv.hline(52, 53, 54, pal.c("orange", 4))
    cv.rect(47, 55, 54, 60, pal.c("cha", 5))
    cv.rect(48, 56, 53, 59, pal.c("cream", 6))  # fluffy white crumb face

    # Terracotta Striped Canvas Awning (x=2..61, y=64..71)
    for y in range(64, 70):
        for x in range(2, 62):
            if x in (2, 61):
                cv.px(x, y, pal.c("brick", 0))
            elif (x - 2) % 6 == 0:
                cv.px(x, y, pal.c("cream", 5 if y < 68 else 3))
            else:
                cv.px(x, y, pal.c("rooftile", 4 if y < 66 else (3 if y < 69 else 2)))
    for x in range(2, 62):
        cv.px(x, 70, pal.c("rooftile", 2))
        if x % 4 in (1, 2):
            cv.px(x, 71, pal.c("brick", 0))

    # --- 1F Bakery Facade (y=72..93): Left Melonpan Window | Center Door dx=1..2 | Right Baguette Window ---
    # Warm Brick Wainscot Base across 1F (x=3..60, y=85..93)
    for y in range(85, 94):
        ry = y - 85
        for x in range(3, 61):
            if ry % 3 == 0:
                cv.px(x, y, pal.c("stone", 4))
            elif (x + (ry // 3) * 3) % 6 == 0:
                cv.px(x, y, pal.c("brick", 1))
            else:
                cv.px(x, y, pal.c("brick", 4 if (x + ry) % 3 != 0 else 3))
    cv.hline(3, 60, 85, pal.c("stone", 5))

    # Center Honey-Cedar Bakery Door at dx=1..2 (x=25..38, y=72..93)
    cv.box(25, 72, 38, 93, pal.c("wood", 0), pal.c("cedar", 3))
    cv.box(26, 73, 37, 92, pal.c("cedar", 5))
    # Upper arched glass door pane + warm bakery glow + hanging bread plaque
    cv.box(28, 75, 35, 83, pal.c("wood", 1), pal.c("yellow", 5))
    cv.rect(29, 76, 34, 82, pal.c("glass", 4))
    cv.rect(30, 78, 33, 80, pal.c("orange", 4))  # cute mini bread plaque (zero English)
    cv.px(36, 84, pal.c("yellow", 5))  # brass door handle
    cv.box(28, 85, 35, 90, pal.c("wood", 2), pal.c("cedar", 4))
    cv.rect(25, 93, 38, 94, pal.c("stone", 4))  # stone doorstep

    # Left Display Window (x=5..23, y=73..84): Wooden Trays of Golden Melonpan!
    cv.box(5, 73, 23, 84, pal.c("wood", 1), pal.c("wood", 0))
    cv.hline(6, 22, 74, pal.c("yellow", 5))  # warm showcase strip light
    # Upper wooden tray (y=78) + 4 golden round Melonpan (メロンパン)
    cv.hline(6, 22, 78, pal.c("cedar", 5))
    for mx in (7, 11, 15, 19):
        cv.rect(mx, 76, mx + 2, 77, pal.c("yellow", 5))
        cv.px(mx + 1, 76, pal.c("orange", 4))  # cross-hatch cookie crust accent
        cv.px(mx + 2, 77, pal.c("orange", 4))
    # Lower wooden tray (y=83) + Anpan & chocolate rolls
    cv.hline(6, 22, 83, pal.c("cedar", 4))
    for mx, mramp in ((7, "cha"), (11, "orange"), (15, "yellow"), (19, "cha")):
        cv.rect(mx, 80, mx + 2, 82, pal.c(mramp, 4))
        cv.px(mx + 1, 80, pal.c("cream", 6))
    cv.px(6, 75, pal.c("glass", 6))
    cv.px(7, 76, pal.c("glass", 6))

    # Right Display Window (x=40..58, y=73..84): Crusty Baguettes in Basket & Shokupan Loaves!
    cv.box(40, 73, 58, 84, pal.c("wood", 1), pal.c("wood", 0))
    cv.hline(41, 57, 74, pal.c("yellow", 5))
    # Woven bread basket (x=42..49, y=79..83) with 3 diagonal French Baguettes sticking up!
    cv.box(42, 79, 49, 83, pal.c("wood", 2), pal.c("straw", 4))
    for bx in (43, 45, 47):
        cv.px(bx, 75, pal.c("orange", 5))
        cv.px(bx, 76, pal.c("cream", 5))  # score slash
        cv.px(bx + 1, 77, pal.c("orange", 4))
        cv.px(bx + 1, 78, pal.c("cha", 5))
    # Wooden shelf on right (x=50..57) with golden Shokupan loaves
    cv.hline(50, 57, 79, pal.c("cedar", 5))
    cv.rect(51, 76, 53, 78, pal.c("cha", 5))
    cv.px(52, 77, pal.c("cream", 6))
    cv.rect(54, 76, 56, 78, pal.c("orange", 4))
    cv.hline(50, 57, 83, pal.c("cedar", 4))
    cv.rect(51, 80, 56, 82, pal.c("yellow", 4))

    # Sidewalk wooden A-frame chalkboard easel on left (x=4..10, y=86..94, pictorial croissant, zero English)
    cv.box(4, 86, 10, 93, pal.c("cedar", 4), pal.c("midori", 0))
    cv.hline(6, 8, 88, pal.c("yellow", 5))
    cv.hline(5, 9, 90, pal.c("white", 5))
    cv.px(4, 94, pal.c("wood", 1))
    cv.px(10, 94, pal.c("wood", 1))

    return cv


# ---------------------------------------------------------------------------
# 5. jp-ogv2-bld-dagashi.png (64x80, 4x5 tiles): 1-Story Corner `だがし` Candy Shop (dx=1..2)
# ---------------------------------------------------------------------------
def build_dagashi(pal: PaletteBank) -> Canvas:
    cv = Canvas(64, 80)
    draw_ground_apron(cv, pal, 2, 61, 79)

    # 3/4 Weathered Blue-Grey Corrugated Sheet-Metal Roof (トタン屋根, y=3..29)
    draw_standing_seam_roof(cv, pal, 1, 3, 62, 29, ramp="tile", seam_step=3, weathered=True)

    # Retro Rooftop Yagi TV Antenna on right (x=46..56, y=0..11)
    cv.vline(51, 0, 11, pal.c("steel", 4))
    cv.vline(52, 9, 12, pal.c("tile", 0))  # mast shadow
    cv.hline(46, 56, 2, pal.c("steel", 5))
    cv.hline(48, 54, 4, pal.c("steel", 5))
    cv.hline(49, 53, 6, pal.c("steel", 4))
    for ax in (47, 49, 53, 55):
        cv.vline(ax, 1, 3, pal.c("steel", 6))

    # Exposed wooden rafter tails under eave (y=30)
    cv.hline(2, 61, 30, pal.c("wood", 0))
    for rx in range(4, 60, 4):
        cv.rect(rx, 29, rx + 1, 30, pal.c("cedar", 4))

    # Nostalgic Wood-Slat Corner Facade (下見板張り, x=2..61, y=31..76)
    for y in range(31, 76):
        ry = y - 31
        for x in range(2, 62):
            if x in (2, 61):
                cv.px(x, y, pal.c("wood", 0))
            elif ry % 3 == 0:
                cv.px(x, y, pal.c("wood", 1))
            else:
                v = (x * 7 + y * 5) % 13
                cv.px(x, y, pal.c("wood", 4 if v < 5 else (2 if x > 57 else 3)))

    # Cheerful Yellow & Red Hiragana `だがし` Signboard (x=6..57, y=31..44)
    draw_signband_box(
        cv,
        6,
        31,
        57,
        44,
        outer=pal.c("maple", 0),
        trim_hi=pal.c("red", 4),
        trim_lo=pal.c("red", 2),
        bg_hi=pal.c("yellow", 5),
        bg_mid=pal.c("yellow", 4),
        bg_lo=pal.c("orange", 4),
    )
    # Playful candy dots on left & right of `だがし`
    cv.rect(9, 36, 10, 38, pal.c("blue", 3))
    cv.rect(53, 36, 54, 38, pal.c("green", 3))
    # Bold Crimson Hiragana `だがし` (x=13..50, y=32..42)
    draw_kana(cv, "だがし", 13, 32, pal.c("red", 2), pal.c("maple", 2), pal.c("white", 6), gap=2)

    # Colorful Showa vinyl awning strip over open shopfront (x=16..45, y=45..48)
    for x in range(16, 46):
        band = ((x - 16) // 3) % 3
        col = pal.c("red", 4) if band == 0 else (pal.c("white", 6) if band == 1 else pal.c("yellow", 5))
        cv.px(x, 45, col)
        cv.px(x, 46, col)
        cv.px(x, 47, pal.c("wood", 0))

    # --- 1) Left (dx=0, x=4..15, y=50..76): 2 Stacked Gacha Capsule Machines (ガチャガチャ)! ---
    # Metal wheeled stand base
    cv.rect(4, 74, 15, 76, pal.c("steel", 1))
    cv.hline(5, 14, 74, pal.c("steel", 4))
    # Lower Gacha Machine (orange/yellow body, y=62..73)
    cv.box(5, 62, 14, 73, pal.c("orange", 1), pal.c("orange", 4))
    cv.box(6, 63, 13, 68, pal.c("steel", 2), pal.c("glass", 6))
    # Tiny colorful toy capsules inside lower globe
    for gx, gy, gr in ((7, 65, "red"), (9, 66, "blue"), (11, 65, "yellow"), (8, 67, "green"), (10, 67, "pink"), (12, 67, "orange")):
        cv.px(gx, gy, pal.c(gr, 4))
    cv.rect(8, 69, 10, 70, pal.c("steel", 6))  # silver coin-turn crank
    cv.rect(6, 71, 8, 72, pal.c("kuro", 1))  # capsule chute
    # Upper Gacha Machine (red cap & body, y=50..61)
    cv.box(5, 50, 14, 61, pal.c("red", 1), pal.c("red", 3))
    cv.hline(6, 13, 50, pal.c("red", 4))
    cv.box(6, 52, 13, 57, pal.c("steel", 2), pal.c("glass", 6))
    for gx, gy, gr in ((7, 54, "yellow"), (9, 53, "pink"), (11, 54, "blue"), (7, 56, "green"), (9, 56, "orange"), (12, 56, "red")):
        cv.px(gx, gy, pal.c(gr, 4))
    cv.rect(8, 58, 10, 59, pal.c("steel", 6))
    cv.rect(6, 59, 8, 60, pal.c("kuro", 1))

    # --- 2) Center (dx=1..2, x=17..44, y=48..76): Open Dagashiya Doorway + Jars of Snacks! ---
    cv.box(17, 48, 44, 76, pal.c("wood", 0), pal.c("darkwood", 1))
    # Left half of center (x=18..29, y=49..76): Open sliding doorway into warm nostalgic shop
    cv.rect(18, 49, 29, 75, pal.c("darkwood", 0))
    # Hanging tungsten bulb + colorful hanging snack strips (くじ引き) inside
    cv.px(23, 49, pal.c("steel", 4))
    cv.rect(22, 50, 24, 51, pal.c("yellow", 5))
    for hx, hr in ((19, "pink"), (26, "yellow"), (28, "teal")):
        cv.vline(hx, 51, 59, pal.c(hr, 4))
    cv.rect(18, 71, 29, 76, pal.c("floorwood", 2))
    cv.hline(18, 29, 71, pal.c("floorwood", 4))

    # Right half of center (x=30..43, y=49..76): Wooden Counter Topped with Glass Jars of Snacks!
    # Back shelf of colorful candy boxes inside window (y=50..55)
    cv.hline(30, 43, 55, pal.c("cedar", 4))
    for sx, sr in ((31, "yellow"), (35, "blue"), (39, "pink")):
        cv.rect(sx, 51, sx + 2, 54, pal.c(sr, 4))
    # Main wooden display counter (x=30..43, y=62..76)
    cv.box(30, 62, 43, 76, pal.c("wood", 0), pal.c("cedar", 3))
    cv.hline(30, 43, 62, pal.c("cedar", 5))
    # 3 Classic Glass Dagashi Jars on counter (y=56..61) with red/blue plastic screw lids!
    # Jar 1 (x=31..34): Red pickled plum / sakura-daikon jar
    cv.hline(31, 34, 56, pal.c("red", 4))
    cv.box(31, 57, 34, 61, pal.c("glass", 5), pal.c("red", 3))
    cv.px(32, 58, pal.c("glass", 6))
    # Jar 2 (x=35..38): Golden-brown Umaibo / kinako sticks jar with blue lid
    cv.hline(35, 38, 56, pal.c("blue", 4))
    cv.box(35, 57, 38, 61, pal.c("glass", 5), pal.c("orange", 4))
    cv.px(36, 58, pal.c("yellow", 5))
    # Jar 3 (x=39..42): Pastel Konpeito sugar stars jar with red lid
    cv.hline(39, 42, 56, pal.c("red", 4))
    cv.box(39, 57, 42, 61, pal.c("glass", 5), pal.c("yellow", 5))
    cv.px(40, 59, pal.c("pink", 4))
    cv.px(41, 60, pal.c("teal", 4))
    # Front wooden snack bin divided into 6 colorful mini candy compartments (x=31..42, y=65..72)
    cv.box(31, 65, 42, 73, pal.c("wood", 1), pal.c("cedar", 4))
    for bx, by, br in (
        (32, 66, "orange"), (36, 66, "yellow"), (39, 66, "red"),
        (32, 70, "green"), (36, 70, "pink"), (39, 70, "blue"),
    ):
        cv.rect(bx, by, bx + 2, by + 2, pal.c(br, 4))

    # --- 3) Right (dx=3, x=46..58, y=50..76): Retro 10-Yen Medal Game Cabinet (10円ゲーム)! ---
    # Upright sky-blue & orange sheet-metal Showa coin flick cabinet
    cv.box(46, 50, 58, 75, pal.c("navy", 0), pal.c("blue", 3))
    # Orange marquee header (y=51..53)
    cv.rect(47, 51, 57, 53, pal.c("orange", 4))
    cv.hline(48, 56, 52, pal.c("yellow", 5))
    # Bright playfield glass (x=47..57, y=54..65): green/cream winding coin track + pins!
    cv.box(47, 54, 57, 65, pal.c("steel", 5), pal.c("cream", 5))
    # Winding green/red pinball track & silver pins
    cv.hline(48, 55, 56, pal.c("green", 4))
    cv.hline(49, 56, 59, pal.c("green", 4))
    cv.hline(48, 55, 62, pal.c("green", 4))
    for px, py in ((49, 55), (53, 57), (51, 60), (55, 61), (50, 63)):
        cv.px(px, py, pal.c("red", 4))
    cv.px(48, 55, pal.c("glass", 6))
    # Coin slot, chrome flick lever, & prize medal cup on lower panel (y=66..74)
    cv.hline(47, 57, 66, pal.c("orange", 4))
    cv.px(49, 68, pal.c("steel", 6))  # 10-yen coin slot
    cv.rect(54, 68, 56, 69, pal.c("steel", 6))  # chrome flick trigger
    cv.rect(49, 71, 52, 73, pal.c("kuro", 1))  # medal payout cup
    cv.vline(47, 75, 76, pal.c("steel", 1))
    cv.vline(57, 75, 76, pal.c("steel", 1))

    return cv


# ---------------------------------------------------------------------------
# 6. jp-ogv2-bld-sake-liquor.png (64x96, 4x6 tiles): Town Liquor Store (さけ, dx=2)
# ---------------------------------------------------------------------------
def build_sake_liquor(pal: PaletteBank) -> Canvas:
    cv = Canvas(64, 96)
    draw_ground_apron(cv, pal, 2, 61, 95)

    # 3/4 Traditional Smoked Ibushi-Kawara Clay Tile Roof (y=1..28)
    draw_kawara_tile_roof(cv, pal, 1, 1, 62, 28, ramp="ibushi", moss_accents=True)

    # Rooftop cylindrical metal flue chimney (x=43..48, y=4..14)
    cv.rect(45, 9, 51, 15, pal.c("ibushi", 0))
    cv.box(43, 5, 48, 13, pal.c("steel", 0), pal.c("steel", 4))
    cv.hline(42, 49, 4, pal.c("steel", 5))
    cv.vline(44, 6, 12, pal.c("steel", 6))

    # 2F Traditional White Shikkui Plaster + Dark Charred-Cedar Timber Posts (x=2..61, y=29..50)
    for y in range(29, 51):
        for x in range(2, 62):
            if x in (2, 3, 4, 59, 60, 61):
                cv.px(x, y, pal.c("darkwood", 0 if x in (2, 61) else (3 if x in (3, 59) else 2)))
            elif y <= 30:
                cv.px(x, y, pal.c("kinari", 2 if y == 29 else 3))
            else:
                v = (x * 7 + y * 11) % 19
                cv.px(x, y, pal.c("white", 6 if v < 5 else 5) if v != 9 else pal.c("kinari", 4))
    # Horizontal timber tie beam between 2F and signband
    cv.rect(2, 49, 61, 50, pal.c("darkwood", 2))
    cv.hline(2, 61, 50, pal.c("darkwood", 0))

    # 2F Wooden Lattice Window (格子窓, x=12..42, y=33..45)
    cv.box(12, 33, 42, 45, pal.c("darkwood", 1), pal.c("cream", 5))
    cv.rect(13, 34, 41, 36, pal.c("cream", 3))
    for lx in range(15, 41, 3):
        cv.vline(lx, 34, 44, pal.c("wood", 3))
    cv.hline(11, 43, 45, pal.c("cedar", 4))
    cv.hline(11, 43, 46, pal.c("darkwood", 1))

    # Vertical Wooden Projecting Side-Sign (袖看板, x=48..56, y=32..47) with mini `さけ`
    cv.hline(46, 48, 34, pal.c("steel", 1))
    cv.hline(46, 48, 45, pal.c("steel", 1))
    cv.box(48, 32, 56, 47, pal.c("darkwood", 0), pal.c("cedar", 3))
    cv.box(49, 33, 55, 46, pal.c("cedar", 5))
    for idx, mch in enumerate(("さ", "け")):
        mrows = MINI_KANA[mch]
        my0 = 34 + idx * 6
        for ry, rstr in enumerate(mrows):
            for rx, cell in enumerate(rstr):
                if cell == "#":
                    cv.px(50 + rx, my0 + ry, pal.c("white", 6))

    # Navy Signband with Crisp Hiragana `さけ` (x=3..60, y=51..64)
    draw_signband_box(
        cv,
        3,
        51,
        60,
        64,
        outer=pal.c("wood", 0),
        trim_hi=pal.c("cedar", 5),
        trim_lo=pal.c("wood", 2),
        bg_hi=pal.c("navy", 2),
        bg_mid=pal.c("navy", 1),
        bg_lo=pal.c("navy", 0),
    )
    # Left Icon: White Ceramic Tokkuri Sake Flask + Ochoko Cup (徳利とお猪口, x=8..16, y=53..62)
    cv.hline(10, 11, 53, pal.c("white", 6))  # flask lip
    cv.vline(10, 54, 55, pal.c("white", 5))  # neck
    cv.vline(11, 54, 55, pal.c("coolwhite", 4))
    cv.rect(9, 56, 12, 61, pal.c("white", 6))  # flask belly
    cv.hline(9, 12, 58, pal.c("blue", 3))  # blue ceramic stripe
    cv.rect(14, 59, 16, 61, pal.c("white", 6))  # small ochoko sake cup
    cv.hline(14, 16, 60, pal.c("blue", 3))

    # Centered Crisp Hiragana `さけ` (x=20..44, y=52..62)
    draw_kana(cv, "さけ", 20, 52, pal.c("white", 6), pal.c("cream", 6), pal.c("ink", 0), gap=3)

    # Right Traditional Masu/Diamond Brewery Crest (x=49..55, y=55..61)
    cv.box(49, 55, 55, 61, pal.c("cedar", 5))
    cv.box(51, 57, 53, 59, pal.c("cream", 5))

    # Tiled Pent Roof Eave (庇, x=2..61, y=65..69)
    for x in range(2, 62):
        p = x % 3
        cv.px(x, 65, pal.c("ibushi", 5 if p == 0 else 3))
        cv.px(x, 66, pal.c("ibushi", 4 if p == 0 else 2))
        cv.px(x, 67, pal.c("ibushi", 6 if p == 0 else 3))
        cv.px(x, 68, pal.c("ibushi", 1))
        cv.px(x, 69, pal.c("ibushi", 0))

    # --- 1F Liquor Storefront (y=70..94) ---
    cv.rect(3, 70, 60, 93, pal.c("darkwood", 1))

    # 1) Left Liquor Display Window (x=5..26, y=71..82): Rows of 1.8L Isshobin Sake Bottles!
    cv.box(5, 71, 26, 82, pal.c("wood", 1), pal.c("darkwood", 0))
    cv.hline(6, 25, 72, pal.c("yellow", 4))
    cv.hline(6, 25, 79, pal.c("cedar", 4))
    for bx, bramp, lcol in (
        (7, "foliage", "cream"),
        (10, "wood", "yellow"),
        (13, "teal", "white"),
        (16, "wood", "cream"),
        (19, "foliage", "red"),
        (22, "wood", "white"),
    ):
        cv.px(bx + 1, 74, pal.c("cream", 5))  # bottle cap wrap
        cv.px(bx + 1, 75, pal.c(bramp, 3))  # bottle neck
        cv.rect(bx, 76, bx + 2, 81, pal.c(bramp, 2))
        cv.rect(bx, 77, bx + 2, 79, pal.c(lcol, 5))  # sake paper label

    # 2) Hanging Round Brown/Green Cedar `杉玉` (Sugidama / 酒林) Ball (x=25..33, y=68..79)!
    # Tiny peaked cedar rooflet over the sugidama ball under the eave
    cv.hline(27, 31, 68, pal.c("cedar", 5))
    cv.hline(25, 33, 69, pal.c("cedar", 4))
    cv.hline(24, 34, 70, pal.c("wood", 2))
    # 9x9 textured spherical cedar-needle ball blending fresh cedar-green & aged cedar-brown!
    cx_s, cy_s = 29.0, 74.5
    for sy in range(70, 80):
        for sx in range(25, 34):
            dist2 = (sx - cx_s) ** 2 + (sy - cy_s) ** 2
            if dist2 <= 20.5:
                tex = (sx * 7 + sy * 11) % 7
                if dist2 >= 14.5 and sy > 75:
                    col = pal.c("wood", 1)  # spherical bottom shadow rim
                elif sx + sy < 102:
                    # Upper-left lit half: fresh green/moss cedar needles + warm cedar tips
                    col = pal.c("foliage", 4 if tex < 3 else 3) if tex != 5 else pal.c("moss", 4)
                else:
                    # Lower-right maturing cedar-brown needles
                    col = pal.c("cha", 4 if tex < 3 else 3) if tex != 6 else pal.c("moss", 2)
                cv.px(sx, sy, col)
    # Hanging white brewery tag (木札) dangling beneath Sugidama
    cv.rect(28, 80, 30, 82, pal.c("cream", 6))
    cv.px(29, 81, pal.c("wood", 2))

    # 3) Stacked Yellow & Blue Plastic Beer Crates (ビールケース, x=4..26, y=80..94)!
    # Left stack: 3 high bright Yellow plastic beer crates (x=4..14, y=80..94)
    for cy0 in (80, 85, 90):
        cv.box(4, cy0, 14, cy0 + 4, pal.c("yellow", 0), pal.c("yellow", 4))
        cv.hline(5, 13, cy0 + 1, pal.c("yellow", 5))
        cv.rect(8, cy0 + 2, 10, cy0 + 2, pal.c("darkwood", 0))  # hand-grip cutout
        for rx in (6, 12):
            cv.vline(rx, cy0 + 1, cy0 + 3, pal.c("yellow", 2))
    # 3/4 view bottle crown caps visible inside top yellow crate (y=79..80)
    for capx in (5, 7, 9, 11, 13):
        cv.px(capx, 79, pal.c("wood", 2))
        cv.px(capx, 78, pal.c("yellow", 5))

    # Right stack: 2 high Cobalt-Blue plastic beer crates (x=15..25, y=84..94)
    for cy0 in (84, 89):
        cv.box(15, cy0, 25, cy0 + 4, pal.c("navy", 0), pal.c("blue", 3))
        cv.hline(16, 24, cy0 + 1, pal.c("blue", 5))
        cv.rect(19, cy0 + 2, 21, cy0 + 2, pal.c("navy", 0))  # hand-grip cutout
        for rx in (17, 23):
            cv.vline(rx, cy0 + 1, cy0 + 3, pal.c("blue", 2))
    for capx in (16, 18, 20, 22, 24):
        cv.px(capx, 83, pal.c("foliage", 2))
        cv.px(capx, 82, pal.c("white", 6))

    # 4) Traditional Sliding Wood & Glass Doorway at dx=2 (x=33..46, y=70..93)
    cv.box(33, 70, 46, 93, pal.c("wood", 0), pal.c("wood", 2))
    # Short indigo-navy shop noren over top of dx=2 doorway (y=70..75)
    for nx0, nx1 in ((34, 39), (40, 45)):
        cv.rect(nx0, 70, nx1, 75, pal.c("navy", 2))
        cv.hline(nx0 + 1, nx1 - 1, 74, pal.c("white", 6))
    # Sliding wooden lattice glass panes (y=76..88) + kickboard (y=89..92)
    cv.vline(39, 76, 92, pal.c("wood", 1))
    cv.vline(40, 76, 92, pal.c("cedar", 4))
    for gx0, gx1 in ((34, 38), (41, 45)):
        cv.rect(gx0, 76, gx1, 87, pal.c("glass", 2))
        cv.hline(gx0, gx1, 80, pal.c("wood", 3))
        cv.hline(gx0, gx1, 84, pal.c("wood", 3))
        cv.px(gx0 + 1, 77, pal.c("yellow", 4))  # warm interior glow
        cv.rect(gx0, 88, gx1, 92, pal.c("wood", 3))
    cv.rect(33, 93, 46, 94, pal.c("stone", 3))

    # 5) Right White & Red Drink Vending Machine (自動販売機, dx=3, x=47..60, y=70..94)!
    cv.box(47, 70, 60, 94, pal.c("steel", 0), pal.c("white", 6))
    # Right 2px 3/4 side depth bevel on vending machine
    cv.vline(59, 71, 93, pal.c("coolwhite", 3))
    # Bright Red Top Canopy Band (y=71..73, zero English)
    cv.rect(48, 71, 58, 73, pal.c("red", 3))
    cv.hline(48, 58, 71, pal.c("red", 4))
    for wx in (50, 53, 56):
        cv.px(wx, 72, pal.c("white", 6))
    # Illuminated Drink Can Display Window (x=49..58, y=74..83)
    cv.box(49, 74, 58, 83, pal.c("steel", 2), pal.c("kuro", 0))
    # Row 1 cans (y=75..77) + tiny price/button bar (y=78)
    for cx_can, cramp in ((50, "red"), (52, "blue"), (54, "green"), (56, "orange")):
        cv.rect(cx_can, 75, cx_can + 1, 77, pal.c(cramp, 4))
        cv.px(cx_can, 75, pal.c("white", 6))
        cv.px(cx_can, 78, pal.c("red", 4))
    # Row 2 cans/bottles (y=79..81) + glowing button bar (y=82)
    for cx_can, cramp in ((50, "navy"), (52, "yellow"), (54, "teal"), (56, "white")):
        cv.rect(cx_can, 79, cx_can + 1, 81, pal.c(cramp, 4 if cramp != "white" else 6))
        cv.px(cx_can, 82, pal.c("yellow", 5))
    # Coin slot, bill acceptor & red/green status LED (y=85..86)
    cv.rect(50, 85, 51, 86, pal.c("orange", 4))
    cv.rect(53, 85, 56, 86, pal.c("steel", 2))
    cv.px(57, 85, pal.c("green", 4))
    # Dark recessed drink pickup flap at bottom (x=49..57, y=88..91)
    cv.box(49, 88, 57, 91, pal.c("steel", 3), pal.c("kuro", 1))
    cv.hline(50, 56, 89, pal.c("kuro", 3))
    cv.hline(48, 59, 93, pal.c("steel", 2))

    return cv


def main() -> int:
    _validate_glyphs()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    pal = PaletteBank(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)

    specs = [
        ("jp-ogv2-bld-yaoya.png", (64, 96), build_yaoya),
        ("jp-ogv2-bld-sakana.png", (64, 96), build_sakana),
        ("jp-ogv2-bld-oniku.png", (64, 96), build_oniku),
        ("jp-ogv2-bld-pan-bakery.png", (64, 96), build_pan_bakery),
        ("jp-ogv2-bld-dagashi.png", (64, 80), build_dagashi),
        ("jp-ogv2-bld-sake-liquor.png", (64, 96), build_sake_liquor),
    ]

    passed = 0
    for filename, expected_size, builder in specs:
        out_path = OUT_DIR / filename
        cv = builder(pal)
        assert (cv.w, cv.h) == expected_size, f"Size mismatch for {filename}: {(cv.w, cv.h)} != {expected_size}"
        cv.save(out_path)
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
        print(
            f"{filename}: {rep.width}x{rep.height} opaque={rep.opaque_pixels} "
            f"colors={rep.unique_colors} pv={rep.palette_violations} "
            f"av={rep.alpha_violations} pure_black={rep.pure_black_pixels} "
            f"sha256={rep.pixel_sha256} -> {status}"
        )
        if rep.ok:
            passed += 1

    print(f"Summary: {passed}/{len(specs)} PASS")
    return 0 if passed == len(specs) else 1


if __name__ == "__main__":
    raise SystemExit(main())
