#!/usr/bin/env python3
"""OGv2 Phase-5 P5-05: Sengoku/Edo Street Life, Sekisho, Palanquin, Yatai & Matsuri Props (Pure 1-Pass).

Generates 6 1x pixel-art sprites locked to harness/object-gen-v2/palettes/fable-city.json:
  1. se-ogv2-kago-palanquin.png     (48x32) - Edo Carrying Palanquin on Wooden Trestles
  2. se-ogv2-yatai-sushi-soba.png   (48x48) - Edo Night-Street Sushi & Dashi Soba Stall
  3. se-ogv2-kosatsu-noticeboard.png(48x48) - Shogunate Kosatsuba Proclamation Shelter
  4. se-ogv2-sekisho-barrier.png    (64x32) - Highway Checkpoint Palisade & Mitsudogu Rack
  5. se-ogv2-fire-water-tubs.png    (32x32) - Edo Fire-Brigade Rain Tub, Bucket Pyramid & Matoi
  6. se-ogv2-matsuri-yagura-drum.png(64x64) - Festival Yagura Scaffold Tower, Kohaku-maku & Odaiko
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "historical-ogv2-phase5" / "pieces"


def load_ramps(path: Path) -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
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

    def dot(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x0, y, x1, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x, y0, x, y1, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.dot(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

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
                    self.dot(x, y, col)


# ==============================================================================
# 1. se-ogv2-kago-palanquin.png (48x32, 3x2 tiles)
#    Edo carrying palanquin (駕籠) resting on wooden trestles — stout overhead
#    carrying beam (担ぎ棒), woven bamboo & black-lacquered cabin, half-rolled
#    sudare blind revealing plush red zabuton cushion inside.
# ==============================================================================
def gen_kago_palanquin() -> Canvas:
    cv = Canvas(48, 32)

    # --- Ground Contact Shadows (y=26..30) ---
    cv.hline(4, 12, 29, c("pavement", 0))
    cv.hline(5, 13, 30, c("pavement", 1))
    cv.hline(36, 44, 29, c("pavement", 0))
    cv.hline(37, 45, 30, c("pavement", 1))
    cv.hline(12, 36, 28, c("pavement", 0))
    cv.hline(13, 37, 29, c("pavement", 0))
    cv.hline(15, 35, 30, c("pavement", 1))

    # --- Helper for Left & Right Wooden Resting Trestles (駕籠台) ---
    def draw_trestle(xc: int) -> None:
        # Back legs (3/4 offset up-left)
        cv.line(xc - 2, 10, xc - 4, 27, c("cha", 1))
        cv.line(xc + 2, 10, xc + 4, 27, c("cha", 1))
        # Trestle top saddle crossbar (3/4 top plane)
        cv.rect(xc - 3, 9, xc + 3, 11, c("cedar", 4))
        cv.hline(xc - 3, xc + 2, 9, c("cedar", 5))
        cv.dot(xc - 3, 9, c("cha", 1))
        cv.dot(xc + 3, 9, c("cha", 1))
        # U-notch cradle for carrying pole
        cv.rect(xc - 1, 8, xc + 1, 9, c("cha", 2))
        # Front A-frame legs
        cv.line(xc - 2, 11, xc - 4, 29, c("cha", 4))
        cv.line(xc - 1, 11, xc - 3, 29, c("cha", 3))
        cv.line(xc + 1, 11, xc + 3, 29, c("cha", 3))
        cv.line(xc + 2, 11, xc + 4, 29, c("cha", 2))
        # Leg outer contours
        cv.dot(xc - 4, 29, c("cha", 0))
        cv.dot(xc + 4, 29, c("cha", 0))
        # Horizontal lower stretcher bar
        cv.hline(xc - 3, xc + 3, 21, c("cedar", 4))
        cv.hline(xc - 3, xc + 3, 22, c("cha", 1))

    draw_trestle(7)
    draw_trestle(40)

    # --- Central Palanquin Cabin (駕籠本体, x=12..35, y=8..27) ---
    # 1) 3/4 Arched Roof / Top Plane (y=8..14)
    cv.rect(13, 9, 34, 14, c("kuro", 1))
    cv.hline(14, 33, 8, c("kuro", 0))
    cv.hline(14, 33, 9, c("kuro", 4))
    # Woven bamboo ajiro (網代) roof panels on left & right of central beam
    for y in range(10, 14):
        for x in range(14, 34):
            shade = 4 if (x + y) % 2 == 0 else 2
            if x > 26:
                shade = max(1, shade - 1)
            cv.dot(x, y, c("straw", shade))
    # Black lacquer roof border ribs & brass corner studs
    cv.vline(13, 9, 14, c("kuro", 0))
    cv.vline(34, 9, 14, c("kuro", 0))
    cv.hline(13, 34, 14, c("kuro", 2))
    cv.hline(13, 25, 14, c("kuro", 4))
    for bx in (14, 20, 27, 33):
        cv.dot(bx, 14, c("yellow", 4))

    # 2) Cabin Interior Back & Plush Red Zabuton Cushion (y=15..24)
    cv.rect(14, 15, 33, 24, c("darkwood", 0))
    # Back inner bamboo wall texture in shadow
    for y in range(19, 22):
        for x in range(18, 30):
            if (x + y) % 2 == 0:
                cv.dot(x, y, c("darkwood", 2))
    # Plush crimson Edo zabuton cushion (赤い座布団) & velvet armrest inside
    cv.rect(18, 21, 29, 24, c("red", 2))
    cv.hline(19, 27, 21, c("red", 4))
    cv.hline(19, 28, 22, c("red", 3))
    cv.hline(18, 29, 24, c("red", 1))
    cv.dot(20, 22, c("yellow", 4))  # central tuft stitch
    cv.dot(26, 22, c("yellow", 4))
    # Small lacquered elbow rest (脇息) inside right
    cv.rect(27, 19, 30, 20, c("aka", 4))
    cv.dot(28, 21, c("kuro", 1))

    # 3) Left & Right Side Woven Bamboo Waist Panels & Lacquer Frame (x=12..17, x=30..35)
    # Left 3/4 side wall
    cv.rect(12, 14, 16, 25, c("kuro", 1))
    cv.vline(12, 14, 25, c("kuro", 0))
    cv.vline(16, 15, 25, c("kuro", 2))
    for y in range(16, 24):
        for x in range(13, 16):
            cv.dot(x, y, c("cedar", 4 if (x + y) % 2 == 0 else 2))
    cv.hline(13, 15, 19, c("kuro", 3))  # mid lacquer rail

    # Right side frame & narrow post
    cv.rect(31, 14, 35, 25, c("kuro", 1))
    cv.vline(31, 15, 25, c("kuro", 2))
    cv.vline(35, 14, 25, c("kuro", 0))
    for y in range(16, 24):
        for x in range(32, 35):
            cv.dot(x, y, c("cedar", 3 if (x + y) % 2 == 0 else 1))
    cv.hline(32, 34, 19, c("kuro", 2))

    # 4) Half-Rolled Sudare Bamboo Blind (半巻き簾, x=17..30, y=15..19)
    for y in range(15, 19):
        reed_col = c("straw", 5 if y % 2 == 0 else 3)
        cv.hline(17, 30, y, reed_col)
    # Crimson silk vertical sudare woven bands (編み糸)
    cv.vline(19, 15, 18, c("aka", 2))
    cv.vline(28, 15, 18, c("aka", 2))
    # Rolled bamboo cylinder bundle at y=19 with hanging red tassels
    cv.hline(17, 30, 19, c("straw", 4))
    cv.hline(17, 25, 19, c("straw", 5))
    cv.hline(17, 30, 20, c("cha", 1))
    cv.dot(19, 20, c("red", 4))
    cv.dot(19, 21, c("red", 3))
    cv.dot(28, 20, c("red", 4))
    cv.dot(28, 21, c("red", 3))

    # 5) Cabin Base Lacquer Sill & Bottom Runner Skids (y=25..27)
    cv.rect(12, 25, 35, 26, c("kuro", 2))
    cv.hline(13, 28, 25, c("kuro", 4))
    cv.hline(12, 35, 27, c("kuro", 0))
    for bx in (13, 17, 23, 30, 34):
        cv.dot(bx, 25, c("yellow", 3))

    # --- Long Stout Overhead Carrying Beam (担ぎ棒, x=1..46, y=5..8) ---
    # 3/4 squared cedar pole top plane (y=5..6) & front vertical face (y=7)
    cv.hline(1, 46, 5, c("cha", 1))
    cv.hline(1, 46, 6, c("cedar", 6))
    cv.hline(30, 46, 6, c("cedar", 5))
    cv.hline(1, 46, 7, c("cedar", 4))
    cv.hline(28, 46, 7, c("cedar", 3))
    cv.hline(1, 46, 8, c("cha", 0))
    # End brass/iron pole caps (棒先金具)
    cv.rect(1, 5, 2, 8, c("kuro", 2))
    cv.dot(1, 6, c("steel", 5))
    cv.rect(45, 5, 46, 8, c("kuro", 1))
    cv.dot(45, 6, c("steel", 4))
    # Heavy black iron & hemp rope suspension brackets (蛭巻・吊り金具) clamping beam to cabin roof
    for hx in (15, 32):
        cv.rect(hx - 1, 5, hx + 1, 10, c("kuro", 1))
        cv.vline(hx, 5, 9, c("straw", 4))
        cv.dot(hx - 1, 6, c("yellow", 4))
        cv.dot(hx + 1, 6, c("kuro", 0))

    return cv


# ==============================================================================
# 2. se-ogv2-yatai-sushi-soba.png (48x48, 3x3 tiles)
#    Portable Edo night-street wooden food stall (江戸屋台) — pitched wood-shingle
#    3/4 roof, glowing paper lantern, split indigo/red noren, nigiri sushi &
#    steaming dashi counter, two wooden stools.
# ==============================================================================
def gen_yatai_sushi_soba() -> Canvas:
    cv = Canvas(48, 48)

    # --- Ground Contact Shadows (y=41..46) ---
    cv.rect(6, 41, 39, 44, c("pavement", 0))
    cv.hline(8, 40, 45, c("pavement", 1))
    cv.rect(10, 44, 18, 46, c("pavement", 0))
    cv.rect(25, 44, 33, 46, c("pavement", 0))

    # --- Main Stall Lower Body & Slatted Cedar Skirt (腰壁, x=6..37, y=31..42) ---
    # Corner posts & carrying skids
    cv.rect(6, 15, 8, 42, c("cha", 2))
    cv.vline(6, 15, 42, c("cha", 0))
    cv.vline(7, 15, 41, c("cedar", 4))
    cv.rect(35, 15, 37, 42, c("cha", 1))
    cv.vline(37, 15, 42, c("cha", 0))
    cv.vline(36, 15, 41, c("cha", 3))

    # Protruding horizontal carrying pole handles (屋台担ぎ棒, left & right at y=36..38)
    cv.rect(2, 36, 6, 38, c("cedar", 4))
    cv.hline(2, 5, 36, c("cedar", 6))
    cv.hline(2, 5, 38, c("cha", 0))
    cv.dot(2, 37, c("cha", 1))
    cv.rect(38, 36, 42, 38, c("cedar", 3))
    cv.hline(38, 42, 36, c("cedar", 5))
    cv.hline(38, 42, 38, c("cha", 0))
    cv.dot(42, 37, c("cha", 0))

    # Slatted wooden front panel under counter (y=32..41)
    cv.rect(8, 32, 35, 41, c("cha", 1))
    for x in range(9, 35, 2):
        shade = 4 if x < 24 else 3
        cv.vline(x, 33, 40, c("cedar", shade))
    cv.hline(8, 35, 36, c("cha", 2))  # middle lattice rail
    cv.hline(8, 35, 41, c("cha", 0))  # bottom sill

    # --- Stall Interior, Steaming Dashi Pot & Neta Prep Area (x=8..35, y=22..29) ---
    cv.rect(8, 21, 35, 29, c("darkwood", 0))
    # Back wooden shelf with stacked cedar sushi boxes (ネタ箱) & ceramic bottles (徳利)
    cv.rect(21, 23, 33, 27, c("cedar", 3))
    cv.hline(21, 33, 23, c("cedar", 5))
    cv.hline(21, 33, 25, c("cha", 1))
    cv.rect(31, 22, 33, 25, c("white", 4))  # sake tokkuri flask
    cv.dot(32, 21, c("blue", 3))

    # Left side: glowing shichirin brazier + dark iron dashi/soba broth cauldron (出汁鍋)
    cv.rect(10, 26, 16, 28, c("stone", 2))
    cv.hline(12, 14, 27, c("orange", 4))  # glowing charcoal slit
    cv.ellipse_fill(13.0, 25.0, 3.5, 1.8, c("kuro", 2))
    cv.hline(11, 15, 24, c("amber" if "amber" in R else "cedar", 4))  # wooden pot lid / broth rim
    cv.hline(11, 14, 24, c("orange", 3))
    # Wispy white rising steam pixels!
    for sx, sy, sc in [(11, 22, 5), (12, 23, 6), (14, 22, 5), (13, 21, 4), (15, 23, 4)]:
        cv.dot(sx, sy, c("white", sc))

    # --- Wide 3/4 Hinoki Serving Counter (檜カウンター, x=5..38, y=28..32) ---
    cv.rect(5, 28, 38, 30, c("cream", 5))
    cv.hline(6, 30, 28, c("cream", 6))
    cv.hline(5, 38, 31, c("cedar", 4))
    cv.hline(5, 38, 32, c("cha", 0))
    cv.vline(5, 28, 31, c("cha", 1))
    cv.vline(38, 28, 31, c("cha", 0))

    # Nigiri Sushi Platter (寿司下駄) & Teacups on Counter!
    # Black/vermilion geta board (x=19..30, y=28..30)
    cv.rect(19, 28, 30, 30, c("kuro", 1))
    cv.hline(20, 29, 28, c("kuro", 2))
    # 4 Nigiri sushi pieces: Maguro (red), Chu-toro (pink/aka), Ebi (orange), Tamago (yellow) over white shari!
    sushi_specs = [
        (20, c("red", 4)),
        (23, c("aka", 5)),
        (26, c("orange", 4)),
        (28, c("yellow", 4)),
    ]
    for sx, top_col in sushi_specs:
        cv.hline(sx, sx + 1, 29, c("white", 6))
        cv.hline(sx, sx + 1, 28, top_col)
    # Green bamboo leaf (バラン) accent & soy sauce dish + 2 yunomi teacups
    cv.dot(18, 29, c("foliage", 5))
    cv.rect(15, 29, 16, 30, c("teal", 4))
    cv.dot(15, 28, c("white", 5))
    cv.rect(33, 29, 34, 30, c("teal", 3))
    cv.dot(33, 28, c("white", 5))

    # --- Split Indigo & Vermilion Noren (暖簾, x=8..35, y=15..22) ---
    cv.hline(8, 35, 15, c("cedar", 5))  # noren rod
    panels = [
        (8, 13, "navy"),
        (15, 20, "red"),
        (22, 27, "navy"),
        (29, 34, "red"),
    ]
    for x0, x1, ramp_name in panels:
        cv.rect(x0, 16, x1, 22, c(ramp_name, 2))
        cv.vline(x0, 16, 21, c(ramp_name, 3))
        cv.hline(x0, x1, 16, c(ramp_name, 4))
        cv.hline(x0, x1, 22, c(ramp_name, 0))
        # Crisp white traditional Edo janome crest / vertical brush ticks (zero English!)
        mx = (x0 + x1) // 2
        cv.dot(mx, 18, c("white", 6))
        cv.dot(mx + 1, 18, c("white", 5))
        cv.dot(mx, 19, c("white", 5))
        cv.dot(mx + 1, 20, c("white", 6))

    # --- Pitched Wood-Shingle 3/4 Roof (木羽葺き屋根, x=3..41, y=2..15) ---
    # Ridge beam (棟木, y=2..4)
    cv.hline(6, 38, 2, c("cha", 1))
    cv.hline(5, 39, 3, c("cedar", 6))
    cv.hline(5, 39, 4, c("cedar", 4))
    # Sloping wood-shingle courses (y=5..13) widening slightly to eaves
    for y in range(5, 14):
        spread = (y - 4) // 3
        xa = 5 - spread
        xb = 39 + spread
        base_idx = 5 if y < 8 else (4 if y < 11 else 3)
        for x in range(xa, xb + 1):
            # Staggered shingle texture + top-left sunlight gradient
            course = (y - 5) // 2
            seam = ((x + course * 3) % 5 == 0)
            idx = base_idx - (1 if x > 27 else 0) - (1 if seam else 0)
            if y % 3 == 0:
                idx -= 1
            cv.dot(x, y, c("cedar" if (x + y) % 3 != 0 else "cha", max(1, idx)))
        cv.dot(xa, y, c("cha", 0))
        cv.dot(xb, y, c("cha", 0))
    # Eave fascia & scalloped shingle drip edge (y=14..15)
    cv.hline(3, 41, 14, c("cedar", 5))
    cv.hline(26, 41, 14, c("cedar", 3))
    for x in range(3, 42):
        cv.dot(x, 15, c("cha", 0 if x % 2 == 0 else 2))

    # --- Warm Glowing Paper Lantern on Right Eave Arm (屋台提灯, x=39..46, y=13..26) ---
    # Extending timber hanger arm from eave
    cv.hline(38, 43, 13, c("cha", 3))
    cv.hline(38, 43, 14, c("cha", 0))
    cv.dot(42, 15, c("kuro", 1))
    # Top & bottom black lacquer lantern caps (上下輪)
    cv.hline(41, 44, 16, c("kuro", 1))
    cv.hline(41, 44, 25, c("kuro", 0))
    cv.dot(42, 26, c("red", 3))  # bottom tassel
    # Plump glowing paper body (y=17..24, x=39..46)
    cv.ellipse_fill(42.5, 20.5, 3.6, 4.2, c("orange", 3))
    cv.ellipse_fill(42.5, 20.5, 2.7, 3.3, c("orange", 4))
    cv.ellipse_fill(42.5, 20.5, 1.8, 2.3, c("yellow", 5))
    # Horizontal bamboo rib lines & vertical red brush strokes on lantern
    for ly in (18, 20, 22, 24):
        cv.hline(40, 45, ly, c("orange", 4 if ly in (20, 22) else 3))
    cv.dot(42, 19, c("red", 2))
    cv.dot(43, 20, c("red", 2))
    cv.dot(42, 22, c("red", 2))
    # Soft lantern outline in warm dark orange/red (zero black box!)
    for ly in range(18, 24):
        cv.dot(39, ly, c("red", 1))
        cv.dot(46, ly, c("red", 1))
    # Warm lantern bounce-light on right stall post & counter corner
    cv.vline(37, 18, 26, c("orange", 3))
    cv.dot(38, 28, c("yellow", 4))

    # --- Two Wooden Customer Stools in Foreground (床几椅子, y=37..45) ---
    for sx in (10, 25):
        # 3/4 slatted wooden seat top (y=37..39)
        cv.rect(sx, 37, sx + 8, 39, c("cedar", 5))
        cv.hline(sx + 1, sx + 6, 37, c("cedar", 6))
        cv.hline(sx, sx + 8, 38, c("cedar", 4))  # plank slat line
        cv.hline(sx, sx + 8, 40, c("cha", 1))
        cv.dot(sx, 37, c("cha", 1))
        cv.dot(sx + 8, 37, c("cha", 1))
        # 4 stool legs + stretcher bar
        cv.vline(sx + 1, 41, 45, c("cha", 3))
        cv.vline(sx + 2, 41, 44, c("cha", 1))
        cv.vline(sx + 6, 41, 44, c("cha", 1))
        cv.vline(sx + 7, 41, 45, c("cha", 2))
        cv.hline(sx + 2, sx + 6, 43, c("cha", 2))
        cv.dot(sx + 1, 45, c("cha", 0))
        cv.dot(sx + 7, 45, c("cha", 0))

    return cv


# ==============================================================================
# 3. se-ogv2-kosatsu-noticeboard.png (48x48, 3x3 tiles)
#    Official Edo shogunate proclamation board (高札場) — raised stone-masonry
#    plinth surrounded by low black wooden palisade fence, tiled roof shelter
#    hung with 4 pentagon-topped wooden edict plaques!
# ==============================================================================
def gen_kosatsu_noticeboard() -> Canvas:
    cv = Canvas(48, 48)

    # --- Ground Contact Shadows (y=43..46) ---
    cv.rect(3, 43, 45, 45, c("pavement", 0))
    cv.hline(5, 46, 46, c("pavement", 1))

    # --- Back & Side Perimeter of Black Palisade Fence (黒塗り駒寄柵背面, y=27..35) ---
    cv.hline(3, 44, 28, c("kuro", 2))
    for px in range(3, 45, 4):
        cv.vline(px, 27, 35, c("kuro", 1))
        cv.dot(px, 26, c("kuro", 3))
    # Left & right side fence rails descending in 3/4 view
    cv.vline(3, 27, 44, c("kuro", 1))
    cv.vline(4, 28, 44, c("kuro", 2))
    cv.vline(43, 28, 44, c("kuro", 1))
    cv.vline(44, 27, 44, c("kuro", 0))

    # --- Raised Stone-Masonry Plinth (石垣基壇, x=6..41, y=29..42) ---
    # 3/4 Top gravel/flagstone deck surface (y=29..33)
    cv.rect(7, 29, 40, 33, c("flagstone", 4))
    cv.hline(8, 35, 29, c("flagstone", 5))
    for y in range(30, 33):
        for x in range(8, 40):
            if (x * 3 + y * 5) % 7 == 0:
                cv.dot(x, y, c("flagstone", 3))
            elif (x * 5 + y * 2) % 11 == 0:
                cv.dot(x, y, c("stone", 5))
    # Stone curb bevel (y=33)
    cv.hline(6, 41, 33, c("stone", 6))
    cv.hline(28, 41, 33, c("stone", 5))

    # Battered Edo stone-masonry front wall (石垣, y=34..42, widening x=6..41 -> x=5..42)
    cv.rect(5, 34, 42, 42, c("stone", 3))
    # Ashlar / polygonal stone courses with mortar joints & top-left highlights
    row_joints = [
        (34, 36, [10, 16, 23, 30, 36]),
        (37, 39, [8, 13, 20, 27, 33, 39]),
        (40, 42, [11, 17, 24, 31, 37]),
    ]
    for ya, yb, splits in row_joints:
        cv.hline(5, 42, yb, c("stone", 0))
        prev = 5
        for idx_s, sx in enumerate(splits + [42]):
            shade = 4 if idx_s % 2 == 0 else 3
            if sx > 30:
                shade -= 1
            cv.rect(prev + 1, ya, sx - 1, yb - 1, c("stone", shade))
            cv.hline(prev + 1, max(prev + 1, sx - 2), ya, c("stone", min(6, shade + 1)))
            cv.vline(sx, ya, yb, c("stone", 0))
            prev = sx
    cv.vline(5, 34, 42, c("stone", 0))
    cv.vline(42, 34, 42, c("stone", 0))

    # --- Timber Shelter Pillars & Crossbeams (柱・貫, x=9..38, y=15..32) ---
    # Back inner shadow under roof eaves
    cv.rect(10, 15, 37, 28, c("darkwood", 1))
    # Left & right stout pillars resting on stone foundation pads (礎石)
    cv.rect(8, 31, 12, 32, c("stone", 5))
    cv.rect(35, 31, 39, 32, c("stone", 4))
    cv.rect(9, 15, 11, 31, c("cha", 2))
    cv.vline(9, 15, 31, c("cha", 0))
    cv.vline(10, 15, 31, c("cedar", 4))
    cv.rect(36, 15, 38, 31, c("cha", 1))
    cv.vline(38, 15, 31, c("cha", 0))
    cv.vline(37, 15, 31, c("cha", 3))
    # Upper & middle horizontal crossbeams (頭貫・中貫)
    cv.rect(11, 16, 36, 17, c("cha", 3))
    cv.hline(11, 36, 17, c("cha", 0))
    cv.hline(11, 36, 25, c("cha", 2))
    cv.hline(11, 36, 29, c("cedar", 3))

    # --- 4 Pentagon-Topped Wooden Edict Plaques (五角頭の高札 × 4) ---
    # Classic varied sizes of Tokugawa shogunate edicts!
    plaques = [
        (12, 16, 17, 27),  # 1st large Sadame plaque
        (18, 22, 18, 26),  # 2nd medium plaque
        (24, 28, 17, 27),  # 3rd large plaque
        (30, 34, 18, 26),  # 4th medium plaque
    ]
    for x0, x1, y_peak, y_bot in plaques:
        xm = (x0 + x1) // 2
        # Dark copper/iron protective peak cap (山形金具)
        cv.dot(xm, y_peak, c("kuro", 2))
        cv.hline(xm - 1, xm + 1, y_peak + 1, c("kuro", 3))
        cv.hline(x0, x1, y_peak + 2, c("cream", 5))
        cv.dot(x0, y_peak + 2, c("kuro", 1))
        cv.dot(x1, y_peak + 2, c("kuro", 1))
        # Pale hinoki cypress plaque body
        cv.rect(x0, y_peak + 3, x1, y_bot, c("cream", 5))
        cv.vline(x0, y_peak + 3, y_bot, c("cream", 6))
        cv.vline(x1, y_peak + 3, y_bot, c("straw", 3))
        cv.hline(x0, x1, y_bot, c("cha", 1))
        # Vertical columns of tiny ink calligraphic ticks (zero English letters!)
        for cx in (x0 + 1, xm, x1 - 1):
            for cy in range(y_peak + 3, y_bot):
                if (cx + cy * 2) % 3 != 0:
                    cv.dot(cx, cy, c("ink", 0 if cy % 2 == 0 else 2))

    # --- Tiled Kirizuma Roof Shelter (本瓦葺き屋根, x=3..44, y=2..15) ---
    # Ornamental ridge (棟) with white shikkui plaster line & end onigawara (鬼瓦)
    cv.rect(4, 2, 6, 5, c("kawara", 2))
    cv.dot(5, 2, c("kawara", 5))
    cv.rect(41, 2, 43, 5, c("kawara", 1))
    cv.dot(42, 2, c("kawara", 4))
    cv.hline(7, 40, 3, c("kawara", 5))
    cv.hline(7, 40, 4, c("white", 5))  # white lime mortar ridge stripe
    cv.hline(6, 41, 5, c("kawara", 1))

    # 3/4 Sloping Kawara Tile Courses (y=6..13) with vertical marugawara ribs!
    for y in range(6, 14):
        spread = (y - 5) // 3
        xa = 5 - spread
        xb = 42 + spread
        for x in range(xa, xb + 1):
            is_rib = (x % 3 == 0)
            if is_rib:
                idx = 5 if y < 10 else 4
                if x > 28:
                    idx -= 1
                cv.dot(x, y, c("kawara", idx))
            else:
                idx = 3 if y % 2 == 0 else 2
                if x > 28:
                    idx = max(1, idx - 1)
                cv.dot(x, y, c("kawara", idx))
        cv.dot(xa, y, c("kawara", 0))
        cv.dot(xb, y, c("kawara", 0))

    # Scalloped eave tiles (軒丸瓦, y=14) & dark timber rafter tails (垂木, y=15)
    for x in range(3, 45):
        if x % 3 == 0:
            cv.dot(x, 14, c("kawara", 6 if x < 28 else 4))
            cv.dot(x, 15, c("cedar", 4))
        else:
            cv.dot(x, 14, c("kawara", 1))
            cv.dot(x, 15, c("kawara", 0))

    # --- Front Low Black Wooden Palisade Fence (黒塗り柵前面, x=3..44, y=36..45) ---
    # Horizontal top & bottom black-lacquered rails (貫)
    cv.hline(3, 44, 38, c("kuro", 3))
    cv.hline(3, 44, 39, c("kuro", 1))
    cv.hline(3, 44, 43, c("kuro", 2))
    cv.hline(3, 44, 44, c("kuro", 0))
    # Upright black pickets spaced every 3px so stone masonry peeks cleanly through!
    for px in range(4, 44, 3):
        cv.dot(px, 36, c("kuro", 4 if px < 26 else 3))  # pointed cap
        cv.vline(px, 37, 45, c("kuro", 1))
        cv.vline(px + 1, 37, 45, c("kuro", 0))
        cv.dot(px, 38, c("steel", 4))  # iron nail head

    return cv


# ==============================================================================
# 4. se-ogv2-sekisho-barrier.png (64x32, 4x2 tiles)
#    Edo highway checkpoint barrier & polearm rack (関所柵と三道具) — heavy
#    black-stained timber palisade (yarai) flanked by a rack holding upright
#    iron sasumata (刺股), tsukubo (突棒) & sodegarami (袖搦)!
# ==============================================================================
def gen_sekisho_barrier() -> Canvas:
    cv = Canvas(64, 32)

    # --- Ground Contact Shadows (y=26..30) ---
    cv.rect(2, 27, 43, 29, c("pavement", 0))
    cv.hline(4, 44, 30, c("pavement", 1))
    cv.rect(44, 27, 61, 29, c("pavement", 0))
    cv.hline(45, 62, 30, c("pavement", 1))

    # --- Left & Center: Heavy Black-Stained Checkpoint Palisade (関所黒木柵, x=2..42) ---
    # 3/4 Wooden Ground Sleeper Beams (土台枕木) protruding forward & back under main posts
    for sx in (3, 20, 38):
        cv.rect(sx - 1, 24, sx + 3, 29, c("kuro", 1))
        cv.hline(sx - 1, sx + 2, 24, c("kuro", 3))
        cv.vline(sx - 1, 24, 29, c("kuro", 0))
        cv.vline(sx + 3, 24, 29, c("kuro", 0))
        cv.hline(sx - 1, sx + 3, 29, c("kuro", 0))
        # Diagonal front strut brace (控柱) showing 3/4 depth!
        cv.line(sx + 1, 18, sx + 2, 28, c("kuro", 3))
        cv.line(sx + 2, 18, sx + 3, 28, c("kuro", 1))

    # Rear horizontal heavy timber crossbeams (上貫・下貫) with visible 3/4 top planes!
    cv.hline(3, 40, 11, c("kuro", 4))  # top plane of upper beam
    cv.rect(3, 12, 40, 13, c("kuro", 1))
    cv.hline(3, 40, 14, c("kuro", 0))

    cv.hline(3, 40, 20, c("kuro", 4))  # top plane of lower beam
    cv.rect(3, 21, 40, 22, c("kuro", 1))
    cv.hline(3, 40, 23, c("kuro", 0))

    # Row of stout black-stained vertical palisade stakes (角杭, x=7..36)
    for px in range(7, 37, 3):
        if px in (20, 21):
            continue
        # Pointed cap (剣先)
        cv.dot(px, 7, c("kuro", 4))
        cv.hline(px, px + 1, 8, c("kuro", 3))
        # Stake body with subtle darkwood grain
        cv.vline(px, 9, 27, c("kuro", 2))
        cv.vline(px + 1, 9, 27, c("kuro", 0))
        if px % 6 == 1:
            cv.vline(px, 15, 19, c("darkwood", 2))
        # Iron spike rivets at crossbeams
        cv.dot(px, 12, c("steel", 4))
        cv.dot(px, 21, c("steel", 3))

    # Left & Middle Intermediate Heavy Posts (x=3..5, x=20..22)
    for mx in (3, 20):
        cv.rect(mx, 6, mx + 2, 28, c("kuro", 1))
        cv.hline(mx, mx + 2, 6, c("kuro", 5))  # copper/iron post cap top plane
        cv.hline(mx, mx + 2, 7, c("kuro", 3))
        cv.vline(mx, 7, 28, c("kuro", 2))
        cv.vline(mx + 2, 7, 28, c("kuro", 0))

    # Right Main Sekisho Gatepost (関所親柱, x=38..42, y=4..29)
    cv.rect(38, 5, 42, 29, c("kuro", 1))
    cv.hline(38, 42, 4, c("steel", 5))  # iron/copper pyramidal cap
    cv.hline(38, 42, 5, c("kuro", 4))
    cv.vline(38, 5, 29, c("kuro", 3))
    cv.vline(39, 6, 28, c("kuro", 2))
    cv.vline(42, 5, 29, c("kuro", 0))
    # Iron hinge bands (鉄帯金具) on main gatepost
    for hy in (10, 18, 25):
        cv.hline(38, 42, hy, c("steel", 3))
        cv.dot(39, hy, c("steel", 5))

    # Small Official White-and-Black Sekisho Chochin Lantern hung on Gatepost (x=34..37, y=12..18)
    cv.hline(35, 38, 12, c("cha", 3))
    cv.hline(35, 36, 13, c("kuro", 1))
    cv.rect(34, 14, 37, 17, c("white", 5))
    cv.vline(34, 14, 17, c("white", 6))
    cv.vline(37, 14, 17, c("white", 3))
    cv.hline(34, 37, 15, c("kuro", 1))  # black Tokugawa/sekisho stripe
    cv.dot(35, 16, c("yellow", 5))
    cv.hline(35, 36, 18, c("kuro", 0))

    # --- Right Section: Weapon Rack & Upright Iron Mitsudogu (三道具掛け, x=44..61) ---
    # 1) 3/4 Wooden Weapon Stand Base & Notched Crossbar (y=16..29)
    # 3/4 Base platform (x=44..60, y=25..28)
    cv.rect(44, 25, 60, 27, c("cedar", 4))
    cv.hline(45, 56, 25, c("cedar", 5))
    cv.hline(44, 60, 28, c("cha", 0))
    cv.vline(44, 25, 28, c("cha", 1))
    cv.vline(60, 25, 28, c("cha", 0))
    # Side uprights of weapon rack (x=45..46, x=58..59, y=15..27)
    cv.rect(45, 15, 46, 27, c("cha", 3))
    cv.vline(45, 15, 27, c("cha", 0))
    cv.rect(58, 15, 59, 27, c("cha", 2))
    cv.vline(59, 15, 27, c("cha", 0))
    # Notched horizontal rack bar (y=17..18)
    cv.hline(45, 59, 17, c("cedar", 5))
    cv.hline(45, 59, 18, c("cha", 1))

    # 2) Three Upright Polearm Shafts (黒漆・赤樫の長柄, x=48, 53, 57, y=7..26)
    shaft_xs = [48, 53, 57]
    for sx in shaft_xs:
        cv.vline(sx, 7, 26, c("aka", 2))
        cv.vline(sx + 1, 7, 26, c("kuro", 0))
        # Iron spiked collar sleeve (目釘・棘鉄) below weapon head (y=7..10)
        cv.vline(sx, 7, 10, c("steel", 3))
        cv.dot(sx - 1, 8, c("steel", 4))
        cv.dot(sx + 1, 9, c("steel", 2))
        # Iron butt ferrule resting in base socket
        cv.dot(sx, 26, c("steel", 4))

    # Polearm 1 (Left, x=46..50, y=1..7): SASUMATA (刺股 — U-shaped iron man-catcher fork!)
    cv.vline(46, 2, 5, c("steel", 5))
    cv.dot(45, 1, c("steel", 6))  # outward-flared left horn tip
    cv.dot(46, 1, c("steel", 4))
    cv.vline(50, 2, 5, c("steel", 4))
    cv.dot(51, 1, c("steel", 5))  # outward-flared right horn tip
    cv.dot(50, 1, c("kuro", 1))
    cv.hline(47, 49, 6, c("steel", 5))
    cv.hline(47, 49, 7, c("kuro", 1))
    cv.dot(46, 6, c("steel", 3))
    cv.dot(50, 6, c("kuro", 1))

    # Polearm 2 (Center, x=51..55, y=1..7): TSUKUBO (突棒 — Spiked iron T-bar!)
    cv.rect(51, 2, 55, 3, c("steel", 5))
    cv.hline(51, 55, 4, c("kuro", 1))
    # Iron teeth along top & bottom of T-head
    for tx in (51, 53, 55):
        cv.dot(tx, 1, c("steel", 6))
    cv.vline(53, 4, 7, c("steel", 4))
    cv.dot(52, 6, c("steel", 5))
    cv.dot(54, 6, c("steel", 3))

    # Polearm 3 (Right, x=56..61, y=1..8): SODEGARAMI (袖搦 — Multi-barbed sleeve entangler!)
    cv.vline(58, 1, 7, c("steel", 5))
    cv.dot(58, 1, c("steel", 6))
    # Opposing hooked iron cross-barbs (二段逆棘)
    cv.hline(56, 60, 3, c("steel", 5))
    cv.dot(56, 4, c("steel", 4))
    cv.dot(60, 4, c("steel", 3))
    cv.hline(56, 60, 6, c("steel", 4))
    cv.dot(56, 5, c("steel", 6))
    cv.dot(60, 5, c("steel", 3))

    return cv


# ==============================================================================
# 5. se-ogv2-fire-water-tubs.png (32x32, 2x2 tiles)
#    Edo town fire-brigade corner stand (天水桶と纏) — large wooden rainwater
#    barrel topped by a pyramid of 6 small wooden fire buckets (手桶) + upright
#    white Edo matoi (火消し纏) fireman's standard!
# ==============================================================================
def gen_fire_water_tubs() -> Canvas:
    cv = Canvas(32, 32)

    # --- Ground Contact Shadows & Wooden Curb Base (y=26..30) ---
    cv.rect(3, 28, 29, 30, c("pavement", 0))
    cv.hline(5, 30, 31, c("pavement", 1))

    # Squared stone/timber corner stand under tub (台座, x=2..21, y=26..29)
    cv.rect(2, 26, 21, 28, c("stone", 4))
    cv.hline(3, 16, 26, c("stone", 5))
    cv.hline(2, 21, 29, c("stone", 0))
    cv.vline(2, 26, 29, c("stone", 1))
    cv.vline(21, 26, 29, c("stone", 0))

    # --- Large Wooden Rainwater Barrel (天水桶, x=3..20, y=13..27) ---
    # Tapered barrel silhouette: wider at rim (x=3..20 at y=15), slightly narrower at base (x=4..19 at y=27)
    for y in range(15, 28):
        xa = 3 if y < 22 else 4
        xb = 20 if y < 22 else 19
        for x in range(xa, xb + 1):
            # Cylindrical top-left -> right shading + vertical stave seams
            rel = x - xa
            if rel <= 1:
                col = c("cedar", 3)
            elif rel <= 5:
                col = c("cedar", 5)
            elif rel <= 10:
                col = c("cedar", 4)
            elif rel <= 13:
                col = c("cha", 4)
            else:
                col = c("cha", 2)
            # Stave vertical seam lines
            if x in (7, 11, 15, 18):
                col = c("cha", 2 if x < 14 else 1)
            cv.dot(x, y, col)
        cv.dot(xa, y, c("cha", 0))
        cv.dot(xb, y, c("cha", 0))
    cv.hline(4, 19, 27, c("cha", 0))

    # Two Braided Bamboo / Black Iron Barrel Hoops (箍, y=18..19 and y=24..25)
    for hy, xa, xb in [(18, 3, 20), (24, 4, 19)]:
        cv.hline(xa, xb, hy, c("straw", 4))
        cv.hline(xa + 1, xa + 8, hy, c("straw", 5))
        cv.hline(xa, xb, hy + 1, c("cha", 1))
        cv.dot(xa, hy, c("cha", 0))
        cv.dot(xb, hy, c("cha", 0))

    # White crest medallion on barrel front with geometric Edo fire-brigade emblem (zero English!)
    cv.rect(9, 20, 13, 23, c("white", 5))
    cv.dot(10, 21, c("ink", 0))
    cv.dot(11, 21, c("ink", 0))
    cv.dot(12, 21, c("ink", 0))
    cv.dot(11, 22, c("ink", 0))

    # 3/4 Elliptical Barrel Rim & Shimmering Rainwater Surface (y=13..16)
    cv.ellipse_fill(11.5, 14.5, 8.5, 2.0, c("cedar", 5))
    cv.ellipse_fill(11.5, 14.5, 7.0, 1.3, c("teal", 2))
    cv.hline(7, 14, 14, c("teal", 4))
    cv.hline(8, 11, 14, c("glass", 5))  # bright water highlight!
    # Wooden support slats laid across barrel rim to hold bucket pyramid
    cv.hline(3, 20, 15, c("cedar", 5))
    cv.hline(14, 20, 15, c("cedar", 4))

    # --- Pyramid of 6 Small Wooden Fire Buckets (手桶 6個ピラミッド: 3 + 2 + 1) ---
    def draw_small_bucket(bx: int, by: int) -> None:
        # bx..bx+4 (5px wide), by..by+4 (5px tall including upright handle)
        # Upright wooden bail handle (手桶の弦) & crossbar
        cv.vline(bx + 1, by, by + 1, c("cedar", 5))
        cv.vline(bx + 3, by, by + 1, c("cedar", 4))
        cv.hline(bx + 1, bx + 3, by, c("cedar", 6))
        # Bucket rim & cylindrical cedar body (by+1..by+4)
        cv.hline(bx, bx + 4, by + 1, c("cedar", 6))
        cv.dot(bx + 2, by + 1, c("cha", 1))  # dark interior hollow
        cv.rect(bx, by + 2, bx + 4, by + 4, c("cedar", 4))
        cv.vline(bx + 1, by + 2, by + 4, c("cedar", 5))
        cv.vline(bx + 4, by + 2, by + 4, c("cha", 2))
        cv.hline(bx, bx + 4, by + 3, c("straw", 3))  # miniature hoop!
        cv.hline(bx, bx + 4, by + 4, c("cha", 0))
        cv.vline(bx, by + 2, by + 4, c("cha", 1))

    # Row 1 (bottom, 3 buckets on tub rim): y=10..14
    draw_small_bucket(3, 10)
    draw_small_bucket(9, 10)
    draw_small_bucket(15, 10)
    # Row 2 (middle, 2 buckets): y=6..10
    draw_small_bucket(6, 6)
    draw_small_bucket(12, 6)
    # Row 3 (apex, 1 bucket): y=2..6
    draw_small_bucket(9, 2)

    # --- Upright White Edo Matoi Fireman's Standard (火消し纏, x=21..30, y=1..29) ---
    # Wooden socket bracket & long upright shaft (x=25..26, y=15..29)
    cv.rect(24, 23, 27, 29, c("kuro", 1))
    cv.vline(25, 14, 28, c("cedar", 5))
    cv.vline(26, 14, 28, c("cha", 1))

    # Cascading White Baren Strips Skirt (馬簾, x=21..30, y=7..15)
    # Flaring white leather/washi strips swaying slightly outward
    for y in range(7, 16):
        spread = 1 if y > 10 else 0
        xa = 22 - spread
        xb = 29 + spread
        for x in range(xa, xb + 1):
            if (x + (1 if y > 11 else 0)) % 2 == 0:
                cv.dot(x, y, c("white", 6 if x < 26 else 5))
            else:
                cv.dot(x, y, c("coolwhite", 2 if x > 26 else 3))
        # Subtle black band accent near tips of baren strips (y=13)
        if y == 13:
            for x in range(xa + 1, xb, 2):
                cv.dot(x, y, c("kuro", 1))
    # Soft contour on baren sides
    cv.vline(21, 11, 14, c("coolwhite", 1))
    cv.vline(30, 11, 14, c("coolwhite", 0))

    # Geometric White Matoi Crown Head (陀志, x=22..29, y=1..7)
    # Top finial ornament
    cv.hline(25, 26, 1, c("white", 6))
    cv.hline(24, 27, 2, c("kuro", 2))
    # Crisp 3D white lantern/cube head with bold black geometric squad mon
    cv.rect(23, 3, 28, 7, c("white", 6))
    cv.vline(28, 3, 7, c("white", 4))
    cv.vline(22, 3, 7, c("coolwhite", 1))
    cv.vline(29, 3, 7, c("coolwhite", 0))
    cv.hline(23, 28, 7, c("kuro", 1))
    # Bold black fire-company geometric crest (丸に一文字 / 釘抜紋)
    cv.hline(24, 27, 4, c("ink", 0))
    cv.dot(25, 5, c("ink", 0))
    cv.dot(26, 5, c("ink", 0))
    cv.hline(24, 27, 6, c("red", 3))  # crimson collar ring above baren!

    return cv


# ==============================================================================
# 6. se-ogv2-matsuri-yagura-drum.png (64x64, 4x4 tiles)
#    Edo summer festival timber scaffold tower (祭り櫓と大太鼓) — 4-post timber
#    platform draped in red-and-white striped bunting (紅白幕), strings of glowing
#    paper lanterns, and a large central odaiko drum on stand!
# ==============================================================================
def gen_matsuri_yagura_drum() -> Canvas:
    cv = Canvas(64, 64)

    # --- Ground Contact Shadows & Foundation Stones (y=53..62) ---
    cv.rect(10, 55, 55, 60, c("pavement", 0))
    cv.hline(12, 57, 61, c("pavement", 1))
    # Back foundation stones (礎石, y=52..54)
    cv.rect(13, 53, 17, 55, c("stone", 3))
    cv.rect(46, 53, 50, 55, c("stone", 3))
    # Front foundation stones (y=58..60)
    cv.rect(7, 58, 12, 60, c("stone", 5))
    cv.hline(7, 12, 60, c("stone", 0))
    cv.rect(51, 58, 56, 60, c("stone", 4))
    cv.hline(51, 56, 60, c("stone", 0))

    # --- 1) Rear Scaffold Legs & Back X-Braces (奥脚・背面筋交い, y=36..54) ---
    cv.rect(14, 36, 16, 53, c("cha", 2))
    cv.vline(14, 36, 53, c("cha", 0))
    cv.rect(47, 36, 49, 53, c("cha", 2))
    cv.vline(49, 36, 53, c("cha", 0))
    cv.hline(16, 47, 45, c("cha", 1))  # rear tie beam
    # Rear diagonal cross-braces in deep shadow
    cv.line(16, 38, 47, 52, c("cha", 1))
    cv.line(47, 38, 16, 52, c("cha", 1))

    # Side horizontal tie beams & side X-bracing connecting front & back legs (3/4 depth!)
    cv.line(11, 48, 14, 44, c("cha", 3))
    cv.line(52, 48, 49, 44, c("cha", 2))
    cv.line(11, 40, 14, 52, c("cha", 2))
    cv.line(52, 40, 49, 52, c("cha", 2))

    # --- 2) Front Battered Timber Scaffold Legs & Front X-Braces (手前櫓柱, y=37..59) ---
    # Left front stout cedar pillar (battered slightly outward from x=10..12 at y=38 to x=8..11 at y=58)
    for y in range(38, 59):
        off = 0 if y < 48 else 1
        xa = 10 - off
        cv.dot(xa - 1, y, c("cha", 0))
        cv.dot(xa, y, c("cedar", 5))
        cv.dot(xa + 1, y, c("cedar", 4))
        cv.dot(xa + 2, y, c("cha", 2))
    # Right front stout cedar pillar (x=51..53 at y=38 to x=52..55 at y=58)
    for y in range(38, 59):
        off = 0 if y < 48 else 1
        xa = 51 + off
        cv.dot(xa, y, c("cedar", 4))
        cv.dot(xa + 1, y, c("cedar", 3))
        cv.dot(xa + 2, y, c("cha", 2))
        cv.dot(xa + 3, y, c("cha", 0))

    # Front horizontal tie beam (中貫, y=48..49) & side/corner X-braces leaving center open for ladder
    cv.hline(10, 53, 48, c("cedar", 4))
    cv.hline(10, 53, 49, c("cha", 1))
    # Left bay X-brace (x=11..25, y=39..57)
    cv.line(11, 39, 25, 56, c("cedar", 4))
    cv.line(11, 40, 25, 57, c("cha", 1))
    cv.line(25, 39, 10, 56, c("cedar", 3))
    # Right bay X-brace (x=38..52, y=39..57)
    cv.line(38, 39, 52, 56, c("cedar", 3))
    cv.line(52, 39, 38, 56, c("cedar", 4))
    cv.line(52, 40, 38, 57, c("cha", 1))
    # Intermediate support posts flanking ladder (x=25..26, x=37..38)
    cv.vline(25, 39, 57, c("cha", 3))
    cv.vline(26, 39, 57, c("cha", 0))
    cv.vline(37, 39, 57, c("cha", 3))
    cv.vline(38, 39, 57, c("cha", 0))

    # White hemp rope lashings (荒縄縛り) at timber joints!
    for rx, ry in [(10, 48), (25, 48), (37, 48), (52, 48), (10, 39), (52, 39)]:
        cv.rect(rx, ry, rx + 2, ry + 1, c("cream", 5))

    # --- 3) Steep Wooden Access Ladder in Center Front (木梯子, x=27..36, y=36..61) ---
    # Left & right angled ladder rails
    cv.line(28, 36, 26, 61, c("cedar", 6))
    cv.line(29, 36, 27, 61, c("cha", 2))
    cv.line(34, 36, 36, 61, c("cedar", 5))
    cv.line(35, 36, 37, 61, c("cha", 1))
    # 7 Wooden Rungs with 3/4 bright top edges
    for ry in range(39, 60, 3):
        shift = (ry - 39) // 10
        cv.hline(28 - shift, 34 + shift, ry, c("cream", 5))
        cv.hline(28 - shift, 34 + shift, ry + 1, c("cha", 1))

    # --- 4) Raised 3/4 Timber Stage Platform Floor (櫓舞台床, x=8..55, y=17..29) ---
    # Back railing & red-and-white bunting along rear/sides of stage (y=14..21)
    cv.hline(12, 51, 14, c("cha", 2))
    for x in range(12, 52):
        stripe_red = ((x - 12) // 3) % 2 == 0
        col = c("red", 2) if stripe_red else c("white", 4)
        cv.vline(x, 15, 18, col)

    # Wide 3/4 Stage Plank Deck (x=9..54, y=18..28) — unmistakable 3/4 top surface!
    for y in range(18, 29):
        inset = max(0, (24 - y) // 2)
        xa = 9 + inset
        xb = 54 - inset
        plank_idx = 5 if y % 3 != 0 else 4
        for x in range(xa, xb + 1):
            idx = plank_idx - (1 if x > 40 else 0)
            if (x + y * 5) % 13 == 0:
                idx = max(2, idx - 1)
            cv.dot(x, y, c("floorwood" if y % 3 == 0 else "cedar", idx))
        cv.dot(xa, y, c("cha", 1))
        cv.dot(xb, y, c("cha", 0))

    # --- 5) Upper Corner Canopy Posts (四隅上柱, rising from stage to canopy) ---
    # Back posts (x=13..14, x=49..50, y=7..20)
    cv.rect(13, 7, 14, 20, c("cha", 3))
    cv.rect(49, 7, 50, 20, c("cha", 2))

    # --- 6) Large Central Odaiko Festival Drum on Stand (大太鼓, x=21..42, y=10..26) ---
    # Shadow of drum stand on wooden stage floor
    cv.hline(22, 41, 26, c("cha", 1))
    cv.hline(24, 40, 27, c("cha", 2))
    # X-frame wooden drum stand (太鼓台, x=23..40, y=20..26)
    cv.line(24, 20, 29, 26, c("darkwood", 3))
    cv.line(29, 20, 24, 26, c("darkwood", 4))
    cv.line(34, 20, 39, 26, c("darkwood", 2))
    cv.line(39, 20, 34, 26, c("darkwood", 3))
    cv.hline(24, 39, 24, c("cha", 3))

    # Plump barrel-shaped crimson-lacquered Odaiko body (太鼓胴, x=24..41, y=10..22)
    for y in range(10, 23):
        bulge = 1 if 13 <= y <= 19 else 0
        xa = 26 - bulge
        xb = 40 + bulge
        # Cylindrical vertical shading on lacquered drum barrel (sunlit top, shaded bottom)
        if y <= 11:
            col = c("red", 2)
        elif y <= 14:
            col = c("red", 4)
        elif y <= 18:
            col = c("red", 3)
        elif y <= 20:
            col = c("aka", 3)
        else:
            col = c("red", 1)
        cv.hline(xa, xb, y, col)
        cv.dot(xb, y, c("red", 0))
    # Wood-grain highlight & golden iron ring handle (鐶) on drum barrel side
    cv.hline(30, 38, 13, c("orange", 4))
    cv.rect(34, 15, 36, 17, c("yellow", 4))
    cv.dot(35, 16, c("red", 2))

    # 3/4 Front-Left Stretched Cowhide Drumhead (革面, cx=26.5, cy=16.0, rx=4.2, ry=6.0)
    cv.ellipse_fill(26.5, 16.0, 4.3, 6.0, c("kuro", 1))  # black iron tack rim
    cv.ellipse_fill(26.5, 16.0, 3.5, 5.1, c("cream", 5))
    cv.ellipse_fill(26.2, 15.5, 2.5, 3.8, c("cream", 6))
    # Black studs (鋲) around drumhead perimeter
    for angle_deg in range(0, 360, 45):
        rad = math.radians(angle_deg)
        tx = int(round(26.5 + 3.8 * math.cos(rad)))
        ty = int(round(16.0 + 5.4 * math.sin(rad)))
        cv.dot(tx, ty, c("yellow", 3))
    # Traditional 3-comma Mitsudomoe (三つ巴) ink motif in center of drumhead!
    cv.dot(26, 15, c("ink", 0))
    cv.dot(27, 16, c("ink", 0))
    cv.dot(25, 17, c("ink", 0))
    # Two pale hinoki bachi drumsticks (撥) resting at ready against stand!
    cv.line(21, 22, 24, 19, c("cream", 6))
    cv.line(22, 23, 25, 20, c("cream", 5))

    # --- 7) Red-and-White Striped Kohaku-maku Bunting & Stage Railing (紅白幕, y=25..39) ---
    # Front corner posts rising through railing to upper canopy (x=9..11, x=52..54, y=8..28)
    cv.rect(9, 8, 11, 28, c("cedar", 4))
    cv.vline(9, 8, 28, c("cha", 0))
    cv.vline(10, 8, 28, c("cedar", 5))
    cv.rect(52, 8, 54, 28, c("cedar", 3))
    cv.vline(54, 8, 28, c("cha", 0))
    cv.vline(53, 8, 28, c("cedar", 4))

    # Top handrail & braided red-white cord (紅白紐, y=25..27) with central ladder entry gap (x=28..35)
    cv.hline(8, 27, 25, c("cedar", 6))
    cv.hline(36, 55, 25, c("cedar", 5))
    cv.hline(8, 55, 28, c("cha", 1))

    # Crisp vertical Kohaku-maku (紅白幕) wrapping front & side stage skirts (x=8..55, y=29..38)
    for x in range(8, 56):
        # Leave neat stepped entry notch at top of ladder (x=28..35, y=26..35) or drape bunting across skirt
        is_ladder_gap = (28 <= x <= 35)
        y_top = 34 if is_ladder_gap else 27
        y_bot = 37 if is_ladder_gap else (38 if (x // 3) % 2 == 0 else 39)
        stripe_red = ((x - 8) // 3) % 2 == 0
        is_fold_shadow = ((x - 8) % 3 == 2) or (x > 48)
        for y in range(y_top, y_bot + 1):
            if stripe_red:
                col = c("red", 2 if is_fold_shadow else (4 if y < y_top + 4 else 3))
            else:
                col = c("white", 3 if is_fold_shadow else (6 if y < y_top + 4 else 5))
            cv.dot(x, y, col)
        cv.dot(x, y_bot, c("red" if stripe_red else "coolwhite", 0))
        # Braided red-and-white header cord along top of bunting
        cv.dot(x, y_top, c("red", 4) if x % 2 == 0 else c("white", 6))

    # Festive corner rosette medallions (花飾り) at front corners of bunting (x=10, 53, y=28)
    for rx in (10, 27, 36, 53):
        cv.rect(rx - 1, 27, rx + 1, 29, c("red", 4))
        cv.dot(rx, 28, c("white", 6))

    # --- 8) Upper Matsuri Rooflet Crown & Radiating Strings of Glowing Lanterns (y=1..18) ---
    # Central festive gable rooflet / timber crown (やぐら小屋根, x=18..45, y=1..8)
    cv.hline(22, 41, 1, c("cha", 1))
    cv.hline(20, 43, 2, c("cedar", 6))
    for y in range(3, 7):
        xa = 20 - (y - 2)
        xb = 43 + (y - 2)
        for x in range(xa, xb + 1):
            cv.dot(x, y, c("kawara", 4 if (x + y) % 2 == 0 else 2))
        cv.dot(xa, y, c("kawara", 0))
        cv.dot(xb, y, c("kawara", 0))
    cv.hline(15, 48, 7, c("cedar", 5))
    cv.hline(10, 53, 8, c("cha", 2))  # perimeter canopy tie beam

    # Radiating Festival Lantern Cords from Crown out to Left & Right Eaves!
    cv.line(20, 4, 4, 12, c("kuro", 1))
    cv.line(43, 4, 59, 12, c("kuro", 1))
    cv.hline(9, 54, 9, c("kuro", 1))

    # Helper to draw a plump glowing Matsuri Chochin Lantern (祭提灯)
    def draw_matsuri_lantern(lx: int, ly: int, red_top: bool = True) -> None:
        # lx..lx+3 (4px wide), ly..ly+5 (6px tall)
        cv.hline(lx + 1, lx + 2, ly, c("kuro", 1))
        # Upper half: festive red or white; glowing warm yellow/orange core!
        top_col = c("red", 4) if red_top else c("white", 6)
        bot_col = c("white", 5) if red_top else c("red", 3)
        cv.rect(lx, ly + 1, lx + 3, ly + 2, top_col)
        cv.rect(lx, ly + 3, lx + 3, ly + 4, bot_col)
        # Warm inner candle glow
        cv.dot(lx + 1, ly + 2, c("yellow", 5))
        cv.dot(lx + 2, ly + 2, c("orange", 4))
        cv.dot(lx + 1, ly + 3, c("orange", 4))
        cv.hline(lx + 1, lx + 2, ly + 5, c("kuro", 0))

    # Outer diagonal lantern strings (left & right wings) + front canopy row!
    lantern_positions = [
        (3, 12, True),
        (8, 10, False),
        (14, 10, True),
        (20, 9, False),
        (40, 9, True),
        (46, 10, False),
        (52, 10, True),
        (57, 12, False),
    ]
    for lx, ly, red_top in lantern_positions:
        draw_matsuri_lantern(lx, ly, red_top)

    return cv


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    targets = [
        ("se-ogv2-kago-palanquin.png", (48, 32), gen_kago_palanquin),
        ("se-ogv2-yatai-sushi-soba.png", (48, 48), gen_yatai_sushi_soba),
        ("se-ogv2-kosatsu-noticeboard.png", (48, 48), gen_kosatsu_noticeboard),
        ("se-ogv2-sekisho-barrier.png", (64, 32), gen_sekisho_barrier),
        ("se-ogv2-fire-water-tubs.png", (32, 32), gen_fire_water_tubs),
        ("se-ogv2-matsuri-yagura-drum.png", (64, 64), gen_matsuri_yagura_drum),
    ]

    all_ok = True
    for filename, expected_size, fn in targets:
        cv = fn()
        assert (cv.w, cv.h) == expected_size, f"{filename}: expected {expected_size}, got {(cv.w, cv.h)}"
        out_path = OUT_DIR / filename
        cv.im.save(out_path, format="PNG")
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL({rep.errors})"
        print(
            f"{filename:34s} {rep.width:2d}x{rep.height:2d} "
            f"opaque={rep.opaque_pixels:4d} colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} sha256={rep.pixel_sha256} [{status}]"
        )
        if not rep.ok:
            all_ok = False

    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
