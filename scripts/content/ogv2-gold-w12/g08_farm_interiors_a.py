#!/usr/bin/env python3
"""
object-gen-v2 Gold Standard Wave 12 — Worker G08 (Cozy Farmhouse Interiors A)
=============================================================================
Generates ONLY the 6 assigned `farm-valley` Gold Standard 1x pixel-art sprites
anchored to `references/mc-c-campus-aid-counter.png` and `references/jp-bldg-c-teishoku.png`
using the strict locked `palettes/farm-valley.json` palette:

  1. fm-prop-preserve-jars-rack.png  (3x3 = 48x48px)
  2. fm-prop-doghouse-bowl.png       (2x2 = 32x32px)
  3. fm-in-wall-cottage.png          (4x3 = 64x48px, seamless mod 64)
  4. fm-in-wall-barn.png             (4x3 = 64x48px, seamless mod 64)
  5. fm-in-hearth-kitchen.png        (5x3 = 80x48px)
  6. fm-in-harvest-dining-table.png  (4x3 = 64x48px)

All sprites enforce:
  - palette_violations == 0 against palettes/farm-valley.json
  - alpha_violations == 0 (strictly binary alpha 0 or 255)
  - pure_black (#000000) == 0
  - Material-colored soft contours (wood[0], cedar[0], steel[0], kuro[0], white[0], etc.)
  - Authentic 30-42% visible 3/4 top planes and crisp readable micro-props
  - Horizontal mod-64 seamless tiling + y=0..4 3/4 cornice + y=44..47 baseboard on walls
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from PIL import Image

RGBA = Tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata" / "farm-valley" / "ogv2-w12" / "_stage_g08"


# ---------------------------------------------------------------------------
# Palette Loader & Deterministic Hash Utilities
# ---------------------------------------------------------------------------


def hex_to_rgba(hex_str: str) -> RGBA:
    s = hex_str.strip().lstrip("#")
    if len(s) != 6:
        raise ValueError(f"Invalid hex color: {hex_str}")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


class PaletteBank:
    """Locked palette accessor ensuring zero off-palette RGB values."""

    def __init__(self, palette_path: Path = DEFAULT_PALETTE_PATH) -> None:
        raw = json.loads(palette_path.read_text(encoding="utf-8"))
        self.ramps: Dict[str, List[RGBA]] = {}
        self.allowed_rgb: set[Tuple[int, int, int]] = set()
        for name, hex_list in raw["ramps"].items():
            cols = [hex_to_rgba(h) for h in hex_list]
            self.ramps[name] = cols
            for r, g, b, _ in cols:
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"Pure black found in ramp {name}")
                self.allowed_rgb.add((r, g, b))

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        clamped = max(0, min(len(arr) - 1, idx))
        return arr[clamped]

    def ramp(self, name: str) -> List[RGBA]:
        return self.ramps[name]


def dhash(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer hash in 0..255 for organic wood/stone micro-grain."""
    v = (x * 374761393 + y * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((v ^ (v >> 16)) & 0xFF)


# ---------------------------------------------------------------------------
# Pixel Canvas with Optional Horizontal Toroidal Wrapping
# ---------------------------------------------------------------------------


class PixelCanvas:
    """Exact 1x RGBA pixel canvas with binary-alpha drawing primitives."""

    def __init__(self, w: int, h: int, wrap_x: bool = False) -> None:
        self.w = w
        self.h = h
        self.wrap_x = wrap_x
        self.buf: List[List[RGBA]] = [[CLEAR for _ in range(w)] for _ in range(h)]

    def _norm_x(self, x: int) -> Optional[int]:
        if self.wrap_x:
            return x % self.w
        if 0 <= x < self.w:
            return x
        return None

    def px(self, x: int, y: int, color: RGBA) -> None:
        if not (0 <= y < self.h):
            return
        nx = self._norm_x(x)
        if nx is None:
            return
        if color[3] == 0:
            self.buf[y][nx] = CLEAR
        else:
            self.buf[y][nx] = (color[0], color[1], color[2], 255)

    def px_if_empty(self, x: int, y: int, color: RGBA) -> None:
        if not (0 <= y < self.h):
            return
        nx = self._norm_x(x)
        if nx is None:
            return
        if self.buf[y][nx][3] == 0:
            self.px(nx, y, color)

    def get(self, x: int, y: int) -> RGBA:
        if not (0 <= y < self.h):
            return CLEAR
        nx = self._norm_x(x)
        if nx is None:
            return CLEAR
        return self.buf[y][nx]

    def hline(self, x1: int, x2: int, y: int, color: RGBA) -> None:
        if x2 < x1:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, color)

    def vline(self, x: int, y1: int, y2: int, color: RGBA) -> None:
        if y2 < y1:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, color)

    def rect(self, x1: int, y1: int, x2: int, y2: int, color: RGBA) -> None:
        if x2 < x1:
            x1, x2 = x2, x1
        if y2 < y1:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.px(x, y, color)

    def frame_rect(self, x1: int, y1: int, x2: int, y2: int, color: RGBA) -> None:
        self.hline(x1, x2, y1, color)
        self.hline(x1, x2, y2, color)
        self.vline(x1, y1, y2, color)
        self.vline(x2, y1, y2, color)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, color: RGBA) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                dy = (y - cy) / max(0.5, ry)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, color)

    def stamp_glyph(
        self,
        x0: int,
        y0: int,
        rows: Sequence[str],
        cmap: Dict[str, RGBA],
    ) -> None:
        """Stamp an ASCII pixel map where '.' or ' ' is transparent."""
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch in (".", " "):
                    continue
                if ch in cmap:
                    self.px(x0 + dx, y0 + dy, cmap[ch])

    def soft_contact_shadow(
        self,
        x1: int,
        x2: int,
        y: int,
        core_col: RGBA,
        edge_col: RGBA,
        feather: int = 2,
    ) -> None:
        """2-step soft ground shadow without harsh black blocks."""
        for x in range(x1, x2 + 1):
            dist_edge = min(x - x1, x2 - x)
            col = edge_col if dist_edge < feather else core_col
            self.px_if_empty(x, y, col)

    def wood_grain_h(
        self,
        x1: int,
        x2: int,
        y1: int,
        y2: int,
        pal: PaletteBank,
        ramp: str,
        base_idx: int,
        seed: int = 11,
        plank_h: int = 3,
    ) -> None:
        """Sculpt warm horizontal 3/4 plank grain with longitudinal fiber runs."""
        for y in range(y1, y2 + 1):
            rel_y = y - y1
            is_seam = plank_h > 0 and (rel_y > 0 and rel_y % plank_h == 0)
            for x in range(x1, x2 + 1):
                run_h = dhash(x // 3, y, seed)
                fine_h = dhash(x, y, seed + 7)
                idx = base_idx
                if is_seam:
                    idx = max(1, base_idx - 1)
                    if fine_h < 65:
                        idx = base_idx
                else:
                    if run_h < 52:
                        idx = base_idx + 1
                    elif run_h > 212:
                        idx = max(1, base_idx - 1)
                    if fine_h == 13:
                        idx = max(1, base_idx - 1)
                self.px(x, y, pal.c(ramp, idx))

    def wood_grain_v(
        self,
        x1: int,
        x2: int,
        y1: int,
        y2: int,
        pal: PaletteBank,
        ramp: str,
        base_idx: int,
        seed: int = 29,
        plank_w: int = 4,
    ) -> None:
        """Sculpt vertical tongue-and-groove timber boards with warm grain."""
        for x in range(x1, x2 + 1):
            rel_x = (x - x1)
            sub = rel_x % plank_w if plank_w > 0 else 1
            board_id = rel_x // max(1, plank_w)
            board_bias = 0 if (board_id % 2 == 0) else -1
            for y in range(y1, y2 + 1):
                run_v = dhash(x, y // 4, seed)
                knot = dhash(board_id * 7 + sub, y, seed + 101)
                if plank_w > 0 and sub == 0:
                    idx = max(1, base_idx - 2)
                elif plank_w > 0 and sub == 1:
                    idx = base_idx + 1 + (0 if run_v > 90 else 1) + board_bias
                else:
                    idx = base_idx + board_bias
                    if run_v < 58:
                        idx += 1
                    elif run_v > 210:
                        idx -= 1
                    if knot == 3 and sub == 2 and (y1 + 3 < y < y2 - 3):
                        idx = max(1, base_idx - 2)
                self.px(x, y, pal.c(ramp, idx))

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h), CLEAR)
        flat: List[RGBA] = [px for row in self.buf for px in row]
        img.putdata(flat)
        return img

    def validate(self, pal: PaletteBank, check_seamless_x: bool = False) -> None:
        """Programmatic verification of palette lock, binary alpha, and seamlessness."""
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.buf[y][x]
                if a not in (0, 255):
                    raise AssertionError(f"Alpha violation at ({x},{y}): a={a}")
                if a == 255:
                    if (r, g, b) == (0, 0, 0):
                        raise AssertionError(f"Pure black violation at ({x},{y})")
                    if (r, g, b) not in pal.allowed_rgb:
                        raise AssertionError(
                            f"Palette violation at ({x},{y}): #{r:02x}{g:02x}{b:02x}"
                        )
        if check_seamless_x:
            # Verify cornice (y=0..4) and baseboard (y=44..47) are 100% opaque
            # and have smooth tonal transitions across x=w-1 -> x=0
            for y in list(range(0, 5)) + list(range(self.h - 4, self.h)):
                for x in range(self.w):
                    if self.buf[y][x][3] != 255:
                        raise AssertionError(
                            f"Wall cornice/baseboard transparent pixel at ({x},{y})"
                        )
            for y in range(self.h):
                left_a = self.buf[y][0][3]
                right_a = self.buf[y][self.w - 1][3]
                if left_a != right_a:
                    raise AssertionError(
                        f"Horizontal wrap alpha mismatch at y={y}: left={left_a}, right={right_a}"
                    )


# ---------------------------------------------------------------------------
# Micro-Component Helpers Shared Across Farmhouse Sprites
# ---------------------------------------------------------------------------


def draw_mason_jar(
    cv: PixelCanvas,
    pal: PaletteBank,
    x: int,
    y_bottom: int,
    w: int,
    h: int,
    fill_ramp: str,
    lid_style: str,
    has_label: bool = True,
    accent_ramp: Optional[str] = None,
    seed: int = 0,
) -> None:
    """
    Render a jewel-toned glass mason jar with gingham cloth bonnet or canning lid,
    translucent preserve contents, specular glass highlight, and tiny paper label.
    """
    y_top = y_bottom - h + 1
    body_top = y_top + 2

    # 1) Glass jar body with material-colored dark contour & jewel preserve core
    for py in range(body_top, y_bottom + 1):
        is_shoulder = py == body_top
        is_base = py == y_bottom
        x_start = x + (1 if is_shoulder else 0)
        x_end = x + w - 1 - (1 if is_shoulder else 0)
        for px in range(x_start, x_end + 1):
            rel_x = px - x
            if px == x_start:
                # Left contour: shaded jewel glass edge (brighter on upper-left shoulder)
                idx = 2 if py < y_bottom - 1 else 1
                col = pal.c(fill_ramp, idx)
            elif px == x_end:
                # Right contour: deep jewel shade (never pure black)
                col = pal.c(fill_ramp, 0 if py == y_bottom else 1)
            elif is_base:
                col = pal.c(fill_ramp, 1 if rel_x >= w // 2 else 2)
            else:
                # Rich translucent interior gradient (top-left lit)
                if rel_x == 1:
                    idx = 4 if py < y_bottom - 1 else 3
                elif rel_x == 2:
                    idx = 3 if py < y_bottom - 2 else 2
                else:
                    idx = 2
                # Subtle fruit chunks / seeds / pickle ridges inside jar
                hv = dhash(px, py, seed + 55)
                if accent_ramp and hv < 48 and (body_top + 1 <= py <= y_bottom - 2):
                    col = pal.c(accent_ramp, 4 if rel_x <= 2 else 3)
                elif hv > 220 and rel_x <= 2:
                    col = pal.c(fill_ramp, min(5, idx + 1))
                else:
                    col = pal.c(fill_ramp, idx)
            cv.px(px, py, col)

    # 2) Crisp glass specular highlight on upper-left shoulder
    cv.px(x + 1, body_top + 1, pal.c("white", 6))
    if h >= 8:
        cv.px(x + 1, body_top + 2, pal.c("white", 5))

    # 3) Tiny cream paper label centered on jar belly
    if has_label and w >= 5 and h >= 7:
        ly1 = y_bottom - 3
        ly2 = y_bottom - 2
        lx1 = x + 1
        lx2 = x + w - 2
        for ly in range(ly1, ly2 + 1):
            for lx in range(lx1, lx2 + 1):
                if lx == lx2 and ly == ly2:
                    cv.px(lx, ly, pal.c("cream", 4))
                else:
                    cv.px(lx, ly, pal.c("cream", 6 if lx == lx1 else 5))
        # Tiny berry/fruit emblem dot on label
        mid_lx = x + (w // 2)
        cv.px(mid_lx, ly1, pal.c(fill_ramp, 3))

    # 4) Gingham cloth bonnet lid (tied with straw twine) or metallic canning lid
    neck_x1 = x + 1
    neck_x2 = x + w - 2
    if lid_style.startswith("gingham_"):
        g_ramp = lid_style.split("_", 1)[1]
        # Bonnet dome at y_top, twine tie at y_top + 1, ruffled skirt flares at body_top
        for lx in range(neck_x1, neck_x2 + 1):
            parity = (lx - neck_x1) % 2
            top_col = pal.c("white", 6) if parity == 0 else pal.c(g_ramp, 4)
            cv.px(lx, y_top, top_col)
            # Twine neck tie
            cv.px(lx, y_top + 1, pal.c("straw", 4 if lx == neck_x1 else 3))
        # Tiny gingham cloth ruffle ears poking out at y_top + 1 / body_top
        cv.px(x, y_top + 1, pal.c(g_ramp, 3))
        cv.px(x + w - 1, y_top + 1, pal.c("white", 5))
        cv.px(x, body_top, pal.c("white", 5))
        cv.px(x + w - 1, body_top, pal.c(g_ramp, 2))
    elif lid_style == "brass":
        for lx in range(neck_x1, neck_x2 + 1):
            rel = lx - neck_x1
            cv.px(lx, y_top, pal.c("yellow", 5 if rel == 0 else (4 if rel == 1 else 3)))
            cv.px(lx, y_top + 1, pal.c("orange", 3 if rel == 0 else 2))
    else:
        # Brushed steel/tin canning ring
        for lx in range(neck_x1, neck_x2 + 1):
            rel = lx - neck_x1
            cv.px(lx, y_top, pal.c("steel", 6 if rel == 0 else (5 if rel == 1 else 4)))
            cv.px(lx, y_top + 1, pal.c("steel", 3 if rel > 0 else 4))


def draw_gingham_rect(
    cv: PixelCanvas,
    pal: PaletteBank,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    check_ramp: str = "red",
    cell_size: int = 2,
    vertical_shade: bool = False,
) -> None:
    """Render crisp 2x2 or 1x1 country gingham check (white + pastel weave + rich crossing)."""
    mid_ramp = "pink" if check_ramp == "red" else check_ramp
    for y in range(y1, y2 + 1):
        gy = (y - y1) // max(1, cell_size)
        for x in range(x1, x2 + 1):
            gx = (x - x1) // max(1, cell_size)
            px_even = (gx % 2) == 0
            py_even = (gy % 2) == 0
            if not vertical_shade:
                if px_even and py_even:
                    col = pal.c("white", 6)
                elif px_even != py_even:
                    col = pal.c(mid_ramp, 4 if check_ramp == "red" else 4)
                else:
                    col = pal.c(check_ramp, 3)
            else:
                # Shaded vertical overhang / curtain fold
                if px_even and py_even:
                    col = pal.c("white", 4)
                elif px_even != py_even:
                    col = pal.c(mid_ramp, 2 if check_ramp == "red" else 3)
                else:
                    col = pal.c(check_ramp, 1)
            cv.px(x, y, col)


# ---------------------------------------------------------------------------
# SPRITE 1: fm-prop-preserve-jars-rack.png (3x3 = 48x48px)
# ---------------------------------------------------------------------------


def build_preserve_jars_rack(pal: PaletteBank) -> PixelCanvas:
    """
    Warm pine pantry shelving (cedar/wood, generous visible 3/4 top board)
    packed with jewel-toned glass mason jars of strawberry jam, golden peach
    preserves, green pickles & gingham cloth lids (red/orange/foliage/white).
    """
    cv = PixelCanvas(48, 48)

    # --- 1. Ground Contact Shadow (y=45..47) ---
    cv.soft_contact_shadow(6, 41, 46, pal.c("kuro", 0), pal.c("kuro", 1), feather=3)
    cv.soft_contact_shadow(8, 39, 47, pal.c("kuro", 1), pal.c("pavement", 0), feather=4)

    # --- 2. Visible 3/4 Top Pine Board (y=5..12, x=4..43 — 8px deep 3/4 surface!) ---
    # Stepped perspective crown: back width x=6..41 at y=5, expanding to x=4..43 at y=7..12
    cv.hline(6, 41, 5, pal.c("wood", 2))
    cv.px(5, 6, pal.c("wood", 2))
    cv.px(42, 6, pal.c("wood", 1))
    cv.wood_grain_h(6, 41, 6, 6, pal, "cedar", 5, seed=101, plank_h=0)

    for y in range(7, 11):
        cv.px(4, y, pal.c("wood", 2 if y < 9 else 1))
        cv.px(43, y, pal.c("wood", 1 if y < 9 else 0))
    cv.wood_grain_h(5, 42, 7, 10, pal, "cedar", 5, seed=103, plank_h=2)

    # Sunlit top-left arris & warm pine tenon pegs on the 3/4 top board
    cv.hline(6, 40, 6, pal.c("cedar", 6))
    cv.px(7, 8, pal.c("wood", 3))
    cv.px(40, 8, pal.c("wood", 3))
    cv.px(7, 10, pal.c("wood", 3))
    cv.px(40, 10, pal.c("wood", 3))

    # Front crown highlight (y=11) + molded fascia thickness (y=12)
    cv.px(4, 11, pal.c("wood", 2))
    cv.hline(5, 42, 11, pal.c("cedar", 6))
    cv.px(43, 11, pal.c("wood", 1))

    cv.px(4, 12, pal.c("wood", 1))
    for x in range(5, 43):
        cv.px(x, 12, pal.c("cedar", 4 if x < 24 else 3))
    cv.px(43, 12, pal.c("wood", 0))

    # --- 3. Cozy Pantry Clutter Resting on the 3/4 Top Shelf (y=1..9) ---
    # 3a) Woven wicker berry/herb basket on top-left (x=9..18, y=2..9)
    cv.hline(10, 17, 9, pal.c("cedar", 3))  # soft cast shadow on pine board
    cv.hline(12, 15, 1, pal.c("wood", 2))   # arched basket handle
    cv.px(11, 2, pal.c("wood", 3))
    cv.px(16, 2, pal.c("wood", 1))
    cv.px(11, 3, pal.c("wood", 3))
    cv.px(16, 3, pal.c("wood", 1))
    # Berries & green leaves peeking inside basket (y=3..4)
    cv.px(10, 4, pal.c("foliage", 4))
    cv.px(11, 4, pal.c("red", 4))
    cv.px(12, 3, pal.c("red", 5))
    cv.px(13, 4, pal.c("red", 3))
    cv.px(14, 3, pal.c("foliage", 5))
    cv.px(15, 4, pal.c("red", 4))
    cv.px(16, 4, pal.c("foliage", 3))
    # Woven wicker basket body (x=9..18, y=5..8)
    for by in range(5, 9):
        for bx in range(9, 19):
            if bx == 9:
                cv.px(bx, by, pal.c("straw", 1))
            elif bx == 18:
                cv.px(bx, by, pal.c("wood", 1))
            elif by == 5:
                cv.px(bx, by, pal.c("straw", 5 if bx % 2 == 0 else 4))
            else:
                weave = (bx + by) % 2
                idx = (4 if weave == 0 else 2) if bx < 15 else (3 if weave == 0 else 1)
                cv.px(bx, by, pal.c("straw", idx))

    # 3b) Stoneware golden honey pot + dipper in center-top (x=22..27, y=2..9)
    cv.hline(23, 28, 9, pal.c("cedar", 3))  # cast shadow on pine board
    cv.px(26, 1, pal.c("wood", 4))          # wooden honey dipper stick
    cv.px(25, 2, pal.c("wood", 5))
    draw_mason_jar(
        cv, pal, x=22, y_bottom=8, w=5, h=6,
        fill_ramp="yellow", lid_style="gingham_orange",
        has_label=True, accent_ramp="orange", seed=12
    )

    # 3c) Extra petite strawberry jam jar + recipe tag on right-top (x=30..39, y=3..9)
    cv.hline(31, 36, 9, pal.c("cedar", 3))
    draw_mason_jar(
        cv, pal, x=30, y_bottom=8, w=5, h=6,
        fill_ramp="red", lid_style="gingham_red",
        has_label=False, accent_ramp="pink", seed=19
    )
    # Folded cream canning-label booklet lying flat in 3/4 view (x=36..40, y=7..9)
    cv.rect(36, 7, 39, 8, pal.c("cream", 6))
    cv.hline(36, 39, 9, pal.c("cream", 3))
    cv.px(37, 7, pal.c("red", 3))
    cv.px(38, 8, pal.c("wood", 3))

    # --- 4. Main Pine Rack Side Stiles & Recessed Tongue-and-Groove Backboard (y=13..45) ---
    # Recessed dark warm backboard (x=8..39, y=13..42)
    cv.wood_grain_v(8, 39, 13, 42, pal, "darkwood", 3, seed=71, plank_w=4)
    # Deep under-shelf cove shadows on backboard right beneath top lip & shelves
    for sy in (13, 14, 24, 35):
        for bx in range(8, 40):
            cv.px(bx, sy, pal.c("darkwood", 1 if (bx % 4 == 0) else 2))

    # Left vertical pine stile (x=5..7, y=13..45) + soft wood[1] outer contour
    for y in range(13, 46):
        cv.px(5, y, pal.c("wood", 1 if y > 28 else 2))
        cv.px(6, y, pal.c("cedar", 5 if (dhash(6, y, 5) > 40) else 6))
        cv.px(7, y, pal.c("cedar", 3 if (dhash(7, y, 9) > 50) else 4))
    # Right vertical pine stile (x=40..42, y=13..45)
    for y in range(13, 46):
        cv.px(40, y, pal.c("cedar", 4 if (dhash(40, y, 5) > 60) else 3))
        cv.px(41, y, pal.c("cedar", 2 if (dhash(41, y, 9) > 50) else 3))
        cv.px(42, y, pal.c("wood", 0 if y > 28 else 1))

    # --- 5. Three Interior Pine Shelf Planks (with 2px visible 3/4 lip + front edge) ---
    for shelf_y in (22, 33, 43):
        # 1px back visible 3/4 shelf surface behind jar bottoms + bright front arris
        for sx in range(8, 40):
            cv.px(sx, shelf_y, pal.c("cedar", 5 if sx < 32 else 4))
            cv.px(sx, shelf_y + 1, pal.c("cedar", 3 if sx < 30 else 2))
        # Tenon joinery notches on stiles
        cv.px(7, shelf_y, pal.c("cedar", 5))
        cv.px(40, shelf_y, pal.c("cedar", 4))

    # --- 6. Packed Jewel-Toned Mason Jars Across All 3 Shelves ---
    # SHELF 1 (y_bottom = 21): Strawberry Jam, Raspberry Preserve & Spiced Plum Jars
    draw_mason_jar(
        cv, pal, x=9, y_bottom=21, w=6, h=8,
        fill_ramp="red", lid_style="gingham_red",
        has_label=True, accent_ramp="pink", seed=201
    )
    draw_mason_jar(
        cv, pal, x=15, y_bottom=21, w=6, h=7,
        fill_ramp="maple", lid_style="gingham_pink",
        has_label=True, accent_ramp="red", seed=202
    )
    draw_mason_jar(
        cv, pal, x=21, y_bottom=21, w=6, h=8,
        fill_ramp="red", lid_style="brass",
        has_label=True, accent_ramp="orange", seed=203
    )
    draw_mason_jar(
        cv, pal, x=27, y_bottom=21, w=6, h=7,
        fill_ramp="pink", lid_style="gingham_red",
        has_label=True, accent_ramp="red", seed=204
    )
    draw_mason_jar(
        cv, pal, x=33, y_bottom=21, w=6, h=8,
        fill_ramp="red", lid_style="gingham_blue",
        has_label=True, accent_ramp="pink", seed=205
    )

    # SHELF 2 (y_bottom = 32): Golden Peach Preserves, Apricot Halves & Marmalade
    draw_mason_jar(
        cv, pal, x=9, y_bottom=32, w=6, h=8,
        fill_ramp="orange", lid_style="gingham_orange",
        has_label=True, accent_ramp="yellow", seed=301
    )
    draw_mason_jar(
        cv, pal, x=15, y_bottom=32, w=6, h=8,
        fill_ramp="yellow", lid_style="gingham_blue",
        has_label=True, accent_ramp="orange", seed=302
    )
    draw_mason_jar(
        cv, pal, x=21, y_bottom=32, w=6, h=7,
        fill_ramp="orange", lid_style="steel",
        has_label=True, accent_ramp="yellow", seed=303
    )
    draw_mason_jar(
        cv, pal, x=27, y_bottom=32, w=6, h=8,
        fill_ramp="yellow", lid_style="gingham_red",
        has_label=True, accent_ramp="orange", seed=304
    )
    draw_mason_jar(
        cv, pal, x=33, y_bottom=32, w=6, h=7,
        fill_ramp="orange", lid_style="brass",
        has_label=True, accent_ramp="red", seed=305
    )

    # SHELF 3 (y_bottom = 42): Crisp Green Cucumber Pickles, Dill Spears & Relish
    draw_mason_jar(
        cv, pal, x=9, y_bottom=42, w=6, h=8,
        fill_ramp="foliage", lid_style="gingham_foliage",
        has_label=True, accent_ramp="yellow", seed=401
    )
    draw_mason_jar(
        cv, pal, x=15, y_bottom=42, w=6, h=7,
        fill_ramp="green", lid_style="steel",
        has_label=True, accent_ramp="foliage", seed=402
    )
    draw_mason_jar(
        cv, pal, x=21, y_bottom=42, w=6, h=8,
        fill_ramp="foliage", lid_style="gingham_red",
        has_label=True, accent_ramp="red", seed=403
    )
    draw_mason_jar(
        cv, pal, x=27, y_bottom=42, w=6, h=8,
        fill_ramp="moss", lid_style="brass",
        has_label=True, accent_ramp="yellow", seed=404
    )
    draw_mason_jar(
        cv, pal, x=33, y_bottom=42, w=6, h=7,
        fill_ramp="foliage", lid_style="gingham_foliage",
        has_label=True, accent_ramp="green", seed=405
    )

    # --- 7. Carved Country Pine Apron & Bracket Feet (y=44..46) ---
    for x in range(8, 40):
        if x in (8, 9, 38, 39):
            cv.px(x, 45, pal.c("cedar", 3 if x < 20 else 2))
            cv.px(x, 46, pal.c("wood", 2 if x < 20 else 1))
        elif x in (10, 11, 36, 37):
            cv.px(x, 45, pal.c("wood", 2))
        else:
            cv.px(x, 45, pal.c("darkwood", 1))

    # Bracket feet bottom tips
    cv.hline(5, 8, 46, pal.c("wood", 2))
    cv.px(5, 46, pal.c("wood", 1))
    cv.hline(39, 42, 46, pal.c("wood", 1))
    cv.px(42, 46, pal.c("wood", 0))

    cv.validate(pal)
    return cv


# ---------------------------------------------------------------------------
# SPRITE 2: fm-prop-doghouse-bowl.png (2x2 = 32x32px)
# ---------------------------------------------------------------------------


def build_doghouse_bowl(pal: PaletteBank) -> PixelCanvas:
    """
    Cozy red-shingled cedar doghouse (brick/cedar) with arched doorway,
    bone nameplate, pawprint mat & blue ceramic food/water bowl (blue).
    Uses authentic 3/4 gable projection (north-receding ridge + visible shingle slopes).
    """
    cv = PixelCanvas(32, 32)

    # --- 1. Ground Contact Shadow (y=26..30) ---
    cv.soft_contact_shadow(3, 21, 26, pal.c("kuro", 0), pal.c("kuro", 1), feather=2)
    cv.soft_contact_shadow(4, 29, 27, pal.c("kuro", 0), pal.c("kuro", 1), feather=2)
    cv.soft_contact_shadow(6, 29, 28, pal.c("kuro", 1), pal.c("pavement", 0), feather=3)

    # --- 2. Cedar Doghouse Clapboard Walls (x=3..20, y=8..25) ---
    # Gable peak at (11..12, y=7), walls span x=3..20 down to wooden skid base y=25
    for y in range(8, 25):
        # Gable roof triangle clipping for upper wall rows y=8..13
        half_span = min(9, 2 + (y - 7))
        wx1 = max(3, 11 - half_span + 1)
        wx2 = min(20, 12 + half_span - 1)
        is_lap_shadow = (y % 3) == 1
        for x in range(wx1, wx2 + 1):
            if x == 3:
                cv.px(x, y, pal.c("wood", 1))
            elif x == 4:
                cv.px(x, y, pal.c("cedar", 5))  # sunlit left corner trim post
            elif x == 19:
                cv.px(x, y, pal.c("cedar", 3))  # right corner trim post
            elif x == 20:
                cv.px(x, y, pal.c("wood", 0))
            else:
                if is_lap_shadow:
                    cv.px(x, y, pal.c("cedar", 2 if x < 14 else 1))
                else:
                    tone = 4 if x < 13 else 3
                    if dhash(x, y, 88) < 55 and x < 15:
                        tone += 1
                    cv.px(x, y, pal.c("cedar", tone))

    # Timber skid base under doghouse (x=3..20, y=25)
    cv.px(3, 25, pal.c("wood", 1))
    for x in range(4, 20):
        cv.px(x, 25, pal.c("wood", 3 if x < 12 else 2))
    cv.px(20, 25, pal.c("wood", 0))

    # --- 3. 3/4 Red-Shingled Gable Roof (x=1..22, y=1..14) ---
    # Ridge line recedes north from front peak (11..12, y=7) to back peak (11..12, y=1).
    # For each roof column dx from center (0..10):
    #   front bargeboard y_front = 7 + dx // 1 (2:1 / ~35-deg pitch)
    #   back roof edge   y_back  = 1 + (dx * 6) // 10
    for x in range(1, 23):
        is_left = x <= 11
        dx = (11 - x) if is_left else (x - 12)
        y_front = 7 + (dx * 6) // 10
        if dx == 10:
            y_back = y_front - 2
        elif dx == 9:
            y_back = y_front - 4
        else:
            y_back = 1 + (dx * 7) // 10

        # Soft eave shadow cast onto cedar facade right below front bargeboard
        if 3 <= x <= 20 and y_front + 1 <= 23:
            cv.px(x, y_front + 1, pal.c("wood", 2 if is_left else 1))

        for y in range(y_back, y_front + 1):
            if y == y_back:
                # Top/back roof silhouette contour in warm dark brick/maple
                cv.px(x, y, pal.c("brick", 1 if is_left else 0))
            elif y == y_front:
                # Crisp cream-painted / honey-cedar front gable bargeboard trim!
                if x in (1, 22):
                    cv.px(x, y, pal.c("brick", 1 if is_left else 0))
                else:
                    cv.px(x, y, pal.c("cedar", 6 if is_left else 4))
            elif y == y_front - 1 and 2 <= x <= 21:
                # Front shingle course shadow above bargeboard
                cv.px(x, y, pal.c("brick", 3 if is_left else 2))
            else:
                # Staggered red wood/terracotta roof shingles (sunlit left, shaded right)
                course = (y - y_back) % 2
                stag = ((x + course) % 3) == 0
                if is_left:
                    if stag:
                        col = pal.c("brick", 3)
                    else:
                        col = pal.c("red", 4 if y < y_back + 3 else 3)
                        if (x + y) % 5 == 0:
                            col = pal.c("brick", 5)
                else:
                    if stag:
                        col = pal.c("brick", 1)
                    else:
                        col = pal.c("brick", 3 if y < y_back + 3 else 2)
                cv.px(x, y, col)

    # Terracotta ridge cap running vertically along x=11..12, y=1..6
    cv.px(11, 1, pal.c("brick", 2))
    cv.px(12, 1, pal.c("brick", 1))
    for ry in range(2, 7):
        cv.px(11, ry, pal.c("brick", 6 if ry % 2 == 0 else 5))
        cv.px(12, ry, pal.c("brick", 4 if ry % 2 == 0 else 3))
    # Gable peak finial cap at y=7
    cv.px(11, 7, pal.c("cream", 6))
    cv.px(12, 7, pal.c("cream", 5))

    # --- 4. Arched Doorway & Cozy Straw Bedding Inside (x=7..16, y=14..24) ---
    for y in range(14, 25):
        for x in range(7, 17):
            # Rounded arch top corners at y=14..16
            dist_top = 0
            if y == 14 and x in (7, 8, 15, 16):
                continue
            if y == 15 and x in (7, 16):
                continue
            is_frame = (
                (y == 14 and 9 <= x <= 14)
                or (y == 15 and x in (8, 15))
                or (y == 16 and x in (7, 16))
                or (y >= 17 and x in (7, 16))
            )
            if is_frame:
                cv.px(x, y, pal.c("cedar", 5 if x <= 11 else 4))
            else:
                # Deep warm interior with cozy straw/blanket peeking at bottom y=22..24
                if y <= 18:
                    cv.px(x, y, pal.c("darkwood", 0))
                elif y <= 21:
                    cv.px(x, y, pal.c("darkwood", 1 if x in (8, 15) else 0))
                elif y == 22:
                    cv.px(x, y, pal.c("straw", 3 if (x % 2 == 0) else 2))
                elif y == 23:
                    cv.px(x, y, pal.c("straw", 4 if x < 13 else 3))
                else:
                    cv.px(x, y, pal.c("cedar", 3))
            _ = dist_top

    # --- 5. Cute Bone Nameplate Above Archway (x=8..15, y=10..12) ---
    # Classic flared dog-bone plaque: notched 2px ends at x=8 and x=15, 1px center bar y=11 (or 2px)
    cv.px(8, 10, pal.c("white", 6))
    cv.px(8, 12, pal.c("cream", 5))
    cv.px(15, 10, pal.c("cream", 6))
    cv.px(15, 12, pal.c("cream", 4))
    for bx in range(9, 15):
        cv.px(bx, 11, pal.c("cream", 6 if bx < 13 else 5))
        cv.px(bx, 10, pal.c("cream", 5 if bx in (9, 14) else 6))
    # Tiny darkwood name dots on bone plaque
    cv.px(10, 11, pal.c("wood", 2))
    cv.px(12, 11, pal.c("wood", 2))
    cv.px(13, 11, pal.c("wood", 2))

    # --- 6. Woven Welcome Mat with Crisp Pawprint Motif (x=6..17, y=26..30) ---
    for my in range(26, 31):
        for mx in range(6, 18):
            if my == 26 or my == 30 or mx == 6 or mx == 17:
                if my == 30 or mx == 17:
                    cv.px(mx, my, pal.c("wood", 2))
                else:
                    cv.px(mx, my, pal.c("straw", 4 if (mx + my) % 2 == 0 else 3))
            else:
                cv.px(mx, my, pal.c("straw", 5 if (mx + my) % 2 == 0 else 4))
    # Crisp adorable pawprint centered on mat: 3 toe beans at y=27 + 2x2 pad at y=28..29
    cv.px(10, 27, pal.c("wood", 1))
    cv.px(12, 27, pal.c("wood", 1))
    cv.px(14, 27, pal.c("wood", 1))
    cv.rect(11, 28, 13, 29, pal.c("wood", 1))
    cv.px(12, 28, pal.c("wood", 2))

    # --- 7. Glossy Blue Ceramic Food/Water Bowl + Tiny Bone Treat (x=21..30, y=20..28) ---
    # 3/4 elliptical ceramic bowl (x=21..30, y=20..26)
    bowl_rows = [
        "..bbbbbb..",  # y=20 top rim back
        ".bBWWWWBb.",  # y=21 sunlit rim + sparkling water/food
        "bBWggggWBd",  # y=22 3/4 water surface with specular glint
        "bBbbbbbbBd",  # y=23 front upper glaze rim
        "bHBBBBBBdd",  # y=24 glossy ceramic belly with white stripe glint
        ".dbbbbbdd.",  # y=25 flared ceramic base
        "..dddddd..",  # y=26 soft blue[0] base contour
    ]
    cv.stamp_glyph(
        21,
        20,
        bowl_rows,
        {
            "d": pal.c("blue", 1),
            "b": pal.c("blue", 3),
            "B": pal.c("blue", 4),
            "H": pal.c("white", 6),
            "W": pal.c("blue", 5),
            "g": pal.c("glass", 5),
        },
    )
    # Sparkling water highlight inside bowl + tiny bone emblem on front glaze
    cv.px(24, 21, pal.c("glass", 6))
    cv.px(25, 21, pal.c("white", 6))
    cv.px(26, 22, pal.c("glass", 6))
    cv.px(25, 24, pal.c("white", 5))
    cv.px(26, 24, pal.c("white", 5))
    cv.hline(23, 28, 26, pal.c("blue", 0))

    # Crisp little ivory chew-bone resting on ground beside mat & bowl (x=20..24, y=28..29)
    cv.px(20, 28, pal.c("white", 6))
    cv.px(20, 29, pal.c("cream", 4))
    cv.hline(21, 23, 28, pal.c("cream", 6))
    cv.hline(21, 23, 29, pal.c("cream", 3))
    cv.px(24, 28, pal.c("cream", 5))
    cv.px(24, 29, pal.c("cream", 3))

    cv.validate(pal)
    return cv


# ---------------------------------------------------------------------------
# SPRITE 3: fm-in-wall-cottage.png (4x3 = 64x48px, SEAMLESS MOD 64)
# ---------------------------------------------------------------------------


def build_wall_cottage(pal: PaletteBank) -> PixelCanvas:
    """
    Seamless 4x3 (64x48px) country cottage interior wall:
      - y=0..4: crisp 3/4 top wall-thickness dark oak ceiling beam cornice (darkwood)
      - y=5..28: warm cream plaster & floral-sprig wallpaper (cream/kinari)
      - Centered sunlit 4-pane cottage window with gingham curtains & geranium sill
      - y=29..43: chair rail & seamless 16px-periodic honey-pine wainscot paneling (cedar)
      - y=44..47: crisp baseboard molding (cedar/wood/darkwood)
      - Tiles 100% seamlessly horizontally mod 64!
    """
    cv = PixelCanvas(64, 48, wrap_x=True)

    # --- 1. Crisp 3/4 Top Wall-Thickness Dark Oak Cornice (y=0..4) + Cove Shadow (y=5) ---
    for x in range(64):
        cv.px(x, 0, pal.c("darkwood", 0))
        # 3/4 top horizontal timber beam surface (y=1..2)
        grain1 = dhash(x // 4, 1, 501)
        grain2 = dhash(x // 3, 2, 503)
        cv.px(x, 1, pal.c("darkwood", 4 if grain1 > 70 else 5))
        cv.px(x, 2, pal.c("darkwood", 5 if grain2 > 85 else 4))
        # Wooden joinery pegs every 16px along top beam
        if x % 16 in (7, 8):
            cv.px(x, 1, pal.c("wood", 5 if x % 16 == 7 else 4))
        # Front-top sunlit beam arris at y=3
        cv.px(x, 3, pal.c("wood", 5 if (x % 8 != 0) else 4))
        # Molded lower cornice step at y=4 (subtle dentil rhythm every 8px)
        cv.px(x, 4, pal.c("darkwood", 3 if (x % 8 in (2, 3, 4, 5)) else 2))
        # Soft cove shadow cast onto top of cream wallpaper at y=5
        cv.px(x, 5, pal.c("cream", 1 if (x % 8 in (0, 1)) else 2))

    # --- 2. Warm Cream Plaster & Floral-Sprig Wallpaper (y=6..28, periodic mod 8/16!) ---
    for y in range(6, 29):
        for x in range(64):
            stripe = x % 8
            if stripe in (0, 7):
                # Soft kinari/cream vertical damask stripe seamlessly bridging x=63 -> x=0!
                base = pal.c("kinari", 5 if (y % 2 == 0) else 4)
            elif stripe == 1:
                base = pal.c("cream", 5)
            else:
                # Warm sunlit cream plaster field
                weave = dhash(x, y, 509)
                base = pal.c("cream", 6 if weave > 45 else 5)
            cv.px(x, y, base)

    # Stamp delicate cottage rosebud & leaf floral sprigs on a staggered 8px lattice
    for row_idx, sy in enumerate((8, 13, 18, 23)):
        x_offset = 3 if (row_idx % 2 == 0) else 11
        for sx in range(x_offset, 64, 16):
            # Tiny 3x3 floral sprig: rosebud + highlight petal + pair of green leaves
            is_pink = ((sx // 16 + row_idx) % 2) == 1
            cv.px(sx, sy, pal.c("pink" if is_pink else "red", 4))
            cv.px(sx + 1, sy, pal.c("pink", 5) if is_pink else pal.c("red", 5))
            cv.px(sx - 1, sy + 1, pal.c("midori", 5))
            cv.px(sx, sy + 1, pal.c("foliage", 4))
            cv.px(sx + 1, sy + 1, pal.c("midori", 4))
            cv.px(sx, sy + 2, pal.c("cream", 3))

    # Secondary tiny 2px forget-me-not / herb bud in alternate columns so walls feel lively
    for row_idx, sy in enumerate((10, 20)):
        x_offset = 11 if (row_idx % 2 == 0) else 3
        for sx in range(x_offset, 64, 16):
            cv.px(sx, sy, pal.c("pink", 3))
            cv.px(sx, sy + 1, pal.c("midori", 5))

    # --- 3. Flanking Cottage Wall Decor (x=3..11 Left Botanical Frame, x=52..60 Right Plate) ---
    # 3a) Left framed pressed-flower botanical print (x=3..10, y=11..20)
    cv.rect(4, 12, 11, 21, pal.c("cream", 3))  # soft wall drop shadow
    cv.rect(3, 11, 10, 20, pal.c("wood", 3))
    cv.hline(3, 10, 11, pal.c("wood", 5))
    cv.vline(3, 11, 20, pal.c("wood", 5))
    cv.vline(10, 12, 20, pal.c("wood", 1))
    cv.hline(3, 10, 20, pal.c("wood", 1))
    cv.rect(4, 12, 9, 19, pal.c("cream", 6))
    # Tiny golden hanging wire at y=9..10
    cv.px(6, 9, pal.c("yellow", 3))
    cv.px(7, 9, pal.c("yellow", 3))
    cv.px(5, 10, pal.c("cream", 2))
    cv.px(8, 10, pal.c("cream", 2))
    # Pressed chamomile & herb sprig inside frame
    cv.px(6, 14, pal.c("yellow", 4))
    cv.px(7, 13, pal.c("red", 4))
    cv.px(6, 15, pal.c("foliage", 4))
    cv.px(7, 15, pal.c("foliage", 5))
    cv.px(5, 16, pal.c("foliage", 4))
    cv.px(6, 16, pal.c("foliage", 3))
    cv.px(7, 17, pal.c("foliage", 4))
    cv.px(6, 18, pal.c("wood", 3))

    # 3b) Right hand-painted blue-and-white cottage porcelain plate (x=53..60, y=11..18)
    plate_rows = [
        "..bbbb..",
        ".bWWWWb.",
        "bWwBBwWb",
        "bWByyBWb",
        "bWByyBWb",
        "bWwBBwWb",
        ".bWWWWb.",
        "..dddd..",
    ]
    # Soft shadow under plate
    cv.ellipse_fill(57.0, 15.5, 3.8, 3.8, pal.c("cream", 3))
    cv.px(56, 10, pal.c("yellow", 4))  # brass plate hanger
    cv.stamp_glyph(
        53,
        11,
        plate_rows,
        {
            "b": pal.c("blue", 4),
            "B": pal.c("blue", 3),
            "d": pal.c("blue", 2),
            "W": pal.c("white", 6),
            "w": pal.c("coolwhite", 5),
            "y": pal.c("yellow", 4),
        },
    )

    # --- 4. Centered Sunlit 4-Pane Cottage Window, Gingham Curtains & Geranium Sill ---
    # 4a) Outer pine window casing & sunlit 4-pane glass (x=19..44, y=8..25)
    cv.rect(19, 8, 44, 25, pal.c("wood", 2))
    cv.hline(19, 44, 8, pal.c("cedar", 5))
    cv.rect(20, 9, 43, 24, pal.c("cream", 6))
    cv.hline(20, 43, 24, pal.c("cream", 4))

    # Four sunlit panes: (21..30, 10..15), (33..42, 10..15), (21..30, 18..23), (33..42, 18..23)
    panes = [
        (21, 10, 30, 15, True),
        (33, 10, 42, 15, True),
        (21, 18, 30, 23, False),
        (33, 18, 42, 23, False),
    ]
    for px1, py1, px2, py2, is_upper in panes:
        for py in range(py1, py2 + 1):
            for px in range(px1, px2 + 1):
                if is_upper:
                    # Sunlit summer sky + soft fluffy cloud + diagonal glass reflection
                    col = pal.c("glass", 5 if py < py1 + 3 else 6)
                    if (py == py1 + 2 and px1 + 2 <= px <= px1 + 6) or (
                        py == py1 + 3 and px1 + 1 <= px <= px1 + 7
                    ):
                        col = pal.c("white", 6)
                    # Crisp diagonal glass reflection
                    if (px - px1) + (py - py1) in (3, 4):
                        col = pal.c("white", 6)
                else:
                    # Distant rolling sunlit meadow & hedgerow seen through lower panes
                    if py <= py1 + 1:
                        col = pal.c("glass", 6)
                    elif py == py1 + 2:
                        col = pal.c("foliage", 6 if (px % 3 != 0) else 5)
                    elif py <= py1 + 4:
                        col = pal.c("lawn", 4 if (px + py) % 2 == 0 else 5)
                    else:
                        col = pal.c("lawn", 2)
                    if (px - px1) + (py - py1) == 2:
                        col = pal.c("foliage", 6)
                cv.px(px, py, col)
        # Subtle inner sash shadow on top & left of each pane
        cv.hline(px1, px2, py1, pal.c("glass", 4 if is_upper else 5))

    # Cruciform cream painted muntin bars (x=31..32 vertical, y=16..17 horizontal)
    cv.vline(31, 9, 24, pal.c("cream", 6))
    cv.vline(32, 9, 24, pal.c("cream", 4))
    cv.hline(20, 43, 16, pal.c("cream", 6))
    cv.hline(20, 43, 17, pal.c("cream", 4))

    # 4b) Wooden/Brass Curtain Rod (x=13..50, y=7)
    cv.hline(15, 48, 7, pal.c("wood", 4))
    cv.hline(15, 48, 6, pal.c("cedar", 5))
    # Brass acorn finials at rod ends
    cv.rect(13, 6, 14, 7, pal.c("yellow", 4))
    cv.px(13, 6, pal.c("yellow", 5))
    cv.rect(49, 6, 50, 7, pal.c("yellow", 4))
    cv.px(49, 6, pal.c("yellow", 5))

    # 4c) Red-and-White Gingham Curtains Gathered with Tiebacks (Left x=14..22, Right x=41..49)
    for side in ("left", "right"):
        for cy in range(8, 26):
            # Graceful hourglass gather at tieback y=18
            if cy <= 12:
                inward = 2
            elif cy <= 16:
                inward = 1
            elif cy <= 19:
                inward = 0
            else:
                inward = 1

            if side == "left":
                cx1 = 14 + (1 if cy in (17, 18) else 0)
                cx2 = 20 + inward
                shadow_x = cx1 - 1
            else:
                cx1 = 43 - inward
                cx2 = 49 - (1 if cy in (17, 18) else 0)
                shadow_x = cx2 + 1

            cv.px(shadow_x, cy, pal.c("cream", 3))
            for cx in range(cx1, cx2 + 1):
                if cx == cx1 and side == "left":
                    cv.px(cx, cy, pal.c("red", 2))
                    continue
                if cx == cx2 and side == "right":
                    cv.px(cx, cy, pal.c("red", 1))
                    continue
                if cy == 18:
                    # Crisp crimson ribbon tieback with tiny bow highlight
                    cv.px(cx, cy, pal.c("red", 3 if (cx != (cx1 + cx2) // 2) else 5))
                else:
                    # Gingham check with vertical curtain pleat shading
                    gx = (cx - 14) // 2
                    gy = (cy - 8) // 2
                    pleat_dark = ((cx - cx1) % 3) == 2
                    if (gx % 2 == 0) and (gy % 2 == 0):
                        col = pal.c("white", 5 if pleat_dark else 6)
                    elif (gx % 2) != (gy % 2):
                        col = pal.c("pink", 3 if pleat_dark else 4)
                    else:
                        col = pal.c("red", 2 if pleat_dark else 3)
                    cv.px(cx, cy, col)
            # Curtain ring dots at y=7
            for rx in range(15, 22, 2) if side == "left" else range(43, 49, 2):
                cv.px(rx, 7, pal.c("yellow", 5))

    # 4d) Projecting 3/4 Window Sill (x=17..46, y=25..28) & Blooming Geranium Pots!
    cv.hline(17, 46, 25, pal.c("cedar", 6))
    cv.hline(16, 47, 26, pal.c("cedar", 5))
    cv.px(16, 26, pal.c("wood", 3))
    cv.px(47, 26, pal.c("wood", 2))
    cv.hline(16, 47, 27, pal.c("cedar", 3))
    cv.hline(17, 46, 28, pal.c("cream", 2))  # sill cast shadow

    # Two terracotta geranium pots on the sill: Left scarlet (x=24..29), Right coral-pink (x=34..39)
    for px0, flower_ramp in ((24, "red"), (34, "pink")):
        # Terracotta pot (y=23..25)
        cv.hline(px0, px0 + 5, 23, pal.c("brick", 5))
        cv.px(px0 + 5, 23, pal.c("brick", 3))
        cv.hline(px0 + 1, px0 + 4, 24, pal.c("brick", 4))
        cv.px(px0 + 4, 24, pal.c("brick", 2))
        cv.hline(px0 + 1, px0 + 4, 25, pal.c("brick", 2))
        # Lush geranium leaves (y=20..22)
        cv.hline(px0, px0 + 5, 22, pal.c("foliage", 3))
        cv.px(px0 + 1, 22, pal.c("foliage", 5))
        cv.px(px0 + 3, 22, pal.c("foliage", 4))
        cv.hline(px0 + 1, px0 + 4, 21, pal.c("foliage", 4))
        cv.px(px0, 21, pal.c("foliage", 5))
        cv.px(px0 + 5, 21, pal.c("foliage", 2))
        # Vivid geranium flower clusters (y=19..21)
        cv.px(px0 + 1, 20, pal.c(flower_ramp, 4))
        cv.px(px0 + 2, 19, pal.c(flower_ramp, 5))
        cv.px(px0 + 2, 20, pal.c(flower_ramp, 3))
        cv.px(px0 + 4, 20, pal.c(flower_ramp, 5))
        cv.px(px0 + 3, 21, pal.c(flower_ramp, 4))
        # Trailing ivy leaf over the sill
        cv.px(px0 + 2, 26, pal.c("foliage", 3))

    # --- 5. Honey-Pine Chair Rail & Seamless 16px-Periodic Wainscot Paneling (y=29..43) ---
    for x in range(64):
        # Sunlit glow on chair rail directly beneath window (x=19..44)
        in_sun = 19 <= x <= 44
        cv.px(x, 29, pal.c("cream", 5) if in_sun else pal.c("cedar", 6))
        cv.px(x, 30, pal.c("cedar", 4 if (x % 16 != 15) else 3))
        cv.px(x, 31, pal.c("wood", 2))

    # 4 identical 16px fielded honey-pine wainscot bays (x=0..15, 16..31, 32..47, 48..63)
    # Notice: bx+0 and bx+15 form a seamless 2px vertical stile at (15,16), (31,32), (47,48), AND (63,0)!
    for bay in range(4):
        bx = bay * 16
        for y in range(32, 44):
            # Seamless 2px stile halves
            cv.px(bx + 0, y, pal.c("cedar", 4))
            cv.px(bx + 1, y, pal.c("cedar", 5 if y < 42 else 4))
            cv.px(bx + 14, y, pal.c("cedar", 3))
            cv.px(bx + 15, y, pal.c("cedar", 3))

        # Top & bottom horizontal rails of bay
        cv.hline(bx + 2, bx + 13, 32, pal.c("cedar", 4))
        cv.hline(bx + 2, bx + 13, 43, pal.c("cedar", 3))

        # Recessed bevel groove (bx+2..bx+13, y=33..42)
        cv.hline(bx + 2, bx + 13, 33, pal.c("cedar", 1))
        cv.vline(bx + 2, 33, 42, pal.c("cedar", 2))
        cv.hline(bx + 3, bx + 13, 42, pal.c("cedar", 5))
        cv.vline(bx + 13, 34, 42, pal.c("cedar", 5))

        # Raised honey-pine vertical beadboard center panel (bx+3..bx+12, y=34..41)
        for py in range(34, 42):
            for px in range(bx + 3, bx + 13):
                rel = px - (bx + 3)
                if py == 34:
                    col = pal.c("cedar", 6 if rel % 3 != 2 else 5)
                elif rel % 3 == 2:
                    col = pal.c("cedar", 3)
                else:
                    grain = dhash(px, py, 577)
                    col = pal.c("cedar", 5 if grain > 80 else 4)
                cv.px(px, py, col)

    # --- 6. Crisp Baseboard Molding (y=44..47, 100% Seamless Mod 64!) ---
    for x in range(64):
        cv.px(x, 44, pal.c("cedar", 6 if (x % 16 != 15) else 5))  # 3/4 top baseboard ledge
        cv.px(x, 45, pal.c("cedar", 3))                            # upper baseboard fascia
        cv.px(x, 46, pal.c("wood", 3 if (x % 8 != 7) else 2))      # quarter-round shoe
        cv.px(x, 47, pal.c("darkwood", 1))                         # floor-junction shadow

    cv.validate(pal, check_seamless_x=True)
    return cv


# ---------------------------------------------------------------------------
# SPRITE 4: fm-in-wall-barn.png (4x3 = 64x48px, SEAMLESS MOD 64)
# ---------------------------------------------------------------------------


def build_wall_barn(pal: PaletteBank) -> PixelCanvas:
    """
    Seamless 4x3 (64x48px) rustic barn interior wall:
      - y=0..4: heavy timber top-plate 3/4 cornice (wood/darkwood)
      - Heavy pegged timber posts (32px period: straddling seam x=61..63,0..2 & center x=29..34)
      - Diagonal pegged knee-braces (wood/darkwood)
      - Vertical warm cedar planks (cedar, 16 boards x 4px = 64px exact mod 64)
      - Bay 1: high shuttered hay-window + warm barn lantern
      - Center post: forged iron lucky horseshoe
      - Bay 2: hung leather horse bridle & braided hemp rope coil
      - y=41..47: timber sill & coursed fieldstone plinth baseboard (stone/flagstone, mod 64)
    """
    cv = PixelCanvas(64, 48, wrap_x=True)

    # --- 1. Crisp 3/4 Top Wall-Thickness Heavy Timber Cornice (y=0..4) ---
    for x in range(64):
        cv.px(x, 0, pal.c("darkwood", 0))
        g1 = dhash(x // 4, 1, 601)
        g2 = dhash(x // 3, 2, 607)
        cv.px(x, 1, pal.c("wood", 4 if g1 > 80 else 3))
        cv.px(x, 2, pal.c("wood", 5 if g2 > 95 else 4))
        # Oak tenon pegs & iron bolt heads every 16px along top plate
        if x % 32 in (0, 31):
            cv.px(x, 1, pal.c("cedar", 6))
        elif x % 32 == 15:
            cv.px(x, 2, pal.c("steel", 4))
        cv.px(x, 3, pal.c("cedar", 5 if (x % 16 != 8) else 4))
        cv.px(x, 4, pal.c("darkwood", 3 if (x % 4 != 0) else 2))

    # --- 2. Vertical Warm Cedar Planks (y=5..40, 16 planks x 4px = 64px exact mod 64!) ---
    cv.wood_grain_v(0, 63, 5, 40, pal, "cedar", 3, seed=613, plank_w=4)
    # Deep eave/beam shadow under top cornice at y=5..6
    for x in range(64):
        cv.px(x, 5, pal.c("darkwood", 1 if (x % 4 != 0) else 0))
        if x % 4 != 1:
            cv.px(x, 6, pal.c("cedar", 2 if (x % 4 != 0) else 1))

    # --- 3. Diagonal Pegged Knee-Braces (wood/darkwood, 4 symmetrical braces) ---
    # Left bay: (x=3..11, y=14..6) and (x=28..20, y=14..6)
    # Right bay: (x=35..43, y=14..6) and (x=60..52, y=14..6)
    brace_specs = [
        (3, 14, +1),   # rises up-right from seam post right face
        (28, 14, -1),  # rises up-left from center post left face
        (35, 14, +1),  # rises up-right from center post right face
        (60, 14, -1),  # rises up-left from seam post left face
    ]
    for bx0, by0, x_dir in brace_specs:
        for step in range(9):
            cx = bx0 + step * x_dir
            cy = by0 - step
            # 4px vertical thickness timber diagonal
            cv.px(cx, cy - 2, pal.c("darkwood", 1))
            cv.px(cx, cy - 1, pal.c("wood", 5 if x_dir > 0 else 4))
            cv.px(cx, cy, pal.c("wood", 4 if x_dir > 0 else 3))
            cv.px(cx, cy + 1, pal.c("darkwood", 2))
            cv.px(cx, cy + 2, pal.c("cedar", 1))  # cast shadow on cedar planks
        # Oak treenail pegs pinning each knee-brace near ends
        cv.px(bx0 + 1 * x_dir, by0 - 1, pal.c("cedar", 6))
        cv.px(bx0 + 7 * x_dir, by0 - 7, pal.c("cedar", 6))

    # --- 4. Heavy Pegged Vertical Timber Posts (6px wide, 32px period -> Seam & Center!) ---
    # Post 1 at x=61,62,63,0,1,2 (wraps cleanly across tile boundary!)
    # Post 2 at x=29,30,31,32,33,34 (exact 32px structural module!)
    for p_start in (61, 29):
        for y in range(5, 41):
            cv.px(p_start + 0, y, pal.c("darkwood", 1))
            cv.px(p_start + 1, y, pal.c("wood", 5 if (dhash(p_start + 1, y, 631) > 55) else 4))
            cv.px(p_start + 2, y, pal.c("wood", 4 if (dhash(p_start + 2, y, 633) > 70) else 3))
            cv.px(p_start + 3, y, pal.c("wood", 3 if (dhash(p_start + 3, y, 635) > 80) else 2))
            cv.px(p_start + 4, y, pal.c("darkwood", 3 if (y % 5 != 0) else 2))
            cv.px(p_start + 5, y, pal.c("darkwood", 0))
            # 1px vertical post shadow onto cedar planks to the right
            if y >= 15:
                cv.px(p_start + 6, y, pal.c("cedar", 1))

        # Forged iron post-head strap plate (y=7..9) with steel rivets
        for dx in range(1, 5):
            cv.px(p_start + dx, 7, pal.c("steel", 4 if dx == 1 else 3))
            cv.px(p_start + dx, 8, pal.c("steel", 3 if dx <= 2 else 2))
            cv.px(p_start + dx, 9, pal.c("kuro", 1))
        cv.px(p_start + 2, 8, pal.c("steel", 6))
        cv.px(p_start + 3, 8, pal.c("steel", 1))

        # Twin wooden mortise-and-tenon oak pegs at top (y=12) and base (y=37)
        for peg_y in (12, 37):
            cv.px(p_start + 1, peg_y, pal.c("cedar", 6))
            cv.px(p_start + 2, peg_y + 1, pal.c("darkwood", 1))
            cv.px(p_start + 4, peg_y, pal.c("cedar", 5))

    # --- 5. Center Post Lucky Forged-Iron Horseshoe (x=29..34, y=16..22) ---
    horseshoe_rows = [
        ".S..s.",
        "H.dd.s",
        "H....s",
        "S....k",
        ".SssS.",
        "..kk..",
    ]
    cv.stamp_glyph(
        29,
        16,
        horseshoe_rows,
        {
            "H": pal.c("steel", 6),
            "S": pal.c("steel", 4),
            "s": pal.c("steel", 3),
            "d": pal.c("wood", 3),
            "k": pal.c("kuro", 1),
        },
    )

    # --- 6. Bay 1 (x=4..27): High Shuttered Hay-Window + Warm Brass Barn Lantern ---
    # 6a) High Shuttered Hay-Window (frame x=9..21, y=10..23; shutters x=5..8 & x=22..25)
    cv.rect(9, 10, 21, 23, pal.c("darkwood", 1))
    cv.hline(9, 21, 10, pal.c("wood", 5))
    cv.vline(9, 10, 23, pal.c("wood", 4))
    cv.rect(10, 11, 20, 22, pal.c("wood", 3))

    # Interior hay-loft view (x=11..19, y=12..21): dusk loft sky + louvered slats + golden hay!
    for wy in range(12, 22):
        for wx in range(11, 20):
            if wy <= 14:
                cv.px(wx, wy, pal.c("glass", 2 if wy == 12 else 3))
            elif wy in (15, 17):
                # Wooden hay-window louver slat catching warm sunlight
                cv.px(wx, wy, pal.c("wood", 5 if wx < 17 else 4))
            elif wy == 16:
                cv.px(wx, wy, pal.c("darkwood", 1))
            else:
                # Golden stacked hay bales peeking at bottom of loft opening!
                hv = dhash(wx, wy, 651)
                cv.px(wx, wy, pal.c("straw", 5 if hv > 130 else (4 if hv > 55 else 3)))
    # Center vertical timber mullion bar
    cv.vline(15, 11, 22, pal.c("wood", 4))

    # Open board-and-batten wooden shutters on left (x=5..8) and right (x=22..25)
    for sx1, sx2, is_l in ((5, 8, True), (22, 25, False)):
        cv.rect(sx1, 11, sx2, 22, pal.c("wood", 4 if is_l else 3))
        cv.vline(sx1 if is_l else sx2, 11, 22, pal.c("darkwood", 2 if is_l else 1))
        cv.vline(sx1 + 2, 11, 22, pal.c("wood", 2))
        # Horizontal shutter battens + iron strap hinges
        for hy in (13, 20):
            cv.hline(sx1, sx2, hy, pal.c("wood", 5 if is_l else 4))
            hinge_x = sx2 if is_l else sx1
            cv.px(hinge_x, hy, pal.c("steel", 4))
            cv.px(hinge_x - (1 if is_l else -1), hy, pal.c("steel", 3))

    # Projecting hay-window timber sill (x=8..22, y=23..25) + spilling golden straw wisps!
    cv.hline(8, 22, 23, pal.c("cedar", 5))
    cv.hline(8, 22, 24, pal.c("wood", 3))
    cv.hline(9, 21, 25, pal.c("cedar", 1))
    # Golden straw wisps spilling over sill
    cv.px(12, 23, pal.c("straw", 5))
    cv.px(13, 24, pal.c("straw", 4))
    cv.px(14, 25, pal.c("straw", 5))
    cv.px(17, 23, pal.c("straw", 5))
    cv.px(18, 24, pal.c("straw", 4))

    # 6b) Mounted Iron Bracket & Warm Glowing Barn Lantern Below Window (x=13..18, y=28..37)
    cv.hline(14, 16, 28, pal.c("steel", 3))
    cv.px(15, 29, pal.c("steel", 4))
    lantern_rows = [
        ".kSSk.",  # y=30 hood
        "kYYYYk",  # y=31 brass rim
        "kOWWOk",  # y=32 warm flame glass
        "kOWWOk",  # y=33 warm flame glass
        "kOOOOd",  # y=34 lower amber glow
        ".kSSk.",  # y=35 iron base tank
    ]
    cv.stamp_glyph(
        13,
        30,
        lantern_rows,
        {
            "k": pal.c("kuro", 1),
            "d": pal.c("kuro", 0),
            "S": pal.c("steel", 4),
            "Y": pal.c("yellow", 4),
            "O": pal.c("orange", 4),
            "W": pal.c("yellow", 5),
        },
    )
    cv.px(15, 32, pal.c("white", 6))

    # --- 7. Bay 2 (x=36..59): Hung Leather Horse Bridle & Braided Hemp Rope Coil ---
    # 7a) Hung Leather Horse Bridle / Tack on Iron Peg (x=38..46, y=14..34)
    cv.rect(41, 14, 42, 15, pal.c("steel", 4))
    cv.px(41, 14, pal.c("steel", 6))
    bridle_rows = [
        "..cLLc..",  # y=16 leather crownpiece over peg
        ".cL..Lc.",  # y=17
        ".BLLLLB.",  # y=18 brass browband buckles + leather band
        ".cL..Lc.",  # y=19 cheekpieces
        ".cL..Lc.",  # y=20
        ".YssssY.",  # y=21 brass bit rings + steel snaffle bit bar!
        ".cL..Lc.",  # y=22 hanging leather reins loop
        "..L..L..",  # y=23
        "..L..L..",  # y=24
        "..L..L..",  # y=25
        "..c..c..",  # y=26
        "..cLLc..",  # y=27 bottom rein loop + buckle
        "...BY...",  # y=28 brass rein tip
    ]
    # Cast shadow slightly offset down-right onto cedar planks
    for dy, row in enumerate(bridle_rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                cv.px(38 + dx + 1, 16 + dy + 1, pal.c("cedar", 1))
    cv.stamp_glyph(
        38,
        16,
        bridle_rows,
        {
            "L": pal.c("cha", 4),
            "c": pal.c("cha", 2),
            "B": pal.c("yellow", 5),
            "Y": pal.c("yellow", 4),
            "s": pal.c("steel", 5),
        },
    )

    # 7b) Thick Braided Hemp Rope Coil Hung on Oak Peg (x=48..58, y=17..35)
    cv.rect(52, 16, 53, 17, pal.c("wood", 5))
    rope_rows = [
        "...sHHHs...",  # y=18
        "..sHSHHss..",  # y=19
        ".sHS...ssb.",  # y=20
        "sHS.....sbb",  # y=21
        "SH.......sb",  # y=22
        "SH.......sb",  # y=23
        "sHs.....sbb",  # y=24
        ".sHss.ssbb.",  # y=25
        "..ssHHHbb..",  # y=26
        "...bbbbbHB.",  # y=27 rope tail drops on right
        "........sB.",  # y=28
        "........HB.",  # y=29
        "........sB.",  # y=30
        "........HB.",  # y=31
        "........sB.",  # y=32
        "........WW.",  # y=33 whipped cream twine tip
        "........sb.",  # y=34 frayed hemp tassel
    ]
    for dy, row in enumerate(rope_rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                cv.px(48 + dx + 1, 18 + dy + 1, pal.c("cedar", 1))
    cv.stamp_glyph(
        48,
        18,
        rope_rows,
        {
            "H": pal.c("straw", 5),
            "S": pal.c("straw", 4),
            "s": pal.c("straw", 3),
            "B": pal.c("straw", 2),
            "b": pal.c("straw", 1),
            "W": pal.c("cream", 6),
        },
    )

    # --- 8. Timber Sill Beam (y=41..42) & Seamless Stone Plinth Baseboard (y=43..47) ---
    for x in range(64):
        cv.px(x, 41, pal.c("cedar", 5 if (x % 16 != 0) else 4))
        cv.px(x, 42, pal.c("wood", 3 if (x % 8 != 0) else 2))
        cv.px(x, 43, pal.c("stone", 1))

    # Coursed fieldstone plinth molding at y=44..47 (8px block module -> 8 blocks = 64px exact!)
    for x in range(64):
        # Upper stone course (y=44..45): joints at x % 8 == 0
        sub1 = x % 8
        blk1 = x // 8
        if sub1 == 0:
            cv.px(x, 44, pal.c("stone", 2))
            cv.px(x, 45, pal.c("stone", 1))
        else:
            # 3/4 stone plinth top-bevel highlight at y=44!
            top_idx = 6 if (sub1 in (1, 2, 3) and blk1 % 2 == 0) else 5
            cv.px(x, 44, pal.c("stone", top_idx))
            face_ramp = "stone" if (blk1 % 2 == 0) else "flagstone"
            face_idx = 4 if sub1 <= 4 else 3
            cv.px(x, 45, pal.c(face_ramp, face_idx))

        # Lower staggered stone course (y=46) + solid base shadow molding (y=47)
        sub2 = (x + 4) % 8
        blk2 = ((x + 4) % 64) // 8
        if sub2 == 0:
            cv.px(x, 46, pal.c("stone", 1))
        else:
            cv.px(x, 46, pal.c("flagstone" if blk2 % 2 == 0 else "stone", 3 if sub2 <= 4 else 2))
        cv.px(x, 47, pal.c("stone", 0))

    cv.validate(pal, check_seamless_x=True)
    return cv


# ---------------------------------------------------------------------------
# SPRITE 5: fm-in-hearth-kitchen.png (5x3 = 80x48px)
# ---------------------------------------------------------------------------


def build_hearth_kitchen(pal: PaletteBank) -> PixelCanvas:
    """
    Country farmhouse kitchen range & butcher-block counter (5x3 = 80x48px):
      - Left (x=2..29): Oak butcher-block counter (cedar) with cutting board,
        chef's knife, crusty bread loaf, spice shelf & hanging copper pans
      - Center (x=30..50): Glossy white ceramic farmhouse apron-front sink (white)
        with vintage brass gooseneck bridge faucet & dishwater gleam
      - Right (x=51..78): Cast-iron woodstove range (kuro/steel) against brick
        heat-shield with flue pipe, glowing firebox (orange) & steaming copper kettle!
    """
    cv = PixelCanvas(80, 48)

    # --- 1. Ground Contact Shadow & Hearth Slate Pad (y=45..47) ---
    cv.soft_contact_shadow(3, 77, 46, pal.c("kuro", 0), pal.c("kuro", 1), feather=3)
    cv.soft_contact_shadow(5, 76, 47, pal.c("kuro", 1), pal.c("pavement", 0), feather=4)
    # Fireproof slate hearth pad under cast-iron woodstove (x=51..78, y=45..46)
    for hx in range(51, 79):
        cv.px(hx, 45, pal.c("flagstone", 2 if (hx % 6 != 0) else 1))
        cv.px(hx, 46, pal.c("kuro", 0 if (53 <= hx <= 76) else 1))

    # --- 2. Upper Backsplash: Cream Subway Tiles (x=2..50) + Hearth Brick (x=51..77) ---
    # 2a) Cream glazed subway-tile backsplash (x=2..50, y=5..17)
    cv.vline(2, 4, 17, pal.c("wood", 2))
    for y in range(5, 18):
        is_mortar_h = (y % 3) == 1
        row_band = y // 3
        for x in range(3, 51):
            is_mortar_v = ((x + (3 if row_band % 2 else 0)) % 6) == 0
            if y == 5:
                cv.px(x, y, pal.c("cream", 3))  # shadow beneath spice shelf
            elif is_mortar_h or is_mortar_v:
                cv.px(x, y, pal.c("cream", 4))
            else:
                cv.px(x, y, pal.c("cream", 6 if (x + y) % 5 != 0 else 5))

    # 2b) Wooden 3/4 spice shelf ledge (x=2..50, y=3..4) + tiny spice jars (y=0..3)
    cv.hline(2, 50, 3, pal.c("cedar", 6))
    cv.px(2, 3, pal.c("wood", 3))
    cv.hline(2, 50, 4, pal.c("cedar", 3))
    cv.px(2, 4, pal.c("wood", 2))

    # Tiny labeled kitchen jars & canister on top spice shelf (mc-c-campus-aid-counter precision!)
    # Blue-and-white salt canister (x=5..9, y=0..3)
    cv.rect(5, 1, 9, 3, pal.c("white", 6))
    cv.hline(6, 8, 0, pal.c("blue", 4))
    cv.hline(5, 9, 2, pal.c("blue", 4))
    cv.vline(9, 1, 3, pal.c("coolwhite", 3))
    # Paprika jar (x=12..15, y=0..3)
    cv.hline(12, 15, 0, pal.c("wood", 4))
    cv.rect(12, 1, 15, 3, pal.c("red", 4))
    cv.px(12, 1, pal.c("white", 6))
    cv.rect(13, 2, 14, 2, pal.c("cream", 6))
    # Herb jar (x=17..20, y=0..3)
    cv.hline(17, 20, 0, pal.c("wood", 4))
    cv.rect(17, 1, 20, 3, pal.c("foliage", 4))
    cv.px(17, 1, pal.c("white", 6))
    cv.rect(18, 2, 19, 2, pal.c("cream", 6))
    # Golden olive oil bottle (x=23..25, y=0..3)
    cv.px(24, 0, pal.c("straw", 4))
    cv.rect(23, 1, 25, 3, pal.c("yellow", 4))
    cv.px(23, 1, pal.c("white", 6))
    # Folded blue plate leaning on shelf above sink (x=44..48, y=0..3)
    cv.rect(44, 1, 48, 3, pal.c("white", 6))
    cv.frame_rect(44, 1, 48, 3, pal.c("blue", 4))
    cv.px(48, 3, pal.c("blue", 2))

    # 2c) Wrought-iron hanging rail (x=5..33, y=6) & Hanging Gleaming Copper Pans!
    cv.hline(5, 33, 6, pal.c("kuro", 2))
    cv.px(5, 6, pal.c("steel", 4))
    cv.px(33, 6, pal.c("steel", 4))
    for hook_x in (9, 18, 25, 31):
        cv.px(hook_x, 6, pal.c("steel", 5))
        cv.px(hook_x, 7, pal.c("kuro", 2))

    # Copper skillet #1 (x=6..12, y=8..15)
    skillet_rows = [
        "...k...",
        ".oOOOo.",
        "oOWWOOd",
        "oOOOOOd",
        "oOOOOdd",
        ".odddd.",
    ]
    cv.stamp_glyph(
        6,
        8,
        skillet_rows,
        {
            "k": pal.c("kuro", 2),
            "o": pal.c("orange", 3),
            "O": pal.c("orange", 4),
            "W": pal.c("yellow", 5),
            "d": pal.c("brick", 2),
        },
    )
    cv.px(8, 10, pal.c("white", 6))

    # Medium copper saucepan #2 (x=15..21, y=8..14)
    cv.vline(18, 8, 9, pal.c("kuro", 2))
    cv.hline(15, 21, 10, pal.c("yellow", 5))
    for py in range(11, 15):
        for px in range(15, 22):
            if px == 15:
                cv.px(px, py, pal.c("orange", 3))
            elif px in (16, 17):
                cv.px(px, py, pal.c("orange", 5 if py == 11 else 4))
            elif px in (18, 19):
                cv.px(px, py, pal.c("orange", 3))
            else:
                cv.px(px, py, pal.c("brick", 2 if px == 21 else 3))
    cv.px(16, 11, pal.c("white", 6))

    # Petite copper ladle/pot #3 (x=23..27, y=8..14)
    cv.vline(25, 8, 10, pal.c("orange", 4))
    cv.rect(23, 11, 27, 13, pal.c("orange", 4))
    cv.px(24, 11, pal.c("yellow", 5))
    cv.hline(23, 27, 14, pal.c("brick", 2))

    # Hanging bundle of dried garden herbs (x=29..33, y=8..14)
    cv.px(31, 8, pal.c("red", 4))  # red twine knot
    cv.hline(30, 32, 9, pal.c("foliage", 3))
    cv.hline(29, 33, 10, pal.c("foliage", 4))
    cv.px(30, 11, pal.c("moss", 4))
    cv.px(31, 11, pal.c("foliage", 3))
    cv.px(32, 11, pal.c("foliage", 5))
    cv.px(30, 12, pal.c("foliage", 4))
    cv.px(32, 12, pal.c("moss", 3))
    cv.px(31, 13, pal.c("foliage", 2))

    # 2d) Red-clay Hearth Brick Heat-Shield (x=51..77, y=2..17) & Cast-Iron Flue Pipe!
    cv.hline(51, 77, 2, pal.c("brick", 5))  # brick coping top
    for y in range(3, 17):
        is_m_h = (y % 3) == 2
        band = y // 3
        for x in range(51, 78):
            if x == 77:
                cv.px(x, y, pal.c("brick", 0))
                continue
            is_m_v = ((x + (4 if band % 2 else 0)) % 7) == 0
            if is_m_h or is_m_v:
                cv.px(x, y, pal.c("kinari", 2))
            else:
                hv = dhash(x, y, 701)
                cv.px(x, y, pal.c("brick", 4 if hv > 150 else (3 if hv > 55 else 2)))

    # Cylindrical cast-iron stove flue pipe rising at x=62..68, y=0..16
    for y in range(0, 17):
        cv.px(62, y, pal.c("kuro", 0))
        cv.px(63, y, pal.c("steel", 3))
        cv.px(64, y, pal.c("steel", 5))  # crisp cylindrical specular stripe
        cv.px(65, y, pal.c("kuro", 4))
        cv.px(66, y, pal.c("kuro", 2))
        cv.px(67, y, pal.c("kuro", 1))
        cv.px(68, y, pal.c("kuro", 0))
        # Cast shadow of flue pipe onto brick right side
        if y >= 3:
            cv.px(69, y, pal.c("brick", 1))
    # Forged steel pipe-joint collars at y=5 and y=11 + brass damper key
    for cy in (5, 11):
        cv.hline(61, 69, cy, pal.c("steel", 4))
        cv.px(63, cy, pal.c("steel", 6))
        cv.px(68, cy, pal.c("kuro", 2))
        cv.px(69, cy, pal.c("kuro", 1))
    cv.hline(69, 70, 8, pal.c("yellow", 4))  # brass flue damper key

    # --- 3. Left Zone: Honey-Oak Butcher-Block Counter, Cutting Board & Bread Loaf ---
    # 3/4 horizontal oak butcher-block surface (x=2..29, y=18..29 — 12px deep!)
    cv.wood_grain_h(3, 29, 18, 28, pal, "cedar", 5, seed=719, plank_h=2)
    cv.vline(2, 18, 30, pal.c("wood", 2))
    cv.hline(3, 29, 18, pal.c("cedar", 3))  # wall junction line
    cv.hline(3, 29, 29, pal.c("cedar", 6))  # front-top bevel highlight
    cv.hline(3, 29, 30, pal.c("cedar", 3))  # bullnose thickness
    cv.hline(3, 29, 31, pal.c("wood", 1))   # under-counter shadow

    # Maple cutting board on counter (x=5..16, y=20..27) + chef's knife + sliced tomato/herbs
    cv.rect(5, 20, 16, 26, pal.c("cream", 5))
    cv.hline(5, 16, 20, pal.c("cream", 6))
    cv.vline(5, 20, 26, pal.c("cream", 6))
    cv.hline(5, 16, 27, pal.c("cedar", 3))  # 1px board thickness + shadow
    cv.px(6, 23, pal.c("wood", 3))          # finger hole on left end of board
    # Sliced garden tomatoes & chopped herbs on board
    cv.rect(8, 21, 10, 23, pal.c("red", 4))
    cv.px(9, 22, pal.c("red", 5))
    cv.px(10, 23, pal.c("red", 2))
    cv.px(12, 21, pal.c("foliage", 5))
    cv.px(13, 22, pal.c("foliage", 4))
    cv.px(14, 21, pal.c("foliage", 3))
    cv.px(13, 23, pal.c("foliage", 5))
    # Steel chef's knife lying across bottom of cutting board (x=8..15, y=24..25)
    cv.hline(8, 12, 25, pal.c("steel", 6))
    cv.hline(9, 12, 24, pal.c("steel", 4))
    cv.hline(13, 15, 25, pal.c("darkwood", 2))  # riveted handle

    # Plump golden-crust artisan bread loaf on linen cloth (x=18..28, y=19..26)
    cv.rect(18, 23, 28, 26, pal.c("white", 5))  # folded cream/white bread cloth
    cv.hline(18, 28, 26, pal.c("coolwhite", 2))
    bread_rows = [
        "..oYYYYo..",  # y=19 golden scored crown
        ".oOYWWYOo.",  # y=20 flour-dusted score slashes
        "oOOOYWOOOd",  # y=21
        "oOOOOOOOOd",  # y=22 warm baked boule belly
        ".dooooood.",  # y=23 bottom crust
    ]
    cv.stamp_glyph(
        18,
        19,
        bread_rows,
        {
            "Y": pal.c("yellow", 4),
            "W": pal.c("cream", 6),
            "O": pal.c("orange", 4),
            "o": pal.c("orange", 3),
            "d": pal.c("floorwood", 2),
        },
    )

    # Oak Base Cabinetry under Butcher Block (x=3..29, y=32..45)
    cv.vline(2, 31, 44, pal.c("wood", 1))
    cv.rect(3, 32, 29, 44, pal.c("cedar", 3))
    # Left cabinet door (x=4..15, y=33..43)
    cv.frame_rect(4, 33, 15, 43, pal.c("wood", 2))
    cv.rect(5, 34, 14, 42, pal.c("cedar", 4))
    cv.hline(5, 14, 34, pal.c("cedar", 5))
    cv.px(13, 38, pal.c("yellow", 5))  # brass knob
    # Cheerful red-and-white gingham dish towel draped over cabinet rail (x=6..11, y=31..40)
    draw_gingham_rect(cv, pal, 6, 31, 11, 39, check_ramp="red", cell_size=2, vertical_shade=False)
    cv.hline(6, 11, 31, pal.c("white", 6))
    cv.vline(12, 32, 40, pal.c("wood", 2))  # towel shadow
    cv.hline(6, 11, 40, pal.c("cream", 5))  # fringed hem

    # Right 3-drawer stack (x=17..28, y=33..43)
    for dy0 in (33, 37, 41):
        dy1 = dy0 + 2
        cv.frame_rect(17, dy0, 28, dy1, pal.c("wood", 2))
        cv.hline(18, 27, dy0, pal.c("cedar", 5))
        cv.hline(18, 27, dy0 + 1, pal.c("cedar", 4))
        cv.hline(22, 23, dy0 + 1, pal.c("steel", 5))  # drawer cup pull

    # --- 4. Center Zone: White Ceramic Farmhouse Apron-Front Sink & Brass Faucet ---
    # 3/4 Porcelain Sink Rim & Recessed Basin (x=30..50, y=18..28)
    cv.rect(30, 18, 50, 28, pal.c("white", 6))
    cv.vline(30, 18, 34, pal.c("white", 1))
    cv.vline(50, 18, 34, pal.c("white", 0))
    cv.hline(31, 49, 18, pal.c("white", 5))

    # Recessed 3/4 sink basin interior (x=32..48, y=20..26)
    cv.frame_rect(32, 19, 48, 27, pal.c("coolwhite", 3))
    # Shaded north interior porcelain wall (y=20..22)
    cv.rect(33, 20, 47, 22, pal.c("coolwhite", 4))
    cv.hline(33, 47, 20, pal.c("coolwhite", 2))
    cv.px(40, 21, pal.c("steel", 3))  # overflow drain hole
    # Sparkling clean water & soap suds in basin bottom (y=23..26)
    for sy in range(23, 27):
        for sx in range(33, 48):
            if (sx + sy) % 5 == 0:
                cv.px(sx, sy, pal.c("glass", 6))
            else:
                cv.px(sx, sy, pal.c("glass", 5 if sy >= 25 else 4))
    # Fluffy white soap foam cluster & submerged ceramic dish edge
    cv.rect(34, 24, 37, 25, pal.c("white", 6))
    cv.px(38, 25, pal.c("white", 5))
    cv.hline(43, 46, 25, pal.c("white", 6))
    cv.hline(43, 46, 26, pal.c("blue", 4))

    # Vintage Brass Gooseneck Bridge Faucet Over Sink (x=36..44, y=12..19)
    cv.vline(37, 15, 18, pal.c("orange", 3))   # left hot pillar
    cv.vline(43, 15, 18, pal.c("orange", 2))   # right cold pillar
    cv.hline(37, 43, 16, pal.c("orange", 3))   # antique brass bridge bar
    cv.hline(37, 43, 17, pal.c("wood", 3))     # crisp lower contour against cream tile
    cv.hline(36, 38, 15, pal.c("yellow", 4))   # hot cross handle
    cv.px(37, 15, pal.c("red", 4))
    cv.hline(42, 44, 15, pal.c("yellow", 4))   # cold cross handle
    cv.px(43, 15, pal.c("blue", 4))
    # High-arc brass gooseneck spout curving forward at x=40..42, y=11..16
    cv.vline(39, 12, 16, pal.c("wood", 3))     # crisp bronze outer shadow edge
    cv.vline(40, 12, 16, pal.c("yellow", 4))
    cv.px(40, 11, pal.c("orange", 3))
    cv.px(41, 11, pal.c("yellow", 5))
    cv.px(42, 12, pal.c("orange", 3))
    cv.px(42, 13, pal.c("wood", 3))
    cv.px(42, 15, pal.c("glass", 5))           # glistening water droplet!

    # Protruding White Ceramic Farmhouse Apron Front (x=30..50, y=28..34)
    cv.hline(31, 49, 28, pal.c("white", 6))
    cv.rect(31, 29, 49, 33, pal.c("white", 5))
    cv.vline(31, 29, 33, pal.c("white", 6))
    cv.vline(49, 29, 33, pal.c("coolwhite", 3))
    # Classic inset porcelain apron panel molding
    cv.frame_rect(33, 30, 47, 32, pal.c("coolwhite", 3))
    cv.hline(34, 46, 31, pal.c("white", 6))
    cv.hline(30, 50, 34, pal.c("white", 1))    # soft porcelain lower contour

    # Under-sink double oak cabinet doors (x=30..50, y=35..44)
    cv.rect(30, 35, 50, 44, pal.c("cedar", 3))
    cv.hline(30, 50, 35, pal.c("wood", 2))     # shadow cast by protruding sink apron
    for dx1, dx2, knob_x in ((31, 39, 38), (41, 49, 42)):
        cv.frame_rect(dx1, 36, dx2, 43, pal.c("wood", 2))
        cv.rect(dx1 + 1, 37, dx2 - 1, 42, pal.c("cedar", 4))
        cv.px(knob_x, 39, pal.c("yellow", 5))

    # Continuous darkwood toe-kick under left & center oak cabinets (x=3..50, y=45)
    cv.hline(3, 50, 45, pal.c("darkwood", 1))

    # --- 5. Right Zone: Cast-Iron Woodstove Range, Glowing Firebox & Copper Kettle ---
    # 5a) 3/4 Cast-Iron Cooktop Surface (x=51..78, y=17..28 — 12px deep 3/4 iron deck!)
    cv.rect(52, 17, 77, 27, pal.c("kuro", 3))
    cv.hline(52, 77, 17, pal.c("steel", 4))    # rear polished iron lip
    cv.vline(51, 17, 28, pal.c("steel", 5))    # gleaming nickel-steel left rail
    cv.vline(78, 17, 28, pal.c("kuro", 0))     # soft iron right contour
    # Subtle brushed cast-iron cooktop sheen
    for sy in range(18, 27):
        for sx in range(52, 78):
            if (sx + sy * 2) % 7 == 0:
                cv.px(sx, sy, pal.c("kuro", 4))
            elif sx > 73:
                cv.px(sx, sy, pal.c("kuro", 2))
    # Polished brushed-steel front stove safety rail (y=27..28)
    cv.hline(51, 77, 27, pal.c("steel", 6))
    cv.hline(51, 78, 28, pal.c("steel", 3))
    cv.px(78, 28, pal.c("kuro", 0))

    # Left cast-iron burner eye with warm orange ember ring (x=54..61, y=21..25)
    burner_rows = [
        "..kkkk..",
        ".koSSok.",
        "kSSSSSSk",
        ".koSSok.",
        "..kkkk..",
    ]
    cv.stamp_glyph(
        54,
        21,
        burner_rows,
        {
            "k": pal.c("kuro", 1),
            "S": pal.c("kuro", 2),
            "o": pal.c("orange", 4),
        },
    )
    cv.px(57, 23, pal.c("steel", 4))  # lid lifter slot

    # Right burner: Plump Gleaming Copper Tea Kettle + Rising Steam! (x=63..75, y=13..25)
    # Crisp pixel steam puffs rising at spout x=63..64, y=13..16
    cv.px(63, 16, pal.c("white", 6))
    cv.px(62, 14, pal.c("white", 6))
    cv.px(63, 13, pal.c("white", 5))
    cv.px(61, 12, pal.c("cream", 6))

    kettle_rows = [
        "....kkkkk....",  # y=16 arched black iron handle top
        "...k..y..k...",  # y=17 brass lid knob
        "..k..oYo..k..",  # y=18 copper lid
        ".oo.oYYYo....",  # y=19 angled copper spout + upper shoulder
        "..ooOWWOOoo..",  # y=20 gleaming sunlit copper belly!
        "...oOWOOOOod.",  # y=21
        "...oOOOOOOdd.",  # y=22
        "...doooooodd.",  # y=23 rounded copper base
        "....kkkkkkk..",  # y=24 burner shadow
    ]
    cv.stamp_glyph(
        63,
        16,
        kettle_rows,
        {
            "k": pal.c("kuro", 1),
            "y": pal.c("yellow", 5),
            "Y": pal.c("yellow", 4),
            "W": pal.c("white", 6),
            "O": pal.c("orange", 4),
            "o": pal.c("orange", 3),
            "d": pal.c("brick", 2),
        },
    )

    # 5b) Cast-Iron Stove Front Body, Glowing Firebox & Side Oven (x=51..78, y=29..45)
    cv.rect(52, 29, 77, 43, pal.c("kuro", 2))
    cv.vline(51, 29, 44, pal.c("kuro", 0))
    cv.vline(78, 29, 44, pal.c("kuro", 0))
    cv.hline(52, 77, 29, pal.c("kuro", 1))

    # Glowing Firebox Door with Roaring Orange/Gold Hearth Fire! (x=54..66, y=31..39)
    cv.frame_rect(54, 31, 66, 39, pal.c("steel", 3))
    cv.hline(54, 66, 31, pal.c("steel", 4))
    fire_rows = [
        "rrOOOYOOrr.",  # y=32 upper embers & licking flame tips
        "rOOYYWYYOOr",  # y=33 roaring golden-orange flame
        "OOYWWWWWYOO",  # y=34 white-hot core
        "OYYYYWYYYYO",  # y=35
        "rOOOOOOOOOr",  # y=36 glowing wood coals
        "rrrooooorrr",  # y=37 ember bed
    ]
    cv.stamp_glyph(
        55,
        32,
        fire_rows,
        {
            "r": pal.c("red", 3),
            "o": pal.c("orange", 3),
            "O": pal.c("orange", 4),
            "Y": pal.c("yellow", 5),
            "W": pal.c("white", 6),
        },
    )
    # Cast-iron firebox grate bars in front of the roaring fire
    for gx in (57, 60, 63):
        cv.vline(gx, 32, 37, pal.c("kuro", 1))
    # Warm orange firelight reflected onto the projecting iron ash-lip at y=40!
    cv.hline(54, 66, 39, pal.c("orange", 3))
    cv.hline(55, 65, 40, pal.c("orange", 2))

    # Side Baking Oven Door with Brass Latch & Temperature Dial (x=68..76, y=31..39)
    cv.frame_rect(68, 31, 76, 39, pal.c("steel", 3))
    cv.rect(69, 32, 75, 38, pal.c("kuro", 3))
    # Round cream enamel thermometer gauge (x=71..73, y=33..35)
    cv.rect(71, 33, 73, 35, pal.c("cream", 6))
    cv.px(72, 34, pal.c("red", 3))
    # Brass oven door latch at x=69, y=35
    cv.px(69, 35, pal.c("yellow", 5))
    cv.px(70, 35, pal.c("yellow", 4))

    # Lower Ash Drawer & Cabriole Cast-Iron Stove Feet (y=41..45)
    cv.frame_rect(55, 41, 74, 43, pal.c("kuro", 1))
    cv.hline(56, 73, 42, pal.c("kuro", 3))
    cv.hline(63, 66, 42, pal.c("steel", 5))  # ash pan pull
    # Deep recessed shadow under stove body between cabriole feet (x=56..73, y=44)
    cv.hline(56, 73, 44, pal.c("kuro", 0))
    # Carved iron cabriole feet at left (x=52..55) and right (x=74..77), y=43..45
    cv.rect(52, 43, 55, 45, pal.c("kuro", 2))
    cv.px(52, 44, pal.c("steel", 4))
    cv.rect(74, 43, 77, 45, pal.c("kuro", 1))
    cv.px(75, 44, pal.c("steel", 3))

    cv.validate(pal)
    return cv


# ---------------------------------------------------------------------------
# SPRITE 6: fm-in-harvest-dining-table.png (4x3 = 64x48px)
# ---------------------------------------------------------------------------


def build_harvest_dining_table(pal: PaletteBank) -> PixelCanvas:
    """
    3/4 farmhouse oak dining table (floorwood/wood, 4x3 = 64x48px) draped with
    red-and-white gingham runner (red/white), steaming pumpkin soup tureen,
    golden lattice pie, overflowing harvest fruit bowl & 4 tucked wooden chairs
    clearly showing 3/4 wooden seats!
    """
    cv = PixelCanvas(64, 48)

    # --- 1. Cohesive Soft Ground Contact Shadow (y=39..46) ---
    cv.soft_contact_shadow(3, 60, 40, pal.c("kuro", 1), pal.c("pavement", 0), feather=3)
    cv.soft_contact_shadow(9, 54, 43, pal.c("kuro", 0), pal.c("kuro", 1), feather=3)
    cv.soft_contact_shadow(10, 53, 44, pal.c("kuro", 0), pal.c("kuro", 1), feather=3)
    cv.soft_contact_shadow(12, 51, 45, pal.c("kuro", 1), pal.c("pavement", 0), feather=4)

    # --- 2. Chairs #1 & #2: Two North (Back) Tucked Oak Chairs Showing 3/4 Seats! ---
    # Placed at x=16..27 and x=36..47, y=2..12 (with rear legs peeking at y=36..40)
    for cx0 in (16, 36):
        cx1 = cx0 + 11
        # Vertical chair stiles (cx0..cx0+1 and cx1-1..cx1, y=2..10)
        for y in range(2, 11):
            cv.px(cx0, y, pal.c("wood", 2))
            cv.px(cx0 + 1, y, pal.c("floorwood", 5))
            cv.px(cx1 - 1, y, pal.c("floorwood", 4))
            cv.px(cx1, y, pal.c("wood", 1))
        # Arched country crest rail (y=2..4)
        cv.hline(cx0 + 1, cx1 - 1, 2, pal.c("floorwood", 5))
        cv.hline(cx0 + 2, cx1 - 2, 1, pal.c("wood", 2))
        cv.hline(cx0 + 2, cx1 - 2, 2, pal.c("cedar", 6))
        cv.hline(cx0 + 1, cx1 - 1, 3, pal.c("floorwood", 4))
        cv.hline(cx0 + 2, cx1 - 2, 4, pal.c("wood", 2))
        # Three vertical turned spindles (y=5..8)
        for sp_x in (cx0 + 3, cx0 + 5, cx0 + 8):
            cv.vline(sp_x, 5, 8, pal.c("floorwood", 4))
        # VISIBLE 3/4 WOODEN SEAT tucked halfway under north table edge (y=8..11)!
        cv.rect(cx0 + 1, 8, cx1 - 1, 11, pal.c("floorwood", 4))
        cv.hline(cx0 + 1, cx1 - 1, 8, pal.c("cedar", 6))  # sunlit rear seat bevel
        cv.hline(cx0 + 1, cx1 - 1, 9, pal.c("floorwood", 5))
        cv.vline(cx0, 8, 11, pal.c("wood", 2))
        cv.vline(cx1, 8, 11, pal.c("wood", 1))
        # Rear chair legs peeking beneath the table apron (y=36..39)
        cv.vline(cx0 + 2, 36, 39, pal.c("darkwood", 2))
        cv.vline(cx1 - 2, 36, 39, pal.c("darkwood", 1))

    # --- 3. Chairs #3 & #4: Left & Right End Tucked Oak Chairs Showing Full 3/4 Seats! ---
    # Left Chair (x=2..11, y=13..39) & Right Chair (x=52..61, y=13..39)
    # 3a) Left Tucked Chair
    # Backrest posts & horizontal ladder slats (x=2..5, y=13..26)
    cv.vline(2, 14, 38, pal.c("wood", 1))
    cv.vline(3, 13, 38, pal.c("floorwood", 5))
    cv.vline(4, 13, 25, pal.c("floorwood", 3))
    cv.px(3, 12, pal.c("cedar", 6))  # post finial
    cv.px(5, 14, pal.c("cedar", 5))  # inner back post finial
    cv.vline(5, 15, 23, pal.c("wood", 3))
    for sy in (15, 19):
        cv.hline(3, 5, sy, pal.c("floorwood", 5))
        cv.hline(3, 5, sy + 1, pal.c("wood", 3))
    # Crisp 3/4 Contoured Wooden Seat (x=4..11, y=23..28 — 8x6px 3/4 seat plane!)
    cv.wood_grain_h(4, 10, 23, 27, pal, "floorwood", 4, seed=811, plank_h=2)
    cv.hline(4, 10, 23, pal.c("cedar", 6))      # sunlit north seat edge
    cv.hline(4, 10, 28, pal.c("floorwood", 5))  # front seat bevel
    cv.hline(4, 10, 29, pal.c("wood", 3))       # front seat apron
    # Cast shadow from table end overhang onto tucked right part of seat (x=9..10)
    cv.vline(9, 23, 28, pal.c("floorwood", 2))
    cv.vline(10, 23, 28, pal.c("wood", 2))
    # Front tucked chair leg & side stretcher (x=8..9, y=30..39)
    cv.vline(8, 30, 39, pal.c("floorwood", 4))
    cv.vline(9, 30, 39, pal.c("wood", 2))
    cv.hline(4, 8, 34, pal.c("wood", 3))

    # 3b) Right Tucked Chair (mirror at x=52..61, lit from top-left!)
    cv.vline(61, 14, 38, pal.c("wood", 0))
    cv.vline(60, 13, 38, pal.c("floorwood", 4))
    cv.vline(59, 13, 25, pal.c("floorwood", 3))
    cv.px(60, 12, pal.c("cedar", 5))
    cv.px(58, 14, pal.c("cedar", 5))
    cv.vline(58, 15, 23, pal.c("wood", 2))
    for sy in (15, 19):
        cv.hline(58, 60, sy, pal.c("floorwood", 4))
        cv.hline(58, 60, sy + 1, pal.c("wood", 2))
    # Crisp 3/4 Contoured Wooden Seat (x=53..59, y=23..28)
    cv.wood_grain_h(53, 59, 23, 27, pal, "floorwood", 4, seed=817, plank_h=2)
    cv.hline(53, 59, 23, pal.c("cedar", 5))
    cv.hline(53, 59, 28, pal.c("floorwood", 4))
    cv.hline(53, 59, 29, pal.c("wood", 2))
    # Cast shadow from right table overhang onto tucked left edge of seat (x=53..54)
    cv.vline(53, 23, 28, pal.c("wood", 1))
    cv.vline(54, 23, 28, pal.c("floorwood", 2))
    # Front tucked chair leg & side stretcher (x=54..55, y=30..39)
    cv.vline(54, 30, 39, pal.c("floorwood", 4))
    cv.vline(55, 30, 39, pal.c("wood", 1))
    cv.hline(55, 59, 34, pal.c("wood", 2))

    # --- 4. Farmhouse Oak Dining Table: 3/4 Tabletop, Apron & Turned Legs (x=10..53) ---
    # 4a) Turned Farmhouse Legs & Stretcher (drawn before front gingham drop)
    # Inner rear table legs (x=15..16 & x=47..48, y=35..41)
    cv.rect(15, 35, 16, 41, pal.c("darkwood", 2))
    cv.rect(47, 35, 48, 41, pal.c("darkwood", 1))
    # Low oak stretcher bar connecting legs (x=14..49, y=39..40)
    cv.hline(14, 49, 39, pal.c("wood", 3))
    cv.hline(14, 49, 40, pal.c("darkwood", 2))

    # Front turned oak legs (x=11..14 and x=49..52, y=33..44)
    for lx in (11, 49):
        for ly in range(33, 45):
            cv.px(lx + 0, ly, pal.c("wood", 1))
            cv.px(lx + 1, ly, pal.c("floorwood", 5 if ly not in (36, 42) else 3))
            cv.px(lx + 2, ly, pal.c("floorwood", 3 if ly not in (36, 42) else 2))
            cv.px(lx + 3, ly, pal.c("wood", 0 if lx == 49 else 1))
        # Turned bobbin ring accent at y=37 and y=43
        cv.hline(lx + 1, lx + 2, 37, pal.c("cedar", 6))
        cv.hline(lx + 1, lx + 2, 43, pal.c("cedar", 5))

    # Recessed front oak apron (x=14..49, y=33..35)
    cv.hline(14, 49, 33, pal.c("darkwood", 1))
    cv.hline(14, 49, 34, pal.c("wood", 3))
    cv.hline(14, 49, 35, pal.c("wood", 2))

    # 4b) Generous 3/4 Oak Tabletop (x=10..53, y=11..32 — 20px horizontal top plane!)
    cv.hline(11, 52, 11, pal.c("wood", 2))  # soft north tabletop contour
    cv.wood_grain_h(11, 52, 12, 29, pal, "floorwood", 4, seed=829, plank_h=4)
    cv.vline(10, 12, 31, pal.c("wood", 2))  # soft left contour
    cv.vline(53, 12, 31, pal.c("wood", 1))  # soft right contour
    # Staggered oak plank end-joints on exposed wood wings
    for jy, jx in ((13, 16), (17, 48), (21, 14), (25, 49)):
        cv.vline(jx, jy, jy + 2, pal.c("floorwood", 2))
    # Sunlit front-top arris (y=30) + molded tabletop edge (y=31..32)
    cv.hline(11, 52, 30, pal.c("cedar", 6))
    cv.hline(10, 53, 31, pal.c("floorwood", 3))
    cv.px(10, 31, pal.c("wood", 2))
    cv.px(53, 31, pal.c("wood", 0))
    cv.hline(11, 52, 32, pal.c("wood", 2))

    # --- 5. Red-and-White Gingham Table Runner (x=21..42, y=11..36) ---
    # Leaves 10px of warm oak planks visible on BOTH left (x=11..20) & right (x=43..52)!
    draw_gingham_rect(cv, pal, 21, 11, 42, 29, check_ramp="red", cell_size=2, vertical_shade=False)
    # Bright front fold crease at y=30
    for rx in range(21, 43):
        cv.px(rx, 30, pal.c("white", 6) if ((rx - 21) // 2) % 2 == 0 else pal.c("pink", 5))
    # Vertical draped gingham overhang down the front apron (y=31..35) + fringed hem (y=36)
    draw_gingham_rect(cv, pal, 21, 31, 42, 35, check_ramp="red", cell_size=2, vertical_shade=True)
    # Crisp stitched hem borders & subtle 1px cloth shadow onto oak tabletop/apron
    cv.vline(21, 12, 35, pal.c("red", 2))
    cv.vline(42, 12, 35, pal.c("red", 2))
    cv.vline(43, 12, 30, pal.c("floorwood", 2))
    cv.vline(43, 31, 35, pal.c("wood", 1))
    for rx in range(21, 43):
        if rx % 2 == 1:
            cv.px(rx, 36, pal.c("cream", 6))
        else:
            cv.px(rx, 35, pal.c("red", 1))

    # --- 6. Harvest Feast on the 3/4 Tabletop! ---
    # 6a) Subtle north & front ceramic place plates / spoons for lived-in richness
    for px0, py0 in ((19, 13), (41, 13)):
        cv.rect(px0, py0, px0 + 3, py0 + 1, pal.c("white", 6))
        cv.hline(px0, px0 + 3, py0 + 2, pal.c("coolwhite", 3))

    # 6b) CENTER (x=25..38, y=9..25): Steaming Glazed Ceramic Pumpkin Soup Tureen + Ladle!
    # Cast shadow of tureen on gingham runner
    cv.hline(27, 37, 25, pal.c("red", 1))
    tureen_rows = [
        "...wwwwwwww...",  # y=15 ceramic north rim
        "..wWOOOOOOWw..",  # y=16 golden-orange pumpkin soup surface
        ".wWOYYgYYYOWw.",  # y=17 cream swirl + parsley garnish!
        "hWOOOOOOOOOOWd",  # y=18 left/right ceramic loop handles + soup
        "hWWWWWWWWWWWWd",  # y=19 glazed front lip highlight
        ".bBBBBBBBBBBd.",  # y=20 warm terracotta/cream glazed belly
        ".bBWWWWWWWWBd.",  # y=21 painted cream band
        "..bBBBBBBBBd..",  # y=22
        "...dbbbbbbd...",  # y=23 footed base
        "....dddddd....",  # y=24 soft brick[1] contour
    ]
    cv.stamp_glyph(
        25,
        15,
        tureen_rows,
        {
            "w": pal.c("coolwhite", 4),
            "W": pal.c("white", 6),
            "h": pal.c("cream", 6),
            "O": pal.c("orange", 4),
            "Y": pal.c("yellow", 5),
            "g": pal.c("foliage", 4),
            "B": pal.c("brick", 4),
            "b": pal.c("brick", 3),
            "d": pal.c("brick", 1),
        },
    )
    # Wooden soup ladle handle resting out of the right side of the tureen (x=35..39, y=13..16)
    cv.px(35, 16, pal.c("cream", 5))
    cv.px(36, 15, pal.c("wood", 4))
    cv.px(37, 14, pal.c("floorwood", 5))
    cv.px(38, 13, pal.c("floorwood", 5))
    cv.px(39, 13, pal.c("wood", 2))
    # Delicate curling wisps of rising hot steam (y=8..14, binary alpha 255!)
    for sx, sy, s_idx in ((29, 13, 6), (28, 11, 6), (29, 9, 5), (33, 12, 6), (34, 10, 5), (32, 8, 5)):
        cv.px(sx, sy, pal.c("white", s_idx))

    # 6c) LEFT (x=12..22, y=18..26): Golden Lattice-Crust Harvest Pie on Ceramic Dish!
    cv.hline(13, 21, 26, pal.c("floorwood", 2))  # pie dish shadow on oak planks
    pie_rows = [
        "...yyyyy...",  # y=18 crimped golden top crust
        "..yYrYrYy..",  # y=19 lattice weave + ruby berry filling peek!
        ".yYrYyYrYy.",  # y=20
        "yYYyYrYyYYo",  # y=21
        "yYrYyYrYyYo",  # y=22
        "WWyyyyyyyWW",  # y=23 fluted white ceramic pie dish rim
        ".WWWWWWWWc.",  # y=24 ceramic dish belly
        "..ccccccc..",  # y=25 soft dish contour
    ]
    cv.stamp_glyph(
        12,
        18,
        pie_rows,
        {
            "Y": pal.c("yellow", 5),
            "y": pal.c("orange", 4),
            "o": pal.c("orange", 3),
            "r": pal.c("red", 3),
            "W": pal.c("white", 6),
            "c": pal.c("coolwhite", 2),
        },
    )

    # 6d) RIGHT (x=41..51, y=17..26): Abundant Harvest Fruit Bowl (Apples, Pears, Plums)!
    cv.hline(43, 50, 26, pal.c("floorwood", 2))  # bowl shadow on oak planks
    fruit_bowl_rows = [
        "....gRRy...",  # y=17 green leaf + crimson apple + golden pear tip
        "..RRWRYYp..",  # y=18 glossy apple + honey pear + plum
        ".mRRrYYPpp.",  # y=19 dark plums + apples + peaches
        ".mmrOOggpp.",  # y=20 orange peach + grape leaves
        ".cCCCCCCCCd",  # y=21 turned maple/wood bowl rim
        "..cCCCCCCd.",  # y=22 bowl belly
        "...ccCCdd..",  # y=23
        "....dddd...",  # y=24 footed base contour
    ]
    cv.stamp_glyph(
        41,
        17,
        fruit_bowl_rows,
        {
            "g": pal.c("foliage", 5),
            "R": pal.c("red", 4),
            "r": pal.c("red", 3),
            "W": pal.c("white", 6),
            "Y": pal.c("yellow", 5),
            "y": pal.c("yellow", 4),
            "O": pal.c("orange", 4),
            "P": pal.c("pink", 3),
            "p": pal.c("maple", 3),
            "m": pal.c("maple", 2),
            "C": pal.c("cedar", 5),
            "c": pal.c("cedar", 6),
            "d": pal.c("wood", 2),
        },
    )
    # Extra specular glints on fruit
    cv.px(47, 18, pal.c("white", 6))
    cv.px(43, 19, pal.c("pink", 4))

    # Two small front ceramic soup bowls ready for serving (x=23..26 & x=37..40, y=26..28)
    for bx0 in (23, 37):
        cv.hline(bx0, bx0 + 3, 26, pal.c("white", 6))
        cv.px(bx0 + 1, 26, pal.c("orange", 4))
        cv.px(bx0 + 2, 26, pal.c("yellow", 5))
        cv.hline(bx0, bx0 + 3, 27, pal.c("white", 5))
        cv.hline(bx0 + 1, bx0 + 2, 28, pal.c("coolwhite", 2))

    cv.validate(pal)
    return cv


# ---------------------------------------------------------------------------
# Batch Builder & CLI Entrypoint
# ---------------------------------------------------------------------------


SPRITE_BUILDERS = [
    ("fm-prop-preserve-jars-rack.png", (48, 48), build_preserve_jars_rack),
    ("fm-prop-doghouse-bowl.png", (32, 32), build_doghouse_bowl),
    ("fm-in-wall-cottage.png", (64, 48), build_wall_cottage),
    ("fm-in-wall-barn.png", (64, 48), build_wall_barn),
    ("fm-in-hearth-kitchen.png", (80, 48), build_hearth_kitchen),
    ("fm-in-harvest-dining-table.png", (64, 48), build_harvest_dining_table),
]


def generate_all(
    out_dir: Path = DEFAULT_OUT_DIR,
    palette_path: Path = DEFAULT_PALETTE_PATH,
    x4_dir: Optional[Path] = None,
) -> List[Path]:
    pal = PaletteBank(palette_path)
    out_dir.mkdir(parents=True, exist_ok=True)
    if x4_dir is not None:
        x4_dir.mkdir(parents=True, exist_ok=True)

    written: List[Path] = []
    for filename, expected_size, builder_fn in SPRITE_BUILDERS:
        canvas = builder_fn(pal)
        img = canvas.to_image()
        if img.size != expected_size:
            raise AssertionError(
                f"{filename}: size mismatch {img.size} != expected {expected_size}"
            )
        dest = out_dir / filename
        img.save(dest, format="PNG")
        written.append(dest)

        if x4_dir is not None:
            x4_dir.mkdir(parents=True, exist_ok=True)
            img_x4 = img.resize((img.width * 4, img.height * 4), Image.Resampling.NEAREST)
            x4_name = f"{Path(filename).stem}-x4.png" if x4_dir.resolve() == out_dir.resolve() else filename
            img_x4.save(x4_dir / x4_name, format="PNG")

        print(f"[G08 OK] {filename:34s} {img.width:2d}x{img.height:2d} -> {dest}")

    return written


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate G08 Cozy Farmhouse Interiors A (6 Gold Standard sprites)."
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help="Output directory for 1x PNGs (default: _stage_g08)",
    )
    parser.add_argument(
        "--palette",
        type=Path,
        default=DEFAULT_PALETTE_PATH,
        help="Path to locked farm-valley.json palette",
    )
    parser.add_argument(
        "--x4-dir",
        type=Path,
        default=None,
        help="Optional directory for 4x NEAREST preview PNGs",
    )
    return parser.parse_args(list(argv) if argv is not None else None)


def main() -> None:
    args = parse_args()
    generate_all(out_dir=args.out_dir, palette_path=args.palette, x4_dir=args.x4_dir)


if __name__ == "__main__":
    main()
