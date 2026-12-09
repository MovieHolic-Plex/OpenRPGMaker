#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pure Pixel Generator for J17 Japanese Horror, Grave & Occult — Batch j17_b03
(오컬트 의식·음양사·퇴마·점술 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Hard Constraints:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people
  - True 3/4 top-down orthographic perspective (deep rectangular 3/4 wood/lacquer top planes,
    strictly vertical side edges, 3/4 elliptical bowls/lanterns/drums/scroll tubes/candles,
    thick 3/4 timber gallery wall cap, and foreshortened walkable chalk/ash Seiman pentagram decal)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(h: str) -> RGBA:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden"
    return (r, g, b, 255)


def load_palette() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    return {name: [hex_to_rgba(c) for c in ramp] for name, ramp in data["ramps"].items()}


P = load_palette()
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class PixelCanvas:
    """Strict palette-locked, binary-alpha pixel canvas for 1-pass pixel authoring."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self._px = self.img.load()

    def px(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert c[3] in (0, 255), f"Alpha violation: {c}"
            if c[3] == 255:
                assert c[:3] != (0, 0, 0), "Pure black #000000 violation"
                assert c[:3] in ALLOWED_RGB, f"Palette violation: {c}"
            self._px[x, y] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._px[x, y]
        return TRANSPARENT

    def px_under(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self._px[x, y][3] == 0:
            self.px(x, y, c)

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, c)

    def line(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        dx = abs(x2 - x1)
        dy = -abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx + dy
        x, y = x1, y1
        while True:
            self.px(x, y, c)
            if x == x2 and y == y2:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.px(x, y, c)

    def box(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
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

    def ellipse_ring(
        self, cx: float, cy: float, rx: float, ry: float, thickness: float, c: RGBA
    ) -> None:
        x0 = int(math.floor(cx - rx - 2))
        x1 = int(math.ceil(cx + rx + 2))
        y0 = int(math.floor(cy - ry - 2))
        y1 = int(math.ceil(cy + ry + 2))
        rx_in = max(0.5, rx - thickness)
        ry_in = max(0.5, ry - thickness * (ry / max(rx, 1.0)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                d_out = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                d_in = ((x - cx) / rx_in) ** 2 + ((y - cy) / ry_in) ** 2
                if d_out <= 1.0 and d_in >= 1.0:
                    self.px(x, y, c)

    def save(self, piece_id: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{piece_id}.png")


def draw_box_34(
    c: PixelCanvas,
    x1: int,
    x2: int,
    y_top: int,
    top_depth: int,
    y_bot: int,
    ramp: list[RGBA],
    outline: RGBA,
    hi_idx: int = 5,
    top_idx: int = 4,
    front_idx: int = 3,
    shade_idx: int = 1,
) -> None:
    """True 3/4 rectangular block: flat horizontal top plane + 1px front lip + eave shadow + vertical front face."""
    y_lip = y_top + top_depth - 1
    max_i = len(ramp) - 1
    c.rect(x1, y_top, x2, y_lip, ramp[min(top_idx, max_i)])
    c.hline(x1, x2, y_top, outline)
    c.vline(x1, y_top, y_bot, outline)
    c.vline(x2, y_top, y_bot, outline)
    if x2 - x1 >= 3 and top_depth >= 3:
        c.hline(x1 + 1, (x1 + x2) // 2, y_top + 1, ramp[min(hi_idx, max_i)])
    c.hline(x1 + 1, x2 - 1, y_lip, ramp[min(hi_idx, max_i)])
    if y_bot > y_lip:
        c.rect(x1 + 1, y_lip + 1, x2 - 1, y_bot - 1, ramp[min(front_idx, max_i)])
        c.hline(x1 + 1, x2 - 1, y_lip + 1, ramp[min(shade_idx, max_i)])
        if x2 - x1 >= 5 and y_bot - y_lip >= 3:
            c.vline(x1 + 1, y_lip + 2, y_bot - 1, ramp[min(front_idx + 1, max_i)])
            c.vline(x2 - 1, y_lip + 1, y_bot - 1, ramp[min(shade_idx, max_i)])
        c.hline(x1, x2, y_bot, outline)


def draw_ofuda_vertical(c: PixelCanvas, x: int, y: int, h: int = 7, bright: bool = True) -> None:
    """Crisp 3px-wide yellow-and-vermilion Japanese exorcism ofuda talisman slip."""
    yl = P["yellow"]
    cr = P["cream"]
    rd = P["red"]
    wd = P["wood"]
    paper_hi = yl[5] if bright else cr[5]
    paper_mid = yl[4] if bright else yl[3]
    c.rect(x, y, x + 2, y + h - 1, paper_mid)
    c.vline(x, y, y + h - 1, paper_hi)
    c.hline(x, x + 2, y + h - 1, wd[2])
    # Vermilion brush seal & vertical runes down center column
    c.px(x + 1, y + 1, rd[3])
    for ry in range(y + 2, y + h - 1, 2):
        c.px(x + 1, ry, rd[2])
    if h >= 6:
        c.px(x + 1, y + 3, rd[4])


def draw_ofuda_flat(c: PixelCanvas, x: int, y: int, w: int = 5, h: int = 3) -> None:
    """Foreshortened 3/4 tabletop/lid yellow ofuda slip."""
    yl = P["yellow"]
    rd = P["red"]
    wd = P["wood"]
    c.rect(x, y, x + w - 1, y + h - 1, yl[4])
    c.hline(x, x + w - 2, y, yl[5])
    c.hline(x, x + w - 1, y + h - 1, wd[2])
    for rx in range(x + 1, x + w - 1, 2):
        c.px(rx, y + 1, rd[3])


def draw_ritual_candle(
    c: PixelCanvas,
    cx: int,
    y_base: int,
    shaft_h: int,
    wide: bool = True,
    saucer: bool = True,
    lean: int = 0,
) -> None:
    """Dripping tall white Japanese ritual candle with iron saucer & warm flickering flame."""
    kr = P["kuro"]
    st = P["steel"]
    wh = P["white"]
    cr = P["cream"]
    yl = P["yellow"]
    og = P["orange"]
    rd = P["red"]
    dw = P["darkwood"]

    if saucer:
        c.hline(cx - 2, cx + 3, y_base + 1, kr[0])
        c.hline(cx - 3, cx + 3, y_base, kr[1])
        c.hline(cx - 2, cx + 2, y_base - 1, st[2])
        c.px(cx - 2, y_base, st[3])
        # Pooled ivory wax droplets in iron saucer
        c.px(cx - 1, y_base, cr[4])
        c.px(cx + 1, y_base, wh[4])

    y_top = y_base - shaft_h
    if wide:
        # 3px wide shaft (cx-1 .. cx+1) with crisp outline/shade
        for y in range(y_top, y_base):
            c.px(cx - 1, y, wh[5])
            c.px(cx, y, wh[4])
            c.px(cx + 1, y, cr[3])
        # Cascading melted wax drip beads along sides
        c.px(cx - 2, y_top + 2, wh[5])
        c.px(cx - 2, y_top + 3, cr[4])
        if shaft_h >= 6:
            c.px(cx + 2, y_top + 3, cr[4])
            c.px(cx + 2, y_top + 4, cr[3])
            c.px(cx - 1, y_base - 1, wh[6])
        # 3/4 candle cup top
        c.hline(cx - 1, cx + 1, y_top, wh[6])
        c.px(cx, y_top, cr[4])
    else:
        # Slender 2px taper candle (cx .. cx+1)
        for y in range(y_top, y_base):
            c.px(cx, y, wh[5])
            c.px(cx + 1, y, cr[3])
        c.px(cx - 1, y_top + 2, wh[4])
        c.px(cx, y_top, wh[6])

    # Dark burnt wick + warm teardrop flame
    c.px(cx, y_top - 1, dw[1])
    fx = cx + lean
    c.px(fx, y_top - 2, wh[6])
    c.px(fx, y_top - 3, yl[5])
    c.px(fx, y_top - 4, og[4])
    c.px(cx, y_top - 2, yl[5])
    c.px_under(fx - 1, y_top - 2, og[4])
    c.px_under(fx + 1, y_top - 2, rd[3])


# ---------------------------------------------------------------------------
# 1. jp-j17-onmyoji-altar-w (4x3 = 64x48, Class A)
# Dark cedar Onmyoji exorcism altar holding brass incense burner, white paper
# gohei wands, talismans and hanging pentagram scroll.
# ---------------------------------------------------------------------------
def gen_onmyoji_altar_w() -> None:
    c = PixelCanvas(64, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    kr = P["kuro"]
    ink = P["ink"]
    nv = P["navy"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    sw = P["straw"]
    og = P["orange"]
    rd = P["red"]
    mp = P["maple"]
    gl = P["glass"]

    # Ground contact shadow (bottom-right bias)
    c.rect(6, 44, 61, 46, kr[1])
    c.hline(7, 60, 46, kr[0])
    c.vline(60, 36, 45, kr[1])

    # 1) Rear Sacred Dark-Cedar Tokonoma Backing Screen (x=9..54, y=2..27)
    # 5px deep 3/4 cedar lintel cap (y=2..6) + front screen panel (y=7..27)
    draw_box_34(
        c, 8, 55, y_top=2, top_depth=5, y_bot=27,
        ramp=dw, outline=dw[0], hi_idx=5, top_idx=4, front_idx=2, shade_idx=1
    )
    # Wood grain streaks on 3/4 top beam
    c.hline(12, 26, 4, wd[4])
    c.hline(35, 51, 3, wd[3])
    c.hline(9, 54, 6, wd[4])
    # Thick vertical side framing pillars (x=9..11 and x=52..54)
    c.rect(9, 7, 11, 26, dw[3])
    c.vline(11, 7, 26, dw[0])
    c.vline(10, 8, 25, wd[3])
    c.rect(52, 7, 54, 26, dw[2])
    c.vline(52, 7, 26, dw[0])
    # Vertical dark cedar plank grooves inside screen
    for px_x in (16, 21, 42, 47):
        c.vline(px_x, 8, 25, dw[1])

    # Flanking fluttering yellow exorcism ofuda talismans on the cedar screen
    draw_ofuda_vertical(c, 14, 10, h=8, bright=True)
    draw_ofuda_vertical(c, 47, 10, h=8, bright=False)

    # 2) Hanging Onmyoji Seiman Pentagram Scroll (Kakejiku, x=21..42, y=6..24)
    # Top hanging cord & cedar roller rod with brass finials
    c.line(31, 4, 26, 6, sw[4])
    c.line(32, 4, 37, 6, sw[4])
    c.px(31, 4, yl[4])
    c.hline(20, 43, 6, dw[4])
    c.px(19, 6, yl[4])
    c.px(44, 6, yl[3])
    # Indigo silk brocade kakejiku border (x=22..41, y=7..23)
    c.rect(22, 7, 41, 23, nv[1])
    c.box(22, 7, 41, 23, ink[0])
    c.hline(23, 40, 7, nv[3])
    c.vline(23, 8, 22, nv[2])
    # Gold brocade ichimonji strips above & below parchment
    c.hline(24, 39, 8, yl[3])
    c.hline(24, 39, 22, yl[3])
    # Bottom heavy roller rod
    c.hline(20, 43, 23, dw[3])
    c.hline(21, 42, 24, dw[0])
    c.px(19, 23, yl[4])
    c.px(44, 23, yl[3])

    # Aged Kinari/Cream Parchment Center (x=24..39, y=9..21)
    c.rect(24, 9, 39, 21, cr[5])
    c.vline(39, 9, 21, cr[3])
    c.hline(24, 39, 21, cr[4])
    # Crisp 5-pointed Vermilion Abe-no-Seimei (Seiman) Pentagram Star!
    # Vertices: Top(31,10), BotRight(35,19), UpLeft(26,13), UpRight(37,13), BotLeft(28,19)
    c.line(31, 10, 35, 19, rd[3])
    c.line(35, 19, 26, 13, rd[3])
    c.line(26, 13, 37, 13, rd[4])
    c.line(37, 13, 28, 19, rd[3])
    c.line(28, 19, 31, 10, rd[4])
    # Inner pentagon highlight node & tiny corner sumi calligraphy + red hanko seal
    c.px(31, 15, mp[1])
    c.px(25, 10, ink[1])
    c.px(25, 11, ink[1])
    c.px(38, 10, ink[1])
    c.px(37, 19, rd[4])
    c.px(37, 20, rd[3])

    # 3) Main Lower Dark-Cedar Exorcism Altar Table (x=4..59, y=28..45)
    # Deep 7px 3/4 rectangular top plane (y=28..34) + carved ritual apron & legs (y=35..45)
    draw_box_34(
        c, 4, 59, y_top=28, top_depth=7, y_bot=39,
        ramp=dw, outline=dw[0], hi_idx=5, top_idx=4, front_idx=2, shade_idx=1
    )
    # Warm cedar plank sheen on lower altar 3/4 top
    c.hline(6, 57, 29, wd[3])
    c.hline(6, 57, 31, dw[3])
    c.hline(5, 58, 34, wd[5])
    # Altar front legs & recessed under-apron shadow (hassoku-an ritual legs)
    c.rect(4, 39, 59, 45, TRANSPARENT)
    # Restore ground contact shadow beneath altar legs & hanging brocade
    c.rect(6, 44, 60, 46, kr[1])
    c.hline(7, 59, 46, kr[0])
    c.hline(10, 54, 43, kr[1])
    # Rear inner legs (higher & darker for 3/4 depth)
    for rlx in (11, 23, 39, 51):
        c.rect(rlx, 39, rlx + 2, 43, dw[1])
        c.vline(rlx, 39, 43, dw[0])
    # Front sturdy cedar legs (y=38..45) with brass foot collars
    for flx in (6, 18, 43, 55):
        c.rect(flx, 38, flx + 3, 45, dw[3])
        c.vline(flx, 38, 45, dw[0])
        c.vline(flx + 3, 38, 45, dw[0])
        c.vline(flx + 1, 39, 43, wd[4])
        c.hline(flx + 1, flx + 2, 44, yl[3])
        c.hline(flx, flx + 3, 45, dw[0])
    # Re-establish continuous bottom apron bar at y=39
    c.hline(5, 58, 39, dw[0])

    # 4) Upper Stepped Ritual Offering Tier on Altar (x=11..52, y=23..31)
    # 5px deep 3/4 cedar step top (y=23..27) + 4px front step riser (y=28..31)
    draw_box_34(
        c, 11, 52, y_top=23, top_depth=5, y_bot=31,
        ramp=wd, outline=dw[0], hi_idx=5, top_idx=3, front_idx=2, shade_idx=1
    )

    # 5) Indigo & Crimson Brocade Ritual Runner Cloth draping across lower deck & front apron
    c.rect(24, 28, 39, 34, nv[2])
    c.vline(24, 28, 34, yl[3])
    c.vline(39, 28, 34, yl[3])
    c.hline(25, 38, 34, yl[4])
    # Hanging front brocade banner (y=35..43)
    c.rect(24, 35, 39, 42, nv[1])
    c.box(24, 35, 39, 42, ink[0])
    c.vline(25, 35, 41, yl[3])
    c.vline(38, 35, 41, yl[3])
    c.hline(25, 38, 42, yl[4])
    # Embroidered crimson & gold diamond crest on front drape
    c.line(31, 36, 34, 38, rd[3])
    c.line(34, 38, 31, 40, rd[3])
    c.line(31, 40, 28, 38, rd[3])
    c.line(28, 38, 31, 36, rd[3])
    c.px(31, 38, yl[5])
    c.px(32, 38, yl[4])

    # Sealing yellow ofuda affixed to front altar apron sides
    draw_ofuda_vertical(c, 13, 35, h=6, bright=True)
    draw_ofuda_vertical(c, 48, 35, h=6, bright=True)
    # Flat talismans & salt saucers on lower left/right altar wings
    draw_ofuda_flat(c, 14, 31, w=5, h=3)
    # White purification salt cone on small dish (morishio, right wing x=43..47, y=30..33)
    c.hline(43, 47, 32, cw[3])
    c.hline(44, 46, 31, wh[5])
    c.px(45, 30, wh[6])

    # Twin short brass candlesticks on outer front altar corners
    draw_ritual_candle(c, 7, 31, shaft_h=5, wide=False, saucer=True, lean=0)
    draw_ritual_candle(c, 55, 31, shaft_h=5, wide=False, saucer=True, lean=0)

    # 6) Twin White Paper Gohei Exorcism Wands on Upper Tier (left x=13..20, right x=43..50)
    for gx in (16, 46):
        # Turned dark-wood stand block (3/4 mini plinth)
        c.rect(gx - 2, 24, gx + 2, 26, dw[3])
        c.hline(gx - 2, gx + 2, 24, wd[5])
        c.hline(gx - 2, gx + 2, 26, dw[0])
        # Slender vertical dark-wood wand shaft (y=11..24)
        c.vline(gx, 11, 24, wd[4])
        c.px(gx, 10, yl[4])
        # Cascading zigzag white folded paper shide streamers on both sides of shaft
        shide_offsets = [
            (-2, 12, wh[6]), (-1, 12, wh[5]), (1, 12, wh[5]), (2, 12, wh[4]),
            (-3, 14, wh[6]), (-2, 14, cw[4]), (2, 14, wh[5]), (3, 14, cw[3]),
            (-2, 15, wh[5]), (-3, 16, wh[6]), (-4, 17, wh[5]), (-3, 17, cw[3]),
            (2, 15, cw[4]), (3, 16, wh[5]), (4, 17, wh[4]), (3, 17, cw[2]),
            (-4, 19, wh[6]), (-3, 19, wh[4]), (3, 19, wh[5]), (4, 19, cw[3]),
            (-3, 20, cw[3]), (3, 20, cw[2]),
        ]
        for dx, sy, scol in shide_offsets:
            c.px(gx + dx, sy, scol)

    # 7) Central Antique Brass Incense Burner (Koro, x=27..36, y=18..26)
    # Tripod brass feet resting on upper tier
    c.px(28, 26, yl[2])
    c.px(31, 26, yl[3])
    c.px(35, 26, yl[1])
    # Rounded antique brass koro belly
    c.ellipse_fill(31.5, 23.2, 4.6, 2.6, yl[2])
    c.ellipse_fill(31.5, 23.0, 3.8, 2.1, yl[3])
    c.hline(29, 32, 23, yl[5])
    c.px(27, 22, yl[4])  # Left brass lion-ear handle
    c.px(36, 22, yl[2])  # Right brass ear handle
    # 3/4 elliptical brass rim & pale ash bed
    c.ellipse_fill(31.5, 20.8, 3.8, 1.5, sw[1])
    c.hline(29, 34, 21, cw[4])
    c.hline(28, 34, 22, yl[4])
    # Glowing incense sticks & eerie mystic pale-cyan smoke wisps (curling left of pentagram)
    c.px(31, 19, sw[4])
    c.px(32, 19, og[4])
    c.px(31, 18, yl[5])
    for sx, sy, scol in [
        (29, 17, gl[6]), (28, 16, cw[4]), (27, 14, gl[5]), (28, 12, cw[3]),
    ]:
        c.px(sx, sy, scol)

    c.save("jp-j17-onmyoji-altar-w")


# ---------------------------------------------------------------------------
# 2. jp-j17-kokkuri-board-t (3x2 = 48x32, Class B)
# Low Japanese wooden table spread with a hand-drawn red-torii Kokkuri-san
# spirit-board sheet, copper 10-yen coin and flickering candle.
# ---------------------------------------------------------------------------
def gen_kokkuri_board_t() -> None:
    c = PixelCanvas(48, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    fw = P["floorwood"]
    cr = P["cream"]
    wh = P["white"]
    rd = P["red"]
    og = P["orange"]
    yl = P["yellow"]
    ink = P["ink"]
    kr = P["kuro"]
    ak = P["aka"]

    # Ground contact shadow beneath low zataku table
    c.rect(6, 26, 44, 29, kr[1])
    c.hline(7, 43, 29, kr[0])

    # Rear inner table legs (3/4 depth offset: shorter & darker)
    c.rect(9, 20, 11, 25, dw[1])
    c.hline(9, 12, 25, kr[1])
    c.rect(36, 20, 38, 25, dw[1])
    c.hline(36, 39, 25, kr[1])

    # 1) Low Japanese Wooden Table (Zataku, x=4..43, y=6..28)
    # Deep 12px 3/4 rectangular wooden tabletop (y=6..17) + 3px apron (y=18..20)
    draw_box_34(
        c, 4, 43, y_top=6, top_depth=12, y_bot=20,
        ramp=wd, outline=dw[0], hi_idx=5, top_idx=3, front_idx=2, shade_idx=1
    )
    # Mitered inner tabletop panel & subtle horizontal wood grain planks
    c.rect(6, 8, 41, 15, wd[3])
    c.box(5, 7, 42, 16, dw[3])
    c.hline(6, 41, 10, dw[4])
    c.hline(6, 41, 13, dw[4])
    # Warm candlelight glow pool spilling onto top-left of wood tabletop!
    c.rect(6, 8, 13, 14, wd[4])
    c.rect(7, 9, 11, 12, fw[3])
    c.hline(5, 42, 17, cd[4])
    c.hline(5, 16, 17, cd[5])

    # Sturdy front corner zataku legs (x=5..8 and x=39..42, y=20..28)
    for lx in (5, 39):
        c.rect(lx, 20, lx + 3, 28, wd[2])
        c.vline(lx, 20, 28, dw[0])
        c.vline(lx + 3, 20, 28, dw[0])
        c.vline(lx + 1, 21, 27, wd[4])
        c.hline(lx, lx + 3, 28, dw[0])

    # 2) Hand-Drawn Kokkuri-san Spirit Board Paper Sheet (x=13..35, y=8..16)
    # Subtle paper drop shadow on wood
    c.hline(14, 36, 16, dw[2])
    c.vline(36, 9, 16, dw[2])
    # Crisp aged cream/white washi paper sheet
    c.rect(13, 8, 35, 15, cr[5])
    c.hline(13, 34, 8, wh[6])
    c.vline(13, 8, 15, cr[6])
    c.hline(13, 35, 15, cr[4])

    # Hand-drawn Vermilion Red Torii Gate at top-center of sheet (x=21..27, y=9..11)
    c.hline(21, 27, 9, rd[3])   # Top kasagi crossbeam
    c.px(21, 9, rd[4])
    c.px(27, 9, rd[4])
    c.hline(22, 26, 10, rd[2])  # Lower nuki tie-beam
    c.vline(22, 9, 11, rd[3])   # Left torii pillar
    c.vline(26, 9, 11, rd[3])   # Right torii pillar
    # Flanking red "はい" (left) and "いいえ" (right) markings
    c.px(16, 10, rd[3])
    c.px(18, 10, rd[3])
    c.px(30, 10, rd[3])
    c.px(32, 10, rd[3])
    c.px(33, 10, rd[2])

    # Neat 50-on Hiragana ink character grid across lower half of sheet (x=15..33, y=12..14)
    for gx in range(15, 34, 2):
        c.px(gx, 12, ink[1])
        if gx % 4 != 1:
            c.px(gx, 13, kr[2])
        c.px(gx, 14, ink[2])

    # 3) Gleaming Copper 10-Yen Coin resting right below the Red Torii (x=23..25, y=11..12)
    c.px(23, 11, ak[6])
    c.px(24, 11, og[4])
    c.px(25, 11, og[3])
    c.px(23, 12, og[3])
    c.px(24, 12, ak[4])
    c.px(25, 12, dw[2])  # Coin cast shadow on paper

    # 4) Flickering Dripping White Candle on Iron Saucer at Top-Left Table Corner (x=8, y=2..11)
    draw_ritual_candle(c, 8, 11, shaft_h=5, wide=True, saucer=True, lean=1)

    # 5) Black Calligraphy Brush & Small Red-Marked Note on Right Table Edge (x=37..41)
    c.line(38, 10, 40, 14, dw[1])
    c.px(38, 10, kr[0])
    c.px(39, 12, cd[4])
    draw_ofuda_flat(c, 37, 14, w=4, h=2)

    c.save("jp-j17-kokkuri-board-t")


# ---------------------------------------------------------------------------
# 3. jp-j17-candle-pentagram (3x2 = 48x32, Class B)
# Ring of five dripping tall white ritual candles arranged around an antique
# bronze handbell and folded paper talisman.
# ---------------------------------------------------------------------------
def gen_candle_pentagram() -> None:
    c = PixelCanvas(48, 32)
    kr = P["kuro"]
    pv = P["pavement"]
    tm = P["tarmac"]
    st = P["steel"]
    yl = P["yellow"]
    sw = P["straw"]
    og = P["orange"]
    rd = P["red"]
    mp = P["maple"]
    wh = P["white"]
    cr = P["cream"]
    wd = P["wood"]

    # 1) Low 3/4 Foreshortened Dark Slate Ritual Circle Disc/Mat (cx=23.5, cy=19.0, rx=19.5, ry=8.8)
    # Ground shadow + 2px 3/4 stone slab thickness along front arc
    c.ellipse_fill(24.0, 20.8, 19.5, 8.8, kr[0])
    c.ellipse_fill(23.5, 19.8, 19.2, 8.6, pv[0])
    c.ellipse_fill(23.5, 18.8, 19.0, 8.4, tm[1])
    c.ellipse_ring(23.5, 18.8, 19.0, 8.4, 1.1, pv[2])
    # Subtle warm front rim edge highlight on 3/4 disc
    for rx_x in range(11, 37):
        if c.get(rx_x, 26)[3] == 255:
            c.px(rx_x, 26, pv[3])

    # 5 Foreshortened 3/4 Pentagon Candle Coordinates:
    # Back-Top, Upper-Left, Upper-Right, Front-Left, Front-Right
    pts = [
        (23, 12),  # 0: top
        (9, 17),   # 1: upper-left
        (38, 17),  # 2: upper-right
        (14, 25),  # 3: front-left
        (33, 25),  # 4: front-right
    ]

    # Crimson ritual cord (akaito) & pale ash star lines linking the 5 candle bases
    star_edges = [(0, 3), (3, 2), (2, 1), (1, 4), (4, 0)]
    for i, j in star_edges:
        c.line(pts[i][0], pts[i][1], pts[j][0], pts[j][1], mp[3])
    # Outer pentagon ash ring
    ring_edges = [(0, 2), (2, 4), (4, 3), (3, 1), (1, 0)]
    for i, j in ring_edges:
        c.line(pts[i][0], pts[i][1], pts[j][0], pts[j][1], pv[3])

    # 2) Back & Mid-row Dripping Tall White Ritual Candles (drawn back-to-front!)
    draw_ritual_candle(c, 23, 12, shaft_h=7, wide=True, saucer=True, lean=0)
    draw_ritual_candle(c, 9, 17, shaft_h=7, wide=True, saucer=True, lean=1)
    draw_ritual_candle(c, 38, 17, shaft_h=7, wide=True, saucer=True, lean=-1)

    # 3) Center Props: Folded Exorcism Paper Talisman + Antique Bronze Handbell (Kongorei)
    # Folded white-and-yellow paper talisman (x=24..31, y=17..21)
    c.rect(24, 18, 31, 21, kr[0])  # Contact shadow
    c.rect(24, 17, 30, 20, wh[5])
    c.hline(24, 29, 17, wh[6])
    c.rect(26, 17, 29, 20, yl[4])  # Yellow sealing band wrapped around folded ofuda
    c.px(27, 18, rd[3])
    c.px(28, 19, rd[4])
    c.hline(24, 30, 20, cr[3])

    # Antique Bronze Handbell (x=18..24, y=12..21)
    # Bell ground shadow
    c.hline(18, 24, 21, kr[0])
    # Flared bronze bell skirt with 3/4 elliptical base rim
    c.rect(19, 16, 23, 20, sw[2])
    c.hline(18, 24, 19, sw[3])
    c.hline(18, 24, 20, yl[3])
    c.vline(20, 16, 19, yl[4])
    c.vline(21, 16, 19, sw[4])
    c.vline(23, 16, 20, sw[1])
    c.hline(19, 23, 21, wd[1])
    # Bronze shoulder & sculpted vajra grip handle (y=12..15)
    c.hline(20, 22, 15, yl[3])
    c.vline(21, 12, 15, yl[4])
    c.px(21, 12, yl[5])
    c.px(20, 13, og[3])
    c.px(22, 13, sw[2])

    # 4) Foreground Left & Right Dripping Tall White Ritual Candles
    draw_ritual_candle(c, 14, 25, shaft_h=8, wide=True, saucer=True, lean=0)
    draw_ritual_candle(c, 33, 25, shaft_h=8, wide=True, saucer=True, lean=0)

    # Extra spilled melted ivory wax drops on slate mat near candle bases
    for wx, wy, wcol in [
        (11, 18, cr[4]), (17, 26, wh[5]), (30, 26, cr[4]), (36, 18, cr[3]),
    ]:
        c.px(wx, wy, wcol)

    c.save("jp-j17-candle-pentagram")


# ---------------------------------------------------------------------------
# 4. jp-j17-cursed-scroll-rk (3x2 = 48x32, Class B)
# Lacquered dark-wood stand unrolling an aged illustrated yokai-encyclopedia
# scroll beside sealed wooden scroll tubes.
# ---------------------------------------------------------------------------
def gen_cursed_scroll_rk() -> None:
    c = PixelCanvas(48, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    kr = P["kuro"]
    ink = P["ink"]
    nv = P["navy"]
    cr = P["cream"]
    sw = P["straw"]
    yl = P["yellow"]
    rd = P["red"]
    mp = P["maple"]

    # Ground contact shadows for display table (left) & scroll-tube rack (right)
    c.rect(5, 27, 32, 29, kr[1])
    c.hline(6, 31, 29, kr[0])
    c.rect(34, 27, 45, 29, kr[1])
    c.hline(35, 44, 29, kr[0])

    # 1) Lacquered Dark-Wood Display Stand / Low Lectern Table (x=3..31, y=9..28)
    # Deep 10px 3/4 rectangular lacquered wood top (y=9..18) + carved front apron (y=19..23)
    draw_box_34(
        c, 3, 31, y_top=9, top_depth=10, y_bot=23,
        ramp=dw, outline=dw[0], hi_idx=5, top_idx=3, front_idx=2, shade_idx=1
    )
    # Vermilion-lacquer inner trim line & brass corner hardware on front apron
    c.hline(5, 29, 10, mp[2])
    c.hline(4, 30, 18, wd[5])
    c.box(6, 20, 28, 22, mp[2])
    c.px(5, 20, yl[4])
    c.px(29, 20, yl[3])
    c.px(17, 21, yl[4])

    # Curved lacquered bracket legs (x=5..8 and x=26..29, y=23..28) + rear leg shadows
    c.rect(8, 23, 10, 26, dw[1])
    c.rect(24, 23, 26, 26, dw[1])
    for lx in (4, 27):
        c.rect(lx, 23, lx + 3, 28, dw[2])
        c.vline(lx, 23, 28, dw[0])
        c.vline(lx + 3, 23, 28, dw[0])
        c.vline(lx + 1, 24, 27, wd[4])
        c.hline(lx, lx + 3, 28, dw[0])

    # 2) Unrolled Aged Yokai-Encyclopedia Handscroll (Emakimono, x=5..29, y=9..17)
    # Left thick rolled scroll cylinder (x=5..8, y=9..17) with gold roller finials
    c.px(6, 8, yl[4])
    c.px(7, 8, yl[3])
    c.rect(5, 9, 8, 17, nv[2])
    c.vline(5, 9, 17, ink[0])
    c.vline(6, 10, 16, nv[4])
    c.vline(7, 10, 16, cr[4])  # Spiral paper layers visible along roll edge
    c.vline(8, 9, 17, dw[1])
    c.px(6, 18, yl[4])

    # Open aged yellowed washi parchment (x=9..26, y=10..16)
    c.rect(9, 10, 26, 16, cr[4])
    c.hline(9, 25, 10, cr[5])
    c.hline(9, 26, 16, sw[3])
    # Aged brown foxing spots
    c.px(10, 15, sw[3])
    c.px(20, 10, sw[4])

    # Eerie Illustrated Yokai Portrait on left side of open scroll (x=11..17, y=11..15):
    # Horned dark-ink & crimson Oni / Yokai silhouette with glowing yellow eye!
    c.px(12, 11, rd[4])  # Left horn
    c.px(16, 11, rd[4])  # Right horn
    c.rect(12, 12, 16, 15, ink[0])
    c.hline(13, 15, 12, rd[3])
    c.px(13, 13, yl[5])  # Glowing yokai eye
    c.px(15, 13, yl[5])
    c.hline(13, 15, 15, cr[5])  # Grinning teeth

    # Vertical brush calligraphy columns & red hanko stamp on right side (x=19..25, y=11..15)
    for cx_col in (19, 21, 23):
        for cy_row in (11, 12, 14, 15):
            if (cx_col + cy_row) % 3 != 0:
                c.px(cx_col, cy_row, ink[1])
    c.px(25, 14, rd[4])
    c.px(25, 15, rd[3])

    # Right partially rolled scroll cylinder + brass paperweight bar (x=27..29, y=10..16)
    c.vline(26, 11, 15, yl[4])  # Brass paperweight bar holding scroll open
    c.rect(27, 10, 29, 16, cr[3])
    c.vline(28, 10, 16, nv[2])
    c.vline(29, 10, 16, ink[0])
    c.px(28, 9, yl[3])
    c.px(28, 17, yl[3])

    # 3) Upright Wooden Box Rack Holding 3 Sealed Scroll Tubes (x=33..44, y=4..28)
    #First draw the 3 tall cylindrical sealed wooden/lacquered scroll tubes (y=4..18)
    # Tube A (back-left, x=34..37, y=4..17, aged cedar tube tied with red cord)
    c.rect(34, 5, 37, 17, cd[3])
    c.vline(34, 5, 17, wd[1])
    c.vline(35, 5, 17, cd[5])
    c.vline(37, 5, 17, dw[1])
    c.hline(35, 36, 4, cd[6])  # 3/4 rounded cap
    c.hline(34, 37, 5, cd[4])
    c.hline(34, 37, 9, rd[3])  # Crimson sealing cord

    # Tube B (back-right, x=39..43, y=6..18, dark black-lacquer tube with yellow ofuda seal)
    c.rect(39, 7, 43, 18, kr[2])
    c.vline(39, 7, 18, kr[0])
    c.vline(40, 7, 18, kr[4])
    c.vline(43, 7, 18, kr[0])
    c.hline(40, 42, 6, yl[4])  # Brass-capped seal lid
    c.hline(39, 43, 7, kr[3])
    draw_ofuda_vertical(c, 40, 9, h=6, bright=True)

    # Tube C (front-center, x=36..39, y=8..19, deep crimson tube with talisman wrap)
    c.rect(36, 9, 39, 19, mp[3])
    c.vline(36, 9, 19, mp[0])
    c.vline(37, 9, 19, rd[4])
    c.vline(39, 9, 19, mp[1])
    c.hline(37, 38, 8, cr[5])
    c.hline(36, 39, 12, yl[4])
    c.px(37, 13, yl[5])
    c.px(38, 13, rd[3])

    # Lower 3/4 Dark-Wood Scroll-Tube Bin/Stand enclosing the tube bases (x=33..44, y=15..28)
    # Rear rim of open bin at y=15
    c.hline(33, 44, 15, dw[0])
    # Front rim & vertical box body (y=18..28) so tubes clearly sit inside the 3/4 opening!
    c.vline(33, 15, 28, dw[0])
    c.vline(44, 15, 28, dw[0])
    c.hline(34, 43, 18, wd[5])  # Crisp front 3/4 bin rim highlight
    c.rect(34, 19, 43, 27, dw[3])
    c.hline(34, 43, 19, dw[1])
    c.vline(34, 20, 27, wd[3])
    c.vline(43, 19, 27, dw[1])
    c.hline(33, 44, 28, dw[0])
    # Yellow sealing talisman pasted on front of scroll-tube bin
    draw_ofuda_vertical(c, 37, 20, h=6, bright=True)

    c.save("jp-j17-cursed-scroll-rk")


# ---------------------------------------------------------------------------
# 5. jp-j17-spirit-box-chest (3x2 = 48x32, Class B)
# Heavy iron-bound black-lacquer Japanese heirloom chest bound with rusted
# steel chains, iron padlock and yellow sealing talismans.
# ---------------------------------------------------------------------------
def gen_spirit_box_chest() -> None:
    c = PixelCanvas(48, 32)
    kr = P["kuro"]
    ink = P["ink"]
    st = P["steel"]
    br = P["brick"]
    sl = P["soil"]
    yl = P["yellow"]
    rd = P["red"]
    dw = P["darkwood"]
    wd = P["wood"]

    # Ground contact shadow
    c.rect(7, 27, 44, 29, kr[1])
    c.hline(8, 43, 29, kr[0])
    c.vline(43, 18, 28, kr[1])

    # 1) Heavy Black-Lacquer Heirloom Chest Body (x=6..41, y=14..27) + Skid Feet
    c.rect(6, 14, 41, 26, kr[1])
    c.box(6, 14, 41, 27, kr[0])
    # Subtle lacquer sheen on left front & deep shade on right front
    c.vline(7, 16, 25, kr[2])
    c.vline(8, 16, 25, kr[2])
    c.vline(40, 15, 26, ink[0])
    # Heavy wooden/iron skid feet at bottom corners (x=6..11, x=36..41, y=27..28)
    c.rect(6, 27, 11, 28, st[1])
    c.hline(6, 11, 28, kr[0])
    c.rect(36, 27, 41, 28, st[1])
    c.hline(36, 41, 28, kr[0])

    # 2) Deep 9px 3/4 Overhanging Black-Lacquer Chest Lid (x=5..42, y=5..14)
    draw_box_34(
        c, 5, 42, y_top=5, top_depth=9, y_bot=15,
        ramp=kr, outline=kr[0], hi_idx=4, top_idx=2, front_idx=1, shade_idx=0
    )
    # Glossy black-lacquer diagonal reflection across top-left lid surface
    c.hline(7, 20, 7, kr[3])
    c.hline(7, 15, 8, kr[3])

    # 3) Heavy Darkened-Iron Corner Brackets & Structural Straps
    # Left & right corner iron bindings on lid and chest body
    for ix in (5, 40):
        c.rect(ix, 5, ix + 2, 14, st[2])
        c.vline(ix, 5, 14, st[0])
        c.px(ix + 1, 13, st[4])
    for ix in (6, 39):
        c.rect(ix, 15, ix + 2, 26, st[1])
        c.px(ix + 1, 18, st[3])
        c.px(ix + 1, 24, st[3])
    # Inner vertical iron chest bands (x=15..16 and x=31..32)
    for bx in (15, 31):
        c.rect(bx, 6, bx + 1, 13, st[2])
        c.px(bx, 13, st[4])
        c.rect(bx, 15, bx + 1, 26, st[1])

    # 4) Rusted Steel Chains Crisscrossing the 3/4 Lid & Front Body!
    # Alternating cold steel links (st[3..5]) and corroded rust links (br[3..4], sl[3])
    def draw_chain_line(x1: int, y1: int, x2: int, y2: int) -> None:
        dx = abs(x2 - x1)
        dy = -abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx + dy
        x, y = x1, y1
        step = 0
        while True:
            if step % 3 == 0:
                col = st[5]
            elif step % 3 == 1:
                col = br[4]  # Rusted iron link highlight
            else:
                col = st[3]
            c.px(x, y, col)
            c.px_under(x + 1, y, br[2] if step % 2 == 0 else st[2])
            c.px_under(x, y + 1, kr[0])
            if (x, y) == (x2, y2):
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy
            step += 1

    # Chains crossing diagonally across the 3/4 top lid
    draw_chain_line(11, 6, 23, 13)
    draw_chain_line(36, 6, 24, 13)
    draw_chain_line(11, 13, 19, 6)
    draw_chain_line(36, 13, 28, 6)
    # Vertical & diagonal chains wrapping tightly down front chest face into center lock
    draw_chain_line(11, 13, 22, 19)
    draw_chain_line(36, 13, 25, 19)
    draw_chain_line(19, 26, 22, 20)
    draw_chain_line(28, 26, 25, 20)
    # Side vertical chain loops
    for cy in range(6, 27):
        col = st[4] if cy % 2 == 0 else sl[3]
        c.px(11, cy, col)
        c.px(36, cy, st[3] if cy % 2 == 0 else br[3])

    # 5) Yellow Brush-Written Sealing Ofuda Talismans Plastered Over Lid Seam & Top!
    draw_ofuda_flat(c, 15, 8, w=5, h=3)
    draw_ofuda_flat(c, 28, 9, w=5, h=3)
    draw_ofuda_vertical(c, 13, 13, h=8, bright=True)
    draw_ofuda_vertical(c, 32, 13, h=7, bright=True)
    # Slightly peeling low talisman on lower-left front
    draw_ofuda_vertical(c, 17, 18, h=7, bright=False)

    # 6) Heavy Antique Iron & Brass Padlock Clamping Center Chains (x=21..26, y=15..23)
    # Steel U-shackle
    c.vline(22, 15, 17, st[4])
    c.vline(25, 15, 17, st[2])
    c.hline(22, 25, 15, st[5])
    # Heavy padlock body (x=21..26, y=17..23)
    c.rect(21, 17, 26, 23, st[2])
    c.box(21, 17, 26, 23, kr[0])
    c.hline(22, 25, 18, st[4])
    # Brass keyhole escutcheon plate & dark keyhole slot
    c.rect(23, 19, 24, 21, yl[3])
    c.px(23, 20, kr[0])
    c.px(23, 21, kr[0])

    c.save("jp-j17-spirit-box-chest")


# ---------------------------------------------------------------------------
# 6. jp-j17-exorcist-desk-j (4x2 = 64x32, Class B)
# Cluttered dark-wood occult researcher desk strewn with brush-painted ofuda,
# inkstone, spirit photos, brass compass and rosary beads. NO people.
# ---------------------------------------------------------------------------
def gen_exorcist_desk_j() -> None:
    c = PixelCanvas(64, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    kr = P["kuro"]
    ink = P["ink"]
    nv = P["navy"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    yl = P["yellow"]
    sw = P["straw"]
    rd = P["red"]

    # Ground contact shadows under left & right desk pedestals + rear legs
    c.rect(5, 27, 21, 29, kr[1])
    c.hline(6, 20, 29, kr[0])
    c.rect(43, 27, 60, 29, kr[1])
    c.hline(44, 59, 29, kr[0])
    c.hline(21, 43, 25, kr[1])

    # Open central kneehole recessed modesty panel & rear inner legs (x=20..43, y=16..25)
    c.rect(20, 16, 43, 21, dw[1])
    c.hline(20, 43, 21, dw[0])
    c.rect(20, 21, 22, 25, dw[1])
    c.rect(41, 21, 43, 25, dw[1])

    # 1) Wide Vintage Dark-Wood Occult Researcher Desk (x=3..60, y=5..28)
    # Left 3-drawer pedestal (x=5..19, y=16..28) & Right 3-drawer pedestal (x=44..58, y=16..28)
    for px1, px2 in ((5, 19), (44, 58)):
        c.rect(px1, 16, px2, 27, dw[3])
        c.box(px1, 16, px2, 28, dw[0])
        c.vline(px1 + 1, 17, 27, wd[3])
        c.vline(px2 - 1, 17, 27, dw[1])
        # Three horizontal drawer faces + antique brass pulls
        for dy in (17, 21, 24):
            c.hline(px1 + 2, px2 - 2, dy, dw[1])
            mid_x = (px1 + px2) // 2
            c.hline(mid_x - 1, mid_x + 1, dy + 1, yl[3])
            c.px(mid_x, dy + 1, yl[4])

    # Yellow sealing talisman locking the upper-right cursed specimen drawer!
    draw_ofuda_vertical(c, 47, 17, h=6, bright=True)

    # Deep 11px 3/4 Rectangular Dark-Wood Desktop (x=3..60, y=5..15)
    draw_box_34(
        c, 3, 60, y_top=5, top_depth=11, y_bot=16,
        ramp=dw, outline=dw[0], hi_idx=5, top_idx=4, front_idx=2, shade_idx=0
    )
    # Wood plank grain across desktop
    c.hline(5, 58, 8, dw[3])
    c.hline(5, 58, 11, dw[3])
    c.hline(4, 59, 15, wd[5])

    # 2) Cluttered Occult Researcher Props Strewn Across the 3/4 Desktop (NO people!):
    # (A) Far-left (x=6..11, y=6..10): Thread-bound indigo Japanese folklore tome
    c.rect(6, 6, 11, 10, nv[2])
    c.vline(6, 6, 10, wh[4])  # Traditional 4-hole thread binding spine
    c.px(6, 7, nv[1])
    c.px(6, 9, nv[1])
    c.hline(6, 11, 10, cr[4])  # Book page thickness at front edge

    # (B) Left-center (x=10..18, y=9..14): Two overlapping monochrome spirit photographs
    # Photo 1
    c.rect(10, 9, 14, 13, cw[5])
    c.rect(11, 10, 13, 12, kr[1])
    c.px(12, 10, cw[3])  # Eerie pale ghostly face blur inside photo!
    c.px(12, 11, cw[2])
    # Photo 2 (slightly angled/offset right)
    c.rect(14, 10, 18, 14, wh[5])
    c.rect(15, 11, 17, 13, kr[0])
    c.px(16, 11, cw[4])  # Pale apparition silhouette
    c.px(16, 12, kr[3])

    # (C) Center-left (x=20..27, y=7..13): Dark stone Suzuri inkstone with cinnabar red ink & brush
    c.rect(20, 8, 25, 13, kr[2])
    c.box(20, 8, 25, 13, kr[0])
    c.rect(21, 9, 24, 10, rd[3])  # Wet red cinnabar ink well
    c.px(22, 9, rd[4])
    # Bamboo calligraphy brush resting beside inkstone (x=26..27, y=7..13)
    c.vline(27, 7, 11, sw[4])
    c.px(27, 12, wh[5])
    c.px(27, 13, rd[3])  # Red-dipped brush tip

    # (D) Center (x=29..41, y=6..17): Freshly brush-painted yellow Ofuda talismans
    draw_ofuda_flat(c, 30, 7, w=6, h=3)
    draw_ofuda_flat(c, 31, 11, w=6, h=3)
    # One yellow ofuda slip overhanging the front desk edge!
    draw_ofuda_vertical(c, 38, 10, h=7, bright=True)

    # (E) Center-right (x=43..48, y=8..13): Round antique brass Onmyoji geomancy compass
    c.ellipse_fill(45.5, 10.5, 3.0, 2.3, yl[2])
    c.ellipse_fill(45.5, 10.3, 2.2, 1.6, cr[5])
    c.px(45, 10, rd[4])  # Red magnetic compass needle
    c.px(46, 10, rd[3])
    c.px(44, 9, yl[5])

    # (F) Right (x=50..58, y=2..14): Coiled dark-ebony Juzu rosary prayer beads + desk candle
    # Coiled wooden rosary bead ring (x=49..54, y=10..14) with crimson silk tassel
    beads = [
        (50, 11, dw[2]), (51, 10, wd[4]), (52, 10, dw[2]), (53, 11, wd[5]),
        (54, 12, dw[2]), (53, 13, wd[4]), (51, 13, dw[1]), (50, 12, wd[4]),
    ]
    for bx, by, bcol in beads:
        c.px(bx, by, bcol)
    c.px(52, 14, rd[4])  # Crimson juzu tassel
    c.px(53, 14, rd[3])

    # Small flickering brass desk candle at top-right corner (x=56, y=2..9)
    draw_ritual_candle(c, 56, 9, shaft_h=4, wide=False, saucer=True, lean=0)

    c.save("jp-j17-exorcist-desk-j")


# ---------------------------------------------------------------------------
# 7. jp-j17-fortune-booth-n (3x3 = 48x48, Class A)
# Unmanned eerie midnight Japanese street fortune-teller folding table draped
# in purple cloth with glowing paper lantern and bamboo divination sticks.
# NO people.
# ---------------------------------------------------------------------------
def gen_fortune_booth_n() -> None:
    c = PixelCanvas(48, 48)
    ink = P["ink"]
    rt = P["rooftile"]
    pk = P["pink"]
    br = P["brick"]
    nv = P["navy"]
    dw = P["darkwood"]
    wd = P["wood"]
    kr = P["kuro"]
    yl = P["yellow"]
    og = P["orange"]
    cr = P["cream"]
    wh = P["white"]
    sw = P["straw"]
    rd = P["red"]
    gl = P["glass"]

    # Ground contact shadow beneath folding street fortune table
    c.rect(7, 43, 43, 46, kr[1])
    c.hline(8, 42, 46, kr[0])
    c.vline(42, 34, 45, kr[1])

    # Folding dark-wood table legs peeking beneath the purple velvet skirt (y=41..45)
    for lx in (9, 36):
        c.rect(lx, 41, lx + 2, 45, dw[2])
        c.vline(lx, 41, 45, dw[0])
        c.px(lx + 1, 43, wd[3])
    c.rect(13, 41, 14, 43, dw[1])
    c.rect(33, 41, 34, 43, dw[1])

    # 1) Draped Deep-Purple Velvet Street Diviner's Table (Class A, x=6..41, y=19..41)
    # 9px deep 3/4 rectangular purple tabletop (y=19..27)
    c.rect(6, 19, 41, 27, rt[1])  # Rich mystic plum-purple (#562945)
    c.hline(6, 41, 19, ink[0])
    c.vline(6, 19, 41, ink[0])
    c.vline(41, 19, 41, ink[0])
    # Warm lantern light spill illuminating left half of 3/4 purple tabletop!
    c.rect(7, 20, 22, 26, pk[1])
    c.rect(8, 20, 17, 24, pk[2])
    # Crisp 1px front tabletop cloth lip highlight (y=27) & eave fold shadow (y=28)
    c.hline(7, 24, 27, pk[3])
    c.hline(25, 40, 27, pk[1])
    c.hline(7, 40, 28, ink[1])

    # Front pleated purple velvet skirt (x=7..40, y=29..41)
    c.rect(7, 29, 40, 40, ink[2])
    # Vertical draped fabric folds across front cloth
    for fx in range(8, 40, 4):
        c.vline(fx, 29, 40, rt[1])
        c.vline(fx + 1, 30, 39, pk[1] if fx < 22 else ink[2])
        c.vline(fx + 3, 29, 40, ink[0])
    # Gold brocade fringe & trim along bottom hem (y=40..41)
    c.hline(7, 40, 40, yl[3])
    for gx in range(7, 41, 2):
        c.px(gx, 41, yl[4])
        c.px(gx + 1, 41, br[0])

    # Gold-embroidered Eight-Trigram (Hakke) / Star Divination Emblem on front purple drape (x=19..28, y=30..38)
    c.box(20, 31, 27, 37, yl[2])
    c.px(20, 31, ink[2])
    c.px(27, 31, ink[2])
    c.px(20, 37, ink[2])
    c.px(27, 37, ink[2])
    c.hline(22, 25, 30, yl[4])
    c.hline(22, 25, 38, yl[3])
    c.vline(19, 33, 35, yl[4])
    c.vline(28, 33, 35, yl[3])
    # Inner mystic star emblem
    c.px(23, 34, yl[5])
    c.px(24, 34, yl[5])
    c.px(23, 32, yl[4])
    c.px(24, 36, yl[4])
    c.px(21, 34, yl[4])
    c.px(26, 34, yl[3])

    # 2) Slender Dark-Wood Lantern Stand & Glowing Paper Chochin Lantern (x=8..18, y=3..23)
    # Vertical wooden hanger post mounted to left-rear of table
    c.rect(8, 3, 9, 22, dw[3])
    c.vline(8, 3, 22, dw[0])
    c.hline(8, 15, 3, wd[4])
    c.hline(8, 15, 4, dw[1])
    c.px(14, 5, kr[1])  # Lantern hook

    # Glowing Midnight Fortune-Teller Paper Lantern (Chochin, x=10..18, y=6..18)
    # 3/4 dark-lacquer top cap (x=12..16, y=6..7) & bottom cap (x=12..16, y=17..18)
    c.hline(12, 16, 6, kr[2])
    c.hline(11, 17, 7, kr[0])
    # Warm glowing paper cylinder body (x=10..18, y=8..16)
    c.rect(10, 8, 18, 16, yl[4])
    c.rect(11, 8, 17, 16, yl[5])
    c.rect(12, 9, 16, 15, cr[6])
    # Warm orange lantern ribs & shading on right side
    c.vline(10, 9, 15, og[3])
    c.vline(18, 9, 15, og[2])
    c.hline(11, 17, 10, og[4])
    c.hline(11, 17, 14, og[4])
    # Bold dark brush kanji ("占" divination motif) + red hanko seal on lantern front!
    c.vline(14, 9, 12, ink[0])
    c.hline(14, 16, 10, ink[0])
    c.box(13, 12, 15, 15, ink[0])
    c.px(14, 13, cr[6])
    c.px(14, 14, cr[6])
    c.px(16, 14, rd[3])
    # Bottom cap & small red tassel
    c.hline(11, 17, 17, kr[0])
    c.hline(12, 16, 18, kr[1])
    c.px(14, 19, rd[4])

    # 3) Unmanned Divination Props on the 3/4 Purple Tabletop (x=18..39, y=12..26):
    # (A) Bamboo Divination Sticks (Zeichiku) fanning from dark bamboo cylinder (x=22..27, y=12..23)
    # Thin bamboo sticks fanning upward (y=12..17)
    stick_lines = [
        (23, 17, 21, 13, sw[4]),
        (24, 17, 23, 12, cr[5]),
        (24, 17, 25, 12, sw[5]),
        (25, 17, 26, 13, cr[4]),
        (26, 17, 28, 13, sw[3]),
    ]
    for x1, y1, x2, y2, scol in stick_lines:
        c.line(x1, y1, x2, y2, scol)
    c.px(23, 12, rd[4])  # Red-tipped master fortune stick
    c.px(25, 12, rd[3])
    # Cylindrical dark-wood/bamboo stick holder cup (x=22..27, y=17..23)
    c.rect(22, 17, 27, 23, dw[3])
    c.vline(22, 17, 23, dw[0])
    c.vline(27, 17, 23, dw[0])
    c.vline(23, 18, 22, wd[4])
    c.hline(23, 26, 17, wd[5])
    c.hline(22, 27, 20, yl[3])  # Brass band
    c.hline(23, 26, 23, dw[0])

    # (B) Open yellowed divination almanac chart on right (x=29..38, y=20..25)
    c.rect(29, 20, 38, 25, cr[5])
    c.vline(33, 20, 25, cr[3])  # Center book crease
    c.hline(29, 38, 25, sw[2])
    c.px(30, 22, ink[1])
    c.px(31, 23, rd[3])
    c.px(35, 21, ink[1])
    c.px(36, 23, ink[1])

    # (C) Eerie blue-glass scrying crystal ball on brass ring at right-rear (x=33..37, y=15..19)
    c.hline(34, 36, 19, yl[3])
    c.ellipse_fill(35.0, 17.0, 2.2, 2.0, gl[2])
    c.px(34, 16, gl[6])
    c.px(35, 16, gl[5])
    c.px(35, 17, gl[4])

    # (D) Sangi wooden divination rods at front-left (x=17..20, y=22..25)
    c.hline(17, 20, 23, rd[3])
    c.hline(17, 20, 25, kr[1])

    c.save("jp-j17-fortune-booth-n")


# ---------------------------------------------------------------------------
# 8. jp-j17-shaman-drum-std (3x2 = 48x32, Class B)
# Aged crimson-and-wood ritual shrine drum mounted on a stand beside a tiered
# brass kagura exorcism bell with red ribbons.
# ---------------------------------------------------------------------------
def gen_shaman_drum_std() -> None:
    c = PixelCanvas(48, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    kr = P["kuro"]
    ink = P["ink"]
    rd = P["red"]
    mp = P["maple"]
    cr = P["cream"]
    kn = P["kinari"]
    yl = P["yellow"]
    og = P["orange"]
    wh = P["white"]

    # Ground contact shadows for shrine drum stand (left) & kagura bell table (right)
    c.rect(5, 27, 29, 29, kr[1])
    c.hline(6, 28, 29, kr[0])
    c.rect(31, 27, 45, 29, kr[1])
    c.hline(32, 44, 29, kr[0])

    # 1) Ornate Dark-Wood Ritual Drum Stand Base (x=5..28, y=17..28)
    # Rear cross-legs (higher & darker for 3/4 depth)
    c.rect(8, 21, 25, 23, dw[1])
    c.rect(8, 17, 10, 25, dw[1])
    c.rect(23, 17, 25, 25, dw[1])
    # Front sturdy cradle posts & base skids (x=6..9 and x=24..27, y=16..28)
    c.rect(6, 25, 27, 27, dw[3])
    c.box(6, 25, 27, 28, dw[0])
    for px_x in (6, 24):
        c.rect(px_x, 18, px_x + 3, 28, dw[3])
        c.vline(px_x, 18, 28, dw[0])
        c.vline(px_x + 3, 18, 28, dw[0])
        c.vline(px_x + 1, 19, 27, wd[4])
        c.hline(px_x + 1, px_x + 2, 27, yl[3])  # Brass foot fittings
    # Pair of pale hinoki wooden bachi drumsticks resting on lower stand crossbar (x=11..22, y=25..26)
    c.hline(11, 22, 25, cr[5])
    c.hline(12, 23, 26, cd[5])

    # 2) Aged Crimson-and-Wood Barrel Shrine Drum (Miya-Daiko, x=6..27, y=3..22)
    # 3/4 view: Deep curved crimson-lacquered wooden barrel body extending right-rear (x=13..27, y=4..21)
    for dy in range(4, 22):
        # Barrel bulge profile along y
        bulge = int(round(1.6 * math.sin(((dy - 4) / 17.0) * math.pi)))
        x_right = 25 + bulge
        if 5 <= dy <= 20:
            # Cylindrical top-to-bottom crimson lacquer lighting
            if dy <= 7:
                col = rd[3]
            elif dy <= 11:
                col = mp[4]
            elif dy <= 16:
                col = mp[3]
            else:
                col = mp[1]
            c.hline(13, x_right, dy, col)
            c.px(x_right, dy, mp[0])
    c.hline(14, 24, 4, mp[0])
    c.hline(14, 24, 21, mp[0])
    # Aged wood-grain rib lines & brass side hoisting ring (kan) on drum barrel
    c.hline(17, 25, 7, rd[4])
    c.hline(18, 26, 13, mp[2])
    c.box(21, 11, 23, 14, yl[3])
    c.px(22, 12, mp[1])
    # Rear dark iron tack row near right drumhead edge
    for ty in range(6, 20, 2):
        c.px(24, ty, kr[0])

    # Front-Left 3/4 Elliptical Rawhide Drumhead Face (cx=12.5, cy=12.5, rx=6.0, ry=8.5)
    c.ellipse_fill(12.5, 12.5, 6.2, 8.6, dw[0])
    c.ellipse_fill(12.5, 12.5, 5.3, 7.6, cr[5])
    # Subtle warm aged parchment shading on lower-right of drumhead
    c.ellipse_fill(13.2, 13.5, 4.0, 5.8, kn[4])
    c.ellipse_fill(12.0, 11.5, 3.6, 5.2, cr[5])
    # Ring of black iron byou tack studs around drumhead rim
    tack_coords = [
        (12, 5), (15, 6), (17, 9), (17, 12), (17, 15), (15, 18),
        (12, 19), (9, 18), (8, 15), (8, 12), (8, 9), (9, 6),
    ]
    for tx, ty in tack_coords:
        c.px(tx, ty, kr[1])

    # Classic Crimson & Sumi-Ink Mitsudomoe Crest painted on drumhead center (cx=12, cy=12)
    c.px(12, 10, rd[3])
    c.px(13, 10, rd[2])
    c.px(14, 12, ink[1])
    c.px(14, 13, rd[3])
    c.px(11, 13, rd[3])
    c.px(11, 14, ink[1])
    c.px(12, 12, cr[6])

    # 3) Small Dark-Wood Ritual Offering Stand on Right (x=31..44, y=17..28)
    # 5px deep 3/4 top plane (y=17..21) + vermilion-trimmed apron & legs (y=22..28)
    draw_box_34(
        c, 31, 44, y_top=17, top_depth=5, y_bot=24,
        ramp=dw, outline=dw[0], hi_idx=5, top_idx=4, front_idx=2, shade_idx=1
    )
    c.hline(32, 43, 21, wd[5])
    # Stand legs (x=32..34 and x=41..43, y=24..28)
    for lx in (32, 41):
        c.rect(lx, 24, lx + 2, 28, dw[2])
        c.vline(lx, 24, 28, dw[0])
        c.vline(lx + 2, 24, 28, dw[0])
        c.hline(lx, lx + 2, 28, dw[0])

    # 4) Tiered Brass Kagura-Suzu Exorcism Bell Tree with Red Ribbons (x=34..42, y=9..27)
    # Red-lacquered grip handle resting diagonally on stand top (x=35..38, y=17..19)
    c.line(35, 19, 37, 15, rd[3])
    c.px(35, 19, yl[4])
    # Central brass spire & 3 tiers of golden kagura bells (15-bell cluster silhouette, y=9..16)
    c.vline(37, 9, 16, yl[3])
    c.px(37, 9, yl[5])
    bell_clusters = [
        # Top tier (3 bells)
        (36, 11, yl[5]), (37, 10, wh[6]), (38, 11, yl[4]),
        # Middle tier (5 bells)
        (35, 13, yl[5]), (36, 13, og[4]), (37, 12, yl[5]), (38, 13, yl[4]), (39, 13, yl[3]),
        # Lower tier (7 bells)
        (34, 15, yl[5]), (35, 15, wh[6]), (36, 15, yl[4]), (37, 14, og[4]),
        (38, 15, yl[5]), (39, 15, yl[3]), (40, 15, yl[2]),
    ]
    for bx, by, bcol in bell_clusters:
        c.px(bx, by, bcol)
        c.px_under(bx, by + 1, yl[1])

    # Flowing Crimson & White Silk Exorcism Ribbons draping over front of stand (x=34..41, y=18..26)
    c.line(35, 19, 34, 25, rd[4])
    c.line(36, 19, 36, 26, rd[3])
    c.line(37, 19, 39, 25, mp[3])
    c.line(36, 20, 38, 24, cr[5])  # White silk accent streamer
    c.px(34, 26, rd[2])
    c.px(39, 26, rd[3])

    c.save("jp-j17-shaman-drum-std")


# ---------------------------------------------------------------------------
# 9. jp-j17-cursed-mask-wall (3x2 = 48x32, Class A)
# Shadowed dark-timber Japanese gallery wall hung with eerie Hannya demon,
# white Kitsune fox and pale Noh theatre masks.
# ---------------------------------------------------------------------------
def gen_cursed_mask_wall() -> None:
    c = PixelCanvas(48, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    kr = P["kuro"]
    ink = P["ink"]
    rd = P["red"]
    mp = P["maple"]
    ak = P["aka"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    kn = P["kinari"]
    yl = P["yellow"]

    # Ground contact shadow
    c.rect(4, 28, 45, 30, kr[1])
    c.hline(5, 44, 30, kr[0])
    c.vline(45, 10, 29, kr[1])

    # 1) Thick 3/4 Dark-Timber Japanese Gallery Wall Structure (x=3..44, y=2..28)
    # Deep 5px 3/4 horizontal timber top beam/cap (y=2..6) + cornice shadow + wall body
    draw_box_34(
        c, 3, 44, y_top=2, top_depth=5, y_bot=25,
        ramp=dw, outline=dw[0], hi_idx=5, top_idx=4, front_idx=2, shade_idx=1
    )
    # Wood plank seams & grain across the 5px 3/4 top cap
    c.hline(5, 22, 3, wd[4])
    c.hline(25, 42, 4, wd[3])
    c.vline(17, 3, 5, dw[2])
    c.vline(30, 3, 5, dw[2])
    c.hline(4, 43, 6, wd[5])  # Crisp 1px front beam edge highlight
    c.hline(4, 43, 7, dw[0])  # Deep overhanging cornice shadow

    # Protruding 3/4 stepped timber base sill / plinth at bottom of wall (x=3..44, y=25..28)
    draw_box_34(
        c, 3, 44, y_top=25, top_depth=2, y_bot=28,
        ramp=dw, outline=dw[0], hi_idx=5, top_idx=4, front_idx=2, shade_idx=1
    )

    # Three Deeply Shadowed Gallery Wall Niches / Bays (y=8..24) divided by dark timber pillars
    bays = [(6, 16), (19, 29), (32, 41)]
    for bx1, bx2 in bays:
        c.rect(bx1, 8, bx2, 24, ink[0])
        c.hline(bx1, bx2, 8, dw[0])
        # Subtle dark vertical cedar backing slats inside niche
        for sx in range(bx1 + 2, bx2, 3):
            c.vline(sx, 9, 24, dw[1])
        c.hline(bx1, bx2, 24, dw[2])

    # Vertical timber divider posts between bays (x=17..18 and x=30..31)
    for px_x in (17, 30):
        c.rect(px_x, 7, px_x + 1, 24, dw[3])
        c.vline(px_x, 8, 24, wd[3])

    # 2) Bay 1 (Left, x=7..15, y=9..22): Horned Crimson HANNYA Demon Mask
    # Braided crimson hanging cord & cast shadow
    c.px(11, 9, mp[3])
    c.rect(8, 12, 15, 22, kr[0])
    # Twin sharp curved ivory demon horns rising from temples (x=8, 14, y=9..12)
    c.vline(8, 10, 12, cr[5])
    c.px(7, 9, wh[6])
    c.vline(14, 10, 12, cr[4])
    c.px(15, 9, cr[5])
    # Sculpted crimson Hannya brow, cheekbones & jaw (x=8..14, y=12..21)
    c.rect(8, 12, 14, 19, rd[3])
    c.hline(9, 13, 12, rd[4])
    c.hline(9, 13, 20, rd[2])
    c.hline(10, 12, 21, mp[2])
    c.vline(8, 13, 18, ak[5])  # Top-left cheek highlight
    c.vline(14, 13, 19, mp[1])
    # Sunken hollow dark eyes with eerie golden demon glints
    c.px(9, 14, kr[0])
    c.px(10, 14, yl[5])
    c.px(12, 14, yl[4])
    c.px(13, 14, kr[0])
    # Fierce nose ridge & wide fanged grinning mouth (y=17..19)
    c.px(11, 16, ak[5])
    c.hline(9, 13, 18, kr[0])
    c.px(9, 17, wh[6])   # Left upper fang
    c.px(13, 17, wh[5])  # Right upper fang
    c.px(10, 19, wh[5])
    c.px(12, 19, cr[4])

    # 3) Bay 2 (Center, x=20..28, y=9..22): Eerie White KITSUNE Fox Mask
    c.px(24, 9, rd[3])
    c.rect(21, 12, 28, 22, kr[0])
    # Pointed white fox ears with vermilion inner ear markings (y=10..12)
    c.px(20, 10, wh[6])
    c.px(20, 11, wh[5])
    c.px(21, 11, rd[4])
    c.px(28, 10, wh[5])
    c.px(28, 11, cw[4])
    c.px(27, 11, rd[3])
    # Tapered white fox face & narrow snout (y=12..21)
    c.rect(21, 12, 27, 17, wh[5])
    c.hline(21, 26, 12, wh[6])
    c.vline(21, 12, 17, wh[6])
    c.vline(27, 12, 17, cw[3])
    c.rect(22, 18, 26, 19, wh[4])
    c.hline(23, 25, 20, wh[5])
    c.px(24, 21, kr[0])  # Black fox nose tip!
    # Slitted dark fox eyes + crimson kitsune eye/cheek whisker markings
    c.px(22, 14, rd[4])
    c.px(22, 15, kr[0])
    c.px(23, 15, kr[0])
    c.px(26, 14, rd[3])
    c.px(25, 15, kr[0])
    c.px(26, 15, kr[0])
    # Vermilion cheek whisker strokes & forehead flame mark
    c.px(24, 13, rd[4])
    c.px(21, 17, rd[3])
    c.px(22, 18, rd[3])
    c.px(27, 17, rd[3])
    c.px(26, 18, rd[2])

    # 4) Bay 3 (Right, x=33..40, y=10..22): Pale Porcelain NOH Theatre Mask (Ko-omote)
    c.px(36, 9, mp[3])
    c.rect(34, 12, 40, 22, kr[0])
    # Smooth uncanny pale porcelain oval face (x=33..39, y=10..21)
    c.rect(34, 10, 38, 20, kn[5])
    c.vline(33, 12, 18, wh[5])
    c.vline(39, 12, 18, kn[3])
    c.hline(35, 37, 21, kn[4])
    # Black parted Noh hair tresses framing forehead (y=10..13)
    c.hline(34, 38, 10, kr[0])
    c.px(33, 11, kr[0])
    c.px(34, 11, kr[1])
    c.px(38, 11, kr[1])
    c.px(39, 11, kr[0])
    c.px(33, 12, kr[0])
    c.px(39, 12, kr[0])
    # High smudged Hikimayu moth-eyebrows (y=12)
    c.px(35, 12, kr[3])
    c.px(37, 12, kr[3])
    # Pitch-dark hollow eye slits (y=15) & eerie hairline crack down right cheek!
    c.px(34, 15, kr[0])
    c.px(35, 15, kr[0])
    c.px(37, 15, kr[0])
    c.px(38, 15, kr[0])
    c.vline(38, 16, 18, kr[2])  # Eerie crack line below right eye
    # Tiny darkened crimson Noh lips (ohaguro shadow, y=19)
    c.px(36, 19, mp[1])
    c.px(35, 19, rd[2])

    c.save("jp-j17-cursed-mask-wall")


# ---------------------------------------------------------------------------
# 10. jp-j17-summon-chalk-dc (3x2 = 48x32, Class C)
# Walkable ground decal of an eerie pale chalk and ash geometric Japanese
# Seiman pentagram ritual circle on dark floor.
# ---------------------------------------------------------------------------
def gen_summon_chalk_dc() -> None:
    c = PixelCanvas(48, 32)
    tm = P["tarmac"]
    ap = P["asphalt"]
    pv = P["pavement"]
    cw = P["coolwhite"]
    wh = P["white"]
    st = P["stone"]
    mp = P["maple"]
    rd = P["red"]

    cx, cy = 23.5, 16.0
    rx_outer, ry_outer = 18.5, 10.8
    rx_inner, ry_inner = 14.6, 8.5

    # 1) Organic Scattered Dark Soot & Charred Ritual Ash Bed (Walkable Decal — NO square frame!)
    for y in range(3, 29):
        for x in range(3, 45):
            nx = (x - cx) / (rx_outer + 1.8)
            ny = (y - cy) / (ry_outer + 1.4)
            d = math.sqrt(nx * nx + ny * ny)
            # Deterministic organic edge wobble so ash perimeter looks naturally swept
            wobble = 0.06 * math.sin(x * 1.7 + y * 0.9) + 0.05 * math.cos(x * 0.8 - y * 1.5)
            if 0.66 <= d + wobble <= 1.02:
                c.px(x, y, ap[1] if (x + y) % 3 == 0 else tm[0])
            elif d + wobble < 0.66 and (x * 7 + y * 11) % 5 != 0:
                c.px(x, y, tm[0] if (x + y) % 2 == 0 else ap[2])

    # Scattered outer ash & chalk dust flecks around floor
    ash_flecks = [
        (3, 15, tm[1]), (4, 19, pv[2]), (6, 9, tm[2]), (9, 6, pv[3]),
        (39, 6, tm[2]), (42, 10, pv[2]), (44, 16, tm[1]), (41, 23, pv[3]),
        (10, 26, pv[2]), (36, 26, tm[2]), (23, 3, pv[3]), (24, 28, pv[2]),
    ]
    for ax, ay, acol in ash_flecks:
        c.px(ax, ay, acol)

    # 2) Double Concentric 3/4 Elliptical Pale Chalk & Bone-Ash Rings
    # Soft powdery chalk halo first, then crisp pale chalk core ring
    c.ellipse_ring(cx, cy, rx_outer + 0.4, ry_outer + 0.3, 1.3, pv[3])
    c.ellipse_ring(cx, cy, rx_outer, ry_outer, 0.95, cw[3])
    c.ellipse_ring(cx, cy, rx_inner, ry_inner, 0.95, cw[2])

    # Crisp brighter chalk highlights along top-left & bottom arcs of outer ring
    for deg in range(0, 360, 4):
        rad = math.radians(deg)
        ox = int(round(cx + rx_outer * math.cos(rad)))
        oy = int(round(cy + ry_outer * math.sin(rad)))
        if deg % 16 != 0:  # Tiny natural hand-drawn chalk texture breaks
            c.px(ox, oy, wh[4] if (deg % 24 < 12) else cw[4])
        ix = int(round(cx + rx_inner * math.cos(rad)))
        iy = int(round(cy + ry_inner * math.sin(rad)))
        if deg % 20 != 4:
            c.px(ix, iy, cw[4] if (deg % 16 < 8) else st[4])

    # 8 Onmyoji Hakke / Bonji directional chalk rune ticks in annular band between rings
    for deg in (0, 45, 90, 135, 180, 225, 270, 315):
        rad = math.radians(deg)
        mx = int(round(cx + 16.6 * math.cos(rad)))
        my = int(round(cy + 9.6 * math.sin(rad)))
        c.px(mx, my, wh[5] if deg % 90 == 0 else cw[3])

    # 3) Foreshortened 5-Pointed Abe-no-Seimei (Seiman) Continuous Chalk Pentagram!
    star_vertices: list[tuple[int, int]] = []
    for k in range(5):
        angle = math.radians(-90 + k * 72)
        vx = int(round(cx + (rx_inner - 0.4) * math.cos(angle)))
        vy = int(round(cy + (ry_inner - 0.3) * math.sin(angle)))
        star_vertices.append((vx, vy))

    # Dusty chalk under-stroke + crisp bone-white 1-stroke Seiman star lines
    star_order = [(0, 2), (2, 4), (4, 1), (1, 3), (3, 0)]
    for i, j in star_order:
        x1, y1 = star_vertices[i]
        x2, y2 = star_vertices[j]
        c.line(x1, y1 + 1, x2, y2 + 1, pv[2])
    for i, j in star_order:
        x1, y1 = star_vertices[i]
        x2, y2 = star_vertices[j]
        c.line(x1, y1, x2, y2, wh[4])

    # Bright chalk vertex nodes & subtle dried cinnabar-red occult seal dots
    for vx, vy in star_vertices:
        c.px(vx, vy, wh[6])
    # Central Onmyoji Yin-Yang / Eye ward sigil inside inner pentagon (cx=23..24, cy=16)
    c.px(23, 16, wh[5])
    c.px(24, 16, mp[4])
    c.px(23, 15, cw[3])
    c.px(24, 17, rd[2])

    # Powdery spilled white chalk crumbs at bottom-left & top-right
    c.px(7, 21, wh[5])
    c.px(8, 22, cw[3])
    c.px(40, 11, wh[4])

    c.save("jp-j17-summon-chalk-dc")


# ---------------------------------------------------------------------------
# QA Sheet Builder (preview_4x.png) & Entrypoint
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j17-onmyoji-altar-w", 4, 3, "A"),
    ("jp-j17-kokkuri-board-t", 3, 2, "B"),
    ("jp-j17-candle-pentagram", 3, 2, "B"),
    ("jp-j17-cursed-scroll-rk", 3, 2, "B"),
    ("jp-j17-spirit-box-chest", 3, 2, "B"),
    ("jp-j17-exorcist-desk-j", 4, 2, "B"),
    ("jp-j17-fortune-booth-n", 3, 3, "A"),
    ("jp-j17-shaman-drum-std", 3, 2, "B"),
    ("jp-j17-cursed-mask-wall", 3, 2, "A"),
    ("jp-j17-summon-chalk-dc", 3, 2, "C"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 340
    cell_h = 280
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 33, 41, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 13),
        "J17 Japanese Horror, Grave & Occult - Batch j17_b03 Onmyoji, Exorcism, Kokkuri, Divination & Masks (4x QA + 1x | fable-city.json)",
        fill=(238, 242, 246, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = header_h + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 14 + (196 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (68, 76, 88, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (58, 66, 78, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(92, 104, 118, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(92, 104, 118, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 144, 158, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 112, 124, 255))

        short_label = name.replace("jp-j17-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_onmyoji_altar_w()
    gen_kokkuri_board_t()
    gen_candle_pentagram()
    gen_cursed_scroll_rk()
    gen_spirit_box_chest()
    gen_exorcist_desk_j()
    gen_fortune_booth_n()
    gen_shaman_drum_std()
    gen_cursed_mask_wall()
    gen_summon_chalk_dc()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
