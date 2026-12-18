#!/usr/bin/env python3
"""F29 — Authentic object-gen-v2 Gold Standard Prehistoric Indoor Hunter, Tamer & Cavern Props D.

Produces ONLY these 6 strict 3/4 top-down pixel-art sprites for `prehistoric`:
  1. pr-f18-in-meat-butcher-block.png         (4x3 = 64x48px, type: "furniture")
     Massive Redwood Stump Butcher Block with primeval rib cut, obsidian cleaver,
     carved basalt rock-salt bowl & woven sinew utility basket.
  2. pr-f18-in-tallow-stone-brazier.png       (2x3 = 32x48px, type: "furniture")
     Carved Basalt Tripod Standing Brazier burning warm resinous tallow flame
     cradled on three curved bleached mammoth-rib legs.
  3. pr-f18-in-raptor-saddle-stand.png        (3x3 = 48x48px, type: "furniture")
     Wooden Sawhorse Tack Stand holding a stitched red-ochre hide dinosaur riding
     saddle with ivory pommel, bone stirrup, bone bit & coiled liana reins.
  4. pr-f18-in-stalagmite-crystal-cluster.png (3x4 = 48x64px, type: "prop")
     Cavern Limestone Stalagmite Spire rising from tiered dripstone flowstone,
     embedded with glowing turquoise & warm amber mineral crystal clusters.
  5. pr-f18-in-fermenting-berry-vats.png      (4x3 = 64x48px, type: "furniture")
     Pair of Large Red-Ochre Clay Brewing Vats (one palm-leaf sealed, one open
     bubbling berry mash) with long wooden mash paddle & aurochs drinking horn rack.
  6. pr-f18-in-bone-flute-drum-mat.png        (3x2 = 48x32px, type: "furniture")
     Woven Reed Ceremonial Musician Mat arranged with paired rawhide hand-drums,
     finger-holed vulture-bone flute & hexagonal tortoise-shell rattle.

Strict Art Rules Enforced:
  - 100% locked to `harness/object-gen-v2/palettes/prehistoric.json`
    (pv=0, av=0, #000000=0).
  - Zero text/letters anywhere (pure geometric tribal motifs only).
  - Material-colored [0] ramp contours (`wood[0]`, `darkwood[0]`, `stone[0]`,
    `kuro[0]`, `cream[0]`, `cha[0]`, `aka[0]`, `teal[0]`, `foliage[0]`).
  - Generous 3/4 top planes (25-45% top visibility) + grounded 2-tone shadows.
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Callable

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "prehistoric.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata" / "prehistoric" / "ogv2-f180" / "pieces"

if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


# ===========================================================================
# Locked Palette Bank & Binary-Alpha 3/4 Pixel Canvas
# ===========================================================================


class PaletteBank:
    """Typed ramp lookup around prehistoric.json returning exact opaque RGBA colors."""

    def __init__(self, json_path: Path) -> None:
        raw = json.loads(json_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        for name, hex_list in raw["ramps"].items():
            self.ramps[name] = [self._hex_to_rgba(h) for h in hex_list]

    @staticmethod
    def _hex_to_rgba(h: str) -> RGBA:
        s = h.strip().lstrip("#")
        rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
        if rgb == (0, 0, 0):
            raise ValueError("Pure black #000000 is forbidden!")
        return (rgb[0], rgb[1], rgb[2], 255)

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        clamped = max(0, min(len(arr) - 1, idx))
        return arr[clamped]

    def ramp(self, name: str) -> list[RGBA]:
        return self.ramps[name]


class PixelCanvas:
    """Integer-grid RGBA pixel canvas with crisp binary-alpha 3/4 geometry helpers."""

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

    def is_opaque(self, x: int, y: int) -> bool:
        return self.get(x, y)[3] == 255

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

    def stroke_polygon(self, pts: list[tuple[float, float]], color: RGBA) -> None:
        n = len(pts)
        for i in range(n):
            p1 = pts[i]
            p2 = pts[(i + 1) % n]
            self.line(int(round(p1[0])), int(round(p1[1])), int(round(p2[0])), int(round(p2[1])), color)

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
            return inner if math.hypot(nx, ny) < 0.72 else outer

        self.fill_ellipse(cx, cy, rx, ry, _shade, only_empty=True)

    def draw_ivory_curve(
        self,
        pts: list[tuple[float, float, float]],
        cream: list[RGBA],
        white: list[RGBA],
        aka: list[RGBA],
        *,
        band_idx: tuple[int, int] = (-1, -1),
    ) -> None:
        """Two-pass sculpted 3/4 cylindrical bone/ivory curve (contour pass -> lit ivory core)."""
        for cx, cy, r in pts:
            rr = max(1.1, r)
            self.fill_ellipse(cx, cy, rr, rr, lambda _x, _y, _nx, _ny: cream[0])

        for idx, (cx, cy, r) in enumerate(pts):
            in_band = band_idx[0] <= idx <= band_idx[1]
            core_r = max(0.65, r - 0.85)

            def _core(_x: int, _y: int, nx: float, ny: float, b: bool = in_band) -> RGBA:
                if b:
                    return aka[4] if (nx + ny < 0.0) else aka[2]
                if nx < -0.15 and ny < 0.22:
                    return white[6]
                if nx + ny < 0.28:
                    return cream[5]
                if nx + ny < 0.68:
                    return cream[4]
                return cream[3]

            self.fill_ellipse(cx, cy, core_r, core_r, _core)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata(self.buf)
        return im


# ===========================================================================
# 1. pr-f18-in-meat-butcher-block.png (4x3 tiles = 64x48px, type: "furniture")
#    Massive Redwood Stump Butcher Block with primeval rib cut, obsidian
#    cleaver, carved basalt salt bowl & woven sinew utility basket.
# ===========================================================================


def _draw_redwood_stump_base_and_top(cv: PixelCanvas, pal: PaletteBank) -> None:
    asph = pal.ramp("asphalt")
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    cha = pal.ramp("cha")
    aka = pal.ramp("aka")
    cream = pal.ramp("cream")
    yellow = pal.ramp("yellow")
    straw = pal.ramp("straw")
    brick = pal.ramp("brick")

    # Grounded 2-tone contact shadow under massive redwood stump & side sinew basket
    cv.contact_shadow_ellipse(25.5, 40.5, 22.0, 6.2, asph[0], asph[1])
    cv.contact_shadow_ellipse(52.0, 41.2, 9.5, 4.2, asph[0], asph[1])

    # Splayed ancient redwood buttress roots gripping cavern floor (y=34..45)
    root_lobes = [
        [(8, 34), (13, 35), (11, 43), (4, 42), (5, 38)],
        [(16, 36), (22, 37), (21, 45), (14, 45), (14, 40)],
        [(28, 37), (35, 36), (37, 44), (30, 45), (28, 41)],
        [(38, 34), (44, 33), (47, 40), (43, 43), (38, 40)],
    ]
    for r_idx, pts in enumerate(root_lobes):
        def _root_sh(x: int, y: int, ri: int = r_idx) -> RGBA:
            if ri == 0:
                return cha[4] if (x + y) % 3 != 0 else cha[3]
            if ri == 1:
                return cha[3] if x < 19 else cha[2]
            if ri == 2:
                return cha[2] if x < 33 else wood[2]
            return wood[2] if y < 38 else dwood[2]

        cv.fill_polygon(pts, _root_sh)
        cv.stroke_polygon(pts, dwood[0])

    # Massive Furrowed Redwood Bark Trunk Cylinder (x=8..43, y=16..42)
    fissure_xs = {11, 15, 20, 25, 30, 35, 39}
    for y in range(16, 43):
        flare = max(0, (y - 34) // 2)
        x0 = 8 - flare
        x1 = 43 + flare
        # Curved front bottom rim following 3/4 ellipse
        for x in range(x0, x1 + 1):
            nx = (x - 25.5) / 18.0
            bottom_y = int(round(38.5 + 4.2 * math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx)))))
            if y > bottom_y:
                continue
            if x in (x0, x1) or y == bottom_y:
                cv.px(x, y, dwood[0])
                continue
            # Braided rawhide & sinew barrel hoop around mid-stump (y=28..30)
            band_y = int(round(27.5 + 2.5 * math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx)))))
            if band_y <= y <= band_y + 2:
                if y == band_y:
                    cv.px(x, y, dwood[1])
                elif y == band_y + 1:
                    cv.px(x, y, straw[5] if (x % 3 != 0 and nx < 0.35) else straw[3])
                else:
                    cv.px(x, y, straw[2] if nx < 0.25 else cha[0])
                continue

            # Deep vertical redwood bark furrows & warm fibrous ridges
            in_fissure = ((x + (y // 5)) in fissure_xs) or (x in fissure_xs and y % 4 != 0)
            if in_fissure:
                cv.px(x, y, dwood[1] if nx < 0.0 else dwood[0])
            elif nx < -0.52:
                cv.px(x, y, aka[4] if (y % 3 != 0) else cha[4])
            elif nx < -0.10:
                cv.px(x, y, aka[3] if ((x + y) % 4 != 0) else cha[4])
            elif nx < 0.32:
                cv.px(x, y, cha[3] if (y % 3 != 0) else aka[2])
            elif nx < 0.68:
                cv.px(x, y, cha[2] if (x % 2 == 0) else wood[2])
            else:
                cv.px(x, y, wood[1])

    # Carved Bone Tension Toggle pinned over the front sinew strap (x=24..27, y=29..32)
    cv.hline(23, 28, 30, cream[5])
    cv.hline(24, 27, 31, cream[3])
    cv.px(25, 29, dwood[0])
    cv.px(26, 32, dwood[0])

    # Generous 3/4 Redwood Heartwood Chopping Top Plane (cx=25.5, cy=16.5, rx=18.2, ry=7.8)
    def _stump_top(x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.90:
            return dwood[0]
        # Rugged outer redwood bark lip
        if d > 0.81:
            return cha[2] if (nx + ny < 0.1) else dwood[2]
        # Pale creamy sapwood ring framing warm reddish heartwood
        if d > 0.69:
            return cream[5] if (nx + ny < -0.15) else (yellow[4] if nx < 0.35 else yellow[3])
        # Chopping juice & cleaver score zone near center-left
        if -0.35 <= nx <= 0.25 and -0.25 <= ny <= 0.35:
            if (x + 2 * y) % 7 == 0:
                return brick[2]
            if d < 0.26:
                return brick[4] if (x + y) % 2 == 0 else aka[4]
        # Concentric growth rings across reddish-ochre redwood heartwood
        ring_wave = int(round(d * 11.0))
        lit = -0.45 * nx - 0.55 * ny
        if ring_wave % 3 == 0:
            return aka[4] if lit > -0.1 else aka[3]
        if lit > 0.22:
            return aka[6]
        if lit > -0.12:
            return cha[6] if ring_wave % 2 == 0 else aka[5]
        return cha[5]

    cv.fill_ellipse(25.5, 16.5, 18.2, 7.8, _stump_top)
    # Crisp V-shaped timber check crack on front-left sapwood rim
    cv.line(13, 20, 16, 18, dwood[1])
    cv.px(14, 20, cha[2])


def _draw_rib_roast_cleaver_salt_and_basket(cv: PixelCanvas, pal: PaletteBank) -> None:
    red = pal.ramp("red")
    brick = pal.ramp("brick")
    aka = pal.ramp("aka")
    cream = pal.ramp("cream")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    kuro = pal.ramp("kuro")
    glass = pal.ramp("glass")
    stone = pal.ramp("stone")
    cha = pal.ramp("cha")
    wood = pal.ramp("wood")
    straw = pal.ramp("straw")
    fwood = pal.ramp("floorwood")
    foliage = pal.ramp("foliage")

    # 1. Primeval Dino/Mammoth Rib Rack Cut on left-center of block (x=10..27, y=5..18)
    cv.fill_ellipse(19.0, 15.8, 8.8, 3.6, lambda _x, _y, _nx, _ny: aka[2])
    meat_pts = [(10, 13), (13, 9), (23, 8), (27, 11), (26, 16), (18, 18), (11, 16)]

    def _meat_shader(x: int, y: int) -> RGBA:
        # Smooth marbled fat ribbons across primeval ribeye loin
        if (x + y) in (24, 29, 34) and 13 <= x <= 24 and 10 <= y <= 15:
            return cream[5]
        if y <= 11:
            return red[4] if x < 21 else red[3]
        if y <= 14:
            return red[3] if x < 22 else brick[4]
        return red[1] if x > 18 else red[2]

    cv.fill_polygon(meat_pts, _meat_shader)
    cv.stroke_polygon(meat_pts, red[0])
    # Glossy fat cap highlight along upper loin ridge
    cv.hline(14, 21, 9, cream[6])
    cv.hline(13, 22, 10, aka[6])

    # Three well-spaced curved bleached ivory rib bones arching smoothly out of the rib rack
    for rx_off in (13, 18, 23):
        rib_pts = [
            (rx_off - 0.8 * math.sin((s / 10.0) * math.pi), 13.0 - s * 0.78, 1.25 - 0.22 * (s / 10.0))
            for s in range(11)
        ]
        cv.draw_ivory_curve(rib_pts, cream, white, aka)
        cv.px(rx_off, 13, red[3])
        cv.px(rx_off + 1, 13, red[2])

    # Sprig of wild prehistoric fern-herb garnish beside rib cut (x=24..28, y=16..19)
    cv.line(24, 18, 28, 17, foliage[3])
    cv.px(25, 17, foliage[5])
    cv.px(27, 16, foliage[6])
    cv.px(26, 18, foliage[4])

    # 2. Carved Basalt Bowl heaped with White Rock Salt on upper-right top (x=33..42, y=7..14)
    salt_pts = [(34, 11), (36, 7), (39, 7), (41, 11), (38, 12), (35, 12)]
    cv.fill_polygon(salt_pts, lambda x, y: (
        white[6] if (x + y) % 2 == 0 and y <= 10 else (cwhite[5] if x < 39 else cwhite[3])
    ))
    cv.stroke_polygon(salt_pts, cwhite[0])
    cv.px(37, 8, white[6])
    cv.px(38, 8, white[6])
    cv.fill_ellipse(37.5, 12.0, 4.8, 2.4, lambda _x, _y, nx, ny: (
        stone[0] if math.hypot(nx, ny) > 0.80 else (stone[4] if (ny < 0.0 and nx < 0.1) else stone[2])
    ))
    # Re-expose sparkling salt heap crest rising out of the basalt mortar mouth
    cv.fill_polygon([(35, 11), (36, 8), (39, 8), (40, 11)], lambda x, y: (
        white[6] if x <= 38 and y <= 9 else cwhite[5]
    ))

    # 3. Heavy Obsidian Butcher Cleaver embedded into front-right chopping block (x=28..41, y=10..21)
    blade_pts = [(28, 18), (29, 12), (36, 11), (37, 16), (31, 19)]

    def _cleaver_blade(x: int, y: int) -> RGBA:
        if y <= 13:
            return glass[5] if x <= 33 else kuro[5]
        if x <= 30:
            return cwhite[5] if y == 14 else glass[4]
        return kuro[2] if (x + y) % 3 == 0 else kuro[1]

    cv.fill_polygon(blade_pts, _cleaver_blade)
    cv.stroke_polygon(blade_pts, kuro[0])
    # Razor-sharp specular spine highlight & wood embed notch
    cv.hline(30, 35, 12, cwhite[5])
    cv.hline(28, 32, 19, wood[0])
    # Deer-antler & red-ochre sinew lashed cleaver handle jutting right (x=36..42, y=12..15)
    cv.line(36, 13, 42, 12, cream[5])
    cv.line(36, 14, 42, 13, cha[4])
    cv.line(36, 15, 41, 14, wood[0])
    cv.rect(36, 12, 37, 15, aka[4])
    cv.px(37, 15, aka[1])

    # 4. Woven Sinew & Coiled Reed Utility Basket on right cavern floor (x=44..59, y=24..42)
    def _basket_wall(x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.88:
            return cha[0]
        coil = (y % 2 == 0)
        weave = ((x + y) % 3 == 0)
        if nx < -0.32:
            return straw[5] if coil else (fwood[5] if weave else fwood[4])
        if nx < 0.25:
            return straw[4] if coil else fwood[3]
        return straw[2] if coil else fwood[1]

    cv.fill_ellipse(51.5, 34.5, 7.6, 7.2, _basket_wall)

    # 3/4 Open Basket Rim (cx=51.5, cy=27.8, rx=7.4, ry=3.6)
    def _basket_rim(x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.87:
            return cha[0]
        if d > 0.64:
            return straw[5] if ((x + y) % 2 == 0) else straw[3]
        return wood[1]

    cv.fill_ellipse(51.5, 27.8, 7.4, 3.6, _basket_rim)

    # Cured red-ochre jerky strips & golden braided sinew hanks inside the basket mouth
    for jx, jy in [(48, 24), (50, 23), (52, 24)]:
        cv.vline(jx, jy, jy + 4, red[3])
        cv.vline(jx + 1, jy + 1, jy + 4, aka[4])
        cv.px(jx, jy, aka[6])
    # Coiled pale sinew cordage bundle on right side of basket + hanging loop
    cv.fill_ellipse(55.0, 26.8, 2.5, 1.8, lambda _x, _y, nx, ny: (
        cream[0] if math.hypot(nx, ny) > 0.82 else (white[5] if nx < 0.0 else cream[4])
    ))
    cv.line(55, 29, 57, 33, cream[5])
    cv.line(56, 29, 58, 33, cha[0])


def build_meat_butcher_block(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_redwood_stump_base_and_top(cv, pal)
    _draw_rib_roast_cleaver_salt_and_basket(cv, pal)
    return cv.to_image()


# ===========================================================================
# 2. pr-f18-in-tallow-stone-brazier.png (2x3 tiles = 32x48px, type: "furniture")
#    Carved Basalt Tripod Standing Brazier burning warm resinous tallow flame
#    cradled on three curved bleached mammoth-rib legs.
# ===========================================================================


def _draw_plinth_and_mammoth_rib_tripod(cv: PixelCanvas, pal: PaletteBank) -> None:
    asph = pal.ramp("asphalt")
    stone = pal.ramp("stone")
    kuro = pal.ramp("kuro")
    cream = pal.ramp("cream")
    white = pal.ramp("white")
    aka = pal.ramp("aka")
    straw = pal.ramp("straw")
    wood = pal.ramp("wood")
    orange = pal.ramp("orange")

    # Grounded 2-tone contact shadow on cavern floor
    cv.contact_shadow_ellipse(16.0, 42.6, 12.6, 4.2, asph[0], asph[1])

    # Low Carved Basalt Hearth Pad Ring anchoring tripod feet (cx=15.5, cy=41.2, rx=9.8, ry=3.4)
    def _plinth_sh(_x: int, _y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.85:
            return stone[0]
        # Subtle warm tallow-flame bounce glow at center of stone pad
        if d < 0.42:
            return orange[1] if (nx + ny < 0.1) else stone[2]
        if nx + ny < -0.20:
            return stone[4]
        if nx + ny < 0.30:
            return stone[3]
        return stone[1]

    cv.fill_ellipse(15.5, 41.2, 9.8, 3.4, _plinth_sh)

    # Rear-Center Mammoth-Rib Leg (drawn behind stretcher & front legs in darker shaded bone!)
    for y in range(25, 40):
        cv.vline(15, y, y, cream[2])
        cv.vline(16, y, y, cream[1])
        cv.px(14, y, cream[0])
        cv.px(17, y, cream[0])

    # Carved Basalt & Sinew Mid-Stretcher Ring bracing all 3 mammoth ribs (y=33..35)
    cv.rect(8, 33, 23, 35, kuro[2])
    cv.hline(8, 23, 33, stone[4])
    cv.hline(8, 23, 35, stone[0])
    cv.px(15, 34, orange[2])
    cv.px(16, 34, orange[1])

    # Sweeping Left-Front & Right-Front Bleached Mammoth-Rib Tripod Legs
    for side in (-1, 1):
        rib_pts: list[tuple[float, float, float]] = []
        steps = 22
        for s in range(steps + 1):
            u = s / float(steps)
            # Graceful outward rib bow in middle,planted firmly on plinth edge at bottom
            bow = math.sin(u * math.pi) * 2.8
            cx = 15.5 + side * (6.2 + bow + u * 2.2)
            cy = 23.5 + u * 18.2
            rad = 2.05 - 0.45 * u
            rib_pts.append((cx, cy, rad))
        cv.draw_ivory_curve(rib_pts, cream, white, aka, band_idx=(4, 7))

        # Crisscross sinew & red-ochre leather lashing at stretcher joint (y=32..36)
        joint_x = int(round(15.5 + side * 9.2))
        cv.rect(joint_x - 1, 32, joint_x + 1, 35, aka[3])
        cv.hline(joint_x - 1, joint_x + 1, 33, straw[5])
        cv.hline(joint_x - 1, joint_x + 1, 35, wood[0])


def _draw_basalt_bowl_and_tallow_flame(cv: PixelCanvas, pal: PaletteBank) -> None:
    stone = pal.ramp("stone")
    kuro = pal.ramp("kuro")
    orange = pal.ramp("orange")
    rtile = pal.ramp("rooftile")
    red = pal.ramp("red")
    yellow = pal.ramp("yellow")
    white = pal.ramp("white")
    straw = pal.ramp("straw")

    # Sculpted 3/4 Hemispherical Carved Basalt Fire Basin (x=4..27, y=15..28)
    for y in range(16, 29):
        v = (y - 16) / 12.0
        half_w = int(round(11.5 * math.sqrt(max(0.18, 1.0 - 0.72 * (v ** 1.65)))))
        x0 = 15 - half_w
        x1 = 16 + half_w
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 28:
                cv.px(x, y, kuro[0])
                continue
            nx = (x - 15.5) / max(1.0, float(half_w))
            # Stepped tribal chevron carving band across basalt belly (y=21..23)
            if 21 <= y <= 23:
                zig = (x + y) % 4 == 0
                if zig:
                    cv.px(x, y, orange[3] if y == 21 else stone[4])
                else:
                    cv.px(x, y, kuro[1] if nx > 0.1 else kuro[2])
                continue
            # Warm upper-lip firelight rim reflection on carved stone collar (y=16..18)
            if y <= 18 and abs(nx) < 0.85:
                cv.px(x, y, orange[3] if nx < 0.0 else rtile[3])
                continue
            if nx < -0.42:
                cv.px(x, y, stone[4])
            elif nx < 0.12:
                cv.px(x, y, stone[3] if y < 24 else kuro[3])
            elif nx < 0.55:
                cv.px(x, y, kuro[2])
            else:
                cv.px(x, y, kuro[1])

    # Rawhide & Mammoth-Sinew Socket Collars where rib tops clasp the basalt rim (x=4..7 & x=24..27)
    for sx in (5, 25):
        cv.rect(sx - 1, 20, sx + 1, 23, straw[4])
        cv.hline(sx - 1, sx + 1, 20, straw[5])
        cv.hline(sx - 1, sx + 1, 23, kuro[0])

    # Generous 3/4 Open Bowl Interior filled with Golden Molten Resinous Tallow (cx=15.5, cy=16.5, rx=10.5, ry=4.2)
    def _tallow_basin(x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.88:
            return kuro[0]
        if d > 0.72:
            # Warm fire-lit inner stone bevel
            return orange[4] if ny < 0.0 else stone[3]
        # Floating charred pine-resin & braided moss wick chunks
        if (x in (11, 20) and y == 17) or (x == 16 and y == 19):
            return kuro[1]
        if d < 0.36:
            return yellow[5]
        if d < 0.55:
            return orange[5] if (x + y) % 2 == 0 else rtile[5]
        return orange[3] if ny > 0.0 else rtile[4]

    cv.fill_ellipse(15.5, 16.5, 10.5, 4.2, _tallow_basin)

    # Multi-Tongued Warm Resinous Tallow Flame rising seamlessly from molten pool (x=8..23, y=2..17)
    outer_flame = [
        (10, 16), (8, 13), (9, 9), (12, 11), (12, 6),
        (15, 2), (18, 6), (19, 10), (21, 8), (23, 12), (21, 16),
    ]
    cv.fill_polygon(outer_flame, lambda x, y: (
        red[2] if y <= 6 else (red[3] if (x in (9, 22) or y <= 9) else orange[3])
    ))
    # Outline only the upper free-air flame silhouette (not across the molten pool base!)
    flame_air_rim = [
        (10, 16), (8, 13), (9, 9), (12, 11), (12, 6),
        (15, 2), (18, 6), (19, 10), (21, 8), (23, 12), (21, 16),
    ]
    for i in range(len(flame_air_rim) - 1):
        p1, p2 = flame_air_rim[i], flame_air_rim[i + 1]
        cv.line(p1[0], p1[1], p2[0], p2[1], red[1])

    mid_flame = [
        (11, 17), (10, 12), (13, 8), (15, 4), (17, 8), (20, 11), (20, 17),
    ]
    cv.fill_polygon(mid_flame, lambda x, y: (
        orange[4] if y <= 8 else (orange[5] if (x + y) % 2 == 0 else rtile[5])
    ))

    core_flame = [(13, 17), (13, 11), (15, 7), (17, 11), (18, 17)]
    cv.fill_polygon(core_flame, lambda _x, y: (
        rtile[6] if y <= 11 else (white[6] if y >= 14 else yellow[5])
    ))
    # Crisp glowing resinous embers drifting above flame tips
    cv.px(11, 4, orange[5])
    cv.px(20, 5, rtile[6])
    cv.px(16, 1, red[4])


def build_tallow_stone_brazier(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(32, 48)
    _draw_plinth_and_mammoth_rib_tripod(cv, pal)
    _draw_basalt_bowl_and_tallow_flame(cv, pal)
    return cv.to_image()


# ===========================================================================
# 3. pr-f18-in-raptor-saddle-stand.png (3x3 tiles = 48x48px, type: "furniture")
#    Wooden Sawhorse Tack Stand holding a stitched red-ochre hide dinosaur
#    riding saddle with ivory pommel, bone stirrup, bone bit & liana reins.
# ===========================================================================


def _draw_wooden_sawhorse_frame(cv: PixelCanvas, pal: PaletteBank) -> None:
    asph = pal.ramp("asphalt")
    wood = pal.ramp("wood")
    dwood = pal.ramp("darkwood")
    cedar = pal.ramp("cedar")
    cha = pal.ramp("cha")
    straw = pal.ramp("straw")
    aka = pal.ramp("aka")

    # Grounded 2-tone contact shadow spanning sawhorse A-frame legs
    cv.contact_shadow_ellipse(24.0, 41.8, 20.5, 4.8, asph[0], asph[1])

    # Rear A-frame legs drawn first in darker shaded cedar (left rear x=11..15, right rear x=31..36)
    rear_legs = [
        [(13, 20), (15, 20), (11, 40), (8, 40)],
        [(32, 20), (35, 20), (39, 40), (36, 40)],
    ]
    for pts in rear_legs:
        cv.fill_polygon(pts, lambda _x, y: wood[2] if y < 32 else wood[1])
        cv.stroke_polygon(pts, dwood[0])

    # Lower horizontal tack-shelf stretcher rails + woven bark saddle-soap pot (y=34..37)
    cv.rect(9, 35, 38, 37, wood[2])
    cv.hline(9, 38, 35, cedar[4])
    cv.hline(9, 38, 37, dwood[0])
    # Small clay & hide tallow-grease pot resting on lower stretcher shelf (x=27..32, y=30..35)
    cv.fill_ellipse(29.5, 33.0, 2.8, 2.4, lambda _x, _y, nx, ny: (
        aka[0] if math.hypot(nx, ny) > 0.80 else (aka[5] if nx < 0.0 else aka[2])
    ))
    cv.hline(28, 31, 30, straw[5])

    # Front A-frame splayed timber legs (left-front & right-front)
    front_legs = [
        [(11, 19), (14, 19), (9, 43), (6, 43)],
        [(12, 20), (15, 20), (18, 43), (15, 43)],
        [(33, 19), (36, 19), (41, 43), (38, 43)],
        [(31, 20), (34, 20), (31, 43), (28, 43)],
    ]
    for idx, pts in enumerate(front_legs):
        def _leg_sh(x: int, y: int, li: int = idx) -> RGBA:
            if li in (0, 2):
                return cedar[5] if (x + y) % 4 != 0 else cedar[3]
            return cha[4] if y < 34 else cha[2]

        cv.fill_polygon(pts, _leg_sh)
        cv.stroke_polygon(pts, dwood[0])

    # Heavy Horizontal Cedar Ridge-Pole protruding past both ends (x=4..43, y=17..21)
    cv.rect(4, 17, 43, 21, cha[3])
    cv.hline(4, 43, 17, cedar[5])
    cv.hline(4, 43, 18, cedar[4])
    cv.hline(4, 43, 21, dwood[0])
    cv.vline(4, 17, 21, dwood[0])
    cv.vline(43, 17, 21, dwood[0])
    # End-grain concentric rings on left timber butt (x=4..6, y=17..21)
    cv.rect(5, 18, 6, 20, cedar[6])
    cv.px(5, 19, cha[3])

    # Crisscross rawhide X-lashings at both sawhorse apexes (x=10..14 & x=33..37, y=17..22)
    for lx in (10, 33):
        cv.line(lx, 17, lx + 4, 21, straw[5])
        cv.line(lx + 4, 17, lx, 21, straw[4])
        cv.hline(lx, lx + 4, 22, dwood[0])


def _draw_ochre_raptor_saddle_bit_and_reins(cv: PixelCanvas, pal: PaletteBank) -> None:
    aka = pal.ramp("aka")
    red = pal.ramp("red")
    cha = pal.ramp("cha")
    cream = pal.ramp("cream")
    white = pal.ramp("white")
    straw = pal.ramp("straw")
    yellow = pal.ramp("yellow")
    foliage = pal.ramp("foliage")
    moss = pal.ramp("moss")
    dwood = pal.ramp("darkwood")

    # Padded spotted beast-fur under-blanket peeking beneath saddle skirt (x=12..35, y=16..31)
    pad_pts = [(12, 17), (35, 17), (36, 29), (31, 32), (16, 32), (11, 28)]
    cv.fill_polygon(pad_pts, lambda x, y: (
        cha[1] if ((x * 3 + y * 5) % 11 == 0) else (yellow[4] if x < 24 else yellow[3])
    ))
    cv.stroke_polygon(pad_pts, cha[0])

    # Stitched Red-Ochre Hide Saddle Skirt & Quilted Seat draped in 3/4 view (x=13..34, y=9..30)
    skirt_pts = [(13, 14), (20, 11), (28, 11), (34, 14), (33, 28), (27, 30), (18, 30), (14, 27)]

    def _saddle_hide(x: int, y: int) -> RGBA:
        # Deep quilted riding seat hollow at top center (y=11..16, x=18..28)
        if y <= 16 and 18 <= x <= 28:
            if (x + y) % 3 == 0:
                return aka[2]
            return cha[5] if x < 24 else cha[4]
        # Geometric tribal sun-chevron band across lower skirt (y=22..25)
        if 22 <= y <= 25:
            zig = abs(((x - 14) % 6) - 3)
            if (y - 22) == zig:
                return cream[5]
            return red[3] if x < 25 else red[2]
        if x < 21:
            return aka[5] if y < 21 else aka[4]
        if x < 28:
            return aka[4] if y < 21 else aka[3]
        return aka[2]

    cv.fill_polygon(skirt_pts, _saddle_hide)
    cv.stroke_polygon(skirt_pts, aka[0])

    # Crisp cream sinew perimeter whip-stitching along the saddle skirt border
    for sx in range(16, 32, 2):
        cv.px(sx, 28, cream[5])
    for sy in range(16, 27, 2):
        cv.px(15, sy, cream[5])
        cv.px(32, sy, straw[4])

    # Sculpted High Ivory-Reinforced Saddle Pommel Horn (front-left, x=13..19, y=6..15)
    pommel_pts = [
        (14.5 + 3.0 * ((s / 12.0) ** 1.3), 14.5 - s * 0.64, 1.80 - 0.38 * (s / 12.0))
        for s in range(13)
    ]
    cv.draw_ivory_curve(pommel_pts, cream, white, aka, band_idx=(3, 5))

    # Raised Rear Cantle Backrest with bleached bone crest trim (back-right, x=28..35, y=7..15)
    cantle_pts = [(28, 12), (30, 7), (34, 8), (35, 14), (30, 15)]
    cv.fill_polygon(cantle_pts, lambda x, y: aka[5] if y <= 9 else (aka[3] if x < 33 else aka[1]))
    cv.stroke_polygon(cantle_pts, aka[0])
    cv.line(29, 8, 33, 8, white[6])
    cv.line(30, 9, 34, 9, cream[4])

    # Dangling Leather Fender Strap & Carved Hollow Mammoth-Bone Stirrup (x=20..27, y=22..37)
    cv.vline(23, 22, 31, cha[2])
    cv.vline(24, 22, 31, cha[4])
    cv.px(23, 22, cream[5])
    for side_dx in (-1, 1):
        sx_end = 20 if side_dx < 0 else 27
        cv.line(23 if side_dx < 0 else 24, 31, sx_end, 36, cream[0])
        cv.line(23 if side_dx < 0 else 24, 32, sx_end + (1 if side_dx < 0 else -1), 35, cream[5])
    cv.hline(20, 27, 35, white[6])
    cv.hline(20, 27, 36, cream[4])
    cv.hline(19, 28, 37, cream[0])

    # Left Protruding Horn: Carved Bone Bridle Bit & Cheek Toggles with full dark contour (x=3..12, y=19..30)
    cv.vline(7, 19, 25, cha[4])
    cv.vline(8, 19, 25, dwood[0])
    cv.rect(4, 25, 11, 28, cream[0])
    cv.rect(4, 23, 6, 30, cream[0])
    cv.rect(9, 23, 11, 30, cream[0])
    cv.hline(5, 10, 26, white[6])
    cv.hline(5, 10, 27, cream[4])
    cv.vline(5, 24, 29, cream[5])
    cv.vline(10, 24, 29, cream[4])

    # Right Protruding Horn: Coiled Jungle Liana Vine Reins hanging in neat loops (x=37..44, y=17..31)
    cv.fill_ellipse(40.5, 24.5, 3.6, 5.5, lambda x, y, nx, ny: (
        foliage[0] if math.hypot(nx, ny) > 0.82 else (
            None if math.hypot(nx, ny) < 0.36 else (
                moss[4] if (nx < 0.0 and (x + y) % 2 == 0) else foliage[3]
            )
        )
    ))
    # Braided liana tie wrap over the right pole end + trailing vine tassel
    cv.rect(39, 17, 41, 20, moss[3])
    cv.px(40, 17, moss[5])
    cv.vline(41, 29, 32, foliage[2])
    cv.px(42, 32, moss[4])


def build_raptor_saddle_stand(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 48)
    _draw_wooden_sawhorse_frame(cv, pal)
    _draw_ochre_raptor_saddle_bit_and_reins(cv, pal)
    return cv.to_image()


# ===========================================================================
# 4. pr-f18-in-stalagmite-crystal-cluster.png (3x4 tiles = 48x64px, type: "prop")
#    Cavern Limestone Stalagmite Spire embedded with glowing turquoise &
#    warm amber mineral crystals on tiered dripstone flowstone.
# ===========================================================================


def _draw_flowstone_base_and_limestone_spire(cv: PixelCanvas, pal: PaletteBank) -> None:
    asph = pal.ramp("asphalt")
    stone = pal.ramp("stone")
    cream = pal.ramp("cream")
    kinari = pal.ramp("kinari")
    moss = pal.ramp("moss")
    teal = pal.ramp("teal")
    orange = pal.ramp("orange")

    # Grounded cavern contact shadow beneath tiered flowstone base
    cv.contact_shadow_ellipse(24.0, 56.8, 20.2, 5.4, asph[0], asph[1])

    # Stepped 3/4 Calcified Travertine / Flowstone Base Terraces (y=44..58)
    terraces = [
        (24.0, 54.5, 18.2, 5.2, 0),
        (23.5, 50.8, 15.0, 4.5, 1),
        (23.0, 47.2, 12.2, 3.8, 2),
    ]
    for cx, cy, rx, ry, tier in terraces:
        def _terrace_sh(x: int, y: int, nx: float, ny: float, t: int = tier) -> RGBA:
            d = math.hypot(nx, ny)
            if d > 0.87:
                return stone[0]
            # Damp cavern moss pockets on outer lower rimstone shelf
            if t == 0 and ny > 0.25 and -0.55 < nx < -0.15:
                return moss[3] if (x + y) % 2 == 0 else moss[1]
            # Subtle turquoise bounce on left terrace, warm amber bounce on right terrace
            if t >= 1 and nx < -0.35 and ny < 0.15:
                return teal[2] if d > 0.65 else kinari[4]
            if t >= 1 and nx > 0.35 and ny < 0.20:
                return orange[2] if d > 0.68 else cream[3]
            lit = -0.45 * nx - 0.65 * ny
            if lit > 0.28:
                return kinari[5] if t == 2 else cream[4]
            if lit > -0.08:
                return cream[3] if (x % 3 != 0) else kinari[3]
            if lit > -0.40:
                return stone[3]
            return stone[1]

        cv.fill_ellipse(cx, cy, rx, ry, _terrace_sh)

    # Secondary Left-Front Limestone Stalagmite Twin Cone (x=9..18, y=31..51)
    for y in range(31, 52):
        u = (y - 31) / 20.0
        hw = 1.0 + u * 4.0 + (0.6 if (y % 5 in (2, 3)) else 0.0)
        x0 = int(round(13.5 - hw))
        x1 = int(round(13.5 + hw))
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 31:
                cv.px(x, y, stone[0])
            elif x < 13:
                cv.px(x, y, kinari[4] if (y % 5 == 2) else cream[4])
            elif x == 13:
                cv.px(x, y, cream[3])
            else:
                cv.px(x, y, stone[2] if x < x1 - 1 else stone[1])

    # Tall Fluted Central Cavern Limestone Stalagmite Spire (x=14..33, y=5..50)
    # Built from curved 3/4 dripstone tiers + organic vertical travertine flutes!
    flute_cols = {19, 23, 27}
    for y in range(5, 51):
        u = (y - 5) / 45.0
        tier_bulge = 0.85 * math.sin((y % 8) / 8.0 * math.pi)
        hw = 1.2 + (u ** 0.88) * 8.6 + tier_bulge * (0.4 + 0.6 * u)
        cx = 23.2 - 0.5 * math.sin(u * math.pi)
        x0 = int(round(cx - hw))
        x1 = int(round(cx + hw))
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 5:
                cv.px(x, y, stone[0])
                continue
            nx = (x - cx) / max(1.0, hw)
            # Curved 3/4 dripstone ring shoulder (bows downward in front, never ruler-flat!)
            curved_y = y - int(round(1.8 * math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx)))))
            is_shoulder = (curved_y % 9 == 0) and y > 10
            if x in flute_cols and y > 14 and not is_shoulder:
                cv.px(x, y, cream[1] if nx < 0.0 else stone[1])
                continue
            if is_shoulder and abs(nx) < 0.76:
                cv.px(x, y, kinari[5] if nx < 0.0 else (cream[3] if nx < 0.45 else stone[3]))
                continue
            if nx < -0.40:
                cv.px(x, y, kinari[5] if y < 24 else kinari[4])
            elif nx < 0.08:
                cv.px(x, y, cream[4] if (x + y) % 4 != 0 else kinari[3])
            elif nx < 0.48:
                cv.px(x, y, cream[2] if y % 3 != 0 else stone[3])
            else:
                cv.px(x, y, stone[2] if nx < 0.78 else stone[1])

    # Rounded glistening wet dripstone apex cap (x=22..24, y=5..8)
    cv.px(23, 6, kinari[5])
    cv.px(22, 7, kinari[5])


def _draw_crystal_prism(
    cv: PixelCanvas,
    base_x: float,
    base_y: float,
    tip_x: float,
    tip_y: float,
    half_w: float,
    contour: RGBA,
    lit_face: RGBA,
    mid_face: RGBA,
    dark_face: RGBA,
    spec_edge: RGBA,
) -> None:
    """Draws a crisp hexagonal 3/4 mineral crystal prism with two longitudinal facets + apex."""
    dx = tip_x - base_x
    dy = tip_y - base_y
    length = max(1.0, math.hypot(dx, dy))
    px_n = -dy / length
    py_n = dx / length
    sh_x = base_x + dx * 0.76
    sh_y = base_y + dy * 0.76

    p_bl = (base_x - px_n * half_w, base_y - py_n * half_w)
    p_br = (base_x + px_n * half_w, base_y + py_n * half_w)
    p_sl = (sh_x - px_n * (half_w * 0.86), sh_y - py_n * (half_w * 0.86))
    p_sr = (sh_x + px_n * (half_w * 0.86), sh_y + py_n * (half_w * 0.86))
    p_tip = (tip_x, tip_y)

    # Left/upper sunlit facet vs right/lower refracted facet
    left_poly = [p_bl, p_sl, p_tip, (base_x, base_y)]
    right_poly = [(base_x, base_y), p_tip, p_sr, p_br]
    cv.fill_polygon(left_poly, lambda x, y: lit_face if (x + y) % 5 != 0 else mid_face)
    cv.fill_polygon(right_poly, lambda x, y: mid_face if (x + y) % 4 == 0 else dark_face)
    cv.stroke_polygon([p_bl, p_sl, p_tip, p_sr, p_br], contour)
    # Crisp central crystal ridge specular highlight
    cv.line(
        int(round(base_x + dx * 0.18)),
        int(round(base_y + dy * 0.18)),
        int(round(tip_x - dx * 0.12)),
        int(round(tip_y - dy * 0.12)),
        spec_edge,
    )


def _draw_turquoise_and_amber_crystals(cv: PixelCanvas, pal: PaletteBank) -> None:
    teal = pal.ramp("teal")
    foliage = pal.ramp("foliage")
    glass = pal.ramp("glass")
    white = pal.ramp("white")
    orange = pal.ramp("orange")
    rtile = pal.ramp("rooftile")
    yellow = pal.ramp("yellow")

    # 1. Glowing Turquoise Mineral Crystal Cluster jutting UP-LEFT from spire flank (x=5..21, y=15..38)
    turquoise_shards = [
        # (base_x, base_y, tip_x, tip_y, half_w)
        (18.0, 29.0, 7.0, 17.0, 3.1),
        (19.0, 34.0, 5.0, 26.0, 2.5),
        (20.0, 24.0, 13.0, 12.0, 2.3),
        (26.0, 19.0, 33.0, 10.0, 2.1),
    ]
    for bx, by, tx, ty, hw in turquoise_shards:
        _draw_crystal_prism(
            cv,
            bx,
            by,
            tx,
            ty,
            hw,
            contour=teal[0],
            lit_face=teal[5],
            mid_face=foliage[5],
            dark_face=teal[2],
            spec_edge=white[6],
        )

    # Turquoise socket glow & druzy micro-crystals around emergence pocket
    for gx, gy in [(18, 28), (19, 30), (17, 33), (20, 25), (26, 19)]:
        cv.px(gx, gy, glass[6])
        cv.px(gx + 1, gy + 1, teal[4])

    # 2. Warm Glowing Amber Mineral Crystal Cluster jutting UP-RIGHT on lower-right spire (x=25..43, y=24..51)
    amber_shards = [
        (28.0, 39.0, 41.0, 26.0, 3.2),
        (29.0, 44.0, 43.0, 36.0, 2.6),
        (26.0, 34.0, 34.0, 22.0, 2.3),
        (19.0, 48.0, 11.0, 41.0, 2.2),
    ]
    for bx, by, tx, ty, hw in amber_shards:
        _draw_crystal_prism(
            cv,
            bx,
            by,
            tx,
            ty,
            hw,
            contour=orange[0],
            lit_face=rtile[6],
            mid_face=orange[4],
            dark_face=orange[2],
            spec_edge=white[6],
        )

    # Warm amber druzy sparkle nuggets at base sockets (x=24..32, y=42..52)
    for ax, ay in [(27, 40), (28, 43), (30, 46), (25, 48), (26, 49)]:
        cv.px(ax, ay, yellow[5])
        cv.px(ax + 1, ay, orange[5])
        cv.px(ax, ay + 1, orange[2])

    # Small twin turquoise druzy buds on front-center flowstone step (x=21..25, y=50..55)
    cv.fill_polygon([(21, 54), (20, 50), (22, 49), (23, 54)], lambda _x, y: teal[5] if y <= 51 else teal[3])
    cv.stroke_polygon([(21, 54), (20, 50), (22, 49), (23, 54)], teal[0])
    cv.px(21, 50, white[6])


def build_stalagmite_crystal_cluster(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 64)
    _draw_flowstone_base_and_limestone_spire(cv, pal)
    _draw_turquoise_and_amber_crystals(cv, pal)
    return cv.to_image()


# ===========================================================================
# 5. pr-f18-in-fermenting-berry-vats.png (4x3 tiles = 64x48px, type: "furniture")
#    Pair of Large Red-Ochre Clay Brewing Vats sealed with palm leaves,
#    wooden mash paddle & polished drinking horn rack.
# ===========================================================================


def _draw_red_ochre_clay_vat(
    cv: PixelCanvas,
    pal: PaletteBank,
    cx: float,
    top_y: int,
    bot_y: int,
    max_rx: float,
) -> None:
    """Sculpted 3/4 bulbous red-ochre terracotta brewing amphora-vat on braided straw ring."""
    aka = pal.ramp("aka")
    red = pal.ramp("red")
    brick = pal.ramp("brick")
    cream = pal.ramp("cream")
    straw = pal.ramp("straw")
    cha = pal.ramp("cha")

    # Braided straw seating ring cushioning the heavy clay belly on floor
    cv.fill_ellipse(cx, float(bot_y - 1), max_rx * 0.84, 3.4, lambda x, y, nx, ny: (
        cha[0] if math.hypot(nx, ny) > 0.85 else (
            straw[5] if (nx < 0.15 and (x + y) % 2 == 0) else straw[3]
        )
    ))

    height = max(1, bot_y - top_y)
    band_y = top_y + int(height * 0.42)
    for y in range(top_y, bot_y + 1):
        v = (y - top_y) / float(height)
        # Classic swollen amphora/brewing-vat profile: collared neck -> wide shoulder -> tapered base
        profile = 0.74 + 0.26 * math.sin(min(1.0, v * 1.12) * math.pi)
        rx = max_rx * profile
        x0 = int(round(cx - rx))
        x1 = int(round(cx + rx))
        for x in range(x0, x1 + 1):
            nx = (x - cx) / max(1.0, rx)
            # Curved 3/4 bottom contour
            if v > 0.84 and (nx * nx + ((v - 0.84) / 0.16) ** 2) > 1.04:
                continue
            if x in (x0, x1) or y == bot_y:
                cv.px(x, y, aka[0])
                continue
            # Painted prehistoric white-and-crimson geometric wave band around shoulder
            if band_y <= y <= band_y + 3:
                if y in (band_y, band_y + 3):
                    cv.px(x, y, red[1] if nx > 0.2 else red[2])
                else:
                    zig = ((x + y) % 4 == 0)
                    cv.px(x, y, cream[5] if zig and nx < 0.45 else (aka[5] if nx < 0.0 else aka[2]))
                continue
            # Cylindrical 3/4 terracotta shading with top-left warm ochre sheen
            lit = -0.55 * nx - 0.28 * (v - 0.45)
            if lit > 0.36:
                cv.px(x, y, aka[6] if (x + y) % 5 != 0 else aka[5])
            elif lit > 0.08:
                cv.px(x, y, aka[5])
            elif lit > -0.20:
                cv.px(x, y, aka[4] if (y % 3 != 0) else brick[4])
            elif lit > -0.48:
                cv.px(x, y, aka[2])
            else:
                cv.px(x, y, aka[1])

    # Wrap front half of braided straw cushion collar snugly around bottom of vat!
    cv.fill_ellipse(cx, float(bot_y - 1), max_rx * 0.82, 2.8, lambda x, y, nx, ny: (
        None if ny < 0.05 else (
            cha[0] if math.hypot(nx, ny) > 0.84 else (
                straw[5] if (nx < 0.15 and (x + y) % 2 == 0) else straw[3]
            )
        )
    ))


def _draw_palm_seal_mash_paddle_and_horn_rack(cv: PixelCanvas, pal: PaletteBank) -> None:
    asph = pal.ramp("asphalt")
    foliage = pal.ramp("foliage")
    green = pal.ramp("green")
    straw = pal.ramp("straw")
    cream = pal.ramp("cream")
    white = pal.ramp("white")
    maple = pal.ramp("maple")
    pink = pal.ramp("pink")
    aka = pal.ramp("aka")
    red = pal.ramp("red")
    cedar = pal.ramp("cedar")
    cha = pal.ramp("cha")
    wood = pal.ramp("wood")
    dwood = pal.ramp("darkwood")
    kuro = pal.ramp("kuro")

    # Grounded shadows under Vat 1 (left-rear), Vat 2 (center-front), and Horn Rack (right)
    cv.contact_shadow_ellipse(16.5, 40.5, 13.0, 4.5, asph[0], asph[1])
    cv.contact_shadow_ellipse(35.0, 43.2, 13.2, 4.4, asph[0], asph[1])
    cv.contact_shadow_ellipse(53.5, 41.5, 8.2, 3.8, asph[0], asph[1])

    # 1. Rear-Left Vat 1 (x=5..28, y=10..40) — Sealed tightly with overlapping Broadband Palm Leaves
    _draw_red_ochre_clay_vat(cv, pal, cx=16.5, top_y=11, bot_y=40, max_rx=11.2)

    # Lush emerald palm-frond cap folded over Vat 1 mouth + drooping leaf tips (x=4..29, y=6..19)
    cv.fill_ellipse(16.5, 11.5, 10.6, 4.6, lambda x, y, nx, ny: (
        foliage[0] if math.hypot(nx, ny) > 0.88 else (
            green[5] if (nx + ny < -0.30) else (
                foliage[5] if ((x - y) % 3 == 0 and nx < 0.3) else (foliage[4] if nx < 0.25 else foliage[2])
            )
        )
    ))
    # Drooping scalloped palm-leaf skirt lobes around neck + twisted hemp rope collar (y=13..18)
    for lx in (6, 10, 14, 18, 22, 25):
        lobe = [(lx - 1, 13), (lx + 2, 13), (lx + 1, 18), (lx - 1, 17)]
        cv.fill_polygon(lobe, lambda x, _y: foliage[4] if x < 18 else foliage[2])
        cv.stroke_polygon(lobe, foliage[0])
    cv.hline(7, 26, 14, straw[5])
    cv.hline(7, 26, 15, straw[3])
    cv.px(16, 15, cream[5])
    # Clay fermentation airlock plug atop palm seal with tiny pink berry foam bead
    cv.rect(15, 7, 17, 10, aka[4])
    cv.px(16, 6, pink[4])
    cv.px(17, 7, aka[0])

    # 2. Center-Front Vat 2 (x=24..46, y=15..43) — Open active bubbling crimson berry mash!
    _draw_red_ochre_clay_vat(cv, pal, cx=35.0, top_y=16, bot_y=43, max_rx=11.0)

    # Thick rolled terracotta rim + folded-back palm leaf on rear lip + purple berry must
    cv.fill_ellipse(35.0, 16.5, 9.6, 4.4, lambda _x, _y, nx, ny: (
        aka[0] if math.hypot(nx, ny) > 0.88 else (aka[5] if ny < 0.0 else aka[3])
    ))
    # Folded-back green palm leaf resting on upper-left rim of Vat 2 (x=25..34, y=11..16)
    leaf_back = [(25, 15), (27, 11), (33, 12), (34, 15)]
    cv.fill_polygon(leaf_back, lambda x, _y: green[4] if x < 30 else foliage[3])
    cv.stroke_polygon(leaf_back, foliage[0])

    # Bubbling Deep-Crimson Fermenting Berry Mash inside Vat 2 (cx=35.0, cy=16.8, rx=7.8, ry=3.1)
    def _berry_mash(x: int, y: int, nx: float, ny: float) -> RGBA:
        if math.hypot(nx, ny) > 0.90:
            return maple[0]
        # Frothy pink & cream fermentation bubbles rings
        if (x in (31, 36, 39) and y == 16) or (x in (33, 37) and y == 18):
            return pink[5] if x % 2 == 0 else cream[5]
        if (x + y) % 3 == 0:
            return pink[3]
        return maple[3] if nx < 0.1 else maple[1]

    cv.fill_ellipse(35.0, 16.8, 7.8, 3.1, _berry_mash)

    # 3. Long Carved Wooden Mash Paddle emerging from Vat 2 & leaning right (x=36..48, y=3..18)
    # Submerged berry-stained paddle throat entering the mash at (37, 17) up to T-grip handle at (46, 4)
    cv.line(37, 17, 46, 4, cedar[5])
    cv.line(38, 17, 47, 4, cha[4])
    cv.line(39, 17, 47, 5, dwood[0])
    # Cross T-handle at top of mash oar
    cv.line(44, 3, 48, 6, cedar[6])
    cv.line(44, 4, 48, 7, dwood[0])
    # Berry-stained mash collar where paddle meets foam
    cv.hline(36, 39, 17, pink[4])
    cv.px(37, 16, maple[4])

    # 4. Carved Timber Drinking Horn Rack with 3 Continuous Curved Aurochs Horns (x=47..62, y=16..42)
    cv.rect(48, 38, 61, 40, wood[2])
    cv.hline(48, 61, 38, cedar[4])
    cv.hline(48, 61, 40, dwood[0])
    for px_post in (48, 60):
        cv.vline(px_post, 21, 39, cha[4])
        cv.vline(px_post + 1, 21, 39, dwood[0])

    # Slotted back rail behind horns
    cv.rect(47, 23, 61, 25, cha[2])
    cv.hline(47, 61, 23, cedar[4])
    cv.hline(47, 61, 25, dwood[0])

    # Three Smoothly Sampled Curved Ivory Drinking Horns sweeping down & curving right at tips
    for h_idx, hx in enumerate((50.5, 54.5, 58.5)):
        horn_pts = [
            (
                hx + 2.2 * ((s / 16.0) ** 1.8),
                18.5 + s * 0.92,
                1.55 - 0.65 * (s / 16.0),
            )
            for s in range(17)
        ]
        cv.draw_ivory_curve(horn_pts, cream, white, aka, band_idx=(1, 2))
        tip_x = int(round(hx + 2.2))
        cv.px(tip_x, 33, kuro[2])
        cv.px(tip_x + 1, 34, kuro[0])
        # Open hollow horn mouth filled with dark berry wine
        mx = int(round(hx))
        cv.hline(mx - 1, mx + 1, 18, maple[2] if h_idx != 1 else aka[3])
        cv.px(mx, 17, cream[0])

    # Front retaining bar of rack crossing in front of the 3 horns (y=24..25)
    cv.hline(47, 61, 24, cedar[5])
    cv.hline(47, 61, 25, dwood[0])

    # Small leaf dish of fresh wild red/purple berries at foot of vat & rack (x=45..52, y=39..44)
    cv.fill_ellipse(48.5, 42.0, 3.6, 2.0, lambda _x, _y, nx, ny: (
        foliage[0] if math.hypot(nx, ny) > 0.82 else foliage[3]
    ))
    for bx, by, bcol in [(47, 41, red[4]), (49, 41, maple[4]), (48, 42, red[5]), (50, 42, pink[4])]:
        cv.px(bx, by, bcol)


def build_fermenting_berry_vats(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_palm_seal_mash_paddle_and_horn_rack(cv, pal)
    return cv.to_image()


# ===========================================================================
# 6. pr-f18-in-bone-flute-drum-mat.png (3x2 tiles = 48x32px, type: "furniture")
#    Woven Reed Ceremonial Musician Mat arranged with paired rawhide hand-drums,
#    carved vulture-bone flute & tortoise-shell rattle.
# ===========================================================================


def _draw_woven_reed_ceremonial_mat(cv: PixelCanvas, pal: PaletteBank) -> None:
    asph = pal.ramp("asphalt")
    straw = pal.ramp("straw")
    yellow = pal.ramp("yellow")
    aka = pal.ramp("aka")
    cha = pal.ramp("cha")
    wood = pal.ramp("wood")
    cream = pal.ramp("cream")

    # Crisp grounded 1-2px mat drop shadow on cavern/hut floor (x=4..45, y=8..30)
    cv.rect(5, 28, 44, 29, asph[0])
    cv.rect(43, 9, 45, 28, asph[1])

    # Knotted reed fringes protruding from left & right short ends of the mat
    for fy in range(9, 27, 2):
        cv.hline(2, 4, fy, straw[4] if (fy % 4 == 1) else straw[5])
        cv.px(2, fy + 1, cha[0])
        cv.hline(43, 45, fy, straw[3] if (fy % 4 == 1) else straw[4])
        cv.px(45, fy + 1, cha[0])

    # Main 3/4 Rectangular Woven Rush Ceremonial Mat (x=4..43, y=7..28)
    for y in range(7, 29):
        for x in range(4, 44):
            # Outer material-colored dark reed contour (zero rectangular black box; notched corners)
            if (x in (4, 43) and y in (7, 28)):
                continue
            if x in (4, 43) or y in (7, 28):
                cv.px(x, y, cha[0])
                continue
            # Ceremonial red-ochre & dark-bark woven frame border (2px inset band)
            if y in (8, 27) or x in (5, 6, 41, 42):
                if (x + y) % 4 == 0:
                    cv.px(x, y, cream[4])
                else:
                    cv.px(x, y, aka[4] if (x + y) < 42 else aka[2])
                continue
            if y in (9, 26) or x in (7, 40):
                cv.px(x, y, wood[2] if y == 9 else straw[2])
                continue
            # Subtle low-contrast 2x2 herringbone reed plait inside mat so instruments pop!
            cell = ((x // 2) + (y % 3)) % 3
            if cell == 0:
                cv.px(x, y, straw[4])
            elif cell == 1:
                cv.px(x, y, yellow[3])
            else:
                cv.px(x, y, straw[3])


def _draw_hand_drums_bone_flute_and_rattle(cv: PixelCanvas, pal: PaletteBank) -> None:
    aka = pal.ramp("aka")
    red = pal.ramp("red")
    cha = pal.ramp("cha")
    wood = pal.ramp("wood")
    dwood = pal.ramp("darkwood")
    straw = pal.ramp("straw")
    cream = pal.ramp("cream")
    white = pal.ramp("white")
    yellow = pal.ramp("yellow")
    fwood = pal.ramp("floorwood")
    moss = pal.ramp("moss")
    teal = pal.ramp("teal")
    foliage = pal.ramp("foliage")

    # Contact shadows cast by the three instruments directly onto the woven reed mat
    cv.fill_ellipse(13.5, 16.2, 6.2, 3.0, lambda _x, _y, _nx, _ny: straw[1])
    cv.fill_ellipse(22.5, 16.8, 4.5, 2.4, lambda _x, _y, _nx, _ny: straw[1])
    cv.fill_ellipse(35.0, 17.5, 5.8, 3.6, lambda _x, _y, _nx, _ny: straw[1])

    # 1A. Larger Carved Redwood Goblet Hand-Drum (upper-left, x=7..18, y=3..17)
    for y in range(7, 17):
        taper = 1 if y >= 13 else 0
        x0, x1 = 8 + taper, 17 - taper
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 16:
                cv.px(x, y, wood[0])
            elif y in (9, 10) and (x + y) % 2 == 0:
                cv.px(x, y, straw[5])
            elif x < 13:
                cv.px(x, y, aka[4] if y < 13 else cha[4])
            else:
                cv.px(x, y, aka[2] if y < 13 else wood[2])

    # Taut Rawhide Drumhead on Main Hand-Drum with red-ochre sun motif (cx=12.5, cy=6.8, rx=5.6, ry=3.0)
    cv.fill_ellipse(12.5, 6.8, 5.6, 3.0, lambda _x, _y, nx, ny: (
        cha[0] if math.hypot(nx, ny) > 0.84 else (
            red[3] if math.hypot(nx, ny) < 0.30 else (
                aka[4] if 0.50 <= math.hypot(nx, ny) <= 0.66 else (cream[6] if nx + ny < 0.0 else cream[4])
            )
        )
    ))

    # 1B. Companion Smaller Tanned-Hide Hand-Drum nestled beside it (x=18..26, y=7..17)
    for y in range(10, 17):
        for x in range(19, 26):
            if x in (19, 25) or y == 16:
                cv.px(x, y, dwood[0])
            elif y == 12 and x % 2 == 0:
                cv.px(x, y, cream[4])
            else:
                cv.px(x, y, cha[4] if x < 23 else cha[2])
    cv.fill_ellipse(22.0, 9.8, 4.0, 2.3, lambda _x, _y, nx, ny: (
        dwood[0] if math.hypot(nx, ny) > 0.82 else (
            aka[3] if math.hypot(nx, ny) < 0.32 else (yellow[5] if nx < 0.1 else straw[4])
        )
    ))

    # 2. Carved Hollow Vulture-Bone Flute lying diagonally across lower-left/center mat (x=8..27, y=19..25)
    # Separated cleanly from the tortoise rattle on the right so every silhouette pops at 1x!
    cv.line(9, 25, 26, 21, straw[0])
    cv.line(8, 22, 26, 18, cream[0])
    cv.line(8, 23, 26, 19, white[6])
    cv.line(8, 24, 26, 20, cream[4])
    cv.line(9, 25, 26, 21, cream[0])
    # Red-ochre sinew mouthpiece wrap on left end + dark bore opening on right end
    cv.rect(8, 22, 10, 24, aka[4])
    cv.px(7, 23, cream[5])
    cv.px(27, 19, dwood[0])
    # Four crisp dark finger-holes spaced evenly along top of the vulture-bone flute
    for hx, hy in [(13, 22), (16, 21), (19, 21), (22, 20)]:
        cv.px(hx, hy, dwood[0])
    # Tied turquoise-emerald bird-feather fetish dangling from flute wrap (x=10..14, y=24..26)
    cv.line(10, 24, 13, 26, teal[4])
    cv.px(12, 25, teal[5])
    cv.px(14, 26, foliage[3])

    # 3. Domed Hexagonal Tortoise-Shell Ceremonial Rattle on right side of mat (x=30..40, y=9..24)
    cv.line(34, 18, 30, 23, cream[5])
    cv.line(35, 18, 31, 23, cha[3])
    cv.line(35, 19, 31, 24, dwood[0])
    cv.px(29, 23, cream[0])
    cv.rect(33, 17, 35, 19, straw[5])
    cv.px(32, 18, red[4])
    cv.px(36, 19, yellow[5])

    # Sculpted 3/4 Tortoise Carapace Dome with hexagonal scute plate pattern (cx=35.2, cy=13.5, rx=5.2, ry=4.4)
    def _tortoise_shell(x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.86:
            return dwood[0]
        # Scalloped olive-ochre marginal rim plates
        if d > 0.70:
            return moss[3] if ((x + y) % 2 == 0 and nx < 0.2) else cha[2]
        # Hexagonal scute suture grid lines vs warm amber-tortoise dome centers
        scute_seam = ((x - 32) % 3 == 0) or ((y - 11) % 3 == 0)
        if scute_seam:
            return cha[1] if nx > 0.0 else cha[2]
        if nx + ny < -0.20:
            return fwood[5]
        if nx + ny < 0.25:
            return fwood[4]
        return fwood[2]

    cv.fill_ellipse(35.2, 13.5, 5.2, 4.4, _tortoise_shell)
    # Tiny bone finial tip protruding from top-right of rattle shaft
    cv.px(39, 9, white[6])
    cv.px(38, 10, cream[4])


def build_bone_flute_drum_mat(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 32)
    _draw_woven_reed_ceremonial_mat(cv, pal)
    _draw_hand_drums_bone_flute_and_rattle(cv, pal)
    return cv.to_image()


# ===========================================================================
# Staging, Mechanical Palette/Alpha Verification & CLI Entrypoint
# ===========================================================================

SPRITE_BUILDERS: list[tuple[str, tuple[int, int], Callable[[PaletteBank], Image.Image]]] = [
    ("pr-f18-in-meat-butcher-block.png", (64, 48), build_meat_butcher_block),
    ("pr-f18-in-tallow-stone-brazier.png", (32, 48), build_tallow_stone_brazier),
    ("pr-f18-in-raptor-saddle-stand.png", (48, 48), build_raptor_saddle_stand),
    ("pr-f18-in-stalagmite-crystal-cluster.png", (48, 64), build_stalagmite_crystal_cluster),
    ("pr-f18-in-fermenting-berry-vats.png", (64, 48), build_fermenting_berry_vats),
    ("pr-f18-in-bone-flute-drum-mat.png", (48, 32), build_bone_flute_drum_mat),
]


def generate_all(
    out_dir: Path,
    palette_path: Path = PALETTE_PATH,
    preview_4x_dir: Path | None = None,
) -> int:
    """Stage in tempfile.TemporaryDirectory, verify pv=0/av=0/#000000=0, then copy 1x PNGs."""
    pal = PaletteBank(palette_path)
    allowed_rgb = load_palette(palette_path)

    with tempfile.TemporaryDirectory(prefix="ogv2_f29_prehistoric_interiors_d_") as tmp:
        stage_dir = Path(tmp)
        failed = 0
        staged_files: list[Path] = []

        for filename, expected_size, builder in SPRITE_BUILDERS:
            img = builder(pal)
            if img.size != expected_size:
                raise ValueError(f"{filename}: expected {expected_size}, got {img.size}")
            stage_path = stage_dir / filename
            img.save(stage_path, format="PNG")

            rep = verify_sprite(stage_path, allowed_rgb, forbid_pure_black=True)
            status = "PASS" if rep.ok else "FAIL"
            if not rep.ok or rep.palette_violations != 0 or rep.alpha_violations != 0:
                failed += 1
            err_s = f" | {'; '.join(rep.errors)}" if rep.errors else ""
            print(
                f"[{status}] {filename:42s} {rep.width:3d}x{rep.height:<3d} "
                f"colors={rep.unique_colors:2d} dL={rep.oklab_dl_span:4.1f} adj={rep.adj_oklab_dl:4.2f} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"sha={rep.pixel_sha256[:12]}{err_s}"
            )
            staged_files.append(stage_path)

            if preview_4x_dir is not None:
                preview_4x_dir.mkdir(parents=True, exist_ok=True)
                up = img.resize((img.width * 4, img.height * 4), Image.Resampling.NEAREST)
                up.save(preview_4x_dir / filename, format="PNG")

        if failed:
            print(f"F29 Verification FAILED ({failed} sprites failed) — aborting copy!")
            return 1

        out_dir.mkdir(parents=True, exist_ok=True)
        for sp in staged_files:
            shutil.copy2(sp, out_dir / sp.name)

    print(f"F29 Summary: {len(SPRITE_BUILDERS)}/{len(SPRITE_BUILDERS)} PASS -> {out_dir}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate F29 Prehistoric Indoor Hunter, Tamer & Cavern Props D (6 PNGs)"
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help="Target output directory for verified 1x PNGs",
    )
    parser.add_argument(
        "--palette",
        type=Path,
        default=PALETTE_PATH,
        help="Locked JSON palette path (prehistoric.json)",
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
