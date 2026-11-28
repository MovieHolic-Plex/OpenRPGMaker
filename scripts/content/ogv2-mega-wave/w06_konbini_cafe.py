#!/usr/bin/env python3
"""Agent 6 of 10 — Convenience Store, Cafe & Arcade 1-Pass Pixel Art Generator.

Generates 6 strict 3/4 top-down sprites locked to harness/object-gen-v2/palettes/fable-city.json:
  1. mc-ogv2-konbini-open-chill.png (48x32)
  2. mc-ogv2-konbini-hot-oden.png   (32x32)
  3. mc-ogv2-konbini-gondola.png    (48x32)
  4. mc-ogv2-cafe-espresso-bar.png  (48x32)
  5. mc-ogv2-arcade-claw-pair.png   (32x48)
  6. mc-ogv2-vending-duo.png        (32x48)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-wave-all" / "pieces"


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
        self.px_access = self.im.load()

    def px(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = c

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, c)

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out_path = OUT_DIR / filename
        self.im.save(out_path)
        return out_path


# ---------------------------------------------------------------------------
# 1. mc-ogv2-konbini-open-chill.png (48x32, 3x2, wall)
#    Korean Convenience Store Open Lunchbox & Samgak-Kimbap Chiller
# ---------------------------------------------------------------------------
def build_konbini_open_chill() -> Path:
    c = Canvas(48, 32)
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    tl = R["teal"]
    gr = R["green"]
    gl = R["glass"]
    ku = R["kuro"]
    rd = R["red"]
    or_ = R["orange"]
    yl = R["yellow"]
    pk = R["pink"]
    fl = R["foliage"]
    cr = R["cream"]
    cd = R["cedar"]
    bl = R["blue"]

    # 3/4 Tapered Refrigerated Canopy Roof (y=1..5)
    c.hline(4, 43, 1, st[1])
    c.hline(3, 44, 2, cw[3])
    c.px(3, 2, st[1])
    c.px(44, 2, st[1])
    c.hline(4, 24, 2, cw[5])  # top-left daylight highlight
    c.hline(2, 45, 3, cw[4])
    c.px(2, 3, st[1])
    c.px(45, 3, st[1])
    c.hline(2, 45, 4, cw[3])
    c.px(2, 4, st[1])
    c.px(45, 4, st[1])
    c.hline(1, 46, 5, cw[5])
    c.px(1, 5, st[0])
    c.px(46, 5, st[0])

    # Rooftop condenser louver housing on top plane (x=14..33, y=2..4)
    c.rect(14, 2, 33, 3, st[2])
    c.hline(15, 32, 2, st[4])
    for lx in range(16, 32, 2):
        c.px(lx, 3, ku[1])
        c.px(lx + 1, 3, st[3])
    c.hline(14, 33, 4, cw[2])

    # Curved Fresh Teal/Green CU/GS Canopy Fascia (y=6..9)
    c.hline(1, 46, 6, tl[4])
    c.hline(2, 22, 6, tl[5])  # bright top-left sheen
    c.px(1, 6, tl[0])
    c.px(46, 6, tl[0])

    c.hline(1, 46, 7, tl[3])
    c.hline(2, 16, 7, tl[4])
    c.hline(32, 45, 7, gr[3])
    c.px(1, 7, tl[0])
    c.px(46, 7, tl[0])
    # Mini convenience-store fresh icon/text pixels on canopy center (x=18..29)
    for sx in (19, 20, 22, 24, 25, 27, 28):
        c.px(sx, 7, wh[6])
    c.px(17, 7, yl[5])
    c.px(30, 7, gr[5])

    c.hline(1, 46, 8, tl[2])
    c.hline(2, 45, 8, gr[4])
    c.hline(4, 18, 8, tl[3])
    c.px(1, 8, tl[0])
    c.px(46, 8, tl[0])

    # Under-canopy chilled air curtain slot + bright LED strip (y=9)
    c.hline(1, 46, 9, ku[1])
    c.px(1, 9, st[0])
    c.px(46, 9, st[0])
    c.hline(4, 43, 9, gl[6])
    for ax in range(5, 43, 3):
        c.px(ax, 9, wh[6])
        c.px(ax + 2, 9, st[2])

    # Curved Side Cheek Glass/Metal Panels (x=1..3 & x=44..46, y=10..26)
    # Slight ergonomic step: x=2..3 at y=10..17, widening to x=1..3 at y=18..26
    for y in range(10, 18):
        c.px(2, y, st[0])
        c.px(3, y, gl[4] if y % 3 != 0 else gl[5])
        c.px(44, y, gl[3] if y % 3 != 0 else gl[4])
        c.px(45, y, st[0])
    for y in range(18, 26):
        c.px(1, y, st[0])
        c.px(2, y, cw[4] if y < 22 else cw[3])
        c.px(3, y, cw[2])
        c.px(44, y, cw[2])
        c.px(45, y, cw[1])
        c.px(46, y, st[0])

    # Deep Refrigerated Open Interior Back Wall (x=4..43, y=10..25)
    c.rect(4, 10, 43, 25, ku[1])
    # Cold back-wall stainless ducting & subtle cool-blue lit gradient
    for y in (10, 15, 21):
        c.hline(4, 43, y, gl[2])
    for vx in (12, 24, 36):
        c.vline(vx, 10, 24, ku[2])

    # --- TIER 1 (y=10..14): Samgak-Kimbap (삼각김밥) & Sandwiches ---
    # 6 Triangular Samgak-Kimbap on left/center (x=5..28)
    seal_colors = [rd[4], yl[4], or_[4], tl[4], rd[3], gr[4]]
    for i, sx in enumerate(range(5, 29, 4)):
        # Pyramid nori triangle (3px wide base at y=13, 3px mid at y=12, 1px apex at y=11)
        c.px(sx + 1, 11, ku[2])
        c.px(sx, 12, ku[0])
        c.px(sx + 1, 12, seal_colors[i])  # flavor center label
        c.px(sx + 2, 12, fl[0])
        c.px(sx, 13, wh[5])  # rice corner peek
        c.px(sx + 1, 13, ku[0])
        c.px(sx + 2, 13, wh[4] if i % 2 == 0 else ku[1])
    # 3 Triangle Club Sandwiches on right (x=30..42)
    sand_fills = [(rd[4], yl[4]), (fl[5], or_[4]), (pk[4], wh[6])]
    for i, sx in enumerate((30, 34, 38)):
        f1, f2 = sand_fills[i]
        c.hline(sx, sx + 3, 11, cr[6])
        c.px(sx, 12, cr[5])
        c.px(sx + 1, 12, f1)
        c.px(sx + 2, 12, f2)
        c.px(sx + 3, 12, cd[4])
        c.hline(sx, sx + 3, 13, cr[4])
        c.px(sx + 1, 13, fl[4])
    # Tier 1 Shelf Rail + Price Wobblers (y=14)
    c.hline(4, 43, 14, st[5])
    c.hline(4, 20, 14, wh[5])
    for tx in (7, 15, 23, 32, 39):
        c.px(tx, 14, yl[4])
        c.px(tx + 1, 14, rd[4])

    # --- TIER 2 (y=15..20): Korean Bento Lunchboxes (도시락) ---
    # 5 Angled 3/4 Bento Boxes showing rice + colorful side dishes
    bento_specs = [
        (5, 11, wh[6], or_[4], rd[4], fl[5]),
        (13, 19, wh[5], yl[4], rd[3], fl[4]),
        (21, 27, wh[6], cd[4], or_[4], yl[5]),
        (29, 35, cr[5], rd[4], fl[5], yl[4]),
        (37, 42, wh[6], or_[5], ku[0], fl[4]),  # kimbap roll tray on far right
    ]
    for x0, x1, rice_c, side1, side2, veg in bento_specs:
        # Outer dark bento tray rim
        c.rect(x0, 16, x1, 19, ku[0])
        c.hline(x0, x1, 16, rd[2])  # red/lacquer inner lip
        # White rice compartment (left half)
        mid = (x0 + x1) // 2
        c.rect(x0 + 1, 17, mid, 18, rice_c)
        c.px(x0 + 2, 17, ku[1])  # black sesame dot
        # Side dish compartments (right half)
        c.px(mid + 1, 17, side1)
        if mid + 2 <= x1 - 1:
            c.px(mid + 2, 17, side2)
        c.px(mid + 1, 18, veg)
        if mid + 2 <= x1 - 1:
            c.px(mid + 2, 18, side1)
    # Tier 2 Shelf Rail + Promo Tags (y=20)
    c.hline(4, 43, 20, st[5])
    c.hline(4, 18, 20, wh[5])
    for tx in (8, 17, 25, 33, 40):
        c.px(tx, 20, rd[4])
        c.px(tx + 1, 20, wh[6])

    # --- TIER 3 / DEEP CHILLED WELL (y=21..25): Milk Cartons, Banana Milk & Salads ---
    # Banana milk jars (x=5..10): iconic chubby yellow jars with green caps!
    for bx in (5, 8):
        c.hline(bx, bx + 1, 22, gr[4])  # green foil cap
        c.rect(bx, 23, bx + 1, 24, yl[4])
        c.px(bx, 23, yl[5])
    # Strawberry & White & Coffee gable-top milk cartons (x=11..22)
    milks = [(11, pk[4], pk[5]), (14, cw[5], bl[3]), (17, wh[6], gr[3]), (20, cd[4], cr[5])]
    for mx, body_c, acc_c in milks:
        c.px(mx, 21, wh[6])
        c.px(mx + 1, 21, acc_c)
        c.rect(mx, 22, mx + 1, 24, body_c)
        c.px(mx, 23, acc_c)
    # Fresh Salad Bowls & Chilled Cup Meals (x=24..42)
    for sx in (24, 29, 34, 39):
        c.hline(sx, sx + 3, 22, gl[5])  # clear dome lid
        c.px(sx + 1, 22, wh[6])
        c.hline(sx, sx + 3, 23, fl[5])
        c.px(sx + 1, 23, rd[4])  # cherry tomato
        c.px(sx + 2, 23, yl[4])  # corn/egg
        c.hline(sx, sx + 3, 24, fl[3])
    c.hline(4, 43, 25, st[3])

    # Front Bumper Guard + Chilled Air Return Grille (y=26..28)
    c.hline(1, 46, 26, tl[4])
    c.hline(2, 24, 26, tl[5])
    c.px(1, 26, st[0])
    c.px(46, 26, st[0])

    c.hline(1, 46, 27, cw[4])
    c.px(1, 27, st[0])
    c.px(46, 27, st[0])
    # Dark chilled-air intake slots across front bumper
    for gx in range(5, 38, 2):
        c.px(gx, 27, ku[1])
        c.px(gx + 1, 27, st[3])
    # Digital temperature readout on right (4°C green LED)
    c.rect(39, 27, 43, 28, ku[0])
    c.px(40, 27, gr[5])
    c.px(42, 27, gr[4])

    c.hline(1, 46, 28, cw[2])
    c.px(1, 28, st[0])
    c.px(46, 28, st[0])

    # Recessed Dark Plinth & 4 Leveling Feet (y=29..31) — non-boxy bottom!
    c.hline(2, 45, 29, ku[1])
    c.px(2, 29, ku[0])
    c.px(45, 29, ku[0])
    c.hline(2, 45, 30, ku[0])
    for fx in (3, 15, 29, 41):
        c.hline(fx, fx + 3, 30, st[1])
        c.hline(fx, fx + 3, 31, ku[0])
        c.px(fx + 1, 31, st[1])

    return c.save("mc-ogv2-konbini-open-chill.png")


# ---------------------------------------------------------------------------
# 2. mc-ogv2-konbini-hot-oden.png (32x32, 2x2, floor)
#    Steaming Oden & Hot-Snack (Hoppang) Warmer Station
# ---------------------------------------------------------------------------
def build_konbini_hot_oden() -> Path:
    c = Canvas(32, 32)
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    gl = R["glass"]
    ku = R["kuro"]
    rd = R["red"]
    or_ = R["orange"]
    yl = R["yellow"]
    pk = R["pink"]
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    tl = R["teal"]
    gr = R["green"]

    # Delicate Rising Steam Pixels over Left Oden Pot (y=1..6, x=4..13)
    steam_pts = [
        (5, 2, wh[6]), (6, 3, cw[4]), (5, 4, cw[5]),
        (9, 1, cw[4]), (10, 2, wh[6]), (9, 3, cw[5]), (10, 5, wh[5]),
        (13, 2, cw[4]), (12, 4, wh[6]), (13, 5, cw[5]),
    ]
    for sx, sy, sc in steam_pts:
        c.px(sx, sy, sc)

    # --- RIGHT APPLIANCE (x=16..29, y=2..18): Domed Glass Hoppang & Hot-Snack Warmer ---
    # Rounded Red & Chrome Dome Top (y=2..5)
    c.hline(19, 26, 2, rd[1])
    c.hline(20, 24, 2, rd[3])
    c.hline(17, 28, 3, rd[3])
    c.hline(18, 23, 3, rd[5])  # dome specular
    c.px(17, 3, rd[0])
    c.px(28, 3, rd[0])
    c.hline(16, 29, 4, rd[4])
    c.px(16, 4, rd[0])
    c.px(29, 4, rd[0])
    # Warm yellow "호빵" badge in center of dome fascia
    c.hline(21, 24, 4, yl[5])
    c.px(22, 4, rd[3])
    c.hline(16, 29, 5, st[5])
    c.px(16, 5, st[1])
    c.px(29, 5, st[1])

    # Curved Glass Illuminated Showcase Body (y=6..16, x=16..29)
    for y in range(6, 17):
        c.px(16, y, st[1])
        c.px(17, y, gl[5] if y % 2 == 0 else gl[6])  # curved left glass reflection
        for x in range(18, 28):
            c.px(x, y, or_[2] if y > 11 else yl[2])  # warm heat-lamp interior
        c.px(28, y, gl[4])
        c.px(29, y, st[0])

    # Top Steamer Rack (y=7..10): Fluffy Steamed Hoppang Buns (white, cream/yellow, pink pizza/veggie)
    # 3 round steamed buns sitting on perforated rack
    # Bun 1 (white red-bean hoppang, x=18..20)
    c.hline(18, 20, 8, wh[6])
    c.hline(18, 20, 9, cr[5])
    c.px(19, 7, wh[6])
    # Bun 2 (golden corn/curry hoppang, x=22..24)
    c.px(23, 7, yl[5])
    c.hline(22, 24, 8, yl[5])
    c.hline(22, 24, 9, yl[4])
    # Bun 3 (pink/sweet hoppang, x=25..27)
    c.px(26, 7, pk[5])
    c.hline(25, 27, 8, pk[5])
    c.hline(25, 27, 9, pk[3])
    # Perforated stainless steamer shelf (y=10)
    c.hline(17, 28, 10, st[5])
    for rx in range(18, 28, 2):
        c.px(rx, 10, st[3])

    # Lower Rack (y=12..15): Crispy Golden Fried Chicken Skewers & Sausages
    c.hline(18, 20, 12, or_[5])
    c.hline(18, 20, 13, or_[4])
    c.hline(18, 20, 14, cd[3])
    c.hline(22, 24, 12, yl[5])
    c.hline(22, 24, 13, or_[4])
    c.hline(22, 24, 14, rd[3])
    c.hline(25, 27, 12, rd[4])
    c.hline(25, 27, 13, rd[3])
    c.hline(25, 27, 14, or_[3])
    c.hline(17, 28, 15, st[4])
    c.hline(17, 28, 16, yl[4])  # bottom heat reflector glow

    # Warmer Base Control Strip (y=17..18, x=16..29)
    c.rect(16, 17, 29, 18, rd[2])
    c.px(16, 17, ku[0])
    c.px(29, 17, ku[0])
    c.px(16, 18, ku[0])
    c.px(29, 18, ku[0])
    c.hline(17, 28, 17, rd[3])
    c.px(18, 18, or_[5])  # glowing heat switch
    c.px(19, 18, yl[5])
    c.hline(22, 26, 18, st[4])

    # --- LEFT APPLIANCE (x=2..15, y=6..18): Stainless 6-Grid Oden Broth Pot ---
    # Clear rear sneeze-guard lip (y=6..7, x=3..14)
    c.hline(3, 14, 6, gl[5])
    c.hline(4, 10, 6, wh[6])
    # 3/4 Stainless Outer Pot Rim (x=2..15, y=7..16)
    c.rect(2, 7, 15, 16, st[4])
    c.hline(3, 14, 7, st[6])
    c.px(3, 7, wh[6])
    c.px(2, 7, st[1])
    c.px(15, 7, st[1])
    for y in range(8, 16):
        c.px(2, y, st[1])
        c.px(3, y, st[5])
        c.px(14, y, st[3])
        c.px(15, y, st[0])
    c.hline(2, 15, 16, st[5])
    c.px(2, 16, st[1])
    c.px(15, 16, st[0])

    # 6-Compartment Broth Interior (x=4..13, y=8..15: 3 cols x 2 rows)
    c.rect(4, 8, 13, 15, ch[3])
    # Golden dashi broth shading per cell
    for cy in (8, 12):
        for cx in (4, 7, 11):
            w_cell = 2 if cx < 11 else 3
            c.rect(cx, cy, cx + w_cell - 1, cy + 2, yl[2])
            c.px(cx, cy, or_[3])
    # Stainless 6-grid dividers (x=6, x=10, and y=11)
    c.vline(6, 8, 15, st[5])
    c.vline(10, 8, 15, st[5])
    c.hline(4, 13, 11, st[5])

    # Oden Skewers & Ingredients poking out of the 6 cells!
    # Top-left cell (x=4..5, y=8..10): folded wavy fishcake + skewer tip at y=7
    c.px(4, 7, cr[6])  # bamboo skewer tip
    c.px(4, 9, cr[5])
    c.px(5, 9, or_[4])
    c.px(5, 10, cr[4])
    # Top-mid cell (x=7..9, y=8..10): round white fishballs & daikon
    c.px(8, 7, cr[6])
    c.px(7, 9, wh[6])
    c.px(8, 9, cr[5])
    c.px(9, 10, yl[4])
    # Top-right cell (x=11..13, y=8..10): chikuwa tube
    c.px(13, 7, cr[6])
    c.px(11, 9, cd[5])
    c.px(12, 9, ch[5])
    c.px(12, 10, cr[5])
    # Bottom-left cell (x=4..5, y=12..14): spicy red fishcake skewer
    c.px(4, 12, cr[6])
    c.px(5, 13, rd[4])
    c.px(4, 14, or_[4])
    # Bottom-mid cell (x=7..9, y=12..14): golden fried tofu / odeng
    c.px(7, 13, yl[5])
    c.px(8, 13, or_[4])
    c.px(9, 14, cr[5])
    # Bottom-right cell (x=11..13, y=12..14): konjac & fishball
    c.px(11, 13, cw[4])
    c.px(12, 14, wh[6])
    c.px(13, 13, cd[4])

    # Oden Pot Front Stainless Fascia & Temp Dial (y=17..18, x=2..15)
    c.rect(2, 17, 15, 18, st[3])
    c.hline(3, 14, 17, st[4])
    c.px(2, 17, st[0])
    c.px(2, 18, st[0])
    c.px(15, 17, st[0])
    c.px(15, 18, st[0])
    c.px(4, 18, ku[0])  # temp dial
    c.px(5, 18, rd[4])  # heating LED
    c.px(6, 18, gr[4])
    c.hline(9, 13, 18, wh[5])  # label plate

    # --- CLEAN STORE COUNTER CABINET (y=19..31, x=1..30) ---
    # 3/4 Countertop Surface & Lip (y=19..21)
    c.hline(1, 30, 19, wh[6])
    c.px(1, 19, st[1])
    c.px(30, 19, st[1])
    # Tiny soy-sauce dispenser & paper cup stack on front-left ledge
    c.px(2, 18, wh[6])
    c.px(2, 19, rd[4])
    c.hline(1, 30, 20, cw[5])
    c.px(1, 20, st[1])
    c.px(30, 20, st[1])
    c.hline(1, 30, 21, cw[3])
    c.px(1, 21, st[0])
    c.px(30, 21, st[0])

    # Convenience Store Stripe Band (y=22..23: fresh teal + warm orange like Gold ref!)
    c.hline(1, 30, 22, tl[3])
    c.hline(2, 16, 22, tl[4])
    c.px(1, 22, ku[0])
    c.px(30, 22, ku[0])
    c.hline(1, 30, 23, or_[4])
    c.hline(2, 16, 23, or_[5])
    c.px(1, 23, ku[0])
    c.px(30, 23, ku[0])

    # Lower Counter Cabinet Doors (y=24..28, x=1..30)
    c.rect(1, 24, 30, 28, cw[4])
    for y in range(24, 29):
        c.px(1, y, st[0])
        c.px(2, y, cw[5])
        c.px(29, y, cw[2])
        c.px(30, y, st[0])
    c.hline(2, 29, 28, cw[2])
    # Two recessed cabinet door panels + center seam
    c.vline(15, 24, 28, cw[2])
    c.hline(4, 13, 25, cw[2])
    c.hline(17, 27, 25, cw[2])
    c.rect(4, 26, 13, 27, cw[3])
    c.rect(17, 26, 27, 27, cw[3])

    # Stepped Dark Plinth & Feet (y=29..31, x=2..29)
    c.hline(2, 29, 29, ku[1])
    c.px(2, 29, ku[0])
    c.px(29, 29, ku[0])
    c.hline(2, 29, 30, ku[0])
    for fx in (3, 12, 17, 26):
        c.hline(fx, fx + 2, 31, ku[0])

    return c.save("mc-ogv2-konbini-hot-oden.png")


# ---------------------------------------------------------------------------
# 3. mc-ogv2-konbini-gondola.png (48x32, 3x2, floor)
#    Convenience Store Promo Gondola Aisle Shelf (1+1 / 2+1)
# ---------------------------------------------------------------------------
def build_konbini_gondola() -> Path:
    c = Canvas(48, 32)
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    ku = R["kuro"]
    rd = R["red"]
    or_ = R["orange"]
    yl = R["yellow"]
    gr = R["green"]
    bl = R["blue"]
    tl = R["teal"]
    pk = R["pink"]
    fl = R["foliage"]
    cr = R["cream"]
    wd = R["wood"]
    cd = R["cedar"]
    gl = R["glass"]

    # --- TOP PROMO HEADER SIGN & OVERSTOCK TOP CAP SHELF (y=1..9) ---
    # Center 1+1 / EVENT Promo Header Board (x=16..31, y=1..4)
    c.hline(17, 30, 1, rd[1])
    c.rect(16, 2, 31, 4, rd[4])
    c.px(16, 2, rd[1])
    c.px(31, 2, rd[1])
    c.hline(17, 30, 2, rd[5])
    # Crisp "1+1 SALE" yellow/white pixel lettering on promo sign
    for px_x, col in [
        (18, wh[6]), (20, yl[5]), (22, wh[6]),
        (25, yl[5]), (26, yl[5]), (28, wh[6]), (29, wh[6]),
    ]:
        c.px(px_x, 3, col)

    # 3/4 Gondola Top Cap Deck (tapered x=4..43 at y=3 widening to x=2..45 at y=8)
    c.hline(5, 15, 3, st[2])
    c.hline(32, 42, 3, st[2])
    c.rect(4, 4, 43, 8, cw[4])
    c.px(4, 4, st[1])
    c.px(43, 4, st[1])
    c.hline(5, 42, 8, cw[5])  # front lip of top cap shelf
    c.hline(3, 44, 9, st[3])
    c.px(3, 9, st[0])
    c.px(44, 9, st[0])

    # Top Cap Overstock Goods (sitting in 3/4 view on top shelf y=3..7!)
    # Left overstock: Red & Orange ramen cartons (x=6..14)
    c.rect(6, 4, 9, 7, rd[3])
    c.hline(6, 9, 4, rd[5])
    c.px(7, 6, wh[6])
    c.rect(11, 4, 14, 7, or_[4])
    c.hline(11, 14, 4, yl[5])
    c.px(12, 6, rd[4])
    # Center-left & Center-right small snack packs around sign
    c.rect(16, 5, 19, 7, yl[4])
    c.hline(16, 19, 5, yl[5])
    c.rect(28, 5, 31, 7, pk[4])
    c.hline(28, 31, 5, pk[5])
    # Right overstock: Bottled water 6-pack & green snack carton (x=33..41)
    c.rect(33, 4, 36, 7, gl[5])
    c.hline(33, 36, 4, bl[4])
    c.px(34, 5, wh[6])
    c.px(36, 5, wh[6])
    c.rect(38, 4, 41, 7, tl[4])
    c.hline(38, 41, 4, tl[5])
    c.px(39, 6, wh[6])

    # --- CURVED END-CAP SIDE UPRIGHTS (x=1..3 & x=44..46, y=10..27) ---
    for y in range(10, 28):
        xL = 2 if y < 15 else 1
        xR = 45 if y < 15 else 46
        c.px(xL, y, st[0])
        c.px(xL + 1, y, tl[4] if y in (10, 11, 16, 22) else cw[4])
        if xL == 1:
            c.px(3, y, st[3])
        c.px(xR, y, st[0])
        c.px(xR - 1, y, tl[3] if y in (10, 11, 16, 22) else cw[2])
        if xR == 46:
            c.px(44, y, st[2])

    # Deep Gondola Back Pegboard (x=4..43, y=10..26)
    c.rect(4, 10, 43, 26, ku[1])
    c.vline(17, 10, 26, st[2])
    c.vline(30, 10, 26, st[2])

    # --- SHELF 1 (y=10..15): Cup Noodles (컵라면) & Triangle Chip Bags ---
    cup_Palette = [
        (5, rd[4], rd[5]), (8, rd[3], wh[6]), (11, yl[4], yl[5]),
        (14, or_[4], yl[5]), (18, bl[4], wh[6]), (21, gr[4], yl[5]),
        (24, rd[4], yl[4]), (27, pk[4], wh[6]),
    ]
    for cx, body_c, lid_c in cup_Palette:
        c.hline(cx, cx + 1, 11, lid_c)  # white/foil cup lid
        c.rect(cx, 12, cx + 1, 14, body_c)
        c.px(cx, 13, wh[5])  # label band
    # Right bay (x=31..42): Puffed snack bags
    bags1 = [(31, yl[4], rd[4]), (35, fl[4], yl[5]), (39, pk[4], wh[6])]
    for bx, bc, ac in bags1:
        c.rect(bx, 11, bx + 2, 14, bc)
        c.hline(bx, bx + 2, 11, wh[5])
        c.px(bx + 1, 12, ac)

    # Shelf 1 Rail + Dangling "1+1" Red/White Wobbler Tags! (y=15..16)
    c.hline(3, 44, 15, cw[5])
    c.hline(3, 18, 15, wh[6])
    # Wobbler 1 at x=10..13 ("1+1")
    c.rect(10, 15, 13, 16, rd[4])
    c.px(10, 15, wh[6])
    c.px(12, 15, yl[5])
    c.px(13, 15, wh[6])
    # Wobbler 2 at x=33..36 ("1+1")
    c.rect(33, 15, 36, 16, rd[4])
    c.px(33, 15, wh[6])
    c.px(35, 15, yl[5])
    c.px(36, 15, wh[6])

    # --- SHELF 2 (y=16..21): Colorful Snack Boxes (Pepero, Choco-Pie, Butter Waffle) ---
    boxes2 = [
        (4, 7, rd[4], rd[5], wh[6]),     # Red Pepero
        (8, 11, gr[4], gr[5], wh[6]),    # Almond Green Pepero
        (12, 16, yl[4], yl[5], cd[4]),   # Butter Cookies
        (18, 21, wd[3], cd[5], or_[4]),  # Choco Pie box
        (22, 25, pk[4], pk[5], wh[6]),   # Strawberry Tart
        (26, 29, tl[4], tl[5], wh[6]),   # Mint Wafer
        (31, 34, or_[4], yl[5], rd[3]),  # Cheese Crackers
        (35, 38, bl[4], bl[5], wh[6]),   # Milk Biscuit
        (39, 43, cr[5], wh[6], rd[4]),   # Custard Cake box
    ]
    for x0, x1, bc, top_c, logo_c in boxes2:
        y_top = 17 if (x0 not in (12, 33)) else 17
        c.rect(x0, y_top, x1, 20, bc)
        c.hline(x0, x1, y_top, top_c)
        c.px(x0 + 1, 18, logo_c)
        if x1 - x0 >= 3:
            c.px(x0 + 2, 19, wh[5])

    # Shelf 2 Rail + Dangling "2+1" Yellow/Red Promo Wobbler Tags! (y=21..22)
    c.hline(2, 45, 21, cw[5])
    c.hline(3, 20, 21, wh[6])
    # Wobbler "2+1" at x=19..22 and x=38..41
    for wx in (19, 38):
        c.rect(wx, 21, wx + 3, 22, yl[5])
        c.px(wx, 21, rd[4])
        c.px(wx + 2, 21, rd[4])
        c.px(wx + 1, 22, rd[3])

    # --- SHELF 3 (y=22..27): PET Bottled Drinks & Big Family Chip Bags ---
    # Left & Center bays (x=4..29): 8 Colorful PET Bottles with distinct caps!
    bottles = [
        (4, gr[4], wh[6]),   # Chilsung Cider
        (7, ku[1], rd[4]),   # Cola
        (10, or_[4], or_[5]),# Orange Juice
        (13, bl[4], wh[6]),  # Pocari / Ion drink
        (16, yl[4], gr[4]),  # Corn Silk Tea
        (20, pk[4], pk[5]),  # Peach Tea
        (23, cd[4], cr[5]),  # Milk Tea
        (26, tl[4], wh[6]),  # Sparkling Water
    ]
    for bx, body_c, cap_c in bottles:
        c.px(bx, 22, cap_c)
        c.rect(bx, 23, bx + 1, 26, body_c)
        c.px(bx, 24, wh[6])  # bottle label highlight

    # Right bay (x=31..43): Big Family Snack Bags
    big_bags = [(31, 34, yl[4], or_[4]), (35, 38, rd[4], yl[5]), (39, 43, tl[3], wh[6])]
    for x0, x1, bc, ac in big_bags:
        c.rect(x0, 23, x1, 26, bc)
        c.hline(x0, x1, 23, yl[5] if bc == rd[4] else wh[5])
        c.px(x0 + 1, 24, ac)
        c.px(x0 + 2, 25, wh[6])

    # Lower Gondola Bumper Deck & Recessed Base (y=27..31)
    c.hline(1, 46, 27, cw[5])
    c.px(1, 27, st[0])
    c.px(46, 27, st[0])
    c.hline(1, 46, 28, tl[3])  # signature convenience-store bumper trim
    c.hline(2, 22, 28, tl[4])
    c.px(1, 28, st[0])
    c.px(46, 28, st[0])

    # Dark Kickplate + 4 Gondola Support Feet (y=29..31)
    c.hline(2, 45, 29, ku[1])
    c.px(2, 29, ku[0])
    c.px(45, 29, ku[0])
    c.hline(2, 45, 30, ku[0])
    for fx in (3, 15, 29, 41):
        c.hline(fx, fx + 3, 30, st[1])
        c.hline(fx, fx + 3, 31, ku[0])

    return c.save("mc-ogv2-konbini-gondola.png")


# ---------------------------------------------------------------------------
# 4. mc-ogv2-cafe-espresso-bar.png (48x32, 3x2, floor)
#    Specialty Cafe Espresso Machine, Pour-Over & Cake Vitrine Counter
# ---------------------------------------------------------------------------
def build_cafe_espresso_bar() -> Path:
    c = Canvas(48, 32)
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    ku = R["kuro"]
    gl = R["glass"]
    cr = R["cream"]
    sn = R["stone"]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    rd = R["red"]
    or_ = R["orange"]
    yl = R["yellow"]
    fl = R["foliage"]
    tl = R["teal"]
    pk = R["pink"]

    # =======================================================================
    # ZONE 1 (x=3..19, y=2..16): Chrome 2-Group Italian Espresso Machine + Grinder
    # =======================================================================
    # Stacked White Espresso Cups on Cup-Warmer Top (x=5..12, y=2..4)
    c.hline(5, 6, 2, wh[6])
    c.hline(5, 6, 3, cw[4])
    c.hline(8, 9, 3, wh[6])
    c.hline(11, 12, 2, wh[6])
    c.hline(11, 12, 3, cw[4])
    # Heated cup-warmer rail (y=4)
    c.hline(4, 13, 4, st[5])
    c.px(4, 4, st[2])
    c.px(13, 4, st[2])

    # Gleaming Chrome 2-Group Espresso Machine Body (x=3..14, y=5..16)
    c.rect(3, 5, 14, 16, st[4])
    # Top 3/4 bevel & bright left chrome sheen
    c.hline(4, 13, 5, st[6])
    c.hline(4, 9, 5, wh[6])
    c.px(3, 5, st[1])
    c.px(14, 5, st[1])
    for y in range(6, 16):
        c.px(3, y, st[0])
        c.px(4, y, st[6] if y < 11 else st[5])
        c.px(13, y, st[2])
        c.px(14, y, st[0])
    # Warm brass/copper cafe accent strip & pressure gauge (y=7..8)
    c.hline(5, 12, 7, or_[4])
    c.px(5, 7, yl[5])
    c.px(8, 7, wh[6])  # round pressure gauge face
    c.px(9, 7, rd[4])  # red needle/LED
    c.px(11, 7, tl[4])

    # Recessed Brew Cavity (x=5..12, y=9..14)
    c.rect(5, 9, 12, 14, ku[1])
    # Two Group Heads + Walnut-Handled Portafilters (x=6..7 and x=10..11)
    for gx in (6, 10):
        c.hline(gx, gx + 1, 9, st[5])
        c.hline(gx, gx + 1, 10, ku[0])
        c.px(gx + 1, 11, wd[4])  # walnut portafilter handle jutting forward
        c.px(gx, 12, or_[4])     # golden crema stream!
        c.hline(gx, gx + 1, 13, wh[6])  # tiny white demitasse cup!
        c.hline(gx, gx + 1, 14, cw[4])
    # Diagonal Chrome Steam Wand on left (x=4..5, y=10..13) + milk pitcher
    c.px(5, 10, st[6])
    c.px(5, 11, wh[6])
    c.rect(4, 12, 5, 14, st[5])  # stainless steaming pitcher
    # Stainless Drip Tray (y=15..16)
    c.hline(4, 13, 15, st[5])
    for dx in range(5, 13, 2):
        c.px(dx, 15, ku[2])
    c.hline(3, 14, 16, ku[0])

    # Conical Burr Bean Grinder (x=15..19, y=3..16)
    # Clear Glass Bean Hopper at top (x=16..18, y=3..7) filled with dark roasted beans!
    c.hline(16, 18, 3, ku[1])
    c.rect(16, 4, 18, 7, gl[4])
    c.px(16, 4, gl[6])
    c.rect(16, 5, 18, 7, dw[2])  # roasted coffee beans inside hopper
    c.px(17, 5, wd[4])
    c.px(16, 6, dw[4])
    # Matte Black Grinder Body (x=15..19, y=8..16)
    c.rect(15, 8, 19, 16, ku[1])
    c.px(15, 8, ku[0])
    c.px(19, 8, ku[0])
    c.vline(16, 8, 15, ku[3])  # matte highlight edge
    c.px(17, 10, st[5])        # dosing chute
    c.px(17, 11, or_[4])
    c.hline(16, 18, 14, st[4]) # fork rest
    c.hline(15, 19, 16, ku[0])

    # =======================================================================
    # ZONE 2 (x=20..27, y=8..16): Open Wooden Pour-Over Drip Stand & POS Tablet
    # =======================================================================
    # Lower stepped bridge so silhouette breathes organically!
    # Walnut Pour-Over Stand (x=20..23, y=9..16)
    c.hline(20, 23, 9, wh[6])   # white ceramic V60 dripper rim
    c.hline(21, 22, 10, cw[4])  # V60 cone
    c.hline(20, 23, 11, wd[5])  # wooden dripper ring
    c.vline(20, 11, 16, wd[3])  # wooden stand pillar
    # Glass Coffee Server Carafe below dripper (x=21..23, y=12..15)
    c.rect(21, 12, 23, 15, gl[5])
    c.rect(21, 14, 23, 15, dw[2])  # rich amber-dark brewed coffee
    c.px(22, 14, or_[3])
    c.hline(20, 23, 16, wd[2])

    # Sleek Cafe POS Tablet on Stand (x=24..27, y=10..16)
    c.rect(24, 10, 27, 14, ku[0])
    c.rect(25, 11, 26, 13, tl[4])  # glowing cafe order screen
    c.px(25, 11, wh[6])
    c.vline(25, 14, 16, st[3])
    c.hline(24, 27, 16, ku[1])

    # =======================================================================
    # ZONE 3 (x=28..45, y=4..16): Curved Glass Patisserie & Cake Vitrine
    # =======================================================================
    # Sweeping Curved 3/4 Glass Top & Brass/Dark Frame
    c.hline(30, 44, 4, ku[2])
    c.hline(29, 45, 5, gl[5])
    c.hline(30, 39, 5, wh[6])  # bright top glass reflection
    c.px(29, 5, ku[1])
    c.px(45, 5, ku[1])
    c.hline(28, 45, 6, gl[6])
    c.px(28, 6, ku[1])
    c.px(45, 6, ku[1])

    # Warm Patisserie Interior (x=28..45, y=7..16)
    c.rect(28, 7, 45, 16, cr[5])
    for y in range(7, 16):
        c.px(28, y, ku[1])
        c.px(29, y, gl[6] if y < 12 else gl[5])  # curved front-left glass edge
        c.px(44, y, gl[4])
        c.px(45, y, ku[0])

    # Upper Cake Shelf (y=7..11): Strawberry Shortcakes & Berry Tarts!
    # Cake 1 (x=30..33): Whole Strawberry Shortcake
    c.hline(30, 33, 8, wh[6])
    c.px(31, 8, rd[4])  # bright strawberry on top!
    c.px(33, 8, rd[4])
    c.hline(30, 33, 9, cr[6])
    c.px(31, 9, rd[5])  # strawberry cream layer
    c.hline(30, 33, 10, wh[6])
    # Cake 2 (x=35..38): Sliced Strawberry Shortcakes
    c.px(36, 8, rd[4])
    c.px(38, 8, rd[4])
    c.hline(35, 38, 9, wh[6])
    c.hline(35, 38, 10, pk[4])
    # Cake 3 (x=40..43): Matcha Cream Roll / Lemon Tart
    c.hline(40, 42, 8, fl[5])
    c.px(41, 8, wh[6])
    c.hline(40, 43, 9, fl[4])
    c.hline(40, 43, 10, yl[5])
    # Glass Mid-Shelf (y=11)
    c.hline(29, 44, 11, gl[4])
    c.hline(30, 38, 11, wh[6])

    # Lower Cake Shelf (y=12..15): Rich Cocoa Tiramisu & Chocolate Ganache!
    # Tiramisu trays (x=30..34)
    c.hline(30, 34, 12, dw[3])  # cocoa powder top
    c.hline(30, 34, 13, cr[6])  # mascarpone cream layer
    c.hline(30, 34, 14, dw[2])  # espresso-soaked sponge
    # Basque Cheesecake / Fruit Tart (x=36..39)
    c.hline(36, 39, 12, or_[4])
    c.hline(36, 39, 13, yl[5])
    c.hline(36, 39, 14, cd[4])
    # Berry Chocolate Cake (x=41..43)
    c.px(42, 12, rd[4])
    c.hline(41, 43, 13, dw[2])
    c.hline(41, 43, 14, dw[4])

    # Vitrine Brass/Dark Base Trim (y=15..16)
    c.hline(28, 45, 15, cd[4])
    c.hline(28, 45, 16, ku[1])

    # =======================================================================
    # WARM CREAM MARBLE COUNTERTOP & OAK SLATTED FRONT (y=17..31, x=1..46)
    # =======================================================================
    # Thick overhanging 3/4 stone/cream countertop (x=1..46, y=17..19)
    c.hline(2, 45, 17, wh[6])
    c.px(2, 17, sn[2])
    c.px(45, 17, sn[2])
    c.hline(1, 46, 18, cr[6])
    c.hline(2, 26, 18, wh[6])
    c.px(1, 18, sn[1])
    c.px(46, 18, sn[1])
    c.hline(1, 46, 19, cr[4])
    c.px(1, 19, dw[1])
    c.px(46, 19, dw[1])

    # Under-counter warm LED shadow & glow line (y=20)
    c.hline(2, 45, 20, dw[2])
    for lx in range(3, 45, 2):
        c.px(lx, 20, or_[4] if lx < 30 else or_[3])

    # Warm Vertical Oak/Cedar Slatted Counter Body (x=2..45, y=21..28)
    for y in range(21, 29):
        c.px(2, y, dw[0])
        c.px(45, y, dw[0])
        for x in range(3, 45):
            if x % 2 == 1:
                # Raised oak slat (brighter at top-left under warm LED, richer below)
                if y == 21:
                    col = cd[6] if x < 28 else cd[5]
                elif y < 25:
                    col = cd[5] if x < 26 else cd[4]
                elif y < 28:
                    col = cd[4] if x < 24 else cd[3]
                else:
                    col = wd[3]
                c.px(x, y, col)
            else:
                # Recessed shadow groove between oak slats
                c.px(x, y, wd[2] if y < 25 else dw[2])

    # Dark Matte Espresso Plinth & Recessed Corner Steps (y=29..31, x=3..44)
    c.hline(3, 44, 29, dw[1])
    c.px(3, 29, dw[0])
    c.px(44, 29, dw[0])
    c.hline(3, 44, 30, dw[0])
    for fx in (4, 16, 28, 40):
        c.hline(fx, fx + 3, 31, ku[0])

    return c.save("mc-ogv2-cafe-espresso-bar.png")


# ---------------------------------------------------------------------------
# 5. mc-ogv2-arcade-claw-pair.png (32x48, 2x3, floor)
#    Twin Neon UFO Plush Claw Machines (Pink Left + Mint-Teal Right)
# ---------------------------------------------------------------------------
def build_arcade_claw_pair() -> Path:
    c = Canvas(32, 48)
    pk = R["pink"]
    tl = R["teal"]
    gl = R["glass"]
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    ku = R["kuro"]
    nv = R["navy"]
    yl = R["yellow"]
    or_ = R["orange"]
    rd = R["red"]
    gr = R["green"]
    fl = R["foliage"]
    bl = R["blue"]
    cr = R["cream"]

    def draw_claw_unit(x0: int, ramp: list[tuple[int, int, int, int]], is_left: bool) -> None:
        x1 = x0 + 14  # 15px wide each: x=1..15 (left) and x=16..30 (right)

        # --- 1. Rounded UFO Marquee Dome & 3/4 Top Plane (y=1..9) ---
        c.hline(x0 + 3, x1 - 3, 1, ramp[1])
        c.hline(x0 + 4, x1 - 4, 1, ramp[3])
        c.hline(x0 + 2, x1 - 2, 2, ramp[4])
        c.px(x0 + 2, 2, ramp[0])
        c.px(x1 - 2, 2, ramp[0])
        c.hline(x0 + 3, x0 + 8, 2, ramp[5])  # 3/4 top dome highlight

        c.hline(x0 + 1, x1 - 1, 3, ramp[4])
        c.hline(x0 + 2, x0 + 9, 3, ramp[5])
        c.px(x0 + 1, 3, ramp[0])
        c.px(x1 - 1, 3, ramp[0])
        c.px(x0 + 4, 3, wh[6])  # candy gloss glint

        c.hline(x0 + 1, x1 - 1, 4, ramp[3])
        c.px(x0 + 1, 4, ramp[0])
        c.px(x1 - 1, 4, ramp[0])

        # Illuminated Marquee Sign Face (y=5..8, x0..x1)
        c.rect(x0, 5, x1, 8, ramp[3])
        for y in range(5, 9):
            c.px(x0, y, ramp[0])
            c.px(x1, y, ramp[0])
        # Glowing backlit marquee window (x0+2 .. x1-2, y=5..7)
        c.rect(x0 + 2, 5, x1 - 2, 7, yl[5] if is_left else gl[6])
        c.hline(x0 + 3, x1 - 3, 6, wh[6])
        # Cute pixel UFO / star emblem in marquee
        c.px(x0 + 4, 6, rd[4] if is_left else tl[4])
        c.px(x0 + 6, 6, pk[3] if is_left else bl[4])
        c.px(x0 + 7, 6, yl[4])
        c.px(x0 + 9, 6, rd[4] if is_left else or_[4])
        c.px(x0 + 10, 6, pk[3] if is_left else tl[4])
        c.hline(x0 + 1, x1 - 1, 8, ramp[4])
        c.hline(x0, x1, 9, ramp[1])

        # --- 2. Tall 4-Sided Glass Prize Box (y=10..29) ---
        c.rect(x0 + 1, 10, x1 - 1, 29, nv[1])
        # Subtle back-wall depth grid & neon ceiling wash
        c.hline(x0 + 2, x1 - 2, 10, gl[5])
        for by in range(12, 28, 4):
            c.hline(x0 + 2, x1 - 2, by, nv[2])
        c.vline(x0 + 4, 11, 25, gl[2])
        c.vline(x1 - 4, 11, 25, gl[2])

        # Candy-colored corner pillars + vertical LED strips
        for y in range(10, 30):
            c.px(x0, y, ramp[0])
            c.px(x0 + 1, y, wh[6] if y % 3 != 0 else ramp[5])  # bright neon strip!
            c.px(x1 - 1, y, ramp[4] if y % 3 != 0 else ramp[3])
            c.px(x1, y, ramp[0])

        # Diagonal glass reflection glint on front pane
        c.px(x0 + 2, 13, gl[6])
        c.px(x0 + 3, 14, wh[6])
        c.px(x0 + 2, 15, gl[5])

        # Steel Overhead Gantry & Dangling 3-Prong UFO Claw!
        c.hline(x0 + 2, x1 - 2, 11, st[4])
        cx_claw = x0 + 8 if is_left else x0 + 6
        claw_y = 15 if is_left else 14
        # Motorized trolley carriage on rail
        c.rect(cx_claw - 1, 11, cx_claw + 1, 12, st[6])
        c.px(cx_claw, 11, yl[5] if is_left else pk[4])
        # Cable
        c.vline(cx_claw, 13, claw_y, st[5])
        # 3-Prong Open Silver UFO Claw
        c.hline(cx_claw - 1, cx_claw + 1, claw_y, wh[6])
        c.px(cx_claw - 2, claw_y + 1, st[6])
        c.px(cx_claw, claw_y + 1, st[4])
        c.px(cx_claw + 2, claw_y + 1, st[6])
        c.px(cx_claw - 2, claw_y + 2, wh[6])
        c.px(cx_claw + 2, claw_y + 2, st[5])

        # Prize Drop Box Partition in front-left corner of glass (x0+2..x0+4, y=24..29)
        c.rect(x0 + 2, 24, x0 + 4, 29, ku[1])
        c.hline(x0 + 2, x0 + 4, 24, ramp[4])
        c.vline(x0 + 4, 24, 29, st[4])

        # --- Cute Pastel Plushies Piled Inside Glass Box! (y=19..29) ---
        if is_left:
            # Back row plushies: lime frog (x0+3..5) & sky blue plush (x0+9..12)
            c.rect(x0 + 3, 20, x0 + 5, 23, fl[5])
            c.px(x0 + 3, 19, fl[6])
            c.px(x0 + 5, 19, fl[6])
            c.px(x0 + 4, 21, ku[0])
            c.rect(x0 + 9, 20, x0 + 12, 23, gl[5])
            c.hline(x0 + 10, x0 + 11, 19, gl[6])
            c.px(x0 + 10, 21, ku[0])
            c.px(x0 + 12, 21, ku[0])
            # Front row plushies: sunny yellow chick/bear (x0+5..8) & snow-white bunny (x0+9..12)
            c.rect(x0 + 5, 24, x0 + 8, 28, yl[4])
            c.hline(x0 + 5, x0 + 8, 24, yl[5])
            c.px(x0 + 5, 23, yl[5])  # ear
            c.px(x0 + 8, 23, yl[5])  # ear
            c.px(x0 + 6, 26, ku[0])  # eye
            c.px(x0 + 8, 26, ku[0])  # eye
            c.px(x0 + 7, 26, or_[4]) # beak/nose
            # White/pink bunny plush on right
            c.rect(x0 + 9, 25, x0 + 12, 28, wh[6])
            c.px(x0 + 10, 23, pk[4]) # bunny ear
            c.px(x0 + 12, 23, pk[4]) # bunny ear
            c.px(x0 + 10, 24, wh[6])
            c.px(x0 + 12, 24, wh[6])
            c.px(x0 + 10, 26, ku[0])
            c.px(x0 + 12, 26, ku[0])
            c.px(x0 + 11, 27, pk[4])
        else:
            # Back row plushies: golden orange bear (x0+3..6) & cream pup (x0+9..12)
            c.rect(x0 + 3, 20, x0 + 6, 23, or_[4])
            c.px(x0 + 3, 19, or_[5])
            c.px(x0 + 6, 19, or_[5])
            c.px(x0 + 4, 21, ku[0])
            c.rect(x0 + 9, 20, x0 + 12, 23, cr[5])
            c.hline(x0 + 9, x0 + 12, 20, cr[6])
            c.px(x0 + 10, 22, ku[0])
            # Front row plushies: strawberry pink round plush (x0+5..8) & mint/foliage dino (x0+9..12)
            c.rect(x0 + 5, 24, x0 + 8, 28, pk[4])
            c.hline(x0 + 5, x0 + 8, 24, pk[5])
            c.px(x0 + 5, 23, pk[5])
            c.px(x0 + 8, 23, pk[5])
            c.px(x0 + 6, 26, ku[0])
            c.px(x0 + 8, 26, ku[0])
            c.px(x0 + 7, 27, wh[6])
            # Mint-green plush on right
            c.rect(x0 + 9, 25, x0 + 12, 28, fl[5])
            c.hline(x0 + 9, x0 + 12, 25, fl[6])
            c.px(x0 + 10, 24, yl[5])
            c.px(x0 + 10, 26, ku[0])
            c.px(x0 + 12, 26, ku[0])

        c.hline(x0 + 1, x1 - 1, 29, ramp[3])

        # --- 3. Sloped 3/4 Control Deck with Joystick & Glowing Buttons (y=30..34) ---
        c.rect(x0, 30, x1, 33, cw[5])
        for y in range(30, 34):
            c.px(x0, y, ramp[0])
            c.px(x1, y, ramp[0])
        c.hline(x0 + 1, x1 - 1, 30, wh[6])
        c.hline(x0 + 1, x1 - 1, 33, ramp[4])
        c.hline(x0, x1, 34, ramp[1])

        # Ball-top Joystick (left of deck) + Glowing Catch Buttons (right of deck)
        c.px(x0 + 4, 30, rd[4] if is_left else yl[5])  # joystick ball
        c.px(x0 + 4, 31, st[3])                        # joystick shaft
        c.px(x0 + 4, 32, ku[1])                        # dust washer
        c.px(x0 + 8, 31, yl[5])                        # glowing button 1
        c.px(x0 + 9, 31, or_[4])
        c.px(x0 + 11, 31, pk[4] if is_left else gr[5]) # glowing button 2

        # --- 4. Lower Cabinet Front, Coin Slot & Prize Pickup Chute (y=35..44) ---
        c.rect(x0, 35, x1, 44, ramp[3])
        for y in range(35, 45):
            c.px(x0, y, ramp[0])
            c.px(x0 + 1, y, ramp[4])
            c.px(x1 - 1, y, ramp[2])
            c.px(x1, y, ramp[0])
        # Decorative white/pastel center stripe
        c.rect(x0 + 2, 36, x1 - 2, 43, cw[5] if is_left else cw[4])
        c.hline(x0 + 2, x1 - 2, 36, ramp[4])

        # Recessed Dark Prize Chute Flap (x0+3..x0+7, y=38..43)
        c.rect(x0 + 3, 38, x0 + 7, 43, ku[0])
        c.rect(x0 + 4, 39, x0 + 6, 42, ku[2])
        c.hline(x0 + 4, x0 + 6, 39, st[4])  # stainless flap hinge

        # Coin Mech & Credit LED on right side of cabinet (x0+9..x0+11, y=37..42)
        c.rect(x0 + 9, 37, x0 + 11, 42, ku[1])
        c.px(x0 + 10, 38, rd[4])  # glowing coin return / credit LED
        c.px(x0 + 10, 40, bl[4] if is_left else yl[5])
        c.px(x0 + 10, 41, st[5])

        c.hline(x0, x1, 44, ramp[1])

        # --- 5. Recessed Base & Caster Feet (y=45..47) ---
        c.hline(x0 + 1, x1 - 1, 45, ku[1])
        c.px(x0 + 1, 45, ku[0])
        c.px(x1 - 1, 45, ku[0])
        c.hline(x0 + 1, x1 - 1, 46, ku[0])
        # Two distinct caster feet per machine
        c.hline(x0 + 1, x0 + 3, 47, ku[0])
        c.px(x0 + 2, 46, st[2])
        c.hline(x1 - 3, x1 - 1, 47, ku[0])
        c.px(x1 - 2, 46, st[2])

    draw_claw_unit(1, pk, True)
    draw_claw_unit(16, tl, False)

    return c.save("mc-ogv2-arcade-claw-pair.png")


# ---------------------------------------------------------------------------
# 6. mc-ogv2-vending-duo.png (32x48, 2x3, wall)
#    Twin Illuminated Beverage (Blue/White) & Snack/Coffee (Kuro/Orange) Vending
# ---------------------------------------------------------------------------
def build_vending_duo() -> Path:
    c = Canvas(32, 48)
    bl = R["blue"]
    nv = R["navy"]
    cw = R["coolwhite"]
    wh = R["white"]
    gl = R["glass"]
    st = R["steel"]
    ku = R["kuro"]
    or_ = R["orange"]
    yl = R["yellow"]
    rd = R["red"]
    gr = R["green"]
    pk = R["pink"]
    cd = R["cedar"]
    wd = R["wood"]
    cr = R["cream"]
    dw = R["darkwood"]

    # =======================================================================
    # LEFT MACHINE (x=1..15, y=1..47): Blue & Coolwhite Beverage Vending Machine
    # =======================================================================
    # 3/4 Tapered Top Roof Plane (y=1..6, x=2..14 widening to x=1..15)
    c.hline(2, 14, 1, nv[0])
    c.hline(2, 14, 2, bl[3])
    c.px(2, 2, nv[0])
    c.px(14, 2, nv[0])
    c.hline(3, 10, 2, cw[4])  # top-left roof highlight
    c.rect(1, 3, 15, 5, cw[3])
    for y in range(3, 6):
        c.px(1, y, nv[0])
        c.px(15, y, nv[0])
    c.hline(2, 13, 3, cw[4])
    c.hline(2, 14, 5, bl[4])
    # Top rounded front header bar (y=6..7)
    c.hline(1, 15, 6, cw[5])
    c.px(1, 6, nv[0])
    c.px(15, 6, nv[0])
    c.hline(1, 15, 7, bl[4])
    c.hline(2, 8, 7, bl[5])
    c.px(1, 7, nv[0])
    c.px(15, 7, nv[0])

    # Main Left Body Shell (x=1..15, y=8..44)
    c.rect(1, 8, 15, 44, cw[4])
    for y in range(8, 45):
        c.px(1, y, nv[0])
        c.px(2, y, cw[5] if y < 27 else bl[4])
        c.px(14, y, bl[2])
        c.px(15, y, nv[0])

    # Illuminated Drink Sample Window (x=3..13, y=8..25)
    c.rect(3, 8, 13, 25, cw[5])
    c.hline(3, 13, 8, gl[6])  # bright top LED tube
    c.hline(4, 10, 8, wh[6])

    # 3 Tiers of Miniature Drink Cans & Bottles + Hot/Cold Button Strips!
    # Row 1 (y=9..13): Cola, Pocari, Cider, Orange, Lemon
    row1 = [(3, rd[4]), (5, bl[4]), (7, gr[4]), (9, or_[4]), (11, yl[4]), (13, gl[5])]
    for dx, dc in row1:
        c.px(dx, 9, wh[6])
        c.vline(dx, 10, 12, dc)
    c.hline(3, 13, 13, ku[1])  # selection button strip 1
    for bx in range(4, 13, 2):
        c.px(bx, 13, bl[4])    # cold blue LED buttons

    # Row 2 (y=15..19): Sports drinks, Tea, Peach, Grape
    c.hline(3, 13, 14, wh[6])
    row2 = [(3, bl[5]), (5, wh[6]), (7, pk[4]), (9, gr[5]), (11, cd[4]), (13, yl[5])]
    for dx, dc in row2:
        c.px(dx, 15, cw[4])
        c.vline(dx, 16, 18, dc)
    c.hline(3, 13, 19, ku[1])  # selection button strip 2
    for bx in range(4, 13, 2):
        c.px(bx, 19, bl[4] if bx < 10 else rd[4])

    # Row 3 (y=21..25): Hot Canned Coffees & Milk Tea (red warm buttons!)
    c.hline(3, 13, 20, wh[6])
    row3 = [(3, cd[4]), (5, dw[3]), (7, rd[3]), (9, cr[5]), (11, or_[4]), (13, yl[4])]
    for dx, dc in row3:
        c.vline(dx, 21, 23, dc)
        c.px(dx, 22, wh[5])
    c.hline(3, 13, 24, ku[1])  # hot red selection button strip 3
    for bx in range(4, 13, 2):
        c.px(bx, 24, rd[4])
    c.hline(3, 13, 25, st[3])

    # Mid Service Band: Digital Display, Bill/Coin Slot & Yellow IC Card Tap Pad (y=26..33)
    c.rect(2, 26, 14, 33, bl[2])
    c.hline(2, 14, 26, bl[4])
    # Digital green LED readout + coin slot (x=3..7, y=28..32)
    c.rect(3, 28, 7, 32, ku[0])
    c.px(4, 28, gr[5])
    c.px(5, 28, gr[4])
    c.px(4, 30, st[5])  # bill slot
    c.px(5, 30, st[5])
    c.px(6, 31, rd[4])  # coin return lever
    # Glowing IC / T-money Card Tap Pad (x=9..13, y=28..31)
    c.rect(9, 28, 13, 31, yl[5])
    c.rect(10, 29, 12, 30, gl[5])
    c.px(11, 29, wh[6])

    # Lower Blue Wave Panel & Recessed Delivery Flap (y=34..44)
    c.rect(2, 34, 14, 44, bl[3])
    # Refreshing diagonal cyan/white graphic wave across y=34..37
    c.hline(2, 8, 34, cw[5])
    c.hline(9, 14, 34, gl[5])
    c.hline(2, 6, 35, gl[5])
    c.hline(7, 12, 35, bl[4])
    c.hline(2, 4, 36, bl[5])
    # Dark Push-Flap Drink Pickup Chute (x=3..13, y=38..42)
    c.rect(3, 38, 13, 42, ku[0])
    c.hline(4, 12, 38, st[4])
    c.rect(4, 39, 12, 41, ku[2])
    c.hline(5, 11, 40, nv[2])
    c.hline(1, 15, 44, bl[1])
    c.px(1, 44, nv[0])
    c.px(15, 44, nv[0])

    # =======================================================================
    # RIGHT MACHINE (x=16..30, y=1..47): Kuro & Warm Orange Spiral Snack & Coffee
    # =======================================================================
    # 3/4 Tapered Matte Kuro Top Roof Plane (y=1..6, x=17..29 widening to x=16..30)
    c.hline(17, 29, 1, ku[0])
    c.hline(17, 29, 2, ku[3])
    c.px(17, 2, ku[0])
    c.px(29, 2, ku[0])
    c.hline(18, 25, 2, ku[5])  # top-left matte steel sheen
    c.rect(16, 3, 30, 5, ku[3])
    for y in range(3, 6):
        c.px(16, y, ku[0])
        c.px(30, y, ku[0])
    c.hline(17, 27, 3, ku[4])
    c.hline(17, 29, 5, ku[2])

    # Warm Specialty Orange Header Accent Strip (y=6..8)
    c.hline(16, 30, 6, or_[4])
    c.hline(17, 24, 6, or_[5])
    c.px(16, 6, ku[0])
    c.px(30, 6, ku[0])
    c.hline(16, 30, 7, or_[3])
    c.px(16, 7, ku[0])
    c.px(30, 7, ku[0])
    # Tiny glowing coffee & snack pixel badge in header
    c.px(19, 7, wh[6])
    c.px(20, 7, yl[5])
    c.px(22, 7, wh[6])
    c.hline(16, 30, 8, ku[2])
    c.px(16, 8, ku[0])
    c.px(30, 8, ku[0])

    # Main Kuro Body Shell (x=16..30, y=9..44)
    c.rect(16, 9, 30, 44, ku[2])
    for y in range(9, 45):
        c.px(16, y, ku[0])
        c.px(17, y, ku[4] if y > 30 else ku[3])
        c.px(29, y, ku[1])
        c.px(30, y, ku[0])

    # Warm-Lit Glass Spiral-Coil Snack Showcase (x=17..25, y=9..30)
    c.rect(17, 9, 25, 30, dw[2])
    c.hline(17, 25, 9, yl[5])  # warm amber top LED strip!
    c.px(17, 10, gl[6])        # glass corner specular
    c.px(18, 11, wh[6])
    c.px(17, 12, gl[5])

    # 4 Spiral-Coil Snack Shelves inside warm lit window!
    # Shelf A (y=10..13): Potato chip bags + silver spiral rings
    for sx, col in [(18, yl[5]), (20, rd[4]), (22, gr[4]), (24, or_[4])]:
        c.rect(sx, 10, sx + 1, 12, col)
        c.px(sx, 13, st[6])  # silver spiral coil loop!
        c.px(sx + 1, 13, ku[1])
    c.hline(17, 25, 14, st[4])

    # Shelf B (y=15..18): Chocolate bars, cookies & pink wafers + spiral coils
    for sx, col in [(18, pk[4]), (20, wd[4]), (22, cw[5]), (24, yl[4])]:
        c.rect(sx, 15, sx + 1, 17, col)
        c.px(sx, 18, st[6])
        c.px(sx + 1, 18, ku[1])
    c.hline(17, 25, 19, st[4])

    # Shelf C (y=20..23): Cup snacks & savory crackers + spiral coils
    for sx, col in [(18, or_[5]), (20, bl[4]), (22, rd[4]), (24, cr[5])]:
        c.rect(sx, 20, sx + 1, 22, col)
        c.px(sx, 23, st[6])
        c.px(sx + 1, 23, ku[1])
    c.hline(17, 25, 24, st[4])

    # Shelf D (y=25..29): Specialty Coffee Beans / Bottled Cold Brews + spiral coils
    for sx, col in [(18, cd[5]), (20, yl[5]), (22, dw[4]), (24, wh[6])]:
        c.rect(sx, 25, sx + 1, 28, col)
        c.px(sx, 29, st[6])
    c.hline(17, 25, 30, st[3])

    # Right-Side Keypad, Orange IC Reader & Illuminated Coffee Cup Niche (x=26..29, y=9..33)
    c.rect(26, 9, 29, 33, ku[1])
    # Glowing hot coffee cup display panel (x=27..28, y=10..13)
    c.rect(27, 10, 28, 13, or_[4])
    c.hline(27, 28, 11, wh[6])
    c.hline(27, 28, 12, cr[5])
    # Numeric selection keypad dots (y=15..19)
    for ky in (15, 17, 19):
        c.px(27, ky, cw[5])
        c.px(28, ky, cw[4])
    # Warm Orange Contactless Card Reader (y=21..24)
    c.rect(27, 21, 28, 24, or_[5])
    c.px(27, 22, yl[5])
    # Freshly dispensed coffee cup niche (y=26..30)
    c.rect(27, 26, 28, 30, ku[0])
    c.hline(27, 28, 28, wh[6])  # tiny white paper coffee cup inside!
    c.hline(27, 28, 29, cd[4])  # kraft sleeve

    # Lower Kuro Front Accent & Wide Snack Pickup Swing Door (y=34..44)
    c.hline(17, 29, 34, or_[4])  # sleek orange waist stripe
    c.rect(18, 36, 28, 42, ku[0])
    c.hline(19, 27, 37, st[5])   # brushed steel push bar
    c.rect(19, 38, 27, 41, ku[1])
    c.hline(16, 30, 44, ku[1])
    c.px(16, 44, ku[0])
    c.px(30, 44, ku[0])

    # =======================================================================
    # PAIRED RECESSED PLINTHS & LEVELING FEET (y=45..47)
    # =======================================================================
    # Left plinth (x=2..14)
    c.hline(2, 14, 45, nv[1])
    c.px(2, 45, nv[0])
    c.px(14, 45, nv[0])
    c.hline(2, 14, 46, nv[0])
    c.hline(2, 4, 47, nv[0])
    c.hline(12, 14, 47, nv[0])

    # Right plinth (x=17..29)
    c.hline(17, 29, 45, ku[1])
    c.px(17, 45, ku[0])
    c.px(29, 45, ku[0])
    c.hline(17, 29, 46, ku[0])
    c.hline(17, 19, 47, ku[0])
    c.hline(27, 29, 47, ku[0])

    return c.save("mc-ogv2-vending-duo.png")


def main() -> int:
    paths = [
        build_konbini_open_chill(),
        build_konbini_hot_oden(),
        build_konbini_gondola(),
        build_cafe_espresso_bar(),
        build_arcade_claw_pair(),
        build_vending_duo(),
    ]

    sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))
    from objectgen_v2.palette import load_palette, verify_sprite

    allowed = load_palette(PALETTE_PATH)
    print(f"{'Sprite':<34} {'Size':<7} {'Opaque':<7} {'Colors':<7} {'PV':<4} {'AV':<4} {'PB':<4} {'Status'}")
    print("-" * 82)
    ok_count = 0
    for p in paths:
        rep = verify_sprite(p, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL({','.join(rep.errors)})"
        if rep.ok:
            ok_count += 1
        print(
            f"{p.name:<34} {f'{rep.width}x{rep.height}':<7} "
            f"{rep.opaque_pixels:<7} {rep.unique_colors:<7} "
            f"{rep.palette_violations:<4} {rep.alpha_violations:<4} "
            f"{rep.pure_black_pixels:<4} {status}"
        )
    print("-" * 82)
    print(f"Summary: {ok_count}/{len(paths)} PASS")
    return 0 if ok_count == len(paths) else 1


if __name__ == "__main__":
    raise SystemExit(main())
