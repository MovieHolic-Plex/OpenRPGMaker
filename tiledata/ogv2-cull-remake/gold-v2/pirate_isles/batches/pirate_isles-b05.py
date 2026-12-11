#!/usr/bin/env python3
"""Bespoke 1-pass pixel art generator for pirate_isles-b05 (10 items).

Strict rules:
- Zero shared box templates; each maritime/tavern/galley sprite is hand-authored.
- Locked palette only (pirate-isles.json, pv=0), binary alpha {0, 255} (av=0), zero #000000.
- Authentic 3/4 top-down orthographic projection matching view34-guide & pirate_isles-b01.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/pirate-isles.json"
OUT_DIR = Path(__file__).resolve().parent / "pirate_isles-b05_out"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    pal: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramp: list[tuple[int, int, int, int]] = []
        for h in hexes:
            h = h.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            ramp.append((rgb[0], rgb[1], rgb[2], 255))
        pal[name] = ramp
    return pal


P = load_palette()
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

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.set(x, y, c)

    def pts(self, coords: list[tuple[int, int]], c: tuple[int, int, int, int]) -> None:
        for x, y in coords:
            self.set(x, y, c)

    def save(self, name: str) -> None:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        self.im.save(OUT_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# 1. pi-fern (16x16) — Low walkable tropical jungle fern rosette
# ---------------------------------------------------------------------------
def make_pi_fern() -> None:
    c = Canvas(16, 16)
    f = P["foliage"]
    g = P["green"]
    ink = P["ink"][0]

    # Grounded soft shadow under outer frond tips
    c.pts([
        (2, 10), (1, 9), (14, 9), (13, 10),
        (2, 13), (3, 13), (4, 12), (6, 14), (7, 15), (8, 15),
        (10, 14), (12, 13), (13, 13), (11, 12)
    ], ink)

    # Rear-facing serrated fronds (3/4 background depth)
    c.pts([(5, 1), (6, 2), (7, 3), (7, 4), (6, 4)], f[2])
    c.pts([(10, 1), (9, 2), (8, 3), (9, 4), (10, 3)], f[2])
    c.pts([(4, 2), (11, 2), (2, 4), (13, 4)], f[1])
    c.pts([(5, 2), (6, 3), (9, 3)], f[4])

    # Organic rosette center (compact 2x2 deep heart, not boxy)
    c.pts([(6, 7), (7, 6), (8, 6), (9, 7), (6, 8), (9, 8), (7, 9), (8, 9)], f[1])
    c.pts([(7, 7), (8, 7), (7, 8), (8, 8)], f[0])

    # Upper-left sunlit arching frond ((6,6) -> (1,3))
    c.pts([(5, 6), (4, 5), (3, 4), (2, 3)], g[4])
    c.pts([(5, 5), (3, 3), (1, 3)], g[5])
    c.pts([(4, 6), (2, 4)], f[3])

    # Upper-right arching frond ((9,6) -> (14,3))
    c.pts([(10, 6), (11, 5), (12, 4), (13, 3)], f[4])
    c.pts([(10, 5), (12, 3), (14, 3)], f[5])
    c.pts([(11, 6), (13, 4)], f[2])

    # Wide left serrated frond ((6,8) -> (1,8))
    c.pts([(5, 8), (4, 8), (3, 8), (2, 8), (1, 8)], f[4])
    c.pts([(4, 7), (2, 7)], g[5])
    c.pts([(5, 7), (3, 7), (1, 7)], g[4])
    c.pts([(4, 9), (2, 9)], f[2])

    # Wide right serrated frond ((9,8) -> (14,8))
    c.pts([(10, 8), (11, 8), (12, 8), (13, 8), (14, 8)], f[3])
    c.pts([(10, 7), (12, 7), (14, 7)], f[5])
    c.pts([(11, 9), (13, 9)], f[1])

    # Front-left sweeping frond ((6,9) -> (2,12))
    c.pts([(6, 9), (5, 10), (4, 11), (3, 12), (2, 12)], g[3])
    c.pts([(5, 9), (4, 10), (3, 11)], g[5])
    c.pts([(6, 10), (5, 11), (4, 12)], f[2])

    # Front-center frond ((7,9) -> (7,14))
    c.pts([(7, 9), (7, 10), (7, 11), (7, 12), (7, 13), (7, 14)], f[4])
    c.pts([(6, 11), (6, 13)], g[4])
    c.pts([(8, 10), (8, 12), (8, 14)], f[2])

    # Front-right sweeping frond ((9,9) -> (13,12))
    c.pts([(9, 9), (10, 10), (11, 11), (12, 12), (13, 12)], f[3])
    c.pts([(10, 9), (11, 10), (12, 11)], f[5])
    c.pts([(9, 10), (10, 11), (11, 12)], f[1])

    # Curled bright fiddlehead shoots unfurling from heart
    c.pts([(7, 5), (6, 6)], g[5])
    c.set(7, 5, P["yellow"][4])
    c.set(8, 6, f[6])

    c.save("pi-fern")


# ---------------------------------------------------------------------------
# 2. pi-fire-pit (32x32) — Stone-ringed fire pit + open wooden tripod + pot
# ---------------------------------------------------------------------------
def make_pi_fire_pit() -> None:
    c = Canvas(32, 32)
    st = P["stone"]
    fl = P["flagstone"]
    ku = P["kuro"]
    sl = P["steel"]
    ch = P["cha"]
    dw = P["darkwood"]
    wd = P["wood"]
    sr = P["straw"]
    orng = P["orange"]
    yel = P["yellow"]
    red = P["red"]
    ink = P["ink"][0]

    # 1. Grounded elliptical contact shadow under wide boulder ring & tripod legs
    c.ellipse_fill(15.5, 24.2, 12.2, 5.8, ink)
    c.pts([(1, 27), (2, 28), (3, 28), (28, 28), (29, 28), (30, 27)], ink)

    def cobble(cx: int, cy: int, w: int, h: int, ramp: list, warm_inner: str = "") -> None:
        c.ellipse_fill(cx, cy, w / 2.0, h / 2.0, ramp[0])
        c.ellipse_fill(cx, cy - 0.3, w / 2.0 - 0.7, h / 2.0 - 0.6, ramp[2])
        c.ellipse_fill(cx - 0.4, cy - 0.9, w / 2.0 - 1.1, h / 2.0 - 1.2, ramp[4])
        c.set(int(cx - w / 4), int(cy - h / 4), ramp[5])
        if warm_inner == "south":
            c.hline(cx - 1, cx + 1, int(cy + h / 2 - 1), orng[2])
        elif warm_inner == "east":
            c.vline(int(cx + w / 2 - 1), cy - 1, cy + 1, orng[2])
        elif warm_inner == "west":
            c.vline(int(cx - w / 2 + 1), cy - 1, cy + 1, orng[2])
        elif warm_inner == "north":
            c.hline(cx - 1, cx + 1, int(cy - h / 2 + 1), orng[3])

    # 2. Rear boulder ring (wider ring so stones peek clearly around tripod!)
    cobble(10, 17, 6, 5, st, "south")
    cobble(16, 16, 6, 5, fl, "south")
    cobble(21, 17, 6, 5, st, "south")
    cobble(6, 20, 6, 5, fl, "east")
    cobble(25, 20, 6, 5, fl, "west")

    # 3. Recessed fire pit ash bed, charred logs, glowing embers & flames
    c.ellipse_fill(15.5, 22.8, 8.5, 3.8, P["asphalt"][0])
    c.ellipse_fill(15.5, 22.8, 7.2, 3.0, dw[1])
    c.line(8, 23, 22, 21, dw[2])
    c.line(8, 24, 22, 22, ch[2])
    c.line(9, 21, 23, 24, dw[3])
    c.pts([
        (11, 22), (12, 23), (14, 22), (15, 23), (16, 22), (17, 23),
        (19, 22), (20, 23), (13, 24), (16, 24), (18, 24)
    ], red[2])
    c.pts([(12, 22), (15, 22), (18, 22), (15, 23), (19, 23)], orng[3])
    # Flickering flames licking upward around cauldron belly
    c.pts([
        (10, 19), (11, 20), (12, 21), (13, 21),
        (20, 19), (19, 20), (18, 21),
        (14, 20), (15, 21), (16, 21), (17, 20)
    ], orng[4])
    c.pts([(11, 19), (13, 20), (15, 20), (17, 21), (19, 19), (14, 21)], yel[5])
    c.pts([(9, 18), (21, 18)], orng[3])

    # 4. Rear tripod leg — offset slightly right (x=17..18) so open air shows around chain!
    for step in range(13):
        y = 4 + step
        ix = 16 + (step // 5)
        c.set(ix, y, wd[2])
        c.set(ix + 1, y, wd[0])

    # 5. Hanging iron chain in open air (x=15) & wire bail handle
    c.pts([(15, 5), (15, 6), (15, 7), (15, 8), (15, 9), (15, 10)], sl[4])
    c.pts([(15, 6), (15, 8)], sl[2])
    # Curved wire bail handle leaving open air gap above pot
    c.pts([(10, 13), (11, 11), (12, 10), (14, 10)], sl[3])
    c.pts([(21, 13), (20, 11), (19, 10), (17, 10)], sl[2])

    # 6. Plump cast-iron stew cauldron (x=10..21, y=11..20)
    c.ellipse_fill(15.5, 16.2, 5.8, 4.4, ku[0])
    c.ellipse_fill(15.5, 16.0, 5.0, 3.7, ku[2])
    c.pts([(11, 15), (12, 15), (12, 16), (11, 16), (13, 16)], ku[4])
    c.set(12, 15, ku[5])
    c.pts([(18, 16), (19, 16), (19, 17), (18, 18)], ku[1])
    # Warm under-belly firelight reflection
    c.pts([(12, 19), (13, 20), (14, 20), (15, 20), (16, 20), (17, 20), (18, 19)], orng[2])
    c.pts([(14, 19), (15, 19), (16, 19)], orng[3])
    c.pts([(9, 14), (22, 14)], sl[3])  # Side iron ear rings

    # 3/4 elliptical cauldron rim (y=11..14) + bubbling golden stew
    c.ellipse_fill(15.5, 12.6, 5.5, 2.1, ku[1])
    c.ellipse_fill(15.5, 12.6, 4.7, 1.5, sl[3])
    c.hline(12, 18, 14, sl[4])
    c.ellipse_fill(15.5, 12.6, 4.0, 1.1, orng[3])
    c.pts([(13, 12), (14, 12), (15, 13), (16, 12), (17, 13)], orng[4])
    c.pts([(14, 13), (16, 12)], yel[5])
    c.set(15, 12, P["green"][4])

    # 7. Front boulder ring stones overlapping fire bed
    cobble(5, 23, 6, 5, st, "east")
    cobble(26, 23, 6, 5, st, "west")
    cobble(10, 26, 6, 5, fl, "north")
    cobble(21, 26, 6, 5, fl, "north")
    cobble(15, 27, 7, 5, st, "north")

    # 8. Slender 2px wooden tripod legs straddling wide to (2, 27) and (29, 27)
    for step in range(25):
        y = 3 + step
        lx = int(round(14.5 - step * (12.5 / 24.0)))
        c.set(lx, y, dw[1])
        c.set(lx + 1, y, ch[5] if step % 5 != 0 else ch[6])
        rx = int(round(16.5 + step * (12.5 / 24.0)))
        c.set(rx - 1, y, ch[4])
        c.set(rx, y, dw[1])

    # Crossed pole tips above apex (y=1..2)
    c.pts([(13, 1), (14, 2)], ch[5])
    c.pts([(18, 1), (17, 2)], ch[4])
    c.set(16, 1, wd[3])
    # Hemp rope lashing at tripod apex (x=14..17, y=3..5)
    c.rect(14, 3, 17, 5, sr[2])
    c.pts([(14, 3), (15, 3), (14, 4), (16, 4), (15, 5)], sr[4])
    c.set(15, 4, sr[5])

    c.save("pi-fire-pit")


# ---------------------------------------------------------------------------
# 3. pi-fireplace (32x32) — Tavern stone fireplace, logs, kettle, mantel props
# ---------------------------------------------------------------------------
def make_pi_fireplace() -> None:
    c = Canvas(32, 32)
    st = P["stone"]
    fl = P["flagstone"]
    ch = P["cha"]
    fw = P["floorwood"]
    dw = P["darkwood"]
    ku = P["kuro"]
    sl = P["steel"]
    orng = P["orange"]
    yel = P["yellow"]
    red = P["red"]
    gl = P["glass"]
    cr = P["cream"]
    ink = P["ink"][0]

    # Ground contact shadow
    c.hline(2, 29, 31, ink)
    c.pts([(1, 30), (30, 30)], ink)

    # Wide heavy driftwood mantel shelf (x=1..30, y=4..11) — 6px deep 3/4 top plane!
    c.rect(1, 4, 30, 11, dw[1])
    c.rect(2, 4, 29, 8, ch[5])       # Sunlit top surface
    c.hline(2, 29, 4, ch[4])         # Back bevel
    c.hline(2, 29, 6, fw[3])         # Wood plank grain seam
    c.pts([(5, 5), (15, 5), (20, 7), (27, 5), (12, 8)], ch[6])
    c.pts([(9, 7), (18, 5)], ch[4])
    c.hline(2, 29, 9, ch[7])         # Crisp 1px front edge highlight
    c.hline(2, 29, 10, ch[3])        # Front timber beam face
    c.hline(2, 29, 11, ch[2])
    # Iron corner straps on mantel beam
    c.rect(2, 9, 3, 11, ku[2])
    c.set(2, 9, sl[4])
    c.rect(28, 9, 29, 11, ku[2])
    c.set(28, 9, sl[3])

    # Props perched ON the deep mantel top plane (silhouetted cleanly at y=0..7)
    # 1) Green sea-glass rum bottle on left (x=4..7, y=0..7)
    c.hline(4, 8, 7, dw[1])
    c.set(5, 0, ch[6])               # Cork stopper
    c.set(6, 0, ch[4])
    c.rect(5, 1, 6, 2, gl[3])
    c.rect(4, 3, 7, 6, gl[2])
    c.vline(4, 3, 6, gl[4])
    c.set(4, 3, gl[6])
    c.vline(7, 3, 6, gl[0])
    c.rect(5, 4, 6, 5, cr[4])        # Rum label
    # 2) Pewter tankard next to bottle (x=10..12, y=3..7)
    c.rect(10, 4, 12, 7, sl[2])
    c.vline(10, 4, 6, sl[5])
    c.hline(10, 12, 3, cr[5])
    c.pts([(13, 5), (13, 6)], sl[3])
    # 3) Melting candle in brass saucer on right (x=23..27, y=1..7)
    c.hline(23, 27, 7, yel[1])
    c.hline(23, 26, 6, yel[4])
    c.rect(24, 3, 25, 6, cr[5])
    c.vline(24, 3, 6, cr[6])
    c.set(26, 5, cr[4])
    c.set(24, 1, yel[5])
    c.set(25, 2, orng[4])

    # Coursed stone masonry body (x=2..29, y=12..25)
    c.rect(2, 12, 29, 25, st[0])
    c.hline(3, 28, 12, dw[0])        # Under-mantel eave shadow
    courses = [
        (13, 15, [(3, 8, st), (9, 13, fl), (14, 17, st), (18, 22, fl), (23, 28, st)]),
        (17, 19, [(3, 6, fl), (25, 28, st)]),
        (21, 23, [(3, 7, st), (24, 28, fl)]),
        (25, 25, [(3, 7, fl), (24, 28, st)]),
    ]
    for y0, y1, blocks in courses:
        for bx0, bx1, ramp in blocks:
            c.rect(bx0, y0, bx1, y1, ramp[2])
            c.hline(bx0, bx1, y0, ramp[4])
            c.vline(bx0, y0, y1, ramp[3])
            c.vline(bx1, y0, y1, ramp[1])

    # Keystone & arched stone voussoirs framing firebox opening
    c.rect(14, 13, 17, 15, st[4])    # Raised center keystone
    c.vline(17, 13, 15, st[1])
    c.pts([(7, 16), (7, 15), (8, 14), (9, 14)], fl[3])
    c.pts([(24, 16), (24, 15), (23, 14), (22, 14)], fl[2])
    c.vline(7, 17, 25, orng[2])
    c.vline(24, 17, 25, P["brick"][2])

    # Deep recessed dark firebox interior (x=8..23, y=15..25)
    c.rect(8, 15, 23, 25, dw[0])
    c.pts([(10, 16), (14, 16), (18, 16), (11, 18), (20, 18)], dw[2])

    # Iron crane bar & hanging cast-iron kettle inside hearth
    c.hline(8, 16, 16, ku[3])
    c.set(15, 17, sl[4])
    c.pts([(13, 18), (14, 17), (16, 17), (17, 18)], ku[4])
    c.rect(13, 19, 18, 21, ku[2])
    c.hline(14, 17, 22, orng[3])
    c.hline(14, 17, 19, ku[4])
    c.set(14, 19, sl[5])
    c.pts([(11, 19), (12, 20)], ku[4])

    # Burning logs & bright tavern fire below kettle
    c.hline(10, 21, 24, dw[2])
    c.hline(11, 20, 25, red[2])
    c.pts([(10, 23), (12, 24), (19, 24), (21, 23)], ch[2])
    c.pts([
        (11, 22), (12, 21), (12, 22), (13, 23), (14, 23), (15, 23),
        (16, 23), (17, 23), (18, 22), (19, 21), (19, 22), (20, 23),
        (18, 20), (20, 21)
    ], orng[4])
    c.pts([(12, 23), (14, 22), (15, 23), (17, 22), (19, 23), (18, 21)], yel[5])
    c.pts([(11, 23), (16, 24), (20, 22)], orng[3])

    # Protruding raised front hearthstone apron (x=1..30, y=26..30)
    c.rect(1, 26, 30, 30, st[0])
    c.rect(2, 26, 29, 27, st[4])
    c.hline(10, 21, 26, P["rooftile"][5])
    c.hline(12, 19, 27, P["rooftile"][4])
    c.vline(9, 26, 29, st[2])
    c.vline(22, 26, 29, st[2])
    c.hline(2, 29, 28, st[5])
    c.hline(2, 29, 29, st[2])

    c.save("pi-fireplace")


# ---------------------------------------------------------------------------
# 4. pi-fish-rack (32x32) — Open 4-legged wooden drying table + split fish
# ---------------------------------------------------------------------------
def make_pi_fish_rack() -> None:
    c = Canvas(32, 32)
    ch = P["cha"]
    wd = P["wood"]
    dw = P["darkwood"]
    sr = P["straw"]
    tl = P["tile"]
    gl = P["glass"]
    ak = P["aka"]
    cr = P["cream"]
    ink = P["ink"][0]

    # 1. Clean 4-foot grounded contact shadows (open floor under table, zero ladder rungs!)
    c.rect(6, 23, 9, 24, ink)        # Rear-left foot shadow (offset inward/higher!)
    c.rect(22, 23, 25, 24, ink)      # Rear-right foot shadow
    c.rect(2, 28, 6, 29, ink)        # Front-left foot shadow
    c.rect(25, 28, 29, 29, ink)      # Front-right foot shadow

    # 2. Offset rear driftwood legs (x=6..8 and x=23..25, y=18..23 — clearly visible!)
    c.rect(6, 18, 8, 23, wd[0])
    c.vline(7, 19, 22, wd[3])
    c.rect(23, 18, 25, 23, wd[0])
    c.vline(24, 19, 22, wd[2])

    # 3. Elevated 3/4 slatted drying deck (x=2..29, y=6..18 — 12px deep top!)
    # Side rails tapering subtly from rear corners (x=4..27 at y=6) to front (x=2..29 at y=17)
    c.rect(3, 6, 5, 12, dw[1])
    c.vline(4, 7, 11, ch[5])
    c.rect(2, 11, 4, 18, dw[1])
    c.vline(3, 12, 17, ch[5])

    c.rect(26, 6, 28, 12, dw[1])
    c.vline(27, 7, 11, ch[4])
    c.rect(27, 11, 29, 18, dw[1])
    c.vline(28, 12, 17, ch[4])

    # Back rail (y=6..7)
    c.hline(5, 26, 6, dw[1])
    c.hline(5, 26, 7, ch[4])

    # Open bamboo/reed horizontal drying slats (1px transparent air gaps between slats!)
    for sy, xL, xR in ((9, 5, 26), (11, 4, 27), (13, 4, 27), (15, 4, 27)):
        c.hline(xL, xR, sy, sr[4])
        for knot_x in (9, 16, 22):
            c.set(knot_x, sy, sr[2])
        c.set(xL, sy, sr[2])
        c.set(xR, sy, sr[2])

    # Front rail (y=17..19)
    c.hline(2, 29, 17, ch[6])
    c.hline(2, 29, 18, ch[3])
    c.hline(3, 28, 19, dw[1])

    # Corner hemp rope lashings on the 4 frame corners
    for lx, ly in ((4, 7), (27, 7), (3, 17), (28, 17)):
        c.pts([(lx - 1, ly), (lx, ly), (lx, ly + 1)], sr[4])
        c.set(lx - 1, ly + 1, sr[2])

    # 4. Front driftwood legs (x=3..5 and x=26..28, y=19..28) + small corner gussets
    c.rect(3, 19, 5, 28, dw[1])
    c.vline(4, 19, 27, ch[5])
    c.pts([(6, 20), (7, 19)], ch[3])

    c.rect(26, 19, 28, 28, dw[1])
    c.vline(27, 19, 27, ch[4])
    c.pts([(25, 20), (24, 19)], ch[2])

    # Small dried golden kipper hanging by twine off the front-right post
    c.pts([(29, 18), (29, 19)], sr[3])
    c.pts([(29, 20), (30, 21), (29, 21), (29, 22), (30, 22), (29, 23)], P["orange"][4])
    c.pts([(28, 24), (30, 24)], ch[4])

    # 5. Four butterflied split sea fish laid out drying across the slats!
    def split_red_fish(x0: int, y0: int) -> None:
        c.rect(x0 + 1, y0 + 1, x0 + 3, y0 + 6, ak[3])
        c.vline(x0, y0 + 2, y0 + 5, tl[2])
        c.vline(x0 + 4, y0 + 2, y0 + 5, tl[1])
        c.pts([(x0 + 1, y0), (x0 + 2, y0), (x0 + 3, y0)], tl[4])
        c.vline(x0 + 1, y0 + 2, y0 + 5, ak[5])
        c.vline(x0 + 2, y0 + 2, y0 + 6, cr[5])   # Pale central spine bone
        c.pts([(x0 + 1, y0 + 3), (x0 + 3, y0 + 3), (x0 + 1, y0 + 5), (x0 + 3, y0 + 5)], cr[3])
        c.set(x0 + 2, y0 + 7, tl[3])
        c.pts([(x0 + 1, y0 + 8), (x0 + 3, y0 + 8)], tl[4])

    def split_silver_fish(x0: int, y0: int) -> None:
        c.rect(x0 + 1, y0 + 1, x0 + 3, y0 + 6, tl[3])
        c.vline(x0, y0 + 2, y0 + 5, tl[1])
        c.vline(x0 + 4, y0 + 2, y0 + 5, tl[0])
        c.pts([(x0 + 1, y0), (x0 + 2, y0)], gl[5])
        c.vline(x0 + 1, y0 + 1, y0 + 5, gl[5])
        c.vline(x0 + 2, y0 + 2, y0 + 5, cr[4])
        c.set(x0 + 1, y0 + 1, dw[0])
        c.set(x0 + 2, y0 + 7, tl[2])
        c.pts([(x0 + 1, y0 + 8), (x0 + 3, y0 + 8)], gl[4])

    split_red_fish(5, 8)
    split_silver_fish(11, 7)
    split_red_fish(16, 8)
    split_silver_fish(21, 8)

    c.save("pi-fish-rack")


# ---------------------------------------------------------------------------
# 5. pi-fishing-boat (48x32) — Small fishing skiff, short mast, furled sail, nets
# ---------------------------------------------------------------------------
def make_pi_fishing_boat() -> None:
    c = Canvas(48, 32)
    ch = P["cha"]
    fw = P["floorwood"]
    wd = P["wood"]
    dw = P["darkwood"]
    tl = P["tile"]
    gl = P["glass"]
    te = P["teal"]
    fo = P["foliage"]
    sr = P["straw"]
    cr = P["cream"]
    orng = P["orange"]
    red = P["red"]
    ku = P["kuro"]
    ink = P["ink"][0]

    def hull_bounds(x: int) -> tuple[int, int, int]:
        if x <= 8:
            t = (8 - x) / 5.0
            y_top = int(round(13 - 1.2 * t))
            y_near = int(round(21 - 2.0 * t))
            y_bot = int(round(27 - 2.5 * t))
        elif x >= 34:
            t = (x - 34) / 11.0
            y_top = int(round(13 - 3.0 * (t ** 1.2)))
            y_near = int(round(21 - 10.0 * (t ** 1.35)))
            y_bot = int(round(27 - 14.0 * (t ** 1.3)))
        else:
            mid = abs(x - 21) / 13.0
            y_top = int(round(13.6 - 0.6 * (mid ** 2)))
            y_near = int(round(21.5 - 0.6 * (mid ** 2)))
            y_bot = int(round(27.6 - 0.6 * (mid ** 2)))
        return y_top, max(y_top + 1, y_near), max(y_near + 1, y_bot)

    # 1. Continuous smooth waterline contact shadow under submerged keel (no dashed dots!)
    for x in range(3, 41):
        _, _, yb = hull_bounds(min(max(x, 4), 40))
        c.set(x, yb + 1, ink)
        if 7 <= x <= 36:
            c.set(x, yb + 2, gl[0])
    # Smooth subtle water ripple lines
    c.hline(10, 14, 29, gl[3])
    c.hline(24, 29, 29, gl[3])
    c.hline(35, 38, 27, gl[4])

    # 2. Open 3/4 hull interior (between y_top and y_near)
    for x in range(4, 45):
        yt, yn, yb = hull_bounds(x)
        c.set(x, yt - 1, dw[1])
        c.set(x, yt, ch[5])
        for y in range(yt + 1, yn):
            if y == yt + 1:
                c.set(x, y, ch[3])
            elif y <= yt + 3:
                c.set(x, y, wd[3])
            else:
                c.set(x, y, wd[2])
        if x in (9, 14, 19, 24, 29, 34, 38):
            for y in range(yt + 1, yn):
                c.set(x, y, dw[1])

    # Two wooden thwart seats spanning across the open hull
    for tx in (11, 12, 31, 32):
        yt, yn, _ = hull_bounds(tx)
        for y in range(yt + 1, yn):
            c.set(tx, y, fw[4] if tx in (11, 31) else fw[3])

    # Forward coiled hemp mooring rope inside bow
    c.ellipse_fill(37.0, 15.5, 2.3, 1.5, sr[2])
    c.pts([(36, 15), (37, 15), (38, 15), (36, 16)], sr[4])

    # Heaped mound of teal-green woven fishing nets + cork floats (x=14..26, y=13..21)
    c.ellipse_fill(19.5, 17.5, 6.2, 3.6, te[0])
    c.ellipse_fill(19.5, 17.2, 5.5, 3.0, te[2])
    for y in range(14, 21):
        for x in range(14, 26):
            if ((x - 19.5) / 5.5) ** 2 + ((y - 17.2) / 3.0) ** 2 <= 1.0:
                if (x + y) % 2 == 0:
                    c.set(x, y, te[3] if y < 18 else te[1])
                elif (x * 3 + y) % 5 == 0:
                    c.set(x, y, fo[4])
    for fx, fy in ((15, 16), (18, 14), (22, 15), (24, 17), (17, 19), (21, 19)):
        c.set(fx, fy, orng[4])
        c.set(fx + 1, fy, ch[3])

    # Wooden oar resting fore-and-aft inside near gunwale
    c.line(8, 19, 25, 20, ch[6])
    c.rect(7, 18, 10, 19, ch[5])

    # 3. Near gunwale & clinker-built exterior hull planks
    for x in range(4, 46):
        yt, yn, yb = hull_bounds(x)
        c.set(x, yn, ch[6] if x < 41 else ch[7])
        for y in range(yn + 1, yb + 1):
            d = y - yn
            if y == yb:
                c.set(x, y, dw[1])
            elif d == 1:
                c.set(x, y, ch[4])
            elif d == 2:
                c.set(x, y, ch[3])
            elif d in (3, 4):
                c.set(x, y, tl[3] if d == 3 else tl[2])
            else:
                c.set(x, y, wd[1])

    # Net corner spilling naturally over the near gunwale
    c.pts([
        (17, 21), (18, 21), (19, 21), (20, 21), (21, 21),
        (18, 22), (19, 22), (20, 22), (21, 22),
        (19, 23), (20, 23)
    ], te[2])
    c.pts([(18, 21), (20, 21), (19, 22)], te[4])
    c.set(20, 23, orng[4])

    # Pointed prow stempost & trailing painter rope on right
    c.pts([(44, 10), (45, 9), (45, 10), (46, 9), (45, 11)], ch[5])
    c.pts([(46, 10), (45, 12)], dw[1])
    c.pts([(46, 11), (46, 12), (45, 13)], sr[4])

    # Angled wooden stern transom & rudder + tiller on left
    c.vline(4, 12, 24, ch[2])
    c.vline(3, 13, 24, dw[1])
    c.rect(1, 17, 2, 25, ch[3])
    c.vline(1, 17, 25, dw[1])
    c.pts([(3, 18), (3, 22)], ku[3])
    c.line(2, 16, 7, 15, ch[5])

    # 4. Short mast, stays, angled gaff yard & furled canvas sail
    # Draw yard & furled sail first, then mast collar wrapping cleanly around it!
    c.line(28, 3, 43, 10, sr[2])
    c.line(27, 3, 11, 13, sr[1])

    c.line(13, 9, 38, 5, dw[1])
    c.line(13, 8, 38, 4, ch[5])

    for x in range(14, 38):
        yk = int(round(9.0 - (x - 13) * (4.0 / 25.0)))
        sag = 1 if (x - 14) % 6 in (1, 2, 3, 4) else 0
        c.set(x, yk + 1, cr[5])
        c.set(x, yk + 2, cr[4])
        if sag:
            c.set(x, yk + 3, cr[2])
        else:
            c.set(x, yk + 3, cr[1])
    for gx in (16, 22, 33):
        yk = int(round(9.0 - (gx - 13) * (4.0 / 25.0)))
        c.vline(gx, yk, yk + 3, ch[2])
        c.set(gx, yk + 1, sr[4])

    # Short sturdy mast (x=27..28, y=1..20) + rope parrel lashing at yard intersection
    c.vline(27, 2, 20, ch[5])
    c.vline(28, 2, 20, ch[2])
    c.vline(29, 8, 20, dw[1])
    c.rect(27, 6, 28, 7, sr[4])      # Rope lashing holding yard to mast
    c.pts([(27, 1), (28, 1)], orng[4])
    # Red wind pennant fluttering at masthead
    c.pts([(29, 1), (30, 1), (31, 2), (32, 2), (33, 1), (30, 2), (31, 3), (33, 3)], red[3])
    c.pts([(29, 2), (30, 1), (32, 2)], red[4])

    c.save("pi-fishing-boat")


# ---------------------------------------------------------------------------
# 6. pi-flagpole (16x32) — Centered stone pedestal + black skull pirate flag
# ---------------------------------------------------------------------------
def make_pi_flagpole() -> None:
    c = Canvas(16, 32)
    st = P["stone"]
    fl = P["flagstone"]
    ku = P["kuro"]
    ch = P["cha"]
    dw = P["darkwood"]
    sr = P["straw"]
    cr = P["cream"]
    yel = P["yellow"]
    orng = P["orange"]
    ink = P["ink"][0]

    # 1. Grounded contact shadow
    c.hline(1, 12, 31, ink)
    c.set(12, 30, ink)

    # 2. Big square stone pedestal block (x=1..10, y=19..30, plinth x=0..11)
    # Pole (x=5..6) is planted dead-center in the square 3/4 stone pedestal!
    c.rect(1, 19, 10, 29, st[0])
    c.rect(0, 28, 11, 30, st[0])

    # 5px deep 3/4 stone top surface (y=19..23)
    c.rect(2, 19, 9, 23, st[4])
    c.hline(2, 9, 19, st[3])
    c.pts([(2, 20), (3, 20), (8, 20)], st[5])
    # Centered iron mast socket collar around pole base (x=4..7, y=20..22)
    c.rect(4, 20, 7, 22, ku[2])
    c.set(4, 20, P["steel"][4])

    # Crisp bright front bevel (y=23) + sculpted stone block front face (y=24..30)
    c.hline(2, 9, 23, st[6])
    c.hline(2, 9, 24, st[2])
    c.rect(2, 25, 9, 28, st[3])
    c.rect(3, 25, 8, 27, fl[2])
    c.vline(3, 25, 27, st[1])
    c.hline(3, 8, 25, st[1])
    c.pts([(8, 28), (9, 28), (9, 29)], P["moss"][2])
    # Stepped base plinth top lip & riser
    c.hline(1, 10, 28, st[5])
    c.hline(1, 10, 29, st[2])

    # 3. Short sturdy flagpole centered in pedestal (x=5..6, y=1..21) + brass finial
    c.vline(5, 3, 21, ch[5])
    c.vline(6, 3, 21, dw[2])
    c.pts([(5, 1), (6, 1), (5, 2), (6, 2)], yel[4])
    c.set(5, 1, yel[5])
    c.set(6, 2, orng[3])
    # Halyard rope cleat & wrap
    c.pts([(5, 16), (6, 17), (4, 17)], sr[4])

    # 4. Billowing black Jolly Roger pirate flag (x=7..15, y=3..14, zero text!)
    for x in range(7, 16):
        wave = 0 if x in (7, 8, 13) else (1 if x in (9, 12, 14, 15) else 2)
        y0 = 3 + (wave // 2)
        y1 = 13 + (wave // 2)
        for y in range(y0, y1 + 1):
            if x == 15 and y in (3, 7, 8, 9, 10, 14):
                continue
            if x == 14 and y in (8, 9):
                continue
            if y == y0 or y == y1:
                c.set(x, y, ku[0])
            elif x == 8:
                c.set(x, y, ku[2])
            elif x in (11, 12):
                c.set(x, y, ku[0])
            else:
                c.set(x, y, ku[1])

    # Rope ties fastening flag hoist to pole
    c.pts([(6, 4), (6, 13)], sr[4])

    # Crisp Skull & Crossbones emblem (x=8..13, y=5..12)
    c.pts([(8, 9), (9, 10), (12, 10), (13, 9)], cr[4])
    c.pts([(8, 12), (9, 11), (10, 11), (11, 11), (12, 11), (13, 12)], cr[4])
    c.pts([(8, 9), (8, 12)], cr[5])
    # Skull cranium & eye sockets
    c.pts([(9, 5), (10, 5), (11, 5)], cr[6])
    c.pts([(9, 6), (10, 6), (11, 6), (12, 6)], cr[5])
    c.pts([(8, 7), (10, 7), (12, 7)], cr[4])
    c.pts([(9, 7), (11, 7)], ku[0])
    c.pts([(9, 8), (10, 8), (11, 8)], cr[5])
    c.pts([(10, 9), (11, 9)], cr[3])

    c.save("pi-flagpole")


# ---------------------------------------------------------------------------
# 7. pi-flowerbed (16x16) — Organic patch of red & yellow tropical flowers
# ---------------------------------------------------------------------------
def make_pi_flowerbed() -> None:
    c = Canvas(16, 16)
    fo = P["foliage"]
    gr = P["green"]
    so = P["soil"]
    red = P["red"]
    orng = P["orange"]
    yel = P["yellow"]
    cr = P["cream"]
    ink = P["ink"][0]

    # Grounded soil/mulch base & soft contact shadow
    c.pts([(3, 14), (4, 14), (6, 15), (7, 15), (8, 15), (10, 14), (11, 14), (13, 13)], ink)
    c.ellipse_fill(7.5, 11.8, 5.8, 2.5, so[1])
    c.pts([(3, 12), (5, 13), (8, 14), (11, 13), (12, 12)], so[2])

    # Asymmetric lush tropical leaves with pointed leaf tips breaking silhouette!
    c.ellipse_fill(7.5, 8.5, 5.8, 4.4, fo[1])
    # Pointed tropical leaf tips radiating unevenly
    c.pts([
        (5, 2), (6, 3), (10, 2), (9, 3),
        (1, 7), (2, 7), (2, 6),
        (14, 6), (13, 6), (14, 10), (13, 10),
        (1, 11), (2, 11), (6, 13), (10, 13)
    ], fo[2])
    c.pts([
        (5, 3), (2, 7), (3, 5), (9, 3), (13, 6),
        (6, 8), (8, 8), (11, 9), (5, 11), (9, 12)
    ], fo[4])
    c.pts([(2, 6), (6, 4), (7, 7), (2, 11), (12, 7)], gr[4])

    # Vibrant crimson-red tropical hibiscus bloom
    def red_bloom(cx: int, cy: int) -> None:
        c.pts([(cx, cy - 1), (cx - 1, cy), (cx + 1, cy), (cx, cy + 1)], red[2])
        c.pts([(cx - 1, cy - 1), (cx, cy - 1), (cx - 1, cy)], red[3])
        c.set(cx - 1, cy - 1, red[4])
        c.set(cx + 1, cy + 1, red[1])
        c.set(cx, cy, yel[5])

    # Sunny golden-yellow tropical bloom
    def yellow_bloom(cx: int, cy: int) -> None:
        c.pts([(cx, cy - 1), (cx - 1, cy), (cx + 1, cy), (cx, cy + 1)], orng[4])
        c.pts([(cx - 1, cy - 1), (cx, cy - 1), (cx - 1, cy)], yel[5])
        c.set(cx + 1, cy + 1, orng[3])
        c.set(cx, cy, cr[6])

    yellow_bloom(8, 4)
    red_bloom(4, 6)
    red_bloom(11, 5)
    yellow_bloom(7, 8)
    yellow_bloom(4, 10)
    red_bloom(10, 10)
    # Buds
    c.set(13, 8, yel[5])
    c.set(2, 9, red[3])

    c.save("pi-flowerbed")


# ---------------------------------------------------------------------------
# 8. pi-galley-shelf (16x32) — Tall kitchen shelf: pots, bowls, iron pan, jug
# ---------------------------------------------------------------------------
def make_pi_galley_shelf() -> None:
    c = Canvas(16, 32)
    ch = P["cha"]
    fw = P["floorwood"]
    dw = P["darkwood"]
    br = P["brick"]
    rt = P["rooftile"]
    te = P["teal"]
    cr = P["cream"]
    ku = P["kuro"]
    sl = P["steel"]
    sr = P["straw"]
    ink = P["ink"][0]

    c.hline(2, 14, 31, ink)

    # Outer wooden shelf frame (x=1..14, y=4..30)
    c.rect(1, 4, 14, 30, dw[1])

    # 6px deep 3/4 top shelf plane (y=4..9)
    c.rect(2, 4, 13, 8, ch[5])
    c.hline(2, 13, 4, ch[4])
    c.hline(2, 13, 6, fw[3])
    c.pts([(4, 5), (11, 5), (10, 7)], ch[6])
    c.hline(2, 13, 9, ch[7])
    c.hline(2, 13, 10, ch[3])

    # Glazed sea-teal water jug & spice bowl perched ON TOP (y=0..7)
    c.hline(3, 12, 7, dw[1])
    c.set(5, 0, ch[6])
    c.rect(4, 1, 6, 2, te[3])
    c.set(4, 1, te[5])
    c.rect(3, 3, 7, 6, te[2])
    c.vline(3, 3, 5, te[4])
    c.set(4, 3, te[5])
    c.vline(7, 4, 6, te[0])
    c.pts([(8, 2), (8, 3), (8, 4), (7, 5)], te[3])
    c.rect(10, 5, 12, 6, rt[3])
    c.hline(10, 12, 4, cr[5])

    for y in range(10, 30):
        c.set(2, y, ch[4])
        c.set(13, y, ch[3])

    c.rect(3, 11, 12, 28, dw[0])
    c.vline(7, 11, 28, dw[1])

    for sy in (16, 22, 28):
        c.hline(2, 13, sy, ch[6])
        c.hline(2, 13, sy + 1, ch[3])

    c.pts([(2, 30), (3, 30), (12, 30), (13, 30)], ch[2])
    c.hline(4, 11, 30, ink)

    # Bay 1 (y=11..15): Plump clay pot + stacked bowls
    c.hline(4, 5, 12, br[5])
    c.rect(3, 13, 6, 15, br[3])
    c.vline(3, 13, 14, br[5])
    c.vline(6, 13, 15, br[1])
    c.hline(8, 12, 12, cr[6])
    c.hline(8, 12, 13, P["blue"][3])
    c.hline(9, 11, 14, cr[4])
    c.hline(8, 12, 15, cr[3])

    # Bay 2 (y=18..21): Crisp cast-iron pan/skillet with handle + copper pot
    c.rect(3, 19, 7, 21, ku[2])
    c.hline(4, 6, 19, sl[4])         # Gleaming iron pan rim
    c.hline(4, 6, 20, ku[0])         # Pan hollow
    c.pts([(8, 19), (9, 18)], sl[5]) # Crisp iron skillet handle!
    c.set(11, 18, ch[5])
    c.rect(10, 19, 12, 21, rt[4])
    c.set(10, 19, rt[6])

    # Bay 3 (y=24..27): Stoneware crock + terracotta stew pot
    c.hline(4, 6, 24, P["red"][3])
    c.set(4, 24, P["red"][4])
    c.rect(3, 25, 7, 27, sr[3])
    c.vline(3, 25, 27, sr[5])
    c.vline(7, 25, 27, sr[1])
    c.hline(9, 12, 24, P["aka"][5])
    c.rect(9, 25, 12, 27, P["aka"][3])
    c.vline(12, 25, 27, P["aka"][1])

    c.save("pi-galley-shelf")


# ---------------------------------------------------------------------------
# 9. pi-galley-stove (32x32) — Cast iron galley range, stew pot, kettle, pipe
# ---------------------------------------------------------------------------
def make_pi_galley_stove() -> None:
    c = Canvas(32, 32)
    ku = P["kuro"]
    sl = P["steel"]
    rt = P["rooftile"]
    orng = P["orange"]
    yel = P["yellow"]
    red = P["red"]
    st = P["stone"]
    ink = P["ink"][0]

    # 1. Fireproof stone hearth pad & grounded shadow
    c.hline(3, 29, 31, ink)
    c.rect(2, 28, 29, 30, st[0])
    c.hline(3, 28, 28, st[3])
    c.hline(3, 28, 29, st[2])

    # 2. Clean rear cast-iron stovepipe at back-right (x=22..27, y=0..10)
    c.rect(22, 1, 27, 10, ku[0])
    c.vline(23, 2, 9, ku[4])         # Sunlit left cylinder wall
    c.vline(24, 2, 9, ku[3])
    c.vline(25, 2, 9, ku[2])
    c.vline(26, 2, 9, ku[1])
    c.hline(22, 27, 5, sl[3])        # Riveted pipe collar
    c.set(23, 5, sl[5])
    # Crisp 3px elliptical open flue top (y=0..2)
    c.hline(23, 26, 0, sl[3])
    c.pts([(22, 1), (27, 1)], sl[2])
    c.hline(23, 26, 1, ku[0])
    c.hline(23, 26, 2, sl[4])

    # 3. Main cast-iron range body (x=3..28, y=8..28)
    c.rect(3, 8, 28, 27, ku[0])

    # 8px deep 3/4 cast-iron cooktop surface (y=8..15)
    c.rect(4, 8, 27, 14, ku[2])
    c.hline(4, 21, 8, ku[3])
    c.hline(3, 28, 15, sl[4])        # Specular front iron lip
    c.set(4, 15, sl[5])
    c.hline(3, 28, 16, ku[0])

    # Brass sea-rail rear posts & bar
    c.pts([(3, 7), (3, 8), (28, 7), (28, 8)], yel[3])
    c.hline(4, 21, 7, yel[4])
    c.pts([(3, 13), (3, 14), (14, 13), (14, 14), (28, 13), (28, 14)], yel[3])

    # --- Left burner: Rounded cast-iron stew pot with simmering golden stew (x=5..13, y=4..13) ---
    c.ellipse_fill(9.0, 12.8, 4.4, 1.3, ku[0])
    c.rect(5, 6, 13, 11, ku[1])
    c.hline(6, 12, 12, ku[1])        # Rounded lower pot curve!
    c.vline(6, 7, 11, ku[4])
    c.vline(7, 7, 12, ku[3])
    c.vline(12, 7, 11, ku[0])
    c.pts([(4, 8), (14, 8)], sl[3])  # Side iron handles
    # 4px elliptical open pot rim (y=4..7)
    c.ellipse_fill(9.0, 5.5, 4.2, 1.8, ku[0])
    c.ellipse_fill(9.0, 5.5, 3.6, 1.4, sl[3])
    c.ellipse_fill(9.0, 5.5, 2.9, 1.0, orng[4])
    c.pts([(8, 5), (10, 5)], yel[5])
    c.set(9, 6, P["green"][4])
    c.hline(7, 11, 7, sl[5])

    # --- Right-front burner: Burnished copper kettle (x=15..22, y=5..13) ---
    # Shifted 1px left so steam rises cleanly in open air between pot & stovepipe!
    c.pts([(16, 7), (17, 5), (18, 5), (19, 5), (20, 7)], ku[4])
    c.set(18, 5, sl[5])
    c.ellipse_fill(18.0, 10.5, 3.2, 2.7, rt[2])
    c.ellipse_fill(17.8, 10.3, 2.5, 2.1, rt[4])
    c.pts([(16, 9), (17, 9), (16, 10)], orng[5])
    c.set(18, 8, yel[5])
    # Gooseneck copper spout pointing up-right at x=21 + delicate steam curl right above spout!
    c.pts([(20, 10), (21, 9), (21, 8)], rt[5])
    c.pts([(21, 6), (20, 4)], P["white"][5])

    # Front brass sea-rail bar
    c.hline(4, 27, 13, yel[4])
    c.pts([(5, 13), (6, 13), (15, 13)], yel[5])

    # 4. Front cast-iron facade: glowing firebox (left) & baking oven (right)
    c.rect(4, 17, 27, 26, ku[1])
    c.vline(4, 17, 26, ku[3])
    c.vline(15, 17, 26, ku[2])

    # Left: Slatted firebox door glowing with roaring coals
    c.rect(5, 18, 14, 24, ku[0])
    c.rect(6, 19, 13, 23, red[2])
    for gx in (7, 9, 11, 13):
        c.vline(gx, 19, 23, orng[4] if gx != 9 else yel[5])
    c.pts([(7, 21), (9, 22), (11, 20)], yel[5])
    for bx in (8, 10, 12):
        c.vline(bx, 19, 23, ku[1])
    c.set(14, 21, sl[5])
    c.hline(5, 14, 25, orng[3])
    c.hline(5, 14, 26, ku[2])

    # Right: Paneled cast-iron oven door with brass bar handle
    c.rect(16, 18, 26, 25, ku[0])
    c.rect(17, 19, 25, 24, ku[2])
    c.hline(17, 25, 19, ku[3])
    c.hline(19, 23, 20, yel[4])
    c.set(20, 20, yel[5])
    c.pts([(17, 19), (25, 19), (17, 24), (25, 24)], sl[4])

    # 5. Curved cast-iron claw feet
    c.rect(3, 27, 6, 29, ku[1])
    c.pts([(3, 28), (4, 27), (4, 28)], ku[4])
    c.rect(25, 27, 28, 29, ku[1])
    c.pts([(26, 27), (26, 28)], ku[3])
    c.hline(7, 24, 28, ink)

    c.save("pi-galley-stove")


# ---------------------------------------------------------------------------
# 10. pi-galley-table (32x16) — Galley work table: bread, knife, fish, soup
# ---------------------------------------------------------------------------
def make_pi_galley_table() -> None:
    c = Canvas(32, 16)
    ch = P["cha"]
    fw = P["floorwood"]
    wd = P["wood"]
    dw = P["darkwood"]
    ku = P["kuro"]
    sl = P["steel"]
    rt = P["rooftile"]
    orng = P["orange"]
    yel = P["yellow"]
    tl = P["tile"]
    gl = P["glass"]
    br = P["brick"]
    cr = P["cream"]
    ink = P["ink"][0]

    # 1. Grounded contact shadows under legs
    c.hline(2, 9, 15, ink)
    c.hline(22, 29, 15, ink)
    c.hline(5, 26, 14, ink)

    # 2. Rear legs (inset & darker) + H-stretcher crossbar
    c.rect(6, 10, 7, 13, wd[1])
    c.rect(24, 10, 25, 13, wd[1])
    c.hline(5, 26, 12, wd[2])
    c.hline(5, 26, 13, dw[1])

    # 3. Front apron & sturdy front corner legs (y=9..14)
    c.rect(2, 9, 29, 10, dw[1])
    c.hline(3, 28, 9, ch[3])
    c.hline(3, 28, 10, ch[2])
    c.vline(12, 9, 10, dw[1])
    c.vline(19, 9, 10, dw[1])
    c.set(15, 9, yel[4])
    c.set(16, 9, yel[3])
    c.pts([(3, 9), (4, 9), (27, 9), (28, 9)], ku[3])

    c.rect(3, 10, 5, 14, dw[1])
    c.vline(4, 10, 13, ch[5])
    c.rect(26, 10, 28, 14, dw[1])
    c.vline(27, 10, 13, ch[4])

    # 4. 7px deep 3/4 planked butcher-block tabletop (x=1..30, y=2..8)
    c.rect(1, 2, 30, 8, dw[1])
    c.rect(2, 2, 29, 7, ch[5])
    c.hline(2, 29, 2, ch[4])
    c.hline(2, 29, 4, fw[3])
    c.hline(2, 29, 6, fw[3])
    c.pts([(3, 3), (13, 3), (22, 5)], ch[6])
    c.hline(2, 29, 8, ch[7])

    # 5. Four distinct galley prep items arranged cleanly across tabletop:
    # (A) Crusty golden loaf of bread on cutting board (x=3..9, y=1..6)
    c.hline(3, 9, 6, wd[2])
    c.rect(4, 2, 8, 5, rt[4])
    c.hline(5, 7, 1, rt[5])
    c.pts([(4, 2), (5, 2), (4, 3)], orng[5])
    c.pts([(5, 2), (7, 2)], yel[5])
    c.vline(8, 3, 5, rt[2])

    # (B) Gleaming galley butcher cleaver/knife next to bread (x=11..12, y=2..7)
    c.pts([(11, 6), (11, 7)], dw[1])
    c.set(11, 6, ch[3])
    c.rect(11, 2, 12, 5, sl[5])
    c.set(11, 2, P["white"][6])
    c.vline(12, 3, 5, sl[2])

    # (C) Whole silvery-blue ocean fish with high-contrast dorsal contour (x=14..22, y=3..6)
    c.hline(15, 20, 6, dw[1])
    c.pts([(15, 3), (16, 3), (17, 3), (18, 3), (19, 3)], tl[1])  # Crisp dark blue dorsal back
    c.pts([(14, 4), (15, 4), (16, 4), (17, 4), (18, 4), (19, 4), (20, 4)], gl[5])
    c.pts([(15, 5), (16, 5), (17, 5), (18, 5), (19, 5)], tl[3])
    c.set(15, 4, dw[0])              # Fish eye
    c.pts([(21, 4), (22, 3), (22, 5)], tl[2])
    c.set(22, 3, gl[5])

    # (D) Round soup bowl filled with hot golden fish stew (x=24..29, y=1..6)
    c.hline(24, 29, 6, dw[1])
    c.rect(24, 3, 29, 5, br[3])
    c.vline(24, 3, 5, br[5])
    c.vline(29, 3, 5, br[1])
    c.hline(25, 28, 1, cr[5])
    c.pts([(24, 2), (29, 2)], cr[4])
    c.hline(25, 28, 3, cr[6])
    c.hline(25, 28, 2, orng[4])
    c.set(26, 2, yel[5])
    c.set(27, 2, P["green"][4])

    c.save("pi-galley-table")


def main() -> None:
    make_pi_fern()
    make_pi_fire_pit()
    make_pi_fireplace()
    make_pi_fish_rack()
    make_pi_fishing_boat()
    make_pi_flagpole()
    make_pi_flowerbed()
    make_pi_galley_shelf()
    make_pi_galley_stove()
    make_pi_galley_table()
    print(f"Generated 10 sprites into {OUT_DIR}")


if __name__ == "__main__":
    main()
