#!/usr/bin/env python3
"""F10 — Sky-Island Outdoor Sanctum & Dock Props C (object-gen-v2 Gold Standard).

Produces 6 strict 3/4 top-down pixel-art prop sprites locked 100% to
`harness/object-gen-v2/palettes/sky-island.json` (pv=0, av=0, #000000=0, zero text):
  1. si-f18-prop-teleport-waystone.png  (4x4 = 64x64px, type: "prop")
     Ancient Engraved Marble Teleport Pad ringed by 4 glowing cyan rune-obelisks.
  2. si-f18-prop-wind-chime-pergola.png (4x4 = 64x64px, type: "prop")
     White-Stone & Cedar Garden Pavilion hung with brass wind-chimes & trailing sky-wisteria vines.
  3. si-f18-prop-anchor-capstan.png     (3x2 = 48x32px, type: "prop")
     Heavy Cast-Bronze Airship Mooring Winch Capstan & Resting Sky-Anchor with iron chain.
  4. si-f18-prop-cloud-sheep-pen.png    (4x3 = 64x48px, type: "prop")
     Low White-Stone & Cedar Pasture Corner Pen with hay manger, water bucket & fluffy white wool bale.
  5. si-f18-prop-aether-brazier-pair.png (3x2 = 48x32px, type: "prop")
     Pair of Fluted Bronze Tripod Sanctuary Braziers burning with luminous cyan-white aether flame.
  6. si-f18-prop-carrier-bird-roost.png (2x3 = 32x48px, type: "prop")
     Ornate Domed Brass-and-Cedar Sky-Post Messenger Dovecote on carved post with leather mail tubes.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Callable

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "sky-island.json"
DEFAULT_STAGE_DIR = REPO_ROOT / "tiledata" / "sky-island" / "ogv2-f180" / "_stage_f10"

if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


# ===========================================================================
# Locked Palette Bank & Strict Binary-Alpha Pixel Canvas
# ===========================================================================


class PaletteBank:
    """Typed ramp lookup around sky-island.json returning exact opaque RGBA colors."""

    def __init__(self, json_path: Path) -> None:
        raw = json.loads(json_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        for name, hex_list in raw["ramps"].items():
            self.ramps[name] = [self._hex_to_rgba(h) for h in hex_list]

    @staticmethod
    def _hex_to_rgba(h: str) -> RGBA:
        s = h.strip().lstrip("#")
        return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        clamped = max(0, min(len(arr) - 1, idx))
        return arr[clamped]

    def ramp(self, name: str) -> list[RGBA]:
        return self.ramps[name]


class PixelCanvas:
    """Integer-grid RGBA pixel canvas with crisp 3/4 geometry & shading helpers."""

    def __init__(self, width: int, height: int) -> None:
        self.w = width
        self.h = height
        self.buf: list[RGBA] = [CLEAR] * (width * height)

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def get(self, x: int, y: int) -> RGBA:
        if not self.in_bounds(x, y):
            return CLEAR
        return self.buf[y * self.w + x]

    def px(self, x: int, y: int, color: RGBA, *, only_empty: bool = False) -> None:
        if not self.in_bounds(x, y):
            return
        idx = y * self.w + x
        if only_empty and self.buf[idx][3] != 0:
            return
        self.buf[idx] = color

    def hline(self, x0: int, x1: int, y: int, color: RGBA, *, only_empty: bool = False) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, color, only_empty=only_empty)

    def vline(self, x: int, y0: int, y1: int, color: RGBA, *, only_empty: bool = False) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, color, only_empty=only_empty)

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: RGBA, *, only_empty: bool = False) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, color, only_empty=only_empty)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        border: RGBA,
        fill: RGBA | None = None,
    ) -> None:
        if fill is not None and x1 - x0 >= 2 and y1 - y0 >= 2:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: RGBA, *, only_empty: bool = False) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, color, only_empty=only_empty)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def fill_polygon(
        self,
        pts: list[tuple[float, float]],
        shader: Callable[[int, int], RGBA | None],
        *,
        only_empty: bool = False,
    ) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            sy = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= sy < y2) or (y2 <= sy < y1):
                    t = (sy - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[j] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[j + 1] + 0.5)))
                for x in range(xa, xb + 1):
                    col = shader(x, y)
                    if col is not None:
                        self.px(x, y, col, only_empty=only_empty)

    def fill_ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        shader: Callable[[int, int, float, float], RGBA | None],
        *,
        only_empty: bool = False,
    ) -> None:
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            ny = (y - cy) / max(0.001, ry)
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / max(0.001, rx)
                if nx * nx + ny * ny <= 1.0:
                    col = shader(x, y, nx, ny)
                    if col is not None:
                        self.px(x, y, col, only_empty=only_empty)

    def contact_shadow_ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        inner: RGBA,
        outer: RGBA,
    ) -> None:
        def _shade(_x: int, _y: int, nx: float, ny: float) -> RGBA:
            d = math.hypot(nx, ny)
            return inner if d < 0.74 else outer

        self.fill_ellipse(cx, cy, rx, ry, _shade, only_empty=True)

    def contact_shadow_rounded_rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        inner: RGBA,
        outer: RGBA,
    ) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx_edge = min(x - x0, x1 - x)
                dy_edge = min(y - y0, y1 - y)
                if dx_edge == 0 and dy_edge == 0:
                    continue
                if dx_edge + dy_edge <= 1 and (y1 - y0) >= 3:
                    continue
                is_outer = dx_edge <= 1 or dy_edge == 0
                self.px(x, y, outer if is_outer else inner, only_empty=True)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata(self.buf)
        return im


def det_hash(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer hash for repeatable marble grain, fleece, and leaf micro-detail."""
    n = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    n = ((n >> 13) ^ n) * 1274126177
    return (n ^ (n >> 16)) & 0xFFFF


# ===========================================================================
# 1. si-f18-prop-teleport-waystone.png (4x4 = 64x64px, type: "prop")
#    Ancient Engraved Marble Teleport Pad ringed by 4 glowing cyan rune-obelisks.
# ===========================================================================


def _draw_waystone_dais(cv: PixelCanvas, pal: PaletteBank) -> None:
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    stone = pal.ramp("stone")
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    glass = pal.ramp("glass")
    teal = pal.ramp("teal")
    blue = pal.ramp("blue")
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # Ground contact shadows beneath main circular dais and 4 radial obelisk plinths
    cv.contact_shadow_ellipse(32.5, 42.0, 27.5, 17.5, asphalt[0], pave[1])
    cv.contact_shadow_ellipse(8.5, 50.0, 6.8, 3.4, asphalt[0], pave[1])
    cv.contact_shadow_ellipse(55.5, 50.0, 7.0, 3.5, asphalt[0], pave[1])

    cx, cy_top = 31.5, 34.5
    rx_outer, ry_outer = 25.5, 16.0
    riser_h = 5

    # Lower stepped marble riser skirt (front 3/4 vertical face y > cy_top)
    for dy in range(riser_h, 0, -1):
        def _skirt_shader(x: int, y: int, nx: float, ny: float, d_step: int = dy) -> RGBA | None:
            d = math.hypot(nx, ny)
            if ny < -0.10:
                return None
            if d > 0.96 or d_step == riser_h:
                return stone[0] if nx > 0.25 else stone[1]
            # Carved vertical ashlar joints & fluted stone blocks along skirt
            ang_slot = int((math.atan2(ny, nx) + math.pi) * 7.5)
            is_joint = abs(((math.atan2(ny, nx) + math.pi) * 7.5) - ang_slot) < 0.09
            if is_joint:
                return stone[1] if nx < 0.0 else stone[0]
            if d_step == 1:
                return cha[4] if nx < 0.0 else cha[2]
            light = -nx * 0.55 - (d_step / riser_h) * 0.25
            if light > 0.22:
                return white[3]
            if light > -0.08:
                return cwhite[2]
            return stone[3] if light > -0.32 else stone[2]

        cv.fill_ellipse(cx, cy_top + dy, rx_outer, ry_outer, _skirt_shader)

    # Lower step top bevel lip (visible marble apron ring + front staircase projection)
    def _lower_lip_shader(x: int, y: int, nx: float, ny: float) -> RGBA | None:
        d = math.hypot(nx, ny)
        if d > 0.965:
            return stone[0] if (nx + ny) > 0.2 else stone[1]
        ang = math.atan2(ny, nx)
        spoke = abs(((ang + math.pi) * 8.0) - round((ang + math.pi) * 8.0)) < 0.065
        if spoke and d > 0.78:
            return cwhite[1] if (nx + ny) < 0 else stone[2]
        if 0.835 <= d <= 0.885:
            # Gilded cast-bronze astrolabe bezel ring
            return orange[5] if (nx + ny) < -0.35 else (cha[6] if (nx + ny) < 0.15 else cha[4])
        h = det_hash(x // 2, y // 2, 31)
        if (nx + ny) < -0.35:
            return white[6] if (h % 5 == 0) else white[5]
        if (nx + ny) < 0.25:
            return white[4] if (h % 4 != 0) else cwhite[3]
        return cwhite[2] if (h % 3 != 0) else stone[4]

    cv.fill_ellipse(cx, cy_top, rx_outer, ry_outer, _lower_lip_shader)

    # Raised inner sanctum marble disc (2px step up at cy_inner = 33.0)
    cy_in, rx_in, ry_in = 33.0, 20.2, 12.6
    for sy_off in (2, 1):
        def _inner_riser(x: int, y: int, nx: float, ny: float, so: int = sy_off) -> RGBA | None:
            if ny < 0.0:
                return None
            return stone[1] if so == 2 else (cha[5] if nx < 0 else cha[3])

        cv.fill_ellipse(cx, cy_in + sy_off, rx_in, ry_in, _inner_riser)

    # Engraved inner marble teleport pad with luminous cyan geometric sigil rings (zero letters!)
    def _pad_top_shader(x: int, y: int, nx: float, ny: float) -> RGBA | None:
        d = math.hypot(nx, ny)
        if d > 0.96:
            return cha[3] if (nx + ny) > 0.15 else cha[6]
        ang = math.atan2(ny, nx)

        # Outer & inner luminous cyan arcane rings
        in_outer_ring = 0.72 <= d <= 0.81
        in_mid_ring = 0.42 <= d <= 0.49
        # 8-point geometric star / compass rays (strictly symmetric geometry, zero text)
        oct_phase = abs(((ang + math.pi) * (4.0 / math.pi)) - round((ang + math.pi) * (4.0 / math.pi)))
        card_phase = abs(((ang + math.pi) * (2.0 / math.pi)) - round((ang + math.pi) * (2.0 / math.pi)))
        on_ray = (oct_phase < 0.085 and 0.20 <= d <= 0.74) or (card_phase < 0.065 and 0.48 <= d <= 0.88)

        if d <= 0.19:
            # Central incandescent cyan-white aether core crystal lens
            if d < 0.08:
                return white[6]
            if d < 0.14:
                return glass[6] if (nx + ny) < 0.1 else teal[5]
            return glass[4] if (nx + ny) > 0 else glass[5]

        if in_outer_ring or in_mid_ring or on_ray:
            pulse = math.sin(ang * 4.0)
            if in_mid_ring or (in_outer_ring and pulse > 0.35):
                return white[6] if (d > 0.44 and d < 0.47) else glass[6]
            return teal[4] if (nx + ny) > 0.2 else glass[5]

        # Inscribed brass ring bordering central crystal
        if 0.19 < d <= 0.25:
            return orange[5] if (nx + ny) < 0 else cha[5]

        # Fine radial marble tile veining & soft cyan bounce glow near rings
        near_glow = (0.67 <= d < 0.72) or (0.81 < d <= 0.85) or (0.37 <= d < 0.42)
        if near_glow:
            return cwhite[5] if (nx + ny) < 0.15 else cwhite[4]

        joint = oct_phase < 0.045 and d > 0.26
        if joint:
            return cwhite[2] if (nx + ny) < 0 else cwhite[1]
        h = det_hash(x, y, 77)
        if (nx + ny) < -0.25:
            return white[6] if (h % 6 != 0) else white[5]
        if (nx + ny) < 0.30:
            return white[5] if (h % 3 != 0) else cwhite[4]
        return cwhite[3] if (h % 4 != 0) else blue[5]

    cv.fill_ellipse(cx, cy_in, rx_in, ry_in, _pad_top_shader)

    # Front stepped marble threshold stones (x=24..39, y=48..56)
    cv.contact_shadow_rounded_rect(23, 53, 41, 57, asphalt[0], pave[1])
    cv.box(24, 49, 39, 55, stone[0], stone[2])
    cv.rect(25, 49, 38, 51, white[5])
    cv.hline(25, 38, 52, cwhite[3])
    cv.hline(25, 38, 53, stone[3])
    cv.vline(31, 49, 54, stone[1])
    cv.hline(28, 35, 50, glass[5])
    cv.hline(30, 33, 49, white[6])


def _draw_rune_obelisk(
    cv: PixelCanvas,
    pal: PaletteBank,
    cx: int,
    base_y: int,
    height: int,
    *,
    is_front: bool,
) -> None:
    """Sculpt one 3/4 tapered marble & bronze obelisk with glowing cyan crystal channel."""
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    stone = pal.ramp("stone")
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    glass = pal.ramp("glass")
    teal = pal.ramp("teal")
    blue = pal.ramp("blue")

    # Stepped square 3/4 marble & bronze pedestal base (width 11px, height 6px)
    px0, px1 = cx - 5, cx + 5
    cv.box(px0, base_y - 5, px1, base_y, stone[0], stone[2])
    # Top bevel of pedestal
    cv.hline(px0 + 1, px1 - 1, base_y - 5, white[5])
    cv.hline(px0 + 1, px1 - 1, base_y - 4, cwhite[4])
    # Front pedestal face shading (left sunlit, right cool shadow)
    for y in range(base_y - 3, base_y):
        for x in range(px0 + 1, px1):
            if x < cx - 1:
                cv.px(x, y, white[3] if y == base_y - 3 else cwhite[2])
            elif x <= cx + 1:
                cv.px(x, y, cwhite[2] if y == base_y - 3 else stone[3])
            else:
                cv.px(x, y, stone[2] if y == base_y - 3 else stone[1])
    # Cast-bronze collar molding around base of shaft
    cv.hline(cx - 4, cx + 4, base_y - 6, cha[1])
    cv.hline(cx - 4, cx + 3, base_y - 7, cha[5])
    cv.px(cx - 3, base_y - 7, orange[5])
    cv.px(cx + 4, base_y - 7, cha[2])

    # Tapered marble obelisk shaft rising from base_y - 8 up to top_y
    shaft_bot = base_y - 8
    shaft_top = base_y - 6 - height
    for y in range(shaft_top, shaft_bot + 1):
        t = (shaft_bot - y) / max(1, shaft_bot - shaft_top)
        half_w = 4 if t < 0.42 else 3
        x0, x1 = cx - half_w, cx + half_w
        cv.px(x0, y, stone[1])
        cv.px(x1, y, stone[0])
        for x in range(x0 + 1, x1):
            rel = x - cx
            if rel < -1:
                col = white[5] if (y % 4 != 0) else white[4]
            elif rel == -1:
                col = white[4]
            elif rel == 1:
                col = cwhite[2]
            else:
                col = stone[3] if (y % 4 != 0) else stone[2]
            cv.px(x, y, col)

        # Bronze ornamental band near upper-third & lower-third
        if abs(t - 0.22) < 0.045 or abs(t - 0.78) < 0.045:
            for x in range(x0 + 1, x1):
                cv.px(x, y, orange[5] if x < cx else (cha[5] if x == cx else cha[3]))

    # Deeply carved luminous cyan geometric crystal conduit down center of shaft (zero text!)
    ch_top = shaft_top + 3
    ch_bot = shaft_bot - 2
    for y in range(ch_top, ch_bot + 1):
        mid = (ch_top + ch_bot) // 2
        dist_mid = abs(y - mid)
        # Diamond crystal node in center + vertical glowing energy groove + horizontal chevrons
        if dist_mid <= 1:
            cv.px(cx - 1, y, glass[6])
            cv.px(cx, y, white[6])
            cv.px(cx + 1, y, teal[4])
        elif (y - ch_top) % 3 == 1:
            cv.px(cx - 1, y, glass[5])
            cv.px(cx, y, white[6] if is_front else glass[6])
            cv.px(cx + 1, y, blue[4])
        else:
            cv.px(cx, y, glass[5])

    # 3/4 Pyramidal marble & cyan-crystal apex pyramidion + floating aether mote
    py_y = shaft_top - 1
    cv.hline(cx - 3, cx + 3, py_y, cha[2])
    cv.hline(cx - 2, cx + 2, py_y, cha[6])
    cv.px(cx - 2, py_y, orange[5])

    # Faceted glowing cyan crystal tip (4px tall)
    cv.hline(cx - 2, cx + 2, py_y - 1, glass[3])
    cv.px(cx - 1, py_y - 1, glass[6])
    cv.px(cx, py_y - 1, white[6])
    cv.px(cx + 1, py_y - 1, teal[4])

    cv.hline(cx - 2, cx + 2, py_y - 2, glass[2])
    cv.px(cx - 1, py_y - 2, white[6])
    cv.px(cx, py_y - 2, glass[6])
    cv.px(cx + 1, py_y - 2, glass[4])

    cv.hline(cx - 1, cx + 1, py_y - 3, glass[5])
    cv.px(cx, py_y - 3, white[6])
    cv.px(cx, py_y - 4, glass[4])

    # Floating luminous spark above obelisk tip
    if py_y - 6 >= 1:
        cv.px(cx, py_y - 6, white[6])
        cv.px(cx - 1, py_y - 6, glass[5])
        cv.px(cx + 1, py_y - 6, teal[4])


def build_teleport_waystone(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 64)
    glass = pal.ramp("glass")
    white = pal.ramp("white")

    # 1. Stepped circular engraved marble teleport dais
    _draw_waystone_dais(cv, pal)

    # 2. Rear pair of rune-obelisks at NW (cx=18) & NE (cx=45) — cleanly separated in X from front pair!
    _draw_rune_obelisk(cv, pal, cx=18, base_y=23, height=12, is_front=False)
    _draw_rune_obelisk(cv, pal, cx=45, base_y=23, height=12, is_front=False)

    # Subtle cyan energy arc pixels linking all 4 obelisk bases into outer astrolabe ring
    for bx, by in ((20, 24), (21, 25), (42, 25), (43, 24), (14, 44), (49, 44)):
        cv.px(bx, by, glass[6])
    for mx, my in ((25, 21), (38, 21), (31, 19), (32, 25)):
        cv.px(mx, my, white[6])

    # 3. Foreground pair of rune-obelisks at SW (cx=8) & SE (cx=55) overlapping front flanks
    _draw_rune_obelisk(cv, pal, cx=8, base_y=49, height=14, is_front=True)
    _draw_rune_obelisk(cv, pal, cx=55, base_y=49, height=14, is_front=True)

    return cv.to_image()


# ===========================================================================
# 2. si-f18-prop-wind-chime-pergola.png (4x4 = 64x64px, type: "prop")
#    White-Stone & Cedar Garden Pavilion hung with brass wind-chimes & trailing sky-wisteria vines.
# ===========================================================================


def _draw_pergola_base_and_rear_posts(cv: PixelCanvas, pal: PaletteBank) -> None:
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    stone = pal.ramp("stone")
    flag = pal.ramp("flagstone")
    cedar = pal.ramp("cedar")
    wood = pal.ramp("wood")
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # Ground contact shadow footprint (y=36..61)
    cv.contact_shadow_rounded_rect(6, 37, 58, 60, asphalt[0], pave[1])

    # Flagstone & white-marble pavilion floor slab in 3/4 perspective (x=8..55, y=34..57)
    pts_floor = [(12.0, 34.0), (51.0, 34.0), (56.0, 56.0), (7.0, 56.0)]

    def _floor_shader(x: int, y: int) -> RGBA:
        if y >= 54:
            # Front marble step face
            if y == 56:
                return stone[0]
            return stone[2] if (x % 8 == 0) else (cwhite[3] if x < 32 else stone[4])
        if y == 53:
            return white[5] if x < 42 else cwhite[4]
        # Low-contrast inlaid white stone courtyard tiles inside pavilion
        gx = (x - 8) % 8
        gy = (y - 34) % 6
        if gx == 0 or gy == 0:
            return cwhite[2] if (x + y) % 2 == 0 else flag[3]
        h = det_hash(x // 2, y // 2, 105)
        if x < 15 or x > 48 or y < 39:
            return cwhite[3] if (h % 3 != 0) else flag[4]
        return white[4] if (h % 4 != 0) else cwhite[4]

    cv.fill_polygon(pts_floor, _floor_shader)
    cv.vline(7, 53, 56, stone[0])
    cv.vline(56, 53, 56, stone[0])

    # Low carved white-stone garden bench/balustrade along rear (x=13..50, y=31..39)
    cv.box(13, 31, 50, 38, stone[0], stone[3])
    cv.hline(14, 49, 31, white[6])
    cv.hline(14, 49, 32, white[4])
    cv.hline(14, 49, 33, cwhite[3])
    for sx in (22, 31, 40):
        cv.vline(sx, 34, 37, stone[1])

    # Rear pair of white-stone plinths + warm cedar posts (left x=11..15, right x=48..52)
    for px0 in (11, 48):
        # Cedar post shaft rising from y=14..34
        for y in range(14, 35):
            cv.px(px0, y, wood[0])
            cv.px(px0 + 1, y, cedar[4] if y % 5 != 0 else cedar[3])
            cv.px(px0 + 2, y, cedar[3])
            cv.px(px0 + 3, y, wood[2])
            cv.px(px0 + 4, y, wood[0])
        # Carved white-stone post plinth (y=32..39)
        cv.box(px0 - 1, 32, px0 + 5, 39, stone[0], stone[2])
        cv.hline(px0, px0 + 4, 32, white[5])
        cv.hline(px0, px0 + 4, 33, cwhite[3])
        cv.rect(px0, 34, px0 + 2, 38, white[3])

    # Low side stone garden curbs connecting rear to front plinths
    for side_left in (True, False):
        for step in range(8):
            yb = 38 + step * 2
            xb = (10 - step // 2) if side_left else (50 + step // 2)
            cv.box(xb, yb, xb + 4, yb + 3, stone[0], cwhite[2] if side_left else stone[3])
            cv.hline(xb + 1, xb + 3, yb, white[5])


def _draw_pergola_chimes_and_front_posts(cv: PixelCanvas, pal: PaletteBank) -> None:
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    stone = pal.ramp("stone")
    cedar = pal.ramp("cedar")
    wood = pal.ramp("wood")
    fwood = pal.ramp("floorwood")
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    yellow = pal.ramp("yellow")
    glass = pal.ramp("glass")

    # 3 Ornate Brass Wind-Chime Assemblies hanging beneath pergola beams!
    # Center grand chime (cx=31, top_y=23) + two flanking chimes (cx=20, cx=43, top_y=24)
    chime_specs = [
        (20, 24, [5, 7, 6]),
        (31, 23, [7, 9, 8, 6]),
        (43, 24, [6, 8, 5]),
    ]
    for cx, ty, tube_lens in chime_specs:
        # Dark suspension cord + gleaming brass crown ring
        cv.px(cx, ty, wood[1])
        cv.hline(cx - 2, cx + 2, ty + 1, cha[2])
        cv.hline(cx - 2, cx + 1, ty + 2, cha[6])
        cv.px(cx - 1, ty + 2, orange[5])
        cv.px(cx + 2, ty + 2, cha[3])

        # Graduated polished brass chime tubes glinting in top-left sunlight
        n_tubes = len(tube_lens)
        start_x = cx - n_tubes + 1
        max_bot = ty + 3
        for idx, tlen in enumerate(tube_lens):
            tx = start_x + idx * 2
            y0 = ty + 3
            y1 = y0 + tlen - 1
            max_bot = max(max_bot, y1)
            for y in range(y0, y1 + 1):
                if y == y0:
                    cv.px(tx, y, cha[3])
                elif y == y0 + 1:
                    cv.px(tx, y, yellow[5])
                elif (y - y0) % 2 == 0:
                    cv.px(tx, y, orange[5] if idx <= 1 else cha[6])
                else:
                    cv.px(tx, y, cha[5] if idx <= 1 else cha[4])

        # Central clapper bead + suspended cyan-glass & brass diamond wind-catcher sail
        cv.px(cx, ty + 5, cha[1])
        sail_y = max_bot + 2
        cv.vline(cx, max_bot - 1, sail_y - 1, cha[3])
        cv.px(cx, sail_y, orange[5])
        cv.hline(cx - 1, cx + 1, sail_y + 1, cha[6])
        cv.px(cx, sail_y + 1, glass[6])
        cv.px(cx, sail_y + 2, cha[4])

    # Foreground cedar posts (left x=7..12, right x=51..56, y=21..50) + carved white-stone plinths
    for px0 in (7, 51):
        # Diagonal cedar knee-braces supporting front main beam (y=23..29)
        brace_dir = 1 if px0 < 32 else -1
        bx_anchor = px0 + (5 if brace_dir > 0 else 0)
        for k in range(1, 6):
            cv.px(bx_anchor + brace_dir * k, 28 - k, cedar[4] if k < 3 else cedar[3])
            cv.px(bx_anchor + brace_dir * k, 29 - k, wood[1])

        # Richly grained 6px cedar column shaft
        for y in range(21, 48):
            cv.px(px0, y, wood[0])
            cv.px(px0 + 1, y, fwood[5] if y % 6 != 0 else fwood[4])
            cv.px(px0 + 2, y, fwood[4] if (y + px0) % 4 != 0 else cedar[4])
            cv.px(px0 + 3, y, cedar[3])
            cv.px(px0 + 4, y, wood[2])
            cv.px(px0 + 5, y, wood[0])
        # Brass post collar band at y=22 & y=45
        for by in (22, 45):
            cv.hline(px0, px0 + 5, by, cha[2])
            cv.hline(px0 + 1, px0 + 3, by, cha[6])
            cv.px(px0 + 1, by, orange[5])

        # Stepped white-marble front pedestal plinth (y=46..56)
        cv.box(px0 - 1, 46, px0 + 6, 56, stone[0], stone[2])
        cv.hline(px0, px0 + 5, 46, white[6])
        cv.hline(px0, px0 + 5, 47, white[4])
        for y in range(48, 55):
            cv.px(px0, y, white[4])
            cv.px(px0 + 1, y, white[3])
            cv.px(px0 + 2, y, cwhite[3])
            cv.px(px0 + 3, y, cwhite[2])
            cv.px(px0 + 4, y, stone[3])
            cv.px(px0 + 5, y, stone[2])
        cv.hline(px0 - 1, px0 + 6, 55, stone[1])


def _draw_pergola_roof_and_wisteria(cv: PixelCanvas, pal: PaletteBank) -> None:
    cedar = pal.ramp("cedar")
    wood = pal.ramp("wood")
    fwood = pal.ramp("floorwood")
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    foliage = pal.ramp("foliage")
    green = pal.ramp("green")
    navy = pal.ramp("navy")
    blue = pal.ramp("blue")
    pink = pal.ramp("pink")
    white = pal.ramp("white")

    # 3/4 Open-Trellis Cedar Pergola Roof (top plane y=5..22 = 18px deep!)
    # Rear tie-beam (y=7..9, x=8..55)
    cv.box(8, 7, 55, 9, wood[0], cedar[3])
    cv.hline(9, 54, 7, fwood[5])

    # 9 Foreshortened longitudinal rafters running north-to-south (y=4..23) with carved scroll tails
    rafter_top_xs = [10, 15, 20, 26, 31, 37, 42, 47, 52]
    rafter_bot_xs = [5, 11, 18, 25, 31, 38, 45, 51, 57]
    for rt, rb in zip(rafter_top_xs, rafter_bot_xs):
        for y in range(4, 24):
            t = (y - 4) / 19.0
            rx = int(round(rt + t * (rb - rt)))
            cv.px(rx - 1, y, wood[0])
            cv.px(rx, y, fwood[5] if y < 18 else cedar[4])
            cv.px(rx + 1, y, cedar[3] if y < 19 else wood[2])
            cv.px(rx + 2, y, wood[0])
        # Scroll-cut front rafter tail tip with brass pin
        cv.hline(rb - 1, rb + 2, 23, wood[0])
        cv.px(rb, 22, orange[5])

    # 4 Horizontal cedar cross-purlins across the 3/4 top plane (y=6, 10, 14, 18)
    for py, x_pad in ((6, 7), (10, 5), (14, 4), (18, 3)):
        x0, x1 = x_pad, 63 - x_pad
        cv.hline(x0, x1, py - 1, wood[0])
        cv.hline(x0, x1, py, fwood[5] if py <= 14 else cedar[5])
        cv.hline(x0, x1, py + 1, wood[2])
        # Notched shadow intersections where purlins cross rafters
        for rt, rb in zip(rafter_top_xs, rafter_bot_xs):
            rx = int(round(rt + ((py - 4) / 19.0) * (rb - rt)))
            cv.px(rx, py, cedar[6])
            cv.px(rx + 2, py + 2, wood[0])

    # Heavy front cedar fascia girder (x=3..60, y=19..22) with central brass sun-medallion
    cv.box(3, 19, 60, 22, wood[0], cedar[3])
    cv.hline(4, 59, 19, fwood[5])
    cv.hline(4, 59, 20, fwood[4])
    cv.hline(4, 59, 21, wood[2])
    # Brass medallion centerpiece on fascia (cx=31..32, y=19..22)
    cv.box(29, 19, 34, 22, cha[1], cha[5])
    cv.hline(30, 33, 20, orange[5])
    cv.px(31, 20, white[5])

    # Clustered Multi-Lobed Emerald Foliage & Trailing Sky-Wisteria Blossoms!
    # Lush sunlit leaf clusters draped across left & right roof trellis (never flat circles)
    leaf_lobes = [
        (13, 8, 5, 3), (19, 10, 6, 3), (11, 13, 6, 4), (18, 15, 5, 3), (9, 18, 5, 3),
        (25, 7, 5, 3), (38, 8, 5, 3), (46, 9, 6, 3), (51, 13, 6, 4), (44, 15, 6, 3), (54, 18, 5, 3),
    ]
    for lcx, lcy, lrx, lry in leaf_lobes:
        def _leaf_shader(x: int, y: int, nx: float, ny: float) -> RGBA | None:
            d = math.hypot(nx, ny)
            h = det_hash(x, y, 211)
            if d > 0.88 and (h % 3 == 0):
                return None
            if d > 0.84:
                return foliage[0]
            lit = -nx * 0.55 - ny * 0.55 + ((h % 5) - 2) * 0.08
            if lit > 0.32:
                return foliage[6] if (h % 3 == 0) else foliage[5]
            if lit > 0.02:
                return foliage[4] if (h % 2 == 0) else green[3]
            if lit > -0.28:
                return foliage[2]
            return foliage[1]

        cv.fill_ellipse(lcx, lcy, lrx, lry, _leaf_shader)

    # Trailing pendulous racemes of Sky-Wisteria blossoms (periwinkle/indigo/lilac/white tips)
    racemes = [
        (8, 20, 11), (12, 21, 9), (15, 20, 7), (23, 21, 6),
        (39, 21, 6), (48, 20, 8), (51, 21, 10), (55, 20, 12),
        (16, 12, 5), (46, 12, 5),
    ]
    for rx, ry0, rlen in racemes:
        for dy in range(rlen):
            y = ry0 + dy
            t = dy / max(1, rlen - 1)
            half = 2 if dy < 3 else (1 if dy < rlen - 2 else 0)
            for dx in range(-half, half + 1):
                x = rx + dx + (1 if (dy >= rlen - 3 and rx < 32) else 0)
                if abs(dx) == half and dy < rlen - 1 and (dy % 2 == 1):
                    cv.px(x, y, navy[1])
                    continue
                if t < 0.25:
                    col = foliage[3] if dy == 0 else navy[3]
                elif t < 0.58:
                    col = blue[4] if dx <= 0 else navy[4]
                elif t < 0.82:
                    col = navy[5] if dx <= 0 else pink[4]
                else:
                    col = white[5] if dy == rlen - 1 else pink[5]
                cv.px(x, y, col)


def build_wind_chime_pergola(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 64)
    _draw_pergola_base_and_rear_posts(cv, pal)
    _draw_pergola_chimes_and_front_posts(cv, pal)
    _draw_pergola_roof_and_wisteria(cv, pal)
    return cv.to_image()


# ===========================================================================
# 3. si-f18-prop-anchor-capstan.png (3x2 = 48x32px, type: "prop")
#    Heavy Cast-Bronze Airship Mooring Winch Capstan & Resting Sky-Anchor with iron chain.
# ===========================================================================


def _draw_capstan_winch(cv: PixelCanvas, pal: PaletteBank) -> None:
    stone = pal.ramp("stone")
    cwhite = pal.ramp("coolwhite")
    white = pal.ramp("white")
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    yellow = pal.ramp("yellow")
    steel = pal.ramp("steel")
    kuro = pal.ramp("kuro")
    cedar = pal.ramp("cedar")
    wood = pal.ramp("wood")

    cx = 14.5

    # Bolted octagonal stone-and-iron dock baseplate (cx=14.5, cy=25.0, rx=11.0, ry=4.8)
    for dy in (2, 1):
        cv.fill_ellipse(
            cx,
            25.0 + dy,
            11.2,
            4.8,
            lambda _x, _y, nx, ny, d=dy: (
                None if ny < -0.05 else (stone[0] if d == 2 else (stone[2] if nx < 0 else stone[1]))
            ),
        )

    def _deck_plate_shader(x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.90:
            return stone[0] if (nx + ny) > 0.1 else stone[1]
        if 0.68 <= d <= 0.80:
            # Cast-iron ratchet pawl ring
            tooth = int((math.atan2(ny, nx) + math.pi) * 6.0) % 2 == 0
            return steel[4] if (tooth and nx < 0.2) else steel[1]
        return white[4] if (nx + ny) < -0.2 else cwhite[2]

    cv.fill_ellipse(cx, 24.5, 11.0, 4.6, _deck_plate_shader)
    # 4 corner anchor bolts on baseplate
    for bx, by in ((6, 24), (23, 24), (9, 27), (20, 27)):
        cv.px(bx, by, steel[5])
        cv.px(bx + 1, by, steel[1])

    # Flared bronze capstan skirt & chain-wrapped waist (y=10..24)
    for y in range(10, 25):
        t = (y - 10) / 14.0
        # Hourglass waist profile: wider at top (6.5) and bottom (7.5), narrower in middle (4.8)
        waist = 5.0 + 2.4 * ((t - 0.45) ** 2) / 0.30
        half_w = int(round(min(7.5, waist)))
        x0, x1 = int(cx - half_w), int(cx + half_w)

        in_chain_wrap = 15 <= y <= 20
        for x in range(x0, x1 + 1):
            nx = (x - cx) / max(1.0, half_w)
            if x == x0 or x == x1:
                cv.px(x, y, kuro[0] if in_chain_wrap else cha[0])
                continue
            if in_chain_wrap:
                # Coiled heavy forged iron mooring chain around drum waist
                link_phase = (x + (y % 2) * 2) % 4
                if link_phase == 0:
                    col = kuro[1]
                elif nx < -0.25:
                    col = steel[6] if link_phase == 1 else steel[4]
                elif nx < 0.25:
                    col = steel[4] if link_phase == 1 else steel[2]
                else:
                    col = kuro[2]
                cv.px(x, y, col)
            else:
                # Vertical fluted cast-bronze drum ribs
                flute = (x - int(cx)) % 3 == 0
                if nx < -0.35:
                    col = orange[5] if not flute else cha[5]
                elif nx < 0.15:
                    col = cha[6] if not flute else cha[4]
                elif nx < 0.55:
                    col = cha[4] if not flute else cha[2]
                else:
                    col = cha[2]
                cv.px(x, y, col)

    # Projecting 3/4 Capstan Turn-Bars (4 cedar-and-brass levers radiating from drum head y=6..11)
    # Rear bars (drawn before drum cap)
    cv.line(5, 5, 11, 7, wood[1])
    cv.line(5, 6, 11, 8, cedar[4])
    cv.px(4, 5, orange[5])
    cv.line(18, 7, 24, 5, wood[1])
    cv.line(18, 8, 24, 6, cedar[3])
    cv.px(25, 5, cha[6])

    # 3/4 Elliptical Cast-Bronze Drum Head Cap (cx=14.5, cy=8.5, rx=7.8, ry=3.8)
    for dy in (2, 1):
        cv.fill_ellipse(
            cx,
            8.5 + dy,
            7.8,
            3.8,
            lambda _x, _y, nx, ny, d=dy: (
                None if ny < 0 else (cha[0] if d == 2 else (cha[5] if nx < 0 else cha[2]))
            ),
        )

    def _cap_top_shader(x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.88:
            return cha[1] if (nx + ny) > 0.15 else cha[4]
        if d < 0.30:
            # Central forged steel spindle cap & brass locknut
            return white[5] if (nx + ny) < 0 else steel[3]
        if 0.52 <= d <= 0.66:
            return cha[3] if (nx + ny) > 0 else yellow[5]
        return orange[5] if (nx + ny) < -0.2 else (cha[6] if (nx + ny) < 0.25 else cha[5])

    cv.fill_ellipse(cx, 8.2, 7.8, 3.7, _cap_top_shader)

    # Foreground projecting turn-bars with brass end-ferrules (overlapping drum head front!)
    cv.line(3, 12, 10, 10, wood[0])
    cv.line(3, 11, 10, 9, cedar[5])
    cv.px(2, 11, yellow[5])
    cv.px(2, 12, cha[4])

    cv.line(19, 10, 26, 12, wood[0])
    cv.line(19, 9, 26, 11, cedar[4])
    cv.px(27, 11, orange[5])
    cv.px(27, 12, cha[2])


def _draw_chain_and_sky_anchor(cv: PixelCanvas, pal: PaletteBank) -> None:
    steel = pal.ramp("steel")
    kuro = pal.ramp("kuro")
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    yellow = pal.ramp("yellow")
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    white = pal.ramp("white")

    # Stout timber dock chock / bollard block supporting the resting sky-anchor (x=31..39, y=16..26)
    cv.box(31, 17, 39, 26, wood[0], wood[2])
    cv.hline(32, 38, 17, cedar[5])
    cv.hline(32, 38, 18, cedar[4])
    for y in range(19, 26):
        cv.px(32, y, cedar[3])
        cv.px(33, y, cedar[2])
        cv.px(37, y, wood[1])
    # Iron strap around timber chock
    cv.vline(35, 17, 26, kuro[1])
    cv.px(35, 18, steel[5])

    # Heavy Iron Mooring Chain snaking from capstan waist (19, 21) across deck to anchor ring (39, 9)
    chain_pts = [
        (19, 22), (21, 24), (24, 26), (27, 27), (30, 27), (33, 26),
    ]
    for idx, (lx, ly) in enumerate(chain_pts):
        cv.rect(lx - 1, ly - 1, lx + 2, ly + 1, kuro[0])
        cv.px(lx, ly - 1, steel[6] if idx % 2 == 0 else steel[5])
        cv.px(lx + 1, ly - 1, steel[4])
        cv.px(lx, ly, steel[2])
        cv.px(lx + 1, ly, kuro[2])

    # Resting Forged Sky-Anchor with Twin Curved Wing-Flukes & Bronze Crown Collar (x=26..46, y=4..29)
    # 1. Curved twin lower anchor arms & broad triangular sky-flukes (crescent arc from (27,22) through crown (35,26) to (45,19))
    fluke_arc = [
        (27, 21), (28, 23), (30, 25), (32, 26), (35, 27), (38, 26), (41, 25), (43, 23), (44, 20),
    ]
    for ax, ay in fluke_arc:
        cv.rect(ax - 1, ay - 1, ax + 1, ay + 1, kuro[0])
    for ax, ay in fluke_arc:
        cv.px(ax, ay - 1, steel[6] if ax < 37 else steel[5])
        cv.px(ax - 1, ay, steel[4])
        cv.px(ax, ay, steel[3])

    # Left broad barbed fluke blade (x=25..30, y=18..23)
    cv.fill_polygon(
        [(25.0, 18.0), (31.0, 19.0), (29.0, 24.0), (25.0, 22.0)],
        lambda x, y: (
            kuro[0]
            if (x == 25 or y == 24)
            else (white[5] if y <= 19 else (steel[5] if x < 29 else steel[3]))
        ),
    )
    # Right broad barbed fluke blade (x=41..46, y=16..22)
    cv.fill_polygon(
        [(45.0, 16.0), (46.0, 21.0), (42.0, 23.0), (40.0, 19.0)],
        lambda x, y: (
            kuro[0]
            if (x == 46 or y >= 22)
            else (steel[6] if y <= 18 else (steel[4] if x < 44 else steel[2]))
        ),
    )

    # 2. Diagonal forged steel anchor shank leaning from crown (35, 26) up-right to head (40, 8)
    for step in range(19):
        t = step / 18.0
        sx = int(round(35.0 + t * 5.0))
        sy = int(round(26.0 - t * 18.0))
        cv.rect(sx - 2, sy - 1, sx + 1, sy + 1, kuro[0])
    for step in range(19):
        t = step / 18.0
        sx = int(round(35.0 + t * 5.0))
        sy = int(round(26.0 - t * 18.0))
        cv.px(sx - 1, sy, steel[6] if step % 3 != 0 else white[5])
        cv.px(sx, sy, steel[4])

    # Cast-bronze crown reinforcement collar at base of shank (cx=35, cy=25)
    cv.box(33, 24, 37, 28, cha[0], cha[5])
    cv.hline(34, 36, 25, orange[5])
    cv.px(35, 26, yellow[5])

    # 3. Cross-stock bar near top of shank (brass-banded oak/iron stock from (33,9) to (45,13))
    for k in range(-6, 7):
        bx = 39 + k
        by = 11 + (k // 3)
        cv.rect(bx - 1, by - 1, bx + 1, by + 1, cha[0])
    for k in range(-6, 7):
        bx = 39 + k
        by = 11 + (k // 3)
        is_tip = abs(k) >= 5
        cv.px(bx, by - 1, yellow[5] if is_tip else orange[5])
        cv.px(bx, by, cha[6] if is_tip else cha[4])

    # 4. Top forged shackle & mooring ring at (40, 4..8) + chain tail draped down to chock
    cv.fill_ellipse(
        40.0,
        5.5,
        3.2,
        2.6,
        lambda _x, _y, nx, ny: (
            None
            if math.hypot(nx, ny) < 0.42
            else (cha[0] if math.hypot(nx, ny) > 0.86 else (yellow[5] if (nx + ny) < 0 else cha[5]))
        ),
    )
    # Chain segment linking shackle down to deck chain
    for cx_pt, cy_pt in ((37, 13), (36, 16), (34, 20), (33, 23)):
        cv.box(cx_pt - 1, cy_pt - 1, cx_pt + 1, cy_pt + 1, kuro[0], steel[4])
        cv.px(cx_pt, cy_pt - 1, steel[6])


def build_anchor_capstan(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 32)
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # Ground contact shadows beneath winch base, chain run, and resting sky-anchor (y <= 30)
    cv.contact_shadow_ellipse(15.0, 26.2, 12.2, 4.6, asphalt[0], pave[1])
    cv.contact_shadow_rounded_rect(22, 25, 45, 30, asphalt[0], pave[1])

    _draw_capstan_winch(cv, pal)
    _draw_chain_and_sky_anchor(cv, pal)
    return cv.to_image()


# ===========================================================================
# 4. si-f18-prop-cloud-sheep-pen.png (4x3 = 64x48px, type: "prop")
#    Low White-Stone & Cedar Pasture Corner Pen with hay manger, water bucket & fluffy white wool bale.
# ===========================================================================


def _draw_pen_walls_and_bedding(cv: PixelCanvas, pal: PaletteBank) -> None:
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    stone = pal.ramp("stone")
    cedar = pal.ramp("cedar")
    wood = pal.ramp("wood")
    fwood = pal.ramp("floorwood")
    straw = pal.ramp("straw")
    yellow = pal.ramp("yellow")
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # Contact shadows under corner walls, hay manger, wool bale & front hurdle gate
    cv.contact_shadow_rounded_rect(4, 15, 60, 45, asphalt[0], pave[1])

    # Warm tamped-earth & scattered straw paddock corner floor (x=8..56, y=17..42)
    pts_yard = [(9.0, 17.0), (55.0, 17.0), (57.0, 41.0), (7.0, 42.0)]

    def _yard_shader(x: int, y: int) -> RGBA:
        h = det_hash(x // 2, y // 2, 307)
        # Soft low-contrast straw/stone paddock bedding
        if (x + y * 2) % 9 == 0 and 12 < x < 46 and 20 < y < 40:
            return yellow[3] if (h % 2 == 0) else straw[4]
        if h % 4 == 0:
            return straw[3]
        if h % 3 == 0:
            return straw[2]
        return cwhite[1] if x > 44 else straw[2]

    cv.fill_polygon(pts_yard, _yard_shader)

    # 1. Rear Low White-Stone Dwarf Wall + Split-Cedar Double Rail Fence (x=5..58, y=4..20)
    # Stone dwarf foundation wall (y=12..20, top coping plane y=12..14)
    cv.box(5, 12, 58, 20, stone[0], stone[3])
    cv.hline(6, 57, 12, white[6])
    cv.hline(6, 57, 13, white[4])
    cv.hline(6, 57, 14, cwhite[3])
    for y in range(15, 20):
        for x in range(6, 58):
            joint = ((x + (3 if y >= 17 else 0)) % 7 == 0) or (y == 17)
            if joint:
                cv.px(x, y, stone[1])
            else:
                h = det_hash(x // 3, y // 2, 41)
                cv.px(x, y, white[3] if (h % 3 == 0 and x < 42) else cwhite[2])

    # Double horizontal cedar rails above rear stone wall (y=6..8 and y=10..11)
    for ry in (6, 10):
        cv.hline(6, 57, ry - 1, wood[0])
        cv.hline(6, 57, ry, fwood[5])
        cv.hline(6, 57, ry + 1, cedar[3])

    # 5 Square Cedar Posts along rear wall with 3/4 pyramidal post caps
    for px in (6, 19, 32, 45, 55):
        cv.box(px, 4, px + 3, 14, wood[0], cedar[4])
        cv.hline(px + 1, px + 2, 4, white[5])
        cv.px(px + 1, 5, fwood[5])
        for y in range(6, 14):
            cv.px(px + 1, y, fwood[4])
            cv.px(px + 2, y, cedar[2])

    # 2. Left Foreshortened Side Wing Wall & Cedar Fence (x=5..12, y=13..43)
    for y in range(14, 43):
        # 3/4 stone coping top plane on x=5..9 + inner east vertical face x=10..11
        cv.px(5, y, stone[0])
        cv.px(6, y, white[5] if y % 5 != 0 else cwhite[3])
        cv.px(7, y, white[4] if y % 5 != 0 else cwhite[2])
        cv.px(8, y, cwhite[3])
        cv.px(9, y, stone[2])
        cv.px(10, y, stone[1])
        # Cedar side rail above left coping
        if y < 38:
            cv.px(7, y - 5, fwood[5])
            cv.px(8, y - 5, cedar[3])
            cv.px(9, y - 5, wood[0])
    # Front face of left stone pier at y=38..44
    cv.box(5, 37, 11, 44, stone[0], cwhite[2])
    cv.hline(6, 10, 37, white[6])
    cv.hline(6, 10, 38, white[4])
    # Front-left cedar corner post (x=6..9, y=29..38)
    cv.box(6, 29, 9, 38, wood[0], cedar[4])
    cv.hline(7, 8, 29, fwood[5])
    cv.vline(7, 30, 37, fwood[5])

    # 3. Right Short Return Stone Pier + Latched Cedar Pasture Hurdle Gate (x=37..59, y=14..43)
    for y in range(14, 31):
        cv.px(54, y, stone[1])
        cv.px(55, y, cwhite[3])
        cv.px(56, y, white[4])
        cv.px(57, y, cwhite[2])
        cv.px(58, y, stone[0])
    cv.box(53, 28, 59, 36, stone[0], stone[3])
    cv.hline(54, 58, 28, white[5])

    # Front-right slatted cedar pasture gate (x=36..55, y=33..43) with diagonal brace & brass latch
    for gx in (36, 53):
        cv.box(gx, 31, gx + 2, 43, wood[0], cedar[4])
        cv.px(gx + 1, 31, fwood[5])
    for gy in (34, 38, 41):
        cv.hline(38, 53, gy, wood[0])
        cv.hline(38, 53, gy + 1, fwood[5] if gy < 41 else cedar[3])
    cv.line(39, 41, 52, 35, fwood[4])
    cv.line(39, 42, 52, 36, wood[1])


def _draw_manger_bucket_and_wool_bale(cv: PixelCanvas, pal: PaletteBank) -> None:
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    cream = pal.ramp("cream")
    cedar = pal.ramp("cedar")
    wood = pal.ramp("wood")
    fwood = pal.ramp("floorwood")
    straw = pal.ramp("straw")
    yellow = pal.ramp("yellow")
    orange = pal.ramp("orange")
    cha = pal.ramp("cha")
    steel = pal.ramp("steel")
    teal = pal.ramp("teal")
    glass = pal.ramp("glass")

    # 1. Overflowing Cedar Hay Manger against rear-left wall (x=13..35, y=12..27)
    cv.box(13, 18, 35, 27, wood[0], wood[2])
    # Mound of sunlit golden pasture hay spilling over top plane (y=12..21)
    def _hay_shader(x: int, y: int, nx: float, ny: float) -> RGBA | None:
        d = math.hypot(nx, ny)
        h = det_hash(x, y, 509)
        if d > 0.88 and (h % 3 == 0):
            return None
        if d > 0.84:
            return yellow[1]
        stalk = (x * 2 + y) % 5 == 0
        lit = -nx * 0.45 - ny * 0.60
        if lit > 0.25:
            return yellow[5] if stalk else orange[5]
        if lit > -0.10:
            return yellow[4] if not stalk else orange[4]
        return yellow[2] if stalk else straw[3]

    cv.fill_ellipse(24.0, 17.5, 11.2, 4.8, _hay_shader)
    # Front slatted cedar rack bars holding the hay (x=14..34, y=17..26)
    cv.hline(13, 35, 17, wood[0])
    cv.hline(14, 34, 18, fwood[5])
    for sx in range(16, 34, 3):
        cv.vline(sx, 18, 25, fwood[4])
        cv.vline(sx + 1, 18, 25, wood[1])
    cv.hline(13, 35, 25, cedar[3])
    cv.hline(13, 35, 26, wood[0])

    # 2. Iron-Hooped Cedar Stave Water Bucket (x=40..51, y=18..31)
    # Bucket cylindrical stave body
    for y in range(21, 31):
        w_shrink = 1 if y >= 28 else 0
        x0, x1 = 40 + w_shrink, 51 - w_shrink
        is_hoop = y in (23, 28)
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 30:
                cv.px(x, y, steel[0] if is_hoop else wood[0])
            elif is_hoop:
                cv.px(x, y, steel[5] if x < 45 else (steel[3] if x < 48 else steel[1]))
            else:
                stave = (x % 3 == 0)
                cv.px(x, y, wood[1] if stave else (fwood[4] if x < 46 else cedar[2]))

    # 3/4 Elliptical Bucket Rim + Sparkling Clear Sky-Water (cx=45.5, cy=20.5, rx=5.5, ry=2.6)
    def _water_rim_shader(x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.78:
            return wood[0] if ny > 0.3 else fwood[5]
        # Rippling clear cyan-blue pasture water
        if -0.45 < nx < 0.15 and abs(ny + 0.1) < 0.28:
            return white[6]
        return glass[6] if (nx + ny) < 0.0 else (teal[4] if ny < 0.3 else teal[2])

    cv.fill_ellipse(45.5, 20.5, 5.6, 2.7, _water_rim_shader)
    # Curved iron bail handle resting across rim
    cv.line(40, 21, 44, 17, steel[4])
    cv.line(45, 17, 51, 21, steel[2])
    cv.px(44, 17, white[5])

    # 3. Plump Fluffy Cloud-Sheep Wool Bale bound with leather/twine straps (x=15..33, y=28..42)
    wool_puffs = [
        (19.5, 33.0, 4.5, 3.8),
        (24.5, 32.0, 5.2, 4.0),
        (29.0, 33.5, 4.5, 3.8),
        (19.0, 37.5, 4.6, 3.8),
        (24.5, 38.0, 5.5, 4.0),
        (29.5, 37.5, 4.5, 3.8),
    ]
    # Soft outer cloud-fleece contour first (coolwhite[0], never black!)
    for pcx, pcy, prx, pry in wool_puffs:
        cv.fill_ellipse(pcx, pcy, prx + 0.8, pry + 0.8, lambda _x, _y, _nx, _ny: cwhite[0])

    # Multi-tufted cloud fleece shading (sunlit white[6] top-left -> cream/coolwhite shadows)
    for pcx, pcy, prx, pry in wool_puffs:
        def _fleece_shader(x: int, y: int, nx: float, ny: float, cy_p: float = pcy) -> RGBA:
            h = det_hash(x, y, 613)
            lit = -nx * 0.55 - ny * 0.65 - (0.18 if cy_p > 35.0 else 0.0)
            if lit > 0.30:
                return white[6]
            if lit > 0.02:
                return white[5] if (h % 3 != 0) else cream[6]
            if lit > -0.28:
                return cwhite[4] if (h % 2 == 0) else white[3]
            return cwhite[2] if lit > -0.52 else cwhite[1]

        cv.fill_ellipse(pcx, pcy, prx, pry, _fleece_shader)

    # Two warm cinched leather binding straps + brass buckles pinching the wool bale (x=21 & x=27)
    for sx in (21, 27):
        for y in range(29, 42):
            if cv.get(sx, y)[3] == 255:
                cv.px(sx, y, cha[5] if y < 35 else cha[3])
                cv.px(sx + 1, y, cha[2] if y < 36 else cha[1])
        # Gleaming brass buckle on front face of bale
        cv.px(sx, 36, orange[5])
        cv.px(sx + 1, 36, yellow[5])


def build_cloud_sheep_pen(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_pen_walls_and_bedding(cv, pal)
    _draw_manger_bucket_and_wool_bale(cv, pal)
    return cv.to_image()


# ===========================================================================
# 5. si-f18-prop-aether-brazier-pair.png (3x2 = 48x32px, type: "prop")
#    Pair of Fluted Bronze Tripod Sanctuary Braziers burning with luminous cyan-white aether flame.
# ===========================================================================


def _draw_single_aether_brazier(
    cv: PixelCanvas,
    pal: PaletteBank,
    cx: float,
    *,
    flame_lean: int,
    seed: int,
) -> None:
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    stone = pal.ramp("stone")
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    yellow = pal.ramp("yellow")
    glass = pal.ramp("glass")
    teal = pal.ramp("teal")
    blue = pal.ramp("blue")
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    icx = int(round(cx))

    # 1. Ground 2-tone contact shadow + Carved White-Marble Sanctuary Plinth Disc (y=23..30)
    cv.contact_shadow_ellipse(cx + 0.8, 27.2, 9.6, 3.6, asphalt[0], pave[1])

    for dy in (2, 1):
        cv.fill_ellipse(
            cx,
            25.8 + dy,
            8.4,
            3.0,
            lambda _x, _y, nx, ny, d=dy: (
                None if ny < -0.05 else (stone[0] if d == 2 else (cwhite[2] if nx < 0 else stone[2]))
            ),
        )

    def _plinth_top(x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.88:
            return stone[1] if (nx + ny) > 0.15 else cwhite[2]
        # Cyan aether light reflection on marble plinth top!
        if d < 0.55:
            return cwhite[5] if (nx + ny) < 0.1 else blue[5]
        return white[5] if (nx + ny) < 0 else cwhite[3]

    cv.fill_ellipse(cx, 25.5, 8.2, 2.8, _plinth_top)

    # 2. Cast-Bronze Tripod Scroll Legs + Lower Stretcher Ring (y=19..27)
    # Horizontal bronze stretcher ring linking the 3 legs
    cv.hline(icx - 5, icx + 5, 23, cha[1])
    cv.hline(icx - 4, icx + 4, 22, cha[5])
    cv.px(icx - 2, 22, orange[5])

    # Left lion-paw tripod leg (icx - 6 .. icx - 4)
    cv.line(icx - 4, 19, icx - 6, 25, cha[0])
    cv.line(icx - 3, 19, icx - 5, 25, cha[6])
    cv.px(icx - 6, 25, orange[5])
    cv.px(icx - 7, 26, cha[4])
    cv.px(icx - 6, 26, cha[1])

    # Right lion-paw tripod leg (icx + 4 .. icx + 6)
    cv.line(icx + 4, 19, icx + 6, 25, cha[0])
    cv.line(icx + 3, 19, icx + 5, 25, cha[4])
    cv.px(icx + 6, 25, cha[5])
    cv.px(icx + 7, 26, cha[2])
    cv.px(icx + 6, 26, cha[0])

    # Center foreground scroll leg (icx - 1 .. icx + 1, y=20..27)
    cv.rect(icx - 1, 20, icx + 1, 26, cha[0])
    cv.vline(icx - 1, 20, 25, orange[5])
    cv.vline(icx, 20, 26, cha[5])
    cv.px(icx, 26, yellow[5])
    cv.hline(icx - 1, icx + 1, 27, cha[1])

    # 3. Wide Fluted Cast-Bronze Sanctuary Fire Bowl (cx, y=13..21, rx=8.8, ry=3.8)
    for y in range(15, 21):
        t = (y - 15) / 5.0
        half_w = int(round(8.5 * math.sqrt(max(0.18, 1.0 - t * 0.72))))
        x0, x1 = icx - half_w, icx + half_w
        for x in range(x0, x1 + 1):
            nx = (x - cx) / max(1.0, half_w)
            if x == x0 or x == x1 or y == 20:
                cv.px(x, y, cha[0])
                continue
            # Gadrooned vertical flutes along curved bronze bowl belly
            flute = (x - icx) % 2 == 0
            if nx < -0.35:
                col = yellow[5] if (flute and y <= 16) else orange[5]
            elif nx < 0.15:
                col = cha[6] if flute else cha[4]
            elif nx < 0.55:
                col = cha[4] if flute else cha[2]
            else:
                col = cha[2]
            cv.px(x, y, col)

    # Side bronze drop-ring handles hanging at bowl ears (icx - 9 and icx + 9)
    for hx, hcol in ((icx - 9, orange[5]), (icx + 9, cha[5])):
        cv.px(hx, 15, cha[1])
        cv.px(hx, 16, hcol)
        cv.px(hx, 17, cha[3])

    # 3/4 Elliptical Brazier Rim + Incandescent Cyan Crystal Coals Inside Basin (cy=14.2)
    def _basin_shader(x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.86:
            return cha[0] if ny > 0.35 else (yellow[5] if (nx + ny) < -0.2 else cha[6])
        if d > 0.72:
            return orange[5] if ny > 0 else cha[3]
        # Glowing cyan-blue crystal coals & white-hot core inside bowl
        h = det_hash(x, y, seed)
        if d < 0.38:
            return white[6]
        if (h % 3 == 0) or d < 0.56:
            return glass[6] if ny > -0.2 else teal[5]
        return glass[4] if nx > 0 else blue[4]

    cv.fill_ellipse(cx, 14.2, 8.6, 3.4, _basin_shader)

    # 4. Swirling Multi-Tongued Luminous Cyan-White Aether Flame (y=2..14, binary alpha 255!)
    # Crisp saturated cyan/cobalt outer silhouette so the incandescent core pops on light & dark maps!
    for y in range(2, 15):
        u = (14 - y) / 12.0
        sway = flame_lean * math.sin(u * math.pi * 1.35)
        fcx = cx + sway

        # Central tall flame tongue + two distinct side tongues
        main_rx = max(1.1, 4.8 * ((1.0 - u) ** 0.72))
        for x in range(icx - 7, icx + 8):
            dx = x - fcx
            main_val = 1.0 - abs(dx) / main_rx

            side_val = -1.0
            if u < 0.56:
                lu = u / 0.56
                srx = max(0.9, 2.2 * (1.0 - lu * 0.75))
                side_val = max(
                    1.0 - abs(x - (icx - 4.2 + 0.4 * flame_lean)) / srx,
                    1.0 - abs(x - (icx + 4.2 + 0.4 * flame_lean)) / srx,
                ) * 0.72

            intensity = max(main_val, side_val)
            if intensity <= 0.0:
                continue

            if intensity > 0.72 and u < 0.62:
                col = white[6]
            elif intensity > 0.52 and u < 0.78:
                col = glass[6] if (x + y) % 2 == 0 else cwhite[5]
            elif intensity > 0.30:
                col = teal[5] if dx <= 0 else glass[5]
            elif intensity > 0.14:
                col = teal[3] if dx <= 0 else glass[4]
            else:
                col = glass[2] if u < 0.70 else teal[2]
            cv.px(x, y, col)

    # Crisp cyan & cobalt spark motes rising above flame
    cv.px(icx + flame_lean, 1, glass[4])
    cv.px(icx - 3, 4 if flame_lean > 0 else 5, teal[4])
    cv.px(icx + 4, 5 if flame_lean > 0 else 3, glass[5])


def build_aether_brazier_pair(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 32)
    # Matched sanctuary pair with opposing subtle breeze sway so flames feel alive!
    _draw_single_aether_brazier(cv, pal, cx=12.5, flame_lean=1, seed=701)
    _draw_single_aether_brazier(cv, pal, cx=35.5, flame_lean=-1, seed=709)
    return cv.to_image()


# ===========================================================================
# 6. si-f18-prop-carrier-bird-roost.png (2x3 = 32x48px, type: "prop")
#    Ornate Domed Brass-and-Cedar Sky-Post Messenger Dovecote on carved post with leather mail tubes.
# ===========================================================================


def _draw_roost_pedestal_and_mail_tubes(cv: PixelCanvas, pal: PaletteBank) -> None:
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    stone = pal.ramp("stone")
    cedar = pal.ramp("cedar")
    wood = pal.ramp("wood")
    fwood = pal.ramp("floorwood")
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    yellow = pal.ramp("yellow")
    brick = pal.ramp("brick")
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # 1. Ground 2-tone contact shadow (y=41..46)
    cv.contact_shadow_ellipse(16.5, 43.5, 11.2, 3.2, asphalt[0], pave[1])

    # 2. Stepped Carved White-Marble & Cast-Bronze Post Plinth (x=7..24, y=38..45)
    cv.box(7, 41, 24, 45, stone[0], stone[2])
    cv.hline(8, 23, 41, white[6])
    cv.hline(8, 23, 42, white[4])
    for x in range(8, 24):
        cv.px(x, 43, cwhite[3] if x < 16 else stone[3])
        cv.px(x, 44, stone[2] if x < 16 else stone[1])

    # Upper tapered marble collar + bronze molding ring (x=9..22, y=38..40)
    cv.box(9, 38, 22, 40, stone[0], cwhite[3])
    cv.hline(10, 21, 38, white[5])
    cv.hline(11, 20, 37, cha[1])
    cv.hline(11, 19, 36, cha[6])
    cv.px(12, 36, orange[5])

    # 3. Stout Carved Cedar Central Post + Curved Diagonal Corbel Brackets (y=25..36)
    for y in range(25, 36):
        cv.px(12, y, wood[0])
        cv.px(13, y, fwood[5] if y % 4 != 0 else fwood[4])
        cv.px(14, y, fwood[4])
        cv.px(15, y, cedar[4])
        cv.px(16, y, cedar[3])
        cv.px(17, y, wood[2])
        cv.px(18, y, wood[1])
        cv.px(19, y, wood[0])
    # Carved flute ring midway on post (y=31)
    cv.hline(12, 19, 31, wood[0])
    cv.hline(13, 17, 32, orange[5])

    # Diagonal cedar corbel struts bracing gallery deck (left x=7..12, right x=19..24, y=26..31)
    for k in range(5):
        cv.px(11 - k, 30 - k, fwood[4])
        cv.px(11 - k, 31 - k, wood[0])
        cv.px(20 + k, 30 - k, cedar[3])
        cv.px(20 + k, 31 - k, wood[0])

    # 4. Hanging Stitched Leather Sky-Post Mail Scroll Tubes (zero letters/text!)
    # Left double leather scroll tube bundle (x=5..10, y=27..36) & Right single brass-capped tube (x=21..25, y=27..35)
    # Brass suspension hooks under gallery deck
    cv.px(8, 27, yellow[5])
    cv.px(23, 27, orange[5])

    # Left stitched russet-leather mail tube + crimson wax seal dot
    cv.box(5, 28, 10, 36, cha[0], cha[4])
    cv.hline(6, 9, 28, orange[5])  # Brass top cap
    cv.hline(6, 9, 35, cha[6])     # Brass bottom cap
    for y in range(29, 35):
        cv.px(6, y, cha[6])
        cv.px(7, y, cha[5])
        cv.px(8, y, cha[3])
        cv.px(9, y, cha[2])
    # Leather strap & tiny crimson wax seal bead (pure 2px dot, zero text)
    cv.hline(5, 10, 31, cha[1])
    cv.px(7, 32, brick[4])
    cv.px(8, 32, brick[3])

    # Right cylindrical leather dispatch case with brass buckle
    cv.box(21, 28, 26, 35, cha[0], cha[3])
    cv.hline(22, 25, 28, orange[5])
    cv.hline(22, 25, 34, cha[5])
    for y in range(29, 34):
        cv.px(22, y, cha[5])
        cv.px(23, y, cha[4])
        cv.px(24, y, cha[2])
        cv.px(25, y, cha[1])
    cv.hline(21, 26, 31, cha[1])
    cv.px(23, 31, yellow[5])


def _draw_roost_house_and_brass_dome(cv: PixelCanvas, pal: PaletteBank) -> None:
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    cedar = pal.ramp("cedar")
    wood = pal.ramp("wood")
    fwood = pal.ramp("floorwood")
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    yellow = pal.ramp("yellow")
    rooftile = pal.ramp("rooftile")
    glass = pal.ramp("glass")
    ink = pal.ramp("ink")

    # 1. Projecting 3/4 Octagonal Cedar & Brass Landing Gallery Deck (x=3..28, y=22..26)
    cv.box(3, 23, 28, 26, wood[0], cedar[3])
    cv.hline(4, 27, 23, fwood[5])
    cv.hline(4, 27, 24, fwood[4])
    cv.hline(4, 27, 25, wood[2])
    # Turned miniature brass balustrade rail & corner perching pegs (y=21..23)
    cv.hline(3, 28, 21, cha[5])
    for bx in (4, 8, 12, 19, 23, 27):
        cv.px(bx, 22, yellow[5] if bx < 16 else cha[6])
    # Projecting wooden bird perches on left and right
    cv.hline(1, 3, 24, fwood[5])
    cv.hline(1, 3, 25, wood[1])
    cv.hline(28, 30, 24, cedar[4])
    cv.hline(28, 30, 25, wood[0])

    # 2. Paneled Cedar Dovecote House Body (x=5..26, y=12..23) with 2 Arched Roost Openings
    cv.box(5, 12, 26, 23, wood[0], cedar[3])
    for y in range(13, 23):
        for x in range(6, 26):
            if x < 10:
                col = fwood[5] if y % 3 != 0 else fwood[4]
            elif x < 21:
                col = cedar[4] if (x != 15 and x != 16) else wood[2]
            else:
                col = wood[2] if y % 3 != 0 else wood[1]
            cv.px(x, y, col)

    # Left Arched Roost Alcove (x=8..13, y=14..22) — occupied by a perched white sky-dove!
    cv.rect(9, 15, 12, 22, ink[0])
    cv.hline(9, 12, 14, cha[5])
    cv.px(8, 15, cha[6])
    cv.px(13, 15, cha[3])
    # Cute white messenger dove silhouette peeking out on left sill
    cv.rect(9, 18, 11, 21, white[5])
    cv.hline(9, 10, 17, white[6])  # Round white crown
    cv.px(11, 19, cwhite[3])       # Folded wing feather
    cv.px(9, 18, ink[0])           # Tiny dark eye below crown
    cv.px(8, 18, orange[5])        # Tiny golden beak!
    cv.hline(8, 13, 22, fwood[5])

    # Right Arched Roost Alcove (x=18..23, y=14..22) — cozy dark nest interior with straw glint
    cv.rect(19, 15, 22, 22, ink[0])
    cv.hline(19, 22, 14, cha[4])
    cv.px(18, 15, cha[5])
    cv.px(23, 15, cha[2])
    cv.hline(19, 21, 21, yellow[4])  # Warm straw nest rim inside opening
    cv.hline(18, 23, 22, cedar[4])

    # 3. Ornate Ribbed 3/4 Brass-and-Slate Dome Roof + Sky-Vane Finial (x=3..28, y=1..13)
    # Scalloped slate-blue & brass eaves cornice (x=3..28, y=11..13)
    cv.hline(3, 28, 13, wood[0])
    for x in range(3, 29):
        scallop = (x % 3 == 0)
        cv.px(x, 12, orange[5] if (scallop and x < 17) else (cha[5] if scallop else rooftile[2]))
        cv.px(x, 11, rooftile[5] if x < 14 else (rooftile[4] if x < 22 else rooftile[2]))

    # Segmented 3/4 Cast-Bronze & Gilded Brass Dome (cx=15.5, y=5..10)
    for y in range(5, 11):
        t = (10 - y) / 5.5
        half_w = int(round(11.5 * math.sqrt(max(0.12, 1.0 - (t * t) * 0.78))))
        x0, x1 = int(round(15.5 - half_w)), int(round(15.5 + half_w))
        for x in range(x0, x1 + 1):
            nx = (x - 15.5) / max(1.0, half_w)
            if x == x0 or x == x1 or (y == 5 and abs(x - 15.5) > half_w - 1):
                cv.px(x, y, cha[0])
                continue
            # Raised brass meridian ribs at nx ~ -0.45, 0.0, +0.45
            is_rib = abs(nx + 0.45) < 0.12 or abs(nx) < 0.10 or abs(nx - 0.45) < 0.12
            if is_rib:
                col = yellow[5] if nx < -0.1 else (orange[5] if nx < 0.25 else cha[5])
            elif nx < -0.35:
                col = orange[5] if y <= 7 else cha[6]
            elif nx < 0.15:
                col = cha[6] if y <= 6 else cha[5]
            elif nx < 0.55:
                col = cha[4]
            else:
                col = cha[2]
            cv.px(x, y, col)

    # Luminous cyan aether beacon jewel set in front of dome brow (x=15..16, y=8..9)
    cv.box(14, 7, 17, 10, cha[1], glass[5])
    cv.px(15, 8, white[6])
    cv.px(16, 8, glass[6])
    cv.px(15, 9, glass[5])

    # Gleaming Brass Spire Finial & Winged Sky-Post Wind Vane (y=1..5)
    cv.hline(13, 18, 4, cha[4])
    cv.px(15, 4, yellow[5])
    cv.vline(15, 1, 4, orange[5])
    cv.vline(16, 1, 4, cha[3])
    # Brass directional wind-vane feather banner (x=12..20, y=2..3)
    cv.hline(12, 20, 2, yellow[5])
    cv.hline(17, 20, 3, orange[4])
    cv.px(12, 2, white[6])


def build_carrier_bird_roost(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(32, 48)
    _draw_roost_pedestal_and_mail_tubes(cv, pal)
    _draw_roost_house_and_brass_dome(cv, pal)
    return cv.to_image()


# ===========================================================================
# Batch Registry, CLI Runner & Strict Palette/Alpha Verification
# ===========================================================================

SPRITE_BUILDERS: list[tuple[str, tuple[int, int], Callable[[PaletteBank], Image.Image]]] = [
    ("si-f18-prop-teleport-waystone.png", (64, 64), build_teleport_waystone),
    ("si-f18-prop-wind-chime-pergola.png", (64, 64), build_wind_chime_pergola),
    ("si-f18-prop-anchor-capstan.png", (48, 32), build_anchor_capstan),
    ("si-f18-prop-cloud-sheep-pen.png", (64, 48), build_cloud_sheep_pen),
    ("si-f18-prop-aether-brazier-pair.png", (48, 32), build_aether_brazier_pair),
    ("si-f18-prop-carrier-bird-roost.png", (32, 48), build_carrier_bird_roost),
]


def generate_all(
    out_dir: Path,
    palette_path: Path = PALETTE_PATH,
    preview_4x_dir: Path | None = None,
) -> int:
    """Render all 6 F10 Sky-Island sprites and verify locked-palette & binary-alpha compliance."""
    out_dir.mkdir(parents=True, exist_ok=True)
    if preview_4x_dir is not None:
        preview_4x_dir.mkdir(parents=True, exist_ok=True)

    pal = PaletteBank(palette_path)
    allowed_rgb = load_palette(palette_path)

    failed = 0
    for filename, expected_size, builder in SPRITE_BUILDERS:
        img = builder(pal)
        if img.size != expected_size:
            raise ValueError(f"{filename}: expected {expected_size}, got {img.size}")
        out_path = out_dir / filename
        img.save(out_path, format="PNG")

        if preview_4x_dir is not None:
            img_4x = img.resize((img.width * 4, img.height * 4), resample=Image.Resampling.NEAREST)
            img_4x.save(preview_4x_dir / filename, format="PNG")

        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else "FAIL"
        if not rep.ok:
            failed += 1
        err_s = f" | {'; '.join(rep.errors)}" if rep.errors else ""
        print(
            f"[{status}] {filename:38s} {rep.width:3d}x{rep.height:<3d} "
            f"colors={rep.unique_colors:2d} dL={rep.oklab_dl_span:4.1f} adj={rep.adj_oklab_dl:4.2f} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"sha={rep.pixel_sha256[:12]}{err_s}"
        )

    print(f"F10 Summary: {len(SPRITE_BUILDERS) - failed}/{len(SPRITE_BUILDERS)} PASS -> {out_dir}")
    return 1 if failed else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate F10 Sky-Island Outdoor Sanctum & Dock Props C (6 PNGs)")
    parser.add_argument(
        "--out",
        type=Path,
        default=DEFAULT_STAGE_DIR,
        help="Target directory for the 6 generated 1x PNGs",
    )
    parser.add_argument(
        "--palette",
        type=Path,
        default=PALETTE_PATH,
        help="Locked JSON palette path",
    )
    parser.add_argument(
        "--preview-4x",
        type=Path,
        default=None,
        help="Optional directory to write 4x NEAREST preview PNGs",
    )
    args = parser.parse_args(argv)
    return generate_all(args.out, args.palette, args.preview_4x)


if __name__ == "__main__":
    raise SystemExit(main())
