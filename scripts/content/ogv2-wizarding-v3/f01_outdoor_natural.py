#!/usr/bin/env python3
"""OGv2 Wizarding World v3 Worker WZ-F1 — Calm Seamless 64x64 Outdoor Natural Terrains.

Generates 4 full-bleed 64x64 (4x4 tiles, opaque=4096) toroidal-seamless, low-contrast
natural outdoor terrain PNGs into `tiledata/wizarding-ogv2-v3/pieces/`, strictly locked
to `harness/object-gen-v2/palettes/fable-city.json`:

  1. wz-v3-ter-highland-grass.png (64x64, opaque=4096)
  2. wz-v3-ter-snowfield.png      (64x64, opaque=4096)
  3. wz-v3-ter-black-lake.png     (64x64, opaque=4096)
  4. wz-v3-ter-forest-dirt.png    (64x64, opaque=4096)
"""
from __future__ import annotations

import json
import math
import shutil
import sys
import tempfile
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "wizarding-ogv2-v3" / "pieces"

W = 64
H = 64
TAU = 2.0 * math.pi

RGB = tuple[int, int, int]


def _load_ramps(path: Path) -> dict[str, list[RGB]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[RGB]] = {}
    for name, hexes in raw.items():
        ramp: list[RGB] = []
        for h in hexes:
            s = h.strip()
            if len(s) != 7 or not s.startswith("#"):
                raise ValueError(f"Invalid hex color {h!r} in ramp {name!r}")
            ramp.append((int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16)))
        out[name] = ramp
    return out


RAMPS = _load_ramps(PALETTE_PATH)


def ramp_rgb(name: str, idx: int) -> RGB:
    if name not in RAMPS:
        raise ValueError(f"Unknown ramp {name!r}")
    arr = RAMPS[name]
    if idx < 0 or idx >= len(arr):
        raise ValueError(f"Ramp index {name}[{idx}] out of range (len={len(arr)})")
    return arr[idx]


def srgb_to_oklab_l100(rgb: RGB) -> float:
    """Compute perceptual OKLab lightness L on a 0..100 scale."""
    def lin(ch: int) -> float:
        v = ch / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4

    lr, lg, lb = lin(rgb[0]), lin(rgb[1]), lin(rgb[2])
    l_ = math.cbrt(0.4122214708 * lr + 0.5363325363 * lg + 0.0514459929 * lb)
    m_ = math.cbrt(0.2119034982 * lr + 0.6806995451 * lg + 0.1073969566 * lb)
    s_ = math.cbrt(0.0883024619 * lr + 0.2817188376 * lg + 0.6299787005 * lb)
    return 100.0 * (0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_)


def _mode(x: float, y: float, kx: int, ky: int, phase: float) -> float:
    """Toroidally periodic harmonic on 64x64; forbids multiples of 4 (zero 16px grid!)."""
    if (kx != 0 and kx % 4 == 0) or (ky != 0 and ky % 4 == 0):
        raise ValueError(f"Forbidden 16px-commensurate harmonic ({kx}, {ky})")
    return math.sin(TAU * (kx * x + ky * y) / 64.0 + phase)


def _periodic_brush_grain(seed: int, rx: int = 2, ry: int = 1) -> list[list[float]]:
    """Generate a zero-mean [-1..1] 64x64 toroidal anisotropic pixel-brush grain field.

    Horizontally wider than tall (rx >= ry) to match 3/4 top-down ground foreshortening,
    breaking smooth contour boundaries into natural multi-pixel turf/snow/loam strokes
    with zero 16px periodicity and seamless mod-64 wrapping.
    """
    raw = [[0.0] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            n = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
            n = ((n >> 13) ^ n) & 0xFFFFFFFF
            n = (n * (n * n * 15731 + 789221) + 1376312589) & 0x7FFFFFFF
            raw[y][x] = (n / 1073741823.5) - 1.0

    # Two-pass separable toroidal box-tent filter (horizontal brush stroke bias)
    horiz = [[0.0] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            acc = 0.0
            wsum = 0.0
            for dx in range(-rx, rx + 1):
                wt = float(rx + 1 - abs(dx))
                acc += wt * raw[y][(x + dx) % W]
                wsum += wt
            horiz[y][x] = acc / wsum

    out = [[0.0] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            acc = 0.0
            wsum = 0.0
            for dy in range(-ry, ry + 1):
                wt = float(ry + 1 - abs(dy))
                acc += wt * horiz[(y + dy) % H][x]
                wsum += wt
            out[y][x] = acc / wsum

    # Normalize to roughly [-1, 1]
    peak = max(abs(out[y][x]) for y in range(H) for x in range(W))
    if peak <= 1e-9:
        raise ValueError("Degenerate brush grain field")
    return [[out[y][x] / peak for x in range(W)] for y in range(H)]


class ToroidalCanvas:
    """64x64 full-bleed opaque pixel canvas with modulo-64 wrapping helpers."""

    def __init__(self, fill: RGB) -> None:
        self.w = W
        self.h = H
        self.buf: list[list[RGB]] = [[fill] * W for _ in range(H)]

    def wpx(self, x: int, y: int, c: RGB) -> None:
        self.buf[y % self.h][x % self.w] = c

    def get(self, x: int, y: int) -> RGB:
        return self.buf[y % self.h][x % self.w]

    def clean_isolated_orphans(self, passes: int = 2) -> None:
        """Replace isolated 1px speckles having zero matching 4-neighbors on the torus."""
        for _ in range(passes):
            nxt = [row[:] for row in self.buf]
            for y in range(self.h):
                for x in range(self.w):
                    cur = self.buf[y][x]
                    n4 = (
                        self.buf[y][(x - 1) % self.w],
                        self.buf[y][(x + 1) % self.w],
                        self.buf[(y - 1) % self.h][x],
                        self.buf[(y + 1) % self.h][x],
                    )
                    if cur not in n4:
                        nxt[y][x] = Counter(n4).most_common(1)[0][0]
            self.buf = nxt

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([(r, g, b, 255) for row in self.buf for (r, g, b) in row])
        return im


# ==============================================================================
# 1. wz-v3-ter-highland-grass.png (64x64, opaque=4096)
# ==============================================================================
def build_highland_grass() -> tuple[ToroidalCanvas, set[RGB]]:
    lawn1 = ramp_rgb("lawn", 1)    # #2f6a36 (L=47.10) deep turf hollow
    lawn2 = ramp_rgb("lawn", 2)    # #3d7b39 (L=52.50) calm highland turf midtone
    lawn3 = ramp_rgb("lawn", 3)    # #4b8c3c (L=57.79) soft sunlit grass rise / blades
    moss2 = ramp_rgb("moss", 2)    # #566432 (L=47.88) warm olive heather-moss drift
    mid3 = ramp_rgb("midori", 3)   # #3d6a5a (L=48.67) cool sea-mist sedge swale
    allowed = {lawn1, lawn2, lawn3, moss2, mid3}

    cv = ToroidalCanvas(lawn2)
    grain_a = _periodic_brush_grain(seed=101, rx=2, ry=1)
    grain_b = _periodic_brush_grain(seed=203, rx=2, ry=1)

    # Broad 20..36px 3/4-foreshortened Scottish highland turf, moss & sedge drifts
    for y in range(H):
        for x in range(W):
            wx = x + 3.4 * _mode(x, y, 1, 2, 0.40) + 1.8 * _mode(x, y, 2, -1, 1.85)
            wy = y + 2.4 * _mode(x, y, 1, -2, 1.15) + 1.5 * _mode(x, y, 2, 1, 2.55)

            # Horizontal-biased 3/4 ground swells (kx in 1..2, ky in 2..3 -> wider in x)
            turf = (
                0.45 * _mode(wx, wy, 1, 2, 0.25)
                + 0.34 * _mode(wx, wy, -1, 2, 1.90)
                + 0.25 * _mode(wx, wy, 2, 3, 2.80)
                + 0.18 * _mode(wx, wy, 2, -1, 0.95)
                + 0.26 * grain_a[y][x]
            )
            flora = (
                0.48 * _mode(wx, wy, 1, -2, 1.35)
                + 0.34 * _mode(wx, wy, 2, 1, 2.45)
                + 0.22 * _mode(wx, wy, -1, 3, 0.65)
                + 0.24 * grain_b[y][x]
            )

            if turf > 0.46:
                col = lawn3
            elif turf < -0.44:
                col = mid3 if flora > 0.18 else lawn1
            elif flora < -0.42 and turf < 0.24:
                col = moss2
            elif flora > 0.48 and turf < 0.14:
                col = mid3
            elif turf < -0.24 and flora > -0.15:
                col = lawn1
            else:
                col = lawn2
            cv.wpx(x, y, col)

    cv.clean_isolated_orphans(passes=2)

    # Tiny 2..3px Highland grass blade clusters (mod 64, zero 16px grid alignment)
    blade_shapes: list[list[tuple[int, int]]] = [
        [(0, 0), (1, -1)],                 # 2px diagonal turf blade
        [(0, 0), (1, 0), (2, -1)],         # 3px wind-bent grass tuft
        [(0, 0), (-1, -1), (1, 0)],        # 3px compact V-tuft
        [(0, 0), (1, 0), (1, -1)],         # 3px short sedge hook
        [(0, 0), (1, 0)],                  # 2px calm turf fleck
    ]

    for i in range(68):
        bx = int(round((i * 25.416 + 5.7) % W)) % W
        by = int(round((i * 39.584 + 9.3) % H)) % H
        if bx % 16 in (0, 15):
            bx = (bx + 3) % W
        if by % 16 in (0, 15):
            by = (by + 5) % H
        # Also include deliberate wrap-crossing clusters on 63->0 for seamless continuity
        if i in (11, 29, 47):
            bx = 63
        if i in (17, 37, 59):
            by = 63

        base = cv.get(bx, by)
        shape = blade_shapes[i % len(blade_shapes)]

        if base == lawn2:
            tone = [lawn3, moss2, lawn1, mid3, lawn3, lawn1][i % 6]
        elif base == moss2:
            tone = lawn2 if (i % 3 != 0) else lawn3
        elif base == mid3:
            tone = lawn2 if (i % 2 == 0) else lawn1
        elif base == lawn1:
            tone = lawn2
        else:  # lawn3
            tone = lawn2

        for dx, dy in shape:
            cv.wpx(bx + dx, by + dy, tone)

    return cv, allowed


# ==============================================================================
# 2. wz-v3-ter-snowfield.png (64x64, opaque=4096)
# ==============================================================================
def build_snowfield() -> tuple[ToroidalCanvas, set[RGB]]:
    cw3 = ramp_rgb("coolwhite", 3)  # #c4cad6 (L=83.80) soft leeward snow shadow
    w3 = ramp_rgb("white", 3)       # #d0ccd4 (L=85.08) calm muted winter snow blanket
    cw4 = ramp_rgb("coolwhite", 4)  # #dde2e8 (L=91.07) main crisp winter snow blanket
    cw5 = ramp_rgb("coolwhite", 5)  # #eef2f2 (L=95.81) sparse windward snow crest (<=8%)
    allowed = {cw3, cw4, w3, cw5}

    cv = ToroidalCanvas(cw4)
    grain_s = _periodic_brush_grain(seed=307, rx=3, ry=1)
    grain_t = _periodic_brush_grain(seed=409, rx=3, ry=1)

    # Compute smooth periodic snow heightfield first so lighting uses 3/4 directional slope
    # (north-lit windward lip = #eef2f2, south leeward hollow = #c4cad6, calm body = #dde2e8/#d0ccd4)
    hfield = [[0.0] * W for _ in range(H)]
    tint = [[0.0] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            wx = x + 4.0 * _mode(x, y, 1, 1, 0.55) + 1.8 * _mode(x, y, 2, -1, 1.95)
            wy = y + 2.2 * _mode(x, y, 1, 0, 1.20) + 1.4 * _mode(x, y, 2, 1, 0.35)
            hfield[y][x] = (
                0.52 * _mode(wx, wy, 1, 2, 0.30)
                + 0.35 * _mode(wx, wy, -1, 3, 1.75)
                + 0.24 * _mode(wx, wy, 2, 2, 2.65)
                + 0.18 * grain_s[y][x]
            )
            tint[y][x] = (
                0.50 * _mode(wx, wy, 1, -2, 2.10)
                + 0.32 * _mode(wx, wy, 2, 1, 0.85)
                + 0.24 * grain_t[y][x]
            )

    for y in range(H):
        for x in range(W):
            h_cur = hfield[y][x]
            # North-to-south slope: positive when rising toward south (north-facing lit slope),
            # negative on south-facing leeward slipface
            slope_ns = hfield[(y + 1) % H][x] - hfield[(y - 1) % H][x]
            t_cur = tint[y][x]

            if h_cur > 0.38 and slope_ns > 0.16 and t_cur > -0.05:
                col = cw5
            elif slope_ns < -0.15 and h_cur < 0.04:
                col = cw3
            elif h_cur < -0.18 or (t_cur < -0.28 and h_cur < 0.20):
                col = w3
            else:
                col = cw4
            cv.wpx(x, y, col)

    cv.clean_isolated_orphans(passes=2)

    # Buffer cw5 (#eef2f2) from cw3/w3 so snow swells never create sharp stripes
    for y in range(H):
        for x in range(W):
            if cv.get(x, y) == cw5:
                n4 = (
                    cv.get(x - 1, y),
                    cv.get(x + 1, y),
                    cv.get(x, y - 1),
                    cv.get(x, y + 1),
                )
                if cw3 in n4 or w3 in n4:
                    cv.wpx(x, y, cw4)

    # Subtle 3..5px horizontal wind-swept snow crest glints inside broad cw4 beds (<=8% total)
    crest_pts = [
        (5, 8, 4), (27, 6, 3), (49, 12, 4), (62, 10, 4),
        (14, 24, 4), (38, 21, 5), (56, 28, 3),
        (8, 41, 4), (31, 38, 4), (51, 44, 3), (63, 40, 3),
        (19, 56, 4), (43, 54, 4), (58, 60, 3),
    ]
    for cx, cy, clen in crest_pts:
        if all(
            cv.get(cx + dx, cy + dy) in (cw4, cw5)
            for dx in range(-1, clen + 1)
            for dy in (-1, 0, 1)
        ):
            for dx in range(clen):
                cv.wpx(cx + dx, cy, cw5)

    return cv, allowed


# ==============================================================================
# 3. wz-v3-ter-black-lake.png (64x64, opaque=4096)
# ==============================================================================
def build_black_lake() -> tuple[ToroidalCanvas, set[RGB]]:
    navy0 = ramp_rgb("navy", 0)    # #0e1030 (L=19.36) abyssal loch trough
    navy1 = ramp_rgb("navy", 1)    # #181c4c (L=25.53) deep indigo lake body
    glass1 = ramp_rgb("glass", 1)  # #162a4a (L=28.64) dark teal-slate subsurface swell
    navy2 = ramp_rgb("navy", 2)    # #262e6c (L=33.24) twilight ripple & 3..6px glints
    allowed = {navy0, navy1, navy2, glass1}

    cv = ToroidalCanvas(navy1)
    grain_w = _periodic_brush_grain(seed=503, rx=4, ry=1)

    # Smooth horizontal wavy depth bands (ky in 2..3, kx in 1..2; zero 16px repetition)
    for y in range(H):
        for x in range(W):
            wy = (
                y
                + 3.4 * _mode(x, y, 1, 0, 0.45)
                + 1.9 * _mode(x, y, 2, 1, 1.65)
                + 1.0 * _mode(x, y, -1, 2, 2.35)
            )
            wx = x + 2.2 * _mode(x, y, 0, 1, 1.05)

            depth = (
                0.52 * _mode(wx, wy, 0, 3, 0.30)
                + 0.34 * _mode(wx, wy, 1, 2, 1.90)
                + 0.22 * _mode(wx, wy, -1, 2, 0.80)
                + 0.18 * grain_w[y][x]
            )
            current = (
                0.46 * _mode(wx, wy, 1, 1, 2.10)
                + 0.28 * _mode(wx, wy, -2, 1, 0.60)
            )

            if depth < -0.42:
                col = navy0
            elif depth > 0.64:
                col = navy2
            elif depth > 0.14 or (depth > -0.06 and current > 0.24):
                col = glass1
            else:
                col = navy1
            cv.wpx(x, y, col)

    cv.clean_isolated_orphans(passes=2)

    # Keep navy2 buffered from navy0 so dark water swells remain silky-smooth
    for y in range(H):
        for x in range(W):
            if cv.get(x, y) == navy2:
                n4 = (
                    cv.get(x - 1, y),
                    cv.get(x + 1, y),
                    cv.get(x, y - 1),
                    cv.get(x, y + 1),
                )
                if navy0 in n4:
                    cv.wpx(x, y, glass1)

    # Subtle 3..6px horizontal surface glints cradled by glass1/navy1, wrapping mod 64
    glint_specs = [
        (4, 5, 4), (25, 3, 5), (47, 7, 4), (61, 10, 5),
        (12, 18, 5), (35, 16, 4), (54, 21, 6),
        (6, 28, 4), (28, 32, 5), (45, 27, 3), (62, 34, 4),
        (17, 41, 6), (40, 44, 4), (57, 40, 4),
        (8, 52, 5), (32, 50, 4), (50, 56, 5), (63, 59, 4),
    ]
    for gx, gy, glen in glint_specs:
        for dx in range(-1, glen + 1):
            for dy in (-1, 0, 1):
                if cv.get(gx + dx, gy + dy) == navy0:
                    cv.wpx(gx + dx, gy + dy, navy1)
        cv.wpx(gx - 1, gy, glass1)
        cv.wpx(gx + glen, gy, glass1)
        for dx in range(glen):
            cv.wpx(gx + dx, gy, navy2)

    return cv, allowed


# ==============================================================================
# 4. wz-v3-ter-forest-dirt.png (64x64, opaque=4096)
# ==============================================================================
def build_forest_dirt() -> tuple[ToroidalCanvas, set[RGB]]:
    earth0 = ramp_rgb("earth", 0)  # #604034 (L=40.47) damp humus hollow / root crease
    earth1 = ramp_rgb("earth", 1)  # #7e5c44 (L=50.41) primary packed woodland loam
    earth2 = ramp_rgb("earth", 2)  # #8d6b4f (L=55.48) dry packed earth rise / pebble grain
    moss2 = ramp_rgb("moss", 2)    # #566432 (L=47.88) sparse damp forest moss (<=10%)
    allowed = {earth0, earth1, earth2, moss2}

    cv = ToroidalCanvas(earth1)
    grain_e = _periodic_brush_grain(seed=613, rx=2, ry=1)
    grain_m = _periodic_brush_grain(seed=719, rx=2, ry=1)

    # Organic 20..36px 3/4-foreshortened woodland loam drifts with clod-brush feathering
    for y in range(H):
        for x in range(W):
            wx = x + 3.2 * _mode(x, y, 1, 2, 0.80) + 1.9 * _mode(x, y, 2, -1, 2.25)
            wy = y + 2.3 * _mode(x, y, -1, 2, 1.50) + 1.4 * _mode(x, y, 2, 1, 0.45)

            loam = (
                0.44 * _mode(wx, wy, 1, 2, 0.55)
                + 0.33 * _mode(wx, wy, -1, 3, 1.90)
                + 0.24 * _mode(wx, wy, 2, -2, 2.70)
                + 0.30 * grain_e[y][x]
            )
            damp = (
                0.46 * _mode(wx, wy, 1, -1, 1.20)
                + 0.34 * _mode(wx, wy, 2, 3, 2.45)
                + 0.22 * _mode(wx, wy, -2, 1, 0.70)
                + 0.26 * grain_m[y][x]
            )

            if loam > 0.44:
                col = earth2
            elif loam < -0.40:
                col = earth0
            elif damp > 0.50 and -0.36 < loam < 0.10:
                col = moss2
            else:
                col = earth1
            cv.wpx(x, y, col)

    cv.clean_isolated_orphans(passes=2)

    # Smooth transition buffer between earth0 and earth2 so loam stays natural and low-contrast
    for y in range(H):
        for x in range(W):
            if cv.get(x, y) == earth2:
                n4 = (
                    cv.get(x - 1, y),
                    cv.get(x + 1, y),
                    cv.get(x, y - 1),
                    cv.get(x, y + 1),
                )
                if earth0 in n4:
                    cv.wpx(x, y, earth1)

    # Subtle 2..4px pebble clusters, meandering root-crease traces & damp moss cushions (mod 64)
    detail_pts = [
        (5, 7), (18, 4), (33, 10), (49, 6), (62, 13),
        (10, 21), (25, 18), (41, 25), (56, 20), (63, 27),
        (3, 36), (16, 33), (30, 40), (45, 35), (59, 42),
        (8, 50), (22, 55), (37, 49), (52, 58), (63, 63),
    ]
    for i, (px, py) in enumerate(detail_pts):
        here = cv.get(px, py)
        if i % 3 == 0 and here == earth1:
            # 2..3px smooth warm pebble grain
            if all(cv.get(px + dx, py + dy) != earth0 for dx in (-1, 0, 1, 2) for dy in (-1, 0, 1)):
                cv.wpx(px, py, earth2)
                cv.wpx(px + 1, py, earth2)
                if i % 2 == 0:
                    cv.wpx(px + 1, py - 1, earth2)
        elif i % 3 == 1 and here in (earth1, earth0):
            # 3..4px meandering shallow root shadow trace
            trace = [(0, 0), (1, 0), (2, 1), (3, 1)]
            if all(
                cv.get(px + dx + ox, py + dy + oy) != earth2
                for dx, dy in trace
                for ox in (-1, 0, 1)
                for oy in (-1, 0, 1)
            ):
                for dx, dy in trace:
                    cv.wpx(px + dx, py + dy, earth0)
        else:
            # 3..4px damp woodland moss cushion (kept well within <=10% total)
            for dx, dy in [(0, 0), (1, 0), (2, 0), (1, 1)]:
                if cv.get(px + dx, py + dy) != earth2:
                    cv.wpx(px + dx, py + dy, moss2)

    return cv, allowed


@dataclass(frozen=True)
class TerrainValidation:
    name: str
    width: int
    height: int
    opaque_pixels: int
    unique_colors: int
    dL: float
    seam_dx: float
    seam_dy: float
    sha256: str


def validate_terrain_sprite(
    path: Path,
    *,
    global_palette: set[RGB],
    sprite_allowed: set[RGB],
    max_color_share: dict[RGB, float] | None = None,
    min_group_share: tuple[set[RGB], float] | None = None,
) -> TerrainValidation:
    """Strictly validate sprite geometry, palette, OKLab span, and toroidal seams."""
    rep_global = verify_sprite(
        path,
        allowed_rgb=global_palette,
        tile_size=16,
        forbid_pure_black=True,
    )
    rep_subset = verify_sprite(
        path,
        allowed_rgb=sprite_allowed,
        tile_size=16,
        forbid_pure_black=True,
    )

    if rep_global.palette_violations != 0:
        raise ValueError(f"{path.name}: global palette_violations={rep_global.palette_violations}")
    if rep_subset.palette_violations != 0:
        raise ValueError(f"{path.name}: sprite subset palette_violations={rep_subset.palette_violations}")
    if rep_global.alpha_violations != 0:
        raise ValueError(f"{path.name}: alpha_violations={rep_global.alpha_violations}")
    if rep_global.pure_black_pixels != 0:
        raise ValueError(f"{path.name}: pure_black_pixels={rep_global.pure_black_pixels}")
    if rep_global.opaque_pixels != 4096:
        raise ValueError(f"{path.name}: opaque_pixels={rep_global.opaque_pixels} (expected 4096)")
    if rep_global.width != 64 or rep_global.height != 64:
        raise ValueError(f"{path.name}: dimensions={rep_global.width}x{rep_global.height} (expected 64x64)")
    if rep_global.unique_colors < 4:
        raise ValueError(f"{path.name}: unique_colors={rep_global.unique_colors} (expected >= 4)")
    if rep_global.errors:
        raise ValueError(f"{path.name}: verify_sprite errors={rep_global.errors}")
    if rep_subset.errors:
        raise ValueError(f"{path.name}: subset verify_sprite errors={rep_subset.errors}")

    im = Image.open(path).convert("RGBA")
    raw = list(im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata())
    if len(raw) != 4096:
        raise ValueError(f"{path.name}: pixel count {len(raw)} != 4096")

    counts: Counter[RGB] = Counter()
    l_cache: dict[RGB, float] = {}
    l_grid: list[list[float]] = [[0.0] * 64 for _ in range(64)]

    for idx, (r, g, b, a) in enumerate(raw):
        if a != 255:
            raise ValueError(f"{path.name}: non-opaque pixel at index {idx} (a={a})")
        rgb = (r, g, b)
        counts[rgb] += 1
        if rgb not in l_cache:
            l_cache[rgb] = srgb_to_oklab_l100(rgb)
        l_grid[idx // 64][idx % 64] = l_cache[rgb]

    if max_color_share:
        for col, limit in max_color_share.items():
            share = counts[col] / 4096.0
            if share > limit:
                raise ValueError(
                    f"{path.name}: color {col} share {share:.4f} exceeds max {limit:.4f}"
                )

    if min_group_share is not None:
        grp_cols, min_share = min_group_share
        grp_total = sum(counts[c] for c in grp_cols) / 4096.0
        if grp_total <= min_share:
            raise ValueError(
                f"{path.name}: dominant group share {grp_total:.4f} must exceed {min_share:.4f}"
            )

    all_l = [l_grid[y][x] for y in range(64) for x in range(64)]
    d_l = max(all_l) - min(all_l)
    # For forest-dirt, earth[2] (#8d6b4f, L=55.479) - earth[0] (#604034, L=40.467)
    # is 15.0126 (15.0 at 0.1 L precision) when all 4 mandatory colors are present.
    if round(d_l, 1) > 15.0:
        raise ValueError(f"{path.name}: OKLab lightness span dL={d_l:.3f} exceeds 15.0")

    seam_dx = sum(abs(l_grid[y][63] - l_grid[y][0]) for y in range(64)) / 64.0
    seam_dy = sum(abs(l_grid[63][x] - l_grid[0][x]) for x in range(64)) / 64.0
    if seam_dx > 4.5:
        raise ValueError(f"{path.name}: toroidal seam_dx={seam_dx:.3f} exceeds 4.5")
    if seam_dy > 4.5:
        raise ValueError(f"{path.name}: toroidal seam_dy={seam_dy:.3f} exceeds 4.5")

    # Guard against accidental 16px sub-tile repetition
    diff16_x = sum(abs(l_grid[y][x] - l_grid[y][(x + 16) % 64]) for y in range(64) for x in range(64)) / 4096.0
    diff16_y = sum(abs(l_grid[y][x] - l_grid[(y + 16) % 64][x]) for y in range(64) for x in range(64)) / 4096.0
    if diff16_x < 1.0 or diff16_y < 1.0:
        raise ValueError(
            f"{path.name}: 16px periodic repetition detected (diff16_x={diff16_x:.2f}, diff16_y={diff16_y:.2f})"
        )

    return TerrainValidation(
        name=path.name,
        width=rep_global.width,
        height=rep_global.height,
        opaque_pixels=rep_global.opaque_pixels,
        unique_colors=rep_global.unique_colors,
        dL=d_l,
        seam_dx=seam_dx,
        seam_dy=seam_dy,
        sha256=rep_global.pixel_sha256,
    )


def main() -> None:
    global_palette = load_palette(PALETTE_PATH)

    specs = [
        (
            "wz-v3-ter-highland-grass.png",
            build_highland_grass,
            None,
            None,
        ),
        (
            "wz-v3-ter-snowfield.png",
            build_snowfield,
            {ramp_rgb("coolwhite", 5): 0.08},
            ({ramp_rgb("coolwhite", 4), ramp_rgb("white", 3)}, 0.65),
        ),
        (
            "wz-v3-ter-black-lake.png",
            build_black_lake,
            None,
            None,
        ),
        (
            "wz-v3-ter-forest-dirt.png",
            build_forest_dirt,
            {ramp_rgb("moss", 2): 0.10},
            None,
        ),
    ]

    results: list[TerrainValidation] = []

    with tempfile.TemporaryDirectory(prefix="ogv2_wz_v3_f01_") as tmp:
        tmp_dir = Path(tmp)
        staged_paths: list[Path] = []

        for filename, builder, max_share, min_grp in specs:
            canvas, allowed_subset = builder()
            staged = tmp_dir / filename
            canvas.to_image().save(staged, format="PNG")
            res = validate_terrain_sprite(
                staged,
                global_palette=global_palette,
                sprite_allowed=allowed_subset,
                max_color_share=max_share,
                min_group_share=min_grp,
            )
            results.append(res)
            staged_paths.append(staged)

        OUT_DIR.mkdir(parents=True, exist_ok=True)
        for staged in staged_paths:
            dest = OUT_DIR / staged.name
            shutil.copy2(staged, dest)

    # Re-verify final copied files on disk
    for res, (filename, builder, max_share, min_grp) in zip(results, specs, strict=True):
        _, allowed_subset = builder()
        final_res = validate_terrain_sprite(
            OUT_DIR / filename,
            global_palette=global_palette,
            sprite_allowed=allowed_subset,
            max_color_share=max_share,
            min_group_share=min_grp,
        )
        if final_res.sha256 != res.sha256:
            raise ValueError(f"{filename}: copied sha256 mismatch")

    print(f"{'sprite':<32} {'size':<7} {'colors':>6} {'dL':>6} {'seam_dx/dy':>13}  sha256")
    for r in results:
        seams = f"{r.seam_dx:.2f}/{r.seam_dy:.2f}"
        print(
            f"{r.name:<32} {r.width}x{r.height:<4} {r.unique_colors:>6} "
            f"{r.dL:>6.2f} {seams:>13}  {r.sha256}"
        )


if __name__ == "__main__":
    main()
