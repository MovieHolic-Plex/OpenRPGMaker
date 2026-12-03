#!/usr/bin/env python3
"""
object-gen-v2 Gold Standard Worker F14 — Sky-Island Indoor Cottage, Hangar & Sanctum Props D
Produces ONLY these 6 strict 3/4 top-down pixel-art sprites locked 100% to
harness/object-gen-v2/palettes/sky-island.json (pv=0, av=0, #000000=0, zero text):

  1. si-f18-in-wall-cloud-cottage.png      (64x48, 4x3, structure) — Cozy Sky-Cottage Half-Timbered Wall (mod-64 seamless, 100% opaque)
  2. si-f18-in-silk-weaver-loom.png        (48x48, 3x3, furniture) — Cloud-Silk Timber Weaving Loom
  3. si-f18-in-aether-hearth-stove.png     (48x64, 3x4, furniture) — White-Stone & Cast-Bronze Sky-Cottage Hearth Stove
  4. si-f18-in-skyfarer-wardrobe.png       (48x64, 3x4, furniture) — Carved Sky-Cedar & Brass-Trimmed Double Wardrobe
  5. si-f18-in-parchment-drafting-desk.png (64x48, 4x3, furniture) — Airship Engineer's Tilted 3/4 Drafting Table & Stool
  6. si-f18-in-hanging-aether-chandelier.png (48x48, 3x3, furniture, hang=true) — Ornate Wrought-Bronze Ring Chandelier
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import tempfile
from pathlib import Path
from PIL import Image


RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(hex_code: str) -> RGBA:
    s = hex_code.strip().lstrip("#")
    r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
    if (r, g, b) == (0, 0, 0):
        raise ValueError("Pure black #000000 is strictly forbidden!")
    return (r, g, b, 255)


def load_sky_ramps(palette_path: Path) -> tuple[dict[str, list[RGBA]], set[tuple[int, int, int]]]:
    raw = json.loads(palette_path.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    allowed_rgb: set[tuple[int, int, int]] = set()
    for name, colors in raw["ramps"].items():
        rgba_list = [hex_to_rgba(c) for c in colors]
        ramps[name] = rgba_list
        for r, g, b, _ in rgba_list:
            allowed_rgb.add((r, g, b))

    # Semantic aliases mapped 100% to exact locked sky-island.json colors:
    ramps["brass"] = [
        ramps["cha"][1],
        ramps["orange"][1],
        ramps["orange"][2],
        ramps["orange"][3],
        ramps["orange"][4],
        ramps["orange"][5],
        ramps["yellow"][5],
    ]
    ramps["gold"] = [
        ramps["yellow"][0],
        ramps["yellow"][1],
        ramps["yellow"][2],
        ramps["yellow"][3],
        ramps["orange"][4],
        ramps["yellow"][4],
        ramps["yellow"][5],
    ]
    ramps["copper"] = [
        ramps["brick"][1],
        ramps["brick"][2],
        ramps["brick"][3],
        ramps["brick"][4],
        ramps["brick"][5],
        ramps["brick"][6],
        ramps["orange"][5],
    ]
    ramps["teak"] = [
        ramps["darkwood"][0],
        ramps["cha"][1],
        ramps["cha"][2],
        ramps["cha"][3],
        ramps["cha"][4],
        ramps["cha"][5],
        ramps["cha"][6],
        ramps["cha"][7],
    ]
    ramps["aether"] = [
        ramps["teal"][0],
        ramps["teal"][1],
        ramps["teal"][2],
        ramps["teal"][3],
        ramps["foliage"][5],
        ramps["teal"][5],
        ramps["white"][6],
    ]
    return ramps, allowed_rgb


class PixelCanvas:
    """Integer-coordinate RGBA pixel buffer locked strictly to sky-island.json tuples."""

    def __init__(
        self,
        width: int,
        height: int,
        ramps: dict[str, list[RGBA]],
        allowed_rgb: set[tuple[int, int, int]],
    ) -> None:
        self.w = width
        self.h = height
        self.R = ramps
        self.allowed_rgb = allowed_rgb
        self.buf: list[list[RGBA]] = [
            [TRANSPARENT for _ in range(width)] for _ in range(height)
        ]

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.R[ramp]
        clamped = max(0, min(len(arr) - 1, idx))
        return arr[clamped]

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def pget(self, x: int, y: int) -> RGBA:
        if self.in_bounds(x, y):
            return self.buf[y][x]
        return TRANSPARENT

    def pset(self, x: int, y: int, col: RGBA) -> None:
        if self.in_bounds(x, y):
            self.buf[y][x] = col

    def pset_w(self, x: int, y: int, col: RGBA) -> None:
        """Horizontal mod-W wrap-around pixel setter for seamless indoor walls."""
        if 0 <= y < self.h:
            self.buf[y][x % self.w] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if not (0 <= y < self.h):
            return
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        for x in range(max(0, xa), min(self.w - 1, xb) + 1):
            self.buf[y][x] = col

    def hline_w(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if not (0 <= y < self.h):
            return
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        for x in range(xa, xb + 1):
            self.buf[y][x % self.w] = col

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if not (0 <= x < self.w):
            return
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            self.buf[y][x] = col

    def vline_w(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        xw = x % self.w
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            self.buf[y][xw] = col

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        cx, cy = x0, y0
        while True:
            self.pset(cx, cy, col)
            if cx == x1 and cy == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                cx += sx
            if e2 <= dx:
                err += dx
                cy += sy

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            row = self.buf[y]
            for x in range(max(0, xa), min(self.w - 1, xb) + 1):
                row[x] = col

    def rect_w(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            row = self.buf[y]
            for x in range(xa, xb + 1):
                row[x % self.w] = col

    def rect_outline(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def bevel_box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill_col: RGBA,
        top_col: RGBA,
        left_col: RGBA,
        right_col: RGBA,
        bot_col: RGBA,
    ) -> None:
        self.rect(x0, y0, x1, y1, fill_col)
        self.hline(x0, x1 - 1, y0, top_col)
        self.vline(x0, y0, y1 - 1, left_col)
        self.vline(x1, y0 + 1, y1, right_col)
        self.hline(x0 + 1, x1, y1, bot_col)

    def bevel_box_w(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill_col: RGBA,
        top_col: RGBA,
        left_col: RGBA,
        right_col: RGBA,
        bot_col: RGBA,
    ) -> None:
        self.rect_w(x0, y0, x1, y1, fill_col)
        self.hline_w(x0, x1 - 1, y0, top_col)
        self.vline_w(x0, y0, y1 - 1, left_col)
        self.vline_w(x1, y0 + 1, y1, right_col)
        self.hline_w(x0 + 1, x1, y1, bot_col)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            dy = (y - cy) / max(0.001, ry)
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.001, rx)
                if dx * dx + dy * dy <= 1.0:
                    self.buf[y][x] = col

    def draw_glyph_map(
        self, ox: int, oy: int, rows: list[str], legend: dict[str, RGBA], wrap_x: bool = False
    ) -> None:
        for dy, line_str in enumerate(rows):
            y = oy + dy
            if not (0 <= y < self.h):
                continue
            for dx, ch in enumerate(line_str):
                if ch == "." or ch == " ":
                    continue
                col = legend.get(ch)
                if col is not None:
                    if wrap_x:
                        self.pset_w(ox + dx, y, col)
                    else:
                        self.pset(ox + dx, y, col)

    def assert_locked_invariants(self, require_opaque: bool = False) -> None:
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.buf[y][x]
                if a == 0:
                    if require_opaque:
                        raise AssertionError(f"Opaque wall violation (transparent pixel) at ({x},{y})")
                    continue
                if a != 255:
                    raise AssertionError(f"Alpha violation at ({x},{y}): a={a}")
                if (r, g, b) == (0, 0, 0):
                    raise AssertionError(f"Pure black violation at ({x},{y})")
                if (r, g, b) not in self.allowed_rgb:
                    raise AssertionError(f"Palette violation at ({x},{y}): {(r, g, b)}")

    def to_image(self, require_opaque: bool = False) -> Image.Image:
        self.assert_locked_invariants(require_opaque=require_opaque)
        img = Image.new("RGBA", (self.w, self.h))
        flat: list[RGBA] = [px for row in self.buf for px in row]
        img.putdata(flat)
        return img

    def save(self, out_path: Path, also_x4: bool = False, require_opaque: bool = False) -> None:
        img = self.to_image(require_opaque=require_opaque)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(out_path, format="PNG")
        if also_x4:
            x4 = img.resize((self.w * 4, self.h * 4), resample=Image.Resampling.NEAREST)
            x4_path = out_path.with_name(out_path.stem + "-x4.png")
            x4.save(x4_path, format="PNG")


# =============================================================================
# 1. si-f18-in-wall-cloud-cottage.png (64x48, 4x3 — Cozy Sky-Cottage Wall)
#    Horizontally seamless mod 64 & 100% opaque structure wall:
#    - y=0..4: 3/4 top sky-cedar timber header beam with pegged scarf joints
#    - Half-timbered vertical master post straddling seam x=61..63, 0..2 + braces
#    - Warm limewash plaster panels + louvered cedar shutters
#    - Sunny paned cottage window (x=19..44, y=8..27) with azure sky & cumulus cloud
#    - Projecting 3/4 cedar sill with terracotta flowerbox & sky-blossoms
#    - y=31..47: Projecting cedar chair-rail & vertical tongue-and-groove wainscoting
# =============================================================================
def build_wall_cloud_cottage(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 1A. 3/4 Top Sky-Cedar Timber Header Plate (y=0..6, mod-64 seamless) ---
    cv.hline_w(0, 63, 0, c("darkwood", 1))
    cv.hline_w(0, 63, 1, c("cedar", 4))
    cv.hline_w(0, 63, 2, c("cedar", 5))
    cv.hline_w(0, 63, 3, c("cedar", 6))
    cv.hline_w(0, 63, 4, c("teak", 6))
    cv.hline_w(0, 63, 5, c("teak", 3))
    cv.hline_w(0, 63, 6, c("darkwood", 2))

    # Woodgrain streaks & 16px-periodic pegged mortise joints along 3/4 top beam
    for k in range(4):
        bx = k * 16
        cv.vline_w(bx, 1, 4, c("teak", 2))
        cv.vline_w(bx + 1, 1, 4, c("cedar", 6))
        cv.pset_w(bx + 2, 2, c("brass", 5))
        cv.pset_w(bx + 14, 2, c("brass", 5))
        cv.hline_w(bx + 5, bx + 9, 2, c("cedar", 4))
        cv.hline_w(bx + 7, bx + 12, 3, c("white", 5))
        # Carved wooden corbel dentils under header beam
        cv.rect_w(bx + 6, 5, bx + 9, 6, c("teak", 4))
        cv.pset_w(bx + 6, 5, c("teak", 6))
        cv.pset_w(bx + 9, 6, c("darkwood", 1))

    # Master post cap projecting onto 3/4 top timber header straddling x=61..63, 0..2
    for sx in (61, 62, 63, 0, 1, 2):
        cv.pset_w(sx, 0, c("darkwood", 0))
        cv.pset_w(sx, 1, c("teak", 5))
        cv.pset_w(sx, 2, c("teak", 6))
        cv.pset_w(sx, 3, c("teak", 7))
        cv.pset_w(sx, 4, c("brass", 5))
        cv.pset_w(sx, 5, c("teak", 4))
        cv.pset_w(sx, 6, c("darkwood", 1))
    cv.pset_w(61, 4, c("brass", 3))
    cv.pset_w(2, 4, c("brass", 2))

    # --- 1B. Cozy Whitewash Lime-Plaster Upper Wall Field (y=7..30, mod-64 seamless) ---
    plaster_rows = [
        "6656666566665666",
        "6556665566655666",
        "6666566666566656",
        "5666556665666556",
        "6656666566666566",
        "5566656655665665",
    ]
    plaster_map = {
        "5": c("cream", 5),
        "6": c("cream", 6),
    }
    for py in range(7, 31, 6):
        for kx in range(0, 64, 16):
            cv.draw_glyph_map(kx, py, plaster_rows, plaster_map, wrap_x=True)

    # Top shadow cast by header beam onto plaster
    cv.hline_w(0, 63, 7, c("cream", 3))
    cv.hline_w(0, 63, 8, c("cream", 4))

    # --- 1C. Half-Timbered Sky-Cedar Posts, Mid-Girt & Diagonal Braces ---
    # Horizontal mid-wall timber girt across plaster (y=19..21)
    cv.hline_w(0, 63, 19, c("teak", 5))
    cv.hline_w(0, 63, 20, c("teak", 4))
    cv.hline_w(0, 63, 21, c("darkwood", 2))
    cv.hline_w(0, 63, 22, c("cream", 4))

    # Master vertical timber post straddling mod-64 seam (x=61..63, 0..2)
    for y in range(7, 31):
        cv.pset_w(61, y, c("darkwood", 2))
        cv.pset_w(62, y, c("teak", 5))
        cv.pset_w(63, y, c("teak", 4))
        cv.pset_w(0, y, c("teak", 4))
        cv.pset_w(1, y, c("teak", 3))
        cv.pset_w(2, y, c("darkwood", 1))
        cv.pset_w(3, y, c("cream", 4))
    # Oak treenail pegs on master post
    for py in (9, 20, 28):
        cv.pset_w(62, py, c("brass", 5))
        cv.pset_w(1, py, c("brass", 4))

    # Curved/diagonal cottage timber knee-braces flanking the seam post
    for i in range(9):
        # Left-to-right brace rising from post (x=3..11, y=16..8)
        lx = 3 + i
        ly = 16 - i
        cv.pset_w(lx, ly - 1, c("teak", 5))
        cv.pset_w(lx, ly, c("teak", 4))
        cv.pset_w(lx, ly + 1, c("darkwood", 2))
        # Right-to-left brace rising toward post (x=60..52, y=16..8)
        rx = 60 - i
        ry = 16 - i
        cv.pset_w(rx, ry - 1, c("teak", 5))
        cv.pset_w(rx, ry, c("teak", 3))
        cv.pset_w(rx, ry + 1, c("darkwood", 1))

    # Cozy brass cottage herb/lantern wall hooks on plaster panels (x=8 & x=55)
    for hx, flip in ((9, -1), (54, 1)):
        cv.rect_w(hx - 1, 23, hx + 1, 25, c("brass", 3))
        cv.pset_w(hx - 1, 23, c("brass", 5))
        # Tiny dried sky-lavender / golden wheat bundle hanging on wall hook
        cv.pset_w(hx, 25, c("gold", 5))
        cv.vline_w(hx - 1, 26, 28, c("foliage", 4))
        cv.vline_w(hx + 1, 26, 28, c("foliage", 3))
        cv.pset_w(hx - 1, 29, c("pink", 4) if flip < 0 else c("aether", 5))
        cv.pset_w(hx, 29, c("pink", 5) if flip < 0 else c("white", 6))
        cv.pset_w(hx + 1, 28, c("pink", 3) if flip < 0 else c("aether", 4))

    # --- 1D. Louvered Cedar Shutters + Sunny Cottage Sky Window (x=13..50, y=8..30) ---
    # Left & Right open louvered wooden shutters (x=13..17 and x=46..50, y=9..26)
    for sx0, sx1 in ((13, 17), (46, 50)):
        cv.bevel_box(
            sx0, 9, sx1, 26,
            c("cedar", 3), c("cedar", 5), c("cedar", 4), c("darkwood", 2), c("darkwood", 1)
        )
        for sy in range(11, 25, 2):
            cv.hline(sx0 + 1, sx1 - 1, sy, c("cedar", 5))
            cv.hline(sx0 + 1, sx1 - 1, sy + 1, c("wood", 2))
        # Wrought-bronze strap hinges
        for hy in (12, 23):
            cv.hline(sx0, sx1, hy, c("kuro", 2))
            cv.pset((sx0 + sx1) // 2, hy, c("brass", 5))

    # Heavy sky-cedar outer window casing & lintel (x=18..45, y=8..27)
    cv.bevel_box(
        18, 8, 45, 9,
        c("teak", 5), c("teak", 6), c("teak", 6), c("darkwood", 2), c("darkwood", 2)
    )
    cv.bevel_box(
        19, 10, 44, 26,
        c("darkwood", 1), c("teak", 4), c("teak", 4), c("darkwood", 1), c("darkwood", 0)
    )

    # Sunny Sky-Island Cloudscape View inside window glass (x=21..42, y=11..25)
    sky_rows = [
        "bbBBBBBBBBBBBBBBBBBBBB",
        "bBBBBBBccccBBBBBBBBBBB",
        "BBBBBBcWWWWccBBBBcBBBB",
        "ggggggWWWWWWWcccWWWggg",
        "gggggWWWWWWWWWWWWWWWgg",
        "GGGGccWWWWWWWWWWWWWcGG",
        "GGGGccccWWWWWWccccGGGG",
        "CCCCCCCCccccccccCCCCCC",
        "CCCCCCWWWWWWWWWWCCCCCC",
        "CCCCcWWWWWWWWWWWWccCCC",
        "WWWWWWWWWWWWWWWWWWWWWW",
        "WWWWddWWWWWWWWWWdddWWW",
        "ddddddddWWWWWWdddddddd",
        "ccccccccddddddddcccccc",
        "bbbbbbbbccccccccbbbbbb",
    ]
    sky_legend = {
        "b": c("blue", 3),
        "B": c("blue", 4),
        "g": c("blue", 5),
        "G": c("glass", 5),
        "C": c("glass", 6),
        "c": c("coolwhite", 4),
        "d": c("coolwhite", 5),
        "W": c("white", 6),
    }
    cv.draw_glyph_map(21, 11, sky_rows, sky_legend)

    # Diagonal window-pane sunlight glints
    for gx, gy in ((22, 13), (23, 12), (34, 13), (35, 12), (23, 21), (24, 20)):
        cv.pset(gx, gy, c("white", 6))

    # Crisp wooden cottage window mullions (center vertical + mid horizontal muntin bars)
    cv.vline(20, 10, 26, c("teak", 5))
    cv.vline(43, 10, 26, c("teak", 3))
    cv.vline(31, 11, 25, c("teak", 5))
    cv.vline(32, 11, 25, c("darkwood", 2))
    cv.hline(21, 42, 18, c("teak", 5))
    cv.hline(21, 42, 19, c("darkwood", 2))

    # Projecting 3/4 Cedar Window Sill + Terracotta Flowerbox & Sunny Blossoms (y=26..30)
    cv.bevel_box(
        17, 27, 46, 29,
        c("teak", 5), c("teak", 7), c("teak", 6), c("darkwood", 2), c("darkwood", 1)
    )
    cv.hline(18, 45, 30, c("cream", 3))

    # Terracotta flowerbox with lush green leaves & coral/gold/cyan cottage blooms (x=22..41, y=22..27)
    flowerbox_rows = [
        "..fYp.gGGg.aWa.gGGg...",
        ".pYYpfGGGGfaWWafGGGGp.",
        "gGGGGGGGGGGGGGGGGGGGGg",
        ".tTTTTTTTTTTTTTTTTTTc.",
        "..ttttttttttttttttcc..",
    ]
    fb_legend = {
        "g": c("foliage", 3),
        "G": c("foliage", 5),
        "f": c("green", 4),
        "p": c("pink", 4),
        "Y": c("gold", 6),
        "a": c("aether", 5),
        "W": c("white", 6),
        "t": c("copper", 3),
        "T": c("copper", 5),
        "c": c("copper", 1),
    }
    cv.draw_glyph_map(21, 23, flowerbox_rows, fb_legend)

    # --- 1E. Projecting 3/4 Cedar Chair-Rail & Tongue-and-Groove Wainscoting (y=31..47) ---
    # 3/4 Dado chair-rail ledge (y=31..33, mod-64 seamless)
    cv.hline_w(0, 63, 31, c("teak", 7))
    cv.hline_w(0, 63, 32, c("teak", 5))
    cv.hline_w(0, 63, 33, c("darkwood", 1))

    # Vertical tongue-and-groove sky-cedar wainscoting (y=34..44, 4px board pitch -> 16 boards)
    for bx in range(0, 64, 4):
        tone_hi = c("cedar", 5) if (bx // 4) % 2 == 0 else c("floorwood", 4)
        tone_mid = c("cedar", 4) if (bx // 4) % 2 == 0 else c("floorwood", 3)
        tone_sh = c("cedar", 2) if (bx // 4) % 2 == 0 else c("floorwood", 2)
        cv.vline_w(bx, 34, 44, tone_hi)
        cv.vline_w(bx + 1, 34, 44, tone_mid)
        cv.vline_w(bx + 2, 34, 44, tone_sh)
        cv.vline_w(bx + 3, 34, 44, c("wood", 1))
        # Subtle woodgrain knots & warm base bevel
        cv.pset_w(bx + 1, 34, c("cedar", 3))
        if (bx // 4) % 3 == 1:
            cv.pset_w(bx + 1, 39, tone_sh)
        cv.pset_w(bx, 44, tone_mid)

    # Recessed framed wainscot trim bands (y=35 & y=43) for cottage carpentry richness
    cv.hline_w(0, 63, 34, c("wood", 2))
    for k in range(4):
        px0 = k * 16 + 2
        px1 = k * 16 + 13
        cv.hline_w(px0, px1, 36, c("darkwood", 2))
        cv.hline_w(px0, px1, 42, c("cedar", 6))

    # Solid Sky-Stone & Dark-Cedar Baseboard Plinth (y=45..47, 100% opaque mod-64)
    cv.hline_w(0, 63, 45, c("teak", 5))
    cv.hline_w(0, 63, 46, c("teak", 3))
    cv.hline_w(0, 63, 47, c("darkwood", 1))
    for k in range(4):
        cv.pset_w(k * 16 + 8, 46, c("teak", 2))

    return cv


# =============================================================================
# 2. si-f18-in-silk-weaver-loom.png (48x48, 3x3 — Cloud-Silk Timber Weaving Loom)
#    Strict 3/4 artisan floor loom:
#    - Heavy mortised sky-cedar & teak 4-post trestle frame with top castle beam
#    - Expansive 3/4 inclined warp bed (y=12..32) threaded with shimmering
#      celeste/cyan/white warp threads + twin suspended heddle harnesses
#    - Woven celeste-and-gold cloud-silk cloth wrapping down onto lower cloth roll
#    - Polished hardwood boat shuttle with cyan bobbin + 4 lower foot treadles
# =============================================================================
def build_silk_weaver_loom(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(48, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 2A. Grounded 2-Step Contact Shadow (y=41..46) ---
    cv.ellipse_fill(23.5, 44.0, 20.5, 2.6, c("stone", 1))
    cv.rect(6, 42, 41, 45, c("stone", 1))
    cv.rect(8, 43, 39, 44, c("asphalt", 0))

    # --- 2B. Rear Trestle Uprights, Back Warp Beam & Raw Cloud-Silk Roll (y=5..39) ---
    # Rear left & rear right vertical timber posts (x=8..11 and x=36..39, y=6..39)
    for px0 in (8, 36):
        cv.bevel_box(
            px0, 6, px0 + 3, 39,
            c("teak", 3), c("teak", 5), c("teak", 4), c("darkwood", 1), c("darkwood", 0)
        )
        cv.vline(px0 + 1, 7, 38, c("teak", 4))

    # Rear lower stretcher rail (x=11..36, y=35..37)
    cv.bevel_box(
        11, 35, 36, 37,
        c("teak", 2), c("teak", 4), c("teak", 3), c("darkwood", 1), c("darkwood", 0)
    )

    # Rear cylindrical Warp Beam loaded with luminous pearl/celeste raw cloud-silk (x=10..37, y=10..15)
    cv.bevel_box(
        10, 10, 37, 15,
        c("coolwhite", 5), c("white", 6), c("white", 6), c("coolwhite", 2), c("coolwhite", 1)
    )
    for x in range(11, 37):
        if x % 2 == 0:
            cv.pset(x, 11, c("white", 6))
            cv.pset(x, 13, c("glass", 6))
            cv.pset(x, 14, c("coolwhite", 3))
        else:
            cv.pset(x, 12, c("aether", 5))
    # Wooden warp-beam flanges on left & right ends
    for fx in (10, 11, 36, 37):
        cv.vline(fx, 9, 16, c("brass", 4) if fx in (10, 36) else c("brass", 2))
        cv.pset(fx, 9, c("gold", 6))

    # --- 2C. Broad 3/4 Horizontal/Inclined Warp Thread Plane & Woven Cloth (y=13..32) ---
    # Side frame rails sloping slightly forward in 3/4 view (x=6..9 and x=38..41, y=14..33)
    cv.bevel_box(
        6, 14, 9, 33,
        c("teak", 4), c("teak", 6), c("teak", 5), c("darkwood", 2), c("darkwood", 1)
    )
    cv.bevel_box(
        38, 14, 41, 33,
        c("teak", 4), c("teak", 6), c("teak", 5), c("darkwood", 1), c("darkwood", 0)
    )

    # Dark interior loom cavity beneath the taut warp threads so shimmering silk pops!
    cv.rect(10, 15, 37, 31, c("kuro", 1))

    # Taut Shimmering Celeste/White Warp Threads (x=11..36, y=13..24)
    for x in range(11, 37):
        lane = x % 4
        for y in range(13, 25):
            if lane == 0:
                col = c("white", 6) if (x + y) % 3 != 0 else c("coolwhite", 5)
            elif lane == 1:
                col = c("glass", 6) if y % 2 == 0 else c("aether", 5)
            elif lane == 2:
                col = c("coolwhite", 4) if y % 2 == 0 else c("white", 5)
            else:
                col = c("glass", 4)
            cv.pset(x, y, col)

    # Twin Suspended Heddle Harnesses & Overhead Castle Beam (3/4 Top Structure y=3..20)
    # Overhead Castle Top Beam (x=6..41, y=3..8 — crisp 3/4 top wood thickness!)
    cv.bevel_box(
        6, 3, 41, 7,
        c("teak", 5), c("teak", 7), c("teak", 6), c("darkwood", 2), c("darkwood", 1)
    )
    cv.hline(7, 40, 4, c("cedar", 6))
    cv.hline(7, 40, 5, c("teak", 5))
    cv.hline(6, 41, 8, c("darkwood", 1))
    # Carved finial caps & brass pulley wheels along castle beam
    for px in (7, 39):
        cv.rect(px, 2, px + 1, 3, c("gold", 5))
        cv.pset(px, 2, c("white", 6))
    for pulley_x in (15, 32):
        cv.rect(pulley_x - 1, 6, pulley_x + 1, 9, c("brass", 4))
        cv.pset(pulley_x, 6, c("gold", 6))
        cv.vline(pulley_x, 9, 16, c("straw", 5))

    # Heddle frame bars & fine reed teeth crossing the warp sheet (y=16..18 and beater at y=21..23)
    cv.hline(10, 37, 16, c("cedar", 6))
    cv.hline(10, 37, 17, c("teak", 3))
    for x in range(11, 37, 2):
        cv.pset(x, 18, c("brass", 5))

    # Pivoting Timber Reed Beater Bar (x=8..39, y=21..23)
    cv.hline(8, 39, 21, c("teak", 7))
    cv.hline(8, 39, 22, c("teak", 4))
    for x in range(11, 37):
        cv.pset(x, 23, c("steel", 5) if x % 2 == 0 else c("glass", 5))

    # Newly Woven Shimmering Celeste-Silk & Gold Tapestry Band (x=11..36, y=24..31)
    for y in range(24, 32):
        for x in range(11, 37):
            if x in (11, 12, 35, 36):
                # Gold selvedge border along woven cloud-silk
                cv.pset(x, y, c("gold", 5) if (x + y) % 2 == 0 else c("brass", 4))
            elif y in (26, 29):
                # Woven celeste sky-wave brocade motif
                wave = (x + (0 if y == 26 else 2)) % 4
                cv.pset(x, y, c("white", 6) if wave < 2 else c("aether", 5))
            else:
                cv.pset(x, y, c("glass", 6) if (x + y) % 2 == 0 else c("aether", 4))

    # Hardwood Boat Shuttle with Glowing Cyan Silk Bobbin resting on shed (x=18..29, y=24..26)
    shuttle_rows = [
        "..ddDDDDDDdd..",
        ".dDDbWWWWbDDs.",
        "..ssddddddss..",
    ]
    sh_legend = {
        "d": c("teak", 6),
        "D": c("teak", 4),
        "s": c("darkwood", 1),
        "b": c("aether", 5),
        "W": c("white", 6),
    }
    cv.draw_glyph_map(17, 24, shuttle_rows, sh_legend)
    # Trailing celeste weft thread from shuttle to selvedge
    cv.hline(12, 17, 25, c("white", 6))

    # --- 2D. Front Breast Beam, Wound Cloth Roll, Brass Ratchet & Foot Treadles (y=31..45) ---
    # Front 3/4 Breast Beam (x=6..41, y=31..33) over which woven silk waterfalls
    cv.bevel_box(
        6, 31, 41, 33,
        c("teak", 5), c("teak", 7), c("teak", 6), c("darkwood", 2), c("darkwood", 1)
    )
    # Silk waterfall over center of breast beam (x=12..35)
    cv.hline(12, 35, 31, c("white", 6))
    cv.hline(12, 35, 32, c("glass", 6))
    cv.hline(12, 35, 33, c("glass", 4))

    # Front Heavy Trestle Legs (x=5..9 and x=38..42, y=28..44)
    for lx0 in (5, 38):
        cv.bevel_box(
            lx0, 28, lx0 + 4, 44,
            c("teak", 4), c("teak", 6), c("teak", 5), c("darkwood", 1), c("darkwood", 0)
        )
        cv.vline(lx0 + 1, 29, 43, c("teak", 5))
        cv.hline(lx0, lx0 + 4, 43, c("brass", 3))

    # Lower Cylindrical Woven Cloud-Silk Cloth Roll (x=10..37, y=34..39) + Brass Ratchet Wheel
    cv.rect(10, 34, 37, 39, c("glass", 5))
    cv.hline(10, 37, 34, c("white", 6))
    cv.hline(10, 37, 35, c("glass", 6))
    cv.hline(10, 37, 38, c("glass", 3))
    cv.hline(10, 37, 39, c("tile", 2))
    for x in range(12, 36, 3):
        cv.pset(x, 36, c("aether", 5))
        cv.pset(x + 1, 37, c("gold", 5))
    # Brass ratchet gear & pawl on right end of cloth roll (x=36..38, y=34..39)
    cv.rect(36, 34, 38, 39, c("brass", 4))
    cv.vline(37, 34, 39, c("gold", 6))
    cv.pset(38, 35, c("brass", 1))
    cv.pset(38, 37, c("brass", 1))

    # Four Wooden Foot Treadles projecting forward at bottom center (x=14..33, y=39..45)
    for tx in (14, 19, 24, 29):
        cv.bevel_box(
            tx, 39, tx + 3, 44,
            c("cedar", 4), c("cedar", 6), c("cedar", 5), c("darkwood", 2), c("darkwood", 0)
        )
        cv.vline(tx + 1, 38, 39, c("straw", 4))
        cv.pset(tx + 1, 43, c("cedar", 6))

    # Small side spool basket with extra cyan/white/gold silk bobbins (x=1..5, y=36..44)
    basket_rows = [
        ".aWg.",
        "aWWWg",
        "sssss",
        "SsssB",
        "sSSsB",
        ".bbb.",
    ]
    bs_legend = {
        "a": c("aether", 5),
        "W": c("white", 6),
        "g": c("gold", 5),
        "s": c("straw", 3),
        "S": c("straw", 5),
        "B": c("cha", 3),
        "b": c("darkwood", 1),
    }
    cv.draw_glyph_map(1, 38, basket_rows, bs_legend)

    return cv


# =============================================================================
# 3. si-f18-in-aether-hearth-stove.png (48x64, 3x4 — Sky-Cottage Hearth Stove)
#    White-Stone & Cast-Bronze Sky-Cottage Hearth Stove:
#    - Cylindrical riveted cast-bronze flue pipe rising at rear (y=1..20)
#    - Crisp 35%+ 3/4 top white-limestone mantel & inset bronze cooktop (y=18..36)
#    - Simmering burnished copper kettle puffing steam wisps on left burner
#    - Carved white-stone front body + cast-bronze arched firebox grate revealing
#      glowing cyan-amber aether crystal embers + flagstone hearth apron
# =============================================================================
def build_aether_hearth_stove(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(48, 64, ramps, allowed_rgb)
    c = cv.c

    # --- 3A. Ground Contact Shadow & Protruding 3/4 Flagstone Hearth Apron (y=53..62) ---
    cv.ellipse_fill(23.5, 59.5, 22.0, 3.2, c("stone", 0))
    cv.bevel_box(
        3, 53, 44, 60,
        c("coolwhite", 3), c("white", 5), c("coolwhite", 4), c("stone", 2), c("stone", 0)
    )
    cv.hline(4, 43, 54, c("coolwhite", 4))
    cv.hline(4, 43, 58, c("stone", 3))
    cv.hline(4, 43, 59, c("stone", 1))
    # Ashlar flagstone joint lines & warmcyan ember reflection on front apron
    for jx in (12, 23, 35):
        cv.vline(jx, 54, 59, c("stone", 2))
        cv.pset(jx + 1, 54, c("white", 6))
    cv.hline(17, 30, 54, c("aether", 5))
    cv.hline(19, 28, 55, c("orange", 4))

    # --- 3B. Cylindrical Cast-Bronze Flue Pipe & Damper Key (x=21..30, y=1..21) ---
    for y in range(2, 21):
        cv.pset(21, y, c("kuro", 1))
        cv.pset(22, y, c("kuro", 4))
        cv.pset(23, y, c("steel", 5))
        cv.pset(24, y, c("kuro", 4))
        cv.pset(25, y, c("kuro", 3))
        cv.pset(26, y, c("kuro", 2))
        cv.pset(27, y, c("brass", 2))
        cv.pset(28, y, c("kuro", 1))
        cv.pset(29, y, c("kuro", 0))

    # 3/4 Elliptical Brass Collar Bands at top (y=1..3) and mid-flue joint (y=11..12)
    for ry in (2, 11):
        cv.hline(20, 30, ry, c("brass", 5))
        cv.hline(20, 30, ry + 1, c("brass", 2))
        cv.pset(20, ry, c("brass", 3))
        cv.pset(30, ry, c("brass", 1))
        cv.pset(23, ry, c("gold", 6))
    cv.hline(22, 28, 1, c("kuro", 0))
    # Brass rotary damper key handle protruding right (x=30..34, y=9..11)
    cv.hline(30, 33, 10, c("brass", 5))
    cv.rect_outline(33, 9, 35, 11, c("gold", 5))

    # --- 3C. Wide 3/4 Top White-Stone Mantel & Inset Cast-Bronze Range Deck (y=18..36) ---
    # Outer white-stone 3/4 top slab (x=5..42, y=18..35 -> 18px deep top surface!)
    cv.bevel_box(
        5, 18, 42, 35,
        c("white", 4), c("white", 6), c("white", 5), c("coolwhite", 2), c("stone", 2)
    )
    cv.rect(7, 19, 40, 33, c("white", 5))
    # Subtle stone block joints on top perimeter
    for sx in (15, 32):
        cv.vline(sx, 18, 20, c("coolwhite", 3))
        cv.vline(sx, 33, 35, c("coolwhite", 3))
    cv.hline(6, 41, 34, c("white", 6))
    cv.hline(5, 42, 35, c("coolwhite", 2))
    cv.hline(5, 42, 36, c("stone", 1))

    # Inset Cast-Bronze & Dark-Iron Cooktop Plate (x=9..38, y=20..32)
    cv.bevel_box(
        9, 20, 38, 32,
        c("kuro", 2), c("brass", 3), c("brass", 2), c("brass", 5), c("brass", 6)
    )
    cv.rect(10, 21, 37, 31, c("kuro", 1))
    # Flue pipe 3/4 base collar ring seated into rear-center of cooktop (x=20..30, y=19..23)
    cv.ellipse_fill(25.0, 21.0, 5.2, 2.2, c("brass", 3))
    cv.ellipse_fill(25.0, 20.5, 4.2, 1.6, c("kuro", 2))

    # Right-side 3/4 Circular Burner Ring glowing with subtle cyan heat + brass trivet
    cv.ellipse_fill(31.5, 27.0, 4.5, 2.6, c("aether", 4))
    cv.ellipse_fill(31.5, 27.0, 3.4, 1.8, c("kuro", 2))
    cv.pset(30, 27, c("aether", 5))
    cv.pset(33, 27, c("orange", 4))
    # Small brass tea-warmer cup on right burner (x=29..34, y=23..28)
    warmer_rows = [
        ".bWWb.",
        "bCCCCb",
        "bCccCb",
        ".bbbb.",
    ]
    wm_legend = {
        "b": c("brass", 2),
        "C": c("brass", 5),
        "c": c("brass", 3),
        "W": c("white", 6),
    }
    cv.draw_glyph_map(29, 24, warmer_rows, wm_legend)

    # --- 3D. Simmering Burnished Copper Kettle & Steam Wisps on Left Burner (x=9..23, y=8..30) ---
    # Cyan-amber burner ring glow beneath kettle
    cv.ellipse_fill(16.5, 27.5, 5.0, 2.5, c("aether", 5))
    cv.ellipse_fill(16.5, 27.5, 4.0, 1.8, c("copper", 2))

    kettle_rows = [
        "....bbbbbb....",
        "...bB....Bb...",
        "..bB..gg..Bb..",
        "..b..cWWc..b..",
        "ss..cCCCCc....",
        ".sscCCWWCCc...",
        "..cCCCWWCCCd..",
        "..cCCCCCCCCdd.",
        "..dCCCCCCCCdd.",
        "...ddCCCCddd..",
        "....ddddddd...",
    ]
    kt_legend = {
        "b": c("kuro", 1),
        "B": c("brass", 5),
        "g": c("gold", 6),
        "s": c("copper", 5),
        "c": c("copper", 5),
        "C": c("copper", 4),
        "d": c("copper", 2),
        "W": c("orange", 5),
    }
    cv.draw_glyph_map(10, 17, kettle_rows, kt_legend)

    # Curly pearl-white steam puffs rising from kettle spout (x=8..13, y=8..19)
    for sx, sy, col in (
        (10, 19, c("white", 6)),
        (9, 17, c("white", 6)),
        (10, 16, c("coolwhite", 5)),
        (8, 14, c("white", 6)),
        (9, 13, c("coolwhite", 4)),
        (10, 11, c("white", 5)),
        (11, 9, c("coolwhite", 4)),
    ):
        cv.pset(sx, sy, col)

    # --- 3E. Sculpted White-Stone Front Body & Cast-Bronze Firebox (y=37..56) ---
    # Main white-stone stove masonry block (x=6..41, y=37..55)
    cv.bevel_box(
        6, 37, 41, 55,
        c("white", 4), c("coolwhite", 3), c("white", 5), c("coolwhite", 2), c("stone", 1)
    )
    # Stone ashlar courses on left & right piers (x=7..12 and x=35..40)
    for cy in (41, 46, 51):
        cv.hline(6, 12, cy, c("coolwhite", 2))
        cv.hline(6, 12, cy + 1, c("white", 6))
        cv.hline(35, 41, cy, c("coolwhite", 2))
        cv.hline(35, 41, cy + 1, c("white", 5))

    # Arched Cast-Bronze Firebox Frame & Glowing Cyan-Amber Crystal Embers (x=12..35, y=38..54)
    firebox_rows = [
        "....bbbbbbbbbbbbbbbb....",
        "..bbBBBBBBBBBBBBBBBBbb..",
        ".bBBkkkkkkkkkkkkkkkkBBb.",
        "bBBkkkkaaWWWWooookkkkBBb",
        "bBkkkaaWWWWWWooYYookkkBb",
        "bBkkaaaWWaaWWooYYYYookBb",
        "bBkkaWWWWaaWWYYooYYookBb",
        "bBkkWWWWaWWooYYYYooYYkBb",
        "bBkkaWWWWWWooYYRRYYYYkBb",
        "bBkkkaaWWWWooooRRRRookBb",
        "bBBkkkkaaaaooooooookkBBb",
        "bBBBBBBBBBBBBBBBBBBBBBBb",
        "bBkkkkkkkkkkkkkkkkkkkkBb",
        "bBkBBBBBBkGGGGkBBBBBBkBb",
        "bBkkkkkkkkkkkkkkkkkkkkBb",
        ".bbbbbbbbbbbbbbbbbbbbbb.",
    ]
    fbx_legend = {
        "b": c("kuro", 0),
        "B": c("brass", 3),
        "G": c("gold", 6),
        "k": c("kuro", 1),
        "a": c("aether", 4),
        "W": c("aether", 5),
        "o": c("orange", 3),
        "Y": c("orange", 5),
        "R": c("red", 4),
    }
    cv.draw_glyph_map(12, 38, firebox_rows, fbx_legend)

    # Crisp white-hot crystal facets & wrought-bronze vertical grate bars over embers
    for px, py in ((20, 42), (21, 44), (19, 45), (26, 43), (28, 45)):
        cv.pset(px, py, c("white", 6))
    for gx in (17, 21, 26, 30):
        cv.vline(gx, 40, 48, c("kuro", 1))
        cv.pset(gx, 43, c("brass", 4))

    # Wrought-bronze fire-poker & tongs stand beside right pier (x=41..45, y=39..57)
    cv.vline(43, 40, 56, c("kuro", 1))
    cv.vline(44, 42, 56, c("brass", 3))
    cv.hline(42, 45, 39, c("gold", 5))
    cv.hline(41, 45, 57, c("brass", 4))

    return cv


# =============================================================================
# 4. si-f18-in-skyfarer-wardrobe.png (48x64, 3x4 — Skyfarer Double Wardrobe)
#    Carved Sky-Cedar & Brass-Trimmed Double Wardrobe Closet:
#    - Deep 3/4 top sky-cedar cornice & luggage deck (y=8..23)
#    - Top round celeste/cream leather hatbox + folded russet flight cloak
#    - Double-door cedar facade with sculpted brass-and-cyan winged crest relief,
#      riveted brass corner gussets, lower blanket drawer & bracket feet
# =============================================================================
def build_skyfarer_wardrobe(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(48, 64, ramps, allowed_rgb)
    c = cv.c

    # --- 4A. Ground Contact Shadow & Carved Sky-Cedar Bracket Feet (y=56..62) ---
    cv.ellipse_fill(23.5, 60.0, 20.5, 2.5, c("stone", 1))
    cv.rect(7, 58, 40, 61, c("asphalt", 0))
    # Left & Right sculpted cedar & brass bracket feet (x=5..11 and x=36..42, y=56..60)
    for fx0 in (5, 36):
        cv.bevel_box(
            fx0, 56, fx0 + 5, 60,
            c("teak", 3), c("teak", 5), c("teak", 4), c("darkwood", 1), c("darkwood", 0)
        )
        cv.hline(fx0 + 1, fx0 + 4, 59, c("brass", 4))
    # Scalloped apron valence between feet
    cv.hline(11, 36, 57, c("teak", 3))
    cv.hline(13, 34, 58, c("darkwood", 1))

    # --- 4B. Deep 3/4 Top Sky-Cedar Crown Cornice & Recessed Luggage Deck (y=9..23) ---
    # 15px-tall 3/4 top plane + molded cornice lip -> ~35% top depth with rooftop luggage!
    cv.bevel_box(
        4, 9, 43, 21,
        c("cedar", 4), c("cedar", 6), c("cedar", 5), c("teak", 2), c("darkwood", 1)
    )
    # Recessed top cedar deck planks (x=6..41, y=10..19)
    cv.rect(6, 10, 41, 19, c("teak", 5))
    for py in (13, 16):
        cv.hline(6, 41, py, c("teak", 3))
        cv.hline(6, 41, py + 1, c("cedar", 5))

    # Projecting 3/4 Brass-Trimmed Crown Cornice Molding (x=3..44, y=20..23)
    cv.hline(3, 44, 20, c("teak", 7))
    cv.hline(3, 44, 21, c("teak", 5))
    cv.hline(4, 43, 22, c("brass", 5))
    cv.hline(4, 43, 23, c("darkwood", 0))
    # Brass corner brackets on cornice
    for bx in (4, 5, 42, 43):
        cv.vline(bx, 20, 22, c("gold", 6) if bx in (4, 42) else c("brass", 3))

    # --- 4C. Rooftop Props: Round Leather Hatbox (left) & Folded Flight Cloak (right) ---
    # 1) Round Celeste-Striped & Cream Leather Hatbox (x=7..21, y=3..17)
    hatbox_rows = [
        "....ddddddd....",
        "..ddWWWWWWWdd..",
        ".dWWWWWWWWWWWd.",
        "dWWccccccccWWd",
        "dddGGGGGGGGGddd",
        "dWWbWWWWWbWWd",
        "dWWbWWgWWbWWd",
        "dBBbWWWWWbBBd",
        "dBBBBbWbBBBBd",
        "dWWbWWWWWWbWd",
        ".dWWbWWWWbWWd.",
        "..ddddddddddd..",
    ]
    hb_legend = {
        "d": c("teak", 2),
        "W": c("cream", 6),
        "c": c("cream", 4),
        "B": c("blue", 4),
        "b": c("teak", 4),
        "G": c("brass", 5),
        "g": c("gold", 6),
    }
    cv.draw_glyph_map(7, 4, hatbox_rows, hb_legend)
    # Soft drop shadow of hatbox onto top cedar deck
    cv.hline(9, 21, 16, c("teak", 2))

    # 2) Folded Russet-Leather Skyfarer Flight Cloak & Shearling Collar (x=23..40, y=7..18)
    cloak_rows = [
        "...ssssssssss...",
        ".ssWWWWWWWWWWss.",
        "sWWccccccccccccs",
        "dCCCCCCCCCCCCCCd",
        "dCCbbbbGGGGbbCCd",
        "dCCCCCCCCCCCCCCd",
        "dddddddddddddddd",
        "dBBBBBBBBBBBBBBd",
        "dCCCCCCCCCCCCCCd",
        ".dddddddddddddd.",
    ]
    ck_legend = {
        "s": c("cream", 3),
        "W": c("white", 6),
        "c": c("cream", 5),
        "C": c("copper", 4),
        "d": c("cha", 2),
        "b": c("brass", 3),
        "G": c("gold", 6),
        "B": c("blue", 4),
    }
    cv.draw_glyph_map(23, 8, cloak_rows, ck_legend)
    cv.hline(24, 39, 18, c("teak", 2))

    # --- 4D. Double-Door Sky-Cedar Facade, Brass Gussets & Winged Crest (y=24..56) ---
    # Outer cabinet frame (x=5..42, y=24..56)
    cv.bevel_box(
        5, 24, 42, 56,
        c("teak", 4), c("teak", 5), c("teak", 6), c("darkwood", 1), c("darkwood", 0)
    )
    # Left Door (x=8..22, y=25..49) & Right Door (x=25..39, y=25..49)
    for dx0, dx1 in ((8, 22), (25, 39)):
        cv.bevel_box(
            dx0, 25, dx1, 49,
            c("cedar", 4), c("cedar", 6), c("cedar", 5), c("teak", 2), c("darkwood", 1)
        )
        # Upper tall recessed panel (y=27..40)
        cv.bevel_box(
            dx0 + 2, 27, dx1 - 2, 40,
            c("cedar", 3), c("teak", 2), c("teak", 2), c("cedar", 5), c("cedar", 6)
        )
        # Lower square raised molding panel (y=42..47)
        cv.bevel_box(
            dx0 + 2, 42, dx1 - 2, 47,
            c("cedar", 4), c("cedar", 6), c("cedar", 5), c("teak", 2), c("darkwood", 1)
        )

    # Center meeting stile / brass astragal seam (x=23..24, y=25..49)
    cv.vline(23, 25, 49, c("brass", 4))
    cv.vline(24, 25, 49, c("darkwood", 0))
    # Twin Brass Door Handles & Escutcheon Plates (x=21 & x=26, y=38..42)
    for hx in (21, 26):
        cv.vline(hx, 38, 42, c("brass", 5))
        cv.pset(hx, 39, c("gold", 6))
        cv.pset(hx, 42, c("darkwood", 1))

    # Sculpted Gilt-Brass & Cyan-Aether Winged Skyfarer Crest Relief (x=11..36, y=29..36)
    crest_rows = [
        "GG........bb..bb........GG",
        ".GGG....bbGGaaGGbb....GGG.",
        "..GGGGbbGGGGWWGGGGbbGGGG..",
        "...bbbGGGGaaWWaaGGGGbbb...",
        "....bbGGGbbGGGGbbGGGbb....",
        "......bbb..bbbb..bbb......",
    ]
    cr_legend = {
        "G": c("gold", 6),
        "b": c("brass", 3),
        "a": c("aether", 5),
        "W": c("white", 6),
    }
    cv.draw_glyph_map(11, 30, crest_rows, cr_legend)

    # Riveted Brass Corner Gussets & Side Hinge Plates on Cabinet Stiles
    for gx, gy in ((6, 25), (40, 25), (6, 48), (40, 48)):
        cv.rect(gx, gy, gx + 1, gy + 1, c("brass", 5))
        cv.pset(gx, gy, c("gold", 6))
    for hy in (29, 45):
        cv.vline(7, hy, hy + 2, c("brass", 4))
        cv.vline(40, hy, hy + 2, c("brass", 3))

    # --- 4E. Full-Width Bottom Cedar Blanket Drawer (x=8..39, y=51..55) ---
    cv.hline(6, 41, 50, c("darkwood", 1))
    cv.bevel_box(
        8, 51, 39, 55,
        c("teak", 4), c("teak", 6), c("teak", 5), c("darkwood", 1), c("darkwood", 0)
    )
    for pull_x in (14, 31):
        cv.hline(pull_x, pull_x + 2, 53, c("gold", 6))
        cv.hline(pull_x, pull_x + 2, 54, c("darkwood", 1))

    return cv


# =============================================================================
# 5. si-f18-in-parchment-drafting-desk.png (64x48, 4x3 — Airship Drafting Table)
#    Airship Engineer's Tilted 3/4 Drafting Table & Swivel Stool:
#    - Expansive tilted 3/4 oak/teak drafting board (y=4..27) + side tool caddy
#    - Pinned cyanotype airship hull blueprint diagram (pure geometry, ZERO text!)
#    - Hardwood & brass T-square ruler, hinged brass calipers, cobalt inkwells
#    - Heavy A-frame trestle legs with brass tilt-quadrants, rolled blueprint
#      shelf & front round-cushioned swivel stool
# =============================================================================
def build_parchment_drafting_desk(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 5A. Ground Contact Shadow under Trestle Desk & Engineer's Stool (y=40..46) ---
    cv.rect(6, 41, 57, 44, c("stone", 1))
    cv.rect(9, 42, 54, 43, c("asphalt", 0))
    cv.ellipse_fill(29.5, 44.5, 9.5, 2.2, c("asphalt", 0))

    # --- 5B. Heavy A-Frame Timber Trestle Base, Brass Tilt-Quadrants & Cubby Shelf ---
    # Left & Right heavy timber trestle legs (x=7..12 and x=47..52, y=27..43)
    for lx0 in (7, 47):
        cv.bevel_box(
            lx0, 27, lx0 + 4, 43,
            c("teak", 3), c("teak", 5), c("teak", 4), c("darkwood", 1), c("darkwood", 0)
        )
        cv.vline(lx0 + 1, 28, 42, c("teak", 4))
        cv.hline(lx0, lx0 + 4, 42, c("brass", 4))

    # Side caddy outer support leg under right instrument tray (x=54..57, y=26..42)
    cv.bevel_box(
        54, 26, 56, 42,
        c("teak", 2), c("teak", 4), c("teak", 3), c("darkwood", 1), c("darkwood", 0)
    )

    # Curved Brass Angle-Adjustment Quadrant Arcs under board corners (x=12..16 & x=42..46)
    for qx in (13, 44):
        cv.vline(qx, 28, 32, c("brass", 5))
        cv.vline(qx + 1, 28, 33, c("brass", 3))
        cv.pset(qx, 30, c("gold", 6))

    # Lower Horizontal Blueprint Storage Shelf (x=12..47, y=34..38) with rolled plans
    cv.bevel_box(
        12, 35, 47, 38,
        c("teak", 2), c("teak", 4), c("teak", 3), c("darkwood", 1), c("darkwood", 0)
    )
    # Rolled cyanotype & parchment tube ends resting on lower shelf (left & right of stool)
    for rx in (14, 18, 39, 43):
        cv.rect(rx, 32, rx + 2, 35, c("coolwhite", 5) if rx % 4 == 2 else c("blue", 4))
        cv.pset(rx + 1, 33, c("teak", 2))
        cv.pset(rx, 32, c("white", 6))

    # --- 5C. Expansive Tilted 3/4 Teak Drafting Board & Side Instrument Tray (y=4..28) ---
    # Main tilted 3/4 drafting board (x=4..49, y=5..27 -> 23px tall 3/4 top surface!)
    cv.bevel_box(
        4, 5, 49, 27,
        c("cedar", 5), c("teak", 7), c("teak", 6), c("teak", 3), c("darkwood", 1)
    )
    cv.rect(6, 7, 47, 25, c("cedar", 5))
    # Woodgrain lines on exposed drafting board border
    cv.hline(5, 48, 6, c("cedar", 6))
    # Bottom raised pencil-stop lip along front of tilted board (y=26..28)
    cv.hline(4, 49, 26, c("teak", 7))
    cv.hline(4, 49, 27, c("teak", 4))
    cv.hline(4, 49, 28, c("darkwood", 0))

    # Side Instrument Caddy & Rolled-Plan Basket attached at right (x=50..59, y=8..26)
    cv.bevel_box(
        50, 8, 59, 26,
        c("teak", 4), c("teak", 6), c("teak", 5), c("darkwood", 2), c("darkwood", 0)
    )
    cv.rect(52, 10, 57, 24, c("darkwood", 2))
    # Cobalt & White Inkwells + Feather Quill + Rolled Blueprint Cylinders in Side Caddy
    caddy_rows = [
        "....WW..",
        "...WWw..",
        "..wW..bb",
        ".ii..bBB",
        "iBBi.bWB",
        "iiii.bBB",
        ".....bbb",
        ".gg..cCC",
        "gGGg.cWC",
        "gggg.cCC",
        ".....ccc",
    ]
    cd_legend = {
        "W": c("white", 6),
        "w": c("coolwhite", 4),
        "i": c("glass", 6),
        "B": c("blue", 4),
        "b": c("blue", 2),
        "g": c("gold", 5),
        "G": c("aether", 5),
        "c": c("cream", 4),
        "C": c("cream", 6),
    }
    cv.draw_glyph_map(51, 4, caddy_rows, cd_legend)

    # --- 5D. Pinned Blue Airship Hull Blueprint Diagram, T-Square & Brass Calipers ---
    # Cyanotype Blueprint Sheet (x=8..45, y=8..24 — strictly geometric diagram, ZERO text!)
    cv.bevel_box(
        8, 8, 45, 24,
        c("blue", 2), c("white", 6), c("coolwhite", 5), c("blue", 4), c("coolwhite", 5)
    )
    cv.rect(9, 9, 44, 23, c("blue", 2))
    # Subtle cyanotype engineering grid intersections (every 6px)
    for gy in (11, 16, 21):
        cv.hline(10, 43, gy, c("blue", 3))
    for gx in range(13, 44, 6):
        cv.vline(gx, 9, 23, c("blue", 3))

    # Crisp White & Cyan Geometric Airship Envelope & Gondola Cross-Section Drawing
    blueprint_art = [
        "........wwwwwwwwwwwwwwww........",
        ".....wwwWWWWccccWWWWccccwww.....",
        "...wwWWWc...c..c...c....cWWww...",
        "..wWWcccc...c..c...c....cccWWw..",
        "...wwWWWccccWWWWccccWWWWcWWww...",
        ".....wwwwwwwwwwwwwwwwwwwwww.....",
        ".........w..w......w..w.........",
        ".......wwWWWWwwwwwwWWWWww.......",
        "........wwwwwwwwwwwwwwww........",
    ]
    bp_legend = {
        "w": c("coolwhite", 5),
        "W": c("white", 6),
        "c": c("aether", 5),
    }
    cv.draw_glyph_map(11, 11, blueprint_art, bp_legend)

    # 4 Brass Thumbtacks pinning corners of the blueprint sheet
    for tx, ty in ((9, 9), (44, 9), (9, 23), (44, 23)):
        cv.pset(tx, ty, c("gold", 6))

    # Engineer's T-Square Ruler lying horizontally across left edge of drafting board
    # Head on left board rim (x=4..6, y=10..17), golden-wood blade across x=6..36, y=13..14
    cv.rect(4, 10, 6, 17, c("teak", 2))
    cv.vline(5, 10, 17, c("brass", 5))
    cv.hline(6, 35, 13, c("gold", 6))
    cv.hline(6, 35, 14, c("brass", 3))
    for rx in range(8, 35, 3):
        cv.pset(rx, 13, c("brass", 4))

    # Hinged Brass Calipers / Dividers resting at bottom-right of blueprint (x=37..43, y=17..23)
    cv.pset(40, 17, c("gold", 6))
    cv.pset(39, 18, c("brass", 5))
    cv.pset(41, 18, c("brass", 5))
    cv.line(39, 19, 37, 22, c("gold", 5))
    cv.line(41, 19, 43, 22, c("brass", 4))

    # --- 5E. Engineer's Turned-Wood & Cushioned Swivel Stool in Front (x=22..37, y=28..45) ---
    # 3/4 Elliptical Padded Leather/Celeste Stool Seat (cx=29.5, cy=31.5)
    cv.ellipse_fill(29.5, 32.5, 7.2, 3.2, c("darkwood", 1))
    cv.ellipse_fill(29.5, 31.8, 7.0, 2.8, c("teak", 4))
    cv.ellipse_fill(29.5, 31.0, 6.0, 2.2, c("blue", 3))
    cv.ellipse_fill(28.5, 30.6, 4.2, 1.3, c("blue", 5))
    cv.pset(27, 30, c("white", 6))
    # Brass tack studs around stool seat rim
    for sx in (24, 27, 30, 33, 35):
        cv.pset(sx, 33, c("gold", 6))

    # Stool center brass screw-spindle, 3 splayed wooden legs & brass foot-ring (y=35..45)
    cv.vline(29, 35, 41, c("brass", 4))
    cv.vline(30, 35, 41, c("brass", 2))
    cv.line(25, 35, 23, 44, c("teak", 5))
    cv.line(26, 35, 24, 44, c("darkwood", 1))
    cv.line(34, 35, 36, 44, c("teak", 4))
    cv.line(33, 35, 35, 44, c("darkwood", 1))
    cv.vline(29, 36, 45, c("teak", 4))
    cv.vline(30, 36, 45, c("darkwood", 0))
    # Horizontal brass footrest ring
    cv.hline(24, 35, 40, c("brass", 5))
    cv.hline(24, 35, 41, c("brass", 2))

    return cv


# =============================================================================
# 6. si-f18-in-hanging-aether-chandelier.png (48x48, 3x3, hang=true)
#    Ornate Wrought-Bronze Ring Chandelier:
#    - Ceiling gilded bronze rosette + linked chain + 4 diagonal suspension rods
#    - Clear 3/4 foreshortened elliptical wrought-bronze filigree ring (rx=19, ry=9)
#    - 6 glowing faceted cyan-to-white aether-crystals in lotus sconces around ring
#    - Suspended central diamond-cut celeste & cyan prism drop (no floor shadow!)
# =============================================================================
def build_hanging_aether_chandelier(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(48, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 6A. Ceiling Mount Gilded Bronze Rosette & Linked Chain (y=1..13) ---
    rosette_rows = [
        "...bbbbbb...",
        ".bbGGGGGGbb.",
        "bGGWWWWWWGGb",
        ".bbBBBBBBbb.",
        "...bbGGbb...",
    ]
    rs_legend = {
        "b": c("kuro", 1),
        "B": c("brass", 3),
        "G": c("gold", 5),
        "W": c("gold", 6),
    }
    cv.draw_glyph_map(18, 1, rosette_rows, rs_legend)

    # Linked bronze vertical chain (x=23..24, y=6..13) + central collector hub (y=11..14)
    for cy in range(6, 12):
        cv.pset(23, cy, c("gold", 5) if cy % 2 == 0 else c("brass", 2))
        cv.pset(24, cy, c("brass", 3) if cy % 2 == 0 else c("kuro", 1))
    cv.bevel_box(
        21, 11, 26, 14,
        c("brass", 4), c("gold", 6), c("gold", 5), c("brass", 2), c("kuro", 1)
    )
    cv.pset(23, 12, c("aether", 5))
    cv.pset(24, 12, c("white", 6))

    # --- 6B. Back Half of 3/4 Elliptical Wrought-Bronze Ring & Rear Tension Chains ---
    # Diagonal rear suspension chains from hub (23..24, 12) to back ring mounts
    cv.line(22, 12, 13, 18, c("brass", 3))
    cv.line(25, 12, 34, 18, c("brass", 2))

    # Draw 3/4 Elliptical Ring (cx=23.5, cy=25.5, rx=18.5, ry=8.5)
    # First pass: upper/back arc (y <= 25) so front rods & crystals layer cleanly in front
    cx, cy_ring, rx, ry = 23.5, 25.5, 18.5, 8.5
    for y in range(15, 27):
        for x in range(3, 45):
            dx = (x - cx) / rx
            dy = (y - cy_ring) / ry
            d = math.sqrt(dx * dx + dy * dy)
            if 0.86 <= d <= 1.07:
                if d < 0.93 or d > 1.02:
                    cv.pset(x, y, c("brass", 1))
                else:
                    cv.pset(x, y, c("brass", 4) if x < 24 else c("brass", 3))

    # Rear Pair of Glowing Cyan Aether-Crystal Sconces (at x=13..15 & x=32..34, y=10..19)
    rear_crystal = [
        "..W..",
        ".aWa.",
        ".aWa.",
        ".tWt.",
        "bGGGb",
        ".bbb.",
    ]
    rc_legend = {
        "W": c("white", 6),
        "a": c("aether", 5),
        "t": c("teal", 3),
        "G": c("gold", 5),
        "b": c("brass", 2),
    }
    cv.draw_glyph_map(12, 12, rear_crystal, rc_legend)
    cv.draw_glyph_map(31, 12, rear_crystal, rc_legend)

    # --- 6C. Central Gimbal Cross-Struts & Faceted Celeste-Cyan Prism Drop (y=19..46) ---
    # Inner bronze spoke cross inside the 3/4 ring supporting central prism cradle
    cv.line(7, 25, 40, 25, c("brass", 2))
    cv.vline(23, 15, 31, c("brass", 4))
    cv.vline(24, 15, 31, c("brass", 2))

    # Large Central Faceted Prism Drop hanging inside & below the ring (x=19..28, y=22..46)
    prism_rows = [
        "...bGGGGb...",
        "..bGaaaaGb..",
        "..tgaWWWagt.",
        ".tgaWWWWWagt",
        ".tgaWWWWWagt",
        "..tgaWWWagt.",
        "...bGGGGb...",
        "....bGGb....",
        "...tgaWagt..",
        "..tgaWWWWgt.",
        ".tgaWWWWWWgt",
        ".tggaWWWWagt",
        "..tggaWWagt.",
        "...tgaWagt..",
        "....tgaat...",
        ".....bGb....",
        ".....WGW....",
        "......b.....",
    ]
    pr_legend = {
        "b": c("brass", 1),
        "G": c("gold", 6),
        "t": c("teal", 2),
        "g": c("glass", 5),
        "a": c("aether", 5),
        "W": c("white", 6),
    }
    cv.draw_glyph_map(18, 28, prism_rows, pr_legend)
    # Upper inner crystal lantern core suspended at ring center (x=20..27, y=20..28)
    core_rows = [
        "..bGGb..",
        ".tgaWgt.",
        "tgaWWWgt",
        "tgaWWWgt",
        ".tgaWgt.",
        "..bGGb..",
    ]
    cv.draw_glyph_map(20, 21, core_rows, pr_legend)

    # --- 6D. Front Half of Ornate Wrought-Bronze 3/4 Ring & Filigree Scrollwork ---
    # Diagonal front suspension rods from hub (21..26, 13) to front-wide ring clasps
    cv.line(21, 13, 6, 24, c("gold", 5))
    cv.line(26, 13, 41, 24, c("brass", 4))
    cv.line(22, 14, 13, 31, c("gold", 4))
    cv.line(25, 14, 34, 31, c("brass", 3))

    # Thick front 3/4 arc of wrought-bronze ring (y=25..36) with 3-px depth band & gold filigree
    for y in range(25, 37):
        for x in range(3, 45):
            dx = (x - cx) / rx
            dy = (y - cy_ring) / ry
            d = math.sqrt(dx * dx + dy * dy)
            if 0.84 <= d <= 1.12:
                if d < 0.90:
                    cv.pset(x, y, c("gold", 6) if x < 28 else c("gold", 4))
                elif d <= 1.03:
                    cv.pset(x, y, c("brass", 5) if (x + y) % 3 != 0 else c("gold", 5))
                else:
                    cv.pset(x, y, c("brass", 1) if y < 34 else c("kuro", 1))

    # Ornate bronze filigree drop-beads beneath front ring arc
    for bx, by in ((9, 32), (18, 35), (29, 35), (38, 32)):
        cv.pset(bx, by, c("gold", 6))
        cv.pset(bx, by + 1, c("aether", 5))
        cv.pset(bx, by + 2, c("brass", 2))

    # --- 6E. Side & Front Glowing Cyan Aether-Crystal Sconces (4 prominent crystals) ---
    tall_crystal = [
        "...W...",
        "..aWa..",
        ".aaWaa.",
        ".taWat.",
        ".taWat.",
        ".ttatt.",
        "bGGGGGb",
        ".bBBBb.",
        "..bbb..",
    ]
    tc_legend = {
        "W": c("white", 6),
        "a": c("aether", 5),
        "t": c("teal", 3),
        "G": c("gold", 6),
        "B": c("brass", 4),
        "b": c("kuro", 1),
    }
    # Left-wide & Right-wide sconces (x=2..8 and x=39..45, y=17..25)
    cv.draw_glyph_map(2, 17, tall_crystal, tc_legend)
    cv.draw_glyph_map(39, 17, tall_crystal, tc_legend)

    # Front-left & Front-right prominent sconces (x=10..16 and x=31..37, y=24..32)
    cv.draw_glyph_map(10, 24, tall_crystal, tc_legend)
    cv.draw_glyph_map(31, 24, tall_crystal, tc_legend)

    # Crisp specular starlight glints on the 6 crystal tips (100% binary alpha!)
    for gx, gy in ((4, 18), (43, 18), (12, 25), (35, 25), (13, 13), (34, 13)):
        cv.pset(gx, gy, c("aether", 5))

    return cv


# =============================================================================
# CLI Entry Point — Stage, Verify (pv=0, av=0, #000000=0), and Emit PNGs
# =============================================================================
BUILDERS = [
    ("si-f18-in-wall-cloud-cottage.png", build_wall_cloud_cottage, True),
    ("si-f18-in-silk-weaver-loom.png", build_silk_weaver_loom, False),
    ("si-f18-in-aether-hearth-stove.png", build_aether_hearth_stove, False),
    ("si-f18-in-skyfarer-wardrobe.png", build_skyfarer_wardrobe, False),
    ("si-f18-in-parchment-drafting-desk.png", build_parchment_drafting_desk, False),
    ("si-f18-in-hanging-aether-chandelier.png", build_hanging_aether_chandelier, False),
]


def verify_png_against_palette(
    png_path: Path,
    allowed_rgb: set[tuple[int, int, int]],
    require_opaque: bool = False,
) -> dict[str, int]:
    with Image.open(png_path) as im:
        rgba = im.convert("RGBA")
        w, h = rgba.size
        pxs = list(rgba.getdata())
    pv = 0
    av = 0
    pure_black = 0
    transparent = 0
    for r, g, b, a in pxs:
        if a == 0:
            transparent += 1
            continue
        if a != 255:
            av += 1
        if (r, g, b) == (0, 0, 0):
            pure_black += 1
        if (r, g, b) not in allowed_rgb:
            pv += 1
    if pv != 0 or av != 0 or pure_black != 0:
        raise AssertionError(
            f"{png_path.name}: pv={pv}, av={av}, pure_black={pure_black}"
        )
    if require_opaque and transparent != 0:
        raise AssertionError(
            f"{png_path.name}: expected 100% opaque wall, found {transparent} transparent px"
        )
    return {
        "w": w,
        "h": h,
        "pv": pv,
        "av": av,
        "pure_black": pure_black,
        "transparent": transparent,
    }


def main() -> int:
    repo_root = Path(__file__).resolve().parents[3]
    default_palette = repo_root / "harness" / "object-gen-v2" / "palettes" / "sky-island.json"
    default_pieces = repo_root / "tiledata" / "sky-island" / "ogv2-f180" / "pieces"

    ap = argparse.ArgumentParser(
        description="Generate F14 Sky-Island Indoor Cottage, Hangar & Sanctum Props D (6 Gold PNGs)"
    )
    ap.add_argument("--palette", type=Path, default=default_palette, help="Path to sky-island.json")
    ap.add_argument("--out-dir", type=Path, default=default_pieces, help="Final 1x PNG destination directory")
    ap.add_argument("--preview-dir", type=Path, default=None, help="Optional directory to write 4x nearest previews")
    args = ap.parse_args()

    ramps, allowed_rgb = load_sky_ramps(args.palette)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    if args.preview_dir is not None:
        args.preview_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_f14_sky_") as tmp:
        stage_dir = Path(tmp)
        for filename, builder_fn, req_opaque in BUILDERS:
            canvas = builder_fn(ramps, allowed_rgb)
            staged_png = stage_dir / filename
            canvas.save(staged_png, also_x4=(args.preview_dir is not None), require_opaque=req_opaque)
            stats = verify_png_against_palette(staged_png, allowed_rgb, require_opaque=req_opaque)
            dest_png = args.out_dir / filename
            shutil.copy2(staged_png, dest_png)
            if args.preview_dir is not None:
                staged_x4 = stage_dir / (staged_png.stem + "-x4.png")
                shutil.copy2(staged_x4, args.preview_dir / staged_x4.name)
            print(
                f"OK {filename}: {stats['w']}x{stats['h']} "
                f"pv={stats['pv']} av={stats['av']} #000000={stats['pure_black']} "
                f"transparent={stats['transparent']}"
            )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
