#!/usr/bin/env python3
"""OGv2 Gold Standard Wave 3 (V21) — Hunter-Gate Dimensional Gates & Command Structures.

Handcrafted 3/4 RPG pixel-art generator strictly locked to `palettes/hunter-gate.json`
with zero pure-black pixels (`#000000 = 0`), material-specific `ramp[0]` soft contours,
deep 3/4 top planes, multi-arm logarithmic vortex shading, 2-tone opaque ground contact
shadows, and strict Mode-1 (`방식 1`) framed fascia signboards featuring pure Pixel-Art
Pictogram Emblems ONLY (ZERO text/letters).

Generates 4 Hunter-Gate Pieces:
  1. hg-f18-str-gold-gate-national.png    (5x5 =  80x80px,  type: structure)
  2. hg-f18-str-purple-gate-chaos.png     (4x5 =  64x80px,  type: structure)
  3. hg-f18-str-gate-containment-arch.png (7x5 = 112x80px,  type: structure, signSlot: dx=2, dy=1, w=3, h=1)
  4. hg-f18-str-raid-command-tent.png     (6x5 =  96x80px,  type: building,  signSlot: dx=1, dy=2, w=4, h=1)
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
DEFAULT_PIECES_DIR = ROOT / "tiledata" / "hunter-gate" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = ROOT / "tiledata" / "hunter-gate" / "ogv2-f180" / "meta_v21.json"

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
    if idx < 0:
        return arr[0]
    if idx >= len(arr):
        return arr[-1]
    return arr[idx]


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    """Pixel-exact RGBA canvas with material-ramp shading helpers."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]
        self._color_to_ramp: dict[Color, tuple[str, int]] = {}
        for rname, cols in R.items():
            for i, col in enumerate(cols):
                if col not in self._color_to_ramp:
                    self._color_to_ramp[col] = (rname, i)

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def p_under(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[y][x][3] == 0:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        for y in range(ya, yb + 1):
            row = self.px[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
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

    def darken_at(self, x: int, y: int, steps: int = 1) -> None:
        c = self.get(x, y)
        if c[3] == 0:
            return
        info = self._color_to_ramp.get(c)
        if info is not None:
            rname, idx = info
            self.p(x, y, C(rname, max(0, idx - steps)))

    def darken_rect(self, x0: int, y0: int, x1: int, y1: int, steps: int = 1) -> None:
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.darken_at(x, y, steps)

    def save(self, path: Path) -> None:
        img = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.px for px in row]
        img.putdata(flat)
        img.save(path, format="PNG")


# ==============================================================================
# Shared Hunter-Gate Architectural & Energy Helpers
# ==============================================================================
def draw_ellipse_shadow(
    cv: Canvas, cx: float, cy: float, rx: float, ry: float, inner_c: Color, outer_c: Color
) -> None:
    """2-tone opaque ground contact shadow ellipse."""
    y0 = max(0, int(math.floor(cy - ry)))
    y1 = min(cv.h - 1, int(math.ceil(cy + ry)))
    x0 = max(0, int(math.floor(cx - rx)))
    x1 = min(cv.w - 1, int(math.ceil(cx + rx)))
    for y in range(y0, y1 + 1):
        dy = (y - cy) / ry
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                cv.p_under(x, y, inner_c if d2 <= 0.62 else outer_c)


def draw_rect_shadow(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """2-tone opaque rectangular contact shadow with clipped corners."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if x in (x0, x1) and y in (y0, y1):
                continue
            edge = min(x - x0, x1 - x, y1 - y)
            cv.p_under(x, y, C("asphalt", 0) if (y <= y0 + 1 and edge >= 2) else C("pavement", 0))


def draw_obelisk_pillar(
    cv: Canvas,
    x0: int,
    y_top: int,
    w: int,
    y_bot: int,
    inner_right: bool,
    glow_ramp: str,
    stone_ramp: str = "stone",
    rune_glow: bool = True,
) -> None:
    """3/4 faceted broken stone/obsidian obelisk spire with rift-lit inner edge."""
    tip_h = max(4, w - 1)
    mid_x = x0 + w // 2
    for y in range(y_top, y_bot + 1):
        if y < y_top + tip_h:
            span = max(1, int(round((y - y_top + 1) * w / tip_h)))
            if inner_right:
                lx = x0 + (w - span) // 2
            else:
                lx = x0 + (w - span + 1) // 2
            rx = lx + span - 1
        else:
            lx, rx = x0, x0 + w - 1

        for x in range(lx, rx + 1):
            if x in (lx, rx) or y in (y_top, y_bot):
                cv.p(x, y, C("kuro", 0))
                continue
            # Inner edge facing the dimensional rift catches bright energy rim-light
            if inner_right and x >= rx - 2:
                cv.p(x, y, C(glow_ramp, 4 if x == rx - 1 else 3))
            elif (not inner_right) and x <= lx + 2:
                cv.p(x, y, C(glow_ramp, 4 if x == lx + 1 else 3))
            elif y < y_top + tip_h + 2:
                # 3/4 top bevel facet
                cv.p(x, y, C(stone_ramp, 5 if x <= mid_x else 3))
            else:
                # Vertical shaft facets (sunlit left vs shadowed right)
                cv.p(x, y, C(stone_ramp, 4 if x < mid_x else 2))

    # Base pedestal block (2px wider if space allows)
    if y_bot - y_top >= 12:
        py0 = y_bot - 3
        cv.rect(x0 - 1, py0, x0 + w, y_bot, C("kuro", 0))
        cv.hline(x0, x0 + w - 1, py0 + 1, C(stone_ramp, 4))
        cv.rect(x0, py0 + 2, x0 + w - 1, y_bot - 1, C(stone_ramp, 2))

    # Carved glowing vertical rune incisions
    if rune_glow and w >= 6 and (y_bot - y_top) >= 14:
        rx_rune = x0 + (w // 2 if inner_right else (w - 1) // 2)
        for ry in range(y_top + tip_h + 2, y_bot - 5, 3):
            cv.p(rx_rune, ry, C("white", 6) if ry % 6 == 0 else C(glow_ramp, 5))
            cv.p(rx_rune, ry + 1, C(glow_ramp, 4))


def draw_floating_shard(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    glow_ramp: str,
    rune: bool = True,
) -> None:
    """Levitating 3/4 faceted granite/obsidian shard lit from below by the gate."""
    for dy in range(-ry, ry + 1):
        row_w = max(1, rx - abs(dy) * rx // (ry + 1))
        for dx in range(-row_w, row_w + 1):
            x, y = cx + dx, cy + dy
            edge = (abs(dx) == row_w) or (abs(dy) == ry)
            if edge:
                if dy >= ry - 1:
                    cv.p(x, y, C(glow_ramp, 3))
                else:
                    cv.p(x, y, C("kuro", 0))
            elif dy >= ry - 2:
                # Underside bathed in molten rift light
                cv.p(x, y, C(glow_ramp, 5 if dy == ry - 1 else 4))
            elif dy <= -ry + 2:
                # 3/4 sunlit top plane
                cv.p(x, y, C("stone", 5 if dx <= 0 else 4))
            else:
                cv.p(x, y, C("stone", 3 if dx < 0 else 1))
    if rune and rx >= 3 and ry >= 3:
        cv.p(cx, cy - 1, C("white", 6))
        cv.p(cx, cy, C(glow_ramp, 5))


def draw_lightning_arc(
    cv: Canvas, pts: list[tuple[int, int]], core_c: Color, mid_c: Color, halo_c: Color
) -> None:
    """Crisp 1px jagged mana lightning bolt with 4-neighbor coronal glow."""
    bolt_pixels: list[tuple[int, int]] = []
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            bolt_pixels.append((x, y))
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    for bx, by in bolt_pixels:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = bx + ox, by + oy
            cur = cv.get(nx, ny)
            if cur[3] == 0:
                cv.p(nx, ny, halo_c)
            elif cur not in (core_c, mid_c):
                cv.p(nx, ny, mid_c)
    for i, (bx, by) in enumerate(bolt_pixels):
        cv.p(bx, by, core_c if (i % 3 != 2) else mid_c)


def draw_hazard_chevron_strip(
    cv: Canvas, x0: int, x1: int, y0: int, y1: int, period: int = 6
) -> None:
    """Crisp diagonal amber-and-dark-slate hazard trim strip."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            phase = (x + (y - y0)) % period
            if phase < period // 2:
                cv.p(x, y, C("orange", 5 if y == y0 else 4))
            else:
                cv.p(x, y, C("kuro", 1))


# ==============================================================================
# 1. hg-f18-str-gold-gate-national (5x5 = 80x80px)
# ==============================================================================
def build_gold_gate_national() -> Canvas:
    """National-Level Golden Dimensional Gate (5x5 = 80x80px).

    Colossal swirling golden-amber (`cha`/`aka`/`orange`) dimensional rift floating
    above shattered 3/4 granite plaza steps with levitating rune obelisk shards.
    """
    cv = Canvas(80, 80)

    # A. 2-Tone Opaque Ground Contact Shadow (`y=69..78, x=6..73`)
    draw_ellipse_shadow(cv, 39.5, 73.5, 34.0, 5.2, C("kuro", 0), C("pavement", 0))

    # B. Shattered 3/4 Granite Steps & Radial Molten-Gold Fissures (`y=59..77`)
    # Upper shattered octagonal altar deck (`y=59..68, x=15..64`)
    for y in range(59, 69):
        t = (y - 59) / 9.0
        half = int(round(19 + t * 6))
        lx, rx = 40 - half, 39 + half
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 59:
                cv.p(x, y, C("stone", 0))
            else:
                dx = x - 39.5
                dy = (y - 63.0) * 2.1
                ang = math.atan2(dy, dx)
                # Radial molten-gold cracks splitting the granite altar
                fissure = (
                    abs(dx) <= 1.2
                    or abs(dx + (y - 63) * 1.8) <= 1.1
                    or abs(dx - (y - 63) * 1.9) <= 1.1
                    or abs(y - 63) == 0 and abs(dx) < 16
                )
                if fissure:
                    cv.p(x, y, C("orange", 5) if (x + y) % 2 == 0 else C("cha", 7))
                elif abs(ang) > 0 and ((x + y * 2) % 9 == 0):
                    cv.p(x, y, C("stone", 2))
                else:
                    dist_c = math.hypot(dx, dy * 0.6)
                    if dist_c < 13:
                        cv.p(x, y, C("cha", 6 if (x + y) % 3 else 5))
                    else:
                        cv.p(x, y, C("stone", 5 if x < 40 else 4))

    # Lower shattered granite steps (`y=68..76, x=11..68`) — 2 stepped risers + treads
    step_blocks = [
        (11, 21, 68, 74),
        (23, 33, 69, 76),
        (35, 44, 70, 77),
        (46, 56, 69, 76),
        (58, 68, 68, 74),
    ]
    # Molten golden glow between shattered step joints
    for gx in (22, 34, 45, 57):
        cv.vline(gx, 68, 75, C("orange", 4))
        cv.p(gx, 69, C("white", 6))
        cv.p(gx, 70, C("orange", 5))

    for bx0, bx1, by0, by1 in step_blocks:
        cv.rect(bx0, by0, bx1, by1, C("stone", 0))
        # 3/4 sunlit granite step tread (top 2px)
        for x in range(bx0 + 1, bx1):
            cv.p(x, by0 + 1, C("concrete", 6 if x < 40 else 5))
            cv.p(x, by0 + 2, C("stone", 5 if x < 40 else 4))
        # Vertical step riser
        for y in range(by0 + 3, by1):
            for x in range(bx0 + 1, bx1):
                if (x - bx0) == (bx1 - bx0) // 2 and y >= by0 + 4:
                    cv.p(x, y, C("stone", 1))
                else:
                    cv.p(x, y, C("stone", 3 if x < 40 else 2))

    # C. Colossal Swirling Golden-Amber Dimensional Rift (`center = (39.5, 37.5)`)
    cx, cy = 39.5, 37.5
    for y in range(7, 66):
        for x in range(9, 71):
            dx = x - cx
            dy = (y - cy) * 1.03
            r = math.hypot(dx, dy)
            theta = math.atan2(dy, dx)

            # Organic ragged flame-spiral outer silhouette
            r_max = (
                26.2
                + 2.4 * math.sin(3.0 * theta + 0.55)
                + 1.7 * math.cos(5.0 * theta - 1.15)
                + 1.1 * math.sin(8.0 * theta + 2.1)
            )
            # Pinch slightly into the altar epicenter at the very bottom
            if dy > 16:
                r_max -= (dy - 16) * 0.35

            if r > r_max:
                continue

            # Outer dark bronze-plum rift contour (`cha[0]`/`aka[0]`/`orange[0]`)
            if r >= r_max - 1.35:
                cv.p(x, y, C("cha", 0) if (x + y) % 2 == 0 else C("aka", 0))
                continue

            # Eclipsed Singularity Eye (`r <= 5.4`)
            if r <= 5.4:
                if r <= 1.6:
                    cv.p(x, y, C("white", 6))
                elif r <= 2.6:
                    cv.p(x, y, C("orange", 5))
                elif r <= 4.3:
                    cv.p(x, y, C("kuro", 0))
                else:
                    cv.p(x, y, C("cha", 0))
                continue

            # Inner blinding white-gold accretion ring (`5.4 < r <= 9.2`)
            spiral_3 = math.sin(3.0 * theta - 0.34 * r + 0.9)
            spiral_2 = math.cos(2.0 * theta - 0.26 * r - 0.4)
            swirl = 0.68 * spiral_3 + 0.32 * spiral_2

            if r <= 9.2:
                if swirl > 0.15:
                    cv.p(x, y, C("white", 6) if swirl > 0.52 else C("aka", 7))
                elif swirl > -0.35:
                    cv.p(x, y, C("orange", 5))
                else:
                    cv.p(x, y, C("orange", 3))
                continue

            # Main 3-Arm Logarithmic Golden-Amber Spiral Vortex (`9.2 < r < r_max - 1.35`)
            radial_fade = (r - 9.0) / max(1.0, (r_max - 9.0))
            energy = swirl - 0.32 * radial_fade

            if energy > 0.58:
                cv.p(x, y, C("white", 6) if r < 15.0 else C("orange", 5))
            elif energy > 0.34:
                cv.p(x, y, C("aka", 7) if (x + y) % 3 == 0 else C("cha", 7))
            elif energy > 0.10:
                cv.p(x, y, C("orange", 4) if (x * 3 + y) % 2 == 0 else C("cha", 6))
            elif energy > -0.14:
                cv.p(x, y, C("orange", 3) if radial_fade < 0.65 else C("aka", 5))
            elif energy > -0.38:
                cv.p(x, y, C("cha", 4) if radial_fade < 0.55 else C("orange", 2))
            elif energy > -0.62:
                cv.p(x, y, C("aka", 2) if (x + y) % 2 == 0 else C("cha", 2))
            else:
                # Deep abyssal rift pocket between golden spiral arms (like S-rank gate)
                cv.p(x, y, C("kuro", 0) if radial_fade > 0.45 else C("cha", 1))

    # D. Flanking Broken Granite-Obsidian Rune Obelisk Pillars (`y=34..72`)
    # Outer short spires
    draw_obelisk_pillar(cv, 5, 50, 6, 71, inner_right=True, glow_ramp="orange", rune_glow=False)
    draw_obelisk_pillar(cv, 69, 50, 6, 71, inner_right=False, glow_ramp="orange", rune_glow=False)
    # Mid tall rune obelisks
    draw_obelisk_pillar(cv, 10, 36, 7, 72, inner_right=True, glow_ramp="orange", rune_glow=True)
    draw_obelisk_pillar(cv, 63, 36, 7, 72, inner_right=False, glow_ramp="orange", rune_glow=True)
    # Foreground stout rune obelisks flanking the steps
    draw_obelisk_pillar(cv, 16, 45, 8, 74, inner_right=True, glow_ramp="orange", rune_glow=True)
    draw_obelisk_pillar(cv, 56, 45, 8, 74, inner_right=False, glow_ramp="orange", rune_glow=True)

    # E. Halo Crown of Levitating Rune Obelisk Shards & Golden Mana Tethers (`y=2..32`)
    shards = [
        (40, 6, 4, 4, True),    # Crown keystone rune shard
        (24, 9, 4, 3, True),    # Upper-left rune shard
        (55, 9, 4, 3, True),    # Upper-right rune shard
        (12, 19, 4, 3, True),   # Mid-left rune shard
        (67, 19, 4, 3, True),   # Mid-right rune shard
        (7, 31, 3, 3, False),   # Lower-left fragment
        (72, 31, 3, 3, False),  # Lower-right fragment
    ]
    # Golden tether rays connecting floating shards into the rift core
    tethers = [
        ((40, 10), (40, 20)),
        ((26, 12), (33, 24)),
        ((53, 12), (46, 24)),
        ((15, 21), (26, 30)),
        ((64, 21), (53, 30)),
    ]
    for (tx0, ty0), (tx1, ty1) in tethers:
        cv.line(tx0, ty0, tx1, ty1, C("orange", 5))
        cv.p((tx0 + tx1) // 2, (ty0 + ty1) // 2, C("white", 6))

    # Halo arc ring sparkles between shards
    for hx, hy in (
        (31, 6), (32, 6), (47, 6), (48, 6),
        (17, 13), (18, 12), (61, 12), (62, 13),
        (9, 25), (70, 25),
    ):
        cv.p(hx, hy, C("cha", 7))

    for sx, sy, srx, sry, srune in shards:
        draw_floating_shard(cv, sx, sy, srx, sry, glow_ramp="orange", rune=srune)

    # Floating golden mana embers around silhouette
    for ex, ey, ec in (
        (16, 7, C("orange", 5)),
        (63, 7, C("orange", 5)),
        (5, 23, C("aka", 7)),
        (74, 23, C("aka", 7)),
        (31, 56, C("white", 6)),
        (48, 55, C("white", 6)),
        (39, 64, C("white", 6)),
    ):
        cv.p(ex, ey, ec)

    return cv


# ==============================================================================
# 2. hg-f18-str-purple-gate-chaos (4x5 = 64x80px)
# ==============================================================================
def build_purple_gate_chaos() -> Canvas:
    """Chaos Abyssal Purple Rift Gate (4x5 = 64x80px).

    Jagged dark-violet/navy/pink abyssal vortex tearing open cracked urban
    asphalt with levitating road debris, amethyst fangs & mana lightning arcs.
    """
    cv = Canvas(64, 80)

    # A. 2-Tone Opaque Ground Contact Shadow (`y=70..78, x=4..59`)
    draw_ellipse_shadow(cv, 31.5, 74.0, 27.5, 4.8, C("darkwood", 0), C("asphalt", 0))

    # B. Ruptured & Heaving Urban Asphalt Road Base (`y=60..77, x=5..58`)
    for y in range(60, 77):
        t = (y - 60) / 16.0
        half = int(round(19 + t * 8))
        lx, rx = 32 - half, 31 + half
        for x in range(lx, rx + 1):
            # Jagged outer asphalt tear boundary
            jag = ((x * 5 + y * 3) % 4 == 0) and (x in (lx, rx) or y == 76)
            if jag:
                continue
            if x in (lx, rx) or y in (60, 76):
                cv.p(x, y, C("asphalt", 0))
                continue

            dx = x - 31.5
            # Central glowing abyssal fault trench + branching cracks
            in_main_fault = abs(dx + math.sin(y * 0.6) * 1.5) <= (2.6 - t * 1.1)
            in_branch_l = (y >= 65) and abs((x - 18) - (y - 68) * 1.4) <= 0.9
            in_branch_r = (y >= 64) and abs((x - 45) + (y - 68) * 1.3) <= 0.9

            if in_main_fault:
                cv.p(x, y, C("pink", 5) if abs(dx) < 0.9 else C("pink", 2))
            elif in_branch_l or in_branch_r:
                cv.p(x, y, C("pink", 3) if (x + y) % 2 == 0 else C("navy", 4))
            elif y >= 73:
                # Broken vertical asphalt slab thickness edge
                cv.p(x, y, C("asphalt", 1 if (x % 5 == 0) else 2))
            else:
                # Torn 3/4 asphalt top surface + broken white street lane marking on left slab
                if 13 <= x <= 21 and 68 <= y <= 70:
                    cv.p(x, y, C("lane", 5 if y == 68 else 3))
                else:
                    n = _hnoise(x, y, 41) % 5
                    tone = 3 if (x < 30 and n < 3) else (2 if n != 4 else 4)
                    cv.p(x, y, C("tarmac", tone))

    # C. Jagged Vertical-Slash Dark-Violet / Navy / Pink Abyssal Vortex (`y=3..67`)
    cx, cy = 31.5, 36.5
    for y in range(3, 68):
        for x in range(7, 57):
            dx = (x - cx) * 1.32  # Narrower horizontally -> tall menacing rift tear!
            dy = y - cy
            r = math.hypot(dx, dy)
            theta = math.atan2(dy, dx)

            # Pinch top & bottom into sharp dimensional slash tips + jagged side claws
            pinch = 4.2 * (abs(math.sin(theta)) ** 3)
            serration = (
                2.5 * math.sin(6.0 * theta + 0.8)
                + 1.6 * math.cos(9.0 * theta - 0.5)
            )
            r_max = 25.5 + pinch * 0.9 + serration
            if r > r_max:
                continue

            if r >= r_max - 1.4:
                cv.p(x, y, C("darkwood", 0) if (x + y) % 2 == 0 else C("navy", 0))
                continue

            # Vertical Cat-Eye Abyssal Singularity Slit (`abs(dx) <= 3.6, abs(dy) <= 9.0`)
            slit_d = math.hypot(dx * 1.9, dy * 0.65)
            if slit_d <= 6.2:
                if abs(dx) <= 0.9 and abs(dy) <= 4.5:
                    cv.p(x, y, C("white", 6) if abs(dy) <= 1.5 else C("pink", 5))
                elif slit_d <= 4.6:
                    cv.p(x, y, C("darkwood", 0))
                else:
                    cv.p(x, y, C("pink", 4) if (x + y) % 2 == 0 else C("navy", 5))
                continue

            # Counter-rotating chaotic spiral arms (dark-violet / navy / pink)
            s_cw = math.sin(3.0 * theta + 0.36 * r - 0.5)
            s_ccw = math.cos(4.0 * theta - 0.24 * r + 1.1)
            chaos = 0.65 * s_cw + 0.35 * s_ccw
            fade = max(0.0, (r - 6.0) / max(1.0, r_max - 6.0))
            val = chaos - 0.28 * fade

            if val > 0.58:
                cv.p(x, y, C("pink", 5) if r < 15.0 else C("pink", 4))
            elif val > 0.34:
                cv.p(x, y, C("navy", 5) if (x + y) % 2 == 0 else C("pink", 3))
            elif val > 0.10:
                cv.p(x, y, C("navy", 4) if (x * 2 + y) % 3 != 0 else C("red", 2))
            elif val > -0.15:
                cv.p(x, y, C("navy", 3) if fade < 0.6 else C("pink", 1))
            elif val > -0.40:
                cv.p(x, y, C("red", 1) if (x + y) % 2 == 0 else C("navy", 2))
            elif val > -0.62:
                cv.p(x, y, C("red", 0) if (x + y) % 3 == 0 else C("navy", 1))
            else:
                cv.p(x, y, C("darkwood", 0))

    # D. Erupting Dark-Amethyst Rift Crystal Fangs & Levitating Asphalt Chunks
    draw_obelisk_pillar(cv, 8, 49, 6, 70, inner_right=True, glow_ramp="pink", stone_ramp="kawara", rune_glow=False)
    draw_obelisk_pillar(cv, 50, 49, 6, 70, inner_right=False, glow_ramp="pink", stone_ramp="kawara", rune_glow=False)
    draw_obelisk_pillar(cv, 14, 55, 6, 73, inner_right=True, glow_ramp="pink", stone_ramp="kawara", rune_glow=False)
    draw_obelisk_pillar(cv, 44, 55, 6, 73, inner_right=False, glow_ramp="pink", stone_ramp="kawara", rune_glow=False)

    # Levitating torn asphalt & dark crystal shards around the chaos rift
    for sx, sy, srx, sry in (
        (13, 15, 3, 3),
        (50, 14, 3, 3),
        (8, 32, 3, 2),
        (55, 31, 3, 2),
    ):
        draw_floating_shard(cv, sx, sy, srx, sry, glow_ramp="pink", rune=False)

    # E. Branching Violet-Pink-White Mana Lightning Arcs
    arcs = [
        # Upper-left lightning fork
        [(28, 25), (22, 18), (24, 13), (17, 8)],
        # Upper-right lightning fork
        [(35, 24), (41, 17), (39, 12), (47, 7)],
        # Mid-left arc snapping to floating debris
        [(24, 36), (17, 34), (14, 38), (9, 36)],
        # Mid-right arc snapping outward
        [(39, 37), (46, 35), (49, 40), (55, 38)],
        # Grounding bolts striking into cracked asphalt
        [(29, 49), (25, 57), (27, 62), (21, 69)],
        [(34, 49), (38, 56), (36, 61), (43, 69)],
    ]
    for pts in arcs:
        draw_lightning_arc(cv, pts, C("white", 6), C("pink", 5), C("navy", 4))

    return cv


# ==============================================================================
# 3. hg-f18-str-gate-containment-arch (7x5 = 112x80px, signSlot: dx=2,dy=1,w=3,h=1)
# ==============================================================================
def draw_arch_pictogram_sign(cv: Canvas) -> None:
    """Mode-1 (`방식 1`) Pictogram Signboard at `signSlot` (`x=32..79, y=16..31`).

    Features a beveled Hunter Kite/Aegis Shield Emblem (`x=39..51`) + Golden-Amber
    Hazard Warning Triangle Emblem (`x=57..71`) on a recessed dark-navy armored
    fascia board. Strictly ZERO letters/numbers/text!
    """
    # Outer recessed frame (`x=32..79, y=16..31`)
    cv.rect(32, 16, 79, 31, C("steel", 0))
    # Metallic golden-amber bezel (`x=33..78, y=17..30`)
    cv.hline(33, 78, 17, C("orange", 5))
    cv.vline(33, 17, 30, C("orange", 4))
    cv.hline(33, 78, 30, C("orange", 3))
    cv.vline(78, 17, 30, C("orange", 3))
    # Corner rivets
    for rx, ry in ((33, 17), (78, 17), (33, 30), (78, 30)):
        cv.p(rx, ry, C("cha", 7))

    # Deep matte dark-navy signboard field (`x=34..77, y=18..29`)
    for y in range(18, 30):
        for x in range(34, 78):
            sheen = ((x + y) % 11 == 0)
            cv.p(x, y, C("navy", 1) if sheen else C("navy", 0))

    # Flanking mini telemetry LED bars (`x=35..36` and `x=75..76`)
    for lx in (35, 75):
        cv.rect(lx, 19, lx + 1, 28, C("steel", 1))
        cv.p(lx, 20, C("teal", 5))
        cv.p(lx, 23, C("glass", 6))
        cv.p(lx, 26, C("orange", 5))

    # --- Pictogram 1 (Left, center x=45, y=19..28): Hunter Aegis Kite Shield ---
    # Shield row half-widths from y=19..28 (10px tall, up to 11px wide)
    shield_half = [4, 5, 5, 5, 5, 4, 4, 3, 2, 0]
    scx = 45
    for i, hw in enumerate(shield_half):
        sy = 19 + i
        for dx in range(-hw, hw + 1):
            sx = scx + dx
            edge = (abs(dx) == hw) or (i == 0) or (i == 9)
            if edge:
                if i == 0 or dx < 0:
                    cv.p(sx, sy, C("white", 6) if i <= 2 else C("steel", 6))
                else:
                    cv.p(sx, sy, C("steel", 4))
            else:
                # Sapphire-cyan mana crest inside shield
                md = abs(dx) + abs(i - 4)
                if md == 0:
                    cv.p(sx, sy, C("white", 6))
                elif md == 1:
                    cv.p(sx, sy, C("glass", 6))
                elif md == 2:
                    cv.p(sx, sy, C("blue", 4))
                else:
                    cv.p(sx, sy, C("navy", 2) if dx >= 0 else C("blue", 2))
    # Small golden chevron wings flanking top of shield
    cv.p(39, 21, C("orange", 5))
    cv.p(39, 22, C("orange", 4))
    cv.p(51, 21, C("orange", 5))
    cv.p(51, 22, C("orange", 4))

    # --- Pictogram 2 (Right, center x=64, y=19..28): Golden Warning Triangle ---
    # Crisp 10px-tall equilateral hazard triangle (`y=19..28`, base `x=57..71`)
    tcx = 64
    for i in range(10):
        ty = 19 + i
        hw = (i * 7 + 4) // 9  # 0, 1, 2, 2, 3, 4, 5, 5, 6, 7
        for dx in range(-hw, hw + 1):
            tx = tcx + dx
            dist_edge = hw - abs(dx)
            if i == 9 or dist_edge <= 1:
                # Bright golden-amber hazard triangle frame
                if i <= 1 or (dx <= 0 and i < 9):
                    cv.p(tx, ty, C("orange", 5) if i > 0 else C("white", 6))
                else:
                    cv.p(tx, ty, C("orange", 4))
            else:
                cv.p(tx, ty, C("kuro", 0))

    # Pure geometric hazard zig-zag / spark bolt inside triangle (no text glyph!)
    cv.p(65, 22, C("white", 6))
    cv.p(64, 23, C("white", 6))
    cv.p(63, 24, C("orange", 5))
    cv.p(64, 24, C("white", 6))
    cv.p(65, 24, C("orange", 5))
    cv.p(64, 25, C("white", 6))
    cv.p(63, 26, C("orange", 5))


def draw_armored_pylon(cv: Canvas, x0: int, is_left: bool) -> None:
    """30px-wide 3/4 armored steel containment pylon (`x0..x0+29`, `y=32..77`)."""
    x1 = x0 + 29
    # 2-tone ground contact shadow strictly within pylon footprint (`x0..x1, y=75..79`)
    draw_rect_shadow(cv, x0, 75, x1, 79)

    # Main pylon body (`y=32..66`)
    # Left pylon has shadowed inner right cheek (`x1-3..x1`);
    # Right pylon has sunlit inner left cheek (`x0..x0+3`) for true 3/4 archway depth!
    for y in range(32, 67):
        for x in range(x0 + 1, x1):
            if x in (x0 + 1, x1 - 1):
                cv.p(x, y, C("steel", 0))
            elif is_left and x >= x1 - 4:
                # Shadowed 3/4 inner arch jamb cheek
                cv.p(x, y, C("steel", 1 if x > x1 - 4 else 2))
            elif (not is_left) and x <= x0 + 4:
                # Sunlit 3/4 inner arch jamb cheek
                cv.p(x, y, C("steel", 5 if x == x0 + 4 else 4))
            else:
                # Front armored steel face with horizontal rib joints every 8px
                if y in (32, 33):
                    cv.p(x, y, C("steel", 1))
                elif (y - 32) % 9 == 0:
                    cv.p(x, y, C("steel", 2))
                elif (y - 32) % 9 == 1:
                    cv.p(x, y, C("steel", 5 if x < (x0 + x1) // 2 else 4))
                else:
                    cv.p(x, y, C("ibushi", 4 if x < (x0 + x1) // 2 else 3))

    # Recessed Vertical Sapphire Mana Suppression Core Tube (`y=36..63`, width 8px)
    core_x0 = (x0 + 10) if is_left else (x0 + 12)
    core_x1 = core_x0 + 7
    cv.rect(core_x0 - 1, 35, core_x1 + 1, 64, C("kuro", 0))
    for y in range(36, 64):
        if y in (42, 49, 56):
            # Steel containment clamp rings across the plasma tube
            cv.hline(core_x0, core_x1, y, C("steel", 5))
            cv.p(core_x0, y, C("steel", 2))
            cv.p(core_x1, y, C("steel", 2))
        else:
            for x in range(core_x0, core_x1 + 1):
                dx = abs(x - (core_x0 + 3.5))
                if dx < 1.0:
                    cv.p(x, y, C("white", 6) if (y % 4 != 0) else C("glass", 6))
                elif dx < 2.2:
                    cv.p(x, y, C("glass", 5))
                elif dx < 3.2:
                    cv.p(x, y, C("blue", 4))
                else:
                    cv.p(x, y, C("blue", 1))

    # Outer side armor buttress fin (`y=42..66`)
    if is_left:
        for y in range(42, 67):
            bx = max(x0, x0 + 3 - (y - 42) // 6)
            cv.vline(bx, y, y, C("steel", 0))
            if bx + 1 <= x0 + 3:
                cv.hline(bx + 1, x0 + 3, y, C("steel", 5 if y < 52 else 4))
    else:
        for y in range(42, 67):
            bx = min(x1, x1 - 3 + (y - 42) // 6)
            cv.vline(bx, y, y, C("steel", 0))
            if x1 - 3 <= bx - 1:
                cv.hline(x1 - 3, bx - 1, y, C("steel", 2))

    # Inner checkpoint laser/mana scanner sensor pod (`y=50..58`)
    sx0 = (x1 - 4) if is_left else (x0 + 1)
    cv.rect(sx0, 50, sx0 + 2, 58, C("kuro", 0))
    cv.vline(sx0 + 1, 51, 57, C("teal", 5))
    cv.p(sx0 + 1, 53, C("white", 6))
    cv.p(sx0 + 1, 55, C("orange", 5))

    # Heavy Flared Concrete & Steel Blast Plinth (`y=66..76`, `x0..x1`)
    cv.rect(x0, 66, x1, 76, C("steel", 0))
    # 3/4 sloped plinth top bevel (`y=67..69`)
    cv.hline(x0 + 1, x1 - 1, 67, C("concrete", 6))
    cv.hline(x0 + 1, x1 - 1, 68, C("concrete", 4))
    cv.hline(x0 + 1, x1 - 1, 69, C("stone", 3))
    # Hazard bumper stripe (`y=70..72`) + bolted steel toe plate (`y=73..75`)
    draw_hazard_chevron_strip(cv, x0 + 1, x1 - 1, 70, 72, period=6)
    cv.rect(x0 + 1, 73, x1 - 1, 75, C("steel", 2))
    for ax in (x0 + 4, x0 + 14, x1 - 5):
        cv.p(ax, 74, C("steel", 5))


def build_gate_containment_arch() -> Canvas:
    """Gate Containment Mana-Barrier Checkpoint Arch (7x5 = 112x80px).

    Twin armored steel pylons (`dx=0..1` & `dx=5..6`) & overhead 3/4 gantry arch
    spanning a 100% clear passable central lane (`x=32..79` = `dx=2..4`, fully
    covering `dx=3..4`), with Mode-1 shield + warning-triangle sign at `signSlot`.
    """
    cv = Canvas(112, 80)

    # A. Twin Armored Steel Pylons (`x=2..31` on left, `x=80..109` on right)
    draw_armored_pylon(cv, 2, is_left=True)
    draw_armored_pylon(cv, 80, is_left=False)

    # B. 3/4 Overhead Gantry Bridge Top Deck (`y=3..15, x=2..109`)
    # Pylon Crown Caps (`x=2..32` & `x=79..109`, `y=3..15`) + Bridge Deck (`x=32..79, y=5..15`)
    for y in range(3, 16):
        for x in range(2, 110):
            in_cap = (x <= 32) or (x >= 79)
            if (not in_cap) and y < 5:
                continue
            top_y = 3 if in_cap else 5
            if x in (2, 109) or y == top_y or (y < 5 and x in (32, 79)):
                cv.p(x, y, C("steel", 0))
            elif y == top_y + 1:
                cv.p(x, y, C("steel", 6 if x < 64 else 5))
            elif y == 15:
                cv.p(x, y, C("steel", 6))
            else:
                # Brushed platinum-steel deck plates with structural rib seams
                if x in (17, 32, 47, 64, 79, 94):
                    cv.p(x, y, C("steel", 2))
                elif x in (18, 33, 48, 65, 80, 95):
                    cv.p(x, y, C("steel", 5))
                else:
                    n = _hnoise(x // 2, y, 19) % 4
                    base_t = 5 if (in_cap and x < 56) else 4
                    cv.p(x, y, C("ibushi", base_t - (1 if n == 0 else 0)))

    # High-voltage sapphire mana busbar & 4 glowing field coils along bridge roof (`y=7..12`)
    cv.rect(22, 9, 89, 11, C("kuro", 1))
    cv.hline(23, 88, 10, C("glass", 5))
    for cx_coil in (37, 49, 62, 74):
        cv.rect(cx_coil - 2, 7, cx_coil + 2, 13, C("steel", 1))
        cv.rect(cx_coil - 1, 8, cx_coil + 1, 12, C("blue", 4))
        cv.p(cx_coil, 9, C("white", 6))
        cv.p(cx_coil, 10, C("glass", 6))

    # Twin Amber Strobe Beacons & Antenna Rods on Pylon Crowns (`y=0..8`)
    for bx in (15, 95):
        cv.rect(bx - 3, 5, bx + 3, 8, C("steel", 1))
        cv.hline(bx - 2, bx + 2, 6, C("steel", 4))
        cv.rect(bx - 2, 2, bx + 2, 5, C("orange", 3))
        cv.rect(bx - 1, 2, bx + 1, 4, C("orange", 5))
        cv.p(bx - 1, 2, C("white", 6))
        # Whip antenna beside beacon
        ax = bx - 6 if bx < 56 else bx + 6
        cv.vline(ax, 1, 8, C("steel", 4))
        cv.p(ax, 0, C("teal", 5))

    # C. Overhead Gantry Front Fascia (`y=16..31, x=2..109`)
    cv.rect(2, 16, 31, 31, C("steel", 0))
    cv.rect(80, 16, 109, 31, C("steel", 0))
    for x0_bay, x1_bay in ((3, 31), (80, 108)):
        cv.hline(x0_bay, x1_bay, 17, C("steel", 5))
        cv.rect(x0_bay, 18, x1_bay, 28, C("ibushi", 3 if x0_bay < 50 else 2))
        # Recessed armored truss bay + glowing cyan mana meter
        cv.rect(x0_bay + 3, 19, x1_bay - 3, 26, C("kuro", 1))
        cv.hline(x0_bay + 4, x1_bay - 4, 21, C("blue", 3))
        cv.hline(x0_bay + 4, x1_bay - 4, 22, C("glass", 6))
        cv.hline(x0_bay + 4, x1_bay - 4, 23, C("blue", 4))
        # Steel vertical stanchions across meter
        for sx in range(x0_bay + 8, x1_bay - 4, 6):
            cv.vline(sx, 19, 26, C("steel", 4))
        draw_hazard_chevron_strip(cv, x0_bay, x1_bay, 29, 31, period=6)

    # Mode-1 (`방식 1`) Pictogram Signboard right inside `signSlot` (`x=32..79, y=16..31`)
    draw_arch_pictogram_sign(cv)

    # D. 3/4 Under-Arch Soffit, Mana-Barrier Emitter Strip & Upper Corner Gussets (`y=32..38`)
    # Underside soffit across `x=32..79, y=32..34` (leaves `y=39..79` 100% clear!)
    cv.rect(32, 32, 79, 34, C("steel", 1))
    cv.hline(32, 79, 34, C("steel", 0))
    # Glowing cyan mana-barrier emitter nodes recessed in arch ceiling
    for ex in range(36, 77, 6):
        cv.hline(ex, ex + 2, 33, C("glass", 6))
        cv.p(ex + 1, 32, C("blue", 4))

    # Small upper-corner diagonal steel knee-braces (`y=35..38` at `x=32..35` and `x=76..79`)
    for dy in range(4):
        y = 35 + dy
        span = 4 - dy
        cv.hline(32, 31 + span, y, C("steel", 2))
        cv.p(31 + span, y, C("steel", 0))
        cv.hline(80 - span, 79, y, C("steel", 3))
        cv.p(80 - span, y, C("steel", 0))

    return cv


# ==============================================================================
# 4. hg-f18-str-raid-command-tent (6x5 = 96x80px, signSlot: dx=1,dy=2,w=4,h=1)
# ==============================================================================
def draw_tent_pictogram_sign(cv: Canvas) -> None:
    """Mode-1 (`방식 1`) Pictogram Signboard at `signSlot` (`x=16..79, y=32..47`).

    Features a bold Golden 5-Point Command Star + Crossed Silver Broadswords
    emblem centered on a tactical dark-navy crossbar board, flanked by pure
    graphic radar-wave & signal-strength sub-badges (ZERO letters/text!).
    """
    # Outer structural steel sign frame (`x=16..79, y=32..47`)
    cv.rect(16, 32, 79, 47, C("kuro", 0))
    # Brushed steel & golden-amber tactical bezel (`x=17..78, y=33..46`)
    cv.hline(17, 78, 33, C("orange", 5))
    cv.vline(17, 33, 46, C("orange", 4))
    cv.hline(17, 78, 46, C("orange", 3))
    cv.vline(78, 33, 46, C("orange", 3))
    for rx, ry in ((17, 33), (18, 33), (77, 33), (78, 33), (17, 46), (78, 46)):
        cv.p(rx, ry, C("steel", 6))

    # Deep matte dark-navy command signboard interior (`x=18..77, y=34..45`)
    for y in range(34, 46):
        for x in range(18, 78):
            sheen = ((x + y) % 12 == 0)
            cv.p(x, y, C("navy", 1) if sheen else C("navy", 0))

    # Left graphic sub-badge (`x=20..29, y=35..44`): Tactical Radar Crosshair Circle
    rcx, rcy = 24.5, 39.5
    for y in range(35, 45):
        for x in range(20, 30):
            d = math.hypot(x - rcx, y - rcy)
            if 3.6 <= d <= 4.7:
                cv.p(x, y, C("glass", 5))
            elif d < 3.6 and (abs(x - rcx) < 0.6 or abs(y - rcy) < 0.6):
                cv.p(x, y, C("teal", 4))
    cv.rect(24, 39, 25, 40, C("orange", 5))

    # Right graphic sub-badge (`x=66..75, y=35..44`): Tactical Signal / Mana Bars
    cv.rect(66, 35, 75, 44, C("steel", 1))
    for bi, (bx, bh, bc) in enumerate(
        ((68, 3, "teal"), (70, 5, "teal"), (72, 7, "foliage"))
    ):
        cv.rect(bx, 43 - bh, bx + 1, 42, C(bc, 5))
    cv.vline(31, 35, 44, C("steel", 2))
    cv.vline(64, 35, 44, C("steel", 2))

    # --- Center Emblem (`x=34..61, y=34..45`): Crossed Broadswords + Golden 5-Point Star ---
    # 1) Crossed Silver-Platinum Broadswords behind the star (`cx = 47.5, cy = 39.5`)
    # Blade 1: top-left `(36, 35)` -> bottom-right `(59, 44)` (hilts at bottom-left & bottom-right!)
    # Actually classic crossed swords point UP: hilts at bottom-left `(36, 44)` & bottom-right `(59, 44)`,
    # blades crossing to tips at top-right `(59, 35)` & top-left `(36, 35)`!
    for step in range(18):
        # Sword A: hilt bottom-left -> tip top-right
        xa = 39 + step
        ya = 43 - (step * 8) // 17
        cv.p(xa, ya, C("white", 6))
        cv.p(xa, ya + 1, C("steel", 4))
        # Sword B: hilt bottom-right -> tip top-left
        xb = 56 - step
        yb = 43 - (step * 8) // 17
        cv.p(xb, yb, C("white", 6))
        cv.p(xb, yb + 1, C("steel", 4))

    # Sword Tips (top-left & top-right)
    cv.p(38, 35, C("white", 6))
    cv.p(57, 35, C("white", 6))
    # Golden Crossguards & Grips at bottom-left (`36..40, 42..44`) & bottom-right (`55..59, 42..44`)
    for gx, dir_s in ((39, -1), (56, 1)):
        cv.p(gx, 41, C("orange", 5))
        cv.p(gx - dir_s, 43, C("orange", 5))
        cv.p(gx, 42, C("cha", 7))
        cv.p(gx + dir_s, 43, C("cha", 6))
        cv.p(gx + 2 * dir_s, 44, C("orange", 5))

    # 2) Bold Golden 5-Point Hunter Command Star (`x=42..53, y=34..44`, centered at `x=47.5`)
    # Handcrafted pixel-exact symmetric 12x11 5-point star!
    star_rows = [
        ".....##.....",  # y=34 (top apex)
        ".....##.....",  # y=35
        "....####....",  # y=36
        "############",  # y=37 (wide horizontal arms)
        ".##########.",  # y=38
        "..########..",  # y=39
        "...######...",  # y=40
        "..########..",  # y=41
        "..###..###..",  # y=42 (twin lower legs)
        ".###....###.",  # y=43
        ".##......##.",  # y=44
    ]
    for ry_i, row_s in enumerate(star_rows):
        sy = 34 + ry_i
        for rx_i, ch in enumerate(row_s):
            if ch != "#":
                continue
            sx = 42 + rx_i
            # Beveled 3D gold star facets
            is_top_left = (ry_i <= 4 and rx_i <= 6) or (ry_i == 3 and rx_i <= 4)
            is_center = (4 <= ry_i <= 6 and 4 <= rx_i <= 7)
            if is_center:
                cv.p(sx, sy, C("white", 6) if (rx_i in (5, 6) and ry_i in (4, 5)) else C("aka", 7))
            elif is_top_left:
                cv.p(sx, sy, C("orange", 5))
            elif ry_i >= 8 and rx_i >= 7:
                cv.p(sx, sy, C("orange", 3))
            else:
                cv.p(sx, sy, C("orange", 4))


def draw_sandbag_stack(cv: Canvas, x0: int, y0: int, cols: int, rows: int) -> None:
    """Stacked woven tactical field sandbags (`cols` bags wide, `rows` courses tall)."""
    bag_w = 6
    bag_h = 3
    for r in range(rows):
        by = y0 + r * bag_h
        stagger = 2 if (r % 2 == 1) else 0
        for c in range(cols):
            bx = x0 + c * bag_w + stagger
            cv.rect(bx, by, bx + bag_w - 1, by + bag_h, C("soil", 0))
            cv.hline(bx + 1, bx + bag_w - 2, by + 1, C("earth", 4 if c < cols - 1 else 3))
            cv.hline(bx + 1, bx + bag_w - 2, by + 2, C("earth", 2))
            cv.p(bx + bag_w // 2, by + 1, C("earth", 5))


def build_raid_command_tent() -> Canvas:
    """Raid Field Command Tent HQ (6x5 = 96x80px, type: building).

    Tactical dark-slate & navy modular exoskeleton HQ tent with telescoping comms
    mast & parabolic dish, rugged field generator & power cables, sandbag base,
    rolled-back command flaps with glowing holo-map interior, and Mode-1 star +
    crossed-swords signboard at `signSlot` (`dx=1, dy=2, w=4, h=1`).
    """
    cv = Canvas(96, 80)

    # A. 2-Tone Opaque Ground Contact Shadow (`y=74..79, x=4..93`)
    draw_rect_shadow(cv, 6, 74, 92, 79)

    # B. Tension Guy-Ropes & Steel Ground Stakes at Left & Right Flanks
    # Left guy-ropes anchoring exoskeleton eaves to ground stakes (`x=2..9`)
    cv.line(9, 35, 2, 72, C("steel", 3))
    cv.line(9, 50, 4, 75, C("steel", 3))
    cv.rect(1, 71, 3, 74, C("kuro", 0))
    cv.p(2, 71, C("orange", 5))
    cv.rect(3, 74, 5, 77, C("kuro", 0))
    cv.p(4, 74, C("orange", 5))

    # C. 3/4 Modular Ribbed Dark-Slate & Navy Tactical Tent Roof (`y=11..32, x=8..79`)
    # Pitched/arched 3/4 tarpaulin roof tapering from ridge (`x=14..73, y=11`) to eaves (`x=8..79, y=31`)
    rib_xs_eave = [8, 25, 43, 61, 79]
    rib_xs_ridge = [14, 28, 43, 58, 73]

    for y in range(11, 32):
        t = (y - 11) / 20.0
        lx = int(round(14 - t * 6))
        rx = int(round(73 + t * 6))
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 11:
                cv.p(x, y, C("navy", 0))
                continue
            if y in (12, 13):
                # Waterproof reinforced ridge seam strip
                cv.p(x, y, C("kawara", 5 if y == 12 else 4))
                if x % 6 == 0 and y == 13:
                    cv.p(x, y, C("steel", 6))
                continue
            # Sagging heavy ballistic navy/slate tarpaulin between exoskeleton ribs
            sun = 1 if (x < 44 and y < 23) else (0 if x < 62 else -1)
            sag = 1 if ((x - lx) % 17 in (5, 6, 7, 8, 9, 10)) else 0
            if y == 31:
                cv.p(x, y, C("kuro", 0))
            elif (y - 11) % 7 == 0:
                # Horizontal heat-welded tarpaulin seam
                cv.p(x, y, C("navy", max(1, 2 + sun)))
            else:
                tone = max(1, min(4, 3 + sun - (1 if (sag == 0 and y > 25) else 0)))
                ramp = "navy" if ((x + y) % 3 != 0) else "kawara"
                cv.p(x, y, C(ramp, tone))

    # External Anodized Steel Exoskeleton Arch Ribs across the 3/4 Tent Roof
    for rx_r, rx_e in zip(rib_xs_ridge, rib_xs_eave):
        for y in range(11, 32):
            t = (y - 11) / 20.0
            rx = int(round(rx_r + (rx_e - rx_r) * t))
            cv.p(rx - 1, y, C("kuro", 1))
            cv.p(rx, y, C("steel", 5 if y < 23 else 4))
            if rx + 1 <= 79:
                cv.p(rx + 1, y, C("steel", 2))

    # Roof Solar Panel & Environmental Mana Sensor Hatch (`x=46..57, y=17..26`)
    cv.rect(46, 17, 57, 26, C("kuro", 0))
    for sy in range(18, 26):
        for sx in range(47, 57):
            if sx == 51 or sy == 22:
                cv.p(sx, sy, C("steel", 4))
            else:
                cv.p(sx, sy, C("glass", 4 if (sx + sy) % 3 == 0 else 2))
    cv.p(48, 19, C("glass", 6))

    # D. Tall Telescoping Comms Mast & 3/4 Parabolic Satellite Dish (`x=10..29, y=0..26`)
    # Cast shadow on left tent roof bay
    cv.darken_rect(15, 22, 27, 26, steps=1)
    # Lattice mast (`x=20..22, y=1..24`)
    cv.rect(18, 22, 24, 25, C("steel", 1))
    cv.hline(19, 23, 23, C("steel", 4))
    for my in range(2, 23):
        cv.p(20, my, C("steel", 5))
        cv.p(21, my, C("steel", 2 if my % 2 == 0 else 4))
        cv.p(22, my, C("kuro", 1))
    # Cross-dipoles & aviation beacon tip
    cv.hline(15, 27, 6, C("steel", 5))
    cv.p(15, 5, C("teal", 5))
    cv.p(27, 5, C("teal", 5))
    cv.hline(17, 25, 11, C("steel", 4))
    cv.rect(20, 0, 21, 1, C("orange", 5))
    cv.p(20, 0, C("white", 6))

    # 3/4 Parabolic Radar/Satcom Dish (`x=10..18, y=13..21`)
    for y in range(13, 22):
        for x in range(10, 19):
            d = math.hypot((x - 14.0) * 1.0, (y - 17.0) * 1.1)
            if d <= 4.3:
                if d >= 3.4:
                    cv.p(x, y, C("steel", 1))
                elif x + y <= 29:
                    cv.p(x, y, C("white", 6 if x + y <= 27 else 5))
                else:
                    cv.p(x, y, C("steel", 4))
    # Dish feedhorn
    cv.line(14, 17, 17, 14, C("steel", 5))
    cv.p(17, 14, C("orange", 5))

    # E. Front Eave Flaps & Mode-1 Pictogram Signboard (`y=32..47`)
    # Narrow canvas side eaves flanking `signSlot` (`x=8..15` & `x=80..81`)
    cv.rect(8, 32, 15, 47, C("navy", 0))
    for y in range(33, 46):
        for x in range(9, 16):
            cv.p(x, y, C("navy", 2 if y % 4 != 0 else 1))
    cv.vline(10, 32, 47, C("steel", 4))
    cv.rect(79, 32, 80, 47, C("steel", 3))

    # Mode-1 (`방식 1`) Pictogram Signboard inside `signSlot` (`x=16..79, y=32..47`)
    draw_tent_pictogram_sign(cv)

    # F. Lower Tent Canvas Facade, Holo-Briefing Windows & Rolled Flap Entrance (`y=48..76`)
    cv.rect(9, 48, 78, 75, C("navy", 0))
    for y in range(48, 75):
        for x in range(10, 78):
            if y == 48:
                cv.p(x, y, C("kuro", 0))
            elif x in (10, 29, 58, 77):
                # Exoskeleton vertical steel frame stanchions
                cv.p(x, y, C("steel", 4 if x < 50 else 3))
            else:
                # Vertical ribbed dark-slate/navy ballistic canvas
                fold = (x % 5 == 0)
                cv.p(x, y, C("kawara", 1 if fold else 2))

    # Left Tactical Clear-Vinyl Briefing Window (`x=13..27, y=51..64`): Glowing Gate Holo-Map
    cv.rect(13, 51, 27, 64, C("kuro", 0))
    cv.rect(14, 52, 26, 63, C("steel", 4))
    cv.rect(15, 53, 25, 62, C("glass", 0))
    # Glowing cyan grid + red boss rift blip inside window
    cv.rect(17, 55, 23, 60, C("glass", 4))
    cv.rect(18, 56, 22, 59, C("navy", 0))
    cv.rect(19, 57, 21, 58, C("red", 4))
    cv.p(20, 57, C("orange", 5))
    cv.p(16, 54, C("white", 6))

    # Right Tactical Telemetry Window (`x=60..74, y=51..64`): Raid Squad Vital Monitors
    cv.rect(60, 51, 74, 64, C("kuro", 0))
    cv.rect(61, 52, 73, 63, C("steel", 4))
    cv.rect(62, 53, 72, 62, C("glass", 0))
    cv.hline(64, 70, 55, C("teal", 5))
    cv.hline(64, 68, 57, C("glass", 6))
    cv.hline(64, 71, 59, C("orange", 5))
    cv.p(63, 54, C("white", 6))

    # Centered Rolled-Back Tent Flap Entrance (`x=31..56, y=49..76`)
    # Recessed lit HQ interior with glowing 3/4 holo-strategy table (`x=35..52, y=50..74`)
    cv.rect(31, 49, 56, 75, C("kuro", 0))
    cv.rect(35, 50, 52, 73, C("ink", 0))
    # Overhead warm interior tactical strip light
    cv.hline(39, 48, 51, C("white", 5))
    cv.hline(38, 49, 52, C("glass", 5))
    # 3/4 Glowing Cyan Strategy Holo-Table visible inside tent (`x=38..49, y=59..68`)
    cv.rect(38, 61, 49, 64, C("glass", 5))
    cv.rect(39, 62, 48, 63, C("white", 6))
    cv.rect(39, 65, 48, 68, C("steel", 2))
    # Hologram gate ring floating over the table (`y=56..60`)
    cv.hline(42, 45, 56, C("glass", 6))
    cv.vline(41, 57, 59, C("blue", 5))
    cv.vline(46, 57, 59, C("blue", 5))
    cv.p(43, 58, C("orange", 5))

    # Diagonally Rolled & Tied Heavy Canvas Tent Flaps (`x=31..38` & `x=49..56`)
    for y in range(50, 74):
        t = (y - 50) / 23.0
        w_flap = max(2, int(round(7 - t * 4)))
        # Left rolled canvas flap
        for dx in range(w_flap):
            cv.p(31 + dx, y, C("navy", 4 if dx == w_flap - 1 else 3))
        cv.p(31 + w_flap, y, C("kuro", 0))
        # Right rolled canvas flap
        for dx in range(w_flap):
            cv.p(56 - dx, y, C("navy", 3 if dx == w_flap - 1 else 2))
        cv.p(56 - w_flap, y, C("kuro", 0))
    # Amber tie-back buckle straps around rolled flaps (`y=58..59`)
    cv.rect(31, 58, 36, 59, C("orange", 5))
    cv.rect(51, 58, 56, 59, C("orange", 4))

    # Steel Diamond-Plate Entrance Threshold Ramp (`x=33..54, y=73..77`)
    cv.rect(33, 73, 54, 77, C("steel", 0))
    for y in range(74, 77):
        for x in range(34, 54):
            cv.p(x, y, C("steel", 5 if (x + y) % 2 == 0 else 3))

    # Left & Right Stacked Tactical Sandbag Revetments (`y=67..76`)
    draw_sandbag_stack(cv, 9, 67, cols=3, rows=3)
    draw_sandbag_stack(cv, 58, 67, cols=3, rows=3)

    # G. Right-Flank Rugged Field Mana/Diesel Generator & Exhaust Stack (`x=77..93, y=44..75`)
    # Vertical steel exhaust muffler pipe (`x=89..91, y=44..55`)
    cv.rect(89, 44, 91, 55, C("kuro", 0))
    for y in range(45, 55):
        cv.p(90, y, C("steel", 5 if y % 2 == 0 else 3))
    cv.hline(89, 92, 44, C("steel", 4))

    # Generator main armored cabinet (`x=78..93, y=54..75`)
    cv.rect(78, 54, 93, 75, C("kuro", 0))
    # 3/4 Top Hood (`y=55..59`) in tactical olive-slate (`moss` + `steel`)
    cv.hline(79, 92, 55, C("moss", 4))
    cv.rect(79, 56, 92, 58, C("moss", 3))
    cv.hline(79, 92, 59, C("steel", 4))
    # Front generator louver grille & glowing mana-cell gauge (`y=60..73`)
    cv.rect(79, 60, 92, 74, C("moss", 2))
    # Louver cooling vents (`x=80..85, y=62..71`)
    for ly in range(62, 72, 2):
        cv.hline(80, 85, ly, C("kuro", 1))
        cv.hline(80, 85, ly + 1, C("steel", 3))
    # Control gauge + cyan mana cell + amber indicator (`x=87..91, y=62..70`)
    cv.rect(87, 62, 91, 70, C("kuro", 1))
    cv.rect(88, 63, 90, 66, C("glass", 5))
    cv.p(89, 64, C("white", 6))
    cv.p(88, 68, C("orange", 5))
    cv.p(90, 68, C("foliage", 5))
    # Heavy rubber skid feet (`y=74..75`) + yellow/black armored power cables feeding tent (`x=74..79`)
    cv.hline(79, 92, 74, C("steel", 1))
    for cx_cab in range(74, 79):
        cv.p(cx_cab, 70, C("orange", 5) if cx_cab % 2 == 0 else C("kuro", 1))
        cv.p(cx_cab, 72, C("blue", 4) if cx_cab % 2 == 0 else C("kuro", 1))

    return cv


# ==============================================================================
# Metadata & Strict Verification Pipeline
# ==============================================================================
METADATA_V21 = [
    {
        "id": "hg-f18-str-gold-gate-national",
        "name": "국가권력급 황금 차원 게이트",
        "type": "structure",
        "w": 5,
        "h": 5,
        "tags": [
            "hunter-gate",
            "structure",
            "gate",
            "gold-gate",
            "national-level",
            "portal",
            "obelisk",
        ],
        "description": "용융된 황금 균열이 갈라진 3/4 화강석 계단 제단 위로 솟구친 거대한 황금·호박색 다중 나선 차원 소용돌이와 부유 룬 오벨리스크 파편 왕관을 갖춘 국가권력급 차원 게이트.",
    },
    {
        "id": "hg-f18-str-purple-gate-chaos",
        "name": "혼돈의 보라 차원 균열 게이트",
        "type": "structure",
        "w": 4,
        "h": 5,
        "tags": [
            "hunter-gate",
            "structure",
            "gate",
            "purple-gate",
            "chaos",
            "rift",
            "lightning",
        ],
        "description": "갈라진 도심 아스팔트를 찢고 솟은 톱니형 암자색·남색·자홍 심연 소용돌이와 자수정 결정 송곳니, 사방으로 방전되는 보랏빛 마력 뇌전 아크를 갖춘 혼돈의 차원 균열 게이트.",
    },
    {
        "id": "hg-f18-str-gate-containment-arch",
        "name": "게이트 봉쇄 마력 방벽 검문 아치",
        "type": "structure",
        "w": 7,
        "h": 5,
        "signSlot": {"dx": 2, "dy": 1, "w": 3, "h": 1},
        "tags": [
            "hunter-gate",
            "structure",
            "arch",
            "checkpoint",
            "containment",
            "barrier",
            "gantry",
        ],
        "description": "청색 마력 억제 코어와 황색 경광등을 갖춘 쌍둥이 장갑 스틸 파일럿 기둥이 보행 가능한 중앙 차선(dx=3..4 포함) 위로 3/4 갠트리 아치를 가로지르며, 방패·경고 삼각형 픽토그램 현판(무문자 방식 1)이 장착된 게이트 봉쇄 검문 아치.",
    },
    {
        "id": "hg-f18-str-raid-command-tent",
        "name": "레이드 현장 지휘 막사",
        "type": "building",
        "w": 6,
        "h": 5,
        "signSlot": {"dx": 1, "dy": 2, "w": 4, "h": 1},
        "tags": [
            "hunter-gate",
            "building",
            "tent",
            "command",
            "raid",
            "hq",
            "generator",
        ],
        "description": "외골격 프레임이 얹힌 3/4 다크 슬레이트·네이비 전술 막사 지붕과 통신 마스트·위성 안테나, 우측 야전 발전기와 모래주머니 진지, 홀로그램 작전 테이블이 비치는 입구 및 황금 별·교차 대검 픽토그램 현판(무문자 방식 1)을 갖춘 레이드 현장 지휘 막사.",
    },
]

BUILDERS = [
    ("hg-f18-str-gold-gate-national.png", build_gold_gate_national, (80, 80)),
    ("hg-f18-str-purple-gate-chaos.png", build_purple_gate_chaos, (64, 80)),
    ("hg-f18-str-gate-containment-arch.png", build_gate_containment_arch, (112, 80)),
    ("hg-f18-str-raid-command-tent.png", build_raid_command_tent, (96, 80)),
]


def _assert_structural_invariants(filename: str, cv: Canvas) -> None:
    if filename == "hg-f18-str-gate-containment-arch.png":
        # Central 2-tile lane dx=3..4 (x=48..79) AND symmetric 3-tile span dx=2..4 (x=32..79)
        # must be 100% clear/passable across the roadway rows (y=40..79).
        blocked = sum(
            1
            for y in range(40, 80)
            for x in range(32, 80)
            if cv.get(x, y)[3] != 0
        )
        assert blocked == 0, f"{filename}: central passable lane has {blocked} opaque pixels"
        # signSlot (x=32..79, y=16..31) must be solidly populated
        sign_opaque = sum(
            1
            for y in range(16, 32)
            for x in range(32, 80)
            if cv.get(x, y)[3] == 255
        )
        assert sign_opaque == 48 * 16, f"{filename}: signSlot incomplete ({sign_opaque}/768)"

    elif filename == "hg-f18-str-raid-command-tent.png":
        # signSlot (x=16..79, y=32..47) must be solidly populated
        sign_opaque = sum(
            1
            for y in range(32, 48)
            for x in range(16, 80)
            if cv.get(x, y)[3] == 255
        )
        assert sign_opaque == 64 * 16, f"{filename}: signSlot incomplete ({sign_opaque}/1024)"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_PIECES_DIR,
        help="Destination directory for verified 1x PNG pieces",
    )
    ap.add_argument(
        "--meta-out",
        type=Path,
        default=DEFAULT_META_PATH,
        help="Destination path for meta_v21.json",
    )
    ap.add_argument(
        "--preview-4x-dir",
        type=Path,
        default=None,
        help="Optional directory to write 4x NEAREST preview PNGs",
    )
    args = ap.parse_args()

    allowed = load_palette(PALETTE_PATH)
    out_dir: Path = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_v21_hunter_gates_cmd_") as tmp_str:
        stage_dir = Path(tmp_str)
        staged_files: list[Path] = []
        all_ok = True

        for filename, builder, expected_size in BUILDERS:
            cv = builder()
            assert (cv.w, cv.h) == expected_size, (
                f"{filename}: got {(cv.w, cv.h)}, expected {expected_size}"
            )
            _assert_structural_invariants(filename, cv)
            stage_path = stage_dir / filename
            cv.save(stage_path)
            rep = verify_sprite(stage_path, allowed, forbid_pure_black=True)
            status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
            print(
                f"[{status}] {filename:38s} {rep.width:3d}x{rep.height:<3d} "
                f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"black={rep.pure_black_pixels}"
            )
            if not rep.ok:
                all_ok = False
            else:
                staged_files.append(stage_path)

        if not all_ok:
            return 1

        for stage_path in staged_files:
            dest = out_dir / stage_path.name
            shutil.copy2(stage_path, dest)
            if args.preview_4x_dir is not None:
                pdir = args.preview_4x_dir.resolve()
                pdir.mkdir(parents=True, exist_ok=True)
                pdest = pdir / stage_path.name
                if not pdest.name.endswith("-x4.png"):
                    with Image.open(dest) as im:
                        im4 = im.resize(
                            (im.width * 4, im.height * 4), Image.Resampling.NEAREST
                        )
                        im4.save(pdest)

    meta_out: Path = args.meta_out.resolve()
    meta_out.parent.mkdir(parents=True, exist_ok=True)
    meta_out.write_text(
        json.dumps(METADATA_V21, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[META] Wrote {len(METADATA_V21)} entries -> {meta_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
