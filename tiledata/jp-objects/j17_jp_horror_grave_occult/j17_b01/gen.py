#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pure Pixel Generator for J17 Japanese Horror, Grave & Occult — Batch j17_b01
(일본 공동묘지·묘비·소토바·석등 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Hard Constraints:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people
  - True 3/4 top-down orthographic perspective (deep rectangular 3/4 stone/wood top planes,
    vertical non-trapezoid monument & pillar edges, elliptical 3/4 bucket/bowl/statue tops,
    open walkthrough cemetery gate arch, and organic walkable ground petal/gravel decal)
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

    def save(self, piece_id: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{piece_id}.png")


def draw_stone_box_34(
    c: PixelCanvas,
    x1: int,
    x2: int,
    y_top: int,
    top_depth: int,
    y_bot: int,
    ramp: list[RGBA],
    outline: RGBA,
    highlight_idx: int = 6,
    top_idx: int = 5,
    front_idx: int = 3,
    shade_idx: int = 2,
) -> None:
    """Helper for crisp true-3/4 rectangular stone blocks with flat top plane + front lip + front face."""
    y_lip = y_top + top_depth - 1
    # Top 3/4 plane
    c.rect(x1, y_top, x2, y_lip, ramp[top_idx])
    c.hline(x1, x2, y_top, outline)
    c.vline(x1, y_top, y_bot, outline)
    c.vline(x2, y_top, y_bot, outline)
    if x2 - x1 >= 3 and top_depth >= 3:
        c.hline(x1 + 1, x2 - 1, y_top + 1, ramp[top_idx])
        # Subtle top-left specular warmth
        c.hline(x1 + 1, (x1 + x2) // 2, y_top + 1, ramp[min(highlight_idx, len(ramp) - 1)])
    # Crisp 1px front lip highlight
    c.hline(x1 + 1, x2 - 1, y_lip, ramp[min(highlight_idx, len(ramp) - 1)])
    # Front vertical face
    if y_bot > y_lip:
        c.rect(x1 + 1, y_lip + 1, x2 - 1, y_bot - 1, ramp[front_idx])
        # Eave/lip under-shadow row
        c.hline(x1 + 1, x2 - 1, y_lip + 1, ramp[shade_idx])
        # Right vertical side subtle shade column (within front face, not isometric side!)
        if x2 - x1 >= 5:
            c.vline(x1 + 1, y_lip + 2, y_bot - 1, ramp[min(front_idx + 1, len(ramp) - 1)])
            c.vline(x2 - 1, y_lip + 1, y_bot - 1, ramp[shade_idx])
        c.hline(x1, x2, y_bot, outline)


def draw_chrysanthemum_cluster(c: PixelCanvas, cx: int, cy: int, bright: bool = True) -> None:
    """Draws a crisp white-and-cream Japanese cemetery chrysanthemum bouquet with dark foliage."""
    fl = P["foliage"]
    md = P["midori"]
    wh = P["white"]
    cr = P["cream"]
    yl = P["yellow"]

    # Evergreen shikimi leaves backing
    for dx, dy, col in [
        (-3, 0, fl[1]), (-2, -1, fl[2]), (2, -1, fl[2]), (3, 0, fl[1]),
        (-3, 2, fl[2]), (3, 2, fl[1]), (-1, 3, md[2]), (1, 3, fl[2]),
        (0, -3, fl[2]), (-2, -2, md[3]), (2, -2, fl[1]),
    ]:
        c.px(cx + dx, cy + dy, col)

    # Main white chrysanthemum blossom (top-left)
    b_hi = wh[6] if bright else wh[5]
    b_mid = wh[4] if bright else wh[3]
    b_sh = wh[2]
    for dx, dy, col in [
        (-1, -2, b_hi), (0, -2, b_mid),
        (-2, -1, b_hi), (-1, -1, cr[5]), (0, -1, b_hi), (1, -1, b_sh),
        (-2, 0, b_mid), (-1, 0, b_hi), (0, 0, b_mid),
    ]:
        c.px(cx + dx, cy + dy, col)
    c.px(cx - 1, cy - 1, yl[4] if bright else cr[4])

    # Secondary smaller cream/white blossom (lower-right)
    for dx, dy, col in [
        (1, 0, cr[5]), (2, 0, wh[5]),
        (0, 1, wh[4]), (1, 1, yl[5]), (2, 1, cr[4]),
        (1, 2, cr[3]), (2, 2, wh[2]),
    ]:
        c.px(cx + dx, cy + dy, col)


# ---------------------------------------------------------------------------
# 1. jp-j17-grave-family-st (3x3 = 48x48, Class A)
# Traditional stepped grey granite Japanese family gravestone monument flanked
# by twin stone flower vases with white chrysanthemums and incense holder.
# ---------------------------------------------------------------------------
def gen_grave_family_st() -> None:
    c = PixelCanvas(48, 48)
    ib = P["ibushi"]
    kr = P["kuro"]
    pv = P["pavement"]
    cw = P["coolwhite"]
    ms = P["moss"]
    og = P["orange"]
    yl = P["yellow"]

    # Ground contact shadow (bottom-right bias from top-left light)
    c.rect(7, 44, 44, 46, kr[1])
    c.hline(8, 43, 46, kr[0])
    c.vline(43, 37, 45, kr[1])
    c.vline(44, 38, 44, pv[0])

    # 1) Outer Stepped Granite Foundation Enclosure (Shibaishi, x=5..42, y=33..45)
    # 6px deep 3/4 platform top (y=33..38) + 6px front stone curb (y=39..44)
    draw_stone_box_34(
        c, 5, 42, y_top=33, top_depth=6, y_bot=44,
        ramp=ib, outline=ib[0], highlight_idx=6, top_idx=4, front_idx=3, shade_idx=2
    )
    # Masonry vertical block joints on front foundation curb
    c.vline(16, 39, 43, ib[1])
    c.vline(17, 39, 43, ib[4])
    c.vline(31, 39, 43, ib[1])
    c.vline(32, 39, 43, ib[4])
    # Subtle damp moss tucked into lower-left & lower-right foundation corners
    for mx, my, mc in [
        (6, 42, ms[2]), (6, 43, ms[1]), (7, 43, ms[2]), (8, 43, ms[1]),
        (40, 43, ms[1]), (41, 42, ms[2]), (41, 43, ms[0]),
    ]:
        c.px(mx, my, mc)

    # 2) Lower Pedestal Tier (Nakadai, x=12..35, y=24..36)
    # 5px deep 3/4 stone terrace top (y=24..28) + 8px front face (y=29..36)
    draw_stone_box_34(
        c, 12, 35, y_top=24, top_depth=5, y_bot=36,
        ramp=ib, outline=ib[0], highlight_idx=6, top_idx=5, front_idx=3, shade_idx=2
    )
    # Decorative recessed panel carving on Nakadai front
    c.box(15, 30, 32, 34, ib[2])
    c.hline(16, 31, 34, ib[4])

    # 3) Upper Pedestal Tier (Joudai, x=15..32, y=17..26)
    # 5px deep 3/4 stone top (y=17..21) + 5px front face (y=22..26)
    draw_stone_box_34(
        c, 15, 32, y_top=17, top_depth=5, y_bot=26,
        ramp=ib, outline=ib[0], highlight_idx=7, top_idx=5, front_idx=4, shade_idx=2
    )
    # Carved lotus / bevel molding line on Joudai
    c.hline(16, 31, 24, ib[2])
    c.hline(16, 31, 25, ib[5])

    # 4) Main Family Gravestone Shaft (Saoishi, x=18..29, y=3..19)
    # Deep 6px 3/4 polished granite top plane (y=3..8) + front shaft (y=9..19)
    draw_stone_box_34(
        c, 18, 29, y_top=3, top_depth=6, y_bot=19,
        ramp=ib, outline=ib[0], highlight_idx=7, top_idx=5, front_idx=4, shade_idx=2
    )
    # Polished granite diagonal specular sheen on top & left-front face
    c.hline(19, 25, 4, ib[6])
    c.hline(19, 23, 5, ib[6])
    c.vline(19, 10, 18, ib[6])
    c.vline(20, 10, 16, ib[5])
    # Cast shadow of Saoishi onto Joudai top right
    c.rect(30, 18, 31, 20, ib[2])

    # Engraved vertical Japanese family name calligraphy ("〇〇家之墓" motif)
    c.rect(22, 10, 25, 17, ib[3])
    for ky in (10, 12, 14, 16, 17):
        c.px(23, ky, ib[1])
        c.px(24, ky, ib[1])
    c.px(22, 12, ib[1])
    c.px(25, 14, ib[1])
    c.px(23, 11, ib[6])
    c.px(24, 15, ib[6])

    # 5) Twin Flanking Granite Flower Vases (Hanatate) + Chrysanthemum Bouquets
    # Left stone vase pillar (x=7..13, y=28..39)
    draw_stone_box_34(
        c, 7, 13, y_top=28, top_depth=4, y_bot=39,
        ramp=ib, outline=ib[0], highlight_idx=6, top_idx=5, front_idx=3, shade_idx=1
    )
    c.hline(9, 11, 29, kr[0])  # Vase water socket
    draw_chrysanthemum_cluster(c, 10, 25, bright=True)

    # Right stone vase pillar (x=34..40, y=28..39)
    draw_stone_box_34(
        c, 34, 40, y_top=28, top_depth=4, y_bot=39,
        ramp=ib, outline=ib[0], highlight_idx=6, top_idx=5, front_idx=3, shade_idx=1
    )
    c.hline(36, 38, 29, kr[0])  # Vase water socket
    draw_chrysanthemum_cluster(c, 37, 25, bright=True)

    # 6) Central Granite Incense Burner Hood (Koro, x=19..28, y=32..40)
    draw_stone_box_34(
        c, 19, 28, y_top=32, top_depth=4, y_bot=40,
        ramp=ib, outline=ib[0], highlight_idx=6, top_idx=5, front_idx=3, shade_idx=2
    )
    # Dark arched incense hollow with glowing ember & curling pale smoke
    c.rect(21, 36, 26, 39, kr[0])
    c.hline(22, 25, 36, kr[1])
    c.hline(21, 26, 39, ib[2])
    c.px(23, 38, ms[4])   # Green senko stick
    c.px(24, 38, og[4])   # Glowing ember tip
    c.px(24, 37, yl[5])
    # Delicate 1px smoke trail drifting up-left
    c.px(23, 34, cw[4])
    c.px(22, 31, cw[4])
    c.px(23, 29, cw[3])
    c.px(22, 27, cw[3])

    c.save("jp-j17-grave-family-st")


# ---------------------------------------------------------------------------
# 2. jp-j17-grave-mossy-old (2x3 = 32x48, Class A)
# Weathered crooked Edo-era Japanese stone tombstone heavily draped in dark
# green moss and tiny lichens.
# ---------------------------------------------------------------------------
def gen_grave_mossy_old() -> None:
    c = PixelCanvas(32, 48)
    fs = P["flagstone"]
    st = P["stone"]
    pv = P["pavement"]
    kr = P["kuro"]
    ms = P["moss"]
    fl = P["foliage"]
    sw = P["straw"]
    gl = P["glass"]
    wh = P["white"]

    # Ground contact shadow (bottom-right)
    c.rect(5, 44, 28, 46, kr[1])
    c.hline(6, 27, 46, kr[0])
    c.vline(28, 38, 45, kr[1])

    # 1) Cracked Sunken Edo Foundation Stone (x=4..27, y=33..45)
    # 5px deep 3/4 uneven stone slab top (y=33..37) + 7px weathered front face (y=38..44)
    draw_stone_box_34(
        c, 4, 27, y_top=33, top_depth=5, y_bot=44,
        ramp=fs, outline=fs[0], highlight_idx=5, top_idx=3, front_idx=2, shade_idx=1
    )
    # Chipped eroded top-right corner & diagonal fracture on base
    c.px(27, 33, TRANSPARENT)
    c.px(26, 33, fs[0])
    c.px(27, 34, fs[0])
    c.line(18, 38, 21, 43, fs[0])
    c.line(19, 39, 22, 43, fs[3])

    # 2) Weathered Lower Pedestal (shifted 1px left from age, x=7..24, y=26..35)
    draw_stone_box_34(
        c, 7, 24, y_top=26, top_depth=4, y_bot=35,
        ramp=st, outline=fs[0], highlight_idx=5, top_idx=3, front_idx=2, shade_idx=1
    )
    # Creeping dark moss blanket across pedestal shelf & base joints
    for mx, my, mc in [
        (7, 27, ms[1]), (8, 27, ms[3]), (9, 28, ms[2]), (10, 29, ms[1]),
        (21, 28, ms[2]), (22, 27, ms[3]), (23, 28, ms[1]), (23, 29, fl[1]),
        (5, 36, ms[2]), (6, 37, ms[3]), (7, 38, ms[2]), (8, 39, ms[1]), (6, 39, fl[1]),
        (22, 35, ms[2]), (23, 36, ms[3]), (24, 37, ms[2]), (25, 38, ms[1]), (24, 39, ms[0]),
        (13, 43, ms[1]), (14, 42, ms[2]), (15, 43, ms[1]), (16, 43, ms[0]),
    ]:
        c.px(mx, my, mc)

    # 3) Edo-Era Tombstone Shaft (settled/shifted 1px right with chipped shoulders, x=9..23, y=5..28)
    # Vertical side walls remain strictly orthographic (x=9 and x=23), while an earthquake slip joint
    # at y=20..21 & asymmetrical chipped crown give authentic crooked Edo character!
    # Upper section (x=10..23, y=5..20) + slightly slipped lower shaft (x=9..22, y=20..28)
    draw_stone_box_34(
        c, 9, 22, y_top=19, top_depth=2, y_bot=28,
        ramp=fs, outline=fs[0], highlight_idx=4, top_idx=3, front_idx=2, shade_idx=1
    )
    # Main upper tombstone block with deep 6px 3/4 arched/stepped Edo top plane (y=5..10)
    draw_stone_box_34(
        c, 10, 23, y_top=5, top_depth=6, y_bot=21,
        ramp=fs, outline=fs[0], highlight_idx=5, top_idx=4, front_idx=3, shade_idx=1
    )
    # Chipped Edo rounded-shoulder silhouette at top corners
    c.px(10, 5, TRANSPARENT)
    c.px(23, 5, TRANSPARENT)
    c.px(11, 5, fs[0])
    c.px(22, 5, fs[0])
    c.px(10, 6, fs[0])
    c.px(23, 6, fs[0])

    # Thick lush moss cushions draping over the 3/4 top cap & hanging down the front/sides
    moss_pixels = [
        # Top plane thick moss cap (y=5..10)
        (11, 6, ms[2]), (12, 6, ms[4]), (13, 6, ms[4]), (14, 6, ms[3]), (15, 6, ms[2]),
        (11, 7, ms[3]), (12, 7, ms[5]), (13, 7, ms[4]), (14, 7, ms[3]), (16, 7, ms[2]), (17, 7, ms[3]),
        (12, 8, ms[4]), (13, 8, ms[3]), (18, 8, ms[4]), (19, 8, ms[3]), (20, 8, ms[2]), (21, 8, ms[2]),
        (11, 9, ms[3]), (12, 9, ms[2]), (17, 9, ms[3]), (18, 9, ms[4]), (19, 9, ms[3]), (20, 9, ms[2]), (21, 9, ms[1]),
        (11, 10, ms[2]), (18, 10, ms[3]), (19, 10, ms[2]), (20, 10, ms[2]), (21, 10, fl[2]), (22, 10, ms[1]),
        # Hanging moss tendrils down upper-left & upper-right front face
        (11, 11, ms[2]), (12, 11, ms[1]), (11, 12, fl[2]), (11, 13, ms[1]),
        (19, 11, ms[2]), (20, 11, ms[3]), (21, 11, ms[2]), (22, 11, ms[0]),
        (20, 12, ms[2]), (21, 12, ms[1]), (22, 12, fl[1]),
        (20, 13, ms[1]), (21, 13, fl[1]), (21, 14, ms[0]),
        # Slip-joint moss at y=20..22
        (10, 20, ms[2]), (11, 20, ms[3]), (12, 21, ms[2]), (13, 21, ms[1]),
        (20, 21, ms[2]), (21, 21, ms[1]),
    ]
    for mx, my, mc in moss_pixels:
        c.px(mx, my, mc)

    # Eroded Buddhist Sanskrit Bonji circle & weathered vertical Kaimyo grooves
    c.px(16, 12, fs[1])
    c.px(17, 12, fs[1])
    c.px(16, 13, fs[0])
    c.px(17, 13, fs[4])
    for ky in (15, 16, 18, 19, 22, 24, 25):
        kx = 16 if ky < 21 else 15
        c.px(kx, ky, fs[1])
        if ky in (16, 19, 24):
            c.px(kx + 1, ky, fs[0])
            c.px(kx, ky + 1, fs[4])

    # Deep diagonal crack across shaft + tiny pale yellow-green crustose lichens
    c.line(12, 15, 15, 18, fs[0])
    c.px(13, 17, fs[4])
    for lx, ly, lc in [
        (18, 15, ms[5]), (19, 16, sw[4]),
        (12, 24, ms[5]), (11, 25, ms[4]),
        (19, 32, sw[4]), (20, 32, ms[4]),
        (9, 41, ms[4]),
    ]:
        c.px(lx, ly, lc)

    # Small chipped ceramic/stone water offering cup with rainwater sheen & lone fallen white petal
    c.rect(7, 34, 10, 36, pv[3])
    c.hline(7, 10, 34, wh[3])
    c.hline(8, 9, 34, gl[4])
    c.hline(7, 10, 37, fs[0])
    c.px(21, 35, wh[5])
    c.px(22, 35, wh[3])

    c.save("jp-j17-grave-mossy-old")


# ---------------------------------------------------------------------------
# 3. jp-j17-grave-sotoba-rk (3x3 = 48x48, Class A)
# Row of tall thin weathered wooden Japanese memorial sotoba tablets inscribed
# with brush calligraphy standing behind a stone grave.
# ---------------------------------------------------------------------------
def gen_grave_sotoba_rk() -> None:
    c = PixelCanvas(48, 48)
    ib = P["ibushi"]
    fs = P["flagstone"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    cr = P["cream"]
    st = P["stone"]
    kr = P["kuro"]
    ms = P["moss"]

    # Ground contact shadow
    c.rect(7, 44, 42, 46, kr[1])
    c.hline(8, 41, 46, kr[0])

    # 1) Rear Wooden/Stone Sotoba Holder Frame (Touba-tate, x=6..41, y=15..38)
    # Left and right rear support posts with 3px 3/4 caps
    draw_stone_box_34(
        c, 6, 9, y_top=14, top_depth=3, y_bot=38,
        ramp=ib, outline=ib[0], highlight_idx=5, top_idx=4, front_idx=2, shade_idx=1
    )
    draw_stone_box_34(
        c, 38, 41, y_top=14, top_depth=3, y_bot=38,
        ramp=ib, outline=ib[0], highlight_idx=5, top_idx=4, front_idx=2, shade_idx=1
    )
    # Rear cross-rail behind the sotoba slats
    c.rect(9, 17, 38, 19, wd[2])
    c.hline(9, 38, 17, wd[4])
    c.hline(9, 38, 20, dw[0])

    # 2) Six Tall Memorial Wooden Sotoba Tablets (Gorin-notched slats, x=10..37, y=2..35)
    # Varying heights & wood weathering (fresh pale hinoki, warm cedar, aged greyed wood)
    sotoba_specs = [
        # (x_left, y_tip, body_ramp, hi_col, mid_col, sh_col, outline_col)
        (10, 5, cd, cr[5], cd[5], cd[3], wd[1]),
        (15, 3, cr, cr[6], cr[4], cr[2], wd[1]),
        (20, 2, cd, cd[6], cd[4], cd[2], dw[1]),
        (25, 4, st, st[6], st[4], st[2], fs[0]),   # Aged silver-grey weathered tablet
        (30, 2, cr, cr[6], cd[5], cd[3], wd[1]),
        (35, 6, cd, cd[5], cd[3], wd[3], dw[1]),
    ]
    for sx, sy, _rmp, c_hi, c_mid, c_sh, c_out in sotoba_specs:
        # 4px wide slat (sx .. sx+3)
        # Jewel finial tip (2px wide at sy..sy+1)
        c.hline(sx + 1, sx + 2, sy, c_out)
        c.px(sx + 1, sy + 1, c_hi)
        c.px(sx + 2, sy + 1, c_mid)
        c.px(sx, sy + 1, c_out)
        c.px(sx + 3, sy + 1, c_out)
        # Main tablet shaft down to y=34 with 5-element gorin side notches at sy+3, sy+6, sy+9
        for y in range(sy + 2, 35):
            notched = y in (sy + 3, sy + 6, sy + 9)
            if notched:
                c.px(sx + 1, y, c_hi)
                c.px(sx + 2, y, c_sh)
                c.px(sx, y, c_out)
                c.px(sx + 3, y, TRANSPARENT)
            else:
                c.px(sx, y, c_hi)
                c.px(sx + 1, y, c_mid)
                c.px(sx + 2, y, c_mid if (y % 5 != 0) else c_sh)
                c.px(sx + 3, y, c_out)
        # Crisp dark sumi-ink vertical brush calligraphy strokes down center of each sotoba
        for cy in range(sy + 4, 28, 2):
            if (cy + sx) % 3 != 0:
                c.px(sx + 1, cy, dw[1])
            if (cy + sx) % 4 == 0:
                c.px(sx + 2, cy, kr[1])

    # Front retaining crossbar clamping the sotoba row at y=22..24
    c.rect(8, 22, 39, 24, wd[3])
    c.hline(8, 39, 22, cd[5])
    c.hline(8, 39, 24, dw[1])

    # 3) Foreground Stone Grave Monument in front of the Sotoba Rack (Class A, x=11..36, y=14..45)
    # Base enclosure slab (x=11..36, y=35..45, 5px 3/4 top + 5px front)
    draw_stone_box_34(
        c, 11, 36, y_top=35, top_depth=5, y_bot=45,
        ramp=ib, outline=ib[0], highlight_idx=6, top_idx=4, front_idx=3, shade_idx=2
    )
    # Middle stone pedestal (x=15..32, y=27..37, 5px 3/4 top + 5px front)
    draw_stone_box_34(
        c, 15, 32, y_top=27, top_depth=5, y_bot=37,
        ramp=ib, outline=ib[0], highlight_idx=6, top_idx=5, front_idx=3, shade_idx=2
    )
    # Main stone gravestone shaft (x=18..29, y=14..29, 5px deep 3/4 flat top + front shaft)
    draw_stone_box_34(
        c, 18, 29, y_top=14, top_depth=5, y_bot=29,
        ramp=ib, outline=ib[0], highlight_idx=7, top_idx=5, front_idx=4, shade_idx=2
    )
    # Vertical engraved characters on front stone shaft
    for ky in (20, 22, 23, 25, 26):
        c.px(23, ky, ib[1])
        c.px(24, ky, ib[1] if ky != 23 else ib[6])

    # Small left floral offering & central stone incense block on foreground grave deck
    draw_chrysanthemum_cluster(c, 14, 33, bright=True)
    draw_stone_box_34(
        c, 21, 26, y_top=35, top_depth=3, y_bot=40,
        ramp=ib, outline=ib[0], highlight_idx=6, top_idx=5, front_idx=3, shade_idx=1
    )
    c.rect(22, 38, 25, 39, kr[0])
    c.px(23, 38, ms[4])
    # Moss touches on base corners
    c.px(12, 43, ms[2])
    c.px(13, 44, ms[1])
    c.px(35, 43, ms[2])

    c.save("jp-j17-grave-sotoba-rk")


# ---------------------------------------------------------------------------
# 4. jp-j17-grave-bucket-ld (3x2 = 48x32, Class B)
# Japanese cemetery wooden rack holding stacked pale cedar water buckets (oke)
# and long bamboo ladles for grave cleansing.
# ---------------------------------------------------------------------------
def gen_grave_bucket_ld() -> None:
    c = PixelCanvas(48, 32)
    wd = P["wood"]
    dw = P["darkwood"]
    cd = P["cedar"]
    cr = P["cream"]
    sw = P["straw"]
    ms = P["moss"]
    wh = P["white"]
    kr = P["kuro"]
    gl = P["glass"]

    # Ground contact shadow with front/back post depth offset
    c.rect(5, 27, 44, 29, kr[1])
    c.hline(7, 43, 30, kr[0])

    # 1) Rear Rack Posts (higher & darker for 3/4 depth: y=7..26)
    c.rect(7, 7, 9, 26, dw[2])
    c.vline(7, 7, 26, dw[0])
    c.rect(38, 7, 40, 26, dw[2])
    c.vline(40, 7, 26, dw[0])
    # Rear horizontal bucket rail
    c.rect(9, 14, 38, 16, dw[3])
    c.hline(9, 38, 14, wd[3])

    # 2) Lower Slatted 3/4 Wooden Shelf Deck (x=6..41, y=20..25, 5px deep 3/4 shelf!)
    c.rect(6, 20, 41, 24, wd[4])
    c.box(6, 20, 41, 25, dw[0])
    # Horizontal plank slat gap & front shelf lip highlight
    c.hline(7, 40, 22, dw[2])
    c.hline(7, 40, 24, cd[4])
    c.hline(7, 40, 25, wd[2])

    # 3) Three Pale Hinoki/Cedar Cemetery Buckets (Teoke) on the Rack (x=9..33)
    bucket_xs = [9, 17, 25]
    for idx, bx in enumerate(bucket_xs):
        # Tall wooden U-shaped bail handle rising above bucket (bx+1..bx+5, y=10..15)
        c.vline(bx + 1, 11, 16, cd[4])
        c.vline(bx + 5, 11, 16, wd[2])
        c.hline(bx + 1, bx + 5, 11, cr[5])
        c.hline(bx + 1, bx + 5, 10, wd[1])

        # Bucket cylindrical wooden body (bx..bx+6, y=15..23)
        c.rect(bx, 16, bx + 6, 23, cd[5])
        c.vline(bx, 15, 23, wd[1])
        c.vline(bx + 6, 15, 23, dw[1])
        # Cylindrical shading across wooden staves (left bright -> right shaded)
        c.vline(bx + 1, 16, 22, cr[5])
        c.vline(bx + 2, 16, 22, cd[6])
        c.vline(bx + 4, 16, 22, cd[4])
        c.vline(bx + 5, 16, 22, cd[3])
        # Two dark copper/iron binding hoops
        c.hline(bx + 1, bx + 5, 18, dw[2])
        c.hline(bx + 1, bx + 5, 21, dw[2])
        c.px(bx + 2, 18, kr[3])
        c.px(bx + 2, 21, kr[3])
        c.hline(bx + 1, bx + 5, 23, dw[1])

        # 3/4 Elliptical Bucket Rim & Interior (4px tall ellipse: y=14..17)
        c.hline(bx + 1, bx + 5, 14, cr[5])
        c.hline(bx + 1, bx + 5, 17, cr[6])
        # Bucket #1 holds clean water sheen; #2 & #3 show hollow dark cedar interior + stacked rim
        if idx == 0:
            c.hline(bx + 1, bx + 5, 15, gl[3])
            c.hline(bx + 2, bx + 4, 16, gl[5])
        elif idx == 2:
            # Stacked 2nd bucket rim peeking 2px above!
            c.hline(bx + 1, bx + 5, 13, cr[5])
            c.hline(bx + 1, bx + 5, 15, wd[3])
            c.hline(bx + 2, bx + 4, 16, dw[2])
        else:
            c.hline(bx + 1, bx + 5, 15, wd[3])
            c.hline(bx + 2, bx + 4, 16, dw[2])

    # 4) Long Bamboo Ladles (Hishaku) in Right Holder Slot (x=33..40, y=9..26)
    # Ladle divider bar
    c.vline(33, 14, 24, wd[2])
    # Three angled slender bamboo ladles with cylindrical dipper cups at top/bottom
    # Ladle 1 (cup up at x=34..36, y=12..15, long handle down to y=26)
    c.vline(35, 15, 26, sw[4])
    c.vline(36, 16, 26, ms[3])
    c.rect(34, 12, 36, 14, cd[5])
    c.hline(34, 36, 12, cr[5])
    c.px(35, 13, dw[2])
    # Ladle 2 (taller, cup up at x=37..39, y=10..13, handle down to y=25)
    c.vline(38, 13, 25, sw[5])
    c.rect(37, 10, 39, 12, cd[5])
    c.hline(37, 39, 10, cr[6])
    c.px(38, 11, dw[2])

    # 5) Front Rack Posts (lower base y=29 for crisp 3/4 depth) & Top Rain Eave Roof
    c.rect(5, 8, 7, 29, wd[3])
    c.vline(5, 8, 29, dw[0])
    c.vline(6, 9, 28, cd[4])
    c.hline(5, 7, 29, dw[0])

    c.rect(40, 8, 42, 29, wd[3])
    c.vline(42, 8, 29, dw[0])
    c.vline(41, 9, 28, cd[4])
    c.hline(40, 42, 29, dw[0])

    # Deep 5px 3/4 Top Wooden Rain-Eave Roof Cap (x=4..43, y=3..8)
    c.rect(4, 3, 43, 7, wd[4])
    c.box(4, 3, 43, 8, dw[0])
    c.hline(5, 42, 4, cd[4])
    c.hline(5, 42, 5, wd[4])
    # Shingle plank seams on roof
    for rx in (13, 23, 33):
        c.vline(rx, 4, 6, wd[2])
        c.vline(rx + 1, 4, 6, cd[4])
    # Crisp 1px front eave highlight + 1px under-eave shadow
    c.hline(5, 42, 7, cd[5])
    c.hline(5, 42, 8, dw[1])
    # Moss patches on damp wooden eave corners
    c.hline(5, 8, 4, ms[2])
    c.px(6, 5, ms[3])
    c.hline(39, 42, 4, ms[2])

    # Small vertical white wooden tag ("手桶") mounted cleanly on left front post (doesn't block bucket handle!)
    c.rect(5, 10, 7, 15, wh[5])
    c.box(4, 9, 8, 16, dw[1])
    c.px(6, 11, kr[1])
    c.px(6, 13, kr[1])
    c.px(6, 14, dw[2])

    c.save("jp-j17-grave-bucket-ld")


# ---------------------------------------------------------------------------
# 5. jp-j17-grave-incense-b (2x2 = 32x32, Class B)
# Granite Japanese cemetery offering dish holding smoldering green incense
# sticks sending thin pale smoke beside white floral twigs.
# ---------------------------------------------------------------------------
def gen_grave_incense_b() -> None:
    c = PixelCanvas(32, 32)
    ib = P["ibushi"]
    co = P["concrete"]
    tl = P["tile"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    md = P["midori"]
    fl = P["foliage"]
    og = P["orange"]
    rd = P["red"]
    yl = P["yellow"]
    ms = P["moss"]
    kr = P["kuro"]
    gl = P["glass"]

    # Ground contact shadow
    c.rect(4, 27, 29, 29, kr[1])
    c.hline(5, 28, 30, kr[0])

    # 1) Carved Granite Offering Tray Plinth (x=3..28, y=15..28)
    # Deep 8px 3/4 rectangular stone top tray (y=15..22) + 6px chiseled front base (y=23..28)
    draw_stone_box_34(
        c, 3, 28, y_top=15, top_depth=8, y_bot=28,
        ramp=ib, outline=ib[0], highlight_idx=6, top_idx=4, front_idx=3, shade_idx=1
    )
    # Recessed inner tray bed on the 3/4 top surface
    c.rect(5, 17, 26, 20, ib[3])
    c.hline(5, 26, 16, ib[2])
    c.hline(5, 26, 21, ib[5])
    # Subtle carved front foot cutout & corner moss
    c.rect(11, 26, 20, 27, ib[1])
    c.hline(11, 20, 28, kr[1])
    c.px(4, 26, ms[2])
    c.px(5, 27, ms[1])
    c.px(27, 27, ms[1])

    # 2) Ceramic/Stone Incense Bowl (Koro) on Left-Center of Plinth (x=5..16, y=11..21)
    # Rounded pot belly
    c.ellipse_fill(10.5, 17.2, 5.4, 3.6, tl[1])
    c.ellipse_fill(10.5, 17.0, 4.6, 3.0, tl[2])
    c.hline(7, 10, 17, tl[4])
    c.hline(8, 11, 18, tl[3])
    # 3/4 Elliptical Rim & Pale Incense Ash Bed (rx=4.8, ry=2.2 at cy=14.0 -> 5px deep ellipse!)
    c.ellipse_fill(10.5, 14.0, 5.0, 2.4, tl[0])
    c.ellipse_fill(10.5, 14.0, 4.2, 1.8, co[5])
    c.hline(8, 13, 14, wh[4])
    c.hline(7, 13, 16, tl[5])

    # Smoldering Bundle of Green Japanese Senko Incense Sticks (x=8..13, y=7..14)
    # Slight fan of 4 thin sticks planted into the ash
    c.line(9, 13, 8, 8, md[4])
    c.vline(10, 7, 14, md[5])
    c.vline(11, 8, 14, fl[4])
    c.line(12, 13, 13, 9, md[3])
    # Tiny glowing red/amber smoldering tips
    c.px(8, 8, og[4])
    c.px(10, 7, yl[5])
    c.px(10, 8, rd[4])
    c.px(11, 8, og[5])
    c.px(13, 9, rd[3])

    # Thin Eerie Pale Smoke Wisps curling upward (y=1..6)
    for sx, sy, scol in [
        (9, 6, cw[4]), (10, 5, wh[5]), (11, 5, cw[3]),
        (11, 4, cw[4]), (12, 3, wh[4]),
        (10, 2, cw[4]), (11, 2, cw[3]),
        (9, 1, cw[2]), (10, 1, cw[3]),
    ]:
        c.px(sx, sy, scol)

    # 3) Small White Porcelain Water Offering Cup (Mizutama, x=17..21, y=12..17)
    c.rect(17, 13, 21, 16, wh[4])
    c.vline(17, 13, 16, wh[1])
    c.vline(21, 13, 16, wh[1])
    c.hline(18, 20, 17, wh[1])
    c.hline(18, 20, 12, wh[6])
    c.hline(18, 20, 13, gl[5])  # Clear water surface in 3/4 cup mouth
    c.px(18, 15, wh[6])

    # 4) White Floral Twigs (Shikimi leaves + White Chrysanthemums, x=17..27, y=16..22)
    for fx, fy, fcol in [
        (16, 19, fl[2]), (17, 18, fl[3]), (18, 20, fl[1]), (25, 17, fl[2]),
        (26, 18, fl[3]), (27, 19, fl[1]), (24, 21, fl[2]), (19, 21, md[2]),
    ]:
        c.px(fx, fy, fcol)
    # Crisp white chrysanthemum blossom + buds lying on the offering stone
    for px_x, px_y, pcol in [
        (20, 17, wh[6]), (21, 17, cr[5]), (22, 17, wh[5]),
        (19, 18, wh[5]), (20, 18, cr[6]), (21, 18, yl[4]), (22, 18, wh[6]), (23, 18, wh[3]),
        (20, 19, wh[4]), (21, 19, wh[6]), (22, 19, cr[4]),
        (24, 19, cr[5]), (25, 19, wh[6]), (24, 20, wh[4]), (25, 20, cr[4]),
    ]:
        c.px(px_x, px_y, pcol)

    c.save("jp-j17-grave-incense-b")


# ---------------------------------------------------------------------------
# 6. jp-j17-grave-water-wel (3x3 = 48x48, Class A)
# Weathered stone Japanese temple cemetery water-tap trough with brass faucet,
# mossy basin and waiting wooden bucket.
# ---------------------------------------------------------------------------
def gen_grave_water_wel() -> None:
    c = PixelCanvas(48, 48)
    fs = P["flagstone"]
    st = P["stone"]
    ib = P["ibushi"]
    pv = P["pavement"]
    kr = P["kuro"]
    ms = P["moss"]
    fl = P["foliage"]
    tl = P["teal"]
    gl = P["glass"]
    yl = P["yellow"]
    og = P["orange"]
    cd = P["cedar"]
    cr = P["cream"]
    wd = P["wood"]
    dw = P["darkwood"]
    sw = P["straw"]

    # 1) Damp Flagstone Apron & Iron Drainage Grate Base (x=4..44, y=35..46)
    c.rect(6, 44, 45, 46, kr[1])
    c.rect(5, 36, 43, 44, pv[2])
    c.box(5, 36, 43, 45, pv[0])
    c.hline(6, 42, 37, pv[3])
    c.hline(6, 42, 44, pv[1])
    # Cast-iron drainage grate in front of basin (x=13..25, y=40..43)
    c.rect(13, 40, 25, 43, kr[0])
    c.box(13, 40, 25, 43, ib[2])
    for gx in range(15, 24, 2):
        c.vline(gx, 41, 42, ib[3])
    # Damp dark water splash stain around grate
    c.hline(11, 27, 39, pv[1])
    c.px(26, 41, gl[2])
    c.px(27, 42, pv[1])

    # 2) Rear Upright Stone Water-Tap Column (Suisen-chuu, x=14..26, y=3..20)
    # 5px deep 3/4 rectangular stone cap (y=3..7) + vertical stone shaft (y=8..20)
    draw_stone_box_34(
        c, 14, 26, y_top=3, top_depth=5, y_bot=20,
        ramp=ib, outline=ib[0], highlight_idx=6, top_idx=5, front_idx=3, shade_idx=2
    )
    # Moss cushion perched on top-left of tap column cap
    for mx, my, mc in [
        (15, 4, ms[3]), (16, 4, ms[4]), (17, 4, ms[3]), (15, 5, ms[2]), (16, 5, ms[3]),
        (15, 6, ms[1]), (24, 6, ms[2]), (25, 7, ms[1]),
    ]:
        c.px(mx, my, mc)

    # 3) Main Heavy Carved Stone Water Trough Basin (Mizubachi, x=6..33, y=17..39, Class A)
    # Deep 10px 3/4 rectangular stone rim & water plane (y=17..26) + 12px rough stone front (y=27..38)
    draw_stone_box_34(
        c, 6, 33, y_top=17, top_depth=10, y_bot=38,
        ramp=fs, outline=fs[0], highlight_idx=5, top_idx=4, front_idx=3, shade_idx=1
    )
    # Inner recessed water cavity (x=9..30, y=19..24) showing 3/4 interior back stone wall + deep water!
    c.rect(9, 19, 30, 24, tl[1])
    c.hline(9, 30, 19, fs[1])   # Inner north wall shadow
    c.hline(9, 30, 20, fs[2])   # Inner north stone rim submerged
    c.vline(9, 19, 24, fs[1])
    c.vline(30, 19, 24, fs[1])
    # Clear dark-teal temple water surface with concentric drip ripple under faucet
    c.rect(10, 21, 29, 24, tl[2])
    c.hline(11, 28, 22, gl[3])
    c.hline(17, 23, 22, gl[5])  # Ripple highlight ring
    c.px(16, 23, gl[4])
    c.px(24, 23, gl[4])
    c.hline(18, 22, 24, gl[4])
    c.px(20, 22, tl[1])         # Drop impact center

    # Antique Tarnished Brass Faucet (Jaguchi) projecting from column over basin (x=18..22, y=11..21)
    c.rect(19, 11, 21, 13, ib[1])   # Escutcheon flange
    c.hline(18, 22, 11, yl[4])      # T-handle valve top
    c.px(20, 10, yl[5])
    c.rect(19, 13, 21, 15, yl[3])   # Brass pipe neck
    c.px(19, 13, yl[5])
    c.px(21, 14, og[2])
    c.rect(20, 15, 21, 17, yl[4])   # Downward spout nozzle
    c.px(21, 16, og[3])
    # Glistening falling water trickle into basin
    c.px(20, 18, gl[6])
    c.px(20, 20, gl[5])
    c.px(20, 21, gl[6])

    # Carved masonry texture & thick damp moss draping down the stone trough front (y=26..38)
    c.vline(19, 28, 37, fs[2])
    c.hline(8, 31, 33, fs[2])
    trough_moss = [
        (7, 26, ms[3]), (8, 26, ms[4]), (9, 27, ms[3]), (7, 27, ms[2]), (8, 28, ms[2]),
        (7, 29, ms[1]), (7, 30, fl[1]),
        (13, 27, ms[2]), (14, 27, ms[3]), (14, 28, ms[2]), (15, 28, ms[1]),
        (26, 26, ms[3]), (27, 26, ms[4]), (28, 27, ms[3]), (29, 27, ms[2]),
        (27, 28, ms[2]), (28, 29, ms[3]), (29, 29, ms[1]), (28, 30, fl[2]), (28, 31, ms[1]),
        (7, 36, ms[2]), (8, 37, ms[3]), (9, 37, ms[2]), (10, 37, ms[1]),
        (29, 36, ms[1]), (30, 37, ms[2]), (31, 37, ms[3]), (32, 36, ms[1]),
    ]
    for mx, my, mc in trough_moss:
        c.px(mx, my, mc)

    # Bamboo Ladle (Hishaku) resting diagonally across the right stone rim (x=25..35, y=16..21)
    c.line(27, 19, 35, 16, sw[5])
    c.line(27, 20, 35, 17, sw[3])
    c.rect(25, 18, 28, 20, cd[5])
    c.hline(25, 28, 18, cr[6])
    c.px(26, 19, dw[2])

    # 4) Waiting Pale Cedar Wooden Bucket (Teoke) on Right Flagstone (x=34..42, y=25..41)
    # Tall wooden U-handle
    c.vline(35, 25, 31, cd[5])
    c.vline(41, 25, 31, wd[2])
    c.hline(35, 41, 25, cr[5])
    c.hline(35, 41, 24, wd[1])
    # Wooden stave cylinder (x=34..42, y=31..41)
    c.rect(34, 31, 42, 40, cd[5])
    c.vline(34, 30, 40, wd[1])
    c.vline(42, 30, 40, dw[0])
    c.vline(35, 32, 39, cr[5])
    c.vline(36, 32, 39, cd[6])
    c.vline(40, 32, 39, cd[3])
    c.vline(41, 32, 39, wd[3])
    # Dark copper hoops
    c.hline(35, 41, 34, dw[2])
    c.hline(35, 41, 38, dw[2])
    c.hline(34, 42, 41, dw[0])
    # 4px deep 3/4 elliptical water-filled bucket mouth (y=29..32)
    c.hline(35, 41, 29, cr[5])
    c.hline(35, 41, 30, gl[4])
    c.hline(36, 40, 31, gl[5])
    c.hline(35, 41, 32, cr[6])

    c.save("jp-j17-grave-water-wel")


# ---------------------------------------------------------------------------
# 7. jp-j17-grave-jizo-row (4x2 = 64x32, Class B)
# Row of four small weathered stone Japanese Jizo bodhisattva statues wearing
# faded crimson cloth bibs on a mossy stone ledge.
# ---------------------------------------------------------------------------
def gen_grave_jizo_row() -> None:
    c = PixelCanvas(64, 32)
    fs = P["flagstone"]
    ib = P["ibushi"]
    st = P["stone"]
    rd = P["red"]
    ak = P["aka"]
    mp = P["maple"]
    ms = P["moss"]
    fl = P["foliage"]
    kr = P["kuro"]
    wh = P["white"]
    cr = P["cream"]
    yl = P["yellow"]

    # Ground contact shadow
    c.rect(4, 28, 61, 30, kr[1])
    c.hline(6, 60, 30, kr[0])

    # 1) Long Weathered Mossy Stone Pedestal Ledge (x=3..60, y=19..29)
    # 5px deep 3/4 stone platform top (y=19..23) + 5px block-jointed front face (y=24..28)
    draw_stone_box_34(
        c, 3, 60, y_top=19, top_depth=5, y_bot=28,
        ramp=fs, outline=fs[0], highlight_idx=5, top_idx=4, front_idx=2, shade_idx=1
    )
    # Vertical ashlar block joints along front stone wall
    for jx in (17, 31, 46):
        c.vline(jx, 24, 27, fs[0])
        c.vline(jx + 1, 24, 27, fs[3])

    # Damp moss clusters across ledge corners & mortar joints
    for mx, my, mc in [
        (4, 20, ms[3]), (5, 20, ms[4]), (6, 21, ms[2]), (4, 25, ms[2]), (5, 26, ms[3]), (6, 27, ms[1]),
        (16, 26, ms[2]), (17, 27, ms[1]), (18, 27, ms[2]),
        (30, 22, ms[3]), (31, 23, ms[2]), (31, 27, ms[1]), (32, 26, ms[2]),
        (45, 26, ms[1]), (46, 27, ms[2]),
        (57, 20, ms[2]), (58, 21, ms[3]), (59, 22, ms[2]), (58, 26, ms[2]), (59, 27, ms[1]),
    ]:
        c.px(mx, my, mc)

    # 2) Four Small Stone Jizo Bodhisattva Statues (cx = 11, 24, 38, 51)
    # Unmistakable carved grey stone statues (~18px tall) with lotus bases & crimson cloth bibs
    jizo_centers = [
        (11, False, "pray"),    # #1 Bare stone head, praying hands
        (24, True, "staff"),    # #2 Faded red knitted cap (zukin) + tiny pewter shakujo staff
        (38, False, "jewel"),   # #3 Bare mossy stone head, holding wish jewel
        (51, False, "pray"),    # #4 Slightly smaller/older mossy stone Jizo
    ]

    for idx, (cx, has_cap, pose) in enumerate(jizo_centers):
        y_off = 1 if idx == 3 else 0  # Subtle organic height variation on statue #4

        # Carved Stone Lotus Pedestal Ring on top of the 3/4 ledge (cx-4..cx+4, y=18..21)
        c.rect(cx - 4, 19, cx + 4, 21, ib[3])
        c.hline(cx - 3, cx + 3, 18, ib[4])
        c.hline(cx - 4, cx + 4, 21, ib[0])
        c.px(cx - 4, 20, ib[0])
        c.px(cx + 4, 20, ib[0])
        # Lotus petal notches
        for lx in (cx - 2, cx, cx + 2):
            c.px(lx, 19, ib[5])
            c.px(lx, 20, ib[2])
        # Cast shadow to bottom-right on stone ledge
        c.px(cx + 5, 20, fs[2])
        c.px(cx + 5, 21, fs[1])

        # Lower Stone Robed Body (cx-3..cx+3, y=11+y_off..18)
        c.rect(cx - 3, 11 + y_off, cx + 3, 18, ib[3])
        c.vline(cx - 4, 12 + y_off, 18, ib[0])
        c.vline(cx + 4, 12 + y_off, 18, ib[0])
        c.vline(cx - 3, 12 + y_off, 18, ib[5])  # Left lit robe fold
        c.vline(cx + 3, 12 + y_off, 18, ib[2])  # Right shaded robe fold
        c.px(cx, 17, ib[2])

        # Faded Crimson Cloth Bib (Yodarekake, cx-3..cx+3, y=11+y_off..15+y_off)
        bib_hi = rd[4] if idx % 2 == 0 else ak[4]
        bib_mid = rd[3] if idx % 2 == 0 else mp[4]
        bib_sh = rd[1] if idx % 2 == 0 else mp[2]
        c.hline(cx - 3, cx + 3, 11 + y_off, bib_mid)
        c.hline(cx - 3, cx + 2, 12 + y_off, bib_hi)
        c.px(cx + 3, 12 + y_off, bib_sh)
        c.hline(cx - 2, cx + 2, 13 + y_off, bib_mid)
        c.px(cx - 2, 13 + y_off, bib_hi)
        c.px(cx + 2, 13 + y_off, bib_sh)
        c.hline(cx - 1, cx + 1, 14 + y_off, bib_mid)
        c.px(cx, 15 + y_off, bib_sh)

        # Carved Stone Hands / Pose Details over lower bib
        if pose == "pray":
            c.px(cx, 14 + y_off, ib[6])
            c.px(cx, 15 + y_off, ib[4])
        elif pose == "jewel":
            c.px(cx, 14 + y_off, cw_col := cr[5])
            c.px(cx - 1, 15 + y_off, ib[5])
        elif pose == "staff":
            c.px(cx + 1, 14 + y_off, ib[5])
            # Tiny metal shakujo staff held upright on Jizo #2's right side (cx+4, y=8..19)
            c.vline(cx + 5, 9, 19, st[3])
            c.px(cx + 5, 7, yl[4])
            c.px(cx + 4, 8, yl[3])
            c.px(cx + 6, 8, yl[2])

        # Rounded 3/4 Spherical Stone Head (cx-3..cx+3, y=4+y_off..10+y_off)
        hy = 4 + y_off
        c.hline(cx - 2, cx + 2, hy - 1, ib[0])
        c.rect(cx - 3, hy, cx + 3, hy + 6, ib[4])
        c.vline(cx - 4, hy + 1, hy + 5, ib[0])
        c.vline(cx + 4, hy + 1, hy + 5, ib[0])
        c.px(cx - 3, hy, ib[0])
        c.px(cx + 3, hy, ib[0])
        c.px(cx - 3, hy + 6, ib[0])
        c.px(cx + 3, hy + 6, ib[0])

        # 3/4 Top Cranium Highlight (shows clear 3/4 top dome!)
        c.hline(cx - 2, cx + 1, hy, ib[6])
        c.hline(cx - 2, cx, hy + 1, ib[6])
        c.vline(cx + 2, hy + 1, hy + 5, ib[3])
        c.vline(cx + 3, hy + 1, hy + 5, ib[2])
        c.hline(cx - 2, cx + 2, hy + 6, ib[2])

        if has_cap:
            # Faded crimson knitted Jizo cap (zukin) over top cranium dome
            c.hline(cx - 2, cx + 2, hy, rd[3])
            c.hline(cx - 3, cx + 2, hy + 1, rd[4])
            c.px(cx + 3, hy + 1, rd[2])
            c.hline(cx - 3, cx + 3, hy + 2, rd[2])
            c.px(cx - 2, hy, rd[4])
        elif idx in (2, 3):
            # Tiny green moss patch on weathered stone cranium
            c.px(cx + 1, hy, ms[3])
            c.px(cx + 2, hy + 1, ms[2])

        # Serene closed carved stone eyes
        c.px(cx - 2, hy + 4, ib[1])
        c.px(cx - 1, hy + 4, ib[2])
        c.px(cx + 1, hy + 4, ib[1])
        c.px(cx + 2, hy + 4, ib[2])

    # 3) Tiny Offerings Placed Between Jizo Statues on the Ledge
    # Small stacked 3-pebble Sai-no-kawara stone cairn at x=17..18
    c.hline(17, 18, 21, st[3])
    c.hline(17, 18, 20, st[4])
    c.px(17, 19, st[6])
    # Tiny white porcelain offering cup at x=31..32
    c.rect(31, 20, 32, 21, wh[5])
    c.px(31, 20, wh[6])
    # Single wilted white chrysanthemum blossom at x=44..45
    c.px(44, 21, fl[2])
    c.px(45, 20, wh[6])
    c.px(44, 20, cr[4])

    c.save("jp-j17-grave-jizo-row")


# ---------------------------------------------------------------------------
# 8. jp-j17-grave-gate-arch (4x3 = 64x48, Class A)
# Eerie twilight Japanese hillside cemetery stone pillars and ajar rusted iron
# entrance gate arch with mossy lanterns. Open walkthrough, NO people.
# ---------------------------------------------------------------------------
def gen_grave_gate_arch() -> None:
    c = PixelCanvas(64, 48)
    ib = P["ibushi"]
    fs = P["flagstone"]
    pv = P["pavement"]
    st = P["steel"]
    ch = P["cha"]
    br = P["brick"]
    dw = P["darkwood"]
    cr = P["cream"]
    ms = P["moss"]
    fl = P["foliage"]
    og = P["orange"]
    yl = P["yellow"]
    kr = P["kuro"]

    # 1) Low Walkable Stone Threshold Stepping Stones & Pillar Shadows (Open Center x=19..44!)
    # Left & right pillar ground shadows
    c.rect(4, 43, 19, 46, kr[1])
    c.rect(45, 43, 60, 46, kr[1])
    # Subtle low-contrast flat threshold curb stones across entrance (y=40..44)
    for sx, sw_w in [(19, 5), (25, 6), (32, 6), (39, 5)]:
        c.rect(sx, 41, sx + sw_w, 43, pv[2])
        c.hline(sx, sx + sw_w, 40, pv[3])
        c.hline(sx, sx + sw_w, 44, pv[1])
    c.px(24, 42, ms[1])
    c.px(38, 43, ms[2])

    # 2) Twin Heavy Coursed Granite Gate Pillars (Left x=5..17, Right x=46..58)
    for side, px1, px2 in [("L", 5, 17), ("R", 46, 58)]:
        # Wider lower stone plinth base (px1-1..px2+1, y=36..44, 4px 3/4 step)
        draw_stone_box_34(
            c, px1 - 1, px2 + 1, y_top=36, top_depth=4, y_bot=44,
            ramp=fs, outline=fs[0], highlight_idx=5, top_idx=3, front_idx=2, shade_idx=1
        )
        # Main coursed granite pillar shaft (px1..px2, y=16..38)
        c.rect(px1, 16, px2, 38, ib[3])
        c.vline(px1, 16, 38, ib[0])
        c.vline(px2, 16, 38, ib[0])
        c.vline(px1 + 1, 17, 37, ib[5])
        c.vline(px2 - 1, 17, 37, ib[2])
        c.hline(px1, px2, 38, ib[0])
        # Horizontal ashlar stone course seams
        for cy in (21, 27, 33):
            c.hline(px1 + 1, px2 - 1, cy, ib[1])
            c.hline(px1 + 1, px2 - 2, cy + 1, ib[4])

        # Overhanging 5px deep 3/4 Stone Pillar Capital (px1-1..px2+1, y=11..16)
        draw_stone_box_34(
            c, px1 - 1, px2 + 1, y_top=11, top_depth=5, y_bot=17,
            ramp=ib, outline=ib[0], highlight_idx=6, top_idx=5, front_idx=3, shade_idx=1
        )
        # Eave shadow directly under overhanging capital
        c.hline(px1 + 1, px2 - 1, 18, ib[1])

        # Moss draping over pillar capitals & base corners
        c.hline(px1, px1 + 4, 12, ms[3])
        c.hline(px1 + 1, px1 + 3, 13, ms[4])
        c.px(px2 - 2, 13, ms[2])
        c.px(px2 - 1, 14, ms[3])
        c.px(px1 + 1, 35, ms[2])
        c.px(px2 - 1, 42, ms[2])
        c.px(px2, 43, ms[1])

        # 3) Mossy Stone Finial Lanterns perched atop each Gate Pillar (y=2..12)
        lx = px1 + 2
        # Lantern base on pillar cap
        c.rect(lx + 1, 10, lx + 7, 12, ib[3])
        c.hline(lx + 1, lx + 7, 12, ib[0])
        # Glowing firebox (lx+2..lx+6, y=6..9)
        c.rect(lx + 2, 6, lx + 6, 9, ib[1])
        if side == "L":
            c.rect(lx + 3, 7, lx + 5, 9, og[4])
            c.px(lx + 4, 8, yl[5])
        else:
            # Right lantern dimmer flickering twilight ember
            c.rect(lx + 3, 7, lx + 5, 9, og[2])
            c.px(lx + 4, 8, og[4])
        # 4px deep 3/4 miniature stone lantern pagoda cap (lx..lx+8, y=3..6)
        draw_stone_box_34(
            c, lx, lx + 8, y_top=3, top_depth=3, y_bot=6,
            ramp=fs, outline=fs[0], highlight_idx=5, top_idx=4, front_idx=2, shade_idx=1
        )
        c.hline(lx + 3, lx + 5, 2, fs[3])
        c.px(lx + 4, 1, fs[4])
        c.px(lx + 6, 4, ms[3])
        c.px(lx + 7, 4, ms[2])

    # Weathered Wooden Cemetery Name Plaque on Left Pillar ("霊園" vertical tablet, x=9..13, y=20..32)
    c.rect(9, 20, 13, 32, dw[2])
    c.box(9, 20, 13, 32, dw[0])
    c.vline(10, 21, 31, dw[4])
    for ky in (22, 24, 25, 27, 29, 30):
        c.px(11, ky, cr[4])

    # 4) Rusted Wrought-Iron Overhead Archway Crest (x=17..46, y=3..15) — completely open background!
    for x in range(17, 47):
        t = (x - 31.5) / 15.0
        ay = int(round(5.0 + 6.5 * (t * t)))  # Smooth arch rising to y=5 at center
        by = ay + 4                           # Lower parallel arch bar
        # Outer & lower iron arch ribs with rust patina
        col_top = ch[3] if (x % 5 == 0) else st[2]
        col_bot = br[2] if (x % 4 == 1) else st[1]
        c.px(x, ay, col_top)
        c.px(x, ay + 1, st[0])
        c.px(x, by, col_bot)
        # Vertical wrought-iron filigree pickets & spear finials between arch ribs
        if x % 3 == 0:
            c.vline(x, ay + 1, by, st[1])
            c.px(x, ay - 1, st[2] if (x % 6 == 0) else ch[2])
            if x % 6 == 0:
                c.px(x, ay - 2, st[3])

    # Central wrought-iron cemetery crest medallion at apex (x=29..34, y=3..10)
    c.box(29, 4, 34, 9, st[1])
    c.hline(30, 33, 3, st[3])
    c.hline(30, 33, 10, st[0])
    c.px(31, 6, ch[3])
    c.px(32, 7, ch[4])
    c.px(31, 2, st[3])
    c.px(32, 2, st[2])

    # 5) Ajar Rusted Double Wrought-Iron Gate Leaves (Open Walkthrough Gap x=28..34!)
    # Left iron gate leaf swung inward/back into cemetery (x=18..27, angled slightly up-right)
    for gx in range(18, 28):
        shift = (gx - 18) // 3  # 0..3px 3/4 inward swing perspective!
        gy_top = 18 - shift
        gy_mid = 27 - shift
        gy_bot = 39 - shift
        # Top & bottom rusted horizontal iron rails
        c.px(gx, gy_top, st[2] if gx % 3 else ch[3])
        c.px(gx, gy_top + 1, st[0])
        c.px(gx, gy_mid, ch[2] if gx % 2 else st[1])
        c.px(gx, gy_bot, st[1])
        c.px(gx, gy_bot + 1, st[0])
        # Vertical iron spear bars (every 2-3px, transparent gaps between bars!)
        if gx in (18, 20, 23, 25, 27):
            bar_col = st[1] if gx != 23 else ch[2]
            c.vline(gx, gy_top - 2, gy_bot + 1, bar_col)
            c.px(gx, gy_top - 3, st[3])  # Spear tip
            if gx == 27:
                c.vline(gx + 1, gy_top, gy_bot, st[0])

    # Right iron gate leaf swung slightly forward/outward (x=35..45, angled slightly down-left)
    for gx in range(35, 46):
        shift = (45 - gx) // 4  # 0..2px outward ajar angle!
        gy_top = 18 + shift
        gy_mid = 28 + shift
        gy_bot = 40 + shift
        c.px(gx, gy_top, st[2] if gx % 4 else ch[4])
        c.px(gx, gy_top + 1, st[0])
        c.px(gx, gy_mid, st[1] if gx % 3 else br[2])
        c.px(gx, gy_bot, st[1])
        c.px(gx, gy_bot + 1, st[0])
        if gx in (35, 37, 40, 42, 45):
            bar_col = st[1] if gx != 37 else ch[2]
            c.vline(gx, gy_top - 2, gy_bot + 1, bar_col)
            c.px(gx, gy_top - 3, st[3])
            if gx == 35:
                c.vline(gx - 1, gy_top, gy_bot, st[0])

    # Unlatched dangling rusted iron chain hanging from left gate edge (x=27..28, y=26..33)
    c.px(28, 26, st[3])
    c.px(28, 27, ch[3])
    c.px(29, 28, st[2])
    c.px(29, 29, st[0])
    c.px(28, 30, ch[2])
    c.px(28, 31, st[1])

    c.save("jp-j17-grave-gate-arch")


# ---------------------------------------------------------------------------
# 9. jp-j17-grave-lantern-m (2x3 = 32x48, Class A)
# Tall moss-covered weathered Japanese stone cemetery toro lantern glowing with
# a dim pale-amber candle flame inside.
# ---------------------------------------------------------------------------
def gen_grave_lantern_m() -> None:
    c = PixelCanvas(32, 48)
    fs = P["flagstone"]
    ib = P["ibushi"]
    st = P["stone"]
    ms = P["moss"]
    fl = P["foliage"]
    og = P["orange"]
    yl = P["yellow"]
    cr = P["cream"]
    kr = P["kuro"]

    # Ground contact shadow
    c.rect(7, 44, 27, 46, kr[1])
    c.hline(8, 26, 46, kr[0])

    # 1) Lower Carved Hexagonal/Stepped Stone Base (Kiso, x=6..25, y=36..45)
    # 5px deep 3/4 stone base deck (y=36..40) + 5px carved front riser (y=41..45)
    draw_stone_box_34(
        c, 6, 25, y_top=36, top_depth=5, y_bot=45,
        ramp=fs, outline=fs[0], highlight_idx=5, top_idx=3, front_idx=2, shade_idx=1
    )
    # Chamfered hexagonal corners & creeping ground moss
    c.px(6, 36, TRANSPARENT)
    c.px(25, 36, TRANSPARENT)
    c.px(7, 36, fs[0])
    c.px(24, 36, fs[0])
    for mx, my, mc in [
        (7, 38, ms[3]), (8, 39, ms[4]), (9, 39, ms[2]), (7, 42, ms[2]), (8, 43, ms[3]), (9, 44, ms[1]),
        (22, 39, ms[2]), (23, 38, ms[3]), (23, 43, ms[2]), (24, 44, ms[1]),
    ]:
        c.px(mx, my, mc)

    # 2) Cylindrical Stone Pillar Shaft (Sao, x=12..19, y=22..38)
    c.rect(12, 22, 19, 38, ib[3])
    c.vline(11, 23, 37, ib[0])
    c.vline(20, 23, 37, ib[0])
    c.hline(12, 19, 38, ib[0])
    # Cylindrical left-to-right stone shading
    c.vline(12, 23, 37, ib[5])
    c.vline(13, 23, 37, ib[4])
    c.vline(18, 23, 37, ib[2])
    c.vline(19, 23, 37, ib[1])
    # Central carved stone nodal ring (Fushi, y=29..31)
    c.rect(11, 29, 20, 31, ib[4])
    c.hline(11, 20, 29, ib[5])
    c.hline(11, 20, 31, ib[1])
    c.px(10, 30, ib[0])
    c.px(21, 30, ib[0])
    # Climbing moss patch on shaft
    c.px(17, 33, ms[2])
    c.px(18, 32, ms[3])
    c.px(18, 34, ms[1])

    # 3) Middle Carved Lotus Platform (Chuudai, x=8..23, y=18..23)
    draw_stone_box_34(
        c, 8, 23, y_top=18, top_depth=3, y_bot=23,
        ramp=ib, outline=ib[0], highlight_idx=6, top_idx=4, front_idx=3, shade_idx=1
    )
    # Warm amber bounce light spilling onto front lip of Chuudai!
    c.hline(13, 18, 19, cr[4])
    c.hline(12, 19, 20, st[6])
    # Carved lotus petals along Chuudai underside
    for lx in (10, 13, 16, 19, 21):
        c.px(lx, 21, ib[5])
        c.px(lx, 22, ib[2])

    # 4) Stone Firebox Chamber (Hibukuro, x=9..22, y=11..19) with Dim Pale-Amber Candle Flame
    c.rect(9, 11, 22, 18, ib[2])
    c.vline(9, 11, 18, ib[0])
    c.vline(22, 11, 18, ib[0])
    c.vline(10, 12, 18, ib[4])
    c.vline(21, 12, 18, ib[1])
    c.hline(9, 22, 18, ib[1])

    # Glowing lattice firebox window (x=12..19, y=12..17)
    c.rect(12, 12, 19, 17, og[2])
    c.rect(13, 13, 18, 17, og[3])
    c.rect(14, 13, 17, 16, og[4])
    # Tiny flickering pale-amber candle flame & ivory wax stub inside
    c.px(15, 17, cr[4])
    c.px(16, 17, cr[3])
    c.px(15, 15, yl[5])
    c.px(16, 15, yl[4])
    c.px(15, 14, cr[6])   # Bright pale-amber flame core
    c.px(16, 14, yl[5])
    c.px(15, 13, yl[4])
    # Subtle stone lattice side bars framing the glow
    c.vline(12, 12, 17, st[2])
    c.vline(19, 12, 17, st[1])

    # 5) Heavy Overhanging Moss-Covered 3/4 Pagoda Stone Roof (Kasa & Houju, x=4..27, y=1..12)
    # Deep 7px 3/4 sloped stone pagoda roof (y=5..11) showing full upper planes & upturned eaves!
    c.rect(8, 5, 23, 7, fs[4])
    c.rect(6, 7, 25, 9, fs[3])
    c.rect(4, 9, 27, 11, fs[3])
    # Crisp non-black dark stone roof silhouette & upturned warabi-te scroll tips at x=4, x=27
    c.hline(9, 22, 4, fs[0])
    c.hline(6, 8, 6, fs[0])
    c.hline(23, 25, 6, fs[0])
    c.hline(4, 5, 8, fs[0])
    c.hline(26, 27, 8, fs[0])
    c.px(3, 8, fs[0])
    c.px(28, 8, fs[0])
    c.px(4, 7, fs[4])     # Left upturned scroll tip
    c.px(27, 7, fs[2])    # Right upturned scroll tip
    c.vline(4, 8, 11, fs[0])
    c.vline(27, 8, 11, fs[0])

    # Left-lit 3/4 roof slope & hip ridge highlights
    c.hline(9, 15, 5, fs[5])
    c.hline(7, 15, 7, fs[5])
    c.hline(5, 14, 9, fs[4])
    c.line(8, 10, 13, 5, ib[6])   # Left hip ridge highlight
    c.line(23, 10, 18, 5, fs[2])  # Right hip ridge shade
    # Crisp 1px front eave lip at y=10 + dark eave shadow at y=11
    c.hline(5, 26, 10, ib[5])
    c.hline(5, 26, 11, fs[0])
    c.hline(10, 21, 12, ib[1])

    # Thick Plush Dark-Green Moss Blanket draped across right & upper stone roof slopes
    roof_moss = [
        (16, 5, ms[3]), (17, 5, ms[4]), (18, 5, ms[3]), (19, 5, ms[2]),
        (15, 6, ms[3]), (16, 6, ms[5]), (17, 6, ms[4]), (18, 6, ms[3]), (19, 6, ms[3]), (20, 6, ms[2]),
        (17, 7, ms[4]), (18, 7, ms[3]), (19, 7, ms[4]), (20, 7, ms[3]), (21, 7, ms[2]), (22, 7, ms[2]),
        (18, 8, ms[3]), (19, 8, ms[2]), (20, 8, ms[3]), (21, 8, ms[4]), (22, 8, ms[3]), (23, 8, ms[2]), (24, 8, ms[1]),
        (20, 9, ms[2]), (21, 9, ms[3]), (22, 9, ms[2]), (23, 9, fl[2]), (24, 9, ms[2]), (25, 9, ms[1]),
        (21, 10, ms[2]), (22, 10, ms[3]), (23, 10, ms[1]),
        # Small moss tuft on left eave
        (6, 9, ms[3]), (7, 9, ms[4]), (8, 9, ms[2]), (7, 10, ms[2]),
    ]
    for mx, my, mc in roof_moss:
        c.px(mx, my, mc)

    # Top Lotus-Bud Stone Finial (Houju, x=13..18, y=1..4)
    c.hline(13, 18, 4, ib[4])
    c.rect(14, 2, 17, 3, ib[5])
    c.px(14, 2, ib[6])
    c.px(17, 3, ib[2])
    c.hline(15, 16, 1, ib[6])
    c.px(13, 3, fs[0])
    c.px(18, 3, fs[0])

    c.save("jp-j17-grave-lantern-m")


# ---------------------------------------------------------------------------
# 10. jp-j17-grave-petals-dc (3x2 = 48x32, Class C)
# Walkable ground decal of scattered wilted white chrysanthemum petals, damp
# grey gravel and fallen cedar needles.
# ---------------------------------------------------------------------------
def gen_grave_petals_dc() -> None:
    c = PixelCanvas(48, 32)
    tm = P["tarmac"]
    ln = P["lane"]
    pv = P["pavement"]
    er = P["earth"]
    sl = P["soil"]
    ms = P["moss"]
    wh = P["white"]
    cr = P["cream"]
    kn = P["kinari"]

    # 1) Organic Irregular Damp Cemetery Gravel Bed (alpha=0 outside organic clusters, calm low contrast!)
    # Three interlocking flat gravel drifts across the 48x32 tile
    ellipses = [
        (23.5, 16.0, 18.5, 9.5, tm[3]),
        (14.0, 15.0, 10.5, 7.0, tm[4]),
        (33.5, 17.5, 11.0, 7.2, tm[3]),
        (24.0, 15.5, 13.5, 6.8, tm[4]),
    ]
    for cx, cy, rx, ry, col in ellipses:
        c.ellipse_fill(cx, cy, rx, ry, col)

    # Carve organic scalloped outer perimeter & scatter outlier gravel pebbles (no smooth mathematical oval!)
    for x in range(48):
        for y in range(32):
            if c.get(x, y)[3] == 255:
                # Deterministic organic edge breakup
                h = ((x * 37 + y * 73) ^ (x * y * 11)) & 15
                nx = (x - 23.5) / 18.5
                ny = (y - 16.0) / 9.5
                r2 = nx * nx + ny * ny
                if r2 > 0.78 and h < 7:
                    c.px(x, y, TRANSPARENT)
                else:
                    # Calm 2-3px flat pebble clusters (low ΔL within tarmac/lane/pavement mid-tones)
                    p_hash = ((x // 2) * 19 + (y // 2) * 31 + (x % 2)) % 9
                    if p_hash in (0, 1):
                        c.px(x, y, tm[2])
                    elif p_hash in (2, 3):
                        c.px(x, y, tm[4])
                    elif p_hash == 4:
                        c.px(x, y, tm[5])
                    elif p_hash == 5:
                        c.px(x, y, ln[0])
                    else:
                        c.px(x, y, tm[3])

    # Discrete 2x1 / 3x2 damp pebble stones scattered around outer fringe
    pebbles = [
        (4, 14, tm[4], tm[2]), (6, 21, ln[0], tm[3]), (11, 7, tm[4], tm[2]),
        (19, 5, ln[1], tm[3]), (30, 6, tm[4], tm[2]), (39, 10, tm[5], tm[3]),
        (42, 19, tm[4], tm[2]), (38, 25, ln[0], tm[2]), (26, 26, tm[4], tm[2]),
        (14, 25, tm[5], tm[3]), (9, 23, tm[3], tm[2]),
    ]
    for px_x, px_y, c_top, c_sh in pebbles:
        c.px(px_x, px_y, c_top)
        c.px(px_x + 1, px_y, c_top)
        c.px(px_x + 1, px_y + 1, c_sh)

    # 2) Fallen Dry Russet Japanese Cedar Needles (Sugi-ba) & Tiny Damp Moss Flecks
    cedar_twigs = [
        # (x1, y1, x2, y2, col)
        (9, 13, 12, 15, sl[3]),
        (11, 14, 13, 13, er[1]),
        (27, 11, 31, 13, sl[2]),
        (29, 12, 31, 11, er[2]),
        (34, 20, 38, 21, sl[3]),
        (36, 20, 37, 22, sl[2]),
        (18, 21, 22, 23, er[1]),
        (20, 22, 21, 20, sl[3]),
        (14, 18, 16, 19, ms[1]),
        (29, 18, 31, 17, ms[2]),
    ]
    for x1, y1, x2, y2, col in cedar_twigs:
        c.line(x1, y1, x2, y2, col)

    # 3) Wilted Fallen White Chrysanthemum Heads & Scattered Damp Petals
    # Main wilted partly-shed chrysanthemum head at (16, 14)
    wilted_1 = [
        (15, 13, wh[4]), (16, 13, cr[4]), (17, 13, wh[3]),
        (14, 14, wh[5]), (15, 14, cr[3]), (16, 14, er[3]), (17, 14, cr[4]), (18, 14, wh[2]),
        (15, 15, wh[3]), (16, 15, wh[4]), (18, 15, kn[2]),
        (13, 15, ms[2]), (14, 16, tm[1]), (16, 16, tm[1]),  # Soft damp ground contact
    ]
    for wx, wy, wc in wilted_1:
        c.px(wx, wy, wc)

    # Second smaller bruised white blossom toward right-center (32, 16)
    wilted_2 = [
        (32, 15, wh[4]), (33, 15, cr[3]),
        (31, 16, wh[3]), (32, 16, er[4]), (33, 16, wh[5]), (34, 16, kn[3]),
        (32, 17, cr[3]), (33, 17, tm[1]), (30, 16, ms[1]),
    ]
    for wx, wy, wc in wilted_2:
        c.px(wx, wy, wc)

    # Individual scattered wilted white/cream petals drifting across the damp gravel
    petals = [
        (8, 16, wh[4], wh[2]),
        (11, 11, cr[4], kn[2]),
        (13, 19, wh[5], wh[3]),
        (19, 11, wh[4], ln[4]),
        (21, 16, cr[5], cr[3]),
        (23, 13, wh[5], wh[3]),
        (24, 19, wh[4], kn[2]),
        (26, 15, cr[4], ln[3]),
        (28, 22, wh[4], wh[2]),
        (35, 13, wh[5], cr[3]),
        (37, 18, cr[4], kn[2]),
        (40, 15, wh[3], ln[3]),
        (17, 23, cr[4], kn[2]),
    ]
    for px_x, px_y, p_hi, p_lo in petals:
        c.px(px_x, px_y, p_hi)
        c.px(px_x + 1, px_y, p_lo)
        if c.get(px_x + 1, px_y + 1)[3] == 255:
            c.px(px_x + 1, px_y + 1, pv[1])

    c.save("jp-j17-grave-petals-dc")


# ---------------------------------------------------------------------------
# QA Sheet Builder (preview_4x.png) & Entrypoint
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j17-grave-family-st", 3, 3, "A"),
    ("jp-j17-grave-mossy-old", 2, 3, "A"),
    ("jp-j17-grave-sotoba-rk", 3, 3, "A"),
    ("jp-j17-grave-bucket-ld", 3, 2, "B"),
    ("jp-j17-grave-incense-b", 2, 2, "B"),
    ("jp-j17-grave-water-wel", 3, 3, "A"),
    ("jp-j17-grave-jizo-row", 4, 2, "B"),
    ("jp-j17-grave-gate-arch", 4, 3, "A"),
    ("jp-j17-grave-lantern-m", 2, 3, "A"),
    ("jp-j17-grave-petals-dc", 3, 2, "C"),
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
        "J17 Japanese Horror, Grave & Occult - Batch j17_b01 Cemetery, Tombstones, Sotoba, Jizo & Lanterns (4x QA + 1x | fable-city.json)",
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
    gen_grave_family_st()
    gen_grave_mossy_old()
    gen_grave_sotoba_rk()
    gen_grave_bucket_ld()
    gen_grave_incense_b()
    gen_grave_water_wel()
    gen_grave_jizo_row()
    gen_grave_gate_arch()
    gen_grave_lantern_m()
    gen_grave_petals_dc()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
