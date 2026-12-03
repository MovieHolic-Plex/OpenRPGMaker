#!/usr/bin/env python3
"""
Subagent F20 — Prehistoric Giant Dinosaur Skeletons, Fossils & Volcanic Vents (6 Gold Standard Sprites)
Target pack: tiledata/prehistoric/ogv2-f180/
Locked palette: harness/object-gen-v2/palettes/prehistoric.json (pv=0, av=0, #000000=0, zero text)

Sprites authored at 1x (16px grid):
  1. pr-f18-str-trex-ribcage-arch.png    (7x5 = 112x80px, structure) Colossal Bleached T-Rex Skull & Curved Ribcage Archway
  2. pr-f18-prop-mammoth-skeleton-tar.png(5x4 =  80x64px, prop)      Ancient Woolly Mammoth Skull & Spiraling Tusks in Tar-Pit
  3. pr-f18-prop-ammonite-fossil-slab.png(3x3 =  48x48px, prop)      Giant Spiraled Ammonite & Trilobite Fossil Relief Slab
  4. pr-f18-prop-amber-outcrop-insect.png(3x3 =  48x48px, prop)      Glowing Primeval Amber Resin Boulder trapping Dragonfly
  5. pr-f18-prop-lava-fumarole-vent.png  (4x4 =  64x64px, prop)      Cracked Volcanic Basalt Cone Fumarole & Sulfur Rim Crystals
  6. pr-f18-prop-dino-nest-eggs.png      (3x3 =  48x48px, prop)      Raised Mud-and-Fern Dinosaur Nest with 4 Speckled Eggs
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import tempfile
from pathlib import Path
from typing import Iterable, Sequence

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "prehistoric.json"
PIECES_DIR = REPO_ROOT / "tiledata" / "prehistoric" / "ogv2-f180" / "pieces"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


# ==============================================================================
# Palette Bank & Strict Binary-Alpha Pixel Canvas
# ==============================================================================


class PaletteBank:
    """Strict lookup helper over `prehistoric.json` material ramps."""

    def __init__(self, palette_path: Path = PALETTE_PATH) -> None:
        raw = json.loads(palette_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        self.allowed_rgb: set[tuple[int, int, int]] = set()
        for ramp_name, hex_list in raw["ramps"].items():
            parsed: list[RGBA] = []
            for hx in hex_list:
                s = hx.strip().lstrip("#")
                if len(s) != 6:
                    raise ValueError(f"Invalid hex {hx} in {ramp_name}")
                r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"Pure black #000000 forbidden in {ramp_name}")
                parsed.append((r, g, b, 255))
                self.allowed_rgb.add((r, g, b))
            self.ramps[ramp_name] = parsed

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def ramp(self, name: str) -> list[RGBA]:
        return self.ramps[name]


class PixelCanvas:
    """Deterministic integer-grid RGBA canvas enforcing locked palette & binary alpha."""

    def __init__(self, width: int, height: int, pal: PaletteBank) -> None:
        self.w = width
        self.h = height
        self.pal = pal
        self.buf: list[list[RGBA]] = [
            [TRANSPARENT for _ in range(width)] for _ in range(height)
        ]

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def is_opaque(self, x: int, y: int) -> bool:
        return self.in_bounds(x, y) and self.buf[y][x][3] == 255

    def get(self, x: int, y: int) -> RGBA:
        return self.buf[y][x] if self.in_bounds(x, y) else TRANSPARENT

    def put(self, x: int, y: int, color: RGBA, *, only_if_empty: bool = False) -> None:
        if not self.in_bounds(x, y):
            return
        if color[3] == 0:
            if not only_if_empty:
                self.buf[y][x] = TRANSPARENT
            return
        if only_if_empty and self.buf[y][x][3] != 0:
            return
        r, g, b, _ = color
        if (r, g, b) == (0, 0, 0) or (r, g, b) not in self.pal.allowed_rgb:
            raise ValueError(f"Illegal pixel RGB {(r, g, b)} at ({x}, {y})")
        self.buf[y][x] = (r, g, b, 255)

    def erase(self, x: int, y: int) -> None:
        if self.in_bounds(x, y):
            self.buf[y][x] = TRANSPARENT

    def plot_many(self, pts: Iterable[tuple[int, int, RGBA]]) -> None:
        for x, y, col in pts:
            self.put(x, y, col)

    def row_span(self, x0: int, y: int, colors: Sequence[RGBA | None]) -> None:
        for dx, col in enumerate(colors):
            if col is not None:
                self.put(x0 + dx, y, col)

    def hline(self, x0: int, x1: int, y: int, color: RGBA, *, only_if_empty: bool = False) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put(x, y, color, only_if_empty=only_if_empty)

    def vline(self, x: int, y0: int, y1: int, color: RGBA, *, only_if_empty: bool = False) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.put(x, y, color, only_if_empty=only_if_empty)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.put(x, y, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def fill_poly(self, vertices: Sequence[tuple[float, float]], color: RGBA, *, only_if_empty: bool = False) -> None:
        if len(vertices) < 3:
            return
        ys = [v[1] for v in vertices]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(vertices)
        for y in range(y_min, y_max + 1):
            py = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x0, y0 = vertices[i]
                x1, y1 = vertices[(i + 1) % n]
                if (y0 <= py < y1) or (y1 <= py < y0):
                    t = (py - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[k] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[k + 1] - 0.5)))
                for x in range(xa, xb + 1):
                    self.put(x, y, color, only_if_empty=only_if_empty)

    def disc(self, cx: float, cy: float, rx: float, ry: float, color: RGBA, *, only_if_empty: bool = False) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            dy = (y - cy) / max(0.35, ry)
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.35, rx)
                if dx * dx + dy * dy <= 1.0:
                    self.put(x, y, color, only_if_empty=only_if_empty)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        flat: list[RGBA] = []
        for row in self.buf:
            flat.extend(row)
        im.putdata(flat)
        return im


def h2d(x: int, y: int, seed: int = 17) -> int:
    """Deterministic integer hash in 0..255."""
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFF)


def paint_fern_frond(
    cv: PixelCanvas,
    pal: PaletteBank,
    x0: float,
    y0: float,
    angle_deg: float,
    length: int,
    *,
    bend: float = 0.0,
    bright: bool = True,
) -> None:
    """Sculpt a multi-pinna prehistoric jungle fern frond with material-dark tips & sunlit rachis."""
    fl1, fl2, fl3, fl4, fl5, fl6 = [pal.c("foliage", i) for i in range(1, 7)]
    gr2, gr3, gr4, gr5 = [pal.c("green", i) for i in range(2, 6)]
    rad = math.radians(angle_deg)
    for step in range(length + 1):
        t = step / max(1, length)
        cur_ang = rad + bend * (t * t)
        rx = x0 + math.cos(cur_ang) * step
        ry = y0 + math.sin(cur_ang) * step
        px, py = int(round(rx)), int(round(ry))
        span = int(round(3.1 * math.sin(math.pi * min(0.96, 0.14 + 0.86 * t))))
        nx = -math.sin(cur_ang)
        ny = math.cos(cur_ang)
        for s in range(-span, span + 1):
            lx = int(round(rx + nx * s))
            ly = int(round(ry + ny * s))
            if s == 0:
                col = (gr5 if t > 0.55 else gr4) if bright else (fl5 if t > 0.5 else fl4)
            elif abs(s) == span and span >= 2:
                col = fl1 if (step % 2 == 0) else fl2
            elif s < 0:
                col = (gr4 if step % 2 == 0 else fl5) if bright else fl3
            else:
                col = gr2 if step % 2 == 0 else fl2
            if abs(s) < span or (step % 2 == 0):
                cv.put(lx, ly, col)
        if step == length:
            cv.put(px, py, fl6 if bright else gr4)


def stroke_bone_curve(
    cv: PixelCanvas,
    samples: Sequence[tuple[float, float, float]],
    *,
    c_outline: RGBA,
    c_shadow: RGBA,
    c_mid: RGBA,
    c_light: RGBA,
    c_spec: RGBA,
    stain_below_y: int = 999,
    c_stain_dark: RGBA | None = None,
    c_stain_mid: RGBA | None = None,
    ring_period: int = 0,
) -> None:
    """Multi-pass volumetric bone/ivory curve renderer (prevents contour overwrite!)."""
    # Pass 1: Material-colored bone contour envelope
    for bx, by, br in samples:
        r_out = br + 0.78
        for py in range(int(by - r_out - 1), int(by + r_out + 2)):
            for px in range(int(bx - r_out - 1), int(bx + r_out + 2)):
                if math.hypot(px - bx, py - by) <= r_out:
                    cv.put(px, py, c_outline)

    # Pass 2: Shaded bone cylinder body (underside shadow + warm mid-ivory)
    for idx, (bx, by, br) in enumerate(samples):
        is_ring = ring_period > 0 and (idx % ring_period == 0)
        for py in range(int(by - br - 1), int(by + br + 2)):
            for px in range(int(bx - br - 1), int(bx + br + 2)):
                if math.hypot(px - bx, py - by) <= br:
                    if py >= stain_below_y and c_stain_dark is not None and c_stain_mid is not None:
                        cv.put(px, py, c_stain_dark if py >= stain_below_y + 2 else c_stain_mid)
                    elif is_ring:
                        cv.put(px, py, c_shadow if py >= by else c_mid)
                    elif py > by + 0.35 or px > bx + 0.65:
                        cv.put(px, py, c_shadow)
                    else:
                        cv.put(px, py, c_mid)

    # Pass 3: Sunlit top-left bleached ivory crest ridge
    for idx, (bx, by, br) in enumerate(samples):
        if ring_period > 0 and (idx % ring_period == 0):
            continue
        r_hi = max(0.75, br * 0.58)
        hx = bx - 0.35
        hy = by - 0.38
        for py in range(int(hy - r_hi - 1), int(hy + r_hi + 2)):
            if py >= stain_below_y:
                continue
            for px in range(int(hx - r_hi - 1), int(hx + r_hi + 2)):
                d = math.hypot(px - hx, py - hy)
                if d <= r_hi:
                    cv.put(px, py, c_spec if d <= r_hi * 0.48 else c_light)


# ==============================================================================
# Sprite 1: pr-f18-str-trex-ribcage-arch.png (7x5 = 112x80px, structure)
# Colossal Bleached T-Rex Skull & Curved Ribcage Archway in Red-Ochre & Vines
# ==============================================================================


def build_trex_ribcage_arch(pal: PaletteBank) -> PixelCanvas:
    """Author 112x80 3/4 Colossal Bleached T-Rex Skull & Walkable Curved Ribcage Archway."""
    cv = PixelCanvas(112, 80, pal)

    cr0, cr1, cr2, cr3, cr4, cr5, cr6 = [pal.c("cream", i) for i in range(7)]
    st0, st1, st2, st3, st4 = [pal.c("straw", i) for i in range(5)]
    yl3, yl4, yl5 = [pal.c("yellow", i) for i in range(3, 6)]
    so0, so1 = pal.c("soil", 0), pal.c("soil", 1)
    wd0 = pal.c("wood", 0)
    dw0 = pal.c("darkwood", 0)
    ak1, ak2, ak3, ak4, ak5, ak6 = [pal.c("aka", i) for i in range(1, 7)]
    ch1, ch2, ch3, ch4, ch5 = [pal.c("cha", i) for i in range(1, 6)]
    fl1, fl2, fl3, fl4, fl5 = [pal.c("foliage", i) for i in range(1, 6)]
    gr3, gr4, gr5 = pal.c("green", 3), pal.c("green", 4), pal.c("green", 5)
    or5 = pal.c("orange", 5)
    rd4 = pal.c("red", 4)

    # ------------------------------------------------------------------
    # 1) Twin Red-Ochre Earth & Sandstone Anchor Mounds (Left & Right)
    #    Central walkthrough gap x=41..71 stays completely open!
    # ------------------------------------------------------------------
    for y in range(48, 78):
        for x in range(2, 110):
            dl_x, dl_y = (x - 21.5) / 19.5, (y - 64.0) / 13.0
            wob_l = 0.07 * math.sin(x * 0.42 + y * 0.23) + 0.04 * math.cos(x * 0.85 - y * 0.35)
            in_left = (dl_x * dl_x + dl_y * dl_y + wob_l) <= 1.0

            dr_x, dr_y = (x - 90.0) / 19.0, (y - 63.5) / 13.5
            wob_r = 0.07 * math.cos(x * 0.39 - y * 0.27) + 0.04 * math.sin(x * 0.77 + y * 0.31)
            in_right = (dr_x * dr_x + dr_y * dr_y + wob_r) <= 1.0
            if not (in_left or in_right):
                continue

            rad2 = (dl_x * dl_x + dl_y * dl_y + wob_l) if in_left else (dr_x * dr_x + dr_y * dr_y + wob_r)
            nx_n = dl_x if in_left else dr_x
            ny_n = dl_y if in_left else dr_y
            if rad2 > 0.86:
                cv.put(x, y, so0 if ny_n > 0.18 else ak1)
                continue

            cl = h2d(x // 2, y // 2, 31)
            light = -0.55 * nx_n - 0.72 * ny_n + (cl - 128) / 520.0
            if ny_n > 0.52:
                col = ak1 if cl < 110 else ch1
            elif light > 0.32:
                col = ak6 if cl > 185 else (ak5 if cl > 85 else ch5)
            elif light > 0.06:
                col = ak4 if cl > 110 else ch4
            elif light > -0.22:
                col = ak3 if cl > 100 else ch3
            else:
                col = ak2 if cl > 95 else ch2
            if h2d(x, y, 73) > 247 and ny_n < 0.32:
                col = cr3
            cv.put(x, y, col)

    # ------------------------------------------------------------------
    # 2) True Walk-Through Ribcage Arch Geometry:
    #    Far-side ribs arch down into the RIGHT mound & upper background,
    #    while Near-side ribs flare cleanly over the open central archway!
    # ------------------------------------------------------------------
    # Back/recessed rib pairs framing the tunnel vault without blocking central doorway (x=43..69, y>36)
    far_ribs = [
        # (sx, sy, cx, cy, ex, ey, r0)
        (35, 19, 39, 32, 37, 54, 1.5),
        (44, 14, 48, 26, 42, 48, 1.5),
        (54, 11, 56, 21, 52, 34, 1.4),  # shortened broken dorsal rib tip high over arch!
        (65, 11, 68, 21, 71, 35, 1.4),  # shortened broken dorsal rib tip high over arch!
        (75, 13, 79, 27, 76, 51, 1.5),
        (83, 17, 87, 32, 83, 55, 1.5),
    ]
    for sx, sy, mcx, mcy, ex, ey, r0 in far_ribs:
        pts: list[tuple[float, float, float]] = []
        for i in range(38):
            t = i / 37.0
            bx = (1 - t) ** 2 * sx + 2 * (1 - t) * t * mcx + t * t * ex
            by = (1 - t) ** 2 * sy + 2 * (1 - t) * t * mcy + t * t * ey
            pts.append((bx, by, max(0.85, r0 * (1.0 - 0.30 * t))))
        stroke_bone_curve(
            cv, pts,
            c_outline=st0, c_shadow=st1, c_mid=st2, c_light=cr3, c_spec=cr4,
            stain_below_y=51, c_stain_dark=ak3, c_stain_mid=ch4,
        )

    # ------------------------------------------------------------------
    # 3) Right Anchor: Bleached Pelvic Ilium Blade & Caudal Tail Vertebrae
    # ------------------------------------------------------------------
    pelvis_poly = [
        (80, 18), (94, 17), (101, 23), (102, 33),
        (96, 40), (91, 51), (84, 53), (82, 38), (79, 25),
    ]
    cv.fill_poly(pelvis_poly, cr3)
    for y in range(16, 55):
        for x in range(78, 104):
            if not cv.is_opaque(x, y) or y > 53:
                continue
            edge = any(not cv.is_opaque(x + dx, y + dy) for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if edge and y < 50:
                cv.put(x, y, st0 if (x > 94 or y > 38) else cr1)
            elif y <= 21:
                cv.put(x, y, cr6 if x < 93 else cr5)
            elif y <= 27:
                cv.put(x, y, cr5 if (x + y) % 3 != 0 else yl4)
            elif y <= 37:
                cv.put(x, y, cr4 if x < 92 else cr3)
            else:
                cv.put(x, y, st3 if y < 47 else ak4)

    # Hip acetabulum socket cavity
    cv.disc(90.5, 29.0, 3.2, 2.6, dw0)
    cv.hline(89, 92, 26, cr6)

    # Articulated caudal tail vertebrae plunging into right red-ochre mound
    for tx, ty, tr in [(95, 31, 2.8), (98, 36, 2.6), (101, 42, 2.4), (103, 48, 2.2), (104, 53, 2.0)]:
        cv.disc(tx, ty, tr + 0.8, tr + 0.5, st0)
        cv.disc(tx, ty, tr, tr - 0.2, cr4)
        cv.hline(int(tx - 1), int(tx + 1), int(ty - 1), cr6)
        cv.line(int(tx), int(ty - tr), int(tx + 2), int(ty - tr - 3), cr5)

    # ------------------------------------------------------------------
    # 4) Sweeping Dorsal Vertebral Column & Tall Neural Spines (x=28..85, y=4..23)
    # ------------------------------------------------------------------
    for i in range(15):
        u = i / 14.0
        vx = 28.0 + u * 56.0
        vy = 22.5 - 13.0 * math.sin(math.pi * (0.08 + 0.84 * u))
        ix, iy = int(round(vx)), int(round(vy))
        spine_h = 5 if 3 <= i <= 11 else 4
        for hs in range(spine_h + 1):
            sx_p = ix + (hs // 3)
            sy_p = iy - 2 - hs
            cv.row_span(sx_p - 1, sy_p, [st0, cr6 if hs >= spine_h - 1 else cr5, cr3, st0])
        cv.disc(vx, vy, 3.1, 2.3, st0)
        cv.disc(vx, vy, 2.3, 1.6, cr4)
        cv.hline(ix - 1, ix + 1, iy - 1, cr6)
        cv.hline(ix - 1, ix + 1, iy + 1, st2)

    # ------------------------------------------------------------------
    # 5) Foreground Bleached Ivory Ribs Framing the Open Central Archway!
    # ------------------------------------------------------------------
    near_ribs = [
        # Outer left ribs plunge into left red-ochre bank; central ribs curve outward-high framing arch!
        (35, 19, 25, 34, 30, 56, 2.0),
        (44, 14, 33, 30, 38, 57, 2.1),
        (54, 11, 42, 22, 43, 41, 2.0),  # weathered broken rib tip framing left arch pillar!
        (65, 11, 75, 22, 72, 41, 2.0),  # weathered broken rib tip framing right arch pillar!
        (75, 13, 84, 30, 77, 56, 2.1),
        (83, 17, 91, 33, 84, 56, 1.9),
    ]
    for sx, sy, mcx, mcy, ex, ey, r0 in near_ribs:
        pts = []
        for i in range(48):
            t = i / 47.0
            bx = (1 - t) ** 2 * sx + 2 * (1 - t) * t * mcx + t * t * ex
            by = (1 - t) ** 2 * sy + 2 * (1 - t) * t * mcy + t * t * ey
            pts.append((bx, by, max(1.0, r0 * (1.0 - 0.28 * t))))
        stroke_bone_curve(
            cv, pts,
            c_outline=wd0, c_shadow=st2, c_mid=cr4, c_light=cr5, c_spec=cr6,
            stain_below_y=53, c_stain_dark=ak4, c_stain_mid=ch5,
        )
        if ey >= 54:
            cv.hline(ex - 2, ex + 2, ey + 1, ak4)
            cv.hline(ex - 2, ex + 2, ey + 2, ak3)

    # ------------------------------------------------------------------
    # 6) Colossal Bleached T-Rex Skull (Left Foreground Anchor: x=4..35, y=19..58)
    # ------------------------------------------------------------------
    cv.fill_poly([
        (29, 20), (22, 19), (14, 22), (7, 27), (5, 33), (6, 39),
        (13, 42), (21, 44), (28, 45), (34, 41), (35, 29), (33, 22),
    ], cr4)
    cv.fill_poly([
        (8, 45), (16, 48), (24, 49), (31, 46), (34, 42),
        (33, 52), (25, 56), (14, 55), (7, 51),
    ], cr3)

    for y in range(18, 57):
        for x in range(4, 36):
            if not cv.is_opaque(x, y) or y > 55:
                continue
            edge = any(not cv.is_opaque(x + dx, y + dy) for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if edge and y < 53:
                cv.put(x, y, wd0 if y > 42 else st0)
            elif y <= 24:
                cv.put(x, y, cr6 if (x + y) % 3 != 0 else yl5)
            elif y <= 31 and x <= 18:
                cv.put(x, y, cr5 if x < 14 else cr4)
            elif y >= 47:
                cv.put(x, y, cr3 if y < 51 else (ak5 if y > 53 else st3))
            else:
                cv.put(x, y, cr5 if x < 16 else cr4)

    # Anatomical skull cavities (naris, antorbital fenestra, keyhole orbit, lateral fenestra)
    cv.disc(8.8, 32.5, 1.8, 1.4, dw0)
    cv.fill_poly([(13, 32), (18, 27), (19, 35), (14, 35)], dw0)
    cv.hline(14, 18, 35, cr6)
    cv.fill_poly([(22, 27), (26, 25), (27, 33), (23, 34)], dw0)
    cv.put(24, 34, cr6)
    cv.fill_poly([(29, 27), (32, 28), (32, 35), (29, 35)], so0)

    # Gaping jaw shadow cleft & gleaming serrated ivory T-Rex teeth
    cv.fill_poly([(7, 40), (18, 43), (28, 44), (27, 48), (16, 48), (7, 45)], dw0)
    for tx, ty, tl in [(8, 40, 3), (11, 41, 4), (14, 42, 4), (17, 42, 3), (20, 43, 3), (23, 44, 2)]:
        for dy in range(tl):
            cv.put(tx, ty + dy, cr6 if dy < tl - 1 else yl5)
    for tx, ty in [(10, 45), (13, 46), (16, 47), (19, 47)]:
        cv.put(tx, ty, cr5)
        cv.put(tx, ty - 1, cr6)

    # Red-ochre soil overlapping buried chin of lower jaw
    for x in range(8, 27):
        my = 53 + int(1.4 * math.sin(x * 0.5))
        cv.put(x, my, ak5 if x % 2 == 0 else ch5)
        cv.put(x, my + 1, ak4)

    # ------------------------------------------------------------------
    # 7) Twining Jungle Vines, Blossoms & Prehistoric Ferns on Both Banks
    # ------------------------------------------------------------------
    vine_left = [(31, 55), (32, 48), (34, 40), (36, 31), (39, 22), (45, 14), (53, 11), (59, 12)]
    for i in range(len(vine_left) - 1):
        x0, y0 = vine_left[i]
        x1, y1 = vine_left[i + 1]
        cv.line(x0, y0, x1, y1, fl2)
        cv.put(x0 - 1, y0, gr4 if i % 2 == 0 else fl4)
        if i in (2, 5):
            cv.put(x0 - 2, y0, rd4)
            cv.put(x0 - 2, y0 - 1, or5)

    # Short hanging creepers under dorsal spine apex (kept high y<=25 so walkthrough arch is clean!)
    for hx, hy, hl in [(49, 12, 8), (57, 11, 10), (66, 11, 8)]:
        for dy in range(hl):
            cv.put(hx + (dy // 4), hy + dy, fl3 if dy % 2 == 0 else gr3)
        cv.put(hx + (hl // 4), hy + hl - 1, gr5)

    vine_right = [(85, 54), (83, 45), (80, 35), (78, 24), (74, 14)]
    for i in range(len(vine_right) - 1):
        cv.line(vine_right[i][0], vine_right[i][1], vine_right[i + 1][0], vine_right[i + 1][1], fl2)
        cv.put(vine_right[i][0] + 1, vine_right[i][1], gr4)

    paint_fern_frond(cv, pal, 29, 63, -148, 8, bend=-0.22, bright=True)
    paint_fern_frond(cv, pal, 31, 64, -35, 9, bend=0.20, bright=True)
    paint_fern_frond(cv, pal, 9, 59, -158, 6, bend=-0.15, bright=True)
    paint_fern_frond(cv, pal, 80, 62, -142, 9, bend=-0.22, bright=True)
    paint_fern_frond(cv, pal, 97, 63, -32, 8, bend=0.22, bright=True)

    return cv


# ==============================================================================
# Sprite 2: pr-f18-prop-mammoth-skeleton-tar.png (5x4 = 80x64px, prop)
# Ancient Woolly Mammoth Skull & Spiraling Ivory Tusks in Bubbling Dark Tar-Pit
# ==============================================================================


def build_mammoth_skeleton_tar(pal: PaletteBank) -> PixelCanvas:
    """Author 80x64 3/4 Ancient Woolly Mammoth Skull & Spiraling Ivory Tusks in Tar-Pit."""
    cv = PixelCanvas(80, 64, pal)

    ik0, ik1 = pal.c("ink", 0), pal.c("ink", 1)
    ku0, ku1, ku2, ku3 = [pal.c("kuro", i) for i in range(4)]
    kw3, kw4, kw5 = pal.c("kawara", 3), pal.c("kawara", 4), pal.c("kawara", 5)
    tl3 = pal.c("tile", 3)
    dw0, dw1 = pal.c("darkwood", 0), pal.c("darkwood", 1)
    so0, so1, so2, so3 = [pal.c("soil", i) for i in range(4)]
    ch1, ch2, ch3, ch4 = [pal.c("cha", i) for i in range(1, 5)]
    cr1, cr2, cr3, cr4, cr5, cr6 = [pal.c("cream", i) for i in range(1, 7)]
    st0, st1, st2, st3 = [pal.c("straw", i) for i in range(4)]
    yl3, yl4, yl5 = pal.c("yellow", 3), pal.c("yellow", 4), pal.c("yellow", 5)
    ms1, ms2, ms3, ms4 = [pal.c("moss", i) for i in range(1, 5)]

    # ------------------------------------------------------------------
    # 1) Irregular 3/4 Mud-Stone Rim & Glossy Viscous Black Tar-Pit Pool
    # ------------------------------------------------------------------
    cx, cy = 40.0, 44.5
    rx_rim, ry_rim = 36.5, 16.5
    for y in range(25, 63):
        for x in range(2, 78):
            dx = (x - cx) / rx_rim
            dy = (y - cy) / ry_rim
            ang = math.atan2(dy, dx)
            lobe = 0.08 * math.sin(3.0 * ang + 0.6) + 0.05 * math.cos(5.0 * ang - 1.1)
            r2 = dx * dx + dy * dy + lobe
            if r2 > 1.04:
                continue

            if r2 > 0.90:
                cv.put(x, y, dw0 if dy > 0.25 else so0)
            elif r2 > 0.72:
                cl = h2d(x // 2, y // 2, 19)
                if dy < -0.25:
                    cv.put(x, y, ch4 if cl > 130 else so3)
                elif dy < 0.25:
                    cv.put(x, y, so2 if cl > 110 else ch2)
                else:
                    cv.put(x, y, so1 if cl > 100 else ch1)
            elif r2 > 0.63 and dy < 0.0:
                cv.put(x, y, dw1 if (x + y) % 2 == 0 else so0)
            else:
                rip = math.sin(math.hypot(x - 38.0, (y - 44.0) * 1.9) * 0.95)
                cl = h2d(x, y, 43)
                if rip > 0.78 and cl > 90:
                    cv.put(x, y, kw3 if (x + y) % 3 == 0 else ku2)
                elif rip > 0.42:
                    cv.put(x, y, ik1 if cl > 100 else ku1)
                elif cl < 75:
                    cv.put(x, y, dw0)
                else:
                    cv.put(x, y, ku0 if (x + y) % 2 == 0 else ik0)

    # Moss & bog-sedge tufts along upper mud-stone lip
    for mx, my in [(11, 33), (15, 31), (63, 31), (67, 34)]:
        cv.row_span(mx, my, [ms1, ms3, ms4, ms2])
        cv.row_span(mx + 1, my + 1, [ms2, ms1])

    # ------------------------------------------------------------------
    # 2) Half-Submerged Bleached Mammoth Rib Arches Jutting from Rear-Right Tar
    #    Rendered via multi-pass `stroke_bone_curve` so bleached ivory gleams!
    # ------------------------------------------------------------------
    submerged_ribs = [
        (46, 20, 52, 17, 56, 39, 1.5),
        (51, 22, 58, 19, 62, 41, 1.4),
        (56, 25, 63, 23, 67, 43, 1.3),
    ]
    for sx, sy, mcx, mcy, ex, ey, rw in submerged_ribs:
        r_samples: list[tuple[float, float, float]] = []
        for i in range(34):
            t = i / 33.0
            bx = (1 - t) ** 2 * sx + 2 * (1 - t) * t * mcx + t * t * ex
            by = (1 - t) ** 2 * sy + 2 * (1 - t) * t * mcy + t * t * ey
            r_samples.append((bx, by, max(0.9, rw * (1.0 - 0.22 * t))))
        stroke_bone_curve(
            cv, r_samples,
            c_outline=st0, c_shadow=st2, c_mid=cr3, c_light=cr5, c_spec=cr6,
            stain_below_y=ey - 3, c_stain_dark=dw0, c_stain_mid=so1,
        )
        # Tar meniscus ripple ring around each submerged rib tip
        cv.hline(ex - 2, ex + 2, ey + 1, kw3)
        cv.put(ex, ey, dw0)

    # ------------------------------------------------------------------
    # 3) Towering Domed Woolly Mammoth Cranium (x=25..49, y=5..43)
    # ------------------------------------------------------------------
    cranium_poly = [
        (36, 5), (43, 6), (47, 11), (48, 19), (46, 27),
        (45, 39), (39, 43), (34, 43), (28, 39), (26, 27),
        (25, 18), (28, 10), (32, 6),
    ]
    cv.fill_poly(cranium_poly, cr4)

    for y in range(4, 44):
        for x in range(24, 50):
            if not cv.is_opaque(x, y) or y > 43:
                continue
            edge = any(not cv.is_opaque(x + dx, y + dy) for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if edge and y < 41:
                cv.put(x, y, dw0 if y > 35 else st0)
            elif y >= 39:
                cv.put(x, y, dw1 if y >= 41 else so1)
            elif y <= 11:
                cv.put(x, y, cr6 if x <= 40 else cr5)
            elif y <= 18:
                cv.put(x, y, cr5 if x <= 38 else cr4)
            elif y <= 28:
                cv.put(x, y, cr4 if x <= 36 else st3)
            else:
                if 35 <= x <= 37:
                    cv.put(x, y, st1 if x == 36 else st2)
                elif x < 35:
                    cv.put(x, y, cr5 if x <= 31 else cr4)
                else:
                    cv.put(x, y, cr4 if x <= 41 else st2)

    # Cranial suture line & sunlit dome highlights
    cv.plot_many([
        (36, 8, st2), (37, 9, st2), (37, 10, st1), (36, 11, st2),
        (31, 9, cr6), (32, 8, cr6), (33, 7, cr6), (34, 7, yl5),
    ])

    # Central Mammoth Nasal Trunk Fossa + Deep Lateral Eye Orbits
    cv.fill_poly([(32, 18), (36, 15), (41, 18), (40, 22), (33, 22)], dw0)
    cv.hline(34, 39, 22, cr6)
    cv.fill_poly([(26, 20), (29, 19), (30, 24), (27, 25)], dw0)
    cv.hline(27, 30, 18, cr6)
    cv.fill_poly([(43, 20), (46, 20), (46, 25), (43, 24)], dw0)
    cv.hline(43, 46, 19, cr4)

    # Glossy tar meniscus collar lapping against submerged skull base
    cv.hline(27, 46, 43, ku2)
    cv.hline(29, 44, 44, kw4)

    # ------------------------------------------------------------------
    # 4) Monumental Spiraling Bleached Ivory Tusks (Multi-Pass Volumetric!)
    #    Sweeping down to brush the black tar, then spiraling forward & high up!
    # ------------------------------------------------------------------
    left_ctrl = [
        (30.0, 35.5, 2.3),
        (26.5, 43.0, 2.2),
        (21.0, 48.5, 2.1),
        (14.5, 49.5, 2.0),
        (9.5,  45.0, 1.8),
        (7.0,  37.5, 1.6),
        (7.2,  29.0, 1.4),
        (10.5, 21.5, 1.1),
        (14.0, 17.5, 0.8),
    ]
    right_ctrl = [
        (42.0, 35.5, 2.3),
        (46.0, 43.5, 2.2),
        (52.5, 49.5, 2.1),
        (59.5, 50.5, 2.0),
        (65.5, 46.0, 1.8),
        (69.5, 38.5, 1.6),
        (70.2, 29.5, 1.4),
        (67.2, 21.5, 1.1),
        (63.5, 17.5, 0.8),
    ]

    for ctrl in (left_ctrl, right_ctrl):
        dense: list[tuple[float, float, float]] = []
        for seg in range(len(ctrl) - 1):
            x0, y0, r0 = ctrl[seg]
            x1, y1, r1 = ctrl[seg + 1]
            for s in range(12):
                u = s / 12.0
                dense.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u))
        dense.append(ctrl[-1])
        stroke_bone_curve(
            cv, dense,
            c_outline=st0,
            c_shadow=st2,
            c_mid=yl4,
            c_light=cr5,
            c_spec=cr6,
            stain_below_y=49,
            c_stain_dark=dw1,
            c_stain_mid=so1,
            ring_period=16,
        )

    # Sharp gleaming ivory tusk tips
    cv.plot_many([
        (14, 17, cr6), (15, 16, yl5),
        (63, 17, cr6), (62, 16, yl5),
    ])

    # Sticky black bitumen strands dripping from lower tusk curves into the tar!
    for dx, dy, dlen in [(11, 47, 5), (19, 50, 4), (55, 51, 4), (64, 48, 5), (69, 41, 6)]:
        for k in range(dlen):
            cv.put(dx, dy + k, dw0 if k % 2 == 0 else ku1)
        cv.put(dx, dy + dlen, kw4)

    # ------------------------------------------------------------------
    # 5) Swelling Glossy Tar Bubbles & Bursting Gas Rings
    # ------------------------------------------------------------------
    cv.disc(33, 53, 3.6, 2.7, dw0)
    cv.disc(33, 53, 2.7, 1.9, ku1)
    cv.row_span(31, 52, [kw4, kw5, cr5])
    cv.put(31, 53, tl3)

    cv.disc(47, 55, 3.1, 2.3, dw0)
    cv.disc(47, 55, 2.2, 1.5, ik1)
    cv.row_span(46, 54, [kw5, cr5])
    cv.put(45, 55, kw3)

    cv.disc(21, 38, 2.4, 1.8, dw0)
    cv.disc(21, 38, 1.6, 1.1, ku2)
    cv.row_span(20, 37, [cr4, kw4])

    for ang_d in range(0, 360, 25):
        rx_p = int(round(59 + 3.4 * math.cos(math.radians(ang_d))))
        ry_p = int(round(48 + 1.6 * math.sin(math.radians(ang_d))))
        cv.put(rx_p, ry_p, kw4 if ang_d < 180 else ku3)

    return cv


# ==============================================================================
# Sprite 3: pr-f18-prop-ammonite-fossil-slab.png (3x3 = 48x48px, prop)
# Giant Spiraled Ammonite & Trilobite Fossil Relief Slab in Mossy Limestone
# ==============================================================================


def build_ammonite_fossil_slab(pal: PaletteBank) -> PixelCanvas:
    """Author 48x48 3/4 Giant Spiraled Ammonite & Trilobite Fossil Slab in Mossy Limestone."""
    cv = PixelCanvas(48, 48, pal)

    sn0, sn1, sn2, sn3, sn4, sn5, sn6 = [pal.c("stone", i) for i in range(7)]
    ib4, ib5 = pal.c("ibushi", 4), pal.c("ibushi", 5)
    ik0 = pal.c("ink", 0)
    so0, so1, so2 = pal.c("soil", 0), pal.c("soil", 1), pal.c("soil", 2)
    st0, st1, st2 = pal.c("straw", 0), pal.c("straw", 1), pal.c("straw", 2)
    cr3, cr4, cr5, cr6 = [pal.c("cream", i) for i in range(3, 7)]
    yl2, yl3, yl4, yl5 = [pal.c("yellow", i) for i in range(2, 6)]
    ch2, ch3, ch4, ch5 = [pal.c("cha", i) for i in range(2, 6)]
    ms0, ms1, ms2, ms4, ms5 = pal.c("moss", 0), pal.c("moss", 1), pal.c("moss", 2), pal.c("moss", 4), pal.c("moss", 5)
    gr3, gr4, gr5 = pal.c("green", 3), pal.c("green", 4), pal.c("green", 5)
    fl2, fl3, fl5 = pal.c("foliage", 2), pal.c("foliage", 3), pal.c("foliage", 5)

    # ------------------------------------------------------------------
    # 1) Grounded Contact Shadow & Heavy Chiseled 3/4 Limestone Boulder
    # ------------------------------------------------------------------
    cv.disc(24.5, 42.5, 19.5, 3.8, ik0)
    cv.disc(25.0, 43.0, 18.0, 3.0, sn0)

    boulder_poly = [
        (11, 4), (27, 3), (38, 6), (43, 12), (45, 23),
        (44, 35), (39, 42), (24, 44), (9, 42), (4, 35),
        (3, 21), (6, 10),
    ]
    cv.fill_poly(boulder_poly, sn3)

    for y in range(3, 45):
        for x in range(3, 46):
            if not cv.is_opaque(x, y) or y >= 44 or cv.get(x, y) == ik0:
                continue
            edge = any(
                (not cv.is_opaque(x + dx, y + dy)) or cv.get(x + dx, y + dy) == ik0
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            cl = h2d(x // 2, y // 2, 57)
            if edge:
                cv.put(x, y, sn0 if (y > 32 or x > 38) else sn1)
            elif y <= 11 - (x - 20) // 9:
                cv.put(x, y, sn6 if (x < 26 and cl > 130) else (sn5 if cl > 80 else ib5))
            elif y >= 37 + (1 if 14 <= x <= 34 else 0):
                if y == 38 and 10 <= x <= 38:
                    cv.put(x, y, sn4)
                else:
                    cv.put(x, y, sn1 if (cl < 95 or x > 35) else sn2)
            elif x <= 6:
                cv.put(x, y, sn4 if cl > 110 else ib4)
            elif x >= 41:
                cv.put(x, y, sn1 if cl < 120 else sn2)
            else:
                cv.put(x, y, ib4 if cl > 125 else sn3)

    for fx in (13, 23, 34):
        cv.vline(fx, 38, 42, sn0)
        cv.vline(fx + 1, 39, 42, sn3)

    # ------------------------------------------------------------------
    # 2) Recessed Dark-Shale Fossil Matrix Bed (x=7..40, y=10..37)
    #    Darkened slightly so the mineralized golden-ivory fossils POP at 1x!
    # ------------------------------------------------------------------
    matrix_poly = [
        (11, 10), (28, 9), (38, 13), (40, 23),
        (39, 34), (32, 38), (13, 37), (7, 31), (7, 18),
    ]
    cv.fill_poly(matrix_poly, st1)
    for y in range(9, 39):
        for x in range(7, 41):
            if cv.get(x, y) != st1:
                continue
            cl = h2d(x, y, 91)
            if cv.get(x, y - 1) in (sn5, sn6, ib5, sn4, ib4):
                cv.put(x, y, so0)
            elif cv.get(x, y + 1) in (sn3, sn4, ib4, sn2):
                cv.put(x, y, cr3)
            else:
                cv.put(x, y, st1 if cl > 135 else (so2 if cl > 55 else st0))

    # ------------------------------------------------------------------
    # 3) Giant Ribbed Logarithmic-Spiral Ammonite Relief (cx=19.2, cy=23.5)
    #    3-pass chambered spiral + continuous dark spiral suture seam!
    # ------------------------------------------------------------------
    acx, acy = 19.2, 23.5
    steps_sp = 260
    # Pass A: Dark relief cast shadow + outer spiral trench
    for s in range(steps_sp + 1):
        phi = (s / steps_sp) * (5.35 * math.pi)
        r_mid = 0.85 + 0.58 * phi
        whorl_r = 0.72 + 0.135 * phi
        bx = acx + r_mid * math.cos(phi - 2.4)
        by = acy + (r_mid * math.sin(phi - 2.4)) * 0.94
        cv.disc(bx + 0.5, by + 0.6, whorl_r + 0.55, whorl_r + 0.55, so0)

    # Pass B: Mineralized golden-ivory ribbed chambers across all 2.75 whorls
    for s in range(steps_sp + 1):
        phi = (s / steps_sp) * (5.35 * math.pi)
        r_mid = 0.85 + 0.58 * phi
        whorl_r = 0.68 + 0.130 * phi
        bx = acx + r_mid * math.cos(phi - 2.4)
        by = acy + (r_mid * math.sin(phi - 2.4)) * 0.94

        rib_wave = math.sin(phi * 7.5)
        is_groove = rib_wave < -0.45 and phi > 2.8
        top_lit = (bx - acx) * (-0.45) + (by - acy) * (-0.75) > -1.5

        for py in range(int(by - whorl_r - 1), int(by + whorl_r + 2)):
            for px in range(int(bx - whorl_r - 1), int(bx + whorl_r + 2)):
                d = math.hypot(px - bx, py - by)
                if d > whorl_r:
                    continue
                if is_groove:
                    cv.put(px, py, so1 if py > by else ch2)
                elif d <= whorl_r * 0.52 and (px <= bx or py <= by):
                    cv.put(px, py, cr6 if (top_lit and rib_wave > 0.1) else (yl5 if top_lit else yl4))
                elif py <= by + 0.25:
                    cv.put(px, py, cr4 if top_lit else yl3)
                else:
                    cv.put(px, py, yl3 if top_lit else ch5)

    # Pass C: Continuous 1px dark spiral suture line separating adjacent whorls!
    for s in range(42, steps_sp + 1, 2):
        phi = (s / steps_sp) * (5.35 * math.pi)
        r_seam = 0.85 + 0.58 * phi - (0.70 + 0.132 * phi)
        if r_seam < 1.1:
            continue
        sx_p = int(round(acx + r_seam * math.cos(phi - 2.4)))
        sy_p = int(round(acy + (r_seam * math.sin(phi - 2.4)) * 0.94))
        cv.put(sx_p, sy_p, so0 if sy_p >= acy else ch2)

    # Crisp central umbilicus coil & flared outer shell aperture lip
    cv.plot_many([
        (19, 23, cr6), (20, 23, yl5), (19, 24, so0), (20, 24, ch2),
        (28, 19, cr6), (29, 20, cr6), (29, 21, yl5), (30, 21, so0),
        (28, 22, so0), (29, 22, so0),
    ])

    # Secondary tiny juvenile ammonite coil in upper-right shale matrix (x=32..37, y=13..18)
    cv.disc(34.5, 15.5, 2.5, 2.3, so0)
    cv.plot_many([
        (34, 14, cr5), (35, 14, yl4), (36, 15, yl3),
        (36, 16, ch4), (35, 17, ch3), (33, 16, yl4),
        (33, 15, cr6), (34, 15, so0), (35, 16, yl5),
    ])

    # ------------------------------------------------------------------
    # 4) Articulated Segmented Trilobite Relief (Lower-Right Matrix: x=30..39, y=24..36)
    # ------------------------------------------------------------------
    cv.disc(34.5, 30.2, 4.3, 5.8, so0)
    cv.row_span(32, 25, [yl4, cr5, cr6, cr5, yl3])
    cv.row_span(31, 26, [cr4, yl5, ch4, cr5, ch4, yl4, ch3])
    cv.row_span(31, 27, [yl3, so0, yl4, cr5, yl4, so0, ch3])
    cv.put(30, 28, yl3)
    cv.put(38, 28, ch3)

    for seg_i, ty in enumerate(range(28, 34)):
        if seg_i % 2 == 0:
            cv.row_span(31, ty, [yl4, cr4, ch2, cr6, yl4, ch2, yl3])
        else:
            cv.row_span(31, ty, [ch3, yl2, so1, yl4, ch4, so1, ch2])

    cv.row_span(32, 34, [yl3, cr4, yl4, ch4, ch3])
    cv.row_span(33, 35, [ch3, yl3, ch2])

    # Hairline limestone diagenetic fracture across left margin into matrix
    cv.plot_many([(6, 25, sn0), (7, 26, so0), (8, 26, so1), (9, 27, so0)])

    # ------------------------------------------------------------------
    # 5) Clustered Emerald Moss Carpet & Sprouting Fern Shoots on Limestone Ledge
    # ------------------------------------------------------------------
    moss_clusters = [
        (10, 7, 3.8, 2.3), (16, 5, 4.5, 2.5), (23, 5, 4.0, 2.2),
        (35, 8, 3.4, 2.1), (7, 13, 2.6, 2.4), (8, 38, 3.0, 1.8),
    ]
    for mcx, mcy, mrx, mry in moss_clusters:
        for y in range(int(mcy - mry - 1), int(mcy + mry + 2)):
            for x in range(int(mcx - mrx - 1), int(mcx + mrx + 2)):
                d = math.hypot((x - mcx) / mrx, (y - mcy) / mry)
                if d > 1.0:
                    continue
                cl = h2d(x, y, 113)
                if d > 0.78:
                    cv.put(x, y, ms0 if y > mcy else ms1)
                elif y < mcy - 0.3 and x < mcx + 1:
                    cv.put(x, y, gr5 if cl > 190 else (ms5 if cl > 110 else gr4))
                elif y < mcy + 0.5:
                    cv.put(x, y, ms4 if cl > 120 else gr3)
                else:
                    cv.put(x, y, ms2 if cl > 100 else fl2)

    cv.plot_many([
        (13, 4, fl3), (13, 3, gr4), (14, 2, gr5), (15, 2, fl5), (15, 3, gr3),
        (37, 6, fl3), (38, 5, gr4), (39, 5, gr5),
        # Weathered limestone rubble chips & lichen flecks along boulder toe
        (10, 41, sn4), (11, 41, sn3), (11, 42, sn1),
        (28, 42, sn4), (29, 42, sn3), (30, 42, sn1),
        (37, 40, ms2), (38, 40, ms4), (38, 41, ms1),
        (5, 29, sn5), (5, 30, sn4),
    ])

    return cv


# ==============================================================================
# Sprite 4: pr-f18-prop-amber-outcrop-insect.png (3x3 = 48x48px, prop)
# Glowing Translucent Golden-Orange Primeval Amber trapping Prehistoric Dragonfly
# ==============================================================================


def build_amber_outcrop_insect(pal: PaletteBank) -> PixelCanvas:
    """Author 48x48 3/4 Glowing Primeval Amber Resin Boulder with Trapped Dragonfly on Basalt."""
    cv = PixelCanvas(48, 48, pal)

    ik0 = pal.c("ink", 0)
    ku0, ku1, ku2, ku3, ku4, ku5 = [pal.c("kuro", i) for i in range(6)]
    ap1, ap4 = pal.c("asphalt", 1), pal.c("asphalt", 4)
    cd0, cd1, cd2, cd3, cd4 = [pal.c("cedar", i) for i in range(5)]
    dw0, dw1 = pal.c("darkwood", 0), pal.c("darkwood", 1)
    mp0, mp1, mp2 = pal.c("maple", 0), pal.c("maple", 1), pal.c("maple", 2)
    rd1, rd2, rd3 = pal.c("red", 1), pal.c("red", 2), pal.c("red", 3)
    or1, or2, or3, or4, or5 = [pal.c("orange", i) for i in range(1, 6)]
    rt4, rt5, rt6 = pal.c("rooftile", 4), pal.c("rooftile", 5), pal.c("rooftile", 6)
    yl4, yl5 = pal.c("yellow", 4), pal.c("yellow", 5)
    cr6 = pal.c("cream", 6)
    ms1, ms2, ms3, ms4 = [pal.c("moss", i) for i in range(1, 5)]
    gr3, gr4 = pal.c("green", 3), pal.c("green", 4)

    # ------------------------------------------------------------------
    # 1) Ground Contact Shadow & Hexagonal-Fractured Volcanic Basalt Outcrop
    # ------------------------------------------------------------------
    cv.disc(24.5, 42.5, 19.5, 3.8, ik0)
    cv.disc(25.0, 43.0, 18.0, 2.9, ku0)

    basalt_poly = [
        (7, 29), (15, 25), (33, 25), (41, 28), (45, 34),
        (43, 41), (35, 44), (13, 44), (5, 41), (3, 35),
    ]
    cv.fill_poly(basalt_poly, ku2)

    col_seams = {9, 16, 24, 32, 39}
    for y in range(25, 45):
        for x in range(3, 46):
            if not cv.is_opaque(x, y) or cv.get(x, y) == ik0:
                continue
            edge = any(
                (not cv.is_opaque(x + dx, y + dy)) or cv.get(x + dx, y + dy) == ik0
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            cl = h2d(x // 2, y // 2, 131)
            if edge:
                cv.put(x, y, ku0 if (y > 38 or x > 36) else ap1)
            elif y <= 31:
                cv.put(x, y, ku5 if (x < 16 and cl > 120) else (ku4 if cl > 90 else ap4))
            elif x in col_seams and y >= 32:
                cv.put(x, y, ku0)
            elif (x - 1) in col_seams and y >= 32 and x < 35:
                cv.put(x, y, ku4 if y < 37 else ku3)
            else:
                cv.put(x, y, ku2 if (x < 28 and cl > 95) else (ap1 if x > 33 else ku1))

    # Petrified conifer root, fallen pine needles & moss cushion on basalt shelf
    for rx, ry in [(12, 28), (10, 30), (8, 33), (7, 36), (6, 39)]:
        cv.row_span(rx, ry, [cd0, cd4, cd3, cd1])
    cv.row_span(35, 38, [ms1, ms3, gr4, ms4, ms2])
    cv.row_span(36, 39, [ms2, gr3, ms1])
    cv.row_span(5, 31, [ms2, ms4, gr4])

    # Secondary small glowing amber nodules on right & left basalt steps
    cv.fill_poly([(37, 29), (40, 29), (41, 33), (39, 35), (36, 34)], mp1)
    cv.fill_poly([(37, 30), (39, 30), (40, 33), (38, 34), (37, 33)], or4)
    cv.plot_many([(38, 30, cr6), (38, 31, yl5), (39, 33, rd2)])

    cv.fill_poly([(7, 26), (10, 25), (11, 29), (8, 30)], mp1)
    cv.plot_many([
        (8, 26, cr6), (9, 26, yl5),
        (8, 27, or5), (9, 27, or4),
        (8, 28, or3), (9, 28, rd2),
    ])

    # Fallen prehistoric conifer needles scattered on basalt shelf
    cv.plot_many([
        (18, 41, cd3), (19, 41, cd2), (20, 42, cd1),
        (26, 42, cd3), (27, 41, cd4), (33, 41, cd2),
    ])

    # ------------------------------------------------------------------
    # 2) Towering Faceted & Rounded Golden-Orange Primeval Amber Boulder
    # ------------------------------------------------------------------
    amber_poly = [
        (18, 4), (28, 4), (35, 9), (39, 17), (38, 28),
        (34, 34), (25, 37), (15, 36), (10, 30), (8, 19), (11, 10),
    ]
    cv.fill_poly(amber_poly, or3)

    amber_allowed = {or3, mp0, mp1, mp2, rd1, rd2, rd3, or1, or2, or4, or5, rt4, rt5, rt6, yl4, yl5, cr6}
    acx, acy = 23.2, 20.5
    for y in range(4, 38):
        for x in range(8, 40):
            if cv.get(x, y) != or3:
                continue
            dx = (x - acx) / 15.2
            dy = (y - acy) / 16.5
            r = math.hypot(dx, dy)
            amber_edge = any(
                cv.get(x + ox, y + oy) not in amber_allowed
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if amber_edge:
                if y <= 10 and x <= 29:
                    cv.put(x, y, or1)
                elif y >= 32 or x >= 35:
                    cv.put(x, y, mp0)
                else:
                    cv.put(x, y, mp1)
                continue

            if y <= 11 - abs(x - 22) // 5:
                if x <= 23:
                    cv.put(x, y, rt6 if (x + y) % 3 != 0 else yl5)
                else:
                    cv.put(x, y, or5 if x <= 30 else or4)
                continue

            # Volumetric subsurface glow + lower-right internal gem caustic!
            caustic = 1.02 - r + 0.16 * (-dx - 0.45 * dy)
            if 0.10 < dx < 0.62 and 0.12 < dy < 0.62 and r < 0.78:
                caustic += 0.26

            if caustic > 0.74:
                cv.put(x, y, yl5 if caustic > 0.88 else rt6)
            elif caustic > 0.54:
                cv.put(x, y, or5 if (x + y) % 2 == 0 else rt5)
            elif caustic > 0.35:
                cv.put(x, y, or4 if y < 28 else rt4)
            elif caustic > 0.18:
                cv.put(x, y, or3 if x < 32 else rd3)
            elif caustic > 0.04:
                cv.put(x, y, or2 if y < 31 else rd2)
            else:
                cv.put(x, y, rd1 if y < 34 else mp2)

    # Crisp 3/4 Top Facet Bevel Ridges & Glassy Resin Speculars
    cv.line(12, 11, 19, 6, cr6)
    cv.line(19, 6, 27, 6, yl5)
    cv.line(19, 6, 20, 12, rt6)
    cv.line(11, 12, 10, 22, or5)
    cv.plot_many([
        (14, 8, cr6), (15, 8, cr6), (15, 9, yl5),
        (35, 15, or4), (36, 16, or4),
    ])

    # Solidified golden resin teardrops oozing down onto basalt base
    for rx, ry, rlen in [(15, 35, 4), (28, 36, 4), (31, 35, 3)]:
        for k in range(rlen):
            cv.put(rx, ry + k, or4 if k == 0 else (or3 if k < rlen - 1 else rd2))
        cv.put(rx - 1, ry + rlen - 1, mp1)
        cv.put(rx, ry + rlen - 2, or5)

    # ------------------------------------------------------------------
    # 3) Trapped Prehistoric *Meganeura* Dragonfly Suspended in Amber Heart!
    #    4 Distinct Angled Gossamer Wings + Compound Eyes + Thorax + 7-Seg Tail
    # ------------------------------------------------------------------
    def paint_dragonfly_wing(x0: int, y0: int, x1: int, y1: int, spread_y: int) -> None:
        # Translucent pale-gold wing membrane + amber-brown leading costal vein
        cv.fill_poly([(x0, y0), (x1, y1), (x1, y1 + spread_y), (x0, y0 + 1)], yl5)
        cv.line(x0, y0, x1, y1, rd2)
        mx, my = (x0 + x1) // 2, (y0 + y1 + spread_y) // 2
        cv.put(mx, my, cr6)
        cv.put((x0 + mx) // 2, (y0 + my) // 2, rt6)

    # 4 clearly separated diagonal wings radiating from thorax (22, 18)
    paint_dragonfly_wing(21, 17, 12, 12, 2)   # Upper-Left Forewing (swept up-left)
    paint_dragonfly_wing(21, 19, 12, 22, 2)   # Lower-Left Hindwing (swept down-left)
    paint_dragonfly_wing(24, 17, 34, 11, 2)   # Upper-Right Forewing (swept up-right)
    paint_dragonfly_wing(24, 19, 34, 21, 2)   # Lower-Right Hindwing (swept down-right)

    # Dragonfly Compound-Eyed Head (x=20..22, y=14..16)
    cv.plot_many([
        (20, 14, mp0), (21, 14, dw1), (22, 14, mp0),
        (20, 15, dw0), (21, 15, rd2), (22, 15, dw0),
        (19, 14, cr6),  # tiny golden glint on compound eye!
    ])

    # Chitinous Thorax & Tucked Spiny Forelegs (x=21..24, y=16..19)
    cv.plot_many([
        (21, 16, dw0), (22, 16, mp1), (23, 16, mp2),
        (21, 17, mp0), (22, 17, dw0), (23, 17, dw1),
        (22, 18, dw0), (23, 18, mp0), (23, 19, dw0),
        (19, 16, rd2), (18, 17, rd2), (25, 16, rd2),
    ])

    # Slender Banded 7-Segment Prehistoric Dragonfly Abdomen + Cerci Claspers (x=23..30, y=20..29)
    abdomen_nodes = [(23, 20), (24, 21), (25, 22), (25, 23), (26, 24), (27, 25), (27, 26), (28, 27), (29, 28)]
    for idx, (ax, ay) in enumerate(abdomen_nodes):
        cv.put(ax, ay, dw0 if idx % 2 == 0 else mp1)
        cv.put(ax + 1, ay, rd2 if idx % 2 == 0 else or2)
    cv.plot_many([(29, 29, mp1), (30, 28, mp1)])

    # Suspended golden prehistoric air bubbles & tiny trapped pollen flecks!
    for bx, by in [(15, 27), (18, 10), (32, 26), (20, 29), (30, 16)]:
        cv.put(bx, by, cr6)
        cv.put(bx + 1, by + 1, or2)
    cv.plot_many([
        (13, 18, yl5), (14, 26, rt6),
        (33, 18, rt5), (26, 10, cr6),
        (17, 31, or5), (24, 32, rt6),
    ])

    return cv


# ==============================================================================
# Sprite 5: pr-f18-prop-lava-fumarole-vent.png (4x4 = 64x64px, prop)
# Cracked Volcanic Basalt Cone Fumarole, Molten Magma Fissures & Sulfur Crystals
# ==============================================================================


def build_lava_fumarole_vent(pal: PaletteBank) -> PixelCanvas:
    """Author 64x64 3/4 Cracked Volcanic Basalt Cone Fumarole with Magma & Sulfur Rim."""
    cv = PixelCanvas(64, 64, pal)

    ik0 = pal.c("ink", 0)
    ku0, ku1, ku2, ku3, ku4 = [pal.c("kuro", i) for i in range(5)]
    ap0, ap1, ap3 = pal.c("asphalt", 0), pal.c("asphalt", 1), pal.c("asphalt", 3)
    pv1 = pal.c("pavement", 1)
    dw0 = pal.c("darkwood", 0)
    mp0, mp1, mp2 = pal.c("maple", 0), pal.c("maple", 1), pal.c("maple", 2)
    rd1, rd2, rd3, rd4 = [pal.c("red", i) for i in range(1, 5)]
    or2, or3, or4, or5 = [pal.c("orange", i) for i in range(2, 6)]
    rt5, rt6 = pal.c("rooftile", 5), pal.c("rooftile", 6)
    yl3, yl4, yl5 = pal.c("yellow", 3), pal.c("yellow", 4), pal.c("yellow", 5)
    cr6 = pal.c("cream", 6)

    # ------------------------------------------------------------------
    # 1) Smooth Grounded Contact Shadow & Rugged 3/4 Truncated Basalt Cone
    # ------------------------------------------------------------------
    cv.disc(32.0, 55.0, 27.2, 4.5, ik0)
    cv.disc(32.0, 55.6, 25.8, 3.6, ku0)

    for y in range(6, 60):
        u = max(0.0, min(1.0, (y - 14.0) / 37.0))
        cx_row = 31.5 + 0.5 * u
        rx_row = 16.5 + 11.2 * (u ** 0.88)
        for x in range(3, 61):
            ang_top = math.atan2((y - 15.5) / 7.2, (x - 31.5) / 16.8)
            crag = 1.4 * math.sin(5.0 * ang_top + 0.8) + 0.9 * math.cos(3.0 * ang_top - 0.5)
            if y < 15:
                ed = math.hypot((x - 31.5) / (17.2 + crag * 0.5), (y - 15.5) / (7.6 + crag * 0.25))
                if ed > 1.0:
                    continue
            else:
                foot_wob = 2.0 * math.sin(x * 0.26 + y * 0.09) + 1.1 * math.cos(x * 0.48 - y * 0.14)
                dx_abs = abs(x - cx_row)
                y_bot = 50.2 + 8.6 * math.sqrt(max(0.0, 1.0 - (dx_abs / (rx_row + 1.5)) ** 2)) + foot_wob * 0.40
                if dx_abs > rx_row + foot_wob * 0.52 or y > y_bot:
                    continue

            cl = h2d(x // 2, y // 2, 167)
            nx = (x - cx_row) / max(1.0, rx_row)
            ridge = ((y + int(2.5 * math.sin(x * 0.32))) % 7) == 0

            if nx < -0.86 or nx > 0.86:
                cv.put(x, y, ku0 if nx > 0 else ap0)
            elif ridge and 18 <= y <= 52:
                cv.put(x, y, ku4 if nx < 0.15 else (ku3 if nx < 0.55 else ku1))
            elif nx < -0.32:
                cv.put(x, y, ku4 if cl > 145 else (ku3 if cl > 65 else ap3))
            elif nx < 0.25:
                cv.put(x, y, ku2 if cl > 105 else pv1)
            elif nx < 0.62:
                cv.put(x, y, ku1 if cl > 95 else ap1)
            else:
                cv.put(x, y, ku0 if cl < 140 else ap0)

    # Crisp dark basalt outline around cone
    for y in range(6, 60):
        for x in range(3, 61):
            if not cv.is_opaque(x, y) or cv.get(x, y) == ik0:
                continue
            if any(
                (not cv.is_opaque(x + ox, y + oy)) or cv.get(x + ox, y + oy) == ik0
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            ):
                cv.put(x, y, ku0 if (x > 34 or y > 51) else ap0)

    # ------------------------------------------------------------------
    # 2) Sunken 3/4 Elliptical Caldera Mouth & Churning Molten Magma Throat
    # ------------------------------------------------------------------
    mcx, mcy = 31.5, 15.5
    for y in range(9, 23):
        for x in range(16, 47):
            dx = (x - mcx) / 13.8
            dy = (y - mcy) / 5.4
            r = math.hypot(dx, dy)
            if r > 1.0:
                continue
            if r > 0.84:
                cv.put(x, y, mp0 if y < 15 else mp2)
            elif y <= 12 and r > 0.58:
                cv.put(x, y, rd2 if (x + y) % 2 == 0 else or2)
            else:
                crust_a = math.hypot(x - 26.0, (y - 16.0) * 1.6) < 2.2
                crust_b = math.hypot(x - 37.5, (y - 15.0) * 1.6) < 1.9
                if crust_a or crust_b:
                    cv.put(x, y, mp0 if (x + y) % 2 == 0 else rd1)
                elif r < 0.34:
                    cv.put(x, y, cr6 if (x + y) % 3 == 0 else rt6)
                elif r < 0.58:
                    cv.put(x, y, or5 if (x + y) % 2 == 0 else rt5)
                elif r < 0.74:
                    cv.put(x, y, or4 if (x + y) % 2 == 0 else rd4)
                else:
                    cv.put(x, y, rd3)

    cv.plot_many([
        (31, 15, cr6), (32, 15, cr6), (31, 16, rt6), (32, 16, yl5),
        (29, 14, or5), (34, 17, or5),
    ])

    # Secondary parasitic side ventlet glowing on left basalt shoulder (x=13..19, y=28..32)
    cv.disc(16.0, 30.0, 3.2, 1.8, mp0)
    cv.disc(16.0, 30.0, 2.2, 1.1, rd3)
    cv.row_span(15, 30, [or5, rt6, or4])

    # ------------------------------------------------------------------
    # 3) Branching Incandescent Magma Fissures & Lower Lava Lobe Pool
    # ------------------------------------------------------------------
    def carve_magma_fissure(pts: Sequence[tuple[int, int]], *, wide: bool = False) -> None:
        for idx in range(len(pts) - 1):
            x0, y0 = pts[idx]
            x1, y1 = pts[idx + 1]
            steps = max(abs(x1 - x0), abs(y1 - y0), 1)
            for s in range(steps + 1):
                px = int(round(x0 + (x1 - x0) * s / steps))
                py = int(round(y0 + (y1 - y0) * s / steps))
                for ox, oy in ((-2, 0), (2, 0), (0, -1), (0, 1)):
                    if cv.is_opaque(px + ox, py + oy) and cv.get(px + ox, py + oy) != ik0:
                        cv.put(px + ox, py + oy, mp1)
                for ox in (-1, 0, 1):
                    cv.put(px + ox, py, rd3)
        for idx in range(len(pts) - 1):
            x0, y0 = pts[idx]
            x1, y1 = pts[idx + 1]
            steps = max(abs(x1 - x0), abs(y1 - y0), 1)
            for s in range(steps + 1):
                px = int(round(x0 + (x1 - x0) * s / steps))
                py = int(round(y0 + (y1 - y0) * s / steps))
                cv.put(px, py, rt6 if (wide and s % 3 == 0) else or5)
                if wide:
                    cv.put(px + 1, py, or4)
                elif s % 2 == 0:
                    cv.put(px - 1, py, or3)

    carve_magma_fissure([(31, 21), (30, 26), (32, 32), (30, 38), (33, 44), (32, 51)], wide=True)
    carve_magma_fissure([(30, 28), (24, 32), (20, 38), (16, 44), (15, 49)], wide=False)
    carve_magma_fissure([(20, 38), (23, 44), (22, 50)], wide=False)
    carve_magma_fissure([(39, 20), (43, 26), (46, 33), (49, 41), (48, 48)], wide=False)
    carve_magma_fissure([(46, 33), (41, 39), (42, 46)], wide=False)

    # Glowing Molten Lava Lobe Pooling at Front Foot (x=25..39, y=50..56)
    cv.disc(32.5, 53.2, 7.2, 3.1, mp1)
    cv.disc(32.5, 53.2, 5.8, 2.4, rd3)
    cv.disc(32.5, 53.0, 4.3, 1.7, or4)
    cv.disc(32.5, 52.8, 2.6, 1.0, rt6)
    cv.put(32, 53, cr6)
    cv.row_span(29, 54, [mp0, dw0, mp1])
    cv.row_span(35, 53, [mp1, dw0])

    # ------------------------------------------------------------------
    # 4) Vivid Crystalline Golden-Yellow Sulfur Rim Needles & Ember Sparks!
    # ------------------------------------------------------------------
    sulfur_clusters = [
        (16, 15, [2, 4, 3, 2]),
        (22, 10, [2, 3, 2]),
        (40, 10, [2, 4, 3]),
        (45, 16, [3, 5, 3, 2]),
        (23, 21, [2, 4, 3, 2]),
        (38, 21, [2, 3, 2]),
        (13, 48, [2, 3, 2]),
        (49, 47, [2, 3, 2]),
    ]
    for sx0, sy0, heights in sulfur_clusters:
        for dx, nh in enumerate(heights):
            px = sx0 + dx
            for dy in range(nh):
                py = sy0 - dy
                if dy == nh - 1:
                    col = cr6 if dx == 1 else rt6
                elif dy >= 1:
                    col = rt6 if dx <= len(heights) // 2 else or5
                else:
                    col = rt5 if dx == 0 else yl3
                cv.put(px, py, col)
        cv.hline(sx0, sx0 + len(heights) - 1, sy0 + 1, or3)

    cv.plot_many([
        (27, 6, or5), (28, 6, rd3),
        (35, 4, rt6), (35, 5, or4),
        (31, 3, or4), (41, 6, rd4),
    ])

    # Cooled pahoehoe basalt rope-lava ledges & scattered volcanic scoria clasts at base
    for lx, ly in [(10, 53), (18, 56), (45, 55), (53, 52)]:
        cv.row_span(lx, ly, [ku3, ku4, ku2, ku0])
        cv.row_span(lx + 1, ly + 1, [ku1, ku0])

    # Warm sulfurous mineral staining along upper-left & lower-right fumarole cracks
    cv.plot_many([
        (15, 29, yl4), (16, 28, rt6), (17, 28, yl3),
        (21, 51, yl4), (22, 51, rt5), (42, 47, yl4), (43, 47, rt5),
        (25, 36, ku4), (26, 36, ku3), (37, 36, ku3), (38, 36, ku2),
        (11, 42, ku4), (12, 42, ku3), (51, 41, ku2), (52, 41, ku1),
        # Fine glowing ember glints inside lower cooling scoria fissures
        (18, 46, or4), (26, 48, rd3), (38, 49, rd3), (45, 44, or4),
        (20, 26, ku4), (21, 26, ku3), (41, 27, ku2),
    ])

    return cv


# ==============================================================================
# Sprite 6: pr-f18-prop-dino-nest-eggs.png (3x3 = 48x48px, prop)
# Raised Mud-and-Fern Dinosaur Nest Cradling 4 Speckled Eggs (One Cracked!)
# ==============================================================================


def build_dino_nest_eggs(pal: PaletteBank) -> PixelCanvas:
    """Author 48x48 3/4 Raised Mud-and-Fern Dinosaur Nest with 4 Large Speckled Eggs."""
    cv = PixelCanvas(48, 48, pal)

    ik0 = pal.c("ink", 0)
    dw0, dw1 = pal.c("darkwood", 0), pal.c("darkwood", 1)
    so0 = pal.c("soil", 0)
    ch1, ch2, ch3, ch4, ch5, ch6 = [pal.c("cha", i) for i in range(1, 7)]
    ak2, ak3, ak4, ak5 = [pal.c("aka", i) for i in range(2, 6)]
    wd2, wd3, wd4, wd5 = [pal.c("wood", i) for i in range(2, 6)]
    st0, st1, st3, st4 = pal.c("straw", 0), pal.c("straw", 1), pal.c("straw", 3), pal.c("straw", 4)
    cr1, cr3, cr4, cr5, cr6 = pal.c("cream", 1), pal.c("cream", 3), pal.c("cream", 4), pal.c("cream", 5), pal.c("cream", 6)
    yl2, yl4, yl5 = pal.c("yellow", 2), pal.c("yellow", 4), pal.c("yellow", 5)
    fl0, fl1, fl2, fl3, fl4 = [pal.c("foliage", i) for i in range(5)]
    gr2, gr3, gr4, gr5 = [pal.c("green", i) for i in range(2, 6)]
    md2, md4, md5, md6, md7 = pal.c("midori", 2), pal.c("midori", 4), pal.c("midori", 5), pal.c("midori", 6), pal.c("midori", 7)
    ms1, ms3, ms4 = pal.c("moss", 1), pal.c("moss", 3), pal.c("moss", 4)
    tl2, tl4, tl5 = pal.c("teal", 2), pal.c("teal", 4), pal.c("teal", 5)
    or5 = pal.c("orange", 5)

    # ------------------------------------------------------------------
    # 1) Grounded Contact Shadow & Radiating Basal Jungle Fern Fronds
    # ------------------------------------------------------------------
    cv.disc(24.0, 39.2, 20.2, 5.4, ik0)
    cv.disc(24.5, 39.8, 18.8, 4.4, so0)

    outer_ferns = [
        (11, 17, -152, 8, -0.18, True),
        (36, 17, -28,  8,  0.18, True),
        (8,  26, -174, 7, -0.15, True),
        (39, 26, -6,   7,  0.15, False),
        (10, 34, 152,  7,  0.18, True),
        (38, 34, 28,   7, -0.18, False),
        (16, 13, -125, 5, -0.10, True),
        (31, 13, -55,  5,  0.10, True),
    ]
    for fx, fy, fang, flen, fbend, fbr in outer_ferns:
        paint_fern_frond(cv, pal, fx, fy, fang, flen, bend=fbend, bright=fbr)

    # ------------------------------------------------------------------
    # 2) Raised 3/4 Tamped Mud Mound & Recessed Mossy-Fern Inner Bowl
    #    Outer mound centered (24, 28.5), recessed bowl centered HIGHER (24, 22.5)
    #    so the thick 3/4 front mud-and-twig wall (y=29..41) is 100% solid earth!
    # ------------------------------------------------------------------
    for y in range(13, 43):
        for x in range(5, 43):
            dx_out = (x - 24.0) / 18.5
            dy_out = (y - 28.5) / 13.8
            wob = 0.04 * math.sin(x * 0.55 + y * 0.35)
            r2_out = dx_out * dx_out + dy_out * dy_out + wob
            if r2_out > 1.0:
                continue

            # Elliptical inner nest hollow positioned in upper 3/4 plane (y=15..29)
            dx_in = (x - 23.8) / 12.8
            dy_in = (y - 22.2) / 7.2
            r2_in = dx_in * dx_in + dy_in * dy_in
            cl = h2d(x // 2, y // 2, 211)

            if r2_out > 0.88:
                cv.put(x, y, so0 if dy_out > 0.2 else ch1)
            elif r2_in <= 0.92:
                # Deep shadowed mossy-fern nest bowl cradling the 4 eggs!
                if dy_in < -0.15:
                    cv.put(x, y, fl0 if (x + y) % 2 == 0 else dw0)
                else:
                    cv.put(x, y, fl1 if cl > 105 else ms1)
            elif r2_in <= 1.24:
                # Raised 3/4 mud rim lip encircling the bowl!
                cv.put(x, y, ch6 if (dx_out < 0.15 and dy_out < 0.15 and cl > 110) else (ch5 if dx_out < 0.35 else ch4))
            else:
                # Thick sculpted 3/4 front & side tamped red-ochre mud wall (y=29..41)!
                if dx_out < -0.25 and dy_out < 0.45:
                    cv.put(x, y, ch5 if cl > 135 else ak4)
                elif dx_out < 0.25:
                    cv.put(x, y, ak4 if (cl > 155 and y < 36) else (ch4 if cl > 95 else ak3))
                else:
                    cv.put(x, y, ch2 if cl > 90 else ak2)

    # Interwoven twigs, dry reeds & warm straw fibers across the raised front mud wall
    twig_arcs = [
        (9, 27, 16, 31, st4), (15, 31, 24, 33, wd5), (23, 33, 32, 31, st3),
        (31, 31, 38, 27, wd4), (11, 34, 19, 37, wd4), (19, 37, 29, 37, st4),
        (28, 36, 36, 33, wd3), (15, 39, 25, 40, wd2), (24, 39, 32, 38, st3),
    ]
    for x0, y0, x1, y1, tcol in twig_arcs:
        cv.line(x0, y0, x1, y1, tcol)
        cv.put((x0 + x1) // 2, (y0 + y1) // 2 + 1, ch1)

    # Lush green fern & moss lining tucked inside the rim around the eggs
    for ix, iy in [(11, 22), (12, 24), (35, 22), (35, 24), (16, 15), (23, 14), (30, 15), (15, 28), (31, 28)]:
        cv.row_span(ix, iy, [gr4, ms4, fl3])

    # ------------------------------------------------------------------
    # 3) 4 Large Speckled Ivory & Jade Dinosaur Eggs (Front-Right Cracked!)
    # ------------------------------------------------------------------
    def paint_dino_egg(
        ecx: float,
        ecy: float,
        erx: float,
        ery: float,
        palette_seq: Sequence[RGBA],
        speckle_cols: Sequence[RGBA],
        speckles: Sequence[tuple[int, int]],
    ) -> None:
        c_out, c_deep, c_mid, c_lit, c_hi, c_spec = palette_seq
        for py in range(int(ecy - ery - 2), int(ecy + ery + 2)):
            yn = (py - ecy) / ery
            if abs(yn) > 1.0:
                continue
            taper = 1.0 + 0.20 * yn
            for px in range(int(ecx - erx - 2), int(ecx + erx + 2)):
                xn = (px - ecx) / max(1.0, erx * taper)
                r = math.hypot(xn, yn)
                if r > 1.0:
                    continue
                if r > 0.84:
                    cv.put(px, py, c_out if (yn > 0.35 or xn > 0.35) else c_deep)
                else:
                    ld = math.hypot(xn + 0.38, yn + 0.42)
                    if ld < 0.26:
                        cv.put(px, py, c_spec)
                    elif ld < 0.56:
                        cv.put(px, py, c_hi)
                    elif ld < 0.92:
                        cv.put(px, py, c_lit)
                    elif ld < 1.24:
                        cv.put(px, py, c_mid)
                    else:
                        cv.put(px, py, c_deep)
        for idx, (sx, sy) in enumerate(speckles):
            cv.put(sx, sy, speckle_cols[idx % len(speckle_cols)])

    # Egg #1 (Back-Left): Speckled Warm Ivory Egg
    paint_dino_egg(
        18.2, 17.5, 4.5, 5.8,
        (st0, cr1, cr3, cr4, cr5, cr6),
        (ak3, ch4, ak5),
        [(16, 15), (17, 15), (20, 16), (15, 19), (19, 19), (20, 20)],
    )
    # Egg #2 (Back-Right): Speckled Pale Celadon-Jade Egg
    paint_dino_egg(
        28.2, 17.5, 4.5, 5.8,
        (fl0, md2, md4, md5, md6, md7),
        (fl2, tl2, fl3),
        [(26, 14), (29, 15), (30, 16), (26, 18), (25, 19), (29, 20)],
    )
    cv.hline(16, 30, 22, fl0)

    # Egg #3 (Front-Left): Plump Turquoise-Jade Speckled Egg
    paint_dino_egg(
        17.2, 23.8, 4.7, 5.8,
        (fl0, ms1, ms3, tl4, tl5, md7),
        (fl1, fl2, gr2),
        [(15, 21), (18, 22), (14, 24), (15, 25), (19, 25), (17, 27), (20, 24)],
    )
    # Egg #4 (Front-Right): Large Speckled Ivory-Gold Egg — CRACKED OPEN!
    paint_dino_egg(
        28.5, 23.8, 4.9, 5.9,
        (st0, yl2, cr3, yl4, cr5, cr6),
        (ak3, ch4, ak4),
        [(26, 25), (25, 26), (29, 27), (31, 26), (32, 24), (27, 28)],
    )

    # Jagged Cracked Crown Breach on Egg #4 + Curious Peeking Baby Dino Eye!
    cv.fill_poly([(25, 21), (27, 18), (31, 19), (32, 22), (30, 23), (26, 23)], dw0)
    cv.plot_many([
        (27, 21, fl4), (28, 20, gr4), (29, 20, gr5), (30, 21, fl3),
        (27, 22, fl3), (28, 21, fl4), (29, 21, or5), (29, 22, dw1), (28, 20, cr6),
        # Crisp white broken eggshell teeth
        (25, 22, cr6), (26, 23, cr6), (27, 22, cr5), (28, 23, cr6),
        (29, 23, cr5), (30, 22, cr6), (31, 23, cr6), (32, 22, cr5),
        (26, 18, cr6), (27, 18, cr6), (28, 18, yl5), (30, 18, cr6), (31, 19, cr5),
        # Spiderweb hairline crack down front of egg
        (28, 24, st0), (28, 25, st1), (27, 26, st1), (30, 24, st0),
    ])

    # Re-lap front mud & fern rim tips slightly over bottom of front eggs (y=29..31) for 3/4 nesting!
    cv.row_span(15, 29, [gr4, gr5, fl3, ch5, ch6, st4, ch5, gr4, fl3, ch5, ch4, st3])
    cv.row_span(16, 30, [ch5, ch6, ch5, ch5, st4, ch5, ch4, ch5, ch4, ch4])

    # Fallen Speckled Eggshell Shard on Front-Right Mud Slope (x=34..39, y=35..39)
    cv.fill_poly([(34, 37), (37, 35), (39, 38), (36, 39)], cr5)
    cv.plot_many([
        (35, 36, cr6), (36, 36, cr6), (37, 37, ak3),
        (35, 39, so0), (36, 40, so0), (38, 39, so0),
    ])

    # Second tiny chipped ivory eggshell flake & warm red-ochre pebbles around mud base
    cv.plot_many([
        (11, 38, cr5), (12, 38, cr6), (12, 39, so0),
        (18, 41, ak5), (19, 41, ch5), (19, 42, so0),
        (29, 41, ch5), (30, 41, ak4), (30, 42, so0),
        (8, 31, ch6), (9, 31, ch5), (39, 31, ch3),
    ])

    # Delicate emerald fern-tip highlights framing the lower nest hollow
    cv.plot_many([
        (22, 27, gr5), (23, 27, gr4), (24, 28, fl3),
        (13, 26, gr5), (14, 27, gr4), (33, 26, gr4),
    ])

    return cv


# ==============================================================================
# Verification, Staging in TemporaryDirectory & Final Export
# ==============================================================================


SPRITE_BUILDERS = [
    ("pr-f18-str-trex-ribcage-arch.png", (112, 80), build_trex_ribcage_arch),
    ("pr-f18-prop-mammoth-skeleton-tar.png", (80, 64), build_mammoth_skeleton_tar),
    ("pr-f18-prop-ammonite-fossil-slab.png", (48, 48), build_ammonite_fossil_slab),
    ("pr-f18-prop-amber-outcrop-insect.png", (48, 48), build_amber_outcrop_insect),
    ("pr-f18-prop-lava-fumarole-vent.png", (64, 64), build_lava_fumarole_vent),
    ("pr-f18-prop-dino-nest-eggs.png", (48, 48), build_dino_nest_eggs),
]


def verify_png_strict(png_path: Path, pal: PaletteBank, expected_size: tuple[int, int]) -> dict[str, int]:
    """Verify exact pixel dimensions, pv=0, av=0, and #000000=0 against prehistoric.json."""
    with Image.open(png_path) as im:
        rgba = im.convert("RGBA")
        if rgba.size != expected_size:
            raise AssertionError(f"{png_path.name}: size {rgba.size} != {expected_size}")
        pv = 0
        av = 0
        black = 0
        opaque = 0
        raw_bytes = rgba.tobytes()
        for i in range(0, len(raw_bytes), 4):
            r, g, b, a = raw_bytes[i], raw_bytes[i + 1], raw_bytes[i + 2], raw_bytes[i + 3]
            if a not in (0, 255):
                av += 1
            if a == 255:
                opaque += 1
                if (r, g, b) == (0, 0, 0):
                    black += 1
                if (r, g, b) not in pal.allowed_rgb:
                    pv += 1
        if pv != 0 or av != 0 or black != 0:
            raise AssertionError(
                f"{png_path.name} FAILED gate: pv={pv}, av={av}, pure_black={black}"
            )
        return {"opaque": opaque, "pv": pv, "av": av, "black": black}


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate F20 Prehistoric Skeletons, Fossils & Volcanic Vents.")
    parser.add_argument("--out-dir", type=Path, default=PIECES_DIR, help="Destination 1x pieces directory")
    parser.add_argument("--x4-dir", type=Path, default=None, help="Optional 4x NEAREST preview directory")
    args = parser.parse_args()

    pal = PaletteBank(PALETTE_PATH)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    if args.x4_dir is not None:
        args.x4_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_f20_prehistoric_") as tmp:
        stage_dir = Path(tmp)
        print(f"Staging 6 F20 Prehistoric sprites in {stage_dir} ...")
        for fname, exp_dims, builder_fn in SPRITE_BUILDERS:
            canvas = builder_fn(pal)
            staged_png = stage_dir / fname
            img = canvas.to_image()
            img.save(staged_png, format="PNG")

            stats = verify_png_strict(staged_png, pal, exp_dims)
            dest_png = args.out_dir / fname
            shutil.copy2(staged_png, dest_png)

            if args.x4_dir is not None:
                im4 = img.resize((exp_dims[0] * 4, exp_dims[1] * 4), resample=Image.Resampling.NEAREST)
                im4.save(args.x4_dir / fname, format="PNG")

            print(
                f"  [PASS] {fname:42s} {exp_dims[0]:3d}x{exp_dims[1]:<3d} "
                f"opaque={stats['opaque']:4d} pv={stats['pv']} av={stats['av']} #000000={stats['black']}"
            )


if __name__ == "__main__":
    main()
