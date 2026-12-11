#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Occult Zombie batch oz03_b08.

World: occult_zombie / Wave: oz03_barricade_shelter_vehicles / Batch: oz03_b08
Title: 폐쇄된 소방서·구조대·재난 지휘소 (10)
Palette: harness/object-gen-v2/palettes/occult-zombie.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic K-occult abandoned 119 firehouse & rescue station RPG top-down
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def ellipse_ring(
        self, cx: float, cy: float, rx_out: float, ry_out: float, rx_in: float, ry_in: float, col: RGBA
    ) -> None:
        x_min = max(0, int(cx - rx_out - 1))
        x_max = min(self.w - 1, int(cx + rx_out + 1))
        y_min = max(0, int(cy - ry_out - 1))
        y_max = min(self.h - 1, int(cy + ry_out + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dxo = (x - cx) / max(rx_out, 0.1)
                dyo = (y - cy) / max(ry_out, 0.1)
                dxi = (x - cx) / max(rx_in, 0.1)
                dyi = (y - cy) / max(ry_in, 0.1)
                if dxo * dxo + dyo * dyo <= 1.0 and dxi * dxi + dyi * dyi >= 1.0:
                    self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. oz-w03-fir-gear — 48x48px (3x3, Class A)
# 소방 방화복·헬멧·산소호흡기 로커 — Open red-and-grey firehouse locker
# displaying yellow-striped turnout coats and helmets.
# ---------------------------------------------------------------------------
def make_fir_gear() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    mapl = R["maple"]
    red = R["red"]
    aka = R["aka"]
    cha = R["cha"]
    yel = R["yellow"]
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    nav = R["navy"]
    blu = R["blue"]
    grn = R["green"]

    # Grounded contact shadow beneath 3-bay locker
    c.ellipse(23.5, 44.0, 21.5, 3.0, ink[0])
    c.hline(5, 42, 45, kur[0])

    # --- Main 3-Bay Steel & Crimson Firehouse Turnout Locker Cabinet (x=3..44, y=3..43) ---
    c.rect(3, 3, 44, 43, ink[0])

    # 3/4 Top Roof Plane (x=4..43, y=4..9)
    c.rect(4, 4, 43, 9, stl[4])
    c.hline(4, 43, 4, stl[5])
    c.vline(4, 4, 9, stl[5])
    c.hline(4, 43, 9, stl[6])  # crisp front roof bevel
    # Recessed top ventilation mesh panels over the 3 bays
    for bx0, bx1 in ((6, 15), (19, 28), (32, 41)):
        c.rect(bx0, 5, bx1, 7, stl[2])
        for gx in range(bx0 + 1, bx1, 2):
            c.px(gx, 6, kur[1])
    # Spare rolled yellow webbing strap & red beacon sitting on locker roof
    c.rect(9, 3, 13, 5, ink[0])
    c.rect(10, 3, 12, 4, red[4])
    c.px(11, 3, wht[6])  # roof alert strobe
    c.rect(34, 4, 39, 6, ink[0])
    c.rect(35, 5, 38, 6, cha[6])
    c.px(36, 5, cha[7])

    # Crimson-Red Front Header Fascia & Nameplate Bar (x=4..43, y=10..13)
    c.rect(4, 10, 43, 13, mapl[3])
    c.hline(4, 43, 10, mapl[5])
    c.hline(4, 43, 13, mapl[1])
    # White/Blue 119 & Crew Nameplates above each bay
    # Bay 1 nameplate
    c.rect(8, 11, 13, 12, wht[5])
    c.hline(9, 12, 11, blu[3])
    # Bay 2 center "119" crest badge
    c.rect(20, 10, 27, 12, wht[6])
    c.px(21, 11, red[3])
    c.px(23, 11, red[3])
    c.px(25, 11, red[3])
    c.px(26, 11, aka[5])
    # Bay 3 nameplate
    c.rect(34, 11, 39, 12, wht[5])
    c.hline(35, 38, 11, blu[3])

    # Outer Crimson Red Vertical Frame Posts & Bottom Kickplate
    c.rect(4, 10, 5, 42, mapl[3])
    c.vline(4, 10, 42, mapl[4])
    c.rect(42, 10, 43, 42, mapl[2])
    c.vline(42, 11, 42, mapl[3])

    # Bottom Red Kickplate & Heavy Steel Leveling Feet (y=40..44)
    c.rect(4, 40, 43, 42, mapl[2])
    c.hline(4, 43, 40, mapl[4])
    for fx in (5, 16, 29, 40):
        c.rect(fx, 42, fx + 2, 44, ink[0])
        c.hline(fx, fx + 2, 43, stl[3])
        c.px(fx + 1, 43, stl[5])

    # Interior Back Perforated Grey Steel Wall & 2 Inner Steel Bay Partitions (y=14..39)
    c.rect(6, 14, 41, 39, kur[1])
    for y in range(15, 38, 2):
        for x in range(7, 41, 2):
            c.px(x, y, stl[1])

    # Upper Helmet Shelf Bar (y=20..21) & Lower Boot Deck (y=37..39)
    c.hline(6, 41, 20, stl[5])
    c.hline(6, 41, 21, stl[2])
    # 3/4 Lower perforated diamond-plate deck
    c.rect(6, 37, 41, 39, stl[3])
    c.hline(6, 41, 37, stl[5])
    for dx in range(7, 41, 3):
        c.px(dx, 38, stl[1])
        c.px(dx + 1, 38, ibu[6])

    # Vertical Grey Steel Mesh Dividers at x=16..17 and x=30..31 (drawn after shelves later too)
    for vx in (16, 30):
        c.vline(vx, 14, 39, stl[4])
        c.vline(vx + 1, 14, 39, stl[1])

    # --- UPPER HELMET CUBBIES (y=14..19) ---
    # Bay 1 (x=6..15): Crimson Korean Firefighter Helmet with Gold Crest & Cyan Visor
    c.ellipse(10.5, 17.0, 3.8, 2.6, mapl[1])
    c.ellipse(10.5, 16.6, 3.2, 2.2, mapl[4])
    c.hline(9, 11, 15, red[5])    # glossy crown highlight
    c.px(10, 16, cha[7])          # gold 119 shield badge
    c.hline(7, 14, 18, mapl[3])   # wide rear/front brim
    c.hline(8, 13, 19, gls[5])    # clear visor rim
    c.px(9, 19, gls[6])

    # Bay 2 (x=18..29): High-Vis Command Yellow Firefighter Helmet + Radio Charger
    c.ellipse(22.5, 17.0, 3.8, 2.6, cha[3])
    c.ellipse(22.5, 16.6, 3.2, 2.2, cha[7])
    c.hline(21, 23, 15, yel[5])   # bright yellow dome glint
    c.px(22, 16, red[4])          # red command star crest
    c.hline(19, 26, 18, cha[6])   # brim
    c.hline(20, 25, 19, gls[4])   # smoke visor
    # Small handheld 119 radio standing beside helmet (x=27..28, y=15..19)
    c.vline(28, 14, 16, kur[3])   # antenna
    c.rect(27, 16, 28, 19, kur[2])
    c.px(27, 17, grn[5])          # charge LED

    # Bay 3 (x=32..41): Orange-Red Rescue Helmet with White Headlamp
    c.ellipse(36.5, 17.0, 3.8, 2.6, aka[2])
    c.ellipse(36.5, 16.6, 3.2, 2.2, aka[5])
    c.hline(35, 37, 15, aka[7])
    c.rect(36, 16, 37, 16, wht[6])  # bright LED headlamp
    c.hline(33, 40, 18, kur[2])     # dark brim
    c.hline(34, 39, 19, cha[6])     # yellow neck protector

    # --- MAIN HANGING TURNOUT COATS & SCBA OXYGEN GEAR (y=22..36) ---
    # Bay 1 (x=6..15): Dark Navy/Charcoal Korean Turnout Coat with Yellow-Silver Reflective Stripes
    c.px(11, 22, stl[5])  # coat hook
    c.rect(7, 23, 14, 35, ink[0])
    c.rect(8, 23, 13, 35, nav[1])
    # Shoulders & sleeves
    c.vline(7, 24, 33, nav[2])
    c.vline(14, 24, 33, kur[1])
    c.vline(9, 23, 35, nav[2])    # left front lapel highlight
    c.vline(11, 24, 35, kur[0])   # center storm-flap zipper seam
    # Iconic triple yellow-silver-yellow reflective trim bands across chest & hem + cuffs
    for sy in (27, 33):
        c.hline(7, 14, sy, cha[7])
        c.hline(8, 13, sy + 1, wht[6])
    c.px(7, 31, yel[5])
    c.px(14, 31, cha[6])
    # Yellow leather fire gloves tucked at bottom left of bay 1 (y=36..38)
    c.rect(7, 36, 10, 38, cha[6])
    c.px(8, 36, cha[7])

    # Bay 2 (x=18..29): Khaki-Tan Turnout Coat + Mounted Yellow SCBA Oxygen Cylinder & Mask!
    c.px(23, 22, stl[5])  # heavy gear hook
    # Tan PBI turnout coat behind SCBA pack (x=19..28, y=23..35)
    c.rect(19, 23, 28, 35, cha[3])
    c.rect(20, 23, 27, 34, cha[5])
    c.vline(20, 24, 34, yel[3])
    # Hi-vis lime-yellow & silver reflective trim on coat hem & sleeves
    c.hline(19, 28, 27, yel[5])
    c.hline(19, 28, 33, yel[5])
    c.hline(20, 27, 34, wht[6])
    # Yellow SCBA Pressurized Air Tank strapped in center of Bay 2 (x=22..26, y=23..33)
    c.rect(22, 23, 26, 33, ink[0])
    c.px(24, 22, stl[6])          # top brass/chrome cylinder valve
    c.rect(23, 24, 25, 32, cha[7])
    c.vline(23, 24, 31, yel[5])   # bright cylindrical highlight
    c.vline(25, 25, 32, cha[5])   # right shadow
    c.hline(23, 25, 28, red[4])   # red 119 cylinder band
    c.px(24, 28, wht[6])
    c.hline(23, 25, 32, kur[2])   # rubber tank boot
    # Black Kevlar shoulder straps & hanging SCBA facepiece mask + pressure gauge
    c.vline(21, 24, 31, kur[1])
    c.vline(27, 24, 31, kur[1])
    c.px(21, 29, grn[5])          # glowing green HUD pressure gauge
    # Full-face SCBA respirator mask hanging at x=19..22, y=31..35
    c.ellipse(20.5, 33.0, 1.8, 2.0, kur[1])
    c.rect(20, 32, 21, 33, gls[5])
    c.px(20, 32, gls[6])

    # Bay 3 (x=32..41): Dark Bunker Jacket & Yellow-Striped Turnout Pants + Red Rescue Rope Coil
    c.px(36, 22, stl[5])
    c.rect(33, 23, 40, 35, kur[1])
    c.rect(34, 23, 39, 34, kur[2])
    c.vline(34, 24, 33, kur[3])
    # Bold yellow-lime reflective bands
    c.hline(33, 40, 26, cha[7])
    c.hline(34, 39, 27, yel[5])
    c.hline(33, 40, 32, cha[7])
    c.hline(34, 39, 33, wht[5])
    # Hanging red rescue webbing / carabiner on right hook (x=39..41, y=24..31)
    c.px(40, 24, stl[6])
    c.vline(40, 25, 30, red[4])
    c.vline(39, 26, 29, mapl[3])
    # Short rubber boot tips & first-aid pouch on lower deck (y=36..38)
    c.rect(22, 36, 26, 38, mapl[4])
    c.px(24, 37, wht[6])  # medical cross
    c.rect(34, 36, 36, 38, kur[1])
    c.px(35, 38, cha[7])
    c.rect(38, 36, 40, 38, kur[1])
    c.px(39, 38, cha[7])

    # Re-emphasize front edge of inner steel bay dividers so coats sit tucked inside bays
    for vx in (16, 30):
        c.vline(vx, 14, 39, stl[4])
        c.vline(vx + 1, 14, 39, stl[2])

    return c


# ---------------------------------------------------------------------------
# 2. oz-w03-fir-hose — 48x32px (3x2, Class A)
# 말린 대형 소방 호스 릴·도끼 벽면 거치 — Red metal firehouse rack holding
# coiled canvas fire hoses and chrome fire axes.
# ---------------------------------------------------------------------------
def make_fir_hose() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    mapl = R["maple"]
    red = R["red"]
    aka = R["aka"]
    cha = R["cha"]
    yel = R["yellow"]
    crm = R["cream"]
    wht = R["white"]
    gls = R["glass"]

    # Grounded contact shadow + small damp hose drip puddle at left-center
    c.ellipse(23.5, 28.0, 21.5, 2.8, ink[0])
    c.ellipse(15.0, 29.0, 5.0, 1.5, gls[1])
    c.hline(13, 17, 29, gls[3])
    c.px(15, 29, gls[5])

    # --- Heavy Crimson-Red Steel Firehouse Hose & Axe Rack Frame (x=3..44, y=3..28) ---
    # Top 3/4 horizontal header bar (x=4..43, y=3..7)
    c.rect(4, 3, 43, 7, ink[0])
    c.rect(5, 4, 42, 5, mapl[5])   # 3/4 top bar plane
    c.hline(5, 42, 6, mapl[3])     # front vertical flange
    # Strobe alarm light on top-left post (x=5..8, y=1..4)
    c.rect(5, 1, 8, 4, ink[0])
    c.rect(6, 2, 7, 3, red[4])
    c.px(6, 2, red[5])
    c.px(7, 2, wht[6])
    # "119 소화전 / HOSE" white-and-red sign badge centered on header (x=18..29, y=3..6)
    c.rect(18, 3, 29, 6, ink[0])
    c.rect(19, 4, 28, 5, wht[6])
    c.hline(20, 23, 4, red[3])
    c.hline(25, 27, 5, mapl[4])

    # Dark perforated steel backing panel across rack interior (x=5..42, y=7..25)
    c.rect(5, 7, 42, 25, ink[0])
    c.rect(6, 8, 41, 24, stl[1])
    for py in range(9, 24, 3):
        for px_i in range(7, 41, 3):
            c.px(px_i, py, kur[0])

    # Vertical crimson steel frame uprights & flanged floor feet (x=4..5, x=19..20, x=31..32, x=42..43)
    for ux in (4, 19, 31, 42):
        c.rect(ux, 4, ux + 1, 28, ink[0])
        c.vline(ux, 5, 27, mapl[4])
        c.vline(ux + 1, 5, 27, mapl[2])
        # Flanged floor footpad
        c.rect(ux - 1, 27, ux + 2, 29, ink[0])
        c.hline(ux - 1, ux + 2, 28, stl[4])

    # Bottom red crossbar & middle hose shelf bar
    c.hline(6, 41, 25, mapl[4])
    c.hline(6, 41, 26, mapl[2])
    c.hline(20, 31, 17, stl[4])
    c.hline(20, 31, 18, stl[2])

    # --- LEFT BAY (x=6..18, y=8..26): Large Swinging Red Drum Reel with Coiled Canvas Hose ---
    # Outer coiled cream-yellow woven canvas fire hose wound on drum (cx=12.0, cy=16.5)
    c.ellipse(12.0, 16.5, 6.2, 6.8, ink[0])
    c.ellipse(12.0, 16.5, 5.4, 6.0, yel[3])
    # Concentric canvas hose coil rings + crimson woven ID stripe
    c.ellipse_ring(12.0, 16.5, 5.2, 5.8, 4.1, 4.6, yel[4])
    c.ellipse_ring(12.0, 16.5, 4.1, 4.6, 3.2, 3.6, crm[3])
    c.ellipse_ring(12.0, 16.5, 3.6, 4.0, 2.8, 3.1, red[3])
    # Top-left highlight on canvas wraps
    c.hline(9, 13, 11, yel[5])
    c.hline(10, 13, 12, crm[6])
    # Red spoked steel reel wheel flange in center (cx=12.0, cy=16.5, r=3.0)
    c.ellipse(12.0, 16.5, 2.8, 3.0, mapl[1])
    c.ellipse(12.0, 16.5, 2.2, 2.4, mapl[4])
    c.px(11, 15, red[5])
    c.rect(11, 16, 12, 17, stl[6])  # chrome center valve hub
    # Hanging hose tail & gleaming brass/chrome jet nozzle at lower-right of reel (x=15..18, y=20..28)
    c.vline(16, 20, 25, yel[4])
    c.vline(17, 20, 25, crm[2])
    c.rect(15, 25, 17, 28, ink[0])
    c.vline(16, 25, 26, cha[7])     # brass coupling collar
    c.px(16, 27, stl[6])            # chrome nozzle tip
    c.px(16, 28, gls[5])            # water drop

    # --- CENTER BAY (x=21..30, y=8..25): Two Tiers of Upright Rolled Spare Canvas Hoses ---
    # Upper shelf: 2 upright rolled Dutch-coil canvas hoses side-by-side (x=21..25, x=26..30, y=9..16)
    for hx, band_col in ((21, red[3]), (26, mapl[4])):
        c.rect(hx, 9, hx + 4, 16, ink[0])
        c.rect(hx + 1, 10, hx + 3, 15, yel[4])
        c.vline(hx + 1, 10, 15, yel[5])     # bright woven canvas edge
        c.vline(hx + 3, 10, 15, yel[2])     # shaded side
        c.hline(hx + 1, hx + 3, 12, band_col)  # red stencil band
        c.px(hx + 2, 9, cha[7])             # top brass coupling lug
        c.px(hx + 3, 9, stl[6])

    # Lower shelf: Flat-stacked spare red-lined attack hose + pistol-grip fog nozzle (x=21..30, y=19..25)
    c.rect(21, 19, 28, 24, ink[0])
    c.hline(22, 27, 20, yel[5])
    c.hline(22, 27, 21, red[4])
    c.hline(22, 27, 22, yel[4])
    c.hline(22, 27, 23, yel[2])
    # Chrome & red pistol-grip fog nozzle resting on right (x=27..30, y=19..24)
    c.rect(28, 19, 30, 23, stl[5])
    c.px(29, 20, wht[6])
    c.rect(27, 21, 28, 24, red[4])

    # --- RIGHT BAY (x=33..41, y=8..25): Twin Mounted Chrome-and-Crimson Fire Axes ---
    # Lighter grey steel tool pegboard insert (x=33..41, y=8..24)
    c.rect(33, 8, 41, 24, stl[2])
    c.hline(33, 41, 8, stl[4])

    # Fire Axe 1 (left, x=33..37, y=9..24) & Fire Axe 2 (right, x=37..41, y=9..24)
    for ax_x, blade_dir in ((35, -1), (39, 1)):
        # Long hickory/fiberglass yellow-tan handle (y=9..24)
        c.vline(ax_x, 9, 24, cha[6])
        c.vline(ax_x - 1 if blade_dir == 1 else ax_x + 1, 10, 24, ink[0])
        c.px(ax_x, 9, cha[7])
        c.hline(ax_x - 1, ax_x, 23, red[4])  # rubberized red grip end
        c.px(ax_x, 24, kur[1])
        # Axe head at y=10..13 (crimson painted cheek + gleaming chrome bevel edge + back pick)
        if blade_dir == -1:
            # Blade faces left (x=33..36, y=10..13)
            c.rect(33, 10, 36, 13, ink[0])
            c.vline(33, 10, 13, wht[6])      # razor chrome cutting edge
            c.vline(34, 11, 12, stl[5])
            c.vline(35, 11, 12, mapl[4])     # red painted axe cheek
            c.px(36, 11, stl[5])             # rear pick spike
        else:
            # Blade faces right (x=38..41, y=11..14)
            c.rect(38, 11, 41, 14, ink[0])
            c.px(38, 12, stl[5])             # rear pick spike
            c.vline(39, 12, 13, mapl[4])     # red painted axe cheek
            c.vline(40, 12, 13, stl[5])
            c.vline(41, 11, 14, wht[6])      # razor chrome cutting edge
        # Red steel mounting bracket clips holding handles at y=16 and y=20
        c.px(ax_x, 16, stl[5])
        c.px(ax_x, 20, stl[5])

    return c


# ---------------------------------------------------------------------------
# 3. oz-w03-fir-desk — 64x32px (4x2, Class A)
# 119 출동 지령실 멀티 모니터 관제대 — Emergency dispatch console with
# flashing incident maps, radio mic, and red phone.
# ---------------------------------------------------------------------------
def make_fir_desk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    mapl = R["maple"]
    red = R["red"]
    aka = R["aka"]
    cha = R["cha"]
    yel = R["yellow"]
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    teal = R["teal"]
    grn = R["green"]
    blu = R["blue"]
    nav = R["navy"]

    # Broad grounded contact shadow beneath 4-tile dispatch console
    c.ellipse(31.5, 28.0, 29.5, 2.8, ink[0])
    c.hline(4, 59, 29, kur[0])

    # --- Main 119 Emergency Dispatch Console Desk Body (x=3..60, y=13..28) ---
    c.rect(3, 13, 60, 28, ink[0])

    # 3/4 Sloped Command Desktop Plane (x=4..59, y=13..20)
    c.rect(4, 13, 59, 19, stl[4])
    c.hline(4, 59, 13, stl[5])
    c.vline(4, 13, 19, stl[5])
    c.hline(4, 59, 20, cwh[4])  # crisp front desk bevel highlight
    # Dark rubber bumper trim on left & right wings
    c.vline(4, 14, 20, kur[2])
    c.vline(59, 14, 20, kur[2])

    # Front Vertical Steel & Crimson Console Cabinet Face (x=4..59, y=21..27)
    c.rect(4, 21, 59, 27, stl[2])
    # Bold Crimson-Red & White 119 Emergency Stripe Band across front (y=22..23)
    c.hline(4, 59, 22, mapl[4])
    c.hline(4, 59, 23, red[3])
    # Center white "119" emblem plate on front fascia (x=28..35, y=22..24)
    c.rect(28, 22, 35, 24, wht[6])
    c.px(29, 23, red[3])
    c.px(31, 23, red[3])
    c.px(33, 23, red[3])
    c.px(34, 23, mapl[4])
    # Vertical cabinet bay seams & recessed dark server/radio rack in center
    c.vline(19, 21, 27, ink[0])
    c.vline(44, 21, 27, ink[0])
    # Left & right cabinet louver vents (y=25..26)
    for lx in (8, 13, 48, 53):
        c.hline(lx, lx + 3, 25, kur[1])
        c.hline(lx, lx + 3, 26, stl[3])
    # Center under-desk radio server LEDs (x=21..26, x=37..42, y=25..26)
    c.rect(21, 25, 26, 26, kur[0])
    c.px(22, 25, grn[5])
    c.px(24, 25, grn[4])
    c.px(25, 26, red[5])
    c.rect(37, 25, 42, 26, kur[0])
    c.px(38, 25, cha[7])
    c.px(40, 25, red[5])
    c.px(41, 26, gls[5])
    # Dark recessed toe-kick at y=27..28
    c.hline(5, 58, 27, kur[1])

    # --- Upper Multi-Monitor Riser Bridge (3 Widescreen Dispatch Monitors, y=1..14) ---
    # Monitor riser shelf bar (x=6..57, y=12..14)
    c.rect(6, 12, 57, 14, ink[0])
    c.hline(7, 56, 13, kur[2])

    # 1) Left Monitor: District GIS Grid & Flashing Red Incident Zones (x=6..21, y=3..12)
    c.rect(6, 3, 21, 12, ink[0])
    c.hline(7, 20, 3, kur[3])      # 3/4 top bezel edge
    c.rect(7, 4, 20, 11, nav[1])   # dark GIS map screen
    # Road grid lines
    c.hline(7, 20, 7, gls[3])
    c.vline(12, 4, 11, gls[3])
    c.line(8, 11, 18, 4, teal[2])  # river diagonal
    # Flashing red outbreak/fire incident rings
    c.rect(10, 5, 12, 7, red[4])
    c.px(11, 6, wht[6])
    c.rect(16, 8, 18, 10, mapl[4])
    c.px(17, 9, cha[7])

    # 2) Center Wide Main 119 Tactical Map Monitor (x=22..41, y=2..12)
    c.rect(22, 2, 41, 12, ink[0])
    c.hline(23, 40, 2, stl[3])     # 3/4 top bezel highlight
    c.rect(23, 3, 40, 11, gls[1])  # glowing dark-cyan tactical display
    # Red emergency dispatch header banner inside screen (y=3..4)
    c.hline(23, 40, 3, red[4])
    c.px(24, 3, wht[6])
    c.px(26, 3, wht[6])
    c.px(38, 3, cha[7])
    # Glowing cyan city map highways & quarantine perimeter
    c.hline(23, 40, 7, gls[4])
    c.vline(31, 4, 11, gls[4])
    c.ellipse_ring(31.5, 7.5, 5.2, 3.2, 3.8, 2.0, red[4])
    # Flashing central incident beacon & yellow unit trackers
    c.rect(30, 6, 32, 8, red[5])
    c.px(31, 7, wht[6])
    c.px(26, 6, cha[7])
    c.px(36, 9, grn[5])
    c.px(28, 10, gls[6])

    # 3) Right Monitor: Unit Dispatch Roster & Telemetry Bars (x=42..57, y=3..12)
    c.rect(42, 3, 57, 12, ink[0])
    c.hline(43, 56, 3, kur[3])
    c.rect(43, 4, 56, 11, kur[0])
    # Status rows (green deployed, yellow standby, red emergency alert)
    c.hline(44, 51, 5, grn[4])
    c.hline(53, 55, 5, gls[5])
    c.hline(44, 49, 7, cha[7])
    c.hline(51, 55, 7, red[4])
    c.hline(44, 53, 9, red[5])
    c.px(55, 9, wht[6])
    c.hline(44, 55, 10, teal[3])

    # Red Flashing Emergency Alert Beacon mounted atop right monitor corner (x=54..57, y=0..3)
    c.rect(54, 1, 57, 3, ink[0])
    c.rect(55, 1, 56, 2, red[5])
    c.px(55, 1, wht[6])

    # --- Desktop Equipment: Red Hotline Phone, Radio Gooseneck Mic, Keyboard & Alarm Switchboard ---
    # 1) Left: Iconic Bright Red 119 Direct-Line Emergency Phone (x=6..13, y=14..19)
    c.rect(6, 14, 13, 19, ink[0])
    c.rect(7, 15, 12, 18, mapl[4])
    c.hline(7, 12, 15, red[4])     # handset along top
    c.px(7, 15, red[5])
    c.px(12, 15, red[5])
    # White keypad matrix & flashing red line LED
    c.rect(9, 16, 10, 17, wht[5])
    c.px(11, 17, red[5])
    # Coiled black handset cord on left
    c.px(5, 17, kur[1])
    c.px(6, 18, kur[1])

    # 2) Left-Center: Dispatch Base-Station Radio Microphone with Chrome Gooseneck (x=16..22, y=12..19)
    c.rect(16, 16, 22, 19, ink[0])
    c.rect(17, 17, 21, 18, kur[2])
    c.px(18, 18, red[5])           # red PTT transmit key
    c.px(20, 18, grn[5])           # ready LED
    # Curved chrome gooseneck stem & dark foam mic head rising toward dispatcher
    c.vline(19, 13, 16, stl[5])
    c.px(18, 12, kur[2])
    c.px(19, 12, kur[3])

    # 3) Center: Tactile Dispatch Keyboard & Mouse (x=25..41, y=15..19)
    c.rect(25, 15, 37, 19, ink[0])
    c.rect(26, 16, 36, 18, kur[2])
    for kx in range(27, 36, 2):
        c.px(kx, 16, stl[5])
        c.px(kx, 17, ibu[5])
    c.px(26, 16, red[4])           # red emergency macro key
    c.px(35, 16, cha[7])           # yellow alert key
    # Mouse on pad (x=39..41, y=16..18)
    c.rect(39, 16, 41, 18, kur[1])
    c.px(40, 17, stl[5])

    # 4) Right: Illuminated Bay-Door & Siren Push-Button Control Panel + Log Clipboard (x=44..57, y=14..19)
    c.rect(44, 14, 53, 19, ink[0])
    c.rect(45, 15, 52, 18, stl[3])
    # Glowing indicator push-buttons
    c.px(46, 16, red[5])
    c.px(48, 16, red[4])
    c.px(50, 16, cha[7])
    c.px(46, 17, grn[5])
    c.px(48, 17, gls[6])
    c.px(50, 17, grn[4])
    # Dispatch paper clipboard on far right corner (x=54..58, y=15..19)
    c.rect(54, 15, 58, 19, cha[4])
    c.rect(55, 16, 57, 18, wht[5])
    c.px(56, 15, stl[6])
    c.hline(55, 57, 17, red[3])

    return c


# ---------------------------------------------------------------------------
# 4. oz-w03-fir-tool — 48x32px (3x2, Class A)
# 유압 절단기(조스오브라이프)·구조 공구함 — Heavy red rescue toolbox displaying
# hydraulic spreaders, bolt cutters, and ropes.
# ---------------------------------------------------------------------------
def make_fir_tool() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    mapl = R["maple"]
    red = R["red"]
    aka = R["aka"]
    cha = R["cha"]
    yel = R["yellow"]
    wht = R["white"]
    gls = R["glass"]
    grn = R["green"]

    # Broad grounded contact shadow beneath rolling chest, hydraulic spreader & rope
    c.ellipse(24.0, 27.5, 22.0, 3.2, ink[0])
    c.hline(5, 43, 29, kur[0])

    # --- BACK-LEFT (x=3..29, y=3..27): Heavy Red Fire-Rescue Rolling Tool Chest (Open Lid) ---
    # Caster wheels under tool chest (x=5..7, x=25..27, y=25..28)
    for wx in (5, 25):
        c.rect(wx, 25, wx + 2, 28, ink[0])
        c.px(wx + 1, 26, stl[4])
        c.px(wx + 1, 27, kur[2])

    # Open Tilted Crimson Sheet-Metal Lid (x=3..29, y=3..9)
    c.rect(3, 3, 29, 9, ink[0])
    c.rect(4, 4, 28, 8, mapl[3])
    c.hline(4, 28, 4, mapl[5])     # top lid bevel highlight
    c.rect(5, 5, 27, 7, mapl[2])   # recessed inner lid cavity
    # Chrome lid latches & yellow safety decal inside lid
    c.rect(8, 4, 9, 5, stl[6])
    c.rect(23, 4, 24, 5, stl[6])
    c.rect(14, 5, 18, 7, cha[7])
    c.hline(15, 17, 6, red[3])

    # 3/4 Open Top Tool Tray Packed with Bolt Cutters & Halligan Pry-Bar (x=3..29, y=9..14)
    c.rect(3, 9, 29, 14, ink[0])
    c.rect(4, 10, 28, 13, kur[1])  # dark foam tool tray insert
    c.hline(4, 28, 9, stl[5])      # steel rim
    # Heavy orange-handled bolt cutters lying diagonally across open tray (x=6..24, y=10..13)
    c.hline(6, 14, 11, aka[5])     # upper insulated handle
    c.hline(6, 14, 13, aka[6])     # lower insulated handle
    c.px(15, 12, kur[3])           # compound pivot bolt
    c.rect(16, 11, 20, 13, stl[5]) # forged cutter jaws
    c.px(19, 11, wht[6])
    c.px(19, 13, wht[6])
    # Chrome wrenches & yellow pry bar on right of tray (x=22..27, y=10..13)
    c.vline(23, 10, 13, stl[6])
    c.vline(26, 10, 13, cha[7])

    # Front Vertical Crimson Drawer Cabinet Face (x=3..29, y=14..26)
    c.rect(3, 14, 29, 26, ink[0])
    c.rect(4, 15, 28, 25, mapl[3])
    c.vline(4, 15, 25, mapl[4])    # left lit corner
    c.vline(28, 15, 25, mapl[1])   # right shaded corner
    # Black rubber corner bumpers
    c.vline(4, 22, 25, kur[1])
    c.vline(28, 22, 25, kur[1])
    # Three wide drawers with brushed aluminum handle strips (y=16, 19, 22)
    for dy in (16, 19, 22):
        c.hline(6, 26, dy, stl[5])
        c.hline(6, 26, dy + 1, mapl[1])
    c.hline(6, 14, 16, wht[6])     # specular aluminum glint
    # White "119" rescue emblem on bottom drawer left (x=6..10, y=23..24)
    c.rect(6, 23, 10, 24, wht[6])
    c.px(7, 23, red[3])
    c.px(9, 24, red[3])

    # --- BACK-RIGHT (x=31..45, y=9..23): Coiled High-Vis Orange/White Rescue Kernmantle Rope ---
    c.ellipse(38.0, 16.5, 6.8, 6.2, ink[0])
    c.ellipse(38.0, 16.5, 5.8, 5.2, aka[4])
    c.ellipse_ring(38.0, 16.5, 5.6, 5.0, 3.8, 3.3, aka[6])
    c.ellipse_ring(38.0, 16.5, 3.8, 3.3, 2.2, 1.9, aka[5])
    c.ellipse(38.0, 16.5, 2.0, 1.7, kur[0])  # dark hollow center of coil
    # White reflective rope tracer flecks + leather cinch strap + steel D-carabiner
    for rx, ry in ((34, 13), (37, 12), (41, 13), (35, 19), (41, 18)):
        c.px(rx, ry, wht[6])
    c.vline(38, 11, 14, cha[3])    # cinch strap
    c.rect(37, 9, 39, 11, stl[6])  # top carabiner clip
    c.px(38, 10, ink[0])

    # --- FOREGROUND CENTER-RIGHT (x=17..45, y=18..29): Hydraulic Spreader ("Jaws of Life" 유압 절단기) ---
    # Coiled black & yellow twin high-pressure hydraulic hoses linking pump to spreader
    c.line(18, 25, 24, 28, kur[1])
    c.line(19, 26, 25, 28, cha[6])

    # Compact Yellow/Red Portable Hydraulic Rescue Pump Unit (x=16..25, y=19..27)
    c.rect(16, 19, 25, 27, ink[0])
    c.hline(17, 24, 19, kur[3])    # top black roll-cage handle bar
    c.rect(17, 20, 24, 22, cha[7]) # 3/4 yellow motor top
    c.rect(17, 23, 24, 26, mapl[4])# crimson lower fuel/oil reservoir
    c.px(19, 21, yel[5])
    c.px(22, 24, grn[5])           # pressure OK gauge

    # Heavy Hydraulic Spreader Cylinder & Chrome Pincer Arms ("Jaws of Life", x=25..45, y=19..29)
    # Dark gunmetal & yellow hydraulic ram body (x=25..35, y=21..27)
    c.rect(25, 21, 35, 27, ink[0])
    c.rect(26, 22, 34, 23, cha[7]) # 3/4 yellow cylinder top stripe
    c.rect(26, 24, 34, 26, stl[3]) # heavy gunmetal barrel
    c.vline(29, 20, 25, kur[2])    # top star-grip control handle
    c.hline(28, 31, 20, stl[5])

    # Forged Chrome Spreader Jaws opened in fierce V-pincer silhouette (x=35..45, y=18..29)
    # Upper curved chrome jaw arm (x=35..44, y=18..23)
    c.line(35, 22, 40, 19, ink[0])
    c.line(40, 19, 44, 20, ink[0])
    c.line(35, 23, 40, 20, stl[5])
    c.line(40, 20, 44, 21, wht[6]) # bright razor chrome tip
    c.line(36, 23, 42, 21, stl[4])
    c.px(44, 20, wht[6])
    # Lower curved chrome jaw arm (x=35..44, y=25..29)
    c.line(35, 26, 40, 28, ink[0])
    c.line(40, 28, 44, 27, ink[0])
    c.line(35, 25, 40, 27, stl[5])
    c.line(40, 27, 44, 26, wht[6]) # bright razor chrome tip
    c.line(36, 26, 42, 27, stl[3])
    # Heavy chrome pivot yoke pins at x=35..36
    c.px(36, 22, wht[6])
    c.px(36, 26, stl[6])

    return c


# ---------------------------------------------------------------------------
# 5. oz-w03-fir-tank — 32x48px (2x3, Class A)
# 예비 공기호흡기 실린더 충전 랙 — Steel safety rack packed with yellow
# pressurized firefighter SCBA air tanks.
# ---------------------------------------------------------------------------
def make_fir_tank() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    til = R["tile"]
    mapl = R["maple"]
    red = R["red"]
    cha = R["cha"]
    yel = R["yellow"]
    wht = R["white"]
    grn = R["green"]
    gls = R["glass"]

    # Grounded contact shadow beneath upright SCBA cascade charging rack
    c.ellipse(15.5, 44.0, 13.0, 2.8, ink[0])
    c.hline(5, 26, 45, kur[0])

    # --- Heavy Steel Cascade Charging & Safety Storage Rack (x=4..27, y=3..44) ---
    c.rect(4, 3, 27, 43, ink[0])

    # 3/4 Top Steel Manifold Hood (x=5..26, y=4..7)
    c.rect(5, 4, 26, 7, stl[4])
    c.hline(5, 26, 4, stl[5])
    c.vline(5, 4, 7, stl[5])
    c.hline(5, 26, 7, stl[6])      # front hood bevel
    # Top pressure relief valve & red warning beacon
    c.rect(8, 2, 10, 4, ink[0])
    c.px(9, 3, cha[7])
    c.rect(21, 2, 24, 4, ink[0])
    c.rect(22, 2, 23, 3, red[5])
    c.px(22, 2, wht[6])

    # High-Pressure Fill Manifold Control Panel (x=5..26, y=8..12)
    c.rect(5, 8, 26, 11, kur[1])
    # 3 round white analog pressure gauges across manifold
    for gx, needle_col in ((8, grn[5]), (15, grn[5]), (22, red[5])):
        c.rect(gx, 9, gx + 2, 10, wht[6])
        c.px(gx + 1, 9, needle_col)
    # Diagonal yellow/black safety hazard stripe bar at y=12
    for x in range(5, 27):
        c.px(x, 12, cha[7] if (x // 2) % 2 == 0 else kur[1])

    # Outer Industrial Blue-Steel Rack Uprights (x=4..5, x=26..27) & Dark Back Bay
    c.rect(6, 13, 25, 40, kur[0])
    c.vline(5, 8, 42, til[3])
    c.vline(26, 8, 42, til[2])

    # Helper to draw an upright pressurized yellow firefighter SCBA cylinder (5px wide)
    def draw_scba_cylinder(x0: int, y_top: int, y_bot: int, tag_col: RGBA) -> None:
        # Chrome top valve & handwheel (y_top..y_top+1)
        c.px(x0 + 2, y_top, stl[6])
        c.px(x0 + 1, y_top + 1, stl[4])
        c.px(x0 + 2, y_top + 1, wht[6])
        c.px(x0 + 3, y_top + 1, tag_col)  # status cap/tag (green FULL / red CHARGING)
        # Rounded yellow composite shoulder (y_top+2)
        c.hline(x0 + 1, x0 + 3, y_top + 2, cha[7])
        c.px(x0 + 1, y_top + 2, yel[5])
        # Cylindrical hi-vis yellow body (y_top+3 .. y_bot-1)
        for cy in range(y_top + 3, y_bot):
            c.px(x0, cy, ink[0])
            c.px(x0 + 1, cy, yel[5] if cy <= y_top + 6 else yel[4])  # specular left highlight
            c.px(x0 + 2, cy, cha[7])                                  # mid safety yellow
            c.px(x0 + 3, cy, cha[5])                                  # cylindrical core shade
            c.px(x0 + 4, cy, ink[0])
        # Iconic crimson-and-white 119 hydrostatic inspection band across mid-cylinder
        mid_y = (y_top + y_bot) // 2 + 1
        c.hline(x0 + 1, x0 + 3, mid_y, mapl[4])
        c.px(x0 + 2, mid_y, wht[6])
        c.hline(x0 + 1, x0 + 3, mid_y + 1, red[3])
        # Black rubber bottom boot cap
        c.hline(x0 + 1, x0 + 3, y_bot, kur[2])

    # --- UPPER TIER: 3 Yellow SCBA Air Cylinders (y=13..25) ---
    draw_scba_cylinder(6, 13, 25, grn[5])
    draw_scba_cylinder(13, 13, 25, grn[5])
    draw_scba_cylinder(20, 13, 25, cha[7])

    # Middle Steel Shelf Deck (y=26) & Upper Locking Safety Bar (y=20..21)
    c.hline(5, 26, 26, stl[4])
    c.hline(5, 26, 20, stl[5])
    c.hline(5, 26, 21, stl[2])
    c.px(6, 20, cha[7])   # left safety latch pin
    c.px(25, 20, cha[7])  # right safety latch pin

    # --- LOWER TIER: 3 Yellow SCBA Air Cylinders (y=27..39) ---
    draw_scba_cylinder(6, 27, 39, grn[5])
    draw_scba_cylinder(13, 27, 39, red[5])
    draw_scba_cylinder(20, 27, 39, grn[5])

    # Lower Locking Safety Bar across lower cylinders (y=34..35)
    c.hline(5, 26, 34, stl[5])
    c.hline(5, 26, 35, stl[2])
    c.px(6, 34, cha[7])
    c.px(25, 34, cha[7])

    # High-pressure braided black fill whip hose connecting top manifold to lower-center tank!
    c.vline(19, 12, 28, kur[1])
    c.px(18, 28, cha[7])  # brass quick-connect fill chuck

    # 3/4 Raised Diamond-Plate Steel Base Platform & Feet (y=40..44)
    c.rect(5, 40, 26, 42, stl[3])
    c.hline(5, 26, 40, stl[5])
    for dx in range(7, 25, 4):
        c.px(dx, 41, stl[6])
        c.px(dx + 1, 41, stl[1])
    # Heavy bolted floor feet
    c.rect(4, 42, 7, 44, ink[0])
    c.hline(5, 6, 43, stl[4])
    c.rect(24, 42, 27, 44, ink[0])
    c.hline(25, 26, 43, stl[4])

    return c


# ---------------------------------------------------------------------------
# 6. oz-w03-fir-lad — 64x16px (4x1, Class A)
# 알루미늄 대형 확장 구조 사다리 — Heavy metallic telescoping rescue ladder
# resting on wall-side brackets.
# ---------------------------------------------------------------------------
def make_fir_lad() -> Canvas:
    c = Canvas(4, 1)  # 64x16
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    mapl = R["maple"]
    red = R["red"]
    aka = R["aka"]
    cha = R["cha"]
    wht = R["white"]
    cwh = R["coolwhite"]

    # Grounded horizontal contact shadow along wall base (x=2..61, y=13..15)
    c.hline(3, 60, 14, ink[0])
    c.hline(6, 57, 15, kur[0])
    for bx in (10, 31, 52):
        c.rect(bx - 1, 13, bx + 3, 15, ink[0])

    # --- Three Crimson-Red Heavy Wall-Side Cradle Brackets (x=9..12, 30..33, 51..54) ---
    for bx in (9, 30, 51):
        # Upper wall mount plate & top clamp hook (y=1..4)
        c.rect(bx, 1, bx + 3, 4, ink[0])
        c.rect(bx + 1, 2, bx + 2, 3, mapl[4])
        c.px(bx + 1, 2, red[5])
        # Lower cradle shoe supporting bottom rail (y=11..14)
        c.rect(bx, 11, bx + 3, 14, ink[0])
        c.rect(bx + 1, 12, bx + 2, 13, mapl[3])

    # --- Main 2-Section Telescoping Aluminum Rescue Ladder (x=2..61, y=2..13) ---
    c.rect(2, 3, 61, 13, ink[0])

    # Dark recessed interior channel between upper & lower I-beam rails (x=5..58, y=6..10)
    c.rect(5, 6, 58, 10, kur[0])

    # Secondary Nested Fly-Section Inner Aluminum Rails (y=6 and y=10)
    c.hline(6, 57, 6, ibu[5])
    c.hline(6, 57, 10, stl[3])

    # Center Black/Orange Halyard Extension Rope & Pulley running along y=8
    for x in range(7, 57):
        c.px(x, 8, kur[2] if x % 3 != 0 else aka[5])

    # 12 Crisp Vertical Fluted Aluminum Rungs (spaced every 4px across x=8..56)
    for rx in range(8, 57, 4):
        c.vline(rx, 5, 11, wht[6])      # bright specular left edge of fluted rung
        c.vline(rx + 1, 5, 11, stl[4])  # brushed aluminum right face
        c.vline(rx + 2, 6, 10, ink[0])  # crisp interior rung cast shadow

    # Chrome spring-loaded rung lock pawls in middle (x=34..37, y=7..9)
    c.rect(34, 7, 36, 9, mapl[4])
    c.px(35, 8, wht[6])

    # Outer Main Brushed Aluminum I-Beam Upper Rail (3/4 top flange y=3..4 + front web y=5)
    c.hline(4, 59, 3, wht[6])          # bright top-lit 3/4 flange edge
    c.hline(4, 59, 4, cwh[4])          # 3/4 top rail plane
    c.hline(4, 59, 5, stl[3])          # front upper I-beam lip

    # Outer Main Brushed Aluminum I-Beam Lower Rail (3/4 inner top lip y=11 + front face y=12)
    c.hline(4, 59, 11, stl[5])         # 3/4 top lip of bottom beam
    c.hline(4, 59, 12, stl[3])         # front vertical web of bottom beam

    # High-visibility Red/Orange Safety End-Caps, Left Rubber Butt Spurs & Right Roof Hooks
    # Left end: heavy black rubber swivel butt spurs + red end caps (x=2..5, y=2..13)
    c.rect(2, 2, 4, 13, ink[0])
    c.vline(3, 3, 5, kur[2])
    c.vline(3, 10, 12, kur[2])
    c.px(2, 4, stl[5])                 # steel ice-spur teeth
    c.px(2, 11, stl[5])
    c.rect(4, 3, 5, 5, mapl[4])
    c.rect(4, 11, 5, 12, mapl[4])

    # Right end: painted red/orange visibility tip markers & folded steel roof hooks (x=57..61)
    c.rect(58, 3, 60, 5, aka[5])
    c.px(59, 3, aka[7])
    c.rect(58, 11, 60, 12, aka[5])
    # Folded chrome roof-hook curve at top-right (x=54..60, y=1..3)
    c.hline(55, 59, 1, ink[0])
    c.hline(55, 59, 2, stl[6])
    c.px(60, 2, wht[6])

    # Heat-sensor & 119 load-rating decals on front aluminum beam
    c.hline(19, 23, 12, red[4])
    c.px(21, 12, wht[6])
    c.hline(42, 45, 12, cha[7])

    # Front Quick-Release Locking Clamps of the 3 Red Wall Brackets overlapping top rail!
    for bx in (9, 30, 51):
        c.rect(bx + 1, 3, bx + 2, 5, mapl[4])
        c.px(bx + 1, 4, cha[7])        # yellow quick-release lever knob

    return c


# ---------------------------------------------------------------------------
# 7. oz-w03-fir-foam — 32x32px (2x2, Class A)
# 소화 약제 통·이동식 대형 분말 소화기 — Wheeled oversized red foam fire
# extinguisher next to white chemical jugs.
# ---------------------------------------------------------------------------
def make_fir_foam() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    mapl = R["maple"]
    red = R["red"]
    cha = R["cha"]
    yel = R["yellow"]
    wht = R["white"]
    cwh = R["coolwhite"]
    blu = R["blue"]
    grn = R["green"]

    # Grounded contact shadow beneath wheeled extinguisher cart & chemical jugs
    c.ellipse(15.5, 27.8, 13.5, 2.8, ink[0])
    c.hline(4, 27, 29, kur[0])

    # --- LEFT-CENTER (x=2..18, y=2..28): Wheeled Oversized 50kg Red Foam Fire Extinguisher ---
    # Rear black/steel tubular cart push-handle rising at top (x=7..14, y=2..7)
    c.rect(7, 2, 14, 7, ink[0])
    c.hline(8, 13, 3, mapl[4])     # red rubberized T-handle grip
    c.px(9, 3, red[5])
    c.vline(8, 4, 7, stl[4])
    c.vline(13, 4, 7, stl[3])

    # Twin oversized rubber cart wheels flanking base (left wheel x=2..5, right wheel x=15..17, y=20..28)
    for wx0, wx1 in ((2, 5), (15, 17)):
        c.rect(wx0, 20, wx1, 28, ink[0])
        c.rect(wx0 + 1, 21, wx1 - 1 if wx1 - wx0 >= 2 else wx0 + 1, 27, kur[2])
        c.px(wx0 + 1, 24, stl[5])  # steel axle hub

    # Coiled Black High-Pressure Hose & Yellow/Chrome Foam Nozzle Wand on left side (x=2..6, y=10..21)
    c.rect(2, 11, 5, 19, ink[0])
    c.vline(3, 12, 18, kur[2])
    c.vline(4, 9, 19, stl[5])      # vertical chrome foam aspirating wand
    c.px(4, 9, cha[7])             # yellow flared foam nozzle tip
    c.px(4, 10, cha[6])

    # Brass Top Valve Assembly & Analog Pressure Gauge (x=9..13, y=5..8)
    c.rect(9, 5, 13, 8, ink[0])
    c.rect(10, 6, 11, 7, cha[7])   # brass valve neck
    c.px(12, 6, wht[6])            # round pressure gauge face
    c.px(11, 5, grn[5])            # safety pin / OK indicator

    # Oversized Crimson Pressurized Extinguisher Tank Body (x=5..15, y=8..27)
    # 3/4 Domed top shoulder (y=8..11)
    c.ellipse(10.0, 10.0, 5.2, 2.6, ink[0])
    c.ellipse(10.0, 10.0, 4.2, 1.8, mapl[4])
    c.hline(8, 10, 9, red[5])      # glossy crimson shoulder highlight
    c.px(8, 9, wht[6])

    # Cylindrical crimson tank body (y=10..26)
    for y in range(10, 27):
        c.px(5, y, ink[0])
        c.px(6, y, mapl[4])
        c.px(7, y, red[4])         # bright left-front cylindrical sheen
        c.px(8, y, mapl[4])
        c.px(9, y, mapl[3])
        c.px(10, y, mapl[3])
        c.px(11, y, mapl[3])
        c.px(12, y, mapl[2])
        c.px(13, y, mapl[1])       # core shadow
        c.px(14, y, mapl[2])       # subtle rim bounce
        c.px(15, y, ink[0])
    c.hline(6, 14, 27, ink[0])
    c.hline(7, 13, 26, kur[1])     # welded steel base skirt

    # Iconic Korean White/Yellow/Blue Foam Extinguisher Instruction Label Band (x=6..14, y=14..19)
    c.rect(7, 14, 13, 19, wht[5])
    c.vline(7, 14, 19, wht[6])
    c.hline(8, 12, 15, red[3])     # red header text
    c.px(8, 17, cha[7])            # Class B yellow square icon
    c.px(10, 17, blu[4])           # Class C blue square icon
    c.px(12, 17, grn[4])           # Class A green icon
    c.hline(8, 12, 18, kur[2])

    # --- RIGHT SIDE (x=17..29, y=11..29): Two White AFFF Foam Chemical Concentrate Jugs ---
    # 1) Back/Larger 20L Rectangular White Plastic Jerrycan (x=17..26, y=11..27)
    c.rect(17, 11, 26, 27, ink[0])
    # Red screw cap on top-left spout (x=18..20, y=10..12) + molded top handle (x=21..25, y=11..13)
    c.rect(18, 10, 20, 12, ink[0])
    c.hline(18, 19, 11, red[4])
    c.px(18, 10, red[5])
    # 3/4 Molded white plastic top shoulder (y=12..15)
    c.rect(18, 12, 25, 15, wht[5])
    c.hline(21, 24, 12, wht[6])    # molded top carry handle
    c.Rect_hole = (22, 13)
    c.px(22, 13, ink[0])           # handle finger slot
    c.px(23, 13, ink[0])
    # Translucent white jerrycan front wall showing amber AFFF foam concentrate fill inside lower half!
    c.rect(18, 16, 25, 20, wht[4])
    c.rect(18, 21, 25, 26, yel[4]) # translucent amber-cream foam concentrate level
    c.vline(18, 16, 26, wht[5])
    c.vline(25, 16, 26, cwh[2])
    # Hazard diamond & "AFFF 3%" chemical label (x=19..24, y=17..21)
    c.rect(19, 17, 24, 21, wht[6])
    c.hline(20, 23, 18, blu[4])
    c.px(20, 19, cha[7])
    c.px(22, 19, red[4])

    # 2) Front-Right Smaller 10L Chemical Jug with Blue Cap (x=21..29, y=18..29)
    c.rect(21, 18, 29, 29, ink[0])
    # Blue cap at x=22..24, y=17..18
    c.rect(22, 17, 24, 18, blu[4])
    c.px(23, 17, blu[5])
    # 3/4 Top shoulder & front body
    c.rect(22, 19, 28, 21, cwh[5])
    c.px(26, 20, ink[0])           # molded handle hole
    c.rect(22, 22, 28, 28, cwh[4])
    c.vline(22, 22, 28, wht[6])
    c.vline(28, 22, 28, cwh[2])
    # Red/yellow chemical warning label on front
    c.rect(23, 23, 27, 26, cha[7])
    c.hline(24, 26, 24, red[4])
    c.px(25, 25, ink[0])

    return c


# ---------------------------------------------------------------------------
# 8. oz-w03-fir-cone — 32x48px (2x3, Class A)
# 재난 현장 지휘 빨간 깃발·비상 조명 — Red rescue command pennant clipped
# to a portable tripod floodlight.
# ---------------------------------------------------------------------------
def make_fir_cone() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    mapl = R["maple"]
    red = R["red"]
    aka = R["aka"]
    cha = R["cha"]
    yel = R["yellow"]
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    grn = R["green"]

    # Grounded contact shadow beneath wide tripod base & battery pack
    c.ellipse(15.5, 43.5, 13.0, 3.0, ink[0])
    c.hline(5, 26, 45, kur[0])

    # Coiled orange heavy-duty extension power cord on ground (x=5..12, y=41..44)
    c.ellipse_ring(8.5, 42.5, 3.5, 1.6, 1.8, 0.7, aka[5])
    c.px(7, 42, aka[7])

    # --- Heavy Yellow/Black Portable Battery Generator Pack at Base (x=10..19, y=34..42) ---
    c.rect(10, 34, 19, 42, ink[0])
    c.rect(11, 35, 18, 37, cha[7]) # 3/4 yellow top lid
    c.hline(11, 18, 35, yel[5])
    c.rect(11, 38, 18, 41, kur[2]) # front dark rugged housing
    c.px(12, 39, grn[5])           # battery charge LEDs
    c.px(13, 39, grn[4])
    c.px(16, 39, red[4])           # master switch

    # Small Red-and-White Reflective Safety Cone beside right tripod leg (x=21..27, y=36..44)
    c.rect(20, 42, 28, 44, ink[0])
    c.hline(21, 27, 43, mapl[3])   # square rubber cone base
    for cy, x0, x1, col in (
        (41, 22, 26, mapl[4]),
        (40, 22, 26, wht[6]),      # white reflective collar
        (39, 23, 25, wht[5]),
        (38, 23, 25, red[4]),
        (37, 23, 25, mapl[4]),
        (36, 24, 24, red[5]),
    ):
        c.hline(x0 - 1, x1 + 1, cy, ink[0])
        c.hline(x0, x1, cy, col)

    # --- Wide Folding Yellow-and-Black Tripod Legs (y=29..45) ---
    # Left splayed leg ((14, 30) -> (4, 43))
    c.line(13, 30, 3, 43, ink[0])
    c.line(15, 30, 5, 43, ink[0])
    c.line(14, 30, 4, 43, cha[7])
    c.rect(3, 42, 5, 44, kur[1])   # rubber foot

    # Right splayed leg ((15, 30) -> (25, 43))
    c.line(14, 30, 24, 43, ink[0])
    c.line(16, 30, 26, 43, ink[0])
    c.line(15, 30, 25, 43, cha[6])
    c.rect(24, 42, 26, 44, kur[1])

    # Horizontal tripod spreader brace bars at y=36
    c.hline(9, 20, 36, stl[3])

    # Center-front tripod leg coming forward (x=13..16, y=30..45)
    c.rect(13, 30, 16, 45, ink[0])
    c.vline(14, 31, 43, cha[7])
    c.vline(15, 31, 43, cha[5])
    c.rect(13, 43, 16, 45, kur[1])

    # Tripod Collar Clamp Hub (x=12..17, y=28..31)
    c.rect(12, 28, 17, 31, ink[0])
    c.rect(13, 29, 16, 30, kur[2])
    c.px(17, 29, red[4])           # red locking knob

    # --- Telescoping Mast (x=13..16, y=12..28) ---
    # Lower yellow outer tube (y=20..28)
    c.rect(13, 20, 16, 28, ink[0])
    c.vline(14, 20, 28, yel[5])
    c.vline(15, 20, 28, cha[6])
    c.hline(13, 16, 20, red[4])    # mid twist-lock collar
    # Upper chrome inner telescoping mast (y=12..19)
    c.rect(13, 12, 16, 19, ink[0])
    c.vline(14, 12, 19, wht[6])
    c.vline(15, 12, 19, stl[4])

    # --- MID-MAST (x=16..29, y=14..26): Crimson-Red 119 Disaster Command Pennant Flag ---
    # Steel flag clips on mast at y=15 and y=25
    c.px(16, 15, stl[6])
    c.px(16, 25, stl[6])
    # Billowing triangular/pennant crimson command flag extending right (x=17..29, y=15..25)
    for x in range(17, 30):
        t = (x - 17) / 12.0
        half_h = max(1, int(round(5.2 * (1.0 - 0.78 * t))))
        wave = 1 if x in (21, 22, 23, 27, 28) else 0
        cy_mid = 20 + wave
        y0 = cy_mid - half_h
        y1 = cy_mid + half_h
        c.px(x, y0 - 1, ink[0])
        c.px(x, y1 + 1, ink[0])
        for y in range(y0, y1 + 1):
            if y == y0 or y == y1:
                col = cha[7]       # gold command fringe border!
            elif x in (20, 21, 26):
                col = mapl[2]      # fabric wave fold shadow
            elif y <= cy_mid - 1:
                col = red[4]       # lit upper crimson fabric
            else:
                col = mapl[4]
            c.px(x, y, col)
    c.vline(30, 19, 22, ink[0])    # crisp right pennant tip outline
    # Crisp White Command Cross / "119" emblem centered on red pennant (x=19..23, y=19..21)
    c.hline(19, 22, 20, wht[6])
    c.vline(20, 19, 21, wht[6])
    c.px(23, 20, wht[6])

    # --- TOP (x=4..25, y=2..13): Dual Rectangular High-Output Portable LED Floodlight Head ---
    # Yellow die-cast T-bar mounting yoke (x=6..23, y=11..13)
    c.rect(6, 11, 23, 13, ink[0])
    c.hline(7, 22, 12, cha[7])

    # Twin Floodlight Lamps: Left Lamp (x=4..13, y=2..11) & Right Lamp (x=16..25, y=2..11)
    for lx0, lx1 in ((4, 13), (16, 25)):
        c.rect(lx0, 2, lx1, 11, ink[0])
        # 3/4 Top black/red cooling-fin housing & yellow bumper corners (y=3..4)
        c.hline(lx0 + 1, lx1 - 1, 3, kur[3])
        c.px(lx0 + 1, 3, mapl[4])
        c.px(lx1 - 1, 3, mapl[4])
        c.hline(lx0 + 1, lx1 - 1, 4, cha[7])  # yellow protective bezel frame
        c.hline(lx0 + 1, lx1 - 1, 10, cha[6])
        # Brilliant cool-white & cyan LED array face (y=5..9)
        c.rect(lx0 + 1, 5, lx1 - 1, 9, gls[6])
        c.rect(lx0 + 2, 6, lx1 - 2, 8, wht[6])
        # Individual reflector grid dots
        c.px(lx0 + 3, 7, cwh[4])
        c.px(lx0 + 6, 7, cwh[4])
    # Black coiled power cable looping down from lamps to mast
    c.px(14, 10, kur[1])
    c.px(15, 10, kur[1])

    return c


# ---------------------------------------------------------------------------
# 9. oz-w03-fir-cot — 32x48px (2x3, Class A)
# 구조대 대기실 간이 침대·비상 부츠 — Neat firehouse standby bunk beside
# black-and-yellow rubber bunker boots.
# ---------------------------------------------------------------------------
def make_fir_cot() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    mapl = R["maple"]
    red = R["red"]
    cha = R["cha"]
    yel = R["yellow"]
    wht = R["white"]
    cwh = R["coolwhite"]
    nav = R["navy"]
    blu = R["blue"]
    grn = R["green"]

    # Grounded contact shadows under standby cot, bedside stool & rubber bunker boots
    c.ellipse(12.5, 42.5, 10.5, 3.0, ink[0])
    c.ellipse(25.5, 43.0, 5.2, 2.2, ink[0])
    c.hline(4, 28, 44, kur[0])

    # --- LEFT / CENTER (x=2..21, y=4..43): Neat Firehouse Standby Folding Cot (3/4 North-South) ---
    # North tubular steel headboard rail (x=3..20, y=4..8)
    c.rect(3, 4, 20, 8, ink[0])
    c.hline(4, 19, 5, stl[5])      # 3/4 top tubular bar highlight
    c.hline(4, 19, 6, stl[3])
    c.vline(4, 5, 8, stl[5])
    c.vline(19, 5, 8, stl[3])

    # Cot Mattress & Bedding Body (x=2..21, y=7..39)
    c.rect(2, 7, 21, 39, ink[0])

    # Upper dark canvas cot deck & crisp white cotton pillow (y=8..14)
    c.rect(3, 8, 20, 14, nav[1])
    # Plump white pillow (x=5..18, y=8..13)
    c.rect(5, 8, 18, 13, cwh[3])
    c.rect(6, 8, 17, 12, wht[5])
    c.hline(7, 16, 9, wht[6])      # top-left pillow highlight
    c.hline(7, 16, 12, cwh[3])     # pillow crease

    # Neat folded crisp white top-sheet turn-down band (y=14..16)
    c.rect(3, 14, 20, 16, wht[5])
    c.hline(3, 20, 14, wht[6])
    c.hline(3, 20, 16, cwh[3])

    # Taut Deep Navy-Blue Firehouse Wool Blanket (3/4 top plane y=17..35 + front drop y=36..38)
    c.rect(3, 17, 20, 35, nav[3])
    c.vline(3, 17, 35, blu[3])     # left edge overcast top highlight
    c.vline(4, 17, 35, nav[4])
    c.vline(19, 17, 35, nav[2])    # right side bevel shade
    c.vline(20, 17, 35, nav[1])
    # Subtle horizontal blanket fold creases
    c.hline(5, 18, 22, nav[2])
    c.hline(5, 18, 23, nav[4])

    # Iconic Crimson-Red & White Woven 119 Firehouse Stripe across lower blanket (y=28..31)
    c.hline(3, 20, 28, mapl[4])
    c.hline(3, 20, 29, red[4])
    c.hline(3, 20, 30, mapl[3])
    c.px(3, 29, red[5])
    # Small white woven cross emblem centered on stripe (x=11..12, y=28..30)
    c.hline(10, 13, 29, wht[6])
    c.vline(11, 28, 30, wht[6])
    c.vline(12, 28, 30, wht[5])

    # 3/4 Front Vertical Overhang of Blanket & Steel Cot Footboard Rail (y=35..43)
    c.hline(3, 20, 35, blu[3])     # front mattress corner bevel
    c.rect(3, 36, 20, 38, nav[1])  # front vertical blanket drop
    c.hline(4, 19, 39, stl[4])     # exposed steel front cot bar
    c.hline(3, 20, 40, ink[0])

    # Front & mid folding steel cot legs with black rubber floor caps (x=3..5, x=18..20, y=39..43)
    for lx in (3, 18):
        c.rect(lx, 39, lx + 2, 43, ink[0])
        c.vline(lx + 1, 39, 41, stl[4])
        c.hline(lx, lx + 2, 42, kur[1])
    # Side scissor-leg peek on right edge at y=24..27
    c.vline(21, 24, 27, stl[3])

    # --- RIGHT SIDE UPPER (x=22..30, y=15..26): Small Steel Standby Stool with Radio & Pager ---
    c.rect(22, 15, 30, 25, ink[0])
    c.rect(23, 16, 29, 19, stl[4]) # 3/4 steel stool top
    c.hline(23, 29, 16, stl[5])
    c.rect(23, 20, 29, 21, mapl[3])# red front apron stripe
    # Stool legs (y=22..25)
    c.vline(23, 22, 25, stl[3])
    c.vline(29, 22, 25, stl[2])
    c.rect(24, 22, 28, 25, None)   # open space under stool!
    c.vline(22, 22, 25, ink[0])
    c.vline(24, 22, 25, ink[0])
    c.vline(28, 22, 25, ink[0])
    c.vline(30, 22, 25, ink[0])
    # Standby 119 walkie-talkie & yellow flashlight resting on stool top (y=13..18)
    c.vline(25, 13, 15, kur[2])    # radio antenna
    c.rect(24, 15, 25, 18, kur[1])
    c.px(24, 16, grn[5])           # green standby LED
    c.rect(27, 16, 28, 18, cha[7]) # yellow right-angle flashlight
    c.px(27, 18, wht[6])

    # --- RIGHT SIDE LOWER (x=21..30, y=28..44): Pair of Black-and-Yellow Firefighter Rubber Bunker Boots ---
    # Placed side-by-side ready for instant step-in turnout!
    # Left Boot (x=21..25, y=28..42) & Right Boot (x=25..30, y=29..43)
    for bx, by_top, by_bot in ((21, 28, 42), (25, 29, 43)):
        # Boot outline
        c.rect(bx, by_top, bx + 4, by_bot, ink[0])
        # Red/yellow side pull-on loops sticking up at top rim
        c.px(bx, by_top, red[4])
        c.px(bx + 3, by_top, red[4])
        # Wide dark open boot shaft mouth (3/4 top ellipse view!)
        c.hline(bx + 1, bx + 3, by_top, cha[7])      # yellow top binding trim
        c.hline(bx + 1, bx + 2, by_top + 1, kur[0])  # dark hollow interior opening
        # Glossy black vulcanized rubber shaft
        for sy in range(by_top + 2, by_bot - 3):
            c.px(bx + 1, sy, kur[3])  # specular vertical rubber highlight
            c.px(bx + 2, sy, kur[1])
            c.px(bx + 3, sy, kur[0])
        # Hi-vis yellow reflective ankle band
        c.hline(bx + 1, bx + 3, by_bot - 4, cha[7])
        c.px(bx + 1, by_bot - 4, yel[5])
        # Reinforced safety-yellow steel-toe rubber cap protruding forward-down (y=by_bot-2..by_bot-1)
        c.hline(bx + 1, bx + 3, by_bot - 2, cha[7])
        c.px(bx + 2, by_bot - 2, yel[5])
        c.hline(bx + 1, bx + 3, by_bot - 1, kur[1])  # thick lugged black rubber sole

    return c


# ---------------------------------------------------------------------------
# 10. oz-w03-fir-bay — 48x32px (3x2, Class C, decal)
# 소방차 차고지 노란 출동 유도선(바닥) — Walkable grey firehouse garage
# concrete marked with bold yellow-red bay stripes.
# ---------------------------------------------------------------------------
def make_fir_bay() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    con = R["concrete"]
    pav = R["pavement"]
    asp = R["asphalt"]
    stl = R["steel"]
    mapl = R["maple"]
    red = R["red"]
    cha = R["cha"]
    yel = R["yellow"]

    # Flat walkable Class C concrete apparatus-bay apron decal (NO vertical height, NO drop shadow).
    # Chamfered/weathered outer concrete slab silhouette so it blends naturally onto garage/asphalt floors.
    for y in range(1, 31):
        # Subtle ragged/chamfered concrete slab margins at corners & edges
        margin = 1
        if y in (1, 30):
            margin = 4
        elif y in (2, 29):
            margin = 2
        x0 = margin
        x1 = 47 - margin
        for x in range(x0, x1 + 1):
            is_border = (
                y == 1
                or y == 30
                or x == x0
                or x == x1
                or (y in (2, 29) and (x <= x0 + 1 or x >= x1 - 1))
            )
            if is_border:
                c.px(x, y, pav[1])
            else:
                # Subtle speckled overcast garage concrete texture
                h = (x * 7 + y * 13) % 11
                base = con[3] if h <= 6 else (con[2] if h <= 9 else con[4])
                c.px(x, y, base)

    # Concrete expansion-joint grooves dividing slab (x=24 vertical, y=15 horizontal)
    c.vline(24, 2, 29, pav[1])
    c.vline(25, 2, 29, con[4])
    c.hline(2, 45, 15, pav[1])
    c.hline(2, 45, 16, con[4])

    # Subtle weathered concrete hairline crack & dark diesel oil drip smudge
    c.line(10, 11, 14, 14, pav[1])
    c.ellipse(34.5, 19.5, 3.2, 1.8, asp[2])
    c.ellipse(34.5, 19.5, 1.8, 1.0, asp[1])

    # Dual Fire-Engine Heavy Tire-Tread Skid Tracks running horizontally across bay (y=9..11 & y=20..22)
    for ty in (10, 21):
        for tx in range(3, 45):
            if tx % 2 == 0:
                c.px(tx, ty - 1, pav[2])
                c.px(tx, ty + 1, pav[2])
            else:
                c.px(tx, ty, asp[2])

    # --- Bold Top & Bottom Yellow-and-Crimson Diagonal Hazard Bay Border Stripes ---
    # Top hazard border strip (y=3..7, x=4..43) & Bottom hazard border strip (y=24..28, x=4..43)
    for by0, by1 in ((3, 7), (24, 28)):
        c.hline(4, 43, by0, pav[1])
        c.hline(4, 43, by1, pav[1])
        for y in range(by0 + 1, by1):
            for x in range(4, 44):
                # Authentic chipped paint scuffed by fire truck tires around x=15..18 & x=31..33
                if (x + y * 3) % 19 == 0:
                    c.px(x, y, con[2])
                    continue
                stripe = ((x + y) // 3) % 2 == 0
                if stripe:
                    col = cha[7] if y == by0 + 1 else cha[6]
                else:
                    col = red[3] if y == by0 + 1 else mapl[3]
                c.px(x, y, col)

    # --- Flush Recessed Steel Garage Trench Drain Grate in Center-Left (x=7..18, y=13..18) ---
    c.rect(7, 13, 18, 18, pav[0])
    c.frame(7, 13, 18, 18, stl[3])
    for gx in range(9, 18, 2):
        c.vline(gx, 14, 17, stl[4])
        c.vline(gx - 1, 14, 17, asp[0])

    # --- Bold Painted Yellow Apparatus Exit Directional Chevrons ("> >") & Center Guide Line ---
    # Dashed yellow center guide line
    for dx in (21, 22, 23, 29, 30, 31, 38, 39, 40):
        c.hline(dx, dx, 15, cha[7])
        c.hline(dx, dx, 16, cha[6])

    # Two crisp painted yellow exit chevrons pointing right (`>` at x=25..29 and `>` at x=34..38, y=11..20)
    for cx0 in (24, 34):
        for step in range(0, 5):
            # Upper diagonal arm of chevron
            c.px(cx0 + step, 11 + step, cha[7])
            c.px(cx0 + step + 1, 11 + step, yel[4])
            # Lower diagonal arm of chevron
            c.px(cx0 + step, 20 - step, cha[7])
            c.px(cx0 + step + 1, 20 - step, cha[6])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("oz-w03-fir-gear", 3, 3, "Class A", make_fir_gear),
    ("oz-w03-fir-hose", 3, 2, "Class A", make_fir_hose),
    ("oz-w03-fir-desk", 4, 2, "Class A", make_fir_desk),
    ("oz-w03-fir-tool", 3, 2, "Class A", make_fir_tool),
    ("oz-w03-fir-tank", 2, 3, "Class A", make_fir_tank),
    ("oz-w03-fir-lad", 4, 1, "Class A", make_fir_lad),
    ("oz-w03-fir-foam", 2, 2, "Class A", make_fir_foam),
    ("oz-w03-fir-cone", 2, 3, "Class A", make_fir_cone),
    ("oz-w03-fir-cot", 2, 3, "Class A", make_fir_cot),
    ("oz-w03-fir-bay", 3, 2, "Class C (decal)", make_fir_bay),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 340
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 31, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Occult Zombie oz03_barricade_shelter_vehicles - Batch oz03_b08 119 Firehouse & Rescue (4x QA + 1x | occult-zombie.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(27, 32, 43, 255), outline=(62, 72, 92, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (264 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 48, 60, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(52, 59, 74, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 80, 100, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 80, 100, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(92, 104, 128, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 45, 58, 255), outline=(94, 106, 130, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("oz-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 174, 198, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
