#!/usr/bin/env python3
"""Shared deterministic pixel-art helpers & strict verifier for Wizarding v4 Indoor Architecture."""
from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "wizarding-ogv2-v4" / "indoor_arch"

sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))
from objectgen_v2.palette import SpriteReport, load_palette, verify_sprite  # noqa: E402

RGBA = tuple[int, int, int, int]
RGB = tuple[int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[RGBA]] = {}
    for k, cols in raw.items():
        out[k] = [(int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16), 255) for c in cols]
    return out


RAMPS: dict[str, list[RGBA]] = load_ramps()
ALLOWED_RGB: set[RGB] = load_palette(PALETTE_PATH)


def R(ramp: str, idx: int) -> RGBA:
    c = RAMPS[ramp][idx]
    if c[:3] not in ALLOWED_RGB or c[:3] == (0, 0, 0):
        raise ValueError(f"Invalid palette lookup {ramp}[{idx}] -> {c}")
    return c


def hx(hex_str: str) -> RGBA:
    s = hex_str.strip().lower()
    if len(s) != 7 or not s.startswith("#"):
        raise ValueError(f"Bad hex {hex_str!r}")
    rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
    if rgb not in ALLOWED_RGB or rgb == (0, 0, 0):
        raise ValueError(f"Off-palette or pure-black hex {hex_str!r}")
    return (rgb[0], rgb[1], rgb[2], 255)


def hash2d(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer hash in [0, 65535] for subtle architectural grain."""
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((v ^ (v >> 16)) & 0xFFFF)


class Canvas:
    def __init__(self, w: int, h: int, bg: RGBA = TRANSPARENT) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), bg)
        px = self.im.load()
        if px is None:
            raise RuntimeError("Failed to access PIL pixels")
        self.px = px

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def set_wrap_x(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= y < self.h:
            self.px[x % self.w, y] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def fill_rect(self, x0: int, y0: int, w: int, h: int, c: RGBA) -> None:
        for y in range(max(0, y0), min(self.h, y0 + h)):
            for x in range(max(0, x0), min(self.w, x0 + w)):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if not (0 <= y < self.h):
            return
        lo, hi = (x0, x1) if x0 <= x1 else (x1, x0)
        for x in range(max(0, lo), min(self.w - 1, hi) + 1):
            self.px[x, y] = c

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if not (0 <= x < self.w):
            return
        lo, hi = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, lo), min(self.h - 1, hi) + 1):
            self.px[x, y] = c

    def stroke_rect(self, x0: int, y0: int, w: int, h: int, c: RGBA) -> None:
        self.hline(x0, x0 + w - 1, y0, c)
        self.hline(x0, x0 + w - 1, y0 + h - 1, c)
        self.vline(x0, y0, y0 + h - 1, c)
        self.vline(x0 + w - 1, y0, y0 + h - 1, c)


def save_png(im: Image.Image, filename: str) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    target = OUT_DIR / filename
    fd, tmp_name = tempfile.mkstemp(prefix=".tmp_", suffix=".png", dir=str(OUT_DIR))
    os.close(fd)
    tmp_path = Path(tmp_name)
    try:
        im.save(tmp_path, format="PNG")
        os.replace(tmp_path, target)
    finally:
        if tmp_path.exists():
            tmp_path.unlink()
    return target


def render_contact_sheet(specs: list[tuple[str, tuple[int, int], str]]) -> Path:
    """Render a 2x contact sheet `_sheet.png` showing all 20 pieces + tiled previews."""
    scale = 2
    cols = 4
    cell_w = 152
    cell_h = 132
    rows = (len(specs) + cols - 1) // cols
    sheet_w = cols * cell_w + 16
    sheet_h = rows * cell_h + 16

    bg_dark = (22, 20, 34, 255)
    card_bg = (30, 28, 44, 255)
    chk_a = (38, 35, 54, 255)
    chk_b = (48, 45, 68, 255)
    border_c = (72, 74, 88, 255)
    text_c = (230, 226, 208, 255)
    sub_c = (160, 155, 161, 255)

    sheet = Image.new("RGBA", (sheet_w, sheet_h), bg_dark)
    draw = ImageDraw.Draw(sheet)

    for idx, (fname, _sz, group) in enumerate(specs):
        col = idx % cols
        row = idx // cols
        ox = 8 + col * cell_w
        oy = 8 + row * cell_h
        draw.rectangle([ox, oy, ox + cell_w - 6, oy + cell_h - 6], fill=card_bg, outline=border_c)

        sp = Image.open(OUT_DIR / fname).convert("RGBA")
        # For 48x32 walls, show 1.5x tiled width (64x32 -> 128x64 at 2x) so horizontal wrap seam is visible!
        if group == "wall":
            preview_1x = Image.new("RGBA", (64, 32))
            preview_1x.paste(sp, (0, 0))
            preview_1x.paste(sp.crop((0, 0, 16, 32)), (48, 0))
        else:
            preview_1x = sp

        up = preview_1x.resize((preview_1x.width * scale, preview_1x.height * scale), Image.Resampling.NEAREST)
        px_x = ox + (cell_w - 6 - up.width) // 2
        px_y = oy + 8 + (96 - up.height) // 2

        # Checkerboard behind sprite area
        for cy in range(0, up.height, 8):
            for cx in range(0, up.width, 8):
                cc = chk_a if ((cx // 8 + cy // 8) % 2 == 0) else chk_b
                draw.rectangle(
                    [px_x + cx, px_y + cy, min(px_x + up.width - 1, px_x + cx + 7), min(px_y + up.height - 1, px_y + cy + 7)],
                    fill=cc,
                )

        sheet.alpha_composite(up, (px_x, px_y))
        short = fname.replace(".png", "").replace("wz-v4-", "")
        draw.text((ox + 5, oy + cell_h - 24), short[:22], fill=text_c)
        draw.text((ox + 5, oy + cell_h - 14), f"{sp.width}x{sp.height} [{group}]", fill=sub_c)

    out_path = save_png(sheet, "_sheet.png")
    return out_path
