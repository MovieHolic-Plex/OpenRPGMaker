#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pure Pixel Generator for J17 Japanese Horror, Grave & Occult — Batch j17_b08
(요괴·민속·백귀야행·수호신 석상 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Hard Constraints:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people
  - True 3/4 top-down orthographic perspective matching Fable City / Beodeul-hang style:
    deep 3/4 roof/beam/pedestal top planes on Class A shrines, statues, lantern, stone arch,
    eaves, belfry, and attic beams; Class B rain-hooded riverside warning sign + pond offering stones;
    foreshortened walkable Class C creeping curse-ink ground decal.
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

    def px_if_empty(self, x: int, y: int, c: RGBA) -> None:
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
    front_idx: int = 2,
    shade_idx: int = 1,
) -> None:
    """True 3/4 orthographic block: horizontal top plane + 1px front lip + eave shadow + vertical front face."""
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


def draw_moss_tuft(c: PixelCanvas, cx: int, cy: int, size: int = 2, drape: int = 0) -> None:
    """Organic mountain moss & dark forest lichen tuft."""
    ms = P["moss"]
    fl = P["foliage"]
    c.px(cx, cy, ms[2])
    c.px(cx - 1, cy, ms[3])
    c.px(cx + 1, cy, fl[1])
    if size >= 2:
        c.px(cx, cy - 1, ms[4])
        c.px(cx - 1, cy + 1, fl[2])
        c.px(cx + 1, cy + 1, ms[1])
    if size >= 3:
        c.px(cx - 2, cy, ms[2])
        c.px(cx + 2, cy + 1, fl[1])
        c.px(cx, cy + 1, ms[3])
    for dy in range(1, drape + 1):
        c.px(cx, cy + 1 + dy, ms[2] if dy % 2 == 1 else fl[1])


# ---------------------------------------------------------------------------
# 1. jp-j17-tengu-shrine-st (3x3 = 48x48, Class A)
# Weathered mossy Japanese mountain stone shrine housing a bold crimson
# long-nosed Tengu mask and white feather fan.
# ---------------------------------------------------------------------------
def gen_tengu_shrine_st() -> None:
    c = PixelCanvas(48, 48)
    kr = P["kuro"]
    st = P["stone"]
    pv = P["pavement"]
    fg = P["flagstone"]
    kw = P["kawara"]
    rd = P["red"]
    mp = P["maple"]
    ak = P["aka"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    yl = P["yellow"]
    wd = P["wood"]
    dw = P["darkwood"]
    ink = P["ink"]

    # Ground contact shadow (down-right from top-left light)
    c.rect(7, 43, 43, 46, kr[0])
    c.hline(9, 44, 46, kr[1])

    # 1) Stepped Mountain Stone Plinth Base (x=6..41, y=35..45)
    # Lower rough granite step (3/4 top ledge y=40..41 + riser y=42..45)
    draw_box_34(
        c, 6, 41, y_top=40, top_depth=2, y_bot=45,
        ramp=pv, outline=kr[0], hi_idx=4, top_idx=3, front_idx=2, shade_idx=0
    )
    for jx in (14, 24, 33):
        c.vline(jx, 42, 44, pv[0])
        c.px(jx + 1, 42, pv[3])

    # Upper sanctuary altar dais (4px deep 3/4 stone terrace y=34..37 + carved front y=38..41)
    draw_box_34(
        c, 8, 39, y_top=34, top_depth=4, y_bot=41,
        ramp=st, outline=kr[0], hi_idx=5, top_idx=4, front_idx=2, shade_idx=1
    )
    for jx in (17, 29):
        c.vline(jx, 38, 40, st[0])

    # 2) Hokora Stone Sanctuary Chamber Walls & Dark Niche (x=10..37, y=13..35)
    draw_box_34(
        c, 10, 37, y_top=13, top_depth=3, y_bot=35,
        ramp=st, outline=kr[0], hi_idx=4, top_idx=3, front_idx=2, shade_idx=1
    )
    # Thick left & right carved granite pillars (x=10..13 and x=34..37)
    c.rect(11, 14, 13, 34, st[3])
    c.vline(11, 15, 34, st[4])
    c.vline(13, 14, 34, st[1])
    c.rect(34, 14, 36, 34, st[2])
    c.vline(34, 14, 34, st[3])
    c.vline(36, 14, 34, st[1])
    # Stone mortar joints on pillars
    for py in (19, 25, 30):
        c.hline(11, 13, py, st[1])
        c.hline(34, 36, py, st[0])

    # Deep dark shrine interior niche (x=14..33, y=15..34)
    c.rect(14, 15, 33, 34, kr[0])
    c.rect(15, 16, 32, 31, kr[1])
    c.rect(16, 17, 31, 30, ink[0])
    # 3/4 receding interior stone floor sill inside niche (y=32..34)
    c.rect(14, 32, 33, 34, pv[1])
    c.hline(15, 32, 33, pv[2])
    c.hline(14, 33, 34, kr[0])

    # 3) Heavy Pitched Stone Hokora Roof (Class A 9px-deep 3/4 roof plane: y=3..12)
    # Stepped flare from ridge (x=10..37 at y=3..4) out to broad stone eaves (x=4..43 at y=10..12)
    # Stone ridge beam (munagi) with ornamental end finials (shibi/katsuogi)
    c.rect(10, 3, 37, 5, pv[3])
    c.box(10, 3, 37, 5, kr[0])
    c.hline(11, 28, 4, st[5])
    # Ornamental stone horn finials at ridge ends
    c.rect(9, 2, 11, 4, pv[4])
    c.box(9, 2, 11, 4, kr[0])
    c.px(10, 3, st[5])
    c.rect(36, 2, 38, 4, pv[2])
    c.box(36, 2, 38, 4, kr[0])

    # Broad 3/4 sloped granite roof slab (y=5..11)
    roof_rows = [
        (5, 8, 39, pv[3], st[4]),
        (6, 7, 40, pv[3], st[4]),
        (7, 6, 41, fg[3], st[3]),
        (8, 5, 42, pv[3], st[4]),
        (9, 4, 43, fg[2], pv[2]),
        (10, 4, 43, st[4], pv[3]),
    ]
    for ry, rx1, rx2, rbase, rlit in roof_rows:
        c.hline(rx1, rx2, ry, rbase)
        c.hline(rx1 + 1, (rx1 + rx2) // 2 + 2, ry, rlit)
        c.px(rx1, ry, kr[0])
        c.px(rx2, ry, kr[0])
    # Chiseled vertical roof stone slab ribs
    for rx in (13, 20, 27, 34):
        c.vline(rx, 6, 10, pv[1])
        c.vline(rx + 1, 6, 9, st[4] if rx < 28 else pv[3])
    # Thick front stone eave fascia & deep eave shadow (y=11..14)
    c.hline(4, 43, 11, st[5])
    c.px(4, 11, kr[0])
    c.px(43, 11, kr[0])
    c.hline(4, 43, 12, pv[1])
    c.px(4, 12, kr[0])
    c.px(43, 12, kr[0])
    c.hline(5, 42, 13, kr[0])
    # Small sacred hemp shimenawa rope & white shide paper zigzags under eave
    for sx in range(14, 34):
        c.px(sx, 14, cr[4] if sx % 2 == 0 else cr[2])
    for shx in (16, 23, 30):
        c.px(shx, 15, wh[5])
        c.px(shx + 1, 16, wh[4])
        c.px(shx, 17, cw[3])

    # 4) Bold Crimson Long-Nosed Tengu Mask mounted inside the shrine niche (x=15..26, y=17..30)
    # Dark wooden backing plaque
    c.rect(16, 18, 25, 30, dw[1])
    # Bold crimson face silhouette
    c.rect(16, 18, 25, 29, rd[2])
    c.rect(17, 18, 24, 28, rd[3])
    c.hline(17, 23, 18, rd[4])  # Brow highlight
    c.px(16, 18, mp[1])
    c.px(25, 18, mp[1])
    c.px(16, 29, mp[0])
    c.px(25, 29, mp[0])
    # Black Tokin (tiny Yamabushi hexagonal cap) perched atop Tengu forehead (x=19..22, y=16..17)
    c.rect(19, 16, 22, 17, kr[2])
    c.hline(19, 21, 16, kr[4])

    # Fierce furrowed white/silver eyebrows & glaring golden-yellow yokai eyes
    c.hline(16, 19, 20, wh[5])
    c.px(19, 21, cw[3])
    c.hline(22, 25, 20, wh[4])
    c.px(22, 21, cw[3])
    # Glaring golden eyes
    c.px(17, 21, yl[5])
    c.px(18, 21, yl[4])
    c.px(23, 21, yl[4])
    c.px(24, 21, yl[5])

    # Grimacing fierce white teeth & dark frown mouth (y=27..28)
    c.hline(18, 23, 27, mp[0])
    c.px(18, 28, wh[5])
    c.px(20, 28, wh[4])
    c.px(21, 28, wh[4])
    c.px(23, 28, wh[5])

    # Iconic Long Projecting 3/4 Crimson Tengu Nose! (projects forward & slightly down-right: x=20..25, y=22..26)
    # Cast shadow under nose onto right cheek
    c.rect(21, 25, 25, 26, mp[0])
    # 3/4 top ridge & tip of the long crimson nose
    c.rect(20, 22, 24, 24, rd[4])
    c.hline(20, 24, 22, rd[5])   # Lit top plane of nose
    c.px(25, 23, rd[4])          # Projecting rounded nose tip
    c.px(25, 24, rd[3])
    c.hline(20, 24, 24, rd[2])   # Underside of nose shaft

    # 5) White Feather Ha-Uchiwa (Tengu Feather Fan) beside mask on right of niche (x=26..32, y=20..32)
    # Multi-lobed white feather fan blades
    fan_pixels = [
        (28, 20, wh[6]), (29, 20, wh[5]), (31, 20, wh[5]),
        (27, 21, wh[6]), (28, 21, wh[5]), (29, 21, cw[4]), (30, 21, wh[6]), (31, 21, wh[4]),
        (27, 22, wh[5]), (28, 22, wh[6]), (29, 22, wh[5]), (30, 22, cw[4]), (31, 22, wh[5]), (32, 22, cw[3]),
        (26, 23, wh[5]), (27, 23, cw[4]), (28, 23, wh[6]), (29, 23, wh[5]), (30, 23, wh[4]), (31, 23, cw[3]),
        (27, 24, wh[4]), (28, 24, wh[5]), (29, 24, rd[3]), (30, 24, wh[5]), (31, 24, cw[3]),
        (27, 25, cw[3]), (28, 25, wh[4]), (29, 25, wh[5]), (30, 25, cw[3]),
        (28, 26, cw[2]), (29, 26, wh[4]),
    ]
    for fx, fy, fcol in fan_pixels:
        c.px(fx, fy, fcol)
    # Red lacquered fan handle resting on niche sill
    c.line(29, 27, 28, 31, ak[3])
    c.px(29, 27, yl[4])

    # Tiny ceramic sake offering cup on the front stone altar terrace (x=15..18, y=32..35)
    c.rect(15, 33, 18, 35, wh[4])
    c.hline(15, 18, 33, wh[6])
    c.hline(15, 18, 35, cw[1])

    # 6) Heavy Mountain Moss & Lichen Blanketing Roof & Stone Plinth
    for mx, my, msz, mdr in [
        (8, 6, 3, 3), (14, 4, 2, 2), (33, 5, 3, 3), (40, 9, 2, 3),
        (6, 11, 2, 2), (11, 22, 2, 2), (36, 27, 2, 2),
        (9, 35, 3, 2), (37, 35, 3, 3), (19, 40, 2, 1), (39, 41, 2, 1),
    ]:
        draw_moss_tuft(c, mx, my, size=msz, drape=mdr)

    c.save("jp-j17-tengu-shrine-st")


# ---------------------------------------------------------------------------
# 2. jp-j17-kappa-pond-sign (3x2 = 48x32, Class B)
# Vintage wooden riverside warning sign beside mossy pond rocks and a tiny
# ceramic saucer offering fresh green cucumbers.
# ---------------------------------------------------------------------------
def gen_kappa_pond_sign() -> None:
    c = PixelCanvas(48, 32)
    kr = P["kuro"]
    wd = P["wood"]
    dw = P["darkwood"]
    cd = P["cedar"]
    cr = P["cream"]
    st = P["stone"]
    fg = P["flagstone"]
    pv = P["pavement"]
    ms = P["moss"]
    fl = P["foliage"]
    gr = P["green"]
    lw = P["lawn"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    rd = P["red"]
    yl = P["yellow"]
    ink = P["ink"]

    # Ground contact shadows under signpost & pond boulders
    c.rect(5, 26, 26, 29, kr[0])
    c.ellipse_fill(35.0, 27.0, 10.5, 3.2, kr[0])
    c.hline(27, 44, 29, kr[1])

    # 1) Background Reeds / Riverside Grass Blades behind rocks & signpost
    for rx, ry_top, rcol in [
        (25, 11, fl[2]), (27, 9, fl[3]), (28, 12, ms[3]),
        (42, 11, fl[3]), (44, 13, fl[2]), (45, 15, ms[2]),
    ]:
        c.vline(rx, ry_top, 23, rcol)
        c.px(rx - 1, ry_top, ms[4] if rcol == fl[3] else fl[4])

    # 2) Vintage Wooden Riverside Warning Sign ("河童注意") on Left-Center (x=4..26, y=2..28)
    # Twin sturdy dark-wood vertical posts embedded in riverbank soil/stones (x=8..10 and x=20..22)
    for px0 in (8, 20):
        c.rect(px0, 7, px0 + 2, 27, dw[2])
        c.vline(px0, 7, 27, dw[0])
        c.vline(px0 + 1, 7, 26, wd[3])
        c.vline(px0 + 2, 7, 27, dw[0])
    # Small mossy river stones bracing the signpost feet
    c.ellipse_fill(9.5, 26.5, 3.5, 1.8, fg[2])
    c.hline(7, 11, 25, fg[4])
    c.ellipse_fill(21.5, 26.5, 3.2, 1.8, pv[2])
    c.hline(19, 23, 25, pv[4])

    # Class B Sloped Wooden Rain-Hood Roof Cap over Signboard (5px deep 3/4 wooden top: y=2..6)
    draw_box_34(
        c, 3, 27, y_top=2, top_depth=5, y_bot=8,
        ramp=wd, outline=dw[0], hi_idx=5, top_idx=4, front_idx=2, shade_idx=0
    )
    # Wooden shingle seam lines & weathered moss on roof cap
    for sx in (9, 15, 21):
        c.vline(sx, 3, 6, wd[2])
        c.vline(sx + 1, 3, 5, wd[5])
    draw_moss_tuft(c, 6, 3, size=2, drape=1)
    draw_moss_tuft(c, 24, 4, size=2, drape=1)

    # Weathered Aged Cedar Warning Signboard Panel (x=5..25, y=8..21, slim 1px Class B board edge)
    c.rect(5, 8, 25, 21, dw[0])
    c.rect(6, 9, 24, 20, cr[4])
    c.hline(6, 24, 9, cd[2])  # Eave shadow under rain hood
    c.vline(24, 9, 20, cd[3])
    # Subtle horizontal wood plank grain lines
    c.hline(6, 23, 13, cr[3])
    c.hline(6, 23, 17, cr[3])
    # Chipped dark notch on lower-left edge of old wooden board
    c.px(6, 18, cd[2])
    c.px(6, 19, dw[1])

    # Painted Vintage Folklore Warning Motif on Signboard:
    # Faded crimson warning border top & bottom + cute/eerie green Kappa head icon + dark ink kanji!
    c.hline(7, 23, 10, rd[3])
    c.hline(7, 23, 19, rd[2])
    # Green Kappa head icon on left of board (x=8..13, y=12..17): flat white head-dish + green face + yellow beak!
    c.hline(9, 12, 12, wh[6])     # Kappa's water-dish (sara) crown!
    c.px(8, 13, gr[2])
    c.px(13, 13, gr[2])
    c.rect(9, 13, 12, 16, gr[3])  # Green Kappa face
    c.px(9, 14, ink[0])           # Left eye
    c.px(12, 14, ink[0])          # Right eye
    c.hline(10, 11, 15, yl[4])    # Yellow Kappa beak!
    c.hline(8, 13, 17, fl[2])     # Green turtle shell shoulders
    # Bold vertical/grid Japanese brush warning kanji ("カッパ注意") on right of board (x=15..22, y=12..18)
    for kx, ky in [
        (16, 12), (17, 12), (16, 13), (17, 14), (15, 15),
        (16, 16), (17, 17), (16, 18),
        (20, 12), (21, 12), (20, 13), (21, 13), (19, 15), (20, 15), (21, 15),
        (20, 17), (19, 18), (21, 18),
    ]:
        c.px(kx, ky, ink[0])

    # 3) Mossy Pond Rocks & Flat Offering Stone on Right (x=25..45, y=14..28)
    # Rear mossy riverside boulder (x=26..36, y=14..24) with rounded 3/4 lit top plane
    c.ellipse_fill(31.0, 19.5, 5.5, 4.5, pv[0])
    c.ellipse_fill(31.0, 19.0, 4.8, 3.8, fg[2])
    c.ellipse_fill(30.5, 17.5, 3.8, 2.3, fg[4])
    c.hline(28, 32, 16, fg[5])
    draw_moss_tuft(c, 29, 16, size=3, drape=2)

    # Broad flat-topped foreground offering rock (x=28..45, y=19..28)
    # Clear 5px 3/4 flat rock top table (y=19..23) + wet dark front rock face (y=24..28)
    c.ellipse_fill(36.5, 24.5, 8.8, 4.2, kr[0])
    c.ellipse_fill(36.5, 23.8, 8.2, 3.7, pv[1])
    c.ellipse_fill(36.5, 22.0, 7.8, 2.9, st[3])
    c.ellipse_fill(36.0, 21.6, 6.8, 2.2, st[4])
    draw_moss_tuft(c, 30, 23, size=2, drape=1)
    draw_moss_tuft(c, 43, 22, size=2, drape=1)

    # 4) Tiny Glazed Ceramic Saucer Offering Fresh Green Cucumbers (x=32..42, y=18..24)
    # Ceramic saucer (3/4 white/celadon-blue porcelain ellipse sitting on flat rock top)
    c.ellipse_fill(37.0, 21.8, 5.2, 2.4, gl[2])   # Porcelain underside shadow
    c.ellipse_fill(37.0, 21.0, 5.0, 2.2, cw[4])   # Ceramic rim
    c.ellipse_fill(37.0, 20.8, 4.0, 1.6, wh[6])   # Glazed dish center
    c.hline(34, 39, 19, wh[6])
    c.px(33, 21, gl[4])
    c.px(41, 21, gl[4])

    # Fresh green whole cucumbers & sliced cucumber rounds offered on the saucer!
    # Whole crisp cucumber 1 (diagonal-horizontal across saucer: x=34..40, y=19..20)
    c.hline(34, 40, 19, gr[4])
    c.hline(35, 39, 18, gr[5])   # Crisp bright green cucumber highlight ridge!
    c.hline(34, 40, 20, lw[2])   # Rich dark cucumber skin underside
    c.px(33, 19, fl[3])          # Cucumber stem tip
    # Second angled whole cucumber behind/beside (x=35..41, y=20..21)
    c.hline(36, 41, 20, gr[3])
    c.hline(36, 40, 21, fl[2])
    # Two fresh cut cucumber slices showing pale green/cream inner flesh at front-left of dish (x=34..36, y=21)
    c.px(34, 21, gr[3])
    c.px(35, 21, gr[5])
    c.px(36, 21, cr[6])

    c.save("jp-j17-kappa-pond-sign")


# ---------------------------------------------------------------------------
# 3. jp-j17-tanuki-statue-m (2x3 = 32x48, Class A)
# Moss-covered ceramic Japanese tanuki raccoon-dog folk statue holding a sake
# flask under a weathered conical straw hat.
# ---------------------------------------------------------------------------
def gen_tanuki_statue_m() -> None:
    c = PixelCanvas(32, 48)
    kr = P["kuro"]
    pv = P["pavement"]
    st = P["stone"]
    sw = P["straw"]
    ea = P["earth"]
    ch = P["cha"]
    sl = P["soil"]
    dw = P["darkwood"]
    cr = P["cream"]
    kn = P["kinari"]
    wh = P["white"]
    cw = P["coolwhite"]
    bl = P["blue"]
    ms = P["moss"]
    fl = P["foliage"]
    ink = P["ink"]

    # Ground contact shadow
    c.ellipse_fill(17.0, 44.5, 11.5, 2.8, kr[0])
    c.hline(8, 27, 46, kr[1])

    # 1) Mossy Stone Pedestal Plinth (x=5..26, y=38..45)
    # 4px deep 3/4 rectangular stone top plane (y=38..41) + carved front riser (y=42..45)
    draw_box_34(
        c, 5, 26, y_top=38, top_depth=4, y_bot=45,
        ramp=pv, outline=kr[0], hi_idx=5, top_idx=3, front_idx=2, shade_idx=0
    )
    c.vline(15, 42, 44, pv[0])
    c.px(16, 42, pv[3])

    # 2) Plump Ceramic Tanuki Lower Body, Feet & Tail (x=7..24, y=21..39)
    # Chunky ceramic toes/feet planted on pedestal top (y=36..39)
    c.rect(9, 36, 13, 39, dw[1])
    c.hline(10, 12, 37, ch[4])
    c.rect(18, 36, 22, 39, dw[1])
    c.hline(19, 21, 37, ch[3])

    # Bushy ceramic tail peeking out on rear-right (x=23..26, y=29..36)
    c.ellipse_fill(24.2, 32.8, 2.4, 3.6, dw[0])
    c.ellipse_fill(24.0, 32.5, 1.7, 2.8, ch[2])
    c.px(24, 31, ch[3])

    # Main round Shigaraki-ware brown ceramic torso (x=8..23, y=21..37)
    c.ellipse_fill(15.5, 29.5, 8.0, 8.0, dw[0])
    c.ellipse_fill(15.5, 29.2, 7.1, 7.2, ch[3])
    c.ellipse_fill(14.8, 28.5, 6.2, 6.2, ch[4])

    # Iconic big round cream-glazed Tanuki belly ("taiko-bara", x=11..20, y=25..35)
    c.ellipse_fill(15.5, 30.2, 4.8, 5.0, kn[3])
    c.ellipse_fill(15.0, 29.6, 3.8, 4.0, cr[5])
    c.hline(13, 16, 27, cr[6])
    # Cute X/dot ceramic navel mark on belly center!
    c.px(15, 31, ch[3])
    c.px(16, 31, ch[2])

    # 3) Ceramic Arms Holding Sake Flask (Left) & Promissory Note Scroll (Right)
    # Viewer-left arm & ceramic Tokkuri sake flask (x=5..10, y=23..33)
    c.rect(7, 22, 10, 26, ch[4])
    c.vline(6, 23, 26, dw[0])
    # White/blue glazed ceramic sake bottle (tokkuri) dangling from hemp string
    c.px(7, 24, sw[4])            # Hemp carrying cord
    c.rect(6, 25, 8, 26, wh[5])   # Narrow bottle spout/neck
    c.ellipse_fill(7.2, 30.0, 2.8, 3.3, kr[0])
    c.ellipse_fill(7.2, 29.8, 2.1, 2.6, cw[4])
    c.px(6, 28, wh[6])            # Specular ceramic highlight
    c.px(7, 28, wh[6])
    # Traditional blue stripe & kanji mark on sake bottle ("八相縁起" / sake mark)
    c.hline(6, 8, 30, bl[3])
    c.px(7, 31, bl[2])

    # Viewer-right arm holding tiny folded account-booklet (kayoicho, x=21..26, y=23..31)
    c.rect(21, 22, 24, 26, ch[2])
    c.vline(25, 23, 26, dw[0])
    # Rectangular cream booklet hanging from paw (x=22..25, y=26..31)
    c.rect(22, 26, 25, 31, dw[0])
    c.rect(23, 27, 24, 30, cr[5])
    c.px(23, 28, ink[0])
    c.px(24, 29, ink[0])

    # 4) Ceramic Raccoon-Dog Head Peeking Under Conical Hat (x=9..22, y=13..22)
    c.ellipse_fill(15.5, 17.8, 6.2, 4.6, dw[0])
    c.ellipse_fill(15.5, 18.0, 5.4, 3.8, ch[4])
    c.hline(11, 20, 15, ch[2])    # Hat brim shadow across forehead
    # Dark raccoon-dog eye masks (x=11..13 and x=18..20, y=16..18)
    c.rect(11, 16, 13, 18, dw[1])
    c.rect(18, 16, 20, 18, dw[1])
    # Big gleaming ceramic eyes
    c.px(12, 17, wh[6])
    c.px(13, 17, cr[5])
    c.px(19, 17, wh[6])
    c.px(18, 17, cr[5])
    # Projecting muzzle & dark nose button + cheerful folk grin
    c.rect(14, 18, 17, 20, kn[4])
    c.hline(15, 16, 18, dw[0])    # Nose tip
    c.hline(14, 17, 21, dw[1])    # Smile line

    # 5) Wide Weathered Conical Straw Hat (Kasa) — Class A 11px-tall 3/4 Conical Top! (x=3..28, y=3..15)
    # Drawn as a true 3/4 tilted cone so the entire woven top surface (y=3..14) is clearly visible!
    # Cone apex knob (x=14..17, y=3..4)
    c.rect(14, 3, 17, 4, sw[1])
    c.hline(15, 16, 3, sw[4])
    cone_layers = [
        (5, 12, 19, sw[4], sw[3]),
        (6, 10, 21, sw[4], sw[2]),
        (7, 9, 22, sw[5], sw[3]),
        (8, 7, 24, sw[4], sw[2]),
        (9, 6, 25, sw[4], sw[2]),
        (10, 5, 26, sw[3], sw[1]),
        (11, 4, 27, sw[4], sw[2]),
        (12, 3, 28, sw[3], sw[1]),
        (13, 4, 27, sw[4], sw[2]),
        (14, 6, 25, sw[2], sw[0]),
    ]
    for hy, hx1, hx2, hlit, hshd in cone_layers:
        mid = (hx1 + hx2) // 2 + 1
        c.hline(hx1, mid, hy, hlit)
        c.hline(mid + 1, hx2, hy, hshd)
        c.px(hx1, hy, sw[0])
        c.px(hx2, hy, sw[0])
    # Radial woven straw rib lines & concentric bamboo binding rings on hat top
    c.line(15, 4, 7, 12, sw[2])
    c.line(15, 4, 12, 13, sw[5])
    c.line(16, 4, 19, 13, sw[1])
    c.line(16, 4, 24, 12, sw[1])
    c.hline(9, 22, 8, ea[2])      # Concentric woven ring
    c.hline(5, 26, 12, sw[5])     # Crisp lit front rim of straw hat!
    c.hline(7, 24, 14, dw[0])     # Crisp front brim underside outline

    # 6) Heavy Forest Moss Overgrowth on Straw Hat, Shoulder, Belly Base & Stone Plinth
    for mx, my, msz, mdr in [
        (10, 7, 2, 1), (21, 9, 3, 2), (7, 11, 2, 1),
        (10, 22, 2, 1), (21, 22, 2, 2),
        (7, 39, 3, 2), (23, 39, 3, 2), (15, 40, 2, 1),
    ]:
        draw_moss_tuft(c, mx, my, size=msz, drape=mdr)

    c.save("jp-j17-tanuki-statue-m")


# ---------------------------------------------------------------------------
# 4. jp-j17-komainu-moss-st (3x3 = 48x48, Class A)
# Ancient weathered stone Japanese shrine guardian lion-dog komainu statue
# overgrown with dark moss beside a dim lantern.
# ---------------------------------------------------------------------------
def gen_komainu_moss_st() -> None:
    c = PixelCanvas(48, 48)
    kr = P["kuro"]
    st = P["stone"]
    pv = P["pavement"]
    cn = P["concrete"]
    fg = P["flagstone"]
    og = P["orange"]
    yl = P["yellow"]
    cr = P["cream"]
    br = P["brick"]

    # Ground contact shadows under Komainu pedestal & stone lantern
    c.rect(4, 43, 31, 46, kr[0])
    c.hline(6, 32, 46, kr[1])
    c.rect(32, 43, 45, 46, kr[0])

    # 1) Carved Granite Pedestal beneath Komainu (x=4..29, y=33..45)
    # 5px deep 3/4 rectangular stone platform top (y=33..37) + carved recessed waist + lower block (y=38..45)
    draw_box_34(
        c, 4, 29, y_top=33, top_depth=5, y_bot=45,
        ramp=pv, outline=kr[0], hi_idx=5, top_idx=3, front_idx=2, shade_idx=0
    )
    # Indented lotus-waist band on plinth front (y=40..41)
    c.hline(5, 28, 40, pv[0])
    c.hline(5, 28, 41, pv[1])
    c.hline(5, 24, 42, pv[3])
    for jx in (12, 21):
        c.vline(jx, 42, 44, pv[0])

    # 2) Ancient Carved Stone Komainu Guardian Lion-Dog Statue (x=5..28, y=5..35)
    # Facing 3/4 forward-right in regal seated posture!
    # A. Thick Curly Bushy Stone Tail rising proudly at rear-left (x=5..10, y=16..33)
    c.ellipse_fill(7.8, 22.0, 2.8, 5.5, kr[0])
    c.ellipse_fill(7.8, 22.0, 2.0, 4.6, pv[2])
    c.ellipse_fill(7.5, 19.5, 2.2, 2.5, st[4])  # Upper lit tail flame curl
    c.px(7, 17, st[5])
    c.px(8, 21, pv[0])  # Carved spiral curl groove
    c.px(7, 25, pv[0])
    c.rect(7, 27, 10, 33, pv[2])
    c.vline(6, 27, 33, kr[0])

    # B. Seated Haunches, Broad Chest & Muscular Forelegs (x=9..27, y=18..35)
    # Rear haunch (x=9..16, y=24..34)
    c.ellipse_fill(13.0, 29.5, 4.2, 5.2, kr[0])
    c.ellipse_fill(13.0, 29.5, 3.4, 4.4, st[2])
    c.hline(11, 14, 26, st[3])
    # Broad muscular lion chest & torso (x=12..25, y=18..31)
    c.ellipse_fill(18.5, 24.0, 6.5, 6.2, kr[0])
    c.ellipse_fill(18.5, 24.0, 5.6, 5.3, st[3])
    c.ellipse_fill(17.8, 23.0, 4.2, 3.8, st[4])

    # Left & Right Rigid Seated Stone Forelegs + Claws + Carved Temari Brocade Ball!
    # Viewer-left foreleg (x=13..17, y=25..35)
    c.rect(13, 25, 16, 35, st[3])
    c.vline(13, 25, 35, kr[0])
    c.vline(14, 25, 34, st[4])
    c.vline(16, 26, 35, pv[1])
    c.rect(13, 33, 17, 35, st[4])  # Stone paw
    c.hline(13, 17, 35, kr[0])
    # Viewer-right foreleg resting atop a carved stone Temari sphere (x=21..27, y=25..35)
    c.rect(21, 25, 24, 32, st[2])
    c.vline(20, 26, 33, pv[1])
    c.vline(24, 25, 31, kr[0])
    # Carved stone Temari ball beneath right paw (x=22..27, y=31..35)
    c.ellipse_fill(24.5, 33.0, 2.8, 2.3, kr[0])
    c.ellipse_fill(24.5, 32.8, 2.0, 1.6, st[3])
    c.px(24, 32, st[5])

    # C. Broad 3/4 Lion-Dog Head, Spiral Mane Curls & Fierce Open Roaring Maw (x=11..27, y=5..21)
    # Outer dark outline silhouette of massive curly mane & crown
    c.ellipse_fill(18.8, 13.0, 7.6, 7.2, kr[0])
    # 3/4 Top Crown & Back of Mane (y=6..11 clearly lit from top-left!)
    c.ellipse_fill(18.5, 11.5, 6.6, 5.4, st[3])
    c.ellipse_fill(17.8, 9.5, 5.4, 3.2, st[4])
    c.hline(15, 21, 7, st[5])     # Bright 3/4 top skull/mane plane!
    # Stone ears swept back on sides of crown
    c.rect(12, 7, 14, 9, st[4])
    c.px(12, 6, kr[0])
    c.rect(23, 7, 25, 9, st[2])
    c.px(25, 6, kr[0])

    # Sculpted spiral mane curls ringing neck & cheeks (iconic Komainu tight stone curls!)
    for cx_curl, cy_curl in [(13, 13), (13, 17), (15, 20), (19, 21), (24, 19), (25, 15)]:
        c.rect(cx_curl - 1, cy_curl - 1, cx_curl + 1, cy_curl + 1, st[3])
        c.px(cx_curl - 1, cy_curl - 1, st[5])
        c.px(cx_curl, cy_curl, pv[1])

    # Fierce Guardian Face (x=15..24, y=10..19)
    # Bulging brow ridges
    c.hline(15, 18, 11, st[5])
    c.hline(21, 24, 11, st[4])
    # Glaring carved stone eyes (deep socket + pale granite eyeball)
    c.px(16, 12, kr[0])
    c.px(17, 12, cn[5])
    c.px(22, 12, cn[5])
    c.px(23, 12, kr[0])
    # Broad flared lion-dog snout & nostrils (x=18..23, y=13..15)
    c.rect(18, 13, 22, 15, st[4])
    c.hline(18, 21, 13, st[5])
    c.px(19, 15, kr[0])
    c.px(21, 15, kr[0])
    # Open Roaring "A-gyo" Mouth with carved white-stone fangs (x=17..23, y=16..18)
    c.rect(17, 16, 22, 18, kr[0])
    c.px(18, 16, cn[6])   # Left upper fang
    c.px(21, 16, cn[5])   # Right upper fang
    c.hline(17, 22, 19, st[3])  # Lower stone jaw

    # Subtle warm orange bounce-light from neighboring stone lantern onto Komainu's right flank!
    for wx, wy in [(25, 14), (25, 18), (24, 23), (24, 27), (27, 32)]:
        if c.get(wx, wy)[3] == 255:
            c.px(wx, wy, cr[3])

    # 3) Dim Glowing Mossy Stone Toro Lantern on Right (x=32..45, y=13..45)
    # Stone lantern base plinth (x=33..44, y=39..45)
    draw_box_34(
        c, 33, 44, y_top=39, top_depth=3, y_bot=45,
        ramp=pv, outline=kr[0], hi_idx=4, top_idx=3, front_idx=1, shade_idx=0
    )
    # Cylindrical granite post (sao, x=37..40, y=30..40)
    for py in range(30, 41):
        c.px(37, py, kr[0])
        c.px(38, py, st[3])
        c.px(39, py, pv[2])
        c.px(40, py, kr[0])
    # Middle stone platform (chudai, x=34..43, y=28..30)
    draw_box_34(
        c, 34, 43, y_top=28, top_depth=2, y_bot=30,
        ramp=st, outline=kr[0], hi_idx=4, top_idx=3, front_idx=1, shade_idx=0
    )
    # Stone fire-box (hibukuro, x=35..42, y=21..28) with dim glowing amber flame window!
    c.rect(35, 21, 42, 28, pv[2])
    c.vline(35, 21, 28, kr[0])
    c.vline(42, 21, 28, kr[0])
    c.vline(36, 22, 27, st[3])
    # Lattice window with dim warm candle/oil glow inside (x=37..40, y=22..26)
    c.rect(37, 22, 40, 26, br[2])
    c.rect(38, 23, 39, 26, og[3])
    c.px(38, 24, yl[5])   # Dim flickering flame core
    c.px(39, 25, og[4])

    # Stone lantern roof (kasagata) — 6px deep 3/4 sloped hexagonal stone cap (x=32..45, y=15..21) + finial (y=13..14)
    c.rect(38, 13, 39, 14, st[4])  # Hoju lotus jewel finial
    c.px(37, 14, kr[0])
    c.px(40, 14, kr[0])
    lantern_roof = [
        (15, 36, 41, st[4], pv[3]),
        (16, 35, 42, st[4], pv[2]),
        (17, 34, 43, fg[4], pv[2]),
        (18, 33, 44, st[4], pv[2]),
        (19, 32, 45, st[5], pv[3]),
        (20, 32, 45, pv[1], pv[0]),
    ]
    for ry, rx1, rx2, rlit, rshd in lantern_roof:
        mid = (rx1 + rx2) // 2
        c.hline(rx1, mid, ry, rlit)
        c.hline(mid + 1, rx2, ry, rshd)
        c.px(rx1, ry, kr[0])
        c.px(rx2, ry, kr[0])
    c.hline(33, 44, 21, kr[0])

    # 4) Rich Dark Overgrown Mountain Moss across Komainu Crown, Back, Plinth & Lantern
    for mx, my, msz, mdr in [
        (16, 7, 3, 2), (22, 9, 2, 2), (11, 16, 2, 3), (13, 23, 3, 3),
        (7, 34, 3, 2), (18, 36, 2, 2), (26, 35, 2, 2), (10, 42, 2, 1),
        (36, 16, 2, 2), (42, 18, 2, 2), (35, 40, 2, 1),
    ]:
        draw_moss_tuft(c, mx, my, size=msz, drape=mdr)

    c.save("jp-j17-komainu-moss-st")


# ---------------------------------------------------------------------------
# 5. jp-j17-hyakki-lantern (2x3 = 32x48, Class A)
# Eerie tall wooden standing paper lantern painted with a glowing folklore
# single-eye paper-lantern yokai motif.
# ---------------------------------------------------------------------------
def gen_hyakki_lantern() -> None:
    c = PixelCanvas(32, 48)
    kr = P["kuro"]
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    cr = P["cream"]
    kn = P["kinari"]
    yl = P["yellow"]
    og = P["orange"]
    rd = P["red"]
    mp = P["maple"]
    ak = P["aka"]
    wh = P["white"]
    ink = P["ink"]

    # Ground contact shadow
    c.rect(7, 43, 27, 46, kr[0])
    c.hline(8, 26, 46, kr[1])

    # 1) Traditional Wooden Andon Stand Base & Feet (x=5..26, y=38..45)
    # 4px deep 3/4 rectangular base tray/shelf (y=38..41) + lower wooden apron & corner feet (y=42..45)
    draw_box_34(
        c, 5, 26, y_top=38, top_depth=4, y_bot=43,
        ramp=dw, outline=dw[0], hi_idx=5, top_idx=4, front_idx=2, shade_idx=1
    )
    # Warm lantern light spilling down onto the 3/4 wooden base tray!
    c.hline(9, 22, 39, wd[5])
    c.hline(11, 20, 40, cd[4])
    # Corner peg feet (y=43..45) with open gap under apron center
    c.rect(5, 43, 8, 45, dw[2])
    c.box(5, 43, 8, 45, dw[0])
    c.rect(23, 43, 26, 45, dw[1])
    c.box(23, 43, 26, 45, dw[0])

    # 2) Tall Wooden-Framed Standing Paper Lantern Body (x=6..25, y=5..39)
    # Class A 6px-deep 3/4 Top Wooden Frame & Glowing Open Top Recess (y=5..10)!
    draw_box_34(
        c, 6, 25, y_top=5, top_depth=6, y_bot=39,
        ramp=dw, outline=dw[0], hi_idx=5, top_idx=4, front_idx=2, shade_idx=1
    )
    # Recessed glowing open washi top well inside the 3/4 top wooden rim (x=8..23, y=6..9)
    c.rect(8, 6, 23, 9, og[2])
    c.rect(9, 7, 22, 8, og[4])
    c.hline(12, 19, 7, yl[5])
    # Wooden top cross-bar handle spanning across the 3/4 top opening (x=14..17, y=3..9)
    c.vline(15, 6, 9, dw[3])
    c.vline(16, 6, 9, dw[2])
    # Arched wooden/brass carry handle rising above top frame (x=11..20, y=2..5)
    c.hline(12, 19, 2, dw[0])
    c.hline(12, 19, 3, wd[5])
    c.px(15, 3, yl[4])  # Brass ring fitting at handle apex
    c.px(16, 3, yl[3])
    c.vline(11, 3, 5, dw[2])
    c.vline(20, 3, 5, dw[1])

    # Left & Right Vertical Dark-Cedar Corner Posts (x=6..7 and x=24..25, y=10..39)
    c.vline(6, 5, 39, dw[0])
    c.vline(7, 10, 38, wd[4])
    c.vline(24, 10, 38, dw[2])
    c.vline(25, 5, 39, dw[0])

    # 3) Glowing Washi Paper Screen (x=8..23, y=11..37)
    # Warm radial eerie candlelit paper gradient (bright golden-cream core -> amber-orange edges)
    c.rect(8, 11, 23, 37, og[3])
    c.rect(9, 12, 22, 36, cr[4])
    c.rect(10, 13, 21, 33, cr[5])
    c.rect(11, 14, 20, 29, yl[5])
    c.hline(8, 23, 11, og[2])   # Top wooden lintel shadow on paper
    c.hline(8, 23, 37, og[2])   # Bottom sill shadow

    # Thin horizontal bamboo/wood lattice ribs behind/across paper (y=21 and y=33)
    for lx in range(8, 24):
        c.px(lx, 21, cd[3] if 10 <= lx <= 21 else wd[3])
        c.px(lx, 33, cd[2] if 10 <= lx <= 21 else wd[2])

    # 4) Folklore Single-Eye Paper-Lantern Yokai Motif ("Chochin-Obake" / Hyakki Yagyo!)
    # A. Large Haunting Single Yokai Eye centered on upper screen (x=10..21, y=13..20)
    # Heavy dramatic black-ink brush eyebrow/eyelid sweeping up at outer corners
    c.hline(12, 19, 13, ink[0])
    c.px(10, 14, ink[0])
    c.px(11, 14, ink[0])
    c.px(20, 14, ink[0])
    c.px(21, 13, ink[0])
    # Bloodshot crimson eye rim & bright glowing golden-white sclera
    c.ellipse_fill(15.5, 17.0, 4.6, 2.8, rd[2])
    c.ellipse_fill(15.5, 17.0, 3.8, 2.1, wh[6])
    c.hline(13, 18, 16, yl[5])
    # Fierce crimson-gold iris & vertical cat-like yokai slit pupil!
    c.rect(14, 16, 17, 18, rd[3])
    c.px(14, 17, og[4])
    c.px(17, 17, og[4])
    c.vline(15, 15, 18, ink[0])
    c.vline(16, 16, 18, ink[0])
    c.px(14, 16, wh[6])           # Sharp eerie eye glint!
    # Lower dark ink eye bag / crease
    c.hline(12, 19, 20, mp[1])

    # B. Split Horizontal Lantern-Pleat Grimacing Yokai Mouth & Curling Crimson Tongue (y=23..32)
    # Dark crimson-ink jagged mouth split along lantern pleat (x=10..21, y=23..28)
    c.rect(11, 24, 20, 27, mp[0])
    c.px(10, 23, ink[0])
    c.px(21, 23, ink[0])
    c.hline(11, 20, 23, ink[0])
    c.hline(11, 20, 28, mp[1])
    # Sharp white paper fangs along upper & lower mouth rim
    for fx in (12, 15, 19):
        c.px(fx, 24, wh[6])
    for fx in (13, 18):
        c.px(fx, 27, cr[6])

    # Painted/Manifested Long Crimson Yokai Tongue licking down-left across lower screen (x=13..18, y=26..32)
    tongue_px = [
        (15, 26, rd[3]), (16, 26, rd[4]), (17, 26, rd[2]),
        (14, 27, rd[3]), (15, 27, rd[4]), (16, 27, rd[3]),
        (14, 28, rd[4]), (15, 28, rd[5]), (16, 28, rd[3]),
        (13, 29, rd[3]), (14, 29, rd[4]), (15, 29, rd[3]),
        (13, 30, rd[4]), (14, 30, rd[5]), (15, 30, rd[2]),
        (12, 31, rd[3]), (13, 31, rd[4]),
        (12, 32, rd[2]),
    ]
    for tx, ty, tcol in tongue_px:
        c.px(tx, ty, tcol)

    # Faded vermilion seal stamp & Edo brush marks in lower-right screen corner (x=18..21, y=34..36)
    c.rect(19, 34, 21, 36, rd[2])
    c.px(20, 35, cr[5])
    c.px(10, 35, ink[1])
    c.px(11, 35, ink[2])

    c.save("jp-j17-hyakki-lantern")


# ---------------------------------------------------------------------------
# 6. jp-j17-oni-stone-arch (4x3 = 64x48, Class A)
# Heavy carved stone mountain sanctuary entrance pillar arch fitted with aged
# bronze demon-warding plaques. Open walkthrough, NO people.
# ---------------------------------------------------------------------------
def gen_oni_stone_arch() -> None:
    c = PixelCanvas(64, 48)
    kr = P["kuro"]
    st = P["stone"]
    pv = P["pavement"]
    fg = P["flagstone"]
    cn = P["concrete"]
    asph = P["asphalt"]
    yl = P["yellow"]
    sw = P["straw"]
    ch = P["cha"]
    tl = P["teal"]
    md = P["midori"]
    wh = P["white"]
    cr = P["cream"]

    # Ground contact shadows ONLY under left & right stone pillars (x=19..44 stays OPEN walkthrough!)
    c.rect(3, 44, 19, 46, kr[0])
    c.hline(5, 20, 47, kr[1])
    c.rect(44, 44, 61, 46, kr[0])
    c.hline(45, 61, 47, kr[1])

    # 1) Twin Heavy Carved Stone Sanctuary Pillars & Plinths (x=4..18 and x=45..59, y=15..45)
    # Stepped granite plinth bases (3px visible 3/4 top ledge y=39..41 + riser y=42..45)
    draw_box_34(
        c, 3, 19, y_top=39, top_depth=3, y_bot=45,
        ramp=pv, outline=kr[0], hi_idx=5, top_idx=3, front_idx=2, shade_idx=0
    )
    draw_box_34(
        c, 44, 60, y_top=39, top_depth=3, y_bot=45,
        ramp=pv, outline=kr[0], hi_idx=4, top_idx=2, front_idx=1, shade_idx=0
    )

    # Massive vertical ashlar granite pillars (left x=5..18, right x=45..58, y=15..40)
    for px1, px2, is_left in [(5, 18, True), (45, 58, False)]:
        c.rect(px1, 15, px2, 40, st[3] if is_left else st[2])
        c.vline(px1, 15, 40, kr[0])
        c.vline(px2, 15, 40, kr[0])
        c.vline(px1 + 1, 16, 39, st[4] if is_left else st[3])
        c.vline(px2 - 1, 16, 39, pv[1])
        c.hline(px1 + 1, px2 - 1, 16, kr[0])   # Deep lintel shadow
        c.hline(px1 + 1, px2 - 1, 17, pv[0])
        # Heavy stone block courses on pillars
        for cy_course in (21, 34):
            c.hline(px1 + 1, px2 - 1, cy_course, pv[0])
            c.hline(px1 + 1, px2 - 2, cy_course + 1, st[4] if is_left else st[3])

    # 3/4 Receding Inner Stone Reveal on Right Pillar & Stepped Stone Corbels framing the Open Arch!
    # Stepped stone corbel brackets under lintel corners (x=18..22 and x=41..45, y=16..21)
    for dy, span in enumerate((4, 3, 3, 2, 1)):
        cy_b = 16 + dy
        # Left corbel
        c.hline(18, 18 + span, cy_b, pv[2] if dy > 1 else pv[0])
        c.px(18 + span, cy_b, kr[0])
        # Right corbel
        c.hline(45 - span, 45, cy_b, pv[1] if dy > 1 else pv[0])
        c.px(45 - span, cy_b, kr[0])

    # 2) Massive Carved Stone Sanctuary Top Lintel & Capstone Architrave (x=2..61, y=2..16)
    # Raised central capstone block (x=16..47, y=2..5, 3px 3/4 top + 1px front lip)
    draw_box_34(
        c, 16, 47, y_top=2, top_depth=3, y_bot=5,
        ramp=st, outline=kr[0], hi_idx=5, top_idx=4, front_idx=2, shade_idx=1
    )
    # Main broad Class A 6px-deep 3/4 Top Stone Lintel Slab (x=2..61, y=4..16: top y=4..9, front y=10..16)
    draw_box_34(
        c, 2, 61, y_top=4, top_depth=6, y_bot=16,
        ramp=st, outline=kr[0], hi_idx=5, top_idx=3, front_idx=2, shade_idx=0
    )
    # Re-expose central raised sanctuary crest atop the lintel slab (x=18..45, y=2..6)
    draw_box_34(
        c, 18, 45, y_top=2, top_depth=3, y_bot=6,
        ramp=fg, outline=kr[0], hi_idx=5, top_idx=4, front_idx=2, shade_idx=1
    )
    # Chiseled stone block joints across the 3/4 top plane & front lintel frieze
    for jx in (11, 21, 42, 52):
        c.vline(jx, 5, 9, pv[1])
        c.vline(jx + 1, 5, 8, st[4])
        c.vline(jx, 10, 15, pv[0])
    # Carved sunken geometric key-pattern frieze panels on left & right lintel face
    c.rect(5, 11, 23, 14, pv[1])
    c.rect(6, 12, 22, 13, st[3])
    c.rect(40, 11, 58, 14, pv[1])
    c.rect(41, 12, 57, 13, pv[2])

    # 3/4 Underside Dark Stone Soffit visible beneath the central span (x=21..42, y=17..18)
    # Leaves y=19..47 completely transparent & walkable!
    c.rect(22, 17, 41, 18, asph[0])
    c.hline(22, 41, 18, kr[0])

    # 3) Aged Bronze & Verdigris Demon-Warding ("Oni") Plaques!
    # A. Central Circular/Octagonal Aged-Bronze Oni-Warding Medallion on Lintel Center (x=25..38, y=7..17)
    c.rect(26, 7, 37, 17, kr[0])
    c.rect(25, 8, 38, 16, kr[0])
    # Patinated aged bronze disk with verdigris green-teal oxidation around rim
    c.rect(26, 8, 37, 16, sw[2])
    c.hline(27, 35, 8, yl[3])     # Top bronze rim catchlight
    c.px(26, 8, md[4])            # Verdigris oxidation corner
    c.px(27, 8, tl[3])
    c.px(37, 15, md[3])
    c.px(36, 16, tl[2])
    c.rect(27, 9, 36, 15, ch[3])  # Dark recessed bronze relief background

    # Embossed Golden-Bronze Horned Oni-Warding Face Relief inside Central Medallion!
    # Twin curved bronze horns at upper corners (x=28, y=8..9 and x=35, y=8..9)
    c.px(28, 8, yl[5])
    c.px(28, 9, yl[4])
    c.px(35, 8, yl[5])
    c.px(35, 9, yl[4])
    # Sculpted bronze Oni face brow, glaring eyes & ward fangs (x=29..34, y=10..15)
    c.hline(29, 34, 10, sw[4])
    c.px(29, 11, yl[5])           # Left glaring bronze eye
    c.px(30, 11, kr[0])
    c.px(33, 11, kr[0])
    c.px(34, 11, yl[5])           # Right glaring bronze eye
    c.hline(31, 32, 12, sw[4])    # Nose bridge
    c.hline(29, 34, 13, ch[1])    # Grimacing mouth cavity
    c.px(29, 14, yl[4])           # Left bronze fang
    c.px(34, 14, yl[4])           # Right bronze fang
    c.hline(30, 33, 14, sw[3])

    # B. Twin Rectangular Aged-Bronze Demon-Warding Seal Plaques inset on Left & Right Pillars
    # Left pillar plaque (x=8..15, y=23..32) and Right pillar plaque (x=48..55, y=23..32)
    for bx1, bx2 in [(8, 15), (48, 55)]:
        c.rect(bx1, 23, bx2, 32, kr[0])
        c.rect(bx1 + 1, 24, bx2 - 1, 31, ch[3])
        # Aged bronze bevel frame + verdigris patina streaks
        c.hline(bx1 + 1, bx2 - 1, 24, sw[4])
        c.vline(bx1 + 1, 24, 31, sw[3])
        c.px(bx1 + 1, 24, yl[4])      # Top-left rivet
        c.px(bx2 - 1, 24, md[4])      # Verdigris rivet
        c.px(bx1 + 1, 31, tl[3])      # Verdigris drip
        c.px(bx2 - 1, 31, sw[2])
        c.px(bx1 + 2, 32, md[3])      # Verdigris stain bleeding onto granite below plaque!
        # Embossed bronze demon-warding seal glyph inside plaque
        c.hline(bx1 + 2, bx2 - 2, 26, yl[3])
        c.vline(bx1 + 3, 25, 30, yl[4])
        c.px(bx1 + 2, 28, sw[4])
        c.px(bx2 - 2, 28, sw[4])
        c.hline(bx1 + 2, bx2 - 2, 29, sw[3])

    # Small frayed sacred hemp rope & white shide hung just below the bronze medallion (y=17..19)
    for sx in (23, 40):
        c.px(sx, 17, wh[5])
        c.px(sx + 1, 18, cr[4])
        c.px(sx, 19, wh[3])

    # 4) Mountain Moss Clusters & Weathered Cracks on Stone Arch
    c.line(14, 10, 16, 14, pv[0])
    c.line(49, 20, 51, 23, pv[0])
    for mx, my, msz, mdr in [
        (6, 5, 3, 3), (15, 4, 2, 2), (46, 4, 3, 3), (57, 6, 2, 3),
        (7, 20, 2, 2), (55, 34, 2, 2),
        (6, 40, 3, 2), (16, 41, 2, 1), (47, 40, 2, 2), (56, 40, 3, 2),
    ]:
        draw_moss_tuft(c, mx, my, size=msz, drape=mdr)

    c.save("jp-j17-oni-stone-arch")


# ---------------------------------------------------------------------------
# 7. jp-j17-paper-crane-bl (2x3 = 32x48, Class A)
# Eerie hanging cascade of a thousand faded white-and-crimson folded paper
# cranes suspended beneath weathered dark eaves.
# ---------------------------------------------------------------------------
def gen_paper_crane_bl() -> None:
    c = PixelCanvas(32, 48)
    kr = P["kuro"]
    kw = P["kawara"]
    ib = P["ibushi"]
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    wh = P["white"]
    cw = P["coolwhite"]
    kn = P["kinari"]
    cr = P["cream"]
    rd = P["red"]
    mp = P["maple"]
    ak = P["aka"]
    yl = P["yellow"]

    # Subtle 3/4 ground projection shadow directly beneath the hanging Senbazuru bundle (y=45..46)
    c.ellipse_fill(16.0, 45.5, 7.5, 1.6, kr[0])

    # 1) Weathered Dark Japanese Temple/Shrine Eaves at Top (Class A 7px-deep 3/4 tiled roof eave: y=2..13)
    # 7px deep 3/4 sloped dark kawara roof tiles (x=2..29, y=2..8)
    draw_box_34(
        c, 2, 29, y_top=2, top_depth=7, y_bot=12,
        ramp=kw, outline=kr[0], hi_idx=5, top_idx=3, front_idx=1, shade_idx=0
    )
    # Vertical round kawara tile roll ridges across the 3/4 roof eave plane
    for tx in range(5, 28, 4):
        c.vline(tx, 3, 8, kw[4] if tx < 18 else kw[3])
        c.vline(tx + 1, 3, 8, kw[1])
        # Round tile end-caps (nokimaru-gawara) along front eave lip y=8!
        c.px(tx, 8, ib[6] if tx < 18 else ib[5])
    # Horizontal tile course overlap line
    c.hline(3, 28, 5, kw[1])

    # Dark weathered cedar eave fascia beam & projecting rafter tails (taruki, y=9..13)
    c.rect(3, 9, 28, 12, dw[2])
    c.hline(3, 28, 9, dw[0])
    c.hline(3, 28, 12, dw[0])
    for rx in range(5, 28, 5):
        c.rect(rx, 10, rx + 1, 11, wd[4])   # Projecting rafter end grain
    draw_moss_tuft(c, 5, 4, size=2, drape=1)
    draw_moss_tuft(c, 26, 5, size=2, drape=1)

    # 2) Wooden/Iron Suspension Hook & Spreader Ring under Eaves (x=9..22, y=12..15)
    c.vline(15, 12, 14, kr[3])
    c.vline(16, 12, 14, kr[1])
    # 3/4 elliptical dark wooden spreader ring gathering the thousand-crane threads (x=8..23, y=14..16)
    c.hline(9, 22, 14, dw[0])
    c.hline(8, 23, 15, wd[4])
    c.hline(9, 22, 16, dw[1])

    # 3) Eerie Hanging Cascade of a Thousand Faded White-and-Crimson Folded Paper Cranes (Senbazuru)
    # Back-layer shadowed strands first (for 3D cylindrical cascade depth: x=7..24, y=16..39)
    back_cols = [7, 11, 15, 19, 23]
    for bx in back_cols:
        max_y = 37 if bx in (7, 23) else 40
        c.vline(bx, 16, max_y, kn[1])
        for cy_cr in range(17, max_y - 1, 3):
            is_red = ((bx + cy_cr) % 2 == 0)
            b_main = mp[2] if is_red else cw[1]
            b_dark = mp[1] if is_red else wh[0]
            c.px(bx, cy_cr, b_main)
            c.px(bx - 1, cy_cr, b_dark)
            c.px(bx + 1, cy_cr + 1, b_dark)

    # Foreground crisp folded origami crane strands (6 staggered vertical strings: x=9, 12, 15, 17, 20, 22)
    strand_specs = [
        # (x_center, y_end, phase_offset)
        (9,  38, 0),
        (12, 41, 1),
        (20, 40, 2),
        (22, 37, 0),
        (15, 42, 2),
        (17, 42, 1),
    ]
    for sx, sy_end, ph in strand_specs:
        # Fine faded silk thread
        c.vline(sx, 16, sy_end + 1, cr[2])
        # Stack of tiny crisp origami cranes every 3px down the string
        for idx_c, cy_c in enumerate(range(16 + (ph % 2), sy_end - 1, 3)):
            # Fade & color pattern: bands of faded white/ivory & faded crimson/vermilion cranes!
            band = (idx_c + ph) % 5
            is_crimson = band in (1, 3)
            lit_left = sx <= 16
            if is_crimson:
                wing_hi = rd[4] if lit_left else rd[3]
                body_mid = rd[3] if lit_left else mp[3]
                wing_sh = mp[2] if lit_left else mp[1]
            else:
                wing_hi = wh[6] if lit_left else wh[5]
                body_mid = kn[4] if lit_left else cw[3]
                wing_sh = wh[2] if lit_left else cw[1]

            # Tiny 3px-4px folded origami crane silhouette:
            # Left outspread wing (1px up-left), central folded body diamond, right wing, tiny head/tail peak!
            c.px(sx, cy_c, body_mid)
            c.px(sx - 1, cy_c - 1 if (idx_c % 2 == 0) else cy_c, wing_hi)
            c.px(sx + 1, cy_c, wing_sh)
            c.px(sx, cy_c + 1, wing_hi if not is_crimson else body_mid)
            if idx_c % 2 == 1:
                c.px(sx + 2, cy_c - 1, wing_sh)   # Swept origami tail tip

        # Faded prayer bead & fluttering paper wish strip / crimson tassel at bottom of each strand!
        c.px(sx, sy_end + 1, mp[3] if (ph % 2 == 0) else cr[4])
        c.px(sx, sy_end + 2, rd[2] if (ph % 2 == 0) else kn[3])

    # Central bottom brass prayer bell & faded white wish-talisman tag dangling at apex (x=15..17, y=42..45)
    c.rect(15, 41, 16, 42, yl[3])     # Tiny tarnished brass suzu bell
    c.px(15, 41, yl[5])
    c.rect(15, 43, 16, 45, kn[4])     # Fluttering faded paper tanzaku prayer slip
    c.px(16, 44, rd[2])

    c.save("jp-j17-paper-crane-bl")


# ---------------------------------------------------------------------------
# 8. jp-j17-cursed-bell-t (3x3 = 48x48, Class A)
# Mossy bronze Japanese temple bell hanging inside a dark timber belfry
# tightly wound with white sealing hemp ropes.
# ---------------------------------------------------------------------------
def gen_cursed_bell_t() -> None:
    c = PixelCanvas(48, 48)
    kr = P["kuro"]
    pv = P["pavement"]
    st = P["stone"]
    kw = P["kawara"]
    ib = P["ibushi"]
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    sw = P["straw"]
    ch = P["cha"]
    md = P["midori"]
    tl = P["teal"]
    wh = P["white"]
    cw = P["coolwhite"]
    kn = P["kinari"]
    cr = P["cream"]
    yl = P["yellow"]
    rd = P["red"]

    # Ground contact shadow
    c.rect(6, 43, 44, 46, kr[0])
    c.hline(8, 44, 46, kr[1])

    # 1) Mossy Stone Belfry Foundation Platform (x=4..43, y=38..45)
    # 4px deep 3/4 stone platform top (y=38..41) + granite block riser (y=42..45)
    draw_box_34(
        c, 4, 43, y_top=38, top_depth=4, y_bot=45,
        ramp=pv, outline=kr[0], hi_idx=5, top_idx=3, front_idx=2, shade_idx=0
    )
    # Projected dark shadow of the hanging bell directly onto the 3/4 stone floor!
    c.ellipse_fill(23.5, 39.8, 7.2, 1.5, pv[0])
    for jx in (14, 24, 34):
        c.vline(jx, 42, 44, pv[0])

    # 2) Recessed Rear Belfry Timber Pillars (3/4 spatial depth! x=11..13 and x=34..36, y=13..38)
    for rpx in (11, 34):
        c.rect(rpx, 13, rpx + 2, 38, dw[1])
        c.vline(rpx, 13, 38, dw[0])
        c.vline(rpx + 2, 13, 38, dw[0])
    # Rear horizontal timber tie-rail at y=35..36
    c.rect(13, 35, 34, 36, dw[1])
    c.hline(13, 34, 35, dw[0])

    # 3) Mossy Aged-Bronze Japanese Temple Bell (Bonsho) Hanging in Center (x=16..31, y=13..36)
    # Heavy iron suspension shackle & dragon-head crown loop (ryuzu, x=21..26, y=13..16)
    c.rect(22, 13, 25, 16, ch[2])
    c.vline(22, 13, 16, kr[0])
    c.vline(25, 13, 16, kr[0])
    c.px(23, 14, sw[4])
    c.px(24, 15, md[3])

    # Domed 3/4 Bronze Bell Shoulder Cap (y=17..20, shows top curvature clearly!)
    c.ellipse_fill(23.5, 19.5, 6.8, 3.0, kr[0])
    c.ellipse_fill(23.5, 19.5, 5.9, 2.3, md[2])
    c.hline(19, 26, 18, sw[3])
    c.hline(20, 24, 17, sw[4])   # 3/4 top bronze shoulder catchlight

    # Main Flared Cylindrical Bronze Bell Body (x=16..31, y=20..35)
    for by in range(20, 36):
        flare = 1 if by >= 32 else 0
        bx1 = 17 - flare
        bx2 = 30 + flare
        c.px(bx1, by, kr[0])
        c.px(bx2, by, kr[0])
        for bx in range(bx1 + 1, bx2):
            # Aged bronze + green verdigris patina cylindrical shading (lit left-center, shaded right)
            if bx <= bx1 + 2:
                col = md[3]
            elif bx <= 22:
                col = sw[3] if (by % 4 != 0) else md[4]
            elif bx <= 26:
                col = ch[3] if (by % 3 != 0) else md[2]
            else:
                col = md[1]
            c.px(bx, by, col)

    # Traditional raised bronze bosses (chi studs) on upper bell grid & vertical ridge band
    for sy_stud in (21, 23):
        for sx_stud in (19, 21, 26, 28):
            c.px(sx_stud, sy_stud, sw[5] if sx_stud < 24 else md[4])
    c.vline(23, 20, 34, sw[4])    # Central vertical bronze rib (kesadasuki)
    c.vline(24, 20, 34, ch[2])
    # Flared 3/4 bottom bronze mouth rim (koma-no-tsume, y=34..36)
    c.hline(16, 31, 35, sw[3])
    c.hline(17, 25, 34, sw[4])
    c.hline(16, 31, 36, kr[0])
    c.px(16, 35, kr[0])
    c.px(31, 35, kr[0])

    # 4) Tight White Sealing Hemp Ropes (Shimenawa) & Cursed Ofuda Binding the Bell & Pillars!
    # Two taut white sealing ropes anchoring the bell sideways to the belfry pillars (prevents ringing!)
    c.line(10, 23, 17, 25, wh[4])
    c.line(10, 24, 17, 26, kn[3])
    c.line(37, 23, 30, 25, cw[3])
    c.line(37, 24, 30, 26, kn[2])

    # Thick multi-turn white hemp sealing ropes wound tightly around the bell body!
    # Horizontal braided coil 1 (y=24..25)
    for rx in range(17, 31):
        twist = (rx % 2 == 0)
        c.px(rx, 24, wh[6] if (twist and rx < 26) else kn[4])
        c.px(rx, 25, kn[3] if twist else cw[2])
    # Horizontal braided coil 2 (y=30..31)
    for rx in range(17, 31):
        twist = (rx % 2 == 1)
        c.px(rx, 30, wh[5] if (twist and rx < 26) else kn[4])
        c.px(rx, 31, kn[3] if twist else cw[2])
    # Diagonal X-cross binding ropes locking the center of the bell (y=25..30)
    c.line(18, 25, 29, 30, wh[5])
    c.line(29, 25, 18, 30, kn[4])

    # Yellow-and-vermilion exorcism Ofuda talisman pasted directly over the center rope knot (x=22..25, y=26..31)
    c.rect(22, 26, 25, 31, yl[4])
    c.vline(22, 26, 31, yl[5])
    c.px(23, 27, rd[3])
    c.px(24, 28, rd[2])
    c.px(23, 30, rd[3])
    # Jagged white shide paper zigzags hanging from the sealing ropes
    for shx in (19, 28):
        c.px(shx, 32, wh[6])
        c.px(shx + 1, 33, wh[4])
        c.px(shx, 34, cw[3])

    # 5) Foreground Dark Timber Belfry Pillars & Heavy Tiled Roof (Class A 8px-deep 3/4 Roof: y=2..13)
    # Left & Right stout foreground timber pillars (x=6..9 and x=38..41, y=12..41)
    for fpx, is_left in [(6, True), (38, False)]:
        c.rect(fpx, 12, fpx + 3, 41, dw[2] if is_left else dw[1])
        c.vline(fpx, 12, 41, dw[0])
        c.vline(fpx + 3, 12, 41, dw[0])
        c.vline(fpx + 1, 13, 40, wd[4] if is_left else wd[3])
        # Stone pillar-base shoe (soseki) resting on 3/4 platform
        c.rect(fpx - 1, 39, fpx + 4, 41, st[3] if is_left else pv[2])
        c.box(fpx - 1, 39, fpx + 4, 41, kr[0])
        # White sealing rope wrap tied around each foreground pillar at y=22..24
        c.hline(fpx, fpx + 3, 23, wh[5] if is_left else kn[4])
        c.hline(fpx, fpx + 3, 24, kn[3])

    # Heavy dark-timber tie-beam & bracket blocks beneath roof (x=4..43, y=11..13)
    c.rect(4, 11, 43, 13, dw[2])
    c.hline(4, 43, 11, dw[0])
    c.hline(4, 43, 13, dw[0])
    c.hline(5, 30, 12, wd[3])

    # Class A 8px-Deep 3/4 Pitched Grey-Tile Belfry Roof (x=2..45, y=2..11)
    # Ridge pole (munagi) at y=2..3
    c.rect(8, 2, 39, 3, ib[5])
    c.box(8, 2, 39, 3, kr[0])
    c.hline(9, 28, 2, ib[6])
    belfry_roof = [
        (4, 7, 40, kw[4], kw[2]),
        (5, 6, 41, kw[4], kw[2]),
        (6, 5, 42, kw[3], kw[1]),
        (7, 4, 43, kw[4], kw[2]),
        (8, 3, 44, kw[3], kw[1]),
        (9, 2, 45, ib[5], kw[3]),
        (10, 2, 45, kw[1], kw[0]),
    ]
    for ry, rx1, rx2, rlit, rshd in belfry_roof:
        mid = (rx1 + rx2) // 2 + 2
        c.hline(rx1, mid, ry, rlit)
        c.hline(mid + 1, rx2, ry, rshd)
        c.px(rx1, ry, kr[0])
        c.px(rx2, ry, kr[0])
    # Tile roll ribs across roof slope
    for tx in range(6, 43, 4):
        c.vline(tx, 4, 9, kw[1])
        c.px(tx + 1, 9, ib[6] if tx < 26 else ib[4])

    # 6) Moss Clusters on Belfry Roof, Bell Crown & Stone Base
    for mx, my, msz, mdr in [
        (8, 5, 3, 2), (20, 4, 2, 1), (36, 6, 3, 3), (42, 9, 2, 2),
        (20, 19, 2, 1), (28, 21, 2, 2),
        (10, 40, 2, 2), (35, 40, 3, 2),
    ]:
        draw_moss_tuft(c, mx, my, size=msz, drape=mdr)

    c.save("jp-j17-cursed-bell-t")


# ---------------------------------------------------------------------------
# 9. jp-j17-spider-web-crn (3x2 = 48x32, Class A)
# Thick dusty silver cobweb drapery stretched between weathered dark wooden
# Japanese attic ceiling beams.
# ---------------------------------------------------------------------------
def gen_spider_web_crn() -> None:
    c = PixelCanvas(48, 32)
    kr = P["kuro"]
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    rd = P["red"]

    # 1) Weathered Dark Wooden Japanese Attic Ceiling Beams & Corner Posts (Class A 3/4 Timber Frame)
    # Subtle contact shadows under left & right vertical post bases
    c.rect(3, 28, 12, 30, kr[0])
    c.rect(38, 24, 45, 26, kr[0])

    # A. Sturdy Left Vertical Attic King-Post Pillar (x=3..10, y=9..29)
    c.rect(3, 9, 10, 29, dw[2])
    c.vline(3, 9, 29, dw[0])
    c.vline(10, 9, 29, dw[0])
    c.vline(4, 10, 28, wd[4])     # Lit left timber edge
    c.vline(5, 10, 28, wd[3])
    c.vline(9, 10, 28, dw[1])
    c.hline(3, 10, 29, dw[0])
    # Wood grain checks on left post
    c.vline(7, 15, 21, dw[1])
    c.vline(6, 23, 27, dw[1])

    # B. Right Attic Timber Corbel / Shorter Post Stub (x=38..44, y=9..24)
    c.rect(38, 9, 44, 24, dw[1])
    c.vline(38, 9, 24, dw[0])
    c.vline(44, 9, 24, dw[0])
    c.vline(39, 10, 23, wd[3])
    c.hline(38, 44, 24, dw[0])

    # C. Diagonal Wooden Knee-Braces under beam corners (x=10..17, y=10..17 and x=32..38, y=10..16)
    for i in range(7):
        c.hline(10 + i, 12 + i, 16 - i, wd[3] if i < 4 else dw[2])
        c.px(10 + i, 17 - i, dw[0])
    for i in range(6):
        c.hline(36 - i, 38 - i, 15 - i, dw[2])
        c.px(36 - i, 16 - i, dw[0])

    # D. Heavy Overhead Horizontal Attic Tie-Beam (Hari) — Class A 5px-deep 3/4 Top Plane (x=2..45, y=2..10)!
    draw_box_34(
        c, 2, 45, y_top=2, top_depth=5, y_bot=10,
        ramp=wd, outline=dw[0], hi_idx=5, top_idx=4, front_idx=2, shade_idx=1
    )
    # Aged timber grain streaks, knots & settled pale attic dust on the 3/4 top beam surface (y=3..5)
    c.hline(4, 28, 3, cd[4])
    c.hline(12, 39, 4, wd[3])
    c.px(19, 4, dw[2])            # Wood knot
    c.px(20, 4, dw[1])
    # Dusty grey layer settled along top-back of old attic beam
    for dx in (6, 7, 8, 14, 15, 25, 26, 27, 34, 35):
        c.px(dx, 3, cw[2])
    # Forged iron mortise tie-plates bolted to front face of beam (x=5..8 and x=39..42, y=7..9)
    for ix in (5, 39):
        c.rect(ix, 7, ix + 3, 9, kr[2])
        c.px(ix + 1, 8, st[4])
        c.px(ix + 2, 8, st[3])

    # 2) Thick Dusty Silver Cobweb Drapery Stretched Across the Attic Beams!
    # A. Dense Opaque Dusty Funnel-Web Sheet & Veil in Upper-Left Beam Corner (x=10..30, y=10..27)
    for y in range(10, 28):
        # Scalloped concave catenary edge sweeping from (x=30, y=10) down-left to (x=10, y=27)
        t = (y - 10) / 17.0
        max_x = int(round(10 + 20.0 * ((1.0 - t) ** 1.45)))
        for x in range(10, max_x + 1):
            dist_corner = math.hypot((x - 10) * 0.75, (y - 10) * 1.0)
            # Perforated dusty cobweb texture (dense silver-white sheet near corner, gauzy mesh outward)
            if dist_corner < 5.2:
                col = wh[5] if (x + y) % 3 != 0 else cw[4]
            elif dist_corner < 9.0:
                if (x * 3 + y * 5) % 7 == 0:
                    continue  # Tiny torn cobweb hole!
                col = cw[4] if (x + y) % 2 == 0 else cw[3]
            else:
                if (x + y * 2) % 3 == 0:
                    continue  # Gauzy open silk mesh holes near scalloped rim
                col = cw[2] if (x % 2 == 0) else st[4]
            c.px_if_empty(x, y, col)

    # Crisp bright silver-white scalloped outer silk cables & radial anchor spokes (left main web)
    radial_targets = [(32, 10), (29, 14), (25, 18), (20, 22), (15, 26), (11, 28)]
    for tx, ty in radial_targets:
        c.line(11, 10, tx, ty, cw[4])
    # Concentric scalloped silk arcs bridging the radial spokes!
    c.line(28, 10, 25, 14, wh[5])
    c.line(25, 14, 21, 18, wh[5])
    c.line(21, 18, 16, 22, cw[5])
    c.line(16, 22, 11, 26, cw[4])

    c.line(22, 10, 20, 13, wh[6])
    c.line(20, 13, 17, 16, wh[5])
    c.line(17, 16, 13, 19, cw[5])
    c.line(13, 19, 11, 21, cw[4])

    # B. Hanging Catenary Silver Cobweb Swag & Right Corner Drapery (x=24..38, y=10..23)
    # Drooping dusty cobweb festoon bridging center beam across to right post!
    for x in range(22, 39):
        u = (x - 22) / 16.0
        sag1 = int(round(10 + 4.2 * math.sin(math.pi * u) + 3.0 * u))
        sag2 = int(round(10 + 7.2 * math.sin(math.pi * u) + 5.0 * u))
        c.px_if_empty(x, sag1, wh[5] if x % 2 == 0 else cw[4])
        c.px_if_empty(x, sag2, cw[3] if x % 3 != 0 else st[4])
        # Dense dusty corner pocket against right post (x=32..38)
        if x >= 31:
            for wy in range(10, sag1):
                if (x + wy) % 3 != 1:
                    c.px_if_empty(x, wy, cw[3] if wy < 13 else st[4])
    # Radial anchor threads into right post
    c.line(37, 11, 27, 10, cw[4])
    c.line(37, 15, 29, 13, cw[4])
    c.line(37, 20, 32, 16, st[4])

    # Long eerie dangling dust-laden silk threads hanging down into the dark void!
    for sx_d, sy1_d, sy2_d in [(19, 21, 28), (24, 18, 25), (30, 17, 24), (35, 19, 26)]:
        for dy in range(sy1_d, sy2_d + 1):
            c.px_if_empty(sx_d, dy, cw[3] if dy % 2 == 0 else st[3])
        # Tiny pale wrapped silk dust husk / cocoon drop at thread tip
        c.px(sx_d, sy2_d, wh[5])

    # Lurking dark attic spider silhouette tucked near upper-left web funnel (x=13..15, y=12..14)
    c.rect(13, 12, 14, 13, kr[0])
    c.px(13, 13, rd[3])           # Tiny eerie crimson spider glint!
    c.px(12, 11, kr[1])
    c.px(15, 11, kr[1])
    c.px(12, 14, kr[1])
    c.px(15, 14, kr[1])

    c.save("jp-j17-spider-web-crn")


# ---------------------------------------------------------------------------
# 10. jp-j17-black-sludge-dc (3x2 = 48x32, Class C)
# Walkable ground decal of an ominous creeping dark ink and curse sludge
# puddle seeping across weathered floorboards.
# ---------------------------------------------------------------------------
def gen_black_sludge_dc() -> None:
    c = PixelCanvas(48, 32)
    kr = P["kuro"]
    ink = P["ink"]
    nv = P["navy"]
    asph = P["asphalt"]
    kw = P["kawara"]
    pk = P["pink"]
    dw = P["darkwood"]
    wd = P["wood"]
    cw = P["coolwhite"]

    # Walkable Class C 3/4 Foreshortened Creeping Curse-Ink & Viscous Sludge Decal
    # Outer damp stained wood-grain seepage fringe + organic multi-lobed foreshortened black-ink puddle!
    lobes = [
        # (cx, cy, rx, ry) — wide horizontal 3/4 foreshortened ratios (rx ~ 2.2 * ry)
        (23.5, 16.0, 14.5, 6.2),   # Main central sludge pool
        (13.5, 14.0,  8.2, 4.0),   # Upper-left creeping lobe
        (33.5, 18.0,  8.8, 4.1),   # Lower-right creeping lobe
        (27.0, 11.5,  6.5, 2.8),   # Upper-right bulge
        (17.5, 20.8,  7.2, 3.0),   # Lower-left seepage tongue
    ]

    def sludge_field(x: int, y: int) -> float:
        """Smooth metaball field for organic viscous puddle silhouette."""
        val = 0.0
        for lcx, lcy, lrx, lry in lobes:
            d2 = ((x - lcx) / lrx) ** 2 + ((y - lcy) / lry) ** 2
            val += 1.0 / max(0.08, d2)
        return val

    # 1) Damp Weathered Floorboard Plank-Seam Staining & Creeping Ink Tendrils (horizontally aligned!)
    # Seeping along floorboard cracks at y=9, y=14, y=19, y=24 so the wooden floor reaction reads clearly
    seep_cracks = [
        (9,  8, 37),
        (14, 3, 43),
        (19, 4, 44),
        (24, 11, 39),
    ]
    for cy_seam, sx1, sx2 in seep_cracks:
        for sx in range(sx1, sx2 + 1):
            u = abs(sx - 23.5) / 21.0
            c.px(sx, cy_seam, dw[1] if u < 0.72 else dw[3])
            if sx % 3 == 0 and u < 0.85:
                c.px(sx, cy_seam + 1, wd[1])

    # 2) Main Viscous Black-Ink & Curse-Sludge Pool (strictly non-black: kuro[0], ink[0], navy[0], darkwood[0])
    for y in range(4, 28):
        for x in range(3, 45):
            f = sludge_field(x, y)
            if f < 1.55:
                continue
            elif f < 1.82:
                # Damp dark stained wood-moisture halo around creeping meniscus
                c.px(x, y, dw[2] if (x + y) % 2 == 0 else dw[1])
            elif f < 2.20:
                # Thick raised glossy outer meniscus rim of tarry sludge (lit top-left, dark bottom-right)
                if y < 15 and x < 30:
                    c.px(x, y, kr[2])
                else:
                    c.px(x, y, dw[0])
            elif f < 3.10:
                # Mid curse-ink sheen zone (deep indigo-violet & obsidian ink tones)
                c.px(x, y, ink[0] if (x + y) % 3 != 0 else nv[0])
            else:
                # Deepest abyssal ink pool core (#14121f kuro[0] & #140c14 darkwood[0] — 0px #000000!)
                c.px(x, y, kr[0] if (x * 2 + y) % 4 != 0 else dw[0])

    # 3) Creeping Finger-Like Ink Tendrils & Isolated Viscous Droplets Crawling Outward
    tendrils = [
        # Left creeping ink fingers along plank grooves
        (4, 14, kr[0]), (5, 14, ink[0]), (6, 14, kr[1]), (3, 14, dw[1]),
        (5, 19, dw[1]), (6, 19, kr[0]), (7, 19, ink[0]), (8, 19, kr[0]),
        # Right creeping ink fingers
        (41, 18, kr[0]), (42, 18, ink[0]), (43, 18, kr[1]), (44, 19, dw[0]),
        (38, 14, ink[0]), (39, 14, kr[0]), (40, 14, dw[1]),
        # Detached curse-ink droplets ahead of the creeping pool
        (3, 16, dw[0]), (4, 16, kr[2]),
        (44, 16, kr[0]), (45, 16, dw[1]),
        (36, 9, kr[0]), (37, 9, ink[1]),
        (11, 24, kr[0]), (12, 24, ink[0]),
    ]
    for tx, ty, tcol in tendrils:
        c.px(tx, ty, tcol)

    # 4) Eerie Glossy Liquid Specular Ridges, Violet Curse Swirls & Bubbling Sludge Blisters!
    # Subtle swirling violet-curse oil iridescence inside the black ink pool
    for vx, vy, vcol in [
        (15, 13, ink[2]), (16, 13, pk[0]), (17, 13, ink[1]), (18, 14, ink[2]),
        (24, 15, ink[1]), (25, 15, pk[0]), (26, 16, ink[2]), (27, 16, ink[1]),
        (31, 18, ink[2]), (32, 18, pk[0]), (33, 19, ink[1]),
        (19, 19, ink[1]), (20, 20, ink[2]), (21, 20, pk[0]),
    ]:
        c.px(vx, vy, vcol)

    # Sharp wet liquid meniscus specular highlight ribbons (top-left lit glossy tar reflections!)
    for hx, hy, hcol in [
        (11, 11, kr[4]), (12, 11, kr[5]), (13, 10, kw[5]), (14, 10, kr[4]),
        (24, 9, kr[4]), (25, 9, kw[5]), (26, 9, kr[3]),
        (33, 15, kr[4]), (34, 15, kr[5]), (35, 16, kr[3]),
        (16, 17, kr[3]), (17, 17, kr[4]),
    ]:
        c.px(hx, hy, hcol)

    # Three viscous bubbling curse-sludge blisters rising from the ink pool (x=19,14; x=28,17; x=22,19)
    bubbles = [
        (19, 14, 2),  # Larger blister dome
        (29, 17, 2),  # Mid-right blister dome
        (23, 20, 1),  # Small foreground bubble
    ]
    for bcx, bcy, bsz in bubbles:
        if bsz == 2:
            c.rect(bcx - 1, bcy - 1, bcx + 1, bcy + 1, ink[1])
            c.hline(bcx - 1, bcx + 1, bcy + 1, dw[0])   # Dark bubble base ring
            c.px(bcx, bcy, kr[3])
            c.px(bcx - 1, bcy - 1, cw[4])               # Crisp wet specular pinpoint!
            c.px(bcx, bcy - 1, kr[5])
        else:
            c.rect(bcx, bcy, bcx + 1, bcy + 1, kr[2])
            c.px(bcx, bcy, cw[4])

    c.save("jp-j17-black-sludge-dc")


# ---------------------------------------------------------------------------
# QA Sheet Builder (preview_4x.png) & Entrypoint
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j17-tengu-shrine-st", 3, 3, "A"),
    ("jp-j17-kappa-pond-sign", 3, 2, "B"),
    ("jp-j17-tanuki-statue-m", 2, 3, "A"),
    ("jp-j17-komainu-moss-st", 3, 3, "A"),
    ("jp-j17-hyakki-lantern", 2, 3, "A"),
    ("jp-j17-oni-stone-arch", 4, 3, "A"),
    ("jp-j17-paper-crane-bl", 2, 3, "A"),
    ("jp-j17-cursed-bell-t", 3, 3, "A"),
    ("jp-j17-spider-web-crn", 3, 2, "A"),
    ("jp-j17-black-sludge-dc", 3, 2, "C"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 356
    cell_h = 348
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
        "J17 Japanese Horror, Grave & Occult - Batch j17_b08 Yokai, Folklore, Hyakki Yagyo & Guardian Statues (4x QA + 1x | fable-city.json)",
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
        sy = y0 + 12 + (256 - up.height) // 2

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
        draw.text((x0 + 12, y0 + cell_h - 48), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_tengu_shrine_st()
    gen_kappa_pond_sign()
    gen_tanuki_statue_m()
    gen_komainu_moss_st()
    gen_hyakki_lantern()
    gen_oni_stone_arch()
    gen_paper_crane_bl()
    gen_cursed_bell_t()
    gen_spider_web_crn()
    gen_black_sludge_dc()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
