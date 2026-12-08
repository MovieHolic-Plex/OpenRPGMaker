#!/usr/bin/env python3
"""1-Pass blank-slate generator for Modern Objects 2000 — Batch c08_b02
(회의실·컨퍼런스·화이트보드·프레젠테이션 10종).

100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0px).
Obeys Form-Class A/B/C physical-depth 3/4 orthographic projection rules.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    s = h.strip().lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    return {k: [hex_to_rgba(c) for c in v] for k, v in data["ramps"].items()}


R = load_ramps()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px_access = self.im.load()

    def px(self, x: int, y: int, c: tuple[int, int, int, int] | None) -> None:
        if c is None:
            return
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = c

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = (0, 0, 0, 0)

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
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, c)

    def box(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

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
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, c)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c08-conf-table-long (5x3 = 80x48, Class A)
# Long walnut corporate boardroom table with center power-hub strip,
# spider conference phone, notebooks, and 6 chairs
# ---------------------------------------------------------------------------
def gen_conf_table_long() -> tuple[str, str, Canvas]:
    c = Canvas(80, 48)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    kr = R["kuro"]
    st = R["steel"]
    pv = R["pavement"]
    wh = R["white"]
    gl = R["glass"]
    bl = R["blue"]
    tl = R["teal"]
    gr = R["green"]
    rd = R["red"]
    yl = R["yellow"]
    nv = R["navy"]

    # Ground contact shadow under table legs & 3 south chairs
    c.ellipse(39.5, 42.0, 32.0, 3.8, pv[1])
    c.ellipse(39.5, 42.2, 29.0, 2.7, pv[0])
    for cx in (21, 40, 59):
        c.ellipse(cx, 44.0, 6.2, 2.2, pv[0])

    # 3 North executive chairs tucked behind table (3/4 front-facing upper backrests)
    for cx in (21, 40, 59):
        # Outer rounded charcoal frame
        c.hline(cx - 4, cx + 4, 3, kr[1])
        c.rect(cx - 5, 4, cx + 5, 10, kr[1])
        # Chrome top handle accent
        c.hline(cx - 2, cx + 2, 3, st[5])
        c.px(cx - 3, 3, st[4])
        c.px(cx + 3, 3, st[4])
        # Sculpted charcoal leather/mesh cushion with top-left light
        c.rect(cx - 4, 4, cx + 4, 9, kr[2])
        c.hline(cx - 4, cx + 2, 4, kr[4])
        c.vline(cx - 4, 4, 8, kr[3])
        # Mesh weave / stitching detail
        for mx in range(cx - 3, cx + 4, 2):
            c.px(mx, 6, kr[3])
            c.px(mx, 8, kr[1])
        # Armrest tops peeking on left/right
        c.vline(cx - 6, 8, 10, kr[1])
        c.px(cx - 6, 8, kr[3])
        c.vline(cx + 6, 8, 10, kr[0])
        c.px(cx + 6, 8, kr[2])

    # Recessed dark steel architectural slab legs + central modesty beam under table
    c.rect(17, 32, 62, 35, kr[0])
    c.hline(17, 62, 33, kr[1])
    for lx in (12, 63):
        c.rect(lx, 31, lx + 4, 42, kr[1])
        c.vline(lx, 32, 41, kr[0])
        c.vline(lx + 1, 32, 41, kr[3])
        c.vline(lx + 2, 32, 41, kr[2])
        c.vline(lx + 4, 32, 41, kr[0])
        # Brushed steel foot glide
        c.hline(lx, lx + 4, 42, st[4])
        c.px(lx + 1, 42, st[6])

    # Strictly rectangular Class A 3/4 Walnut Boardroom Tabletop (x=6..73, y=11..28, 18px deep!)
    # Zero trapezoid, zero protruding side walls!
    c.box(6, 11, 73, 30, dw[1])
    c.vline(6, 11, 30, dw[1])
    c.vline(73, 11, 30, dw[0])

    # Top surface fill (x=7..72, y=12..27) with subtle walnut plank grain & warm top-left lighting
    for y in range(12, 28):
        base = wd[4] if y < 19 else wd[3]
        for x in range(7, 73):
            col = base
            if x < 24 and y < 17:
                col = wd[5] if (x + y * 3) % 7 != 0 else wd[4]
            elif x > 58 and y > 22:
                col = wd[2] if (x + y) % 5 == 0 else wd[3]
            # Subtle horizontal walnut grain lines
            if y in (14, 17, 22, 25) and ((x + y * 5) % 11 in (0, 1, 2)):
                col = wd[2] if col == wd[3] else wd[3]
            if y in (15, 20, 24) and ((x + y * 7) % 13 in (0, 1)):
                col = wd[5]
            c.px(x, y, col)

    # Top-left 1px inner specular wood bevel
    c.hline(7, 56, 12, wd[5])
    c.hline(8, 32, 12, cd[5])
    c.vline(7, 12, 27, wd[5])
    # Crisp 1px front tabletop edge lip (y=28)
    c.hline(7, 54, 28, wd[6])
    c.hline(55, 72, 28, wd[5])
    # 2px front walnut apron thickness (y=29..30) + 1px eave shadow (y=31)
    c.hline(7, 72, 29, wd[2])
    c.hline(7, 45, 29, wd[3])
    c.hline(7, 72, 30, dw[2])
    c.hline(8, 71, 31, dw[0])

    # Center recessed brushed-aluminum power & AV connectivity hub strip (x=22..57, y=18..21)
    c.rect(22, 18, 57, 21, st[2])
    c.hline(22, 57, 18, st[5])
    c.vline(22, 18, 21, st[4])
    c.rect(24, 19, 55, 20, kr[1])
    for px_x in (26, 30, 34, 46, 50, 53):
        c.px(px_x, 19, st[4])
        c.px(px_x + 1, 19, kr[0])
    # Power LED pips on hub
    c.px(25, 20, gr[4])
    c.px(54, 20, gr[4])

    # Spider conference speakerphone centered on hub (x=37..43, y=17..22)
    c.rect(38, 18, 42, 21, kr[2])
    # 3 spider mic pods radiating outward
    c.line(38, 18, 36, 16, kr[1])
    c.px(36, 16, kr[3])
    c.line(42, 18, 44, 16, kr[1])
    c.px(44, 16, kr[3])
    c.vline(40, 21, 23, kr[1])
    c.px(40, 23, kr[3])
    # Central speaker grille + cyan active call LEDs
    c.rect(39, 19, 41, 20, st[4])
    c.px(40, 19, st[6])
    c.px(38, 19, gl[5])
    c.px(42, 19, gl[5])
    c.px(40, 21, tl[4])

    # Tabletop business props
    # North-left: open silver laptop + white coffee mug
    c.rect(16, 13, 22, 15, kr[1])
    c.rect(17, 13, 21, 14, bl[4])
    c.px(18, 13, wh[6])
    c.px(20, 14, tl[4])
    c.rect(16, 16, 22, 17, st[5])
    c.hline(17, 21, 16, kr[2])
    # Coffee mug
    c.rect(24, 14, 25, 15, wh[6])
    c.px(25, 14, dw[2])

    # North-center: open white memo notebook + blue pen
    c.rect(37, 13, 42, 15, wh[6])
    c.vline(39, 13, 15, wh[3])
    c.px(38, 14, st[3])
    c.px(41, 14, bl[3])
    c.hline(44, 46, 14, bl[3])

    # North-right: navy presentation binder + yellow notepad + water glass
    c.rect(56, 13, 61, 16, nv[2])
    c.vline(56, 13, 16, nv[3])
    c.rect(58, 14, 60, 15, yl[5])
    c.rect(52, 14, 53, 15, gl[5])
    c.px(52, 14, wh[6])

    # South-left: open ruled notebook + red pen
    c.rect(17, 23, 23, 26, wh[5])
    c.rect(17, 23, 19, 26, wh[6])
    c.vline(20, 23, 26, wh[3])
    c.hline(18, 19, 24, st[3])
    c.hline(21, 22, 25, st[3])
    c.vline(25, 24, 26, rd[3])

    # South-center: sleek tablet & stylus
    c.rect(38, 24, 43, 26, kr[1])
    c.rect(39, 24, 42, 25, gl[5])
    c.px(39, 24, wh[6])

    # South-right: white legal document + water tumbler
    c.rect(56, 23, 61, 26, wh[6])
    c.hline(57, 60, 24, bl[3])
    c.hline(57, 59, 25, st[3])
    c.rect(63, 23, 64, 25, gl[5])
    c.px(63, 23, wh[6])

    # 3 South executive chairs tucked cleanly in front (3/4 rear view — NO side-elevation chairs!)
    for cx in (21, 40, 59):
        # Upper backrest rising slightly over front edge y=28
        c.hline(cx - 4, cx + 4, 25, kr[1])
        c.hline(cx - 2, cx + 2, 25, st[5])
        c.rect(cx - 5, 26, cx + 5, 36, kr[1])
        c.rect(cx - 4, 26, cx + 4, 35, kr[2])
        # Top-left rim sheen on backrest
        c.hline(cx - 4, cx + 3, 26, kr[4])
        c.vline(cx - 4, 26, 34, kr[3])
        c.vline(cx + 4, 27, 35, kr[1])
        # Ergonomic chrome/slate lumbar spine & bar
        c.hline(cx - 3, cx + 3, 31, st[4])
        c.vline(cx, 27, 35, kr[3])
        # Subtle seat cushion & armrest ears on sides
        c.rect(cx - 6, 31, cx - 6, 35, kr[2])
        c.px(cx - 6, 31, kr[4])
        c.rect(cx + 6, 31, cx + 6, 35, kr[1])
        c.px(cx + 6, 31, kr[3])
        # Center gas-lift column + 5-star chrome/black caster base
        c.vline(cx, 37, 41, st[4])
        c.vline(cx - 1, 37, 40, kr[1])
        c.hline(cx - 4, cx + 4, 41, st[4])
        c.px(cx, 41, st[6])
        c.line(cx, 41, cx - 5, 43, st[3])
        c.line(cx, 41, cx + 5, 43, st[2])
        c.line(cx, 41, cx - 2, 44, st[4])
        c.line(cx, 41, cx + 2, 44, st[3])
        # Caster wheels
        for wx, wy in ((cx - 5, 44), (cx + 5, 44), (cx - 2, 45), (cx + 2, 45)):
            c.px(wx, wy - 1, kr[2])
            c.px(wx, wy, kr[0])

    return ("mo2k-c08-conf-table-long", "5x3 Class A", c)


# ---------------------------------------------------------------------------
# 2. mo2k-c08-conf-table-round (3x2 = 48x32, Class A)
# Bright round Scandinavian meeting table surrounded by 4 sage-teal molded
# chairs with open laptop and water carafe
# ---------------------------------------------------------------------------
def gen_conf_table_round() -> tuple[str, str, Canvas]:
    c = Canvas(48, 32)
    cr = R["cream"]
    cd = R["cedar"]
    wh = R["white"]
    tl = R["teal"]
    md = R["midori"]
    kr = R["kuro"]
    st = R["steel"]
    gl = R["glass"]
    bl = R["blue"]
    og = R["orange"]
    pv = R["pavement"]

    # Ground contact shadow ellipse
    c.ellipse(23.5, 27.0, 18.0, 3.3, pv[1])
    c.ellipse(23.5, 27.2, 14.5, 2.3, pv[0])

    # 1) North sage-teal molded Scandinavian shell chair (x=19..28, y=2..8)
    c.hline(21, 26, 2, md[5])
    c.hline(20, 27, 3, md[6])
    c.rect(19, 4, 28, 7, tl[3])
    c.rect(20, 4, 27, 7, tl[2])
    c.vline(19, 4, 7, md[5])
    c.vline(28, 4, 7, tl[1])

    # 2) West 3/4 curved Scandinavian tub chair (x=4..13, y=9..27)
    # True 3/4 bucket shell wrapping around back-left (zero L-shaped side-elevation profile!)
    # 4 angled birch dowel legs in diamond/rectangle 3/4 footprint
    c.vline(7, 19, 24, cd[2])    # rear-left leg (higher/darker)
    c.vline(11, 19, 24, cd[2])   # rear-right leg
    c.line(6, 20, 5, 27, cd[4])  # front-left leg (lower/brighter)
    c.line(10, 20, 10, 27, cd[5])  # front-right leg
    # Curved rear-wrapping bucket backrest (wraps across x=5..11 at y=9..15!)
    c.hline(6, 10, 9, md[6])
    c.rect(5, 10, 11, 15, tl[3])
    c.hline(5, 10, 10, md[5])
    c.rect(4, 11, 6, 19, tl[3])
    c.vline(4, 11, 18, md[5])
    c.px(5, 11, md[6])
    # Inner scooped shell shadow + 3/4 elliptical seat cushion (5px deep!)
    c.rect(7, 12, 10, 15, tl[2])
    c.ellipse(8.8, 17.8, 4.0, 2.5, tl[4])
    c.hline(6, 11, 19, md[5])    # bright curved front seat lip
    c.hline(5, 11, 20, tl[1])    # under-seat shadow

    # 3) East 3/4 curved Scandinavian tub chair (x=34..43, y=9..27)
    c.vline(36, 19, 24, cd[2])   # rear-left leg
    c.vline(40, 19, 24, cd[2])   # rear-right leg
    c.line(37, 20, 37, 27, cd[4])  # front-left leg
    c.line(41, 20, 42, 27, cd[3])  # front-right leg
    # Curved rear-wrapping bucket backrest (wraps across x=36..42 at y=9..15!)
    c.hline(37, 41, 9, md[5])
    c.rect(36, 10, 42, 15, tl[2])
    c.hline(37, 42, 10, md[4])
    c.rect(41, 11, 43, 19, tl[2])
    c.vline(43, 11, 19, tl[1])
    # Inner scooped shell shadow + 3/4 elliptical seat cushion
    c.rect(37, 12, 40, 15, tl[1])
    c.ellipse(38.2, 17.8, 4.0, 2.5, tl[3])
    c.hline(36, 40, 17, tl[4])
    c.hline(36, 41, 19, md[4])
    c.hline(36, 42, 20, tl[1])

    # Central Scandinavian oak-and-white pedestal/tripod table leg (x=20..27, y=21..28)
    c.rect(22, 21, 25, 25, wh[4])
    c.vline(22, 21, 25, wh[6])
    c.vline(25, 21, 25, wh[2])
    c.line(22, 25, 18, 28, cd[4])
    c.line(25, 25, 29, 28, cd[3])
    c.vline(23, 25, 28, cd[5])
    c.vline(24, 25, 28, cd[3])

    # Round Scandinavian Birch Tabletop (Class A generous 14px-tall 3/4 ellipse! cx=23.5, cy=13.5, rx=13.5, ry=6.5)
    # 2px lower wood rim thickness first (cy+2, cy+1)
    c.ellipse(23.5, 15.5, 13.5, 6.5, cd[1])
    c.ellipse(23.5, 14.8, 13.5, 6.4, cd[3])
    c.ellipse(23.2, 14.5, 13.2, 6.2, cd[4])
    # Bright birch top surface
    c.ellipse(23.5, 13.5, 13.5, 6.3, cd[2])
    c.ellipse(23.5, 13.5, 12.8, 5.8, cr[5])
    c.ellipse(22.5, 12.8, 10.0, 4.3, cr[6])
    # Subtle woodgrain & front rim highlight
    for gx, gy in ((15, 12), (16, 12), (17, 12), (28, 15), (29, 15), (30, 15), (19, 16), (20, 16)):
        c.px(gx, gy, cr[4])
    for x in range(14, 34):
        # Crisp bright front lip along lower arc of top surface
        for y in range(16, 21):
            if c.im.getpixel((x, y)) == cr[5] and c.im.getpixel((x, y + 1)) in (cd[2], cd[3], cd[4]):
                c.px(x, y, wh[6] if x < 27 else cr[6])

    # Tabletop Props:
    # 1) Open silver laptop on left-center (x=14..21, y=10..15)
    c.rect(15, 10, 20, 12, kr[1])
    c.rect(16, 10, 19, 11, bl[4])
    c.px(16, 10, wh[6])
    c.px(18, 11, tl[5])
    c.rect(15, 13, 20, 14, st[5])
    c.hline(16, 19, 13, kr[2])

    # 2) Glass water carafe (x=26..29, y=8..14) + cork stopper + 2 water tumblers
    c.hline(27, 28, 8, cd[4])       # cork stopper
    c.rect(27, 9, 28, 10, gl[5])    # narrow neck
    c.rect(26, 11, 29, 14, gl[4])   # water body
    c.vline(26, 11, 14, gl[6])
    c.px(27, 11, wh[6])
    c.hline(26, 29, 14, gl[2])
    # Two small water glasses
    c.rect(31, 12, 32, 14, gl[5])
    c.px(31, 12, wh[6])
    c.rect(23, 15, 24, 16, gl[5])
    c.px(23, 15, wh[6])
    # Coral notepad + pen
    c.rect(18, 16, 21, 17, og[5])
    c.px(18, 16, og[4])

    # 4) South sage-teal molded chair tucked in front (3/4 rear view, x=19..28, y=18..30)
    # Dowel legs
    c.vline(21, 25, 28, cd[2])
    c.vline(26, 25, 28, cd[2])
    c.line(20, 25, 19, 30, cd[4])
    c.line(27, 25, 28, 30, cd[3])
    # Sculpted curved sage-teal shell back
    c.hline(20, 27, 18, md[6])
    c.rect(19, 19, 28, 25, tl[3])
    c.hline(19, 27, 19, md[5])
    c.vline(19, 19, 25, md[5])
    c.vline(20, 20, 24, tl[4])
    c.vline(28, 19, 25, tl[1])
    c.hline(20, 27, 25, tl[1])

    return ("mo2k-c08-conf-table-round", "3x2 Class A", c)


# ---------------------------------------------------------------------------
# 3. mo2k-c08-whiteboard-roll (3x3 = 48x48, Class B)
# Slim rolling aluminum-frame office whiteboard covered with flowcharts,
# colorful sticky notes, and marker tray
# ---------------------------------------------------------------------------
def gen_whiteboard_roll() -> tuple[str, str, Canvas]:
    c = Canvas(48, 48)
    st = R["steel"]
    kr = R["kuro"]
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    tl = R["teal"]
    gr = R["green"]
    og = R["orange"]
    rd = R["red"]
    yl = R["yellow"]
    pk = R["pink"]
    gl = R["glass"]
    nv = R["navy"]
    pv = R["pavement"]

    # Ground contact shadow under rolling T-feet (strictly orthographic parallel runners)
    c.ellipse(6.5, 43.0, 3.8, 3.2, pv[0])
    c.ellipse(40.5, 43.0, 3.8, 3.2, pv[0])
    c.rect(8, 42, 39, 43, pv[1])

    # Rolling steel side uprights (x=6..7 and x=40..41) & lower horizontal crossbar
    for ux in (6, 40):
        c.vline(ux, 18, 40, st[4])
        c.vline(ux + 1, 18, 40, st[2])
    c.hline(8, 39, 38, st[5])
    c.hline(8, 39, 39, st[2])

    # Strictly parallel 3/4 orthographic T-base caster runners (NO outward 1-point splay!)
    for fx in (5, 39):
        # Rear caster tucked behind at y=37..39
        c.rect(fx + 1, 37, fx + 2, 39, kr[1])
        c.px(fx + 1, 37, st[3])
        # Parallel 3/4 horizontal foot bar (x=fx..fx+3, y=39..43)
        c.rect(fx, 39, fx + 3, 42, st[4])
        c.vline(fx, 39, 42, st[2])
        c.vline(fx + 1, 39, 42, st[6])
        c.vline(fx + 3, 39, 42, st[1])
        c.hline(fx, fx + 3, 42, st[5])
        # Front locking caster wheel at y=43..46
        c.rect(fx + 1, 43, fx + 2, 46, kr[1])
        c.px(fx + 1, 43, st[4])
        c.px(fx + 1, 45, kr[3])
        c.px(fx + 2, 46, kr[0])

    # Class B Slim Aluminum Whiteboard Frame (x=5..42, y=4..31 — crisp 2px slim bezel, NO bloated roof!)
    c.box(5, 4, 42, 31, st[1])
    c.hline(6, 41, 4, st[4])     # 1px top aluminum edge thickness
    c.hline(6, 41, 5, st[6])     # 1px bright brushed aluminum front bevel
    c.vline(5, 5, 30, st[2])
    c.vline(6, 5, 30, st[6])
    c.vline(41, 5, 30, st[4])
    c.hline(6, 41, 30, st[4])
    # Dark ABS corner caps (2x2)
    for cx, cy in ((5, 4), (41, 4), (5, 30), (41, 30)):
        c.rect(cx, cy, cx + 1, cy + 1, kr[2])
        c.px(cx, cy, kr[3])

    # Glossy dry-erase white board canvas (x=7..40, y=6..29)
    c.rect(7, 6, 40, 29, wh[6])
    # Subtle lower-right cool shading + diagonal glossy highlight
    for y in range(6, 30):
        for x in range(7, 41):
            if x + y > 52:
                c.px(x, y, wh[5])
    c.hline(7, 40, 6, cw[4])
    c.vline(7, 6, 29, cw[4])

    # Header bar & sprint title on whiteboard
    c.hline(9, 22, 8, nv[2])
    c.hline(9, 14, 9, rd[3])

    # Crisp 3-stage Flowchart + Branch
    # Node 1 (Blue)
    c.box(9, 11, 15, 15, bl[3])
    c.rect(10, 12, 14, 14, bl[5])
    c.hline(11, 13, 13, wh[6])
    # Arrow 1 -> 2
    c.hline(16, 18, 13, kr[3])
    c.px(18, 12, kr[3])
    c.px(18, 14, kr[3])
    # Node 2 (Teal)
    c.box(19, 11, 25, 15, tl[2])
    c.rect(20, 12, 24, 14, tl[5])
    c.hline(21, 23, 13, wh[6])
    # Arrow 2 -> 3
    c.hline(26, 28, 13, kr[3])
    c.px(28, 12, kr[3])
    c.px(28, 14, kr[3])
    # Node 3 (Green target)
    c.box(29, 11, 35, 15, gr[2])
    c.rect(30, 12, 34, 14, gr[5])
    c.hline(31, 33, 13, wh[6])

    # Downward branch from Node 2 -> Orange QA box
    c.vline(22, 16, 18, kr[3])
    c.box(19, 19, 25, 23, og[3])
    c.rect(20, 20, 24, 22, og[5])
    c.hline(21, 23, 21, og[2])

    # Bottom-left mini growth chart
    c.vline(9, 18, 26, st[3])
    c.hline(9, 17, 26, st[3])
    c.rect(11, 23, 12, 25, bl[4])
    c.rect(13, 21, 14, 25, tl[3])
    c.rect(15, 19, 16, 25, gr[3])
    c.line(10, 24, 16, 18, rd[3])

    # Cluster of colorful sticky notes on right (with 1px drop shadow)
    stickies = [
        (28, 18, yl[5], yl[4]),
        (34, 17, pk[5], pk[4]),
        (29, 23, gl[6], gl[5]),
        (35, 22, yl[5], yl[3]),
    ]
    for sx, sy, fill, top_c in stickies:
        c.rect(sx + 1, sy + 1, sx + 3, sy + 3, cw[3])
        c.rect(sx, sy, sx + 2, sy + 2, fill)
        c.hline(sx, sx + 2, sy, top_c)

    # Protruding 3/4 aluminum marker tray (x=11..36, y=30..32)
    c.hline(11, 36, 30, st[6])
    c.hline(11, 36, 31, st[4])
    c.hline(11, 36, 32, st[1])
    # Markers & felt eraser resting on tray
    c.hline(14, 17, 30, rd[3])
    c.hline(19, 22, 30, bl[3])
    c.hline(24, 27, 30, gr[3])
    c.rect(30, 29, 34, 30, kr[2])
    c.hline(30, 34, 29, bl[4])

    return ("mo2k-c08-whiteboard-roll", "3x3 Class B", c)


# ---------------------------------------------------------------------------
# 4. mo2k-c08-glass-kanban-brd (3x2 = 48x32, Class B)
# Wall-mounted frosted glass agile sprint board organized into 3 neat columns
# of yellow, pink, and blue sticky notes
# ---------------------------------------------------------------------------
def gen_glass_kanban_brd() -> tuple[str, str, Canvas]:
    c = Canvas(48, 32)
    gl = R["glass"]
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    yl = R["yellow"]
    pk = R["pink"]
    bl = R["blue"]
    tl = R["teal"]
    gr = R["green"]
    rd = R["red"]
    kr = R["kuro"]

    # Floating wall drop shadow (2px bottom + right offset, opaque cool slate)
    c.rect(6, 27, 43, 28, cw[1])
    c.hline(6, 43, 28, cw[2])
    c.rect(42, 5, 43, 27, cw[1])

    # Slim frameless frosted tempered glass board (x=4..41, y=3..26 — Class B 1-2px glass bevel)
    c.rect(4, 3, 41, 26, cw[5])
    # Subtle frosted ice-aqua tint & diagonal reflection streaks
    for y in range(4, 26):
        for x in range(5, 41):
            d = x + y
            if d in (15, 16, 17, 32, 33):
                c.px(x, y, wh[6])
            elif d in (18, 19, 34, 35, 36):
                c.px(x, y, gl[6])
            elif x > 28 and y > 17:
                c.px(x, y, cw[4])

    # Crisp 1px top/left bright polished glass bevel & right/bottom aqua glass edge
    c.hline(4, 41, 3, wh[6])
    c.hline(5, 40, 4, gl[6])
    c.vline(4, 3, 26, wh[6])
    c.vline(41, 4, 26, gl[4])
    c.hline(5, 41, 26, gl[3])

    # 4 Brushed-chrome wall standoff studs
    for sx, sy in ((6, 5), (38, 5), (6, 23), (38, 23)):
        c.rect(sx, sy, sx + 1, sy + 1, st[3])
        c.px(sx, sy, st[6])
        c.px(sx + 1, sy + 1, st[1])

    # Kanban 3-column grid lines (TO DO | DOING | DONE)
    c.hline(9, 36, 8, gl[4])
    c.vline(17, 5, 24, gl[4])
    c.vline(28, 5, 24, gl[4])

    # Column header pills
    c.hline(10, 15, 6, yl[3])
    c.hline(20, 25, 6, pk[3])
    c.hline(31, 35, 6, bl[3])

    def sticky(sx: int, sy: int, hi: tuple[int, int, int, int], body: tuple[int, int, int, int], dot=None) -> None:
        c.rect(sx + 1, sy + 1, sx + 3, sy + 3, cw[2])
        c.rect(sx, sy, sx + 3, sy + 2, body)
        c.hline(sx, sx + 3, sy, hi)
        c.hline(sx + 1, sx + 2, sy + 1, cw[1])
        if dot is not None:
            c.px(sx + 3, sy + 2, dot)

    # Column 1 (Yellow & Pink backlog stickies)
    sticky(9, 10, yl[4], yl[5])
    sticky(9, 15, yl[4], yl[5])
    sticky(12, 20, pk[4], pk[5])

    # Column 2 (Pink & Blue sprint-active stickies)
    sticky(19, 10, pk[4], pk[5], rd[3])
    sticky(23, 14, bl[4], bl[5])
    sticky(19, 19, yl[4], yl[5])

    # Column 3 (Blue & Teal completed stickies)
    sticky(30, 10, bl[4], bl[5], gr[3])
    sticky(30, 15, bl[4], bl[5], gr[3])
    sticky(33, 20, tl[4], tl[5], gr[3])

    # Slim chrome clip-on marker tray at bottom center-right
    c.hline(24, 36, 26, st[6])
    c.hline(24, 36, 27, st[2])
    c.hline(26, 29, 25, kr[2])
    c.hline(31, 34, 25, pk[3])

    return ("mo2k-c08-glass-kanban-brd", "3x2 Class B", c)


# ---------------------------------------------------------------------------
# 5. mo2k-c08-smart-tv-cart (3x3 = 48x48, Class B)
# Ultra-slim conference presentation display mounted on a rolling matte-black
# A-frame cart with webcam bar and pie chart
# ---------------------------------------------------------------------------
def gen_smart_tv_cart() -> tuple[str, str, Canvas]:
    c = Canvas(48, 48)
    kr = R["kuro"]
    st = R["steel"]
    wh = R["white"]
    cw = R["coolwhite"]
    nv = R["navy"]
    bl = R["blue"]
    og = R["orange"]
    tl = R["teal"]
    gr = R["green"]
    gl = R["glass"]
    pv = R["pavement"]

    # Ground contact shadow under rolling A-frame cart
    c.ellipse(23.5, 43.2, 15.5, 2.8, pv[1])
    c.ellipse(11.5, 43.5, 3.8, 2.5, pv[0])
    c.ellipse(35.5, 43.5, 3.8, 2.5, pv[0])

    # Matte-black rolling A-frame cart stand (y=27..46)
    # Angled A-frame uprights tapering from rolling base (x=12, 34) up to TV mount (x=16, 30)
    for step in range(14):
        uy = 27 + step
        lx = 16 - (step * 4) // 13
        rx = 29 + (step * 4) // 13
        c.px(lx, uy, kr[3])
        c.px(lx + 1, uy, kr[1])
        c.px(lx + 2, uy, kr[0])
        c.px(rx, uy, kr[2])
        c.px(rx + 1, uy, kr[1])
        c.px(rx + 2, uy, kr[0])

    # Lower horizontal stabilizer crossbar
    c.hline(12, 35, 40, kr[3])
    c.hline(12, 35, 41, kr[1])

    # 3/4 AV accessory shelf (Class B lower component has genuine 3/4 depth! y=32..36)
    c.rect(13, 32, 34, 34, kr[3])
    c.hline(13, 34, 32, kr[2])
    c.hline(13, 34, 35, kr[4])   # 1px crisp front shelf edge
    c.hline(13, 34, 36, kr[0])   # 1px under-shelf shadow
    # Mini conference NUC box & clicker on shelf
    c.rect(19, 31, 25, 33, st[4])
    c.hline(19, 25, 31, st[6])
    c.px(24, 32, gl[5])
    c.rect(28, 32, 30, 33, kr[1])

    # Strictly parallel 3/4 orthographic wheel base runners (x=10..13 and x=34..37)
    for rx in (10, 34):
        # Rear caster tucked higher (y=38..40)
        c.rect(rx + 1, 38, rx + 2, 40, kr[1])
        c.px(rx + 1, 38, st[3])
        # Parallel 3/4 base runner foot (y=39..43)
        c.rect(rx, 39, rx + 3, 42, kr[2])
        c.vline(rx + 1, 39, 42, kr[4])
        c.hline(rx, rx + 3, 42, kr[4])
        # Front locking caster lower (y=43..46)
        c.rect(rx + 1, 43, rx + 2, 46, kr[1])
        c.px(rx + 1, 43, st[4])
        c.px(rx + 2, 46, kr[0])

    # Top wide-angle conference webcam bar (x=19..28, y=3..5)
    c.rect(19, 3, 28, 5, kr[1])
    c.hline(19, 28, 3, kr[4])
    c.rect(23, 4, 24, 4, gl[6])
    c.px(22, 4, nv[1])
    c.px(25, 4, nv[1])
    c.px(27, 4, gr[4])

    # Ultra-slim 4K conference display (x=5..42, y=5..27 — Class B 2px slim bezel!)
    c.box(5, 5, 42, 27, kr[0])
    c.hline(6, 41, 5, kr[4])     # 1px top slim metallic rim
    c.box(6, 6, 41, 26, kr[1])
    c.px(23, 26, gr[4])          # tiny power indicator

    # Bright corporate presentation slide canvas (x=7..40, y=7..25)
    c.rect(7, 7, 40, 25, wh[6])
    # Deep navy slide header
    c.rect(7, 7, 40, 9, nv[1])
    c.hline(9, 21, 8, wh[6])
    c.hline(34, 38, 8, tl[4])

    # Crisp Multi-Slice Pie Chart on left (cx=15.5, cy=17.5, r=6.0)
    cx, cy, rad = 15.5, 17.5, 6.0
    for y in range(11, 25):
        for x in range(9, 23):
            dx = x - cx
            dy = y - cy
            dist = math.hypot(dx, dy)
            if dist <= rad:
                ang = math.degrees(math.atan2(dy, dx))  # -180..180
                if -150 <= ang < 15:
                    # Coral-orange Q4 wedge (top-right)
                    col = og[4] if dy < 0 else og[3]
                elif 15 <= ang < 125:
                    # Emerald-teal wedge (bottom)
                    col = tl[4] if dist < 4.8 else tl[3]
                else:
                    # Corporate blue wedge (left)
                    col = bl[4] if dx < -1.5 and dy < 1 else bl[3]
                c.px(x, y, col)
    # Crisp 1px white radial slice separators
    c.line(16, 17, 21, 18, wh[6])
    c.line(15, 18, 12, 22, wh[6])
    c.line(15, 17, 11, 14, wh[6])

    # Right KPI Legend & Horizontal Metric Bars (x=25..38, y=12..23)
    rows_kpi = [
        (12, bl[3], 10),
        (16, og[3], 7),
        (20, tl[3], 8),
    ]
    for ry, col, fill_w in rows_kpi:
        c.rect(25, ry, 26, ry + 1, col)
        c.hline(28, 38, ry, cw[4])
        c.hline(28, 28 + fill_w, ry, col)
        c.hline(28, 34, ry + 1, cw[3])
    # Green +24% upward badge at bottom right
    c.rect(33, 23, 38, 24, gr[5])
    c.hline(34, 37, 23, gr[3])

    return ("mo2k-c08-smart-tv-cart", "3x3 Class B", c)


# ---------------------------------------------------------------------------
# 6. mo2k-c08-proj-screen-wall (4x3 = 64x48, Class B)
# Pulled-down matte-white corporate projection screen showing a crisp
# bar-graph slide deck in a dark top casing
# ---------------------------------------------------------------------------
def gen_proj_screen_wall() -> tuple[str, str, Canvas]:
    c = Canvas(64, 48)
    kr = R["kuro"]
    st = R["steel"]
    wh = R["white"]
    cw = R["coolwhite"]
    nv = R["navy"]
    bl = R["blue"]
    tl = R["teal"]
    gr = R["green"]
    og = R["orange"]
    rd = R["red"]
    yl = R["yellow"]

    # Wall drop shadow behind casing & hanging projection screen
    c.rect(58, 6, 59, 41, cw[1])
    c.hline(7, 59, 42, cw[1])
    c.hline(8, 59, 43, cw[2])

    # Motorized Top Roller Casing (x=3..60, y=4..9 — genuine 3/4 box housing)
    c.rect(3, 4, 60, 9, kr[1])
    c.hline(4, 59, 4, kr[2])
    c.hline(4, 59, 5, kr[3])     # 3/4 top surface of casing
    c.hline(4, 59, 6, kr[5])     # 1px crisp front bevel edge
    c.hline(4, 59, 7, kr[2])     # front face
    c.hline(4, 59, 8, kr[1])
    c.hline(3, 60, 9, kr[0])     # bottom slot shadow
    # Endcap brackets & status LED
    for bx in (5, 56):
        c.rect(bx, 4, bx + 2, 8, st[3])
        c.vline(bx, 4, 8, st[5])
    c.px(53, 7, gr[4])

    # Pulled-down matte-white projection screen sheet (x=6..57, y=10..41)
    # 2px matte-black masking borders on sides + weighted bottom bar
    c.rect(6, 10, 57, 39, kr[1])
    c.vline(6, 10, 39, kr[2])
    c.rect(5, 40, 58, 41, kr[1])
    c.hline(5, 58, 40, kr[4])
    # Centered chrome pull-handle ring (x=30..33, y=42..45)
    c.vline(31, 42, 43, st[5])
    c.vline(32, 42, 43, st[3])
    c.box(30, 43, 33, 45, st[4])
    c.px(30, 43, st[6])
    c.clear(31, 44)
    c.clear(32, 44)

    # Projected 16:9 Slide Deck Canvas (x=8..55, y=10..39)
    c.rect(8, 10, 55, 39, wh[6])
    c.hline(8, 55, 10, cw[4])    # top roller cast shadow on fabric
    c.hline(8, 55, 39, wh[5])

    # Corporate Navy Header Banner (x=9..54, y=11..14)
    c.rect(9, 11, 54, 14, nv[1])
    c.hline(9, 54, 14, nv[2])
    c.rect(11, 12, 24, 13, wh[6])
    c.rect(26, 12, 31, 13, bl[5])
    c.rect(48, 12, 52, 13, og[4])

    # Left KPI Summary Card & Bullet List (x=10..22, y=17..36)
    c.box(10, 17, 22, 26, cw[3])
    c.rect(11, 18, 21, 25, cw[5])
    c.hline(11, 21, 18, bl[3])
    c.rect(12, 20, 16, 22, nv[2])
    c.rect(17, 23, 20, 24, gr[4])
    # 3 crisp bullet items below card
    for by, bc in ((29, bl[3]), (32, tl[3]), (35, og[3])):
        c.px(11, by, bc)
        c.hline(13, 21, by, st[3])
        c.hline(13, 18, by + 1, cw[3])

    # Right Crisp 4-Bar Rising Chart + Trend Line (x=25..53, y=17..37)
    for gy in (19, 23, 27, 31):
        c.hline(27, 52, gy, cw[4])
    # Axes
    c.vline(26, 17, 35, st[2])
    c.hline(26, 53, 35, st[2])

    bars = [
        (29, 29, bl[5], bl[4]),
        (35, 25, bl[4], bl[3]),
        (41, 22, tl[4], tl[3]),
        (47, 18, gr[4], gr[3]),
    ]
    for bx, top_y, hi_c, body_c in bars:
        c.rect(bx, top_y, bx + 3, 34, body_c)
        c.vline(bx, top_y, 34, hi_c)
        c.hline(bx, bx + 3, top_y, hi_c)
        # X-axis tick label
        c.hline(bx + 1, bx + 2, 37, st[3])

    # Rising coral-red trend curve across bar tops
    pts = [(30, 27), (36, 23), (42, 20), (48, 16)]
    for i in range(len(pts) - 1):
        c.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], rd[3])
    for px_x, px_y in pts:
        c.rect(px_x, px_y, px_x + 1, px_y + 1, rd[3])
        c.px(px_x, px_y, yl[5])

    return ("mo2k-c08-proj-screen-wall", "4x3 Class B", c)


# ---------------------------------------------------------------------------
# 7. mo2k-c08-podium-lecture (2x2 = 32x32, Class A)
# Modern oak-and-steel presentation lectern with gooseneck microphone,
# open laptop, and glass of water
# ---------------------------------------------------------------------------
def gen_podium_lecture() -> tuple[str, str, Canvas]:
    c = Canvas(32, 32)
    cd = R["cedar"]
    dw = R["darkwood"]
    wd = R["wood"]
    st = R["steel"]
    kr = R["kuro"]
    gl = R["glass"]
    wh = R["white"]
    bl = R["blue"]
    nv = R["navy"]
    rd = R["red"]
    pv = R["pavement"]

    # Ground contact shadow
    c.ellipse(16.0, 29.2, 11.5, 2.0, pv[0])
    c.hline(6, 26, 30, pv[1])

    # 3/4 Brushed-Steel Base Plinth (x=6..25, y=25..29 — visible 3px 3/4 top + 2px front!)
    c.box(6, 25, 25, 29, st[1])
    c.rect(7, 25, 24, 26, st[4])
    c.hline(7, 20, 25, st[5])
    c.hline(7, 24, 27, st[6])    # 1px crisp front bevel on base top
    c.hline(7, 24, 28, st[2])    # front plinth face

    # Oak-and-Steel Vertical Column (x=8..23, y=16..25)
    c.rect(8, 16, 9, 25, st[4])
    c.vline(8, 16, 25, st[1])
    c.vline(9, 16, 25, st[5])
    c.rect(22, 16, 23, 25, st[2])
    c.vline(23, 16, 25, st[1])
    # Warm golden-oak front modesty panel with vertical woodgrain
    for y in range(16, 26):
        for x in range(10, 22):
            col = cd[3] if x < 17 else cd[2]
            if x in (12, 16, 19):
                col = wd[3] if y % 3 == 0 else col
            if y == 16:
                col = dw[1]  # crisp 1px eave shadow under overhanging reading deck!
            elif y == 17:
                col = wd[2]
            c.px(x, y, col)
    # Brushed-silver conference crest plaque on front
    c.rect(14, 19, 17, 22, st[5])
    c.hline(14, 17, 19, st[6])
    c.rect(15, 20, 16, 21, nv[2])

    # Class A Generous 3/4 Rectangular Oak Reading Deck (x=5..26, y=6..15 — 8px top + 2px front!)
    # Strictly vertical sides x=5 and x=26 (NO trapezoid!)
    c.box(5, 6, 26, 15, dw[1])
    c.rect(6, 7, 25, 12, cd[4])
    c.hline(6, 25, 7, cd[5])
    c.vline(6, 7, 12, cd[5])
    # Subtle oak grain
    c.hline(17, 23, 10, cd[3])
    # 1px bright raised book-stop front lip (y=13) + 2px front thickness (y=14..15)
    c.hline(6, 25, 13, cd[6])
    c.hline(6, 25, 14, cd[3])
    c.hline(6, 17, 14, cd[4])
    c.hline(6, 25, 15, wd[2])

    # Open Laptop on left of reading deck (x=8..16, y=7..12)
    c.rect(8, 7, 15, 9, kr[1])
    c.rect(9, 7, 14, 8, bl[4])
    c.hline(9, 11, 7, wh[6])
    c.rect(8, 10, 15, 12, st[5])
    c.hline(9, 14, 10, kr[2])
    c.hline(9, 14, 11, kr[3])

    # Clear glass of water on right (x=18..20, y=8..11)
    c.rect(18, 8, 20, 11, gl[5])
    c.vline(18, 8, 11, wh[6])
    c.vline(20, 9, 11, gl[3])

    # Flexible black gooseneck microphone rising from right rear (x=23, y=9 -> curving to x=18, y=3)
    c.rect(22, 8, 24, 9, kr[2])
    c.vline(23, 4, 8, kr[1])
    c.vline(24, 5, 7, kr[3])
    c.hline(19, 22, 3, kr[2])
    c.px(22, 4, kr[1])
    # Mic windscreen capsule + tiny red live ring
    c.rect(17, 3, 19, 4, kr[1])
    c.px(17, 3, kr[3])
    c.px(19, 3, rd[3])

    return ("mo2k-c08-podium-lecture", "2x2 Class A", c)


# ---------------------------------------------------------------------------
# 8. mo2k-c08-flipchart-easel (2x3 = 32x48, Class C)
# Tripod office presentation easel holding a large paper flipchart pad
# sketched with mind-map diagrams
# ---------------------------------------------------------------------------
def gen_flipchart_easel() -> tuple[str, str, Canvas]:
    c = Canvas(32, 48)
    kr = R["kuro"]
    st = R["steel"]
    wh = R["white"]
    cw = R["coolwhite"]
    nv = R["navy"]
    og = R["orange"]
    bl = R["blue"]
    tl = R["teal"]
    gr = R["green"]
    pk = R["pink"]
    rd = R["red"]
    pv = R["pavement"]

    # Class C 3/4 Tripod Ground Contact Shadow connecting rear foot (16,40) & front feet (6,45), (25,45)
    c.line(15, 40, 6, 45, pv[1])
    c.line(16, 40, 25, 45, pv[1])
    c.hline(6, 25, 45, pv[1])
    c.ellipse(6.5, 45.2, 2.5, 1.2, pv[0])
    c.ellipse(24.5, 45.2, 2.5, 1.2, pv[0])
    c.ellipse(15.5, 40.2, 2.2, 1.1, pv[0])

    # Rear center tripod leg (depth-offset higher y=32..40 & darker!)
    c.vline(15, 32, 40, kr[2])
    c.vline(16, 32, 40, kr[0])
    # Horizontal tripod spreader brace
    c.hline(10, 21, 36, kr[2])

    # Slender front-left & front-right tubular steel tripod legs (2px thick, reaching y=45)
    for step in range(14):
        ly = 32 + step
        lx = 9 - (step * 3) // 13
        rx = 21 + (step * 3) // 13
        c.px(lx, ly, st[4] if step < 12 else kr[1])
        c.px(lx + 1, ly, kr[1] if step < 12 else kr[0])
        c.px(rx, ly, kr[3] if step < 12 else kr[1])
        c.px(rx + 1, ly, kr[0])

    # Top tripod apex hinge peeking above clamp (x=15..16, y=2..3)
    c.rect(15, 2, 16, 3, kr[2])
    c.px(15, 2, st[4])

    # Easel frame & top spring paper clamp (x=6..25, y=4..31)
    c.box(6, 5, 25, 31, kr[1])
    # Top charcoal/silver spring clamp bar (y=4..7)
    c.rect(6, 4, 25, 7, kr[2])
    c.hline(6, 25, 4, st[5])
    c.hline(7, 24, 5, kr[3])
    c.hline(6, 25, 7, kr[0])
    # Two silver pad-hanging pins
    c.px(10, 6, st[6])
    c.px(21, 6, st[6])

    # Large white flipchart paper pad (x=7..24, y=8..30)
    c.rect(7, 8, 24, 30, wh[6])
    c.hline(7, 24, 8, cw[4])
    c.vline(24, 8, 30, wh[5])
    # Curled bottom-right page corner revealing next sheet underneath!
    c.rect(21, 27, 24, 30, cw[3])
    c.line(21, 30, 24, 27, wh[5])
    c.px(21, 27, wh[4])
    c.px(22, 27, wh[4])
    c.px(21, 28, wh[4])
    c.px(23, 29, wh[6])
    c.px(24, 30, wh[6])

    # Crisp Mind-Map Diagram sketched on flipchart
    # Title bar
    c.hline(9, 19, 10, nv[2])
    # Radiating marker branches from center (15, 19)
    c.line(15, 19, 10, 14, kr[3])
    c.line(16, 19, 21, 14, kr[3])
    c.line(15, 20, 10, 25, kr[3])
    c.line(16, 20, 20, 25, kr[3])

    # Central Coral-Orange Core Idea Box (x=13..18, y=18..21)
    c.box(13, 18, 18, 21, og[3])
    c.rect(14, 19, 17, 20, og[5])

    # 4 Satellite Mind-Map Nodes
    # Top-left Blue
    c.rect(8, 12, 11, 14, bl[5])
    c.hline(8, 11, 12, bl[3])
    # Top-right Teal
    c.rect(19, 12, 22, 14, tl[5])
    c.hline(19, 22, 12, tl[3])
    # Bottom-left Green
    c.rect(8, 24, 11, 26, gr[5])
    c.hline(8, 11, 24, gr[3])
    # Bottom-right Pink
    c.rect(18, 24, 21, 26, pk[5])
    c.hline(18, 21, 24, pk[3])

    # Slim protruding aluminum marker ledge (x=6..25, y=31..32)
    c.hline(6, 25, 31, st[5])
    c.hline(6, 25, 32, st[2])
    c.hline(9, 13, 31, rd[3])
    c.hline(16, 20, 31, bl[3])

    return ("mo2k-c08-flipchart-easel", "2x3 Class C", c)


# ---------------------------------------------------------------------------
# 9. mo2k-c08-video-conf-bar (2x2 = 32x32, Class B)
# Compact glass-top huddle desk holding a slim video-call display,
# wide-angle camera bar, and touch controller puck
# ---------------------------------------------------------------------------
def gen_video_conf_bar() -> tuple[str, str, Canvas]:
    c = Canvas(32, 32)
    kr = R["kuro"]
    st = R["steel"]
    gl = R["glass"]
    cw = R["coolwhite"]
    wh = R["white"]
    nv = R["navy"]
    tl = R["teal"]
    bl = R["blue"]
    og = R["orange"]
    gr = R["green"]
    rd = R["red"]
    kn = R["kinari"]
    cd = R["cedar"]
    dw = R["darkwood"]
    ti = R["tile"]
    pv = R["pavement"]

    # Ground contact shadow
    c.ellipse(15.5, 29.0, 12.5, 2.0, pv[1])
    c.ellipse(15.5, 29.2, 10.0, 1.3, pv[0])

    # Upper Slim Video-Call Display (x=5..26, y=2..14 — Class B 1-2px slim bezel!)
    c.box(5, 2, 26, 14, kr[0])
    c.hline(6, 25, 2, kr[4])     # 1px top slim metallic highlight
    c.vline(15, 14, 17, st[3])   # neck post behind soundbar
    c.vline(16, 14, 17, kr[1])

    # 2x2 Remote Team Video-Call Grid (x=6..25, y=3..13)
    # Quadrant backgrounds
    c.rect(6, 3, 15, 7, ti[2])     # top-left participant
    c.rect(16, 3, 25, 7, nv[2])    # top-right participant
    c.rect(6, 9, 15, 13, ti[3])    # bottom-left participant
    c.rect(16, 9, 25, 13, wh[5])   # bottom-right shared chart slide
    # Grid dividers
    c.hline(6, 25, 8, kr[1])
    c.vline(15, 3, 13, kr[1])
    # Active speaker green pip on top-left tile
    c.px(6, 3, gr[4])
    c.px(7, 3, gr[4])

    # 3 crisp mini remote participant busts
    # Top-left person
    c.rect(10, 4, 11, 5, kn[4])
    c.hline(10, 11, 3, dw[2])
    c.rect(9, 6, 12, 7, bl[4])
    # Top-right person
    c.rect(20, 4, 21, 5, kn[3])
    c.hline(20, 21, 3, kr[1])
    c.rect(19, 6, 22, 7, og[4])
    # Bottom-left person
    c.rect(10, 10, 11, 11, kn[4])
    c.hline(10, 11, 9, cd[3])
    c.rect(9, 12, 12, 13, tl[4])
    # Bottom-right mini screen-share chart
    c.hline(17, 24, 9, nv[2])
    c.rect(18, 11, 19, 12, bl[3])
    c.rect(20, 10, 21, 12, tl[3])
    c.rect(22, 10, 23, 12, gr[3])

    # Wide-Angle Camera & Soundbar mounted below screen (x=7..24, y=15..16)
    c.rect(7, 15, 24, 16, kr[1])
    c.hline(7, 24, 15, kr[3])
    # Centered wide-angle optical glass lens + active LED
    c.rect(15, 15, 16, 16, gl[6])
    c.px(14, 15, nv[0])
    c.px(17, 15, nv[0])
    c.px(10, 15, gr[4])

    # Lower Body: Compact Frosted Glass-Top Huddle Desk (x=3..28, y=17..29 — Class A 7px 3/4 top!)
    # Recessed back legs (higher y=24..27, darker steel)
    c.rect(7, 24, 8, 27, st[2])
    c.rect(23, 24, 24, 27, st[2])
    # Front brushed-steel legs (x=4..5 and x=26..27, y=24..29)
    c.rect(4, 24, 5, 29, st[4])
    c.vline(4, 24, 29, st[5])
    c.rect(26, 24, 27, 29, st[3])
    c.vline(27, 24, 29, st[1])

    # Strictly rectangular 3/4 Tempered Smoked-Aqua Glass Tabletop (x=3..28, y=17..23, 7px deep!)
    c.box(3, 17, 28, 23, st[2])
    c.hline(4, 27, 17, gl[4])
    for y in range(18, 23):
        for x in range(4, 28):
            col = gl[4] if y < 21 else gl[3]
            if (x + y) in (24, 25, 35, 36):
                col = gl[6]
            elif (x + y) in (26, 37):
                col = gl[5]
            c.px(x, y, col)
    # 1px crisp polished aqua-white glass front bevel (y=23) + 1px dark steel under-frame (y=24)
    c.hline(4, 27, 23, gl[6])
    c.hline(5, 16, 23, wh[6])
    c.hline(3, 28, 24, kr[1])

    # Touch Controller Puck Console centered on glass desk (x=13..18, y=19..21)
    c.rect(13, 19, 18, 21, kr[0])
    c.rect(14, 19, 17, 20, kr[2])
    c.px(14, 19, gr[4])          # join/accept green button
    c.px(17, 19, rd[4])          # end/mute red button
    c.hline(15, 16, 20, wh[6])

    # Small notepad on left + steel tumbler on right
    c.rect(6, 19, 9, 21, wh[6])
    c.hline(7, 8, 20, bl[3])
    c.rect(22, 18, 23, 21, st[6])
    c.hline(22, 23, 18, kr[1])

    return ("mo2k-c08-video-conf-bar", "2x2 Class B", c)


# ---------------------------------------------------------------------------
# 10. mo2k-c08-room-tablet-sign (1x2 = 16x32, Class B)
# Wall-mounted sleek meeting-room booking tablet glowing green/red LED strip
# beside room name plaque
# ---------------------------------------------------------------------------
def gen_room_tablet_sign() -> tuple[str, str, Canvas]:
    c = Canvas(16, 32)
    kr = R["kuro"]
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    wd = R["wood"]
    cd = R["cedar"]
    nv = R["navy"]
    gr = R["green"]
    rd = R["red"]
    gl = R["glass"]

    # Top Unit: Architectural Walnut & Brushed-Steel Room Name Plaque (x=2..13, y=4..10)
    # Subtle wall drop shadow
    c.hline(3, 14, 11, cw[2])
    c.vline(14, 5, 11, cw[2])
    # Slim Class B 1px top bevel + plaque body
    c.rect(2, 4, 13, 10, st[1])
    c.hline(2, 13, 4, st[6])     # 1px top brushed steel bevel
    # Left warm walnut accent block + right brushed steel room-number plate
    c.rect(3, 5, 5, 9, wd[4])
    c.vline(3, 5, 9, cd[5])
    c.px(4, 7, wh[6])            # crisp meeting-room dot/icon
    c.rect(6, 5, 12, 9, st[5])
    c.hline(6, 12, 5, st[6])
    # Crisp dark room number/text glyph ("3B" / bars)
    c.hline(7, 8, 6, kr[1])
    c.px(8, 7, kr[1])
    c.hline(7, 8, 8, kr[1])
    c.vline(10, 6, 8, kr[1])
    c.px(11, 7, kr[1])
    c.px(11, 8, kr[1])

    # Lower Unit: Sleek Meeting-Room Booking Tablet w/ Glowing Green & Red LED Strips (x=1..14, y=13..26)
    # Wall drop shadow
    c.hline(3, 14, 27, cw[1])
    c.hline(3, 14, 28, cw[2])
    c.vline(14, 15, 27, cw[2])

    # Glowing side LED availability halo strips (left=green active availability, right=green/red split schedule LED!)
    c.vline(1, 14, 25, gr[4])
    c.vline(1, 15, 20, gr[5])
    c.vline(14, 14, 19, gr[4])
    c.vline(14, 21, 25, rd[4])   # lower-right glowing red upcoming-busy LED strip!

    # Slim matte-black tablet bezel (x=2..13, y=13..26 — Class B 1px slim top bevel)
    c.box(2, 13, 13, 26, kr[1])
    c.hline(2, 13, 13, kr[4])
    c.vline(2, 14, 25, gr[3])
    c.vline(13, 14, 19, gr[3])
    c.vline(13, 21, 25, rd[3])

    # Dark glass touchscreen UI (x=3..12, y=14..25)
    c.rect(3, 14, 12, 25, nv[0])
    # Top green "AVAILABLE NOW" status banner (y=14..17)
    c.rect(3, 14, 12, 17, gr[2])
    c.hline(3, 12, 14, gr[4])
    c.hline(4, 9, 15, wh[6])     # crisp white status title
    c.hline(4, 7, 16, gr[5])

    # Middle time / room schedule readout (y=18..21)
    c.hline(4, 8, 19, wh[6])
    c.hline(4, 10, 20, gl[5])

    # Bottom red "14:00 BUSY / BOOK" timeline block (y=22..24)
    c.rect(3, 22, 12, 24, rd[2])
    c.hline(4, 11, 22, rd[4])
    c.hline(4, 8, 23, wh[6])

    return ("mo2k-c08-room-tablet-sign", "1x2 Class B", c)


GENERATORS = [
    gen_conf_table_long,
    gen_conf_table_round,
    gen_whiteboard_roll,
    gen_glass_kanban_brd,
    gen_smart_tv_cart,
    gen_proj_screen_wall,
    gen_podium_lecture,
    gen_flipchart_easel,
    gen_video_conf_bar,
    gen_room_tablet_sign,
]


def build_preview_4x(items: list[tuple[str, str, Canvas]]) -> Path:
    scale = 4
    cols = 5
    rows = (len(items) + cols - 1) // cols
    cell_w = 80 * scale + 32
    cell_h = 48 * scale + 54
    pad = 20
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = pad * 2 + 34 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 26, 40, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 12),
        "Modern Objects 2000 - c08_b02 (Conference / Whiteboard / Presentation 10) @ 4x | Palette: fable-city.json",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (name, meta, canvas) in enumerate(items):
        col = idx % cols
        row = idx // cols
        ox = pad + col * cell_w
        oy = pad + 34 + row * cell_h

        # Card background
        draw.rectangle([ox + 4, oy + 4, ox + cell_w - 6, oy + cell_h - 6], fill=(42, 38, 58, 255), outline=(84, 76, 104, 255))

        sw, sh = canvas.w * scale, canvas.h * scale
        sx = ox + (cell_w - sw) // 2
        sy = oy + 12 + (48 * scale - sh) // 2

        # Subtle checkerboard inside sprite canvas bounds
        step = 8 * scale
        for cy in range(0, sh, 16):
            for cx in range(0, sw, 16):
                chk = (56, 52, 74, 255) if ((cx // 16) + (cy // 16)) % 2 == 0 else (48, 44, 64, 255)
                draw.rectangle([sx + cx, sy + cy, min(sx + sw - 1, sx + cx + 15), min(sy + sh - 1, sy + cy + 15)], fill=chk)

        # Paste 4x nearest-neighbor sprite
        up = canvas.im.resize((sw, sh), Image.Resampling.NEAREST)
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + sw, sy + sh], outline=(112, 106, 128, 255))

        short = name.replace("mo2k-c08-", "")
        draw.text((ox + 10, oy + cell_h - 36), short, fill=(252, 250, 244, 255), font=font)
        draw.text((ox + 10, oy + cell_h - 22), f"{canvas.w}x{canvas.h}px ({meta})", fill=(164, 220, 192, 255), font=font)

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    rendered: list[tuple[str, str, Canvas]] = []
    for fn in GENERATORS:
        name, meta, canvas = fn()
        out = canvas.save(name)
        rendered.append((name, meta, canvas))
        print(f"Wrote {out.relative_to(ROOT)} ({canvas.w}x{canvas.h})")
    prev = build_preview_4x(rendered)
    print(f"Wrote 4x preview -> {prev.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
