#!/usr/bin/env python3
"""Gold-standard bespoke pixel-art generator for prehistoric-b05 (10 items).

Every sprite is individually hand-crafted in 3/4 top-down orthographic perspective
using locked colors from harness/object-gen-v2/palettes/prehistoric.json only.
Zero generic box templates, zero pure black (#000000), binary alpha (0 or 255).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image


ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/prehistoric.json"
OUT_DIR = Path(__file__).resolve().parent / "prehistoric-b05_out"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            hs = h.lstrip("#")
            r, g, b = int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0)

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

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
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

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.set(x, y, c)

    def poly_fill(self, pts: list[tuple[float, float]], c: tuple[int, int, int, int]) -> None:
        ys = [p[1] for p in pts]
        y0 = max(0, int(math.floor(min(ys))))
        y1 = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y0, y1 + 1):
            yc = y + 0.01
            xs: list[float] = []
            for i in range(n):
                x_a, y_a = pts[i]
                x_b, y_b = pts[(i + 1) % n]
                if (y_a <= yc < y_b) or (y_b <= yc < y_a):
                    t = (yc - y_a) / (y_b - y_a)
                    xs.append(x_a + t * (x_b - x_a))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[k]))
                xb = int(math.floor(xs[k + 1]))
                for x in range(xa, xb + 1):
                    self.set(x, y, c)

    def save(self, path: Path) -> None:
        self.img.save(path, format="PNG")


# ---------------------------------------------------------------------------
# 1. ph-rug-fur (32x32) - 털 깔개(짐승 가죽 모양)
# Splayed prehistoric sabertooth predator fur pelt rug with beast head, ivory
# fangs, four clawed paws, tail, organic shaggy fur tufts, and plush 3/4 rim.
# ---------------------------------------------------------------------------
def draw_rug_fur(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    cv = Canvas(32, 32)
    cha = P["cha"]
    wd = P["wood"]
    dw = P["darkwood"]
    crm = P["cream"]
    st = P["straw"]
    kur = P["kuro"]

    mask = set()
    torso_spans = {
        7: (11, 20),
        8: (9, 22),
        9: (7, 24),
        10: (6, 25),
        11: (7, 24),
        12: (8, 23),
        13: (9, 22),
        14: (9, 22),
        15: (10, 21),
        16: (10, 21),
        17: (9, 22),
        18: (9, 22),
        19: (8, 23),
        20: (7, 24),
        21: (7, 24),
        22: (8, 23),
        23: (9, 22),
        24: (10, 21),
        25: (12, 19),
    }
    for y, (x0, x1) in torso_spans.items():
        for x in range(x0, x1 + 1):
            mask.add((x, y))

    head_spans = {
        2: (13, 18),
        3: (11, 20),
        4: (10, 21),
        5: (11, 20),
        6: (11, 20),
        7: (12, 19),
    }
    for y, (x0, x1) in head_spans.items():
        for x in range(x0, x1 + 1):
            mask.add((x, y))
    for pos in [(10, 2), (11, 2), (10, 3), (20, 2), (21, 2), (21, 3)]:
        mask.add(pos)

    fl_pts = [(8, 8), (6, 7), (4, 7), (2, 8), (2, 11), (4, 12), (7, 12), (9, 11)]
    fr_pts = [(23, 8), (25, 7), (27, 7), (29, 8), (29, 11), (27, 12), (24, 12), (22, 11)]
    hl_pts = [(9, 20), (6, 21), (3, 23), (2, 25), (3, 27), (6, 27), (8, 25), (10, 23)]
    hr_pts = [(22, 20), (25, 21), (28, 23), (29, 25), (28, 27), (25, 27), (23, 25), (21, 23)]

    tmp = Canvas(32, 32)
    for poly in (fl_pts, fr_pts, hl_pts, hr_pts):
        tmp.poly_fill(poly, cha[4])
    for ty, tx0, tx1 in [(25, 14, 17), (26, 14, 17), (27, 15, 18), (28, 15, 18), (29, 16, 17)]:
        for tx in range(tx0, tx1 + 1):
            mask.add((tx, ty))
    for y in range(32):
        for x in range(32):
            if tmp.get(x, y)[3] > 0:
                mask.add((x, y))

    # Grounded contact shadow shifted +1px south and +1px east
    for (x, y) in mask:
        if (x, y + 1) not in mask:
            cv.set(x, y + 1, dw[0])
        if (x + 1, y + 1) not in mask:
            cv.set(x + 1, y + 1, kur[0])

    # Plush golden-ochre & warm brown fur coat with natural shaggy clusters
    for (x, y) in sorted(mask):
        n_up = (x, y - 1) in mask
        n_dn = (x, y + 1) in mask
        n_lt = (x - 1, y) in mask
        n_rt = (x + 1, y) in mask
        is_edge = not (n_up and n_dn and n_lt and n_rt)

        if not n_dn:
            cv.set(x, y, cha[2] if x < 18 else cha[1])
        elif is_edge:
            if not n_up or not n_lt:
                cv.set(x, y, crm[4] if (x + y) % 2 == 0 else cha[6])
            else:
                cv.set(x, y, cha[3] if (x + y) % 2 == 0 else wd[3])
        else:
            # Soft directional plush fur shading (brighter upper-left, deeper right-south)
            shade = (x * 0.45) + (y * 0.35)
            if shade < 12.5:
                c = cha[6] if (x * 3 + y) % 4 != 0 else cha[5]
            elif shade < 16.5:
                c = cha[5] if (x + y * 2) % 5 != 0 else cha[4]
            else:
                c = cha[4] if (x * 2 + y) % 4 != 0 else cha[3]
            cv.set(x, y, c)

    # Organic tapered 1-2px dorsal spine fur line & curved sabertooth stripes
    for y in range(9, 25):
        sx = 15 if (y // 2) % 2 == 0 else 16
        cv.set(sx, y, cha[2] if y % 3 != 0 else wd[2])
        cv.set(sx + (1 if sx == 15 else -1), y, cha[3])

    # Curved organic predator tabby bands & fur tufts radiating across shoulders/haunches
    stripes = [
        [(13, 10), (12, 10), (11, 11), (10, 11)],
        [(18, 10), (19, 10), (20, 11), (21, 11)],
        [(14, 13), (12, 13), (11, 14)],
        [(17, 13), (19, 13), (20, 14)],
        [(13, 16), (11, 16), (10, 17)],
        [(18, 16), (20, 16), (21, 17)],
        [(13, 20), (11, 20), (9, 21), (8, 22)],
        [(18, 20), (20, 20), (22, 21), (23, 22)],
        [(14, 23), (12, 23)],
        [(17, 23), (19, 23)],
    ]
    for band in stripes:
        for i, (bx, by) in enumerate(band):
            if (bx, by) in mask:
                cv.set(bx, by, wd[2] if i == 0 else cha[2])

    # Soft cream/golden fur tuft highlights on shoulders, flank swells & paws
    for hx, hy in [
        (5, 9), (6, 9), (9, 9), (10, 10), (13, 11), (14, 12),
        (12, 15), (14, 18), (9, 20), (6, 23), (5, 24), (16, 14),
    ]:
        if (hx, hy) in mask:
            cv.set(hx, hy, cha[7])

    # Ivory bone claws on all four splayed paws
    claws = [
        (1, 8), (1, 10), (2, 12),
        (30, 8), (30, 10), (29, 12),
        (1, 25), (2, 27), (4, 28),
        (30, 25), (29, 27), (27, 28),
    ]
    for cx, cy in claws:
        cv.set(cx, cy, crm[5])
        if cv.get(cx, cy + 1)[3] == 0:
            cv.set(cx, cy + 1, kur[0])

    # 3/4 sabertooth head at north facing south-viewer (y=2..9)
    cv.set(10, 2, cha[6]); cv.set(11, 3, wd[1])
    cv.set(21, 2, cha[5]); cv.set(20, 3, wd[1])
    cv.hline(13, 18, 3, cha[6])
    cv.hline(14, 17, 2, cha[7])
    cv.set(15, 3, cha[3]); cv.set(16, 3, wd[2])
    # Pelt eye slits & brow tufts
    cv.set(12, 4, cha[7]); cv.set(19, 4, cha[6])
    cv.set(12, 5, dw[0]); cv.set(13, 5, dw[1])
    cv.set(18, 5, dw[1]); cv.set(19, 5, dw[0])
    # Snout bridge & dark nose leather
    cv.hline(14, 17, 5, cha[6])
    cv.hline(14, 17, 6, cha[5])
    cv.set(15, 6, dw[1]); cv.set(16, 6, dw[0])
    cv.hline(13, 18, 7, wd[2])
    # Curved ivory sabertooth fangs jutting down over neck fur
    cv.set(12, 7, crm[6]); cv.set(12, 8, crm[5]); cv.set(12, 9, st[3])
    cv.set(19, 7, crm[5]); cv.set(19, 8, crm[4]); cv.set(19, 9, st[2])

    return cv


# ---------------------------------------------------------------------------
# 2. ph-shaman-altar (32x16) - 무당 제단(머리뼈·물감 그릇·깃털)
# Rough-hewn stone slab altar draped with red-ochre painted hide runner,
# clearly separated horned ritual skull, clay pigment bowl, and tribal feathers.
# ---------------------------------------------------------------------------
def draw_shaman_altar(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    cv = Canvas(32, 16)
    stn = P["stone"]
    pav = P["pavement"]
    crm = P["cream"]
    st = P["straw"]
    red = P["red"]
    aka = P["aka"]
    org = P["orange"]
    tl = P["teal"]
    rt = P["rooftile"]
    ced = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    kur = P["kuro"]
    mos = P["moss"]

    # Grounded contact shadow (y=14..15)
    cv.hline(3, 29, 15, kur[0])
    cv.hline(2, 30, 14, kur[0])

    # Left and right rough stone support piers (y=10..14)
    for y in range(10, 15):
        for x in range(3, 10):
            c = stn[3] if x < 6 else (stn[2] if x < 8 else stn[1])
            if y == 14:
                c = pav[0]
            cv.set(x, y, c)
    cv.set(4, 12, mos[3]); cv.set(5, 13, mos[2])

    for y in range(10, 15):
        for x in range(22, 29):
            c = stn[2] if x < 25 else (stn[1] if x < 27 else pav[0])
            if y == 14:
                c = kur[1]
            cv.set(x, y, c)
    cv.set(26, 13, mos[2])

    # Dark recess under the altar center
    for y in range(10, 14):
        cv.hline(9, 21, y, kur[1] if y < 13 else kur[0])

    # Megalithic stone altar top slab (3/4 plane y=4..8 + front thickness y=9..10)
    slab_rows = {
        4: (4, 27),
        5: (2, 29),
        6: (1, 30),
        7: (1, 30),
        8: (2, 29),
    }
    for y, (x0, x1) in slab_rows.items():
        for x in range(x0, x1 + 1):
            if y == 4 or x <= x0 + 1:
                c = stn[5]
            elif y == 8:
                c = stn[4] if x < 18 else stn[3]
            else:
                c = stn[4] if (x + y) % 5 != 0 else stn[3]
            cv.set(x, y, c)
    cv.hline(2, 29, 9, stn[2])
    cv.hline(2, 14, 9, stn[3])
    cv.hline(3, 28, 10, stn[1])
    cv.set(1, 7, stn[5]); cv.set(1, 8, stn[2])
    cv.set(30, 7, stn[2]); cv.set(30, 8, pav[0])

    # Ritual red-ochre hide runner under the skull (x=8..18, leaving grey stone gap x=19..20 before bowl!)
    for y in range(4, 9):
        cv.hline(8, 18, y, aka[3] if y < 7 else red[2])
    for y in range(9, 14):
        for x in range(9, 18):
            cv.set(x, y, red[2] if x < 15 else red[1])
    # Ivory chevron & sun dot motif on hanging front banner
    cv.set(11, 10, crm[4]); cv.set(12, 11, crm[5]); cv.set(13, 12, crm[5])
    cv.set(14, 11, crm[4]); cv.set(15, 10, crm[3])
    cv.set(13, 10, rt[5])
    for fx in range(9, 18, 2):
        cv.set(fx, 13, st[3])
        if fx + 1 <= 17:
            cv.set(fx + 1, 13, dw[1])

    # Left shaman feather bundle & bone beads (x=3..7, y=1..7)
    cv.line(4, 2, 6, 6, tl[4])
    cv.set(3, 1, tl[5]); cv.set(4, 1, tl[5])
    cv.set(3, 2, tl[3]); cv.set(5, 3, tl[2])
    cv.set(6, 2, rt[5]); cv.set(6, 3, rt[4]); cv.set(7, 4, rt[3])

    # Horned ritual skull centerpiece on the hide runner (x=8..18, y=1..8)
    cv.hline(9, 17, 8, dw[0])
    # Curved horns
    cv.set(6, 1, st[5]); cv.set(5, 2, crm[5]); cv.set(6, 3, st[3]); cv.set(7, 3, st[3]); cv.set(8, 3, st[2])
    cv.set(20, 1, st[4]); cv.set(21, 2, crm[4]); cv.set(20, 3, st[2]); cv.set(19, 3, st[2]); cv.set(18, 3, st[1])
    # Cranium
    cv.hline(11, 15, 1, crm[6])
    cv.hline(10, 16, 2, crm[5])
    cv.hline(9, 17, 3, crm[5])
    cv.hline(9, 17, 4, crm[4])
    cv.hline(10, 16, 5, crm[4])
    cv.hline(11, 15, 6, crm[3])
    cv.hline(11, 15, 7, st[3])
    cv.vline(16, 2, 5, crm[3])
    cv.vline(17, 3, 4, st[2])
    # Red warpaint mark on skull brow
    cv.set(13, 2, red[4]); cv.set(13, 3, red[3]); cv.set(12, 2, red[3]); cv.set(14, 2, red[3])
    # Hollow sockets & teeth
    cv.set(10, 4, dw[0]); cv.set(11, 4, dw[0]); cv.set(11, 5, dw[1])
    cv.set(15, 4, dw[0]); cv.set(16, 4, dw[0]); cv.set(15, 5, dw[1])
    cv.set(13, 5, dw[0]); cv.set(13, 6, dw[1])
    cv.set(11, 7, crm[5]); cv.set(12, 7, dw[1]); cv.set(13, 7, crm[5]); cv.set(14, 7, dw[1]); cv.set(15, 7, crm[4])

    # Right side: Distinct earthenware pigment bowl on bare stone slab (x=20..26, y=3..8)
    cv.hline(21, 25, 8, dw[0])
    # Pale clay 3/4 rim & dark terracotta exterior so it pops crisply off the grey stone!
    cv.hline(21, 25, 3, ced[5])
    cv.set(20, 4, ced[5]); cv.set(26, 4, ced[3])
    cv.set(20, 5, wd[4]); cv.set(26, 5, wd[1])
    cv.hline(20, 26, 6, wd[3])
    cv.set(26, 6, dw[1])
    cv.hline(21, 25, 7, wd[2])
    # White clay dot motifs on bowl belly
    cv.set(21, 6, crm[4]); cv.set(23, 6, crm[4]); cv.set(25, 6, st[3])
    # Glowing vermilion-ochre ritual paint inside the 3/4 bowl ellipse (x=21..25, y=4..5)
    cv.hline(21, 25, 4, red[4])
    cv.hline(21, 25, 5, red[3])
    cv.set(22, 4, org[5])  # bright wet pigment sheen
    cv.set(23, 4, red[5])
    cv.hline(21, 25, 5, ced[4])  # front lip of clay rim enclosing the paint!
    cv.set(22, 5, red[4]); cv.set(23, 5, red[4]); cv.set(24, 5, red[3])

    # Tribal feather plumes & bone paint-stick tucked beside the bowl (x=26..29, y=1..7)
    cv.set(28, 1, tl[5]); cv.set(29, 1, tl[4])
    cv.set(27, 2, tl[5]); cv.set(28, 2, tl[4])
    cv.set(27, 3, tl[4]); cv.set(28, 3, tl[2])
    cv.set(28, 4, rt[5]); cv.set(29, 3, rt[6]); cv.set(29, 4, rt[4])
    cv.set(27, 6, crm[5]); cv.set(28, 7, red[4])

    return cv


# ---------------------------------------------------------------------------
# 3. ph-skull-pole (16x32) - 머리뼈 장대(기둥 앞에 묶은 머리뼈)
# Rugged debarked cedar totem pole wedged in asymmetric boulders, large horned
# beast skull lashed forward off the timber shaft, dangling feathers & bones.
# ---------------------------------------------------------------------------
def draw_skull_pole(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    cv = Canvas(16, 32)
    wd = P["wood"]
    ced = P["cedar"]
    dw = P["darkwood"]
    crm = P["cream"]
    st = P["straw"]
    red = P["red"]
    tl = P["teal"]
    rt = P["rooftile"]
    stn = P["stone"]
    kur = P["kuro"]
    mos = P["moss"]

    # Grounded shadow at base (y=29..30)
    cv.hline(3, 13, 30, kur[0])
    cv.hline(2, 14, 29, kur[0])

    # Asymmetric wedged base boulders (left taller x=2..6 y=25..29, right lower x=9..14 y=27..29)
    cv.poly_fill([(2, 28), (3, 25), (6, 26), (6, 29), (3, 29)], stn[3])
    cv.set(3, 25, stn[5]); cv.set(4, 25, stn[4]); cv.set(4, 26, stn[4]); cv.set(5, 29, stn[1])
    cv.set(3, 28, mos[3]); cv.set(4, 29, mos[2])

    cv.poly_fill([(9, 27), (12, 26), (14, 28), (13, 29), (9, 29)], stn[2])
    cv.set(11, 26, stn[4]); cv.set(12, 26, stn[3]); cv.set(13, 28, stn[0]); cv.set(12, 29, stn[0])

    # Vertical wooden timber pole (x=5..10, y=2..29)
    for y in range(4, 29):
        cv.set(5, y, wd[1])
        cv.set(6, y, ced[4] if y % 5 != 0 else ced[3])
        cv.set(7, y, ced[3])
        cv.set(8, y, wd[3] if y % 4 != 0 else wd[2])
        cv.set(9, y, wd[2])
        cv.set(10, y, dw[1])

    # 3/4 elliptical cut log top cap (y=1..4, x=5..10)
    cv.hline(6, 9, 1, dw[2])
    cv.hline(5, 10, 2, ced[5])
    cv.hline(5, 10, 3, ced[4])
    cv.set(6, 2, ced[6]); cv.set(7, 2, ced[6])
    cv.set(7, 3, wd[3]); cv.set(8, 3, wd[3])
    cv.hline(6, 9, 4, wd[2])
    # Dark wood neck & shadow line at y=5..7 so the bleached skull pops forward off the post!
    cv.hline(6, 9, 7, dw[0])

    # Dangling feathers & bone charms hanging below skull (y=18..24)
    cv.set(4, 18, st[3])
    cv.set(3, 19, tl[5]); cv.set(4, 19, tl[4])
    cv.set(3, 20, tl[4]); cv.set(4, 20, tl[3])
    cv.set(2, 21, tl[5]); cv.set(3, 21, tl[3]); cv.set(4, 21, tl[1])
    cv.set(2, 22, tl[4]); cv.set(3, 22, tl[2])
    cv.set(3, 23, tl[1])

    cv.set(11, 18, crm[5])
    cv.set(11, 19, rt[5]); cv.set(12, 19, rt[4])
    cv.set(11, 20, red[4]); cv.set(12, 20, red[3])
    cv.set(12, 21, red[4]); cv.set(13, 21, red[2])
    cv.set(12, 22, red[3]); cv.set(13, 22, red[1])
    cv.set(12, 23, red[1])

    cv.set(7, 19, st[3])
    cv.set(7, 20, crm[5])
    cv.set(7, 21, crm[4]); cv.set(8, 21, st[2])

    # Sweeping curved horns left (x=1..4, y=5..10) & right (x=11..14, y=5..10)
    cv.set(2, 5, crm[6])
    cv.set(1, 6, crm[5]); cv.set(2, 6, st[4])
    cv.set(1, 7, st[4]); cv.set(2, 7, st[3])
    cv.set(1, 8, st[4]); cv.set(2, 8, st[3]); cv.set(3, 8, st[2])
    cv.set(2, 9, st[3]); cv.set(3, 9, st[3]); cv.set(4, 9, st[2])
    cv.set(3, 10, dw[1]); cv.set(4, 10, dw[1])

    cv.set(13, 5, crm[5])
    cv.set(13, 6, st[4]); cv.set(14, 6, crm[4])
    cv.set(13, 7, st[3]); cv.set(14, 7, st[3])
    cv.set(12, 8, st[2]); cv.set(13, 8, st[2]); cv.set(14, 8, st[3])
    cv.set(11, 9, st[2]); cv.set(12, 9, st[2]); cv.set(13, 9, st[1])
    cv.set(11, 10, dw[0]); cv.set(12, 10, dw[0])

    # Skull cranium & elongated snout (x=4..11, y=8..18)
    skull_rows = {
        8: (5, 10),
        9: (4, 11),
        10: (4, 11),
        11: (4, 11),
        12: (4, 11),
        13: (4, 11),
        14: (5, 10),
        15: (5, 10),
        16: (5, 10),
        17: (6, 9),
    }
    for y, (x0, x1) in skull_rows.items():
        for x in range(x0, x1 + 1):
            if x == x0 and y <= 13:
                c = crm[6]
            elif x <= 7 and y <= 12:
                c = crm[5]
            elif x >= x1:
                c = st[2]
            elif y >= 15:
                c = crm[3] if x < 8 else st[3]
            else:
                c = crm[4]
            cv.set(x, y, c)

    # Diagonal rawhide X-lashing binding skull across forehead
    cv.line(5, 9, 10, 11, wd[3])
    cv.line(10, 9, 5, 11, st[3])
    cv.set(7, 10, st[4]); cv.set(8, 10, st[3])

    # Red-ochre warpaint marks
    cv.set(7, 8, red[4]); cv.set(8, 8, red[3])
    cv.set(5, 14, red[4]); cv.set(10, 14, red[3])

    # Deep dark eye sockets (y=12..13)
    cv.set(4, 12, dw[1]); cv.set(5, 12, dw[0]); cv.set(6, 12, dw[0]); cv.set(5, 13, dw[0])
    cv.set(9, 12, dw[0]); cv.set(10, 12, dw[0]); cv.set(11, 12, dw[0]); cv.set(10, 13, dw[0])

    # Nasal cavity & jagged teeth at bottom of snout
    cv.set(7, 15, dw[0]); cv.set(8, 15, dw[0])
    cv.set(7, 16, dw[1]); cv.set(8, 16, dw[0])
    cv.set(5, 17, crm[5]); cv.set(5, 18, crm[4])
    cv.set(6, 17, dw[1]); cv.set(7, 17, crm[5]); cv.set(8, 17, crm[4]); cv.set(9, 17, dw[1])
    cv.set(10, 17, crm[4]); cv.set(10, 18, st[3])
    cv.hline(6, 9, 18, dw[0])

    return cv


# ---------------------------------------------------------------------------
# 4. ph-skull-shelf (32x32) - 머리뼈 바위 턱(두 단)
# Craggy asymmetric two-tier cave rock outcrop in 3/4 view (both tiers expose
# 5px deep horizontal rock ledge floors!), displaying beast & ancestor skulls,
# glowing tallow bone-lamp, red-ochre fetish pot, cave handprint, and moss.
# ---------------------------------------------------------------------------
def draw_skull_shelf(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    cv = Canvas(32, 32)
    stn = P["stone"]
    pav = P["pavement"]
    kur = P["kuro"]
    mos = P["moss"]
    crm = P["cream"]
    st = P["straw"]
    red = P["red"]
    aka = P["aka"]
    org = P["orange"]
    yel = P["yellow"]
    dw = P["darkwood"]
    wd = P["wood"]

    # Grounded contact shadow following craggy boulder base (y=29..31)
    cv.hline(3, 29, 30, kur[0])
    cv.hline(5, 25, 31, kur[0])
    cv.set(30, 28, kur[0]); cv.set(30, 29, kur[0])

    # ---- LOWER ROCK TIER (Tier 1) - Asymmetric natural cave rock outcrop ----
    lower_riser_spans = {
        21: (2, 29),
        22: (1, 30),
        23: (1, 30),
        24: (1, 30),
        25: (2, 29),
        26: (2, 29),
        27: (2, 28),
        28: (3, 27),
        29: (4, 25),
    }
    for y, (x0, x1) in lower_riser_spans.items():
        for x in range(x0, x1 + 1):
            if y == 21:
                c = stn[2] if x < 17 else stn[1]
            elif y >= 28:
                c = kur[1] if x > 13 else pav[0]
            elif x <= 3:
                c = stn[4] if y < 25 else stn[3]
            elif x >= 27:
                c = pav[0]
            elif (x == 10 and y >= 22) or (x == 21 and y <= 27):
                # Jagged rock strata fissures
                c = pav[0] if y > 23 else stn[1]
            elif x == 11:
                c = stn[3]
            else:
                c = stn[2] if x < 19 else stn[1]
            cv.set(x, y, c)

    # Extra jutting side boulder spur on lower-left (x=1..5, y=25..29) for organic cave feel
    cv.poly_fill([(1, 27), (2, 25), (5, 26), (5, 29), (2, 29)], stn[3])
    cv.set(2, 25, stn[5]); cv.set(3, 25, stn[4]); cv.set(4, 29, pav[0])

    # Prehistoric red-ochre shaman handprint on the lower stone cliff face (x=14..18, y=23..27)
    for px, py in [(15, 24), (16, 24), (15, 25), (16, 25), (17, 25), (14, 23), (16, 23), (18, 24), (16, 26)]:
        cv.set(px, py, aka[3] if px < 17 else red[2])

    # Lower tier 3/4 horizontal stone ledge floor (y=16..20, 5px deep!, organic contour)
    lower_top_spans = {
        16: (3, 28),
        17: (2, 29),
        18: (1, 30),
        19: (1, 29),
        20: (2, 28),
    }
    for y, (x0, x1) in lower_top_spans.items():
        for x in range(x0, x1 + 1):
            if y == 20 or (y == 19 and x in (1, 29)):
                c = stn[5] if x < 18 else stn[4]
            elif y == 16 and 3 <= x <= 25:
                c = pav[1]  # cast shadow at base of upper rock riser
            else:
                c = stn[4] if x < 20 else stn[3]
                if (x * 3 + y) % 7 == 0:
                    c = stn[3] if x < 20 else stn[2]
            cv.set(x, y, c)

    # ---- UPPER ROCK TIER (Tier 2) - Shifted slightly left-rugged (x=3..26) ----
    upper_riser_spans = {
        10: (3, 26),
        11: (3, 26),
        12: (3, 27),
        13: (3, 27),
        14: (3, 27),
        15: (3, 26),
        16: (4, 25),
    }
    for y, (x0, x1) in upper_riser_spans.items():
        for x in range(x0, x1 + 1):
            if y == 10:
                c = stn[2] if x < 15 else stn[1]
            elif y == 16:
                c = pav[0]
            elif x in (12, 20):
                c = pav[0]
            elif x <= 6:
                c = stn[3]
            elif x < 19:
                c = stn[2]
            else:
                c = stn[1]
            cv.set(x, y, c)

    # Rugged natural boulder shoulder knob rising on far-left back corner (x=3..7, y=4..8)
    upper_top_spans = {
        4: (4, 11),
        5: (3, 24),
        6: (3, 26),
        7: (3, 26),
        8: (3, 26),
        9: (4, 25),
    }
    for y, (x0, x1) in upper_top_spans.items():
        for x in range(x0, x1 + 1):
            if y == 4 or (y == 5 and x >= 12) or x == x0:
                c = stn[5]
            elif y == 9:
                c = stn[5] if x < 16 else stn[4]
            else:
                c = stn[4] if x < 18 else stn[3]
            cv.set(x, y, c)

    # Cave moss tufts growing along natural rock crevices
    for mx, my, mc in [
        (3, 8, mos[4]), (4, 9, mos[3]), (4, 10, mos[2]),
        (24, 15, mos[3]), (25, 16, mos[2]),
        (2, 20, mos[4]), (3, 21, mos[3]), (2, 21, mos[2]),
        (22, 27, mos[3]), (23, 28, mos[2]), (21, 28, mos[2]),
    ]:
        cv.set(mx, my, mc)

    # ---- ITEMS ON UPPER TIER (sitting on y=5..9 plane) ----
    # 1) Upper-left ancestor skull (x=5..9, y=2..7)
    cv.hline(5, 9, 7, dw[1])
    cv.hline(6, 8, 2, crm[6])
    cv.hline(5, 9, 3, crm[5])
    cv.hline(5, 9, 4, crm[4])
    cv.hline(5, 9, 5, crm[4])
    cv.hline(6, 8, 6, st[3])
    cv.set(9, 3, crm[3]); cv.set(9, 4, st[2])
    cv.set(6, 4, dw[0]); cv.set(8, 4, dw[0])
    cv.set(7, 5, dw[1])
    cv.set(6, 6, crm[5]); cv.set(8, 6, crm[4])

    # 2) Upper-center large horned beast skull (x=11..18, y=1..8)
    cv.hline(12, 17, 8, dw[0])
    cv.set(10, 2, crm[6]); cv.set(10, 3, st[4]); cv.set(11, 3, st[3])
    cv.set(19, 2, crm[4]); cv.set(19, 3, st[3]); cv.set(18, 3, st[2])
    cv.hline(13, 16, 1, crm[6])
    cv.hline(12, 17, 2, crm[5])
    cv.hline(12, 17, 3, crm[5])
    cv.hline(12, 17, 4, crm[4])
    cv.hline(12, 17, 5, crm[4])
    cv.hline(13, 16, 6, crm[3])
    cv.hline(13, 16, 7, st[3])
    cv.set(17, 3, crm[3]); cv.set(17, 4, st[2])
    cv.set(14, 2, red[4]); cv.set(15, 2, red[3])
    cv.set(12, 4, dw[0]); cv.set(13, 4, dw[0])
    cv.set(16, 4, dw[0]); cv.set(17, 4, dw[0])
    cv.set(14, 5, dw[0]); cv.set(15, 5, dw[1])
    cv.set(13, 7, crm[5]); cv.set(14, 7, dw[1]); cv.set(15, 7, crm[4]); cv.set(16, 7, dw[1])

    # 3) Upper-right glowing bone tallow lamp (x=20..24, y=2..7)
    cv.hline(21, 23, 7, dw[1])
    cv.hline(20, 24, 5, wd[3])
    cv.hline(21, 23, 6, wd[2])
    cv.hline(21, 23, 4, org[4])
    cv.set(22, 2, yel[5]); cv.set(22, 3, org[5]); cv.set(21, 3, red[4])

    # ---- ITEMS ON LOWER TIER (sitting on y=16..20 plane) ----
    # 1) Lower-left sabertooth skull with long fangs (x=4..10, y=13..19)
    cv.hline(4, 10, 19, dw[0])
    cv.hline(5, 9, 13, crm[6])
    cv.hline(4, 10, 14, crm[5])
    cv.hline(4, 10, 15, crm[5])
    cv.hline(4, 10, 16, crm[4])
    cv.hline(5, 9, 17, crm[3])
    cv.set(10, 15, st[3]); cv.set(10, 16, st[2])
    cv.set(5, 15, dw[0]); cv.set(6, 15, dw[0])
    cv.set(8, 15, dw[0]); cv.set(9, 15, dw[0])
    cv.set(7, 16, dw[0])
    cv.set(5, 18, crm[6]); cv.set(5, 19, crm[5])
    cv.set(9, 18, crm[5]); cv.set(9, 19, st[4])
    cv.set(6, 18, dw[1]); cv.set(7, 18, crm[4]); cv.set(8, 18, dw[1])

    # 2) Lower-center small ochre fetish pot (x=12..16, y=15..19)
    cv.hline(13, 16, 19, dw[1])
    cv.hline(13, 15, 16, aka[5])
    cv.hline(12, 16, 17, aka[4])
    cv.hline(13, 15, 18, red[2])
    cv.set(13, 17, aka[6])

    # 3) Lower-right twin skulls side-by-side (x=18..26, y=14..19)
    cv.hline(18, 22, 19, dw[0])
    cv.hline(19, 21, 14, crm[6])
    cv.hline(18, 22, 15, crm[5])
    cv.hline(18, 22, 16, crm[4])
    cv.hline(18, 22, 17, crm[4])
    cv.hline(19, 21, 18, st[3])
    cv.set(19, 16, dw[0]); cv.set(21, 16, dw[0]); cv.set(20, 17, dw[1])

    cv.hline(23, 26, 19, dw[0])
    cv.hline(24, 25, 15, crm[5])
    cv.hline(23, 26, 16, crm[4])
    cv.hline(23, 26, 17, crm[3])
    cv.hline(24, 25, 18, st[2])
    cv.set(24, 17, dw[0]); cv.set(26, 17, dw[0])

    return cv


# ---------------------------------------------------------------------------
# 5. ph-spear-rack (32x16) - 창 평상(털가죽 위 돌창 셋)
# Low lashed-log platform draped with a dark grizzled cave-bear pelt so that
# the THREE golden-hardwood chipped-flint spears on top pop with razor clarity!
# ---------------------------------------------------------------------------
def draw_spear_rack(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    cv = Canvas(32, 16)
    wd = P["wood"]
    ced = P["cedar"]
    fw = P["floorwood"]
    dw = P["darkwood"]
    soil = P["soil"]
    crm = P["cream"]
    st = P["straw"]
    stn = P["stone"]
    kur = P["kuro"]
    red = P["red"]
    tl = P["teal"]

    # Grounded contact shadow under platform legs & frame (y=14..15)
    cv.hline(3, 29, 14, kur[0])
    cv.hline(4, 9, 15, kur[0])
    cv.hline(22, 28, 15, kur[0])

    # Front-left & front-right short log legs (y=10..14)
    for y in range(10, 15):
        cv.set(4, y, dw[1])
        cv.set(5, y, wd[4] if y < 14 else wd[2])
        cv.set(6, y, wd[3] if y < 14 else wd[1])
        cv.set(7, y, dw[1])

        cv.set(24, y, dw[1])
        cv.set(25, y, wd[3] if y < 14 else wd[1])
        cv.set(26, y, wd[2] if y < 14 else dw[1])
        cv.set(27, y, dw[0])

    cv.hline(8, 23, 11, dw[0])
    cv.hline(8, 23, 12, kur[0])

    # Split-log platform deck in 3/4 view (top surface y=3..9, front rail y=10)
    for y in range(3, 10):
        for x in range(3, 29):
            if y in (3, 6, 9):
                c = ced[4] if x < 22 else ced[3]
            elif y in (4, 7):
                c = ced[3] if x < 22 else wd[4]
            else:
                c = wd[2]
            cv.set(x, y, c)
    for ly in (3, 4, 6, 7, 9):
        cv.set(2, ly, ced[5])
        cv.set(29, ly, wd[2])
    cv.hline(3, 28, 10, wd[2])
    cv.hline(4, 15, 10, wd[3])
    for lx in (5, 6, 25, 26):
        cv.set(lx, 3, st[4]); cv.set(lx, 9, st[3]); cv.set(lx, 10, st[2])

    # Draped dark grizzled cave-bear fur pelt across middle of platform (x=7..22, y=2..12)
    # Dark chocolate/charcoal bear fur contrasts against BOTH the cedar logs and golden spear shafts!
    hide_spans = {
        2: (10, 19),
        3: (8, 21),
        4: (7, 22),
        5: (7, 22),
        6: (7, 22),
        7: (7, 22),
        8: (8, 21),
        9: (8, 21),
        10: (9, 20),
        11: (10, 19),
        12: (11, 17),
    }
    for y, (x0, x1) in hide_spans.items():
        for x in range(x0, x1 + 1):
            if y >= 10:
                c = dw[3] if x < 15 else dw[2]
                if y == 12 or x in (x0, x1):
                    c = soil[3] if (x + y) % 2 == 0 else dw[4]
            elif x in (x0, x1) or y == 2:
                # Grizzled silver-tip fur fringe
                c = soil[4] if (x + y) % 2 == 0 else wd[3]
            else:
                c = dw[4] if (x + y * 2) % 3 == 0 else dw[3]
                if x > 16:
                    c = dw[2]
            cv.set(x, y, c)

    # THREE crisp stone-tipped spears resting parallel across the bear-fur platform!
    spears = [
        (3, 2, 23, 24, 29, tl[4]),
        (6, 1, 24, 25, 30, red[4]),
        (9, 2, 22, 23, 28, tl[4]),
    ]
    for sy, sx0, sx1, hx0, hx1, feather_col in spears:
        for sx in range(sx0 + 1, hx1):
            if sy + 1 <= 10:
                cv.set(sx, sy + 1, dw[0])
        # Bright golden peeled-hardwood spear shaft
        for sx in range(sx0, sx1 + 1):
            cv.set(sx, sy, fw[5] if sx < 18 else fw[4])
        # Fletching / butt wrap on left
        cv.set(sx0, sy - 1, feather_col)
        cv.set(sx0 + 1, sy, crm[4])
        # Red sinew binding at spearhead socket
        cv.set(sx1 - 1, sy, red[4])
        cv.set(sx1, sy, st[4])
        # Broad chipped flint/chert leaf-shaped spearhead (3px tall x 6px long!)
        cv.set(hx0, sy - 1, stn[5])
        cv.set(hx0 + 1, sy - 1, crm[5])
        cv.set(hx0 + 2, sy - 1, stn[5])
        cv.set(hx0 + 3, sy - 1, stn[4])
        cv.set(hx0, sy, stn[4])
        cv.set(hx0 + 1, sy, stn[6])
        cv.set(hx0 + 2, sy, stn[4])
        cv.set(hx0 + 3, sy, stn[5])
        cv.set(hx0 + 4, sy, stn[6])
        cv.set(hx1, sy, crm[6])  # razor flint tip!
        cv.set(hx0, sy + 1, kur[2])
        cv.set(hx0 + 1, sy + 1, stn[2])
        cv.set(hx0 + 2, sy + 1, kur[3])
        cv.set(hx0 + 3, sy + 1, kur[2])

    return cv


# ---------------------------------------------------------------------------
# 6. ph-spit-roast (32x16) - 고기 꼬치 굽기(Y 기둥 + 꼬챙이)
# Stone-ringed ember firepit with two Y-forked wooden posts cradling a
# horizontal spit skewer and a juicy bone-in prehistoric meat roast.
# ---------------------------------------------------------------------------
def draw_spit_roast(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    cv = Canvas(32, 16)
    stn = P["stone"]
    pav = P["pavement"]
    kur = P["kuro"]
    wd = P["wood"]
    ced = P["cedar"]
    fw = P["floorwood"]
    dw = P["darkwood"]
    red = P["red"]
    aka = P["aka"]
    org = P["orange"]
    yel = P["yellow"]
    rt = P["rooftile"]
    crm = P["cream"]
    st = P["straw"]

    # Grounded shadow under firepit & Y-posts (y=14..15)
    cv.hline(7, 24, 15, kur[0])
    cv.hline(2, 7, 14, kur[0])
    cv.hline(24, 29, 14, kur[0])

    # 3/4 oval stone fire ring & glowing charcoal bed (x=7..24, y=9..14)
    cv.ellipse_fill(15.5, 11.8, 8.2, 2.8, dw[0])
    for bx, bc in [(9, stn[3]), (10, stn[4]), (12, stn[3]), (13, stn[2]), (18, stn[3]), (19, stn[2]), (21, stn[3]), (22, stn[2])]:
        cv.set(bx, 9, bc)
        cv.set(bx, 10, pav[1])
    cv.line(10, 12, 20, 10, dw[1])
    cv.line(11, 10, 21, 12, dw[0])
    embers = [
        (12, 11, red[3]), (13, 11, org[4]), (14, 11, yel[5]), (15, 11, org[5]),
        (16, 11, yel[5]), (17, 11, org[4]), (18, 11, red[4]), (19, 11, red[2]),
        (13, 12, red[4]), (14, 12, org[4]), (15, 12, org[5]), (16, 12, red[4]),
        (17, 12, org[3]), (15, 10, org[4]), (16, 10, red[4]),
    ]
    for ex, ey, ec in embers:
        cv.set(ex, ey, ec)
    cv.set(13, 9, org[4]); cv.set(13, 10, yel[5])
    cv.set(15, 8, red[4]); cv.set(15, 9, org[5]); cv.set(15, 10, yel[5])
    cv.set(18, 9, red[4]); cv.set(17, 10, org[5])

    front_stones = [
        (7, 11, 9, 13),
        (9, 12, 12, 14),
        (13, 13, 16, 14),
        (17, 13, 20, 14),
        (20, 12, 23, 14),
        (22, 11, 24, 13),
    ]
    for x0, y0, x1, y1 in front_stones:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if y == y0:
                    c = stn[4] if x < (x0 + x1) // 2 + 1 else stn[3]
                elif y == y1:
                    c = kur[1]
                else:
                    c = stn[2]
                cv.set(x, y, c)

    # Left Y-forked wooden support post (x=3..6, y=2..13)
    for y in range(5, 14):
        cv.set(4, y, ced[4] if y < 12 else wd[3])
        cv.set(5, y, wd[2] if y < 12 else dw[1])
    cv.set(3, 2, ced[5]); cv.set(3, 3, ced[4]); cv.set(3, 4, wd[3]); cv.set(4, 5, wd[3])
    cv.set(6, 2, ced[4]); cv.set(6, 3, wd[3]); cv.set(5, 5, dw[1]); cv.set(6, 4, dw[1])
    cv.set(3, 13, stn[3]); cv.set(6, 13, stn[1])

    # Right Y-forked wooden support post (x=25..28, y=2..13)
    for y in range(5, 14):
        cv.set(26, y, ced[3] if y < 12 else wd[2])
        cv.set(27, y, wd[1] if y < 12 else dw[0])
    cv.set(25, 2, ced[4]); cv.set(25, 3, wd[3]); cv.set(25, 4, wd[2]); cv.set(26, 5, wd[2])
    cv.set(28, 2, wd[3]); cv.set(28, 3, wd[2]); cv.set(27, 5, dw[0]); cv.set(28, 4, dw[1])
    cv.set(25, 13, stn[3]); cv.set(28, 13, stn[1])

    # Horizontal wooden spit skewer pole resting inside both Y-notches (x=2..30, y=4)
    for x in range(2, 31):
        cv.set(x, 4, fw[5] if x < 24 else fw[4])
    cv.set(2, 4, fw[3])
    # Front fork prong overlap at x=6 and x=28 so the pole visibly sits INSIDE the Y-forks!
    cv.set(6, 3, ced[4]); cv.set(6, 4, wd[2])
    cv.set(28, 3, wd[3]); cv.set(28, 4, dw[1])
    # Bent wooden turning crank on right end (x=29..30, y=4..7)
    cv.set(29, 4, fw[4]); cv.set(29, 5, fw[3]); cv.set(30, 5, fw[4])
    cv.set(30, 6, fw[4]); cv.set(30, 7, wd[2])

    # Plump bone-in prehistoric haunch of roasting meat (x=8..23, y=1..8)
    cv.set(8, 3, crm[6]); cv.set(8, 4, crm[5]); cv.set(9, 4, crm[5]); cv.set(8, 5, st[3])
    cv.set(22, 4, crm[5]); cv.set(23, 4, crm[4]); cv.set(23, 3, crm[5]); cv.set(23, 5, st[2])

    meat_rows = {
        1: (12, 18),
        2: (10, 20),
        3: (9, 21),
        4: (9, 21),
        5: (9, 21),
        6: (10, 21),
        7: (11, 20),
        8: (13, 18),
    }
    for y, (x0, x1) in meat_rows.items():
        for x in range(x0, x1 + 1):
            if y == 1:
                c = aka[5] if x < 16 else aka[4]
            elif y == 2:
                c = org[4] if x < 15 else aka[4]
            elif y <= 4:
                c = rt[4] if x < 17 else aka[3]
            elif y <= 6:
                c = red[3] if x < 17 else red[2]
            elif y == 7:
                c = red[2] if x < 16 else red[1]
            else:
                c = dw[1]
            cv.set(x, y, c)

    cv.set(12, 2, org[5]); cv.set(13, 2, yel[5]); cv.set(14, 2, org[5])
    cv.set(11, 3, org[4]); cv.set(12, 3, aka[6])
    for rx in (12, 15, 18):
        cv.set(rx, 2, red[3]); cv.set(rx, 3, red[2])
        cv.set(rx + 1, 4, red[2]); cv.set(rx + 1, 5, red[1]); cv.set(rx + 1, 6, dw[1])
    cv.set(16, 8, org[5])

    return cv


# ---------------------------------------------------------------------------
# 7. ph-stalagmite (16x32) - 석순
# Layered mineral dripstone cave stalagmite cluster with rounded 3/4 oval
# flowstone base apron, fluted vertical calcite ribs, wet mineral highlights,
# and two asymmetric daughter cones.
# ---------------------------------------------------------------------------
def draw_stalagmite(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    cv = Canvas(16, 32)
    stn = P["stone"]
    cw = P["coolwhite"]
    kaw = P["kawara"]
    kur = P["kuro"]
    mos = P["moss"]
    st = P["straw"]

    # Rounded 3/4 oval contact shadow on cave floor (y=28..30)
    cv.hline(4, 11, 30, kur[0])
    cv.hline(2, 13, 29, kur[0])
    cv.set(14, 28, kur[0])

    # Rounded 3/4 oval flowstone mineral base apron (curves forward smoothly!)
    base_spans = {
        24: (3, 12),
        25: (2, 13),
        26: (1, 14),
        27: (1, 14),
        28: (2, 13),
        29: (4, 11),
    }
    for y, (x0, x1) in base_spans.items():
        for x in range(x0, x1 + 1):
            if (y == 29) or (y == 28 and x in (2, 3, 12, 13)) or (y == 27 and x in (1, 14)):
                c = kur[1] if x >= 8 else stn[2]
            elif x < 6:
                c = stn[4]
            elif x < 10:
                c = stn[3]
            else:
                c = kaw[2]
            cv.set(x, y, c)

    # Main central fluted stalagmite spire (tip at x=7..8, y=2 down to y=26)
    spire_spans = {
        2: (7, 8),
        3: (6, 9),
        4: (6, 9),
        5: (6, 9),
        6: (6, 10),
        7: (5, 10),
        8: (5, 10),
        9: (5, 10),
        10: (5, 11),
        11: (5, 11),
        12: (5, 11),
        13: (4, 11),
        14: (4, 11),
        15: (4, 11),
        16: (4, 12),
        17: (4, 12),
        18: (4, 12),
        19: (4, 12),
        20: (3, 12),
        21: (3, 12),
        22: (3, 12),
        23: (3, 13),
        24: (3, 13),
        25: (3, 13),
    }
    for y, (x0, x1) in spire_spans.items():
        w = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            t = (x - x0) / w
            if x == x0:
                c = stn[2] if y > 6 else stn[3]
            elif x == x1:
                c = kur[1]
            elif t < 0.35:
                c = stn[5] if (y % 5 != 0) else cw[4]
            elif t < 0.62:
                c = stn[4] if (x + y) % 3 == 0 else stn[3]
            elif t < 0.82:
                c = stn[2]
            else:
                c = kaw[2]
            cv.set(x, y, c)

    # 3/4 rounded wet dome pinnacle cap (y=2..5)
    cv.set(7, 2, cw[5]); cv.set(8, 2, stn[4])
    cv.set(6, 3, cw[4]); cv.set(7, 3, cw[5]); cv.set(8, 3, stn[4]); cv.set(9, 3, stn[2])
    cv.set(7, 4, stn[5]); cv.set(8, 4, stn[3])

    # Subtle 3/4 downward-curving flowstone terrace arcs & vertical drip flutes
    for ry in (8, 13, 18, 23):
        cv.set(5, ry, stn[3])
        cv.set(6, ry + 1, stn[3])
        cv.set(7, ry + 1, stn[2])
        cv.set(8, ry + 1, kaw[3])
        cv.set(9, ry + 1, kaw[2])
        cv.set(10, ry, kaw[1])
        if ry + 2 <= 25:
            cv.set(6, ry + 2, cw[4])
            cv.set(7, ry + 2, stn[5])
    # Vertical calcite drip ridge down front-center
    for fy in range(6, 25):
        if fy not in (9, 14, 19, 24):
            cv.set(7, fy, stn[4] if fy % 2 == 0 else stn[5])

    # Secondary left daughter stalagmite cone (x=1..6, y=16..27)
    left_nub = {
        16: (3, 4),
        17: (2, 5),
        18: (2, 5),
        19: (2, 5),
        20: (2, 6),
        21: (2, 6),
        22: (2, 6),
        23: (2, 6),
        24: (1, 6),
        25: (1, 6),
        26: (2, 6),
        27: (2, 5),
    }
    for y, (x0, x1) in left_nub.items():
        for x in range(x0, x1 + 1):
            if y == 27:
                c = stn[2]
            elif x == x0:
                c = stn[2]
            elif x == x1:
                c = kur[2]
            elif x <= x0 + 1:
                c = cw[4] if y <= 19 else stn[5]
            elif x <= x0 + 2:
                c = stn[4]
            else:
                c = stn[3]
            cv.set(x, y, c)
    cv.set(3, 16, cw[5]); cv.set(4, 16, stn[4])
    cv.set(3, 17, cw[5]); cv.set(4, 17, stn[4])

    # Secondary right-front daughter stalagmite nub (x=10..13, y=20..28)
    right_nub = {
        20: (11, 12),
        21: (10, 13),
        22: (10, 13),
        23: (10, 13),
        24: (10, 13),
        25: (10, 14),
        26: (10, 14),
        27: (10, 13),
        28: (10, 12),
    }
    for y, (x0, x1) in right_nub.items():
        for x in range(x0, x1 + 1):
            if y == 28:
                c = kur[1]
            elif x == x0:
                c = stn[3]
            elif x == x1:
                c = kur[1]
            elif x == x0 + 1:
                c = stn[4]
            else:
                c = kaw[2]
            cv.set(x, y, c)
    cv.set(11, 20, stn[5]); cv.set(12, 20, stn[3])
    cv.set(11, 21, stn[5])

    # Damp mineral ochre & cave moss accents at base
    cv.set(6, 26, st[3]); cv.set(7, 27, st[2])
    cv.set(4, 27, mos[3]); cv.set(5, 28, mos[2])
    cv.set(9, 28, mos[2])

    return cv


# ---------------------------------------------------------------------------
# 8. ph-stone-circle (64x48) - 돌 둘레(환상 열석)
# Monumental 4x3 prehistoric megalithic stone circle: northern trilithon arch +
# 6 individually sculpted craggy standing menhirs (varied silhouettes, heights,
# chipped shoulders & 4-5px 3/4 top planes!) around a sun-spiral altar stone.
# ---------------------------------------------------------------------------
def _draw_varied_menhir(
    cv: Canvas,
    P: dict[str, list[tuple[int, int, int, int]]],
    x0: int,
    y0: int,
    w: int,
    h: int,
    variant: int,
    rune: bool = False,
) -> None:
    """Sculpts an individually shaped rough-hewn standing stone with organic
    chipped contours and a clear 4..5px 3/4 top plane (never a uniform rook)."""
    stn = P["stone"]
    pav = P["pavement"]
    con = P["concrete"]
    kur = P["kuro"]
    mos = P["moss"]
    aka = P["aka"]
    crm = P["cream"]

    top_h = 5 if h >= 14 else 4

    # Grounded directional cast shadow extending right-downward
    cv.hline(x0 + 1, x0 + w + 1, y0 + h, kur[0])
    cv.hline(x0 + 2, x0 + w + 2, y0 + h - 1, kur[0])
    cv.vline(x0 + w, y0 + h - 3, y0 + h - 1, kur[0])
    cv.vline(x0 + w + 1, y0 + h - 2, y0 + h - 1, kur[0])

    # Per-variant organic chipped width offsets (left_inset, right_inset) per row
    for dy in range(h):
        y = y0 + dy
        li, ri = 0, 0
        if dy == 0:
            if variant % 3 == 0:
                li, ri = 2, 1  # asymmetric left-sloped crown
            elif variant % 3 == 1:
                li, ri = 1, 2  # asymmetric right-sloped crown
            else:
                li, ri = 1, 1
        elif dy == 1:
            li = 1 if variant in (0, 3) else 0
            ri = 1 if variant in (1, 4) else 0
        elif dy == top_h - 1:
            li = 1 if variant == 2 else 0
            ri = 1 if variant == 5 else 0
        elif dy == h - 1:
            li, ri = 1, 1
        elif variant == 0 and dy > h // 2:
            # Slight broader base flare on left
            li = 0
        elif variant == 3 and top_h < dy < top_h + 4:
            # Chipped notch on right shoulder
            ri = 1

        lx = x0 + li
        rx = x0 + w - 1 - ri
        span = max(1, rx - lx)

        if dy < top_h:
            # 3/4 horizontal chiseled stone top face (4..5px deep!)
            for x in range(lx, rx + 1):
                if dy == 0 or x == lx:
                    c = stn[6] if x < x0 + w // 2 else stn[5]
                elif dy == top_h - 1:
                    c = stn[5] if x < x0 + (w * 2) // 3 else stn[4]
                else:
                    c = con[4] if (variant % 2 == 1 and (x + y) % 3 == 0) else stn[4]
                    if x <= lx + 1 and dy <= 2:
                        c = stn[5]
                cv.set(x, y, c)
        else:
            # Vertical front rock plane + shadowed right chamfer
            for x in range(lx, rx + 1):
                t = (x - lx) / span
                if dy == top_h:
                    c = stn[2] if t < 0.65 else pav[1]
                elif dy == h - 1:
                    c = kur[1]
                elif x == lx:
                    c = stn[4] if dy < h - 3 else stn[3]
                elif x == rx:
                    c = kur[1]
                elif t < 0.55:
                    c = stn[3] if (x * 3 + y + variant) % 6 != 0 else stn[4]
                elif t < 0.78:
                    c = stn[2]
                else:
                    c = pav[1] if dy < h - 3 else pav[0]
                cv.set(x, y, c)

    # Unique rock fracture line
    fx = x0 + 2 + (variant % 3)
    fy = y0 + top_h + 2 + (variant % 2)
    if fy + 2 < y0 + h - 1 and fx + 1 < x0 + w - 1:
        cv.set(fx, fy, pav[1])
        cv.set(fx + 1, fy + 1, pav[1])
        cv.set(fx, fy + 1, stn[4])

    # Ancient red-ochre & pale carved spiral/sun petroglyph
    if rune:
        rx_c = x0 + max(2, w // 2 - 1)
        ry_c = y0 + top_h + (h - top_h) // 2
        cv.set(rx_c, ry_c - 1, aka[4])
        cv.set(rx_c - 1, ry_c, aka[4])
        cv.set(rx_c, ry_c, crm[4])
        cv.set(rx_c + 1, ry_c, aka[3])
        cv.set(rx_c, ry_c + 1, aka[3])

    # Asymmetric moss growth on weathered stone ledges & base
    if variant % 2 == 0:
        cv.set(x0 + 1, y0 + top_h - 1, mos[4])
        cv.set(x0 + 2, y0 + top_h, mos[3])
        cv.set(x0 + 1, y0 + h - 2, mos[3])
        cv.set(x0 + 2, y0 + h - 2, mos[2])
    else:
        cv.set(x0 + w - 3, y0 + top_h - 1, mos[3])
        cv.set(x0 + w - 2, y0 + top_h, mos[2])
        cv.set(x0 + 2, y0 + h - 2, mos[3])
        cv.set(x0 + 3, y0 + h - 2, mos[2])


def draw_stone_circle(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    cv = Canvas(64, 48)
    stn = P["stone"]
    pav = P["pavement"]
    flg = P["flagstone"]
    kur = P["kuro"]
    mos = P["moss"]
    aka = P["aka"]
    red = P["red"]
    crm = P["cream"]

    # 1) Carefully placed sunken ritual stepping cobbles along the sacred ellipse
    # (skipping angles right next to the south threshold slab so there are zero whisker dots!)
    ring_cx, ring_cy = 31.5, 25.5
    ring_rx, ring_ry = 24.0, 14.2
    for deg in (22, 40, 140, 158, 202, 222, 318, 338):
        rad = math.radians(deg)
        px = int(round(ring_cx + ring_rx * math.cos(rad)))
        py = int(round(ring_cy + ring_ry * math.sin(rad)))
        cv.set(px - 1, py, flg[3]); cv.set(px, py, flg[4]); cv.set(px + 1, py, flg[2])
        cv.set(px - 1, py + 1, flg[1]); cv.set(px, py + 1, flg[1]); cv.set(px + 1, py + 1, kur[1])
        cv.set(px, py - 1, mos[2])

    # 2) Central sacred sun-spiral altar slab inside the stone circle (x=24..39, y=21..29)
    cv.hline(25, 39, 29, kur[0])
    cv.hline(24, 39, 28, kur[1])
    altar_spans = {
        21: (27, 36),
        22: (25, 38),
        23: (24, 39),
        24: (24, 39),
        25: (25, 38),
        26: (26, 37),
    }
    for y, (x0, x1) in altar_spans.items():
        for x in range(x0, x1 + 1):
            if y == 21 or x == x0:
                c = stn[5]
            elif y == 26:
                c = stn[4]
            else:
                c = stn[4] if (x + y) % 5 != 0 else stn[3]
            cv.set(x, y, c)
    cv.hline(25, 38, 27, stn[2])
    cv.hline(26, 37, 28, pav[0])
    cv.set(24, 25, stn[2]); cv.set(39, 25, pav[0])
    for sx, sy, sc in [
        (31, 23, red[4]), (32, 23, red[4]), (31, 24, aka[5]), (32, 24, red[3]),
        (29, 23, aka[4]), (34, 24, aka[3]), (31, 22, aka[4]), (32, 25, aka[3]),
        (27, 24, mos[3]), (36, 22, mos[3]),
    ]:
        cv.set(sx, sy, sc)

    # 3) Back-to-front Y-sorted megaliths around the 4x3 ellipse!
    # North Keystone Trilithon (two uprights + massive rough-hewn lintel capstone y=1..7)
    _draw_varied_menhir(cv, P, x0=23, y0=5, w=7, h=13, variant=0, rune=False)
    _draw_varied_menhir(cv, P, x0=34, y0=5, w=7, h=13, variant=1, rune=False)
    cv.hline(23, 29, 8, kur[1])
    cv.hline(34, 40, 8, kur[1])
    lintel_top = {
        1: (23, 39),
        2: (21, 41),
        3: (21, 42),
        4: (21, 42),
        5: (22, 41),
    }
    for y, (x0, x1) in lintel_top.items():
        for x in range(x0, x1 + 1):
            if y == 1 or x == x0:
                c = stn[6] if x < 34 else stn[5]
            elif y == 5:
                c = stn[5] if x < 35 else stn[4]
            else:
                c = stn[5] if (x * 2 + y) % 5 == 0 else stn[4]
            cv.set(x, y, c)
    for x in range(22, 42):
        cv.set(x, 6, stn[3] if x < 33 else stn[2])
        cv.set(x, 7, stn[1] if x < 33 else pav[0])
    cv.set(21, 5, stn[3]); cv.set(21, 6, stn[2])
    cv.set(42, 5, pav[1]); cv.set(42, 6, kur[1])
    cv.set(24, 5, mos[4]); cv.set(25, 6, mos[3]); cv.set(39, 5, mos[3])
    cv.set(31, 6, aka[4]); cv.set(32, 6, crm[4])

    # NW & NE standing stones (varied heights & widths!)
    _draw_varied_menhir(cv, P, x0=11, y0=6, w=8, h=15, variant=0, rune=True)
    _draw_varied_menhir(cv, P, x0=45, y0=8, w=8, h=13, variant=3, rune=True)

    # West & East flank monoliths (broad squat W boulder vs tall slender E spire!)
    _draw_varied_menhir(cv, P, x0=2, y0=17, w=9, h=15, variant=2, rune=False)
    _draw_varied_menhir(cv, P, x0=53, y0=15, w=8, h=17, variant=1, rune=False)

    # SW & SE foreground sentinel megaliths
    _draw_varied_menhir(cv, P, x0=10, y0=26, w=9, h=18, variant=4, rune=True)
    _draw_varied_menhir(cv, P, x0=45, y0=28, w=9, h=16, variant=5, rune=True)

    # South threshold stone slab (x=24..39, y=39..45)
    cv.hline(24, 40, 45, kur[0])
    thresh_top = {
        39: (26, 37),
        40: (24, 39),
        41: (24, 39),
        42: (25, 38),
    }
    for y, (x0, x1) in thresh_top.items():
        for x in range(x0, x1 + 1):
            c = stn[5] if (y == 39 or x == x0) else (stn[4] if x < 33 else stn[3])
            cv.set(x, y, c)
    cv.hline(25, 38, 43, stn[2])
    cv.hline(25, 38, 44, pav[0])
    cv.set(27, 41, mos[3]); cv.set(36, 42, mos[3])

    # Natural wedge boulders at monolith bases
    for bx, by in [(8, 42), (19, 43), (44, 43), (54, 42), (1, 30), (61, 30)]:
        cv.set(bx, by, stn[4]); cv.set(bx + 1, by, stn[2])
        cv.set(bx, by + 1, pav[0]); cv.set(bx + 1, by + 1, kur[0])

    return cv


# ---------------------------------------------------------------------------
# 9. ph-stone-seat (16x16) - 돌 의자
# Hand-carved prehistoric stone stool: 5px-deep 3/4 oval-chamfered dished stone
# seat top + flared chiseled twin boulder legs with recessed arch & cave moss.
# ---------------------------------------------------------------------------
def draw_stone_seat(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    cv = Canvas(16, 16)
    stn = P["stone"]
    pav = P["pavement"]
    kur = P["kuro"]
    mos = P["moss"]

    # Grounded contact shadow (y=13..14)
    cv.hline(3, 13, 14, kur[0])
    cv.set(14, 13, kur[0])

    # 3/4 chiseled stone seat top surface (y=3..7, 5px deep!)
    top_spans = {
        3: (4, 11),
        4: (3, 12),
        5: (2, 13),
        6: (2, 13),
        7: (3, 12),
    }
    for y, (x0, x1) in top_spans.items():
        for x in range(x0, x1 + 1):
            if y == 3 or x == x0:
                c = stn[6] if x < 9 else stn[5]
            elif y == 7:
                c = stn[5] if x < 10 else stn[4]
            elif 5 <= x <= 10 and 4 <= y <= 6:
                c = stn[3] if (x + y) > 10 else stn[4]
            else:
                c = stn[5] if x < 8 else stn[4]
            cv.set(x, y, c)
    # Subtle stone chip on back-right rim
    cv.set(10, 3, stn[4])

    # Seat slab front thickness & overhang lip (y=8..9)
    cv.hline(2, 13, 8, stn[2])
    cv.hline(3, 8, 8, stn[3])
    cv.set(2, 7, stn[4]); cv.set(13, 7, stn[2])
    cv.hline(3, 12, 9, pav[1])
    cv.set(13, 8, pav[0])

    # Sturdy flared boulder legs (y=10..13) with recessed arch shadow in center (x=7..8)
    for y in range(10, 14):
        cv.set(3, y, stn[3] if y < 13 else pav[1])
        cv.set(4, y, stn[4] if y < 12 else stn[3])
        cv.set(5, y, stn[3] if y < 13 else stn[2])
        cv.set(6, y, pav[1] if y < 13 else kur[1])

        cv.set(7, y, kur[1] if y <= 11 else kur[0])
        cv.set(8, y, kur[0])

        cv.set(9, y, stn[2] if y < 13 else pav[0])
        cv.set(10, y, stn[2] if y < 12 else pav[1])
        cv.set(11, y, pav[1] if y < 13 else kur[1])
        cv.set(12, y, pav[0] if y < 13 else kur[1])
    # Slight natural boulder foot flare at y=12..13
    cv.set(2, 12, stn[3]); cv.set(2, 13, pav[0])
    cv.set(13, 12, pav[0])

    cv.set(3, 12, mos[4]); cv.set(4, 13, mos[3])

    return cv


# ---------------------------------------------------------------------------
# 10. ph-stone-table (32x16) - 돌 탁자(넓은 돌판)
# Wide rough-hewn megalithic stone slab table: 7px-deep polygonal chipped
# 3/4 stone tabletop with smooth natural granite grain on two boulder piers.
# ---------------------------------------------------------------------------
def draw_stone_table(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    cv = Canvas(32, 16)
    stn = P["stone"]
    pav = P["pavement"]
    con = P["concrete"]
    kur = P["kuro"]
    mos = P["moss"]

    # Grounded contact shadow under boulder legs & slab (y=14..15)
    cv.hline(4, 11, 15, kur[0])
    cv.hline(20, 28, 15, kur[0])
    cv.hline(3, 29, 14, kur[0])

    # Under-table recessed floor shadow between the two boulder legs (x=11..20, y=11..13)
    cv.hline(11, 20, 11, kur[1])
    cv.hline(11, 20, 12, kur[0])
    cv.hline(11, 20, 13, kur[0])

    # Left heavy boulder leg pier (x=4..10, y=10..14)
    for y in range(10, 15):
        for x in range(4, 11):
            if y == 10:
                c = pav[1]
            elif y == 14:
                c = pav[0] if x < 8 else kur[1]
            elif x <= 5:
                c = stn[4]
            elif x <= 8:
                c = stn[3]
            else:
                c = pav[1]
            cv.set(x, y, c)

    # Right heavy boulder leg pier (x=21..27, y=10..14)
    for y in range(10, 15):
        for x in range(21, 28):
            if y == 10:
                c = pav[0]
            elif y == 14:
                c = kur[1]
            elif x <= 23:
                c = stn[3]
            elif x <= 25:
                c = stn[2]
            else:
                c = pav[0]
            cv.set(x, y, c)

    # Wide rough-hewn stone slab tabletop in 3/4 view (y=2..8 = 7px deep top plane!)
    slab_spans = {
        2: (4, 27),
        3: (2, 29),
        4: (1, 30),
        5: (1, 30),
        6: (1, 30),
        7: (2, 30),
        8: (3, 28),
    }
    for y, (x0, x1) in slab_spans.items():
        for x in range(x0, x1 + 1):
            if y == 2 or x == x0:
                c = stn[6] if x < 20 else stn[5]
            elif y == 8:
                c = stn[5] if x < 21 else stn[4]
            elif y == 3 and x < 18:
                c = stn[5]
            else:
                c = stn[4] if x < 23 else con[3]
                if (x * 5 + y * 3) % 11 == 0:
                    c = stn[5] if x < 16 else con[4]
            cv.set(x, y, c)

    # Gentle low-contrast granite grain & perimeter chisel bevel (no dark potholes!)
    cv.set(19, 2, stn[4])
    cv.set(20, 2, stn[3])
    cv.set(11, 5, con[3]); cv.set(12, 5, con[3]); cv.set(12, 6, stn[5])
    cv.set(22, 4, stn[3]); cv.set(23, 5, stn[3]); cv.set(22, 5, con[4])

    # Thick chiseled front rock slab edge (y=9..10)
    for x in range(1, 31):
        if x == 1:
            cv.set(x, 7, stn[3]); cv.set(x, 8, pav[1])
        elif x == 2:
            cv.set(x, 8, stn[3]); cv.set(x, 9, pav[1])
        elif x == 29:
            cv.set(x, 8, stn[2]); cv.set(x, 9, pav[0])
        elif x == 30:
            cv.set(x, 8, pav[1]); cv.set(x, 9, kur[1])
        else:
            cv.set(x, 9, stn[3] if x < 16 else stn[2])
            cv.set(x, 10, stn[1] if x < 16 else pav[0])

    # Vertical chisel facet marks along slab front thickness
    for cx in (8, 15, 22):
        cv.set(cx, 9, stn[2])
        cv.set(cx + 1, 9, stn[4] if cx < 18 else stn[3])

    # Subtle cave moss tufts at leg bases & slab lip
    cv.set(5, 13, mos[4]); cv.set(6, 14, mos[3])
    cv.set(26, 13, mos[3]); cv.set(25, 14, mos[2])
    cv.set(3, 8, mos[3])

    return cv


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    P = load_palette()

    builders = {
        "ph-rug-fur": (32, 32, draw_rug_fur),
        "ph-shaman-altar": (32, 16, draw_shaman_altar),
        "ph-skull-pole": (16, 32, draw_skull_pole),
        "ph-skull-shelf": (32, 32, draw_skull_shelf),
        "ph-spear-rack": (32, 16, draw_spear_rack),
        "ph-spit-roast": (32, 16, draw_spit_roast),
        "ph-stalagmite": (16, 32, draw_stalagmite),
        "ph-stone-circle": (64, 48, draw_stone_circle),
        "ph-stone-seat": (16, 16, draw_stone_seat),
        "ph-stone-table": (32, 16, draw_stone_table),
    }

    for item_id, (ew, eh, fn) in builders.items():
        cv = fn(P)
        assert (cv.w, cv.h) == (ew, eh), f"{item_id}: got {(cv.w, cv.h)}, expected {(ew, eh)}"
        out_path = OUT_DIR / f"{item_id}.png"
        cv.save(out_path)
        print(f"wrote {out_path.name} ({cv.w}x{cv.h})")


if __name__ == "__main__":
    main()
