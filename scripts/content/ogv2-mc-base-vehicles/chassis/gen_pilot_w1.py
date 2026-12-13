#!/usr/bin/env python3
"""Strict 1-Pass Type C Orthographic 3/4 Vehicle Pilot Generator (Sedan & Box Truck).

Generates:
  - after/mc-veh-sedan-a.png (80x48, 5x3 tiles, facing right)
  - after/mc-veh-truck-a.png (96x48, 6x3 tiles, facing right)
  - after/mc-veh-sedan-a_4x.png (320x192)
  - after/mc-veh-truck-a_4x.png (384x192)

Verifies pv==0, av==0, pure_black==0 against fable-city.json via objectgen_v2.palette.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/c68b3411-c74f-4228-9fc4-72252a106bff/"
    "scratch/pilot_type_c/after"
)


def load_ramps(path: Path) -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)


def build_sedan(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """80x48 (5x3) compact Korean silver/cool-slate sedan in Type C Ortho 3/4 facing right."""
    cv = Canvas(80, 48)
    kuro = R["kuro"]
    navy = R["navy"]
    steel = R["steel"]
    kawara = R["kawara"]
    cw = R["coolwhite"]
    white = R["white"]
    glass = R["glass"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]

    # 1. Grounded opaque contact shadow (y=39..43, alpha=255, zero semi-transparency)
    cv.hline(13, 67, 39, kuro[0])
    cv.hline(11, 68, 40, kuro[0])
    cv.hline(10, 69, 41, kuro[0])
    cv.set(10, 41, navy[0])
    cv.set(69, 41, navy[0])
    cv.hline(12, 68, 42, kuro[0])
    cv.set(12, 42, kuro[1])
    cv.set(68, 42, kuro[1])
    cv.hline(15, 65, 43, kuro[0])
    cv.set(15, 43, navy[0])
    cv.set(16, 43, kuro[1])
    cv.set(64, 43, kuro[1])
    cv.set(65, 43, navy[0])

    # 2. Broad 3/4 Roof Crown (y=15..22, x=23..50) + Sharkfin Antenna
    # Sharkfin antenna on rear roof
    cv.set(26, 14, kawara[1])
    cv.set(25, 15, kawara[1])
    cv.set(26, 15, cw[4])
    cv.set(27, 15, kawara[2])

    # Strictly horizontal north roof edge (y=15)
    cv.hline(24, 49, 15, kawara[1])
    cv.set(23, 16, kawara[1])
    cv.set(50, 16, kawara[1])

    # Sunlit horizontal roof top sheet metal (y=16..21)
    cv.hline(24, 49, 16, cw[5])
    cv.hline(23, 50, 17, cw[4])
    cv.hline(23, 50, 18, cw[4])
    cv.hline(23, 50, 19, cw[3])
    cv.hline(23, 50, 20, cw[3])
    # Subtle longitudinal roof drip-molding seam at y=21 right above bright south eave
    cv.hline(23, 50, 21, cw[2])
    # Strictly horizontal bright south roof eave (y=22)
    cv.hline(23, 50, 22, cw[5])

    # Recessed dark-tinted sunroof inside the 3/4 roof plane (x=33..45, y=17..20)
    cv.hline(33, 45, 17, kawara[2])
    cv.vline(33, 18, 20, kawara[3])
    cv.vline(45, 18, 20, kawara[3])
    cv.rect(34, 18, 44, 20, glass[1])
    cv.hline(34, 44, 18, glass[0])
    # Diagonal pale-cyan sky glint on sunroof glass
    for dx in range(3):
        cv.set(37 + dx, 20 - dx, glass[5])
        cv.set(38 + dx, 20 - dx, glass[3])
        cv.set(41 + dx, 20 - dx, glass[2])

    # 3. Rear 3/4 Backlight Glass (x=18..22, y=16..22) + Sunlit 3/4 Trunk Deck (x=11..20, y=21..26)
    # Rear backlight top-visible glass plane sloping in clean profile on left of roof
    rear_glass_top = [(22, 16), (21, 17), (20, 18), (19, 19), (19, 20), (18, 21)]
    for gx, gy in rear_glass_top:
        cv.set(gx, gy, kawara[1])
        if gy + 1 <= 22:
            cv.vline(gx, gy + 1, 22, glass[1])
    cv.vline(22, 17, 21, glass[2])
    cv.vline(21, 18, 22, glass[2])
    # Sky glint on 3/4 rear glass
    cv.set(21, 18, glass[5])
    cv.set(20, 19, glass[5])
    cv.set(20, 20, glass[4])

    # C-pillar separating rear backlight from side window
    for step, px_x in enumerate(range(23, 19, -1)):
        py = 22 + step
        cv.set(px_x, py, cw[5])
        cv.set(px_x + 1, py, cw[3])

    # Sunlit horizontal 3/4 trunk deck (x=11..19, y=21..26)
    cv.hline(13, 18, 21, kawara[1])  # strictly horizontal trunk north outline
    cv.set(11, 22, kawara[1])
    cv.set(12, 22, kawara[1])
    cv.hline(13, 19, 22, cw[5])
    cv.set(11, 23, kawara[1])
    cv.hline(12, 19, 23, cw[4])
    cv.set(10, 24, kawara[1])
    cv.hline(11, 19, 24, cw[4])
    cv.set(10, 25, kawara[1])
    cv.hline(11, 19, 25, cw[3])
    # Subtle trunk lid panel seam
    cv.hline(13, 18, 23, cw[3])
    # Crisp horizontal south trunk deck highlight lip (y=26)
    cv.set(10, 26, kawara[1])
    cv.hline(11, 20, 26, cw[5])

    # 4. Front 3/4 Windshield Band (x=50..56, y=16..26) + Sunlit 3/4 Hood Top (x=56..68, y=21..27)
    # Front windshield north profile edge (clean 0-skew profile slope)
    ws_north = [(51, 16), (52, 17), (53, 18), (54, 19), (55, 20), (56, 21)]
    for wx, wy in ws_north:
        cv.set(wx, wy, kawara[1])
    # Fill 3/4 top-visible windshield glass band between north edge and A-pillar
    for wx in range(51, 57):
        y_top = 16 + (wx - 51) + 1
        y_bot = min(26, 22 + (wx - 50))
        if y_top <= y_bot:
            cv.vline(wx, y_top, y_bot, glass[1])
    # Diagonal sky reflection across 3/4 front windshield
    for wx, wy in [(51, 18), (52, 19), (53, 20), (54, 21), (54, 22)]:
        cv.set(wx, wy, glass[6])
        cv.set(wx, wy + 1, glass[4])
    # Dark wiper cowl line at base of windshield (x=55..56)
    cv.vline(56, 22, 26, kuro[1])
    cv.set(55, 25, kuro[1])
    cv.set(55, 26, kuro[1])

    # Crisp silver A-pillar sloping down-right from roof eave (50,22) to beltline (55,27)
    for step in range(6):
        ax = 50 + step
        ay = 22 + step
        cv.set(ax, ay, cw[5])
        if step < 5:
            cv.set(ax, ay + 1, cw[3])

    # Broad Sunlit Horizontal 3/4 Hood Top Plane (x=56..68, y=21..27)
    cv.hline(56, 64, 21, kawara[1])  # strictly horizontal north hood edge!
    cv.set(65, 22, kawara[1])
    cv.set(66, 22, kawara[1])
    cv.hline(57, 64, 22, cw[5])
    cv.set(67, 23, kawara[1])
    cv.hline(57, 66, 23, cw[4])
    cv.hline(58, 63, 23, cw[5])  # sunlit NW hood crown highlight
    cv.set(68, 24, kawara[1])
    cv.hline(57, 67, 24, cw[4])
    cv.hline(58, 65, 24, cw[3])  # subtle horizontal sculpted hood crease
    cv.set(68, 25, kawara[1])
    cv.hline(57, 67, 25, cw[4])
    cv.set(69, 26, kawara[1])
    cv.hline(56, 68, 26, cw[3])
    # Strictly horizontal south hood-fender crest highlight (y=27) separating top plane from side wall
    cv.set(69, 27, kawara[1])
    cv.hline(56, 68, 27, cw[5])

    # 5. South-Facing Dark-Tinted Side Windows (x=21..53, y=23..27)
    for wy in range(23, 28):
        x_left = 24 - (wy - 23)  # follows C-pillar angle cleanly
        x_right = 49 + (wy - 23)  # follows A-pillar angle cleanly
        base_g = glass[0] if wy <= 24 else (glass[1] if wy <= 26 else glass[2])
        cv.hline(x_left, x_right, wy, base_g)

    # Top dark rubber window channel under roof eave (y=23)
    cv.hline(24, 49, 23, kuro[1])
    # Quarter-window bar (x=25) & B-pillar (x=37)
    cv.vline(25, 23, 27, kuro[1])
    cv.vline(37, 23, 27, kuro[1])
    cv.vline(38, 23, 27, steel[1])

    # Crisp 45-degree pale-cyan sky glints on rear & front side windows
    for d in range(4):
        cv.set(28 + d, 27 - d, glass[5])
        cv.set(29 + d, 27 - d, glass[3])
    for d in range(5):
        cv.set(42 + d, 27 - d, glass[6] if d in (1, 2) else glass[5])
        cv.set(43 + d, 27 - d, glass[4])
    cv.set(46, 27, glass[3])
    cv.set(47, 26, glass[3])

    # 6. Shaded South-Facing Vertical Body Wall (y=27..37, x=10..69)
    # Distinct tonal step: side wall uses shaded cool-slate kawara[2..6] (darker than cw[3..5] top planes!)
    cv.hline(11, 20, 27, kawara[6])
    # Strictly horizontal upper shoulder highlight & chrome beltline (y=28)
    cv.hline(12, 66, 28, kawara[6])
    cv.hline(21, 54, 28, cw[4])  # crisp horizontal lower window chrome/silver molding
    # Sculpted vertical door & fender panels
    cv.hline(11, 67, 29, kawara[5])
    cv.hline(11, 67, 30, kawara[5])
    cv.hline(11, 67, 31, kawara[4])
    cv.hline(11, 67, 32, kawara[4])
    cv.hline(11, 67, 33, kawara[4])
    # Lower horizontal door character highlight & shaded rocker skirt
    cv.hline(11, 67, 34, kawara[3])
    cv.hline(27, 51, 34, kawara[5])  # crisp sculpted lower door light-catcher crease
    cv.hline(11, 67, 35, kawara[3])
    cv.hline(11, 67, 36, kawara[2])
    # Strictly horizontal dark chassis bottom sill (y=37)
    cv.hline(12, 67, 37, kawara[0])

    # Vertical door shutlines
    cv.vline(25, 29, 34, kawara[3])
    cv.vline(37, 29, 36, kawara[2])
    cv.vline(52, 29, 35, kawara[2])

    # Pull door handles (silver bar + recessed dark pocket)
    cv.hline(27, 29, 30, cw[4])
    cv.hline(27, 29, 31, kawara[2])
    cv.hline(39, 41, 30, cw[4])
    cv.hline(39, 41, 31, kawara[2])

    # Side mirror at front corner of driver window (x=50..52, y=26..28)
    cv.hline(50, 52, 26, cw[5])
    cv.hline(50, 52, 27, kawara[5])
    cv.set(52, 27, kuro[1])
    cv.set(51, 28, kuro[1])
    cv.set(50, 28, kawara[3])

    # Left edge: wrap-around LED taillight & sculpted rear bumper (x=10..13, y=27..37)
    cv.vline(10, 27, 36, kawara[0])
    cv.set(10, 27, red[1])
    cv.set(10, 28, red[2])
    cv.hline(11, 13, 27, red[4])
    cv.hline(11, 13, 28, red[3])
    cv.set(11, 28, red[5])
    cv.hline(11, 12, 29, orange[4])  # amber turn indicator strip
    cv.set(13, 29, red[2])
    cv.hline(11, 12, 30, red[2])
    # Rear bumper shelf & lower valence
    cv.hline(11, 14, 32, kawara[6])
    cv.rect(11, 33, 13, 35, kawara[4])
    cv.set(11, 35, red[3])  # rear bumper reflector
    cv.hline(11, 13, 36, kuro[1])
    cv.set(12, 37, steel[5])  # subtle chrome exhaust tip

    # Right edge: crisp projector headlamp & profile front bumper (x=65..69, ZERO isometric skew)
    cv.vline(69, 28, 36, kawara[0])
    cv.set(65, 28, orange[4])  # amber corner marker
    cv.hline(66, 68, 28, white[6])
    cv.hline(66, 68, 29, glass[6])
    cv.set(66, 29, glass[4])
    cv.hline(67, 68, 30, glass[5])
    # Profile front bumper & lower intake
    cv.hline(66, 68, 31, kawara[6])
    cv.hline(66, 68, 32, kawara[4])
    cv.rect(67, 33, 69, 35, kuro[1])  # dark front intake slot in profile
    cv.set(68, 34, yellow[5])  # crisp fog/DRL pinpoint
    cv.hline(66, 68, 36, kawara[3])
    cv.hline(65, 68, 37, kawara[0])

    # 7. Crisp Circular Alloy Wheels in Dark Wheel Arches (centers x=21 & x=57, y=37 -> touching y=41)
    for cx in (21, 57):
        cy = 37
        # Subtle fender arch flare highlight above dark wheelhouse
        cv.hline(cx - 3, cx + 3, 31, kawara[5])
        cv.hline(cx - 3, cx + 3, 32, kawara[2])
        # Recessed 1px dark wheel arch void (kuro[0])
        for dy in range(-4, 1):
            for dx in range(-5, 6):
                if dx * dx + dy * dy <= 26:
                    cv.set(cx + dx, cy + dy, kuro[0])
        # 9x9 circular tire (dx,dy in -4..4, r^2 <= 20 -> touches y=41)
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                r2 = dx * dx + dy * dy
                if r2 <= 20:
                    if dy == 4 or dx == 4:
                        c = kuro[0]
                    elif dy <= -2 and dx <= 1:
                        c = kuro[2]  # upper tire rubber sheen
                    else:
                        c = kuro[1]
                    cv.set(cx + dx, cy + dy, c)
        # 5x5 multi-spoke silver alloy rim (|dx|+|dy| <= 3 and max(|dx|,|dy|) <= 2)
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) + abs(dy) <= 3:
                    cv.set(cx + dx, cy + dy, steel[4])
        # Bright 5-spoke highlights & dark brake recesses
        for sx, sy in [(-1, -1), (0, -2), (-2, 0), (1, -1), (0, 1)]:
            cv.set(cx + sx, cy + sy, cw[5])
        for sx, sy in [(1, 1), (2, 0), (0, 2), (-1, 1)]:
            cv.set(cx + sx, cy + sy, steel[5])
        cv.set(cx - 1, cy - 2, steel[2])
        cv.set(cx + 1, cy + 2, steel[2])
        cv.set(cx, cy, steel[1])  # center hub cap

    return cv.im


def build_truck(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """96x48 (6x3) Korean 2.5t-5t white & cobalt-blue wingbody cargo truck in Type C Ortho 3/4."""
    cv = Canvas(96, 48)
    kuro = R["kuro"]
    navy = R["navy"]
    steel = R["steel"]
    kawara = R["kawara"]
    cw = R["coolwhite"]
    white = R["white"]
    glass = R["glass"]
    blue = R["blue"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]

    # 1. Grounded opaque contact shadow (y=41..45, alpha=255)
    cv.hline(7, 89, 41, kuro[0])
    cv.hline(6, 90, 42, kuro[0])
    cv.hline(6, 90, 43, kuro[0])
    cv.set(6, 43, navy[0])
    cv.set(90, 43, navy[0])
    cv.hline(8, 88, 44, kuro[0])
    cv.set(8, 44, kuro[1])
    cv.set(88, 44, kuro[1])
    cv.hline(12, 85, 45, kuro[0])
    cv.set(12, 45, navy[0])
    cv.set(13, 45, kuro[1])
    cv.set(84, 45, kuro[1])
    cv.set(85, 45, navy[0])

    # 2. Cargo Wingbody Box (x=6..65):
    # 2a. Broad 12px Horizontal 3/4 Roof Top (y=7..18) -> 33.3% of 36px total truck height!
    cv.hline(7, 64, 7, steel[1])  # strictly horizontal north roof outline
    cv.vline(6, 8, 18, steel[1])
    cv.vline(65, 8, 18, steel[1])

    # Sunlit NW-to-SE aluminum/white roof surface (x=7..64, y=8..17)
    for ry in range(8, 18):
        if ry <= 9:
            rc = white[6]
        elif ry <= 11:
            rc = white[5]
        elif ry == 12:
            rc = cw[3]  # center longitudinal wingbody hinge channel
        elif ry == 13:
            rc = white[6]  # sunlit south ridge of wingbody center spine
        elif ry <= 15:
            rc = white[5]
        else:
            rc = cw[4]
        cv.hline(7, 64, ry, rc)

    # Longitudinal roof stiffening ribs
    cv.hline(9, 62, 10, cw[4])
    cv.hline(9, 62, 15, cw[4])

    # Transverse structural panel seams across the 3/4 roof plane
    for sx in (16, 26, 36, 46, 56):
        for ry in range(8, 18):
            cv.set(sx, ry, cw[2] if ry == 12 else cw[3])

    # Bright horizontal south roof cant-rail highlight (y=18)
    cv.hline(7, 64, 18, white[6])

    # Metallic corner castings on all 4 corners of the 3/4 cargo box roof
    for cx0 in (6, 63):
        for cy0 in (7, 17):
            cv.rect(cx0, cy0, cx0 + 2, cy0 + 1, steel[5])
            cv.set(cx0 + 1, cy0, white[6])
    cv.set(6, 7, steel[2])
    cv.set(65, 7, steel[2])
    cv.set(6, 18, red[4])     # rear upper corner red clearance lamp
    cv.set(6, 8, red[3])      # rear north corner marker
    cv.set(65, 18, orange[4])  # front box corner amber marker

    # Darker horizontal bottom lip overhang shadow where roof meets vertical wall (y=19)
    cv.hline(7, 64, 19, cw[0])
    cv.set(6, 19, steel[1])
    cv.set(65, 19, steel[1])

    # 2b. 18px Vertical South-Facing Cargo Wall (y=20..37, x=6..65)
    cv.vline(6, 20, 37, steel[1])
    cv.vline(65, 20, 37, steel[1])

    # Shaded vertical aluminum corrugation ridges (y=20..29): subtle low-contrast step, ZERO black stripes!
    for x in range(7, 65):
        phase = (x - 9) % 3
        if phase == 0:
            col = cw[3]  # subtle lit vertical rib
            top_col = cw[2]
        elif phase == 1:
            col = cw[2]  # mid shaded wall face
            top_col = cw[1]
        else:
            col = cw[1]  # subtle shaded groove
            top_col = kawara[4]
        cv.set(x, 20, top_col)
        cv.vline(x, 21, 29, col)

    # Framing vertical extrusions: rear pillar (x=7..8), center wing post (x=35..36), front pillar (x=63..64)
    for px0 in (7, 35, 63):
        cv.vline(px0, 20, 29, cw[3])
        cv.vline(px0 + 1, 20, 29, cw[1])

    # Sleek cobalt-blue & silver livery stripe along lower third (y=30..34)
    cv.hline(7, 64, 30, cw[4])     # crisp horizontal silver accent pinstripe
    cv.hline(7, 64, 31, blue[4])   # upper bright cobalt band
    cv.hline(7, 64, 32, blue[3])   # core cobalt band
    cv.hline(7, 64, 33, blue[3])
    cv.hline(7, 64, 34, blue[2])   # deep cobalt lower band
    # Dynamic silver-white livery speed-slashes near front of box (x=51..60, y=31..34)
    for row_idx, ry in enumerate(range(31, 35)):
        s1 = 54 - row_idx
        s2 = 58 - row_idx
        cv.set(s1, ry, white[5])
        cv.set(s1 + 1, ry, cw[4])
        cv.set(s2, ry, white[5])
        cv.set(s2 + 1, ry, cw[4])
    # Continue subtle center post seam through livery
    cv.vline(36, 30, 34, blue[1])

    # Bottom aluminum side rub-rail & wing-lock latches (y=35..37)
    cv.hline(7, 64, 35, steel[5])
    cv.hline(7, 64, 36, steel[3])
    cv.hline(6, 65, 37, steel[0])
    for lx in (13, 29, 43, 58):
        cv.hline(lx, lx + 1, 35, white[5])
        cv.hline(lx, lx + 1, 36, steel[1])
    # Tiny amber side marker reflectors along bottom skirt
    cv.set(9, 36, orange[4])
    cv.set(36, 36, orange[4])
    cv.set(62, 36, orange[4])

    # Rear rubber dock bumper, tail/brake lamp cluster & rear mudflap
    cv.vline(5, 35, 37, kuro[1])
    cv.set(6, 38, red[4])
    cv.set(7, 38, red[4])
    cv.set(8, 38, orange[4])
    cv.hline(6, 8, 39, red[1])
    # Black rear mudflap behind rear axle (x=13..14, y=38..41)
    cv.rect(13, 38, 14, 40, kuro[1])
    cv.hline(13, 14, 41, steel[4])

    # Under-body chassis rail, stainless toolbox (x=29..37) & horizontal silver side underrun bar (x=39..64)
    cv.rect(28, 38, 67, 39, kuro[1])
    # Small under-body stainless toolbox (x=29..37, y=37..40)
    cv.rect(29, 37, 37, 40, steel[1])
    cv.rect(30, 38, 36, 39, steel[4])
    cv.hline(30, 36, 38, steel[3])
    cv.hline(32, 34, 39, cw[5])  # toolbox latch

    # Dark fuel tank behind underrun rails (x=42..57, y=37..40)
    cv.rect(42, 37, 57, 40, kuro[1])
    cv.hline(43, 56, 39, steel[2])

    # Horizontal silver side underrun protection bar between wheels (x=39..64, y=38 & y=40)
    cv.vline(40, 37, 40, steel[3])
    cv.vline(52, 37, 40, steel[3])
    cv.vline(63, 37, 40, steel[3])
    cv.hline(39, 64, 38, cw[4])
    cv.hline(39, 64, 40, steel[5])

    # 3. 1-2px Dark Chassis Separation Gap between Box (x=65) and Cab (x=68) -> x=66..67
    # Above y=24: clean open gap (x=66..67 transparent above fairing, dark air-intake snorkel below!)
    cv.vline(66, 25, 39, kuro[0])
    cv.vline(67, 22, 39, kuro[1])
    cv.hline(66, 67, 24, steel[2])  # air intake snorkel cap behind cab

    # 4. Cab (x=68..90):
    # 4a. 3/4 Horizontal Cab Roof (y=12..20) + Aerodynamic White Roof Wind-Deflector Fairing (y=9..17)
    # Fairing smoothly slopes up-left from cab roof (x=81, y=12) toward cargo box roof height (x=68, y=9)
    fairing_top: dict[int, int] = {
        68: 9, 69: 9, 70: 9,
        71: 10, 72: 10, 73: 10,
        74: 11, 75: 11, 76: 11,
        77: 12, 78: 12, 79: 12,
        80: 12, 81: 12, 82: 12, 83: 12, 84: 12,
    }
    cv.vline(68, 10, 20, steel[1])
    for fx, fy_top in fairing_top.items():
        cv.set(fx, fy_top, steel[1])
        # Fill sunlit 3/4 roof & fairing top plane down to y=19
        for ry in range(fy_top + 1, 20):
            if ry <= fy_top + 2:
                c = white[6]
            elif ry <= 16:
                c = white[5]
            elif ry <= 18:
                c = cw[4]
            else:
                c = cw[3]
            cv.set(fx, ry, c)

    # Sculpted aerodynamic deflector rib & shaded lower fairing crease showing 3D form on top of cab roof
    for fx in range(69, 80):
        rib_y = 14 + (fx - 69) // 5
        cv.set(fx, rib_y, cw[3])
        cv.set(fx, rib_y + 1, white[6])
        cv.set(fx, 17, cw[3])  # fairing base seam where deflector sits on horizontal cab roof deck
    # Strictly horizontal bright south cab roof eave (y=20)
    cv.hline(69, 85, 20, white[6])
    cv.set(85, 13, steel[1])
    cv.vline(85, 14, 19, cw[4])

    # 4b. Front 3/4 Windshield Top-Visible Glass Band (x=86..89, y=14..26) — ZERO isometric skew!
    ws_cab_top = {86: 14, 87: 16, 88: 19, 89: 22}
    for wx, wy0 in ws_cab_top.items():
        cv.set(wx, wy0, steel[1])
        if wy0 > 14:
            cv.vline(wx, wy0 - 1, wy0, steel[1])
        cv.vline(wx, wy0 + 1, 26, glass[1])
    # Sky reflection streak across 3/4 truck windshield
    cv.vline(86, 16, 19, glass[6])
    cv.vline(87, 18, 21, glass[5])
    cv.vline(88, 21, 23, glass[4])
    cv.vline(89, 24, 26, kuro[1])  # vertical front wiper profile

    # Crisp white A-pillar sloping cleanly from cab roof eave (85,20) to (88,27)
    for step, (ax, ay) in enumerate([(85, 20), (85, 21), (86, 22), (86, 23), (87, 24), (87, 25), (88, 26), (88, 27)]):
        cv.set(ax, ay, white[5] if step % 2 == 0 else cw[4])

    # 4c. South-Facing Side Cab Wall (y=21..38, x=68..90)
    cv.vline(68, 21, 38, steel[1])
    # Shaded vertical white cab sheet metal (y=21..29) matching shaded cargo box wall
    cv.rect(69, 21, 88, 29, cw[2])
    cv.hline(69, 87, 28, cw[3])  # horizontal door beltline highlight below window

    # Crisp Side Cab Window (x=71..85, y=21..27) with front curb-view dip
    for wx in range(71, 86):
        y_bot = 26 if wx <= 79 else 27
        # Clip against A-pillar on right
        y_top = 21 if wx <= 84 else 22
        cv.set(wx, y_top, kuro[1])
        for wy in range(y_top + 1, y_bot + 1):
            g = glass[0] if wy <= 23 else (glass[1] if wy <= 25 else glass[2])
            cv.set(wx, wy, g)
    cv.vline(71, 21, 26, kuro[1])
    # Angled pale-cyan sky reflections on cab side window
    for d in range(5):
        cv.set(74 + d, 26 - d, glass[6] if d in (1, 2) else glass[5])
        cv.set(75 + d, 26 - d, glass[4])
    for d in range(4):
        cv.set(79 + d, 26 - d, glass[3])

    # Tall Vertical Side Mirror Bracket (x=84..87, y=21..27)
    cv.hline(84, 86, 21, kuro[0])
    cv.hline(85, 86, 27, kuro[0])
    cv.rect(86, 22, 87, 25, kuro[1])
    cv.vline(86, 22, 24, steel[4])  # vertical mirror glass edge glint
    cv.rect(86, 26, 87, 26, kuro[2])  # lower convex spotter mirror

    # Cab door shutlines, handle & amber repeater
    cv.vline(70, 21, 36, cw[1])
    cv.vline(85, 28, 35, cw[1])
    cv.hline(72, 74, 29, kuro[1])
    cv.hline(72, 73, 28, steel[5])  # door handle
    cv.hline(83, 84, 29, orange[4])

    # Cobalt-blue & silver lower cab livery (y=30..34, aligned 100% horizontally with cargo box!)
    cv.hline(69, 88, 30, cw[4])
    cv.hline(69, 88, 31, blue[4])
    cv.hline(69, 88, 32, blue[3])
    cv.hline(69, 88, 33, blue[3])
    cv.hline(69, 88, 34, blue[2])
    cv.vline(70, 30, 34, blue[1])

    # Lower cab skirt & recessed entry footstep pocket (y=35..38)
    cv.rect(69, 35, 88, 37, blue[1])
    cv.hline(69, 88, 38, steel[0])
    # Recessed door entry step behind/ahead of wheel arch (x=70..72, y=36..38)
    cv.rect(70, 36, 72, 38, kuro[0])
    cv.hline(70, 72, 38, steel[5])

    # Right-edge vertical cab nose profile + tall headlamp + heavy steel front bumper (x=88..91)
    cv.vline(90, 27, 34, steel[1])
    cv.hline(88, 89, 28, cw[3])
    # Tall vertical headlamp & upper amber turn indicator (x=88..89, y=29..34)
    cv.rect(88, 29, 89, 30, orange[4])
    cv.set(89, 29, orange[5])
    cv.rect(88, 31, 89, 33, white[6])
    cv.set(88, 32, glass[6])
    cv.set(89, 33, glass[5])
    cv.hline(88, 89, 34, steel[3])

    # Heavy steel front bumper in clean profile (x=87..91, y=35..39)
    cv.hline(87, 90, 35, steel[6])
    cv.rect(87, 36, 90, 37, steel[4])
    cv.hline(87, 90, 37, steel[3])
    cv.vline(91, 35, 38, steel[1])
    cv.set(89, 37, yellow[5])  # front bumper fog lamp
    cv.set(90, 37, yellow[4])
    cv.hline(86, 90, 38, kuro[1])
    cv.hline(86, 89, 39, steel[0])

    # 5. Two Heavy 11x11 Truck Wheels (centers x=21 & x=78, y=37 -> y=32..42, touching ground at y=42!)
    for idx, cx in enumerate((21, 78)):
        cy = 37
        # Molded fender arch lip above wheelhouse
        arch_lip = steel[3] if idx == 0 else blue[2]
        for dx in range(-6, 7):
            for dy in range(-6, 1):
                r2 = dx * dx + dy * dy
                if 32 < r2 <= 42 and cy + dy >= 31:
                    cv.set(cx + dx, cy + dy, arch_lip)
                elif r2 <= 32:
                    cv.set(cx + dx, cy + dy, kuro[0])  # deep recessed wheel arch shadow

        # 11x11 rugged truck tire (dx,dy in -5..5, r^2 <= 29 -> spans -5..+5, touching y=42!)
        for dy in range(-5, 6):
            for dx in range(-5, 6):
                r2 = dx * dx + dy * dy
                if r2 <= 29:
                    if r2 >= 20:
                        # Outer tire tread blocks
                        if dy >= 3 or dx >= 4:
                            c = kuro[0]
                        elif (dx + dy) % 2 == 0 and dy <= -2:
                            c = kuro[3]  # rugged notched top tread lug
                        else:
                            c = kuro[2] if dy <= 0 else kuro[1]
                    else:
                        # Tire sidewall
                        c = kuro[2] if (dy <= -2 and dx <= 1) else kuro[1]
                    cv.set(cx + dx, cy + dy, c)

        # 7x7 silver multi-lug steel truck rim (dx,dy in -3..3, r^2 <= 10)
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                r2 = dx * dx + dy * dy
                if 5 <= r2 <= 10:
                    # Outer steel rim flange
                    if dx + dy <= -2:
                        c = cw[4]
                    elif dx + dy >= 2:
                        c = steel[3]
                    else:
                        c = steel[5]
                    cv.set(cx + dx, cy + dy, c)
                elif 1 <= r2 <= 4:
                    # Deep recessed wheel dish
                    cv.set(cx + dx, cy + dy, steel[2])

        # Multi-lug bolts around axle hub
        for lx, ly in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
            cv.set(cx + lx, cy + ly, cw[5])
        for lx, ly in [(-1, -1), (1, 1)]:
            cv.set(cx + lx, cy + ly, steel[4])
        for lx, ly in [(1, -1), (-1, 1)]:
            cv.set(cx + lx, cy + ly, steel[1])
        # Heavy center axle hub
        cv.set(cx, cy, steel[5] if idx == 0 else steel[3])

    return cv.im


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = load_ramps(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)

    specs = [
        ("mc-veh-sedan-a", build_sedan(ramps), (80, 48)),
        ("mc-veh-truck-a", build_truck(ramps), (96, 48)),
    ]

    for stem, img, expected_size in specs:
        assert img.size == expected_size, f"{stem}: expected {expected_size}, got {img.size}"
        out_1x = OUT_DIR / f"{stem}.png"
        out_4x = OUT_DIR / f"{stem}_4x.png"
        img.save(out_1x)
        img.resize((img.width * 4, img.height * 4), Image.Resampling.NEAREST).save(out_4x)

        rep = verify_sprite(out_1x, allowed_rgb, forbid_pure_black=True)
        print(
            f"{stem}.png: size={rep.width}x{rep.height} opaque={rep.opaque_pixels} "
            f"colors={rep.unique_colors} pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} oklab_dl={rep.oklab_dl_span:.2f} "
            f"adj_dl={rep.adj_oklab_dl:.2f} sha256={rep.pixel_sha256} ok={rep.ok}"
        )
        if not rep.ok or rep.palette_violations or rep.alpha_violations or rep.pure_black_pixels:
            raise SystemExit(f"Verification failed for {stem}: {rep.errors}")


if __name__ == "__main__":
    main()
