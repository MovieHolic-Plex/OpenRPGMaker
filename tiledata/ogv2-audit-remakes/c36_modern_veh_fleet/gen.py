#!/usr/bin/env python3
"""1-pass Carbon Medium (object-gen-v2) pixel-art generator for c36_modern_veh_fleet.

Generates 6 large modern_city 3/4 top-down east-facing buses, fire engines & box truck
strictly locked to `harness/object-gen-v2/palettes/fable-city.json` (pv=0, av=0, zero #000000):
  1. mc-ogv2-veh-bus-a.png                      (128x48, 8x3)
  2. mc-ogv2-veh-bus-c.png                      (128x48, 8x3)
  3. mc-ogv2-veh-firetruck-a.png                (112x48, 7x3)
  4. mc-ogv2-veh-firetruck-b.png                (112x48, 7x3)
  5. mc-ogv2-veh-firetruck-c.png                (112x48, 7x3)
  6. mc-ogv2-in-r13-jumbo-park-box-truck-e.png  (80x64,  5x4)
"""
from __future__ import annotations

import json
import math
import os
from pathlib import Path
from PIL import Image

Color = tuple[int, int, int, int]
CLEAR: Color = (0, 0, 0, 0)

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def load_ramps(path: Path) -> dict[str, list[Color]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[Color]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[Color] = []
        for h in hexes:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden in {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> Color:
    return R[ramp][idx]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[Color] = [CLEAR] * (w * h)

    def px(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y * self.w + x] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, c)

    def box(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def oval(self, cx: float, cy: float, rx: float, ry: float, c: Color) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.5)
                ny = (y - cy) / max(ry, 0.5)
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, c)

    def glass_scan(self, x0: int, x1: int, y: int, phase: int = 0, dark_tint: bool = False) -> None:
        """Diagonal sky-sheen reflection for 3/4 windshields and panoramic windows."""
        for x in range(x0, x1 + 1):
            d = (x + y * 2 + phase) % 13
            if d == 0:
                col = C("glass", 6) if not dark_tint else C("glass", 5)
            elif d == 1:
                col = C("glass", 5) if not dark_tint else C("glass", 4)
            elif d in (2, 6):
                col = C("glass", 4) if not dark_tint else C("glass", 3)
            elif d in (3, 7, 8):
                col = C("glass", 2)
            else:
                col = C("glass", 1) if not dark_tint else C("glass", 0)
            self.px(x, y, col)

    def draw_shadow(self, x0: int, x1: int, y_top: int, y_bot: int) -> None:
        """Crisp binary-alpha 2-tone grounded shadow shifted down-right."""
        for y in range(y_top, y_bot + 1):
            if y == y_top:
                inl, inr = 3, 2
            elif y == y_bot:
                inl, inr = 3, 2
            elif y == y_bot - 1:
                inl, inr = 1, 1
            else:
                inl, inr = 0, 0
            outer = C("asphalt", 0) if y in (y_top, y_bot) else C("ink", 0)
            self.hline(x0 + inl, x1 - inr, y, outer)
            if y_top < y < y_bot:
                self.hline(x0 + inl + 2, x1 - inr - 2, y, C("kuro", 0))

    def draw_heavy_wheel(
        self,
        cx: int,
        cy: int,
        rx: int = 5,
        ry: int = 5,
        *,
        dual_hub: bool = False,
        arch_trim: Color | None = None,
    ) -> None:
        """3/4 commercial bus/truck tire with wheel-well recess, 3D rubber tread & steel rim."""
        # Dark recessed wheel housing arch
        for dy in range(-ry - 1, 2):
            for dx in range(-rx - 1, rx + 2):
                dist = (dx * dx) / ((rx + 1.3) ** 2) + (dy * dy) / ((ry + 1.3) ** 2)
                if dist <= 1.0:
                    self.px(cx + dx, cy + dy, C("kuro", 0))
        if arch_trim is not None:
            for dx in range(-rx, rx + 1):
                ay = cy - int(round(math.sqrt(max(0.0, 1.0 - (dx / (rx + 1.2)) ** 2)) * (ry + 1.2)))
                self.px(cx + dx, ay, arch_trim)

        # 3D tire tread shoulder on right-upper side (3/4 thickness cue)
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 2):
                d_back = ((dx - 0.9) ** 2) / ((rx + 0.3) ** 2) + (dy * dy) / ((ry + 0.3) ** 2)
                if d_back <= 1.0:
                    lug = (dx + dy) % 2 == 0
                    self.px(cx + dx, cy + dy, C("kuro", 2) if (dy < 0 and lug) else C("kuro", 0))

        # Tire sidewall & metallic commercial hub
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                dist = (dx * dx) / ((rx + 0.35) ** 2) + (dy * dy) / ((ry + 0.35) ** 2)
                if dist <= 1.0:
                    if dist > 0.50:
                        if dy < 0 and dx <= 1:
                            col = C("kuro", 3) if (dx + dy) % 2 == 0 else C("kuro", 2)
                        elif dx < 0 and dy <= 1:
                            col = C("kuro", 1)
                        else:
                            col = C("kuro", 0)
                    else:
                        if dx == 0 and dy == 0:
                            col = C("kuro", 1) if dual_hub else C("steel", 2)
                        elif dual_hub and abs(dx) <= 1 and abs(dy) <= 1:
                            col = C("steel", 2) if (dx + dy) > 0 else C("steel", 4)
                        elif dx <= 0 and dy <= 0:
                            col = C("steel", 6)
                        elif dx + dy <= 1:
                            col = C("steel", 4)
                        else:
                            col = C("steel", 2)
                    self.px(cx + dx, cy + dy, col)

    def save(self, out_path: Path) -> None:
        os.makedirs(out_path.parent, exist_ok=True)
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata(self.buf)
        im.save(out_path)


def draw_roof_hvac_pod(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    fans: int = 2,
    body_hi: Color,
    body_mid: Color,
    body_dk: Color,
) -> None:
    """3D rooftop HVAC condenser box casting a 1px bottom-right shadow onto the roof plane."""
    cv.hline(x0 + 1, x1 + 1, y1 + 1, body_dk)
    cv.vline(x1 + 1, y0 + 1, y1 + 1, body_dk)
    cv.rect(x0, y0, x1, y1, body_mid)
    cv.hline(x0, x1, y0, body_hi)
    cv.vline(x0, y0, y1, body_hi)
    cv.hline(x0, x1, y1, C("kuro", 2))
    cv.vline(x1, y0, y1, C("steel", 3))

    # Circular condenser fan grilles on top face
    span = x1 - x0 - 4
    for i in range(fans):
        fcx = x0 + 3 + (span * (2 * i + 1)) // (2 * fans)
        fcy = (y0 + y1) // 2
        cv.rect(fcx - 2, fcy - 2, fcx + 2, fcy + 2, C("kuro", 1))
        cv.hline(fcx - 1, fcx + 1, fcy - 2, C("kuro", 0))
        cv.hline(fcx - 1, fcx + 1, fcy + 2, C("steel", 3))
        # Fan hub & blades
        cv.px(fcx, fcy, C("steel", 5))
        cv.px(fcx - 1, fcy - 1, C("steel", 4))
        cv.px(fcx + 1, fcy + 1, C("steel", 3))
        cv.px(fcx + 1, fcy - 1, C("kuro", 3))
        cv.px(fcx - 1, fcy + 1, C("kuro", 3))


def draw_roof_escape_hatch(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """3/4 bevel-edged emergency roof hatch with red latch bar."""
    cv.hline(x0 + 1, x1 + 1, y1 + 1, C("coolwhite", 2))
    cv.rect(x0, y0, x1, y1, C("white", 5))
    cv.hline(x0, x1, y0, C("white", 6))
    cv.vline(x0, y0, y1, C("white", 6))
    cv.hline(x0, x1, y1, C("coolwhite", 1))
    cv.vline(x1, y0, y1, C("coolwhite", 2))
    mx = (x0 + x1) // 2
    my = (y0 + y1) // 2
    cv.hline(mx - 1, mx + 1, my, C("red", 3))
    cv.px(mx, my, C("orange", 4))


def draw_rollup_compartment(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    bar_latch: bool = True,
) -> None:
    """Brushed-silver corrugated roll-up fire apparatus locker bay."""
    cv.box(x0, y0, x1, y1, C("kuro", 1))
    cv.hline(x0 + 1, x1 - 1, y0, C("kuro", 0))
    for y in range(y0 + 1, y1):
        even = (y - y0) % 2 == 0
        if y == y0 + 1:
            col = C("steel", 3)
        elif even:
            col = C("steel", 6) if y < (y0 + y1) // 2 else C("steel", 5)
        else:
            col = C("steel", 4) if y < (y0 + y1) // 2 else C("ibushi", 4)
        cv.hline(x0 + 1, x1 - 1, y, col)
        # Side guide track highlight
        cv.px(x0 + 1, y, C("steel", 5) if even else C("steel", 3))
        cv.px(x1 - 1, y, C("ibushi", 3))
    if bar_latch and y1 - y0 >= 6:
        ly = y1 - 2
        cv.hline(x0 + 2, x1 - 2, ly, C("yellow", 4))
        cv.px((x0 + x1) // 2, ly, C("red", 4))
        cv.hline(x0 + 2, x1 - 2, y1 - 1, C("steel", 2))


# =============================================================================
# 1. mc-ogv2-veh-bus-a.png — 128x48 (8x3)
# Classic Cream-White & Cobalt-Blue Metropolitan Transit Bus (East-facing 3/4)
# =============================================================================
def gen_bus_a() -> None:
    cv = Canvas(128, 48)
    cv.draw_shadow(4, 125, 40, 45)

    # Far-side undercarriage & far wheels peeking slightly behind chassis
    cv.rect(12, 37, 114, 40, C("kuro", 0))

    # --- 1A. BROAD 3/4 ROOF DECK (y=4..17, 14px tall = 36% of vehicle height!) ---
    for y in range(4, 18):
        x0 = 6 - min(2, (y - 4) // 4)
        x1 = 112 + min(5, (y - 4) // 2)
        if y == 4:
            cv.hline(x0 + 1, x1 - 1, y, C("blue", 0))          # Far roof silhouette
        elif y == 5:
            cv.hline(x0, x1, y, C("blue", 4))                  # Far cobalt roof cant-rail
        elif y == 6:
            cv.hline(x0, x1, y, C("white", 6))                 # Sunlit far roof bevel
        elif 7 <= y <= 15:
            base = C("cream", 6) if y <= 10 else C("cream", 5)
            cv.hline(x0, x1, y, base)
            # Transverse roof panel ribs across 3/4 deck
            for rx in (20, 47, 64, 92, 108):
                sx = rx + (y - 7) // 4
                cv.px(sx, y, C("cream", 3))
                cv.px(sx + 1, y, C("white", 6))
        elif y == 16:
            cv.hline(x0, x1, y, C("white", 6))                 # Bright near roof shoulder!
        elif y == 17:
            cv.hline(x0, x1, y, C("blue", 4))                  # Near cobalt roof cornice

        # Left/rear rounded 3/4 roof corner bevel
        if 5 <= y <= 16:
            cv.px(x0, y, C("coolwhite", 1) if 7 <= y <= 15 else C("blue", 1))

    # Rooftop Equipment seated INSIDE roof plane (y=6..14)
    draw_roof_escape_hatch(cv, 11, 8, 17, 13)
    draw_roof_hvac_pod(
        cv, 24, 6, 44, 13, fans=2,
        body_hi=C("white", 6), body_mid=C("coolwhite", 4), body_dk=C("cream", 2),
    )
    draw_roof_escape_hatch(cv, 51, 8, 57, 13)
    draw_roof_hvac_pod(
        cv, 68, 6, 90, 13, fans=3,
        body_hi=C("white", 6), body_mid=C("coolwhite", 4), body_dk=C("cream", 2),
    )
    # Compact transit radio antenna dome near front roof
    cv.rect(97, 8, 101, 11, C("white", 5))
    cv.hline(97, 101, 8, C("white", 6))
    cv.hline(98, 102, 12, C("cream", 3))

    # --- 1B. 3/4 ANGLED FRONT CAB BROW, AMBER LED HEADER & WIDE WINDSHIELD ---
    # Amber LED route destination box spanning 3/4 front brow (x=112..121, y=6..11)
    for y in range(6, 12):
        lx0 = 112 + (y - 6) // 2
        lx1 = 118 + (y - 6) // 2
        cv.hline(lx0, lx1, y, C("kuro", 0))
    # Glowing amber route number "402" + destination bars
    cv.hline(113, 115, 8, C("yellow", 5))
    cv.hline(117, 119, 8, C("orange", 4))
    cv.hline(114, 119, 9, C("orange", 5))
    cv.px(115, 9, C("kuro", 0))

    # Sloped 3/4 Panoramic Windshield (x=111..123, y=11..27)
    for y in range(11, 28):
        wx_l = 111 + (y - 11) // 3
        wx_r = 118 + min(6, (y - 10) // 2)
        cv.glass_scan(wx_l, wx_r, y, phase=2)
        cv.px(wx_l - 1, y, C("kuro", 0))   # Near A-pillar
        cv.px(wx_r, y, C("kuro", 0))       # Far A-pillar
        # Center split-windshield gasket
        if 12 <= y <= 26:
            cv.px((wx_l + wx_r) // 2, y, C("glass", 0))
    # Dual windshield wipers parked along bottom cowl
    cv.line(116, 27, 120, 25, C("kuro", 0))
    cv.line(119, 27, 123, 25, C("kuro", 0))

    # Commercial transit side mirrors (far-right overhead arm + near-left arm)
    cv.hline(119, 124, 13, C("kuro", 1))
    cv.hline(121, 124, 17, C("kuro", 2))
    cv.rect(124, 14, 125, 18, C("kuro", 0))
    cv.px(124, 15, C("steel", 4))
    cv.hline(110, 112, 19, C("kuro", 1))
    cv.rect(110, 20, 111, 24, C("kuro", 0))
    cv.px(110, 21, C("orange", 4))

    # --- 1C. SOUTH-FACING SIDE BODY, RECESSED WINDOWS & FOLDING DOORS (y=18..39) ---
    for y in range(18, 40):
        x_end = 115 if y <= 27 else 124
        for x in range(4, x_end + 1):
            if y <= 27 and x >= 111:
                continue
            if y == 18:
                col = C("cream", 6)
            elif 19 <= y <= 27:
                col = C("cream", 4)            # Window pillar frame
            elif y == 28:
                col = C("cream", 6)            # Crisp cream beltline highlight
            elif y == 29:
                col = C("cream", 5)
            elif y == 30:
                col = C("blue", 4)             # Bright cobalt livery stripe
            elif 31 <= y <= 34:
                col = C("blue", 3)             # Rich metropolitan cobalt body
            elif 35 <= y <= 37:
                col = C("blue", 2)
            elif y == 38:
                col = C("blue", 1)
            else:
                col = C("kuro", 0)
            cv.px(x, y, col)

    # Rear vertical outline & curved bumper
    cv.vline(4, 10, 38, C("blue", 0))
    cv.vline(124, 26, 38, C("blue", 0))

    # Continuous dark recessed window band (x=7..97, y=19..27), interrupted by mid door
    cv.rect(7, 19, 97, 27, C("kuro", 0))
    win_spans = [(8, 20), (22, 35), (37, 52), (69, 82), (84, 96)]
    for wx0, wx1 in win_spans:
        for y in range(20, 27):
            cv.glass_scan(wx0, wx1, y, phase=wx0, dark_tint=(y >= 24))
            # Subtle sliding upper hopper transom bar at y=21
            if y == 21:
                cv.hline(wx0, wx1, y, C("kuro", 1))
        # Subtle warm cream passenger headrest silhouettes inside glass
        for sx in range(wx0 + 2, wx1 - 1, 4):
            cv.px(sx, 25, C("tile", 3))

    # Driver side window (x=109..113, y=19..27) — wait: place driver cab window right behind front door or front door at x=99..109!
    # Mid Bi-Fold Double Transit Door (x=54..66, y=19..38)
    for dx0, dx1 in ((54, 66), (99, 110)):
        cv.rect(dx0, 19, dx1, 38, C("kuro", 0))
        mid = (dx0 + dx1) // 2
        for lx0, lx1 in ((dx0 + 1, mid - 1), (mid + 1, dx1 - 1)):
            cv.rect(lx0, 20, lx1, 36, C("blue", 2))
            cv.hline(lx0, lx1, 20, C("cream", 5))
            # Upper & lower tall door glass panes
            for gy in range(21, 32):
                cv.glass_scan(lx0 + 1, lx1 - 1, gy, phase=lx0)
            # Yellow interior boarding handrail visible through lower glass
            cv.hline(lx0 + 1, lx1 - 1, 29, C("yellow", 4))
            cv.rect(lx0 + 1, 33, lx1 - 1, 35, C("glass", 1))
        # Stepwell threshold & overhead amber door light
        cv.hline(dx0 + 1, dx1 - 1, 37, C("steel", 4))
        cv.hline(mid - 1, mid + 1, 18, C("orange", 4))

    # Rear engine louvers, tail-light stack & side amber reflectors
    cv.rect(7, 31, 16, 36, C("blue", 1))
    for ly in (32, 34, 36):
        cv.hline(8, 15, ly, C("kuro", 1))
    # Vertical rear tail-lamps on left edge
    cv.vline(5, 28, 30, C("orange", 4))
    cv.vline(5, 31, 34, C("red", 4))
    cv.px(5, 35, C("white", 5))
    # Side panel seams & amber marker pips
    for px_s in (21, 36, 53, 67, 83, 98):
        cv.vline(px_s, 28, 38, C("blue", 1))
    for mx in (19, 46, 75, 113):
        cv.hline(mx, mx + 1, 35, C("orange", 4))

    # --- 1D. 3/4 EAST FRONT CAB FASCIA (x=115..124, y=28..39) ---
    cv.hline(115, 123, 28, C("cream", 6))
    cv.hline(115, 123, 29, C("cream", 5))
    # Dark radiator grille + silver transit badge in center of 3/4 front face
    cv.rect(118, 31, 122, 35, C("kuro", 1))
    cv.hline(119, 121, 32, C("steel", 4))
    cv.px(120, 33, C("white", 6))
    # Near-front headlight cluster (x=115..117, y=32..34) + Far-front headlight (x=123..124, y=31..33)
    cv.rect(115, 32, 117, 34, C("kuro", 0))
    cv.hline(116, 117, 32, C("white", 6))
    cv.px(115, 33, C("orange", 4))
    cv.px(116, 33, C("glass", 6))
    cv.rect(123, 31, 124, 33, C("white", 6))
    cv.px(124, 33, C("orange", 4))
    # Heavy wrap-around dark-slate front & rear bumpers
    cv.rect(114, 36, 125, 39, C("kuro", 2))
    cv.hline(114, 125, 36, C("steel", 4))
    cv.hline(114, 125, 39, C("kuro", 0))
    cv.rect(3, 36, 8, 39, C("kuro", 2))
    cv.hline(3, 8, 36, C("steel", 3))

    # Commercial transit wheels
    cv.draw_heavy_wheel(29, 38, rx=6, ry=5, dual_hub=True, arch_trim=C("cream", 5))
    cv.draw_heavy_wheel(89, 38, rx=6, ry=5, dual_hub=False, arch_trim=C("cream", 5))

    cv.save(OUT_DIR / "mc-ogv2-veh-bus-a.png")


# =============================================================================
# 2. mc-ogv2-veh-bus-c.png — 128x48 (8x3)
# Emerald-Green & Crisp White Urban Express/Shuttle Bus (Distinct HVAC & Livery)
# =============================================================================
def gen_bus_c() -> None:
    cv = Canvas(128, 48)
    cv.draw_shadow(4, 125, 40, 45)
    cv.rect(12, 37, 114, 40, C("kuro", 0))

    # --- 2A. BROAD 3/4 ROOF DECK (y=4..17, 14px tall = 36% of vehicle height!) ---
    for y in range(4, 18):
        x0 = 6 - min(2, (y - 4) // 4)
        x1 = 112 + min(5, (y - 4) // 2)
        if y == 4:
            cv.hline(x0 + 1, x1 - 1, y, C("green", 0))
        elif y in (5, 6):
            cv.hline(x0, x1, y, C("green", 4) if y == 5 else C("green", 3))  # Emerald outer roof rail
        elif 7 <= y <= 14:
            cv.hline(x0, x1, y, C("coolwhite", 5) if y <= 10 else C("coolwhite", 4))
            for rx in (18, 32, 82, 98):
                sx = rx + (y - 7) // 4
                cv.px(sx, y, C("coolwhite", 2))
                cv.px(sx + 1, y, C("white", 6))
        elif y == 15:
            cv.hline(x0, x1, y, C("white", 6))
        elif y == 16:
            cv.hline(x0, x1, y, C("green", 4))   # Crisp sunlit emerald roof shoulder
        elif y == 17:
            cv.hline(x0, x1, y, C("green", 2))
        if 5 <= y <= 16:
            cv.px(x0, y, C("green", 1))

    # Distinct Rooftop Layout: Elongated Hybrid/CNG Battery + Twin-Pod Shroud (x=34..78, y=5..13)
    cv.hline(35, 79, 14, C("coolwhite", 2))
    cv.rect(34, 5, 78, 13, C("white", 5))
    cv.hline(34, 78, 5, C("white", 6))
    cv.hline(34, 78, 13, C("coolwhite", 2))
    cv.rect(35, 6, 46, 12, C("teal", 3))       # Green-tech hybrid module accent cap!
    cv.hline(35, 46, 6, C("teal", 5))
    # Louvered condenser section on right half of pod (x=49..76)
    draw_roof_hvac_pod(
        cv, 49, 6, 76, 12, fans=3,
        body_hi=C("white", 6), body_mid=C("coolwhite", 4), body_dk=C("coolwhite", 1),
    )
    # Rear & Front Roof Escape Hatches (distinct positions from bus-a!)
    draw_roof_escape_hatch(cv, 14, 8, 21, 13)
    draw_roof_escape_hatch(cv, 86, 8, 93, 13)
    # Front telemetry fin
    cv.rect(101, 7, 105, 11, C("green", 3))
    cv.hline(101, 104, 7, C("green", 5))

    # --- 2B. 3/4 CAB BROW (EMERALD LED ROUTE HEADER) & PANORAMIC WINDSHIELD ---
    for y in range(6, 12):
        lx0 = 112 + (y - 6) // 2
        lx1 = 118 + (y - 6) // 2
        cv.hline(lx0, lx1, y, C("kuro", 0))
    # Crisp green & yellow LED eco-shuttle route sign
    cv.hline(113, 115, 8, C("green", 5))
    cv.hline(117, 119, 8, C("yellow", 5))
    cv.hline(114, 119, 9, C("green", 4))

    for y in range(11, 28):
        wx_l = 111 + (y - 11) // 3
        wx_r = 118 + min(6, (y - 10) // 2)
        cv.glass_scan(wx_l, wx_r, y, phase=6)
        cv.px(wx_l - 1, y, C("kuro", 0))
        cv.px(wx_r, y, C("kuro", 0))
    cv.line(116, 27, 120, 25, C("kuro", 0))
    cv.line(119, 27, 123, 25, C("kuro", 0))

    # White/emerald transit mirrors
    cv.hline(119, 124, 13, C("kuro", 1))
    cv.hline(121, 124, 17, C("kuro", 2))
    cv.rect(124, 14, 125, 18, C("green", 3))
    cv.px(124, 14, C("white", 6))
    cv.hline(110, 112, 19, C("kuro", 1))
    cv.rect(110, 20, 111, 24, C("green", 3))
    cv.px(110, 20, C("white", 6))

    # --- 2C. SOUTH-FACING SIDE IN CRISP WHITE & EMERALD DIAGONAL EXPRESS LIVERY ---
    for y in range(18, 40):
        x_end = 115 if y <= 27 else 124
        for x in range(4, x_end + 1):
            if y <= 27 and x >= 111:
                continue
            # Diagonal emerald rear speed-sweep up to roof corner (x < 24 + (40 - y)//2)
            rear_sweep = x <= (16 + (y - 18) // 2)
            if y == 18:
                col = C("white", 6) if not rear_sweep else C("green", 4)
            elif 19 <= y <= 27:
                col = C("kuro", 1) if not rear_sweep else C("green", 3)
            elif 28 <= y <= 30:
                if rear_sweep:
                    col = C("green", 3)
                elif y == 28:
                    col = C("white", 6)
                elif y == 29:
                    col = C("coolwhite", 5)
                else:
                    col = C("teal", 4)         # Mint/teal express trim band!
            elif 31 <= y <= 34:
                col = C("green", 3)            # Rich emerald urban livery
            elif 35 <= y <= 37:
                col = C("green", 2)
            elif y == 38:
                col = C("green", 1)
            else:
                col = C("kuro", 0)
            cv.px(x, y, col)

    # Diagonal white-and-mint graphic slash separating rear emerald sweep (x=14..26)
    for y in range(18, 35):
        sx = 16 + (y - 18) // 2
        cv.px(sx, y, C("white", 6))
        cv.px(sx + 1, y, C("green", 5))

    cv.vline(4, 10, 38, C("green", 0))
    cv.vline(124, 26, 38, C("green", 0))

    # Flush frameless dark-tinted modern shuttle windows (x=19..97, y=19..27)
    cv.rect(19, 19, 97, 27, C("kuro", 0))
    for wx0, wx1 in ((20, 34), (36, 50), (67, 81), (83, 96)):
        for y in range(20, 27):
            cv.glass_scan(wx0, wx1, y, phase=wx0 + 3, dark_tint=(y >= 25))
        # Brushed silver upper vent bar
        cv.hline(wx0, wx1, 20, C("steel", 5))
        for sx in range(wx0 + 3, wx1 - 1, 4):
            cv.px(sx, 25, C("teal", 3))

    # Plug-Slide Double Transit Doors (Mid x=52..65, Front x=99..110)
    for dx0, dx1 in ((52, 65), (99, 110)):
        cv.rect(dx0, 19, dx1, 38, C("kuro", 0))
        mid = (dx0 + dx1) // 2
        for lx0, lx1 in ((dx0 + 1, mid - 1), (mid + 1, dx1 - 1)):
            cv.rect(lx0, 20, lx1, 36, C("coolwhite", 5))
            cv.rect(lx0, 31, lx1, 36, C("green", 2))
            for gy in range(21, 30):
                cv.glass_scan(lx0 + 1, lx1 - 1, gy, phase=lx0 + 4)
            cv.hline(lx0 + 1, lx1 - 1, 30, C("teal", 4))
            cv.rect(lx0 + 1, 32, lx1 - 1, 35, C("glass", 1))
        cv.hline(dx0 + 1, dx1 - 1, 37, C("yellow", 4))   # High-vis yellow boarding step edge!

    # Rear engine vents & LED tail cluster
    for ly in (23, 25, 32, 34):
        cv.hline(7, 13, ly, C("green", 1))
    cv.vline(5, 27, 29, C("orange", 4))
    cv.vline(5, 30, 33, C("red", 4))
    cv.px(5, 34, C("white", 6))
    for mx in (28, 45, 75, 113):
        cv.hline(mx, mx + 1, 35, C("orange", 4))

    # --- 2D. 3/4 EAST FRONT FASCIA (x=115..124, y=28..39) ---
    cv.hline(115, 123, 28, C("white", 6))
    cv.hline(115, 123, 29, C("coolwhite", 5))
    cv.hline(115, 123, 30, C("teal", 4))
    cv.rect(118, 31, 122, 35, C("green", 1))
    cv.hline(119, 121, 32, C("white", 6))      # Shuttle emblem bar
    # Modern angled LED headlights (near + far)
    cv.rect(115, 32, 117, 34, C("kuro", 0))
    cv.hline(115, 117, 32, C("glass", 6))
    cv.px(116, 33, C("white", 6))
    cv.px(115, 34, C("orange", 4))
    cv.rect(123, 31, 124, 33, C("glass", 6))
    cv.px(124, 33, C("orange", 4))
    # Crisp white/slate bumper
    cv.rect(114, 36, 125, 39, C("kuro", 2))
    cv.hline(114, 125, 36, C("coolwhite", 4))
    cv.hline(114, 125, 39, C("kuro", 0))
    cv.rect(3, 36, 8, 39, C("kuro", 2))

    # Dual rear shuttle wheels + front steer wheel (distinct 3-axle city coach look!)
    cv.draw_heavy_wheel(24, 38, rx=5, ry=5, dual_hub=True, arch_trim=C("white", 5))
    cv.draw_heavy_wheel(36, 38, rx=5, ry=5, dual_hub=False, arch_trim=C("white", 5))
    cv.draw_heavy_wheel(89, 38, rx=6, ry=5, dual_hub=False, arch_trim=C("white", 5))

    cv.save(OUT_DIR / "mc-ogv2-veh-bus-c.png")


# =============================================================================
# 3. mc-ogv2-veh-firetruck-a.png — 112x48 (7x3)
# Heavy Urban Crimson Pumper Fire Engine (Roof Ladder, Deck Cannon, Pump Panel)
# =============================================================================
def gen_firetruck_a() -> None:
    cv = Canvas(112, 48)
    cv.draw_shadow(4, 110, 40, 45)
    cv.rect(10, 37, 102, 40, C("kuro", 0))

    # --- 3A. BROAD 3/4 ROOF PLANES (y=5..18, 14px tall = 36% of height!) ---
    # Pumper Apparatus Diamond-Plate Roof Deck (x=5..68, y=6..18)
    for y in range(6, 19):
        x0 = 5
        x1 = 68
        if y == 6:
            cv.hline(x0, x1, y, C("maple", 0))
        elif y == 7:
            cv.hline(x0, x1, y, C("white", 6))          # White-trimmed far upper rail!
        elif 8 <= y <= 16:
            for x in range(x0, x1 + 1):
                # Brushed aluminium diamond-plate deck with dark hose-bed center
                if 11 <= y <= 14 and 9 <= x <= 53:
                    col = C("kuro", 2) if (x + y) % 2 == 0 else C("kuro", 1)
                else:
                    col = C("steel", 5) if (x + y) % 3 == 0 else C("steel", 4)
                cv.px(x, y, col)
        elif y == 17:
            cv.hline(x0, x1, y, C("white", 6))          # Crisp white-trimmed near roof rail!
        elif y == 18:
            cv.hline(x0, x1, y, C("red", 4))
        cv.px(x0, y, C("maple", 1))

    # Stowed Full-Length Silver Extension Ladder on 3/4 Roof Deck (x=8..54, y=9..15)
    cv.hline(8, 54, 15, C("kuro", 0))                   # Drop shadow on roof deck
    cv.hline(8, 54, 9, C("white", 6))                   # Far ladder rail
    cv.hline(8, 54, 10, C("steel", 5))
    cv.hline(8, 54, 13, C("steel", 5))
    cv.hline(8, 54, 14, C("white", 6))                  # Near ladder rail
    for rx in range(10, 53, 4):
        cv.vline(rx, 10, 13, C("steel", 6))
        cv.vline(rx + 1, 10, 13, C("kuro", 1))
    # High-vis orange safety end-caps on ladder tips
    cv.vline(8, 9, 14, C("orange", 4))
    cv.vline(54, 9, 14, C("orange", 4))
    # Hard black suction hose with brass couplings alongside ladder (y=7..8)
    cv.hline(10, 50, 8, C("kuro", 1))
    for cx_h in (16, 28, 40):
        cv.px(cx_h, 8, C("yellow", 4))

    # Rooftop Deck Gun / Water Cannon Monitor Turret above Pump House (x=57..68, y=3..13)
    cv.oval(61, 11, 3.5, 2.2, C("kuro", 1))
    cv.rect(59, 6, 63, 11, C("steel", 4))
    cv.vline(60, 6, 10, C("steel", 6))
    cv.hline(58, 60, 8, C("red", 4))                    # Red elevation handwheel
    cv.line(61, 6, 68, 4, C("steel", 6))                # Silver water cannon barrel aiming forward-right!
    cv.line(61, 7, 68, 5, C("steel", 3))
    cv.vline(68, 3, 5, C("yellow", 4))                  # Brass fog nozzle tip!

    # Raised White-Over-Crimson Crew Cab 3/4 Roof Deck (x=70..100, y=5..17)
    for y in range(5, 18):
        cx0 = 70
        cx1 = 96 + (y - 5) // 3
        if y == 5:
            cv.hline(cx0, cx1, y, C("coolwhite", 1))
        elif y == 6:
            cv.hline(cx0, cx1, y, C("white", 6))
        elif 7 <= y <= 15:
            cv.hline(cx0, cx1, y, C("white", 5) if y <= 11 else C("coolwhite", 4))
        elif y == 16:
            cv.hline(cx0, cx1, y, C("white", 6))
        elif y == 17:
            cv.hline(cx0, cx1, y, C("red", 4))
        cv.px(cx0, y, C("kuro", 1))

    # Crew Cab Rooftop AC Unit (x=74..85, y=7..13) & Chrome Air Horns
    draw_roof_hvac_pod(
        cv, 74, 7, 85, 13, fans=2,
        body_hi=C("white", 6), body_mid=C("coolwhite", 4), body_dk=C("coolwhite", 2),
    )
    cv.hline(87, 92, 6, C("steel", 6))                  # Far chrome air horn
    cv.hline(87, 92, 15, C("steel", 6))                 # Near chrome air horn

    # Full-Width Red/Blue Flashing Cab Lightbar spanning 3/4 roof width (x=92..98, y=3..16)
    cv.rect(92, 3, 97, 16, C("kuro", 0))
    cv.rect(93, 3, 96, 7, C("red", 4))                  # Far strobe pod: bright red
    cv.px(94, 4, C("red", 5))
    cv.px(95, 5, C("white", 6))
    cv.rect(93, 8, 96, 10, C("white", 6))               # Center white clear takedown LED
    cv.rect(93, 11, 97, 15, C("blue", 4))               # Near strobe pod: police/fire cobalt-blue!
    cv.px(95, 12, C("blue", 5))
    cv.px(94, 13, C("glass", 6))

    # --- 3B. CREW CAB 3/4 SLOPED WINDSHIELD & SIDE WINDOWS (x=70..107, y=9..26) ---
    for y in range(9, 25):
        wx_l = 96 + (y - 9) // 3
        wx_r = 100 + min(6, (y - 8) // 2)
        cv.glass_scan(wx_l, wx_r, y, phase=1)
        cv.px(wx_l - 1, y, C("kuro", 0))
        cv.px(wx_r, y, C("kuro", 0))
    cv.line(100, 24, 104, 22, C("kuro", 0))

    # Side mirrors (chrome fire-engine west-coast brackets)
    cv.rect(96, 18, 97, 23, C("steel", 5))
    cv.hline(102, 106, 12, C("steel", 4))
    cv.hline(104, 106, 17, C("steel", 3))
    cv.rect(106, 12, 107, 17, C("steel", 5))

    # --- 3C. CRIMSON BODY, PUMP HOUSE, ROLL-UP COMPARTMENTS & CREW CAB (y=18..39) ---
    for y in range(18, 40):
        for x in range(5, 107):
            if y <= 24 and x >= 96:
                continue
            # Gap between pumper body (x<=57), pump house (58..68), and crew cab (x>=70)
            if x == 69:
                col = C("kuro", 0)
            elif 27 <= y <= 29 and x >= 70:
                # Crisp white reflective stripe across crew cab!
                col = C("white", 6) if y == 27 else C("white", 5)
            elif y <= 22:
                col = C("red", 3)
            elif y <= 31:
                col = C("red", 3) if y <= 27 else C("red", 2)
            elif y <= 36:
                col = C("maple", 3) if y <= 34 else C("maple", 2)
            elif y <= 38:
                col = C("steel", 4)   # Diamond-plate lower rub rail
            else:
                col = C("kuro", 0)
            cv.px(x, y, col)

    cv.vline(5, 7, 38, C("maple", 0))

    # Crew cab side windows (Rear crew door x=72..81, Driver door x=84..94, y=18..25)
    for wx0, wx1 in ((72, 81), (84, 94)):
        cv.rect(wx0, 18, wx1, 25, C("kuro", 0))
        for y in range(19, 25):
            cv.glass_scan(wx0 + 1, wx1 - 1, y, phase=wx0)
        cv.vline(wx1 + 1, 18, 37, C("maple", 1))
        cv.hline(wx0 + 1, wx0 + 3, 30, C("steel", 5))   # Chrome paddle door handle

    # Mid-Ship Recessed Pump Control Panel & Gauges (x=58..68, y=19..37)
    cv.rect(58, 19, 68, 37, C("kuro", 1))
    cv.box(58, 19, 68, 37, C("steel", 3))
    # Pressure gauges (white, green, red, yellow dials)
    cv.px(60, 21, C("white", 6))
    cv.px(62, 21, C("green", 4))
    cv.px(64, 21, C("yellow", 4))
    cv.px(66, 21, C("red", 4))
    # Crosslay pre-connected yellow/orange fire hose folds at top of pump panel (y=18..19)
    cv.hline(59, 67, 19, C("yellow", 4))
    cv.hline(59, 67, 20, C("orange", 4))
    # Large chrome master intake & color-coded discharge valves
    cv.rect(60, 29, 63, 32, C("steel", 5))
    cv.px(61, 30, C("red", 3))
    cv.px(65, 26, C("blue", 4))
    cv.px(65, 29, C("yellow", 4))
    cv.hline(60, 66, 35, C("steel", 4))

    # 3 Brushed-Silver Roll-Up Equipment Compartments (left, high-center over tandem wheels, right)
    draw_rollup_compartment(cv, 7, 20, 15, 35)
    draw_rollup_compartment(cv, 17, 20, 38, 31)         # High compartment above tandem axles
    draw_rollup_compartment(cv, 40, 20, 56, 35)

    # Rear chevron hazard strip & tail lights on left edge
    for ry in range(20, 36, 2):
        cv.px(6, ry, C("yellow", 4))
        cv.px(6, ry + 1, C("red", 4))

    # --- 3D. 3/4 FRONT GRILLE, HEADLIGHTS & EXTENDED CHROME BUMPER (x=99..110, y=25..39) ---
    cv.rect(101, 26, 105, 33, C("steel", 5))            # Wide chrome radiator grille
    for gy in (27, 29, 31, 32):
        cv.hline(102, 104, gy, C("kuro", 1))
    cv.px(102, 28, C("red", 4))                         # Grille red strobe
    cv.px(104, 28, C("blue", 4))                        # Grille blue strobe
    # Near + Far Dual Stacked Fire Engine Headlights
    cv.rect(98, 29, 100, 33, C("steel", 5))
    cv.hline(99, 100, 30, C("white", 6))
    cv.hline(99, 100, 32, C("orange", 4))
    cv.rect(106, 28, 107, 32, C("white", 6))
    cv.px(106, 31, C("orange", 4))
    # Extended Heavy Chrome Front Bumper with Federal Q-Siren & Hose Tray (x=100..110, y=34..39)
    cv.rect(100, 34, 110, 39, C("steel", 5))
    cv.hline(100, 110, 34, C("white", 6))               # Top deck of extended bumper!
    cv.hline(100, 110, 38, C("steel", 2))
    cv.hline(100, 110, 39, C("kuro", 0))
    cv.rect(107, 33, 109, 35, C("yellow", 4))           # Brass/chrome Q-siren bell on bumper

    # Dual Rear Tandem Axles + Front Steer Axle
    cv.draw_heavy_wheel(21, 38, rx=5, ry=5, dual_hub=True, arch_trim=C("steel", 5))
    cv.draw_heavy_wheel(33, 38, rx=5, ry=5, dual_hub=True, arch_trim=C("steel", 5))
    cv.draw_heavy_wheel(86, 38, rx=5, ry=5, dual_hub=False, arch_trim=C("steel", 5))

    cv.save(OUT_DIR / "mc-ogv2-veh-firetruck-a.png")


# =============================================================================
# 4. mc-ogv2-veh-firetruck-b.png — 112x48 (7x3)
# Aerial Ladder / Rescue Truck (3/4 Telescoping Boom, Outriggers, Amber Chevron)
# =============================================================================
def gen_firetruck_b() -> None:
    cv = Canvas(112, 48)
    cv.draw_shadow(4, 110, 40, 45)
    cv.rect(10, 37, 102, 40, C("kuro", 0))

    # --- 4A. BROAD 3/4 APPARATUS & LOW-PROFILE CAB ROOF DECK (y=7..19, 13px tall) ---
    # Rear/Mid Aerial Deck (x=5..71, y=7..19) + Forward Crew Cab Roof (x=72..101, y=8..19)
    for y in range(7, 20):
        for x in range(5, 102):
            if x >= 72 and y == 7:
                continue
            if y == 7 or (x >= 72 and y == 8):
                col = C("maple", 0)
            elif y == 8 or (x >= 72 and y == 9):
                col = C("steel", 6) if x < 72 else C("red", 5)
            elif y == 18:
                col = C("white", 6) if x < 72 else C("red", 5)
            elif y == 19:
                col = C("red", 3)
            else:
                if x < 71:
                    col = C("ibushi", 5) if (x + y) % 2 == 0 else C("ibushi", 4)
                elif x == 71:
                    col = C("kuro", 1)
                else:
                    col = C("red", 4) if y <= 13 else C("red", 3)
            cv.px(x, y, col)

    # 3/4 Circular Aerial Turntable Pedestal on Rear Roof Deck (x=11..27, y=9..17)
    cv.oval(19, 13.5, 8.0, 4.2, C("kuro", 1))
    cv.oval(19, 13.0, 7.2, 3.6, C("steel", 4))
    cv.oval(19, 12.6, 5.2, 2.5, C("steel", 6))

    # Twin Corner Emergency Beacons (Rear Deck + Front Cab Corners)
    for bx, by in ((6, 6), (6, 16), (95, 7), (95, 16)):
        cv.rect(bx, by, bx + 2, by + 2, C("kuro", 0))
        cv.px(bx + 1, by, C("red", 5) if by < 12 else C("orange", 5))
        cv.px(bx + 1, by + 1, C("red", 4) if by < 12 else C("yellow", 5))

    # --- 4B. PROMINENT STOWED SILVER TELESCOPING AERIAL BOOM ALONG 3/4 ROOF (x=14..107, y=2..13) ---
    # Drop shadow cast by elevated boom onto the cab & apparatus roof deck below!
    cv.hline(18, 100, 14, C("kuro", 1))
    # Hydraulic elevation cylinders angling from turntable up into boom cradle
    cv.line(23, 14, 38, 9, C("steel", 3))
    cv.line(24, 14, 39, 9, C("yellow", 4))

    # Nested 3D Silver Box-Truss Aerial Ladder Boom (y=3..11)
    # Far top rail (y=3..4), recessed truss walkway floor (y=5..8), near truss side wall (y=9..11)
    cv.hline(14, 99, 3, C("steel", 3))
    cv.hline(14, 100, 4, C("white", 6))                 # Gleaming top-far boom chord!
    cv.rect(14, 5, 100, 8, C("steel", 4))               # Inner telescoping ladder rungs visible from 3/4 above!
    for rx in range(16, 99, 4):
        cv.vline(rx, 5, 8, C("steel", 6))
        cv.vline(rx + 1, 5, 8, C("kuro", 2))
    # Near-side truss girder wall with diagonal Warren truss struts (y=9..11)
    cv.hline(14, 100, 9, C("white", 6))                 # Bright near boom top chord!
    cv.hline(14, 100, 10, C("steel", 5))
    cv.hline(14, 100, 11, C("steel", 2))
    for tx in range(16, 96, 6):
        cv.line(tx, 9, tx + 3, 11, C("steel", 6))
        cv.line(tx + 3, 11, tx + 6, 9, C("steel", 3))
    # Telescoping section collars in crimson/amber
    for cx_b in (44, 72):
        cv.vline(cx_b, 4, 11, C("red", 4))
    # Front Aerial Rescue Tip / Nozzle Cradle overhanging front cab brow (x=100..107, y=3..11)
    cv.rect(100, 3, 107, 11, C("orange", 4))
    cv.rect(101, 4, 106, 9, C("steel", 5))
    cv.hline(100, 107, 3, C("yellow", 5))
    cv.vline(107, 4, 10, C("white", 6))                 # High-vis white/amber tip bumper!
    cv.px(105, 7, C("red", 4))

    # --- 4C. LOW-PROFILE CREW CAB WINDSHIELD, CHEVRON BODY, LOCKERS & OUTRIGGERS ---
    for y in range(11, 26):
        wx_l = 97 + (y - 11) // 3
        wx_r = 101 + min(6, (y - 10) // 2)
        cv.glass_scan(wx_l, wx_r, y, phase=4)
        cv.px(wx_l - 1, y, C("kuro", 0))
        cv.px(wx_r, y, C("kuro", 0))
    cv.rect(97, 19, 98, 24, C("steel", 5))
    cv.hline(104, 107, 14, C("steel", 4))
    cv.hline(105, 107, 18, C("steel", 3))
    cv.rect(107, 14, 108, 18, C("steel", 5))

    # Crimson Body + High-Visibility Amber/White Diagonal Chevron Safety Stripe (y=20..39)
    for y in range(20, 40):
        for x in range(5, 108):
            if y <= 25 and x >= 97:
                continue
            if x == 71:
                col = C("kuro", 0)
            elif 30 <= y <= 33:
                # High-visibility Amber / White diagonal safety chevron band!
                band = ((x + y) // 3) % 3
                if band == 0:
                    col = C("yellow", 5)
                elif band == 1:
                    col = C("orange", 4)
                else:
                    col = C("white", 6)
            elif y == 29 or y == 34:
                col = C("maple", 0)
            elif y <= 28:
                col = C("red", 3)
            elif y <= 37:
                col = C("maple", 3) if y == 35 else C("maple", 2)
            elif y == 38:
                col = C("steel", 4)
            else:
                col = C("kuro", 0)
            cv.px(x, y, col)

    cv.vline(5, 8, 38, C("maple", 0))

    # Cab side windows (x=74..83, x=86..95, y=20..26)
    for wx0, wx1 in ((74, 83), (86, 95)):
        cv.rect(wx0, 20, wx1, 26, C("kuro", 0))
        for y in range(21, 26):
            cv.glass_scan(wx0 + 1, wx1 - 1, y, phase=wx0 + 2)
        cv.hline(wx0 + 1, wx0 + 3, 28, C("steel", 5))

    # Heavy Hydraulic Stabilizer Outrigger Jack Housings (Rear x=7..12, Mid x=64..69, y=20..39)
    for ox0, ox1 in ((7, 12), (64, 69)):
        cv.rect(ox0, 20, ox1, 39, C("kuro", 1))
        cv.rect(ox0 + 1, 21, ox1 - 1, 36, C("steel", 4))
        cv.vline(ox0 + 1, 21, 36, C("steel", 6))
        # Yellow/black hazard stripes on stabilizer foot shoe at bottom (y=36..39)
        for sx in range(ox0, ox1 + 1):
            cv.hline(sx, sx, 37, C("yellow", 4) if sx % 2 == 0 else C("kuro", 0))
            cv.hline(sx, sx, 38, C("yellow", 5) if sx % 2 == 0 else C("kuro", 1))
        cv.hline(ox0 - 1, ox1 + 1, 39, C("steel", 3))   # Outrigger ground pad

    # Brushed-Silver Rescue Lockers between outriggers (x=14..62)
    draw_rollup_compartment(cv, 14, 20, 29, 29)
    draw_rollup_compartment(cv, 31, 20, 46, 29)
    draw_rollup_compartment(cv, 48, 20, 62, 35)

    # 3/4 Front Cab Grille, Headlights & Heavy Bumper (x=99..110, y=26..39)
    cv.rect(102, 27, 106, 33, C("kuro", 1))
    cv.hline(103, 105, 28, C("steel", 5))
    cv.hline(103, 105, 30, C("steel", 5))
    cv.hline(103, 105, 32, C("yellow", 4))
    cv.rect(99, 29, 101, 33, C("kuro", 0))
    cv.hline(100, 101, 30, C("white", 6))
    cv.hline(100, 101, 32, C("orange", 4))
    cv.rect(107, 28, 108, 31, C("white", 6))
    cv.rect(100, 35, 110, 39, C("steel", 4))
    cv.hline(100, 110, 35, C("steel", 6))
    cv.hline(100, 110, 39, C("kuro", 0))

    # Tandem Rear Axles + Front Axle
    cv.draw_heavy_wheel(21, 38, rx=5, ry=5, dual_hub=True, arch_trim=C("yellow", 4))
    cv.draw_heavy_wheel(34, 38, rx=5, ry=5, dual_hub=True, arch_trim=C("yellow", 4))
    cv.draw_heavy_wheel(86, 38, rx=5, ry=5, dual_hub=False, arch_trim=C("yellow", 4))

    cv.save(OUT_DIR / "mc-ogv2-veh-firetruck-b.png")


# =============================================================================
# 5. mc-ogv2-veh-firetruck-c.png — 112x48 (7x3)
# Heavy Rescue / Hazmat Fire Tender (Red-and-Cream Livery, Floodlight Mast, Tarp)
# =============================================================================
def gen_firetruck_c() -> None:
    cv = Canvas(112, 48)
    cv.draw_shadow(4, 110, 40, 45)
    cv.rect(10, 37, 102, 40, C("kuro", 0))

    # --- 5A. TALL WALK-IN RESCUE BOX + CAB 3/4 ROOF DECK (y=4..17, 14px tall = 36%!) ---
    # Walk-in Rescue Box Roof (x=4..72, y=4..17)
    for y in range(4, 18):
        x0 = 5 if y in (4, 5) else 4
        x1 = 72
        if y == 4:
            cv.hline(x0, x1, y, C("cream", 1))
        elif y == 5:
            cv.hline(x0, x1, y, C("cream", 6))
        elif 6 <= y <= 15:
            cv.hline(x0, x1, y, C("cream", 5) if y <= 10 else C("cream", 4))
            for rx in (22, 39, 57):
                cv.px(rx, y, C("cream", 2))
        elif y == 16:
            cv.hline(x0, x1, y, C("white", 6))          # Bright cream-white roof shoulder!
        elif y == 17:
            cv.hline(x0, x1, y, C("red", 4))
        cv.px(x0, y, C("cream", 1))

    # 1) High-Vis Orange/Red Hose-Bed Vinyl Tarp Cover laced onto Rear 3/4 Roof (x=8..36, y=6..14)
    cv.hline(9, 37, 15, C("cream", 2))
    cv.rect(8, 6, 36, 14, C("orange", 3))
    cv.hline(8, 36, 6, C("orange", 5))
    cv.hline(8, 36, 14, C("red", 2))
    # Tarp cross-straps & silver bungee grommets along near edge
    for gx in range(10, 35, 5):
        cv.vline(gx, 7, 13, C("orange", 2))
        cv.px(gx, 14, C("steel", 6))

    # 2) Pneumatic Telescoping Rooftop Floodlight Mast Assembly (x=41..58, y=2..12)
    cv.rect(41, 7, 50, 12, C("kuro", 1))                # Mast base housing on roof
    cv.hline(42, 49, 8, C("steel", 4))
    cv.hline(44, 55, 5, C("steel", 6))                  # Telescoping silver boom
    cv.hline(44, 55, 6, C("steel", 3))
    # Twin High-Output Halogen Scene Floodlight Heads raised at (x=54..58, y=2..8)
    cv.rect(54, 2, 58, 8, C("kuro", 0))
    cv.rect(55, 3, 57, 4, C("white", 6))                # Far floodlight lamp!
    cv.rect(55, 6, 57, 7, C("yellow", 5))               # Near floodlight lamp!
    cv.px(58, 3, C("glass", 6))
    cv.px(58, 6, C("white", 6))

    # 3) Stainless Hazmat Roof Coffin Locker (x=60..70, y=6..14)
    cv.rect(60, 6, 70, 14, C("steel", 5))
    cv.hline(60, 70, 6, C("white", 6))
    cv.hline(60, 70, 14, C("steel", 2))

    # Cream-White Cab 3/4 Roof Deck + Beacon Bar (x=74..101, y=5..17)
    for y in range(5, 18):
        cx0 = 74
        cx1 = 96 + (y - 5) // 3
        if y == 5:
            cv.hline(cx0, cx1, y, C("cream", 1))
        elif y in (6, 16):
            cv.hline(cx0, cx1, y, C("white", 6))
        elif y == 17:
            cv.hline(cx0, cx1, y, C("cream", 5))
        else:
            cv.hline(cx0, cx1, y, C("cream", 5) if y <= 11 else C("cream", 4))
        cv.px(cx0, y, C("kuro", 1))

    # Full-Width Red/Amber/White Beacon Bar on Cab Roof (x=92..98, y=3..16)
    cv.rect(92, 3, 97, 16, C("kuro", 0))
    cv.rect(93, 3, 96, 6, C("red", 4))
    cv.px(94, 4, C("red", 5))
    cv.rect(93, 7, 96, 10, C("orange", 5))              # Hazmat amber center strobe!
    cv.px(94, 8, C("yellow", 5))
    cv.rect(93, 11, 97, 15, C("red", 4))
    cv.px(95, 12, C("white", 6))

    # --- 5B. BOLD RED-AND-CREAM TWO-TONE LIVERY, CAB & STAINLESS BAYS (y=18..39) ---
    for y in range(18, 25):
        wx_l = 96 + (y - 10) // 3
        wx_r = 100 + min(6, (y - 9) // 2)
        cv.glass_scan(wx_l, wx_r, y, phase=0)
        cv.px(wx_l - 1, y, C("kuro", 0))
        cv.px(wx_r, y, C("kuro", 0))
    for y in range(10, 18):
        wx_l = 96 + (y - 10) // 3
        wx_r = 100 + min(6, (y - 9) // 2)
        cv.glass_scan(wx_l, wx_r, y, phase=0)
        cv.px(wx_l - 1, y, C("kuro", 0))
        cv.px(wx_r, y, C("kuro", 0))

    for y in range(18, 40):
        for x in range(4, 107):
            if y <= 24 and x >= 96:
                continue
            if x == 73:
                col = C("kuro", 0)
            elif y <= 25:
                # Upper Cream-White Two-Tone Livery!
                col = C("cream", 6) if y == 18 else C("cream", 5)
            elif y == 26:
                # Gold pin-stripe divider between cream top and crimson hull!
                col = C("yellow", 4)
            elif y <= 32:
                col = C("red", 3)
            elif y <= 37:
                col = C("maple", 3) if y <= 35 else C("maple", 2)
            elif y == 38:
                col = C("steel", 5)
            else:
                col = C("kuro", 0)
            cv.px(x, y, col)

    cv.vline(4, 5, 38, C("maple", 0))

    # Crew cab windows (x=76..84, x=86..94, y=18..24) + side mirror
    for wx0, wx1 in ((76, 84), (86, 94)):
        cv.rect(wx0, 18, wx1, 24, C("kuro", 0))
        for y in range(19, 24):
            cv.glass_scan(wx0 + 1, wx1 - 1, y, phase=wx0 + 5)
    cv.rect(96, 18, 97, 23, C("steel", 5))
    cv.hline(102, 106, 13, C("steel", 4))
    cv.hline(104, 106, 17, C("steel", 3))
    cv.rect(106, 13, 107, 17, C("steel", 5))

    # 4 Tall Brushed-Stainless Equipment Bays along Rescue Tender Body
    draw_rollup_compartment(cv, 7, 19, 17, 35)
    draw_rollup_compartment(cv, 19, 19, 32, 30)         # Over single heavy rear wheel
    draw_rollup_compartment(cv, 34, 19, 51, 35)
    draw_rollup_compartment(cv, 53, 19, 70, 35)

    # NFPA 704 4-Color Hazmat Diamond Placard beside cab door (x=77..80, y=28..31)
    cv.px(78, 28, C("red", 4))
    cv.px(77, 29, C("blue", 4))
    cv.px(79, 29, C("yellow", 5))
    cv.px(78, 30, C("white", 6))

    # Quartz scene lights mounted along upper cream rescue wall
    for lx in (11, 42, 61):
        cv.hline(lx, lx + 2, 18, C("glass", 6))

    # --- 5C. BOLD WINCH FRONT BUMPER & 3/4 FRONT FASCIA (x=99..110, y=25..39) ---
    cv.hline(98, 106, 25, C("cream", 5))
    cv.hline(98, 106, 26, C("yellow", 4))
    cv.rect(101, 27, 105, 33, C("steel", 5))
    for gy in (28, 30, 32):
        cv.hline(102, 104, gy, C("kuro", 1))
    cv.rect(98, 28, 100, 32, C("kuro", 0))
    cv.hline(99, 100, 29, C("white", 6))
    cv.hline(99, 100, 31, C("orange", 4))
    cv.rect(106, 28, 107, 31, C("white", 6))
    # Heavy-Duty Rescue Winch Bumper with Red Tow Hooks (x=100..110, y=33..39)
    cv.rect(100, 33, 110, 39, C("kuro", 2))
    cv.hline(100, 110, 33, C("steel", 6))
    cv.rect(104, 34, 108, 37, C("steel", 3))            # Winch roller fairlead
    cv.px(103, 36, C("red", 4))                         # Red tow shackle
    cv.px(109, 36, C("red", 4))
    cv.hline(100, 110, 39, C("kuro", 0))

    # Heavy Single Dual-Hub Rear Axle + Underbody Bottle Compartments + Front Steer Axle
    cv.rect(36, 36, 68, 39, C("kuro", 2))               # Underbody SCBA cylinder skirt boxes
    cv.hline(37, 67, 37, C("steel", 4))
    cv.draw_heavy_wheel(25, 38, rx=6, ry=5, dual_hub=True, arch_trim=C("steel", 6))
    cv.draw_heavy_wheel(86, 38, rx=5, ry=5, dual_hub=False, arch_trim=C("steel", 6))

    cv.save(OUT_DIR / "mc-ogv2-veh-firetruck-c.png")


# =============================================================================
# 6. mc-ogv2-in-r13-jumbo-park-box-truck-e.png — 80x64 (5x4)
# Modern Parcel Delivery Box Truck (Tall Corrugated Box, Broad Roof, Aero Cab)
# =============================================================================
def gen_jumbo_box_truck() -> None:
    cv = Canvas(80, 64)
    cv.draw_shadow(4, 77, 53, 59)

    # Far-side undercarriage chassis frame
    cv.rect(10, 49, 71, 53, C("kuro", 0))

    # --- 6A. BROAD 3/4 CARGO BOX ROOF PLANE (x=4..54, y=5..22 — 18px tall = 35% of height!) ---
    for y in range(5, 23):
        x0 = 5 if y in (5, 6) else 4
        x1 = 54
        if y == 5:
            cv.hline(x0, x1, y, C("coolwhite", 0))      # Far-side roof edge outline
        elif y == 6:
            cv.hline(x0, x1, y, C("white", 6))          # Sunlit far extruded aluminium rail
        elif 7 <= y <= 20:
            # Translucent fiberglass/aluminium sunlit roof deck
            if 11 <= y <= 15:
                base = C("cream", 6)                    # Subtle warm translucent skylight band!
            elif y <= 10:
                base = C("white", 5)
            else:
                base = C("coolwhite", 5)
            cv.hline(x0, x1, y, base)
            # 6 Structural transverse roof bow seams across the 3/4 cargo box top
            for rx in (12, 20, 28, 36, 44, 50):
                cv.px(rx, y, C("coolwhite", 3))
                cv.px(rx + 1, y, C("white", 6))
        elif y == 21:
            cv.hline(x0, x1, y, C("white", 6))          # Razor-sharp near-side aluminium roof rail!
        elif y == 22:
            cv.hline(x0, x1, y, C("steel", 5))          # Extruded drip-rail cornice

        # Cast aluminium corner caps on 4 corners of cargo roof!
        if y in (6, 7, 20, 21):
            cv.hline(4, 6, y, C("steel", 6))
            cv.hline(52, 54, y, C("steel", 6))

    # --- 6B. CORRUGATED WHITE/CREAM CARGO BOX SIDE & REAR ROLL-DOOR SEAM (x=4..54, y=23..49) ---
    for y in range(23, 50):
        for x in range(4, 55):
            if x <= 6:
                # 3/4 Left Rear Roll-Up Door Frame & Corner Post!
                col = C("steel", 4) if x == 5 else C("coolwhite", 2)
            elif 33 <= y <= 38:
                # Modern Express Parcel Cobalt-Blue & Amber Livery Band!
                if y == 33:
                    col = C("orange", 4)
                elif y in (34, 35, 36):
                    col = C("blue", 3) if y <= 35 else C("blue", 2)
                elif y == 37:
                    col = C("blue", 4)
                else:
                    col = C("navy", 1)
            elif y >= 48:
                # Extruded aluminium bottom rub-rail
                col = C("steel", 5) if y == 48 else C("steel", 3)
            else:
                # Crisp vertical corrugated white/cream box ribs every 5px!
                rib = (x - 7) % 5
                if rib == 0:
                    col = C("coolwhite", 3)
                elif rib == 1:
                    col = C("white", 6)
                elif y <= 31:
                    col = C("white", 5)
                else:
                    col = C("coolwhite", 4)
            cv.px(x, y, col)

    # Outlines & rear roll-door details on left edge (x=4..6)
    cv.vline(4, 7, 49, C("coolwhite", 0))
    cv.vline(54, 6, 49, C("coolwhite", 1))
    # Rear upper clearance marker lamp + lower tail/dock bumper
    cv.px(5, 24, C("red", 4))
    cv.px(5, 46, C("red", 4))
    cv.px(6, 36, C("kuro", 1))                          # Rear roll-door side latch pin
    cv.rect(3, 49, 6, 52, C("kuro", 0))                 # Rubber loading-dock bumper block!
    cv.px(53, 24, C("orange", 4))                       # Front-top amber box clearance light

    # Express Parcel Arrow/Box Logo Graphic on Cargo Side (x=15..27, y=28..38)
    cv.rect(15, 28, 24, 36, C("orange", 4))
    cv.rect(16, 29, 23, 35, C("yellow", 5))
    # Forward-pointing cobalt speed chevron inside emblem
    cv.line(18, 30, 21, 32, C("blue", 2))
    cv.line(21, 32, 18, 34, C("blue", 2))
    cv.line(19, 30, 22, 32, C("blue", 3))
    cv.line(22, 32, 19, 34, C("blue", 3))

    # --- 6C. 3/4 AERODYNAMIC CAB ROOF WIND DEFLECTOR & COMPACT COBALT/NAVY CAB (x=55..76) ---
    # Sculpted 3/4 Wind Deflector / Roof Fairing bridging cab roof up to tall cargo box (x=55..67, y=9..24)
    for y in range(9, 25):
        fx0 = 55
        # Curved wedge profile sweeping forward-right from box top down to cab brow
        fx1 = 58 + min(9, (y - 8) * 2 // 3)
        if y == 9:
            cv.hline(fx0, fx1, y, C("navy", 0))
        elif y in (10, 11):
            cv.hline(fx0, fx1, y, C("blue", 5))         # Sunlit top surface of aero fairing!
        elif 12 <= y <= 19:
            cv.hline(fx0, fx1, y, C("blue", 4) if y <= 15 else C("blue", 3))
            # Sculpted aero rib along center of deflector top
            if y == 15:
                cv.hline(fx0 + 1, fx1 - 2, y, C("blue", 5))
        elif y == 20:
            cv.hline(fx0, fx1, y, C("blue", 5))         # Near-side fairing ridge highlight!
        else:
            # Near-side vertical winglet panel of fairing (y=21..24)
            cv.hline(fx0, fx1, y, C("navy", 3) if y <= 22 else C("navy", 2))
        cv.px(fx1, y, C("navy", 1))

    # Wide 3/4 Sloped Cab-Over Windshield (x=65..74, y=20..36)
    for y in range(20, 37):
        wx_l = 65 + (y - 20) // 4
        wx_r = 68 + min(7, (y - 19) // 2)
        cv.glass_scan(wx_l, wx_r, y, phase=3)
        cv.px(wx_l - 1, y, C("navy", 0))
        cv.px(wx_r, y, C("navy", 0))
    # Dual wipers along cowl
    cv.line(68, 36, 72, 34, C("kuro", 0))
    cv.line(71, 36, 75, 34, C("kuro", 0))

    # Commercial cab mirrors (near arm + far-right front crossover mirror!)
    cv.rect(65, 27, 66, 33, C("kuro", 0))
    cv.px(65, 28, C("steel", 4))
    cv.hline(70, 74, 23, C("kuro", 1))
    cv.hline(72, 74, 27, C("kuro", 2))
    cv.rect(74, 23, 75, 27, C("kuro", 0))
    cv.px(74, 24, C("steel", 4))

    # Cobalt-Blue / Navy Cab Body, Side Door Window & 3/4 Front Nose (x=55..76, y=24..51)
    for y in range(24, 52):
        for x in range(55, 76):
            if y <= 36 and x >= 65:
                continue
            if x == 55:
                col = C("kuro", 0)                      # Cab-to-box articulation gap!
            elif y <= 38:
                col = C("blue", 4) if y == 37 else C("blue", 3)
            elif y <= 44:
                col = C("blue", 2) if y <= 41 else C("navy", 3)
            elif y <= 47:
                col = C("navy", 2)
            else:
                col = C("kuro", 2) if y <= 49 else C("kuro", 1)
            cv.px(x, y, col)

    cv.vline(76, 35, 50, C("navy", 0))

    # Cab side window with modern drop-down forward visibility sill (x=57..64, y=25..36)
    for y in range(25, 37):
        sx0 = 59 if y >= 35 else 57
        sx1 = 63 + (1 if y >= 31 else 0)
        cv.hline(sx0, sx1, y, C("kuro", 0))
        if 26 <= y <= 35:
            cv.glass_scan(sx0 + 1, sx1 - 1, y, phase=5)
    # Cab door seam, silver grab handle, amber turn lamp & entry footstep pocket
    cv.vline(57, 25, 48, C("navy", 1))
    cv.vline(65, 37, 48, C("navy", 1))
    cv.hline(58, 60, 39, C("steel", 5))
    cv.hline(62, 63, 44, C("orange", 4))
    cv.rect(57, 48, 61, 50, C("kuro", 0))
    cv.hline(58, 60, 49, C("steel", 4))                 # Non-slip cab boarding step!

    # --- 6D. 3/4 EAST FRONT CAB GRILLE, VERTICAL HEADLIGHTS & BUMPER (x=67..76, y=37..51) ---
    cv.hline(67, 75, 37, C("blue", 5))
    # Dark radiator grille + silver commercial emblem bar
    cv.rect(70, 39, 74, 46, C("kuro", 1))
    cv.hline(71, 73, 40, C("steel", 5))
    cv.px(72, 41, C("white", 6))
    cv.hline(71, 73, 43, C("steel", 3))
    cv.hline(71, 73, 45, C("steel", 3))
    # Vertical Commercial Halogen/LED Headlight Stacks (Near x=67..69, y=41..46 + Far x=75, y=39..44)
    cv.rect(67, 41, 69, 46, C("kuro", 0))
    cv.hline(68, 69, 41, C("orange", 4))                # Top amber turn indicator
    cv.rect(68, 42, 69, 44, C("white", 6))              # Main bright beam
    cv.hline(68, 69, 45, C("glass", 6))                 # Lower fog lamp
    cv.vline(75, 39, 43, C("white", 6))                 # Far-corner headlight stack!
    cv.px(75, 39, C("orange", 4))
    # Heavy Dark-Steel Commercial Front Bumper (x=66..77, y=47..51)
    cv.rect(66, 47, 77, 51, C("kuro", 2))
    cv.hline(66, 77, 47, C("steel", 4))
    cv.hline(66, 77, 51, C("kuro", 0))
    cv.rect(72, 48, 74, 49, C("white", 5))              # Front license plate!

    # Underbody Steel Side-Underrun Guard Rails between axles + Mudflaps (x=28..51, y=50..53)
    cv.hline(28, 51, 50, C("steel", 5))
    cv.hline(28, 51, 52, C("steel", 4))
    cv.vline(31, 49, 52, C("kuro", 2))
    cv.vline(48, 49, 52, C("kuro", 2))
    cv.rect(10, 49, 12, 55, C("kuro", 0))               # Rear rubber mudflap

    # Jumbo 5x4 Commercial Truck Wheels (rx=6, ry=6)
    cv.draw_heavy_wheel(20, 51, rx=6, ry=6, dual_hub=True, arch_trim=C("steel", 4))
    cv.draw_heavy_wheel(63, 51, rx=6, ry=6, dual_hub=False, arch_trim=C("blue", 4))

    cv.save(OUT_DIR / "mc-ogv2-in-r13-jumbo-park-box-truck-e.png")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    gen_bus_a()
    gen_bus_c()
    gen_firetruck_a()
    gen_firetruck_b()
    gen_firetruck_c()
    gen_jumbo_box_truck()
    print(f"Generated 6 modern 3/4 vehicles into {OUT_DIR}")


if __name__ == "__main__":
    main()
