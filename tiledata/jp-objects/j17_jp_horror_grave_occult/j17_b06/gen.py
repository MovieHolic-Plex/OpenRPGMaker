#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pure Pixel Generator for J17 Japanese Horror, Grave & Occult — Batch j17_b06
(심령 스팟·터널·폐공중전화·안개길 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Hard Constraints:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people
  - True 3/4 top-down orthographic perspective matching Fable City / Beodeul-hang style:
    deep rectangular 3/4 top planes on tunnel portal, phone booth, vending machine, and torii kasagi;
    3/4 elliptical caps on stanchions, guard post, bus-stop drum base, and stacked river-stone cairns;
    multi-clustered moonlit weeping willow canopy (tree-boulevard standard);
    foreshortened walkable ghostly mist ground decal.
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


def draw_moss_cluster(c: PixelCanvas, cx: int, cy: int, size: int = 2, hanging: int = 0) -> None:
    """Organic dark mountain moss & creeping lichen cluster."""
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
    for dy in range(1, hanging + 1):
        col = ms[2] if dy % 2 == 1 else fl[1]
        c.px(cx, cy + 1 + dy, col)


# ---------------------------------------------------------------------------
# 1. jp-j17-tunnel-arch-old (4x3 = 64x48, Class A)
# Moss-streaked weathered concrete old Japanese mountain tunnel mouth arch
# with a single flickering dim orange sodium lamp. Open walkthrough, NO people.
# ---------------------------------------------------------------------------
def gen_tunnel_arch_old() -> None:
    c = PixelCanvas(64, 48)
    cn = P["concrete"]
    pv = P["pavement"]
    st = P["stone"]
    asph = P["asphalt"]
    kr = P["kuro"]
    ms = P["moss"]
    fl = P["foliage"]
    og = P["orange"]
    yl = P["yellow"]
    rd = P["red"]
    br = P["brick"]
    cr = P["cream"]

    # Ground contact shadows ONLY under left & right piers (center x=19..44 stays OPEN walkthrough!)
    c.rect(2, 44, 19, 46, kr[0])
    c.hline(4, 20, 47, kr[1])
    c.rect(44, 44, 62, 46, kr[0])
    c.hline(45, 62, 47, kr[1])

    # 1) Massive Weathered Concrete Tunnel Headwall & Top Parapet Slab (x=3..60, y=2..45)
    # 7px deep 3/4 top concrete retaining parapet plane (y=2..8) + vertical concrete portal face (y=9..45)
    draw_box_34(
        c, 3, 60, y_top=2, top_depth=7, y_bot=45,
        ramp=cn, outline=pv[0], hi_idx=4, top_idx=3, front_idx=2, shade_idx=0
    )

    # Top parapet surface details: recessed drainage channel, concrete slab joints, damp stains
    c.rect(5, 4, 58, 6, pv[2])
    c.hline(5, 58, 4, pv[1])
    for jx in (16, 31, 47):
        c.vline(jx, 3, 8, pv[1])
        c.vline(jx + 1, 3, 7, cn[3])
    c.hline(4, 34, 8, cn[4])
    c.hline(35, 59, 8, cn[3])

    # Cast-concrete ashlar formwork courses & vertical expansion seams on front portal wall
    for hy in (15, 22, 29, 36):
        c.hline(4, 59, hy, pv[1])
        c.hline(4, 17, hy + 1, cn[3])
        c.hline(46, 59, hy + 1, pv[2])
    for vx in (11, 52):
        c.vline(vx, 10, 39, pv[1])

    # Left & Right Stepped Concrete Wing-Pilasters (buttresses at x=3..10 and x=53..60)
    draw_box_34(
        c, 3, 10, y_top=12, top_depth=4, y_bot=45,
        ramp=pv, outline=pv[0], hi_idx=4, top_idx=3, front_idx=2, shade_idx=0
    )
    draw_box_34(
        c, 53, 60, y_top=12, top_depth=4, y_bot=45,
        ramp=pv, outline=pv[0], hi_idx=3, top_idx=2, front_idx=1, shade_idx=0
    )

    # Heavy concrete pier plinth bases (x=2..18, y=39..45 and x=45..61, y=39..45)
    draw_box_34(
        c, 2, 18, y_top=39, top_depth=3, y_bot=45,
        ramp=pv, outline=kr[0], hi_idx=4, top_idx=3, front_idx=1, shade_idx=0
    )
    draw_box_34(
        c, 45, 61, y_top=39, top_depth=3, y_bot=45,
        ramp=pv, outline=kr[0], hi_idx=3, top_idx=2, front_idx=1, shade_idx=0
    )

    # 2) Carve Out the Central Archway Portal Opening (OPEN WALKTHROUGH: x=18..45)
    # Semi-elliptical arch crown centered at (cx=31.5, cy=27.0) with outer ring rx=15.5, ry=13.0
    cx, cy = 31.5, 27.0
    # First clear the inner walkthrough void (rx=13.2, ry=11.0 above cy, and x=19..44 below cy to y=47)
    for y in range(14, 48):
        for x in range(16, 48):
            if y >= 27:
                if 19 <= x <= 44:
                    c.px(x, y, TRANSPARENT)
            else:
                nx = (x - cx) / 13.0
                ny = (y - cy) / 11.2
                if nx * nx + ny * ny <= 1.0:
                    c.px(x, y, TRANSPARENT)

    # Draw thick concrete arch ring (voussoirs) around the opening
    for y in range(13, 28):
        for x in range(15, 49):
            d_out = ((x - cx) / 15.6) ** 2 + ((y - cy) / 13.4) ** 2
            d_in = ((x - cx) / 13.0) ** 2 + ((y - cy) / 11.2) ** 2
            if d_in > 1.0 and d_out <= 1.0:
                # Voussoir concrete shading with warm sodium bounce near crown
                dist_crown = abs(x - 31.5)
                if d_out > 0.86:
                    c.px(x, y, pv[0])
                elif dist_crown <= 6 and y >= 15:
                    c.px(x, y, st[4])
                elif x < 31:
                    c.px(x, y, cn[3])
                else:
                    c.px(x, y, pv[2])

    # Keystone block at top center of arch (x=29..34, y=13..16)
    c.rect(29, 13, 34, 16, cn[3])
    c.box(29, 13, 34, 16, pv[0])
    c.hline(30, 33, 14, cn[4])
    c.hline(30, 33, 16, st[4])

    # Weathered Old Japanese Tunnel Nameplate ("旧隧道" plaque) above keystone (x=24..39, y=9..12)
    c.rect(24, 9, 39, 12, st[1])
    c.box(24, 9, 39, 12, kr[0])
    c.rect(25, 10, 38, 11, st[4])
    for kx in (27, 30, 33, 36):
        c.px(kx, 10, pv[0])
        c.px(kx + 1, 11, pv[1])

    # 3/4 Inner Tunnel Vault Soffit / Ceiling Thickness inside the arch opening!
    # Shows 4px deep receding dark concrete barrel vault under the arch curve while keeping walkthrough open
    for y in range(16, 28):
        for x in range(19, 45):
            if c.get(x, y)[3] == 0:
                d_arch = ((x - cx) / 13.0) ** 2 + ((y - cy) / 11.2) ** 2
                d_soffit = ((x - cx) / 11.4) ** 2 + ((y - (cy + 3.2)) / 10.2) ** 2
                if d_arch <= 1.0 and d_soffit >= 1.0:
                    c.px(x, y, asph[1] if y < 22 else asph[0])
    # Crisp arch inner outline & receding inner pier reveal columns (x=18..20 and x=43..45, y=25..45)
    c.vline(18, 25, 45, kr[0])
    c.vline(19, 25, 44, asph[1])
    c.vline(20, 26, 43, asph[0])
    c.vline(45, 25, 45, kr[0])
    c.vline(44, 25, 44, asph[0])
    c.vline(43, 26, 43, kr[0])

    # Faded rusted yellow-and-black Japanese hazard stripes on lower inner portal corners
    for sy in range(34, 41):
        stripe_col = yl[3] if (sy % 2 == 0) else kr[0]
        c.px(16, sy, stripe_col)
        c.px(17, sy, stripe_col)
        c.px(46, sy, yl[2] if (sy % 2 == 0) else kr[0])
        c.px(47, sy, yl[2] if (sy % 2 == 0) else kr[0])

    # 3) Single Flickering Dim Orange Sodium Tunnel Lamp mounted beneath keystone soffit (x=29..34, y=17..21)
    # Iron bracket + rusted oval lamp housing + glowing amber-orange sodium core
    c.hline(30, 33, 17, kr[1])
    c.rect(29, 18, 34, 19, kr[2])
    c.hline(30, 33, 19, og[4])
    c.px(31, 19, yl[5])
    c.px(32, 19, cr[6])
    c.hline(30, 33, 20, og[3])
    # Dim flickering warm orange-amber light cast onto surrounding concrete voussoirs & inner vault
    for lx, ly, lcol in [
        (28, 18, og[2]), (35, 18, og[2]),
        (27, 19, br[3]), (36, 19, br[3]),
        (29, 16, og[3]), (34, 16, og[3]),
        (25, 17, st[3]), (38, 17, st[3]),
        (21, 22, br[1]), (42, 22, br[1]),
        (19, 28, br[1]), (44, 28, br[1]),
    ]:
        if c.get(lx, ly)[3] == 255:
            c.px(lx, ly, lcol)

    # 4) Heavy Weathering: Dark Water-Seepage Streaks, Cracks & Mountain Moss Drapery
    # Damp vertical seepage streaks dripping from top parapet joints & arch shoulders
    for sx, sy1, sy2 in [(13, 9, 27), (16, 9, 21), (22, 9, 15), (41, 9, 16), (48, 9, 29), (56, 16, 37)]:
        for wy in range(sy1, sy2 + 1):
            c.px(sx, wy, pv[0] if wy % 3 == 0 else pv[1])
    # Jagged concrete cracks on right headwall & left pier
    c.line(43, 10, 46, 14, pv[0])
    c.line(46, 14, 45, 18, pv[0])
    c.line(12, 24, 15, 28, pv[0])

    # Lush overgrown mountain moss & hanging vines along parapet top, joints & damp plinths
    for mx, my, msz, mhang in [
        (6, 3, 3, 4), (11, 7, 2, 5), (17, 5, 3, 6), (23, 3, 2, 3),
        (41, 4, 3, 4), (49, 7, 3, 6), (56, 4, 2, 4),
        (7, 23, 2, 3), (14, 30, 2, 2), (50, 23, 2, 4), (55, 31, 2, 3),
        (5, 39, 3, 2), (13, 40, 2, 1), (49, 40, 2, 2), (57, 39, 3, 2),
    ]:
        draw_moss_cluster(c, mx, my, size=msz, hanging=mhang)

    c.save("jp-j17-tunnel-arch-old")


# ---------------------------------------------------------------------------
# 2. jp-j17-haunted-phonebt (2x3 = 32x48, Class A)
# Overgrown cracked glass Japanese forest roadside phone booth glowing sickly
# pale-green fluorescent light in midnight fog.
# ---------------------------------------------------------------------------
def gen_haunted_phonebt() -> None:
    c = PixelCanvas(32, 48)
    kr = P["kuro"]
    st = P["steel"]
    ib = P["ibushi"]
    pv = P["pavement"]
    tl = P["teal"]
    gr = P["green"]
    md = P["midori"]
    cw = P["coolwhite"]
    wh = P["white"]
    ms = P["moss"]
    fl = P["foliage"]
    rd = P["red"]

    # Ground contact shadow & foggy mossy concrete pad base (x=3..29, y=40..46)
    c.rect(5, 43, 29, 46, kr[0])
    c.hline(6, 28, 46, kr[1])
    draw_box_34(
        c, 4, 27, y_top=40, top_depth=3, y_bot=45,
        ramp=pv, outline=kr[0], hi_idx=4, top_idx=3, front_idx=1, shade_idx=0
    )

    # 1) Class A 8px-Deep 3/4 Metal Phone Booth Roof Cap (x=5..26, y=3..10)
    draw_box_34(
        c, 5, 26, y_top=3, top_depth=7, y_bot=13,
        ramp=ib, outline=kr[0], hi_idx=5, top_idx=4, front_idx=2, shade_idx=1
    )
    # Raised central roof ventilator/light housing cap on 3/4 roof plane (x=8..23, y=4..7)
    c.rect(8, 4, 23, 7, st[4])
    c.box(8, 4, 23, 7, st[1])
    c.hline(9, 21, 5, st[5])
    # Classic Japanese Public Phone ("公衆電話") Top Transom Signboard (x=6..25, y=10..12)
    # Sickly pale-green fluorescent backlight bleeding through grimy sign acrylic
    c.rect(6, 10, 25, 12, md[5])
    c.hline(7, 23, 10, gr[5])
    c.hline(6, 25, 12, tl[2])
    # 4 weathered dark kanji strokes ("公 衆 電 話")
    for sx in (8, 12, 17, 21):
        c.px(sx, 11, tl[0])
        c.px(sx + 1, 11, md[1])

    # 2) Glass Booth Frame & Sickly Pale-Green Glowing Interior (x=6..25, y=13..41)
    c.rect(6, 13, 25, 41, st[2])
    c.vline(6, 13, 41, kr[0])
    c.vline(25, 13, 41, kr[0])
    c.vline(7, 13, 40, st[4])   # Left aluminum corner post highlight
    c.vline(24, 13, 40, st[1])  # Right aluminum corner post shade
    c.hline(6, 25, 41, kr[0])

    # Interior glowing window cavity (x=8..23, y=14..36)
    # Top ceiling fluorescent diffuser blazing sickly pale green-white (y=14..16)
    c.rect(8, 14, 23, 16, gr[5])
    c.hline(10, 21, 14, wh[6])
    c.hline(9, 22, 15, tl[5])
    # Mid & lower foggy interior glass gradient (sickly green -> eerie deep teal mist)
    c.rect(8, 17, 23, 24, tl[4])
    c.rect(9, 17, 20, 21, gr[4])
    c.rect(8, 25, 23, 31, tl[3])
    c.rect(8, 32, 23, 36, md[2])

    # Rear-left interior silhouette: classic green/dark Japanese payphone unit & off-hook dangling handset!
    # Phone shelf at y=27..28
    c.hline(9, 18, 27, tl[1])
    c.hline(9, 18, 28, md[0])
    # Payphone box silhouette (x=10..15, y=19..26)
    c.rect(10, 19, 15, 26, md[1])
    c.vline(10, 19, 26, gr[3])
    c.rect(11, 20, 14, 22, gr[2])
    c.px(13, 21, rd[3])  # Faint red emergency button LED on payphone!
    # Eerie off-hook telephone receiver dangling down by its coiled cord (NO person!)
    c.px(15, 26, md[0])
    c.px(16, 28, md[0])
    c.px(15, 29, md[0])
    c.px(16, 30, md[0])
    c.rect(15, 31, 16, 33, kr[1])  # Dangling receiver hanging mid-air!
    c.px(15, 31, tl[3])

    # Aluminum door stile & horizontal glass mullion bars (front glass door x=8..23)
    c.vline(19, 14, 40, st[3])  # Door frame divider
    c.hline(8, 23, 25, st[3])   # Mid horizontal mullion
    c.hline(8, 23, 26, st[1])
    c.hline(8, 23, 35, st[3])   # Lower kickplate rail
    # Brushed stainless lower kickplate (y=36..40) stained with grime & moss
    c.rect(8, 36, 23, 40, st[2])
    c.hline(8, 18, 37, st[3])
    c.rect(8, 39, 23, 40, ib[1])
    # Door handle on left side of door
    c.vline(9, 23, 27, st[5])

    # 3) Jagged Spiderweb Cracked Glass on Front Pane (x=12..22, y=17..24)
    c.px(16, 20, wh[6])  # Impact center
    c.line(16, 20, 13, 17, cw[5])
    c.line(16, 20, 21, 18, cw[5])
    c.line(16, 20, 18, 24, cw[4])
    c.line(16, 20, 12, 23, cw[4])
    # Missing dark glass shard gap at crack center
    c.px(17, 20, tl[0])
    c.px(16, 21, tl[0])

    # 4) Overgrown Forest Vines, Moss & Midnight Fog Wisps at Base
    # Creeping forest ivy & moss wrapping roof left corner, right mullion, and base pad
    draw_moss_cluster(c, 6, 4, size=2, hanging=4)
    draw_moss_cluster(c, 24, 9, size=2, hanging=5)
    for vx, vy in [(6, 17), (7, 19), (6, 21), (7, 29), (6, 32), (25, 22), (24, 24), (25, 28)]:
        c.px(vx, vy, fl[1] if vy % 2 == 0 else ms[2])
    draw_moss_cluster(c, 6, 40, size=3, hanging=2)
    draw_moss_cluster(c, 25, 40, size=3, hanging=2)
    draw_moss_cluster(c, 15, 42, size=2, hanging=1)

    # Low midnight fog tendrils curling across the lower glass & concrete step
    c.hline(3, 10, 42, cw[2])
    c.hline(4, 8, 41, md[6])
    c.hline(20, 29, 43, cw[2])
    c.hline(22, 27, 42, md[6])

    c.save("jp-j17-haunted-phonebt")


# ---------------------------------------------------------------------------
# 3. jp-j17-cursed-vending (2x3 = 32x48, Class A)
# Rusted lonely Japanese mountain-road vending machine humming with one
# flickering pale white tube and dead moths.
# ---------------------------------------------------------------------------
def gen_cursed_vending() -> None:
    c = PixelCanvas(32, 48)
    kr = P["kuro"]
    st = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    gl = P["glass"]
    br = P["brick"]
    ch = P["cha"]
    mp = P["maple"]
    rd = P["red"]
    yl = P["yellow"]
    sw = P["straw"]
    ms = P["moss"]
    pv = P["pavement"]

    # Ground contact shadow & damp roadside concrete slab + leveling feet
    c.rect(5, 43, 29, 46, kr[0])
    c.hline(6, 28, 46, kr[1])
    c.rect(4, 42, 27, 44, pv[1])
    c.hline(4, 27, 44, kr[0])

    # 1) Class A Weathered Boxy Vending Machine Body (x=4..26, y=4..42)
    # Deep 7px 3/4 rectangular metal cabinet roof (y=4..10) + vertical front cabinet (y=11..42)
    draw_box_34(
        c, 4, 26, y_top=4, top_depth=7, y_bot=42,
        ramp=wh, outline=kr[0], hi_idx=4, top_idx=2, front_idx=2, shade_idx=0
    )
    # Dirty grimy steel-grey shading along right side & upper surface
    c.rect(5, 5, 25, 9, cw[2])
    c.hline(5, 17, 5, wh[4])
    c.hline(5, 25, 10, wh[4])
    c.vline(25, 11, 41, st[2])
    c.vline(24, 12, 41, cw[1])

    # Heavy orange-brown mountain-road rust patches eating into roof seams & corners!
    for rx, ry, rcol in [
        (5, 6, ch[3]), (6, 6, br[3]), (7, 7, ch[4]), (19, 5, br[2]), (20, 5, ch[3]),
        (21, 6, br[4]), (22, 6, ch[2]), (23, 8, br[3]), (24, 9, ch[2]), (23, 10, br[3]),
    ]:
        c.px(rx, ry, rcol)
    draw_moss_cluster(c, 7, 5, size=2, hanging=1)

    # 2) Upper Sample-Drink Glass Display Window (x=6..24, y=12..25)
    c.rect(6, 12, 24, 25, kr[0])
    c.rect(7, 13, 23, 24, kr[1])

    # ONE Flickering Pale White Fluorescent Tube glowing across upper-left/center (right end burnt out!)
    c.hline(8, 17, 13, wh[6])
    c.hline(18, 20, 13, cw[3])
    c.hline(21, 22, 13, kr[3])  # Burnt-out blackened right end of fluorescent tube
    # Flickering pale cool-white glow pool washing over left/mid interior, dark shadow on right
    c.rect(7, 14, 17, 18, cw[4])
    c.rect(8, 14, 15, 16, wh[5])
    c.rect(18, 14, 20, 18, gl[3])
    c.rect(7, 19, 17, 23, cw[2])
    c.rect(18, 19, 23, 23, kr[2])

    # Two rows of sample cans/bottles inside display (some tipped over or faded)
    # Row 1 shelf (y=18)
    c.hline(7, 23, 18, st[2])
    cans_row1 = [
        (8, rd[3], wh[5]), (10, gl[4], cw[5]), (12, ch[3], cr[4]),
        (14, yl[3], wh[5]), (16, rd[2], cw[3]), (19, kr[3], st[3]), (21, kr[2], st[2]),
    ]
    for cx_can, cbody, chi in cans_row1:
        c.px(cx_can, 16, chi)
        c.px(cx_can, 17, cbody)
    # Row 2 shelf (y=23) with one fallen sideways can at x=13..15
    c.hline(7, 23, 23, st[1])
    for cx_can, cbody in [(8, gl[3]), (10, mp[3]), (17, st[3]), (20, kr[3])]:
        c.px(cx_can, 20, cw[3] if cx_can < 16 else st[2])
        c.px(cx_can, 21, cbody)
        c.px(cx_can, 22, cbody)
    # Fallen sideways rusted can
    c.hline(13, 15, 22, ch[3])

    # Dead Moths! Clinging to glass near the flickering tube & littered along the bottom window sill (y=24)
    # Moth clinging to upper glass at (15, 15)
    c.px(15, 15, ch[2])
    c.px(14, 15, sw[3])
    c.px(16, 15, sw[2])
    # Dead moths piled along bottom interior sill (y=24) & ground front
    for mx, mcol in [(9, ch[2]), (10, sw[2]), (12, ch[1]), (14, sw[3]), (15, ch[2]), (18, ch[1])]:
        c.px(mx, 24, mcol)

    # 3) Middle Faded Rusted Red Trim Band, Selection Buttons & Coin Mechanism (y=26..33)
    c.rect(5, 26, 25, 32, mp[2])
    c.hline(5, 18, 26, rd[2])
    c.hline(5, 25, 32, mp[0])
    # Cold/Hot button dots under window
    for bx in range(8, 18, 2):
        c.px(bx, 27, gl[4] if bx < 14 else rd[3])
    # Dark coin/bill insert bezel on right (x=19..23, y=27..31) with single eerie red "売切" LED dot
    c.rect(19, 27, 23, 31, kr[1])
    c.vline(19, 27, 31, st[3])
    c.px(21, 28, rd[4])  # Glowing red LED
    c.px(21, 30, st[4])  # Coin return lever

    # 4) Lower Dented Panel, Rust Streaks & Dark Drink Retrieval Slot (y=33..41)
    c.rect(5, 33, 24, 41, cw[1])
    c.vline(5, 33, 41, cw[3])
    # Recessed dark drink retrieval flap (x=7..18, y=36..40)
    c.rect(7, 36, 18, 40, kr[0])
    c.rect(8, 37, 17, 39, kr[2])
    c.hline(8, 17, 37, kr[0])
    # Rust streaks dripping from display corners, screws, and bottom skirt
    for rx, ry1, ry2 in [(6, 25, 30), (23, 25, 36), (19, 33, 39), (7, 40, 41), (21, 38, 41)]:
        for ry in range(ry1, ry2 + 1):
            c.px(rx, ry, br[2] if ry % 2 == 0 else ch[3])
    # Two dead moths fallen on the damp concrete pad in front of the machine
    c.px(11, 43, sw[2])
    c.px(16, 44, ch[3])

    c.save("jp-j17-cursed-vending")


# ---------------------------------------------------------------------------
# 4. jp-j17-keepout-tape-b (4x2 = 64x32, Class B)
# Yellow-and-black Japanese police KEEP OUT barricade tape stretched across
# two rusted steel stanchions.
# ---------------------------------------------------------------------------
def gen_keepout_tape_b() -> None:
    c = PixelCanvas(64, 32)
    kr = P["kuro"]
    st = P["steel"]
    yl = P["yellow"]
    br = P["brick"]
    ch = P["cha"]
    rd = P["red"]
    wh = P["white"]
    ink = P["ink"]

    # Ground contact shadows under both stanchion bases + faint projected shadow of stretched tape
    c.ellipse_fill(11.5, 27.5, 6.2, 2.8, kr[0])
    c.ellipse_fill(53.5, 27.5, 6.2, 2.8, kr[0])
    # Faint ground shadow line linking the two stanchions (anchors 3/4 suspended height!)
    for sx in range(16, 49):
        if sx % 2 == 0:
            c.px(sx, 28, kr[1])

    def draw_rusted_stanchion(cx_post: int) -> None:
        # Weighted 3/4 elliptical cast-iron disc base (y=24..28)
        c.ellipse_fill(cx_post + 0.5, 26.6, 5.5, 2.5, kr[0])
        c.ellipse_fill(cx_post + 0.5, 25.8, 5.3, 2.3, st[1])
        c.ellipse_fill(cx_post + 0.5, 25.2, 4.8, 1.9, st[2])
        c.hline(cx_post - 3, cx_post + 1, 25, st[3])
        # Rust blotches on base disc
        c.px(cx_post + 2, 26, br[2])
        c.px(cx_post - 2, 26, ch[2])

        # Cylindrical vertical steel pole (4px wide: cx_post-1 .. cx_post+2, y=6..25)
        for py in range(6, 26):
            c.px(cx_post - 1, py, kr[0])
            c.px(cx_post, py, st[4] if py % 5 != 0 else ch[3])
            c.px(cx_post + 1, py, st[2] if py % 4 != 0 else br[2])
            c.px(cx_post + 2, py, kr[0])

        # 3/4 Elliptical Top Cap / Cassette Head (4px tall cap at y=3..6 so 3/4 top is clear!)
        c.rect(cx_post - 2, 4, cx_post + 3, 6, kr[1])
        c.vline(cx_post - 2, 4, 6, kr[0])
        c.vline(cx_post + 3, 4, 6, kr[0])
        c.hline(cx_post - 1, cx_post + 2, 3, kr[0])
        c.hline(cx_post - 1, cx_post + 2, 4, st[4])
        c.hline(cx_post - 1, cx_post + 1, 5, st[5])
        c.px(cx_post + 2, 5, ch[3])
        # Rusted iron hook ring on side
        c.px(cx_post - 2, 9, ch[2])
        c.px(cx_post + 3, 9, ch[2])

    # Draw left stanchion first (x=10)
    draw_rusted_stanchion(10)
    # Draw right stanchion (x=52)
    draw_rusted_stanchion(52)

    # 1) Secondary Lower Twisting/Sagging Yellow-and-Black Hazard Tape Strand (x=12..51, y=17..21)
    for x in range(12, 52):
        t = (x - 31.5) / 19.5
        sag = int(round(2.2 * (1.0 - t * t)))
        ty = 17 + sag
        stripe = ((x + ty) // 2) % 2 == 0
        c.px(x, ty, yl[3] if stripe else kr[1])
        c.px(x, ty + 1, yl[2] if stripe else kr[0])

    # 2) Primary Upper Japanese Police "KEEP OUT / 立入禁止" Barricade Tape (x=9..54, y=8..15)
    # Wrapped around both poles (x=9..12 and x=51..54) and stretched taut with slight 2px catenary sag
    for x in range(9, 55):
        if x <= 12 or x >= 51:
            ty = 9
        else:
            t = (x - 31.5) / 19.5
            ty = 9 + int(round(1.8 * (1.0 - t * t)))

        # 5px tall crisp readable vinyl tape band (ty .. ty+4)
        c.px(x, ty, yl[2])          # Top dark yellow edge
        c.px(x, ty + 1, yl[5])      # Upper highlight
        c.px(x, ty + 2, yl[4])      # Mid yellow vinyl
        c.px(x, ty + 3, yl[4])      # Lower yellow vinyl
        c.px(x, ty + 4, kr[0])      # Bottom crisp shadow edge

        # Diagonal black-and-yellow hazard chevrons on left & right sections (x=13..20 and x=43..50)
        if 13 <= x <= 20 or 43 <= x <= 50:
            for dy in range(1, 4):
                if ((x + dy) // 2) % 2 == 0:
                    c.px(x, ty + dy, kr[0])

    # Bold dark Japanese "立入禁止 / KEEP OUT" pixel lettering in center span (x=23..40)
    # 4 crisp 3x3 kanji-like glyphs at x=23..25, 28..30, 33..35, 38..40
    glyphs = [
        [(0, 0), (1, 0), (2, 0), (1, 1), (0, 2), (1, 2), (2, 2)],          # 立
        [(1, 0), (1, 1), (0, 2), (2, 2)],                                  # 入
        [(0, 0), (2, 0), (0, 1), (1, 1), (2, 1), (1, 2)],                  # 禁
        [(1, 0), (1, 1), (2, 1), (0, 2), (1, 2), (2, 2)],                  # 止
    ]
    for g_idx, gx0 in enumerate((23, 28, 33, 38)):
        t = (gx0 + 1 - 31.5) / 19.5
        gy0 = 10 + int(round(1.8 * (1.0 - t * t)))
        for dx, dy in glyphs[g_idx]:
            c.px(gx0 + dx, gy0 + dy, ink[0])

    # Fluttering torn tape tail dangling outside the right stanchion (x=55..59, y=10..20)
    for dy, dx_off in enumerate((0, 1, 1, 2, 2, 3, 2, 3, 4)):
        tx = 55 + dx_off
        ty = 10 + dy
        col = kr[0] if (dy // 2) % 2 == 1 else yl[4]
        c.px(tx, ty, col)
        c.px(tx - 1, ty, yl[3] if col == yl[4] else kr[1])

    # Small weathered red-and-white metal warning placard hanging below center-left tape (x=16..21, y=15..20)
    c.rect(16, 15, 21, 20, wh[4])
    c.box(16, 15, 21, 20, rd[2])
    c.hline(17, 20, 17, rd[3])
    c.px(18, 18, rd[2])

    c.save("jp-j17-keepout-tape-b")


# ---------------------------------------------------------------------------
# 5. jp-j17-dead-end-sign-r (2x3 = 32x48, Class A)
# Rusted crooked yellow diamond warning sign and weathered red-and-white
# reflective guard post rising from forest mist.
# ---------------------------------------------------------------------------
def gen_dead_end_sign_r() -> None:
    c = PixelCanvas(32, 48)
    kr = P["kuro"]
    st = P["steel"]
    pv = P["pavement"]
    yl = P["yellow"]
    og = P["orange"]
    rd = P["red"]
    wh = P["white"]
    cw = P["coolwhite"]
    kw = P["kawara"]
    gl = P["glass"]
    br = P["brick"]
    ch = P["cha"]
    ms = P["moss"]
    fl = P["foliage"]
    ink = P["ink"]

    # Ground contact shadow + mossy cracked concrete footing block (x=5..28, y=38..46)
    c.rect(6, 42, 28, 45, kr[0])
    c.hline(7, 27, 46, kr[1])

    # Left sign concrete foundation block (3/4 top face y=38..40 + riser y=41..44)
    draw_box_34(
        c, 6, 16, y_top=38, top_depth=3, y_bot=44,
        ramp=pv, outline=kr[0], hi_idx=4, top_idx=3, front_idx=1, shade_idx=0
    )

    # 1) Main Rusted Steel Signpost Pole (x=10..12, y=19..40)
    for py in range(19, 40):
        c.px(10, py, kr[0])
        c.px(11, py, st[4] if py % 4 != 0 else ch[3])
        c.px(12, py, st[1] if py % 3 != 0 else br[2])

    # 2) Crooked Rusted Yellow Diamond Japanese Road Warning Sign (cx=12, cy=12, radius=8)
    # Slightly tilted/crooked asymmetry + 1px 3/4 top-right steel backing plate edge!
    cx_d, cy_d = 12, 12
    # Steel backing edge thickness (shifted +1, -1 on upper-right edge for 3/4 plate thickness)
    for y in range(3, 21):
        for x in range(4, 22):
            dist = abs(x - (cx_d + 1)) + abs(y - cy_d)
            if dist <= 8:
                c.px(x, y, st[1])

    # Yellow diamond face with slight crooked tilt: skew = (y - cy_d) * 0.15
    for y in range(3, 22):
        for x in range(3, 22):
            dx = (x - cx_d) - 0.14 * (y - cy_d)
            dy = (y - cy_d) + 0.10 * (x - cx_d)
            mdist = abs(dx) + abs(dy)
            if mdist <= 8.2:
                if mdist >= 7.1:
                    c.px(x, y, kr[0])  # Outer dark rim
                elif mdist >= 6.1:
                    c.px(x, y, yl[5] if (x + y < cx_d + cy_d) else yl[3])
                elif mdist >= 5.2:
                    c.px(x, y, ink[0])  # Inner black warning diamond border line
                else:
                    c.px(x, y, yl[4] if x <= cx_d else yl[3])

    # Bold Black Hazard Exclamation / Dead-End "!" + T-bar Symbol inside yellow diamond
    c.hline(10, 14, 9, ink[0])   # Dead-end red/black crossbar!
    c.hline(10, 14, 8, rd[3])    # Red dead-end block bar at top of T!
    c.vline(12, 10, 15, ink[0])  # Road stem
    c.vline(11, 10, 15, ink[0])

    # Heavy rust corrosion eating into lower-right edge & bolt holes of diamond sign
    for rx, ry, rcol in [
        (12, 6, ch[3]), (12, 17, br[3]), (16, 13, br[3]), (17, 13, ch[2]),
        (15, 14, og[2]), (14, 16, br[2]), (8, 14, ch[3]),
    ]:
        c.px(rx, ry, rcol)

    # 3) Weathered Red-and-White Reflective Roadside Guard Post (x=19..25, y=21..44)
    # Positioned slightly forward-right for crisp 3/4 spatial depth!
    # Cylindrical steel guard post body (x=19..25, y=23..44) with alternating red & white reflective bands
    for py in range(24, 44):
        band_red = ((py - 24) // 4) % 2 == 0
        c.px(19, py, kr[0])
        c.px(25, py, kr[0])
        if band_red:
            c.px(20, py, rd[3])
            c.px(21, py, rd[4])
            c.px(22, py, rd[3])
            c.px(23, py, rd[2])
            c.px(24, py, rd[1])
        else:
            c.px(20, py, cw[4])
            c.px(21, py, wh[5])
            c.px(22, py, cw[4])
            c.px(23, py, cw[3])
            c.px(24, py, cw[1])
    c.hline(20, 24, 44, kr[0])

    # 4px-Tall 3/4 Elliptical Rounded Dome Cap on top of the guard post (y=21..24)
    c.hline(20, 24, 21, kr[0])
    c.hline(19, 25, 22, rd[2])
    c.hline(20, 24, 22, rd[4])
    c.hline(20, 23, 23, rd[5])
    c.hline(20, 24, 24, rd[2])
    # Amber-orange round roadside reflector lens mounted near top of guard post (x=21..23, y=26..28)
    c.rect(21, 26, 23, 28, kr[0])
    c.px(21, 27, og[5])
    c.px(22, 27, yl[5])
    c.px(22, 26, og[4])

    # Rust & grime streaks on the guard post
    c.px(23, 30, ch[3])
    c.px(23, 31, br[2])
    c.px(21, 38, ch[2])

    # 4) Forest Moss, Weeds & Creeping Low Forest Mist Wisps (y=36..46)
    draw_moss_cluster(c, 8, 39, size=2, hanging=2)
    draw_moss_cluster(c, 18, 41, size=2, hanging=2)
    c.px(5, 42, fl[2])
    c.px(26, 42, ms[2])

    # Drifting pale blue-grey forest mist ribbons curling organically around posts
    c.hline(4, 9, 35, gl[4])
    c.hline(5, 8, 35, cw[4])
    c.hline(3, 11, 36, kw[4])
    c.px(2, 36, kw[3])
    c.hline(17, 26, 38, gl[4])
    c.hline(19, 24, 38, cw[4])
    c.hline(15, 28, 39, kw[4])
    c.px(29, 39, kw[3])
    c.hline(7, 15, 42, gl[4])
    c.hline(5, 18, 43, kw[3])

    c.save("jp-j17-dead-end-sign-r")


# ---------------------------------------------------------------------------
# 6. jp-j17-cursed-busstop (2x4 = 32x64, Class A)
# Crooked rusted lonely forest bus-stop pole sign beneath a dim flickering
# bare bulb and peeling timetable.
# ---------------------------------------------------------------------------
def gen_cursed_busstop() -> None:
    c = PixelCanvas(32, 64)
    kr = P["kuro"]
    st = P["steel"]
    pv = P["pavement"]
    cn = P["concrete"]
    tl = P["tile"]
    bl = P["blue"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    yl = P["yellow"]
    og = P["orange"]
    br = P["brick"]
    ch = P["cha"]
    rd = P["red"]
    ms = P["moss"]
    fl = P["foliage"]
    ink = P["ink"]

    # Ground contact shadow (bottom-right bias)
    c.ellipse_fill(16.5, 59.5, 9.5, 3.2, kr[0])
    c.ellipse_fill(17.5, 60.2, 8.5, 2.5, kr[1])

    # 1) Heavy Cylindrical Rural Japanese Concrete Drum Base (x=7..24, y=50..60)
    # 5px deep 3/4 elliptical concrete top cap (y=50..54) + 6px cylinder wall (y=54..60)
    for y in range(53, 60):
        c.hline(8, 23, y, pv[2])
        c.px(7, y, kr[0])
        c.px(8, y, pv[3])
        c.px(9, y, cn[3])
        c.px(21, y, pv[1])
        c.px(22, y, pv[0])
        c.px(23, y, kr[0])
    # Rounded bottom front contour of drum cylinder
    c.hline(9, 22, 60, kr[0])
    c.hline(10, 20, 59, pv[1])
    # 5px 3/4 elliptical top face of concrete drum (cx=15.5, cy=52.2, rx=8.0, ry=2.6)
    c.ellipse_fill(15.5, 52.2, 8.2, 2.7, kr[0])
    c.ellipse_fill(15.5, 52.2, 7.3, 2.1, cn[3])
    c.hline(10, 18, 51, cn[4])
    c.hline(10, 20, 54, cn[4])  # Front 3/4 lip highlight of drum!
    # Crack & moss on concrete drum base
    c.line(18, 53, 20, 58, pv[0])
    draw_moss_cluster(c, 9, 57, size=2, hanging=2)
    draw_moss_cluster(c, 21, 58, size=2, hanging=1)

    # Rusted iron pole collar ring on top center of drum (x=13..18, y=50..52)
    c.rect(13, 51, 18, 52, ch[2])
    c.hline(14, 17, 50, st[3])

    # 2) Tall Crooked Rusted Steel Bus-Stop Pole (y=8..51)
    # Subtle crooked lean: x=15..17 near base, shifting 1px left to x=14..16 above y=32
    for py in range(28, 51):
        px0 = 15 if py >= 38 else 14
        c.px(px0, py, kr[0])
        c.px(px0 + 1, py, st[4] if py % 4 != 0 else ch[3])
        c.px(px0 + 2, py, br[2] if py % 3 == 0 else st[1])
        c.px(px0 + 3, py, kr[0])

    # 3) Round Vintage Rural Japanese Bus-Stop Sign ("バス" / Kisaragi-style disc, cx=15, cy=20, r=8.2)
    # 3/4 metal rim thickness on right/top-right (cx+1)
    c.ellipse_fill(16.0, 20.0, 8.2, 8.2, kr[0])
    c.ellipse_fill(15.8, 20.0, 7.6, 7.6, ch[2])
    # Front circular enamel plate (cx=14.8, cy=20.0, r=7.8)
    for y in range(12, 29):
        for x in range(7, 24):
            d = math.hypot(x - 14.8, y - 20.0)
            if d <= 7.8:
                if d >= 6.8:
                    c.px(x, y, kr[0])
                elif 17 <= y <= 22:
                    # Faded blue horizontal center band across round bus sign
                    c.px(x, y, bl[2] if x > 15 else tl[3])
                else:
                    # Dirty aged cream/white upper & lower crescents
                    c.px(x, y, cr[4] if x < 16 else cw[2])

    # Warm flickering bulb light spill illuminating the top crown of the round sign!
    c.hline(12, 17, 13, yl[4])
    c.hline(13, 16, 14, cr[6])

    # Tiny bus silhouette / faded white route kanji across the blue center band
    c.rect(10, 18, 14, 20, wh[5])
    c.px(11, 19, tl[1])
    c.px(13, 19, tl[1])
    for kx in (16, 18, 20):
        c.px(kx, 19, cw[4])
        c.px(kx, 20, cw[3])
    # Dark faded "きさらぎ" / station name strokes on lower crescent
    for kx in (11, 13, 15, 17):
        c.px(kx, 24, ink[1])
    # Heavy rust corrosion & peeling paint patches on round sign
    for rx, ry, rcol in [
        (9, 16, ch[3]), (10, 16, br[3]), (19, 15, br[2]), (20, 16, ch[2]),
        (20, 22, br[3]), (19, 23, ch[3]), (11, 26, br[2]),
    ]:
        c.px(rx, ry, rcol)

    # 4) Gooseneck Conduit Arm & Dim Flickering Bare Bulb Overhead (y=3..12)
    # Conduit pipe rising from top of sign & arching forward-left
    c.vline(15, 5, 12, kr[0])
    c.vline(16, 6, 12, st[2])
    c.hline(13, 15, 4, kr[0])
    c.hline(13, 16, 5, ch[3])
    # Small rusted conical tin shade hood (x=10..17, y=5..7) with 3/4 rounded top
    c.hline(12, 15, 5, st[4])
    c.hline(11, 16, 6, st[2])
    c.hline(10, 17, 7, kr[0])
    # Dim flickering bare glass bulb hanging at (13..14, y=8..10) + warm amber glow pixels
    c.px(13, 8, wh[6])
    c.px(14, 8, yl[5])
    c.px(13, 9, yl[5])
    c.px(14, 9, og[4])
    c.px(12, 8, og[3])
    c.px(15, 8, og[2])
    c.px(13, 10, og[3])

    # 5) Rusted Timetable Frame & Peeling Yellowed Paper Schedule (x=9..21, y=32..45)
    # 3px 3/4 angled metal rain-hood top lip (y=32..34) + timetable frame (y=35..45)
    draw_box_34(
        c, 9, 21, y_top=32, top_depth=3, y_bot=45,
        ramp=st, outline=kr[0], hi_idx=4, top_idx=3, front_idx=1, shade_idx=0
    )
    c.px(20, 33, ch[3])
    c.px(10, 44, br[2])
    # Aged yellowed timetable sheet inside (x=11..19, y=35..43)
    c.rect(11, 35, 19, 43, cr[4])
    c.hline(11, 17, 35, cr[5])
    c.hline(11, 19, 36, rd[2])  # Faded red header stripe on timetable
    # Almost-empty rural schedule grid lines
    c.vline(14, 37, 42, cr[2])
    c.px(12, 38, ink[1])
    c.px(16, 39, ink[1])
    # Torn bottom-right corner peeling & curling outward!
    c.rect(16, 41, 19, 43, st[0])      # Dark backing exposed behind peeled corner
    c.line(16, 41, 20, 44, cr[5])      # Curled paper flap drooping out over frame
    c.line(17, 42, 20, 45, cr[3])

    c.save("jp-j17-cursed-busstop")


# ---------------------------------------------------------------------------
# 7. jp-j17-stone-cairn-jp (3x2 = 48x32, Class B)
# Ominous stacked river-stone cairns beside a small faded crimson-and-white
# spinning pinwheel in dusk fog.
# ---------------------------------------------------------------------------
def gen_stone_cairn_jp() -> None:
    c = PixelCanvas(48, 32)
    kr = P["kuro"]
    st = P["stone"]
    ib = P["ibushi"]
    kw = P["kawara"]
    pv = P["pavement"]
    ms = P["moss"]
    rd = P["red"]
    mp = P["maple"]
    wh = P["white"]
    cr = P["cream"]
    cw = P["coolwhite"]
    sw = P["straw"]
    yl = P["yellow"]

    # Ground contact shadows & damp riverside pebble bed (x=4..43, y=23..29)
    c.ellipse_fill(11.5, 26.2, 6.8, 2.4, kr[0])
    c.ellipse_fill(22.5, 27.5, 8.5, 3.0, kr[0])
    c.ellipse_fill(39.0, 26.8, 5.5, 2.2, kr[0])
    c.px(34, 28, kr[0])
    c.px(35, 28, kr[1])

    def draw_river_cobble(cx_s: float, cy_s: float, rx_s: float, ry_s: float, ramp: list[RGBA]) -> None:
        """Plump 3/4 flattened river stone with dark crevice base, mid body, and top-left 3/4 highlight."""
        c.ellipse_fill(cx_s, cy_s + 0.5, rx_s + 0.4, ry_s + 0.4, kr[0])
        c.ellipse_fill(cx_s, cy_s, rx_s, ry_s, ramp[2])
        c.ellipse_fill(cx_s - 0.3, cy_s - 0.3, max(1.0, rx_s - 0.7), max(0.8, ry_s - 0.5), ramp[3])
        c.ellipse_fill(cx_s - 0.7, cy_s - 0.6, max(0.8, rx_s * 0.55), max(0.6, ry_s * 0.48), ramp[5])

    # Dusk fog tendril behind stones (soft tapered wisps)
    c.hline(5, 16, 22, kw[3])
    c.hline(7, 13, 22, kw[4])
    c.hline(27, 42, 23, kw[3])
    c.hline(30, 39, 22, kw[4])

    # 1) Rear-Left Secondary Cairn Stack (5 river stones, x=6..16, y=11..26)
    draw_river_cobble(11.0, 24.5, 5.2, 2.2, ib)
    draw_moss_cluster(c, 8, 25, size=1, hanging=0)
    draw_river_cobble(11.2, 21.2, 4.3, 1.9, st)
    draw_river_cobble(10.8, 18.2, 3.4, 1.6, kw)
    draw_river_cobble(11.2, 15.6, 2.6, 1.4, ib)
    draw_river_cobble(11.0, 13.3, 1.8, 1.1, st)

    # 2) Right Short Cairn Stack (4 river stones, x=35..43, y=17..27)
    draw_river_cobble(39.0, 25.2, 4.4, 2.0, pv)
    draw_river_cobble(38.8, 22.4, 3.4, 1.6, ib)
    draw_river_cobble(39.2, 19.9, 2.5, 1.3, st)
    draw_river_cobble(39.0, 17.8, 1.6, 1.0, kw)

    # 3) Central Tall Precarious Sai-no-Kawara Main Cairn (7 stacked river stones, x=15..29, y=4..28)
    draw_river_cobble(22.0, 25.8, 6.8, 2.6, ib)
    draw_moss_cluster(c, 17, 26, size=2, hanging=0)
    draw_moss_cluster(c, 26, 27, size=1, hanging=0)
    draw_river_cobble(22.2, 22.2, 5.6, 2.3, st)
    draw_river_cobble(21.6, 18.8, 4.7, 2.0, kw)
    draw_river_cobble(22.3, 15.6, 3.9, 1.8, ib)
    draw_river_cobble(21.8, 12.6, 3.1, 1.5, st)
    draw_river_cobble(22.2, 9.9, 2.3, 1.3, pv)
    draw_river_cobble(22.0, 7.5, 1.6, 1.1, ib)
    # Tiny precarious top pebble
    c.px(21, 5, kr[0])
    c.px(22, 5, st[5])
    c.px(22, 6, st[2])

    # Scattered small loose river pebbles on ground
    for px_p, py_p, pcol in [(6, 27, ib[3]), (15, 28, st[3]), (29, 28, kw[4]), (44, 27, pv[3])]:
        c.px(px_p, py_p, pcol)
        c.px(px_p + 1, py_p, kr[0])

    # 4) Faded Crimson-and-White Spinning Pinwheel (Kazaguruma, x=29..37, y=8..27)
    # Slender bamboo stick planted in gravel at x=33, y=14..27
    c.vline(33, 14, 27, sw[3])
    c.vline(34, 15, 27, kr[0])
    c.px(33, 18, sw[4])
    c.px(33, 23, sw[4])

    # 4 Curved Folded Pinwheel Vanes around hub (33, 12)
    # Top-left vane (faded crimson)
    for vx, vy, vcol in [
        (32, 11, rd[4]), (31, 10, rd[4]), (30, 10, rd[3]), (30, 11, mp[3]),
        (31, 11, rd[3]), (31, 9, rd[2]), (32, 9, mp[2]), (32, 10, rd[4]),
    ]:
        c.px(vx, vy, vcol)
    # Top-right vane (weathered white/cream)
    for vx, vy, vcol in [
        (34, 11, wh[5]), (35, 10, wh[5]), (35, 9, cw[4]), (36, 10, cr[4]),
        (36, 11, wh[4]), (34, 10, cw[3]), (35, 11, wh[5]), (37, 11, cw[2]),
    ]:
        c.px(vx, vy, vcol)
    # Bottom-right vane (faded crimson)
    for vx, vy, vcol in [
        (34, 13, rd[3]), (35, 14, rd[4]), (36, 14, rd[3]), (36, 13, mp[3]),
        (35, 13, rd[3]), (35, 15, rd[2]), (34, 15, mp[2]), (34, 14, rd[3]),
    ]:
        c.px(vx, vy, vcol)
    # Bottom-left vane (weathered white/cream)
    for vx, vy, vcol in [
        (32, 13, cr[5]), (31, 14, wh[4]), (31, 15, cw[3]), (30, 14, cr[4]),
        (30, 13, wh[5]), (32, 14, cw[3]), (31, 13, cr[5]), (29, 13, cw[2]),
    ]:
        c.px(vx, vy, vcol)
    # Central yellow/wood bead hub
    c.px(33, 12, yl[5])
    c.px(33, 13, sw[2])

    # Low foreground dusk fog wisp drifting past base stones
    c.hline(7, 19, 29, kw[4])
    c.hline(10, 16, 28, cw[3])
    c.hline(26, 36, 29, kw[4])

    c.save("jp-j17-stone-cairn-jp")


# ---------------------------------------------------------------------------
# 8. jp-j17-red-torii-fog (3x3 = 48x48, Class A)
# Weathered peeling vermilion miniature forest torii gate half-wrapped in
# creeping ivy and ghostly ground mist. Open walkthrough, NO people.
# ---------------------------------------------------------------------------
def gen_red_torii_fog() -> None:
    c = PixelCanvas(48, 48)
    kr = P["kuro"]
    ib = P["ibushi"]
    kw = P["kawara"]
    st = P["stone"]
    rd = P["red"]
    mp = P["maple"]
    ak = P["aka"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    ms = P["moss"]
    fl = P["foliage"]
    md = P["midori"]
    gl = P["glass"]
    cw = P["coolwhite"]

    # Ground contact shadows ONLY under left & right pillar bases (center x=16..31 OPEN walkthrough!)
    c.ellipse_fill(12.0, 44.0, 5.5, 2.2, kr[0])
    c.ellipse_fill(36.0, 44.0, 5.5, 2.2, kr[0])

    # 1) Mossy Stone Pedestal Bases (Kamebara) for Left (x=8..15) & Right (x=32..39) Pillars
    for bx_c in (11.5, 35.5):
        c.ellipse_fill(bx_c, 42.5, 4.6, 2.2, kr[0])
        c.ellipse_fill(bx_c, 41.6, 4.4, 2.0, st[1])
        c.ellipse_fill(bx_c, 40.8, 4.0, 1.6, st[3])
        c.hline(int(bx_c - 2), int(bx_c + 1), 40, st[4])

    # 2) Cylindrical Left (x=9..14) & Right (x=33..38) Weathered Vermilion Pillars (y=11..41)
    for px0 in (9, 33):
        for py in range(11, 42):
            c.px(px0, py, mp[0])
            c.px(px0 + 1, py, rd[3])
            c.px(px0 + 2, py, rd[4])
            c.px(px0 + 3, py, rd[2])
            c.px(px0 + 4, py, mp[2])
            c.px(px0 + 5, py, mp[0])
        # Peeling vermilion lacquer patches exposing raw aged grey-brown cedar wood underneath!
        peel_spots = [(1, 22), (2, 23), (2, 24), (3, 30), (2, 31), (1, 35), (3, 19)]
        for dx, py in peel_spots:
            c.px(px0 + dx, py, cd[3] if dx <= 2 else wd[2])

    # 3) Secondary Tie-Beam (Nuki, x=5..42, y=15..18) + Central Strut (Gakuzuka, x=22..25, y=11..15)
    # Nuki has a 2px 3/4 top edge (y=15..16) + front face (y=17..18), leaving y=19..47 OPEN below!
    c.rect(5, 15, 42, 18, rd[2])
    c.hline(5, 42, 15, mp[0])
    c.hline(6, 41, 16, rd[4])  # 3/4 top plane of nuki tie-beam
    c.hline(6, 41, 17, mp[2])
    c.hline(5, 42, 18, mp[0])
    c.vline(5, 15, 18, mp[0])
    c.vline(42, 15, 18, mp[0])
    # Wooden wedges (kusabi) where nuki pierces pillars
    c.rect(14, 15, 15, 17, dw[3])
    c.rect(32, 15, 33, 17, dw[3])
    # Peeling paint on right nuki
    c.hline(28, 30, 16, cd[3])
    c.hline(29, 31, 17, wd[2])

    # Central strut & weathered dark-wood shrine tablet (額束, x=21..26, y=10..16)
    c.rect(21, 10, 26, 16, dw[2])
    c.box(21, 10, 26, 16, dw[0])
    c.rect(22, 11, 25, 15, dw[3])
    c.px(23, 12, cd[5])  # Faded gold/wood glyph stroke
    c.px(24, 14, cd[4])

    # 4) Class A 6px-Deep 3/4 Top Lintel Crossbeam (Kasagi + Shimaki, x=2..45, y=3..11)
    # Slight graceful Myojin curve: outer wingtips (x=2..7 and x=40..45) curve up by 1px!
    for x in range(2, 46):
        curve = -1 if (x <= 7 or x >= 40) else 0
        yt = 4 + curve
        # Dark copper/kuro-kawara 5px deep 3/4 top roof cap (yt .. yt+4)
        c.px(x, yt, kr[0])
        c.px(x, yt + 1, ib[4] if x < 30 else ib[3])
        c.px(x, yt + 2, ib[3])
        c.px(x, yt + 3, ib[2])
        c.px(x, yt + 4, ib[5] if 4 <= x <= 42 else ib[3])  # Front 3/4 lip of kasagi cap!
        # Vermilion under-lintel (shimaki, yt+5 .. yt+6)
        if 4 <= x <= 43:
            c.px(x, yt + 5, rd[3] if x % 7 != 0 else cd[3])
            c.px(x, yt + 6, mp[1])
            c.px(x, yt + 7, mp[0])
    c.vline(2, 3, 7, kr[0])
    c.vline(45, 3, 7, kr[0])

    # 5) Creeping Forest Ivy Half-Wrapping Left Pillar, Left Lintel & Right Base
    # Thick woody vine stem & leafy clusters spiraling up left pillar (x=8..15, y=10..40)
    ivy_clusters = [
        (7, 5, 2, 2), (11, 6, 3, 3), (16, 7, 2, 3), (19, 8, 2, 2),
        (10, 14, 2, 2), (14, 17, 2, 3), (11, 21, 2, 2), (9, 25, 2, 2),
        (13, 28, 2, 2), (10, 33, 2, 2), (12, 37, 3, 2),
        (36, 6, 2, 2), (35, 35, 2, 2), (38, 39, 3, 2),
    ]
    for ix, iy, isz, ihang in ivy_clusters:
        draw_moss_cluster(c, ix, iy, size=isz, hanging=ihang)
    # Brighter ivy leaf accents
    for lx, ly in [(11, 6), (15, 8), (13, 17), (10, 25), (12, 33), (37, 39)]:
        c.px(lx, ly, md[4])

    # 6) Ghostly Ground Mist Curling Around Pillar Bases (leaving center x=18..29 clear walkthrough!)
    # Left mist tendril (x=2..18, y=38..45)
    c.ellipse_fill(9.5, 42.5, 7.0, 2.2, kw[4])
    c.ellipse_fill(9.0, 42.0, 5.5, 1.5, gl[5])
    c.hline(5, 13, 41, cw[4])
    c.hline(13, 17, 43, kw[5])
    # Right mist tendril (x=30..45, y=38..45)
    c.ellipse_fill(38.0, 42.5, 7.0, 2.2, kw[4])
    c.ellipse_fill(38.5, 42.0, 5.5, 1.5, gl[5])
    c.hline(34, 42, 41, cw[4])
    c.hline(30, 34, 43, kw[5])

    c.save("jp-j17-red-torii-fog")


# ---------------------------------------------------------------------------
# 9. jp-j17-spirit-willow (3x4 = 48x64, Class A, urbanClass: tree-boulevard)
# Drooping moonlit Japanese weeping willow tree flanked by two eerie glowing
# cyan-white floating hitodama spirit wisps.
# Follows mc-c-city-tree-keyaki.png multi-clustered canopy & textured bark grammar!
# ---------------------------------------------------------------------------
def gen_spirit_willow() -> None:
    c = PixelCanvas(48, 64)
    kr = P["kuro"]
    dw = P["darkwood"]
    wd = P["wood"]
    sl = P["soil"]
    ms = P["moss"]
    fl = P["foliage"]
    md = P["midori"]
    tl = P["teal"]
    gl = P["glass"]
    bl = P["blue"]
    cw = P["coolwhite"]
    wh = P["white"]
    kw = P["kawara"]

    # 1) 2-Step Opaque Ground Contact Shadow (mc-c-city-tree-keyaki grammar, y=54..62)
    c.ellipse_fill(25.0, 58.5, 16.5, 4.2, kr[1])
    c.ellipse_fill(24.5, 58.5, 14.2, 3.3, kr[0])

    # Mossy earth root mound & spreading gnarled roots (x=15..33, y=52..60)
    c.ellipse_fill(24.0, 57.2, 8.5, 2.4, ms[0])
    c.hline(17, 23, 56, ms[2])
    c.hline(26, 31, 57, fl[1])

    # 2) Gnarled Leaning Willow Trunk & Upper Forked Boughs (x=18..30, y=24..58)
    # Trunk leans subtly left then forks into graceful arching willow limbs
    for ty in range(31, 58):
        shift = 0 if ty < 45 else (ty - 45) // 4
        tx0 = 21 - shift // 2
        w_tr = 5 if ty < 48 else (6 if ty < 54 else 8)
        for dx in range(w_tr):
            x = tx0 + dx
            if dx == 0:
                col = dw[0]
            elif dx == 1:
                col = kw[3] if ty % 4 == 0 else wd[3]  # Cool moonlit bark rim highlight!
            elif dx == 2:
                col = wd[2] if (ty + dx) % 3 != 0 else dw[2]
            elif dx < w_tr - 1:
                col = dw[2] if ty % 3 == 0 else dw[1]
            else:
                col = dw[0]
            c.px(x, ty, col)
    # Spreading root flares at trunk base (y=55..59)
    c.line(20, 54, 16, 58, wd[2])
    c.line(19, 55, 15, 58, dw[0])
    c.line(27, 54, 31, 58, dw[2])
    c.line(28, 55, 32, 58, dw[0])
    c.px(23, 44, dw[0])  # Dark hollow knot in ancient willow bark
    c.px(23, 45, dw[0])
    # Main forked limbs reaching up into crown (y=23..32)
    c.line(22, 32, 14, 23, dw[2])
    c.line(21, 32, 13, 23, wd[3])
    c.line(24, 31, 24, 21, dw[2])
    c.line(25, 32, 34, 23, dw[1])
    c.line(26, 32, 35, 24, dw[0])

    # 3) Multi-Layered Moonlit Willow Crown Clusters (7 organic leaf domes, NO smooth lollipop!)
    crown_clusters = [
        # (cx, cy, rx, ry, bright_bias)
        (24.0, 9.0, 8.5, 5.8, True),    # Top apex dome
        (14.5, 13.5, 8.0, 5.8, True),   # Upper-left moonlit shoulder
        (33.5, 14.0, 8.2, 5.8, False),  # Upper-right shaded shoulder
        (9.5, 20.5, 6.8, 5.5, True),    # Mid-left cascading lobe
        (38.5, 21.0, 6.8, 5.5, False),  # Mid-right cascading lobe
        (20.0, 17.5, 7.5, 5.5, True),   # Center-left leaf pocket
        (29.0, 18.5, 7.5, 5.5, False),  # Center-right leaf pocket
    ]
    # Base deep foliage mass
    for cx_l, cy_l, rx_l, ry_l, _ in crown_clusters:
        c.ellipse_fill(cx_l, cy_l, rx_l, ry_l, md[1])
    # Sculpted 2~5px leaf sub-clusters, deep valley crevices, and silvery-cyan moonlit crown highlights!
    for cx_l, cy_l, rx_l, ry_l, is_lit in crown_clusters:
        # Deep inner bottom-right crevice shadow between lobes
        c.ellipse_fill(cx_l + 1.4, cy_l + 1.8, rx_l * 0.65, ry_l * 0.55, md[0])
        # Mid-tone moonlit willow foliage body
        c.ellipse_fill(cx_l - 0.8, cy_l - 0.8, rx_l * 0.78, ry_l * 0.72, md[3] if is_lit else md[2])
        # Upper-left 2~4px clustered leaf highlights
        if is_lit:
            c.ellipse_fill(cx_l - 2.0, cy_l - 1.8, rx_l * 0.45, ry_l * 0.40, md[5])
            c.hline(int(cx_l - 3), int(cx_l - 1), int(cy_l - 3), md[6])
        else:
            c.ellipse_fill(cx_l - 1.5, cy_l - 1.5, rx_l * 0.42, ry_l * 0.38, md[4])

    # Ragged natural leaf silhouette notches & protruding twigs around outer canopy edge
    for lx, ly, lcol in [
        (21, 3, md[6]), (24, 3, md[5]), (12, 7, md[6]), (8, 13, md[5]), (4, 18, md[4]),
        (35, 8, md[4]), (41, 15, md[3]), (44, 20, md[2]),
        (18, 12, md[0]), (27, 13, md[0]), (23, 21, fl[0]), (31, 22, fl[0]),
    ]:
        c.px(lx, ly, lcol)

    # 4) Signature Drooping Weeping-Willow Frond Curtains (y=17..48)
    # Lush overlapping leaf-tuft curtains on left & right flanks, shorter arched curtains across center
    # First lay darker backing willow drape masses on left (x=5..17, y=18..36) & right (x=31..43, y=19..37)
    for bx, by1, by2 in [
        (6, 19, 34), (7, 18, 38), (9, 18, 40), (11, 19, 37), (13, 19, 35), (15, 20, 32),
        (32, 20, 32), (34, 20, 36), (36, 19, 39), (38, 19, 38), (40, 20, 36), (41, 21, 33),
    ]:
        c.vline(bx, by1, by2, md[1])

    fronds = [
        # Left weeping curtain (x=4..18, cascading down to y=36..47)
        (4, 21, 38, True, 0), (5, 20, 41, False, 1), (7, 18, 45, True, 0),
        (8, 19, 47, True, -1), (10, 18, 43, True, 0), (11, 20, 39, False, 1),
        (13, 19, 45, True, 0), (15, 20, 40, False, 0), (17, 20, 35, True, -1),
        # Center-front shorter hanging fronds (x=19..29, y=19..32 — keeps gnarled trunk readable!)
        (19, 20, 32, True, 0), (21, 20, 29, False, 0), (23, 19, 28, True, 0),
        (26, 20, 30, True, 0), (28, 20, 32, False, 0),
        # Right weeping curtain (x=30..44, cascading down to y=36..47)
        (30, 21, 35, False, 0), (32, 20, 39, True, 1), (34, 20, 44, False, 0),
        (35, 19, 42, True, 0), (37, 19, 47, True, -1), (39, 19, 43, False, 0),
        (40, 20, 46, True, 0), (42, 20, 41, False, -1), (44, 22, 37, False, 0),
    ]
    for fx, fy1, fy2, bright_strand, sway_dir in fronds:
        for fy in range(fy1, fy2 + 1):
            sway = sway_dir if (fy > fy1 + 11 and ((fy + fx) // 6) % 2 == 1) else 0
            sx = fx + sway
            if (fy * 3 + fx) % 7 == 0 and fy > fy2 - 5:
                continue
            if fy < fy1 + 5:
                col = md[5] if bright_strand else md[3]
            elif fy < fy2 - 5:
                col = md[4] if (bright_strand and (fy + fx) % 3 != 0) else (md[2] if fy % 2 == 0 else md[1])
            else:
                col = tl[3] if (bright_strand and fy % 2 == 0) else md[2]
            c.px(sx, fy, col)
            # Occasional 2px leaf-tuft thickening on upper/mid drooping boughs
            if bright_strand and (fy1 + 3 <= fy <= fy2 - 9) and (fy + fx) % 5 == 0:
                c.px(sx + 1, fy, md[3])

    # 5) Two Eerie Glowing Cyan-White Floating Hitodama (人魂) Spirit Wisps!
    def draw_hitodama(hx: int, hy: int, tail_dir: int) -> None:
        # Outer eerie blue-cyan aura halo around flame head
        c.ellipse_fill(hx, hy, 3.2, 3.4, bl[2])
        c.ellipse_fill(hx, hy, 2.4, 2.6, tl[4])
        # Luminous cyan-white spirit core
        c.rect(hx - 1, hy - 1, hx + 1, hy + 1, gl[6])
        c.px(hx, hy, wh[6])
        c.px(hx - 1, hy, wh[6])
        c.px(hx, hy - 1, cw[5])
        # Wispy curving ghostly flame tail rising upward
        c.px(hx, hy - 3, tl[5])
        c.px(hx + tail_dir, hy - 3, gl[5])
        c.px(hx + tail_dir, hy - 4, tl[4])
        c.px(hx + tail_dir, hy - 5, gl[4])
        c.px(hx, hy - 6, bl[4])
        c.px(hx + tail_dir, hy - 7, bl[3])
        # Tiny detached floating spirit spark motes
        c.px(hx - tail_dir * 2, hy - 4, gl[6])
        c.px(hx + tail_dir * 2, hy - 8, tl[4])

    # Left Hitodama hovering at (9, 50) & Right Hitodama hovering higher at (40, 35)
    draw_hitodama(9, 50, tail_dir=-1)
    draw_hitodama(40, 34, tail_dir=1)

    # Cyan spirit-light rim reflections cast onto nearby willow fronds & trunk!
    for rx, ry in [(12, 46), (10, 43), (8, 46), (19, 49), (36, 35), (36, 37), (38, 39)]:
        if c.get(rx, ry)[3] == 255:
            c.px(rx, ry, tl[5])

    c.save("jp-j17-spirit-willow")


# ---------------------------------------------------------------------------
# 10. jp-j17-fog-wisp-decal (4x2 = 64x32, Class C)
# Walkable ground decal of low creeping ghostly pale-blue mist wisps drifting
# across dark ground.
# ---------------------------------------------------------------------------
def gen_fog_wisp_decal() -> None:
    c = PixelCanvas(64, 32)
    kr = P["kuro"]
    kw = P["kawara"]
    gl = P["glass"]
    bl = P["blue"]
    cw = P["coolwhite"]

    def draw_mist_ribbon(
        x_start: int,
        x_end: int,
        y_center: float,
        amp: float,
        phase: float,
        half_h: float,
        bright_core: bool = True,
    ) -> None:
        """3/4 foreshortened horizontal S-curved creeping mist ribbon with stepped cool-blue tones."""
        span = max(1, x_end - x_start)
        for x in range(x_start, x_end + 1):
            u = (x - x_start) / span  # 0.0 -> 1.0
            taper = math.sin(math.pi * u)  # Smoothly tapers to 1px tendrils at both ends!
            cy_loc = y_center + amp * math.sin(phase + u * math.pi * 1.7)
            hh = max(0.6, half_h * taper)
            y0 = int(math.floor(cy_loc - hh - 0.5))
            y1 = int(math.ceil(cy_loc + hh + 0.5))
            for y in range(y0, y1 + 1):
                dy_norm = abs(y - cy_loc) / max(0.7, hh + 0.5)
                if dy_norm > 1.0:
                    continue
                if y > cy_loc + hh * 0.45:
                    # Dark damp ground-hugging underside of mist bank
                    col = kr[2] if dy_norm > 0.82 else kw[2]
                elif dy_norm > 0.72:
                    col = kw[3] if y >= cy_loc else gl[3]
                elif dy_norm > 0.38:
                    col = gl[4] if bright_core else kw[3]
                else:
                    col = gl[5] if bright_core else gl[4]
                c.px(x, y, col)
            # Crisp ghostly pale-blue / cool-white crest wisp along upper-left lit ridge
            if bright_core and 0.18 < u < 0.82 and int(x) % 5 != 0:
                crest_y = int(round(cy_loc - hh * 0.3))
                c.px(x, crest_y, gl[6] if (0.32 < u < 0.68) else cw[4])

    # Three overlapping 3/4 foreshortened horizontal mist streams with transparent ground gaps between
    # Rear upper-left to mid-right mist bank (y ~ 8)
    draw_mist_ribbon(5, 45, y_center=8.2, amp=1.6, phase=0.3, half_h=2.7, bright_core=True)
    # Mid right-to-left drifting spirit mist stream (y ~ 15.5)
    draw_mist_ribbon(16, 60, y_center=15.5, amp=2.0, phase=2.1, half_h=3.1, bright_core=True)
    # Foreground low creeping mist ribbon (x=3..49, y ~ 23.5)
    draw_mist_ribbon(3, 50, y_center=23.4, amp=1.7, phase=4.0, half_h=2.8, bright_core=True)
    # Secondary subtle dark-blue mist pocket bridging lower-right (x=38..58, y ~ 26)
    draw_mist_ribbon(38, 58, y_center=25.8, amp=1.1, phase=1.0, half_h=1.9, bright_core=False)

    # Delicate curling tendril hooks & detached floating mist wisps at ribbon tips
    tendrils = [
        # Upper-right trailing wisps
        (46, 8, kw[4]), (47, 8, gl[4]), (48, 7, gl[5]), (49, 7, kw[3]),
        (52, 6, kw[4]), (53, 6, gl[5]), (54, 6, kw[3]),
        # Mid-left curling tendril
        (14, 15, kw[3]), (13, 14, gl[4]), (12, 14, gl[5]), (11, 15, kw[3]),
        (7, 15, kw[3]), (8, 15, gl[4]), (9, 15, kw[4]),
        # Foreground trailing wisps
        (51, 23, kw[4]), (52, 22, gl[5]), (53, 22, cw[4]), (54, 23, kw[3]),
        (59, 20, kw[3]), (60, 20, gl[4]),
        # Bright spectral highlights inside mist crests
        (22, 8, cw[5]), (23, 8, cw[5]),
        (35, 14, cw[5]), (36, 14, cw[5]), (37, 14, gl[6]),
        (24, 23, cw[5]), (25, 23, cw[5]), (26, 23, gl[6]),
    ]
    for tx, ty, tcol in tendrils:
        c.px(tx, ty, tcol)

    c.save("jp-j17-fog-wisp-decal")


# ---------------------------------------------------------------------------
# QA Sheet Builder (preview_4x.png) & Entrypoint
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j17-tunnel-arch-old", 4, 3, "A"),
    ("jp-j17-haunted-phonebt", 2, 3, "A"),
    ("jp-j17-cursed-vending", 2, 3, "A"),
    ("jp-j17-keepout-tape-b", 4, 2, "B"),
    ("jp-j17-dead-end-sign-r", 2, 3, "A"),
    ("jp-j17-cursed-busstop", 2, 4, "A"),
    ("jp-j17-stone-cairn-jp", 3, 2, "B"),
    ("jp-j17-red-torii-fog", 3, 3, "A"),
    ("jp-j17-spirit-willow", 3, 4, "A"),
    ("jp-j17-fog-wisp-decal", 4, 2, "C"),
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
        "J17 Japanese Horror, Grave & Occult - Batch j17_b06 Haunted Tunnel, Phone Booth, Kisaragi Bus Stop & Fog (4x QA + 1x | fable-city.json)",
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
        extra = " | tree-boulevard" if name == "jp-j17-spirit-willow" else ""
        draw.text((x0 + 12, y0 + cell_h - 48), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}{extra}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_tunnel_arch_old()
    gen_haunted_phonebt()
    gen_cursed_vending()
    gen_keepout_tape_b()
    gen_dead_end_sign_r()
    gen_cursed_busstop()
    gen_stone_cairn_jp()
    gen_red_torii_fog()
    gen_spirit_willow()
    gen_fog_wisp_decal()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
