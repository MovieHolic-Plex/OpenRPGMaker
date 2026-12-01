#!/usr/bin/env python3
"""Gold Standard 1-Pass Pixel Art Generator — G23 (occult-zombie Sacred Tree, Vehicles & Ritual Props).

Target batch: `tiledata/occult-zombie/ogv2-w12` (ONLY 6 sprites)
Palette lock: `harness/object-gen-v2/palettes/occult-zombie.json`
  - palette_violations == 0
  - alpha_violations == 0 (strictly binary alpha 0 or 255)
  - pure_black_pixels == 0 (no #000000; material-colored [0] contours)

Gold Standard Anchors:
  - `harness/object-gen-v2/SKILL.md`
  - `harness/object-gen-v2/references/mc-prop-kr-porter-blue-r.png` (5x2 3/4 vehicle standard)
  - `harness/object-gen-v2/references/mc-c-city-tree-keyaki.png` (3x4 8-lobe zelkova standard)
  - `harness/object-gen-v2/references/mc-c-campus-aid-counter.png` (3/4 table & dense prop layout)

Generated Sprites (1x native pixel art):
  1. `oz-tree-sacred-dangsan.png`       (3x4 = 48x64px, `--urban-class tree-boulevard`)
     Ancient Korean Sacred Dangsan Zelkova Tree w/ 8 layered leaf clusters, straw geumjul,
     5-color silk ribbons (Obangsaek), gnarled roots & stone wish-cairn (doltap).
  2. `oz-veh-quarantine-ambulance.png`  (5x2 = 80x32px, `--urban-class truck-side`)
     Korean 119 / Disease-Control Quarantine Ambulance w/ 3/4 cab + high-roof box,
     green/yellow/red biohazard & 119 livery, red/blue LED lightbar, diagonal glass reflection.
  3. `oz-veh-police-barricade-car.png`  (4x2 = 64x32px, `--urban-class car-side`)
     Korean National Police Patrol Cruiser w/ white/navy body (59px width), yellow/blue
     side chevron stripe, rooftop red/blue LED lightbar, push-bar & rear barricade cone.
  4. `oz-prop-jangseung-totem-pair.png` (3x3 = 48x48px)
     Carved wooden Korean Guardian Totem Posts (Cheonhadaejanggun & Jihayeojanggun) w/
     3/4 hats, bulging eyes, fanged grins, cinnabar accents, sacred rope & stone cairn.
  5. `oz-prop-exorcism-ritual-table.png`(4x2 = 64x32px)
     Outdoor Korean Gut Exorcism Offering Table w/ 3/4 darkwood lacquer top, brass candlesticks,
     stacked pears/apples, steamed pig's head, rice bowl, shaman trident/bells & incense smoke.
  6. `oz-prop-talisman-sealed-well.png` (3x3 = 48x48px)
     Cursed Haunted Stone Well w/ 3/4 mossy circular fieldstone wall, heavy crisscrossed
     timber planks, rusted iron chains & padlock, and yellow-red paper talismans.
"""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

from PIL import Image

Color = tuple[int, int, int, int]
RGB = tuple[int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
DEFAULT_STAGE_DIR = REPO_ROOT / "tiledata" / "occult-zombie" / "ogv2-w12" / "_stage_g23"


# =============================================================================
# Locked Palette Loader & Ramp Accessors
# =============================================================================


class FablePalette:
    """Strictly locked color lookup against `palettes/occult-zombie.json`."""

    def __init__(self, palette_path: Path = DEFAULT_PALETTE_PATH) -> None:
        raw = json.loads(palette_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[Color]] = {}
        self.allowed_rgb: set[RGB] = set()
        for ramp_name, hex_list in raw["ramps"].items():
            parsed: list[Color] = []
            for hx in hex_list:
                s = hx.strip()
                r = int(s[1:3], 16)
                g = int(s[3:5], 16)
                b = int(s[5:7], 16)
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"Pure black #000000 forbidden in ramp {ramp_name}")
                parsed.append((r, g, b, 255))
                self.allowed_rgb.add((r, g, b))
            self.ramps[ramp_name] = parsed

    def c(self, ramp: str, idx: int) -> Color:
        """Return RGBA color `(r, g, b, 255)` from named ramp and step index."""
        arr = self.ramps[ramp]
        if idx < 0 or idx >= len(arr):
            raise IndexError(f"Ramp {ramp!r} index {idx} out of range 0..{len(arr) - 1}")
        return arr[idx]

    def ramp(self, name: str) -> list[Color]:
        """Return full list of RGBA steps for a named material ramp."""
        return list(self.ramps[name])


# =============================================================================
# Pixel Canvas & Crisp 1x Drawing Primitives (Zero Anti-Aliasing)
# =============================================================================


class PixelCanvas:
    """Integer-grid RGBA pixel canvas guaranteeing binary alpha (0 or 255)."""

    def __init__(self, width: int, height: int, pal: FablePalette) -> None:
        if width <= 0 or height <= 0 or width % 16 != 0 or height % 16 != 0:
            raise ValueError(f"Invalid sprite dimensions {width}x{height}; must be positive multiples of 16")
        self.w = width
        self.h = height
        self.pal = pal
        self.px: list[list[Color]] = [[TRANSPARENT for _ in range(width)] for _ in range(height)]

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def get(self, x: int, y: int) -> Color:
        if not self.in_bounds(x, y):
            return TRANSPARENT
        return self.px[y][x]

    def is_opaque(self, x: int, y: int) -> bool:
        return self.in_bounds(x, y) and self.px[y][x][3] == 255

    def put(self, x: int, y: int, color: Color) -> None:
        """Plot a single opaque or transparent pixel safely within canvas bounds."""
        if not self.in_bounds(x, y):
            return
        if color[3] == 0:
            self.px[y][x] = TRANSPARENT
            return
        if color[3] != 255:
            raise ValueError(f"Alpha violation at ({x}, {y}): {color}")
        rgb = (color[0], color[1], color[2])
        if rgb not in self.pal.allowed_rgb:
            raise ValueError(f"Palette violation at ({x}, {y}): {rgb}")
        self.px[y][x] = color

    def put_rc(self, x: int, y: int, ramp: str, idx: int) -> None:
        """Shorthand to plot `pal.c(ramp, idx)` at `(x, y)`."""
        self.put(x, y, self.pal.c(ramp, idx))

    def put_under(self, x: int, y: int, color: Color) -> None:
        """Plot pixel only if `(x, y)` is currently transparent."""
        if self.in_bounds(x, y) and self.px[y][x][3] == 0:
            self.put(x, y, color)

    def clear_pixel(self, x: int, y: int) -> None:
        if self.in_bounds(x, y):
            self.px[y][x] = TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, color: Color) -> None:
        """Draw inclusive horizontal span `x0..x1` at row `y`."""
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put(x, y, color)

    def hline_under(self, x0: int, x1: int, y: int, color: Color) -> None:
        """Draw inclusive horizontal span `x0..x1` only on transparent pixels."""
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put_under(x, y, color)

    def vline(self, x: int, y0: int, y1: int, color: Color) -> None:
        """Draw inclusive vertical span `y0..y1` at column `x`."""
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.put(x, y, color)

    def fill_rect(self, x0: int, y0: int, x1: int, y1: int, color: Color) -> None:
        """Fill inclusive rectangle `[x0..x1] x [y0..y1]`."""
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, color)

    def stroke_rect(self, x0: int, y0: int, x1: int, y1: int, color: Color) -> None:
        """Stroke 1px inclusive rectangle perimeter with material contour."""
        self.hline(x0, x1, y0, color)
        self.hline(x0, x1, y1, color)
        self.vline(x0, y0, y1, color)
        self.vline(x1, y0, y1, color)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: Color) -> None:
        """Integer Bresenham line with zero anti-aliasing."""
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        cx, cy = x0, y0
        while True:
            self.put(cx, cy, color)
            if cx == x1 and cy == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                cx += sx
            if e2 <= dx:
                err += dx
                cy += sy

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, color: Color) -> None:
        """Fill crisp integer-grid ellipse without anti-aliased edge alpha."""
        x_min = int(math.floor(cx - rx - 1))
        x_max = int(math.ceil(cx + rx + 1))
        y_min = int(math.floor(cy - ry - 1))
        y_max = int(math.ceil(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / max(rx, 0.001)
                ny = (y - cy) / max(ry, 0.001)
                if nx * nx + ny * ny <= 1.0:
                    self.put(x, y, color)

    def fill_ellipse_under(self, cx: float, cy: float, rx: float, ry: float, color: Color) -> None:
        """Fill ellipse only on currently transparent pixels."""
        x_min = int(math.floor(cx - rx - 1))
        x_max = int(math.ceil(cx + rx + 1))
        y_min = int(math.floor(cy - ry - 1))
        y_max = int(math.ceil(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / max(rx, 0.001)
                ny = (y - cy) / max(ry, 0.001)
                if nx * nx + ny * ny <= 1.0:
                    self.put_under(x, y, color)

    def to_image(self) -> Image.Image:
        """Convert integer canvas into a Pillow RGBA image."""
        im = Image.new("RGBA", (self.w, self.h), TRANSPARENT)
        flat: list[Color] = [px for row in self.px for px in row]
        im.putdata(flat)
        return im

    def save(self, out_path: Path, also_x4: bool = False) -> None:
        """Write 1x PNG (and optional 4x nearest-neighbor preview)."""
        out_path.parent.mkdir(parents=True, exist_ok=True)
        im = self.to_image()
        im.save(out_path, format="PNG")
        if also_x4:
            x4_path = out_path.with_name(f"{out_path.stem}-x4.png")
            im.resize((self.w * 4, self.h * 4), resample=Image.Resampling.NEAREST).save(x4_path, format="PNG")


# =============================================================================
# Shared Deterministic Hash & Material Helpers
# =============================================================================


def _hash2d(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer hash in `0..255` for clustered pixel textures."""
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) >> 24) & 0xFF


def draw_grounded_shadow_spans(
    cv: PixelCanvas,
    spans: Sequence[tuple[int, int, int]],
    outer_color: Color,
    inner_color: Color,
) -> None:
    """Draw a 2-step soft grounded contact shadow from `(y, x0, x1)` spans."""
    for y, x0, x1 in spans:
        cv.hline_under(x0, x1, y, outer_color)
        if x1 - x0 >= 4:
            cv.hline(x0 + 2, x1 - 2, y, inner_color)
    if len(spans) >= 2:
        y_top, tx0, tx1 = spans[0]
        cv.hline(tx0, tx1, y_top, outer_color)
        y_bot, bx0, bx1 = spans[-1]
        cv.hline(bx0, bx1, y_bot, outer_color)


def draw_vehicle_wheel_3q(
    cv: PixelCanvas,
    pal: FablePalette,
    cx: int,
    cy: int,
    arch_color: Color | None = None,
    alloy_style: str = "ambulance",
) -> None:
    """Sculpt a 9x9 / 10x9 3/4 vehicle wheel anchored to `mc-prop-kr-porter-blue-r.png`."""
    tire_dark = pal.c("kuro", 0)
    tire_mid = pal.c("kuro", 1)
    tire_hi = pal.c("kuro", 2)
    rim_dark = pal.c("steel", 1)
    rim_mid = pal.c("steel", 3)
    rim_lit = pal.c("steel", 5)
    rim_spec = pal.c("steel", 6)

    # Recessed dark wheel arch halo (1px above/around upper tire)
    if arch_color is not None:
        cv.hline(cx - 3, cx + 3, cy - 5, arch_color)
        cv.hline(cx - 4, cx + 4, cy - 4, arch_color)
        cv.put(cx - 5, cy - 3, arch_color)
        cv.put(cx + 5, cy - 3, arch_color)
        cv.put(cx - 5, cy - 2, arch_color)
        cv.put(cx + 5, cy - 2, arch_color)

    # Outer rubber tire silhouette (radius ~4.4px -> 9px tall: cy-4 .. cy+4)
    row_spans = {
        -4: (-2, 2),
        -3: (-3, 3),
        -2: (-4, 4),
        -1: (-4, 4),
        0: (-4, 4),
        1: (-4, 4),
        2: (-4, 4),
        3: (-3, 3),
        4: (-2, 2),
    }
    for dy, (dx0, dx1) in row_spans.items():
        for dx in range(dx0, dx1 + 1):
            if dy in (-4, 4) or dx in (dx0, dx1):
                col = tire_dark
            elif dx <= -2 and dy <= 0:
                col = tire_hi
            else:
                col = tire_mid
            cv.put(cx + dx, cy + dy, col)

    # Inner hubcap / alloy wheel (5x5 inside cy-2 .. cy+2)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) == 2 and abs(dy) == 2:
                continue
            cv.put(cx + dx, cy + dy, rim_mid)

    if alloy_style == "ambulance":
        # Heavy-duty 5-lug ambulance steel rim w/ bright upper-left highlight
        cv.put(cx - 1, cy - 2, rim_spec)
        cv.put(cx, cy - 2, rim_lit)
        cv.put(cx - 2, cy - 1, rim_spec)
        cv.put(cx - 1, cy - 1, rim_lit)
        cv.put(cx, cy, rim_dark)
        cv.put(cx + 1, cy + 1, rim_dark)
        cv.put(cx + 1, cy - 1, rim_lit)
        cv.put(cx - 1, cy + 1, rim_lit)
    else:
        # 5-spoke silver cruiser alloy rim
        cv.put(cx, cy, rim_dark)
        cv.put(cx - 1, cy - 2, rim_spec)
        cv.put(cx + 1, cy - 1, rim_lit)
        cv.put(cx - 2, cy, rim_spec)
        cv.put(cx + 2, cy, rim_lit)
        cv.put(cx - 1, cy + 2, rim_lit)
        cv.put(cx + 1, cy + 1, rim_dark)
        cv.put(cx - 1, cy - 1, rim_lit)


def draw_paper_talisman(
    cv: PixelCanvas,
    pal: FablePalette,
    x0: int,
    y0: int,
    w: int,
    h: int,
    seed: int = 0,
    peel_bottom_right: bool = False,
) -> None:
    """Draw a Korean yellow `주사 부적` paper talisman with crimson cinnabar sigils."""
    y_edge = pal.c("yellow", 1)
    y_shade = pal.c("yellow", 3)
    y_mid = pal.c("yellow", 4)
    y_lit = pal.c("yellow", 5)
    r_dark = pal.c("red", 2)
    r_bright = pal.c("red", 3)

    for dy in range(h):
        for dx in range(w):
            if peel_bottom_right and dx == w - 1 and dy == h - 1:
                continue
            if dy == 0 and dx < w - 1:
                col = y_lit
            elif dx == w - 1 or dy == h - 1:
                col = y_shade
            else:
                col = y_mid if ((dx + dy + seed) % 3 != 0) else y_lit
            cv.put(x0 + dx, y0 + dy, col)

    # Top red header bar + vertical cinnabar talisman strokes
    if w >= 3 and h >= 4:
        cv.hline(x0 + 1 if w >= 4 else x0, x0 + w - 2 if w >= 4 else x0 + w - 1, y0 + 1, r_bright)
        mid_x = x0 + w // 2
        for sy in range(y0 + 2, y0 + h - 1):
            if (sy + seed) % 2 == 0:
                cv.put(mid_x, sy, r_dark)
            elif w >= 4:
                cv.put(x0 + 1, sy, r_bright)
                if w >= 5:
                    cv.put(x0 + w - 2, sy, r_dark)
        cv.put(x0, y0 + h - 1, y_edge)


# =============================================================================
# 1. oz-tree-sacred-dangsan.png (3x4 = 48x64px, `--urban-class tree-boulevard`)
# =============================================================================


@dataclass(frozen=True)
class ZelkovaClusterSpec:
    cx: int
    cy: int
    rx: int
    ry: int
    light_bias: int  # -1 = deep underside/back, 0 = mid lobe, +1 = sunlit upper lobe
    seed: int


def _draw_zelkova_leaf_tuft(
    cv: PixelCanvas,
    cx: int,
    cy: int,
    w: int,
    h: int,
    c_main: Color,
    c_hi: Color | None,
    c_sh: Color | None,
) -> None:
    """Stamp an organic 2-5px zelkova leaf tuft (never a smooth circle)."""
    for dy in range(h):
        for dx in range(w):
            # Clip opposing corners on larger tufts for diagonal leaf clustering
            if w >= 3 and h >= 3 and ((dx == 0 and dy == h - 1) or (dx == w - 1 and dy == 0)):
                continue
            px = cx + dx - w // 2
            py = cy + dy - h // 2
            if c_hi is not None and dx == 0 and dy == 0:
                cv.put(px, py, c_hi)
            elif c_sh is not None and dx == w - 1 and dy == h - 1:
                cv.put(px, py, c_sh)
            else:
                cv.put(px, py, c_main)


def _sculpt_zelkova_lobe(
    cv: PixelCanvas,
    pal: FablePalette,
    spec: ZelkovaClusterSpec,
) -> None:
    """Sculpt one multi-tufted zelkova foliage lobe (`mc-c-city-tree-keyaki.png` standard)."""
    f0 = pal.c("foliage", 0)  # #0e2024 deepest leaf contour / pocket
    f1 = pal.c("foliage", 1)  # #163428 cool shadow recess
    f2 = pal.c("foliage", 2)  # #204c2c lower-mid leaf pocket
    f3 = pal.c("foliage", 3)  # #2f6a36 rich mid zelkova green
    f4 = pal.c("foliage", 4)  # #4b8c3c warm sunlit mid-green
    f5 = pal.c("foliage", 5)  # #73b83e bright crown leaf tuft
    f6 = pal.c("foliage", 6)  # #a4d468 sparse top-left leaf tip
    g3 = pal.c("green", 3)    # #3c9858 lush keyaki emerald
    g4 = pal.c("green", 4)    # #68bc74 keyaki sunlit leaf cluster
    m1 = pal.c("midori", 1)   # #1c3638 cool blue-green shadow

    # 1. Irregular jagged outer leaf-cluster mask (scalloped by angular harmonic + hash)
    mask: set[tuple[int, int]] = set()
    for y in range(spec.cy - spec.ry - 2, spec.cy + spec.ry + 3):
        for x in range(spec.cx - spec.rx - 2, spec.cx + spec.rx + 3):
            if not cv.in_bounds(x, y):
                continue
            dx = (x - spec.cx) / max(spec.rx, 1.0)
            dy = (y - spec.cy) / max(spec.ry, 1.0)
            ang = math.atan2(dy, dx)
            # 7-scallop leaf-tuft perimeter modulation so silhouette has 2-4px leaf serrations
            scallop = 0.14 * math.sin(ang * 7.0 + spec.seed * 0.7) + 0.08 * math.cos(ang * 11.0 - spec.seed)
            dist2 = dx * dx + dy * dy
            if dist2 <= (1.0 + scallop) ** 2:
                mask.add((x, y))

    # 2. Base recess & cool underside separation so each lobe stands apart from lobes behind it
    for x, y in mask:
        has_missing_nb = any((x + ox, y + oy) not in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        rel_x = (x - spec.cx) / max(spec.rx, 1.0)
        rel_y = (y - spec.cy) / max(spec.ry, 1.0)
        if has_missing_nb:
            # Outer perimeter: dark leaf contour on bottom/right & lobe overhang, mid-dark on sunlit top-left
            if rel_y > 0.25 or rel_x > 0.45 or spec.light_bias < 0:
                cv.put(x, y, f0)
            elif (_hash2d(x, y, spec.seed) % 3) == 0:
                cv.put(x, y, f0)
            else:
                cv.put(x, y, f1)
        else:
            if spec.light_bias < 0:
                cv.put(x, y, f1 if (rel_y < 0.05 and rel_x < 0.25) else f0)
            elif rel_y > 0.38 or rel_x > 0.50:
                cv.put(x, y, f1 if (_hash2d(x, y, spec.seed + 5) % 4 != 0) else m1)
            elif rel_y > 0.05 or rel_x > 0.20:
                cv.put(x, y, f2)
            else:
                cv.put(x, y, f3)

    if spec.light_bias < 0:
        # Underside skirt gets clustered 3-4px cool leaf tufts (zero diagonal stripe artifacts!)
        for tx, ty, tw, th, mc, hc in (
            (spec.cx - 12, spec.cy - 1, 4, 3, f1, f2),
            (spec.cx - 7, spec.cy, 4, 2, m1, f2),
            (spec.cx - 2, spec.cy - 1, 4, 3, f1, f2),
            (spec.cx + 3, spec.cy, 4, 2, m1, f1),
            (spec.cx + 8, spec.cy - 1, 4, 3, f1, f2),
            (spec.cx + 12, spec.cy, 3, 2, m1, f1),
        ):
            _draw_zelkova_leaf_tuft(cv, tx, ty, tw, th, mc, hc, f0)
        return

    # 3. Stamp overlapping 2-5px zelkova leaf tufts from lower-right mid-tones up to top-left sunlit crown
    mid_offsets = [
        (-spec.rx + 4, 2, 4, 3),
        (-spec.rx // 2, 3, 4, 3),
        (0, 2, 5, 3),
        (spec.rx // 2 - 1, 1, 4, 3),
        (spec.rx - 4, 0, 3, 3),
        (-spec.rx + 3, -1, 4, 3),
        (-2, -1, 5, 3),
        (spec.rx // 2, -2, 4, 3),
    ]
    for ox, oy, tw, th in mid_offsets:
        tx, ty = spec.cx + ox, spec.cy + oy
        if (tx, ty) in mask:
            _draw_zelkova_leaf_tuft(cv, tx, ty, tw, th, f3, g3, f1)

    lit_offsets = [
        (-spec.rx + 4, -spec.ry // 2 + 1, 4, 3),
        (-spec.rx // 2, -spec.ry // 2, 5, 3),
        (0, -spec.ry // 2 + 1, 4, 3),
        (spec.rx // 2 - 2, -spec.ry // 2 + 2, 3, 2),
        (-spec.rx // 3, -spec.ry + 3, 4, 3),
        (2, -spec.ry + 3, 3, 2),
    ]
    for idx, (ox, oy, tw, th) in enumerate(lit_offsets):
        tx, ty = spec.cx + ox, spec.cy + oy
        if (tx, ty) in mask:
            main_c = g3 if idx % 2 == 0 else f4
            hi_c = g4 if spec.light_bias == 0 else f5
            _draw_zelkova_leaf_tuft(cv, tx, ty, tw, th, main_c, hi_c, f2)

    # 4. Crisp top-left crown tuft highlights (2-3px clusters, never 1px salt noise)
    if spec.light_bias > 0:
        crown_tufts = [
            (spec.cx - spec.rx // 2 + 1, spec.cy - spec.ry + 3, 3, 2, g4, f6),
            (spec.cx - 2, spec.cy - spec.ry + 2, 3, 2, f5, f6),
            (spec.cx - spec.rx + 5, spec.cy - 2, 3, 2, g4, f5),
        ]
        for tx, ty, tw, th, mc, hc in crown_tufts:
            if (tx, ty) in mask:
                _draw_zelkova_leaf_tuft(cv, tx, ty, tw, th, mc, hc, g3)


def _draw_fluttering_silk_ribbon(
    cv: PixelCanvas,
    x_top: int,
    y_top: int,
    length: int,
    ramp_colors: Sequence[Color],
    sway_dir: int = 1,
) -> None:
    """Draw a 2-3px wide fluttering Korean shamanic silk ribbon (`오방색 천`)."""
    c_dark, c_mid, c_lit, c_hi = ramp_colors[0], ramp_colors[1], ramp_colors[2], ramp_colors[3]
    # Top knot wrapped around branch/rope
    cv.put(x_top, y_top, c_hi)
    cv.put(x_top + 1, y_top, c_mid)
    for dy in range(1, length):
        shift = (dy // 3) * sway_dir
        rx = x_top + shift
        ry = y_top + dy
        if dy == length - 1:
            # Swallowtail / tapered fluttering silk tip
            cv.put(rx, ry, c_mid)
            cv.put(rx + 1, ry - 1, c_dark)
        elif dy % 3 == 1:
            cv.put(rx, ry, c_hi)
            cv.put(rx + 1, ry, c_lit)
        elif dy % 3 == 2:
            cv.put(rx, ry, c_lit)
            cv.put(rx + 1, ry, c_mid)
        else:
            cv.put(rx, ry, c_mid)
            cv.put(rx + 1, ry, c_dark)


def build_oz_tree_sacred_dangsan(pal: FablePalette) -> PixelCanvas:
    """Build `oz-tree-sacred-dangsan.png` (48x64px, `--urban-class tree-boulevard`)."""
    cv = PixelCanvas(48, 64, pal)

    # 1. Grounded 2-step scalloped shadow embracing ancient roots (left) & stone cairn (right)
    shadow_spans = [
        (55, 11, 41),
        (56, 8, 43),
        (57, 6, 45),
        (58, 6, 45),
        (59, 8, 44),
        (60, 11, 42),
        (61, 15, 38),
    ]
    draw_grounded_shadow_spans(cv, shadow_spans, pal.c("asphalt", 1), pal.c("asphalt", 0))

    # Moss & fallen zelkova leaf clusters around the root bed
    for mx, my, mi in ((9, 56, 2), (10, 56, 3), (26, 57, 2), (27, 58, 3), (42, 57, 2), (14, 59, 1)):
        cv.put_rc(mx, my, "moss", mi)

    # 2. Ancient gnarled zelkova trunk, spreading Y-boughs & muscular buttress roots (y=31..58)
    w0 = pal.c("wood", 0)
    w1 = pal.c("wood", 1)
    w2 = pal.c("wood", 2)
    w3 = pal.c("wood", 3)
    w4 = pal.c("wood", 4)
    w5 = pal.c("wood", 5)
    dw0 = pal.c("darkwood", 0)
    dw1 = pal.c("darkwood", 1)
    dw2 = pal.c("darkwood", 2)
    cd4 = pal.c("cedar", 4)

    # Spreading upper boughs reaching into the underside canopy (y=31..39)
    # Left bough (x=9..18), center trunk crown (x=17..24), right bough (x=23..34)
    bough_rows: dict[int, list[tuple[int, int]]] = {
        32: [(10, 14), (18, 23), (27, 32)],
        33: [(10, 15), (18, 23), (26, 32)],
        34: [(11, 16), (17, 24), (25, 31)],
        35: [(12, 17), (17, 24), (24, 30)],
        36: [(13, 28)],
        37: [(14, 27)],
        38: [(14, 26)],
        39: [(15, 26)],
    }
    for y, segs in bough_rows.items():
        for sx0, sx1 in segs:
            for x in range(sx0, sx1 + 1):
                if x == sx0 or x == sx1:
                    cv.put(x, y, w0)
                elif x <= sx0 + 2:
                    cv.put(x, y, w4 if (x + y) % 2 == 0 else w3)
                elif x >= sx1 - 2:
                    cv.put(x, y, dw2)
                else:
                    cv.put(x, y, w2 if (x * 3 + y) % 4 != 0 else dw1)

    # Main gnarled trunk waist & flaring buttress roots (y=40..58)
    trunk_spans: dict[int, tuple[int, int]] = {
        40: (15, 25),
        41: (15, 25),
        42: (15, 25),
        43: (15, 25),
        44: (15, 25),
        45: (14, 26),
        46: (14, 26),
        47: (14, 26),
        48: (13, 27),
        49: (13, 27),
        50: (12, 27),
        51: (11, 28),
        52: (11, 28),
        53: (10, 28),
        54: (9, 29),
        55: (8, 29),
        56: (8, 28),
        57: (9, 26),
    }
    for y, (tx0, tx1) in trunk_spans.items():
        for x in range(tx0, tx1 + 1):
            # Carve notched gaps at bottom between root toes (y=56..57)
            if y == 57 and x in (14, 15, 21, 22):
                continue
            if y == 56 and x in (15, 21):
                cv.put(x, y, dw0)
                continue
            if x == tx0 or x == tx1:
                cv.put(x, y, w0 if x == tx0 else dw0)
            elif x <= tx0 + 2:
                cv.put(x, y, cd4 if (y % 3 == 0 and x == tx0 + 1) else w4)
            elif x <= tx0 + 4:
                cv.put(x, y, w3 if (x + y) % 3 != 0 else w4)
            elif x == 19 and 46 <= y <= 53:
                # Deep vertical bark furrow
                cv.put(x, y, dw1)
            elif x <= tx1 - 3:
                cv.put(x, y, w2 if (x + y) % 2 == 0 else w3)
            else:
                cv.put(x, y, dw2 if y < 52 else dw1)

    # Ancient hollow spirit-knot on trunk (x=19..21, y=47..49)
    cv.fill_rect(19, 47, 21, 49, dw0)
    cv.put(20, 48, pal.c("ink", 0))
    cv.put(18, 47, w4)
    cv.put(18, 48, w5)

    # Root ridge highlights gripping the earth
    cv.line(13, 50, 9, 56, w4)
    cv.line(14, 51, 10, 56, w5)
    cv.line(18, 51, 17, 57, w4)
    cv.line(23, 51, 25, 56, w3)

    # 3. 3/4 Conical Korean Stone Wish-Cairn (`돌탑`, x=27..43, y=39..58) at right root base
    cairn_stones: list[tuple[int, int, int, int, int]] = [
        # Base tier (y=54..58)
        (27, 55, 31, 58, 3),
        (31, 55, 36, 58, 4),
        (36, 55, 40, 58, 3),
        (40, 55, 43, 58, 2),
        # Tier 2 (y=52..55)
        (28, 52, 32, 55, 4),
        (32, 52, 36, 55, 5),
        (36, 52, 40, 55, 3),
        (39, 52, 42, 55, 2),
        # Tier 3 (y=49..52)
        (29, 49, 33, 52, 4),
        (33, 49, 37, 52, 5),
        (37, 49, 41, 52, 3),
        # Tier 4 (y=46..49)
        (31, 46, 35, 49, 5),
        (35, 46, 39, 49, 4),
        (38, 47, 40, 49, 2),
        # Tier 5 (y=43..46)
        (32, 43, 36, 46, 5),
        (35, 43, 38, 46, 3),
        # Finial balanced wish-stone (y=39..43)
        (34, 39, 36, 43, 5),
    ]
    st0 = pal.c("stone", 0)
    for sx0, sy0, sx1, sy1, hi_idx in cairn_stones:
        for y in range(sy0, sy1 + 1):
            for x in range(sx0, sx1 + 1):
                # Round top-left and top-right cobble corners for natural river-stone curvature
                if y == sy0 and (x == sx0 or x == sx1) and (sx1 - sx0 >= 3):
                    continue
                if x == sx0 or x == sx1 or y == sy0 or y == sy1:
                    if y == sy0 and sx0 < x < sx1:
                        cv.put_rc(x, y, "stone", min(6, hi_idx + 1))
                    else:
                        cv.put(x, y, st0)
                elif x == sx0 + 1:
                    cv.put_rc(x, y, "stone", hi_idx)
                elif x == sx1 - 1:
                    cv.put_rc(x, y, "stone", max(1, hi_idx - 2))
                else:
                    cv.put_rc(x, y, "stone", max(2, hi_idx - 1))

    # Moss tucked into cairn crevices
    for mx, my, mi in ((30, 55, 3), (31, 55, 4), (38, 52, 2), (39, 52, 3), (33, 46, 3)):
        cv.put_rc(mx, my, "moss", mi)

    # Paper talisman pasted on middle cairn boulder (x=35..37, y=48..52)
    draw_paper_talisman(cv, pal, 35, 48, 3, 5, seed=3)

    # Small stone altar ledge w/ brass water bowl & burning white wish-candle (x=28..33, y=49..56)
    # Brass offering bowl at (31..33, 54..55)
    cv.hline(31, 33, 54, pal.c("white", 6))
    cv.hline(31, 33, 55, pal.c("yellow", 4))
    cv.put_rc(33, 55, "yellow", 2)
    # Lit white ritual candle at x=29..30, y=50..54
    cv.fill_rect(29, 51, 30, 54, pal.c("white", 6))
    cv.vline(30, 51, 54, pal.c("white", 4))
    cv.put_rc(29, 49, "orange", 4)
    cv.put_rc(29, 50, "yellow", 5)

    # 4. Sacred Straw Rope `금줄` wrapped around ancient trunk + connecting line to cairn
    st_dark = pal.c("straw", 0)
    st_mid = pal.c("straw", 2)
    st_lit = pal.c("straw", 4)
    st_hi = pal.c("straw", 5)
    for ry in (41, 42, 43):
        cv.put(14, ry, st_dark)
        cv.put(26, ry, st_dark)
        for rx in range(15, 26):
            if ry == 41:
                col = st_hi if rx % 2 == 0 else st_lit
            elif ry == 42:
                col = st_lit if (rx + 1) % 2 == 0 else st_mid
            else:
                col = st_dark if rx % 3 == 0 else st_mid
            cv.put(rx, ry, col)

    # Secondary straw cord linking trunk geumjul to cairn shoulder
    for rx, ry in ((26, 42), (27, 43), (28, 43), (29, 44), (30, 44), (31, 44), (32, 43)):
        cv.put(rx, ry, st_lit if rx % 2 == 0 else st_mid)
        cv.put(rx, ry + 1, st_dark)

    # Traditional `한지 고깔` white paper charms + red chili tucked into trunk geumjul
    for px in (16, 20, 24):
        cv.vline(px, 43, 46, pal.c("white", 6))
        cv.vline(px + 1, 44, 46, pal.c("white", 3))
    cv.vline(18, 43, 45, pal.c("red", 4))
    cv.put_rc(18, 46, "red", 2)

    # 5. 8 Multi-Layered Zelkova Leaf Clusters (`mc-c-city-tree-keyaki.png` Gold Standard!)
    clusters = [
        # Lobe 1: Deep cool-shadow underside canopy skirt framing branches & ribbons
        ZelkovaClusterSpec(cx=24, cy=28, rx=19, ry=7, light_bias=-1, seed=11),
        # Lobe 2: Lower-left sweeping bough foliage cluster
        ZelkovaClusterSpec(cx=11, cy=25, rx=9, ry=7, light_bias=0, seed=23),
        # Lobe 3: Lower-right sweeping bough foliage cluster
        ZelkovaClusterSpec(cx=37, cy=25, rx=9, ry=7, light_bias=0, seed=37),
        # Lobe 4: Mid-left sunlit zelkova crown shoulder
        ZelkovaClusterSpec(cx=12, cy=16, rx=10, ry=7, light_bias=1, seed=49),
        # Lobe 5: Mid-right billowing zelkova cluster
        ZelkovaClusterSpec(cx=35, cy=16, rx=10, ry=7, light_bias=0, seed=61),
        # Lobe 6: Center-lower layered foliage pocket bridging left & right boughs
        ZelkovaClusterSpec(cx=23, cy=23, rx=10, ry=7, light_bias=0, seed=73),
        # Lobe 7: Center-upper sunlit dome cluster
        ZelkovaClusterSpec(cx=21, cy=14, rx=10, ry=7, light_bias=1, seed=89),
        # Lobe 8: Tall zelkova apex crown cluster (y=1..13)
        ZelkovaClusterSpec(cx=24, cy=7, rx=9, ry=6, light_bias=1, seed=103),
    ]
    for cspec in clusters:
        _sculpt_zelkova_lobe(cv, pal, cspec)

    # Deep leaf-pocket shadow accents between overlapping crown lobes for crisp 8-lobe separation
    for sx, sy in (
        (17, 11), (18, 12), (29, 11), (30, 12),
        (15, 21), (16, 22), (31, 21), (32, 22),
        (22, 29), (23, 30), (24, 30),
    ):
        cv.put_rc(sx, sy, "foliage", 0)
        cv.put_rc(sx + 1, sy, "foliage", 1)

    # 6. Fluttering 5-Color Obangsaek Silk Ribbons (`오방색 천`) tied to boughs & trunk!
    # Left outer bough: Crimson silk (Red)
    _draw_fluttering_silk_ribbon(
        cv, 7, 31, 10,
        (pal.c("red", 1), pal.c("red", 3), pal.c("red", 4), pal.c("red", 5)),
        sway_dir=1,
    )
    # Left inner bough: Golden-yellow silk (Yellow)
    _draw_fluttering_silk_ribbon(
        cv, 11, 33, 10,
        (pal.c("yellow", 1), pal.c("yellow", 3), pal.c("yellow", 4), pal.c("yellow", 5)),
        sway_dir=1,
    )
    # Left-center bough: Cobalt-blue silk (Blue)
    _draw_fluttering_silk_ribbon(
        cv, 15, 34, 7,
        (pal.c("blue", 1), pal.c("blue", 3), pal.c("blue", 4), pal.c("blue", 5)),
        sway_dir=0,
    )
    # Right-center bough: Pure white silk (White)
    _draw_fluttering_silk_ribbon(
        cv, 29, 34, 8,
        (pal.c("white", 2), pal.c("white", 4), pal.c("white", 5), pal.c("white", 6)),
        sway_dir=1,
    )
    # Right middle bough: Lotus-pink silk (Pink)
    _draw_fluttering_silk_ribbon(
        cv, 34, 32, 9,
        (pal.c("pink", 1), pal.c("pink", 3), pal.c("pink", 4), pal.c("pink", 5)),
        sway_dir=1,
    )
    # Right outer bough: Jade-teal silk (Teal/Green)
    _draw_fluttering_silk_ribbon(
        cv, 39, 31, 9,
        (pal.c("teal", 1), pal.c("teal", 3), pal.c("teal", 4), pal.c("teal", 5)),
        sway_dir=1,
    )

    return cv


# =============================================================================
# 2. oz-veh-quarantine-ambulance.png (5x2 = 80x32px, `--urban-class truck-side`)
# =============================================================================


def build_oz_veh_quarantine_ambulance(pal: FablePalette) -> PixelCanvas:
    """Build `oz-veh-quarantine-ambulance.png` (80x32px, `--urban-class truck-side`).

    Anchored directly to `mc-prop-kr-porter-blue-r.png` (80x32):
      - 30-35% visible 3/4 roof deck on both high-roof medical module (y=4..10) & cab (y=7..11)
      - Sloped 3/4 front windshield & hood on right (x=52..76)
      - Crisp green/yellow/red Korean 119 Disease-Control Quarantine livery & biohazard crest
      - Proportionate 9px diameter wheels (cy=24) & 2-step contact shadow (y=27..30)
    """
    cv = PixelCanvas(80, 32, pal)

    cw0 = pal.c("coolwhite", 0)  # Material contour for white vehicle panels (#5c6480)
    cw1 = pal.c("coolwhite", 1)
    cw2 = pal.c("coolwhite", 2)
    cw3 = pal.c("coolwhite", 3)
    cw4 = pal.c("coolwhite", 4)
    cw5 = pal.c("coolwhite", 5)
    wh5 = pal.c("white", 5)
    wh6 = pal.c("white", 6)
    st0 = pal.c("steel", 0)
    st1 = pal.c("steel", 1)
    st2 = pal.c("steel", 2)
    st3 = pal.c("steel", 3)
    st4 = pal.c("steel", 4)
    st5 = pal.c("steel", 5)
    nv0 = pal.c("navy", 0)
    kr0 = pal.c("kuro", 0)
    kr1 = pal.c("kuro", 1)

    # 1. Grounded 2-step contact shadow (y=27..30, x=5..77)
    shadow_spans = [
        (27, 6, 75),
        (28, 5, 77),
        (29, 5, 77),
        (30, 7, 76),
    ]
    draw_grounded_shadow_spans(cv, shadow_spans, pal.c("asphalt", 1), pal.c("asphalt", 0))

    # Undercarriage chassis tank, step bar & exhaust between wheels (x=24..54, y=25..26)
    cv.fill_rect(25, 25, 53, 26, st1)
    cv.hline(28, 46, 25, st3)
    cv.hline(29, 45, 26, st2)

    # 2. High-Roof Quarantine Box Body (x=4..51, y=4..25)
    # 2a. 3/4 Roof Top Plane (y=4..10, x=5..51 -> 7px tall visible roof deck!)
    cv.hline(6, 50, 4, cw0)  # Far back roof contour
    cv.fill_rect(5, 5, 51, 9, cw4)
    cv.hline(6, 50, 5, wh5)
    cv.hline(6, 50, 6, wh6)
    # Transverse structural roof ribs in 3/4 perspective
    for rx in (14, 24, 34, 43):
        cv.vline(rx, 5, 9, cw3)
        cv.vline(rx + 1, 5, 9, wh6)
    # Bright 3/4 roof front-brow ridge at y=10 separating roof plane from side wall!
    cv.hline(5, 51, 10, wh6)
    cv.put(4, 5, cw0)
    cv.vline(4, 6, 10, cw1)

    # Rooftop Negative-Pressure HEPA Bio-Isolation Unit (x=16..28, y=5..8)
    cv.fill_rect(16, 5, 28, 8, st4)
    cv.hline(16, 28, 5, st5)
    cv.vline(16, 5, 8, st1)
    cv.vline(28, 5, 8, st1)
    cv.hline(16, 28, 8, st1)
    for vx in (18, 20, 22):
        cv.vline(vx, 6, 7, st0)
    # Biohazard yellow badge on rooftop HEPA unit
    cv.fill_rect(24, 6, 26, 7, pal.c("yellow", 4))
    cv.put(25, 6, kr0)

    # Rooftop Tinted Skylight Escape Hatch (x=35..41, y=6..8)
    cv.stroke_rect(35, 6, 41, 8, st1)
    cv.hline(36, 40, 7, pal.c("glass", 3))
    cv.put_rc(37, 7, "glass", 5)

    # Rear-left & Front-right High-Roof Red/Blue Emergency Strobe Lightbars
    # Rear corner beacon (x=6..12, y=2..4)
    cv.stroke_rect(6, 2, 12, 4, nv0)
    cv.hline(7, 8, 3, pal.c("red", 4))
    cv.put_rc(7, 3, "red", 5)
    cv.put(9, 3, wh6)
    cv.hline(10, 11, 3, pal.c("blue", 4))
    cv.put_rc(11, 3, "blue", 5)

    # Front box wide 119 LED emergency lightbar (x=42..51, y=2..4)
    cv.stroke_rect(42, 2, 51, 4, nv0)
    cv.hline(43, 45, 3, pal.c("red", 4))
    cv.put_rc(44, 3, "red", 5)
    cv.hline(46, 47, 3, wh6)
    cv.hline(48, 50, 3, pal.c("blue", 4))
    cv.put_rc(49, 3, "blue", 5)

    # 2b. Quarantine Box Side Wall (x=4..51, y=11..25)
    cv.fill_rect(5, 11, 51, 24, wh5)
    cv.hline(6, 50, 11, wh6)
    cv.hline(6, 50, 12, wh6)
    # 3/4 left rear bevel (x=4..5) showing rear depth
    cv.vline(4, 11, 24, cw0)
    cv.vline(5, 11, 24, cw3)
    # Recessed seam between module box and cab at x=51
    cv.vline(51, 5, 25, cw0)
    cv.vline(50, 11, 24, cw2)

    # Rear vertical brake/amber/reverse lamp stack on left edge (x=4..5, y=13..20)
    cv.fill_rect(4, 13, 5, 16, pal.c("red", 3))
    cv.put_rc(5, 14, "red", 5)
    cv.fill_rect(4, 17, 5, 18, pal.c("orange", 4))
    cv.put(5, 19, wh6)

    # Quarantine Observation Window (x=25..39, y=12..17) w/ frosted bio-isolation band & diagonal glint
    cv.stroke_rect(25, 12, 39, 17, kr1)
    cv.fill_rect(26, 13, 38, 15, pal.c("glass", 1))
    cv.hline(26, 38, 16, pal.c("glass", 4))  # Frosted lower medical privacy strip
    # Crisp 45-degree specular streaks
    cv.line(28, 15, 30, 13, pal.c("glass", 6))
    cv.line(29, 15, 31, 13, pal.c("glass", 4))
    cv.line(34, 15, 36, 13, pal.c("glass", 5))

    # Side Bio-Containment Airlock Door (x=41..49, y=12..23)
    cv.stroke_rect(41, 12, 49, 23, cw1)
    # Airlock window (x=43..47, y=13..16)
    cv.stroke_rect(43, 13, 47, 16, kr1)
    cv.fill_rect(44, 14, 46, 15, pal.c("glass", 2))
    cv.put_rc(44, 14, "glass", 5)
    cv.put_rc(45, 15, "glass", 4)
    # Recessed airlock latch
    cv.hline(42, 43, 18, st0)

    # Crisp Biohazard Warning Plaque on Left Panel (x=8..14, y=12..17)
    cv.stroke_rect(8, 12, 14, 17, pal.c("yellow", 1))
    cv.fill_rect(9, 13, 13, 16, pal.c("yellow", 4))
    cv.put_rc(9, 13, "yellow", 5)
    # Iconic 3-ring trefoil biohazard symbol in dark kuro[0] + red core!
    cv.put(11, 13, kr0)
    cv.put(10, 15, kr0)
    cv.put(12, 15, kr0)
    cv.put_rc(11, 14, "red", 3)
    cv.put(11, 15, pal.c("yellow", 5))

    # Crisp Korean `119` Pixel Emblem + EMS Cross (x=16..23, y=13..17)
    # Digits `1` (x=16), `1` (x=18), `9` (x=20..22) in bold crimson red!
    cv.vline(16, 13, 17, pal.c("red", 3))
    cv.vline(18, 13, 17, pal.c("red", 3))
    cv.fill_rect(20, 13, 22, 15, pal.c("red", 3))
    cv.put(21, 14, wh6)
    cv.vline(22, 13, 17, pal.c("red", 3))
    cv.hline(20, 22, 17, pal.c("red", 3))

    # Full-Length Korean Quarantine Green / Yellow / Red Stripe Band (y=19..22)
    for x in range(5, 50):
        # Battenberg high-vis green/yellow top checker at y=19
        cv.put(x, 19, pal.c("yellow", 4) if ((x // 3) % 2 == 0) else pal.c("green", 4))
        # Bold 119 crimson-red emergency stripe at y=20..21
        cv.put_rc(x, 20, "red", 4)
        cv.put_rc(x, 21, "red", 3)
        # Disease-control emerald lower pin-stripe at y=22
        cv.put_rc(x, 22, "green", 3)

    # Lower stainless rocker skirt + yellow/dark bio-quarantine hazard sill (y=23..25)
    cv.hline(5, 50, 23, cw3)
    cv.hline(5, 50, 24, cw1)
    for hx in range(26, 49):
        cv.put(hx, 24, pal.c("yellow", 4) if (hx % 2 == 0) else kr0)
    # Rear bumper block (x=4..11, y=24..25)
    cv.fill_rect(4, 24, 11, 25, st1)
    cv.hline(5, 10, 24, st3)

    # 3. 3/4 Aerodynamic Ambulance Cab (x=52..76, y=6..25) — Porter 3/4 Standard
    # 3a. Cab 3/4 Roof Deck (x=52..65, y=7..10) + Cab Mini Strobe (x=56..62, y=5..6)
    cv.hline(52, 64, 7, cw0)
    cv.fill_rect(52, 8, 65, 10, wh5)
    cv.hline(52, 65, 10, wh6)
    cv.hline(53, 63, 8, cw4)
    # Cab roof mini-lightbar
    cv.hline(56, 62, 5, nv0)
    cv.put_rc(57, 6, "red", 4)
    cv.put_rc(58, 6, "red", 5)
    cv.put(59, 6, wh6)
    cv.put_rc(60, 6, "blue", 5)
    cv.put_rc(61, 6, "blue", 4)

    # 3b. Sloped 3/4 Front Windshield (x=64..72, y=8..16)
    windshield_rows = {
        8: (64, 66),
        9: (64, 67),
        10: (65, 68),
        11: (65, 69),
        12: (65, 70),
        13: (65, 71),
        14: (65, 72),
        15: (65, 72),
        16: (65, 73),
    }
    for wy, (wx0, wx1) in windshield_rows.items():
        for wx in range(wx0, wx1 + 1):
            if wx == wx1:
                cv.put(wx, wy, nv0)
            elif wx - wy == 54 or wx - wy == 55:
                cv.put_rc(wx, wy, "glass", 6 if wx - wy == 54 else 4)
            else:
                cv.put_rc(wx, wy, "glass", 2 if wx < wx1 - 1 else 3)

    # 3c. Cab Side Door & Window (x=52..65, y=11..24)
    cv.fill_rect(52, 11, 65, 24, wh5)
    cv.hline(52, 64, 17, wh6)
    # Side door window (x=54..63, y=11..16) + A-pillar at x=64..65
    cv.stroke_rect(54, 11, 63, 16, kr1)
    cv.fill_rect(55, 12, 62, 15, pal.c("glass", 1))
    cv.line(56, 15, 59, 12, pal.c("glass", 5))
    cv.line(57, 15, 60, 12, pal.c("glass", 3))
    # Side wing mirror (x=63..65, y=14..16)
    cv.fill_rect(63, 14, 65, 16, kr0)
    cv.put(64, 15, st2)
    # Door handle
    cv.hline(54, 56, 18, kr1)

    # 3d. 3/4 Sloped Front Hood, Headlight & Bumper (x=66..76, y=16..25)
    hood_rows = {
        16: (66, 74),
        17: (66, 75),
        18: (66, 76),
    }
    for hy, (hx0, hx1) in hood_rows.items():
        cv.hline(hx0, hx1, hy, wh6 if hy == 17 else wh5)
        cv.put(hx1, hy, cw0)
    # Green/Red quarantine stripe continuing onto cab door & nose (y=19..22)
    for cx_x in range(52, 74):
        cv.put(cx_x, 19, pal.c("yellow", 4) if ((cx_x // 3) % 2 == 0) else pal.c("green", 4))
        cv.put_rc(cx_x, 20, "red", 4)
        cv.put_rc(cx_x, 21, "red", 3)
        cv.put_rc(cx_x, 22, "green", 3)
    cv.hline(52, 73, 23, cw3)
    cv.hline(52, 73, 24, cw1)

    # 3/4 Front Headlight, Amber Signal & Dark Steel Grille/Bumper (x=72..76, y=19..25)
    cv.fill_rect(72, 19, 75, 21, pal.c("glass", 6))
    cv.put(73, 20, wh6)
    cv.hline(72, 74, 22, pal.c("orange", 4))
    cv.vline(76, 19, 25, st0)
    cv.fill_rect(70, 23, 76, 25, st1)
    cv.hline(71, 75, 23, st3)
    # Front bumper red/blue mini intersection flasher
    cv.put_rc(74, 24, "red", 4)
    cv.put_rc(75, 24, "blue", 4)

    # 4. Proportionate 9px Diameter Wheels (Rear cx=18, Front cx=61, cy=24)
    draw_vehicle_wheel_3q(cv, pal, cx=18, cy=24, arch_color=kr0, alloy_style="ambulance")
    draw_vehicle_wheel_3q(cv, pal, cx=61, cy=24, arch_color=kr0, alloy_style="ambulance")

    return cv


# =============================================================================
# 3. oz-veh-police-barricade-car.png (4x2 = 64x32px, `--urban-class car-side`)
# =============================================================================


def build_oz_veh_police_barricade_car(pal: FablePalette) -> PixelCanvas:
    """Build `oz-veh-police-barricade-car.png` (64x32px, `--urban-class car-side`).

    Strict `car-side` scale rule:
      - Exact canvas `64x32` (`4x2`), opaque x-span `x=3..61` -> `59px` width (strictly within `56-62px`!)
      - Authentic Korean National Police Patrol Cruiser (`대한민국 경찰 순찰차`):
        white upper body & 3/4 roof deck, navy hood/lower sweep, yellow/blue side chevron
        stripe, rooftop red/blue LED V-lightbar, front barricade push-bar & rear traffic cone.
    """
    cv = PixelCanvas(64, 32, pal)

    cw0 = pal.c("coolwhite", 0)
    cw2 = pal.c("coolwhite", 2)
    cw3 = pal.c("coolwhite", 3)
    cw4 = pal.c("coolwhite", 4)
    wh5 = pal.c("white", 5)
    wh6 = pal.c("white", 6)
    nv0 = pal.c("navy", 0)
    nv1 = pal.c("navy", 1)
    nv2 = pal.c("navy", 2)
    nv3 = pal.c("navy", 3)
    bl3 = pal.c("blue", 3)
    bl4 = pal.c("blue", 4)
    bl5 = pal.c("blue", 5)
    yl4 = pal.c("yellow", 4)
    yl5 = pal.c("yellow", 5)
    st0 = pal.c("steel", 0)
    st1 = pal.c("steel", 1)
    st3 = pal.c("steel", 3)
    st4 = pal.c("steel", 4)
    kr0 = pal.c("kuro", 0)
    kr1 = pal.c("kuro", 1)

    # 1. Grounded 2-step contact shadow (y=27..30, x=3..60)
    shadow_spans = [
        (27, 5, 59),
        (28, 4, 60),
        (29, 4, 60),
        (30, 6, 58),
    ]
    draw_grounded_shadow_spans(cv, shadow_spans, pal.c("asphalt", 1), pal.c("asphalt", 0))

    # 2. 3/4 Sedan Cabin Roof Top Plane (x=18..40, y=7..11 -> 5px visible 3/4 roof!)
    cv.hline(19, 39, 7, cw0)
    cv.fill_rect(18, 8, 40, 10, cw4)
    cv.hline(19, 39, 8, wh5)
    cv.hline(19, 39, 9, wh6)
    cv.hline(18, 40, 11, wh6)  # Crisp sunlit 3/4 roof-rail ridge

    # Rooftop Red-and-Blue Korean Police LED Lightbar (x=23..36, y=4..7)
    cv.vline(25, 7, 7, st1)
    cv.vline(34, 7, 7, st1)
    cv.stroke_rect(23, 4, 36, 6, nv0)
    # Left crimson police strobe
    cv.hline(24, 28, 5, pal.c("red", 4))
    cv.put_rc(25, 5, "red", 5)
    cv.put(26, 5, wh6)
    # Center white speaker/takedown pod
    cv.hline(29, 30, 5, st4)
    cv.put(29, 5, wh6)
    # Right cobalt-blue police strobe
    cv.hline(31, 35, 5, bl4)
    cv.put(33, 5, wh6)
    cv.put_rc(34, 5, "blue", 5)

    # 3. 3/4 Greenhouse: Rear C-Pillar, Side Windows & Sloped Front Windshield (y=9..16)
    # Rear C-pillar & sloped rear backlight (x=13..18, y=9..15)
    for dy, (rx0, rx1) in enumerate(((17, 18), (16, 18), (15, 18), (14, 17), (13, 17), (12, 16))):
        wy = 10 + dy
        for rx in range(rx0, rx1 + 1):
            if rx == rx0:
                cv.put(rx, wy, nv0)
            elif rx == rx1:
                cv.put(rx, wy, wh5)
            else:
                cv.put_rc(rx, wy, "glass", 2)

    # Side rear & front windows (x=18..41, y=11..16) w/ B-pillar at x=29..30
    cv.stroke_rect(18, 11, 41, 16, kr1)
    cv.fill_rect(19, 12, 28, 15, pal.c("glass", 1))
    cv.fill_rect(31, 12, 40, 15, pal.c("glass", 1))
    cv.fill_rect(29, 11, 30, 16, nv0)
    # Crisp 45-degree specular reflections across both side windows
    cv.line(21, 15, 24, 12, pal.c("glass", 5))
    cv.line(22, 15, 25, 12, pal.c("glass", 3))
    cv.line(33, 15, 36, 12, pal.c("glass", 6))
    cv.line(34, 15, 37, 12, pal.c("glass", 4))

    # Sloped 3/4 Front Windshield on right (x=40..48, y=9..16)
    for wy, (wx0, wx1) in (
        (9, (40, 42)),
        (10, (41, 43)),
        (11, (41, 44)),
        (12, (42, 45)),
        (13, (42, 46)),
        (14, (42, 47)),
        (15, (42, 48)),
        (16, (42, 48)),
    ):
        for wx in range(wx0, wx1 + 1):
            if wx == wx0:
                cv.put(wx, wy, wh6)  # A-pillar highlight
            elif wx == wx1:
                cv.put(wx, wy, nv0)
            elif wx - wy == 31:
                cv.put_rc(wx, wy, "glass", 6)
            else:
                cv.put_rc(wx, wy, "glass", 2 if wx < wx1 - 1 else 4)

    # Side mirror (x=40..42, y=15..16)
    cv.fill_rect(40, 15, 41, 16, kr0)
    cv.put(41, 15, wh5)

    # 4. 3/4 Trunk Deck, Doors & Sloped Police Navy/White Hood (x=4..60, y=15..25)
    # 3/4 Rear Trunk Top Plane (x=5..14, y=15..16)
    cv.hline(5, 13, 15, cw0)
    cv.hline(5, 14, 16, wh6)

    # Main lower body silhouette (x=4..59, y=17..25)
    cv.fill_rect(5, 17, 58, 24, wh5)
    cv.vline(4, 16, 24, cw0)  # Left rear contour

    # 3/4 Front Hood Top Plane (x=46..58, y=15..17): Korean Police deep navy center hood panel!
    cv.hline(47, 56, 15, nv0)
    cv.hline(46, 57, 16, nv2)
    cv.hline(45, 58, 17, wh6)  # White front fender top ridge
    cv.hline(49, 56, 16, nv3)
    # Golden Korean Police Eagle Hood Crest dot (x=52..53, y=16)
    cv.put(52, 16, yl5)
    cv.put(53, 16, yl4)

    # Upper white shoulder line (y=17..18) + door seams & handles
    cv.hline(5, 56, 17, wh6)
    cv.hline(5, 56, 18, wh5)
    for seam_x in (18, 29, 42):
        cv.vline(seam_x, 17, 24, cw2)
    cv.hline(20, 21, 18, nv0)  # Rear door handle
    cv.hline(32, 33, 18, nv0)  # Front door handle

    # Signature Korean Police Yellow & Blue Side Chevron Livery (y=19..23)
    for x in range(6, 56):
        # Row 19: Crisp golden-yellow police stripe w/ angled white/yellow chevron breaks
        if x in (25, 26, 36, 37):
            cv.put(x, 19, wh6)
        else:
            cv.put(x, 19, yl5 if x % 4 != 0 else yl4)
        # Rows 20..21: Bold royal-blue police band w/ diagonal forward chevron accents
        if (x + 20) in (45, 46, 56, 57):
            cv.put(x, 20, yl4)
        else:
            cv.put(x, 20, bl5 if 18 <= x <= 42 else bl4)
        cv.put(x, 21, bl4 if 18 <= x <= 42 else bl3)
        # Rows 22..23: Deep navy lower door sweep + white sill at y=24
        cv.put(x, 22, nv2)
        cv.put(x, 23, nv1)
        cv.put(x, 24, cw3)

    # Rear taillight & rear bumper (x=4..7, y=17..25)
    cv.fill_rect(4, 17, 6, 19, pal.c("red", 4))
    cv.put_rc(5, 18, "red", 5)
    cv.hline(4, 5, 20, pal.c("orange", 4))
    cv.fill_rect(4, 22, 8, 25, nv1)
    cv.hline(4, 8, 24, st1)

    # Front Headlight, Grille Strobes & Heavy Steel Barricade Push-Bar (x=55..61, y=18..25)
    cv.fill_rect(55, 18, 58, 20, pal.c("glass", 6))
    cv.put(56, 19, wh6)
    cv.put_rc(55, 21, "orange", 4)
    # Reinforced barricade push-bumper / bullbar at front nose (x=59..61, y=17..25)
    cv.vline(59, 17, 25, st3)
    cv.vline(60, 17, 25, st1)
    cv.vline(61, 18, 24, st0)
    cv.hline(58, 60, 20, st4)
    cv.hline(58, 60, 23, st3)
    # Grille red/blue tactical strobes
    cv.put_rc(57, 22, "red", 4)
    cv.put_rc(58, 22, "blue", 4)

    # 5. Proportionate 9px Cruiser Alloy Wheels (Rear cx=14, Front cx=48, cy=24)
    draw_vehicle_wheel_3q(cv, pal, cx=14, cy=24, arch_color=kr0, alloy_style="cruiser")
    draw_vehicle_wheel_3q(cv, pal, cx=48, cy=24, arch_color=kr0, alloy_style="cruiser")

    # 6. Compact Police Reflective Traffic Cone at Rear-Left Barricade Corner (x=3..8, y=21..29)
    # Keeps total opaque width strictly x=3..61 = 59px (`56-62px` car-side standard!)
    cv.hline(3, 8, 29, kr0)
    cv.hline(3, 8, 28, pal.c("orange", 2))
    cv.hline(4, 7, 27, pal.c("orange", 4))
    cv.hline(4, 7, 26, wh6)
    cv.hline(4, 7, 25, cw4)
    cv.hline(5, 6, 24, pal.c("orange", 4))
    cv.hline(5, 6, 23, wh6)
    cv.hline(5, 6, 22, pal.c("orange", 5))
    cv.put_rc(5, 21, "orange", 3)

    return cv


# =============================================================================
# 4. oz-prop-jangseung-totem-pair.png (3x3 = 48x48px)
# =============================================================================


def _draw_carved_totem_trunk(
    cv: PixelCanvas,
    x0: int,
    x1: int,
    y0: int,
    y1: int,
    pal: FablePalette,
    warm_variant: bool = False,
) -> None:
    """Draw a 3D cylindrical carved pine/cedar totem trunk with wood grain."""
    c_out = pal.c("wood", 0)
    if not warm_variant:
        tones = [
            pal.c("cedar", 4),
            pal.c("cedar", 5),
            pal.c("cedar", 4),
            pal.c("cedar", 3),
            pal.c("wood", 4),
            pal.c("wood", 3),
            pal.c("wood", 2),
            pal.c("wood", 1),
        ]
    else:
        tones = [
            pal.c("cedar", 5),
            pal.c("cedar", 6),
            pal.c("cedar", 4),
            pal.c("cedar", 3),
            pal.c("wood", 4),
            pal.c("wood", 3),
            pal.c("wood", 2),
            pal.c("wood", 1),
        ]
    span = max(1, x1 - x0 - 1)
    for y in range(y0, y1 + 1):
        cv.put(x0, y, c_out)
        cv.put(x1, y, c_out)
        for x in range(x0 + 1, x1):
            t = int(((x - x0 - 1) / span) * (len(tones) - 1))
            # Subtle vertical wood-grain modulation
            if (x * 5 + y) % 11 == 0 and t < len(tones) - 1:
                t += 1
            cv.put(x, y, tones[t])


def build_oz_prop_jangseung_totem_pair(pal: FablePalette) -> PixelCanvas:
    """Build `oz-prop-jangseung-totem-pair.png` (48x48px): Cheonhadaejanggun & Jihayeojanggun."""
    cv = PixelCanvas(48, 48, pal)

    # 1. Grounded 2-step contact shadow (y=41..45, x=4..44)
    shadow_spans = [
        (41, 6, 42),
        (42, 4, 44),
        (43, 4, 44),
        (44, 6, 42),
        (45, 10, 38),
    ]
    draw_grounded_shadow_spans(cv, shadow_spans, pal.c("asphalt", 1), pal.c("asphalt", 0))

    # 2. Background Seonghwangdang Center Stone Cairn Mound (`성황당 돌무더기`, x=17..30, y=30..41)
    st0 = pal.c("stone", 0)
    back_stones = [
        (18, 36, 23, 40, 3),
        (23, 36, 29, 40, 2),
        (19, 33, 24, 36, 4),
        (24, 33, 28, 36, 3),
        (21, 30, 26, 33, 5),
    ]
    for sx0, sy0, sx1, sy1, hi in back_stones:
        for y in range(sy0, sy1 + 1):
            for x in range(sx0, sx1 + 1):
                if x in (sx0, sx1) or y in (sy0, sy1):
                    cv.put(x, y, pal.c("stone", hi + 1) if (y == sy0 and sx0 < x < sx1) else st0)
                else:
                    cv.put_rc(x, y, "stone", hi if x <= (sx0 + sx1) // 2 else max(1, hi - 1))

    # 3. Left Guardian Totem — `천하대장군` (General Under Heaven, x=5..20, y=2..40)
    _draw_carved_totem_trunk(cv, 7, 18, 10, 40, pal, warm_variant=False)

    # 3a. 3/4 Korean Official Samo-Gat Hat (`사모관대 / 갓`, x=5..20, y=2..10)
    kr0 = pal.c("kuro", 0)
    kr1 = pal.c("kuro", 1)
    kr2 = pal.c("kuro", 2)
    kr3 = pal.c("kuro", 3)
    kr4 = pal.c("kuro", 4)
    # Tall crown (`총모자`, x=9..16, y=2..6) w/ visible 3/4 sunlit top oval at y=2..3!
    cv.hline(10, 15, 2, kr1)
    cv.hline(9, 16, 3, kr4)
    cv.put(10, 3, pal.c("ibushi", 5))
    cv.fill_rect(9, 4, 16, 6, kr2)
    cv.vline(9, 3, 6, kr0)
    cv.vline(16, 3, 6, kr0)
    cv.vline(10, 4, 6, kr3)
    # Official side wing tabs (`사모 뿔`) peeking on left/right at y=5..6
    cv.fill_rect(6, 5, 8, 6, kr1)
    cv.put(7, 5, kr3)
    cv.fill_rect(17, 5, 19, 6, kr1)
    # Wide 3/4 Hat Brim (`양태`, x=5..20, y=7..9) + shadow under brim at y=10
    cv.hline(6, 19, 7, kr4)
    cv.hline(5, 20, 8, kr2)
    cv.hline(6, 19, 9, kr0)
    cv.put(5, 8, kr0)
    cv.put(20, 8, kr0)
    cv.hline(8, 17, 10, pal.c("darkwood", 0))

    # 3b. Fierce Bulging Eyes, Bulbous Nose, Fanged Grin & Beard (`천하대장군`, y=11..24)
    # Furrowed cinnabar-tinted war-brows (y=11)
    cv.hline(8, 11, 11, pal.c("red", 3))
    cv.hline(14, 17, 11, pal.c("red", 2))
    cv.put_rc(12, 11, "wood", 1)
    cv.put_rc(13, 11, "wood", 1)
    # Huge bulging round eyes (x=8..11 and x=14..17, y=12..15)
    cv.fill_rect(8, 12, 11, 15, pal.c("white", 6))
    cv.fill_rect(14, 12, 17, 15, pal.c("white", 5))
    cv.put_rc(8, 12, "yellow", 4)
    cv.put_rc(17, 12, "yellow", 3)
    # Fierce inward-glaring pupils
    cv.fill_rect(10, 13, 11, 14, kr0)
    cv.fill_rect(14, 13, 15, 14, kr0)
    cv.put_rc(8, 15, "wood", 1)
    cv.put_rc(17, 15, "wood", 1)

    # Carved 3D bulbous nose (x=11..14, y=14..17)
    cv.fill_rect(12, 14, 13, 17, pal.c("cedar", 5))
    cv.put_rc(11, 16, "cedar", 6)
    cv.put_rc(14, 16, "wood", 3)
    cv.put_rc(11, 17, "darkwood", 0)  # Left nostril
    cv.put_rc(14, 17, "darkwood", 0)  # Right nostril

    # Wide cinnabar-red fanged grin w/ upturned tusks (x=8..17, y=18..21)
    cv.fill_rect(8, 18, 17, 21, pal.c("red", 2))
    cv.hline(9, 16, 18, pal.c("red", 3))
    # Interlocking white carved fangs + side boars-tusks!
    cv.put_rc(8, 18, "white", 6)
    cv.put_rc(8, 19, "white", 5)
    cv.put_rc(17, 18, "white", 5)
    cv.put_rc(17, 19, "white", 4)
    for fx in (10, 12, 14, 16):
        cv.put_rc(fx, 19, "white", 6)
    for fx in (9, 11, 13, 15):
        cv.put_rc(fx, 21, "white", 5)
    # Carved pointed beard tufts (y=22..24)
    for bx in range(9, 17):
        cv.put_rc(bx, 22, "wood", 1 if bx % 2 == 0 else 3)
    cv.hline(10, 15, 23, pal.c("wood", 1))
    cv.hline(11, 14, 24, pal.c("darkwood", 1))

    # 3c. Planed Vertical Belly Tablet `천하대장군` (x=9..16, y=25..38)
    cv.stroke_rect(9, 25, 16, 38, pal.c("wood", 2))
    cv.fill_rect(10, 26, 15, 37, pal.c("cedar", 5))
    cv.vline(10, 26, 37, pal.c("cedar", 6))
    cv.vline(15, 26, 37, pal.c("cedar", 4))
    # 5 miniature carved calligraphy glyphs + bottom cinnabar seal
    dw0 = pal.c("darkwood", 0)
    # Glyph 1 `天` (y=26..27)
    cv.hline(11, 14, 26, dw0)
    cv.hline(12, 13, 27, dw0)
    # Glyph 2 `下` (y=29..30)
    cv.hline(11, 14, 29, dw0)
    cv.put(12, 30, dw0)
    # Glyph 3 `大` (y=31..32)
    cv.hline(11, 14, 31, dw0)
    cv.put(11, 32, dw0)
    cv.put(14, 32, dw0)
    # Glyph 4 `將` (y=34..35)
    cv.put(11, 34, dw0)
    cv.hline(13, 14, 34, dw0)
    cv.hline(11, 14, 35, dw0)
    # Red vermilion stamp at y=37
    cv.fill_rect(12, 36, 13, 37, pal.c("red", 3))

    # 4. Right Guardian Totem — `지하여장군` (Female General Under Earth, x=29..42, y=5..40)
    _draw_carved_totem_trunk(cv, 30, 41, 11, 40, pal, warm_variant=True)

    # 4a. 3/4 Carved Jokduri / Cinnabar-Gold Coronet Crown (`족두리 / 화관`, x=29..42, y=4..10)
    # Carved 3/4 topknot & gold ornament (x=32..39, y=4..7)
    cv.hline(33, 38, 4, pal.c("wood", 0))
    cv.fill_rect(32, 5, 39, 7, pal.c("wood", 2))
    cv.hline(33, 38, 5, pal.c("cedar", 5))  # 3/4 top surface highlight
    cv.fill_rect(35, 5, 36, 6, pal.c("yellow", 5))  # Gold crown jewel
    # Wide 3/4 Cinnabar-Red Headband (`홍색 관대`, x=29..42, y=8..10)
    cv.hline(30, 41, 8, pal.c("red", 5))
    cv.hline(29, 42, 9, pal.c("red", 3))
    cv.hline(30, 41, 10, pal.c("red", 1))
    cv.put_rc(29, 9, "red", 0)
    cv.put_rc(42, 9, "red", 0)
    cv.put_rc(35, 9, "yellow", 5)

    # 4b. Expressive Eyes, Rouge Cheeks (`연지곤지`) & Smiling Carved Teeth (y=11..23)
    # Vermilion forehead dot `곤지`
    cv.fill_rect(35, 11, 36, 12, pal.c("red", 4))
    # Arched carved brows
    cv.hline(31, 33, 12, pal.c("wood", 1))
    cv.hline(38, 40, 12, pal.c("wood", 1))
    # Bulging eyes (x=31..33 and x=37..39, y=13..15)
    cv.fill_rect(31, 13, 33, 15, pal.c("white", 6))
    cv.fill_rect(37, 13, 39, 15, pal.c("white", 5))
    cv.put(32, 14, kr0)
    cv.put(38, 14, kr0)
    # Carved nose (x=35..36, y=14..17)
    cv.fill_rect(35, 14, 36, 17, pal.c("cedar", 6))
    cv.put_rc(36, 17, "wood", 2)
    # Bright circular cinnabar cheek spots `연지` (x=31..32 and x=39..40, y=17..18)
    cv.fill_rect(31, 17, 32, 18, pal.c("red", 4))
    cv.fill_rect(39, 17, 40, 18, pal.c("red", 3))
    # Expressive grinning red mouth w/ carved white teeth (x=32..39, y=19..21)
    cv.fill_rect(32, 19, 39, 21, pal.c("red", 2))
    cv.hline(33, 38, 19, pal.c("red", 4))
    for tx in (33, 35, 37):
        cv.put_rc(tx, 20, "white", 6)
    for tx in (34, 36, 38):
        cv.put_rc(tx, 21, "white", 5)

    # 4c. Planed Vertical Belly Tablet `지하여장군` (x=32..39, y=25..38)
    cv.stroke_rect(32, 25, 39, 38, pal.c("wood", 2))
    cv.fill_rect(33, 26, 38, 37, pal.c("cedar", 5))
    cv.vline(33, 26, 37, pal.c("cedar", 6))
    cv.vline(38, 26, 37, pal.c("cedar", 4))
    # 5 miniature carved calligraphy strokes + red seal
    cv.hline(34, 37, 26, dw0)
    cv.put(35, 27, dw0)
    cv.hline(34, 37, 29, dw0)
    cv.put(36, 30, dw0)
    cv.hline(34, 37, 32, dw0)
    cv.put(35, 33, dw0)
    cv.put(36, 33, dw0)
    cv.hline(34, 37, 35, dw0)
    cv.fill_rect(35, 36, 36, 37, pal.c("red", 3))

    # 5. Sacred Straw `금줄` & Cinnabar Talisman Slung Between the Totem Pair (x=17..31, y=23..30)
    rope_pts = [
        (17, 24), (18, 24), (19, 25), (20, 25), (21, 26),
        (22, 26), (23, 26), (24, 26), (25, 26), (26, 26),
        (27, 25), (28, 25), (29, 24), (30, 24),
    ]
    for rx, ry in rope_pts:
        cv.put_rc(rx, ry, "straw", 5 if rx % 2 == 0 else 3)
        cv.put_rc(rx, ry + 1, "straw", 1)
    # Fluttering central yellow/red talisman + white hanji ribbons hanging from the rope
    draw_paper_talisman(cv, pal, 22, 26, 4, 5, seed=9)
    cv.vline(19, 26, 29, pal.c("white", 6))
    cv.vline(28, 26, 29, pal.c("white", 5))

    # 6. Foreground Fieldstone Plinth Rocks & Lit Ritual Candle at Base (x=5..43, y=37..43)
    front_stones = [
        (5, 39, 10, 42, 4),
        (10, 39, 16, 43, 5),
        (16, 39, 22, 43, 4),
        (22, 39, 28, 43, 5),
        (28, 39, 34, 43, 4),
        (34, 39, 39, 43, 3),
        (39, 39, 43, 42, 2),
        (7, 37, 11, 39, 3),
        (38, 37, 42, 39, 3),
    ]
    for sx0, sy0, sx1, sy1, hi in front_stones:
        for y in range(sy0, sy1 + 1):
            for x in range(sx0, sx1 + 1):
                if x in (sx0, sx1) or y in (sy0, sy1):
                    cv.put(x, y, pal.c("stone", min(6, hi + 1)) if (y == sy0 and sx0 < x < sx1) else st0)
                else:
                    cv.put_rc(x, y, "stone", hi if x <= (sx0 + sx1) // 2 else max(1, hi - 1))

    # Moss spots on plinth stones
    for mx, my, mi in ((15, 40, 3), (16, 41, 2), (29, 40, 3), (30, 41, 4), (9, 40, 2)):
        cv.put_rc(mx, my, "moss", mi)

    # Lit white ritual candle & brass offering cup on center altar stone (x=23..27, y=34..39)
    cv.fill_rect(23, 36, 24, 39, pal.c("white", 6))
    cv.vline(24, 36, 39, pal.c("white", 4))
    cv.put_rc(23, 34, "orange", 4)
    cv.put_rc(23, 35, "yellow", 5)
    cv.hline(26, 27, 38, pal.c("yellow", 5))
    cv.hline(26, 27, 39, pal.c("yellow", 3))

    return cv


# =============================================================================
# 5. oz-prop-exorcism-ritual-table.png (4x2 = 64x32px)
# =============================================================================


def build_oz_prop_exorcism_ritual_table(pal: FablePalette) -> PixelCanvas:
    """Build `oz-prop-exorcism-ritual-table.png` (64x32px): Outdoor Korean Gut Exorcism Table.

    Anchored to `mc-c-campus-aid-counter.png` (crisp 3/4 tabletop plane ~35% height,
    dense layered ritual offerings on top, articulated front apron & cabriole legs, zero black box).
    """
    cv = PixelCanvas(64, 32, pal)

    dw0 = pal.c("darkwood", 0)  # Material contour (#140c14, zero #000000!)
    dw1 = pal.c("darkwood", 1)
    dw2 = pal.c("darkwood", 2)
    dw3 = pal.c("darkwood", 3)
    dw4 = pal.c("darkwood", 4)
    dw5 = pal.c("darkwood", 5)
    w3 = pal.c("wood", 3)
    w4 = pal.c("wood", 4)
    w5 = pal.c("wood", 5)
    yl1 = pal.c("yellow", 1)
    yl2 = pal.c("yellow", 2)
    yl3 = pal.c("yellow", 3)
    yl4 = pal.c("yellow", 4)
    yl5 = pal.c("yellow", 5)
    wh4 = pal.c("white", 4)
    wh5 = pal.c("white", 5)
    wh6 = pal.c("white", 6)

    # 1. Grounded 2-Step Contact Shadow + Scattered Red Paper Charms (y=27..30, x=4..59)
    shadow_spans = [
        (27, 6, 57),
        (28, 4, 59),
        (29, 4, 59),
        (30, 7, 56),
    ]
    draw_grounded_shadow_spans(cv, shadow_spans, pal.c("asphalt", 1), pal.c("asphalt", 0))
    # Tiny scattered ritual charm slips on ground shadow
    cv.hline(17, 18, 28, yl4)
    cv.put_rc(18, 28, "red", 3)
    cv.hline(45, 46, 29, pal.c("red", 3))

    # 2. Carved Korean Lacquer `교자상` Legs & Openwork Apron (x=5..58, y=19..28)
    # Back inner legs (x=12..14 and x=49..51, y=22..27)
    cv.fill_rect(12, 22, 14, 27, dw1)
    cv.vline(12, 22, 27, dw0)
    cv.fill_rect(49, 22, 51, 27, dw1)
    cv.vline(51, 22, 27, dw0)

    # Front sculpted cabriole legs (`호족반 다리`, left x=6..9, right x=54..57, y=20..28)
    for lx0, lx1 in ((6, 9), (54, 57)):
        for ly in range(20, 29):
            cv.put(lx0, ly, dw0)
            cv.put(lx0 + 1, ly, w4 if ly < 27 else dw3)
            cv.put(lx0 + 2, ly, dw4 if ly < 27 else dw2)
            cv.put(lx1, ly, dw0)
        # Carved foot scroll flare at y=28
        cv.put(lx0 - 1 if lx0 == 6 else lx1 + 1, 28, dw2)

    # Recessed darkwood carved apron (`풍혈` lattice apron, x=8..55, y=20..22)
    cv.fill_rect(8, 20, 55, 22, dw2)
    cv.hline(8, 55, 20, dw4)
    cv.hline(8, 55, 22, dw0)
    for window_x in (12, 17, 45, 50):
        cv.hline(window_x, window_x + 2, 21, dw0)

    # 3. 3/4 Lacquered Darkwood Tabletop Plane (x=4..59, y=9..19 -> 11px deep 3/4 top!)
    # Trapezoid 3/4 perspective: slightly narrower at far edge (x=6..57 at y=9) -> wider at front lip (x=4..59 at y=18)
    for y in range(9, 19):
        inset = (18 - y) // 4  # 2px perspective taper from back to front!
        tx0 = 4 + inset
        tx1 = 59 - inset
        for x in range(tx0, tx1 + 1):
            if y == 9:
                cv.put(x, y, dw0)
            elif x in (tx0, tx1):
                cv.put(x, y, dw0)
            elif x in (tx0 + 1, tx1 - 1):
                # Raised lacquered gallery rim (`변죽`)
                cv.put(x, y, w4 if x == tx0 + 1 else dw3)
            elif y == 10:
                cv.put(x, y, w3)
            elif y == 18:
                cv.put(x, y, w5)  # Sunlit front bevel lip of lacquer table!
            else:
                cv.put(x, y, dw4 if (x + y) % 5 != 0 else dw3)

    # Front lip thickness at y=19
    cv.hline(4, 59, 19, dw1)
    cv.put(4, 19, dw0)
    cv.put(59, 19, dw0)

    # Crisp White Ritual Tablecloth Runner (`백포`) + Crimson/Gold Shamanic Altar Frontal (`홍단 제사보`)
    for y in range(11, 18):
        cv.hline(10, 53, y, wh5 if y < 17 else wh6)
        cv.put(10, y, wh4)
        cv.put(53, y, pal.c("coolwhite", 3))
    # Hanging crimson & gold brocade altar frontal cloth (x=21..42, y=18..25)
    cv.stroke_rect(21, 18, 42, 25, pal.c("red", 0))
    cv.fill_rect(22, 19, 41, 24, pal.c("red", 2))
    cv.hline(22, 41, 19, pal.c("red", 4))
    cv.hline(22, 41, 24, yl4)
    # Gold longevity brocade frets & central talisman crest on frontal cloth
    cv.vline(23, 20, 23, yl5)
    cv.vline(40, 20, 23, yl4)
    cv.stroke_rect(30, 20, 33, 23, yl5)
    cv.fill_rect(31, 21, 32, 22, pal.c("red", 4))

    # 4. Dense, Authentic 3/4 Gut Exorcism Offerings & Shamanic Props (y=2..17)

    # 4a. Left & Right Tall Brass Candlesticks (`놋촛대`, left cx=9, right cx=54)
    for cx in (9, 54):
        # Brass saucer base (y=14..16)
        cv.hline(cx - 2, cx + 2, 16, yl2)
        cv.hline(cx - 2, cx + 2, 15, yl4)
        cv.put(cx - 1, 15, yl5)
        # Brass stem & drip pan (y=10..14)
        cv.vline(cx, 11, 14, yl4)
        cv.hline(cx - 1, cx + 1, 10, yl5)
        # White wax candle shaft (y=6..9)
        cv.vline(cx, 6, 9, wh6)
        cv.vline(cx + 1, 7, 9, wh4)
        # Flickering flame (y=2..5)
        cv.put_rc(cx, 5, "red", 4)
        cv.put_rc(cx, 4, "orange", 4)
        cv.put_rc(cx, 3, "yellow", 5)
        cv.put_rc(cx + 1, 4, "orange", 5)
        cv.put_rc(cx, 2, "orange", 3)

    # 4b. Back-Left Brass Pedestal (`제기`) w/ Pyramid of Golden Korean Pears (`배 고임`, x=13..19, y=7..14)
    cv.hline(14, 18, 14, yl2)
    cv.hline(13, 19, 13, yl4)
    cv.hline(13, 19, 12, yl5)
    # 3 base pears (y=10..11), 2 mid pears (y=8..9), 1 top pear (y=7)
    for px, py in ((14, 11), (16, 11), (18, 11), (15, 9), (17, 9), (16, 7)):
        cv.fill_rect(px - 1, py, px, py + 1, pal.c("cream", 4))
        cv.put_rc(px - 1, py, "yellow", 5)
        cv.put_rc(px, py - 1 if py == 7 else py, "cream", 5)
    cv.put_rc(16, 6, "wood", 2)  # Top pear stem

    # 4c. Front-Left Brass Dish w/ Glossy Red Apples (`홍동 사과 고임`, x=16..22, y=12..17)
    cv.hline(17, 21, 17, yl2)
    cv.hline(16, 22, 16, yl4)
    for ax, ay in ((17, 14), (19, 14), (21, 14), (18, 12), (20, 12)):
        cv.fill_rect(ax - 1, ay, ax, ay + 1, pal.c("red", 3))
        cv.put_rc(ax - 1, ay, "red", 5)
        cv.put_rc(ax, ay + 1, "red", 2)

    # 4d. Steamed Ritual Rice Bowl (`메 / 신위 밥`) w/ Vertical Inserted Silver Spoon (`꽂은 숟가락`, x=22..26, y=5..14)
    cv.hline(23, 25, 14, yl2)
    cv.fill_rect(22, 12, 26, 13, yl4)
    cv.put(23, 12, yl5)
    # High mound of white rice
    cv.hline(22, 26, 11, wh5)
    cv.hline(23, 25, 10, wh6)
    # Iconic vertical ritual spoon stuck straight into the rice dome!
    cv.vline(24, 6, 9, pal.c("steel", 5))
    cv.fill_rect(24, 5, 25, 6, pal.c("steel", 6))

    # 4e. Centerpiece: Steamed Ritual Pig's Head (`고사 돼지머리`, x=27..36, y=6..16)
    # Brass oval platter (x=27..36, y=14..16)
    cv.hline(28, 35, 16, yl2)
    cv.hline(27, 36, 15, yl4)
    cv.hline(28, 35, 14, yl5)
    # Pointed pink ears (left x=27..29, right x=34..36, y=6..9)
    cv.fill_rect(27, 6, 29, 9, pal.c("pink", 3))
    cv.put_rc(27, 6, "pink", 1)
    cv.put_rc(28, 7, "pink", 4)
    cv.fill_rect(34, 6, 36, 9, pal.c("pink", 3))
    cv.put_rc(36, 6, "pink", 1)
    cv.put_rc(35, 7, "pink", 2)
    # Plump 3/4 steamed pig head (`kinari[3..5]` + `pink[4..5]`, x=28..35, y=7..14)
    cv.fill_rect(28, 8, 35, 14, pal.c("kinari", 4))
    cv.hline(29, 34, 7, pal.c("kinari", 5))
    cv.vline(28, 8, 13, pal.c("kinari", 5))
    cv.vline(35, 8, 13, pal.c("kinari", 2))
    # Peaceful smiling eyes (y=10)
    cv.hline(29, 30, 10, dw1)
    cv.hline(33, 34, 10, dw1)
    # Prominent pink pig snout w/ two dark nostrils (x=30..33, y=11..13)
    cv.fill_rect(30, 11, 33, 13, pal.c("pink", 4))
    cv.hline(30, 33, 11, pal.c("pink", 5))
    cv.put_rc(31, 12, "pink", 1)
    cv.put_rc(32, 12, "pink", 1)
    # Folded white/green Korean offering envelope/bill tucked into its smiling mouth!
    cv.hline(30, 33, 14, wh6)
    cv.put_rc(33, 14, "green", 4)

    # 4f. Front-Center Tripod Brass Incense Burner (`향로`) & Coiling Smoke Wisps (x=30..33, y=2..17)
    cv.fill_rect(30, 16, 33, 17, yl3)
    cv.put(30, 16, yl5)
    cv.put(33, 17, yl1)
    cv.put_rc(31, 15, "red", 4)  # Glowing incense ember
    # Delicate coiling incense smoke wisps rising above pig's head (y=2..5)
    for sx, sy, ci in ((31, 5, 4), (32, 4, 5), (31, 3, 5), (32, 2, 4)):
        cv.put_rc(sx, sy, "coolwhite", ci)

    # 4g. Back-Right Earthenware `시루떡` Rice-Cake Steamer & Ritual Wine Cup (x=38..44, y=8..15)
    # Dark clay siru pot (x=38..43, y=11..14)
    cv.fill_rect(38, 11, 43, 14, pal.c("brick", 2))
    cv.hline(37, 44, 12, pal.c("brick", 1))
    cv.vline(39, 11, 14, pal.c("brick", 4))
    # Layered rainbow/red-bean rice cake (`삼색 시루떡`, y=8..10)
    cv.hline(38, 43, 10, pal.c("moss", 4))
    cv.hline(38, 43, 9, wh6)
    cv.hline(39, 42, 8, pal.c("pink", 4))
    # Brass ritual wine cup (`제주 잔`, x=38..40, y=15..17)
    cv.hline(38, 40, 15, wh6)
    cv.hline(38, 40, 16, yl5)
    cv.put(39, 17, yl3)

    # 4h. Front-Right Shamanic Exorcism Trident (`삼지창`) & Brass 7-Bell Rattle (`칠성방울`, x=43..51, y=4..17)
    # Shamanic 3-pronged steel trident leaning diagonally (x=46..50, y=3..16)
    st0 = pal.c("steel", 0)
    st4 = pal.c("steel", 4)
    st6 = pal.c("steel", 6)
    # Wooden pole shaft
    cv.line(48, 9, 46, 16, pal.c("wood", 3))
    # Gleaming 3 steel prongs (center x=48 y=3..8, left x=46 y=4..7, right x=50 y=4..7)
    cv.vline(48, 3, 8, st6)
    cv.vline(46, 5, 7, st4)
    cv.put(46, 4, st6)
    cv.vline(50, 5, 7, st4)
    cv.put(50, 4, st6)
    cv.hline(46, 50, 8, st4)
    cv.put(48, 9, st0)
    # Fluttering crimson silk tassel tied beneath trident crossbar!
    cv.hline(49, 50, 9, pal.c("red", 4))
    cv.hline(50, 51, 10, pal.c("red", 3))
    cv.put_rc(51, 11, "red", 2)

    # Golden shamanic rattle bells (`무당 방울`) + folded Obanggi flags on front-right corner (x=42..46, y=13..17)
    cv.fill_rect(42, 14, 44, 16, yl4)
    cv.put(42, 14, yl5)
    cv.put(44, 15, yl5)
    cv.put(43, 16, yl2)
    cv.hline(44, 45, 17, pal.c("red", 4))

    return cv


# =============================================================================
# 6. oz-prop-talisman-sealed-well.png (3x3 = 48x48px)
# =============================================================================


def build_oz_prop_talisman_sealed_well(pal: FablePalette) -> PixelCanvas:
    """Build `oz-prop-talisman-sealed-well.png` (48x48px): Cursed Haunted Stone Well.

    Features:
      - Large 3/4 circular mossy fieldstone well mouth (`cx=23.5, cy=16.5, rx=18, ry=8.5` = ~42% top plane!)
      - Curved fieldstone courses w/ damp moss & lichen (`stone[0..6]`, `moss[0..5]`)
      - Heavy crisscrossed timber planks sealing the cursed dark abyss (`wood` / `darkwood`)
      - Rusted iron chains & heavy front padlock + sacred straw geumjul (`steel` + rust + `straw`)
      - 9 crisp yellow-red Korean `주사 부적` paper talismans sealing top & front wall!
    """
    cv = PixelCanvas(48, 48, pal)

    st0 = pal.c("stone", 0)  # Material contour (#2b203f, zero #000000!)
    st1 = pal.c("stone", 1)
    st2 = pal.c("stone", 2)
    st3 = pal.c("stone", 3)
    st4 = pal.c("stone", 4)
    st5 = pal.c("stone", 5)
    st6 = pal.c("stone", 6)
    ms1 = pal.c("moss", 1)
    ms2 = pal.c("moss", 2)
    ms3 = pal.c("moss", 3)
    ms4 = pal.c("moss", 4)

    # 1. Grounded 2-Step Circular Contact Shadow & Mossy Base Apron (y=35..45, x=3..45)
    cv.fill_ellipse_under(24.0, 39.5, 20.5, 5.5, pal.c("asphalt", 1))
    cv.fill_ellipse(24.0, 39.0, 18.5, 4.5, pal.c("asphalt", 0))

    # 2. 3/4 Cylindrical Mossy Fieldstone Wall (x=6..41, y=16..41)
    # Cylinder top ellipse: cx=23.5, cy=16.0, rx=17.5, ry=8.0
    # Cylinder bottom arc: cx=23.5, cy=33.5, rx=17.5, ry=7.5 (extends down to y=41 at center!)
    cx, rx = 23.5, 17.5
    for x in range(6, 42):
        nx = (x - cx) / rx
        if abs(nx) > 1.0:
            continue
        arc = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_top_front = int(round(16.0 + 8.0 * arc))
        y_bot = int(round(33.5 + 7.5 * arc))

        # Horizontal cylinder light factor: sunlit on left (nx < -0.15), cool dark shadow on right (nx > 0.35)
        for y in range(16, y_bot + 1):
            if y < y_top_front and (x not in (6, 41)):
                continue
            # Curved mortar courses following cylinder arc!
            local_y = y - int(round(4.5 * arc))
            course = local_y // 5
            joint_offset = 4 if (course % 2 == 1) else 0
            is_h_mortar = (local_y % 5) == 0
            is_v_mortar = ((x + joint_offset) % 8) == 0

            if x in (6, 41) or y == y_bot:
                cv.put(x, y, st0)
            elif is_h_mortar or is_v_mortar:
                # Damp moss in lower mortar joints!
                if y >= y_bot - 5 and (_hash2d(x, y, 31) % 3 == 0):
                    cv.put(x, y, ms1)
                else:
                    cv.put(x, y, st0 if nx > 0.25 else st1)
            else:
                # Stone block face with top-edge stone highlight and cylindrical lighting
                is_stone_top = ((local_y % 5) == 1)
                if nx < -0.35:
                    base_c = st5 if is_stone_top else st4
                elif nx < 0.15:
                    base_c = st4 if is_stone_top else st3
                elif nx < 0.55:
                    base_c = st3 if is_stone_top else st2
                else:
                    base_c = st2 if is_stone_top else st1
                cv.put(x, y, base_c)

    # Organic creeping moss clusters on damp fieldstone wall (left base, front cracks, right damp side)
    moss_patches = [
        (8, 32, 3, 4), (11, 35, 4, 4), (18, 37, 4, 3),
        (26, 38, 4, 3), (33, 35, 4, 4), (37, 30, 3, 5),
        (9, 23, 2, 3), (36, 24, 3, 3),
    ]
    for mx, my, mw, mh in moss_patches:
        for dy in range(mh):
            for dx in range(mw):
                if (dx == 0 and dy == 0) or (dx == mw - 1 and dy == mh - 1):
                    continue
                if cv.is_opaque(mx + dx, my + dy):
                    tone = ms4 if (dx == 0 and dy <= 1 and mx < 28) else (ms3 if dy < mh - 1 else ms2)
                    cv.put(mx + dx, my + dy, tone)

    # 3. 3/4 Circular Stone Coping Rim & Deep Cursed Abyss (`cx=23.5, cy=16.0, rx=18.0, ry=8.5`)
    for y in range(7, 26):
        for x in range(5, 43):
            dx = (x - 23.5) / 18.0
            dy = (y - 16.0) / 8.5
            r2 = dx * dx + dy * dy
            if r2 > 1.0:
                continue
            in_dx = (x - 23.5) / 13.0
            in_dy = (y - 16.2) / 5.5
            in_r2 = in_dx * in_dx + in_dy * in_dy

            if r2 >= 0.86:
                # Outer coping contour
                cv.put(x, y, st0)
            elif in_r2 >= 1.0:
                # 12 radial wedge coping stones around the 3/4 well lip!
                ang = math.atan2(y - 16.0, x - 23.5)
                wedge_joint = abs(math.sin(ang * 6.0)) < 0.11
                if wedge_joint:
                    cv.put(x, y, ms2 if (_hash2d(x, y, 77) % 3 == 0) else st1)
                elif dy < -0.25 and dx < 0.25:
                    cv.put(x, y, st6 if (_hash2d(x, y, 12) % 3 == 0) else st5)
                elif dx < 0.15:
                    cv.put(x, y, st4)
                else:
                    cv.put(x, y, st3 if dy < 0.3 else st2)
            elif in_r2 >= 0.78:
                # Inner stone drop-wall descending into darkness
                cv.put(x, y, st1 if dy > 0 else st0)
            else:
                # Pitch-dark haunted well shaft w/ eerie ghostly miasma ripple!
                cv.put_rc(x, y, "glass", 0)
                if (x - 23) ** 2 + (y - 17) ** 2 in (9, 10, 11) and y >= 16:
                    cv.put_rc(x, y, "teal", 1)

    # 4. Heavy Crisscrossed Weathered Timber Planks Sealing the Cursed Opening (y=7..25)
    w0 = pal.c("wood", 0)
    w2 = pal.c("wood", 2)
    w3 = pal.c("wood", 3)
    w4 = pal.c("wood", 4)
    w5 = pal.c("wood", 5)
    dw0 = pal.c("darkwood", 0)
    dw2 = pal.c("darkwood", 2)
    dw3 = pal.c("darkwood", 3)
    dw4 = pal.c("darkwood", 4)

    # Layer A: 3 heavy rough-hewn oak planks resting across the circular stone rim
    # Inset so the circular 3/4 stone coping rim (x=6..10, x=37..41, y=8..9, y=22..24) & dark abyss gaps stay clear!
    horiz_planks = [
        (12, 11, 35, 13),  # Back plank across upper rim
        (10, 15, 37, 17),  # Center plank across well mouth (leaves y=14 dark abyss slit!)
        (12, 19, 35, 21),  # Front plank across lower rim (leaves y=18 dark abyss slit!)
    ]
    for px0, py0, px1, py1 in horiz_planks:
        for py in range(py0, py1 + 1):
            for px in range(px0, px1 + 1):
                if (px == px0 and py == py0) or (px == px1 and py == py1):
                    continue
                if py == py0:
                    cv.put(px, py, dw4 if px < 28 else dw3)
                elif py == py1 or px in (px0, px1):
                    cv.put(px, py, dw0)
                else:
                    cv.put(px, py, dw3 if (px + py) % 3 != 0 else dw2)

    # Layer B: 2 diagonal X-bracing cedar/oak beams nailed across the planks (inside circular rim!)
    for step in range(22):
        bx1 = 13 + step
        by1 = 10 + (step * 12) // 21
        cv.put(bx1, by1 - 1, w5 if step < 14 else w4)
        cv.put(bx1, by1, w3 if step % 3 != 0 else w2)
        cv.put(bx1, by1 + 1, w0)

    for step in range(22):
        bx2 = 34 - step
        by2 = 10 + (step * 12) // 21
        cv.put(bx2, by2 - 1, w4 if step > 6 else w3)
        cv.put(bx2, by2, w3 if step % 4 != 0 else w2)
        cv.put(bx2, by2 + 1, w0)

    # Iron spike nail heads at plank ends
    for nx, ny in ((14, 12), (33, 12), (14, 20), (33, 20), (11, 16), (36, 16)):
        cv.put_rc(nx, ny, "steel", 5)
        cv.put_rc(nx + 1, ny, "steel", 1)

    # 5. Sacred Straw `금줄` Collar + Heavy Rusted Iron Chains & Padlock (`steel` + `rooftile` rust)
    # Sacred straw rope wrapped around upper stone collar (y=24..25)
    for rx in range(8, 40):
        arc_dy = int(round(2.0 * math.sqrt(max(0.0, 1.0 - ((rx - 23.5) / 17.0) ** 2))))
        ry = 23 + arc_dy
        cv.put_rc(rx, ry, "straw", 4 if rx % 2 == 0 else 2)
        cv.put_rc(rx, ry + 1, "straw", 0)

    # Heavy rusted iron chains crisscrossing the top planks & hanging down front wall to central padlock!
    stl0 = pal.c("steel", 0)
    stl2 = pal.c("steel", 2)
    stl4 = pal.c("steel", 4)
    stl5 = pal.c("steel", 5)
    rust = pal.c("rooftile", 2)

    def draw_chain_run(x0: int, y0: int, x1: int, y1: int) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            cx_i = int(round(x0 + (x1 - x0) * (i / steps)))
            cy_i = int(round(y0 + (y1 - y0) * (i / steps)))
            if i % 3 == 0:
                cv.put(cx_i, cy_i, stl5)
                cv.put(cx_i + 1, cy_i, stl0)
            elif i % 3 == 1:
                cv.put(cx_i, cy_i, rust if (i % 2 == 1) else stl2)
                cv.put(cx_i, cy_i + 1, stl0)
            else:
                cv.put(cx_i, cy_i, stl4)

    # Top X-chains binding the timber lid
    draw_chain_run(7, 13, 39, 19)
    draw_chain_run(39, 13, 7, 19)
    # Three vertical/diagonal front binding chains converging on central front padlock (x=23, y=28)
    draw_chain_run(14, 22, 15, 36)
    draw_chain_run(33, 22, 32, 36)
    draw_chain_run(15, 29, 22, 29)
    draw_chain_run(32, 29, 25, 29)
    draw_chain_run(23, 22, 23, 35)

    # Heavy Rusted Iron Padlock at front center (x=21..26, y=26..32)
    cv.stroke_rect(22, 26, 25, 28, stl0)  # Shackle
    cv.put(22, 27, stl4)
    cv.stroke_rect(21, 28, 26, 32, stl0)  # Lock body
    cv.fill_rect(22, 29, 25, 31, rust)
    cv.put(22, 29, stl4)
    cv.put_rc(23, 30, "yellow", 4)  # Brass keyhole escutcheon
    cv.put(24, 30, stl0)

    # 6. Abundant Yellow-Red Paper Talismans (`주사 부적` — 9 distinct talismans!)
    # Master 5x6 central seal talisman pasted right over the top chain intersection!
    draw_paper_talisman(cv, pal, 21, 13, 5, 6, seed=1)
    # 3 top-lid talismans sealing the planks
    draw_paper_talisman(cv, pal, 12, 12, 3, 5, seed=2)
    draw_paper_talisman(cv, pal, 32, 11, 3, 5, seed=4)
    draw_paper_talisman(cv, pal, 17, 18, 3, 4, seed=6)
    # 5 front stone wall & chain-seal talismans
    draw_paper_talisman(cv, pal, 9, 25, 3, 5, seed=8)
    draw_paper_talisman(cv, pal, 17, 27, 3, 6, seed=10)
    draw_paper_talisman(cv, pal, 28, 27, 3, 6, seed=12)
    draw_paper_talisman(cv, pal, 35, 25, 3, 5, seed=14)
    draw_paper_talisman(cv, pal, 11, 33, 3, 5, seed=16, peel_bottom_right=True)

    # Small broken wooden bucket stave / rusted chain coil on right ground base (x=39..43, y=36..40)
    cv.fill_rect(39, 37, 42, 40, dw2)
    cv.vline(39, 37, 40, w4)
    cv.hline(39, 42, 38, stl2)
    cv.put(43, 39, dw0)

    return cv


# =============================================================================
# Manifest, Strict Self-Validation & CLI Entrypoint
# =============================================================================


@dataclass(frozen=True)
class BuiltSpriteSpec:
    filename: str
    expected_w: int
    expected_h: int
    urban_class: str | None = None


SPRITE_MANIFEST: tuple[BuiltSpriteSpec, ...] = (
    BuiltSpriteSpec("oz-tree-sacred-dangsan.png", 48, 64, urban_class="tree-boulevard"),
    BuiltSpriteSpec("oz-veh-quarantine-ambulance.png", 80, 32, urban_class="truck-side"),
    BuiltSpriteSpec("oz-veh-police-barricade-car.png", 64, 32, urban_class="car-side"),
    BuiltSpriteSpec("oz-prop-jangseung-totem-pair.png", 48, 48, urban_class=None),
    BuiltSpriteSpec("oz-prop-exorcism-ritual-table.png", 64, 32, urban_class=None),
    BuiltSpriteSpec("oz-prop-talisman-sealed-well.png", 48, 48, urban_class=None),
)


def assert_canvas_clean(name: str, cv: PixelCanvas, spec: BuiltSpriteSpec, pal: FablePalette) -> None:
    """Verify dimensions, non-empty opacity, zero palette violations, zero alpha violations, zero #000000."""
    if (cv.w, cv.h) != (spec.expected_w, spec.expected_h):
        raise AssertionError(f"{name}: expected {spec.expected_w}x{spec.expected_h}, got {cv.w}x{cv.h}")

    opaque = 0
    min_x, max_x = cv.w, -1
    for y in range(cv.h):
        for x in range(cv.w):
            r, g, b, a = cv.px[y][x]
            if a not in (0, 255):
                raise AssertionError(f"{name}: alpha violation a={a} at ({x}, {y})")
            if a == 255:
                opaque += 1
                if x < min_x:
                    min_x = x
                if x > max_x:
                    max_x = x
                if (r, g, b) == (0, 0, 0):
                    raise AssertionError(f"{name}: pure black #000000 at ({x}, {y})")
                if (r, g, b) not in pal.allowed_rgb:
                    raise AssertionError(f"{name}: palette violation {(r, g, b)} at ({x}, {y})")

    if opaque == 0:
        raise AssertionError(f"{name}: empty sprite")

    if spec.urban_class == "car-side":
        body_w = max_x - min_x + 1
        if not (56 <= body_w <= 62):
            raise AssertionError(f"{name}: car-side body width {body_w}px outside 56..62px ({min_x}..{max_x})")


def generate_all(out_dir: Path, palette_path: Path, emit_x4: bool = False) -> list[Path]:
    """Generate all 6 Gold Standard G23 PNGs, run strict assertions, and write to `out_dir`."""
    pal = FablePalette(palette_path)
    builders = {
        "oz-tree-sacred-dangsan.png": build_oz_tree_sacred_dangsan,
        "oz-veh-quarantine-ambulance.png": build_oz_veh_quarantine_ambulance,
        "oz-veh-police-barricade-car.png": build_oz_veh_police_barricade_car,
        "oz-prop-jangseung-totem-pair.png": build_oz_prop_jangseung_totem_pair,
        "oz-prop-exorcism-ritual-table.png": build_oz_prop_exorcism_ritual_table,
        "oz-prop-talisman-sealed-well.png": build_oz_prop_talisman_sealed_well,
    }

    built: dict[str, PixelCanvas] = {}
    for spec in SPRITE_MANIFEST:
        cv = builders[spec.filename](pal)
        assert_canvas_clean(spec.filename, cv, spec, pal)
        built[spec.filename] = cv

    written: list[Path] = []
    out_dir.mkdir(parents=True, exist_ok=True)
    for spec in SPRITE_MANIFEST:
        dst = out_dir / spec.filename
        built[spec.filename].save(dst, also_x4=emit_x4)
        written.append(dst)
        print(f"[G23] Wrote {dst} ({spec.expected_w}x{spec.expected_h})")
    return written


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate Gold Standard G23 occult-zombie sacred tree, vehicles & ritual props (6 PNGs)."
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_STAGE_DIR,
        help="Destination directory for generated 1x PNGs",
    )
    parser.add_argument(
        "--palette",
        type=Path,
        default=DEFAULT_PALETTE_PATH,
        help="Path to locked occult-zombie.json palette",
    )
    parser.add_argument(
        "--x4",
        action="store_true",
        help="Also write nearest-neighbor 4x preview PNGs (*-x4.png)",
    )
    args = parser.parse_args()
    generate_all(args.out_dir, args.palette, emit_x4=args.x4)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
