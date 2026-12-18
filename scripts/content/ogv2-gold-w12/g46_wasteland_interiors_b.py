#!/usr/bin/env python3
"""
object-gen-v2 Gold Standard Worker G46 — Wasteland-Ruins Bunker Interiors B
Produces ONLY these 4 strict 3/4 top-down pixel-art sprites locked to wasteland-ruins.json:
  1. wl-w12-in-decon-shower.png    (48x48, 3x3) — Radiation Decontamination Walk-Through Booth
  2. wl-w12-in-ham-radio-desk.png  (64x32, 4x2) — Survivor Ham Radio Communications Console
  3. wl-w12-in-bunk-bed-iron.png   (48x48, 3x3) — Military Bunker Double Iron Bunk Bed
  4. wl-w12-in-ration-shelf.png    (48x48, 3x3) — Slotted-Angle Emergency Ration Storage Rack

Anchored to references/mc-c-campus-aid-counter.png & references/mc-c-campus-scoreboard.png:
  - Unmistakable 3/4 top-down geometry (32-42% visible horizontal top planes)
  - Material-colored [0] soft contours (zero #000000 pure-black rectangular boxes)
  - Strict binary alpha (0 or 255, av=0) & exact RGB lock to wasteland-ruins.json (pv=0)
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from PIL import Image


RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(hex_code: str) -> RGBA:
    s = hex_code.strip().lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


def load_fable_ramps(palette_path: Path) -> dict[str, list[RGBA]]:
    raw = json.loads(palette_path.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, colors in raw["ramps"].items():
        ramps[name] = [hex_to_rgba(c) for c in colors]
    # Semantic aliases mapped strictly to existing wasteland-ruins.json ramps
    ramps["slate"] = ramps["asphalt"]
    ramps["tan"] = ramps["straw"]
    return ramps


class PixelCanvas:
    """Integer-coordinate RGBA pixel buffer locked strictly to palette ramp tuples."""

    def __init__(self, width: int, height: int, ramps: dict[str, list[RGBA]]) -> None:
        self.w = width
        self.h = height
        self.R = ramps
        self.allowed_rgb: set[tuple[int, int, int]] = {
            (col[0], col[1], col[2])
            for cols in ramps.values()
            for col in cols
        }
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

    def pset_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if self.in_bounds(x, y) and self.buf[y][x][3] == 0:
            self.buf[y][x] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if not (0 <= y < self.h):
            return
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        for x in range(max(0, xa), min(self.w - 1, xb) + 1):
            self.buf[y][x] = col

    def hline_dashed(
        self,
        x0: int,
        x1: int,
        y: int,
        col: RGBA,
        period: int = 2,
        duty: int = 1,
        phase: int = 0,
    ) -> None:
        if not (0 <= y < self.h):
            return
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        for x in range(max(0, xa), min(self.w - 1, xb) + 1):
            if ((x + phase) % period) < duty:
                self.buf[y][x] = col

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if not (0 <= x < self.w):
            return
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            self.buf[y][x] = col

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.pset(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            for x in range(max(0, xa), min(self.w - 1, xb) + 1):
                self.buf[y][x] = col

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        top_col: RGBA,
        left_col: RGBA,
        right_col: RGBA,
        bottom_col: RGBA,
        fill_col: RGBA | None = None,
    ) -> None:
        if fill_col is not None and (x1 - x0 >= 2) and (y1 - y0 >= 2):
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill_col)
        self.hline(x0, x1, y0, top_col)
        self.hline(x0, x1, y1, bottom_col)
        self.vline(x0, y0 + 1, y1 - 1, left_col)
        self.vline(x1, y0 + 1, y1 - 1, right_col)

    def trapezoid_h(
        self,
        y0: int,
        y1: int,
        x0_top: int,
        x1_top: int,
        x0_bot: int,
        x1_bot: int,
        col: RGBA,
    ) -> None:
        span = max(1, y1 - y0)
        for y in range(y0, y1 + 1):
            t = (y - y0) / span
            xl = int(round(x0_top + (x0_bot - x0_top) * t))
            xr = int(round(x1_top + (x1_bot - x1_top) * t))
            self.hline(xl, xr, y, col)

    def validate_strict(self) -> None:
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.buf[y][x]
                if a not in (0, 255):
                    raise ValueError(f"Alpha violation at ({x},{y}): alpha={a}")
                if a == 255:
                    if (r, g, b) == (0, 0, 0):
                        raise ValueError(f"Pure black violation at ({x},{y})")
                    if (r, g, b) not in self.allowed_rgb:
                        raise ValueError(f"Palette violation at ({x},{y}): {(r, g, b)}")

    def to_image(self) -> Image.Image:
        self.validate_strict()
        img = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.buf for px in row]
        img.putdata(flat)
        return img

    def save(self, path: Path, also_x4: bool = False) -> None:
        img = self.to_image()
        path.parent.mkdir(parents=True, exist_ok=True)
        img.save(path, format="PNG")
        if also_x4:
            x4 = img.resize((self.w * 4, self.h * 4), resample=Image.Resampling.NEAREST)
            x4.save(path.with_name(f"{path.stem}-x4.png"), format="PNG")


# =============================================================================
# SPRITE 1: wl-w12-in-decon-shower.png (48x48, 3x3 tiles)
# Industrial Radiation Decontamination Walk-Through Arch Booth
# =============================================================================
def _draw_decon_floor_pan(cv: PixelCanvas) -> None:
    """Sculpt 3/4 grated steel drainage floor pan (y=33..46) with cyan runoff & curb."""
    c = cv.c

    # Soft grounded bottom-right contact shadow around floor pan & right pipe stand
    cv.hline(4, 42, 45, c("slate", 1))
    cv.hline(5, 44, 46, c("slate", 0))
    cv.hline(6, 40, 45, c("kuro", 0))
    cv.pset(3, 44, c("slate", 1))
    cv.pset(45, 44, c("slate", 1))

    # 3/4 Trapezoidal Drainage Sump Basin (rear y=33 x=8..36 -> front y=41 x=4..40)
    for y in range(33, 42):
        step = (y - 33) // 2
        xl = 8 - step
        xr = 36 + step
        # Material-colored steel[0] outer rim contour + steel[4..5] beveled side curbs
        cv.pset(xl, y, c("steel", 0))
        cv.pset(xl + 1, y, c("steel", 4) if y < 38 else c("steel", 5))
        cv.pset(xr - 1, y, c("steel", 2))
        cv.pset(xr, y, c("steel", 0))
        # Dark recessed drainage sump interior
        cv.hline(xl + 2, xr - 2, y, c("slate", 0) if (y % 2 == 0) else c("kuro", 1))

    # Rear steel curb threshold lip (y=33..34)
    cv.hline(8, 36, 33, c("steel", 0))
    cv.hline(9, 35, 34, c("steel", 3))
    cv.hline(11, 27, 34, c("steel", 4))

    # Galvanized steel bar grating inside floor pan (y=35..40)
    for gx in range(8, 37, 3):
        top_y = 35 if 10 <= gx <= 34 else 36
        bar_col = c("steel", 4) if gx < 24 else c("steel", 3)
        cv.vline(gx, top_y, 40, bar_col)
        if gx + 1 <= 36:
            cv.vline(gx + 1, top_y, 40, c("slate", 1))

    # Transverse grating tie-bars
    cv.hline_dashed(8, 36, 36, c("steel", 3), period=3, duty=2, phase=0)
    cv.hline_dashed(7, 37, 39, c("steel", 4), period=3, duty=2, phase=0)

    # Shimmering pale-cyan decon water runoff pooled across grating
    puddle_pts = [
        (13, 37, c("teal", 3)),
        (14, 37, c("glass", 5)),
        (15, 38, c("teal", 4)),
        (16, 38, c("glass", 6)),
        (17, 37, c("teal", 3)),
        (26, 38, c("teal", 4)),
        (27, 38, c("glass", 5)),
        (28, 37, c("teal", 3)),
        (29, 39, c("teal", 3)),
        (18, 39, c("teal", 4)),
        (25, 36, c("glass", 4)),
    ]
    for px, py, pcol in puddle_pts:
        cv.pset(px, py, pcol)

    # Central circular brass/chrome sump drain assembly (x=19..25, y=36..39)
    cv.rect(19, 36, 25, 39, c("steel", 1))
    cv.hline(20, 24, 36, c("yellow", 3))
    cv.hline(20, 24, 39, c("yellow", 1))
    cv.pset(19, 37, c("yellow", 3))
    cv.pset(19, 38, c("yellow", 2))
    cv.pset(25, 37, c("yellow", 2))
    cv.pset(25, 38, c("yellow", 1))
    cv.rect(20, 37, 24, 38, c("kuro", 0))
    cv.pset(21, 37, c("teal", 4))
    cv.pset(23, 38, c("teal", 3))
    cv.pset(22, 37, c("steel", 4))
    cv.pset(22, 38, c("steel", 3))

    # Front heavy beveled steel threshold riser (x=4..40, y=41..44) with hazard chevrons
    cv.hline(4, 40, 41, c("steel", 5))
    cv.hline(5, 24, 41, c("steel", 6))
    cv.pset(4, 41, c("steel", 0))
    cv.pset(40, 41, c("steel", 0))

    for y in (42, 43):
        cv.pset(4, y, c("steel", 0))
        cv.pset(40, y, c("steel", 0))
        for x in range(5, 40):
            stripe = ((x + y) // 3) % 2
            if stripe == 0:
                col = c("yellow", 4) if y == 42 else c("yellow", 3)
                if x > 30:
                    col = c("yellow", 3) if y == 42 else c("yellow", 2)
            else:
                col = c("kuro", 2) if y == 42 else c("kuro", 1)
            cv.pset(x, y, col)

    # Front sump drain cleanout cap in center of threshold
    cv.rect(20, 42, 24, 43, c("steel", 2))
    cv.hline(21, 23, 42, c("steel", 5))
    cv.pset(22, 43, c("teal", 3))

    # Soft steel[0]/kuro[0] bottom edge of pan
    cv.hline(4, 40, 44, c("kuro", 0))


def _draw_decon_chamber_walls_and_nozzles(cv: PixelCanvas) -> None:
    """Draw 3/4 rear portal arch, polycarbonate splash shields, columns, 6 nozzles & mist."""
    c = cv.c

    # 1. Rear Portal Columns (x=9..11 left, x=33..35 right, y=13..34) in cool interior shade
    for y in range(13, 35):
        band = ((y - 13) // 3) % 2
        if band == 0:
            l_cols = (c("yellow", 0), c("yellow", 3), c("yellow", 2))
            r_cols = (c("yellow", 2), c("yellow", 1), c("yellow", 0))
        else:
            l_cols = (c("kuro", 0), c("kuro", 3), c("kuro", 2))
            r_cols = (c("kuro", 2), c("kuro", 1), c("kuro", 0))
        for dx, col in enumerate(l_cols):
            cv.pset(9 + dx, y, col)
        for dx, col in enumerate(r_cols):
            cv.pset(33 + dx, y, col)

    # Rear walk-through chamber interior backdrop: parted vinyl decon curtains + dark wet recess
    for y in range(17, 34):
        # Left & right translucent blue-cyan PVC strip curtains
        for x in range(12, 18):
            strip_col = c("glass", 2) if (x % 2 == 0) else c("glass", 1)
            if y < 20:
                strip_col = c("glass", 0)
            cv.pset(x, y, strip_col)
        for x in range(27, 33):
            strip_col = c("glass", 2) if (x % 2 == 1) else c("glass", 1)
            if y < 20:
                strip_col = c("glass", 0)
            cv.pset(x, y, strip_col)
        # Center walk-through dark chamber depth so pale-cyan mist jets pop cleanly
        for x in range(18, 27):
            bg = c("kuro", 0) if y < 20 else (c("slate", 1) if (x in (18, 26)) else c("asphalt", 0))
            cv.pset(x, y, bg)

    # Vertical specular edges on parted PVC curtain strips
    cv.vline(15, 20, 32, c("glass", 3))
    cv.vline(17, 19, 33, c("teal", 2))
    cv.vline(27, 19, 33, c("teal", 2))
    cv.vline(29, 20, 32, c("glass", 3))

    # 2. 3/4 Side Polycarbonate Splash Panels connecting Rear Column -> Front Column
    for y in range(14, 40):
        # Left side glass wall between x=6..8, Right side glass wall between x=36..38
        cv.pset(8, y, c("glass", 3) if y < 35 else c("steel", 2))
        cv.pset(36, y, c("glass", 2) if y < 35 else c("steel", 1))
        if y >= 16:
            cv.pset(7, y, c("glass", 4) if (20 <= y <= 28) else c("glass", 2))
            cv.pset(37, y, c("glass", 3) if (22 <= y <= 30) else c("glass", 1))
    # Diagonal specular glints on side polycarbonate shields
    cv.line(7, 21, 8, 19, c("glass", 6))
    cv.line(7, 29, 8, 27, c("glass", 5))
    cv.line(36, 23, 37, 25, c("glass", 5))
    # Horizontal stainless frame transoms across side shields
    cv.hline(7, 9, 26, c("steel", 3))
    cv.hline(35, 37, 26, c("steel", 2))

    # 3. Front Heavy Hazard-Striped Tubular Steel Portal Columns (x=4..8 left, x=36..40 right)
    for y in range(14, 42):
        #Left pillar x=4..7, Right pillar x=37..40
        stripe_l = ((y + 1) // 4) % 2
        if stripe_l == 0:
            cols_l = [c("yellow", 0), c("yellow", 5), c("yellow", 4), c("yellow", 2)]
        else:
            cols_l = [c("kuro", 0), c("kuro", 4), c("kuro", 2), c("kuro", 1)]
        for dx, col in enumerate(cols_l):
            cv.pset(4 + dx, y, col)
        cv.pset(8, y, c("yellow", 0) if stripe_l == 0 else c("kuro", 0))

        stripe_r = ((y + 1) // 4) % 2
        if stripe_r == 0:
            cols_r = [c("yellow", 1), c("yellow", 4), c("yellow", 3), c("yellow", 1)]
        else:
            cols_r = [c("kuro", 1), c("kuro", 3), c("kuro", 2), c("kuro", 0)]
        cv.pset(36, y, c("yellow", 0) if stripe_r == 0 else c("kuro", 0))
        for dx, col in enumerate(cols_r):
            cv.pset(37 + dx, y, col)

    # Bolted steel column base gussets anchoring onto floor pan corners (y=39..41)
    cv.rect(4, 39, 8, 41, c("steel", 3))
    cv.hline(4, 8, 39, c("steel", 5))
    cv.pset(4, 39, c("steel", 0))
    cv.pset(4, 40, c("steel", 0))
    cv.pset(5, 40, c("steel", 6))
    cv.pset(7, 40, c("steel", 1))

    cv.rect(36, 39, 40, 41, c("steel", 2))
    cv.hline(36, 40, 39, c("steel", 4))
    cv.pset(40, 39, c("steel", 0))
    cv.pset(40, 40, c("steel", 0))
    cv.pset(37, 40, c("steel", 5))
    cv.pset(39, 40, c("steel", 1))

    # 4. Internal Vertical Stainless Nozzle Manifolds + 6 Brass/Chrome Misting Nozzles
    cv.vline(10, 18, 35, c("steel", 5))
    cv.vline(11, 18, 35, c("steel", 2))
    cv.vline(33, 18, 35, c("steel", 4))
    cv.vline(34, 18, 35, c("steel", 1))

    nozzle_rows = [21, 26, 31]
    for ny in nozzle_rows:
        # Left brass/chrome high-pressure nozzle (x=10..13)
        cv.hline(10, 12, ny - 1, c("yellow", 2))
        cv.pset(10, ny, c("yellow", 4))
        cv.pset(11, ny, c("yellow", 5))
        cv.pset(12, ny, c("steel", 6))
        cv.pset(13, ny, c("white", 6))
        cv.hline(10, 12, ny + 1, c("yellow", 0))

        # Right brass/chrome high-pressure nozzle (x=31..34)
        cv.hline(32, 34, ny - 1, c("yellow", 2))
        cv.pset(34, ny, c("yellow", 3))
        cv.pset(33, ny, c("yellow", 4))
        cv.pset(32, ny, c("steel", 6))
        cv.pset(31, ny, c("white", 6))
        cv.hline(32, 34, ny + 1, c("yellow", 0))

    # Overhead central brass/chrome deluge spray head under lintel (x=20..24, y=18..19)
    cv.hline(20, 24, 18, c("steel", 5))
    cv.hline(21, 23, 19, c("yellow", 4))
    cv.pset(22, 19, c("white", 6))

    # 5. Pale-Cyan Pressurized Mist Cones (teal / glass / white crisp atomized spray)
    for idx, ny in enumerate(nozzle_rows):
        # Left mist jet fanning inward & slightly down
        cv.pset(14, ny, c("white", 6))
        cv.pset(15, ny, c("glass", 6))
        cv.pset(15, ny + 1, c("teal", 5))
        cv.pset(16, ny, c("teal", 5))
        cv.pset(16, ny + 1, c("glass", 5))
        cv.pset(17, ny + 1, c("white", 5) if idx == 1 else c("glass", 6))
        cv.pset(18, ny + 1, c("teal", 4))
        cv.pset(18, ny + 2, c("glass", 4))
        cv.pset(19, ny + 2, c("teal", 3))
        if idx < 2:
            cv.pset(20, ny + 2, c("glass", 5))

        # Right mist jet fanning inward & slightly down
        cv.pset(30, ny, c("white", 6))
        cv.pset(29, ny, c("glass", 6))
        cv.pset(29, ny + 1, c("teal", 5))
        cv.pset(28, ny, c("teal", 5))
        cv.pset(28, ny + 1, c("glass", 5))
        cv.pset(27, ny + 1, c("white", 5) if idx == 0 else c("glass", 6))
        cv.pset(26, ny + 1, c("teal", 4))
        cv.pset(26, ny + 2, c("glass", 4))
        cv.pset(25, ny + 2, c("teal", 3))
        if idx >= 1:
            cv.pset(24, ny + 2, c("glass", 5))

    # Overhead central mist droplets descending through the chamber core
    overhead_mist = [
        (22, 20, c("white", 6)),
        (21, 21, c("glass", 6)),
        (23, 21, c("teal", 5)),
        (22, 22, c("glass", 5)),
        (20, 23, c("teal", 4)),
        (24, 23, c("teal", 4)),
        (22, 25, c("white", 5)),
        (21, 28, c("glass", 5)),
        (23, 30, c("teal", 4)),
        (22, 32, c("glass", 6)),
    ]
    for mx, my, mcol in overhead_mist:
        cv.pset(mx, my, mcol)


def _draw_decon_top_manifold_and_valve(cv: PixelCanvas) -> None:
    """Sculpt 3/4 top hazard manifold header, flashing red/amber beacon & pull-chain valve."""
    c = cv.c

    # 1. Unmistakable 3/4 Horizontal Top Manifold Deck (y=5..13, rear x=8..36 -> front x=4..40)
    for y in range(5, 14):
        step = (y - 5) // 2
        xl = 8 - step
        xr = 36 + step
        if y == 5:
            cv.hline(xl, xr, y, c("yellow", 0))
            continue

        cv.pset(xl, y, c("yellow", 0) if ((y // 2) % 2 == 0) else c("kuro", 0))
        cv.pset(xr, y, c("yellow", 0) if ((y // 2) % 2 == 0) else c("kuro", 0))

        for x in range(xl + 1, xr):
            # Perimeter diagonal hazard-stripe collar around top deck
            in_recess = (10 <= x <= 34) and (7 <= y <= 11)
            if not in_recess:
                stripe = ((x - y) // 3) % 2
                if stripe == 0:
                    col = c("yellow", 5) if y <= 7 else (c("yellow", 4) if x < 28 else c("yellow", 3))
                else:
                    col = c("kuro", 3) if y <= 7 else c("kuro", 2)
                cv.pset(x, y, col)
            else:
                # Recessed galvanized steel manifold well
                cv.pset(x, y, c("steel", 1) if y == 7 else c("steel", 2))

    # Recessed manifold well bevels & pressurized water header pipes (x=10..34, y=7..11)
    cv.hline(10, 34, 7, c("steel", 0))
    cv.hline(10, 34, 11, c("steel", 5))
    # Twin horizontal stainless supply pipes across top deck
    cv.hline(11, 33, 8, c("steel", 5))
    cv.hline(12, 26, 8, c("steel", 6))
    cv.hline(11, 33, 9, c("steel", 3))
    cv.hline(11, 33, 10, c("steel", 4))
    # Pipe flange collars & brass pressure gauge on left of top deck
    for fx in (12, 17, 27, 32):
        cv.vline(fx, 8, 10, c("steel", 6))
    cv.rect(13, 8, 15, 10, c("white", 6))
    cv.pset(13, 8, c("yellow", 3))
    cv.pset(15, 8, c("yellow", 3))
    cv.pset(14, 9, c("red", 4))
    # Warm strobe reflection glinting on top steel manifold pipes
    cv.pset(18, 8, c("orange", 4))
    cv.pset(26, 8, c("orange", 4))
    cv.pset(18, 9, c("yellow", 4))
    cv.pset(26, 9, c("yellow", 3))

    # 2. Front Header Fascia Lintel (x=4..40, y=14..17)
    cv.hline(4, 40, 13, c("yellow", 5))
    cv.pset(4, 13, c("yellow", 0))
    cv.pset(40, 13, c("yellow", 0))
    cv.box(4, 14, 40, 17, c("steel", 4), c("steel", 0), c("steel", 0), c("kuro", 0), c("steel", 2))
    cv.hline(5, 39, 14, c("steel", 5))

    # Central bolted yellow radiation warning placard & status lamps (x=13..31, y=14..17)
    cv.box(13, 14, 31, 17, c("kuro", 0), c("kuro", 0), c("kuro", 0), c("kuro", 0), c("yellow", 4))
    cv.hline(14, 30, 15, c("yellow", 5))
    # Micro radiation trefoil icon at center (x=21..23, y=15..16)
    cv.pset(21, 15, c("kuro", 0))
    cv.pset(23, 15, c("kuro", 0))
    cv.pset(22, 16, c("kuro", 0))
    # Left green READY LED & right red ACTIVE DECON LED
    cv.pset(15, 15, c("green", 5))
    cv.pset(15, 16, c("green", 3))
    cv.pset(29, 15, c("red", 5))
    cv.pset(29, 16, c("orange", 4))

    # 3. Flashing Amber/Red Decon Strobe Beacon (x=19..25, y=1..8)
    # Bolted gunmetal base collar on manifold deck
    cv.rect(19, 6, 25, 8, c("kuro", 2))
    cv.hline(19, 25, 6, c("steel", 4))
    cv.hline(19, 25, 8, c("kuro", 0))
    cv.pset(19, 7, c("kuro", 0))
    cv.pset(25, 7, c("kuro", 0))
    cv.pset(20, 7, c("steel", 5))
    cv.pset(24, 7, c("steel", 3))

    # Glowing ruby-amber ribbed Fresnel strobe dome (x=20..24, y=1..5)
    cv.hline(21, 23, 1, c("red", 1))
    cv.pset(20, 2, c("red", 1))
    cv.pset(24, 2, c("red", 0))
    cv.vline(19, 3, 5, c("red", 1))
    cv.vline(25, 3, 5, c("red", 0))
    cv.rect(20, 2, 24, 5, c("red", 4))
    cv.rect(20, 3, 23, 5, c("orange", 4))
    cv.rect(21, 3, 22, 4, c("yellow", 5))
    cv.pset(21, 3, c("white", 6))
    cv.pset(23, 2, c("orange", 5))
    cv.hline(20, 24, 5, c("red", 3))
    cv.pset(22, 5, c("orange", 4))

    # 4. Side Yellow Pull-Chain Emergency Deluge Valve Assembly (x=40..46, y=14..44)
    # Galvanized vertical standpipe along right exterior
    cv.vline(41, 16, 17, c("steel", 4))
    cv.vline(41, 38, 39, c("steel", 4))
    cv.vline(42, 15, 43, c("steel", 5))
    cv.vline(43, 15, 43, c("steel", 3))
    cv.vline(44, 15, 43, c("steel", 0))
    cv.pset(42, 14, c("steel", 0))
    cv.pset(43, 14, c("steel", 0))
    cv.hline(42, 44, 44, c("kuro", 0))

    # Red cast-iron handwheel shutoff valve (x=41..45, y=29..33)
    cv.hline(42, 44, 29, c("red", 1))
    cv.hline(42, 44, 33, c("red", 0))
    cv.vline(41, 30, 32, c("red", 1))
    cv.vline(45, 30, 32, c("red", 0))
    cv.rect(42, 30, 44, 32, c("red", 4))
    cv.pset(42, 30, c("red", 5))
    cv.pset(44, 32, c("red", 2))
    cv.pset(43, 31, c("yellow", 5))

    # Overhead spring-loaded yellow deluge valve arm + hanging pull-chain & triangle handle
    cv.hline(41, 46, 15, c("yellow", 0))
    cv.hline(41, 46, 16, c("yellow", 5))
    cv.hline(42, 46, 17, c("yellow", 2))
    cv.pset(46, 16, c("yellow", 4))
    # Hanging brass/yellow chain links (x=45, y=18..23)
    for cy in range(18, 24):
        cv.pset(45, cy, c("yellow", 5) if (cy % 2 == 0) else c("yellow", 2))
    # Triangular yellow emergency grab ring (x=44..46, y=24..26)
    cv.pset(45, 24, c("yellow", 5))
    cv.pset(44, 24, c("yellow", 0))
    cv.pset(46, 24, c("yellow", 0))
    cv.hline(44, 46, 25, c("yellow", 4))
    cv.pset(43, 25, c("yellow", 0))
    cv.pset(47, 25, c("yellow", 0))
    cv.hline(43, 47, 26, c("yellow", 0))
    cv.hline(44, 46, 26, c("yellow", 3))


def build_decon_shower(ramps: dict[str, list[RGBA]]) -> PixelCanvas:
    cv = PixelCanvas(48, 48, ramps)
    _draw_decon_floor_pan(cv)
    _draw_decon_chamber_walls_and_nozzles(cv)
    _draw_decon_top_manifold_and_valve(cv)
    return cv


# =============================================================================
# SPRITE 2: wl-w12-in-ham-radio-desk.png (64x32, 4x2 tiles)
# Survivor Communications Desk with Green CRT, VU Tuner, CB Mic, Headphones & Map
# =============================================================================
def _draw_radio_desk_structure(cv: PixelCanvas) -> None:
    """Sculpt 3/4 steel-and-plank desk top (y=10..21), apron, legs & under-desk battery."""
    c = cv.c

    # Per-element grounded contact shadows (avoiding solid black full-width slabs)
    cv.hline(3, 24, 30, c("slate", 1))
    cv.hline(4, 22, 31, c("slate", 0))
    cv.hline(41, 61, 30, c("slate", 1))
    cv.hline(43, 60, 31, c("slate", 0))
    cv.hline(25, 40, 29, c("slate", 1))

    # Rear recessed tubular steel legs (x=9..11 left, x=52..54 right, y=24..28)
    for lx in (9, 52):
        cv.vline(lx, 24, 28, c("steel", 0))
        cv.vline(lx + 1, 24, 28, c("steel", 2))
        cv.vline(lx + 2, 24, 28, c("steel", 0))

    # Under-desk left: Lead-acid 12V survivor backup battery + power cables (x=11..22, y=23..29)
    cv.box(11, 24, 22, 29, c("kuro", 3), c("kuro", 0), c("kuro", 0), c("kuro", 0), c("kuro", 1))
    cv.hline(12, 21, 25, c("kuro", 2))
    # Red (+) and Blue (-) battery terminal posts + cables snaking up into console
    cv.rect(13, 23, 14, 24, c("red", 4))
    cv.pset(13, 23, c("red", 5))
    cv.rect(19, 23, 20, 24, c("blue", 4))
    cv.pset(19, 23, c("blue", 5))
    # Yellow high-voltage hazard sticker on battery front
    cv.rect(14, 26, 19, 28, c("yellow", 4))
    cv.pset(16, 27, c("kuro", 0))
    cv.pset(17, 27, c("red", 3))

    # Under-desk right: Olive steel frequency log/cipher ammo box (x=43..52, y=24..29)
    cv.box(43, 24, 52, 29, c("moss", 3), c("moss", 0), c("moss", 0), c("moss", 0), c("moss", 1))
    cv.hline(44, 51, 25, c("moss", 2))
    cv.rect(47, 26, 48, 27, c("yellow", 4))

    # Front heavy tubular steel legs (x=4..7 left, x=56..59 right, y=23..30)
    for lx in (4, 56):
        cv.vline(lx, 23, 30, c("steel", 0))
        cv.vline(lx + 1, 23, 29, c("steel", 5))
        cv.vline(lx + 2, 23, 29, c("steel", 3))
        cv.vline(lx + 3, 23, 30, c("steel", 0))
        cv.hline(lx, lx + 3, 30, c("kuro", 0))

    # Unmistakable 3/4 Horizontal Tabletop Plane (y=10..20, 11px deep = 34.4% of sprite height!)
    # Rear edge x=6..57 at y=10 stepping out to front edge x=2..61 at y=20
    for y in range(10, 21):
        step = (y - 10) * 4 // 10
        xl = 6 - step
        xr = 57 + step
        if y == 10:
            cv.hline(xl, xr, y, c("wood", 0))
            continue

        # Angle-steel side trim rails
        cv.pset(xl, y, c("steel", 0))
        cv.pset(xl + 1, y, c("steel", 4) if y < 16 else c("steel", 5))
        cv.pset(xr - 1, y, c("steel", 2))
        cv.pset(xr, y, c("steel", 0))

        # Weathered plank surface inside steel border (plank seams at y=14 & y=17)
        for x in range(xl + 2, xr - 1):
            if y in (14, 17):
                plank = c("wood", 2) if ((x + y) % 7 != 0) else c("wood", 1)
            elif y < 14:
                plank = c("cedar", 3) if ((x // 6) % 2 == 0) else c("wood", 4)
            elif y < 17:
                plank = c("cedar", 4) if ((x // 8) % 2 == 1) else c("wood", 5)
            else:
                plank = c("cedar", 4) if x < 44 else c("wood", 4)
                if y == 20:
                    plank = c("cedar", 5) if x < 40 else c("cedar", 4)
            cv.pset(x, y, plank)

    # Bolted steel front tabletop bullnose & olive-steel apron (x=2..61, y=21..23)
    cv.hline(2, 61, 21, c("steel", 5))
    cv.hline(4, 38, 21, c("steel", 6))
    cv.pset(2, 21, c("steel", 0))
    cv.pset(61, 21, c("steel", 0))

    cv.hline(2, 61, 22, c("steel", 2))
    cv.pset(2, 22, c("steel", 0))
    cv.pset(61, 22, c("steel", 0))
    # Rivet bolts & central knee-drawer pull on desk apron
    for rx in (6, 18, 45, 57):
        cv.pset(rx, 22, c("steel", 5))
    cv.hline(26, 37, 22, c("kuro", 1))
    cv.hline(29, 34, 22, c("steel", 5))
    cv.hline(2, 61, 23, c("kuro", 0))


def _draw_crt_and_tuner_units(cv: PixelCanvas) -> None:
    """Draw 3/4 Green Phosphor CRT Oscilloscope (left) & Analog VU HF Tuner (center)."""
    c = cv.c

    # --- A. Left-Rear: Green Phosphor CRT Oscilloscope (x=6..23, y=2..15) ---
    # Cast shadow on desk wood right/front of CRT
    cv.hline(6, 23, 16, c("wood", 1))

    # 3/4 Horizontal Top Housing of CRT (y=2..6, rear x=8..22 -> front x=6..23)
    for y in range(2, 7):
        step = 2 - ((y - 2) // 2)
        xl = 6 + max(0, step)
        xr = 23 - max(0, step // 2)
        if y == 2:
            cv.hline(xl, xr, y, c("moss", 0))
        else:
            cv.pset(xl, y, c("moss", 0))
            cv.pset(xr, y, c("steel", 0))
            fill = c("moss", 3) if y <= 4 else c("moss", 4)
            cv.hline(xl + 1, xr - 1, y, fill)
    # Cooling louver slots on 3/4 CRT top plate
    for lx in (10, 13, 16, 19):
        cv.hline(lx, lx + 1, 4, c("moss", 1))
    cv.hline(7, 22, 6, c("steel", 5))

    # CRT Front Chassis Face (x=6..23, y=7..15)
    cv.box(6, 7, 23, 15, c("steel", 3), c("steel", 0), c("steel", 0), c("kuro", 0), c("steel", 2))
    # Recessed dark bezel & Glowing Green Phosphor Oscilloscope Screen (x=7..17, y=8..14)
    cv.box(7, 8, 17, 14, c("kuro", 0), c("kuro", 0), c("steel", 3), c("steel", 4), c("foliage", 0))
    # Subtle dark graticule lines inside phosphor CRT
    cv.hline(8, 16, 11, c("foliage", 1))
    cv.vline(12, 9, 13, c("foliage", 1))
    # Crisp luminous green/teal/white sinewave trace across x=8..16!
    sine_pts = [
        (8, 11, c("foliage", 5)),
        (9, 10, c("foliage", 6)),
        (10, 9, c("white", 6)),
        (11, 10, c("teal", 5)),
        (12, 11, c("foliage", 5)),
        (13, 12, c("foliage", 6)),
        (14, 13, c("teal", 5)),
        (15, 12, c("foliage", 6)),
        (16, 10, c("white", 6)),
    ]
    for sx, sy, scol in sine_pts:
        cv.pset(sx, sy, scol)
        # Soft phosphor bloom pixel adjacent to wave
        if cv.pget(sx, sy + 1) == c("foliage", 0):
            cv.pset(sx, sy + 1, c("foliage", 2))

    # Oscilloscope right control strip: sweep knobs, LEDs & BNC jack (x=18..22, y=8..14)
    cv.rect(18, 8, 22, 14, c("kuro", 2))
    cv.pset(19, 9, c("steel", 6))
    cv.pset(20, 9, c("steel", 3))
    cv.pset(21, 9, c("green", 5))
    cv.pset(19, 11, c("steel", 5))
    cv.pset(21, 11, c("yellow", 4))
    cv.pset(19, 13, c("red", 4))
    cv.pset(21, 13, c("steel", 5))

    # --- B. Center-Rear: HF Frequency Tuner & Dual Analog VU Meters (x=24..42, y=4..15) ---
    cv.hline(24, 42, 16, c("wood", 1))

    # 3/4 Horizontal Top Steel Rack Lid (y=4..7, rear x=25..41 -> front x=24..42)
    cv.hline(25, 41, 4, c("steel", 0))
    cv.hline(25, 41, 5, c("steel", 4))
    cv.pset(24, 5, c("steel", 0))
    cv.pset(42, 5, c("steel", 0))
    cv.hline(25, 41, 6, c("steel", 3))
    cv.pset(24, 6, c("steel", 0))
    cv.pset(42, 6, c("steel", 0))
    for vx in (27, 30, 33, 36, 39):
        cv.pset(vx, 5, c("steel", 1))
    cv.hline(24, 42, 7, c("steel", 5))
    cv.pset(24, 7, c("steel", 0))
    cv.pset(42, 7, c("steel", 0))

    # Front Gunmetal Tuner Faceplate (x=24..42, y=8..15)
    cv.box(24, 8, 42, 15, c("kuro", 3), c("steel", 0), c("steel", 0), c("kuro", 0), c("kuro", 1))

    # Dual Illuminated Analog VU Meters (x=26..30 & x=32..36, y=9..11)
    for mx in (26, 32):
        cv.rect(mx, 9, mx + 4, 11, c("cream", 6))
        cv.hline(mx, mx + 4, 9, c("yellow", 4))
        cv.pset(mx + 4, 9, c("red", 4))
        # Tiny diagonal red VU needle
        cv.pset(mx + 2, 11, c("kuro", 0))
        cv.pset(mx + 1 if mx == 26 else mx + 3, 10, c("red", 3))

    # Illuminated Cyan/Amber Slide-Rule Frequency Scale (x=26..36, y=13..14)
    cv.hline(26, 36, 13, c("teal", 5))
    cv.hline(26, 36, 14, c("glass", 3))
    cv.pset(28, 13, c("white", 6))
    cv.pset(33, 13, c("white", 6))
    # Red vertical tuning cursor needle
    cv.vline(31, 13, 14, c("red", 4))

    # Weighted Silver Main VFO Flywheel Knob & Toggle Switches (x=38..41, y=9..14)
    cv.pset(39, 9, c("green", 4))
    cv.pset(41, 9, c("orange", 4))
    cv.rect(38, 11, 40, 13, c("steel", 5))
    cv.pset(38, 11, c("white", 6))
    cv.pset(40, 13, c("steel", 2))
    cv.pset(39, 12, c("steel", 3))
    cv.pset(38, 14, c("steel", 4))
    cv.pset(41, 14, c("steel", 4))


def _draw_foreground_props_and_whip_rig(cv: PixelCanvas) -> None:
    """Draw coiled headphones, gooseneck silver CB mic, pinned sector map & whip transceiver."""
    c = cv.c

    # --- C. Foreground Left: Coiled Headphones on Desk Top (x=11..23, y=15..20) ---
    # Curly coiled cord snaking from CRT/tuner jack (x=21, y=14) to left earcup
    cord_pts = [
        (22, 14, c("kuro", 0)),
        (22, 15, c("kuro", 2)),
        (21, 16, c("kuro", 0)),
        (13, 16, c("kuro", 2)),
        (12, 17, c("kuro", 0)),
        (13, 18, c("kuro", 3)),
        (14, 18, c("kuro", 0)),
    ]
    for cx, cy, ccol in cord_pts:
        cv.pset(cx, cy, ccol)

    # Padded steel/leather headphone arch + twin 3/4 cushioned earcups (x=14..22, y=16..20)
    cv.hline(16, 20, 16, c("steel", 5))
    cv.pset(15, 16, c("kuro", 1))
    cv.pset(21, 16, c("kuro", 1))
    # Left earcup (x=14..17, y=17..19)
    cv.rect(14, 17, 17, 19, c("kuro", 2))
    cv.pset(15, 17, c("steel", 4))
    cv.pset(15, 18, c("moss", 3))
    cv.hline(14, 17, 19, c("kuro", 0))
    # Right earcup (x=19..22, y=17..19)
    cv.rect(19, 17, 22, 19, c("kuro", 2))
    cv.pset(20, 17, c("steel", 4))
    cv.pset(20, 18, c("moss", 3))
    cv.hline(19, 22, 19, c("kuro", 0))

    # --- D. Foreground Center: Gooseneck Silver CB Microphone (x=34..41, y=12..20) ---
    # Weighted cast-iron trapezoid mic stand on tabletop (x=34..39, y=18..20)
    cv.hline(35, 38, 18, c("steel", 4))
    cv.hline(34, 39, 19, c("kuro", 2))
    cv.hline(34, 39, 20, c("kuro", 0))
    # Bright red Push-To-Talk (PTT) bar on mic base
    cv.hline(35, 37, 19, c("red", 4))
    # Curving chrome gooseneck stem rising up & right
    cv.pset(36, 17, c("steel", 5))
    cv.pset(36, 16, c("steel", 6))
    cv.pset(37, 15, c("steel", 6))
    cv.pset(37, 14, c("steel", 4))
    # Classic ribbed silver CB microphone head (x=38..41, y=12..14)
    cv.rect(38, 12, 41, 14, c("steel", 5))
    cv.pset(38, 12, c("white", 6))
    cv.pset(39, 12, c("white", 6))
    cv.pset(39, 13, c("kuro", 1))
    cv.pset(40, 13, c("steel", 6))
    cv.pset(41, 14, c("steel", 1))
    cv.hline(38, 41, 15, c("steel", 0))

    # --- E. Foreground Right: Pinned Wasteland Sector Map with Red Pushpins (x=42..55, y=13..20) ---
    # Angled parchment map sheet lying flat on 3/4 tabletop
    for y in range(13, 20):
        off = (19 - y) // 3
        xl = 42 + off
        xr = 54 + (0 if y < 16 else 1)
        for x in range(xl, xr + 1):
            paper = c("cream", 5) if ((x + y) % 5 != 0) else c("cream", 4)
            if y == 13:
                paper = c("cream", 6)
            cv.pset(x, y, paper)
        cv.pset(xr + 1, y, c("wood", 2))
    cv.hline(42, 55, 20, c("cream", 2))

    # Map terrain contours, irradiated river & sector grid markings
    cv.line(45, 14, 51, 18, c("teal", 3))
    cv.pset(47, 16, c("straw", 3))
    cv.pset(48, 16, c("straw", 2))
    cv.pset(50, 15, c("straw", 3))
    cv.rect(49, 16, 51, 17, c("orange", 4))  # marked fallout zone square

    # 3 Crisp Red Pushpins holding down corners & target sector!
    for px, py in ((44, 14), (53, 14), (50, 16)):
        cv.pset(px, py, c("red", 4))
        cv.pset(px, py - 1, c("red", 5))
        cv.pset(px + 1, py, c("cream", 2))
    cv.pset(44, 13, c("white", 6))

    # --- F. Right-Rear: Tall Whip/Coil Desktop Transceiver (x=51..59, y=0..15) ---
    # 3/4 Horizontal Top Lid of Vertical Transceiver Tower (x=51..59, y=7..9)
    cv.hline(52, 58, 7, c("steel", 0))
    cv.hline(51, 59, 8, c("steel", 4))
    cv.pset(51, 8, c("steel", 0))
    cv.pset(59, 8, c("steel", 0))
    cv.hline(51, 59, 9, c("steel", 5))
    cv.pset(51, 9, c("steel", 0))
    cv.pset(59, 9, c("steel", 0))

    # Transceiver Front Speaker & TX Meter Housing (x=51..59, y=10..15)
    cv.box(51, 10, 59, 15, c("kuro", 3), c("steel", 0), c("steel", 0), c("kuro", 0), c("kuro", 2))
    # Speaker grille slots + glowing red TX & amber SQL indicators
    cv.hline_dashed(52, 56, 11, c("kuro", 0), period=2, duty=1)
    cv.hline_dashed(52, 56, 13, c("kuro", 0), period=2, duty=1)
    cv.pset(57, 11, c("red", 5))
    cv.pset(57, 12, c("yellow", 4))
    cv.pset(57, 14, c("steel", 5))

    # Heavy Helical Base Loading Coil (x=55..57, y=4..7) + Tall Silver Whip Antenna (y=0..4)
    cv.rect(55, 5, 57, 7, c("kuro", 1))
    cv.hline(55, 57, 5, c("orange", 4))  # copper coil winding glint
    cv.hline(55, 57, 6, c("kuro", 0))
    cv.pset(56, 7, c("steel", 5))
    # Telescoping chrome whip mast rising cleanly to y=0
    cv.pset(56, 4, c("steel", 5))
    cv.pset(56, 3, c("steel", 6))
    cv.pset(56, 2, c("white", 6))
    cv.pset(56, 1, c("steel", 5))
    cv.pset(56, 0, c("orange", 4))  # high-vis orange corona ball tip


def build_ham_radio_desk(ramps: dict[str, list[RGBA]]) -> PixelCanvas:
    cv = PixelCanvas(64, 32, ramps)
    _draw_radio_desk_structure(cv)
    _draw_crt_and_tuner_units(cv)
    _draw_foreground_props_and_whip_rig(cv)
    return cv


# =============================================================================
# SPRITE 3: wl-w12-in-bunk-bed-iron.png (48x48, 3x3 tiles)
# Military Bunker Tubular Gunmetal-Iron Double Bunk Bed + Ladder + Rucksack
# =============================================================================
def _draw_bunk_underbed_and_rucksack(cv: PixelCanvas) -> None:
    """Draw under-bunk floor shadow, rear tubular posts, and stowed 3/4 canvas rucksack."""
    c = cv.c

    # Grounded soft floor shadow under bed frame & rucksack (y=39..46)
    cv.hline(6, 41, 40, c("slate", 1))
    for y in range(41, 46):
        cv.hline(5, 42, y, c("slate", 0) if y >= 43 else c("slate", 1))
    cv.hline(4, 43, 46, c("slate", 0))

    # Rear Gunmetal Iron Corner Posts (x=7..8 left, x=39..40 right, y=2..40)
    for px in (7, 39):
        cv.vline(px, 2, 40, c("steel", 0) if px == 7 else c("steel", 3))
        cv.vline(px + 1, 2, 40, c("steel", 3) if px == 7 else c("steel", 0))
        cv.hline(px, px + 1, 2, c("steel", 5))
        cv.hline(px, px + 1, 40, c("kuro", 0))

    # Rear upper & lower guard rails along back wall + welded corner gussets
    cv.hline(9, 38, 3, c("steel", 3))
    cv.hline(9, 38, 4, c("steel", 1))
    cv.hline(9, 38, 21, c("steel", 2))
    cv.hline(9, 38, 22, c("steel", 0))
    # Rear vertical welded iron headboard/footboard mid-spindles visible in 3/4 gap (y=18..22)
    for rvx in (11, 16, 32, 36):
        cv.vline(rvx, 19, 22, c("steel", 2))
        cv.vline(rvx + 1, 19, 22, c("steel", 0))
    # Corner diagonal iron gusset braces under upper bunk rear rail
    cv.line(9, 19, 11, 21, c("steel", 3))
    cv.line(38, 19, 36, 21, c("steel", 2))

    # Stowed Canvas Military Rucksack underneath lower bunk (x=9..26, y=36..44)
    # Side rolled sleeping pad / bedroll strapped on right of pack (x=23..26, y=37..43)
    cv.box(23, 37, 26, 43, c("tan", 4), c("tan", 2), c("tan", 0), c("tan", 0), c("tan", 3))
    cv.pset(24, 38, c("tan", 5))
    cv.hline(23, 26, 40, c("cedar", 2))

    # Main olive-khaki canvas rucksack body (x=10..23, y=36..44)
    cv.box(10, 36, 23, 44, c("moss", 3), c("moss", 0), c("moss", 0), c("moss", 0), c("moss", 2))
    # Left side canteen pocket (x=9..10, y=38..42)
    cv.vline(9, 38, 42, c("moss", 0))
    cv.vline(10, 38, 42, c("moss", 3))
    cv.pset(10, 38, c("moss", 4))

    # 3/4 Top Rounded Canvas Flap of Rucksack (x=11..22, y=36..39)
    cv.hline(11, 22, 36, c("moss", 4))
    cv.hline(11, 22, 37, c("moss", 4))
    cv.hline(12, 20, 36, c("moss", 5))
    cv.hline(11, 22, 39, c("moss", 1))

    # Twin vertical brown leather closure straps + gleaming brass buckles!
    for sx in (13, 19):
        cv.vline(sx, 36, 43, c("cedar", 3))
        cv.pset(sx, 37, c("cedar", 4))
        cv.pset(sx, 40, c("yellow", 5))  # brass buckle highlight
        cv.pset(sx, 41, c("yellow", 2))
        cv.pset(sx + 1, 40, c("wood", 0))


def _draw_bunk_mattress_tier(
    cv: PixelCanvas,
    y_top: int,
    y_front: int,
    is_upper: bool,
) -> None:
    """
    Sculpt one full 3/4 mattress tier (white pillow + sheet turn-down + olive wool blanket
    with stenciled issue stripe + bolted gunmetal angle-iron spring rail).
    """
    c = cv.c

    # 1. 3/4 Horizontal Mattress Top Surface (y_top .. y_front - 1, 9px deep!)
    for y in range(y_top, y_front):
        # Slight symmetric 3/4 perspective flare from rear (x=7..40) to front (x=6..41)
        inset = 1 if (y - y_top) < 4 else 0
        xl = 6 + inset
        xr = 41 - inset

        # Cool shadow cast by upper bunk across rear rows of lower bunk
        in_rear_shade = (not is_upper) and ((y - y_top) < 3)

        for x in range(xl, xr + 1):
            if x <= 15:
                # Sheet base around white pillow
                col = c("coolwhite", 2) if in_rear_shade else c("coolwhite", 4)
            elif x <= 18:
                # Crisp white folded bedsheet collar
                if x == 18:
                    col = c("coolwhite", 2)
                else:
                    col = c("coolwhite", 3) if in_rear_shade else c("white", 6)
            elif 34 <= x <= 36:
                # Stenciled cream/tan military issue stripe across olive wool blanket!
                if in_rear_shade:
                    col = c("cream", 2)
                else:
                    col = c("cream", 5) if x == 35 else c("cream", 4)
            else:
                # Olive-drab woven wool blanket top plane
                if in_rear_shade:
                    col = c("moss", 1) if ((x + y) % 5 == 0) else c("moss", 2)
                else:
                    if y == y_top:
                        col = c("moss", 2)
                    elif y <= y_top + 2:
                        col = c("moss", 4)
                    elif (x in (24, 25)) and (y == y_top + 5):
                        # Natural sleeping crease fold in wool blanket
                        col = c("foliage", 2)
                    elif (x in (24, 25)) and (y == y_top + 4):
                        col = c("moss", 5)
                    else:
                        col = c("moss", 4) if x < 33 else c("moss", 3)
            cv.pset(x, y, col)

        # Soft material contours on left/right edges of mattress top
        cv.pset(xl, y, c("coolwhite", 0))
        cv.pset(xr, y, c("moss", 0))

    # Micro military stencil markings next to issue stripe on blanket top
    stencil_y = y_top + (4 if is_upper else 5)
    cv.pset(31, stencil_y, c("moss", 1))
    cv.pset(32, stencil_y, c("moss", 1))
    cv.pset(31, stencil_y + 1, c("moss", 1))

    # 2. Plump 3/4 White Bunker Pillow on Left (x=8..15, y=y_top+1 .. y_front-2)
    py0 = y_top + 1
    py1 = y_front - 2
    cv.box(
        8,
        py0,
        15,
        py1,
        c("white", 6) if is_upper else c("coolwhite", 4),
        c("coolwhite", 3),
        c("coolwhite", 2),
        c("coolwhite", 1),
        c("white", 5) if is_upper else c("white", 4),
    )
    # Bright sunlit crown & soft center head-indent crease on pillow
    cv.hline(9, 13, py0 + 1, c("white", 6))
    cv.hline(10, 13, py0 + 3, c("coolwhite", 3))
    cv.pset(8, py0, c("coolwhite", 1))
    cv.pset(15, py0, c("coolwhite", 1))

    # 3. Front Tucked Blanket Overhang (y_front .. y_front + 1, x=6..41)
    for y in (y_front, y_front + 1):
        for x in range(6, 42):
            if x <= 15:
                col = c("coolwhite", 2) if y == y_front else c("coolwhite", 1)
            elif x <= 18:
                col = c("white", 4) if y == y_front else c("coolwhite", 2)
            elif 34 <= x <= 36:
                col = c("cream", 3) if y == y_front else c("cream", 1)
            else:
                col = c("moss", 2) if y == y_front else c("moss", 1)
            cv.pset(x, y, col)
        cv.pset(6, y, c("coolwhite", 0))
        cv.pset(41, y, c("moss", 0))

    # 4. Heavy Gunmetal Slotted Angle-Iron Bed Frame Rail (y_front + 2 .. y_front + 3)
    ry = y_front + 2
    cv.hline(6, 41, ry, c("steel", 4))
    cv.hline(7, 27, ry, c("steel", 5))
    cv.hline(6, 41, ry + 1, c("steel", 1))
    cv.hline(6, 41, ry + 2, c("kuro", 0))
    # Rivet bolts along steel bed rail
    for rx in (8, 14, 21, 27, 39):
        cv.pset(rx, ry, c("steel", 6))


def _draw_bunk_iron_posts_rail_and_ladder(cv: PixelCanvas) -> None:
    """Draw 3/4 headboard/footboard side rails, upper safety rail, front posts & hooked ladder."""
    c = cv.c

    # 1. 3/4 Angled Steel Headboard (left x=5..8) & Footboard (right x=39..42) End-Bars
    for rear_y, front_y in ((3, 6), (13, 16), (21, 24), (31, 34)):
        # Left 3/4 connecting crossbar from rear post (x=7) to front post (x=5)
        cv.line(7, rear_y, 5, front_y, c("steel", 4))
        cv.line(7, rear_y + 1, 5, front_y + 1, c("steel", 1))
        # Right 3/4 connecting crossbar from rear post (x=40) to front post (x=42)
        cv.line(40, rear_y, 42, front_y, c("steel", 3))
        cv.line(40, rear_y + 1, 42, front_y + 1, c("steel", 0))

    # 2. Welded Gunmetal Iron Side Safety Rail on Upper Bunk (x=6..28, y=12..16)
    cv.hline(6, 28, 12, c("steel", 5))
    cv.hline(7, 22, 12, c("steel", 6))
    cv.hline(6, 28, 13, c("steel", 1))
    cv.pset(28, 12, c("steel", 0))
    cv.pset(28, 13, c("steel", 0))
    # Vertical welded iron safety spindles
    for sx in (10, 15, 20, 25):
        cv.vline(sx, 13, 16, c("steel", 4))
        cv.vline(sx + 1, 13, 16, c("steel", 1))

    # 3. Front Heavy Tubular Gunmetal-Iron Corner Posts (x=4..6 left, x=41..43 right, y=6..45)
    for y in range(6, 46):
        # Left front post
        cv.pset(4, y, c("steel", 0))
        cv.pset(5, y, c("steel", 5) if y < 38 else c("steel", 4))
        cv.pset(6, y, c("steel", 2))
        # Right front post
        cv.pset(41, y, c("steel", 4) if y < 30 else c("steel", 3))
        cv.pset(42, y, c("steel", 2))
        cv.pset(43, y, c("steel", 0))

    # Top capped finials & rubberized bunker floor feet on front posts
    cv.hline(4, 6, 6, c("steel", 6))
    cv.pset(4, 6, c("steel", 0))
    cv.hline(41, 43, 6, c("steel", 5))
    cv.pset(43, 6, c("steel", 0))
    cv.rect(4, 44, 6, 45, c("kuro", 1))
    cv.hline(4, 6, 45, c("kuro", 0))
    cv.rect(41, 44, 43, 45, c("kuro", 1))
    cv.hline(41, 43, 45, c("kuro", 0))

    # 4. Hooked Steel Access Ladder (x=28..36, y=13..45)
    # Subtle drop shadow cast by ladder rails onto blankets behind
    cv.vline(31, 15, 36, c("moss", 0))
    cv.vline(37, 15, 36, c("moss", 0))

    # Curved steel top hooks clamping over upper bunk frame (y=13..15)
    for hx in (29, 35):
        cv.pset(hx, 13, c("steel", 6))
        cv.pset(hx + 1, 13, c("steel", 4))
        cv.pset(hx - 1, 14, c("steel", 0))
        cv.pset(hx, 14, c("steel", 5))
        cv.pset(hx + 1, 14, c("steel", 2))

    # Twin vertical ladder stringers (x=29..30 & x=35..36, y=15..45)
    for y in range(15, 46):
        cv.pset(28, y, c("steel", 0))
        cv.pset(29, y, c("steel", 5))
        cv.pset(30, y, c("steel", 2))

        cv.pset(35, y, c("steel", 5))
        cv.pset(36, y, c("steel", 2))
        cv.pset(37, y, c("steel", 0))

    # 5 Non-slip ribbed horizontal steel rungs (x=30..35)
    for ry in (19, 24, 29, 34, 40):
        cv.hline(30, 35, ry - 1, c("steel", 0))
        cv.hline(30, 35, ry, c("steel", 6))
        cv.hline(30, 35, ry + 1, c("steel", 2))

    # Rubber ladder floor boots at y=44..45
    cv.rect(28, 44, 30, 45, c("kuro", 0))
    cv.rect(35, 44, 37, 45, c("kuro", 0))


def build_bunk_bed_iron(ramps: dict[str, list[RGBA]]) -> PixelCanvas:
    cv = PixelCanvas(48, 48, ramps)
    _draw_bunk_underbed_and_rucksack(cv)
    # Lower bunk first (y_top=23 .. y_front=32), then upper bunk (y_top=5 .. y_front=14)
    _draw_bunk_mattress_tier(cv, y_top=23, y_front=32, is_upper=False)
    _draw_bunk_mattress_tier(cv, y_top=5, y_front=14, is_upper=True)
    _draw_bunk_iron_posts_rail_and_ladder(cv)
    return cv


# =============================================================================
# SPRITE 4: wl-w12-in-ration-shelf.png (48x48, 3x3 tiles)
# Slotted-Angle Industrial Steel Survival Supply Rack (3 Stocked 3/4 Tiers)
# =============================================================================
def _draw_shelf_frame_and_decks(cv: PixelCanvas) -> None:
    """
    Build open slotted-angle 3/4 steel storage rack with rear X-brace, 4 corner uprights,
    and 3 deep horizontal 3/4 galvanized shelf planes:
      - Upper Shelf Plane (Tier 3): y=5..14 + front beam y=15..16
      - Middle Shelf Plane (Tier 2): y=21..27 + front beam y=28..29
      - Lower Shelf Plane (Tier 1): y=35..40 + front beam y=41..42
    """
    c = cv.c

    # Grounded contact shadow beneath rack feet & bottom beam (y=44..46)
    cv.hline(6, 41, 44, c("slate", 0))
    cv.hline(5, 43, 45, c("slate", 1))
    cv.hline(6, 44, 46, c("slate", 0))

    # Deep recessed soffit shadows directly beneath upper & middle shelf beams (no pinhole gaps)
    cv.hline(8, 39, 18, c("slate", 0))
    cv.hline(8, 39, 30, c("slate", 0))
    cv.hline(8, 22, 31, c("slate", 1))

    # Rear Slotted-Angle Steel Uprights (x=7..8 left, x=39..40 right, y=3..41)
    for rx in (7, 39):
        for y in range(3, 42):
            slot = (y % 3 == 1)
            cv.pset(rx, y, c("steel", 0))
            cv.pset(rx + 1, y, c("kuro", 1) if slot else c("steel", 3))

    # Open-back diagonal galvanized steel X-brace rods (leaving airy bunker transparency!)
    cv.line(9, 16, 38, 39, c("steel", 2))
    cv.line(9, 17, 38, 40, c("steel", 0))
    cv.line(38, 16, 9, 39, c("steel", 2))
    cv.line(38, 17, 9, 40, c("steel", 0))
    # Central X-brace bolt hub
    cv.rect(23, 27, 24, 28, c("steel", 4))

    # Helper to sculpt each 3/4 horizontal galvanized steel shelf plane + front slotted beam
    tiers = [
        (5, 14, True),   # Upper Tier 3: 10px deep exposed 3/4 top shelf plane!
        (21, 27, False), # Middle Tier 2: 7px deep 3/4 shelf plane
        (35, 40, False), # Lower Tier 1: 6px deep 3/4 shelf plane
    ]
    for y_rear, y_front, is_top in tiers:
        span = max(1, y_front - y_rear)
        for y in range(y_rear, y_front + 1):
            t = (y - y_rear) / span
            xl = int(round(7 - 2 * t))
            xr = int(round(40 + 2 * t))
            if y == y_rear:
                cv.hline(xl, xr, y, c("steel", 0))
                continue
            cv.pset(xl, y, c("steel", 0))
            cv.pset(xr, y, c("steel", 0))
            # Deck surface shading: sunlit upper-left steel on top shelf, cool interior shade below
            for x in range(xl + 1, xr):
                if is_top:
                    col = c("steel", 5) if (y >= y_front - 1 and x < 28) else c("steel", 4)
                    if x > 33:
                        col = c("steel", 3)
                    if (y == y_rear + 1):
                        col = c("steel", 3)
                else:
                    col = c("steel", 2) if y < y_front - 1 else c("steel", 3)
                cv.pset(x, y, col)

        # Front bolted slotted-angle steel beam + triangular corner gussets
        by = y_front + 1
        cv.hline(5, 42, by, c("steel", 5) if is_top else c("steel", 4))
        cv.hline(5, 42, by + 1, c("steel", 2))
        cv.hline(5, 42, by + 2, c("kuro", 0))
        for sx in range(8, 40, 3):
            cv.pset(sx, by + 1, c("kuro", 1))
        # Triangular steel corner gusset plates with bright hex bolts
        cv.pset(7, by + 2, c("steel", 3))
        cv.pset(8, by + 2, c("steel", 5))
        cv.pset(39, by + 2, c("steel", 4))
        cv.pset(40, by + 2, c("steel", 2))


def _draw_tier1_water_jugs_and_mre_case(cv: PixelCanvas) -> None:
    """Populate Bottom Tier (y=29..40): 3 translucent blue 5-gallon water jugs + bulk MRE case."""
    c = cv.c

    def draw_water_jug(jx: int, jy: int, bright: bool) -> None:
        # 5-gallon polycarbonate water carboy (width 7px: jx..jx+6, height 10px: jy..jy+9)
        # White bottleneck & tamper cap (jx+2..jx+4, jy..jy+1)
        cv.hline(jx + 2, jx + 4, jy, c("white", 6))
        cv.hline(jx + 2, jx + 4, jy + 1, c("coolwhite", 3))
        cv.pset(jx + 1, jy + 1, c("blue", 0))
        cv.pset(jx + 5, jy + 1, c("blue", 0))

        # Molded 3/4 rounded shoulder (jy+2..jy+3)
        cv.hline(jx + 1, jx + 5, jy + 2, c("glass", 5) if bright else c("blue", 4))
        cv.pset(jx, jy + 2, c("blue", 0))
        cv.pset(jx + 6, jy + 2, c("blue", 0))
        cv.hline(jx + 1, jx + 5, jy + 3, c("blue", 5) if bright else c("blue", 4))
        cv.pset(jx + 2, jy + 3, c("white", 6))

        # Translucent cobalt/cyan cylindrical body with water meniscus & molded ribs (jy+4..jy+8)
        for ry in range(jy + 4, jy + 9):
            cv.pset(jx, ry, c("blue", 0))
            cv.pset(jx + 6, ry, c("blue", 0))
            if ry == jy + 6:
                # Molded structural rib ring
                cv.hline(jx + 1, jx + 5, ry, c("blue", 2))
                cv.pset(jx + 1, ry, c("glass", 5))
            else:
                cv.pset(jx + 1, ry, c("glass", 6) if bright else c("glass", 5))
                cv.pset(jx + 2, ry, c("blue", 5) if ry == jy + 4 else c("blue", 4))
                cv.pset(jx + 3, ry, c("glass", 4) if ry == jy + 5 else c("blue", 3))
                cv.pset(jx + 4, ry, c("blue", 3))
                cv.pset(jx + 5, ry, c("blue", 2))
        # Vertical white specular reflection streak
        cv.vline(jx + 1, jy + 4, jy + 5, c("white", 6))
        # Soft blue[0] base contour resting on steel shelf
        cv.hline(jx + 1, jx + 5, jy + 9, c("blue", 0))

    # Rear-offset 3rd jug peeking behind (x=21..27, y=29..38), then 2 front jugs!
    draw_water_jug(21, 29, bright=False)
    draw_water_jug(8, 31, bright=True)
    draw_water_jug(15, 31, bright=True)

    # Right side of Bottom Tier: Strapped Cardboard MRE Bulk Case (x=28..39, y=31..40)
    # 3/4 Top Flap (y=31..33)
    cv.box(28, 31, 39, 34, c("cedar", 1), c("cedar", 0), c("cedar", 0), c("cedar", 2), c("tan", 4))
    cv.hline(29, 38, 32, c("cream", 4))  # packing tape seam across top
    # Front Corrugated Carton Face (y=34..40)
    cv.box(28, 34, 39, 40, c("tan", 5), c("cedar", 0), c("cedar", 0), c("cedar", 0), c("cedar", 4))
    cv.rect(29, 35, 38, 39, c("cedar", 3))
    # Dark military stencil stripe + yellow polypropylene strapping band!
    cv.hline(30, 36, 36, c("wood", 0))
    cv.hline(30, 34, 38, c("cedar", 5))
    cv.vline(31, 31, 40, c("yellow", 4))
    cv.vline(36, 31, 40, c("yellow", 4))


def _draw_tier2_soup_cans_and_mres(cv: PixelCanvas) -> None:
    """Populate Middle Tier (y=17..27): Stacked Red-and-Cream Soup/Bean Cans + MRE Cartons."""
    c = cv.c

    def draw_soup_can(cx: int, cy: int) -> None:
        # 5px wide x 7px tall cylindrical tin can with 3/4 silver lid & red/cream label
        # Top silver tin lid ellipse (cy..cy+1)
        cv.hline(cx + 1, cx + 3, cy, c("white", 6))
        cv.pset(cx, cy + 1, c("steel", 3))
        cv.hline(cx + 1, cx + 3, cy + 1, c("steel", 5))
        cv.pset(cx + 4, cy + 1, c("steel", 2))
        # Upper half: bright red soup label (cy+2..cy+3)
        for y in (cy + 2, cy + 3):
            cv.pset(cx, y, c("red", 1))
            cv.pset(cx + 1, y, c("red", 5))
            cv.pset(cx + 2, y, c("red", 4))
            cv.pset(cx + 3, y, c("red", 3))
            cv.pset(cx + 4, y, c("red", 0))
        # Center gold/red soup medallion dot + lower half cream label (cy+4..cy+5)
        for y in (cy + 4, cy + 5):
            cv.pset(cx, y, c("cream", 1))
            cv.pset(cx + 1, y, c("cream", 6))
            cv.pset(cx + 2, y, c("orange", 4) if y == cy + 4 else c("cream", 5))
            cv.pset(cx + 3, y, c("cream", 3))
            cv.pset(cx + 4, y, c("cream", 0))
        # Bottom crimped tin rim (cy+6)
        cv.pset(cx, cy + 6, c("steel", 1))
        cv.hline(cx + 1, cx + 3, cy + 6, c("steel", 3))
        cv.pset(cx + 4, cy + 6, c("steel", 0))

    # Back staggered row of 3 soup/bean cans (y=17..23)
    for bx in (9, 15, 21):
        draw_soup_can(bx, 17)
    # Front staggered pyramid row of 3 soup/bean cans (y=21..27)
    for fx in (8, 14, 20):
        draw_soup_can(fx, 21)

    # Right side of Middle Tier: Two Stacked Cardboard MRE Ration Cartons (x=26..39, y=17..27)
    # Bottom MRE carton (x=26..39, y=22..27)
    cv.box(26, 22, 39, 27, c("tan", 4), c("cedar", 0), c("cedar", 0), c("cedar", 0), c("cedar", 3))
    cv.hline(28, 35, 24, c("wood", 0))
    cv.rect(36, 24, 37, 25, c("cream", 5))  # white ration lot label

    # Upper MRE carton resting slightly offset in 3/4 perspective (x=27..38, y=17..23)
    # 3/4 Top Flap (y=17..19)
    cv.box(27, 17, 38, 19, c("cedar", 1), c("cedar", 0), c("cedar", 0), c("tan", 5), c("tan", 4))
    cv.hline(28, 37, 18, c("cream", 5))  # center sealing tape strip
    # Front Face (y=20..23)
    cv.box(27, 20, 38, 23, c("tan", 5), c("cedar", 0), c("cedar", 0), c("cedar", 1), c("tan", 3))
    # Crisp dark "MRE" micro-stencil blocks across front
    cv.pset(29, 21, c("wood", 0))
    cv.pset(31, 21, c("wood", 0))
    cv.pset(33, 21, c("wood", 0))
    cv.pset(35, 21, c("moss", 1))


def _draw_tier3_geiger_and_first_aid_and_front_posts(cv: PixelCanvas) -> None:
    """
    Populate Upper 3/4 Shelf Plane (leaving clear visible horizontal steel deck around items!)
    with Yellow Geiger Counter Box + Wand Probe (left) & White/Red Cross First-Aid Kit (right),
    then finish Front Slotted-Angle Uprights.
    """
    c = cv.c

    # --- A. Left of Top Shelf: Yellow Geiger Counter Box & Clipped Probe Wand (x=8..24, y=3..12) ---
    # Drop shadow on galvanized top shelf plane
    cv.hline(8, 24, 13, c("steel", 2))

    # 3/4 Yellow Steel Top Lid (x=8..20, y=4..6) + Black Folded Carry Handle (y=3)
    cv.hline(12, 16, 3, c("kuro", 1))
    cv.pset(12, 4, c("kuro", 0))
    cv.pset(16, 4, c("kuro", 0))
    cv.box(8, 4, 20, 6, c("yellow", 0), c("yellow", 0), c("yellow", 0), c("yellow", 5), c("yellow", 4))
    cv.hline(9, 19, 5, c("yellow", 5))
    cv.pset(10, 5, c("red", 4))  # top rotary range switch

    # Front Yellow Instrument Face (x=8..20, y=7..12)
    cv.box(8, 7, 20, 12, c("yellow", 5), c("yellow", 0), c("yellow", 0), c("yellow", 0), c("yellow", 3))
    # Recessed backlit analog radiation meter dial (x=10..15, y=8..10)
    cv.rect(10, 8, 15, 10, c("cream", 6))
    cv.pset(14, 8, c("red", 4))
    cv.pset(15, 8, c("red", 4))
    cv.pset(12, 10, c("kuro", 0))
    cv.pset(13, 9, c("red", 3))
    # Speaker clicks grille & radiation hazard dot on right of Geiger face
    cv.pset(17, 8, c("kuro", 0))
    cv.pset(18, 8, c("kuro", 0))
    cv.pset(17, 10, c("kuro", 1))
    cv.pset(18, 10, c("orange", 4))
    cv.hline(9, 19, 11, c("yellow", 2))

    # Coiled black cable + cylindrical silver Geiger wand probe resting on shelf (x=21..24, y=7..12)
    cv.pset(21, 10, c("kuro", 0))
    cv.pset(21, 11, c("kuro", 2))
    cv.pset(22, 12, c("kuro", 0))
    cv.vline(23, 7, 11, c("steel", 6))
    cv.vline(24, 7, 11, c("steel", 2))
    cv.hline(23, 24, 6, c("kuro", 1))
    cv.hline(23, 24, 12, c("kuro", 1))

    # --- B. Right of Top Shelf: White-and-Red Cross Metal First-Aid Kit (x=27..39, y=1..12) ---
    cv.hline(27, 39, 13, c("steel", 2))

    # Chrome/gunmetal top handle (x=31..35, y=1..2)
    cv.hline(31, 35, 1, c("steel", 2))
    cv.pset(31, 2, c("steel", 1))
    cv.pset(35, 2, c("steel", 1))

    # 3/4 Enameled White Top Lid (x=27..39, y=2..5)
    cv.box(27, 2, 39, 5, c("coolwhite", 0), c("coolwhite", 0), c("coolwhite", 0), c("white", 6), c("white", 5))
    cv.hline(28, 36, 3, c("white", 6))
    # Two chrome latches along lid seam (y=5)
    cv.pset(29, 5, c("steel", 4))
    cv.pset(37, 5, c("steel", 4))

    # White Metal Front Case Face + Bold 5x5 Emerald Medical Cross (x=27..39, y=6..12)
    cv.box(27, 6, 39, 12, c("coolwhite", 3), c("coolwhite", 0), c("coolwhite", 0), c("coolwhite", 0), c("white", 6))
    cv.vline(38, 7, 11, c("coolwhite", 3))
    cv.hline(28, 38, 11, c("coolwhite", 4))
    # Crisp 5x5 Emerald Medical Cross centered at (33, 9)
    cv.hline(31, 35, 9, c("green", 3))
    cv.vline(33, 7, 11, c("green", 3))
    cv.pset(33, 8, c("green", 4))
    cv.pset(32, 9, c("green", 4))
    cv.pset(33, 11, c("green", 2))
    cv.pset(35, 9, c("green", 2))

    # --- C. Front Slotted-Angle Steel Uprights (x=4..6 left, x=41..43 right, y=7..45) ---
    for y in range(7, 46):
        slot = (y % 3 == 0)
        # Front-left slotted L-angle upright
        cv.pset(4, y, c("steel", 0))
        cv.pset(5, y, c("kuro", 1) if slot else c("steel", 5))
        cv.pset(6, y, c("steel", 2))

        # Front-right slotted L-angle upright
        cv.pset(41, y, c("steel", 4))
        cv.pset(42, y, c("kuro", 1) if slot else c("steel", 2))
        cv.pset(43, y, c("steel", 0))

    # Top end-caps & bolted rubberized steel base plates on front uprights
    cv.hline(4, 6, 7, c("steel", 6))
    cv.pset(4, 7, c("steel", 0))
    cv.hline(41, 43, 7, c("steel", 5))
    cv.pset(43, 7, c("steel", 0))

    cv.rect(3, 44, 6, 45, c("kuro", 1))
    cv.hline(3, 6, 45, c("kuro", 0))
    cv.pset(4, 44, c("steel", 5))
    cv.rect(41, 44, 44, 45, c("kuro", 1))
    cv.hline(41, 44, 45, c("kuro", 0))
    cv.pset(42, 44, c("steel", 4))


def build_ration_shelf(ramps: dict[str, list[RGBA]]) -> PixelCanvas:
    cv = PixelCanvas(48, 48, ramps)
    _draw_shelf_frame_and_decks(cv)
    _draw_tier1_water_jugs_and_mre_case(cv)
    _draw_tier2_soup_cans_and_mres(cv)
    _draw_tier3_geiger_and_first_aid_and_front_posts(cv)
    return cv


# =============================================================================
# CLI Entry Point — Generates all 4 Gold Standard G46 Wasteland Interiors B PNGs
# =============================================================================
BUILDERS = [
    ("wl-w12-in-decon-shower.png", build_decon_shower),
    ("wl-w12-in-ham-radio-desk.png", build_ham_radio_desk),
    ("wl-w12-in-bunk-bed-iron.png", build_bunk_bed_iron),
    ("wl-w12-in-ration-shelf.png", build_ration_shelf),
]


def main() -> int:
    repo_root = Path(__file__).resolve().parents[3]
    default_palette = repo_root / "harness" / "object-gen-v2" / "palettes" / "wasteland-ruins.json"
    default_out = repo_root / "tiledata" / "wasteland-ruins" / "ogv2-w12" / "_stage_g46"

    ap = argparse.ArgumentParser(description="Generate G46 Wasteland-Ruins Interiors B (4 Gold PNGs)")
    ap.add_argument("--palette", type=Path, default=default_palette, help="Path to wasteland-ruins.json")
    ap.add_argument("--out-dir", type=Path, default=default_out, help="Staging output directory")
    ap.add_argument("--also-x4", action="store_true", help="Also emit *-x4.png previews")
    args = ap.parse_args()

    ramps = load_fable_ramps(args.palette)
    args.out_dir.mkdir(parents=True, exist_ok=True)

    for filename, fn in BUILDERS:
        canvas = fn(ramps)
        out_path = args.out_dir / filename
        canvas.save(out_path, also_x4=args.also_x4)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
