#!/usr/bin/env python3
"""1-pass Carbon Medium (object-gen-v2) generator for c44_jp_vehs2.

Authors 9 Japanese street vehicles, bicycles, underground rail maintenance cart,
and grand autumn momiji maple tree sprites in true 16px-grid 3/4 top-down view:
  1. jp-ogv2-st-car-kei.png       (48x32, 3x2) - Pastel mint/cream boxy kei tall-wagon
  2. jp-ogv2-st-car-keitruck.png  (48x32, 3x2) - White Japanese kei mini-truck w/ tarp & box
  3. jp-ogv2-st-car-sedan.png     (48x32, 3x2) - Modern silver/navy 4-door Japanese sedan
  4. jp-ogv2-st-car-van.png       (48x32, 3x2) - Warm cream & forest-green/amber courier van
  5. jp-ogv2-st-scooter--pave.png (32x32, 2x2) - Parked cream/teal city moped in 3/4 view
  6. jp-ogv2-in-pb-bicycle.png    (16x32, 1x2) - Parked 3/4 Japanese mamachari bicycle
  7. jp-ogv2-in-mc-bike-rack.png  (16x32, 1x2) - Galvanized wheel-rack slot + 3/4 commuter bike
  8. jp-ogv2-in-ug-maint-cart.png (32x32, 2x2) - Underground rail torokko maintenance push-cart
  9. jp-ogv2-rg-maple.png         (64x80, 4x5) - Grand asymmetric Japanese autumn momiji maple

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json` (pv=0),
binary alpha 0/255 only (av=0), and material-tinted outlines (zero #000000).
"""
from __future__ import annotations

import json
import math
import os
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        cols: list[RGBA] = []
        for hx in hexes:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()


def _ihash(x: int, y: int, seed: int) -> int:
    """Deterministic integer pixel hash for crisp leaf-tuft variation."""
    h = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return (h ^ (h >> 16)) & 0xFFFF


class Canvas:
    """Bounds-checked RGBA pixel canvas strictly restricted to fable-city colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def opaque(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 255

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def shadow(self, x: int, y: int, inner: bool = True) -> None:
        """Paint opaque 2-tone ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["asphalt"][0]

    def car_shadow(self, x0: int, x1: int, y_top: int = 26, y_bot: int = 30) -> None:
        """Crisp 3/4 vehicle drop shadow offset slightly bottom-right."""
        self.hline(x0 + 1, x1 - 1, y_top, R["asphalt"][0])
        for y in range(y_top + 1, y_bot):
            self.hline(x0, x1, y, R["ink"][0])
            self.set(x0, y, R["asphalt"][0])
        self.hline(x0 + 2, x1 + 1, y_bot, R["ink"][0])
        self.set(x1 + 1, y_bot - 1, R["asphalt"][0])

    def wheel(
        self,
        cx: int,
        cy: int,
        rx: int,
        ry: int,
        hub_col: RGBA,
        hub_hi: RGBA,
        hub_center: RGBA | None = None,
    ) -> None:
        """Chunky 3/4 tire with top-left tread highlight & recessed hubcap/alloy wheel."""
        kuro = R["kuro"]
        ink = R["ink"]
        center_c = hub_center if hub_center is not None else kuro[1]
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                dist = (dx * dx) / max(1.0, (rx + 0.35) ** 2) + (dy * dy) / max(1.0, (ry + 0.35) ** 2)
                if dist <= 1.0:
                    if dist > 0.64:
                        if dx + dy < -1:
                            col = kuro[2]
                        elif dx + dy <= 1:
                            col = kuro[1]
                        else:
                            col = ink[0] if dy > 0 else kuro[0]
                    elif dist > 0.20:
                        col = hub_hi if (dx <= 0 and dy <= 0) else hub_col
                    else:
                        col = center_c
                    self.set(cx + dx, cy + dy, col)

    def window_glass(self, x0: int, y0: int, x1: int, y1: int, frame_dark: RGBA) -> None:
        """3/4 side window with recessed frame and crisp 45-degree sky-cyan reflection."""
        glass = R["glass"]
        self.rect(x0, y0, x1, y1, frame_dark)
        for wy in range(y0 + 1, y1):
            for wx in range(x0 + 1, x1):
                col = glass[1] if wy >= y1 - 1 else glass[2]
                diag = (wx - x0) + (wy - y0)
                if diag == 4:
                    col = glass[6]
                elif diag in (3, 5):
                    col = glass[5]
                elif diag == 7:
                    col = glass[4]
                self.set(wx, wy, col)
        self.hline(x0 + 1, x1 - 1, y0, glass[0])

    def save(self, filename: str) -> Path:
        os.makedirs(OUT_DIR, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# ==============================================================================
# 1. jp-ogv2-st-car-kei.png (48x32, 3x2)
#    Cute Japanese boxy tall-wagon kei car (pastel cream roof + mint-teal body)
# ==============================================================================
def gen_car_kei() -> Path:
    c = Canvas(48, 32)
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]
    cream = R["cream"]
    teal = R["teal"]
    glass = R["glass"]
    yellow = R["yellow"]
    orange = R["orange"]
    red = R["red"]

    # Ground shadow
    c.car_shadow(4, 44, y_top=26, y_bot=30)

    # --- Wide Boxy Pastel-Cream Roof Plane (x=4..35, y=3..10, 8px tall = 36% of body!) ---
    roof_spans = {
        3: (6, 32),
        4: (5, 33),
        5: (4, 34),
        6: (4, 34),
        7: (4, 35),
        8: (4, 35),
        9: (4, 35),
        10: (4, 35),
    }
    for y, (x0, x1) in roof_spans.items():
        for x in range(x0, x1 + 1):
            if y == 3 or x == x0 or x == x1:
                col = cream[1] if y < 8 else cream[2]
            elif y in (4, 5):
                col = cream[5] if x < 26 else cream[4]
            elif y in (6, 7, 8):
                col = cream[4] if (y == 7 and 9 <= x <= 29 and x % 6 != 0) else cream[5]
            elif y == 9:
                # Crisp sunlit 3/4 roof brow highlight
                col = cream[6]
            else:  # y == 10: roof drip rail
                col = cream[3]
            c.set(x, y, col)

    # Subtle cute silver micro roof-rails on far & near edges
    c.hline(9, 28, 4, cw[4])
    c.hline(9, 28, 9, cream[6])
    for post_x in (10, 19, 27):
        c.set(post_x, 4, steel[3])
        c.set(post_x, 8, cream[3])

    # --- Angled 3/4 Front Windshield (x=32..40, y=5..15) ---
    for y in range(5, 16):
        wx0 = 32 + (y - 5) // 3
        wx1 = 34 + (y - 5) * 2 // 3
        for x in range(wx0, wx1 + 1):
            if x == wx0 or x == wx1 or y in (5, 15):
                col = teal[0] if x == wx1 else kuro[1]
            else:
                diag = (x - 32) + (y - 5)
                if diag in (4, 5):
                    col = glass[6]
                elif diag in (3, 6, 9):
                    col = glass[5]
                elif y >= 13:
                    col = glass[1]
                else:
                    col = glass[3]
            c.set(x, y, col)

    # --- Tall Boxy Greenhouse & Mint-Teal Side Body (x=3..45, y=11..24) ---
    # Window pillar band (y=11..16)
    c.rect(4, 11, 35, 16, cream[4])
    c.vline(3, 9, 23, teal[0])       # Upright kei hatchback tail outline
    c.vline(4, 10, 16, cream[2])     # Rear C-pillar in two-tone cream
    # Rear boxy sliding-door window (x=6..17, y=11..16)
    c.window_glass(6, 11, 17, 16, kuro[1])
    # B-pillar
    c.vline(18, 11, 16, kuro[0])
    c.vline(19, 11, 16, kuro[1])
    # Front door window (x=20..32, y=11..16)
    c.window_glass(20, 11, 32, 16, kuro[1])

    # Compact 3/4 Front Hood Top Plane (x=37..44, y=12..16 — visible from above!)
    for y in range(12, 17):
        hx0 = 36 + (y - 12) // 2
        hx1 = min(44, 41 + (y - 12))
        for x in range(hx0, hx1 + 1):
            if x == hx1 or y == 12:
                col = teal[1] if y == 12 else teal[0]
            elif y in (13, 14):
                col = teal[5]
            elif y == 15:
                col = cw[5] if x >= 41 else teal[4]
            else:
                col = teal[3]
            c.set(x, y, col)

    # Cute pastel cream side mirror (x=30..32, y=15..16)
    c.rect(30, 15, 31, 16, cream[6])
    c.set(32, 16, kuro[1])

    # Lower boxy kei body (x=4..45, y=17..24) with classic cream retro waist stripe
    for y in range(17, 25):
        rx = 45 if y <= 22 else 44
        for x in range(4, rx + 1):
            if x == rx or y == 24:
                col = teal[0]
            elif y == 17:
                col = cream[5] if x < 42 else teal[4]  # Retro two-tone beltline trim!
            elif y == 18:
                col = teal[4]
            elif y in (19, 20, 21):
                col = teal[3]
            elif y == 22:
                col = teal[2]
            else:
                col = teal[1]
            c.set(x, y, col)

    # Sliding rear door & front door vertical seams + silver handles
    for dx in (18, 32):
        c.vline(dx, 17, 23, teal[1])
    c.hline(14, 16, 18, cw[5])  # Rear sliding door handle
    c.hline(22, 24, 18, cw[5])  # Front door handle

    # Upright rear red LED tail lamp bar (x=3..4, y=12..19)
    c.vline(4, 12, 18, red[4])
    c.vline(4, 13, 16, red[5])
    c.set(4, 19, orange[4])

    # Cute round-square retro kei headlamp & white smile grille on front nose (x=41..45, y=16..23)
    c.rect(41, 16, 44, 19, cream[5])
    c.rect(42, 17, 44, 18, cw[5])     # Bright round headlamp core
    c.set(41, 19, orange[4])          # Front amber blinker
    c.hline(42, 44, 20, kuro[1])      # Compact air intake slot

    # Iconic Japanese YELLOW KEI LICENSE PLATE on front bumper (x=42..45, y=21..23) & rear peek!
    c.rect(42, 21, 44, 22, yellow[4])
    c.set(43, 21, yellow[5])
    c.set(44, 22, kuro[2])            # Tiny plate digits dot
    c.vline(3, 21, 22, yellow[4])     # Rear yellow kei plate glimpse

    # Wheel arch cutouts & cute retro cream-hubcap kei wheels
    c.hline(7, 15, 20, teal[1])
    c.hline(32, 40, 20, teal[1])
    c.wheel(11, 25, 4, 4, cream[4], cream[6], hub_center=steel[4])
    c.wheel(36, 25, 4, 4, cream[4], cream[6], hub_center=steel[4])

    return c.save("jp-ogv2-st-car-kei.png")


# ==============================================================================
# 2. jp-ogv2-st-car-keitruck.png (48x32, 3x2)
#    Compact white Japanese kei mini-truck w/ open flatbed, blue tarp & parcel box
# ==============================================================================
def gen_car_keitruck() -> Path:
    c = Canvas(48, 32)
    kuro = R["kuro"]
    asph = R["asphalt"]
    steel = R["steel"]
    cw = R["coolwhite"]
    white = R["white"]
    blue = R["blue"]
    cedar = R["cedar"]
    cream = R["cream"]
    glass = R["glass"]
    yellow = R["yellow"]
    orange = R["orange"]
    red = R["red"]

    # Ground shadow
    c.car_shadow(4, 44, y_top=26, y_bot=30)

    # --- Open Rear Flatbed Tray (x=3..28, y=11..22) ---
    # Far steel side-gate top lip + dark corrugated bed interior visible from 3/4 above!
    c.hline(4, 28, 11, cw[1])
    c.hline(4, 28, 12, cw[4])
    c.rect(4, 13, 28, 18, asph[1])
    for rx in range(6, 27, 3):
        c.vline(rx, 13, 17, asph[2])  # Corrugated flatbed floor ribs

    # Steel headache rack / cab guard frame behind cab (x=27..29, y=6..17)
    c.vline(28, 6, 17, steel[3])
    c.hline(26, 28, 6, steel[4])
    c.vline(26, 6, 12, steel[2])
    c.hline(26, 28, 9, steel[3])

    # --- Cargo Item 1: Neatly Folded Blue Tarp on Left of Bed (x=5..15, y=9..17) ---
    # Layered 3/4 tarp top plane (y=9..13) + folded front edge (y=14..16)
    c.rect(5, 10, 15, 16, blue[2])
    c.hline(6, 14, 9, blue[1])
    c.rect(6, 10, 14, 12, blue[4])    # Lit top surface of folded blue sheet
    c.hline(6, 13, 10, blue[5])       # Crisp sky-lit tarp crease highlight
    c.hline(5, 15, 13, blue[3])       # Mid fold lip
    c.hline(5, 15, 14, blue[1])       # Fold shadow tuck
    c.hline(6, 14, 15, blue[3])       # Second lower tarp layer
    c.vline(5, 10, 16, blue[0])
    c.vline(15, 10, 16, blue[0])
    # Elastic black/yellow tie-down bungee cord securing tarp
    c.vline(10, 10, 16, yellow[4])
    c.set(10, 13, kuro[1])

    # --- Cargo Item 2: Cardboard Parcel Box on Right of Bed (x=16..26, y=7..17) ---
    # 3/4 sunlit cardboard top flaps (y=7..11, 5px tall!)
    c.rect(16, 7, 26, 11, cedar[5])
    c.hline(16, 26, 7, cedar[1])
    c.hline(17, 25, 8, cedar[6])      # Bright sunlit cardboard top edge
    c.hline(17, 25, 9, cream[5])      # Kraft packing tape across center seam!
    # Vertical front face of cardboard box (y=12..16)
    c.rect(16, 12, 26, 16, cedar[3])
    c.hline(17, 25, 12, cedar[5])     # Crisp top-front box ridge
    c.vline(16, 8, 16, cedar[1])
    c.vline(26, 8, 16, cedar[0])
    c.vline(21, 12, 14, cream[4])     # Tape tab hanging over front edge
    # White shipping waybill sticker + red fragile mark on box front
    c.rect(18, 13, 20, 15, white[6])
    c.set(19, 14, red[4])
    c.hline(23, 24, 14, cedar[1])

    # --- Near White Steel Drop-Gate & Undercarriage (x=3..28, y=17..24) ---
    c.hline(3, 28, 17, white[6])      # Crisp sunlit top rim of near drop-side gate!
    c.hline(3, 28, 18, cw[4])
    c.hline(3, 28, 19, cw[3])
    c.hline(3, 28, 20, cw[4])
    c.hline(3, 28, 21, cw[1])
    c.vline(3, 12, 21, cw[0])
    # Stamped vertical gate hinges & latches
    for gx in (5, 12, 19, 26):
        c.vline(gx, 17, 21, cw[1])
        c.set(gx + 1, 18, white[6])
    # Rear tail light & tiny yellow kei plate on left rear apron
    c.vline(3, 20, 21, red[4])
    c.set(4, 21, orange[4])
    c.rect(4, 22, 5, 23, yellow[4])

    # Exposed black steel chassis frame & under-bed battery/toolbox (x=16..27, y=22..24)
    c.hline(6, 28, 22, kuro[1])
    c.rect(18, 22, 24, 24, kuro[2])
    c.hline(19, 23, 23, steel[3])

    # --- Crisp White Forward-Control Cab on Right (x=29..45, y=4..24) ---
    c.vline(29, 5, 24, kuro[0])       # Cab-to-bed separation gap

    # Cab 3/4 Roof Top Plane (x=29..39, y=4..10, 7px tall!)
    for y in range(4, 11):
        rx = 37 + (y - 4) // 2
        for x in range(29, rx + 1):
            if y == 4 or x == 29 or x == rx:
                col = cw[0] if y == 4 else cw[1]
            elif y in (5, 6):
                col = white[5] if x < 36 else cw[4]
            elif y == 7:
                col = cw[3] if 31 <= x <= 36 else white[5]  # Stamped roof rib groove
            elif y == 8:
                col = white[5]
            elif y == 9:
                col = white[6]  # Bright 3/4 cab brow ridge!
            else:
                col = cw[3]
            c.set(x, y, col)

    # Angled 3/4 Cab Front Windshield (x=37..44, y=6..15)
    for y in range(6, 16):
        wx0 = 37 + (y - 6) // 3
        wx1 = min(44, 39 + (y - 6) * 2 // 3)
        for x in range(wx0, wx1 + 1):
            if x == wx0 or x == wx1 or y == 15:
                col = kuro[0]
            else:
                diag = (x - 37) + (y - 6)
                if diag in (3, 4):
                    col = glass[6]
                elif diag in (2, 5, 8):
                    col = glass[5]
                else:
                    col = glass[2]
            c.set(x, y, col)

    # Cab Door, Side Window & Blunt Kei Nose (x=30..45, y=11..24)
    for y in range(11, 25):
        rx = 45 if 15 <= y <= 23 else 44
        for x in range(30, rx + 1):
            if y <= 15 and x >= 39:
                continue  # Keep windshield intact
            if x == rx or y == 24:
                col = kuro[0] if y >= 21 else cw[0]
            elif y == 16:
                col = white[6]  # Crisp cab beltline highlight
            elif y in (17, 18, 19):
                col = white[5] if x < 42 else cw[4]
            elif y == 20:
                col = cw[3]
            elif y >= 21 and x >= 41:
                col = kuro[2]   # Unpainted black resin front kei bumper!
            else:
                col = cw[2] if y == 21 else cw[1]
            c.set(x, y, col)

    # Cab side door window (x=31..38, y=11..15) + black vertical work mirror
    c.window_glass(31, 11, 38, 15, kuro[1])
    c.vline(38, 13, 15, kuro[0])      # Upright black utility mirror
    c.set(37, 14, kuro[2])
    c.hline(32, 33, 17, kuro[1])      # Black cab door handle
    c.vline(30, 11, 23, cw[2])

    # Kei truck front headlamp, amber turn signal & YELLOW KEI PLATE (x=42..45, y=17..23)
    c.rect(42, 17, 44, 19, cw[5])
    c.set(43, 18, white[6])
    c.set(41, 18, orange[4])          # Side amber turn repeater
    c.rect(43, 21, 45, 22, yellow[4]) # Tiny yellow front kei plate!
    c.set(44, 21, yellow[5])

    # Compact steel utility wheels (cx=11, cy=25 and cx=37, cy=25)
    c.hline(7, 15, 21, kuro[0])
    c.hline(33, 41, 20, cw[1])
    c.wheel(11, 25, 4, 4, steel[3], steel[5], hub_center=kuro[1])
    c.wheel(37, 25, 4, 4, steel[3], steel[5], hub_center=kuro[1])

    return c.save("jp-ogv2-st-car-keitruck.png")


# ==============================================================================
# 3. jp-ogv2-st-car-sedan.png (48x32, 3x2)
#    Modern Japanese silver/navy 4-door sedan in 3/4 top-down
# ==============================================================================
def gen_car_sedan() -> Path:
    c = Canvas(48, 32)
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]
    white = R["white"]
    navy = R["navy"]
    kawara = R["kawara"]
    glass = R["glass"]
    orange = R["orange"]
    red = R["red"]

    # Ground shadow
    c.car_shadow(4, 44, y_top=26, y_bot=30)

    # --- Sleek Sunlit Metallic Navy-Silver Roof Plane (x=13..29, y=5..11, 7px tall!) ---
    roof_spans = {
        5: (15, 27),
        6: (14, 28),
        7: (13, 29),
        8: (13, 29),
        9: (13, 29),
        10: (13, 29),
        11: (13, 29),
    }
    for y, (x0, x1) in roof_spans.items():
        for x in range(x0, x1 + 1):
            if y == 5 or x == x0 or x == x1:
                col = navy[0]
            elif y in (6, 7):
                col = navy[4] if x < 24 else navy[3]
            elif y in (8, 9):
                col = navy[3]
            elif y == 10:
                col = kawara[6]  # Sleek silver-chrome roof arch highlight!
            else:
                col = navy[2]
            c.set(x, y, col)

    # Shark-fin roof antenna + tinted sunroof panel on roof plane
    c.set(15, 4, navy[4])
    c.set(16, 4, navy[1])
    c.rect(19, 6, 25, 9, glass[0])
    c.rect(20, 7, 24, 8, glass[2])
    c.hline(20, 22, 7, glass[4])

    # --- Sloped Rear Windshield (x=9..14, y=7..14) ---
    for y in range(7, 15):
        wx0 = 13 - (y - 7) * 2 // 3
        wx1 = 14 - (y - 7) // 4
        for x in range(wx0, wx1 + 1):
            if x == wx0 or y == 7:
                col = navy[0]
            elif (x + y) % 4 == 0:
                col = glass[5]
            else:
                col = glass[2]
            c.set(x, y, col)

    # --- Sloped Front Windshield (x=28..36, y=6..15) ---
    for y in range(6, 16):
        wx0 = 28 + (y - 6) // 3
        wx1 = 30 + (y - 6) * 2 // 3
        for x in range(wx0, wx1 + 1):
            if x == wx0 or x == wx1 or y == 15:
                col = navy[0]
            else:
                diag = (x - 28) + (y - 6)
                if diag in (4, 5):
                    col = glass[6]
                elif diag in (3, 6, 9):
                    col = glass[5]
                else:
                    col = glass[2]
            c.set(x, y, col)

    # --- Visible Rear Trunk Deck Top Plane (x=3..11, y=12..16) ---
    for y in range(12, 17):
        tx0 = 5 - (y - 12) // 2
        tx1 = 11
        for x in range(tx0, tx1 + 1):
            if x == tx0 or y == 12:
                col = navy[1]
            elif y in (13, 14):
                col = navy[4]
            elif y == 15:
                col = kawara[6]  # Crisp silver-metallic trunk lid crease
            else:
                col = navy[3]
            c.set(x, y, col)

    # --- Visible Sculpted Front Hood Deck Plane (x=33..45, y=11..16, 6px tall!) ---
    for y in range(11, 17):
        hx0 = 32 + (y - 11) // 2
        hx1 = min(45, 38 + (y - 11) * 3 // 2)
        for x in range(hx0, hx1 + 1):
            if x == hx1 or y == 11:
                col = navy[0] if x == hx1 else navy[2]
            elif y in (12, 13):
                col = navy[4] if x < 41 else navy[5]
            elif y == 14:
                col = kawara[6] if x < 42 else cw[4]  # Sunlit metallic hood power-bulge!
            elif y == 15:
                col = navy[4]
            else:
                col = navy[3]
            c.set(x, y, col)

    # --- 4-Door Cabin Windows & Silver-Chrome Window Trim (x=11..32, y=11..16) ---
    # Rear passenger door window (x=12..20, y=11..16)
    c.window_glass(12, 11, 20, 16, kuro[0])
    # Center B-pillar
    c.vline(21, 11, 16, kuro[0])
    # Front driver door window (x=22..31, y=11..16)
    c.window_glass(22, 11, 31, 16, kuro[0])
    # Silver-chrome beltline & upper arch trim
    c.hline(12, 31, 16, cw[4])

    # Aerodynamic side mirror with LED turn signal (x=29..31, y=15..16)
    c.hline(29, 31, 15, navy[4])
    c.set(30, 16, orange[4])

    # --- Lower Sculpted Navy & Silver-Trim Sedan Body (x=3..45, y=17..24) ---
    for y in range(17, 25):
        lx = 3 if y <= 22 else 4
        rx = 45 if y <= 22 else 44
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y == 24:
                col = navy[0]
            elif y == 17:
                col = kawara[5]  # Crisp metallic shoulder character line!
            elif y in (18, 19):
                col = navy[3]
            elif y == 20:
                col = navy[2]
            elif y == 21:
                col = kawara[5] if 16 <= x <= 31 else navy[2]  # Chrome rocker accent strip
            elif y == 22:
                col = navy[1]
            else:
                col = kuro[1]
            c.set(x, y, col)

    # 4-door vertical panel seams & silver door handles
    for dx in (12, 21, 32):
        c.vline(dx, 17, 22, navy[1])
    c.hline(14, 15, 18, cw[5])  # Rear door handle
    c.hline(23, 24, 18, cw[5])  # Front door handle

    # Wrap-around ruby LED tail light cluster (x=3..5, y=16..19)
    c.rect(3, 16, 5, 18, red[4])
    c.hline(3, 4, 17, red[5])
    c.set(4, 19, cw[5])         # Reverse lamp

    # Sharp swept-back LED projector headlights & chrome spindle grille (x=40..45, y=16..23)
    c.hline(40, 44, 16, cw[5])
    c.hline(41, 45, 17, glass[6])
    c.set(40, 17, orange[4])    # Corner amber marker
    # Silver-chrome horizontal grille bars + white passenger JDM plate
    c.rect(43, 18, 45, 22, kuro[1])
    c.hline(43, 45, 19, cw[4])
    c.hline(43, 45, 20, steel[4])
    c.rect(43, 21, 45, 22, white[6])  # White standard JDM number plate!
    c.set(44, 21, R["foliage"][3])

    # Sleek 5-spoke silver alloy wheels
    c.hline(7, 15, 20, navy[0])
    c.hline(32, 40, 20, navy[0])
    c.wheel(11, 25, 4, 4, cw[3], cw[5], hub_center=navy[1])
    c.wheel(36, 25, 4, 4, cw[3], cw[5], hub_center=navy[1])

    return c.save("jp-ogv2-st-car-sedan.png")


# ==============================================================================
# 4. jp-ogv2-st-car-van.png (48x32, 3x2)
#    Japanese courier delivery van (warm cream & forest-green/amber parcel stripe)
# ==============================================================================
def gen_car_van() -> Path:
    c = Canvas(48, 32)
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]
    white = R["white"]
    cream = R["cream"]
    foliage = R["foliage"]
    green = R["green"]
    yellow = R["yellow"]
    orange = R["orange"]
    glass = R["glass"]
    red = R["red"]

    # Ground shadow
    c.car_shadow(4, 44, y_top=26, y_bot=30)

    # --- Wide Sunlit High-Roof Cargo Panel (x=4..36, y=3..10, 8px tall!) ---
    roof_spans = {
        3: (6, 34),
        4: (5, 35),
        5: (4, 36),
        6: (4, 36),
        7: (4, 36),
        8: (4, 36),
        9: (4, 36),
        10: (4, 36),
    }
    for y, (x0, x1) in roof_spans.items():
        for x in range(x0, x1 + 1):
            if y == 3 or x == x0 or x == x1:
                col = cream[1]
            elif y in (4, 5):
                col = cream[5] if x < 28 else cream[4]
            elif y in (6, 7, 8):
                col = cream[4]
            elif y == 9:
                col = cream[6]  # Sunlit 3/4 high-roof brow ridge!
            else:
                col = cream[3]
            c.set(x, y, col)

    # Stamped transverse structural ribs across wide van roof
    for rx in (10, 17, 24, 31):
        c.vline(rx, 5, 8, cream[3])
        c.vline(rx + 1, 5, 8, cream[6])

    # --- Sloped Cab-Over Front Windshield (x=35..43, y=5..15) ---
    for y in range(5, 16):
        wx0 = 35 + (y - 5) // 3
        wx1 = min(43, 37 + (y - 5) * 2 // 3)
        for x in range(wx0, wx1 + 1):
            if x == wx0 or x == wx1 or y in (5, 15):
                col = kuro[0]
            else:
                diag = (x - 35) + (y - 5)
                if diag in (4, 5):
                    col = glass[6]
                elif diag in (3, 6, 9):
                    col = glass[5]
                else:
                    col = glass[2]
            c.set(x, y, col)

    # --- Boxy Courier Cargo Body: Warm Cream Upper + Amber & Forest-Green Stripe (y=11..24) ---
    for y in range(11, 25):
        rx = 45 if 15 <= y <= 23 else 44
        for x in range(4, rx + 1):
            if y <= 15 and x >= 37:
                continue
            if x == 4 or x == rx or y == 24:
                col = foliage[0] if y >= 18 else cream[0]
            elif y <= 15:
                col = cream[4] if y < 14 else cream[3]
            elif y == 16:
                col = cream[5]  # Upper body crease highlight
            elif y == 17:
                # Classic warm AMBER parcel pin-stripe!
                col = yellow[4] if x < 41 else orange[4]
            elif y == 18:
                col = green[3]  # Lit top edge of forest-green livery band!
            elif y in (19, 20):
                col = foliage[3]
            elif y == 21:
                col = foliage[2]
            elif y == 22:
                col = foliage[1]
            else:
                col = kuro[1]
            c.set(x, y, col)

    # Rear tailgate vertical outline & tall red/amber van tail lamps (x=3..4, y=11..22)
    c.vline(3, 9, 22, cream[0])
    c.vline(4, 13, 17, red[4])
    c.set(4, 14, red[5])
    c.set(4, 18, orange[4])
    c.set(4, 19, white[6])

    # Cab front side window (x=29..37, y=11..15) + dual-arm black van mirror
    c.window_glass(29, 11, 37, 15, kuro[1])
    c.vline(37, 12, 15, kuro[0])
    c.set(38, 13, kuro[2])

    # Small recessed rear cargo peep-window on left panel + iconic oval parcel badge!
    c.window_glass(6, 11, 11, 15, kuro[1])
    # Classic oval yellow/black courier emblem on cream cargo side (x=14..20, y=12..15)
    c.rect(15, 12, 19, 14, yellow[4])
    c.hline(16, 18, 12, yellow[5])
    c.set(14, 13, yellow[4])
    c.set(20, 13, yellow[4])
    c.hline(16, 18, 13, kuro[0])  # Stylized black cat/parcel silhouette inside oval!
    c.set(16, 12, kuro[0])
    c.set(18, 14, orange[3])

    # --- Sliding Cargo Door Seam, Track & Handles (x=17..28, y=11..23) ---
    c.vline(17, 11, 23, cream[1])     # Left seam of sliding cargo door (upper)
    c.vline(17, 18, 23, foliage[0])   # Left seam (lower green band)
    c.vline(28, 11, 23, cream[1])     # Right seam / B-pillar separation
    c.vline(28, 18, 23, foliage[0])
    c.hline(8, 17, 16, kuro[2])       # Horizontal sliding door guide rail!
    c.vline(26, 16, 18, kuro[1])      # Vertical cargo door pull handle
    c.hline(30, 31, 17, kuro[1])      # Cab front door handle

    # Blunt cab-over van nose: headlights, grille & commercial green JDM plate (x=41..45)
    c.rect(42, 16, 44, 18, cw[5])
    c.set(43, 17, white[6])
    c.set(41, 17, orange[4])
    c.hline(42, 44, 19, kuro[1])
    c.hline(42, 44, 20, steel[3])
    # Commercial dark-green Japanese freight plate (営業ナンバー)!
    c.rect(43, 21, 45, 22, foliage[1])
    c.set(44, 21, white[5])

    # Sturdy commercial steel wheels
    c.hline(7, 15, 20, foliage[0])
    c.hline(32, 40, 20, foliage[0])
    c.wheel(11, 25, 4, 4, steel[4], cw[4], hub_center=kuro[1])
    c.wheel(36, 25, 4, 4, steel[4], cw[4], hub_center=kuro[1])

    return c.save("jp-ogv2-st-car-van.png")


# ==============================================================================
# 5. jp-ogv2-st-scooter--pave.png (32x32, 2x2)
#    Parked Japanese city moped/scooter (Super Cub / Giorno cream & teal) in 3/4
# ==============================================================================
def gen_scooter_pave() -> Path:
    c = Canvas(32, 32)
    ink = R["ink"]
    asph = R["asphalt"]
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]
    cream = R["cream"]
    teal = R["teal"]
    orange = R["orange"]
    yellow = R["yellow"]
    red = R["red"]

    # Clean 2-tone ground contact shadow on transparent background (NO paving block border!)
    c.rect(6, 26, 27, 28, ink[0])
    c.hline(8, 28, 29, ink[0])
    c.hline(5, 26, 25, asph[0])
    c.set(5, 26, asph[0])
    c.set(28, 28, asph[0])

    # --- Rear Wheel & Teal Rear Fender (cx=9, cy=23) ---
    c.wheel(9, 23, 3, 3, steel[4], cw[4], hub_center=kuro[1])
    # Rear red tail lamp & amber turn blinkers peeking behind rear fender
    c.vline(4, 16, 17, red[5])
    c.set(4, 18, orange[4])
    c.set(5, 16, red[3])

    # --- Rear Silver Luggage Rack Viewed From 3/4 Above (x=3..10, y=11..15) ---
    # Open rectangular tubular steel top plane (4px deep!) so 3/4 depth is unmistakable
    c.hline(4, 9, 11, steel[4])       # Far rack rail
    c.hline(3, 10, 14, cw[5])         # Near sunlit chrome rack rail
    c.vline(3, 12, 14, steel[3])      # Left end loop
    c.vline(10, 11, 14, steel[3])     # Right mount bracket
    c.vline(6, 11, 14, steel[4])      # Cross-bars seen from above
    c.vline(8, 11, 14, steel[4])
    c.line(5, 15, 7, 17, steel[2])    # Diagonal stay strut down to body

    # --- Sculpted Teal Rear Body Cowling & Side Cover (x=5..16, y=15..22) ---
    for y in range(15, 22):
        lx = 5 if y <= 19 else 7
        rx = 16
        for x in range(lx, rx + 1):
            if x == lx or y == 21:
                col = teal[0]
            elif y == 15:
                col = teal[5]
            elif y in (16, 17):
                col = teal[4]
            elif y in (18, 19) and 11 <= x <= 14:
                col = cream[5]        # Classic cream oval side-cover badge!
            else:
                col = teal[3] if y < 20 else teal[2]
            c.set(x, y, col)

    # Horizontal chrome exhaust muffler along lower side (x=9..18, y=22..23)
    c.hline(10, 18, 22, cw[4])
    c.hline(9, 18, 23, steel[2])

    # --- Dark Padded Saddle Seat TOP Surface (x=9..16, y=10..15 — 4px tall top!) ---
    c.hline(10, 15, 10, kuro[4])      # Far edge of cushioned seat top
    c.rect(9, 11, 16, 13, kuro[3])    # Broad visible horizontal saddle top!
    c.hline(10, 15, 11, kuro[5])      # Specular top-left leather highlight
    c.hline(9, 16, 14, kuro[1])       # Seat side bolster & piping
    c.hline(10, 15, 13, cream[4])     # Classic retro cream seat piping line!

    # --- Step-Through Center Tunnel & Angled Kickstand (x=15..20, y=17..27) ---
    c.rect(15, 18, 20, 21, cream[3])  # Step-through floorboard / engine cover top
    c.hline(16, 19, 18, cream[5])
    c.hline(15, 20, 22, teal[1])
    # Kickstand planted down-left onto pavement shadow
    c.line(15, 22, 13, 27, steel[3])
    c.set(13, 27, kuro[2])

    # --- Curved Cream & Teal Leg-Shield Viewed From 3/4 Above (x=18..27, y=9..21) ---
    # Left/inner concave leg-shield wing (x=18..21, y=9..20) + teal center neck + outer cream wing!
    for y in range(9, 21):
        lx = 18 + (y - 9) // 4
        rx = min(26, 22 + (y - 9) // 2)
        for x in range(lx, rx + 1):
            if x == rx:
                col = cream[1]
            elif x == lx:
                col = cream[2]        # Shaded concave knee-shield edge
            elif x in (rx - 2, rx - 3) and 10 <= y <= 18:
                col = teal[4] if y < 15 else teal[3]  # Teal central steering necktie!
            elif x >= rx - 1:
                col = cream[5] if y < 16 else cream[4]  # Sunlit outer curved leg-shield wing
            else:
                col = cream[6] if y < 14 else cream[4]  # Bright curved top-front shield brow
            c.set(x, y, col)
    # Chrome emblem on teal necktie
    c.set(22, 12, cw[5])

    # --- Staggered 3/4 Handlebars, Mirrors & Round Headlamp Cowl (x=17..26, y=4..11) ---
    # Far-left chrome mirror & handlebar grip (higher: y=4..6 -> true 3/4 yaw!)
    c.rect(18, 4, 19, 5, cw[5])       # Far round chrome mirror
    c.hline(18, 20, 6, kuro[1])       # Far black rubber grip
    c.line(20, 6, 22, 8, teal[4])     # Upper handlebar cowl arm
    # Center teal speedometer pod & bright round retro headlamp
    c.rect(21, 7, 24, 9, teal[4])
    c.set(22, 7, teal[5])             # Speedometer dial top!
    c.rect(24, 7, 25, 9, cw[5])       # Round glass headlamp lens
    c.set(25, 8, yellow[5])           # Warm halogen bulb glint
    c.set(21, 8, orange[4])           # Left amber winker
    # Near-right handlebar grip & round chrome mirror (lower: y=9..11 -> 3/4 depth!)
    c.hline(20, 22, 10, kuro[1])      # Near black rubber grip
    c.rect(20, 11, 21, 12, cw[5])     # Near round chrome mirror
    c.set(23, 10, orange[4])          # Right amber winker

    # --- Sculpted Teal Front Fender & Front Wheel (x=21..28, y=18..27) ---
    c.wheel(25, 24, 3, 3, steel[4], cw[5], hub_center=kuro[1])
    # Broad curved teal front mudguard top plane wrapping over tire
    c.hline(23, 27, 18, teal[5])
    c.rect(22, 19, 28, 20, teal[4])
    c.hline(22, 27, 21, teal[2])
    c.line(22, 18, 24, 23, steel[3])  # Front suspension fork leg

    return c.save("jp-ogv2-st-scooter--pave.png")


# ==============================================================================
# 6. jp-ogv2-in-pb-bicycle.png (16x32, 1x2)
#    Parked Japanese mamachari city bicycle turned 3/4 (basket, bars, saddle, frame)
# ==============================================================================
def gen_pb_bicycle() -> Path:
    c = Canvas(16, 32)
    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]
    ibushi = R["ibushi"]
    teal = R["teal"]
    cha = R["cha"]
    cream = R["cream"]
    yellow = R["yellow"]
    red = R["red"]

    # Diagonal 3/4 floor shadow spanning from upper-left rear stand to lower-right front wheel
    for sx0, sx1, sy in (
        (3, 8, 15),
        (3, 9, 16),
        (4, 10, 17),
        (5, 11, 18),
        (6, 12, 22),
        (7, 13, 25),
        (8, 14, 27),
        (8, 14, 28),
        (9, 13, 29),
    ):
        for x in range(sx0, sx1 + 1):
            c.shadow(x, sy, inner=(sx0 < x < sx1))

    # --- 1. Rear Wheel, Teal Mudguard & Rear Wire Carrier (upper-left x=2..7, y=4..16) ---
    # 3/4 angled rear tire ellipse & silver spokes (x=3..6, y=9..15)
    c.vline(3, 10, 14, kuro[1])
    c.vline(6, 10, 14, kuro[0])
    c.hline(4, 5, 9, kuro[2])
    c.hline(4, 5, 15, kuro[0])
    c.vline(4, 11, 13, steel[4])      # Silver rim/spokes visible in 3/4!
    c.set(5, 12, ibushi[5])
    # Twin-legged Japanese mamachari rear stand (両立スタンド) planted down
    c.line(3, 13, 2, 16, steel[2])
    c.line(6, 13, 7, 16, steel[2])
    c.hline(2, 7, 16, kuro[1])
    # Curved pastel-teal rear mudguard + red tail reflector
    c.hline(3, 6, 8, teal[4])
    c.set(2, 9, red[5])
    # Rectangular silver rear luggage carrier TOP PLANE (x=2..6, y=5..7)
    c.hline(2, 6, 5, cw[4])
    c.hline(2, 6, 7, steel[4])
    c.vline(2, 5, 7, steel[3])
    c.vline(4, 5, 7, steel[3])
    c.vline(6, 5, 7, steel[3])

    # --- 2. Wide Brown Leather Sprung Saddle TOP (x=4..8, y=8..11 — 5x3 top!) ---
    c.hline(5, 7, 8, cha[5])          # Sunlit saddle top front/left
    c.rect(4, 9, 8, 10, cha[4])       # Broad visible saddle top cushion!
    c.set(6, 9, cha[6])               # Specular leather highlight
    c.hline(4, 8, 11, cha[1])         # Saddle underside & chrome springs
    c.set(6, 12, steel[4])            # Seatpost

    # --- 3. Step-Through Mamachari Frame & Chain-Guard in 3/4 Yaw (x=5..10, y=12..21) ---
    # Seat tube + lower chain-guard (pastel mint-teal)
    c.line(6, 12, 7, 18, teal[4])
    c.rect(5, 16, 8, 18, teal[3])     # Full mamachari chain-case!
    c.hline(6, 8, 16, teal[5])
    c.set(8, 19, kuro[1])             # Right pedal
    # Curved step-through U-tube sweeping down and up-right to head-tube at (9..10, 12..15)
    c.line(7, 18, 9, 15, teal[4])
    c.line(8, 19, 10, 15, teal[2])
    c.vline(9, 11, 15, teal[5])       # Angled head-tube

    # --- 4. Wide Swept-Back Promenade Handlebars Spanning X=4..13 (y=8..13) ---
    # Far-right grip (higher at x=12..13, y=8..9) -> chrome U-bar -> near-left grip (x=4..5, y=12..13)
    c.hline(12, 13, 8, cha[3])        # Far brown rubber grip
    c.set(13, 9, cha[2])
    c.line(10, 10, 12, 9, cw[5])      # Far chrome handlebar arm
    c.set(9, 10, cw[4])               # Steering stem top nut
    c.set(8, 10, yellow[4])           # Classic brass bicycle bell!
    c.line(6, 12, 9, 11, cw[5])       # Near chrome handlebar arm
    c.hline(4, 5, 12, cha[4])         # Near brown rubber grip (lower -> 3/4 depth!)
    c.set(4, 13, cha[2])

    # --- 5. Deep 3/4 Wire Front Basket Seen From Above (x=8..14, y=11..18 — 7x7!) ---
    # Open rectangular wire rim at y=11..13 showing dark recessed interior!
    c.hline(9, 13, 11, steel[4])      # Far basket rim
    c.rect(9, 12, 13, 14, kuro[1])    # Open dark interior cavity seen from 3/4 above!
    # Tiny cream grocery parcel / baguette peeking inside basket to prove hollow 3D volume!
    c.hline(10, 11, 12, cream[5])
    c.set(10, 13, cream[3])
    c.hline(8, 14, 14, cw[5])         # Bright sunlit near basket rim!
    c.vline(8, 12, 17, steel[3])      # Left basket corner wire
    c.vline(14, 12, 17, steel[2])     # Right basket corner wire
    # Cross-hatched wire mesh front/side wall (y=15..17)
    for by in range(15, 18):
        for bx in range(9, 14):
            col = steel[4] if (bx + by) % 2 == 0 else ibushi[1]
            c.set(bx, by, col)
    c.hline(9, 13, 17, steel[3])      # Basket bottom rim
    c.set(14, 18, yellow[5])          # Front dynamo headlight on basket bracket!

    # --- 6. Angled 3/4 Front Fender & Front Wheel (x=8..13, y=19..27) ---
    # Broad curved teal front mudguard top
    c.hline(9, 12, 19, teal[5])
    c.hline(9, 12, 20, teal[3])
    # Angled 3/4 front tire oval (width 5px: x=8..12, y=20..27!)
    c.vline(8, 21, 26, kuro[2])       # Lit left tire wall
    c.vline(9, 21, 26, steel[4])      # Inner alloy rim & spokes!
    c.vline(10, 21, 26, ibushi[5])    # Bright spoke glints
    c.vline(11, 21, 26, kuro[1])      # Inner tire tread depth
    c.vline(12, 21, 26, kuro[0])      # Shaded right tire tread
    c.hline(9, 11, 20, teal[4])
    c.hline(9, 11, 27, kuro[0])
    c.line(9, 18, 10, 23, steel[4])   # Chrome front fork blade

    return c.save("jp-ogv2-in-pb-bicycle.png")


# ==============================================================================
# 7. jp-ogv2-in-mc-bike-rack.png (16x32, 1x2)
#    Apartment/station galvanized steel wheel-rack slot + parked 3/4 commuter bike
# ==============================================================================
def gen_mc_bike_rack() -> Path:
    c = Canvas(16, 32)
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]
    ibushi = R["ibushi"]
    asph = R["asphalt"]
    navy = R["navy"]
    yellow = R["yellow"]
    orange = R["orange"]
    red = R["red"]

    # Clean floor contact shadow beneath rack base & angled commuter bicycle
    for y in range(7, 30):
        sx0 = 2 if y <= 11 else 3
        sx1 = 14 if y <= 13 else 12
        for x in range(sx0, sx1 + 1):
            if (y in (7, 29)) and (x in (sx0, sx1)):
                continue
            c.shadow(x, y, inner=(sx0 < x < sx1 and y < 29))

    # --- 1. Galvanized Steel Station Floor Base-Bar & Slotted Wheel-Guide Trough ---
    # Horizontal bolted steel anchor rail across front of parking bay (x=1..14, y=6..9)
    c.rect(1, 7, 14, 8, steel[3])
    c.hline(2, 13, 7, cw[4])          # Sunlit galvanized steel top face!
    c.hline(1, 14, 9, steel[1])       # Front bevel thickness
    c.set(2, 7, cw[5])                # Anchor bolt left
    c.set(13, 7, cw[5])               # Anchor bolt right

    # Angled galvanized steel wheel-channel trough running back-left (`y=9..28`)
    # Holds both wheels neatly aligned in the station bay!
    for y in range(9, 28):
        cx_rail = 9 - (y - 9) // 5    # Gentle 3/4 diagonal from x=9 (top) -> x=6 (bottom)
        c.set(cx_rail - 2, y, cw[4])  # Left raised galvanized trough lip
        c.set(cx_rail - 1, y, asph[2])
        c.set(cx_rail, y, asph[1])    # Dark recessed tire channel
        c.set(cx_rail + 1, y, steel[4])  # Right raised galvanized trough lip
        c.set(cx_rail + 2, y, steel[1])
    c.hline(4, 8, 28, steel[2])       # Trough rear end-stop lip

    # --- 2. Raised Galvanized Steel Tubular Wheel-Clamp Loop Arch (x=6..13, y=2..9) ---
    # Iconic Japanese station/mansion front-wheel rack loop (`駐輪ラック`)!
    c.vline(7, 3, 7, cw[5])           # Left tubular steel upright (sunlit)
    c.vline(8, 3, 7, steel[3])
    c.vline(11, 3, 7, cw[4])          # Right tubular steel upright
    c.vline(12, 3, 7, steel[2])
    c.hline(8, 11, 2, cw[5])          # Top curved galvanized steel loop crown!
    c.hline(8, 11, 3, steel[3])
    # Yellow numbered parking bay plate (`[3]`) mounted on rack arch!
    c.rect(8, 3, 10, 4, yellow[4])
    c.set(9, 3, yellow[5])
    c.set(9, 4, kuro[1])

    # --- 3. Parked 3/4 Navy-Silver Commuter Cross-Bike Slotted Into the Rack ---
    # Front wheel clamped snugly inside the galvanized rack loop (x=8..10, y=4..11)
    c.vline(9, 4, 11, kuro[1])
    c.vline(10, 4, 11, kuro[0])
    c.vline(8, 5, 10, steel[4])       # Front alloy rim glint

    # Sporty straight aluminum commuter handlebars spanning 3/4 wide (x=3..14, y=8..11)!
    # Near-left grip (x=3..5, y=10..11) -> stem (x=8..9, y=9) -> far-right grip (x=12..14, y=8..9)
    c.hline(12, 14, 8, kuro[1])       # Far-right black ergo grip
    c.set(14, 9, kuro[0])
    c.line(9, 9, 12, 8, cw[5])        # Right brushed-aluminum flat bar
    c.rect(8, 9, 9, 10, steel[5])     # Aheadset stem cap seen from above
    c.set(10, 9, cw[5])               # Compact silver commuter headlight
    c.set(7, 9, orange[4])            # Tiny brass/copper ring bell
    c.line(5, 10, 8, 9, cw[5])        # Left brushed-aluminum flat bar
    c.hline(3, 5, 10, kuro[2])        # Near-left black ergo grip
    c.hline(3, 4, 11, kuro[0])

    # Metallic navy diamond commuter frame in 3/4 perspective (x=5..10, y=10..21)
    c.line(8, 10, 7, 16, navy[5])     # Sunlit top-tube
    c.line(9, 11, 8, 17, navy[3])     # Shaded down-tube + silver water bottle!
    c.rect(8, 13, 9, 14, cw[5])       # Silver water bottle in frame cage
    c.line(7, 16, 5, 22, navy[4])     # Seat-stays to rear hub
    c.line(8, 18, 6, 23, navy[2])     # Chain-stays

    # Sleek sporty black commuter saddle TOP surface (x=5..8, y=15..18 — 4x3 top!)
    c.hline(6, 8, 15, kuro[5])        # Sunlit top ridge of sporty saddle
    c.rect(5, 16, 8, 17, kuro[3])
    c.hline(5, 8, 18, kuro[1])

    # Rear commuter wheel slotted neatly in the galvanized trough (x=4..8, y=19..27)
    c.hline(5, 7, 19, navy[4])        # Short sporty rear fender + red LED tail clip
    c.set(5, 19, red[5])
    c.vline(5, 20, 26, kuro[2])       # Lit left rear tire tread
    c.vline(6, 20, 26, cw[4])         # Deep-section silver alloy rim & spokes
    c.vline(7, 20, 26, kuro[0])       # Shaded right rear tire tread
    c.hline(5, 7, 27, kuro[0])

    return c.save("jp-ogv2-in-mc-bike-rack.png")


# ==============================================================================
# 8. jp-ogv2-in-ug-maint-cart.png (32x32, 2x2)
#    Underground railway maintenance push-trolley (torokko cart) in 3/4 top-down
# ==============================================================================
def gen_ug_maint_cart() -> Path:
    c = Canvas(32, 32)
    ink = R["ink"]
    asph = R["asphalt"]
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]
    white = R["white"]
    yellow = R["yellow"]
    orange = R["orange"]
    red = R["red"]
    maple = R["maple"]
    teal = R["teal"]

    # Ground shadow & short steel rail bed hints underneath flanged wheels (y=24..29)
    c.rect(4, 26, 28, 28, ink[0])
    c.hline(6, 29, 29, ink[0])
    c.hline(3, 27, 25, asph[0])
    # Subtle underground steel railhead glints under near & far wheel sets
    c.hline(2, 29, 27, steel[2])
    c.hline(3, 29, 28, kuro[1])

    # --- Flanged Steel Railway Wheels (4 wheels: 2 near + 2 far-axle peeks) ---
    # Far-side rail wheel flange peeks on upper-right axle ends
    c.hline(10, 13, 21, steel[3])
    c.hline(22, 25, 21, steel[3])

    def rail_wheel(cx: int, cy: int) -> None:
        """Machined flanged steel railway trolley wheel with bright inner flange rim."""
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                d = dx * dx + dy * dy
                if d <= 10:
                    if d >= 7:
                        # Bright steel rail-flange lip on top-left, dark steel on bottom-right
                        col = cw[5] if (dx + dy <= -1) else (steel[4] if dx + dy <= 1 else steel[1])
                    elif d >= 3:
                        col = steel[2] if dx + dy > 0 else steel[3]
                    else:
                        col = cw[4] if (dx == 0 and dy == 0) else kuro[1]
                    c.set(cx + dx, cy + dy, col)
        # Heavy axle bearing box above wheel
        c.rect(cx - 1, cy - 2, cx + 1, cy - 1, kuro[2])
        c.set(cx, cy - 1, yellow[4])

    # --- Broad Riveted Yellow-and-Slate Flatbed Deck (x=2..26, y=9..22) ---
    # Wide 3/4 Top Deck Plane (x=3..25, y=9..18 — 10px tall top surface!)
    # Outer yellow safety steel rim around top deck
    c.rect(3, 9, 25, 18, yellow[4])
    c.hline(3, 25, 9, orange[2])
    c.hline(4, 24, 10, yellow[5])
    # Recessed dark-slate diamond-plate steel deck interior (x=5..23, y=10..17)
    for y in range(10, 18):
        for x in range(5, 24):
            if (x + y) % 4 == 0:
                col = kuro[4]         # Diamond-tread steel raised stud
            elif y <= 12:
                col = kuro[2]
            else:
                col = kuro[3]
            c.set(x, y, col)

    # Near Yellow-and-Black Hazard-Striped Riveted Steel Frame Skirt (x=2..26, y=18..22)
    c.hline(2, 26, 18, yellow[5])     # Crisp sunlit 3/4 front-top deck lip!
    for y in range(19, 22):
        for x in range(2, 27):
            if x in (2, 26):
                col = orange[1]
            elif (x + y) % 4 in (0, 1) and 5 <= x <= 23:
                col = yellow[4] if y == 19 else yellow[3]  # Diagonal yellow hazard stripe
            elif 5 <= x <= 23:
                col = kuro[1]         # Diagonal dark slate hazard stripe
            else:
                col = yellow[3]
            c.set(x, y, col)
    c.hline(2, 26, 22, kuro[0])
    # Silver corner rivets on steel side beam
    for rx in (3, 4, 14, 24, 25):
        if rx in (3, 14, 25):
            c.set(rx, 19, cw[5])
            c.set(rx, 21, steel[4])

    # Render flanged steel rail wheels over lower skirt cutouts
    rail_wheel(8, 25)
    rail_wheel(21, 25)

    # --- Prop 1: Red Mechanic's Steel Toolbox on Left of Deck (x=5..12, y=7..14) ---
    # 3/4 pitched red steel lid top (y=7..9) + front wall (y=10..13)
    c.hline(6, 11, 7, maple[1])
    c.rect(5, 8, 12, 9, red[4])
    c.hline(6, 11, 8, red[5])         # Sunlit toolbox lid top!
    c.hline(8, 9, 7, cw[5])           # Chrome top carry handle!
    c.rect(5, 10, 12, 13, red[3])
    c.hline(5, 12, 10, red[4])
    c.vline(5, 8, 13, maple[1])
    c.vline(12, 8, 13, maple[0])
    c.hline(5, 12, 13, maple[0])
    c.set(7, 11, cw[5])               # Left chrome latch
    c.set(10, 11, cw[5])              # Right chrome latch

    # --- Prop 2: Orange & White Safety Cone in Center-Back of Deck (x=13..18, y=4..13) ---
    # Square orange rubber base resting on slate deck (x=13..18, y=11..13)
    c.rect(13, 11, 18, 13, orange[3])
    c.hline(13, 18, 11, orange[4])
    c.hline(13, 18, 13, orange[1])
    # Tapering 3/4 cone body (y=4..11) with crisp white reflective collar!
    cone_rows = {
        4: (15, 16, orange[5]),
        5: (15, 16, orange[4]),
        6: (14, 17, orange[4]),
        7: (14, 17, white[6]),        # Bright white reflective safety band!
        8: (14, 17, cw[4]),
        9: (14, 17, orange[4]),
        10: (13, 18, orange[3]),
    }
    for cy, (cx0, cx1, base_c) in cone_rows.items():
        for cx in range(cx0, cx1 + 1):
            if cx == cx0 and base_c != white[6]:
                col = orange[5] if cy < 10 else orange[4]
            elif cx == cx1:
                col = cw[2] if cy in (7, 8) else orange[2]
            else:
                col = base_c
            c.set(cx, cy, col)

    # --- Prop 3: Coiled Heavy Industrial Cable on Right of Deck (x=17..23, y=11..16) ---
    # Thick 3/4 elliptical coil of teal-jacketed high-voltage rail cable + brass plug!
    coil_ring = [
        (18, 11, teal[4]), (19, 11, teal[5]), (20, 11, teal[5]), (21, 11, teal[4]), (22, 11, teal[3]),
        (17, 12, teal[4]), (18, 12, teal[5]), (22, 12, teal[3]), (23, 12, teal[2]),
        (17, 13, teal[3]), (18, 13, teal[2]), (22, 13, teal[2]), (23, 13, teal[1]),
        (17, 14, teal[3]), (18, 14, teal[4]), (22, 14, teal[3]), (23, 14, teal[1]),
        (18, 15, teal[2]), (19, 15, teal[3]), (20, 15, teal[3]), (21, 15, teal[2]), (22, 15, teal[1]),
    ]
    for cx, cy, ccol in coil_ring:
        c.set(cx, cy, ccol)
    # Hollow slate deck center inside cable coil + yellow/brass industrial connector plug
    c.rect(19, 12, 21, 14, kuro[1])
    c.set(20, 13, kuro[3])
    c.set(16, 15, yellow[5])          # Brass 3-phase plug head resting on deck
    c.set(17, 15, orange[3])

    # --- Tubular Steel Push Handlebar on Right in 3/4 Perspective (x=24..29, y=4..18) ---
    # Far upright post (x=25, y=4..10) + Near upright post (x=28, y=7..18) + angled crossbar!
    c.vline(25, 4, 10, steel[4])
    c.vline(24, 5, 10, cw[4])
    c.vline(28, 7, 18, steel[4])
    c.vline(29, 8, 18, steel[1])
    # Top angled tubular push bar (from (24,4) -> (28,7)) with black non-slip grips
    c.line(24, 4, 28, 7, cw[5])
    c.line(24, 5, 28, 8, steel[3])
    c.set(25, 4, kuro[1])             # Left push grip
    c.set(27, 6, kuro[1])             # Right push grip
    # Mid horizontal safety cross-brace
    c.line(25, 9, 28, 12, yellow[4])

    return c.save("jp-ogv2-in-ug-maint-cart.png")


# ==============================================================================
# 9. jp-ogv2-rg-maple.png (64x80, 4x5)
#    Grand Japanese autumn momiji maple tree (紅葉) in 3/4 top-down
# ==============================================================================
def _maple_cloud_mask(
    w: int,
    h: int,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    seed: int,
    lobes: int = 11,
) -> set[tuple[int, int]]:
    """Build an asymmetric, horizontally tiered, serrated momiji leaf-pad mask."""
    pts: set[tuple[int, int]] = set()
    x0 = max(0, int(cx - rx - 4))
    x1 = min(w - 1, int(cx + rx + 4))
    y0 = max(0, int(cy - ry - 4))
    y1 = min(h - 1, int(cy + ry + 4))

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            # Flatten bottom belly slightly for classic floating horizontal momiji pad
            if dy > 0.12:
                dy *= 1.18
            ang = math.atan2(dy, dx)
            sector = int(((ang + math.pi) / (2.0 * math.pi)) * lobes * 2)
            lobe_push = ((_ihash(sector, seed, 19) % 7) - 3) * 0.075
            star_notch = ((_ihash(x // 2, y, seed + 43) % 5) - 2) * 0.065
            r_lim = 1.0 + lobe_push + star_notch
            if dx * dx + dy * dy <= r_lim * r_lim:
                pts.add((x, y))

    # Serrated palmate momiji star-leaf tips jutting 1-2px along perimeter
    extra: set[tuple[int, int]] = set()
    for (x, y) in pts:
        n_out = sum(1 for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)) if (nx, ny) not in pts)
        if n_out >= 1 and (_ihash(x, y, seed + 97) % 4 == 0):
            ox = x + (-1 if x < cx - 1 else (1 if x > cx + 1 else 0))
            oy = y + (-1 if y < cy else (1 if (y > cy + 1 and _ihash(x, y, seed + 5) % 3 == 0) else 0))
            if 0 <= ox < w and 0 <= oy < h:
                extra.add((ox, oy))
    pts |= extra

    # Prune isolated 1px whiskers so palmate clusters stay crisp
    cleaned: set[tuple[int, int]] = set()
    for (x, y) in pts:
        nb = sum(1 for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)) if (nx, ny) in pts)
        if nb >= 2 or ((x - 1, y) in pts and (x, y + 1) in pts) or ((x + 1, y) in pts and (x, y + 1) in pts):
            cleaned.add((x, y))
    return cleaned


def _paint_maple_tier(
    c: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    tones: list[RGBA],
    seed: int,
    *,
    lit_bias: int = 0,
    cast_crevice: bool = True,
    gold_tip: RGBA | None = None,
    vermilion_tip: RGBA | None = None,
) -> None:
    """Paint one layered 3/4 momiji foliage pad with deep burgundy shadow pockets & star tufts."""
    pts = _maple_cloud_mask(c.w, c.h, cx, cy, rx, ry, seed)
    if not pts:
        return

    # 1. Cast deep burgundy overhang crevice shadow onto lower tiers underneath
    if cast_crevice:
        for (x, y) in pts:
            for sx, sy, s_idx in ((x + 1, y + 1, 0), (x + 1, y + 2, 1), (x, y + 2, 1), (x + 2, y + 2, 1)):
                if (sx, sy) not in pts and c.opaque(sx, sy):
                    cur = c.get(sx, sy)
                    if cur not in (R["ink"][0], R["ink"][1], R["asphalt"][0]):
                        c.set(sx, sy, tones[s_idx])

    # 2. Base directional shading + material-tinted burgundy/crimson rim (ZERO #000000!)
    rim: set[tuple[int, int]] = set()
    for (x, y) in pts:
        is_rim = any((nx, ny) not in pts for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_rim:
            rim.add((x, y))
            rel = ((x - cx) / max(1.0, rx)) + ((y - cy) / max(1.0, ry))
            if rel < -0.60:
                c.set(x, y, tones[min(6, max(2, 2 + max(0, lit_bias)))])
            elif rel < 0.15:
                c.set(x, y, tones[1])
            else:
                c.set(x, y, tones[0])
        else:
            nx_v = (x - cx) / max(1.0, rx)
            ny_v = (y - cy) / max(1.0, ry)
            illum = -(0.58 * nx_v + 0.82 * ny_v)
            idx = int(round(3.1 + illum * 2.1 + lit_bias * 0.60))
            idx = max(1, min(5, idx))
            c.set(x, y, tones[idx])

    # 3. Stamp crisp 4-6px star-shaped palmate momiji leaf tufts + deep burgundy shadow pockets
    interior = sorted((y, x) for (x, y) in (pts - rim))
    for y, x in interior:
        gx = (x + (y % 2) * 2 + seed) % 4
        gy = (y + (x // 3) + seed) % 3
        if gx != 0 or gy != 0:
            continue
        nx_v = (x - cx) / max(1.0, rx)
        ny_v = (y - cy) / max(1.0, ry)
        illum = -(0.56 * nx_v + 0.82 * ny_v) + (lit_bias * 0.28)

        hval = _ihash(x, y, seed)
        if illum > 0.45:
            hi = gold_tip if (gold_tip and hval % 3 == 0) else tones[6]
            mid = vermilion_tip if (vermilion_tip and hval % 2 == 0) else tones[5]
            tuck = tones[2]
        elif illum > -0.05:
            hi = vermilion_tip if (vermilion_tip and hval % 3 == 0) else tones[5]
            mid = tones[4]
            tuck = tones[1]
        elif illum > -0.50:
            hi = tones[4]
            mid = tones[3]
            tuck = tones[1]
        else:
            hi = tones[3]
            mid = tones[2]
            tuck = tones[0]

        # Star-pronged 5-pixel maple tuft + 2px burgundy shadow pocket below
        for tx, ty, tcol in (
            (x, y, hi),
            (x - 1, y, mid),
            (x + 1, y, mid),
            (x, y - 1, hi if illum > 0.2 else mid),
            (x - 1, y + 1, mid),
            (x, y + 1, tuck),
            (x + 1, y + 1, tuck),
        ):
            if (tx, ty) in pts and (tx, ty) not in rim:
                c.set(tx, ty, tcol)


def _draw_tapered_limb(
    c: Canvas,
    waypoints: list[tuple[float, float, float]],
    bark_tones: list[RGBA],
) -> None:
    """Paint a smooth sinuous dark-brown bough along (x, y, half_width) waypoints."""
    b0, b1, b2, b3, b4 = bark_tones
    for i in range(len(waypoints) - 1):
        x0, y0, w0 = waypoints[i]
        x1, y1, w1 = waypoints[i + 1]
        steps = max(2, int(max(abs(x1 - x0), abs(y1 - y0)) * 2))
        for s in range(steps + 1):
            t = s / steps
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            hw = w0 + (w1 - w0) * t
            iy = int(round(cy))
            xl = int(round(cx - hw))
            xr = int(round(cx + hw))
            for ix in range(xl, xr + 1):
                if ix == xr:
                    col = b0
                elif ix == xl and xr - xl >= 2:
                    col = b3 if (iy % 3 != 0) else b2
                else:
                    rel = (ix - xl) / max(1, xr - xl)
                    if rel <= 0.36:
                        col = b4 if (iy % 4 != 0) else b3
                    elif rel <= 0.68:
                        col = b2
                    else:
                        col = b1
                c.set(ix, iy, col)


def gen_rg_maple() -> Path:
    c = Canvas(64, 80)
    maple = R["maple"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]
    dw = R["darkwood"]
    wood = R["wood"]
    cha = R["cha"]
    moss = R["moss"]

    # --- 1. Serrated Leaf-Dappled Ground Shadow (cx=33.0, cy=72.2, rx=20.5, ry=4.5) ---
    for y in range(66, 78):
        for x in range(10, 56):
            dx = (x - 33.0) / 20.5
            dy = (y - 72.2) / 4.5
            tooth = (((x * 3 + y * 5 + 77) % 5) - 2) * 0.065
            d = dx * dx + dy * dy + tooth
            if d <= 0.74:
                c.shadow(x, y, inner=True)
            elif d <= 1.03 and (_ihash(x, y, 707) % 4 != 0):
                c.shadow(x, y, inner=False)

    # --- 2. Slender Graceful Sinuous Dark-Brown Branching Trunk & Flared Roots ---
    momiji_bark = [dw[0], dw[1], wood[2], wood[3], cha[4]]

    # Main sinuous S-curved momiji trunk (roots y=73 -> forks at y=53)
    _draw_tapered_limb(
        c,
        [
            (32.0, 72.0, 4.4),
            (31.2, 69.0, 3.0),
            (30.2, 64.0, 2.3),
            (29.6, 58.0, 2.1),
            (30.4, 52.0, 2.0),
        ],
        momiji_bark,
    )
    # Flared surface root toes gripping ground + subtle moss touch on north-left root!
    _draw_tapered_limb(c, [(29.0, 70.5, 1.4), (25.5, 72.5, 1.0), (23.0, 73.5, 0.5)], momiji_bark)
    _draw_tapered_limb(c, [(31.5, 71.0, 1.3), (30.0, 74.0, 0.8)], momiji_bark)
    _draw_tapered_limb(c, [(34.5, 70.5, 1.4), (38.0, 72.8, 1.0), (40.5, 73.5, 0.5)], momiji_bark)
    # Subtle olive-moss fleck on shaded root collar
    c.set(27, 71, moss[2])
    c.set(28, 70, moss[3])

    # Three graceful spreading primary boughs reaching out into the asymmetric tiers
    # Left low-sweeping horizontal momiji limb
    _draw_tapered_limb(
        c,
        [(29.8, 55.0, 1.6), (24.0, 50.5, 1.3), (18.0, 47.0, 1.0), (13.0, 45.0, 0.7)],
        momiji_bark,
    )
    # Central-left ascending main leader limb
    _draw_tapered_limb(
        c,
        [(30.2, 52.0, 1.6), (27.5, 44.0, 1.3), (25.0, 35.0, 1.0), (23.5, 24.0, 0.8)],
        momiji_bark,
    )
    # Wide sweeping right cascade limb + upper-right fork
    _draw_tapered_limb(
        c,
        [(31.0, 53.5, 1.6), (36.5, 48.0, 1.3), (43.0, 44.0, 1.0), (49.0, 42.0, 0.7)],
        momiji_bark,
    )
    _draw_tapered_limb(
        c,
        [(35.5, 48.5, 1.2), (38.0, 39.0, 1.0), (41.0, 29.0, 0.8)],
        momiji_bark,
    )

    # Bark furrow & knot detail on lower trunk
    c.vline(30, 60, 68, dw[1])
    c.set(29, 63, dw[0])
    c.set(28, 63, cha[5])

    # --- 3. Multi-Tiered Crimson, Scarlet, Vermilion-Orange & Burnt-Gold Momiji Ramps ---
    # Deep crimson & burgundy ramp (lower & shaded rear tiers)
    crimson_tier = [maple[0], maple[1], maple[2], red[2], maple[3], red[3], maple[4]]
    # Rich scarlet & vermilion ramp (mid sweeping horizontal clouds)
    scarlet_tier = [maple[0], red[1], red[2], maple[3], red[3], red[4], orange[3]]
    # Sunlit vermilion-orange & burnt-gold ramp (upper-left & crown tiers)
    vermilion_crown = [maple[1], red[1], red[2], red[3], red[4], orange[3], orange[4]]

    # --- Tier Group A: Deep Shaded Lower-Back Burgundy & Crimson Skirt Clouds (y=39..54) ---
    _paint_maple_tier(c, 31.0, 47.5, 9.5, 5.2, crimson_tier, seed=901, lit_bias=-1, cast_crevice=False)
    _paint_maple_tier(c, 13.0, 45.0, 10.2, 5.8, crimson_tier, seed=902, lit_bias=0, vermilion_tip=red[4])
    _paint_maple_tier(c, 49.5, 45.5, 10.8, 6.0, crimson_tier, seed=903, lit_bias=-1, vermilion_tip=maple[4])

    # --- Tier Group B: Wide Sweeping Asymmetric Mid Scarlet Pads (y=26..43) ---
    # Sweeping right cascade pad (extends further right to x=61 for graceful asymmetry!)
    _paint_maple_tier(
        c, 48.5, 34.0, 12.2, 6.6, scarlet_tier, seed=904,
        lit_bias=0, vermilion_tip=red[4], gold_tip=orange[4],
    )
    # Mid-center-right scarlet pad
    _paint_maple_tier(
        c, 36.5, 34.5, 9.8, 5.8, crimson_tier, seed=905,
        lit_bias=-1, vermilion_tip=red[3],
    )
    # Wide sweeping left scarlet/vermilion cloud (reaches x=3)
    _paint_maple_tier(
        c, 14.5, 32.5, 11.8, 6.8, scarlet_tier, seed=906,
        lit_bias=1, vermilion_tip=orange[3], gold_tip=orange[4],
    )
    # Central-left mid bridge pad
    _paint_maple_tier(
        c, 25.0, 35.5, 9.2, 5.5, scarlet_tier, seed=907,
        lit_bias=0, vermilion_tip=red[4],
    )

    # --- Tier Group C: Upper-Mid Vermilion-Orange & Scarlet Floating Clouds (y=14..29) ---
    _paint_maple_tier(
        c, 44.5, 21.5, 11.2, 6.4, scarlet_tier, seed=908,
        lit_bias=0, vermilion_tip=orange[3], gold_tip=yellow[3],
    )
    _paint_maple_tier(
        c, 31.0, 23.0, 10.5, 6.2, vermilion_crown, seed=909,
        lit_bias=1, vermilion_tip=orange[4], gold_tip=yellow[3],
    )
    _paint_maple_tier(
        c, 15.5, 20.5, 11.2, 6.6, vermilion_crown, seed=910,
        lit_bias=1, vermilion_tip=orange[4], gold_tip=yellow[4],
    )

    # --- Tier Group D: Sunlit Asymmetric Crown Apex w/ Burnt-Gold & Vermilion Tips (y=3..17) ---
    # Secondary upper-right sunlit crest
    _paint_maple_tier(
        c, 38.5, 12.5, 9.8, 5.8, vermilion_crown, seed=911,
        lit_bias=1, vermilion_tip=orange[4], gold_tip=yellow[3],
    )
    # Far upper-left sunlit shoulder pad
    _paint_maple_tier(
        c, 13.5, 12.0, 8.6, 5.2, vermilion_crown, seed=912,
        lit_bias=1, vermilion_tip=orange[4], gold_tip=yellow[4],
    )
    # Tallest asymmetric main momiji crown dome (shifted slightly left of center: cx=25.0, cy=9.2)
    _paint_maple_tier(
        c, 25.0, 9.2, 10.8, 6.2, vermilion_crown, seed=913,
        lit_bias=1, vermilion_tip=orange[4], gold_tip=yellow[4],
    )

    # --- 4. Deliberate Sinuous Branch Peek Windows Between Horizontal Foliage Clouds! ---
    # Left bough glimpse inside deep burgundy pocket (x=20..24, y=43..47)
    for bx, by, bcol in [
        (20, 44, maple[0]), (21, 44, maple[0]), (22, 44, maple[1]),
        (20, 45, wood[3]), (21, 45, cha[4]), (22, 45, wood[2]), (23, 45, dw[0]),
        (22, 46, cha[4]), (23, 46, wood[2]), (24, 46, dw[0]),
    ]:
        c.set(bx, by, bcol)

    # Right bough fork glimpse inside deep burgundy cleft (x=35..41, y=42..47)
    for bx, by, bcol in [
        (36, 43, maple[0]), (37, 43, maple[0]), (38, 43, maple[1]),
        (38, 44, wood[3]), (39, 44, dw[1]), (40, 44, maple[0]),
        (36, 45, wood[3]), (37, 45, wood[2]), (38, 45, dw[0]),
        (35, 46, cha[4]), (36, 46, dw[1]),
    ]:
        c.set(bx, by, bcol)

    # Upper interior bough peek under main crown (x=27..30, y=28..30)
    for bx, by, bcol in [
        (28, 28, maple[0]), (29, 28, maple[0]),
        (28, 29, wood[3]), (29, 29, dw[1]), (27, 30, wood[2]), (28, 30, dw[0]),
    ]:
        c.set(bx, by, bcol)

    # --- 5. Scattered Fallen Crimson, Scarlet & Burnt-Gold Maple Leaves at Base ---
    fallen_leaves = [
        # Left drift
        (9, 71, red[3]), (10, 71, maple[3]),
        (13, 73, orange[3]), (14, 73, red[4]), (13, 74, red[2]),
        (16, 70, red[4]), (17, 75, maple[4]), (18, 75, red[3]),
        (20, 72, yellow[3]), (21, 76, red[3]), (22, 76, maple[2]),
        # Around root flare
        (25, 74, red[4]), (26, 74, orange[3]),
        (29, 75, red[3]), (33, 74, orange[4]), (34, 74, red[3]),
        (36, 76, red[4]), (37, 76, maple[3]),
        # Right sweeping leaf carpet
        (40, 75, yellow[3]), (41, 75, orange[3]),
        (43, 72, red[4]), (44, 72, red[3]),
        (46, 74, red[3]), (47, 74, maple[4]), (46, 75, maple[2]),
        (50, 71, orange[3]), (51, 73, red[4]), (53, 72, maple[3]),
        (27, 77, maple[3]), (42, 77, red[3]),
    ]
    for lx, ly, lcol in fallen_leaves:
        c.set(lx, ly, lcol)

    return c.save("jp-ogv2-rg-maple.png")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    generated = [
        gen_car_kei(),
        gen_car_keitruck(),
        gen_car_sedan(),
        gen_car_van(),
        gen_scooter_pave(),
        gen_pb_bicycle(),
        gen_mc_bike_rack(),
        gen_ug_maint_cart(),
        gen_rg_maple(),
    ]
    for path in generated:
        im = Image.open(path)
        print(f"Generated {path.relative_to(REPO_ROOT)} ({im.size[0]}x{im.size[1]} {im.mode})")


if __name__ == "__main__":
    main()
