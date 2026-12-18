#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 pixel-art generator for:
Japanese Rural Objects - J01 (j01_inaka_farm), Batch j01_b03
(논 수로·물꼬·배수문·펌프·우물·대나무수로 10종)

Palette locked 100% to harness/object-gen-v2/palettes/fable-city.json
Binary alpha (0 or 255), zero pure black (#000000).
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    pal: dict[str, list[tuple[int, int, int, int]]] = {}
    for ramp_name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            h = hx.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {ramp_name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        pal[ramp_name] = cols
    return pal


P = load_palette()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int] | None) -> None:
        if c is None:
            return
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0)

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, c)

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

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]
    ) -> None:
        x0 = int(cx - rx - 1)
        x1 = int(cx + rx + 1)
        y0 = int(cy - ry - 1)
        y1 = int(cy + ry + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.1)
                ny = (y - cy) / max(ry, 0.1)
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, c)

    def ellipse_ring(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        c: tuple[int, int, int, int],
        thickness: float = 0.34,
    ) -> None:
        x0 = int(cx - rx - 1)
        x1 = int(cx + rx + 1)
        y0 = int(cy - ry - 1)
        y1 = int(cy + ry + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.1)
                ny = (y - cy) / max(ry, 0.1)
                d = (nx * nx + ny * ny) ** 0.5
                if 1.0 - thickness <= d <= 1.06:
                    self.set(x, y, c)

    def moss_tuft(self, cx: int, cy: int, bright: bool = True) -> None:
        m = P["moss"]
        self.set(cx, cy, m[3 if bright else 2])
        self.set(cx - 1, cy, m[2 if bright else 1])
        self.set(cx + 1, cy, m[1])
        if bright:
            self.set(cx, cy - 1, m[4])

    def grass_cluster(self, cx: int, cy: int, variant: int = 0) -> None:
        lw = P["lawn"]
        fl = P["foliage"]
        self.set(cx, cy, lw[2])
        self.set(cx - 1, cy, lw[3])
        self.set(cx + 1, cy, fl[2])
        self.set(cx, cy - 1, lw[4 if variant % 2 == 0 else 3])
        if variant % 3 == 0:
            self.set(cx - 1, cy - 1, lw[5])
        else:
            self.set(cx + 1, cy - 1, lw[3])


def draw_organic_turf_bank(c: Canvas, x0: int, x1: int, y0: int, y1: int, ditch_side: str) -> None:
    """Draws an organic non-rectangular grassy rural ditch bank."""
    fol = P["foliage"]
    lwn = P["lawn"]
    sol = P["soil"]
    ear = P["earth"]

    for y in range(y0, y1 + 1):
        # Softly scalloped outer edge so it never looks like a rigid rectangle box
        jag = ((y * 7) % 3) - 1
        if y in (y0, y1):
            inset = 3
        elif y in (y0 + 1, y1 - 1):
            inset = 1 + max(0, jag)
        else:
            inset = max(0, jag)

        if ditch_side == "right":  # bank is on the left of ditch (outer edge is x0)
            lx = x0 + inset
            rx = x1
        else:  # bank is on the right of ditch (outer edge is x1)
            lx = x0
            rx = x1 - inset

        if lx <= rx:
            c.hline(lx, rx, y, fol[1])
            c.set(lx, y, fol[0])
            c.set(rx, y, fol[0])

    # Top and bottom irregular turf contour
    c.hline(x0 + 3, x1 - 2, y0, fol[0])
    c.hline(x0 + 2, x1 - 2, y1, sol[0])
    c.hline(x0 + 3, x1 - 3, y1 - 1, sol[2])

    # Rich 2-4px grass clusters inside bank
    for gy in range(y0 + 2, y1 - 1, 4):
        for gx in range(x0 + 2, x1 - 1, 3):
            if c.get(gx, gy)[3] == 255:
                c.grass_cluster(gx, gy, (gx + gy) % 3)

    # Soil shoulder right next to the canal wall
    edge_x = x1 if ditch_side == "right" else x0
    for y in range(y0 + 1, y1):
        c.set(edge_x, y, ear[1] if y % 3 else sol[2])
    c.set(x0 + 4, y0 + 2, lwn[5])


def build_sluice_gate_iron() -> Image.Image:
    """1. jp-j01-sluice-gate-iron (32x32, Form-Class A)
    Concrete Japanese paddy irrigation canal sluice gate (suimon) with tall
    threaded steel spindle, iron gate plate, and weathered vermilion handwheel.
    """
    c = Canvas(32, 32)
    con = P["concrete"]
    pav = P["pavement"]
    stl = P["steel"]
    kaw = P["kawara"]
    red = P["red"]
    aka = P["aka"]
    gls = P["glass"]
    tel = P["teal"]
    cwh = P["coolwhite"]
    wht = P["white"]
    mos = P["moss"]
    brk = P["brick"]

    # Ground shadow & submerged canal bed apron
    c.rect(3, 29, 30, 30, pav[0])
    c.hline(5, 29, 31, con[0])

    # Canal water stream flowing between concrete piers (x=8..23, y=22..30)
    c.rect(8, 22, 23, 30, gls[2])
    c.rect(9, 24, 22, 30, tel[2])
    c.hline(9, 22, 27, gls[3])
    c.hline(10, 21, 29, gls[4])

    # Iron sluice gate plate (x=9..22, y=15..24) with bottom water gap at y=25..26
    c.rect(9, 15, 22, 24, kaw[2])
    c.vline(9, 15, 24, stl[0])
    c.vline(22, 15, 24, stl[0])
    c.hline(9, 22, 24, stl[0])
    # Horizontal stiffening steel ribs on iron gate plate
    for ry in (16, 20, 23):
        c.hline(10, 21, ry, kaw[4])
        if ry < 23:
            c.hline(10, 21, ry + 1, kaw[1])
    # Central vertical steel clevis bar & rivets + rust streaks
    c.rect(14, 15, 17, 16, stl[4])
    c.vline(15, 15, 23, stl[4])
    c.vline(16, 15, 23, stl[1])
    for rx in (11, 13, 18, 20):
        c.set(rx, 15, stl[5])
        c.set(rx, 19, stl[4])
        c.set(rx, 22, stl[4])
    c.vline(12, 17, 22, brk[2])
    c.set(19, 18, brk[3])
    c.set(19, 21, brk[2])

    # Sparkling foaming water gushing out from underneath the raised iron plate
    c.hline(9, 22, 25, wht[6])
    c.hline(9, 22, 26, cwh[5])
    for fx in (9, 12, 15, 17, 20, 22):
        c.set(fx, 26, wht[6])
        c.set(fx, 27, gls[6])
    for fx in (11, 14, 18, 21):
        c.set(fx, 28, gls[6])
        c.set(fx - 1, 29, gls[5])
    c.set(13, 30, cwh[5])
    c.set(18, 30, cwh[5])

    # Left & Right Class-A Concrete Pier Walls + Top Concrete Cross-Beam (x=2..29, y=7..14)
    # 1) Concrete top flat plane (5px deep: y=7..11) -> pure Class A 3/4 top!
    c.rect(2, 7, 29, 11, con[4])
    c.hline(3, 28, 7, con[1])       # back top outline
    c.hline(3, 28, 8, con[5])       # sunlit top plane highlight
    c.vline(2, 8, 28, con[0])       # outer left vertical edge
    c.vline(29, 8, 28, con[0])      # outer right vertical edge
    # Pier cap seams & subtle pitting on top plane
    c.vline(8, 8, 11, con[3])
    c.vline(23, 8, 11, con[3])
    c.set(5, 9, con[3])
    c.set(26, 10, con[3])
    # 1px crisp front bevel (y=11) + 1px shadow eave (y=12) + front lintel face (y=13..14)
    c.hline(3, 28, 11, con[6])
    c.hline(3, 28, 12, con[1])
    c.rect(3, 13, 28, 14, con[3])
    c.hline(9, 22, 14, con[0])      # underside of lintel over gate

    # Threaded steel spindle visibly connecting lintel down to iron gate clevis
    c.vline(15, 13, 15, stl[5])
    c.vline(16, 13, 15, stl[2])

    # Left concrete pier vertical front face (x=3..8, y=13..28)
    c.rect(3, 13, 8, 28, con[3])
    c.vline(3, 13, 28, con[4])      # left lit edge
    c.vline(8, 14, 28, con[1])      # inner guide slot shadow
    c.vline(9, 15, 25, stl[1])      # steel gate guide rail
    c.hline(3, 8, 20, con[2])       # formwork seam
    c.rect(2, 26, 8, 29, con[2])
    c.hline(3, 7, 26, con[5])
    c.hline(2, 8, 29, con[0])

    # Right concrete pier vertical front face (x=23..28, y=13..28)
    c.rect(23, 13, 28, 28, con[3])
    c.vline(23, 14, 28, con[1])     # inner guide slot shadow
    c.vline(22, 15, 25, stl[1])     # steel gate guide rail
    c.vline(28, 13, 28, con[2])     # right shaded edge
    c.hline(23, 28, 20, con[2])     # formwork seam
    c.rect(23, 26, 29, 29, con[2])
    c.hline(24, 28, 26, con[4])
    c.hline(23, 29, 29, con[0])

    # Damp waterline & moss tufts on lower concrete piers
    c.moss_tuft(5, 25, bright=True)
    c.moss_tuft(7, 27, bright=False)
    c.moss_tuft(25, 25, bright=True)
    c.moss_tuft(27, 27, bright=False)
    c.set(4, 19, mos[2])
    c.set(26, 14, mos[2])

    # Cast-iron gearbox pedestal mounted on top beam center (x=12..19, y=7..10)
    c.rect(12, 8, 19, 10, stl[1])
    c.rect(13, 7, 18, 9, stl[3])
    c.hline(13, 18, 7, stl[5])
    c.hline(18, 21, 9, con[2])
    c.hline(17, 20, 10, con[2])

    # Weathered Vermilion Handwheel (3/4 horizontal ellipse at y=3..6, x=10..21)
    c.hline(11, 20, 3, red[2])
    c.hline(10, 21, 4, red[3])
    c.hline(10, 21, 5, red[4])
    c.hline(11, 20, 6, red[1])
    # Open sky gaps between wheel spokes above y=7!
    c.clear(12, 4)
    c.clear(13, 4)
    c.clear(18, 4)
    c.clear(19, 4)
    c.clear(13, 5)
    c.clear(18, 5)
    # Spokes connecting hub to vermilion rim
    c.set(12, 5, red[2])
    c.set(19, 5, red[2])
    # Highlights & weathered rust chips on vermilion wheel rim
    c.hline(12, 18, 3, red[4])
    c.set(10, 4, red[5])
    c.set(11, 5, aka[5])
    c.set(17, 6, aka[3])
    c.set(20, 5, red[3])
    # Central iron wheel hub
    c.rect(14, 4, 17, 6, stl[2])
    c.hline(15, 16, 4, stl[5])

    # Tall threaded steel spindle protruding above the handwheel (y=0..4, x=15..16)
    for sy in range(1, 5):
        if sy % 2 == 1:
            c.set(15, sy, stl[6])
            c.set(16, sy, stl[3])
        else:
            c.set(15, sy, stl[3])
            c.set(16, sy, stl[1])
    c.hline(15, 16, 0, stl[5])

    return c.img


def build_sluice_gate_wood() -> Image.Image:
    """2. jp-j01-sluice-gate-wood (32x32, Form-Class A)
    Mossy stone-walled rural irrigation channel fitted with removable weathered
    cedar water-diversion planks and trickling sparkling water.
    """
    c = Canvas(32, 32)
    stn = P["stone"]
    flg = P["flagstone"]
    ced = P["cedar"]
    wod = P["wood"]
    dwd = P["darkwood"]
    gls = P["glass"]
    tel = P["teal"]
    cwh = P["coolwhite"]
    wht = P["white"]
    stl = P["steel"]
    mos = P["moss"]
    fol = P["foliage"]
    pav = P["pavement"]

    # Grounded shadow around stone channel walls
    c.rect(2, 29, 30, 30, pav[0])

    # Upstream high water behind the cedar diversion planks (x=9..22, y=5..9)
    c.rect(9, 5, 22, 9, gls[2])
    c.hline(10, 21, 6, tel[3])
    c.hline(11, 16, 7, gls[5])
    c.hline(17, 20, 8, gls[4])

    # Downstream lower pool below the planks (x=9..22, y=22..30)
    c.rect(9, 22, 22, 30, gls[1])
    c.rect(10, 23, 21, 30, tel[2])
    c.hline(10, 21, 26, gls[3])
    c.hline(11, 20, 29, tel[3])

    # Removable weathered cedar stop-logs (seki-ita, x=10..21, y=8..22)
    # 3px 3/4 top edge of top cedar board (y=8..10) with central spillway notch (x=14..17)
    c.rect(10, 8, 21, 10, ced[4])
    c.hline(10, 21, 8, wod[1])
    c.hline(10, 13, 9, ced[6])
    c.hline(18, 21, 9, ced[6])
    c.rect(14, 8, 17, 9, gls[4])
    c.hline(14, 17, 10, ced[5])

    # Three wide horizontal removable cedar planks clearly visible on both sides of trickle!
    # Plank 1 (y=11..14)
    c.rect(10, 11, 21, 14, ced[3])
    c.hline(10, 21, 11, ced[5])
    c.hline(10, 21, 14, wod[1])
    c.set(12, 12, ced[4])
    c.set(19, 13, wod[3])
    # Plank 2 (y=15..18)
    c.rect(10, 15, 21, 18, wod[4])
    c.hline(10, 21, 15, ced[4])
    c.hline(10, 21, 18, dwd[1])
    c.set(11, 16, wod[3])
    c.set(19, 17, mos[2])
    # Plank 3 (y=19..22, wet dark lower board)
    c.rect(10, 19, 21, 22, dwd[4])
    c.hline(10, 21, 19, wod[4])
    c.hline(10, 21, 22, dwd[1])
    c.set(11, 21, mos[1])
    c.set(20, 21, mos[2])

    # Two iron pull-handles on top cedar plank shoulders (x=11, x=20)
    c.set(11, 8, stl[5])
    c.set(11, 9, stl[2])
    c.set(20, 8, stl[5])
    c.set(20, 9, stl[2])

    # Sparkling central water trickle spilling over notch (x=14..17, y=10..23) + thin leak droplet at x=12
    c.rect(14, 10, 17, 23, gls[4])
    c.vline(15, 10, 23, gls[6])
    c.vline(16, 10, 23, gls[5])
    for sy in (10, 13, 16, 19, 22):
        c.set(15, sy, wht[6])
        c.set(16, sy + 1, cwh[5])
    # Delicate secondary water trickle leaking through plank seam at x=12, y=15..22
    c.vline(12, 15, 22, gls[4])
    c.set(12, 17, cwh[5])
    c.set(12, 20, gls[6])

    # Frothy white splash & concentric ripples in downstream pool
    c.hline(13, 18, 23, wht[6])
    c.hline(11, 20, 24, cwh[5])
    c.hline(10, 21, 25, gls[5])
    c.set(14, 25, wht[6])
    c.set(17, 25, wht[6])
    c.hline(12, 19, 27, gls[5])
    c.set(11, 28, gls[4])
    c.set(20, 28, gls[4])

    # Left & Right Class-A Mossy Cut-Stone Channel Walls (x=1..9 and x=22..30)
    # Deep 3/4 Top Stone Coping Slabs: y=4..11 (8px deep top surface!)
    for x0, x1 in ((1, 9), (22, 30)):
        c.rect(x0, 4, x1, 11, stn[4])
        c.hline(x0 + 1, x1 - 1, 4, stn[0])
        c.vline(x0, 5, 28, stn[0])
        c.vline(x1, 5, 28, stn[0])
        c.hline(x0 + 1, x1 - 1, 7, stn[2])
        c.hline(x0 + 1, x1 - 1, 5, stn[5])
        c.hline(x0 + 1, x1 - 1, 8, flg[4])
        # Crisp 1px bright front bevel at y=11 + 1px shadow lip at y=12
        c.hline(x0 + 1, x1 - 1, 11, stn[6])
        c.hline(x0 + 1, x1 - 1, 12, stn[1])
        # Vertical masonry front & channel wall face (y=13..28)
        c.rect(x0 + 1, 13, x1 - 1, 28, stn[3])
        c.hline(x0 + 1, x1 - 1, 17, stn[1])
        c.hline(x0 + 1, x1 - 1, 22, stn[1])
        c.vline(x0 + 4, 13, 17, stn[1])
        c.vline(x0 + 3, 18, 22, stn[1])
        c.vline(x0 + 5, 23, 28, stn[1])
        c.hline(x0 + 1, x0 + 3, 13, stn[4])
        c.hline(x0 + 5, x1 - 1, 18, flg[3])
        c.rect(x0 + 1, 24, x1 - 1, 28, flg[1])
        c.hline(x0 + 1, x1 - 1, 28, stn[0])

    # Recessed vertical stop-log grooves at x=9 and x=22
    c.vline(9, 8, 24, stn[0])
    c.vline(22, 8, 24, stn[0])
    c.vline(8, 12, 25, stn[2])
    c.vline(23, 12, 25, stn[1])

    # Lush moss cushions over stone walls
    c.moss_tuft(3, 6, bright=True)
    c.moss_tuft(6, 9, bright=True)
    c.moss_tuft(4, 17, bright=False)
    c.moss_tuft(7, 23, bright=False)
    c.moss_tuft(25, 6, bright=True)
    c.moss_tuft(28, 10, bright=True)
    c.moss_tuft(26, 17, bright=False)
    c.moss_tuft(24, 23, bright=False)
    c.set(2, 5, fol[3])
    c.set(29, 9, fol[4])

    return c.img


def build_paddy_inlet_pipe() -> Image.Image:
    """3. jp-j01-paddy-inlet-pipe (32x16, Form-Class C)
    Grey PVC agricultural irrigation inlet pipe emerging from a grassy earth bank
    gushing clear foaming water onto dark paddy mud.
    """
    c = Canvas(32, 16)
    sol = P["soil"]
    ear = P["earth"]
    dwd = P["darkwood"]
    lwn = P["lawn"]
    fol = P["foliage"]
    mos = P["moss"]
    kaw = P["kawara"]
    stl = P["steel"]
    gls = P["glass"]
    tel = P["teal"]
    cwh = P["coolwhite"]
    wht = P["white"]
    ink = P["ink"]
    stn = P["stone"]

    # Rich dark wet paddy mud apron on lower-right / foreground (x=10..31, y=9..15)
    c.ellipse_fill(20.8, 12.4, 10.2, 3.2, sol[0])
    c.ellipse_fill(21.0, 12.4, 9.2, 2.6, dwd[3])
    c.ellipse_fill(21.5, 12.5, 7.6, 2.1, sol[1])
    # Glossy wet mud highlights around outer mud ring so dark mud reads on dark backgrounds too
    for mx, my in ((13, 13), (14, 14), (16, 15), (28, 14), (30, 12), (27, 10)):
        c.set(mx, my, ear[1])

    # Grassy paddy embankment (aze) on left (x=1..14, y=1..14)
    c.ellipse_fill(7.8, 9.5, 7.0, 4.5, sol[2])
    c.rect(2, 6, 13, 12, sol[2])
    c.hline(3, 12, 13, sol[1])
    c.hline(4, 11, 14, sol[0])
    for ex, ey in ((4, 8), (5, 8), (8, 9), (9, 9), (6, 10), (11, 10)):
        c.set(ex, ey, ear[2])
    c.set(3, 10, stn[3])
    c.set(4, 10, stn[2])
    c.set(10, 12, stn[2])

    # Lush clustered grass top of the earth bank (x=1..14, y=1..7)
    c.ellipse_fill(7.8, 4.2, 6.6, 3.0, fol[1])
    for gx, gy, gv in ((3, 4, 0), (6, 3, 1), (9, 3, 2), (12, 4, 0), (4, 6, 1), (8, 5, 0), (11, 6, 2)):
        c.grass_cluster(gx, gy, gv)
    c.set(5, 2, lwn[5])
    c.set(8, 2, lwn[4])
    c.set(2, 5, mos[3])

    # Shadow cast by protruding PVC pipe onto bank & mud below
    c.hline(10, 20, 10, sol[0])
    c.hline(12, 19, 11, dwd[1])

    # Grey agricultural PVC inlet pipe (Class C cylindrical pipe: x=9..21, y=5..9)
    c.vline(8, 5, 9, fol[0])
    c.vline(9, 4, 10, sol[1])
    c.hline(9, 20, 5, kaw[2])       # top contour
    c.hline(9, 20, 6, stl[6])       # upper specular highlight
    c.hline(9, 20, 7, kaw[5])       # mid PVC grey
    c.hline(9, 20, 8, kaw[3])       # cylinder shade
    c.hline(9, 20, 9, kaw[1])       # bottom contour
    # Socket coupling ring at x=14..15
    c.vline(14, 4, 10, kaw[2])
    c.set(14, 5, stl[6])
    c.set(14, 6, cwh[4])
    c.set(14, 7, kaw[5])
    c.set(14, 8, kaw[3])
    c.vline(15, 5, 9, kaw[1])
    # Open 3/4 elliptical pipe mouth at right end (x=20..21, y=5..9)
    c.vline(20, 5, 9, stl[5])
    c.vline(21, 5, 9, kaw[1])
    c.vline(20, 6, 8, ink[0])
    c.vline(21, 6, 8, gls[2])

    # Gushing arcing water jet & foaming splash onto dark paddy mud (x=20..29, y=7..14)
    c.hline(20, 23, 7, cwh[5])
    c.hline(20, 24, 8, gls[5])
    c.hline(22, 25, 9, gls[6])
    c.hline(23, 26, 10, wht[6])
    c.hline(22, 27, 11, cwh[5])
    c.set(22, 8, wht[6])
    c.set(24, 9, wht[6])
    # Splash crown & concentric white/cyan ripple rings on mud puddle
    c.hline(21, 28, 12, wht[6])
    c.set(20, 11, gls[6])
    c.set(28, 11, gls[6])
    c.hline(19, 28, 13, gls[5])
    c.set(18, 12, tel[3])
    c.set(29, 12, gls[5])
    c.hline(20, 27, 14, tel[3])
    c.set(24, 13, wht[6])

    return c.img


def build_canal_plank_bridge() -> Image.Image:
    """4. jp-j01-canal-plank-bridge (48x32, Form-Class A)
    Weathered twin-plank cedar agricultural footbridge spanning a concrete farm
    irrigation ditch with grassy bank edges.
    """
    c = Canvas(48, 32)
    con = P["concrete"]
    gls = P["glass"]
    tel = P["teal"]
    cwh = P["coolwhite"]
    ced = P["cedar"]
    wod = P["wood"]
    dwd = P["darkwood"]
    stl = P["steel"]
    fol = P["foliage"]

    # Left & Right organic tufted grassy ditch banks (x=2..13 and x=34..45)
    draw_organic_turf_bank(c, 2, 13, 2, 29, ditch_side="right")
    draw_organic_turf_bank(c, 34, 45, 2, 29, ditch_side="left")

    # Concrete U-shaped farm irrigation ditch (x=14..33, y=1..30)
    for wx0, wx1 in ((14, 17), (30, 33)):
        c.rect(wx0, 1, wx1, 30, con[4])
        c.vline(wx0, 1, 30, con[1])
        c.vline(wx1, 1, 30, con[1])
        c.vline(wx0 + 1, 1, 30, con[5])
        for jy in (9, 20):
            c.hline(wx0, wx1, jy, con[2])
    c.vline(17, 1, 30, con[2])
    c.vline(18, 1, 30, con[1])

    # Flowing canal water inside ditch (x=18..29, y=1..30)
    c.rect(18, 1, 29, 30, gls[2])
    c.rect(20, 1, 28, 30, tel[2])
    c.vline(18, 1, 30, gls[1])
    for rx, ry in ((20, 3), (24, 5), (21, 28), (25, 29)):
        c.hline(rx, rx + 3, ry, gls[5])
    c.set(22, 3, cwh[5])
    c.set(26, 29, cwh[5])

    # Transverse dark timber sleeper sills on both banks under planks (x=6..9 and x=38..41)
    for sx0 in (6, 38):
        c.rect(sx0, 7, sx0 + 3, 26, dwd[2])
        c.vline(sx0, 7, 26, dwd[0])
        c.vline(sx0 + 3, 7, 26, dwd[0])
        c.vline(sx0 + 1, 8, 25, dwd[4])

    # Bridge drop shadow cast onto grass, concrete walls, and canal water (y=25..27)
    c.rect(5, 25, 13, 27, fol[0])
    c.rect(34, 25, 42, 27, fol[0])
    c.rect(14, 25, 17, 27, con[0])
    c.rect(30, 25, 33, 27, con[0])
    c.rect(18, 25, 29, 27, gls[0])

    # FORM-CLASS A Twin-Plank Weathered Cedar Footbridge (x=4..43, y=7..24)
    # --- Plank 1 (North / Back plank): 6px flat 3/4 top surface (y=8..13) ---
    c.hline(4, 43, 7, wod[0])
    c.rect(4, 8, 43, 13, ced[4])
    c.vline(4, 8, 14, wod[0])
    c.vline(43, 8, 14, wod[0])
    c.hline(5, 42, 8, ced[5])
    c.hline(8, 19, 10, ced[3])
    c.hline(25, 38, 11, ced[3])
    c.hline(13, 28, 12, wod[4])
    c.set(16, 10, wod[2])
    c.set(32, 11, wod[2])
    c.hline(5, 42, 13, ced[6])          # 1px crisp front bevel of back plank
    c.hline(4, 43, 14, dwd[0])          # dark gap between twin planks
    for wx in range(19, 29, 2):
        c.set(wx, 14, gls[2])

    # --- Plank 2 (South / Front plank): 6px flat 3/4 top surface (y=15..20) + front face (y=21..24) ---
    c.rect(4, 15, 43, 20, ced[4])
    c.vline(4, 15, 24, wod[0])
    c.vline(43, 15, 24, wod[0])
    c.hline(5, 42, 15, ced[5])
    c.hline(6, 21, 17, ced[3])
    c.hline(27, 41, 18, ced[3])
    c.hline(14, 31, 19, wod[4])
    c.set(22, 17, wod[2])
    c.set(35, 18, wod[2])
    for nx in (7, 39):
        for ny in (9, 12, 16, 19):
            c.set(nx, ny, stl[1])
            c.set(nx + 1, ny, stl[4])
    for ex in (5, 42):
        c.vline(ex, 8, 13, stl[2])
        c.vline(ex, 15, 23, stl[2])

    # Crisp 1px bright front bevel (y=20) + 1px shadow lip (y=21) + vertical plank thickness (y=22..24)
    c.hline(5, 42, 20, ced[6])
    c.hline(5, 42, 21, wod[2])
    c.rect(5, 22, 42, 23, wod[3])
    c.hline(5, 42, 22, ced[2])
    c.hline(4, 43, 24, dwd[0])

    # Subtle moss tufts along damp plank corners & canal curbs
    c.moss_tuft(6, 8, bright=True)
    c.moss_tuft(41, 19, bright=False)
    c.moss_tuft(15, 4, bright=True)
    c.moss_tuft(32, 28, bright=False)

    return c.img


def build_canal_concrete_slab() -> Image.Image:
    """5. jp-j01-canal-concrete-slab (48x32, Form-Class A)
    Precast grey concrete rural lane culvert bridge slab flanked by mossy ditch
    sides and two white-and-red edge reflector posts.
    """
    c = Canvas(48, 32)
    con = P["concrete"]
    pav = P["pavement"]
    stl = P["steel"]
    gls = P["glass"]
    tel = P["teal"]
    cwh = P["coolwhite"]
    wht = P["white"]
    red = P["red"]
    fol = P["foliage"]
    mos = P["moss"]
    ear = P["earth"]
    stn = P["stone"]
    ink = P["ink"]

    # Organic mossy rural grass/earth shoulders on left (x=1..12) and right (x=35..46)
    draw_organic_turf_bank(c, 1, 12, 2, 29, ditch_side="right")
    draw_organic_turf_bank(c, 35, 46, 2, 29, ditch_side="left")

    # Mossy stone/concrete ditch walls upstream (y=1..7) and downstream (y=24..30)
    for wx0, wx1 in ((13, 16), (31, 34)):
        c.rect(wx0, 1, wx1, 30, stn[3])
        c.vline(wx0, 1, 30, stn[0])
        c.vline(wx1, 1, 30, stn[0])
        c.vline(wx0 + 1, 1, 30, stn[4])
    c.moss_tuft(14, 3, bright=True)
    c.moss_tuft(32, 4, bright=True)
    c.moss_tuft(14, 28, bright=False)
    c.moss_tuft(33, 27, bright=True)

    # Ditch water upstream (x=17..30, y=1..6) & downstream emerging from culvert (y=24..30)
    c.rect(17, 1, 30, 6, gls[2])
    c.rect(18, 1, 29, 6, tel[2])
    c.hline(20, 25, 3, gls[5])
    c.set(22, 3, cwh[5])

    c.rect(17, 24, 30, 30, gls[2])
    c.rect(18, 25, 29, 30, tel[2])
    c.rect(17, 24, 30, 26, ink[0])      # deep culvert tunnel mouth shadow
    c.hline(18, 29, 27, gls[1])
    c.hline(19, 24, 29, gls[5])
    c.set(21, 29, cwh[5])
    c.hline(25, 28, 28, gls[4])

    # FORM-CLASS A Precast Grey Concrete Culvert Bridge Slab (x=3..44, y=6..24)
    # 1) North Concrete Wheel-Guard Curb (y=6..8, 3/4 raised lip)
    c.hline(3, 44, 6, con[0])
    c.hline(3, 44, 7, con[5])
    c.hline(3, 44, 8, con[6])
    c.hline(3, 44, 9, con[2])

    # 2) Wide Flat 3/4 Concrete Roadway Slab Top Plane (y=10..18, 9px deep!)
    c.rect(3, 10, 44, 18, con[4])
    c.vline(3, 7, 24, con[0])
    c.vline(44, 7, 24, con[0])
    for sx in (15, 24, 32):
        c.vline(sx, 10, 18, con[2])
        c.vline(sx + 1, 10, 18, con[5])
    for lx in (19, 28):
        c.set(lx, 11, stl[1])
        c.set(lx, 17, stl[1])
    for tx in range(4, 44, 2):
        c.set(tx, 12, ear[2] if tx % 4 == 0 else con[3])
        c.set(tx, 16, ear[2] if tx % 4 == 2 else con[3])

    # 3) South Concrete Wheel-Guard Curb Top (y=18..20) + Front Vertical Culvert Lintel Face (y=21..24)
    c.hline(4, 43, 18, con[5])
    c.hline(4, 43, 19, con[6])          # crisp 1px front bevel
    c.hline(4, 43, 20, con[1])          # 1px eave shadow line
    c.rect(4, 21, 43, 23, con[3])       # 3px thick precast vertical slab face
    c.hline(4, 43, 23, pav[2])
    c.hline(3, 44, 24, con[0])
    for px0, px1 in ((13, 16), (31, 34)):
        c.rect(px0, 21, px1, 26, con[2])
        c.vline(px0, 21, 26, con[0])
        c.vline(px1, 21, 26, con[0])
        c.hline(px0, px1, 27, con[0])
    c.set(18, 22, mos[2])
    c.set(19, 23, mos[1])
    c.set(28, 22, mos[2])
    c.moss_tuft(8, 22, bright=False)
    c.moss_tuft(39, 22, bright=False)

    c.hline(4, 12, 25, fol[0])
    c.hline(35, 43, 25, fol[0])

    # Two Iconic Rural Japanese White-and-Red Edge Reflector Posts (x=9..12 and x=35..38, y=0..9)
    for px in (9, 35):
        c.hline(px + 2, px + 5, 9, con[1])
        c.set(px + 3, 10, con[2])
        c.rect(px, 0, px + 3, 8, stl[1])
        c.rect(px + 1, 1, px + 2, 7, wht[6])
        c.vline(px + 2, 1, 7, wht[4])       # 3/4 cylindrical post shading
        c.hline(px + 1, px + 2, 0, wht[5])  # post top cap
        # Two crisp vermilion-red reflector bands
        c.hline(px + 1, px + 2, 2, red[4])
        c.set(px + 1, 2, red[5])
        c.hline(px + 1, px + 2, 3, red[3])
        c.hline(px + 1, px + 2, 6, red[4])
        c.set(px + 1, 6, red[5])
        c.hline(px, px + 3, 8, stl[3])

    return c.img


def build_water_pump_engine() -> Image.Image:
    """6. jp-j01-water-pump-engine (32x32, Form-Class C)
    Compact red portable gasoline irrigation water pump inside a steel roll-cage
    with coiled bright-blue lay-flat discharge hose.
    """
    c = Canvas(32, 32)
    stl = P["steel"]
    kur = P["kuro"]
    red = P["red"]
    aka = P["aka"]
    blu = P["blue"]
    nav = P["navy"]
    yel = P["yellow"]
    pav = P["pavement"]
    cwh = P["coolwhite"]

    # Ground shadow ONLY under cage rails & hose ring (keeping hose center hollow!)
    c.hline(3, 19, 25, pav[0])
    c.hline(4, 18, 26, pav[0])
    c.ellipse_ring(23.5, 24.5, 6.2, 4.2, pav[0], thickness=0.45)

    # Class-C Open Tubular Steel Roll-Cage: Back frame bars (darker, offset higher y=4..22, x=5..20)
    c.hline(5, 20, 4, kur[1])
    c.hline(6, 19, 5, stl[2])
    c.vline(5, 5, 22, kur[1])
    c.vline(6, 6, 21, stl[2])
    c.vline(20, 5, 21, kur[1])
    c.hline(6, 19, 22, kur[1])
    # NOTE: Leave upper-right (x=15..19, y=6..11) and left margin (x=4..5, y=10..22) OPEN/TRANSPARENT
    # so the open tubular roll-cage structure reads unmistakably!

    # Internal Compact Gasoline Engine + Volute Pump Assembly (x=6..19, y=7..23)
    # 1) Silver aluminum snail-volute centrifugal pump casing on right (x=13..19, y=12..22)
    c.ellipse_fill(16.0, 17.5, 3.4, 4.2, stl[1])
    c.ellipse_fill(16.0, 17.5, 2.7, 3.5, stl[4])
    c.set(15, 15, cwh[4])
    c.set(16, 15, stl[6])
    # Brass priming plug on top of pump volute
    c.set(16, 12, yel[4])
    c.set(17, 12, yel[2])
    # Front suction intake flange port
    c.rect(15, 17, 17, 19, stl[1])
    c.set(16, 18, kur[0])
    c.set(15, 17, stl[5])

    # 2) Finned aluminum cylinder head & dark muffler (x=12..15, y=8..13)
    c.rect(12, 10, 14, 13, stl[3])
    c.hline(12, 14, 11, stl[5])         # cooling fin
    c.rect(13, 7, 15, 9, kur[2])        # compact muffler
    c.hline(13, 15, 7, kur[4])

    # 3) Compact Red Gasoline Fuel Tank on upper-left (x=6..12, y=7..11) with 3/4 top plane
    c.rect(6, 7, 12, 11, red[1])
    c.rect(7, 7, 11, 9, red[4])         # 3/4 top tank plane
    c.hline(7, 11, 9, red[5])           # front shoulder highlight
    c.hline(7, 11, 10, red[3])
    # Black fuel cap on top of tank
    c.rect(8, 6, 9, 7, kur[1])
    c.set(8, 6, stl[4])

    # 4) Compact Red Recoil Pull-Starter Housing on lower-left (x=6..12, y=13..22)
    c.rect(6, 13, 12, 22, kur[1])
    c.ellipse_fill(9.0, 17.8, 3.2, 3.5, red[2])
    c.ellipse_fill(9.0, 17.8, 2.4, 2.7, red[4])
    c.set(8, 16, aka[5])
    c.rect(8, 17, 9, 18, kur[1])        # starter center pulley hub
    c.set(11, 13, kur[0])               # black T-pull cord grip

    # 5) Pump Discharge Elbow & Bright-Blue Lay-Flat Hose Coiled on Ground (x=18..30, y=13..29)
    c.rect(18, 13, 21, 15, stl[4])
    c.hline(18, 20, 13, stl[6])
    c.hline(21, 22, 15, yel[3])         # brass/yellow hose clamp
    # Blue discharge hose arching down into neat 3-ring flat coil with OPEN center!
    c.vline(21, 16, 19, nav[1])
    c.vline(22, 16, 19, blu[4])
    c.vline(23, 16, 19, blu[5])
    # Coiled bright-blue lay-flat hose loops (hollow center at cx=23.5, cy=23.8)
    c.ellipse_ring(23.5, 23.8, 6.4, 4.4, nav[0], thickness=0.44)
    c.ellipse_ring(23.5, 23.6, 5.8, 3.8, blu[3], thickness=0.38)
    c.ellipse_ring(23.5, 23.5, 4.4, 2.7, nav[1], thickness=0.38)
    c.ellipse_ring(23.5, 23.4, 3.9, 2.3, blu[4], thickness=0.34)
    for hx, hy in ((19, 21), (20, 20), (21, 20), (22, 19), (24, 20), (20, 23), (21, 22)):
        c.set(hx, hy, blu[5])
    # Loose flat blue hose end & coupling nozzle at bottom-right (x=25..30, y=27..29)
    c.rect(25, 27, 29, 29, nav[1])
    c.hline(25, 29, 28, blu[4])
    c.rect(29, 27, 30, 29, stl[4])
    c.set(30, 27, stl[6])

    # Class-C Open Tubular Steel Roll-Cage: Front frame bars (offset lower & brighter: x=2..17, y=8..24)
    # 3/4 diagonal corner struts linking back frame (y=5) to front frame (y=8)
    c.line(5, 5, 2, 8, stl[5])
    c.line(20, 5, 17, 8, stl[5])
    # Front top horizontal pipe
    c.hline(2, 17, 8, stl[6])
    c.hline(3, 16, 9, kur[1])
    # Front left & right vertical tubular legs
    c.vline(2, 8, 24, kur[0])
    c.vline(3, 8, 24, stl[5])
    c.vline(16, 9, 23, kur[1])
    c.vline(17, 8, 24, stl[4])
    # Front bottom skid rail & rubber vibration mounts
    c.hline(2, 17, 23, stl[4])
    c.hline(2, 17, 24, kur[0])
    c.rect(3, 24, 5, 25, kur[0])
    c.rect(14, 24, 16, 25, kur[0])

    return c.img


def build_bamboo_flume_kakehi() -> Image.Image:
    """7. jp-j01-bamboo-flume-kakehi (48x32, Form-Class C)
    Rustic split-bamboo mountain-spring water trough (kakehi 筧) supported on
    crossed bamboo poles trickling into a mossy stone basin.
    """
    c = Canvas(48, 32)
    stn = P["stone"]
    flg = P["flagstone"]
    mos = P["moss"]
    fol = P["foliage"]
    strw = P["straw"]
    ced = P["cedar"]
    kur = P["kuro"]
    gls = P["glass"]
    tel = P["teal"]
    cwh = P["coolwhite"]
    wht = P["white"]
    pav = P["pavement"]

    # Ground shadows under left spring standpipe, center crossed A-frame, and right stone basin
    c.ellipse_fill(6.5, 26.5, 4.8, 2.2, pav[0])
    c.hline(14, 24, 28, pav[0])
    c.ellipse_fill(37.5, 27.5, 8.5, 3.2, pav[0])

    # 1) Left Mossy Rock & Vertical Green Bamboo Spring Standpipe (x=2..10, y=3..26)
    c.ellipse_fill(6.0, 23.0, 4.5, 3.5, stn[1])
    c.ellipse_fill(6.0, 22.0, 3.8, 2.8, stn[3])
    c.moss_tuft(4, 22, bright=True)
    c.moss_tuft(8, 24, bright=False)
    c.vline(5, 4, 22, fol[0])
    c.vline(6, 4, 22, mos[4])
    c.vline(7, 4, 22, fol[3])
    c.vline(8, 4, 22, fol[1])
    c.hline(5, 8, 3, mos[5])
    c.hline(6, 7, 4, fol[1])
    for ny in (9, 15, 20):
        c.hline(5, 8, ny, mos[5])
        c.hline(5, 8, ny + 1, fol[1])

    # 2) Right Carved Mossy Stone Water Basin (tsukubai / mizubachi, x=28..45, y=14..29)
    for px, py in ((27, 27), (29, 29), (44, 29), (46, 26)):
        c.set(px, py, flg[2])
    c.ellipse_fill(36.5, 23.0, 8.2, 5.8, stn[1])
    c.ellipse_fill(36.5, 22.0, 7.8, 5.2, stn[2])
    c.ellipse_fill(36.0, 21.0, 7.5, 4.8, flg[3])
    c.ellipse_fill(36.5, 18.2, 8.0, 4.0, stn[4])
    c.ellipse_ring(36.5, 18.2, 8.0, 4.0, stn[0], thickness=0.18)
    c.ellipse_ring(36.5, 18.4, 7.2, 3.3, stn[5], thickness=0.22)
    c.ellipse_fill(36.5, 18.4, 5.8, 2.5, tel[1])
    c.ellipse_fill(36.5, 18.5, 5.0, 2.0, gls[3])
    c.moss_tuft(30, 19, bright=True)
    c.moss_tuft(32, 23, bright=True)
    c.moss_tuft(42, 17, bright=True)
    c.moss_tuft(41, 24, bright=False)
    c.moss_tuft(36, 26, bright=False)
    # Bamboo ladle (hishaku) resting across back-right rim of stone basin
    c.line(38, 15, 45, 12, strw[4])
    c.line(38, 16, 45, 13, strw[1])
    c.rect(37, 14, 39, 16, ced[5])
    c.set(38, 15, ced[2])

    # 3) Crossed Bamboo A-Frame Support (Class C depth-offset legs: x=14..24, y=10..28)
    c.line(18, 10, 23, 25, strw[1])
    c.line(19, 10, 24, 25, mos[2])
    c.line(21, 10, 15, 28, strw[2])
    c.line(20, 10, 14, 28, strw[4])
    c.set(17, 19, mos[1])
    c.set(21, 19, mos[1])

    # 4) Rustic Split-Bamboo Flume Trough (kakehi: x=7..34, gently sloping y=7 -> y=13)
    for x in range(7, 35):
        y = 7 + (x - 7) // 5
        c.set(x, y, fol[1])
        c.set(x, y + 1, gls[5] if x % 3 != 0 else cwh[5])
        c.set(x, y + 2, mos[4] if (x // 6) % 2 == 0 else strw[3])
        c.set(x, y + 3, fol[1])
        if x in (12, 18, 24, 30):
            c.set(x, y + 2, strw[5])
            c.set(x, y + 3, mos[2])

    # Dark palm-hemp rope lashing (shuro-nawa) at standpipe & A-frame crotch
    c.rect(7, 7, 8, 10, kur[0])
    c.set(8, 8, kur[2])
    c.rect(18, 10, 20, 13, kur[0])
    c.set(19, 11, kur[2])

    # 5) Sparkling Vertical Trickle of Spring Water from Flume Tip into Basin
    c.vline(34, 13, 18, wht[6])
    c.vline(35, 14, 18, gls[5])
    c.set(34, 16, gls[6])
    c.set(34, 19, wht[6])
    c.set(33, 18, cwh[5])
    c.set(36, 18, cwh[5])
    c.hline(33, 36, 19, gls[6])
    c.set(32, 18, gls[5])
    c.set(38, 18, gls[5])
    c.hline(34, 38, 17, gls[4])

    return c.img


def build_farm_well_handpump() -> Image.Image:
    """8. jp-j01-farm-well-handpump (32x32, Form-Class C)
    Nostalgic dark-green cast-iron manual lever water pump (teoshi-ponpu)
    mounted on a round mossy stone well apron with wooden bucket.
    """
    c = Canvas(32, 32)
    stn = P["stone"]
    flg = P["flagstone"]
    mos = P["moss"]
    ced = P["cedar"]
    wod = P["wood"]
    dwd = P["darkwood"]
    mid = P["midori"]
    stl = P["steel"]
    gls = P["glass"]
    cwh = P["coolwhite"]
    wht = P["white"]
    pav = P["pavement"]

    # Ground shadow under round stone well apron
    c.ellipse_fill(16.0, 26.5, 13.5, 4.2, pav[0])

    # Round Mossy Stone Well Apron Base (x=2..29, y=16..29)
    c.ellipse_fill(15.5, 23.8, 13.0, 5.2, stn[0])
    c.ellipse_fill(15.5, 23.2, 12.4, 4.7, stn[2])
    c.ellipse_fill(15.5, 20.8, 12.4, 4.6, stn[4])
    c.ellipse_ring(15.5, 20.8, 12.4, 4.6, stn[0], thickness=0.14)
    c.ellipse_ring(15.5, 21.1, 11.6, 4.0, stn[5], thickness=0.18)
    c.line(15, 17, 10, 24, stn[2])
    c.line(16, 17, 21, 24, stn[2])
    c.hline(4, 11, 21, stn[2])
    c.ellipse_fill(21.0, 23.0, 5.2, 2.2, flg[1])
    c.moss_tuft(5, 23, bright=True)
    c.moss_tuft(9, 26, bright=True)
    c.moss_tuft(26, 20, bright=True)
    c.moss_tuft(15, 27, bright=False)

    # Thick weathered cedar well-cover planks (x=8..19, y=17..22)
    c.rect(8, 18, 19, 21, ced[4])
    c.hline(9, 18, 17, ced[3])
    c.hline(8, 19, 19, wod[2])
    c.hline(8, 19, 21, ced[5])
    c.hline(8, 19, 22, dwd[1])

    # Nostalgic Dark-Green Cast-Iron Handpump (teoshi-ponpu, x=4..22, y=2..21)
    # 1) Bolted cast-iron base flange (x=11..16, y=19..20)
    c.rect(11, 19, 16, 20, mid[1])
    c.hline(11, 16, 19, mid[3])
    c.set(11, 20, stl[4])
    c.set(16, 20, stl[4])

    # 2) Lower vertical cylindrical pump standpipe (x=12..15, y=13..19)
    c.vline(12, 13, 19, mid[0])
    c.vline(13, 13, 19, mid[4])
    c.vline(14, 13, 19, mid[2])
    c.vline(15, 13, 19, mid[0])

    # 3) Wider upper cast-iron pump cylinder chamber (x=10..17, y=5..13)
    c.rect(10, 6, 17, 12, mid[2])
    c.vline(10, 6, 12, mid[0])
    c.vline(11, 6, 12, mid[4])
    c.vline(12, 6, 12, mid[5])
    c.vline(16, 6, 12, mid[1])
    c.vline(17, 6, 12, mid[0])
    c.hline(11, 16, 13, mid[0])
    # 3/4 elliptical open pump bowl cap at top (y=4..5) + steel plunger rod
    c.hline(11, 16, 4, mid[4])
    c.hline(10, 17, 5, mid[5])
    c.hline(12, 15, 5, mid[0])
    c.vline(13, 2, 5, stl[5])

    # 4) Curved gooseneck water spout extending right (x=17..22, y=9..13)
    c.rect(17, 9, 21, 11, mid[2])
    c.hline(17, 20, 9, mid[4])
    c.hline(17, 20, 11, mid[0])
    c.rect(20, 10, 22, 13, mid[1])
    c.vline(21, 10, 12, mid[4])
    c.hline(20, 22, 13, mid[0])

    # 5) Clean hand-pixelated sweeping cast-iron pump lever handle (x=4..13, y=2..14)
    c.rect(11, 2, 12, 4, mid[3])
    c.set(11, 2, stl[5])
    lever_pts = [
        (10, 3), (9, 4), (8, 5), (7, 7), (6, 9), (5, 11),
    ]
    for lx, ly in lever_pts:
        c.set(lx, ly, mid[5])
        c.set(lx + 1, ly + 1, mid[1])
    # Weighted round ball counter-grip at tip (x=4..6, y=12..14)
    c.rect(4, 12, 6, 14, mid[1])
    c.set(4, 12, mid[5])
    c.set(5, 12, mid[4])
    c.set(4, 13, mid[3])

    # 6) Rustic Cedar Water Bucket (oke) sitting under the spout (x=18..25, y=17..25)
    c.hline(19, 27, 26, stn[0])
    c.rect(18, 19, 25, 25, ced[3])
    c.vline(18, 19, 25, wod[0])
    c.vline(19, 19, 25, ced[5])
    c.vline(21, 20, 25, wod[3])
    c.vline(23, 20, 25, wod[2])
    c.vline(25, 19, 25, wod[0])
    c.hline(18, 25, 21, dwd[1])
    c.hline(18, 25, 24, dwd[1])
    c.hline(19, 24, 25, dwd[0])
    # 3/4 elliptical brimming water top inside cedar bucket rim (y=17..19)
    c.hline(19, 24, 17, ced[5])
    c.hline(18, 25, 18, ced[6])
    c.hline(19, 24, 19, ced[5])
    c.hline(19, 24, 18, gls[4])
    c.set(21, 18, wht[6])

    # Sparkling stream of water trickling from pump spout into the bucket
    c.vline(21, 14, 18, gls[5])
    c.set(21, 15, wht[6])
    c.set(21, 17, cwh[5])
    c.set(20, 18, cwh[5])
    c.set(22, 18, cwh[5])

    return c.img


def build_rainwater_drum_blue() -> Image.Image:
    """9. jp-j01-rainwater-drum-blue (32x32, Form-Class A)
    Blue 200L rural agricultural rainwater storage drum with wooden dipper
    beside two green plastic garden watering cans.
    """
    c = Canvas(32, 32)
    blu = P["blue"]
    nav = P["navy"]
    gls = P["glass"]
    cwh = P["coolwhite"]
    wht = P["white"]
    con = P["concrete"]
    pav = P["pavement"]
    ced = P["cedar"]
    wod = P["wood"]
    strw = P["straw"]
    grn = P["green"]
    fol = P["foliage"]
    tel = P["teal"]
    stl = P["steel"]

    # Grounded shadows under concrete stand blocks & two watering cans
    c.ellipse_fill(10.5, 28.0, 9.2, 2.5, pav[0])
    c.ellipse_fill(24.5, 27.8, 6.2, 2.8, pav[0])

    # Two small grey concrete blocks supporting the blue rainwater drum (y=26..29)
    for bx in (3, 12):
        c.rect(bx, 26, bx + 4, 28, con[3])
        c.hline(bx, bx + 4, 26, con[5])
        c.hline(bx, bx + 4, 29, con[0])

    # FORM-CLASS A Blue 200L Agricultural Rainwater Drum (x=2..17, y=3..27)
    for x in range(2, 18):
        if x == 2 or x == 17:
            col = nav[0]
        elif x in (3, 4):
            col = blu[3]
        elif x in (5, 6, 7):
            col = blu[4]
        elif x in (8, 9, 10, 11):
            col = blu[3]
        elif x in (12, 13, 14):
            col = blu[2]
        else:
            col = blu[1]
        c.vline(x, 8, 26, col)
    c.vline(6, 10, 25, blu[5])

    # Horizontal moulded rolling ribs on 200L drum (y=14..15 and y=20..21)
    for ry in (14, 20):
        c.hline(3, 16, ry, blu[5])
        c.set(3, ry, blu[4])
        c.hline(13, 16, ry, blu[3])
        c.hline(3, 16, ry + 1, blu[1])
        c.hline(5, 8, ry + 1, blu[2])
    c.hline(3, 16, 26, blu[1])
    c.hline(4, 15, 27, nav[0])

    # Deep 6px Form-Class A 3/4 Elliptical Open Top Rim & Brimming Rainwater (y=3..9)
    c.ellipse_fill(9.5, 6.2, 7.8, 3.3, nav[0])
    c.ellipse_fill(9.5, 6.2, 7.0, 2.7, blu[4])
    c.ellipse_ring(9.5, 6.2, 7.2, 2.8, blu[5], thickness=0.22)
    c.ellipse_fill(9.5, 6.4, 5.8, 2.0, nav[1])
    c.ellipse_fill(9.5, 6.5, 5.0, 1.6, gls[2])
    c.hline(6, 9, 6, gls[5])
    c.hline(7, 8, 6, cwh[5])
    c.hline(11, 13, 7, gls[4])

    # Wooden Dipper (hishaku) resting diagonally across the drum rim (x=6..19, y=2..7)
    c.line(9, 5, 19, 2, strw[4])
    c.line(9, 6, 19, 3, wod[1])
    c.set(19, 2, strw[5])
    c.rect(6, 4, 9, 7, ced[4])
    c.hline(6, 9, 4, ced[6])
    c.hline(7, 8, 5, wod[2])
    c.hline(6, 9, 7, wod[1])

    # Two Green Plastic Garden Watering Cans (jouro) cleanly separated on the right (x=18..30)
    # --- Can 1 (Larger emerald-green watering can behind: x=18..28, y=13..23) ---
    c.line(21, 19, 19, 16, grn[3])
    c.line(21, 20, 19, 17, fol[0])
    # Cleanly outlined oval white/steel sprinkler rose head (x=18..19, y=14..16, off the blue drum!)
    c.rect(18, 14, 19, 16, stl[2])
    c.set(18, 14, wht[6])
    c.set(18, 15, cwh[4])
    # Arched top carry handle (x=22..27, y=13..16)
    c.hline(23, 26, 13, grn[4])
    c.vline(22, 14, 16, grn[3])
    c.vline(27, 14, 16, grn[2])
    # Cylindrical watering can body (x=21..28, y=16..23)
    c.rect(21, 16, 28, 23, grn[3])
    c.vline(21, 16, 23, fol[0])
    c.vline(22, 17, 23, grn[4])
    c.vline(28, 16, 23, fol[0])
    c.hline(22, 27, 16, grn[5])
    c.hline(24, 26, 17, fol[0])

    # --- Can 2 (Smaller mint/sage watering can in foreground-right: x=20..30, y=19..29) ---
    c.line(23, 25, 20, 22, tel[4])
    c.line(23, 26, 20, 23, grn[0])
    c.rect(19, 21, 20, 22, stl[2])
    c.set(19, 21, wht[6])
    c.hline(25, 28, 19, tel[4])
    c.vline(24, 20, 22, tel[3])
    c.vline(29, 20, 23, tel[2])
    c.rect(23, 22, 30, 28, tel[3])
    c.vline(23, 22, 28, grn[0])
    c.vline(24, 23, 28, tel[5])
    c.vline(29, 23, 28, tel[2])
    c.vline(30, 22, 28, grn[0])
    c.hline(24, 29, 22, tel[5])
    c.hline(26, 28, 23, grn[0])
    c.hline(23, 30, 29, grn[0])

    return c.img


def build_irrigation_valve_box() -> Image.Image:
    """10. jp-j01-irrigation-valve-box (32x32, Form-Class A)
    Concrete rural field faucet post with brass tap, coiled emerald garden hose,
    and a pair of muddy green rubber farm boots.
    """
    c = Canvas(32, 32)
    con = P["concrete"]
    pav = P["pavement"]
    stl = P["steel"]
    yel = P["yellow"]
    org = P["orange"]
    red = P["red"]
    tel = P["teal"]
    grn = P["green"]
    fol = P["foliage"]
    mos = P["moss"]
    gls = P["glass"]
    cwh = P["coolwhite"]
    wht = P["white"]
    sol = P["soil"]
    ear = P["earth"]
    ink = P["ink"]

    # Grounded shadows under concrete drain pan, coiled hose & rubber boots
    c.rect(3, 27, 18, 29, pav[0])
    c.ellipse_fill(24.5, 28.8, 6.2, 2.2, pav[0])

    # 1) FORM-CLASS A Concrete Floor Drain Pan (nagashi-pan, x=2..17, y=19..28)
    c.rect(2, 19, 17, 25, con[4])
    c.hline(3, 16, 19, con[1])
    c.vline(2, 20, 27, con[0])
    c.vline(17, 20, 27, con[0])
    c.hline(3, 16, 20, con[5])
    c.rect(4, 21, 15, 24, con[1])
    c.rect(5, 22, 14, 24, con[2])
    c.rect(10, 22, 13, 24, gls[3])
    c.set(11, 23, cwh[5])
    c.rect(12, 23, 13, 24, stl[1])
    c.hline(3, 16, 25, con[6])          # crisp 1px front curb bevel
    c.rect(3, 26, 16, 27, con[3])       # vertical concrete curb face
    c.hline(2, 17, 28, con[0])
    c.moss_tuft(4, 26, bright=False)
    c.set(14, 27, mos[2])

    # 2) FORM-CLASS A Concrete Rural Field Faucet Post (suichuu, x=5..11, y=2..23)
    c.rect(5, 2, 11, 5, con[5])
    c.hline(5, 11, 2, con[1])
    c.vline(5, 2, 23, con[0])
    c.vline(11, 2, 23, con[0])
    c.hline(6, 10, 3, con[6])           # 4px crisp 3/4 square top cap
    c.hline(6, 10, 5, wht[5])           # 1px crisp front bevel
    c.hline(6, 10, 6, con[2])           # 1px eave shadow
    c.rect(6, 7, 10, 23, con[4])
    c.vline(6, 7, 23, con[5])
    c.vline(10, 7, 23, con[3])
    c.hline(6, 10, 23, con[1])
    c.set(7, 18, mos[2])
    c.set(9, 21, mos[1])

    # 3) Gleaming Brass Tap / Spigot mounted on post front-right (x=8..13, y=8..12)
    c.rect(8, 10, 12, 11, yel[3])
    c.hline(8, 12, 10, yel[5])
    c.set(8, 11, org[1])
    c.hline(10, 12, 8, red[4])          # red valve wheel on brass tap
    c.set(11, 9, yel[4])
    c.set(12, 11, yel[4])
    c.set(12, 12, org[2])

    # 4) Coiled Emerald Garden Hose attached to tap & coiled beside post (x=12..22, y=12..23)
    c.vline(12, 13, 17, tel[3])
    c.vline(13, 13, 16, grn[4])
    c.ellipse_ring(17.0, 18.2, 4.4, 4.4, grn[0], thickness=0.45)
    c.ellipse_ring(17.0, 18.0, 3.8, 3.8, grn[3], thickness=0.38)
    c.ellipse_ring(17.0, 18.0, 2.7, 2.7, tel[4], thickness=0.36)
    for hx, hy in ((15, 15), (16, 14), (17, 14), (18, 14), (15, 17), (16, 16)):
        c.set(hx, hy, grn[5])
    # Slim brass hose nozzle tip resting cleanly on right side of hose coil
    c.set(20, 15, yel[4])
    c.set(21, 14, yel[5])
    c.set(21, 15, org[2])

    # 5) Pair of Muddy Dark-Green Rubber Farm Boots (nagagutsu) with 1px separation (x=19..23 & x=25..29)
    for bx, by in ((19, 18), (25, 19)):
        # Boot shaft
        c.rect(bx + 1, by + 1, bx + 4, by + 8, fol[2])
        c.vline(bx + 1, by + 1, by + 8, fol[0])
        c.vline(bx + 2, by + 2, by + 7, fol[4])
        c.vline(bx + 4, by + 1, by + 9, fol[0])
        # 3/4 elliptical open top cuff with red inner cloth lining accent
        c.hline(bx + 1, bx + 4, by, fol[3])
        c.hline(bx + 2, bx + 3, by + 1, ink[0])
        c.set(bx + 2, by, red[3])
        # Rounded rubber toe box pointing forward-left
        c.rect(bx, by + 7, bx + 4, by + 9, fol[2])
        c.set(bx, by + 8, fol[3])
        c.set(bx + 1, by + 7, fol[5])
        c.vline(bx, by + 8, by + 9, fol[0])
        # Dried brown paddy mud splatters & muddy rubber sole
        c.hline(bx, bx + 4, by + 9, sol[3])
        c.set(bx + 2, by + 8, ear[2])
        c.set(bx + 3, by + 7, sol[2])
        c.hline(bx, bx + 4, by + 10, sol[1])

    return c.img


SPRITES = [
    ("jp-j01-sluice-gate-iron", (2, 2), "Class A", build_sluice_gate_iron),
    ("jp-j01-sluice-gate-wood", (2, 2), "Class A", build_sluice_gate_wood),
    ("jp-j01-paddy-inlet-pipe", (2, 1), "Class C", build_paddy_inlet_pipe),
    ("jp-j01-canal-plank-bridge", (3, 2), "Class A", build_canal_plank_bridge),
    ("jp-j01-canal-concrete-slab", (3, 2), "Class A", build_canal_concrete_slab),
    ("jp-j01-water-pump-engine", (2, 2), "Class C", build_water_pump_engine),
    ("jp-j01-bamboo-flume-kakehi", (3, 2), "Class C", build_bamboo_flume_kakehi),
    ("jp-j01-farm-well-handpump", (2, 2), "Class C", build_farm_well_handpump),
    ("jp-j01-rainwater-drum-blue", (2, 2), "Class A", build_rainwater_drum_blue),
    ("jp-j01-irrigation-valve-box", (2, 2), "Class A", build_irrigation_valve_box),
]


def verify_local_strict(name: str, img: Image.Image, grid_wh: tuple[int, int]) -> None:
    gw, gh = grid_wh
    assert img.size == (gw * 16, gh * 16), f"{name}: size {img.size} != {(gw*16, gh*16)}"
    allowed = {
        (r, g, b)
        for cols in P.values()
        for (r, g, b, _) in cols
    }
    px = img.load()
    opaque = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            assert a in (0, 255), f"{name}: non-binary alpha {a} at {(x, y)}"
            if a == 255:
                opaque += 1
                assert (r, g, b) != (0, 0, 0), f"{name}: pure black at {(x, y)}"
                assert (r, g, b) in allowed, f"{name}: off-palette {(r, g, b)} at {(x, y)}"
    assert opaque > 0, f"{name}: empty sprite"


def generate_preview_4x(rendered: list[tuple[str, tuple[int, int], str, Image.Image]]) -> None:
    cols = 2
    rows = (len(rendered) + cols - 1) // cols
    card_w = 340
    card_h = 200
    pad = 16
    header_h = 46
    sheet_w = pad * 2 + cols * card_w + (cols - 1) * pad
    sheet_h = header_h + pad + rows * card_h + (rows - 1) * pad + pad

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 28, 38, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "J01 (j01_inaka_farm) / Batch j01_b03 - 4x Nearest-Neighbor Visual QA Sheet (10/10 fable-city)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (name, (gw, gh), fclass, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx = pad + col * (card_w + pad)
        cy = header_h + row * (card_h + pad)

        draw.rectangle([cx, cy, cx + card_w - 1, cy + card_h - 1], fill=(42, 42, 56, 255), outline=(90, 94, 114, 255))
        label = f"{idx+1:02d}. {name}"
        meta = f"{gw}x{gh} ({img.width}x{img.height}px) | {fclass}"
        draw.text((cx + 10, cy + 8), label, fill=(250, 243, 220, 255), font=font)
        draw.text((cx + 10, cy + 23), meta, fill=(164, 172, 190, 255), font=font)

        up = img.resize((img.width * 4, img.height * 4), Image.Resampling.NEAREST)
        stage_x = cx + 16
        stage_y = cy + 46
        stage_w = 220
        stage_h = 140
        cell = 8
        for sy in range(0, stage_h, cell):
            for sx in range(0, stage_w, cell):
                ck = (58, 58, 74, 255) if ((sx // cell) + (sy // cell)) % 2 == 0 else (50, 50, 64, 255)
                draw.rectangle(
                    [stage_x + sx, stage_y + sy, stage_x + min(sx + cell - 1, stage_w - 1), stage_y + min(sy + cell - 1, stage_h - 1)],
                    fill=ck,
                )
        px = stage_x + (stage_w - up.width) // 2
        py = stage_y + (stage_h - up.height) // 2
        for ry_px in range(0, img.height + 1, 4):
            ty = py + ry_px * 4
            draw.line([px - 6, ty, px - 2, ty], fill=(140, 148, 170, 255))
        sheet.alpha_composite(up, (px, py))

        sw_x = cx + 252
        sw_y = cy + 54
        draw.text((sw_x, sw_y - 12), "1x (grass/dark)", fill=(164, 172, 190, 255), font=font)
        draw.rectangle([sw_x, sw_y, sw_x + 70, sw_y + 56], fill=(75, 140, 60, 255), outline=(90, 94, 114, 255))
        sheet.alpha_composite(img, (sw_x + (70 - img.width) // 2, sw_y + (56 - img.height) // 2))

        sw2_y = sw_y + 66
        draw.rectangle([sw_x, sw2_y, sw_x + 70, sw2_y + 56], fill=(34, 34, 46, 255), outline=(90, 94, 114, 255))
        sheet.alpha_composite(img, (sw_x + (70 - img.width) // 2, sw2_y + (56 - img.height) // 2))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, tuple[int, int], str, Image.Image]] = []
    for name, grid_wh, fclass, fn in SPRITES:
        img = fn()
        verify_local_strict(name, img, grid_wh)
        out_path = PIECES_DIR / f"{name}.png"
        img.save(out_path)
        rendered.append((name, grid_wh, fclass, img))
        print(f"Generated {out_path.relative_to(ROOT)} ({img.width}x{img.height}px, {fclass})")

    generate_preview_4x(rendered)
    print(f"Generated {PREVIEW_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
