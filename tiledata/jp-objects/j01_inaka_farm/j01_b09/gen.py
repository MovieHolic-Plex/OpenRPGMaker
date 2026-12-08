#!/usr/bin/env python3
"""
J01 (j01_inaka_farm) — Batch j01_b09
Mountain Village, Forestry, Disaster Radio, Village Boundary & Rural Signage (10 sprites)
Blank-slate 1-Pass pixel-art generator locked 100% to fable-city.json (pv=0, av=0, #000000=0px).
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    RAW_PAL = json.load(f)["ramps"]

PAL: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_to_rgba(c) for c in v] for k, v in RAW_PAL.items()
}
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}
assert (0, 0, 0) not in ALLOWED_RGB, "Palette must not contain pure black"

TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, color)

    def hline(self, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, color)

    def vline(self, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, color)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, color: tuple[int, int, int, int]) -> None:
        x_min = int(cx - rx - 1)
        x_max = int(cx + rx + 1)
        y_min = int(cy - ry - 1)
        y_max = int(cy + ry + 1)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / rx if rx > 0 else 0
                dy = (y - cy) / ry if ry > 0 else 0
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, color)

    def shadow_band(self, x0: int, x1: int, y0: int, y1: int) -> None:
        """Grounded opaque 3/4 drop shadow (only where transparent)."""
        k0, k1 = PAL["kuro"][0], PAL["kuro"][1]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
                    edge = (x == x0 or x == x1 or y == y1)
                    self.px[x, y] = k1 if edge else k0

    def save(self, path: Path) -> None:
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"Alpha violation at ({x},{y}): {a}"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"Pure black at ({x},{y})"
                    assert (r, g, b) in ALLOWED_RGB, f"Palette violation at ({x},{y}): {(r,g,b)}"
        self.img.save(path, "PNG")


# ---------------------------------------------------------------------------
# 1. jp-j01-log-pile-forestry (4x2 = 64x32, Form-Class A)
# Mountain forestry-road landing stacked high with freshly felled Japanese
# cedar (sugi) logs showing warm pale cut end-rings and textured reddish bark.
# ---------------------------------------------------------------------------
def build_log_pile_forestry() -> Canvas:
    c = Canvas(64, 32)
    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    aka = PAL["aka"]
    brick = PAL["brick"]
    moss = PAL["moss"]
    steel = PAL["steel"]
    orange = PAL["orange"]

    # Ground shadow under sleeper skids and log pile
    c.shadow_band(3, 61, 28, 30)
    c.shadow_band(5, 62, 29, 31)

    # Horizontal ground sleeper skids (枕木) under the pile
    c.rect(5, 27, 58, 29, dwood[1])
    c.hline(5, 58, 27, wood[2])
    for sx in (11, 49):
        c.rect(sx, 27, sx + 4, 30, dwood[2])
        c.rect(sx + 1, 28, sx + 3, 29, cedar[3])

    def draw_sugi_end(cx: int, cy: int, r: int, chalk: bool = False) -> None:
        """Large Sugi tree-trunk circular cut face: reddish bark rim, pale sapwood, rosy concentric heartwood."""
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                d2 = dx * dx + dy * dy
                if d2 <= r * r + 2:
                    px, py = cx + dx, cy + dy
                    if d2 >= (r - 1) * (r - 1) + 2:
                        # Fibrous reddish-brown cedar bark rim
                        col = dwood[1] if (dx + dy > 1) else brick[2]
                    elif d2 >= (r - 2) * (r - 2) + 2:
                        # Pale cream/white Sugi sapwood ring (白太)
                        col = cream[6] if (dx + dy <= 0) else cream[4]
                    elif d2 >= 5:
                        # Outer heartwood growth ring
                        col = cedar[4] if ((dx + dy) % 2 == 0) else aka[5]
                    elif d2 >= 2:
                        # Rich pinkish-red Sugi inner heartwood (赤身)
                        col = aka[3] if (dx + dy > 0) else aka[4]
                    else:
                        # Dark pith center
                        col = brick[2]
                    c.set(px, py, col)
        if chalk:
            # Forestry orange chalk mark on log face
            c.set(cx + 1, cy - 1, orange[4])
            c.set(cx, cy - 1, orange[5])

    # Dark crevice core behind stacked trunks so zero pinholes appear
    c.rect(6, 13, 57, 28, dwood[0])
    c.rect(10, 8, 53, 14, dwood[0])

    # --- 3/4 RECEDING BARK CYLINDERS FOR OUTER LOWER-TIER TRUNKS (left x=10, right x=54) ---
    for cx in (10, 54):
        for y in range(9, 23):
            for dx in range(-4, 5):
                grain = (y + cx) % 5
                if dx == -4:
                    col = dwood[2]
                elif dx in (-3, -2):
                    col = cedar[3] if grain in (0, 1) else brick[3]
                elif dx in (-1, 0, 1):
                    col = brick[3] if grain != 2 else wood[3]
                elif dx in (2, 3):
                    col = wood[2] if grain != 3 else dwood[3]
                else:
                    col = dwood[1]
                c.set(cx + dx, y, col)
        c.hline(cx - 3, cx + 2, 9, wood[3])

    # --- 3/4 TOP DECK: 5 MASSIVE SUGI BARK BARRELS RECEDING FRONT-TO-BACK (y=2..15, 13px Class A top!) ---
    # 5 thick trunks (9px diameter each, centers 14, 23, 32, 41, 50) packed tightly in pyramid top!
    upper_xs = [14, 23, 32, 41, 50]
    for idx, cx in enumerate(upper_xs):
        y_back = 2 + (idx % 2)
        for y in range(y_back, 16):
            for dx in range(-4, 5):
                grain = (y + idx * 3) % 6
                if dx == -4:
                    col = dwood[2] if y > y_back + 1 else TRANSPARENT
                elif dx == -3:
                    col = wood[3] if grain == 0 else brick[3]
                elif dx in (-2, -1):
                    # Sunlit upper-left crown of each cedar bark cylinder!
                    col = cedar[4] if grain in (1, 2) else brick[4]
                elif dx in (0, 1):
                    col = brick[3] if grain != 4 else wood[4]
                elif dx == 2:
                    col = wood[2] if grain != 2 else brick[2]
                elif dx == 3:
                    col = dwood[3] if grain != 0 else dwood[2]
                else:
                    col = dwood[1] if y > y_back + 1 else TRANSPARENT
                if col != TRANSPARENT:
                    c.set(cx + dx, y, col)
        # Rounded rear cylinder crown at y_back
        c.hline(cx - 2, cx + 2, y_back, brick[3])
        c.hline(cx - 1, cx + 1, y_back, cedar[4])

    # Steel forestry binding wire cable & moss patches across the 3/4 top bark deck (y=7)
    for x in range(11, 54):
        if c.get(x, 7)[3] == 255:
            c.set(x, 7, steel[4] if (x % 3 != 0) else steel[2])
    for mx, my in [(19, 5), (20, 5), (38, 4), (39, 5), (48, 8)]:
        c.set(mx, my, moss[3] if (mx % 2 == 0) else moss[2])

    # --- FRONT STACK OF LARGE SUGI CUT END-RINGS (Bottom 6 trunks + Upper 5 trunks) ---
    bottom_xs = [10, 19, 28, 37, 46, 54]
    for i, cx in enumerate(bottom_xs):
        draw_sugi_end(cx, 24, 4, chalk=(i in (1, 4)))

    for i, cx in enumerate(upper_xs):
        draw_sugi_end(cx, 16, 4, chalk=(i == 2))

    # White forestry lot tag stapled onto center-left log end
    c.rect(22, 15, 23, 16, PAL["white"][6])
    c.set(23, 16, PAL["blue"][3])

    # --- LEFT & RIGHT VERTICAL TIMBER STANCHION STAKES (止め杭) ---
    for px_left in (3, 59):
        c.rect(px_left, 8, px_left + 2, 29, wood[2])
        c.vline(px_left, 9, 28, cedar[4])
        c.vline(px_left + 2, 9, 28, dwood[1])
        c.hline(px_left, px_left + 2, 7, cream[4])
        c.hline(px_left, px_left + 1, 8, cedar[5])
        c.set(px_left - 1 if px_left < 10 else px_left + 3, 28, moss[3])
        c.set(px_left, 29, moss[2])

    return c


# ---------------------------------------------------------------------------
# 2. jp-j01-shiitake-log-rack (3x2 = 48x32, Form-Class C)
# Shady woodland-edge slanted rows of mossy oak hodagi logs sprouting
# plump brown shiitake mushrooms along the bark.
# ---------------------------------------------------------------------------
def build_shiitake_log_rack() -> Canvas:
    c = Canvas(48, 32)
    dwood = PAL["darkwood"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cha = PAL["cha"]
    cream = PAL["cream"]
    kinari = PAL["kinari"]
    moss = PAL["moss"]
    foliage = PAL["foliage"]
    straw = PAL["straw"]
    soil = PAL["soil"]

    # Woodland shady ground bed & cast shadow
    c.shadow_band(3, 45, 27, 30)
    for x in range(5, 43):
        if (x * 7) % 5 in (0, 1):
            c.set(x, 28, moss[1])
        if (x * 3) % 7 == 0:
            c.set(x, 29, soil[1])

    # Subtle dark rear A-frame counter-logs (合掌組み後ろ列 — kept dark so foreground logs pop!)
    for rx in (14, 24, 34):
        for step in range(19):
            y = 7 + step
            bx = rx + 1 + (step // 7)
            c.set(bx - 1, y, dwood[1])
            c.set(bx, y, dwood[1] if step % 4 else moss[0])
            c.set(bx + 1, y, dwood[0])

    # Left & Right crossed wooden A-frame end trestles (叉木支柱)
    for sx in (4, 42):
        for dy in range(20):
            y = 8 + dy
            c.set(sx + 1 - (dy // 9), y, wood[3])
            c.set(sx + 2 - (dy // 9), y, dwood[1])
            c.set(sx + (dy // 8), y, dwood[2])

    # Horizontal oak crossbar rail (横木) at y=9..11
    c.rect(2, 9, 45, 11, dwood[2])
    c.hline(2, 45, 9, wood[4])
    c.hline(2, 45, 10, wood[3])
    c.hline(2, 45, 11, dwood[0])
    c.rect(2, 9, 3, 11, cream[4])
    c.set(2, 10, cedar[4])

    # Straw rope lashings at left and right trestle joints
    for lx in (5, 42):
        c.rect(lx - 1, 9, lx + 1, 11, straw[3])
        c.set(lx, 9, straw[5])

    # Foreground: 4 thick, cleanly separated slanted mossy kunugi-oak hodagi logs (5px wide each!)
    front_logs = [10, 19, 28, 37]
    for idx, lx in enumerate(front_logs):
        y_top = 5 + (idx % 2)
        for step in range(24 - (idx % 2)):
            y = y_top + step
            # Crisp slanted lean: top rests right-back on rail, base planted forward-left
            cx = lx - (step // 7)
            furrow = (y + idx * 3) % 5
            c.set(cx - 2, y, dwood[2] if furrow == 0 else wood[2])
            c.set(cx - 1, y, wood[4] if furrow in (1, 2) else wood[3])
            c.set(cx, y, wood[3] if furrow != 3 else dwood[3])
            c.set(cx + 1, y, dwood[3] if furrow != 1 else wood[2])
            c.set(cx + 2, y, dwood[1])

            # Lush woodland moss cushions on oak bark
            if (step + idx * 2) % 7 in (2, 3) and step > 3:
                c.set(cx - 1, y, moss[3])
                c.set(cx, y, moss[2])
            if (step + idx) % 9 == 6:
                c.set(cx - 2, y, moss[2])
                c.set(cx + 1, y, foliage[2])

        # Elliptical 3/4 sawn oak top face of each leaning hodagi log (5x3 oval with radial crack!)
        c.hline(lx - 1, lx + 1, y_top - 1, cream[5])
        c.hline(lx - 2, lx + 2, y_top, cream[3])
        c.hline(lx - 1, lx + 1, y_top + 1, cedar[4])
        c.set(lx, y_top, wood[2])  # oak heartwood pith crack

    # Plump umbrella-capped brown Shiitake mushrooms jutting clearly off log sides & fronts!
    def draw_shiitake(mx: int, my: int, side: int = 0) -> None:
        """Draw a crisp domed chestnut-brown shiitake cap with subtle tucked cream gill line."""
        # Tucked short cream gill/stem (only 2px wide so it never looks blotchy!)
        st_x = mx if side >= 0 else mx + 1
        c.hline(st_x, st_x + 1, my + 2, kinari[5])
        # Rich domed shiitake cap (5px wide x 2px tall + 3px crown)
        c.hline(mx - 1, mx + 1, my - 1, cha[5])
        c.hline(mx - 2, mx + 2, my, cha[4])
        c.hline(mx - 2, mx + 2, my + 1, cha[2])
        # Top-left highlight + donko white crack fleck + dark underside rim
        c.set(mx - 1, my - 1, cha[6])
        c.set(mx, my, cream[5])
        c.set(mx - 2, my, cha[5])
        c.set(mx + 2, my + 1, cha[1])

    # Place mushrooms so several project cleanly out into the dark gaps beyond log silhouettes!
    mushrooms = [
        (7, 14, -1),    # juts off left edge of log 1!
        (11, 21, 1),    # juts off right edge of log 1!
        (17, 16, -1),   # juts left of log 2
        (20, 23, 1),    # front-right of log 2
        (26, 13, -1),   # upper-left of log 3
        (29, 19, 1),    # juts right of log 3
        (26, 24, -1),   # lower-left of log 3
        (35, 15, -1),   # juts left of log 4
        (39, 21, 1),    # juts off right edge of log 4!
    ]
    for mx, my, side in mushrooms:
        draw_shiitake(mx, my, side)

    # Woodland fern / moss tufts at base corners
    for fx in (3, 43):
        c.set(fx, 27, foliage[3])
        c.set(fx + 1, 27, moss[3])
        c.set(fx, 28, foliage[1])
        c.set(fx + 1, 28, foliage[2])

    return c


# ---------------------------------------------------------------------------
# 3. jp-j01-charcoal-kiln-dome (3x2 = 48x32, Form-Class A)
# Traditional Japanese mountain clay-and-stone domed charcoal kiln (sumigama)
# with arched dark firebox door, stubby flue chimney, and stacked oak logs.
# ---------------------------------------------------------------------------
def build_charcoal_kiln_dome() -> Canvas:
    c = Canvas(48, 32)
    stone = PAL["stone"]
    flag = PAL["flagstone"]
    soil = PAL["soil"]
    earth = PAL["earth"]
    cream = PAL["cream"]
    kuro = PAL["kuro"]
    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    cedar = PAL["cedar"]
    moss = PAL["moss"]
    red = PAL["red"]
    orange = PAL["orange"]
    cwhite = PAL["coolwhite"]
    steel = PAL["steel"]

    # Grounded 3/4 cast shadow
    c.shadow_band(3, 46, 28, 30)
    c.shadow_band(5, 46, 29, 31)

    # --- STUBBY REAR FLUE CHIMNEY PIPE (排煙煙突 at back-left x=6..10, y=2..12) ---
    c.rect(6, 4, 10, 12, stone[1])
    c.vline(7, 4, 11, stone[4])
    c.vline(8, 4, 11, stone[3])
    c.vline(9, 4, 11, stone[2])
    # Elliptical 3/4 chimney collar & dark flue opening
    c.hline(6, 10, 3, stone[5])
    c.hline(6, 10, 4, stone[3])
    c.hline(7, 9, 3, kuro[0])
    # Gentle woodsmoke puff rising from chimney
    c.set(8, 1, cwhite[4])
    c.set(9, 1, cwhite[5])
    c.set(9, 2, cwhite[3])
    c.set(10, 0, cwhite[4])

    # --- KILN MAIN BODY: Class A 3/4 Earthen Clay Dome (y=5..16) + Stone Base Wall (y=16..29) ---
    # Dome spans x=3..35, centered at cx=19
    cx_dome = 19.0
    # Draw baked mountain-clay 3/4 top dome (y=5..16, 11px deep upper dome surface!)
    for y in range(5, 18):
        t = (y - 5) / 12.0
        half_w = int(8 + 8.5 * (1.0 - (1.0 - min(1.0, t * 1.25)) ** 2) ** 0.5)
        x0 = max(3, int(cx_dome - half_w))
        x1 = min(35, int(cx_dome + half_w))
        for x in range(x0, x1 + 1):
            # 3/4 top-left illumination across spherical clay dome
            nx = (x - (cx_dome - 4)) / 16.0
            ny = (y - 8) / 10.0
            light = nx * nx + ny * ny
            if x == x0 or y == 5:
                col = soil[2]
            elif x == x1:
                col = soil[0]
            elif light < 0.22:
                col = cream[3]
            elif light < 0.55:
                col = earth[5]
            elif light < 1.05:
                col = earth[3]
            elif light < 1.65:
                col = soil[3]
            else:
                col = soil[1]
            c.set(x, y, col)

    # Baked clay hairline cracks & mossy weathering spots on the dome top
    for px, py in [(14, 8), (15, 9), (16, 9), (24, 10), (25, 11)]:
        c.set(px, py, soil[2])
    for px, py in [(9, 12), (10, 12), (29, 13), (30, 14)]:
        c.set(px, py, moss[2])
    c.set(10, 11, moss[3])

    # Crisp 3/4 stone collar cornice ring separating clay dome top from vertical stone masonry wall (y=15..17)
    c.hline(4, 34, 15, stone[5])
    c.hline(3, 35, 16, stone[2])
    c.set(3, 15, stone[3])
    c.set(35, 15, stone[1])

    # --- BATTERED DRY-STONE VERTICAL WALL (石積み腰壁, x=3..35, y=17..29) ---
    c.rect(3, 17, 35, 29, kuro[1])  # dark mortarless joints
    courses = [
        (17, 20, [(3, 8), (9, 14), (24, 29), (30, 35)]),
        (21, 24, [(3, 7), (8, 12), (26, 30), (31, 35)]),
        (25, 29, [(3, 9), (10, 13), (25, 29), (30, 35)]),
    ]
    for idx_row, (y0, y1, blocks) in enumerate(courses):
        for idx_b, (bx0, bx1) in enumerate(blocks):
            warm = (idx_row + idx_b) % 2 == 0
            hi = stone[5] if warm else flag[4]
            mid = stone[3] if warm else flag[3]
            sh = stone[1] if warm else flag[1]
            c.rect(bx0, y0, bx1, y1, mid)
            c.hline(bx0, bx1 - 1, y0, hi)
            c.vline(bx0, y0, y1 - 1, hi)
            c.hline(bx0 + 1, bx1, y1, sh)
            c.vline(bx1, y0 + 1, y1, sh)
    # Moss cushions on lower stone masonry corners
    for mx, my in [(4, 25), (5, 26), (33, 24), (34, 25), (6, 20)]:
        c.set(mx, my, moss[2])
    c.set(5, 25, moss[3])

    # --- ARCHED SOOT-DARKENED FIREBOX DOORWAY (焚き口, x=13..25, y=16..29) ---
    # Stone arch lintel & jambs
    for x in range(13, 26):
        ay = 16 if 15 <= x <= 23 else 17
        c.set(x, ay, stone[4] if x < 20 else stone[2])
        c.set(x, ay + 1, kuro[2])
    for y in range(18, 30):
        c.set(13, y, stone[3])
        c.set(14, y, kuro[2])
        c.set(24, y, kuro[2])
        c.set(25, y, stone[1])

    # Deep dark kiln mouth interior (kuro[0], zero pure black!)
    c.rect(15, 18, 23, 29, kuro[0])
    c.set(15, 18, kuro[2])
    c.set(23, 18, kuro[1])

    # Partial brick/mud baffle wall at bottom of kiln mouth with glowing charcoal embers!
    c.rect(16, 25, 22, 28, stone[1])
    c.hline(16, 22, 25, stone[2])
    # Warm glowing red-orange binchotan embers visible above baffle
    c.hline(17, 21, 23, red[2])
    c.hline(17, 21, 24, red[3])
    c.set(18, 24, orange[4])
    c.set(20, 24, orange[5])
    c.set(19, 23, orange[3])
    # Soot smudge above arch keystone
    c.hline(17, 21, 16, kuro[2])
    c.hline(18, 20, 15, kuro[3])
    # Grey ash apron at threshold
    c.hline(14, 24, 29, stone[2])
    c.hline(16, 22, 29, steel[3])

    # --- STACKED KUNUGI OAK LOGS & CHARCOAL BALE ON RIGHT (x=36..46, y=17..29) ---
    # 3/4 top bark of short oak billets lying beside kiln
    c.rect(36, 18, 44, 22, wood[3])
    c.hline(36, 44, 18, cedar[4])
    c.hline(36, 44, 20, dwood[2])
    c.hline(36, 44, 21, wood[4])
    # Front circular cut ends of 2 tiers of oak billets (y=22..29)
    c.rect(36, 22, 45, 29, dwood[0])
    oak_ends = [(38, 27), (41, 27), (44, 27), (39, 23), (43, 23)]
    for ox, oy in oak_ends:
        c.rect(ox - 1, oy - 1, ox + 1, oy + 1, cream[4])
        c.set(ox, oy, cedar[4])
        c.set(ox - 1, oy + 1, wood[3])
        c.set(ox + 1, oy + 1, dwood[2])

    return c


# ---------------------------------------------------------------------------
# 4. jp-j01-bear-warning-sign (2x2 = 32x32, Form-Class B)
# Vivid yellow Japanese mountain-village roadside warning sign depicting a
# crisp dark bear silhouette (クマ出没注意) mounted on a weathered cedar post.
# ---------------------------------------------------------------------------
def build_bear_warning_sign() -> Canvas:
    c = Canvas(32, 32)
    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    cedar = PAL["cedar"]
    yellow = PAL["yellow"]
    red = PAL["red"]
    kuro = PAL["kuro"]
    white = PAL["white"]
    cream = PAL["cream"]
    stone = PAL["stone"]
    moss = PAL["moss"]
    foliage = PAL["foliage"]

    # Ground shadow & mossy mountain trail stones at post base
    c.shadow_band(9, 26, 28, 30)

    # Central weathered cedar timber post (y=2..29)
    c.rect(14, 21, 17, 29, wood[2])
    c.vline(14, 21, 28, cedar[4])
    c.vline(15, 21, 28, wood[3])
    c.vline(17, 21, 28, dwood[1])

    # Small pitched wooden rain-hood roof atop sign (山道看板の小屋根, Class B 3px 3/4 cap!)
    c.hline(5, 26, 2, cedar[5])
    c.hline(4, 27, 3, wood[4])
    c.hline(3, 28, 4, wood[2])
    c.hline(4, 27, 5, dwood[0])  # crisp eave drop shadow onto sign frame

    # Wooden backing frame (x=5..26, y=5..21)
    c.rect(5, 5, 26, 21, dwood[2])
    c.hline(5, 26, 5, wood[4])
    c.vline(5, 5, 20, cedar[3])
    c.vline(26, 5, 21, dwood[0])
    c.hline(5, 26, 21, dwood[0])

    # Vivid caution-yellow enamel signboard face (x=6..25, y=6..20 -> 20x15 px)
    c.rect(6, 6, 25, 20, yellow[4])
    # Subtle top-left gloss highlight & lower-right shade on yellow metal plate
    c.hline(6, 24, 6, yellow[5])
    c.vline(6, 6, 19, yellow[5])
    c.hline(7, 25, 20, yellow[3])
    c.vline(25, 7, 20, yellow[3])

    # Top red alert header band ("クマ注意!" banner strip y=7..8)
    c.rect(7, 7, 24, 8, red[3])
    c.hline(7, 24, 7, red[4])
    # Tiny crisp white pixel glyph strokes in red header
    for gx in (9, 10, 12, 14, 15, 17, 19, 20, 22):
        c.set(gx, 7, white[6])
        if gx in (9, 14, 19, 22):
            c.set(gx, 8, cream[5])

    # --- CRISP ASIAN BLACK BEAR (ツキノワグマ) SILHOUETTE (y=10..19, x=8..21) ---
    bear_rows = [
        # x=8..21 (14 cols), y=10..19 (10 rows)
        "  ##  ##      ",  # y=10: two rounded bear ears
        "  ######      ",  # y=11: bear head & forehead
        " ###########  ",  # y=12: tapered snout left + smooth shoulder hump
        "############# ",  # y=13: muzzle + thick neck & arched back
        "  #W##########",  # y=14: white Tsukinowaguma crescent mark on chest + round rump!
        "  #W##########",  # y=15: chest crescent + deep torso
        "  ########### ",  # y=16: lower belly
        "  ##  ## ## ##",  # y=17: four distinct sturdy bear legs!
        "  ##  ## ## ##",  # y=18: lower legs
        "  ##  ## ## ##",  # y=19: paws
    ]
    for dy, row in enumerate(bear_rows):
        y = 10 + dy
        for dx, ch in enumerate(row):
            x = 8 + dx
            if ch == "#":
                # Slight inner shading so bear silhouette has subtle charcoal sheen without losing contrast
                col = kuro[0] if (dy > 2 or dx < 4) else kuro[1]
                c.set(x, y, col)
            elif ch == "W":
                c.set(x, y, white[6])  # Iconic crescent moon chest blaze (月の輪)!
    # Tiny gleaming eye pixel on bear head
    c.set(10, 11, yellow[5])

    # Bold red exclamation mark (!) on right side of yellow plate (x=23, y=11..18)
    c.vline(23, 11, 15, red[3])
    c.vline(24, 11, 14, red[2])
    c.rect(23, 17, 24, 18, red[3])

    # Mossy roadside boulder & wild grass tufts around base of post (y=24..29)
    c.rect(8, 25, 13, 28, stone[3])
    c.hline(9, 12, 24, stone[5])
    c.hline(8, 13, 28, stone[1])
    c.set(9, 25, moss[3])
    c.set(10, 26, moss[2])
    c.set(13, 27, stone[1])

    # Right grass & yellow dandelion wildflower tuft
    for gx, gy, gc in [
        (18, 27, foliage[3]), (19, 26, foliage[4]), (20, 27, foliage[2]),
        (21, 28, foliage[1]), (18, 28, foliage[1]), (19, 28, foliage[2]),
        (7, 27, foliage[3]), (7, 28, foliage[1]),
    ]:
        c.set(gx, gy, gc)
    c.set(20, 25, yellow[5])  # tiny roadside dandelion

    return c


# ---------------------------------------------------------------------------
# 5. jp-j01-village-welcome-pole (2x3 = 32x48, Form-Class C)
# Tall carved-cedar Japanese rural village entrance boundary marker totem
# flanked by mossy rocks and wild mountain flowers.
# ---------------------------------------------------------------------------
def build_village_welcome_pole() -> Canvas:
    c = Canvas(32, 48)
    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    kuro = PAL["kuro"]
    red = PAL["red"]
    stone = PAL["stone"]
    flag = PAL["flagstone"]
    moss = PAL["moss"]
    foliage = PAL["foliage"]
    yellow = PAL["yellow"]
    pink = PAL["pink"]
    white = PAL["white"]
    straw = PAL["straw"]
    kawara = PAL["kawara"]

    # Grounded 3/4 drop shadow
    c.shadow_band(3, 29, 43, 46)

    # --- MINIATURE PITCHED COPPER/KAWARA GABLE ROOF CAP (小屋根, y=2..11, x=6..25) ---
    # 3/4 orthographic gable/hipped shrine-style wooden pillar cap showing sloped roof surface!
    c.hline(12, 19, 2, kawara[6])  # ridge cap highlight
    c.hline(10, 21, 3, kawara[5])
    c.hline(9, 22, 4, kawara[4])
    c.hline(8, 23, 5, kawara[4])
    c.hline(7, 24, 6, kawara[3])
    c.hline(6, 25, 7, kawara[2])
    # Vertical rib seams on 3/4 roof slope
    for rx in (10, 13, 16, 19, 22):
        for ry in range(4, 8):
            if c.get(rx, ry)[3] == 255:
                c.set(rx, ry, kawara[1] if rx > 16 else kawara[3])
    # Warm cedar fascia board & deep overhang shadow
    c.hline(6, 25, 8, cedar[5])
    c.hline(7, 24, 9, wood[3])
    c.hline(9, 22, 10, dwood[0])

    # --- MONUMENTAL CARVED CEDAR LOG PILLAR (丸太標柱, x=10..21, y=10..44) ---
    for y in range(10, 44):
        for x in range(10, 22):
            # Outer bark shoulders on left (x=10..11) and right (x=20..21)
            if x == 10:
                col = wood[3] if (y % 4 != 0) else cedar[3]
            elif x == 11:
                col = wood[4] if (y % 3 != 0) else dwood[3]
            elif x == 20:
                col = dwood[3] if (y % 3 != 1) else wood[2]
            elif x == 21:
                col = dwood[1]
            else:
                # Planed golden Sugi inscription recess (銘板 x=12..19, y=13..37)
                if 13 <= y <= 37:
                    if y == 13:
                        col = wood[2]  # recessed top notch shadow
                    elif y == 37:
                        col = cedar[6]  # recessed bottom bevel catchlight
                    elif x == 12:
                        col = cedar[4]
                    elif x == 19:
                        col = cedar[3]
                    else:
                        col = cream[5] if ((x + y) % 5 != 0) else cedar[6]
                else:
                    # Natural bark above/below carved face
                    col = wood[3] if x < 16 else wood[2]
            c.set(x, y, col)

    # Rustic braided straw shimenawa / rope collar just under roof eave (y=11..12)
    for x in range(10, 22):
        c.set(x, 11, straw[4] if (x % 2 == 0) else straw[2])
        c.set(x, 12, straw[2] if (x % 2 == 0) else dwood[2])

    # Bold brushed sumi-ink vertical village calligraphy (「山里村」-style strokes, x=14..17, y=15..34)
    # Character 1 (y=15..18): 山
    c.vline(15, 15, 18, kuro[0])
    c.vline(14, 16, 18, kuro[1])
    c.vline(17, 16, 18, kuro[0])
    c.hline(14, 17, 18, kuro[0])
    # Character 2 (y=20..24): 里
    c.rect(14, 20, 17, 22, kuro[0])
    c.set(15, 21, cream[5])
    c.set(16, 21, cream[5])
    c.vline(15, 22, 24, kuro[0])
    c.hline(14, 17, 24, kuro[0])
    # Character 3 (y=26..30): 村
    c.vline(14, 26, 30, kuro[0])
    c.hline(13, 15, 27, kuro[1])
    c.vline(17, 26, 30, kuro[0])
    c.hline(16, 18, 27, kuro[0])
    c.set(16, 29, kuro[1])
    # Small subtitle stroke & vermilion red hanko seal (落款印) at bottom (y=32..35)
    c.vline(16, 32, 34, kuro[2])
    c.rect(13, 34, 14, 35, red[3])

    # --- FLANKING MOSSY BOULDERS & WILD MOUNTAIN FLOWERS (y=34..45) ---
    # Left large mossy boulder (x=3..11, y=36..44)
    c.ellipse_fill(7, 40, 4.2, 3.6, stone[3])
    c.ellipse_fill(6.5, 38.8, 3.0, 2.0, stone[5])
    c.hline(4, 10, 43, stone[1])
    c.hline(5, 9, 44, kuro[1])
    # Moss cap on left boulder
    for mx, my in [(5, 37), (6, 37), (7, 38), (8, 38), (9, 39)]:
        c.set(mx, my, moss[3] if my == 37 else moss[2])

    # Right double mossy stones (x=20..28, y=37..44)
    c.ellipse_fill(24, 40.5, 4.0, 3.2, flag[3])
    c.ellipse_fill(23.5, 39.2, 2.5, 1.6, flag[4])
    c.hline(21, 27, 43, flag[1])
    for mx, my in [(22, 38), (23, 38), (24, 39), (25, 39)]:
        c.set(mx, my, moss[3] if mx < 24 else moss[2])

    # Lush foliage & wildflowers around stones (pink cosmos, golden yamabuki, white blossoms)
    grass_pts = [
        (4, 35, foliage[3]), (5, 34, foliage[4]), (9, 35, foliage[3]),
        (10, 36, foliage[2]), (11, 43, foliage[3]), (12, 44, foliage[2]),
        (19, 43, foliage[3]), (20, 44, foliage[2]), (22, 36, foliage[4]),
        (26, 36, foliage[3]), (27, 37, foliage[4]), (28, 39, foliage[2]),
    ]
    for gx, gy, gc in grass_pts:
        c.set(gx, gy, gc)

    # Wildflower blossoms
    c.set(5, 33, pink[4])
    c.set(4, 34, pink[5])
    c.set(9, 34, yellow[5])
    c.set(22, 35, yellow[5])
    c.set(23, 36, yellow[4])
    c.set(27, 35, pink[4])
    c.set(28, 36, white[6])
    c.set(12, 42, white[6])

    return c


# ---------------------------------------------------------------------------
# 6. jp-j01-agri-notice-board (3x2 = 48x32, Form-Class B)
# Small shingle-roofed timber rural village agricultural cooperative (JA)
# notice board pinned with harvest flyers, field map, and notices.
# ---------------------------------------------------------------------------
def build_agri_notice_board() -> Canvas:
    c = Canvas(48, 32)
    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    cedar = PAL["cedar"]
    kawara = PAL["kawara"]
    concrete = PAL["concrete"]
    midori = PAL["midori"]
    green = PAL["green"]
    white = PAL["white"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    red = PAL["red"]
    orange = PAL["orange"]
    blue = PAL["blue"]
    glass = PAL["glass"]
    foliage = PAL["foliage"]
    moss = PAL["moss"]
    kuro = PAL["kuro"]

    # Grounded 3/4 shadow connecting both post footings
    c.shadow_band(5, 44, 28, 30)

    # Left & Right square timber legs (x=6..9 and x=38..41, y=9..29)
    for lx in (6, 38):
        c.rect(lx, 9, lx + 3, 27, wood[2])
        c.vline(lx, 9, 27, cedar[4])
        c.vline(lx + 1, 9, 27, wood[3])
        c.vline(lx + 3, 9, 27, dwood[1])
        # Concrete pier footing block (束石) at base y=26..29
        c.rect(lx - 1, 26, lx + 4, 29, concrete[2])
        c.hline(lx - 1, lx + 3, 26, concrete[4])
        c.hline(lx - 1, lx + 4, 29, concrete[0])

    # --- 3/4 SLOPED WOOD-SHINGLE / SLATE MINI-ROOF (Class B 6px deep roof top y=2..8) ---
    c.hline(4, 43, 2, wood[5])      # sunny ridge beam cap
    c.hline(3, 44, 3, cedar[4])     # upper cedar shingle course
    c.hline(3, 44, 4, wood[4])
    c.hline(2, 45, 5, wood[3])      # lower shingle course step
    c.hline(2, 45, 6, wood[3])
    c.hline(2, 45, 7, cedar[5])     # front fascia board edge
    c.hline(4, 43, 8, dwood[0])     # crisp 1px eave shadow cast onto board frame
    # Shingle vertical overlap joints across the 3/4 roof plane
    for sx in range(5, 44, 4):
        c.set(sx, 3, wood[2])
        c.set(sx, 4, dwood[2])
        c.set(sx + 2, 5, wood[2])
        c.set(sx + 2, 6, dwood[2])
    # Roof left/right end trim
    c.vline(2, 5, 7, wood[4])
    c.vline(45, 5, 7, dwood[1])

    # --- TIMBER BULLETIN CABINET FRAME (x=6..41, y=9..23) ---
    c.rect(6, 9, 41, 23, wood[3])
    c.hline(6, 41, 9, cedar[4])
    c.hline(6, 41, 22, cedar[5])    # bottom sill ledge catching top light!
    c.hline(6, 41, 23, dwood[1])    # bottom under-edge

    # Dark green Japanese bulletin-board felt interior (x=8..39, y=10..21)
    c.rect(8, 10, 39, 21, midori[1])
    c.hline(8, 39, 10, midori[0])   # recessed inner top shadow

    # --- PINNED NOTICES, JA COOPERATIVE PLAQUE & RURAL FIELD MAP ---
    # 1) Green "JA" cooperative badge top-left (x=9..14, y=11..13)
    c.rect(9, 11, 14, 13, green[3])
    c.hline(9, 14, 11, green[4])
    # Crisp white "JA" pixel letters
    c.set(10, 12, white[6])
    c.set(11, 11, white[6])
    c.set(11, 12, white[6])
    c.set(13, 11, white[6])
    c.set(13, 12, white[6])

    # 2) Colored rural paddy parcel map (農地・水路マップ, x=9..17, y=15..20)
    c.rect(9, 15, 17, 20, cream[5])
    c.rect(10, 16, 13, 17, foliage[4])
    c.rect(14, 16, 16, 18, yellow[4])
    c.rect(10, 18, 12, 19, foliage[5])
    # Blue irrigation canal line across map
    c.hline(10, 16, 18, blue[4])
    c.set(13, 17, blue[4])
    c.set(13, 15, red[3])  # red pushpin

    # 3) White official circular notice sheet (回覧・農事暦, x=19..23, y=11..19)
    c.rect(19, 11, 22, 19, white[6])
    c.set(20, 11, red[4])  # pin
    for ty in (13, 15, 17):
        c.hline(19, 21, ty, PAL["steel"][3])

    # 4) Center sliding-glass aluminum/wood mullion bar (x=24, y=10..21)
    c.vline(24, 10, 21, wood[4])
    c.vline(25, 10, 21, dwood[2])

    # 5) Autumn harvest festival / mikan/rice market poster on right (x=27..32, y=11..19)
    c.rect(27, 11, 32, 19, cream[6])
    c.hline(27, 32, 11, orange[4])
    c.rect(28, 13, 31, 15, orange[3])
    c.set(29, 14, yellow[5])
    c.hline(28, 31, 17, kuro[2])
    c.set(29, 11, blue[3])  # blue pin

    # 6) Yellow wildfire / pesticide schedule slip & small white memo (x=34..38, y=11..20)
    c.rect(34, 11, 38, 15, yellow[5])
    c.hline(35, 37, 12, red[3])
    c.hline(35, 37, 14, kuro[2])
    c.rect(34, 17, 38, 20, white[5])
    c.hline(35, 37, 18, PAL["steel"][3])

    # Subtle diagonal glass reflection glint across sliding window panes (2-3 crisp pixels, no X spam!)
    c.set(15, 12, glass[6])
    c.set(16, 11, glass[6])
    c.set(36, 19, glass[5])
    c.set(37, 18, glass[6])

    # Horizontal lower wooden brace rail between legs + small green wooden kairanban drop-box or grass
    c.hline(10, 37, 25, wood[3])
    c.hline(10, 37, 26, dwood[1])

    # Tiny roadside grass tufts at left/right concrete footings
    for gx, gy in [(4, 28), (5, 27), (43, 27), (44, 28)]:
        c.set(gx, gy, foliage[3] if gy == 27 else moss[2])

    return c


# ---------------------------------------------------------------------------
# 7. jp-j01-disaster-siren-pole (2x4 = 32x64, Form-Class C)
# Iconic Japanese countryside steel municipal disaster-radio loudspeaker tower
# (防災行政無線 — 5PM chime icon!) topped with 4 white trumpet horns, antenna,
# and grey control box at base.
# ---------------------------------------------------------------------------
def build_disaster_siren_pole() -> Canvas:
    c = Canvas(32, 64)
    steel = PAL["steel"]
    cwhite = PAL["coolwhite"]
    white = PAL["white"]
    concrete = PAL["concrete"]
    kuro = PAL["kuro"]
    yellow = PAL["yellow"]
    green = PAL["green"]
    foliage = PAL["foliage"]
    moss = PAL["moss"]
    blue = PAL["blue"]

    # Grounded 3/4 drop shadow at base
    c.shadow_band(9, 27, 60, 62)

    # --- TOP RADIO WHIP / YAGI ANTENNA (y=1..9, x=15..16) ---
    c.vline(15, 1, 9, steel[5])
    c.vline(16, 2, 9, steel[2])
    c.set(15, 1, white[6])
    # Two horizontal dipole crossbars on antenna
    c.hline(12, 19, 4, steel[4])
    c.hline(13, 18, 7, steel[4])
    c.set(12, 4, cwhite[5])
    c.set(19, 4, steel[2])

    # --- MAIN CYLINDRICAL GALVANIZED STEEL / CONCRETE UTILITY MAST (x=13..18, y=9..59) ---
    for y in range(9, 60):
        c.set(13, y, steel[2])
        c.set(14, y, steel[5])  # left-center specular cylindrical highlight
        c.set(15, y, steel[4])
        c.set(16, y, steel[3])
        c.set(17, y, steel[2])
        c.set(18, y, steel[1])  # right cylindrical shadow edge

    # Alternating pole-climbing step bolts (足場ボルト) along mid-shaft (y=23..41)
    for idx, sy in enumerate(range(23, 43, 4)):
        if idx % 2 == 0:
            c.hline(11, 12, sy, steel[4])
            c.set(11, sy + 1, steel[1])
        else:
            c.hline(19, 20, sy, steel[3])
            c.set(20, sy + 1, steel[1])

    # Steel mounting bands on mast
    for by in (19, 28, 38):
        c.hline(13, 18, by, steel[1])
        c.hline(14, 16, by - 1, steel[5])

    # --- 4-WAY WHITE REFLEX TRUMPET SPEAKER HORNS (4方向トランペットスピーカー, y=8..20) ---
    # Rear-peeking 4th horn behind top of mast (x=13..19, y=7..10)
    c.rect(13, 7, 18, 9, cwhite[2])
    c.hline(14, 17, 7, white[5])

    # Galvanized cross-arm mounting ring & junction box (x=9..22, y=13..16)
    c.rect(10, 13, 21, 15, steel[2])
    c.hline(10, 21, 13, steel[4])

    # 1) Left-pointing flared reflex trumpet horn (x=2..11, y=9..17)
    # Driver neck (x=9..11, y=12..14) -> flaring cone -> wide bell rim (x=2..4, y=9..17)
    for x in range(2, 12):
        # Flare radius grows from 1 at x=11 to 4 at x=3
        r = 1 + (11 - x) * 3 // 8
        y0, y1 = 13 - r, 13 + r
        for y in range(y0, y1 + 1):
            if y == y0:
                col = white[6]
            elif y == y0 + 1:
                col = cwhite[5]
            elif y == y1:
                col = cwhite[0]
            elif y == y1 - 1:
                col = cwhite[2]
            else:
                col = cwhite[4]
            c.set(x, y, col)
    # Left open bell oval mouth & acoustic center driver cone (x=2..3)
    c.vline(2, 10, 16, cwhite[1])
    c.vline(3, 11, 15, steel[1])
    c.set(3, 13, cwhite[4])  # reflex phase plug in center of horn!
    c.vline(2, 9, 10, white[6])

    # 2) Right-pointing flared reflex trumpet horn (x=20..29, y=9..17)
    for x in range(20, 30):
        r = 1 + (x - 20) * 3 // 8
        y0, y1 = 13 - r, 13 + r
        for y in range(y0, y1 + 1):
            if y == y0:
                col = white[5]
            elif y == y0 + 1:
                col = cwhite[4]
            elif y == y1:
                col = cwhite[0]
            elif y == y1 - 1:
                col = cwhite[1]
            else:
                col = cwhite[3]
            c.set(x, y, col)
    # Right open bell mouth & center plug (x=28..29)
    c.vline(29, 10, 16, cwhite[0])
    c.vline(28, 11, 15, steel[1])
    c.set(28, 13, cwhite[3])

    # 3) Front-facing foreshortened 3/4 oval trumpet horn (x=12..19, y=11..19)
    # Projects toward viewer slightly downward: bright white upper bell hood + dark oval mouth + center cone!
    c.ellipse_fill(15.5, 15.0, 4.0, 3.8, cwhite[4])
    c.hline(13, 18, 11, white[6])
    c.hline(12, 19, 12, white[5])
    # Dark interior acoustic mouth of front horn
    c.ellipse_fill(15.5, 15.6, 2.6, 2.3, steel[1])
    # Center white reflex phase plug inside front horn!
    c.rect(15, 15, 16, 16, cwhite[5])
    c.set(15, 15, white[6])
    c.hline(13, 18, 18, cwhite[1])

    # Black rubber audio cables looping neatly from junction box into mast conduit (y=16..21)
    c.set(11, 16, kuro[1])
    c.set(12, 17, kuro[1])
    c.set(20, 16, kuro[1])
    c.set(19, 17, kuro[1])

    # --- BASE STAINLESS-STEEL DISASTER RADIO CONTROL CABINET (制御箱, x=10..21, y=43..55) ---
    # 3/4 sloped rain-hood top of cabinet (y=43..45)
    c.hline(10, 21, 43, white[5])
    c.hline(10, 21, 44, cwhite[4])
    c.hline(10, 21, 45, cwhite[1])  # lid overhang seam
    # Cabinet front door & shaded right cheek
    c.rect(10, 46, 19, 55, cwhite[3])
    c.vline(10, 46, 54, cwhite[5])
    c.rect(20, 45, 21, 55, cwhite[1])
    c.hline(10, 21, 55, steel[1])
    # Blue municipal label plate ("防災行政無線"), yellow caution sticker, green pilot LED & chrome latch
    c.rect(12, 47, 17, 48, blue[3])
    c.hline(13, 16, 47, white[5])
    c.set(12, 50, green[4])         # power indicator LED
    c.rect(15, 50, 16, 51, yellow[4])  # high-voltage sticker
    c.vline(18, 50, 52, steel[2])   # door handle latch

    # Conduit pipe running up mast from control box (x=19, y=20..43)
    c.vline(19, 20, 42, cwhite[2])

    # Concrete cylindrical foundation collar & roadside grass tufts at base (y=58..61)
    c.rect(11, 58, 20, 61, concrete[2])
    c.hline(11, 19, 58, concrete[4])
    c.hline(11, 20, 61, concrete[0])
    for gx, gy in [(9, 60), (10, 59), (21, 59), (22, 60)]:
        c.set(gx, gy, foliage[3] if gy == 59 else moss[2])

    return c


# ---------------------------------------------------------------------------
# 8. jp-j01-snow-depth-pole (1x3 = 16x48, Form-Class C)
# Tall red-and-white striped Japanese mountain-pass roadside snow-depth
# gauge marker pole (積雪標) with reflective arrow tip.
# ---------------------------------------------------------------------------
def build_snow_depth_pole() -> Canvas:
    c = Canvas(16, 48)
    red = PAL["red"]
    white = PAL["white"]
    cwhite = PAL["coolwhite"]
    steel = PAL["steel"]
    concrete = PAL["concrete"]
    orange = PAL["orange"]
    moss = PAL["moss"]
    foliage = PAL["foliage"]
    yellow = PAL["yellow"]

    # Grounded 3/4 drop shadow
    c.shadow_band(6, 15, 44, 46)

    # --- RED-AND-WHITE STRIPED SNOW-DEPTH GAUGE POLE (積雪標, x=9..12, y=2..43) ---
    # 4px wide enameled cylindrical pole rising on the right with crisp 4px meter/50cm stripes!
    c.hline(9, 12, 2, white[6])  # domed 3/4 pole top cap
    for y in range(3, 43):
        band = ((y - 3) // 4) % 2
        if band == 0:
            c.set(9, y, red[2])
            c.set(10, y, red[5] if (y % 4 == 3) else red[4])
            c.set(11, y, red[3])
            c.set(12, y, red[1])
        else:
            c.set(9, y, cwhite[2])
            c.set(10, y, white[6])
            c.set(11, y, cwhite[4])
            c.set(12, y, cwhite[1])
            # Meter gauge tick plaque accent on select white bands (1m / 2m / 3m markers)
            if (y - 3) in (13, 21, 29):
                c.set(11, y, steel[1])

    # --- ICONIC YUKIGUNI CANTILEVER ARM & REFLECTIVE DOWNWARD ARROW (矢羽根, x=1..12, y=3..14) ---
    # Horizontal galvanized steel cantilever arm extending left from top of pole (y=3..4)
    c.hline(4, 12, 3, steel[5])
    c.hline(4, 12, 4, steel[2])
    # Small diagonal steel gusset brace from arm to pole (x=7..8, y=5..6)
    c.set(8, 5, steel[3])
    c.set(8, 6, steel[2])

    # Reflective red-and-white striped downward-pointing arrow sign (x=1..7, y=5..13)
    # Unmistakable arrow shape: 3px shaft (x=3..5, y=5..9) + 7px wide chevron arrowhead (x=1..7, y=9..13)!
    arrow_art = [
        # x=1..7 (7 cols), y=5..13 (9 rows)
        "  RRR  ",  # y=5: arrow tail top (red reflector)
        "  WWW  ",  # y=6: white reflective band
        "  RRR  ",  # y=7: red reflective band
        "  WWW  ",  # y=8: white shaft neck
        "RRRRRRR",  # y=9: wide chevron arrow wings!
        " RWWWR ",  # y=10: reflective white inner arrow V
        "  RRR  ",  # y=11: red arrow point
        "   O   ",  # y=12: vivid orange-yellow reflective tip!
    ]
    for dy, row in enumerate(arrow_art):
        y = 5 + dy
        for dx, ch in enumerate(row):
            x = 1 + dx
            if ch == "R":
                c.set(x, y, red[4] if dx <= 3 else red[2])
            elif ch == "W":
                c.set(x, y, white[6] if dx <= 3 else cwhite[4])
            elif ch == "O":
                c.set(x, y, yellow[5])
                c.set(x, y + 1, orange[4])

    # Steel base flange & concrete roadside foundation block (x=7..14, y=42..45)
    c.hline(8, 13, 42, steel[4])
    c.rect(7, 43, 14, 45, concrete[2])
    c.hline(7, 13, 43, concrete[4])
    c.hline(7, 14, 45, concrete[0])

    # Tiny mountain grass tuft beside concrete footing
    c.set(5, 45, moss[2])
    c.set(6, 44, foliage[3])
    c.set(6, 45, moss[3])

    return c


# ---------------------------------------------------------------------------
# 9. jp-j01-hillside-stone-ret (4x2 = 64x32, Form-Class A)
# Terraced Japanese rural hillside mossy dry-stone retaining wall (ishigaki)
# topped with grassy turf, wild ferns, and grey PVC drainage weep-pipes.
# ---------------------------------------------------------------------------
def build_hillside_stone_ret() -> Canvas:
    c = Canvas(64, 32)
    stone = PAL["stone"]
    flag = PAL["flagstone"]
    pave = PAL["pavement"]
    lawn = PAL["lawn"]
    foliage = PAL["foliage"]
    moss = PAL["moss"]
    soil = PAL["soil"]
    cwhite = PAL["coolwhite"]
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    yellow = PAL["yellow"]

    # Grounded 3/4 toe drainage shadow across bottom (y=29..31)
    c.shadow_band(1, 62, 29, 31)

    # --- 3/4 TOP GRASSY TERRACE LEDGE (Class A 9px deep top plane y=2..10!) ---
    for y in range(2, 11):
        x0 = 2 if y == 2 else 1
        x1 = 61 if y == 2 else 62
        for x in range(x0, x1 + 1):
            # 2-4px low-contrast cluster turf texture (Beodeul grass grammar, no 1px noise!)
            cl = ((x // 3) * 5 + (y // 2) * 7) % 6
            if y == 2:
                col = lawn[4] if cl < 3 else lawn[3]
            elif y >= 9:
                col = lawn[5] if cl < 2 else lawn[4]  # sunlit front turf lip
            elif cl in (0, 1):
                col = lawn[3]
            elif cl in (2, 3):
                col = lawn[4]
            elif cl == 4:
                col = moss[3]
            else:
                col = lawn[2]
            c.set(x, y, col)

    # Overhanging earthen turf lip & root shadow onto upper stone course (y=10..12)
    for x in range(1, 63):
        drop = (x * 5) % 3 == 0
        c.set(x, 10, lawn[2] if not drop else foliage[4])
        c.set(x, 11, soil[2] if not drop else lawn[1])
        if drop:
            c.set(x, 12, foliage[1])

    # Wild feathery mountain fern clusters (シダ) on terrace top & drooping over stone lip
    fern_bases = [10, 27, 46, 57]
    for fx in fern_bases:
        # Left, center, right arching fern fronds
        fronds = [
            (-3, 0, foliage[4]), (-2, -1, foliage[5]), (-1, -1, foliage[4]),
            (0, -2, foliage[5]), (0, -1, foliage[3]), (0, 0, foliage[2]),
            (1, -1, foliage[5]), (2, -1, foliage[4]), (3, 0, foliage[3]),
            (-2, 1, foliage[3]), (2, 1, foliage[2]), (1, 2, foliage[3]),
        ]
        for dx, dy, col in fronds:
            c.set(fx + dx, 10 + dy, col)
    # Tiny wild yellow/white mountain blossoms in terrace grass
    c.set(19, 5, yellow[5])
    c.set(38, 6, PAL["white"][6])

    # --- BATTERED DRY-STONE RETAINING WALL (野面積み石垣, x=1..62, y=12..29) ---
    # Fill deep dry-stone crevices
    c.rect(1, 12, 62, 29, kuro[0])

    # Hand-laid irregular polygonal stone courses (3 main tiers of fitted boulders)
    stone_rows = [
        # Row 1 (upper boulders y=12..17)
        (12, 17, [(1, 7), (8, 15), (16, 22), (23, 31), (32, 39), (40, 47), (48, 55), (56, 62)]),
        # Row 2 (middle boulders y=18..23, staggered joints!)
        (18, 23, [(1, 5), (6, 12), (13, 20), (21, 27), (28, 36), (37, 43), (44, 52), (53, 58), (59, 62)]),
        # Row 3 (heavy base toe boulders y=24..29, staggered!)
        (24, 29, [(1, 8), (9, 16), (17, 24), (25, 32), (33, 40), (41, 48), (49, 56), (57, 62)]),
    ]
    for r_idx, (y0, y1, spans) in enumerate(stone_rows):
        for s_idx, (x0, x1) in enumerate(spans):
            # Vary granite/andesite stone tone naturally between stone, flagstone, and pavement ramps
            kind = (r_idx * 3 + s_idx * 2) % 3
            if kind == 0:
                hi, mid, lo, sh = stone[5], stone[3], stone[2], stone[1]
            elif kind == 1:
                hi, mid, lo, sh = flag[4], flag[3], flag[2], flag[1]
            else:
                hi, mid, lo, sh = pave[5], pave[3], pave[2], pave[1]

            # Polygonal chamfered boulder (shave 1px corners so stones look organic, not brick rectangles!)
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    is_corner = (x in (x0, x1) and y in (y0, y1))
                    if is_corner and (x1 - x0 >= 4):
                        continue  # dark crevice corner makes natural polygonal fieldstone!
                    if y == y0 and x < x1:
                        col = hi if r_idx > 0 else lo  # row 0 tucked under grass eave shadow
                    elif x == x0 and y < y1:
                        col = hi
                    elif y == y1 or x == x1:
                        col = sh
                    elif (x + y) % 5 == 0:
                        col = lo
                    else:
                        col = mid
                    c.set(x, y, col)

    # Lush damp green moss cushions wedged in stone crevices
    moss_patches = [
        (7, 17), (8, 17), (15, 18), (22, 16), (23, 17), (31, 23), (32, 24),
        (39, 17), (40, 18), (48, 23), (49, 24), (55, 17), (5, 28), (25, 28), (41, 28),
    ]
    for mx, my in moss_patches:
        c.set(mx, my, moss[2])
        if (mx + my) % 2 == 0:
            c.set(mx, my - 1, moss[3])

    # --- 3 GREY PVC DRAINAGE WEEP-PIPES (水抜き塩ビパイプ, jutting out in 3/4 view!) ---
    for px in (15, 34, 51):
        py = 19
        # Pipe sleeve projecting slightly down-right in 3/4 perspective
        c.rect(px - 1, py - 1, px + 2, py + 1, cwhite[3])
        c.hline(px - 1, px + 1, py - 1, cwhite[5])  # top cylindrical highlight of PVC stub
        c.vline(px + 2, py - 1, py + 1, steel[2])
        c.hline(px - 1, px + 2, py + 2, kuro[1])    # cast shadow under protruding pipe
        # Dark circular pipe bore hole
        c.rect(px, py, px + 1, py + 1, kuro[0])
        c.set(px, py + 1, steel[1])
        # Damp mossy water-seepage streak directly below weep-pipe!
        for wy in range(py + 3, 29):
            c.set(px, wy, moss[1] if wy % 2 == 0 else foliage[1])
            if wy > 24:
                c.set(px + 1, wy, moss[2])

    return c


# ---------------------------------------------------------------------------
# 10. jp-j01-farm-gate-chain (3x2 = 48x32, Form-Class C)
# Weathered red-and-white striped tubular steel mountain forestry-road
# vehicle barrier gate with padlock and warning sign.
# ---------------------------------------------------------------------------
def build_farm_gate_chain() -> Canvas:
    c = Canvas(48, 32)
    red = PAL["red"]
    white = PAL["white"]
    cwhite = PAL["coolwhite"]
    steel = PAL["steel"]
    concrete = PAL["concrete"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    brick = PAL["brick"]
    kuro = PAL["kuro"]
    moss = PAL["moss"]
    foliage = PAL["foliage"]

    # Grounded 3/4 cast shadow connecting left & right stanchions + projected boom bar shadow!
    c.shadow_band(3, 45, 28, 30)
    # Crisp projected boom-pipe shadow line on ground
    for sx in range(9, 41):
        c.set(sx, 29, kuro[0])

    # --- LEFT HINGE STANCHION & RIGHT LATCH STANCHION CONCRETE BASES (y=25..29) ---
    for bx in (4, 39):
        c.rect(bx - 1, 25, bx + 4, 29, concrete[2])
        c.hline(bx - 1, bx + 3, 25, concrete[4])
        c.hline(bx - 1, bx + 4, 29, concrete[0])

    # Left heavy yellow-painted forestry gate hinge pillar (x=4..8, y=7..25)
    for y in range(8, 26):
        c.set(4, y, yellow[2])
        c.set(5, y, yellow[5])
        c.set(6, y, yellow[4])
        c.set(7, y, yellow[3])
        c.set(8, y, yellow[1])
    # Rounded 3/4 dome cap on left pillar (y=7)
    c.hline(5, 7, 7, yellow[5])
    # Heavy steel hinge collars on left pillar (y=11..14 and y=18..20)
    for hy in (11, 18):
        c.rect(4, hy, 9, hy + 2, steel[3])
        c.hline(4, hy, 8, steel[5])
        c.hline(4, hy + 2, 9, steel[1])

    # Right yellow receiver latch pillar with U-cradle (x=39..43, y=9..25)
    for y in range(10, 26):
        c.set(39, y, yellow[2])
        c.set(40, y, yellow[5])
        c.set(41, y, yellow[4])
        c.set(42, y, yellow[3])
        c.set(43, y, yellow[1])
    c.hline(40, 42, 9, yellow[5])
    # Steel U-fork catch bracket holding right end of boom pipe
    c.rect(38, 11, 43, 15, steel[2])
    c.hline(38, 42, 11, steel[4])

    # Lower diagonal steel truss brace on left half of gate boom (x=9..20, y=15..19)
    for step in range(11):
        bx = 9 + step
        by = 19 - (step * 4 // 10)
        c.set(bx, by, red[3] if step % 3 != 0 else brick[3])
        c.set(bx, by + 1, red[1])

    # --- RED-AND-WHITE STRIPED TUBULAR STEEL BOOM PIPE (x=8..42, y=11..14) ---
    for x in range(8, 42):
        stripe = ((x - 8) // 4) % 2
        weathered = (x in (14, 27, 35))
        if stripe == 0:
            # Red painted tubular band (with subtle rust fleck on weathered spots)
            c.set(x, 11, brick[4] if weathered else red[4])
            c.set(x, 12, red[3])
            c.set(x, 13, brick[2] if weathered else red[2])
            c.set(x, 14, red[0])
        else:
            # White painted tubular band
            c.set(x, 11, white[6])
            c.set(x, 12, cwhite[4] if weathered else white[5])
            c.set(x, 13, cwhite[2])
            c.set(x, 14, steel[2])

    # --- HANGING FORESTRY ROAD WARNING SIGN ("通行止 / 立入禁止", x=18..30, y=16..23) ---
    # Two steel suspension rings hooking sign to boom pipe (y=14..15)
    for rx in (20, 28):
        c.vline(rx, 14, 15, steel[5])
        c.vline(rx + 1, 14, 15, steel[1])

    # Crisp white metal warning plaque with red border & bold dark kanji strokes
    c.rect(18, 16, 30, 23, red[3])
    c.rect(19, 17, 29, 22, white[6])
    c.hline(18, 30, 23, red[1])
    c.vline(30, 16, 23, red[1])
    # Red prohibition slash/header & dark text pixel blocks inside sign
    c.hline(20, 28, 18, red[3])
    for tx in (20, 22, 24, 26, 28):
        c.vline(tx, 20, 21, kuro[1])
    c.set(21, 20, kuro[1])
    c.set(25, 21, kuro[1])

    # --- DRAPED STEEL CHAIN & HEAVY BRASS PADLOCK ON RIGHT LATCH (x=31..40, y=14..22) ---
    chain_pts = [(32, 15), (33, 16), (34, 17), (35, 18), (36, 18), (37, 17), (38, 16), (39, 15)]
    for idx, (cx, cy) in enumerate(chain_pts):
        c.set(cx, cy, steel[5] if idx % 2 == 0 else steel[3])
        c.set(cx, cy + 1, steel[1])

    # Hanging brass padlock (南京錠) at x=37..39, y=17..21
    c.hline(37, 39, 17, steel[5])         # steel shackle loop
    c.set(37, 18, steel[4])
    c.set(39, 18, steel[2])
    c.rect(37, 19, 39, 21, yellow[4])     # solid brass padlock body
    c.set(37, 19, yellow[5])
    c.set(38, 20, kuro[1])                # keyhole
    c.hline(37, 39, 21, orange[2])

    # Roadside weeds & moss tufts at both post footings
    for gx, gy in [(2, 28), (3, 27), (9, 28), (37, 28), (44, 27), (45, 28)]:
        c.set(gx, gy, foliage[3] if gy == 27 else moss[2])

    return c


SPRITES = [
    ("jp-j01-log-pile-forestry", "4x2 (A) Sugi Timber Landing", 4, 2, build_log_pile_forestry),
    ("jp-j01-shiitake-log-rack", "3x2 (C) Shiitake Hodagi Rack", 3, 2, build_shiitake_log_rack),
    ("jp-j01-charcoal-kiln-dome", "3x2 (A) Clay Sumigama Kiln", 3, 2, build_charcoal_kiln_dome),
    ("jp-j01-bear-warning-sign", "2x2 (B) Bear Warning Sign", 2, 2, build_bear_warning_sign),
    ("jp-j01-village-welcome-pole", "2x3 (C) Village Boundary Pole", 2, 3, build_village_welcome_pole),
    ("jp-j01-agri-notice-board", "3x2 (B) JA Agri Notice Board", 3, 2, build_agri_notice_board),
    ("jp-j01-disaster-siren-pole", "2x4 (C) 5PM Disaster Siren Mast", 2, 4, build_disaster_siren_pole),
    ("jp-j01-snow-depth-pole", "1x3 (C) Yukiguni Snow Gauge Pole", 1, 3, build_snow_depth_pole),
    ("jp-j01-hillside-stone-ret", "4x2 (A) Mossy Ishigaki Wall", 4, 2, build_hillside_stone_ret),
    ("jp-j01-farm-gate-chain", "3x2 (C) Forestry Barrier Gate", 3, 2, build_farm_gate_chain),
]


def render_contact_sheet(rendered: list[tuple[str, str, int, int, Image.Image]]) -> None:
    cols = 5
    rows = 2
    card_w, card_h = 304, 320
    pad = 16
    header_h = 44
    sheet_w = pad + cols * (card_w + pad)
    sheet_h = header_h + rows * (card_h + pad) + pad

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 27, 34, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "J01 (j01_inaka_farm) / Batch j01_b09 - Mountain Forestry, Disaster Radio, Village Boundary & Signage (4x Nearest QA)",
        fill=(226, 232, 240, 255),
        font=font,
    )

    for idx, (sid, label, tw, th, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx = pad + col * (card_w + pad)
        cy = header_h + row * (card_h + pad)

        draw.rectangle([cx, cy, cx + card_w, cy + card_h], fill=(32, 36, 46, 255), outline=(66, 74, 92, 255))
        draw.text((cx + 10, cy + 10), f"#{idx + 1} {label}", fill=(238, 242, 248, 255), font=font)
        draw.text((cx + 10, cy + card_h - 22), f"{sid} ({img.width}x{img.height}px)", fill=(156, 166, 184, 255), font=font)

        # 1x thumbnail in top-right corner of card
        thumb_x = cx + card_w - img.width - 12
        thumb_y = cy + 8
        sheet.alpha_composite(img, (thumb_x, thumb_y))

        # 4x nearest-neighbor checkerboard viewport
        scale = 4
        up_w, up_h = img.width * scale, img.height * scale
        vx = cx + (card_w - up_w) // 2
        vy = cy + 36 + (card_h - 68 - up_h) // 2

        chk = 8
        for py in range(0, up_h, chk):
            for px in range(0, up_w, chk):
                shade = (44, 49, 62, 255) if ((px // chk + py // chk) % 2 == 0) else (38, 43, 55, 255)
                draw.rectangle(
                    [vx + px, vy + py, min(vx + up_w, vx + px + chk) - 1, min(vy + up_h, vy + py + chk) - 1],
                    fill=shade,
                )

        # Subtle 16px (64px at 4x) tile grid lines
        for gx in range(0, up_w + 1, 16 * scale):
            draw.line([(vx + gx, vy), (vx + gx, vy + up_h)], fill=(60, 67, 84, 255))
        for gy in range(0, up_h + 1, 16 * scale):
            draw.line([(vx, vy + gy), (vx + up_w, vy + gy)], fill=(60, 67, 84, 255))

        up_img = img.resize((up_w, up_h), Image.Resampling.NEAREST)
        sheet.alpha_composite(up_img, (vx, vy))

    sheet.save(PREVIEW_PATH, "PNG")


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, int, int, Image.Image]] = []
    for sid, label, tw, th, fn in SPRITES:
        canvas = fn()
        assert canvas.w == tw * 16 and canvas.h == th * 16, f"Size mismatch for {sid}"
        out_path = PIECES_DIR / f"{sid}.png"
        canvas.save(out_path)
        rendered.append((sid, label, tw, th, canvas.img))
        print(f"Wrote {out_path.name} ({canvas.w}x{canvas.h})")

    render_contact_sheet(rendered)
    print(f"Wrote 4x QA sheet: {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
