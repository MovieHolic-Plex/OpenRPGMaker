#!/usr/bin/env python3
"""Strict 1-Pass Type C Orthographic 3/4 Vehicle Generator (Wave 2 Pilot).

Generates 2 vehicles in true RPG Maker / Chrono Trigger / Beodeul 0°-yaw
orthographic 3/4 top-down perspective (facing right, 0° horizontal edges,
broad 11-12px visible top roof deck with 3D rooftop hardware, zero isometric
front-face diagonal skew):
  1. mc-veh-bus-a.png       (128x48, 8x3 tiles) - Seoul Blue/Cream Trunk Bus
  2. mc-veh-firetruck-a.png (112x48, 7x3 tiles) - Korean 119 Fire Pumper Engine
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


def draw_heavy_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    *,
    flare_ramp: list[tuple[int, int, int, int]] | None = None,
) -> None:
    """Draw a crisp 11x11 commercial coach/fire-engine wheel centered at (cx, cy).

    With cy=38, wheel spans y=33..43 (touching ground at y=43).
    """
    # Optional 1px sculpted fender flare (used on firetruck stainless arches)
    if flare_ramp is not None:
        flare_rows: dict[int, list[int]] = {
            -7: [-3, -2, -1, 0, 1, 2, 3],
            -6: [-5, -4, 4, 5],
            -5: [-6, -5, 5, 6],
            -4: [-6, 6],
            -3: [-7, 7],
            -2: [-7, 7],
            -1: [-7, 7],
            0: [-7, 7],
            1: [-7, 7],
        }
        for dy, dxs in flare_rows.items():
            for dx in dxs:
                tone = flare_ramp[6] if (dy <= -6 and dx <= 1) else (
                    flare_ramp[5] if dx < 0 else flare_ramp[3]
                )
                cv.set(cx + dx, cy + dy, tone)

    # Dark wheel-well arch cutout (y=32..39 for cy=38)
    arch_half = {-6: 3, -5: 4, -4: 5, -3: 6, -2: 6, -1: 6, 0: 6, 1: 6}
    for dy, hw in arch_half.items():
        cv.hline(cx - hw, cx + hw, cy + dy, R["kuro"][0])

    # Crisp 11x11 circular rubber tire (widths: 5, 7, 9, 11, 11, 11, 11, 11, 9, 7, 5)
    tire_half = {
        -5: 2,
        -4: 3,
        -3: 4,
        -2: 5,
        -1: 5,
        0: 5,
        1: 5,
        2: 5,
        3: 4,
        4: 3,
        5: 2,
    }
    for dy, hw in tire_half.items():
        for dx in range(-hw, hw + 1):
            # Outer 1px rim of tire vs inner sidewall
            is_edge = abs(dx) == hw or abs(dy) == 5 or (abs(dy) == 4 and abs(dx) == 3)
            if is_edge:
                c = R["asphalt"][1] if (dy <= -2 and dx <= 1) else R["kuro"][0]
            else:
                if dy <= -2 and dx <= 1:
                    c = R["asphalt"][2]  # NW lit tire tread shoulder
                elif dy >= 2 or dx >= 3:
                    c = R["kuro"][1]
                else:
                    c = R["asphalt"][1]
            cv.set(cx + dx, cy + dy, c)

    # Crisp 5x5 rounded metallic commercial hub (3-5-5-5-3)
    rim_pixels: dict[tuple[int, int], tuple[int, int, int, int]] = {
        (-1, -2): R["steel"][6],
        (0, -2): R["steel"][5],
        (1, -2): R["steel"][4],
        (-2, -1): R["steel"][6],
        (-1, -1): R["steel"][2],
        (0, -1): R["steel"][5],
        (1, -1): R["steel"][2],
        (2, -1): R["steel"][4],
        (-2, 0): R["steel"][5],
        (-1, 0): R["steel"][4],
        (0, 0): R["white"][6],
        (1, 0): R["steel"][3],
        (2, 0): R["steel"][3],
        (-2, 1): R["steel"][4],
        (-1, 1): R["steel"][2],
        (0, 1): R["steel"][3],
        (1, 1): R["steel"][1],
        (2, 1): R["steel"][2],
        (-1, 2): R["steel"][3],
        (0, 2): R["steel"][3],
        (1, 2): R["steel"][2],
    }
    for (dx, dy), c in rim_pixels.items():
        cv.set(cx + dx, cy + dy, c)


def draw_bus() -> Image.Image:
    """1. mc-veh-bus-a.png — 128x48 (8x3), Seoul Blue/Cream Low-Floor City Bus."""
    cv = Canvas(128, 48)

    # --- Grounded Contact Shadow (y=41..46) ---
    cv.hline(10, 120, 41, R["asphalt"][0])
    cv.hline(8, 122, 42, R["kuro"][0])
    cv.hline(7, 123, 43, R["kuro"][0])
    cv.hline(7, 123, 44, R["kuro"][0])
    cv.hline(9, 122, 45, R["asphalt"][0])
    cv.hline(13, 119, 46, R["asphalt"][1])

    # --- Broad 12px Strictly Horizontal 3/4 Roof Deck (y=6..17) ---
    # Subtle side-elevation corner rounding at rear (x=7..10) and front (x=117..120)
    roof_spans: dict[int, tuple[int, int]] = {
        6: (10, 117),
        7: (9, 118),
        8: (9, 118),
        9: (8, 119),
        10: (8, 119),
        11: (8, 119),
        12: (8, 119),
        13: (8, 120),
        14: (7, 120),
        15: (7, 120),
        16: (7, 120),
        17: (7, 120),
    }
    for y, (x0, x1) in roof_spans.items():
        if y == 6:
            cv.hline(x0, x1, y, R["coolwhite"][0])
        elif y == 7:
            cv.hline(x0, x1, y, R["white"][6])
        elif y in (8, 9, 10):
            cv.hline(x0, x1, y, R["coolwhite"][5])
        elif y == 11:
            cv.hline(x0, x1, y, R["coolwhite"][4])
        elif y in (12, 13, 14):
            cv.hline(x0, x1, y, R["coolwhite"][5])
        elif y == 15:
            cv.hline(x0, x1, y, R["coolwhite"][4])
        elif y == 16:
            # Bright sunlit south crown ridge right before the roof turns downward
            cv.hline(x0, x1, y, R["white"][6])
        elif y == 17:
            # Upper roof brow (cream-white transit roof header with blue front/rear caps)
            cv.hline(x0, x1, y, R["coolwhite"][3])
            cv.hline(x0 + 1, x0 + 6, y, R["blue"][3])
            cv.hline(x1 - 7, x1 - 1, y, R["blue"][3])

        # Clean left & right roof profile outlines
        cv.set(x0, y, R["coolwhite"][0] if y <= 15 else R["navy"][1])
        cv.set(x1, y, R["coolwhite"][1] if y <= 15 else R["navy"][1])

    # Subtle longitudinal roof panel seam lines (strictly horizontal!)
    cv.hline(11, 116, 10, R["coolwhite"][4])
    cv.hline(11, 116, 14, R["coolwhite"][4])

    # Rear CNG / aerodynamic roof fairing ridge near x=12..20
    cv.rect(12, 8, 19, 14, R["coolwhite"][4])
    cv.hline(12, 19, 8, R["white"][6])
    cv.hline(12, 19, 14, R["coolwhite"][2])
    cv.vline(12, 8, 14, R["coolwhite"][2])
    cv.vline(19, 8, 14, R["coolwhite"][2])

    # 2 Sculpted 3D Rooftop HVAC Condenser Pods (matching mc-prop-kr-bus-nose-a!)
    for px0 in (24, 74):
        px1 = px0 + 20  # 21px wide, y=7..14 (8px tall) + 1px SE cast shadow at y=15
        # SE cast shadow on roof deck
        cv.hline(px0 + 1, px1 + 1, 15, R["coolwhite"][2])
        cv.vline(px1 + 1, 8, 15, R["coolwhite"][2])
        # Pod outer bevelled housing
        cv.rect(px0, 7, px1, 14, R["coolwhite"][5])
        cv.hline(px0, px1, 7, R["coolwhite"][1])
        cv.hline(px0 + 1, px1 - 1, 8, R["white"][6])
        cv.hline(px0, px1, 13, R["coolwhite"][3])
        cv.hline(px0, px1, 14, R["coolwhite"][1])  # 2px 3D south face of HVAC pod
        cv.vline(px0, 8, 13, R["white"][5])
        cv.vline(px1, 8, 13, R["coolwhite"][2])
        # 3 top-visible dark-slate condenser fan grilles inside each pod
        for fi in range(3):
            fx = px0 + 3 + fi * 6
            cv.rect(fx, 9, fx + 3, 12, R["kuro"][1])
            cv.hline(fx, fx + 3, 10, R["steel"][2])
            cv.set(fx, 9, R["steel"][3])
            cv.set(fx + 3, 12, R["navy"][0])

    # 2 Small Square Rooftop Escape Hatches (x=51..57 and x=100..106, y=9..13)
    for hx0 in (51, 100):
        hx1 = hx0 + 6
        cv.hline(hx0 + 1, hx1 + 1, 14, R["coolwhite"][2])
        cv.vline(hx1 + 1, 10, 14, R["coolwhite"][2])
        cv.rect(hx0, 9, hx1, 13, R["coolwhite"][1])
        cv.rect(hx0 + 1, 10, hx1 - 1, 12, R["white"][6])
        cv.hline(hx0 + 2, hx1 - 2, 11, R["coolwhite"][3])

    # Cant-rail trim line at y=18 (strictly 0° horizontal!)
    cv.hline(7, 120, 18, R["blue"][2])
    cv.hline(8, 119, 18, R["blue"][3])
    cv.set(7, 18, R["navy"][0])
    cv.set(120, 18, R["navy"][0])

    # --- 21px Strictly Vertical South-Facing Side Wall (y=19..39) ---
    # Base fill for vertical wall x=7..121, y=19..39
    cv.rect(7, 19, 120, 19, R["blue"][1])  # upper window header rail
    cv.rect(7, 20, 121, 29, R["kuro"][1])  # dark panoramic window band frame

    # Lower body (y=30..39): horizontal cream/white beltline + Seoul cobalt-blue body
    cv.hline(7, 121, 30, R["cream"][6])
    cv.hline(7, 121, 31, R["cream"][4])
    cv.hline(7, 121, 32, R["blue"][4])
    cv.hline(7, 121, 33, R["blue"][3])
    cv.rect(7, 34, 121, 36, R["blue"][2])
    cv.rect(7, 37, 121, 38, R["blue"][1])
    cv.hline(8, 121, 39, R["navy"][0])

    # Helper to render rich tinted transit glass with diagonal pale-cyan sky sheen
    def paint_glass(gx0: int, gy0: int, gx1: int, gy1: int, *, hopper: bool = True) -> None:
        for gy in range(gy0, gy1 + 1):
            for gx in range(gx0, gx1 + 1):
                # Base deep tinted glass gradient
                c = R["glass"][0] if gy >= gy0 + 4 else R["glass"][1]
                # Subtle interior seated silhouette / seatbacks near bottom
                if gy >= gy1 - 2 and ((gx - gx0) % 5 in (1, 2)):
                    c = R["navy"][1]
                # Diagonal pale-cyan sky reflection streaks
                d = (gx - gx0) + (gy - gy0)
                if d in (3, 4):
                    c = R["glass"][4]
                elif d == 5:
                    c = R["glass"][5]
                elif d == 8:
                    c = R["glass"][3]
                cv.set(gx, gy, c)
        # Top glint pixel
        cv.set(gx0 + 2, gy0, R["glass"][6])
        if hopper and (gy1 - gy0) >= 6:
            # Horizontal sliding transom / hopper bar near upper third
            cv.hline(gx0, gx1, gy0 + 2, R["kuro"][2])

    # 5 Main Panoramic Passenger Window Bays (y=21..28, framed by y=20 & y=29)
    passenger_bays = [
        (11, 25),   # Bay 1 (rear)
        (27, 41),   # Bay 2
        (43, 56),   # Bay 3
        (72, 86),   # Bay 4 (with side LED route sign)
        (88, 102),  # Bay 5 (forward)
    ]
    for bx0, bx1 in passenger_bays:
        paint_glass(bx0, 21, bx1, 28, hopper=True)
        # Subtle body panel seam below pillars
        cv.vline(bx0 - 1, 32, 38, R["blue"][1])

    # Electronic amber route LED board inside Bay 4 upper corner (x=74..82, y=21..22)
    cv.rect(74, 21, 82, 22, R["kuro"][0])
    for lx in (75, 77, 78, 80, 81):
        cv.set(lx, 21, R["orange"][4] if lx < 78 else R["yellow"][4])

    # Center Bi-Fold Low-Floor Transit Door (x=58..70, y=20..38)
    cv.rect(58, 20, 70, 38, R["kuro"][1])
    cv.vline(57, 20, 38, R["navy"][0])
    cv.vline(71, 20, 38, R["navy"][0])
    # Left & right bi-fold door glass panes extending down to low-floor sill
    paint_glass(59, 21, 63, 35, hopper=False)
    paint_glass(65, 21, 69, 35, hopper=False)
    cv.vline(64, 20, 38, R["kuro"][0])  # center rubber bi-fold seal
    # Yellow interior grab-rail glint & ADA boarding edge
    cv.vline(60, 28, 33, R["yellow"][3])
    cv.vline(68, 28, 33, R["yellow"][3])
    cv.hline(59, 63, 36, R["kuro"][2])
    cv.hline(65, 69, 36, R["kuro"][2])
    cv.hline(59, 69, 38, R["yellow"][4])

    # Front Low-Floor Boarding Door (x=104..113, y=20..38)
    cv.rect(104, 20, 113, 38, R["kuro"][1])
    cv.vline(103, 20, 38, R["navy"][0])
    paint_glass(105, 21, 108, 35, hopper=False)
    paint_glass(110, 21, 112, 35, hopper=False)
    cv.vline(109, 20, 38, R["kuro"][0])
    cv.vline(106, 28, 33, R["yellow"][3])
    cv.hline(105, 112, 36, R["kuro"][2])
    cv.hline(105, 112, 38, R["cream"][4])

    # Driver Side Window (x=115..118, y=21..28)
    paint_glass(115, 21, 118, 28, hopper=False)
    cv.hline(115, 118, 25, R["kuro"][2])  # driver sliding window bar

    # --- Strictly Vertical Right Front Face (x=118..121, ZERO isometric skew!) ---
    # Dark front destination sign box hint at top-right (x=119..120, y=19..21)
    cv.rect(119, 19, 120, 21, R["kuro"][0])
    cv.set(120, 20, R["orange"][4])
    # Wrap-around vertical front windshield profile (x=119..121, y=22..29)
    cv.vline(119, 20, 29, R["kuro"][1])  # front A-pillar
    cv.vline(120, 22, 29, R["glass"][5])
    cv.set(120, 22, R["glass"][6])
    cv.set(120, 28, R["glass"][3])
    cv.set(120, 29, R["kuro"][1])
    cv.vline(121, 22, 37, R["navy"][0])  # strictly vertical right front outline!
    # Front headlamp, turn indicator & dark reinforced front bumper
    cv.rect(119, 34, 120, 35, R["white"][6])
    cv.set(121, 34, R["coolwhite"][5])
    cv.set(121, 35, R["white"][6])
    cv.set(119, 36, R["orange"][4])
    cv.set(120, 36, R["orange"][5])
    cv.rect(118, 38, 121, 40, R["kuro"][1])
    cv.hline(118, 121, 38, R["asphalt"][3])
    # Protruding front transit mirror arm (x=121..123, y=20..24)
    cv.hline(121, 123, 20, R["kuro"][1])
    cv.vline(123, 21, 24, R["kuro"][1])
    cv.set(123, 21, R["steel"][4])

    # --- Rear Left Profile, Engine Vent Louvers & Tail Lights (x=7..20) ---
    cv.vline(7, 19, 38, R["navy"][0])
    # Rear dark glass edge hint & high brake marker
    cv.vline(8, 21, 28, R["glass"][1])
    cv.vline(9, 21, 28, R["kuro"][1])
    cv.set(8, 19, R["red"][4])
    # Vertical rear tail-light cluster (x=7..8, y=31..36)
    cv.rect(7, 31, 8, 32, R["red"][4])
    cv.rect(7, 33, 8, 34, R["orange"][4])
    cv.set(7, 35, R["white"][6])
    cv.set(8, 35, R["coolwhite"][4])
    cv.rect(7, 36, 8, 36, R["red"][3])
    cv.rect(6, 38, 9, 39, R["kuro"][1])
    cv.hline(6, 9, 38, R["asphalt"][3])

    # Rear Engine Vent Louvers (x=11..20, y=33..37)
    cv.rect(11, 33, 20, 37, R["blue"][1])
    for ly in (33, 35, 37):
        cv.hline(12, 19, ly, R["navy"][0])
    cv.vline(15, 33, 37, R["blue"][2])

    # Amber side marker reflectors along lower body
    for mx in (22, 48, 80, 115):
        cv.set(mx, 35, R["orange"][4])

    # --- Two Heavy Coach Wheels (11x11 centered at x=32 and x=95, touching y=43) ---
    draw_heavy_wheel(cv, 32, 38)
    draw_heavy_wheel(cv, 95, 38)

    return cv.im


def draw_firetruck() -> Image.Image:
    """2. mc-veh-firetruck-a.png — 112x48 (7x3), Korean 119 Fire Pumper Engine."""
    cv = Canvas(112, 48)

    # --- Grounded Contact Shadow (y=41..46) ---
    cv.hline(8, 105, 41, R["asphalt"][0])
    cv.hline(6, 107, 42, R["kuro"][0])
    cv.hline(5, 108, 43, R["kuro"][0])
    cv.hline(5, 108, 44, R["kuro"][0])
    cv.hline(7, 107, 45, R["asphalt"][0])
    cv.hline(11, 104, 46, R["asphalt"][1])

    # =========================================================================
    # 1. REAR PUMPER BODY (x=7..75, roof y=7..18, vertical wall y=19..38)
    # =========================================================================
    # --- Rear Equipment Roof Deck (x=7..75, y=7..18) ---
    cv.hline(8, 75, 7, R["maple"][1])
    cv.hline(8, 75, 8, R["red"][4])  # crimson north parapet rim
    # Bright silver/steel diamond-plate top surface (x=9..74, y=9..17)
    for y in range(9, 18):
        for x in range(9, 75):
            base = R["steel"][5] if ((x + y) % 2 == 0) else R["steel"][4]
            if (x % 4 == 0) and (y % 2 == 1):
                base = R["steel"][6]  # diamond-plate glint
            cv.set(x, y, base)
    cv.vline(7, 8, 18, R["maple"][0])
    cv.vline(8, 8, 17, R["red"][4])
    cv.vline(75, 8, 18, R["maple"][1])

    # Coiled Cream/Amber Hose Bed Compartment (x=11..34, y=8..12)
    cv.rect(10, 8, 35, 12, R["steel"][1])
    for hx in range(11, 35):
        fold = (hx - 11) % 3
        if fold == 0:
            c_top, c_bot = R["cream"][6], R["cream"][4]
        elif fold == 1:
            c_top, c_bot = R["cream"][5], R["orange"][4]
        else:
            c_top, c_bot = R["cream"][2], R["cream"][1]
        cv.set(hx, 9, c_top)
        cv.set(hx, 10, c_bot)
        cv.set(hx, 11, c_top)
    # Brass hose nozzle couplings
    cv.set(16, 10, R["yellow"][4])
    cv.set(27, 10, R["yellow"][4])

    # Chrome Water-Cannon Turret / Monitor (x=63..73, y=8..12)
    cv.rect(63, 9, 68, 12, R["steel"][2])   # circular base flange
    cv.rect(64, 9, 67, 11, R["steel"][5])   # chrome swivel turret
    cv.set(65, 9, R["white"][6])            # specular chrome highlight
    cv.set(63, 10, R["red"][4])             # red elevation handwheel
    cv.hline(68, 73, 9, R["steel"][6])      # monitor barrel pointing right
    cv.hline(68, 72, 10, R["steel"][3])
    cv.set(73, 9, R["yellow"][4])           # brass fog nozzle tip
    cv.hline(64, 73, 13, R["steel"][2])     # subtle SE cast shadow on deck

    # Stowed Horizontal Silver Aluminum Extension Ladder (x=11..61, y=13..17)
    cv.rect(11, 13, 61, 17, R["steel"][2])  # recessed dark shadow under rungs
    cv.hline(11, 61, 13, R["white"][6])     # north aluminum side rail
    cv.hline(11, 61, 17, R["steel"][5])     # south aluminum side rail
    for rx in range(13, 60, 4):
        cv.vline(rx, 14, 16, R["steel"][6])
        cv.vline(rx + 1, 14, 16, R["steel"][3])
    # Red ladder lock clamps
    for cx_lock in (23, 47):
        cv.vline(cx_lock, 13, 17, R["red"][3])
        cv.set(cx_lock, 13, R["red"][5])

    # Horizontal cant-rail drip trim at y=18
    cv.hline(8, 75, 18, R["steel"][6])
    cv.set(7, 18, R["maple"][0])

    # --- Rear Pumper Vertical South Wall (x=7..75, y=19..38) ---
    cv.rect(7, 19, 75, 20, R["red"][3])
    cv.rect(7, 21, 75, 33, R["red"][2])
    # Bold white & gold horizontal reflective safety stripe (y=34..36)
    cv.hline(7, 75, 34, R["white"][6])
    cv.hline(7, 75, 35, R["coolwhite"][4])
    cv.hline(7, 75, 36, R["yellow"][4])
    cv.hline(7, 75, 37, R["red"][1])
    # Lower diamond-plate steel rub-rail / side skirt (y=38)
    for x in range(7, 76):
        cv.set(x, 38, R["steel"][5] if (x % 2 == 0) else R["steel"][3])
    cv.vline(7, 19, 38, R["maple"][0])
    cv.vline(75, 19, 38, R["maple"][0])

    # Helper for crisp silver/steel roll-up equipment compartment shutters
    def draw_shutter(sx0: int, sy0: int, sx1: int, sy1: int) -> None:
        cv.rect(sx0, sy0, sx1, sy1, R["steel"][1])  # dark rubber perimeter seal
        for sy in range(sy0 + 1, sy1):
            tone = R["steel"][5] if ((sy - sy0) % 2 == 1) else R["steel"][3]
            cv.hline(sx0 + 1, sx1 - 1, sy, tone)
            cv.set(sx0 + 1, sy, R["steel"][6] if ((sy - sy0) % 2 == 1) else R["steel"][4])
        # Bottom anodized pull-bar & yellow latch handle
        cv.hline(sx0 + 1, sx1 - 1, sy1 - 1, R["steel"][6])
        mid = (sx0 + sx1) // 2
        cv.hline(mid - 2, mid + 2, sy1 - 1, R["yellow"][4])

    # Shutter 1 (Rear compartment above rear wheel fender, x=11..32, y=21..30)
    draw_shutter(11, 21, 32, 30)

    # Central Silver Pump Control Gauge Panel (x=36..51, y=21..33)
    cv.rect(36, 21, 51, 33, R["steel"][1])
    cv.rect(37, 22, 50, 32, R["steel"][2])
    cv.hline(37, 50, 22, R["steel"][4])
    # Top row: 3 circular pressure gauges
    for gx in (39, 43, 47):
        cv.rect(gx, 24, gx + 1, 25, R["white"][6])
        cv.set(gx + 1, 24, R["red"][4])
    # Mid row: color-coded valve levers (blue, red, yellow)
    cv.set(39, 27, R["blue"][4])
    cv.set(42, 27, R["red"][4])
    cv.set(45, 27, R["yellow"][4])
    cv.set(48, 27, R["coolwhite"][5])
    # Large chrome main suction/discharge hose coupling + auxiliary valve
    cv.rect(39, 29, 43, 31, R["steel"][5])
    cv.rect(40, 29, 42, 31, R["steel"][6])
    cv.set(41, 30, R["red"][3])
    cv.rect(46, 29, 48, 31, R["yellow"][3])

    # Shutter 2 (Forward full-height rescue compartment, x=54..73, y=21..33)
    draw_shutter(54, 21, 73, 33)

    # Rear tail lights, rear access ladder & rear step bumper (x=5..9)
    cv.vline(8, 21, 33, R["red"][3])
    for ry in range(21, 33, 3):
        cv.hline(8, 9, ry, R["steel"][5])  # rear ladder rungs
    cv.set(7, 20, R["red"][5])             # upper rear flasher
    cv.set(7, 30, R["red"][4])
    cv.set(7, 31, R["orange"][4])
    cv.set(7, 32, R["white"][6])
    cv.rect(5, 37, 7, 39, R["steel"][3])
    cv.hline(5, 7, 37, R["steel"][6])

    # Structural dark gap between pumper body and double-cab at x=76
    cv.vline(76, 8, 38, R["kuro"][0])

    # =========================================================================
    # 2. FRONT CREW DOUBLE-CAB (x=77..105, roof y=7..18, wall y=19..38)
    # =========================================================================
    cab_roof_spans: dict[int, tuple[int, int]] = {
        7: (77, 102),
        8: (77, 102),
        9: (77, 103),
        10: (77, 103),
        11: (77, 103),
        12: (77, 103),
        13: (77, 104),
        14: (77, 104),
        15: (77, 104),
        16: (77, 104),
        17: (77, 104),
        18: (77, 104),
    }
    for y, (x0, x1) in cab_roof_spans.items():
        if y == 7:
            cv.hline(x0, x1, y, R["maple"][1])
        elif y == 8:
            cv.hline(x0, x1, y, R["red"][5])
        elif y in range(9, 16):
            cv.hline(x0, x1, y, R["red"][4])
        elif y == 16:
            cv.hline(x0, x1, y, R["red"][5])  # sunlit south roof crown
        elif y == 17:
            cv.hline(x0, x1, y, R["red"][3])
        elif y == 18:
            cv.hline(x0, x1, y, R["maple"][1])  # cab cant-rail
        cv.set(x0, y, R["maple"][1])
        cv.set(x1, y, R["maple"][1])

    # White cab roof hatch / AC unit (x=80..86, y=10..14)
    cv.hline(81, 87, 15, R["red"][2])  # SE cast shadow
    cv.vline(87, 11, 15, R["red"][2])
    cv.rect(80, 10, 86, 14, R["coolwhite"][2])
    cv.rect(81, 11, 85, 13, R["white"][6])

    # Crisp Red & Blue Emergency Strobe Lightbar centered on horizontal cab roof!
    # Transverse north-to-south bar across roof width (x=92..97, y=8..16)
    cv.hline(93, 98, 17, R["red"][2])  # cast shadow on cab roof
    cv.vline(98, 9, 17, R["red"][2])
    cv.rect(92, 8, 97, 16, R["kuro"][1])  # mounting base frame
    # North strobe pod: glowing crimson/red (y=8..11)
    cv.rect(93, 8, 96, 11, R["red"][4])
    cv.rect(94, 9, 95, 10, R["pink"][5])
    cv.set(94, 9, R["white"][6])
    # Center chrome siren speaker module (y=12)
    cv.hline(93, 96, 12, R["steel"][6])
    # South strobe pod: glowing cobalt/cyan-blue (y=13..16)
    cv.rect(93, 13, 96, 16, R["blue"][3])
    cv.rect(94, 14, 95, 15, R["blue"][5])
    cv.set(94, 14, R["white"][6])

    # --- Front Double-Cab Vertical South Wall (x=77..105, y=19..38) ---
    cv.rect(77, 19, 104, 20, R["red"][3])
    cv.rect(77, 21, 105, 33, R["red"][2])
    # Continuation of white & gold reflective 119 stripe across cab doors
    cv.hline(77, 104, 34, R["white"][6])
    cv.hline(77, 104, 35, R["coolwhite"][4])
    cv.hline(77, 104, 36, R["yellow"][4])
    cv.hline(77, 104, 37, R["red"][1])
    cv.hline(77, 104, 38, R["maple"][0])

    # Rear Crew Cab Window (x=80..88, y=21..29) + door frame & chrome grab handle
    cv.rect(79, 20, 89, 29, R["kuro"][1])
    for gy in range(21, 29):
        for gx in range(80, 89):
            c = R["glass"][0] if gy >= 25 else R["glass"][1]
            d = (gx - 80) + (gy - 21)
            if d in (3, 4):
                c = R["glass"][4]
            elif d == 5:
                c = R["glass"][5]
            cv.set(gx, gy, c)
    cv.set(81, 21, R["glass"][6])
    cv.vline(78, 22, 32, R["steel"][6])  # vertical chrome crew grab bar
    cv.vline(90, 20, 37, R["maple"][1])  # cab door seam
    cv.hline(81, 82, 31, R["steel"][6])  # rear door handle

    # Front Driver Cab Window (x=92..100, y=21..29)
    cv.rect(91, 20, 101, 29, R["kuro"][1])
    for gy in range(21, 29):
        for gx in range(92, 101):
            c = R["glass"][0] if gy >= 25 else R["glass"][1]
            d = (gx - 92) + (gy - 21)
            if d in (3, 4):
                c = R["glass"][4]
            elif d == 5:
                c = R["glass"][5]
            cv.set(gx, gy, c)
    cv.set(93, 21, R["glass"][6])
    cv.set(99, 27, R["kuro"][2])         # steering wheel rim hint
    cv.hline(93, 94, 31, R["steel"][6])  # driver door handle
    cv.vline(101, 20, 37, R["maple"][1])

    # --- Strictly Vertical Right Front Face (x=102..107, ZERO isometric skew!) ---
    # Wrap-around vertical front windshield right profile (x=103..104, y=20..29)
    cv.vline(102, 20, 29, R["kuro"][1])  # A-pillar
    cv.vline(103, 20, 29, R["glass"][4])
    cv.vline(103, 21, 24, R["glass"][6])
    cv.vline(104, 20, 29, R["kuro"][1])
    # Tall side mirror arm & mirror head (x=105..106, y=21..26)
    cv.hline(104, 106, 21, R["kuro"][1])
    cv.vline(106, 22, 26, R["steel"][5])
    cv.vline(105, 22, 26, R["kuro"][1])
    cv.hline(104, 106, 26, R["kuro"][1])
    # Front chrome radiator grille edge + emergency flasher + amber/white headlight
    cv.vline(104, 30, 33, R["steel"][6])
    cv.vline(105, 30, 36, R["maple"][0])
    cv.set(103, 31, R["red"][5])         # front grille strobe
    cv.set(103, 32, R["steel"][5])
    cv.rect(103, 34, 104, 35, R["white"][6])  # bright headlight
    cv.set(103, 36, R["orange"][4])           # amber turn lamp
    cv.set(104, 36, R["orange"][5])
    # Heavy protruding steel rescue front bumper (x=102..107, y=37..40)
    cv.rect(102, 37, 107, 40, R["steel"][3])
    cv.hline(102, 107, 37, R["steel"][6])
    cv.hline(102, 106, 38, R["steel"][5])
    cv.hline(102, 107, 40, R["kuro"][1])
    cv.vline(107, 37, 39, R["steel"][2])
    cv.set(106, 38, R["red"][4])         # front red tow shackle accent

    # =========================================================================
    # 3. TWO HEAVY FIRE-ENGINE WHEELS (11x11 at x=27 and x=87, touching y=43)
    # =========================================================================
    draw_heavy_wheel(cv, 27, 38, flare_ramp=R["steel"])
    draw_heavy_wheel(cv, 87, 38, flare_ramp=R["steel"])

    return cv.im


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    jobs = [
        ("mc-veh-bus-a", draw_bus()),
        ("mc-veh-firetruck-a", draw_firetruck()),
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

    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
