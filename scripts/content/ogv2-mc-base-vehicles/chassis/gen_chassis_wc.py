#!/usr/bin/env python3
"""Strict 1-Pass Type C Orthographic 3/4 Vehicle Generator (Wave C: Ambulance & Scooter).

Generates 2 vehicles in true RPG Maker / Chrono Trigger / Beodeul 0°-yaw
orthographic 3/4 top-down perspective (facing right, 100% strictly horizontal
roof, beltline, livery stripes, and bottom sill at 0° slope, broad visible 3/4
top planes, zero isometric diagonal skew):
  1. mc-veh-ambulance-a.png (96x48, 6x3 tiles) - Korean 119 Emergency Ambulance
  2. mc-veh-scooter-a.png   (32x32, 2x2 tiles) - Korean City Delivery Scooter

Exports callable functions:
  - draw_ambulance(variant="a") -> Image.Image
  - draw_scooter(variant="a") -> Image.Image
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
    for name, hex_list in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hex_list
        ]
    return ramps


R = load_ramps(PALETTE_PATH)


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

    def rect(
        self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]
    ) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)


def _draw_van_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    *,
    flare_hi: tuple[int, int, int, int],
    flare_mid: tuple[int, int, int, int],
    flare_sh: tuple[int, int, int, int],
) -> None:
    """Draw a crisp 9x9 commercial ambulance wheel centered at (cx, cy).

    With cy=38, the tire spans y=34..42 (touching ground cleanly at y=42).
    """
    # Sculpted 1px wheel-arch flare on body panel (y=32..38)
    flare_rows: dict[int, list[int]] = {
        -6: [-3, -2, -1, 0, 1, 2, 3],
        -5: [-4, 4],
        -4: [-5, 5],
        -3: [-6, 6],
        -2: [-6, 6],
        -1: [-6, 6],
        0: [-6, 6],
    }
    for dy, dxs in flare_rows.items():
        for dx in dxs:
            tone = flare_hi if (dy <= -5 and dx <= 1) else (
                flare_mid if dx < 0 else flare_sh
            )
            cv.set(cx + dx, cy + dy, tone)

    # Dark recessed wheel-well arch cutout (y=33..38)
    arch_half = {-5: 3, -4: 4, -3: 5, -2: 5, -1: 5, 0: 5}
    for dy, hw in arch_half.items():
        cv.hline(cx - hw, cx + hw, cy + dy, R["kuro"][0])

    # Crisp 9x9 round rubber tire (widths: 5, 7, 9, 9, 9, 9, 9, 7, 5)
    tire_half = {-4: 2, -3: 3, -2: 4, -1: 4, 0: 4, 1: 4, 2: 4, 3: 3, 4: 2}
    for dy, hw in tire_half.items():
        for dx in range(-hw, hw + 1):
            is_edge = abs(dx) == hw or abs(dy) == 4 or (abs(dy) == 3 and abs(dx) == 3)
            if is_edge:
                c = R["asphalt"][1] if (dy <= -2 and dx <= 1) else R["kuro"][0]
            else:
                if dy <= -2 and dx <= 1:
                    c = R["asphalt"][2]  # NW lit tire shoulder
                elif dy >= 2 or dx >= 2:
                    c = R["kuro"][1]
                else:
                    c = R["asphalt"][1]
            cv.set(cx + dx, cy + dy, c)

    # Crisp 5x5 rounded steel/alloy ambulance wheel hub
    rim_pixels: dict[tuple[int, int], tuple[int, int, int, int]] = {
        (0, -2): R["steel"][5],
        (-1, -1): R["steel"][6],
        (0, -1): R["steel"][4],
        (1, -1): R["steel"][5],
        (-2, 0): R["steel"][5],
        (-1, 0): R["steel"][4],
        (0, 0): R["white"][6],
        (1, 0): R["steel"][3],
        (2, 0): R["steel"][3],
        (-1, 1): R["steel"][4],
        (0, 1): R["steel"][2],
        (1, 1): R["steel"][3],
        (0, 2): R["steel"][2],
    }
    for (dx, dy), c in rim_pixels.items():
        cv.set(cx + dx, cy + dy, c)


def draw_ambulance(variant: str = "a") -> Image.Image:
    """1. mc-veh-ambulance-a.png — 96x48 (6x3), Korean 119 Emergency Ambulance.

    Variants:
      - 'a': Korean 119 white with crimson/orange emergency stripe & red cross
      - 'b': Private hospital ambulance with emerald-green/teal stripe & cross
      - 'c': Compact rescue ambulance with gold/red chevron stripe & red cross
    """
    if variant not in ("a", "b", "c"):
        raise ValueError(f"Unsupported ambulance variant: {variant!r}")

    cv = Canvas(96, 48)

    # Variant livery palettes
    if variant == "a":
        stripe_top = R["red"][4]
        stripe_mid = R["red"][3]
        stripe_sub = R["orange"][4]
        stripe_acc = R["yellow"][4]
        cross_hi = R["red"][4]
        cross_mid = R["red"][3]
        cross_sh = R["red"][2]
        strobe_n_base = R["red"][4]
        strobe_n_glow = R["pink"][5]
        strobe_s_base = R["blue"][3]
        strobe_s_glow = R["blue"][5]
    elif variant == "b":
        stripe_top = R["green"][4]
        stripe_mid = R["green"][3]
        stripe_sub = R["teal"][4]
        stripe_acc = R["teal"][5]
        cross_hi = R["green"][4]
        cross_mid = R["green"][3]
        cross_sh = R["teal"][2]
        strobe_n_base = R["green"][3]
        strobe_n_glow = R["green"][5]
        strobe_s_base = R["blue"][3]
        strobe_s_glow = R["blue"][5]
    else:  # variant == "c"
        stripe_top = R["red"][4]
        stripe_mid = R["red"][3]
        stripe_sub = R["yellow"][4]
        stripe_acc = R["orange"][4]
        cross_hi = R["red"][4]
        cross_mid = R["red"][3]
        cross_sh = R["maple"][2]
        strobe_n_base = R["red"][4]
        strobe_n_glow = R["pink"][5]
        strobe_s_base = R["orange"][3]
        strobe_s_glow = R["yellow"][5]

    # =========================================================================
    # 1. GROUNDED CONTACT SHADOW (y=41..45, x=7..89, 100% opaque)
    # =========================================================================
    cv.hline(9, 87, 41, R["asphalt"][0])
    cv.hline(7, 89, 42, R["kuro"][0])
    cv.hline(7, 89, 43, R["kuro"][0])
    cv.hline(9, 88, 44, R["asphalt"][0])
    cv.hline(12, 85, 45, R["asphalt"][1])

    # =========================================================================
    # 2. BROAD 11px STRICTLY HORIZONTAL 3/4 ROOF DECK (y=9..19, x=8..86)
    # =========================================================================
    roof_spans: dict[int, tuple[int, int]] = {
        9: (10, 82),
        10: (9, 83),
        11: (9, 84),
        12: (8, 84),
        13: (8, 85),
        14: (8, 85),
        15: (8, 85),
        16: (8, 86),
        17: (8, 86),
        18: (8, 86),
        19: (8, 86),
    }
    for y, (x0, x1) in roof_spans.items():
        if y == 9:
            cv.hline(x0, x1, y, R["coolwhite"][0])
        elif y == 10:
            cv.hline(x0, x1, y, R["white"][6])
        elif y in (11, 12):
            cv.hline(x0, x1, y, R["coolwhite"][5])
        elif y == 13:
            cv.hline(x0, x1, y, R["coolwhite"][4])  # subtle longitudinal roof rib
        elif y in (14, 15):
            cv.hline(x0, x1, y, R["coolwhite"][5])
        elif y == 16:
            cv.hline(x0, x1, y, R["coolwhite"][4])  # second longitudinal roof rib
        elif y == 17:
            cv.hline(x0, x1, y, R["white"][5])
        elif y == 18:
            # Sunlit south roof crown ridge right above the vertical side wall
            cv.hline(x0, x1, y, R["white"][6])
        elif y == 19:
            # Strictly horizontal 0°-slope cant-rail drip molding
            cv.hline(x0, x1, y, R["coolwhite"][2])
            # Integrated high-roof corner emergency perimeter LEDs
            cv.hline(x0 + 1, x0 + 4, y, stripe_top)
            cv.hline(x1 - 5, x1 - 1, y, stripe_top)

        # Clean left & right roof profile outlines
        cv.set(x0, y, R["coolwhite"][0] if y <= 18 else R["kuro"][1])
        cv.set(x1, y, R["coolwhite"][1] if y <= 18 else R["kuro"][1])

    # Subtle modular seam across roof between patient box (x=8..60) & aero cab (x=61..86)
    cv.vline(60, 10, 18, R["coolwhite"][3])

    # --- Rooftop Hardware 1: Rear Red/Blue Emergency Strobe Lightbar (x=12..16, y=10..17) ---
    cv.hline(13, 17, 18, R["coolwhite"][2])  # SE cast shadow
    cv.vline(17, 11, 18, R["coolwhite"][2])
    cv.rect(12, 10, 16, 17, R["kuro"][1])
    # North strobe pod
    cv.rect(13, 10, 15, 13, strobe_n_base)
    cv.set(14, 11, strobe_n_glow)
    cv.set(13, 11, R["white"][6])
    # Center silver bridge
    cv.hline(13, 15, 13, R["steel"][6])
    # South strobe pod
    cv.rect(13, 14, 15, 17, strobe_s_base)
    cv.set(14, 15, strobe_s_glow)
    cv.set(13, 15, R["white"][6])

    # --- Rooftop Hardware 2: Compact White Rooftop AC Condenser Unit (x=24..39, y=10..16) ---
    cv.hline(25, 40, 17, R["coolwhite"][2])  # SE cast shadow
    cv.vline(40, 11, 17, R["coolwhite"][2])
    cv.rect(24, 10, 39, 16, R["coolwhite"][5])
    cv.hline(24, 39, 10, R["coolwhite"][1])
    cv.hline(25, 38, 11, R["white"][6])
    cv.hline(24, 39, 15, R["coolwhite"][3])
    cv.hline(24, 39, 16, R["coolwhite"][1])  # 3D south face of AC pod
    cv.vline(24, 11, 15, R["white"][5])
    cv.vline(39, 11, 15, R["coolwhite"][2])
    # Two top-visible dark condenser fan grilles
    for fx in (27, 33):
        cv.rect(fx, 12, fx + 3, 14, R["kuro"][1])
        cv.hline(fx, fx + 3, 13, R["steel"][3])
        cv.set(fx, 12, R["steel"][4])

    # --- Rooftop Hardware 3: Medical Skylight / Roof Vent Hatch (x=46..54, y=11..16) ---
    cv.hline(47, 55, 17, R["coolwhite"][2])  # SE cast shadow
    cv.vline(55, 12, 17, R["coolwhite"][2])
    cv.rect(46, 11, 54, 16, R["coolwhite"][1])
    cv.rect(47, 12, 53, 15, R["glass"][2])
    cv.hline(47, 53, 12, R["glass"][4])
    cv.set(48, 13, R["glass"][6])
    cv.set(49, 14, R["glass"][5])

    # --- Rooftop Hardware 4: Front Cab Emergency Strobe Lightbar (x=72..77, y=9..17) ---
    cv.hline(73, 78, 18, R["coolwhite"][2])  # SE cast shadow
    cv.vline(78, 10, 18, R["coolwhite"][2])
    cv.rect(72, 9, 77, 17, R["kuro"][1])
    # North strobe dome (red/green)
    cv.rect(73, 9, 76, 12, strobe_n_base)
    cv.rect(74, 10, 75, 11, strobe_n_glow)
    cv.set(74, 10, R["white"][6])
    # Center chrome siren speaker module
    cv.hline(73, 76, 13, R["steel"][6])
    cv.set(75, 13, R["steel"][3])
    # South strobe dome (blue/amber)
    cv.rect(73, 14, 76, 17, strobe_s_base)
    cv.rect(74, 15, 75, 16, strobe_s_glow)
    cv.set(74, 15, R["white"][6])

    # =========================================================================
    # 3. STRICTLY HORIZONTAL & VERTICAL MEDICAL BOX + CAB SIDE WALL (y=20..38)
    # =========================================================================
    # Base sunlit white box-van medical body (x=8..86, y=20..38)
    cv.hline(8, 86, 20, R["white"][6])
    cv.rect(8, 21, 86, 29, R["white"][5])
    cv.rect(8, 30, 87, 31, R["coolwhite"][4])

    # Bold strictly horizontal safety livery stripe along lower side (y=32..35)
    if variant == "c":
        # Rescue variant: crisp alternating red & gold Battenburg/chevron safety blocks
        for sx in range(9, 87):
            band = ((sx + 0) // 3) % 2
            cv.set(sx, 32, stripe_top if band == 0 else stripe_acc)
            cv.set(sx, 33, stripe_mid if band == 0 else stripe_sub)
        cv.hline(9, 86, 34, stripe_sub)
        cv.hline(9, 86, 35, R["coolwhite"][4])
    else:
        cv.hline(9, 86, 32, stripe_top)
        cv.hline(9, 86, 33, stripe_mid)
        cv.hline(9, 86, 34, stripe_sub)
        # Reflective white/gold 119 dash accents along upper stripe (x=27..32)
        cv.hline(28, 29, 32, R["white"][6])
        cv.hline(31, 32, 32, stripe_acc)
        cv.hline(9, 86, 35, R["coolwhite"][4])

    # Lower rocker skirt & strictly horizontal bottom sill (y=36..38)
    cv.hline(8, 87, 36, R["coolwhite"][3])
    cv.hline(8, 87, 37, R["steel"][4])      # lower stainless rub-rail
    cv.hline(8, 87, 38, R["kuro"][1])       # strictly 0° horizontal bottom sill

    # Outer left vertical body outline (x=8) & rear tail-lamp cluster + step bumper
    cv.vline(8, 20, 38, R["coolwhite"][0])
    cv.set(8, 21, strobe_n_base)            # upper rear corner scene flasher
    cv.set(8, 31, R["red"][4])              # rear brake lamp
    cv.set(8, 32, R["red"][5])
    cv.set(8, 33, R["orange"][4])           # rear amber turn signal
    cv.set(8, 34, R["white"][6])            # reverse lamp
    # Protruding rear steel step bumper (x=6..8, y=36..38)
    cv.rect(6, 36, 8, 38, R["steel"][3])
    cv.hline(6, 8, 36, R["steel"][6])
    cv.set(6, 38, R["kuro"][1])

    # --- Crisp Medical Cross Emblem (x=15..25, y=21..31, centered at x=20, y=26) ---
    # 1px bright white halo backing so emblem pops cleanly against body panel
    cv.rect(18, 21, 22, 31, R["white"][6])
    cv.rect(15, 24, 25, 28, R["white"][6])
    # 9x9 symmetric medical cross (3px bar thickness: vertical x=19..21, horizontal y=25..27)
    cv.rect(19, 22, 21, 30, cross_mid)
    cv.rect(16, 25, 24, 27, cross_mid)
    # NW lit bevel highlights & SE shadow depth on the cross
    cv.hline(19, 21, 22, cross_hi)
    cv.vline(19, 22, 25, cross_hi)
    cv.hline(16, 19, 25, cross_hi)
    cv.hline(22, 24, 25, cross_hi)
    cv.vline(16, 25, 27, cross_hi)
    cv.hline(19, 21, 30, cross_sh)
    cv.vline(21, 27, 30, cross_sh)
    cv.hline(16, 18, 27, cross_sh)
    cv.hline(21, 24, 27, cross_sh)
    # Tiny crisp white Star-of-Life center pixel
    cv.set(20, 26, R["white"][6])

    # Exterior scene floodlight module above patient window (x=41..46, y=20)
    cv.hline(41, 46, 20, R["steel"][2])
    cv.hline(42, 45, 20, R["white"][6])

    # --- Recessed Tinted Patient-Compartment Window (x=34..54, y=22..29) ---
    cv.rect(34, 22, 54, 29, R["kuro"][1])   # dark rubber window gasket
    for gy in range(23, 29):
        for gx in range(35, 54):
            if gy >= 27:
                # Iconic frosted lower medical privacy band on ambulance window
                c = R["coolwhite"][4] if gy == 27 else R["glass"][5]
            else:
                c = R["glass"][0] if gy >= 25 else R["glass"][1]
                d = (gx - 35) + (gy - 23)
                if d in (3, 4, 12, 13):
                    c = R["glass"][4]
                elif d in (5, 14):
                    c = R["glass"][5]
            cv.set(gx, gy, c)
    cv.set(36, 23, R["glass"][6])
    cv.set(46, 23, R["glass"][6])
    # Center vertical sliding glass mullion at x=44
    cv.vline(44, 22, 29, R["kuro"][1])

    # Sliding side patient door seam (x=44..58, y=21..36) & door handle
    cv.vline(58, 21, 36, R["coolwhite"][2])
    cv.hline(34, 58, 21, R["coolwhite"][3])
    cv.hline(55, 56, 30, R["kuro"][1])      # sliding door handle

    # Structural seam between rear medical box (x=8..60) & front cab (x=61..88)
    cv.vline(60, 20, 37, R["coolwhite"][1])

    # =========================================================================
    # 4. FRONT DRIVER CAB & STRICTLY VERTICAL RIGHT FRONT PROFILE (x=61..90)
    # =========================================================================
    # Cab door seams (x=62 and x=80) & cab door handle
    cv.vline(62, 21, 36, R["coolwhite"][2])
    cv.vline(80, 21, 36, R["coolwhite"][2])
    cv.hline(64, 65, 30, R["kuro"][1])      # front cab door handle
    cv.set(82, 31, R["orange"][4])          # side fender amber repeater lamp

    # Dark-tinted front cab window with pale-cyan sky glint (x=64..79, y=21..29)
    cv.rect(64, 21, 79, 29, R["kuro"][1])
    for gy in range(22, 29):
        for gx in range(65, 79):
            c = R["glass"][0] if gy >= 26 else R["glass"][1]
            d = (gx - 65) + (gy - 22)
            if d in (3, 4):
                c = R["glass"][4]
            elif d == 5:
                c = R["glass"][5]
            elif d == 8:
                c = R["glass"][3]
            cv.set(gx, gy, c)
    cv.set(66, 22, R["glass"][6])
    cv.set(76, 27, R["kuro"][3])            # steering wheel rim hint

    # Crisp side mirror mounted at front of cab window (x=79..81, y=24..28)
    cv.rect(79, 24, 81, 28, R["kuro"][1])
    cv.vline(80, 25, 27, R["white"][6])

    # Strictly vertical right-edge windshield profile (x=83..86, y=20..29, ZERO skew!)
    cv.vline(83, 20, 29, R["kuro"][1])      # front A-pillar frame
    cv.vline(84, 20, 29, R["glass"][4])     # vertical wrap-around windshield glass
    cv.vline(85, 21, 29, R["glass"][5])
    cv.vline(85, 21, 25, R["glass"][6])     # bright vertical windshield sky highlight
    cv.vline(86, 20, 29, R["kuro"][1])      # strictly vertical front glass outer edge

    # Strictly vertical front nose, emergency grille strobe & bright headlamp (x=85..88, y=30..35)
    cv.rect(85, 30, 87, 35, R["white"][5])
    cv.vline(88, 30, 35, R["kuro"][1])      # vertical front nose outline
    cv.set(87, 30, strobe_n_base)           # front grille red/green LED flasher
    cv.set(87, 31, R["steel"][5])           # chrome grille bar
    cv.rect(86, 32, 87, 34, R["white"][6])  # bright halogen/LED headlamp
    cv.set(86, 34, R["yellow"][5])          # warm lower headlamp beam
    cv.set(86, 35, R["orange"][4])          # amber front turn signal
    cv.set(87, 35, R["orange"][5])

    # Protruding front steel bumper (x=85..90, y=36..39, ZERO isometric skew!)
    cv.rect(85, 36, 90, 39, R["steel"][3])
    cv.hline(85, 89, 36, R["steel"][6])     # sunlit top ledge of front steel bumper
    cv.hline(85, 89, 37, R["steel"][5])
    cv.hline(85, 90, 39, R["kuro"][1])
    cv.vline(90, 36, 38, R["steel"][1])
    cv.set(89, 37, stripe_top)              # front emergency bumper reflector

    # =========================================================================
    # 5. TWO CRISP 9x9 WHEELS IN DARK ARCHES (touching ground at y=42)
    # =========================================================================
    _draw_van_wheel(
        cv,
        24,
        38,
        flare_hi=R["white"][6],
        flare_mid=R["coolwhite"][4],
        flare_sh=R["coolwhite"][2],
    )
    _draw_van_wheel(
        cv,
        73,
        38,
        flare_hi=R["white"][6],
        flare_mid=R["coolwhite"][4],
        flare_sh=R["coolwhite"][2],
    )

    return cv.im


def _draw_scooter_wheel(cv: Canvas, cx: int, cy: int) -> None:
    """Draw a chunky 7x7 scooter tire centered at (cx, cy) with bright alloy hub dot.

    With cy=23, tire spans y=20..26 (touching ground at y=26).
    """
    tire_half = {-3: 1, -2: 2, -1: 3, 0: 3, 1: 3, 2: 2, 3: 1}
    for dy, hw in tire_half.items():
        for dx in range(-hw, hw + 1):
            is_outer = abs(dx) == hw or abs(dy) == 3
            if is_outer:
                c = R["asphalt"][2] if (dy <= -2 and dx <= 0) else R["kuro"][0]
            else:
                c = R["asphalt"][2] if (dy <= -1 and dx <= 0) else R["kuro"][1]
            cv.set(cx + dx, cy + dy, c)

    # Bright 3x3 metallic scooter hub + center specular axle dot
    cv.set(cx - 1, cy, R["steel"][5])
    cv.set(cx + 1, cy, R["steel"][3])
    cv.set(cx, cy - 1, R["steel"][6])
    cv.set(cx, cy + 1, R["steel"][3])
    cv.set(cx, cy, R["white"][6])


def draw_scooter(variant: str = "a") -> Image.Image:
    """2. mc-veh-scooter-a.png — 32x32 (2x2), Korean City Delivery Scooter / Motorbike.

    Variants:
      - 'a': White & red delivery scooter with rear insulated silver/white cargo top-box
      - 'b': Retro mint/teal Vespa scooter without bulky box, warm brown leather seat
      - 'c': Black/amber courier moped with bright yellow insulated delivery top-box
    """
    if variant not in ("a", "b", "c"):
        raise ValueError(f"Unsupported scooter variant: {variant!r}")

    cv = Canvas(32, 32)

    if variant == "a":
        body_hi = R["white"][6]
        body_mid = R["coolwhite"][4]
        body_sh = R["coolwhite"][2]
        body_out = R["coolwhite"][0]
        accent_hi = R["red"][4]
        accent_mid = R["red"][3]
        accent_sh = R["red"][1]
        seat_top_hi = R["kuro"][4]
        seat_top = R["kuro"][3]
        seat_side = R["kuro"][1]
        has_box = True
        box_top_hi = R["white"][6]
        box_top_mid = R["coolwhite"][5]
        box_side_mid = R["coolwhite"][3]
        box_side_sh = R["coolwhite"][1]
        box_band = R["red"][4]
    elif variant == "b":
        body_hi = R["teal"][5]
        body_mid = R["teal"][4]
        body_sh = R["teal"][2]
        body_out = R["teal"][0]
        accent_hi = R["cream"][6]
        accent_mid = R["teal"][3]
        accent_sh = R["teal"][1]
        seat_top_hi = R["cedar"][5]
        seat_top = R["cedar"][4]
        seat_side = R["wood"][2]
        has_box = False
        box_top_hi = R["steel"][6]
        box_top_mid = R["steel"][5]
        box_side_mid = R["steel"][4]
        box_side_sh = R["steel"][2]
        box_band = R["teal"][4]
    else:  # variant == "c"
        body_hi = R["kuro"][5]
        body_mid = R["kuro"][3]
        body_sh = R["kuro"][2]
        body_out = R["kuro"][0]
        accent_hi = R["orange"][4]
        accent_mid = R["orange"][3]
        accent_sh = R["orange"][1]
        seat_top_hi = R["asphalt"][4]
        seat_top = R["asphalt"][2]
        seat_side = R["kuro"][1]
        has_box = True
        box_top_hi = R["yellow"][5]
        box_top_mid = R["yellow"][4]
        box_side_mid = R["yellow"][3]
        box_side_sh = R["orange"][2]
        box_band = R["kuro"][1]

    # =========================================================================
    # 1. GROUNDED CONTACT SHADOW (y=25..28, x=5..28, 100% opaque)
    # =========================================================================
    cv.hline(7, 26, 25, R["asphalt"][1])
    cv.hline(5, 28, 26, R["kuro"][0])
    cv.hline(5, 28, 27, R["kuro"][0])
    cv.hline(7, 26, 28, R["asphalt"][0])

    # =========================================================================
    # 2. TWO CHUNKY 7x7 SCOOTER TIRES (cx=9, cx=24, cy=23 -> touching y=26)
    # =========================================================================
    _draw_scooter_wheel(cv, 9, 23)
    _draw_scooter_wheel(cv, 24, 23)

    # Compact horizontal chrome exhaust muffler (above/beside rear hub so hub stays visible!)
    cv.hline(6, 13, 21, R["steel"][5])
    cv.hline(6, 12, 22, R["steel"][2])
    cv.set(5, 21, R["kuro"][1])             # exhaust tip
    # Center kickstand touching ground shadow
    cv.set(16, 23, R["kuro"][1])
    cv.set(15, 24, R["kuro"][1])
    cv.set(15, 25, R["kuro"][0])

    # =========================================================================
    # 3. STEP-THROUGH FOOTBOARD & REAR COWLING (3/4 top-visible floorboard!)
    # =========================================================================
    # Visible 3/4 horizontal rubber footboard deck (x=16..20, y=19..21)
    cv.hline(16, 20, 19, R["kuro"][1])      # far (north) edge of step-through deck
    cv.hline(16, 20, 20, R["asphalt"][3])   # sunlit horizontal rubber floor mat top
    cv.hline(16, 20, 21, R["asphalt"][2])   # near edge of top floorboard
    cv.hline(14, 21, 22, body_mid)          # lower horizontal body rocker sill
    cv.hline(14, 21, 23, body_out)          # strictly 0° horizontal bottom sill

    # Sculpted rear engine/side cowling (x=6..16, y=16..20 — arched cleanly above rear hub!)
    cv.hline(7, 16, 16, body_hi)            # sunlit upper edge of rear side cowling
    cv.hline(6, 16, 17, body_hi)
    cv.hline(8, 15, 18, accent_hi)          # sporty horizontal delivery side flash
    cv.hline(7, 16, 19, body_mid)
    cv.hline(12, 16, 20, body_sh)           # rear arch cutout leaves cx=9,cy=23 wheel hub exposed!
    cv.hline(13, 16, 21, body_out)
    cv.set(6, 18, body_out)
    # Rear brake/tail lamp & compact white license plate (x=5..6, y=16..19)
    cv.set(6, 16, R["red"][5])
    cv.set(6, 17, R["red"][3])
    cv.set(5, 18, R["coolwhite"][1])        # license plate bracket
    cv.set(5, 19, R["white"][6])

    # =========================================================================
    # 4. VISIBLE 3/4 TOP OF DARK PADDED RIDER SEAT (x=12..18, y=12..16)
    # =========================================================================
    # Broad sunlit top plane of the saddle (y=12..14) + shaded vertical side (y=15..16)
    cv.hline(13, 17, 12, R["kuro"][0])      # north saddle outline
    cv.hline(12, 18, 13, seat_top_hi)       # sunlit top saddle cushion
    cv.hline(12, 18, 14, seat_top)          # south half of top saddle plane
    cv.hline(12, 18, 15, seat_side)         # vertical saddle side bolster
    cv.hline(12, 17, 16, R["kuro"][0])      # under-seat seam
    cv.set(18, 14, R["kuro"][1])            # front nose outline of saddle

    # =========================================================================
    # 5. REAR INSULATED DELIVERY TOP-BOX (5px sunlit top lid!) OR VESPA RACK
    # =========================================================================
    if has_box:
        # Rear steel luggage carrier bracket under box (x=5..11, y=15)
        cv.hline(5, 11, 15, R["steel"][2])
        # 5px Strictly Horizontal 3/4 TOP LID of insulated cargo box (x=4..11, y=6..10)
        cv.hline(5, 11, 6, body_out)            # north lid outline
        cv.hline(4, 11, 7, box_top_hi)          # bright sunlit top lid plane
        cv.hline(4, 11, 8, box_top_mid)         # top lid center plane
        cv.hline(6, 9, 8, box_top_hi)           # top embossed thermal lid panel
        cv.hline(4, 11, 9, box_top_hi)          # sunlit south crown of top lid
        cv.hline(4, 11, 10, box_band)           # horizontal lid closure band / lip
        cv.vline(4, 7, 10, body_out)
        cv.vline(11, 7, 10, body_out)
        # 4px Vertical South Side Wall of cargo box (x=4..11, y=11..14)
        cv.rect(4, 11, 11, 14, box_side_mid)
        cv.hline(5, 10, 12, box_band)           # crisp delivery brand stripe
        cv.set(7, 12, R["white"][6])            # crisp delivery cross/logo dot
        cv.set(8, 12, R["white"][6])
        cv.hline(4, 11, 14, box_side_sh)
        cv.vline(4, 11, 14, body_out)
        cv.vline(11, 11, 14, R["kuro"][1])
        cv.set(4, 12, R["red"][5])              # rear safety reflector on box
    else:
        # Variant 'b' (Retro Mint Vespa): sleek chrome rear grab rail & luggage rack
        cv.hline(6, 11, 13, R["steel"][6])
        cv.hline(5, 11, 14, R["steel"][4])
        cv.set(5, 15, R["steel"][2])
        cv.set(11, 15, R["steel"][2])

    # =========================================================================
    # 6. FRONT LEG-SHIELD FAIRING, 3/4 HANDLEBAR TOP, WINDSCREEN & HEADLAMP
    # =========================================================================
    # Front leg-shield & sculpted nose apron with crisp outer silhouette contour!
    cv.vline(20, 12, 21, body_sh)           # inner knee-panel facing step-through deck
    cv.vline(21, 10, 22, body_mid)
    cv.vline(22, 10, 20, body_hi)           # sunlit top/front ridge of leg-shield
    cv.vline(23, 10, 18, body_hi)
    cv.vline(24, 11, 17, accent_hi)         # sporty front fairing stripe
    cv.vline(25, 12, 16, body_out)          # crisp outer front contour (never melts into white!)

    # Sculpted front mudguard curving cleanly over front tire (x=22..28, y=17..19)
    cv.hline(23, 27, 17, accent_hi)
    cv.hline(22, 27, 18, accent_mid)
    cv.set(28, 18, body_out)
    cv.hline(25, 28, 19, accent_sh)
    # Front telescopic fork leg connecting steering column straight to front hub (24, 23)
    cv.vline(23, 19, 22, R["steel"][3])
    cv.vline(24, 19, 21, R["steel"][6])

    # 3/4 Handlebar Top & Windscreen Edge (x=19..25, y=5..10):
    # Far (north) handlebar grip & mirror + center meter pod + near (south) grip!
    cv.set(21, 5, R["steel"][4])            # far rear-view mirror housing
    cv.set(20, 6, R["kuro"][1])             # far left handlebar grip (north)
    cv.set(21, 6, R["kuro"][3])
    cv.rect(21, 7, 23, 9, body_mid)         # top of handlebar headset cowling
    cv.set(22, 7, body_hi)
    cv.set(21, 8, R["glass"][5])            # illuminated speedometer dial top!
    cv.set(19, 9, R["kuro"][1])             # near right handlebar grip (south)
    cv.set(20, 9, R["kuro"][3])
    cv.set(20, 10, R["kuro"][0])            # near grip drop shadow

    # Compact tinted cyan windscreen edge in front of handlebar (x=23..24, y=5..8)
    cv.set(23, 5, R["glass"][3])
    cv.set(23, 6, R["glass"][5])
    cv.set(24, 6, R["glass"][3])
    cv.set(24, 7, R["glass"][4])
    cv.set(24, 8, R["glass"][2])

    # Glowing Front Headlamp framed in crisp bezel + Amber Blinker (x=24..26, y=8..13)
    cv.set(25, 8, R["steel"][2])            # upper headlamp bezel outline
    cv.set(24, 9, R["steel"][4])
    cv.set(25, 9, R["white"][6])            # bright headlamp core
    cv.set(26, 9, R["steel"][2])            # front lens rim outline so it pops on white!
    cv.set(24, 10, R["steel"][4])
    cv.set(25, 10, R["yellow"][5])          # warm headlamp glow
    cv.set(26, 10, R["yellow"][3])          # warm outer lens edge
    cv.set(25, 11, R["steel"][2])           # lower headlamp bezel outline
    cv.set(24, 13, R["orange"][4])          # bright amber front blinker

    return cv.im


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    jobs = [
        ("mc-veh-ambulance-a", draw_ambulance("a")),
        ("mc-veh-scooter-a", draw_scooter("a")),
    ]

    all_ok = True
    for stem, im in jobs:
        out_1x = OUT_DIR / f"{stem}.png"
        out_4x = OUT_DIR / f"{stem}_4x.png"
        im.save(out_1x)
        im.resize((im.width * 4, im.height * 4), Image.Resampling.NEAREST).save(out_4x)

        rep = verify_sprite(
            out_1x,
            allowed_rgb,
            forbid_pure_black=True,
        )
        print(
            f"[{stem}] {rep.width}x{rep.height} ({rep.width // 16}x{rep.height // 16} tiles) | "
            f"ok={rep.ok} | pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} | opaque={rep.opaque_pixels} "
            f"colors={rep.unique_colors} | dL_span={rep.oklab_dl_span:.2f} "
            f"adj_dL={rep.adj_oklab_dl:.2f} | sha256={rep.pixel_sha256}"
        )
        if rep.errors:
            print("  ERRORS:", rep.errors)
            all_ok = False

    # Also verify variants b & c in-memory to ensure callable variants are 100% palette-clean
    for fn, label in ((draw_ambulance, "ambulance"), (draw_scooter, "scooter")):
        for v in ("b", "c"):
            vim = fn(v)
            tmp_check = OUT_DIR / f"_tmp_check_{label}_{v}.png"
            vim.save(tmp_check)
            vrep = verify_sprite(tmp_check, allowed_rgb, forbid_pure_black=True)
            tmp_check.unlink(missing_ok=True)
            if not vrep.ok or vrep.palette_violations or vrep.alpha_violations or vrep.pure_black_pixels:
                print(f"  VARIANT ERROR [{label}:{v}]:", vrep.errors)
                all_ok = False

    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
