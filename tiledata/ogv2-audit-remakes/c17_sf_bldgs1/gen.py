#!/usr/bin/env python3
"""1-pass generator for c17_sf_bldgs1: 6 Gold-standard 3/4 sci-fi station buildings."""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.rect(x, y0, x, y1, c)

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def bevel_box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        hi: tuple[int, int, int, int],
        sh: tuple[int, int, int, int],
        out: tuple[int, int, int, int] | None = None,
    ) -> None:
        if out is not None:
            self.frame(x0, y0, x1, y1, out)
            x0, y0, x1, y1 = x0 + 1, y0 + 1, x1 - 1, y1 - 1
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1 - 1, y0, hi)
        self.vline(x0, y0, y1 - 1, hi)
        self.hline(x0 + 1, x1, y1, sh)
        self.vline(x1, y0 + 1, y1, sh)

    def roof_deck_texture(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        base: tuple[int, int, int, int],
        seam_dark: tuple[int, int, int, int],
        seam_hi: tuple[int, int, int, int],
        speck: tuple[int, int, int, int],
         tile_w: int = 12,
        tile_h: int = 7,
    ) -> None:
        self.rect(x0, y0, x1, y1, base)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                ry = (y - y0) % tile_h
                rx = (x - x0 + ((y - y0) // tile_h) * (tile_w // 2)) % tile_w
                if ry == 0:
                    self.set(x, y, seam_dark)
                elif ry == 1 and rx % 3 == 0:
                    self.set(x, y, seam_hi)
                elif rx == 0:
                    self.set(x, y, seam_dark)
                elif ((x * 7 + y * 13) % 17) == 0:
                    self.set(x, y, speck)
                elif ((x * 11 + y * 5) % 23) == 0:
                    self.set(x, y, seam_hi)

    def draw_hvac_unit(self, x0: int, y0: int, w: int = 12, h: int = 9) -> None:
        x1, y1 = x0 + w - 1, y0 + h - 1
        # Drop shadow onto roof deck
        self.rect(x0 + 1, y0 + 2, x1 + 2, y1 + 1, R["kuro"][1])
        # Outer steel/coolwhite box
        self.frame(x0, y0, x1, y1, R["kuro"][1])
        self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, R["coolwhite"][3])
        self.hline(x0 + 1, x1 - 1, y0 + 1, R["coolwhite"][5])
        self.vline(x0 + 1, y0 + 1, y1 - 1, R["coolwhite"][4])
        self.hline(x0 + 1, x1 - 1, y1 - 1, R["coolwhite"][1])
        # Circular fan housing on left side
        fx0, fy0 = x0 + 2, y0 + 2
        fw = min(6, h - 3)
        self.rect(fx0, fy0, fx0 + fw, fy0 + fw - 1, R["kuro"][0])
        # Corner rounding of fan pit
        self.set(fx0, fy0, R["coolwhite"][2])
        self.set(fx0 + fw, fy0, R["coolwhite"][2])
        self.set(fx0, fy0 + fw - 1, R["coolwhite"][1])
        self.set(fx0 + fw, fy0 + fw - 1, R["coolwhite"][1])
        # Fan blades cross
        cx, cy = fx0 + fw // 2, fy0 + (fw - 1) // 2
        self.hline(fx0 + 1, fx0 + fw - 1, cy, R["steel"][4])
        self.vline(cx, fy0 + 1, fy0 + fw - 2, R["steel"][4])
        self.set(cx, cy, R["coolwhite"][5])
        # Control panel & LEDs on right
        if w >= 11:
            self.set(x1 - 2, y0 + 2, R["green"][4])
            self.set(x1 - 2, y0 + 4, R["kuro"][1])
            self.set(x1 - 2, y0 + 6, R["kuro"][1])

    def draw_ground_shadow(self, bx0: int, by0: int, bx1: int, by1: int, right_w: int = 3, bot_h: int = 2) -> None:
        # Right cast shadow starting slightly below top parapet
        sy0 = by0 + 5
        for y in range(sy0, by1 + 1):
            for dx in range(1, right_w + 1):
                c = R["kuro"][0] if dx <= 2 else R["ink"][0]
                self.set(bx1 + dx, y, c)
        # Bottom shadow strip
        for dy in range(1, bot_h + 1):
            c = R["kuro"][0] if dy == 1 else R["ink"][0]
            self.hline(bx0 + 2, bx1 + right_w - (dy - 1), by1 + dy, c)

    def save(self, name: str) -> None:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        self.im.save(OUT_DIR / name)


# ---------------------------------------------------------------------------
# 1. sf-ogv2-hab-block.png (96x80, 6x5)
# ---------------------------------------------------------------------------
def build_hab_block() -> None:
    c = Canvas(96, 80)
    bx0, by0, bx1, by1 = 2, 5, 91, 77
    c.draw_ground_shadow(bx0, by0, bx1, by1, right_w=4, bot_h=2)

    # Outer building silhouette frame
    c.rect(bx0, by0, bx1, by1, R["kuro"][1])

    # --- ROOFTOP (y=5..28, ~30% height) ---
    # Parapet walls
    c.hline(bx0 + 1, bx1 - 1, 5, R["coolwhite"][4])
    c.hline(bx0 + 1, bx1 - 1, 6, R["coolwhite"][2])
    c.hline(bx0 + 2, bx1 - 2, 7, R["kuro"][2])  # back parapet inner face
    # Left & right parapet walls
    c.vline(bx0 + 1, 6, 26, R["coolwhite"][4])
    c.vline(bx0 + 2, 6, 26, R["coolwhite"][2])
    c.vline(bx1 - 2, 6, 26, R["coolwhite"][3])
    c.vline(bx1 - 1, 6, 26, R["coolwhite"][1])

    # Recessed roof deck (x=5..88, y=8..25)
    c.roof_deck_texture(5, 8, 88, 25, R["asphalt"][2], R["asphalt"][1], R["asphalt"][3], R["steel"][2], 12, 6)
    # Inner cast shadow from back & left parapet
    c.hline(5, 88, 8, R["kuro"][0])
    c.vline(5, 8, 25, R["kuro"][0])

    # Steel catwalk grating path across roof
    c.rect(26, 20, 62, 23, R["steel"][2])
    for gx in range(27, 62, 2):
        c.vline(gx, 21, 22, R["kuro"][1])
    c.hline(26, 62, 20, R["steel"][4])

    # Rooftop Stairwell / Access Bulkhead protruding above rear parapet (x=7..25, y=1..17)
    c.rect(9, 4, 27, 18, R["kuro"][0])  # drop shadow
    c.frame(7, 1, 25, 3, R["kuro"][1])
    c.hline(8, 24, 1, R["coolwhite"][5])
    c.hline(8, 24, 2, R["coolwhite"][3])
    c.frame(8, 3, 24, 16, R["kuro"][1])
    c.rect(9, 4, 23, 15, R["steel"][3])
    c.vline(9, 4, 15, R["steel"][5])
    c.hline(9, 23, 4, R["kuro"][2])  # eave shadow
    # Louvers on left of bulkhead
    for ly in (6, 8, 10):
        c.hline(11, 15, ly, R["kuro"][1])
        c.hline(11, 15, ly + 1, R["steel"][4])
    # Steel access door on right of bulkhead
    c.frame(17, 6, 22, 15, R["kuro"][1])
    c.rect(18, 7, 21, 14, R["kawara"][3])
    c.set(20, 11, R["yellow"][4])  # door latch
    c.set(19, 5, R["orange"][4])   # amber bulkhead light

    # Twin HVAC Units (x=29..41, x=44..56, y=9..17)
    c.draw_hvac_unit(29, 9, 12, 9)
    c.draw_hvac_unit(44, 9, 12, 9)
    # Coolant conduit pipes linking bulkhead -> HVACs
    c.hline(25, 28, 12, R["steel"][5])
    c.hline(25, 28, 13, R["steel"][2])
    c.hline(41, 43, 12, R["steel"][5])
    c.hline(41, 43, 13, R["steel"][2])

    # Tilted Solar Array on right roof deck (x=60..85, y=7..21)
    c.rect(61, 9, 86, 22, R["kuro"][0])  # drop shadow
    c.frame(60, 7, 85, 20, R["steel"][4])
    c.rect(61, 8, 84, 19, R["navy"][1])
    # Solar cells + specular glints
    for sy in (8, 12, 16):
        c.hline(61, 84, sy + 3, R["steel"][3])
    for sx in (66, 72, 78):
        c.vline(sx, 8, 19, R["steel"][4])
    for cell_x in (61, 67, 73, 79):
        for cell_y in (8, 12, 16):
            c.rect(cell_x + 1, cell_y, cell_x + 4, cell_y + 2, R["blue"][1])
            c.set(cell_x + 1, cell_y, R["glass"][5])
            c.set(cell_x + 2, cell_y + 1, R["blue"][3])
    # Support legs under front of solar rack
    for lx in (62, 72, 83):
        c.vline(lx, 20, 22, R["steel"][4])

    # Comms Antenna Mast protruding into sky (x=80..86, y=0..12)
    c.vline(82, 1, 11, R["steel"][4])
    c.vline(83, 2, 11, R["kuro"][1])
    c.hline(79, 85, 3, R["steel"][5])
    c.hline(80, 84, 6, R["steel"][4])
    c.set(82, 0, R["red"][4])
    c.set(82, 1, R["orange"][5])

    # Roof front parapet wall + overhanging cornice (y=25..29)
    # Small roof spotlights along parapet
    for lx in (14, 34, 52, 72):
        c.rect(lx, 24, lx + 2, 25, R["steel"][4])
        c.set(lx + 1, 25, R["yellow"][5])
    c.hline(1, 92, 26, R["kuro"][1])
    c.hline(1, 92, 27, R["white"][5])
    c.hline(1, 92, 28, R["coolwhite"][3])
    c.hline(2, 91, 29, R["orange"][3])  # colony warm accent stripe under cornice
    c.hline(3, 90, 30, R["kuro"][0])    # deep cornice shadow onto facade

    # --- FACADE BODY (y=31..58, 2 residential floors) ---
    c.rect(3, 31, 90, 58, R["coolwhite"][3])
    # Horizontal panel seams + floor spandrel girder (y=44..46)
    for py in (35, 39, 51, 55):
        c.hline(3, 90, py, R["coolwhite"][2])
    c.hline(3, 90, 44, R["kuro"][2])
    c.hline(3, 90, 45, R["steel"][4])
    c.hline(3, 90, 46, R["kuro"][1])

    # Vertical Structural Titanium Ribs / Pilasters
    for rx in (3, 31, 60, 88):
        rw = 3 if rx in (3, 88) else 3
        c.rect(rx, 31, rx + rw - 1, 58, R["steel"][3])
        c.vline(rx, 31, 58, R["steel"][5])
        c.vline(rx + rw - 1, 31, 58, R["kuro"][2])
        for ry in (33, 40, 48, 55):
            c.set(rx + 1, ry, R["kuro"][1])

    # Helper for recessed warm-lit apartment viewport + metal sun-visor
    def draw_hab_viewport(wx0: int, wy0: int, wx1: int, wy1: int, variant: int) -> None:
        # Angled overhanging metal sun-visor hood
        c.hline(wx0 - 1, wx1 + 1, wy0 - 1, R["kuro"][1])
        c.hline(wx0 - 1, wx1 + 1, wy0, R["steel"][5])
        c.hline(wx0, wx1, wy0 + 1, R["kawara"][3])
        c.set(wx0 - 1, wy0 + 1, R["kuro"][1])
        c.set(wx1 + 1, wy0 + 1, R["kuro"][1])
        # Window outer frame
        c.frame(wx0, wy0 + 2, wx1, wy1, R["kuro"][1])
        # Recessed warm interior glow
        ix0, iy0, ix1, iy1 = wx0 + 1, wy0 + 3, wx1 - 1, wy1 - 1
        c.rect(ix0, iy0, ix1, iy1, R["cream"][4])
        c.hline(ix0, ix1, iy0, R["orange"][2])  # visor soffit shadow inside glass
        c.hline(ix0, ix1, iy0 + 1, R["yellow"][4])
        # Lower interior wall / desk band
        c.rect(ix0, iy1 - 2, ix1, iy1, R["orange"][3])
        # Ceiling warm pendant light
        mid = (ix0 + ix1) // 2
        c.set(mid, iy0 + 1, R["yellow"][5])
        c.set(mid - 1, iy0 + 1, R["yellow"][5])
        # Lived-in interior details by variant
        if variant % 3 == 0:
            # Hydroponic green plant + bunk shelf
            c.rect(ix0 + 1, iy1 - 2, ix0 + 3, iy1, R["green"][3])
            c.set(ix0 + 2, iy1 - 3, R["green"][5])
            c.rect(ix1 - 5, iy1 - 1, ix1 - 1, iy1, R["wood"][3])
        elif variant % 3 == 1:
            # Curtain blind on right + warm monitor on left
            c.rect(ix1 - 3, iy0 + 1, ix1, iy1 - 1, R["kawara"][4])
            c.rect(ix0 + 2, iy1 - 2, ix0 + 5, iy1 - 1, R["teal"][4])
        else:
            # Bunk bed / table silhouette
            c.rect(ix0 + 2, iy1 - 2, ix0 + 7, iy1, R["wood"][2])
            c.set(ix0 + 4, iy1 - 3, R["white"][6])
            c.rect(ix1 - 3, iy1 - 2, ix1 - 1, iy1, R["green"][2])
        # Vertical mullion divider & glass glint
        c.vline(mid + 2, iy0, iy1, R["kuro"][2])
        c.set(ix0 + 1, iy0 + 2, R["white"][6])
        c.set(ix0 + 2, iy0 + 3, R["cream"][6])
        # Bottom metal sill
        c.hline(wx0 - 1, wx1 + 1, wy1 + 1, R["coolwhite"][5])

    # 2 floors x 3 bays of apartment viewports
    bays = [(8, 28), (36, 57), (65, 85)]
    for bi, (wx0, wx1) in enumerate(bays):
        draw_hab_viewport(wx0, 32, wx1, 42, bi)
        draw_hab_viewport(wx0, 47, wx1, 56, bi + 1)

    # --- GROUND FLOOR (y=59..77) ---
    c.hline(3, 90, 58, R["kuro"][1])
    c.hline(3, 90, 59, R["steel"][4])
    c.rect(3, 60, 90, 76, R["kawara"][2])
    # Plinth base strip
    c.rect(3, 74, 90, 76, R["kuro"][2])
    c.hline(3, 90, 74, R["steel"][3])

    # Left Ground Bay: Colony Life-Support Tanks + Gauge (x=7..28, y=62..75)
    c.frame(7, 62, 28, 74, R["kuro"][1])
    c.rect(8, 63, 27, 73, R["kuro"][0])
    for tx in (10, 16):
        c.rect(tx, 64, tx + 4, 73, R["coolwhite"][3])
        c.vline(tx + 1, 64, 73, R["white"][5])
        c.vline(tx + 4, 64, 73, R["coolwhite"][1])
        c.hline(tx, tx + 4, 66, R["orange"][3])
    # Pipe + pressure monitor
    c.rect(22, 65, 26, 69, R["teal"][2])
    c.set(23, 66, R["teal"][5])
    c.set(25, 67, R["green"][4])
    c.hline(22, 26, 71, R["steel"][4])

    # Central Ground Entry Airlock with Projecting Amber Canopy (x=32..61, y=58..77)
    # Projecting Amber Canopy
    c.frame(31, 58, 62, 62, R["kuro"][1])
    c.hline(32, 61, 59, R["orange"][5])
    c.hline(32, 61, 60, R["orange"][3])
    c.hline(32, 61, 61, R["yellow"][5])  # glowing warm canopy light bar
    for sx in range(34, 60, 4):
        c.vline(sx, 59, 60, R["orange"][1])
    # Heavy chamfered airlock frame
    c.frame(34, 63, 59, 76, R["kuro"][1])
    c.rect(35, 64, 58, 75, R["steel"][4])
    c.rect(37, 65, 56, 75, R["kuro"][1])
    # Twin sliding airlock doors with warm lobby glass
    c.rect(38, 66, 46, 75, R["steel"][3])
    c.rect(48, 66, 55, 75, R["steel"][3])
    c.vline(46, 66, 75, R["yellow"][3])  # center hazard seal
    c.vline(47, 66, 75, R["kuro"][0])
    # Lobby viewports inside airlock doors
    c.rect(40, 67, 44, 72, R["yellow"][4])
    c.hline(40, 44, 67, R["orange"][3])
    c.set(41, 68, R["white"][6])
    c.rect(50, 67, 53, 72, R["yellow"][4])
    c.hline(50, 53, 67, R["orange"][3])
    c.set(51, 68, R["white"][6])
    # Threshold step
    c.hline(33, 60, 76, R["coolwhite"][4])
    c.hline(33, 60, 77, R["steel"][2])
    # Keycard pad beside airlock
    c.rect(61, 67, 63, 71, R["kuro"][1])
    c.set(62, 68, R["green"][4])
    c.set(62, 69, R["orange"][4])

    # Right Ground Bay: Parcel/Directory Alcove + "04" Stencil (x=66..86, y=62..75)
    c.frame(66, 62, 86, 74, R["kuro"][1])
    c.rect(67, 63, 85, 73, R["kuro"][1])
    # Glowing directory map screen
    c.frame(68, 64, 76, 71, R["steel"][3])
    c.rect(69, 65, 75, 70, R["glass"][2])
    c.hline(70, 74, 66, R["glass"][5])
    c.hline(70, 73, 68, R["orange"][4])
    # Locker grid
    for lx in (78, 81):
        for ly in (64, 68):
            c.rect(lx, ly, lx + 2, ly + 2, R["steel"][3])
            c.set(lx + 1, ly + 1, R["coolwhite"][5])

    c.save("sf-ogv2-hab-block.png")


# ---------------------------------------------------------------------------
# 2. sf-ogv2-cargo-hangar.png (112x80, 7x5)
# ---------------------------------------------------------------------------
def build_cargo_hangar() -> None:
    c = Canvas(112, 80)
    bx0, by0, bx1, by1 = 2, 3, 107, 77
    c.draw_ground_shadow(bx0, 6, bx1, by1, right_w=4, bot_h=2)

    # Curved / Stepped Reinforced Barrel Roof Silhouette (y=2..28, ~33% height)
    for y in range(3, 29):
        inset = 0
        if y == 3:
            inset = 8
        elif y == 4:
            inset = 5
        elif y == 5:
            inset = 3
        elif y in (6, 7):
            inset = 1
        x_l, x_r = bx0 + inset, bx1 - inset
        c.hline(x_l, x_r, y, R["kuro"][1])
        # Shading gradient from bright crown (y=5..12) to darker front slope (y=19..27)
        if y == 3:
            fill = R["steel"][5]
        elif y <= 6:
            fill = R["tile"][5]
        elif y <= 12:
            fill = R["tile"][4]
        elif y <= 18:
            fill = R["tile"][3]
        elif y <= 23:
            fill = R["tile"][2]
        else:
            fill = R["kawara"][2]
        if y > 3:
            c.hline(x_l + 1, x_r - 1, y, fill)

    # Longitudinal seam lines across curved roof deck
    for ry in (8, 13, 18, 23):
        c.hline(5, 104, ry, R["tile"][1])
        if ry <= 18:
            c.hline(5, 104, ry + 1, R["steel"][5] if ry <= 13 else R["tile"][4])

    # Heavy Transverse Structural Arch Ribs across curved roof
    for rx in (12, 28, 44, 65, 81, 97):
        y_top = 3 if 12 < rx < 97 else 5
        c.vline(rx, y_top, 26, R["steel"][5])
        c.vline(rx + 1, y_top, 26, R["steel"][3])
        c.vline(rx + 2, y_top + 1, 26, R["kuro"][1])

    # Central Roof Gantry Spine (x=46..63, y=2..11)
    c.frame(46, 2, 63, 10, R["kuro"][1])
    c.rect(47, 3, 62, 9, R["steel"][3])
    c.hline(47, 62, 3, R["coolwhite"][4])
    for gx in range(49, 62, 3):
        c.vline(gx, 5, 8, R["kuro"][1])

    # Twin Heavy Roof Exhaust Vents / Turbine Cowls (x=17..35 and x=74..92, y=9..20)
    for vx0 in (17, 74):
        vx1 = vx0 + 17
        c.rect(vx0 + 1, 11, vx1 + 2, 21, R["kuro"][0])  # drop shadow
        c.frame(vx0, 9, vx1, 19, R["kuro"][1])
        c.rect(vx0 + 1, 10, vx1 - 1, 18, R["steel"][4])
        c.hline(vx0 + 1, vx1 - 1, 10, R["coolwhite"][4])
        # Twin dark exhaust louver pits
        for px in (vx0 + 2, vx0 + 10):
            c.rect(px, 12, px + 5, 17, R["kuro"][0])
            c.hline(px + 1, px + 4, 13, R["steel"][3])
            c.hline(px + 1, px + 4, 15, R["steel"][3])
        # Orange heat pipe on side
        c.hline(vx0 + 2, vx1 - 2, 18, R["orange"][3])

    # 4 Glowing Roof Warning Beacons
    for bx_beacon, by_beacon in ((9, 5), (48, 1), (61, 1), (100, 5)):
        c.rect(bx_beacon - 1, by_beacon + 1, bx_beacon + 1, by_beacon + 3, R["kuro"][1])
        c.set(bx_beacon, by_beacon, R["yellow"][5])
        c.set(bx_beacon, by_beacon + 1, R["orange"][4])
        c.set(bx_beacon - 1, by_beacon + 1, R["red"][4])

    # Heavy Overhanging Hangar Eaves Girder (y=26..30)
    c.frame(1, 26, 108, 29, R["kuro"][1])
    c.hline(2, 107, 27, R["steel"][5])
    c.hline(2, 107, 28, R["steel"][3])
    # Floodlight pods mounted along eaves
    for fx in (22, 45, 68, 92):
        c.rect(fx, 28, fx + 3, 29, R["kuro"][1])
        c.hline(fx + 1, fx + 2, 29, R["yellow"][5])
    c.hline(3, 106, 30, R["kuro"][0])  # deep shadow under eaves

    # --- MAIN HANGAR FACADE (y=30..77) ---
    c.frame(bx0, 30, bx1, by1, R["kuro"][1])
    c.rect(bx0 + 1, 31, bx1 - 1, by1 - 1, R["kawara"][3])

    # Heavy Armored Buttress Piers (left x=3..12, divider x=78..83, right x=102..106)
    for px0, px1 in ((3, 12), (78, 83), (102, 106)):
        c.rect(px0, 31, px1, 76, R["steel"][3])
        c.vline(px0, 31, 76, R["steel"][5])
        c.vline(px1, 31, 76, R["kuro"][1])
        for ry in range(36, 74, 8):
            c.hline(px0 + 1, px1 - 1, ry, R["kuro"][2])
            c.hline(px0 + 1, px1 - 1, ry + 1, R["steel"][4])
        # Reinforced dark steel foot bumper
        c.rect(px0, 71, px1, 76, R["kuro"][2])
        c.hline(px0, px1, 71, R["yellow"][3])

    # --- MASSIVE RECESSED BLAST-SHUTTER BAY DOOR (x=13..77, y=33..77) ---
    # Outer hazard chevron portal frame (yellow + dark kuro, ZERO #000000!)
    c.frame(13, 33, 77, 77, R["kuro"][1])
    # Top hazard chevron header (y=34..37)
    for y in range(34, 38):
        for x in range(14, 77):
            stripe = ((x + y) // 3) % 2
            c.set(x, y, R["yellow"][4] if stripe == 0 else R["kuro"][1])
    # Left & right vertical hazard jambs (x=14..16 and x=74..76)
    for y in range(38, 77):
        for x in list(range(14, 17)) + list(range(74, 77)):
            stripe = ((x + y) // 3) % 2
            c.set(x, y, R["yellow"][3] if stripe == 0 else R["kuro"][1])

    # Deep 3px recessed soffit shadow inside bay portal (x=17..73, y=38..40)
    c.frame(17, 38, 73, 77, R["kuro"][0])
    c.rect(18, 39, 72, 41, R["kuro"][0])

    # Heavy Ribbed Steel Blast-Shutter Door (x=18..72, y=41..65)
    c.rect(18, 41, 72, 65, R["steel"][2])
    for sy in range(42, 65, 4):
        c.hline(18, 72, sy, R["steel"][4])
        c.hline(18, 72, sy + 1, R["steel"][3])
        c.hline(18, 72, sy + 2, R["kuro"][2])
        c.hline(18, 72, sy + 3, R["kuro"][1])
    # Vertical structural shutter tracks & center locking spine
    for vx in (26, 44, 45, 46, 64):
        c.vline(vx, 41, 65, R["kuro"][1] if vx in (26, 64, 45) else R["steel"][4])
    # Stencil "02" in yellow on shutter left panel
    # '0' at x=31..34, y=49..55; '2' at x=36..39, y=49..55
    c.frame(31, 49, 34, 55, R["yellow"][4])
    c.hline(36, 39, 49, R["yellow"][4])
    c.vline(39, 49, 52, R["yellow"][4])
    c.hline(36, 39, 52, R["yellow"][4])
    c.vline(36, 52, 55, R["yellow"][4])
    c.hline(36, 39, 55, R["yellow"][4])

    # Bottom edge of partially-raised blast shutter (y=64..66)
    c.hline(18, 72, 64, R["yellow"][4])
    c.hline(18, 72, 65, R["kuro"][0])

    # Partially-open Hangar Interior Depth (x=18..72, y=66..76)
    c.rect(18, 66, 72, 76, R["kuro"][0])
    c.rect(18, 73, 72, 76, R["tarmac"][1])  # hangar floor
    # Glowing interior ceiling strip & cargo crates inside bay
    c.hline(24, 38, 67, R["orange"][4])
    c.hline(52, 66, 67, R["orange"][4])
    # Orange/steel orbital cargo container inside hangar (x=23..35, y=69..75)
    c.frame(23, 69, 35, 75, R["kuro"][1])
    c.rect(24, 70, 34, 74, R["orange"][3])
    c.hline(24, 34, 70, R["orange"][4])
    c.vline(29, 70, 74, R["kuro"][1])
    # Blue/teal cryo crate stack on right (x=54..65, y=70..75)
    c.rect(54, 70, 64, 75, R["tile"][3])
    c.hline(54, 64, 70, R["glass"][5])
    # Tarmac floor guide dashes
    for gx in range(20, 71, 6):
        c.hline(gx, gx + 2, 76, R["yellow"][3])

    # --- SIDE CONTROL BOOTH & PERSONNEL ENTRY (x=84..101, y=34..76) ---
    # Upper recessed control booth observation window (x=85..100, y=36..52)
    c.hline(84, 101, 35, R["steel"][5])  # sun hood
    c.hline(84, 101, 36, R["kuro"][1])
    c.frame(85, 37, 100, 52, R["kuro"][1])
    c.rect(86, 38, 99, 51, R["glass"][1])
    c.hline(86, 99, 38, R["kuro"][0])  # hood shadow
    # Glowing radar & telemetry consoles inside booth
    c.rect(87, 46, 98, 50, R["kuro"][2])
    c.rect(88, 43, 92, 46, R["teal"][3])
    c.set(89, 44, R["teal"][5])
    c.set(91, 45, R["green"][4])
    c.rect(94, 44, 97, 46, R["orange"][3])
    c.set(95, 44, R["yellow"][5])
    # Mullion bar + glass specular glint
    c.vline(93, 38, 51, R["kuro"][1])
    c.set(87, 40, R["glass"][5])
    c.set(88, 41, R["glass"][4])
    c.hline(85, 100, 53, R["steel"][5])  # sill

    # Lower Personnel Airlock Door & Fuel Pipes (y=56..76)
    c.frame(87, 57, 97, 75, R["kuro"][1])
    c.rect(88, 58, 96, 74, R["steel"][3])
    c.vline(88, 58, 74, R["steel"][5])
    c.frame(90, 60, 94, 65, R["kuro"][1])
    c.rect(91, 61, 93, 64, R["glass"][4])
    c.set(95, 67, R["yellow"][4])
    c.hline(86, 98, 76, R["coolwhite"][3])
    # Vertical orange conduit pipe beside door
    c.vline(99, 55, 74, R["orange"][3])
    c.vline(100, 55, 74, R["orange"][1])

    c.save("sf-ogv2-cargo-hangar.png")


# ---------------------------------------------------------------------------
# 3. sf-ogv2-street-clinic.png (64x64, 4x4)
# ---------------------------------------------------------------------------
def build_street_clinic() -> None:
    c = Canvas(64, 64)
    bx0, by0, bx1, by1 = 2, 3, 59, 61
    c.draw_ground_shadow(bx0, by0, bx1, by1, right_w=4, bot_h=2)

    c.rect(bx0, by0, bx1, by1, R["kuro"][1])

    # --- ROOFTOP DECK (y=3..21, ~30% height) ---
    # Crisp white ceramic parapet
    c.hline(bx0 + 1, bx1 - 1, 3, R["white"][6])
    c.hline(bx0 + 1, bx1 - 1, 4, R["coolwhite"][4])
    c.hline(bx0 + 2, bx1 - 2, 5, R["coolwhite"][1])
    c.vline(bx0 + 1, 4, 19, R["white"][6])
    c.vline(bx0 + 2, 4, 19, R["coolwhite"][3])
    c.vline(bx1 - 2, 4, 19, R["coolwhite"][4])
    c.vline(bx1 - 1, 4, 19, R["coolwhite"][2])

    # Clean recessed roof deck (x=5..56, y=6..19)
    c.roof_deck_texture(5, 6, 56, 19, R["pavement"][2], R["pavement"][1], R["pavement"][3], R["coolwhite"][1], 10, 5)
    c.hline(5, 56, 6, R["kuro"][1])
    c.vline(5, 6, 19, R["kuro"][1])

    # Left Cryo-Vent / Bio-Filtration Unit (x=7..25, y=1..16)
    c.rect(8, 5, 26, 17, R["kuro"][1])  # drop shadow
    # Twin vertical cryo tanks protruding at y=1..14
    for tx in (8, 14):
        c.frame(tx, 1, tx + 5, 14, R["kuro"][1])
        c.rect(tx + 1, 2, tx + 4, 13, R["glass"][5])
        c.vline(tx + 1, 2, 13, R["white"][6])
        c.vline(tx + 4, 2, 13, R["teal"][3])
        c.hline(tx + 1, tx + 4, 5, R["coolwhite"][4])
        c.hline(tx + 1, tx + 4, 10, R["coolwhite"][4])
    # Filtration fan box attached right (x=20..26, y=7..15)
    c.draw_hvac_unit(19, 7, 9, 8)
    # Coolant pipe
    c.hline(13, 19, 12, R["teal"][4])

    # Right Med-Evac Helipad / Red-Cross Beacon Pad (x=31..54, y=7..18)
    c.frame(31, 7, 54, 18, R["teal"][3])
    c.rect(32, 8, 53, 17, R["pavement"][1])
    # White octagonal circle + crisp Red Cross
    c.rect(38, 9, 47, 16, R["white"][5])
    c.set(38, 9, R["pavement"][1])
    c.set(47, 9, R["pavement"][1])
    c.set(38, 16, R["pavement"][1])
    c.set(47, 16, R["pavement"][1])
    # Red Cross inside pad
    c.rect(42, 10, 43, 15, R["red"][3])
    c.rect(40, 12, 45, 13, R["red"][3])
    c.set(42, 10, R["red"][4])
    # Corner glowing teal/red beacon lights
    for cx, cy in ((32, 8), (53, 8), (32, 17), (53, 17)):
        c.set(cx, cy, R["teal"][5])
    # Upright rooftop emergency beacon on right parapet (x=54..56, y=1..6)
    c.vline(55, 2, 5, R["coolwhite"][4])
    c.set(55, 1, R["red"][4])
    c.set(55, 0, R["red"][5])

    # Front Ceramic Cornice + Teal Accent Stripe (y=20..23)
    c.hline(1, 60, 20, R["kuro"][1])
    c.hline(1, 60, 21, R["white"][6])
    c.hline(2, 59, 22, R["teal"][3])
    c.hline(3, 58, 23, R["coolwhite"][1])  # soft cornice shadow on white ceramic

    # --- FACADE BODY (y=24..43) ---
    c.rect(3, 24, 58, 60, R["white"][5])
    # Subtle ceramic panel grid seams
    for py in (29, 35, 52):
        c.hline(3, 58, py, R["coolwhite"][3])
    for px in (18, 31, 43):
        c.vline(px, 24, 36, R["coolwhite"][3])

    # Outer vertical Teal-and-Ceramic Architectural Ribs
    c.rect(3, 24, 5, 60, R["coolwhite"][4])
    c.vline(5, 24, 60, R["teal"][3])
    c.rect(56, 24, 58, 60, R["coolwhite"][3])
    c.vline(56, 24, 60, R["teal"][3])

    # Upper Ward Windows (x=8..27 and x=34..53, y=25..34)
    for wx0, wx1 in ((8, 27), (34, 53)):
        c.hline(wx0 - 1, wx1 + 1, 25, R["teal"][2])
        c.frame(wx0, 26, wx1, 34, R["coolwhite"][0])
        c.rect(wx0 + 1, 27, wx1 - 1, 33, R["glass"][3])
        c.hline(wx0 + 1, wx1 - 1, 27, R["teal"][1])
        # Clean bright ward interior + biotelemetry monitor pulse
        c.rect(wx0 + 2, 30, wx0 + 8, 33, R["white"][6])
        c.rect(wx1 - 7, 29, wx1 - 2, 32, R["teal"][1])
        c.set(wx1 - 6, 30, R["teal"][5])
        c.set(wx1 - 5, 29, R["green"][5])
        c.set(wx1 - 4, 31, R["teal"][5])
        c.set(wx1 - 3, 30, R["teal"][5])
        c.vline((wx0 + wx1) // 2, 27, 33, R["coolwhite"][1])
        c.set(wx0 + 2, 28, R["white"][6])
        c.hline(wx0, wx1, 35, R["white"][6])

    # --- MEDICAL CROSS FASCIA SIGNBOARD (x=7..54, y=36..44) ---
    c.frame(7, 36, 54, 44, R["kuro"][1])
    c.frame(8, 37, 53, 43, R["white"][6])
    c.rect(9, 38, 52, 42, R["teal"][0])
    # Bold Red-and-White Medical Cross badge on left (x=11..19, y=37..43)
    c.rect(11, 37, 19, 43, R["white"][6])
    c.rect(14, 38, 16, 42, R["red"][3])
    c.rect(12, 39, 18, 41, R["red"][3])
    c.set(14, 38, R["red"][4])
    # Glowing Teal ECG Heartbeat Line + "MED" pixel glyphs across fascia (x=22..50)
    c.hline(22, 26, 40, R["teal"][4])
    c.set(27, 39, R["teal"][5])
    c.set(28, 38, R["white"][6])
    c.set(29, 41, R["teal"][5])
    c.set(30, 39, R["teal"][5])
    c.hline(31, 35, 40, R["teal"][4])
    # Crisp pixel letters: C L I N I C / M E D bars
    # 'M' (37..41), 'E' (43..46), 'D' (48..51) at y=38..42
    c.vline(37, 38, 42, R["white"][6])
    c.vline(41, 38, 42, R["white"][6])
    c.set(38, 39, R["white"][6])
    c.set(39, 40, R["white"][6])
    c.set(40, 39, R["white"][6])
    c.vline(43, 38, 42, R["white"][6])
    for ey in (38, 40, 42):
        c.hline(43, 46, ey, R["white"][6])
    c.vline(48, 38, 42, R["white"][6])
    c.hline(48, 50, 38, R["white"][6])
    c.hline(48, 50, 42, R["white"][6])
    c.vline(51, 39, 41, R["white"][6])

    # --- GROUND FLOOR STOREFRONT & TEAL SLIDING DOORS (y=45..61) ---
    # Projecting translucent teal-and-white canopy (y=45..47)
    c.frame(5, 45, 56, 47, R["teal"][1])
    c.hline(6, 55, 46, R["teal"][4])
    c.hline(6, 55, 47, R["teal"][5])
    for cx in range(9, 54, 5):
        c.set(cx, 46, R["white"][6])

    # Central Glowing Teal Glass Sliding Doors (x=19..42, y=48..60)
    c.frame(19, 48, 42, 60, R["kuro"][1])
    c.rect(20, 49, 41, 59, R["teal"][3])
    # Interior bright clinic reception glow visible through glass
    c.rect(21, 50, 29, 59, R["teal"][5])
    c.rect(32, 50, 40, 59, R["teal"][5])
    c.hline(21, 40, 50, R["teal"][2])  # canopy shadow
    # Reception desk inside
    c.rect(23, 55, 38, 58, R["white"][6])
    c.hline(23, 38, 56, R["teal"][3])
    # Center sliding seam + sensor bar
    c.vline(30, 49, 59, R["coolwhite"][0])
    c.vline(31, 49, 59, R["kuro"][1])
    # Diagonal specular glints on glass doors
    for d in range(4):
        c.set(22 + d, 51 + d, R["white"][6])
        c.set(34 + d, 51 + d, R["white"][6])
    # Clean clinic step mat
    c.hline(18, 43, 60, R["coolwhite"][4])
    c.hline(18, 43, 61, R["teal"][2])

    # Left Wall: Emergency Med-Kit / Cryo-AED Dispenser (x=8..16, y=49..58)
    c.frame(8, 49, 16, 58, R["coolwhite"][1])
    c.rect(9, 50, 15, 57, R["coolwhite"][5])
    c.rect(10, 51, 14, 54, R["red"][3])
    c.vline(12, 51, 54, R["white"][6])
    c.hline(11, 13, 52, R["white"][6])
    c.hline(10, 14, 56, R["teal"][4])

    # Right Wall: Bio-Triage Status Kiosk (x=45..53, y=49..58)
    c.frame(45, 49, 53, 58, R["coolwhite"][1])
    c.rect(46, 50, 52, 57, R["teal"][1])
    c.hline(47, 51, 51, R["teal"][5])
    c.hline(47, 50, 53, R["green"][4])
    c.hline(47, 51, 55, R["white"][5])

    # Plinth line on flanks
    c.hline(3, 18, 60, R["coolwhite"][2])
    c.hline(43, 58, 60, R["coolwhite"][2])

    c.save("sf-ogv2-street-clinic.png")


# ---------------------------------------------------------------------------
# 4. sf-ogv2-street-drone-garage.png (80x64, 5x4)
# ---------------------------------------------------------------------------
def build_drone_garage() -> None:
    c = Canvas(80, 64)
    bx0, by0, bx1, by1 = 2, 4, 75, 61
    c.draw_ground_shadow(bx0, by0, bx1, by1, right_w=4, bot_h=2)

    c.rect(bx0, by0, bx1, by1, R["kuro"][1])

    # --- ROOFTOP DRONE LANDING PAD DECK (y=4..21, ~30% height) ---
    c.hline(bx0 + 1, bx1 - 1, 4, R["steel"][5])
    c.hline(bx0 + 1, bx1 - 1, 5, R["steel"][3])
    c.vline(bx0 + 1, 5, 20, R["steel"][5])
    c.vline(bx0 + 2, 5, 20, R["steel"][2])
    c.vline(bx1 - 2, 5, 20, R["steel"][4])
    c.vline(bx1 - 1, 5, 20, R["steel"][2])

    # Dark tarmac rooftop deck (x=5..72, y=6..19)
    c.roof_deck_texture(5, 6, 72, 19, R["tarmac"][1], R["asphalt"][0], R["tarmac"][3], R["asphalt"][4], 10, 6)
    c.hline(5, 72, 6, R["kuro"][0])

    # Rooftop Drone Landing Pad with 'H' & Landing Chevron (x=9..47, y=7..18)
    c.frame(9, 7, 47, 18, R["yellow"][3])
    c.rect(10, 8, 46, 17, R["asphalt"][1])
    # Corner cut marks + cyan approach LEDs
    for cx, cy in ((10, 8), (46, 8), (10, 17), (46, 17)):
        c.set(cx, cy, R["glass"][5])
    # Crisp 'H' at x=17..23, y=10..15
    c.vline(17, 10, 15, R["yellow"][4])
    c.vline(18, 10, 15, R["yellow"][5])
    c.vline(22, 10, 15, R["yellow"][5])
    c.vline(23, 10, 15, R["yellow"][4])
    c.hline(19, 21, 12, R["yellow"][5])
    c.hline(19, 21, 13, R["yellow"][4])
    # Landing Chevron '>>' pointing toward charging pylon (x=28..39, y=10..15)
    for step in range(3):
        for off in (0, 6):
            c.set(28 + off + step, 10 + step, R["orange"][4])
            c.set(29 + off + step, 10 + step, R["yellow"][5])
            c.set(28 + off + step, 15 - step, R["orange"][4])
            c.set(29 + off + step, 15 - step, R["yellow"][5])

    # Automated Charging Pylon & Dispatch Radar protruding above parapet (x=52..70, y=0..18)
    c.rect(53, 5, 71, 18, R["kuro"][0])  # shadow
    # Base transformer box
    c.frame(52, 8, 69, 17, R["kuro"][1])
    c.rect(53, 9, 68, 16, R["steel"][3])
    c.hline(53, 68, 9, R["coolwhite"][4])
    # Glowing inductive charging coils
    for cy in (11, 13, 15):
        c.hline(55, 61, cy, R["teal"][5] if cy != 13 else R["glass"][6])
    c.set(65, 11, R["green"][4])
    c.set(65, 13, R["orange"][4])
    # Tall Charging Pylon Mast (x=58..63, y=0..9)
    c.frame(58, 1, 63, 9, R["kuro"][1])
    c.rect(59, 2, 62, 8, R["coolwhite"][4])
    c.hline(59, 62, 4, R["teal"][4])
    c.hline(59, 62, 6, R["teal"][4])
    c.hline(56, 65, 2, R["steel"][5])  # radar crossbar
    c.set(60, 0, R["orange"][5])
    c.set(61, 0, R["yellow"][5])

    # --- FRONT FASCIA GIRDER + AMBER WARNING LIGHTS (y=20..26) ---
    c.hline(1, 76, 20, R["kuro"][1])
    c.hline(1, 76, 21, R["steel"][5])
    c.rect(2, 22, 75, 26, R["kawara"][2])
    c.hline(2, 75, 26, R["kuro"][1])
    # Twin Glowing Amber Warning Lights on outer fascia corners
    for lx in (5, 68):
        c.frame(lx, 22, lx + 4, 25, R["kuro"][1])
        c.rect(lx + 1, 23, lx + 3, 24, R["orange"][4])
        c.set(lx + 2, 23, R["yellow"][5])
    # Fascia dark nameplate (x=13..54, y=22..25)
    c.rect(13, 22, 54, 25, R["kuro"][0])
    # Mini drone glyph + orange bar accents
    c.hline(16, 22, 23, R["orange"][4])
    c.set(19, 24, R["glass"][5])
    for tx in (26, 31, 36, 41, 46):
        c.rect(tx, 23, tx + 3, 24, R["coolwhite"][4])

    # --- MAIN FACADE & WIDE OPEN SERVICE BAY (y=27..61) ---
    c.rect(3, 27, 74, 60, R["kawara"][3])
    # Structural corrugated steel columns
    for px0, px1 in ((3, 10), (55, 58), (71, 74)):
        c.rect(px0, 27, px1, 60, R["steel"][3])
        c.vline(px0, 27, 60, R["steel"][5])
        c.vline(px1, 27, 60, R["kuro"][1])
        # Hazard bumper block at base (y=56..60)
        for y in range(56, 61):
            for x in range(px0, px1 + 1):
                c.set(x, y, R["yellow"][4] if ((x + y) // 2) % 2 == 0 else R["kuro"][1])

    # WIDE OPEN ROLL-UP SERVICE BAY (x=11..54, y=28..61)
    c.frame(11, 28, 54, 61, R["kuro"][1])
    # Partially rolled-up steel shutter slats at top (y=29..34)
    for sy in (29, 31):
        c.hline(12, 53, sy, R["steel"][4])
        c.hline(12, 53, sy + 1, R["kuro"][2])
    c.hline(12, 53, 33, R["yellow"][4])  # shutter safety bottom bar
    c.hline(12, 53, 34, R["kuro"][0])    # deep shadow into bay

    # Illuminated Garage Interior (x=12..53, y=35..60)
    c.rect(12, 35, 53, 50, R["kuro"][1])      # back wall
    c.rect(12, 51, 53, 60, R["pavement"][1])  # workshop floor
    c.hline(12, 53, 51, R["kuro"][0])
    # Overhead warm/cyan workshop LED tube
    c.hline(18, 47, 35, R["glass"][6])
    c.hline(18, 47, 36, R["teal"][3])

    # Back Wall Tool Rack (x=14..30, y=38..47)
    c.frame(14, 38, 30, 47, R["kuro"][0])
    c.rect(15, 39, 29, 46, R["kawara"][1])
    # Hanging wrenches, drivers & red tool chest
    c.vline(17, 40, 44, R["steel"][5])
    c.set(17, 40, R["coolwhite"][5])
    c.vline(20, 40, 45, R["steel"][4])
    c.hline(19, 21, 40, R["steel"][5])
    c.vline(23, 40, 43, R["orange"][4])
    c.vline(26, 40, 44, R["yellow"][4])
    # Red tool cabinet on floor left (x=14..20, y=47..53)
    c.frame(13, 47, 19, 54, R["kuro"][0])
    c.rect(14, 48, 18, 53, R["red"][3])
    c.hline(14, 18, 49, R["white"][5])
    c.hline(14, 18, 51, R["white"][5])

    # Diagnostic Telemetry Screen on back right wall (x=35..50, y=38..46)
    c.frame(35, 38, 50, 46, R["steel"][2])
    c.rect(36, 39, 49, 45, R["teal"][0])
    c.hline(37, 44, 40, R["teal"][5])
    c.hline(37, 42, 42, R["green"][4])
    c.rect(45, 40, 48, 44, R["orange"][3])
    c.set(46, 41, R["yellow"][5])

    # Resting Quad-Rotor Delivery Drone on Hydraulic Work Stand (x=22..47, y=47..59)
    # Yellow hydraulic stand on floor
    c.hline(28, 41, 58, R["yellow"][3])
    c.vline(31, 55, 58, R["steel"][3])
    c.vline(38, 55, 58, R["steel"][3])
    # Rotor arms & circular rotor guards (left x=22..28, right x=41..47)
    c.hline(23, 46, 50, R["steel"][4])
    c.hline(24, 45, 53, R["kuro"][2])
    for rx0 in (21, 42):
        c.frame(rx0, 48, rx0 + 6, 51, R["steel"][5])
        c.hline(rx0 + 1, rx0 + 5, 49, R["glass"][5])  # rotor blade glint
    # Sleek White & Orange Drone Fuselage + Cargo Pod (x=29..40, y=48..55)
    c.frame(29, 48, 40, 54, R["kuro"][0])
    c.rect(30, 49, 39, 52, R["coolwhite"][5])
    c.hline(30, 39, 49, R["white"][6])
    # Glowing cyan sensor visor on front of drone
    c.hline(32, 37, 51, R["glass"][1])
    c.set(34, 51, R["glass"][6])
    c.set(35, 51, R["teal"][5])
    # Underslung orange delivery parcel pod
    c.rect(31, 53, 38, 55, R["orange"][4])
    c.hline(32, 37, 53, R["yellow"][4])
    # Bay threshold floor guide lines
    c.hline(12, 53, 60, R["steel"][3])
    for gx in (15, 25, 35, 45):
        c.hline(gx, gx + 3, 59, R["yellow"][3])

    # --- RIGHT SIDE BATTERY SWAP & DISPATCH LOCKER BAY (x=59..70, y=29..59) ---
    c.frame(59, 29, 70, 59, R["kuro"][1])
    c.rect(60, 30, 69, 58, R["kuro"][2])
    # Dispatch terminal screen
    c.rect(61, 31, 68, 38, R["glass"][2])
    c.hline(62, 67, 32, R["glass"][5])
    c.hline(62, 66, 35, R["orange"][4])
    # Modular Drone Battery Swap Cells with green/amber charge LEDs
    for by_cell in (41, 46, 51):
        for bx_cell in (61, 65):
            c.rect(bx_cell, by_cell, bx_cell + 3, by_cell + 3, R["orange"][3])
            c.set(bx_cell + 1, by_cell + 1, R["green"][4] if (bx_cell + by_cell) % 2 == 0 else R["yellow"][5])

    c.save("sf-ogv2-street-drone-garage.png")


# ---------------------------------------------------------------------------
# 5. sf-ogv2-street-transit-station.png (96x64, 6x4)
# ---------------------------------------------------------------------------
def build_transit_station() -> None:
    c = Canvas(96, 64)
    bx0, by0, bx1, by1 = 2, 3, 91, 61
    c.draw_ground_shadow(bx0, 6, bx1, by1, right_w=4, bot_h=2)

    # --- SLEEK OVERHANGING CURVED CANOPY ROOF (y=2..25, ~35% height) ---
    # Aerodynamic rounded outer canopy roof deck
    for y in range(2, 20):
        inset = 0
        if y == 2:
            inset = 6
        elif y == 3:
            inset = 3
        elif y == 4:
            inset = 1
        xl, xr = bx0 + inset, bx1 - inset
        c.hline(xl, xr, y, R["kuro"][1])
        if y == 2:
            continue
        shade = R["white"][5] if y <= 5 else (R["coolwhite"][4] if y <= 11 else R["coolwhite"][3])
        c.hline(xl + 1, xr - 1, y, shade)

    # Recessed central roof trough (x=8..85, y=6..17)
    c.frame(8, 6, 85, 17, R["coolwhite"][1])
    c.rect(9, 7, 84, 16, R["steel"][2])

    # Curved Central Glass Concourse Skylight Dome (x=25..68, y=5..16)
    c.frame(25, 5, 68, 16, R["kuro"][1])
    c.rect(26, 6, 67, 15, R["glass"][2])
    c.hline(26, 67, 6, R["glass"][5])
    c.hline(26, 67, 7, R["glass"][4])
    c.hline(26, 67, 14, R["glass"][1])
    # Curved white structural skylight ribs + diagonal specular highlights
    for rx in range(32, 66, 7):
        c.vline(rx, 6, 15, R["coolwhite"][5])
        c.set(rx - 2, 8, R["white"][6])
        c.set(rx - 1, 9, R["glass"][6])

    # Flanking Maglev Power-Conditioning Pods & Comms Fins on Roof (x=11..22, x=71..82)
    for px0 in (11, 71):
        c.frame(px0, 7, px0 + 10, 15, R["kuro"][1])
        c.rect(px0 + 1, 8, px0 + 9, 14, R["steel"][4])
        c.hline(px0 + 1, px0 + 9, 8, R["white"][5])
        c.hline(px0 + 2, px0 + 8, 11, R["teal"][4])
        c.set(px0 + 3, 13, R["green"][4])
        # Sleek comms fin sticking above roof (y=0..6)
        fx = px0 + 5
        c.vline(fx, 1, 6, R["coolwhite"][5])
        c.vline(fx + 1, 2, 6, R["steel"][3])
        c.set(fx, 0, R["glass"][6])

    # Cantilevered Aerodynamic Front Canopy Lip + Glowing Cyan Destination Bar (y=18..26)
    c.frame(1, 18, 92, 25, R["kuro"][1])
    c.hline(2, 91, 19, R["white"][6])
    c.hline(2, 91, 20, R["coolwhite"][4])
    # Wide Glowing Cyan Destination Bar (x=7..86, y=21..25)
    c.frame(7, 21, 86, 25, R["kuro"][0])
    c.rect(8, 22, 85, 24, R["glass"][0])
    # Left Maglev Train nose icon (x=11..20, y=22..24)
    c.hline(12, 19, 22, R["glass"][6])
    c.hline(11, 20, 23, R["teal"][4])
    c.hline(11, 20, 24, R["glass"][5])
    c.set(13, 23, R["white"][6])
    # Glowing cyan route destination blocks + arrow across LED bar
    for tx in (25, 31, 37, 43, 49, 55, 63, 69):
        c.hline(tx, tx + 3, 22, R["glass"][6])
        c.hline(tx, tx + 2, 24, R["teal"][4])
        c.set(tx, 23, R["glass"][5])
    # Right directional arrow & clock indicator
    c.set(78, 22, R["yellow"][5])
    c.set(79, 23, R["yellow"][5])
    c.set(78, 24, R["yellow"][5])
    c.hline(75, 79, 23, R["yellow"][4])
    # Deep canopy shadow onto concourse below
    c.hline(3, 90, 26, R["kuro"][0])
    c.hline(3, 90, 27, R["kuro"][1])

    # --- WIDE RECESSED GLASS-AND-STEEL CONCOURSE ENTRY (y=28..61) ---
    c.rect(2, 28, 91, 61, R["kuro"][1])

    # Heavy Structural Pillars (outer x=2..9, x=84..91; inner portal piers x=25..28, x=65..68)
    for px0, px1 in ((2, 9), (25, 28), (65, 68), (84, 91)):
        c.rect(px0, 26, px1, 60, R["steel"][3])
        c.vline(px0, 26, 60, R["coolwhite"][5])
        c.vline(px1, 26, 60, R["kuro"][1])
        # Vertical glowing transit blue/cyan accent channel on outer pillars
        if px1 - px0 >= 6:
            mx = (px0 + px1) // 2
            c.vline(mx, 29, 55, R["glass"][5])
            c.vline(mx + 1, 29, 55, R["blue"][3])
        c.rect(px0, 57, px1, 60, R["kuro"][2])
        c.hline(px0, px1, 57, R["steel"][5])

    # Left Concourse Glass Curtain Wall + Transit Network Map (x=10..24, y=28..59)
    c.rect(10, 28, 24, 58, R["glass"][1])
    c.hline(10, 24, 38, R["steel"][4])
    c.vline(17, 28, 38, R["steel"][3])
    # Illuminated System Map Board visible inside left lobby (x=12..22, y=41..52)
    c.frame(12, 41, 22, 52, R["steel"][4])
    c.rect(13, 42, 21, 51, R["white"][5])
    c.hline(14, 20, 44, R["blue"][3])    # blue maglev line
    c.vline(16, 43, 50, R["teal"][3])    # teal loop line
    c.hline(14, 19, 48, R["orange"][4])  # orange orbital line
    c.set(16, 44, R["red"][4])           # transfer hub dot
    c.hline(10, 24, 58, R["coolwhite"][3])

    # Right Concourse Glass Curtain Wall + Ticket Kiosk (x=69..83, y=28..59)
    c.rect(69, 28, 83, 58, R["glass"][1])
    c.hline(69, 83, 38, R["steel"][4])
    c.vline(76, 28, 38, R["steel"][3])
    # Automated Ticket Vending Kiosk inside right lobby (x=71..81, y=41..56)
    c.frame(71, 41, 81, 56, R["kuro"][1])
    c.rect(72, 42, 80, 55, R["coolwhite"][4])
    c.rect(73, 43, 79, 48, R["glass"][4])
    c.hline(74, 78, 44, R["white"][6])
    c.hline(73, 76, 50, R["orange"][4])
    c.set(78, 50, R["green"][4])
    c.rect(74, 52, 78, 54, R["kuro"][1])
    c.hline(69, 83, 58, R["coolwhite"][3])

    # --- CENTRAL OPEN CONCOURSE PORTAL WITH VISIBLE TICKET GATES (x=29..64, y=28..61) ---
    c.rect(29, 28, 64, 59, R["kuro"][0])
    # Lit concourse ceiling perspective ribs receding inward (y=28..37)
    c.rect(29, 28, 64, 35, R["kawara"][1])
    for cy, inset in ((29, 1), (32, 3), (35, 5)):
        c.hline(29 + inset, 64 - inset, cy, R["glass"][5])
        c.hline(29 + inset, 64 - inset, cy + 1, R["teal"][2])

    # Background platform / escalator depth (x=35..58, y=36..46)
    c.rect(35, 36, 58, 45, R["kuro"][1])
    # Descending stair/escalator steps in background
    for ey in range(38, 45, 2):
        c.hline(41, 52, ey, R["steel"][3])
    c.vline(40, 37, 45, R["glass"][4])
    c.vline(53, 37, 45, R["glass"][4])

    # Concourse Floor (x=29..64, y=46..59)
    c.rect(29, 46, 64, 59, R["pavement"][2])
    c.hline(29, 64, 46, R["pavement"][1])

    # 4 Sleek Automated Ticket Gate Pedestals creating 3 Turnstile Lanes (y=46..57)
    gate_xs = [31, 40, 49, 58]
    for gi, gx in enumerate(gate_xs):
        # Pedestal body (width 4: gx..gx+3)
        c.frame(gx, 46, gx + 4, 57, R["kuro"][1])
        c.rect(gx + 1, 47, gx + 3, 56, R["coolwhite"][4])
        c.hline(gx + 1, gx + 3, 47, R["white"][6])  # top bevel
        c.hline(gx + 1, gx + 3, 49, R["teal"][4])   # card tap pad
        # Front status indicator: green arrow on first 3, red X on rightmost exit
        led = R["green"][4] if gi < 3 else R["red"][4]
        c.rect(gx + 1, 52, gx + 3, 54, led)
        # Translucent cyan/red glass barrier flaps between pedestals
        if gi < 3:
            c.rect(gx + 5, 50, gx + 6, 54, R["glass"][5])
            c.rect(gx + 7, 50, gx + 8, 54, R["glass"][5])

    # Tactile Yellow Platform Safety Strip & Concourse Steps (y=59..61)
    c.hline(28, 65, 59, R["yellow"][4])
    for tx in range(29, 65, 2):
        c.set(tx, 59, R["yellow"][2])
    c.hline(10, 83, 60, R["coolwhite"][4])
    c.hline(2, 91, 61, R["steel"][2])

    c.save("sf-ogv2-street-transit-station.png")


# ---------------------------------------------------------------------------
# 6. sf-ogv2-control-tower.png (48x80, 3x5)
# ---------------------------------------------------------------------------
def build_control_tower() -> None:
    c = Canvas(48, 80)

    # Ground shadow solely around reinforced base (x=4..41, y=61..77)
    c.draw_ground_shadow(4, 61, 41, 77, right_w=4, bot_h=2)

    # --- 1. SPIRE ANTENNA & ROTATING RADAR DISH (y=0..10) ---
    # Tall aviation spire on left-center of cab roof (x=13..15, y=0..11)
    c.vline(14, 1, 11, R["coolwhite"][5])
    c.vline(15, 3, 11, R["steel"][3])
    c.hline(12, 16, 4, R["steel"][4])
    c.hline(13, 15, 7, R["steel"][4])
    c.set(14, 0, R["red"][5])
    c.set(14, 1, R["red"][3])

    # Rotating Parabolic Radar Dish on right of cab roof (x=24..36, y=2..11)
    # Pedestal mount
    c.rect(28, 8, 32, 12, R["steel"][3])
    c.vline(29, 8, 12, R["coolwhite"][4])
    # Curved concave reflector dish facing upper-right
    dish_pts = [
        (25, 4), (26, 3), (27, 3), (28, 3),
        (25, 5), (26, 4), (27, 4), (28, 4), (29, 4),
        (26, 6), (27, 5), (28, 5), (29, 5), (30, 5),
        (27, 7), (28, 6), (29, 6), (30, 6), (31, 6), (32, 6),
        (29, 8), (30, 7), (31, 7), (32, 7), (33, 7), (34, 6),
    ]
    for dx, dy in dish_pts:
        c.set(dx - 1, dy, R["kuro"][1])
        c.set(dx + 1, dy + 1, R["kuro"][1])
    for dx, dy in dish_pts:
        c.set(dx, dy, R["white"][6] if dy <= 4 else R["coolwhite"][4])
    # Radar feed horn arm extending upper-right
    c.set(32, 4, R["steel"][5])
    c.set(33, 3, R["steel"][5])
    c.set(34, 2, R["orange"][4])
    c.set(35, 2, R["yellow"][5])

    # --- 2. CANTILEVERED PANORAMIC 3/4 OBSERVATION CAB (x=2..43, y=9..37) ---
    # 3/4 Top Deck of Observation Cab (y=9..20, clearly visible!)
    for y in range(9, 21):
        inset = 3 if y == 9 else (2 if y == 10 else (1 if y in (11, 20) else 0))
        xl, xr = 2 + inset, 43 - inset
        c.hline(xl, xr, y, R["kuro"][1])
        if y == 9:
            continue
        c.hline(xl + 1, xr - 1, y, R["coolwhite"][5] if y <= 11 else R["coolwhite"][3])

    # Recessed dark cab roof deck inside parapet (x=6..39, y=12..18)
    c.roof_deck_texture(6, 12, 39, 18, R["asphalt"][2], R["asphalt"][1], R["asphalt"][3], R["steel"][3], 8, 4)
    c.hline(6, 39, 12, R["kuro"][0])
    # Roof hatch + mini cryo-AC pod on cab deck
    c.frame(17, 13, 24, 17, R["kuro"][1])
    c.rect(18, 14, 23, 16, R["steel"][4])
    c.set(22, 15, R["green"][4])
    # Corner amber aviation strobes on cab roof
    c.set(4, 11, R["orange"][5])
    c.set(41, 11, R["orange"][5])

    # Cab Eave Rim (y=19..21)
    c.hline(2, 43, 19, R["white"][6])
    c.hline(2, 43, 20, R["coolwhite"][3])
    c.hline(2, 43, 21, R["kuro"][1])

    # Slanted Panoramic 3/4 Glass Cab Windows (y=22..33, tapering inward 1px toward bottom)
    for y in range(22, 34):
        inset = 0 if y <= 29 else (1 if y <= 31 else 2)
        xl, xr = 2 + inset, 43 - inset
        c.hline(xl, xr, y, R["kuro"][1])
        c.hline(xl + 1, xr - 1, y, R["glass"][2] if y >= 25 else R["glass"][1])

    # Interior glowing ATC radar consoles & controller silhouettes inside cab (y=28..32)
    c.hline(5, 40, 23, R["kuro"][0])  # upper eave shadow on glass
    c.rect(6, 29, 39, 32, R["kuro"][2])
    # Glowing green/teal/amber ATC flight strips across wraparound console
    for cx, col in ((8, R["teal"][5]), (13, R["green"][4]), (19, R["glass"][6]), (26, R["orange"][4]), (32, R["teal"][5]), (36, R["green"][4])):
        c.rect(cx, 28, cx + 2, 29, col)
    # Controller head/shoulder silhouettes
    c.rect(16, 26, 17, 29, R["kuro"][0])
    c.rect(29, 26, 30, 29, R["kuro"][0])
    # Angled Structural Window Mullions & Crisp Diagonal Glass Glints
    for mx in (11, 22, 23, 34):
        c.vline(mx, 22, 33, R["kuro"][1] if mx != 23 else R["steel"][4])
    for d in range(4):
        c.set(6 + d, 24 + d, R["glass"][6])
        c.set(14 + d, 24 + d, R["white"][6])
        c.set(25 + d, 24 + d, R["glass"][5])

    # Cantilevered Underside Steel Soffit & Angled Support Struts (y=34..39)
    c.frame(4, 34, 41, 36, R["kuro"][1])
    c.hline(5, 40, 35, R["coolwhite"][4])
    c.hline(6, 39, 36, R["orange"][3])  # high-vis aviation band around cab belly
    c.frame(6, 37, 39, 39, R["kuro"][1])
    c.hline(7, 38, 38, R["kawara"][2])
    # Angled diagonal cantilever brackets supporting cab from shaft (x=7..10 and x=35..38)
    for step in range(4):
        c.hline(7 + step, 10, 39 + step, R["steel"][4])
        c.set(6 + step, 39 + step, R["kuro"][1])
        c.hline(35, 38 - step, 39 + step, R["steel"][2])
        c.set(39 - step, 39 + step, R["kuro"][1])

    # --- 3. TAPERED ARMORED STEEL SHAFT WITH CONDUIT RIBS (x=9..36, y=40..61) ---
    c.frame(9, 40, 36, 61, R["kuro"][1])
    c.rect(10, 41, 35, 60, R["kawara"][3])
    # Shadow directly beneath cantilevered cab
    c.rect(10, 40, 35, 42, R["kuro"][0])

    # Left sunlit armor edge & right shaded armor edge
    c.rect(10, 43, 12, 60, R["coolwhite"][3])
    c.rect(33, 43, 35, 60, R["kawara"][1])

    # Exterior Vertical Conduit Ribs & Coolant Pipes
    c.vline(13, 41, 60, R["steel"][5])
    c.vline(14, 41, 60, R["kuro"][1])
    c.vline(31, 41, 60, R["steel"][4])
    c.vline(32, 41, 60, R["kuro"][1])
    # Orange power conduit pipe running down right-center
    c.vline(28, 42, 60, R["orange"][3])
    c.vline(29, 42, 60, R["kuro"][1])

    # Horizontal Structural Collar Rings (y=48..49, y=55..56)
    for ry in (48, 55):
        c.hline(8, 37, ry, R["kuro"][1])
        c.hline(9, 36, ry + 1, R["steel"][5])
        c.set(8, ry + 1, R["kuro"][1])
        c.set(37, ry + 1, R["kuro"][1])

    # Vertical Stairwell Slit Viewports + Painted Sector "01"
    for vy in (44, 51, 58):
        c.frame(16, vy - 1, 19, vy + 1, R["kuro"][1])
        c.hline(17, 18, vy, R["yellow"][4])
    # Crisp "01" stencil at x=21..26, y=43..47
    c.frame(21, 43, 23, 47, R["white"][5])
    c.vline(25, 43, 47, R["white"][5])

    # --- 4. REINFORCED BASE ENTRY BUNKER (x=4..41, y=61..77) ---
    # Splayed sloped bunker shoulders (y=61..64)
    for step in range(4):
        xl, xr = 8 - step, 37 + step
        y = 61 + step
        c.hline(xl, xr, y, R["kuro"][1])
        c.hline(xl + 1, xr - 1, y, R["steel"][5] if step == 0 else R["steel"][3])

    c.frame(4, 64, 41, 77, R["kuro"][1])
    c.rect(5, 65, 40, 76, R["kawara"][2])
    # Armored corner buttresses
    c.rect(5, 65, 11, 75, R["steel"][3])
    c.vline(5, 65, 75, R["steel"][5])
    c.rect(34, 65, 40, 75, R["steel"][2])
    # Bottom hazard stripe kickplate (y=75..76)
    for x in range(5, 41):
        col = R["yellow"][3] if (x // 2) % 2 == 0 else R["kuro"][1]
        c.set(x, 75, col)
        c.set(x, 76, R["kuro"][2])

    # Central Reinforced Blast Airlock Door (x=15..30, y=64..77)
    # Amber canopy light header
    c.frame(14, 63, 31, 65, R["kuro"][1])
    c.hline(15, 30, 64, R["orange"][4])
    c.hline(18, 27, 64, R["yellow"][5])
    # Recessed blast door
    c.frame(15, 66, 30, 76, R["kuro"][0])
    c.rect(16, 67, 29, 75, R["steel"][3])
    c.vline(22, 67, 75, R["kuro"][1])
    c.vline(23, 67, 75, R["yellow"][3])
    c.rect(18, 68, 20, 71, R["glass"][4])
    c.rect(25, 68, 27, 71, R["glass"][4])
    # Card reader
    c.set(32, 70, R["green"][4])
    c.set(32, 71, R["kuro"][0])
    # Threshold step
    c.hline(13, 32, 76, R["coolwhite"][4])
    c.hline(13, 32, 77, R["steel"][2])

    c.save("sf-ogv2-control-tower.png")


def main() -> None:
    build_hab_block()
    build_cargo_hangar()
    build_street_clinic()
    build_drone_garage()
    build_transit_station()
    build_control_tower()
    print(f"Generated 6 sci-fi station buildings in {OUT_DIR}")


if __name__ == "__main__":
    main()
