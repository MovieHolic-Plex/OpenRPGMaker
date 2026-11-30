#!/usr/bin/env python3
"""Worker U-06: Replacement 3/4 Mid/High-Rise Urban Buildings (6 sprites, Carbon Medium 1-pass).

Replaces flat legacy vector-box buildings with authentic 3/4 top-down Korean/urban architecture
strictly locked to `fable-city.json` (pv=0, av=0, pure_black=0, zero Latin letters):
  1. mc-bld-bank-A.png        (112x128, 7x8,  entrance dx=2..4 x=32..79) - 중앙은행
  2. mc-bld-mid4-C.png        (96x144,  6x9,  entrance dx=2..3 x=32..63) - 제일약국
  3. mc-bld-hospital-A.png    (112x160, 7x10, entrance dx=2..4 x=32..79) - 시민병원
  4. mc-bld-apt-balcony-A.png (96x176,  6x11, entrance dx=2..3 x=32..63) - 105동 발코니 아파트
  5. mc-bld-hotel-A.png       (112x176, 7x11, entrance dx=2..4 x=32..79) - 서울호텔
  6. mc-bld-office-wide-C.png (128x176, 8x11, entrance dx=3..4 x=48..79) - 대한빌딩
"""
from __future__ import annotations

import json
import shutil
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
    """Typed accessor for `fable-city.json` color ramps."""

    def __init__(self, path: Path) -> None:
        raw = json.loads(path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        for name, hex_list in raw["ramps"].items():
            self.ramps[name] = [
                (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
                for h in hex_list
            ]

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]


class Canvas:
    """Integer-grid RGBA pixel canvas with zero alpha blending."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[RGBA]] = [[TRANSPARENT for _ in range(w)] for _ in range(h)]

    def set(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = col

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
        shadow: RGBA | None = None,
        top_glint: RGBA | None = None,
    ) -> int:
        if shadow is not None:
            for dy, r in enumerate(rows):
                for dx, ch in enumerate(r):
                    if ch == "1":
                        self.set(x0 + dx + 1, y0 + dy + 1, shadow)
                        self.set(x0 + dx, y0 + dy + 1, shadow)
        max_w = 0
        for dy, r in enumerate(rows):
            max_w = max(max_w, len(r))
            for dx, ch in enumerate(r):
                if ch == "1":
                    col = top_glint if (top_glint is not None and dy == 0) else fg
                    self.set(x0 + dx, y0 + dy, col)
        return max_w

    def text_hangul(
        self,
        x0: int,
        y0: int,
        glyphs: Sequence[Sequence[str]],
        fg: RGBA,
        shadow: RGBA | None = None,
        gap: int = 2,
        top_glint: RGBA | None = None,
    ) -> None:
        cx = x0
        for g in glyphs:
            gy = y0 - max(0, len(g) - 10)
            w = self.bitmap(cx, gy, g, fg, shadow=shadow, top_glint=top_glint)
            cx += w + gap

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        flat: list[RGBA] = [col for row in self.px for col in row]
        im.putdata(flat)
        return im


# ---------------------------------------------------------------------------
# Hand-tuned crisp 9w x 10h Hangul pixel glyphs (zero Latin letters)
# ---------------------------------------------------------------------------
GLYPHS_10: dict[str, tuple[str, ...]] = {
    # 중앙은행
    "중": (
        "011111110",
        "000101000",
        "011000110",
        "000000000",
        "111111111",
        "000010000",
        "000000000",
        "001111100",
        "011000110",
        "001111100",
    ),
    "앙": (
        "011100100",
        "100010100",
        "100010111",
        "100010100",
        "011100100",
        "000000000",
        "001111100",
        "010000010",
        "010000010",
        "001111100",
    ),
    "은": (
        "001111100",
        "010000010",
        "010000010",
        "001111100",
        "000000000",
        "111111111",
        "000000000",
        "011000000",
        "011000000",
        "011111110",
    ),
    "행": (
        "001000101",
        "111110101",
        "000000111",
        "011100101",
        "100010101",
        "011100101",
        "000000000",
        "001111100",
        "010000010",
        "001111100",
    ),
    # 제일약국
    "제": (
        "000000101",
        "111100101",
        "001000101",
        "010100101",
        "010101101",
        "100100101",
        "100100101",
        "100100101",
        "000000101",
        "000000000",
    ),
    "일": (
        "011100010",
        "100010010",
        "100010010",
        "011100010",
        "000000000",
        "011111110",
        "000000010",
        "011111110",
        "010000000",
        "011111110",
    ),
    "약": (
        "011100100",
        "100010111",
        "100010100",
        "100010111",
        "011100100",
        "000000000",
        "011111110",
        "000000010",
        "000000010",
        "000000010",
    ),
    "국": (
        "011111110",
        "000000010",
        "000000010",
        "000000000",
        "111111111",
        "000010000",
        "000000000",
        "011111110",
        "000000010",
        "000000010",
    ),
    # 시민병원
    "시": (
        "000000010",
        "001100010",
        "001100010",
        "011110010",
        "010010010",
        "110011010",
        "100001010",
        "100001010",
        "000000010",
        "000000000",
    ),
    "민": (
        "111110010",
        "100010010",
        "100010010",
        "100010010",
        "111110010",
        "000000010",
        "000000000",
        "011000000",
        "011000000",
        "011111110",
    ),
    "병": (
        "100100010",
        "100101110",
        "111100010",
        "100101110",
        "111100010",
        "000000010",
        "000000000",
        "001111100",
        "010000010",
        "001111100",
    ),
    "원": (
        "011100010",
        "100010010",
        "011100010",
        "000000010",
        "111110010",
        "001001110",
        "000000000",
        "011000000",
        "011000000",
        "011111110",
    ),
    # 서울호텔 (울 & 텔 align bottom baseline inside 12px fascia field so ㄹ preserves all 3 bars)
    "서": (
        "000000010",
        "001000010",
        "001000010",
        "010100010",
        "010101110",
        "100010010",
        "100010010",
        "100010010",
        "000000010",
        "000000000",
    ),
    "울": (
        "001111100",
        "010000010",
        "001111100",
        "000000000",
        "111111111",
        "000010000",
        "011111110",
        "000000010",
        "011111110",
        "010000000",
        "011111110",
    ),
    "호": (
        "000111000",
        "011111110",
        "000000000",
        "001111100",
        "010000010",
        "001111100",
        "000000000",
        "000010000",
        "000010000",
        "111111111",
    ),
    "텔": (
        "111100101",
        "100000101",
        "111101101",
        "100000101",
        "111100101",
        "000000000",
        "011111110",
        "000000010",
        "011111110",
        "010000000",
        "011111110",
    ),
    # 대한빌딩
    "대": (
        "000001001",
        "111101001",
        "100001001",
        "100001001",
        "100001111",
        "100001001",
        "100001001",
        "111101001",
        "000001001",
        "000000000",
    ),
    "한": (
        "001000100",
        "111110100",
        "000000100",
        "011100111",
        "100010100",
        "011100100",
        "000000000",
        "011000000",
        "011000000",
        "011111110",
    ),
    "빌": (
        "100010010",
        "111110010",
        "100010010",
        "111110010",
        "000000000",
        "011111110",
        "000000010",
        "011111110",
        "010000000",
        "011111110",
    ),
    "딩": (
        "111110010",
        "100000010",
        "100000010",
        "100000010",
        "111110010",
        "000000010",
        "000000000",
        "001111100",
        "010000010",
        "001111100",
    ),
}

# Crisp numeric glyphs for apartment building number 105 (zero Latin letters)
DIGITS_7: dict[str, tuple[str, ...]] = {
    "1": (
        "010",
        "110",
        "010",
        "010",
        "010",
        "010",
        "111",
    ),
    "0": (
        "0110",
        "1001",
        "1001",
        "1001",
        "1001",
        "1001",
        "0110",
    ),
    "5": (
        "1111",
        "1000",
        "1110",
        "0001",
        "0001",
        "1001",
        "0110",
    ),
}


# ---------------------------------------------------------------------------
# Shared Architectural Helpers
# ---------------------------------------------------------------------------
def coprime_hash(x: int, y: int, mod: int = 17) -> int:
    return (x * 7 + y * 13 + (x // 5) * 3) % mod


def draw_side_return(
    cv: Canvas,
    pb: PaletteBank,
    x_side: int,
    y_start: int,
    y_end: int,
    ramp: str = "kuro",
    idx_inner: int = 2,
    idx_outer: int = 1,
) -> None:
    """2px 3/4 shaded right-hand building return wall for 3D mass."""
    cv.vline(x_side, y_start, y_end, pb.c(ramp, idx_inner))
    cv.vline(x_side + 1, y_start + 1, y_end, pb.c(ramp, idx_outer))
    for y in range(y_start + 4, y_end - 2, 11):
        cv.set(x_side, y, pb.c(ramp, max(0, idx_inner - 1)))


def draw_hvac_chiller(
    cv: Canvas,
    pb: PaletteBank,
    x0: int,
    y0: int,
    w: int,
    h: int,
    shadow_col: RGBA,
) -> None:
    """Detailed commercial 3/4 rooftop HVAC chiller with circular fan & louvers."""
    cv.rect(x0 + 2, y0 + 2, x0 + w + 1, y0 + h + 1, shadow_col)
    cv.rect(x0, y0, x0 + w - 1, y0 + h - 1, pb.c("steel", 1))
    # Top lid (3px 3/4 bevel)
    cv.rect(x0 + 1, y0 + 1, x0 + w - 2, y0 + 2, pb.c("white", 6))
    cv.hline(x0 + 1, x0 + w - 2, y0 + 3, pb.c("coolwhite", 4))
    # Front housing
    cv.rect(x0 + 1, y0 + 4, x0 + w - 2, y0 + h - 2, pb.c("coolwhite", 5))
    cv.hline(x0 + 1, x0 + w - 2, y0 + h - 2, pb.c("steel", 4))
    # Circular fan housing on left side
    fx0 = x0 + 2
    fy0 = y0 + 4
    fsz = min(h - 6, max(5, (w * 3) // 5 - 2))
    cv.rect(fx0, fy0, fx0 + fsz, fy0 + fsz - 1, pb.c("kuro", 1))
    # Chamfer corners of fan circle
    cv.set(fx0, fy0, pb.c("steel", 4))
    cv.set(fx0 + fsz, fy0, pb.c("steel", 4))
    cv.set(fx0, fy0 + fsz - 1, pb.c("steel", 4))
    cv.set(fx0 + fsz, fy0 + fsz - 1, pb.c("steel", 4))
    # Fan blades
    cx = fx0 + fsz // 2
    cy = fy0 + (fsz - 1) // 2
    cv.hline(fx0 + 1, fx0 + fsz - 1, cy, pb.c("steel", 4))
    cv.vline(cx, fy0 + 1, fy0 + fsz - 2, pb.c("steel", 4))
    cv.set(cx, cy, pb.c("steel", 6))
    # Right side louver vents & LED
    lx0 = fx0 + fsz + 2
    lx1 = x0 + w - 3
    if lx1 >= lx0:
        cv.set(lx1, fy0, pb.c("green", 4))
        for ly in range(fy0 + 2, y0 + h - 2, 2):
            cv.hline(lx0, lx1, ly, pb.c("steel", 3))


def draw_shrub_cluster(
    cv: Canvas,
    pb: PaletteBank,
    x0: int,
    y0: int,
    w: int,
    h: int,
    flower_ramp: str | None = None,
) -> None:
    """Multi-lobed Beodeul/Keyaki-standard clustered shrub (zero lollipop ellipses)."""
    for dy in range(h):
        for dx in range(w):
            # Multi-lobed scalloped crown edge
            lobe = ((dx * 5 + 3) % 7) // 3
            if dy == 0 and (dx in (0, w - 1) or lobe == 0):
                continue
            if dy == 1 and dx in (0, w - 1) and lobe == 0:
                continue
            hval = coprime_hash(x0 + dx, y0 + dy, 13)
            if dy <= 1:
                col = pb.c("foliage", 5 if dx < (w * 2) // 3 else 4)
            elif dy >= h - 2:
                col = pb.c("foliage", 1 if hval < 6 else 2)
            else:
                # Clustered 2-3px leaf pockets
                pocket = ((dx // 2) * 3 + (dy // 2) * 5) % 5
                if pocket == 0 and dx < w - 2:
                    col = pb.c("foliage", 5)
                elif pocket in (1, 2):
                    col = pb.c("foliage", 4)
                elif pocket == 3:
                    col = pb.c("foliage", 3)
                else:
                    col = pb.c("foliage", 2)
            cv.set(x0 + dx, y0 + dy, col)
    if flower_ramp is not None:
        for dx in range(2, w - 2, 5):
            fy = y0 + 1 + ((dx * 3) % max(1, h - 3))
            cv.set(x0 + dx, fy, pb.c(flower_ramp, 4))


# ---------------------------------------------------------------------------
# 1. mc-bld-bank-A.png (112x128, 7x8, entrance dx=2..4 x=32..79) - 중앙은행
# ---------------------------------------------------------------------------
def build_bank_a(pb: PaletteBank) -> Canvas:
    w, h = 112, 128
    cv = Canvas(w, h)

    # 3/4 right-side return wall (x=110..111, y=9..127)
    draw_side_return(cv, pb, 110, 9, 127, "stone", 1, 0)

    # --- 3/4 Recessed Stone Roof (24px top depth: y=3..26) ---
    cv.rect(1, 3, 109, 26, pb.c("stone", 0))
    # Sunlit granite parapet coping
    cv.hline(2, 108, 4, pb.c("white", 6))
    cv.hline(2, 108, 5, pb.c("stone", 6))
    cv.vline(2, 4, 25, pb.c("white", 5))
    cv.vline(3, 5, 25, pb.c("stone", 6))
    cv.vline(107, 5, 25, pb.c("stone", 5))
    cv.vline(108, 4, 25, pb.c("stone", 3))
    # Inner parapet drop wall (north/west shadow)
    cv.rect(4, 6, 106, 8, pb.c("concrete", 1))
    cv.hline(4, 106, 9, pb.c("pavement", 2))
    cv.vline(4, 6, 25, pb.c("concrete", 1))
    # Stone paver roof deck (x=5..106, y=10..25)
    for y in range(10, 26):
        for x in range(5, 107):
            stag = 5 if ((y - 10) // 4) % 2 else 0
            if (y - 10) % 4 == 0 or (x + stag) % 10 == 0:
                col = pb.c("pavement", 2)
            else:
                col = pb.c("pavement", 4 if coprime_hash(x, y, 7) < 4 else 3)
            cv.set(x, y, col)
    # Front parapet lip + scupper drains
    cv.hline(2, 108, 25, pb.c("stone", 5))
    cv.hline(1, 109, 26, pb.c("stone", 2))
    cv.rect(7, 23, 9, 24, pb.c("kuro", 1))
    cv.rect(101, 23, 103, 24, pb.c("kuro", 1))

    # Vaulted 4-bay glass skylight on roof left (x=11..48, y=6..21)
    cv.rect(13, 8, 50, 23, pb.c("pavement", 1))  # cast shadow
    cv.rect(11, 6, 48, 21, pb.c("stone", 1))
    cv.frame(12, 7, 47, 20, pb.c("white", 6))
    cv.hline(12, 47, 20, pb.c("stone", 4))
    for bx in (13, 21, 29, 37):
        bw = 7 if bx < 37 else 9
        for gy in range(8, 20):
            for gx in range(bx, bx + bw):
                d = (gx - bx) + (gy - 8)
                if d in (3, 4, 9):
                    gcol = pb.c("glass", 6)
                elif gy < 12:
                    gcol = pb.c("blue", 4)
                elif gy < 16:
                    gcol = pb.c("glass", 4)
                else:
                    gcol = pb.c("glass", 2)
                cv.set(gx, gy, gcol)
        if bx < 37:
            cv.vline(bx + bw, 8, 19, pb.c("steel", 2))

    # Twin HVAC chillers on roof right + galvanized duct (x=56..102)
    cv.rect(66, 20, 92, 22, pb.c("steel", 4))
    cv.hline(66, 92, 20, pb.c("steel", 6))
    cv.hline(66, 92, 22, pb.c("steel", 2))
    draw_hvac_chiller(cv, pb, 56, 6, 21, 13, pb.c("pavement", 1))
    draw_hvac_chiller(cv, pb, 81, 8, 21, 13, pb.c("pavement", 1))

    # --- Classical Crown Cornice (y=27..31, 1px overhang x=0..110) ---
    cv.hline(0, 110, 27, pb.c("white", 6))
    cv.hline(0, 110, 28, pb.c("stone", 6))
    for x in range(1, 110):
        cv.set(x, 29, pb.c("stone", 5 if (x % 3 != 0) else 2))
    cv.hline(1, 109, 30, pb.c("stone", 4))
    cv.hline(1, 109, 31, pb.c("stone", 1))

    # --- Limestone & Granite Upper Facade (3F y=32..56, 2F y=57..81) ---
    for y in range(32, 82):
        for x in range(1, 110):
            if x in (1, 109):
                cv.set(x, y, pb.c("stone", 1))
            elif (y - 32) % 6 == 0:
                cv.set(x, y, pb.c("stone", 4))
            else:
                stag = 7 if ((y - 32) // 6) % 2 else 0
                if (x + stag) % 14 == 0:
                    cv.set(x, y, pb.c("stone", 4))
                else:
                    hval = coprime_hash(x, y, 11)
                    cv.set(x, y, pb.c("stone", 6 if hval < 5 else 5) if hval < 9 else pb.c("cream", 5))

    # 4 Fluted Stone Pilasters framing 3 grand window bays
    pilasters = ((2, 9), (33, 39), (71, 77), (101, 108))
    for px0, px1 in pilasters:
        # Capital (y=32..34) & base (y=79..81)
        cv.rect(px0, 32, px1, 34, pb.c("white", 6))
        cv.hline(px0, px1, 34, pb.c("stone", 3))
        for y in range(35, 80):
            for x in range(px0, px1 + 1):
                rel = x - px0
                if rel == 0:
                    col = pb.c("white", 6)
                elif rel == px1 - px0:
                    col = pb.c("stone", 2)
                elif rel % 2 == 1:
                    col = pb.c("stone", 4)  # flute groove
                else:
                    col = pb.c("stone", 6)  # flute ridge
                cv.set(x, y, col)
        cv.rect(px0, 80, px1, 81, pb.c("stone", 5))

    # Molded spandrel belt between 3F and 2F (y=56..58)
    cv.hline(2, 108, 56, pb.c("white", 6))
    cv.hline(2, 108, 57, pb.c("stone", 5))
    cv.hline(2, 108, 58, pb.c("stone", 2))

    # 3F Arched Mullioned Windows (y=35..53) & 2F Mullioned Windows (y=60..78)
    bays = ((11, 31, 3), (41, 69, 4), (79, 99, 3))
    for wx0, wx1, n_panes in bays:
        # 3F arched stone surround & keystone
        cv.rect(wx0, 35, wx1, 53, pb.c("steel", 1))
        # Arched corner spandrels
        for dx, dy in ((0, 0), (1, 0), (0, 1)):
            cv.set(wx0 + dx, 35 + dy, pb.c("stone", 5))
            cv.set(wx1 - dx, 35 + dy, pb.c("stone", 4))
        mid_x = (wx0 + wx1) // 2
        cv.rect(mid_x - 1, 34, mid_x + 1, 35, pb.c("white", 6))  # keystone
        # 3F glass panes
        inner_w = wx1 - wx0 - 1
        pw = inner_w // n_panes
        for p in range(n_panes):
            gx0 = wx0 + 1 + p * pw
            gx1 = (wx1 - 1) if p == n_panes - 1 else (gx0 + pw - 2)
            for gy in range(36, 53):
                if gy == 36 and (gx0 == wx0 + 1 and p == 0):
                    pass
                for gx in range(gx0, gx1 + 1):
                    if gy == 36 and (gx == wx0 + 1 or gx == wx1 - 1):
                        cv.set(gx, gy, pb.c("steel", 1))
                        continue
                    d = (gx - gx0) + (gy - 36)
                    if gy == 40:
                        cv.set(gx, gy, pb.c("steel", 4))  # arched transom bar
                    elif d in (2, 3, 8):
                        cv.set(gx, gy, pb.c("glass", 6))
                    elif gy < 43:
                        cv.set(gx, gy, pb.c("blue", 3))
                    elif gy < 50:
                        cv.set(gx, gy, pb.c("glass", 3))
                    else:
                        cv.set(gx, gy, pb.c("cream", 5))  # banking mezzanine light
            if p < n_panes - 1:
                cv.vline(gx1 + 1, 36, 52, pb.c("steel", 4))
        # Projecting 3F stone sill (y=54..55)
        cv.hline(wx0 - 1, wx1 + 1, 54, pb.c("white", 6))
        cv.hline(wx0 - 1, wx1 + 1, 55, pb.c("stone", 3))

        # 2F rectangular mullioned windows (y=60..78)
        cv.rect(wx0 - 1, 59, wx1 + 1, 59, pb.c("stone", 6))
        cv.rect(wx0, 60, wx1, 77, pb.c("steel", 1))
        for p in range(n_panes):
            gx0 = wx0 + 1 + p * pw
            gx1 = (wx1 - 1) if p == n_panes - 1 else (gx0 + pw - 2)
            for gy in range(61, 77):
                for gx in range(gx0, gx1 + 1):
                    d = (gx - gx0) + (gy - 61)
                    if gy == 65:
                        cv.set(gx, gy, pb.c("steel", 4))
                    elif d in (3, 4):
                        cv.set(gx, gy, pb.c("glass", 6))
                    elif gy >= 74:
                        cv.set(gx, gy, pb.c("coolwhite", 5 if gy % 2 == 0 else 3))  # crisp blinds
                    elif gy < 69:
                        cv.set(gx, gy, pb.c("glass", 4))
                    else:
                        cv.set(gx, gy, pb.c("glass", 2))
            if p < n_panes - 1:
                cv.vline(gx1 + 1, 61, 76, pb.c("steel", 4))
        cv.hline(wx0 - 1, wx1 + 1, 78, pb.c("white", 6))
        cv.hline(wx0 - 1, wx1 + 1, 79, pb.c("stone", 3))

    # --- Bold 14px Cobalt-Blue & White Framed Fascia Signboard (y=82..95) ---
    cv.rect(2, 82, 108, 95, pb.c("navy", 0))
    # Crisp 4-sided white architectural frame
    cv.hline(3, 107, 82, pb.c("white", 6))
    cv.hline(3, 107, 95, pb.c("coolwhite", 4))
    cv.vline(3, 82, 95, pb.c("white", 6))
    cv.vline(107, 82, 95, pb.c("coolwhite", 3))
    # 12px cobalt-blue illuminated signboard body (y=83..94)
    for y in range(83, 95):
        b_idx = 3 if y <= 84 else (2 if y <= 90 else 1)
        cv.hline(4, 106, y, pb.c("blue", b_idx))
    cv.hline(4, 106, 83, pb.c("blue", 4))  # top inner light sheen

    # Left Diamond Crest Emblem (center x=16, y=88)
    cx, cy = 16, 88
    for dy in range(-5, 6):
        span = 5 - abs(dy)
        for dx in range(-span, span + 1):
            dist = abs(dx) + abs(dy)
            if dist == 5:
                cv.set(cx + dx + 1, cy + dy + 1, pb.c("navy", 0))
    for dy in range(-5, 6):
        span = 5 - abs(dy)
        for dx in range(-span, span + 1):
            dist = abs(dx) + abs(dy)
            if dist >= 4:
                col = pb.c("yellow", 5 if (dx + dy < 0) else 3)
            elif dist == 3:
                col = pb.c("white", 6)
            elif dist <= 1:
                col = pb.c("yellow", 5)
            else:
                col = pb.c("blue", 3)
            cv.set(cx + dx, cy + dy, col)

    # Crisp 9w x 10h Hangul: 중앙은행 (x=30..71, y=84..93 + 1px shadow at y=94)
    cv.text_hangul(
        30,
        84,
        [GLYPHS_10["중"], GLYPHS_10["앙"], GLYPHS_10["은"], GLYPHS_10["행"]],
        fg=pb.c("white", 6),
        shadow=pb.c("navy", 0),
        gap=2,
    )

    # Right corporate banking accent stripes (x=80..102)
    cv.rect(80, 86, 102, 87, pb.c("yellow", 4))
    cv.hline(80, 102, 86, pb.c("yellow", 5))
    cv.hline(80, 102, 89, pb.c("white", 6))
    cv.hline(84, 102, 91, pb.c("glass", 5))

    # --- 1F Granite Base, ATM Booth & Grand Triple-Bay Glass Lobby (y=96..127) ---
    cv.hline(1, 109, 96, pb.c("pavement", 1))  # fascia shadow
    for y in range(97, 128):
        for x in range(1, 110):
            if x in (1, 109):
                cv.set(x, y, pb.c("pavement", 0))
            elif y >= 124:
                cv.set(x, y, pb.c("pavement", 1 if y >= 126 else 2))
            elif (y - 97) % 7 == 0:
                cv.set(x, y, pb.c("pavement", 3))
            else:
                cv.set(x, y, pb.c("pavement", 5 if coprime_hash(x, y, 5) < 3 else 4))

    # Left 1F Glowing 24h ATM Booth (x=6..30, y=99..124)
    cv.rect(6, 99, 30, 124, pb.c("steel", 1))
    cv.rect(7, 100, 29, 103, pb.c("blue", 3))
    cv.rect(8, 101, 11, 102, pb.c("yellow", 5))
    cv.hline(13, 27, 101, pb.c("white", 6))
    cv.rect(7, 104, 29, 123, pb.c("glass", 5))
    # Twin ATM kiosks inside booth
    for ax in (9, 19):
        cv.rect(ax, 106, ax + 8, 123, pb.c("steel", 2))
        cv.rect(ax + 1, 107, ax + 7, 122, pb.c("steel", 5))
        # Glowing ATM screen
        cv.rect(ax + 2, 109, ax + 6, 114, pb.c("blue", 4))
        cv.hline(ax + 2, ax + 6, 109, pb.c("glass", 6))
        cv.hline(ax + 3, ax + 5, 111, pb.c("white", 6))
        # Card & cash slots
        cv.set(ax + 6, 116, pb.c("green", 4))
        cv.hline(ax + 2, ax + 5, 116, pb.c("kuro", 1))
        cv.rect(ax + 2, 118, ax + 6, 119, pb.c("kuro", 1))

    # Center 1F Grand Triple-Bay Glass Lobby Doors (x=36..75 inside dx=2..4 x=32..79)
    # Projecting stainless canopy (x=33..78, y=97..99)
    cv.rect(33, 97, 78, 99, pb.c("steel", 1))
    cv.hline(34, 77, 97, pb.c("white", 6))
    cv.hline(34, 77, 98, pb.c("steel", 5))
    for lx in (40, 55, 70):
        cv.hline(lx, lx + 2, 99, pb.c("yellow", 5))

    # Triple-bay stainless & glass lobby portal (x=36..75, y=100..125)
    cv.rect(36, 100, 75, 125, pb.c("steel", 1))
    cv.frame(37, 101, 74, 124, pb.c("steel", 5))
    # Transom header (y=102..105)
    for y in range(102, 106):
        for x in range(38, 74):
            cv.set(x, y, pb.c("glass", 5 if (x + y) % 7 == 0 else 3))
    cv.hline(37, 74, 106, pb.c("steel", 5))
    # Left sidelight bay (x=38..46), Center double doors (x=48..63), Right sidelight bay (x=65..73)
    cv.vline(47, 101, 124, pb.c("steel", 5))
    cv.vline(64, 101, 124, pb.c("steel", 5))
    for bx0, bx1, is_door in ((38, 46, False), (48, 63, True), (65, 73, False)):
        for y in range(107, 124):
            for x in range(bx0, bx1 + 1):
                if is_door and x in (55, 56):
                    cv.set(x, y, pb.c("steel", 2 if x == 55 else 4))
                    continue
                d = (x - bx0) + (y - 107)
                if y == 116:
                    cv.set(x, y, pb.c("coolwhite", 5))  # safety rail
                elif d in (3, 4, 11):
                    cv.set(x, y, pb.c("glass", 6))
                elif y >= 119:
                    # Warm marble banking hall floor inside
                    cv.set(x, y, pb.c("cream", 5 if (x + y) % 3 else 6))
                elif y >= 113 and not is_door:
                    cv.set(x, y, pb.c("blue", 2))
                else:
                    cv.set(x, y, pb.c("glass", 2 if y < 112 else 3))
    # Brass vertical door push bars on center doors
    cv.vline(53, 113, 119, pb.c("yellow", 5))
    cv.vline(58, 113, 119, pb.c("yellow", 5))
    # Granite entrance steps spanning dx=2..4 (x=34..77, y=125..127)
    cv.rect(34, 125, 77, 127, pb.c("stone", 5))
    cv.hline(34, 77, 125, pb.c("white", 6))
    cv.hline(34, 77, 127, pb.c("stone", 2))

    # Right 1F Showcase Window & Boxwood Planter (x=81..105, y=100..127)
    cv.rect(81, 100, 105, 119, pb.c("steel", 1))
    cv.frame(82, 101, 104, 118, pb.c("steel", 4))
    cv.rect(83, 102, 103, 117, pb.c("glass", 2))
    # Clean poster boards inside window (zero text)
    for px in (85, 94):
        cv.rect(px, 104, px + 6, 114, pb.c("white", 6))
        cv.hline(px + 1, px + 5, 105, pb.c("blue", 3))
        cv.hline(px + 1, px + 5, 108, pb.c("yellow", 4))
        cv.hline(px + 1, px + 4, 110, pb.c("steel", 3))
        cv.hline(px + 1, px + 5, 112, pb.c("teal", 3))
    # Clustered boxwood hedge + granite planter
    draw_shrub_cluster(cv, pb, 82, 117, 23, 5)
    cv.rect(81, 122, 105, 127, pb.c("stone", 1))
    cv.rect(82, 123, 104, 126, pb.c("stone", 5))
    cv.hline(82, 104, 122, pb.c("white", 6))

    return cv


# ---------------------------------------------------------------------------
# 2. mc-bld-mid4-C.png (96x144, 6x9, entrance dx=2..3 x=32..63) - 제일약국
# ---------------------------------------------------------------------------
def build_mid4_c(pb: PaletteBank) -> Canvas:
    w, h = 96, 144
    cv = Canvas(w, h)

    draw_side_return(cv, pb, 94, 10, 143, "kuro", 2, 1)

    # --- 3/4 Recessed Green-Urethane Roof (y=4..30) ---
    cv.rect(1, 4, 93, 30, pb.c("stone", 1))
    cv.hline(2, 92, 5, pb.c("white", 6))
    cv.hline(2, 92, 6, pb.c("stone", 6))
    cv.vline(2, 5, 29, pb.c("white", 5))
    cv.vline(3, 6, 29, pb.c("stone", 5))
    cv.vline(91, 6, 29, pb.c("stone", 5))
    cv.vline(92, 5, 29, pb.c("stone", 3))
    # Inner parapet wall shadow
    cv.rect(4, 7, 90, 9, pb.c("concrete", 1))
    cv.vline(4, 7, 29, pb.c("midori", 1))
    # Korean green waterproof urethane roof slab (x=5..90, y=10..28)
    for y in range(10, 29):
        for x in range(5, 91):
            if (x - 5) % 14 == 0 or (y - 10) % 6 == 0:
                col = pb.c("midori", 3)
            else:
                hval = coprime_hash(x, y, 9)
                col = pb.c("midori", 5 if hval < 3 else 4) if hval < 7 else pb.c("lawn", 2)
            cv.set(x, y, col)
    cv.hline(2, 92, 29, pb.c("stone", 6))
    cv.hline(1, 93, 30, pb.c("stone", 2))

    # Stairhead Penthouse on left (x=7..28, y=1..19)
    cv.rect(10, 5, 31, 21, pb.c("midori", 1))  # cast shadow
    cv.rect(7, 1, 28, 19, pb.c("stone", 1))
    cv.rect(6, 1, 29, 3, pb.c("white", 6))
    cv.hline(6, 29, 3, pb.c("stone", 4))
    cv.rect(8, 4, 27, 18, pb.c("stone", 5))
    cv.vline(8, 4, 18, pb.c("white", 5))
    # Penthouse steel door + louver
    cv.rect(11, 7, 17, 18, pb.c("steel", 1))
    cv.rect(12, 8, 16, 17, pb.c("steel", 3))
    cv.set(15, 13, pb.c("yellow", 4))
    cv.rect(20, 8, 25, 12, pb.c("steel", 1))
    cv.hline(21, 24, 9, pb.c("steel", 4))
    cv.hline(21, 24, 11, pb.c("steel", 4))

    # Realistic Stainless Cylindrical Water Tank (x=36..55, y=4..23)
    cv.rect(39, 19, 58, 24, pb.c("midori", 1))  # shadow
    # Steel support frame legs
    for lx in (38, 43, 49, 53):
        cv.vline(lx, 19, 23, pb.c("steel", 1))
    cv.hline(37, 54, 20, pb.c("steel", 2))
    # Cylindrical stainless tank body (x=36..54, y=6..19)
    for y in range(6, 20):
        for x in range(36, 55):
            if y == 6 and (x < 39 or x > 51):
                continue
            if y == 7 and (x < 37 or x > 53):
                continue
            if y == 19 and (x == 36 or x == 54):
                continue
            if x in (36, 54) or y in (6, 19):
                col = pb.c("steel", 1)
            elif y <= 8:
                col = pb.c("white", 6 if x < 46 else 5)  # domed top
            elif y in (11, 15):
                col = pb.c("white", 6 if x < 47 else 4)  # horizontal stiffening ribs
            elif 40 <= x <= 42:
                col = pb.c("white", 6)  # vertical specular highlight
            elif x < 47:
                col = pb.c("steel", 5)
            elif x < 51:
                col = pb.c("steel", 4)
            else:
                col = pb.c("steel", 3)
            cv.set(x, y, col)
    # Side maintenance ladder (x=55..57, y=7..23)
    cv.vline(55, 7, 23, pb.c("steel", 2))
    cv.vline(57, 7, 23, pb.c("steel", 2))
    for ry in range(8, 23, 3):
        cv.set(56, ry, pb.c("steel", 5))

    # Twin AC Condensers on roof right (x=62..88)
    draw_hvac_chiller(cv, pb, 62, 9, 13, 10, pb.c("midori", 1))
    draw_hvac_chiller(cv, pb, 76, 12, 13, 10, pb.c("midori", 1))

    # --- Projecting Ivory & Teal Cornice (y=31..34) ---
    cv.hline(0, 94, 31, pb.c("white", 6))
    cv.hline(0, 94, 32, pb.c("stone", 6))
    cv.hline(1, 93, 33, pb.c("teal", 2))
    cv.hline(1, 93, 34, pb.c("stone", 2))

    # --- 3 Upper Commercial/Medical Floors: 4F (35..56), 3F (57..78), 2F (79..100) ---
    # Ivory-granite vertical piers
    for y in range(35, 101):
        for x in range(1, 94):
            if x in (1, 93):
                cv.set(x, y, pb.c("stone", 1))
            elif (y - 35) % 6 == 0:
                cv.set(x, y, pb.c("stone", 4))
            else:
                hval = coprime_hash(x, y, 11)
                cv.set(x, y, pb.c("white", 5) if hval < 4 else pb.c("stone", 6 if hval < 9 else 5))

    bays = ((7, 28, 2), (34, 61, 3), (67, 88, 2))
    for fl_idx, fy in enumerate((35, 57, 79)):
        # Articulated teal spandrel band under windows (fy+17 .. fy+21)
        cv.hline(2, 92, fy + 17, pb.c("white", 6))
        for bx0, bx1, _ in bays:
            cv.rect(bx0, fy + 18, bx1, fy + 20, pb.c("teal", 2))
            cv.hline(bx0, bx1, fy + 18, pb.c("teal", 3))
            cv.hline(bx0, bx1, fy + 20, pb.c("teal", 1))
            for mx in range(bx0 + 6, bx1, 7):
                cv.vline(mx, fy + 18, fy + 20, pb.c("teal", 1))
        cv.hline(2, 92, fy + 21, pb.c("stone", 3))

        # Curtain-wall windows with vertical mullions & subtle clinic blinds (fy+1 .. fy+16)
        for b_i, (bx0, bx1, n_panes) in enumerate(bays):
            cv.rect(bx0, fy + 1, bx1, fy + 16, pb.c("steel", 1))
            iw = bx1 - bx0 - 1
            pw = iw // n_panes
            for p in range(n_panes):
                gx0 = bx0 + 1 + p * pw
                gx1 = (bx1 - 1) if p == n_panes - 1 else (gx0 + pw - 2)
                blind_h = 3 + ((fl_idx * 3 + b_i * 2 + p) % 4)
                for gy in range(fy + 2, fy + 16):
                    for gx in range(gx0, gx1 + 1):
                        d = (gx - gx0) + (gy - (fy + 2))
                        if gy == fy + 5:
                            cv.set(gx, gy, pb.c("steel", 4))  # transom bar
                        elif gy < fy + 2 + blind_h and gy != fy + 5:
                            cv.set(gx, gy, pb.c("cream", 6 if gy % 2 == 0 else 4))  # subtle blinds
                        elif d in (3, 4, 9):
                            cv.set(gx, gy, pb.c("glass", 6))
                        elif gy < fy + 10:
                            cv.set(gx, gy, pb.c("glass", 4))
                        else:
                            cv.set(gx, gy, pb.c("glass", 2 if (gx + gy) % 5 else 3))
                if p < n_panes - 1:
                    cv.vline(gx1 + 1, fy + 2, fy + 15, pb.c("steel", 5))
            # Clinic cross window emblem on 2F center-left pane
            if fl_idx == 2 and b_i == 0:
                mcx, mcy = bx0 + 5, fy + 11
                cv.hline(mcx - 2, mcx + 2, mcy, pb.c("white", 6))
                cv.vline(mcx, mcy - 2, mcy + 2, pb.c("white", 6))
                cv.set(mcx, mcy, pb.c("teal", 4))

    # --- Bold 14px Emerald-Teal & White Framed Fascia Signboard (y=101..114) ---
    cv.rect(2, 101, 92, 114, pb.c("teal", 0))
    cv.hline(3, 91, 101, pb.c("white", 6))
    cv.hline(3, 91, 114, pb.c("coolwhite", 4))
    cv.vline(3, 101, 114, pb.c("white", 6))
    cv.vline(91, 101, 114, pb.c("coolwhite", 3))
    for y in range(102, 114):
        t_idx = 3 if y <= 103 else (2 if y <= 109 else 1)
        cv.hline(4, 90, y, pb.c("teal", t_idx))
    cv.hline(4, 90, 102, pb.c("teal", 4))

    # Left Green Cross Emblem on rounded white badge (x=8..18, y=103..112)
    cv.rect(9, 104, 19, 113, pb.c("teal", 0))  # badge shadow
    cv.rect(8, 103, 18, 112, pb.c("white", 6))
    for cx_c, cy_c in ((8, 103), (18, 103), (8, 112), (18, 112)):
        cv.set(cx_c, cy_c, pb.c("teal", 2))
    # Crisp green pharmacy cross
    cv.rect(12, 105, 14, 110, pb.c("green", 3))
    cv.rect(10, 107, 16, 108, pb.c("green", 3))
    cv.hline(10, 14, 107, pb.c("green", 4))
    cv.vline(12, 105, 108, pb.c("green", 4))

    # Crisp 9w x 10h Hangul: 제일약국 (x=24..65, y=103..112 + 1px shadow y=113)
    cv.text_hangul(
        24,
        103,
        [GLYPHS_10["제"], GLYPHS_10["일"], GLYPHS_10["약"], GLYPHS_10["국"]],
        fg=pb.c("white", 6),
        shadow=pb.c("teal", 0),
        gap=2,
    )

    # Right two-tone pharmacy capsule motif (x=72..85, y=106..110, zero letters)
    cv.rect(73, 107, 86, 111, pb.c("teal", 0))
    cv.rect(72, 106, 78, 110, pb.c("white", 6))
    cv.rect(79, 106, 85, 110, pb.c("yellow", 4))
    cv.hline(79, 84, 106, pb.c("yellow", 5))
    cv.set(72, 106, pb.c("teal", 2))
    cv.set(72, 110, pb.c("teal", 2))
    cv.set(85, 106, pb.c("teal", 2))
    cv.set(85, 110, pb.c("teal", 2))

    # --- 1F Bright Pharmacy Storefront & Centered Double Glass Entrance (y=115..143) ---
    cv.hline(1, 93, 115, pb.c("pavement", 1))
    for y in range(116, 144):
        for x in range(1, 94):
            if x in (1, 93):
                cv.set(x, y, pb.c("stone", 1))
            elif y >= 141:
                cv.set(x, y, pb.c("pavement", 1 if y >= 142 else 2))
            else:
                cv.set(x, y, pb.c("stone", 6 if coprime_hash(x, y, 7) < 4 else 5))

    # Left & Right 1F Bright Pharmacy Display Windows (x=6..29 and x=66..89, y=118..140)
    box_ramps = ("red", "blue", "green", "orange", "teal", "yellow")
    for wx0, wx1 in ((6, 29), (66, 89)):
        cv.rect(wx0, 118, wx1, 140, pb.c("steel", 1))
        cv.frame(wx0 + 1, 119, wx1 - 1, 139, pb.c("steel", 5))
        # Warm lit pharmacy interior
        cv.rect(wx0 + 2, 120, wx1 - 2, 138, pb.c("cream", 6))
        cv.hline(wx0 + 3, wx1 - 3, 121, pb.c("white", 6))
        # 3 medicine shelf tiers with colorful medicine boxes
        for s_i, sy in enumerate((126, 131, 136)):
            cv.hline(wx0 + 2, wx1 - 2, sy, pb.c("steel", 4))
            for bx in range(wx0 + 3, wx1 - 4, 4):
                br = box_ramps[(bx + s_i * 2) % len(box_ramps)]
                cv.rect(bx, sy - 3, bx + 2, sy - 1, pb.c(br, 4))
                cv.hline(bx, bx + 2, sy - 3, pb.c("white", 6))
        # Glass diagonal sheen overlay
        for d in range(8):
            cv.set(wx0 + 3 + d, 120 + d, pb.c("glass", 6))

    # Centered Double Glass Entrance (x=34..61 inside dx=2..3 x=32..63)
    cv.rect(32, 116, 63, 119, pb.c("teal", 1))
    cv.hline(33, 62, 116, pb.c("white", 6))
    cv.hline(33, 62, 117, pb.c("teal", 4))
    cv.hline(36, 40, 119, pb.c("yellow", 5))
    cv.hline(55, 59, 119, pb.c("yellow", 5))

    cv.rect(34, 120, 61, 141, pb.c("steel", 1))
    cv.frame(35, 121, 60, 140, pb.c("steel", 5))
    for y in range(122, 140):
        for x in range(36, 60):
            if x in (47, 48):
                cv.set(x, y, pb.c("steel", 2 if x == 47 else 5))
                continue
            d = (x - 36) + (y - 122)
            if y == 131:
                cv.set(x, y, pb.c("teal", 4))  # emerald safety band
            elif d in (3, 4, 12):
                cv.set(x, y, pb.c("glass", 6))
            elif y >= 136:
                cv.set(x, y, pb.c("cream", 5))
            else:
                cv.set(x, y, pb.c("glass", 3 if y < 129 else 2))
    cv.vline(45, 128, 134, pb.c("white", 6))
    cv.vline(50, 128, 134, pb.c("white", 6))
    # Entrance step across dx=2..3 (x=32..63, y=141..143)
    cv.rect(32, 141, 63, 143, pb.c("stone", 5))
    cv.hline(32, 63, 141, pb.c("white", 6))
    cv.hline(32, 63, 143, pb.c("stone", 2))

    return cv


# ---------------------------------------------------------------------------
# 3. mc-bld-hospital-A.png (112x160, 7x10, entrance dx=2..4 x=32..79) - 시민병원
# ---------------------------------------------------------------------------
def build_hospital_a(pb: PaletteBank) -> Canvas:
    w, h = 112, 160
    cv = Canvas(w, h)

    draw_side_return(cv, pb, 110, 9, 159, "coolwhite", 0, 0)
    cv.vline(110, 9, 159, pb.c("steel", 2))
    cv.vline(111, 10, 159, pb.c("steel", 1))

    # --- 3/4 Recessed Roof (32px top depth: y=2..33) ---
    cv.rect(1, 3, 109, 33, pb.c("steel", 1))
    cv.hline(2, 108, 4, pb.c("white", 6))
    cv.hline(2, 108, 5, pb.c("coolwhite", 4))
    cv.vline(2, 4, 32, pb.c("white", 6))
    cv.vline(3, 5, 32, pb.c("coolwhite", 4))
    cv.vline(107, 5, 32, pb.c("coolwhite", 4))
    cv.vline(108, 4, 32, pb.c("coolwhite", 2))
    cv.rect(4, 6, 106, 8, pb.c("steel", 2))
    # Concrete/tarmac roof slab (x=4..106, y=9..31)
    for y in range(9, 32):
        for x in range(4, 107):
            if (x - 4) % 16 == 0 or (y - 9) % 6 == 0:
                col = pb.c("tarmac", 2)
            else:
                col = pb.c("tarmac", 4 if coprime_hash(x, y, 7) < 4 else 3)
            cv.set(x, y, col)
    cv.hline(2, 108, 32, pb.c("coolwhite", 5))
    cv.hline(1, 109, 33, pb.c("steel", 2))

    # Side Elevator Penthouse on left (x=6..28, y=1..21)
    cv.rect(9, 5, 31, 23, pb.c("tarmac", 0))
    cv.rect(6, 1, 28, 21, pb.c("steel", 1))
    cv.rect(5, 1, 29, 3, pb.c("white", 6))
    cv.hline(5, 29, 3, pb.c("teal", 3))
    cv.rect(7, 4, 27, 20, pb.c("coolwhite", 5))
    cv.vline(7, 4, 20, pb.c("white", 6))
    # Double elevator machine-room door + medical stripe
    cv.rect(11, 8, 21, 20, pb.c("steel", 2))
    cv.vline(16, 8, 20, pb.c("steel", 1))
    cv.set(15, 14, pb.c("yellow", 4))
    cv.set(17, 14, pb.c("yellow", 4))
    cv.rect(23, 7, 26, 11, pb.c("steel", 2))

    # Detailed Octagonal Medical Helipad Deck (x=34..78, y=5..30 — ZERO 'H' letter!)
    # Foreshortened 3/4 octagon with raised steel safety deck lip
    hx0, hx1, hy0, hy1 = 34, 78, 5, 29
    for y in range(hy0, hy1 + 2):
        dy_top = y - hy0
        dy_bot = hy1 - y
        cut = 0
        if dy_top < 6:
            cut = 6 - dy_top
        elif dy_bot < 6:
            cut = max(0, 6 - max(0, dy_bot))
        lx = hx0 + cut
        rx = hx1 - cut
        for x in range(lx, rx + 1):
            if y > hy1:
                # Raised 3D front steel deck lip & safety net
                cv.set(x, y, pb.c("steel", 1 if x % 2 == 0 else 3))
            elif x in (lx, rx) or y in (hy0, hy1):
                cv.set(x, y, pb.c("steel", 4 if y == hy0 else 1))
            else:
                # Inner octagonal yellow safety ring (2px inset)
                in_top = y - (hy0 + 2)
                in_bot = (hy1 - 2) - y
                in_cut = max(0, 5 - in_top, 5 - in_bot)
                ilx = hx0 + 2 + in_cut
                irx = hx1 - 2 - in_cut
                if (ilx <= x <= irx) and (hy0 + 2 <= y <= hy1 - 2) and (
                    x in (ilx, ilx + 1, irx - 1, irx) or y in (hy0 + 2, hy1 - 2)
                ):
                    cv.set(x, y, pb.c("yellow", 5 if y < 17 else 4))
                else:
                    cv.set(x, y, pb.c("tarmac", 1 if (x + y) % 5 == 0 else 2))

    # Centered Circle + Symmetrical Medical Cross Marker at (56, 17) — NO ASCII letters!
    mcx, mcy = 56, 17
    for dy in range(-6, 7):
        for dx in range(-9, 10):
            # Foreshortened 3/4 circle ring: (dx/8)^2 + (dy/5.5)^2 ~ 1
            r2 = (dx * dx) * 10 + (dy * dy) * 21
            if 520 <= r2 <= 740:
                cv.set(mcx + dx, mcy + dy, pb.c("coolwhite", 5))
    # Symmetrical medical cross (+ shape: white border + red medical cross core)
    cv.rect(mcx - 2, mcy - 4, mcx + 2, mcy + 4, pb.c("white", 6))
    cv.rect(mcx - 5, mcy - 2, mcx + 5, mcy + 2, pb.c("white", 6))
    cv.rect(mcx - 1, mcy - 3, mcx + 1, mcy + 3, pb.c("red", 4))
    cv.rect(mcx - 4, mcy - 1, mcx + 4, mcy + 1, pb.c("red", 4))
    cv.set(mcx, mcy, pb.c("red", 5))

    # 8 Octagonal Helipad Perimeter Beacon Lights
    beacons = ((40, 6), (72, 6), (35, 12), (77, 12), (35, 22), (77, 22), (40, 28), (72, 28))
    for bx, by in beacons:
        cv.set(bx, by, pb.c("green", 5))
        cv.set(bx + 1, by, pb.c("teal", 4))

    # Right Rooftop Hospital Air-Handling Units (x=83..105)
    draw_hvac_chiller(cv, pb, 83, 7, 21, 11, pb.c("tarmac", 0))
    draw_hvac_chiller(cv, pb, 85, 20, 19, 10, pb.c("tarmac", 0))

    # --- Hospital Roofline Cornice (y=34..37) ---
    cv.hline(0, 110, 34, pb.c("white", 6))
    cv.hline(0, 110, 35, pb.c("teal", 3))
    cv.hline(1, 109, 36, pb.c("coolwhite", 5))
    cv.hline(1, 109, 37, pb.c("coolwhite", 2))

    # --- 4 Upper Ward Floors: 5F (38..58), 4F (59..79), 3F (80..100), 2F (101..121) ---
    for y in range(38, 122):
        for x in range(1, 110):
            if x in (1, 109):
                cv.set(x, y, pb.c("coolwhite", 0))
            elif (y - 38) % 7 == 0:
                cv.set(x, y, pb.c("coolwhite", 3))
            else:
                hval = coprime_hash(x, y, 13)
                cv.set(x, y, pb.c("white", 6 if hval < 5 else 5) if hval < 9 else pb.c("coolwhite", 4))

    # Vertical cool-limestone structural piers + central atrium mullion column
    for px0, px1 in ((2, 6), (31, 35), (54, 57), (76, 80), (105, 108)):
        for y in range(38, 122):
            cv.vline(px0, y, y, pb.c("white", 6))
            for x in range(px0 + 1, px1):
                cv.set(x, y, pb.c("coolwhite", 4 if (y % 7 == 0) else 5))
            cv.set(px1, y, pb.c("coolwhite", 2))

    ward_bays = ((8, 29, 3), (37, 52, 2), (59, 74, 2), (82, 103, 3))
    for fl_idx, fy in enumerate((38, 59, 80, 101)):
        # Clean cool-limestone & teal spandrel band (fy+16 .. fy+20)
        cv.hline(2, 108, fy + 16, pb.c("white", 6))
        cv.hline(2, 108, fy + 17, pb.c("coolwhite", 4))
        cv.hline(7, 104, fy + 18, pb.c("teal", 4))
        cv.hline(2, 108, fy + 19, pb.c("coolwhite", 5))
        cv.hline(2, 108, fy + 20, pb.c("coolwhite", 2))

        # Sky-tinted ward windows (fy+1 .. fy+15)
        for b_i, (wx0, wx1, n_panes) in enumerate(ward_bays):
            cv.rect(wx0, fy + 1, wx1, fy + 15, pb.c("coolwhite", 0))
            iw = wx1 - wx0 - 1
            pw = iw // n_panes
            for p in range(n_panes):
                gx0 = wx0 + 1 + p * pw
                gx1 = (wx1 - 1) if p == n_panes - 1 else (gx0 + pw - 2)
                curtain_mode = (fl_idx * 3 + b_i * 2 + p) % 5
                for gy in range(fy + 2, fy + 15):
                    for gx in range(gx0, gx1 + 1):
                        d = (gx - gx0) + (gy - (fy + 2))
                        if gy == fy + 5:
                            cv.set(gx, gy, pb.c("coolwhite", 4))  # hospital upper hopper bar
                        elif curtain_mode == 0 and gx <= gx0 + 2 and gy > fy + 5:
                            cv.set(gx, gy, pb.c("teal", 5))  # mint hospital curtain
                        elif curtain_mode == 2 and gy >= fy + 12:
                            cv.set(gx, gy, pb.c("cream", 6))  # warm lit ward room
                        elif d in (2, 3, 8):
                            cv.set(gx, gy, pb.c("white", 6) if d == 3 else pb.c("glass", 6))
                        elif gy < fy + 9:
                            cv.set(gx, gy, pb.c("glass", 5))
                        else:
                            cv.set(gx, gy, pb.c("glass", 3 if gy < fy + 12 else 2))
                if p < n_panes - 1:
                    cv.vline(gx1 + 1, fy + 2, fy + 14, pb.c("coolwhite", 4))

    # --- Bold 14px Medical-Teal & White Framed Fascia Signboard (y=122..135) ---
    cv.rect(2, 122, 108, 135, pb.c("teal", 0))
    cv.hline(3, 107, 122, pb.c("white", 6))
    cv.hline(3, 107, 135, pb.c("coolwhite", 4))
    cv.vline(3, 122, 135, pb.c("white", 6))
    cv.vline(107, 122, 135, pb.c("coolwhite", 3))
    for y in range(123, 135):
        t_idx = 3 if y <= 124 else (2 if y <= 130 else 1)
        cv.hline(4, 106, y, pb.c("teal", t_idx))
    cv.hline(4, 106, 123, pb.c("teal", 4))

    # Left Medical Cross Emblem on crisp octagonal white shield (x=11..21, y=124..133)
    cv.rect(12, 125, 22, 134, pb.c("teal", 0))
    cv.rect(11, 124, 21, 133, pb.c("white", 6))
    for cx_c, cy_c in ((11, 124), (21, 124), (11, 133), (21, 133)):
        cv.set(cx_c, cy_c, pb.c("teal", 2))
    cv.rect(15, 126, 17, 131, pb.c("red", 3))
    cv.rect(13, 128, 19, 129, pb.c("red", 3))
    cv.hline(13, 17, 128, pb.c("red", 4))
    cv.vline(15, 126, 129, pb.c("red", 4))

    # Crisp 9w x 10h Hangul: 시민병원 (x=30..71, y=124..133 + 1px shadow y=134)
    cv.text_hangul(
        30,
        124,
        [GLYPHS_10["시"], GLYPHS_10["민"], GLYPHS_10["병"], GLYPHS_10["원"]],
        fg=pb.c("white", 6),
        shadow=pb.c("teal", 0),
        gap=2,
    )

    # Right ECG Heartbeat Pulse Line Motif (x=78..102, y=125..132, zero letters)
    cv.hline(78, 85, 129, pb.c("teal", 5))
    cv.set(86, 128, pb.c("white", 6))
    cv.set(87, 126, pb.c("white", 6))
    cv.set(88, 125, pb.c("white", 6))
    cv.set(89, 129, pb.c("white", 6))
    cv.set(90, 132, pb.c("white", 6))
    cv.set(91, 130, pb.c("white", 6))
    cv.set(92, 127, pb.c("teal", 5))
    cv.hline(93, 102, 129, pb.c("teal", 5))

    # --- 1F Ambulance Drop-Off Canopy & Wide Automatic Glass Entrance (y=136..159) ---
    for y in range(136, 160):
        for x in range(1, 110):
            if x in (1, 109):
                cv.set(x, y, pb.c("coolwhite", 0))
            elif y >= 157:
                cv.set(x, y, pb.c("pavement", 2 if y == 157 else 1))
            else:
                cv.set(x, y, pb.c("coolwhite", 4 if coprime_hash(x, y, 7) < 3 else 5))

    # Projecting 3D Ambulance Drop-Off Canopy (x=28..83, y=136..141)
    cv.rect(28, 136, 83, 141, pb.c("steel", 1))
    cv.hline(29, 82, 136, pb.c("white", 6))
    cv.hline(29, 82, 137, pb.c("coolwhite", 5))
    cv.hline(29, 82, 138, pb.c("teal", 3))
    cv.hline(29, 82, 139, pb.c("white", 6))
    cv.hline(29, 82, 140, pb.c("steel", 3))
    for lx in (36, 48, 61, 73):
        cv.hline(lx, lx + 2, 141, pb.c("yellow", 5))
    # Stainless canopy support columns (x=31..33 and x=78..80)
    for col_x in (31, 78):
        cv.rect(col_x, 142, col_x + 2, 157, pb.c("steel", 3))
        cv.vline(col_x, 142, 157, pb.c("white", 6))
        cv.vline(col_x + 2, 142, 157, pb.c("steel", 1))

    # Wide Automatic Glass Entrance centered at x=36..75 (dx=2..4 x=32..79)
    cv.rect(36, 142, 75, 157, pb.c("steel", 1))
    cv.frame(37, 143, 74, 156, pb.c("coolwhite", 5))
    # Motion sensor above sliding doors
    cv.rect(52, 142, 59, 143, pb.c("kuro", 1))
    cv.set(55, 142, pb.c("green", 4))
    # 4-panel automatic sliding glass doors (sidelights x=38..45, 66..73; sliding center x=47..64)
    cv.vline(46, 143, 156, pb.c("steel", 4))
    cv.vline(65, 143, 156, pb.c("steel", 4))
    for y in range(144, 157):
        for x in range(38, 74):
            if x in (46, 65):
                continue
            if x in (55, 56):
                cv.set(x, y, pb.c("steel", 2 if x == 55 else 5))
                continue
            d = (x - 38) + (y - 144)
            if y == 150:
                cv.set(x, y, pb.c("teal", 4) if (47 <= x <= 64) else pb.c("white", 6))
            elif d in (3, 4, 14, 15):
                cv.set(x, y, pb.c("glass", 6))
            elif y >= 153:
                cv.set(x, y, pb.c("cream", 6))  # bright hospital atrium reception
            else:
                cv.set(x, y, pb.c("glass", 4 if y < 149 else 3))

    # Barrier-free ambulance/pedestrian threshold ramp (x=32..79, y=157..159)
    cv.rect(32, 157, 79, 159, pb.c("coolwhite", 4))
    cv.hline(32, 79, 157, pb.c("white", 6))
    for tx in range(36, 76, 4):
        cv.hline(tx, tx + 1, 158, pb.c("yellow", 4))  # tactile safety strip

    # Flanking 1F Clinic Windows & Shrub Planters (x=6..26 and x=85..105)
    for wx0, wx1 in ((6, 26), (85, 105)):
        cv.rect(wx0, 141, wx1, 152, pb.c("coolwhite", 1))
        cv.rect(wx0 + 1, 142, wx1 - 1, 151, pb.c("glass", 4))
        cv.vline((wx0 + wx1) // 2, 142, 151, pb.c("coolwhite", 5))
        for d in range(5):
            cv.set(wx0 + 2 + d, 143 + d, pb.c("glass", 6))
        draw_shrub_cluster(cv, pb, wx0, 151, wx1 - wx0 + 1, 5, flower_ramp=None)
        cv.rect(wx0, 156, wx1, 159, pb.c("coolwhite", 2))
        cv.rect(wx0 + 1, 156, wx1 - 1, 158, pb.c("coolwhite", 5))

    return cv


# ---------------------------------------------------------------------------
# 4. mc-bld-apt-balcony-A.png (96x176, 6x11, entrance dx=2..3 x=32..63) - 105동
# ---------------------------------------------------------------------------
def build_apt_balcony_a(pb: PaletteBank) -> Canvas:
    w, h = 96, 176
    cv = Canvas(w, h)

    draw_side_return(cv, pb, 94, 10, 175, "brick", 0, 0)
    cv.vline(94, 10, 175, pb.c("cha", 1))
    cv.vline(95, 11, 175, pb.c("cha", 0))

    # --- 3/4 Recessed Roof with Elevator Penthouse, Solar Panels & Vents (y=1..29) ---
    cv.rect(1, 4, 93, 29, pb.c("brick", 0))
    cv.hline(2, 92, 5, pb.c("cream", 6))
    cv.hline(2, 92, 6, pb.c("brick", 5))
    cv.vline(2, 5, 28, pb.c("cream", 5))
    cv.vline(3, 6, 28, pb.c("brick", 4))
    cv.vline(91, 6, 28, pb.c("brick", 4))
    cv.vline(92, 5, 28, pb.c("brick", 2))
    # Terracotta inner parapet drop wall (y=7..9)
    cv.rect(4, 7, 90, 9, pb.c("brick", 2))
    # Concrete/gravel roof slab (x=4..90, y=10..27)
    for y in range(10, 28):
        for x in range(4, 91):
            if (x - 4) % 14 == 0 or (y - 10) % 6 == 0:
                col = pb.c("pavement", 3)
            else:
                col = pb.c("stone", 4 if coprime_hash(x, y, 7) < 3 else 5)
            cv.set(x, y, col)
    cv.hline(2, 92, 28, pb.c("cream", 5))
    cv.hline(1, 93, 29, pb.c("brick", 2))

    # Central Elevator Penthouse (x=34..61, y=1..20)
    cv.rect(38, 6, 65, 22, pb.c("pavement", 1))  # cast shadow
    cv.rect(34, 1, 61, 5, pb.c("brick", 1))
    cv.rect(35, 1, 60, 4, pb.c("brick", 4))
    cv.hline(35, 60, 1, pb.c("brick", 6))
    cv.rect(36, 5, 59, 20, pb.c("stone", 1))
    cv.rect(37, 6, 58, 19, pb.c("cream", 5))
    cv.vline(37, 6, 19, pb.c("cream", 6))
    # Penthouse steel door + vent louver
    cv.rect(40, 9, 46, 19, pb.c("steel", 1))
    cv.rect(41, 10, 45, 18, pb.c("steel", 3))
    cv.set(44, 14, pb.c("yellow", 5))
    cv.rect(49, 9, 56, 13, pb.c("steel", 1))
    cv.hline(50, 55, 10, pb.c("steel", 4))
    cv.hline(50, 55, 12, pb.c("steel", 4))

    # Left & Right Photovoltaic Solar Panel Arrays + Spinning Turbine Vents
    for sx0, sx1 in ((7, 30), (66, 81)):
        cv.rect(sx0 + 1, 12, sx1 + 1, 24, pb.c("pavement", 1))
        cv.rect(sx0, 10, sx1, 22, pb.c("steel", 5))
        for py in range(11, 22):
            for px in range(sx0 + 1, sx1):
                if py == 16 or (px - sx0) % 6 == 0:
                    cv.set(px, py, pb.c("steel", 5))
                elif (px + py) % 9 == 0:
                    cv.set(px, py, pb.c("glass", 5))
                else:
                    cv.set(px, py, pb.c("navy", 3 if py < 16 else 2))
    # Twin rooftop ventilator turbines (x=83..89)
    for vy in (11, 19):
        cv.rect(84, vy + 1, 90, vy + 6, pb.c("pavement", 1))
        cv.rect(83, vy, 88, vy + 5, pb.c("steel", 2))
        cv.rect(84, vy + 1, 87, vy + 4, pb.c("steel", 5))
        cv.hline(84, 86, vy + 1, pb.c("white", 6))
        cv.vline(85, vy + 1, vy + 4, pb.c("steel", 3))

    # --- Terracotta Cornice Band (y=30..32) ---
    cv.hline(0, 94, 30, pb.c("cream", 6))
    cv.hline(0, 94, 31, pb.c("brick", 4))
    cv.hline(1, 93, 32, pb.c("brick", 1))

    # --- 6 Upper Residential Balcony Floors (y=33..146: 6 floors x 19px) ---
    # Warm sandstone piers (x=1..4, x=37..39, x=56..58, x=91..93)
    for y in range(33, 147):
        for x in range(1, 94):
            if x in (1, 93):
                cv.set(x, y, pb.c("cha", 1))
            else:
                hval = coprime_hash(x, y, 11)
                cv.set(x, y, pb.c("cream", 5 if hval < 6 else 4) if hval < 9 else pb.c("kinari", 4))

    # Central Terracotta Brick Stairwell Core (x=40..55, y=33..146)
    for y in range(33, 147):
        stag = 3 if (y // 3) % 2 else 0
        for x in range(40, 56):
            if x in (40, 55):
                cv.set(x, y, pb.c("brick", 1))
            elif y % 3 == 0 or (x + stag) % 6 == 0:
                cv.set(x, y, pb.c("brick", 2))
            else:
                hval = coprime_hash(x, y, 7)
                cv.set(x, y, pb.c("brick", 5 if hval < 2 else (4 if hval < 5 else 3)))

    # Crisp Apartment Building Number Plaque '105' on stairwell top (x=41..54, y=35..47)
    cv.rect(41, 35, 54, 47, pb.c("brick", 0))
    cv.hline(41, 54, 35, pb.c("cream", 6))
    cv.hline(41, 54, 47, pb.c("brick", 4))
    # Draw '1' '0' '5' centered at x=42..53, y=38..44
    dx_cur = 42
    for dch in ("1", "0", "5"):
        w_d = cv.bitmap(dx_cur, 38, DIGITS_7[dch], fg=pb.c("white", 6))
        dx_cur += w_d + 1

    # Stairwell horizontal landing windows on floors 6F..2F
    for sw_y in (56, 75, 94, 113, 132):
        cv.rect(42, sw_y, 53, sw_y + 5, pb.c("brick", 1))
        cv.frame(43, sw_y + 1, 52, sw_y + 4, pb.c("cream", 6))
        cv.rect(44, sw_y + 2, 51, sw_y + 3, pb.c("glass", 5))
        cv.set(45, sw_y + 2, pb.c("white", 6))

    # 12 Deeply Recessed 3D Residential Balconies (Left x=5..36, Right x=59..90 across 6 floors)
    lit_matrix = (
        ("warm", "cool"),   # 7F
        ("cool", "warm2"),  # 6F
        ("warm2", "warm"),  # 5F
        ("cool", "cool"),   # 4F
        ("warm", "warm2"),  # 3F
        ("warm2", "cool"),  # 2F
    )
    for fl_idx in range(6):
        fy = 33 + fl_idx * 19
        # Floor slab & terracotta trim band (fy+16 .. fy+18)
        cv.hline(2, 39, fy + 16, pb.c("cream", 6))
        cv.hline(56, 92, fy + 16, pb.c("cream", 6))
        cv.hline(2, 39, fy + 17, pb.c("brick", 4))
        cv.hline(56, 92, fy + 17, pb.c("brick", 4))
        cv.hline(2, 39, fy + 18, pb.c("cha", 2))
        cv.hline(56, 92, fy + 18, pb.c("cha", 2))

        for side_i, (bx0, bx1) in enumerate(((5, 36), (59, 90))):
            mode = lit_matrix[fl_idx][side_i]
            # Deep 3D recessed balcony cavity (fy+1 .. fy+15)
            cv.rect(bx0, fy + 1, bx1, fy + 15, pb.c("cha", 1))
            # Top soffit shadow (2px) & left side return wall (3px) inside balcony!
            cv.rect(bx0 + 1, fy + 1, bx1 - 1, fy + 2, pb.c("wood", 1))
            cv.rect(bx0 + 1, fy + 3, bx0 + 3, fy + 14, pb.c("stone", 3))
            cv.vline(bx1 - 1, fy + 3, fy + 14, pb.c("cream", 4))

            # 3-pane sliding balcony glass door set back inside cavity (bx0+4 .. bx1-2, fy+3 .. fy+14)
            sx0, sx1 = bx0 + 4, bx1 - 2
            cv.rect(sx0, fy + 3, sx1, fy + 14, pb.c("white", 5))
            pw = (sx1 - sx0) // 3
            for p in range(3):
                px0 = sx0 + 1 + p * pw
                px1 = (sx1 - 1) if p == 2 else (px0 + pw - 2)
                for gy in range(fy + 4, fy + 14):
                    for gx in range(px0, px1 + 1):
                        d = (gx - px0) + (gy - (fy + 4))
                        if mode == "warm":
                            if p == 0 or gx == px0:
                                gcol = pb.c("orange", 4)  # warm drape
                            elif d in (2, 3):
                                gcol = pb.c("yellow", 5)
                            else:
                                gcol = pb.c("yellow", 4 if gy < fy + 10 else 5)
                        elif mode == "warm2":
                            if p == 2:
                                gcol = pb.c("pink", 4)
                            else:
                                gcol = pb.c("cream", 6 if d in (2, 3) else 5)
                        else:
                            if d in (2, 3):
                                gcol = pb.c("glass", 6)
                            elif gy < fy + 9:
                                gcol = pb.c("glass", 4)
                            else:
                                gcol = pb.c("glass", 2)
                        cv.set(gx, gy, gcol)

            # Potted plant or laundry hint behind iron railing on select floors
            if (fl_idx + side_i) % 2 == 0:
                px_pot = bx0 + 9 + (fl_idx % 3) * 6
                cv.rect(px_pot, fy + 11, px_pot + 3, fy + 12, pb.c("foliage", 4))
                cv.set(px_pot + 1, fy + 10, pb.c("foliage", 5))
                cv.hline(px_pot, px_pot + 3, fy + 13, pb.c("brick", 4))

            # Dark-Iron Balcony Railing in foreground (fy+10 .. fy+15)
            cv.hline(bx0, bx1, fy + 10, pb.c("kuro", 2))
            cv.hline(bx0, bx1, fy + 15, pb.c("kuro", 1))
            for rx in range(bx0 + 1, bx1, 2):
                cv.vline(rx, fy + 11, fy + 14, pb.c("kuro", 1))

            # Wall-mounted outdoor AC unit on outer corner of alternating floors
            if (fl_idx + side_i) % 2 == 1:
                ac_x = (bx0 + 1) if side_i == 0 else (bx1 - 8)
                ac_y = fy + 11
                cv.rect(ac_x, ac_y, ac_x + 7, ac_y + 5, pb.c("steel", 1))
                cv.rect(ac_x + 1, ac_y + 1, ac_x + 6, ac_y + 4, pb.c("coolwhite", 5))
                cv.rect(ac_x + 2, ac_y + 2, ac_x + 3, ac_y + 3, pb.c("kuro", 1))
                cv.set(ac_x + 5, ac_y + 2, pb.c("steel", 3))

    # --- 1F Stone Piloti Communal Entrance Canopy & Planted Shrubs (y=147..175) ---
    cv.hline(1, 93, 147, pb.c("cream", 6))
    cv.hline(1, 93, 148, pb.c("stone", 4))
    for y in range(149, 176):
        stag = 5 if ((y - 149) // 5) % 2 else 0
        for x in range(1, 94):
            if x in (1, 93):
                cv.set(x, y, pb.c("stone", 1))
            elif (y - 149) % 5 == 0 or (x + stag) % 10 == 0:
                cv.set(x, y, pb.c("stone", 3))
            else:
                cv.set(x, y, pb.c("stone", 5 if coprime_hash(x, y, 7) < 4 else 4))

    # Stone Piloti Communal Entrance Canopy & Glass Doors (x=34..61 inside dx=2..3 x=32..63)
    cv.rect(32, 149, 63, 154, pb.c("brick", 1))
    cv.hline(32, 63, 149, pb.c("cream", 6))
    cv.rect(33, 150, 62, 152, pb.c("brick", 4))
    cv.hline(33, 62, 153, pb.c("cream", 5))
    cv.hline(45, 50, 154, pb.c("yellow", 5))  # warm entrance light

    # Stone piloti piers + glass lobby doors (x=34..61, y=155..173)
    cv.rect(34, 155, 61, 173, pb.c("stone", 2))
    cv.rect(34, 155, 37, 173, pb.c("stone", 5))
    cv.rect(58, 155, 61, 173, pb.c("stone", 5))
    # Security keypad on right pier
    cv.rect(59, 162, 60, 165, pb.c("kuro", 1))
    cv.set(59, 163, pb.c("blue", 4))

    # Double glass communal entrance doors (x=38..57, y=156..172)
    cv.rect(38, 156, 57, 172, pb.c("cha", 1))
    cv.frame(39, 157, 56, 171, pb.c("steel", 4))
    for y in range(158, 171):
        for x in range(40, 56):
            if x in (47, 48):
                cv.set(x, y, pb.c("cha", 1))
                continue
            d = (x - 40) + (y - 158)
            if d in (2, 3, 9):
                cv.set(x, y, pb.c("glass", 6))
            elif y >= 166:
                cv.set(x, y, pb.c("yellow", 5 if (x + y) % 2 == 0 else 4))
            else:
                cv.set(x, y, pb.c("glass", 3))
    cv.vline(46, 163, 166, pb.c("yellow", 5))
    cv.vline(49, 163, 166, pb.c("yellow", 5))
    # Granite entrance steps (x=33..62, y=173..175)
    cv.rect(33, 173, 62, 175, pb.c("stone", 6))
    cv.hline(33, 62, 174, pb.c("stone", 4))
    cv.hline(33, 62, 175, pb.c("stone", 2))

    # Flanking Planted Shrubs in terracotta brick planters (x=4..30 and x=65..91)
    for sx0, sx1, fl_col in ((4, 30, "orange"), (65, 91, "pink")):
        draw_shrub_cluster(cv, pb, sx0, 160, sx1 - sx0 + 1, 10, flower_ramp=fl_col)
        cv.rect(sx0, 170, sx1, 175, pb.c("brick", 1))
        cv.hline(sx0, sx1, 170, pb.c("cream", 5))
        for y in range(171, 175):
            for x in range(sx0 + 1, sx1):
                cv.set(x, y, pb.c("brick", 4 if (x + y) % 4 else 2))

    return cv


# ---------------------------------------------------------------------------
# 5. mc-bld-hotel-A.png (112x176, 7x11, entrance dx=2..4 x=32..79) - 서울호텔
# ---------------------------------------------------------------------------
def build_hotel_a(pb: PaletteBank) -> Canvas:
    w, h = 112, 176
    cv = Canvas(w, h)

    draw_side_return(cv, pb, 110, 10, 175, "cha", 1, 0)

    # --- 3/4 Recessed Rooftop Terrace Deck (y=1..27) ---
    cv.rect(1, 4, 109, 27, pb.c("cha", 1))
    cv.hline(2, 108, 5, pb.c("cream", 6))
    cv.hline(2, 108, 6, pb.c("cream", 5))
    cv.vline(2, 5, 26, pb.c("cream", 6))
    cv.vline(3, 6, 26, pb.c("cream", 4))
    cv.vline(107, 6, 26, pb.c("cream", 4))
    cv.vline(108, 5, 26, pb.c("cream", 2))
    cv.rect(4, 7, 106, 8, pb.c("cream", 2))
    # Rooftop cedar terrace deck (center) + stone pavers (sides)
    for y in range(9, 26):
        for x in range(4, 107):
            if 34 <= x <= 77:
                col = pb.c("cedar", 3 if (y % 3 == 0) else (5 if (x + y) % 5 == 0 else 4))
            else:
                col = pb.c("stone", 4 if ((x % 8 == 0) or (y % 4 == 0)) else 5)
            cv.set(x, y, col)
    # Brass terrace railing along front parapet (y=24..26)
    cv.hline(34, 77, 24, pb.c("yellow", 4))
    for rx in range(35, 77, 3):
        cv.vline(rx, 25, 26, pb.c("cha", 1))
    cv.hline(2, 108, 26, pb.c("cream", 5))
    cv.hline(1, 109, 27, pb.c("cha", 2))

    # Left Boutique Elevator Penthouse (x=7..30, y=1..19)
    cv.rect(10, 5, 33, 21, pb.c("stone", 2))
    cv.rect(6, 1, 31, 3, pb.c("cream", 6))
    cv.hline(6, 31, 3, pb.c("yellow", 3))
    cv.rect(7, 4, 30, 19, pb.c("cha", 1))
    cv.rect(8, 5, 29, 18, pb.c("cream", 5))
    cv.rect(12, 8, 19, 18, pb.c("cha", 2))
    cv.frame(12, 8, 19, 18, pb.c("yellow", 4))
    cv.rect(14, 10, 17, 13, pb.c("yellow", 5))  # warm glass door light
    cv.set(22, 10, pb.c("yellow", 5))  # terrace wall sconce

    # Center Timber/Bronze Rooftop Pergola (x=37..74, y=6..22)
    # Corner posts
    for px in (38, 55, 72):
        cv.vline(px, 8, 22, pb.c("cha", 1))
        cv.vline(px + 1, 8, 22, pb.c("cha", 3))
    # Overhead pergola beams & rafters
    cv.hline(37, 74, 7, pb.c("cha", 4))
    cv.hline(37, 74, 8, pb.c("cha", 2))
    cv.hline(37, 74, 18, pb.c("cha", 4))
    for rx in range(39, 73, 4):
        cv.vline(rx, 7, 18, pb.c("cha", 4))
        cv.vline(rx + 1, 9, 17, pb.c("cedar", 2))  # rafter shadow on deck
    # Warm rooftop bistro string lights + corner greenery
    for lx in range(41, 72, 6):
        cv.set(lx, 9, pb.c("yellow", 5))
    draw_shrub_cluster(cv, pb, 35, 19, 6, 4)
    draw_shrub_cluster(cv, pb, 70, 19, 6, 4)

    # Right Rooftop Chillers (x=81..104)
    draw_hvac_chiller(cv, pb, 81, 8, 22, 13, pb.c("stone", 2))

    # --- Champagne & Bronze Classical Entablature Cornice (y=28..32) ---
    cv.hline(0, 110, 28, pb.c("cream", 6))
    cv.hline(0, 110, 29, pb.c("cream", 5))
    for x in range(1, 110):
        cv.set(x, 30, pb.c("yellow", 4 if x % 3 != 0 else 2))
    cv.hline(1, 109, 31, pb.c("cream", 4))
    cv.hline(1, 109, 32, pb.c("cha", 2))

    # --- 6 Upper Boutique Guestroom Floors (y=33..140: 6 floors x 18px) ---
    for y in range(33, 141):
        for x in range(1, 110):
            if x in (1, 109):
                cv.set(x, y, pb.c("cha", 1))
            elif (y - 33) % 6 == 0:
                cv.set(x, y, pb.c("cream", 3))
            else:
                hval = coprime_hash(x, y, 13)
                cv.set(x, y, pb.c("cream", 5 if hval < 6 else 6) if hval < 10 else pb.c("kinari", 4))

    # 5 Rhythmic Fluted Champagne Pilasters framing 4 guestroom bays
    for px0, px1 in ((2, 7), (28, 32), (53, 57), (78, 82), (103, 108)):
        for y in range(33, 141):
            for x in range(px0, px1 + 1):
                if x == px0:
                    cv.set(x, y, pb.c("cream", 6))
                elif x == px1:
                    cv.set(x, y, pb.c("cream", 2))
                elif (x - px0) % 2 == 1:
                    cv.set(x, y, pb.c("cream", 4))
                else:
                    cv.set(x, y, pb.c("cream", 5))

    guest_bays = ((9, 26), (34, 51), (59, 76), (84, 101))
    lamp_map = (
        (True, False, True, True),
        (False, True, True, False),
        (True, True, False, True),
        (True, False, True, False),
        (False, True, True, True),
        (True, True, False, True),
    )
    for fl_idx in range(6):
        fy = 33 + fl_idx * 18
        # Molded bronze/limestone floor band (fy+16 .. fy+17)
        cv.hline(2, 108, fy + 16, pb.c("cream", 6))
        cv.hline(2, 108, fy + 17, pb.c("cream", 3))

        for b_i, (wx0, wx1) in enumerate(guest_bays):
            lit = lamp_map[fl_idx][b_i]
            # Stone lintel & keystone
            cv.hline(wx0, wx1, fy + 1, pb.c("cream", 6))
            mid_w = (wx0 + wx1) // 2
            cv.rect(mid_w - 1, fy, mid_w + 1, fy + 1, pb.c("white", 6))
            # Bronze double-casement guestroom window (fy+2 .. fy+14)
            cv.rect(wx0 + 1, fy + 2, wx1 - 1, fy + 14, pb.c("cha", 1))
            cv.vline(mid_w, fy + 2, fy + 14, pb.c("yellow", 3))
            cv.hline(wx0 + 1, wx1 - 1, fy + 5, pb.c("yellow", 3))

            for p_x0, p_x1 in ((wx0 + 2, mid_w - 1), (mid_w + 1, wx1 - 2)):
                for gy in range(fy + 3, fy + 14):
                    if gy == fy + 5:
                        continue
                    for gx in range(p_x0, p_x1 + 1):
                        if gx in (wx0 + 2, wx1 - 2) and gy > fy + 5:
                            cv.set(gx, gy, pb.c("maple", 4 if lit else 2))  # velvet hotel drapes
                        elif lit and gy >= fy + 8:
                            # Warm golden bedside lamp glow
                            dist_lamp = abs(gx - (p_x0 + p_x1) // 2) + abs(gy - (fy + 10))
                            if dist_lamp <= 1:
                                cv.set(gx, gy, pb.c("cream", 6))
                            elif dist_lamp <= 3:
                                cv.set(gx, gy, pb.c("yellow", 5))
                            else:
                                cv.set(gx, gy, pb.c("orange", 4))
                        else:
                            d = (gx - p_x0) + (gy - (fy + 3))
                            if d in (2, 3):
                                cv.set(gx, gy, pb.c("glass", 5))
                            else:
                                cv.set(gx, gy, pb.c("navy", 2 if gy > fy + 8 else 3))

            # Ornate French-balcony railing (fy+10 .. fy+14) + brass top rail + stone sill
            cv.hline(wx0, wx1, fy + 10, pb.c("yellow", 4))
            for rx in range(wx0 + 1, wx1, 2):
                cv.vline(rx, fy + 11, fy + 13, pb.c("kuro", 1))
            cv.hline(wx0, wx1, fy + 14, pb.c("kuro", 1))
            cv.hline(wx0, wx1, fy + 15, pb.c("cream", 6))

    # --- Bold 14px Burgundy & Gold Framed Fascia Canopy (y=141..154) ---
    cv.rect(2, 141, 108, 154, pb.c("maple", 0))
    # Sculpted brass & gold bezel
    cv.hline(3, 107, 141, pb.c("yellow", 5))
    cv.hline(3, 107, 154, pb.c("yellow", 4))
    cv.vline(3, 141, 154, pb.c("yellow", 5))
    cv.vline(107, 141, 154, pb.c("yellow", 3))
    # 12px royal burgundy field (y=142..153)
    for y in range(142, 154):
        m_idx = 2 if y <= 144 else (1 if y <= 150 else 0)
        cv.hline(4, 106, y, pb.c("maple", m_idx))
    cv.hline(4, 106, 142, pb.c("maple", 3))

    # Left Gold Star Emblem (center x=16, y=147)
    sx, sy = 16, 147
    star_rows = (
        "000010000",
        "000111000",
        "000111000",
        "111111111",
        "011111110",
        "001111100",
        "011101110",
        "011000110",
        "110000011",
    )
    cv.bitmap(sx - 4, sy - 4, star_rows, fg=pb.c("yellow", 5), shadow=pb.c("maple", 0), top_glint=pb.c("cream", 6))

    # Crisp Hangul: 서울호텔 (x=31..72, baseline y=151, shadow y=152)
    cv.text_hangul(
        31,
        142,
        [GLYPHS_10["서"], GLYPHS_10["울"], GLYPHS_10["호"], GLYPHS_10["텔"]],
        fg=pb.c("cream", 6),
        shadow=pb.c("maple", 0),
        gap=2,
        top_glint=pb.c("yellow", 5),
    )

    # Right 3 Boutique Rating Diamonds/Stars (x=81..101, y=146..150)
    for dx_s in (83, 90, 97):
        for r_dy in range(-2, 3):
            sp = 2 - abs(r_dy)
            cv.hline(dx_s - sp, dx_s + sp, 148 + r_dy, pb.c("yellow", 5 if r_dy <= 0 else 4))

    # --- 1F Brass-Framed Lobby Entrance & Potted Topiaries (y=155..175) ---
    for y in range(155, 176):
        for x in range(1, 110):
            if x in (1, 109):
                cv.set(x, y, pb.c("cha", 1))
            elif y >= 173:
                cv.set(x, y, pb.c("cha", 1 if y >= 174 else 2))
            else:
                cv.set(x, y, pb.c("stone", 6 if coprime_hash(x, y, 7) < 3 else 5))

    # Scalloped burgundy-and-gold marquee valence over entrance (x=34..77, y=155..158)
    cv.rect(34, 155, 77, 157, pb.c("maple", 2))
    cv.hline(34, 77, 155, pb.c("maple", 0))
    for x in range(34, 78):
        cv.set(x, 158, pb.c("yellow", 5 if x % 2 == 0 else 3))

    # Brass-Framed Grand Lobby Entrance at x=36..75 (dx=2..4 x=32..79)
    cv.rect(36, 159, 75, 173, pb.c("cha", 1))
    cv.frame(37, 159, 74, 172, pb.c("yellow", 4))
    cv.vline(45, 159, 172, pb.c("yellow", 4))
    cv.vline(66, 159, 172, pb.c("yellow", 4))
    for y in range(160, 173):
        for x in range(38, 74):
            if x in (45, 66):
                continue
            if x in (55, 56):
                cv.set(x, y, pb.c("yellow", 4 if x == 55 else 5))
                continue
            # Warm chandelier lobby glow inside
            if y <= 163 and 50 <= x <= 61:
                cv.set(x, y, pb.c("cream", 6) if (x + y) % 2 == 0 else pb.c("yellow", 5))
            elif y >= 168:
                cv.set(x, y, pb.c("orange", 4 if (46 <= x <= 65) else 3))
            else:
                cv.set(x, y, pb.c("yellow", 4) if (46 <= x <= 65 and (x + y) % 3 == 0) else pb.c("cha", 3))
    # Brass door handles
    cv.vline(53, 165, 168, pb.c("cream", 6))
    cv.vline(58, 165, 168, pb.c("cream", 6))
    # Burgundy & gold VIP carpet runner across threshold (x=47..64, y=173..175)
    cv.rect(34, 173, 77, 175, pb.c("stone", 5))
    cv.rect(47, 173, 64, 175, pb.c("maple", 2))
    cv.vline(47, 173, 175, pb.c("yellow", 4))
    cv.vline(64, 173, 175, pb.c("yellow", 4))

    # Flanking Warm Lounge Windows (x=9..25 and x=86..102)
    for wx0, wx1 in ((9, 25), (86, 102)):
        cv.rect(wx0, 158, wx1, 170, pb.c("cha", 1))
        cv.frame(wx0 + 1, 159, wx1 - 1, 169, pb.c("yellow", 4))
        for y in range(160, 169):
            for x in range(wx0 + 2, wx1 - 1):
                if x == (wx0 + wx1) // 2:
                    cv.set(x, y, pb.c("yellow", 3))
                elif y >= 165:
                    cv.set(x, y, pb.c("yellow", 5 if (x + y) % 4 == 0 else 4))
                else:
                    cv.set(x, y, pb.c("cha", 3))

    # 4 Sculpted Potted Topiaries flanking lobby & outer corners
    for tx in (3, 28, 79, 104):
        # Upper & lower sculpted foliage tiers (multi-lobed, non-circular)
        draw_shrub_cluster(cv, pb, tx, 161, 5, 4)
        cv.vline(tx + 2, 165, 166, pb.c("wood", 3))
        draw_shrub_cluster(cv, pb, tx - 1 if tx > 3 else tx, 166, 6 if tx > 3 and tx < 104 else 5, 5)
        # Ornate brass/travertine urn pot
        cv.rect(tx, 171, tx + 4, 175, pb.c("cha", 2))
        cv.hline(tx, tx + 4, 171, pb.c("yellow", 4))
        cv.rect(tx + 1, 172, tx + 3, 174, pb.c("yellow", 3))

    return cv


# ---------------------------------------------------------------------------
# 6. mc-bld-office-wide-C.png (128x176, 8x11, entrance dx=3..4 x=48..79) - 대한빌딩
# ---------------------------------------------------------------------------
def build_office_wide_c(pb: PaletteBank) -> Canvas:
    w, h = 128, 176
    cv = Canvas(w, h)

    draw_side_return(cv, pb, 126, 9, 175, "kuro", 2, 1)

    # --- 3/4 Recessed Roof (30px top depth: y=2..31) ---
    cv.rect(1, 3, 125, 31, pb.c("kuro", 1))
    cv.hline(2, 124, 4, pb.c("white", 6))
    cv.hline(2, 124, 5, pb.c("stone", 6))
    cv.vline(2, 4, 30, pb.c("white", 5))
    cv.vline(3, 5, 30, pb.c("stone", 5))
    cv.vline(123, 5, 30, pb.c("stone", 5))
    cv.vline(124, 4, 30, pb.c("stone", 3))
    cv.rect(4, 6, 122, 8, pb.c("concrete", 1))
    # Technical roof deck (x=4..122, y=9..29)
    for y in range(9, 30):
        for x in range(4, 123):
            if (x - 4) % 16 == 0 or (y - 9) % 6 == 0:
                col = pb.c("tarmac", 2)
            else:
                col = pb.c("pavement", 3 if coprime_hash(x, y, 7) < 4 else 4)
            cv.set(x, y, col)

    # Central Mechanical Penthouse (x=44..82, y=1..20)
    cv.rect(48, 6, 86, 22, pb.c("tarmac", 0))
    cv.rect(43, 1, 83, 3, pb.c("white", 6))
    cv.hline(43, 83, 3, pb.c("stone", 4))
    cv.rect(44, 4, 82, 20, pb.c("kuro", 1))
    for y in range(5, 20):
        for x in range(45, 82):
            cv.set(x, y, pb.c("steel", 5 if (x % 4 != 0) else 3))
    # Penthouse double doors + intake louvers
    cv.rect(49, 9, 58, 19, pb.c("kuro", 1))
    cv.vline(53, 9, 19, pb.c("steel", 4))
    cv.set(52, 14, pb.c("yellow", 4))
    cv.set(54, 14, pb.c("yellow", 4))
    cv.rect(63, 8, 78, 16, pb.c("kuro", 1))
    for ly in range(9, 16, 2):
        cv.hline(64, 77, ly, pb.c("steel", 4))

    # Twin Industrial Cooling Towers flanking mechanical penthouse (x=10..34 and x=92..116)
    # Chilled-water pipe headers linking towers to penthouse
    cv.rect(34, 15, 44, 17, pb.c("steel", 5))
    cv.hline(34, 44, 17, pb.c("steel", 2))
    cv.rect(82, 15, 92, 17, pb.c("steel", 5))
    cv.hline(82, 92, 17, pb.c("steel", 2))

    for tx0 in (10, 92):
        cv.rect(tx0 + 3, 9, tx0 + 26, 25, pb.c("tarmac", 0))
        cv.rect(tx0, 6, tx0 + 23, 23, pb.c("kuro", 1))
        # Upper fan deck & shroud
        cv.rect(tx0 + 1, 7, tx0 + 22, 15, pb.c("steel", 5))
        cv.hline(tx0 + 1, tx0 + 22, 7, pb.c("white", 6))
        # Recessed dark circular fan throat (tx0+4 .. tx0+19, y=8..14)
        for fy in range(8, 15):
            for fx in range(tx0 + 4, tx0 + 20):
                if fy in (8, 14) and fx in (tx0 + 4, tx0 + 19):
                    continue
                cv.set(fx, fy, pb.c("kuro", 1))
        # Cooling fan rotor blades
        fcx = tx0 + 11
        cv.hline(tx0 + 6, tx0 + 17, 11, pb.c("steel", 4))
        cv.vline(fcx, 9, 13, pb.c("steel", 4))
        cv.vline(fcx + 1, 9, 13, pb.c("steel", 5))
        cv.rect(fcx, 10, fcx + 1, 12, pb.c("white", 6))
        # Lower intake louver basin (y=16..22)
        for ly in range(16, 23):
            col = pb.c("steel", 4 if ly % 2 == 0 else 2)
            cv.hline(tx0 + 1, tx0 + 22, ly, col)

    # Rooftop safety parapet rail along inner front edge (y=27..29)
    cv.hline(6, 120, 27, pb.c("steel", 5))
    for rx in range(6, 121, 5):
        cv.vline(rx, 28, 29, pb.c("steel", 3))
    cv.hline(2, 124, 30, pb.c("stone", 6))
    cv.hline(1, 125, 31, pb.c("kuro", 1))

    # --- Monumental Ivory-Granite & Charcoal Crown Cornice (y=32..35) ---
    cv.hline(0, 126, 32, pb.c("white", 6))
    cv.hline(0, 126, 33, pb.c("stone", 6))
    cv.hline(1, 125, 34, pb.c("kuro", 2))
    cv.hline(1, 125, 35, pb.c("stone", 3))

    # --- 6 Upper Corporate Curtain-Wall Floors (y=36..137: 6 floors x 17px) ---
    # 5 Sculpted Ivory-Granite Vertical Piers dividing 4 wide curtain-wall bays
    piers = ((1, 7), (32, 36), (61, 66), (91, 95), (120, 125))
    for px0, px1 in piers:
        for y in range(36, 138):
            for x in range(px0, px1 + 1):
                if x == 1 or x == 125:
                    cv.set(x, y, pb.c("kuro", 1))
                elif x in (px0, px0 + 1):
                    cv.set(x, y, pb.c("white", 6 if x == px0 else 5))
                elif x == px1:
                    cv.set(x, y, pb.c("stone", 3))
                elif (y - 36) % 6 == 0:
                    cv.set(x, y, pb.c("stone", 4))
                else:
                    cv.set(x, y, pb.c("stone", 6 if coprime_hash(x, y, 7) < 4 else 5))

    bays = ((8, 31), (37, 60), (67, 90), (96, 119))
    lit_offices = {
        (0, 1), (0, 3),
        (1, 0), (1, 2),
        (2, 1), (2, 2),
        (3, 0), (3, 3),
        (4, 1), (4, 2),
        (5, 0), (5, 3),
    }
    for fl_idx in range(6):
        fy = 36 + fl_idx * 17
        for b_i, (bx0, bx1) in enumerate(bays):
            is_lit = (fl_idx, b_i) in lit_offices
            # Architectural charcoal-aluminum spandrel beam (fy+14 .. fy+16)
            cv.hline(bx0, bx1, fy + 14, pb.c("steel", 5))
            cv.hline(bx0, bx1, fy + 15, pb.c("kuro", 2))
            cv.hline(bx0, bx1, fy + 16, pb.c("kuro", 1))
            for mx in (bx0 + 7, bx0 + 15):
                cv.vline(mx, fy + 15, fy + 16, pb.c("kuro", 3))

            # 3-module curtain-wall glazing (fy .. fy+13, ZERO flat stripes, ZERO white X crosses!)
            cv.rect(bx0, fy, bx1, fy + 13, pb.c("kuro", 1))
            for m in range(3):
                gx0 = bx0 + 1 + m * 8
                gx1 = min(bx1 - 1, gx0 + 6)
                for gy in range(fy + 1, fy + 13):
                    for gx in range(gx0, gx1 + 1):
                        # Broad architectural sky reflection band across whole facade
                        sky_band = (gx + gy * 2) % 29
                        if gy == fy + 2 and is_lit and (gx - gx0) in (1, 2, 3, 4, 5):
                            # Warm recessed interior office ceiling LED strip
                            col = pb.c("cream", 6)
                        elif gy == fy + 12:
                            # Visible interior floor slab edge
                            col = pb.c("steel", 3 if is_lit else 2)
                        elif sky_band in (4, 5, 6):
                            col = pb.c("glass", 5 if gy < fy + 7 else 4)
                        elif sky_band == 7:
                            col = pb.c("tile", 6)
                        elif is_lit and gy >= fy + 8:
                            col = pb.c("tile", 4 if (gx + gy) % 3 == 0 else 3)
                        elif gy < fy + 6:
                            col = pb.c("tile", 4 if b_i < 2 else 3)
                        else:
                            col = pb.c("tile", 2 if gy < fy + 10 else 1)
                        cv.set(gx, gy, col)
                if m < 2:
                    cv.vline(gx1 + 1, fy + 1, fy + 13, pb.c("steel", 3))

    # --- Bold 14px Charcoal-and-Brass Architectural Fascia (y=138..151) ---
    cv.rect(2, 138, 124, 151, pb.c("kuro", 0))
    cv.hline(3, 123, 138, pb.c("yellow", 5))
    cv.hline(3, 123, 151, pb.c("yellow", 3))
    cv.vline(3, 138, 151, pb.c("yellow", 4))
    cv.vline(123, 138, 151, pb.c("yellow", 3))
    for y in range(139, 151):
        k_idx = 2 if y <= 141 else 1
        for x in range(4, 123):
            if x in (34, 92):
                cv.set(x, y, pb.c("kuro", 0))
            else:
                cv.set(x, y, pb.c("kuro", k_idx))
    cv.hline(4, 122, 139, pb.c("kuro", 3))

    # Left Corporate Interlocking Brass Diamond Monogram (x=14..26, y=140..149, zero letters)
    mcx, mcy = 20, 144
    for dy in range(-4, 5):
        sp = 4 - abs(dy)
        for dx in range(-sp, sp + 1):
            d = abs(dx) + abs(dy)
            if d in (3, 4):
                cv.set(mcx + dx, mcy + dy, pb.c("yellow", 5 if dx + dy <= 0 else 3))
            elif d == 1:
                cv.set(mcx + dx, mcy + dy, pb.c("white", 6))

    # Crisp 9w x 10h Hangul: 대한빌딩 centered at x=43..84, y=140..149 (+ 1px shadow y=150)
    cv.text_hangul(
        43,
        140,
        [GLYPHS_10["대"], GLYPHS_10["한"], GLYPHS_10["빌"], GLYPHS_10["딩"]],
        fg=pb.c("white", 6),
        shadow=pb.c("kuro", 0),
        gap=2,
        top_glint=pb.c("cream", 6),
    )

    # Right Brushed Brass Architectural Louver Bars (x=98..116, y=142..148)
    for ly in (142, 145, 148):
        cv.hline(98, 116, ly, pb.c("yellow", 4))
    cv.hline(102, 116, 142, pb.c("yellow", 5))

    # --- 1F Wide Stone Colonnade Lobby Showcase & Centered Entrance (y=152..175) ---
    # Colonnade granite piers (x=1..8, x=42..48, x=79..85, x=119..125)
    for y in range(152, 176):
        for x in range(1, 126):
            if x in (1, 125):
                cv.set(x, y, pb.c("kuro", 1))
            elif y >= 172:
                cv.set(x, y, pb.c("pavement", 1 if y >= 174 else 2))
            else:
                cv.set(x, y, pb.c("stone", 6 if coprime_hash(x, y, 7) < 4 else 5))

    for px0, px1 in ((2, 8), (42, 48), (79, 85), (119, 124)):
        for y in range(152, 172):
            cv.set(px0, y, pb.c("white", 6))
            cv.set(px1, y, pb.c("stone", 3))
            if px1 - px0 >= 5:
                cv.set(px0 + 2, y, pb.c("stone", 4))
                cv.set(px0 + 4, y, pb.c("stone", 4))

    # Left & Right Corporate Atrium Lobby Showcases (x=9..41 and x=86..118, y=154..171)
    for wx0, wx1 in ((9, 41), (86, 118)):
        cv.rect(wx0, 154, wx1, 171, pb.c("kuro", 1))
        cv.frame(wx0 + 1, 155, wx1 - 1, 170, pb.c("steel", 4))
        m1 = wx0 + 11
        m2 = wx0 + 21
        for y in range(156, 170):
            for x in range(wx0 + 2, wx1 - 1):
                if x in (m1, m2):
                    cv.set(x, y, pb.c("steel", 4))
                elif y == 157 and (x - wx0) % 5 != 0:
                    cv.set(x, y, pb.c("cream", 6))  # atrium cove lighting
                elif y >= 166:
                    # Warm marble concierge desk / indoor planter inside lobby
                    if wx0 + 8 <= x <= wx1 - 8 and y <= 168:
                        cv.set(x, y, pb.c("cedar", 5))
                    else:
                        cv.set(x, y, pb.c("cream", 5))
                elif (x + y) % 13 in (0, 1):
                    cv.set(x, y, pb.c("glass", 5))
                else:
                    cv.set(x, y, pb.c("tile", 2 if y < 162 else 3))
        # Indoor lobby greenery silhouette
        draw_shrub_cluster(cv, pb, wx0 + 3, 165, 5, 4)

    # Centered Charcoal-and-Brass Canopy & Double Glass Entrance at x=50..77 (dx=3..4 x=48..79)
    cv.rect(47, 152, 80, 155, pb.c("kuro", 1))
    cv.hline(48, 79, 152, pb.c("yellow", 5))
    cv.hline(48, 79, 153, pb.c("kuro", 3))
    cv.hline(48, 79, 154, pb.c("yellow", 3))
    for lx in (51, 59, 67, 75):
        cv.hline(lx, lx + 1, 155, pb.c("yellow", 5))

    cv.rect(50, 156, 77, 173, pb.c("kuro", 1))
    cv.frame(51, 157, 76, 172, pb.c("yellow", 4))
    cv.vline(56, 157, 172, pb.c("steel", 4))
    cv.vline(71, 157, 172, pb.c("steel", 4))
    for y in range(158, 172):
        for x in range(52, 76):
            if x in (56, 71):
                continue
            if x in (63, 64):
                cv.set(x, y, pb.c("yellow", 3 if x == 63 else 5))
                continue
            d = (x - 52) + (y - 158)
            if y == 165 and 57 <= x <= 70:
                cv.set(x, y, pb.c("yellow", 4))
            elif d in (3, 4, 12):
                cv.set(x, y, pb.c("glass", 6))
            elif y >= 168:
                cv.set(x, y, pb.c("cream", 6 if (x + y) % 2 == 0 else 5))
            else:
                cv.set(x, y, pb.c("glass", 3 if y < 164 else 2))
    # Brass push handles
    cv.vline(61, 163, 168, pb.c("white", 6))
    cv.vline(66, 163, 168, pb.c("white", 6))
    # Wide polished granite steps across dx=3..4 (x=48..79, y=173..175)
    cv.rect(48, 173, 79, 175, pb.c("stone", 5))
    cv.hline(48, 79, 173, pb.c("white", 6))
    cv.hline(48, 79, 175, pb.c("stone", 2))

    return cv


def verify_in_memory_and_save(
    cv: Canvas,
    out_path: Path,
    allowed_rgb: set[tuple[int, int, int]],
    *,
    disallow_pure_black: bool = True,
) -> SpriteReport:
    """Validate sprite in RAM (/dev/shm) via verify_sprite BEFORE writing to OUT_DIR."""
    shm_root = Path("/dev/shm") if Path("/dev/shm").is_dir() else None
    im = cv.to_image()
    with tempfile.TemporaryDirectory(dir=shm_root) as tmp_dir:
        tmp_path = Path(tmp_dir) / out_path.name
        im.save(tmp_path, format="PNG")
        rep = verify_sprite(
            tmp_path,
            allowed_rgb,
            forbid_pure_black=disallow_pure_black,
        )
        if (
            not rep.ok
            or rep.palette_violations != 0
            or rep.alpha_violations != 0
            or rep.pure_black_pixels != 0
        ):
            raise RuntimeError(
                f"Validation failed for {out_path.name}: errors={rep.errors} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"pure_black={rep.pure_black_pixels}"
            )
        out_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(tmp_path, out_path)
    return rep


def main() -> int:
    pb = PaletteBank(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)

    builders = [
        ("mc-bld-bank-A.png", (112, 128), build_bank_a),
        ("mc-bld-mid4-C.png", (96, 144), build_mid4_c),
        ("mc-bld-hospital-A.png", (112, 160), build_hospital_a),
        ("mc-bld-apt-balcony-A.png", (96, 176), build_apt_balcony_a),
        ("mc-bld-hotel-A.png", (112, 176), build_hotel_a),
        ("mc-bld-office-wide-C.png", (128, 176), build_office_wide_c),
    ]

    passed = 0
    for filename, expected_wh, fn in builders:
        cv = fn(pb)
        assert (cv.w, cv.h) == expected_wh, f"{filename}: got {(cv.w, cv.h)}, expected {expected_wh}"
        out_path = OUT_DIR / filename
        rep = verify_in_memory_and_save(
            cv,
            out_path,
            allowed_rgb,
            disallow_pure_black=True,
        )
        passed += 1
        print(
            f"[PASS] {filename:26s} {rep.width:3d}x{rep.height:3d} "
            f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} sha256={rep.pixel_sha256[:12]}"
        )

    print(f"\nSummary: {passed}/{len(builders)} [PASS] -> {OUT_DIR.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
