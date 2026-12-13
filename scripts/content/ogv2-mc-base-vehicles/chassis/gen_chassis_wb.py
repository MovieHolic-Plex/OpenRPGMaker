#!/usr/bin/env python3
"""Strict 1-Pass Type C Orthographic 3/4 Vehicle Generator — Chassis WB (Taxi & Van).

Generates:
  - after/mc-veh-taxi-b.png    (80x32, 5x2 tiles, facing right — Seoul Orange Taxi)
  - after/mc-veh-taxi-b_4x.png (320x128)
  - after/mc-veh-van-a.png     (80x48, 5x3 tiles, facing right — Korean Commuter Van)
  - after/mc-veh-van-a_4x.png  (320x192)

Exports clean callable builders:
  - draw_taxi(variant="b", canvas_h=32) -> PIL.Image.Image
  - draw_van(variant="a") -> PIL.Image.Image

Verifies pv==0, av==0, pure_black==0 against fable-city.json via objectgen_v2.palette.
"""
from __future__ import annotations

import json
import sys
import tempfile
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

RGBA = tuple[int, int, int, int]


def load_ramps(path: Path = PALETTE_PATH) -> dict[str, list[RGBA]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


RAMPS = load_ramps()


class Canvas:
    def __init__(self, w: int, h: int, y_off: int = 0) -> None:
        self.w = w
        self.h = h
        self.y_off = y_off
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        yy = y + self.y_off
        if 0 <= x < self.w and 0 <= yy < self.h:
            self.px[x, yy] = c

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)


def _draw_wheel(cv: Canvas, cx: int, cy: int, R: dict[str, list[RGBA]]) -> None:
    """Crisp 9x9 circular tire (r^2<=20 -> bottom cy+4) inside 1px dark wheel arch + 5-spoke alloy rim."""
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]

    # Recessed 1px dark wheelhouse arch void above tire
    for dy in range(-4, 1):
        for dx in range(-5, 6):
            if dx * dx + dy * dy <= 26:
                cv.set(cx + dx, cy + dy, kuro[0])

    # 9x9 circular rubber tire (touches cy + 4)
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            if dx * dx + dy * dy <= 20:
                if dy == 4 or dx == 4:
                    c = kuro[0]
                elif dy <= -2 and dx <= 1:
                    c = kuro[2]  # NW upper rubber sheen
                else:
                    c = kuro[1]
                cv.set(cx + dx, cy + dy, c)

    # 5x5 multi-spoke silver alloy rim
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) + abs(dy) <= 3:
                cv.set(cx + dx, cy + dy, steel[4])
    for sx, sy in [(-1, -1), (0, -2), (-2, 0), (1, -1), (0, 1)]:
        cv.set(cx + sx, cy + sy, cw[5])
    for sx, sy in [(1, 1), (2, 0), (0, 2), (-1, 1)]:
        cv.set(cx + sx, cy + sy, steel[5])
    cv.set(cx - 1, cy - 2, steel[2])
    cv.set(cx + 1, cy + 2, steel[2])
    cv.set(cx, cy, steel[1])


def draw_taxi(variant: str = "b", canvas_h: int = 32) -> Image.Image:
    """80x32 (or 80x48 via canvas_h) Seoul City Taxi in True Type C Orthographic 3/4 facing right.

    Variants:
      - "b": Classic Seoul Orange / Warm-Gold Taxi with illuminated cream/yellow TAXI roof cap
             and bold white/dark checkered door band.
      - "a": Deluxe / Silver-Slate Taxi with black & gold checkered door band and amber roof lamp.
    """
    R = RAMPS
    y_off = 0 if canvas_h <= 32 else (canvas_h - 33)
    cv = Canvas(80, canvas_h, y_off=y_off)

    kuro = R["kuro"]
    navy = R["navy"]
    steel = R["steel"]
    kawara = R["kawara"]
    cw = R["coolwhite"]
    white = R["white"]
    cream = R["cream"]
    glass = R["glass"]
    red = R["red"]
    orange = R["orange"]
    rooftile = R["rooftile"]
    yellow = R["yellow"]

    if variant == "a":
        # Cool silver-slate deluxe livery
        out_n = kawara[1]
        out_edge = kawara[0]
        top_hi = cw[5]
        top_mid = cw[4]
        top_shade = cw[3]
        top_seam = cw[2]
        side_hi = kawara[6]
        side_up = kawara[5]
        side_mid = kawara[4]
        side_low = kawara[3]
        side_rocker = kawara[2]
        chk_light = yellow[4]
        chk_dark = kuro[1]
        cap_top = yellow[5]
        cap_face = orange[4]
        cap_low = orange[3]
        cap_tick = kuro[1]
    else:
        # Iconic Seoul Orange / Warm-Gold City Taxi ("꽃담황토색" 해치택시)
        out_n = orange[0]
        out_edge = kuro[0]
        top_hi = orange[5]
        top_mid = orange[4]
        top_shade = rooftile[5]
        top_seam = rooftile[4]
        side_hi = orange[4]
        side_up = orange[3]
        side_mid = rooftile[4]
        side_low = orange[2]
        side_rocker = orange[1]
        chk_light = cream[6]
        chk_dark = kuro[1]
        cap_top = white[6]
        cap_face = yellow[5]
        cap_low = cream[4]
        cap_tick = orange[1]

    # 1. Grounded opaque contact shadow (y=25..29 -> y=40..44 when canvas_h=48)
    cv.hline(13, 67, 25, kuro[0])
    cv.hline(11, 69, 26, kuro[0])
    cv.hline(10, 70, 27, kuro[0])
    cv.set(10, 27, navy[0])
    cv.set(70, 27, navy[0])
    cv.hline(12, 68, 28, kuro[0])
    cv.set(12, 28, kuro[1])
    cv.set(68, 28, kuro[1])
    cv.hline(15, 65, 29, kuro[0])
    cv.set(15, 29, navy[0])
    cv.set(16, 29, kuro[1])
    cv.set(64, 29, kuro[1])
    cv.set(65, 29, navy[0])

    # 2. Sunlit Horizontal 3/4 Roof Plane (y=5..10, x=23..49)
    # Sharkfin radio/GPS antenna on rear roof
    cv.set(25, 4, kuro[1])
    cv.set(25, 5, kuro[2])
    cv.set(26, 5, out_n)

    # Strictly horizontal north roof outline (y=5, 0-degree slope)
    cv.hline(24, 48, 5, out_n)
    cv.set(23, 6, out_n)
    cv.set(49, 6, out_n)

    # Sunlit roof top sheet metal (y=6..9)
    cv.hline(24, 48, 6, top_hi)
    cv.hline(23, 49, 7, top_mid)
    cv.hline(23, 49, 8, top_shade)
    # Longitudinal drip-molding seam at y=9 right above bright south roof eave
    cv.hline(23, 49, 9, top_seam)
    # Strictly horizontal bright south roof eave (y=10)
    cv.hline(23, 49, 10, top_hi)

    # Illuminated TAXI Roof Cap ("갓등") centered on the horizontal 3/4 roof (x=32..43, y=2..7)
    # Dark rubber roof-mount base & cast shadow anchored inside the 3/4 roof plane (y=7..8)
    cv.hline(32, 43, 7, kuro[1])
    cv.hline(33, 42, 8, top_seam)
    # Aerodynamic taxi dome silhouette & glowing cream/yellow sign housing
    cv.hline(34, 41, 2, kuro[1])          # horizontal top outline of TAXI sign
    cv.set(33, 3, kuro[1])
    cv.set(42, 3, kuro[1])
    cv.hline(34, 41, 3, cap_top)          # bright sunlit top crown of TAXI lamp
    cv.vline(32, 4, 6, kuro[1])
    cv.vline(43, 4, 6, kuro[1])
    cv.hline(33, 42, 4, cap_face)         # glowing sign upper row
    cv.hline(33, 42, 5, cap_face)         # glowing sign lower row
    cv.hline(33, 42, 6, cap_low)          # lower sign bezel
    # Crisp micro-lettering ticks ("T A X I" suggestion) inside glowing sign face
    for tx in (35, 37, 39, 41):
        cv.set(tx, 5, cap_tick)
    cv.set(33, 4, cap_top)                # front/rear bevel sheen on sign dome
    cv.set(42, 4, yellow[4])

    # 3. Rear 3/4 Backlight Glass (x=18..22, y=6..12) + Sunlit 3/4 Trunk Deck (x=11..21, y=9..13)
    rear_glass_top = [(22, 6), (21, 7), (20, 8), (19, 9)]
    for gx, gy in rear_glass_top:
        cv.set(gx, gy, out_n)
        cv.vline(gx, gy + 1, 12, glass[1])
    cv.vline(22, 7, 11, glass[2])
    cv.set(21, 8, glass[5])
    cv.set(20, 9, glass[5])
    cv.set(21, 9, glass[3])

    # Sunlit horizontal 3/4 trunk deck (x=11..20, y=9..13)
    cv.hline(13, 18, 9, out_n)            # strictly horizontal trunk north edge
    cv.set(11, 10, out_n)
    cv.set(12, 10, out_n)
    cv.hline(13, 19, 10, top_hi)
    cv.set(10, 11, out_n)
    cv.hline(11, 20, 11, top_mid)
    cv.hline(13, 18, 11, top_seam)        # subtle horizontal trunk lid seam
    cv.set(10, 12, out_n)
    cv.hline(11, 20, 12, top_shade)
    cv.set(10, 13, out_n)
    cv.hline(11, 20, 13, top_hi)          # crisp horizontal south trunk lip highlight

    # C-pillar separating rear backlight from rear side window (drawn cleanly over seam)
    for step in range(4):
        px_x = 23 - step
        py = 10 + step
        cv.set(px_x, py, top_hi)
        cv.set(px_x + 1, py, top_shade)

    # 4. Front 3/4 Windshield Band (x=50..55, y=6..14) + Sunlit 3/4 Hood Top (x=53..68, y=9..14)
    ws_north = [(50, 6), (51, 7), (52, 8), (53, 9), (54, 10)]
    for wx, wy in ws_north:
        cv.set(wx, wy, out_n)
    for wx in range(50, 55):
        y_top = 6 + (wx - 50) + 1
        y_bot = min(14, 10 + (wx - 49))
        if y_top <= y_bot:
            cv.vline(wx, y_top, y_bot, glass[1])
    # Diagonal sky glint across 3/4 front windshield
    for wx, wy in [(50, 8), (51, 9), (52, 10), (53, 11)]:
        cv.set(wx, wy, glass[6])
        cv.set(wx, wy + 1, glass[4])
    # Dark wiper cowl line at base of windshield
    cv.vline(54, 11, 13, kuro[1])
    cv.set(53, 13, kuro[1])

    # Crisp A-pillar sloping down-right from south roof eave (49,10) to beltline (53,14)
    for step in range(5):
        ax = 49 + step
        ay = 10 + step
        cv.set(ax, ay, top_hi)
        if step < 4:
            cv.set(ax, ay + 1, top_shade)

    # Sunlit Horizontal 3/4 Hood Top Plane (x=53..68, y=9..14)
    cv.hline(54, 64, 9, out_n)            # strictly horizontal north hood outline!
    cv.set(65, 10, out_n)
    cv.set(66, 10, out_n)
    cv.hline(55, 64, 10, top_hi)
    cv.set(67, 11, out_n)
    cv.hline(55, 66, 11, top_mid)
    cv.hline(57, 63, 11, top_hi)          # sunlit NW hood crown highlight
    cv.set(68, 12, out_n)
    cv.hline(55, 67, 12, top_shade)
    cv.hline(57, 65, 12, top_seam)        # horizontal sculpted hood character crease
    cv.set(69, 13, out_n)
    cv.hline(54, 68, 13, top_mid)
    # Strictly horizontal south hood-fender crest highlight (y=14)
    cv.set(69, 14, out_n)
    cv.hline(54, 68, 14, top_hi)

    # 5. South-Facing Dark-Tinted Side Windows (x=21..52, y=11..14)
    for wy in range(11, 15):
        x_left = 24 - (wy - 11)
        x_right = 48 + (wy - 11)
        base_g = glass[0] if wy <= 12 else (glass[1] if wy == 13 else glass[2])
        cv.hline(x_left, x_right, wy, base_g)
    # Re-assert crisp C-pillar & A-pillar inner bevels over window edges
    for step in range(4):
        cv.set(23 - step, 10 + step, top_hi)
        cv.set(49 + step, 10 + step, top_hi)
    cv.set(53, 14, top_hi)
    # Top dark rubber window seal under roof eave
    cv.hline(24, 48, 11, kuro[1])
    # Quarter-window bar (x=25) & B-pillar (x=37..38)
    cv.vline(25, 11, 14, kuro[1])
    cv.vline(37, 11, 14, kuro[1])
    cv.vline(38, 11, 14, steel[1])

    # 45-degree pale-cyan sky glints on rear & front side windows
    for d in range(3):
        cv.set(28 + d, 14 - d, glass[5])
        cv.set(29 + d, 14 - d, glass[3])
    for d in range(4):
        cv.set(41 + d, 14 - d, glass[6] if d in (1, 2) else glass[5])
        cv.set(42 + d, 14 - d, glass[4])

    # 6. Shaded South-Facing Vertical Side Body Wall (y=14..22, x=10..70)
    cv.hline(11, 20, 14, side_hi)
    # Strictly horizontal upper shoulder highlight below window sill (y=15)
    cv.hline(11, 68, 15, side_hi)
    if variant == "a":
        cv.hline(21, 53, 15, cw[4])
    # Upper & mid door/fender panels (y=16..21)
    cv.hline(11, 69, 16, side_up)
    cv.hline(11, 69, 17, side_up)
    cv.hline(11, 69, 18, side_mid)
    cv.hline(11, 69, 19, side_mid)
    cv.hline(11, 69, 20, side_low)
    cv.hline(26, 52, 20, side_up)         # sculpted lower door light-catcher crease
    cv.hline(11, 69, 21, side_rocker)
    # Strictly horizontal dark chassis bottom sill (y=22)
    cv.hline(11, 69, 22, out_edge)

    # Bold horizontal white/dark checkered taxi accent band along mid-doors (x=25..52, y=18..19)
    for bx in range(25, 53):
        cell_top = ((bx - 25) // 2) % 2 == 0
        cv.set(bx, 18, chk_light if cell_top else chk_dark)
        cv.set(bx, 19, chk_dark if cell_top else chk_light)

    # Vertical door shutlines (drawn neatly around checker stripe & handles)
    cv.vline(25, 15, 17, side_low)
    cv.set(25, 20, side_low)
    cv.vline(37, 15, 17, side_rocker)
    cv.vline(37, 20, 21, side_rocker)
    cv.vline(52, 15, 17, side_rocker)
    cv.set(52, 20, side_rocker)

    # Pull door handles (silver/cream bar + recessed dark pocket)
    cv.hline(27, 29, 16, cw[5])
    cv.hline(27, 29, 17, side_rocker)
    cv.hline(39, 41, 16, cw[5])
    cv.hline(39, 41, 17, side_rocker)

    # Side mirror at front corner of driver window (x=49..51, y=13..15)
    cv.hline(49, 51, 13, top_hi)
    cv.hline(49, 50, 14, side_up)
    cv.set(51, 14, kuro[1])
    cv.set(50, 15, side_rocker)

    # Left edge: wrap-around red LED taillight & sculpted rear bumper (x=10..13, y=14..22)
    cv.vline(10, 14, 21, out_edge)
    cv.set(10, 14, red[1])
    cv.set(10, 15, red[2])
    cv.hline(11, 13, 14, red[4])
    cv.hline(11, 13, 15, red[3])
    cv.set(11, 15, red[5])
    cv.hline(11, 12, 16, yellow[4])       # crisp amber/clear reverse-turn strip
    cv.set(13, 16, red[2])
    cv.hline(11, 12, 17, red[2])
    # Rear bumper shelf & lower dark valence
    cv.hline(11, 14, 18, side_hi)
    cv.rect(11, 19, 13, 20, side_low if variant != "a" else kawara[3])
    cv.set(11, 20, red[3])                # rear reflector
    cv.hline(11, 14, 21, kuro[1])
    cv.set(12, 22, steel[5])              # subtle chrome exhaust tip

    # Right edge: crisp projector headlamp & profile front bumper (x=66..70, ZERO isometric skew)
    cv.vline(70, 15, 21, out_edge)
    cv.set(66, 15, yellow[4])             # amber corner turn marker
    cv.hline(67, 69, 15, white[6])
    cv.hline(67, 69, 16, glass[6])
    cv.set(67, 16, glass[4])
    cv.hline(68, 69, 17, glass[5])
    # Profile front bumper & lower dark intake
    cv.hline(67, 69, 18, side_hi)
    cv.rect(68, 19, 70, 20, kuro[1])      # vertical front intake slot in profile
    cv.set(69, 20, yellow[5])             # crisp fog/DRL pinpoint
    cv.hline(66, 69, 21, kuro[2])
    cv.hline(66, 69, 22, out_edge)

    # 7. Crisp Circular Alloy Wheels in Dark Arches (centers x=21 & x=58, cy=22 -> touching y=26)
    for cx in (21, 58):
        cv.hline(cx - 3, cx + 3, 17, side_hi)
        _draw_wheel(cv, cx, 22, R)

    return cv.im


def draw_van(variant: str = "a") -> Image.Image:
    """80x48 (5x3) Modern Korean Commuter / Commercial Van in True Type C Ortho 3/4 facing right.

    Variants:
      - "a": Cool-silver/slate commuter passenger van (panoramic dark glass + flush roof ribs).
      - "b": Clean white delivery panel van (blind rear cargo panels + cobalt-blue stripe + rear roof rack).
      - "c": Warm navy/dark-blue family minivan (panoramic glass + chrome beltline + dual silver roof rails).
    """
    R = RAMPS
    cv = Canvas(80, 48)

    kuro = R["kuro"]
    navy = R["navy"]
    tile = R["tile"]
    blue = R["blue"]
    steel = R["steel"]
    kawara = R["kawara"]
    cw = R["coolwhite"]
    white = R["white"]
    glass = R["glass"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]

    if variant == "b":
        # Clean white commercial delivery panel van
        out_n = steel[1]
        out_edge = kuro[0]
        roof_hi = white[6]
        roof_mid = white[5]
        roof_low = cw[4]
        roof_rib = cw[3]
        side_hi = white[5]
        side_up = cw[4]
        side_mid = cw[3]
        side_low = cw[2]
        side_rocker = cw[1]
        pillar_c = cw[4]
    elif variant == "c":
        # Warm navy / dark-blue family minivan
        out_n = navy[0]
        out_edge = kuro[0]
        roof_hi = tile[6]
        roof_mid = tile[5]
        roof_low = tile[4]
        roof_rib = tile[3]
        side_hi = navy[5]
        side_up = navy[4]
        side_mid = navy[3]
        side_low = navy[2]
        side_rocker = navy[1]
        pillar_c = navy[4]
    else:
        # Cool-silver/slate commuter passenger van (default variant "a")
        out_n = kawara[1]
        out_edge = kawara[0]
        roof_hi = white[5]
        roof_mid = cw[5]
        roof_low = cw[4]
        roof_rib = cw[3]
        side_hi = kawara[6]
        side_up = kawara[5]
        side_mid = kawara[4]
        side_low = kawara[3]
        side_rocker = kawara[2]
        pillar_c = cw[5]

    # 1. Grounded opaque contact shadow (y=40..44, x=7..73, alpha=255)
    cv.hline(10, 71, 40, kuro[0])
    cv.hline(8, 73, 41, kuro[0])
    cv.hline(7, 73, 42, kuro[0])
    cv.set(7, 42, navy[0])
    cv.set(73, 42, navy[0])
    cv.hline(9, 72, 43, kuro[0])
    cv.set(9, 43, kuro[1])
    cv.set(72, 43, kuro[1])
    cv.hline(13, 68, 44, kuro[0])
    cv.set(13, 44, navy[0])
    cv.set(14, 44, kuro[1])
    cv.set(67, 44, kuro[1])
    cv.set(68, 44, navy[0])

    # 2. Broad 10px Strictly Horizontal 3/4 Roof Top (y=10..19, x=7..56)
    # Strictly horizontal north roof outline (y=10, 0-degree slope!)
    cv.hline(9, 55, 10, out_n)
    cv.set(8, 11, out_n)
    cv.set(56, 11, out_n)
    cv.vline(7, 12, 19, out_n)            # clean aerodynamic rear roof corner

    # Sunlit horizontal metal roof crown (y=11..18)
    cv.hline(9, 55, 11, roof_hi)
    cv.hline(8, 56, 12, roof_mid)
    cv.hline(8, 56, 13, roof_mid)
    cv.hline(8, 56, 14, roof_low)
    cv.hline(8, 56, 15, roof_low)
    cv.hline(8, 56, 16, roof_low)
    cv.hline(8, 56, 17, roof_rib)
    cv.hline(8, 56, 18, roof_low)
    # Strictly horizontal bright south roof cant-rail / eave (y=19)
    cv.hline(8, 56, 19, roof_hi)

    # Longitudinal stamped roof stiffening ribs + flush roof-rail channels
    cv.hline(11, 53, 13, roof_rib)
    cv.hline(11, 53, 14, roof_mid)        # sunlit south bevel of upper roof rib
    cv.hline(11, 53, 16, roof_rib)
    cv.hline(11, 53, 17, roof_mid)        # sunlit south bevel of lower roof rib

    # Transverse structural roof seams across the 3/4 roof surface
    for sx in (20, 33, 46):
        cv.vline(sx, 12, 17, roof_rib)

    # Variant-specific roof hardware (rails / commercial rack / commuter flush rail)
    if variant == "b":
        # Rear aluminum commercial ladder/cargo roof rack (x=11..35, y=9..18)
        cv.hline(11, 35, 9, steel[2])
        cv.hline(11, 35, 10, white[6])
        cv.hline(11, 35, 18, white[6])
        for rx in (12, 19, 27, 34):
            cv.vline(rx, 10, 18, steel[4])
            cv.set(rx, 9, kuro[1])
            cv.set(rx, 18, kuro[1])
    elif variant == "c":
        # Raised dual silver roof rails on north (y=9..10) & south (y=18) roof edges
        cv.hline(12, 52, 9, cw[5])
        for fx in (13, 32, 51):
            cv.set(fx, 10, kuro[1])
            cv.set(fx, 18, kuro[1])
        cv.hline(14, 50, 18, white[6])
    else:
        # Commuter van sleek dual flush roof-rail channels & front glass sunroof panel
        cv.hline(11, 52, 11, steel[4])
        cv.hline(11, 52, 18, steel[4])
        for fx in (12, 28, 44, 52):
            cv.set(fx, 11, kuro[1])
            cv.set(fx, 18, kuro[1])
        # Flush dark-tinted front passenger sunroof on 3/4 roof plane (x=37..48, y=13..16)
        cv.rect(37, 13, 48, 16, glass[1])
        cv.hline(37, 48, 13, glass[0])
        for dx in range(3):
            cv.set(40 + dx, 16 - dx, glass[5])
            cv.set(41 + dx, 16 - dx, glass[3])

    # 3. Front 3/4 Windshield Profile (x=57..62) + Short Sloped 3/4 Hood Top (x=61..72)
    # ZERO diagonal/isometric skew — strictly vertical transverse front planes in profile!
    ws_north = [(57, 11), (58, 12), (59, 13), (60, 14), (61, 15), (62, 16)]
    for wx, wy in ws_north:
        cv.set(wx, wy, out_n)
    # Fill top-visible 3/4 front windshield band between north profile edge and south A-pillar
    for wx in range(57, 63):
        y_top = 11 + (wx - 57) + 1
        y_bot = 19 + (wx - 56)
        if y_top <= y_bot:
            cv.vline(wx, y_top, y_bot, glass[1])
    # Crisp sky reflection across 3/4 front windshield
    for wx, wy in [(57, 13), (58, 14), (59, 15), (60, 16), (60, 17), (61, 18)]:
        cv.set(wx, wy, glass[6])
        cv.set(wx, wy + 1, glass[4])
    # Vertical dark wiper cowl at base of windshield (x=62, y=17..24)
    cv.vline(62, 17, 24, kuro[1])
    cv.set(61, 23, kuro[1])
    cv.set(61, 24, kuro[1])

    # Short Sloped 3/4 Hood / Bonnet Top at right (x=61..72, y=16..26)
    cv.hline(63, 66, 16, out_n)           # horizontal upper hood cowl outline
    cv.hline(67, 69, 17, out_n)
    cv.hline(70, 71, 18, out_n)
    cv.set(72, 19, out_n)
    cv.set(73, 20, out_n)

    # Sunlit 3/4 hood sheet metal fill between north profile and horizontal south fender crest
    hood_north_y = {
        63: 17, 64: 17, 65: 17, 66: 17,
        67: 18, 68: 18, 69: 18,
        70: 19, 71: 19, 72: 20,
    }
    for hx, yn in hood_north_y.items():
        ys = 25 if hx <= 68 else 26
        for hy in range(yn, ys):
            if hy <= yn + 1:
                hc = roof_hi
            elif hy == 21:
                hc = roof_rib             # horizontal sculpted hood crease
            else:
                hc = roof_low if hy >= ys - 2 else roof_mid
            cv.set(hx, hy, hc)
    # Bright south hood-fender crest separating sunlit 3/4 top from shaded side wall
    cv.hline(62, 68, 25, roof_hi)
    cv.hline(69, 72, 26, roof_hi)

    # 4. South-Facing Side Windows / Cargo Panels (y=20..26, x=8..61)
    # Body D-pillar at left (x=7..9, y=20..26) + high-mount rear brake lamp
    cv.vline(6, 20, 36, out_edge)
    cv.rect(7, 20, 9, 26, side_up)
    cv.hline(7, 8, 20, red[5])

    if variant == "b":
        # Panel van: stamped white blind metal panels on rear & middle bays (x=10..43)
        cv.rect(10, 20, 43, 26, side_up)
        for px0, px1 in [(11, 24), (28, 42)]:
            cv.hline(px0, px1, 21, side_low)
            cv.vline(px0, 21, 25, side_low)
            cv.rect(px0 + 1, 22, px1 - 1, 25, side_mid)
            cv.hline(px0 + 1, px1, 26, side_hi)
        # Front driver cab window only (x=46..60, y=20..26)
        for wy in range(20, 27):
            xr = 55 + (wy - 20)
            base_g = glass[0] if wy <= 21 else (glass[1] if wy <= 24 else glass[2])
            cv.hline(46, xr, wy, base_g)
        cv.hline(46, 55, 20, kuro[1])
        for d in range(5):
            cv.set(49 + d, 26 - d, glass[6] if d in (1, 2) else glass[5])
            cv.set(50 + d, 26 - d, glass[4])
    else:
        # Commuter / Family Van: long flush dark-tinted panoramic side window band (x=10..60, y=20..26)
        for wy in range(20, 27):
            xr = 55 + (wy - 20)
            base_g = glass[0] if wy <= 21 else (glass[1] if wy <= 24 else glass[2])
            cv.hline(10, xr, wy, base_g)
        # Top dark rubber window channel under bright south roof eave (y=20)
        cv.hline(10, 55, 20, kuro[1])
        # Flush blacked-out C-pillar (x=26), sliding-glass vent divider (x=35), sturdy B-pillar (x=44..45)
        cv.vline(26, 20, 26, kuro[1])
        cv.vline(35, 21, 26, kuro[2])
        cv.vline(44, 20, 26, kuro[1])
        cv.vline(45, 20, 26, steel[1])

        # Crisp 45-degree pale-cyan sky glints across all 3 panoramic glass bays
        for d in range(5):
            cv.set(14 + d, 26 - d, glass[5])
            cv.set(15 + d, 26 - d, glass[3])
        for d in range(5):
            cv.set(29 + d, 26 - d, glass[6] if d == 2 else glass[5])
            cv.set(30 + d, 26 - d, glass[3])
        for d in range(5):
            cv.set(49 + d, 26 - d, glass[6] if d in (1, 2) else glass[5])
            cv.set(50 + d, 26 - d, glass[4])

    # Crisp 2px body-colored A-pillar sloping cleanly from south roof eave (56,19) to beltline (62,25)
    for step in range(7):
        ax = 56 + step
        ay = 19 + step
        cv.set(ax, ay, pillar_c)
        if step < 6:
            cv.set(ax, ay + 1, roof_low)

    # B-pillar on panel van too
    if variant == "b":
        cv.vline(26, 20, 26, side_low)
        cv.vline(44, 20, 26, kuro[1])
        cv.vline(45, 20, 26, side_low)

    # 5. Shaded South-Facing Vertical Lower Body Wall (y=27..37, x=7..73)
    # Strictly horizontal beltline & chrome/silver window sill (y=27)
    cv.hline(7, 72, 27, side_hi)
    if variant != "b":
        cv.hline(10, 62, 27, cw[4])

    # Sculpted vertical body panels (y=28..36)
    cv.hline(7, 72, 28, side_up)
    cv.hline(7, 72, 29, side_up)
    cv.hline(7, 72, 30, side_up)
    cv.hline(7, 72, 31, side_mid)
    cv.hline(7, 72, 32, side_mid)
    cv.hline(7, 72, 33, side_mid)
    cv.hline(7, 72, 34, side_low)
    cv.hline(27, 54, 34, side_up)         # crisp lower door sculpted light-catcher crease
    cv.hline(7, 72, 35, side_low)
    cv.hline(7, 72, 36, side_rocker)
    # Strictly horizontal dark chassis bottom sill (y=37)
    cv.hline(7, 73, 37, out_edge)

    # Commercial cobalt-blue delivery stripe on variant "b"
    if variant == "b":
        cv.hline(9, 68, 31, blue[4])
        cv.hline(9, 68, 32, blue[3])

    # Iconic horizontal sliding-door track rail groove along rear quarter panel (x=10..26, y=29)
    cv.hline(10, 26, 29, kuro[1])
    cv.hline(10, 26, 30, side_hi)

    # Vertical sliding-door & front-cab door shutlines
    cv.vline(26, 28, 35, side_low)
    cv.vline(44, 28, 36, side_rocker)
    cv.vline(59, 28, 35, side_rocker)

    # Paired pull door handles (sliding passenger door x=40..42 + front driver door x=47..49)
    cv.hline(40, 42, 29, cw[5])
    cv.hline(40, 42, 30, side_rocker)
    cv.hline(47, 49, 29, cw[5])
    cv.hline(47, 49, 30, side_rocker)

    # Tall van wing mirror at front bottom corner of driver window (x=58..60, y=23..26)
    cv.hline(58, 60, 23, pillar_c)
    cv.hline(58, 60, 24, side_up)
    cv.hline(58, 60, 25, side_mid)
    cv.vline(60, 24, 26, kuro[1])
    cv.set(59, 26, kuro[1])

    # Left Rear Edge: vertical Staria/Starex LED taillight tower & rear bumper step (x=6..10)
    cv.vline(6, 21, 30, red[1])
    cv.rect(7, 21, 8, 26, red[4])
    cv.set(7, 21, red[5])
    cv.set(7, 22, red[5])
    cv.hline(7, 8, 27, orange[4])         # amber rear turn indicator
    cv.set(7, 28, white[5])               # reverse lamp lens
    cv.set(8, 28, red[3])
    cv.rect(7, 29, 8, 30, red[2])
    # Rear bumper protrusion & dark lower valence
    cv.vline(6, 32, 36, out_edge)
    cv.hline(7, 10, 32, side_hi)
    cv.rect(7, 33, 10, 35, kawara[4] if variant != "c" else navy[2])
    cv.set(7, 35, red[3])                 # rear bumper reflector
    cv.hline(7, 10, 36, kuro[1])

    # Right Front Edge: strictly vertical front profile fascia (x=69..74, ZERO isometric skew!)
    cv.vline(73, 21, 30, out_edge)
    cv.vline(74, 31, 36, out_edge)
    # Sleek horizontal LED DRL bar + amber turn indicator + projector headlamp
    cv.hline(70, 72, 26, white[6])        # upper LED DRL strip
    cv.hline(68, 69, 27, orange[4])       # crisp amber turn indicator
    cv.set(68, 28, orange[3])
    cv.hline(70, 72, 27, glass[6])        # bright projector headlamp
    cv.hline(70, 72, 28, glass[5])
    cv.set(70, 28, glass[4])
    cv.hline(71, 72, 29, steel[5])
    # Vertical dark front grille & bumper intake profile
    cv.hline(69, 72, 30, side_hi)
    cv.rect(71, 31, 73, 35, kuro[1])      # recessed dark front intake grille in profile
    cv.hline(71, 72, 32, steel[2])        # horizontal grille slat detail
    cv.hline(71, 72, 34, steel[2])
    cv.set(73, 34, yellow[5])             # lower fog lamp pinpoint
    cv.hline(69, 73, 36, kawara[3] if variant != "c" else navy[2])

    # 6. Crisp Circular Wheels in Dark Wheel Arches (centers x=19 & x=61, cy=37 -> touching y=41)
    for cx in (19, 61):
        cv.hline(cx - 3, cx + 3, 31, side_hi)
        cv.hline(cx - 3, cx + 3, 32, side_rocker)
        _draw_wheel(cv, cx, 37, R)

    return cv.im


def _verify_image(im: Image.Image, allowed_rgb: set[tuple[int, int, int]], label: str) -> None:
    with tempfile.NamedTemporaryFile(suffix=".png", delete=True) as tmp:
        im.save(tmp.name)
        rep = verify_sprite(tmp.name, allowed_rgb, forbid_pure_black=True)
        if not rep.ok:
            raise AssertionError(f"{label} failed verification: {rep.errors}")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    # Smoke-verify all supported variants & canvas heights first
    _verify_image(draw_taxi("a", 32), allowed_rgb, "taxi-a-32")
    _verify_image(draw_taxi("a", 48), allowed_rgb, "taxi-a-48")
    _verify_image(draw_taxi("b", 48), allowed_rgb, "taxi-b-48")
    _verify_image(draw_van("b"), allowed_rgb, "van-b")
    _verify_image(draw_van("c"), allowed_rgb, "van-c")

    outputs = [
        ("mc-veh-taxi-b.png", draw_taxi(variant="b", canvas_h=32)),
        ("mc-veh-van-a.png", draw_van(variant="a")),
    ]

    for filename, im in outputs:
        out_1x = OUT_DIR / filename
        im.save(out_1x)
        rep = verify_sprite(out_1x, allowed_rgb, forbid_pure_black=True)
        print(
            f"{filename}: {rep.width}x{rep.height} opaque={rep.opaque_pixels} "
            f"colors={rep.unique_colors} pv={rep.palette_violations} "
            f"av={rep.alpha_violations} pure_black={rep.pure_black_pixels} "
            f"ok={rep.ok} sha256={rep.pixel_sha256[:16]}"
        )
        if not rep.ok:
            raise SystemExit(f"Verification failed for {filename}: {rep.errors}")

        out_4x = OUT_DIR / filename.replace(".png", "_4x.png")
        im_4x = im.resize((im.width * 4, im.height * 4), Image.Resampling.NEAREST)
        im_4x.save(out_4x)
        print(f"  saved 4x -> {out_4x.name} ({im_4x.width}x{im_4x.height})")


if __name__ == "__main__":
    main()
