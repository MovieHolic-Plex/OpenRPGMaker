#!/usr/bin/env python3
"""OGv2 Gold Standard Floor-180 (F04) — Sky-Island Signature Buildings C.

Handcrafted 3/4 RPG pixel-art generator strictly locked to `palettes/sky-island.json`
(`pv=0, av=0, #000000=0`) with material-colored ramp[0] contours, rich 3/4 top-plane
roof architecture (32-42% height), luminous cyan-gold aether & brass detailing,
and zero-text Pixel-Art Pictogram Emblem signboards (`방식 1` + `signSlot`).

Generates 4 Sky-Island buildings (280-420 lines of dedicated pixel craft per sprite):
  1. si-f18-bld-airship-hangar-bay.png (8x7 = 128x112px) — Barrel-Vaulted Airship Drydock Hangar
  2. si-f18-bld-beacon-lighthouse.png  (5x8 =  80x128px) — Cloud-Edge Aether Lighthouse Tower
  3. si-f18-bld-cartographer-hall.png  (6x6 =  96x96px)  — Sky-Chart & Compass Guildhouse
  4. si-f18-bld-wind-cottage-b.png     (5x5 =  80x80px)  — Terraced Cloud-Weaver Residence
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

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "sky-island.json"
DEFAULT_OUT_DIR = ROOT / "tiledata" / "sky-island" / "ogv2-f180" / "pieces"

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
    """Pixel-exact RGBA canvas with ramp-aware shading helpers."""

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

    def darken(self, x: int, y: int, steps: int = 1, floor_idx: int = 0) -> None:
        if not (0 <= x < self.w and 0 <= y < self.h):
            return
        cur = self.px[y][x]
        if cur[3] == 0:
            return
        info = self._color_to_ramp.get(cur)
        if info is not None:
            rname, idx = info
            self.px[y][x] = C(rname, max(floor_idx, idx - steps))

    def brighten(self, x: int, y: int, steps: int = 1) -> None:
        if not (0 <= x < self.w and 0 <= y < self.h):
            return
        cur = self.px[y][x]
        if cur[3] == 0:
            return
        info = self._color_to_ramp.get(cur)
        if info is not None:
            rname, idx = info
            self.px[y][x] = C(rname, idx + steps)

    def darken_rect(
        self, x0: int, y0: int, x1: int, y1: int, steps: int = 1, floor_idx: int = 0
    ) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.darken(x, y, steps=steps, floor_idx=floor_idx)

    def ground_shadow_ellipse(
        self, cx: float, cy: float, rx: float, ry: float
    ) -> None:
        """2-tone opaque ground contact shadow (only fills transparent pixels)."""
        inner = C("pavement", 0)
        outer = C("pavement", 1)
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        for y in range(y0, y1 + 1):
            dy = (y - cy) / max(0.5, ry)
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                d2 = dx * dx + dy * dy
                if d2 <= 0.74:
                    self.p_under(x, y, inner)
                elif d2 <= 1.0:
                    self.p_under(x, y, outer)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([c for row in self.px for c in row])
        im.save(path, format="PNG")


# ==============================================================================
# Shared Sky-Island Architectural Micro-Helpers
# ==============================================================================
def draw_ashlar_wall(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "white",
    base_tone: int = 4,
    course_h: int = 6,
    block_w: int = 11,
    seed: int = 7,
) -> None:
    """Coursed sky-marble ashlar wall with subtle sunlight gradient and soft mortar."""
    mid_x = (x0 + x1) * 0.5
    for y in range(y0, y1 + 1):
        course = (y - y0) // course_h
        is_hjoint = ((y - y0) % course_h) == 0 and y > y0
        stagger = (course % 2) * (block_w // 2)
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                cv.p(x, y, C("stone", 1 if x == x1 else 2))
                continue
            sun = (
                1
                if (x < mid_x - 6 and y < (y0 + y1) // 2)
                else (0 if x <= mid_x + 10 else -1)
            )
            t = max(1, base_tone + sun)
            is_vjoint = ((x - x0 + stagger) % block_w) == 0 and x > x0 + 1
            if is_hjoint or is_vjoint:
                cv.p(x, y, C(ramp, max(1, t - 2)))
            else:
                n = _hnoise(x // 3, course, seed)
                dt = (
                    1
                    if (n > 218 and ((y - y0) % course_h) == 1)
                    else (-1 if n < 26 else 0)
                )
                cv.p(x, y, C(ramp, max(2, t + dt)))


def draw_brass_sconce(cv: Canvas, cx: int, cy: int, cyan_aether: bool = False) -> None:
    """Hanging sky-brass lantern sconce with glowing glass housing."""
    cv.p(cx, cy - 2, C("cha", 2))
    cv.hline(cx - 1, cx + 1, cy - 1, C("cha", 6))
    cv.p(cx - 1, cy, C("cha", 3))
    cv.p(cx + 1, cy, C("cha", 2))
    cv.p(cx, cy, C("glass", 6) if cyan_aether else C("yellow", 5))
    cv.p(cx, cy + 1, C("teal", 4) if cyan_aether else C("orange", 4))
    cv.p(cx - 1, cy + 1, C("cha", 2))
    cv.p(cx + 1, cy + 1, C("cha", 1))
    cv.p(cx, cy + 2, C("cha", 1))


def draw_arched_paned_window(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    warm_lit: bool = True,
    sill_brass: bool = False,
) -> None:
    """Recessed arched sky-island window with carved architrave, mullions, and sill."""
    cx = (x0 + x1) * 0.5
    rx = max(2.0, (x1 - x0) * 0.5)
    spring_y = y0 + int(round(rx * 0.72))

    # Drop shadow under projecting stone sill
    cv.darken_rect(x0, y1 + 1, x1 + 1, y1 + 2, steps=2, floor_idx=1)

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if y < spring_y:
                dx = (x - cx) / rx
                dy = (y - spring_y) / max(1.5, rx * 0.78)
                d = math.hypot(dx, dy)
                if d > 1.08:
                    continue
                if d >= 0.84:
                    is_key = abs(x - cx) <= 1.2 and y <= y0 + 1
                    cv.p(
                        x,
                        y,
                        C("cha", 6)
                        if (is_key and sill_brass)
                        else C("white", 6 if x <= cx else 3),
                    )
                    continue
                if d >= 0.68:
                    cv.p(x, y, C("wood", 1))
                    continue
            else:
                if x in (x0, x1):
                    cv.p(x, y, C("white", 5 if x == x0 else 2))
                    continue
                if x in (x0 + 1, x1 - 1) or y == y1 - 1:
                    cv.p(x, y, C("wood", 1))
                    continue

            if warm_lit:
                dist_c = abs(x - cx) + abs(y - (y0 + y1) * 0.52) * 0.45
                if dist_c < 2.6:
                    cv.p(x, y, C("yellow", 5))
                elif dist_c < 4.8:
                    cv.p(x, y, C("orange", 4))
                else:
                    cv.p(x, y, C("orange", 2 if y > (y0 + y1) // 2 else 3))
            else:
                glint = (x + y) % 7 in (0, 1)
                cv.p(
                    x,
                    y,
                    C("glass", 5 if glint else (3 if y < (y0 + y1) // 2 else 2)),
                )

    mx = int(round(cx))
    my = (spring_y + y1 - 1) // 2
    cv.vline(mx, y0 + 2, y1 - 2, C("cha", 4) if sill_brass else C("wood", 1))
    cv.hline(x0 + 2, x1 - 2, my, C("cha", 4) if sill_brass else C("wood", 1))

    sill_r = "cha" if sill_brass else "white"
    cv.hline(x0 - 1, x1 + 1, y1, C(sill_r, 6))
    cv.hline(
        x0 - 1,
        x1 + 1,
        y1 + 1,
        C("stone", 2) if not sill_brass else C("cha", 2),
    )


# ==============================================================================
# 1. si-f18-bld-airship-hangar-bay.png (8x7 tiles = 128x112px)
#    Barrel-Vaulted Airship Drydock Hangar + Airship Hull & Wrench Pictogram
# ==============================================================================
def build_airship_hangar_bay() -> Canvas:
    """8x7 (128x112px) Barrel-Vaulted Airship Drydock Hangar.

    Architectural Breakdown (~340 lines):
    - True 3/4 riveted oxidized-bronze & steel barrel-vaulted roof (y=3..48)
      with 9 transverse steel arch ribs, horizontal copper-verdigris hull plates,
      bronze lap seams + rivets, windsock mast, exhaust stack, and 3 skylights.
    - Seamless ashlar & steel arch spandrels uniting the side drydock piers with
      the underside of the barrel-arch truss (zero sky gaps).
    - Framed central arch fascia signboard (`signSlot`: dx=3, dy=2, w=2, h=1 -> x=48..79, y=32..47)
      bearing a crisp ZERO-TEXT Pixel-Art Pictogram: Airship Dirigible Hull + Mechanic Wrench.
    - Wide open central hangar bay (centered on dx=3..4) with steel knee-braces,
      overhead gantry crane + chain hoists, checkered dock apron, and a 3/4 moored
      sky-skiff nose with clinker cedar hull, brass prow stem, folded twin bronze
      stabilizer wings, cyan aether thruster core, brass nose spinner, and hawsers.
    """
    cv = Canvas(128, 112)

    # A. 2-Tone Opaque Ground Contact Shadows (y=101..110, strictly inside 112px)
    cv.ground_shadow_ellipse(23.0, 105.0, 19.5, 4.4)
    cv.ground_shadow_ellipse(104.0, 105.0, 19.5, 4.4)
    cv.ground_shadow_ellipse(64.0, 105.5, 45.0, 4.2)

    # B. Barrel-Vaulted Oxidized-Bronze & Riveted Steel 3/4 Roof (y=3..49)
    def arch_drop(x: float) -> float:
        nx = (x - 63.5) / 59.5
        return 16.5 * (nx * nx)

    rib_xs = (8, 22, 36, 50, 64, 77, 91, 105, 119)
    for x in range(5, 123):
        drop = arch_drop(x)
        y_top = int(round(4.0 + drop * 0.72))
        y_front = int(round(27.0 + drop * 1.02))
        nx = (x - 63.5) / 59.5

        is_rib = any(abs(x - rx) <= 1 for rx in rib_xs)
        rib_left = any(x == rx - 1 for rx in rib_xs)
        rib_right = any(x == rx + 1 for rx in rib_xs)

        for y in range(y_top, y_front + 1):
            t_v = (y - y_top) / max(1.0, float(y_front - y_top))
            light = (1.0 - nx * 0.58) * 0.56 + (1.0 - abs(t_v - 0.34) * 1.25) * 0.44

            if y == y_top:
                cv.p(x, y, C("steel", 1 if nx > 0.2 else 2))
                continue
            if x in (5, 122):
                cv.p(x, y, C("steel", 0 if x == 122 else 1))
                continue

            if is_rib:
                if rib_left:
                    st = 6 if light > 0.65 else (5 if light > 0.40 else 4)
                    cv.p(x, y, C("steel", st))
                elif rib_right:
                    cv.p(x, y, C("steel", 1 if light < 0.5 else 2))
                else:
                    st = 5 if light > 0.60 else (4 if light > 0.36 else 3)
                    if (y - y_top) % 4 == 2:
                        cv.p(x, y, C("cha", 6 if light > 0.5 else 4))
                    else:
                        cv.p(x, y, C("steel", st))
            else:
                # Cohesive horizontal riveted copper-patina barrel plates
                plate_row = (y - y_top) // 6
                sub_y = (y - y_top) % 6
                stagger = (plate_row % 2) * 7
                is_vjoint = ((x + stagger) % 14) == 0
                if sub_y == 0:
                    # Horizontal bronze plate lap seam
                    cv.p(x, y, C("cha", 5 if light > 0.52 else 3))
                elif sub_y == 1 and (x % 4 == 1):
                    # Crisp bronze rivet dots under plate seam
                    cv.p(x, y, C("cha", 6 if light > 0.56 else 4))
                elif is_vjoint:
                    cv.p(x, y, C("moss", 2 if light > 0.45 else 1))
                else:
                    mt = 5 if light > 0.75 else (4 if light > 0.54 else (3 if light > 0.34 else 2))
                    n = _hnoise((x + stagger) // 4, plate_row, 31)
                    if n > 216 and mt < 5:
                        cv.p(x, y, C("teal", min(5, mt)))
                    elif n < 30 and sub_y == 5:
                        cv.p(x, y, C("cha", 5 if light > 0.5 else 4))
                    else:
                        cv.p(x, y, C("moss", mt))

    # Three Recessed 3/4 Armored Cyan Skylights on the Barrel Vault
    for sx0, sx1, tv0, tv1 in ((25, 34, 0.22, 0.76), (52, 75, 0.18, 0.72), (93, 102, 0.22, 0.76)):
        for x in range(sx0, sx1 + 1):
            yt, yf = 4.0 + arch_drop(x) * 0.72, 27.0 + arch_drop(x) * 1.02
            ya, yb = int(round(yt + (yf - yt) * tv0)), int(round(yt + (yf - yt) * tv1))
            for y in range(ya, yb + 1):
                if x in (sx0, sx1) or y in (ya, yb):
                    cv.p(x, y, C("cha", 6 if (x == sx0 or y == ya) else 2))
                elif x == (sx0 + sx1) // 2 or y == (ya + yb) // 2:
                    cv.p(x, y, C("cha", 4))
                else:
                    diag = (x - sx0 + y - ya) % 6
                    cv.p(x, y, C("glass", 6 if diag < 2 else (5 if diag == 2 else (3 if y < (ya + yb) // 2 else 2))))

    # Rooftop Left Brass Mooring Mast + Windsock & Right Brass Vent Stack
    cv.vline(17, 1, 12, C("cha", 2))
    cv.vline(16, 2, 12, C("cha", 6))
    cv.p(16, 1, C("yellow", 5))
    for wx in range(18, 27):
        wy, sw = 3 + (wx - 18) // 3, ((wx - 18) // 2) % 2 == 0
        cv.p(wx, wy, C("white", 6) if sw else C("red", 4))
        cv.p(wx, wy + 1, C("white", 4) if sw else C("red", 2))
        if wx < 23:
            cv.p(wx, wy + 2, C("white", 2) if sw else C("red", 1))

    # Right riveted brass exhaust cowl & louvered steam hood (x=105..113, y=2..14)
    cv.rect(107, 5, 112, 13, C("cha", 2))
    cv.rect(108, 5, 110, 13, C("cha", 5))
    cv.vline(109, 5, 13, C("cha", 6))
    cv.hline(106, 113, 4, C("steel", 2))
    cv.hline(106, 113, 3, C("cha", 6))
    cv.hline(107, 112, 2, C("cha", 7))

    # C. Seamless Side Drydock Piers & Central Arch Spandrels (strictly below roof!)
    pier_cv = Canvas(128, 112)
    draw_ashlar_wall(pier_cv, 8, 31, 34, 96, ramp="white", base_tone=5, course_h=6, block_w=10, seed=11)
    draw_ashlar_wall(pier_cv, 93, 31, 119, 96, ramp="coolwhite", base_tone=3, course_h=6, block_w=10, seed=19)
    for y in range(31, 53):
        for x in range(35, 93):
            pier_cv.p(x, y, C("steel", 3 if x < 64 else 2))
    for x in range(8, 120):
        for y in range(int(round(27.0 + arch_drop(x) * 1.02)) + 6, 97):
            c_px = pier_cv.get(x, y)
            if c_px[3] == 255:
                cv.p(x, y, c_px)

    # Riveted steel vertical buttress columns on both piers
    for px0, px1, lit in ((7, 11, True), (31, 35, True), (92, 96, False), (116, 120, False)):
        for x in range(px0, px1 + 1):
            for y in range(int(round(27.0 + arch_drop(x) * 1.02)) + 6, 97):
                if x in (px0, px1):
                    cv.p(x, y, C("steel", 1 if (x == px0 or lit) else 0))
                else:
                    cv.p(x, y, C("steel", (5 if x == px0 + 1 else 4) if lit else (4 if x == px0 + 1 else 2)))
                if x == px0 + 2 and y % 6 == 2:
                    cv.p(x, y, C("cha", 6 if lit else 5))

    # Horizontal steel tie-beam belt across piers (y=72..74)
    for px0, px1, st_hi in ((8, 34, 5), (93, 119, 4)):
        cv.hline(px0, px1, 72, C("steel", st_hi))
        cv.hline(px0, px1, 73, C("steel", st_hi - 2))
        cv.hline(px0, px1, 74, C("stone", 1))

    # Side Workshop Arched Windows on Left & Right Piers (y=52..66)
    draw_arched_paned_window(cv, 15, 52, 27, 66, warm_lit=True, sill_brass=True)
    draw_arched_paned_window(cv, 100, 52, 112, 66, warm_lit=True, sill_brass=True)

    # Dockyard Cyan Aether Beacon Sconces on Inner Pier Pilasters (x=33, 94)
    draw_brass_sconce(cv, 33, 56, cyan_aether=True)
    draw_brass_sconce(cv, 94, 56, cyan_aether=True)

    # Left Pier Lower Details (y=76..95): Twin Aether Fuel Conduits + Brass Pressure Dial
    cv.vline(15, 76, 95, C("cha", 6))
    cv.vline(16, 76, 95, C("cha", 2))
    cv.vline(25, 76, 95, C("teal", 4))
    cv.vline(26, 76, 95, C("teal", 1))
    cv.hline(15, 26, 79, C("steel", 3))
    cv.hline(15, 26, 89, C("steel", 3))
    cv.rect(18, 81, 23, 86, C("cha", 2))
    cv.rect(19, 82, 22, 85, C("white", 6))
    cv.p(20, 83, C("red", 4))
    cv.p(21, 84, C("ink", 1))

    # Right Pier Lower Details (y=78..92): Riveted Engine Room Louver Grille
    cv.rect(100, 78, 112, 91, C("steel", 1))
    cv.hline(100, 112, 78, C("cha", 4))
    for ly in range(80, 90, 2):
        cv.hline(101, 111, ly, C("steel", 4))
        cv.hline(101, 111, ly + 1, C("ink", 1))

    # Heavy Rusticated Granite Pier Plinths (y=96..105)
    for bx0, bx1, base_s in ((6, 36, 5), (91, 121, 3)):
        cv.hline(bx0, bx1, 96, C("white", 5 if base_s >= 5 else 3))
        for y in range(97, 106):
            for x in range(bx0, bx1 + 1):
                if x in (bx0, bx1) or y == 105:
                    cv.p(x, y, C("stone", 0))
                elif y == 101 or (x + (4 if y > 101 else 0)) % 9 == 0:
                    cv.p(x, y, C("stone", max(1, base_s - 2)))
                else:
                    cv.p(x, y, C("stone", base_s if x < (bx0 + bx1) // 2 else max(2, base_s - 1)))

    # D. Open Central Drydock Hangar Bay + Moored Sky-Skiff Nose (x=36..91, y=47..107)
    for y in range(47, 108):
        for x in range(36, 92):
            if y < 86:
                if y < 52:
                    cv.p(x, y, C("ink", 0))
                elif x in (36, 37, 90, 91):
                    cv.p(x, y, C("steel", 1))
                elif x in (44, 83) or y in (57, 69):
                    cv.p(x, y, C("asphalt", 2))
                else:
                    cv.p(x, y, C("ink", 1 if y > 62 else 0))
            else:
                # Drydock stone & timber slipway deck (y=86..107)
                if 48 <= x <= 79 and y >= 90:
                    if x in (48, 79):
                        cv.p(x, y, C("cha", 6 if (y % 4) < 2 else 3))
                    elif y % 3 == 0:
                        cv.p(x, y, C("wood", 1))
                    else:
                        cv.p(x, y, C("floorwood", 3 if 54 <= x <= 73 else 2))
                else:
                    t = 4 if y > 96 else (3 if y > 90 else 2)
                    if (x % 8 == 0) or (y % 5 == 0):
                        cv.p(x, y, C("pavement", max(1, t - 1)))
                    else:
                        cv.p(x, y, C("pavement", t))

    # Riveted Steel Arch Knee-Braces inside Upper Corners of Hangar Portal (y=47..60)
    for side in (-1, 1):
        for dy_k in range(0, 13):
            y = 47 + dy_k
            span_k = 12 - dy_k
            for dx_k in range(0, span_k + 1):
                x = (36 + dx_k) if side < 0 else (91 - dx_k)
                if dx_k == span_k:
                    cv.p(x, y, C("cha", 5 if side < 0 else 3))
                elif dx_k == span_k - 1:
                    cv.p(x, y, C("steel", 5 if side < 0 else 4))
                else:
                    cv.p(x, y, C("steel", 3 if side < 0 else 2))

    # Front Dock Apron Threshold Step across Central Entrance (x=36..91, y=106..107)
    cv.hline(36, 91, 106, C("stone", 5))
    cv.hline(48, 79, 106, C("cha", 6))
    cv.hline(36, 91, 107, C("stone", 1))

    # Overhead Steel Gantry Crane Beam & Twin Chain Hoists inside Bay (y=50..66)
    cv.hline(42, 85, 51, C("steel", 4))
    cv.hline(42, 85, 52, C("steel", 2))
    for hx in (47, 80):
        for hy in range(53, 65):
            cv.p(hx, hy, C("steel", 5 if hy % 2 == 0 else 2))
        # Forged crane hook at chain bottom
        cv.p(hx, 65, C("cha", 6))
        cv.p(hx + 1, 66, C("cha", 5))
        cv.p(hx, 67, C("cha", 4))

    # Warm Amber Interior Bay Work-Lamps on Left & Right Inner Walls
    for lx, ly in ((40, 62), (87, 62)):
        cv.rect(lx - 1, ly - 1, lx + 1, ly + 2, C("orange", 2))
        cv.p(lx, ly, C("yellow", 5))
        cv.p(lx, ly + 1, C("orange", 5))

    # Moored 3/4 Sky-Skiff Nose Emerging from Hangar Bay (x=42..85, y=59..97)
    for y in range(88, 102):
        hw = int(round(15.0 - (y - 88) * 0.65))
        if hw > 1:
            cv.hline(64 - hw, 64 + hw, y, C("pavement", 0))

    # Port & Starboard Brass-Trimmed Bronze Stabilizer Wings (x=42..51 & x=76..85, y=75..85)
    for side in (-1, 1):
        for dx in range(0, 10):
            fx = (51 - dx) if side < 0 else (76 + dx)
            fy0 = 75 + dx // 2
            fy1 = 83 + dx // 3
            for fy in range(fy0, fy1 + 1):
                if fy == fy0 or dx == 9:
                    cv.p(fx, fy, C("cha", 6 if side < 0 else 4))
                elif fy == fy1:
                    cv.p(fx, fy, C("wood", 0))
                else:
                    cv.p(fx, fy, C("moss", 4 if side < 0 else 2))

    # Skiff Foredeck & Angled Cyan Helm Windscreen (y=60..73)
    for y in range(60, 74):
        t = (y - 60) / 13.0
        hw = int(round(6.0 + t * 7.5))
        for x in range(64 - hw, 64 + hw + 1):
            if abs(x - 64) == hw or y == 60:
                cv.p(x, y, C("cha", 5 if x <= 64 else 3))
            elif 64 <= y <= 69 and abs(x - 64) <= hw - 2:
                cv.p(x, y, C("glass", 6 if (x + y) % 4 == 0 else 4))
            else:
                cv.p(x, y, C("cedar", 5 if x < 64 else 3))

    # Tapered V-Bow Clinker Cedar Hull + Gleaming Brass Stem Spine (y=72..96)
    for y in range(72, 97):
        t = (y - 72) / 24.0
        hw = int(round(13.5 * (1.0 - t * 0.68)))
        for x in range(64 - hw, 64 + hw + 1):
            dx_abs = abs(x - 64)
            if dx_abs <= 1:
                cv.p(x, y, C("cha", 7 if x == 63 else 5))
            elif dx_abs == hw or y == 96:
                cv.p(x, y, C("wood", 0))
            elif y in (73, 74):
                cv.p(x, y, C("cha", 6 if x < 64 else 4))
            elif (y - 72) % 4 == 0:
                cv.p(x, y, C("wood", 2 if x < 64 else 1))
            else:
                plank_t = 5 if x < 61 else (4 if x < 64 else (3 if x < 69 else 2))
                cv.p(x, y, C("cedar", plank_t) if x < 64 else C("wood", plank_t + 1))

    # Glowing Cyan Aether Bow Thruster Core & Brass Nose Propeller Blades
    for y in range(79, 87):
        for x in range(60, 68):
            d = math.hypot(x - 63.5, y - 82.5)
            if 3.1 <= d <= 4.2:
                cv.p(x, y, C("cha", 6 if x < 64 else 3))
            elif d < 3.1:
                cv.p(x, y, C("white", 6) if d < 1.2 else (C("glass", 6) if d < 2.2 else C("teal", 4)))
    # Twin horizontal brass bow-trim vanes flanking lower stem (y=91..92)
    cv.hline(58, 62, 91, C("cha", 6))
    cv.hline(65, 69, 91, C("cha", 4))
    cv.p(63, 97, C("yellow", 5))
    cv.p(64, 97, C("cha", 6))

    # Mooring Bollards & Taut Hemp Hawsers Tying Skiff to Dock Apron
    for bx, side in ((43, -1), (84, 1)):
        cv.rect(bx - 1, 96, bx + 1, 102, C("steel", 1))
        cv.vline(bx, 96, 101, C("steel", 5))
        cv.hline(bx - 2, bx + 2, 96, C("cha", 5))
        sx_tie = 54 if side < 0 else 73
        cv.line(sx_tie, 84, bx, 97, C("straw", 4))
        cv.line(sx_tie, 85, bx, 98, C("straw", 2))

    # Foreground Pier Props: Brass Mechanic Tool Chest (Left) & Banded Cargo Crate + Coil (Right)
    cv.rect(12, 98, 24, 105, C("wood", 0))
    cv.rect(13, 99, 23, 104, C("brick", 4))
    cv.hline(13, 23, 99, C("brick", 6))
    cv.hline(13, 23, 101, C("cha", 5))
    cv.p(18, 101, C("yellow", 5))

    cv.rect(102, 97, 113, 105, C("wood", 0))
    cv.rect(103, 98, 112, 104, C("cedar", 4))
    cv.hline(103, 112, 98, C("cedar", 5))
    cv.line(103, 98, 112, 104, C("cedar", 2))
    cv.rect(96, 101, 101, 105, C("straw", 2))
    cv.hline(97, 100, 102, C("straw", 4))

    # ------------------------------------------------------------------
    # E. Front Barrel-Arch Steel Truss Fascia Overhang (y=26..51)
    # ------------------------------------------------------------------
    for x in range(5, 123):
        drop = arch_drop(x)
        yf_top = int(round(27.0 + drop * 1.02))
        yf_bot = yf_top + 6
        for y in range(yf_top, yf_bot + 1):
            if y == yf_top:
                cv.p(x, y, C("cha", 6 if x < 72 else 4))
            elif y == yf_top + 1:
                cv.p(x, y, C("steel", 6 if x < 68 else 4))
            elif y == yf_bot:
                cv.p(x, y, C("steel", 0))
            else:
                if x % 5 == 0 and y == yf_top + 3:
                    cv.p(x, y, C("cha", 6))
                else:
                    cv.p(x, y, C("steel", 3 if x < 64 else 2))
        cv.darken(x, yf_bot + 1, steps=2, floor_idx=0)
        cv.darken(x, yf_bot + 2, steps=1, floor_idx=1)

    # ------------------------------------------------------------------
    # F. Framed Guild Signboard (`signSlot`: dx=3, dy=2, w=2, h=1 -> x=48..79, y=32..47)
    #    ZERO TEXT/LETTERS — Crisp Airship Dirigible Hull & Mechanic Wrench Pictogram!
    # ------------------------------------------------------------------
    cv.darken_rect(47, 47, 80, 48, steps=2, floor_idx=0)
    # Heavy iron mounting gussets bolting the sign to the central arch truss
    for my0 in (36, 42):
        cv.rect(46, my0, 47, my0 + 2, C("steel", 4))
        cv.rect(80, my0, 81, my0 + 2, C("steel", 2))

    # Outer & inner brass frame (x=48..79, y=33..46 — strictly inside dx=3..4, dy=2!)
    cv.rect(48, 33, 79, 46, C("cha", 1))
    cv.hline(49, 78, 33, C("cha", 6))
    cv.vline(48, 34, 45, C("cha", 5))
    cv.rect(49, 34, 78, 45, C("cha", 4))
    cv.hline(49, 78, 45, C("cha", 2))
    for y in range(35, 45):
        for x in range(50, 78):
            cv.p(x, y, C("navy", 1 if (x + y) < 95 else 0))
    for rx, ry in ((50, 35), (77, 35), (50, 44), (77, 44)):
        cv.p(rx, ry, C("yellow", 5))

    # Pictogram Left (x=52..67, y=36..43): Crisp Side-Profile Sky Airship Hull + Gondola
    cv.p(52, 36, C("red", 4))
    cv.p(53, 37, C("red", 4))
    cv.p(52, 41, C("red", 3))
    cv.p(53, 40, C("red", 3))
    cv.hline(56, 64, 37, C("white", 6))
    cv.hline(54, 66, 38, C("white", 6))
    cv.hline(53, 67, 39, C("cha", 6))
    cv.hline(54, 66, 40, C("coolwhite", 4))
    cv.hline(56, 64, 41, C("coolwhite", 2))
    cv.p(67, 38, C("white", 5))
    cv.p(67, 40, C("coolwhite", 3))
    for px_dot in (57, 60, 63):
        cv.p(px_dot, 38, C("teal", 5))
    cv.p(55, 42, C("yellow", 5))
    cv.hline(58, 63, 42, C("cha", 5))
    cv.hline(59, 62, 43, C("cha", 7))

    # Pictogram Right (x=69..76, y=36..43): Crisp Diagonal Open-Jaw Mechanic Wrench
    for step in range(5):
        wx, wy = 69 + step, 43 - step
        cv.p(wx, wy, C("steel", 6))
        cv.p(wx + 1, wy, C("steel", 4))
    cv.hline(73, 75, 36, C("white", 6))
    cv.p(72, 37, C("steel", 6))
    cv.p(72, 38, C("steel", 5))
    cv.p(76, 38, C("steel", 5))
    cv.p(76, 39, C("steel", 4))
    cv.hline(74, 75, 40, C("steel", 4))
    cv.p(74, 37, C("navy", 0))
    cv.p(75, 37, C("navy", 0))
    cv.p(75, 38, C("navy", 0))

    return cv


# ==============================================================================
# 2. si-f18-bld-beacon-lighthouse.png (5x8 tiles = 80x128px)
#    Cloud-Edge Aether Lighthouse Tower
# ==============================================================================
def build_beacon_lighthouse() -> Canvas:
    """5x8 (80x128px) Cloud-Edge Aether Lighthouse Tower.

    Architectural Breakdown (~320 lines):
    - Brass lightning-rod & celestial wind-vane spire crowning an oxidized-bronze
      & brass ribbed octagonal cupola dome (y=1..25) with dormer vent lucarnes.
    - Glazed octagonal lantern housing (y=26..43) cradling a blazing cyan-gold
      crystal Fresnel lens + refracted side beams + 3/4 projecting brass
      observation gallery & stone corbels (y=40..53).
    - Tapered white cloud-marble octagonal shaft (y=51..108) sculpted into 3 distinct
      lit/front/shadowed facets with celeste-slate & brass belt courses, carved
      brass sky-anchor relief, and arched lancet windows.
    - Battered granite octagonal base plinth, twin brass beacon bollards, coiled
      anchor chain, south arched cedar-brass portal, and 3-step semicircular stairs
      centered on dx=2 (x=32..47).
    """
    cv = Canvas(80, 128)

    # ------------------------------------------------------------------
    # A. 2-Tone Opaque Ground Contact Shadow (y=116..126)
    # ------------------------------------------------------------------
    cv.ground_shadow_ellipse(40.0, 121.0, 31.5, 5.2)

    # ------------------------------------------------------------------
    # B. Brass Aether Spire & Oxidized-Bronze Ribbed Octagonal Cupola (y=1..25)
    # ------------------------------------------------------------------
    cv.vline(40, 1, 10, C("cha", 2))
    cv.vline(39, 2, 10, C("cha", 7))
    cv.p(39, 1, C("glass", 6))
    cv.p(40, 2, C("teal", 5))
    # Horizontal brass wind-vane arrow & tail fin (y=4..6)
    cv.hline(33, 46, 5, C("cha", 6))
    cv.hline(34, 45, 6, C("cha", 2))
    cv.p(32, 5, C("yellow", 5))
    cv.p(33, 4, C("yellow", 5))
    cv.p(33, 6, C("cha", 5))
    cv.rect(44, 4, 46, 6, C("cha", 5))
    cv.vline(46, 4, 6, C("cha", 2))
    # Brass cupola collar ring (y=9..10)
    cv.hline(36, 43, 9, C("cha", 6))
    cv.hline(35, 44, 10, C("cha", 3))

    # 3/4 Octagonal Ribbed Dome (y=11..23)
    for y in range(11, 24):
        t = (y - 11) / 12.0
        hw = int(round(4.5 + math.sin(t * math.pi * 0.52) * 12.0))
        x_left = 40 - hw
        x_right = 39 + hw
        span = max(1, x_right - x_left)
        for x in range(x_left, x_right + 1):
            u = (x - x_left) / float(span)
            on_rib = (
                x in (x_left, x_right)
                or abs(u - 0.28) < (0.7 / max(6, span))
                or abs(u - 0.72) < (0.7 / max(6, span))
            )
            if x == x_right:
                cv.p(x, y, C("cha", 1))
            elif x == x_left:
                cv.p(x, y, C("cha", 4))
            elif on_rib:
                cv.p(x, y, C("cha", 6 if u < 0.5 else 4))
            else:
                if u < 0.28:
                    cv.p(x, y, C("teal", 5 if t < 0.55 else 4))
                elif u < 0.72:
                    # Horizontal copper seam on dome middle
                    if y in (16, 20):
                        cv.p(x, y, C("moss", 2))
                    else:
                        cv.p(
                            x,
                            y,
                            C("moss", 4 if (u < 0.48 and t < 0.5) else 3),
                        )
                else:
                    cv.p(x, y, C("moss", 2 if t < 0.6 else 1))

    # Tiny Brass Cupola Vent Lucarnes on Dome Flanks (y=17..21)
    cv.rect(28, 18, 30, 21, C("cha", 5))
    cv.p(29, 19, C("ink", 1))
    cv.rect(49, 18, 51, 21, C("cha", 3))
    cv.p(50, 19, C("ink", 0))

    # Cupola Brass Eaves Cornice Ring (x=21..58, y=23..25)
    cv.hline(22, 57, 23, C("cha", 6))
    cv.hline(21, 58, 24, C("cha", 4))
    cv.hline(22, 57, 25, C("cha", 1))

    # ------------------------------------------------------------------
    # C. Glazed Lantern Room & Blazing Cyan-Gold Crystal Lens (y=26..43)
    # ------------------------------------------------------------------
    for y in range(26, 44):
        for x in range(25, 55):
            # Side glass panes with refracted cyan beacon streaks
            beam_band = 33 <= y <= 36
            if x < 32:
                cv.p(
                    x,
                    y,
                    C("glass", 5 if beam_band else (3 if (x + y) % 5 == 0 else 2)),
                )
            elif x > 47:
                cv.p(x, y, C("glass", 4 if beam_band else 1))
            else:
                cv.p(x, y, C("glass", 2))

    # Blazing Cyan-Gold Fresnel Crystal Lens Assembly (center 39.5, 34.5)
    for y in range(27, 43):
        for x in range(28, 52):
            dx = x - 39.5
            dy = (y - 34.5) * 1.05
            d = math.hypot(dx, dy)
            if d <= 2.3:
                cv.p(x, y, C("white", 6) if d <= 1.3 else C("yellow", 5))
            elif d <= 4.1:
                cv.p(
                    x,
                    y,
                    C("orange", 5) if (x + y) % 2 == 0 else C("yellow", 5),
                )
            elif d <= 6.2:
                cv.p(
                    x,
                    y,
                    C("glass", 6) if abs(dx) > abs(dy) else C("teal", 5),
                )
            elif d <= 8.3:
                if abs(y - 34.5) <= 1.6 or abs(x - 39.5) <= 1.2:
                    cv.p(x, y, C("glass", 6))
                elif (int(d * 2) % 2) == 0:
                    cv.p(x, y, C("teal", 4))
                else:
                    cv.p(x, y, C("glass", 4))

    # Brass Gimbal Pedestal under Crystal Lens (y=41..43)
    cv.hline(35, 44, 41, C("cha", 6))
    cv.hline(33, 46, 42, C("cha", 4))
    cv.hline(32, 47, 43, C("cha", 2))

    # Octagonal Lantern Brass Mullion Posts & Transom Bar (y=26..43)
    for mx, m_tone in (
        (25, 5),
        (26, 3),
        (32, 6),
        (39, 5),
        (47, 4),
        (53, 3),
        (54, 1),
    ):
        cv.vline(mx, 26, 43, C("cha", m_tone))
    cv.hline(25, 54, 26, C("cha", 4))
    cv.hline(25, 54, 34, C("cha", 5))

    # ------------------------------------------------------------------
    # D. Projecting 3/4 Brass Observation Gallery & Stone Corbels (y=39..53)
    # ------------------------------------------------------------------
    cv.hline(19, 60, 44, C("steel", 5))
    cv.hline(18, 61, 45, C("steel", 4))
    cv.hline(18, 61, 46, C("cha", 5))
    cv.hline(18, 61, 47, C("cha", 2))

    # Ornate Brass Gallery Railing with crisp top contour
    cv.hline(18, 61, 40, C("cha", 6))
    cv.hline(18, 61, 41, C("cha", 3))
    for rx in range(18, 62, 3):
        tone = 6 if rx < 36 else (5 if rx < 48 else 3)
        cv.vline(rx, 41, 45, C("cha", tone))
    cv.vline(61, 40, 47, C("cha", 1))
    for fx in (18, 30, 49, 61):
        cv.p(fx, 39, C("cha", 5 if fx < 50 else 3))

    # Carved Stone & Bronze Corbel Brackets Supporting Gallery Deck (y=48..52)
    cv.hline(20, 59, 48, C("stone", 5))
    cv.hline(21, 58, 49, C("stone", 3))
    cv.hline(22, 57, 50, C("stone", 1))
    for cx_b in (23, 29, 36, 43, 50, 56):
        bt = 5 if cx_b < 40 else 3
        cv.vline(cx_b, 48, 52, C("cha", bt))
        cv.p(cx_b + 1, 48, C("cha", max(1, bt - 2)))
        cv.p(cx_b, 53, C("cha", max(1, bt - 2)))

    # ------------------------------------------------------------------
    # E. Tapered White Cloud-Marble Octagonal Tower Shaft (y=51..108)
    # ------------------------------------------------------------------
    for y in range(51, 109):
        t = (y - 51) / 57.0
        hw = int(round(16.5 + t * 9.0))
        xl = 40 - hw
        xr = 39 + hw
        span = xr - xl
        x_q1 = xl + int(round(span * 0.26))
        x_q2 = xl + int(round(span * 0.74))

        course = (y - 51) // 6
        is_hjoint = ((y - 51) % 6) == 0 and y > 52
        stagger = (course % 2) * 5
        under_shadow = 2 if y <= 52 else (1 if y == 53 else 0)

        in_belt = (70 <= y <= 72) or (89 <= y <= 91)
        belt_dy = (y - 70) if (70 <= y <= 72) else (y - 89)

        for x in range(xl, xr + 1):
            if x == xl:
                cv.p(x, y, C("stone", 2))
                continue
            if x == xr:
                cv.p(x, y, C("stone", 0))
                continue

            if in_belt:
                f_shift = 1 if x < x_q1 else (0 if x <= x_q2 else -1)
                if belt_dy == 0:
                    cv.p(x, y, C("cha", max(2, 6 + f_shift)))
                elif belt_dy == 1:
                    cv.p(x, y, C("tile", max(1, 4 + f_shift)))
                else:
                    cv.p(x, y, C("tile", max(0, 2 + f_shift)))
                continue

            if x in (x_q1, x_q2):
                qt = 6 if x == x_q1 else 2
                if course % 2 == 0:
                    cv.p(x, y, C("white", max(1, qt - under_shadow)))
                else:
                    cv.p(
                        x,
                        y,
                        C("stone", max(1, (4 if x == x_q1 else 2) - under_shadow)),
                    )
                continue

            is_vjoint = ((x + stagger) % 10) == 0
            n = _hnoise(x // 3, course, 43)
            var = 1 if (n > 218 and not is_hjoint) else (-1 if n < 28 else 0)

            if x < x_q1:
                bt = max(2, 6 - under_shadow + min(0, var))
                cv.p(x, y, C("white", bt - 2 if (is_hjoint or is_vjoint) else bt))
            elif x <= x_q2:
                bt = max(2, 5 - under_shadow + var)
                if is_hjoint or is_vjoint:
                    cv.p(x, y, C("white", max(1, bt - 2)))
                else:
                    cv.p(
                        x,
                        y,
                        C("white", min(6, bt))
                        if (course + x) % 5 != 0
                        else C("cream", min(6, bt)),
                    )
            else:
                bt = max(1, 3 - under_shadow + var)
                if is_hjoint or is_vjoint:
                    cv.p(x, y, C("coolwhite", max(0, bt - 1)))
                else:
                    cv.p(x, y, C("coolwhite", min(4, bt)))

    # Carved Brass Winged Sky-Crest Medallion on Upper Belt Course (x=35..44, y=69..73)
    cv.hline(35, 44, 70, C("cha", 6))
    cv.hline(36, 43, 71, C("yellow", 5))
    cv.rect(38, 69, 41, 73, C("cha", 5))
    cv.rect(39, 70, 40, 72, C("glass", 6))

    # Upper & Middle Arched Lancet Windows on Front Face
    draw_arched_paned_window(cv, 36, 56, 43, 66, warm_lit=False, sill_brass=True)
    cv.p(39, 60, C("glass", 6))
    cv.p(40, 61, C("teal", 5))

    draw_arched_paned_window(cv, 36, 76, 43, 86, warm_lit=True, sill_brass=True)

    # Oblique Slit Windows on Sunlit Left & Shadowed Right Faces
    for sy0, lx0, rx0 in ((61, 24, 53), (79, 21, 56)):
        cv.rect(lx0, sy0, lx0 + 2, sy0 + 5, C("stone", 2))
        cv.vline(lx0 + 1, sy0 + 1, sy0 + 4, C("glass", 5))
        cv.rect(rx0, sy0, rx0 + 2, sy0 + 5, C("stone", 1))
        cv.vline(rx0 + 1, sy0 + 1, sy0 + 4, C("glass", 2))

    # ------------------------------------------------------------------
    # F. Battered Granite Octagonal Base Plinth & South Arched Door (y=95..125)
    # ------------------------------------------------------------------
    for y in range(108, 122):
        pad = (y - 108) // 4
        xl, xr = 12 - pad, 67 + pad
        x_q1 = xl + int((xr - xl) * 0.25)
        x_q2 = xl + int((xr - xl) * 0.75)
        for x in range(xl, xr + 1):
            if y == 108:
                cv.p(x, y, C("white", 6 if x < x_q2 else 3))
            elif x in (xl, xr) or y == 121:
                cv.p(x, y, C("stone", 0))
            elif y in (113, 118) or (x + (4 if y > 113 else 0)) % 9 == 0:
                cv.p(x, y, C("stone", 2 if x < x_q2 else 1))
            else:
                st = 5 if x < x_q1 else (4 if x <= x_q2 else 2)
                cv.p(x, y, C("stone", st))

    # Grand South Arched Portal (centered on dx=2 -> x=28..51, y=95..120)
    arch_cx = 39.5
    for y in range(95, 121):
        for x in range(28, 52):
            if y < 105:
                d = math.hypot((x - arch_cx) * 0.96, (y - 105.0) * 1.05)
                if d > 11.6:
                    continue
                if d >= 8.6:
                    ang = math.atan2(y - 105.0, x - arch_cx)
                    joint = (
                        abs(((ang + math.pi) * 4.5) - round((ang + math.pi) * 4.5))
                        < 0.12
                    )
                    is_key = abs(x - arch_cx) <= 1.8 and y <= 98
                    if d >= 10.7 or joint:
                        cv.p(x, y, C("stone", 2))
                    elif is_key:
                        cv.p(x, y, C("cha", 6))
                    else:
                        cv.p(x, y, C("white", 6 if x < 40 else 4))
                    continue
                if d >= 7.5:
                    cv.p(x, y, C("wood", 0))
                    continue
            else:
                if x in (28, 51):
                    cv.p(x, y, C("stone", 2))
                    continue
                if x in (29, 30, 49, 50):
                    cv.p(x, y, C("white", 5 if x < 40 else 3))
                    continue
                if x in (31, 48):
                    cv.p(x, y, C("wood", 0))
                    continue

            # Crisp Vertical-Grain Cedar & Brass-Studded Double Door (x=32..47 -> dx=2!)
            if y == 120 or (x in (39, 40) and y >= 107):
                cv.p(x, y, C("wood", 1))
            elif (x - 32) % 3 == 0:
                cv.p(x, y, C("wood", 2))
            else:
                grain = _hnoise(x, y // 4, 91)
                base_c = 5 if x < 40 else 4
                if grain < 45:
                    cv.p(x, y, C("wood", base_c - 1))
                else:
                    cv.p(x, y, C("cedar", base_c if grain > 120 else base_c - 1))

    # Glowing Cyan Porthole Oculus + Forged Brass Strap Hinges & Ring Handles
    for y in range(101, 107):
        for x in range(37, 43):
            d = math.hypot(x - 39.5, y - 103.5)
            if 1.9 <= d <= 2.9:
                cv.p(x, y, C("cha", 6))
            elif d < 1.9:
                cv.p(x, y, C("glass", 6 if x <= 39 else 4))
    for hy in (110, 116):
        cv.hline(32, 37, hy, C("cha", 5))
        cv.hline(42, 47, hy, C("cha", 4))
    cv.p(37, 113, C("yellow", 5))
    cv.p(42, 113, C("yellow", 5))

    # Flanking Brass Beacon Bollard Lanterns & Heavy Sky-Anchor Prop on Plinth Wings
    for bx in (16, 63):
        cv.rect(bx - 1, 113, bx + 1, 121, C("cha", 2))
        cv.vline(bx, 113, 120, C("cha", 5))
        cv.rect(bx - 1, 109, bx + 1, 112, C("cha", 4))
        cv.p(bx, 110, C("yellow", 5))
        cv.p(bx, 111, C("orange", 5))
        cv.hline(bx - 2, bx + 2, 108, C("cha", 6))

    # Coiled mooring hawser beside left bollard (x=20..25, y=117..121)
    cv.rect(20, 118, 25, 121, C("straw", 2))
    cv.hline(21, 24, 119, C("straw", 4))

    # 3-Step Semicircular Ashlar Threshold Stairs Centered on dx=2 (x=24..55, y=120..125)
    steps = [
        (28, 51, 120, 121, 6),
        (26, 53, 122, 123, 5),
        (24, 55, 124, 125, 4),
    ]
    for sx0, sx1, sy0, sy1, top_t in steps:
        cv.hline(sx0, sx1, sy0, C("white", top_t))
        cv.hline(sx0, sx1, sy1, C("stone", 1))
        cv.p(sx0, sy0, C("stone", 2))
        cv.p(sx1, sy0, C("stone", 1))
        for jx in range(sx0 + 6, sx1 - 3, 7):
            cv.p(jx, sy0, C("stone", 3))

    return cv


# ==============================================================================
# 3. si-f18-bld-cartographer-hall.png (6x6 tiles = 96x96px)
#    Sky-Chart & Compass Guildhouse + Compass Rose & Rolled Map Pictogram
# ==============================================================================
def build_cartographer_hall() -> Canvas:
    """6x6 (96x96px) Sky-Chart & Compass Guildhouse.

    Architectural Breakdown (~330 lines):
    - Celeste-blue scalloped slate hipped roof (y=15..42) crowned by a crisp-contoured
      rooftop Brass Wind-Rose Armillary Globe & cardinal pointers (y=1..18),
      plus a brass astrolabe skylight hatch on the sunlit roof slope.
    - Two-story cream & white sky-ashlar guild facade with fluted celeste-stone
      pilasters, upper arched scholar windows, 1F cartographer's globe & scroll
      showcase window (left), and outdoor sky-route bulletin stand + brass spyglass (right).
    - Framed central guild signboard (`signSlot`: dx=2, dy=3, w=2, h=1 -> x=32..63, y=48..63)
      bearing a crisp ZERO-TEXT Pictogram: 8-Point Brass Compass Rose + Rolled Sky-Map Scroll.
    - Carved stone portico & raised-panel double cedar guild doors centered on dx=2..3.
    """
    cv = Canvas(96, 96)

    # ------------------------------------------------------------------
    # A. 2-Tone Opaque Ground Contact Shadow (y=86..94)
    # ------------------------------------------------------------------
    cv.ground_shadow_ellipse(48.0, 90.0, 42.5, 4.6)

    # ------------------------------------------------------------------
    # B. Celeste Slate 3/4 Hipped Roof (x=4..91, y=15..42)
    # ------------------------------------------------------------------
    for y in range(15, 41):
        t = (y - 15) / 25.0
        xl = int(round(27.0 - t * 23.0))
        xr = int(round(68.0 + t * 23.0))
        hip_l = int(round(27.0 - t * 17.0))
        hip_r = int(round(68.0 + t * 17.0))

        row_idx = (y - 15) // 4
        in_row_y = (y - 15) % 4
        stagger = (row_idx % 2) * 3

        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                cv.p(x, y, C("tile", 1 if x == xl else 0))
                continue
            if x == hip_l:
                cv.p(x, y, C("cha", 5))
                continue
            if x == hip_r:
                cv.p(x, y, C("cha", 3))
                continue

            sx = (x + stagger) % 6
            is_overlap = (in_row_y == 3 and sx in (1, 2, 3, 4)) or (
                in_row_y == 2 and sx in (0, 5)
            )
            is_vseam = sx == 0 and in_row_y < 3

            if x < hip_l:
                bt = 5 if t < 0.6 else 4
                cv.p(
                    x,
                    y,
                    C("tile", max(2, bt - (1 if (is_overlap or is_vseam) else 0))),
                )
            elif x <= hip_r:
                sun_bias = 1 if (x < 46 and t < 0.52) else 0
                bt = 4 + sun_bias
                if is_overlap:
                    cv.p(x, y, C("tile", 2))
                elif is_vseam:
                    cv.p(x, y, C("kawara", 3))
                else:
                    n = _hnoise(x // 4, row_idx, 61)
                    if n > 214:
                        cv.p(x, y, C("tile", min(6, bt + 1)))
                    elif n < 34:
                        cv.p(x, y, C("kawara", 4))
                    else:
                        cv.p(x, y, C("tile", bt))
            else:
                bt = 2 if t < 0.65 else 1
                cv.p(x, y, C("tile", max(0, bt - (1 if is_overlap else 0))))

    # Brass Ridge Cresting & Hip Finials (x=26..69, y=14..16)
    cv.hline(26, 69, 15, C("cha", 6))
    cv.hline(27, 68, 16, C("cha", 3))
    for rx in range(28, 69, 5):
        cv.p(rx, 14, C("cha", 5 if rx < 50 else 4))

    # Left Roof Brass Astrolabe Skylight Hatch (x=18..28, y=24..33)
    for y in range(24, 34):
        for x in range(18, 29):
            if x in (18, 28) or y in (24, 33):
                cv.p(x, y, C("cha", 6 if (x == 18 or y == 24) else 2))
            elif x == 23 or y == 28:
                cv.p(x, y, C("cha", 4))
            else:
                cv.p(x, y, C("glass", 6 if (x + y) % 4 == 0 else 4))

    # Molded Celeste & Brass Eaves Fascia Cornice (x=4..91, y=40..42)
    cv.hline(4, 91, 40, C("cha", 6))
    cv.hline(4, 91, 41, C("tile", 5))
    cv.hline(5, 90, 42, C("tile", 0))

    # ------------------------------------------------------------------
    # C. Crisp-Contoured Rooftop Brass Wind-Rose Armillary Globe (x=36..59, y=1..18)
    # ------------------------------------------------------------------
    cv.rect(41, 15, 54, 18, C("stone", 1))
    cv.rect(42, 15, 53, 17, C("white", 5))
    cv.hline(40, 55, 14, C("cha", 6))
    cv.vline(47, 12, 14, C("cha", 6))
    cv.vline(48, 12, 14, C("cha", 2))

    # Cardinal W/E brass wind-rose arrows with dark underside for crisp contrast!
    cv.hline(36, 59, 8, C("cha", 6))
    cv.hline(37, 58, 9, C("cha", 2))
    cv.p(36, 7, C("cha", 5))
    cv.p(59, 7, C("cha", 4))

    # Celestial Celeste Globe + Intersecting Brass Armillary Rings (center 47.5, 7.5)
    for y in range(1, 14):
        for x in range(41, 55):
            dx = x - 47.5
            dy = y - 7.5
            d = math.hypot(dx, dy)
            if d > 6.1:
                continue
            # Crisp dark-bronze outer rim so it pops against BOTH white and dark backgrounds!
            if d >= 5.25:
                cv.p(x, y, C("cha", 2 if (dx < 0 and dy < 0) else 1))
                continue
            on_inner_ring = 4.25 <= d < 5.25
            on_equator = abs(dy + dx * 0.35) <= 0.80
            on_axis = abs(dx - dy * 0.25) <= 0.65 and d >= 3.0
            if on_inner_ring or on_equator or on_axis:
                cv.p(
                    x,
                    y,
                    C("yellow", 5)
                    if (dx < -0.5 and dy < -0.5)
                    else C("cha", 6 if dx < 1 else 4),
                )
            else:
                if dx < -1.0 and dy < -1.0:
                    cv.p(x, y, C("glass", 6))
                elif (int(dx + 6) + int(dy + 6)) % 3 == 0:
                    cv.p(x, y, C("teal", 4 if dx < 1 else 3))
                else:
                    cv.p(x, y, C("blue", 4 if dx < 1 else 2))

    # Top north-star pointer finial with crisp bronze contour
    cv.p(47, 0, C("cha", 3))
    cv.p(48, 0, C("cha", 2))
    cv.p(47, 1, C("yellow", 5))
    cv.p(48, 1, C("cha", 5))

    # ------------------------------------------------------------------
    # D. Two-Story Guildhouse Sky-Ashlar Facade (x=8..87, y=43..88)
    # ------------------------------------------------------------------
    draw_ashlar_wall(
        cv, 9, 43, 86, 85, ramp="cream", base_tone=5, course_h=6, block_w=11, seed=29
    )
    cv.darken_rect(9, 43, 86, 44, steps=2, floor_idx=1)

    # Fluted Celeste-Stone Corner & Bay Pilasters
    for px0, px1, lit in (
        (8, 11, True),
        (30, 32, True),
        (63, 65, False),
        (84, 87, False),
    ):
        for y in range(43, 86):
            if px0 == 8:
                cv.p(px0, y, C("tile", 1))
            if px1 == 87:
                cv.p(px1, y, C("tile", 0))
            for x in range(
                px0 + (1 if px0 == 8 else 0), px1 + (0 if px1 == 87 else 1)
            ):
                t = (5 if x == px0 + 1 else 4) if lit else (3 if x == px0 else 2)
                if y in (45, 62, 84):
                    cv.p(x, y, C("cha", 5 if lit else 3))
                else:
                    cv.p(x, y, C("tile", t))

    # Inter-story carved cornice belt (y=61..63)
    cv.hline(8, 87, 61, C("white", 6))
    cv.hline(8, 87, 62, C("cha", 5))
    cv.hline(8, 87, 63, C("stone", 2))

    # Upper Story Arched Guild Study Windows (Left x=14..27, Right x=68..81, y=46..58)
    draw_arched_paned_window(cv, 14, 46, 27, 58, warm_lit=True, sill_brass=True)
    draw_arched_paned_window(cv, 68, 46, 81, 58, warm_lit=True, sill_brass=True)

    # ------------------------------------------------------------------
    # E. Framed Guild Signboard (`signSlot`: dx=2, dy=3, w=2, h=1 -> x=32..63, y=48..63)
    #    ZERO TEXT/LETTERS — Crisp 8-Point Compass Rose & Rolled Sky-Map Pictogram!
    # ------------------------------------------------------------------
    cv.darken_rect(32, 60, 63, 61, steps=2, floor_idx=1)
    cv.rect(32, 48, 63, 60, C("cha", 1))
    cv.hline(33, 62, 48, C("cha", 6))
    cv.vline(32, 49, 59, C("cha", 5))
    cv.rect(33, 49, 62, 59, C("cha", 4))
    cv.hline(33, 62, 59, C("cha", 2))
    for y in range(50, 59):
        for x in range(34, 62):
            cv.p(x, y, C("navy", 1 if (x + y) < 100 else 0))
    for rx, ry in ((34, 50), (61, 50), (34, 58), (61, 58)):
        cv.p(rx, ry, C("yellow", 5))

    # Pictogram Left (center 41, 54): 8-Point Brass & Gold Compass Rose
    ccx, ccy = 41, 54
    for dx_r, dy_r in ((-3, -2), (3, -2), (-3, 2), (3, 2)):
        cv.p(ccx + dx_r, ccy + dy_r, C("cha", 4))
    for sx, sy in (
        (-2, -2),
        (2, -2),
        (-2, 2),
        (2, 2),
        (-1, -1),
        (1, -1),
        (-1, 1),
        (1, 1),
    ):
        cv.p(ccx + sx, ccy + sy, C("cha", 6 if (sx < 0 or sy < 0) else 4))
    for d_step in range(1, 5):
        if ccy - d_step >= 50:
            cv.p(ccx, ccy - d_step, C("yellow", 5))
        if ccy + d_step <= 58:
            cv.p(ccx, ccy + d_step, C("orange", 5 if d_step < 3 else 4))
        cv.p(ccx - d_step, ccy, C("yellow", 5))
        cv.p(ccx + d_step, ccy, C("orange", 5 if d_step < 3 else 4))
    cv.p(ccx, ccy, C("glass", 6))

    # Pictogram Right (x=48..60, y=50..58): Unfurled Parchment Sky-Map Scroll
    cv.p(48, 51, C("cha", 6))
    cv.p(60, 51, C("cha", 5))
    cv.hline(49, 59, 50, C("cream", 6))
    cv.hline(49, 59, 51, C("yellow", 4))
    cv.rect(50, 52, 58, 56, C("yellow", 5))
    cv.vline(58, 52, 56, C("yellow", 3))
    # Dotted sky-island route & miniature island silhouette on map
    cv.p(51, 55, C("teal", 3))
    cv.p(52, 55, C("blue", 3))
    cv.p(53, 54, C("blue", 3))
    cv.p(55, 53, C("blue", 3))
    cv.p(56, 53, C("red", 4))
    cv.p(57, 54, C("red", 3))
    cv.p(52, 53, C("teal", 4))
    cv.p(53, 52, C("teal", 3))
    cv.p(48, 57, C("cha", 6))
    cv.p(60, 57, C("cha", 4))
    cv.hline(49, 59, 57, C("yellow", 5))
    cv.hline(49, 59, 58, C("yellow", 3))

    # ------------------------------------------------------------------
    # F. Ground-Floor Guild Entrance, Chart Showcase & Outdoor Map Board (y=64..91)
    # ------------------------------------------------------------------
    for y in range(83, 90):
        for x in range(7, 89):
            if y == 83:
                cv.p(x, y, C("white", 6 if x < 55 else 4))
            elif x in (7, 88) or y == 89:
                cv.p(x, y, C("stone", 0))
            elif (x % 9 == 0) or y == 86:
                cv.p(x, y, C("stone", 2))
            else:
                cv.p(x, y, C("stone", 4 if x < 52 else 3))

    # Left 1F Cartographer Showcase Window (x=13..28, y=66..81): Globe, Astrolabe & Scrolls
    cv.rect(13, 66, 28, 81, C("wood", 1))
    cv.hline(12, 29, 65, C("cha", 5))
    cv.rect(14, 67, 27, 79, C("orange", 2))
    cv.rect(15, 68, 26, 75, C("orange", 4))
    cv.rect(16, 69, 25, 72, C("yellow", 5))
    # Hanging brass ring astrolabe at top-right of showcase
    cv.vline(24, 68, 69, C("cha", 4))
    cv.rect(23, 70, 25, 72, C("cha", 6))
    cv.p(24, 71, C("yellow", 5))
    # Miniature teal sky-globe in brass cradle on display shelf
    cv.rect(16, 73, 19, 76, C("teal", 4))
    cv.p(17, 73, C("glass", 6))
    cv.hline(16, 19, 77, C("cha", 6))
    # Cubby of rolled parchment sky-charts
    cv.rect(21, 74, 26, 78, C("wood", 2))
    for sx_c in (22, 24, 25):
        cv.vline(sx_c, 74, 77, C("cream", 6 if sx_c != 24 else 4))
    cv.hline(14, 27, 78, C("cedar", 4))
    cv.hline(12, 29, 81, C("white", 6))
    cv.hline(12, 29, 82, C("stone", 2))

    # Potted Sky-Laurel Shrub at Left Plinth Corner (x=9..14, y=80..89)
    cv.rect(10, 84, 14, 89, C("cha", 2))
    cv.rect(11, 85, 13, 88, C("cha", 5))
    for fx, fy, ft in ((10, 82, 4), (12, 80, 6), (14, 82, 3), (11, 83, 5), (13, 83, 4)):
        cv.p(fx, fy, C("foliage", ft))

    # Right 1F Outdoor Sky-Route Bulletin Board & Brass Spyglass Tripod (x=67..83, y=65..89)
    cv.hline(66, 83, 65, C("cha", 5))
    cv.hline(66, 83, 66, C("cedar", 5))
    cv.rect(67, 67, 82, 79, C("wood", 1))
    cv.rect(68, 68, 81, 78, C("tile", 1))
    cv.rect(69, 69, 74, 75, C("cream", 6))
    cv.p(71, 69, C("red", 4))
    cv.hline(70, 73, 71, C("blue", 4))
    cv.hline(70, 72, 73, C("teal", 4))
    cv.rect(76, 70, 80, 76, C("yellow", 5))
    cv.p(78, 70, C("red", 3))
    cv.hline(77, 79, 73, C("teal", 3))

    # Brass Spyglass Telescope on Tripod at Right Foreground (x=75..83, y=79..89)
    cv.line(79, 82, 76, 89, C("cha", 4))
    cv.line(79, 82, 82, 89, C("cha", 2))
    cv.vline(79, 82, 89, C("cha", 5))
    cv.line(75, 81, 82, 79, C("cha", 6))
    cv.line(75, 82, 82, 80, C("cha", 3))
    cv.p(83, 79, C("glass", 6))

    # Central Carved Stone Portico & Raised-Panel Guild Doors (centered on dx=2..3 -> x=35..60)
    cv.rect(35, 64, 60, 87, C("white", 5))
    cv.vline(35, 64, 87, C("stone", 2))
    cv.vline(60, 64, 87, C("stone", 1))
    cv.hline(34, 61, 64, C("white", 6))
    cv.hline(35, 60, 65, C("cha", 5))

    # Double Raised-Panel Cedar & Brass Guild Doors (x=38..57, y=67..86)
    cv.rect(38, 67, 57, 86, C("wood", 0))
    for lx0, lx1, is_left in ((39, 47, True), (48, 56, False)):
        cv.rect(lx0, 68, lx1, 85, C("wood", 2 if is_left else 1))
        # Upper glazed cyan-sky transom pane
        cv.rect(lx0 + 2, 69, lx1 - 2, 74, C("glass", 5 if is_left else 4))
        cv.p(lx0 + 2, 69, C("glass", 6))
        cv.p(lx0 + 3, 70, C("glass", 6))
        # Lower beveled raised cedar panel (clean architectural carpentry, zero noisy dots!)
        cv.rect(lx0 + 1, 77, lx1 - 1, 84, C("cedar", 4 if is_left else 3))
        cv.hline(lx0 + 1, lx1 - 1, 77, C("cedar", 6 if is_left else 5))
        cv.vline(lx0 + 1, 77, 84, C("cedar", 5 if is_left else 4))
        cv.hline(lx0 + 2, lx1 - 1, 84, C("wood", 1))
    # Brass door ring handles & lockplates
    cv.vline(46, 75, 77, C("cha", 5))
    cv.vline(49, 75, 77, C("cha", 4))
    cv.p(46, 76, C("yellow", 5))
    cv.p(49, 76, C("yellow", 5))

    # Flanking Brass Lantern Sconces on Portico Piers (x=33 & x=62, y=70)
    draw_brass_sconce(cv, 33, 70, cyan_aether=False)
    draw_brass_sconce(cv, 62, 70, cyan_aether=False)

    # 2-Step Wide Marble Entrance Stairs Centered on dx=2..3 (x=32..63, y=87..90)
    cv.hline(34, 61, 87, C("white", 6))
    cv.hline(34, 61, 88, C("stone", 2))
    cv.hline(32, 63, 89, C("white", 5))
    cv.hline(32, 63, 90, C("stone", 1))
    for jx in (40, 48, 55):
        cv.p(jx, 87, C("stone", 3))
        cv.p(jx, 89, C("stone", 2))

    return cv


# ==============================================================================
# 4. si-f18-bld-wind-cottage-b.png (5x5 tiles = 80x80px)
#    Terraced Cloud-Weaver Residence
# ==============================================================================
def build_wind_cottage_b() -> Canvas:
    """5x5 (80x80px) Terraced Cloud-Weaver Residence.

    Architectural Breakdown (~310 lines):
    - Split-level terraced roof: celeste-slate pitched roof with stone chimney,
      terracotta pot, and 3/4 gabled dormer window on the left (x=4..52, y=2..37),
      paired with a recessed wooden rooftop weaving terrace on the right (x=49..75, y=8..36)
      featuring a rooftop weaver's access hatch and a fluttering drying cloud-silk line
      (crisp-contoured pearl-white, rose-blossom, and celeste-cyan silks with hem fringes!).
    - Warm honey-cedar horizontal clapboard upper facade + coursed white sky-limestone
      lower masonry wall (authentic two-tone residence architecture).
    - Shuttered weaver's windows with flowerbox, wooden spinning wheel & yarn basket,
      potted cloud-fern, hooded vertical-plank cedar door, and 3 terraced stone steps
      centered on dx=2 (x=32..47).
    """
    cv = Canvas(80, 80)

    # ------------------------------------------------------------------
    # A. 2-Tone Opaque Ground Contact Shadow (y=70..78)
    # ------------------------------------------------------------------
    cv.ground_shadow_ellipse(40.0, 74.0, 35.5, 4.3)

    # ------------------------------------------------------------------
    # B. Left Celeste-Slate Pitched Roof + Stone Chimney + Dormer (x=4..52, y=2..37)
    # ------------------------------------------------------------------
    for y in range(8, 36):
        t = (y - 8) / 27.0
        xl = int(round(10.0 - t * 6.0))
        xr = int(round(47.0 + t * 5.0))
        row_i = (y - 8) // 4
        sub_y = (y - 8) % 4
        stag = (row_i % 2) * 3
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                cv.p(x, y, C("wood", 1))
                continue
            if x in (xl + 1, xr - 1):
                cv.p(x, y, C("cedar", 5 if x == xl + 1 else 3))
                continue
            sx = (x + stag) % 6
            if sub_y == 3:
                cv.p(x, y, C("rooftile", 2))
            elif sx == 0 and sub_y < 3:
                cv.p(x, y, C("rooftile", 3))
            else:
                sun = 1 if (x < 32 and t < 0.55) else 0
                n = _hnoise(x // 3, row_i, 73)
                bt = 4 + sun + (1 if n > 212 else (-1 if n < 34 else 0))
                cv.p(x, y, C("rooftile", max(2, min(6, bt))))

    # Cedar & Brass Roof Ridge Beam (x=10..47, y=6..8)
    cv.hline(10, 47, 7, C("cedar", 6))
    cv.hline(10, 47, 8, C("cedar", 4))
    cv.p(10, 6, C("cha", 6))
    cv.p(47, 6, C("cha", 5))

    # Left Sky-Stone Chimney Stack & Terracotta Pot (x=10..18, y=2..15)
    cv.rect(11, 5, 17, 15, C("stone", 1))
    for y in range(5, 15):
        for x in range(12, 17):
            if y in (8, 12):
                cv.p(x, y, C("stone", 2))
            else:
                cv.p(x, y, C("white", 5 if x < 15 else 3))
    cv.hline(10, 18, 4, C("white", 6))
    cv.hline(10, 18, 5, C("stone", 3))
    cv.vline(10, 4, 5, C("stone", 2))
    cv.vline(18, 4, 5, C("stone", 1))
    cv.rect(13, 2, 15, 3, C("brick", 5))
    cv.vline(15, 2, 3, C("brick", 3))

    # 3/4 Gabled Dormer Window on Left Roof Slope (x=21..37, y=13..30)
    cv.darken_rect(37, 18, 39, 31, steps=2, floor_idx=1)
    for dy in range(0, 8):
        y = 13 + dy
        dxl = 29 - dy - 1
        dxr = 29 + dy + 1
        for x in range(dxl, dxr + 1):
            if x in (dxl, dxr):
                cv.p(x, y, C("cedar", 6 if x == dxl else 3))
            elif y <= 14:
                cv.p(x, y, C("cha", 6))
            else:
                cv.p(x, y, C("tile", 5 if x < 29 else 3))
    cv.rect(23, 20, 35, 30, C("cedar", 4))
    cv.vline(23, 20, 30, C("wood", 1))
    cv.vline(35, 20, 30, C("wood", 0))
    cv.rect(25, 21, 33, 28, C("wood", 1))
    cv.rect(26, 22, 32, 27, C("orange", 4))
    cv.rect(27, 22, 31, 25, C("yellow", 5))
    cv.vline(29, 21, 28, C("wood", 1))
    cv.hline(25, 33, 25, C("wood", 1))
    cv.hline(22, 36, 29, C("white", 6))
    cv.hline(22, 36, 30, C("stone", 2))

    # Left Roof Overhanging Cedar Eaves Cornice (x=4..52, y=35..37)
    cv.hline(4, 52, 35, C("cedar", 6))
    cv.hline(4, 52, 36, C("cedar", 3))
    cv.hline(5, 52, 37, C("wood", 0))

    # ------------------------------------------------------------------
    # C. Right Rooftop Weaving Terrace & Drying Cloud-Silk Line (x=49..75, y=8..36)
    # ------------------------------------------------------------------
    # North back parapet rail & small attic half-door connecting roof to terrace (y=16..28)
    cv.hline(49, 74, 17, C("cedar", 5))
    cv.hline(49, 74, 18, C("wood", 2))
    cv.rect(49, 17, 52, 27, C("wood", 1))
    cv.rect(50, 18, 51, 26, C("cedar", 4))

    # 3/4 Wooden Terrace Deck Floor (x=50..74, y=19..34)
    for y in range(19, 35):
        for x in range(50, 75):
            if y == 19 or x == 74:
                cv.p(x, y, C("wood", 1))
            elif (y - 19) % 3 == 0:
                cv.p(x, y, C("floorwood", 2))
            else:
                cv.p(x, y, C("floorwood", 4 if x < 64 else 3))

    # Low White-Stone & Cedar Terrace Parapet Balustrade (x=50..75, y=29..36)
    cv.hline(50, 75, 29, C("cedar", 6))
    cv.hline(50, 75, 30, C("cedar", 3))
    for bx in range(51, 75, 3):
        cv.vline(bx, 31, 34, C("white", 5 if bx < 65 else 3))
    cv.hline(50, 75, 34, C("white", 5))
    cv.hline(50, 75, 35, C("stone", 3))
    cv.hline(50, 75, 36, C("stone", 1))

    # Twin Turned Cedar Clothesline Posts & Taut Cord (x=52 & x=73, y=8..29)
    for px_p in (52, 73):
        cv.vline(px_p, 9, 29, C("cedar", 5))
        cv.vline(px_p + 1, 9, 29, C("wood", 2))
        cv.p(px_p, 8, C("cha", 6))
        cv.p(px_p + 1, 8, C("cha", 3))
    for x in range(53, 73):
        sag = 1 if 58 <= x <= 67 else 0
        cv.p(x, 10 + sag, C("straw", 3))
        cv.p(x, 11 + sag, C("straw", 5))

    # Three Billowing Dyed Cloud-Silk Cloths with Crisp Material Contours & Tassel Fringes!
    # 1) Luminous Pearl-White Cloud-Silk (x=54..59, y=11..23)
    for y in range(11, 23):
        sway = 1 if y >= 18 else 0
        xl_s, xr_s = 54 + sway, 59 + sway
        for x in range(xl_s, xr_s + 1):
            if y == 11:
                cv.p(x, y, C("coolwhite", 2))
            elif x == xl_s:
                cv.p(x, y, C("coolwhite", 2))
            elif x == xr_s or y == 22:
                cv.p(x, y, C("coolwhite", 1))
            else:
                cv.p(x, y, C("white", 6 if (x + y) % 3 != 0 else 5))
    for fx_t in (55, 57, 59):
        cv.p(fx_t, 23, C("coolwhite", 3))

    # 2) Rose-Blossom Dyed Silk (x=61..65, y=12..24)
    for y in range(12, 24):
        sway = 1 if y >= 19 else 0
        xl_s, xr_s = 61 + sway, 65 + sway
        for x in range(xl_s, xr_s + 1):
            if y == 12 or x == xl_s:
                cv.p(x, y, C("pink", 2))
            elif y == 23 or x == xr_s:
                cv.p(x, y, C("pink", 1))
            else:
                cv.p(x, y, C("pink", 5 if x == xl_s + 1 else 4))
    for fx_t in (62, 64, 66):
        cv.p(fx_t, 24, C("pink", 3))

    # 3) Celeste Sky-Cyan Silk (x=67..71, y=11..22)
    for y in range(11, 22):
        sway = 1 if y >= 17 else 0
        xl_s, xr_s = 67 + sway, 71 + sway
        for x in range(xl_s, xr_s + 1):
            if y == 11 or x == xl_s:
                cv.p(x, y, C("teal", 2))
            elif y == 21 or x == xr_s:
                cv.p(x, y, C("teal", 1))
            else:
                cv.p(x, y, C("glass", 6 if x == xl_s + 1 else 5))
    for fx_t in (68, 70, 72):
        cv.p(fx_t, 22, C("teal", 3))

    # Wooden clothespins along drying line
    for pin_x in (55, 58, 62, 64, 68, 70):
        cv.p(pin_x, 10, C("cha", 5))

    # Wicker Basket of Dyed Yarn Skeins on Rooftop Terrace (x=54..60, y=25..28)
    cv.rect(54, 26, 60, 28, C("cha", 4))
    cv.hline(54, 60, 28, C("cha", 2))
    cv.hline(55, 56, 25, C("pink", 4))
    cv.hline(57, 59, 25, C("glass", 6))

    # ------------------------------------------------------------------
    # D. Two-Tone Cottage Facade: Warm Honey-Cedar Upper + White Stone Lower (x=7..73, y=37..72)
    # ------------------------------------------------------------------
    # Smooth, Cohesive Warm Honey-Cedar Horizontal Lap Siding (y=37..52)
    for y in range(37, 53):
        board_row = (y - 37) // 4
        board_y = (y - 37) % 4
        for x in range(8, 73):
            sun = 1 if x < 48 else 0
            if board_y == 3:
                cv.p(x, y, C("wood", 2 if sun else 1))
            elif board_y == 0:
                cv.p(x, y, C("cedar", 6 if sun else 5))
            else:
                # Subtle horizontal woodgrain variation along honey-cedar planks
                n = _hnoise(x // 6, board_row * 2 + board_y, 57)
                if n > 185:
                    cv.p(x, y, C("cha", 6 if sun else 5))
                elif n < 50:
                    cv.p(x, y, C("cedar", 3 if sun else 2))
                else:
                    cv.p(x, y, C("cedar", 5 if sun else 4))

    cv.darken_rect(8, 37, 72, 38, steps=2, floor_idx=1)

    # Molded Cedar Waist-Timber Belt Separating Upper Cedar & Lower White Stone (y=52..54)
    cv.hline(7, 73, 52, C("cedar", 6))
    cv.hline(7, 73, 53, C("wood", 3))
    cv.hline(7, 73, 54, C("stone", 2))

    # Lower Band (y=55..71): Coursed White Cloud-Stone Masonry + Rusticated Quoins
    draw_ashlar_wall(
        cv, 8, 55, 72, 71, ramp="white", base_tone=5, course_h=5, block_w=9, seed=89
    )

    # Sturdy Timber Corner Posts (Upper) & White/Stone Corner Quoins (Lower)
    for x_post, lit in (
        (7, True),
        (8, True),
        (50, True),
        (72, False),
        (73, False),
    ):
        for y in range(37, 53):
            if x_post in (7, 73):
                cv.p(x_post, y, C("wood", 1 if lit else 0))
            else:
                cv.p(x_post, y, C("wood", 4 if lit else 2))
    for y in range(55, 72):
        q_wide = ((y - 55) // 5) % 2 == 0
        for qx in range(7, 10 + (1 if q_wide else 0)):
            cv.p(qx, y, C("stone", 2) if qx == 7 else C("white", 6))
        for qx in range(70 - (1 if q_wide else 0), 74):
            cv.p(qx, y, C("stone", 0) if qx == 73 else C("stone", 4))

    # Stone Foundation Plinth (x=6..74, y=70..72)
    cv.hline(6, 74, 70, C("stone", 5))
    cv.hline(6, 74, 71, C("stone", 4))
    cv.hline(6, 74, 72, C("stone", 1))

    # ------------------------------------------------------------------
    # E. Shuttered Cottage Windows, Flowerbox & Weaver's Porch Props
    # ------------------------------------------------------------------
    # Left Cozy Window (x=14..23, y=42..51) with Celeste Louvered Shutters
    cv.rect(11, 43, 13, 51, C("teal", 3))
    cv.vline(11, 43, 51, C("teal", 1))
    cv.rect(24, 43, 26, 51, C("teal", 2))
    cv.vline(26, 43, 51, C("teal", 0))
    draw_arched_paned_window(cv, 14, 42, 23, 51, warm_lit=True, sill_brass=False)

    # Right Weaver's Window (x=56..66, y=41..50) + Cascading Flowerbox
    cv.rect(53, 42, 55, 50, C("teal", 3))
    cv.vline(53, 42, 50, C("teal", 1))
    cv.rect(67, 42, 69, 50, C("teal", 2))
    cv.vline(69, 42, 50, C("teal", 0))
    draw_arched_paned_window(cv, 56, 41, 66, 50, warm_lit=True, sill_brass=False)

    cv.rect(54, 51, 68, 54, C("wood", 1))
    cv.hline(55, 67, 52, C("cedar", 5))
    cv.hline(55, 67, 53, C("cedar", 3))
    for fx in range(54, 69):
        cv.p(fx, 50, C("foliage", 5 if fx % 2 == 0 else 3))
        if fx % 3 == 1:
            cv.p(fx, 49, C("pink", 5))
        elif fx % 3 == 2:
            cv.p(fx, 49, C("yellow", 5))

    # Foreground Left Prop: Spoked Wooden Spinning Wheel & Dyed Yarn Basket (x=10..26, y=60..72)
    for y in range(61, 70):
        for x in range(11, 20):
            d = math.hypot(x - 15.0, y - 65.0)
            if 3.2 <= d <= 4.3:
                cv.p(x, y, C("cedar", 5 if x < 16 else 3))
            elif d < 3.2 and (x == 15 or y == 65 or abs(x - 15) == abs(y - 65)):
                cv.p(x, y, C("wood", 3))
    cv.p(15, 65, C("cha", 6))
    cv.line(13, 69, 11, 72, C("wood", 2))
    cv.line(17, 69, 19, 72, C("wood", 1))

    cv.rect(20, 68, 26, 72, C("wood", 1))
    cv.rect(21, 69, 25, 71, C("cha", 5))
    cv.hline(21, 23, 67, C("white", 6))
    cv.hline(23, 25, 67, C("pink", 4))
    cv.p(22, 66, C("glass", 6))

    # Foreground Right Prop: Glazed Sky-Ceramic Planter Pot & Cloud-Fern (x=57..63, y=63..72)
    cv.rect(57, 67, 63, 72, C("tile", 1))
    cv.rect(58, 68, 62, 71, C("tile", 4))
    cv.hline(57, 63, 67, C("white", 6))
    for fx, fy, ft in (
        (58, 65, 5),
        (60, 63, 6),
        (62, 65, 4),
        (57, 66, 4),
        (63, 66, 3),
        (60, 65, 5),
    ):
        cv.p(fx, fy, C("foliage", ft))
        cv.p(fx, fy + 1, C("foliage", max(2, ft - 2)))

    # ------------------------------------------------------------------
    # F. Hooded South Cottage Door & Terraced Stone Steps (centered on dx=2 -> x=32..47)
    # ------------------------------------------------------------------
    for dy in range(0, 5):
        y = 45 + dy
        xl = 32 - dy
        xr = 47 + dy
        for x in range(xl, xr + 1):
            if y == 49:
                cv.p(x, y, C("wood", 0))
            elif x in (xl, xr):
                cv.p(x, y, C("cedar", 6 if x == xl else 3))
            else:
                cv.p(x, y, C("rooftile", 5 if x < 40 else 3))
    cv.vline(30, 50, 53, C("wood", 2))
    cv.vline(49, 50, 53, C("wood", 1))
    draw_brass_sconce(cv, 30, 56, cyan_aether=False)

    # Clean Vertical-Plank Honey-Cedar Cottage Door + Iron Strap Hinges (x=32..47, y=50..70)
    cv.rect(32, 50, 47, 70, C("white", 5))
    cv.vline(32, 50, 70, C("stone", 2))
    cv.vline(47, 50, 70, C("stone", 1))
    cv.rect(34, 51, 45, 70, C("wood", 0))
    for y in range(52, 70):
        for x in range(35, 45):
            if (x - 35) % 3 == 0:
                cv.p(x, y, C("wood", 2))
            else:
                g = _hnoise(x, y // 4, 107)
                bt = 5 if x < 40 else 4
                cv.p(x, y, C("cedar", bt if g > 80 else bt - 1))

    # Forged iron strap hinges & diamond warm-lit window in upper cottage door
    for hy in (60, 67):
        cv.hline(35, 39, hy, C("steel", 2))
    for dx_w, dy_w in (
        (0, -2),
        (-1, -1),
        (0, -1),
        (1, -1),
        (-2, 0),
        (-1, 0),
        (0, 0),
        (1, 0),
        (2, 0),
        (-1, 1),
        (0, 1),
        (1, 1),
        (0, 2),
    ):
        if abs(dx_w) + abs(dy_w) == 2:
            cv.p(40 + dx_w, 55 + dy_w, C("wood", 1))
        else:
            cv.p(40 + dx_w, 55 + dy_w, C("yellow", 5 if dy_w <= 0 else 4))
    cv.p(43, 62, C("yellow", 5))
    cv.p(43, 63, C("cha", 4))

    # 3-Tier Terraced Flagstone Steps + Low Stone Cheek-Walls (x=28..51, y=68..75)
    for cx0, cx1, lit in ((28, 30, True), (49, 51, False)):
        cv.rect(cx0, 69, cx1, 75, C("stone", 1))
        cv.rect(
            cx0 + (0 if not lit else 1),
            69,
            cx1 - (1 if not lit else 0),
            74,
            C("white", 5 if lit else 3),
        )
        cv.hline(cx0, cx1, 68, C("white", 6 if lit else 4))

    for idx_s, (sy0, top_r) in enumerate(((70, 6), (72, 5), (74, 4))):
        sx0 = 31 - idx_s
        sx1 = 48 + idx_s
        cv.hline(sx0, sx1, sy0, C("white", top_r))
        cv.hline(sx0, sx1, sy0 + 1, C("stone", 2 - min(1, idx_s)))
        for jx in (36, 42):
            cv.p(jx + (idx_s % 2), sy0, C("stone", 3))

    return cv


# ==============================================================================
# CLI Entrypoint — Tempfile Staging + Strict Palette/Alpha/Zero-Black Verification
# ==============================================================================
BUILDERS = [
    ("si-f18-bld-airship-hangar-bay.png", build_airship_hangar_bay, (128, 112)),
    ("si-f18-bld-beacon-lighthouse.png", build_beacon_lighthouse, (80, 128)),
    ("si-f18-bld-cartographer-hall.png", build_cartographer_hall, (96, 96)),
    ("si-f18-bld-wind-cottage-b.png", build_wind_cottage_b, (80, 80)),
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help="Destination directory for verified 1x PNGs",
    )
    ap.add_argument(
        "--preview-4x-dir",
        type=Path,
        default=None,
        help="Optional directory to emit 4x NEAREST preview PNGs for visual inspection",
    )
    args = ap.parse_args()

    out_dir: Path = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)

    with tempfile.TemporaryDirectory(prefix="ogv2_f04_sky_") as tmp_str:
        stage_dir = Path(tmp_str)
        staged_ok: list[tuple[Path, str]] = []

        for filename, builder, expected_size in BUILDERS:
            cv = builder()
            assert (cv.w, cv.h) == expected_size, (
                f"{filename}: {(cv.w, cv.h)} != {expected_size}"
            )
            stage_path = stage_dir / filename
            cv.save(stage_path)

            rep = verify_sprite(stage_path, allowed, forbid_pure_black=True)
            status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
            print(
                f"[{status}] {filename:36s} {rep.width:3d}x{rep.height:<3d} "
                f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"black={rep.pure_black_pixels}"
            )
            if (
                not rep.ok
                or rep.palette_violations > 0
                or rep.alpha_violations > 0
                or rep.pure_black_pixels > 0
            ):
                return 1
            staged_ok.append((stage_path, filename))

        for stage_path, filename in staged_ok:
            dst = out_dir / filename
            shutil.copy2(stage_path, dst)
            if args.preview_4x_dir is not None:
                pdir = args.preview_4x_dir.resolve()
                pdir.mkdir(parents=True, exist_ok=True)
                im = Image.open(dst).convert("RGBA")
                im4 = im.resize(
                    (im.width * 4, im.height * 4), Image.Resampling.NEAREST
                )
                im4.save(pdir / filename, format="PNG")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
