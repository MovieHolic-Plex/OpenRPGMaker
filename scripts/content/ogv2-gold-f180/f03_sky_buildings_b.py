#!/usr/bin/env python3
"""Gold Standard F03 generator for sky-island Signature Buildings B (ogv2-f180).

Produces ONLY these 4 handcrafted 3/4 pixel-art hero buildings locked 100% to sky-island.json:
  1. si-f18-bld-star-observatory.png    (7x8 tiles = 112x128 px) — signSlot (2, 4, 3, 1)
  2. si-f18-bld-crystal-apothecary.png  (6x6 tiles =  96x96  px) — signSlot (1, 3, 4, 1)
  3. si-f18-bld-sky-merchant-bazaar.png (6x6 tiles =  96x96  px) — signSlot (1, 2, 4, 1)
  4. si-f18-bld-wind-cottage-a.png      (5x5 tiles =  80x80  px) — residential cottage

Art & Engineering Standards:
  - Strict 3/4 top-down perspective (35-48% visible roof/dome/terrace top plane)
  - Material-colored [0] ramp contours (ZERO #000000 pixels anywhere)
  - Strict palette lock (pv=0) & binary alpha 0/255 (av=0) against palettes/sky-island.json
  - Signboard Rule (방식 1): ZERO text/letters anywhere; crisp high-contrast pixel-art
    pictogram emblems inside framed signboards aligned cleanly to tile-grid signSlots.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Mapping, Sequence

from PIL import Image

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _hex_to_rgba(hx: str) -> Color:
    s = hx.strip().lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


class PaletteBank:
    """Locked ramp lookup backed strictly by sky-island.json."""

    def __init__(self, palette_path: Path) -> None:
        raw = json.loads(palette_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[Color]] = {
            name: [_hex_to_rgba(hx) for hx in cols]
            for name, cols in raw["ramps"].items()
        }
        self.allowed_rgb: set[tuple[int, int, int]] = {
            (c[0], c[1], c[2]) for cols in self.ramps.values() for c in cols
        }

    def c(self, ramp: str, idx: int) -> Color:
        arr = self.ramps[ramp]
        if idx < 0:
            return arr[0]
        if idx >= len(arr):
            return arr[-1]
        return arr[idx]


class PixelCanvas:
    """Deterministic binary-alpha pixel canvas with crisp 3/4 architectural helpers."""

    def __init__(self, width: int, height: int, pal: PaletteBank) -> None:
        self.w = width
        self.h = height
        self.pal = pal
        self.img = Image.new("RGBA", (width, height), TRANSPARENT)
        self.px_access = self.img.load()

    def c(self, ramp: str, idx: int) -> Color:
        return self.pal.c(ramp, idx)

    def px(self, x: int, y: int, col: Color | None) -> None:
        if col is None:
            return
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = col

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px_access[x, y]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, col: Color) -> None:
        if not (0 <= y < self.h):
            return
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        for x in range(max(0, xa), min(self.w - 1, xb) + 1):
            self.px_access[x, y] = col

    def vline(self, x: int, y0: int, y1: int, col: Color) -> None:
        if not (0 <= x < self.w):
            return
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            self.px_access[x, y] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            for x in range(max(0, xa), min(self.w - 1, xb) + 1):
                self.px_access[x, y] = col

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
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
        fill: Color,
        top_left: Color,
        bot_right: Color,
        outline: Color | None = None,
    ) -> None:
        if outline is not None:
            self.rect(x0, y0, x1, y1, outline)
            ix0, iy0, ix1, iy1 = x0 + 1, y0 + 1, x1 - 1, y1 - 1
        else:
            ix0, iy0, ix1, iy1 = x0, y0, x1, y1
        if ix0 <= ix1 and iy0 <= iy1:
            self.rect(ix0, iy0, ix1, iy1, fill)
            self.hline(ix0, ix1, iy0, top_left)
            self.vline(ix0, iy0, iy1, top_left)
            self.hline(ix0, ix1, iy1, bot_right)
            self.vline(ix1, iy0, iy1, bot_right)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def disc(self, cx: float, cy: float, rx: float, ry: float, col: Color) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            dy = (y - cy) / max(0.5, ry)
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                if dx * dx + dy * dy <= 1.0:
                    self.px_access[x, y] = col

    def stamp(
        self,
        ox: int,
        oy: int,
        rows: Sequence[str],
        cmap: Mapping[str, Color | None],
    ) -> None:
        for dy, row in enumerate(rows):
            y = oy + dy
            if not (0 <= y < self.h):
                continue
            for dx, ch in enumerate(row):
                if ch in (".", " "):
                    continue
                col = cmap.get(ch)
                if col is not None:
                    self.px(ox + dx, y, col)

    def outline_transparent(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        col: Color,
    ) -> None:
        """Add a crisp 4-neighbor material contour around opaque pixels in [x0..x1, y0..y1]."""
        to_paint: list[tuple[int, int]] = []
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                if self.px_access[x, y][3] != 0:
                    continue
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= nx < self.w and 0 <= ny < self.h and self.px_access[nx, ny][3] == 255:
                        to_paint.append((x, y))
                        break
        for x, y in to_paint:
            self.px_access[x, y] = col

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.img.save(path, format="PNG")


def _hash2(x: int, y: int, seed: int = 0) -> int:
    n = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    n = ((n >> 13) ^ n) * 1274126177
    return (n ^ (n >> 16)) & 0xFFFF


# ==============================================================================
# 1. si-f18-bld-star-observatory.png (7x8 tiles = 112x128 px)
#    Celestial Brass-Dome Observatory — rotating copper-patina slit dome with
#    protruding brass refractor telescope, white marble rotunda & balustrade,
#    and Crescent Moon & Star-Astrolabe Pictogram inside signSlot (2, 4, 3, 1).
# ==============================================================================
def build_star_observatory(pal: PaletteBank) -> PixelCanvas:
    cv = PixelCanvas(112, 128, pal)
    c = cv.c

    # --- A. Grounded Contact Shadow & Curved Semicircular Plinth Base ---
    cv.disc(57.5, 118.5, 49.0, 8.2, c("stone", 0))
    cv.disc(56.0, 117.5, 47.5, 7.2, c("stone", 1))
    cv.rect(8, 112, 104, 119, c("stone", 0))
    cv.rect(9, 111, 102, 117, c("stone", 1))

    # --- B. 3/4 Cylindrical White-Marble Rotunda Drum (y=58..119, x=11..100) ---
    cx = 55.5
    drum_rx = 44.5
    for y in range(58, 120):
        for x in range(11, 101):
            nx = (x - cx) / drum_rx
            if abs(nx) > 1.0:
                continue
            y_bot = 114 + int(round(4.8 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            if y > y_bot:
                continue

            # Outer contour of curved marble drum in stone[0]
            if abs(nx) > 0.965 or y == y_bot:
                cv.px(x, y, c("stone", 0))
                continue
            if y == y_bot - 1:
                cv.px(x, y, c("stone", 2) if nx < 0.2 else c("stone", 1))
                continue

            # Cylindrical top-left sky daylight shading + ashlar marble courses
            course_y = (y - 60) % 7
            joint_x = ((x + (7 if ((y - 60) // 7) % 2 else 0)) % 13) == 0
            is_mortar = (course_y == 0) or joint_x
            dist_lit = abs(nx + 0.36)
            hval = _hash2(x // 2, y // 2, 17) % 9

            if dist_lit < 0.22:
                col = c("white", 4) if is_mortar else (c("white", 6) if hval < 6 else c("white", 5))
            elif nx < 0.12:
                col = c("white", 3) if is_mortar else (c("white", 5) if hval < 4 else c("white", 4))
            elif nx < 0.48:
                col = c("coolwhite", 2) if is_mortar else c("coolwhite", 4 if hval < 5 else 3)
            elif nx < 0.78:
                col = c("coolwhite", 1) if is_mortar else c("coolwhite", 2 if hval < 6 else 3)
            else:
                col = c("stone", 1) if is_mortar else c("coolwhite", 0 if nx > 0.88 else 1)

            # Deep overhang shadow right under observation gallery cornice (y=58..62)
            if y <= 60:
                col = c("stone", 1) if nx > 0.3 else c("coolwhite", 1)
            elif y <= 62:
                col = c("coolwhite", 1) if nx > 0.25 else c("coolwhite", 2)

            cv.px(x, y, col)

    # Carved Celestial Triglyph & Star-Metope Frieze Band under Gallery Cornice (y=61..63)
    for fx in range(18, 93, 6):
        if 32 <= fx <= 78:
            continue
        cv.px(fx, 62, c("orange", 3 if fx < 56 else 2))
        cv.px(fx + 1, 62, c("yellow", 4 if fx < 56 else 3))

    # Lower rusticated sky-stone plinth band along curved drum base
    for x in range(12, 100):
        nx = (x - cx) / drum_rx
        if abs(nx) > 0.96:
            continue
        yb = 114 + int(round(4.8 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        for dy in range(0, 6):
            yy = yb - dy
            if dy == 0:
                cv.px(x, yy, c("stone", 0))
            elif dy == 5:
                cv.px(x, yy, c("white", 5) if nx < 0.15 else c("coolwhite", 2))
            else:
                mortar = (x % 8 == 0) or (dy == 2)
                if nx < -0.1:
                    cv.px(x, yy, c("stone", 3) if mortar else c("stone", 5))
                elif nx < 0.4:
                    cv.px(x, yy, c("stone", 2) if mortar else c("stone", 4))
                else:
                    cv.px(x, yy, c("stone", 1) if mortar else c("stone", 2))

    # --- C. Fluted Celestial Pilasters & Gilded Capitals ---
    pilasters = [
        (13, 17, 114, True),
        (28, 32, 117, True),
        (79, 83, 117, False),
        (94, 98, 114, False),
    ]
    for px0, px1, py_bot, sunlit in pilasters:
        for y in range(63, py_bot):
            cv.px(px0, y, c("coolwhite", 1) if sunlit else c("stone", 1))
            cv.px(px0 + 1, y, c("white", 6) if sunlit else c("coolwhite", 3))
            cv.px(px0 + 2, y, c("coolwhite", 3) if sunlit else c("coolwhite", 1))
            cv.px(px0 + 3, y, c("white", 5) if sunlit else c("coolwhite", 2))
            cv.px(px1, y, c("stone", 1) if sunlit else c("stone", 0))
        # Gilded Corinthian-star capital (y=61..65)
        cv.rect(px0 - 1, 61, px1 + 1, 62, c("orange", 2 if not sunlit else 3))
        cv.hline(px0 - 1, px1 + 1, 61, c("yellow", 5) if sunlit else c("orange", 4))
        cv.rect(px0, 63, px1, 64, c("orange", 4 if sunlit else 2))
        cv.px((px0 + px1) // 2, 63, c("yellow", 5))
        cv.hline(px0, px1, 65, c("orange", 1))
        # Moulded Attic base
        cv.rect(px0 - 1, py_bot - 3, px1 + 1, py_bot - 1, c("white", 5 if sunlit else 2))
        cv.hline(px0 - 1, px1 + 1, py_bot - 3, c("white", 6 if sunlit else 4))
        cv.hline(px0 - 1, px1 + 1, py_bot, c("stone", 0))

    # --- D. Left & Right Arched Celestial Stained-Glass Lancet Windows (y=69..108) ---
    for wx0, wx1, sunlit in [(19, 26, True), (85, 92, False)]:
        wcx = (wx0 + wx1) / 2.0
        for y in range(69, 106):
            for x in range(wx0 - 1, wx1 + 2):
                if y < 75:
                    dx = (x - wcx) / 4.8
                    dy = (y - 75.0) / 5.6
                    d2 = dx * dx + dy * dy
                    if d2 > 1.08:
                        continue
                    if d2 > 0.72:
                        cv.px(x, y, c("white", 5 if sunlit else 2))
                        continue
                elif x in (wx0 - 1, wx1 + 1):
                    cv.px(x, y, c("white", 5) if (x == wx0 - 1 and sunlit) else c("coolwhite", 1))
                    continue

                if x in (wx0, wx1) or y == 105:
                    cv.px(x, y, c("stone", 0))
                elif y in (83, 94) or x == int(wcx):
                    cv.px(x, y, c("orange", 3 if sunlit else 2))
                else:
                    diag = (x - wx0) + (y - 72)
                    if diag in (4, 5, 15):
                        cv.px(x, y, c("glass", 5 if sunlit else 4))
                    elif (x + y * 3) % 13 == 0 and y < 92:
                        cv.px(x, y, c("yellow", 5))
                    elif y < 83:
                        cv.px(x, y, c("navy", 2 if sunlit else 1))
                    elif y < 94:
                        cv.px(x, y, c("glass", 3 if sunlit else 2))
                    else:
                        cv.px(x, y, c("glass", 2 if sunlit else 1))
        # Arch keystone + projecting carved window sill + corbels
        cv.rect(int(wcx) - 1, 68, int(wcx) + 1, 70, c("orange", 4 if sunlit else 3))
        cv.rect(wx0 - 2, 106, wx1 + 2, 107, c("white", 6 if sunlit else 3))
        cv.hline(wx0 - 2, wx1 + 2, 108, c("stone", 1))
        cv.px(wx0 - 1, 109, c("stone", 2))
        cv.px(wx1 + 1, 109, c("stone", 1))

    # --- E. Rotating Verdigris Copper-Patina Slit Dome (y=8..52, x=15..96) ---
    dome_cx = 55.5
    dome_cy = 50.0
    dome_rx = 38.5
    dome_ry = 40.5
    for y in range(9, 51):
        for x in range(15, 97):
            nx = (x - dome_cx) / dome_rx
            ny = (y - dome_cy) / dome_ry
            r2 = nx * nx + ny * ny
            if r2 > 1.0:
                continue
            nz = math.sqrt(max(0.0, 1.0 - r2))

            if r2 > 0.935:
                cv.px(x, y, c("teal", 0))
                continue

            ndotl = max(0.0, -0.48 * nx - 0.56 * ny + 0.67 * nz)
            ring_band = (y - 10) % 7 == 0
            patina_var = _hash2(x // 2, y // 2, 91) % 7

            if ring_band:
                idx = max(0, min(4, int(ndotl * 4.6) - 1))
                col = c("teal", idx)
                # Subtle copper rivet glint along ring seams
                if x % 6 == 0 and ndotl > 0.45:
                    col = c("teal", min(5, idx + 2))
            else:
                if ndotl > 0.84:
                    col = c("teal", 5 if patina_var < 5 else 4)
                elif ndotl > 0.66:
                    col = c("teal", 4 if patina_var < 5 else 3)
                elif ndotl > 0.46:
                    col = c("teal", 3 if patina_var < 5 else 2)
                elif ndotl > 0.27:
                    col = c("teal", 2 if patina_var < 4 else 1)
                else:
                    col = c("foliage", 1) if patina_var == 0 else c("teal", 1 if ndotl > 0.14 else 0)
            cv.px(x, y, col)

    # Curved Brass Meridian Ribs across the copper dome
    for lon_deg in (-62, -32, -4, 52):
        lon = math.radians(lon_deg)
        for deg in range(4, 89, 2):
            lat = math.radians(deg)
            rx_pt = dome_cx + dome_rx * math.cos(lat) * math.sin(lon)
            ry_pt = dome_cy - dome_ry * math.sin(lat)
            ix, iy = int(round(rx_pt)), int(round(ry_pt))
            if 10 <= iy <= 49:
                lit_rib = lon_deg < 10 and iy < 38
                cv.px(ix, iy, c("yellow", 4) if lit_rib else c("orange", 3 if lon_deg < 25 else 2))
                cv.px(ix + 1, iy, c("orange", 1))

    # Open Starlit Observation Shutter Slit (angled upper-right on dome, x=55..83, y=13..49)
    for y in range(13, 50):
        t = (y - 13) / 36.0
        slit_cx = 56.5 + t * 15.5
        half_w = 4.2 + t * 2.8
        lx = int(round(slit_cx - half_w))
        rx_s = int(round(slit_cx + half_w))
        for x in range(lx - 2, rx_s + 3):
            nx = (x - dome_cx) / dome_rx
            ny = (y - dome_cy) / dome_ry
            if nx * nx + ny * ny > 0.96:
                continue
            if x in (lx - 2, rx_s + 2):
                cv.px(x, y, c("orange", 0))
            elif x == lx - 1:
                cv.px(x, y, c("yellow", 4) if y < 34 else c("orange", 4))
            elif x == rx_s + 1:
                cv.px(x, y, c("orange", 3 if y < 32 else 2))
            else:
                if y % 8 == 0:
                    cv.px(x, y, c("navy", 1))
                elif (x * 7 + y * 11) % 29 == 0:
                    cv.px(x, y, c("glass", 5))
                else:
                    cv.px(x, y, c("ink", 0 if x < slit_cx else 1))

    # Crown Armillary Sphere Finial atop Dome Apex (x=49..62, y=0..10) with crisp bronze contour!
    armillary_rows = [
        "....DDDD....",
        "...DYYYYD...",
        "..DYO..OYD..",
        ".DY.OCCO.YD.",
        ".DYO.CC.OYD.",
        "..DYOOOOYD..",
        "...DYYYYD...",
        "....DOOD....",
        "..DOOOOOOD..",
        "..DYYYYYYD..",
    ]
    cv.stamp(
        50,
        0,
        armillary_rows,
        {
            "Y": c("yellow", 5),
            "O": c("orange", 4),
            "D": c("orange", 0),
            "C": c("glass", 6),
        },
    )

    # --- F. Protruding Stepped Brass Refractor Telescope (from slit (61,34) -> sky (98,6)) ---
    # Heavy brass trunnion cradle, elevation gear arc & counterweight inside slit
    cv.disc(62.0, 35.5, 6.2, 5.2, c("orange", 0))
    cv.disc(62.0, 35.0, 4.8, 3.8, c("orange", 3))
    cv.frame(60, 33, 64, 37, c("yellow", 4))
    cv.px(61, 34, c("yellow", 5))

    ux, uy = (95.0 - 61.0), (9.0 - 34.0)
    ulen = math.hypot(ux, uy)
    ux /= ulen
    uy /= ulen
    px_n, py_n = -uy, ux

    for step_i in range(0, int(ulen * 2) + 6):
        s = step_i * 0.5
        if s < 12.0:
            rad = 3.2
        elif s < 27.0:
            rad = 4.0
        elif s < 35.5:
            rad = 4.8
        else:
            rad = 5.2
        is_collar = abs(s - 12.0) < 0.9 or abs(s - 27.0) < 0.9 or abs(s - 35.0) < 0.9

        for off_i in range(-12, 13):
            off = off_i * 0.5
            if abs(off) > rad:
                continue
            tx = int(round(61.0 + ux * s + px_n * off))
            ty = int(round(34.0 + uy * s + py_n * off))
            if abs(off) >= rad - 0.65:
                cv.px(tx, ty, c("orange", 0))
            elif is_collar:
                cv.px(tx, ty, c("yellow", 5) if off < 0 else c("orange", 3))
            else:
                if off < -rad * 0.35:
                    cv.px(tx, ty, c("yellow", 5))
                elif off < 0.4:
                    cv.px(tx, ty, c("orange", 4))
                elif off < rad * 0.55:
                    cv.px(tx, ty, c("orange", 3))
                else:
                    cv.px(tx, ty, c("orange", 1))

    # Glowing Sky-Glass Objective Lens at end of Refractor Dew Shield (center ~ 95, 9)
    for dy in range(-5, 6):
        for dx in range(-4, 5):
            r2 = (dx * dx) / 11.5 + (dy * dy) / 18.5
            if r2 <= 1.08:
                lx, ly = 95 + dx, 9 + dy
                if r2 > 0.80:
                    cv.px(lx, ly, c("orange", 0))
                elif r2 > 0.62:
                    cv.px(lx, ly, c("orange", 3))
                elif dx <= -1 and dy <= -1:
                    cv.px(lx, ly, c("white", 6))
                elif dx + dy <= 1:
                    cv.px(lx, ly, c("glass", 6))
                elif dx + dy <= 3:
                    cv.px(lx, ly, c("glass", 4))
                else:
                    cv.px(lx, ly, c("glass", 2))

    # Parallel miniature brass finder-scope with dark bronze top edge
    cv.line(65, 25, 83, 11, c("orange", 0))
    cv.line(66, 25, 83, 12, c("yellow", 5))
    cv.line(67, 26, 84, 13, c("orange", 3))
    cv.px(84, 12, c("glass", 6))
    cv.px(85, 12, c("orange", 0))
    cv.line(70, 24, 72, 27, c("orange", 1))
    cv.line(79, 17, 81, 20, c("orange", 1))

    # --- G. Riveted Brass Equatorial Ring & 3/4 Marble Observation Balustrade (y=46..60) ---
    for x in range(16, 96):
        nx = (x - dome_cx) / 40.0
        y_arc = 48 + int(round(2.6 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        cv.px(x, y_arc - 2, c("orange", 0))
        cv.px(x, y_arc - 1, c("yellow", 5) if nx < 0.1 else c("orange", 4))
        cv.px(x, y_arc, c("orange", 3 if nx < 0.25 else 2))
        if x % 4 == 0:
            cv.px(x, y_arc, c("orange", 1))
        cv.px(x, y_arc + 1, c("orange", 0))

    # 3/4 Observation Terrace Floor & Carved White-Marble Balustrade (x=7..104, y=50..60)
    cv.rect(9, 51, 102, 54, c("coolwhite", 3))
    cv.hline(9, 102, 51, c("white", 5))
    cv.bevel_box(7, 52, 104, 54, c("white", 5), c("white", 6), c("coolwhite", 2), c("stone", 0))
    cv.rect(8, 55, 103, 57, c("stone", 1))
    for bx in range(11, 101, 4):
        lit_b = bx < 64
        cv.vline(bx, 55, 57, c("white", 6 if lit_b else 4))
        cv.vline(bx + 1, 55, 57, c("coolwhite", 3 if lit_b else 1))
    cv.bevel_box(6, 58, 105, 60, c("white", 4), c("white", 6), c("coolwhite", 1), c("stone", 0))

    # Corner Marble Piers + Glowing Cyan Aether-Orb Beacons
    for px0, sunlit in [(7, True), (99, False)]:
        cv.bevel_box(px0, 48, px0 + 5, 58, c("white", 5 if sunlit else 3), c("white", 6), c("coolwhite", 1), c("stone", 0))
        cv.disc(px0 + 2.5, 45.0, 2.8, 2.8, c("teal", 0))
        cv.disc(px0 + 2.5, 45.0, 2.0, 2.0, c("glass", 5 if sunlit else 4))
        cv.px(px0 + 2, 44, c("white", 6))
        cv.hline(px0 + 1, px0 + 4, 47, c("orange", 4))

    # Brass Tripod Sighting Scope on Left Observation Terrace (x=15..23, y=41..51, crisp contour)
    tripod_scope = [
        ".....DDD.",
        "..DDDYOCD",
        ".DYYYYODD",
        "..DDDDD..",
        "....DO...",
        "...DOOD..",
        "..DO..OD.",
    ]
    cv.stamp(
        15,
        44,
        tripod_scope,
        {
            "D": c("orange", 0),
            "O": c("orange", 3),
            "Y": c("yellow", 5),
            "C": c("glass", 6),
        },
    )

    # --- H. Signboard Slot: signSlot = {"dx": 2, "dy": 4, "w": 3, "h": 1} -> x=32..79, y=64..79 ---
    # Ornate Celestial Brass Plaque with Crescent Moon + Star + Astrolabe Ring Pictogram (ZERO TEXT!)
    cv.rect(33, 64, 78, 79, c("orange", 0))
    cv.bevel_box(34, 65, 77, 78, c("navy", 0), c("yellow", 5), c("orange", 2))
    cv.frame(35, 66, 76, 77, c("orange", 4))
    cv.rect(36, 67, 75, 76, c("navy", 0))
    cv.hline(36, 75, 67, c("ink", 0))
    cv.hline(36, 75, 76, c("navy", 1))
    for rx_c, ry_c in [(35, 66), (76, 66), (35, 77), (76, 77)]:
        cv.px(rx_c, ry_c, c("yellow", 5))
    # Carved marble corbel brackets supporting signboard at bottom corners
    for bx_s in (35, 74):
        cv.rect(bx_s, 79, bx_s + 2, 80, c("white", 5 if bx_s < 55 else 3))
        cv.px(bx_s + 1, 81, c("stone", 2))

    astro_pictogram = [
        "...YYYY.........W........OOOO...",
        "..YYOO..........W.......OO..OO..",
        ".YYO....C.......W......OO.YY.OO.",
        ".YYO.........WWWWWWW...O.YCCY.O.",
        ".YYO............W......O.YCCY.O.",
        ".YYO....Y.......W......OO.YY.OO.",
        "..YYOO..........W.......OO..OO..",
        "...YYYY.........W........OOOO...",
    ]
    cv.stamp(
        39,
        68,
        astro_pictogram,
        {
            "Y": c("yellow", 5),
            "O": c("orange", 4),
            "W": c("white", 6),
            "C": c("glass", 6),
        },
    )
    cv.px(55, 71, c("glass", 6))
    cv.px(54, 70, c("yellow", 4))
    cv.px(56, 70, c("yellow", 4))
    cv.px(54, 72, c("yellow", 4))
    cv.px(56, 72, c("yellow", 4))

    # --- I. Grand Arched Observatory Portal (x=37..74, y=81..120, centered on x=55.5) ---
    # Spandrel carved celestial star medallions at upper corners of portal bay
    for sx_m in (38, 71):
        cv.frame(sx_m, 82, sx_m + 2, 84, c("coolwhite", 2))
        cv.px(sx_m + 1, 83, c("orange", 4))

    pcx = 55.5
    for y in range(81, 120):
        for x in range(37, 75):
            if y < 95:
                dx = (x - pcx) / 18.5
                dy = (y - 95.0) / 14.0
                r2 = dx * dx + dy * dy
                if r2 > 1.04:
                    continue
                if r2 > 0.88:
                    cv.px(x, y, c("stone", 0))
                elif r2 > 0.66:
                    voussoir = int((math.atan2(dy, dx) + 3.14) * 9.0) % 2 == 0
                    cv.px(x, y, c("white", 6 if (x < pcx and voussoir) else 4))
                elif r2 > 0.54:
                    cv.px(x, y, c("orange", 4 if x < pcx else 2))
                else:
                    cv.px(x, y, c("navy", 1 if (x + y) % 5 else 2))
            else:
                if x in (37, 74):
                    cv.px(x, y, c("stone", 0))
                elif 38 <= x <= 41:
                    cv.px(x, y, c("white", 6 if x == 39 else 4))
                elif 70 <= x <= 73:
                    cv.px(x, y, c("coolwhite", 3 if x == 71 else 2))
                elif x in (42, 69):
                    cv.px(x, y, c("wood", 0))
                else:
                    if x in (55, 56):
                        cv.px(x, y, c("darkwood", 0))
                    elif y == 95:
                        cv.px(x, y, c("orange", 3))
                    else:
                        in_panel = (45 <= x <= 53 or 58 <= x <= 66) and (
                            98 <= y <= 106 or 109 <= y <= 117
                        )
                        if in_panel:
                            if x in (45, 58) or y in (98, 109):
                                cv.px(x, y, c("wood", 1))
                            elif x in (53, 66) or y in (106, 117):
                                cv.px(x, y, c("wood", 4))
                            else:
                                cv.px(x, y, c("wood", 2 if x > 56 else 3))
                        else:
                            cv.px(x, y, c("cedar", 2 if x < 56 else 1))

    # Golden Sun-and-Orbit Relief in Tympanum Lunette + Brass Door Hardware + Keystone
    cv.rect(54, 81, 57, 85, c("orange", 4))
    cv.hline(54, 57, 81, c("yellow", 5))
    cv.disc(55.5, 91.0, 3.2, 2.6, c("orange", 4))
    cv.disc(55.5, 91.0, 1.6, 1.6, c("yellow", 5))
    cv.hline(48, 63, 91, c("orange", 3))
    cv.hline(43, 68, 95, c("orange", 4))
    cv.frame(50, 106, 52, 108, c("yellow", 5))
    cv.frame(59, 106, 61, 108, c("orange", 4))

    # --- J. Semicircular 3-Step White-Marble Entrance Stair & Brass Bollards (y=118..126) ---
    for step_idx, (sx0, sx1, sy) in enumerate([(35, 76, 119), (32, 79, 121), (29, 82, 123)]):
        cv.hline(sx0, sx1, sy, c("white", 6 if step_idx == 0 else 5))
        cv.hline(sx0, sx1, sy + 1, c("coolwhite", 2))
        cv.px(sx0 - 1, sy, c("stone", 0))
        cv.px(sx1 + 1, sy, c("stone", 0))
    cv.hline(29, 82, 125, c("stone", 0))
    cv.hline(31, 84, 126, c("stone", 1))

    for bx, sunlit in [(31, True), (76, False)]:
        cv.bevel_box(bx, 116, bx + 4, 123, c("white", 5 if sunlit else 3), c("white", 6), c("coolwhite", 1), c("stone", 0))
        cv.disc(bx + 2.0, 113.5, 2.4, 2.4, c("orange", 0))
        cv.disc(bx + 2.0, 113.5, 1.6, 1.6, c("glass", 5 if sunlit else 4))
        cv.px(bx + 1, 113, c("white", 6))
        cv.hline(bx + 1, bx + 3, 115, c("orange", 4))

    return cv


# ==============================================================================
# 2. si-f18-bld-crystal-apothecary.png (6x6 tiles = 96x96 px)
#    Aether-Crystal Apothecary Shop — azure tile Mansard/gable roof, copper alembic
#    chimney, central crystal dormer, bay window displaying glowing cyan/emerald/ruby
#    potion flasks, and Potion Flask & Feather-Leaf Pictogram at signSlot (1, 3, 4, 1).
# ==============================================================================
def build_crystal_apothecary(pal: PaletteBank) -> PixelCanvas:
    cv = PixelCanvas(96, 96, pal)
    c = cv.c

    # --- A. Grounded Contact Shadow & Sky-Stone Foundation Plinth ---
    cv.rect(7, 90, 92, 94, c("stone", 0))
    cv.rect(8, 91, 93, 95, c("stone", 1))
    cv.bevel_box(6, 86, 89, 92, c("stone", 3), c("stone", 5), c("stone", 1), c("stone", 0))
    for mx in range(14, 86, 9):
        cv.vline(mx, 87, 91, c("stone", 2))

    # --- B. 1F Carved Sky-Limestone & Cedar Timber Wall Body (y=46..87, x=7..88) ---
    for y in range(46, 87):
        for x in range(7, 89):
            if x in (7, 88):
                cv.px(x, y, c("stone", 0))
                continue
            if 8 <= x <= 10:
                cv.px(x, y, c("cedar", 4 if x == 9 else 2))
                continue
            if 85 <= x <= 87:
                cv.px(x, y, c("cedar", 2 if x == 86 else 1))
                continue

            course = (y - 46) % 6 == 0
            joint = ((x + (5 if ((y - 46) // 6) % 2 else 0)) % 11) == 0
            sunlit = x < 54
            if y in (46, 47) or y in (63, 64):
                col = c("coolwhite", 1 if not sunlit else 2)
            elif course or joint:
                col = c("cream", 3 if sunlit else 2)
            else:
                hv = _hash2(x // 2, y // 2, 31) % 7
                if sunlit:
                    col = c("white", 5 if hv < 4 else 4)
                else:
                    col = c("coolwhite", 3 if hv < 4 else 2)
            cv.px(x, y, col)

    # Hanging Dried Sky-Herb Bundles under Left & Right Eaves (x=12..15, x=80..83, y=48..56)
    for hx_b, herb_col in [(12, c("foliage", 4)), (80, c("teal", 4))]:
        cv.vline(hx_b + 1, 48, 50, c("orange", 3))
        cv.rect(hx_b, 50, hx_b + 3, 54, c("foliage", 2))
        cv.vline(hx_b + 1, 50, 55, herb_col)
        cv.px(hx_b + 2, 55, c("pink", 4))

    # Vertical cedar timber framing pilasters flanking door (x=35..37, x=58..60)
    for tx in (35, 58):
        for y in range(63, 87):
            cv.px(tx, y, c("wood", 1))
            cv.px(tx + 1, y, c("cedar", 3 if tx < 50 else 2))
            cv.px(tx + 2, y, c("wood", 0))

    # --- C. Steep 3/4 Azure-Tile Mansard Roof + Copper Alembic Chimney (y=1..47, x=3..92) ---
    # Copper & Brass Alchemical Alembic Chimney on Left Roof Slope (x=13..22, y=2..23, crisp contour)
    cv.bevel_box(14, 9, 21, 23, c("orange", 3), c("yellow", 4), c("orange", 1), c("orange", 0))
    cv.disc(17.5, 7.5, 4.2, 3.2, c("teal", 0))
    cv.disc(17.5, 7.5, 3.2, 2.3, c("teal", 3))
    cv.px(16, 6, c("teal", 5))
    cv.bevel_box(15, 2, 20, 5, c("orange", 4), c("yellow", 5), c("orange", 2), c("orange", 0))
    # Outlined cyan aether vapor bubbles above alembic chimney
    cv.frame(19, 0, 21, 1, c("teal", 2))
    cv.px(20, 0, c("glass", 6))

    # Main 3/4 Mansard Azure-Glazed Tile Slope (y=10..45)
    for y in range(10, 46):
        t = (y - 10) / 35.0
        inset = int(round((1.0 - t) * 11.0))
        lx = 3 + inset
        rx_edge = 92 - inset
        for x in range(lx, rx_edge + 1):
            if x in (lx, rx_edge):
                cv.px(x, y, c("blue", 0))
                continue
            if x == lx + 1:
                cv.px(x, y, c("cedar", 4))
                continue
            if x == rx_edge - 1:
                cv.px(x, y, c("cedar", 2))
                continue

            if y == 10:
                cv.px(x, y, c("blue", 0))
                continue
            if y in (11, 12):
                cv.px(x, y, c("yellow", 5) if (y == 11 and x % 4 != 0) else c("orange", 3))
                continue
            if y == 13:
                cv.px(x, y, c("orange", 1))
                continue

            row_idx = (y - 14) // 5
            in_row = (y - 14) % 5
            stag = 3 if (row_idx % 2 == 1) else 0
            cell_x = (x + stag) % 6
            sunlit_slope = x < 50

            is_scallop_lip = (in_row == 4 and cell_x in (1, 2, 3, 4)) or (
                in_row in (2, 3) and cell_x == 0
            )
            if is_scallop_lip:
                col = c("blue", 1 if sunlit_slope else 0)
            elif in_row == 0:
                col = c("blue", 5 if sunlit_slope else 4)
            else:
                if sunlit_slope:
                    col = c("blue", 4 if cell_x in (1, 2) else 3)
                else:
                    col = c("blue", 3 if cell_x in (1, 2) else 2)
                if _hash2(x // 3, row_idx, 53) % 8 == 0:
                    col = c("kawara", 5 if sunlit_slope else 3)
            cv.px(x, y, col)

    # Molded Eave Cornice & Brass Dentil Trim (y=44..47)
    cv.hline(3, 92, 44, c("blue", 0))
    cv.bevel_box(3, 45, 92, 47, c("cedar", 3), c("cream", 5), c("wood", 1), c("wood", 0))
    for dx_e in range(7, 89, 6):
        cv.px(dx_e, 46, c("orange", 4 if dx_e < 50 else 3))

    # Right-Slope Brass-Framed Sky-Glass Skylight (x=66..81, y=20..35)
    for y in range(20, 36):
        sh = (y - 20) // 4
        sx0, sx1 = 66 + sh, 79 + sh
        for x in range(sx0, sx1 + 1):
            if y in (20, 35) or x in (sx0, sx1):
                cv.px(x, y, c("orange", 3 if y == 20 or x == sx0 else 1))
            elif x == (sx0 + sx1) // 2 or y == 27:
                cv.px(x, y, c("orange", 2))
            else:
                diag = (x - sx0) + (y - 20)
                if diag in (4, 5, 11):
                    cv.px(x, y, c("glass", 6))
                elif diag < 9:
                    cv.px(x, y, c("glass", 4))
                else:
                    cv.px(x, y, c("glass", 2))

    # Central Peaked Gable Dormer with Outlined Crystal Spire Finial (x=32..63, y=1..40)
    spire_rows = [
        "..DD..",
        ".DYYD.",
        ".DCCD.",
        "DCWWCD",
        ".DCCD.",
        ".DOOD.",
    ]
    cv.stamp(
        45,
        1,
        spire_rows,
        {
            "D": c("teal", 0),
            "Y": c("yellow", 5),
            "O": c("orange", 4),
            "C": c("glass", 6),
            "W": c("white", 6),
        },
    )

    # Dormer gable roof with carved cream-stone tympanum & brass rosette (y=7..23)
    for y in range(7, 24):
        hw = 2 + (y - 7)
        lx, rx_d = 47 - hw, 48 + hw
        for x in range(lx, rx_d + 1):
            dist_e = min(x - lx, rx_d - x)
            if dist_e == 0:
                cv.px(x, y, c("wood", 0))
            elif dist_e == 1:
                cv.px(x, y, c("cedar", 5 if x < 48 else 3))
            elif dist_e == 2:
                cv.px(x, y, c("orange", 4 if x < 48 else 2))
            else:
                shingle_r = (y + x) % 4 == 0
                if x < 48:
                    cv.px(x, y, c("blue", 5 if shingle_r else 4))
                else:
                    cv.px(x, y, c("blue", 3 if shingle_r else 2))

    # Dormer body & arched leaded window (x=37..58, y=21..39)
    cv.bevel_box(37, 21, 58, 39, c("white", 5), c("white", 6), c("coolwhite", 2), c("stone", 0))
    cv.rect(40, 23, 55, 36, c("glass", 0))
    cv.rect(41, 24, 54, 35, c("glass", 1))
    # Glowing cyan/emerald alchemical retort + ruby phial inside attic dormer
    cv.disc(46.5, 31.5, 3.0, 2.8, c("teal", 4))
    cv.disc(46.5, 31.5, 1.7, 1.7, c("glass", 6))
    cv.px(46, 30, c("white", 6))
    cv.line(47, 28, 51, 26, c("glass", 5))
    cv.rect(51, 31, 53, 34, c("pink", 4))
    cv.vline(47, 24, 35, c("cedar", 2))
    cv.hline(41, 54, 29, c("cedar", 2))
    cv.bevel_box(35, 38, 60, 40, c("cedar", 4), c("cream", 5), c("wood", 1), c("wood", 0))

    # --- D. Signboard Slot: signSlot = {"dx": 1, "dy": 3, "w": 4, "h": 1} -> x=16..79, y=48..63 ---
    # Ornate Cedar & Brass Apothecary Signboard with Herb Leaf + Potion Flask + Mortar Emblem (ZERO TEXT!)
    cv.rect(17, 48, 78, 63, c("wood", 0))
    cv.bevel_box(18, 49, 77, 62, c("teal", 0), c("cedar", 4), c("wood", 1))
    cv.frame(19, 50, 76, 61, c("orange", 4))
    cv.rect(20, 51, 75, 60, c("ink", 0))
    cv.hline(20, 75, 60, c("teal", 0))
    for rx_c, ry_c in [(19, 50), (76, 50), (19, 61), (76, 61)]:
        cv.px(rx_c, ry_c, c("yellow", 5))

    apothecary_pictogram = [
        "......GG............OO...............YY....P...",
        "....GGGGGG.........WWWW.............YY....PPP..",
        "...GGGLLGGG.........WW.............YY.....PPP..",
        "..GGLLGG........WWWWWWWWWW........YYYYYYYY.P...",
        "..GLLGGG.......WW..CCCC..WW.......OOOOOOOO.....",
        ".GG..GGG.......WWCCCCCCCCWW........OOOOOO......",
        ".G..............WWCCCCCCWW..........OOOO.......",
        ".................WWWWWWWW..........OOOOOO......",
    ]
    cv.stamp(
        24,
        52,
        apothecary_pictogram,
        {
            "G": c("foliage", 6),
            "L": c("foliage", 4),
            "O": c("orange", 4),
            "Y": c("yellow", 5),
            "W": c("white", 6),
            "C": c("glass", 6),
            "P": c("pink", 4),
        },
    )
    cv.px(43, 56, c("white", 6))
    cv.px(45, 58, c("teal", 4))
    cv.px(46, 58, c("teal", 4))
    cv.px(67, 53, c("pink", 5))

    # --- E. Left Projecting 3/4 Bay Display Window with Glowing Potion Flasks (x=8..34, y=65..87) ---
    cv.rect(8, 65, 34, 67, c("teal", 2))
    cv.hline(9, 33, 65, c("teal", 5))
    cv.hline(8, 34, 64, c("teal", 0))
    cv.hline(8, 34, 67, c("teal", 0))

    cv.bevel_box(8, 68, 34, 84, c("glass", 0), c("cedar", 3), c("wood", 1), c("wood", 0))
    cv.rect(10, 69, 32, 82, c("ink", 0))
    cv.vline(14, 69, 82, c("cedar", 2))
    cv.vline(28, 69, 82, c("cedar", 2))
    cv.hline(10, 32, 75, c("floorwood", 3))
    cv.hline(10, 32, 82, c("floorwood", 3))

    # Top Shelf Glowing Potion Bottles (y=70..74)
    cv.hline(17, 18, 70, c("orange", 4))
    cv.rect(16, 71, 19, 74, c("glass", 5))
    cv.px(16, 71, c("white", 6))

    cv.px(22, 70, c("yellow", 5))
    cv.rect(21, 71, 23, 74, c("foliage", 5))
    cv.px(21, 71, c("white", 6))

    cv.px(26, 70, c("orange", 4))
    cv.rect(25, 71, 27, 74, c("red", 4))
    cv.px(25, 71, c("pink", 5))

    # Bottom Shelf Glowing Potion Flasks (y=77..81)
    cv.px(17, 77, c("wood", 4))
    cv.rect(16, 78, 18, 81, c("orange", 4))
    cv.px(16, 78, c("yellow", 5))

    cv.hline(21, 23, 77, c("white", 6))
    cv.rect(20, 78, 24, 81, c("teal", 5))
    cv.px(21, 79, c("white", 6))

    cv.rect(11, 78, 12, 81, c("glass", 5))
    cv.px(11, 77, c("orange", 3))
    cv.rect(30, 78, 31, 81, c("pink", 4))
    cv.px(30, 77, c("orange", 3))

    cv.bevel_box(7, 84, 35, 86, c("white", 5), c("white", 6), c("stone", 2), c("stone", 0))

    # --- F. Centered Arched Cedar & Cyan-Glass Apothecary Door (x=38..57, y=65..92) ---
    dcx = 47.5
    for y in range(65, 92):
        for x in range(38, 58):
            if y < 73:
                dx = (x - dcx) / 10.0
                dy = (y - 73.0) / 8.0
                r2 = dx * dx + dy * dy
                if r2 > 1.06:
                    continue
                if r2 > 0.78:
                    cv.px(x, y, c("stone", 0))
                elif r2 > 0.52:
                    cv.px(x, y, c("white", 5 if x < dcx else 3))
                else:
                    cv.px(x, y, c("glass", 4 if (x + y) % 4 == 0 else 2))
            else:
                if x in (38, 57):
                    cv.px(x, y, c("stone", 0))
                elif x in (39, 56):
                    cv.px(x, y, c("white", 5 if x == 39 else 3))
                elif x in (40, 55):
                    cv.px(x, y, c("wood", 0))
                else:
                    if 43 <= x <= 52 and 74 <= y <= 80:
                        if x in (43, 52) or y in (74, 80):
                            cv.px(x, y, c("orange", 3))
                        else:
                            cv.px(x, y, c("glass", 5 if x + y < 123 else 3))
                    else:
                        plank = (x - 41) % 4 == 0
                        cv.px(x, y, c("wood", 1 if plank else (3 if x < 48 else 2)))

    # Hanging Brass Apothecary Bell-Lantern (outlined!) + Handle + Threshold Step
    cv.hline(35, 39, 68, c("orange", 1))
    cv.bevel_box(34, 69, 38, 73, c("yellow", 5), c("white", 6), c("orange", 4), c("orange", 0))
    cv.px(52, 83, c("yellow", 5))
    cv.px(52, 84, c("orange", 4))
    cv.bevel_box(36, 90, 59, 93, c("white", 5), c("white", 6), c("stone", 2), c("stone", 0))

    # --- G. Right Showcase Window & Outlined Raw Cyan Aether-Crystal Tub (x=61..88, y=66..93) ---
    cv.bevel_box(61, 66, 83, 82, c("ink", 0), c("white", 5), c("coolwhite", 2), c("stone", 0))
    cv.rect(63, 68, 81, 80, c("ink", 0))
    cv.hline(63, 81, 74, c("cedar", 3))
    for hx, col_h in [(65, c("foliage", 5)), (69, c("pink", 4)), (74, c("glass", 6)), (78, c("yellow", 5))]:
        cv.rect(hx, 70, hx + 2, 73, col_h)
        cv.px(hx + 1, 69, c("orange", 3))
        cv.rect(hx, 76, hx + 2, 79, c("teal", 4) if hx > 70 else c("orange", 4))
    cv.hline(60, 84, 82, c("white", 5))

    # Outlined Faceted Cyan Aether-Crystal Cluster in Stone Tub (x=65..88, y=75..92)
    crystal_cluster = [
        "......DDD..........",
        ".....DWWCD...DDD...",
        "..DDDDWCCTD.DWWCD..",
        ".DWWCDWCCTDDDWCCTD.",
        ".DWCCTWCCTTDDWCCTTD",
        "..DCTTTTTTTTTCTTTD.",
        "...DDDDDDDDDDDDDD..",
    ]
    cv.stamp(
        66,
        77,
        crystal_cluster,
        {
            "D": c("teal", 0),
            "W": c("white", 6),
            "C": c("glass", 6),
            "T": c("teal", 4),
        },
    )
    cv.bevel_box(65, 84, 88, 92, c("stone", 4), c("white", 5), c("stone", 2), c("stone", 0))
    cv.hline(67, 86, 87, c("orange", 3))

    return cv


# ==============================================================================
# 3. si-f18-bld-sky-merchant-bazaar.png (6x6 tiles = 96x96 px)
#    Sky-Silk & Relic Trading House — balustraded roof terrace with celeste cupola
#    & cargo, striped celeste/cream 3/4 awning, carved marble triple-arch arcade,
#    and Balance Scale & Gem-Pouch Pictogram at signSlot (1, 2, 4, 1).
# ==============================================================================
def build_sky_merchant_bazaar(pal: PaletteBank) -> PixelCanvas:
    cv = PixelCanvas(96, 96, pal)
    c = cv.c

    # --- A. Grounded Contact Shadow & Marble Arcade Base ---
    cv.rect(6, 90, 92, 94, c("stone", 0))
    cv.rect(7, 91, 93, 95, c("stone", 1))
    cv.bevel_box(5, 88, 90, 93, c("coolwhite", 3), c("white", 5), c("stone", 2), c("stone", 0))

    # --- B. 3/4 Recessed Marble Roof Terrace, Cupola & Merchant Cargo (y=0..31, x=6..89) ---
    cv.bevel_box(7, 9, 88, 30, c("cream", 4), c("white", 6), c("stone", 2), c("stone", 0))
    for ty in range(11, 28):
        for tx in range(9, 87):
            tile_grid = ((tx - 9) % 8 == 0) or ((ty - 11) % 6 == 0)
            cv.px(tx, ty, c("cream", 3 if tile_grid else (5 if tx < 52 else 4)))

    # Left Roof Props: Wooden Display Rack with Celeste & Crimson Sky-Silk Bolts (x=12..29, y=12..25)
    cv.vline(13, 12, 24, c("wood", 0))
    cv.vline(28, 12, 24, c("wood", 0))
    cv.hline(12, 29, 13, c("cedar", 4))
    cv.hline(12, 29, 12, c("wood", 0))

    cv.bevel_box(15, 13, 20, 23, c("red", 4), c("pink", 4), c("red", 2), c("red", 0))
    cv.hline(16, 19, 22, c("yellow", 5))

    cv.bevel_box(22, 13, 27, 22, c("blue", 4), c("blue", 5), c("blue", 2), c("blue", 0))
    cv.hline(23, 26, 21, c("yellow", 5))

    # Right Roof Props: Brass-Bound Cedar Expedition Chest & Turquoise Relic Amphora (x=66..83, y=14..25)
    cv.bevel_box(66, 16, 76, 24, c("cedar", 3), c("cedar", 5), c("wood", 1), c("wood", 0))
    cv.vline(69, 16, 24, c("orange", 4))
    cv.vline(73, 16, 24, c("orange", 4))
    cv.px(71, 19, c("yellow", 5))

    cv.disc(80.0, 21.0, 2.8, 3.2, c("teal", 0))
    cv.disc(80.0, 21.0, 1.9, 2.3, c("teal", 4))
    cv.frame(78, 16, 82, 18, c("orange", 0))
    cv.hline(79, 81, 17, c("yellow", 5))
    cv.px(79, 20, c("white", 6))

    # Central Octagonal Celeste-and-Brass Bazaar Cupola + Outlined Pennant Mast (x=34..61, y=0..24)
    pennant_rows = [
        ".DD.......",
        ".DYDDDDDD.",
        ".DYYYYYYD.",
        ".DRRRRRRDD",
        ".DDDDDDDD.",
        ".DO.......",
        ".DO.......",
    ]
    cv.stamp(
        46,
        0,
        pennant_rows,
        {
            "D": c("orange", 0),
            "Y": c("yellow", 5),
            "O": c("orange", 4),
            "R": c("red", 4),
        },
    )

    for y in range(6, 19):
        for x in range(34, 62):
            nx = (x - 47.5) / 12.5
            ny = (y - 18.0) / 12.0
            r2 = nx * nx + ny * ny
            if r2 > 1.0:
                continue
            if r2 > 0.86:
                cv.px(x, y, c("blue", 0))
            elif abs(nx) < 0.12 or abs(abs(nx) - 0.56) < 0.09:
                cv.px(x, y, c("yellow", 5) if nx < 0.1 else c("orange", 3))
            else:
                cv.px(x, y, c("blue", 5 if nx < -0.2 else (4 if nx < 0.25 else 2)))

    cv.bevel_box(35, 18, 60, 24, c("white", 5), c("white", 6), c("coolwhite", 2), c("stone", 0))
    for lx in (39, 46, 53):
        cv.frame(lx - 1, 19, lx + 3, 23, c("orange", 2))
        cv.rect(lx, 20, lx + 2, 22, c("yellow", 5))

    # Front Carved Marble Parapet Balustrade & Outlined Corner Finials (y=17..31, x=6..89)
    cv.bevel_box(6, 25, 89, 27, c("white", 5), c("white", 6), c("coolwhite", 2), c("stone", 0))
    cv.rect(7, 28, 88, 29, c("stone", 1))
    for bx in range(10, 87, 4):
        cv.vline(bx, 28, 29, c("white", 6 if bx < 52 else 4))
        cv.vline(bx + 1, 28, 29, c("coolwhite", 2))
    cv.bevel_box(5, 30, 90, 31, c("white", 5), c("white", 6), c("coolwhite", 1), c("stone", 0))

    for fx, sunlit in [(6, True), (85, False)]:
        cv.bevel_box(fx, 20, fx + 4, 25, c("white", 5 if sunlit else 3), c("white", 6), c("coolwhite", 1), c("stone", 0))
        cv.disc(fx + 2.0, 18.0, 2.5, 2.5, c("orange", 0))
        cv.disc(fx + 2.0, 18.0, 1.6, 1.6, c("yellow", 5 if sunlit else 4))

    # --- C. 2F Mezzanine & Signboard Slot: signSlot = {"dx": 1, "dy": 2, "w": 4, "h": 1} -> x=16..79, y=32..47 ---
    cv.bevel_box(6, 32, 15, 47, c("white", 5), c("white", 6), c("coolwhite", 2), c("stone", 0))
    cv.bevel_box(80, 32, 89, 47, c("coolwhite", 3), c("white", 5), c("coolwhite", 1), c("stone", 0))
    for rx_m in (9, 83):
        cv.bevel_box(rx_m, 36, rx_m + 3, 42, c("glass", 5), c("yellow", 5), c("orange", 3), c("orange", 0))

    # Regal Gilded Mahogany & Indigo Signboard inside x=16..79, y=32..47 (ZERO TEXT!)
    cv.rect(16, 32, 79, 47, c("wood", 0))
    cv.bevel_box(17, 33, 78, 46, c("navy", 0), c("yellow", 5), c("orange", 2))
    cv.frame(18, 34, 77, 45, c("orange", 4))
    cv.rect(19, 35, 76, 44, c("navy", 0))
    cv.hline(19, 76, 44, c("navy", 1))
    for rx_c, ry_c in [(18, 34), (77, 34), (18, 45), (77, 45)]:
        cv.px(rx_c, ry_c, c("yellow", 5))

    bazaar_pictogram = [
        ".........YY.....................RRR........WW.....",
        "..YYYYYYYYYYYYYYYY.............YYYYY......WCCW....",
        "...O.....YY.....O...............RRR......WCCCCW...",
        "..O.O....YY....O.O.............RRRRR.....WCCCCW...",
        ".O...O...YY...O...O...........RRPRRRR.....WCCW....",
        ".O.W.O...YY...O.C.O...........RRRRRRR......WW..YY.",
        ".OOOOO...YY...OOOOO............RRRRR...........YY.",
        ".......YYYYYY...................RRR...............",
    ]
    cv.stamp(
        23,
        36,
        bazaar_pictogram,
        {
            "Y": c("yellow", 5),
            "O": c("orange", 4),
            "W": c("white", 6),
            "C": c("glass", 6),
            "R": c("red", 4),
            "P": c("pink", 5),
        },
    )
    cv.px(66, 37, c("white", 6))

    # --- D. Carved White-Marble Triple-Arch Trading Arcade (y=64..92, x=6..89) ---
    # Draw arcade first so awning valance & cast shadow overlap cleanly on top!
    cv.rect(6, 64, 89, 89, c("ink", 0))

    # 1) Left Arch Interior (x=12..31, y=67..88): Sky-Silk Boutique Display
    cv.rect(12, 68, 31, 88, c("wood", 0))
    for sx, r_name, r_hi, r_lo in [
        (13, "blue", 5, 3),
        (18, "pink", 5, 3),
        (23, "orange", 5, 3),
        (27, "teal", 5, 3),
    ]:
        cv.rect(sx, 70, sx + 3, 81, c(r_name, r_lo))
        cv.vline(sx + 1, 70, 81, c(r_name, r_hi))
        cv.hline(sx, sx + 3, 70, c("yellow", 5))
    cv.bevel_box(11, 81, 32, 88, c("cedar", 3), c("floorwood", 5), c("wood", 1), c("wood", 0))
    cv.rect(14, 79, 18, 81, c("red", 4))
    cv.hline(14, 18, 79, c("pink", 5))
    cv.rect(22, 79, 27, 81, c("blue", 4))
    cv.hline(22, 27, 79, c("blue", 5))

    # 2) Center Grand Entrance Arch (x=36..59, y=67..92): Open Lantern-Lit Bazaar Portal
    cv.rect(36, 67, 59, 90, c("darkwood", 0))
    cv.rect(39, 69, 56, 89, c("wood", 1))
    cv.vline(47, 67, 69, c("orange", 3))
    cv.disc(47.5, 72.5, 4.5, 3.8, c("orange", 2))
    cv.rect(45, 70, 50, 74, c("orange", 4))
    cv.rect(46, 71, 49, 73, c("yellow", 5))
    cv.px(47, 72, c("white", 6))
    cv.hline(45, 50, 75, c("orange", 2))
    cv.hline(40, 55, 80, c("cedar", 3))
    cv.rect(41, 77, 44, 79, c("teal", 4))
    cv.rect(51, 77, 54, 79, c("orange", 4))
    # Rolled silk rug basket beside entrance + welcome runner rug
    cv.bevel_box(34, 89, 61, 93, c("white", 5), c("white", 6), c("coolwhite", 2), c("stone", 0))
    cv.rect(41, 88, 54, 93, c("red", 3))
    cv.frame(42, 88, 53, 92, c("yellow", 5))

    # 3) Right Arch Interior (x=64..83, y=67..88): Relic & Crystal Curio Counter
    cv.rect(64, 68, 83, 88, c("wood", 0))
    cv.hline(65, 82, 75, c("cedar", 3))
    cv.frame(67, 71, 70, 74, c("yellow", 5))
    cv.rect(73, 71, 76, 74, c("glass", 6))
    cv.px(73, 71, c("white", 6))
    cv.rect(79, 72, 81, 74, c("orange", 4))
    cv.bevel_box(63, 81, 84, 88, c("cedar", 2), c("floorwood", 4), c("wood", 1), c("wood", 0))
    cv.rect(67, 78, 70, 81, c("teal", 4))
    cv.px(68, 78, c("white", 6))
    cv.rect(75, 79, 80, 81, c("yellow", 4))

    # Marble Arch Spandrels & Semicircular Arches
    arches = [(11, 32, 21.5, 10.5), (35, 60, 47.5, 12.5), (63, 84, 73.5, 10.5)]
    for y in range(64, 76):
        for x in range(6, 90):
            in_opening = False
            on_arch_ring = False
            for ax0, ax1, acx, arx in arches:
                if ax0 <= x <= ax1:
                    dx = (x - acx) / arx
                    dy = (y - 75.0) / 8.5
                    r2 = dx * dx + dy * dy
                    if r2 < 0.76:
                        in_opening = True
                    elif r2 <= 1.05:
                        on_arch_ring = True
                    break
            if in_opening:
                continue
            # Deep awning cast shadow across upper arch spandrels (y=64..67)
            if y <= 66:
                cv.px(x, y, c("stone", 1 if x > 50 else 2))
            elif y == 67:
                cv.px(x, y, c("coolwhite", 2 if x > 50 else 3))
            elif on_arch_ring:
                cv.px(x, y, c("white", 6 if x < 55 else 4))
            else:
                cv.px(x, y, c("white", 5 if x < 52 else 3))

    # Spandrel Brass Gem Medallions above inner columns (x=33..34, x=61..62, y=68..70)
    for mx_s in (33, 61):
        cv.rect(mx_s, 68, mx_s + 1, 70, c("orange", 4))
        cv.px(mx_s, 68, c("yellow", 5))

    # 4 Carved Marble Arcade Columns
    for cx0, cx1, sunlit in [(6, 11, True), (32, 35, True), (60, 63, False), (84, 89, False)]:
        for y in range(65, 89):
            if y <= 66:
                cv.px(cx0, y, c("stone", 0))
                for xx in range(cx0 + 1, cx1):
                    cv.px(xx, y, c("stone", 2 if sunlit else 1))
                cv.px(cx1, y, c("stone", 0))
            elif y in (74, 75):
                cv.px(cx0, y, c("orange", 4 if sunlit else 2))
                for xx in range(cx0 + 1, cx1):
                    cv.px(xx, y, c("yellow", 5 if sunlit else 4))
                cv.px(cx1, y, c("orange", 1))
            else:
                cv.px(cx0, y, c("stone", 0) if cx0 == 6 else c("coolwhite", 2))
                for xx in range(cx0 + 1, cx1):
                    flute = (xx - cx0) % 2 == 1
                    if sunlit:
                        cv.px(xx, y, c("white", 6 if flute else 4))
                    else:
                        cv.px(xx, y, c("coolwhite", 4 if flute else 2))
                cv.px(cx1, y, c("stone", 0) if cx1 == 89 else c("stone", 1))
        cv.rect(cx0, 87, cx1, 88, c("white", 5 if sunlit else 3))

    # --- E. Projecting 3/4 Striped Celeste-and-Cream Fabric Awning (y=48..65, x=2..93) ---
    for y in range(48, 60):
        t = (y - 48) / 11.0
        out = int(round(t * 4.0))
        lx, rx_a = 6 - out, 89 + out
        for x in range(lx, rx_a + 1):
            if x in (lx, rx_a) or y == 48:
                cv.px(x, y, c("blue", 0))
                continue
            rel = (x - 47.5) / (1.0 + 0.08 * t)
            stripe_idx = int(math.floor((rel + 48.0) / 6.0))
            is_celeste = (stripe_idx % 2) == 0
            seam = ((rel + 48.0) % 6.0) < 0.75
            lit_top = y < 53 and x < 62

            if is_celeste:
                col = c("blue", 2) if seam else c("blue", 5 if lit_top else (4 if y < 57 else 3))
            else:
                col = c("cream", 3) if seam else (c("white", 6 if lit_top else 5) if y < 56 else c("cream", 5))
            cv.px(x, y, col)

    # Scalloped Hanging Awning Valance & Outlined Golden Tassels (y=60..65, x=2..93)
    cv.hline(2, 93, 60, c("orange", 3))
    for x in range(2, 94):
        stripe_idx = (x - 2) // 6
        in_sc = (x - 2) % 6
        is_celeste = (stripe_idx % 2) == 0
        scallop_bot = 63 if in_sc in (1, 2, 3, 4) else 62
        for y in range(61, scallop_bot + 1):
            if x in (2, 93):
                cv.px(x, y, c("blue", 0))
            elif y == scallop_bot:
                cv.px(x, y, c("blue", 0) if is_celeste else c("stone", 2))
            else:
                cv.px(x, y, c("blue", 3) if is_celeste else c("cream", 5))
        if in_sc in (2, 3):
            cv.px(x, scallop_bot + 1, c("orange", 4))
            cv.px(x, scallop_bot + 2, c("orange", 1))

    return cv


# ==============================================================================
# 4. si-f18-bld-wind-cottage-a.png (5x5 tiles = 80x80 px)
#    Cozy Sky-Islander Cottage — blue-slate steep 3/4 gable roof with miniature
#    brass weathercock & stone chimney, whitewash & sky-cedar half-timbered
#    facade, overflowing flower boxes, and centered arched oak door.
# ==============================================================================
def build_wind_cottage_a(pal: PaletteBank) -> PixelCanvas:
    cv = PixelCanvas(80, 80, pal)
    c = cv.c

    # --- A. Grounded Contact Shadow & Coursed Sky-Cobble Plinth (y=67..78) ---
    cv.rect(7, 73, 75, 77, c("stone", 0))
    cv.rect(9, 74, 76, 78, c("stone", 1))
    cv.bevel_box(7, 67, 72, 74, c("stone", 3), c("stone", 5), c("stone", 1), c("stone", 0))
    for cy in (69, 72):
        for cx_s in range(9, 71):
            joint = ((cx_s + (4 if cy == 72 else 0)) % 7) == 0
            if joint:
                cv.px(cx_s, cy, c("stone", 1))
                cv.px(cx_s, cy - 1, c("stone", 2))
            elif cy == 69 and cx_s < 45:
                cv.px(cx_s, cy - 1, c("stone", 5))

    # --- B. Whitewash Lime-Plaster & Sky-Cedar Half-Timbered Facade (y=38..67, x=8..71) ---
    for y in range(38, 68):
        for x in range(8, 72):
            if x in (8, 71):
                cv.px(x, y, c("wood", 0))
                continue
            if 9 <= x <= 11:
                cv.px(x, y, c("cedar", 4 if x == 10 else 2))
                continue
            if 68 <= x <= 70:
                cv.px(x, y, c("cedar", 2 if x == 69 else 1))
                continue

            sunlit = x < 44
            hv = _hash2(x // 2, y // 2, 77) % 9
            if y <= 41:
                col = c("coolwhite", 2 if sunlit else 1)
            elif y == 42:
                col = c("coolwhite", 3 if sunlit else 2)
            else:
                if sunlit:
                    col = c("white", 6 if hv < 3 else (5 if hv < 7 else 4))
                else:
                    col = c("cream", 5 if hv < 5 else 4)
            cv.px(x, y, col)

    # Horizontal & Diagonal Sky-Cedar Half-Timber Bracing + Wooden Peg Joinery
    cv.rect(9, 43, 70, 44, c("cedar", 3))
    cv.hline(9, 70, 43, c("cedar", 4))
    cv.hline(9, 70, 45, c("wood", 1))
    for sx in (29, 49):
        cv.vline(sx, 39, 67, c("cedar", 3 if sx < 40 else 2))
        cv.vline(sx + 1, 39, 67, c("wood", 1))
        cv.px(sx, 44, c("yellow", 4))  # joinery dowel peg
    cv.line(11, 50, 16, 45, c("cedar", 3))
    cv.line(12, 50, 17, 45, c("wood", 1))
    cv.line(68, 50, 63, 45, c("cedar", 2))
    cv.line(67, 50, 62, 45, c("wood", 1))

    # --- C. Steep 3/4 Blue-Slate Gable Roof + Chimney + Outlined Brass Weathercock (y=0..41) ---
    # Left Dressed Sky-Stone Chimney Stack (x=10..20, y=2..23)
    cv.bevel_box(11, 6, 19, 23, c("stone", 4), c("white", 5), c("stone", 1), c("stone", 0))
    for cy_c in range(9, 22, 3):
        cv.hline(12, 18, cy_c, c("stone", 2))
    cv.bevel_box(10, 5, 20, 7, c("stone", 5), c("white", 6), c("stone", 2), c("stone", 0))
    cv.bevel_box(12, 2, 18, 5, c("brick", 4), c("brick", 5), c("brick", 2), c("brick", 0))

    # Main 3/4 Blue-Slate Roof Plane (y=13..40, trapezoidal slope x=2..77)
    for y in range(13, 41):
        t = (y - 13) / 27.0
        inset = int(round((1.0 - t) * 9.0))
        lx, rx_r = 2 + inset, 77 - inset
        for x in range(lx, rx_r + 1):
            if x in (lx, rx_r):
                cv.px(x, y, c("rooftile", 0))
                continue
            if x == lx + 1:
                cv.px(x, y, c("cedar", 4))
                continue
            if x == rx_r - 1:
                cv.px(x, y, c("cedar", 2))
                continue

            if y == 13:
                cv.px(x, y, c("rooftile", 0))
                continue
            if y == 14:
                cv.px(x, y, c("rooftile", 6 if x % 5 != 0 else 4))
                continue
            if y == 15:
                cv.px(x, y, c("rooftile", 2))
                continue

            row_idx = (y - 16) // 4
            in_row = (y - 16) % 4
            stag = 3 if (row_idx % 2 == 1) else 0
            cell_x = (x + stag) % 6
            sunlit_r = x < 42

            if in_row == 3:
                col = c("rooftile", 1 if sunlit_r else 0)
            elif cell_x == 0:
                col = c("rooftile", 2 if sunlit_r else 1)
            else:
                if sunlit_r:
                    col = c("kawara", 6 if in_row == 0 else (5 if cell_x < 3 else 4))
                else:
                    col = c("kawara", 4 if in_row == 0 else (3 if cell_x < 3 else 2))
                if _hash2(x // 3, row_idx, 19) % 7 == 0:
                    col = c("blue", 3 if sunlit_r else 2)
            if y >= 36 and (x in (16, 17, 61, 62, 63)):
                col = c("moss", 4 if y == 36 else 2)
            cv.px(x, y, col)

    cv.hline(2, 77, 40, c("wood", 0))
    cv.hline(3, 76, 41, c("cedar", 2))

    # Central Projecting Cross-Gable Peak & Attic Roundel Window (x=21..58, y=10..41)
    for y in range(10, 39):
        hw = 1 + int(round((y - 10) * 0.65))
        gx0, gx1 = 39 - hw, 40 + hw
        for x in range(gx0, gx1 + 1):
            dist_edge = min(x - gx0, gx1 - x)
            if dist_edge == 0:
                cv.px(x, y, c("wood", 0))
            elif dist_edge in (1, 2):
                cv.px(x, y, c("cedar", 5 if x < 40 else 3))
            elif dist_edge == 3:
                cv.px(x, y, c("wood", 1))
            else:
                # Subtle cedar collar beam at y=19 inside whitewash gable face
                if y in (18, 19):
                    cv.px(x, y, c("cedar", 3 if y == 18 else 1))
                else:
                    cv.px(x, y, c("white", 5 if x < 40 else 4))

    # Attic Brass-Spoke Sky-Glass Roundel Vent in Gable Face (center 39.5, 27.5)
    cv.disc(39.5, 27.5, 5.2, 5.2, c("wood", 0))
    cv.disc(39.5, 27.5, 4.2, 4.2, c("cedar", 4))
    cv.disc(39.5, 27.5, 3.0, 3.0, c("glass", 3))
    cv.hline(37, 42, 27, c("orange", 4))
    cv.vline(39, 25, 30, c("orange", 4))
    cv.px(38, 26, c("glass", 6))

    # Miniature Gleaming Brass Weathercock atop Gable Peak with Crisp Dark Bronze Silhouette (ZERO LETTERS!)
    weathercock = [
        ".....DDDD...",
        ".DD.DYYYYD..",
        "DYYDYOOOYRD.",
        "DYYYYYYODD..",
        ".DDDDDOOD...",
        "....DOOD....",
        ".DDDDYDDDDD.",
        ".DYYYYYYYYD.",
        "....DOOD....",
        "...DOOOOD...",
    ]
    cv.stamp(
        34,
        0,
        weathercock,
        {
            "D": c("orange", 0),
            "Y": c("yellow", 5),
            "O": c("orange", 4),
            "R": c("red", 4),
        },
    )

    # --- D. Centered Arched Oak Door + Warm Brass Porch Lantern (x=32..47, y=47..74) ---
    dcx = 39.5
    for y in range(47, 74):
        for x in range(32, 48):
            if y < 55:
                dx = (x - dcx) / 8.2
                dy = (y - 55.0) / 8.0
                r2 = dx * dx + dy * dy
                if r2 > 1.06:
                    continue
                if r2 > 0.78:
                    cv.px(x, y, c("stone", 0))
                elif r2 > 0.50:
                    voussoir = int((math.atan2(dy, dx) + 3.14) * 7.0) % 2 == 0
                    cv.px(x, y, c("white", 6 if (x < dcx and voussoir) else 4))
                else:
                    plank = (x - 34) % 3 == 0
                    cv.px(x, y, c("wood", 1) if plank else c("floorwood", 3 if x < 40 else 2))
            else:
                if x in (32, 47):
                    cv.px(x, y, c("stone", 0))
                elif x in (33, 46):
                    cv.px(x, y, c("stone", 5 if x == 33 else 3))
                elif x in (34, 45):
                    cv.px(x, y, c("wood", 0))
                else:
                    plank = (x - 35) % 3 == 0
                    cv.px(x, y, c("wood", 1) if plank else c("floorwood", 3 if x < 40 else 2))

    # Cozy Round Sky-Glass Porthole in Oak Door + Wrought-Steel Strap Hinges + Brass Ring
    cv.disc(39.5, 55.5, 3.0, 3.0, c("wood", 0))
    cv.disc(39.5, 55.5, 2.0, 2.0, c("glass", 5))
    cv.px(39, 55, c("white", 6))
    cv.hline(35, 38, 60, c("steel", 2))
    cv.px(38, 60, c("steel", 4))
    cv.hline(35, 38, 68, c("steel", 2))
    cv.px(38, 68, c("steel", 4))
    cv.px(43, 62, c("yellow", 5))
    cv.px(43, 63, c("orange", 4))

    # Warm Cottage Porch Sconce Lantern at x=28..31, y=50..55
    cv.bevel_box(28, 50, 31, 54, c("yellow", 5), c("white", 6), c("orange", 4), c("orange", 0))

    # Rounded Worn Flagstone Doorsteps (y=72..76, x=28..51)
    cv.bevel_box(30, 72, 49, 74, c("stone", 5), c("white", 5), c("stone", 2), c("stone", 0))
    cv.bevel_box(28, 74, 51, 76, c("stone", 4), c("stone", 5), c("stone", 1), c("stone", 0))

    # --- E. Left & Right Casement Windows + Overflowing Cedar Flower Boxes & Trailing Ivy ---
    for wx0, wx1, sunlit in [(13, 26, True), (53, 66, False)]:
        cv.bevel_box(wx0, 47, wx1, 60, c("glass", 1), c("cedar", 4), c("wood", 1), c("wood", 0))
        for wy in range(49, 59):
            for wx in range(wx0 + 2, wx1 - 1):
                if wx == (wx0 + wx1) // 2 or wy == 54:
                    cv.px(wx, wy, c("cedar", 3))
                elif wy < 54:
                    diag = (wx - wx0) + (wy - 48)
                    cv.px(wx, wy, c("glass", 5 if diag in (4, 5) else 3))
                else:
                    cv.px(wx, wy, c("yellow", 5 if (wx + wy) % 3 == 0 else 4) if wy > 55 else c("orange", 4))

        # Cedar Flower Box + Clustered Foliage + Trailing Ivy Vines
        cv.bevel_box(wx0 - 1, 61, wx1 + 1, 65, c("cedar", 3), c("cedar", 5), c("wood", 1), c("wood", 0))
        cv.hline(wx0, wx1, 66, c("stone", 1))
        for fx in range(wx0 - 1, wx1 + 2):
            h_leaf = _hash2(fx, wx0, 41) % 5
            cv.px(fx, 61, c("foliage", 2 if h_leaf == 0 else 4))
            cv.px(fx, 60, c("foliage", 5 if h_leaf < 3 else 3))
            if fx % 3 != 0:
                cv.px(fx, 59, c("foliage", 6 if fx % 2 == 0 else 4))
                cv.px(fx, 58, c("foliage", 1))
        for bx_off, bcol in [(1, c("pink", 5)), (5, c("yellow", 5)), (9, c("red", 4)), (13, c("pink", 4))]:
            cv.px(wx0 + bx_off, 59, bcol)
            cv.px(wx0 + bx_off, 60, c("pink", 3) if bcol == c("pink", 5) else bcol)
        # Trailing green ivy tendril draping down the flower box front
        cv.vline(wx0 + 3, 62, 65, c("foliage", 4))
        cv.px(wx0 + 4, 64, c("foliage", 5))
        cv.vline(wx1 - 3, 62, 64, c("foliage", 3))

    # --- F. Cozy Side Props: Left Rainwater Barrel + Outlined Right Brass Wind-Pinwheel ---
    cv.bevel_box(5, 65, 12, 74, c("floorwood", 3), c("floorwood", 4), c("wood", 1), c("wood", 0))
    cv.hline(6, 11, 65, c("glass", 5))
    cv.hline(6, 11, 67, c("steel", 3))
    cv.hline(6, 11, 71, c("steel", 2))

    # Outlined miniature brass & cyan sky-pinwheel stake (x=68..76, y=59..74)
    cv.vline(72, 65, 74, c("wood", 1))
    cv.vline(73, 65, 74, c("wood", 0))
    pinwheel = [
        ".DDD.DDD.",
        "DYYYDCCCD",
        ".DDYOCDD.",
        "DCCCDYYYD",
        ".DDD.DDD.",
    ]
    cv.stamp(
        68,
        59,
        pinwheel,
        {
            "D": c("teal", 0),
            "Y": c("yellow", 5),
            "O": c("orange", 4),
            "C": c("glass", 6),
        },
    )

    return cv


# ==============================================================================
# Strict Programmatic Validation & Batch Runner
# ==============================================================================
SPRITE_BUILDERS = [
    ("si-f18-bld-star-observatory.png", (112, 128), build_star_observatory),
    ("si-f18-bld-crystal-apothecary.png", (96, 96), build_crystal_apothecary),
    ("si-f18-bld-sky-merchant-bazaar.png", (96, 96), build_sky_merchant_bazaar),
    ("si-f18-bld-wind-cottage-a.png", (80, 80), build_wind_cottage_a),
]


def verify_sprite(img: Image.Image, expected_size: tuple[int, int], pal: PaletteBank) -> dict[str, int]:
    if img.size != expected_size:
        raise ValueError(f"Size mismatch: got {img.size}, expected {expected_size}")
    px = img.load()
    w, h = img.size
    pv = 0
    av = 0
    pure_black = 0
    opaque = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                av += 1
            if a == 255:
                opaque += 1
                if (r, g, b) == (0, 0, 0):
                    pure_black += 1
                if (r, g, b) not in pal.allowed_rgb:
                    pv += 1
    return {
        "w": w,
        "h": h,
        "opaque": opaque,
        "pv": pv,
        "av": av,
        "pure_black": pure_black,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate F03 Sky-Island Hero Buildings B")
    parser.add_argument(
        "--palette",
        type=Path,
        default=Path("harness/object-gen-v2/palettes/sky-island.json"),
        help="Path to locked sky-island.json palette",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        required=True,
        help="Directory to write verified 1x PNGs",
    )
    parser.add_argument(
        "--preview-dir",
        type=Path,
        default=None,
        help="Optional directory to write 4x NEAREST preview PNGs",
    )
    args = parser.parse_args()

    pal = PaletteBank(args.palette)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    if args.preview_dir is not None:
        args.preview_dir.mkdir(parents=True, exist_ok=True)

    summary = []
    for fname, expected_sz, fn in SPRITE_BUILDERS:
        canvas = fn(pal)
        stats = verify_sprite(canvas.img, expected_sz, pal)
        if stats["pv"] != 0 or stats["av"] != 0 or stats["pure_black"] != 0:
            raise RuntimeError(f"Validation failed for {fname}: {stats}")
        out_path = args.out_dir / fname
        canvas.save(out_path)
        if args.preview_dir is not None:
            up = canvas.img.resize((expected_sz[0] * 4, expected_sz[1] * 4), Image.Resampling.NEAREST)
            up.save(args.preview_dir / fname, format="PNG")
        summary.append({"file": fname, **stats})

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
