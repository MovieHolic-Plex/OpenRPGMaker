#!/usr/bin/env python3
"""Agent 2 of 10 — Korean Bunsik/Gukbap & Coin Karaoke/Billiards (6 sprites).

Pure 1-Pass generator locked strictly to `harness/object-gen-v2/palettes/fable-city.json`.
Outputs 1x PNGs into `tiledata/modern-city/ogv2-wave-all/pieces/` and verifies each
via `objectgen_v2.palette.verify_sprite(..., forbid_pure_black=True)`.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Dict, List, Tuple

from PIL import Image

ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/art-beodeul-objects-tie-4a066dd020f46d0a")
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-wave-all" / "pieces"

if str(ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

RGBA = Tuple[int, int, int, int]
PalMap = Dict[str, List[RGBA]]


def load_ramps(path: Path) -> PalMap:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: PalMap = {}
    for name, hex_list in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hex_list
        ]
    return ramps


class Canvas:
    def __init__(self, w: int, h: int, pal: PalMap) -> None:
        self.w = w
        self.h = h
        self.pal = pal
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def c(self, ramp: str, idx: int) -> RGBA:
        return self.pal[ramp][idx]

    def p(self, x: int, y: int, color: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.p(x, y, color)

    def hline(self, x0: int, x1: int, y: int, color: RGBA) -> None:
        for x in range(x0, x1 + 1):
            self.p(x, y, color)

    def vline(self, x: int, y0: int, y1: int, color: RGBA) -> None:
        for y in range(y0, y1 + 1):
            self.p(x, y, color)

    def glyph_3x5(self, digit: str, ox: int, oy: int, top_c: RGBA, bot_c: RGBA) -> None:
        font = {
            "0": ["111", "101", "101", "101", "111"],
            "1": ["010", "110", "010", "010", "111"],
            "2": ["111", "001", "111", "100", "111"],
            "8": ["111", "101", "111", "101", "111"],
            "9": ["111", "101", "111", "001", "111"],
        }
        rows = font[digit]
        for dy, row in enumerate(rows):
            col = top_c if dy < 2 else bot_c
            for dx, ch in enumerate(row):
                if ch == "1":
                    self.p(ox + dx, oy + dy, col)


# ---------------------------------------------------------------------------
# 1. kr-bunsik-counter.png (48x32, 3x2 tiles, floor)
# ---------------------------------------------------------------------------
def build_bunsik_counter(pal: PalMap) -> Image.Image:
    cv = Canvas(48, 32, pal)
    c = cv.c

    # Ground contact shadow & recessed stainless kickplate with corner feet
    cv.hline(3, 44, 31, c("pavement", 0))
    cv.rect(6, 29, 41, 30, c("kuro", 0))
    cv.hline(7, 40, 29, c("kuro", 1))
    # Sturdy stainless feet (left & right)
    for fx in (3, 41):
        cv.rect(fx, 29, fx + 3, 30, c("steel", 2))
        cv.p(fx, 29, c("steel", 4))
        cv.p(fx + 1, 29, c("steel", 3))
        cv.p(fx + 3, 30, c("steel", 0))

    # Main 3/4 Stainless Counter Deck (y=5..17, organic rounded corners)
    for y in range(5, 18):
        for x in range(1, 47):
            shade = 4 if (x + y < 28) else (3 if (x + y < 44) else 2)
            cv.p(x, y, c("steel", shade))
    # Chamfer outer top corners for non-boxy silhouette
    cv.clear(1, 5)
    cv.clear(46, 5)
    cv.hline(2, 45, 5, c("steel", 5))
    cv.vline(1, 6, 16, c("steel", 5))
    cv.vline(46, 6, 16, c("steel", 1))
    # Front stainless bullnose overhang (y=16..17)
    cv.hline(1, 46, 16, c("steel", 6))
    cv.hline(36, 46, 16, c("steel", 5))
    cv.p(1, 16, c("steel", 4))
    cv.p(46, 16, c("steel", 2))
    cv.hline(1, 46, 17, c("steel", 2))
    cv.hline(2, 24, 17, c("steel", 3))
    cv.p(1, 17, c("steel", 1))
    cv.p(46, 17, c("steel", 0))

    # --- LEFT: Wide Rectangular Spicy Tteokbokki Griddle (x=3..17, y=6..15) ---
    cv.rect(3, 6, 17, 14, c("steel", 1))
    cv.hline(3, 17, 6, c("steel", 2))
    cv.vline(3, 6, 14, c("steel", 2))
    cv.hline(3, 17, 14, c("steel", 5))
    cv.vline(17, 7, 14, c("steel", 4))
    # Glossy simmering red tteokbokki pool (x=4..16, y=7..13)
    cv.rect(4, 7, 16, 13, c("red", 2))
    cv.rect(5, 8, 15, 12, c("red", 3))
    for rx, ry in [(6, 8), (7, 9), (9, 8), (11, 9), (13, 10), (8, 11), (10, 12), (14, 11)]:
        cv.p(rx, ry, c("red", 4))
    for ox, oy in [(7, 8), (10, 9), (12, 11), (6, 11), (14, 9)]:
        cv.p(ox, oy, c("orange", 4))
    # Rice cake logs (tteok) & fishcake triangles coated in red-orange glaze
    for tx, ty in [(5, 9), (6, 9), (8, 10), (9, 10), (11, 8), (12, 8), (11, 12), (12, 12), (6, 12), (15, 10)]:
        cv.p(tx, ty, c("red", 5))
    for cx, cy in [(5, 8), (9, 9), (12, 7), (7, 12), (14, 12)]:
        cv.p(cx, cy, c("orange", 5))
    # Boiled egg half + scallion garnish + glossy sauce glints
    cv.p(14, 8, c("white", 5))
    cv.p(15, 8, c("yellow", 4))
    for gx, gy in [(8, 8), (10, 11), (13, 9)]:
        cv.p(gx, gy, c("green", 4))
    cv.p(6, 7, c("white", 6))
    cv.p(11, 10, c("white", 6))
    # Griddle burner control strip (y=15)
    cv.hline(4, 16, 15, c("kuro", 1))
    cv.p(6, 15, c("orange", 4))
    cv.p(9, 15, c("steel", 5))
    cv.p(13, 15, c("steel", 5))
    cv.p(15, 15, c("red", 4))

    # --- CENTER: Compartmentalized Steaming Odeng Skewer Pot (x=19..30, y=6..15) ---
    cv.rect(19, 6, 30, 14, c("steel", 1))
    cv.hline(19, 30, 6, c("steel", 2))
    cv.hline(19, 30, 14, c("steel", 5))
    cv.vline(30, 7, 14, c("steel", 4))
    # Golden anchovy-kelp broth in 4 grid cells
    cv.rect(20, 7, 29, 13, c("straw", 2))
    for bx, by in [(21, 8), (22, 8), (26, 8), (27, 8), (21, 11), (22, 12), (26, 11), (28, 12)]:
        cv.p(bx, by, c("straw", 3))
    # Stainless cross dividers
    cv.vline(24, 7, 13, c("steel", 4))
    cv.hline(20, 29, 10, c("steel", 4))
    cv.p(24, 10, c("steel", 5))
    # Folded wavy odeng fishcakes inside broth
    for fx, fy in [(20, 8), (21, 9), (22, 7), (26, 9), (27, 7), (28, 8), (21, 12), (23, 11), (26, 12), (27, 11)]:
        cv.p(fx, fy, c("cream", 5))
    for fx, fy in [(22, 9), (28, 9), (20, 11), (28, 11)]:
        cv.p(fx, fy, c("orange", 5))
    # Wooden skewer handles sticking up organically above north & west rim!
    for sx, sy0 in [(20, 4), (22, 3), (23, 4), (26, 3), (28, 4), (29, 5)]:
        cv.p(sx, sy0, c("cedar", 6))
        cv.p(sx, sy0 + 1, c("cedar", 5))
        cv.p(sx, sy0 + 2, c("cedar", 4))
    # Soy sauce cup + brush (left-front) & ladle handle (right-front)
    cv.rect(19, 14, 21, 15, c("kuro", 1))
    cv.p(20, 14, c("cha", 2))
    cv.p(29, 14, c("steel", 6))
    cv.p(30, 15, c("steel", 5))

    # Delicate rising steam pixels above tteokbokki & odeng pot
    for sx, sy, col in [
        (8, 2, c("coolwhite", 4)),
        (9, 1, c("coolwhite", 5)),
        (13, 3, c("coolwhite", 4)),
        (21, 1, c("coolwhite", 5)),
        (22, 0, c("white", 6)),
        (25, 2, c("coolwhite", 4)),
        (27, 1, c("coolwhite", 5)),
    ]:
        cv.p(sx, sy, col)

    # --- RIGHT: Slanted Glass Showcase of Golden Twigim & Sundae (x=32..45, y=3..15) ---
    # Raised slanted glass sneeze-guard frame (breaks boxy top line!)
    cv.rect(32, 4, 45, 14, c("steel", 2))
    cv.hline(33, 44, 3, c("glass", 5))
    cv.p(32, 4, c("steel", 5))
    cv.p(45, 4, c("steel", 3))
    cv.vline(32, 4, 14, c("steel", 4))
    cv.vline(45, 4, 14, c("steel", 1))
    # Upper tempura tray (y=5..9): crisp white liner + golden squid/shrimp/gim-mari twigim
    cv.rect(33, 5, 44, 9, c("white", 4))
    for tx, ty in [(34, 6), (35, 6), (36, 7), (38, 6), (39, 7), (41, 6), (42, 7), (43, 6)]:
        cv.p(tx, ty, c("yellow", 4))
    for tx, ty in [(34, 7), (37, 6), (39, 6), (42, 6), (35, 8), (40, 8), (43, 8)]:
        cv.p(tx, ty, c("orange", 4))
    for tx, ty in [(35, 5), (38, 5), (41, 5)]:
        cv.p(tx, ty, c("yellow", 5))
    # Seaweed roll (gim-mari) dark centers
    cv.p(36, 8, c("kuro", 1))
    cv.p(37, 8, c("kuro", 2))
    cv.p(41, 7, c("kuro", 1))
    # Tray divider
    cv.hline(33, 44, 9, c("steel", 4))
    # Lower sundae (blood sausage) tray (y=10..13)
    cv.rect(33, 10, 44, 13, c("steel", 3))
    for sx, sy in [(34, 11), (35, 11), (36, 12), (37, 11), (38, 12), (39, 11), (35, 13), (37, 13)]:
        cv.p(sx, sy, c("cha", 1))
    for sx, sy in [(34, 12), (36, 11), (38, 11), (39, 12)]:
        cv.p(sx, sy, c("cha", 3))
    # Sliced liver/lung & rice-noodle speckle + silver tongs
    cv.p(40, 11, c("cha", 4))
    cv.p(41, 12, c("cha", 3))
    cv.p(41, 11, c("stone", 3))
    cv.p(43, 12, c("steel", 6))
    cv.p(43, 13, c("steel", 5))
    cv.p(42, 13, c("steel", 5))
    # Diagonal glass sneeze-guard glint
    cv.p(34, 4, c("white", 6))
    cv.p(35, 5, c("glass", 6))
    cv.p(43, 4, c("glass", 6))
    cv.hline(32, 45, 14, c("steel", 5))
    cv.hline(33, 44, 15, c("kuro", 2))

    # --- FRONT FASCIA: Warm Orange-and-Cream Bunsik Tile Front (y=18..28) ---
    cv.hline(1, 46, 18, c("orange", 0))  # Deep overhang shadow
    # Warm retro orange header band (y=19..20) + red accent pinstripe (y=21)
    for x in range(1, 47):
        is_grout = (x % 4 == 0)
        cv.p(x, 19, c("orange", 3 if is_grout else 4))
        cv.p(x, 20, c("orange", 2 if is_grout else 5))
        cv.p(x, 21, c("red", 2 if is_grout else 3))
    cv.vline(1, 19, 21, c("orange", 1))
    cv.vline(46, 19, 21, c("orange", 0))

    # Glazed cream ceramic tiles (y=22..27) with warm bottom-right shading
    for y in range(22, 28):
        for x in range(1, 47):
            if x in (1, 46):
                cv.p(x, y, c("cream", 1 if x == 1 else 0))
                continue
            grout = (x % 4 == 0) or (y == 25)
            if grout:
                cv.p(x, y, c("cream", 3 if x < 26 else 2))
            else:
                shade = 6 if (y <= 23 and x < 20) else (5 if (x + y < 56) else 4)
                cv.p(x, y, c("cream", shade))

    # Retro Korean menu sign plaque in center (x=17..30, y=21..26)
    cv.rect(17, 21, 30, 26, c("red", 2))
    cv.rect(18, 22, 29, 25, c("white", 6))
    cv.hline(18, 29, 22, c("red", 4))
    # 3 colorful menu price strips (tteokbokki / odeng / twigim)
    cv.hline(19, 21, 23, c("red", 4))
    cv.hline(23, 25, 23, c("straw", 4))
    cv.hline(27, 28, 23, c("orange", 4))
    for mx in (19, 20, 23, 24, 27, 28):
        cv.p(mx, 24, c("kuro", 2))
        cv.p(mx, 25, c("white", 4))

    # Bottom counter trim molding (y=28)
    cv.hline(1, 46, 28, c("wood", 1))
    cv.p(1, 28, c("transparent" if False else "wood", 0))
    cv.clear(1, 28)
    cv.clear(46, 28)

    return cv.im


# ---------------------------------------------------------------------------
# 2. kr-kimbap-self-bar.png (48x32, 3x2 tiles, wall)
# ---------------------------------------------------------------------------
def build_kimbap_self_bar(pal: PalMap) -> Image.Image:
    cv = Canvas(48, 32, pal)
    c = cv.c

    # Ground shadows & recessed feet/plinths
    cv.hline(2, 45, 31, c("pavement", 0))
    # Left stainless prep table legs + dark under-shadow
    cv.rect(3, 29, 25, 30, c("kuro", 0))
    cv.rect(2, 29, 4, 30, c("steel", 2))
    cv.p(2, 29, c("steel", 4))
    cv.rect(24, 29, 26, 30, c("steel", 2))
    cv.p(24, 29, c("steel", 4))
    # Right self-bar recessed wood kickplate
    cv.rect(29, 29, 45, 30, c("wood", 0))
    cv.hline(30, 44, 29, c("wood", 1))

    # =========================================================================
    # LEFT ZONE (x=1..27): Kimbap Rolling Prep Station & Commercial Rice Warmer
    # =========================================================================
    # Back stainless riser shelf (x=10..27, y=5..8)
    cv.rect(10, 5, 27, 8, c("steel", 3))
    cv.hline(10, 27, 5, c("steel", 5))
    cv.vline(27, 5, 8, c("steel", 1))
    # Sesame oil bottle, toasted sesame jar & bamboo rolling mat on riser
    cv.rect(12, 3, 13, 5, c("cream", 5))
    cv.hline(12, 13, 2, c("red", 4))  # sesame shaker cap
    cv.rect(15, 3, 16, 5, c("yellow", 4))
    cv.p(15, 2, c("orange", 4))  # sesame oil bottle
    cv.rect(19, 3, 25, 5, c("straw", 4))  # bamboo kimbap mat
    cv.hline(19, 25, 3, c("straw", 5))
    cv.hline(19, 25, 5, c("straw", 2))
    cv.vline(21, 3, 5, c("straw", 3))
    cv.vline(23, 3, 5, c("straw", 3))

    # Stainless prep deck (x=1..27, y=8..17)
    for y in range(8, 18):
        for x in range(1, 28):
            cv.p(x, y, c("steel", 4 if (x + y < 24) else 3))
    cv.clear(1, 8)
    cv.vline(1, 9, 16, c("steel", 5))
    cv.hline(1, 27, 16, c("steel", 6))
    cv.hline(1, 27, 17, c("steel", 2))
    cv.p(1, 17, c("steel", 1))

    # Large Commercial Round Rice Warmer (x=2..10, y=2..11)
    # Domed silver lid (y=2..4)
    cv.hline(4, 8, 2, c("steel", 5))
    cv.p(6, 1, c("kuro", 1))  # lid knob
    cv.hline(3, 9, 3, c("steel", 6))
    cv.p(8, 3, c("steel", 4))
    cv.p(9, 3, c("steel", 3))
    cv.hline(2, 10, 4, c("steel", 3))
    # Cylindrical enamel/stainless body (y=5..11)
    for y in range(5, 11):
        cv.p(2, y, c("cream", 2))
        cv.p(3, y, c("cream", 4))
        cv.p(4, y, c("white", 6))  # cylindrical specular highlight
        cv.p(5, y, c("cream", 6))
        cv.p(6, y, c("cream", 5))
        cv.p(7, y, c("cream", 4))
        cv.p(8, y, c("cream", 3))
        cv.p(9, y, c("cream", 2))
        cv.p(10, y, c("cream", 1))
    cv.hline(3, 9, 11, c("steel", 2))
    # Side black handles & warm front indicator panel
    cv.p(1, 6, c("kuro", 1))
    cv.p(1, 7, c("kuro", 2))
    cv.p(11, 6, c("kuro", 1))
    cv.rect(5, 7, 7, 9, c("kuro", 1))
    cv.p(5, 8, c("orange", 4))
    cv.p(7, 8, c("green", 4))

    # 4 Colorful Kimbap Ingredient GN Pans (x=11..26, y=6..10)
    cv.rect(11, 6, 26, 10, c("steel", 1))
    # Spinach (green), Egg (yellow), Carrot (orange), Ham/Crab (pink/red)
    pans = [
        (12, 14, c("foliage", 4), c("foliage", 5), c("foliage", 2)),
        (16, 18, c("yellow", 4), c("yellow", 5), c("yellow", 2)),
        (20, 22, c("orange", 4), c("orange", 5), c("orange", 2)),
        (24, 25, c("pink", 3), c("pink", 4), c("red", 3)),
    ]
    for px0, px1, mid, hi, lo in pans:
        cv.rect(px0, 7, px1, 9, mid)
        cv.p(px0, 7, hi)
        cv.p(px1, 9, lo)
    for vx in (15, 19, 23):
        cv.vline(vx, 6, 10, c("steel", 4))

    # Wooden Cutting Board with Rolled Kimbap Logs & Sliced Rounds (x=3..24, y=11..15)
    cv.rect(3, 11, 22, 14, c("cedar", 5))
    cv.hline(3, 22, 11, c("cedar", 6))
    cv.hline(3, 22, 15, c("cedar", 2))
    cv.vline(22, 11, 15, c("cedar", 3))
    # Kimbap Roll 1 (x=5..12, y=12) + cross-section end
    cv.hline(5, 11, 12, c("kuro", 1))
    cv.p(7, 12, c("kuro", 3))
    cv.p(10, 12, c("kuro", 3))
    cv.p(12, 12, c("white", 6))
    cv.p(13, 12, c("orange", 4))
    # Kimbap Roll 2 (x=5..11, y=14) + cross-section end
    cv.hline(5, 10, 14, c("kuro", 0))
    cv.p(6, 14, c("kuro", 2))
    cv.p(9, 14, c("kuro", 2))
    cv.p(11, 14, c("white", 6))
    cv.p(12, 14, c("yellow", 5))
    # Sliced colorful kimbap pinwheels (x=15..19, y=12..14)
    for kx, ky, center in [(15, 12, c("red", 4)), (17, 13, c("green", 4)), (19, 12, c("yellow", 5))]:
        cv.rect(kx, ky, kx + 1, ky + 1, c("white", 6))
        cv.p(kx, ky, center)
        cv.p(kx + 1, ky + 1, c("kuro", 1))
    # Stainless chef knife next to board (x=24..25, y=11..15)
    cv.vline(24, 11, 13, c("steel", 6))
    cv.vline(25, 11, 13, c("steel", 4))
    cv.vline(24, 14, 15, c("kuro", 1))

    # Lower Stainless Sliding-Door Prep Cabinet (x=1..27, y=18..28)
    cv.hline(1, 27, 18, c("steel", 0))
    cv.rect(1, 19, 27, 28, c("steel", 2))
    cv.vline(1, 19, 28, c("steel", 1))
    cv.vline(27, 19, 28, c("steel", 0))
    # Two recessed sliding doors
    for dx0, dx1 in [(3, 13), (14, 25)]:
        cv.rect(dx0, 20, dx1, 27, c("steel", 3))
        cv.hline(dx0, dx1, 20, c("steel", 1))
        cv.vline(dx0, 20, 27, c("steel", 4))
        # Diagonal metallic sheen
        cv.p(dx0 + 2, 22, c("steel", 5))
        cv.p(dx0 + 3, 23, c("steel", 5))
        cv.p(dx0 + 4, 24, c("steel", 4))
    # Vertical recessed door handles
    cv.vline(12, 22, 25, c("steel", 1))
    cv.vline(11, 22, 25, c("steel", 5))
    cv.vline(16, 22, 25, c("steel", 1))
    cv.vline(17, 22, 25, c("steel", 5))
    cv.hline(2, 26, 28, c("steel", 1))

    # =========================================================================
    # RIGHT ZONE (x=28..46): Self-Serve Broth Urn, Stacked Cups & Danmuji Bar
    # =========================================================================
    # Self-bar countertop (x=28..46, y=9..17)
    for y in range(9, 18):
        for x in range(28, 47):
            cv.p(x, y, c("cream", 5 if (x + y < 50) else 4))
    cv.clear(46, 9)
    cv.vline(28, 9, 28, c("wood", 1))
    cv.vline(46, 10, 16, c("cream", 2))
    cv.hline(28, 46, 16, c("cream", 6))
    cv.hline(28, 46, 17, c("cedar", 3))
    cv.p(46, 17, c("wood", 1))

    # Small red "셀프 (SELF)" sign plaque behind cups (x=29..35, y=1..4)
    cv.rect(29, 1, 35, 3, c("red", 3))
    cv.hline(30, 34, 2, c("white", 6))
    cv.p(32, 2, c("red", 3))

    # Two Stacks of Beige Melamine Broth Cups (x=29..34, y=4..9)
    for sx, top_y in [(29, 4), (32, 5)]:
        for y in range(top_y, 10):
            ridge = ((y - top_y) % 2 == 0)
            cv.p(sx, y, c("kinari", 4 if ridge else 3))
            cv.p(sx + 1, y, c("cream", 6 if ridge else 5))
            cv.p(sx + 2, y, c("kinari", 2 if ridge else 1))
        cv.hline(sx, sx + 2, top_y, c("cream", 6))

    # Yellow Danmuji & Red Kimchi Self-Serve Tubs (x=29..35, y=10..15)
    cv.rect(29, 10, 35, 15, c("steel", 2))
    # Yellow danmuji tub (x=29..31)
    cv.rect(29, 11, 31, 14, c("yellow", 4))
    cv.p(30, 11, c("yellow", 5))
    cv.p(30, 12, c("yellow", 5))
    cv.p(31, 14, c("yellow", 2))
    # Red kimchi tub (x=33..35)
    cv.vline(32, 10, 15, c("steel", 4))
    cv.rect(33, 11, 35, 14, c("red", 3))
    cv.p(33, 11, c("red", 5))
    cv.p(34, 12, c("orange", 4))
    cv.p(34, 13, c("red", 4))
    # Mini tongs + clear flip-lid edge
    cv.hline(29, 35, 10, c("glass", 5))
    cv.p(32, 14, c("steel", 6))
    cv.p(32, 15, c("steel", 5))

    # Tall Cylindrical Stainless Hot Udon-Broth Urn (x=36..45, y=1..16)
    # Lid knob & domed stainless lid
    cv.rect(40, 1, 41, 1, c("kuro", 1))
    cv.hline(38, 43, 2, c("steel", 5))
    cv.hline(37, 44, 3, c("steel", 6))
    cv.p(43, 3, c("steel", 4))
    cv.p(44, 3, c("steel", 2))
    # Cylindrical body (x=37..44, y=4..14) with 6-shade metallic specular column
    barrel_cols = [
        c("steel", 1),
        c("steel", 4),
        c("steel", 6),
        c("white", 6),
        c("steel", 5),
        c("steel", 3),
        c("steel", 2),
        c("steel", 0),
    ]
    for y in range(4, 14):
        for dx, col in enumerate(barrel_cols):
            cv.p(37 + dx, y, col)
    cv.hline(37, 44, 4, c("steel", 2))
    cv.hline(37, 44, 14, c("kuro", 1))
    # Black side handles (protruding silhouette!)
    cv.p(36, 6, c("kuro", 1))
    cv.p(36, 7, c("kuro", 2))
    cv.p(46, 6, c("kuro", 1))
    cv.p(46, 7, c("kuro", 0))
    # Red "HOT" badge & front spigot tap + drip tray
    cv.rect(39, 6, 42, 7, c("red", 4))
    cv.p(40, 6, c("white", 6))
    cv.p(40, 10, c("red", 4))  # hot faucet lever
    cv.vline(40, 11, 12, c("kuro", 1))
    cv.p(41, 11, c("steel", 4))
    # Drip tray grate at y=15
    cv.rect(37, 15, 44, 15, c("kuro", 1))
    for gx in (38, 40, 42, 44):
        cv.p(gx, 15, c("steel", 4))

    # Lower Warm Cedar Wood Cabinet with Open Tray/Napkin Cubby (x=28..46, y=18..28)
    cv.hline(28, 46, 18, c("wood", 0))
    cv.rect(28, 19, 46, 28, c("cedar", 3))
    cv.vline(28, 19, 28, c("cedar", 4))
    cv.vline(46, 19, 28, c("wood", 0))
    cv.hline(28, 46, 28, c("wood", 1))
    # Recessed dark open cubby (x=30..44, y=20..26)
    cv.rect(30, 20, 44, 26, c("kuro", 0))
    cv.hline(30, 44, 26, c("wood", 2))
    # Stacked green bunsik trays (left) + white napkin dispenser & extra cups (right)
    cv.hline(31, 36, 23, c("midori", 5))
    cv.hline(31, 36, 24, c("midori", 3))
    cv.hline(31, 36, 25, c("midori", 4))
    cv.rect(38, 22, 41, 25, c("white", 5))
    cv.hline(38, 41, 22, c("white", 6))
    cv.p(39, 21, c("white", 6))  # popped tissue sheet
    cv.p(40, 21, c("coolwhite", 4))
    cv.vline(43, 22, 25, c("cream", 4))

    return cv.im


# ---------------------------------------------------------------------------
# 3. kr-gukbap-table.png (32x32, 2x2 tiles, floor)
# ---------------------------------------------------------------------------
def build_gukbap_table(pal: PalMap) -> Image.Image:
    cv = Canvas(32, 32, pal)
    c = cv.c

    # --- Tucked Wooden Stools (Left x=1..5, Right x=26..30, y=14..26) ---
    # Left stool
    cv.hline(1, 5, 26, c("pavement", 0))
    cv.rect(1, 14, 5, 17, c("floorwood", 4))
    cv.hline(1, 4, 14, c("floorwood", 5))
    cv.vline(4, 14, 17, c("wood", 2))  # table shadow cast onto tucked half
    cv.vline(5, 14, 17, c("wood", 1))
    cv.clear(1, 14)
    cv.hline(1, 5, 18, c("wood", 2))
    cv.vline(1, 19, 25, c("wood", 2))
    cv.vline(2, 19, 25, c("wood", 3))
    cv.vline(4, 19, 24, c("wood", 1))
    cv.hline(2, 4, 22, c("wood", 1))

    # Right stool
    cv.hline(26, 30, 26, c("pavement", 0))
    cv.rect(26, 14, 30, 17, c("floorwood", 3))
    cv.hline(27, 29, 14, c("floorwood", 4))
    cv.vline(26, 14, 17, c("wood", 1))  # tucked shadow
    cv.vline(27, 14, 17, c("wood", 2))
    cv.clear(30, 14)
    cv.hline(26, 30, 18, c("wood", 1))
    cv.vline(27, 19, 24, c("wood", 1))
    cv.vline(29, 19, 25, c("wood", 2))
    cv.vline(30, 19, 25, c("wood", 0))
    cv.hline(27, 29, 22, c("wood", 1))

    # --- Open Table Legs & Stretcher Bar (y=20..31) ---
    # Ground contact shadows ONLY under table feet (open air in center!)
    cv.hline(5, 9, 31, c("pavement", 0))
    cv.hline(22, 26, 31, c("pavement", 0))
    # Back inner legs (shorter in 3/4 depth)
    cv.rect(8, 21, 9, 26, c("wood", 1))
    cv.rect(22, 21, 23, 26, c("wood", 0))
    cv.hline(9, 22, 24, c("wood", 1))  # under-table wood stretcher rail
    # Front-left wooden leg (x=5..7, y=20..30)
    cv.vline(5, 20, 30, c("wood", 1))
    cv.vline(6, 20, 30, c("cedar", 4))
    cv.vline(7, 20, 30, c("wood", 2))
    cv.hline(5, 7, 30, c("wood", 0))
    # Front-right wooden leg (x=24..26, y=20..30)
    cv.vline(24, 20, 30, c("wood", 2))
    cv.vline(25, 20, 30, c("cedar", 3))
    cv.vline(26, 20, 30, c("wood", 0))
    cv.hline(24, 26, 30, c("wood", 0))

    # --- Warm Planked Cedar 3/4 Tabletop (x=4..27, y=6..20) ---
    for y in range(6, 18):
        for x in range(4, 28):
            if y in (9, 13):
                shade = 3  # horizontal wood plank seam
            elif x + y < 22:
                shade = 6
            elif x + y < 32:
                shade = 5
            else:
                shade = 4
            cv.p(x, y, c("cedar", shade))
    # Subtle wood grain flecks
    for gx, gy in [(8, 7), (19, 8), (11, 11), (23, 12), (7, 16), (20, 15)]:
        cv.p(gx, gy, c("floorwood", 4))
    # Rounded organic corners & bevels
    cv.clear(4, 6)
    cv.clear(27, 6)
    cv.clear(4, 17)
    cv.clear(27, 17)
    cv.hline(5, 26, 6, c("cedar", 6))
    cv.vline(4, 7, 16, c("cedar", 6))
    cv.vline(27, 7, 16, c("cedar", 3))
    # Tabletop front thickness & recessed apron (y=18..20)
    cv.hline(5, 26, 17, c("cedar", 5))
    cv.hline(4, 27, 18, c("cedar", 2))
    cv.clear(4, 18)
    cv.clear(27, 18)
    cv.hline(5, 26, 19, c("wood", 2))
    cv.hline(5, 26, 20, c("wood", 0))

    # --- Back-Center Red Onggi Kkakdugi Jar (x=13..17, y=4..9, protrudes above top!) ---
    cv.rect(14, 5, 16, 8, c("brick", 3))
    cv.vline(13, 6, 8, c("brick", 4))
    cv.vline(17, 6, 8, c("brick", 1))
    cv.hline(14, 16, 9, c("brick", 1))
    cv.hline(14, 16, 5, c("red", 3))  # glazed red lid
    cv.p(15, 4, c("red", 4))  # lid knob
    cv.p(14, 6, c("orange", 5))  # glazed pot highlight

    # Two Lidded Stainless Rice Bowls (공기밥, x=8..10 & x=20..22, y=6..8)
    for rx in (8, 20):
        cv.rect(rx, 6, rx + 2, 8, c("steel", 4))
        cv.p(rx, 6, c("steel", 6))
        cv.p(rx + 1, 6, c("white", 6))
        cv.p(rx + 2, 8, c("steel", 1))

    # --- TWO BUBBLING BLACK EARTHEN TTUKBAEGI BOWLS (Left x=6..12, Right x=19..25) ---
    for bx in (6, 19):
        # Dark heat-proof trivet base shadow
        cv.hline(bx, bx + 6, 15, c("wood", 1))
        cv.hline(bx + 1, bx + 5, 15, c("kuro", 0))
        # Rounded black clay pot silhouette (7x6, corners cut)
        cv.rect(bx + 1, 9, bx + 5, 14, c("kuro", 1))
        cv.vline(bx, 10, 13, c("kuro", 2))
        cv.vline(bx + 6, 10, 13, c("kuro", 0))
        # Glazed black clay lip highlights
        cv.p(bx + 1, 9, c("kuro", 5))
        cv.p(bx + 2, 9, c("kuro", 4))
        cv.p(bx, 10, c("kuro", 4))
        cv.hline(bx + 1, bx + 5, 14, c("kuro", 2))
        # Fiery boiling red-amber gukbap broth inside (bx+1..bx+5, y=10..13)
        cv.rect(bx + 1, 10, bx + 5, 13, c("red", 3))
        cv.p(bx + 2, 10, c("red", 4))
        cv.p(bx + 4, 11, c("red", 4))
        cv.p(bx + 2, 12, c("orange", 4))
        cv.p(bx + 3, 11, c("orange", 5))
        # Boiling white bone-broth foam & chopped green scallions
        cv.p(bx + 3, 10, c("white", 6))
        cv.p(bx + 1, 11, c("coolwhite", 5))
        cv.p(bx + 4, 12, c("green", 4))
        cv.p(bx + 2, 11, c("green", 5))

    # Delicate rising steam wisps above both ttukbaegi bowls (y=2..5)
    for sx, sy, col in [
        (8, 4, c("coolwhite", 4)),
        (9, 2, c("coolwhite", 5)),
        (10, 3, c("white", 5)),
        (21, 3, c("coolwhite", 5)),
        (22, 2, c("white", 5)),
        (23, 4, c("coolwhite", 4)),
    ]:
        cv.p(sx, sy, col)

    # Small Kkakdugi Dish & Green Chili/Ssamjang Saucer in center (y=10..12)
    cv.rect(14, 10, 15, 11, c("white", 5))
    cv.p(14, 10, c("red", 4))
    cv.p(15, 11, c("orange", 4))
    cv.rect(16, 11, 17, 12, c("white", 4))
    cv.p(16, 11, c("green", 4))
    cv.p(17, 11, c("orange", 3))

    # Brushed Stainless Chopstick/Spoon Box (수저통, x=13..17, y=14..16) + Spoons
    cv.rect(13, 14, 17, 16, c("steel", 4))
    cv.hline(13, 17, 14, c("steel", 6))
    cv.hline(13, 17, 16, c("steel", 2))
    cv.p(15, 14, c("white", 6))
    # Silver spoons next to bowls
    cv.vline(5, 12, 14, c("steel", 5))
    cv.vline(26, 12, 14, c("steel", 5))

    return cv.im


# ---------------------------------------------------------------------------
# 4. kr-cono-booth.png (32x48, 2x3 tiles, floor)
# ---------------------------------------------------------------------------
def build_cono_booth(pal: PalMap) -> Image.Image:
    cv = Canvas(32, 48, pal)
    c = cv.c

    # Ground contact shadow & stepped steel/dark booth threshold (y=45..47)
    cv.hline(2, 29, 47, c("pavement", 0))
    cv.rect(1, 45, 30, 46, c("kuro", 1))
    cv.hline(2, 29, 45, c("kuro", 3))
    cv.hline(5, 18, 45, c("steel", 4))  # stainless door sill plate
    cv.p(1, 46, c("kuro", 0))
    cv.p(30, 46, c("kuro", 0))

    # --- Rooftop Acoustic Exhaust Box & 3/4 Roof Header (y=1..8) ---
    cv.rect(9, 1, 22, 3, c("steel", 3))
    cv.hline(10, 21, 1, c("steel", 5))
    cv.clear(9, 1)
    cv.clear(22, 1)
    for vx in (11, 13, 15, 17, 19):
        cv.p(vx, 2, c("kuro", 1))
    # 3/4 Booth Roof Deck (y=3..7)
    cv.hline(4, 27, 3, c("kuro", 5))
    cv.rect(3, 4, 28, 5, c("kuro", 4))
    cv.rect(2, 6, 29, 8, c("kuro", 2))
    cv.hline(3, 28, 4, c("kuro", 5))
    cv.hline(2, 29, 8, c("kuro", 0))

    # Neon Booth Header Badge ("♪ COIN 07", x=8..23, y=5..8)
    cv.rect(8, 5, 23, 8, c("navy", 0))
    cv.hline(8, 23, 5, c("kuro", 4))
    cv.p(10, 6, c("pink", 5))
    cv.p(10, 7, c("pink", 4))
    cv.p(11, 6, c("pink", 4))
    for nx, col in [(13, c("teal", 5)), (15, c("white", 6)), (17, c("teal", 4)), (20, c("pink", 5)), (21, c("pink", 4))]:
        cv.p(nx, 6, col)
        cv.p(nx, 7, c("teal", 3) if nx < 19 else c("pink", 3))

    # --- Interior Acoustic Wall & Dark Carpeted Booth Floor (x=4..27, y=9..44) ---
    for y in range(9, 26):
        for x in range(4, 28):
            quilted = ((x + y) % 4 == 0)
            cv.p(x, y, c("navy", 1 if quilted else 0))
    for y in range(26, 44):
        for x in range(4, 28):
            tile_pat = ((x // 2 + y // 2) % 2 == 0)
            cv.p(x, y, c("pavement", 1 if tile_pat else 0))

    # --- Big Wall-Mounted Lyric Monitor ("99점", x=5..20, y=10..20) ---
    cv.rect(5, 10, 20, 20, c("kuro", 0))
    cv.hline(5, 20, 10, c("kuro", 3))
    cv.rect(6, 11, 19, 19, c("navy", 1))
    cv.rect(7, 12, 18, 17, c("blue", 0))
    # Festive stage confetti pixels
    cv.p(15, 12, c("teal", 4))
    cv.p(18, 15, c("pink", 4))
    # Big "99" Karaoke Score (3x5 crisp digits!) + Pink "점" sparkle
    cv.glyph_3x5("9", 7, 12, c("yellow", 5), c("orange", 4))
    cv.glyph_3x5("9", 11, 12, c("yellow", 5), c("orange", 4))
    # Korean "점" / star emblem at x=15..17, y=13..16
    cv.hline(15, 17, 13, c("pink", 5))
    cv.p(16, 14, c("pink", 4))
    cv.rect(15, 15, 17, 16, c("white", 6))
    cv.p(16, 15, c("pink", 3))
    # Highlighted cyan/white lyric progress bar at y=18
    cv.hline(7, 13, 18, c("teal", 5))
    cv.hline(14, 18, 18, c("white", 6))

    # --- Side Neon TJ Karaoke Accompaniment Rack + Coin Acceptor (x=21..27, y=10..27) ---
    cv.rect(21, 10, 27, 27, c("kuro", 0))
    cv.vline(21, 10, 27, c("kuro", 2))
    # Upper TJ accompaniment amp unit (y=11..16)
    cv.rect(22, 11, 26, 16, c("kuro", 1))
    cv.hline(22, 25, 12, c("teal", 5))  # neon cyan VFD screen
    cv.hline(22, 24, 13, c("teal", 3))
    cv.p(26, 13, c("steel", 5))  # silver jog wheel
    cv.p(22, 15, c("pink", 5))  # neon pink buttons
    cv.p(23, 15, c("pink", 4))
    cv.p(25, 15, c("blue", 4))
    # Coin slot acceptor module (y=18..25)
    cv.rect(22, 18, 26, 24, c("steel", 3))
    cv.hline(22, 26, 18, c("steel", 5))
    cv.hline(23, 25, 19, c("red", 4))  # glowing red "1000" LED readout
    cv.vline(23, 21, 22, c("kuro", 0))  # coin slot
    cv.p(25, 21, c("yellow", 5))  # glowing coin return button
    cv.rect(23, 23, 25, 23, c("kuro", 1))

    # --- Plush Crimson Velvet Mini Loveseat (x=4..19, y=24..36) ---
    # Tufted 2-cushion backrest (y=24..29)
    cv.rect(4, 24, 18, 29, c("red", 3))
    cv.hline(5, 17, 24, c("red", 5))
    cv.hline(4, 18, 25, c("red", 4))
    cv.vline(11, 24, 29, c("red", 1))  # center cushion seam
    cv.p(8, 27, c("red", 1))  # left tuft dimple
    cv.p(15, 27, c("red", 1))  # right tuft dimple
    cv.hline(4, 18, 29, c("red", 1))
    # Plump seat cushion (y=30..33) + side armrest + front base (y=34..36)
    cv.rect(4, 30, 17, 33, c("red", 4))
    cv.hline(5, 16, 30, c("red", 5))
    cv.vline(11, 30, 33, c("red", 2))
    cv.rect(18, 27, 19, 35, c("red", 2))  # plush right armrest
    cv.p(18, 27, c("red", 4))
    cv.rect(4, 34, 18, 35, c("red", 1))
    cv.hline(4, 19, 36, c("maple", 0))

    # Corner Shelf with Yellow Tambourine & Songbook Remote (x=21..26, y=29..35)
    cv.rect(21, 31, 26, 32, c("kuro", 2))
    cv.hline(21, 26, 31, c("glass", 4))
    # Yellow star tambourine
    cv.rect(22, 28, 24, 30, c("yellow", 4))
    cv.p(23, 28, c("yellow", 5))
    cv.p(23, 29, c("kuro", 1))
    cv.p(25, 29, c("steel", 6))
    # Neon floor bounce glow near rack
    cv.p(22, 38, c("pink", 1))
    cv.p(23, 39, c("navy", 2))

    # --- Chrome Standing Microphone in Center (x=14..18, y=21..42) ---
    # Silver mesh mic head tilted toward singer
    cv.p(15, 21, c("white", 6))
    cv.p(16, 21, c("steel", 5))
    cv.p(15, 22, c("steel", 6))
    cv.p(16, 22, c("steel", 4))
    cv.p(16, 23, c("pink", 4))  # neon mic ID ring
    # Slender chrome stand shaft
    for y in range(24, 40):
        cv.p(16, y, c("steel", 6 if (y % 3 != 0) else 4))
    cv.p(16, 30, c("kuro", 1))  # height adjustment clutch
    # Round weighted chrome floor base (x=14..18, y=40..42)
    cv.hline(15, 17, 40, c("steel", 5))
    cv.hline(14, 18, 41, c("steel", 3))
    cv.p(15, 41, c("white", 6))
    cv.hline(14, 18, 42, c("kuro", 0))

    # --- Front Dark-Framed Glass Door & Specular Glints (x=2..29, y=9..44) ---
    # Left & right structural aluminum pillars
    cv.vline(2, 6, 44, c("kuro", 3))
    cv.vline(3, 9, 44, c("kuro", 1))
    cv.vline(28, 9, 44, c("kuro", 1))
    cv.vline(29, 6, 44, c("kuro", 0))
    # Subtle glass inner border & central door mullion at x=19
    cv.vline(4, 9, 43, c("glass", 2))
    cv.vline(27, 9, 43, c("glass", 1))
    cv.hline(4, 27, 9, c("kuro", 1))
    cv.hline(4, 27, 44, c("kuro", 2))
    cv.vline(20, 9, 44, c("kuro", 2))
    # Chrome vertical door handle on glass door (x=18, y=27..31)
    cv.vline(18, 27, 31, c("steel", 6))
    cv.p(19, 27, c("steel", 3))
    cv.p(19, 31, c("steel", 3))
    # Crisp diagonal glass reflection streaks on quiet lower-left & lower-right glass zones
    for dx in range(4):
        cv.p(6 + dx, 41 - dx, c("glass", 5 if dx < 2 else 6))
        cv.p(7 + dx, 41 - dx, c("glass", 3))
    for dx in range(3):
        cv.p(23 + dx, 37 - dx, c("glass", 5))

    return cv.im


# ---------------------------------------------------------------------------
# 5. kr-billiard-table.png (48x32, 3x2 tiles, floor)
# ---------------------------------------------------------------------------
def build_billiard_table(pal: PalMap) -> Image.Image:
    cv = Canvas(48, 32, pal)
    c = cv.c

    # --- Two Heavy Recessed Pedestal Legs (x=7..15 & x=32..40, y=24..31) ---
    # Open center (x=16..31, y=25..31 is transparent for genuine table silhouette!)
    for lx in (7, 32):
        cv.hline(lx - 1, lx + 8, 31, c("pavement", 0))
        # Sculpted darkwood pedestal column (y=24..28)
        for y in range(24, 29):
            cv.p(lx + 1, y, c("darkwood", 1))
            cv.p(lx + 2, y, c("darkwood", 4))
            cv.p(lx + 3, y, c("darkwood", 3))
            cv.p(lx + 4, y, c("darkwood", 2))
            cv.p(lx + 5, y, c("darkwood", 1))
            cv.p(lx + 6, y, c("darkwood", 0))
        # Brushed steel wide leveler foot base (y=29..30)
        cv.rect(lx, 29, lx + 7, 30, c("steel", 2))
        cv.hline(lx + 1, lx + 4, 29, c("steel", 5))
        cv.p(lx + 7, 30, c("steel", 0))
    # Deep shadow right beneath center apron (y=24)
    cv.hline(14, 33, 24, c("darkwood", 0))

    # --- Sculpted Darkwood & Brushed Steel Table Apron (x=2..45, y=20..23) ---
    cv.hline(2, 45, 20, c("darkwood", 1))
    cv.rect(2, 21, 45, 22, c("darkwood", 3))
    cv.hline(4, 22, 21, c("darkwood", 4))
    cv.vline(2, 20, 22, c("darkwood", 2))
    cv.vline(45, 20, 22, c("darkwood", 0))
    # Metallic apron accent strips & gold manufacturer nameplate in center
    cv.hline(6, 17, 22, c("steel", 4))
    cv.hline(30, 41, 22, c("steel", 3))
    cv.rect(21, 21, 26, 22, c("yellow", 3))
    cv.hline(22, 25, 21, c("yellow", 5))
    cv.hline(3, 44, 23, c("darkwood", 0))

    # --- Wide Darkwood Carom Rails & Silver Corner Castings (x=1..46, y=3..19) ---
    for y in range(3, 20):
        for x in range(1, 47):
            if y <= 4 or x <= 3:
                cv.p(x, y, c("darkwood", 4))
            elif y >= 18 or x >= 44:
                cv.p(x, y, c("darkwood", 2))
            else:
                cv.p(x, y, c("darkwood", 3))
    cv.hline(5, 42, 3, c("wood", 5))
    cv.hline(5, 42, 17, c("darkwood", 5))
    cv.hline(4, 43, 19, c("darkwood", 1))

    # Brushed Silver Corner Caps (4 corners, organically rounded!)
    for cx0, cy0 in [(1, 3), (42, 3), (1, 16), (42, 16)]:
        for dy in range(4):
            for dx in range(5):
                shade = 5 if (dx + dy <= 2) else (4 if (dx + dy <= 4) else 2)
                cv.p(cx0 + dx, cy0 + dy, c("steel", shade))
        cv.p(cx0 + 1, cy0 + 1, c("white", 6))
    # Round the 4 outer corners cleanly
    for rx, ry in [
        (1, 3), (2, 3), (1, 4),
        (45, 3), (46, 3), (46, 4),
        (1, 18), (1, 19), (2, 19),
        (46, 18), (45, 19), (46, 19),
    ]:
        cv.clear(rx, ry)

    # Mother-of-pearl Carom Diamond Sights along all 4 rails
    for sx in (10, 16, 22, 28, 34, 39):
        cv.p(sx, 4, c("cream", 6))
        cv.p(sx, 18, c("cream", 6))
    for sy in (8, 11, 14):
        cv.p(2, sy, c("cream", 6))
        cv.p(45, sy, c("cream", 6))

    # --- Royal-Blue Pocketless Carom Cloth Bed (x=5..42, y=6..16) ---
    for y in range(6, 17):
        for x in range(5, 43):
            if x + y < 28:
                col = c("blue", 4) if ((x + y) % 2 == 0) else c("teal", 3)
            elif x + y < 44:
                col = c("blue", 3)
            else:
                col = c("blue", 2)
            cv.p(x, y, col)
    # Cushion rubber rail shadows (top & left dark, bottom & right lit nose!)
    cv.hline(5, 42, 6, c("navy", 1))
    cv.hline(6, 41, 7, c("blue", 1))
    cv.vline(5, 6, 16, c("navy", 1))
    cv.vline(6, 7, 15, c("blue", 1))
    cv.hline(6, 42, 16, c("blue", 4))
    cv.vline(42, 7, 16, c("blue", 4))

    # --- 4 Distinct Carom Balls (Red 1, Red 2, Yellow Cue, White Cue) ---
    # 1. Bright Red Ball at (12..13, 9..10)
    cv.p(12, 9, c("red", 5))
    cv.p(13, 9, c("red", 4))
    cv.p(12, 10, c("red", 3))
    cv.p(13, 10, c("red", 2))
    cv.p(14, 10, c("blue", 1))
    # 2. Deep Red / Spotted Object Ball at (19..20, 12..13)
    cv.p(19, 12, c("orange", 5))
    cv.p(20, 12, c("red", 4))
    cv.p(19, 13, c("red", 3))
    cv.p(20, 13, c("red", 1))
    cv.p(21, 13, c("blue", 1))
    # 3. Golden Yellow Cue Ball at (29..30, 8..9)
    cv.p(29, 8, c("white", 6))
    cv.p(30, 8, c("yellow", 5))
    cv.p(29, 9, c("yellow", 4))
    cv.p(30, 9, c("yellow", 3))
    cv.p(31, 9, c("blue", 1))
    # 4. Crisp White Cue Ball at (35..36, 12..13)
    cv.p(35, 12, c("white", 6))
    cv.p(36, 12, c("coolwhite", 5))
    cv.p(35, 13, c("coolwhite", 4))
    cv.p(36, 13, c("coolwhite", 2))
    cv.p(37, 13, c("blue", 1))

    # Blue Chalk Cube sitting on front rail (x=13..14, y=17..18)
    cv.p(13, 17, c("blue", 5))
    cv.p(14, 17, c("blue", 4))
    cv.p(13, 18, c("blue", 3))
    cv.p(14, 18, c("blue", 2))

    # Resting Wooden Tapered Cue Stick across right bed & front-right rail
    cue_pts = [
        (23, 11, c("blue", 5)),      # chalked leather tip
        (24, 11, c("white", 6)),     # white ferrule
        (25, 12, c("cream", 6)),     # maple shaft
        (26, 12, c("cream", 6)),
        (27, 13, c("cream", 5)),
        (28, 13, c("cedar", 6)),
        (29, 14, c("cedar", 6)),
        (30, 14, c("cedar", 5)),
        (31, 15, c("white", 5)),     # steel/ivory joint collar
        (32, 15, c("wood", 5)),      # darkwood butt
        (33, 16, c("wood", 4)),
        (34, 16, c("darkwood", 4)),
        (35, 17, c("darkwood", 3)),
        (36, 17, c("red", 3)),       # inlay wrap
        (37, 18, c("darkwood", 4)),
        (38, 18, c("darkwood", 3)),
        (39, 19, c("darkwood", 2)),
        (40, 19, c("kuro", 0)),      # rubber bumper protruding slightly over rail
    ]
    for qx, qy, qcol in cue_pts:
        cv.p(qx, qy, qcol)
        if qy <= 15:
            cv.p(qx, qy + 1, c("blue", 1))  # subtle cue shadow on cloth

    return cv.im


# ---------------------------------------------------------------------------
# 6. kr-billiard-rack-score.png (32x32, 2x2 tiles, wall)
# ---------------------------------------------------------------------------
def build_billiard_rack_score(pal: PalMap) -> Image.Image:
    cv = Canvas(32, 32, pal)
    c = cv.c

    # =========================================================================
    # LEFT PIECE (x=1..12, y=2..31): Wooden 5-Cue Wall/Floor Rack + Chalk Shelf
    # =========================================================================
    cv.hline(1, 12, 31, c("pavement", 0))
    # Sculpted top rack header (x=2..11, y=4..6)
    cv.hline(3, 10, 4, c("cedar", 5))
    cv.rect(2, 5, 11, 6, c("darkwood", 3))
    cv.hline(2, 11, 6, c("darkwood", 1))
    # Vertical side stiles (x=2 and x=11, y=6..27)
    cv.vline(2, 6, 27, c("darkwood", 3))
    cv.vline(11, 6, 27, c("darkwood", 1))
    # Middle blue-chalk shelf (x=2..11, y=16..17)
    cv.hline(2, 11, 16, c("cedar", 4))
    cv.hline(2, 11, 17, c("darkwood", 1))
    # Bottom 3/4 cue-butt trough base (x=1..12, y=27..30)
    cv.hline(1, 12, 27, c("cedar", 5))
    cv.rect(1, 28, 12, 30, c("darkwood", 2))
    cv.hline(2, 9, 28, c("darkwood", 4))
    cv.hline(1, 12, 30, c("darkwood", 0))

    # 5 Vertical Tapered Billiard Cues (x=3, 5, 7, 9, 10 -> spaced cleanly at 3,5,7,9 + 4th/5th!)
    # Wait: let's make rack x=1..12 with stiles at x=1 and x=12 so 5 cues sit evenly at x=3, 5, 7, 9, 11!
    cv.vline(1, 6, 27, c("darkwood", 3))
    cv.vline(12, 6, 27, c("darkwood", 0))
    cv.hline(2, 11, 4, c("cedar", 5))
    cv.rect(1, 5, 12, 6, c("darkwood", 3))
    cv.hline(1, 12, 6, c("darkwood", 1))
    cv.hline(1, 12, 16, c("cedar", 4))
    cv.hline(1, 12, 17, c("darkwood", 1))
    # Clear old stile lines inside rack interior so cues stand cleanly
    for y in range(7, 16):
        for x in range(2, 12):
            cv.clear(x, y)
    for y in range(18, 27):
        for x in range(2, 12):
            cv.clear(x, y)

    butt_styles = [
        (c("darkwood", 3), c("red", 3)),
        (c("wood", 4), c("navy", 2)),
        (c("darkwood", 2), c("yellow", 4)),
        (c("cedar", 3), c("maple", 3)),
        (c("darkwood", 4), c("teal", 3)),
    ]
    for idx, qx in enumerate((3, 5, 7, 9, 11)):
        top_y = 2 if (idx in (1, 2, 3)) else 3
        cv.p(qx, top_y, c("blue", 4))          # blue chalk tip
        cv.p(qx, top_y + 1, c("white", 6))     # ferrule
        for y in range(top_y + 2, 16):
            cv.p(qx, y, c("cream", 6 if y < 11 else 5))
        # Joint collar + decorative hardwood butt (y=18..26)
        b_main, b_inlay = butt_styles[idx]
        cv.p(qx, 18, c("steel", 5))
        for y in range(19, 26):
            cv.p(qx, y, b_inlay if y == 22 else b_main)
        cv.p(qx, 26, c("kuro", 0))

    # 3 Blue Chalk Cubes sitting on middle shelf (y=15, between cues at x=4, 6, 10)
    for chx in (4, 6, 10):
        cv.p(chx, 15, c("blue", 5))

    # =========================================================================
    # RIGHT PIECE (x=14..30, y=3..31): Touchscreen Digital Scoreboard ("200 : 180")
    # (x=13 is clean transparent air gap!)
    # =========================================================================
    # Weighted trapezoid floor base & kiosk column (y=20..31)
    cv.hline(16, 29, 31, c("pavement", 0))
    cv.rect(16, 28, 29, 30, c("steel", 2))
    cv.hline(17, 26, 28, c("steel", 5))
    cv.hline(16, 29, 30, c("kuro", 0))
    cv.clear(16, 28)
    cv.clear(29, 28)
    # Angled metallic kiosk stand column (x=20..25, y=20..27)
    for y in range(20, 28):
        cv.p(20, y, c("kuro", 1))
        cv.p(21, y, c("steel", 5))
        cv.p(22, y, c("steel", 4))
        cv.p(23, y, c("steel", 2))
        cv.p(24, y, c("kuro", 2))
        cv.p(25, y, c("kuro", 0))
    # Mid-height accessory shelf with score remote & drink/chalk (x=17..28, y=22..24)
    cv.hline(17, 28, 22, c("steel", 5))
    cv.hline(17, 28, 23, c("kuro", 2))
    cv.p(18, 21, c("orange", 4))  # wireless remote button
    cv.p(19, 21, c("kuro", 1))
    cv.p(26, 21, c("blue", 5))    # chalk cube
    cv.p(27, 21, c("white", 5))

    # Sleek Touchscreen Monitor Head (x=14..30, y=3..19)
    # Top sensor/camera nub
    cv.rect(21, 3, 24, 3, c("kuro", 2))
    cv.p(22, 3, c("teal", 5))
    # Monitor bezel (x=14..30, y=4..19)
    cv.rect(14, 4, 30, 19, c("kuro", 1))
    cv.clear(14, 4)
    cv.clear(30, 4)
    cv.hline(15, 29, 4, c("steel", 4))
    cv.vline(14, 5, 18, c("kuro", 3))
    cv.vline(30, 5, 18, c("kuro", 0))
    cv.hline(14, 30, 19, c("kuro", 0))

    # Digital Score Screen (x=15..29, y=5..18)
    cv.rect(15, 5, 29, 18, c("navy", 0))
    # Top inning/timer status bar (y=5)
    cv.hline(15, 29, 5, c("navy", 2))
    cv.p(16, 5, c("green", 4))
    cv.p(18, 5, c("white", 6))
    cv.p(27, 5, c("yellow", 4))
    cv.p(28, 5, c("teal", 4))

    # Player 1 Row (y=7..11): Yellow cue-ball icon + glowing gold/orange "200"
    cv.p(16, 8, c("yellow", 5))
    cv.p(16, 9, c("orange", 4))
    cv.glyph_3x5("2", 18, 7, c("yellow", 5), c("orange", 4))
    cv.glyph_3x5("0", 22, 7, c("yellow", 5), c("orange", 4))
    cv.glyph_3x5("0", 26, 7, c("yellow", 5), c("orange", 4))

    # Center separator & colon ":" indicator (y=12)
    cv.hline(15, 29, 12, c("navy", 1))
    cv.p(16, 11, c("white", 5))
    cv.p(16, 13, c("white", 5))

    # Player 2 Row (y=13..17): White cue-ball icon + glowing cyan "180"
    cv.p(16, 15, c("white", 6))
    cv.p(16, 16, c("coolwhite", 4))
    cv.glyph_3x5("1", 18, 13, c("glass", 6), c("teal", 4))
    cv.glyph_3x5("8", 22, 13, c("glass", 6), c("teal", 4))
    cv.glyph_3x5("0", 26, 13, c("glass", 6), c("teal", 4))

    return cv.im


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_ramps(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)

    builders = [
        ("kr-bunsik-counter.png", build_bunsik_counter),
        ("kr-kimbap-self-bar.png", build_kimbap_self_bar),
        ("kr-gukbap-table.png", build_gukbap_table),
        ("kr-cono-booth.png", build_cono_booth),
        ("kr-billiard-table.png", build_billiard_table),
        ("kr-billiard-rack-score.png", build_billiard_rack_score),
    ]

    print(f"{'Sprite':<28} {'Size':<8} {'Opaque':>7} {'Colors':>7} {'PV':>4} {'AV':>4} {'Black':>6} {'Status'}")
    print("-" * 80)
    failures = 0
    for filename, fn in builders:
        out_path = OUT_DIR / filename
        im = fn(pal)
        im.save(out_path, format="PNG")
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        if not rep.ok:
            failures += 1
        print(
            f"{filename:<28} {f'{rep.width}x{rep.height}':<8} "
            f"{rep.opaque_pixels:>7} {rep.unique_colors:>7} "
            f"{rep.palette_violations:>4} {rep.alpha_violations:>4} "
            f"{rep.pure_black_pixels:>6} {status}"
        )
    print("-" * 80)
    print(f"Summary: {len(builders) - failures}/{len(builders)} PASS")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
