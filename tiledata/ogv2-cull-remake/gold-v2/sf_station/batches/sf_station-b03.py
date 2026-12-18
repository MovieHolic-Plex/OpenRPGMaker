#!/usr/bin/env python3
"""Bespoke 1-pass pixel art generator for sf_station-b03 (10 items).

Palette: harness/object-gen-v2/palettes/hunter-gate.json
Craft rules:
- Zero shared box templates; bespoke geometry and silhouettes per item
- Clear 3/4 top-down orthographic perspective (visible top plane / elliptical cap + front face + grounded shadow)
- 100% locked hunter-gate palette (pv=0), binary alpha 0/255 (av=0), zero #000000 (pure_black=0)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image


ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "sf_station-b03_out"


def hex_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    RAW_RAMPS = json.load(f)["ramps"]

P: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_rgba(c) for c in v] for k, v in RAW_RAMPS.items()
}
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, c)

    def fill(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.set(x, y, c)

    def save(self, name: str) -> None:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(OUT_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# 1. sf-dish-small (16x32) — 소형 안테나 접시(받침 상자 + 작은 흰 접시)
# ---------------------------------------------------------------------------
def build_sf_dish_small() -> None:
    c = Canvas(16, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    teal = P["teal"]
    org = P["orange"]
    asph = P["asphalt"]

    # Grounded contact shadow
    c.hline(3, 14, 30, asph[0])
    c.hline(4, 13, 31, asph[0])

    # Flanged anchor feet (y=28..30)
    c.fill(1, 28, 4, 29, steel[2])
    c.hline(2, 4, 28, steel[4])
    c.hline(1, 4, 30, kuro[0])
    c.set(1, 29, kuro[0])

    c.fill(11, 28, 14, 29, steel[1])
    c.hline(11, 13, 28, steel[3])
    c.hline(11, 14, 30, kuro[0])
    c.set(14, 29, kuro[0])

    # Chamfered pedestal control box: 3/4 top deck (y=18..21) + front face (y=22..29)
    c.hline(4, 11, 17, kuro[0])
    c.set(3, 18, kuro[0])
    c.set(12, 18, kuro[0])
    c.hline(4, 11, 18, steel[5])
    c.hline(3, 12, 19, steel[4])
    c.hline(3, 12, 20, steel[4])
    c.hline(3, 12, 21, wh[5])  # 1px crisp front bevel
    c.vline(2, 19, 28, kuro[0])
    c.vline(13, 19, 28, kuro[0])

    # Overhang eave + front face
    c.hline(3, 12, 22, kuro[1])
    for y in range(23, 29):
        c.hline(3, 12, y, steel[2] if y < 27 else steel[1])
        c.set(3, y, steel[3])
        c.set(12, y, kuro[2])
    c.hline(3, 12, 29, kuro[0])

    # Control panel inset + telemetry LEDs
    c.fill(4, 24, 11, 27, kuro[1])
    c.set(5, 25, teal[5])
    c.set(6, 25, teal[3])
    c.set(8, 25, org[4])
    c.hline(5, 10, 27, steel[3])

    # Gimbal neck & orange actuator piston (y=15..18)
    c.fill(6, 15, 9, 18, steel[2])
    c.vline(6, 15, 18, steel[4])
    c.vline(9, 15, 18, kuro[1])
    c.vline(5, 16, 17, kuro[0])
    c.vline(10, 16, 17, kuro[0])
    c.set(10, 15, org[4])

    # 3/4 Tilted Parabolic Dish (tilted up-right so we see rear convex cup on bottom-left
    # and bright concave dish face angled at 3/4!)
    # Rear dish housing crescent (shifted +1.3 down-left for 3D bowl thickness)
    for y in range(3, 16):
        for x in range(1, 14):
            dx = (x - 7.0) / 5.4
            dy = (y - 9.8) / 5.2
            # Tilted ellipse
            u = dx * 0.88 + dy * 0.46
            v = -dx * 0.46 + dy * 0.88
            d2 = (u / 1.05) ** 2 + (v / 0.88) ** 2
            if d2 <= 1.0:
                c.set(x, y, kuro[0] if d2 > 0.72 else steel[3])

    # Front concave white parabolic face (center=(8.0, 8.6), tilted 3/4 ellipse)
    for y in range(2, 16):
        for x in range(2, 15):
            dx = (x - 8.0) / 5.5
            dy = (y - 8.6) / 5.0
            u = dx * 0.90 + dy * 0.43
            v = -dx * 0.43 + dy * 0.90
            d2 = (u / 1.02) ** 2 + (v / 0.82) ** 2
            if d2 <= 1.04:
                if d2 >= 0.80:
                    if dy < -0.15 or dx < -0.25:
                        col = kuro[0] if d2 >= 0.92 else wh[6]
                    else:
                        col = kuro[0] if d2 >= 0.90 else cw[4]
                else:
                    # Concave shading: shadowed inner left wall, sunlit lower-right parabolic face
                    bowl = 0.35 * dx + 0.25 * dy + 0.30 * d2
                    if bowl > 0.22:
                        col = wh[6]
                    elif bowl > 0.0:
                        col = wh[5]
                    elif bowl > -0.20:
                        col = cw[4]
                    else:
                        col = cw[3]
                c.set(x, y, col)

    # Dish center hub + crisp diagonal LNB feed-horn arm pointing up-right!
    c.fill(7, 8, 9, 10, steel[2])
    c.set(8, 9, steel[4])
    # Feed arm + glowing cyan/orange receiver node protruding cleanly up-right
    c.set(9, 8, steel[5])
    c.set(10, 7, wh[6])
    c.fill(10, 5, 11, 6, kuro[1])
    c.set(11, 5, teal[5])
    c.set(10, 6, org[4])
    # Thin tripod struts to dish rim
    c.set(6, 5, cw[2])
    c.set(7, 6, steel[4])
    c.set(11, 9, steel[4])

    c.save("sf-dish-small")


# ---------------------------------------------------------------------------
# 2. sf-docking-gate (64x64) — 도킹 게이트(둥근 도킹 고리 + 안쪽 해치 + 고정 집게 넷)
# ---------------------------------------------------------------------------
def build_sf_docking_gate() -> None:
    c = Canvas(64, 64)
    kuro = P["kuro"]
    steel = P["steel"]
    ib = P["ibushi"]
    cw = P["coolwhite"]
    wh = P["white"]
    teal = P["teal"]
    glass = P["glass"]
    org = P["orange"]
    grn = P["green"]
    asph = P["asphalt"]

    # Grounded heavy contact shadow under stanchions & threshold
    c.fill(7, 60, 57, 62, asph[0])
    c.hline(10, 54, 63, asph[0])

    # Lower deck support stanchions (left & right heavy cradles anchoring the ring)
    for sx0, sx1 in [(9, 18), (45, 54)]:
        c.fill(sx0, 46, sx1, 60, steel[2])
        c.hline(sx0, sx1, 46, steel[5])
        c.hline(sx0, sx1, 47, steel[4])
        c.vline(sx0, 46, 60, kuro[0])
        c.vline(sx1, 46, 60, kuro[0])
        c.hline(sx0, sx1, 60, kuro[0])
        c.set(sx0 + 2, 57, steel[5])
        c.set(sx1 - 2, 57, steel[5])

    # Unified 3/4 cylindrical barrel + front docking ring!
    # Barrel spans from back circle (cy_back = 27.5) to front circle (cy_front = 32.5), same R_OUT = 25.0
    # So left/right outer walls at x = cx +- 25.0 are razor-smooth vertical tangents with zero stair-step clash!
    cx = 31.5
    cy_back = 27.5
    cy_front = 32.5
    R_OUT = 25.0
    R_COLLAR_IN = 18.0
    R_CHAN_IN = 15.4

    # Step A: Draw 3/4 extruded outer barrel (union of circles from cy_back to cy_front)
    for y in range(2, 58):
        for x in range(6, 58):
            dx = x - cx
            if abs(dx) > R_OUT:
                continue
            if y < cy_back:
                r = math.hypot(dx, y - cy_back)
            elif y > cy_front:
                r = math.hypot(dx, y - cy_front)
            else:
                r = abs(dx)

            if r <= R_OUT:
                if r >= R_OUT - 1.1:
                    c.set(x, y, kuro[0])
                else:
                    # Lit 3/4 upper barrel crown
                    ang = dx / R_OUT
                    if ang < -0.35:
                        col = wh[5]
                    elif ang < 0.15:
                        col = cw[4]
                    elif ang < 0.55:
                        col = cw[3]
                    else:
                        col = steel[3]
                    c.set(x, y, col)

    # Panel ribs across the 3/4 top crown
    for rx in [20, 26, 37, 43]:
        for ry in range(3, 12):
            if c.get(rx, ry) not in (TRANSPARENT, kuro[0]):
                c.set(rx, ry, steel[2])

    # Step B: Draw front docking ring face & recessed inner blast hatch (centered at cx, cy_front)
    for y in range(7, 59):
        for x in range(6, 58):
            dx = x - cx
            dy = y - cy_front
            r = math.hypot(dx, dy)
            if r > R_OUT:
                continue

            if r >= R_OUT - 1.1:
                # Crisp front bevel along upper arc, dark outline along lower/side arc
                if dy < -5 and abs(dx) < R_OUT - 1.5:
                    c.set(x, y, wh[6] if dx < 8 else cw[4])
                else:
                    c.set(x, y, kuro[0])
            elif r >= R_COLLAR_IN:
                light = (-0.6 * dx - 0.8 * dy) / R_OUT
                if light > 0.45:
                    col = wh[5]
                elif light > 0.15:
                    col = cw[4]
                elif light > -0.20:
                    col = cw[3]
                elif light > -0.55:
                    col = steel[4]
                else:
                    col = steel[2]

                if abs(dx) < 0.65 or abs(dy) < 0.65:
                    col = steel[1]
                if dy > 15.2 and abs(dx) < 13:
                    stripe = (x + y) % 6
                    col = org[4] if stripe < 3 else kuro[1]
                c.set(x, y, col)
            elif r >= R_CHAN_IN:
                if r >= R_COLLAR_IN - 1.0:
                    c.set(x, y, kuro[0])
                else:
                    c.set(x, y, kuro[1] if dy < 0 else steel[1])
            else:
                # Inner pressurized airlock blast hatch with 3/4 recessed top soffit!
                dy_recess = (y - 3.2) - cy_front
                r_recess = math.hypot(dx, dy_recess)
                if dy < 0 and r_recess > R_CHAN_IN - 1.2:
                    c.set(x, y, kuro[0] if r > R_CHAN_IN - 1.2 else steel[1])
                else:
                    door_l = (-0.5 * dx - 0.6 * dy) / R_CHAN_IN
                    if door_l > 0.25:
                        col = ib[5]
                    elif door_l > -0.25:
                        col = ib[4]
                    else:
                        col = ib[2]

                    if abs(dx) <= 1.0:
                        col = kuro[0] if abs(dx) < 0.6 else steel[5]
                    elif int(abs(dy)) in (5, 10):
                        col = ib[2] if dy > 0 else ib[5]
                    c.set(x, y, col)

    # Dual armored cyan sight ports on inner blast doors
    for px0, px1 in [(22, 27), (36, 41)]:
        c.fill(px0 - 1, 24, px1 + 1, 29, kuro[1])
        c.fill(px0, 25, px1, 28, glass[2])
        c.hline(px0, px1, 25, glass[5])
        c.set(px0 + 1, 26, glass[6])
        c.set(px0 + 2, 27, teal[4])

    # Central rotary locking wheel
    for y in range(29, 38):
        for x in range(27, 37):
            rr = math.hypot(x - 31.5, y - 33.0)
            if rr <= 4.6:
                if rr >= 3.6:
                    c.set(x, y, kuro[0])
                elif rr >= 2.2:
                    c.set(x, y, org[5] if (x + y) < 64 else org[3])
                else:
                    c.set(x, y, wh[6] if rr < 1.2 else steel[3])

    # Cardinal status beacons on collar (top & sides)
    c.fill(30, 9, 33, 11, kuro[0])
    c.hline(31, 32, 10, teal[5])
    c.fill(9, 31, 11, 34, kuro[0])
    c.vline(10, 32, 33, grn[4])
    c.fill(52, 31, 54, 34, kuro[0])
    c.vline(53, 32, 33, grn[4])

    # FOUR Heavy Hydraulic Docking Clamps (고정 집게 넷) locked radially onto the collar!
    def draw_clamp(cx0: int, cy0: int, dx_in: int, dy_in: int) -> None:
        # Steel hydraulic bridge connecting housing to inner collar channel
        bx0 = min(cx0, cx0 + dx_in * 5)
        bx1 = max(cx0, cx0 + dx_in * 5)
        by0 = min(cy0, cy0 + dy_in * 4)
        by1 = max(cy0, cy0 + dy_in * 4)
        c.fill(bx0 - 1, by0 - 1, bx1 + 1, by1 + 1, kuro[0])
        c.fill(bx0, by0, bx1, by1, steel[3])
        c.hline(bx0, bx1, by0, steel[5])

        # Outer mount housing (chamfered 9x8 orange-and-steel actuator pod with 3/4 top plane)
        for yy in range(cy0 - 4, cy0 + 4):
            for xx in range(cx0 - 4, cx0 + 5):
                if abs(xx - cx0) == 4 and (yy == cy0 - 4 or yy == cy0 + 3):
                    continue
                if abs(xx - cx0) == 4 or yy == cy0 - 4 or yy == cy0 + 3:
                    c.set(xx, yy, kuro[0])
                elif yy <= cy0 - 2:
                    c.set(xx, yy, org[5] if xx <= cx0 else org[4])
                elif yy == cy0 - 1:
                    c.set(xx, yy, wh[5] if abs(xx - cx0) <= 2 else org[4])
                else:
                    c.set(xx, yy, org[3] if xx <= cx0 else org[2])

        # Articulated steel locking claw gripping the inner ring seam
        jx = cx0 + dx_in * 5
        jy = cy0 + dy_in * 4
        c.fill(jx - 2, jy - 2, jx + 2, jy + 2, kuro[0])
        c.fill(jx - 1, jy - 1, jx + 1, jy + 1, steel[5])
        c.set(jx - dx_in, jy - dy_in, wh[6])
        c.set(cx0, cy0 + 1, kuro[1])

    draw_clamp(11, 14, 1, 1)    # NW clamp
    draw_clamp(52, 14, -1, 1)   # NE clamp
    draw_clamp(11, 46, 1, -1)   # SW clamp
    draw_clamp(52, 46, -1, -1)  # SE clamp

    # Heavy lower docking deck threshold platform (y=53..61, x=15..48)
    c.hline(16, 47, 52, kuro[0])
    c.fill(16, 53, 47, 56, steel[5])
    c.hline(16, 47, 56, wh[5])
    c.hline(16, 47, 57, kuro[1])
    c.fill(16, 58, 47, 60, steel[2])
    c.vline(15, 53, 60, kuro[0])
    c.vline(48, 53, 60, kuro[0])
    c.hline(15, 48, 61, kuro[0])
    for lx in [19, 25, 38, 44]:
        c.hline(lx, lx + 1, 54, teal[5])
        c.hline(lx, lx + 1, 59, org[4])

    c.save("sf-docking-gate")


# ---------------------------------------------------------------------------
# 3. sf-fire-extinguisher (16x16) — 벽 소화기 상자(흰 케이스 + 주황 통 + 노즐)
# ---------------------------------------------------------------------------
def build_sf_fire_extinguisher() -> None:
    c = Canvas(16, 16)
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    glass = P["glass"]
    org = P["orange"]
    red = P["red"]
    asph = P["asphalt"]

    # Wall drop shadow (down-right)
    c.hline(3, 14, 15, asph[0])
    c.vline(14, 3, 14, asph[0])

    # Chamfered white emergency cabinet: 4px 3/4 top hood (y=1..4) + front body (y=5..14)
    c.hline(3, 12, 0, kuro[0])
    c.set(2, 1, kuro[0])
    c.set(13, 1, kuro[0])
    c.hline(3, 12, 1, wh[6])
    c.hline(2, 13, 2, wh[5])
    c.hline(2, 12, 3, red[3])
    c.hline(2, 12, 4, red[4])  # red emergency front lip bevel!
    c.set(2, 4, red[5])

    # Crisp dark side walls & bottom frame
    c.vline(1, 2, 13, kuro[0])
    c.vline(13, 2, 13, kuro[0])
    c.hline(2, 13, 14, kuro[0])

    # White cabinet front frame (y=5..13)
    c.fill(2, 5, 12, 13, wh[4])
    c.vline(2, 5, 13, wh[6])
    c.vline(12, 5, 13, cw[3])
    c.hline(2, 12, 5, cw[1])  # 1px top overhang shadow

    # Recessed dark window alcove (x=3..10, y=6..12)
    c.fill(3, 6, 10, 12, glass[0])
    c.hline(3, 10, 6, kuro[0])

    # Vivid Orange Extinguisher Cylinder inside (x=6..9, y=6..12)
    c.set(7, 6, steel[5])        # top trigger lever
    c.set(8, 6, red[4])          # safety pin handle
    c.set(7, 7, wh[6])           # tiny pressure gauge dial
    c.set(8, 7, org[4])
    for y in range(8, 13):
        c.set(6, y, org[5])
        c.set(7, y, org[4])
        c.set(8, y, org[3])
        c.set(9, y, org[1])
    c.set(6, 10, wh[6])
    c.set(7, 10, cw[4])
    c.set(8, 10, cw[2])

    # Black hose & flared nozzle horn on left side of cylinder (x=3..5, y=7..12)
    c.set(6, 7, kuro[2])
    c.set(5, 7, kuro[2])
    c.set(4, 8, kuro[2])
    c.set(4, 9, kuro[1])
    c.set(4, 10, steel[4])
    c.fill(3, 11, 5, 12, kuro[2])
    c.set(4, 11, steel[5])

    # Crisp diagonal glass reflection glint
    c.set(9, 7, glass[5])
    c.set(10, 8, glass[4])

    # Right cabinet latch & red LED
    c.set(11, 7, red[4])
    c.vline(11, 9, 11, steel[3])

    c.save("sf-fire-extinguisher")


# ---------------------------------------------------------------------------
# 4. sf-fuel-tank (32x32) — 연료 탱크(세운 원통 + 주황 띠 + 윗면 밸브 + 계량 창)
# ---------------------------------------------------------------------------
def build_sf_fuel_tank() -> None:
    c = Canvas(32, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    teal = P["teal"]
    glass = P["glass"]
    org = P["orange"]
    red = P["red"]
    asph = P["asphalt"]

    # Grounded elliptical contact shadow + pipe shadow
    c.fill(4, 29, 29, 30, asph[0])
    c.hline(6, 27, 31, asph[0])

    # Heavy skid base & three anchor feet (y=26..30)
    c.fill(4, 26, 25, 28, steel[2])
    c.hline(4, 25, 26, steel[4])
    c.vline(3, 26, 29, kuro[0])
    c.vline(26, 26, 29, kuro[0])
    c.hline(3, 26, 29, kuro[0])
    for fx in [4, 13, 22]:
        c.fill(fx, 28, fx + 3, 30, steel[3])
        c.hline(fx, fx + 3, 30, kuro[0])

    # Asymmetric right-side external feed pipe & flange (x=25..29, y=13..28)
    c.fill(25, 14, 27, 16, steel[3])
    c.vline(27, 14, 27, steel[4])
    c.vline(28, 14, 27, steel[2])
    c.vline(29, 14, 27, kuro[0])
    c.vline(26, 17, 26, kuro[0])
    c.hline(26, 29, 13, kuro[0])
    c.hline(26, 28, 20, org[4])
    c.fill(26, 27, 29, 28, steel[3])
    c.hline(26, 29, 29, kuro[0])

    # Cylindrical tank body: exact x=4..25 (cx=14.5, half_w=10.5) — zero protruding dome ears!
    cx = 14.5
    rx = 10.5

    def cyl_tone(x: int, ramp: list[tuple[int, int, int, int]]) -> tuple[int, int, int, int]:
        u = (x - cx) / rx
        if u < -0.80:
            return ramp[2]
        elif u < -0.55:
            return ramp[4]
        elif u < -0.22:
            return ramp[5]
        elif u < 0.16:
            return ramp[4]
        elif u < 0.52:
            return ramp[3]
        elif u < 0.80:
            return ramp[1]
        else:
            return ramp[2]

    white_cyl = [cw[0], cw[1], cw[2], cw[3], cw[4], wh[6]]
    org_cyl = [org[0], org[1], org[2], org[3], org[4], org[5]]
    steel_cyl = [steel[0], steel[1], steel[2], steel[3], steel[4], steel[6]]

    for y in range(8, 27):
        for x in range(4, 26):
            if x == 4 or x == 25:
                c.set(x, y, kuro[0])
                continue
            u = (x - cx) / rx
            curve = int(round(1.8 * math.sqrt(max(0.0, 1.0 - u * u))))
            yb = y - curve
            if yb == 11 or yb == 22:
                col = steel_cyl[2] if u > 0.1 else steel_cyl[4]
            elif 13 <= yb <= 17:
                col = cyl_tone(x, org_cyl)
                if yb == 13:
                    col = org[5] if u < 0.15 else org[3]
                elif yb == 17:
                    col = org[1] if u > -0.2 else org[2]
            else:
                col = cyl_tone(x, white_cyl)
            c.set(x, y, col)

    # Rounded elliptical bottom seam of cylinder
    for x in range(5, 25):
        u = (x - cx) / rx
        by = 25 + int(round(2.2 * math.sqrt(max(0.0, 1.0 - u * u))))
        c.set(x, by, kuro[0])
        if by - 1 >= 25:
            c.set(x, by - 1, cyl_tone(x, steel_cyl))

    # 3/4 Elliptical Dome Top Cap constrained strictly to x=4..25 (rx_dome=10.3, ry_dome=3.8 -> 8px tall ellipse!)
    for y in range(4, 13):
        for x in range(4, 26):
            dx = (x - cx) / 10.3
            dy = (y - 8.2) / 3.8
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if x == 4 or x == 25 or (dy < 0 and d2 >= 0.80):
                    c.set(x, y, kuro[0])
                elif dy >= 0 and d2 >= 0.80:
                    # Smooth front elliptical dome bevel blending into cylinder!
                    c.set(x, y, wh[6] if dx < 0.25 else cw[4])
                else:
                    light = -0.5 * dx - 0.6 * dy
                    if light > 0.22:
                        c.set(x, y, wh[6])
                    elif light > -0.08:
                        c.set(x, y, cw[5])
                    elif light > -0.35:
                        c.set(x, y, cw[4])
                    else:
                        c.set(x, y, cw[3])

    # Top Rotary Valve Assembly (윗면 밸브, y=1..8)
    c.fill(12, 5, 17, 7, steel[2])
    c.hline(13, 16, 5, steel[4])
    c.fill(14, 3, 15, 6, steel[4])
    c.set(14, 4, wh[6])
    # Red rotary handwheel on top
    c.hline(12, 17, 1, kuro[0])
    c.hline(12, 17, 2, red[4])
    c.set(11, 2, kuro[0])
    c.set(18, 2, kuro[0])
    c.set(12, 2, red[5])
    c.set(14, 2, wh[6])
    c.hline(12, 17, 3, kuro[0])
    # Side pressure gauge dial next to valve
    c.fill(19, 3, 21, 5, kuro[0])
    c.set(20, 4, wh[6])
    c.set(18, 5, steel[4])

    # Vertical Sight-Glass Metering Window (계량 창, x=13..17, y=12..24)
    c.fill(13, 12, 17, 24, kuro[0])
    c.vline(13, 13, 23, steel[4])
    c.vline(17, 13, 23, steel[2])
    c.fill(14, 13, 16, 15, glass[0])
    c.set(14, 14, glass[4])
    c.hline(14, 16, 16, teal[5])
    for y in range(17, 24):
        c.set(14, y, teal[5])
        c.set(15, y, teal[3])
        c.set(16, y, teal[2])
        if y in (15, 18, 21):
            c.set(17, y, wh[5])

    c.save("sf-fuel-tank")


# ---------------------------------------------------------------------------
# 5. sf-fume-hood (32x32) — 흄 후드 실험장(밝은 윗판 윗면 8줄 + 둥근 배기구 + 유리 가림창 속 기구 + 아래 수납)
# ---------------------------------------------------------------------------
def build_sf_fume_hood() -> None:
    c = Canvas(32, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    tile = P["tile"]
    glass = P["glass"]
    teal = P["teal"]
    org = P["orange"]
    grn = P["green"]
    asph = P["asphalt"]

    # Grounded contact shadow
    c.fill(2, 30, 30, 31, asph[0])

    # 1) 밝은 윗판 윗면 8줄 (y=3..10: 8 full rows of bright 3/4 hood top plane!)
    c.hline(3, 28, 2, kuro[0])
    c.set(2, 3, kuro[0])
    c.set(29, 3, kuro[0])
    for y in range(3, 10):
        x0, x1 = (3, 28) if y == 3 else (2, 29)
        tone = wh[5] if y <= 5 else cw[4]
        c.hline(x0, x1, y, tone)
        c.set(x0, y, wh[6])
        c.set(x1, y, cw[2])
    c.hline(5, 26, 8, cw[3])
    c.hline(2, 29, 10, wh[6])  # Row 8 of top plane: crisp front bevel
    c.vline(1, 4, 20, kuro[0])
    c.vline(30, 4, 20, kuro[0])

    # 2) 둥근 배기구 (Round cylindrical exhaust collar rising on top plane, cx=15.5, y=0..7)
    # Curved cylinder base seam (y=5..7) + elliptical top duct opening (y=0..4)
    for y in range(2, 7):
        for x in range(11, 21):
            if x == 11 or x == 20:
                c.set(x, y, kuro[0])
            elif x <= 13:
                c.set(x, y, wh[5] if x == 13 else steel[5])
            elif x <= 16:
                c.set(x, y, steel[4])
            elif x <= 18:
                c.set(x, y, steel[2])
            else:
                c.set(x, y, steel[1])
    # Curved elliptical bottom flange resting on white roof
    c.hline(12, 19, 6, steel[3])
    c.hline(13, 18, 7, kuro[0])
    c.set(12, 6, kuro[0])
    c.set(19, 6, kuro[0])
    # Elliptical 3/4 top duct mouth (y=0..4, x=11..20)
    for y in range(0, 5):
        for x in range(11, 21):
            dx = (x - 15.5) / 4.4
            dy = (y - 2.0) / 1.9
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.62:
                    c.set(x, y, kuro[0] if dy < 0 else (wh[6] if dx < 0.2 else steel[4]))
                else:
                    c.set(x, y, steel[2] if y == 2 else kuro[0])

    # Upper hood fascia overhang + Side pillars + Right monitor column (y=11..20)
    c.hline(2, 29, 11, cw[1])
    c.fill(2, 12, 3, 20, cw[4])
    c.vline(2, 12, 20, wh[5])
    c.fill(25, 12, 29, 20, cw[3])
    c.vline(25, 12, 20, cw[1])
    c.fill(26, 13, 28, 16, kuro[0])
    c.set(27, 14, teal[5])
    c.set(27, 15, grn[4])
    c.set(27, 18, org[4])

    # 3) 유리 가림창 속 기구 (recessed illuminated lab chamber x=4..24, y=12..20)
    c.fill(4, 12, 24, 20, glass[0])
    c.hline(4, 24, 12, kuro[0])
    c.hline(4, 24, 13, glass[1])
    c.hline(6, 22, 13, glass[5])

    # Left: glowing cyan Erlenmeyer flask
    c.vline(8, 15, 16, glass[5])
    c.hline(7, 9, 17, glass[4])
    c.hline(6, 10, 18, teal[5])
    c.hline(6, 10, 19, teal[4])
    c.hline(6, 10, 20, steel[3])

    # Center-right: amber boiling flask + condenser bridge + right cylinder
    c.hline(12, 16, 15, glass[4])
    c.vline(16, 15, 16, glass[5])
    c.fill(15, 17, 18, 19, org[4])
    c.set(15, 17, org[5])
    c.set(18, 19, org[2])
    c.hline(15, 18, 20, steel[4])
    c.vline(21, 15, 19, teal[4])
    c.vline(22, 15, 19, glass[3])
    c.set(21, 15, wh[6])

    # Sliding transparent glass sash bar + diagonal reflections
    c.hline(4, 24, 17, cw[4])
    c.hline(11, 17, 17, wh[6])
    for gx, gy in [(5, 14), (6, 15), (19, 14), (20, 15), (21, 16)]:
        c.set(gx, gy, glass[6])

    # Protruding worktop counter lip (x=1..30, y=21..22)
    c.hline(1, 30, 21, wh[6])
    c.hline(1, 30, 22, steel[3])
    c.set(0, 21, kuro[0])
    c.set(31, 21, kuro[0])
    c.set(0, 22, kuro[0])
    c.set(31, 22, kuro[0])

    # 4) 아래 수납 (Lower chemical storage base cabinet, x=2..29, y=23..30)
    c.hline(2, 29, 23, kuro[0])
    c.vline(2, 23, 30, kuro[0])
    c.vline(29, 23, 30, kuro[0])
    c.fill(3, 24, 28, 29, tile[2])
    c.vline(15, 24, 29, kuro[0])
    c.vline(16, 24, 29, tile[3])
    for dx0, dx1, hx in [(4, 14, 13), (17, 27, 18)]:
        c.hline(dx0, dx1, 24, tile[4])
        c.vline(dx0, 24, 28, tile[3])
        c.hline(dx0, dx1, 28, tile[1])
        c.vline(hx, 25, 27, wh[5])
    c.set(8, 26, org[5])
    c.set(7, 26, org[4])
    c.set(9, 26, org[3])
    c.set(8, 25, org[4])
    c.set(8, 27, org[3])
    c.hline(21, 25, 26, kuro[0])
    c.hline(21, 25, 27, kuro[0])

    c.hline(3, 28, 29, kuro[1])
    c.hline(2, 29, 30, kuro[0])

    c.save("sf-fume-hood")


# ---------------------------------------------------------------------------
# 6. sf-galley-counter (48x16) — 조리 카운터(솔결 스테인리스 상판 + 가열판 둘 + 냄비 + 아래 수납)
# ---------------------------------------------------------------------------
def build_sf_galley_counter() -> None:
    c = Canvas(48, 16)
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    tile = P["tile"]
    teal = P["teal"]
    org = P["orange"]
    asph = P["asphalt"]

    # Grounded contact shadow
    c.hline(2, 46, 15, asph[0])

    # Continuous raised stainless backsplash rail along full rear edge (y=1..2, x=2..45)
    c.hline(2, 45, 1, kuro[0])
    c.hline(2, 45, 2, wh[5])

    # 1) 솔결 스테인리스 상판 (Brushed stainless 3/4 countertop: y=3..8 -> 6px deep + 1px backsplash!)
    for y in range(3, 8):
        base = cw[4] if y <= 5 else steel[5]
        c.hline(2, 45, y, base)
        for sx in range(4 + (y * 7) % 5, 43, 9):
            c.hline(sx, min(44, sx + 3), y, wh[5] if y % 2 == 1 else steel[4])
    c.hline(2, 45, 8, wh[6])  # 1px crisp front stainless bevel
    c.vline(1, 2, 14, kuro[0])
    c.vline(46, 2, 14, kuro[0])

    # 2) 가열판 둘 (Two flush ceramic induction heating plates on top plane)
    # Burner 1 (left, x=5..15, y=4..7) — glowing orange induction ring under stockpot
    c.fill(5, 5, 15, 7, kuro[1])
    c.hline(6, 14, 7, org[4])
    c.set(5, 6, org[5])
    c.set(15, 6, org[3])

    # Burner 2 (center, x=19..29, y=3..7) — exposed dark ceramic induction hob + glowing ring
    c.fill(19, 3, 29, 7, kuro[1])
    c.hline(19, 29, 3, steel[2])
    # Crisp elliptical glowing orange heating coil
    c.hline(22, 26, 4, org[4])
    c.hline(22, 26, 6, org[5])
    c.set(21, 5, org[5])
    c.set(27, 5, org[4])
    c.hline(23, 25, 5, kuro[1])
    c.set(24, 5, org[5])

    # Right prep sink basin + curved gooseneck faucet (x=33..43, y=0..7)
    c.fill(33, 4, 43, 7, steel[2])
    c.hline(33, 43, 4, kuro[1])
    c.fill(34, 5, 42, 6, steel[3])
    c.set(38, 6, kuro[0])
    c.vline(42, 1, 4, steel[5])
    c.vline(43, 1, 4, kuro[0])
    c.hline(40, 42, 0, kuro[0])
    c.hline(40, 42, 1, wh[6])
    c.set(40, 2, teal[5])

    # 3) 냄비 (Stainless stockpot on left burner, x=4..16, y=0..6 — breaks top silhouette!)
    for y in range(2, 7):
        c.set(5, y, kuro[0])
        c.set(6, y, steel[5])
        c.set(7, y, wh[6])
        c.set(8, y, cw[4])
        c.set(9, y, steel[4])
        c.set(10, y, steel[4])
        c.set(11, y, steel[3])
        c.set(12, y, steel[2])
        c.set(13, y, steel[3])
        c.set(14, y, kuro[0])
    c.hline(6, 13, 6, kuro[0])
    # Side loop handles
    c.vline(4, 3, 4, kuro[0])
    c.set(5, 3, steel[5])
    c.vline(15, 3, 4, kuro[0])
    c.set(14, 3, steel[3])
    # Elliptical 3/4 pot lid + orange lid knob
    c.hline(6, 13, 0, kuro[0])
    c.hline(6, 13, 1, wh[6])
    c.hline(7, 12, 2, steel[4])
    c.hline(9, 10, 0, org[5])
    c.set(9, 1, org[3])

    # 4) 아래 수납 (Under-counter storage cabinets & drawers, y=9..14)
    c.hline(2, 45, 9, kuro[0])
    c.fill(2, 10, 45, 13, tile[2])
    c.vline(17, 10, 13, kuro[0])
    c.vline(31, 10, 13, kuro[0])

    for bx0, bx1 in [(3, 16), (32, 44)]:
        c.hline(bx0, bx1, 10, tile[4])
        c.hline(bx0 + 3, bx1 - 3, 11, wh[5])
        c.hline(bx0, bx1, 13, tile[1])

    c.hline(18, 30, 10, steel[3])
    c.set(20, 10, org[4])
    c.set(22, 10, org[5])
    c.set(26, 10, teal[5])
    c.set(28, 10, teal[4])
    c.hline(18, 30, 11, kuro[1])
    c.hline(21, 27, 12, steel[5])

    c.hline(2, 45, 14, kuro[0])

    c.save("sf-galley-counter")


# ---------------------------------------------------------------------------
# 7. sf-galley-fridge (16x32) — 식당 냉장고(윗면 + 위·아래 두 문 + 세로 손잡이 + 온도 램프)
# ---------------------------------------------------------------------------
def build_sf_galley_fridge() -> None:
    c = Canvas(16, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    teal = P["teal"]
    grn = P["green"]
    org = P["orange"]
    asph = P["asphalt"]

    # Grounded shadow
    c.hline(2, 14, 31, asph[0])
    c.vline(14, 5, 30, asph[0])

    # 1) 윗면 (3/4 top surface y=2..8 -> 7px deep, with raised compressor shroud!)
    c.hline(2, 13, 2, kuro[0])
    for y in range(3, 8):
        c.hline(2, 13, y, wh[5] if y <= 5 else cw[4])
        c.set(2, y, wh[6])
        c.set(13, y, cw[2])
    c.hline(2, 13, 8, wh[6])

    # Raised top compressor shroud (x=3..11, y=1..5)
    c.hline(4, 10, 0, kuro[0])
    c.hline(3, 11, 1, steel[5])
    c.set(3, 1, kuro[0])
    c.set(11, 1, kuro[0])
    c.fill(3, 2, 10, 4, steel[3])
    c.vline(11, 2, 4, kuro[1])
    c.set(3, 2, wh[5])
    c.hline(5, 9, 2, kuro[1])
    c.hline(5, 9, 4, kuro[1])
    c.hline(3, 11, 5, cw[2])

    # Crisp dark vertical side outlines
    c.vline(1, 3, 29, kuro[0])
    c.vline(14, 3, 29, kuro[0])

    # Overhang trim under roof
    c.hline(2, 13, 9, kuro[1])

    # 2) 위·아래 두 문 (Upper freezer door y=10..17, Gasket split y=18, Lower chiller door y=19..27)
    for y in range(10, 18):
        c.hline(2, 13, y, cw[4] if y < 16 else cw[3])
        c.set(2, y, wh[6])
        c.set(13, y, cw[2])
    c.hline(2, 13, 10, wh[5])
    c.hline(2, 13, 17, cw[1])

    # 온도 램프 (Digital temperature display + status LEDs)
    c.fill(4, 12, 9, 14, kuro[0])
    c.set(5, 13, teal[5])
    c.set(6, 13, teal[4])
    c.set(8, 13, grn[4])

    # 세로 손잡이 (Upper vertical grab handle)
    c.vline(11, 11, 16, kuro[1])
    c.vline(12, 11, 16, wh[6])
    c.set(12, 16, steel[4])

    # Deep horizontal door gasket split
    c.hline(2, 13, 18, kuro[0])

    # Lower Door
    for y in range(19, 28):
        c.hline(2, 13, y, cw[4] if y < 25 else cw[3])
        c.set(2, y, wh[6])
        c.set(13, y, cw[2])
    c.hline(2, 13, 19, wh[5])
    c.hline(2, 13, 27, cw[1])

    c.hline(4, 7, 21, steel[4])
    c.set(4, 21, org[4])

    # 세로 손잡이 (Lower vertical grab handle)
    c.vline(11, 20, 26, kuro[1])
    c.vline(12, 20, 26, wh[6])
    c.set(12, 26, steel[4])

    # Lower compressor intake grille + leveling feet
    c.hline(2, 13, 28, steel[2])
    c.hline(4, 11, 28, kuro[0])
    c.hline(2, 13, 29, kuro[0])
    c.fill(2, 29, 4, 30, kuro[1])
    c.fill(11, 29, 13, 30, kuro[1])
    c.hline(2, 4, 30, kuro[0])
    c.hline(11, 13, 30, kuro[0])

    c.save("sf-galley-fridge")


# ---------------------------------------------------------------------------
# 8. sf-gas-tank-pair (48x32) — 가스 탱크 한 쌍(흰·시안 원통 둘 + 이음 배관)
# ---------------------------------------------------------------------------
def build_sf_gas_tank_pair() -> None:
    c = Canvas(48, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    teal = P["teal"]
    glass = P["glass"]
    org = P["orange"]
    asph = P["asphalt"]

    # Grounded contact shadow
    c.fill(3, 29, 45, 30, asph[0])
    c.hline(5, 43, 31, asph[0])

    # Shared heavy steel containment cradle at bottom (x=2..45, y=26..29)
    c.fill(2, 26, 45, 28, steel[2])
    c.hline(2, 45, 26, steel[5])
    c.vline(2, 26, 29, kuro[0])
    c.vline(45, 26, 29, kuro[0])
    c.hline(2, 45, 29, kuro[0])
    for fx in [4, 15, 29, 40]:
        c.fill(fx, 28, fx + 3, 30, steel[3])
        c.hline(fx, fx + 3, 30, kuro[0])

    white_ramp = [cw[0], cw[1], cw[2], cw[3], cw[4], wh[6]]
    cyan_ramp = [teal[0], teal[1], teal[2], teal[3], teal[4], teal[5]]
    steel_ramp = [steel[0], steel[1], steel[2], steel[3], steel[4], steel[6]]

    def draw_cryo_cylinder(cx: float) -> None:
        rx = 8.0  # exact x0..x1 width 17px (4..20 and 27..43) — zero protruding dome ears!
        x0 = int(cx - rx)
        x1 = int(cx + rx)

        def shade(x: int, ramp: list[tuple[int, int, int, int]]) -> tuple[int, int, int, int]:
            u = (x - cx) / rx
            if u < -0.78:
                return ramp[2]
            elif u < -0.50:
                return ramp[4]
            elif u < -0.18:
                return ramp[5]
            elif u < 0.20:
                return ramp[4]
            elif u < 0.56:
                return ramp[3]
            elif u < 0.82:
                return ramp[1]
            else:
                return ramp[2]

        # Cylinder body (y=8..26)
        for y in range(8, 27):
            for x in range(x0, x1 + 1):
                if x == x0 or x == x1:
                    c.set(x, y, kuro[0])
                    continue
                u = (x - cx) / rx
                curve = int(round(1.5 * math.sqrt(max(0.0, 1.0 - u * u))))
                yb = y - curve
                if 11 <= yb <= 16:
                    col = shade(x, cyan_ramp)
                    if yb == 11 and -0.5 < u < 0.2:
                        col = glass[6]
                    elif yb == 16:
                        col = teal[1] if u > 0 else teal[2]
                elif yb == 17 or yb == 22:
                    col = shade(x, steel_ramp)
                else:
                    col = shade(x, white_ramp)
                c.set(x, y, col)

        # Curved bottom cylinder rim
        for x in range(x0 + 1, x1):
            u = (x - cx) / rx
            by = 25 + int(round(1.8 * math.sqrt(max(0.0, 1.0 - u * u))))
            c.set(x, by, kuro[0])
            c.set(x, by - 1, shade(x, steel_ramp))

        # 3/4 Elliptical White Dome Cap strictly aligned to x0..x1 (rx_dome=7.9, ry_dome=3.3 -> 7px tall ellipse!)
        for y in range(5, 12):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / 7.9
                dy = (y - 8.2) / 3.3
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    if x == x0 or x == x1 or (dy < 0 and d2 >= 0.78):
                        c.set(x, y, kuro[0])
                    elif dy >= 0 and d2 >= 0.78:
                        c.set(x, y, wh[6] if dx < 0.25 else cw[4])
                    else:
                        light = -0.5 * dx - 0.6 * dy
                        if light > 0.22:
                            c.set(x, y, wh[6])
                        elif light > -0.10:
                            c.set(x, y, cw[5])
                        else:
                            c.set(x, y, cw[3])

        # Vertical cryo telemetry slit on front of each cylinder
        sx = int(cx)
        c.fill(sx - 1, 18, sx + 1, 23, kuro[0])
        c.vline(sx, 19, 22, glass[6])
        c.set(sx, 22, teal[4])

    draw_cryo_cylinder(12.0)  # Left tank (x=4..20)
    draw_cryo_cylinder(35.0)  # Right tank (x=27..43)

    # 이음 배관 (Interconnecting manifold pipes: overhead crossover bridge + mid-level regulator cluster)
    for vx in [12, 35]:
        c.fill(vx - 1, 3, vx + 1, 6, steel[3])
        c.vline(vx - 1, 3, 6, steel[5])
        c.set(vx - 2, 5, kuro[0])
        c.set(vx + 2, 5, kuro[0])
    c.hline(12, 35, 1, kuro[0])
    c.hline(11, 36, 2, wh[6])
    c.hline(11, 36, 3, steel[4])
    c.hline(13, 34, 4, kuro[0])
    c.set(10, 2, kuro[0])
    c.set(10, 3, kuro[0])
    c.set(37, 2, kuro[0])
    c.set(37, 3, kuro[0])

    # Shutoff valve wheel on top pipe
    c.hline(22, 25, 0, org[5])
    c.hline(22, 25, 1, org[3])
    c.set(21, 0, kuro[0])
    c.set(26, 0, kuro[0])

    # Mid-level horizontal structural brace & gas equalizer manifold
    for py in [14, 21]:
        c.hline(19, 28, py - 1, kuro[0])
        c.hline(19, 28, py, steel[5])
        c.hline(19, 28, py + 1, steel[2])
        c.hline(19, 28, py + 2, kuro[0])

    c.fill(21, 12, 26, 19, kuro[0])
    c.fill(22, 13, 25, 18, steel[3])
    c.hline(22, 25, 13, steel[5])
    c.fill(22, 14, 25, 16, wh[6])
    c.set(23, 15, org[4])
    c.set(24, 14, teal[4])
    c.vline(23, 20, 26, steel[4])
    c.vline(24, 20, 26, kuro[0])

    c.save("sf-gas-tank-pair")


# ---------------------------------------------------------------------------
# 9. sf-holo-table (32x32) — 홀로 테이블(낮은 원판 + 위에 떠 있는 시안 행성 홀로)
# ---------------------------------------------------------------------------
def build_sf_holo_table() -> None:
    c = Canvas(32, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    teal = P["teal"]
    glass = P["glass"]
    navy = P["navy"]
    org = P["orange"]
    asph = P["asphalt"]

    # Grounded elliptical contact shadow
    for y in range(28, 32):
        for x in range(3, 29):
            if ((x - 16.0) / 12.5) ** 2 + ((y - 29.5) / 2.3) ** 2 <= 1.0:
                c.set(x, y, asph[0])

    # Pedestal base & stabilizer feet (y=24..30)
    for y in range(24, 30):
        for x in range(6, 26):
            dx = (x - 15.5) / 9.0
            dy = (y - 27.2) / 2.8
            if y < 27 or (dx * dx + dy * dy <= 1.0):
                if abs(x - 15.5) > 8.0:
                    col = kuro[0]
                elif x < 11:
                    col = steel[4]
                elif x < 16:
                    col = steel[3]
                elif x < 21:
                    col = steel[2]
                else:
                    col = steel[1]
                c.set(x, y, col)
    for x in range(7, 25):
        u = (x - 15.5) / 8.8
        by = 27 + int(round(2.3 * math.sqrt(max(0.0, 1.0 - u * u))))
        c.set(x, by, kuro[0])

    c.fill(13, 26, 18, 28, kuro[0])
    c.hline(14, 17, 27, teal[5])

    # Left & right stabilizer foot pods
    c.fill(4, 27, 7, 28, steel[3])
    c.hline(4, 7, 27, steel[5])
    c.hline(4, 7, 29, kuro[0])
    c.set(3, 27, kuro[0])
    c.set(3, 28, kuro[0])
    c.fill(24, 27, 27, 28, steel[2])
    c.hline(24, 27, 27, steel[4])
    c.hline(24, 27, 29, kuro[0])
    c.set(28, 27, kuro[0])
    c.set(28, 28, kuro[0])

    # 낮은 원판 (Smooth cylindrical 3/4 table disc: top ellipse at tcy=20.2, bottom skirt at tcy=22.4, rx=13.2, ry=4.4)
    tcx, tcy_top, tcy_bot, trx, try_ = 15.5, 20.2, 22.4, 13.2, 4.4

    # Unified cylindrical disc skirt (smooth vertical side tangents at x=2..29!)
    for y in range(16, 28):
        for x in range(2, 30):
            dx = (x - tcx) / trx
            if abs(dx) > 1.0:
                continue
            if y < tcy_top:
                d = math.hypot(dx, (y - tcy_top) / try_)
            elif y > tcy_bot:
                d = math.hypot(dx, (y - tcy_bot) / try_)
            else:
                d = abs(dx)

            if d <= 1.0:
                if d >= 0.90:
                    c.set(x, y, kuro[0])
                else:
                    c.set(x, y, steel[4] if dx < -0.25 else (steel[2] if dx < 0.35 else kuro[2]))

    # 3/4 Elliptical table top surface + recessed glowing emitter lens
    for y in range(15, 26):
        for x in range(2, 30):
            dx = (x - tcx) / trx
            dy = (y - tcy_top) / try_
            d = math.hypot(dx, dy)
            if d <= 1.0:
                if d >= 0.90:
                    c.set(x, y, kuro[0] if dy < 0 else (wh[6] if dx < 0.15 else cw[4]))
                elif d >= 0.58:
                    light = -0.5 * dx - 0.6 * dy
                    c.set(x, y, cw[4] if light > 0.15 else (steel[4] if light > -0.2 else steel[3]))
                elif d >= 0.48:
                    c.set(x, y, kuro[0] if dy < 0 else teal[4])
                else:
                    c.set(x, y, wh[6] if d < 0.20 else (teal[5] if d < 0.34 else glass[3]))

    # Tactical console buttons around table perimeter
    for kx, ky, kc in [(6, 20, org[4]), (7, 21, wh[5]), (24, 20, teal[5]), (23, 21, org[4]), (15, 23, wh[6])]:
        c.set(kx, ky, kc)

    # 위에 떠 있는 시안 행성 홀로 — clearly suspended in mid-air ABOVE the table (planet y=1..12, clean 3px beam gap y=13..16!)
    # Delicate holographic projection light rays bridging lens (y=19) up toward floating globe (y=12)
    for bx, by, bc in [
        (11, 17, glass[4]), (12, 15, teal[3]), (13, 14, glass[4]),
        (15, 16, teal[5]), (16, 14, wh[6]),
        (19, 17, glass[4]), (18, 15, teal[3]), (18, 14, glass[4]),
    ]:
        c.set(bx, by, bc)

    # Back arc of tilted 3/4 orbital ring (passing behind upper planet hemisphere)
    ocx, ocy = 15.5, 7.0
    for deg in range(185, 358, 4):
        rad = math.radians(deg)
        ux = 11.2 * math.cos(rad)
        uy = 3.0 * math.sin(rad)
        rx_p = int(round(ocx + ux * 0.97 - uy * 0.24))
        ry_p = int(round(ocy + ux * 0.24 + uy * 0.97))
        c.set(rx_p, ry_p, glass[4] if deg % 8 == 0 else teal[2])

    # Floating Cyan Hologram Planet Sphere (center=(15.5, 6.8), radius=5.3 -> y=1..12, crystal clear gap above table y=16!)
    pcx, pcy, pr = 15.5, 6.8, 5.3
    for y in range(1, 13):
        for x in range(9, 23):
            dx = (x - pcx) / pr
            dy = (y - pcy) / pr
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.74:
                    c.set(x, y, teal[5] if (dx + dy) < 0.35 else glass[4])
                else:
                    scan = (y % 2 == 0)
                    continent = (-0.45 < dx < 0.25 and -0.45 < dy < 0.15) or (0.1 < dx < 0.6 and 0.05 < dy < 0.55)
                    if dx < -0.25 and dy < -0.25:
                        col = wh[6] if scan else teal[5]
                    elif continent:
                        col = teal[5] if scan else teal[4]
                    else:
                        col = glass[4] if scan else navy[2]
                    if y == 7 and x % 2 == 1:
                        col = wh[6]
                    c.set(x, y, col)

    # Front arc of tilted 3/4 orbital ring (passing IN FRONT of the planet!)
    for deg in range(2, 182, 3):
        rad = math.radians(deg)
        ux = 11.2 * math.cos(rad)
        uy = 3.0 * math.sin(rad)
        rx_p = int(round(ocx + ux * 0.97 - uy * 0.24))
        ry_p = int(round(ocy + ux * 0.24 + uy * 0.97))
        c.set(rx_p, ry_p, wh[6] if 55 <= deg <= 105 else teal[5])

    # Orbiting target moon blip on right side of orbit + telemetry pip on left
    c.fill(26, 8, 27, 9, org[4])
    c.set(26, 8, org[5])
    c.set(5, 4, teal[4])
    c.set(6, 4, wh[6])

    c.save("sf-holo-table")


# ---------------------------------------------------------------------------
# 10. sf-hydroponic-rack (32x32) — 수경 재배 선반(보라 재배등 두 단 + 잎 덩이 + 물 트레이)
# ---------------------------------------------------------------------------
def build_sf_hydroponic_rack() -> None:
    c = Canvas(32, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    teal = P["teal"]
    glass = P["glass"]
    pink = P["pink"]
    navy = P["navy"]
    brick = P["brick"]
    fol = P["foliage"]
    grn = P["green"]
    org = P["orange"]
    asph = P["asphalt"]

    # Grounded contact shadow
    c.fill(2, 30, 30, 31, asph[0])

    # Asymmetric right-side nutrient circulation tube & dosing cap (x=28..30, y=5..28)
    c.hline(28, 30, 5, kuro[0])
    c.hline(28, 30, 6, steel[5])
    for y in range(7, 27):
        c.set(28, y, glass[2])
        c.set(29, y, teal[4] if y > 10 else glass[5])
        c.set(30, y, kuro[0])
    c.hline(28, 30, 16, steel[4])
    c.hline(28, 30, 27, steel[3])
    c.hline(28, 30, 28, kuro[0])

    # 3/4 Top canopy housing (y=1..6 -> 6px deep 3/4 top plane, x=2..27)
    c.hline(3, 26, 1, kuro[0])
    c.set(2, 2, kuro[0])
    c.set(27, 2, kuro[0])
    for y in range(2, 6):
        x0, x1 = (3, 26) if y == 2 else (2, 27)
        c.hline(x0, x1, y, wh[5] if y <= 3 else cw[4])
        c.set(x0, y, wh[6])
        c.set(x1, y, cw[2])
    c.hline(2, 27, 6, wh[6])
    c.fill(5, 3, 9, 4, steel[3])
    c.hline(6, 8, 3, teal[4])
    c.hline(17, 24, 3, steel[2])
    c.hline(17, 24, 4, cw[3])

    # Left & Right structural vertical alloy uprights
    c.vline(1, 3, 29, kuro[0])
    c.vline(27, 3, 29, kuro[0])
    for y in range(7, 29):
        c.set(2, y, cw[4])
        c.set(3, y, steel[2])
        c.set(26, y, steel[3])

    # Deep violet-dark chamber interior behind plants
    c.fill(4, 7, 25, 25, navy[0])

    def draw_grow_tier(y_led: int, y_leaf_base: int, y_tray: int, tier_idx: int) -> None:
        # 1) 보라 재배등 (Rich purple-violet LED grow-light bar + violet-magenta glow!)
        c.hline(4, 25, y_led, navy[4])
        for lx in range(4, 26):
            if lx % 3 == 1:
                c.set(lx, y_led, pink[4])       # magenta-purple LED emitter
            elif lx % 3 == 2:
                c.set(lx, y_led, navy[5])       # bright violet LED emitter
        # Soft violet light wash row immediately below LED bar
        for lx in range(4, 26):
            c.set(lx, y_led + 1, navy[2] if lx % 2 == 0 else brick[1])

        # 2) 잎 덩이 (Varied, lush overlapping leafy clusters with distinct leaf lobes!)
        if tier_idx == 0:
            # Upper tier: 5 varied bush clusters (cx, rx, ry)
            specs = [(6.0, 2.5, 2.8), (10.5, 2.2, 2.3), (15.0, 2.8, 3.1), (19.8, 2.2, 2.5), (23.8, 2.4, 2.7)]
        else:
            # Lower tier: staggered organic rhythm
            specs = [(5.8, 2.4, 2.6), (10.8, 2.9, 3.1), (16.0, 2.3, 2.4), (20.5, 2.7, 2.9), (24.2, 2.1, 2.4)]

        for idx, (cx_p, rad_x, rad_y) in enumerate(specs):
            cy_p = y_leaf_base - 1.3
            for yy in range(y_leaf_base - 4, y_leaf_base + 1):
                for xx in range(3, 27):
                    dx = (xx - cx_p) / rad_x
                    dy = (yy - cy_p) / rad_y
                    # Organic multi-lobed leaf contour
                    lobe = 0.14 * math.sin((xx * 1.9) + idx)
                    if dx * dx + dy * dy <= 1.0 + lobe:
                        if dy < -0.58:
                            # Upper leaves catch violet grow-light tint + bright green tips
                            col = pink[3] if (xx + idx) % 3 == 0 else grn[5]
                        elif dx + dy < -0.20:
                            col = grn[4]
                        elif dx + dy < 0.25:
                            col = fol[5]
                        elif dx + dy < 0.62:
                            col = fol[3]
                        else:
                            col = fol[1]
                        c.set(xx, yy, col)
            # Crisp dark leaf-pocket separation between neighboring bushes + bright leaf vein
            c.set(int(cx_p) - 1, y_leaf_base - 2, grn[5])
            if idx < len(specs) - 1:
                mid_x = int(round((cx_p + specs[idx + 1][0]) * 0.5))
                c.set(mid_x, y_leaf_base - 1, fol[1])
                c.set(mid_x, y_leaf_base, fol[0])

        # Organic leaf peeking 1px over upright frame
        peek_x = 2 if tier_idx == 0 else 26
        c.set(peek_x, y_leaf_base - 2, grn[4])
        c.set(peek_x, y_leaf_base - 1, fol[4])

        # 3) 물 트레이 (3/4 water nutrient trough with visible cyan water surface!)
        c.hline(3, 26, y_tray, teal[4])
        for wx in range(5, 25, 4):
            c.set(wx, y_tray, glass[6])
        c.hline(2, 26, y_tray + 1, wh[6])
        c.hline(2, 26, y_tray + 2, cw[3])
        if tier_idx == 0:
            c.hline(4, 25, y_tray + 3, kuro[0])  # dark underside shadow before Tier 2 LED bar

    # Tier 1 (Upper): LED at y=7, leaves y=9..13, water tray y=14..16 (shadow y=17 -> shift Tier 2 LED to y=17!)
    draw_grow_tier(y_led=7, y_leaf_base=13, y_tray=14, tier_idx=0)
    # Tier 2 (Lower): LED at y=17, leaves y=19..23, water tray y=24..26
    draw_grow_tier(y_led=17, y_leaf_base=23, y_tray=24, tier_idx=1)

    # Lower reservoir sump base & status indicators (y=27..30)
    c.fill(2, 27, 26, 29, steel[2])
    c.hline(2, 26, 27, steel[1])
    c.fill(5, 28, 10, 28, teal[4])
    c.set(5, 28, teal[5])
    c.set(13, 28, grn[4])
    c.set(15, 28, org[4])
    c.hline(1, 27, 30, kuro[0])

    c.save("sf-hydroponic-rack")


def main() -> None:
    build_sf_dish_small()
    build_sf_docking_gate()
    build_sf_fire_extinguisher()
    build_sf_fuel_tank()
    build_sf_fume_hood()
    build_sf_galley_counter()
    build_sf_galley_fridge()
    build_sf_gas_tank_pair()
    build_sf_holo_table()
    build_sf_hydroponic_rack()
    print(f"Generated 10 sprites in {OUT_DIR}")


if __name__ == "__main__":
    main()
