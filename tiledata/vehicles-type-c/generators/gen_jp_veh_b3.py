#!/usr/bin/env python3
"""WAVE 1B Canonical Type C Orthographic 3/4 Japanese City Vehicle Generator (Batch B3).

Generates 2 canonical Type C Orthographic 3/4 Japanese city vehicle chassis
(facing right, 100% 0-degree horizontal roof/windows/beltline/sill edges,
generous sunlit flat top roof plane >= 20% height, zero diagonal/isometric skew,
crisp dark-indigo ground contact shadow using ink[0], ZERO #000000):

  1. pieces/jp-veh-train-jp-g.png (128x48, 8x3 tiles)
     Iconic Japanese JR stainless-steel commuter train lead car facing right.
     Callable: draw_jp_train(variant="g")
       - "g": JR Yamanote Line lime-green (uguisu) cornice & waist stripe
       - "y": JR Chuo-Sobu Line canary-yellow cornice & waist stripe
       - "b": JR Keihin-Tohoku Line sky-blue cornice & waist stripe

  2. pieces/jp-veh-mamachari-jp-sora.png (32x32, 2x2 tiles)
     Iconic Japanese mamachari city step-through bicycle facing right.
     Callable: draw_mamachari(variant="sora")
       - "sora": sky-blue step-through frame
       - "midori": emerald-green step-through frame
       - "aka": crimson-red step-through frame

Also saves 4x nearest-neighbor previews:
  - jp-veh-train-jp-g_4x.png
  - jp-veh-mamachari-jp-sora_4x.png
  - preview_jp_b3_4x.png (all 3 trains on ballasted tracks + 3 bikes on street)

Verifies every PNG & variant against fable-city.json via objectgen_v2.palette.verify_sprite
(pv=0, av=0, pure_black=0).
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import SpriteReport, load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
DEFAULT_OUT_DIR = Path(__file__).resolve().parent

RGBA = tuple[int, int, int, int]


def load_ramps(path: Path = PALETTE_PATH) -> dict[str, list[RGBA]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


_RAMPS: dict[str, list[RGBA]] | None = None


def _get_ramps() -> dict[str, list[RGBA]]:
    global _RAMPS
    if _RAMPS is None:
        _RAMPS = load_ramps(PALETTE_PATH)
    return _RAMPS


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0)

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


def _draw_indigo_contact_shadow(
    cv: Canvas,
    x0: int,
    x1: int,
    y_top: int,
    R: dict[str, list[RGBA]],
) -> None:
    """Crisp dark-indigo grounded contact shadow using ink[0] (#1a1226) + ink[1] tips."""
    ink = R["ink"]
    cv.hline(x0 + 3, x1 - 3, y_top, ink[0])
    cv.hline(x0 + 1, x1 - 1, y_top + 1, ink[0])
    cv.hline(x0, x1, y_top + 2, ink[0])
    cv.set(x0, y_top + 2, ink[1])
    cv.set(x1, y_top + 2, ink[1])
    cv.hline(x0 + 2, x1 - 2, y_top + 3, ink[0])
    cv.set(x0 + 2, y_top + 3, ink[1])
    cv.set(x1 - 2, y_top + 3, ink[1])


def _draw_train_bogie(
    cv: Canvas,
    cx_left: int,
    cx_right: int,
    cy: int,
    R: dict[str, list[RGBA]],
) -> None:
    """Draw a 4-wheel Japanese bolsterless commuter train bogie (DT61/TR255) & flanged steel wheels."""
    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]

    mid_x = (cx_left + cx_right) // 2

    # Dark recessed underframe shadow behind bogie (y = cy-3 .. cy+1)
    cv.rect(cx_left - 4, cy - 3, cx_right + 4, cy, ink[0])

    # Two 7x7 flanged steel rail wheels at (cx_left, cy) and (cx_right, cy) -> bottom y = cy + 3 = 42
    for wx in (cx_left, cx_right):
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                r2 = dx * dx + dy * dy
                if r2 <= 11:
                    if r2 >= 7:
                        # Bright steel tire tread / wheel flange gleam on NW, dark steel on SE
                        if dy <= -1 and dx <= 1:
                            c = steel[5]
                        elif dy == 3 or dx == 3:
                            c = kuro[1]
                        else:
                            c = steel[3]
                    else:
                        # Recessed dark steel wheel disc web
                        c = steel[1] if (dx + dy) <= 0 else kuro[1]
                    cv.set(wx + dx, cy + dy, c)

    # Sculpted horizontal bogie side-frame beam (x = cx_left-4 .. cx_right+4, y = cy-2 .. cy)
    cv.hline(cx_left - 4, cx_right + 4, cy - 2, steel[4])
    cv.hline(cx_left - 4, cx_right + 4, cy - 1, steel[2])
    cv.hline(cx_left - 3, cx_right + 3, cy, kuro[2])

    # Primary coil/chevron suspension springs & bright silver axle journal boxes over each wheel center
    for wx in (cx_left, cx_right):
        cv.hline(wx - 1, wx + 1, cy - 3, steel[3])  # primary spring top collar
        cv.set(wx, cy - 3, steel[5])
        cv.rect(wx - 1, cy - 1, wx + 1, cy, steel[4])
        cv.set(wx, cy - 1, cw[5])                    # bright bearing cap highlight
        cv.set(wx + 1, cy, steel[2])
        # Brake shoe pads flanking outer tire edge
        cv.set(wx - 4, cy - 1, steel[3])
        cv.set(wx + 4, cy - 1, steel[3])

    # Center air-spring bolster cradle (空気ばね) & yaw damper bar
    cv.rect(mid_x - 2, cy - 3, mid_x + 2, cy - 2, kuro[2])
    cv.hline(mid_x - 2, mid_x + 2, cy - 3, steel[4])
    cv.rect(mid_x - 1, cy - 1, mid_x + 1, cy, steel[3])
    cv.set(mid_x, cy - 1, steel[5])
    # Horizontal yaw-damper cylinder connecting bolster to carbody underframe
    cv.hline(mid_x - 5, mid_x - 3, cy - 2, steel[5])
    cv.hline(mid_x + 3, mid_x + 5, cy - 2, steel[3])


def _draw_rooftop_ac_pod(
    cv: Canvas,
    x0: int,
    x1: int,
    R: dict[str, list[RGBA]],
) -> None:
    """Draw an iconic JR AU726 rooftop air-conditioning pod (y=4..10) with twin circular fan grilles."""
    kuro = R["kuro"]
    steel = R["steel"]
    kawara = R["kawara"]
    cw = R["coolwhite"]
    white = R["white"]

    # 1px contact shadow cast onto south side of flat roof (y=10)
    cv.hline(x0 + 1, x1 - 1, 10, steel[2])

    # Rounded FRP pod casing (y=4..9)
    cv.hline(x0 + 1, x1 - 1, 4, kawara[3])      # 0-deg north pod edge
    cv.hline(x0 + 1, x1 - 1, 5, white[5])       # bright sunlit NW FRP crown
    cv.hline(x0, x1, 6, cw[4])
    cv.hline(x0, x1, 7, cw[3])
    cv.hline(x0, x1, 8, cw[4])                  # south top bevel of AC casing
    cv.hline(x0 + 1, x1 - 1, 9, steel[3])       # vertical south side skirt of AC pod
    cv.vline(x0, 5, 8, kawara[3])
    cv.vline(x1, 5, 8, steel[3])

    # Center transverse expansion seam across FRP cover
    mid = (x0 + x1) // 2
    cv.vline(mid, 5, 8, steel[4])

    # Side intake louver vents along south skirt (y=9)
    for lx in range(x0 + 2, x1 - 1, 2):
        if lx != mid:
            cv.set(lx, 9, steel[1])

    # Twin 4x4 dark circular rooftop fan grilles (y=5..8)
    for fx in (x0 + 4, x1 - 7):
        cv.rect(fx, 5, fx + 3, 8, kuro[1])
        # Circular corner bevels
        for cx_c, cy_c in [(fx, 5), (fx + 3, 5), (fx, 8), (fx + 3, 8)]:
            cv.set(cx_c, cy_c, steel[3])
        # Subtle cross fan blades & center motor hub inside grille
        cv.set(fx + 1, 6, steel[3])
        cv.set(fx + 2, 7, steel[3])
        cv.set(fx + 2, 6, steel[2])
        cv.set(fx + 1, 7, steel[2])


def draw_jp_train(variant: str = "g") -> Image.Image:
    """Draw 128x48 (8x3 tiles) iconic Japanese stainless-steel commuter train lead car facing right.

    Variants:
      - 'g': JR Yamanote Line lime-green (uguisu) cornice & waist stripe
      - 'y': JR Chuo-Sobu Line canary-yellow cornice & waist stripe
      - 'b': JR Keihin-Tohoku Line sky-blue cornice & waist stripe
    """
    if variant not in ("g", "y", "b"):
        raise ValueError(f"Unsupported jp_train variant {variant!r}; expected 'g', 'y', or 'b'")

    R = _get_ramps()
    cv = Canvas(128, 48)

    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    kawara = R["kawara"]
    cw = R["coolwhite"]
    white = R["white"]
    glass = R["glass"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]
    blue = R["blue"]
    foliage = R["foliage"]
    green = R["green"]

    # Livery stripe palette (100% locked fable-city.json ramps)
    if variant == "g":
        # JR Yamanote Line (ウグイス / bright lime-green)
        line_hi = foliage[6]     # #a4d468 bright sunlit Yamanote lime
        line_mid = foliage[5]    # #73b83e signature Yamanote uguisu green
        line_low = foliage[4]    # #4b8c3c shaded lower waist edge
        line_seam = foliage[2]   # #204c2c door shutline across stripe
        led_accent = green[5]
    elif variant == "y":
        # JR Chuo-Sobu Line (カナリアイエロー / canary yellow)
        line_hi = yellow[5]      # #f8eca0 bright sunlit canary top
        line_mid = yellow[4]     # #ecd060 signature Sobu yellow
        line_low = yellow[3]     # #d4ac38 lower edge
        line_seam = yellow[2]    # #aa8024 door shutline across stripe
        led_accent = orange[5]
    else:
        # JR Keihin-Tohoku Line (スカイブルー / sky blue)
        line_hi = blue[5]        # #a0c0e0 bright sunlit sky-blue top
        line_mid = blue[4]       # #6c98cc signature Keihin-Tohoku blue
        line_low = blue[3]       # #4470b0 lower edge
        line_seam = blue[2]      # #2c4c90 door shutline across stripe
        led_accent = glass[6]

    # 1. Crisp dark-indigo ground contact shadow (y=41..44, x=4..123, ink[0] primary)
    _draw_indigo_contact_shadow(cv, 4, 123, 41, R)

    # 2. Underfloor Equipment, Twin 4-Wheel Commuter Bogies & Front Cab Skirt (y=36..42)
    # Left coupled car-end damper & jumper box (x=5..10, y=36..38)
    cv.rect(5, 36, 10, 38, kuro[2])
    cv.hline(6, 9, 37, steel[2])

    # Mid-car underfloor VVVF inverter, air tanks & SIV power cabinets (x=40..79, y=36..39)
    # Continuous dark underframe shadow trough right below carbody sill
    cv.hline(38, 81, 36, ink[0])

    # Box A: VVVF Traction Inverter unit with vertical heat-sink cooling fins (x=40..53, y=37..39)
    cv.rect(40, 37, 53, 39, steel[2])
    cv.hline(40, 53, 39, kuro[1])
    for fx in range(42, 52, 2):
        cv.vline(fx, 37, 38, steel[4])
        cv.vline(fx + 1, 37, 38, kuro[2])

    # Box B: Twin cylindrical compressed-air reservoirs (x=56..64, y=37..39)
    cv.hline(56, 64, 37, steel[5])
    cv.hline(56, 64, 38, steel[3])
    cv.hline(56, 64, 39, kuro[1])
    cv.vline(58, 37, 39, steel[1])
    cv.vline(62, 37, 39, steel[1])

    # Box C: SIV Static Inverter & breaker cabinet (x=67..79, y=37..39)
    cv.rect(67, 37, 79, 39, steel[2])
    cv.hline(68, 78, 37, steel[3])
    cv.vline(73, 37, 39, kuro[1])
    cv.set(70, 38, cw[4])                        # cabinet inspection latch
    cv.set(76, 38, yellow[4])                    # high-voltage caution stencil

    # Draw rear bogie (wheels at cx=17, 31) & front bogie (wheels at cx=88, 102) at cy=39 -> ground y=42
    _draw_train_bogie(cv, 17, 31, 39, R)
    _draw_train_bogie(cv, 88, 102, 39, R)

    # Reinforced silver front cab obstacle-deflector skirt (強化型スカート, x=113..122, y=36..40)
    cv.hline(112, 122, 36, kuro[1])
    cv.rect(114, 37, 116, 39, steel[3])          # left skirt mounting strut
    cv.rect(117, 37, 118, 39, ink[0])            # recessed center cutout slot
    cv.rect(119, 37, 122, 40, steel[4])          # bright angled front V-plow plate
    cv.vline(120, 37, 39, cw[4])
    cv.vline(121, 37, 40, cw[5])
    cv.hline(115, 121, 40, steel[2])
    # Shibata tightlock automatic coupler head protruding right (密着連結器, x=122..124, y=37..39)
    cv.rect(122, 37, 124, 38, steel[3])
    cv.set(123, 37, steel[5])
    cv.set(124, 38, kuro[2])
    cv.set(122, 39, kuro[1])

    # 3. Clearly Visible Flat Silver-Grey Top Roof Plane (y=3..12, x=5..117 -> 10px = 25% total height!)
    # Strictly 0-degree horizontal north roof outline (y=3)
    cv.hline(6, 115, 3, kawara[2])
    cv.set(5, 4, kawara[2])
    cv.set(116, 4, kawara[2])

    # Sunlit flat insulated grey commuter roof sheet (y=4..10) with horizontal longitudinal ribs
    cv.hline(6, 115, 4, cw[3])                   # sunlit NW roof crown
    for ry, base_c, rib_c in [
        (5, steel[5], steel[4]),
        (6, steel[4], steel[3]),                 # longitudinal anti-slip bead 1
        (7, kawara[5], steel[4]),
        (8, steel[4], steel[3]),                 # longitudinal anti-slip bead 2
        (9, kawara[5], steel[5]),
        (10, steel[4], steel[3]),                # longitudinal anti-slip bead 3
    ]:
        cv.hline(5, 116, ry, rib_c if ry in (6, 8, 10) else base_c)
        # Subtle transverse roof panel weld seams so no giant uniform rect forms
        for sx in (13, 35, 65, 96, 110):
            cv.set(sx, ry, base_c if ry in (6, 8, 10) else rib_c)

    # Strictly 0-degree horizontal roof rain-gutter groove (y=11) & bright stainless cornice eave (y=12)
    cv.hline(5, 117, 11, steel[2])
    cv.hline(5, 117, 12, white[6])
    cv.vline(5, 5, 12, kawara[3])                # left car-end roof corner edge

    # 3a. Folded Single-Arm Pantograph Frame on Rear Roof (シングルアームパンタグラフ, x=14..27, y=1..10)
    # Dark roof mounting base & 4 white porcelain insulators
    cv.rect(15, 6, 25, 9, steel[2])
    for ix, iy in [(15, 6), (25, 6), (15, 9), (25, 9)]:
        cv.set(ix, iy, white[6])
    # Continuous 1px-connected folded lower arm from base hinge (16,8) up-right to knuckle (25,4)
    lower_arm = [
        (16, 8), (17, 8),
        (18, 7), (19, 7),
        (20, 6), (21, 6),
        (22, 5), (23, 5),
        (24, 4), (25, 4),
    ]
    for idx, (ax, ay) in enumerate(lower_arm):
        cv.set(ax, ay, cw[4] if idx % 3 == 0 else steel[5])
        if ay + 1 <= 9:
            cv.set(ax, ay + 1, steel[1])
    # Continuous upper folded arm returning left-up from knuckle (25,4) to collector head (19,2)
    for ax, ay in [(24, 3), (23, 3), (22, 3), (21, 2), (20, 2), (19, 2)]:
        cv.set(ax, ay, cw[5])
    # Horizontal collector shoe (舟体) & copper contact strip at y=1..2
    cv.hline(15, 22, 2, steel[5])
    cv.set(14, 3, steel[3])                      # left collector horn tip
    cv.set(23, 2, steel[4])                      # right collector horn tip
    cv.hline(16, 21, 1, steel[4])
    cv.hline(17, 20, 1, orange[4])               # copper contact slider strip

    # 3b. Two Iconic JR AU726 Twin-Fan Rooftop AC Pods (x=38..60 and x=70..92, y=4..10)
    _draw_rooftop_ac_pod(cv, 38, 60, R)
    _draw_rooftop_ac_pod(cv, 70, 92, R)

    # 3c. Cab Rooftop Train Radio Antenna & Signal Flare Tube (x=103..113, y=2..7)
    cv.hline(104, 108, 2, kawara[3])
    cv.hline(104, 108, 3, white[5])              # inverted-L JR radio antenna blade
    cv.rect(105, 4, 107, 6, cw[3])
    cv.hline(105, 108, 7, steel[2])
    cv.vline(112, 3, 5, steel[5])                # cab signal flare tube
    cv.set(112, 6, steel[2])

    # 4. Left Coupled Car-End Rubber Gangway Diaphragm (連結幌, x=3..5, y=13..34)
    cv.vline(3, 14, 33, kawara[1])
    for gy in range(14, 34):
        cv.set(4, gy, kuro[3] if gy % 2 == 0 else kuro[1])
    cv.hline(3, 4, 13, kawara[2])
    cv.hline(3, 4, 34, kuro[0])
    cv.vline(5, 13, 35, kawara[2])               # crisp vertical rear body corner post

    # 5. Brushed Silver Stainless-Steel Carbody, Cornice & Waist Stripes, 4 Sliding Doors & Windows
    # 5a. Upper cornice colored line stripe (y=13..14, x=6..117) — 100% 0-degree horizontal!
    cv.hline(6, 117, 13, line_hi)
    cv.hline(6, 117, 14, line_mid)

    # 5b. Brushed stainless upper letterboard & window-pillar field (y=15..25, x=6..117)
    for sy, c_main, c_alt in [
        (15, cw[4], steel[5]),
        (16, cw[5], white[5]),
        (17, cw[4], cw[3]),
        (18, steel[6], cw[4]),
        (19, cw[3], steel[5]),
        (20, cw[4], steel[6]),
        (21, steel[5], cw[3]),
        (22, cw[3], steel[4]),
        (23, steel[5], cw[3]),
        (24, cw[4], white[5]),
        (25, white[6], cw[5]),                   # bright 0-deg horizontal window beltline bead!
    ]:
        cv.hline(6, 117, sy, c_main)
        for bx in range(10, 116, 14):
            cv.hline(bx, min(116, bx + 3), sy, c_alt)

    # 5c. Continuous Horizontal Colored Waist Line Stripe (y=26..28, x=6..117) — 0-degree horizontal!
    cv.hline(6, 117, 26, line_hi)
    cv.hline(6, 117, 27, line_mid)
    cv.hline(6, 117, 28, line_low)
    # Subtle sunlit highlights on wide side panels between doors
    for wx0, wx1 in [(28, 38), (56, 66), (84, 94)]:
        cv.hline(wx0, wx1, 27, line_hi)

    # 5d. Brushed Stainless Lower Body Skirt (y=29..34, x=6..117) + Strictly 0-deg Bottom Sill (y=35)
    for sy, c_main, c_alt in [
        (29, cw[4], white[5]),
        (30, steel[6], cw[3]),
        (31, cw[3], steel[5]),
        (32, steel[5], steel[4]),
        (33, steel[4], cw[2]),
        (34, steel[3], steel[4]),
    ]:
        cv.hline(6, 117, sy, c_main)
        for bx in range(8, 115, 12):
            cv.hline(bx, min(116, bx + 4), sy, c_alt)
    cv.hline(5, 122, 35, kawara[1])              # strictly 0-degree horizontal bottom body sill!

    # 5e. Side LED Destination Indicators (側面行先表示器) in upper letterboard
    for lx in (30, 86):
        cv.rect(lx, 15, lx + 6, 15, kuro[1])
        cv.set(lx + 1, 15, led_accent)
        cv.set(lx + 3, 15, orange[5])
        cv.set(lx + 5, 15, white[6])

    # 5f. Rear Priority-Seat Pocket Window (x=8..11, y=17..23)
    cv.hline(8, 11, 17, kuro[1])
    for wy in range(18, 24):
        cv.hline(8, 11, wy, glass[0] if wy <= 19 else (glass[1] if wy <= 21 else glass[2]))
    cv.set(9, 20, glass[5])
    cv.set(10, 19, glass[6])
    cv.set(11, 22, orange[4])                    # priority-seat window decal

    # 5g. Three Large Twin-Pane Tinted Commuter Side Windows (x=27..39, 55..67, 83..95, y=17..23)
    for wx0 in (27, 55, 83):
        wx1 = wx0 + 12
        xm = wx0 + 6
        # Black rubber window gasket frame with rounded stainless corners
        cv.hline(wx0 + 1, wx1 - 1, 17, kuro[1])
        cv.vline(wx0, 18, 22, kuro[1])
        cv.vline(wx1, 18, 22, kuro[1])
        for wy in range(18, 24):
            g = glass[0] if wy == 18 else (glass[1] if wy <= 21 else glass[2])
            cv.hline(wx0 + 1, wx1 - 1, wy, g)
        # Rounded corner stainless bevel pixels
        for cx_c, cy_c in [(wx0, 17), (wx1, 17), (wx0, 23), (wx1, 23)]:
            cv.set(cx_c, cy_c, steel[4])
        # Upper horizontal hopper transom bar (y=19) & center vertical mullion (xm)
        cv.hline(wx0 + 1, wx1 - 1, 19, glass[3])
        cv.vline(xm, 17, 23, kuro[2])
        # Subtle pale commuter hanging hand-straps (つり革) visible along top of pane
        for hx in (wx0 + 2, wx0 + 4, xm + 2, xm + 4):
            cv.set(hx, 18, cw[2])
        # Crisp 45-degree pale-cyan sky reflection streaks on both glass panes
        for pane_x in (wx0 + 2, xm + 2):
            cv.set(pane_x, 22, glass[5])
            cv.set(pane_x + 1, 21, glass[6])
            cv.set(pane_x + 2, 20, glass[5])
            cv.set(pane_x + 2, 21, glass[3])

    # 5h. Four Pairs of Double-Leaf Commuter Sliding Doors (4扉, x=14..24, 42..52, 70..80, 98..108)
    for dx0 in (14, 42, 70, 98):
        dx1 = dx0 + 10
        dm = dx0 + 5                             # center black rubber meeting edge

        # Recessed horizontal door pocket header (y=16) & bright aluminum bottom threshold (y=34)
        cv.hline(dx0 + 1, dx1 - 1, 16, steel[3])
        cv.hline(dx0 + 1, dx1 - 1, 34, white[5])

        # Vertical outer door pocket shutlines (dx0, dx1) & center rubber astragal seal (dm)
        for sy in range(16, 35):
            if 26 <= sy <= 28:
                cv.set(dx0, sy, line_seam)
                cv.set(dx1, sy, line_seam)
                cv.set(dm, sy, kuro[1])
            else:
                cv.set(dx0, sy, steel[2])
                cv.set(dx1, sy, steel[2])
                cv.set(dm, sy, kuro[1])

        # Twin symmetrical door windows (left leaf dx0+2..dx0+3, right leaf dx0+7..dx0+8, y=18..23)
        for gx0 in (dx0 + 2, dx0 + 7):
            cv.hline(gx0, gx0 + 1, 18, kuro[1])
            for gy in range(19, 24):
                cv.hline(gx0, gx0 + 1, gy, glass[1] if gy <= 21 else glass[2])
            cv.set(gx0, 21, glass[5])
            cv.set(gx0 + 1, 20, glass[6])
            cv.set(gx0 + 1, 22, yellow[4])       # Japanese commuter door-caution sticker dot

    # 5i. Crew Cab Side Door & JR Logo Mark (乗務員室, x=109..116)
    # Crisp white JR mark on waist stripe between Door 4 and crew door
    cv.set(109, 27, white[6])
    cv.set(110, 27, cw[5])
    # Crew cab door (x=111..115, y=16..34)
    for sy in range(16, 35):
        c_seam = line_seam if 26 <= sy <= 28 else steel[2]
        cv.set(111, sy, c_seam)
        cv.set(115, sy, c_seam)
    # Crew drop window (x=112..114, y=18..23)
    cv.hline(112, 114, 18, kuro[1])
    for gy in range(19, 24):
        cv.hline(112, 114, gy, glass[1] if gy <= 21 else glass[2])
    cv.set(113, 21, glass[6])
    cv.set(114, 20, glass[5])
    # Subtle stainless crew grab handrails & bottom foothold step pocket
    cv.vline(110, 20, 25, steel[5])
    cv.vline(116, 20, 25, steel[4])
    cv.hline(112, 114, 34, kuro[1])

    # 6. Flat Right-Facing FRP Cab Front Mask, Panoramic Dark Windshield & Headlights (x=117..124)
    # Sculpted white FRP cab mask surround pillar (x=117..118, y=12..34)
    cv.vline(117, 12, 34, white[6])
    cv.vline(118, 13, 34, cw[4])

    # Steep upper front cab brow & black LED destination sign header (x=116..123, y=4..10)
    brow_steps = [(116, 4), (118, 5), (119, 6), (120, 7), (121, 8), (122, 9), (123, 10)]
    cv.set(117, 4, kawara[2])
    for bx, by in brow_steps:
        cv.set(bx, by, kawara[2])
        if bx >= 118:
            cv.vline(bx, by + 1, 10, kuro[1])
    cv.vline(117, 5, 11, white[6])               # sunlit FRP brow arch
    # Glowing front LED destination display & train-number indicator inside upper header (y=8..9)
    cv.set(119, 8, led_accent)
    cv.set(120, 8, orange[5])
    cv.set(121, 9, white[6])

    # Dark panoramic right-facing front cab windshield (x=119..123, y=11..23)
    cv.vline(124, 11, 23, kawara[1])             # crisp vertical right front glass edge
    for wy in range(11, 24):
        g = glass[0] if wy <= 15 else (glass[1] if wy <= 20 else kuro[1])
        cv.hline(119, 123, wy, g)
    cv.vline(118, 11, 23, white[6])              # crisp vertical FRP A-pillar framing left of glass

    # Bright diagonal sky reflection across panoramic cab windshield + black wiper blade
    for rx, ry in [(119, 15), (120, 14), (121, 13), (120, 15), (121, 14), (122, 13), (121, 18), (122, 17)]:
        cv.set(rx, ry, glass[6] if (rx + ry) % 2 == 0 else glass[5])
    cv.hline(119, 123, 22, kuro[1])
    cv.hline(120, 123, 23, kuro[0])              # front wiper blade resting at cowl

    # Lower vertical right-facing front nose apron, HID headlights & livery front band (y=24..34)
    cv.vline(124, 24, 34, kawara[2])
    cv.set(123, 35, kawara[1])
    # Horizontal black headlight & red marker-lamp bar (y=24..25, x=119..123)
    cv.rect(119, 24, 123, 25, kuro[1])
    cv.set(119, 24, white[6])                    # near HID headlight lens
    cv.set(120, 24, yellow[5])                   # warm inner projector beam
    cv.set(119, 25, red[5])                      # near crimson tail-marker dot
    cv.set(122, 24, yellow[5])                   # far inner projector beam
    cv.set(123, 24, white[6])                    # far right HID headlight lens
    cv.set(123, 25, red[4])                      # far crimson tail-marker dot

    # Colored front cab livery stripe wrapping seamlessly across flat nose (y=26..28, x=118..123)
    cv.hline(118, 123, 26, line_hi)
    cv.hline(118, 123, 27, line_mid)
    cv.hline(118, 123, 28, line_low)
    cv.set(121, 27, white[6])                    # front JR emblem glint on colored nose band!

    # Clean white FRP lower front apron above silver cab skirt (y=29..34, x=118..123)
    cv.hline(118, 123, 29, white[6])
    cv.hline(118, 123, 30, white[5])
    cv.hline(118, 123, 31, cw[4])
    cv.hline(118, 123, 32, cw[3])
    cv.hline(118, 123, 33, cw[3])
    cv.hline(118, 123, 34, cw[2])
    cv.vline(121, 29, 33, cw[2])                 # subtle front FRP emergency-door seam

    return cv.im


def _draw_spoked_bike_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    R: dict[str, list[RGBA]],
) -> None:
    """Draw a crisp 9x9 spoked mamachari wheel (outer dark tire + silver rim + airy wire spokes)."""
    kuro = R["kuro"]
    asphalt = R["asphalt"]
    steel = R["steel"]
    cw = R["coolwhite"]
    white = R["white"]

    # 1. Clear interior first so wheel spokes have genuine airy transparency
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            r2 = dx * dx + dy * dy
            if r2 <= 20:
                if r2 >= 11:
                    # Outer 9x9 dark rubber bicycle tire ring
                    if dy == 4 or (dy >= 3 and dx >= 1):
                        c = kuro[0]
                    elif dy <= -2 and dx <= 1:
                        c = asphalt[3]           # sunlit NW rubber tire crown
                    else:
                        c = kuro[1]
                    cv.set(cx + dx, cy + dy, c)
                elif r2 >= 5:
                    # Bright brushed aluminum rim inner hoop + diagonal spoke tips
                    if (abs(dx) == 2 and abs(dy) == 2) or (abs(dx) == 3 and dy == 0) or (dx == 0 and abs(dy) == 3):
                        cv.set(cx + dx, cy + dy, cw[4] if (dx + dy) <= 0 else steel[4])
                    else:
                        # Airy spoke gap between wires!
                        cv.clear(cx + dx, cy + dy)
                else:
                    cv.clear(cx + dx, cy + dy)

    # 2. Delicate silver wire spokes (+ cross & subtle diagonal glints) + bright chrome center hub
    for sx, sy, sc in [
        (0, -2, cw[4]),
        (0, -1, steel[5]),
        (0, 1, steel[4]),
        (0, 2, steel[3]),
        (-2, 0, cw[4]),
        (-1, 0, steel[5]),
        (1, 0, steel[4]),
        (2, 0, steel[3]),
        (-1, -1, cw[3]),
        (1, 1, steel[3]),
    ]:
        cv.set(cx + sx, cy + sy, sc)
    cv.set(cx, cy, white[6])                     # gleaming chrome axle hub nut


def draw_mamachari(variant: str = "sora") -> Image.Image:
    """Draw 32x32 (2x2 tiles) iconic Japanese mamachari city bicycle facing right.

    Variants:
      - 'sora': sky-blue step-through frame
      - 'midori': emerald-green step-through frame
      - 'aka': crimson-red step-through frame
    """
    if variant not in ("sora", "midori", "aka"):
        raise ValueError(
            f"Unsupported mamachari variant {variant!r}; expected 'sora', 'midori', or 'aka'"
        )

    R = _get_ramps()
    cv = Canvas(32, 32)

    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    kawara = R["kawara"]
    cw = R["coolwhite"]
    white = R["white"]
    glass = R["glass"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]
    blue = R["blue"]
    green = R["green"]
    maple = R["maple"]

    if variant == "sora":
        fr_hi = glass[6]         # #c4e0e4 gleaming sky-blue tube highlight
        fr_bright = blue[5]      # #a0c0e0 bright sky-blue
        fr_mid = blue[4]         # #6c98cc main sora frame color
        fr_low = blue[3]         # #4470b0 shaded tube underside
        fr_out = blue[2]         # #2c4c90 material-tinted sel-out
    elif variant == "midori":
        fr_hi = green[5]         # #a0dca0 gleaming mint-green highlight
        fr_bright = green[4]     # #68bc74 bright fresh green
        fr_mid = green[3]        # #3c9858 main midori frame color
        fr_low = green[2]        # #247048 shaded tube underside
        fr_out = green[1]        # #164838 material-tinted sel-out
    else:
        fr_hi = red[5]           # #ee9a6a gleaming coral-red highlight
        fr_bright = red[4]       # #d86a44 bright vermilion-red
        fr_mid = red[3]          # #b84434 main aka frame color
        fr_low = red[2]          # #8e2a30 shaded tube underside
        fr_out = maple[2]        # #701c2c material-tinted sel-out

    # 1. Crisp dark-indigo ground contact shadow (y=26..29, x=4..28, ink[0] primary, NO #000000)
    cv.hline(6, 26, 26, ink[0])
    cv.hline(4, 28, 27, ink[0])
    cv.set(4, 27, ink[1])
    cv.set(28, 27, ink[1])
    cv.hline(5, 27, 28, ink[0])
    cv.set(5, 28, ink[1])
    cv.set(27, 28, ink[1])
    cv.hline(8, 24, 29, ink[1])

    # 2. Japanese Rear Box Double Kickstand (両立スタンド) Drawn Behind/Around Rear Tire (x=5..10, y=23..27)
    # Drawn before rear wheel so the 9x9 rear rubber tire keeps its crisp circular bottom contact!
    cv.set(6, 24, steel[4])
    cv.set(5, 25, steel[4])
    cv.set(5, 26, steel[3])
    cv.set(10, 25, steel[3])
    cv.set(11, 26, steel[3])
    cv.hline(5, 11, 27, steel[2])                # horizontal double-stand base bar resting on ground shadow

    # 3. Two Crisp 9x9 Spoked Bicycle Wheels on Horizontal Axle Line (cx=8 & cx=23, cy=22 -> ground y=26)
    _draw_spoked_bike_wheel(cv, 8, 22, R)
    _draw_spoked_bike_wheel(cv, 23, 22, R)
    # Kickstand diagonal front strut latching cleanly up to rear axle (8,22)
    cv.set(7, 23, steel[5])
    cv.set(6, 24, steel[4])

    # 4. Curved Silver Fenders (泥除け) Hugging Rear & Front Wheels (crisp on light & dark bg!)
    # Rear silver fender arc over rear wheel (cx=8, cy=22) + ruby rear reflector
    cv.hline(6, 10, 17, cw[4])                   # 0-deg horizontal top fender crown
    cv.hline(7, 9, 17, white[6])                 # center chrome highlight
    cv.set(5, 18, cw[4])
    cv.set(11, 18, steel[5])
    cv.set(4, 19, steel[5])
    cv.set(12, 19, steel[4])
    cv.vline(3, 20, 22, steel[4])                # rear mudguard skirt behind wheel
    cv.set(3, 21, red[5])                        # ruby rear safety reflector!
    cv.set(12, 20, steel[3])
    cv.set(5, 22, steel[4])                      # thin silver fender stay to rear hub

    # Front silver fender arc over front wheel (cx=23, cy=22)
    cv.hline(21, 25, 17, cw[4])                  # 0-deg horizontal front fender crown
    cv.hline(22, 24, 17, white[6])               # center chrome highlight
    cv.set(20, 18, cw[4])
    cv.set(26, 18, steel[4])
    cv.set(19, 19, steel[5])
    cv.vline(18, 20, 22, steel[4])               # front mudguard trailing edge
    cv.set(18, 23, kuro[2])                      # tiny dark rubber mudflap tip

    # 5. 3/4 Orthographic Rear Steel Luggage Rack (リアキャリア / 荷台, x=3..11, y=14..16)
    # Shows 3/4 flat horizontal top deck (far rail y=14, crossbars y=15, near chrome rail y=16)!
    cv.hline(4, 10, 14, steel[3])                # 0-deg horizontal far rack rail
    cv.hline(3, 11, 15, steel[2])                # recessed 3/4 rack deck
    for rx in (4, 6, 8, 10):
        cv.set(rx, 15, cw[4])                    # transverse steel cross-bars
    cv.hline(3, 11, 16, cw[4])                   # 0-deg horizontal near rack rail
    cv.hline(5, 9, 16, white[6])                 # sunlit center chrome gleam
    cv.set(3, 15, steel[4])
    cv.set(3, 16, steel[4])                      # crisp metallic left tip (visible on white bg!)
    cv.set(11, 16, steel[4])
    # Diagonal steel rack support stays down to rear hub (8,22)
    cv.set(5, 17, steel[3])
    cv.set(9, 17, steel[4])
    cv.set(9, 18, steel[3])

    # 6. Curved Step-Through Colored Mamachari Frame, Front Fork & Full Chaincase
    # Seat tube descending from under saddle (12,14) to bottom bracket (14,21)
    cv.set(12, 14, steel[4])                     # chrome seatpost
    cv.set(12, 15, fr_hi)
    cv.set(12, 16, fr_bright)
    cv.set(13, 17, fr_bright)
    cv.set(13, 18, fr_mid)
    cv.set(13, 19, fr_mid)
    cv.set(14, 20, fr_mid)

    # Rear seat-stay connecting frame (12,16) to rear axle (8,22)
    cv.set(11, 17, fr_bright)
    cv.set(10, 18, fr_mid)
    cv.set(10, 19, fr_mid)
    cv.set(9, 20, fr_low)

    # Head tube (x=20..21, y=11..15) & painted front fork blades descending to front axle (23,22)
    cv.hline(20, 21, 11, steel[4])               # upper headset collar
    cv.set(20, 11, white[6])
    cv.hline(20, 21, 12, fr_hi)
    cv.hline(20, 21, 13, fr_bright)
    cv.hline(20, 21, 14, fr_mid)
    cv.set(21, 15, fr_low)
    # Front fork down to front hub (23, 22)
    cv.set(21, 16, fr_bright)
    cv.set(21, 17, fr_mid)
    cv.set(22, 18, fr_bright)
    cv.set(22, 19, fr_mid)
    cv.set(22, 20, fr_mid)
    cv.set(23, 21, fr_low)

    # Smooth curved U-shaped low step-through frame swooping from head tube (19,14) to BB (14,20)
    for fx, fy, fc in [
        (19, 14, fr_hi), (19, 15, fr_mid),
        (18, 16, fr_hi), (18, 17, fr_mid), (19, 16, fr_low),
        (17, 18, fr_bright), (17, 19, fr_low), (18, 18, fr_low),
        (16, 19, fr_bright), (16, 20, fr_mid),
        (15, 20, fr_hi), (14, 20, fr_bright),
    ]:
        cv.set(fx, fy, fc)

    # Enclosed Japanese mamachari full chain guard (フルチェーンケース, x=8..16, y=21..23)
    cv.hline(9, 15, 21, fr_hi)                   # 0-deg horizontal top of chaincase
    cv.hline(8, 16, 22, fr_mid)
    cv.set(16, 22, fr_low)                       # rounded right crankset cap
    cv.hline(9, 15, 23, fr_out)                  # 0-deg horizontal bottom of chaincase
    cv.set(8, 22, white[6])                      # rear axle chrome nut
    # Chrome pedal crank arm & dark rubber pedal at bottom bracket (x=15..16, y=22..24)
    cv.set(15, 22, white[6])
    cv.set(15, 23, steel[4])
    cv.hline(14, 16, 24, kuro[2])                # horizontal flat foot pedal
    cv.set(15, 24, orange[4])                    # tiny amber pedal side reflector

    # 7. Plump Dark Ergonomic Mamachari Saddle in 3/4 View (サドル, x=10..14, y=11..13)
    cv.hline(10, 13, 11, kuro[3])                # sunlit 3/4 saddle top leather surface
    cv.set(11, 11, kuro[4])
    cv.hline(10, 14, 12, kuro[2])                # wide rear cushion + tapered nose on right
    cv.hline(10, 13, 13, kuro[1])                # shaded lower saddle skirt
    cv.set(10, 13, steel[4])                     # rear saddle coil spring glint

    # 8. 3/4 Orthographic Twin Handlebars (カマキリハンドル showing BOTH far & near grips!)
    # Far (north) handlebar arm & dark grip (y=5..7, x=16..20)
    cv.hline(16, 17, 5, kuro[2])                 # far 0-deg horizontal rubber grip
    cv.set(16, 5, kuro[3])
    cv.set(18, 5, steel[4])                      # far chrome bar bend
    cv.set(19, 6, steel[4])
    cv.set(20, 7, steel[4])

    # Upright chrome steering stem with crisp dark-silver cylinder edge (x=20..21, y=8..10)
    cv.vline(20, 8, 10, cw[5])
    cv.set(20, 9, white[6])
    cv.vline(21, 8, 10, steel[3])                # stem shadow bevel so it reads on white bg!

    # Near (south) handlebar arm & dark grip + silver brake lever (y=8..9, x=16..19)
    cv.set(19, 8, cw[5])                         # near chrome bar sweep
    cv.set(18, 8, steel[5])
    cv.hline(16, 17, 8, kuro[3])                 # near 0-deg horizontal rubber grip
    cv.hline(16, 17, 9, kuro[1])
    cv.set(18, 9, steel[3])                      # front brake lever
    cv.set(19, 7, yellow[4])                     # tiny brass bicycle bell on bar

    # 9. 3/4 Orthographic Wire Front Shopping Basket (前カゴ, x=22..29, y=9..15) + Headlamp
    # Strictly 0-degree horizontal top rims showing 3/4 open basket mouth (y=9..11)!
    cv.hline(22, 28, 9, steel[3])                # 0-deg horizontal far top wire rim
    cv.hline(23, 28, 10, kawara[3])              # visible 3/4 open interior back wall
    for mx in (24, 26, 28):
        cv.set(mx, 10, steel[2])                 # far interior mesh depth
    cv.hline(22, 29, 11, cw[5])                  # 0-deg horizontal near top wire rim!
    cv.hline(24, 27, 11, white[6])               # sunlit center rim highlight
    cv.set(29, 11, steel[4])                     # crisp right corner tip
    cv.vline(22, 10, 15, steel[4])               # left basket corner wire
    cv.vline(29, 12, 14, steel[4])               # right front basket corner wire

    # Open-look wire lattice body (x=23..28, y=12..14) + 0-deg horizontal flat wire floor (y=15)
    for by in range(12, 15):
        for bx in range(23, 29):
            if by == 13:
                cv.set(bx, by, cw[4] if bx % 2 == 1 else steel[4])  # horizontal mid-rib wire
            elif bx in (24, 26, 28):
                cv.set(bx, by, steel[4])         # vertical wire struts
            else:
                cv.set(bx, by, kawara[2])        # dark recessed wire-mesh cell
    cv.hline(22, 28, 15, steel[4])               # 0-deg horizontal basket bottom wire frame
    # Basket support bracket & fork dynamo headlamp (x=21..23, y=15..16)
    cv.set(21, 15, steel[3])
    cv.set(22, 16, steel[3])
    cv.set(23, 16, yellow[4])                    # glowing front dynamo headlamp housing
    cv.set(24, 16, yellow[5])                    # bright headlamp beam lens!

    return cv.im


def build_street_track_preview_1x() -> Image.Image:
    """Compose all 3 commuter trains on ballasted tracks + 3 mamachari bikes on station street (1x)."""
    R = _get_ramps()
    asphalt = R["asphalt"]
    tarmac = R["tarmac"]
    pavement = R["pavement"]
    concrete = R["concrete"]
    stone = R["stone"]
    steel = R["steel"]
    cw = R["coolwhite"]
    lane = R["lane"]
    white = R["white"]
    yellow = R["yellow"]
    cedar = R["cedar"]
    foliage = R["foliage"]

    # 16px tile-aligned 1x diorama canvas: 176x208 (11x13 tiles -> 704x832 at 4x)
    w, h = 176, 208
    cv = Canvas(w, h)

    # Top station platform edge / concrete retaining wall (y=0..5)
    cv.rect(0, 0, w - 1, 3, concrete[4])
    for x in range(0, w, 16):
        cv.vline(x, 0, 3, concrete[3])
    cv.hline(0, w - 1, 2, yellow[4])             # yellow platform safety line
    cv.hline(0, w - 1, 4, concrete[5])
    cv.hline(0, w - 1, 5, concrete[1])

    # Railway crushed-stone ballast bed for 3 parallel JR commuter tracks (y=6..155)
    for y in range(6, 156):
        base = stone[1] if (y % 3 != 0) else pavement[1]
        cv.hline(0, w - 1, y, base)
        for x in range((y * 5) % 7, w, 7):
            cv.set(x, y, stone[2] if (x + y) % 2 == 0 else concrete[1])

    # Three horizontal ballasted rail tracks aligned directly under each train's bogie wheels!
    train_ys = (6, 56, 106)
    for ty in train_ys:
        rail_far_y = ty + 39
        rail_near_y = ty + 42
        # Pre-stressed concrete / wooden sleepers (枕木) across ballast
        for sx in range(3, w - 2, 6):
            cv.rect(sx, rail_far_y - 1, sx + 2, rail_near_y + 1, concrete[2])
            cv.hline(sx, sx + 2, rail_far_y - 1, concrete[3])
            cv.set(sx + 1, rail_far_y + 1, cedar[2])
        # Far steel rail & gleaming near steel rail
        cv.hline(0, w - 1, rail_far_y, steel[4])
        cv.hline(0, w - 1, rail_near_y, cw[4])
        cv.hline(0, w - 1, rail_near_y + 1, steel[1])

    # Low trackside concrete boundary curb & station-front sidewalk with yellow tactile paving (y=156..165)
    cv.hline(0, w - 1, 156, concrete[5])
    cv.hline(0, w - 1, 157, concrete[3])
    cv.rect(0, 158, w - 1, 163, pavement[4])
    for x in range(0, w, 16):
        cv.vline(x, 158, 163, pavement[3])
    for x in range(8, w - 8, 24):
        cv.rect(x, 160, x + 7, 161, yellow[4])
    cv.hline(0, w - 1, 164, pavement[5])         # bright sidewalk curb
    cv.hline(0, w - 1, 165, asphalt[1])          # street gutter shadow

    # Station-front asphalt roadway & dedicated Japanese blue-marked cycle lane (y=166..203)
    for y in range(166, 204):
        base = tarmac[2] if (y % 4 != 0) else tarmac[3]
        cv.hline(0, w - 1, y, base)
        for x in range((y * 7) % 11, w, 13):
            cv.set(x, y, tarmac[1] if (x + y) % 2 == 0 else tarmac[4])

    # Crisp Japanese white roadway edge lines & dashed cycle-lane markings
    cv.hline(0, w - 1, 168, lane[5])
    for x in range(8, w - 8, 22):
        cv.hline(x, min(w - 6, x + 11), 200, white[5])
    # Bottom planted verge / curb (y=204..207)
    cv.hline(0, w - 1, 204, pavement[5])
    cv.hline(0, w - 1, 205, pavement[3])
    cv.rect(0, 206, w - 1, 207, foliage[2])

    scene = cv.im
    # Composite all 3 commuter train variants ('g', 'y', 'b') on the 3 parallel tracks
    for ty, var in zip(train_ys, ("g", "y", "b")):
        scene.alpha_composite(draw_jp_train(variant=var), (24, ty))

    # Composite all 3 mamachari bicycle variants ('sora', 'midori', 'aka') along the station street
    for idx, var in enumerate(("sora", "midori", "aka")):
        scene.alpha_composite(draw_mamachari(variant=var), (20 + idx * 52, 169))

    return scene


def _format_report(label: str, rep: SpriteReport) -> str:
    return (
        f"{label}: size={rep.width}x{rep.height} opaque={rep.opaque_pixels} "
        f"colors={rep.unique_colors} pv={rep.palette_violations} av={rep.alpha_violations} "
        f"pure_black={rep.pure_black_pixels} dark_outline={rep.dark_outline_ratio:.2f} "
        f"flat_rect={rep.flat_rect_ratio:.2f} oklab_dl={rep.oklab_dl_span:.2f} "
        f"adj_dl={rep.adj_oklab_dl:.2f} sha256={rep.pixel_sha256} ok={rep.ok}"
    )


def main() -> None:
    out_dir = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else DEFAULT_OUT_DIR
    pieces_dir = out_dir / "pieces"
    pieces_dir.mkdir(parents=True, exist_ok=True)

    allowed_rgb = load_palette(PALETTE_PATH)

    # 1. Save & verify canonical primary sprites + 4x previews
    train_g = draw_jp_train("g")
    bike_sora = draw_mamachari("sora")

    train_1x_path = pieces_dir / "jp-veh-train-jp-g.png"
    bike_1x_path = pieces_dir / "jp-veh-mamachari-jp-sora.png"
    train_4x_path = out_dir / "jp-veh-train-jp-g_4x.png"
    bike_4x_path = out_dir / "jp-veh-mamachari-jp-sora_4x.png"
    preview_4x_path = out_dir / "preview_jp_b3_4x.png"

    assert train_g.size == (128, 48), f"Expected (128, 48), got {train_g.size}"
    assert bike_sora.size == (32, 32), f"Expected (32, 32), got {bike_sora.size}"

    train_g.save(train_1x_path)
    bike_sora.save(bike_1x_path)
    train_g.resize((128 * 4, 48 * 4), Image.Resampling.NEAREST).save(train_4x_path)
    bike_sora.resize((32 * 4, 32 * 4), Image.Resampling.NEAREST).save(bike_4x_path)

    preview_1x = build_street_track_preview_1x()
    preview_1x.resize((preview_1x.width * 4, preview_1x.height * 4), Image.Resampling.NEAREST).save(
        preview_4x_path
    )

    print("=== Primary Canonical Pieces ===")
    for label, path, uclass in [
        ("pieces/jp-veh-train-jp-g.png", train_1x_path, None),
        ("pieces/jp-veh-mamachari-jp-sora.png", bike_1x_path, "bike-side"),
    ]:
        rep = verify_sprite(
            path,
            allowed_rgb,
            forbid_pure_black=True,
            urban_class=uclass,
            check_craft=True,
        )
        print(_format_report(label, rep))
        if not rep.ok or rep.palette_violations or rep.alpha_violations or rep.pure_black_pixels:
            raise SystemExit(f"Verification failed for {label}: {rep.errors}")

    # 2. Verify ALL 6 variants (train g/y/b + mamachari sora/midori/aka) via verify_sprite
    print("\n=== All 6 Variants Verification ===")
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        for v in ("g", "y", "b"):
            tp = tmp_dir / f"jp-veh-train-jp-{v}.png"
            draw_jp_train(v).save(tp)
            trep = verify_sprite(
                tp,
                allowed_rgb,
                forbid_pure_black=True,
                urban_class=None,
                check_craft=True,
            )
            print(_format_report(f"jp_train(variant={v!r})", trep))
            if not trep.ok or trep.palette_violations or trep.alpha_violations or trep.pure_black_pixels:
                raise SystemExit(f"Verification failed for jp_train({v}): {trep.errors}")

        for v in ("sora", "midori", "aka"):
            bp = tmp_dir / f"jp-veh-mamachari-jp-{v}.png"
            draw_mamachari(v).save(bp)
            brep = verify_sprite(
                bp,
                allowed_rgb,
                forbid_pure_black=True,
                urban_class="bike-side",
                check_craft=True,
            )
            print(_format_report(f"mamachari(variant={v!r})", brep))
            if not brep.ok or brep.palette_violations or brep.alpha_violations or brep.pure_black_pixels:
                raise SystemExit(f"Verification failed for mamachari({v}): {brep.errors}")

    # 3. Verify 4x preview images also have zero palette/alpha/pure_black violations
    print("\n=== 4x Previews Verification ===")
    for label, p4 in [
        ("jp-veh-train-jp-g_4x.png", train_4x_path),
        ("jp-veh-mamachari-jp-sora_4x.png", bike_4x_path),
        ("preview_jp_b3_4x.png", preview_4x_path),
    ]:
        rep4 = verify_sprite(p4, allowed_rgb, forbid_pure_black=True)
        print(_format_report(label, rep4))
        if not rep4.ok or rep4.palette_violations or rep4.alpha_violations or rep4.pure_black_pixels:
            raise SystemExit(f"Verification failed for {label}: {rep4.errors}")


if __name__ == "__main__":
    main()
