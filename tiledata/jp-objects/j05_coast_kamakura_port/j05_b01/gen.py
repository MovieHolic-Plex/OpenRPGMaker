#!/usr/bin/env python3
"""
J05_B01 — Japanese Coastal & Kamakura Port Objects (j05_coast_kamakura_port)
Batch j05_b01: 가마쿠라·에노덴(江ノ電)·해안철도 & 노면 시설 10종

1-Pass Carbon Medium pixel-art generator locked 100% to `fable-city.json`.
- Zero palette violations (pv=0)
- Binary alpha only (av=0, alpha in {0, 255})
- Zero pure black (#000000 = 0px)
- Zero baked-in people
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    """Strict pixel-exact RGBA canvas with zero anti-aliasing and binary alpha."""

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

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        """Inclusive fill rectangle [x0..x1, y0..y1]."""
        xa, xb = max(0, x0), min(self.w - 1, x1)
        ya, yb = max(0, y0), min(self.h - 1, y1)
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.px[x, y] = c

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

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            for x in range(max(0, min(x0, x1)), min(self.w - 1, max(x0, x1)) + 1):
                self.px[x, y] = c

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            for y in range(max(0, min(y0, y1)), min(self.h - 1, max(y0, y1)) + 1):
                self.px[x, y] = c

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        """Bresenham integer line (zero anti-aliasing)."""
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

    def shadow_under(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        """Paint ground shadow only on currently transparent pixels."""
        xa, xb = max(0, x0), min(self.w - 1, x1)
        ya, yb = max(0, y0), min(self.h - 1, y1)
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                if self.px[x, y][3] == 0:
                    self.px[x, y] = c

    def disc(self, cx: int, cy: int, r: int, c: tuple[int, int, int, int]) -> None:
        r2 = r * r + r // 2
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.set(x, y, c)

    def save(self, filename: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / filename
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# Shared Coastal / Railcar Helpers
# ---------------------------------------------------------------------------

def draw_window_glint(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    frame_c: tuple[int, int, int, int] | None = None,
    transom_y: int | None = None,
) -> None:
    """Crisp coastal sea-sky reflective glass pane."""
    if frame_c is not None:
        cv.box(x0, y0, x1, y1, frame_c, R["glass"][2])
        ix0, iy0, ix1, iy1 = x0 + 1, y0 + 1, x1 - 1, y1 - 1
    else:
        cv.rect(x0, y0, x1, y1, R["glass"][2])
        ix0, iy0, ix1, iy1 = x0, y0, x1, y1

    if ix0 > ix1 or iy0 > iy1:
        return
    # Top shadow under window brow, rich ocean tint below
    cv.hline(ix0, ix1, iy0, R["glass"][1])
    if iy1 - iy0 >= 2:
        cv.hline(ix0, ix1, iy1, R["glass"][3])
    # Diagonal sea-breeze sky reflection streaks
    w = ix1 - ix0 + 1
    for dy in range(iy1 - iy0 + 1):
        gx = ix0 + 1 + dy
        if ix0 <= gx <= ix1:
            cv.set(gx, iy1 - dy, R["glass"][5])
        if ix0 <= gx + 1 <= ix1 and w >= 5:
            cv.set(gx + 1, iy1 - dy, R["glass"][6])
        gx2 = ix0 + 4 + dy
        if w >= 8 and ix0 <= gx2 <= ix1:
            cv.set(gx2, iy1 - dy, R["glass"][4])
    if transom_y is not None and iy0 < transom_y < iy1:
        cv.hline(ix0, ix1, transom_y, R["steel"][4])


def draw_rail_bogie(
    cv: Canvas,
    x0: int,
    y_top: int,
    *,
    brass_caps: bool = False,
) -> None:
    """Authentic 2-axle electric railcar bogie truck (16px wide, 5px tall)."""
    k0, k1, k2 = R["kuro"][0], R["kuro"][1], R["kuro"][2]
    st1, st2, st3, st4, st5 = R["steel"][1], R["steel"][2], R["steel"][3], R["steel"][4], R["steel"][5]

    # Two flanged steel rail wheels (4x4 each)
    for wx in (x0 + 1, x0 + 11):
        cv.rect(wx, y_top + 1, wx + 3, y_top + 3, k1)
        cv.hline(wx + 1, wx + 2, y_top, k2)
        cv.hline(wx + 1, wx + 2, y_top + 4, k0)
        cv.set(wx + 1, y_top + 2, st4)
        cv.set(wx + 2, y_top + 2, R["yellow"][3] if brass_caps else st5)
        cv.set(wx + 1, y_top + 3, st2)

    # Bogie side-frame equalizer beam & central bolster coil springs
    cv.rect(x0, y_top + 1, x0 + 15, y_top + 2, st2)
    cv.hline(x0 + 1, x0 + 14, y_top + 1, st3)
    # Axle boxes over wheel centers
    cv.rect(x0 + 2, y_top + 1, x0 + 3, y_top + 2, st4)
    cv.rect(x0 + 12, y_top + 1, x0 + 13, y_top + 2, st4)
    # Central bolster spring pack
    cv.rect(x0 + 6, y_top + 1, x0 + 9, y_top + 3, k2)
    cv.set(x0 + 7, y_top + 1, R["yellow"][3] if brass_caps else st5)
    cv.set(x0 + 8, y_top + 1, st4)
    cv.set(x0 + 7, y_top + 2, st3)
    cv.set(x0 + 8, y_top + 2, st2)


# ---------------------------------------------------------------------------
# 1. jp-j05-enoden-green-s (96x32, 6x2, Class A, bus-side)
# ---------------------------------------------------------------------------

def gen_enoden_green_s() -> Path:
    cv = Canvas(96, 32)
    gr = R["green"]
    cr = R["cream"]
    yl = R["yellow"]
    st = R["steel"]
    ku = R["kuro"]
    cw = R["coolwhite"]

    # Ground contact shadow (shifted bottom-right for top-left sun)
    cv.rect(6, 29, 93, 30, R["asphalt"][0])
    cv.hline(8, 92, 31, ku[0])

    # Underframe equipment (resistor grids, air reservoir tanks) + couplers
    cv.rect(33, 27, 61, 29, ku[1])
    cv.rect(35, 27, 44, 28, st[2])
    for rx in range(36, 44, 2):
        cv.set(rx, 27, st[4])
    cv.rect(47, 27, 54, 28, ku[2])
    cv.hline(48, 53, 27, st[3])
    cv.rect(56, 27, 60, 28, st[2])

    # Left rear coupler & Right front knuckle coupler + pilot cowcatcher
    cv.rect(2, 25, 5, 27, ku[2])
    cv.set(2, 25, st[3])
    cv.rect(90, 25, 94, 27, ku[2])
    cv.hline(91, 93, 25, st[4])
    cv.rect(88, 27, 92, 29, st[1])
    cv.set(90, 28, st[3])

    # Twin 2-axle rail bogies
    draw_rail_bogie(cv, 13, 26)
    draw_rail_bogie(cv, 65, 26)

    # Diamond pantograph on left-top roof (y=0..4, x=18..31)
    cv.hline(22, 27, 0, R["orange"][3])  # copper collector strip
    cv.set(21, 0, st[5])
    cv.set(28, 0, st[5])
    cv.line(23, 1, 19, 2, st[4])
    cv.line(26, 1, 30, 2, st[4])
    cv.line(19, 2, 23, 4, st[3])
    cv.line(30, 2, 26, 4, st[2])
    cv.hline(20, 29, 4, st[1])

    # Front roof headlamp pod (facing right, x=83..88, y=3..4)
    cv.rect(83, 3, 87, 4, gr[1])
    cv.set(84, 3, gr[3])
    cv.set(88, 3, yl[5])
    cv.set(88, 4, R["orange"][4])

    # CLASS A 3/4 Roof Plane (y=4..10, 7px deep curved top plane!)
    cv.hline(8, 87, 4, st[2])
    cv.rect(6, 5, 89, 9, cr[5])
    cv.hline(7, 88, 5, cr[6])          # sunlit upper roof highlight
    cv.hline(6, 89, 8, cr[4])          # warm mid ivory deck
    cv.hline(5, 90, 9, cr[6])          # crisp 3/4 front brow specular line
    cv.hline(5, 91, 10, gr[2])         # Enoden green rain-gutter eave trim
    cv.set(5, 5, st[2])
    cv.set(90, 6, gr[1])
    cv.set(90, 7, cr[4])
    cv.set(91, 8, cr[3])
    cv.set(91, 9, gr[2])

    # Roof AC unit & ventilator pods on 3/4 roof deck
    # Pod 1 (left ventilator)
    cv.rect(12, 5, 17, 7, cw[4])
    cv.hline(12, 17, 5, cw[5])
    cv.hline(12, 17, 7, st[3])
    cv.hline(13, 18, 8, cr[3])
    # Center main Enoden roof AC unit (x=38..56, y=4..8)
    cv.rect(38, 4, 56, 7, cw[4])
    cv.hline(39, 55, 4, cw[5])
    cv.rect(41, 5, 45, 6, st[2])       # twin roof fan grilles
    cv.rect(49, 5, 53, 6, st[2])
    cv.set(42, 5, st[4])
    cv.set(50, 5, st[4])
    cv.hline(38, 56, 7, st[3])         # front lip of AC pod
    cv.hline(39, 57, 8, cr[2])         # cast shadow on roof
    # Pod 3 (right ventilator)
    cv.rect(66, 5, 73, 7, cw[4])
    cv.hline(66, 73, 5, cw[5])
    cv.hline(66, 73, 7, st[3])
    cv.hline(67, 74, 8, cr[3])

    # Upper Cream Window Body Band (y=11..19)
    cv.rect(5, 11, 90, 19, cr[5])
    cv.hline(5, 90, 11, cr[3])         # 1px eave shadow under rain gutter
    cv.hline(5, 90, 18, cr[4])
    cv.hline(5, 90, 19, cr[3])
    cv.vline(4, 11, 25, gr[0])         # left rear vertical edge
    cv.vline(91, 12, 19, cr[3])        # rounded right front cream nose bevel
    cv.vline(92, 13, 24, gr[0])        # right front outer contour

    # Golden Enoden Waist Stripe (y=20..21)
    cv.hline(5, 91, 20, yl[4])
    cv.hline(5, 91, 21, yl[3])

    # Classic Forest-Green Lower Skirt (y=22..26)
    cv.hline(5, 91, 22, gr[3])
    cv.rect(5, 23, 91, 24, gr[2])
    cv.hline(5, 91, 25, gr[1])
    cv.hline(5, 90, 26, gr[0])

    # Rounded Twin Front Nose Details (facing right, x=84..91)
    # Wrap-around front cab glass & crisp center pillar
    draw_window_glint(cv, 84, 12, 90, 17)
    cv.vline(87, 12, 17, cr[5])        # twin-window center divider!
    cv.set(84, 12, cr[3])              # rounded top-left corner of cab glass
    cv.set(90, 12, cr[4])              # rounded top-right nose brow
    # Front destination plaque ("鎌倉" teal/white) & lower nose warm headlamp + red tail lamp
    cv.rect(85, 18, 90, 19, R["blue"][2])
    cv.hline(86, 87, 18, R["white"][6])
    cv.set(89, 18, yl[4])
    cv.rect(90, 22, 91, 23, yl[5])     # glowing lower nose lamp
    cv.set(89, 22, R["orange"][3])
    cv.set(88, 24, R["red"][4])        # marker light

    # Left rear cab corner window & red tail marker
    draw_window_glint(cv, 6, 12, 9, 17, frame_c=cr[2])
    cv.set(5, 23, R["red"][3])
    cv.set(5, 24, R["red"][2])

    # Two Forest-Green Sliding Double Passenger Doors (x=19..27 and x=65..73, y=12..25)
    for dx in (19, 65):
        cv.box(dx, 12, dx + 8, 25, gr[0], gr[2])
        cv.vline(dx + 4, 12, 25, gr[0])   # center rubber door seam
        cv.vline(dx + 1, 13, 24, gr[3])
        cv.vline(dx + 5, 13, 24, gr[3])
        # Tall narrow door windows
        draw_window_glint(cv, dx + 1, 13, dx + 3, 18)
        draw_window_glint(cv, dx + 5, 13, dx + 7, 18)
        # Golden stripe continues across door leaves
        cv.hline(dx + 1, dx + 3, 20, yl[4])
        cv.hline(dx + 5, dx + 7, 20, yl[4])
        cv.hline(dx + 1, dx + 3, 21, yl[3])
        cv.hline(dx + 5, dx + 7, 21, yl[3])
        # Silver stainless door sill
        cv.hline(dx + 1, dx + 7, 25, st[4])

    # Panoramic Coastal Passenger Windows + Driver Side Window
    win_spans = [(11, 17), (30, 39), (41, 51), (53, 62), (76, 82)]
    for wx0, wx1 in win_spans:
        draw_window_glint(cv, wx0, 12, wx1, 17, frame_c=cr[2], transom_y=14)

    # Enoden side number plate & destination rollsign badge at center waist
    cv.rect(44, 22, 49, 24, gr[1])
    cv.hline(45, 48, 23, yl[4])
    cv.rect(31, 19, 36, 20, R["teal"][2])
    cv.hline(32, 35, 19, R["white"][6])

    return cv.save("jp-j05-enoden-green-s.png")


# ---------------------------------------------------------------------------
# 2. jp-j05-enoden-retro-s (96x32, 6x2, Class A, bus-side)
# ---------------------------------------------------------------------------

def gen_enoden_retro_s() -> Path:
    """Enoden Type-10 retro dark-chocolate & cream streetcar facing LEFT."""
    cv = Canvas(96, 32)
    wd = R["wood"]
    dw = R["darkwood"]
    ch = R["cha"]
    cr = R["cream"]
    yl = R["yellow"]
    st = R["steel"]
    ku = R["kuro"]

    # Ground contact shadow
    cv.rect(4, 29, 92, 30, R["asphalt"][0])
    cv.hline(6, 91, 31, ku[0])

    # Underframe vintage wooden/iron truss bar & equipment boxes
    cv.rect(34, 27, 60, 29, dw[1])
    cv.hline(35, 59, 27, yl[2])        # brass/bronze truss rod
    cv.rect(41, 27, 52, 28, ku[2])
    cv.hline(42, 51, 27, st[3])

    # Front LEFT wrought-iron cowcatcher & brass coupler + Rear RIGHT coupler
    cv.rect(2, 25, 6, 28, ku[2])
    cv.set(2, 26, yl[3])               # brass coupler knuckle
    cv.line(4, 28, 7, 26, st[3])       # angled tram fender grille
    cv.rect(90, 25, 93, 27, ku[2])
    cv.set(93, 25, st[3])

    # Twin 2-axle vintage bogies with brass axle caps
    draw_rail_bogie(cv, 14, 26, brass_caps=True)
    draw_rail_bogie(cv, 65, 26, brass_caps=True)

    # Diamond pantograph on right-rear roof (x=64..77, y=0..4)
    cv.hline(68, 73, 0, R["orange"][3])
    cv.set(67, 0, st[5])
    cv.set(74, 0, st[5])
    cv.line(69, 1, 65, 2, st[4])
    cv.line(72, 1, 76, 2, st[4])
    cv.line(65, 2, 69, 4, st[3])
    cv.line(76, 2, 72, 4, st[2])
    cv.hline(66, 75, 4, dw[2])

    # Polished Brass Roof Headlamp on LEFT front brow (x=8..13, y=2..4)
    cv.rect(9, 2, 13, 4, yl[2])
    cv.hline(10, 12, 2, yl[4])
    cv.set(8, 3, yl[5])                # warm glowing lens facing left!
    cv.set(8, 4, R["orange"][4])

    # CLASS A Clerestory Monitor Roof + Curved Vintage Roof (y=3..10, 7-8px deep!)
    # Main curved roof deck (y=5..10)
    cv.hline(8, 88, 5, dw[2])
    cv.rect(6, 6, 89, 9, ch[4])
    cv.hline(7, 88, 6, ch[5])          # sunlit cocoa-canvas top plane
    cv.hline(6, 89, 8, ch[3])
    cv.hline(5, 90, 9, ch[5])          # 3/4 roof front bevel highlight
    cv.hline(5, 90, 10, dw[2])         # dark mahogany eave molding
    # Raised Clerestory Monitor Deck (x=19..76, y=3..6)
    cv.hline(20, 75, 3, dw[2])
    cv.rect(19, 4, 76, 5, ch[5])
    cv.hline(20, 75, 4, ch[6])         # sunlit upper monitor top
    cv.hline(19, 76, 6, dw[2])         # clerestory wall with glowing amber vent lights
    for vx in range(22, 74, 5):
        cv.set(vx, 6, yl[4])
        cv.set(vx + 1, 6, R["orange"][3])
    cv.hline(20, 77, 7, ch[2])         # monitor cast shadow onto lower roof deck

    # Cream Upper Body Band (y=11..19)
    cv.rect(5, 11, 90, 19, cr[5])
    cv.hline(5, 90, 11, cr[2])         # eave shadow under roof overhang
    cv.hline(5, 90, 19, cr[4])
    cv.vline(4, 12, 25, dw[0])         # rounded left front nose edge
    cv.vline(91, 11, 25, dw[0])        # right rear vertical edge

    # Polished Brass Waist Molding (y=20)
    cv.hline(5, 90, 20, yl[4])

    # Dark-Chocolate Lower Body Skirt with Fine Brass Filigree Pinstripe (y=21..26)
    cv.hline(5, 90, 21, wd[3])
    cv.rect(5, 22, 90, 24, dw[3])
    cv.hline(6, 89, 24, yl[3])         # continuous fine brass filigree stripe!
    cv.hline(5, 90, 25, dw[2])
    cv.hline(5, 90, 26, dw[1])

    # Left Front Nose Details (facing LEFT, x=4..12)
    draw_window_glint(cv, 5, 12, 11, 17)
    cv.vline(8, 12, 17, ch[4])         # bronze front window mullion
    cv.set(5, 12, cr[5])               # arched corner curve
    # Brass front destination plaque & tail lights
    cv.rect(5, 18, 10, 19, dw[2])
    cv.hline(6, 9, 18, yl[5])
    cv.set(5, 22, yl[5])               # brass front marker lamp
    cv.set(6, 22, R["orange"][4])

    # Right Rear Cab Window & Red Tail Lamp
    draw_window_glint(cv, 86, 12, 89, 17, frame_c=ch[3])
    cv.set(90, 22, R["red"][4])
    cv.set(90, 23, R["red"][2])

    # Two Ornate Mahogany & Brass Folding Passenger Doors (x=19..27 and x=68..76)
    for dx in (19, 68):
        cv.box(dx, 12, dx + 8, 25, dw[1], wd[2])
        cv.vline(dx + 4, 12, 25, dw[0])
        # Arched bronze door windows
        draw_window_glint(cv, dx + 1, 13, dx + 3, 18)
        draw_window_glint(cv, dx + 5, 13, dx + 7, 18)
        cv.set(dx + 2, 12, yl[3])      # brass arch keystone
        cv.set(dx + 6, 12, yl[3])
        # Brass waist molding & lower kickplates
        cv.hline(dx + 1, dx + 3, 20, yl[4])
        cv.hline(dx + 5, dx + 7, 20, yl[4])
        cv.set(dx + 3, 21, yl[5])      # polished brass grab handles
        cv.set(dx + 5, 21, yl[5])
        cv.hline(dx + 1, dx + 7, 25, yl[3])

    # Five Romantic Arched Bronze-Framed Windows + Cab Side Window
    arched_spans = [(13, 17), (30, 36), (38, 44), (46, 52), (54, 60), (62, 66), (79, 84)]
    for wx0, wx1 in arched_spans:
        draw_window_glint(cv, wx0, 12, wx1, 17, frame_c=ch[3])
        # Round off top-left & top-right corners into a classic Victorian arch!
        cv.set(wx0, 12, cr[4])
        cv.set(wx1, 12, cr[4])
        cv.hline(wx0 + 1, wx1 - 1, 12, yl[3])  # gleaming brass arch brow

    # Central Enoden Type-10 Ornamental Golden Medallion Crest (x=45..50, y=21..23)
    cv.rect(45, 21, 50, 23, dw[1])
    cv.hline(46, 49, 22, yl[5])
    cv.set(45, 22, yl[3])
    cv.set(50, 22, yl[3])

    return cv.save("jp-j05-enoden-retro-s.png")


# ---------------------------------------------------------------------------
# 3. jp-j05-enoden-front-n (32x64, 2x4, Class A, bus-nose)
# ---------------------------------------------------------------------------

def gen_enoden_front_n() -> Path:
    """Charming front 3/4 view of classic green-and-cream Enoden train facing down."""
    cv = Canvas(32, 64)
    gr = R["green"]
    cr = R["cream"]
    yl = R["yellow"]
    st = R["steel"]
    ku = R["kuro"]
    cw = R["coolwhite"]

    # Right & bottom cast ground shadow (strictly vertical train walls, zero trapezoid!)
    cv.rect(28, 10, 29, 61, R["asphalt"][0])
    cv.rect(29, 14, 30, 62, ku[0])
    cv.rect(4, 61, 29, 63, ku[0])
    cv.hline(5, 28, 61, R["asphalt"][0])

    # Rear curved roof edge (y=2..4)
    cv.hline(6, 25, 2, st[2])
    cv.hline(4, 27, 3, gr[1])
    cv.hline(5, 26, 3, cr[4])

    # CLASS A 3/4 Receding Roof Plane (y=4..36, x=3..28 — 26px wide!)
    cv.rect(3, 4, 28, 36, cr[5])
    # Strictly vertical side gutters (green outer trim + shaded cream gutter)
    cv.vline(3, 4, 58, gr[0])
    cv.vline(28, 4, 58, gr[0])
    cv.vline(4, 4, 36, gr[2])
    cv.vline(27, 4, 36, gr[1])
    cv.vline(5, 4, 35, cr[4])
    cv.vline(26, 4, 35, cr[3])
    # Sunlit curved roof crown with smooth symmetrical rounded shoulders & transverse seams
    cv.vline(6, 4, 34, cr[5])
    cv.vline(25, 4, 34, cr[4])
    cv.rect(8, 4, 23, 34, cr[6])
    for sy in (15, 29):
        cv.hline(5, 26, sy, cr[3])

    # Folded/Raised 3/4 Diamond Pantograph on upper roof (y=5..14, x=8..23)
    cv.rect(10, 6, 21, 13, cr[3])      # subtle cast shadow on roof
    cv.rect(9, 12, 22, 13, st[2])      # base mounting frame
    cv.set(9, 12, st[4])
    cv.set(22, 12, st[4])
    # Crossed pantograph arms
    cv.line(10, 11, 13, 7, st[4])
    cv.line(21, 11, 18, 7, st[3])
    cv.line(10, 8, 14, 11, st[5])
    cv.line(21, 8, 17, 11, st[3])
    # Twin copper collector shoes across top
    cv.hline(8, 23, 5, st[5])
    cv.hline(10, 21, 5, R["orange"][3])
    cv.hline(9, 22, 7, st[4])
    cv.hline(11, 20, 7, R["orange"][4])

    # Raised Silver Roof AC Unit (y=18..27, x=8..23)
    cv.rect(9, 20, 24, 28, cr[3])      # roof shadow bottom-right
    cv.rect(8, 18, 23, 25, cw[4])      # 3/4 AC top face
    cv.hline(8, 23, 18, cw[5])
    cv.vline(8, 18, 25, cw[5])
    # Twin dark circular/square fan grilles on AC top
    cv.rect(10, 20, 14, 23, st[1])
    cv.rect(17, 20, 21, 23, st[1])
    cv.set(11, 21, st[3])
    cv.set(13, 22, st[2])
    cv.set(18, 21, st[3])
    cv.set(20, 22, st[2])
    # AC front vertical lip (y=26..27)
    cv.rect(8, 26, 23, 27, st[3])
    cv.hline(8, 23, 27, st[2])

    # Front Roof Brow, Central Top Lamp & Illuminated Destination Board (y=35..40)
    cv.hline(5, 26, 35, cr[6])         # bright rounded front roof brow
    cv.rect(4, 36, 27, 40, gr[2])      # green upper brow fascia
    cv.hline(5, 26, 36, gr[3])
    # Small top-center vintage marker/headlamp pod (x=14..17, y=33..35)
    cv.rect(14, 33, 17, 35, gr[1])
    cv.hline(15, 16, 34, yl[5])
    # Illuminated Enoden Destination Rollsign ("鎌倉" x=9..22, y=37..40)
    cv.box(9, 37, 22, 40, ku[1], R["blue"][2])
    cv.rect(10, 38, 13, 39, R["teal"][4])   # route badge "江ノ電"
    cv.set(11, 38, R["white"][6])
    # Pixel glyphs for destination on dark navy/blue LED/rollsign
    for gx in (15, 17, 19, 20):
        cv.set(gx, 38, R["white"][6])
    for gx in (15, 16, 18, 20):
        cv.set(gx, 39, yl[5])
    # Corner amber marker lights
    cv.set(6, 38, R["orange"][4])
    cv.set(25, 38, R["orange"][4])

    # Cream Windshield Surround & Iconic Twin Rounded Front Windows (y=41..50)
    cv.rect(4, 41, 27, 51, cr[5])
    cv.vline(4, 41, 51, cr[4])
    cv.vline(27, 41, 51, cr[3])
    # Left & Right rounded front glass panes separated by cream center pillar (x=15..16)
    draw_window_glint(cv, 6, 42, 14, 49, frame_c=gr[1])
    draw_window_glint(cv, 17, 42, 25, 49, frame_c=gr[1])
    # Rounded upper corners + driver console & wipers inside bottom
    for cx, cy in ((6, 42), (14, 42), (17, 42), (25, 42)):
        cv.set(cx, cy, cr[4])
    cv.hline(7, 13, 48, gr[0])         # driver dashboard silhouette
    cv.set(9, 48, yl[3])               # brass master controller handle glint
    cv.line(8, 49, 11, 47, ku[1])      # left wiper
    cv.line(19, 49, 22, 47, ku[1])     # right wiper

    # Side rear-view mirrors jutting out at x=1..2 and x=29..30 (y=44..47)
    cv.rect(1, 44, 2, 47, gr[1])
    cv.set(1, 44, gr[3])
    cv.set(2, 45, st[4])
    cv.rect(29, 44, 30, 47, gr[0])
    cv.set(29, 44, gr[2])
    cv.set(29, 45, st[3])

    # Golden Enoden Waist Stripe (y=52..53)
    cv.hline(4, 27, 52, yl[4])
    cv.hline(4, 27, 53, yl[3])

    # Forest-Green Lower Front Nose, Twin Warm Headlamps & Winged Emblem (y=54..58)
    cv.hline(4, 27, 54, gr[3])
    cv.rect(4, 55, 27, 57, gr[2])
    cv.hline(4, 27, 58, gr[1])

    # Twin warm round headlamps (left x=6..9, right x=22..25, y=54..57)
    for lx in (6, 22):
        cv.rect(lx, 54, lx + 3, 57, st[4])
        cv.rect(lx + 1, 55, lx + 2, 56, cr[6])
        cv.set(lx + 1, 54, yl[5])
        cv.set(lx + 2, 56, yl[4])
        cv.set(lx, 57, R["orange"][3])
    # Red tail lamps tucked beside headlamps
    cv.set(5, 57, R["red"][4])
    cv.set(26, 57, R["red"][4])

    # Central Golden Enoden Emblem & Car Number ("305")
    cv.rect(13, 54, 18, 56, gr[1])
    cv.hline(13, 18, 55, yl[4])
    cv.hline(14, 17, 54, yl[5])
    cv.hline(14, 17, 56, R["white"][5])

    # Heavy Steel Skirt Bumper, Protruding Mechanical Knuckle Coupler & Rail Wheels (y=59..62)
    cv.rect(3, 59, 28, 60, st[2])
    cv.hline(4, 27, 59, st[4])
    # Central 3D knuckle coupler & jumper hoses
    cv.rect(13, 58, 18, 61, ku[2])
    cv.rect(14, 59, 17, 60, st[4])
    cv.set(14, 58, st[5])
    cv.set(11, 60, ku[1])
    cv.set(20, 60, ku[1])
    # Flanged steel rail wheels below pilot
    cv.rect(7, 60, 9, 62, ku[1])
    cv.set(8, 61, st[3])
    cv.rect(22, 60, 24, 62, ku[1])
    cv.set(23, 61, st[3])

    return cv.save("jp-j05-enoden-front-n.png")


# ---------------------------------------------------------------------------
# 4. jp-j05-enoden-station-sh (64x48, 4x3, Class A)
# ---------------------------------------------------------------------------

def gen_enoden_station_sh() -> Path:
    """Kamakura seaside unmanned wooden railway platform shelter + IC card tap post."""
    cv = Canvas(64, 48)
    tl = R["teal"]
    cd = R["cedar"]
    wd = R["wood"]
    co = R["concrete"]
    st = R["steel"]
    yl = R["yellow"]
    wh = R["white"]
    ku = R["kuro"]

    # Ground contact shadow
    cv.rect(4, 45, 62, 46, R["asphalt"][0])
    cv.hline(5, 61, 47, ku[0])
    cv.rect(49, 39, 62, 45, R["asphalt"][0])

    # Concrete Railway Platform Base Slab + Yellow Tactile Safety Line (x=2..61, y=38..45)
    cv.rect(2, 38, 61, 42, co[4])
    cv.hline(2, 61, 38, co[5])
    # Concrete slab joints & salt-mist weathering
    for jx in (16, 32, 48):
        cv.vline(jx, 38, 42, co[3])
    # Yellow tactile braille safety blocks along front platform edge (y=42..43)
    cv.hline(3, 60, 42, yl[4])
    for bx in range(4, 60, 3):
        cv.set(bx, 42, yl[5])
        cv.set(bx + 1, 43, yl[3])
    cv.hline(2, 61, 43, co[5])         # 1px platform curb edge
    cv.hline(2, 61, 44, co[2])         # vertical platform front curb face
    cv.hline(2, 61, 45, co[1])

    # --- Open-Front Seaside Wooden Shelter (x=2..48, y=2..41) ---
    # Interior shaded floor under roof overhang
    cv.rect(5, 37, 46, 40, co[2])
    cv.hline(5, 46, 40, co[3])

    # Back Wall: Cedar Clapboard Lower Wainscot (y=29..37) & Sea-Breeze Upper Bays (y=16..28)
    cv.rect(5, 29, 46, 37, cd[3])
    for wy in (30, 32, 34, 36):
        cv.hline(5, 46, wy, cd[2])
        cv.hline(5, 46, wy + 1, cd[4])
    cv.hline(5, 46, 29, tl[3])         # turquoise chair-rail molding

    # Upper back wall panels (x=5..46, y=16..28)
    cv.rect(5, 16, 46, 28, cd[5])
    cv.hline(5, 46, 16, wd[1])         # deep eave shadow

    # Left Bay (x=7..24): Iconic Kamakura Station Name Board ("鎌倉高校前") + Timetable
    cv.box(8, 18, 23, 24, tl[1], wh[6])
    cv.hline(9, 22, 23, R["green"][2])  # classic Enoden green station bar at bottom of sign
    cv.set(10, 23, yl[4])               # station number badge (EN08)
    # Station kanji pixel glyphs across center
    for kx in (10, 12, 14, 15, 17, 19, 21):
        cv.set(kx, 20, R["navy"][1])
    for kx in (10, 11, 14, 17, 18, 21):
        cv.set(kx, 21, R["navy"][2])
    # Mini timetable & coastal map poster below sign (x=9..22, y=25..28)
    cv.rect(9, 25, 15, 28, wh[5])
    cv.hline(9, 15, 25, R["orange"][3])
    cv.set(10, 27, R["blue"][3])
    cv.set(12, 27, R["green"][3])
    cv.rect(17, 25, 22, 28, R["blue"][5])
    cv.hline(18, 21, 27, yl[4])

    # Right Bay (x=27..44): Airy Glazed Ocean-View Windscreen Windows!
    draw_window_glint(cv, 27, 18, 35, 27, frame_c=tl[2])
    draw_window_glint(cv, 36, 18, 44, 27, frame_c=tl[2])

    # Turquoise-Painted Timber Support Posts (left, center mullion, right + front eaves posts)
    for px in (4, 25, 46):
        cv.rect(px, 15, px + 1, 39, tl[2])
        cv.vline(px, 16, 38, tl[4])
        cv.rect(px, 38, px + 1, 39, co[1])  # stone post shoe

    # Nostalgic Warm Wooden Platform Waiting Bench (x=10..41, y=29..40)
    # Bench shadow on back wall & floor
    cv.rect(11, 38, 42, 40, co[1])
    # Slatted cedar backrest (y=29..32)
    cv.rect(11, 29, 40, 30, cd[4])
    cv.hline(11, 40, 29, cd[5])
    cv.rect(11, 31, 40, 32, cd[3])
    cv.vline(12, 29, 34, wd[2])
    cv.vline(25, 29, 34, wd[2])
    cv.vline(39, 29, 34, wd[2])
    # 4px deep 3/4 bench seat plank (y=33..36) + 1px front lip (y=37)
    cv.rect(10, 33, 41, 36, cd[5])
    cv.hline(10, 41, 33, cd[6])
    cv.hline(10, 41, 35, cd[4])
    cv.hline(10, 41, 37, wd[2])
    # Wrought-iron armrests & 3 sturdy legs
    cv.rect(10, 31, 11, 36, st[2])
    cv.set(10, 31, st[4])
    cv.rect(40, 31, 41, 36, st[2])
    cv.set(40, 31, st[4])
    for lx in (12, 25, 38):
        cv.rect(lx, 38, lx + 1, 40, st[1])
        cv.vline(lx, 38, 40, st[3])

    # CLASS A 3/4 Pitched Coastal Corrugated Roof with Turquoise Fascia (x=2..49, y=2..15 — 14px deep!)
    # Ridge cap (y=2..3)
    cv.hline(4, 47, 2, st[2])
    cv.hline(3, 48, 3, tl[5])
    # Sloped corrugated sea-slate / turquoise-patinated metal roof plane (y=4..12)
    for ry in range(4, 13):
        base_c = R["kawara"][6] if ry <= 6 else (R["kawara"][5] if ry <= 9 else R["kawara"][4])
        rib_hi = wh[5] if ry <= 6 else R["kawara"][6]
        rib_sh = tl[2] if ry >= 10 else R["kawara"][3]
        cv.hline(2, 49, ry, base_c)
        for rx in range(3, 49, 4):
            cv.set(rx, ry, rib_hi)
            cv.set(rx + 2, ry, rib_sh)
    # Left & right turquoise wooden bargeboards
    cv.vline(2, 4, 14, tl[3])
    cv.vline(49, 4, 14, tl[1])
    # Crisp turquoise front fascia trim + white decorative scallop/bead line (y=13..14) + eave shadow (y=15)
    cv.hline(2, 49, 13, tl[4])
    cv.hline(2, 49, 14, tl[2])
    for sx in range(4, 48, 4):
        cv.set(sx, 13, tl[5])
    # Small station clock / round hanging lamp under center eave (x=24..27, y=14..17)
    cv.rect(24, 14, 27, 17, ku[2])
    cv.rect(25, 15, 26, 16, wh[6])
    cv.set(25, 15, yl[5])
    cv.hline(3, 48, 15, ku[1])

    # --- Standalone Unmanned Station IC Card Tap Kiosk Post (x=52..59, y=22..41) ---
    # 3/4 slanted top IC reader head (y=22..27)
    cv.rect(52, 22, 59, 26, st[5])
    cv.hline(52, 59, 22, wh[5])
    # Glowing cyan/blue Suica/PASMO touch target pad on 3/4 top face
    cv.rect(53, 23, 58, 25, R["blue"][3])
    cv.rect(54, 24, 57, 25, tl[5])
    cv.set(53, 23, R["foliage"][5])    # green ready LED
    cv.hline(52, 59, 27, R["blue"][2]) # front bevel edge
    # Slim blue-and-steel pillar body (y=28..40)
    cv.rect(53, 28, 58, 40, R["blue"][3])
    cv.vline(53, 28, 40, R["blue"][4])
    cv.vline(58, 28, 40, R["blue"][1])
    # Yellow "IC" touch instruction band
    cv.hline(53, 58, 30, yl[4])
    cv.rect(54, 32, 57, 34, wh[6])
    cv.set(55, 33, R["blue"][2])
    # Bolted stainless base flange on concrete platform
    cv.rect(52, 39, 59, 41, st[3])
    cv.hline(52, 59, 39, st[5])

    return cv.save("jp-j05-enoden-station-sh.png")


# ---------------------------------------------------------------------------
# 5. jp-j05-coast-sign-kamakura (32x48, 2x3, Class C)
# ---------------------------------------------------------------------------

def gen_coast_sign_kamakura() -> Path:
    """Route 134 blue directional highway sign pole + yellow coastal surfer/wave caution sign."""
    cv = Canvas(32, 48)
    bl = R["blue"]
    wh = R["white"]
    st = R["steel"]
    yl = R["yellow"]
    co = R["concrete"]
    ku = R["kuro"]

    # Ground contact shadow (bottom-right projection)
    cv.rect(6, 44, 30, 46, R["asphalt"][0])
    cv.hline(8, 29, 46, ku[0])

    # Weathered Coastal Concrete Curb Plinth & Grass Tuft (x=4..27, y=40..45)
    cv.rect(5, 40, 16, 42, co[5])      # rear/left pole base 3/4 top
    cv.hline(5, 16, 40, co[6])
    cv.rect(5, 43, 16, 44, co[2])      # front face
    # Foreground right caution post base (offset 2px lower for Class C 3/4 depth!)
    cv.rect(18, 42, 27, 43, co[5])
    cv.rect(18, 44, 27, 45, co[2])
    # Hardy sea-grass tuft at curb joint
    cv.set(16, 42, R["moss"][3])
    cv.set(17, 41, R["moss"][4])
    cv.set(17, 43, R["moss"][2])

    # Tall Galvanized Steel Sign Pole (left-center x=10..12, y=3..41 — 3px cylindrical shading)
    cv.vline(10, 3, 41, st[5])
    cv.vline(11, 3, 41, st[3])
    cv.vline(12, 3, 41, st[1])
    cv.hline(10, 12, 3, wh[5])         # top dome cap
    # Salt-rust bolt collars
    cv.set(11, 22, R["orange"][2])
    cv.set(12, 38, R["brick"][4])

    # --- Large Route 134 Blue Directional Signboard (x=2..24, y=5..20) ---
    # 1px 3/4 top & right aluminum thickness edge + drop shadow on pole
    cv.hline(3, 25, 5, st[5])
    cv.vline(25, 6, 20, st[2])
    cv.rect(10, 21, 13, 22, ku[1])
    # Main blue highway board with crisp white border
    cv.box(2, 6, 24, 20, wh[6], bl[2])
    cv.rect(3, 7, 23, 19, bl[3])
    cv.hline(3, 23, 7, bl[2])

    # Left vertical straight-ahead arrow + "鎌倉" Kamakura glyph block
    cv.vline(5, 9, 18, wh[6])
    cv.set(4, 10, wh[6])
    cv.set(6, 10, wh[6])
    # Right turn branch arrow toward Enoshima
    cv.hline(6, 19, 15, wh[6])
    cv.set(18, 14, wh[6])
    cv.set(18, 16, wh[6])
    # Crisp pixel text blocks ("鎌倉" top, "江ノ島" right)
    for tx in (8, 10, 11, 13, 15):
        cv.set(tx, 9, wh[6])
    for tx in (8, 9, 11, 14, 15):
        cv.set(tx, 10, wh[5])
    for tx in (18, 20, 22):
        cv.set(tx, 10, wh[6])
        cv.set(tx, 11, wh[5])

    # Iconic National Route 134 Shield Emblem (x=9..14, y=12..17)
    cv.rect(9, 12, 14, 17, wh[6])
    cv.hline(10, 13, 12, R["red"][3])  # red crown of Japanese kokudo shield
    cv.rect(10, 13, 13, 16, bl[2])
    cv.set(10, 14, wh[6])              # "134" crisp micro-digits
    cv.set(11, 15, wh[6])
    cv.set(13, 14, wh[6])
    cv.set(13, 15, wh[6])

    # --- Secondary Foreground Steel Post (x=21..23, y=21..43) ---
    cv.vline(21, 21, 43, st[5])
    cv.vline(22, 21, 43, st[3])
    cv.vline(23, 21, 43, st[1])

    # --- Yellow Diamond Shonan Wave / Surfer Caution Sign (center=(22, 28), radius=6) ---
    cx, cy = 22, 28
    for dy in range(-6, 7):
        span = 6 - abs(dy)
        for dx in range(-span, span + 1):
            px, py = cx + dx, cy + dy
            dist = abs(dx) + abs(dy)
            if dist == 6:
                cv.set(px, py, ku[1])
            elif dist == 5:
                cv.set(px, py, yl[5] if (dx + dy) < 0 else yl[3])
            else:
                cv.set(px, py, yl[4])
    # 1px 3/4 right edge thickness on diamond
    for dy in range(0, 6):
        cv.set(cx + (6 - dy) + 1, cy + dy, st[1])

    # Rolling Shonan wave & surfboard silhouette inside yellow diamond
    cv.hline(19, 25, 30, ku[1])
    cv.hline(20, 24, 29, bl[2])
    cv.set(21, 27, bl[2])
    cv.set(22, 26, bl[2])
    cv.set(23, 27, ku[1])
    cv.line(20, 28, 24, 26, ku[1])     # angled surfboard motif

    # Small white auxiliary caution plate below diamond (x=18..26, y=36..39)
    cv.box(18, 36, 26, 39, st[2], wh[6])
    cv.hline(19, 25, 37, R["red"][3])
    cv.hline(20, 24, 38, ku[2])

    return cv.save("jp-j05-coast-sign-kamakura.png")


# ---------------------------------------------------------------------------
# 6. jp-j05-tsunami-evac-sign (32x48, 2x3, Class C)
# ---------------------------------------------------------------------------

def gen_tsunami_evac_sign() -> Path:
    """Coastal green-and-white tsunami evacuation route & '海抜 4.5m' elevation signboard."""
    cv = Canvas(32, 48)
    gr = R["green"]
    wh = R["white"]
    bl = R["blue"]
    tl = R["teal"]
    st = R["steel"]
    co = R["concrete"]
    ku = R["kuro"]

    # Ground contact shadow
    cv.rect(6, 44, 29, 46, R["asphalt"][0])
    cv.hline(8, 28, 46, ku[0])

    # Two Salt-Weathered Concrete Post Collars (left x=5..11, right x=19..25, staggered 1px)
    cv.rect(5, 40, 11, 42, co[5])
    cv.hline(6, 10, 40, co[6])
    cv.rect(5, 43, 11, 44, co[2])

    cv.rect(19, 41, 25, 43, co[5])
    cv.hline(20, 24, 41, co[6])
    cv.rect(19, 44, 25, 45, co[2])

    # Twin Salt-Weathered Steel Posts (x=7..9 and x=21..23, y=4..42)
    for px in (7, 21):
        cv.vline(px, 4, 41, st[5])
        cv.vline(px + 1, 4, 41, st[3])
        cv.vline(px + 2, 4, 41, st[1])
        cv.hline(px, px + 2, 4, wh[5])
    # Horizontal rear steel mounting channel bars visible between boards
    cv.hline(8, 23, 24, st[2])
    cv.hline(8, 23, 36, st[2])
    # Subtle orange salt-air rust streaks near post joints
    cv.set(8, 25, R["orange"][2])
    cv.set(22, 37, R["brick"][4])
    cv.set(9, 39, R["brick"][3])

    # --- Upper Main JIS Green-and-White Tsunami Evacuation Signboard (x=3..27, y=6..23) ---
    cv.hline(4, 28, 5, st[5])          # 3/4 top aluminum rim
    cv.vline(28, 6, 23, st[1])         # 3/4 right frame thickness
    cv.box(3, 6, 27, 23, gr[1], wh[6])

    # Green top header band (y=7..10)
    cv.rect(4, 7, 26, 10, gr[2])
    cv.hline(4, 26, 7, gr[3])
    for gx in (6, 8, 10, 12, 15, 17, 19, 21, 23):
        cv.set(gx, 8, wh[6])
    for gx in (6, 9, 12, 15, 18, 21, 24):
        cv.set(gx, 9, wh[5])

    # Center white pictogram canvas (y=11..19, x=4..26):
    # Left: Dramatic curling blue/teal tsunami wave crest (x=5..13, y=12..19)
    cv.rect(5, 16, 13, 19, bl[2])
    cv.rect(6, 14, 11, 16, bl[3])
    cv.hline(8, 12, 12, bl[3])
    cv.hline(9, 13, 13, bl[4])
    cv.set(13, 14, bl[5])              # curling wave lip!
    cv.set(12, 15, wh[6])              # white foam hollow
    cv.set(7, 13, bl[4])
    cv.hline(5, 14, 19, tl[2])

    # Right: Green high-ground slope + bold upward evacuation arrow (NO baked-in person!)
    for sx in range(15, 26):
        top_y = max(14, 20 - (sx - 14) // 2)
        cv.vline(sx, top_y, 19, gr[3])
        cv.set(sx, top_y, gr[4])
    # Bold green evacuation arrow pointing uphill right (↗)
    cv.line(15, 16, 22, 12, gr[2])
    cv.line(15, 15, 22, 11, gr[1])
    cv.hline(20, 23, 11, gr[2])
    cv.vline(23, 11, 14, gr[2])

    # Bottom green directional distance bar (y=20..22: "高台 150m →")
    cv.rect(4, 20, 26, 22, gr[2])
    for dx in (6, 8, 11, 13, 15):
        cv.set(dx, 21, wh[6])
    # Crisp white right arrow "→"
    cv.hline(18, 24, 21, wh[6])
    cv.set(23, 20, wh[6])
    cv.set(23, 22, wh[6])

    # --- Lower '海抜 4.5m' Sea-Level Elevation Signboard (x=4..26, y=26..35) ---
    cv.hline(5, 27, 25, st[4])         # 3/4 top edge
    cv.vline(27, 26, 35, st[1])        # 3/4 right thickness
    cv.box(4, 26, 26, 35, bl[2], wh[6])
    # Top blue header strip ("海抜")
    cv.rect(5, 27, 25, 28, bl[3])
    for hx in (9, 11, 14, 16, 19, 21):
        cv.set(hx, 27, wh[6])

    # Readable pixel digits "4.5m" on crisp white face (y=29..33)
    ink = R["navy"][1]
    # '4' at x=7..9
    cv.vline(7, 29, 31, ink)
    cv.hline(7, 9, 31, ink)
    cv.vline(9, 29, 33, ink)
    # '.' at x=11
    cv.set(11, 33, R["red"][3])
    # '5' at x=13..15
    cv.hline(13, 15, 29, ink)
    cv.set(13, 30, ink)
    cv.hline(13, 15, 31, ink)
    cv.set(15, 32, ink)
    cv.hline(13, 15, 33, ink)
    # 'm' at x=18..22
    cv.vline(18, 31, 33, ink)
    cv.vline(20, 31, 33, ink)
    cv.vline(22, 31, 33, ink)
    cv.hline(18, 22, 31, ink)

    # Wavy blue ocean baseline along bottom (y=34)
    for wx in range(5, 26):
        cv.set(wx, 34, bl[4] if wx % 3 == 0 else bl[3])

    return cv.save("jp-j05-tsunami-evac-sign.png")


# ---------------------------------------------------------------------------
# 7. jp-j05-seawall-stairs (64x32, 4x2, Class A)
# ---------------------------------------------------------------------------

def gen_seawall_stairs() -> Path:
    """Weathered salt-bleached coastal concrete seawall steps descending to sand + rusted handrail."""
    cv = Canvas(64, 32)
    co = R["concrete"]
    pv = R["pavement"]
    cr = R["cream"]
    ea = R["earth"]
    st = R["steel"]
    br = R["brick"]
    ms = R["moss"]
    ku = R["kuro"]

    # Ground contact shadow & beach sand apron along toe of seawall (y=28..31)
    cv.rect(2, 29, 62, 30, R["asphalt"][0])
    cv.hline(4, 61, 31, ku[0])

    # --- Flanking Concrete Seawall Cheek Blocks (Left x=1..12, Right x=51..62) ---
    for wx0, wx1 in ((1, 12), (51, 62)):
        # CLASS A 8px-deep 3/4 Top Concrete Coping Slab (y=2..9)
        cv.rect(wx0, 2, wx1, 9, co[5])
        cv.hline(wx0, wx1, 2, co[3])       # back top edge
        cv.hline(wx0 + 1, wx1 - 1, 3, co[6])  # salt-bleached sunlit top highlight
        cv.hline(wx0, wx1, 9, co[6])       # crisp 1px front coping arris
        cv.vline(wx0, 2, 28, co[2])
        cv.vline(wx1, 2, 28, co[1])
        # Expansion joint & weathered salt pits on top coping
        cv.vline((wx0 + wx1) // 2, 3, 8, co[4])
        cv.set(wx0 + 3, 6, co[4])
        cv.set(wx1 - 3, 5, co[6])

        # Vertical / battered front seawall face (y=10..28)
        cv.hline(wx0 + 1, wx1 - 1, 10, co[2])  # coping overhang shadow
        cv.rect(wx0 + 1, 11, wx1 - 1, 21, co[4])
        cv.hline(wx0 + 1, wx1 - 1, 16, co[3])  # formwork horizontal seam
        # Salt-bleached streaks & lower tidal algae/damp band (y=22..28)
        cv.rect(wx0 + 1, 22, wx1 - 1, 25, pv[3])
        cv.rect(wx0 + 1, 26, wx1 - 1, 28, pv[1])
        for mx in range(wx0 + 2, wx1 - 1, 3):
            cv.set(mx, 24, ms[2])
            cv.set(mx + 1, 25, ms[1])
            cv.set(mx, 26, ms[1])
        # Wind-blown beach sand banked at base corners
        cv.hline(wx0 + 1, wx1 - 1, 28, ea[3])
        cv.set(wx0 + 2, 27, cr[4])
        cv.set(wx1 - 2, 27, ea[4])

    # Inner vertical cheek-wall shadows flanking the staircase (x=13 and x=50)
    cv.vline(13, 4, 28, co[1])
    cv.vline(50, 4, 28, co[2])

    # --- Central Flight of 5 Weathered Concrete Seawall Steps (x=14..49, y=3..29) ---
    # Each step has a distinct flat lit 3/4 tread (3-4px) + vertical shadowed riser (2px)!
    steps = [
        # (tread_y0, tread_y1, riser_y0, riser_y1, tread_main, tread_edge, riser_c)
        (3, 6, 7, 8, co[5], co[6], co[2]),
        (9, 11, 12, 13, co[5], co[6], co[2]),
        (14, 16, 17, 18, co[4], co[5], co[2]),
        (19, 21, 22, 23, co[4], co[5], pv[2]),
        (24, 26, 27, 28, co[4], cr[4], pv[1]),
    ]
    for idx, (ty0, ty1, ry0, ry1, t_main, t_edge, r_col) in enumerate(steps):
        cv.rect(14, ty0, 49, ty1, t_main)
        cv.hline(14, 49, ty1, t_edge)          # sunlit front nosing of step
        cv.rect(14, ry0, 49, ry1, r_col)       # vertical step riser
        cv.hline(14, 49, ry0, co[1])           # crisp nosing undercut shadow
        # Left cheek wall casts diagonal shadow onto left 2-3px of treads
        cv.rect(14, ty0, 15 + (idx % 2), ty1, co[3])
        # Subtle center stone block joint & salt pitting
        cv.vline(31, ty0, ty1, co[3])
        cv.set(20 + idx * 4, ty0 + 1, co[6] if idx < 3 else cr[4])

    # Drifted golden Shonan beach sand accumulated on bottom 2 steps (y=20..28)
    for sx, sy in ((16, 25), (17, 26), (18, 26), (44, 25), (45, 26), (46, 26), (47, 25), (26, 26), (27, 26)):
        cv.set(sx, sy, cr[4])
    for sx in range(15, 49, 2):
        cv.set(sx, 28, ea[4] if sx % 4 == 1 else cr[3])
    cv.hline(13, 50, 29, R["asphalt"][0])

    # --- Salt-Rusted Pipe Handrails (Left x=16, Center x=31, Right x=46) ---
    for hx, ret_dir in ((16, -2), (31, 1), (46, 2)):
        # Diagonal cast shadow of handrail & stanchion posts onto concrete steps
        for sy in range(5, 27):
            cv.set(hx + 2, sy, pv[1])
        # Top curved pipe return loop anchored onto upper landing (y=1..4)
        cv.hline(min(hx, hx + ret_dir), max(hx + 1, hx + ret_dir), 1, st[5])
        cv.vline(hx + ret_dir, 1, 4, st[3])
        cv.set(hx + ret_dir, 4, co[1])
        # Intermediate & bottom vertical stanchion posts anchored into treads
        for py in (10, 18, 25):
            cv.rect(hx - 1 if ret_dir < 0 else hx + 1, py, hx + 1, py + 2, st[2])
            cv.set(hx, py + 2, co[1])
        # Sloping top pipe rail descending in 3/4 view (y=1 -> y=25)
        cv.vline(hx, 1, 25, st[5])
        cv.vline(hx + 1, 1, 25, st[2])
        # Bottom flared safety loop end (y=24..27)
        cv.rect(hx, 25, hx + 1, 27, st[3])
        cv.hline(hx, hx + 1, 27, co[1])
        # Orange/rusty sea-salt patches along the iron pipe
        for ry in (5, 9, 13, 14, 19, 22):
            cv.set(hx, ry, br[4] if ry % 2 == 0 else R["orange"][3])
            cv.set(hx + 1, ry, br[2])

    return cv.save("jp-j05-seawall-stairs.png")


# ---------------------------------------------------------------------------
# 8. jp-j05-seawall-railing (64x16, 4x1, Class C)
# ---------------------------------------------------------------------------

def gen_seawall_railing() -> Path:
    """Shonan seaside promenade white painted steel wave-pattern guardrail."""
    cv = Canvas(64, 16)
    cw = R["coolwhite"]
    wh = R["white"]
    tl = R["teal"]
    co = R["concrete"]
    st = R["steel"]
    ku = R["kuro"]

    # Low concrete promenade curb plinth (y=11..14) + bottom shadow (y=15)
    cv.rect(0, 11, 63, 12, co[5])      # 2px 3/4 curb top
    cv.hline(0, 63, 11, co[6])
    cv.hline(0, 63, 13, co[3])         # front vertical curb face
    cv.hline(0, 63, 14, co[1])
    cv.hline(1, 63, 15, R["asphalt"][0])
    # Expansion joints every 16px tile
    for jx in (15, 31, 47):
        cv.vline(jx, 11, 13, co[3])

    # Continuous Top & Lower White Tubular Steel Rails (y=2..4 and y=9..10)
    cv.hline(0, 63, 2, wh[6])          # top specular highlight
    cv.hline(0, 63, 3, cw[4])          # cylindrical pipe mid-tone
    cv.hline(0, 63, 4, cw[1])          # pipe bottom shadow

    cv.hline(0, 63, 9, wh[5])          # lower bar highlight
    cv.hline(0, 63, 10, cw[2])         # lower bar shadow

    # Rolling Shonan Wave-Pattern Ornamental Infill Bars (y=5..8, open alpha=0 background!)
    # Three 16px bays between posts: (5..19), (24..38), (43..57)
    wave_offsets = [0, 1, 2, 2, 1, 0, -1, -1, 0, 1, 2, 2, 1, 0, -1]
    for bx0 in (5, 24, 43):
        for i, woff in enumerate(wave_offsets):
            wx = bx0 + i
            wy = 6 + (woff // 2)
            cv.set(wx, wy, wh[6] if woff <= 0 else cw[4])
            cv.set(wx, wy + 1, tl[4] if (i % 7 in (2, 3)) else cw[2])
            # Charming Shonan wave crest curl accent in sea-teal!
            if i in (3, 10):
                cv.set(wx, 5, tl[4])
                cv.set(wx + 1, 5, wh[6])
        # Cast shadow of wave bar onto concrete curb top at y=11
        for sx in range(bx0 + 1, bx0 + 14, 2):
            cv.set(sx, 11, co[3])

    # 4 Sturdy White-Painted Steel Stanchion Posts (x=1..4, 20..23, 39..42, 58..61)
    for px in (1, 20, 39, 58):
        # Post cap (3/4 rounded top at y=1..2)
        cv.hline(px, px + 3, 1, wh[6])
        cv.rect(px, 2, px + 3, 11, cw[4])
        cv.vline(px, 2, 11, wh[6])     # lit left cylinder edge
        cv.vline(px + 2, 2, 11, cw[3])
        cv.vline(px + 3, 2, 11, cw[1]) # shaded right edge
        # Bolted steel base plate on curb + diagonal post shadow
        cv.hline(px - 1 if px > 0 else 0, min(63, px + 4), 11, st[3])
        cv.set(px, 11, cw[5])
        cv.set(min(63, px + 4), 12, co[2])
        cv.set(min(63, px + 4), 15, ku[0])

    # Light ocean-mist salt-rust specks near weld joints (subtle coastal character!)
    for rx, ry in ((4, 4), (23, 10), (42, 3), (58, 10), (31, 3)):
        cv.set(rx, ry, R["cha"][5])
    for rx, ry in ((23, 11), (59, 11)):
        cv.set(rx, ry, R["brick"][4])

    return cv.save("jp-j05-seawall-railing.png")


# ---------------------------------------------------------------------------
# 9. jp-j05-beach-shower-post (32x48, 2x3, Class C)
# ---------------------------------------------------------------------------

def gen_beach_shower_post() -> Path:
    """Blue-and-steel outdoor beach rinse shower pole with tiled foot-wash basin & wet splash."""
    cv = Canvas(32, 48)
    bl = R["blue"]
    tl = R["teal"]
    gl = R["glass"]
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    pv = R["pavement"]
    ku = R["kuro"]

    # Irregular Dark Wet Splash Puddle on Beach Promenade (y=36..46, binary alpha=255!)
    cv.disc(20, 41, 7, pv[2])
    cv.disc(14, 41, 8, pv[2])
    cv.rect(6, 37, 26, 45, pv[1])
    # Organic splash lobes & wet droplets around apron
    for sx, sy in ((4, 40), (5, 39), (5, 42), (27, 39), (28, 41), (27, 43), (29, 43), (10, 46), (18, 46), (24, 46)):
        cv.set(sx, sy, pv[1])
    for sx, sy in ((3, 42), (29, 40), (26, 46)):
        cv.set(sx, sy, pv[2])
    # Contact shadow along bottom-right rim of basin
    cv.rect(7, 44, 26, 45, ku[0])
    cv.vline(26, 35, 44, ku[0])

    # --- 3/4 Mosaic-Tiled Foot-Wash Basin (x=6..25, y=32..43) ---
    # Outer 3/4 raised ceramic tile curb rim
    cv.rect(6, 32, 25, 41, cw[5])
    # Checkerboard pastel coastal blue & white mosaic rim tiles
    for tx in range(6, 26, 2):
        cv.set(tx, 32, bl[4] if (tx // 2) % 2 == 0 else wh[6])
        cv.set(tx + 1, 32, wh[6] if (tx // 2) % 2 == 0 else cw[4])
        cv.set(tx, 41, bl[4] if (tx // 2) % 2 == 1 else wh[6])
        cv.set(tx + 1, 41, cw[5])
    for ty in range(33, 41):
        cv.set(6, ty, wh[6] if ty % 2 == 0 else bl[5])
        cv.set(7, ty, cw[4])
        cv.set(24, ty, cw[4])
        cv.set(25, ty, bl[3] if ty % 2 == 0 else cw[2])

    # Front vertical tiled wall of basin (y=42..43)
    cv.rect(6, 42, 25, 43, bl[2])
    for tx in range(7, 25, 3):
        cv.set(tx, 42, bl[4])
        cv.set(tx + 1, 42, cw[3])

    # Sunken Wet Basin Floor, Drain Grate & Shimmering Rinse Puddle (x=8..23, y=34..40)
    cv.hline(8, 23, 34, tl[1])         # inner back wall undercut shadow
    cv.rect(8, 35, 23, 40, gl[2])
    # Submerged tile grid + sparkling water ripples
    for tx in range(9, 23, 3):
        cv.vline(tx, 35, 40, tl[2])
    cv.hline(8, 23, 37, tl[2])
    # Stainless center drain grate (x=15..18, y=37..38)
    cv.rect(15, 37, 18, 38, st[2])
    cv.set(16, 37, ku[1])
    cv.set(17, 38, ku[1])
    # Water ripple highlights around foot-tap splash
    cv.hline(17, 21, 36, gl[5])
    cv.set(19, 36, wh[6])
    cv.set(18, 39, gl[4])
    cv.set(21, 38, gl[5])

    # --- Tall Blue-and-Stainless Beach Shower Column (x=11..15, y=4..36) ---
    # Column base flange mounted on rear-left rim of basin
    cv.rect(10, 34, 16, 36, st[3])
    cv.hline(10, 16, 34, st[5])

    # Cylindrical vivid coastal-blue post (5px wide: x=11..15, y=5..34)
    cv.vline(11, 5, 34, bl[5])         # sunlit left highlight
    cv.vline(12, 5, 34, bl[4])
    cv.vline(13, 5, 34, bl[3])         # vivid blue core
    cv.vline(14, 5, 34, bl[2])
    cv.vline(15, 5, 34, bl[1])         # shaded right edge

    # 3/4 elliptical stainless top cap (y=4..5)
    cv.hline(11, 15, 4, wh[6])
    cv.hline(11, 15, 5, st[4])

    # Stainless steel mid-collar with push-button valve & towel hook (y=18..22)
    cv.rect(11, 18, 15, 22, st[4])
    cv.vline(11, 18, 22, st[6])
    cv.vline(15, 18, 22, st[2])
    cv.set(16, 19, st[5])              # chrome push button jutting right
    cv.set(16, 20, st[3])
    cv.set(13, 20, bl[4])              # cold-water blue dot
    cv.set(10, 20, st[4])              # left towel/bag hook
    cv.set(9, 19, st[5])

    # Upper Arched Chrome Shower Arm & Flared Bell Nozzle (x=15..24, y=5..12)
    cv.hline(15, 20, 6, st[6])
    cv.hline(15, 21, 7, st[3])
    cv.set(21, 7, st[5])
    cv.set(22, 8, st[5])
    cv.set(21, 8, st[3])
    # Flared vintage beach bell shower head (x=20..25, y=9..11)
    cv.hline(21, 24, 9, st[6])
    cv.hline(20, 25, 10, st[4])
    cv.set(20, 10, wh[6])
    cv.hline(20, 25, 11, st[1])        # dark perforated spray face
    # Crisp glistening water droplets falling from shower nozzle!
    for wx, wy in ((21, 13), (23, 14), (22, 17), (24, 19), (21, 22), (23, 25)):
        cv.set(wx, wy, gl[6] if wy % 2 == 1 else gl[4])

    # Lower Foot-Rinse Chrome Spigot & Water Stream (x=16..19, y=29..35)
    cv.hline(16, 19, 29, st[5])
    cv.hline(16, 18, 30, st[2])
    cv.set(19, 30, st[4])
    cv.set(18, 28, wh[6])              # tap T-handle
    # Sparkling rinse water trickle into basin
    cv.set(19, 31, gl[6])
    cv.set(19, 33, gl[5])
    cv.set(19, 35, wh[6])

    return cv.save("jp-j05-beach-shower-post.png")


# ---------------------------------------------------------------------------
# 10. jp-j05-surf-bike-rack (48x32, 3x2, Class C)
# ---------------------------------------------------------------------------

def draw_wheel_cruiser(
    cv: Canvas,
    cx: int,
    cy: int,
    *,
    whitewall: tuple[int, int, int, int],
) -> None:
    """Crisp 9x9 beach-cruiser bicycle wheel with whitewall rim & silver hub."""
    ku1, ku2 = R["kuro"][1], R["kuro"][2]
    st3, st5 = R["steel"][3], R["steel"][5]
    # Outer rubber tire ring (radius ~4)
    tire_pts = [
        (-1, -4), (0, -4), (1, -4),
        (-3, -3), (-2, -3), (2, -3), (3, -3),
        (-4, -2), (4, -2),
        (-4, -1), (4, -1),
        (-4, 0), (4, 0),
        (-4, 1), (4, 1),
        (-4, 2), (4, 2),
        (-3, 3), (-2, 3), (2, 3), (3, 3),
        (-1, 4), (0, 4), (1, 4),
    ]
    rim_pts = [
        (-1, -3), (0, -3), (1, -3),
        (-2, -2), (2, -2),
        (-3, -1), (3, -1),
        (-3, 0), (3, 0),
        (-3, 1), (3, 1),
        (-2, 2), (2, 2),
        (-1, 3), (0, 3), (1, 3),
    ]
    for dx, dy in tire_pts:
        cv.set(cx + dx, cy + dy, ku2 if dy < 0 else ku1)
    for dx, dy in rim_pts:
        cv.set(cx + dx, cy + dy, whitewall)
    # Subtle spoke hints & center hub
    for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        cv.set(cx + dx, cy + dy, st3)
    cv.set(cx, cy, st5)


def draw_beach_cruiser_with_board(
    cv: Canvas,
    ox: int,
    oy: int,
    *,
    frame_hi: tuple[int, int, int, int],
    frame_mid: tuple[int, int, int, int],
    frame_sh: tuple[int, int, int, int],
    board_main: tuple[int, int, int, int],
    board_hi: tuple[int, int, int, int],
    board_stripe: tuple[int, int, int, int],
    board_edge: tuple[int, int, int, int],
) -> None:
    """
    Draw one 30x22 Shonan beach-cruiser bicycle facing RIGHT with wicker basket,
    cruiser handlebars, leather saddle, and side-racked pastel longboard surfboard.
    """
    st = R["steel"]
    cd = R["cedar"]
    wd = R["wood"]
    cr = R["cream"]

    rw_x, rw_y = ox + 6, oy + 16       # rear wheel center
    fw_x, fw_y = ox + 23, oy + 16      # front wheel center

    # Ground tire shadow
    cv.rect(ox + 2, oy + 20, ox + 28, oy + 21, R["asphalt"][0])
    cv.hline(ox + 4, ox + 27, oy + 21, R["kuro"][0])

    # Wheels (rear & front) with retro cream whitewalls
    draw_wheel_cruiser(cv, rw_x, rw_y, whitewall=cr[5])
    draw_wheel_cruiser(cv, fw_x, fw_y, whitewall=cr[5])

    # Painted cruiser fenders curving over top of rear & front tires
    for dx in (-2, -1, 0, 1, 2):
        cv.set(rw_x + dx, rw_y - 4, frame_hi)
        cv.set(fw_x + dx, fw_y - 4, frame_hi)
    cv.set(rw_x - 3, rw_y - 3, frame_mid)
    cv.set(fw_x - 3, fw_y - 3, frame_mid)

    # Classic Curved Cantilever Beach-Cruiser Frame
    bb_x, bb_y = ox + 13, oy + 16      # bottom bracket / pedal crank
    seat_x, seat_y = ox + 10, oy + 8   # seat post top
    head_x, head_y = ox + 20, oy + 8   # head tube

    cv.line(rw_x, rw_y, bb_x, bb_y, frame_sh)          # chainstay
    cv.line(rw_x, rw_y, seat_x, seat_y + 2, frame_mid) # seatstay
    cv.line(bb_x, bb_y, seat_x, seat_y + 1, frame_mid) # seat tube
    cv.line(bb_x, bb_y, head_x, head_y + 3, frame_mid) # curved downtube
    cv.line(seat_x, seat_y + 2, head_x, head_y + 1, frame_hi)  # cruiser arched top tube
    cv.line(fw_x, fw_y, head_x, head_y + 1, frame_hi)  # front fork

    # Chrome swept-back cruiser handlebars & front wicker beach basket
    cv.line(head_x, head_y + 1, head_x - 1, head_y - 3, st[5])
    cv.hline(head_x - 3, head_x, head_y - 3, st[6])
    cv.set(head_x - 3, head_y - 2, wd[2])              # leather handlebar grip
    # Woven rattan/wicker front basket (x=head_x+1..head_x+5, y=head_y-2..head_y+2)
    cv.rect(head_x + 1, head_y - 2, head_x + 5, head_y + 2, cd[4])
    cv.hline(head_x + 1, head_x + 5, head_y - 2, cd[6])
    cv.hline(head_x + 1, head_x + 5, head_y, cd[3])
    cv.vline(head_x + 5, head_y - 2, head_y + 2, cd[2])

    # Vintage brown leather spring saddle
    cv.hline(seat_x - 2, seat_x + 2, seat_y, wd[4])
    cv.hline(seat_x - 1, seat_x + 1, seat_y - 1, cd[5])
    cv.set(seat_x - 2, seat_y + 1, st[4])              # saddle coil spring

    # Side-Mounted U-Shaped Surfboard Rack Bars & Pastel Longboard Surfboard!
    # Positioned across lower-mid frame (by = oy + 11) so saddle, handlebars & wicker basket gleam clearly above!
    rx1, rx2 = ox + 8, ox + 19
    by = oy + 11
    cv.vline(rx1, by - 2, by + 4, st[2])
    cv.vline(rx2, by - 2, by + 4, st[2])

    # Sleek tapered 26px Shonan longboard surfboard (ox+1 .. ox+26, y=by-2 .. by+2)
    cv.hline(ox + 3, ox + 24, by + 3, R["kuro"][1])    # cast shadow onto bike frame & wheels
    cv.hline(ox + 4, ox + 22, by - 2, board_hi)
    cv.rect(ox + 2, by - 1, ox + 24, by + 1, board_main)
    cv.hline(ox + 3, ox + 23, by - 1, board_hi)
    # Slightly upturned rocker nose on right (ox+25..26) & classic tail + dorsal skeg fin on left
    cv.set(ox + 25, by - 1, board_hi)
    cv.set(ox + 26, by - 1, board_hi)
    cv.set(ox + 25, by, board_main)
    cv.set(ox + 1, by, board_main)
    cv.set(ox + 1, by - 1, board_hi)
    cv.set(ox + 2, by - 3, R["white"][6])              # upward tail skeg fin
    cv.set(ox + 3, by - 3, st[4])

    # Center balsa stringer line & retro vertical Shonan stripes + underside 3/4 rail edge
    cv.hline(ox + 2, ox + 25, by, cr[6])
    for sx in (ox + 11, ox + 12, ox + 15):
        cv.vline(sx, by - 2, by + 1, board_stripe)
    cv.hline(ox + 3, ox + 24, by + 2, board_edge)
    # Foam-padded J-rack clamps hugging board underside
    cv.set(rx1, by + 2, st[5])
    cv.set(rx1, by + 3, st[3])
    cv.set(rx2, by + 2, st[5])
    cv.set(rx2, by + 3, st[3])

    # Kickstand
    cv.line(bb_x, bb_y + 1, bb_x - 2, oy + 20, st[3])


def gen_surf_bike_rack() -> Path:
    """Two depth-staggered Shonan beach-cruiser bicycles carrying pastel surfboards (48x32)."""
    cv = Canvas(48, 32)
    st = R["steel"]

    # Low galvanized steel wheel-stop rack anchored on promenade (right-front x=36..46, y=21..29)
    cv.rect(38, 28, 46, 29, R["asphalt"][0])
    cv.hline(38, 45, 27, st[2])
    cv.vline(39, 21, 27, st[4])
    cv.vline(44, 22, 28, st[3])
    cv.hline(39, 44, 21, st[5])

    # 1) Rear Bike (upper-left, ox=2, oy=2): Mint-Turquoise Cruiser + Pastel Coral-Pink Surfboard
    draw_beach_cruiser_with_board(
        cv,
        2,
        2,
        frame_hi=R["teal"][5],
        frame_mid=R["teal"][3],
        frame_sh=R["teal"][1],
        board_main=R["pink"][4],
        board_hi=R["pink"][5],
        board_stripe=R["yellow"][4],
        board_edge=R["pink"][2],
    )

    # 2) Front Bike (foreground lower-right, ox=16, oy=8): Sunny Sky-Blue Cruiser + Seafoam/Yellow Board
    draw_beach_cruiser_with_board(
        cv,
        16,
        8,
        frame_hi=R["blue"][5],
        frame_mid=R["blue"][3],
        frame_sh=R["blue"][1],
        board_main=R["cream"][5],
        board_hi=R["cream"][6],
        board_stripe=R["teal"][4],
        board_edge=R["teal"][2],
    )

    return cv.save("jp-j05-surf-bike-rack.png")


# ---------------------------------------------------------------------------
# 4x QA Contact Sheet Builder (with labels & 1x corner thumbnails)
# ---------------------------------------------------------------------------

ITEMS_META = [
    ("jp-j05-enoden-green-s", "6x2 (96x32) A | bus-side"),
    ("jp-j05-enoden-retro-s", "6x2 (96x32) A | bus-side"),
    ("jp-j05-enoden-front-n", "2x4 (32x64) A | bus-nose"),
    ("jp-j05-enoden-station-sh", "4x3 (64x48) A | shelter"),
    ("jp-j05-coast-sign-kamakura", "2x3 (32x48) C | R134 sign"),
    ("jp-j05-tsunami-evac-sign", "2x3 (32x48) C | tsunami 4.5m"),
    ("jp-j05-seawall-stairs", "4x2 (64x32) A | seawall steps"),
    ("jp-j05-seawall-railing", "4x1 (64x16) C | wave rail"),
    ("jp-j05-beach-shower-post", "2x3 (32x48) C | beach shower"),
    ("jp-j05-surf-bike-rack", "3x2 (48x32) C | surf cruisers"),
]


def build_preview_4x(paths: list[Path]) -> Path:
    cols = 2
    rows = 5
    cell_w, cell_h = 440, 310
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 27, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "J05_B01 - Kamakura & Enoden Coastal Rail / Promenade 10-Pack | 4x Nearest-Neighbor QA + 1x Thumb | fable-city.json",
        fill=(232, 236, 245, 255),
    )

    by_stem = {p.stem: p for p in paths}
    for idx, (stem, sub) in enumerate(ITEMS_META):
        p = by_stem[stem]
        im = Image.open(p).convert("RGBA")
        w, h = im.size
        c, r = idx % cols, idx // cols
        x0 = c * cell_w
        y0 = hdr_h + r * cell_h

        draw.rectangle(
            [x0 + 6, y0 + 6, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(36, 40, 52, 255),
            outline=(72, 80, 98, 255),
        )
        draw.text((x0 + 14, y0 + 12), f"{idx + 1}. {stem}", fill=(246, 224, 136, 255))
        draw.text((x0 + 14, y0 + 27), sub, fill=(172, 182, 202, 255))

        # 1x actual-size thumbnail box in top-right corner of cell
        thumb_pad = 6
        tx1 = x0 + cell_w - 14
        tx0 = tx1 - (w + thumb_pad * 2)
        ty0 = y0 + 12
        ty1 = ty0 + (h + thumb_pad * 2)
        draw.rectangle([tx0, ty0, tx1, ty1], fill=(26, 29, 38, 255), outline=(88, 98, 120, 255))
        sheet.alpha_composite(im, (tx0 + thumb_pad, ty0 + thumb_pad))
        draw.text((tx0, ty1 + 2), "1x", fill=(140, 150, 170, 255))

        # 4x checkerboard stage centered in lower cell area
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        sx = x0 + (cell_w - im4.width) // 2
        sy = y0 + 54 + ((cell_h - 66) - im4.height) // 2
        chk = 8
        for cy in range(0, im4.height, chk):
            for cx in range(0, im4.width, chk):
                tone = (48, 53, 68, 255) if ((cx // chk) + (cy // chk)) % 2 == 0 else (40, 44, 58, 255)
                draw.rectangle(
                    [sx + cx, sy + cy, min(sx + im4.width - 1, sx + cx + chk - 1), min(sy + im4.height - 1, sy + cy + chk - 1)],
                    fill=tone,
                )
        draw.rectangle([sx - 1, sy - 1, sx + im4.width, sy + im4.height], outline=(92, 102, 126, 255))
        sheet.alpha_composite(im4, (sx, sy))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    builders = [
        gen_enoden_green_s,
        gen_enoden_retro_s,
        gen_enoden_front_n,
        gen_enoden_station_sh,
        gen_coast_sign_kamakura,
        gen_tsunami_evac_sign,
        gen_seawall_stairs,
        gen_seawall_railing,
        gen_beach_shower_post,
        gen_surf_bike_rack,
    ]
    paths = [fn() for fn in builders]
    sheet = build_preview_4x(paths)
    print(f"Generated {len(paths)} sprites in {PIECES_DIR}")
    print(f"Wrote 4x QA sheet -> {sheet}")


if __name__ == "__main__":
    main()
