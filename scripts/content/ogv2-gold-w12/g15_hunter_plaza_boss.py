#!/usr/bin/env python3
"""Gold Standard 1-Pass Pixel-Art Generator — G15 (hunter-gate Plaza & Boss Monuments).

Produces ONLY the 6 assigned G15 sprites using the locked palette
`harness/object-gen-v2/palettes/hunter-gate.json` (zero #000000, strict binary
alpha 0 or 255, authentic 3/4 top-down Beodeul / Fable City perspective):

  1. hg-veh-guild-suv-black.png       (64x32, 4x2, --urban-class car-side)
  2. hg-tree-plaza-ginkgo.png         (48x64, 3x4, --urban-class tree-boulevard)
  3. hg-prop-rank-board-kiosk.png     (48x48, 3x3)
  4. hg-prop-supply-crate-pallet.png  (48x32, 3x2)
  5. hg-dng-boss-throne-altar.png     (96x96, 6x6)
  6. hg-dng-ancient-statue-knight.png (64x80, 4x5)

Anchored to Gold Standard references:
  - references/mc-prop-kr-porter-blue-r.png
  - references/mc-c-city-tree-keyaki.png
  - references/mc-c-campus-scoreboard.png
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Iterable, Sequence

from PIL import Image

Color = tuple[int, int, int, int]
RGB = tuple[int, int, int]
CLEAR: Color = (0, 0, 0, 0)


# ============================================================================
# Locked Palette Loader & Pixel Canvas Engine
# ============================================================================


class LockedPalette:
    """Strict wrapper around palettes/hunter-gate.json ramps."""

    def __init__(self, palette_path: Path) -> None:
        raw = json.loads(palette_path.read_text(encoding="utf-8"))
        ramps_raw: dict[str, list[str]] = raw["ramps"]
        self.ramps: dict[str, tuple[Color, ...]] = {}
        self.allowed_rgb: set[RGB] = set()
        for name, hex_list in ramps_raw.items():
            cols: list[Color] = []
            for hx in hex_list:
                s = hx.strip()
                rgb: RGB = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
                if rgb == (0, 0, 0):
                    raise ValueError(f"Pure black #000000 forbidden in ramp {name}")
                self.allowed_rgb.add(rgb)
                cols.append((rgb[0], rgb[1], rgb[2], 255))
            self.ramps[name] = tuple(cols)

    def c(self, ramp: str, idx: int) -> Color:
        seq = self.ramps[ramp]
        clamped = max(0, min(len(seq) - 1, idx))
        return seq[clamped]

    def ramp(self, name: str) -> tuple[Color, ...]:
        return self.ramps[name]


class PixelCanvas:
    """Deterministic integer RGBA pixel canvas with 3/4 sculpting primitives."""

    def __init__(self, width: int, height: int, pal: LockedPalette) -> None:
        if width % 16 != 0 or height % 16 != 0:
            raise ValueError(f"Dimensions {width}x{height} must be multiples of 16")
        self.w = width
        self.h = height
        self.pal = pal
        self.buf: list[Color] = [CLEAR] * (width * height)

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def get(self, x: int, y: int) -> Color:
        if not self.in_bounds(x, y):
            return CLEAR
        return self.buf[y * self.w + x]

    def is_opaque(self, x: int, y: int) -> bool:
        return self.in_bounds(x, y) and self.buf[y * self.w + x][3] == 255

    def px(self, x: int, y: int, col: Color | None) -> None:
        if col is None or not self.in_bounds(x, y):
            return
        if col[3] == 0:
            self.buf[y * self.w + x] = CLEAR
            return
        rgb = (col[0], col[1], col[2])
        if rgb not in self.pal.allowed_rgb:
            raise ValueError(f"RGB {rgb} at ({x},{y}) violates locked palette")
        if rgb == (0, 0, 0):
            raise ValueError(f"Pure black #000000 at ({x},{y}) is forbidden")
        self.buf[y * self.w + x] = (col[0], col[1], col[2], 255)

    def px_if_empty(self, x: int, y: int, col: Color) -> None:
        if self.in_bounds(x, y) and not self.is_opaque(x, y):
            self.px(x, y, col)

    def px_if_opaque(self, x: int, y: int, col: Color) -> None:
        if self.is_opaque(x, y):
            self.px(x, y, col)

    def hline(self, x0: int, x1: int, y: int, col: Color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: Color) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame_rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        top_col: Color,
        left_col: Color,
        right_col: Color,
        bot_col: Color,
    ) -> None:
        self.hline(x0, x1, y0, top_col)
        self.hline(x0, x1, y1, bot_col)
        self.vline(x0, y0, y1, left_col)
        self.vline(x1, y0, y1, right_col)
        self.px(x0, y0, top_col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
        """Integer Bresenham segment."""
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

    def poly(self, pts: Sequence[tuple[int, int]], col: Color) -> None:
        """Scanline-fill a closed integer polygon."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        ymin = max(0, min(ys))
        ymax = min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(ymin, ymax + 1):
            sy = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if y0 == y1:
                    continue
                if (y0 <= sy < y1) or (y1 <= sy < y0):
                    t = (sy - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[j] - 0.5))
                xb = int(math.floor(xs[j + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, col)
        for i in range(n):
            self.line(pts[i][0], pts[i][1], pts[(i + 1) % n][0], pts[(i + 1) % n][1], col)

    def stamp_rows(
        self,
        ox: int,
        oy: int,
        rows: Sequence[str],
        cmap: dict[str, Color | None],
    ) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == "." or ch == " ":
                    continue
                col = cmap.get(ch)
                if col is not None:
                    self.px(ox + dx, oy + dy, col)

    def contact_shadow_oval(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        inner: Color,
        outer: Color,
        jagged: bool = True,
    ) -> None:
        """Grounded 2-step pixel shadow (never smooth blurry alpha)."""
        x0 = max(0, int(math.floor(cx - rx - 2)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 2)))
        y0 = max(0, int(math.floor(cy - ry - 2)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 2)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(1.0, rx)
                ny = (y - cy) / max(1.0, ry)
                d2 = nx * nx + ny * ny
                notch = ((x * 7 + y * 13) % 5) * 0.035 if jagged else 0.0
                if d2 <= 0.72 - notch * 0.4:
                    self.px(x, y, inner)
                elif d2 <= 1.0 - notch:
                    self.px(x, y, outer)

    def verify_clean(self) -> None:
        opaque = 0
        for idx, c in enumerate(self.buf):
            a = c[3]
            if a not in (0, 255):
                raise AssertionError(f"Alpha violation {a} at idx={idx}")
            if a == 255:
                opaque += 1
                rgb = (c[0], c[1], c[2])
                if rgb == (0, 0, 0):
                    raise AssertionError(f"Pure black pixel at idx={idx}")
                if rgb not in self.pal.allowed_rgb:
                    raise AssertionError(f"Palette violation {rgb} at idx={idx}")
        if opaque == 0:
            raise AssertionError("Empty sprite")

    def to_image(self) -> Image.Image:
        self.verify_clean()
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata(self.buf)
        return im

    def save_1x(self, out_path: Path) -> None:
        im = self.to_image()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        im.save(out_path, format="PNG")


def hash2d(x: int, y: int, seed: int = 17) -> int:
    """Deterministic spatial hash (0..255) for organic stone/bark micro-texture."""
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) >> 8) & 0xFF


# ============================================================================
# 1. hg-veh-guild-suv-black.png (64x32, 4x2, --urban-class car-side)
# ============================================================================


def _draw_suv_wheel(cv: PixelCanvas, cx: int, cy: int) -> None:
    """Sculpted 10x10 armored SUV tire + 5-spoke machined alloy rim + caliper."""
    p = cv.pal
    tire_dk = p.c("kuro", 0)
    tire_mid = p.c("kuro", 1)
    tire_hi = p.c("asphalt", 2)
    rim_dk = p.c("steel", 2)
    rim_mid = p.c("steel", 4)
    rim_hi = p.c("steel", 6)
    caliper = p.c("red", 3)
    arch_edge = p.c("kuro", 4)
    arch_well = p.c("ink", 0)

    # Recessed dark wheel-well arch above tire
    for dy in range(-6, 4):
        for dx in range(-6, 7):
            dist2 = dx * dx + dy * dy
            if dist2 <= 38 and cy + dy <= 26:
                cv.px(cx + dx, cy + dy, arch_well)
    # Flared armored fender arch lip (3/4 top-left highlight)
    for dx in range(-6, 7):
        ay = cy - int(round(math.sqrt(max(0.0, 39.0 - dx * dx))))
        if cy + ay - cy <= cy - 1:
            lip = arch_edge if dx <= 1 else p.c("kuro", 3)
            cv.px(cx + dx, ay, lip)

    # 10x10 circular tire (cx-4..cx+5, cy-4..cy+5)
    tire_rows = [
        "..TTTT..",
        ".TttttT.",
        "TtRRRRtT",
        "TrRRRRrT",
        "TrRRRRrT",
        "TrRRRRrT",
        ".TrRRrT.",
        "..TTTT..",
    ]
    for ry, row in enumerate(tire_rows):
        y = cy - 4 + ry
        for rx, ch in enumerate(row):
            x = cx - 4 + rx
            if ch == "T":
                cv.px(x, y, tire_dk)
            elif ch == "t":
                cv.px(x, y, tire_hi if (rx + ry) < 6 else tire_mid)
            elif ch == "r":
                cv.px(x, y, tire_mid)
            elif ch == "R":
                cv.px(x, y, rim_dk)

    # Crisp 5-spoke machined titanium luxury rim + ruby brake caliper peek
    cv.px(cx + 1, cy - 1, caliper)
    spoke_pts = [
        (cx - 1, cy - 2, rim_hi),
        (cx, cy - 2, rim_mid),
        (cx - 2, cy - 1, rim_hi),
        (cx - 1, cy - 1, rim_hi),
        (cx + 2, cy - 1, rim_mid),
        (cx - 2, cy, rim_mid),
        (cx + 1, cy, rim_hi),
        (cx + 2, cy, rim_mid),
        (cx - 1, cy + 1, rim_mid),
        (cx + 1, cy + 1, rim_mid),
    ]
    for sx, sy, scol in spoke_pts:
        cv.px(sx, sy, scol)
    # Center guild hubcap
    cv.px(cx, cy, p.c("kuro", 1))
    cv.px(cx, cy - 1, p.c("yellow", 4))


def build_guild_suv_black(pal: LockedPalette) -> PixelCanvas:
    """Armored black S-Rank Guild luxury SUV (64x32, 4x2, car-side).

    Body spans x=3..60 (58px length, strictly matching 56-62px car-side spec),
    facing right in true 3/4 top-down perspective anchored to
    mc-prop-kr-porter-blue-r.png:
      - Clear 3/4 roof slab (y=5..10) with tinted sunroof + brushed roof rails
      - Low-profile tactical Guild LED roof lightbar
      - Trapezoidal 3/4 front windshield (x=39..47) + sculpted 3/4 hood top plane (x=45..59)
      - 3-bay armored greenhouse windows with crisp 45-deg sky reflections
      - Metallic shoulder specular crease + golden S-Rank Guild winged crest on door
      - Chrome running board, matrix LED DRL headlamp, armored bullbar grille, 5-spoke alloys
    """
    cv = PixelCanvas(64, 32, pal)
    p = pal

    # 1. Grounded 2-tone contact shadow (x=4..61, y=26..30)
    sh_in = p.c("ink", 0)
    sh_out = p.c("asphalt", 0)
    cv.rect(6, 27, 59, 29, sh_out)
    cv.rect(8, 27, 57, 29, sh_in)
    cv.hline(10, 55, 30, sh_out)
    cv.hline(13, 52, 30, sh_in)
    cv.px(5, 28, sh_out)
    cv.px(60, 28, sh_out)
    cv.px(61, 28, sh_out)

    # 2. Far-side undercarriage & rear/front lower valance
    cv.rect(5, 24, 58, 26, p.c("kuro", 0))

    # 3. 3/4 Roof Top Plane (x=7..41, y=5..10) — clearly visible top surface!
    # Far-left/top roof edge (kuro[1] soft dark contour, NOT #000000)
    cv.hline(9, 39, 4, p.c("kuro", 1))
    cv.px(8, 5, p.c("kuro", 1))
    # Roof top metallic fill (sunlit upper-left kuro[3..4] -> mid kuro[2..3])
    cv.hline(8, 40, 5, p.c("kuro", 3))
    cv.hline(8, 41, 6, p.c("kuro", 3))
    cv.hline(7, 42, 7, p.c("kuro", 2))
    cv.hline(7, 43, 8, p.c("kuro", 2))
    cv.hline(7, 43, 9, p.c("kuro", 4))  # Near-side 3/4 roof cantrail specular ridge!

    # Brushed titanium roof rails (far rail y=5, near rail y=9)
    cv.hline(11, 35, 5, p.c("steel", 4))
    for rx in (12, 22, 33):
        cv.px(rx, 5, p.c("steel", 5))
    cv.hline(10, 36, 9, p.c("steel", 5))
    cv.hline(11, 26, 9, p.c("steel", 6))

    # Shark-fin encrypted Guild satcom antenna (rear roof x=9..11, y=3..4)
    cv.px(10, 3, p.c("kuro", 2))
    cv.px(11, 3, p.c("kuro", 1))
    cv.hline(9, 11, 4, p.c("kuro", 3))

    # Recessed panoramic tinted glass sunroof on the 3/4 roof plane (x=18..30, y=6..8)
    cv.rect(18, 6, 30, 8, p.c("kuro", 0))
    cv.rect(19, 6, 29, 8, p.c("glass", 1))
    cv.hline(20, 28, 7, p.c("glass", 2))
    # Crisp diagonal sunroof reflection
    cv.line(21, 8, 23, 6, p.c("glass", 4))
    cv.line(24, 8, 26, 6, p.c("glass", 5))

    # Low-profile S-Rank Guild LED tactical lightbar (x=32..38, y=3..5)
    cv.hline(32, 38, 3, p.c("kuro", 1))
    cv.px(32, 4, p.c("steel", 3))
    cv.px(33, 4, p.c("teal", 5))
    cv.px(34, 4, p.c("glass", 6))
    cv.px(35, 4, p.c("yellow", 5))
    cv.px(36, 4, p.c("blue", 5))
    cv.px(37, 4, p.c("teal", 4))
    cv.px(38, 4, p.c("steel", 2))
    cv.hline(33, 37, 5, p.c("kuro", 1))

    # Rear roof spoiler lip (x=5..8, y=5..7)
    cv.hline(6, 8, 5, p.c("kuro", 2))
    cv.hline(5, 7, 6, p.c("kuro", 4))
    cv.px(5, 7, p.c("kuro", 1))

    # 4. 3/4 Angled Front Windshield (x=39..48, y=5..15)
    # Trapezoidal forward-sloping glass plane showing vehicle width in 3/4 view
    ws_pts = [(40, 5), (43, 5), (49, 13), (44, 15), (39, 9)]
    cv.poly(ws_pts, p.c("glass", 2))
    # Far-side A-pillar edge
    cv.line(42, 5, 49, 13, p.c("kuro", 1))
    # Windshield shading + bright top-left sky glare
    cv.line(41, 6, 46, 12, p.c("glass", 4))
    cv.line(41, 7, 45, 12, p.c("glass", 5))
    cv.px(42, 8, p.c("glass", 6))
    cv.px(43, 9, p.c("glass", 6))
    cv.line(40, 8, 44, 14, p.c("glass", 1))
    # Near-side armored A-pillar
    cv.line(39, 9, 44, 15, p.c("kuro", 2))
    cv.line(40, 9, 45, 15, p.c("kuro", 4))

    # 5. Side Greenhouse Cabin & Tinted Armored Windows (x=6..43, y=10..16)
    cv.rect(6, 10, 42, 16, p.c("kuro", 1))
    # Rear D-pillar slanted edge (x=5..8, y=7..15)
    cv.line(6, 7, 5, 15, p.c("kuro", 1))
    cv.line(7, 7, 6, 15, p.c("kuro", 3))
    # Rear dark wrap-around glass corner
    cv.vline(6, 11, 14, p.c("glass", 1))

    # Window Bay 1: Rear VIP cargo quarter glass (x=9..17, y=10..15)
    cv.rect(9, 10, 17, 15, p.c("glass", 1))
    cv.hline(9, 17, 10, p.c("glass", 0))
    cv.line(10, 15, 14, 11, p.c("glass", 4))
    cv.line(11, 15, 15, 11, p.c("glass", 5))
    cv.line(14, 15, 17, 12, p.c("glass", 3))

    # C-Pillar (x=18..19) with gloss black trim
    cv.vline(18, 10, 15, p.c("kuro", 0))
    cv.vline(19, 10, 15, p.c("kuro", 2))

    # Window Bay 2: Executive VIP rear door window (x=20..30, y=10..15)
    cv.rect(20, 10, 30, 15, p.c("glass", 1))
    cv.hline(20, 30, 10, p.c("glass", 0))
    cv.line(21, 15, 25, 11, p.c("glass", 5))
    cv.line(22, 15, 26, 11, p.c("glass", 6))
    cv.line(25, 15, 29, 11, p.c("glass", 3))

    # B-Pillar (x=31..32)
    cv.vline(31, 10, 15, p.c("kuro", 0))
    cv.vline(32, 10, 15, p.c("kuro", 2))

    # Window Bay 3: Front cabin armored window (x=33..42, y=10..15)
    for wy in range(10, 16):
        rx_max = min(43, 39 + (wy - 10))
        for wx in range(33, rx_max + 1):
            cv.px(wx, wy, p.c("glass", 1))
    cv.hline(33, 39, 10, p.c("glass", 0))
    cv.line(34, 15, 38, 11, p.c("glass", 5))
    cv.line(35, 15, 39, 11, p.c("glass", 6))
    cv.line(38, 15, 41, 12, p.c("glass", 3))

    # Chrome beltline sill molding along bottom of greenhouse (y=16)
    cv.hline(7, 44, 16, p.c("steel", 5))
    cv.hline(9, 28, 16, p.c("steel", 6))

    # 6. Sculpted 3/4 Hood Top Plane (x=45..59, y=12..17)
    # Shows clear horizontal depth of the long armored SUV nose!
    hood_pts = [(49, 12), (58, 13), (60, 16), (45, 16), (44, 15)]
    cv.poly(hood_pts, p.c("kuro", 3))
    # Far hood edge contour
    cv.line(49, 12, 58, 13, p.c("kuro", 1))
    # Raised power-dome hood crease + sunlit top highlight
    cv.hline(47, 57, 13, p.c("kuro", 4))
    cv.hline(46, 58, 14, p.c("kuro", 3))
    cv.hline(46, 56, 15, p.c("kuro", 2))
    # Near-side hood fender shoulder specular ridge (y=16..17)
    cv.hline(45, 58, 16, p.c("kuro", 5))
    cv.hline(48, 55, 16, p.c("steel", 5))
    # Golden mini hood ornament at nose tip
    cv.px(58, 14, p.c("yellow", 4))

    # Side-view armored mirror + amber LED turn repeater (x=41..43, y=14..16)
    cv.rect(41, 14, 43, 15, p.c("kuro", 1))
    cv.px(42, 14, p.c("kuro", 4))
    cv.px(43, 15, p.c("yellow", 5))

    # 7. Lower Armored Body Doors, Fenders & Bumpers (x=3..60, y=17..25)
    # Main black lacquer lower body block
    cv.rect(4, 17, 59, 24, p.c("kuro", 1))
    # Crisp upper shoulder metallic crease (y=17..18)
    cv.hline(5, 56, 17, p.c("kuro", 5))
    cv.hline(12, 43, 17, p.c("kuro", 6))
    cv.hline(5, 55, 18, p.c("kuro", 3))
    # Deep glossy mid-door reflection concave + lower rocker highlight
    cv.hline(5, 55, 19, p.c("kuro", 2))
    cv.hline(6, 54, 20, p.c("kuro", 1))
    cv.hline(6, 54, 21, p.c("kuro", 1))
    cv.hline(6, 54, 22, p.c("kuro", 2))
    cv.hline(20, 43, 23, p.c("kuro", 3))

    # Vertical panel shut-lines (rear door x=19, B-pillar seam x=31, front fender x=43)
    for sx in (19, 31, 43):
        cv.vline(sx, 17, 24, p.c("kuro", 0))

    # Brushed chrome flush door handles (rear door x=21..23, front door x=33..35)
    cv.hline(21, 23, 18, p.c("steel", 5))
    cv.px(22, 18, p.c("steel", 6))
    cv.hline(34, 36, 18, p.c("steel", 5))
    cv.px(35, 18, p.c("steel", 6))

    # Chrome/Titanium Armored Running Board between wheel arches (x=21..43, y=24..25)
    cv.hline(21, 43, 24, p.c("steel", 5))
    cv.hline(23, 41, 24, p.c("steel", 6))
    cv.hline(21, 43, 25, p.c("steel", 2))

    # 8. Golden S-Rank Guild Winged Shield Crest on VIP Center Door (x=24..29, y=19..23)
    crest_rows = [
        "Y.yy.Y",
        "yYWWYy",
        ".YyyY.",
        "..YY..",
    ]
    cv.stamp_rows(
        24,
        19,
        crest_rows,
        {
            "Y": p.c("yellow", 4),
            "y": p.c("yellow", 3),
            "W": p.c("yellow", 5),
        },
    )
    cv.px(26, 23, p.c("orange", 3))
    cv.px(27, 23, p.c("yellow", 2))

    # 9. Rear Fascia: Ruby LED Taillight Cluster & Armored Rear Bumper (x=3..7, y=15..25)
    cv.vline(4, 15, 24, p.c("kuro", 0))
    # Vertical ruby LED signature lamp
    cv.vline(4, 16, 20, p.c("red", 3))
    cv.vline(5, 16, 20, p.c("red", 4))
    cv.px(5, 17, p.c("red", 5))
    cv.px(5, 20, p.c("orange", 4))  # Rear amber turn signal
    # Rear bumper step & chrome exhaust diffuser
    cv.rect(3, 21, 6, 24, p.c("kuro", 2))
    cv.hline(3, 6, 21, p.c("steel", 4))
    cv.px(3, 24, p.c("kuro", 0))
    cv.hline(4, 6, 25, p.c("steel", 3))

    # 10. Front Fascia: Matrix LED DRL Headlamp, Armored Grille & Bullbar (x=54..60, y=15..25)
    # Matrix LED DRL + projector headlight (x=55..58, y=17..19)
    cv.rect(55, 17, 58, 18, p.c("coolwhite", 5))
    cv.px(55, 17, p.c("glass", 5))
    cv.px(58, 18, p.c("glass", 6))
    cv.hline(55, 57, 19, p.c("yellow", 4))  # Sequential amber DRL strip

    # 3/4 Armored Front Slatted Grille & Push-Bar (x=58..60, y=15..24)
    cv.vline(59, 15, 24, p.c("steel", 4))
    cv.vline(60, 16, 24, p.c("kuro", 1))
    for gy in (16, 18, 20, 22):
        cv.px(59, gy, p.c("steel", 5))
        cv.px(60, gy, p.c("steel", 3))
    # Front lower skid-plate & tactical fog lamp
    cv.rect(55, 21, 59, 24, p.c("kuro", 1))
    cv.px(57, 22, p.c("yellow", 5))
    cv.hline(55, 60, 24, p.c("steel", 4))
    cv.hline(56, 59, 25, p.c("kuro", 0))

    # 11. Sculpted Wheel Arches & 5-Spoke Luxury Alloy Rims
    _draw_suv_wheel(cv, 14, 24)
    _draw_suv_wheel(cv, 49, 24)

    return cv


# ============================================================================
# 2. hg-tree-plaza-ginkgo.png (48x64, 3x4, --urban-class tree-boulevard)
# ============================================================================


# Hand-crafted bilobed ginkgo fan-leaf tuft stamps (2-5px notched fan clusters,
# NEVER smooth fillEllipse circles!)
GINKGO_TUFTS: tuple[tuple[str, ...], ...] = (
    # Tuft 0: 5x4 wide notched bilobed ginkgo fan
    (
        ".LL.H",
        "LLLLH",
        ".MMM.",
        "..D..",
    ),
    # Tuft 1: 5x4 sunlit left-tilted ginkgo fan
    (
        "HH.L.",
        "HLLLL",
        ".LMM.",
        "..D..",
    ),
    # Tuft 2: 4x4 compact fan leaf
    (
        "HL.L",
        "LLLL",
        ".MM.",
        ".D..",
    ),
    # Tuft 3: 5x3 broad crown fan
    (
        "HH.LL",
        "LLLLM",
        ".MMM.",
    ),
    # Tuft 4: 4x3 right-shaded overhang fan
    (
        "LL.M",
        "LMMM",
        ".DD.",
    ),
)


def _stamp_ginkgo_bough(
    cv: PixelCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    sun_bias: int,
    seed: int,
) -> None:
    """Sculpt one multi-lobed ginkgo fan bough from overlapping 2-5px fan tufts.

    Zero circular fillEllipse balls and zero dark outlines wrapping internal sunlit
    masses: deep `cha[1]`/`cha[2]`/`yellow[0]` pockets sit strictly beneath
    overlapping upper lobes, while upper-left fan tips glow in `yellow[4..5]` + `straw[5]`.
    """
    p = cv.pal
    c_deep = p.c("foliage", 0)    # deep inner shadow pocket
    c_pock = p.c("foliage", 1)    # cool dark leaf recess
    c_ochre = p.c("green", 2)     # cool emerald shade
    c_amber = p.c("foliage", 3)   # mid leaf tone
    c_gold_dk = p.c("foliage", 2) # shaded emerald
    c_gold = p.c("foliage", 4)    # main lush boulevard green
    c_gold_hi = p.c("green", 4)   # sunlit emerald fan
    c_sun = p.c("foliage", 6)     # bright sunlit crown tip
    c_straw = p.c("midori", 5)    # soft cool sage highlight
    c_straw_hi = p.c("green", 5)  # crisp top-left fan edge

    # Pass A: Cohesive scalloped bough core + lower-right under-shadow recess
    for dy in range(-ry - 1, ry + 2):
        for dx in range(-rx - 1, rx + 2):
            angle_idx = int((math.atan2(dy, dx) + math.pi) * 4.5)
            lobe_wave = ((angle_idx * 3 + seed) % 3) * 0.08
            nx = dx / max(1.0, float(rx))
            ny = dy / max(1.0, float(ry))
            dist = math.sqrt(nx * nx + ny * ny)
            if dist > 1.02 - lobe_wave:
                continue
            # Directional illumination within this bough (2x2 block grain = zero 1px pepper!)
            illum = (-nx * 0.62 - ny * 0.78) + sun_bias * 0.22
            grain = ((hash2d((cx + dx) // 2, (cy + dy) // 2, seed + 11) % 5) - 2) * 0.07
            val = illum + grain
            if dist > 0.85 - lobe_wave * 0.4 and (ny > 0.22 or nx > 0.38):
                col = c_deep if ny > 0.48 else c_pock
            elif val < -0.44:
                col = c_pock
            elif val < -0.15:
                col = c_ochre if ((dx // 2 + dy // 2) % 2 == 0) else c_gold_dk
            elif val < 0.20:
                col = c_gold if ((dx // 2 + dy) % 3 != 0) else c_amber
            elif val < 0.55:
                col = c_gold_hi if ((dx + dy // 2) % 4 != 0) else c_straw
            else:
                col = c_sun if ((dx // 2 + dy // 2) % 2 == 0) else c_straw_hi
            cv.px(cx + dx, cy + dy, col)

    # Pass B: Stamp crisp notched 3-5px bilobed ginkgo fan-leaf tufts across the bough
    offsets = [
        (-rx + 2, -ry + 1, 1),
        (-rx // 2, -ry, 0),
        (1, -ry + 1, 3),
        (rx // 2 - 1, -ry + 2, 2),
        (-rx, -1, 0),
        (-rx // 2 + 1, -2, 1),
        (0, -1, 2),
        (rx // 2, 0, 4),
        (-rx + 2, ry // 2 - 1, 2),
        (-2, ry // 2, 4),
        (rx // 3, ry // 2 - 1, 4),
    ]
    for idx, (ox, oy, t_id) in enumerate(offsets):
        tuft = GINKGO_TUFTS[(t_id + seed + idx) % len(GINKGO_TUFTS)]
        local_light = (-ox / max(1.0, rx)) * 0.5 + (-oy / max(1.0, ry)) * 0.7 + sun_bias * 0.25
        if local_light > 0.35:
            cmap = {"H": c_sun, "L": c_gold_hi, "M": c_gold, "D": c_gold_dk}
        elif local_light > -0.05:
            cmap = {"H": c_gold_hi, "L": c_gold, "M": c_amber, "D": c_pock}
        else:
            cmap = {"H": c_gold, "L": c_amber, "M": c_ochre, "D": c_deep}
        cv.stamp_rows(cx + ox - 2, cy + oy - 1, tuft, cmap)


def build_plaza_ginkgo_tree(pal: LockedPalette) -> PixelCanvas:
    """Golden autumn ginkgo boulevard tree (48x64, 3x4, tree-boulevard).

    Anchored strictly to `mc-c-city-tree-keyaki.png`:
      - 8 overlapping notched fan-leaf clusters (2-5px tufts, NEVER smooth lollipop balls)
      - Deep `cha[1]` (#3d1f30) inner branch pockets under overhanging boughs
      - Furrowed `wood`/`darkwood` trunk with visible Y-branches & root flare
      - Square 3/4 bevelled granite boulevard curb + slotted cast-iron tree grate
      - Scattered fallen golden ginkgo leaves on grate & plaza shadow
    """
    cv = PixelCanvas(48, 64, pal)
    p = pal

    # 1. Grounded 2-step plaza shadow beneath tree & granite curb (y=52..61)
    cv.contact_shadow_oval(24.0, 56.5, 19.0, 4.8, p.c("ink", 0), p.c("pavement", 0), jagged=True)

    # 2. Square 3/4 Granite Curb Planter & Cast-Iron Tree Grate (x=8..39, y=49..59)
    # Rear granite curb rim (3/4 back edge y=49..50)
    cv.hline(10, 37, 49, p.c("concrete", 1))
    cv.hline(9, 38, 50, p.c("concrete", 4))
    # Left & right 3/4 foreshortened granite curb cheeks (y=50..56)
    for y in range(50, 57):
        cv.px(8, y, p.c("concrete", 1))
        cv.px(9, y, p.c("concrete", 5))
        cv.px(10, y, p.c("concrete", 3))
        cv.px(37, y, p.c("concrete", 3))
        cv.px(38, y, p.c("concrete", 4))
        cv.px(39, y, p.c("concrete", 1))

    # Recessed dark soil + slotted cast-iron tree grate inside planter (x=11..36, y=51..55)
    cv.rect(11, 51, 36, 55, p.c("soil", 0))
    # Cast-iron grate frame & radial ventilation slots
    for y in range(51, 56):
        for x in range(11, 37):
            if (x - 11) % 3 == 0 or y in (51, 53, 55):
                col = p.c("steel", 2) if (x + y) % 2 == 0 else p.c("kuro", 2)
                cv.px(x, y, col)
            else:
                cv.px(x, y, p.c("kuro", 0))
    # Center iron collar around trunk root flare
    cv.rect(19, 52, 28, 55, p.c("soil", 1))
    cv.frame_rect(18, 51, 29, 55, p.c("steel", 3), p.c("steel", 3), p.c("kuro", 1), p.c("kuro", 1))

    # Front 3/4 Granite Curb Top Bevel + Vertical Carved Stone Face (x=8..39, y=55..59)
    cv.hline(8, 39, 55, p.c("concrete", 6))  # Crisp sunlit top front edge
    cv.hline(9, 25, 55, p.c("concrete", 6))
    cv.hline(26, 38, 55, p.c("concrete", 5))
    cv.hline(8, 39, 56, p.c("concrete", 4))
    # Vertical front granite face (3px tall: y=57..59) with ashlar block joints
    cv.rect(8, 57, 39, 58, p.c("concrete", 2))
    cv.hline(9, 22, 57, p.c("concrete", 3))
    for jx in (15, 24, 32):
        cv.vline(jx, 56, 58, p.c("concrete", 1))
        cv.px(jx + 1, 57, p.c("concrete", 4))
    cv.hline(8, 39, 59, p.c("pavement", 0))

    # 3. Fissured Ginkgo Bark Trunk & Y-Branches (x=16..31, y=33..54)
    # Upper fork limbs disappearing into deep canopy recesses
    cv.line(22, 41, 16, 34, p.c("darkwood", 2))
    cv.line(23, 41, 17, 34, p.c("wood", 3))
    cv.line(25, 41, 31, 35, p.c("darkwood", 1))
    cv.line(24, 41, 30, 35, p.c("wood", 2))

    # Main cylindrical furrowed trunk (x=21..26, y=38..53) + root flare (y=51..54)
    for y in range(38, 55):
        flare = 1 if y >= 51 else (2 if y >= 53 else 0)
        lx = 21 - flare
        rx = 26 + flare
        for x in range(lx, rx + 1):
            rel = x - lx
            span = max(1, rx - lx)
            fissure = (hash2d(x, y // 2, 71) % 5) == 0
            if x == lx:
                col = p.c("darkwood", 1)
            elif x == rx:
                col = p.c("darkwood", 0)
            elif rel == 1:
                col = p.c("wood", 3) if fissure else p.c("wood", 5)
            elif rel == 2:
                col = p.c("darkwood", 2) if fissure else p.c("wood", 4)
            elif rel <= span - 2:
                col = p.c("darkwood", 1) if fissure else p.c("wood", 3)
            else:
                col = p.c("wood", 1)
            cv.px(x, y, col)
    # Dark bark knot & under-canopy cast shadow across upper trunk (y=38..41)
    cv.rect(21, 38, 26, 40, p.c("darkwood", 1))
    cv.px(22, 40, p.c("wood", 2))
    cv.px(24, 46, p.c("darkwood", 1))

    # 4. 8 Layered Golden Ginkgo Fan-Leaf Clusters (Back-to-Front Painter's Order)
    # Layer 1 & 2: Deep rear-lower flanking boughs
    _stamp_ginkgo_bough(cv, cx=12, cy=32, rx=8, ry=6, sun_bias=-1, seed=11)
    _stamp_ginkgo_bough(cv, cx=35, cy=33, rx=8, ry=6, sun_bias=-2, seed=23)

    # Layer 3: Lower-center bough framing the trunk fork (with branch peek!)
    _stamp_ginkgo_bough(cv, cx=24, cy=34, rx=8, ry=6, sun_bias=-1, seed=37)

    # Carve deep `cha[1]` inner branch shadow pockets & peek twigs between lower/mid layers
    for px_pt in [
        (17, 30), (18, 30), (18, 31), (19, 31),
        (28, 31), (29, 31), (29, 32), (30, 31),
        (22, 29), (23, 29), (24, 30),
    ]:
        cv.px(px_pt[0], px_pt[1], p.c("cha", 1))
    cv.px(19, 32, p.c("wood", 2))
    cv.px(28, 32, p.c("darkwood", 2))

    # Layer 4 & 5: Broad mid-left (sunlit) & mid-right (warm amber) spreading fan boughs
    _stamp_ginkgo_bough(cv, cx=11, cy=22, rx=8, ry=7, sun_bias=1, seed=43)
    _stamp_ginkgo_bough(cv, cx=36, cy=23, rx=8, ry=7, sun_bias=-1, seed=59)

    # Deep warm `cha[1]`/`cha[2]` shadow recesses tucked beneath upper crown lobes (NOT outlines!)
    recess_runs = [
        (14, 18, 18), (15, 19, 19),
        (28, 33, 19), (29, 34, 20),
        (19, 25, 25), (20, 24, 26),
    ]
    for x0, x1, ry_line in recess_runs:
        for rx_p in range(x0, x1 + 1):
            cv.px(rx_p, ry_line, p.c("cha", 1 if (rx_p + ry_line) % 2 == 0 else 2))

    # Layer 6 & 7: Upper-left & upper-right crown boughs
    _stamp_ginkgo_bough(cv, cx=16, cy=13, rx=8, ry=6, sun_bias=2, seed=73)
    _stamp_ginkgo_bough(cv, cx=31, cy=14, rx=8, ry=6, sun_bias=0, seed=89)

    # Layer 8: Sun-drenched central heart + apex ginkgo fan crown
    _stamp_ginkgo_bough(cv, cx=23, cy=21, rx=8, ry=6, sun_bias=1, seed=97)
    _stamp_ginkgo_bough(cv, cx=24, cy=8, rx=8, ry=5, sun_bias=2, seed=109)

    # 5. Cohesive Keyaki-style silhouette cleanup & soft material-colored outer contour
    # Prune any detached 1px orphan leaf crumbs in the crown zone (y=1..41)
    for _pass in range(2):
        to_clear: list[tuple[int, int]] = []
        for cy_p in range(1, 42):
            for cx_p in range(1, 47):
                if not cv.is_opaque(cx_p, cy_p):
                    continue
                n4 = (
                    int(cv.is_opaque(cx_p - 1, cy_p))
                    + int(cv.is_opaque(cx_p + 1, cy_p))
                    + int(cv.is_opaque(cx_p, cy_p - 1))
                    + int(cv.is_opaque(cx_p, cy_p + 1))
                )
                if n4 <= 1:
                    to_clear.append((cx_p, cy_p))
        for rx_c, ry_c in to_clear:
            cv.px(rx_c, ry_c, CLEAR)

    # Apply soft warm leaf-ramp contour ONLY along the outer silhouette edge
    # (yellow[1]/orange[2] on sunlit upper-left, cha[1]/yellow[0] on shaded lower-right)
    edge_updates: list[tuple[int, int, Color]] = []
    for cy_p in range(1, 41):
        for cx_p in range(1, 47):
            if not cv.is_opaque(cx_p, cy_p):
                continue
            # Skip trunk junction at bottom center
            if cy_p >= 37 and 18 <= cx_p <= 29:
                continue
            empty_up = not cv.is_opaque(cx_p, cy_p - 1)
            empty_dn = not cv.is_opaque(cx_p, cy_p + 1)
            empty_lt = not cv.is_opaque(cx_p - 1, cy_p)
            empty_rt = not cv.is_opaque(cx_p + 1, cy_p)
            if not (empty_up or empty_dn or empty_lt or empty_rt):
                continue
            if empty_dn or (empty_rt and cy_p > 18):
                edge_updates.append((cx_p, cy_p, p.c("foliage", 0) if empty_dn else p.c("foliage", 1)))
            elif empty_rt:
                edge_updates.append((cx_p, cy_p, p.c("green", 2)))
            elif empty_up and cx_p <= 28:
                edge_updates.append((cx_p, cy_p, p.c("foliage", 3)))
            elif empty_lt and cy_p <= 26:
                edge_updates.append((cx_p, cy_p, p.c("foliage", 3)))
            else:
                edge_updates.append((cx_p, cy_p, p.c("green", 2)))
    for ex, ey, ecol in edge_updates:
        cv.px(ex, ey, ecol)

    # Subtle internal `foliage[0]` leaf-cleft crevices (like the dark green pockets in keyaki!)
    pocket_clusters = [
        [(20, 12), (21, 12), (21, 13)],
        [(27, 13), (28, 14)],
        [(13, 24), (14, 24), (14, 25)],
        [(26, 24), (27, 24), (27, 25)],
        [(33, 26), (34, 26), (34, 27)],
        [(17, 34), (18, 35)],
        [(29, 35), (30, 35)],
    ]
    for grp in pocket_clusters:
        for gx, gy in grp:
            if cv.is_opaque(gx, gy):
                cv.px(gx, gy, p.c("foliage", 0))
        ux, uy = grp[0][0] - 1, grp[0][1] - 1
        if cv.is_opaque(ux, uy):
            cv.px(ux, uy, p.c("green", 5))

    # 6. Scattered Fallen Boulevard Leaves on Cast-Iron Grate, Curb & Plaza Shadow
    fallen_leaves = [
        (12, 52, "foliage", 4), (13, 52, "green", 4),
        (16, 54, "foliage", 3), (17, 54, "foliage", 5),
        (30, 52, "green", 4), (31, 53, "foliage", 3),
        (34, 54, "foliage", 4), (35, 54, "midori", 5),
        (11, 55, "green", 4),
        (33, 55, "foliage", 4),
        (7, 57, "foliage", 4), (6, 58, "green", 3),
        (40, 57, "foliage", 4), (41, 58, "foliage", 3),
        (19, 60, "foliage", 3), (29, 60, "green", 3),
    ]
    for lx, ly, lramp, lidx in fallen_leaves:
        cv.px(lx, ly, p.c(lramp, lidx))

    return cv


# ============================================================================
# 3. hg-prop-rank-board-kiosk.png (48x48, 3x3)
# ============================================================================


def build_rank_board_kiosk(pal: LockedPalette) -> PixelCanvas:
    """Modern 3/4 Hunter Association Digital Gate-Alert & S-Rank Leaderboard Kiosk (48x48).

    Anchored to `mc-c-campus-scoreboard.png`:
      - Overhanging 3/4 titanium/navy canopy roof plane (y=4..8) + Association crest dome + dual strobes
      - Articulated 3/4 right-side cabinet cheek (x=39..42) with louver vents & panel seams
      - Recessed dual OLED screen:
          * Left: Gate-Alert Radar Map (concentric teal sweep rings + S-Rank Red Gate anomaly core)
          * Right: S-Rank Hunter Leaderboard (gold/teal/amber/azure rank badges & power bars)
      - Projecting 3/4 lower console shelf + NFC Mana-ID card terminal + twin-pillar bolted plinth
    """
    cv = PixelCanvas(48, 48, pal)
    p = pal

    # 1. Grounded 2-tone contact shadow under twin-pillar plinth (x=5..44, y=43..46)
    cv.rect(6, 44, 43, 45, p.c("pavement", 0))
    cv.rect(8, 44, 41, 45, p.c("ink", 0))
    cv.hline(9, 40, 46, p.c("pavement", 0))
    cv.hline(12, 37, 46, p.c("ink", 0))

    # 2. Twin Brushed-Steel Pedestal Pillars & Bolted Plinth Feet (y=37..45)
    for px0 in (8, 27):
        # 3/4 Fluted column shaft (width=8, x=px0..px0+7)
        cv.rect(px0, 37, px0 + 7, 41, p.c("steel", 2))
        cv.vline(px0, 37, 41, p.c("steel", 1))
        cv.vline(px0 + 1, 37, 41, p.c("steel", 5))
        cv.vline(px0 + 2, 37, 41, p.c("steel", 4))
        cv.vline(px0 + 4, 37, 41, p.c("steel", 1))
        cv.vline(px0 + 6, 37, 41, p.c("kuro", 1))
        cv.vline(px0 + 7, 37, 41, p.c("kuro", 0))
        # Cast shadow right under console overhang
        cv.hline(px0, px0 + 7, 37, p.c("kuro", 0))
        # Stepped 3/4 concrete/titanium anchor foot (px0-1 .. px0+9, y=41..44)
        cv.hline(px0 - 1, px0 + 8, 41, p.c("steel", 5))
        cv.rect(px0 - 1, 42, px0 + 8, 43, p.c("steel", 3))
        cv.rect(px0 + 6, 41, px0 + 9, 44, p.c("steel", 1))  # 3/4 side cheek of foot
        cv.hline(px0 - 1, px0 + 9, 44, p.c("kuro", 0))
        # Anchor bolts on top bevel
        cv.px(px0, 41, p.c("coolwhite", 4))
        cv.px(px0 + 6, 41, p.c("coolwhite", 3))

    # Central armored power conduit tie-bar between pedestals
    cv.hline(16, 26, 42, p.c("steel", 3))
    cv.hline(16, 26, 43, p.c("kuro", 1))
    cv.px(21, 42, p.c("teal", 4))

    # 3. Main 3/4 Cabinet Body & Right-Side 3D Depth Cheek (x=5..42, y=9..37)
    # 3/4 Right-side chassis depth plane (x=39..42, y=6..36) — articulated vents & seams!
    cv.rect(39, 7, 42, 36, p.c("navy", 1))
    cv.vline(39, 7, 36, p.c("steel", 2))
    cv.vline(42, 8, 36, p.c("navy", 0))
    for vy in (14, 16, 18, 25, 27, 29):
        cv.hline(40, 41, vy, p.c("kuro", 0))
        cv.px(40, vy + 1, p.c("steel", 2))
    # Side maintenance access hatch seam
    cv.hline(39, 42, 22, p.c("kuro", 0))

    # Front brushed-titanium & navy armored cabinet frame (x=5..38, y=9..32)
    cv.rect(5, 9, 38, 32, p.c("navy", 1))
    cv.vline(5, 9, 32, p.c("steel", 1))
    cv.vline(6, 9, 31, p.c("steel", 5))
    cv.vline(7, 12, 30, p.c("steel", 3))
    cv.vline(37, 12, 30, p.c("steel", 3))
    cv.vline(38, 9, 32, p.c("steel", 2))

    # 4. Overhanging 3/4 Canopy Roof & Association Crest Beacon (x=4..42, y=1..11)
    # Sloped 3/4 canopy top plane (y=4..7, wider overhang x=4..40)
    canopy_pts = [(7, 4), (39, 4), (42, 7), (4, 7)]
    cv.poly(canopy_pts, p.c("steel", 4))
    cv.hline(7, 39, 4, p.c("steel", 1))
    cv.hline(6, 39, 5, p.c("steel", 5))
    cv.hline(5, 40, 6, p.c("steel", 4))
    # Roof panel rib seams on the 3/4 canopy top!
    for rx in (13, 29):
        cv.line(rx, 4, rx - 1, 7, p.c("steel", 2))
        cv.line(rx + 1, 4, rx, 7, p.c("steel", 5))
    # Crisp sunlit front canopy overhang lip (y=7..8)
    cv.hline(4, 39, 7, p.c("coolwhite", 4))
    cv.hline(4, 39, 8, p.c("navy", 2))
    cv.hline(5, 38, 9, p.c("kuro", 0))  # Overhang shadow onto fascia

    # Left Red Gate-Alert Strobe + Right Blue Mana-Sync Strobe on Canopy Roof
    # Left strobe (x=8..11, y=2..4)
    cv.rect(8, 2, 11, 4, p.c("red", 2))
    cv.rect(9, 2, 10, 3, p.c("red", 4))
    cv.px(9, 2, p.c("orange", 5))
    cv.hline(8, 11, 4, p.c("steel", 2))
    # Right strobe (x=33..36, y=2..4)
    cv.rect(33, 2, 36, 4, p.c("blue", 2))
    cv.rect(34, 2, 35, 3, p.c("blue", 5))
    cv.px(34, 2, p.c("glass", 6))
    cv.hline(33, 36, 4, p.c("steel", 2))

    # Central Hunter Association Octagonal Crest Medallion (x=18..26, y=1..6)
    med_rows = [
        "..SSSSS..",
        ".SssYssS.",
        "SsYYYYYsS",
        "SsYWWWYsS",
        ".SsYYYsS.",
        "..SSSSS..",
    ]
    cv.stamp_rows(
        18,
        1,
        med_rows,
        {
            "S": p.c("steel", 1),
            "s": p.c("navy", 2),
            "Y": p.c("yellow", 4),
            "W": p.c("yellow", 5),
        },
    )

    # Fascia Status Marquee Band (x=7..37, y=10..11)
    cv.rect(7, 10, 37, 11, p.c("navy", 0))
    for tx in (8, 10, 12, 15, 16):
        cv.px(tx, 10, p.c("red", 4))
    for tx in (28, 30, 32, 34, 36):
        cv.px(tx, 10, p.c("teal", 4))
    cv.hline(7, 37, 11, p.c("steel", 3))

    # 5. Recessed Dual High-Contrast Display Screen (x=8..36, y=12..29)
    cv.frame_rect(8, 12, 36, 29, p.c("glass", 2), p.c("glass", 3), p.c("glass", 4), p.c("glass", 5))
    cv.rect(9, 13, 35, 28, p.c("ink", 0))
    # Center vertical screen divider mullion (x=22)
    cv.vline(22, 13, 28, p.c("navy", 2))

    # --- Left Display Panel (x=9..21, y=13..28): S-Rank Red Gate Radar Map ---
    cv.rect(9, 13, 21, 15, p.c("red", 2))
    cv.hline(10, 20, 14, p.c("red", 4))
    for wx in (11, 13, 15, 18, 19):
        cv.px(wx, 14, p.c("coolwhite", 5))

    # Radar concentric ring & crosshairs centered at (15, 21)
    cv.hline(10, 20, 21, p.c("teal", 1))
    cv.vline(15, 16, 26, p.c("teal", 1))
    radar_ring = [
        (13, 17), (14, 17), (16, 17), (17, 17),
        (11, 19), (12, 18), (18, 18), (19, 19),
        (11, 20), (19, 20), (11, 22), (19, 22),
        (11, 23), (12, 24), (18, 24), (19, 23),
        (13, 25), (14, 25), (16, 25), (17, 25),
    ]
    for rx, ry in radar_ring:
        cv.px(rx, ry, p.c("teal", 2))
    # Active cyan radar sweep ray
    cv.line(15, 21, 19, 18, p.c("teal", 4))
    cv.px(15, 21, p.c("teal", 5))
    # Pulsing S-Rank Red Gate Anomaly Blip at (17, 19) + B-Rank Yellow Blip at (12, 22)
    cv.rect(16, 18, 18, 20, p.c("red", 3))
    cv.px(17, 18, p.c("red", 5))
    cv.px(16, 19, p.c("red", 5))
    cv.px(18, 19, p.c("red", 4))
    cv.px(17, 19, p.c("yellow", 5))  # White-gold S-rank core!
    cv.px(12, 22, p.c("yellow", 4))
    cv.px(13, 22, p.c("orange", 3))

    # Bottom seismic mana-wave bar meter (y=26..28)
    bars_l = [(10, 1, "green", 4), (12, 2, "teal", 4), (14, 2, "yellow", 4), (16, 3, "orange", 4), (18, 3, "red", 4), (20, 3, "red", 5)]
    for bx, bh, br, bi in bars_l:
        cv.vline(bx, 29 - bh, 28, p.c(br, bi))

    # --- Right Display Panel (x=23..35, y=13..28): S-Rank Hunter Leaderboard ---
    cv.rect(23, 13, 35, 15, p.c("blue", 2))
    # Golden S-Rank crown glyph + header ticks
    cv.px(24, 14, p.c("yellow", 5))
    cv.px(25, 14, p.c("yellow", 4))
    for hx in (27, 29, 31, 32, 34):
        cv.px(hx, 14, p.c("coolwhite", 4))

    # 4 crisp Hunter Rank rows (2px badge + power bar + subtle track)
    rank_rows = [
        # (y, badge_hi, badge_lo, bar_len, bar_ramp, bar_hi, bar_mid)
        (17, p.c("yellow", 5), p.c("orange", 4), 9, "yellow", 5, 3),  # #1 S-Rank Monarch-tier
        (20, p.c("teal", 5), p.c("teal", 3), 8, "teal", 5, 3),        # #2 S-Rank Guild Master
        (23, p.c("orange", 5), p.c("orange", 3), 6, "orange", 4, 2),  # #3 A-Rank Strike Lead
        (26, p.c("blue", 5), p.c("blue", 3), 5, "blue", 5, 3),        # #4 A-Rank Vanguard
    ]
    for ry, bhi, blo, blen, bramp, rhi, rmid in rank_rows:
        # 2x2 Rank emblem badge
        cv.px(24, ry, bhi)
        cv.px(25, ry, blo)
        cv.px(24, ry + 1, blo)
        cv.px(25, ry + 1, p.c("navy", 2))
        # Track background
        cv.hline(27, 34, ry, p.c("navy", 1))
        cv.hline(27, 34, ry + 1, p.c("navy", 2))
        # Illuminated Hunter combat-power bar
        cv.hline(27, 26 + blen, ry, p.c(bramp, rhi))
        cv.hline(27, 26 + blen, ry + 1, p.c(bramp, rmid))
        cv.px(26 + blen, ry, p.c("coolwhite", 5))

    # Subtle diagonal glass sheen at top-left of OLED bezel
    cv.line(9, 16, 12, 13, p.c("glass", 4))

    # 6. Projecting 3/4 Lower Console Shelf & Mana-ID Card Terminal (x=4..42, y=30..37)
    # 3/4 Horizontal console shelf top plane (x=4..39, y=30..33)
    cv.rect(4, 30, 39, 33, p.c("steel", 4))
    cv.hline(5, 38, 30, p.c("steel", 3))
    cv.hline(4, 39, 33, p.c("steel", 6))  # Crisp sunlit front console edge
    # Left touch-pad interface strip on shelf top (x=7..26, y=31..32)
    cv.rect(7, 31, 26, 32, p.c("navy", 1))
    cv.hline(8, 16, 31, p.c("teal", 4))
    cv.hline(18, 22, 31, p.c("yellow", 4))
    cv.px(24, 31, p.c("green", 4))
    cv.px(25, 31, p.c("green", 5))

    # Raised 3/4 Hunter Mana-ID Card Reader & NFC Pad on right console (x=29..38, y=28..33)
    cv.rect(29, 28, 38, 32, p.c("kuro", 2))
    cv.hline(29, 37, 28, p.c("steel", 4))
    cv.vline(38, 28, 32, p.c("kuro", 0))
    # Glowing cyan NFC scan pad + card slot with gold Hunter License chip peek
    cv.rect(30, 29, 33, 31, p.c("teal", 2))
    cv.px(31, 30, p.c("teal", 5))
    cv.px(32, 30, p.c("glass", 6))
    cv.hline(35, 37, 30, p.c("kuro", 0))
    cv.px(36, 29, p.c("yellow", 5))  # Gold Hunter ID card inserted!
    cv.px(36, 31, p.c("green", 5))

    # Front vertical console apron (x=4..39, y=34..36) + 3/4 right apron cheek (x=40..42)
    cv.rect(4, 34, 39, 36, p.c("navy", 2))
    cv.vline(4, 30, 36, p.c("steel", 1))
    cv.hline(7, 36, 35, p.c("teal", 4))
    cv.hline(8, 22, 35, p.c("glass", 5))
    cv.hline(4, 41, 36, p.c("kuro", 0))
    cv.rect(40, 31, 42, 35, p.c("navy", 0))

    return cv


# ============================================================================
# 4. hg-prop-supply-crate-pallet.png (48x32, 3x2)
# ============================================================================


def build_supply_crate_pallet(pal: LockedPalette) -> PixelCanvas:
    """Heavy alloy tactical raid supply cases & glowing cyan mana-battery rack on composite pallet (48x32).

    Strict 3/4 top-down perspective:
      - Composite/steel skid pallet (y=21..29) showing slatted 3/4 top deck, hazard corners,
        and 2 recessed forklift pockets
      - Left armored Navy/Titanium raid weapons case (x=4..26, y=4..23) with 7px-deep ribbed
        3/4 lid top plane, titanium corner guards, golden butterfly latches & Guild shield stencil
      - Right stacked steel field med/ammo box + 3-cylinder glowing cyan mana-battery canister pod
      - Heavy-duty orange/gold ratchet tie-down straps wrapping across 3/4 tops & down front faces
    """
    cv = PixelCanvas(48, 32, pal)
    p = pal

    # 1. Grounded 2-tone contact shadow (x=3..46, y=27..30)
    cv.rect(3, 28, 45, 29, p.c("asphalt", 0))
    cv.rect(5, 28, 44, 29, p.c("ink", 0))
    cv.hline(6, 43, 30, p.c("asphalt", 0))
    cv.px(46, 28, p.c("asphalt", 0))

    # 2. Heavy Composite/Steel 3/4 Skid Pallet (x=2..45, y=20..28)
    # 3/4 Slatted pallet top deck visible around and between cases (y=20..24)
    pallet_top = [(5, 20), (43, 20), (45, 24), (2, 24)]
    cv.poly(pallet_top, p.c("asphalt", 3))
    cv.hline(5, 43, 20, p.c("asphalt", 1))
    for sy in (21, 23):
        cv.hline(4, 44, sy, p.c("steel", 2))
    cv.hline(2, 44, 24, p.c("steel", 5))  # Crisp sunlit front pallet deck edge

    # Front structural forklift beam (x=2..44, y=25..28) + right 3/4 pallet cheek (x=44..45)
    cv.rect(2, 25, 44, 28, p.c("kuro", 2))
    cv.vline(2, 24, 28, p.c("kuro", 0))
    cv.vline(45, 22, 27, p.c("kuro", 1))
    cv.hline(2, 44, 28, p.c("kuro", 0))

    # Yellow/dark hazard corner chevrons on left & right pallet blocks
    for hx in (3, 5):
        cv.px(hx, 25, p.c("yellow", 4))
        cv.px(hx + 1, 26, p.c("yellow", 3))
    for hx in (40, 42):
        cv.px(hx, 25, p.c("yellow", 4))
        cv.px(hx + 1, 26, p.c("yellow", 3))

    # Two recessed forklift tine entry pockets + center reinforcement block
    for fx0 in (9, 29):
        cv.rect(fx0, 25, fx0 + 7, 27, p.c("ink", 0))
        cv.hline(fx0, fx0 + 7, 25, p.c("kuro", 0))
        cv.hline(fx0 + 1, fx0 + 6, 27, p.c("asphalt", 2))
    cv.rect(19, 25, 26, 27, p.c("steel", 2))
    cv.hline(20, 25, 25, p.c("steel", 4))

    # 3. Rear-Right Stacked Titanium Aux Supply Case (x=25..42, y=4..14)
    # Sits slightly behind the front mana-battery rack for multi-tier 3/4 depth!
    cv.rect(25, 4, 41, 9, p.c("steel", 4))
    cv.hline(26, 40, 4, p.c("steel", 1))
    cv.hline(26, 40, 5, p.c("steel", 5))
    cv.hline(27, 39, 7, p.c("steel", 3))  # Top lid rib
    cv.hline(25, 41, 8, p.c("steel", 6))  # Front lid lip
    cv.rect(25, 9, 41, 13, p.c("steel", 2))
    cv.vline(42, 5, 13, p.c("steel", 1))
    # Emerald/white emergency mana-elixir cross badge peek on upper case
    cv.rect(35, 9, 39, 11, p.c("green", 3))
    cv.px(37, 9, p.c("coolwhite", 5))
    cv.hline(36, 38, 10, p.c("coolwhite", 5))
    cv.px(37, 11, p.c("coolwhite", 4))

    # 4. Left Large Armored Navy Guild Tactical Case (x=4..26, y=4..23)
    # --- 3/4 Ribbed Top Lid Plane (x=4..25, y=4..10) ---
    lid_pts = [(5, 4), (25, 4), (25, 10), (4, 10), (4, 6)]
    cv.poly(lid_pts, p.c("navy", 3))
    cv.hline(5, 25, 4, p.c("navy", 0))
    cv.vline(4, 6, 10, p.c("navy", 0))
    cv.hline(5, 24, 5, p.c("navy", 4))
    # Three raised molded stacking ribs running front-to-back in 3/4 perspective
    for rx in (9, 15, 21):
        cv.vline(rx, 5, 9, p.c("navy", 4))
        cv.vline(rx + 1, 5, 9, p.c("navy", 5))
        cv.vline(rx + 2, 5, 9, p.c("navy", 2))
    # Crisp sunlit front lid rim (y=10)
    cv.hline(4, 25, 10, p.c("navy", 5))

    # Brushed Titanium Armored Corner Bumpers on all 4 corners of the 3/4 lid!
    for cx0, cy0, hi in ((5, 4, 6), (23, 4, 5), (4, 9, 6), (23, 9, 5)):
        cv.rect(cx0, cy0, cx0 + 2, cy0 + 1, p.c("steel", hi - 1))
        cv.px(cx0, cy0, p.c("steel", hi))

    # --- Front Armored Case Face (x=4..25, y=11..23) + 3/4 Right Side Cheek (x=26) ---
    cv.rect(4, 11, 25, 23, p.c("navy", 2))
    cv.vline(4, 10, 23, p.c("navy", 0))
    cv.vline(5, 11, 22, p.c("navy", 3))
    cv.vline(25, 11, 23, p.c("navy", 1))
    cv.vline(26, 5, 23, p.c("navy", 0))  # Recessed shadow crease between cases
    cv.hline(4, 25, 23, p.c("navy", 0))

    # Watertight gasket seam + steel trim lip (y=12)
    cv.hline(5, 24, 12, p.c("kuro", 0))
    cv.hline(5, 24, 13, p.c("steel", 3))
    # Lower Titanium corner guards at case base (y=21..22)
    cv.rect(4, 21, 6, 22, p.c("steel", 4))
    cv.rect(23, 21, 25, 22, p.c("steel", 3))

    # Twin Heavy-Duty Golden Butterfly Latches (x=7..9 and x=20..22, y=11..15)
    for lx in (7, 20):
        cv.rect(lx, 11, lx + 2, 15, p.c("yellow", 2))
        cv.rect(lx, 11, lx + 1, 14, p.c("yellow", 4))
        cv.px(lx, 11, p.c("yellow", 5))
        cv.px(lx + 1, 13, p.c("kuro", 1))

    # Central Golden Hunter Association Crest Plate (x=13..17, y=15..20)
    plate_rows = [
        "YYYYY",
        "YnnnY",
        "YnWnY",
        "YnYnY",
        ".YYY.",
    ]
    cv.stamp_rows(
        13,
        15,
        plate_rows,
        {
            "Y": p.c("yellow", 4),
            "W": p.c("yellow", 5),
            "n": p.c("navy", 0),
        },
    )
    # Tactical serial stencil + cyan mana-grade tag
    cv.hline(6, 10, 19, p.c("teal", 4))
    cv.hline(6, 9, 20, p.c("coolwhite", 4))

    # 5. Right Front Shock-Mounted Cyan Mana-Battery Canister Pod (x=27..44, y=10..24)
    # 3/4 Top Steel Manifold Cap (x=27..43, y=10..13) showing 3 circular canister valve caps!
    cv.rect(27, 10, 43, 13, p.c("steel", 3))
    cv.hline(27, 43, 10, p.c("kuro", 1))
    cv.hline(28, 42, 11, p.c("steel", 5))
    cv.hline(27, 43, 13, p.c("steel", 6))  # Sunlit front manifold rim
    # 3 top pressure valve caps on the 3/4 top manifold
    for vx in (29, 34, 39):
        cv.hline(vx, vx + 2, 11, p.c("kuro", 1))
        cv.px(vx + 1, 11, p.c("teal", 5))
        cv.hline(vx, vx + 2, 12, p.c("steel", 4))

    # Front Open-Frame Containment Rack + 3 Glowing Cyan Mana-Battery Cylinders (y=14..24)
    cv.rect(27, 14, 43, 24, p.c("kuro", 1))
    cv.vline(27, 10, 24, p.c("steel", 4))
    cv.vline(43, 11, 24, p.c("steel", 2))
    cv.vline(44, 12, 23, p.c("kuro", 0))  # 3/4 right cheek
    cv.hline(27, 43, 23, p.c("steel", 4))
    cv.hline(27, 43, 24, p.c("kuro", 0))

    # Render the 3 cylindrical glowing cyan mana-battery cells!
    for idx, cx0 in enumerate((29, 34, 39)):
        # 4px-wide glowing mana plasma tube (cx0 .. cx0+3, y=14..22)
        for cy in range(14, 23):
            if cy == 18:
                # Mid-height dark steel clamp ring around all canisters
                cv.px(cx0, cy, p.c("steel", 4))
                cv.px(cx0 + 1, cy, p.c("steel", 5))
                cv.px(cx0 + 2, cy, p.c("steel", 3))
                cv.px(cx0 + 3, cy, p.c("kuro", 1))
            else:
                cv.px(cx0, cy, p.c("teal", 3))
                cv.px(cx0 + 1, cy, p.c("glass", 6) if cy in (15, 16, 20) else p.c("teal", 5))
                cv.px(cx0 + 2, cy, p.c("teal", 4))
                cv.px(cx0 + 3, cy, p.c("teal", 1))
        # Individual status LED under top rim
        led_col = p.c("green", 5) if idx < 2 else p.c("yellow", 5)
        cv.px(cx0 + 1, 14, led_col)

    # 6. Heavy-Duty Orange/Gold Ratchet Tie-Down Straps (3/4 Top Angle -> Vertical Front)
    # Left strap over Navy case (top x=11->12, front x=11..12 down to pallet hook y=26)
    cv.line(11, 4, 12, 10, p.c("orange", 4))
    cv.vline(11, 10, 25, p.c("orange", 4))
    cv.vline(12, 10, 25, p.c("orange", 2))
    cv.px(11, 10, p.c("yellow", 5))  # Sunlit bend over front edge
    # Steel ratchet tensioner buckle at y=16..18
    cv.rect(11, 16, 12, 18, p.c("steel", 5))
    cv.px(11, 17, p.c("steel", 2))
    cv.px(11, 25, p.c("steel", 4))

    # Right strap routed cleanly along steel divider x=33 between canisters 1 & 2!
    cv.line(32, 4, 33, 13, p.c("orange", 4))
    cv.vline(33, 13, 25, p.c("orange", 4))
    cv.px(33, 13, p.c("yellow", 5))
    cv.rect(33, 18, 33, 19, p.c("steel", 6))
    cv.px(33, 25, p.c("steel", 4))
    # Restore crisp inner highlights on all 3 glowing cyan canisters (29..32, 34..37, 39..42)
    for cx0 in (29, 34, 39):
        cv.vline(cx0 + 1, 15, 17, p.c("glass", 6))
        cv.vline(cx0 + 1, 19, 21, p.c("teal", 5))

    return cv


# ============================================================================
# 5. hg-dng-boss-throne-altar.png (96x96, 6x6)
# ============================================================================


def _draw_obsidian_obelisk(
    cv: PixelCanvas,
    x0: int,
    y_top: int,
    y_bot: int,
    width: int,
    tall_horns: bool,
) -> None:
    """Faceted 3/4 volcanic-obsidian rune obelisk with glowing teal Monarch glyphs."""
    p = cv.pal
    mid_x = x0 + width // 2

    # Pointed faceted obsidian pinnacle (top 6px)
    apex_h = 6 if tall_horns else 4
    for dy in range(apex_h):
        y = y_top + dy
        half = max(1, ((dy + 1) * (width // 2)) // apex_h)
        lx = max(x0, mid_x - half)
        rx = min(x0 + width - 1, mid_x + half)
        for x in range(lx, rx + 1):
            if x == lx:
                col = p.c("kawara", 5)
            elif x < mid_x:
                col = p.c("kawara", 4) if dy < 3 else p.c("kuro", 4)
            elif x == mid_x:
                col = p.c("kawara", 6) if dy <= 2 else p.c("kuro", 5)
            elif x < rx:
                col = p.c("kuro", 2)
            else:
                col = p.c("kuro", 0)
            cv.px(x, y, col)

    # Secondary side shard horn on tall rear obelisks
    if tall_horns:
        cv.vline(x0, y_top + 4, y_top + 8, p.c("kawara", 4))
        cv.px(x0, y_top + 3, p.c("kawara", 5))
        cv.vline(x0 + width - 1, y_top + 5, y_top + 9, p.c("kuro", 1))

    # Main 3/4 faceted shaft (sunlit left bevel, broad front face, shaded right cheek)
    shaft_top = y_top + apex_h
    ped_top = y_bot - 5
    for y in range(shaft_top, ped_top):
        for x in range(x0, x0 + width):
            rel = x - x0
            cracked = (hash2d(x, y, 53) % 19) == 0
            if rel == 0:
                col = p.c("kuro", 0)
            elif rel == 1:
                col = p.c("kawara", 4) if not cracked else p.c("kuro", 2)
            elif rel <= width - 3:
                col = p.c("kuro", 2) if not cracked else p.c("kuro", 1)
            elif rel == width - 2:
                col = p.c("kuro", 1)
            else:
                col = p.c("kuro", 0)
            cv.px(x, y, col)

    # Carved Glowing Teal/Cyan Monarch Runes down the front face
    rune_cx = x0 + (width - 1) // 2
    rune_rows_a = [
        ".T.",
        "TGT",
        ".T.",
        "B.B",
    ]
    rune_rows_b = [
        "BTB",
        ".G.",
        "TGT",
        ".B.",
    ]
    rmap = {
        "G": p.c("glass", 6),
        "T": p.c("teal", 5),
        "B": p.c("blue", 4),
    }
    cv.stamp_rows(rune_cx - 1, shaft_top + 2, rune_rows_a, rmap)
    if ped_top - shaft_top >= 13:
        cv.stamp_rows(rune_cx - 1, shaft_top + 8, rune_rows_b, rmap)
    if ped_top - shaft_top >= 19:
        cv.stamp_rows(rune_cx - 1, shaft_top + 14, rune_rows_a, rmap)

    # Stepped 3/4 Obsidian Plinth Base (y = ped_top .. y_bot)
    cv.hline(x0 - 1, x0 + width, ped_top, p.c("kawara", 4))
    cv.rect(x0 - 1, ped_top + 1, x0 + width, y_bot - 1, p.c("kuro", 2))
    cv.vline(x0 - 1, ped_top + 1, y_bot - 1, p.c("kuro", 3))
    cv.vline(x0 + width, ped_top + 1, y_bot - 1, p.c("kuro", 0))
    cv.hline(x0 - 1, x0 + width, y_bot, p.c("kuro", 0))


def _draw_abyssal_brazier(cv: PixelCanvas, cx: int, cy: int) -> None:
    """Ornate 3/4 obsidian/iron tripod brazier + roaring multi-layered blue/teal flames."""
    p = cv.pal

    # Cyan/blue floor glow halo cast onto surrounding dais stones BEFORE drawing tripod
    for dy in range(-2, 7):
        for dx in range(-9, 10):
            d2 = (dx / 9.0) ** 2 + ((dy - 3) / 4.5) ** 2
            if 0.35 < d2 <= 1.0 and cv.is_opaque(cx + dx, cy + dy):
                if (dx + dy) % 2 == 0:
                    cv.px(cx + dx, cy + dy, p.c("blue", 1 if d2 > 0.7 else 2))

    # Tripod pedestal & clawed iron basin (cy .. cy+9)
    cv.rect(cx - 4, cy + 5, cx + 4, cy + 8, p.c("kuro", 1))
    cv.hline(cx - 5, cx + 5, cy + 9, p.c("ink", 0))
    # Clawed legs
    cv.line(cx - 3, cy + 4, cx - 5, cy + 8, p.c("steel", 3))
    cv.line(cx + 3, cy + 4, cx + 5, cy + 8, p.c("kuro", 2))
    cv.vline(cx, cy + 4, cy + 8, p.c("steel", 2))

    # 3/4 Wide Flared Brazier Bowl (cx-6..cx+6, cy..cy+4)
    cv.hline(cx - 6, cx + 6, cy, p.c("steel", 4))
    cv.px(cx - 6, cy - 1, p.c("steel", 5))  # Spiked rim horn left
    cv.px(cx + 6, cy - 1, p.c("steel", 3))  # Spiked rim horn right
    cv.px(cx, cy + 1, p.c("teal", 4))       # Center rim rune stud
    cv.rect(cx - 5, cy + 1, cx + 5, cy + 3, p.c("kuro", 2))
    cv.hline(cx - 5, cx - 1, cy + 1, p.c("steel", 3))
    cv.hline(cx - 4, cx + 4, cy + 4, p.c("kuro", 0))

    # Roaring Multi-Tongued Abyssal Blue/Teal Flame (cy-14 .. cy)
    flame_rows = [
        ".....b.....",
        "....bTb....",
        "...bTTTb...",
        "..bTTGtTb..",
        "..bTGGGtb.b",
        ".bTTGGGTTbb",
        ".bTGGWWGTb.",
        "bbTGWWWWGTb",
        "bTTGWWWWTTb",
        ".bTTWWWWTTb",
        "..bTGGGGTb.",
    ]
    cv.stamp_rows(
        cx - 5,
        cy - 10,
        flame_rows,
        {
            "b": p.c("blue", 3),
            "t": p.c("blue", 4),
            "T": p.c("teal", 4),
            "G": p.c("teal", 5),
            "W": p.c("coolwhite", 5),
        },
    )
    # Floating detached ember sparks above flame
    cv.px(cx - 2, cy - 12, p.c("teal", 5))
    cv.px(cx + 2, cy - 13, p.c("blue", 4))
    cv.px(cx, cy - 15, p.c("blue", 3))


def build_boss_throne_altar(pal: LockedPalette) -> PixelCanvas:
    """Monumental 3/4 Abyssal Monarch Obsidian Throne & 3-Step Octagonal Dais (96x96, 6x6).

    Designed with unmistakable 3/4 top-down monumentality:
      - Broad 3/4 octagonal basalt/obsidian dais court (x=8..87, y=33..72) showing wide
        ashlar flagstone masonry & foreshortened glowing Abyssal Magic Circle + mana veins
      - 3 cascading grand front steps (y=68..91) with distinct lit horizontal treads, dark
        risers, royal navy/teal rune runner, and stepped octagonal cheek buttresses
      - Rear sanctuary parapet + 4 faceted obsidian rune obelisks
      - 2 flanking cast-iron braziers burning with multi-layered blue/teal abyssal fire
      - Towering horned volcanic-obsidian Monarch high-throne with 3/4 seat slab, clawed
        armrests, and branching glowing cyan rune veins
    """
    cv = PixelCanvas(96, 96, pal)
    p = pal

    # 1. Grounded Abyssal Base Shadow Skirt (snug under oct_base, zero stray corner gaps)
    shadow_pts = [
        (5, 78), (8, 76), (87, 76), (90, 78),
        (90, 81), (77, 91), (68, 93), (27, 93), (18, 91), (5, 81),
    ]
    cv.poly(shadow_pts, p.c("ink", 0))

    # 2. Outer 3-Step Octagonal Dais Cliff & Stepped Buttresses (x=6..89, y=34..90)
    # Lower octagonal tier body
    oct_base = [
        (22, 34), (73, 34),
        (89, 46), (89, 79),
        (76, 89), (19, 89),
        (6, 79), (6, 46),
    ]
    cv.poly(oct_base, p.c("kuro", 1))

    # Carve 3 stepped horizontal ledges along the left & right octagonal wings (y=68..89)
    # Tier 1 (lowest outer step ledge, y=80..88)
    wing_t1_l = [(6, 74), (29, 80), (29, 89), (19, 89), (6, 79)]
    wing_t1_r = [(89, 74), (66, 80), (66, 89), (76, 89), (89, 79)]
    cv.poly(wing_t1_l, p.c("kuro", 1))
    cv.poly(wing_t1_r, p.c("kuro", 0))
    cv.line(6, 74, 19, 84, p.c("asphalt", 3))
    cv.hline(19, 28, 84, p.c("asphalt", 3))
    cv.hline(67, 76, 84, p.c("asphalt", 2))
    cv.line(76, 84, 89, 74, p.c("asphalt", 2))

    # Tier 2 (middle octagonal step ledge, y=73..83)
    cv.line(7, 68, 20, 78, p.c("asphalt", 4))
    cv.hline(20, 28, 78, p.c("asphalt", 4))
    cv.hline(67, 75, 78, p.c("asphalt", 3))
    cv.line(75, 78, 88, 68, p.c("asphalt", 3))
    # Ashlar vertical block joints along outer dais risers
    for wy in (76, 82, 86):
        for wx in range(10, 86, 9):
            if cv.is_opaque(wx, wy):
                cv.vline(wx, wy, min(89, wy + 3), p.c("kuro", 0))

    # 3. Broad 3/4 Octagonal Upper Dais Flagstone Court (x=8..87, y=35..71)
    court_pts = [
        (23, 35), (72, 35),
        (87, 46), (87, 61),
        (74, 71), (21, 71),
        (8, 61), (8, 46),
    ]
    cv.poly(court_pts, p.c("asphalt", 2))

    # Texture the upper court with staggered 3/4 Beodeul-scale obsidian flagstones (6px courses)
    for y in range(35, 72):
        course = (y - 35) // 6
        is_mortar_h = ((y - 35) % 6) == 0
        row_shift = (course % 2) * 7
        for x in range(8, 88):
            if not cv.is_opaque(x, y):
                continue
            # Keep inside court_pts region
            if y > 61 and (x < 8 + (y - 61) * 13 // 10 or x > 87 - (y - 61) * 13 // 10):
                continue
            is_mortar_v = ((x + row_shift) % 14) == 0
            hval = hash2d(x // 2, y // 2, 31)
            if is_mortar_h or is_mortar_v:
                col = p.c("kuro", 1)
            elif ((y - 35) % 6) == 1 and ((x + row_shift) % 14) in (2, 3, 4, 5):
                col = p.c("asphalt", 3)  # Subtle top-edge slab bevel
            elif hval < 55:
                col = p.c("kuro", 2)
            elif hval < 185:
                col = p.c("asphalt", 2)
            else:
                col = p.c("kawara", 1)
            cv.px(x, y, col)

    # Crisp sunlit octagonal cornice rim around the upper court perimeter!
    cv.line(8, 46, 23, 35, p.c("asphalt", 4))
    cv.hline(23, 72, 35, p.c("asphalt", 3))
    cv.line(72, 35, 87, 46, p.c("asphalt", 3))
    cv.vline(8, 46, 61, p.c("asphalt", 4))
    cv.vline(87, 46, 61, p.c("asphalt", 2))
    cv.line(8, 61, 21, 71, p.c("kuro", 5))
    cv.hline(21, 74, 71, p.c("kuro", 5))
    cv.line(74, 71, 87, 61, p.c("kuro", 4))

    # 4. Rear Carved Sanctuary Wall Behind Throne & Dais (x=21..74, y=21..37)
    wall_pts = [(21, 30), (33, 21), (62, 21), (74, 30), (74, 37), (21, 37)]
    cv.poly(wall_pts, p.c("kuro", 2))
    # Ashlar courses strictly clipped inside wall_pts (no horizontal whiskers!)
    for wy in range(23, 37, 4):
        for wx in range(22, 74):
            if cv.is_opaque(wx, wy):
                cv.px(wx, wy, p.c("kuro", 1))
    cv.line(21, 30, 33, 21, p.c("kawara", 4))
    cv.line(62, 21, 74, 30, p.c("kuro", 3))
    # Recessed glowing rune niches on left & right rear wall wings
    for nx in (26, 67):
        cv.rect(nx - 2, 28, nx + 2, 35, p.c("kuro", 0))
        cv.vline(nx, 29, 34, p.c("teal", 3))
        cv.px(nx, 30, p.c("teal", 5))

    # 5. Foreshortened 3/4 Glowing Abyssal Magic Seal on the Dais Court (cx=47.5, cy=56)
    scx, scy = 47.5, 56.5
    rx_o, ry_o = 22.0, 9.5
    rx_i, ry_i = 15.5, 6.5
    for y in range(45, 69):
        for x in range(23, 73):
            dx = (x - scx) / rx_o
            dy = (y - scy) / ry_o
            r1 = math.sqrt(dx * dx + dy * dy)
            dx2 = (x - scx) / rx_i
            dy2 = (y - scy) / ry_i
            r2 = math.sqrt(dx2 * dx2 + dy2 * dy2)
            if 0.92 <= r1 <= 1.04:
                cv.px(x, y, p.c("teal", 4) if (x + y) % 3 != 0 else p.c("glass", 5))
            elif 0.84 <= r1 < 0.92:
                cv.px(x, y, p.c("blue", 2))
            elif 0.90 <= r2 <= 1.06:
                cv.px(x, y, p.c("blue", 4) if (x + y) % 2 == 0 else p.c("teal", 3))

    # Intersecting 3/4 foreshortened hexagram rune lines inside the seal
    tri_a = [(48, 47), (64, 61), (31, 61)]
    tri_b = [(48, 65), (64, 52), (31, 52)]
    for i in range(3):
        p0, p1 = tri_a[i], tri_a[(i + 1) % 3]
        cv.line(p0[0], p0[1], p1[0], p1[1], p.c("teal", 3))
        q0, q1 = tri_b[i], tri_b[(i + 1) % 3]
        cv.line(q0[0], q0[1], q1[0], q1[1], p.c("blue", 4))

    # Glowing nexus rune nodes & center Abyssal eye sigil on floor
    for nx, ny in [(48, 47), (64, 61), (31, 61), (48, 65), (64, 52), (31, 52), (26, 56), (69, 56)]:
        cv.px(nx, ny, p.c("glass", 6))
    cv.rect(45, 55, 50, 58, p.c("blue", 3))
    cv.hline(46, 49, 56, p.c("teal", 5))
    cv.hline(47, 48, 56, p.c("glass", 6))

    # Branching cyan mana-vein cracks coursing across the court stones
    cv.line(26, 56, 18, 53, p.c("teal", 2))
    cv.line(69, 56, 77, 53, p.c("teal", 2))
    cv.line(48, 65, 48, 70, p.c("teal", 4))

    # 6. Central 3-Step Monumental Grand Stairway & Cheek Buttresses (x=28..67, y=68..92)
    # 3 cascading steps: each step has a 4px lit 3/4 horizontal tread + 3px dark carved riser!
    steps = [
        (71, 74, 75, 77),  # Step 3 (top step down from court)
        (78, 81, 82, 84),  # Step 2 (middle step)
        (85, 88, 89, 91),  # Step 1 (bottom arrival step)
    ]
    for tread_y0, tread_y1, riser_y0, riser_y1 in steps:
        # Stone horizontal 3/4 tread (x=32..63)
        cv.rect(32, tread_y0, 63, tread_y1, p.c("asphalt", 3))
        cv.hline(32, 63, tread_y0, p.c("kuro", 5))  # Crisp sunlit nose edge of step!
        for jx in (36, 60):
            cv.vline(jx, tread_y0, tread_y1, p.c("asphalt", 2))
        # Royal Navy & Glowing Cyan-Rune Runner Carpet down center (x=40..55)
        cv.rect(40, tread_y0, 55, tread_y1, p.c("navy", 3))
        cv.hline(40, 55, tread_y0, p.c("navy", 4))
        cv.vline(40, tread_y0, tread_y1, p.c("teal", 4))
        cv.vline(41, tread_y0, tread_y1, p.c("blue", 4))
        cv.vline(54, tread_y0, tread_y1, p.c("blue", 4))
        cv.vline(55, tread_y0, tread_y1, p.c("teal", 4))
        cv.px(47, tread_y0 + 1, p.c("teal", 5))
        cv.px(48, tread_y0 + 1, p.c("glass", 6))

        # Vertical carved stone riser (riser_y0..riser_y1)
        cv.rect(32, riser_y0, 63, riser_y1, p.c("kuro", 1))
        cv.hline(32, 63, riser_y1, p.c("kuro", 0))
        # Runner drape over vertical riser
        cv.rect(40, riser_y0, 55, riser_y1, p.c("navy", 1))
        cv.vline(40, riser_y0, riser_y1, p.c("teal", 2))
        cv.vline(55, riser_y0, riser_y1, p.c("teal", 2))

    # Heavy Stepped Cheek-Wall Stringers Framing the Stairs (Left x=28..32, Right x=63..67)
    for bx0, is_left in ((28, True), (63, False)):
        cv.rect(bx0, 68, bx0 + 4, 92, p.c("kuro", 2))
        cv.vline(bx0, 68, 92, p.c("kawara", 4) if is_left else p.c("kuro", 3))
        cv.vline(bx0 + 4, 68, 92, p.c("kuro", 0))
        # Stepped sloped top caps + glowing rune studs
        for sy_cap in (68, 75, 82, 89):
            cv.hline(bx0, bx0 + 4, sy_cap, p.c("kuro", 5))
            cv.px(bx0 + 2, sy_cap + 2, p.c("teal", 4))
        cv.hline(bx0, bx0 + 4, 92, p.c("kuro", 0))

    # 7. Four Abyssal Rune Obelisks (2 Rear Tall Horned + 2 Front Wing Sentinels)
    _draw_obsidian_obelisk(cv, x0=14, y_top=9, y_bot=46, width=9, tall_horns=True)
    _draw_obsidian_obelisk(cv, x0=73, y_top=9, y_bot=46, width=9, tall_horns=True)
    _draw_obsidian_obelisk(cv, x0=9, y_top=43, y_bot=70, width=7, tall_horns=False)
    _draw_obsidian_obelisk(cv, x0=80, y_top=43, y_bot=70, width=7, tall_horns=False)

    # 8. Monumental Horned Obsidian Monarch High-Throne (x=30..65, y=3..49)
    # Throne sub-plinth (1 raised step on the rear court, x=30..65, y=42..49)
    cv.rect(30, 42, 65, 45, p.c("asphalt", 3))
    cv.hline(30, 65, 42, p.c("kuro", 5))
    cv.rect(30, 46, 65, 48, p.c("kuro", 1))
    cv.hline(29, 66, 49, p.c("kuro", 0))
    for rx in (35, 47, 48, 60):
        cv.px(rx, 47, p.c("teal", 4))

    # --- Towering Jagged Volcanic-Obsidian Spire Backrest (x=31..64, y=3..35) ---
    # Outer sweeping Monarch horns (flaring outward at x=31..38 and x=57..64)
    left_horn = [(31, 9), (35, 12), (39, 18), (38, 30), (33, 27), (31, 16)]
    right_horn = [(64, 9), (60, 12), (56, 18), (57, 30), (62, 27), (64, 16)]
    cv.poly(left_horn, p.c("kuro", 2))
    cv.poly(right_horn, p.c("kuro", 1))
    cv.line(31, 9, 35, 12, p.c("kawara", 5))
    cv.line(31, 9, 31, 16, p.c("kawara", 4))
    cv.line(64, 9, 60, 12, p.c("kawara", 4))
    cv.line(64, 9, 64, 16, p.c("kuro", 0))

    # Inner twin obsidian crown blades (peaks at x=41, y=6 and x=54, y=6)
    l_spire = [(41, 6), (45, 12), (45, 32), (37, 32), (37, 14)]
    r_spire = [(54, 6), (58, 14), (58, 32), (50, 32), (50, 12)]
    cv.poly(l_spire, p.c("kuro", 2))
    cv.poly(r_spire, p.c("kuro", 2))
    cv.line(41, 6, 37, 14, p.c("kawara", 5))
    cv.vline(41, 6, 15, p.c("kawara", 4))
    cv.line(54, 6, 50, 12, p.c("kawara", 4))
    cv.line(54, 6, 58, 14, p.c("kuro", 0))

    # Central Sovereign Pinnacle Spire (peak at x=47..48, y=3!)
    c_spire = [(47, 3), (48, 3), (53, 12), (53, 33), (42, 33), (42, 12)]
    cv.poly(c_spire, p.c("kuro", 2))
    cv.line(47, 3, 42, 12, p.c("kawara", 6))
    cv.line(48, 3, 53, 12, p.c("kuro", 4))
    cv.vline(47, 4, 12, p.c("kawara", 4))

    # Recessed dark obsidian backrest panel (x=39..56, y=14..32) + faceted bezel
    cv.rect(39, 14, 56, 32, p.c("kuro", 1))
    cv.frame_rect(39, 14, 56, 32, p.c("kawara", 4), p.c("kawara", 4), p.c("kuro", 0), p.c("kuro", 0))

    # Glowing Abyssal Sovereign Core Diamond & Branching Cyan Rune Veins on Backrest!
    diamond_rows = [
        "...bb...",
        "..bTTb..",
        ".bTGGTb.",
        "bTGWWGTb",
        ".bTGGTb.",
        "..bTTb..",
        "...bb...",
    ]
    cv.stamp_rows(
        44,
        16,
        diamond_rows,
        {
            "b": p.c("blue", 3),
            "T": p.c("teal", 4),
            "G": p.c("teal", 5),
            "W": p.c("glass", 6),
        },
    )
    # Branching glowing rune veins up into spires & outward to armrests
    cv.line(44, 19, 40, 15, p.c("teal", 4))
    cv.line(51, 19, 55, 15, p.c("teal", 4))
    cv.line(47, 15, 47, 9, p.c("teal", 3))
    cv.line(43, 23, 40, 28, p.c("blue", 4))
    cv.line(52, 23, 55, 28, p.c("blue", 4))
    cv.line(34, 15, 36, 22, p.c("teal", 4))
    cv.line(61, 15, 59, 22, p.c("teal", 4))

    # --- Broad 3/4 Throne Seat Slab, Royal Banner & Clawed Armrests (x=33..62, y=27..46) ---
    # 3/4 Horizontal Seat Cushion Plane (x=38..57, y=32..37)
    cv.rect(38, 32, 57, 37, p.c("navy", 2))
    cv.hline(38, 57, 32, p.c("navy", 1))
    cv.hline(38, 57, 33, p.c("navy", 3))
    cv.hline(38, 57, 36, p.c("navy", 4))  # Crisp sunlit front edge of 3/4 seat!
    cv.hline(38, 57, 37, p.c("kuro", 4))

    #Seat base & draped royal Abyssal banner tabard (x=38..57, y=38..45)
    cv.rect(38, 38, 57, 45, p.c("kuro", 1))
    cv.rect(44, 37, 51, 45, p.c("navy", 2))
    cv.vline(44, 37, 45, p.c("teal", 4))
    cv.vline(51, 37, 45, p.c("teal", 4))
    cv.vline(47, 38, 43, p.c("glass", 5))
    cv.vline(48, 38, 43, p.c("teal", 4))

    # Massive Sculpted 3/4 Obsidian Armrests (Left x=33..38, Right x=57..62, y=27..45)
    for ax0, is_l in ((33, True), (57, False)):
        # 3/4 Sloped top rest plane (y=27..32)
        cv.rect(ax0, 27, ax0 + 5, 32, p.c("kuro", 3))
        cv.hline(ax0, ax0 + 5, 27, p.c("kawara", 4))
        cv.hline(ax0, ax0 + 5, 32, p.c("kawara", 5))  # Front knuckle highlight!
        # Front vertical carved skull/claw pillar (y=33..45)
        cv.rect(ax0, 33, ax0 + 5, 45, p.c("kuro", 2))
        cv.vline(ax0, 27, 45, p.c("kawara", 4) if is_l else p.c("kuro", 3))
        cv.vline(ax0 + 5, 27, 45, p.c("kuro", 0))
        # Glowing cyan soul-gem set into front armrest knuckle!
        cv.rect(ax0 + 2, 34, ax0 + 3, 35, p.c("teal", 5))
        cv.px(ax0 + 2, 34, p.c("glass", 6))
        # Carved claw talons gripping plinth at y=43..45
        cv.px(ax0 + 1, 44, p.c("kawara", 4))
        cv.px(ax0 + 3, 44, p.c("kawara", 4))
        cv.hline(ax0, ax0 + 5, 45, p.c("kuro", 0))

    # 9. Two Flanking Cast-Iron & Obsidian Blue-Flame Braziers on Front Court Wings
    _draw_abyssal_brazier(cv, cx=22, cy=61)
    _draw_abyssal_brazier(cv, cx=73, cy=61)

    return cv


# ============================================================================
# 6. hg-dng-ancient-statue-knight.png (64x80, 4x5)
# ============================================================================


def _shade_stone_span(
    cv: PixelCanvas,
    x0: int,
    x1: int,
    y: int,
    weathered_seed: int = 19,
    bright_shift: int = 0,
) -> None:
    """Cylindrical 3/4 top-left sunlit weathered temple limestone shading across [x0..x1]."""
    p = cv.pal
    if x0 > x1:
        return
    w = max(1, x1 - x0)
    for x in range(x0, x1 + 1):
        if x == x0:
            cv.px(x, y, p.c("stone", 1))
            continue
        if x == x1:
            cv.px(x, y, p.c("stone", 0))
            continue
        t = (x - x0) / float(w)
        # Cylindrical top-left light curve: peak at t=0.22, shadow core at t=0.78, subtle rim at t=0.92
        if t < 0.30:
            lvl = 5 + bright_shift
        elif t < 0.55:
            lvl = 4 + bright_shift
        elif t < 0.80:
            lvl = 3
        else:
            lvl = 2
        if (hash2d(x, y, weathered_seed) % 13) == 0:
            lvl -= 1
        cv.px(x, y, p.c("stone", max(1, min(6, lvl))))


def build_ancient_statue_knight(pal: LockedPalette) -> PixelCanvas:
    """Towering 3/4 Ancient Temple Guardian Knight Statue (64x80, 4x5).

    Heroic monumental proportion (y=2..77) with genuine 3/4 stone chiaroscuro:
      - 2-tier rune-etched temple stone plinth (y=53..76) with broad 10px-deep 3/4
        octagonal top slab, glowing teal rune frieze, mossy crevices & sword socket cracks
      - Draped carved stone sentinel cloak behind shoulders & legs for silhouette depth
      - Articulated stone sabatons, cylindrical greaves, winged poleyns & fluted tassets
      - Broad weathered plate cuirass + massive 3-lame 3/4 winged pauldrons
      - Winged temple great-helm with deep T-visor & piercing glowing teal guardian eyes
      - Clasped stone gauntlets holding a rune-inlaid two-handed greatsword planted upright
    """
    cv = PixelCanvas(64, 80, pal)
    p = pal

    # 1. Grounded 2-tone Contact Shadow (x=6..58, y=73..78)
    cv.contact_shadow_oval(32.0, 75.5, 25.5, 2.8, p.c("ink", 0), p.c("pavement", 0), jagged=True)

    # 2. 2-Tier Rune-Etched Weathered Stone Plinth (x=8..55, y=53..76)
    # Lower Stepped Base Slab (x=8..55, y=69..75)
    base_pts = [(11, 69), (52, 69), (55, 71), (55, 75), (8, 75), (8, 71)]
    cv.poly(base_pts, p.c("stone", 2))
    cv.hline(11, 52, 69, p.c("stone", 5))
    cv.hline(9, 36, 70, p.c("stone", 5))
    cv.hline(37, 54, 70, p.c("stone", 4))
    cv.rect(9, 71, 54, 74, p.c("stone", 2))
    cv.rect(9, 71, 28, 73, p.c("stone", 3))
    for jx in (17, 27, 38, 47):
        cv.vline(jx, 71, 74, p.c("stone", 1))
    # Ancient temple moss tucked into lower plinth joints
    for mx, my in [(16, 74), (17, 74), (18, 73), (46, 74), (47, 74), (48, 73)]:
        cv.px(mx, my, p.c("moss", 2 if (mx + my) % 2 == 0 else 3))
    cv.hline(8, 55, 75, p.c("stone", 0))

    # Recessed Rune Frieze Waist (x=11..52, y=62..69)
    cv.rect(11, 62, 52, 69, p.c("stone", 1))
    cv.vline(11, 62, 69, p.c("stone", 0))
    cv.vline(52, 62, 69, p.c("stone", 0))
    # Inner carved rune tablet (x=14..49, y=63..68)
    cv.rect(14, 63, 49, 68, p.c("kawara", 1))
    cv.hline(14, 49, 63, p.c("stone", 0))
    cv.hline(14, 49, 68, p.c("stone", 3))
    # Faint connecting mana groove + 5 glowing Teal/Cyan Ancient Temple Runes!
    cv.hline(16, 47, 65, p.c("teal", 1))
    for rx in (18, 25, 32, 39, 45):
        cv.px(rx, 64, p.c("teal", 4))
        cv.px(rx - 1, 65, p.c("teal", 3))
        cv.px(rx, 65, p.c("glass", 6))
        cv.px(rx + 1, 65, p.c("teal", 4))
        cv.px(rx, 66, p.c("teal", 3))
        cv.px(rx, 67, p.c("blue", 3))

    # Broad 3/4 Chamfered Plinth Top Platform (x=10..53, y=52..62) — 10px visible top surface!
    top_pts = [
        (15, 52), (48, 52),
        (53, 56), (53, 60),
        (49, 62), (14, 62),
        (10, 60), (10, 56),
    ]
    cv.poly(top_pts, p.c("stone", 4))
    # Ashlar slab seams & sunlit bevel on the 3/4 plinth top
    for py in range(53, 61):
        for px_i in range(11, 53):
            if not cv.is_opaque(px_i, py):
                continue
            if py in (56, 59) or (px_i in (22, 41) and py >= 53):
                cv.px(px_i, py, p.c("stone", 3))
            elif px_i < 31 and py <= 58:
                cv.px(px_i, py, p.c("stone", 5))
    # Crisp sunlit front cornice lip (y=60..61) + shadow lip (y=62)
    cv.line(10, 56, 15, 52, p.c("stone", 6))
    cv.hline(15, 48, 52, p.c("stone", 2))
    cv.line(10, 60, 14, 62, p.c("stone", 5))
    cv.hline(14, 38, 61, p.c("stone", 6))
    cv.hline(39, 49, 61, p.c("stone", 5))
    cv.hline(14, 49, 62, p.c("stone", 2))

    # Cracked impact fracture around greatsword socket at (31..32, 57..59)
    cv.line(30, 58, 25, 56, p.c("stone", 1))
    cv.line(33, 58, 38, 60, p.c("stone", 1))
    cv.px(26, 57, p.c("stone", 6))

    # 3. Draped Carved Stone Sentinel Cloak Behind Armor & Legs (x=13..50, y=19..55)
    cloak_pts = [(17, 19), (46, 19), (50, 54), (45, 56), (18, 56), (13, 54)]
    cv.poly(cloak_pts, p.c("pavement", 2))
    # Vertical fluted stone drapery folds in deep shadow so foreground knight pops!
    for cy in range(20, 56):
        spread = (cy - 20) // 9
        lx = 16 - spread
        rx = 47 + spread
        for cx in range(lx, rx + 1):
            if not cv.is_opaque(cx, cy):
                continue
            if cx in (lx, rx):
                col = p.c("stone", 0)
            elif (cx - lx) in (2, 6):
                col = p.c("pavement", 3)
            elif (cx - lx) in (4, 8) or (rx - cx) in (3, 6):
                col = p.c("pavement", 1)
            else:
                col = p.c("kawara", 2) if cx < 32 else p.c("pavement", 1)
            cv.px(cx, cy, col)

    # 4. Armored Sabatons, Cylindrical Greaves, Winged Poleyns & Tassets (y=34..57)
    for leg_x0, is_left_leg in ((19, True), (37, False)):
        b_shift = 1 if is_left_leg else 0
        # Upper thigh cuisse + fluted tasset plate (y=35..40)
        for y in range(35, 41):
            _shade_stone_span(cv, leg_x0 - 1, leg_x0 + 8, y, 29, b_shift)
        cv.hline(leg_x0, leg_x0 + 7, 37, p.c("stone", 2))
        cv.hline(leg_x0, leg_x0 + 7, 40, p.c("stone", 1))

        # Winged Knee Poleyn (y=41..44)
        cv.hline(leg_x0 - 1, leg_x0 + 8, 41, p.c("stone", 6 if is_left_leg else 5))
        for y in range(42, 45):
            _shade_stone_span(cv, leg_x0 - 1, leg_x0 + 8, y, 37, b_shift)
        cv.px(leg_x0 + 3, 42, p.c("ibushi", 6))
        cv.hline(leg_x0, leg_x0 + 7, 44, p.c("stone", 1))

        # Cylindrical Stone Greave (y=45..52)
        for y in range(45, 53):
            _shade_stone_span(cv, leg_x0, leg_x0 + 7, y, 41, b_shift)
            # Central vertical shin ridge!
            cv.px(leg_x0 + 2, y, p.c("stone", 6 if is_left_leg else 5))

        # 3/4 Armored Sabaton Foot Planted on Plinth Top (y=53..57)
        cv.hline(leg_x0 - 1, leg_x0 + 8, 53, p.c("stone", 5))
        cv.hline(leg_x0, leg_x0 + 7, 54, p.c("stone", 6 if is_left_leg else 5))  # 3/4 top of foot!
        cv.hline(leg_x0 - 1, leg_x0 + 8, 55, p.c("stone", 4))
        cv.hline(leg_x0 - 1, leg_x0 + 8, 56, p.c("stone", 2))
        cv.hline(leg_x0 - 1, leg_x0 + 8, 57, p.c("stone", 0))

    # 5. Broad Weathered Plate Cuirass & Gorget (x=19..44, y=17..35)
    for y in range(18, 35):
        taper = max(0, (y - 25) // 3)
        _shade_stone_span(cv, 19 + taper, 44 - taper, y, 61, 1 if y < 25 else 0)
    # Sculpted breastplate center ridge + pectoral plate bevels
    cv.vline(31, 19, 26, p.c("stone", 6))
    cv.vline(32, 19, 26, p.c("stone", 3))
    cv.line(21, 25, 29, 27, p.c("stone", 2))
    cv.line(21, 26, 29, 28, p.c("stone", 5))
    cv.line(42, 25, 34, 27, p.c("stone", 1))
    # Weathered ancient battle scar across left breastplate!
    cv.line(23, 21, 27, 24, p.c("stone", 1))
    cv.line(23, 22, 27, 25, p.c("stone", 6))
    # Raised Armored Gorget Collar (x=23..40, y=17..19)
    cv.hline(23, 40, 17, p.c("stone", 6))
    cv.hline(23, 40, 18, p.c("stone", 4))
    cv.hline(24, 39, 19, p.c("stone", 1))

    # 6. Massive 3-Lame 3/4 Winged Pauldrons (Left x=9..22, Right x=41..54, y=15..29)
    # Left sunlit pauldron (shows broad upward-facing 3/4 top stone surface!)
    l_pauldron = [(16, 15), (22, 16), (22, 27), (11, 29), (9, 24), (11, 18)]
    cv.poly(l_pauldron, p.c("stone", 4))
    cv.line(11, 18, 16, 15, p.c("stone", 1))
    # 3/4 Top stone dome of left pauldron
    cv.poly([(16, 16), (21, 17), (20, 21), (11, 20), (12, 18)], p.c("stone", 6))
    # Overlapping 3-lame articulation bands
    for ly in (21, 25):
        cv.line(10, ly + 1, 21, ly - 1, p.c("stone", 1))
        cv.line(10, ly + 2, 21, ly, p.c("stone", 5))
    cv.line(9, 24, 11, 29, p.c("stone", 1))
    cv.line(11, 29, 22, 27, p.c("stone", 0))

    # Right shaded pauldron (x=41..54, y=15..29)
    r_pauldron = [(47, 15), (52, 18), (54, 24), (52, 29), (41, 27), (41, 16)]
    cv.poly(r_pauldron, p.c("stone", 3))
    cv.line(47, 15, 52, 18, p.c("stone", 1))
    # 3/4 Top stone dome of right pauldron
    cv.poly([(42, 17), (47, 16), (51, 19), (51, 21), (43, 21)], p.c("stone", 5))
    for ry in (21, 25):
        cv.line(42, ry - 1, 53, ry + 1, p.c("stone", 1))
        cv.line(42, ry, 53, ry + 2, p.c("stone", 4))
    cv.line(54, 24, 52, 29, p.c("stone", 0))
    cv.line(41, 27, 52, 29, p.c("stone", 0))

    # Moss accent on right pauldron crevice
    cv.px(49, 22, p.c("moss", 2))
    cv.px(50, 22, p.c("moss", 3))

    # 7. Winged Temple Great-Helm & Piercing Glowing Teal Eyes (x=15..48, y=2..18)
    # Sweeping Carved Feather Helm Wings with soft stone outer contour (pops on all backgrounds!)
    l_wing_rows = [
        "c........",
        "cWc......",
        "cWWc.....",
        ".HWWs....",
        ".cHWWs...",
        "..HWWWs..",
        "..cHWWWs.",
        "...cHWWWs",
        "....cHWWs",
        ".....cHWs",
        "......mms",
    ]
    r_wing_rows = [row[::-1] for row in l_wing_rows]
    cv.stamp_rows(
        15,
        3,
        l_wing_rows,
        {
            "c": p.c("stone", 2),
            "W": p.c("stone", 6),
            "H": p.c("stone", 5),
            "m": p.c("stone", 3),
            "s": p.c("stone", 1),
        },
    )
    cv.stamp_rows(
        40,
        3,
        r_wing_rows,
        {
            "c": p.c("stone", 1),
            "W": p.c("stone", 5),
            "H": p.c("stone", 4),
            "m": p.c("stone", 2),
            "s": p.c("stone", 0),
        },
    )

    # Central Domed & Crested Great-Helm (x=24..39, y=3..18)
    for y in range(4, 18):
        inset = 2 if y == 4 else (1 if y in (5, 17) else 0)
        _shade_stone_span(cv, 24 + inset, 39 - inset, y, 83, 1 if y <= 9 else 0)
    cv.hline(26, 37, 3, p.c("stone", 1))
    # Raised central helm comb/crest (x=31..32, y=2..10)
    cv.vline(31, 2, 10, p.c("stone", 6))
    cv.vline(32, 2, 10, p.c("stone", 4))
    cv.px(31, 2, p.c("ibushi", 6))

    # Deep Shadowed T-Visor Recess & Glowing Teal Guardian Eyes (x=26..37, y=9..16)
    cv.hline(26, 37, 9, p.c("stone", 6))  # Prominent brow ridge above visor!
    cv.rect(26, 10, 37, 12, p.c("ink", 0))
    cv.rect(31, 12, 32, 16, p.c("ink", 0))  # Vertical nasal/breathing T-slit
    # Left & Right Piercing Glowing Teal Eyes + subtle cyan cheek bounce
    cv.px(27, 11, p.c("teal", 3))
    cv.px(28, 11, p.c("glass", 6))
    cv.px(29, 11, p.c("teal", 5))
    cv.px(34, 11, p.c("teal", 5))
    cv.px(35, 11, p.c("glass", 6))
    cv.px(36, 11, p.c("teal", 3))
    cv.px(27, 12, p.c("teal", 2))
    cv.px(36, 12, p.c("teal", 2))
    # Breathing vents on lower faceplates
    cv.px(28, 15, p.c("stone", 1))
    cv.px(35, 15, p.c("stone", 1))
    cv.hline(26, 37, 17, p.c("stone", 1))

    # 8. Articulated Forearms, Clasped Gauntlets & Upright Two-Handed Rune Greatsword
    # Vambraces angling smoothly inward from lower pauldrons to the sword hilt (y=24..31)
    cv.poly([(13, 25), (21, 24), (27, 26), (26, 31), (17, 31), (14, 29)], p.c("stone", 5))
    cv.line(13, 25, 14, 29, p.c("stone", 1))
    cv.line(14, 29, 17, 31, p.c("stone", 1))
    cv.line(17, 31, 26, 31, p.c("stone", 1))
    cv.poly([(42, 24), (50, 25), (49, 29), (46, 31), (37, 31), (36, 26)], p.c("stone", 3))
    cv.line(50, 25, 49, 29, p.c("stone", 0))
    cv.line(49, 29, 46, 31, p.c("stone", 0))
    cv.line(37, 31, 46, 31, p.c("stone", 0))

    # Faceted Pommel above hands (x=29..34, y=20..23)
    cv.rect(30, 20, 33, 22, p.c("ibushi", 5))
    cv.px(30, 20, p.c("ibushi", 6))
    cv.px(31, 21, p.c("teal", 5))
    cv.px(32, 21, p.c("teal", 4))
    cv.vline(31, 22, 24, p.c("ibushi", 4))
    cv.vline(32, 22, 24, p.c("ibushi", 2))

    # Overlapping Stone Gauntlets Clasped Over Hilt (x=27..36, y=24..30)
    # Upper hand (left gauntlet, y=24..27) + lower hand (right gauntlet, y=27..30)
    cv.rect(27, 24, 35, 27, p.c("stone", 5))
    cv.hline(27, 35, 24, p.c("stone", 6))
    cv.hline(28, 34, 26, p.c("stone", 3))  # Finger knuckle groove
    cv.rect(28, 27, 36, 30, p.c("stone", 4))
    cv.hline(28, 35, 28, p.c("stone", 5))
    cv.hline(28, 36, 30, p.c("stone", 1))
    cv.vline(27, 24, 29, p.c("stone", 1))
    cv.vline(36, 25, 30, p.c("stone", 0))

    # Broad Winged Crossguard with Glowing Teal Center Gem (x=20..43, y=30..34)
    guard_rows = [
        "SS.................sss",
        "WWWWWWWWWWtGssssssssss",
        ".sWWWWWWWtGGtssssssss.",
        "...sssssssbbsssssss...",
    ]
    cv.stamp_rows(
        21,
        30,
        guard_rows,
        {
            "W": p.c("ibushi", 6),
            "S": p.c("stone", 6),
            "s": p.c("ibushi", 3),
            "t": p.c("teal", 4),
            "G": p.c("glass", 6),
            "b": p.c("stone", 0),
        },
    )
    cv.px(20, 30, p.c("ibushi", 6))
    cv.px(43, 30, p.c("ibushi", 4))

    # Wide Double-Beveled Stone/Steel Greatsword Blade + Glowing Teal Rune Fuller (y=34..58)
    for y in range(34, 56):
        cv.px(28, y, p.c("ibushi", 1))          # Left blade edge contour
        cv.px(29, y, p.c("ibushi", 6))          # Sunlit left blade bevel!
        cv.px(30, y, p.c("ibushi", 5))
        # Central recessed fuller with glowing cyan runes every 3px
        if y < 53 and (y % 3) in (0, 1):
            cv.px(31, y, p.c("glass", 6) if (y % 6 == 0) else p.c("teal", 5))
            cv.px(32, y, p.c("teal", 3))
        else:
            cv.px(31, y, p.c("kawara", 2))
            cv.px(32, y, p.c("kawara", 1))
        cv.px(33, y, p.c("ibushi", 4))          # Shaded right blade bevel
        cv.px(34, y, p.c("ibushi", 3))
        cv.px(35, y, p.c("stone", 0))           # Right blade edge contour

    # Tapered sword point driven deep into the cracked stone plinth socket (y=56..58)
    cv.hline(29, 34, 56, p.c("ibushi", 4))
    cv.px(30, 56, p.c("ibushi", 6))
    cv.hline(30, 33, 57, p.c("ibushi", 3))
    cv.px(31, 57, p.c("ibushi", 5))
    cv.hline(31, 32, 58, p.c("stone", 0))  # Socket shadow pocket

    return cv


# ============================================================================
# Batch Orchestrator & CLI Entry Point
# ============================================================================


G15_SPRITES = (
    ("hg-veh-guild-suv-black.png", build_guild_suv_black),
    ("hg-tree-plaza-ginkgo.png", build_plaza_ginkgo_tree),
    ("hg-prop-rank-board-kiosk.png", build_rank_board_kiosk),
    ("hg-prop-supply-crate-pallet.png", build_supply_crate_pallet),
    ("hg-dng-boss-throne-altar.png", build_boss_throne_altar),
    ("hg-dng-ancient-statue-knight.png", build_ancient_statue_knight),
)


def resolve_default_palette(repo_root: Path) -> Path:
    return repo_root / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"


def generate_all(out_dir: Path, palette_path: Path, emit_x4_dir: Path | None = None) -> list[Path]:
    pal = LockedPalette(palette_path)
    out_dir.mkdir(parents=True, exist_ok=True)
    if emit_x4_dir is not None:
        emit_x4_dir.mkdir(parents=True, exist_ok=True)

    written: list[Path] = []
    for filename, builder in G15_SPRITES:
        canvas = builder(pal)
        dest = out_dir / filename
        canvas.save_1x(dest)
        written.append(dest)
        if emit_x4_dir is not None:
            im = canvas.to_image()
            im4 = im.resize((im.width * 4, im.height * 4), Image.Resampling.NEAREST)
            im4.save(emit_x4_dir / f"{dest.stem}-x4.png", format="PNG")
        print(f"[G15] Wrote {dest.name:36s} ({canvas.w}x{canvas.h})")
    return written


def main(argv: Iterable[str] | None = None) -> int:
    repo_root = Path(__file__).resolve().parents[3]
    parser = argparse.ArgumentParser(description="Generate G15 Gold Standard hunter-gate sprites (6 PNGs).")
    parser.add_argument(
        "--out",
        type=Path,
        default=repo_root / "tiledata" / "hunter-gate" / "ogv2-w12" / "_stage_g15",
        help="Output staging directory for 1x PNGs",
    )
    parser.add_argument(
        "--palette",
        type=Path,
        default=resolve_default_palette(repo_root),
        help="Locked palette JSON path",
    )
    parser.add_argument(
        "--x4-dir",
        type=Path,
        default=None,
        help="Optional directory for 4x NEAREST preview PNGs",
    )
    args = parser.parse_args(list(argv) if argv is not None else None)
    generate_all(args.out, args.palette, emit_x4_dir=args.x4_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
