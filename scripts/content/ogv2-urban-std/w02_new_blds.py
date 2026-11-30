#!/usr/bin/env python3
"""
Pure 1-Pass Pixel-Art Generator — Wave 02 Korean Urban Buildings (ogv2-urban-std-v2)

Generates 4 Korean city building facades strictly locked to `fable-city.json`
(pv=0, av=0, pure_black=0, zero Latin/ASCII English letters on sprites):
  1. mc-bld-kr-olive.png       (64x96,  4x6, door_dx=1, door_w=2) - 초록뷰티
  2. mc-bld-kr-vet.png         (64x96,  4x6, door_dx=1, door_w=2) - 동물병원
  3. mc-bld-kr-bookcafe.png    (80x112, 5x7, door_dx=2, door_w=1) - 별숲서점
  4. mc-bld-kr-firestation.png (96x112, 6x7, door_dx=4, door_w=1) - 119 버들소방서
"""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path
from typing import Sequence

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness/object-gen-v2"))

from objectgen_v2.palette import SpriteReport, load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = ROOT / "tiledata/modern-city/ogv2-urban-std-v2/pieces"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


class PaletteBank:
    """Typed color-ramp accessor locked to `fable-city.json`."""

    def __init__(self, path: Path) -> None:
        raw = json.loads(path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        for name, hex_list in raw["ramps"].items():
            cols: list[RGBA] = []
            for hx in hex_list:
                h = hx.lstrip("#")
                rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
                assert rgb != (0, 0, 0), f"Pure black in palette {name}"
                cols.append((rgb[0], rgb[1], rgb[2], 255))
            self.ramps[name] = cols

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]


PB = PaletteBank(PALETTE_PATH)


def C(ramp: str, idx: int) -> RGBA:
    return PB.c(ramp, idx)


class Canvas:
    """Integer-grid RGBA pixel canvas with zero semi-transparent anti-aliasing."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        xa, xb = max(0, x0), min(self.w - 1, x1)
        ya, yb = max(0, y0), min(self.h - 1, y1)
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        self.rect(x0, y, x1, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        self.rect(x, y0, x, y1, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def bitmap(
        self,
        x0: int,
        y0: int,
        rows: Sequence[str],
        fg: RGBA,
        sub: RGBA | None = None,
        shadow: RGBA | None = None,
        clip_box: tuple[int, int, int, int] | None = None,
    ) -> int:
        cx0, cy0, cx1, cy1 = clip_box if clip_box is not None else (0, 0, self.w - 1, self.h - 1)

        def _put(px: int, py: int, col: RGBA) -> None:
            if cx0 <= px <= cx1 and cy0 <= py <= cy1:
                self.set(px, py, col)

        if shadow is not None:
            for dy, row in enumerate(rows):
                for dx, ch in enumerate(row):
                    if ch in ("1", "#", "s"):
                        _put(x0 + dx + 1, y0 + dy + 1, shadow)
                        _put(x0 + dx + 1, y0 + dy, shadow)
                        _put(x0 + dx, y0 + dy + 1, shadow)

        max_w = 0
        for dy, row in enumerate(rows):
            max_w = max(max_w, len(row))
            for dx, ch in enumerate(row):
                if ch in ("1", "#"):
                    _put(x0 + dx, y0 + dy, fg)
                elif ch == "s" and sub is not None:
                    _put(x0 + dx, y0 + dy, sub)
        return max_w

    def text_hangul_10(
        self,
        x0: int,
        y0: int,
        chars: Sequence[str],
        fg: RGBA,
        shadow: RGBA,
        sub: RGBA | None = None,
        gap: int = 1,
        clip_box: tuple[int, int, int, int] | None = None,
    ) -> int:
        cx = x0
        for ch in chars:
            rows = GLYPHS_10[ch]
            w = self.bitmap(cx, y0, rows, fg=fg, sub=sub, shadow=shadow, clip_box=clip_box)
            cx += w + gap
        return cx - gap


# ------------------------------------------------------------------------------
# Hand-crafted crisp 9w x 10h Korean Hangul pixel glyphs (zero Latin letters)
# ------------------------------------------------------------------------------
GLYPHS_10: dict[str, tuple[str, ...]] = {
    # --- 초록뷰티 (9w x 10h) ---
    "초": (
        "000010000",
        "011111110",
        "000111000",
        "001101100",
        "011000110",
        "000000000",
        "000010000",
        "000010000",
        "111111111",
        "000000000",
    ),
    "록": (
        "011111110",
        "000000010",
        "011111110",
        "010000000",
        "011111110",
        "000010000",
        "111111111",
        "000000000",
        "011111110",
        "000000010",
    ),
    "뷰": (
        "010000010",
        "010000010",
        "011111110",
        "010000010",
        "011111110",
        "000000000",
        "111111111",
        "001000100",
        "001000100",
        "001000100",
    ),
    "티": (
        "111111001",
        "100000001",
        "100000001",
        "100000001",
        "111110001",
        "100000001",
        "100000001",
        "100000001",
        "111111001",
        "000000001",
    ),
    # --- 동물병원 (9w x 10h) ---
    "동": (
        "011111110",
        "010000000",
        "011111110",
        "000010000",
        "111111111",
        "000000000",
        "001111100",
        "010000010",
        "010000010",
        "001111100",
    ),
    "물": (
        "001111100",
        "001000100",
        "001111100",
        "000000000",
        "111111111",
        "0sssssss0",
        "000000010",
        "011111110",
        "010000000",
        "011111110",
    ),
    "병": (
        "100010001",
        "111110111",
        "100010001",
        "100010111",
        "111110001",
        "000000000",
        "001111100",
        "010000010",
        "010000010",
        "001111100",
    ),
    "원": (
        "011111001",
        "010001001",
        "011111001",
        "000000001",
        "111111001",
        "000100111",
        "000000001",
        "010000000",
        "010000000",
        "011111110",
    ),
    # --- 별숲서점 (9w x 10h) ---
    "별": (
        "100010111",
        "111110001",
        "100010111",
        "111110001",
        "000000000",
        "011111110",
        "000000010",
        "011111110",
        "010000000",
        "011111110",
    ),
    "숲": (
        "000010000",
        "001101100",
        "011000110",
        "000000000",
        "111111111",
        "000010000",
        "000000000",
        "011111110",
        "001000100",
        "011111110",
    ),
    "서": (
        "001000001",
        "001000001",
        "010100001",
        "010100001",
        "010100111",
        "100010001",
        "100010001",
        "100010001",
        "000000001",
        "000000000",
    ),
    "점": (
        "111110001",
        "001000001",
        "010100111",
        "100010001",
        "100010001",
        "000000000",
        "001111100",
        "001000100",
        "001000100",
        "001111100",
    ),
    # --- 버들소방서 (9w x 10h) + civic 119 numerals ---
    "버": (
        "100010001",
        "100010001",
        "100010001",
        "111110001",
        "100010111",
        "100010001",
        "100010001",
        "111110001",
        "000000001",
        "000000000",
    ),
    "들": (
        "001111100",
        "001000000",
        "001111100",
        "000000000",
        "111111111",
        "0sssssss0",
        "000000010",
        "011111110",
        "010000000",
        "011111110",
    ),
    "소": (
        "000010000",
        "000010000",
        "000101000",
        "001000100",
        "011000110",
        "000000000",
        "000010000",
        "000010000",
        "111111111",
        "000000000",
    ),
    "방": (
        "100010100",
        "100010100",
        "111110111",
        "100010100",
        "111110100",
        "000000000",
        "001111100",
        "010000010",
        "010000010",
        "001111100",
    ),
    # Civic numerals for 119 (zero Latin letters)
    "1": (
        "0110",
        "1110",
        "0110",
        "0110",
        "0110",
        "0110",
        "0110",
        "0110",
        "1111",
        "0000",
    ),
    "9": (
        "011110",
        "110011",
        "110011",
        "110011",
        "011111",
        "000011",
        "000011",
        "110011",
        "011110",
        "000000",
    ),
}


def draw_framed_fascia_14(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    outer_col: RGBA,
    trim_hi: RGBA,
    trim_lo: RGBA,
    bg_main: RGBA,
    bg_top_sheen: RGBA,
) -> tuple[int, int, int, int]:
    """
    Draw a bold, crisp 15px tall framed fascia signboard (`y0 - 1 .. y0 + 13` inclusive),
    returning the 11px interior clip box (`y0 + 1 .. y0 + 11`) so 9x10 glyphs + 1px shadow fit cleanly.
    """
    fy0, y1 = y0 - 1, y0 + 13
    cv.frame(x0, fy0, x1, y1, outer_col)
    # 1px inner beveled metallic / wood / civic frame
    cv.hline(x0 + 1, x1 - 1, y0, trim_hi)
    cv.vline(x0 + 1, y0, y1 - 1, trim_hi)
    cv.hline(x0 + 1, x1 - 1, y1 - 1, trim_lo)
    cv.vline(x1 - 1, y0 + 1, y1 - 1, trim_lo)
    # 11px tall interior signboard face (y0 + 1 .. y0 + 11)
    ix0, iy0, ix1, iy1 = x0 + 2, y0 + 1, x1 - 2, y0 + 11
    cv.rect(ix0, iy0, ix1, iy1, bg_main)
    cv.hline(ix0, ix1, iy0, bg_top_sheen)
    return (ix0, iy0, ix1, iy1)


def draw_ac_unit(cv: Canvas, x0: int, y0: int, w: int = 9, h: int = 7) -> None:
    """Compact rooftop AC condenser with circular fan grille & status LED."""
    x1, y1 = x0 + w - 1, y0 + h - 1
    cv.rect(x0 + 1, y0 + 1, x1 + 1, y1 + 1, C("asphalt", 1))
    cv.frame(x0, y0, x1, y1, C("steel", 1))
    cv.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, C("coolwhite", 4))
    cv.hline(x0 + 1, x1 - 1, y0 + 1, C("coolwhite", 5))
    gx0, gy0 = x0 + 2, y0 + 2
    cv.rect(gx0, gy0, gx0 + 3, gy0 + 3, C("kuro", 0))
    cv.set(gx0, gy0, C("coolwhite", 3))
    cv.set(gx0 + 3, gy0, C("coolwhite", 3))
    cv.set(gx0, gy0 + 3, C("coolwhite", 3))
    cv.set(gx0 + 3, gy0 + 3, C("coolwhite", 3))
    cv.set(gx0 + 1, gy0 + 1, C("steel", 4))
    cv.set(gx0 + 2, gy0 + 2, C("steel", 3))
    if w >= 9:
        cv.set(x1 - 2, y0 + 2, C("green", 4))
        cv.set(x1 - 2, y0 + 4, C("steel", 2))
        cv.set(x1 - 2, y0 + 5, C("steel", 2))


def draw_foliage_cluster(cv: Canvas, cx: int, cy: int, rx: int, ry: int, mint: bool = False) -> None:
    """Clustered multi-tone pixel foliage tuft (never smooth circles)."""
    ramp = "green" if mint else "foliage"
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            d = abs(dx) * 2 + abs(dy) * 3
            n = ((dx * 7 + dy * 13) % 5) - 2
            if d + n <= rx * 2 + 1:
                if dy < 0 and dx <= 0:
                    sh = 5 if not mint else 4
                elif dy < 0:
                    sh = 4 if not mint else 3
                elif dy == 0:
                    sh = 3 if (dx + dy) % 2 == 0 else 4
                else:
                    sh = 2
                cv.set(cx + dx, cy + dy, C(ramp, sh))


# ==============================================================================
# 1. mc-bld-kr-olive.png — 64x96 (4x6 tiles), door_dx=1, door_w=2 (x=16..47)
# ==============================================================================
def build_kr_olive() -> Canvas:
    cv = Canvas(64, 96)

    # Right 3/4 building side shadow strip
    cv.rect(60, 5, 61, 93, C("kuro", 0))
    cv.vline(60, 6, 92, C("kuro", 1))

    # --- ROOFTOP CONDENSER & PLANTER TERRACE (y=1..22, ~24% top depth) ---
    cv.frame(2, 3, 59, 22, C("kuro", 0))
    cv.hline(3, 58, 3, C("kuro", 6))
    cv.hline(3, 58, 4, C("kuro", 4))
    cv.hline(4, 57, 5, C("kuro", 1))
    cv.rect(3, 4, 4, 21, C("kuro", 5))
    cv.rect(57, 4, 58, 21, C("kuro", 4))

    # Recessed membrane roof slab with coprime texture variation
    for y in range(6, 22):
        for x in range(5, 57):
            if (x - 5) % 13 == 0 or (y - 6) % 8 == 0:
                cv.set(x, y, C("kuro", 1))
            else:
                sh = 2 if (x * 3 + y * 5) % 7 != 0 else 3
                cv.set(x, y, C("kuro", sh))

    # Rooftop stair bulkhead on top-left (x=5..17, y=1..13)
    cv.rect(6, 3, 19, 14, C("asphalt", 1))
    cv.rect(4, 1, 18, 2, C("kuro", 6))
    cv.frame(4, 1, 18, 2, C("kuro", 0))
    cv.hline(5, 17, 1, C("kuro", 7))
    cv.rect(5, 3, 17, 13, C("kuro", 3))
    cv.frame(5, 3, 17, 13, C("kuro", 0))
    cv.vline(6, 4, 12, C("kuro", 4))
    cv.rect(11, 6, 15, 12, C("steel", 2))
    cv.frame(11, 6, 15, 12, C("kuro", 0))
    cv.set(14, 9, C("coolwhite", 5))
    cv.set(8, 6, C("green", 4))
    cv.hline(7, 9, 8, C("kuro", 1))
    cv.hline(7, 9, 10, C("kuro", 1))

    # Clean architectural skylight (x=21..34, y=8..16)
    cv.rect(22, 9, 35, 17, C("kuro", 1))
    cv.frame(21, 8, 34, 16, C("steel", 1))
    cv.frame(22, 9, 33, 15, C("steel", 5))
    for y in range(10, 15):
        for x in range(23, 33):
            d = (x - 23) + (y - 10)
            if x == 28:
                cv.set(x, y, C("steel", 3))
            elif d in (2, 3, 7):
                cv.set(x, y, C("glass", 6))
            elif d < 5:
                cv.set(x, y, C("glass", 4))
            else:
                cv.set(x, y, C("glass", 2))

    # Twin compact AC condensers along back parapet (x=37..45, x=47..55)
    draw_ac_unit(cv, 37, 6, 9, 7)
    draw_ac_unit(cv, 47, 6, 9, 7)
    cv.hline(37, 54, 14, C("steel", 3))
    cv.hline(37, 54, 15, C("kuro", 1))

    # Rooftop terrace planter boxes along front parapet (y=17..21)
    for px0, px1 in ((7, 18), (38, 54)):
        cv.rect(px0, 19, px1, 21, C("wood", 3))
        cv.hline(px0, px1, 19, C("cedar", 4))
        for fx in range(px0 + 1, px1, 3):
            draw_foliage_cluster(cv, fx + 1, 18, 2, 1, mint=(fx % 2 == 0))

    # Front parapet cornice with signature mint-olive trim (y=22..25)
    cv.rect(1, 22, 60, 25, C("kuro", 0))
    cv.hline(2, 59, 22, C("kuro", 7))
    cv.hline(2, 59, 23, C("foliage", 5))
    cv.hline(2, 59, 24, C("green", 3))
    cv.hline(2, 59, 25, C("kuro", 1))

    # --- 2F SLEEK CHARCOAL & MINT STUDIO FACADE (y=26..53) ---
    cv.rect(2, 26, 59, 53, C("kuro", 3))
    cv.vline(2, 26, 53, C("kuro", 0))
    cv.vline(59, 26, 53, C("kuro", 0))
    for px in (3, 4, 5, 21, 22, 39, 40, 56, 57, 58):
        shade = 4 if px in (3, 21, 39, 56) else (2 if px in (5, 22, 40, 58) else 3)
        cv.vline(px, 26, 53, C("kuro", shade))
    cv.vline(4, 28, 51, C("green", 3))
    cv.vline(57, 28, 51, C("green", 3))

    # 3 Studio chamfered showcase windows (x=7..19, 24..37, 42..54, y=28..49)
    for wx0, wx1 in ((7, 19), (24, 37), (42, 54)):
        cv.rect(wx0, 28, wx1, 49, C("kuro", 0))
        cv.set(wx0, 28, C("kuro", 3))
        cv.set(wx1, 28, C("kuro", 3))
        cv.hline(wx0 + 1, wx1 - 1, 28, C("steel", 5))
        cv.vline(wx0, 29, 48, C("steel", 4))
        cv.vline(wx1, 29, 48, C("steel", 3))

        ix0, ix1 = wx0 + 1, wx1 - 1
        cv.rect(ix0, 29, ix1, 37, C("coolwhite", 5))
        cv.rect(ix0, 38, ix1, 48, C("coolwhite", 4))
        cv.set(ix0 + 1, 30, C("white", 6))
        cv.set(ix0 + 2, 30, C("glass", 6))
        cv.set(ix0 + 1, 31, C("glass", 6))

        mid_x = (ix0 + ix1) // 2
        cv.vline(mid_x, 29, 32, C("kuro", 2))
        cv.hline(mid_x - 1, mid_x + 1, 33, C("green", 3))
        cv.hline(mid_x - 1, mid_x + 1, 34, C("white", 6))
        cv.set(mid_x, 35, C("coolwhite", 5))

        cv.hline(ix0 + 1, ix1 - 1, 44, C("steel", 4))
        cv.rect(ix0 + 2, 45, ix1 - 2, 48, C("coolwhite", 3))
        cv.set(ix0 + 2, 42, C("pink", 4))
        cv.set(ix0 + 2, 43, C("pink", 3))
        cv.set(ix0 + 4, 42, C("teal", 4))
        cv.set(ix0 + 4, 43, C("teal", 3))
        cv.set(ix1 - 2, 42, C("foliage", 5))
        cv.set(ix1 - 2, 43, C("foliage", 4))
        cv.hline(ix0, ix1, 38, C("kuro", 1))

        # Window planter strip (y=50..52)
        cv.rect(wx0 - 1, 51, wx1 + 1, 52, C("kuro", 1))
        cv.hline(wx0 - 1, wx1 + 1, 51, C("kuro", 4))
        for fx in range(wx0, wx1 + 1, 3):
            draw_foliage_cluster(cv, fx + 1, 50, 2, 1, mint=(fx % 2 == 0))
        cv.set(wx0 + 3, 49, C("white", 6))
        cv.set(wx1 - 3, 49, C("pink", 5))

    # --- BOLD 14px FRAMED FASCIA SIGNBOARD: "초록뷰티" + MINT LEAF (y=54..67) ---
    sign_clip = draw_framed_fascia_14(
        cv,
        x0=2,
        y0=54,
        x1=59,
        outer_col=C("kuro", 0),
        trim_hi=C("foliage", 5),
        trim_lo=C("green", 3),
        bg_main=C("kuro", 1),
        bg_top_sheen=C("kuro", 2),
    )
    # Crisp 10w x 10h twin mint-leaf + sparkle emblem at x=5..14, y=56..65
    mint_leaf_rows = (
        "0000011100",
        "0001111110",
        "001111s110",
        "0111s11100",
        "011s111000",
        "1101100110",
        "1011001111",
        "0110001s10",
        "0100000100",
        "0000000000",
    )
    cv.bitmap(
        5,
        56,
        mint_leaf_rows,
        fg=C("foliage", 6),
        sub=C("green", 3),
        shadow=C("kuro", 0),
        clip_box=sign_clip,
    )
    # Crisp silver-white beauty sparkle at top-left of leaf (x=6..8, y=56..58)
    cv.set(7, 56, C("coolwhite", 5))
    cv.set(6, 57, C("white", 6))
    cv.set(7, 57, C("white", 6))
    cv.set(8, 57, C("coolwhite", 5))
    cv.set(7, 58, C("coolwhite", 5))

    # Crisp 9w x 10h Hangul "초록뷰티" + 1px drop shadow (x=17..55, y=55..65)
    cv.text_hangul_10(
        17,
        55,
        ("초", "록", "뷰", "티"),
        fg=C("white", 6),
        sub=C("coolwhite", 3),
        shadow=C("kuro", 0),
        gap=1,
        clip_box=sign_clip,
    )

    # --- MINT-OLIVE ARCHITECTURAL CANOPY (y=68..72) ---
    for y in range(68, 72):
        for x in range(1, 61):
            stripe = ((x - 1) // 4) % 2 == 0
            if y == 71:
                cv.set(x, y, C("coolwhite", 5) if not stripe else C("foliage", 5))
            else:
                cv.set(x, y, C("green", 4 if y < 70 else 3) if stripe else C("foliage", 5 if y < 70 else 4))
    cv.vline(1, 68, 71, C("green", 1))
    cv.vline(60, 68, 71, C("green", 1))
    cv.hline(2, 59, 72, C("kuro", 0))

    # --- 1F BRIGHT COSMETICS SHELVES & DOUBLE GLASS DOORS AT x=16..47 (y=73..95) ---
    cv.rect(2, 73, 59, 93, C("kuro", 2))
    cv.vline(2, 73, 94, C("kuro", 0))
    cv.vline(59, 73, 94, C("kuro", 0))
    cv.vline(3, 73, 92, C("kuro", 4))
    cv.vline(58, 73, 92, C("kuro", 3))

    # Left crisp LED-lit cosmetics showcase window (x=4..15, y=74..90)
    cv.frame(4, 74, 15, 90, C("kuro", 0))
    cv.rect(5, 75, 14, 89, C("coolwhite", 5))
    cv.hline(5, 14, 75, C("white", 6))
    cv.set(6, 77, C("glass", 6))
    cv.hline(6, 13, 82, C("steel", 4))
    cv.rect(6, 86, 13, 89, C("steel", 3))
    cv.hline(6, 13, 86, C("coolwhite", 4))
    cv.rect(6, 79, 7, 81, C("pink", 4))
    cv.rect(9, 79, 10, 81, C("teal", 4))
    cv.rect(12, 78, 13, 81, C("blue", 4))
    cv.set(7, 84, C("green", 4))
    cv.set(7, 85, C("green", 3))
    cv.set(10, 84, C("pink", 3))
    cv.set(10, 85, C("pink", 4))
    cv.set(12, 84, C("teal", 3))
    cv.set(12, 85, C("teal", 4))

    # Right crisp LED-lit cosmetics showcase window (x=48..57, y=74..90)
    cv.frame(48, 74, 57, 90, C("kuro", 0))
    cv.rect(49, 75, 56, 89, C("coolwhite", 5))
    cv.hline(49, 56, 75, C("white", 6))
    cv.hline(50, 55, 81, C("steel", 4))
    cv.hline(50, 55, 86, C("steel", 4))
    cv.rect(50, 87, 55, 89, C("foliage", 4))
    for bx, col in ((50, C("pink", 4)), (52, C("green", 4)), (54, C("teal", 4))):
        cv.vline(bx, 78, 80, col)
        cv.vline(bx, 83, 85, col)

    # Sleek sidewalk promo standee at far right (x=51..56, y=85..94 — outside x=16..47 door!)
    cv.rect(51, 85, 56, 93, C("kuro", 1))
    cv.rect(52, 86, 55, 91, C("white", 6))
    cv.hline(52, 55, 86, C("foliage", 5))
    cv.rect(53, 88, 54, 89, C("pink", 4))
    cv.set(51, 94, C("kuro", 1))
    cv.set(56, 94, C("kuro", 1))

    # Centered double glass entrance spanning door_dx=1, door_w=2 (x=16..47, y=74..95)
    cv.rect(16, 74, 47, 94, C("green", 3))
    cv.frame(16, 74, 47, 94, C("kuro", 0))
    cv.hline(17, 46, 74, C("foliage", 5))
    # Illuminated transom header (y=75..77)
    cv.rect(18, 75, 45, 77, C("coolwhite", 5))
    cv.hline(19, 44, 76, C("white", 6))
    cv.rect(28, 75, 35, 77, C("green", 4))
    cv.hline(29, 34, 76, C("white", 6))

    # Double glass door leaves (x=18..45, y=78..93)
    cv.rect(18, 78, 45, 93, C("kuro", 1))
    cv.frame(19, 78, 31, 92, C("steel", 5))
    cv.frame(32, 78, 44, 92, C("steel", 5))
    for lx0, lx1 in ((20, 30), (33, 43)):
        for y in range(79, 91):
            for x in range(lx0, lx1 + 1):
                d = (x - lx0) + (y - 79)
                if d in (3, 4, 10):
                    cv.set(x, y, C("glass", 6))
                elif y < 85:
                    cv.set(x, y, C("glass", 4))
                else:
                    cv.set(x, y, C("coolwhite", 4) if (x + y) % 3 == 0 else C("glass", 3))
        cv.hline(lx0, lx1, 91, C("steel", 4))
    cv.vline(29, 83, 88, C("white", 6))
    cv.vline(34, 83, 88, C("white", 6))

    # Sidewalk plinth & recessed entrance step (y=92..95)
    cv.rect(2, 92, 15, 94, C("pavement", 4))
    cv.hline(2, 15, 92, C("pavement", 5))
    cv.rect(48, 92, 50, 94, C("pavement", 4))
    cv.rect(57, 92, 59, 94, C("pavement", 3))
    cv.rect(19, 92, 44, 93, C("green", 2))
    cv.hline(21, 42, 92, C("foliage", 4))
    cv.rect(16, 94, 47, 95, C("coolwhite", 4))
    cv.hline(17, 46, 94, C("coolwhite", 5))
    cv.hline(2, 15, 95, C("pavement", 1))
    cv.hline(48, 60, 95, C("pavement", 1))

    return cv


# ==============================================================================
# 2. mc-bld-kr-vet.png — 64x96 (4x6 tiles), door_dx=1, door_w=2 (x=16..47)
# ==============================================================================
def build_kr_vet() -> Canvas:
    cv = Canvas(64, 96)

    # Soft right-side 3/4 drop shadow
    cv.rect(60, 5, 61, 93, C("kuro", 1))
    cv.vline(60, 6, 92, C("kuro", 2))

    # --- 3/4 ROOF SKYLIGHT & CLINIC AC (y=2..22, ~24% top depth) ---
    cv.frame(2, 3, 59, 22, C("kuro", 1))
    cv.hline(3, 58, 3, C("coolwhite", 5))
    cv.hline(3, 58, 4, C("coolwhite", 3))
    cv.hline(4, 57, 5, C("steel", 2))
    cv.rect(3, 4, 4, 21, C("coolwhite", 4))
    cv.rect(57, 4, 58, 21, C("coolwhite", 3))

    for y in range(6, 22):
        for x in range(5, 57):
            if (x - 5) % 12 == 0 or (y - 6) % 7 == 0:
                cv.set(x, y, C("steel", 3))
            else:
                cv.set(x, y, C("steel", 4 if (x + y * 3) % 5 != 0 else 5))

    # Bright 3/4 clinic roof skylight (x=8..31, y=7..18)
    cv.rect(9, 8, 32, 19, C("steel", 2))
    cv.frame(8, 7, 31, 18, C("steel", 2))
    cv.frame(9, 8, 30, 17, C("coolwhite", 5))
    for y in range(9, 17):
        for x in range(10, 30):
            if x in (16, 23) or y == 13:
                cv.set(x, y, C("coolwhite", 4))
            else:
                d = (x - 10) + (y - 9)
                if d in (2, 3, 9, 15):
                    cv.set(x, y, C("glass", 6))
                elif y < 13:
                    cv.set(x, y, C("glass", 5))
                else:
                    cv.set(x, y, C("glass", 3))

    # Rotary turbine vent & clinic HVAC AC condenser (x=36..55, y=6..15)
    cv.rect(37, 12, 43, 15, C("steel", 2))
    cv.rect(37, 10, 41, 14, C("steel", 3))
    cv.rect(36, 7, 42, 10, C("steel", 4))
    cv.hline(37, 41, 6, C("steel", 6))
    cv.vline(37, 7, 10, C("steel", 6))
    cv.vline(39, 7, 10, C("steel", 2))
    cv.vline(41, 7, 10, C("steel", 5))
    draw_ac_unit(cv, 46, 7, 9, 7)

    # Front parapet cornice in clinical white porcelain & mint-teal (y=22..25)
    cv.rect(1, 22, 60, 25, C("kuro", 1))
    cv.hline(2, 59, 22, C("white", 6))
    cv.hline(2, 59, 23, C("coolwhite", 4))
    cv.hline(2, 59, 24, C("teal", 4))
    cv.hline(2, 59, 25, C("kuro", 2))

    # --- 2F CLINICAL COOL-WHITE PORCELAIN & MINT-TEAL FACADE (y=26..53) ---
    for y in range(26, 54):
        course = (y - 26) // 6
        for x in range(2, 60):
            if (y - 26) % 6 == 0:
                cv.set(x, y, C("coolwhite", 2))
            elif (x + course * 5) % 11 == 0:
                cv.set(x, y, C("coolwhite", 3))
            else:
                cv.set(x, y, C("coolwhite", 4 if x < 48 else 3))
    cv.vline(2, 26, 53, C("kuro", 1))
    cv.vline(59, 26, 53, C("kuro", 1))
    for qy in range(27, 52, 6):
        cv.rect(3, qy, 5, qy + 3, C("coolwhite", 5))
        cv.rect(56, qy, 58, qy + 3, C("steel", 5))

    # Two welcoming 2F grooming / inpatient windows (x=8..28, x=34..54, y=28..48)
    for idx, (wx0, wx1) in enumerate(((8, 28), (34, 54))):
        cv.rect(wx0 - 1, 27, wx1 + 1, 28, C("teal", 4))
        cv.hline(wx0 - 1, wx1 + 1, 27, C("teal", 5))
        cv.frame(wx0, 28, wx1, 48, C("teal", 1))
        cv.frame(wx0 + 1, 29, wx1 - 1, 47, C("teal", 4))

        ix0, ix1 = wx0 + 2, wx1 - 2
        cv.rect(ix0, 30, ix1, 46, C("coolwhite", 5))
        mid_x = (ix0 + ix1) // 2
        cv.hline(mid_x - 2, mid_x + 2, 30, C("white", 6))
        cv.hline(mid_x - 1, mid_x + 1, 31, C("glass", 6))

        for cy in range(30, 46):
            w_curt = 3 if cy < 38 else 2
            cv.hline(ix0, ix0 + w_curt - 1, cy, C("coolwhite", 3 if cy % 2 == 0 else 4))
            cv.hline(ix1 - w_curt + 1, ix1, cy, C("coolwhite", 2 if cy % 2 == 0 else 3))
        cv.hline(ix0, ix0 + 2, 39, C("teal", 4))
        cv.hline(ix1 - 2, ix1, 39, C("teal", 4))

        if idx == 0:
            cv.rect(mid_x - 4, 43, mid_x + 4, 46, C("steel", 5))
            cv.hline(mid_x - 4, mid_x + 4, 43, C("white", 6))
            cv.rect(mid_x - 1, 40, mid_x + 1, 42, C("white", 5))
            cv.rect(mid_x, 38, mid_x + 2, 40, C("white", 6))
            cv.set(mid_x - 1, 38, C("kuro", 3))
            cv.set(mid_x + 2, 39, C("kuro", 1))
        else:
            cv.hline(ix0 + 3, ix1 - 3, 38, C("steel", 4))
            cv.rect(mid_x - 3, 36, mid_x - 2, 37, C("teal", 4))
            cv.rect(mid_x + 1, 36, mid_x + 2, 37, C("pink", 4))
            cv.rect(mid_x - 3, 43, mid_x + 3, 46, C("teal", 4))
            cv.rect(mid_x - 1, 41, mid_x + 1, 43, C("white", 6))

        cv.vline(mid_x, 29, 47, C("teal", 2))

        # Silver-stone sill + potted herbs (y=49..52)
        cv.rect(wx0 - 1, 49, wx1 + 1, 50, C("coolwhite", 5))
        cv.hline(wx0 - 1, wx1 + 1, 51, C("steel", 3))
        for px in (wx0 + 4, mid_x, wx1 - 4):
            cv.rect(px - 1, 48, px + 1, 49, C("pink", 3))
            draw_foliage_cluster(cv, px, 46, 2, 1, mint=True)

    # --- BOLD 14px FRAMED TEAL-MINT FASCIA: "동물병원" + PAW/CROSS (y=54..67) ---
    cv.hline(2, 59, 53, C("coolwhite", 5))
    sign_clip = draw_framed_fascia_14(
        cv,
        x0=2,
        y0=54,
        x1=59,
        outer_col=C("teal", 0),
        trim_hi=C("coolwhite", 5),
        trim_lo=C("teal", 5),
        bg_main=C("teal", 2),
        bg_top_sheen=C("teal", 3),
    )

    # Cute 11w x 10h white paw-print with centered green veterinary cross (x=4..14, y=56..65)
    paw_cross_rows = (
        "00011011000",
        "00011011000",
        "11000000011",
        "11000000011",
        "00011111000",
        "00111s11100",
        "0011sss1100",
        "00111s11100",
        "00011111000",
        "00000000000",
    )
    cv.bitmap(
        4,
        56,
        paw_cross_rows,
        fg=C("white", 6),
        sub=C("green", 4),
        shadow=C("teal", 0),
        clip_box=sign_clip,
    )
    cv.set(9, 62, C("green", 5))

    # Crisp 9w x 10h Hangul "동물병원" + 1px drop shadow (x=17..55, y=55..65)
    cv.text_hangul_10(
        17,
        55,
        ("동", "물", "병", "원"),
        fg=C("white", 6),
        sub=C("coolwhite", 3),
        shadow=C("teal", 0),
        gap=1,
        clip_box=sign_clip,
    )

    # --- CRISP TEAL & COOL-WHITE STRIPED AWNING (y=68..72) ---
    for y in range(68, 72):
        for x in range(2, 60):
            stripe = ((x - 2) // 4) % 2 == 0
            if y == 71:
                if (x % 2) == 0:
                    cv.set(x, y, C("teal", 4) if stripe else C("coolwhite", 5))
                else:
                    cv.set(x, y, C("teal", 1))
            else:
                cv.set(x, y, C("teal", 3 if y == 70 else 4) if stripe else C("coolwhite", 5 if y == 68 else 4))
    cv.hline(2, 59, 72, C("kuro", 2))

    # --- 1F CLINICAL WHITE RECEPTION & DOUBLE GLASS DOORS AT x=16..47 (y=73..95) ---
    cv.rect(2, 73, 59, 93, C("coolwhite", 4))
    cv.vline(2, 73, 94, C("kuro", 1))
    cv.vline(59, 73, 94, C("kuro", 1))
    cv.vline(3, 73, 92, C("coolwhite", 5))
    cv.vline(58, 73, 92, C("coolwhite", 3))

    # Left reception window (x=4..15, y=75..90)
    cv.frame(4, 75, 15, 90, C("teal", 1))
    cv.frame(5, 76, 14, 89, C("teal", 4))
    cv.rect(6, 77, 13, 88, C("coolwhite", 5))
    cv.hline(7, 12, 77, C("white", 6))
    cv.rect(6, 85, 13, 88, C("steel", 4))
    cv.hline(6, 13, 85, C("white", 6))
    cv.rect(8, 81, 12, 84, C("teal", 4))
    cv.hline(9, 11, 80, C("teal", 2))
    cv.rect(10, 82, 11, 83, C("kuro", 1))
    cv.hline(8, 12, 83, C("coolwhite", 5))

    # Right waiting-room window (x=48..57, y=75..90)
    cv.frame(48, 75, 57, 90, C("teal", 1))
    cv.frame(49, 76, 56, 89, C("teal", 4))
    cv.rect(50, 77, 55, 88, C("coolwhite", 5))
    cv.hline(51, 54, 77, C("white", 6))
    cv.vline(54, 80, 87, C("steel", 4))
    cv.hline(52, 55, 80, C("coolwhite", 4))
    cv.hline(53, 55, 83, C("coolwhite", 4))
    cv.rect(50, 86, 53, 88, C("teal", 3))

    # Potted sage shrub on right sidewalk (x=51..57, y=87..94 — outside x=16..47 door!)
    draw_foliage_cluster(cv, 54, 88, 3, 2, mint=False)
    cv.rect(52, 91, 56, 94, C("steel", 4))
    cv.hline(51, 57, 90, C("coolwhite", 5))

    # Centered double glass entrance spanning door_dx=1, door_w=2 (x=16..47, y=74..95)
    cv.rect(16, 74, 47, 94, C("teal", 3))
    cv.frame(16, 74, 47, 94, C("teal", 0))
    cv.hline(17, 46, 74, C("teal", 5))
    cv.rect(18, 75, 45, 77, C("coolwhite", 5))
    cv.hline(20, 43, 76, C("white", 6))

    cv.rect(18, 78, 45, 93, C("teal", 1))
    cv.frame(19, 78, 31, 92, C("coolwhite", 5))
    cv.frame(32, 78, 44, 92, C("coolwhite", 5))
    for lx0, lx1 in ((20, 30), (33, 43)):
        for y in range(79, 90):
            for x in range(lx0, lx1 + 1):
                d = (x - lx0) + (y - 79)
                if d in (2, 3, 9):
                    cv.set(x, y, C("glass", 6))
                elif y < 85:
                    cv.set(x, y, C("glass", 4))
                else:
                    cv.set(x, y, C("coolwhite", 4) if (x + y) % 2 == 0 else C("glass", 5))
        cv.rect(lx0, 90, lx1, 91, C("teal", 4))
    cv.vline(29, 83, 87, C("white", 6))
    cv.vline(34, 83, 87, C("white", 6))

    # Granite base plinth & recessed entrance step (y=92..95)
    cv.rect(2, 92, 15, 94, C("steel", 4))
    cv.rect(48, 92, 50, 94, C("steel", 4))
    cv.rect(19, 92, 44, 93, C("teal", 2))
    cv.hline(22, 41, 92, C("teal", 5))
    cv.rect(16, 94, 47, 95, C("coolwhite", 4))
    cv.hline(17, 46, 94, C("coolwhite", 5))
    cv.hline(2, 15, 95, C("kuro", 2))
    cv.hline(48, 60, 95, C("kuro", 2))

    return cv


# ==============================================================================
# 3. mc-bld-kr-bookcafe.png — 80x112 (5x7 tiles), door_dx=2, door_w=1 (x=32..47)
# ==============================================================================
def build_kr_bookcafe() -> Canvas:
    cv = Canvas(80, 112)

    # Right 3/4 building shadow strip
    cv.rect(76, 5, 77, 109, C("kawara", 0))
    cv.vline(76, 6, 108, C("kawara", 1))

    # --- 3/4 SLATE & STEEL ROOFTOP PERGOLA TERRACE (y=0..23) ---
    cv.frame(3, 3, 75, 23, C("kawara", 0))
    cv.hline(4, 74, 3, C("coolwhite", 4))
    cv.hline(4, 74, 4, C("kawara", 4))
    cv.rect(4, 4, 5, 22, C("coolwhite", 4))
    cv.rect(73, 4, 74, 22, C("kawara", 5))

    # Cool blue-slate terrace pavers (y=5..22)
    for y in range(5, 23):
        plank_row = (y - 5) // 3
        for x in range(6, 73):
            if (y - 5) % 3 == 0:
                cv.set(x, y, C("kawara", 2))
            elif (x + plank_row * 5) % 13 == 0:
                cv.set(x, y, C("kawara", 3))
            else:
                sh = 4 if (x + plank_row * 3) % 5 != 0 else 5
                cv.set(x, y, C("kawara", sh))

    # Slate rooftop stair bulkhead on top-left (x=5..20, y=0..15)
    cv.rect(7, 3, 22, 16, C("kawara", 1))
    cv.rect(4, 0, 21, 2, C("coolwhite", 4))
    cv.frame(4, 0, 21, 2, C("kawara", 0))
    cv.hline(5, 20, 0, C("coolwhite", 5))
    for y in range(3, 15):
        for x in range(5, 20):
            if y % 3 == 0:
                cv.set(x, y, C("kawara", 2))
            else:
                cv.set(x, y, C("kawara", 4 if (x + y * 3) % 5 != 0 else 3))
    cv.frame(5, 2, 20, 15, C("kawara", 0))
    cv.rect(11, 5, 16, 14, C("steel", 3))
    cv.frame(11, 5, 16, 14, C("kuro", 1))
    cv.set(15, 10, C("white", 6))
    cv.set(8, 6, C("white", 6))
    cv.set(8, 7, C("glass", 5))

    # 3/4 dark-steel pergola posts, overhead rafters & moonlight string bulbs (x=22..72, y=1..14)
    cv.hline(22, 72, 2, C("steel", 4))
    cv.hline(22, 72, 3, C("kuro", 2))
    cv.hline(24, 71, 7, C("steel", 3))
    for rx in range(25, 71, 4):
        cv.vline(rx, 1, 8, C("steel", 4))
        cv.set(rx + 1, 8, C("kuro", 1))
    for px in (23, 47, 71):
        cv.vline(px, 2, 14, C("kuro", 1))
        cv.vline(px + 1, 2, 14, C("steel", 4))
    for lx in range(27, 70, 6):
        cv.set(lx, 5, C("white", 6))
        cv.set(lx, 6, C("glass", 6))

    # Rooftop cafe bistro table & chairs (x=50..63, y=11..19)
    cv.rect(50, 13, 52, 17, C("kuro", 2))
    cv.rect(61, 13, 63, 17, C("kuro", 2))
    cv.rect(53, 12, 60, 15, C("coolwhite", 4))
    cv.hline(54, 59, 12, C("white", 6))
    cv.vline(56, 16, 18, C("kuro", 1))
    cv.set(55, 13, C("blue", 4))
    cv.set(58, 13, C("white", 6))

    # Wrought-iron front terrace railing & potted shrubs (y=17..22)
    cv.hline(6, 72, 18, C("kuro", 0))
    for rx in range(7, 72, 3):
        cv.vline(rx, 19, 22, C("kuro", 1))
    for bx0, bx1 in ((8, 19), (26, 39), (64, 72)):
        cv.rect(bx0, 19, bx1, 22, C("steel", 3))
        cv.hline(bx0, bx1, 19, C("coolwhite", 4))
        for fx in range(bx0 + 1, bx1, 3):
            draw_foliage_cluster(cv, fx + 1, 17, 2, 1, mint=False)

    # Molded silver-granite & slate cornice (y=24..26)
    cv.rect(2, 24, 76, 26, C("kawara", 0))
    cv.hline(3, 75, 24, C("coolwhite", 5))
    for x in range(3, 76):
        cv.set(x, 25, C("kawara", 3) if x % 2 == 0 else C("coolwhite", 3))
    cv.hline(3, 75, 26, C("kawara", 1))

    # --- 3F & 2F STAGGERED BLUE-SLATE ASHLAR FACADE (y=27..88) ---
    for y in range(27, 89):
        course = (y - 27) // 3
        is_mortar_h = (y - 27) % 3 == 0
        for x in range(3, 76):
            if is_mortar_h:
                cv.set(x, y, C("kawara", 2 if (x + course * 2) % 3 != 0 else 1))
            elif (x + (course % 2) * 3) % 6 == 0:
                cv.set(x, y, C("kawara", 2))
            else:
                v = (x * 5 + course * 7) % 11
                sh = 5 if (v == 0 and x < 55) else (3 if v in (1, 2) else 4)
                cv.set(x, y, C("kawara", sh))
    cv.vline(3, 27, 109, C("kawara", 0))
    cv.vline(75, 27, 109, C("kawara", 0))

    # Silver-granite corner quoins
    for qy in range(28, 72, 6):
        cv.rect(4, qy, 6, qy + 3, C("coolwhite", 4))
        cv.rect(72, qy, 74, qy + 3, C("coolwhite", 3))

    # Silver-granite belt-course between 3F and 2F (y=50..51)
    cv.hline(3, 75, 50, C("coolwhite", 4))
    cv.hline(3, 75, 51, C("kawara", 1))

    def draw_book_window(wx0: int, wy0: int, wx1: int, wy1: int, floor_idx: int) -> None:
        cv.hline(wx0 - 1, wx1 + 1, wy0 - 1, C("coolwhite", 4))
        cv.rect(wx0 - 1, wy1 + 1, wx1 + 1, wy1 + 2, C("coolwhite", 4))
        cv.hline(wx0 - 1, wx1 + 1, wy1 + 1, C("coolwhite", 5))
        cv.frame(wx0, wy0, wx1, wy1, C("kuro", 0))
        cv.frame(wx0 + 1, wy0 + 1, wx1 - 1, wy1 - 1, C("steel", 4))

        ix0, iy0, ix1, iy1 = wx0 + 2, wy0 + 2, wx1 - 2, wy1 - 2
        cv.rect(ix0, iy0, ix1, iy1, C("coolwhite", 4))
        cv.rect(ix0, iy0, ix1, iy0 + 2, C("white", 6))

        spine_cols = (
            C("blue", 4),
            C("red", 3),
            C("coolwhite", 5),
            C("teal", 3),
            C("navy", 4),
            C("pink", 3),
            C("blue", 3),
            C("green", 3),
        )
        for sy in range(iy0 + 3, iy1, 4):
            cv.hline(ix0, ix1, sy, C("kuro", 3))
            for sx in range(ix0, ix1 + 1):
                if sy + 2 <= iy1:
                    col = spine_cols[(sx * 3 + sy * 5 + floor_idx) % len(spine_cols)]
                    cv.vline(sx, sy + 1, min(iy1, sy + 2), col)

        mx = (ix0 + ix1) // 2
        cv.hline(mx - 1, mx + 1, iy1 - 2, C("white", 6))
        cv.set(mx, iy1 - 3, C("glass", 6))
        cv.set(ix0, iy0, C("glass", 6))

        cv.vline(mx, wy0 + 1, wy1 - 1, C("kuro", 1))
        cv.hline(wx0 + 1, wx1 - 1, wy0 + 6, C("kuro", 1))

    # 3F & 2F tall mullioned bookshelf windows
    for wx0, wx1 in ((10, 25), (32, 47), (54, 69)):
        draw_book_window(wx0, 29, wx1, 47, floor_idx=3)
        draw_book_window(wx0, 54, wx1, 71, floor_idx=2)

    # --- BOLD 14px MIDNIGHT-NAVY & SILVER FASCIA: "별숲서점" + OPEN BOOK (y=75..88) ---
    cv.hline(7, 71, 74, C("kawara", 1))
    sign_clip = draw_framed_fascia_14(
        cv,
        x0=7,
        y0=75,
        x1=71,
        outer_col=C("navy", 0),
        trim_hi=C("coolwhite", 5),
        trim_lo=C("steel", 4),
        bg_main=C("navy", 1),
        bg_top_sheen=C("navy", 2),
    )
    # Brushed-chrome corner rivets inside signboard panel
    for rx in (10, 68):
        cv.set(rx, 78, C("white", 6))
        cv.set(rx, 85, C("coolwhite", 4))

    # Flanking cool-white wall sconces on outer slate piers (x=5 & x=73, y=79..84)
    for sx in (5, 73):
        cv.set(sx, 79, C("white", 6))
        cv.rect(sx - 1, 80, sx + 1, 82, C("coolwhite", 5))
        cv.hline(sx - 1, sx + 1, 79, C("kuro", 1))
        cv.vline(sx, 83, 84, C("steel", 4))

    # Crisp 11w x 9h open-book + star emblem in white & cyan (x=12..22, y=77..85)
    open_book_rows = (
        "00000100000",
        "01110001110",
        "11111011111",
        "1s1s101s1s1",
        "11111011111",
        "1s1s101s1s1",
        "11111011111",
        "01111111110",
        "00001110000",
    )
    cv.bitmap(
        12,
        77,
        open_book_rows,
        fg=C("white", 6),
        sub=C("coolwhite", 3),
        shadow=C("navy", 0),
        clip_box=sign_clip,
    )
    cv.set(17, 77, C("glass", 6))  # bright silver-blue star above open book
    cv.vline(17, 79, 84, C("blue", 4))
    cv.set(17, 85, C("red", 4))  # crimson bookmark ribbon tip

    # Crisp 9w x 10h Hangul "별숲서점" + 1px drop shadow (x=26..64, y=76..86)
    cv.text_hangul_10(
        26,
        76,
        ("별", "숲", "서", "점"),
        fg=C("white", 6),
        sub=C("coolwhite", 3),
        shadow=C("navy", 0),
        gap=1,
        clip_box=sign_clip,
    )

    # --- 1F CHARCOAL-STEEL BAY WINDOWS & GLASS DOOR AT x=32..47 (y=89..111) ---
    cv.rect(3, 89, 75, 90, C("kuro", 1))
    cv.hline(4, 74, 89, C("steel", 5))
    cv.hline(4, 74, 90, C("kuro", 3))

    cv.rect(3, 91, 75, 109, C("kuro", 2))
    cv.vline(3, 91, 110, C("kuro", 0))
    cv.vline(75, 91, 110, C("kuro", 0))
    cv.vline(4, 91, 108, C("kuro", 4))
    cv.vline(74, 91, 108, C("kuro", 3))

    # Left featured book display bay window (x=6..30, y=92..105)
    cv.frame(6, 92, 30, 105, C("kuro", 0))
    cv.frame(7, 93, 29, 104, C("steel", 4))
    cv.rect(8, 94, 28, 103, C("coolwhite", 5))
    cv.hline(9, 27, 94, C("white", 6))
    cv.hline(8, 28, 101, C("steel", 4))
    cv.rect(10, 97, 13, 100, C("red", 3))
    cv.set(11, 98, C("white", 6))
    cv.rect(16, 96, 19, 100, C("teal", 3))
    cv.hline(17, 18, 97, C("white", 6))
    cv.rect(22, 97, 25, 100, C("blue", 3))
    cv.set(23, 98, C("white", 6))
    cv.vline(18, 93, 104, C("kuro", 2))
    cv.rect(6, 106, 30, 109, C("kuro", 3))
    cv.frame(8, 107, 17, 108, C("steel", 4))
    cv.frame(19, 107, 28, 108, C("steel", 4))

    # Right reading cafe bay window (x=49..73, y=92..105)
    cv.frame(49, 92, 73, 105, C("kuro", 0))
    cv.frame(50, 93, 72, 104, C("steel", 4))
    cv.rect(51, 94, 71, 103, C("coolwhite", 5))
    cv.hline(52, 70, 94, C("white", 6))
    cv.vline(61, 94, 96, C("kuro", 2))
    cv.hline(60, 62, 97, C("blue", 4))
    cv.set(61, 98, C("white", 6))
    cv.rect(52, 100, 70, 103, C("steel", 4))
    cv.rect(55, 98, 58, 100, C("steel", 5))
    cv.rect(65, 98, 67, 100, C("teal", 4))
    cv.vline(61, 93, 104, C("kuro", 2))
    cv.rect(49, 106, 73, 109, C("kuro", 3))
    cv.frame(57, 107, 67, 108, C("steel", 4))

    # Slate A-frame menu board at x=49..55, y=101..110 (strictly outside x=32..47 door!)
    cv.rect(49, 101, 55, 109, C("steel", 4))
    cv.hline(49, 55, 101, C("coolwhite", 5))
    cv.rect(50, 102, 54, 107, C("kuro", 1))
    cv.hline(51, 53, 103, C("white", 6))
    cv.hline(51, 53, 105, C("glass", 5))
    cv.set(52, 106, C("teal", 4))
    cv.set(49, 110, C("kuro", 2))
    cv.set(55, 110, C("kuro", 2))

    # Potted shrub on far right (x=69..74, y=102..110)
    draw_foliage_cluster(cv, 71, 104, 2, 2, mint=False)
    cv.rect(69, 107, 73, 110, C("kawara", 4))
    cv.hline(69, 73, 107, C("coolwhite", 4))

    # Center steel-framed glass door at x=32..47 (door_dx=2, door_w=1)
    cv.rect(32, 91, 47, 110, C("kuro", 2))
    cv.frame(32, 91, 47, 110, C("kuro", 0))
    cv.rect(34, 92, 45, 93, C("coolwhite", 5))
    cv.hline(35, 44, 92, C("white", 6))
    cv.frame(34, 94, 45, 109, C("steel", 5))
    cv.rect(35, 95, 44, 108, C("kuro", 3))
    cv.frame(36, 96, 43, 104, C("kuro", 1))
    for y in range(97, 104):
        for x in range(37, 43):
            if (x - 37) + (y - 97) in (2, 3):
                cv.set(x, y, C("glass", 6))
            elif y < 101:
                cv.set(x, y, C("glass", 4))
            else:
                cv.set(x, y, C("coolwhite", 4) if (x + y) % 2 == 0 else C("glass", 3))
    cv.frame(36, 106, 43, 108, C("steel", 5))
    cv.set(43, 103, C("white", 6))
    cv.set(43, 104, C("coolwhite", 4))

    # Granite plinth & doorstep (y=109..111)
    cv.hline(3, 31, 110, C("steel", 3))
    cv.hline(48, 75, 110, C("steel", 3))
    cv.rect(32, 109, 47, 111, C("coolwhite", 4))
    cv.hline(33, 46, 109, C("coolwhite", 5))
    cv.hline(3, 31, 111, C("pavement", 1))
    cv.hline(48, 76, 111, C("pavement", 1))

    return cv


# ==============================================================================
# 4. mc-bld-kr-firestation.png — 96x112 (6x7 tiles), door_dx=4, door_w=1 (x=64..79)
# ==============================================================================
def build_kr_firestation() -> Canvas:
    cv = Canvas(96, 112)

    # Right 3/4 building shadow strip
    cv.rect(92, 6, 93, 109, C("pavement", 0))
    cv.vline(92, 7, 108, C("concrete", 1))

    # --- RECESSED 3/4 CONCRETE ROOFTOP: SIREN TOWER & HOSE RACK (y=0..24) ---
    cv.frame(3, 4, 91, 24, C("concrete", 0))
    cv.hline(4, 90, 4, C("concrete", 6))
    cv.hline(4, 90, 5, C("concrete", 4))
    cv.hline(5, 89, 6, C("concrete", 2))
    cv.rect(4, 5, 5, 23, C("concrete", 5))
    cv.rect(89, 5, 90, 23, C("concrete", 4))
    cv.rect(61, 4, 63, 5, C("red", 4))

    for y in range(7, 24):
        for x in range(6, 89):
            if (x - 6) % 14 == 0 or (y - 7) % 8 == 0:
                cv.set(x, y, C("concrete", 2))
            else:
                cv.set(x, y, C("concrete", 3 if (x * 5 + y * 3) % 7 != 0 else 4))

    # 1) Hose-drying rack on left roof (x=10..33, y=8..20)
    cv.rect(11, 18, 34, 21, C("concrete", 2))
    cv.hline(10, 33, 9, C("steel", 5))
    cv.hline(10, 33, 10, C("steel", 2))
    cv.vline(10, 9, 20, C("steel", 2))
    cv.vline(11, 9, 20, C("steel", 4))
    cv.vline(32, 9, 20, C("steel", 4))
    cv.vline(33, 9, 20, C("steel", 2))
    for hx in (14, 18, 22, 26, 29):
        cv.vline(hx, 10, 19, C("cream", 6))
        cv.vline(hx + 1, 10, 19, C("cream", 4))
        cv.hline(hx, hx + 1, 13, C("red", 3))
        cv.hline(hx, hx + 1, 19, C("steel", 5))

    # 2) Twin commercial HVAC units in center roof (x=39..58, y=8..19)
    draw_ac_unit(cv, 39, 8, 9, 7)
    draw_ac_unit(cv, 50, 8, 9, 7)
    cv.rect(39, 17, 58, 19, C("steel", 4))
    cv.hline(39, 58, 17, C("steel", 5))
    cv.hline(39, 58, 19, C("steel", 2))

    # 3) Red-and-white communications / siren tower on right roof (x=69..79, y=0..20)
    cv.rect(73, 18, 82, 21, C("concrete", 2))
    cv.rect(71, 17, 77, 20, C("concrete", 5))
    cv.frame(71, 17, 77, 20, C("concrete", 1))
    for y in range(2, 17):
        band_red = ((y - 2) // 3) % 2 == 0
        col_l = C("red", 4) if band_red else C("white", 6)
        col_r = C("red", 2) if band_red else C("white", 4)
        w_half = 1 if y < 8 else 2
        cv.set(74 - w_half, y, col_l)
        cv.set(74 + w_half, y, col_r)
        if y % 2 == 0:
            cv.hline(74 - w_half, 74 + w_half, y, col_l)
    cv.set(74, 0, C("red", 4))
    cv.set(74, 1, C("orange", 5))
    cv.rect(70, 3, 72, 5, C("steel", 5))
    cv.vline(70, 2, 6, C("steel", 3))
    cv.rect(76, 3, 78, 5, C("steel", 5))
    cv.vline(78, 2, 6, C("steel", 2))

    # Front parapet cornice (y=24..27)
    cv.rect(2, 24, 92, 27, C("concrete", 0))
    cv.hline(3, 91, 24, C("concrete", 6))
    cv.hline(3, 91, 25, C("concrete", 5))
    cv.hline(3, 91, 26, C("red", 3))
    cv.hline(3, 91, 27, C("concrete", 1))

    # --- MODERN STONE 3F & 2F CREW WINDOWS + CRIMSON PILASTER (y=28..65) ---
    for y in range(28, 66):
        course = (y - 28) // 8
        for x in range(3, 92):
            if (y - 28) % 8 == 0:
                cv.set(x, y, C("concrete", 4))
            elif (x + course * 7) % 16 == 0:
                cv.set(x, y, C("concrete", 4))
            else:
                cv.set(x, y, C("concrete", 5 if x < 78 else 4))
    cv.vline(3, 28, 109, C("concrete", 0))
    cv.vline(91, 28, 109, C("concrete", 0))

    # Signature Korean 119 crimson vertical accent pilaster (x=61..63, y=28..109)
    cv.rect(61, 28, 63, 109, C("red", 2))
    cv.vline(61, 28, 109, C("red", 4))
    cv.vline(62, 28, 109, C("red", 3))
    cv.vline(63, 28, 109, C("red", 0))
    for py in range(34, 64, 8):
        cv.hline(61, 62, py, C("brick", 3))

    def draw_ribbon_window(wx0: int, wy0: int, wx1: int, wy1: int, mullions: Sequence[int]) -> None:
        cv.hline(wx0, wx1, wy0 - 1, C("concrete", 6))
        cv.frame(wx0, wy0, wx1, wy1, C("steel", 1))
        cv.hline(wx0, wx1, wy1 + 1, C("concrete", 3))
        for y in range(wy0 + 1, wy1):
            for x in range(wx0 + 1, wx1):
                d = (x - wx0 + y - wy0) % 17
                if y <= wy0 + 2:
                    cv.set(x, y, C("coolwhite", 4 if y == wy0 + 1 else 3))
                elif d in (3, 4):
                    cv.set(x, y, C("glass", 6))
                elif y >= wy1 - 3 and (x // 4) % 3 == 1:
                    cv.set(x, y, C("cream", 5))
                elif y < (wy0 + wy1) // 2:
                    cv.set(x, y, C("glass", 3))
                else:
                    cv.set(x, y, C("glass", 2))
        cv.hline(wx0 + 1, wx1 - 1, wy0 + 4, C("steel", 2))
        for mx in mullions:
            cv.vline(mx, wy0 + 1, wy1 - 1, C("steel", 2))
            cv.vline(mx + 1, wy0 + 1, wy1 - 1, C("steel", 4))

    draw_ribbon_window(7, 30, 57, 43, (19, 32, 45))
    draw_ribbon_window(67, 30, 87, 43, (77,))
    draw_ribbon_window(7, 49, 57, 62, (19, 32, 45))
    draw_ribbon_window(67, 49, 87, 62, (77,))

    # --- BOLD 14px CRIMSON-AND-WHITE CIVIC FASCIA: FLAME + "119 버들소방서" (y=66..79) ---
    cv.hline(3, 91, 65, C("concrete", 6))
    sign_clip = draw_framed_fascia_14(
        cv,
        x0=3,
        y0=66,
        x1=91,
        outer_col=C("red", 0),
        trim_hi=C("white", 6),
        trim_lo=C("white", 4),
        bg_main=C("red", 2),
        bg_top_sheen=C("red", 3),
    )

    # Korean 119 Flame Crest (9w x 10h at x=7..15, y=68..77)
    flame_crest_rows = (
        "000111000",
        "0111s1110",
        "111sss111",
        "11ss1ss11",
        "11s111s11",
        "11ss1ss11",
        "111sss111",
        "011111110",
        "001111100",
        "000000000",
    )
    cv.bitmap(
        7,
        68,
        flame_crest_rows,
        fg=C("white", 6),
        sub=C("orange", 4),
        shadow=C("red", 0),
        clip_box=sign_clip,
    )
    cv.vline(11, 70, 73, C("yellow", 5))
    cv.set(11, 74, C("red", 3))

    # Crisp golden-yellow "119" civic numerals (x=18..33, y=67..77)
    cv.text_hangul_10(
        18,
        67,
        ("1", "1", "9"),
        fg=C("yellow", 5),
        shadow=C("red", 0),
        gap=1,
        clip_box=sign_clip,
    )

    # Crisp 9w x 10h Hangul "버들소방서" + 1px drop shadow (x=37..85, y=67..77)
    cv.text_hangul_10(
        37,
        67,
        ("버", "들", "소", "방", "서"),
        fg=C("white", 6),
        sub=C("white", 2),
        shadow=C("red", 0),
        gap=1,
        clip_box=sign_clip,
    )

    # --- 1F TWIN CRIMSON BAY SHUTTERS (x=6..60) & PEDESTRIAN DOOR AT x=64..79 (y=80..111) ---
    cv.hline(3, 91, 80, C("concrete", 2))
    cv.rect(4, 81, 60, 108, C("concrete", 5))
    cv.rect(64, 81, 90, 108, C("concrete", 5))

    # Twin crimson roll-up fire-engine bay shutters on the left (x=8..31 & x=35..58 inside x=6..60)
    for bx0, bx1 in ((8, 31), (35, 58)):
        cv.rect(bx0, 82, bx1, 108, C("red", 3))
        cv.frame(bx0, 82, bx1, 108, C("red", 0))
        cv.hline(bx0 + 1, bx1 - 1, 82, C("red", 4))

        rx0, rx1 = bx0 + 2, bx1 - 2
        cv.rect(rx0, 84, rx1, 107, C("steel", 5))

        # Glazed upper vision panels showing subtle red fire-engine cab & yellow lightbar inside
        cv.rect(rx0, 84, rx1, 89, C("red", 2))
        for px0, px1 in ((rx0 + 1, rx0 + 5), (rx0 + 7, rx0 + 12), (rx0 + 14, rx1 - 1)):
            cv.frame(px0, 84, px1, 89, C("steel", 2))
            for vy in range(85, 89):
                for vx in range(px0 + 1, px1):
                    if vx == px0 + 1 and vy == 85:
                        cv.set(vx, vy, C("glass", 6))
                    elif vy >= 87:
                        cv.set(vx, vy, C("red", 3) if vy == 88 else C("yellow", 4))
                    else:
                        cv.set(vx, vy, C("glass", 2))

        # Horizontal steel roller slats (y=90..107)
        for sy in range(90, 108):
            mod = (sy - 90) % 3
            if mod == 0:
                cv.hline(rx0, rx1, sy, C("steel", 6))
            elif mod == 1:
                cv.hline(rx0, rx1, sy, C("steel", 4))
            else:
                cv.hline(rx0, rx1, sy, C("steel", 2))
        mid_b = (rx0 + rx1) // 2
        cv.hline(mid_b - 1, mid_b + 1, 102, C("kuro", 1))
        cv.hline(rx0, rx1, 108, C("asphalt", 1))

    # Dispatch warning strobe on center pier (x=33, y=84..86)
    cv.set(33, 84, C("orange", 5))
    cv.set(33, 85, C("red", 4))
    cv.set(33, 86, C("steel", 2))

    # Yellow/dark safety bollards framing x=6..60 (x=6..7, 32..33, 59..60, y=103..109)
    for bol_x in (6, 32, 59):
        for by in range(103, 110):
            col = C("yellow", 4) if ((by - 103) // 2) % 2 == 0 else C("kuro", 1)
            cv.hline(bol_x, bol_x + 1, by, col)
        cv.hline(bol_x, bol_x + 1, 103, C("yellow", 5))

    # Pedestrian glass entrance strictly inside door_dx=4, door_w=1 (x=64..79, y=82..111)
    cv.frame(65, 82, 78, 109, C("steel", 1))
    cv.frame(66, 83, 77, 92, C("steel", 5))
    cv.rect(67, 84, 76, 91, C("glass", 4))
    cv.hline(68, 75, 85, C("cream", 6))
    cv.hline(66, 77, 93, C("red", 3))

    cv.frame(65, 94, 78, 109, C("steel", 1))
    cv.frame(66, 94, 77, 108, C("steel", 5))
    for y in range(95, 107):
        for x in range(67, 77):
            if x in (71, 72):
                cv.set(x, y, C("steel", 3 if x == 71 else 2))
            elif (x - 67) + (y - 95) in (2, 3, 8):
                cv.set(x, y, C("glass", 6))
            elif y < 101:
                cv.set(x, y, C("glass", 4))
            else:
                cv.set(x, y, C("cream", 5) if (x + y) % 2 == 0 else C("glass", 3))
    cv.hline(67, 76, 107, C("steel", 4))
    cv.vline(70, 99, 103, C("white", 6))
    cv.vline(73, 99, 103, C("white", 6))

    # Glowing red emergency wall beacon & civic plaque on right pier (x=81..86, y=84..99)
    for dy in range(-1, 3):
        for dx in range(-1, 3):
            if 81 <= 83 + dx <= 86:
                cv.set(83 + dx, 85 + dy, C("brick", 6))
    cv.rect(82, 84, 84, 86, C("red", 4))
    cv.set(83, 84, C("orange", 5))
    cv.set(83, 85, C("yellow", 5))
    cv.hline(82, 84, 87, C("steel", 2))
    cv.frame(81, 92, 86, 98, C("steel", 2))
    cv.rect(82, 93, 85, 97, C("white", 6))
    cv.hline(82, 85, 93, C("red", 3))
    cv.hline(82, 84, 95, C("kuro", 2))
    cv.hline(82, 85, 96, C("kuro", 3))

    # Driveway apron & pedestrian entrance step (y=109..111)
    cv.rect(4, 109, 63, 110, C("pavement", 5))
    for x in range(8, 59, 4):
        cv.hline(x, min(58, x + 1), 110, C("yellow", 4))
    cv.rect(80, 109, 91, 110, C("concrete", 4))
    cv.rect(64, 109, 79, 111, C("concrete", 5))
    cv.hline(65, 78, 109, C("concrete", 6))
    cv.hline(4, 63, 111, C("pavement", 2))
    cv.hline(80, 92, 111, C("pavement", 1))

    return cv


def validate_and_save(
    cv: Canvas,
    out_path: Path,
    allowed_rgb: set[tuple[int, int, int]],
    expected_size: tuple[int, int],
) -> SpriteReport:
    """
    Validate candidate PNG programmatically via `objectgen_v2.palette.verify_sprite`
    BEFORE writing to `out_path`.
    """
    assert (cv.w, cv.h) == expected_size, f"Expected {expected_size}, got {(cv.w, cv.h)}"
    # Verify zero ASCII Latin letters exist in GLYPHS_10 keys
    for k in GLYPHS_10:
        assert not ("A" <= k <= "Z" or "a" <= k <= "z"), f"Latin glyph forbidden: {k!r}"

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out_path.parent) as tmp_dir:
        tmp_path = Path(tmp_dir) / out_path.name
        cv.img.save(tmp_path, format="PNG")
        rep = verify_sprite(tmp_path, allowed_rgb, forbid_pure_black=True)
        if (
            not rep.ok
            or rep.palette_violations != 0
            or rep.alpha_violations != 0
            or rep.pure_black_pixels != 0
        ):
            raise RuntimeError(
                f"Pre-save validation failed for {out_path.name}: "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"pure_black={rep.pure_black_pixels} errors={rep.errors}"
            )
        tmp_path.replace(out_path)

    return verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)


def main() -> int:
    allowed_rgb = load_palette(PALETTE_PATH)
    targets = (
        ("mc-bld-kr-olive.png", (64, 96), build_kr_olive),
        ("mc-bld-kr-vet.png", (64, 96), build_kr_vet),
        ("mc-bld-kr-bookcafe.png", (80, 112), build_kr_bookcafe),
        ("mc-bld-kr-firestation.png", (96, 112), build_kr_firestation),
    )

    for filename, expected_size, builder in targets:
        cv = builder()
        rep = validate_and_save(cv, OUT_DIR / filename, allowed_rgb, expected_size)
        print(
            f"[PASS] {filename:26s} {rep.width:2d}x{rep.height:3d} "
            f"opaque={rep.opaque_pixels:4d} colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} sha256={rep.pixel_sha256[:12]}"
        )

    print(f"\nSummary: {len(targets)}/{len(targets)} PASS -> {OUT_DIR.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
