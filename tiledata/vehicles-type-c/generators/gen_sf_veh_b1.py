#!/usr/bin/env python3
"""WAVE 3A (`sf_station` vehicle remake) — Type C Orthographic 3/4 Sci-Fi Colony Vehicles (Batch B1).

Generates 2 canonical Type C Orthographic 3/4 Sci-Fi Space Colony / Station vehicle
chassis (facing RIGHT, 100% horizontal 0-degree edges on roof hull, cargo pod,
beltline, and chassis sill, >=20% flat top roof/hull deck, sloped panoramic glass
cockpit visor, vertical right-facing nose, dark-indigo `ink[0]` ground shadow,
ZERO `#000000`):

  1. `pieces/sf-veh-shuttle-pod-a.png` (80x32, 5x2 tiles)
     Sleek pressurized sci-fi colony street pod utility truck facing right:
     clearly visible flat pearl-white ceramic roof (`y=4..10`) with solar panel
     tile & amber beacon, clean white/coolwhite aerodynamic hull with bright
     orange-amber NASA stripe & glowing cyan thrusters/trim, wide tinted blue
     cockpit visor on right nose, sleek dark hover/maglev wheel pods on horizontal
     axle, crisp ground shadow.
     Callable: `draw_sf_pod_truck(variant="a")`
       - "a": NASA-white/orange orbital utility street pod truck
       - "b": silver/cyan colony medical/security hover-pod

  2. `pieces/sf-veh-cargo-rover-a.png` (96x48, 6x3 tiles)
     Heavy 6-wheel sci-fi colony cargo rover facing right:
     clearly visible flat white armored upper hull roof (`y=4..14`) with comms
     dish, solar array & glowing cyan status strip, pressurized rear cargo bay
     (`x=4..60`) with orange hazard stripe & airlock hatch, angled forward
     flight-deck cab (`x=62..92`) with golden-tinted panoramic glass visor &
     dual LED floodlights, 3 oversized ribbed all-terrain rover tires on
     horizontal axle, crisp ground shadow.
     Callable: `draw_sf_cargo_rover(variant="a")`
       - "a": white/orange 6x6 pressurized lunar colony cargo rover with solar/comms roof pod
       - "b": industrial yellow/steel mining 6x6 rover

Verifies ALL 4 variants pass `pv=0, av=0, pure_black=0` against `fable-city.json`.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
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


# =============================================================================
# 1. SCI-FI COLONY STREET POD UTILITY TRUCK (80x32, 5x2 tiles)
# =============================================================================


def _draw_pod_shadow(cv: Canvas, R: dict[str, list[RGBA]]) -> None:
    """Dark-indigo grounded contact shadow (y=25..29, x=8..72) using ink[0] + subtle maglev glow."""
    ink = R["ink"]
    asphalt = R["asphalt"]
    teal = R["teal"]
    glass = R["glass"]

    cv.hline(12, 70, 25, asphalt[0])
    cv.hline(9, 71, 26, ink[0])
    cv.hline(8, 72, 27, ink[0])
    cv.set(8, 27, ink[1])
    cv.set(72, 27, ink[1])
    cv.hline(10, 71, 28, ink[0])
    cv.set(10, 28, asphalt[0])
    cv.set(71, 28, asphalt[0])
    cv.hline(14, 68, 29, ink[1])
    cv.set(14, 29, asphalt[0])
    cv.set(68, 29, asphalt[0])

    # Subtle cyan maglev reflection directly under the two hover-wheel pods (cx=22, cx=57)
    for cx in (22, 57):
        cv.hline(cx - 4, cx + 4, 27, teal[0])
        cv.hline(cx - 2, cx + 2, 27, glass[1])
        cv.hline(cx - 3, cx + 3, 28, teal[0])


def _draw_maglev_wheel_pod(
    cv: Canvas,
    cx: int,
    cy: int,
    R: dict[str, list[RGBA]],
    *,
    shroud_hi: RGBA,
    shroud_mid: RGBA,
) -> None:
    """Sleek dark hover/maglev wheel pod centered at (cx, cy=23) on horizontal axle."""
    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    glass = R["glass"]
    teal = R["teal"]
    white = R["white"]

    # Upper horizontal wheelhouse shroud lip (y=19..20)
    cv.hline(cx - 5, cx + 5, cy - 4, shroud_hi)
    cv.hline(cx - 6, cx + 6, cy - 3, shroud_mid)

    # Recessed dark-indigo wheel-well void (y=20..24)
    cv.hline(cx - 6, cx + 6, cy - 2, ink[0])
    cv.hline(cx - 7, cx + 7, cy - 1, ink[0])
    cv.hline(cx - 7, cx + 7, cy, ink[0])

    # Sleek enclosed dark carbon-titanium maglev rotor pod (width 11px, height 7px: y=20..26)
    pod_spans = {
        -3: 4,
        -2: 5,
        -1: 5,
        0: 5,
        1: 5,
        2: 4,
        3: 3,
    }
    for dy, hw in pod_spans.items():
        for dx in range(-hw, hw + 1):
            if dy == 3 or abs(dx) == hw:
                c = ink[0] if dy >= 1 else kuro[1]
            elif dy == -3:
                c = steel[3]
            elif dy == -2 and abs(dx) <= 3:
                c = kuro[3]
            else:
                c = kuro[1]
            cv.set(cx + dx, cy + dy, c)

    # Glowing cyan magnetic levitation stator ring & core inside the pod
    cv.hline(cx - 3, cx + 3, cy - 1, glass[3])
    cv.hline(cx - 2, cx + 2, cy - 1, glass[5])
    cv.hline(cx - 3, cx + 3, cy, teal[3])
    cv.set(cx - 2, cy, glass[6])
    cv.set(cx, cy, white[6])  # bright maglev hub core
    cv.set(cx + 2, cy, glass[6])
    cv.hline(cx - 3, cx + 3, cy + 1, glass[4])
    cv.hline(cx - 2, cx + 2, cy + 2, teal[4])

    # Brushed titanium horizontal center axle clamp brackets
    cv.set(cx - 4, cy, steel[4])
    cv.set(cx + 4, cy, steel[4])


def draw_sf_pod_truck(variant: str = "a") -> Image.Image:
    """Draw 80x32 (5x2) Sci-Fi Colony Street Pod Utility Truck in Type C Ortho 3/4 facing right.

    Variants:
      - 'a': NASA-white/orange orbital utility street pod truck with pearl-white ceramic roof,
             solar panel tile, amber beacon, orange-amber NASA waist stripe, cyan thrusters/trim.
      - 'b': Silver/cyan colony medical/security hover-pod with brushed titanium hull,
             solar panel tile, cyan/red dual emergency beacon, glowing cyan horizon stripe,
             and crisp colony medical-rescue emblem.
    """
    if variant not in ("a", "b"):
        raise ValueError(f"Unsupported sf_pod_truck variant {variant!r}; expected 'a' or 'b'")

    R = _get_ramps()
    cv = Canvas(80, 32)

    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    tile = R["tile"]
    kawara = R["kawara"]
    cw = R["coolwhite"]
    white = R["white"]
    glass = R["glass"]
    teal = R["teal"]
    blue = R["blue"]
    navy = R["navy"]
    orange = R["orange"]
    yellow = R["yellow"]
    red = R["red"]

    is_nasa = variant == "a"

    # 1. Grounded contact shadow (y=25..29)
    _draw_pod_shadow(cv, R)

    # Material palette per variant
    if is_nasa:
        roof_out = kawara[1]
        roof_hi = white[6]
        roof_main = white[5]
        roof_mid = cw[4]
        roof_seam = cw[2]
        hull_hi = white[6]
        hull_main = white[5]
        hull_mid = cw[4]
        hull_low = cw[3]
        hull_dark = cw[1]
        shroud_hi, shroud_mid = cw[4], steel[2]
    else:
        roof_out = kawara[1]
        roof_hi = cw[5]
        roof_main = steel[6]
        roof_mid = tile[5]
        roof_seam = steel[3]
        hull_hi = cw[5]
        hull_main = steel[6]
        hull_mid = steel[5]
        hull_low = tile[4]
        hull_dark = steel[2]
        shroud_hi, shroud_mid = tile[5], steel[2]

    # 2. Clearly Visible Flat Ceramic/Titanium Roof Deck (y=4..10 -> 7px tall = 32% of body height!)
    # Strictly 0-degree horizontal north roof outline (y=4) and south roof eave (y=10)
    roof_spans: dict[int, tuple[int, int]] = {
        4: (11, 62),
        5: (10, 63),
        6: (9, 64),
        7: (9, 64),
        8: (9, 64),
        9: (9, 64),
        10: (9, 64),
    }
    for ry, (rx0, rx1) in roof_spans.items():
        if ry == 4:
            cv.hline(rx0, rx1, ry, roof_out)
        elif ry == 5:
            cv.hline(rx0, rx1, ry, roof_hi)
        elif ry in (6, 7):
            cv.hline(rx0, rx1, ry, roof_main)
        elif ry == 8:
            cv.hline(rx0, rx1, ry, roof_mid)
        elif ry == 9:
            cv.hline(rx0, rx1, ry, roof_seam)
        elif ry == 10:
            cv.hline(rx0, rx1, ry, roof_hi)  # sunlit 0-degree south roof crown eave
        cv.set(rx0, ry, roof_out)
        if ry <= 5:
            cv.set(rx1, ry, roof_out)

    # Transverse structural ceramic roof expansion ribs
    cv.vline(13, 5, 9, roof_seam)
    cv.vline(43, 5, 9, roof_seam)
    cv.vline(44, 5, 9, roof_hi)

    # Embedded Photovoltaic Solar Panel Tile on Flat Roof (x=16..37, y=5..9)
    cv.rect(16, 5, 37, 9, kuro[1])
    cv.hline(16, 37, 9, roof_seam)
    # 3 solar cell modules across (x=17..22, 24..29, 31..36), 2 rows (y=6, y=7..8)
    for sx0 in (17, 24, 31):
        cv.hline(sx0, sx0 + 5, 6, blue[2])
        cv.hline(sx0, sx0 + 5, 7, navy[2])
        cv.hline(sx0, sx0 + 5, 8, blue[1])
        # Diagonal photovoltaic specular sky glints
        cv.set(sx0 + 1, 6, glass[5])
        cv.set(sx0 + 2, 6, blue[4])
        cv.set(sx0 + 2, 7, glass[4])
        cv.set(sx0 + 3, 7, blue[3])
        cv.set(sx0 + 4, 8, blue[2])
    # Silver busbar dividers between solar cells
    cv.vline(23, 6, 8, steel[4])
    cv.vline(30, 6, 8, steel[4])
    cv.hline(17, 36, 7, tile[3])
    for sx0 in (17, 24, 31):
        cv.set(sx0 + 2, 7, glass[4])

    # Circular micro-sensor / telemetry puck behind cab seam (x=39..41, y=6..8)
    cv.rect(39, 6, 41, 8, steel[3])
    cv.hline(39, 40, 6, roof_hi)
    cv.set(40, 7, glass[5])

    # Rooftop Strobe Beacon (x=48..55, y=3..7) + Micro Comms Antenna (x=46, y=2..5)
    cv.set(46, 2, glass[6] if not is_nasa else orange[5])
    cv.vline(46, 3, 4, steel[4])
    cv.set(46, 5, kuro[2])

    # 1px beacon contact shadow on roof
    cv.hline(49, 55, 8, roof_seam)
    cv.rect(48, 6, 55, 7, steel[2])
    if is_nasa:
        # Glowing Amber Orbital Utility Beacon
        cv.hline(49, 54, 3, orange[1])
        cv.hline(48, 55, 4, orange[3])
        cv.hline(49, 54, 4, orange[5])
        cv.set(51, 4, yellow[5])
        cv.set(52, 4, white[6])  # bright strobe filament core
        cv.hline(48, 55, 5, orange[4])
        cv.set(50, 5, yellow[4])
        cv.set(53, 5, yellow[5])
    else:
        # Cyan + Medical-Red Colony Emergency Strobe Bar
        cv.hline(49, 54, 3, kawara[1])
        cv.hline(48, 51, 4, glass[5])
        cv.set(50, 4, white[6])
        cv.hline(52, 55, 4, red[4])
        cv.set(53, 4, white[6])
        cv.hline(48, 51, 5, teal[4])
        cv.hline(52, 55, 5, red[3])

    # 3. Sloped Panoramic Tinted-Blue Cockpit Visor on Right Nose (x=46..71, y=5..16)
    # Front panoramic canopy slope descending from roof front (63,5) to right nose brow (71,13)
    visor_slope = [
        (64, 5),
        (65, 6),
        (66, 7),
        (67, 8),
        (68, 9),
        (69, 10),
        (70, 11),
        (71, 12),
    ]
    for vx, vy in visor_slope:
        cv.set(vx, vy, kawara[1])
        # Fill panoramic front glass downward to nose cowl y=15
        for fy in range(vy + 1, 16):
            c = glass[1] if fy <= 11 else glass[2]
            if vx >= 69 and fy in (11, 12, 13):
                c = glass[4]
            cv.set(vx, fy, c)

    # Wrap-around side + front cockpit visor bay (x=46..64, y=11..15)
    for wy in range(11, 16):
        base_g = glass[0] if wy <= 12 else (glass[1] if wy <= 14 else glass[2])
        cv.hline(46, 64, wy, base_g)

    # Top rubber canopy seal directly under flat roof eave (y=11)
    cv.hline(46, 63, 11, kuro[1])
    # Angled dark canopy mullion post separating side cockpit pane from wrap-around nose visor
    for step in range(5):
        cv.set(59 + (step // 2), 11 + step, kuro[1])
        cv.set(60 + (step // 2), 11 + step, glass[3])

    # Crisp diagonal orbital sky reflections across side & front panoramic blue visor
    for d in range(4):
        cv.set(49 + d, 14 - d, glass[5])
        cv.set(50 + d, 14 - d, glass[3])
    for d in range(5):
        cv.set(63 + d, 14 - d, glass[6] if d in (1, 2, 3) else glass[5])
        cv.set(64 + d, 14 - d, glass[4])
    cv.set(66, 11, white[6])  # crisp specular orbital sun glint on panoramic nose visor

    # Interior illuminated sci-fi HUD dashboard & pilot seat hint inside visor
    cv.hline(61, 63, 14, teal[4] if not is_nasa else orange[4])
    cv.set(55, 14, glass[4])
    cv.vline(47, 13, 14, steel[2])  # pilot headrest silhouette

    # 4. Pressurized Aerodynamic Side Hull & Rear Cargo Pod (x=8..71, y=11..23)
    # Upper rear pressurized cargo hull wall (x=9..45, y=11..15)
    cv.hline(9, 45, 11, hull_mid)
    cv.hline(9, 45, 12, hull_hi)
    cv.hline(9, 45, 13, hull_main)
    cv.hline(9, 45, 14, hull_main)
    cv.hline(9, 45, 15, hull_mid)

    # Sculpted structural C/B-pillar collar between cargo pod and cockpit visor (x=43..45, y=11..15)
    cv.vline(43, 11, 15, hull_dark)
    cv.vline(44, 11, 15, hull_hi)
    cv.vline(45, 11, 15, kuro[2])

    # Recessed Modular Pressurized Cargo Bay Door (x=15..35, y=12..20) & Porthole
    cv.vline(15, 12, 15, hull_dark)
    cv.vline(35, 12, 15, hull_dark)
    cv.hline(16, 34, 12, hull_low)
    # Small reinforced circular/square sensor porthole on cargo bay (x=38..40, y=12..14)
    cv.rect(38, 12, 40, 14, kuro[1])
    cv.set(39, 13, glass[5])
    cv.set(40, 13, glass[2])

    if not is_nasa:
        # Variant 'b': Crisp Colony Medical/Rescue emblem on silver cargo bay door (x=24..26, y=12..14)
        cv.rect(23, 12, 27, 14, white[6])
        cv.hline(24, 26, 13, red[4])
        cv.vline(25, 12, 14, red[4])
    else:
        # Variant 'a': Crisp NASA-style recessed louver & micro-stencil ticks on pearl-white cargo door
        for lx in (18, 20, 22):
            cv.set(lx, 13, hull_dark)
        cv.hline(28, 32, 13, blue[3])  # orbital agency micro-insignia bar
        cv.set(30, 13, red[4])

    # Strictly 0-Degree Horizontal Beltline & Signature Waist Stripe (y=16..18, x=9..71)
    if is_nasa:
        # Bright Orange-Amber NASA Orbital Stripe (y=16..17) + pearl-white separator (y=18)
        cv.hline(9, 71, 16, orange[5])
        cv.hline(9, 16, 16, orange[4])
        cv.hline(9, 71, 17, orange[4])
        cv.hline(46, 68, 17, orange[3])
        # Diagonal dark aerospace telemetry ticks near rear of NASA stripe
        for tx in (12, 15, 18):
            cv.set(tx, 16, kuro[2])
            cv.set(tx - 1, 17, kuro[2])
        cv.hline(9, 71, 18, white[6])
    else:
        # Glowing Cyan-Teal Colony Security/Medical Horizon Stripe (y=16..17) + silver trim (y=18)
        cv.hline(9, 71, 16, glass[6])
        cv.hline(9, 20, 16, glass[5])
        cv.hline(9, 71, 17, teal[4])
        cv.hline(46, 68, 17, teal[3])
        for tx in (12, 15, 18):
            cv.set(tx, 16, steel[1])
            cv.set(tx - 1, 17, steel[1])
        cv.hline(9, 71, 18, cw[5])

    # Lower Hull Skirt & Glowing Cyan Plasma Trim Strip (y=19..23, x=9..71) — 100% 0-degree horizontal!
    cv.hline(9, 71, 19, hull_main)
    cv.hline(9, 71, 20, hull_low)
    # Recessed cargo door lower seam & pressure latch bar
    cv.vline(15, 18, 20, hull_dark)
    cv.vline(35, 18, 20, hull_dark)
    cv.vline(43, 18, 21, hull_dark)
    cv.hline(23, 27, 19, steel[2])
    cv.hline(24, 26, 19, orange[4] if is_nasa else glass[6])

    # Continuous horizontal glowing cyan trim channel along lower skirt (y=21)
    cv.hline(10, 70, 21, kuro[1])
    for gx in range(11, 70):
        if gx % 4 != 0:
            cv.set(gx, 21, glass[5] if (gx % 8 != 2) else glass[6])
        else:
            cv.set(gx, 21, teal[3])

    # Strictly 0-degree horizontal dark titanium chassis sill (y=22..23)
    cv.hline(10, 71, 22, steel[2])
    cv.hline(11, 70, 23, ink[0])

    # 5. Twin Rear Glowing Cyan Ion Thrusters on Left Tail (x=5..10, y=12..21)
    # Armored dark thruster cowling protruding cleanly on left rear face
    cv.rect(7, 12, 9, 21, kuro[1])
    cv.hline(7, 9, 12, steel[4])
    cv.hline(7, 9, 17, steel[3])
    cv.hline(7, 9, 21, ink[0])
    cv.set(9, 11, red[4])  # upper rear position brake strobe
    # Upper ion thruster nozzle (y=13..15)
    cv.set(6, 13, steel[3])
    cv.set(6, 15, steel[2])
    cv.set(7, 14, teal[4])
    cv.set(6, 14, glass[6])
    cv.set(5, 14, white[6])  # glowing cyan-white ion plume core
    cv.set(5, 13, glass[4])
    cv.set(5, 15, teal[3])
    # Lower ion thruster nozzle (y=18..20)
    cv.set(6, 18, steel[3])
    cv.set(6, 20, steel[2])
    cv.set(7, 19, teal[4])
    cv.set(6, 19, glass[6])
    cv.set(5, 19, white[6])
    cv.set(5, 18, glass[4])
    cv.set(5, 20, teal[3])

    # 6. Strictly Vertical Right-Facing Nose Face (x=69..73, y=13..22 — ZERO diagonal skew!)
    cv.vline(72, 13, 21, kawara[1])
    # Wrap-around LED headlight / forward sensor array (x=69..72, y=16..18)
    cv.rect(69, 16, 72, 17, kuro[1])
    cv.hline(70, 72, 16, white[6])
    cv.set(72, 17, glass[6])
    cv.set(71, 17, glass[5])
    cv.set(69, 17, orange[5] if is_nasa else teal[5])  # side corner marker LED
    # Vertical front bumper & forward attitude RCS micro-thruster port (x=70..73, y=19..22)
    cv.rect(70, 19, 72, 22, kuro[2])
    cv.hline(70, 72, 19, steel[4])
    cv.vline(73, 19, 21, kuro[1])
    cv.set(72, 20, glass[6])  # forward RCS docking sensor glow
    cv.hline(70, 72, 22, ink[0])

    # 7. Two Sleek Dark Hover/Maglev Wheel Pods on Horizontal Axle (cx=22 & cx=57, cy=23)
    for cx in (22, 57):
        _draw_maglev_wheel_pod(
            cv,
            cx,
            23,
            R,
            shroud_hi=shroud_hi,
            shroud_mid=shroud_mid,
        )

    return cv.im


# =============================================================================
# 2. HEAVY 6x6 SCI-FI COLONY CARGO ROVER (96x48, 6x3 tiles)
# =============================================================================


def _draw_rover_shadow(cv: Canvas, R: dict[str, list[RGBA]]) -> None:
    """Dark-indigo grounded contact shadow (y=39..45, x=5..92) using ink[0] (NO #000000)."""
    ink = R["ink"]
    asphalt = R["asphalt"]

    cv.hline(8, 89, 39, asphalt[0])
    cv.hline(6, 91, 40, ink[0])
    cv.hline(5, 92, 41, ink[0])
    cv.hline(5, 92, 42, ink[0])
    cv.hline(6, 91, 43, ink[0])
    cv.set(6, 43, ink[1])
    cv.set(91, 43, ink[1])
    cv.hline(9, 89, 44, ink[1])
    cv.set(9, 44, asphalt[0])
    cv.set(89, 44, asphalt[0])
    cv.hline(13, 85, 45, asphalt[0])


def _draw_rover_tire(
    cv: Canvas,
    cx: int,
    cy: int,
    R: dict[str, list[RGBA]],
    *,
    hub_accent: RGBA,
    hub_hi: RGBA,
) -> None:
    """Oversized 13x13 ribbed all-terrain lunar/colony rover tire centered at (cx, cy=36)."""
    ink = R["ink"]
    kuro = R["kuro"]
    asphalt = R["asphalt"]
    steel = R["steel"]
    cw = R["coolwhite"]

    # Trapezoidal armored wheel-arch cutout + hydraulic suspension strut above tire (y=29..36)
    arch_spans = {
        -7: 4,
        -6: 6,
        -5: 7,
        -4: 7,
        -3: 7,
        -2: 7,
        -1: 7,
        0: 7,
    }
    for dy, hw in arch_spans.items():
        cv.hline(cx - hw, cx + hw, cy + dy, ink[0])

    # Exposed twin hydraulic suspension shock struts visible at top of wheel-well
    cv.set(cx - 2, cy - 6, steel[4])
    cv.set(cx + 2, cy - 6, steel[4])
    cv.set(cx - 2, cy - 7, hub_accent)
    cv.set(cx + 2, cy - 7, hub_accent)

    # 13x13 circular oversized all-terrain tire (spans cy-6..cy+6 = y=30..42)
    tire_half = {
        -6: 3,
        -5: 4,
        -4: 5,
        -3: 6,
        -2: 6,
        -1: 6,
        0: 6,
        1: 6,
        2: 6,
        3: 6,
        4: 5,
        5: 4,
        6: 3,
    }
    for dy, hw in tire_half.items():
        for dx in range(-hw, hw + 1):
            on_rim_ring = abs(dx) == hw or abs(dy) == 6 or (abs(dy) == 5 and abs(dx) == 4)
            # Chunky alternating chevron/ribbed tread lugs along outer ring & tire shoulder!
            lug_phase = (dx + dy * 2) % 3 == 0
            if on_rim_ring:
                if dy >= 4 or dx >= 5:
                    c = ink[0]
                elif dy <= -3 and dx <= 2:
                    c = kuro[3] if lug_phase else asphalt[1]
                else:
                    c = asphalt[2] if lug_phase else ink[0]
            else:
                if dy <= -3 and dx <= 2:
                    c = kuro[4] if lug_phase else asphalt[2]
                elif dy >= 3 or dx >= 4:
                    c = kuro[0] if not lug_phase else kuro[1]
                else:
                    c = asphalt[2] if lug_phase else kuro[1]
            cv.set(cx + dx, cy + dy, c)

    # Heavy 7x7 planetary reduction gear alloy wheel hub (spans -3..+3)
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            if abs(dx) + abs(dy) <= 4:
                c = steel[4] if (dx + dy <= 0) else steel[2]
                cv.set(cx + dx, cy + dy, c)

    # 4 recessed lug bolts + NW highlight bevel + colored planetary hub locknut
    for bx, by in [(-2, -1), (1, -2), (-1, 2), (2, 1)]:
        cv.set(cx + bx, cy + by, kuro[1])
    for hx, hy in [(-1, -2), (0, -2), (-2, 0), (-1, -1)]:
        cv.set(cx + hx, cy + hy, cw[5])
    cv.rect(cx - 1, cy - 1, cx + 1, cy + 1, steel[3])
    cv.set(cx - 1, cy - 1, hub_hi)
    cv.set(cx, cy, hub_accent)  # signature NASA-orange or industrial-yellow planetary locknut


def draw_sf_cargo_rover(variant: str = "a") -> Image.Image:
    """Draw 96x48 (6x3) Heavy 6-Wheel Sci-Fi Colony Cargo Rover in Type C Ortho 3/4 facing right.

    Variants:
      - 'a': White/orange 6x6 pressurized lunar colony cargo rover with flat white armored
             upper hull roof (y=4..14), parabolic comms dish, solar array, glowing cyan status
             strip, pressurized rear cargo bay (x=4..60) with orange hazard stripe & airlock
             hatch, angled forward flight-deck cab (x=62..92) with golden-tinted panoramic
             glass visor & dual LED floodlights, and 3 oversized ribbed rover tires.
      - 'b': Industrial yellow/steel mining 6x6 rover with armored ochre-yellow & brushed-steel
             hull, roof comms dish & solar/telemetry pod, yellow/black chevron hazard stripe,
             reinforced mining airlock, golden-tinted visor & dual LED floodlights, 3 oversized
             ribbed rover tires.
    """
    if variant not in ("a", "b"):
        raise ValueError(f"Unsupported sf_cargo_rover variant {variant!r}; expected 'a' or 'b'")

    R = _get_ramps()
    cv = Canvas(96, 48)

    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    tile = R["tile"]
    kawara = R["kawara"]
    cw = R["coolwhite"]
    white = R["white"]
    cream = R["cream"]
    glass = R["glass"]
    teal = R["teal"]
    blue = R["blue"]
    navy = R["navy"]
    orange = R["orange"]
    yellow = R["yellow"]
    red = R["red"]
    green = R["green"]
    cha = R["cha"]

    is_lunar = variant == "a"

    # 1. Grounded contact shadow (y=39..45)
    _draw_rover_shadow(cv, R)

    if is_lunar:
        roof_out = kawara[1]
        roof_hi = white[6]
        roof_main = white[5]
        roof_mid = cw[4]
        roof_sh = cw[2]
        hull_hi = white[6]
        hull_main = white[5]
        hull_mid = cw[4]
        hull_low = cw[3]
        hull_rib = steel[4]
        hull_seam = cw[1]
        skirt_c = steel[3]
        hub_accent, hub_hi = orange[4], orange[5]
    else:
        # Variant 'b': Industrial Yellow / Gunmetal Steel Mining 6x6 Rover
        roof_out = yellow[0]
        roof_hi = yellow[5]
        roof_main = yellow[4]
        roof_mid = yellow[3]
        roof_sh = yellow[2]
        hull_hi = yellow[5]
        hull_main = yellow[4]
        hull_mid = yellow[3]
        hull_low = orange[3]
        hull_rib = steel[3]
        hull_seam = yellow[1]
        skirt_c = steel[2]
        hub_accent, hub_hi = yellow[4], yellow[5]

    # 2. Clearly Visible Flat Armored Upper Hull Roof (y=4..14 -> 11px tall = 29% of vehicle height!)
    # Module A: Pressurized Rear Cargo Bay Flat Roof (x=6..60, y=4..14) — 100% 0-degree horizontal!
    for ry in range(4, 15):
        rx0 = 7 if ry in (4, 14) else 6
        rx1 = 59 if ry == 4 else 60
        if ry == 4:
            cv.hline(rx0, rx1, ry, roof_out)
        elif ry == 5:
            cv.hline(rx0, rx1, ry, roof_hi)
        elif ry in (6, 8, 9, 11):
            cv.hline(rx0, rx1, ry, roof_main)
        elif ry in (7, 10, 12):
            cv.hline(rx0, rx1, ry, roof_mid)
        elif ry == 13:
            cv.hline(rx0, rx1, ry, roof_hi)  # sunlit 0-degree south roof bevel ridge
        elif ry == 14:
            cv.hline(rx0, rx1, ry, roof_mid)
        cv.set(rx0, ry, roof_out)
        cv.set(rx1, ry, roof_sh if ry < 14 else roof_out)

    # Transverse armored roof ribs aligning with side structural frames (x=20, 41)
    for rx_rib in (20, 41):
        cv.vline(rx_rib, 5, 13, roof_sh)
        cv.vline(rx_rib + 1, 5, 13, roof_hi)

    # Roof Feature 2A: Parabolic Deep-Space Comms Dish on Rear-Left Roof (x=9..18, y=2..11)
    # Mast base & cast shadow on roof
    cv.hline(11, 18, 11, roof_sh)
    cv.rect(12, 8, 15, 10, steel[2])
    cv.set(13, 9, steel[4])
    # Sculpted concave dish reflector bowl tilted skyward-right (x=9..16, y=2..8)
    cv.hline(10, 15, 2, kawara[1])
    cv.hline(10, 15, 3, white[6])
    cv.set(9, 3, kawara[1])
    cv.set(16, 3, kawara[1])
    cv.hline(10, 15, 4, cw[5])
    cv.set(9, 4, kawara[1])
    cv.set(16, 4, steel[3])
    cv.hline(10, 15, 5, cw[4])
    cv.set(9, 5, kawara[1])
    cv.hline(10, 15, 6, steel[4])
    cv.hline(11, 14, 7, steel[3])
    # Feedhorn boom pointing up-right with glowing transceiver tip (x=15..18, y=2..5)
    cv.set(15, 5, steel[5])
    cv.set(16, 4, steel[5])
    cv.set(17, 3, glass[6] if is_lunar else orange[5])  # active telemetry beacon pinpoint
    cv.set(18, 3, teal[3] if is_lunar else orange[3])

    # Roof Feature 2B: Multi-Cell Photovoltaic Solar Array on Mid Roof (x=24..48, y=6..12)
    cv.hline(25, 49, 12, roof_sh)
    cv.rect(24, 6, 48, 11, kuro[1])
    for sx0 in (25, 33, 41):
        cv.rect(sx0, 7, sx0 + 6, 10, navy[1])
        cv.hline(sx0, sx0 + 6, 7, blue[3])
        cv.hline(sx0, sx0 + 6, 9, blue[2])
        # Crisp diagonal sky sheen on each solar module
        cv.set(sx0 + 1, 7, glass[5])
        cv.set(sx0 + 2, 8, glass[4])
        cv.set(sx0 + 3, 9, blue[4])
        cv.set(sx0 + 4, 10, blue[3])
    # Silver cell grid busbars
    cv.vline(32, 7, 10, steel[4])
    cv.vline(40, 7, 10, steel[4])
    cv.hline(25, 47, 8, tile[3])

    # Roof Feature 2C: Avionics Pod & Glowing Cyan Status Strip (x=50..58, y=6..13)
    cv.rect(50, 6, 58, 11, steel[3] if not is_lunar else cw[3])
    cv.hline(50, 58, 6, roof_hi)
    cv.hline(51, 57, 7, steel[5] if not is_lunar else white[5])
    # Vivid horizontal Glowing Cyan Status Strip embedded in dark bezel along roof pod & brow
    cv.hline(50, 58, 9, kuro[1])
    cv.hline(50, 58, 10, teal[3])
    cv.hline(51, 57, 10, glass[6])
    cv.set(54, 10, white[6])
    cv.hline(49, 59, 12, teal[1])
    cv.hline(49, 59, 13, teal[4])
    cv.hline(51, 57, 13, glass[6])

    # Module B: Forward Flight-Deck Cab Flat Roof (x=62..83, y=6..14) — 0-degree horizontal!
    for ry in range(6, 15):
        rx1 = 82 if ry <= 7 else 83
        if ry == 6:
            cv.hline(63, rx1, ry, roof_out)
        elif ry == 7:
            cv.hline(62, rx1, ry, roof_hi)
            cv.set(rx1, ry, roof_out)
        elif ry in (8, 9, 11):
            cv.hline(62, rx1, ry, roof_main)
        elif ry in (10, 12):
            cv.hline(62, rx1, ry, roof_mid)
        elif ry == 13:
            # Forward flight-deck glowing cyan status brow strip in dark bezel!
            cv.hline(62, rx1, ry, roof_hi)
            cv.hline(65, 81, 12, teal[1])
            cv.hline(65, 81, ry, teal[4])
            cv.hline(67, 79, ry, glass[6])
            cv.set(73, ry, white[6])
        elif ry == 14:
            cv.hline(62, rx1, ry, roof_mid)
        cv.set(62, ry, roof_out)

    # Dual forward roof spot-lamps / LiDAR pod at front brow of cab roof (x=77..82, y=5..8)
    cv.rect(77, 5, 81, 7, steel[2])
    cv.hline(77, 80, 5, steel[5])
    cv.set(81, 6, white[6])
    cv.set(81, 7, glass[6])

    # 3. Articulated Pressurized Transfer Collar (x=60..62, y=14..34)
    # Dark ribbed accordion bellows linking rear cargo module and forward flight-deck cab
    cv.rect(60, 14, 62, 34, kuro[1])
    for by in range(15, 34, 2):
        cv.hline(60, 62, by, steel[2])
        cv.set(61, by, kuro[3])
    cv.vline(61, 15, 33, kuro[0])

    # 4. Pressurized Rear Cargo Bay (`x=4..60`, `y=15..35`) with Orange Hazard Stripe & Airlock Hatch
    cv.rect(6, 15, 59, 34, hull_main)
    cv.hline(6, 59, 15, hull_hi)
    cv.hline(6, 59, 16, hull_main)
    cv.hline(6, 59, 26, hull_mid)
    cv.hline(6, 59, 27, hull_low)
    cv.vline(6, 15, 34, roof_out)

    # Heavy vertical external structural armor ribs (x=20..21, x=41..42, x=58..59)
    for rx in (20, 41, 58):
        cv.vline(rx, 15, 33, hull_seam)
        cv.vline(rx + 1, 15, 33, hull_rib)

    # Corrugated pressurized upper side panels (left bay x=8..18, right bay x=44..56)
    for py in (18, 21, 24):
        cv.hline(8, 18, py, hull_mid)
        cv.hline(8, 18, py + 1, hull_hi)
        cv.hline(44, 56, py, hull_mid)
        cv.hline(44, 56, py + 1, hull_hi)

    # External oxygen/coolant pressure cylinders mounted on rear-left tail rack (x=3..6, y=17..31)
    cv.rect(4, 17, 5, 31, steel[3])
    cv.vline(4, 18, 30, cw[5] if is_lunar else steel[5])
    cv.hline(4, 5, 17, orange[4])  # tank valve dome
    cv.hline(4, 6, 21, kuro[2])    # tank mounting strap
    cv.hline(4, 6, 27, kuro[2])
    # Rear red/amber convoy marker lights & heavy tow shackle (x=3..5, y=32..35)
    cv.set(5, 16, red[5])
    cv.rect(4, 32, 5, 33, red[4])
    cv.set(4, 32, orange[5])
    cv.rect(3, 34, 6, 35, kuro[2])
    cv.set(3, 34, steel[4])

    # Bold 0-Degree Horizontal Hazard Stripe across Rear Cargo Bay (`x=6..59, y=28..30`)
    if is_lunar:
        # NASA Orange Hazard Band with crisp diagonal dark/amber warning chevrons
        cv.hline(6, 59, 28, orange[5])
        cv.hline(6, 59, 29, orange[4])
        cv.hline(6, 59, 30, orange[3])
        for hx in range(8, 21, 3):
            cv.set(hx, 28, kuro[2])
            cv.set(hx + 1, 29, kuro[2])
            cv.set(hx + 2, 30, kuro[2])
        for hx in range(46, 58, 3):
            cv.set(hx, 28, kuro[2])
            cv.set(hx + 1, 29, kuro[2])
            cv.set(hx + 2, 30, kuro[2])
    else:
        # High-visibility Industrial Yellow / Dark-Kuro Chevron Hazard Band
        cv.hline(6, 59, 28, yellow[5])
        cv.hline(6, 59, 29, yellow[4])
        cv.hline(6, 59, 30, orange[4])
        for hx in range(7, 58, 3):
            cv.set(hx, 28, kuro[1])
            cv.set(hx + 1, 29, kuro[1])
            cv.set(hx + 2, 30, kuro[1])

    # Lower armored cargo skirt & glowing cyan telemetry markers (y=31..35)
    cv.hline(6, 59, 31, skirt_c)
    cv.hline(6, 59, 32, steel[2])
    for mx in (11, 51):
        cv.hline(mx, mx + 2, 32, glass[5])

    # Center Pressurized Crew/Cargo Airlock Hatch (`x=24..37, y=17..32`, centered cleanly between axles!)
    # Chamfered dark pressure-gasket frame interrupting the hazard stripe cleanly
    cv.rect(24, 17, 37, 32, kuro[1])
    cv.set(24, 17, hull_mid)
    cv.set(37, 17, hull_mid)
    cv.set(24, 32, skirt_c)
    cv.set(37, 32, skirt_c)
    # Recessed armored airlock door leaf (x=25..36, y=18..31)
    door_hi = white[6] if is_lunar else steel[6]
    door_main = cw[4] if is_lunar else steel[4]
    door_low = cw[2] if is_lunar else steel[3]
    cv.rect(25, 18, 36, 31, door_main)
    cv.hline(26, 35, 18, door_hi)
    cv.vline(25, 19, 30, door_hi)
    cv.vline(36, 19, 30, door_low)
    cv.hline(26, 35, 31, door_low)
    # Continuity orange/yellow hazard stripe painted across lower airlock door leaf (y=28..29)
    cv.hline(26, 35, 28, orange[5] if is_lunar else yellow[5])
    cv.hline(26, 35, 29, orange[4] if is_lunar else orange[4])
    # Thick armored viewport window in upper airlock door (x=28..33, y=20..23)
    cv.rect(27, 19, 34, 24, steel[2])
    cv.rect(28, 20, 33, 23, glass[1])
    cv.set(29, 20, glass[6])
    cv.set(30, 21, glass[5])
    cv.set(31, 22, glass[3])
    # Rotary airlock dogging wheel/handle & green/cyan pressure-seal indicator LED
    cv.rect(33, 25, 35, 27, steel[2])
    cv.set(34, 26, orange[5] if is_lunar else yellow[5])
    cv.set(26, 21, green[5])  # pressurized lock-safe status light
    cv.set(26, 22, teal[4])
    # Retractable boarding step below airlock door (x=27..34, y=33..34)
    cv.hline(27, 34, 33, steel[4])
    cv.hline(27, 34, 34, kuro[2])

    # 5. Angled Forward Flight-Deck Cab (`x=62..92`, `y=8..35`)
    # Fill cab body base behind golden visor & lower armored nose
    cv.rect(63, 15, 88, 34, hull_main)
    cv.hline(63, 84, 15, hull_hi)

    # Golden-Tinted Panoramic Radiation-Shielded Glass Visor (`x=66..91, y=8..25`)
    # Steep forward canopy slope from cab roof front (83,8) down-right to nose prow (91,18)
    canopy_front = [
        (83, 8),
        (84, 9),
        (85, 10),
        (86, 11),
        (87, 12),
        (88, 13),
        (89, 14),
        (90, 16),
        (91, 18),
    ]
    for gx, gy in canopy_front:
        cv.set(gx, gy, kuro[1])
        for fy in range(gy + 1, 25):
            # Metallic gold-foil Mylar visor gradient (warm bronze -> rich gold -> cream glint)
            if fy <= 13:
                c = yellow[2]
            elif fy <= 17:
                c = yellow[4] if gx >= 88 else orange[3]
            elif fy <= 21:
                c = yellow[3] if gx >= 89 else orange[2]
            else:
                c = yellow[1]
            cv.set(gx, fy, c)

    # Wrap-around polygonal side flight-deck golden visor window (x=66..83, y=15..24)
    for wy in range(15, 25):
        x_start = 66 if wy <= 21 else (66 + (wy - 21))  # crisp angled lower-left sill chamfer
        for wx in range(x_start, 84):
            if wy == 15 or wx == x_start:
                c = kuro[1]
            elif wy <= 17:
                c = cha[2]
            elif wy <= 20:
                c = yellow[2]
            elif wy <= 23:
                c = orange[3]
            else:
                c = kuro[1]
            cv.set(wx, wy, c)

    # Bottom horizontal & front canopy frame bezel (y=24..25)
    cv.hline(69, 91, 24, kuro[1])
    cv.vline(91, 18, 24, kuro[1])
    # Dark structural canopy mullion separating side window from steep front panoramic nose glass
    for step in range(10):
        mx = 80 + (step // 3)
        my = 15 + step
        cv.set(mx, my, kuro[1])
        cv.set(mx + 1, my, yellow[4] if step < 6 else orange[3])

    # Gleaming Golden-Tinted Visor Specular Reflections + Lit Cockpit Instrument Glint
    # (Strictly clipped inside canopy_front slope so zero pixels protrude past front outline!)
    for d in range(6):
        cv.set(70 + d, 21 - d, yellow[5])
        cv.set(71 + d, 21 - d, yellow[4])
    cv.set(73, 17, cream[6])
    cv.set(74, 16, white[6])  # bright solar glint off gold-coated side canopy
    for d in range(5):
        cv.set(84 + d, 20 - d, yellow[5])
        cv.set(85 + d, 20 - d, cream[6] if d in (2, 3) else yellow[4])
    cv.set(87, 17, white[6])  # bright solar specular pinpoint inside sloped front visor
    cv.set(88, 16, white[6])
    # Subtle cyan flight-deck holographic HUD visible near lower visor edge
    cv.hline(83, 86, 23, glass[5])
    cv.set(77, 22, teal[4])

    # Lower Cab Side Livery & Side Access Hatch (`x=63..89, y=25..34`)
    cv.hline(63, 89, 25, hull_hi)
    cv.hline(63, 89, 26, hull_main)
    cv.hline(63, 89, 27, hull_mid)
    if is_lunar:
        cv.hline(63, 89, 28, orange[5])
        cv.hline(63, 89, 29, orange[4])
        cv.hline(63, 89, 30, white[6])
    else:
        cv.hline(63, 89, 28, yellow[5])
        cv.hline(63, 89, 29, kuro[1])
        cv.hline(63, 89, 30, yellow[4])
    cv.hline(63, 89, 31, skirt_c)
    cv.hline(63, 89, 32, steel[2])
    # Cab side avionics access panel seam
    cv.vline(65, 16, 31, hull_seam)
    cv.hline(66, 68, 26, steel[2])

    # Strictly Vertical Right-Facing Armored Nose Prow & Dual LED Floodlights (`x=88..92, y=25..36`)
    cv.rect(88, 25, 91, 35, steel[2])
    cv.vline(92, 25, 35, kuro[1])
    cv.hline(88, 91, 25, hull_hi)
    # Dual High-Intensity LED Floodlights stacked on vertical right nose!
    # Upper LED floodlight cluster (y=26..28, x=89..92)
    cv.rect(89, 26, 92, 28, kuro[1])
    cv.set(90, 27, glass[5])
    cv.set(91, 27, white[6])
    cv.set(92, 27, cream[6])
    cv.set(91, 26, glass[6])
    # Lower LED floodlight cluster (y=30..32, x=89..92)
    cv.rect(89, 30, 92, 32, kuro[1])
    cv.set(90, 31, glass[5])
    cv.set(91, 31, white[6])
    cv.set(92, 31, yellow[5])
    cv.set(91, 30, glass[6])
    # Heavy front bullbar / tow bumperette (x=89..92, y=33..36)
    cv.rect(89, 33, 92, 35, kuro[2])
    cv.hline(89, 92, 33, steel[4])
    cv.set(92, 34, orange[5] if is_lunar else yellow[5])  # front tow clevis pin
    cv.hline(88, 92, 36, ink[0])

    # 6. Heavy Horizontal Rocker-Bogie Chassis Rail (`x=7..89, y=33..36`) — 100% 0-degree horizontal!
    cv.hline(7, 88, 33, steel[3])
    cv.hline(7, 88, 34, kuro[2])
    cv.hline(8, 88, 35, kuro[1])
    cv.hline(9, 87, 36, ink[0])
    # Bogie truss linkage bars between axles (x=25..37 and x=53..68)
    cv.hline(25, 37, 34, steel[4])
    cv.hline(53, 68, 34, steel[4])
    cv.set(31, 34, orange[4] if is_lunar else yellow[4])
    cv.set(61, 34, glass[5])

    # 7. Three Oversized 13x13 Ribbed All-Terrain Rover Tires on Horizontal Axle (`cy=36`)
    for cx in (17, 45, 76):
        _draw_rover_tire(
            cv,
            cx,
            36,
            R,
            hub_accent=hub_accent,
            hub_hi=hub_hi,
        )

    return cv.im


# =============================================================================
# 3. METALLIC SPACE-STATION DECK PREVIEW & STRICT PALETTE VERIFICATION
# =============================================================================


def _render_4x(im: Image.Image) -> Image.Image:
    return im.resize((im.width * 4, im.height * 4), Image.Resampling.NEAREST)


def build_preview_sheet_4x(
    variants: list[tuple[str, Image.Image]],
    R: dict[str, list[RGBA]],
) -> Image.Image:
    """Compose all 4 variants at 1x on a metallic space-station hangar deck, then scale 4x."""
    tile = R["tile"]
    steel = R["steel"]
    kuro = R["kuro"]
    kawara = R["kawara"]
    yellow = R["yellow"]
    orange = R["orange"]
    teal = R["teal"]
    glass = R["glass"]
    cw = R["coolwhite"]

    # 1x dimensions: 240x128 (divisible by 16) -> 4x = 960x512
    pw, ph = 240, 128
    sheet = Canvas(pw, ph)

    # Metallic space-station hangar deck plating (16x16 modular alloy tiles)
    for y in range(ph):
        for x in range(pw):
            tx, ty = x % 16, y % 16
            if tx == 0 or ty == 0:
                c = kawara[1]  # dark recessed deck plate seam
            elif tx == 1 or ty == 1:
                c = tile[2]    # subtle NW plate bevel
            else:
                c = tile[1] if ((x // 16 + y // 16) % 2 == 0) else kawara[2]
            # Corner deck rivets
            if tx in (2, 14) and ty in (2, 14):
                c = steel[3]
            sheet.set(x, y, c)

    # Horizontal hangar bay divider & recessed glowing cyan guide strips
    for gy in (52, 120):
        sheet.hline(8, pw - 9, gy, kuro[1])
        sheet.hline(8, pw - 9, gy + 1, steel[2])
        for lx in range(14, pw - 14, 16):
            sheet.hline(lx, lx + 5, gy, teal[3])
            sheet.hline(lx + 1, lx + 4, gy, glass[5])

    # Subtle hazard chevron boundary line at top & middle bay edge
    for hy in (6, 56):
        for hx in range(10, pw - 10):
            c = yellow[3] if ((hx // 3) % 2 == 0) else kuro[1]
            sheet.set(hx, hy, c)

    placements = [
        # Row 1 (y=12): Shuttle Pod Truck A (NASA white/orange), Shuttle Pod Truck B (Silver/cyan)
        (variants[0][1], 20, 12, orange[4]),
        (variants[1][1], 136, 12, glass[5]),
        # Row 2 (y=64): 6x6 Cargo Rover A (Lunar white/orange), 6x6 Cargo Rover B (Mining yellow/steel)
        (variants[2][1], 14, 64, orange[5]),
        (variants[3][1], 128, 64, yellow[4]),
    ]

    for sprite, ox, oy, badge_c in placements:
        sheet.rect(ox + 1, oy - 3, ox + 5, oy - 2, badge_c)
        sheet.set(ox + 1, oy - 3, cw[5])
        sheet.im.alpha_composite(sprite, (ox, oy))

    return _render_4x(sheet.im)


def main() -> None:
    out_dir = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else DEFAULT_OUT_DIR
    pieces_dir = out_dir / "pieces"
    tmp_verify_dir = out_dir / ".tmp_verify_sf_b1"
    pieces_dir.mkdir(parents=True, exist_ok=True)
    tmp_verify_dir.mkdir(parents=True, exist_ok=True)

    allowed_rgb = load_palette(PALETTE_PATH)
    R = _get_ramps()

    all_variants: list[tuple[str, Image.Image, tuple[int, int], bool]] = [
        ("sf-veh-shuttle-pod-a", draw_sf_pod_truck("a"), (80, 32), True),
        ("sf-veh-shuttle-pod-b", draw_sf_pod_truck("b"), (80, 32), False),
        ("sf-veh-cargo-rover-a", draw_sf_cargo_rover("a"), (96, 48), True),
        ("sf-veh-cargo-rover-b", draw_sf_cargo_rover("b"), (96, 48), False),
    ]

    try:
        for stem, im, expected_size, save_canonical in all_variants:
            assert im.size == expected_size, f"{stem}: expected {expected_size}, got {im.size}"
            target_1x = (pieces_dir / f"{stem}.png") if save_canonical else (tmp_verify_dir / f"{stem}.png")
            im.save(target_1x)

            if save_canonical:
                out_4x = out_dir / f"{stem}_4x.png"
                _render_4x(im).save(out_4x)

            rep: SpriteReport = verify_sprite(
                target_1x,
                allowed_rgb,
                forbid_pure_black=True,
                check_craft=True,
            )
            print(
                f"[{stem}] size={rep.width}x{rep.height} ({rep.width // 16}x{rep.height // 16} tiles) | "
                f"ok={rep.ok} | pv={rep.palette_violations} av={rep.alpha_violations} "
                f"pure_black={rep.pure_black_pixels} | opaque={rep.opaque_pixels} "
                f"colors={rep.unique_colors} | dL_span={rep.oklab_dl_span:.2f} "
                f"adj_dL={rep.adj_oklab_dl:.2f} | dark_outline={rep.dark_outline_ratio:.2f} "
                f"flat_rect={rep.flat_rect_ratio:.2f} | sha256={rep.pixel_sha256}"
            )
            if not rep.ok or rep.palette_violations or rep.alpha_violations or rep.pure_black_pixels:
                raise SystemExit(f"Verification FAILED for {stem}: {rep.errors}")

        preview_4x_path = out_dir / "preview_sf_b1_4x.png"
        preview_4x = build_preview_sheet_4x([(s, im) for s, im, _, _ in all_variants], R)
        preview_4x.save(preview_4x_path)
        prev_rep = verify_sprite(preview_4x_path, allowed_rgb, forbid_pure_black=True)
        print(
            f"[preview_sf_b1_4x] size={prev_rep.width}x{prev_rep.height} | "
            f"pv={prev_rep.palette_violations} av={prev_rep.alpha_violations} "
            f"pure_black={prev_rep.pure_black_pixels} | ok={prev_rep.ok}"
        )
        if not prev_rep.ok:
            raise SystemExit(f"Preview sheet palette check failed: {prev_rep.errors}")
    finally:
        shutil.rmtree(tmp_verify_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
