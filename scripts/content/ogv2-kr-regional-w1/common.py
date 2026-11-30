#!/usr/bin/env python3
"""Shared Carbon Medium 1-pass pixel-art primitives for Wave 1 Korean Regional Cities.

Strictly locked to `fable-city.json` (pv=0, av=0, pure_black=0) with an automated
cool-palette guard (`yellow_bias <= 0.0`, `warm_yellow_pct <= 3.0%`) so zero
sprites drift into warm cream/yellow cast.
"""
from __future__ import annotations

import colorsys
import json
import os
import sys
import tempfile
from pathlib import Path
from typing import Sequence

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness/object-gen-v2"))

from objectgen_v2.palette import SpriteReport, load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = ROOT / "tiledata/modern-city/ogv2-kr-regional-w1/pieces"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


class PaletteBank:
    def __init__(self, path: Path) -> None:
        raw = json.loads(path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        for name, hex_list in raw["ramps"].items():
            cols: list[RGBA] = []
            for hx in hex_list:
                h = hx.lstrip("#")
                rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
                assert rgb != (0, 0, 0), f"Pure black in {name}"
                cols.append((rgb[0], rgb[1], rgb[2], 255))
            self.ramps[name] = cols

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]


PB = PaletteBank(PALETTE_PATH)


def h2(x: int, y: int, salt: int = 0) -> int:
    v = (x * 73856093) ^ (y * 19349663) ^ (salt * 83492791)
    return (v & 0x7FFFFFFF) % 97


class Canvas:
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


# 9x10 Bold Korean Hangul Sign Glyphs (1 = crisp foreground, 0 = background)
GLYPHS_10: dict[str, tuple[str, ...]] = {
    "한": (
        "001110010",
        "111111010",
        "011110011",
        "100001010",
        "011110010",
        "000000010",
        "010000000",
        "010000000",
        "011111110",
        "000000000",
    ),
    "솔": (
        "000110000",
        "001111000",
        "011001100",
        "100000010",
        "000110000",
        "111111111",
        "011111110",
        "000000110",
        "011111110",
        "011111110",
    ),
    "농": (
        "010000010",
        "010000010",
        "011111110",
        "000010000",
        "111111111",
        "000000000",
        "001111100",
        "010000010",
        "010000010",
        "001111100",
    ),
    "협": (
        "001000101",
        "111110101",
        "010101101",
        "100010101",
        "011101101",
        "000000101",
        "010000101",
        "011111111",
        "010000001",
        "011111111",
    ),
    "종": (
        "111111110",
        "000110000",
        "011001100",
        "100110010",
        "111111111",
        "000000000",
        "001111100",
        "010000010",
        "010000010",
        "001111100",
    ),
    "묘": (
        "011111110",
        "010000010",
        "010000010",
        "010000010",
        "011111110",
        "001000100",
        "001000100",
        "001000100",
        "111111111",
        "000000000",
    ),
    "약": (
        "001110100",
        "010001110",
        "010001100",
        "010001110",
        "001110100",
        "000000100",
        "011111100",
        "000000100",
        "000000100",
        "000000100",
    ),
    "청": (
        "001100010",
        "111111010",
        "001100110",
        "010010010",
        "100001010",
        "000000010",
        "001111100",
        "010000010",
        "010000010",
        "001111100",
    ),
    "다": (
        "111110100",
        "100000100",
        "100000100",
        "100000111",
        "100000100",
        "100000100",
        "100000100",
        "111110100",
        "000000100",
        "000000100",
    ),
    "방": (
        "100010100",
        "100010100",
        "111110111",
        "100010100",
        "111110100",
        "000000100",
        "001111100",
        "010000010",
        "010000010",
        "001111100",
    ),
    "장": (
        "111110100",
        "001000100",
        "010100111",
        "100010100",
        "000000100",
        "000000100",
        "001111100",
        "010000010",
        "010000010",
        "001111100",
    ),
    "터": (
        "111110010",
        "100000010",
        "100000010",
        "111100010",
        "100001110",
        "100000010",
        "100000010",
        "111110010",
        "000000010",
        "000000010",
    ),
    "국": (
        "011111110",
        "000000010",
        "000000010",
        "111111111",
        "000010000",
        "000010000",
        "011111110",
        "000000010",
        "000000010",
        "000000010",
    ),
    "밥": (
        "100010100",
        "100010100",
        "111110111",
        "100010100",
        "111110100",
        "000000000",
        "010000010",
        "011111110",
        "010000010",
        "011111110",
    ),
    "대": (
        "111101010",
        "100001010",
        "100001010",
        "100001110",
        "100001010",
        "100001010",
        "100001010",
        "111101010",
        "000001010",
        "000001010",
    ),
    "성": (
        "001000010",
        "001000010",
        "010101110",
        "100010010",
        "100010010",
        "000000010",
        "001111100",
        "010000010",
        "010000010",
        "001111100",
    ),
    "여": (
        "001110010",
        "010001110",
        "010001010",
        "010001110",
        "010001010",
        "001110010",
        "000000010",
        "000000010",
        "000000010",
        "000000010",
    ),
    "관": (
        "011111010",
        "000001010",
        "001001011",
        "001000010",
        "111111010",
        "000000010",
        "010000000",
        "010000000",
        "011111110",
        "000000000",
    ),
    "버": (
        "100010010",
        "100010010",
        "111110010",
        "100011110",
        "100010010",
        "111110010",
        "000000010",
        "000000010",
        "000000010",
        "000000010",
    ),
    "들": (
        "011111110",
        "010000000",
        "011111110",
        "000000000",
        "111111111",
        "000000000",
        "011111110",
        "000000010",
        "011111110",
        "011111110",
    ),
    "군": (
        "011111110",
        "000000010",
        "000000010",
        "111111111",
        "000010000",
        "000010000",
        "010000000",
        "010000000",
        "011111110",
        "000000000",
    ),
    "현": (
        "001100010",
        "111111010",
        "011110110",
        "100001110",
        "011110010",
        "000000010",
        "010000000",
        "010000000",
        "011111110",
        "000000000",
    ),
    "이": (
        "001110010",
        "010001010",
        "010001010",
        "010001010",
        "010001010",
        "010001010",
        "001110010",
        "000000010",
        "000000010",
        "000000010",
    ),
    "발": (
        "100010100",
        "100010100",
        "111110111",
        "100010100",
        "111110100",
        "000000000",
        "011111110",
        "000000010",
        "011111110",
        "011111110",
    ),
    "수": (
        "000110000",
        "001001000",
        "010000100",
        "100000010",
        "000000000",
        "111111111",
        "000010000",
        "000010000",
        "000010000",
        "000010000",
    ),
    "산": (
        "001100100",
        "001100100",
        "010010111",
        "100001100",
        "100001100",
        "000000100",
        "010000000",
        "010000000",
        "011111110",
        "000000000",
    ),
    "시": (
        "001100010",
        "001100010",
        "010010010",
        "010010010",
        "100001010",
        "100001010",
        "100001010",
        "000000010",
        "000000010",
        "000000010",
    ),
    "활": (
        "001000100",
        "111110100",
        "011100111",
        "010100100",
        "001000100",
        "111111100",
        "011111110",
        "000000010",
        "011111110",
        "011111110",
    ),
    "어": (
        "001110010",
        "010001010",
        "010001010",
        "010001110",
        "010001010",
        "010001010",
        "001110010",
        "000000010",
        "000000010",
        "000000010",
    ),
    "횟": (
        "001000010",
        "111110010",
        "011100010",
        "010100010",
        "001000010",
        "111111010",
        "000110000",
        "001001000",
        "010000100",
        "100000010",
    ),
    "집": (
        "111110010",
        "001000010",
        "001000010",
        "010100010",
        "100010010",
        "000000000",
        "010000010",
        "011111110",
        "010000010",
        "011111110",
    ),
    "건": (
        "111110010",
        "000010010",
        "000011110",
        "000010010",
        "000010010",
        "000000010",
        "010000000",
        "010000000",
        "011111110",
        "000000000",
    ),
    "물": (
        "011111110",
        "010000010",
        "011111110",
        "000000000",
        "111111111",
        "000010000",
        "011111110",
        "000000010",
        "011111110",
        "011111110",
    ),
    "점": (
        "111110010",
        "001000010",
        "010101110",
        "100010010",
        "000000010",
        "000000000",
        "011111110",
        "010000010",
        "010000010",
        "011111110",
    ),
    "바": (
        "100010100",
        "100010100",
        "100010100",
        "111110111",
        "100010100",
        "100010100",
        "111110100",
        "000000100",
        "000000100",
        "000000100",
    ),
    "카": (
        "111110100",
        "000010100",
        "000010100",
        "111110111",
        "000010100",
        "000010100",
        "000010100",
        "000000100",
        "000000100",
        "000000100",
    ),
    "페": (
        "111110101",
        "010100101",
        "010101101",
        "010100101",
        "010100101",
        "111110101",
        "000000101",
        "000000101",
        "000000101",
        "000000101",
    ),
    "연": (
        "001110010",
        "010001110",
        "010001010",
        "010001110",
        "001110010",
        "000000010",
        "010000000",
        "010000000",
        "011111110",
        "000000000",
    ),
    "안": (
        "001110100",
        "010001100",
        "010001111",
        "010001100",
        "001110100",
        "000000100",
        "010000000",
        "010000000",
        "011111110",
        "000000000",
    ),
    "부": (
        "100001000",
        "100001000",
        "111111000",
        "100001000",
        "111111000",
        "000000000",
        "111111111",
        "000010000",
        "000010000",
        "000010000",
    ),
    "두": (
        "011111110",
        "010000000",
        "010000000",
        "011111110",
        "000000000",
        "111111111",
        "000010000",
        "000010000",
        "000010000",
        "000010000",
    ),
}

for _ch, _rows in GLYPHS_10.items():
    assert len(_rows) == 10 and all(len(r) == 9 and set(r) <= {"0", "1"} for r in _rows), _ch


def draw_hangul_sign(
    cv: Canvas,
    pb: PaletteBank,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    text: str,
    bg_ramp: str,
    bg_idx: int = 1,
    trim_col: RGBA | None = None,
    fg_col: RGBA | None = None,
) -> None:
    """Draw a crisp Korean fascia sign board with 9x10 white Hangul glyphs + 1px shadow."""
    cv.frame(x0, y0, x1, y1, pb.c("kuro", 0))
    tcol = trim_col if trim_col is not None else pb.c("steel", 5)
    cv.frame(x0 + 1, y0 + 1, x1 - 1, y1 - 1, tcol)
    cv.hline(x0 + 1, x1 - 1, y0 + 1, pb.c("white", 6))
    cv.rect(x0 + 2, y0 + 2, x1 - 2, y1 - 2, pb.c(bg_ramp, bg_idx))
    cv.hline(x0 + 2, x1 - 2, y0 + 2, pb.c(bg_ramp, min(bg_idx + 1, len(pb.ramps[bg_ramp]) - 1)))

    chars = list(text)
    step = 11 if (x1 - x0 - 4) >= len(chars) * 11 else 10
    total_w = len(chars) * step - (step - 9)
    sx = x0 + max(2, (x1 - x0 + 1 - total_w) // 2)
    sy = y0 + max(2, (y1 - y0 + 1 - 10) // 2)
    fg = fg_col if fg_col is not None else pb.c("white", 6)
    sh = pb.c(bg_ramp, 0)
    for idx, ch in enumerate(chars):
        rows = GLYPHS_10[ch]
        gx = sx + idx * step
        for dy, row in enumerate(rows):
            for dx, bit in enumerate(row):
                if bit == "1":
                    if gx + dx + 1 <= x1 - 2 and sy + dy + 1 <= y1 - 2:
                        cv.set(gx + dx + 1, sy + dy + 1, sh)
        for dy, row in enumerate(rows):
            for dx, bit in enumerate(row):
                if bit == "1" and gx + dx <= x1 - 2 and sy + dy <= y1 - 2:
                    cv.set(gx + dx, sy + dy, fg)


def draw_ac_unit(cv: Canvas, pb: PaletteBank, x0: int, y0: int, shadow_col: RGBA) -> None:
    """14x10 3/4 commercial single-fan AC condenser unit."""
    cv.rect(x0 + 2, y0 + 2, x0 + 14, y0 + 11, shadow_col)
    cv.frame(x0, y0, x0 + 13, y0 + 9, pb.c("steel", 1))
    cv.hline(x0 + 1, x0 + 12, y0 + 1, pb.c("white", 6))
    cv.rect(x0 + 1, y0 + 2, x0 + 12, y0 + 8, pb.c("coolwhite", 4))
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if dx * dx + dy * dy <= 5:
                cv.set(x0 + 5 + dx, y0 + 5 + dy, pb.c("kuro", 1))
    cv.set(x0 + 5, y0 + 5, pb.c("steel", 5))
    cv.vline(x0 + 9, y0 + 3, y0 + 8, pb.c("steel", 3))
    cv.set(x0 + 11, y0 + 4, pb.c("teal", 4))


def draw_water_tank_blue(cv: Canvas, pb: PaletteBank, x0: int, y0: int, shadow_col: RGBA) -> None:
    """14x13 Korean rooftop blue PE cylindrical water tank with steel stand."""
    cv.rect(x0 + 3, y0 + 8, x0 + 15, y0 + 13, shadow_col)
    # Stand legs
    cv.vline(x0 + 2, y0 + 10, y0 + 12, pb.c("steel", 2))
    cv.vline(x0 + 11, y0 + 10, y0 + 12, pb.c("steel", 2))
    cv.hline(x0 + 1, x0 + 12, y0 + 10, pb.c("steel", 3))
    # Cylinder body
    cv.rect(x0 + 1, y0 + 2, x0 + 12, y0 + 9, pb.c("blue", 3))
    cv.vline(x0 + 1, y0 + 2, y0 + 9, pb.c("blue", 1))
    cv.vline(x0 + 12, y0 + 2, y0 + 9, pb.c("blue", 1))
    cv.vline(x0 + 3, y0 + 2, y0 + 9, pb.c("blue", 4))
    cv.vline(x0 + 4, y0 + 2, y0 + 9, pb.c("blue", 5))
    cv.vline(x0 + 10, y0 + 2, y0 + 9, pb.c("blue", 2))
    # Rib bands & top cap
    cv.hline(x0 + 2, x0 + 11, y0 + 5, pb.c("blue", 2))
    cv.hline(x0 + 2, x0 + 11, y0 + 7, pb.c("blue", 2))
    cv.hline(x0 + 2, x0 + 11, y0 + 1, pb.c("blue", 4))
    cv.hline(x0 + 4, x0 + 9, y0, pb.c("blue", 5))


def draw_roof_slab(
    cv: Canvas,
    pb: PaletteBank,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    slab_ramp: str = "kawara",
    slab_idx: int = 3,
    parapet_ramp: str = "coolwhite",
) -> RGBA:
    """Draw 3/4 parapet roof slab with inner coping shadow and drop-shadow return."""
    # Right-side 3/4 building shadow drop
    cv.rect(x1 + 1, y0 + 3, min(cv.w - 1, x1 + 3), cv.h - 2, pb.c("kuro", 1))
    # Parapet outer frame
    cv.frame(x0, y0, x1, y1, pb.c("kuro", 0))
    cv.hline(x0 + 1, x1 - 1, y0 + 1, pb.c("white", 6) if parapet_ramp == "coolwhite" else pb.c(parapet_ramp, 5))
    cv.vline(x0 + 1, y0 + 1, y1 - 1, pb.c(parapet_ramp, 4))
    cv.vline(x1 - 1, y0 + 1, y1 - 1, pb.c(parapet_ramp, 2))
    # Inner roof surface
    for y in range(y0 + 2, y1 - 2):
        for x in range(x0 + 2, x1 - 2):
            n = h2(x // 2, y // 2, 23)
            di = 0 if n < 68 else (1 if n < 86 else -1)
            if (x - x0) % 16 == 0 or (y - y0) % 10 == 0:
                di = -1
            cv.set(x, y, pb.c(slab_ramp, slab_idx + di))
    # Top/left inner parapet shadow
    cv.hline(x0 + 2, x1 - 2, y0 + 2, pb.c(slab_ramp, max(0, slab_idx - 2)))
    cv.vline(x0 + 2, y0 + 2, y1 - 3, pb.c(slab_ramp, max(0, slab_idx - 2)))
    # South parapet coping ledge
    cv.hline(x0 + 1, x1 - 1, y1 - 2, pb.c("white", 6) if parapet_ramp == "coolwhite" else pb.c(parapet_ramp, 5))
    cv.hline(x0 + 1, x1 - 1, y1 - 1, pb.c(parapet_ramp, 3))
    cv.hline(x0, x1, y1, pb.c("kuro", 0))
    return pb.c(slab_ramp, max(0, slab_idx - 2))


def draw_cool_window(cv: Canvas, pb: PaletteBank, x0: int, y0: int, x1: int, y1: int, lit_teal: bool = False) -> None:
    """3/4 mullion window with cool daylight sky reflection (zero warm yellow interior)."""
    cv.frame(x0, y0, x1, y1, pb.c("kuro", 1))
    cv.hline(x0, x1, y1 + 1, pb.c("coolwhite", 5))
    mid_x = (x0 + x1) // 2
    for y in range(y0 + 1, y1):
        for x in range(x0 + 1, x1):
            if x == mid_x:
                col = pb.c("steel", 4)
            elif (x - x0 + y - y0) in (3, 4):
                col = pb.c("glass", 6)
            elif y < (y0 + y1) // 2:
                col = pb.c("glass", 3) if not lit_teal else pb.c("teal", 3)
            else:
                col = pb.c("glass", 2) if not lit_teal else pb.c("glass", 4)
            cv.set(x, y, col)


def color_temp_stats(im: Image.Image) -> tuple[float, float]:
    op = [(r, g, b) for r, g, b, a in im.convert("RGBA").getdata() if a > 0]
    assert op, "Empty sprite"
    n = len(op)
    bias = sum(((r + g) * 0.5 - b) for r, g, b in op) / n
    wy = 0
    for r, g, b in op:
        h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
        if 28.0 <= h * 360.0 <= 62.0 and s >= 0.14 and v >= 0.35:
            wy += 1
    return bias, wy * 100.0 / n


def save_and_verify(
    im: Image.Image,
    filename: str,
    urban_class: str | None = None,
    terrain_low_contrast: bool = False,
    max_bias: float = 0.0,
) -> SpriteReport:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)
    dest = OUT_DIR / filename
    fd, tmp_str = tempfile.mkstemp(prefix=".tmp_", suffix=".png", dir=str(OUT_DIR))
    os.close(fd)
    tmp_path = Path(tmp_str)
    try:
        im.save(tmp_path, format="PNG")
        rep = verify_sprite(
            tmp_path,
            pal,
            forbid_pure_black=True,
            urban_class=urban_class,
            max_oklab_dl=20.0 if terrain_low_contrast else None,
            max_adj_dl=3.2 if terrain_low_contrast else None,
        )
        if not rep.ok:
            raise AssertionError(f"{filename} FAILED verify_sprite: {rep.errors}")
        bias, wy_pct = color_temp_stats(im)
        if bias > max_bias or wy_pct > 3.0:
            raise AssertionError(
                f"{filename} FAILED cool-palette guard: bias={bias:+.2f} (max {max_bias:+.1f}), warmY={wy_pct:.2f}%"
            )
        tmp_path.replace(dest)
        print(
            f"[PASS] {filename:32s} {rep.width:3d}x{rep.height:<3d} "
            f"colors={rep.unique_colors:2d} pv={rep.palette_violations} av={rep.alpha_violations} "
            f"bias={bias:+6.2f} warmY={wy_pct:4.1f}%"
        )
        return rep
    finally:
        if tmp_path.exists():
            tmp_path.unlink()
