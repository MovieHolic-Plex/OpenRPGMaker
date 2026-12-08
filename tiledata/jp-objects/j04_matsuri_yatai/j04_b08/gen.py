#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 pixel art generator for:
Japanese Summer Festival Objects — J04 (j04_matsuri_yatai), Batch j04_b08
(마츠리 광장·무대·구호소·미아보호소·안내 시설 10종)

Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, 0 pure black)
Perspective: Form-Class Physical-Depth 3/4 top-down orthographic (Classes A, B, C; zero baked-in people).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j04-stage-karaoke-sm", 4, 3, "A"),
    ("jp-j04-firstaid-tent", 3, 3, "A"),
    ("jp-j04-lostchild-booth", 3, 2, "A"),
    ("jp-j04-security-stand", 2, 2, "A"),
    ("jp-j04-festival-map-bd", 3, 2, "B"),
    ("jp-j04-coin-booth-fest", 3, 2, "A"),
    ("jp-j04-floodlight-tripod", 1, 3, "C"),
    ("jp-j04-cable-ramp-fest", 3, 1, "A"),
    ("jp-j04-fire-ext-stand", 2, 1, "C"),
    ("jp-j04-bike-park-fest", 3, 2, "C"),
]


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            h = h.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black in palette: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


P = load_palette()
CLEAR = (0, 0, 0, 0)
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if c[3] == 0:
                self.px[x, y] = CLEAR
            else:
                assert c[:3] in ALLOWED_RGB, f"Illegal color {c}"
                self.px[x, y] = (c[0], c[1], c[2], 255)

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
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        outline: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)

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

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x_min = int(math.floor(cx - rx - 1))
        x_max = int(math.ceil(cx + rx + 1))
        y_min = int(math.floor(cy - ry - 1))
        y_max = int(math.ceil(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / max(rx, 0.001)
                ny = (y - cy) / max(ry, 0.001)
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, c)

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x_min = int(math.floor(cx - rx - 1))
        x_max = int(math.ceil(cx + rx + 1))
        y_min = int(math.floor(cy - ry - 1))
        y_max = int(math.ceil(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / max(rx, 0.001)
                ny = (y - cy) / max(ry, 0.001)
                d = nx * nx + ny * ny
                if 0.68 <= d <= 1.08:
                    self.set(x, y, c)

    def save(self, item_id: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{item_id}.png"
        self.img.save(out)


# ---------------------------------------------------------------------------
# 1. jp-j04-stage-karaoke-sm (64x48, 4x3, Class A)
# Charming Japanese neighborhood matsuri outdoor wooden performance stage
# with red-white striped skirting, mic stand, glowing overhead bulbs, and speakers
# ---------------------------------------------------------------------------
def gen_stage_karaoke_sm() -> None:
    cv = Canvas(64, 48)
    wd = P["wood"]
    dw = P["darkwood"]
    cd = P["cedar"]
    fw = P["floorwood"]
    rd = P["red"]
    wh = P["white"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    og = P["orange"]
    nv = P["navy"]
    kr = P["kuro"]
    st = P["steel"]
    ap = P["asphalt"]
    cr = P["cream"]

    # Ground contact shadow (bottom-right bias)
    cv.rect(4, 44, 61, 46, ap[0])
    cv.rect(26, 45, 38, 47, ap[0])

    # Overhead wooden gantry / canopy roof eave at top (x=3..60, y=1..6, 5px 3/4 top cap)
    cv.box(3, 1, 60, 6, dw[1], cd[3])
    cv.rect(4, 2, 59, 3, cd[5])
    cv.hline(4, 59, 4, cd[4])
    cv.hline(4, 59, 5, cd[6])  # bright front edge of upper roof beam
    for rx in range(8, 57, 6):
        cv.vline(rx, 2, 4, cd[2])
    # Eave shadow & festive kohaku (red-white) upper valance (y=7..9)
    cv.hline(4, 59, 7, dw[0])
    for x in range(4, 60):
        band = ((x - 4) // 3) % 2
        if band == 0:
            cv.set(x, 8, rd[3])
            cv.set(x, 9, rd[2])
        else:
            cv.set(x, 8, wh[6])
            cv.set(x, 9, cw[3])

    # Backstage dark backdrop & festive curtain (x=6..57, y=10..20)
    cv.rect(6, 10, 57, 20, dw[1])
    # Side pleated kohaku curtains on backstage left (x=8..13) & right (x=50..55)
    for x in range(8, 14):
        c_top, c_bot = (rd[3], rd[1]) if (x % 2 == 0) else (wh[5], cw[2])
        cv.vline(x, 10, 15, c_top)
        cv.vline(x, 16, 20, c_bot)
    for x in range(50, 56):
        c_top, c_bot = (rd[3], rd[1]) if (x % 2 == 0) else (wh[5], cw[2])
        cv.vline(x, 10, 15, c_top)
        cv.vline(x, 16, 20, c_bot)

    # Central indigo matsuri banner board ("夏祭 / のど自慢" fan crest motif, x=15..48, y=11..19)
    cv.box(15, 11, 48, 19, cd[3], nv[1])
    cv.rect(16, 12, 47, 18, nv[2])
    cv.hline(16, 47, 12, nv[3])
    # Festive golden folding fan (扇) emblem in center of banner (x=28..35, y=13..18)
    cv.hline(29, 34, 14, yl[5])
    cv.hline(28, 35, 15, yl[4])
    cv.hline(29, 34, 16, rd[4])
    cv.hline(30, 33, 17, yl[3])
    cv.set(31, 18, cd[5])
    cv.set(32, 18, cd[5])
    # Decorative gold calligraphy strokes flanking the fan (left x=19..24, right x=39..44)
    cv.hline(19, 24, 14, cr[6])
    cv.vline(21, 13, 17, cr[5])
    cv.hline(20, 23, 16, cr[5])
    cv.hline(39, 44, 14, cr[6])
    cv.vline(41, 13, 17, cr[5])
    cv.hline(40, 43, 16, cr[5])

    # Left & Right sturdy cedar stage gantry pillars (x=4..6 and x=57..59, y=6..31)
    for px in (4, 57):
        cv.rect(px, 6, px + 2, 31, wd[1])
        cv.vline(px, 7, 30, cd[4])
        cv.vline(px + 1, 7, 30, cd[3])
        # Hanging red-white festival chouchin lantern on each pillar (y=12..16)
        lx = px + 3 if px < 30 else px - 3
        cv.hline(lx, lx + 1, 12, kr[1])
        cv.rect(lx, 13, lx + 1, 14, rd[4])
        cv.rect(lx, 15, lx + 1, 15, wh[6])
        cv.hline(lx, lx + 1, 16, yl[4])

    # Glowing string of overhead festival bulbs draping gently across y=10..12
    bulb_xs = [11, 17, 23, 29, 34, 40, 46, 52]
    cv.hline(7, 56, 10, kr[1])
    for i, bx in enumerate(bulb_xs):
        by = 11 if i in (0, 7) else 12
        cv.set(bx, by - 1, kr[2])
        bulb_col = yl[5] if (i % 2 == 0) else og[5]
        glow_col = yl[4] if (i % 2 == 0) else rd[4]
        cv.set(bx, by, bulb_col)
        cv.set(bx + 1, by, glow_col)

    # -----------------------------------------------------------------------
    # Class A 3/4 Wooden Stage Deck (x=2..61, y=21..33 -> 13px deep planar deck!)
    # -----------------------------------------------------------------------
    cv.box(2, 21, 61, 33, dw[1], cd[4])
    for py in range(22, 33):
        tone = cd[5] if (py % 3 == 0) else (cd[4] if (py % 3 == 1) else fw[4])
        cv.hline(3, 60, py, tone)
    # Subtle vertical plank join notches
    for jx in (14, 26, 38, 50):
        for jy in (23, 26, 29, 32):
            cv.set(jx + (jy % 2) * 3, jy, cd[2])
    # Warm center stage spotlight glow pool around mic stand
    cv.ellipse_fill(31.5, 27.5, 8.5, 3.6, cd[5])
    cv.ellipse_fill(31.5, 27.5, 5.5, 2.3, cd[6])
    # Crisp 1px front stage nosing & eave lip shadow
    cv.hline(3, 60, 33, cd[6])
    cv.hline(2, 61, 34, dw[1])

    # -----------------------------------------------------------------------
    # Front Red-and-White Striped Kohaku Stage Skirting (x=2..61, y=35..44)
    # -----------------------------------------------------------------------
    cv.box(2, 35, 61, 44, dw[1], rd[2])
    # Golden braided cord trim along top of skirt (y=35)
    for x in range(3, 61):
        cv.set(x, 35, yl[4] if (x % 2 == 0) else yl[3])
    # Vertical 3px red / 3px white kohaku pleated fabric stripes (y=36..43)
    for x in range(3, 61):
        seg = (x - 3) // 3
        sub = (x - 3) % 3
        if seg % 2 == 0:
            c_top = rd[4] if sub == 0 else (rd[3] if sub == 1 else rd[2])
            c_bot = rd[2] if sub < 2 else rd[1]
        else:
            c_top = wh[6] if sub == 0 else (wh[5] if sub == 1 else cw[3])
            c_bot = cw[3] if sub < 2 else cw[1]
        cv.vline(x, 36, 41, c_top)
        cv.vline(x, 42, 43, c_bot)
    cv.hline(2, 61, 44, dw[0])

    # Central 2-step wooden access stairs in front of stage (x=26..37, y=34..46)
    # Upper step (y=34..39: 3px tread + 2px riser)
    cv.box(26, 34, 37, 39, dw[1], cd[3])
    cv.rect(27, 35, 36, 36, cd[5])
    cv.hline(27, 36, 37, cd[6])
    cv.hline(27, 36, 38, dw[3])
    # Lower step (y=39..45: 3px tread + 2px riser)
    cv.box(26, 39, 37, 45, dw[1], cd[3])
    cv.rect(27, 40, 36, 41, cd[5])
    cv.hline(27, 36, 42, cd[6])
    cv.rect(27, 43, 36, 44, dw[3])

    # -----------------------------------------------------------------------
    # Stage Equipment: Twin PA Speakers, Center Chrome Mic Stand & Floor Monitor
    # -----------------------------------------------------------------------
    def draw_pa_speaker(sx: int, sy: int) -> None:
        # 8x14 Class A PA speaker box: 4px 3/4 top face (sy..sy+3) + 10px front grille (sy+4..sy+13)
        cv.rect(sx + 1, sy + 13, sx + 8, sy + 14, wd[1])  # deck shadow
        cv.box(sx, sy, sx + 7, sy + 13, kr[0], kr[2])
        # 3/4 top face
        cv.rect(sx + 1, sy + 1, sx + 6, sy + 2, kr[4])
        cv.hline(sx + 1, sx + 6, sy + 3, kr[5])  # front edge highlight
        # Front acoustic mesh & woofer/tweeter cones
        cv.rect(sx + 1, sy + 4, sx + 6, sy + 12, kr[1])
        # Tweeter horn
        cv.hline(sx + 2, sx + 5, sy + 5, kr[3])
        cv.set(sx + 3, sy + 5, st[5])
        cv.set(sx + 4, sy + 5, st[4])
        # Lower woofer ring
        cv.rect(sx + 2, sy + 7, sx + 5, sy + 10, kr[3])
        cv.rect(sx + 3, sy + 8, sx + 4, sy + 9, st[4])
        cv.set(sx + 3, sy + 8, st[6])
        # Tiny green power LED
        cv.set(sx + 6, sy + 11, P["green"][4])

    draw_pa_speaker(6, 17)
    draw_pa_speaker(50, 17)

    # Slanted black floor wedge monitor left of mic (x=21..26, y=28..31)
    cv.box(21, 28, 26, 31, kr[0], kr[2])
    cv.hline(22, 25, 29, kr[4])
    cv.hline(22, 25, 30, kr[1])

    # Small lyric book / music stand right of mic (x=37..41, y=21..29)
    cv.hline(38, 40, 29, kr[1])
    cv.vline(39, 24, 29, kr[2])
    cv.box(37, 21, 41, 24, kr[1], wh[6])
    cv.set(38, 22, kr[3])
    cv.set(40, 22, rd[3])

    # Center Chrome Microphone on Round Weighted Stand (x=30..33, y=15..30)
    cv.rect(30, 29, 33, 30, kr[1])
    cv.hline(31, 32, 29, st[4])  # base disk shine
    cv.vline(31, 18, 28, st[5])  # vertical chrome stand pole
    cv.vline(32, 18, 28, kr[2])  # stand shadow line
    # Angled mic clip & dynamic silver mesh mic capsule
    cv.set(31, 17, kr[1])
    cv.set(31, 16, st[6])
    cv.set(32, 16, st[5])
    cv.set(31, 15, wh[6])
    cv.set(32, 15, rd[4])  # festive red windscreen pop band

    cv.save("jp-j04-stage-karaoke-sm")


# ---------------------------------------------------------------------------
# 2. jp-j04-firstaid-tent (48x48, 3x3, Class A)
# Clean white Japanese festival first-aid tent marked with a crisp green cross
# banner, folding cot, and medical supply table inside
# ---------------------------------------------------------------------------
def gen_firstaid_tent() -> None:
    cv = Canvas(48, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    gr = P["green"]
    st = P["steel"]
    rd = P["red"]
    bl = P["blue"]
    gl = P["glass"]
    ap = P["asphalt"]
    kr = P["kuro"]

    # Ground contact shadow under tent footprint
    cv.rect(4, 44, 45, 46, ap[0])

    # Shaded interior space behind tent poles (x=5..42, y=20..44)
    cv.rect(5, 20, 42, 33, cw[0])  # deep shaded back canvas drape
    cv.rect(6, 21, 41, 31, cw[1])
    # Subtle rear tent frame crossbar & canvas seam
    cv.hline(6, 41, 21, st[2])
    cv.vline(24, 21, 31, cw[0])
    # Shaded tent ground floor pad area (x=6..42, y=33..44)
    cv.rect(6, 33, 42, 44, ap[1])
    cv.hline(6, 42, 33, ap[0])

    # Rear vertical tent legs (x=7, x=40, y=20..41)
    cv.vline(7, 20, 40, st[2])
    cv.vline(40, 20, 40, st[2])

    # -----------------------------------------------------------------------
    # Interior Left: Folding Medical Cot (x=7..23, y=29..43)
    # -----------------------------------------------------------------------
    cv.rect(8, 42, 24, 43, ap[0])  # cot shadow
    # Crossed aluminum folding legs under cot (y=38..42)
    cv.line(9, 38, 12, 42, st[4])
    cv.line(12, 38, 9, 42, st[3])
    cv.line(19, 38, 22, 42, st[4])
    cv.line(22, 38, 19, 42, st[3])
    # 3/4 Rectangular Cot Bed (7px top mattress y=29..35 + 2px frame edge y=36..37)
    cv.box(7, 29, 23, 37, cw[0], wh[5])
    cv.rect(8, 30, 22, 34, wh[6])
    cv.hline(8, 22, 35, cw[4])  # mattress front edge
    cv.hline(8, 22, 36, st[3])  # steel rail
    # Plump white pillow at head of cot (x=8..11, y=30..34)
    cv.box(8, 30, 11, 34, cw[2], wh[6])
    cv.hline(9, 10, 31, wh[6])
    # Folded clean medical green blanket across foot of cot (x=16..22, y=30..35)
    cv.rect(16, 30, 22, 34, gr[4])
    cv.vline(16, 30, 34, gr[5])
    cv.hline(16, 22, 35, gr[2])

    # -----------------------------------------------------------------------
    # Interior Right: Medical Supply Table (x=26..41, y=27..43)
    # -----------------------------------------------------------------------
    cv.rect(27, 42, 42, 43, ap[0])
    # Steel table legs (y=38..42)
    cv.vline(27, 38, 42, st[4])
    cv.vline(28, 38, 41, st[2])
    cv.vline(39, 38, 42, st[4])
    cv.vline(40, 38, 41, st[2])
    # White cloth-draped 3/4 medical table (6px top y=27..32 + 5px front drape y=33..37)
    cv.box(26, 27, 41, 37, cw[0], wh[5])
    cv.rect(27, 28, 40, 31, wh[6])
    cv.hline(27, 40, 32, cw[5])  # front table edge
    cv.rect(27, 33, 40, 36, cw[3])  # hanging white cloth skirt
    cv.hline(27, 40, 33, cw[2])
    # Tiny green cross printed on table cloth front
    cv.hline(32, 34, 35, gr[3])
    cv.vline(33, 34, 36, gr[3])

    # Medical items ON the supply table:
    # 1) White First-Aid Box (救急箱, x=27..33, y=24..29)
    cv.box(27, 24, 33, 29, cw[1], wh[6])
    cv.hline(28, 32, 25, wh[6])  # 3/4 lid top
    cv.hline(28, 32, 26, cw[3])  # lid seam
    cv.set(30, 23, st[3])  # handle
    # Crisp red/green cross on first-aid box front
    cv.hline(29, 31, 28, rd[3])
    cv.vline(30, 27, 29, rd[3])
    # 2) Cool blue Hydration Water Jug / Cooler (x=35..39, y=22..29)
    cv.box(35, 22, 39, 29, bl[1], bl[4])
    cv.hline(36, 38, 22, wh[6])  # white cooler lid
    cv.hline(36, 38, 23, wh[5])
    cv.rect(36, 24, 38, 27, bl[4])
    cv.vline(36, 24, 27, gl[5])
    cv.set(37, 28, wh[6])  # tap spigot

    # -----------------------------------------------------------------------
    # Class A Clean White 3/4 Pitched Tent Canopy Roof (x=2..45, y=2..20)
    # Strict vertical side edges (no trapezoid narrowing!)
    # -----------------------------------------------------------------------
    cv.box(2, 2, 45, 20, cw[0], wh[5])
    # Upper sunlit roof deck / rear slope (y=3..7)
    cv.rect(3, 3, 44, 7, wh[6])
    # Subtle horizontal ridge seam at y=7
    cv.hline(3, 44, 7, cw[4])
    # Front-facing 3/4 sloped white canvas roof plane (y=8..14 -> total 13px roof top!)
    cv.rect(3, 8, 44, 11, wh[6])
    cv.rect(3, 12, 44, 14, wh[5])
    # Subtle canvas panel seam lines (vertical orthographic panel seams)
    for sx in (16, 31):
        cv.vline(sx, 3, 14, cw[3])
    # Bright 1px front roof eave fold (y=15)
    cv.hline(3, 44, 15, wh[6])
    # Front hanging canvas valance skirt (y=16..19)
    cv.rect(3, 16, 44, 19, cw[4])
    cv.hline(3, 44, 19, cw[2])
    # Green safety trim stripe along bottom of valance
    cv.hline(3, 44, 18, gr[3])

    # Small green cross badges on left/right valance corners
    for cx in (6, 41):
        cv.hline(cx - 1, cx + 1, 17, gr[3])
        cv.vline(cx, 16, 18, gr[3])

    # Central Crisp Green-Cross First-Aid Banner ("＋ 救護所", x=11..36, y=12..20)
    cv.box(11, 12, 36, 20, gr[2], wh[6])
    cv.rect(12, 13, 35, 19, wh[6])
    # Iconic 6x6 Crisp Safety Green Cross (2px arms, 2x2 white corner cutouts: x=13..18, y=13..18)
    cv.rect(15, 13, 16, 18, gr[3])
    cv.rect(13, 15, 18, 16, gr[3])
    cv.rect(15, 15, 16, 16, gr[4])
    # Crisp dark-green pixel kanji strokes ("救 護") on right of banner (x=21..33, y=14..18)
    # Character 1 (x=21..25)
    cv.hline(21, 25, 15, gr[1])
    cv.vline(23, 14, 18, gr[1])
    cv.set(21, 17, gr[2])
    cv.set(25, 17, gr[2])
    # Character 2 (x=28..33)
    cv.vline(28, 14, 18, gr[1])
    cv.hline(30, 33, 14, gr[1])
    cv.rect(30, 16, 33, 18, gr[2])
    cv.set(31, 17, wh[6])

    # Front Left & Right Steel Tent Legs (x=3..4 and x=43..44, y=20..45)
    for lx in (3, 43):
        cv.vline(lx, 20, 44, st[5])
        cv.vline(lx + 1, 20, 44, st[2])
        cv.hline(lx - 1, lx + 2, 45, kr[2])  # weighted base plate

    cv.save("jp-j04-firstaid-tent")


# ---------------------------------------------------------------------------
# 3. jp-j04-lostchild-booth (48x32, 3x2, Class A)
# Friendly yellow-bannered Japanese festival lost-child & information counter
# tent with desk lamp, megaphone, and neighborhood map board
# ---------------------------------------------------------------------------
def gen_lostchild_booth() -> None:
    cv = Canvas(48, 32)
    yl = P["yellow"]
    og = P["orange"]
    wh = P["white"]
    cw = P["coolwhite"]
    cd = P["cedar"]
    dw = P["darkwood"]
    cr = P["cream"]
    nv = P["navy"]
    bl = P["blue"]
    rd = P["red"]
    gr = P["green"]
    pk = P["pink"]
    st = P["steel"]
    ap = P["asphalt"]

    # Ground contact shadow
    cv.rect(4, 29, 45, 30, ap[0])

    # Shaded interior space behind counter (x=4..43, y=11..20)
    cv.rect(4, 11, 43, 20, nv[0])
    cv.rect(5, 12, 42, 19, nv[1])

    # -----------------------------------------------------------------------
    # Interior Back Wall: Neighborhood Map Board (x=7..23, y=12..18) & Notice Clip
    # -----------------------------------------------------------------------
    cv.box(7, 12, 23, 18, cd[2], cr[5])
    cv.rect(8, 13, 22, 17, cr[6])
    # Map details: winding blue river, green park patch, roads, red booth pin
    cv.line(9, 13, 14, 17, bl[4])
    cv.line(10, 13, 15, 17, bl[5])
    cv.rect(17, 13, 20, 15, gr[4])
    cv.hline(8, 22, 15, cr[3])
    cv.set(16, 15, rd[3])  # "You are here" red pin
    cv.set(12, 14, og[4])

    # Friendly hanging notice clipboard / clock on right back wall (x=27..33, y=12..17)
    cv.box(27, 12, 33, 17, cd[3], wh[5])
    cv.hline(28, 32, 13, yl[4])
    cv.hline(28, 31, 15, bl[3])

    # -----------------------------------------------------------------------
    # Cheerful Yellow-and-White Canopy Roof & Friendly Banner (x=2..45, y=1..12)
    # -----------------------------------------------------------------------
    cv.box(2, 1, 45, 11, yl[0], yl[4])
    # 8px deep 3/4 yellow-and-white striped canopy roof top (y=2..8)
    for x in range(3, 45):
        band = ((x - 3) // 4) % 2
        if band == 0:
            cv.vline(x, 2, 4, yl[5])
            cv.vline(x, 5, 7, yl[4])
            cv.set(x, 8, yl[5])
        else:
            cv.vline(x, 2, 4, wh[6])
            cv.vline(x, 5, 7, wh[5])
            cv.set(x, 8, wh[6])
    # Scalloped front valance (y=9..11)
    for x in range(3, 45):
        band = ((x - 3) // 4) % 2
        c_val = yl[3] if band == 0 else cw[3]
        cv.vline(x, 9, 10, c_val)
        if (x % 2) == 0:
            cv.set(x, 11, yl[2] if band == 0 else cw[2])

    # Friendly Yellow Banner Sign ("迷子・案内", x=12..35, y=7..12)
    cv.box(12, 7, 35, 12, og[1], yl[5])
    cv.rect(13, 8, 34, 11, yl[5])
    # Cute blue info icon badge on left (x=14..17, y=8..11)
    cv.rect(14, 8, 17, 11, bl[3])
    cv.set(15, 8, wh[6])
    cv.vline(15, 10, 11, wh[6])
    # Dark navy pixel kanji strokes ("迷子・案内", x=19..33, y=8..10)
    cv.hline(19, 22, 8, nv[1])
    cv.hline(19, 22, 10, nv[1])
    cv.vline(21, 8, 10, nv[1])
    cv.set(24, 9, rd[3])
    cv.hline(26, 29, 8, nv[1])
    cv.rect(27, 9, 28, 10, nv[1])
    cv.box(31, 8, 33, 10, nv[1], yl[5])

    # Left & Right Steel Tent Poles (x=3..4, x=43..44, y=11..29)
    for lx in (3, 43):
        cv.vline(lx, 11, 29, st[5])
        cv.vline(lx + 1, 11, 29, st[2])

    # -----------------------------------------------------------------------
    # Class A Front Information Counter (x=5..42, y=19..29)
    # 5px deep 3/4 counter top (y=19..23) + 6px yellow front skirt (y=24..29)
    # -----------------------------------------------------------------------
    cv.box(5, 19, 42, 29, yl[0], yl[4])
    # Counter tabletop (clean warm cream laminate top y=19..22 + 1px front edge y=23)
    cv.rect(6, 19, 41, 22, cr[5])
    cv.hline(6, 41, 23, cr[6])
    # Warm yellow festival skirt front face (y=24..28)
    cv.rect(6, 24, 41, 28, yl[4])
    cv.hline(6, 41, 24, og[2])  # eave shadow under counter lip
    for px in range(9, 40, 4):
        cv.vline(px, 25, 28, yl[3])
    # Central friendly white circle/plaque emblem on skirt (x=20..27, y=25..28)
    cv.box(20, 25, 27, 28, og[2], wh[6])
    cv.hline(22, 25, 26, rd[3])
    cv.hline(23, 24, 27, yl[4])

    # -----------------------------------------------------------------------
    # Props ON the Counter: Desk Lamp, Logbook/Flyers, Red-White Megaphone
    # -----------------------------------------------------------------------
    # 1) Warm Desk Lamp on left (x=7..12, y=14..21)
    cv.hline(8, 10, 21, st[3])  # base
    cv.vline(8, 16, 20, st[4])  # neck
    cv.rect(8, 14, 11, 16, og[3])  # warm shade
    cv.hline(9, 10, 14, yl[5])
    cv.hline(9, 12, 17, yl[5])  # bulb glow
    cv.rect(9, 19, 13, 21, cr[6])  # lit pool on desk

    # 2) Lost-child Logbook & Colorful Festival Flyers (x=16..27, y=19..22)
    cv.box(16, 19, 21, 22, cd[2], wh[6])
    cv.vline(18, 19, 22, cw[3])
    cv.rect(23, 19, 25, 21, pk[4])  # pink pamphlet stack
    cv.rect(26, 19, 28, 21, bl[4])  # blue map leaflet stack

    # 3) Classic Red-and-White Festival Megaphone (拡声器, x=31..39, y=16..21)
    cv.vline(33, 20, 21, rd[2])  # pistol handle resting on counter
    cv.rect(31, 18, 33, 19, rd[3])  # rear battery housing
    cv.rect(34, 17, 36, 20, wh[6])  # flared white cone mid
    cv.vline(37, 16, 20, wh[5])
    cv.vline(38, 16, 20, rd[4])  # red flared front rim
    cv.vline(39, 17, 19, rd[2])

    cv.save("jp-j04-lostchild-booth")


# ---------------------------------------------------------------------------
# 4. jp-j04-security-stand (32x32, 2x2, Class A)
# Compact Japanese festival traffic-control post holding glowing red LED
# traffic batons, yellow safety helmet, folding stool, and directional arrow sign
# ---------------------------------------------------------------------------
def gen_security_stand() -> None:
    cv = Canvas(32, 32)
    nv = P["navy"]
    bl = P["blue"]
    yl = P["yellow"]
    og = P["orange"]
    rd = P["red"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    ap = P["asphalt"]
    gr = P["green"]

    # Ground contact shadows
    cv.rect(3, 28, 20, 30, ap[0])
    cv.rect(20, 26, 30, 30, ap[0])

    # -----------------------------------------------------------------------
    # Back-Right: Directional Arrow Sign on Steel Pole (x=18..30, y=2..26)
    # -----------------------------------------------------------------------
    cv.rect(21, 24, 28, 26, st[2])  # weighted base plate
    cv.hline(22, 27, 24, st[4])
    cv.vline(24, 11, 25, st[5])  # vertical chrome sign pole
    cv.vline(25, 11, 25, st[2])
    # Framed Blue-and-White Directional Arrow Signboard ("➡", x=18..30, y=2..11)
    cv.box(18, 2, 30, 11, nv[0], wh[6])
    cv.hline(19, 29, 2, st[5])  # slim 3/4 top cap bezel
    cv.rect(19, 3, 29, 10, bl[3])
    cv.hline(19, 29, 3, bl[4])
    # Bold crisp white right-pointing directional arrow inside sign (y=5..8)
    cv.hline(20, 27, 6, wh[6])
    cv.hline(20, 27, 7, wh[6])
    cv.vline(25, 4, 9, wh[6])
    cv.vline(26, 5, 8, wh[6])
    cv.set(28, 6, wh[6])
    cv.set(28, 7, wh[6])

    # -----------------------------------------------------------------------
    # Left/Center: Class A Compact Guard Post Desk / Equipment Cabinet (x=2..19, y=12..29)
    # 6px deep 3/4 tabletop (y=12..17) + 1px lip + 11px front safety cabinet (y=18..29)
    # -----------------------------------------------------------------------
    cv.box(2, 12, 19, 29, nv[0], nv[2])
    # 3/4 steel/laminate tabletop (y=13..16) + bright front lip (y=17)
    cv.rect(3, 13, 18, 16, cw[4])
    cv.hline(3, 18, 13, cw[5])
    cv.hline(3, 18, 17, wh[6])  # front lip highlight
    cv.hline(3, 18, 18, nv[0])  # under-lip shadow

    # Front safety cabinet face (y=19..28) with reflective yellow-white hazard stripe
    cv.rect(3, 19, 18, 28, nv[2])
    for x in range(3, 19):
        c_str = yl[4] if (((x - 3) // 2) % 2 == 0) else wh[6]
        cv.set(x, 20, c_str)
        cv.set(x, 21, yl[3] if c_str == yl[4] else cw[3])
    # Lower storage compartment door seam & green safety cross badge
    cv.box(5, 23, 16, 27, nv[1], nv[3])
    cv.hline(9, 11, 25, gr[4])
    cv.vline(10, 24, 26, gr[4])

    # -----------------------------------------------------------------------
    # Props ON Guard Stand: Yellow Safety Helmet & Twin Glowing Red LED Batons
    # -----------------------------------------------------------------------
    # 1) Yellow Safety Helmet (安全ヘルメット, x=3..10, y=8..15) with crisp yellow-umber contour
    cv.ellipse_fill(6.8, 11.8, 3.6, 3.0, yl[1])
    cv.ellipse_fill(6.8, 11.8, 2.8, 2.2, yl[4])
    cv.ellipse_fill(6.4, 11.0, 1.9, 1.4, yl[5])
    cv.hline(3, 10, 14, yl[2])  # helmet rim contour
    cv.hline(4, 9, 13, yl[4])   # lower dome
    cv.hline(5, 10, 14, yl[5])  # front visor peak
    cv.hline(5, 8, 12, gr[3])   # green safety stripe

    # 2) Twin Glowing Red LED Traffic Batons (誘導灯, x=11..17, y=3..15) in rack block
    cv.box(11, 13, 17, 15, kr[0], kr[2])  # heavy baton holder block on tabletop
    for bx, top_y in ((12, 3), (15, 4)):
        # Dark grip handle (2px wide: bx..bx+1, y=11..13)
        cv.rect(bx, 11, bx + 1, 13, kr[1])
        cv.hline(bx, bx + 1, 10, st[5])  # chrome collar ring
        # Glowing red-orange LED wand tube (bx..bx+1, top_y..9)
        cv.vline(bx, top_y, 9, rd[4])
        cv.vline(bx + 1, top_y, 9, rd[3])
        cv.vline(bx, top_y + 1, 8, og[5])  # bright warm LED core
        cv.set(bx, top_y, wh[6])           # white LED tip cap
        cv.set(bx + 1, top_y, rd[4])

    # -----------------------------------------------------------------------
    # Right-Front: Compact Folding Guard Stool (x=20..29, y=19..29)
    # -----------------------------------------------------------------------
    # Crossed tubular steel folding legs (y=23..29)
    cv.line(21, 23, 28, 29, st[4])
    cv.line(28, 23, 21, 29, st[3])
    cv.line(22, 23, 27, 28, st[2])
    # 4px 3/4 padded navy canvas seat top (y=19..22) + 1px front trim (y=23)
    cv.box(20, 19, 29, 23, nv[0], nv[3])
    cv.rect(21, 20, 28, 21, nv[4])
    cv.hline(21, 28, 22, st[5])  # chrome front seat rail

    cv.save("jp-j04-security-stand")


# ---------------------------------------------------------------------------
# 5. jp-j04-festival-map-bd (48x32, 3x2, Class B)
# Illuminated wooden Japanese festival venue directory board illustrating
# yatai row colors, yagura center, restrooms, and fireworks riverfront
# ---------------------------------------------------------------------------
def gen_festival_map_bd() -> None:
    cv = Canvas(48, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    cr = P["cream"]
    yl = P["yellow"]
    og = P["orange"]
    rd = P["red"]
    bl = P["blue"]
    gr = P["green"]
    pk = P["pink"]
    wh = P["white"]
    ap = P["asphalt"]
    nv = P["navy"]

    # Ground contact shadows under timber plinth feet
    cv.rect(4, 29, 13, 30, ap[0])
    cv.rect(35, 29, 44, 30, ap[0])
    cv.hline(13, 35, 29, ap[0])

    # -----------------------------------------------------------------------
    # Class B Hybrid: Sturdy 3/4 Timber Roof Hood at Top (x=2..45, y=1..6)
    # -----------------------------------------------------------------------
    cv.box(2, 1, 45, 6, dw[1], wd[3])
    cv.rect(3, 2, 44, 3, cd[5])  # sunlit upper cedar shingle slope
    cv.hline(3, 44, 4, cd[4])
    for rx in range(5, 44, 4):
        cv.vline(rx, 2, 4, wd[2])  # shingle ribs
    cv.hline(3, 44, 5, cd[6])  # bright front roof fascia edge
    cv.hline(3, 44, 6, dw[0])  # eave shadow

    # Heavy Cedar Side Pillars (x=5..7 and x=40..42, y=6..28) & Lower Crossbar
    for px in (5, 40):
        cv.rect(px, 6, px + 2, 28, dw[1])
        cv.vline(px, 7, 27, cd[4])
        cv.vline(px + 1, 7, 27, wd[3])
    cv.box(4, 25, 11, 29, dw[0], wd[3])  # left 3/4 base foot block
    cv.hline(5, 10, 26, cd[5])
    cv.hline(5, 10, 27, cd[6])
    cv.box(36, 25, 43, 29, dw[0], wd[3])  # right 3/4 base foot block
    cv.hline(37, 42, 26, cd[5])
    cv.hline(37, 42, 27, cd[6])
    cv.rect(8, 24, 39, 25, wd[2])  # lower frame rail

    # -----------------------------------------------------------------------
    # Slim Illuminated Venue Map Panel (x=8..39, y=7..23)
    # -----------------------------------------------------------------------
    cv.box(8, 7, 39, 24, dw[1], cr[5])
    cv.rect(9, 8, 38, 23, cr[6])

    # Three warm overhead LED downlights tucked under eave casting glow (y=6..8)
    for lx in (14, 24, 33):
        cv.hline(lx - 1, lx + 1, 6, yl[5])
        cv.hline(lx - 2, lx + 2, 7, yl[5])

    # Crimson header banner ("夏祭会場案内", x=9..38, y=8..10)
    cv.rect(9, 8, 38, 10, rd[3])
    for tx in (13, 17, 21, 26, 30, 34):
        cv.hline(tx, tx + 2, 9, wh[6])
    cv.set(10, 9, yl[5])
    cv.set(37, 9, yl[5])

    # Top of map: Fireworks Riverfront (winding blue river y=11..13 + fireworks bursts!)
    cv.rect(9, 11, 38, 13, nv[1])  # night sky riverfront header strip
    cv.hline(9, 38, 13, bl[4])     # shimmering river channel
    cv.hline(12, 35, 12, bl[3])
    # Tiny golden & pink firework bursts over river!
    for fx, fc in ((13, yl[5]), (24, pk[4]), (34, og[5])):
        cv.set(fx, 11, wh[6])
        cv.set(fx - 1, 11, fc)
        cv.set(fx + 1, 11, fc)
        cv.set(fx, 12, fc)

    # Map pathways (warm sand paths crossing at center plaza)
    cv.rect(10, 17, 30, 18, cr[4])
    cv.rect(19, 14, 21, 22, cr[4])
    # Green shrine grove patches in corners
    cv.rect(10, 14, 13, 16, gr[4])
    cv.rect(26, 14, 29, 16, gr[4])

    # Central Yagura Tower Icon in Plaza (x=18..22, y=15..19)
    cv.box(18, 16, 22, 19, rd[2], rd[4])
    cv.rect(19, 15, 21, 17, yl[5])  # glowing yagura lantern top

    # Colorful Yatai Rows flanking the avenues (red, blue, yellow, pink 2x2 stall blocks)
    yatai_blocks = [
        (11, 19, rd[4]),
        (14, 19, bl[4]),
        (11, 21, yl[4]),
        (14, 21, pk[4]),
        (24, 19, og[4]),
        (27, 19, rd[4]),
        (24, 21, bl[4]),
        (27, 21, gr[4]),
    ]
    for bx, by, bc in yatai_blocks:
        cv.rect(bx, by, bx + 1, by + 1, bc)

    # Right-side Legend Sidebar (x=31..38, y=14..23): Restrooms, First-Aid, You Are Here
    cv.vline(31, 14, 23, cr[3])
    # Blue/Pink WC restroom icon (y=15..16)
    cv.set(33, 15, bl[3])
    cv.set(34, 15, pk[3])
    cv.hline(36, 37, 15, nv[2])
    # Green Cross first-aid icon (y=18..19)
    cv.set(33, 18, gr[3])
    cv.set(34, 18, gr[3])
    cv.hline(36, 37, 18, nv[2])
    # Red "You Are Here" (現在地) marker (y=21..22)
    cv.rect(33, 21, 34, 22, rd[3])
    cv.hline(36, 37, 21, rd[2])
    # Corresponding red "You Are Here" dot at bottom entrance of map
    cv.set(20, 22, rd[3])

    cv.save("jp-j04-festival-map-bd")


# ---------------------------------------------------------------------------
# 6. jp-j04-coin-booth-fest (48x32, 3x2, Class A)
# Striped festival coupon-ticket exchange wooden booth with glowing '食券'
# sign, cash box, and neatly stacked colored ticket strips
# ---------------------------------------------------------------------------
def gen_coin_booth_fest() -> None:
    cv = Canvas(48, 32)
    rd = P["red"]
    wh = P["white"]
    cw = P["coolwhite"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    yl = P["yellow"]
    og = P["orange"]
    bl = P["blue"]
    gr = P["green"]
    pk = P["pink"]
    cr = P["cream"]
    st = P["steel"]
    ap = P["asphalt"]

    # Ground contact shadow
    cv.rect(4, 29, 45, 30, ap[0])

    # Shaded wooden booth interior (x=5..42, y=10..18)
    cv.rect(5, 10, 42, 18, dw[1])
    # Back-wall wooden price plaque ("100円 / 500円", x=9..23, y=11..16)
    cv.box(9, 11, 23, 16, wd[2], cr[5])
    cv.hline(11, 15, 12, rd[3])
    cv.hline(17, 21, 12, bl[3])
    cv.hline(11, 15, 14, wd[2])
    cv.hline(17, 21, 14, wd[2])
    # Back-wall ticket cubby rack (x=27..38, y=11..16)
    cv.box(27, 11, 38, 16, wd[2], dw[2])
    cv.vline(31, 12, 15, cd[3])
    cv.vline(35, 12, 15, cd[3])
    cv.hline(28, 30, 14, pk[4])
    cv.hline(32, 34, 14, yl[4])
    cv.hline(36, 37, 14, bl[4])

    # -----------------------------------------------------------------------
    # Class A Red-and-White Kohaku Striped Awning Roof (x=3..44, y=3..11)
    # -----------------------------------------------------------------------
    cv.box(3, 3, 44, 10, rd[0], rd[3])
    for x in range(4, 44):
        band = ((x - 4) // 4) % 2
        if band == 0:
            cv.vline(x, 4, 6, rd[4])
            cv.vline(x, 7, 8, rd[3])
            cv.vline(x, 9, 10, rd[2])
        else:
            cv.vline(x, 4, 6, wh[6])
            cv.vline(x, 7, 8, wh[5])
            cv.vline(x, 9, 10, cw[3])
    cv.hline(4, 43, 8, wh[6])  # crisp front awning fold highlight

    # Glowing Rooftop Lantern Signboard ("食 券", x=15..32, y=0..6)
    cv.box(15, 0, 32, 6, dw[1], yl[5])
    cv.hline(16, 31, 0, cd[5])  # top wood trim
    cv.rect(16, 1, 31, 5, cr[6])
    cv.hline(16, 31, 1, yl[5])  # warm glowing backlight
    # Bold crimson pixel kanji "食" (x=18..22, y=1..5)
    cv.hline(19, 21, 1, rd[3])
    cv.set(18, 2, rd[3])
    cv.set(22, 2, rd[3])
    cv.rect(19, 3, 21, 4, rd[2])
    cv.set(19, 5, rd[3])
    cv.set(21, 5, rd[3])
    # Bold crimson pixel kanji "券" (x=25..29, y=1..5)
    cv.hline(25, 29, 2, rd[3])
    cv.vline(27, 1, 3, rd[3])
    cv.hline(26, 28, 4, rd[2])
    cv.set(25, 5, rd[3])
    cv.set(28, 5, rd[3])

    # Cedar Wooden Side Posts & Hanging Chouchin Lanterns (x=4..6, x=41..43)
    for px in (4, 41):
        cv.rect(px, 10, px + 2, 29, dw[1])
        cv.vline(px + 1, 11, 28, cd[4])
    for lx in (7, 39):
        cv.hline(lx, lx + 1, 11, dw[0])
        cv.rect(lx, 12, lx + 1, 13, rd[4])
        cv.rect(lx, 14, lx + 1, 14, wh[6])
        cv.hline(lx, lx + 1, 15, yl[5])

    # -----------------------------------------------------------------------
    # Class A 3/4 Wooden Exchange Counter & Striped Booth Skirt (x=4..43, y=18..29)
    # -----------------------------------------------------------------------
    cv.box(4, 18, 43, 29, dw[1], cd[4])
    # 5px deep 3/4 wooden counter top (y=18..22) + 1px front lip (y=23)
    cv.rect(5, 18, 42, 21, cd[5])
    cv.hline(5, 42, 22, cd[4])
    cv.hline(5, 42, 23, cd[6])  # bright front counter edge
    cv.hline(5, 42, 24, dw[1])  # under-counter shadow

    # Front Wooden-Framed Kohaku Striped Skirt (y=25..28)
    for x in range(6, 42):
        band = ((x - 6) // 3) % 2
        c1 = rd[3] if band == 0 else wh[6]
        c2 = rd[2] if band == 0 else cw[3]
        cv.vline(x, 25, 27, c1)
        cv.set(x, 28, c2)
    # Cedar base sill & center wood mullion
    cv.hline(4, 43, 29, dw[2])
    cv.vline(5, 25, 28, cd[3])
    cv.vline(42, 25, 28, cd[3])

    # -----------------------------------------------------------------------
    # Props ON Counter: Steel Cash Box & Neatly Stacked Colored Ticket Strips
    # -----------------------------------------------------------------------
    # 1) Steel/Blue Portable Cash Box (手提げ金庫, x=8..16, y=15..21)
    cv.box(8, 15, 16, 17, bl[1], bl[4])   # raised open cash box lid
    cv.box(8, 18, 16, 21, bl[0], st[5])   # lower coin/bill tray
    cv.set(10, 19, yl[4])                 # 500/100 yen brass coins
    cv.set(11, 19, st[6])                 # silver coins
    cv.hline(13, 15, 19, cr[5])           # yen bills

    # 2) Neatly Stacked Colored Coupon Ticket Strips (食券, x=19..35, y=18..22)
    ticket_stacks = [
        (19, pk[4], pk[2]),
        (23, yl[5], yl[3]),
        (27, bl[4], bl[2]),
        (31, gr[4], gr[2]),
    ]
    for tx, c_top, c_side in ticket_stacks:
        cv.rect(tx, 18, tx + 2, 21, c_top)
        cv.hline(tx, tx + 2, 22, c_side)  # stack thickness front edge
        cv.hline(tx, tx + 2, 20, wh[6])   # white paper belly band!

    # 3) Small Blue Change Tray on right (コイントレー, x=36..40, y=19..21)
    cv.box(36, 19, 40, 21, bl[1], bl[4])
    cv.set(38, 20, yl[5])

    cv.save("jp-j04-coin-booth-fest")


# ---------------------------------------------------------------------------
# 7. jp-j04-floodlight-tripod (16x48, 1x3, Class C)
# Tall yellow-and-black festival portable twin-head halogen/LED work floodlight
# mounted on a tripod casting warm night illumination
# ---------------------------------------------------------------------------
def gen_floodlight_tripod() -> None:
    cv = Canvas(16, 48)
    yl = P["yellow"]
    og = P["orange"]
    wh = P["white"]
    kr = P["kuro"]
    st = P["steel"]
    ap = P["asphalt"]
    rd = P["red"]

    # Ground contact shadow under tripod legs (Class C depth offset!)
    cv.hline(5, 11, 41, ap[0])   # rear foot shadow
    cv.hline(1, 5, 46, ap[0])    # front-left foot shadow
    cv.hline(11, 15, 46, ap[0])  # front-right foot shadow
    cv.hline(4, 12, 45, ap[0])

    # -----------------------------------------------------------------------
    # Twin Portable Halogen/LED Work Floodlight Heads (y=3..14)
    # -----------------------------------------------------------------------
    # Horizontal yellow steel T-bar crossbar (x=2..13, y=13..14)
    cv.rect(2, 13, 13, 14, yl[3])
    cv.hline(2, 13, 13, yl[5])
    cv.rect(7, 13, 8, 15, kr[1])  # center T-joint clamp

    def draw_lamp_head(lx: int) -> None:
        # 6x9 yellow die-cast floodlight housing (lx..lx+5, y=3..11) + mounting bracket y=12
        cv.hline(lx + 2, lx + 3, 12, kr[2])  # U-bracket stem
        cv.box(lx, 3, lx + 5, 11, kr[1], yl[4])
        # 2px 3/4 yellow top visor hood (y=3..4)
        cv.hline(lx + 1, lx + 4, 3, yl[5])
        cv.hline(lx, lx + 5, 4, yl[4])
        # Bright glowing warm halogen/LED emitter array inside reflector (y=5..10)
        cv.rect(lx + 1, 5, lx + 4, 10, og[4])
        cv.rect(lx + 1, 6, lx + 4, 9, yl[5])
        cv.rect(lx + 2, 6, lx + 3, 8, wh[6])  # intense white-gold core
        # Slim dark protective wire guard cross-rib
        cv.set(lx + 1, 8, kr[2])
        cv.set(lx + 4, 8, kr[2])

    draw_lamp_head(1)
    draw_lamp_head(9)

    # -----------------------------------------------------------------------
    # Telescoping Chrome & Yellow Center Mast (x=7..8, y=16..35)
    # -----------------------------------------------------------------------
    # Upper telescoping chrome tube (y=16..23)
    cv.vline(7, 16, 23, st[6])
    cv.vline(8, 16, 23, st[3])
    # Locking collar knob with red tension screw (y=23..24)
    cv.rect(6, 23, 9, 24, kr[1])
    cv.set(9, 23, rd[3])
    # Lower heavy yellow mast tube (y=25..34)
    cv.vline(7, 25, 34, yl[5])
    cv.vline(8, 25, 34, yl[3])
    # Coiled orange/black power cable wrapping mast
    for cy in (19, 27, 30):
        cv.set(6, cy, og[3])
        cv.set(7, cy + 1, og[4])
        cv.set(8, cy + 1, kr[1])

    # -----------------------------------------------------------------------
    # Class C Tripod Base with Front/Rear Leg Depth Offset (y=32..45)
    # -----------------------------------------------------------------------
    # Rear center leg (higher & darker: y=34..40)
    cv.vline(8, 35, 40, yl[2])
    cv.rect(7, 40, 9, 41, kr[1])  # rear rubber foot

    # Central tripod collar hub (x=6..9, y=32..34) & horizontal spreader struts (y=38)
    cv.rect(6, 32, 9, 34, kr[1])
    cv.hline(5, 10, 38, kr[2])

    # Front-Left angled yellow tripod leg (x=2..7, y=34..45, brighter)
    cv.line(6, 34, 2, 44, yl[5])
    cv.line(7, 34, 3, 44, yl[3])
    cv.rect(1, 44, 3, 45, kr[1])  # front-left rubber foot pad

    # Front-Right angled yellow tripod leg (x=8..13, y=34..45)
    cv.line(8, 34, 12, 44, yl[4])
    cv.line(9, 34, 13, 44, yl[2])
    cv.rect(12, 44, 14, 45, kr[1])  # front-right rubber foot pad

    cv.save("jp-j04-floodlight-tripod")


# ---------------------------------------------------------------------------
# 8. jp-j04-cable-ramp-fest (48x16, 3x1, Class A)
# Heavy-duty black-and-yellow striped rubber festival power-cable floor
# protector ramp spanning across pavement
# ---------------------------------------------------------------------------
def gen_cable_ramp_fest() -> None:
    cv = Canvas(48, 16)
    yl = P["yellow"]
    og = P["orange"]
    kr = P["kuro"]
    ap = P["asphalt"]
    st = P["steel"]

    # Ground contact shadow underneath ramp & exiting power cables
    cv.hline(3, 45, 14, ap[0])
    cv.hline(0, 3, 10, ap[0])
    cv.hline(44, 47, 10, ap[0])

    # Heavy festival power feeder cables entering left (x=0..3) and exiting right (x=44..47)
    # Channel 1: thick black rubber AC cable; Channel 2: bright orange power cord
    cv.hline(0, 3, 7, kr[3])
    cv.hline(0, 3, 8, kr[1])
    cv.hline(0, 3, 9, og[4])
    cv.hline(44, 47, 7, kr[3])
    cv.hline(44, 47, 8, kr[1])
    cv.hline(44, 47, 9, og[4])

    # -----------------------------------------------------------------------
    # Class A Heavy-Duty Molded Cable Protector Ramp (x=3..44, y=3..13)
    # Rear dark rubber bevel (y=3..4) + 5px flat yellow safety lid (y=5..9)
    # + 4px front sloped rubber approach ramp (y=10..13)
    # -----------------------------------------------------------------------
    cv.box(3, 3, 44, 13, kr[0], kr[2])

    # Rear dark vulcanized rubber slope (y=3..4) with anti-slip studs
    cv.hline(4, 43, 3, kr[2])
    cv.hline(4, 43, 4, kr[3])
    for tx in range(5, 43, 3):
        cv.set(tx, 4, kr[4])

    # 5px Flat Hinged Safety-Yellow Top Lid (y=5..9) with diagonal hazard chevrons
    for y in range(5, 10):
        for x in range(4, 44):
            # Diagonal hazard stripe every 6px
            stripe = ((x + y) // 3) % 2
            if stripe == 0:
                col = yl[5] if y in (5, 9) else yl[4]
            else:
                col = kr[2] if y == 5 else kr[1]
            cv.set(x, y, col)
    # Bright 1px yellow front lid edge highlight along y=9 (broken only at 2 modular joints)
    for x in range(4, 44):
        if (((x + 9) // 3) % 2) == 0:
            cv.set(x, 9, yl[5])

    # Two modular interlocking section seams at x=17 and x=30
    for jx in (17, 30):
        cv.vline(jx, 3, 13, kr[0])
        cv.set(jx + 1, 7, yl[3])  # T-bone dogbone connector tab

    # Front Sloped Black Rubber Approach Ramp (y=10..13) with vertical traction ribs
    cv.hline(4, 43, 10, kr[0])  # lid overhang lip shadow
    cv.rect(4, 11, 43, 12, kr[2])
    for rx in range(5, 43, 2):
        if rx not in (17, 30):
            cv.set(rx, 11, kr[3])
            cv.set(rx, 12, kr[1])
    cv.hline(3, 44, 13, kr[0])

    # Left & Right end profile showing dual cable tunnel ports
    for ex in (3, 44):
        cv.set(ex, 7, st[2])
        cv.set(ex, 9, kr[0])

    cv.save("jp-j04-cable-ramp-fest")


# ---------------------------------------------------------------------------
# 9. jp-j04-fire-ext-stand (32x16, 2x1, Class C)
# Essential Japanese festival fire-safety cluster: twin bright-red fire
# extinguishers beside a red steel bucket of water/sand
# ---------------------------------------------------------------------------
def gen_fire_ext_stand() -> None:
    cv = Canvas(32, 16)
    rd = P["red"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    gl = P["glass"]
    bl = P["blue"]
    yl = P["yellow"]
    gr = P["green"]
    ap = P["asphalt"]

    # Ground contact shadows
    cv.rect(3, 14, 17, 15, ap[0])
    cv.ellipse_fill(24.5, 13.8, 5.5, 1.8, ap[0])

    # -----------------------------------------------------------------------
    # Left: Red Steel Base Tray holding Twin Bright-Red Fire Extinguishers (x=2..16)
    # -----------------------------------------------------------------------
    cv.box(2, 11, 16, 14, rd[0], rd[2])
    cv.hline(3, 15, 11, rd[4])  # 3/4 tray rear rim
    cv.hline(3, 15, 12, kr[1])  # recessed tray interior

    def draw_extinguisher(ex: int) -> None:
        # 5px wide cylinder (ex..ex+4, y=1..13)
        # Chrome valve lever & pressure gauge at top (y=1..2)
        cv.hline(ex + 1, ex + 3, 1, st[5])
        cv.set(ex + 2, 1, st[6])
        cv.set(ex + 2, 2, gr[4])  # tiny green pressure gauge dot
        cv.set(ex + 1, 2, yl[4])  # yellow safety pull pin!
        # Rounded 3/4 red tank shoulder cap (y=3..5 -> 3px dome + valve = 4px cap)
        cv.hline(ex + 1, ex + 3, 3, rd[4])
        cv.hline(ex, ex + 4, 4, rd[4])
        cv.set(ex + 1, 4, rd[5])  # specular dome highlight
        # Cylindrical glossy red steel tank body (y=5..12)
        for ty in range(5, 13):
            cv.set(ex, ty, rd[2])
            cv.set(ex + 1, ty, rd[4])
            cv.set(ex + 2, ty, rd[3])
            cv.set(ex + 3, ty, rd[1])
            cv.set(ex + 4, ty, kr[1])  # clipped black discharge hose on right side!
        # Crisp white Japanese inspection/instruction label wrapped around mid-body (y=7..9)
        cv.rect(ex + 1, 7, ex + 3, 9, wh[6])
        cv.set(ex + 2, 8, rd[3])
        cv.set(ex + 3, 7, cw[3])
        # Flared black discharge nozzle horn near bottom right
        cv.set(ex + 4, 11, kr[2])
        cv.set(ex + 4, 12, kr[0])

    draw_extinguisher(3)
    draw_extinguisher(10)

    # White mini "消火" sign plate on front of red tray (x=7..11, y=13..14)
    cv.rect(7, 13, 11, 14, wh[6])
    cv.set(8, 13, rd[3])
    cv.set(10, 13, rd[3])

    # -----------------------------------------------------------------------
    # Right: Red Steel Fire Bucket filled with Shimmering Water (x=19..29, y=4..14)
    # -----------------------------------------------------------------------
    # Tapered red steel bucket body (y=7..14)
    cv.ellipse_fill(24.0, 12.2, 4.4, 2.2, rd[1])
    for by in range(7, 13):
        cv.set(19, by, rd[1])
        cv.set(20, by, rd[3])
        cv.set(21, by, rd[4])
        cv.rect(22, by, 25, by, rd[3])
        cv.set(26, by, rd[2])
        cv.set(27, by, rd[1])
        cv.set(28, by, rd[0])
    # White "消火" label band on bucket front (x=22..26, y=10..12)
    cv.rect(22, 10, 26, 12, wh[6])
    cv.set(23, 11, rd[3])
    cv.set(25, 11, rd[3])

    # 5px tall 3/4 Elliptical Top Rim & Clear Emergency Water inside (y=4..8)
    cv.ellipse_fill(24.0, 6.0, 5.2, 2.4, rd[4])
    cv.ellipse_fill(24.0, 5.8, 5.0, 2.1, rd[5])
    # Shaded inner bucket lip + clear blue water surface
    cv.ellipse_fill(24.0, 6.1, 4.1, 1.5, rd[1])
    cv.ellipse_fill(24.0, 6.3, 3.8, 1.3, gl[4])
    cv.hline(22, 25, 6, gl[6])  # bright water ripple highlight
    cv.set(23, 6, wh[6])

    # Curved steel wire bail handle resting across front-right rim
    cv.set(19, 6, st[5])
    cv.set(29, 6, st[4])
    cv.hline(21, 27, 8, st[5])

    cv.save("jp-j04-fire-ext-stand")


# ---------------------------------------------------------------------------
# 10. jp-j04-bike-park-fest (48x32, 3x2, Class C)
# Temporary Japanese matsuri bicycle parking zone sign beside three parked
# colorful commuter mamachari bicycles
# ---------------------------------------------------------------------------
def gen_bike_park_fest() -> None:
    cv = Canvas(48, 32)
    bl = P["blue"]
    tl = P["teal"]
    rd = P["red"]
    yl = P["yellow"]
    og = P["orange"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    wd = P["wood"]
    ap = P["asphalt"]

    # Ground contact shadows under sign stand, cone, and 3 diagonally parked mamachari bikes
    cv.rect(2, 27, 11, 29, ap[0])
    for bx, dy in ((12, 1), (23, 0), (34, 1)):
        cv.line(bx + 1, 27 + dy, bx + 9, 22 + dy, ap[0])
        cv.line(bx + 2, 28 + dy, bx + 10, 23 + dy, ap[0])
        cv.rect(bx + 0, 26 + dy, bx + 4, 28 + dy, ap[0])
        cv.rect(bx + 6, 21 + dy, bx + 10, 23 + dy, ap[0])

    # -----------------------------------------------------------------------
    # Left: Temporary Festival Bicycle Parking Zone Sign ("駐輪場", x=1..10, y=3..28)
    # -----------------------------------------------------------------------
    # Weighted concrete/steel sign base block (3/4 block x=2..8, y=24..28)
    cv.box(2, 24, 8, 28, st[1], st[3])
    cv.hline(3, 7, 25, st[5])
    # Small red-and-white festival safety cone beside base (x=8..11, y=22..28)
    cv.hline(8, 11, 28, rd[2])
    cv.rect(9, 26, 10, 27, rd[4])
    cv.rect(9, 24, 10, 25, wh[6])
    cv.set(9, 22, rd[4])
    cv.set(9, 23, rd[3])

    # Vertical steel sign pole (x=5..6, y=14..24)
    cv.vline(5, 14, 24, st[5])
    cv.vline(6, 14, 24, st[2])

    # Blue-and-White Japanese Bicycle Parking Signboard (x=1..10, y=3..14)
    cv.box(1, 3, 10, 14, bl[1], wh[6])
    cv.rect(2, 4, 9, 13, bl[3])
    cv.hline(2, 9, 4, bl[4])
    # Crisp white pixel bicycle pictogram on upper half (y=5..9)
    cv.rect(3, 7, 4, 8, wh[6])   # left icon wheel
    cv.rect(7, 7, 8, 8, wh[6])   # right icon wheel
    cv.hline(4, 7, 6, wh[6])     # icon frame bar
    cv.set(4, 5, wh[6])          # handlebar
    cv.set(7, 5, wh[6])          # seat
    # White pixel text strokes ("駐 輪") at y=11..12 + festive red ribbon top corner
    cv.hline(3, 5, 11, wh[6])
    cv.hline(7, 8, 11, wh[6])
    cv.hline(3, 8, 12, cw[4])
    cv.rect(9, 2, 10, 3, rd[4])  # festive red-white marker ribbon

    # -----------------------------------------------------------------------
    # Center-Right: Three Parked Colorful Commuter Mamachari Bicycles (x=12..45)
    # Parked in 3/4 diagonal slots (front wheel & wire basket front-left,
    # colorful step-through frame + painted chaincase + rear wheel & rack back-right!)
    # -----------------------------------------------------------------------
    def draw_mamachari(bx: int, by: int, frame_ramp: list[tuple[int, int, int, int]], basket_item: str = "") -> None:
        # 1) Rear wheel (back-right: bx+6..bx+10, by+11..by+19)
        cv.ellipse_fill(bx + 8.0, by + 15.5, 2.3, 4.0, kr[1])
        cv.ellipse_fill(bx + 8.0, by + 15.5, 1.3, 2.6, st[4])
        cv.set(bx + 8, by + 15, st[6])  # rear hub
        # Painted colorful rear mudguard fender arching over rear wheel (bx+6..bx+10, by+10..by+14)
        cv.hline(bx + 7, bx + 9, by + 10, frame_ramp[4])
        cv.vline(bx + 10, by + 11, by + 14, frame_ramp[3])
        cv.set(bx + 10, by + 13, rd[4])  # rear red reflector
        # Rear kickstand (bx+8..bx+10, by+17..by+20)
        cv.line(bx + 8, by + 17, bx + 10, by + 20, st[2])

        # 2) Silver rear luggage carrier rack (荷台, bx+7..bx+10, by+8..by+10)
        cv.box(bx + 7, by + 8, bx + 10, by + 9, st[2], st[5])

        # 3) Colorful Mamachari Step-Through Frame & Painted Chaincase (bx+3..bx+8)
        # Chain guard / lower stay connecting front crank (bx+5, by+17) to rear hub (bx+8, by+15)
        cv.line(bx + 5, by + 17, bx + 8, by + 15, frame_ramp[4])
        cv.line(bx + 5, by + 18, bx + 8, by + 16, frame_ramp[2])
        # Seat tube rising from crank (bx+5, by+17) to saddle (bx+6, by+9)
        cv.line(bx + 5, by + 17, bx + 6, by + 10, frame_ramp[4])
        cv.line(bx + 6, by + 16, bx + 7, by + 10, frame_ramp[3])
        # Curved step-through down tube from head tube (bx+3, by+11) down to crank (bx+5, by+17)
        cv.line(bx + 3, by + 11, bx + 5, by + 17, frame_ramp[5])
        cv.line(bx + 3, by + 12, bx + 5, by + 18, frame_ramp[3])
        # Head tube & front fork (bx+2..bx+3, by+9..by+18)
        cv.vline(bx + 3, by + 9, by + 13, frame_ramp[5])
        cv.line(bx + 3, by + 14, bx + 2, by + 19, frame_ramp[4])

        # 4) Brown Sprung Leather Saddle (サドル, bx+5..bx+8, by+7..by+9)
        cv.rect(bx + 5, by + 7, bx + 8, by + 8, wd[2])
        cv.hline(bx + 6, bx + 7, by + 7, wd[4])
        cv.set(bx + 6, by + 9, st[4])  # chrome seatpost

        # 5) Front Wheel & Colorful Front Mudguard (front-left: bx+0..bx+4, by+15..by+24)
        cv.ellipse_fill(bx + 2.0, by + 20.0, 2.3, 4.2, kr[1])
        cv.ellipse_fill(bx + 2.0, by + 20.0, 1.3, 2.7, st[5])
        cv.set(bx + 2, by + 20, st[6])  # bright front hub
        # Painted front fender arch over upper-back of front wheel
        cv.hline(bx + 1, bx + 3, by + 15, frame_ramp[5])
        cv.vline(bx + 4, by + 16, by + 19, frame_ramp[3])

        # 6) Iconic 3/4 Open Wire Mesh Front Basket (前カゴ, bx+0..bx+4, by+10..by+14)
        cv.box(bx + 0, by + 10, bx + 4, by + 14, st[2], kr[2])
        cv.hline(bx + 0, bx + 4, by + 10, st[5])  # 3/4 top wire rim
        cv.hline(bx + 1, bx + 3, by + 12, st[4])  # horizontal mesh wire
        cv.vline(bx + 2, by + 11, by + 13, st[3])  # vertical mesh wire
        cv.set(bx + 4, by + 13, yl[5])            # dynamo headlamp
        if basket_item == "uchiwa":
            cv.rect(bx + 1, by + 10, bx + 2, by + 11, rd[4])
            cv.set(bx + 3, by + 11, wh[6])
        elif basket_item == "towel":
            cv.hline(bx + 1, bx + 3, by + 11, wh[6])

        # 7) Gull-Wing Chrome Handlebars & Grips (bx+1..bx+6, by+5..by+8)
        cv.vline(bx + 3, by + 6, by + 9, st[5])   # chrome stem
        cv.line(bx + 1, by + 6, bx + 5, by + 7, st[6])
        cv.set(bx + 1, by + 6, kr[1])             # left rubber grip
        cv.set(bx + 5, by + 7, kr[1])             # right rubber grip
        cv.set(bx + 2, by + 5, yl[4])             # brass bike bell

    # Bike 1: Mint-Teal mamachari (x=12, y=4) with festive red uchiwa fan in basket
    draw_mamachari(12, 4, tl, basket_item="uchiwa")
    # Bike 2: Cherry-Red mamachari (x=23, y=3, 1px staggered depth)
    draw_mamachari(23, 3, rd, basket_item="")
    # Bike 3: Sky-Blue / Sunny Yellow? Let's make Bike 3 Sunny Mustard-Yellow (x=34, y=4) with tenugui
    draw_mamachari(34, 4, yl, basket_item="towel")

    cv.save("jp-j04-bike-park-fest")


# ---------------------------------------------------------------------------
# 4x QA Contact Sheet Builder
# ---------------------------------------------------------------------------
def build_preview_4x() -> None:
    scale = 4
    cols = 5
    cell_w = 296
    cell_h = 280
    pad = 16
    header_h = 44
    rows = math.ceil(len(ITEMS) / cols)
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 32, 40, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "J04 (j04_matsuri_yatai) / Batch j04_b08 - Matsuri Stage, First-Aid, Info & Safety Props 10x 4x QA Sheet (fable-city locked)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = pad + col * cell_w
        y0 = header_h + pad + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 12 + (196 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (64, 70, 84, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (56, 62, 76, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(86, 96, 114, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(86, 96, 114, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 146, 164, 255))

        # 1x corner thumbnail in bottom-right of card
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - max(sprite.height, 32) - 10 + (max(sprite.height, 32) - sprite.height) // 2
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 114, 128, 255))

        short_label = name.replace("jp-j04-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_stage_karaoke_sm()
    gen_firstaid_tent()
    gen_lostchild_booth()
    gen_security_stand()
    gen_festival_map_bd()
    gen_coin_booth_fest()
    gen_floodlight_tripod()
    gen_cable_ramp_fest()
    gen_fire_ext_stand()
    gen_bike_park_fest()
    build_preview_4x()
    print(f"Generated {len(ITEMS)} sprites in {PIECES_DIR} and 4x QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
