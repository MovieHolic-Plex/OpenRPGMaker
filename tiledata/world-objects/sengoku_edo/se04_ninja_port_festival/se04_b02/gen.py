#!/usr/bin/env python3
"""1-Pass pixel-art generator for Sengoku/Edo batch se04_b02.

World: sengoku_edo / Category: se04_ninja_port_festival / Batch: se04_b02
Title: 남만 무역항·데지마 부두·서양 진귀품·대포 (10)
Palette: harness/object-gen-v2/palettes/sengoku-edo.json (100% locked, binary alpha, zero #000000)
Perspective: Strict 3/4 top-down RPG pixel art (clear top + front planes, top-left lighting)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
OBJGEN_SRC = OBJGEN_ROOT / "src"
for _p in (OBJGEN_SRC, OBJGEN_ROOT):
    if _p.exists() and str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "sengoku-edo.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int] | None) -> None:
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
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
# 1. se-w04-prt-ship (5x3 = 80x48, Class A)
# 붉은 돛·목재 갑판 주인선(무역선) 선미 구간
# Ornate Edo red-seal trade ship hull section with carved timber rail and furled crimson sail.
# ---------------------------------------------------------------------------
def make_prt_ship() -> Canvas:
    c = Canvas(5, 3)  # 80x48
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fwd = R["floorwood"]
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    whi = R["white"]
    crm = R["cream"]
    strw = R["straw"]
    stl = R["steel"]
    til = R["tile"]
    asp = R["asphalt"]

    # Waterline / dockside contact shadow & dark harbor wake ripples (y=43..46)
    c.rect(3, 44, 75, 46, asp[0])
    c.hline(6, 72, 46, til[1])
    for wx in (10, 18, 28, 39, 50, 61, 69):
        c.hline(wx, wx + 3, 45, til[3])

    # --- 1) Tapered Shuinsen Timber Hull & Elevated Stern Castle Side (y=23..44) ---
    # Main midship-to-stern hull profile: x=3..74, rising slightly toward ornate high stern on right
    for y in range(25, 45):
        # Taper stern inward near keel (y=38..44)
        t_keel = max(0, y - 36)
        x_left = 3 + (1 if y >= 42 else 0)
        x_right = 74 - (t_keel * 2) // 3
        for x in range(x_left, x_right + 1):
            if x in (x_left, x_right) or y == 44:
                c.px(x, y, dwd[0])
            elif y <= 27:
                # Upper vermilion-and-black painted gunwale frieze band
                c.px(x, y, red[3] if y == 26 and x < 54 else mapl[2])
            elif y == 28:
                # Gilded rubbing strake molding
                c.px(x, y, cha[6] if x % 4 != 0 else org[4])
            elif y >= 41:
                # Dark tarred copper-sheathed waterline strake
                c.px(x, y, kur[1] if (x + y) % 3 != 0 else dwd[1])
            else:
                # Clinker cedar/keyaki hull planks with horizontal caulked seams
                plank_row = (y - 29) % 3
                shade = 0 if x < 34 else (1 if x < 56 else 2)
                if plank_row == 0:
                    c.px(x, y, dwd[1])
                elif plank_row == 1:
                    c.px(x, y, wod[max(2, 4 - shade)])
                else:
                    c.px(x, y, wod[max(1, 3 - shade)])

    # Elevated stern-castle (tomo-yagura) upper hull step on right half (x=45..76, y=20..27)
    c.rect(45, 20, 75, 26, dwd[0])
    c.rect(46, 21, 74, 25, mapl[2])
    c.hline(46, 73, 21, red[3])
    c.hline(46, 74, 23, cha[6])
    # Ornate golden Tokugawa/Shuinsen bronze kanagu plates & square oar/gun ports along hull
    for px0 in (12, 24, 36):
        c.rect(px0, 31, px0 + 4, 35, kur[0])
        c.rect(px0 + 1, 32, px0 + 3, 34, mapl[1])
        c.hline(px0 + 1, px0 + 3, 32, cha[6])
    for gx in (50, 58, 66):
        c.rect(gx, 29, gx + 3, 33, kur[1])
        c.frame(gx, 29, gx + 3, 33, cha[6])
        c.px(gx + 1, 31, org[5])

    # Heavy stern rudder post & iron pintle straps on right stern (x=73..78, y=22..44)
    c.rect(74, 22, 77, 43, dwd[0])
    c.vline(75, 23, 42, wod[3])
    c.vline(76, 24, 42, dwd[2])
    for ry in (26, 32, 38):
        c.hline(72, 77, ry, stl[3])
        c.px(73, ry, cha[6])

    # --- 2) 3/4 Top Planked Quarterdeck & Raised Poop Deck Plane (y=10..25) ---
    # Rear bulwark rail along back edge: main deck (x=4..45, y=12..15) & raised stern deck (x=45..74, y=9..12)
    c.rect(4, 12, 45, 15, dwd[0])
    c.hline(5, 44, 12, red[3])
    c.hline(5, 44, 13, wod[4])
    for post_x in range(6, 45, 5):
        c.vline(post_x, 11, 15, kur[1])
        c.px(post_x, 11, cha[7])

    c.rect(45, 9, 74, 12, dwd[0])
    c.hline(46, 73, 9, red[3])
    c.hline(46, 73, 10, wod[4])
    for post_x in range(47, 74, 5):
        c.vline(post_x, 8, 12, kur[1])
        c.px(post_x, 8, cha[7])

    # Main quarterdeck sunlit cypress planking (x=5..45, y=15..24)
    c.rect(5, 15, 45, 24, ced[4])
    for dy in range(15, 25):
        for dx in range(5, 46):
            if (dy - 15) % 2 == 0:
                c.px(dx, dy, ced[5] if dx < 32 else ced[4])
            else:
                c.px(dx, dy, fwd[3] if (dx + dy) % 6 != 0 else wod[3])
            if (dx + (dy // 2) * 7) % 11 == 0:
                c.px(dx, dy, wod[3])  # plank butt joint

    # Wooden cargo hatch grating on left deck (x=10..21, y=17..22)
    c.rect(10, 17, 21, 22, dwd[1])
    c.frame(10, 17, 21, 22, wod[4])
    for gx in range(12, 21, 2):
        c.vline(gx, 18, 21, ced[3])
    c.hline(11, 20, 19, wod[3])

    # Step riser & raised stern poop deck plane (x=45..73, y=12..20)
    c.vline(45, 12, 24, dwd[1])
    c.vline(46, 13, 21, fwd[4])  # wooden deck step highlight
    for dy in range(12, 20):
        for dx in range(47, 74):
            c.px(dx, dy, ced[5] if (dy % 2 == 0 and dx < 64) else fwd[4])
            if dy % 2 == 1:
                c.px(dx, dy, fwd[3])

    # Covered helm / binnacle cabinet & brass compass housing on stern deck (x=57..65, y=12..18)
    c.rect(57, 12, 65, 18, dwd[0])
    c.rect(58, 13, 64, 15, red[2])
    c.hline(58, 63, 13, red[4])
    c.rect(58, 16, 64, 17, wod[3])
    c.rect(60, 14, 62, 16, cha[7])  # gleaming brass binnacle lamp

    # Hanging Edo brass-and-paper stern beacon lantern at high stern post (x=71..76, y=6..14)
    c.vline(73, 5, 13, dwd[0])
    c.hline(71, 75, 6, cha[6])
    c.rect(71, 8, 75, 12, kur[0])
    c.hline(70, 76, 8, kur[2])
    c.rect(72, 9, 74, 11, org[5])
    c.px(73, 10, yel[5])

    # Front carved balustrade railing along foreground edge: main (x=4..45, y=23..26), stern (x=45..74, y=19..22)
    c.hline(4, 45, 23, red[4])
    c.hline(4, 45, 24, dwd[1])
    for bx in range(6, 45, 4):
        c.vline(bx, 22, 25, kur[1])
        c.px(bx, 22, cha[7])

    c.hline(45, 74, 19, red[4])
    c.hline(45, 74, 20, dwd[1])
    for bx in range(47, 74, 4):
        c.vline(bx, 18, 21, kur[1])
        c.px(bx, 18, cha[7])

    # Coiled mooring hawser hanging over left-front rail (x=6..11, y=23..30)
    c.ellipse(8.5, 25.5, 2.5, 2.0, strw[3])
    c.px(8, 24, strw[4])
    c.vline(8, 27, 30, strw[2])
    c.vline(9, 27, 29, strw[3])

    # --- 3) Heavy Cedar Mast, Diagonal Rigging & Furled Crimson Shuinsen Sail (x=15..58, y=1..22) ---
    # Diagonal standing rigging shrouds down to bulwarks
    c.line(34, 4, 22, 22, strw[2])
    c.line(35, 4, 27, 22, dwd[2])
    c.line(39, 4, 51, 19, strw[2])
    c.line(38, 4, 46, 19, dwd[2])

    # Thick lacquered mast trunk stepping into quarterdeck at x=35..38, y=2..22
    c.rect(35, 2, 38, 22, dwd[0])
    c.vline(36, 2, 21, wod[4])
    c.vline(37, 2, 21, wod[2])
    c.hline(34, 39, 21, stl[3])  # iron mast partner collar
    c.rect(34, 1, 39, 3, kur[1])  # crow's-nest / masthead cap
    c.hline(35, 38, 1, cha[7])

    # Angled wooden yardarm spar spanning x=15..57 across y=5..8
    for x in range(15, 58):
        yy = 5 + ((x - 15) * 3) // 43
        c.px(x, yy - 1, dwd[0])
        c.px(x, yy, ced[4] if x < 42 else wod[3])
        c.px(x, yy + 1, dwd[1])
    # Brass yardarm end caps
    c.rect(14, 4, 15, 6, cha[7])
    c.rect(57, 7, 58, 9, cha[6])

    # Rich Furled & Billowing-Swag Crimson Red-Seal Sail suspended along yardarm (x=17..55, y=6..17)
    for x in range(17, 56):
        yy_top = 6 + ((x - 17) * 3) // 39
        # Scalloped furled cloth swags between reefing gaskets (3 billowed swags)
        local = (x - 17) % 13
        sag = int(round(4.5 + 2.8 * math.sin(local / 12.0 * math.pi)))
        if 29 <= x <= 43:
            sag += 2  # fuller central crimson sail fold showing clan crest
        yy_bot = yy_top + sag
        for y in range(yy_top, yy_bot + 1):
            if y == yy_top:
                col = red[4] if x < 44 else red[3]
            elif y == yy_bot:
                col = mapl[0]
            elif y == yy_bot - 1:
                col = mapl[2]
            elif y <= yy_top + 2:
                col = aka[5] if (x + y) % 5 == 0 and x < 40 else red[3]
            else:
                col = red[2] if x < 46 else mapl[3]
            # Bamboo batten ribs characteristic of Shuinsen hybrid junk/galleon sails
            if (y - yy_top) in (3, 6) and y < yy_bot - 1:
                col = mapl[1] if x >= 44 else red[1]
            c.px(x, y, col)

    # Reefing gasket cords tying the furled crimson sail at intervals
    for gx in (17, 30, 43, 55):
        gy = 6 + ((gx - 17) * 3) // 39
        c.vline(gx, gy - 1, gy + 5, cha[7] if gx < 45 else cha[5])

    # Bold White-and-Gold Circular Shuinsen Mon Crest visible on central crimson sail fold (cx=36.5, cy=12)
    c.ellipse(36.5, 12.0, 3.2, 2.8, whi[6])
    c.ellipse(36.5, 12.0, 2.1, 1.8, red[3])
    c.px(36, 12, cha[7])
    c.px(37, 12, yel[5])

    return c


# ---------------------------------------------------------------------------
# 2. se-w04-prt-can (3x2 = 48x32, Class A)
# 해안 포대 청동 남만 대포·포탄 더미
# Heavy wheeled bronze coastal defense cannon flanked by stacked dark-iron cannonballs.
# ---------------------------------------------------------------------------
def make_prt_can() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    ink = R["ink"]
    stl = R["steel"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fwd = R["floorwood"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    tea = R["teal"]
    asp = R["asphalt"]

    # Ground contact shadows under naval carriage & shot garland
    c.rect(5, 27, 34, 29, asp[0])
    c.rect(34, 27, 45, 29, asp[0])
    c.hline(7, 44, 30, asp[1])

    # --- 1) Rear Carriage Wheels Peeking Behind Oak Cheek Planks ---
    for wx in (12, 26):
        c.ellipse(wx, 21, 3.2, 3.2, dwd[0])
        c.ellipse(wx, 21, 2.2, 2.2, wod[2])

    # --- 2) Heavy Stepped Oak Naval Garrison Carriage (x=7..33, y=13..26) ---
    # Stepped cheek profile (tall in front under trunnions x=8..18, stepping down toward trail x=19..33)
    for x in range(8, 34):
        top_y = 14 if x <= 17 else (16 if x <= 23 else (18 if x <= 28 else 20))
        c.vline(x, top_y, 25, dwd[0])
        # 3/4 Top sunlit bevel of stepped oak carriage cheek
        c.px(x, top_y, ced[4] if x < 24 else wod[4])
        c.px(x, top_y + 1, fwd[3])
        for y in range(top_y + 2, 25):
            c.px(x, y, wod[3] if y < 22 else dwd[2])
    c.vline(8, 14, 25, dwd[0])
    c.vline(33, 20, 25, dwd[0])

    # Iron through-bolts, trunnion cap-square strap & trail hauling ring
    for bx, by in ((10, 18), (16, 18), (21, 20), (26, 22), (31, 23)):
        c.px(bx, by, stl[5])
        c.px(bx + 1, by, kur[1])
    # Heavy iron hauling ring at rear carriage trail (x=33..35, y=22..24)
    c.frame(33, 22, 35, 24, stl[3])
    c.px(34, 22, stl[5])

    # --- 3) Heavy Cast-Bronze Nanban Coastal Cannon Barrel (x=2..34, y=5..16) ---
    # Slight upward-left coastal battery elevation: muzzle at (x=3, cy=8.5), breech at (x=32, cy=11.5)
    for x in range(3, 33):
        t = (x - 3) / 29.0
        cy = 8.5 + 2.8 * t
        # Authentic tapered European/Nanban cannon silhouette with muzzle astragal & reinforced breech
        if x <= 5:
            rad = 3.6 if x in (3, 4) else 3.0  # flared tulip muzzle swell
        elif x <= 8:
            rad = 2.5  # muzzle neck
        elif x in (9, 17, 25, 31):
            rad = 3.2 + 0.8 * t  # raised bronze astragal molding rings
        else:
            rad = 2.7 + 1.2 * t  # thickening from chase to heavy powder chamber

        y0 = int(math.floor(cy - rad))
        y1 = int(math.ceil(cy + rad))
        for y in range(y0, y1 + 1):
            rel = (y - cy) / max(rad, 0.5)
            if y == y0 or y == y1:
                col = cha[1] if y == y1 else cha[3]
            elif rel < -0.45:
                col = yel[5] if x in (4, 9, 17, 25, 31) else cha[7]
            elif rel < -0.05:
                col = org[5] if x < 20 else cha[6]
            elif rel < 0.35:
                col = cha[5] if (x + y) % 4 != 0 else org[3]
            else:
                col = cha[2]
            # Subtle coastal verdigris bronze patina near lower trunnion & astragals
            if 0.15 <= rel <= 0.55 and x in (10, 15, 16, 24):
                col = tea[2] if rel > 0.35 else tea[3]
            c.px(x, y, col)

    # Dark cannon muzzle bore opening on left (x=2..4, y=7..10)
    c.rect(2, 7, 3, 10, cha[2])
    c.vline(2, 8, 9, ink[0])
    c.vline(3, 8, 9, kur[0])
    c.px(3, 6, yel[5])

    # Cascabel breech knob & touch-hole vent at right end (x=33..36, y=10..13)
    c.rect(33, 10, 35, 13, cha[2])
    c.rect(34, 11, 36, 12, cha[6])
    c.px(35, 11, yel[5])
    c.px(29, 8, kur[0])  # touch-hole vent

    # Trunnion boss & iron cap-square locking barrel to carriage (x=14..17, y=11..15)
    c.rect(14, 11, 17, 14, stl[2])
    c.rect(15, 12, 16, 13, cha[6])
    c.px(15, 12, yel[5])

    # Coiled linstock / elevation quoin wedge under breech (x=26..30, y=15..17)
    c.rect(26, 15, 30, 16, ced[3])

    # --- 4) Foreground Iron-Tired Naval Truck Wheels (x=8..14 & x=23..29, y=21..28) ---
    for wx in (11, 26):
        c.ellipse(wx, 24.5, 3.6, 3.6, kur[0])     # dark iron tire rim
        c.ellipse(wx, 24.5, 2.6, 2.6, wod[3])     # heavy oak disk wheel
        c.px(wx - 1, 23, ced[4])                  # top-left sunlit wood highlight
        c.px(wx, 23, fwd[4])
        c.rect(wx - 1, 24, wx, 25, stl[4])        # iron axle hub & linchpin
        c.px(wx - 1, 24, stl[6])

    # Wooden sponge/rammer staff resting along base of carriage (x=5..28, y=28)
    c.hline(8, 26, 28, ced[3])
    c.rect(5, 27, 7, 29, crm[4] if "crm" in locals() else R["cream"][4])

    # --- 5) Timber Shot-Garland Tray & Pyramid of Dark-Iron Cannonballs (x=34..45, y=18..28) ---
    # Low 3/4 oak shot tray (x=34..45, y=25..28)
    c.rect(34, 25, 45, 28, dwd[0])
    c.hline(35, 44, 25, ced[4])
    c.hline(35, 44, 26, wod[3])
    c.px(35, 27, stl[4])
    c.px(44, 27, stl[3])

    def draw_cannonball(bx: int, by: int) -> None:
        # Crisp 4x4 dark cast-iron cannonball with top-left steel specular glint
        c.rect(bx, by, bx + 3, by + 3, kur[0])
        c.rect(bx + 1, by, bx + 2, by + 2, kur[2])
        c.px(bx, by + 1, kur[2])
        c.px(bx + 1, by + 1, stl[5])  # specular highlight
        c.px(bx + 2, by + 1, kur[4])

    # Bottom row of 3 iron balls
    for bx in (35, 38, 41):
        draw_cannonball(bx, 22)
    # Middle row of 2 iron balls
    for bx in (36, 40):
        draw_cannonball(bx, 19)
    # Top apex iron cannonball
    draw_cannonball(38, 16)

    return c


# ---------------------------------------------------------------------------
# 3. se-w04-prt-crgo (3x2 = 48x32, Class A)
# 네덜란드 유리병·비단·향신료 남만 무역 상자
# Stamped foreign wooden trade crates beside blown glass wine bottles and velvet bolts.
# ---------------------------------------------------------------------------
def make_prt_crgo() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    ink = R["ink"]
    stl = R["steel"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fwd = R["floorwood"]
    red = R["red"]
    mapl = R["maple"]
    nav = R["navy"]
    blu = R["blue"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    ear = R["earth"]
    strw = R["straw"]
    fol = R["foliage"]
    tea = R["teal"]
    gls = R["glass"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadows under cargo grouping
    c.rect(2, 25, 25, 27, asp[0])
    c.rect(14, 28, 45, 30, asp[0])

    # --- 1) Back-Left Stamped Dutch/VOC Pine Trade Crate (x=3..24, y=3..25) ---
    c.rect(3, 3, 24, 25, dwd[0])
    # 3/4 Top planked lid plane (y=4..10)
    c.rect(4, 4, 23, 10, ced[4])
    c.hline(4, 22, 4, ced[6])
    c.vline(4, 4, 10, ced[5])
    for ly in (6, 8):
        c.hline(4, 23, ly, fwd[3])
    c.hline(4, 23, 10, ced[5])  # crisp front lid arris

    # Front slatted crate face (y=11..24) with corner battens & diagonal brace
    c.rect(4, 11, 23, 24, fwd[3])
    for sy in (15, 19):
        c.hline(6, 21, sy, wod[2])
    # Perimeter framing battens
    c.frame(4, 11, 23, 24, wod[4])
    c.rect(5, 12, 5, 23, ced[3])
    # Iron corner straps & rivets
    for ix, iy in ((4, 4), (22, 4), (4, 10), (22, 10), (4, 11), (22, 11), (4, 23), (22, 23)):
        c.rect(ix, iy, ix + 1, iy + 1, stl[2])
        c.px(ix, iy, stl[5])

    # Stamped dark-ink foreign merchant shipping mark ("VOC" / diamond monogram) & red wax/paper customs seal
    for mx, my in ((9, 14), (11, 14), (10, 15), (10, 16), (13, 14), (14, 14), (13, 16), (14, 16), (13, 15)):
        c.px(mx, my, ink[1])
    # Red Nagasaki Bugyo / Dejima inspection tally seal pasted on crate front
    c.rect(16, 13, 18, 17, whi[5])
    c.px(17, 14, red[3])
    c.px(17, 16, red[2])

    # --- 2) Center-Foreground Open Luxury Silk Velvet & Spice Chest (x=14..35, y=12..29) ---
    # Open lid propped slightly at rear of chest (x=15..34, y=10..13)
    c.rect(15, 10, 34, 13, dwd[0])
    c.hline(16, 33, 10, ced[4])
    c.hline(16, 33, 11, wod[3])

    # Chest box body (x=14..35, y=13..29)
    c.rect(14, 13, 35, 29, dwd[0])
    # Interior packing cavity (x=16..33, y=13..20) brimming with rolled velvet bolts & spice pouches!
    c.rect(16, 13, 33, 20, dwd[1])

    # Rolled Crimson Portuguese Velvet Bolt & Royal Indigo Silk Brocade Bolt peeking diagonally out of chest
    # Crimson velvet roll (x=16..22, y=12..19)
    c.rect(16, 13, 21, 19, red[1])
    c.rect(17, 12, 20, 18, red[3])
    c.hline(17, 19, 12, red[5])
    c.vline(19, 12, 18, cha[7])      # gold brocade ribbon band around velvet bolt
    c.ellipse(18.5, 18.0, 2.0, 1.5, red[4])
    c.px(18, 18, mapl[1])            # spiral roll core

    # Royal Indigo/Blue Dutch wool-velvet bolt beside it (x=22..27, y=13..19)
    c.rect(22, 13, 26, 19, nav[1])
    c.rect(23, 13, 25, 18, blu[3])
    c.hline(23, 25, 13, blu[5])
    c.vline(24, 13, 18, cha[6])
    c.px(24, 18, nav[0])

    # Burlap clove/cinnamon spice sack & saffron pouch on right half of open chest (x=27..33, y=13..19)
    c.rect(27, 14, 33, 19, ear[2])
    c.rect(28, 13, 32, 18, ear[4])
    # Open sack mouth showing rich golden-saffron & cinnamon spice granules + cinnamon sticks
    c.rect(28, 14, 32, 16, org[4])
    c.px(29, 14, yel[5])
    c.px(30, 15, org[5])
    c.px(31, 14, mapl[3])

    # Chest 3/4 front rim & brass-bound front panel (y=20..28)
    c.hline(15, 34, 20, ced[4])
    c.rect(15, 21, 34, 28, wod[3])
    c.frame(15, 21, 34, 28, dwd[2])
    # Ornate Nanban brass lockplate & corner clasps
    c.rect(23, 21, 26, 24, cha[6])
    c.px(24, 21, yel[5])
    c.px(24, 23, kur[0])
    for cx0, cy0 in ((15, 21), (33, 21), (15, 27), (33, 27)):
        c.rect(cx0, cy0, cx0 + 1, cy0 + 1, cha[6])

    # --- 3) Right Cluster: Blown Dutch Glass Wine/Gin Bottles & Straw Basket (x=35..45, y=10..28) ---
    # Tall emerald-green Dutch square-case gin bottle standing behind basket (x=36..40, y=10..24)
    c.rect(37, 10, 39, 11, red[3])   # red sealing-wax cork top
    c.px(37, 10, red[4])
    c.rect(37, 12, 39, 14, fol[2])   # glass bottle neck
    c.px(37, 12, gls[5])
    c.rect(36, 15, 40, 23, fol[1])   # square blown-glass body
    c.rect(37, 15, 39, 22, fol[3])
    c.vline(37, 15, 21, fol[5])      # translucent green glass highlight
    c.px(37, 16, gls[6])             # crisp glass specular glint

    # Woven straw shipping basket cradling a round cobalt/teal blown-glass wine flask (x=37..45, y=15..28)
    # Round teal blown-glass flask upper half (x=40..44, y=14..21)
    c.px(42, 13, cha[6])             # cork stopper
    c.vline(42, 14, 16, tea[3])
    c.ellipse(42.0, 19.0, 2.5, 2.5, tea[2])
    c.px(41, 18, tea[4])
    c.px(41, 17, gls[6])             # specular highlight on blown glass

    # Woven straw protective hamper base around bottles (x=36..45, y=21..28)
    c.rect(36, 21, 45, 28, dwd[1])
    for wy in range(21, 28):
        for wx in range(37, 45):
            if wy == 21:
                c.px(wx, wy, yel[4] if wx % 2 == 0 else strw[4])
            else:
                c.px(wx, wy, strw[4] if (wx + wy) % 2 == 0 else ear[3])

    return c


# ---------------------------------------------------------------------------
# 4. se-w04-prt-desk (3x2 = 48x32, Class A)
# 남만 무역관 지구의·망원경·항해도 책상
# Scholarly rangaku desk holding a brass telescope, painted globe, and nautical chart.
# ---------------------------------------------------------------------------
def make_prt_desk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    ink = R["ink"]
    stl = R["steel"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fwd = R["floorwood"]
    crm = R["cream"]
    whi = R["white"]
    yel = R["yellow"]
    cha = R["cha"]
    org = R["orange"]
    blu = R["blue"]
    tea = R["teal"]
    mid = R["midori"]
    red = R["red"]
    gls = R["glass"]
    asp = R["asphalt"]

    # Ground contact shadows under desk legs
    c.hline(4, 43, 29, asp[0])
    c.hline(6, 41, 30, asp[1])

    # --- 1) Scholarly Keyaki/Mahogany Rangaku Desk (x=3..44, y=10..29) ---
    # Rear inset legs & lower H-stretcher bars (y=24..27)
    c.rect(8, 24, 10, 27, dwd[1])
    c.rect(37, 24, 39, 27, dwd[1])
    c.hline(7, 40, 26, dwd[2])

    # Front turned legs (x=5..7 and x=40..42, y=23..29)
    for lx in (5, 40):
        c.rect(lx, 23, lx + 2, 29, dwd[0])
        c.vline(lx + 1, 24, 28, wod[3] if lx == 5 else wod[2])
        c.px(lx + 1, 28, cha[6])  # brass leg ferrule

    # 3/4 Polished Desktop Plane (x=3..44, y=10..20)
    c.rect(3, 10, 44, 20, dwd[0])
    c.rect(4, 11, 43, 19, wod[4])
    c.hline(4, 41, 11, ced[4])
    c.vline(4, 11, 19, ced[4])
    for ty in (13, 16):
        c.hline(5, 42, ty, fwd[3])
    c.hline(3, 44, 20, ced[5])  # crisp front tabletop bevel edge

    # Front twin-drawer apron (x=4..43, y=21..24)
    c.rect(4, 21, 43, 24, dwd[0])
    c.rect(5, 21, 22, 23, wod[2])
    c.rect(25, 21, 42, 23, wod[2])
    # Twin brass drawer pulls
    for dx in (13, 33):
        c.hline(dx, dx + 1, 22, cha[7])
        c.px(dx, 23, org[4])

    # --- 2) Unrolled Dejima Nautical Sea Chart on Center Desktop (x=15..33, y=11..22) ---
    # Weighted parchment scroll with slight front overhang flap over table edge
    c.rect(15, 11, 33, 19, yel[2])
    c.rect(16, 12, 32, 18, crm[5])
    # Rolled scroll curls on left (x=15..16) and right (x=32..33)
    c.vline(15, 12, 18, whi[6])
    c.vline(32, 12, 18, crm[4])
    # Painted blue ocean & coastline islands, rhumb lines & tiny crimson compass rose
    c.rect(18, 13, 30, 17, blu[5])
    # Archipelagos / Kyushu-Dejima coastline landmass in pale ochre-green
    for lx, ly, lc in (
        (19, 13, mid[5]), (20, 13, yel[4]), (20, 14, mid[4]), (21, 14, yel[4]),
        (27, 15, mid[5]), (28, 15, yel[4]), (28, 16, mid[4]), (29, 16, yel[3]),
        (24, 14, tea[4]), (25, 14, tea[4]),
    ):
        c.px(lx, ly, lc)
    # Red trade shipping route & compass star
    c.px(22, 16, red[3])
    c.px(23, 15, red[4])
    c.px(25, 15, red[3])
    c.px(26, 16, cha[6])
    # Brass divider caliper resting at lower-left of chart (x=17..19, y=17..18)
    c.px(17, 17, cha[7])
    c.px(18, 18, org[4])

    # Ceramic inkwell & white feather quill behind chart (x=28..31, y=8..12)
    c.rect(28, 10, 30, 12, kur[1])
    c.px(29, 10, stl[4])
    c.line(29, 10, 32, 6, whi[6])
    c.px(31, 7, crm[5])

    # --- 3) Terrestrial Painted Globe on Brass Meridian Stand on Left (x=5..14, y=2..17) ---
    # Turned wooden pedestal foot on desktop (x=7..12, y=15..17)
    c.hline(7, 12, 17, dwd[0])
    c.hline(8, 11, 16, wod[3])
    c.px(9, 15, cha[6])
    c.px(10, 15, cha[5])

    # Golden-brass meridian semi-ring cradling the globe (x=5..13, y=3..14)
    c.ellipse(9.5, 8.5, 4.6, 4.6, cha[6])
    c.ellipse(9.5, 8.5, 3.6, 3.6, blu[2])

    # Painted spherical Earth globe (cx=9.5, cy=8.5, r=3.5)
    for gy in range(5, 13):
        for gx in range(6, 14):
            dx = gx - 9.5
            dy = gy - 8.5
            if dx * dx + dy * dy <= 12.5:
                # Deep ocean to sunlit top-left azure ocean
                if dx + dy < -1.8:
                    col = blu[4]
                elif dx + dy < 1.2:
                    col = blu[3]
                else:
                    col = blu[1]
                c.px(gx, gy, col)

    # Painted green/ochre continents & brass equatorial band on globe
    for gx, gy, gc in (
        (8, 7, mid[5]), (9, 7, yel[4]), (9, 8, mid[4]), (10, 8, mid[3]),
        (11, 9, yel[3]), (11, 10, mid[3]), (7, 9, mid[4]), (8, 10, tea[3]),
        (7, 6, gls[6]),  # crisp spherical specular highlight
        (9, 3, yel[5]),  # top brass axis finial
    ):
        c.px(gx, gy, gc)

    # --- 4) Polished Brass Tripod Spyglass Telescope on Right (x=34..44, y=3..17) ---
    # Three slender folding brass/wood tripod legs standing on right desktop (y=10..17)
    c.line(38, 10, 35, 16, cha[5])
    c.line(38, 10, 38, 17, cha[6])
    c.line(39, 10, 42, 16, cha[4])
    c.rect(37, 9, 39, 10, kur[1])  # swivel mount head

    # Angled stepped brass telescope tube aiming up-left toward harbor sky (from eyepiece 43,11 to lens 33,4)
    tube_segments = [
        # Objective sun-hood & glinting glass lens at upper-left (x=33..36, y=3..6)
        (33, 4, gls[6]), (33, 5, gls[4]), (34, 3, yel[5]), (34, 4, gls[5]), (34, 5, cha[6]), (34, 6, cha[3]),
        (35, 4, yel[5]), (35, 5, cha[7]), (35, 6, org[4]), (35, 7, cha[2]),
        # Main polished brass barrel (x=36..40, y=5..9)
        (36, 5, cha[7]), (36, 6, org[5]), (36, 7, cha[4]),
        (37, 5, yel[5]), (37, 6, cha[7]), (37, 7, org[4]), (37, 8, cha[2]),
        (38, 6, cha[7]), (38, 7, org[5]), (38, 8, cha[4]),
        (39, 7, yel[5]), (39, 8, cha[6]), (39, 9, cha[2]),
        (40, 7, cha[7]), (40, 8, org[4]), (40, 9, cha[3]),
        # Narrower brass draw-tube & eyepiece at lower-right (x=41..43, y=9..11)
        (41, 8, cha[7]), (41, 9, cha[5]),
        (42, 9, yel[5]), (42, 10, cha[4]),
        (43, 10, kur[2]), (43, 11, kur[0]),
    ]
    for tx, ty, tc in tube_segments:
        c.px(tx, ty, tc)

    return c


# ---------------------------------------------------------------------------
# 5. se-w04-prt-case (3x3 = 48x48, Class A)
# 기계식 시계·유리 잔 전시 남만 진귀품 장
# Glass-fronted cedar display cabinet showcasing brass clocks, lenses, and foreign curios.
# ---------------------------------------------------------------------------
def make_prt_case() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fwd = R["floorwood"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    whi = R["white"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    mapl = R["maple"]
    blu = R["blue"]
    tea = R["teal"]
    asp = R["asphalt"]

    # Ground contact shadow under cabinet bracket feet
    c.rect(5, 44, 42, 46, asp[0])
    c.hline(7, 40, 46, asp[1])

    # --- 1) 3/4 Top Cedar Crown Cornice Plane (x=4..43, y=3..9) ---
    c.rect(5, 3, 42, 7, dwd[0])
    c.rect(6, 4, 41, 6, ced[4])
    c.hline(6, 39, 4, ced[5])        # sunlit rear/left top roof plane
    c.vline(6, 4, 6, ced[5])
    # Projecting stepped crown molding cornice (x=4..43, y=7..9)
    c.rect(4, 7, 43, 9, dwd[0])
    c.hline(5, 42, 7, ced[5])
    c.hline(5, 42, 8, wod[4])
    # Brass corner kanagu fittings on cornice
    for bx in (5, 41):
        c.rect(bx, 7, bx + 1, 8, cha[7] if bx == 5 else cha[6])

    # --- 2) Main Cedar Vitrine Body & Twin Glass-Fronted Doors (x=5..42, y=10..33) ---
    c.rect(5, 10, 42, 33, dwd[0])
    # Cedar outer stiles & center meeting stile (x=23..24)
    c.rect(6, 10, 41, 33, wod[3])
    c.vline(6, 10, 33, ced[4])       # sunlit left stile

    # Twin recessed dark-velvet/dark-cedar display bays: Left (x=8..22), Right (x=25..39), y=11..31
    for bx0, bx1 in ((8, 22), (25, 39)):
        c.rect(bx0, 11, bx1, 31, dwd[1])
        c.hline(bx0, bx1, 11, gls[1])
        # Interior middle cedar shelf at y=21..22
        c.hline(bx0, bx1, 21, ced[4])
        c.hline(bx0, bx1, 22, dwd[0])
        # Interior bottom shelf floor at y=31
        c.hline(bx0, bx1, 31, ced[3])

    # --- 3) Foreign Curios Inside Vitrine Shelves (Drawn Before Glass Glaze Streaks!) ---
    # [Upper-Left Shelf, x=9..21, y=12..20]: Mechanical Brass Nanban Lantern Clock (Wadokei)
    c.rect(12, 14, 18, 20, org[3])
    c.rect(13, 15, 17, 19, cha[7])
    c.hline(13, 17, 13, cha[6])      # top brass bell dome above clock
    c.px(15, 12, yel[5])             # bell finial
    # White enamel clock dial & tiny dark clock hands
    c.rect(14, 16, 16, 18, whi[6])
    c.px(15, 16, kur[0])
    c.px(15, 17, kur[0])
    c.px(16, 17, red[3])
    c.px(12, 20, cha[6])             # tiny brass clock feet
    c.px(18, 20, cha[6])

    # [Upper-Right Shelf, x=26..38, y=12..20]: Venetian Crystal Wine Goblet, Cobalt Flask & Brass Magnifier
    # Venetian stemmed crystal goblet (x=27..30, y=14..20)
    c.rect(27, 14, 30, 16, gls[5])
    c.px(27, 14, whi[6])
    c.px(28, 15, red[3])             # ruby wine inside crystal bowl
    c.px(29, 15, red[2])
    c.vline(28, 17, 19, gls[5])
    c.hline(27, 30, 20, gls[6])
    # Cobalt-blue Dutch apothecary jar (x=32..35, y=15..20)
    c.rect(32, 16, 35, 20, blu[2])
    c.rect(33, 16, 34, 19, blu[4])
    c.px(33, 15, cha[7])             # gold stopper
    c.px(33, 17, whi[6])             # white Latin label strip
    # Small brass magnifying lens on stand (x=36..38, y=16..20)
    c.rect(36, 16, 38, 18, cha[6])
    c.px(37, 17, gls[6])
    c.vline(37, 19, 20, cha[5])

    # [Lower-Left Shelf, x=9..21, y=23..30]: Brass Astrolabe Ring & Red Mediterranean Coral Specimen
    # Brass armillary/astrolabe ring on pedestal (x=10..14, y=24..30)
    c.ellipse(12.0, 26.5, 2.2, 2.2, cha[7])
    c.px(12, 26, dwd[1])
    c.px(12, 24, yel[5])
    c.hline(11, 13, 30, cha[6])
    c.px(12, 29, org[4])
    # Branching red coral curio on white porcelain plinth (x=16..20, y=24..30)
    c.hline(17, 20, 30, whi[5])
    for rx, ry, rc in (
        (18, 29, red[2]), (18, 28, red[3]), (17, 27, red[4]), (16, 26, red[4]),
        (19, 27, red[3]), (20, 26, red[4]), (18, 26, red[4]), (18, 25, red[5]),
    ):
        c.px(rx, ry, rc)

    # [Lower-Right Shelf, x=26..38, y=23..30]: Gilt-Bound Leather Dutch Quartos & Cut-Crystal Prism
    # Upright & leaning leather-bound foreign books (x=27..33, y=24..30)
    c.rect(27, 24, 28, 30, mapl[2])
    c.px(27, 26, cha[7])
    c.px(27, 28, cha[7])
    c.rect(29, 25, 30, 30, tea[2])
    c.px(29, 27, yel[5])
    c.rect(31, 24, 32, 30, red[2])
    c.px(31, 26, cha[7])
    # Gleaming triangular glass prism / crystal lens on right (x=34..37, y=27..30)
    c.rect(34, 28, 37, 30, gls[4])
    c.hline(35, 36, 27, gls[6])
    c.px(35, 28, whi[6])

    # --- 4) Crisp Glass Door Frame Mullions & Diagonal Specular Glaze Highlights ---
    for bx0, bx1 in ((8, 22), (25, 39)):
        c.frame(bx0, 11, bx1, 31, gls[3])
        c.hline(bx0 + 1, bx1 - 1, 11, gls[5])
        # Crisp diagonal glass reflection streaks so glass panes read unmistakably
        c.line(bx0 + 2, 16, bx0 + 6, 12, gls[6])
        c.line(bx0 + 3, 18, bx0 + 9, 12, cwh[4])
        c.line(bx0 + 5, 29, bx0 + 11, 23, gls[5])

    # Twin brass door knobs/latches on center meeting stile (x=23..24, y=20..22)
    c.px(23, 21, cha[7])
    c.px(24, 21, org[4])

    # --- 5) Lower Cedar Drawer Chest Base & Carved Bracket Feet (x=5..42, y=34..45) ---
    c.hline(4, 43, 34, ced[5])       # projecting waist molding ledge
    c.rect(5, 35, 42, 42, dwd[0])
    c.rect(6, 35, 41, 41, wod[3])
    # Left & right lower storage drawers
    c.rect(8, 36, 22, 40, fwd[2])
    c.frame(8, 36, 22, 40, dwd[2])
    c.hline(14, 16, 38, cha[7])

    c.rect(25, 36, 39, 40, fwd[2])
    c.frame(25, 36, 39, 40, dwd[2])
    c.hline(31, 33, 38, cha[7])

    # Bottom plinth & corner bracket feet with open center arch at y=43..44
    c.rect(5, 42, 42, 44, dwd[0])
    c.hline(6, 41, 42, wod[4])
    c.rect(6, 43, 11, 44, wod[2])
    c.rect(36, 43, 41, 44, dwd[2])
    c.rect(13, 43, 34, 44, asp[0])   # recessed shadow under cabinet skirt
    c.px(6, 44, cha[6])
    c.px(41, 44, cha[5])

    return c


# ---------------------------------------------------------------------------
# 6. se-w04-prt-anc (2x2 = 32x32, Class A)
# 부두 쇠사슬 감긴 대형 철제 닻·계선주
# Heavy forged-iron ship anchor resting against a salt-worn wooden dock bollard.
# ---------------------------------------------------------------------------
def make_prt_anc() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    strw = R["straw"]
    stn = R["stone"]
    cha = R["cha"]
    mos = R["moss"]
    asp = R["asphalt"]

    # Ground contact shadows under bollard & heavy anchor flukes
    c.rect(4, 27, 29, 29, asp[0])
    c.hline(6, 27, 30, asp[1])

    # --- 1) Salt-Worn Wooden Dock Bollard on Stone Collar Base (x=16..27, y=4..27) ---
    # Granite dock mounting collar at base of bollard (x=15..28, y=23..27)
    c.rect(15, 23, 28, 27, stn[0])
    c.rect(16, 23, 27, 25, stn[4])
    c.hline(16, 25, 23, stn[5])
    c.rect(16, 26, 27, 26, stn[2])
    c.px(26, 26, mos[2])             # sea-moss touch at damp dock collar

    # Cylindrical salt-bleached oak bollard post (x=17..26, y=4..23)
    c.rect(17, 5, 26, 23, dwd[0])
    for y in range(6, 23):
        for x in range(18, 26):
            if x <= 19:
                col = ced[5] if y < 13 else strw[4]  # salt-bleached sunlit wood edge
            elif x <= 22:
                col = ced[3] if (x + y) % 5 != 0 else strw[3]
            elif x <= 24:
                col = wod[3]
            else:
                col = dwd[2]
            c.px(x, y, col)
    # Recessed neck groove under rounded bollard cap (y=8..9)
    c.hline(17, 26, 8, dwd[1])
    # 3/4 Elliptical Rounded Bollard Top Cap (x=17..26, y=4..7)
    c.ellipse(21.5, 5.5, 4.5, 2.0, dwd[0])
    c.ellipse(21.5, 5.5, 3.6, 1.3, ced[5])
    c.hline(19, 23, 5, ced[6])       # top-left sunlit cap gleam

    # Heavy iron chain & hemp rope wrapped twice around bollard waist (x=16..27, y=13..19)
    for cy in (14, 17):
        for cx in range(16, 28):
            is_hi = (cx % 2 == 0 and cx < 24)
            c.px(cx, cy, stl[5] if is_hi else kur[2])
            c.px(cx, cy + 1, kur[0] if cx % 2 == 1 else stl[2])

    # Trailing iron chain links spilling onto dock ground on right (x=22..29, y=24..29)
    for lx, ly in ((23, 21), (24, 23), (25, 25), (26, 27), (28, 28)):
        c.rect(lx, ly, lx + 1, ly + 1, kur[1])
        c.px(lx, ly, stl[5])

    # --- 2) Heavy Forged-Iron Ship Anchor Leaning Against Bollard (x=2..22, y=3..29) ---
    # Top forged iron anchor shackle ring (cx=13.5, cy=5.5)
    c.ellipse(13.5, 5.5, 2.6, 2.4, kur[0])
    c.ellipse(13.5, 5.5, 1.3, 1.1, None)
    c.px(12, 4, stl[6])
    c.px(13, 4, stl[5])
    c.px(15, 5, stl[3])

    # Heavy iron-banded oak anchor cross-stock (angled 3/4 bar: x=6..21, y=8..12)
    for x in range(6, 22):
        sy = 8 + ((x - 6) * 2) // 15
        c.px(x, sy - 1, dwd[0])
        c.px(x, sy, ced[4] if x < 16 else wod[4])
        c.px(x, sy + 1, wod[2])
        c.px(x, sy + 2, dwd[0])
        # Iron hoop bands clamping the wooden stock
        if x in (9, 17):
            c.vline(x, sy - 1, sy + 2, stl[4])
            c.px(x, sy, stl[6])

    # Massive forged-iron central shank descending from (13,8) down-left to crown at (11,26)
    for y in range(8, 27):
        sx = 13 - ((y - 8) * 2) // 18
        c.px(sx - 1, y, kur[0])
        c.px(sx, y, stl[5] if y % 3 != 0 else stl[4])   # sunlit left forged-iron bevel
        c.px(sx + 1, y, kur[3])
        c.px(sx + 2, y, kur[0])

    # Broad Sweeping Twin Forged-Iron Anchor Arms & Triangular Fluke Palms (x=3..21, y=19..29)
    # Left fluke arm sweeping from crown (11,26) up-left to palm point (3,19)
    left_arm = [
        (10, 26), (9, 26), (8, 25), (7, 25), (6, 24), (5, 23), (5, 22), (4, 21), (4, 20),
    ]
    for ax, ay in left_arm:
        c.rect(ax - 1, ay - 1, ax + 1, ay + 1, kur[0])
    for ax, ay in left_arm:
        c.px(ax, ay, stl[5])
        c.px(ax + 1, ay, kur[3])
    # Broad left triangular fluke palm & bill tip (x=2..7, y=18..22)
    for px, py, pc in (
        (3, 18, kur[0]), (3, 19, stl[6]), (4, 19, stl[5]), (5, 19, kur[3]), (6, 19, kur[0]),
        (2, 20, kur[0]), (3, 20, stl[5]), (4, 20, kur[4]), (5, 20, kur[2]), (6, 20, kur[0]),
        (3, 21, kur[0]), (4, 21, stl[4]), (5, 21, kur[2]),
    ):
        c.px(px, py, pc)

    # Right fluke arm sweeping from crown (11,26) out-right to palm point (20,21)
    right_arm = [
        (12, 26), (13, 27), (14, 27), (15, 26), (16, 26), (17, 25), (18, 24), (19, 23),
    ]
    for ax, ay in right_arm:
        c.rect(ax - 1, ay - 1, ax + 1, ay + 1, kur[0])
    for ax, ay in right_arm:
        c.px(ax, ay - 1, stl[4])
        c.px(ax, ay, kur[3])
    # Broad right triangular fluke palm & bill tip (x=17..22, y=20..24)
    for px, py, pc in (
        (20, 20, kur[0]), (19, 21, stl[5]), (20, 21, stl[4]), (21, 21, kur[0]),
        (18, 22, stl[5]), (19, 22, kur[4]), (20, 22, kur[2]), (21, 22, kur[0]),
        (18, 23, kur[3]), (19, 23, kur[2]), (20, 23, kur[0]),
    ):
        c.px(px, py, pc)

    # Heavy crown boss & subtle rust-bronze salt oxidation glint at crown (x=10..13, y=26..28)
    c.rect(10, 26, 13, 28, kur[0])
    c.px(11, 26, stl[5])
    c.px(12, 27, cha[4])

    return c


# ---------------------------------------------------------------------------
# 7. se-w04-prt-bar (3x2 = 48x32, Class A)
# 향신료·포도주 담은 유럽식 오크 술통 3개
# Cluster of iron-hooped oak foreign trade barrels branded with merchant shipping marks.
# ---------------------------------------------------------------------------
def make_prt_bar() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    ink = R["ink"]
    stl = R["steel"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fwd = R["floorwood"]
    red = R["red"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    kin = R["kinari"]
    asp = R["asphalt"]

    # Ground contact shadows beneath 3-barrel cluster
    c.rect(3, 24, 44, 27, asp[0])
    c.rect(11, 27, 36, 30, asp[0])

    def draw_upright_barrel(cx: int, top_y: int, bot_y: int, mark_kind: str) -> None:
        # Bulged oak bilge profile: narrower at chimbs (top/bot), wider at bilge center
        mid_y = (top_y + bot_y) / 2.0
        half_h = (bot_y - top_y) / 2.0
        hoop_ys = {top_y + 3, top_y + 7, bot_y - 6, bot_y - 2}

        for y in range(top_y + 2, bot_y + 1):
            ny = (y - mid_y) / max(1.0, half_h)
            rx = int(round(7.4 - 1.5 * (ny * ny)))
            x0, x1 = cx - rx, cx + rx
            is_hoop = y in hoop_ys
            for x in range(x0, x1 + 1):
                if x in (x0, x1) or y == bot_y:
                    c.px(x, y, dwd[0] if not is_hoop else kur[0])
                    continue
                rel_x = (x - cx) / max(1.0, rx)
                if is_hoop:
                    # Riveted forged-iron barrel hoop
                    if rel_x < -0.35:
                        col = stl[5]
                    elif rel_x < 0.2:
                        col = stl[3]
                    else:
                        col = kur[2]
                    if (x - cx) in (-3, 2):
                        col = stl[6] if rel_x < 0 else stl[4]  # iron rivet head
                else:
                    # Vertical curved oak staves with crisp stave seams
                    is_seam = ((x - cx) % 3 == 0)
                    if is_seam:
                        col = dwd[2] if rel_x >= 0 else wod[2]
                    elif rel_x < -0.4:
                        col = ced[4]
                    elif rel_x < 0.15:
                        col = fwd[3]
                    elif rel_x < 0.55:
                        col = wod[3]
                    else:
                        col = dwd[2]
                c.px(x, y, col)

        # 3/4 Recessed Elliptical Oak Top Head & Chimb Rim (cx, top_y..top_y+4)
        c.ellipse(cx, top_y + 2.2, 6.2, 2.3, dwd[0])
        c.ellipse(cx, top_y + 2.2, 5.3, 1.6, ced[5])     # raised wooden chimb rim
        c.ellipse(cx, top_y + 2.5, 4.4, 1.2, fwd[3])     # recessed top oak head planks
        c.hline(cx - 3, cx + 3, top_y + 2, wod[3])       # plank joint across barrel head

        if mark_kind == "wine":
            # Red-wax sealed bung on top head & dark pyrographed merchant brand on front bilge
            c.rect(cx + 1, top_y + 2, cx + 2, top_y + 3, red[3])
            for mx, my in ((cx - 1, int(mid_y)), (cx, int(mid_y) - 1), (cx + 1, int(mid_y)), (cx, int(mid_y) + 1)):
                c.px(mx, my, ink[0])
            # Ruby port-wine stain dribble below top chimb
            c.vline(cx - 2, top_y + 5, top_y + 8, red[2])
        else:
            # White chalk shipping stencil & red Dejima tally seal on right spice barrel
            c.px(cx - 1, top_y + 2, cha[6])
            c.rect(cx - 2, int(mid_y) - 1, cx + 1, int(mid_y) + 2, kin[4])
            c.px(cx - 1, int(mid_y), red[3])
            c.px(cx, int(mid_y) + 1, ink[1])

    # 1) Back-Left Upright Oak Wine Cask (cx=11, y=3..24)
    draw_upright_barrel(11, 3, 24, "wine")

    # 2) Back-Right Upright Oak Spice Cask (cx=36, y=4..25)
    draw_upright_barrel(36, 4, 25, "spice")

    # 3) Foreground Horizontal Wine Cask Resting on Notched Timber Chocks (x=13..35, y=13..29)
    # Twin dark-oak cradle chock blocks under front & rear of horizontal barrel (y=26..29)
    for chx in (17, 29):
        c.rect(chx, 26, chx + 3, 29, dwd[0])
        c.hline(chx + 1, chx + 2, 27, wod[3])

    # Horizontal bulged oak barrel cylinder (x=15..35, cy=20.5)
    hoop_xs = {18, 22, 29, 33}
    for x in range(16, 35):
        nx = (x - 25.0) / 9.5
        ry = int(round(6.8 - 1.2 * (nx * nx)))
        y0, y1 = int(20.5 - ry), int(20.5 + ry)
        is_hoop = x in hoop_xs
        for y in range(y0, y1 + 1):
            if y in (y0, y1) or x == 34:
                c.px(x, y, kur[0] if is_hoop else dwd[0])
                continue
            rel_y = (y - 20.5) / max(1.0, ry)
            if is_hoop:
                if rel_y < -0.35:
                    col = stl[6] if y == y0 + 2 else stl[5]
                elif rel_y < 0.25:
                    col = stl[3]
                else:
                    col = kur[2]
            else:
                is_seam = ((y - 20) % 3 == 0)
                if is_seam:
                    col = wod[2] if rel_y < 0 else dwd[1]
                elif rel_y < -0.4:
                    col = ced[5]
                elif rel_y < 0.1:
                    col = fwd[4]
                elif rel_y < 0.5:
                    col = wod[3]
                else:
                    col = dwd[2]
            c.px(x, y, col)

    # Top cork bung & red wax seal on upper bilge of horizontal cask (x=25..26, y=13..15)
    c.rect(25, 13, 26, 14, red[4])
    # Pyrographed VOC/cross merchant mark on sunlit upper-front stave (x=24..27, y=17..20)
    for mx, my in ((24, 18), (25, 19), (26, 18), (25, 17), (27, 19)):
        c.px(mx, my, ink[0])

    # 3/4 Elliptical Left-Front Barrel Head & Brass Spigot Tap (cx=16.0, cy=20.5, rx=3.0, ry=5.8)
    c.ellipse(16.0, 20.5, 3.2, 6.0, dwd[0])
    c.ellipse(16.0, 20.5, 2.3, 5.0, ced[4])
    c.ellipse(16.5, 20.5, 1.6, 4.1, fwd[3])
    c.vline(16, 17, 24, wod[2])      # vertical head stave seam
    # Gleaming brass wine spigot tap & tiny ruby wine drop at lower center of front head (x=13..16, y=21..24)
    c.hline(13, 16, 22, cha[7])
    c.px(14, 21, yel[5])             # T-handle of brass tap
    c.px(13, 23, org[4])
    c.px(13, 24, red[3])             # ruby wine droplet

    return c


# ---------------------------------------------------------------------------
# 8. se-w04-prt-lnt (2x4 = 32x64, Class A)
# 항구 방파제 대형 석조 등대(도묘다이)
# Weathered coastal granite Edo lighthouse pillar glowing bright amber above a tiled cap.
# ---------------------------------------------------------------------------
def make_prt_lnt() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    kur = R["kuro"]
    stn = R["stone"]
    flg = R["flagstone"]
    kaw = R["kawara"]
    ibu = R["ibushi"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    whi = R["white"]
    aka = R["aka"]
    mos = R["moss"]
    wod = R["wood"]
    dwd = R["darkwood"]
    asp = R["asphalt"]

    # Ground contact shadow beneath wide granite breakwater plinth
    c.rect(2, 60, 29, 62, asp[0])
    c.hline(4, 27, 63, asp[1])

    # --- 1) Stepped Battered Breakwater Granite Plinth Base (x=3..28, y=50..61) ---
    # Lower tier (x=3..28, y=56..61)
    c.rect(3, 56, 28, 61, stn[0])
    c.hline(4, 26, 56, stn[5])       # 3/4 top stone step ledge
    c.rect(4, 57, 27, 60, stn[2])
    for sx in (11, 20):
        c.vline(sx, 57, 60, stn[1])
    # Sea-spray coastal moss along damp lower stone joints
    for mx, my, mc in ((4, 60, mos[2]), (5, 59, mos[3]), (6, 60, mos[2]), (25, 60, mos[1]), (26, 59, mos[2]), (27, 60, mos[1])):
        c.px(mx, my, mc)

    # Upper plinth tier (x=5..26, y=50..55)
    c.rect(5, 50, 26, 55, stn[0])
    c.hline(6, 24, 50, stn[5])
    c.hline(6, 25, 51, stn[4])
    c.rect(6, 52, 25, 55, stn[3])
    c.rect(19, 52, 25, 55, stn[2])   # right-side shade
    for sx in (10, 16, 21):
        c.vline(sx, 52, 55, stn[1])

    # --- 2) Tapered Weathered Coastal Granite Pillar Shaft (x=6..25, y=28..50) ---
    for y in range(28, 50):
        t = (y - 28) / 22.0
        half_w = int(round(7.5 + 1.8 * t))  # widens gracefully from 15px at top to 19px at base
        x0, x1 = 15 - half_w, 16 + half_w
        is_course = ((y - 28) % 4 == 0)
        course_idx = (y - 28) // 4
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                c.px(x, y, stn[0])
            elif is_course:
                c.px(x, y, stn[1])
            else:
                # Left sunlit ashlar granite, center midtone, right coastal shadow
                if x <= x0 + 3:
                    col = stn[5] if (x + y) % 5 != 0 else stn[6]
                elif x <= 17:
                    col = stn[4] if (x * 3 + y) % 7 != 0 else flg[3]
                elif x <= x1 - 3:
                    col = stn[3]
                else:
                    col = stn[2]
                # Staggered vertical ashlar block joints
                joint_a = 12 if course_idx % 2 == 0 else 15
                joint_b = 19 if course_idx % 2 == 0 else 21
                if x in (joint_a, joint_b):
                    col = stn[1]
                c.px(x, y, col)

    # Small recessed oil-keeper timber maintenance door / plaque set into granite shaft (x=13..18, y=38..44)
    c.rect(13, 38, 18, 44, stn[0])
    c.rect(14, 39, 17, 43, dwd[2])
    c.vline(14, 39, 43, wod[3])
    c.px(16, 41, cha[6])             # tiny brass latch

    # Subtle weathered lichen patch on middle shaft course
    c.px(9, 46, mos[3])
    c.px(10, 47, mos[2])

    # --- 3) Tiled Intermediate Eaves Skirt / Tiled Cap Collar (x=4..27, y=22..28) ---
    # Authentic Edo Tomyodai tiered silhouette: flared kawara-tiled skirt collar supporting upper beacon gallery!
    # This ensures the bright amber beacon glows clearly ABOVE a tiled cap AND beneath a top weather finial/cap.
    for ry, (rx0, rx1) in enumerate(((7, 24), (6, 25), (5, 26), (4, 27), (4, 27))):
        yy = 22 + ry
        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1) or ry == 4:
                c.px(x, yy, kaw[0])
            elif ry == 0:
                # Warm amber bounce-light catching the upper ridge of the tiled cap!
                c.px(x, yy, cha[6] if 10 <= x <= 21 else kaw[5])
            else:
                # Ribbed ibushi-kawara roof tiles
                is_rib = ((x - rx0) % 2 == 0)
                if x < 16:
                    col = ibu[5] if is_rib else kaw[3]
                else:
                    col = ibu[3] if is_rib else kaw[2]
                if ry == 1 and 11 <= x <= 20:
                    col = cha[5] if is_rib else kaw[4]  # warm amber reflection on tiles
                c.px(x, yy, col)
    # Upturned corner eaves highlight & under-eave stone bracket shadow (y=27)
    c.px(4, 25, ibu[6])
    c.px(27, 25, ibu[4])
    c.hline(7, 24, 27, stn[1])

    # --- 4) Glowing Bright-Amber Harbor Beacon Chamber Above the Tiled Cap (x=7..24, y=10..21) ---
    # Stone gallery sill & low protective iron railing at base of firebox (x=7..24, y=20..21)
    c.rect(7, 20, 24, 21, stn[1])
    c.hline(8, 23, 20, cha[6])       # warm golden light spilling onto stone sill

    # Blazing golden-amber oil/fire beacon chamber (x=8..23, y=11..19)
    c.rect(8, 11, 23, 19, kur[0])
    for y in range(12, 20):
        for x in range(9, 23):
            dx = abs(x - 15.5)
            dy = abs(y - 15.5)
            dist = dx * 0.8 + dy * 0.9
            if dist <= 1.8:
                col = whi[6]         # white-hot oil flame core
            elif dist <= 3.2:
                col = yel[5]         # bright lemon-amber flame
            elif dist <= 4.8:
                col = org[5]         # rich glowing amber
            elif dist <= 6.2:
                col = org[4]         # deep warm lantern orange
            else:
                col = aka[5]
            c.px(x, y, col)

    # Corner granite posts & thin iron wind-lattice mullion bars framing the blazing amber light
    c.vline(8, 11, 19, stn[2])
    c.vline(9, 11, 19, cha[6])       # warm inner stone edge
    c.vline(22, 11, 19, org[3])
    c.vline(23, 11, 19, stn[1])
    # Slender dark-iron lattice muntins so the bright amber beacon dominates
    c.vline(13, 12, 19, kur[1])
    c.vline(18, 12, 19, kur[1])
    c.hline(10, 21, 15, org[3])
    c.px(15, 15, whi[6])             # keep central flame unbroken & vivid!
    c.px(16, 15, whi[6])

    # --- 5) Upper Curved Kawara Canopy Cap & Bronze Hoju Flame Finial (x=5..26, y=2..11) ---
    for ry, (rx0, rx1) in enumerate(((12, 19), (10, 21), (8, 23), (6, 25), (5, 26))):
        yy = 6 + ry
        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1):
                c.px(x, yy, kaw[0])
            elif ry == 4:
                # Underside of upper eaves illuminated warm gold by beacon below
                c.px(x, yy, cha[5] if 9 <= x <= 22 else kaw[1])
            else:
                is_rib = ((x - rx0) % 2 == 1)
                if x < 16:
                    col = ibu[6] if (ry == 0 and is_rib) else (ibu[5] if is_rib else kaw[3])
                else:
                    col = ibu[4] if is_rib else kaw[2]
                c.px(x, yy, col)
    c.px(5, 9, ibu[6])
    c.px(26, 9, ibu[4])

    # Bronze Hoju jewel finial atop the lighthouse roof peak (x=14..17, y=2..5)
    c.rect(14, 4, 17, 5, cha[4])
    c.rect(15, 2, 16, 4, cha[7])
    c.px(15, 2, yel[5])

    return c


# ---------------------------------------------------------------------------
# 9. se-w04-prt-sign (2x3 = 32x48, Class A)
# 데지마 항만 출입 통제 다국어 목판 표지
# Roofed wooden harbor noticeboard posted with official port inspection rules.
# ---------------------------------------------------------------------------
def make_prt_sign() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    ink = R["ink"]
    stl = R["steel"]
    stn = R["stone"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fwd = R["floorwood"]
    kin = R["kinari"]
    crm = R["cream"]
    kaw = R["kawara"]
    ibu = R["ibushi"]
    red = R["red"]
    nav = R["navy"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Ground contact shadow beneath stone footing blocks
    c.rect(4, 43, 27, 45, asp[0])
    c.hline(6, 25, 46, asp[1])

    # --- 1) Granite Footing Blocks & Twin Square Hinoki Posts (y=13..44) ---
    # Carved stone foundation bases (tsuka-ishi) under left & right posts (y=39..44)
    for sx0 in (5, 21):
        c.rect(sx0, 39, sx0 + 5, 44, stn[0])
        c.hline(sx0 + 1, sx0 + 4, 39, stn[5])
        c.rect(sx0 + 1, 40, sx0 + 4, 43, stn[3] if sx0 == 5 else stn[2])

    # Horizontal lower timber tie-beam & protective picket cross-rail (x=8..23, y=36..38)
    c.rect(8, 36, 23, 38, dwd[0])
    c.hline(9, 22, 36, ced[4])
    c.hline(9, 22, 37, wod[3])

    # Twin sturdy upright cedar posts (x=6..9 and x=22..25, y=13..40)
    for px0 in (6, 22):
        c.rect(px0, 13, px0 + 3, 40, dwd[0])
        c.vline(px0 + 1, 14, 39, ced[4] if px0 == 6 else wod[3])
        c.vline(px0 + 2, 14, 39, wod[3] if px0 == 6 else dwd[2])
        # Black forged-iron kanagu wrap bands at base & mid-post
        for iy in (16, 29, 38):
            c.hline(px0, px0 + 3, iy, kur[1])
            c.px(px0 + 1, iy, stl[4])

    # --- 2) Official Multilingual Dejima Kosatsu Proclamation Board (x=5..26, y=15..30) ---
    # Molded dark-cedar outer frame around main noticeboard
    c.rect(5, 15, 26, 29, dwd[0])
    c.frame(6, 16, 25, 28, wod[3])
    c.hline(6, 24, 16, ced[4])
    # Pale aged hinoki wood writing tablet (x=7..24, y=17..27)
    c.rect(7, 17, 24, 27, ced[6])
    for ty in (19, 22, 25):
        c.hline(7, 24, ty, kin[4])   # subtle horizontal wood grain

    # Vertical divider separating Edo Bugyo kanji edict (right) & Dutch/Portuguese rules (left)
    c.vline(16, 17, 27, wod[3])

    # Right half (x=17..24, y=17..27): Vertical Japanese Kanji proclamation + vermilion Bugyo seal
    c.rect(22, 18, 23, 19, red[3])   # top-right official vermilion Shogunate stamp
    for col_x in (23, 21, 19, 18):
        for ky in range(18, 27):
            if col_x == 23 and ky <= 20:
                continue
            if (ky + col_x) % 2 == 0 and ky != 26:
                c.px(col_x, ky, ink[0] if ky % 3 != 0 else ink[2])
    c.rect(18, 25, 19, 26, red[2])   # lower red verification seal

    # Left half (x=7..15, y=17..27): Horizontal Dutch / VOC Roman-script port entry rules
    c.hline(8, 13, 18, nav[1])       # bold header ("DEJIMA...")
    for row_y, end_x in ((20, 14), (22, 15), (24, 13), (26, 14)):
        for rx in range(8, end_x + 1):
            if (rx + row_y) % 4 != 2:
                c.px(rx, row_y, ink[1] if rx % 2 == 0 else ink[2])
    # Small blue-and-gold VOC wax badge at bottom left
    c.px(8, 26, red[3])
    c.px(9, 26, cha[6])

    # --- 3) Two Hanging Wooden Port Inspection & Contraband Tally Tags Below Main Board (y=30..35) ---
    # Left hanging wooden tag (x=10..14, y=30..35)
    c.px(12, 29, stl[4])             # iron hook
    c.rect(10, 30, 14, 35, dwd[1])
    c.rect(11, 31, 13, 34, crm[5])
    c.px(12, 31, red[3])             # red warning mark
    c.vline(12, 32, 34, ink[1])

    # Right hanging wooden tag (x=17..21, y=30..35)
    c.px(19, 29, stl[4])
    c.rect(17, 30, 21, 35, dwd[1])
    c.rect(18, 31, 20, 34, ced[5])
    c.hline(18, 20, 32, ink[1])
    c.hline(18, 19, 33, nav[2])

    # --- 4) 3/4 Pitched Gabled Wood-and-Kawara Shelter Roof (x=2..29, y=4..15) ---
    # Heavy ridge pole with brass end-caps (x=3..28, y=4..6)
    c.rect(3, 4, 28, 6, kaw[0])
    c.hline(4, 27, 4, ibu[6])        # sunlit top ridge crest
    c.hline(4, 27, 5, kaw[3])
    c.rect(3, 4, 4, 6, cha[7])       # left gilded ridge cap
    c.rect(27, 4, 28, 6, cha[6])     # right gilded ridge cap

    # Front-facing 3/4 sloped roof plane (x=2..29, y=7..13) with vertical cypress board/tile ribs
    for ry in range(7, 14):
        spread = (ry - 6) // 3
        rx0 = max(2, 3 - spread)
        rx1 = min(29, 28 + spread)
        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1) or ry == 13:
                c.px(x, ry, dwd[0])
            else:
                is_seam = ((x - 3) % 3 == 0)
                if is_seam:
                    col = dwd[1]
                elif ry <= 8:
                    col = ced[4] if x < 20 else wod[4]
                elif ry <= 10:
                    col = wod[4] if x < 20 else wod[3]
                else:
                    col = wod[3] if x < 18 else dwd[2]
                c.px(x, ry, col)

    # Crisp sunlit front eave board & under-eave shadow onto posts/sign (y=12..14)
    c.hline(3, 28, 12, ced[4])
    c.hline(5, 26, 14, dwd[0])

    return c


# ---------------------------------------------------------------------------
# 10. se-w04-prt-deck (4x2 = 64x32, Class C, decal: true)
# 항구 젖은 방파제 화강암 블록·밧줄(바닥)
# Walkable damp coastal stone quay slabs with coiled weathered ship rope.
# ---------------------------------------------------------------------------
def make_prt_deck() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    stn = R["stone"]
    flg = R["flagstone"]
    pav = R["pavement"]
    til = R["tile"]
    gls = R["glass"]
    stl = R["steel"]
    mos = R["moss"]
    strw = R["straw"]
    yel = R["yellow"]
    cha = R["cha"]
    dwd = R["darkwood"]

    # --- 1) Walkable Coastal Granite Quay Slab Apron (x=1..62, y=1..30) ---
    c.rect(1, 1, 62, 30, stn[0])
    c.px(1, 1, None)
    c.px(62, 1, None)
    c.px(1, 30, None)
    c.px(62, 30, None)

    # Staggered heavy rectangular harbor granite courses:
    # Row 0 (y=2..9), Row 1 (y=11..20), Row 2 (y=22..29)
    slab_rows = [
        (2, 9, [(2, 17), (19, 34), (36, 50), (52, 61)]),
        (11, 20, [(2, 11), (13, 28), (30, 45), (47, 61)]),
        (22, 29, [(2, 19), (21, 37), (39, 53), (55, 61)]),
    ]

    # Damp seawater sheen zones across the granite quay (salt-spray wet stone)
    def is_damp_zone(x: int, y: int) -> int:
        # Wet puddle 1 around left-center slabs (cx=23, cy=16), wet patch 2 near right edge (cx=53, cy=9)
        d1 = ((x - 23) / 10.0) ** 2 + ((y - 16) / 6.5) ** 2
        d2 = ((x - 52) / 8.0) ** 2 + ((y - 8) / 5.0) ** 2
        if d1 <= 0.55 or d2 <= 0.45:
            return 2  # glossy seawater film
        if d1 <= 1.05 or d2 <= 0.95:
            return 1  # damp darkened granite halo
        return 0

    for y0, y1, blocks in slab_rows:
        for idx, (x0, x1) in enumerate(blocks):
            tone_shift = (idx + y0) % 2
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    wet = is_damp_zone(x, y)
                    if wet == 2:
                        # Wet seawater puddle sheen on flat granite slab
                        if y == y0 or x == x0:
                            col = til[4]
                        elif (x + y * 2) % 9 == 0:
                            col = gls[5]     # cool harbor sky specular glint on wet stone
                        else:
                            col = til[2] if (x + y) % 3 != 0 else pav[2]
                    elif wet == 1:
                        # Damp salt-darkened coastal granite
                        if y == y0 or x == x0:
                            col = pav[4]
                        elif y == y1 or x == x1:
                            col = pav[1]
                        else:
                            col = pav[2] if (x * 3 + y) % 5 != 0 else flg[2]
                    else:
                        # Dry sunlit weathered harbor granite slab with crisp top-left bevel
                        if y == y0 and x < x1:
                            col = stn[5] if tone_shift == 0 else stn[6]
                        elif x == x0 and y < y1:
                            col = stn[5]
                        elif y == y1 or x == x1:
                            col = flg[2]
                        else:
                            base = stn[4] if tone_shift == 0 else flg[4]
                            speck = stn[3] if (x * 5 + y * 3) % 7 == 0 else (stn[5] if (x + y * 3) % 11 == 0 else base)
                            col = speck
                    c.px(x, y, col)

    # Recessed mortar joints & coastal green sea-moss in damp slab crevices
    for y_joint in (10, 21):
        c.hline(2, 61, y_joint, stn[1])
    for mx, my, mc in (
        (17, 10, mos[2]), (18, 10, mos[3]), (19, 10, mos[2]),
        (12, 14, mos[2]), (12, 15, mos[3]),
        (29, 20, mos[2]), (30, 21, mos[3]), (31, 21, mos[2]),
        (51, 10, mos[2]), (54, 22, mos[2]), (54, 23, mos[3]),
        (5, 21, mos[2]), (6, 21, mos[3]),
    ):
        c.px(mx, my, mc)

    # --- 2) Flush Recessed Iron Mooring Ring Set Into Left Granite Slab (x=8..14, y=13..18) ---
    c.rect(8, 13, 10, 16, kur[1])    # recessed iron eye-plate socket
    c.px(8, 13, stl[4])
    # Flat iron mooring ring resting flush on stone
    ring_pts = [
        (10, 14, stl[5]), (11, 13, stl[5]), (12, 13, stl[4]), (13, 14, kur[3]),
        (13, 15, kur[2]), (12, 16, kur[2]), (11, 16, stl[3]), (10, 15, stl[4]),
    ]
    for rx, ry, rc in ring_pts:
        c.px(rx, ry, rc)

    # --- 3) Flat Coiled Weathered Hemp Ship Hawser Rope on Right-Center Quay (x=34..54, y=12..26) ---
    # Subtle contact shadow directly around flat rope coil
    c.ellipse(44.5, 19.5, 7.6, 5.2, pav[1])

    # Three concentric flat braided hemp turns (rx=7.0..2.2, ry=4.6..1.5)
    for y in range(14, 26):
        for x in range(37, 53):
            dx = (x - 44.5) / 7.0
            dy = (y - 19.2) / 4.5
            r = math.sqrt(dx * dx + dy * dy)
            if 0.18 <= r <= 1.02:
                # Concentric rope turns separated by dark coil grooves
                turn_phase = (r * 3.2) % 1.0
                twist = (x + y) % 2
                if turn_phase < 0.24:
                    col = dwd[2]     # groove between coiled rope turns
                elif dy < -0.15 or dx < -0.2:
                    col = yel[4] if (twist == 0 and turn_phase > 0.55) else strw[4]
                else:
                    col = strw[3] if twist == 0 else cha[5]
                c.px(x, y, col)

    # Trailing loose rope tail snaking flat from the coil across the granite toward the left mooring ring (x=24..38, y=20..24)
    rope_tail = [
        (38, 22), (37, 22), (36, 23), (35, 23), (34, 23), (33, 23),
        (32, 22), (31, 22), (30, 21), (29, 21), (28, 21), (27, 22), (26, 22),
    ]
    for idx, (tx, ty) in enumerate(rope_tail):
        c.px(tx, ty + 1, pav[1])     # 1px flat rope contact shadow
        c.px(tx, ty, yel[4] if idx % 2 == 0 else strw[3])
    # Whipped red-hemp rope end seizing at (25..26, 22)
    c.px(25, 22, cha[6])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w04-prt-ship", 5, 3, "Class A", make_prt_ship),
    ("se-w04-prt-can", 3, 2, "Class A", make_prt_can),
    ("se-w04-prt-crgo", 3, 2, "Class A", make_prt_crgo),
    ("se-w04-prt-desk", 3, 2, "Class A", make_prt_desk),
    ("se-w04-prt-case", 3, 3, "Class A", make_prt_case),
    ("se-w04-prt-anc", 2, 2, "Class A", make_prt_anc),
    ("se-w04-prt-bar", 3, 2, "Class A", make_prt_bar),
    ("se-w04-prt-lnt", 2, 4, "Class A", make_prt_lnt),
    ("se-w04-prt-sign", 2, 3, "Class A", make_prt_sign),
    ("se-w04-prt-deck", 4, 2, "Class C (decal)", make_prt_deck),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 356, 332
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 18, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Sengoku/Edo se04_ninja_port_festival - Batch se04_b02 Nanban Trade Port & Dejima Wharf (4x QA + 1x | sengoku-edo.json)",
        fill=(238, 234, 228, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 28, 38, 255),
            outline=(76, 66, 86, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (48, 44, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(58, 54, 70, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(78, 72, 92, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(78, 72, 92, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(108, 96, 118, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(44, 40, 54, 255),
            outline=(104, 94, 118, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("se-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(242, 238, 232, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(176, 166, 184, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size {(canvas.w, canvas.h)}"
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        assert rep.ok, f"{item_id} failed verification: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
