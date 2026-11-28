#!/usr/bin/env python3
"""Agent 1 of 10 — Korean BBQ (고깃집·삼겹살집) & Pocha/Chicken Hof (실내포차·치킨호프)
Pure 1-pass Carbon Medium object-gen-v2 generator for 6 interior sprites.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-wave-all" / "pieces"


def load_ramps(path: Path) -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps(PALETTE_PATH)


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    arr = R[ramp]
    return arr[max(0, min(len(arr) - 1, idx))]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def p(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.p(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.p(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.p(x, y, col)

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]
    ) -> None:
        x_min = int(math.floor(cx - rx - 1))
        x_max = int(math.ceil(cx + rx + 1))
        y_min = int(math.floor(cy - ry - 1))
        y_max = int(math.ceil(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.p(x, y, col)

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# ==============================================================================
# 1. kr-bbq-table-4.png (48x48, 3x3 tiles)
#    Korean Drum-Can Charcoal Pork-Belly Table Set (드럼통 숯불 삼겹살 4인석)
# ==============================================================================
def draw_drum_stool(
    cv: Canvas,
    cx: float,
    cy_top: float,
    height: int,
    seat_ramp: str,
    body_ramp: str = "kuro",
    draw_shadow: bool = True,
) -> None:
    rx, ry = 5.2, 3.1
    # Ground contact shadow
    if draw_shadow:
        cv.ellipse_fill(cx + 0.6, cy_top + height + 0.8, rx + 0.8, 2.4, c("ink", 0))

    # Cylindrical ribbed drum body
    y_start = int(cy_top)
    y_end = int(cy_top + height)
    for y in range(y_start, y_end + 1):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / rx
            # Bottom curve
            dy_bot = (y - (y_end - 1.5)) / 2.3
            in_cyl = abs(dx) <= 0.96 and (y <= y_end - 2 or (dx * dx + max(0.0, dy_bot) ** 2 <= 1.0))
            if not in_cyl:
                continue
            # Edge contour vs 5-shade cylinder lighting (top-left light)
            if abs(dx) > 0.80 or y == y_end:
                col = c(body_ramp, 0)
            else:
                is_rib = (y - y_start) in (4, 8)
                if dx < -0.45:
                    idx = 4 if is_rib else 3
                elif dx < -0.05:
                    idx = 5 if is_rib else 4
                elif dx < 0.35:
                    idx = 3 if is_rib else 2
                else:
                    idx = 2 if is_rib else 1
                col = c(body_ramp, idx)
            cv.p(x, y, col)

    # Padded round vinyl cushion lid (3/4 ellipse)
    for y in range(int(cy_top - ry - 1), int(cy_top + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / rx
            dy = (y - cy_top) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.05:
                if d2 > 0.78:
                    # Dark vinyl piping / rim
                    col = c(seat_ramp, 0) if dy > 0 else c(seat_ramp, 1)
                else:
                    # Smooth 3/4 dome highlight top-left
                    light = -0.55 * dx - 0.65 * dy
                    if light > 0.35:
                        col = c(seat_ramp, 5 if seat_ramp != "kuro" else 6)
                    elif light > 0.08:
                        col = c(seat_ramp, 4 if seat_ramp != "kuro" else 5)
                    elif light > -0.22:
                        col = c(seat_ramp, 3 if seat_ramp != "kuro" else 3)
                    else:
                        col = c(seat_ramp, 2)
                cv.p(x, y, col)
    # Center tuft dimple on cushion
    cv.p(int(round(cx)), int(round(cy_top)), c(seat_ramp, 1))


def make_kr_bbq_table_4() -> Path:
    cv = Canvas(48, 48)

    # 1) Two North Drum Stools (tucked behind table)
    draw_drum_stool(cv, cx=13.0, cy_top=9.5, height=9, seat_ramp="kuro", body_ramp="steel", draw_shadow=False)
    draw_drum_stool(cv, cx=34.0, cy_top=9.5, height=9, seat_ramp="red", body_ramp="kuro", draw_shadow=False)

    # 2) Central Drum-Can Pedestal under BBQ Table
    tcx, tcy = 23.5, 22.0
    ped_rx = 9.2
    cv.ellipse_fill(tcx + 0.5, 41.5, ped_rx + 1.2, 3.2, c("ink", 0))
    for y in range(28, 42):
        for x in range(int(tcx - ped_rx - 1), int(tcx + ped_rx + 2)):
            dx = (x - tcx) / ped_rx
            dy_b = (y - 39.2) / 2.6
            if abs(dx) <= 0.98 and (y <= 39 or dx * dx + max(0.0, dy_b) ** 2 <= 1.0):
                if abs(dx) > 0.85 or y == 41:
                    col = c("kuro", 0)
                else:
                    rib = y in (33, 37)
                    if dx < -0.45:
                        col = c("steel", 3 if rib else 2)
                    elif dx < -0.05:
                        col = c("steel", 4 if rib else 3)
                    elif dx < 0.35:
                        col = c("kuro", 3 if rib else 2)
                    else:
                        col = c("kuro", 2 if rib else 1)
                cv.p(x, y, col)

    # 3) Circular Brushed Stainless BBQ Table Top (rx=16.5, ry=11.0)
    trx, try_ = 16.5, 11.0
    # Front 2px stainless apron thickness
    for shift_y, shade_bias in ((2.0, -2), (1.0, -1)):
        for y in range(int(tcy - try_ - 1), int(tcy + try_ + 4)):
            for x in range(int(tcx - trx - 1), int(tcx + trx + 2)):
                dx = (x - tcx) / trx
                dy = (y - (tcy + shift_y)) / try_
                if dx * dx + dy * dy <= 1.0:
                    if shift_y == 2.0:
                        cv.p(x, y, c("steel", 0))
                    else:
                        idx = 3 if dx < -0.3 else (2 if dx < 0.3 else 1)
                        cv.p(x, y, c("steel", max(0, idx + shade_bias + 1)))

    # Main stainless top surface
    for y in range(int(tcy - try_ - 1), int(tcy + try_ + 2)):
        for x in range(int(tcx - trx - 1), int(tcx + trx + 2)):
            dx = (x - tcx) / trx
            dy = (y - tcy) / try_
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.87:
                    # Outer rolled stainless lip
                    if dx + dy < -0.3:
                        col = c("white", 5)
                    elif dx + dy < 0.4:
                        col = c("steel", 4)
                    else:
                        col = c("steel", 1)
                else:
                    # Brushed diagonal metallic sheen
                    sheen = -0.6 * dx - 0.5 * dy + 0.15 * math.sin((x - y) * 0.45)
                    if sheen > 0.42:
                        col = c("steel", 6)
                    elif sheen > 0.15:
                        col = c("steel", 5)
                    elif sheen > -0.15:
                        col = c("steel", 4)
                    elif sheen > -0.42:
                        col = c("steel", 3)
                    else:
                        col = c("steel", 2)
                cv.p(x, y, col)

    # 4) Recessed Glowing Charcoal Grill (cx=23.5, cy=21.5, rx=7.2, ry=5.0)
    grx, gry = 7.2, 5.0
    gcx, gcy = 23.5, 21.5
    for y in range(int(gcy - gry - 1), int(gcy + gry + 2)):
        for x in range(int(gcx - grx - 1), int(gcx + grx + 2)):
            dx = (x - gcx) / grx
            dy = (y - gcy) / gry
            d2 = dx * dx + dy * dy
            if d2 <= 1.05:
                if d2 > 0.74:
                    # Brass/steel recessed bezel ring
                    col = c("steel", 1) if (dy < -0.1) else c("rooftile", 4 if dx < 0 else 2)
                else:
                    # Glowing charcoal bed + wire mesh
                    ember = ((x * 7 + y * 13) % 11)
                    if (x + y) % 3 == 0 and d2 < 0.65:
                        col = c("steel", 3)  # wire grill grate
                    elif ember in (0, 1):
                        col = c("yellow", 5)
                    elif ember in (2, 3, 4):
                        col = c("orange", 5)
                    elif ember in (5, 6, 7):
                        col = c("red", 4)
                    elif ember in (8, 9):
                        col = c("red", 3)
                    else:
                        col = c("ink", 0)
                cv.p(x, y, col)

    # Sizzling Samgyeopsal (pork belly) strips across the grill!
    # Strip 1 (upper-left to mid)
    strips = [
        [(20, 19, c("pink", 4)), (21, 19, c("cream", 5)), (22, 20, c("orange", 3)), (23, 20, c("pink", 3)), (24, 20, c("red", 4))],
        [(21, 21, c("red", 3)), (22, 21, c("pink", 4)), (23, 22, c("cream", 5)), (24, 22, c("orange", 4)), (25, 22, c("pink", 3)), (26, 22, c("red", 4))],
        [(23, 19, c("pink", 3)), (24, 19, c("cream", 5)), (25, 19, c("orange", 3)), (26, 20, c("pink", 4)), (27, 20, c("red", 3))],
    ]
    for st in strips:
        for sx, sy, scol in st:
            cv.p(sx, sy, scol)
    # Garlic cloves & green chili on grill edge
    cv.p(19, 22, c("cream", 6))
    cv.p(20, 23, c("cream", 5))
    cv.p(27, 22, c("foliage", 5))

    # 5) Tabletop Props:
    # Left: Fresh Ssam Lettuce & Perilla Basket (x=10..15, y=19..24)
    cv.ellipse_fill(12.5, 22.0, 3.0, 2.3, c("wood", 2))
    leaf_pts = [
        (11, 20, c("foliage", 5)), (12, 20, c("foliage", 6)), (13, 20, c("foliage", 4)),
        (10, 21, c("foliage", 4)), (11, 21, c("foliage", 5)), (12, 21, c("foliage", 3)), (13, 21, c("foliage", 5)), (14, 21, c("foliage", 3)),
        (11, 22, c("foliage", 3)), (12, 22, c("foliage", 4)), (13, 22, c("foliage", 2)), (14, 22, c("foliage", 4)),
        (12, 23, c("foliage", 2)), (13, 23, c("foliage", 3)),
    ]
    for lx, ly, lcol in leaf_pts:
        cv.p(lx, ly, lcol)

    # Top-right: Iconic Green Soju Bottle + Shot Glass (x=32..36, y=13..20)
    cv.p(33, 13, c("green", 5))  # cap
    cv.p(33, 14, c("foliage", 4))  # neck
    for by in range(15, 20):
        cv.p(32, by, c("foliage", 4))
        cv.p(33, by, c("green", 4))
        cv.p(34, by, c("foliage", 2))
    cv.p(32, 16, c("white", 6))  # bottle glint
    cv.hline(32, 33, 17, c("white", 5))  # white label
    cv.p(34, 17, c("coolwhite", 3))
    # Tiny clear soju glass next to bottle
    cv.p(36, 18, c("glass", 6))
    cv.p(36, 19, c("glass", 4))

    # Small side-dish bowls (ssamjang & kimchi) + tongs
    # Top-left garlic/ssamjang dish
    cv.rect(15, 15, 17, 16, c("steel", 2))
    cv.p(15, 15, c("orange", 4))
    cv.p(16, 15, c("red", 3))
    cv.p(17, 15, c("cream", 5))
    # Bottom-right kimchi dish
    cv.rect(30, 24, 32, 25, c("steel", 2))
    cv.p(30, 24, c("red", 4))
    cv.p(31, 24, c("red", 3))
    cv.p(32, 24, c("orange", 4))
    # Stainless tongs near bottom-left of grill
    cv.p(16, 26, c("steel", 6))
    cv.p(17, 25, c("steel", 5))
    cv.p(18, 25, c("steel", 2))

    # 6) Two Foreground South Drum Stools (red[3] & blue[3] padded lids + solid ink[0] shadows)
    draw_drum_stool(cv, cx=11.5, cy_top=33.5, height=11, seat_ramp="red", body_ramp="kuro", draw_shadow=True)
    draw_drum_stool(cv, cx=35.5, cy_top=33.5, height=11, seat_ramp="blue", body_ramp="steel", draw_shadow=True)

    return cv.save("kr-bbq-table-4.png")


# ==============================================================================
# 2. kr-bbq-hood.png (16x32, 1x2 tiles, hang)
#    Retractable Copper/Stainless Telescoping BBQ Smoke Exhaust Pipe (자바라 배기 후드)
# ==============================================================================
def make_kr_bbq_hood() -> Path:
    cv = Canvas(16, 32)

    # 1) Ceiling Mounting Flange (y=0..3, x=3..12)
    flange_rows = [
        (0, 4, 11, [1, 4, 6, 5, 4, 3, 2, 0]),
        (1, 3, 12, [0, 3, 5, 6, 5, 4, 3, 2, 1, 0]),
        (2, 3, 12, [0, 2, 4, 5, 4, 3, 2, 1, 1, 0]),
        (3, 4, 11, [0, 1, 2, 3, 2, 1, 1, 0]),
    ]
    for y, x0, x1, shades in flange_rows:
        for i, x in enumerate(range(x0, x1 + 1)):
            cv.p(x, y, c("steel", shades[i]))
    # Rivets on flange
    cv.p(5, 1, c("white", 6))
    cv.p(10, 1, c("steel", 4))

    # 2) Accordion Corrugated Flexible Copper-Brass Duct (y=4..19)
    # Alternates wider ridge rings (x=4..11) and recessed valley rings (x=5..10)
    for y in range(4, 20):
        phase = (y - 4) % 3
        if phase == 1:
            # Bulging accordion ridge (x=4..11, 8px wide)
            cols = [
                c("rooftile", 1),
                c("orange", 4),
                c("yellow", 5),
                c("orange", 5),
                c("rooftile", 4),
                c("orange", 3),
                c("rooftile", 2),
                c("rooftile", 0),
            ]
            for i, x in enumerate(range(4, 12)):
                cv.p(x, y, cols[i])
        elif phase == 2:
            # Mid slope of accordion ring (x=5..10, 6px wide)
            cols = [
                c("rooftile", 1),
                c("orange", 4),
                c("rooftile", 5),
                c("orange", 3),
                c("rooftile", 3),
                c("rooftile", 0),
            ]
            for i, x in enumerate(range(5, 11)):
                cv.p(x, y, cols[i])
        else:
            # Deep accordion crease valley (x=5..10, 6px wide)
            cols = [
                c("rooftile", 0),
                c("rooftile", 2),
                c("orange", 2),
                c("rooftile", 2),
                c("rooftile", 1),
                c("ink", 0),
            ]
            for i, x in enumerate(range(5, 11)):
                cv.p(x, y, cols[i])

    # 3) Telescoping Stainless Collar & Grease Valve Knob (y=20..22)
    collar_20 = [0, 3, 5, 6, 5, 4, 2, 0]
    for i, x in enumerate(range(4, 12)):
        cv.p(x, 20, c("steel", collar_20[i]))
    collar_21 = [0, 3, 5, 6, 4, 3, 2, 0]
    for i, x in enumerate(range(4, 12)):
        cv.p(x, 21, c("steel", collar_21[i]))

    # Side grease / damper T-valve knob on right (x=12..14, y=21..23)
    cv.p(12, 22, c("steel", 2))
    cv.p(13, 21, c("orange", 5))
    cv.p(13, 22, c("rooftile", 4))
    cv.p(13, 23, c("rooftile", 2))
    cv.p(14, 22, c("rooftile", 1))

    # 4) Flared Conical Stainless Intake Bell (x=2..13, y=22..28) + 3/4 Rim
    bell_rows = [
        # (y, x0, x1, steel shade list)
        (22, 3, 12, [0, 3, 5, 6, 5, 4, 3, 2, 1, 0]),
        (23, 3, 12, [0, 4, 6, 6, 5, 4, 3, 2, 1, 0]),
        (24, 2, 13, [0, 3, 5, 6, 6, 5, 4, 3, 2, 2, 1, 0]),
        (25, 2, 13, [0, 2, 4, 5, 5, 4, 3, 3, 2, 1, 1, 0]),
    ]
    for y, x0, x1, shades in bell_rows:
        for i, x in enumerate(range(x0, x1 + 1)):
            cv.p(x, y, c("steel", shades[i]))

    # Copper accent trim band at y=26 (x=2..13)
    trim_26 = [
        c("rooftile", 0), c("orange", 3), c("orange", 5), c("yellow", 5),
        c("orange", 4), c("rooftile", 4), c("orange", 3), c("rooftile", 3),
        c("rooftile", 2), c("rooftile", 2), c("rooftile", 1), c("rooftile", 0),
    ]
    for i, x in enumerate(range(2, 14)):
        cv.p(x, 26, trim_26[i])

    # Flared 3/4 underside bell mouth (y=27..29) showing recessed dark intake & grease cup
    mouth_27 = [
        c("steel", 0), c("steel", 4), c("steel", 6), c("steel", 2),
        c("kuro", 0), c("ink", 0), c("ink", 0), c("kuro", 0),
        c("steel", 1), c("steel", 3), c("steel", 2), c("steel", 0),
    ]
    for i, x in enumerate(range(2, 14)):
        cv.p(x, 27, mouth_27[i])

    mouth_28 = [
        c("steel", 0), c("steel", 2), c("kuro", 1), c("ink", 0),
        c("steel", 3), c("steel", 5), c("steel", 2), c("ink", 0),
        c("kuro", 1), c("steel", 0),
    ]
    for i, x in enumerate(range(3, 13)):
        cv.p(x, 28, mouth_28[i])

    # Tiny center grease catch cup tip at y=29
    cv.p(7, 29, c("steel", 4))
    cv.p(8, 29, c("steel", 1))

    return cv.save("kr-bbq-hood.png")


# ==============================================================================
# 3. kr-bbq-meat-fridge.png (48x32, 3x2 tiles, wall)
#    Dry-Aged Beef & Pork Showcase + Self-Serve Ssam Bar (숙성육 쇼케이스 & 쌈채소 셀프바)
# ==============================================================================
def make_kr_bbq_meat_fridge() -> Path:
    cv = Canvas(48, 32)

    # Ground contact shadow (full width x=1..46, y=30..31)
    cv.hline(2, 46, 30, c("ink", 0))
    cv.hline(3, 45, 31, c("ink", 0))

    # --- LEFT UNIT (x=1..30, y=1..29): 2-Door Dry-Aged Beef & Pork Glass Showcase ---
    # 3/4 Beveled Top Plane (y=1..4)
    cv.hline(3, 28, 1, c("kuro", 1))
    cv.hline(2, 29, 2, c("steel", 4))
    cv.hline(2, 29, 3, c("steel", 3))
    cv.hline(1, 30, 4, c("steel", 5))
    cv.p(1, 4, c("kuro", 0))
    cv.p(30, 4, c("kuro", 0))
    # Top temperature control box (x=6..12, y=1..3)
    cv.rect(6, 1, 12, 3, c("kuro", 2))
    cv.hline(7, 11, 1, c("steel", 4))
    cv.p(8, 2, c("red", 5))
    cv.p(10, 2, c("green", 4))

    # Outer cabinet body (x=1..30, y=5..29)
    cv.rect(1, 5, 30, 29, c("kuro", 2))
    cv.vline(1, 5, 29, c("kuro", 0))
    cv.vline(30, 5, 29, c("kuro", 0))

    # Header sign band (y=5..6) with warm brass/copper badge
    cv.hline(2, 29, 5, c("kuro", 1))
    cv.hline(2, 29, 6, c("kuro", 2))
    cv.rect(9, 5, 22, 6, c("rooftile", 2))
    for bx in (11, 13, 15, 17, 19, 20):
        cv.p(bx, 5, c("yellow", 5))
        cv.p(bx, 6, c("orange", 4))

    # Two Glass Doors: Door 1 (x=3..14, y=7..25), Door 2 (x=17..28, y=7..25)
    for d_idx, (dx0, dx1) in enumerate(((3, 14), (17, 28))):
        # Metallic door bezel
        cv.rect(dx0, 7, dx1, 25, c("steel", 3))
        cv.vline(dx0, 7, 25, c("steel", 4))
        cv.vline(dx1, 7, 25, c("steel", 1))
        # Dark chilled burgundy-lit interior
        cv.rect(dx0 + 1, 8, dx1 - 1, 24, c("maple", 0))
        # Top pink-white butcher LED strip
        cv.hline(dx0 + 1, dx1 - 1, 8, c("pink", 5))
        # Stainless meat hook rail at y=9
        cv.hline(dx0 + 1, dx1 - 1, 9, c("steel", 4))

        if d_idx == 0:
            # Door 1: Hanging marbled Hanwoo ribeye / sirloin primal cuts on hooks!
            for hx, mw in ((dx0 + 2, 3), (dx0 + 7, 3)):
                cv.p(hx + 1, 9, c("white", 6))  # S-hook
                for my in range(10, 16):
                    cv.p(hx, my, c("pink", 4) if my % 2 == 0 else c("red", 4))
                    cv.p(hx + 1, my, c("white", 5) if my in (11, 14) else c("red", 3))
                    cv.p(hx + 2, my, c("maple", 2))
            # Shelf 1 (y=17) & Shelf 2 (y=21)
            cv.hline(dx0 + 1, dx1 - 1, 17, c("steel", 5))
            cv.hline(dx0 + 1, dx1 - 1, 21, c("steel", 5))
            # Stacked pink/crimson samgyeopsal slabs on trays
            for tx in (dx0 + 2, dx0 + 6):
                cv.hline(tx, tx + 3, 18, c("cream", 5))
                cv.hline(tx, tx + 3, 19, c("red", 4))
                cv.hline(tx, tx + 3, 20, c("pink", 4))
                cv.hline(tx, tx + 3, 22, c("pink", 5))
                cv.hline(tx, tx + 3, 23, c("red", 3))
        else:
            # Door 2: Hanging pork belly slab + pink salt block + aged cuts
            cv.p(dx0 + 3, 9, c("white", 6))
            for my in range(10, 16):
                cv.p(dx0 + 2, my, c("cream", 5) if my % 2 == 0 else c("pink", 4))
                cv.p(dx0 + 3, my, c("red", 4))
                cv.p(dx0 + 4, my, c("pink", 3))
                cv.p(dx0 + 5, my, c("maple", 2))
            # Himalayan pink salt aging block on right of top rack
            cv.rect(dx0 + 7, 12, dx0 + 9, 15, c("pink", 4))
            cv.vline(dx0 + 7, 12, 15, c("pink", 5))
            cv.vline(dx0 + 9, 12, 15, c("pink", 2))
            # Shelves
            cv.hline(dx0 + 1, dx1 - 1, 17, c("steel", 5))
            cv.hline(dx0 + 1, dx1 - 1, 21, c("steel", 5))
            for tx in (dx0 + 2, dx0 + 6):
                cv.hline(tx, tx + 3, 18, c("red", 4))
                cv.hline(tx, tx + 3, 19, c("pink", 5))
                cv.hline(tx, tx + 3, 20, c("red", 3))
                cv.hline(tx, tx + 3, 22, c("cream", 5))
                cv.hline(tx, tx + 3, 23, c("pink", 4))

        # Diagonal glass specular reflection
        for step in range(4):
            cv.p(dx0 + 2 + step, 10 + step, c("glass", 6))
            cv.p(dx0 + 3 + step, 18 + step, c("glass", 5))

    # Door handles on center mullion sides (x=13 and x=18, y=13..19)
    cv.vline(13, 13, 19, c("white", 5))
    cv.vline(18, 13, 19, c("white", 5))

    # Lower stainless vent apron (y=26..29)
    cv.rect(2, 26, 29, 29, c("steel", 2))
    cv.hline(2, 29, 26, c("steel", 4))
    for vx in range(4, 26, 3):
        cv.hline(vx, vx + 1, 27, c("kuro", 0))
        cv.hline(vx, vx + 1, 28, c("kuro", 0))
    cv.p(27, 27, c("green", 4))  # power LED

    # --- RIGHT UNIT (x=31..46, y=7..29): Stepped Chilled Ssam-Bar Counter ---
    # Curved Glass Sneeze Guard Canopy (x=31..45, y=7..12)
    cv.hline(32, 44, 7, c("glass", 6))
    cv.hline(31, 45, 8, c("glass", 5))
    cv.hline(31, 45, 9, c("glass", 3))
    # Stainless sneeze-guard side posts
    cv.vline(31, 8, 12, c("steel", 4))
    cv.vline(45, 8, 12, c("steel", 2))
    cv.p(34, 8, c("white", 6))
    cv.p(35, 9, c("white", 6))

    # 3/4 Chilled Stainless Countertop Well (x=31..46, y=11..19)
    cv.rect(31, 11, 46, 19, c("steel", 4))
    cv.hline(31, 46, 11, c("steel", 5))
    cv.vline(46, 11, 29, c("kuro", 0))
    # Chilled ice bed interior (x=32..45, y=12..18)
    cv.rect(32, 12, 45, 18, c("coolwhite", 4))

    # Top row hotel pans: Perilla (깻잎), Ruffled Lettuce (상추), Green Chili (고추)
    # Pan 1 (x=32..36, y=12..15): Dark lush perilla leaves
    cv.rect(32, 12, 36, 15, c("foliage", 2))
    cv.p(33, 12, c("foliage", 5))
    cv.p(34, 13, c("foliage", 4))
    cv.p(32, 13, c("foliage", 4))
    cv.p(35, 14, c("foliage", 3))
    # Pan 2 (x=37..41, y=12..15): Crisp bright green lettuce
    cv.rect(37, 12, 41, 15, c("foliage", 4))
    cv.p(38, 12, c("foliage", 6))
    cv.p(40, 12, c("green", 5))
    cv.p(37, 13, c("foliage", 5))
    cv.p(39, 13, c("foliage", 6))
    cv.p(41, 14, c("foliage", 3))
    # Pan 3 (x=42..45, y=12..15): Cheongyang green chilies & scallions
    cv.rect(42, 12, 45, 15, c("green", 2))
    cv.p(42, 12, c("green", 5))
    cv.p(43, 13, c("foliage", 6))
    cv.p(44, 12, c("green", 4))
    cv.p(45, 14, c("foliage", 4))

    # Front row condiment bowls (y=16..18): Garlic, Ssamjang, Sliced Kimchi/Onion
    # Bowl 1: Garlic cloves (x=32..35)
    cv.rect(32, 16, 35, 18, c("steel", 2))
    cv.p(33, 16, c("cream", 6))
    cv.p(34, 16, c("cream", 5))
    cv.p(33, 17, c("cream", 4))
    # Bowl 2: Ssamjang paste (x=37..40)
    cv.rect(37, 16, 40, 18, c("steel", 2))
    cv.p(38, 16, c("red", 4))
    cv.p(39, 16, c("orange", 4))
    cv.p(38, 17, c("orange", 3))
    # Bowl 3: Red chili / pickled onion (x=42..45)
    cv.rect(42, 16, 45, 18, c("steel", 2))
    cv.p(43, 16, c("white", 6))
    cv.p(44, 16, c("red", 5))
    cv.p(43, 17, c("pink", 4))

    # Front Stainless Bullnose Edge (y=19..20)
    cv.hline(31, 45, 19, c("steel", 6))
    cv.hline(31, 45, 20, c("steel", 2))

    # Warm Cedar/Oak Vertical Wood-Slat Front Face (x=31..45, y=21..29)
    for x in range(31, 46):
        if x in (31, 45):
            cv.vline(x, 21, 29, c("steel", 3 if x == 31 else 1))
        elif (x - 32) % 3 == 0:
            cv.vline(x, 21, 28, c("wood", 2))  # slat groove
        elif (x - 32) % 3 == 1:
            cv.vline(x, 21, 28, c("cedar", 5))  # lit slat
        else:
            cv.vline(x, 21, 28, c("cedar", 3))  # mid slat
    cv.hline(31, 45, 29, c("wood", 0))

    return cv.save("kr-bbq-meat-fridge.png")


# ==============================================================================
# 4. kr-pocha-table-set.png (48x32, 3x2 tiles, floor)
#    Indoor Pocha Round Table & Plastic Stools (실내포차 원형 테이블 세트)
# ==============================================================================
def draw_plastic_stool(cv: Canvas, x0: int, y0: int, ramp: str) -> None:
    # Classic Korean stackable molded plastic stool (9px wide x 14px tall) with leg cutouts!
    # Contact shadow under 4 feet
    cv.hline(x0, x0 + 8, y0 + 14, c("ink", 0))
    cv.hline(x0 + 2, x0 + 6, y0 + 13, c("ink", 0))

    # Back-inner legs peeking through arch cutout (subtle darker shade)
    cv.vline(x0 + 3, y0 + 6, y0 + 11, c(ramp, 1))
    cv.vline(x0 + 5, y0 + 6, y0 + 11, c(ramp, 0))

    # Splayed outer molded legs (left leg x0..x0+1, right leg x0+7..x0+8)
    # Leaving x0+2..x0+6 at y0+7..y0+13 open/cutout!
    for dy in range(5, 14):
        # Left leg
        cv.p(x0, y0 + dy, c(ramp, 0 if dy == 13 else 3))
        cv.p(x0 + 1, y0 + dy, c(ramp, 4 if dy < 10 else 2))
        # Right leg
        cv.p(x0 + 7, y0 + dy, c(ramp, 2))
        cv.p(x0 + 8, y0 + dy, c(ramp, 0))

    # Molded upper apron & arch cutout bridge (y0+4..y0+6)
    cv.hline(x0, x0 + 8, y0 + 4, c(ramp, 2))
    cv.p(x0, y0 + 4, c(ramp, 0))
    cv.p(x0 + 8, y0 + 4, c(ramp, 0))
    cv.hline(x0 + 1, x0 + 7, y0 + 5, c(ramp, 3))
    # Cross-brace ring at y0+9 across front legs
    cv.hline(x0 + 1, x0 + 7, y0 + 9, c(ramp, 2))
    cv.p(x0 + 2, y0 + 6, c(ramp, 1))
    cv.p(x0 + 6, y0 + 6, c(ramp, 1))

    # 3/4 Square-Rounded Molded Plastic Seat Top (y0..y0+3)
    cv.hline(x0 + 1, x0 + 7, y0, c(ramp, 1))
    cv.hline(x0 + 2, x0 + 5, y0, c(ramp, 4))  # top-left highlight edge
    for sy in range(y0 + 1, y0 + 4):
        for sx in range(x0, x0 + 9):
            if sx in (x0, x0 + 8):
                col = c(ramp, 1 if sx == x0 else 0)
            elif sx <= x0 + 3 and sy <= y0 + 2:
                col = c(ramp, 5 if (sx == x0 + 2 and sy == y0 + 1) else 4)
            elif sx <= x0 + 6:
                col = c(ramp, 3)
            else:
                col = c(ramp, 2)
            cv.p(sx, sy, col)
    # Iconic center finger-hole in plastic stool!
    cv.p(x0 + 4, y0 + 2, c("ink", 0))


def make_kr_pocha_table_set() -> Path:
    cv = Canvas(48, 32)

    # 1) Left Red Plastic Stool & Right Blue Plastic Stool
    draw_plastic_stool(cv, x0=2, y0=15, ramp="red")
    draw_plastic_stool(cv, x0=37, y0=15, ramp="blue")

    # 2) Tubular Stainless Folding Legs under Central Pocha Table
    tcx, tcy = 23.5, 14.0
    trx, try_ = 12.2, 7.8
    # Floor shadow under table legs
    cv.ellipse_fill(tcx, 28.5, 9.5, 2.2, c("ink", 0))
    # 4 folding steel legs + X crossbars (y=20..28)
    for lx, shade in ((16, 4), (20, 2), (27, 2), (31, 3)):
        cv.vline(lx, 20, 28, c("steel", shade))
        cv.vline(lx + 1, 20, 28, c("steel", max(0, shade - 2)))
    cv.hline(17, 30, 24, c("steel", 3))
    cv.hline(17, 30, 25, c("steel", 1))

    # 3) Iconic Round Orange/Stainless Pocha Table Top (cx=23.5, cy=14.0, rx=12.2, ry=7.8)
    # 2px rolled stainless edge skirt
    for sy_off, st_idx in ((2.0, 0), (1.0, 3)):
        for y in range(int(tcy - try_ - 1), int(tcy + try_ + 4)):
            for x in range(int(tcx - trx - 1), int(tcx + trx + 2)):
                dx = (x - tcx) / trx
                dy = (y - (tcy + sy_off)) / try_
                if dx * dx + dy * dy <= 1.0:
                    if sy_off == 2.0:
                        cv.p(x, y, c("steel", 0))
                    else:
                        cv.p(x, y, c("steel", 4 if dx < -0.2 else (3 if dx < 0.3 else 1)))

    # Main tabletop: gleaming stainless rim (outer 2px) + vibrant orange pocha vinyl surface
    for y in range(int(tcy - try_ - 1), int(tcy + try_ + 2)):
        for x in range(int(tcx - trx - 1), int(tcx + trx + 2)):
            dx = (x - tcx) / trx
            dy = (y - tcy) / try_
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.74:
                    # Stainless steel rim (steel[4..6] top-left, steel[2..3] bottom-right)
                    light = -0.6 * dx - 0.5 * dy
                    if light > 0.25:
                        col = c("steel", 6)
                    elif light > -0.15:
                        col = c("steel", 5)
                    else:
                        col = c("steel", 3)
                else:
                    # Iconic Pocha Orange surface (orange[3..5])
                    light = -0.55 * dx - 0.60 * dy
                    if light > 0.32:
                        col = c("orange", 5)
                    elif light > -0.10:
                        col = c("orange", 4)
                    else:
                        col = c("orange", 3)
                cv.p(x, y, col)

    # 4) Portable Butane Gas Burner (부르스타) + Bubbling Army-Stew / Odeng Pot (x=18..29, y=6..16)
    # Black burner base (x=19..28, y=12..16)
    cv.rect(19, 12, 28, 16, c("kuro", 1))
    cv.hline(19, 28, 16, c("kuro", 0))
    cv.vline(19, 12, 16, c("kuro", 3))
    # Red/silver butane gas canister peeking on right side of burner
    cv.p(28, 13, c("red", 4))
    cv.p(28, 14, c("white", 5))
    # Burner knob + blue/orange gas flame glint under pot
    cv.p(21, 15, c("white", 5))
    cv.p(23, 14, c("glass", 5))
    cv.p(24, 14, c("orange", 5))

    # Shallow Stainless/Brass Jeongol Stew Pot (cx=23.5, cy=10.0, rx=5.2, ry=3.5)
    # Side loop handles
    cv.p(17, 10, c("steel", 5))
    cv.p(18, 10, c("steel", 2))
    cv.p(29, 10, c("steel", 4))
    cv.p(30, 10, c("steel", 1))
    # Pot body & bubbling spicy broth
    for y in range(6, 15):
        for x in range(18, 30):
            dx = (x - 23.5) / 5.2
            dy = (y - 10.0) / 3.4
            d2 = dx * dx + dy * dy
            if d2 <= 1.08:
                if dy > 0.55:
                    # Metallic pot front wall
                    col = c("steel", 5 if dx < -0.2 else (3 if dx < 0.3 else 1))
                elif d2 > 0.72:
                    # Pot rim
                    col = c("steel", 6 if dx + dy < 0 else 2)
                else:
                    # Bubbling red-orange budae-jjigae / odeng stew!
                    pat = (x * 5 + y * 9) % 7
                    if pat == 0:
                        col = c("yellow", 5)  # boiling bubble
                    elif pat in (1, 2):
                        col = c("orange", 5)
                    elif pat in (3, 4):
                        col = c("red", 4)
                    else:
                        col = c("red", 3)
                cv.p(x, y, col)
    # Tofu cubes, green scallions, sausage & odeng skewer stick inside pot!
    cv.p(22, 9, c("cream", 6))
    cv.p(23, 9, c("cream", 5))
    cv.p(25, 10, c("pink", 4))
    cv.p(24, 10, c("foliage", 5))
    cv.p(21, 10, c("foliage", 6))
    cv.p(26, 8, c("cream", 5))  # odeng skewer tip sticking out!
    cv.p(27, 7, c("straw", 4))

    # 5) Two Iconic Green Soju Bottles + Shot Glasses on Table
    # Left soju bottle (x=14..15, y=8..14)
    cv.p(14, 8, c("green", 5))
    cv.p(14, 9, c("foliage", 4))
    for by in range(10, 15):
        cv.p(14, by, c("green", 4))
        cv.p(15, by, c("foliage", 2))
    cv.p(14, 11, c("white", 6))
    cv.p(14, 12, c("white", 5))
    cv.p(15, 12, c("coolwhite", 3))
    # Left shot glass
    cv.p(16, 15, c("glass", 6))
    cv.p(16, 16, c("glass", 4))

    # Right soju bottle (x=31..32, y=9..15)
    cv.p(31, 9, c("red", 4))  # Chamisul Original red cap!
    cv.p(31, 10, c("foliage", 4))
    for by in range(11, 16):
        cv.p(31, by, c("green", 4))
        cv.p(32, by, c("foliage", 2))
    cv.p(31, 12, c("white", 6))
    cv.p(31, 13, c("white", 5))
    cv.p(32, 13, c("coolwhite", 3))
    # Right shot glass
    cv.p(29, 15, c("glass", 6))
    cv.p(29, 16, c("glass", 4))

    return cv.save("kr-pocha-table-set.png")


# ==============================================================================
# 5. kr-chicken-draft-bar.png (48x32, 3x2 tiles, floor)
#    Korean Fried Chicken & Draft Beer Hof Counter (치킨호프 생맥주 타워 카운터)
# ==============================================================================
def make_kr_chicken_draft_bar() -> Path:
    cv = Canvas(48, 32)

    # 1) Ground Contact Shadow & Recessed Dark Plinth (y=29..31)
    cv.hline(1, 46, 30, c("ink", 0))
    cv.hline(2, 45, 31, c("ink", 0))
    cv.rect(2, 28, 45, 29, c("darkwood", 0))

    # 2) Dark-Wood & Warm Pub Brick Counter Front (x=1..46, y=18..28)
    cv.rect(1, 18, 46, 28, c("darkwood", 2))
    cv.vline(1, 15, 29, c("darkwood", 0))
    cv.vline(46, 15, 29, c("darkwood", 0))

    # Wood pilasters at x=2..4, x=23..24, x=43..45
    for px0, px1 in ((2, 4), (23, 24), (43, 45)):
        cv.rect(px0, 19, px1, 27, c("darkwood", 3))
        cv.vline(px0, 19, 27, c("darkwood", 4))
        cv.vline(px1, 19, 27, c("darkwood", 1))

    # Two Recessed Pub Brick Panels: (x=5..22, y=19..27) and (x=25..42, y=19..27)
    for bx0, bx1 in ((5, 22), (25, 42)):
        cv.rect(bx0, 19, bx1, 27, c("brick", 0))
        for by in range(19, 28):
            if (by - 19) % 2 == 1:
                # Horizontal mortar line
                cv.hline(bx0, bx1, by, c("darkwood", 1))
            else:
                row_idx = (by - 19) // 2
                offset = 2 if (row_idx % 2 == 1) else 0
                for bx in range(bx0, bx1 + 1):
                    if (bx - bx0 + offset) % 4 == 0:
                        cv.p(bx, by, c("darkwood", 1))  # vertical mortar
                    else:
                        shade = ((bx * 3 + by * 5) % 4) + 2  # brick[2..5]
                        cv.p(bx, by, c("brick", shade))

    # Gleaming Brass Foot-Rail across bottom front (y=28, x=3..44)
    cv.hline(3, 44, 28, c("yellow", 4))
    for sup_x in (5, 16, 31, 42):
        cv.p(sup_x, 28, c("orange", 2))
        cv.p(sup_x, 27, c("darkwood", 0))

    # 3) 3/4 Polished Mahogany/Walnut Bar Countertop (x=1..46, y=13..18)
    cv.hline(2, 45, 13, c("darkwood", 1))
    cv.rect(2, 14, 45, 16, c("wood", 4))
    cv.hline(2, 45, 14, c("wood", 5))
    # Bright bullnose front lip + under-shadow
    cv.hline(1, 46, 17, c("cedar", 5))
    cv.p(1, 17, c("darkwood", 0))
    cv.p(46, 17, c("darkwood", 0))
    cv.hline(2, 45, 18, c("darkwood", 1))

    # 4) STEPPED TOP FIXTURE 1 (Left, x=4..17, y=1..15):
    #    Golden 3-Tap Brass Draft Beer Tower + Foamy 500cc Mugs on Drip Tray
    # Perforated stainless drip tray on counter (x=4..16, y=13..15)
    cv.rect(4, 13, 16, 15, c("steel", 4))
    cv.hline(4, 16, 15, c("steel", 1))
    for gx in range(5, 16, 2):
        cv.p(gx, 14, c("steel", 1))

    # Brass Draft Tower vertical column (x=8..10, y=5..13) + T-head crossbar (x=5..13, y=3..5)
    for y in range(5, 14):
        cv.p(8, y, c("yellow", 5))
        cv.p(9, y, c("yellow", 4))
        cv.p(10, y, c("orange", 3))
    cv.hline(5, 13, 3, c("yellow", 5))
    cv.hline(5, 13, 4, c("yellow", 4))
    cv.hline(5, 13, 5, c("orange", 3))
    cv.p(5, 4, c("white", 6))  # bright brass gleam
    # 3 Black Tap Handles (x=6, 9, 12 at y=1..2) + 3 Brass Spouts (y=6)
    for tx in (6, 9, 12):
        cv.p(tx, 1, c("kuro", 3))
        cv.p(tx, 2, c("kuro", 0))
        cv.p(tx, 6, c("orange", 4))

    # Two Frosty 500cc Foamy Beer Mugs!
    # Mug 1 (left of tower, x=4..6, y=9..13) & Mug 2 (right of tower, x=13..16, y=9..14)
    for mx, my in ((4, 9), (13, 9)):
        # Snowy white foam head (2px tall)
        cv.hline(mx, mx + 2, my, c("white", 6))
        cv.hline(mx, mx + 2, my + 1, c("cream", 6))
        # Golden draft lager body
        for ly in range(my + 2, my + 5):
            cv.p(mx, ly, c("yellow", 5))
            cv.p(mx + 1, ly, c("yellow", 4))
            cv.p(mx + 2, ly, c("orange", 4))
        # Glass mug handle on right
        cv.p(mx + 3, my + 2, c("glass", 6))
        cv.p(mx + 3, my + 3, c("glass", 4))

    # 5) STEPPED TOP FIXTURE 2 (Center, x=19..28, y=6..15): Touchscreen POS Register
    # Cash drawer base
    cv.rect(19, 12, 28, 15, c("kuro", 1))
    cv.hline(19, 28, 12, c("kuro", 3))
    cv.hline(20, 27, 14, c("steel", 3))
    # Monitor screen (x=20..27, y=6..11)
    cv.rect(20, 6, 27, 11, c("kuro", 0))
    cv.hline(20, 27, 6, c("kuro", 3))
    cv.rect(21, 7, 26, 10, c("teal", 2))
    # Menu tiles on POS touchscreen
    cv.p(21, 7, c("teal", 5))
    cv.p(22, 7, c("white", 6))
    cv.p(24, 8, c("yellow", 4))
    cv.p(25, 8, c("orange", 4))
    cv.p(21, 9, c("green", 4))
    cv.p(23, 9, c("glass", 5))
    # White thermal receipt printer roll on left (x=19, y=10..11)
    cv.p(19, 10, c("white", 6))
    cv.p(19, 11, c("coolwhite", 4))

    # 6) STEPPED TOP FIXTURE 3 (Right, x=31..44, y=4..15):
    #    Warm Amber Glass Crispy-Chicken Basket Showcase (치킨 보온 쇼케이스)
    # 3/4 Top canopy & red-copper header
    cv.hline(32, 43, 4, c("kuro", 1))
    cv.hline(31, 44, 5, c("red", 3))
    cv.hline(32, 43, 5, c("red", 4))
    cv.p(35, 5, c("yellow", 5))
    cv.p(39, 5, c("yellow", 5))
    # Showcase frame (x=31..44, y=6..15)
    cv.rect(31, 6, 44, 15, c("kuro", 1))
    cv.vline(31, 6, 15, c("kuro", 3))
    cv.vline(44, 6, 15, c("kuro", 0))
    # Warm halogen-lit interior (x=32..43, y=6..13)
    cv.rect(32, 6, 43, 13, c("orange", 1))
    cv.hline(32, 43, 6, c("yellow", 5))  # top heat lamp glow!
    # Middle wire rack at y=10
    cv.hline(32, 43, 10, c("steel", 4))

    # Upper Shelf: Golden Crispy Fried Chicken (후라이드) & Yangnyeom Chicken (양념)
    # Left basket (x=33..37, y=7..9): Golden crispy drumsticks
    cv.hline(33, 37, 9, c("white", 5))  # parchment liner
    cv.p(33, 8, c("orange", 4))
    cv.p(34, 7, c("yellow", 5))
    cv.p(34, 8, c("orange", 5))
    cv.p(35, 8, c("rooftile", 4))
    cv.p(36, 7, c("orange", 5))
    cv.p(36, 8, c("yellow", 4))
    cv.p(37, 8, c("orange", 3))
    # Right basket (x=38..42, y=7..9): Glazed crimson-orange Yangnyeom chicken!
    cv.hline(38, 42, 9, c("white", 5))
    cv.p(38, 8, c("red", 4))
    cv.p(39, 7, c("orange", 5))
    cv.p(39, 8, c("red", 5))
    cv.p(40, 8, c("red", 3))
    cv.p(41, 7, c("red", 5))
    cv.p(41, 8, c("orange", 4))
    cv.p(42, 8, c("red", 3))

    # Lower Shelf (y=11..13): More golden chicken baskets + French fries
    cv.hline(33, 37, 13, c("white", 5))
    cv.hline(33, 37, 12, c("orange", 4))
    cv.p(34, 11, c("yellow", 5))
    cv.p(36, 11, c("orange", 5))
    cv.hline(39, 42, 13, c("white", 5))
    cv.hline(39, 42, 12, c("yellow", 4))
    cv.p(40, 11, c("yellow", 5))
    cv.p(41, 11, c("orange", 5))

    # Diagonal glass glare + power indicator switches on base
    cv.p(33, 7, c("white", 6))
    cv.p(34, 8, c("white", 6))
    cv.p(33, 14, c("orange", 5))
    cv.p(41, 14, c("green", 4))

    return cv.save("kr-chicken-draft-bar.png")


# ==============================================================================
# 6. kr-soju-fridge-dual.png (32x32, 2x2 tiles, wall)
#    Korean Restaurant 2-Door Soju & Beer Fridge (업소용 소주·맥주 냉장고)
# ==============================================================================
def make_kr_soju_fridge_dual() -> Path:
    cv = Canvas(32, 32)

    # 1) Ground Contact Shadow & Feet (y=30..31)
    cv.hline(3, 28, 30, c("ink", 0))
    cv.hline(4, 27, 31, c("ink", 0))

    # 2) 3/4 Beveled Top Plane (y=1..4, receding inward like pcb3-drink-triple.png)
    cv.hline(4, 27, 1, c("kuro", 1))
    cv.hline(3, 28, 2, c("steel", 4))
    cv.hline(3, 28, 3, c("kuro", 4))
    cv.hline(2, 29, 4, c("steel", 5))
    cv.p(2, 4, c("kuro", 0))
    cv.p(29, 4, c("kuro", 0))
    # Top compressor housing bump (x=10..21, y=1..2)
    cv.hline(10, 21, 1, c("steel", 2))
    cv.hline(10, 21, 2, c("steel", 5))

    # 3) Outer Stainless/Charcoal Body (x=2..29, y=5..29)
    cv.rect(2, 5, 29, 29, c("kuro", 2))
    cv.vline(2, 5, 29, c("kuro", 0))
    cv.vline(29, 5, 29, c("kuro", 0))

    # 4) Illuminated Stainless/Teal Header ("주류·음료" vibe, y=5..7)
    cv.rect(3, 5, 28, 7, c("steel", 3))
    cv.rect(5, 5, 26, 7, c("teal", 2))
    cv.hline(6, 25, 5, c("teal", 4))
    cv.hline(6, 25, 7, c("teal", 1))
    # Crisp pixel lettering & green bottle emblem in header
    cv.p(7, 6, c("green", 5))
    for gx in (10, 11, 13, 15, 16, 18, 20, 22, 23):
        cv.p(gx, 6, c("white", 6) if gx % 2 == 0 else c("teal", 5))

    # 5) Two Glass Doors: Left Door (x=3..15, y=8..25), Right Door (x=16..28, y=8..25)
    # Brushed stainless door frames
    for dx0, dx1 in ((3, 15), (16, 28)):
        cv.rect(dx0, 8, dx1, 25, c("steel", 4))
        cv.vline(dx0, 8, 25, c("steel", 5))
        cv.vline(dx1, 8, 25, c("steel", 2))
        # Chilled dark navy-glass interior
        cv.rect(dx0 + 1, 9, dx1 - 1, 24, c("glass", 0))
        # Cold white-cyan LED bar at top of each door (y=9)
        cv.hline(dx0 + 1, dx1 - 1, 9, c("glass", 6))
        # Wire shelves at y=13, 17, 21, 24
        for sy in (13, 17, 21, 24):
            cv.hline(dx0 + 1, dx1 - 1, sy, c("steel", 5))

    # --- LEFT DOOR (x=4..14): Packed Rows of Iconic Green Soju Bottles ---
    # Shelf 1 (y=10..12): Chamisul & Chumchurum green soju + 1 sky-blue Jinro bottle
    for i, bx in enumerate((4, 6, 8, 10, 12)):
        if i == 3:
            # Sky-blue Jinro is Back bottle!
            cv.p(bx, 10, c("blue", 4))
            cv.p(bx, 11, c("glass", 6))
            cv.p(bx + 1, 11, c("glass", 4))
            cv.p(bx, 12, c("white", 5))
            cv.p(bx + 1, 12, c("glass", 5))
        else:
            cap = c("red", 4) if i == 1 else c("green", 5)
            cv.p(bx, 10, cap)
            cv.p(bx, 11, c("green", 4))
            cv.p(bx + 1, 11, c("foliage", 3))
            cv.p(bx, 12, c("white", 5))
            cv.p(bx + 1, 12, c("green", 2))

    # Shelf 2 (y=14..16): Dense row of emerald green soju bottles
    for i, bx in enumerate((4, 6, 8, 10, 12)):
        cv.p(bx, 14, c("foliage", 5) if i % 2 == 0 else c("green", 5))
        cv.p(bx, 15, c("white", 5))
        cv.p(bx + 1, 15, c("foliage", 3))
        cv.p(bx, 16, c("green", 3))
        cv.p(bx + 1, 16, c("foliage", 2))

    # Shelf 3 (y=18..20): Green soju + fruit soju (pink/yellow caps)
    for i, bx in enumerate((4, 6, 8, 10, 12)):
        cap = c("pink", 4) if i == 2 else (c("yellow", 4) if i == 4 else c("green", 4))
        cv.p(bx, 18, cap)
        cv.p(bx, 19, c("green", 4))
        cv.p(bx + 1, 19, c("foliage", 3))
        cv.p(bx, 20, c("white", 5))
        cv.p(bx + 1, 20, c("green", 2))

    # Shelf 4 (y=22..23): Extra chilled green soju stock
    for bx in (4, 6, 8, 10, 12):
        cv.p(bx, 22, c("foliage", 4))
        cv.p(bx + 1, 22, c("green", 2))
        cv.p(bx, 23, c("green", 4))
        cv.p(bx + 1, 23, c("foliage", 2))

    # --- RIGHT DOOR (x=17..27): Amber Cass/Hite Beer Bottles, Green Terra & Silver Cans ---
    # Shelf 1 (y=10..12): Silver & Blue Beer Cans (Cass / Filite)
    for i, bx in enumerate((17, 19, 21, 23, 25)):
        if i % 2 == 0:
            cv.p(bx, 10, c("steel", 6))
            cv.p(bx + 1, 10, c("steel", 4))
            cv.p(bx, 11, c("blue", 4))
            cv.p(bx + 1, 11, c("blue", 2))
            cv.p(bx, 12, c("white", 5))
            cv.p(bx + 1, 12, c("steel", 3))
        else:
            cv.p(bx, 10, c("yellow", 5))
            cv.p(bx + 1, 10, c("orange", 3))
            cv.p(bx, 11, c("steel", 5))
            cv.p(bx + 1, 11, c("steel", 3))
            cv.p(bx, 12, c("steel", 4))
            cv.p(bx + 1, 12, c("steel", 2))

    # Shelf 2 (y=14..16): Iconic Amber Brown Beer Bottles (Cass / Kloud)
    for i, bx in enumerate((17, 19, 21, 23, 25)):
        cv.p(bx, 14, c("orange", 4))
        cv.p(bx, 15, c("white", 5) if i != 2 else c("yellow", 4))
        cv.p(bx + 1, 15, c("rooftile", 3))
        cv.p(bx, 16, c("orange", 3))
        cv.p(bx + 1, 16, c("orange", 1))

    # Shelf 3 (y=18..20): Green Terra Beer Bottles + Amber Beer Bottles
    for i, bx in enumerate((17, 19, 21, 23, 25)):
        if i < 3:
            # Green Terra bottles with yellow triangle label
            cv.p(bx, 18, c("yellow", 4))
            cv.p(bx, 19, c("green", 4))
            cv.p(bx + 1, 19, c("green", 2))
            cv.p(bx, 20, c("yellow", 5))
            cv.p(bx + 1, 20, c("foliage", 2))
        else:
            cv.p(bx, 18, c("orange", 4))
            cv.p(bx, 19, c("orange", 3))
            cv.p(bx + 1, 19, c("rooftile", 2))
            cv.p(bx, 20, c("white", 5))
            cv.p(bx + 1, 20, c("orange", 2))

    # Shelf 4 (y=22..23): Large 500ml Amber Beer Bottles & Chilled Pitchers
    for bx in (17, 19, 21, 23, 25):
        cv.p(bx, 22, c("orange", 4))
        cv.p(bx + 1, 22, c("rooftile", 2))
        cv.p(bx, 23, c("orange", 3))
        cv.p(bx + 1, 23, c("orange", 1))

    # Diagonal glass[5..6] reflections across both doors!
    for gx, gy in ((5, 11), (6, 12), (7, 13), (8, 19), (9, 20), (18, 11), (19, 12), (20, 13), (22, 19), (23, 20)):
        cv.p(gx, gy, c("glass", 5))

    # Vertical silver door handles at center (x=14 and x=17, y=14..19)
    cv.vline(14, 14, 19, c("white", 6))
    cv.vline(17, 14, 19, c("white", 6))

    # 6) Lower Vented Compressor Grille (y=26..29)
    cv.rect(3, 26, 28, 29, c("kuro", 1))
    cv.hline(3, 28, 26, c("steel", 3))
    for vx in range(5, 23, 3):
        cv.p(vx, 27, c("kuro", 0))
        cv.p(vx + 1, 27, c("kuro", 0))
        cv.p(vx, 28, c("kuro", 0))
        cv.p(vx + 1, 28, c("kuro", 0))
    # Digital temp readout on bottom right
    cv.p(25, 27, c("green", 5))
    cv.p(26, 27, c("green", 4))

    return cv.save("kr-soju-fridge-dual.png")


def main() -> int:
    paths = [
        make_kr_bbq_table_4(),
        make_kr_bbq_hood(),
        make_kr_bbq_meat_fridge(),
        make_kr_pocha_table_set(),
        make_kr_chicken_draft_bar(),
        make_kr_soju_fridge_dual(),
    ]

    sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))
    from objectgen_v2.palette import load_palette, verify_sprite

    allowed = load_palette(PALETTE_PATH)
    print("| Sprite | Size | Opaque | Colors | pv | av | pure_black | Status |")
    print("|---|---:|---:|---:|---:|---:|---:|---|")
    all_ok = True
    for p in paths:
        rep = verify_sprite(p, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
        if not rep.ok:
            all_ok = False
        print(
            f"| `{p.name}` | `{rep.width}x{rep.height}` | {rep.opaque_pixels} | "
            f"{rep.unique_colors} | {rep.palette_violations} | {rep.alpha_violations} | "
            f"{rep.pure_black_pixels} | **{status}** |"
        )
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
