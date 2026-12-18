#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 pixel art generator for:
Japanese Rural Objects — J01 (j01_inaka_farm), Batch j01_b07
(축사·닭장·양봉·시골 동물 시설 10종)

All opaque pixels strictly locked to harness/object-gen-v2/palettes/fable-city.json (pv=0),
binary alpha (av=0), and zero pure black #000000 (0px).
"""

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_palette():
    with open(PALETTE_PATH, "r", encoding="utf-8") as f:
        raw = json.load(f)["ramps"]
    pal = {}
    allowed = set()
    for name, hexes in raw.items():
        cols = []
        for h in hexes:
            h = h.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black in palette {name}!"
            cols.append(rgb)
            allowed.add(rgb[:3])
        pal[name] = cols
    return pal, allowed


P, ALLOWED_RGB = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def hline(self, x1: int, x2: int, y: int, c: tuple):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: tuple):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, c)

    def rect(self, x1: int, y1: int, x2: int, y2: int, c: tuple):
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, c)

    def frame(self, x1: int, y1: int, x2: int, y2: int, c: tuple):
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: tuple):
        x0 = int(cx - rx - 1)
        x1 = int(cx + rx + 2)
        y0 = int(cy - ry - 1)
        y1 = int(cy + ry + 2)
        for y in range(y0, y1):
            for x in range(x0, x1):
                dx = (x - cx) / max(rx, 0.01)
                dy = (y - cy) / max(ry, 0.01)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def outline_auto(self, x1: int, y1: int, x2: int, y2: int, c: tuple):
        """Add 4-neighbor outer/edge outline only on transparent pixels bordering filled pixels in region."""
        to_set = []
        for y in range(max(0, y1), min(self.h, y2 + 1)):
            for x in range(max(0, x1), min(self.w, x2 + 1)):
                if self.get(x, y)[3] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and self.get(nx, ny)[3] == 255:
                            to_set.append((x, y))
                            break
        for x, y in to_set:
            self.set(x, y, c)

    def save(self, path: Path):
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"Alpha violation at ({x},{y}): {a}"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"Pure black at ({x},{y})"
                    assert (r, g, b) in ALLOWED_RGB, f"Palette violation at ({x},{y}): {(r,g,b)}"
        self.img.save(path)


def draw_hen(c: Canvas, bx: int, by: int, facing: str = "right", color: str = "white"):
    """Draw an expressive plump 1x-readable hen (~10x10 px) at top-left anchor (bx, by)."""
    if color == "white":
        b_hi, b_mid, b_lo, b_out = P["white"][6], P["white"][5], P["coolwhite"][2], P["coolwhite"][0]
        wing = P["white"][4]
        tail_hi, tail_lo = P["white"][6], P["coolwhite"][3]
    else:
        b_hi, b_mid, b_lo, b_out = P["rooftile"][5], P["rooftile"][4], P["cha"][2], P["cha"][0]
        wing = P["cha"][4]
        tail_hi, tail_lo = P["cha"][3], P["cha"][1]

    def fx(dx: int) -> int:
        return bx + dx if facing == "right" else bx + (9 - dx)

    # Ground shadow & legs
    c.hline(bx + 2, bx + 8, by + 9, P["pavement"][0])
    c.set(fx(4), by + 8, P["yellow"][3])
    c.set(fx(6), by + 8, P["yellow"][2])

    # Plump oval body (dy 4..7, dx 2..7)
    for dy in range(4, 8):
        for dx in range(2, 8):
            if (dx in (2, 7)) and (dy in (4, 7)):
                continue
            col = b_hi if dy == 4 else (b_mid if dy in (5, 6) else b_lo)
            c.set(fx(dx), by + dy, col)
    # Wing tuck accent
    c.set(fx(4), by + 5, wing)
    c.set(fx(5), by + 5, b_hi)
    c.set(fx(4), by + 6, b_lo)
    c.set(fx(5), by + 6, wing)

    # Pert tail feathers (dx 0..2, dy 3..5)
    c.set(fx(1), by + 3, tail_hi)
    c.set(fx(0), by + 3, tail_lo)
    c.set(fx(1), by + 4, tail_hi)
    c.set(fx(1), by + 5, tail_lo)
    c.set(fx(2), by + 4, b_hi)

    # Neck & head (dx 6..8, dy 2..4)
    c.set(fx(6), by + 3, b_hi)
    c.set(fx(7), by + 2, b_hi)
    c.set(fx(8), by + 2, b_mid)
    c.set(fx(7), by + 3, b_mid)
    c.set(fx(8), by + 3, b_mid)
    c.set(fx(6), by + 4, b_mid)
    c.set(fx(7), by + 4, b_mid)

    # Outline around body/tail/head before facial features
    for dy in range(1, 9):
        for dx in range(0, 10):
            px_x, px_y = bx + dx, by + dy
            if c.get(px_x, px_y)[3] == 0:
                for nx, ny in ((px_x - 1, px_y), (px_x + 1, px_y), (px_x, px_y - 1), (px_x, px_y + 1)):
                    v = c.get(nx, ny)
                    if v in (b_hi, b_mid, b_lo, wing, tail_hi, tail_lo):
                        c.set(px_x, px_y, b_out)
                        break

    # Red serrated comb, wattle, crisp eye & golden beak
    c.set(fx(7), by + 1, P["red"][4])
    c.set(fx(8), by + 1, P["red"][3])
    c.set(fx(6), by + 1, P["red"][2])
    c.set(fx(8), by + 4, P["red"][3])   # wattle
    c.set(fx(7), by + 2, P["kuro"][0])  # eye
    c.set(fx(9), by + 3, P["yellow"][4])  # beak


def draw_chick(c: Canvas, bx: int, by: int, facing: str = "right"):
    """Tiny adorable 5x5 golden chick."""
    def fx(dx: int) -> int:
        return bx + dx if facing == "right" else bx + (4 - dx)

    c.hline(bx + 1, bx + 3, by + 4, P["pavement"][0])
    c.set(fx(2), by + 4, P["orange"][3])
    # Fluffy golden puffball
    c.set(fx(1), by + 1, P["yellow"][5])
    c.set(fx(2), by + 1, P["yellow"][5])
    c.set(fx(3), by + 1, P["yellow"][4])
    c.set(fx(1), by + 2, P["yellow"][4])
    c.set(fx(2), by + 2, P["yellow"][3])
    c.set(fx(3), by + 2, P["yellow"][4])
    c.set(fx(1), by + 3, P["yellow"][2])
    c.set(fx(2), by + 3, P["yellow"][2])
    c.set(fx(3), by + 3, P["yellow"][1])
    # Eye & tiny orange beak
    c.set(fx(3), by + 1, P["kuro"][0])
    c.set(fx(4), by + 2, P["orange"][3])
    c.set(fx(0), by + 2, P["yellow"][2])


# ==============================================================================
# 1. jp-j01-chicken-coop-wood (3x2 = 48x32, Form-Class A)
# ==============================================================================
def make_chicken_coop_wood() -> Canvas:
    c = Canvas(48, 32)

    # Grounded opaque shadows
    c.rect(1, 24, 5, 25, P["pavement"][0])
    c.rect(4, 27, 36, 29, P["pavement"][0])
    c.hline(5, 35, 28, P["kuro"][0])
    c.rect(8, 28, 15, 30, P["pavement"][0])

    # --- Protruding Side Nest Box on left (x=0..4, y=14..24) ---
    c.frame(0, 14, 4, 24, P["wood"][0])
    c.hline(1, 4, 15, P["cedar"][5])
    c.hline(1, 4, 16, P["cedar"][4])
    c.hline(1, 4, 17, P["cedar"][6])      # crisp front lip
    c.hline(1, 4, 18, P["darkwood"][1])  # eave shadow + straw wisps
    c.set(2, 18, P["straw"][5])
    c.set(3, 19, P["straw"][4])
    for y in range(19, 24):
        col = P["cedar"][3] if y % 2 == 1 else P["cedar"][2]
        c.hline(1, 3, y, col)
    c.set(2, 19, P["straw"][5])

    # --- Main Coop Structure (walls x=4..34, overhanging roof x=2..35, y=2..27) ---
    # 1) 10px Parallel Rectangular 3/4 Sloped Corrugated Tin Roof (x=2..35, y=2..11)
    c.hline(2, 35, 2, P["steel"][0])
    c.vline(2, 2, 11, P["steel"][0])
    c.vline(35, 2, 11, P["steel"][0])
    c.hline(3, 34, 3, P["steel"][5])  # ridge cap
    for x in range(3, 35):
        mod = (x - 3) % 3
        for y in range(4, 11):
            if mod == 0:
                col = P["steel"][5] if y < 7 else P["steel"][4]
            elif mod == 1:
                col = P["steel"][3] if y < 8 else P["steel"][2]
            else:
                col = P["steel"][2] if y < 8 else P["steel"][1]
            # Purlin nail line at y=7
            if y == 7 and mod == 0 and x % 6 == 3:
                col = P["steel"][2]
            c.set(x, y, col)
        # Crisp corrugated front wave lip at y=11
        c.set(x, 11, P["steel"][6] if mod == 0 else (P["steel"][4] if mod == 1 else P["steel"][1]))

    # Authentic weathered warm rust patches on tin roof
    for rx, ry, rc in [
        (7, 5, P["rooftile"][3]), (8, 5, P["rooftile"][4]), (7, 6, P["cha"][3]),
        (19, 7, P["rooftile"][3]), (20, 8, P["rooftile"][2]), (19, 8, P["rooftile"][4]),
        (28, 4, P["cha"][3]), (29, 5, P["rooftile"][3]), (30, 5, P["rooftile"][2]),
        (12, 9, P["rooftile"][2]), (13, 10, P["cha"][3]),
    ]:
        c.set(rx, ry, rc)

    # Under-eave shadow across full coop front (y=12)
    c.hline(4, 34, 12, P["darkwood"][0])

    # 2) Left Enclosed Timber Roost Cabin (x=4..18, y=13..27)
    c.vline(4, 12, 27, P["wood"][0])
    c.vline(18, 12, 27, P["wood"][0])
    c.hline(4, 18, 27, P["wood"][0])
    for y in range(13, 27):
        if y in (16, 19, 22, 25):
            c.hline(5, 17, y, P["wood"][2])
        else:
            tone = P["cedar"][4] if y < 20 else P["cedar"][3]
            c.hline(5, 17, y, tone)
    # Corner timber trim posts
    c.vline(5, 13, 26, P["wood"][3])
    c.vline(17, 13, 26, P["wood"][2])
    # Small slatted upper vent window
    c.rect(8, 14, 14, 15, P["darkwood"][0])
    c.vline(10, 14, 15, P["cedar"][3])
    c.vline(12, 14, 15, P["cedar"][3])

    # Arched chicken pop-door & wooden walk-ramp
    c.rect(9, 19, 14, 26, P["wood"][1])
    c.rect(10, 20, 13, 26, P["kuro"][0])
    c.hline(10, 13, 19, P["wood"][1])
    for ry in range(25, 30):
        c.set(8, ry, P["wood"][0])
        c.set(14, ry, P["wood"][0])
        plank_c = P["wood"][2] if ry in (26, 28) else P["cedar"][5]
        c.hline(9, 13, ry, plank_c)
    c.hline(8, 14, 30, P["wood"][0])

    # 3) Right Unobstructed Wire-Mesh Run Pen (x=19..34, y=13..27)
    c.rect(19, 13, 33, 19, P["darkwood"][0])
    c.hline(19, 33, 16, P["wood"][2])  # interior roost perch bar
    for y in range(20, 26):
        for x in range(19, 34):
            c.set(x, y, P["soil"][1] if (x + y) % 3 else P["soil"][2])
    for sx, sy in [(20, 24), (21, 25), (29, 24), (30, 25), (31, 24), (25, 25)]:
        c.set(sx, sy, P["straw"][3])

    # Plump White Hen inside the wire pen (unobstructed! x=22..29, y=17..25)
    c.rect(22, 20, 27, 23, P["white"][5])
    c.hline(23, 26, 19, P["white"][6])
    c.set(21, 19, P["white"][6])       # tail
    c.set(21, 20, P["coolwhite"][3])
    c.rect(26, 18, 28, 20, P["white"][6])  # head
    c.set(27, 17, P["red"][4])         # comb
    c.set(28, 17, P["red"][3])
    c.set(27, 18, P["kuro"][0])        # crisp eye
    c.set(29, 19, P["yellow"][4])      # beak
    c.set(28, 20, P["red"][3])         # wattle
    c.hline(22, 26, 23, P["coolwhite"][2])
    c.set(23, 24, P["yellow"][3])
    c.set(25, 24, P["yellow"][3])

    # Fine galvanized wire-mesh diamond lattice around/across pen (never covering hen's head!)
    for y in range(14, 26):
        for x in range(19, 33):
            if (x + y) % 4 == 0 and (x - y) % 2 == 0:
                if not (22 <= x <= 29 and 17 <= y <= 23):
                    c.set(x, y, P["steel"][4] if y > 18 else P["steel"][3])
            elif (x - y) % 4 == 0 and (x + y) % 2 == 0:
                if not (21 <= x <= 29 and 17 <= y <= 24):
                    c.set(x, y, P["steel"][2])

    # Outer wooden frame of wire pen (no post cutting through the hen!)
    c.hline(19, 34, 13, P["wood"][3])
    c.vline(33, 13, 26, P["wood"][3])
    c.vline(34, 12, 27, P["wood"][0])
    c.hline(19, 33, 26, P["wood"][3])
    c.hline(19, 34, 27, P["wood"][0])

    # 4) Outdoor Pecking Brown/Red Hen on right (x=36..46, y=19..29) + scattered grain
    draw_hen(c, 36, 19, facing="right", color="brown")
    for gx, gy in [(45, 27), (46, 28), (44, 29), (35, 29), (16, 29)]:
        c.set(gx, gy, P["yellow"][4])

    return c


# ==============================================================================
# 2. jp-j01-chicken-feed-zone (2x2 = 32x32, Form-Class C)
# ==============================================================================
def make_chicken_feed_zone() -> Canvas:
    c = Canvas(32, 32)

    # --- Back-Left Galvanized Poultry Feeder (x=2..14, y=1..16) ---
    c.hline(3, 13, 16, P["pavement"][0])
    c.hline(7, 9, 2, P["red"][3])
    c.set(8, 1, P["red"][4])
    # 3/4 Conical galvanized cap (y=3..7)
    c.hline(6, 10, 3, P["steel"][0])
    c.hline(5, 11, 4, P["steel"][5])
    c.set(4, 5, P["steel"][0])
    c.hline(5, 8, 5, P["steel"][6])
    c.hline(9, 11, 5, P["steel"][3])
    c.set(12, 5, P["steel"][0])
    c.set(3, 6, P["steel"][0])
    c.hline(4, 8, 6, P["steel"][5])
    c.hline(9, 12, 6, P["steel"][2])
    c.set(13, 6, P["steel"][0])
    c.hline(3, 13, 7, P["steel"][1])
    # Cylindrical feed tube (x=5..11, y=8..11) with dark grain flow slots at y=11
    for y in range(8, 11):
        c.set(5, y, P["steel"][0])
        c.set(6, y, P["steel"][5])
        c.set(7, y, P["steel"][6])
        c.set(8, y, P["steel"][4])
        c.set(9, y, P["steel"][3])
        c.set(10, y, P["steel"][2])
        c.set(11, y, P["steel"][0])
    c.hline(5, 11, 11, P["steel"][1])
    for sx in (6, 8, 10):
        c.set(sx, 11, P["yellow"][2])
    # Wide elliptical pan tray filled with golden grain (x=2..14, y=11..15)
    c.set(3, 11, P["steel"][0])
    c.set(4, 11, P["steel"][0])
    c.set(12, 11, P["steel"][0])
    c.set(13, 11, P["steel"][0])
    c.set(2, 12, P["steel"][0])
    c.set(14, 12, P["steel"][0])
    c.set(2, 13, P["steel"][0])
    c.set(14, 13, P["steel"][0])
    c.hline(3, 13, 12, P["yellow"][4])
    c.hline(3, 13, 13, P["yellow"][5])
    for gx in (5, 8, 11):
        c.set(gx, 12, P["steel"][3])
        c.set(gx, 13, P["steel"][2])
    c.hline(3, 8, 14, P["steel"][5])
    c.hline(9, 13, 14, P["steel"][3])
    c.hline(3, 13, 15, P["steel"][0])

    # --- Back-Right Plastic Jar & Vivid Red Saucer Waterer (x=18..29, y=3..16) ---
    c.hline(19, 28, 16, P["pavement"][0])
    # Inverted translucent water bottle jar (x=20..27, y=3..11)
    c.hline(22, 25, 3, P["glass"][1])
    c.set(21, 4, P["glass"][1])
    c.hline(22, 24, 4, P["coolwhite"][5])
    c.set(25, 4, P["coolwhite"][3])
    c.set(26, 4, P["glass"][1])
    for y in range(5, 11):
        c.set(20, y, P["glass"][1])
        if y == 5:
            # Crisp water meniscus inside upper jar
            c.hline(21, 26, y, P["glass"][6])
            c.set(22, y, P["white"][6])
        else:
            c.set(21, y, P["white"][6] if y < 9 else P["glass"][6])
            c.set(22, y, P["glass"][5])
            c.set(23, y, P["glass"][4])
            c.set(24, y, P["glass"][4])
            c.set(25, y, P["glass"][3])
            c.set(26, y, P["glass"][2])
        c.set(27, y, P["glass"][1])
    c.set(24, 8, P["white"][6])  # tiny rising air bubble in water jar!

    # Vivid 2px-thick Red Circular Drinking Trough Base (x=18..29, y=10..15)
    c.set(19, 10, P["red"][0])
    c.set(28, 10, P["red"][0])
    c.set(18, 11, P["red"][0])
    c.set(19, 11, P["red"][3])
    c.set(28, 11, P["red"][2])
    c.set(29, 11, P["red"][0])
    c.set(18, 12, P["red"][0])
    c.hline(19, 28, 12, P["glass"][5])
    c.set(20, 12, P["white"][6])
    c.set(29, 12, P["red"][0])
    # Rich 2px shaded red saucer wall (y=13..14)
    for ry, r_hi, r_lo in [(13, P["red"][4], P["red"][3]), (14, P["red"][3], P["red"][1])]:
        c.set(18, ry, P["red"][0])
        c.hline(19, 24, ry, r_hi)
        c.hline(25, 28, ry, r_lo)
        c.set(29, ry, P["red"][0])
    c.hline(19, 28, 15, P["red"][0])

    # --- Two Plump Hens & Three Tiny Golden Chicks ---
    draw_hen(c, 1, 18, facing="right", color="white")
    draw_hen(c, 20, 16, facing="left", color="brown")

    draw_chick(c, 13, 14, facing="right")
    draw_chick(c, 12, 23, facing="left")
    draw_chick(c, 22, 25, facing="left")

    for gx, gy in [(11, 19), (17, 21), (18, 27), (11, 28), (20, 29)]:
        c.set(gx, gy, P["yellow"][4])

    return c


# ==============================================================================
# 3. jp-j01-beehive-boxes-jp (3x2 = 48x32, Form-Class A)
# ==============================================================================
def draw_hive_unit(c: Canvas, x1: int, x2: int, top_y: int, supers: int, lid_metal: bool, accent_green: bool = False):
    """Draw a strict Form-Class A 3/4 Japanese wooden beehive on grey cinderblocks."""
    c.hline(x1 + 1, x2 + 1, 28, P["pavement"][0])
    c.hline(x1 + 1, x2, 29, P["pavement"][0])

    # Cinderblock stand (y=24..27)
    c.frame(x1, 24, x2, 27, P["concrete"][0])
    c.hline(x1 + 1, x2 - 1, 24, P["concrete"][4])
    for y in range(25, 27):
        c.hline(x1 + 1, x2 - 1, y, P["concrete"][3])
    c.vline(x2 - 1, 25, 26, P["concrete"][2])
    c.rect(x1 + 2, 25, x1 + 3, 26, P["kuro"][1])
    c.rect(x2 - 3, 25, x2 - 2, 26, P["kuro"][1])

    # Protruding cedar landing board (y=23)
    c.hline(x1, x2, 23, P["cedar"][5])
    c.set(x1, 23, P["wood"][0])
    c.set(x2, 23, P["wood"][0])

    # 6px Parallel Rectangular 3/4 Overhanging Roof Cap (top_y .. top_y+6)
    # Follows view34-guide OK cabinet: 5px distinct top plane + 1px bright front bevel + 1px dark cap seam + eave shadow!
    lid_bot = top_y + 6
    border_c = P["steel"][0] if lid_metal else P["wood"][1]
    c.frame(x1, top_y, x2, lid_bot, border_c)
    for y in range(top_y + 1, lid_bot - 1):
        if lid_metal:
            col = P["steel"][4] if y < lid_bot - 2 else P["steel"][5]
        else:
            col = P["cream"][4] if y < lid_bot - 2 else P["cream"][5]
        c.hline(x1 + 1, x2 - 1, y, col)
    # Crisp 1px bright front bevel at lid_bot - 1, and dark overhanging lid bottom rim at lid_bot
    c.hline(x1 + 1, x2 - 1, lid_bot - 1, P["white"][6] if lid_metal else P["cream"][6])
    c.hline(x1, x2, lid_bot, border_c)

    # Hive wooden box body (x1+1 .. x2-1, y = lid_bot+1 .. 22)
    bx1, bx2 = x1 + 1, x2 - 1
    c.vline(bx1, lid_bot + 1, 22, P["cream"][0])
    c.vline(bx2, lid_bot + 1, 22, P["cream"][0])
    # 1px under-eave shadow below overhanging roof cap
    c.hline(bx1 + 1, bx2 - 1, lid_bot + 1, P["cream"][2])
    for y in range(lid_bot + 2, 23):
        c.hline(bx1 + 1, bx2 - 2, y, P["cream"][5] if y % 2 == 0 else P["cream"][4])
        c.set(bx2 - 1, y, P["cream"][3])

    if accent_green:
        c.hline(bx1 + 1, bx2 - 1, lid_bot + 2, P["midori"][5])

    if supers == 2:
        mid_y = (lid_bot + 1 + 22) // 2
        c.hline(bx1 + 1, bx2 - 1, mid_y, P["wood"][2])
        c.hline(bx1 + 1, bx2 - 1, mid_y + 1, P["cream"][2])
        c.hline(bx1 + 3, bx2 - 3, mid_y - 2, P["cream"][1])
        c.hline(bx1 + 3, bx2 - 3, mid_y + 3, P["cream"][1])
    else:
        grip_y = (lid_bot + 2 + 22) // 2
        c.hline(bx1 + 2, bx2 - 2, grip_y, P["cream"][1])

    # Dark entrance slot above landing board (y=22)
    c.hline(bx1 + 2, bx2 - 2, 22, P["kuro"][0])


def make_beehive_boxes_jp() -> Canvas:
    c = Canvas(48, 32)

    # Hive 1: Left single hive with galvanized sheet lid + grey river stone weight on top
    draw_hive_unit(c, 2, 12, top_y=7, supers=1, lid_metal=True)
    c.rect(6, 9, 8, 10, P["stone"][3])
    c.set(6, 9, P["stone"][5])
    c.set(8, 10, P["stone"][1])

    # Hive 2: Center taller 2-super honey hive (top_y=2..8)
    draw_hive_unit(c, 14, 25, top_y=2, supers=2, lid_metal=False)

    # Hive 3: Right single hive with pale green apiary band & moss fleck
    draw_hive_unit(c, 27, 37, top_y=7, supers=1, lid_metal=False, accent_green=True)
    c.set(28, 8, P["moss"][3])
    c.set(29, 8, P["moss"][4])

    # Tiny expressive 2px honeybees (on landing boards & hovering)
    for bx, by in [(7, 22), (19, 22), (13, 11), (26, 5), (32, 22)]:
        c.set(bx, by, P["yellow"][4])
        c.set(bx + 1, by, P["kuro"][0])
        if by < 20:
            c.set(bx, by - 1, P["white"][6])

    # --- Stainless Steel Bee Smoker Tin + Accordion Bellows (x=38..46, y=12..29) ---
    c.hline(39, 46, 28, P["pavement"][0])
    c.set(43, 12, P["white"][6])
    c.set(44, 13, P["coolwhite"][4])
    c.set(43, 14, P["white"][5])
    # Conical hinged smoker spout
    c.set(43, 15, P["kuro"][0])
    c.hline(42, 44, 16, P["steel"][5])
    c.set(41, 17, P["steel"][0])
    c.hline(42, 43, 17, P["steel"][6])
    c.set(44, 17, P["steel"][3])
    c.set(45, 17, P["steel"][0])
    c.hline(41, 45, 18, P["steel"][1])
    # Cylindrical stainless fire can (x=41..46, y=19..27)
    for y in range(19, 28):
        c.set(41, y, P["steel"][0])
        c.set(42, y, P["white"][6] if y < 25 else P["steel"][5])
        c.set(43, y, P["steel"][5])
        c.set(44, y, P["steel"][3])
        c.set(45, y, P["steel"][2])
        c.set(46, y, P["steel"][0])
    c.hline(41, 46, 27, P["steel"][0])
    # Wood-and-leather accordion bellows on left (x=38..40, y=19..26)
    c.vline(38, 19, 26, P["cedar"][4])
    c.set(38, 22, P["yellow"][4])  # tiny brass rivet
    c.vline(39, 20, 25, P["darkwood"][1])
    c.vline(40, 19, 26, P["cedar"][3])

    return c


# ==============================================================================
# 4. jp-j01-goat-tether-shed (3x2 = 48x32, Form-Class A)
# ==============================================================================
def make_goat_tether_shed() -> Canvas:
    c = Canvas(48, 32)

    # Ground shadows
    c.rect(3, 27, 36, 29, P["pavement"][0])
    c.hline(4, 35, 28, P["kuro"][0])
    c.hline(39, 45, 28, P["pavement"][0])

    # --- 1) 10px Deep Parallel Rectangular 3/4 Sloped Timber Lean-to Roof (x=2..36, y=2..11) ---
    c.hline(2, 36, 2, P["wood"][0])
    c.vline(2, 2, 11, P["wood"][0])
    c.vline(36, 2, 11, P["wood"][0])
    c.hline(3, 35, 3, P["cedar"][5])

    for y in range(4, 11):
        for x in range(3, 36):
            if (x - 3) % 5 == 0:
                col = P["wood"][1]
            elif y in (6, 9):
                col = P["wood"][3]
            else:
                col = P["cedar"][4] if y < 7 else (P["cedar"][3] if (x // 5) % 2 == 0 else P["wood"][4])
            c.set(x, y, col)

    # Charming green moss patch on upper-left roof corner
    for mx, my, mc in [
        (4, 3, P["moss"][3]), (5, 3, P["moss"][4]), (6, 4, P["moss"][3]),
        (4, 4, P["moss"][2]), (5, 4, P["moss"][3]), (7, 3, P["moss"][2]),
        (31, 4, P["moss"][2]), (32, 3, P["moss"][3]),
    ]:
        c.set(mx, my, mc)

    # Crisp 1px front eave lip at y=11 + deep under-eave shadow at y=12
    c.hline(3, 35, 11, P["cedar"][6])
    c.hline(3, 35, 12, P["darkwood"][0])

    # --- 2) Shaded Open Shelter Interior, Back Plank Wall & Straw Floor ---
    for y in range(13, 22):
        col = P["darkwood"][1] if y % 3 == 0 else P["darkwood"][2]
        c.hline(6, 32, y, col)
    for y in range(22, 28):
        for x in range(5, 34):
            h = (x * 7 + y * 13) % 5
            col = P["straw"][4] if h == 0 else (P["straw"][3] if h < 3 else P["straw"][2])
            if y == 27 and h < 2:
                col = P["straw"][5]
            c.set(x, y, col)

    # Sturdy front corner timber posts (left x=3..5, right x=33..35)
    for px0 in (3, 33):
        c.vline(px0, 12, 27, P["wood"][0])
        c.vline(px0 + 1, 12, 27, P["cedar"][4])
        c.vline(px0 + 2, 12, 27, P["wood"][2])
    c.vline(35, 12, 27, P["wood"][0])

    # --- 3) Slatted Wooden Hay Manger on Left (x=6..14, y=14..23) ---
    for hx in range(6, 15):
        c.set(hx, 14, P["straw"][5] if hx % 2 == 0 else P["yellow"][4])
        c.set(hx, 15, P["yellow"][3] if hx % 3 == 0 else P["straw"][4])
    c.hline(6, 14, 16, P["wood"][3])
    for y in range(17, 23):
        for x in range(6, 15):
            if x in (6, 8, 10, 12, 14):
                c.set(x, y, P["cedar"][3])
            else:
                c.set(x, y, P["straw"][4] if (x + y) % 2 == 0 else P["yellow"][3])
    c.hline(6, 14, 23, P["wood"][1])

    # --- 4) Friendly White Saanen Goat Resting in Shade (hand-sculpted, zero internal artifacts!) ---
    goat_pixels = set()

    def gset(gx: int, gy: int, gc: tuple):
        c.set(gx, gy, gc)
        goat_pixels.add((gx, gy))

    # Tucked resting body (x=16..27, y=20..26)
    for gy in range(20, 27):
        for gx in range(16, 28):
            if (gx == 16 and gy in (20, 26)) or (gx == 27 and gy == 20):
                continue
            col = P["white"][6] if gy == 20 else (P["white"][5] if gy < 25 else P["coolwhite"][2])
            if gy == 26:
                col = P["coolwhite"][1]
            gset(gx, gy, col)
    # Folded front knee & cute upturned tail
    gset(28, 25, P["white"][5])
    gset(28, 26, P["stone"][2])  # front hoof
    gset(15, 20, P["white"][6])  # upturned tail

    # Smooth continuous neck & head (x=24..31, y=16..20)
    for gy in range(18, 21):
        for gx in range(25, 28):
            gset(gx, gy, P["white"][5])
    for gy in range(16, 20):
        for gx in range(26, 31):
            if gx == 30 and gy == 16:
                continue
            gset(gx, gy, P["white"][6] if gy <= 17 else P["white"][5])
    gset(31, 17, P["white"][5])
    gset(31, 18, P["pink"][4])   # cute pink nose!
    # Floppy white ear on left of head
    gset(24, 16, P["white"][5])
    gset(25, 16, P["white"][6])
    gset(23, 17, P["white"][4])
    gset(24, 17, P["pink"][3])
    # Cute chin beard
    gset(29, 20, P["white"][5])
    gset(29, 21, P["coolwhite"][3])

    # Clean outer silhouette outline ONLY outside goat_pixels
    for gy in range(15, 28):
        for gx in range(14, 33):
            if (gx, gy) not in goat_pixels:
                for nx, ny in ((gx - 1, gy), (gx + 1, gy), (gx, gy - 1), (gx, gy + 1)):
                    if (nx, ny) in goat_pixels:
                        c.set(gx, gy, P["stone"][0])
                        break

    # Backwards-curved pale cream horns (y=13..15)
    c.set(26, 15, P["cream"][4])
    c.set(25, 14, P["cream"][5])
    c.set(24, 14, P["cream"][3])
    c.set(27, 15, P["cream"][3])
    c.set(26, 14, P["cream"][5])
    c.set(25, 13, P["cream"][3])
    # Gentle eye + red collar + tether rope to right post
    c.set(28, 17, P["kuro"][0])
    c.set(25, 20, P["red"][3])
    c.set(26, 20, P["red"][4])
    c.set(27, 20, P["red"][3])
    c.line(28, 21, 33, 21, P["straw"][3])

    # --- 5) Cylindrical Galvanized Metal Water Pail Outside Right (x=38..45, y=19..28) ---
    # True elliptical 3/4 open water rim (y=19..22)
    c.hline(39, 44, 19, P["steel"][0])
    c.set(38, 20, P["steel"][0])
    c.set(45, 20, P["steel"][0])
    c.hline(39, 44, 20, P["glass"][5])
    c.set(40, 20, P["white"][6])  # water glint
    c.set(38, 21, P["steel"][0])
    c.set(45, 21, P["steel"][0])
    c.hline(39, 44, 21, P["glass"][3])
    c.hline(39, 44, 22, P["steel"][6])
    # Cylindrical galvanized bucket body (y=22..27) + rounded elliptical base (y=28)
    for y in range(22, 28):
        c.set(38, y, P["steel"][0])
        if y > 22:
            c.set(39, y, P["steel"][5])
            c.set(40, y, P["steel"][6])
            c.set(41, y, P["steel"][4])
            c.set(42, y, P["steel"][3])
            c.set(43, y, P["steel"][2])
            c.set(44, y, P["steel"][1])
        c.set(45, y, P["steel"][0])
    # Curved wire bail handle draping across front (y=24..25)
    c.hline(40, 43, 24, P["steel"][2])
    c.hline(39, 44, 28, P["steel"][0])
    c.set(38, 27, TRANSPARENT)
    c.set(45, 27, TRANSPARENT)
    c.set(39, 27, P["steel"][0])
    c.set(44, 27, P["steel"][0])

    return c


# ==============================================================================
# 5. jp-j01-cattle-trough-hay (3x2 = 48x32, Form-Class A)
# ==============================================================================
def make_cattle_trough_hay() -> Canvas:
    c = Canvas(48, 32)

    # Ground shadows
    c.rect(4, 27, 23, 29, P["pavement"][0])
    c.hline(5, 22, 28, P["kuro"][0])
    c.rect(27, 27, 46, 29, P["pavement"][0])
    c.hline(28, 45, 28, P["kuro"][0])

    # --- 1) Left: Heavy Stadium-Oval Galvanized Livestock Water Trough (x=2..24, y=10..28, Class A) ---
    # 8px 3/4 open top rim & shimmering water plane (y=10..17, rounded stadium corners!)
    c.hline(4, 22, 10, P["steel"][0])
    c.set(3, 11, P["steel"][0])
    c.set(23, 11, P["steel"][0])
    c.hline(4, 22, 11, P["steel"][5])
    c.vline(2, 12, 25, P["steel"][0])
    c.vline(24, 12, 25, P["steel"][0])
    c.vline(3, 12, 16, P["steel"][5])
    c.vline(23, 12, 16, P["steel"][2])

    c.hline(4, 22, 12, P["steel"][2])
    for y in range(13, 17):
        col = P["glass"][3] if y == 13 else (P["glass"][4] if y < 16 else P["glass"][5])
        c.hline(4, 22, y, col)
    c.hline(8, 13, 14, P["glass"][6])
    c.set(9, 14, P["white"][6])
    c.set(10, 14, P["white"][6])
    c.hline(16, 20, 15, P["glass"][6])
    # Automatic orange float-valve cover on left end
    c.rect(4, 13, 6, 14, P["orange"][4])
    c.set(4, 14, P["orange"][2])
    c.set(7, 13, P["steel"][5])

    # Rounded rolled front rim at y=17 + 1px under-rim shadow at y=18
    c.hline(4, 22, 17, P["steel"][6])
    c.set(3, 17, P["steel"][4])
    c.set(23, 17, P["steel"][3])
    c.hline(3, 23, 18, P["steel"][1])

    # Corrugated galvanized front tank wall (x=3..23, y=19..26)
    for y in range(19, 26):
        base = P["steel"][5] if y in (19, 22, 25) else (P["steel"][3] if y in (20, 23) else P["steel"][2])
        for x in range(3, 24):
            col = base
            if x in (3, 4):
                col = P["steel"][5] if base != P["steel"][2] else P["steel"][3]
            elif x >= 21:
                col = P["steel"][2] if base == P["steel"][5] else P["steel"][1]
            c.set(x, y, col)
    c.set(3, 26, P["steel"][0])
    c.set(23, 26, P["steel"][0])
    c.hline(4, 22, 26, P["steel"][2])
    c.set(21, 25, P["yellow"][3])  # brass drain plug
    c.set(6, 25, P["moss"][2])
    c.hline(4, 22, 27, P["steel"][0])
    c.rect(5, 27, 7, 28, P["steel"][1])
    c.rect(19, 27, 21, 28, P["steel"][1])

    # --- 2) Right: Slatted Timber Hay Rack Stuffed with Golden Fodder (x=26..46, y=4..28, Class A) ---
    # Rectangular 3/4 top timber crib frame visibly embracing the golden fodder (x=26..46, y=6..13)
    c.frame(26, 6, 46, 13, P["wood"][0])
    c.hline(27, 45, 7, P["wood"][3])
    c.vline(27, 7, 12, P["cedar"][4])
    c.vline(45, 7, 12, P["wood"][3])

    # Organically tufted 3/4 golden fodder mound stuffed inside and rising over the top rail!
    tuft_tops = {
        28: 7, 29: 6, 30: 5, 31: 5, 32: 4, 33: 4, 34: 5, 35: 4,
        36: 4, 37: 4, 38: 5, 39: 4, 40: 4, 41: 5, 42: 5, 43: 6, 44: 7,
    }
    for x, ty in tuft_tops.items():
        for y in range(ty, 12):
            h = (x * 11 + y * 5) % 6
            if y <= ty + 1:
                col = P["yellow"][5] if h < 3 else P["straw"][5]
            elif y <= 9:
                col = P["straw"][5] if h == 0 else (P["yellow"][4] if h < 4 else P["straw"][4])
            else:
                col = P["straw"][4] if h < 2 else (P["yellow"][3] if h < 4 else P["straw"][3])
            c.set(x, y, col)
    c.outline_auto(28, 3, 44, 6, P["straw"][0])

    # Front horizontal top timber beam at y=12..13
    c.hline(27, 45, 12, P["cedar"][5])
    c.hline(27, 45, 13, P["wood"][1])

    # Sturdy corner timber posts (x=26..27 and x=45..46, y=6..28)
    for lx in (26, 45):
        c.vline(lx, 6, 28, P["wood"][0])
        c.vline(lx + 1, 7, 28, P["cedar"][4] if lx == 26 else P["wood"][3])
    c.vline(28, 13, 25, P["wood"][1])
    c.vline(44, 13, 25, P["wood"][0])

    # Slatted front hay crib (x=28..44, y=14..22): golden fodder bulging between cedar slats!
    for y in range(14, 23):
        for x in range(28, 45):
            if x in (30, 33, 36, 39, 42):
                c.set(x, y, P["cedar"][4] if y < 19 else P["cedar"][3])
            else:
                h = (x * 3 + y * 7) % 4
                c.set(x, y, P["yellow"][4] if h == 0 else (P["straw"][4] if h < 3 else P["orange"][3]))

    # Lower wooden catch-trough box (x=27..45, y=22..25)
    c.hline(27, 45, 22, P["cedar"][5])
    c.hline(27, 45, 23, P["cedar"][3])
    c.hline(27, 45, 24, P["wood"][2])
    c.hline(26, 46, 25, P["wood"][0])

    for hx, hy in [(29, 27), (30, 28), (35, 27), (36, 27), (41, 28)]:
        c.set(hx, hy, P["straw"][4])

    return c


# ==============================================================================
# 6. jp-j01-paddy-duck-house (2x2 = 32x32, Form-Class A)
# ==============================================================================
def make_paddy_duck_house() -> Canvas:
    c = Canvas(32, 32)

    # Ground shadows
    c.rect(3, 23, 20, 25, P["pavement"][0])
    c.rect(6, 26, 15, 29, P["pavement"][0])

    # --- 1) Miniature Pitched-Roof Wooden Aigamo Hut (x=1..21, y=2..24, Form-Class A) ---
    # 9px 3/4 Sloped Red-Cedar Plank Roof (x=1..21, y=2..10)
    c.hline(1, 21, 2, P["wood"][0])
    c.vline(1, 2, 10, P["wood"][0])
    c.vline(21, 2, 10, P["wood"][0])
    c.hline(2, 20, 3, P["rooftile"][5])
    for y in range(4, 10):
        for x in range(2, 21):
            if (x - 2) % 4 == 0 and x > 2:
                col = P["rooftile"][1]
            else:
                col = P["rooftile"][4] if y < 7 else P["rooftile"][3]
                if (x // 4) % 2 == 1 and y >= 6:
                    col = P["cedar"][4]
            c.set(x, y, col)
    c.hline(2, 20, 10, P["cedar"][6])
    c.hline(3, 19, 11, P["darkwood"][0])

    # Cozy Cedar Front Wall (x=3..19, y=12..23)
    c.vline(3, 11, 23, P["wood"][0])
    c.vline(19, 11, 23, P["wood"][0])
    c.hline(3, 19, 23, P["wood"][0])
    for y in range(12, 23):
        col = P["wood"][2] if y in (15, 19) else (P["cedar"][4] if y < 18 else P["cedar"][3])
        c.hline(4, 18, y, col)
    c.vline(4, 12, 22, P["cedar"][5])
    c.vline(18, 12, 22, P["wood"][3])
    # Tiny diamond ventilation cutout under gable
    c.set(11, 12, P["darkwood"][0])
    c.hline(10, 12, 13, P["darkwood"][0])

    # Arched duck doorway (x=8..14, y=15..22) with golden straw nest inside
    c.rect(8, 16, 14, 22, P["wood"][1])
    c.hline(9, 13, 15, P["wood"][1])
    c.rect(9, 16, 13, 21, P["kuro"][0])
    c.hline(9, 13, 21, P["straw"][4])
    c.set(10, 20, P["straw"][5])
    c.set(12, 20, P["straw"][3])

    # Grooved Wooden Plank Ramp extending forward (x=7..15, y=22..28)
    for ry in range(22, 29):
        c.set(7, ry, P["wood"][0])
        c.set(15, ry, P["wood"][0])
        col = P["wood"][2] if ry in (24, 26) else P["cedar"][5]
        c.hline(8, 14, ry, col)
    c.hline(7, 15, 28, P["wood"][0])

    # --- 2) Pair of Expressive Dabbling Aigamo Ducks ---
    # A) Brown/Mallard Aigamo Duck (back-right, x=21..30, y=12..21, facing right)
    c.hline(22, 28, 20, P["pavement"][0])
    c.set(25, 19, P["orange"][3])
    c.rect(22, 16, 27, 18, P["cha"][4])
    c.hline(23, 27, 15, P["cha"][5])
    c.set(21, 15, P["cha"][2])
    c.set(24, 17, P["cream"][4])
    c.set(25, 17, P["teal"][3])
    c.hline(26, 28, 15, P["white"][6])
    c.rect(26, 12, 28, 14, P["teal"][2])
    c.set(26, 12, P["teal"][3])
    c.outline_auto(20, 11, 30, 19, P["cha"][0])
    c.set(27, 13, P["kuro"][0])
    c.hline(29, 30, 13, P["yellow"][4])

    # B) Graceful Plump White Aigamo Duck (front-right, x=16..27, y=19..29, facing left)
    c.hline(18, 26, 29, P["pavement"][0])
    c.set(21, 28, P["orange"][3])
    c.set(23, 28, P["orange"][4])
    wduck = set()

    def wd(dx: int, dy: int, col: tuple):
        c.set(dx, dy, col)
        wduck.add((dx, dy))

    # Rounded plump white duck body + upturned tail
    for dy in range(23, 27):
        for dx in range(19, 26):
            if dx == 19 and dy == 26:
                continue
            col = P["white"][6] if dy == 23 else (P["white"][5] if dy < 26 else P["coolwhite"][2])
            wd(dx, dy, col)
    wd(20, 22, P["white"][6])
    wd(21, 22, P["white"][6])
    wd(26, 22, P["white"][6])       # pert upturned duck tail
    wd(26, 23, P["coolwhite"][3])
    # Rounded duck head & S-neck (x=18..21, y=19..22)
    wd(19, 19, P["white"][6])
    wd(20, 19, P["white"][6])
    for dx in range(18, 22):
        wd(dx, 20, P["white"][6])
    for dx in range(18, 21):
        wd(dx, 21, P["white"][5])
    wd(19, 22, P["white"][5])

    # Crisp outer contour around white duck (even over hut wall!)
    for dy in range(18, 28):
        for dx in range(17, 28):
            if (dx, dy) not in wduck:
                for nx, ny in ((dx - 1, dy), (dx + 1, dy), (dx, dy - 1), (dx, dy + 1)):
                    if (nx, ny) in wduck:
                        c.set(dx, dy, P["coolwhite"][0])
                        break

    c.set(19, 20, P["kuro"][0])        # crisp eye
    c.hline(16, 17, 21, P["orange"][4])  # flat orange duck bill
    c.set(17, 20, P["orange"][3])

    return c


# ==============================================================================
# 7. jp-j01-shiba-doghouse-farm (2x2 = 32x32, Form-Class A)
# ==============================================================================
def make_shiba_doghouse_farm() -> Canvas:
    c = Canvas(32, 32)

    # Ground shadows
    c.rect(2, 23, 21, 25, P["pavement"][0])
    c.hline(4, 8, 29, P["pavement"][0])
    c.rect(17, 27, 29, 29, P["pavement"][0])

    # --- 1) Classic Cedar Doghouse with Dark Kawara-Tiled Roof (x=1..22, y=2..24, Class A) ---
    c.hline(1, 22, 2, P["kawara"][0])
    c.vline(1, 2, 10, P["kawara"][0])
    c.vline(22, 2, 10, P["kawara"][0])
    c.hline(2, 21, 3, P["kawara"][5])
    for x in range(2, 22):
        mod = (x - 2) % 3
        for y in range(4, 10):
            if mod == 0:
                col = P["kawara"][4] if y < 8 else P["kawara"][3]
            elif mod == 1:
                col = P["kawara"][2]
            else:
                col = P["kawara"][1]
            c.set(x, y, col)
        c.set(x, 10, P["kawara"][5] if mod == 0 else P["kawara"][2])
    c.hline(3, 20, 11, P["darkwood"][0])

    # Warm Cedar Doghouse Body (x=3..20, y=12..24)
    c.vline(3, 11, 24, P["wood"][0])
    c.vline(20, 11, 24, P["wood"][0])
    for y in range(12, 23):
        col = P["wood"][2] if y in (15, 19) else (P["cedar"][4] if y < 18 else P["cedar"][3])
        c.hline(4, 19, y, col)
    c.vline(4, 12, 22, P["cedar"][5])
    # Cute white nameplate plaque ("ポチ") above entrance
    c.rect(9, 12, 14, 13, P["white"][6])
    c.set(10, 12, P["wood"][1])
    c.set(12, 13, P["wood"][1])
    c.set(13, 12, P["wood"][1])

    # Dark arched doghouse doorway (x=8..15, y=15..22)
    c.rect(8, 16, 15, 22, P["wood"][1])
    c.hline(9, 14, 15, P["wood"][1])
    c.rect(9, 16, 14, 22, P["kuro"][0])
    c.hline(9, 13, 22, P["cream"][3])
    c.hline(3, 20, 23, P["wood"][3])
    c.hline(2, 21, 24, P["wood"][0])

    # --- 2) Rounded Red Enamel Dog Food Bowl (x=3..9, y=25..28) ---
    c.hline(4, 8, 25, P["red"][0])
    c.set(3, 26, P["red"][0])
    c.set(9, 26, P["red"][0])
    c.hline(4, 8, 26, P["cha"][4])  # heaped kibble!
    c.set(5, 25, P["cha"][5])
    c.set(6, 25, P["cha"][4])
    c.set(3, 27, P["red"][0])
    c.hline(4, 6, 27, P["red"][4])
    c.hline(7, 8, 27, P["red"][2])
    c.set(9, 27, P["red"][0])
    c.hline(4, 8, 28, P["red"][0])

    # --- 3) Curled Happy Orange Shiba Inu Dog! (x=16..30, y=15..29) ---
    shiba = set()

    def sb(sx: int, sy: int, sc: tuple):
        c.set(sx, sy, sc)
        shiba.add((sx, sy))

    # Plump rounded curled toasted-orange body (x=18..27, y=22..27)
    for sy in range(22, 28):
        for sx in range(18, 28):
            if sx == 27 and sy in (22, 27):
                continue
            sb(sx, sy, P["orange"][4] if sy < 27 else P["orange"][2])
    for sx in range(19, 26):
        sb(sx, 22, P["orange"][5])
    # Cream-white urajiro chest & tucked front paws
    for sy in range(24, 28):
        for sx in range(18, 23):
            sb(sx, sy, P["cream"][6])
    sb(20, 27, P["cream"][3])  # paw cleft

    # Fluffy curled Shiba donut tail over right hip (x=25..29, y=19..23)
    for sy in range(19, 23):
        for sx in range(26, 30):
            if (sx == 29 and sy in (19, 22)) or (sx == 26 and sy == 19):
                continue
            sb(sx, sy, P["orange"][4])
    sb(27, 19, P["orange"][5])
    sb(28, 19, P["orange"][5])
    sb(27, 20, P["cream"][6])
    sb(28, 20, P["cream"][5])

    # Rounded Shiba head (x=17..23, y=17..22)
    for sy in range(17, 23):
        for sx in range(17, 24):
            if sy == 17 and sx in (17, 23):
                continue
            sb(sx, sy, P["orange"][4] if sy > 17 else P["orange"][5])
    # Cream urajiro cheeks & muzzle
    for sy in range(20, 23):
        for sx in range(18, 23):
            sb(sx, sy, P["cream"][6])
    sb(17, 21, P["cream"][5])
    sb(23, 21, P["cream"][5])

    # Pointed triangular Shiba ears (y=15..17)
    sb(17, 15, P["orange"][3])
    sb(17, 16, P["cream"][5])
    sb(18, 16, P["orange"][4])
    sb(23, 15, P["orange"][3])
    sb(22, 16, P["orange"][4])
    sb(23, 16, P["cream"][5])

    # Clean outer silhouette outline around Shiba Inu
    for sy in range(14, 29):
        for sx in range(16, 31):
            if (sx, sy) not in shiba:
                for nx, ny in ((sx - 1, sy), (sx + 1, sy), (sx, sy - 1), (sx, sy + 1)):
                    if (nx, ny) in shiba:
                        c.set(sx, sy, P["cha"][1])
                        break

    # Shiba eyebrow dots, happy eyes, button nose, tiny pink tongue & red collar!
    c.set(18, 18, P["cream"][6])
    c.set(22, 18, P["cream"][6])
    c.set(18, 19, P["kuro"][0])
    c.set(22, 19, P["kuro"][0])
    c.set(20, 20, P["kuro"][0])
    c.set(20, 22, P["pink"][4])
    c.hline(19, 21, 23, P["red"][3])

    return c


# ==============================================================================
# 8. jp-j01-feed-barrel-sacks (2x2 = 32x32, Form-Class A)
# ==============================================================================
def make_feed_barrel_sacks() -> Canvas:
    c = Canvas(32, 32)

    # Ground shadows
    c.hline(3, 29, 28, P["pavement"][0])
    c.hline(12, 28, 29, P["pavement"][0])

    # --- 1) Plump Pillowed Stacked Kraft Paper Feed Sacks (x=15..29, y=8..25, Class A) ---
    # Lower two pillowed sacks (bottom y=20..25, middle y=15..20) with pinched sack corners!
    for sy_top, sy_bot in [(20, 25), (15, 20)]:
        c.hline(16, 28, sy_top, P["wood"][1])
        c.hline(16, 28, sy_bot, P["wood"][1])
        for y in range(sy_top + 1, sy_bot):
            c.set(15, y, P["wood"][1])
            c.set(29, y, P["wood"][1])
            tone = P["cream"][5] if y == sy_top + 1 else (P["cream"][4] if y < sy_bot - 1 else P["cream"][2])
            c.hline(16, 28, y, tone)
            # Stitched white paper gusset ends
            c.set(16, y, P["white"][5])
            c.set(28, y, P["white"][4])

    # Top sack with full 6px 3/4 pillowed top surface (y=8..13) + front belly roll (y=14..15)
    c.hline(16, 28, 8, P["wood"][1])
    c.hline(16, 28, 15, P["wood"][1])
    for y in range(9, 15):
        c.set(15, y, P["wood"][1])
        c.set(29, y, P["wood"][1])
        if y < 12:
            tone = P["cream"][5]
        elif y == 12:
            tone = P["cream"][4]
        elif y == 13:
            tone = P["cream"][6]  # pillowed 3/4 front roll highlight
        else:
            tone = P["cream"][3]
        c.hline(16, 28, y, tone)
        c.set(16, y, P["white"][6] if y < 13 else P["white"][5])
        c.set(28, y, P["white"][5] if y < 13 else P["white"][4])
    # Printed green & red JA livestock feed emblem on 3/4 top face
    c.rect(19, 10, 21, 11, P["green"][3])
    c.rect(23, 10, 25, 11, P["red"][3])

    # --- 2) Blue Lidded Livestock Grain Drum (Left, x=2..14, y=4..27, Form-Class A Cylinder) ---
    for y in range(7, 27):
        xs = range(3, 14) if y == 26 else range(2, 15)
        for x in xs:
            if x == min(xs) or x == max(xs):
                col = P["navy"][0]
            elif x <= 4:
                col = P["blue"][4]
            elif x <= 6:
                col = P["blue"][5]
            elif x <= 10:
                col = P["blue"][3]
            elif x <= 12:
                col = P["blue"][2]
            else:
                col = P["blue"][1]
            c.set(x, y, col)
    c.hline(4, 12, 27, P["navy"][0])
    c.hline(3, 13, 14, P["blue"][5])
    c.hline(3, 13, 15, P["blue"][1])
    c.hline(3, 13, 21, P["blue"][5])
    c.hline(3, 13, 22, P["blue"][1])
    c.rect(6, 17, 10, 19, P["white"][5])
    c.hline(6, 10, 17, P["red"][3])

    # 6px 3/4 Elliptical Galvanized-Clamp Lid Top (x=2..14, y=4..9)
    c.hline(4, 12, 4, P["steel"][1])
    c.hline(3, 13, 5, P["steel"][5])
    c.hline(3, 13, 8, P["steel"][4])
    c.hline(4, 12, 9, P["steel"][1])
    c.set(2, 6, P["steel"][1])
    c.set(14, 6, P["steel"][1])
    c.set(2, 7, P["steel"][1])
    c.set(14, 7, P["steel"][1])
    c.hline(4, 12, 5, P["blue"][4])
    c.hline(3, 13, 6, P["blue"][5])
    c.hline(3, 13, 7, P["blue"][4])
    c.hline(4, 12, 8, P["blue"][3])
    c.set(8, 9, P["steel"][6])

    # --- 3) Foreground: Crisp 3/4 Cubic White Mineral Salt Lick Block (x=21..28, y=21..28) ---
    c.frame(21, 21, 28, 28, P["coolwhite"][0])
    # 3px 3/4 top face (y=22..24) + center mounting hole + front bevel separation
    c.hline(22, 27, 22, P["coolwhite"][5])
    c.hline(22, 27, 23, P["white"][6])
    c.set(24, 23, P["coolwhite"][1])  # spindle hole
    c.set(25, 23, P["coolwhite"][2])
    c.hline(22, 27, 24, P["white"][6])
    # Front vertical face (y=25..27) clearly darker than top face
    for y in range(25, 28):
        c.hline(22, 25, y, P["coolwhite"][3])
        c.hline(26, 27, y, P["coolwhite"][2])

    # --- 4) Rounded Galvanized Metal Grain Scoop Filled with Golden Corn (x=11..19, y=24..28) ---
    c.hline(11, 13, 25, P["cedar"][4])
    c.set(11, 26, P["wood"][1])
    c.hline(14, 18, 24, P["steel"][0])
    c.set(13, 25, P["steel"][0])
    c.set(13, 26, P["steel"][0])
    c.set(13, 27, P["steel"][0])
    c.hline(14, 18, 28, P["steel"][0])
    c.set(19, 25, P["steel"][0])
    c.set(19, 26, P["steel"][0])
    c.set(19, 27, P["steel"][0])
    c.hline(14, 17, 25, P["steel"][5])
    c.set(18, 25, P["yellow"][4])
    c.set(14, 26, P["steel"][4])
    c.hline(15, 18, 26, P["yellow"][5])
    c.set(14, 27, P["steel"][3])
    c.hline(15, 18, 27, P["yellow"][4])

    return c


# ==============================================================================
# 9. jp-j01-farm-milk-cans (2x2 = 32x32, Form-Class C)
# ==============================================================================
def draw_milk_churn(c: Canvas, cx: int, top_y: int, tag_col: tuple):
    """Draw a gleaming vintage 7px-wide aluminum dairy milk churn can centered at cx."""
    c.hline(cx - 3, cx + 3, top_y + 15, P["wood"][1])

    # Top lid handle + 4px 3/4 elliptical mushroom cap lid (top_y .. top_y+3)
    c.hline(cx - 1, cx + 1, top_y, P["steel"][5])
    c.hline(cx - 2, cx + 2, top_y + 1, P["steel"][4])
    c.set(cx - 1, top_y + 1, P["white"][6])
    c.set(cx - 3, top_y + 2, P["steel"][0])
    c.set(cx + 3, top_y + 2, P["steel"][0])
    c.hline(cx - 2, cx, top_y + 2, P["white"][6])
    c.hline(cx + 1, cx + 2, top_y + 2, P["steel"][4])
    c.hline(cx - 2, cx + 2, top_y + 3, P["steel"][1])

    # Narrow neck + dairy color tag + side ear handles (top_y+4 .. top_y+5)
    for y in (top_y + 4, top_y + 5):
        c.set(cx - 2, y, P["steel"][0])
        c.set(cx - 1, y, P["coolwhite"][5])
        c.set(cx, y, tag_col if y == top_y + 5 else P["steel"][4])
        c.set(cx + 1, y, tag_col if y == top_y + 5 else P["steel"][2])
        c.set(cx + 2, y, P["steel"][0])
    c.set(cx - 3, top_y + 5, P["steel"][4])
    c.set(cx + 3, top_y + 5, P["steel"][2])

    # Flared shoulder + gleaming cylindrical drum (top_y+6 .. top_y+14)
    for y in range(top_y + 6, top_y + 15):
        c.set(cx - 3, y, P["steel"][0])
        c.set(cx - 2, y, P["steel"][5])
        c.set(cx - 1, y, P["white"][6] if y < top_y + 13 else P["coolwhite"][5])
        c.set(cx, y, P["steel"][4])
        c.set(cx + 1, y, P["steel"][3])
        c.set(cx + 2, y, P["steel"][2] if y > top_y + 6 else P["steel"][1])
        c.set(cx + 3, y, P["steel"][0])
    c.hline(cx - 2, cx + 2, top_y + 13, P["steel"][2])
    c.set(cx - 1, top_y + 13, P["steel"][5])
    c.hline(cx - 2, cx + 2, top_y + 14, P["steel"][0])


def make_farm_milk_cans() -> Canvas:
    c = Canvas(32, 32)

    c.rect(4, 27, 29, 29, P["pavement"][0])

    # --- 1) Weathered Wooden Roadside Milk-Pickup Platform (x=2..29, y=16..29, Class C) ---
    c.rect(5, 21, 6, 26, P["wood"][1])
    c.rect(25, 21, 26, 26, P["wood"][1])
    c.hline(6, 25, 24, P["darkwood"][2])

    # 5px 3/4 Slatted Timber Deck Top (x=2..29, y=16..20)
    c.frame(2, 16, 29, 20, P["wood"][0])
    c.hline(3, 28, 17, P["cedar"][4])
    c.hline(3, 28, 18, P["wood"][2])
    c.hline(3, 28, 19, P["cedar"][5])
    c.hline(3, 28, 20, P["cedar"][6])
    c.hline(3, 28, 21, P["wood"][2])
    # Tiny white farm collection number plate nailed on front apron beam
    c.rect(7, 20, 9, 21, P["white"][5])
    c.set(8, 21, P["blue"][3])

    for lx in (3, 27):
        c.vline(lx, 21, 29, P["wood"][0])
        c.vline(lx + 1, 21, 29, P["cedar"][4])
        c.vline(lx + 2 if lx == 3 else lx - 1, 21, 29, P["wood"][2])
    c.hline(3, 5, 29, P["wood"][0])
    c.hline(26, 28, 29, P["wood"][0])
    c.set(6, 22, P["wood"][3])
    c.set(5, 23, P["wood"][3])
    c.set(25, 22, P["wood"][3])
    c.set(26, 23, P["wood"][3])

    # --- 2) Three Gleaming Vintage Aluminum Milk Churn Cans ---
    draw_milk_churn(c, 7, top_y=3, tag_col=P["red"][3])
    draw_milk_churn(c, 24, top_y=3, tag_col=P["red"][3])
    draw_milk_churn(c, 16, top_y=4, tag_col=P["blue"][3])

    return c


# ==============================================================================
# 10. jp-j01-barn-wheelbarrow-hay (2x2 = 32x32, Form-Class C)
# ==============================================================================
def make_barn_wheelbarrow_hay() -> Canvas:
    c = Canvas(32, 32)

    # Ground shadows under support legs, coiled rope, and wheel
    c.rect(9, 27, 28, 29, P["pavement"][0])
    c.hline(10, 27, 28, P["kuro"][0])

    # --- 1) Back Handle & Back Support Leg (higher & darker for 3/4 depth offset) ---
    c.hline(2, 4, 13, P["red"][2])
    c.hline(5, 8, 14, P["steel"][2])
    c.vline(9, 19, 25, P["steel"][1])
    c.set(10, 25, P["steel"][1])

    # --- 2) Crisp Round Front Rubber Tire Wheel (x=22..29, y=20..28) ---
    for wy in range(20, 28):
        for wx in range(22, 30):
            dx = (wx - 25.5) / 3.7
            dy = (wy - 23.5) / 3.9
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                col = P["asphalt"][0] if r2 > 0.45 else P["asphalt"][2]
                if r2 > 0.65 and wy <= 22:
                    col = P["asphalt"][3]  # top rubber tread sheen
                c.set(wx, wy, col)
    c.rect(25, 23, 26, 24, P["red"][3])
    c.set(25, 23, P["steel"][5])
    c.line(20, 21, 25, 23, P["steel"][4])
    c.line(20, 22, 24, 24, P["steel"][2])

    # --- 3) Heaped Mound of Golden Hay (x=8..25, y=6..15) ---
    for y in range(6, 16):
        for x in range(8, 26):
            dx = (x - 16.5) / 8.8
            dy = (y - 12.0) / 6.2
            if dx * dx + dy * dy <= 1.0:
                h = (x * 7 + y * 11) % 6
                if y <= 8:
                    col = P["yellow"][5] if h < 2 else (P["straw"][5] if h < 4 else P["yellow"][4])
                elif y <= 11:
                    col = P["straw"][5] if h == 0 else (P["yellow"][4] if h < 3 else P["straw"][4])
                else:
                    col = P["straw"][4] if h < 2 else (P["yellow"][3] if h < 4 else P["orange"][3])
                c.set(x, y, col)
    c.outline_auto(7, 5, 26, 14, P["straw"][0])

    # --- 4) Rust-Flecked Blue Pressed-Steel Tray (x=7..26, y=13..22) ---
    for y in range(13, 23):
        x_left = 7 + (y - 13) // 3
        x_right = 26 - max(0, (y - 14)) // 2
        for x in range(x_left, x_right + 1):
            if y == 13:
                col = P["blue"][5]
            elif y == 14:
                col = P["blue"][4]
            elif y == 22 or x == x_left or x == x_right:
                col = P["navy"][0]
            elif y >= 20:
                col = P["blue"][1]
            else:
                col = P["blue"][3] if x < 20 else P["blue"][2]
            c.set(x, y, col)
    for hx, hy in [(10, 13), (14, 13), (15, 14), (19, 13), (22, 13)]:
        c.set(hx, hy, P["yellow"][4])
    for rx, ry, rc in [
        (12, 17, P["rooftile"][3]), (13, 18, P["cha"][3]),
        (18, 19, P["rooftile"][4]), (19, 19, P["rooftile"][2]),
        (22, 16, P["rooftile"][3]),
    ]:
        c.set(rx, ry, rc)

    # --- 5) Front Handle Bar & Front Support Leg (lower & brighter!) ---
    c.hline(1, 3, 16, P["red"][4])
    c.hline(1, 3, 17, P["red"][2])
    c.line(4, 17, 10, 19, P["steel"][5])
    c.line(4, 18, 10, 20, P["steel"][2])
    c.line(9, 20, 10, 27, P["steel"][4])
    c.line(12, 21, 11, 27, P["steel"][3])
    c.set(10, 28, P["steel"][0])
    c.set(11, 28, P["steel"][0])

    # --- 6) Three-Prong Pitchfork Resting Across Hay Mound (x=4..24, y=2..13) ---
    c.set(4, 3, P["wood"][2])
    c.set(5, 2, P["cedar"][4])
    c.set(4, 4, P["cedar"][4])
    c.line(5, 3, 17, 9, P["cedar"][5])
    c.line(5, 4, 17, 10, P["wood"][2])
    c.vline(18, 8, 11, P["steel"][5])
    c.hline(19, 23, 8, P["steel"][6])
    c.hline(19, 24, 10, P["steel"][5])
    c.hline(19, 22, 12, P["steel"][4])

    # --- 7) Rounded 3/4 Oval Coiled Hemp Rope on Ground (x=13..20, y=24..28) ---
    c.hline(14, 19, 24, P["soil"][1])
    c.hline(14, 19, 28, P["soil"][1])
    for ry in (25, 26, 27):
        c.set(13, ry, P["soil"][1])
        c.set(20, ry, P["soil"][1])
    # Braided rope strands around dark center hole
    for rx in range(14, 20):
        c.set(rx, 25, P["cream"][4] if rx % 2 == 0 else P["straw"][4])
        c.set(rx, 27, P["straw"][4] if rx % 2 == 0 else P["straw"][2])
    c.set(14, 26, P["cream"][4])
    c.set(19, 26, P["straw"][3])
    c.hline(15, 18, 26, P["soil"][0])  # inner oval coil opening
    c.set(19, 28, P["straw"][4])       # loose rope tail tip

    return c


SPRITES = [
    ("jp-j01-chicken-coop-wood", 3, 2, "A", make_chicken_coop_wood),
    ("jp-j01-chicken-feed-zone", 2, 2, "C", make_chicken_feed_zone),
    ("jp-j01-beehive-boxes-jp", 3, 2, "A", make_beehive_boxes_jp),
    ("jp-j01-goat-tether-shed", 3, 2, "A", make_goat_tether_shed),
    ("jp-j01-cattle-trough-hay", 3, 2, "A", make_cattle_trough_hay),
    ("jp-j01-paddy-duck-house", 2, 2, "A", make_paddy_duck_house),
    ("jp-j01-shiba-doghouse-farm", 2, 2, "A", make_shiba_doghouse_farm),
    ("jp-j01-feed-barrel-sacks", 2, 2, "A", make_feed_barrel_sacks),
    ("jp-j01-farm-milk-cans", 2, 2, "C", make_farm_milk_cans),
    ("jp-j01-barn-wheelbarrow-hay", 2, 2, "C", make_barn_wheelbarrow_hay),
]


def build_preview_4x(rendered):
    """Generate a crisp labeled nearest-neighbor 4x QA contact sheet (preview_4x.png)."""
    cols = 2
    rows = (len(rendered) + cols - 1) // cols
    cell_w = 340
    cell_h = 190
    sheet = Image.new("RGBA", (cols * cell_w + 24, rows * cell_h + 52), (32, 34, 44, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (16, 14),
        "J01 Inaka Farm - Batch j01_b07 (4x Nearest-Neighbor + 1x Inset QA Sheet)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (sid, tw, th, fclass, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        ox = 12 + col * cell_w
        oy = 42 + row * cell_h

        draw.rectangle([ox, oy, ox + cell_w - 10, oy + cell_h - 10], fill=(44, 47, 60, 255), outline=(82, 88, 108, 255))
        label = f"{idx+1}. {sid} ({tw}x{th} = {img.width}x{img.height}px, Class {fclass})"
        draw.text((ox + 8, oy + 6), label, fill=(240, 232, 196, 255), font=font)

        z4 = img.resize((img.width * 4, img.height * 4), Image.Resampling.NEAREST)
        bx, by = ox + 14, oy + 32
        for cy in range(0, z4.height, 8):
            for cx in range(0, z4.width, 8):
                chk = (64, 68, 82, 255) if ((cx // 8 + cy // 8) % 2 == 0) else (54, 58, 72, 255)
                draw.rectangle([bx + cx, by + cy, bx + min(cx + 7, z4.width - 1), by + min(cy + 7, z4.height - 1)], fill=chk)
        sheet.alpha_composite(z4, (bx, by))
        draw.rectangle([bx - 1, by - 1, bx + z4.width, by + z4.height], outline=(110, 120, 145, 255))

        ix = ox + 235
        iy = oy + 42
        draw.text((ix, iy - 14), "1x (grass / slate)", fill=(180, 188, 204, 255), font=font)
        draw.rectangle([ix, iy, ix + img.width + 11, iy + img.height + 11], fill=(75, 140, 60, 255))
        sheet.alpha_composite(img, (ix + 6, iy + 6))
        iy2 = iy + img.height + 20
        draw.rectangle([ix, iy2, ix + img.width + 11, iy2 + img.height + 11], fill=(112, 106, 128, 255))
        sheet.alpha_composite(img, (ix + 6, iy2 + 6))

    sheet.save(PREVIEW_PATH)


def main():
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered = []
    for sid, tw, th, fclass, fn in SPRITES:
        canvas = fn()
        assert canvas.w == tw * 16 and canvas.h == th * 16, f"Size mismatch for {sid}"
        out_path = PIECES_DIR / f"{sid}.png"
        canvas.save(out_path)
        rendered.append((sid, tw, th, fclass, canvas.img))
        print(f"Wrote {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(rendered)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
