#!/usr/bin/env python3
"""Carbon Medium 1-pass pixel-art generator for c01_desert_camels (6 objects).

Generates 6 Gold-standard 3/4 top-down desert sprites strictly locked to
harness/object-gen-v2/palettes/fable-city.json with binary alpha (0/255)
and zero pure black (#000000 == 0px).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"


def _load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        out[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return out


R = _load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[tuple[int, int, int, int]]] = [
            [CLEAR for _ in range(w)] for _ in range(h)
        ]

    def px(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return CLEAR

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
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.hline(x0, x1, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(rx, 0.001)
                dy = (y - cy) / max(ry, 0.001)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, c)

    def rot_ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        deg: float,
        c: tuple[int, int, int, int],
    ) -> None:
        rad = math.radians(deg)
        ca, sa = math.cos(rad), math.sin(rad)
        pad = max(rx, ry) + 2
        x0 = max(0, int(math.floor(cx - pad)))
        x1 = min(self.w - 1, int(math.ceil(cx + pad)))
        y0 = max(0, int(math.floor(cy - pad)))
        y1 = min(self.h - 1, int(math.ceil(cy + pad)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                ux = (x - cx) * ca + (y - cy) * sa
                uy = -(x - cx) * sa + (y - cy) * ca
                if (ux / rx) ** 2 + (uy / ry) ** 2 <= 1.0:
                    self.px(x, y, c)

    def poly(self, pts: list[tuple[float, float]], c: tuple[int, int, int, int]) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.01
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[i] - 0.5))
                xb = int(math.floor(xs[i + 1] + 0.5))
                self.hline(xa, xb, y, c)

    def outline_non_shadow(
        self,
        shadow_colors: set[tuple[int, int, int, int]],
        dark_top: tuple[int, int, int, int],
        dark_bot: tuple[int, int, int, int],
    ) -> None:
        """Apply crisp 4-connected sel-out inside transparent neighbors without touching ground shadow."""
        to_set: list[tuple[int, int, tuple[int, int, int, int]]] = []
        for y in range(self.h):
            for x in range(self.w):
                cur = self.buf[y][x]
                if cur != CLEAR:
                    continue
                nbs = []
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nb = self.get(x + dx, y + dy)
                    if nb != CLEAR and nb not in shadow_colors:
                        nbs.append((dx, dy, nb))
                if len(nbs) >= 2:
                    c = dark_top if y < self.h // 2 else dark_bot
                    to_set.append((x, y, c))
        for x, y, c in to_set:
            self.px(x, y, c)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.buf for px in row]
        im.putdata(flat)
        im.save(path, "PNG")


def draw_ground_shadow(c: Canvas, cx: float, cy: float, rx: float, ry: float, deg: float = 0.0) -> None:
    c.rot_ellipse(cx, cy, rx, ry, deg, R["pavement"][0])
    c.rot_ellipse(cx + 0.4, cy, max(1.0, rx - 1.2), max(1.0, ry - 0.7), deg, R["asphalt"][0])


def draw_spoked_wheel(
    c: Canvas,
    cx: int,
    cy: int,
    rad: int,
    wood_ramp: list[tuple[int, int, int, int]],
) -> None:
    """3/4 spoked wooden wheel with 2px dark iron tire thickness on bottom-right."""
    kuro = R["kuro"]
    # Outer 3D iron rim thickness (shifted +1,+1 for 3/4 rim depth)
    c.ellipse(cx + 0.7, cy + 0.6, rad + 0.3, rad + 0.2, kuro[0])
    c.ellipse(cx, cy, rad + 0.2, rad + 0.1, kuro[2])
    c.ellipse(cx - 0.3, cy - 0.3, rad - 0.6, rad - 0.6, wood_ramp[4])
    # Dark interior well between spokes
    if rad >= 4:
        c.ellipse(cx, cy, rad - 1.5, rad - 1.5, kuro[0])
        # Spokes (4 axes = 8 spokes)
        for dx, dy, shade in (
            (-1, 0, 4), (1, 0, 3), (0, -1, 5), (0, 1, 2),
            (-1, -1, 4), (1, -1, 3), (-1, 1, 3), (1, 1, 2),
        ):
            for step in range(1, rad - 1):
                sx = round(cx + dx * step * (0.75 if dx and dy else 1.0))
                sy = round(cy + dy * step * (0.75 if dx and dy else 1.0))
                c.px(sx, sy, wood_ramp[shade])
    else:
        c.ellipse(cx, cy, rad - 1.2, rad - 1.2, kuro[1])
        c.hline(cx - (rad - 1), cx + (rad - 1), cy, wood_ramp[4])
        c.vline(cx, cy - (rad - 1), cy + (rad - 1), wood_ramp[3])
    # Sunlit top-left iron rim highlight
    for x in range(cx - rad + 1, cx + 1):
        y_top = round(cy - math.sqrt(max(0.0, (rad) ** 2 - (x - cx) ** 2)))
        c.px(x, y_top, kuro[4])
    # Protruding brass/wood axle hub
    c.px(cx, cy, R["yellow"][4])
    c.px(cx + 1, cy, R["yellow"][2])
    c.px(cx, cy + 1, R["yellow"][1])


# ---------------------------------------------------------------------------
# 1. de-ogv2-camel.png (32x32) — Standing camel in true 3/4 front-right view
# ---------------------------------------------------------------------------
def gen_camel() -> None:
    c = Canvas(32, 32)
    fur = R["cedar"]       # 0..6 warm sandy camel fur
    dw = R["darkwood"]     # 0..5 hooves, nostril, eye
    red = R["red"]         # 0..5 crimson blanket
    mp = R["maple"]        # 0..5 deep crimson skirt
    yel = R["yellow"]      # 0..5 gold trim & tassels
    crm = R["cream"]       # 0..6 sunlit wool & highlight

    # Opaque 3/4 bottom-right ground shadow spanning staggered diagonal stance
    draw_ground_shadow(c, 16.5, 28.0, 10.5, 2.4, 8.0)
    draw_ground_shadow(c, 11.0, 26.8, 5.5, 1.8, 5.0)

    # Far-left hind leg (further in 3/4 depth)
    c.line(6, 17, 6, 25, fur[0])
    c.line(7, 17, 7, 25, fur[2])
    c.line(8, 17, 8, 24, fur[1])
    c.px(6, 21, fur[2])  # hock
    c.hline(6, 8, 25, dw[1])  # cloven foot

    # Far-right front leg (further in 3/4 depth)
    c.line(21, 18, 21, 26, fur[1])
    c.line(22, 18, 22, 26, fur[2])
    c.line(23, 18, 23, 26, fur[0])
    c.px(22, 22, fur[3])  # knee pad
    c.hline(21, 23, 27, dw[1])

    # Tufted camel tail at back-left (x=3..5, y=12..19)
    c.line(5, 12, 4, 16, fur[3])
    c.line(6, 12, 5, 16, fur[1])
    c.px(4, 17, dw[3])
    c.px(3, 18, dw[2])
    c.px(4, 18, dw[1])
    c.px(3, 19, dw[0])

    # Main 3/4 diagonal torso & hump (angled NW rump -> SE chest)
    c.rot_ellipse(14.0, 14.8, 8.8, 4.8, 14.0, fur[0])   # material-tinted silhouette shell
    c.rot_ellipse(14.0, 14.6, 7.9, 4.0, 14.0, fur[3])   # mid sandy coat
    c.rot_ellipse(13.2, 13.4, 6.8, 3.0, 14.0, fur[5])   # sunlit upper torso
    # Broad muscular 3/4 chest facing SE
    c.ellipse(19.2, 16.0, 4.2, 3.8, fur[0])
    c.ellipse(19.0, 15.8, 3.4, 3.0, fur[3])
    c.ellipse(18.3, 14.8, 2.4, 2.0, fur[5])
    # Shaggy chest tuft
    c.px(21, 17, fur[4])
    c.px(22, 16, fur[5])
    c.px(21, 18, fur[2])
    # Hump volume rising on upper back
    c.ellipse(13.5, 10.2, 5.2, 4.2, fur[0])
    c.ellipse(13.5, 10.2, 4.4, 3.5, fur[4])
    c.ellipse(12.8, 9.2, 3.2, 2.3, fur[6])

    # Sunlit sandy rump top plane behind saddle (NW)
    c.ellipse(8.2, 12.2, 2.8, 2.0, fur[5])
    c.hline(7, 9, 11, fur[6])

    # --- ORNATE CRIMSON & GOLD WOVEN SADDLE BLANKET (broad 3/4 top + near skirt) ---
    # 1) Top surface of blanket draped across wide hump/back (y=6..13, x=8..19)
    c.poly([(8, 9), (13, 6), (19, 8), (19, 13), (13, 14), (8, 13)], mp[0])
    c.poly([(9, 9), (13, 7), (18, 8), (18, 12), (13, 13), (9, 12)], red[3])
    # Sunlit NW crown of blanket
    c.poly([(9, 9), (13, 7), (17, 8), (16, 10), (10, 10)], red[4])
    # Gold woven diamond medallion right on the top surface!
    c.hline(12, 15, 8, yel[4])
    c.hline(11, 16, 9, yel[4])
    c.hline(12, 15, 10, yel[3])
    c.px(13, 8, yel[5])
    c.px(13, 9, crm[6])
    c.px(14, 9, crm[5])
    c.px(14, 10, yel[4])
    # Gold top border trim along NW & NE edges of blanket
    c.line(9, 8, 13, 6, yel[4])
    c.line(14, 6, 18, 8, yel[3])
    # Wooden saddle pommel (front-right) & cantle (back-left)
    c.vline(8, 7, 9, R["floorwood"][4])
    c.px(8, 7, yel[5])
    c.vline(18, 7, 9, R["floorwood"][4])
    c.px(18, 7, yel[5])

    # 2) Near-side hanging woven blanket skirt (y=13..18, x=9..17)
    c.rect(9, 13, 17, 17, mp[2])
    c.hline(9, 17, 13, red[2])  # fold rollover ridge separating top plane from vertical skirt
    # Woven crimson/gold geometric band on vertical skirt
    for x in range(9, 18):
        c.px(x, 15, yel[4] if x % 2 == 0 else mp[1])
        c.px(x, 16, yel[3] if x % 2 == 1 else red[2])
    c.hline(9, 17, 17, mp[0])
    # Hanging gold & crimson tassels along bottom of skirt
    for tx in (9, 11, 13, 15, 17):
        c.px(tx, 18, yel[4] if tx % 4 == 1 else red[3])
    # Leather cinch strap & brass buckle under belly
    c.vline(15, 18, 19, dw[1])
    c.px(15, 17, yel[4])

    # Near hind leg (foreground left, staggered lower to y=28)
    c.poly([(9, 16), (12, 16), (11, 21), (9, 21)], fur[4])
    c.px(9, 17, fur[5])
    c.vline(9, 17, 27, fur[0])
    c.vline(10, 18, 27, fur[4])
    c.vline(11, 18, 27, fur[2])
    c.vline(12, 17, 21, fur[0])
    c.px(10, 22, fur[5])  # sunlit hock/shin
    c.hline(10, 12, 27, fur[3])
    c.hline(9, 12, 28, dw[1])  # wide 2-toed camel foot

    # Near front leg (foreground right, staggered lowest to y=29)
    c.poly([(16, 17), (19, 17), (18, 22), (16, 22)], fur[4])
    c.vline(16, 18, 28, fur[0])
    c.vline(17, 18, 28, fur[4])
    c.vline(18, 18, 28, fur[2])
    c.vline(19, 18, 23, fur[0])
    c.px(17, 19, fur[5])
    c.px(17, 23, fur[5])  # knobby camel knee
    c.px(18, 23, fur[3])
    c.hline(17, 19, 28, fur[3])
    c.hline(16, 19, 29, dw[1])

    # --- J-CURVED NECK & 3/4 FRONT-RIGHT HEAD ---
    # Neck curving from SE chest (20,16) up to head (23,6)
    c.poly([(19, 15), (22, 17), (25, 12), (25, 6), (22, 6), (20, 11)], fur[0])
    c.poly([(20, 15), (22, 16), (24, 12), (24, 7), (22, 7), (21, 11)], fur[3])
    # Sunlit left-top crest of neck
    c.line(20, 14, 22, 7, fur[5])
    c.line(21, 12, 22, 8, fur[6])
    # Shaggy throat mane along lower-right curve
    for ny in (10, 12, 14):
        c.px(25, ny, fur[2])
        c.px(24, ny + 1, fur[1])

    # 3/4 Camel Head (x=21..29, y=2..9) — turned slightly toward viewer!
    # Far ear (right-back) & near ear (left-front)
    c.rect(25, 2, 26, 3, fur[0])
    c.px(25, 3, fur[4])
    c.rect(21, 2, 22, 4, fur[0])
    c.px(21, 3, fur[5])
    c.px(22, 3, fur[2])

    # Cranium & 3/4 snout
    c.poly([(21, 4), (26, 3), (29, 6), (29, 8), (25, 9), (21, 7)], fur[0])
    c.poly([(22, 4), (26, 4), (28, 6), (28, 8), (25, 8), (22, 7)], fur[4])
    # Sunlit broad forehead & nose bridge (top plane of head!)
    c.hline(22, 25, 4, crm[5])
    c.hline(23, 27, 5, fur[6])
    c.px(27, 6, fur[5])
    # Heavy camel brow + near eye & far eye hint
    c.px(23, 5, dw[0])   # near eye
    c.px(23, 4, fur[6])  # sunlit brow ridge
    c.px(27, 5, dw[1])   # far eye hint on 3/4 cheek edge
    # Nostril & split lip at tip of snout
    c.px(28, 6, dw[1])
    c.px(28, 8, dw[2])
    c.px(27, 8, fur[2])

    # Ornate crimson & brass bridle + draped leather rein
    c.line(22, 6, 25, 8, red[3])     # cheek strap
    c.line(25, 7, 27, 5, red[3])     # noseband across 3/4 snout
    c.px(25, 7, yel[4])              # brass bridle ring
    c.px(22, 5, yel[4])              # brow stud
    # Rein looping from bridle ring (25,8) to saddle pommel (18,8)
    c.line(24, 9, 21, 10, dw[2])
    c.line(21, 10, 18, 8, dw[2])

    c.save(OUT_DIR / "de-ogv2-camel.png")


# ---------------------------------------------------------------------------
# 2. de-ogv2-camel-1.png (32x32) — Pack camel in 3/4 front-left view
# ---------------------------------------------------------------------------
def gen_camel_1() -> None:
    c = Canvas(32, 32)
    fur = R["cha"]         # 0..7 golden-tan camel coat variant
    dw = R["darkwood"]
    teal = R["teal"]       # 0..5 woven teal saddlebags
    navy = R["navy"]       # 0..5 indigo trim & cloth
    yel = R["yellow"]      # 0..5 brass buckles & studs
    aka = R["aka"]         # 0..7 rolled desert rug
    crm = R["cream"]       # 0..6 sunlit wool & rug spiral

    # Opaque ground shadow (bottom-right offset for top-left sun)
    draw_ground_shadow(c, 18.0, 28.0, 10.5, 2.4, -8.0)
    draw_ground_shadow(c, 22.5, 26.8, 5.2, 1.8, -5.0)

    # Far front leg (x=8..10, y=18..27)
    c.vline(8, 18, 26, fur[0])
    c.vline(9, 18, 26, fur[3])
    c.vline(10, 18, 26, fur[1])
    c.px(9, 22, fur[4])
    c.hline(8, 10, 27, dw[1])

    # Far hind leg (x=24..26, y=17..26)
    c.vline(24, 17, 25, fur[1])
    c.vline(25, 17, 25, fur[3])
    c.vline(26, 17, 25, fur[0])
    c.hline(24, 26, 26, dw[1])

    # Tail at back-right (x=27..29, y=12..19)
    c.line(26, 12, 28, 16, fur[4])
    c.line(27, 12, 29, 16, fur[1])
    c.px(28, 17, dw[3])
    c.px(28, 18, dw[1])
    c.px(29, 18, dw[0])

    # Main 3/4 torso (angled NE rump -> SW chest)
    c.rot_ellipse(18.0, 14.8, 8.8, 4.8, -14.0, fur[0])
    c.rot_ellipse(18.0, 14.6, 7.9, 4.0, -14.0, fur[4])
    c.rot_ellipse(17.4, 13.3, 6.6, 2.8, -14.0, fur[6])
    # SW chest facing 3/4 front-left
    c.ellipse(12.6, 16.0, 4.0, 3.7, fur[0])
    c.ellipse(12.6, 15.8, 3.2, 2.9, fur[4])
    c.ellipse(11.8, 14.7, 2.2, 1.9, fur[6])
    # Sunlit rump top behind packs
    c.ellipse(24.0, 12.2, 2.6, 1.9, fur[5])
    c.hline(23, 25, 11, fur[6])

    # --- TWIN WOVEN SADDLEBAGS + ROLLED DESERT RUG ON TOP ---
    # 1) Far-side teal saddlebag top peeking out on upper-left/NW of hump (y=6..10, x=13..22)
    c.poly([(13, 8), (16, 6), (22, 6), (23, 9), (13, 10)], teal[0])
    c.poly([(14, 8), (16, 7), (21, 7), (22, 9), (14, 9)], teal[4])
    c.hline(16, 20, 7, teal[5])  # bright sunlit far pack lid
    c.px(18, 8, yel[4])          # far brass clasp

    # 2) Indigo saddle cloth draped over wide back (x=11..24, y=9..14)
    c.poly([(11, 10), (23, 9), (25, 13), (12, 14)], navy[0])
    c.poly([(12, 10), (23, 10), (24, 13), (12, 13)], navy[3])
    c.hline(13, 21, 10, navy[4])

    # 3) Rolled desert rug strapped lengthwise across crown of hump (x=12..23, y=6..11)
    c.poly([(12, 8), (21, 6), (23, 8), (22, 10), (13, 11)], aka[0])
    # Sunlit cylindrical top of rolled rug with terracotta/cream stripes
    for rx in range(14, 23):
        stripe_top = crm[5] if (rx % 3 == 0) else aka[6]
        stripe_mid = crm[3] if (rx % 3 == 0) else aka[4]
        ry_shift = -1 if rx >= 18 else 0
        c.px(rx, 7 + ry_shift, stripe_top)
        c.px(rx, 8 + ry_shift, stripe_mid)
        c.px(rx, 9 + ry_shift, aka[2])
    # Spiral end-cap of rolled rug facing front-left at (12..14, 7..10)
    c.rect(12, 8, 14, 10, crm[5])
    c.px(13, 9, aka[2])
    c.px(12, 10, crm[3])
    # Twin leather cinch straps + brass buckles over rug
    for sx in (16, 20):
        sy = 7 if sx == 16 else 6
        c.vline(sx, sy, sy + 3, dw[1])
        c.px(sx, sy + 1, yel[4])

    # 4) Near-side bulging woven saddlebag (x=14..25, y=11..19)
    # Outer material-tinted frame
    c.poly([(14, 12), (24, 11), (25, 14), (25, 18), (23, 19), (15, 19), (14, 17)], navy[0])
    # Clear 3/4 top lid plane of near saddlebag (y=11..14) — sunlit teal & indigo border!
    c.poly([(15, 12), (23, 11), (24, 13), (15, 14)], teal[4])
    c.hline(16, 22, 12, teal[5])
    c.hline(15, 24, 14, navy[2])  # lid overhang lip
    # Vertical woven front/side face of near bag (y=15..18)
    c.rect(15, 15, 24, 18, teal[2])
    for bx in range(15, 25):
        c.px(bx, 16, teal[4] if bx % 2 == 0 else navy[2])
        c.px(bx, 17, yel[3] if bx % 3 == 1 else teal[1])
    c.hline(15, 24, 18, teal[1])
    # Central leather strap & brass buckle on near bag
    c.vline(19, 13, 18, dw[2])
    c.px(19, 15, yel[5])
    c.px(20, 15, yel[3])

    # Near front leg (foreground left, y=18..29)
    c.poly([(12, 17), (15, 17), (14, 22), (12, 22)], fur[5])
    c.vline(12, 18, 28, fur[0])
    c.vline(13, 18, 28, fur[5])
    c.vline(14, 18, 28, fur[3])
    c.vline(15, 18, 22, fur[0])
    c.px(13, 23, fur[6])  # sunlit knee
    c.hline(12, 14, 28, fur[4])
    c.hline(12, 15, 29, dw[1])

    # Near hind leg (foreground right, y=18..28)
    c.poly([(20, 18), (23, 18), (22, 22), (20, 22)], fur[4])
    c.vline(20, 19, 27, fur[0])
    c.vline(21, 19, 27, fur[5])
    c.vline(22, 19, 27, fur[3])
    c.vline(23, 19, 22, fur[0])
    c.hline(20, 22, 27, fur[4])
    c.hline(20, 23, 28, dw[1])

    # --- NECK & 3/4 FRONT-LEFT HEAD (x=2..12, y=2..17) ---
    c.poly([(12, 15), (9, 17), (6, 12), (7, 6), (10, 6), (11, 11)], fur[0])
    c.poly([(11, 15), (9, 16), (7, 12), (8, 7), (9, 7), (10, 11)], fur[4])
    # Sunlit NW/left front of neck!
    c.line(7, 12, 7, 7, fur[6])
    c.line(8, 13, 8, 8, fur[7])

    # Far ear (5..6, 2..3) & near ear (9..10, 2..4)
    c.rect(5, 2, 6, 3, fur[0])
    c.px(6, 3, fur[5])
    c.rect(9, 2, 10, 4, fur[0])
    c.px(9, 3, fur[6])
    c.px(10, 3, fur[3])

    # 3/4 Front-left head & snout (x=2..10, y=3..9)
    c.poly([(10, 4), (5, 3), (2, 6), (2, 8), (6, 9), (10, 7)], fur[0])
    c.poly([(9, 4), (5, 4), (3, 6), (3, 8), (6, 8), (9, 7)], fur[5])
    # Broad sunlit crown & nose bridge
    c.hline(5, 9, 4, crm[5])
    c.hline(4, 8, 5, fur[7])
    c.px(7, 5, dw[0])    # near eye
    c.px(4, 5, dw[1])    # far eye hint
    c.px(3, 6, dw[1])    # nostril
    c.px(3, 8, dw[2])    # lip
    # Teal & brass halter + lead strap back to pack
    c.line(4, 5, 6, 7, teal[3])
    c.line(6, 7, 9, 6, teal[3])
    c.px(6, 7, yel[4])
    c.line(7, 9, 12, 11, dw[2])

    c.save(OUT_DIR / "de-ogv2-camel-1.png")


# ---------------------------------------------------------------------------
# 3. de-ogv2-camel-rest.png (32x32) — Resting/kneeling camel in 3/4 top-down
# ---------------------------------------------------------------------------
def gen_camel_rest() -> None:
    c = Canvas(32, 32)
    fur = R["cedar"]
    dw = R["darkwood"]
    mp = R["maple"]
    red = R["red"]
    yel = R["yellow"]
    crm = R["cream"]
    teal = R["teal"]

    # Wide opaque ground shadow beneath kneeling body (shifted bottom-right)
    draw_ground_shadow(c, 16.5, 26.2, 11.8, 3.8, 6.0)

    # Resting tail tucked on sand at back-left (x=3..6, y=18..23)
    c.line(6, 18, 4, 21, fur[3])
    c.line(5, 19, 3, 22, fur[1])
    c.px(3, 22, dw[2])
    c.px(4, 23, dw[1])

    # Plump 3/4 kneeling body mass (x=5..24, y=12..26)
    c.rot_ellipse(14.5, 19.2, 9.8, 6.0, 10.0, fur[0])
    c.rot_ellipse(14.4, 19.0, 8.9, 5.1, 10.0, fur[3])
    c.rot_ellipse(13.5, 17.5, 7.6, 3.9, 10.0, fur[5])

    # Far folded front knee peeking at front-right (x=22..26, y=21..25)
    c.ellipse(24.0, 23.2, 2.4, 1.8, fur[0])
    c.ellipse(23.8, 23.0, 1.7, 1.1, fur[3])

    # Folded hind leg & haunch tucked visibly under near-left side (x=5..14, y=20..27)
    c.poly([(5, 21), (12, 20), (14, 25), (13, 27), (6, 26), (5, 24)], fur[0])
    c.poly([(6, 21), (11, 21), (13, 25), (7, 25), (6, 24)], fur[4])
    c.hline(7, 11, 21, fur[5])   # sunlit upper thigh ridge
    c.hline(7, 12, 25, fur[2])   # folded lower shin resting on ground
    c.hline(12, 14, 26, dw[1])   # tucked hind hoof

    # Folded near front leg & knee tucked under chest (x=15..24, y=22..28)
    c.poly([(15, 23), (22, 22), (24, 25), (22, 28), (16, 27)], fur[0])
    c.poly([(16, 23), (21, 23), (23, 25), (21, 27), (17, 26)], fur[4])
    c.hline(17, 21, 23, fur[5])  # sunlit bent knee top
    c.px(22, 24, fur[5])         # calloused knee pad
    c.hline(16, 18, 26, dw[1])   # tucked front foot under elbow

    # --- BROAD UPPER BACK & DECORATED BURGUNDY/GOLD CARPET SADDLE FROM ABOVE ---
    # Hump dome rising at center (x=9..19, y=8..16)
    c.ellipse(14.0, 12.2, 5.4, 4.2, mp[0])
    # Wide 3/4 carpet saddle top surface (9px tall top plane: y=8..17, x=8..20!)
    c.poly([(8, 11), (13, 8), (20, 10), (20, 16), (14, 18), (8, 16)], mp[0])
    c.poly([(9, 11), (13, 9), (19, 10), (19, 16), (14, 17), (9, 15)], mp[3])
    # Sunlit NW half of carpet top surface
    c.poly([(9, 11), (13, 9), (18, 10), (16, 13), (10, 13)], red[3])
    # Gold border around the top face of the carpet!
    c.line(9, 11, 13, 9, yel[4])
    c.line(14, 9, 19, 10, yel[4])
    c.line(9, 15, 14, 17, yel[3])
    c.line(14, 17, 19, 16, yel[3])
    # Ornate Persian medallion clearly visible on the flat/domed top surface!
    c.hline(12, 16, 11, yel[4])
    c.hline(11, 17, 12, yel[5])
    c.hline(11, 17, 13, yel[4])
    c.hline(12, 16, 14, yel[3])
    c.rect(13, 12, 15, 13, crm[5])
    c.px(14, 12, teal[3])        # turquoise centerpiece jewel on top plane!
    # Wooden saddle arches fore & aft with brass finials
    c.vline(8, 9, 11, R["floorwood"][4])
    c.px(8, 9, yel[5])
    c.vline(19, 9, 11, R["floorwood"][4])
    c.px(19, 9, yel[5])

    # Hanging burgundy & gold carpet skirt on near flank (y=17..22, x=9..18)
    c.poly([(9, 16), (14, 18), (18, 17), (18, 20), (14, 21), (9, 20)], mp[2])
    for x in range(9, 19):
        c.px(x, 19, yel[4] if x % 2 == 0 else mp[1])
        c.px(x, 20, mp[0])
    for tx in (10, 12, 14, 16, 18):
        c.px(tx, 21, yel[3])

    # --- RAISED HEAD TURNED SLIGHTLY TOWARD CAMERA (x=19..29, y=3..19) ---
    # S-curved neck rising from chest (19..23, 18) up to (22..25, 9)
    c.poly([(19, 17), (23, 19), (25, 14), (25, 8), (22, 8), (20, 13)], fur[0])
    c.poly([(20, 17), (22, 18), (24, 14), (24, 9), (22, 9), (21, 13)], fur[4])
    c.line(20, 16, 22, 9, fur[6])  # sunlit left neck crest

    # Both rounded ears visible as head turns toward camera!
    c.rect(20, 3, 21, 5, fur[0])
    c.px(20, 4, fur[5])
    c.rect(26, 3, 27, 5, fur[0])
    c.px(26, 4, fur[4])

    # 3/4 Front-facing head (x=20..28, y=4..10)
    c.poly([(20, 5), (27, 4), (28, 7), (27, 10), (23, 10), (20, 8)], fur[0])
    c.poly([(21, 5), (26, 5), (27, 7), (26, 9), (23, 9), (21, 8)], fur[4])
    # Fluffy sunlit crown tuft
    c.hline(22, 25, 4, crm[5])
    c.hline(22, 26, 5, fur[6])
    # Both eyes visible in 3/4 front turn!
    c.px(22, 6, dw[0])   # near-left eye
    c.px(26, 6, dw[0])   # right eye
    c.px(22, 5, fur[6])  # calm brow
    c.px(26, 5, fur[5])
    # Snout turned slightly right-forward
    c.hline(24, 26, 6, fur[6])
    c.hline(24, 27, 7, fur[5])
    c.px(25, 8, dw[1])   # nostrils/mouth cleft
    c.px(26, 8, dw[2])
    # Burgundy & gold halter + dangling chin tassel
    c.hline(21, 26, 7, mp[3])
    c.px(23, 7, yel[4])
    c.px(24, 10, red[3])
    c.px(24, 11, yel[4])

    c.save(OUT_DIR / "de-ogv2-camel-rest.png")


# ---------------------------------------------------------------------------
# 4. de-ogv2-cart-camel-1.png (48x32) — Merchant cart harnessed to camel (3/4)
# ---------------------------------------------------------------------------
def gen_cart_camel_1() -> None:
    c = Canvas(48, 32)
    wd = R["wood"]         # 0..6 timber
    fw = R["floorwood"]    # 0..5 warm sunlit timber
    dw = R["darkwood"]     # 0..5 dark beams/hooves
    fur = R["cedar"]       # 0..6 draft camel coat
    st = R["straw"]        # 0..5 burlap sacks
    crm = R["cream"]       # 0..6 canvas/awning
    brk = R["brick"]       # 0..6 terracotta amphora
    teal = R["teal"]       # 0..5 glazed jar & harness pad
    red = R["red"]         # 0..5 spices & awning stripes
    org = R["orange"]      # 0..5 saffron spice
    yel = R["yellow"]      # 0..5 brass & gold
    blu = R["blue"]        # 0..5 blue awning stripe

    # Continuous bottom-right ground shadow under cart, shafts, and camel
    draw_ground_shadow(c, 14.5, 28.0, 11.5, 2.5, 3.0)
    draw_ground_shadow(c, 36.5, 28.0, 9.2, 2.3, 6.0)
    c.rot_ellipse(26.0, 27.8, 4.5, 1.5, 0.0, R["pavement"][0])

    # Far cart wheel peeking behind axle (3/4 depth)
    c.ellipse(8.5, 23.5, 3.5, 3.2, R["kuro"][0])
    c.ellipse(8.5, 23.5, 2.5, 2.2, wd[2])
    c.px(8, 24, R["kuro"][1])

    # Far harness shaft (north/back shaft going behind camel's chest)
    c.line(23, 13, 33, 12, dw[1])
    c.line(23, 12, 33, 11, wd[4])

    # --- 3/4 OPEN WOODEN MERCHANT CART (x=2..25, y=5..22) ---
    # Outer cart frame
    c.poly([(3, 6), (23, 5), (25, 15), (25, 21), (2, 21), (2, 14)], dw[0])
    # Open cart bed floor (visible between cargo items — 10px tall top view y=6..15!)
    c.poly([(4, 7), (23, 6), (24, 15), (3, 15)], dw[2])
    # Far/north wooden side rail (sunlit top edge)
    c.line(4, 6, 23, 5, fw[5])
    c.line(4, 7, 23, 6, wd[3])
    # Left angled rear tailgate
    c.poly([(2, 14), (4, 6), (5, 7), (3, 15)], fw[4])

    # Cargo A: Two open burlap spice sacks in rear of bed (x=4..13, y=6..15)
    # Sack 1 (back-left: golden saffron!)
    c.ellipse(6.8, 10.5, 2.8, 3.5, st[1])
    c.ellipse(6.6, 10.3, 2.2, 2.9, st[4])
    c.ellipse(6.5, 8.0, 2.0, 1.3, st[5])     # rolled sack collar seen from above
    c.hline(6, 7, 8, org[4])                 # bright saffron spice pile!
    c.px(6, 7, yel[5])
    # Sack 2 (front-left: crimson sumac/paprika!)
    c.ellipse(10.5, 11.8, 2.8, 3.2, crm[0])
    c.ellipse(10.3, 11.6, 2.2, 2.6, crm[4])
    c.ellipse(10.2, 9.5, 1.9, 1.2, crm[5])   # rolled collar
    c.hline(10, 11, 9, red[4])               # crimson spice mound!
    c.px(10, 10, red[3])

    # Cargo B: Terracotta clay amphorae in center of bed (x=13..20, y=5..15)
    # Tall terracotta amphora (x=13..17, y=5..14)
    c.ellipse(15.2, 10.5, 2.5, 3.5, brk[1])
    c.ellipse(15.0, 10.3, 1.9, 2.9, brk[4])
    c.px(14, 9, brk[6])                      # sunlit ceramic specular
    c.px(14, 10, brk[5])
    # Twin amphora handles
    c.vline(13, 7, 9, brk[4])
    c.vline(17, 7, 9, brk[3])
    # Circular open amphora mouth seen from 3/4 above!
    c.ellipse(15.0, 6.2, 1.8, 1.1, brk[6])
    c.hline(15, 15, 6, brk[0])               # dark interior opening!
    c.px(14, 6, brk[1])

    # Smaller teal-glazed ceramic jar beside it (x=16..20, y=9..15)
    c.ellipse(18.0, 12.2, 2.1, 2.4, teal[0])
    c.ellipse(17.8, 12.0, 1.5, 1.8, teal[3])
    c.px(17, 11, teal[5])
    c.hline(17, 19, 9, teal[4])              # glazed rim
    c.px(18, 10, teal[0])                    # dark jar opening

    # Cargo C: Folded striped merchant awning cloth at front-right of bed (x=19..24, y=6..15)
    c.poly([(19, 7), (23, 6), (24, 11), (24, 15), (20, 15), (19, 11)], crm[0])
    for ax in range(20, 25):
        stripe = red if ax % 3 == 0 else (blu if ax % 3 == 1 else crm)
        top_c = stripe[4] if stripe is not crm else crm[6]
        mid_c = stripe[3] if stripe is not crm else crm[4]
        shd_c = stripe[1] if stripe is not crm else crm[2]
        # Top folded plane (y=7..11)
        c.vline(ax, 7, 10, top_c)
        c.px(ax, 11, mid_c)
        # Draped front vertical fold (y=12..14)
        c.vline(ax, 12, 14, shd_c)

    # Near/South Vertical Wooden Side Wall of Cart (x=2..25, y=15..21)
    c.hline(3, 24, 15, fw[5])                # bright sunlit top rim of near wall
    c.rect(3, 16, 24, 17, wd[4])             # upper timber plank
    c.hline(3, 24, 18, wd[1])                # horizontal plank seam
    c.rect(3, 19, 24, 20, wd[3])             # lower timber plank
    c.hline(2, 25, 21, dw[0])                # bottom beam shadow
    # Vertical corner & side stake posts with iron rivets
    for px_x in (3, 9, 16, 23):
        c.vline(px_x, 15, 21, dw[2])
        c.px(px_x, 16, R["kuro"][5])
        c.px(px_x, 19, R["kuro"][4])

    # Near Spoked Wooden Wheel with 3D iron rim thickness (centered at 15, 24, r=5)
    draw_spoked_wheel(c, 15, 24, 5, fw)

    # --- HARNESSED DRAFT CAMEL IN FRONT (x=28..46, y=3..29, 3/4 front-right) ---
    # Far camel legs
    c.vline(30, 18, 26, fur[1])
    c.vline(31, 18, 26, fur[2])
    c.hline(30, 31, 27, dw[1])
    c.vline(41, 18, 26, fur[1])
    c.vline(42, 18, 26, fur[2])
    c.hline(41, 42, 27, dw[1])

    # Camel tail
    c.line(28, 13, 27, 17, fur[2])
    c.px(27, 18, dw[1])

    # Camel 3/4 diagonal body + hump
    c.rot_ellipse(35.2, 14.8, 6.8, 4.2, 12.0, fur[0])
    c.rot_ellipse(35.2, 14.6, 6.0, 3.4, 12.0, fur[3])
    c.rot_ellipse(34.5, 13.5, 5.0, 2.5, 12.0, fur[5])
    # Hump + 3/4 harness saddle pad seen from above!
    c.ellipse(34.2, 10.5, 4.0, 3.2, teal[0])
    c.poly([(31, 10), (34, 8), (38, 9), (38, 13), (34, 14), (31, 13)], red[3])
    c.poly([(32, 10), (34, 8), (37, 9), (36, 11), (32, 11)], red[4])  # sunlit top plane!
    c.hline(33, 36, 10, yel[4])              # gold woven stripe on top plane
    c.hline(31, 37, 13, teal[3])             # teal border trim
    c.hline(31, 37, 14, yel[3])
    # Wooden draft yoke collar over shoulders
    c.line(36, 9, 38, 16, fw[4])
    c.line(37, 9, 39, 16, wd[2])
    c.px(36, 8, yel[5])

    # Near harness shaft connecting cart front (24,18) to camel draft collar (37,15)
    c.line(24, 18, 37, 15, fw[4])
    c.line(24, 19, 37, 16, wd[1])
    c.px(37, 15, yel[4])                     # brass hitch ring

    # Near camel legs staggered in 3/4 walking stride
    # Near hind leg
    c.vline(32, 18, 27, fur[0])
    c.vline(33, 18, 27, fur[4])
    c.vline(34, 18, 27, fur[2])
    c.hline(32, 34, 28, dw[1])
    # Near front leg
    c.vline(37, 18, 28, fur[0])
    c.vline(38, 18, 28, fur[4])
    c.vline(39, 18, 28, fur[2])
    c.px(38, 23, fur[5])
    c.hline(37, 39, 29, dw[1])

    # Camel neck & 3/4 front-right head (x=39..46, y=3..16)
    c.poly([(38, 15), (41, 16), (43, 12), (43, 7), (40, 7), (39, 11)], fur[0])
    c.poly([(39, 15), (41, 15), (42, 12), (42, 7), (40, 7)], fur[4])
    c.line(39, 13, 40, 8, fur[6])
    # Both ears
    c.px(40, 3, fur[5])
    c.px(40, 4, fur[0])
    c.px(43, 3, fur[4])
    # Head & snout
    c.poly([(40, 4), (44, 4), (46, 6), (46, 8), (43, 9), (40, 7)], fur[0])
    c.poly([(41, 5), (44, 5), (45, 6), (45, 8), (43, 8), (41, 7)], fur[5])
    c.hline(41, 43, 4, crm[5])               # sunlit forehead
    c.px(42, 6, dw[0])                       # near eye
    c.px(45, 6, dw[1])                       # nostril
    # Bridle & leather rein back to cart
    c.line(41, 6, 44, 7, red[3])
    c.px(43, 7, yel[4])
    c.line(42, 9, 36, 11, dw[2])
    c.line(36, 11, 25, 11, dw[2])

    c.save(OUT_DIR / "de-ogv2-cart-camel-1.png")


# ---------------------------------------------------------------------------
# 5. de-ogv2-handcart-1.png (32x16) — Wooden merchant handcart (3/4 top-down)
# ---------------------------------------------------------------------------
def gen_handcart_1() -> None:
    c = Canvas(32, 16)
    wd = R["wood"]
    fw = R["floorwood"]
    dw = R["darkwood"]
    ced = R["cedar"]
    st = R["straw"]
    crm = R["cream"]
    brk = R["brick"]
    teal = R["teal"]

    # Crisp opaque ground shadow (y=13..15)
    draw_ground_shadow(c, 13.5, 14.0, 10.5, 1.6, 0.0)
    c.hline(19, 24, 14, R["asphalt"][0])

    # Far wheel bottom peeking behind tray (x=7..10, y=11..13)
    c.ellipse(8.5, 11.8, 2.0, 1.6, R["kuro"][0])
    c.px(8, 12, wd[2])

    # Front wooden support prop leg (x=20..22, y=10..14)
    c.line(20, 10, 21, 14, dw[1])
    c.line(21, 10, 22, 14, wd[4])
    c.px(21, 14, dw[0])

    # Far handle extending right in 3/4 perspective (higher: y=4..5, x=22..29)
    c.hline(22, 29, 4, fw[4])
    c.hline(22, 29, 5, dw[1])
    c.px(29, 4, ced[5])

    # --- WIDE 3/4 RECTANGULAR TIMBER TRAY (x=2..23, y=1..11) ---
    # Tray outer shell
    c.poly([(3, 1), (22, 1), (23, 8), (23, 11), (2, 11), (2, 7)], dw[0])
    # Open interior tray floor (y=2..8 = 7px = 44% of sprite height!)
    c.poly([(4, 2), (21, 2), (22, 8), (3, 8)], dw[2])
    # Far/north sunlit timber rail & left endboard
    c.hline(4, 21, 1, ced[6])
    c.hline(4, 21, 2, wd[3])
    c.line(2, 7, 3, 2, ced[5])
    c.line(22, 2, 23, 8, wd[4])

    # Cargo 1: Bundled grain sacks seen from above (x=4..14, y=2..8)
    # Upper-left plump grain sack
    c.ellipse(6.8, 4.3, 2.7, 2.2, st[1])
    c.ellipse(6.6, 4.1, 2.1, 1.7, st[4])
    c.hline(5, 8, 3, st[5])                  # sunlit top surface of grain sack
    c.px(9, 4, wd[4])                        # tied sack neck knot
    # Lower-center canvas grain sack with crisscross twine
    c.ellipse(10.8, 5.6, 3.0, 2.2, crm[1])
    c.ellipse(10.6, 5.4, 2.4, 1.7, crm[4])
    c.hline(9, 12, 4, crm[6])                # bright sunlit sack top
    c.line(9, 4, 11, 6, R["cha"][4])         # twine cordage
    c.line(11, 4, 9, 6, R["cha"][4])

    # Cargo 2: Ceramic jars seen from 3/4 above with circular open mouths (x=14..21, y=1..8)
    # Terracotta jar (x=14..18, y=1..7)
    c.ellipse(16.0, 4.6, 2.3, 2.4, brk[1])
    c.ellipse(15.8, 4.4, 1.8, 1.9, brk[4])
    c.px(15, 4, brk[6])                      # sunlit shoulder glint
    c.hline(15, 17, 2, brk[6])               # sunlit circular rim
    c.hline(15, 17, 3, brk[4])
    c.px(16, 2, brk[0])                      # dark open mouth from above!

    # Glazed teal ceramic jar (x=18..21, y=3..8)
    c.ellipse(19.6, 5.8, 1.9, 2.0, teal[0])
    c.ellipse(19.5, 5.6, 1.4, 1.5, teal[3])
    c.hline(19, 20, 3, teal[5])              # sunlit glazed lip
    c.px(19, 4, teal[0])                     # dark jar mouth

    # Near vertical wooden side plank wall (x=2..23, y=8..11)
    c.hline(3, 22, 8, fw[5])                 # sunlit top edge of near side rail
    c.hline(3, 22, 9, wd[4])                 # plank face
    c.hline(3, 22, 10, wd[2])                # shaded lower plank
    c.hline(2, 23, 11, dw[0])
    for px_x in (3, 9, 16, 22):
        c.vline(px_x, 8, 11, dw[2])
        c.px(px_x, 9, R["kuro"][5])

    # Near handle extending right + crossbar (y=8..9, x=23..30)
    c.vline(28, 5, 8, wd[3])                 # wooden crossbar connecting twin handles!
    c.hline(23, 30, 8, fw[5])
    c.hline(23, 30, 9, dw[1])
    c.px(30, 8, ced[6])

    # Spoked wooden wheel on near side (centered at 13, 11, r=3..4 -> y=8..15)
    draw_spoked_wheel(c, 13, 11, 4, fw)

    c.save(OUT_DIR / "de-ogv2-handcart-1.png")


# ---------------------------------------------------------------------------
# 6. de-ogv2-lion-statue.png (32x32) — Carved sandstone guardian lion on plinth
# ---------------------------------------------------------------------------
def gen_lion_statue() -> None:
    c = Canvas(32, 32)
    crm = R["cream"]       # 0..6 sunlit sandstone
    st = R["straw"]        # 0..5 warm weathered ochre sandstone
    soil = R["soil"]       # 0..5 deep carved sandstone crevices & cracks
    stn = R["stone"]       # 0..6 dark shadow outline
    yel = R["yellow"]      # 0..5 warm gold inlay band
    org = R["orange"]      # 0..5 gold shading

    # Stepped bottom-right ground shadow (y=27..31, x=4..30)
    c.poly([(5, 28), (26, 26), (30, 28), (27, 31), (4, 30)], R["pavement"][0])
    c.poly([(6, 29), (26, 27), (29, 28), (26, 30), (5, 30)], R["asphalt"][0])

    # --- STEPPED 3/4 STONE PLINTH (x=3..28, y=18..29) ---
    # Shows wide sunlit top platform (y=18..22) + front face (x=3..23) + 3/4 right bevel (x=23..28)
    # 1) Lower broad step (x=3..28, y=25..29)
    c.poly([(3, 26), (23, 26), (28, 23), (28, 26), (23, 29), (3, 29)], stn[0])
    # Top lip of lower step
    c.hline(4, 23, 26, crm[5])
    c.line(23, 26, 27, 24, crm[3])
    # Front vertical ashlar blocks of lower step (y=27..28)
    c.rect(4, 27, 22, 28, crm[2])
    c.hline(4, 22, 28, st[1])
    for jx in (9, 15, 20):
        c.vline(jx, 27, 28, soil[2])         # carved block seams
    # 3/4 receding right-side bevel of lower step
    c.poly([(23, 27), (27, 25), (27, 26), (23, 28)], soil[2])

    # 2) Upper pedestal block + Warm Gold Inlay Band (x=5..26, y=18..26)
    c.poly([(5, 21), (9, 18), (26, 18), (26, 23), (22, 26), (5, 26)], stn[0])
    # Clear sunlit top bevel/platform of pedestal (y=18..22 = 5px top surface!)
    c.poly([(6, 21), (9, 19), (25, 19), (22, 21)], crm[5])
    c.hline(9, 20, 19, crm[6])               # bright NW sunlit top edge
    c.hline(6, 21, 21, crm[4])               # front bevel of top slab
    # Contact shadow of lion on the pedestal top slab
    c.poly([(8, 20), (22, 20), (21, 21), (9, 21)], st[2])

    # Front vertical face of upper pedestal (x=6..21, y=22..25)
    c.hline(6, 21, 22, crm[3])               # upper cornice
    c.hline(6, 21, 23, st[2])
    # WARM GOLD INLAY BAND wrapping front (y=24) + receding 3/4 right side!
    for gx in range(6, 22):
        if gx % 4 == 1:
            c.px(gx, 24, org[2])             # carved ancient geometric notch
        elif gx < 14:
            c.px(gx, 24, yel[5] if gx % 2 == 0 else yel[4])
        else:
            c.px(gx, 24, yel[3])
    c.line(22, 24, 25, 22, yel[2])           # gold inlay continuing up 3/4 right side!
    c.hline(6, 21, 25, soil[3])
    # 3/4 receding right vertical face of upper pedestal (x=22..25, y=19..25)
    c.poly([(22, 22), (25, 20), (25, 21), (22, 23)], st[1])
    c.line(22, 25, 25, 23, soil[1])

    # Weathered desert fissure crack on front plinth
    c.px(12, 22, soil[1])
    c.px(13, 23, soil[2])
    c.px(13, 25, soil[1])

    # --- CARVED SANDSTONE GUARDIAN LION IN TRUE 3/4 FORWARD-RIGHT POSE ---
    # 1) Far-right front leg & carved stone paw (staggered higher/right: x=20..24, y=14..20)
    c.poly([(20, 14), (23, 14), (24, 19), (24, 20), (20, 20)], soil[0])
    c.rect(21, 15, 22, 18, crm[3])
    c.rect(21, 19, 23, 19, crm[4])           # 3/4 far stone paw on plinth top
    c.px(22, 19, soil[2])                    # carved toe groove

    # 2) Broad sculpted lion back & muscular haunch (NW -> center: x=7..18, y=9..20)
    c.poly([(7, 13), (10, 9), (17, 9), (18, 17), (15, 20), (7, 20), (6, 16)], soil[0])
    c.poly([(8, 13), (10, 10), (16, 10), (17, 17), (14, 19), (8, 19), (7, 16)], crm[3])
    # Broad sunlit dorsal top plane of lion's back (y=10..13)!
    c.poly([(9, 12), (10, 10), (16, 10), (16, 13), (9, 13)], crm[5])
    c.hline(10, 15, 10, crm[6])              # bright sunlit sandstone ridge!
    # Carved muscular haunch & weathered sandstone crack on flank
    c.ellipse(10.5, 16.2, 2.8, 2.5, crm[4])
    c.line(9, 15, 12, 18, st[2])             # carved haunch contour
    c.px(11, 12, soil[2])                    # weathered crack on stone back
    c.px(12, 13, soil[1])
    c.px(12, 14, soil[2])
    c.px(11, 13, crm[6])                     # chipped sunlit lip beside crack

    # Curled stone tail wrapping around near-left base onto plinth (x=6..12, y=16..20)
    c.line(7, 16, 6, 18, soil[0])
    c.hline(7, 11, 19, crm[4])
    c.hline(7, 11, 20, soil[1])
    c.px(11, 19, crm[5])                     # sculpted tail tuft

    # 3) Near-left front leg & bold carved stone paw (foreground: x=14..18, y=14..21)
    c.poly([(14, 14), (18, 14), (18, 19), (19, 21), (14, 21)], soil[0])
    c.rect(15, 15, 17, 19, crm[4])
    c.vline(15, 15, 19, crm[5])              # sunlit front-left shin
    c.rect(15, 19, 18, 20, crm[5])           # wide sculpted guardian paw
    c.px(16, 20, soil[2])                    # carved paw toe grooves
    c.px(18, 20, soil[2])

    # 4) Regal puffed chest + Carved Gold Inlay Collar (x=15..23, y=11..16)
    c.ellipse(19.0, 13.8, 4.0, 2.8, soil[0])
    c.ellipse(18.8, 13.6, 3.2, 2.1, crm[4])
    c.hline(16, 19, 12, crm[5])
    # Warm gold inlay collar/pectoral band across guardian chest!
    c.hline(16, 21, 13, yel[4])
    c.hline(16, 21, 14, org[2])
    c.px(17, 13, yel[5])
    c.px(19, 13, R["red"][3])                # carved carnelian/solar boss in collar
    c.px(19, 14, yel[5])

    # 5) Voluminous Sculpted Mane & 3/4 Forward-Right Lion Head (x=12..25, y=2..13)
    # Outer sculpted mane silhouette framing BOTH sides of face
    c.ellipse(18.2, 7.5, 6.2, 5.5, soil[0])
    c.ellipse(18.0, 7.4, 5.4, 4.7, st[3])
    # Sunlit top-left & crown mane tiers (carved sandstone curls!)
    c.ellipse(16.8, 5.8, 4.2, 3.4, crm[5])
    c.hline(15, 20, 3, crm[6])               # bright sunlit top plane of mane!
    c.hline(14, 18, 4, crm[6])
    # Carved horizontal/radial mane curl grooves on left side
    for my in (5, 7, 9, 11):
        c.line(13, my, 15, my + 1, soil[2])
        c.px(14, my - 1, crm[5])
    # Shaded right mane curls framing far side of face (proving 3/4 front-right angle!)
    c.vline(23, 5, 10, st[2])
    c.px(23, 6, soil[2])
    c.px(23, 8, soil[2])

    # Two rounded carved stone ears peeking out of mane crown
    c.rect(14, 2, 16, 3, soil[0])
    c.px(15, 3, crm[6])                      # sunlit near ear
    c.rect(21, 2, 23, 4, soil[0])
    c.px(22, 3, crm[4])                      # far-right ear

    # 3/4 Forward-Right Carved Lion Face (x=16..23, y=4..11)
    c.poly([(16, 5), (22, 5), (23, 8), (22, 11), (17, 11), (16, 8)], soil[1])
    c.poly([(17, 5), (22, 5), (22, 10), (17, 10)], crm[4])
    # Heavy sunlit guardian brow ridge
    c.hline(17, 22, 5, crm[6])
    c.px(20, 5, st[3])                       # central brow furrow
    # Two recessed carved eyes looking 3/4 forward-right!
    c.px(18, 6, soil[0])                     # near eye
    c.px(17, 6, crm[5])
    c.px(22, 6, soil[0])                     # far eye
    # Broad sunlit nose bridge & leonine muzzle
    c.vline(20, 6, 8, crm[6])
    c.vline(21, 6, 8, crm[5])
    c.hline(20, 21, 8, soil[2])              # carved triangular lion nose tip
    # Sculpted jowls & stern guardian mouth + chin beard
    c.hline(18, 19, 8, crm[5])               # sunlit near whisker pad
    c.px(22, 8, crm[3])                      # far whisker pad
    c.hline(18, 22, 9, soil[1])              # stern carved mouth line
    c.px(18, 9, crm[6])                      # carved stone fang glint!
    c.px(22, 9, crm[5])                      # far stone fang glint!
    c.hline(18, 21, 10, crm[4])              # carved chin
    c.hline(18, 20, 11, crm[3])              # sculpted beard tuft

    c.save(OUT_DIR / "de-ogv2-lion-statue.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    gen_camel()
    gen_camel_1()
    gen_camel_rest()
    gen_cart_camel_1()
    gen_handcart_1()
    gen_lion_statue()
    print(f"Generated 6 sprites into {OUT_DIR}")


if __name__ == "__main__":
    main()
