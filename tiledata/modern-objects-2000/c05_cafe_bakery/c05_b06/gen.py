#!/usr/bin/env python3
"""Blank-slate 1-Pass Carbon Medium pixel-art generator for c05_b06:
야외 테라스·어닝·입간판·파라솔 10종 (Modern Objects 2,000 - Cafe & Bakery).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    def __init__(self, tw: int, th: int) -> None:
        self.w = tw * 16
        self.h = th * 16
        self.im = Image.new("RGBA", (self.w, self.h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, c)

    def rect(
        self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]
    ) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.set(x, y, c)

    def box(
        self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]
    ) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]
    ) -> None:
        for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
            for x in range(
                int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1
            ):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def shadow_ellipse(
        self, cx: float, cy: float, rx: float, ry: float, core: bool = True
    ) -> None:
        for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
            for x in range(
                int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1
            ):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                d2 = dx * dx + dy * dy
                if d2 <= 1.0 and self.get(x, y)[3] == 0:
                    if core and d2 <= 0.48:
                        self.set(x, y, R["asphalt"][0])
                    else:
                        self.set(x, y, R["asphalt"][1])

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c05-terrace-parasol (3x3 = 48x48, Class C)
#    Striped cream-and-forest-green canvas outdoor café market umbrella
#    over round bistro table with shaded footprint
# ---------------------------------------------------------------------------
def gen_terrace_parasol() -> Path:
    cv = Canvas(3, 3)
    fol = R["foliage"]
    grn = R["green"]
    crm = R["cream"]
    wd = R["wood"]
    dwd = R["darkwood"]
    kur = R["kuro"]
    yel = R["yellow"]
    wht = R["white"]
    ora = R["orange"]
    gls = R["glass"]

    # Broad shaded umbrella footprint on terrace ground (shifted bottom-right from top-left sun)
    cv.shadow_ellipse(24.8, 42.5, 16.5, 3.8, core=True)

    # Heavy cast-iron octagonal/round umbrella base plate
    cv.ellipse_fill(23.5, 43.2, 6.8, 2.2, kur[0])
    cv.ellipse_fill(23.5, 42.8, 6.2, 1.8, kur[2])
    cv.ellipse_fill(23.0, 42.5, 4.4, 1.1, kur[3])
    cv.hline(21, 24, 42, kur[4])

    # Cast-iron table & parasol pedestal column (x=22..25, y=35..42)
    for y in range(35, 43):
        cv.set(22, y, kur[1])
        cv.set(23, y, kur[4])
        cv.set(24, y, kur[2])
        cv.set(25, y, kur[0])
    # Pedestal collar ring
    cv.hline(21, 26, 40, kur[2])
    cv.set(22, 40, kur[4])

    # Round Parisian bistro table beneath the umbrella (x=11..36, y=26..35)
    # 3/4 elliptical tabletop: 9px visible top plane + 1px brass/iron front rim
    tcx, tcy, trx, try_ = 23.5, 30.2, 12.6, 4.3
    # Underside dark iron skirt/rim
    cv.ellipse_fill(tcx, tcy + 1.2, trx, try_, kur[0])
    cv.ellipse_fill(tcx, tcy + 0.6, trx - 0.3, try_ - 0.2, wd[2])
    # Marble/cream tabletop with canopy cast shade across upper-right & lit lower-left rim
    for y in range(25, 36):
        for x in range(10, 38):
            dx = (x - tcx) / (trx - 0.8)
            dy = (y - tcy) / (try_ - 0.6)
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                # Canopy shadow falls diagonally over upper & center-right of table
                shade_metric = (x - 18) * 0.35 + (31 - y) * 1.15
                if d2 > 0.84:
                    # Warm brass/oak table trim
                    c = yel[3] if (x < 24 and y > 30) else yel[2]
                elif shade_metric > 2.8:
                    c = crm[2]
                elif shade_metric > 0.5:
                    c = crm[3]
                elif x < 22:
                    c = crm[5]
                else:
                    c = crm[4]
                cv.set(x, y, c)

    # Center parasol walnut pole piercing tabletop center (x=23..24, y=21..31)
    cv.ellipse_fill(23.5, 30.3, 2.0, 1.0, kur[1])
    for y in range(21, 31):
        cv.set(22, y, dwd[1])
        cv.set(23, y, wd[4])
        cv.set(24, y, dwd[3])
        cv.set(25, y, dwd[0])

    # Bistro table props:
    # Left: white ceramic latte cup on saucer (x=14..18, y=28..31)
    cv.hline(14, 18, 31, wht[3])
    cv.hline(15, 17, 30, wht[6])
    cv.hline(15, 17, 29, wht[5])
    cv.set(16, 29, wd[3])  # latte art center
    cv.set(18, 29, wht[4])  # cup handle

    # Right-front: pastry plate with golden butter croissant (x=27..32, y=30..32)
    cv.hline(27, 31, 32, wht[3])
    cv.hline(28, 30, 31, ora[3])
    cv.set(29, 30, ora[4])
    cv.set(28, 30, ora[5])

    # Back-right: tall iced coffee glass (x=29..31, y=26..29)
    cv.rect(29, 27, 30, 29, wd[2])
    cv.set(29, 27, crm[5])
    cv.set(30, 26, gls[5])
    cv.set(31, 25, grn[4])  # green straw

    # Large 3/4 Market Parasol Canopy (x=2..45, y=3..23)
    # Apex shifted toward upper-back (23.5, 6.2) for authentic 3/4 perspective
    acx, acy = 23.5, 6.2
    ucx, ucy, urx = 23.5, 13.0, 21.6

    # Precompute canopy upper dome & elliptical front rim per column x
    rim_y: dict[int, int] = {}
    top_y: dict[int, int] = {}
    for x in range(2, 46):
        nx = (x - ucx) / urx
        if abs(nx) <= 1.0:
            s = math.sqrt(max(0.0, 1.0 - nx * nx))
            top_y[x] = int(round(13.2 - 9.8 * s))
            rim_y[x] = int(round(13.2 + 5.6 * s))

    # Draw dark inner under-canopy recess behind pole before front valance
    for x, ry in rim_y.items():
        cv.set(x, ry + 1, fol[0])

    # Unified 12-panel radial ray angles anchored directly to the 8 front valance notch points!
    # Every stripe flows unbroken from apex finial all the way into its exact scalloped valance tab.
    front_notches = [2, 9, 15, 21, 27, 33, 39, 45]
    front_ray_angles = [
        math.degrees(math.atan2(rim_y[nx] - acy, nx - acx)) for nx in front_notches
    ]
    # Note: nx=2 has angle near +163 deg, nx=45 has angle near +17 deg (clockwise through +90 front)
    # Sort ascending across [-180, 180]: front_ray_angles goes from ~17 deg (right) up to ~163 deg (left)
    f_sorted = sorted(front_ray_angles)  # 8 angles -> 7 front panels!
    # Add 5 back-arc rays across (-180 .. f_sorted[0]) and (f_sorted[-1] .. 180) -> 12 panels around 360 deg (even count!)
    back_angles = [-162.0, -124.0, -90.0, -56.0, -18.0]
    all_rays = [-180.0] + back_angles + f_sorted + [180.0]
    # Wrap seam at +/-180 belongs to the same left-wing panel (index 0 and index len-2 share parity!)
    # Check count: 5 + 8 = 13 internal boundaries -> 14 intervals where interval 0 and interval 13 wrap around +/-180 as 1 panel (total 13? Wait:
    # We want EVEN total panels around 360 so colors alternate cleanly across +/-180!)
    # With 4 back rays [-148, -108, -72, -32] + 8 front rays = 12 rays -> 12 panels total!
    # Intervals: [-180,-148] (p0) wraps with [f_sorted[-1](~163), 180] (also p0)!
    rays_12 = [-148.0, -108.0, -72.0, -32.0] + f_sorted  # 12 rays -> 12 panels (0..11), 100% alternating!

    def unified_panel(x: int, y: int) -> tuple[int, float]:
        ang = math.degrees(math.atan2(y - acy, x - acx))
        pidx = 11  # wrap-around panel between rays_12[11] (~163) and rays_12[0] (-148)
        for i in range(len(rays_12) - 1):
            if rays_12[i] <= ang < rays_12[i + 1]:
                pidx = i
                break
        # Angular distance to nearest rib ray
        min_d = min(
            min(abs(ang - r), 360.0 - abs(ang - r)) for r in rays_12
        )
        return pidx, min_d

    # f_sorted[0]..f_sorted[7] correspond to pidx 4..10 (7 front panels):
    # Make pidx=4 (rightmost front), 6, 8, 10 (leftmost front) Forest Green -> pidx % 2 == 0 is Forest Green!
    for x, ty in top_y.items():
        ry = rim_y[x]
        for y in range(ty, ry + 1):
            pidx, seam_dist = unified_panel(x, y)
            is_green = (pidx % 2) == 0
            light = (24.0 - x) * 0.045 + (12.5 - y) * 0.085
            is_outer = (
                y == ty
                or x in (2, 45)
                or y < top_y.get(x - 1, 99)
                or y < top_y.get(x + 1, 99)
            )
            r_dist = math.hypot(x - acx, y - acy)
            on_rib = seam_dist < (2.4 if r_dist > 10 else 3.2) and r_dist > 2.5
            if is_outer:
                c = fol[0] if is_green else crm[0]
            elif y == ry:
                c = fol[1] if is_green else crm[2]
            elif on_rib:
                c = fol[1] if is_green else crm[2]
            else:
                if is_green:
                    c = (
                        fol[4]
                        if light > 0.70
                        else (fol[3] if light > 0.12 else (fol[2] if light > -0.42 else fol[1]))
                    )
                else:
                    c = (
                        crm[6]
                        if light > 0.62
                        else (crm[5] if light > 0.05 else (crm[4] if light > -0.48 else crm[3]))
                    )
            cv.set(x, y, c)

    # Front hanging scalloped valance along the 7 front panels (x=3..44)
    # Note: left-to-right on screen corresponds to pidx 10 (green), 9 (cream), 8 (green), 7 (cream), 6 (green), 5 (cream), 4 (green)
    front_stripes = [
        (3, 8, True),
        (9, 14, False),
        (15, 20, True),
        (21, 26, False),
        (27, 32, True),
        (33, 38, False),
        (39, 44, True),
    ]
    for sx0, sx1, is_green in front_stripes:
        for x in range(sx0, sx1 + 1):
            if x not in rim_y:
                continue
            ry = rim_y[x]
            edge_d = min(x - sx0, sx1 - x)
            drop = 4 if edge_d >= 1 else 3
            if x in (3, 44):
                drop = 2
            light_x = (24.0 - x) * 0.04
            for dy in range(1, drop + 1):
                vy = ry + dy
                is_bot = dy == drop
                is_seam = x == sx0 and sx0 > 3
                if is_bot:
                    c = fol[0] if is_green else crm[1]
                elif is_seam:
                    c = fol[1] if is_green else crm[2]
                else:
                    if is_green:
                        c = fol[3] if light_x > 0.1 else (fol[2] if light_x > -0.35 else fol[1])
                    else:
                        c = crm[5] if light_x > 0.1 else (crm[4] if light_x > -0.35 else crm[3])
                cv.set(x, vy, c)
            if cv.get(x, ry + drop + 1) in (wd[4], dwd[3], dwd[1]):
                cv.set(x, ry + drop + 1, dwd[0])

    # Wooden & brass finial cap at apex (x=22..25, y=2..7)
    cv.rect(22, 5, 25, 7, wd[2])
    cv.hline(22, 25, 6, yel[3])
    cv.set(22, 6, yel[4])
    cv.rect(23, 2, 24, 5, wd[4])
    cv.set(23, 2, yel[4])
    cv.set(24, 2, yel[2])
    cv.set(22, 5, dwd[1])
    cv.set(25, 5, dwd[1])

    return cv.save("mo2k-c05-terrace-parasol")


# ---------------------------------------------------------------------------
# 2. mo2k-c05-terrace-set-2p (2x2 = 32x32, Class C)
#    Pastel-sage French metal outdoor café table with two matching slatted
#    folding bistro chairs
# ---------------------------------------------------------------------------
def gen_terrace_set_2p() -> Path:
    cv = Canvas(2, 2)
    mid = R["midori"]
    wht = R["white"]
    crm = R["cream"]
    wd = R["wood"]
    ora = R["orange"]
    red = R["red"]

    # Ground contact shadows under left chair, table, right chair
    cv.shadow_ellipse(5.8, 28.0, 4.2, 1.6, core=False)
    cv.shadow_ellipse(16.0, 28.5, 5.2, 1.8, core=True)
    cv.shadow_ellipse(26.2, 28.0, 4.2, 1.6, core=False)

    # --- Left Pastel-Sage Folding Bistro Chair (facing right, x=1..9, y=7..28) ---
    # Rear legs (recessed higher & darker for 3/4 Form-Class C depth)
    cv.vline(2, 20, 26, mid[1])
    cv.vline(7, 20, 25, mid[2])
    # Front folding X-legs (crisp diagonal struts, lower & brighter)
    for i in range(7):
        cv.set(3 + (i * 5) // 6, 22 + i, mid[4])
        cv.set(8 - (i * 5) // 6, 22 + i, mid[3])
    cv.set(3, 28, mid[1])
    cv.set(8, 28, mid[1])

    # Backrest frame in 3/4 (far post x=1..2, near post x=3..4, 2 curved horizontal sage slats)
    cv.vline(1, 7, 19, mid[1])
    cv.vline(2, 7, 18, mid[4])
    cv.vline(4, 9, 20, mid[2])
    # Top backrest slat (x=1..4, y=8..10)
    cv.rect(1, 8, 4, 10, mid[5])
    cv.hline(1, 3, 8, mid[7])
    cv.set(4, 10, mid[2])
    cv.set(1, 8, mid[1])
    # Lower backrest slat (x=1..4, y=13..15)
    cv.rect(1, 13, 4, 15, mid[5])
    cv.hline(2, 3, 13, mid[6])
    cv.set(4, 15, mid[2])
    cv.set(1, 13, mid[1])

    # 3/4 Slatted Chair Seat (x=2..9, y=18..21: 3px top surface + 1px front lip, 3px lower than tabletop!)
    cv.box(2, 18, 9, 21, mid[1])
    cv.hline(3, 8, 18, mid[7])
    cv.hline(3, 8, 19, mid[5])
    cv.set(5, 19, mid[3])
    cv.set(7, 19, mid[3])
    cv.hline(3, 8, 20, mid[6])
    cv.hline(3, 8, 21, mid[3])

    # --- Right Pastel-Sage Folding Bistro Chair (facing left, x=22..30, y=7..28) ---
    # Rear legs (higher & darker)
    cv.vline(24, 20, 25, mid[2])
    cv.vline(29, 20, 26, mid[1])
    # Front folding X-legs
    for i in range(7):
        cv.set(23 + (i * 5) // 6, 22 + i, mid[4])
        cv.set(28 - (i * 5) // 6, 22 + i, mid[3])
    cv.set(23, 28, mid[1])
    cv.set(28, 28, mid[1])

    # Backrest frame in 3/4 (far post x=27, near post x=30, top-left lighting preserved)
    cv.vline(27, 7, 18, mid[3])
    cv.vline(29, 9, 19, mid[5])
    cv.vline(30, 8, 20, mid[1])
    # Top backrest slat (x=27..30, y=8..10)
    cv.rect(27, 8, 30, 10, mid[5])
    cv.hline(27, 29, 8, mid[6])
    cv.set(27, 8, mid[7])
    cv.set(30, 9, mid[1])
    cv.set(30, 10, mid[1])
    # Lower backrest slat (x=27..30, y=13..15)
    cv.rect(27, 13, 30, 15, mid[4])
    cv.hline(27, 29, 13, mid[6])
    cv.set(30, 14, mid[1])
    cv.set(30, 15, mid[1])

    # 3/4 Slatted Chair Seat (x=22..29, y=18..21)
    cv.box(22, 18, 29, 21, mid[1])
    cv.hline(23, 28, 18, mid[6])
    cv.set(23, 18, mid[7])
    cv.hline(23, 28, 19, mid[5])
    cv.set(24, 19, mid[3])
    cv.set(26, 19, mid[3])
    cv.hline(23, 28, 20, mid[5])
    cv.hline(23, 28, 21, mid[3])

    # --- Center Pastel-Sage French Bistro Table (x=9..22, y=9..29) ---
    # Rear center leg (recessed)
    cv.vline(15, 17, 26, mid[2])
    cv.vline(16, 17, 26, mid[1])
    # Curved French steel front legs + stretcher ring
    for y in range(17, 29):
        lx = 12 if y < 23 else 11
        rx = 19 if y < 23 else 20
        cv.set(lx, y, mid[5])
        cv.set(lx + 1, y, mid[2])
        cv.set(rx, y, mid[4])
        cv.set(rx + 1, y, mid[1])
    cv.hline(12, 19, 23, mid[3])
    cv.hline(13, 18, 22, mid[2])

    # 3/4 Round/Soft-Oval Slatted Metal Tabletop (x=9..22, y=9..16 -> 7px top + 1px front rim)
    cv.ellipse_fill(15.5, 13.3, 6.9, 3.6, mid[1])
    cv.ellipse_fill(15.5, 12.8, 6.6, 3.2, mid[3])
    for y in range(9, 16):
        for x in range(9, 23):
            dx = (x - 15.5) / 6.1
            dy = (y - 12.2) / 2.8
            if dx * dx + dy * dy <= 1.0:
                if y in (11, 13):
                    c = mid[4] if x < 17 else mid[3]
                elif x + y < 25:
                    c = mid[7]
                elif x + y < 29:
                    c = mid[6]
                else:
                    c = mid[5]
                cv.set(x, y, c)

    # Café props on tabletop:
    # Left: white espresso cup on tiny saucer (x=11..13, y=10..12)
    cv.hline(11, 13, 12, wht[4])
    cv.set(11, 11, wht[6])
    cv.set(12, 11, wht[5])
    cv.set(12, 10, wd[2])
    cv.set(11, 10, wht[6])
    # Right: pastry saucer with strawberry croissant/tart (x=16..19, y=11..13)
    cv.hline(16, 19, 13, crm[5])
    cv.set(17, 12, ora[4])
    cv.set(18, 12, ora[3])
    cv.set(17, 11, red[4])

    return cv.save("mo2k-c05-terrace-set-2p")


# ---------------------------------------------------------------------------
# 3. mo2k-c05-aframe-sign-cafe (1x2 = 16x32, Class C)
#    A-frame walnut sidewalk chalkboard sign showing cute hand-drawn
#    steaming coffee cup and 'OPEN' text
# ---------------------------------------------------------------------------
def gen_aframe_sign_cafe() -> Path:
    cv = Canvas(1, 2)
    wd = R["wood"]
    dwd = R["darkwood"]
    fol = R["foliage"]
    kur = R["kuro"]
    crm = R["cream"]
    wht = R["white"]
    yel = R["yellow"]
    pnk = R["pink"]

    # Ground contact shadow
    cv.hline(1, 5, 29, R["asphalt"][1])
    cv.hline(11, 15, 29, R["asphalt"][1])
    cv.hline(3, 14, 27, R["asphalt"][1])

    # Rear A-frame legs peeking behind & shifted 2px higher (y=24..26) for 3/4 depth
    cv.rect(3, 24, 4, 26, dwd[2])
    cv.vline(5, 24, 26, dwd[0])
    cv.rect(11, 24, 12, 26, dwd[2])
    cv.vline(10, 24, 26, dwd[0])

    # Symmetric 3/4 Top Walnut Hinge Cap (x=0..15, y=3..6: 3px 3/4 top wood + brass hinges)
    cv.hline(1, 14, 3, dwd[1])
    cv.hline(1, 14, 4, wd[6])
    cv.hline(0, 15, 5, wd[5])
    cv.hline(0, 15, 6, wd[3])
    cv.set(0, 4, dwd[1])
    cv.set(15, 4, dwd[1])
    # Brass top hinges
    cv.hline(3, 4, 4, yel[4])
    cv.hline(11, 12, 4, yel[4])

    # 2px Left Walnut Stile & Front Leg (x=0..1, y=5..29)
    for y in range(5, 29):
        cv.set(0, y, dwd[1])
        cv.set(1, y, wd[5] if y < 18 else wd[4])
    cv.vline(2, 25, 28, dwd[1])
    cv.hline(0, 1, 29, dwd[0])

    # 2px Right Walnut Stile & Front Leg (x=14..15, y=5..29) + side brass latch
    for y in range(5, 29):
        cv.set(14, y, wd[4] if y < 17 else wd[3])
        cv.set(15, y, dwd[1])
    cv.vline(13, 25, 28, dwd[1])
    cv.hline(14, 15, 29, dwd[0])
    cv.set(15, 20, yel[4])

    # Bottom Walnut Chalk Rail Ledge (x=1..14, y=23..24)
    cv.hline(1, 14, 23, wd[5])
    cv.hline(1, 14, 24, wd[3])
    cv.hline(2, 13, 25, dwd[1])

    # Dark Slate Chalkboard (x=2..13 -> 12px wide, y=7..22 -> 16px tall)
    cv.rect(2, 7, 13, 22, fol[0])
    cv.hline(2, 13, 7, kur[0])

    # Crisp 5px-tall aligned 'OPEN' across x=2..13 (y=7..11: 3 + 1 + 2 + 1 + 2 + 1 + 2 = 12px!)
    # 'O' (x=2..4, y=7..11 -> genuine hollow 3x5 oval!)
    cv.vline(2, 8, 10, yel[5])
    cv.vline(4, 8, 10, yel[4])
    cv.set(3, 7, yel[5])
    cv.set(3, 11, yel[5])
    # 'P' (x=6..7, y=7..11)
    cv.vline(6, 7, 11, yel[5])
    cv.set(7, 7, yel[5])
    cv.set(7, 8, yel[5])
    cv.set(7, 9, yel[3])
    # 'E' (x=9..10, y=7..11)
    cv.vline(9, 7, 11, yel[5])
    cv.set(10, 7, yel[5])
    cv.set(10, 9, yel[4])
    cv.set(10, 11, yel[5])
    # 'N' (x=12..13, y=7..11 -> crisp diagonal emphasis across 2x5 stems)
    cv.vline(12, 7, 11, yel[4])
    cv.vline(13, 7, 11, yel[4])
    cv.set(12, 7, yel[5])
    cv.set(12, 8, yel[5])
    cv.set(13, 9, yel[5])
    cv.set(13, 10, yel[5])
    cv.set(13, 11, yel[5])
    cv.set(13, 7, yel[2])
    cv.set(12, 11, yel[3])

    # Cute hand-drawn steaming chalk coffee cup on saucer (centered at x=5..10, y=13..21)
    cv.set(6, 13, crm[5])
    cv.set(5, 14, crm[6])
    cv.set(6, 15, crm[4])
    cv.set(9, 13, crm[4])
    cv.set(10, 14, crm[6])
    cv.set(9, 15, crm[5])

    # Chalk coffee cup body (x=5..10, y=16..19) + handle (x=11, y=17..18)
    cv.rect(5, 16, 10, 19, wht[6])
    cv.hline(6, 9, 16, wd[3])
    cv.set(5, 16, crm[5])
    cv.set(10, 16, crm[5])
    cv.set(5, 19, fol[0])
    cv.set(10, 19, fol[0])
    cv.hline(6, 9, 19, crm[5])
    # Pink chalk heart on cup
    cv.set(7, 17, pnk[3])
    cv.set(8, 17, pnk[4])
    cv.set(7, 18, pnk[3])
    # Cup handle & saucer
    cv.set(11, 17, crm[5])
    cv.set(11, 18, crm[4])
    cv.hline(4, 11, 20, crm[6])
    cv.hline(6, 9, 21, crm[4])

    # Colored chalk sticks on walnut ledge
    cv.set(11, 22, pnk[4])
    cv.set(12, 22, yel[4])

    return cv.save("mo2k-c05-aframe-sign-cafe")


# ---------------------------------------------------------------------------
# 4. mo2k-c05-aframe-sign-metal (1x2 = 16x32, Class C)
#    Trendy matte-white bent-steel street café signboard with minimalist
#    dark coffee emblem
# ---------------------------------------------------------------------------
def gen_aframe_sign_metal() -> Path:
    cv = Canvas(1, 2)
    wht = R["white"]
    cw = R["coolwhite"]
    stl = R["steel"]
    kur = R["kuro"]
    dwd = R["darkwood"]

    # Ground contact shadow
    cv.hline(2, 14, 29, R["asphalt"][1])
    cv.hline(4, 14, 28, R["asphalt"][0])
    cv.set(14, 27, R["asphalt"][1])

    # Rear bent-steel support sheet peeking on right & back (x=12..14, y=7..26)
    cv.rect(12, 8, 13, 26, cw[2])
    cv.vline(14, 8, 26, cw[0])
    # Leather/dark-steel side tension strap bridging front & back sheets (y=21)
    cv.hline(11, 14, 21, dwd[3])
    cv.set(12, 21, dwd[5])

    # Top folded 3/4 sheet-steel bridge (x=2..12, y=6..8 -> crisp 3px bent top plane)
    cv.hline(3, 12, 5, cw[0])  # soft steel top back contour
    cv.hline(2, 12, 6, wht[6])  # bright sunlit bent-steel top plane
    cv.hline(2, 12, 7, wht[5])
    cv.set(12, 6, cw[3])
    cv.set(13, 7, cw[0])
    # 1px front bend highlight & crease at y=8
    cv.hline(2, 11, 8, wht[6])

    # Front powder-coated matte-white sheet-steel face (x=2..11, y=9..26)
    for y in range(9, 27):
        cv.set(1, y, cw[0])  # left material-colored steel contour (zero pure black)
        for x in range(2, 12):
            if x == 2:
                c = wht[6]
            elif x + y < 25:
                c = wht[6]
            elif x == 11 or y > 23:
                c = wht[4]
            else:
                c = wht[5]
            cv.set(x, y, c)
        cv.set(12, y, cw[1] if y < 22 else cw[0])

    # Folded forward steel lip/foot at bottom of front sheet (x=1..12, y=27..28)
    cv.hline(2, 11, 26, cw[2])  # bend shadow crease
    cv.hline(1, 11, 27, wht[6])  # forward bent foot top
    cv.set(12, 27, cw[1])
    cv.hline(1, 12, 28, cw[0])  # dark steel rubberized bottom edge

    # Minimalist screen-printed dark charcoal coffee emblem (centered on x=2..11 -> center 6.5)
    # Minimalist geometric steam lines (y=11..13)
    cv.set(6, 11, kur[2])
    cv.set(5, 12, kur[1])
    cv.set(6, 13, kur[2])
    cv.set(8, 12, kur[2])
    cv.set(7, 13, kur[3])

    # Minimalist dark espresso cup silhouette (x=4..8, y=15..18) + geometric ring handle (x=9..10)
    cv.rect(4, 15, 8, 17, kur[0])
    cv.hline(5, 7, 18, kur[0])
    cv.set(4, 18, cw[3])
    cv.set(8, 18, cw[3])
    # Handle loop
    cv.set(9, 15, kur[1])
    cv.set(10, 16, kur[1])
    cv.set(9, 17, kur[2])
    # Crisp minimalist saucer rule (x=4..9, y=20)
    cv.hline(4, 9, 20, kur[0])
    # Minimalist micro-brand bar below emblem (x=5..8, y=23)
    cv.hline(5, 8, 23, kur[2])
    cv.set(6, 23, kur[1])

    return cv.save("mo2k-c05-aframe-sign-metal")


# ---------------------------------------------------------------------------
# 5. mo2k-c05-awning-striped (3x2 = 48x32, Class A)
#    Sloped cream-and-terracotta striped fabric storefront café awning
#    with scalloped valance and eave shadow
# ---------------------------------------------------------------------------
def gen_awning_striped() -> Path:
    cv = Canvas(3, 2)
    brk = R["brick"]
    aka = R["aka"]
    crm = R["cream"]
    stl = R["steel"]
    kur = R["kuro"]
    yel = R["yellow"]
    pvm = R["pavement"]

    # Wall mounting cassette / top aluminum header bar (x=1..46, y=2..4)
    cv.box(1, 2, 46, 4, stl[1])
    cv.hline(2, 45, 2, stl[5])
    cv.hline(2, 45, 3, stl[3])
    # Brass end-cap bolts
    cv.set(2, 3, yel[4])
    cv.set(45, 3, yel[3])

    # Deep wall eave drop shadow & wrought-iron folding lateral arms beneath awning (y=24..30)
    cv.rect(2, 24, 45, 26, pvm[0])
    cv.rect(3, 27, 44, 28, pvm[1])
    # Left wrought-iron folding support bracket (x=4..9, y=24..30)
    cv.rect(4, 25, 5, 30, kur[1])
    cv.vline(4, 25, 29, kur[3])
    cv.set(4, 26, yel[3])
    cv.set(4, 29, yel[2])
    for i in range(5):
        cv.set(5 + i, 28 - (i * 3) // 4, kur[2])
        cv.set(5 + i, 29 - (i * 3) // 4, kur[0])
    # Right wrought-iron folding support bracket (x=38..43, y=24..30)
    cv.rect(42, 25, 43, 30, kur[0])
    cv.vline(42, 25, 29, kur[2])
    cv.set(42, 26, yel[3])
    cv.set(42, 29, yel[2])
    for i in range(5):
        cv.set(42 - i, 28 - (i * 3) // 4, kur[2])
        cv.set(42 - i, 29 - (i * 3) // 4, kur[0])

    # Strict 3/4 Orthographic Sloped Awning Canopy (x=1..46 -> 9 symmetric 5px stripes across x=1..45,
    # Wait: 46px width x=1..46 -> 9 stripes: 5,5,5,5,6,5,5,5,5 = 46px! Symmetric & strictly rectangular!)
    # Top sloped surface: y=5..18 (14px deep 3/4 top plane! Zero 1-point trapezoid!)
    stripe_widths = [5, 5, 5, 5, 6, 5, 5, 5, 5]
    sx = 1
    stripes: list[tuple[int, int, bool]] = []
    for idx, sw in enumerate(stripe_widths):
        stripes.append((sx, sx + sw - 1, idx % 2 == 0))  # True = Terracotta, False = Cream
        sx += sw

    for idx, (x0, x1, is_terra) in enumerate(stripes):
        for y in range(5, 19):
            # Slope illumination: bright sunlit upper-mid slope (y=7..13), slightly tucked at wall (y=5)
            # and curving over front roller bar (y=17..18), plus gentle top-left light bias
            for x in range(x0, x1 + 1):
                is_left_outer = x == 1
                is_right_outer = x == 46
                is_seam = x == x0 and idx > 0
                slope_l = 0.35 if 7 <= y <= 13 else (0.05 if y in (6, 14, 15) else -0.25)
                slope_l += (24.0 - x) * 0.012
                if is_left_outer or is_right_outer:
                    c = brk[1] if is_terra else crm[1]
                elif y == 5:
                    # Tucked under top wall cassette
                    c = brk[2] if is_terra else crm[2]
                elif y == 18:
                    # 1px front roller-bar edge highlight before vertical valance
                    c = aka[6] if is_terra else crm[6]
                elif y == 17:
                    c = aka[4] if is_terra else crm[4]
                elif is_seam:
                    c = brk[2] if is_terra else crm[3]
                else:
                    if is_terra:
                        if slope_l > 0.35:
                            c = aka[5]
                        elif slope_l > 0.0:
                            c = brk[5]
                        else:
                            c = brk[4]
                    else:
                        if slope_l > 0.35:
                            c = crm[6]
                        elif slope_l > 0.0:
                            c = crm[5]
                        else:
                            c = crm[4]
                cv.set(x, y, c)

        # Vertical Scalloped Valance (y=19..24, 6px hanging flap per stripe)
        for x in range(x0, x1 + 1):
            edge_d = min(x - x0, x1 - x)
            # Rounded scallop bottom: full y=24 in center, y=23 one px from notch, y=22 at notch
            vmax = 24 if edge_d >= 2 else (23 if edge_d == 1 else 22)
            is_outer = x in (1, 46)
            for y in range(19, vmax + 1):
                if y == 19:
                    # Eave crease shadow just below front roller bar
                    c = brk[2] if is_terra else crm[2]
                elif y == vmax or is_outer:
                    # Crisp scalloped bottom binding trim
                    c = brk[0] if is_terra else crm[1]
                elif y == vmax - 1:
                    # Subtle cream/terracotta trim stitch 1px above scallop edge
                    c = crm[5] if is_terra else crm[6]
                elif x == x0 and idx > 0:
                    c = brk[1] if is_terra else crm[2]
                else:
                    c = brk[4] if is_terra else crm[4]
                cv.set(x, y, c)

    return cv.save("mo2k-c05-awning-striped")


# ---------------------------------------------------------------------------
# 6. mo2k-c05-takeout-window (2x2 = 32x32, Class B)
#    Warm wooden café walk-up takeaway window shelf with tiny potted herbs,
#    bell, and iced coffee
# ---------------------------------------------------------------------------
def gen_takeout_window() -> Path:
    cv = Canvas(2, 2)
    ced = R["cedar"]
    wd = R["wood"]
    dwd = R["darkwood"]
    gls = R["glass"]
    fol = R["foliage"]
    grn = R["green"]
    brk = R["brick"]
    yel = R["yellow"]
    ora = R["orange"]
    crm = R["cream"]
    wht = R["white"]
    kur = R["kuro"]
    stl = R["steel"]
    red = R["red"]
    pvm = R["pavement"]

    # Wall shadow beneath walk-up counter shelf & brackets (y=26..30)
    cv.rect(3, 27, 29, 29, pvm[0])
    cv.hline(4, 28, 30, pvm[1])

    # Upper Wooden Window Casing & Slim Lintel (Class B slim architectural window + deep 3/4 counter shelf)
    # Top wooden lintel (x=1..30, y=2..5: 2px top ledge + 1px front trim + 1px eave shadow)
    cv.hline(2, 29, 1, wd[1])
    cv.hline(1, 30, 2, ced[6])
    cv.hline(1, 30, 3, ced[5])
    cv.set(1, 2, wd[1])
    cv.set(30, 2, wd[1])
    cv.hline(1, 30, 4, ced[3])
    cv.hline(2, 29, 5, wd[1])

    # Outer timber jambs (x=2..4 left, x=27..29 right, y=5..20)
    for y in range(5, 21):
        cv.set(2, y, wd[1])
        cv.set(3, y, ced[5])
        cv.set(4, y, ced[3])
        cv.set(27, y, ced[4])
        cv.set(28, y, ced[3])
        cv.set(29, y, wd[0])

    # --- Left Half (x=5..15, y=6..19): Closed Sliding Glass Sash ---
    cv.box(5, 6, 15, 19, ced[3])
    cv.vline(15, 6, 19, wd[1])  # sliding overlap shadow
    # Glass pane (x=6..14, y=7..18)
    for y in range(7, 19):
        for x in range(6, 15):
            diag = x + y
            if diag in (16, 17):
                c = gls[5]
            elif diag == 20:
                c = gls[4]
            elif y < 11:
                c = gls[2]
            else:
                c = gls[3]
            cv.set(x, y, c)
    # Wooden mid muntin bar & brass slide handle
    cv.hline(6, 14, 12, ced[3])
    cv.vline(14, 11, 14, yel[3])
    # Cute hanging 'TO-GO' cream card inside left glass (x=8..12, y=14..17)
    cv.set(10, 13, crm[4])
    cv.rect(8, 14, 12, 17, crm[6])
    cv.hline(9, 11, 15, brk[4])
    cv.hline(9, 11, 16, wd[3])

    # --- Right Half (x=16..26, y=6..19): Open Walk-Up Cafe Interior ---
    cv.rect(16, 6, 26, 19, dwd[1])
    cv.hline(16, 26, 6, dwd[0])
    # Warm glowing pendant lamp hanging inside café (x=20..22, y=7..10)
    cv.vline(21, 6, 7, kur[2])
    cv.hline(20, 22, 8, ora[3])
    cv.hline(19, 23, 9, yel[5])
    cv.hline(20, 22, 10, ora[4])
    # Warm interior espresso shelf & stacked cups silhouette in background (y=13..18)
    cv.hline(17, 26, 15, wd[3])
    cv.rect(17, 16, 26, 19, dwd[2])
    # Stacked white mugs on back bar
    cv.rect(18, 13, 19, 14, crm[5])
    cv.rect(23, 12, 25, 14, stl[3])  # espresso machine edge
    cv.set(24, 13, red[4])

    # --- Protruding 3/4 Walk-Up Wooden Pickup Counter Shelf (x=1..30, y=20..27) ---
    # 6px deep horizontal oak top plane (y=20..25) + 1px bullnose (y=25) + 2px front fascia (y=26..27)
    cv.hline(1, 30, 19, wd[1])  # back counter seam
    for y in range(20, 25):
        for x in range(1, 31):
            if x in (1, 30):
                c = wd[1]
            elif y == 22:
                # Plank join line
                c = ced[4]
            elif x + y < 38:
                c = ced[6]
            else:
                c = ced[5]
            cv.set(x, y, c)
    # 1px crisp sunlit front bullnose edge + 2px front apron + bottom contour
    cv.hline(2, 29, 25, ced[6])
    cv.set(1, 25, wd[1])
    cv.set(30, 25, wd[1])
    cv.hline(2, 29, 26, ced[3])
    cv.set(1, 26, wd[0])
    cv.set(30, 26, wd[0])
    cv.hline(1, 30, 27, wd[1])

    # Carved wooden corbel support brackets under shelf (x=4..6 and x=25..27, y=28..30)
    for bx in (4, 25):
        cv.rect(bx, 28, bx + 2, 29, wd[3])
        cv.set(bx, 28, ced[4])
        cv.set(bx + 2, 29, wd[1])
        cv.hline(bx, bx + 1, 30, wd[0])

    # --- Props Resting on the 6px 3/4 Pickup Shelf ---
    # 1. Left (x=3..8, y=15..23): Tiny terracotta pot with lush fresh herbs
    # Contact shadow on shelf
    cv.hline(5, 9, 23, ced[3])
    # Terracotta pot (x=4..7, y=20..23)
    cv.hline(4, 7, 20, brk[5])
    cv.set(4, 20, brk[6])
    cv.rect(4, 21, 7, 22, brk[4])
    cv.vline(7, 21, 22, brk[2])
    cv.hline(5, 6, 23, brk[2])
    # Leafy basil/rosemary herb tufts (x=3..8, y=15..19)
    herb_pts = [
        (5, 15, fol[6]), (6, 15, fol[5]),
        (4, 16, fol[5]), (5, 16, fol[4]), (6, 16, fol[6]), (7, 16, fol[3]),
        (3, 17, fol[5]), (4, 17, fol[3]), (5, 17, fol[5]), (6, 17, fol[4]), (7, 17, fol[5]), (8, 17, fol[2]),
        (4, 18, fol[2]), (5, 18, fol[4]), (6, 18, fol[2]), (7, 18, fol[3]),
        (4, 19, fol[1]), (5, 19, fol[3]), (6, 19, fol[2]), (7, 19, fol[1]),
    ]
    for hx, hy, hc in herb_pts:
        cv.set(hx, hy, hc)

    # 2. Center (x=12..15, y=20..23): Golden brass service call bell
    cv.hline(12, 16, 23, kur[1])  # bell base + shadow
    cv.set(13, 23, kur[3])
    cv.hline(12, 15, 22, yel[3])
    cv.hline(13, 14, 21, yel[5])
    cv.set(14, 21, yel[4])
    cv.set(13, 20, yel[4])  # top ringer button

    # 3. Right (x=19..23, y=16..23): Layered takeaway iced latte cup + green straw + napkin holder
    cv.hline(20, 24, 23, ced[3])  # cup shadow on oak shelf
    # Iced latte cup (x=19..22, y=17..23)
    cv.hline(19, 22, 17, wht[6])  # dome lid top
    cv.hline(19, 22, 18, gls[6])  # clear dome rim
    cv.hline(19, 22, 19, wd[3])   # rich espresso top layer
    cv.set(19, 19, wd[5])
    cv.hline(19, 22, 20, crm[4])  # swirling milk transition
    cv.hline(19, 22, 21, crm[6])  # cold milk layer
    cv.set(22, 21, crm[4])
    cv.hline(20, 21, 22, crm[5])
    # Green straw poking out top-right
    cv.set(21, 16, grn[4])
    cv.set(22, 15, grn[5])

    # Small wooden napkin box beside pickup cup (x=25..28, y=19..23)
    cv.rect(25, 19, 27, 20, wht[6])  # white napkins peeking up
    cv.set(27, 20, wht[4])
    cv.rect(25, 21, 28, 23, wd[4])
    cv.vline(28, 21, 23, wd[2])
    cv.set(25, 21, wd[5])

    return cv.save("mo2k-c05-takeout-window")


# ---------------------------------------------------------------------------
# 7. mo2k-c05-patio-heater (1x3 = 16x48, Class C)
#    Tall stainless mushroom-dome outdoor café patio heater with glowing
#    amber heating mesh
# ---------------------------------------------------------------------------
def gen_patio_heater() -> Path:
    cv = Canvas(1, 3)
    stl = R["steel"]
    wht = R["white"]
    kur = R["kuro"]
    ora = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    rft = R["rooftile"]

    # Ground contact shadow around weighted circular base (shifted bottom-right)
    cv.shadow_ellipse(8.6, 44.2, 6.2, 2.3, core=True)

    # Weighted circular stainless base flange (x=2..13, y=41..45 -> 5px elliptical cap)
    cv.ellipse_fill(7.5, 43.2, 5.6, 2.0, stl[0])
    cv.ellipse_fill(7.5, 42.7, 5.2, 1.7, stl[3])
    cv.ellipse_fill(6.8, 42.4, 3.8, 1.1, stl[5])
    # Small black transport caster wheels on right edge (x=13, y=42..43)
    cv.rect(12, 43, 13, 44, kur[1])
    cv.set(13, 43, kur[3])

    # Cylindrical Propane Tank Housing (x=4..11, y=30..42)
    # Must have >=4px elliptical 3/4 top shoulder cap per view34-guide.png column rule!
    for y in range(32, 43):
        cv.set(4, y, stl[0])
        cv.set(5, y, stl[4])
        cv.set(6, y, stl[6])  # brushed cylindrical specular vertical highlight
        cv.set(7, y, stl[5])
        cv.set(8, y, stl[4])
        cv.set(9, y, stl[3])
        cv.set(10, y, stl[2])
        cv.set(11, y, stl[0])
    # Elliptical bottom seam of cylinder on base (y=42)
    cv.hline(5, 10, 42, stl[1])
    cv.hline(6, 9, 43, stl[1])
    # Door latch seam & subtle horizontal rib on tank housing
    cv.hline(5, 10, 37, stl[2])
    cv.set(6, 37, stl[4])
    cv.set(9, 35, kur[1])  # access latch

    # 4px Elliptical 3/4 Top Shoulder Cap of Tank Cylinder (x=4..11, y=29..32)
    cv.hline(5, 10, 29, stl[1])
    cv.hline(5, 10, 30, stl[5])
    cv.hline(4, 11, 31, stl[5])
    cv.set(4, 31, stl[1])
    cv.set(11, 31, stl[1])
    cv.set(5, 30, stl[6])
    cv.set(6, 30, wht[6])
    cv.set(6, 31, wht[6])
    cv.set(10, 31, stl[3])
    cv.hline(5, 10, 32, stl[3])  # elliptical front rim transition
    cv.set(6, 32, stl[5])

    # Slender Brushed-Stainless Center Pole (x=6..9, y=19..30)
    cv.ellipse_fill(7.5, 30.2, 2.2, 0.9, stl[2])
    for y in range(19, 31):
        cv.set(6, y, stl[1])
        cv.set(7, y, stl[6])
        cv.set(8, y, stl[4])
        cv.set(9, y, stl[0])

    # Burner Control Collar beneath emitter (x=5..10, y=17..19)
    cv.rect(5, 17, 10, 19, stl[3])
    cv.vline(5, 17, 19, stl[1])
    cv.vline(10, 17, 19, stl[0])
    cv.vline(6, 17, 19, stl[5])
    # Black piezo igniter dial + red pilot indicator dot
    cv.set(8, 18, kur[1])
    cv.set(7, 18, red[4])

    # Glowing Amber Emitter Mesh Cage (x=5..10, y=11..16)
    for y in range(11, 17):
        cv.set(5, y, rft[1])  # warm dark heat-tinted mesh contour
        cv.set(10, y, rft[1])
        for x in range(6, 10):
            # Perforated glowing gas burner mesh pattern (white-hot core + amber mesh dots)
            if (x + y) % 2 == 0:
                c = yel[5] if (x in (6, 7) and 12 <= y <= 15) else ora[4]
            else:
                c = ora[5] if x == 7 else ora[3]
            cv.set(x, y, c)
    # Protective steel emitter ring bands
    cv.hline(5, 10, 16, stl[2])
    cv.set(6, 16, ora[4])
    cv.set(7, 16, yel[4])

    # Wide 3/4 Stainless Mushroom Reflector Dome (x=1..14, y=2..11)
    # Underside warm amber reflected glow peeking at y=10..11
    cv.hline(3, 12, 11, rft[2])
    cv.hline(5, 10, 11, ora[4])
    cv.hline(6, 9, 11, yel[4])
    cv.hline(2, 13, 10, ora[3])

    # Conical 3/4 mushroom reflector dome (y=3..10)
    dome_rows = [
        (3, 6, 9),
        (4, 4, 11),
        (5, 3, 12),
        (6, 2, 13),
        (7, 1, 14),
        (8, 1, 14),
        (9, 2, 13),
    ]
    for y, x0, x1 in dome_rows:
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or (y == 3):
                c = stl[1]
            elif y == 9:
                # Front elliptical dome rim highlight & bevel
                c = stl[5] if x < 9 else stl[3]
            else:
                # Conical metallic specular reflection (sunlit left cone facet, shaded right facet)
                norm = (x - 7.5) / max(1.0, (x1 - x0) * 0.5)
                if -0.58 <= norm <= -0.18:
                    c = wht[6] if y <= 7 else stl[6]
                elif -0.82 <= norm < -0.58 or -0.18 < norm <= 0.12:
                    c = stl[5]
                elif norm <= 0.48:
                    c = stl[4]
                elif norm <= 0.78:
                    c = stl[3]
                else:
                    c = stl[2]
            cv.set(x, y, c)
    # Dark outer dome bottom contour on outer wings
    cv.set(1, 9, stl[0])
    cv.set(14, 9, stl[0])
    cv.set(2, 10, stl[0])
    cv.set(13, 10, stl[0])

    # Top center stainless finial cap nut (x=7..8, y=2)
    cv.set(7, 2, stl[5])
    cv.set(8, 2, stl[2])

    return cv.save("mo2k-c05-patio-heater")


# ---------------------------------------------------------------------------
# 8. mo2k-c05-planter-divider (3x2 = 48x32, Class A)
#    Long cedar café patio planter box overflowing with lush rosemary,
#    lavender, and boxwood hedges
# ---------------------------------------------------------------------------
def gen_planter_divider() -> Path:
    cv = Canvas(3, 2)
    ced = R["cedar"]
    wd = R["wood"]
    sol = R["soil"]
    kur = R["kuro"]
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    tel = R["teal"]
    nav = R["navy"]
    pnk = R["pink"]
    blu = R["blue"]

    # Ground contact shadow along planter base (shifted bottom-right)
    cv.rect(3, 29, 46, 30, R["asphalt"][1])
    cv.hline(5, 45, 29, R["asphalt"][0])

    # Recessed dark steel block feet (y=28..29)
    for fx in (4, 22, 40):
        cv.rect(fx, 28, fx + 3, 29, kur[1])
        cv.set(fx, 28, kur[3])
        cv.set(fx + 3, 29, kur[0])

    # --- Class A Long Cedar Planter Trough (x=2..45, y=13..28) ---
    # Strictly vertical left/right walls (x=2, x=45 — ZERO trapezoid / ZERO iso side face!)
    # 3/4 Top Plane of Planter Box (y=13..18 -> 6px deep top trough + soil + front cedar coping!)
    cv.box(2, 13, 45, 18, wd[1])
    cv.hline(3, 44, 13, ced[5])  # back cedar rim
    cv.rect(3, 14, 44, 17, sol[1])  # rich dark potting soil bed inside trough
    for sx in range(4, 44, 3):
        cv.set(sx, 16, sol[0])
        cv.set(sx + 1, 15, sol[2])
    # Thick 2px front cedar top rim coping (y=17..18) + 1px front lip highlight (y=18)
    cv.hline(3, 44, 17, ced[5])
    cv.hline(3, 44, 18, ced[6])
    cv.hline(3, 44, 19, wd[2])  # 1px eave shadow under coping rim

    # Front vertical slatted cedar face (x=2..45, y=20..28 -> 3 horizontal plank courses)
    for y in range(20, 29):
        for x in range(2, 46):
            if x == 2:
                c = wd[1]
            elif x == 45:
                c = wd[0]
            elif y == 28:
                c = wd[1]
            elif y in (22, 25):
                # Plank groove line
                c = ced[2] if x < 34 else ced[1]
            else:
                # Warm cedar wood grain subtle variation
                grain = ((x * 7 + y * 13) % 11)
                if x < 18 and y in (20, 23, 26) and grain > 2:
                    c = ced[5]
                elif x > 36 or grain == 0:
                    c = ced[3]
                else:
                    c = ced[4]
            cv.set(x, y, c)

    # Matte-black corner iron L-brackets with rivets (x=2..4 & x=43..45)
    for bx in (2, 43):
        cv.rect(bx, 18, bx + 2, 28, kur[1])
        cv.vline(bx, 18, 28, kur[2] if bx == 2 else kur[1])
        cv.vline(bx + 2, 18, 28, kur[0])
        for ry in (20, 24, 27):
            cv.set(bx + 1, ry, kur[4])

    # --- Overflowing Botanical Arrangement (Clustered leaf lobes, zero lollipop circles!) ---
    def draw_boxwood_mound(cx: int, cy: int) -> None:
        # Multi-lobed boxwood hedge cluster (width ~11px, height ~11px)
        lobes = [
            (cx - 3, cy + 1, 3.2, 2.8),
            (cx + 3, cy + 1, 3.2, 2.8),
            (cx, cy - 2, 3.8, 3.0),
            (cx - 1, cy + 2, 4.2, 2.6),
        ]
        pts: set[tuple[int, int]] = set()
        for lx, ly, rx, ry in lobes:
            for y in range(int(ly - ry - 1), int(ly + ry + 2)):
                for x in range(int(lx - rx - 1), int(lx + rx + 2)):
                    if ((x - lx) / rx) ** 2 + ((y - ly) / ry) ** 2 <= 1.0:
                        pts.add((x, y))
        for x, y in pts:
            is_edge = any(
                (x + dx, y + dy) not in pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            light = (cx - x) * 0.35 + (cy - y) * 0.55
            tuft = ((x * 5 + y * 3) % 4)
            if is_edge and y >= cy + 2:
                c = fol[0]
            elif is_edge and (x > cx + 2 or y > cy):
                c = fol[1]
            elif light > 1.6:
                c = fol[6] if tuft != 0 else fol[5]
            elif light > 0.5:
                c = fol[5] if tuft > 0 else grn[3]
            elif light > -0.6:
                c = fol[4] if tuft != 1 else fol[3]
            elif light > -1.6:
                c = fol[2]
            else:
                c = fol[1]
            cv.set(x, y, c)

    # Left & Right Boxwood Hedge Mounds (centered at x=8 and x=39, sitting in soil y=12)
    draw_boxwood_mound(8, 12)
    draw_boxwood_mound(39, 12)

    # Trailing ivy tendrils spilling 2-3px over the front cedar rim!
    trailing = [
        (6, 18, fol[4]), (7, 18, fol[3]), (6, 19, fol[5]), (7, 19, fol[2]), (7, 20, fol[3]), (6, 21, fol[1]),
        (37, 18, fol[4]), (38, 18, fol[2]), (38, 19, fol[4]), (39, 19, fol[1]), (38, 20, fol[2]),
    ]
    for tx, ty, tc in trailing:
        cv.set(tx, ty, tc)

    # Center Upright Rosemary Bush & Clustered Needle Sprigs (x=20..28, y=5..16)
    # Clustered leaf cushion base (2-3px organic tufts instead of 1px checkerboard)
    cv.rect(20, 12, 28, 16, fol[2])
    cv.rect(21, 11, 26, 14, mid[3])
    cv.rect(21, 11, 24, 13, mid[4])
    cv.rect(25, 14, 28, 16, fol[1])
    rosemary_sprigs = [
        (21, 7, -1),
        (23, 5, -1),
        (24, 4, 0),
        (26, 5, 1),
        (28, 7, 1),
    ]
    for sx, top_h, lean in rosemary_sprigs:
        for y in range(top_h, 16):
            bx = sx + (lean if y < top_h + 3 else 0)
            c_main = mid[5] if y < top_h + 2 else (mid[4] if sx <= 24 else tel[2])
            cv.set(bx, y, c_main)
            if y in (top_h + 2, top_h + 3, top_h + 5, top_h + 6):
                cv.set(bx - 1, y, mid[5] if sx <= 24 else mid[3])
            if y in (top_h + 3, top_h + 4, top_h + 6, top_h + 7):
                cv.set(bx + 1, y, tel[3] if sx <= 25 else fol[2])
        # Pale-blue rosemary flower dots nestled on sprigs
        if sx in (21, 24, 26):
            cv.set(sx, top_h + 3, blu[5])

    # Fragrant French Lavender Spikes in two clusters (x=13..19 and x=29..35, y=3..16)
    lavender_spikes = [
        (14, 5), (16, 3), (18, 6), (19, 4),
        (30, 4), (32, 3), (33, 6), (35, 5),
    ]
    for lx, top_y in lavender_spikes:
        # Silvery-sage stems & basal leaves (y=top_y+5 .. 16)
        for y in range(top_y + 4, 17):
            cv.set(lx, y, mid[3] if y > 13 else mid[4])
            if y >= 13 and (lx + y) % 2 == 0:
                cv.set(lx - 1, y, mid[2])
                cv.set(lx + 1, y, mid[4])
        # Violet-purple floret spike (4-5px tall segmented buds)
        for dy in range(5):
            fy = top_y + dy
            if dy == 0:
                cv.set(lx, fy, nav[5])
            elif dy % 2 == 1:
                cv.set(lx, fy, pnk[3])
                cv.set(lx - 1, fy, nav[5] if dy == 1 else nav[4])
            else:
                cv.set(lx, fy, nav[4])
                cv.set(lx + 1, fy, pnk[2] if dy == 4 else nav[3])

    return cv.save("mo2k-c05-planter-divider")


# ---------------------------------------------------------------------------
# 9. mo2k-c05-terrace-bench-cf (2x1 = 32x16, Class A)
#    Cozy weathered-oak storefront waiting bench with small canvas cushion
#    and coffee cup
# ---------------------------------------------------------------------------
def gen_terrace_bench_cf() -> Path:
    cv = Canvas(2, 1)
    wd = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    crm = R["cream"]
    brk = R["brick"]
    wht = R["white"]
    kur = R["kuro"]

    # Ground contact shadow (y=14..15)
    cv.hline(3, 29, 14, R["asphalt"][1])
    cv.hline(4, 8, 15, R["asphalt"][0])
    cv.hline(24, 29, 15, R["asphalt"][0])

    # Recessed rear legs & dark oak stretcher bar (y=10..13)
    cv.rect(7, 10, 8, 13, dwd[2])
    cv.rect(23, 10, 24, 13, dwd[1])
    cv.hline(6, 25, 12, dwd[2])
    cv.hline(6, 25, 11, dwd[1])

    # Sturdy front weathered-oak trestle block legs (x=3..6 and x=25..28, y=10..14)
    for lx in (3, 25):
        cv.rect(lx, 10, lx + 3, 14, wd[3])
        cv.vline(lx, 10, 14, dwd[1])
        cv.vline(lx + 1, 10, 13, wd[5] if lx == 3 else wd[4])
        cv.vline(lx + 3, 10, 14, dwd[0])
        cv.hline(lx, lx + 3, 14, dwd[0])

    # --- Class A 3/4 Slatted Weathered-Oak Bench Seat (x=2..29, y=3..10) ---
    # 6px visible horizontal 3/4 seat top (y=3..8) + 1px front bullnose + 2px front skirt (y=9..10)
    cv.hline(2, 29, 2, dwd[1])  # back top contour
    for y in range(3, 9):
        for x in range(2, 30):
            if x == 2:
                c = dwd[1]
            elif x == 29:
                c = dwd[0]
            elif y == 5:
                # Slatted oak gap between back plank & front plank
                c = wd[2]
            elif y == 8:
                # 1px sunlit front bullnose edge
                c = ced[6] if x < 23 else ced[5]
            else:
                # Weathered warm oak grain
                g = (x * 5 + y * 7) % 9
                if x < 18 and y in (3, 6) and g > 1:
                    c = ced[5]
                elif g == 0 or x > 25:
                    c = wd[4]
                else:
                    c = wd[5]
            cv.set(x, y, c)

    # Front apron skirt (y=9..10)
    cv.hline(3, 28, 9, wd[3])
    cv.set(2, 9, dwd[1])
    cv.set(29, 9, dwd[0])
    cv.hline(2, 29, 10, dwd[1])
    # Black iron corner bolt accents
    cv.set(4, 9, kur[2])
    cv.set(27, 9, kur[2])

    # --- Props on the Bench Seat ---
    # 1. Plump cream canvas cushion with terracotta woven stripe (x=6..15, y=1..7)
    # Cast shadow of cushion onto oak bench top
    cv.hline(8, 16, 7, wd[2])
    cv.vline(16, 4, 7, wd[2])
    # Cushion silhouette & piping
    cv.rect(7, 2, 14, 6, crm[5])
    cv.hline(7, 14, 1, crm[2])  # top cushion seam contour
    cv.vline(6, 2, 5, crm[2])
    cv.vline(15, 3, 6, crm[1])
    cv.hline(7, 14, 6, crm[3])  # front cushion plump thickness
    # Sunlit top-left puff
    cv.hline(7, 12, 2, crm[6])
    cv.hline(7, 11, 3, crm[6])
    # Woven terracotta café stripe across cushion center
    cv.vline(10, 2, 6, brk[5])
    cv.vline(11, 2, 6, brk[4])
    cv.set(10, 6, brk[3])
    cv.set(11, 6, brk[2])

    # 2. Takeaway hot coffee cup with kraft sleeve resting beside cushion (x=21..24, y=1..6)
    cv.hline(22, 25, 6, wd[2])  # cup shadow on bench planks
    cv.hline(21, 24, 1, wht[6])  # sipper lid top
    cv.set(21, 0, wht[5])        # tiny sipper lip? Keep inside y=1..6 for crispness:
    cv.set(21, 0, CLEAR)
    cv.hline(21, 24, 2, wht[5])  # lid rim
    cv.set(24, 2, wht[3])
    cv.rect(21, 3, 24, 4, ced[4])  # kraft cardboard sleeve
    cv.vline(21, 3, 4, ced[5])
    cv.vline(24, 3, 4, wd[3])
    cv.hline(22, 23, 5, wht[5])  # lower white paper cup base
    cv.set(23, 5, wht[3])

    return cv.save("mo2k-c05-terrace-bench-cf")


# ---------------------------------------------------------------------------
# 10. mo2k-c05-neon-coffee-sign (2x1 = 32x16, Class B)
#     Slim glowing warm-amber & pink café window neon sign shaped like
#     a steaming coffee cup
# ---------------------------------------------------------------------------
def gen_neon_coffee_sign() -> Path:
    cv = Canvas(2, 1)
    kur = R["kuro"]
    ink = R["ink"]
    stl = R["steel"]
    ora = R["orange"]
    yel = R["yellow"]
    pnk = R["pink"]
    rft = R["rooftile"]

    # Brass window-hanging chain studs at top (x=7, x=24, y=0..1)
    cv.set(7, 0, stl[3])
    cv.set(7, 1, yel[4])
    cv.set(24, 0, stl[3])
    cv.set(24, 1, yel[4])

    # Subtle bottom drop shadow under slim wall/window plaque (y=15)
    cv.hline(4, 29, 15, R["asphalt"][1])

    # Class B Slim Smoked-Acrylic Neon Backing Plaque (x=2..29, y=2..14)
    # 1px slim top bezel highlight (y=2) — NO thick brick roof on a slim wall neon sign!
    cv.rect(2, 2, 29, 14, kur[0])
    cv.hline(3, 28, 2, kur[4])   # 1px slim 3/4 top acrylic bezel
    cv.hline(3, 28, 14, kur[1])  # bottom bezel
    cv.vline(2, 3, 13, kur[3])   # left bezel
    cv.vline(29, 3, 13, kur[1])  # right bezel
    # Rounded plaque corners
    for cx, cy in ((2, 2), (29, 2), (2, 14), (29, 14)):
        cv.set(cx, cy, CLEAR)
    cv.set(3, 3, kur[2])
    cv.set(28, 3, kur[1])

    # Helper to paint soft neon ambient halo onto dark smoked acrylic before drawing bright tubes
    def glow_halo(pts: list[tuple[int, int]], halo1: tuple[int, int, int, int], halo2: tuple[int, int, int, int]) -> None:
        for px, py in pts:
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    gx, gy = px + dx, py + dy
                    if 3 <= gx <= 28 and 3 <= gy <= 13:
                        if abs(dx) + abs(dy) == 1:
                            cv.set(gx, gy, halo1)
                        elif abs(dx) + abs(dy) == 2 and cv.get(gx, gy) == kur[0]:
                            cv.set(gx, gy, halo2)

    # --- Left Icon: Glowing Steaming Coffee Cup (x=4..12, y=3..12) ---
    # 1. Pink Neon Rising Steam Wisps (y=3..6)
    steam_pts = [(6, 4), (5, 5), (6, 6), (9, 3), (8, 4), (9, 5)]
    # 2. Warm-Amber Neon Coffee Cup + Handle + Saucer (y=7..12)
    cup_pts = [
        # Cup rim & sides (x=4..10, y=7..10)
        (4, 7), (5, 7), (6, 7), (7, 7), (8, 7), (9, 7), (10, 7),
        (4, 8), (10, 8),
        (4, 9), (10, 9),
        (5, 10), (6, 10), (7, 10), (8, 10), (9, 10),
        # Handle (x=11..12, y=8..9)
        (11, 8), (12, 8), (11, 9),
        # Saucer neon line (x=4..11, y=12)
        (4, 12), (5, 12), (6, 12), (7, 12), (8, 12), (9, 12), (10, 12),
    ]

    # --- Right Script: Crisp 3x5 Pink Neon 'CAFE' + Warm Amber Underline (x=14..28) ---
    # 3+1+3+1+3+1+3 = 15px (x=14..28), y=5..9 (5px tall), amber underline y=11..12
    cafe_pink_pts: list[tuple[int, int]] = [
        # 'C' (x=14..16, y=5..9)
        (14, 6), (14, 7), (14, 8), (15, 5), (16, 5), (15, 9), (16, 9),
        # 'A' (x=18..20, y=5..9)
        (18, 6), (18, 7), (18, 8), (18, 9), (19, 5), (19, 7), (20, 6), (20, 7), (20, 8), (20, 9),
        # 'F' (x=22..24, y=5..9)
        (22, 5), (22, 6), (22, 7), (22, 8), (22, 9), (23, 5), (24, 5), (23, 7),
        # 'E' (x=26..28, y=5..9)
        (26, 5), (26, 6), (26, 7), (26, 8), (26, 9), (27, 5), (28, 5), (27, 7), (27, 9), (28, 9),
    ]
    underline_pts = [(x, 12) for x in range(15, 28)]

    # Paint ambient neon halos onto smoked acrylic backing first
    glow_halo(cup_pts + underline_pts, ora[1], rft[1])
    glow_halo(steam_pts + cafe_pink_pts, pnk[1], ink[1])
    # Keep inner hollow center of coffee cup dark smoked acrylic so neon tube outline reads crisp!
    cv.hline(6, 8, 8, rft[1])
    cv.set(7, 8, kur[0])
    cv.set(7, 9, rft[1])

    # Paint bright neon glass tubes (hot pastel-white core + saturated tube bends)
    for idx, (sx, sy) in enumerate(steam_pts):
        cv.set(sx, sy, pnk[5] if idx % 2 == 0 else pnk[4])

    for cx, cy in cup_pts:
        if cy == 7 and 5 <= cx <= 9:
            cv.set(cx, cy, yel[5])  # hot bright cup rim
        elif cx in (11, 12):
            cv.set(cx, cy, ora[4])  # handle loop
        elif cy == 12:
            cv.set(cx, cy, ora[5] if 6 <= cx <= 8 else ora[4])  # glowing saucer
        else:
            cv.set(cx, cy, yel[5] if cx == 4 else ora[5])

    for px, py in cafe_pink_pts:
        is_hot = py in (5, 7) or px in (14, 18, 22, 26)
        cv.set(px, py, pnk[5] if is_hot else pnk[4])

    for ux, uy in underline_pts:
        cv.set(ux, uy, yel[5] if 18 <= ux <= 24 else ora[4])

    return cv.save("mo2k-c05-neon-coffee-sign")


# ---------------------------------------------------------------------------
# Render 4x Visual QA Preview Sheet (preview_4x.png)
# ---------------------------------------------------------------------------
def build_preview_4x(paths: list[Path]) -> Path:
    cols = 5
    rows = 2
    cell_w, cell_h = 240, 240
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (28, 31, 40, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, p in enumerate(paths):
        c, r = idx % cols, idx // cols
        x0, y0 = c * cell_w, r * cell_h
        # Checkerboard dark neutral preview stage
        sx0, sy0, sx1, sy1 = x0 + 8, y0 + 26, x0 + cell_w - 8, y0 + cell_h - 8
        draw.rectangle([sx0, sy0, sx1, sy1], fill=(44, 49, 62, 255), outline=(74, 82, 102, 255))
        for cy in range(sy0 + 2, sy1 - 1, 16):
            for cx in range(sx0 + 2, sx1 - 1, 16):
                if ((cx // 16) + (cy // 16)) % 2 == 0:
                    draw.rectangle(
                        [cx, cy, min(cx + 15, sx1 - 2), min(cy + 15, sy1 - 2)],
                        fill=(50, 56, 70, 255),
                    )

        im = Image.open(p).convert("RGBA")
        w, h = im.size
        short_id = p.stem.replace("mo2k-c05-", "")
        draw.text((x0 + 10, y0 + 7), f"{idx + 1}. {short_id} ({w}x{h})", fill=(235, 240, 248, 255))

        # 4x Nearest-Neighbor render centered in stage
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        px = sx0 + ((sx1 - sx0) - im4.width) // 2
        py = sy0 + ((sy1 - sy0) - im4.height) // 2
        sheet.alpha_composite(im4, (px, py))

        # 1x actual-size inset badge in top-right corner of stage
        bx0 = sx1 - w - 10
        by0 = sy0 + 6
        draw.rectangle([bx0 - 3, by0 - 3, bx0 + w + 2, by0 + h + 2], fill=(32, 36, 46, 255), outline=(86, 94, 116, 255))
        sheet.alpha_composite(im, (bx0, by0))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    generators = [
        gen_terrace_parasol,
        gen_terrace_set_2p,
        gen_aframe_sign_cafe,
        gen_aframe_sign_metal,
        gen_awning_striped,
        gen_takeout_window,
        gen_patio_heater,
        gen_planter_divider,
        gen_terrace_bench_cf,
        gen_neon_coffee_sign,
    ]
    paths = [fn() for fn in generators]
    preview = build_preview_4x(paths)
    print(f"Generated {len(paths)} sprites into {PIECES_DIR}")
    print(f"Rendered 4x preview sheet: {preview}")


if __name__ == "__main__":
    main()
