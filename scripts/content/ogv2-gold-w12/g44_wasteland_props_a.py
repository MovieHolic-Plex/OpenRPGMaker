#!/usr/bin/env python3
"""G44 — Gold Standard Wasteland Hazard, Camp, Turret, Salvage Stall, Mutant Eggs & Siren Mast.

Produces ONLY these 6 strict 3/4 top-down pixel-art sprites for `wasteland-ruins` (`ogv2-w12`):
  1. wl-w12-rad-hazard-drums.png     (3x2 = 48x32px)
     Cluster of 4 rusted 55-gallon yellow-and-black radioactive steel drums
     (3 upright showing crisp 3/4 elliptical bung-plug lids + 1 tipped on its side)
     marked with unmistakable trefoil radiation warning symbols, leaking a glowing
     neon-green toxic puddle onto a broken wooden shipping pallet.
  2. wl-w12-burn-barrel-camp.png     (3x2 = 48x32px)
     Survivor hobo campfire vignette: perforated rusted oil-drum brazier glowing
     through punched air-vent holes and roaring with orange-gold flames & sparks,
     flanked by a cinderblock-and-plank makeshift bench (tin mug + ration can)
     and a stacked rubber scrap tire seat.
  3. wl-w12-sandbag-mg-nest.png      (4x2 = 64x32px)
     Curved 3/4 crescent fortification of staggered woven burlap sandbags with
     tied sack seams & sunlit top faces, heavy tripod-mounted belt-fed steel
     machine gun (brass ammo belt & olive ammo box) aiming south over the parapet,
     fronted by coiled concertina razor barbed wire on rusty iron X-pickets.
  4. wl-w12-salvage-market-stall.png (4x3 = 64x48px)
     Bustling wasteland barter stall: 3/4 slanted patchwork tarp-and-corrugated-tin
     canopy on rusted pipe poles with hanging warm work bulb; scrap-plank 3/4 counter
     displaying an olive gas mask, canned rations, glowing blue energy cells, brass
     gears/wrench, jerrycan, and leaning salvage tire + trade sign.
  5. wl-w12-mutant-egg-cluster.png   (3x3 = 48x48px)
     Bio-horror nest of creeping fleshy purple-crimson biomass tendrils & mucus
     webbing cradling 6 translucent pulsating bioluminescent cyan-emerald mutant
     eggs (inner embryo/core glow, 1 ruptured open oozing luminous slime).
  6. wl-w12-siren-radio-mast.png     (2x5 = 32x80px)
     Tall bolted 3/4 steel lattice radio & air-raid siren tower on a cast-concrete
     pad with olive junction cabinet: climbing rungs, mid-mast dual flared grey-and-red
     civil-defense horn loudspeakers, flashing red warning beacon, and cross-dipole
     shortwave whip antenna.

Strict Art Rules Enforced:
  - Locked palette ONLY (`harness/object-gen-v2/palettes/wasteland-ruins.json`), pv=0, av=0, #000000=0.
  - Material-colored [0] soft contours (`steel[0]`, `terracotta[0]`, `yellow[0]`,
    `tan[0]`, `purple[0]`, `foliage[0]`, `wood[0]`, `concrete[0]` — NEVER uniform black outlines).
  - Unmistakable 3/4 top-down geometry (30-40% visible horizontal top surfaces).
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "wasteland-ruins.json"
DEFAULT_STAGE_DIR = REPO_ROOT / "tiledata" / "wasteland-ruins" / "ogv2-w12" / "_stage_g44"

if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


# ===========================================================================
# Locked Palette Bank & Integer-Grid 3/4 Pixel Canvas
# ===========================================================================


class PaletteBank:
    """Exact RGBA ramp lookup strictly locked to wasteland-ruins.json."""

    def __init__(self, json_path: Path) -> None:
        raw = json.loads(json_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        for name, hex_list in raw["ramps"].items():
            self.ramps[name] = [self._hex_to_rgba(h) for h in hex_list]

        # Semantic wasteland aliases mapped 100% onto exact wasteland-ruins.json colors:
        self.ramps["terracotta"] = list(self.ramps["brick"])
        self.ramps["tan"] = list(self.ramps["straw"])
        self.ramps["brass"] = list(self.ramps["yellow"])
        self.ramps["purple"] = [
            self.ramps["ink"][0],
            self.ramps["ink"][1],
            self.ramps["pink"][0],
            self.ramps["pink"][1],
            self.ramps["pink"][2],
            self.ramps["pink"][3],
            self.ramps["pink"][4],
        ]

    @staticmethod
    def _hex_to_rgba(h: str) -> RGBA:
        s = h.strip().lstrip("#")
        return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def ramp(self, name: str) -> list[RGBA]:
        return self.ramps[name]


class PixelCanvas:
    """Crisp binary-alpha integer pixel canvas with 3/4 shape & shading helpers."""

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

    def erase(self, x: int, y: int) -> None:
        if self.in_bounds(x, y):
            self.buf[y * self.w + x] = CLEAR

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

    def fill_rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        color: RGBA,
        *,
        only_empty: bool = False,
    ) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, color, only_empty=only_empty)

    def stroke_rect(self, x0: int, y0: int, x1: int, y1: int, color: RGBA) -> None:
        self.hline(x0, x1, y0, color)
        self.hline(x0, x1, y1, color)
        self.vline(x0, y0, y1, color)
        self.vline(x1, y0, y1, color)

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

    def fill_ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        color: RGBA,
        *,
        only_empty: bool = False,
    ) -> None:
        x_min = int(math.floor(cx - rx - 1))
        x_max = int(math.ceil(cx + rx + 1))
        y_min = int(math.floor(cy - ry - 1))
        y_max = int(math.ceil(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / max(0.35, rx)
                ny = (y - cy) / max(0.35, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, color, only_empty=only_empty)

    def stroke_ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        color: RGBA,
        *,
        thickness: float = 0.28,
    ) -> None:
        x_min = int(math.floor(cx - rx - 1))
        x_max = int(math.ceil(cx + rx + 1))
        y_min = int(math.floor(cy - ry - 1))
        y_max = int(math.ceil(cy + ry + 1))
        inner = max(0.0, 1.0 - thickness)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / max(0.35, rx)
                ny = (y - cy) / max(0.35, ry)
                d = math.sqrt(nx * nx + ny * ny)
                if inner <= d <= 1.05:
                    self.px(x, y, color)

    def fill_poly(self, pts: list[tuple[float, float]], color: RGBA, *, only_empty: bool = False) -> None:
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            py = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= py < y1) or (y1 <= py < y0):
                    t = (py - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[k] - 0.5))
                xb = int(math.floor(xs[k + 1] + 0.5))
                self.hline(xa, xb, y, color, only_empty=only_empty)

    def contact_shadow(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        pal: PaletteBank,
    ) -> None:
        """Grounded 2-step soft contact shadow (pavement[1] penumbra + asphalt[0] core)."""
        self.fill_ellipse(cx + 0.5, cy + 0.4, rx + 1.1, ry + 0.7, pal.c("pavement", 1), only_empty=True)
        self.fill_ellipse(cx, cy, rx, ry, pal.c("asphalt", 0), only_empty=True)

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h))
        img.putdata(self.buf)
        return img


def hash2d(x: int, y: int, seed: int = 1337) -> int:
    """Deterministic integer pixel hash for crisp hand-controlled rust & burlap grain."""
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFF


# ===========================================================================
# 1. wl-w12-rad-hazard-drums.png (3x2 = 48x32px — 방사능 폐기물 드럼통 더미)
# ===========================================================================


def _draw_upright_rad_drum(
    cv: PixelCanvas,
    pal: PaletteBank,
    x0: int,
    y_top: int,
    width: int,
    body_h: int,
    *,
    draw_trefoil: bool,
    slime_drip: bool,
    rust_seed: int,
) -> None:
    """Sculpt a 55-gallon 3/4 steel hazmat drum with ~36% recessed elliptical bung-plug lid."""
    x1 = x0 + width - 1
    cx = (x0 + x1) / 2.0
    lid_ry = 2.9
    lid_cy = y_top + 3.0
    y_bot = y_top + body_h - 1

    yel = pal.ramp("yellow")
    org = pal.ramp("orange")
    ter = pal.ramp("terracotta")
    kur = pal.ramp("kuro")
    stl = pal.ramp("steel")
    fol = pal.ramp("foliage")
    tel = pal.ramp("teal")

    # Cylindrical body with vertical sunlit-left -> core-gold -> warm-rust-right shading
    for y in range(int(lid_cy), y_bot + 1):
        curve_drop = 0
        if y == y_bot:
            curve_drop = 2
        elif y == y_bot - 1:
            curve_drop = 1

        xa = x0 + curve_drop
        xb = x1 - curve_drop
        for x in range(xa, xb + 1):
            rel = (x - x0) / max(1.0, float(width - 1))
            hval = hash2d(x, y, rust_seed)

            # Soft material-colored side & bottom contour
            if x == xa or x == xb or y == y_bot:
                contour = ter[0] if rel > 0.58 else yel[0]
                cv.px(x, y, contour)
                continue
            if y == y_bot - 1 and (x == xa + 1 or x == xb - 1):
                cv.px(x, y, ter[0] if rel > 0.55 else yel[0])
                continue

            # Black industrial hazard stripe band around upper-mid drum
            in_black_band = (y_top + 7) <= y <= (y_top + 9) and not draw_trefoil
            if in_black_band:
                if rel < 0.24:
                    col = kur[3]
                elif rel < 0.62:
                    col = kur[2]
                else:
                    col = kur[1]
                if hval > 210:
                    col = ter[2]
                cv.px(x, y, col)
                continue

            # Base yellow hazard enamel + directional shading + chipped rust patches
            if rel < 0.18:
                col = yel[3]
            elif rel < 0.38:
                col = yel[5] if (y - y_top) % 5 != 0 else yel[4]
            elif rel < 0.66:
                col = yel[3]
            elif rel < 0.84:
                col = org[3] if hval > 120 else yel[2]
            else:
                col = ter[3] if hval > 95 else yel[1]

            # Weathering & blistered rust streaks near chimes and right shadow
            if hval > 224 and rel > 0.30:
                col = ter[3] if rel < 0.7 else ter[2]
            elif hval < 22 and rel > 0.55:
                col = org[2]

            cv.px(x, y, col)

    # Rolled steel reinforcement ribs (chimes) wrapping the cylinder
    for rib_y in (y_top + 9, y_top + 14):
        if rib_y >= y_bot - 1:
            continue
        for x in range(x0 + 1, x1):
            rel = (x - x0) / max(1.0, float(width - 1))
            if rel < 0.42:
                cv.px(x, rib_y, yel[5])
                cv.px(x, rib_y + 1, yel[2])
            elif rel < 0.75:
                cv.px(x, rib_y, yel[4])
                cv.px(x, rib_y + 1, org[2])
            else:
                cv.px(x, rib_y, ter[4])
                cv.px(x, rib_y + 1, ter[1])

    # Unmistakable Trefoil Radiation Warning Sign on hero front drum
    if draw_trefoil:
        # Bright framed hazard placard band between the ribs
        by0 = y_top + 7
        by1 = y_top + 13
        for y in range(by0, by1 + 1):
            for x in range(x0 + 2, x1 - 1):
                rel = (x - x0) / max(1.0, float(width - 1))
                if y == by0 or y == by1:
                    cv.px(x, y, kur[1] if rel > 0.5 else kur[2])
                else:
                    cv.px(x, y, yel[5] if rel < 0.55 else yel[4])

        tcx = int(round(cx)) - 1
        tcy = by0 + 3
        # Crisp 3-blade radioactive trefoil (top-left, top-right, bottom blades + center dot)
        cv.px(tcx - 2, tcy - 2, kur[0])
        cv.px(tcx - 1, tcy - 2, kur[0])
        cv.px(tcx - 2, tcy - 1, kur[0])

        cv.px(tcx + 1, tcy - 2, kur[0])
        cv.px(tcx + 2, tcy - 2, kur[0])
        cv.px(tcx + 2, tcy - 1, kur[0])

        cv.px(tcx, tcy, org[4])  # hot center pip between blades
        cv.px(tcx - 1, tcy + 2, kur[0])
        cv.px(tcx, tcy + 1, kur[0])
        cv.px(tcx, tcy + 2, kur[0])
        cv.px(tcx + 1, tcy + 2, kur[0])

    # 3/4 Elliptical Recessed Top Lid (prominent ~6px tall horizontal plane)
    rx = (width - 1) / 2.0
    for y in range(y_top, int(lid_cy + lid_ry + 2)):
        for x in range(x0, x1 + 1):
            nx = (x - cx) / max(0.5, rx)
            ny = (y - lid_cy) / lid_ry
            d2 = nx * nx + ny * ny
            if d2 > 1.08:
                continue
            if d2 >= 0.72:
                # Outer rolled chime rim + material contour
                if ny < -0.35:
                    cv.px(x, y, yel[0] if nx < 0.35 else ter[0])
                elif ny > 0.45:
                    cv.px(x, y, yel[5] if nx < 0.25 else yel[3])
                    if y + 1 <= y_bot:
                        cv.px(x, y + 1, ter[1] if nx > 0.3 else yel[1])
                else:
                    cv.px(x, y, yel[4] if nx < 0 else ter[3])
            else:
                # Sunken top lid pan with pooled rust & sunlit highlight
                if ny < -0.15:
                    cv.px(x, y, org[2] if nx > 0.1 else yel[2])
                elif nx < 0.15:
                    cv.px(x, y, yel[4])
                else:
                    cv.px(x, y, yel[3] if hash2d(x, y, rust_seed + 7) < 165 else ter[3])

    # Primary 2-inch Bung Hole + Secondary 3/4-inch Breather Plug on 3/4 Lid
    bx = int(round(cx)) - 2
    by = int(round(lid_cy))
    cv.px(bx, by, kur[0])
    cv.px(bx + 1, by, kur[1])
    cv.px(bx - 1, by, stl[4])
    cv.px(bx, by - 1, stl[5])

    px_plug = int(round(cx)) + 2
    cv.px(px_plug, by, stl[2])
    cv.px(px_plug, by - 1, stl[5])

    # Optional glowing toxic overflow streak down front-right chime
    if slime_drip:
        dx = int(round(cx)) + 2
        cv.px(dx, by + 1, fol[5])
        cv.px(dx, by + 2, fol[6])
        for sy in range(by + 3, y_bot - 1):
            cv.px(dx, sy, fol[5] if (sy % 2 == 0) else tel[4])
            if sy > by + 5:
                cv.px(dx + 1, sy, fol[3])
        cv.px(dx, by + 4, pal.c("white", 6))


def build_rad_hazard_drums(pal: PaletteBank) -> Image.Image:
    """1. wl-w12-rad-hazard-drums.png (48x32) — 4 Hazmat Drums on Broken Pallet + Neon Spill."""
    cv = PixelCanvas(48, 32)

    wood = pal.ramp("wood")
    ced = pal.ramp("cedar")
    stl = pal.ramp("steel")
    yel = pal.ramp("yellow")
    org = pal.ramp("orange")
    ter = pal.ramp("terracotta")
    kur = pal.ramp("kuro")
    fol = pal.ramp("foliage")
    grn = pal.ramp("green")
    tel = pal.ramp("teal")
    wht = pal.ramp("white")

    # 1. Grounded 2-tone contact shadow under pallet & spill
    cv.contact_shadow(18.5, 27.2, 16.5, 3.3, pal)
    cv.contact_shadow(34.5, 26.5, 11.2, 3.4, pal)

    # 2. Broken 3/4 Wooden Shipping Pallet (x=2..33, y=21..30)
    # Visible top deck slats (y=21..26) + front stringer blocks & forklift cavities (y=27..29)
    slat_rows = [(21, 22, 4, 30), (24, 25, 3, 32), (26, 27, 2, 28)]
    for sy0, sy1, sx0, sx1 in slat_rows:
        for y in range(sy0, sy1 + 1):
            for x in range(sx0, sx1 + 1):
                if x == sx0 or x == sx1:
                    cv.px(x, y, wood[0])
                elif y == sy0:
                    cv.px(x, y, ced[4] if (x + y) % 5 != 0 else ced[5])
                else:
                    cv.px(x, y, ced[3] if x < 20 else wood[3])
        # Splintered right plank shards crushed under the tipped barrel
        cv.px(sx1 + 1, sy0, ced[4])
        if sy0 == 24:
            cv.px(sx1 + 2, sy0 + 1, wood[2])
            cv.px(sx1 + 3, sy0 + 1, wood[0])

    # Pallet front face: 3 heavy runner blocks + 2 dark forklift slots + bottom rail
    cv.hline(2, 29, 28, wood[2])
    cv.hline(2, 29, 29, wood[0])
    for rx0 in (2, 14, 25):
        cv.fill_rect(rx0, 27, rx0 + 3, 28, wood[3])
        cv.px(rx0, 27, wood[0])
        cv.px(rx0 + 3, 28, wood[1])
        cv.px(rx0 + 1, 27, stl[3])  # nail head
    # Forklift slot shadows
    cv.fill_rect(6, 27, 13, 28, wood[0])
    cv.hline(7, 12, 27, wood[1])
    cv.fill_rect(18, 27, 24, 28, wood[0])
    cv.hline(19, 23, 27, wood[1])

    # 3. Back-right upright rusted hazmat drum (x=15..26, y=2..21)
    _draw_upright_rad_drum(
        cv, pal, x0=15, y_top=2, width=12, body_h=20,
        draw_trefoil=False, slime_drip=False, rust_seed=19,
    )

    # 4. Back-left upright rusted hazmat drum (x=3..14, y=5..25)
    _draw_upright_rad_drum(
        cv, pal, x0=3, y_top=5, width=12, body_h=21,
        draw_trefoil=False, slime_drip=False, rust_seed=47,
    )

    # 5. Tipped horizontal leaking 55-gallon drum on right side (x=23..43, y=12..25)
    tx0, tx1 = 23, 41
    ty0, ty1 = 13, 24
    for y in range(ty0, ty1 + 1):
        vrel = (y - ty0) / float(ty1 - ty0)
        # Round barrel profile top & bottom trim on far left end
        xa = tx0 + (1 if (y == ty0 or y == ty1) else 0)
        for x in range(xa, tx1 + 1):
            hval = hash2d(x, y, 91)
            in_band = 31 <= x <= 34
            if y == ty0:
                cv.px(x, y, yel[0] if not in_band else kur[0])
            elif y == ty1:
                cv.px(x, y, ter[0])
            elif x == xa:
                cv.px(x, y, yel[0])
            elif in_band:
                col = kur[3] if vrel < 0.35 else (kur[2] if vrel < 0.7 else kur[1])
                cv.px(x, y, col)
            else:
                # 35% sunlit cylindrical top surface -> mid gold -> rusted underside
                if vrel < 0.22:
                    col = yel[4]
                elif vrel < 0.42:
                    col = yel[5]
                elif vrel < 0.65:
                    col = yel[3] if hval < 185 else org[3]
                elif vrel < 0.85:
                    col = org[2] if hval < 160 else ter[3]
                else:
                    col = ter[2]
                cv.px(x, y, col)

    # Vertical rolled steel hoops on the tipped barrel
    for hoop_x in (28, 35):
        for y in range(ty0 + 1, ty1):
            vrel = (y - ty0) / float(ty1 - ty0)
            cv.px(hoop_x, y, yel[5] if vrel < 0.45 else (org[3] if vrel < 0.75 else ter[2]))
            cv.px(hoop_x + 1, y, org[2] if vrel < 0.55 else ter[1])

    # Small side trefoil stencil on tipped drum (x=25..27, y=16..18)
    cv.px(25, 16, kur[0])
    cv.px(27, 16, kur[0])
    cv.px(26, 17, org[4])
    cv.px(26, 18, kur[0])

    # 3/4 Elliptical Open/Ruptured Right Drum Head (cx=41, cy=18.5, rx=2.6, ry=5.5)
    for y in range(13, 25):
        for x in range(38, 45):
            nx = (x - 41.0) / 2.6
            ny = (y - 18.5) / 5.5
            d2 = nx * nx + ny * ny
            if d2 <= 1.06:
                if d2 >= 0.62:
                    cv.px(x, y, ter[0] if nx > 0.3 else stl[3])
                else:
                    # Dark recessed lid face + ruptured glowing bung mouth
                    cv.px(x, y, kur[1] if ny < 0.1 else kur[0])
    # Ruptured bung gushing luminous neon sludge out of the tipped drum head
    cv.fill_rect(40, 19, 42, 23, fol[5])
    cv.vline(41, 19, 24, fol[6])
    cv.px(41, 20, wht[6])

    # 6. Hero Front-Left Upright Drum with Crisp Trefoil & Bung Slime Drip (x=8..20, y=9..28)
    _draw_upright_rad_drum(
        cv, pal, x0=8, y_top=9, width=13, body_h=20,
        draw_trefoil=True, slime_drip=True, rust_seed=73,
    )

    # 7. Glowing Neon-Green Radioactive Puddle & Popping Gas Bubbles (x=19..46, y=23..30)
    # Multi-lobed spill silhouette
    puddle_lobes = [
        (26.0, 27.2, 7.2, 2.5),
        (35.0, 26.8, 8.8, 3.0),
        (41.5, 26.2, 4.6, 2.4),
        (31.0, 28.5, 6.2, 1.9),
    ]
    # Dark toxic outer edge (foliage[0] / green[1])
    for cx_p, cy_p, rx_p, ry_p in puddle_lobes:
        cv.fill_ellipse(cx_p, cy_p, rx_p + 0.9, ry_p + 0.7, fol[0])
    for cx_p, cy_p, rx_p, ry_p in puddle_lobes:
        cv.fill_ellipse(cx_p, cy_p, rx_p, ry_p, grn[2])
    # Mid-glow acid body
    for cx_p, cy_p, rx_p, ry_p in puddle_lobes:
        cv.fill_ellipse(cx_p, cy_p - 0.2, rx_p * 0.78, ry_p * 0.72, fol[5])
    # Luminous cyan-lime core veins
    cv.hline(24, 42, 26, fol[6])
    cv.hline(27, 40, 27, tel[5])
    cv.hline(32, 38, 25, fol[6])
    cv.px(41, 25, tel[5])

    # Toxic gas bubbles with crisp specular highlights
    bubbles = [(25, 27), (30, 26), (35, 28), (39, 26), (43, 26)]
    for bx, by in bubbles:
        cv.px(bx - 1, by, fol[6])
        cv.px(bx + 1, by, fol[6])
        cv.px(bx, by - 1, yel[5])
        cv.px(bx, by, wht[6])

    # Subtle green radioactive bounce light along adjacent pallet/drum underside
    cv.px(20, 26, fol[4])
    cv.px(21, 25, fol[4])
    cv.hline(28, 36, 23, fol[4])

    return cv.to_image()


# ===========================================================================
# 2. wl-w12-burn-barrel-camp.png (3x2 = 48x32px — 드럼통 화로 야영지)
# ===========================================================================


def _draw_scrap_tire(
    cv: PixelCanvas,
    pal: PaletteBank,
    cx: float,
    cy: float,
    rx: float,
    ry_top: float,
    sidewall_h: int,
    *,
    fire_side_right: bool = True,
) -> None:
    """Sculpt a 3/4 vulcanized rubber truck tire with lugged treads & recessed rim well."""
    kur = pal.ramp("kuro")
    stl = pal.ramp("steel")
    soil = pal.ramp("soil")
    org = pal.ramp("orange")

    # Sidewall body with rounded bottom and diagonal rubber tread lugs
    x0 = int(round(cx - rx))
    x1 = int(round(cx + rx))
    y_mid = int(round(cy))
    for dy in range(0, sidewall_h + 1):
        y = y_mid + dy
        for x in range(x0, x1 + 1):
            nx = (x - cx) / rx
            # Elliptical bottom curve
            rim_y = cy + dy + math.sqrt(max(0.0, 1.0 - nx * nx)) * (ry_top * 0.92)
            y_end = int(round(rim_y))
            for yy in range(y, y_end + 1):
                rel = (x - x0) / max(1.0, float(x1 - x0))
                if x == x0 or x == x1 or yy == y_end:
                    cv.px(x, yy, kur[0])
                else:
                    lug = (x + yy) % 3 == 0
                    if fire_side_right and rel > 0.78:
                        col = org[1] if lug else kur[3]
                    elif rel < 0.25:
                        col = kur[3] if lug else kur[2]
                    elif rel < 0.65:
                        col = kur[2] if lug else kur[1]
                    else:
                        col = kur[1]
                    cv.px(x, yy, col)

    # 3/4 Elliptical Top Tire Shoulder & Deep Hollow Center Well
    for y in range(int(cy - ry_top - 1), int(cy + ry_top + 2)):
        for x in range(x0, x1 + 1):
            nx = (x - cx) / rx
            ny = (y - cy) / ry_top
            d2 = nx * nx + ny * ny
            if d2 > 1.06:
                continue
            if d2 >= 0.78:
                if ny < -0.25:
                    cv.px(x, y, kur[0])
                elif fire_side_right and nx > 0.55:
                    cv.px(x, y, org[2])
                else:
                    cv.px(x, y, kur[4] if ny > 0.2 else kur[3])
            elif d2 >= 0.26:
                # Textured radial tread crown
                radial_rib = (int(round(nx * 6)) + int(round(ny * 4))) % 2 == 0
                if ny < 0 and nx < 0.2:
                    col = kur[5] if radial_rib else kur[4]
                elif fire_side_right and nx > 0.45:
                    col = soil[3] if radial_rib else kur[3]
                else:
                    col = kur[3] if radial_rib else kur[2]
                cv.px(x, y, col)
            else:
                # Deep recessed wheel-well cavity + steel bead lip
                if d2 >= 0.16 and ny > 0:
                    cv.px(x, y, stl[2])
                else:
                    cv.px(x, y, kur[0] if ny < 0.2 else kur[1])


def build_burn_barrel_camp(pal: PaletteBank) -> Image.Image:
    """2. wl-w12-burn-barrel-camp.png (48x32) — Survivor Burn-Barrel Brazier, Tire Seat & Bench."""
    cv = PixelCanvas(48, 32)

    kur = pal.ramp("kuro")
    stl = pal.ramp("steel")
    ter = pal.ramp("terracotta")
    roof = pal.ramp("rooftile")
    red = pal.ramp("red")
    org = pal.ramp("orange")
    yel = pal.ramp("yellow")
    wht = pal.ramp("white")
    cw = pal.ramp("coolwhite")
    blu = pal.ramp("blue")
    con = pal.ramp("concrete")
    stn = pal.ramp("stone")
    wood = pal.ramp("wood")
    ced = pal.ramp("cedar")
    dwood = pal.ramp("darkwood")

    # 1. Grounded contact shadows + ash/ember hearth ring around the brazier
    cv.contact_shadow(8.5, 27.6, 6.8, 2.4, pal)
    cv.contact_shadow(22.0, 28.0, 7.8, 2.7, pal)
    cv.contact_shadow(37.5, 27.6, 8.8, 2.4, pal)

    # Scattered grey ash & glowing fallen coals around the barrel base
    cv.fill_ellipse(22.0, 28.2, 6.8, 1.9, stn[1])
    for ax, ay, acol in [
        (15, 28, stn[2]), (17, 29, org[3]), (20, 29, red[3]),
        (24, 29, yel[4]), (27, 28, org[2]), (29, 29, stn[2]),
    ]:
        cv.px(ax, ay, acol)

    # 2. Left: Stacked Rubber Scrap Tire Seat (2 offset tires in 3/4)
    _draw_scrap_tire(cv, pal, cx=8.0, cy=22.5, rx=6.2, ry_top=2.7, sidewall_h=4, fire_side_right=True)
    _draw_scrap_tire(cv, pal, cx=9.0, cy=17.5, rx=6.0, ry_top=2.7, sidewall_h=3, fire_side_right=True)

    # 3. Right: Cinderblock-and-Plank Makeshift Survivor Bench (x=29..46, y=16..29)
    # Two 3/4 hollow concrete cinderblocks standing as sturdy legs
    for bx0 in (30, 40):
        bx1 = bx0 + 5
        # Cinderblock front & side shading
        for y in range(21, 29):
            for x in range(bx0, bx1 + 1):
                if x == bx0 or x == bx1 or y == 28:
                    cv.px(x, y, con[0])
                elif x == bx0 + 1:
                    # Warm firelight glow hitting the left face of each cinderblock
                    cv.px(x, y, stn[4] if bx0 == 30 else con[4])
                else:
                    cv.px(x, y, con[3] if y < 25 else con[2])
        # Twin hollow vertical cinderblock core cells visible on front face
        cv.fill_rect(bx0 + 1, 23, bx0 + 2, 26, kur[0])
        cv.px(bx0 + 2, 23, con[1])
        cv.fill_rect(bx0 + 4, 23, bx0 + 4, 26, kur[0])

    # Salvaged thick timber bench plank (x=29..46, top plane y=17..20, front edge y=21..22)
    for y in range(17, 23):
        for x in range(29, 47):
            if y == 17 and (x == 29 or x == 46):
                continue
            if x == 29 or x == 46 or y == 22:
                cv.px(x, y, wood[0])
            elif y == 17:
                cv.px(x, y, wood[1] if x > 34 else roof[2])
            elif 18 <= y <= 20:
                # 3/4 sunlit + fire-warmed horizontal plank top surface
                grain = hash2d(x, y, 53)
                if x < 34:
                    col = roof[5] if y == 18 else ced[5]
                elif x < 41:
                    col = ced[5] if (y == 18 and grain < 180) else ced[4]
                else:
                    col = ced[4] if grain < 150 else ced[3]
                if y == 19 and x in (35, 36, 42):
                    col = wood[3]  # woodgrain knot/split
                cv.px(x, y, col)
            else:
                # Front thickness face (y=21)
                cv.px(x, y, roof[3] if x < 34 else wood[2])

    # Bench Props: Enameled Blue/White Tin Camp Mug (x=32..35, y=13..18) + Steam
    cv.fill_rect(32, 14, 34, 18, blu[3])
    cv.vline(32, 14, 17, blu[5])
    cv.vline(34, 14, 18, blu[1])
    cv.hline(32, 34, 18, blu[0])
    cv.hline(32, 34, 13, cw[4])   # enameled rim
    cv.px(33, 14, dwood[1])       # hot dark coffee inside
    cv.px(35, 15, stl[2])         # mug D-handle
    cv.px(35, 16, stl[2])
    # Delicate rising coffee steam pixels
    cv.px(33, 11, cw[4])
    cv.px(34, 9, cw[3])

    # Opened Ration Tin Can on right end of bench (x=41..44, y=14..18)
    cv.fill_rect(41, 15, 43, 18, stl[3])
    cv.vline(41, 15, 17, stl[5])
    cv.hline(41, 43, 16, red[3])  # red paper ration band
    cv.px(41, 16, red[4])
    cv.hline(41, 43, 18, stl[0])
    cv.hline(41, 43, 14, stl[5])  # open tin rim
    cv.px(43, 13, stl[4])         # bent-back tin lid
    cv.px(44, 13, stl[2])

    # 4. Center: Perforated Rusted 55-Gallon Oil-Drum Brazier (x=16..28, y=11..28)
    # 3 firebricks propping up the bottom rim for air draft
    for fx in (16, 21, 26):
        cv.fill_rect(fx, 27, fx + 2, 28, stn[3])
        cv.px(fx, 28, stn[0])
        cv.px(fx + 2, 28, stn[1])
    # Orange under-glow beneath the raised drum
    cv.hline(19, 25, 27, org[3])
    cv.hline(20, 24, 28, red[3])

    # Cylindrical rusted & soot-blackened drum body (y=13..27)
    bx0, bx1 = 16, 28
    for y in range(13, 28):
        curve = 1 if y == 27 else 0
        for x in range(bx0 + curve, bx1 - curve + 1):
            rel = (x - bx0) / float(bx1 - bx0)
            hval = hash2d(x, y, 211)
            if x == bx0 + curve or x == bx1 - curve or y == 27:
                cv.px(x, y, ter[0] if rel < 0.7 else stl[0])
                continue
            # Top scorched soot collar transitioning into oxidized rust
            if y <= 15:
                col = stl[2] if rel < 0.35 else (kur[2] if rel < 0.7 else kur[1])
            elif rel < 0.25:
                col = ter[4] if hval < 170 else roof[4]
            elif rel < 0.62:
                col = ter[3] if hval < 155 else ter[2]
            elif rel < 0.85:
                col = ter[2] if hval < 165 else stl[1]
            else:
                col = ter[1]
            cv.px(x, y, col)

    # Two rolled steel barrel ribs (y=18 and y=23)
    for ry in (18, 23):
        for x in range(bx0 + 1, bx1):
            rel = (x - bx0) / float(bx1 - bx0)
            cv.px(x, ry, roof[4] if rel < 0.45 else (ter[3] if rel < 0.8 else stl[2]))
            cv.px(x, ry + 1, ter[1] if rel < 0.7 else stl[0])

    # Glowing Perforated Draft Air-Vent Holes (white/yellow hot core + fiery halo + soot brow)
    vent_coords = [
        (18, 16), (21, 17), (24, 16), (26, 17),
        (19, 20), (22, 21), (25, 20),
        (18, 25), (21, 25), (25, 25),
    ]
    for vx, vy in vent_coords:
        cv.px(vx, vy - 1, kur[1])       # smoke soot above hole
        cv.px(vx + 1, vy, red[3])       # glowing steel lip
        cv.px(vx - 1, vy, org[3])
        cv.px(vx, vy, yel[5] if vy < 24 else org[5])

    # 3/4 Elliptical Jagged Open Mouth of Burn Barrel (cx=22.0, cy=12.8, rx=6.0, ry=2.2)
    for y in range(10, 16):
        for x in range(16, 29):
            nx = (x - 22.0) / 6.0
            ny = (y - 12.8) / 2.2
            d2 = nx * nx + ny * ny
            if d2 <= 1.08:
                if d2 >= 0.68:
                    if ny > 0.2:
                        cv.px(x, y, stl[3] if abs(nx) < 0.5 else ter[2])
                        cv.px(x, y + 1, kur[1])
                    else:
                        cv.px(x, y, ter[0])
                else:
                    # Superheated glowing inner drum mouth
                    cv.px(x, y, yel[4] if ny > 0 else org[4])

    # Charred scrap lumber / pallet sticks jutting diagonally from inside the fire mouth
    cv.line(18, 13, 17, 10, dwood[1])
    cv.px(18, 12, org[4])
    cv.line(25, 13, 27, 10, dwood[1])
    cv.px(25, 12, org[4])

    # 5. Roaring Multi-Tongue Orange-Gold Flames & Rising Sparks (y=1..14, zero dark outlines!)
    # Outer crimson-red flame aura
    red_tongues = [
        (18, 9, 12), (19, 6, 13), (20, 4, 13), (21, 3, 13),
        (22, 2, 13), (23, 4, 13), (24, 5, 13), (25, 7, 12), (26, 10, 12),
    ]
    for fx, fy0, fy1 in red_tongues:
        cv.vline(fx, fy0, fy1, red[3] if fx in (18, 26) else red[4])

    # Mid bright orange flame tongues
    org_tongues = [
        (19, 8, 13), (20, 6, 13), (21, 4, 13),
        (22, 3, 13), (23, 5, 13), (24, 7, 13), (25, 9, 12),
    ]
    for fx, fy0, fy1 in org_tongues:
        cv.vline(fx, fy0, fy1, org[4])
        cv.px(fx, fy0, org[3])
        if fy0 + 2 <= fy1:
            cv.vline(fx, fy0 + 2, fy1, org[5])

    # Golden-yellow inner flame heart
    yel_tongues = [
        (20, 9, 13), (21, 6, 13), (22, 5, 13), (23, 7, 13), (24, 10, 13),
    ]
    for fx, fy0, fy1 in yel_tongues:
        cv.vline(fx, fy0, fy1, yel[4])
        if fy0 + 2 <= fy1:
            cv.vline(fx, fy0 + 2, fy1, yel[5])

    # Blinding white-hot combustion core inside the mouth
    cv.fill_rect(21, 10, 23, 13, wht[6])
    cv.px(20, 12, wht[6])
    cv.px(22, 9, wht[6])

    # Crisp detached upward sparks & embers
    cv.px(18, 4, org[4])
    cv.px(20, 1, yel[5])
    cv.px(24, 2, org[5])
    cv.px(26, 5, red[4])
    cv.px(16, 7, red[3])

    return cv.to_image()


# ===========================================================================
# 3. wl-w12-sandbag-mg-nest.png (4x2 = 64x32px — 모래주머니 기관총 진지)
# ===========================================================================


def _draw_sandbag(
    cv: PixelCanvas,
    pal: PaletteBank,
    x0: int,
    y0: int,
    w: int,
    h: int,
    *,
    exposed_top: bool = True,
    ear_side: str = "none",
    seed: int = 1,
) -> None:
    """Sculpt a woven burlap sandbag in 3/4 with sunlit top plane, rounded belly & tied seam."""
    tan = pal.ramp("tan")
    soil = pal.ramp("soil")
    crm = pal.ramp("cream")

    x1 = x0 + w - 1
    y1 = y0 + h - 1
    top_rows = 2 if exposed_top and h >= 4 else 1

    for y in range(y0, y1 + 1):
        inset = 1 if (y == y0 or y == y1) else 0
        for x in range(x0 + inset, x1 - inset + 1):
            hval = hash2d(x, y, seed)
            # Material-colored burlap contour (tan[0] / soil[0])
            if y == y1 or x == x0 + inset or x == x1 - inset:
                cv.px(x, y, tan[0] if y < y1 else soil[0])
                continue
            if y == y0:
                cv.px(x, y, tan[1] if exposed_top else soil[1])
                continue

            if exposed_top and (y - y0) <= top_rows:
                # Sunlit horizontal 3/4 top face (~45% of bag height)
                if y == y0 + 1:
                    col = crm[4] if hval < 165 else tan[4]
                else:
                    col = tan[4] if hval < 175 else tan[3]
                cv.px(x, y, col)
            else:
                # Rounded front vertical face with subtle burlap cross-weave
                cv.px(x, y, tan[2] if hval < 150 else soil[3])

    # Tied sack neck ("ears") + twine cinch on wing ends
    cy = (y0 + y1) // 2
    if ear_side == "left" and x0 >= 2:
        cv.px(x0, cy, soil[1])
        cv.px(x0 - 1, cy - 1, tan[3])
        cv.px(x0 - 1, cy + 1, tan[2])
        cv.px(x0 - 2, cy, tan[0])
    elif ear_side == "right" and x1 <= cv.w - 3:
        cv.px(x1, cy, soil[1])
        cv.px(x1 + 1, cy - 1, tan[3])
        cv.px(x1 + 1, cy + 1, tan[2])
        cv.px(x1 + 2, cy, tan[0])


def build_sandbag_mg_nest(pal: PaletteBank) -> Image.Image:
    """3. wl-w12-sandbag-mg-nest.png (64x32) — Crescent Sandbag Emplacement, Belt-Fed MG & Wire."""
    cv = PixelCanvas(64, 32)

    tan = pal.ramp("tan")
    soil = pal.ramp("soil")
    crm = pal.ramp("cream")
    stl = pal.ramp("steel")
    kur = pal.ramp("kuro")
    brs = pal.ramp("brass")
    org = pal.ramp("orange")
    mos = pal.ramp("moss")
    ter = pal.ramp("terracotta")
    wood = pal.ramp("wood")
    dwood = pal.ramp("darkwood")
    cw = pal.ramp("coolwhite")
    wht = pal.ramp("white")

    # 1. Grounded crescent contact shadow under sandbag wall & front wire
    cv.contact_shadow(31.5, 23.8, 24.5, 4.2, pal)
    cv.contact_shadow(31.5, 28.2, 26.5, 2.2, pal)

    # 2. Recessed 3/4 Gunner Pit & Wooden Duckboard Trench Floor (x=13..50, y=8..17)
    cv.fill_ellipse(31.5, 13.5, 18.5, 5.2, soil[0])
    cv.fill_ellipse(31.5, 14.0, 17.0, 4.4, soil[1])
    # Timber duckboard slats inside the pit so 3/4 interior floor reads unmistakably
    for dy in (11, 13, 15):
        cv.hline(19, 44, dy, dwood[3])
        cv.hline(20, 43, dy + 1, dwood[1])
    # Scattered spent brass shell casings glinting on the pit duckboards (right of MG)
    for sx, sy in [(36, 12), (38, 14), (40, 13), (42, 15), (37, 15)]:
        cv.px(sx, sy, brs[4])
        cv.px(sx + 1, sy, org[3])

    # 3. Back Wing Sandbags curving North-West & North-East (staggered crescent)
    back_wing_bags = [
        # Left curving rear wing
        (10, 7, 9, 5, True, "left", 11),
        (18, 6, 9, 5, True, "none", 12),
        (7, 11, 10, 5, True, "left", 13),
        (16, 10, 9, 5, False, "none", 14),
        # Right curving rear wing
        (37, 6, 9, 5, True, "none", 15),
        (45, 7, 9, 5, True, "right", 16),
        (39, 10, 9, 5, False, "none", 17),
        (47, 11, 10, 5, True, "right", 18),
    ]
    for bx, by, bw, bh, top_f, ear, sd in back_wing_bags:
        _draw_sandbag(cv, pal, bx, by, bw, bh, exposed_top=top_f, ear_side=ear, seed=sd)

    # 4. Main Curved Front Parapet Wall — Bottom, Middle & Sunlit Top Courses (y=13..25)
    # Bottom foundation course (y=20..24)
    bottom_course = [
        (8, 18, 9, 5, False, "left", 21),
        (15, 20, 9, 5, False, "none", 22),
        (23, 21, 9, 5, False, "none", 23),
        (31, 21, 9, 5, False, "none", 24),
        (39, 20, 9, 5, False, "none", 25),
        (47, 18, 9, 5, False, "right", 26),
    ]
    for bx, by, bw, bh, top_f, ear, sd in bottom_course:
        _draw_sandbag(cv, pal, bx, by, bw, bh, exposed_top=top_f, ear_side=ear, seed=sd)

    # Staggered middle course (y=16..21)
    mid_course = [
        (6, 14, 9, 5, True, "left", 31),
        (12, 16, 10, 5, False, "none", 32),
        (21, 17, 9, 5, False, "none", 33),
        (29, 17, 9, 5, False, "none", 34),
        (37, 17, 9, 5, False, "none", 35),
        (45, 16, 10, 5, False, "none", 36),
        (50, 14, 9, 5, True, "right", 37),
    ]
    for bx, by, bw, bh, top_f, ear, sd in mid_course:
        _draw_sandbag(cv, pal, bx, by, bw, bh, exposed_top=top_f, ear_side=ear, seed=sd)

    # Sunlit top parapet course (leaving central firing embrasure x=28..35 slightly lower!)
    top_course = [
        (10, 12, 9, 5, True, "left", 41),
        (18, 13, 10, 5, True, "none", 42),
        (27, 14, 9, 5, True, "none", 43),   # lowered saddle bag under MG barrel
        (36, 13, 10, 5, True, "none", 44),
        (45, 12, 9, 5, True, "right", 45),
    ]
    for bx, by, bw, bh, top_f, ear, sd in top_course:
        _draw_sandbag(cv, pal, bx, by, bw, bh, exposed_top=top_f, ear_side=ear, seed=sd)

    # 5. Heavy Tripod-Mounted Belt-Fed Steel Machine Gun (cx=31, y=3..25 aiming South)
    # Wide splayed steel tripod legs anchored inside the pit & on the saddle bag
    cv.line(29, 11, 23, 15, stl[0])
    cv.line(29, 10, 24, 14, stl[4])
    cv.line(33, 11, 39, 15, stl[0])
    cv.line(33, 10, 38, 14, stl[3])
    # Central pintle mount & bronze elevation collar
    cv.fill_rect(30, 11, 32, 14, stl[2])
    cv.px(31, 12, brs[4])

    # Olive Drab Military Steel Ammo Box on left parapet shelf (x=19..25, y=8..14)
    cv.fill_rect(19, 8, 25, 14, mos[0])
    cv.fill_rect(20, 9, 24, 10, mos[4])   # 3/4 sunlit olive lid
    cv.hline(20, 24, 9, mos[5])
    cv.px(22, 9, stl[4])                  # carry handle
    cv.fill_rect(20, 11, 24, 13, mos[2])  # front olive face
    cv.hline(21, 23, 12, brs[4])          # yellow ordnance stencil stripe

    # Gleaming Articulated Brass Cartridge Belt arcing from ammo box into MG feed tray!
    for bx_a in range(24, 29):
        by_a = 9 if bx_a % 2 == 0 else 10
        cv.px(bx_a, by_a - 1, org[3])     # copper bullet tips pointing south-ish/inward
        cv.px(bx_a, by_a, brs[5])         # bright sunlit brass casing
        cv.px(bx_a, by_a + 1, brs[3])     # brass shadow
        cv.px(bx_a, by_a + 2, kur[0])     # disintegrating steel link shadow

    # Rear Spade Grips & Butterfly Trigger (y=3..6, x=28..34)
    cv.vline(28, 3, 6, wood[3])
    cv.px(28, 3, wood[5])
    cv.px(27, 4, wood[0])
    cv.vline(34, 3, 6, wood[3])
    cv.px(34, 3, wood[5])
    cv.px(35, 4, wood[0])
    cv.hline(29, 33, 4, stl[2])
    cv.px(31, 4, brs[4])                  # brass thumb trigger

    # Heavy Boxy Steel Receiver & 3/4 Top Feed Cover (x=28..34, y=5..13)
    cv.fill_rect(28, 5, 34, 13, stl[0])
    # Sunlit 3/4 top feed cover plate (y=6..10)
    cv.fill_rect(29, 6, 33, 10, stl[4])
    cv.hline(29, 32, 6, stl[6])
    cv.vline(29, 6, 10, stl[5])
    cv.px(31, 7, kur[1])                  # rear flip-up leaf sight
    cv.px(33, 8, brs[4])                  # feed cover latch
    # Receiver lower side/front cheek + cocking handle on right
    cv.fill_rect(29, 11, 33, 12, stl[2])
    cv.hline(34, 36, 9, stl[3])
    cv.px(36, 9, stl[5])

    # Angled Olive/Steel Gunner Shield Plate flanking the barrel (x=26..36, y=11..14)
    cv.fill_rect(25, 11, 28, 14, stl[0])
    cv.fill_rect(26, 11, 28, 13, stl[4])
    cv.px(26, 11, stl[6])
    cv.fill_rect(34, 11, 37, 14, stl[0])
    cv.fill_rect(34, 11, 36, 13, stl[3])
    cv.px(35, 11, stl[5])

    # Perforated Air-Cooled Barrel Jacket (x=29..33, y=13..20) + Heavy Barrel & Flash Hider (y=20..25)
    cv.fill_rect(29, 13, 33, 20, stl[0])
    for y in range(13, 20):
        cv.px(30, y, stl[5] if y % 2 == 1 else kur[0])  # cooling vent slots
        cv.px(31, y, stl[4])
        cv.px(32, y, stl[2] if y % 2 == 1 else kur[0])
    # Heavy protruding barrel + conical flash hider aiming directly South over the sandbags
    cv.vline(30, 20, 23, stl[0])
    cv.vline(31, 20, 24, stl[5])
    cv.vline(32, 20, 23, stl[1])
    # Pronged muzzle flash suppressor at y=24..25
    cv.px(30, 24, stl[3])
    cv.px(31, 25, cw[5])
    cv.px(32, 24, stl[2])

    # 6. Front Coiled Concertina Razor Barbed Wire on Rusty Iron X-Pickets (x=4..59, y=22..30)
    # Open helical steel coils (NEVER solid black blocks — ground & sandbags show through!)
    for loop_i in range(11):
        lcx = 7.0 + loop_i * 4.9
        lcy = 26.2 + (0.4 if loop_i % 2 == 0 else -0.3)
        # Back-half dark steel wire arc
        for deg in range(150, 390, 25):
            rad = math.radians(deg)
            wx = int(round(lcx + math.cos(rad) * 2.7))
            wy = int(round(lcy + math.sin(rad) * 3.1))
            cv.px(wx, wy, stl[1] if wy > lcy else stl[2])
        # Front-half gleaming galvanized razor wire arc
        for deg in range(-30, 165, 22):
            rad = math.radians(deg)
            wx = int(round(lcx + math.cos(rad) * 2.7))
            wy = int(round(lcy + math.sin(rad) * 3.1))
            cv.px(wx, wy, stl[5] if deg < 70 else stl[3])

        # Sharp 2px razor-tape glints along top & front of each coil
        bx_top = int(round(lcx))
        cv.px(bx_top, int(round(lcy - 3)), wht[6])
        cv.px(bx_top - 1, int(round(lcy - 2)), cw[4])
        cv.px(bx_top + 2, int(round(lcy)), stl[6])

    # Rusty crossed angle-iron X-pickets driven through the wire at 4 stations
    for px_stake in (10, 24, 39, 53):
        cv.line(px_stake - 2, 23, px_stake + 2, 29, ter[1])
        cv.line(px_stake - 2, 22, px_stake + 2, 28, ter[4])
        cv.line(px_stake + 2, 23, px_stake - 2, 29, ter[1])
        cv.line(px_stake + 2, 22, px_stake - 2, 28, ter[3])
        cv.px(px_stake, 25, crm[4])       # lashing wire tie at X-crossing

    return cv.to_image()


# ===========================================================================
# 4. wl-w12-salvage-market-stall.png (4x3 = 64x48px — 고철 물물교환 노점)
# ===========================================================================


def build_salvage_market_stall(pal: PaletteBank) -> Image.Image:
    """4. wl-w12-salvage-market-stall.png (64x48) — Patchwork Canopy & Salvage Barter Counter."""
    cv = PixelCanvas(64, 48)

    stl = pal.ramp("steel")
    kur = pal.ramp("kuro")
    ter = pal.ramp("terracotta")
    red = pal.ramp("red")
    org = pal.ramp("orange")
    yel = pal.ramp("yellow")
    brs = pal.ramp("brass")
    tan = pal.ramp("tan")
    crm = pal.ramp("cream")
    soil = pal.ramp("soil")
    blu = pal.ramp("blue")
    til = pal.ramp("tile")
    mos = pal.ramp("moss")
    gls = pal.ramp("glass")
    tel = pal.ramp("teal")
    wood = pal.ramp("wood")
    ced = pal.ramp("cedar")
    dwood = pal.ramp("darkwood")
    cw = pal.ramp("coolwhite")
    wht = pal.ramp("white")

    # 1. Grounded contact shadow spanning stall base, left jerrycan & right leaning tire
    cv.contact_shadow(31.5, 44.2, 29.5, 2.8, pal)

    # 2. Shaded Interior Backdrop & Salvage Back-Shelf Rack (x=8..55, y=17..28)
    cv.fill_rect(8, 17, 55, 28, kur[0])
    cv.fill_rect(9, 18, 54, 27, kur[1])
    # Wooden back-shelf plank + silhouetted spare parts / jars / coiled hose
    cv.hline(10, 53, 22, dwood[3])
    cv.hline(10, 53, 23, dwood[1])
    # Hanging circular buzzsaw blade on left back rail (x=14..18, y=18..22)
    cv.fill_ellipse(16.0, 20.0, 2.2, 2.2, stl[3])
    cv.px(15, 19, stl[5])
    cv.px(16, 20, kur[0])
    # Glass specimen/pickle jar & coiled rubber hose on back shelf
    cv.fill_rect(22, 19, 24, 21, gls[3])
    cv.px(23, 19, gls[5])
    cv.stroke_ellipse(42.0, 20.0, 2.3, 1.8, ter[3], thickness=0.45)

    # 3. Back & Front Salvaged Pipe Uprights (x=6..7 and x=56..57)
    for px0 in (9, 54):
        cv.vline(px0, 16, 27, stl[1])
    for px0 in (6, 56):
        cv.vline(px0, 16, 44, stl[0])
        cv.vline(px0 + 1, 16, 44, stl[4] if px0 == 6 else stl[3])
        # Rust patches & welded pipe collars
        for ry in (21, 29, 38):
            cv.px(px0 + 1, ry, ter[3])
            cv.px(px0 + 1, ry + 1, ter[2])
        cv.hline(px0, px0 + 1, 44, ter[0])

    # 4. Hanging Warm Work Bulb & Hanging Scrap Sign under Canopy (y=17..24)
    # Cord + brass socket + tin shade + warm filament bulb at cx=31
    cv.vline(31, 17, 19, kur[2])
    cv.hline(29, 33, 19, stl[4])
    cv.hline(30, 32, 18, brs[3])
    # Warm radial glow halo on dark backdrop
    cv.fill_ellipse(31.0, 21.0, 4.2, 2.8, dwood[2])
    cv.fill_ellipse(31.0, 21.0, 2.5, 1.8, org[3])
    cv.fill_rect(30, 20, 32, 21, yel[5])
    cv.px(31, 20, wht[6])

    # Hanging brass cogwheel & bottle-cap charm near right pole (x=46..52, y=18..22 — zero pseudo-letters!)
    cv.vline(48, 17, 18, stl[3])
    cv.vline(51, 17, 18, stl[3])
    cv.fill_ellipse(49.5, 20.5, 2.6, 2.1, brs[4])
    cv.px(48, 20, brs[5])
    cv.px(51, 20, brs[5])
    cv.px(49, 19, brs[5])
    cv.px(50, 22, brs[3])
    cv.px(49, 20, kur[0])

    # 5. 3/4 Slanted Patchwork Tarp & Corrugated-Tin Canopy (x=3..60, y=2..18 — 17px tall!)
    # Sloped from rear ridge (x=7..56 at y=2) out to wide front eaves (x=3..60 at y=15)
    for y in range(2, 16):
        t = (y - 2) / 13.0
        lx = int(round(7 - t * 4.0))
        rx = int(round(56 + t * 4.0))
        for x in range(lx, rx + 1):
            u = (x - lx) / max(1.0, float(rx - lx))
            hval = hash2d(x, y, 307)

            # Determine which of the 4 scavenged patchwork zones (x, y) belongs to:
            # Zone A (left): Sun-bleached canvas tarp (u < 0.31)
            # Zone B (center-left): Patched blue tarpaulin (0.31 <= u < 0.56)
            # Zone C (center-right): Corrugated rusted sheet-tin (0.56 <= u < 0.81)
            # Zone D (right): Red-oxide salvage tarp (u >= 0.81)
            zig = 1 if (y % 3 == 0) else 0
            b1 = int(lx + (rx - lx) * 0.31) + zig
            b2 = int(lx + (rx - lx) * 0.56)
            b3 = int(lx + (rx - lx) * 0.81) - zig

            if x < b1:
                # Zone A: Bleached tan/cream canvas + stitched patch
                if y == 2 or x == lx:
                    col = tan[0]
                elif y == 3:
                    col = crm[6]
                elif 7 <= y <= 11 and (lx + 4) <= x <= (lx + 10):
                    # Stitched darker khaki repair patch on canvas
                    if y in (7, 11) or x in (lx + 4, lx + 10):
                        col = tan[2] if (x + y) % 2 == 0 else crm[5]
                    else:
                        col = tan[3]
                else:
                    col = crm[4] if t < 0.45 else (tan[4] if hval < 170 else tan[3])
            elif x < b2:
                # Zone B: Faded blue poly tarpaulin with stitched left seam & steel grommets
                if y == 2:
                    col = blu[0]
                elif x == b1:
                    col = crm[5] if y % 2 == 0 else blu[1]  # white rope whip-stitch!
                elif y == 3:
                    col = blu[5]
                elif t < 0.48:
                    col = blu[4] if hval < 185 else til[4]
                else:
                    col = blu[3] if hval < 175 else blu[2]
            elif x < b3:
                # Zone C: Overlapping corrugated galvanized/rusted tin roof sheet!
                rib_phase = (x - b2) % 3
                if y == 2:
                    col = stl[0]
                elif x == b2:
                    col = stl[1]  # overlap step shadow over blue tarp
                elif rib_phase == 0:
                    col = stl[5] if t < 0.45 else (ter[4] if hval > 155 else stl[4])
                elif rib_phase == 1:
                    col = stl[3] if hval < 150 else ter[3]
                else:
                    col = stl[2] if hval < 165 else ter[2]
            else:
                # Zone D: Red-oxide/terracotta canvas lashed to right pole
                if y == 2 or x == rx:
                    col = ter[0]
                elif x == b3:
                    col = crm[4] if y % 2 == 1 else ter[1]  # rope lashing
                elif y == 3:
                    col = ter[6]
                elif t < 0.50:
                    col = ter[5] if hval < 175 else red[4]
                else:
                    col = ter[4] if hval < 165 else ter[3]

            cv.px(x, y, col)

    # Rafter batten seam across mid-roof (y=8) for authentic 3/4 pitch articulation
    for x in range(6, 58):
        if x % 4 != 0:
            cur = cv.get(x, 8)
            if cur != CLEAR:
                cv.px(x, 8, wood[2] if x < 36 else stl[2])

    # Front Canopy Valance & Corrugated Eave Lip (y=16..18, x=3..60)
    for x in range(3, 61):
        u = (x - 3) / 57.0
        drop = 18 if (x % 3 != 2) else 17
        if u < 0.31:
            cv.px(x, 16, tan[2])
            cv.px(x, 17, tan[1])
            if drop == 18:
                cv.px(x, 18, tan[0])
        elif u < 0.56:
            cv.px(x, 16, blu[2])
            cv.px(x, 17, blu[1])
            if drop == 18:
                cv.px(x, 18, blu[0])
        elif u < 0.81:
            # Crisp wavy corrugated tin front edge (no cloth fringe)
            wave_y = 16 if (x % 3 == 0) else 17
            cv.px(x, 16, stl[4] if (x % 3 == 0) else stl[1])
            cv.px(x, wave_y, stl[0])
        else:
            cv.px(x, 16, ter[3])
            cv.px(x, 17, ter[1])
            if drop == 18:
                cv.px(x, 18, ter[0])

    # 6. Scrap-Plank 3/4 Counter Top (x=6..57, y=26..33 — 8px deep horizontal plank table!)
    for y in range(26, 34):
        for x in range(6, 58):
            if x == 6 or x == 57:
                cv.px(x, y, wood[0])
            elif y == 26:
                cv.px(x, y, wood[1])
            elif y == 33:
                cv.px(x, y, wood[0])
            elif y == 32:
                cv.px(x, y, ced[5] if x % 9 != 0 else wood[3])  # sunlit front counter lip
            else:
                # 3 horizontal plank courses across the 3/4 table surface
                plank_seam = y in (28, 30)
                if plank_seam and x % 2 == 0:
                    cv.px(x, y, wood[2])
                else:
                    hval = hash2d(x, y, 409)
                    cv.px(x, y, ced[4] if hval < 155 else (ced[3] if hval < 225 else wood[3]))

    # 7. Counter Front Corrugated Scrap Apron & Painted Barter Sign (x=7..56, y=34..44)
    for y in range(34, 45):
        for x in range(7, 57):
            if y == 44:
                cv.px(x, y, stl[0])
                continue
            if y == 34:
                cv.px(x, y, kur[1])  # under-counter lip shadow
                continue
            rib = (x - 7) % 3
            hval = hash2d(x, y, 512)
            if rib == 0:
                col = stl[4] if hval < 165 else ter[3]
            elif rib == 1:
                col = stl[2] if hval < 170 else ter[2]
            else:
                col = stl[1]
            cv.px(x, y, col)

    # Left weathered red metal patch plate bolted onto corrugated skirt (x=9..18, y=36..42)
    cv.fill_rect(9, 36, 18, 42, ter[2])
    cv.stroke_rect(9, 36, 18, 42, ter[0])
    cv.hline(10, 17, 37, ter[4])
    cv.px(10, 37, stl[5])
    cv.px(17, 37, stl[5])
    cv.px(10, 41, stl[4])
    cv.px(17, 41, stl[4])

    # Center Wooden Barter Signboard on Counter Front (x=20..44, y=34..43) — Zero letters!
    # Universal Pictogram: Crossed Steel Pipe-Wrench & Brass Cogwheel + Crimped Bottle-Cap Coin
    cv.fill_rect(20, 34, 44, 43, wood[0])
    cv.hline(21, 43, 34, ced[4])
    cv.fill_rect(21, 35, 43, 42, kur[0])
    cv.px(21, 35, stl[4])
    cv.px(43, 35, stl[4])

    emblem_map = {
        "y": brs[3],
        "Y": brs[4],
        "Z": brs[5],
        "s": stl[3],
        "S": stl[5],
        "W": wht[6],
        "c": cw[4],
        "r": red[3],
        "R": red[4],
        "h": red[5],
        "o": org[4],
        "k": kur[0],
    }
    # 21x8 Pictogram: Left (13px) Crossed Wrench & Toothed Gear | Right (7px) Crimped Bottle-Cap
    barter_emblem = [
        "....Z.Z...SW...W.c.W.",
        "...ZZYZZ.SWk..cRhRRrc",
        "..ZYkkkYZWS...WRhZRrW",
        ".ZZYkskYZZ....cRRZRrc",
        "..ZYWkkYZ.....WRrRRrW",
        "..SWZYZZs.....crrrrrc",
        ".kWS.Z.Z.s.....W.c.W.",
        ".WS..................",
    ]
    for dy, rstr in enumerate(barter_emblem):
        for dx, ch in enumerate(rstr):
            if ch in emblem_map:
                cv.px(22 + dx, 35 + dy, emblem_map[ch])

    # 8. Hero Salvage Wares Displayed on the 3/4 Plank Counter (y=22..32):
    # (A) Olive Surplus Gas Mask (x=9..16, y=23..31)
    cv.fill_ellipse(12.5, 26.5, 3.6, 3.2, mos[0])
    cv.fill_ellipse(12.5, 26.3, 2.8, 2.5, mos[3])
    cv.hline(11, 14, 24, mos[4])
    # Twin cyan glass goggle lenses
    cv.fill_rect(10, 25, 11, 26, gls[5])
    cv.px(10, 25, wht[6])
    cv.fill_rect(14, 25, 15, 26, gls[5])
    cv.px(14, 25, wht[6])
    # Grey steel snout filter canister protruding forward-south
    cv.fill_rect(11, 28, 14, 31, stl[0])
    cv.fill_rect(12, 28, 13, 30, stl[4])
    cv.px(12, 30, kur[1])

    # (B) Stacked Canned Rations — Red & Blue Tin Cans with gleaming lids (x=18..27, y=23..31)
    cans = [
        (18, 26, red),
        (22, 26, blu),
        (25, 27, red),
        (20, 23, blu),  # top stacked ration can
    ]
    for cx_c, cy_c, cramp in cans:
        cv.fill_rect(cx_c, cy_c, cx_c + 3, cy_c + 4, cramp[0])
        cv.fill_rect(cx_c + 1, cy_c + 1, cx_c + 2, cy_c + 3, cramp[3])
        cv.px(cx_c + 1, cy_c + 2, wht[5])       # label highlight
        cv.hline(cx_c + 1, cx_c + 2, cy_c, cw[5])  # 3/4 tin top lid

    # (C) Glowing Blue Fusion / Energy Cells in Steel Rack (x=29..38, y=24..31)
    cv.fill_rect(29, 27, 38, 31, stl[0])
    cv.hline(30, 37, 28, stl[2])
    for ex in (30, 33, 36):
        cv.fill_rect(ex, 24, ex + 1, 29, tel[0])
        cv.px(ex, 24, stl[5])                   # cathode terminal cap
        cv.px(ex + 1, 24, stl[3])
        cv.vline(ex, 25, 28, tel[5])            # bright cyan plasma core
        cv.vline(ex + 1, 25, 28, gls[5])
        cv.px(ex, 26, wht[6])                   # intense white core spark

    # (D) Brass Salvage Cogwheels, Heavy Red Pipe Wrench & Amber Med Vial (x=40..54, y=24..31)
    # Toothed brass gear flat on counter (x=40..46, y=26..31)
    cv.fill_ellipse(43.0, 28.5, 3.2, 2.2, brs[0])
    cv.fill_ellipse(43.0, 28.3, 2.5, 1.6, brs[4])
    for gx, gy in [(40, 28), (46, 28), (43, 26), (43, 30), (41, 27), (45, 27)]:
        cv.px(gx, gy, brs[5])
    cv.px(43, 28, wood[1])                      # center axle hole
    # Diagonal heavy pipe wrench resting across the gear (x=44..50, y=25..31)
    cv.line(44, 31, 48, 27, red[3])
    cv.line(44, 30, 47, 27, red[4])
    cv.fill_rect(48, 25, 50, 27, stl[5])        # steel wrench jaws
    cv.px(49, 26, kur[0])
    # Glowing amber rad-med bottle on right counter corner (x=52..54, y=25..30)
    cv.fill_rect(52, 26, 54, 30, org[0])
    cv.px(53, 25, cw[5])                        # stopper
    cv.vline(53, 26, 29, org[5])
    cv.px(53, 27, yel[5])

    # 9. Flanking Ground Salvage Props: Red Steel Jerrycan (left) & Leaning Tire (right)
    # Red fuel jerrycan at x=1..5, y=35..44
    cv.fill_rect(1, 36, 5, 44, red[0])
    cv.hline(2, 4, 35, red[4])                  # carry handle bar
    cv.px(1, 35, stl[4])                        # spout cap
    cv.fill_rect(2, 37, 4, 43, red[3])
    cv.vline(2, 37, 42, red[4])
    cv.px(3, 39, red[1])                        # stamped X-rib center
    cv.px(2, 38, red[2])
    cv.px(4, 38, red[2])
    cv.px(2, 41, red[2])
    cv.px(4, 41, red[2])

    # Leaning rubber scrap tire against right post at x=58..62, y=34..45
    cv.fill_ellipse(60.0, 39.5, 2.4, 5.4, kur[0])
    cv.fill_ellipse(60.0, 39.5, 1.7, 4.4, kur[3])
    for ty_t in range(35, 44, 2):
        cv.px(59, ty_t, kur[5])                 # rubber tread lug highlights
    cv.vline(60, 38, 41, stl[4])                # inner steel hubcap

    return cv.to_image()


# ===========================================================================
# 5. wl-w12-mutant-egg-cluster.png (3x3 = 48x48px — 발광 변이체 알 둥지)
# ===========================================================================


def _draw_intact_mutant_egg(
    cv: PixelCanvas,
    pal: PaletteBank,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    *,
    seed: int,
) -> None:
    """Sculpt a translucent cyan-emerald mutant egg with inner embryo glow & fleshy calyx."""
    tel = pal.ramp("teal")
    fol = pal.ramp("foliage")
    grn = pal.ramp("green")
    gls = pal.ramp("glass")
    yel = pal.ramp("yellow")
    wht = pal.ramp("white")
    prp = pal.ramp("purple")
    mpl = pal.ramp("maple")

    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            # Tapered ovoid egg math: slightly narrower near top apex, fuller near bottom
            ny = (y - cy) / ry
            taper = 1.0 - 0.22 * max(0.0, -ny) + 0.08 * max(0.0, ny)
            nx = (x - cx) / max(0.5, rx * taper)
            d = math.sqrt(nx * nx + ny * ny)
            if d > 1.04:
                continue

            # Organic fleshy purple-crimson calyx cup gripping the lower ~32% of the egg
            calyx_wave = 0.34 + 0.14 * math.sin(x * 1.35 + seed)
            if ny > calyx_wave:
                if d >= 0.86:
                    cv.px(x, y, prp[0])
                elif ny < calyx_wave + 0.16:
                    cv.px(x, y, prp[5] if nx < 0 else mpl[4])  # wet fleshy rim lip
                else:
                    cv.px(x, y, prp[3] if nx < -0.15 else (mpl[2] if nx < 0.35 else prp[1]))
                continue

            # Material-colored translucent bio-shell contour
            if d >= 0.86:
                cv.px(x, y, tel[0] if ny < 0.1 else fol[0])
                continue

            # Inner luminous core & curled embryo silhouette centered slightly low-left
            ecx = (x - (cx - 0.3)) / max(0.5, rx * 0.52)
            ecy = (y - (cy + 0.5)) / max(0.5, ry * 0.48)
            ed = math.sqrt(ecx * ecx + ecy * ecy)

            if ed < 0.36:
                col = wht[6]
            elif ed < 0.68:
                # Curled dark-veined embryo C-hook vs bright yellow-lime bio-yolk
                if ecx > 0.15 and -0.25 < ecy < 0.35:
                    col = tel[2]
                else:
                    col = yel[5] if ecy < 0.1 else fol[6]
            elif d < 0.62:
                col = fol[5] if (nx + ny) < 0.15 else tel[4]
            else:
                # Outer translucent chorion membrane + top-left wet specular highlight
                if nx < -0.22 and ny < -0.20:
                    col = gls[6]
                elif nx < 0.15 and ny < 0.15:
                    col = tel[4]
                else:
                    col = grn[2] if hash2d(x, y, seed) < 160 else tel[2]

            cv.px(x, y, col)

    # Crisp 2-pixel wet specular droplet highlight on upper-left egg dome
    sx = int(round(cx - rx * 0.38))
    sy = int(round(cy - ry * 0.42))
    cv.px(sx, sy, wht[6])
    cv.px(sx, sy + 1, gls[6])

    # Delicate fleshy capillary tendrils creeping partway up the shell from the calyx
    tx_a = int(round(cx - rx * 0.35))
    ty_a = int(round(cy + ry * 0.32))
    cv.px(tx_a, ty_a - 1, mpl[4])
    cv.px(tx_a + 1, ty_a - 2, prp[4])
    tx_b = int(round(cx + rx * 0.38))
    cv.px(tx_b, ty_a - 1, mpl[3])


def build_mutant_egg_cluster(pal: PaletteBank) -> Image.Image:
    """5. wl-w12-mutant-egg-cluster.png (48x48) — Fleshy Purple Biomass & 6 Glowing Mutant Eggs."""
    cv = PixelCanvas(48, 48)

    prp = pal.ramp("purple")
    mpl = pal.ramp("maple")
    red = pal.ramp("red")
    tel = pal.ramp("teal")
    fol = pal.ramp("foliage")
    grn = pal.ramp("green")
    gls = pal.ramp("glass")
    yel = pal.ramp("yellow")
    wht = pal.ramp("white")

    # 1. Grounded contact shadow beneath biomass mat
    cv.contact_shadow(24.0, 34.5, 19.5, 10.5, pal)

    # 2. Sinuous Outward-Creeping Fleshy Biomass Roots & Mucus Webbing (reaching tile edges!)
    tendrils = [
        [(16, 24), (9, 20), (4, 18), (2, 16)],
        [(14, 29), (7, 29), (3, 31), (1, 30)],
        [(15, 35), (9, 39), (5, 42), (3, 44)],
        [(21, 39), (18, 43), (15, 46)],
        [(27, 39), (30, 44), (33, 46)],
        [(33, 35), (39, 39), (43, 42), (45, 44)],
        [(35, 29), (41, 28), (45, 29), (46, 27)],
        [(33, 23), (39, 19), (43, 17), (45, 15)],
        [(20, 18), (15, 12), (12, 9)],
        [(28, 18), (33, 12), (36, 9)],
    ]
    # Thin stretched mucus webbing strands connecting adjacent roots
    web_pairs = [
        ((7, 20), (6, 29)), ((6, 31), (8, 39)), ((10, 40), (18, 43)),
        ((30, 44), (38, 39)), ((40, 38), (42, 29)), ((41, 27), (39, 19)),
    ]
    for (wx0, wy0), (wx1, wy1) in web_pairs:
        cv.line(wx0, wy0, wx1, wy1, prp[2])
        cv.px((wx0 + wx1) // 2, (wy0 + wy1) // 2, prp[4])

    # Thick tapering fleshy arterial roots
    for path in tendrils:
        for seg_i in range(len(path) - 1):
            x0, y0 = path[seg_i]
            x1, y1 = path[seg_i + 1]
            cv.line(x0, y0 + 1, x1, y1 + 1, prp[0])
            cv.line(x0 - 1, y0, x1, y1, prp[0])
            cv.line(x0, y0, x1, y1, mpl[3] if seg_i == 0 else prp[3])
            if seg_i == 0:
                cv.line(x0, y0 - 1, (x0 + x1) // 2, (y0 + y1) // 2 - 1, prp[5])

    # 3. Multi-Lobed Fleshy Purple-Crimson Biomass Nest Cushion (x=6..41, y=16..43)
    biomass_lobes = [
        (24.0, 29.0, 14.8, 10.2),
        (14.0, 28.5, 8.2, 6.8),
        (34.0, 28.5, 8.2, 6.8),
        (18.5, 35.5, 9.5, 6.2),
        (29.5, 35.5, 9.5, 6.2),
        (23.5, 21.5, 11.5, 6.2),
    ]
    # Outer soft purple[0] contour
    for lx, ly, lrx, lry in biomass_lobes:
        cv.fill_ellipse(lx, ly, lrx + 1.0, lry + 1.0, prp[0])
    # Deep bruised fleshy tissue
    for lx, ly, lrx, lry in biomass_lobes:
        cv.fill_ellipse(lx, ly, lrx, lry, prp[1])
    # Swollen crimson-orchid cushions & wet arterial ridges
    for lx, ly, lrx, lry in biomass_lobes:
        cv.fill_ellipse(lx - 0.5, ly - 0.6, lrx * 0.80, lry * 0.76, prp[2])
        cv.fill_ellipse(lx - 0.8, ly - 1.0, lrx * 0.52, lry * 0.48, mpl[3])

    # Organic pulsing arterial veins & wet highlights across the biomass bed
    vein_lines = [
        (9, 28, 17, 32), (16, 33, 21, 39), (38, 28, 30, 32),
        (31, 33, 27, 39), (13, 35, 20, 37), (34, 35, 28, 37),
    ]
    for vx0, vy0, vx1, vy1 in vein_lines:
        cv.line(vx0, vy0, vx1, vy1, mpl[4])
        cv.px((vx0 + vx1) // 2, (vy0 + vy1) // 2 - 1, prp[5])

    # Ambient cyan-green bio-luminescence pooling in the deep nest hollows between eggs
    cv.fill_ellipse(24.0, 28.0, 8.5, 4.5, tel[1])
    cv.fill_ellipse(24.0, 28.0, 5.5, 2.8, fol[3])

    # 4. Five Intact Translucent Pulsating Mutant Eggs (layered back-to-front in 3/4!)
    # Egg 1: Back-Left Egg
    _draw_intact_mutant_egg(cv, pal, cx=15.5, cy=16.5, rx=4.4, ry=6.0, seed=601)
    # Egg 2: Back-Right Egg
    _draw_intact_mutant_egg(cv, pal, cx=32.5, cy=16.0, rx=4.4, ry=5.8, seed=602)
    # Egg 3: Center Hero Matriarch Egg (tallest, luminous inner embryo)
    _draw_intact_mutant_egg(cv, pal, cx=24.0, cy=18.5, rx=5.6, ry=7.5, seed=603)
    # Egg 4: Mid-Left Plump Egg
    _draw_intact_mutant_egg(cv, pal, cx=11.5, cy=26.5, rx=4.8, ry=6.2, seed=604)
    # Egg 5: Mid-Right Plump Egg
    _draw_intact_mutant_egg(cv, pal, cx=36.0, cy=26.0, rx=4.8, ry=6.3, seed=605)

    # 5. Egg 6 (Front Center, cx=24.0, cy=33.5): Cracked/Ruptured Egg Oozing Luminous Slime!
    rcx, rcy = 24.0, 33.5
    # Fleshy lower ruptured husk
    for y in range(28, 40):
        for x in range(18, 31):
            nx = (x - rcx) / 5.8
            ny = (y - rcy) / 5.4
            d = math.sqrt(nx * nx + ny * ny)
            if d > 1.05:
                continue
            if d >= 0.84:
                cv.px(x, y, prp[0] if ny > 0.1 else tel[0])
            elif ny > 0.25:
                cv.px(x, y, prp[3] if nx < 0 else mpl[2])
            else:
                cv.px(x, y, tel[3] if nx < 0 else grn[2])

    # Star-burst torn fleshy/chorion petals peeled open around dark glowing egg maw (y=27..34)
    cv.fill_ellipse(24.0, 31.2, 4.0, 2.5, prp[0])
    cv.fill_ellipse(24.0, 31.4, 3.0, 1.8, tel[0])
    # 5 peeled membrane flaps (pinkish-crimson inner lining + cyan translucent rim)
    petals = [
        [(20, 31), (18, 28), (21, 29)],
        [(22, 29), (22, 26), (24, 29)],
        [(25, 29), (26, 26), (27, 29)],
        [(27, 30), (30, 28), (28, 32)],
        [(19, 32), (17, 33), (21, 34)],
    ]
    for pts in petals:
        cv.fill_poly([(float(px), float(py)) for px, py in pts], prp[5])
        cv.px(pts[1][0], pts[1][1], tel[5])

    # Glowing amniotic core & viscous neon slime cascading out over the front biomass!
    cv.fill_ellipse(24.0, 31.8, 2.0, 1.2, fol[6])
    cv.px(24, 31, wht[6])

    # Organic branching slime spill + pooled glowing bio-puddle at y=33..45 (NO stiff rectangle!)
    slime_blobs = [
        (24.0, 34.5, 2.2, 1.8),
        (23.2, 37.2, 2.6, 2.0),
        (24.8, 40.0, 3.8, 2.2),
        (22.0, 41.8, 3.5, 1.8),
        (27.2, 41.5, 2.8, 1.6),
    ]
    for sx, sy, srx, sry in slime_blobs:
        cv.fill_ellipse(sx, sy, srx + 0.7, sry + 0.6, fol[0])
    for sx, sy, srx, sry in slime_blobs:
        cv.fill_ellipse(sx, sy, srx, sry, grn[3])
    for sx, sy, srx, sry in slime_blobs:
        cv.fill_ellipse(sx, sy - 0.2, srx * 0.68, sry * 0.68, fol[6])

    # Luminous slime thread & glowing bubbles
    cv.line(24, 32, 23, 38, tel[5])
    cv.line(23, 38, 25, 41, fol[6])
    for bx, by in [(21, 42), (25, 40), (28, 42), (17, 24), (31, 23)]:
        cv.px(bx, by, yel[5])
        cv.px(bx, by - 1, wht[6])

    return cv.to_image()


# ===========================================================================
# 6. wl-w12-siren-radio-mast.png (2x5 = 32x80px — 확성기 비상 무전 철탑)
# ===========================================================================


def _draw_civil_defense_horn(
    cv: PixelCanvas,
    pal: PaletteBank,
    *,
    side: str,
    y_center: int,
) -> None:
    """Sculpt a flared 3/4 grey-and-red civil-defense acoustic horn speaker."""
    stl = pal.ramp("steel")
    cw = pal.ramp("coolwhite")
    red = pal.ramp("red")
    kur = pal.ramp("kuro")
    yel = pal.ramp("yellow")

    if side == "left":
        # Driver housing near mast at x=10..12, flaring west to wide bell mouth at x=1..4
        # Red compression driver cap (x=10..12, y_center-2 .. y_center+2)
        cv.fill_rect(10, y_center - 2, 12, y_center + 2, red[0])
        cv.fill_rect(10, y_center - 1, 12, y_center + 1, red[3])
        cv.hline(10, 12, y_center - 1, red[4])

        # Flared grey steel acoustic cone (x=3..9)
        for x in range(3, 10):
            span = int(round(1.6 + (9 - x) * 0.52))
            y0 = y_center - span
            y1 = y_center + span
            is_red_band = x in (4, 5)
            for y in range(y0, y1 + 1):
                if y == y0 or y == y1:
                    cv.px(x, y, red[0] if is_red_band else stl[0])
                elif y == y0 + 1:
                    cv.px(x, y, red[4] if is_red_band else cw[5])
                elif y < y_center:
                    cv.px(x, y, red[3] if is_red_band else cw[3])
                elif y == y_center:
                    cv.px(x, y, red[2] if is_red_band else stl[4])
                else:
                    cv.px(x, y, red[1] if is_red_band else stl[2])

        # 3/4 Elliptical Open Acoustic Mouth on West end (x=1..4)
        for y in range(y_center - 5, y_center + 6):
            for x in range(1, 5):
                nx = (x - 2.4) / 1.7
                ny = (y - y_center) / 5.0
                d2 = nx * nx + ny * ny
                if d2 <= 1.08:
                    if d2 >= 0.58:
                        cv.px(x, y, stl[0] if x == 1 else cw[4])
                    else:
                        cv.px(x, y, kur[0] if ny < 0 else kur[1])
        # Center acoustic phase bullet inside horn mouth
        cv.px(2, y_center, red[4])
        cv.px(3, y_center, yel[5])

    else:
        # Driver housing near mast at x=19..21, flaring east to wide bell mouth at x=27..30
        cv.fill_rect(19, y_center - 2, 21, y_center + 2, red[0])
        cv.fill_rect(19, y_center - 1, 21, y_center + 1, red[3])
        cv.hline(19, 21, y_center - 1, red[4])

        for x in range(22, 29):
            span = int(round(1.6 + (x - 22) * 0.52))
            y0 = y_center - span
            y1 = y_center + span
            is_red_band = x in (26, 27)
            for y in range(y0, y1 + 1):
                if y == y0 or y == y1:
                    cv.px(x, y, red[0] if is_red_band else stl[0])
                elif y == y0 + 1:
                    cv.px(x, y, red[4] if is_red_band else cw[5])
                elif y < y_center:
                    cv.px(x, y, red[3] if is_red_band else cw[3])
                elif y == y_center:
                    cv.px(x, y, red[2] if is_red_band else stl[4])
                else:
                    cv.px(x, y, red[1] if is_red_band else stl[2])

        # 3/4 Elliptical Open Acoustic Mouth on East end (x=27..30)
        for y in range(y_center - 5, y_center + 6):
            for x in range(27, 31):
                nx = (x - 28.6) / 1.7
                ny = (y - y_center) / 5.0
                d2 = nx * nx + ny * ny
                if d2 <= 1.08:
                    if d2 >= 0.58:
                        cv.px(x, y, stl[0] if x == 30 else cw[3])
                    else:
                        cv.px(x, y, kur[0] if ny < 0 else kur[1])
        cv.px(29, y_center, red[4])
        cv.px(28, y_center, yel[5])


def build_siren_radio_mast(pal: PaletteBank) -> Image.Image:
    """6. wl-w12-siren-radio-mast.png (32x80) — 3/4 Steel Lattice Siren & Radio Tower."""
    cv = PixelCanvas(32, 80)

    con = pal.ramp("concrete")
    stl = pal.ramp("steel")
    kur = pal.ramp("kuro")
    ter = pal.ramp("terracotta")
    mos = pal.ramp("moss")
    red = pal.ramp("red")
    org = pal.ramp("orange")
    yel = pal.ramp("yellow")
    crm = pal.ramp("cream")
    fol = pal.ramp("foliage")
    tel = pal.ramp("teal")
    cw = pal.ramp("coolwhite")
    wht = pal.ramp("white")

    # 1. Grounded contact shadow beneath the heavy concrete foundation pad (y=75..78)
    cv.contact_shadow(15.5, 76.2, 13.0, 2.2, pal)

    # 2. 3/4 Cast-Concrete Foundation Pad (x=3..28, top deck y=64..69, front face y=70..76)
    for y in range(64, 77):
        inset = 1 if y in (64, 76) else 0
        for x in range(3 + inset, 28 - inset + 1):
            if x == 3 + inset or x == 28 - inset or y == 76:
                cv.px(x, y, con[0])
            elif y == 64:
                cv.px(x, y, con[1])
            elif 65 <= y <= 69:
                # 3/4 horizontal sunlit concrete deck
                hval = hash2d(x, y, 701)
                if y == 69:
                    col = con[6] if x < 20 else con[5]
                else:
                    col = con[5] if (x < 17 and hval < 180) else con[4]
                cv.px(x, y, col)
            else:
                # Vertical front concrete curb + faded yellow/black hazard chevrons at corners
                in_hazard = (x <= 9 or x >= 22) and 71 <= y <= 74
                if in_hazard:
                    col = yel[4] if ((x + y) % 3 != 0) else kur[1]
                else:
                    col = con[3] if y < 73 else con[2]
                cv.px(x, y, col)

    # Weathering crack on concrete front & right deck
    cv.px(19, 67, con[2])
    cv.px(20, 68, con[2])
    cv.vline(20, 70, 72, con[1])

    # 4 Bolted Steel Anchor Baseplates on the 3/4 Concrete Deck
    for ax, ay in [(9, 65), (21, 65), (7, 68), (23, 68)]:
        cv.fill_rect(ax - 1, ay, ax + 1, ay + 1, ter[2])
        cv.px(ax - 1, ay, stl[5])
        cv.px(ax + 1, ay, stl[4])

    # 3. Tapered 4-Leg 3/4 Steel Lattice Tower Shaft (y=15..68)
    # Helper functions for front legs (x_fl, x_fr) and narrower recessed back legs (x_bl, x_br)
    def leg_positions(y: int) -> tuple[int, int, int, int]:
        t = max(0.0, min(1.0, (68.0 - y) / 53.0))
        fl = int(round(7.5 + t * 5.2))     # 8 at base -> 13 at top
        fr = int(round(23.5 - t * 5.2))    # 24 at base -> 18 at top
        bl = fl + 2
        br = fr - 2
        return fl, fr, bl, br

    # (A) Recessed back steel legs & faint rear diagonal bracing for genuine 3D open-lattice depth!
    for y in range(16, 67):
        fl, fr, bl, br = leg_positions(y)
        if bl < br:
            cv.px(bl, y, stl[2])
            cv.px(br, y, stl[1])

    bay_ys = [66, 58, 50, 42, 34, 26, 18]
    for bi in range(len(bay_ys) - 1):
        ya = bay_ys[bi]
        yb = bay_ys[bi + 1]
        _, _, bla, bra = leg_positions(ya)
        _, _, blb, brb = leg_positions(yb)
        cv.hline(bla, bra, yb, stl[1])
        cv.line(bla, ya, brb, yb, kur[3], only_empty=True)

    # (B) Olive-Drab & Rusted Radio Junction Control Box at Lower-Left Base (x=5..15, y=54..66)
    cv.fill_rect(5, 54, 15, 66, mos[0])
    # 3/4 sloped rain-hood top (y=54..56)
    cv.hline(6, 14, 54, stl[5])
    cv.hline(6, 14, 55, mos[4])
    cv.hline(6, 14, 56, mos[5])
    # Cabinet front door with rust corner, illuminated VU dial & LEDs
    cv.fill_rect(6, 57, 14, 65, mos[2])
    cv.vline(6, 57, 65, mos[3])
    cv.fill_rect(12, 62, 14, 65, ter[2])       # oxidized rust corner
    # Illuminated analog signal strength meter (x=7..10, y=58..60)
    cv.fill_rect(7, 58, 10, 60, kur[0])
    cv.fill_rect(8, 59, 9, 59, crm[6])
    cv.px(9, 58, red[4])                       # red peak needle
    # Green & amber status pilot lights + steel latch
    cv.px(12, 59, fol[6])
    cv.px(12, 61, org[5])
    cv.vline(13, 60, 61, stl[5])

    # (C) Front Warren X-Truss Diagonals & Horizontal Gusset Beams (y=16..68)
    for bi in range(len(bay_ys) - 1):
        ya = bay_ys[bi]
        yb = bay_ys[bi + 1]
        fla, fra, _, _ = leg_positions(ya)
        flb, frb, _, _ = leg_positions(yb)
        # Crisscrossing steel angle-iron braces
        cv.line(fla + 1, ya - 1, frb - 1, yb + 1, stl[3])
        cv.line(fra - 1, ya - 1, flb + 1, yb + 1, stl[4] if bi % 2 == 0 else ter[3])
        # Horizontal bolted cross-girder
        cv.hline(flb, frb, yb, stl[4])
        cv.hline(flb, frb, yb + 1, stl[1])

    # (D) Main Front-Left (sunlit steel) & Front-Right (shadowed/rusted steel) Angle-Iron Legs
    for y in range(15, 69):
        fl, fr, _, _ = leg_positions(y)
        hval = hash2d(fl, y, 809)
        # Front-left leg: dark outer contour + bright sunlit steel flange
        cv.px(fl - 1, y, stl[0])
        cv.px(fl, y, stl[5] if hval < 185 else ter[4])
        # Front-right leg: weathered rust & mid-shadow steel + dark outer contour
        cv.px(fr, y, ter[3] if (30 <= y <= 46 or y >= 58) and hval > 110 else stl[3])
        cv.px(fr + 1, y, ter[0] if hval > 140 else stl[0])

    # Safety-yellow iron climbing ladder rungs up the right side + black coax cable on left!
    for ry in range(19, 65, 3):
        fl, fr, _, _ = leg_positions(ry)
        if ry > 53 and fl <= 15:
            # Coax enters top of olive junction cabinet at y=54
            pass
        else:
            cv.px(fl + 1, ry, kur[1])
            cv.px(fl + 1, ry + 1, kur[0])
        # Climbing rung stepping between front-right and back-right leg
        cv.hline(fr - 2, fr - 1, ry, yel[4] if ry % 6 == 1 else stl[4])

    # Thick armored coax conduit running from cabinet top up to siren/dipole splitter
    cv.vline(11, 29, 53, kur[1])

    # 4. Mid-Mast Bolted Acoustic Platform & Dual Flared Grey-and-Red Civil-Defense Horns (y=19..32)
    cv.fill_rect(10, 25, 21, 29, stl[0])
    cv.hline(11, 20, 25, stl[5])               # 3/4 sunlit platform grating top
    cv.hline(11, 20, 26, stl[3])
    cv.fill_rect(13, 26, 18, 28, ter[3])       # siren junction splitter box

    # Staggered Dual Civil-Defense Horn Loudspeakers (left at y=27, right at y=24)
    _draw_civil_defense_horn(cv, pal, side="left", y_center=27)
    _draw_civil_defense_horn(cv, pal, side="right", y_center=24)

    # 5. Upper Mast: Cross-Dipole Shortwave Array + Flashing Red Beacon + Whip Antenna (y=1..18)
    # Top steel crow's-nest / beacon mounting deck (x=11..20, y=15..17)
    cv.fill_rect(11, 15, 20, 17, stl[0])
    cv.hline(12, 19, 15, stl[5])
    cv.hline(12, 19, 16, stl[3])

    # Horizontal Shortwave Cross-Dipole Spreader Boom (x=4..27, y=14) with Ceramic Insulators
    cv.hline(4, 27, 14, stl[4])
    cv.hline(5, 26, 15, stl[1])
    # Vertical end-loaded dipole elements + glowing cyan/white ceramic coil insulators
    for dx in (5, 26):
        cv.vline(dx, 11, 17, stl[5] if dx == 5 else stl[3])
        cv.px(dx, 10, cw[5])
    for ix in (8, 10, 21, 23):
        cv.px(ix, 13, tel[5])
        cv.px(ix, 14, cw[5])

    # Central Tall Stainless Shortwave Whip Antenna rising to y=1!
    cv.vline(15, 6, 14, stl[0])
    cv.vline(16, 2, 14, stl[5])
    cv.vline(15, 2, 5, cw[5])
    # Static-discharge ball tip at very top (y=1..2)
    cv.px(15, 1, wht[6])
    cv.px(16, 1, org[5])

    # Prominent Flashing Red Aviation/Emergency Warning Beacon (x=12..18, y=9..15)
    # Mounted front-and-center on the upper deck so whip rises cleanly behind it
    cv.fill_ellipse(15.0, 12.0, 3.0, 2.8, red[0])
    cv.fill_ellipse(15.0, 12.0, 2.2, 2.0, red[3])
    cv.fill_rect(14, 11, 16, 12, org[5])
    cv.px(15, 11, wht[6])                      # blazing strobe core
    cv.hline(13, 17, 14, stl[3])               # beacon steel collar base
    # Crisp 1px strobe flash rays around the beacon dome
    cv.px(11, 11, red[4])
    cv.px(19, 11, red[4])
    cv.px(12, 9, org[4])
    cv.px(18, 9, org[4])

    return cv.to_image()


# ===========================================================================
# Batch Registry, CLI Runner & Strict Palette/Alpha Verification
# ===========================================================================

SPRITE_BUILDERS: list[tuple[str, tuple[int, int], Callable[[PaletteBank], Image.Image]]] = [
    ("wl-w12-rad-hazard-drums.png", (48, 32), build_rad_hazard_drums),
    ("wl-w12-burn-barrel-camp.png", (48, 32), build_burn_barrel_camp),
    ("wl-w12-sandbag-mg-nest.png", (64, 32), build_sandbag_mg_nest),
    ("wl-w12-salvage-market-stall.png", (64, 48), build_salvage_market_stall),
    ("wl-w12-mutant-egg-cluster.png", (48, 48), build_mutant_egg_cluster),
    ("wl-w12-siren-radio-mast.png", (32, 80), build_siren_radio_mast),
]


def generate_all(out_dir: Path, palette_path: Path = PALETTE_PATH) -> int:
    """Render all 6 G44 Gold Standard wasteland sprites and verify palette & alpha rules."""
    out_dir.mkdir(parents=True, exist_ok=True)
    pal = PaletteBank(palette_path)
    allowed_rgb = load_palette(palette_path)

    failed = 0
    for filename, expected_size, builder in SPRITE_BUILDERS:
        img = builder(pal)
        if img.size != expected_size:
            raise ValueError(f"{filename}: expected {expected_size}, got {img.size}")
        out_path = out_dir / filename
        img.save(out_path, format="PNG")

        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else "FAIL"
        if not rep.ok:
            failed += 1
        err_s = f" | {'; '.join(rep.errors)}" if rep.errors else ""
        print(
            f"[{status}] {filename:34s} {rep.width:3d}x{rep.height:<3d} "
            f"colors={rep.unique_colors:2d} dL={rep.oklab_dl_span:4.1f} adj={rep.adj_oklab_dl:4.2f} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"sha={rep.pixel_sha256[:12]}{err_s}"
        )

    print(f"G44 Summary: {len(SPRITE_BUILDERS) - failed}/{len(SPRITE_BUILDERS)} PASS -> {out_dir}")
    return 1 if failed else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate G44 Gold Standard wasteland-ruins sprites (6 PNGs)"
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=DEFAULT_STAGE_DIR,
        help="Target staging directory for the 6 generated 1x PNGs",
    )
    parser.add_argument(
        "--palette",
        type=Path,
        default=PALETTE_PATH,
        help="Locked JSON palette path",
    )
    args = parser.parse_args(argv)
    return generate_all(args.out, args.palette)


if __name__ == "__main__":
    raise SystemExit(main())
