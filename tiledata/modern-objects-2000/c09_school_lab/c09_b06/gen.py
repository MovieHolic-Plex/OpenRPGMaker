#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000:
Batch c09_b06 - 음악실·미술실·공예실 10종 (Music, Art & Craft Studio)

Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, pv=0, av=0, #000000=0px)
Perspective: Strict Form-Class A/B/C physical-depth 3/4 top-down orthographic projection.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            h = hx.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black found in palette: {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def set_under(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, c)

    def vline(x_self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            x_self.set(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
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

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def ellipse_fill(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        c: tuple[int, int, int, int],
        under: bool = False,
    ) -> None:
        x_min = int(math.floor(cx - rx - 1))
        x_max = int(math.ceil(cx + rx + 1))
        y_min = int(math.floor(cy - ry - 1))
        y_max = int(math.ceil(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / max(rx, 0.001)
                ny = (y - cy) / max(ry, 0.001)
                if nx * nx + ny * ny <= 1.0:
                    if under:
                        self.set_under(x, y, c)
                    else:
                        self.set(x, y, c)

    def shadow_rect(self, x0: int, y0: int, x1: int, y1: int) -> None:
        sh = R["pavement"][0]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x in (x0, x1)) and (y in (y0, y1)):
                    continue
                self.set_under(x, y, sh)

    def verify_and_save(self, path: Path) -> None:
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"Alpha violation at ({x},{y}) in {path.name}: {a}"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"Pure black at ({x},{y}) in {path.name}"
                    assert (r, g, b) in ALLOWED_RGB, f"Palette violation at ({x},{y}) in {path.name}: {(r,g,b)}"
        self.img.save(path, format="PNG")


# ---------------------------------------------------------------------------
# 1. mo2k-c09-grand-piano-mus (48x48, Class A)
# Glossy dark-charcoal grand piano with propped open lid showing golden harp
# strings, crisp ivory keys, and bench
# ---------------------------------------------------------------------------
def gen_grand_piano() -> Canvas:
    c = Canvas(48, 48)
    K = R["kuro"]      # 0..7 glossy charcoal/ebony
    Y = R["yellow"]    # 0..5 brass/gold harp
    W = R["white"]     # 0..6 ivory keys
    CR = R["cream"]    # 0..6 sheet music
    RD = R["red"]      # 0..5 crimson felt

    # Ground shadows (top-left light -> bottom-right offset)
    c.ellipse_fill(24, 35, 19, 6, R["pavement"][0], under=True)
    c.shadow_rect(14, 42, 35, 46)

    # Grand piano curved tail footprint (strictly vertical left spine x=5, S-curve bight on right)
    # Fully encloses the golden cast-iron harp inside a 2px glossy charcoal rim!
    def right_bight(y: int) -> int:
        if y <= 10:
            return 30
        if y == 11:
            return 33
        if y == 12:
            return 35
        if y <= 15:
            return 36
        if y == 16:
            return 37
        if y == 17:
            return 38
        if y == 18:
            return 40
        return 41

    # Rear leg (under tail) & left/right front turned legs
    for lx, ly0, ly1 in [(14, 27, 34), (7, 30, 39), (39, 30, 39)]:
        c.rect(lx, ly0, lx + 2, ly1, K[1])
        c.vline(lx, ly0, ly1 - 1, K[3])
        c.vline(lx + 2, ly0, ly1 - 1, K[0])
        # Brass caster wheel cup
        c.hline(lx, lx + 2, ly1, Y[2])
        c.set(lx + 1, ly1, Y[4])

    # Central pedal lyre assembly (x=21..26, y=31..38)
    c.vline(22, 31, 36, K[1])
    c.vline(25, 31, 36, K[0])
    c.hline(21, 26, 36, K[2])
    c.set(21, 37, Y[3])
    c.set(23, 37, Y[4])
    c.set(26, 37, Y[3])

    # Soundboard outer rim & golden cast-iron harp interior (y=10..23)
    for y in range(10, 24):
        rx = right_bight(y)
        lx = 6 if y == 10 else 5
        # Outer glossy charcoal case wall (2px thick rim so gold harp sits cleanly inside!)
        c.hline(lx, rx, y, K[1])
        c.set(lx, y, K[0])
        c.set(rx, y, K[0])
        c.set(rx - 1, y, K[2])
        if y >= 11 and rx - lx >= 6:
            hx0, hx1 = lx + 2, rx - 2
            c.hline(hx0, hx1, y, Y[2])
            if y % 2 == 0:
                c.hline(hx0 + 1, hx1 - 1, y, Y[3])

    # Crimson damper felt ribbon & copper-gold harp strings strictly inside rim
    c.hline(7, 33, 13, RD[2])
    c.hline(7, 38, 20, RD[1])
    for sx in range(8, 36, 3):
        rx_top = right_bight(12) - 2
        if sx <= rx_top:
            c.vline(sx, 12, 20, Y[4])
        else:
            c.vline(sx, 15, 20, Y[4])
        if sx + 1 <= right_bight(15) - 2:
            c.vline(sx + 1, 14, 20, Y[1])

    # Diagonal golden cast-iron overstrung brace & tuning pins gleam
    c.line(8, 19, 32, 14, Y[4])
    c.line(8, 20, 33, 15, Y[2])
    c.set(17, 17, Y[5])
    c.set(25, 15, Y[5])
    c.set(30, 14, Y[5])

    # Propped-open glossy dark-charcoal grand lid (angled up on left, propped on right)
    for y in range(2, 17):
        lx = 5
        if y == 2:
            lx, rx = 9, 23
        elif y == 3:
            lx, rx = 7, 27
        elif y == 4:
            lx, rx = 6, 29
        elif y <= 8:
            rx = 30
        elif y <= 11:
            rx = 31
        else:
            rx = 31 - (y - 11) * 2
        if rx <= lx:
            continue
        c.hline(lx, rx, y, K[1])
        c.set(lx, y, K[0])
        c.set(rx, y, K[4] if y < 12 else K[3])  # crisp sunlit bevel along raised open edge
        c.set(rx - 1, y, K[2])
        if y == 2:
            c.hline(lx + 1, rx - 1, y, K[3])
        elif y == 3:
            c.hline(lx + 1, rx - 2, y, K[2])

    # Glossy lacquer specular reflection streak across the open lid
    c.line(8, 5, 16, 13, K[3])
    c.line(9, 5, 17, 13, K[4])
    c.line(12, 4, 21, 12, K[2])
    c.set(10, 6, K[5])
    c.set(11, 7, K[5])

    # Golden brass lid prop stick rising from inside right rim (x=35, y=18) up to raised lid edge (x=31, y=11)
    c.line(31, 11, 35, 18, Y[4])
    c.set(32, 13, Y[5])

    # Front body case & fallboard (Class A strictly vertical left/right x=4..42, y=21..30)
    c.rect(4, 21, 42, 30, K[1])
    c.vline(4, 21, 30, K[0])
    c.vline(42, 21, 30, K[0])
    c.hline(5, 41, 21, K[3])
    c.hline(5, 41, 22, K[2])

    # Music desk & open ivory sheet music score (x=15..31, y=16..21)
    c.rect(15, 16, 31, 21, K[0])
    c.rect(16, 17, 30, 21, K[2])
    c.rect(17, 16, 22, 21, CR[6])
    c.rect(24, 16, 29, 21, CR[5])
    c.vline(23, 16, 21, CR[2])
    for py in (17, 19, 20):
        c.hline(18, 21, py, K[3])
        c.hline(25, 28, py, K[3])
    c.set(18, 16, RD[3])

    # Cheekblocks on left (x=4..6) and right (x=40..42) framing the 88-key bed
    c.rect(4, 23, 6, 29, K[2])
    c.vline(4, 23, 29, K[0])
    c.set(5, 23, K[4])
    c.rect(40, 23, 42, 29, K[1])
    c.vline(42, 23, 29, K[0])
    c.set(41, 23, K[3])

    # Crisp 88-key ivory & ebony keyboard plane (x=7..39, y=23..27 = 5px 3/4 horizontal plane)
    c.rect(7, 23, 39, 27, W[6])
    c.hline(7, 39, 27, W[4])
    for kx in range(8, 39, 2):
        c.set(kx, 26, W[3])
    for sx in [8, 10, 13, 15, 17, 20, 22, 25, 27, 29, 32, 34, 37]:
        c.vline(sx, 23, 25, K[0])
        c.set(sx, 23, K[2])

    # Front keyslip rail & vertical apron (y=28..30) with gold brand script
    c.hline(5, 41, 28, K[3])
    c.hline(5, 41, 29, K[1])
    c.hline(5, 41, 30, K[0])
    c.hline(22, 24, 29, Y[4])

    # Matching Class A glossy charcoal piano bench (x=14..32, y=36..45)
    c.box_outline(14, 36, 32, 42, K[0])
    c.rect(15, 37, 31, 40, K[2])
    c.hline(15, 31, 37, K[3])
    for bx in (18, 23, 28):
        c.set(bx, 38, K[1])
        c.set(bx, 39, K[3])
    c.hline(15, 31, 41, K[4])
    c.hline(15, 31, 42, K[1])
    c.rect(15, 43, 16, 45, K[1])
    c.set(15, 43, K[3])
    c.rect(30, 43, 31, 45, K[0])
    c.vline(18, 43, 44, K[0])
    c.vline(28, 43, 44, K[0])

    return c


# ---------------------------------------------------------------------------
# 2. mo2k-c09-upright-piano (32x32, Class A)
# Warm walnut upright practice piano with sheet music open on rack,
# crisp black-and-white keyboard, and cushioned bench
# ---------------------------------------------------------------------------
def gen_upright_piano() -> Canvas:
    c = Canvas(32, 32)
    WD = R["wood"]       # 0..6 rich walnut
    CD = R["cedar"]      # 0..6 warm highlights
    DW = R["darkwood"]   # 0..5 deep recesses
    K = R["kuro"]
    W = R["white"]
    CR = R["cream"]
    Y = R["yellow"]
    RD = R["red"]

    # Ground shadow bottom-right
    c.shadow_rect(3, 25, 30, 28)
    c.shadow_rect(9, 28, 25, 31)

    # Main upright piano cabinet (strictly vertical outer silhouette x=2..29, y=2..27)
    c.rect(2, 2, 29, 26, WD[3])
    c.vline(2, 2, 27, WD[0])
    c.vline(29, 2, 27, WD[0])
    c.hline(2, 29, 2, WD[1])

    # Class A Top Lid Plane: y=3..7 (5px deep flat top!) + y=8 bright front lip + y=9 eave shadow
    c.rect(3, 3, 28, 7, WD[5])
    c.hline(3, 28, 3, CD[5])
    c.hline(5, 14, 5, WD[4])
    c.hline(18, 26, 4, CD[5])
    c.hline(10, 23, 6, WD[4])
    c.hline(3, 28, 8, CD[6])   # 1px crisp front edge highlight
    c.hline(3, 28, 9, WD[1])   # 1px eave shadow under lid overhang

    # Neat mahogany pyramid metronome resting cleanly on top-left lid plane (x=5..8, y=2..6)
    c.hline(6, 7, 2, DW[2])
    c.rect(5, 3, 8, 6, WD[2])
    c.vline(5, 3, 6, WD[3])
    c.vline(8, 3, 6, WD[0])
    c.line(6, 5, 7, 3, Y[5])   # gleaming tilted brass pendulum arm
    c.set(6, 4, Y[4])

    # Upper front decorative recessed walnut panels (y=10..14)
    c.rect(3, 10, 28, 14, WD[3])
    for px0, px1 in [(4, 9), (22, 27)]:
        c.box_outline(px0, 10, px1, 13, WD[1])
        c.hline(px0 + 1, px1 - 1, 11, WD[4])
        c.hline(px0 + 1, px1 - 1, 12, WD[2])

    # Open 2-page sheet music book on center music rack (x=10..21, y=8..14)
    c.rect(10, 9, 21, 14, WD[0])
    c.rect(11, 8, 15, 13, CR[6])
    c.rect(16, 8, 20, 13, CR[5])
    c.vline(15, 8, 13, CR[3])
    for sy in (9, 11, 12):
        c.hline(12, 14, sy, K[3])
        c.hline(17, 19, sy, K[3])
    c.set(13, 8, RD[3])          # red bookmark ribbon
    c.hline(10, 21, 14, CD[4])   # wooden music ledge lip

    # Projecting Keyboard Console (x=2..29, y=15..20: 5px 3/4 keybed!)
    c.rect(2, 15, 4, 20, WD[4])
    c.vline(2, 15, 20, WD[0])
    c.set(3, 15, CD[5])
    c.rect(27, 15, 29, 20, WD[3])
    c.vline(29, 15, 20, WD[0])
    c.set(28, 15, CD[4])

    # Crisp white & black keys (x=5..26, y=15..18)
    c.rect(5, 15, 26, 18, W[6])
    c.hline(5, 26, 18, W[4])
    for kx in range(6, 26, 2):
        c.set(kx, 17, W[3])
    for sx in [6, 8, 11, 13, 15, 18, 20, 23, 25]:
        c.vline(sx, 15, 16, K[0])
        c.set(sx, 15, K[2])

    # Keybed front rail & under-console shadow
    c.hline(3, 28, 19, CD[5])
    c.hline(3, 28, 20, WD[2])
    c.hline(3, 28, 21, DW[1])

    # Lower kneeboard front panel, side toe legs & brass pedals (y=22..27)
    c.rect(3, 22, 28, 26, WD[2])
    c.box_outline(5, 22, 26, 25, WD[1])
    c.hline(2, 29, 26, WD[0])
    c.rect(2, 21, 4, 27, WD[3])
    c.vline(2, 21, 27, WD[0])
    c.rect(27, 21, 29, 27, WD[2])
    c.vline(29, 21, 27, WD[0])
    c.set(14, 26, Y[4])
    c.set(17, 26, Y[4])

    # Cushioned Walnut Piano Bench in front (x=8..23, y=22..30, Class A 4px top cushion)
    c.box_outline(8, 22, 23, 27, WD[0])
    c.rect(9, 23, 22, 25, RD[2])
    c.hline(9, 22, 23, RD[3])
    for tx in (12, 16, 19):
        c.set(tx, 24, RD[1])
        c.set(tx, 25, RD[3])
    c.hline(9, 22, 26, CD[5])  # 1px front walnut seat edge
    c.hline(9, 22, 27, WD[2])  # front apron
    c.rect(9, 28, 10, 30, WD[3])
    c.vline(8, 28, 30, WD[0])
    c.rect(21, 28, 22, 30, WD[2])
    c.vline(23, 28, 30, WD[0])

    return c


# ---------------------------------------------------------------------------
# 3. mo2k-c09-drum-kit-band (48x32, Class C)
# Crimson-red acoustic 5-piece rock drum kit with kick drum, snare, toms,
# gleaming brass cymbals, and drum throne
# ---------------------------------------------------------------------------
def gen_drum_kit() -> Canvas:
    c = Canvas(48, 32)
    RD = R["red"]       # 0..5 crimson lacquer shells
    MP = R["maple"]     # 0..5 deep crimson shadow
    ST = R["steel"]     # 0..6 chrome hardware & stands
    Y = R["yellow"]     # 0..5 gleaming brass cymbals
    W = R["white"]      # 0..6 coated white drumheads
    K = R["kuro"]
    CD = R["cedar"]

    # Ground shadow mat
    c.ellipse_fill(24, 27.5, 20, 3.8, R["pavement"][0], under=True)

    # 1. Drum Throne peeking behind center (x=21..27, y=2..8)
    c.vline(24, 6, 11, ST[3])
    c.ellipse_fill(24, 4.5, 3.5, 2.2, K[0])
    c.ellipse_fill(24, 4.0, 2.8, 1.6, K[2])
    c.hline(23, 25, 3, K[3])

    # 2. Chrome Tripod Stands
    c.vline(6, 9, 28, ST[4])
    c.vline(5, 14, 28, ST[1])
    c.line(6, 25, 3, 29, ST[3])
    c.line(6, 25, 9, 29, ST[2])
    c.hline(5, 8, 29, K[2])  # hi-hat pedal

    c.vline(11, 7, 26, ST[3])
    c.line(11, 23, 8, 27, ST[2])
    c.line(11, 23, 14, 27, ST[2])

    c.vline(41, 9, 28, ST[4])
    c.vline(42, 12, 28, ST[1])
    c.line(41, 24, 38, 29, ST[3])
    c.line(41, 24, 45, 29, ST[2])

    # 3. Snare Drum on left (x=8..16, y=14..22) + chrome snare tripod
    c.vline(12, 22, 28, ST[4])
    c.line(12, 25, 9, 29, ST[3])
    c.line(12, 25, 15, 29, ST[2])
    c.rect(8, 17, 16, 21, RD[2])
    c.vline(8, 16, 21, MP[1])
    c.vline(16, 16, 21, MP[1])
    c.rect(9, 18, 11, 20, RD[3])
    c.hline(8, 16, 21, ST[5])
    for lx in (9, 12, 15):
        c.vline(lx, 18, 20, ST[5])
    c.ellipse_fill(12, 16, 4.5, 2.3, ST[4])
    c.ellipse_fill(12, 16, 3.6, 1.7, W[6])
    c.hline(11, 13, 16, W[4])
    # Crossed wooden drumsticks resting on snare head
    c.line(9, 15, 15, 17, CD[5])
    c.line(10, 17, 16, 14, CD[6])

    # 4. Floor Tom on right (x=31..39, y=15..27)
    c.rect(31, 18, 39, 26, RD[2])
    c.vline(31, 17, 26, MP[1])
    c.vline(39, 17, 26, MP[0])
    c.rect(32, 19, 34, 25, RD[3])
    c.vline(33, 19, 25, RD[4])
    c.hline(31, 39, 26, ST[4])
    for lx in (32, 35, 38):
        c.vline(lx, 20, 25, ST[5])
    c.vline(31, 25, 29, ST[3])
    c.vline(35, 26, 30, ST[4])
    c.vline(39, 25, 29, ST[2])
    c.ellipse_fill(35, 17, 4.5, 2.4, ST[4])
    c.ellipse_fill(35, 17, 3.6, 1.7, W[6])
    c.hline(34, 36, 17, W[4])

    # 5. Central 22" Bass Kick Drum (x=18..29, y=13..29)
    # 3/4 top crimson shell depth (y=13..18)
    shell_rows = {
        13: (21, 26),
        14: (19, 28),
        15: (18, 29),
        16: (18, 29),
        17: (18, 29),
        18: (18, 29),
    }
    for y, (kx0, kx1) in shell_rows.items():
        c.hline(kx0, kx1, y, RD[2])
        c.set(kx0, y, MP[1])
        c.set(kx1, y, MP[0])
        if kx1 - kx0 >= 5:
            c.hline(kx0 + 1, 23, y, RD[3])
    c.hline(20, 25, 14, RD[4])
    for lx in (20, 23, 27):
        c.vline(lx, 14, 16, ST[5])

    # Kick drum side spurs
    c.line(18, 25, 16, 29, ST[4])
    c.line(29, 25, 31, 29, ST[3])

    # Hand-sculpted pixel-crisp 12x12 circular front resonant drumhead (x=18..29, y=17..28)
    circle_spans = {
        17: (21, 26),
        18: (19, 28),
        19: (18, 29),
        20: (18, 29),
        21: (17, 30),
        22: (17, 30),
        23: (17, 30),
        24: (17, 30),
        25: (18, 29),
        26: (18, 29),
        27: (19, 28),
        28: (21, 26),
    }
    for y, (cx0, cx1) in circle_spans.items():
        c.hline(cx0, cx1, y, ST[5])       # gleaming chrome front hoop
        c.set(cx0, y, ST[3])
        c.set(cx1, y, ST[2])
        if 18 < y < 27:
            c.hline(cx0 + 2, cx1 - 2, y, K[1])
        elif y in (18, 27):
            c.hline(cx0 + 2, cx1 - 2, y, ST[4])
    # Smooth ebony resonant head interior & subtle upper-left sheen
    c.rect(20, 19, 27, 26, K[1])
    c.hline(21, 25, 19, K[2])
    c.hline(20, 23, 20, K[2])
    # Classic white band logo banner, red star accent, mic port hole & felt kick beater
    c.hline(21, 26, 21, W[6])
    c.set(20, 21, RD[4])
    c.rect(25, 24, 26, 25, K[0])   # acoustic port hole
    c.set(25, 23, ST[3])           # port trim
    c.vline(23, 25, 29, ST[4])     # kick pedal shaft
    c.rect(22, 23, 23, 24, W[6])   # white felt beater head

    # 6. Twin Mounted Rack Toms (High tom x=15..22, Mid tom x=25..32, y=7..14)
    for tx0, tx1 in [(15, 22), (25, 32)]:
        tcx = (tx0 + tx1) / 2.0
        c.rect(tx0, 10, tx1, 14, RD[2])
        c.vline(tx0, 9, 14, MP[1])
        c.vline(tx1, 9, 14, MP[0])
        c.rect(tx0 + 1, 10, tx0 + 2, 13, RD[4])
        c.hline(tx0, tx1, 14, ST[5])
        c.vline(int(tcx), 11, 14, ST[5])
        c.ellipse_fill(tcx, 9.0, 4.0, 2.2, ST[4])
        c.ellipse_fill(tcx, 9.0, 3.1, 1.5, W[6])
        c.set(int(tcx), 9, W[4])
    c.vline(23, 10, 14, ST[5])
    c.vline(24, 10, 14, ST[2])

    # 7. Gleaming Brass Cymbals (Hi-hat left, Crash upper-left, Ride upper-right)
    c.ellipse_fill(6.0, 12.2, 4.2, 1.6, Y[1])
    c.ellipse_fill(6.0, 11.2, 4.2, 1.7, Y[3])
    c.hline(3, 8, 11, Y[4])
    c.hline(4, 6, 10, Y[5])
    c.set(6, 10, ST[5])

    c.ellipse_fill(11.0, 5.5, 5.3, 2.4, Y[1])
    c.ellipse_fill(11.0, 5.3, 4.7, 2.0, Y[3])
    c.line(7, 5, 14, 5, Y[4])
    c.line(8, 4, 12, 6, Y[5])
    c.rect(10, 4, 12, 5, Y[4])
    c.set(11, 4, ST[6])

    c.ellipse_fill(39.5, 7.5, 6.2, 2.8, Y[1])
    c.ellipse_fill(39.5, 7.3, 5.5, 2.3, Y[3])
    c.line(35, 7, 44, 7, Y[4])
    c.line(36, 6, 42, 8, Y[5])
    c.rect(39, 6, 40, 7, Y[5])
    c.set(40, 6, ST[6])

    return c


# ---------------------------------------------------------------------------
# 4. mo2k-c09-music-stand-orch (32x32, Class C)
# Matte-black folding music stand holding open orchestral sheet music
# beside a warm-wood cello/acoustic guitar on stand
# ---------------------------------------------------------------------------
def gen_music_stand_orch() -> Canvas:
    c = Canvas(32, 32)
    K = R["kuro"]
    ST = R["steel"]
    CR = R["cream"]
    W = R["white"]
    FW = R["floorwood"]  # 0..5 rich amber cello spruce
    WD = R["wood"]
    Y = R["yellow"]

    # Ground shadows under stand tripods
    c.ellipse_fill(9, 28.5, 6, 2.0, R["pavement"][0], under=True)
    c.ellipse_fill(23, 28.5, 6, 2.2, R["pavement"][0], under=True)

    # --- Left: Matte-black Folding Orchestral Music Stand (x=2..15, y=6..30) ---
    c.line(8, 24, 8, 22, K[0])
    c.line(8, 24, 11, 26, K[1])  # rear-right leg
    c.line(8, 25, 4, 29, K[2])   # front-left leg
    c.line(8, 25, 13, 29, K[2])  # front-right leg
    c.set(4, 29, K[0])
    c.set(13, 29, K[0])

    c.vline(8, 15, 26, K[2])
    c.vline(9, 15, 26, K[0])
    c.set(8, 19, Y[4])   # brass tension collar knob
    c.set(8, 23, ST[5])

    # Angled music desk plate (x=2..15, y=6..15)
    c.rect(2, 6, 15, 14, K[1])
    c.box_outline(2, 6, 15, 14, K[0])
    c.hline(2, 15, 14, K[3])
    c.hline(2, 15, 15, K[0])
    # White conductor baton resting along the music ledge
    c.hline(5, 12, 14, W[5])
    c.set(4, 14, FW[4])  # cork baton handle

    # Open 2-page orchestral score on stand (x=3..14, y=7..13)
    c.rect(3, 7, 8, 13, W[6])
    c.rect(9, 7, 14, 13, CR[5])
    c.vline(8, 7, 13, CR[3])
    for sy in (8, 10, 12):
        c.hline(4, 7, sy, K[3])
        c.hline(10, 13, sy, K[3])
    c.set(4, 8, K[1])
    c.set(6, 10, K[1])
    c.set(11, 8, K[1])
    c.set(12, 12, K[1])

    # --- Right: Warm-Wood Cello on Folding A-Frame Stand + Bow (x=17..29, y=2..30) ---
    c.line(18, 24, 17, 29, K[1])
    c.line(27, 24, 28, 29, K[1])
    c.hline(18, 27, 26, K[2])

    # Carved scroll & tuning pegs (x=21..24, y=2..6)
    c.rect(22, 2, 23, 4, WD[2])
    c.set(22, 2, FW[5])
    c.set(21, 3, K[1])
    c.set(24, 3, K[1])
    c.set(21, 5, K[1])
    c.set(24, 5, K[1])

    # Ebony neck
    c.rect(22, 5, 23, 17, K[0])

    # Classic Figure-8 Cello Body
    bout_widths = {
        10: (20, 25),
        11: (19, 26),
        12: (18, 27),
        13: (18, 27),
        14: (18, 27),
        15: (19, 26),
        16: (20, 25),
        17: (20, 25),
        18: (18, 27),
        19: (17, 28),
        20: (17, 28),
        21: (17, 28),
        22: (17, 28),
        23: (17, 28),
        24: (18, 27),
        25: (19, 26),
        26: (20, 25),
    }
    for y, (bx0, bx1) in bout_widths.items():
        c.hline(bx0, bx1, y, FW[3])
        c.set(bx0, y, WD[1])
        c.set(bx1, y, WD[0])
        if bx1 - bx0 >= 5:
            c.hline(bx0 + 1, (bx0 + bx1) // 2, y, FW[4])
            c.set(bx1 - 1, y, FW[2])
    c.hline(20, 21, 10, FW[5])
    c.set(19, 12, FW[5])
    c.vline(18, 19, 21, FW[5])

    # Fingerboard, strings, f-holes, carved maple bridge & tailpiece
    c.rect(22, 10, 23, 17, K[1])
    c.vline(22, 6, 22, ST[5])
    c.vline(23, 6, 22, ST[4])
    c.vline(19, 18, 21, WD[0])
    c.set(20, 18, WD[0])
    c.vline(26, 18, 21, WD[0])
    c.set(25, 21, WD[0])
    c.hline(21, 24, 19, CR[5])
    c.rect(22, 22, 23, 25, K[0])
    c.set(22, 22, Y[4])
    c.vline(22, 27, 30, ST[5])
    c.set(22, 30, K[1])

    # Cello Bow resting upright beside instrument on stand hook (x=28..29, y=9..26)
    c.vline(29, 9, 26, FW[2])
    c.vline(28, 10, 25, CR[5])
    c.set(29, 9, FW[4])
    c.set(29, 25, K[0])

    return c


# ---------------------------------------------------------------------------
# 5. mo2k-c09-art-easel-canvas (32x48, Class C)
# Tall studio wooden A-frame easel holding a vibrant half-painted landscape
# canvas with palette and brush jar
# ---------------------------------------------------------------------------
def gen_art_easel() -> Canvas:
    c = Canvas(32, 48)
    CD = R["cedar"]
    WD = R["wood"]
    W = R["white"]
    CR = R["cream"]
    BL = R["blue"]
    TL = R["tile"]
    FL = R["foliage"]
    YL = R["yellow"]
    OR = R["orange"]
    RD = R["red"]
    GL = R["glass"]
    PK = R["pink"]

    # Ground shadows under tripod legs & brush jar
    c.ellipse_fill(15, 44, 11, 2.5, R["pavement"][0], under=True)
    c.ellipse_fill(26, 45, 4, 1.8, R["pavement"][0], under=True)

    # Central wooden easel mast & rear support leg (recessed higher & darker for 3/4 depth: y=2..42)
    c.rect(14, 2, 17, 9, CD[3])
    c.box_outline(14, 2, 17, 9, WD[1])
    c.vline(15, 3, 8, CD[5])
    c.rect(15, 34, 16, 42, WD[2])
    c.vline(15, 34, 41, WD[3])

    # A-Frame front wooden legs emerging below the canvas tray (y=33..45)
    for i, y in enumerate(range(33, 46)):
        lx = 8 - i // 5
        c.set(lx - 1, y, WD[1])
        c.set(lx, y, CD[4])
        c.set(lx + 1, y, CD[2])
    for i, y in enumerate(range(33, 46)):
        rx = 22 + i // 5
        c.set(rx - 1, y, CD[3])
        c.set(rx, y, CD[2])
        c.set(rx + 1, y, WD[0])
    c.hline(7, 23, 39, CD[4])
    c.hline(7, 23, 40, WD[1])

    # Stretched Rectangular Studio Canvas (strictly vertical left/right x=4..26, y=9..30)
    c.box_outline(4, 9, 26, 30, CR[1])
    c.hline(5, 25, 9, W[6])     # 3/4 top edge thickness of stretched canvas
    c.hline(5, 25, 10, CR[3])

    # Canvas interior (x=5..25, y=11..29): Vibrant HALF-PAINTED Landscape!
    c.rect(5, 11, 25, 29, CR[6])
    # Unfinished charcoal sketch lines on bottom-right raw primed canvas
    c.line(17, 22, 24, 20, CR[3])
    c.line(18, 26, 24, 24, CR[2])
    c.set(21, 16, CR[3])
    c.set(22, 15, CR[3])

    # Painted azure sky & clouds across upper-left & top
    for y in range(11, 19):
        max_x = 24 if y <= 14 else (22 if y <= 16 else 19)
        sky_col = BL[3] if y <= 13 else (BL[4] if y <= 16 else BL[5])
        c.hline(5, max_x, y, sky_col)
    c.rect(8, 12, 10, 14, YL[5])
    c.set(9, 13, W[6])
    c.hline(14, 18, 13, W[6])
    c.hline(13, 19, 14, CR[5])

    # Distant indigo mountain peaks
    for y in range(16, 21):
        span = y - 15
        c.hline(max(5, 11 - span), min(18, 11 + span), y, TL[3])
        c.hline(max(5, 11 - span), 11, y, TL[5])
    c.set(11, 16, W[6])

    # Lush green rolling hills, cypress tree & red-roofed cottage
    for y in range(21, 30):
        max_x = 18 - max(0, (y - 24))
        c.hline(5, max_x, y, FL[4] if y < 25 else FL[3])
    c.hline(6, 13, 21, FL[5])
    c.hline(5, 10, 22, FL[6])
    c.rect(12, 20, 15, 22, CR[5])
    c.hline(11, 16, 19, RD[3])
    c.line(13, 23, 10, 29, OR[4])
    c.line(14, 23, 11, 29, YL[4])
    c.rect(6, 18, 7, 25, FL[2])
    c.vline(6, 19, 24, FL[4])

    # Top wooden easel clamp gripping canvas top center (x=13..18, y=6..9)
    c.rect(13, 6, 18, 8, CD[4])
    c.box_outline(13, 6, 18, 8, WD[1])
    c.hline(14, 17, 6, CD[6])
    c.set(15, 4, YL[4])  # brass thumbscrew on mast

    # Wide Wooden Easel Shelf Tray under canvas (x=2..28, y=30..34)
    c.rect(2, 30, 28, 33, CD[4])
    c.box_outline(2, 30, 28, 34, WD[1])
    c.hline(3, 27, 31, CD[5])
    c.hline(3, 27, 32, CD[6])
    c.hline(3, 27, 33, WD[3])
    c.hline(15, 17, 31, RD[3])
    c.set(18, 31, W[5])
    c.hline(20, 22, 31, BL[3])
    c.set(23, 31, W[5])
    c.hline(24, 26, 31, YL[4])

    # Wooden Kidney Artist Palette resting on left side of shelf (x=3..12, y=31..36)
    c.ellipse_fill(7.5, 33.5, 4.5, 2.5, WD[1])
    c.ellipse_fill(7.5, 33.3, 3.8, 1.9, CD[5])
    c.set(5, 33, RD[3])
    c.set(7, 32, YL[4])
    c.set(9, 32, BL[4])
    c.set(10, 33, FL[5])
    c.set(8, 34, PK[3])
    c.set(6, 34, WD[1])  # thumb hole

    # Studio Glass Brush Jar on floor beside right leg (x=24..29, y=38..46)
    c.rect(24, 40, 29, 45, GL[4])
    c.box_outline(24, 39, 29, 46, GL[1])
    c.hline(25, 28, 39, GL[6])
    c.rect(25, 42, 28, 45, GL[3])
    c.vline(25, 40, 44, GL[6])
    c.line(25, 39, 24, 35, WD[3])
    c.set(24, 34, RD[3])
    c.line(27, 39, 27, 34, CD[4])
    c.set(27, 33, BL[4])
    c.line(28, 39, 29, 35, WD[2])
    c.set(29, 34, YL[4])

    return c


# ---------------------------------------------------------------------------
# 6. mo2k-c09-plaster-bust-std (32x48, Class C)
# White classical plaster sculpture bust set atop a paint-splattered wooden
# art-room pedestal with draped cloth
# ---------------------------------------------------------------------------
def gen_plaster_bust() -> Canvas:
    c = Canvas(32, 48)
    W = R["white"]
    CW = R["coolwhite"]
    CD = R["cedar"]
    WD = R["wood"]
    BL = R["blue"]
    RD = R["red"]
    YL = R["yellow"]
    TL = R["teal"]

    # Ground shadow
    c.shadow_rect(7, 43, 27, 46)

    # --- Tall Wooden Art-Room Modeling Pedestal (strictly vertical x=6..25, y=22..45) ---
    c.rect(6, 40, 25, 45, WD[3])
    c.box_outline(6, 40, 25, 45, WD[0])
    c.hline(7, 24, 41, CD[5])
    c.hline(7, 24, 42, WD[4])
    c.hline(7, 24, 44, WD[2])

    c.rect(8, 27, 23, 40, CD[3])
    c.vline(8, 27, 40, WD[0])
    c.vline(23, 27, 40, WD[0])
    c.rect(9, 28, 12, 39, CD[4])
    c.rect(20, 28, 22, 39, WD[3])
    c.box_outline(11, 29, 20, 38, WD[2])
    # Colorful paint splatters on wooden pedestal
    c.set(10, 35, TL[4])
    c.set(13, 37, YL[4])
    c.set(14, 32, RD[3])
    c.set(11, 39, BL[4])

    # Pedestal 5px 3/4 Rectangular Top Cap (x=6..25, y=22..27)
    c.rect(6, 22, 25, 27, CD[4])
    c.box_outline(6, 22, 25, 27, WD[0])
    c.rect(7, 23, 24, 25, CD[5])
    c.hline(7, 24, 26, CD[6])
    c.hline(7, 24, 27, WD[1])

    # Draped Crimson Still-Life Studio Cloth cascading over right half of pedestal
    drape_cols = [
        (16, 23, 31, RD[2]),
        (17, 22, 33, RD[3]),
        (18, 22, 34, RD[4]),
        (19, 22, 35, RD[2]),
        (20, 22, 33, RD[1]),
        (21, 22, 35, RD[3]),
        (22, 22, 34, RD[4]),
        (23, 23, 32, RD[2]),
        (24, 23, 30, RD[1]),
    ]
    for dx, dy0, dy1, col in drape_cols:
        c.vline(dx, dy0, dy1, col)
    c.hline(16, 23, 23, RD[4])
    c.hline(17, 22, 24, RD[3])
    c.set(18, 23, RD[5])

    # --- Classical Greco-Roman White Plaster Bust (x=8..23, y=2..24) ---
    # Turned circular plaster socle foot
    c.ellipse_fill(15.5, 23.0, 4.5, 1.8, W[1])
    c.ellipse_fill(15.5, 22.5, 4.0, 1.4, W[4])
    c.hline(13, 16, 22, W[6])
    c.rect(13, 20, 18, 22, W[2])
    c.hline(13, 16, 21, W[5])

    # Sculpted Classical Toga Shoulders & Chest Block (x=8..23, y=15..20)
    shoulder_rows = {
        15: (10, 21),
        16: (8, 23),
        17: (8, 23),
        18: (9, 22),
        19: (10, 21),
        20: (12, 19),
    }
    for y, (sx0, sx1) in shoulder_rows.items():
        c.hline(sx0, sx1, y, W[4])
        c.set(sx0, y, W[1])
        c.set(sx1, y, W[0])
        c.hline(sx0 + 1, 15, y, W[6] if y <= 17 else W[5])
        c.hline(17, sx1 - 1, y, W[2] if y >= 18 else W[3])
    c.line(11, 16, 16, 19, W[3])
    c.line(12, 16, 17, 19, W[6])
    c.line(19, 16, 16, 19, W[1])

    # Neck column (x=13..18, y=13..15)
    c.rect(13, 13, 18, 15, W[3])
    c.vline(13, 13, 15, W[1])
    c.vline(14, 13, 15, W[5])
    c.vline(17, 13, 15, W[2])
    c.set(15, 14, W[2])

    # Chiseled Classical Head & Curly Hair Crown (x=10..21, y=2..13)
    head_rows = {
        2: (13, 18),
        3: (11, 20),
        4: (10, 21),
        5: (10, 21),
        6: (10, 21),
        7: (10, 21),
        8: (11, 20),
        9: (11, 20),
        10: (11, 19),
        11: (12, 19),
        12: (13, 18),
    }
    for y, (hx0, hx1) in head_rows.items():
        c.hline(hx0, hx1, y, W[4])
        c.set(hx0, y, W[1])
        c.set(hx1, y, W[0])
        if hx1 - hx0 >= 4:
            c.hline(hx0 + 1, 15, y, W[6])
            c.hline(16, hx1 - 1, y, W[3])
            c.set(hx1 - 1, y, CW[2])

    # Sculpted Greco-Roman hair curls framing forehead & temples
    for cx, cy in [(12, 3), (15, 3), (18, 3), (11, 5), (14, 4), (17, 5), (19, 6), (11, 7), (20, 7)]:
        c.set(cx, cy, W[6] if cx <= 16 else W[4])
        c.set(cx, cy + 1, W[2])

    # Classical facial features: brow ridge, deep-set eyes, straight Greek nose, lips, chin
    c.hline(12, 18, 7, W[6])
    c.hline(12, 14, 8, W[2])
    c.hline(16, 18, 8, W[1])
    c.vline(15, 8, 10, W[6])
    c.set(16, 10, W[2])
    c.hline(14, 16, 11, W[3])
    c.hline(14, 15, 12, W[6])
    c.hline(14, 17, 13, W[1])

    return c


# ---------------------------------------------------------------------------
# 7. mo2k-c09-art-supply-table (48x32, Class A)
# Paint-speckled wooden art-room worktable cluttered with rainbow paint tubes,
# water jars, sketch pads, and wooden stools
# ---------------------------------------------------------------------------
def gen_art_supply_table() -> Canvas:
    c = Canvas(48, 32)
    CD = R["cedar"]
    WD = R["wood"]
    W = R["white"]
    GL = R["glass"]
    RD = R["red"]
    OR = R["orange"]
    YL = R["yellow"]
    GR = R["green"]
    BL = R["blue"]
    PK = R["pink"]
    K = R["kuro"]

    # Ground shadows under table & twin front stools
    c.shadow_rect(4, 24, 45, 28)
    c.shadow_rect(8, 28, 18, 31)
    c.shadow_rect(30, 28, 40, 31)

    # Rear & front corner table legs (strictly vertical outer edges x=3..44)
    c.rect(5, 19, 7, 25, WD[1])
    c.rect(40, 19, 42, 25, WD[1])
    c.rect(3, 19, 5, 28, WD[3])
    c.vline(3, 19, 28, WD[0])
    c.vline(4, 20, 27, CD[4])
    c.rect(42, 19, 44, 28, WD[2])
    c.vline(44, 19, 28, WD[0])
    c.vline(43, 20, 27, WD[3])

    # Class A Worktable Top & Front Apron (x=3..44, y=5..19: 11px flat 3/4 top!)
    c.rect(3, 5, 44, 19, CD[4])
    c.box_outline(3, 5, 44, 19, WD[0])
    c.rect(4, 6, 43, 15, CD[5])
    c.hline(4, 43, 9, CD[4])
    c.hline(4, 43, 13, CD[4])
    for px, py, col in [
        (7, 7, BL[4]), (13, 14, RD[4]), (29, 7, YL[4]),
        (34, 14, GR[4]), (41, 8, PK[3]), (15, 8, OR[4]),
    ]:
        c.set(px, py, col)

    c.hline(4, 43, 16, CD[6])  # 1px front tabletop edge highlight
    c.hline(4, 43, 17, WD[2])  # eave shadow
    c.hline(4, 43, 18, WD[3])
    for dx0, dx1 in [(9, 21), (26, 38)]:
        c.rect(dx0, 17, dx1, 18, WD[4])
        c.hline(dx0 + 5, dx0 + 7, 18, R["steel"][5])

    # Paint-stained cotton rag draped neatly over front-left table lip (x=5..7, y=15..19)
    c.rect(5, 15, 7, 18, W[5])
    c.set(6, 16, PK[3])
    c.set(5, 17, BL[4])
    c.hline(5, 7, 19, W[3])

    # 1. Center: Open Spiral-Bound White Sketch Pad + Watercolor Still-Life (x=16..27, y=7..15)
    c.rect(16, 7, 27, 15, W[2])
    c.rect(17, 8, 26, 14, W[6])
    for sx in range(17, 27, 2):
        c.set(sx, 7, K[2])
    # Painted cobalt vase + red apple + yellow pear sketch inside pad
    c.rect(19, 10, 20, 13, BL[3])
    c.set(19, 9, GR[4])
    c.set(20, 9, PK[3])
    c.rect(22, 11, 23, 13, RD[3])
    c.rect(24, 12, 25, 13, YL[4])
    # Charcoal & yellow pencils beside pad
    c.vline(28, 9, 14, YL[3])
    c.set(28, 14, K[1])
    c.vline(29, 10, 14, RD[3])

    # 2. Left: White Mixing Palette & Rainbow Paint Tubes (x=5..14, y=6..14)
    c.rect(5, 10, 10, 14, W[5])
    c.box_outline(5, 10, 10, 14, W[2])
    c.set(6, 11, RD[3])
    c.set(8, 11, BL[4])
    c.set(6, 13, YL[4])
    c.set(8, 13, GR[4])
    for tx, ty, tx2, tcol in [
        (6, 7, 9, RD[3]),
        (11, 6, 13, OR[4]),
        (11, 8, 13, YL[4]),
        (12, 10, 14, GR[3]),
        (12, 12, 14, BL[3]),
    ]:
        c.hline(tx, tx2, ty, tcol)
        c.set(tx - 1, ty, W[6])

    # 3. Right: Twin Glass Rinse Water Jars with Brushes & Sponge (x=31..41, y=2..14)
    c.rect(31, 5, 35, 11, GL[4])
    c.box_outline(31, 5, 35, 11, GL[1])
    c.hline(32, 34, 5, GL[6])
    c.rect(32, 8, 34, 10, GL[3])
    c.vline(32, 6, 10, GL[6])
    c.vline(32, 2, 5, WD[3])
    c.set(32, 2, RD[4])
    c.vline(34, 3, 5, CD[5])
    c.set(34, 2, BL[4])

    c.rect(37, 7, 41, 12, PK[4])
    c.box_outline(37, 7, 41, 12, GL[2])
    c.hline(38, 40, 7, W[6])
    c.vline(38, 8, 11, PK[5])
    c.rect(35, 13, 38, 14, YL[4])
    c.set(35, 13, YL[5])

    # --- Twin Wooden Art Stools tucked in front (Class A 4px seat tops + 4 legs) ---
    for sx0 in (8, 30):
        sx1 = sx0 + 8
        c.box_outline(sx0, 20, sx1, 24, WD[0])
        c.rect(sx0 + 1, 21, sx1 - 1, 23, CD[5])
        c.hline(sx0 + 1, sx1 - 1, 21, CD[6])
        c.hline(sx0 + 1, sx1 - 1, 24, WD[3])
        if sx0 == 8:
            c.set(sx0 + 5, 22, BL[4])
        else:
            c.set(sx0 + 3, 22, PK[3])
        c.rect(sx0 + 1, 25, sx0 + 2, 30, WD[3])
        c.vline(sx0 + 1, 25, 29, CD[4])
        c.rect(sx1 - 2, 25, sx1 - 1, 30, WD[2])
        c.vline(sx0 + 3, 25, 27, WD[1])
        c.vline(sx1 - 3, 25, 27, WD[1])

    return c


# ---------------------------------------------------------------------------
# 8. mo2k-c09-drying-rack-art (32x48, Class C)
# Multi-shelf wire art-studio drying rack layered with colorful watercolor
# paintings and poster boards
# ---------------------------------------------------------------------------
def gen_drying_rack() -> Canvas:
    c = Canvas(32, 48)
    ST = R["steel"]
    K = R["kuro"]
    W = R["white"]
    CR = R["cream"]
    RD = R["red"]
    OR = R["orange"]
    YL = R["yellow"]
    FL = R["foliage"]
    BL = R["blue"]
    TL = R["teal"]
    PK = R["pink"]

    # Ground shadow under mobile rack
    c.shadow_rect(5, 43, 28, 46)

    # Rear vertical frame posts & dark open-air wire cavity backdrop
    c.vline(6, 3, 42, ST[1])
    c.vline(25, 3, 42, ST[1])

    # 4 Swivel Caster Wheels at bottom corners (y=43..46)
    for wx in (4, 26):
        c.rect(wx, 43, wx + 1, 44, ST[4])
        c.rect(wx, 45, wx + 1, 46, K[1])
        c.set(wx, 45, K[3])
    for wx in (7, 24):
        c.rect(wx, 42, wx + 1, 44, K[1])

    # Top 3/4 Rectangular Wire Grid Frame (x=4..27, y=3..8: 5px visible 3/4 top plane)
    c.box_outline(4, 3, 27, 8, ST[1])
    c.hline(5, 26, 3, ST[4])
    c.rect(5, 4, 26, 7, ST[1])
    for gx in range(7, 26, 3):
        c.vline(gx, 4, 7, ST[4])
    # Fresh sunset seascape watercolor sheet drying on top wire rack
    c.rect(8, 4, 22, 7, W[6])
    c.hline(9, 21, 5, OR[4])
    c.hline(9, 21, 6, BL[4])
    c.set(14, 5, YL[5])
    c.hline(4, 27, 8, ST[5])

    # Staggered 7 Layered Wire Shelves with open wire grid visible around varied poster boards!
    shelves = [
        (13, 6, 22, W[6], [(7, 14, FL[5]), (15, 20, PK[3]), (9, 12, YL[4])]),
        (18, 9, 25, CR[6], [(10, 18, BL[3]), (19, 23, YL[4]), (12, 15, W[6])]),
        (23, 6, 24, W[6], [(8, 13, RD[3]), (14, 22, OR[4]), (16, 19, YL[5])]),
        (28, 7, 21, W[6], [(8, 14, TL[3]), (15, 19, FL[4]), (10, 13, W[5])]),
        (33, 8, 25, CR[5], [(9, 15, PK[3]), (16, 23, BL[4]), (11, 13, RD[4])]),
        (38, 6, 23, W[6], [(8, 15, YL[4]), (16, 21, OR[3]), (10, 13, FL[5])]),
        (42, 7, 24, W[5], [(9, 15, BL[5]), (16, 22, PK[4]), (12, 17, YL[5])]),
    ]

    for yf, px0, px1, pbase, stripes in shelves:
        # Visible steel wire grid tines spanning full shelf width (x=6..25)
        c.hline(6, 25, yf - 3, K[1])
        for wx in range(7, 25, 3):
            c.vline(wx, yf - 3, yf, ST[3])
        # Colorful watercolor sheet / poster board resting flat on wire tines
        c.rect(px0, yf - 3, px1, yf - 1, pbase)
        c.hline(px0, px1, yf - 1, W[4])
        for sx0, sx1, acol in stripes:
            c.hline(sx0, sx1, yf - 2, acol)
            if (sx1 - sx0) >= 4:
                c.hline(sx0 + 1, sx1 - 1, yf - 3, acol)
        # Front horizontal wire support bar & bright wire tips
        c.hline(5, 26, yf, ST[4])
        for wx in range(7, 26, 3):
            c.set(wx, yf, ST[6])

    # Strictly Vertical Outer Left & Right Steel Uprights + Push Handle Loops (x=3..5, x=26..28)
    c.vline(4, 3, 43, ST[1])
    c.vline(5, 4, 43, ST[5])
    c.vline(26, 4, 43, ST[3])
    c.vline(27, 3, 43, ST[0])
    # Side push-handles near upper frame (y=10..15)
    c.vline(3, 10, 15, ST[3])
    c.set(3, 10, ST[5])
    c.vline(28, 10, 15, ST[2])

    return c


# ---------------------------------------------------------------------------
# 9. mo2k-c09-pottery-wheel-sch (32x32, Class A)
# Studio ceramic pottery wheel with wet clay vase being thrown on spinning
# head, sponge bowl, and wooden stool
# ---------------------------------------------------------------------------
def gen_pottery_wheel() -> Canvas:
    c = Canvas(32, 32)
    TL = R["tile"]
    ST = R["steel"]
    CH = R["cha"]
    SL = R["soil"]
    W = R["white"]
    YL = R["yellow"]
    GL = R["glass"]
    CD = R["cedar"]
    WD = R["wood"]
    K = R["kuro"]

    # Ground shadows under wheel tripod, pedal, and wooden potter's stool
    c.ellipse_fill(12, 28, 10, 2.8, R["pavement"][0], under=True)
    c.shadow_rect(22, 27, 30, 30)

    # Three heavy tubular steel wheel legs (y=21..29)
    c.rect(3, 21, 5, 29, ST[3])
    c.vline(3, 21, 29, ST[1])
    c.vline(4, 22, 28, ST[5])
    c.rect(17, 21, 19, 29, ST[2])
    c.vline(19, 21, 29, ST[0])
    c.rect(10, 22, 12, 27, ST[1])
    c.hline(3, 5, 29, K[1])
    c.hline(17, 19, 29, K[1])

    # Foot Speed Pedal on floor beside wheel (x=14..17, y=26..29)
    c.rect(14, 26, 17, 29, K[2])
    c.box_outline(14, 26, 17, 29, K[0])
    c.hline(15, 16, 27, ST[4])

    # Powder-coated Studio Blue-Steel Motor Deck (strictly vertical sides x=3..20, y=15..22)
    c.rect(3, 15, 20, 22, TL[3])
    c.vline(3, 15, 22, TL[0])
    c.vline(20, 15, 22, TL[0])
    c.hline(4, 19, 22, TL[1])
    c.rect(4, 17, 8, 21, TL[4])
    c.rect(15, 17, 19, 21, TL[2])
    c.set(7, 20, R["red"][4])
    c.set(9, 20, R["green"][4])

    # Wide 3/4 Round Splash Pan Basin on top (11px deep 3/4 top!)
    c.ellipse_fill(11.5, 13.5, 9.5, 5.2, W[1])
    c.ellipse_fill(11.5, 12.2, 9.5, 5.0, W[5])
    c.ellipse_fill(11.5, 12.4, 8.2, 4.1, SL[3])
    c.ellipse_fill(11.5, 12.6, 6.8, 3.2, SL[4])
    # Concentric spinning slip swirl arcs inside splash pan
    c.hline(5, 7, 12, SL[5])
    c.hline(16, 18, 13, SL[2])
    c.set(5, 15, SL[4])
    c.set(17, 15, SL[3])

    # Spinning Aluminum Wheel-Head Disc in basin center
    c.ellipse_fill(11.5, 13.2, 4.8, 2.2, ST[2])
    c.ellipse_fill(11.5, 12.8, 4.4, 1.9, ST[5])
    c.hline(8, 14, 13, ST[6])

    # Wet Terracotta Clay Vase Being Thrown on Wheel-Head (x=8..15, y=4..12)
    vase_profile = {
        5: (9, 14),
        6: (10, 13),
        7: (9, 14),
        8: (8, 15),
        9: (8, 15),
        10: (8, 15),
        11: (9, 14),
        12: (9, 14),
    }
    for y, (vx0, vx1) in vase_profile.items():
        c.hline(vx0, vx1, y, CH[4])
        c.set(vx0, y, CH[2])
        c.set(vx1, y, CH[1])
        if vx1 - vx0 >= 4:
            c.hline(vx0 + 1, 11, y, CH[5])
            c.set(vx1 - 1, y, CH[3])
        c.set(vx0 + 1, y, CH[7] if y in (5, 8, 9) else CH[6])

    c.hline(10, 13, 4, CH[6])
    c.hline(10, 13, 5, CH[2])
    c.set(9, 5, CH[7])
    c.set(14, 5, CH[4])

    # Side Tool Shelf with Water Bowl & Yellow Potter's Sponge (x=16..20, y=6..10)
    c.rect(16, 7, 20, 10, GL[4])
    c.box_outline(16, 7, 20, 10, GL[2])
    c.hline(17, 19, 8, GL[6])
    c.rect(18, 6, 20, 8, YL[4])
    c.set(18, 6, YL[5])

    # Low Wooden Potter's Stool on right (x=22..29, y=18..29, Class A 4px seat top)
    c.box_outline(22, 18, 29, 22, WD[0])
    c.rect(23, 19, 28, 21, CD[5])
    c.hline(23, 28, 19, CD[6])
    c.hline(24, 26, 20, CH[5])  # wooden potter's rib scraper resting on stool!
    c.hline(23, 28, 22, WD[3])
    c.rect(23, 23, 24, 29, WD[3])
    c.vline(23, 23, 28, CD[4])
    c.rect(27, 23, 28, 29, WD[2])
    c.vline(25, 23, 26, WD[1])

    return c


# ---------------------------------------------------------------------------
# 10. mo2k-c09-composer-portraits (48x16, Class B)
# Nostalgic row of 3 gold-framed school music-room classical composer portrait
# plaques (Beethoven / Mozart / Bach vibe)
# ---------------------------------------------------------------------------
def gen_composer_portraits() -> Canvas:
    c = Canvas(48, 16)
    Y = R["yellow"]
    STN = R["stone"]
    KN = R["kinari"]
    PV = R["pavement"]
    W = R["white"]
    RD = R["red"]
    KW = R["kawara"]
    BR = R["brick"]
    K = R["kuro"]

    frames = [
        (1, 14, "beethoven"),
        (17, 30, "mozart"),
        (33, 46, "bach"),
    ]

    for x0, x1, who in frames:
        # 1px wall drop shadow on bottom & right
        c.hline(x0 + 1, x1 + 1, 15, PV[1])
        c.vline(x1 + 1, 2, 15, PV[1])

        # Ornate 2px Gilded Gold Frame (x0..x1, y=1..14)
        c.rect(x0, 1, x1, 14, Y[3])
        c.hline(x0, x1, 1, Y[4])
        c.vline(x0, 1, 14, Y[4])
        c.hline(x0, x1, 14, Y[0])
        c.vline(x1, 1, 14, Y[0])
        c.set(x0, 1, Y[5])
        c.set(x1, 1, Y[3])
        c.set(x0, 14, Y[2])
        c.box_outline(x0 + 1, 2, x1 - 1, 13, Y[2])
        c.hline(x0 + 1, x1 - 1, 2, Y[1])
        c.hline(x0 + 1, x1 - 1, 13, Y[4])

        ix0, ix1 = x0 + 2, x1 - 2

        if who == "beethoven":
            c.rect(ix0, 3, ix1, 12, PV[1])
            c.rect(ix0, 3, ix0 + 4, 8, PV[2])
            c.rect(ix0 + 1, 10, ix1 - 1, 12, K[1])
            c.vline(ix0 + 2, 10, 12, K[2])
            c.rect(ix0 + 4, 9, ix0 + 5, 11, W[6])
            c.set(ix0 + 4, 11, RD[3])
            c.set(ix0 + 5, 10, RD[2])
            # Wild windswept silver-grey Beethoven hair
            c.rect(ix0 + 2, 4, ix0 + 7, 7, STN[4])
            c.set(ix0 + 1, 5, STN[5])
            c.set(ix0 + 1, 6, STN[3])
            c.set(ix0 + 8, 5, STN[3])
            c.set(ix0 + 8, 7, STN[2])
            c.hline(ix0 + 3, ix0 + 6, 4, STN[6])
            # Intense frowning sepia face
            c.rect(ix0 + 3, 5, ix0 + 6, 8, KN[4])
            c.hline(ix0 + 3, ix0 + 6, 6, KN[2])
            c.set(ix0 + 4, 5, KN[5])
            c.set(ix0 + 6, 7, KN[2])

        elif who == "mozart":
            c.rect(ix0, 3, ix1, 12, BR[0])
            c.rect(ix0, 3, ix0 + 4, 8, BR[1])
            c.rect(ix0 + 1, 10, ix1 - 1, 12, RD[2])
            c.vline(ix0 + 2, 10, 12, RD[3])
            c.set(ix0 + 3, 10, Y[4])
            c.set(ix0 + 6, 10, Y[4])
            c.rect(ix0 + 4, 9, ix0 + 5, 12, W[6])
            c.set(ix0 + 5, 11, W[4])
            # Powdered white tie-wig with side ear-rolls
            c.rect(ix0 + 3, 4, ix0 + 6, 5, W[6])
            c.rect(ix0 + 2, 5, ix0 + 2, 7, W[5])
            c.rect(ix0 + 7, 5, ix0 + 7, 7, W[3])
            # Youthful sculpted Mozart face
            c.rect(ix0 + 3, 5, ix0 + 6, 8, KN[4])
            c.hline(ix0 + 3, ix0 + 5, 5, KN[5])
            c.set(ix0 + 3, 6, KN[2])
            c.set(ix0 + 5, 6, KN[2])
            c.set(ix0 + 4, 7, KN[5])
            c.vline(ix0 + 6, 6, 8, KN[3])

        else:  # bach
            c.rect(ix0, 3, ix1, 12, KW[1])
            c.rect(ix0, 3, ix0 + 4, 8, KW[2])
            c.rect(ix0 + 1, 10, ix1 - 1, 12, K[1])
            c.vline(ix0 + 2, 10, 12, KW[3])
            c.vline(ix0 + 4, 9, 11, W[6])
            c.vline(ix0 + 5, 9, 11, W[5])
            # Long curled baroque white peruke wig cascading onto shoulders
            c.rect(ix0 + 2, 4, ix0 + 7, 6, W[5])
            c.hline(ix0 + 3, ix0 + 6, 4, W[6])
            c.vline(ix0 + 2, 5, 9, W[6])
            c.vline(ix0 + 7, 5, 9, W[3])
            # Dignified sepia face
            c.rect(ix0 + 3, 5, ix0 + 6, 8, KN[4])
            c.set(ix0 + 4, 5, KN[5])
            c.set(ix0 + 3, 6, KN[2])
            c.set(ix0 + 5, 6, KN[2])
            c.hline(ix0 + 4, ix0 + 6, 8, KN[3])

        # Brass nameplate plaque centered on bottom frame rail
        c.hline(x0 + 4, x1 - 4, 13, Y[5])
        c.hline(x0 + 4, x1 - 4, 14, Y[2])

    return c


SPRITES = [
    ("mo2k-c09-grand-piano-mus", "3x3 (48x48)", "Class A", gen_grand_piano),
    ("mo2k-c09-upright-piano", "2x2 (32x32)", "Class A", gen_upright_piano),
    ("mo2k-c09-drum-kit-band", "3x2 (48x32)", "Class C", gen_drum_kit),
    ("mo2k-c09-music-stand-orch", "2x2 (32x32)", "Class C", gen_music_stand_orch),
    ("mo2k-c09-art-easel-canvas", "2x3 (32x48)", "Class C", gen_art_easel),
    ("mo2k-c09-plaster-bust-std", "2x3 (32x48)", "Class C", gen_plaster_bust),
    ("mo2k-c09-art-supply-table", "3x2 (48x32)", "Class A", gen_art_supply_table),
    ("mo2k-c09-drying-rack-art", "2x3 (32x48)", "Class C", gen_drying_rack),
    ("mo2k-c09-pottery-wheel-sch", "2x2 (32x32)", "Class A", gen_pottery_wheel),
    ("mo2k-c09-composer-portraits", "3x1 (48x16)", "Class B", gen_composer_portraits),
]


def build_preview_4x(rendered: list[tuple[str, str, str, Image.Image]], out_path: Path) -> None:
    cols = 5
    rows = 2
    cell_w = 240
    cell_h = 260
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 28, 42, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c09_b06 (Music, Art & Craft Studio 10) | 4x Nearest QA Sheet | fable-city.json",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (sid, dim_label, fclass, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + pad + row * cell_h

        draw.rectangle(
            [cx0 + 4, cy0 + 4, cx0 + cell_w - 5, cy0 + cell_h - 5],
            fill=(44, 42, 58, 255),
            outline=(87, 90, 108, 255),
        )

        up = img.resize((img.width * 4, img.height * 4), resample=Image.Resampling.NEAREST)
        bx = cx0 + (cell_w - up.width) // 2
        by = cy0 + 20 + (196 - up.height) // 2
        tile_sz = 16
        for ty in range(0, up.height, tile_sz):
            for tx in range(0, up.width, tile_sz):
                chk = (62, 60, 78, 255) if ((tx // tile_sz + ty // tile_sz) % 2 == 0) else (52, 50, 66, 255)
                draw.rectangle(
                    [
                        bx + tx,
                        by + ty,
                        min(bx + up.width - 1, bx + tx + tile_sz - 1),
                        min(by + up.height - 1, by + ty + tile_sz - 1),
                    ],
                    fill=chk,
                )

        for gx in range(0, up.width + 1, 64):
            draw.line([(bx + gx, by), (bx + gx, by + up.height)], fill=(96, 94, 114, 255))
        for gy in range(0, up.height + 1, 64):
            draw.line([(bx, by + gy), (bx + up.width, by + gy)], fill=(96, 94, 114, 255))

        sheet.alpha_composite(up, (bx, by))

        short_id = sid.replace("mo2k-c09-", "")
        draw.text((cx0 + 12, cy0 + cell_h - 38), short_id, fill=(252, 250, 244, 255), font=font)
        draw.text((cx0 + 12, cy0 + cell_h - 22), f"{dim_label}  [{fclass}]", fill=(185, 189, 188, 255), font=font)

    sheet.save(out_path, format="PNG")


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, str, Image.Image]] = []
    for sid, dim_label, fclass, fn in SPRITES:
        canvas = fn()
        out_file = PIECES_DIR / f"{sid}.png"
        canvas.verify_and_save(out_file)
        rendered.append((sid, dim_label, fclass, canvas.img))
        print(f"OK {out_file.name} ({canvas.w}x{canvas.h}, {fclass})")

    preview_path = BATCH_DIR / "preview_4x.png"
    build_preview_4x(rendered, preview_path)
    print(f"Saved 4x QA sheet: {preview_path}")


if __name__ == "__main__":
    main()
