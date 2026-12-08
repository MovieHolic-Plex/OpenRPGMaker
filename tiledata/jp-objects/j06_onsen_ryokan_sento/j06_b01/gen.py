#!/usr/bin/env python3
"""
1-Pass Pixel Art Generator for Japanese Onsen, Ryokan & Sento Objects (J06)
Batch j06_b01: 노천탕(露天風呂)·히노키탕·온천 바위 욕조 10종

Locked strictly to harness/object-gen-v2/palettes/fable-city.json:
  pv = 0, av = 0 (binary alpha 0/255), #000000 = 0px, zero baked-in people.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is forbidden"
    return (r, g, b, 255)


with PALETTE_PATH.open("r", encoding="utf-8") as _f:
    _RAW_RAMPS = json.load(_f)["ramps"]

PAL: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_to_rgba(c) for c in v] for k, v in _RAW_RAMPS.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp
}
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    """Strict palette-locked binary-alpha pixel canvas."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if color[3] == 0:
                self.px[x, y] = TRANSPARENT
            else:
                rgb = (color[0], color[1], color[2])
                assert rgb in ALLOWED_RGB and rgb != (0, 0, 0), f"Illegal RGB {rgb}"
                self.px[x, y] = (rgb[0], rgb[1], rgb[2], 255)

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, color)

    def hline(self, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, color)

    def vline(self, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, color)

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, color: tuple[int, int, int, int]
    ) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, color)

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# Shared 3/4 Rock, Snow, Water, Wood & Steam Craftsmanship Helpers
# ---------------------------------------------------------------------------

def draw_steam_wisp(c: Canvas, bx: int, by: int, height: int = 10, phase: int = 0) -> None:
    """Delicate airy curling pixel-art hot-spring vapor wisp with natural dissipation gaps."""
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    for i in range(height):
        # Leave natural airy dissipation gaps near top & base so steam reads as soft mist
        if i in (height - 2, height // 2):
            continue
        y = by - i
        sway = int(round(math.sin((i + phase) * 0.72) * 1.3))
        x = bx + sway
        if i == 0 or i >= height - 3:
            c.set(x, y, cw[4] if i == 0 else cw[5])
        elif i < height // 2:
            c.set(x, y, wh[5])
            if i == 2:
                c.set(x + 1, y, cw[4])
        else:
            c.set(x, y, wh[6] if i % 2 == 0 else cw[5])


def draw_boulder_34(
    c: Canvas,
    cx: int,
    top_y: int,
    rx: int,
    top_h: int,
    front_h: int,
    ramp_name: str = "ibushi",
    seed: int = 1,
    moss_amt: float = 0.35,
    snow_cap: bool = False,
) -> None:
    """
    Sculpted 3/4 volcanic/river boulder with distinct top plane (top_h px)
    and craggy vertical front face (front_h px) + natural outline & crevices.
    """
    rp = PAL[ramp_name]
    kr = PAL["kuro"]
    ms = PAL["moss"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]

    mid_top_y = top_y + top_h // 2
    bot_y = top_y + top_h + front_h

    # Precompute organic left/right profile per scanline
    spans: dict[int, tuple[int, int]] = {}
    for y in range(top_y, bot_y + 1):
        if y <= top_y + top_h:
            t = (y - mid_top_y) / max(1.0, top_h * 0.58)
            t = max(-0.96, min(0.96, t))
            half_w = int(round(rx * math.sqrt(max(0.12, 1.0 - t * t * 0.72))))
        else:
            ft = (y - (top_y + top_h)) / max(1.0, front_h)
            taper = 1.0 - 0.16 * (ft * ft)
            half_w = int(round(rx * 0.96 * taper))
        jag_l = ((y * 7 + seed * 13) % 3 == 0) and (top_y + 1 < y < bot_y - 1)
        jag_r = ((y * 11 + seed * 17) % 3 == 0) and (top_y + 1 < y < bot_y - 1)
        lx = cx - half_w + (1 if jag_l and half_w > 3 else 0)
        rx_edge = cx + half_w - (1 if jag_r and half_w > 3 else 0)
        spans[y] = (lx, rx_edge)

    for y, (lx, rx_edge) in spans.items():
        for x in range(lx, rx_edge + 1):
            is_border = (
                x == lx
                or x == rx_edge
                or y == top_y
                or y == bot_y
                or (y - 1 in spans and (x < spans[y - 1][0] or x > spans[y - 1][1]))
                or (y + 1 in spans and (x < spans[y + 1][0] or x > spans[y + 1][1]))
            )
            rel_x = (x - cx) / max(1.0, rx)
            hval = ((x * 19 + y * 31 + seed * 43) % 17) / 17.0

            if is_border:
                if y == top_y and rel_x < 0.35:
                    c.set(x, y, cw[3] if snow_cap else rp[2])
                elif y >= bot_y - 1 or x == rx_edge:
                    c.set(x, y, kr[0])
                else:
                    c.set(x, y, kr[1] if ramp_name == "kuro" else rp[1])
                continue

            if y <= top_y + top_h:
                # 3/4 Top surface (lit from top-left)
                if snow_cap:
                    if y >= top_y + top_h - 1:
                        col = cw[3] if rel_x > 0.1 else cw[4]
                    elif rel_x < -0.15 and y <= top_y + top_h - 2:
                        col = wh[6]
                    elif hval < 0.55:
                        col = wh[5]
                    else:
                        col = cw[5]
                else:
                    # Sunlit rock top + moss tufts
                    if moss_amt > 0 and hval < moss_amt and y > top_y + 1:
                        col = ms[4] if rel_x < 0.0 else (ms[3] if hval < moss_amt * 0.6 else ms[2])
                    else:
                        if rel_x < -0.25 and y < top_y + top_h - 1:
                            col = rp[6] if len(rp) > 6 else rp[5]
                        elif rel_x < 0.25:
                            col = rp[5] if hval > 0.3 else rp[4]
                        else:
                            col = rp[4]
                    if y == top_y + top_h:
                        # Crisp 3/4 front ridge highlight/bevel
                        col = rp[5] if rel_x < 0.3 else rp[4]
                c.set(x, y, col)
            else:
                # 3/4 Vertical front cliff face
                dy = y - (top_y + top_h)
                if snow_cap and dy == 1 and ((x + seed) % 4 != 0):
                    # Overhanging snow lip shadow
                    c.set(x, y, cw[2] if rel_x > 0.2 else cw[3])
                    continue
                # Vertical rock crack
                crack_x = cx + ((seed % 3) - 1) * max(1, rx // 3)
                if x == crack_x and 2 <= dy <= front_h - 1:
                    c.set(x, y, kr[1])
                    continue
                if dy == 1:
                    col = rp[2]
                elif dy >= front_h - 1 or rel_x > 0.4:
                    col = rp[1] if ramp_name != "kuro" else kr[1]
                elif rel_x < -0.2:
                    col = rp[3] if hval > 0.25 else rp[2]
                else:
                    col = rp[2] if hval > 0.35 else rp[3]
                if not snow_cap and moss_amt > 0.3 and dy == 2 and hval < 0.22:
                    col = ms[1]
                c.set(x, y, col)


def fill_onsen_water_oval(
    c: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    milky: bool = True,
    warm_tint: bool = False,
) -> None:
    """Draw 3/4 glowing mineral hot-spring water basin with depth gradient & horizontal ripples."""
    tl = PAL["teal"]
    gl = PAL["glass"]
    cw = PAL["coolwhite"]

    x0, x1 = int(cx - rx - 1), int(cx + rx + 1)
    y0, y1 = int(cy - ry - 1), int(cy + ry + 1)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                # Back overhang shadow under northern boulders
                if dy < -0.68:
                    col = tl[1] if not milky else gl[3]
                elif dy < -0.42:
                    col = tl[2] if not milky else tl[3]
                elif d2 > 0.80:
                    # Mineral crust / shallow water halo around rock rim
                    col = tl[4] if milky else gl[5]
                else:
                    wave = math.sin(x * 0.45 + y * 1.1)
                    if milky:
                        if wave > 0.62 and (y % 3 == 0):
                            col = tl[5] if dy < 0.2 else gl[6]
                        elif dy < 0.15:
                            col = tl[3] if wave < 0.1 else tl[4]
                        else:
                            col = gl[5] if wave > 0.0 else tl[4]
                    else:
                        if wave > 0.65 and (y % 3 == 1):
                            col = gl[6]
                        elif warm_tint and wave < -0.3:
                            col = tl[3]
                        else:
                            col = tl[4] if dy > 0.0 else gl[4]
                c.set(x, y, col)

    # Crisp horizontal 3/4 surface shimmer lines
    shimmer_col = cw[5] if milky else gl[6]
    c.hline(int(cx - rx * 0.45), int(cx - rx * 0.12), int(cy - ry * 0.15), shimmer_col)
    c.hline(int(cx + rx * 0.10), int(cx + rx * 0.42), int(cy + ry * 0.22), shimmer_col)
    c.hline(int(cx - rx * 0.22), int(cx + rx * 0.08), int(cy + ry * 0.45), tl[5])


# ---------------------------------------------------------------------------
# 1. jp-j06-rotenburo-rock-lg (64x48, 4x3, Class A)
# ---------------------------------------------------------------------------
def gen_rotenburo_rock_lg() -> None:
    c = Canvas(64, 48)
    kr = PAL["kuro"]
    tl = PAL["teal"]
    gl = PAL["glass"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    fl = PAL["foliage"]
    md = PAL["midori"]
    cr = PAL["cream"]
    wd = PAL["wood"]

    # Ground cast shadow base
    c.ellipse_fill(33, 33, 29, 13, kr[0])
    c.ellipse_fill(32, 31, 29, 13, kr[1])

    # Inner dark wet rock basin cavity before water & rim rocks
    c.ellipse_fill(32, 23, 25, 12, kr[2])
    c.ellipse_fill(32, 25, 24, 10, PAL["ibushi"][2])

    # Back row volcanic mossy boulders (showing 3/4 top + inner wet rock cliff)
    back_boulders = [
        (13, 6, 8, 6, 8, "kuro", 1, 0.45),
        (24, 4, 8, 6, 8, "ibushi", 2, 0.50),
        (36, 4, 9, 6, 8, "stone", 3, 0.40),
        (48, 6, 8, 6, 8, "ibushi", 4, 0.48),
        (55, 11, 7, 5, 8, "kuro", 5, 0.38),
        (8, 12, 6, 5, 8, "ibushi", 6, 0.42),
    ]
    for args in back_boulders:
        draw_boulder_34(c, *args)

    # Glowing milky-turquoise mineral hot-spring water
    fill_onsen_water_oval(c, 32, 26, 22, 9.5, milky=True)

    # Submerged stone step inside right pool edge
    c.rect(44, 24, 50, 27, tl[2])
    c.hline(44, 50, 24, tl[4])
    c.vline(44, 24, 27, tl[1])

    # Pale sulfur/mineral sinter line along northern inner rock waterline
    for x in range(13, 51):
        wy = int(round(26 - 9.2 * math.sqrt(max(0.0, 1.0 - ((x - 32) / 22.0) ** 2))))
        if (x % 3) != 0:
            c.set(x, wy, cw[4] if x % 2 == 0 else tl[5])

    # Mid-side boulders flanking left and right
    side_boulders = [
        (6, 18, 5, 5, 7, "kuro", 7, 0.40),
        (58, 18, 5, 5, 7, "ibushi", 8, 0.40),
        (7, 25, 6, 6, 8, "stone", 9, 0.45),
        (56, 25, 6, 6, 8, "kuro", 10, 0.35),
    ]
    for args in side_boulders:
        draw_boulder_34(c, *args)

    # Bamboo spout (yuguchi) at back-left pouring steaming spring water
    # Wooden cross-peg support
    c.vline(15, 9, 16, wd[2])
    c.vline(16, 10, 16, wd[4])
    # Thick green bamboo pipe angled down-right
    for i in range(11):
        bx = 10 + i
        by = 6 + (i * 5) // 10
        c.set(bx, by - 1, fl[1])
        c.set(bx, by, md[6] if i != 5 else fl[3])
        c.set(bx, by + 1, fl[5] if i != 5 else fl[2])
        c.set(bx, by + 2, fl[3])
        c.set(bx, by + 3, fl[1])
    # Hemp rope tie on bamboo
    c.vline(15, 8, 11, kr[0])
    c.vline(16, 8, 11, kr[1])
    # Diagonal open bamboo cut mouth
    c.set(21, 11, cr[5])
    c.set(21, 12, cr[4])
    c.set(22, 12, cr[5])
    # Gushing white-turquoise stream & splash rings
    for sy in range(12, 22):
        c.set(21, sy, wh[6] if sy % 2 == 0 else gl[6])
        c.set(22, sy, cw[5] if sy % 2 == 1 else wh[6])
    c.hline(19, 24, 21, wh[6])
    c.hline(18, 25, 22, gl[6])
    c.hline(20, 23, 23, tl[5])

    # Front rim Class-A boulders (5-6px top plane + 7-8px vertical rock front wall)
    front_boulders = [
        (12, 31, 7, 5, 8, "ibushi", 11, 0.42),
        (51, 31, 7, 5, 8, "stone", 12, 0.40),
        (23, 33, 8, 6, 7, "kuro", 13, 0.45),
        (41, 33, 8, 6, 7, "ibushi", 14, 0.48),
        (32, 34, 7, 5, 7, "stone", 15, 0.38),
    ]
    for args in front_boulders:
        draw_boulder_34(c, *args)

    # Rising white steam wisps
    draw_steam_wisp(c, 24, 19, height=11, phase=0)
    draw_steam_wisp(c, 35, 23, height=12, phase=2)
    draw_steam_wisp(c, 45, 20, height=10, phase=4)

    c.save("jp-j06-rotenburo-rock-lg")


# ---------------------------------------------------------------------------
# 2. jp-j06-rotenburo-snow (64x48, 4x3, Class A)
# ---------------------------------------------------------------------------
def gen_rotenburo_snow() -> None:
    c = Canvas(64, 48)
    kr = PAL["kuro"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    gl = PAL["glass"]
    tl = PAL["teal"]
    cd = PAL["cedar"]
    bl = PAL["blue"]

    # Winter ground shadow & snow drift base
    c.ellipse_fill(33, 33, 29, 13, kr[0])
    c.ellipse_fill(32, 32, 29, 13, cw[1])

    # Inner dark rock basin
    c.ellipse_fill(32, 23, 25, 11, kr[1])

    # Back boulders crowned with thick crisp white snow pillows
    back_snow_rocks = [
        (12, 6, 8, 6, 8, "kuro", 21, 0.0, True),
        (24, 4, 8, 6, 9, "ibushi", 22, 0.0, True),
        (37, 4, 9, 6, 9, "kuro", 23, 0.0, True),
        (50, 5, 9, 7, 9, "ibushi", 24, 0.0, True),
        (7, 13, 6, 5, 8, "ibushi", 25, 0.0, True),
        (56, 13, 6, 5, 8, "kuro", 26, 0.0, True),
    ]
    for args in back_snow_rocks:
        draw_boulder_34(c, *args)

    # Warm glowing turquoise winter hot-spring water
    fill_onsen_water_oval(c, 32, 26, 22, 9.2, milky=True)

    # Rustic snow-topped cedar hot-water trough cradled cleanly in back-left rocks
    dw = PAL["darkwood"]
    c.rect(11, 10, 21, 15, dw[1])
    c.rect(12, 9, 19, 11, wh[6])   # plump snow pillow on chute back
    c.hline(12, 19, 11, cw[3])     # blue snow lip
    c.rect(12, 12, 20, 14, cd[4])  # wooden spout body
    c.hline(12, 20, 12, cd[5])
    c.set(20, 13, gl[5])           # open water channel tip
    for sy in range(14, 22):
        c.set(19, sy, wh[6] if sy % 2 == 0 else gl[6])
        c.set(20, sy, gl[6] if sy % 2 == 0 else cw[5])
    c.hline(17, 22, 21, wh[6])

    # Side snow-crowned boulders
    side_snow_rocks = [
        (6, 19, 5, 5, 7, "kuro", 27, 0.0, True),
        (58, 19, 5, 5, 7, "ibushi", 28, 0.0, True),
        (7, 26, 6, 5, 8, "ibushi", 29, 0.0, True),
        (56, 26, 6, 5, 8, "kuro", 30, 0.0, True),
    ]
    for args in side_snow_rocks:
        draw_boulder_34(c, *args)

    # Floating hinoki wooden sake tray (ukimi-zake) on the steaming water!
    # Ripple halo around tray
    c.hline(32, 44, 29, gl[6])
    c.hline(33, 43, 22, tl[5])
    # 3/4 Hinoki tray (x: 33..43, y: 23..28)
    c.rect(33, 23, 43, 27, cd[5])
    c.hline(33, 43, 23, cd[6])
    c.hline(33, 43, 27, cd[3])
    c.hline(33, 43, 28, cd[1])
    c.vline(33, 23, 27, cd[6])
    c.vline(43, 23, 27, cd[2])
    # White porcelain tokkuri sake flask (x: 35..38, y: 19..26)
    c.rect(36, 19, 37, 20, wh[6])  # mouth
    c.hline(36, 37, 21, bl[3])     # blue neck band
    c.rect(35, 22, 38, 25, wh[5])  # body
    c.vline(35, 22, 25, wh[6])
    c.vline(38, 23, 25, cw[3])
    c.hline(35, 38, 26, bl[2])     # base ring
    # Two tiny ochoko sake cups (x: 40..41, y: 24..26)
    c.rect(40, 24, 41, 25, wh[6])
    c.hline(40, 41, 26, bl[3])

    # Front rim snow-pillowed boulders (plump 5-6px snow top + dark basalt cliff face)
    front_snow_rocks = [
        (12, 31, 7, 5, 8, "kuro", 31, 0.0, True),
        (51, 31, 7, 5, 8, "ibushi", 32, 0.0, True),
        (23, 33, 8, 5, 7, "ibushi", 33, 0.0, True),
        (41, 33, 8, 5, 7, "kuro", 34, 0.0, True),
        (32, 34, 7, 5, 7, "kuro", 35, 0.0, True),
    ]
    for args in front_snow_rocks:
        draw_boulder_34(c, *args)

    # Subtle winter moss peeks under snow overhang on front rocks
    for mx, my in [(15, 38), (25, 40), (43, 40), (50, 38)]:
        c.set(mx, my, PAL["moss"][2])
        c.set(mx + 1, my, PAL["moss"][3])

    # Tall curling winter steam
    draw_steam_wisp(c, 25, 21, height=13, phase=1)
    draw_steam_wisp(c, 31, 25, height=12, phase=3)
    draw_steam_wisp(c, 46, 21, height=12, phase=5)

    c.save("jp-j06-rotenburo-snow")


# ---------------------------------------------------------------------------
# 3. jp-j06-rotenburo-maple (64x48, 4x3, Class A)
# ---------------------------------------------------------------------------
def draw_maple_leaf(c: Canvas, x: int, y: int, tone: str = "red") -> None:
    """Crisp 3x2 / 3x3 pixel autumn momiji leaf cluster."""
    if tone == "red":
        c1, c2 = PAL["red"][4], PAL["maple"][4]
    elif tone == "orange":
        c1, c2 = PAL["orange"][4], PAL["red"][3]
    else:
        c1, c2 = PAL["yellow"][4], PAL["orange"][3]
    c.set(x, y, c1)
    c.set(x + 1, y, c2)
    c.set(x - 1, y + 1, c2)
    c.set(x, y + 1, c1)


def gen_rotenburo_maple() -> None:
    c = Canvas(64, 48)
    kr = PAL["kuro"]
    st = PAL["stone"]
    fs = PAL["flagstone"]
    ms = PAL["moss"]
    yl = PAL["yellow"]
    og = PAL["orange"]
    tl = PAL["teal"]
    gl = PAL["glass"]
    fl = PAL["foliage"]

    # Ground shadow
    c.ellipse_fill(33, 33, 29, 13, kr[0])
    c.ellipse_fill(32, 32, 29, 13, kr[1])
    c.ellipse_fill(33, 23, 24, 11, st[0])

    # Back Kyoto garden boulders (warm river stone & mossy flagstone)
    back_rocks = [
        (22, 5, 8, 6, 8, "stone", 41, 0.45),
        (34, 4, 9, 6, 8, "flagstone", 42, 0.50),
        (46, 5, 8, 6, 8, "stone", 43, 0.42),
        (55, 11, 7, 5, 8, "flagstone", 44, 0.48),
        (10, 12, 7, 6, 9, "stone", 45, 0.50),
    ]
    for args in back_rocks:
        draw_boulder_34(c, *args)

    # Serene jade-aqua hot spring pool
    fill_onsen_water_oval(c, 33, 26, 21, 9.2, milky=False, warm_tint=True)

    # Warm golden lantern reflection shimmering on left water
    c.hline(16, 20, 23, yl[4])
    c.hline(15, 19, 25, og[4])
    c.hline(17, 20, 27, yl[3])

    # Bamboo trickle spout on back-right rock (x: 47..55)
    for i in range(8):
        bx = 55 - i
        by = 9 + (i // 2)
        c.set(bx, by, fl[5])
        c.set(bx, by + 1, fl[3])
        c.set(bx, by + 2, fl[1])
    for sy in range(13, 22):
        c.set(47, sy, PAL["white"][6] if sy % 2 == 0 else gl[6])
    c.hline(45, 49, 21, gl[6])

    # Mossy Kyoto Yukimi-doro Stone Lantern perched on back-left boulder (x: 5..17, y: 2..22)
    # Top finial (hoju)
    c.rect(10, 2, 12, 3, st[5])
    c.set(11, 1, ms[3])
    # Broad mossy umbrella roof (kasa, 3/4 top + curved eaves)
    c.hline(9, 13, 4, st[6])
    c.hline(7, 15, 5, st[5])
    c.hline(6, 16, 6, ms[3])
    c.hline(5, 17, 7, st[4])
    c.hline(5, 17, 8, st[2])
    c.set(8, 5, ms[4])
    c.set(9, 6, ms[4])
    c.set(14, 6, ms[2])
    # Glowing firebox (hibukuro)
    c.rect(8, 9, 14, 13, st[2])
    c.vline(8, 9, 13, st[4])
    c.vline(14, 9, 13, st[1])
    c.rect(10, 10, 12, 12, yl[4])
    c.set(11, 11, yl[5])
    c.set(9, 11, og[3])
    c.set(13, 11, og[3])
    # Middle platform (chudai) & curved legged pedestal
    c.hline(7, 15, 14, st[5])
    c.hline(7, 15, 15, st[2])
    c.rect(8, 16, 9, 20, st[4])
    c.rect(13, 16, 14, 20, st[3])
    c.vline(8, 16, 20, st[5])
    c.vline(14, 16, 20, st[1])

    # Side boulders
    draw_boulder_34(c, 7, 23, 5, 5, 8, "flagstone", 46, 0.45)
    draw_boulder_34(c, 57, 21, 5, 5, 8, "stone", 47, 0.40)

    # Floating scarlet, vermilion, and golden autumn maple leaves across water!
    water_leaves = [
        (23, 21, "red"),
        (29, 24, "yellow"),
        (36, 20, "orange"),
        (41, 25, "red"),
        (26, 29, "orange"),
        (34, 28, "red"),
        (44, 28, "yellow"),
        (20, 26, "red"),
    ]
    for lx, ly, ltone in water_leaves:
        c.set(lx + 1, ly + 2, tl[5])  # tiny ripple under leaf
        draw_maple_leaf(c, lx, ly, ltone)

    # Front dressed Kyoto ashlar stone & mossy boulders (6px 3/4 top ledge + 7-8px vertical front)
    front_stones = [
        (12, 31, 7, 6, 7, "stone", 48, 0.40),
        (52, 30, 7, 6, 8, "flagstone", 49, 0.45),
        (24, 33, 8, 6, 7, "flagstone", 50, 0.35),
        (40, 33, 8, 6, 7, "stone", 51, 0.42),
        (32, 34, 6, 5, 7, "stone", 52, 0.30),
    ]
    for args in front_stones:
        draw_boulder_34(c, *args)

    # Fallen maple leaves resting on the wet stone rims & lantern roof
    draw_maple_leaf(c, 13, 6, "red")
    draw_maple_leaf(c, 23, 35, "red")
    draw_maple_leaf(c, 42, 35, "yellow")
    draw_maple_leaf(c, 52, 33, "orange")
    draw_maple_leaf(c, 35, 6, "red")

    # Gentle autumn mist/steam wisps
    draw_steam_wisp(c, 28, 21, height=10, phase=0)
    draw_steam_wisp(c, 39, 22, height=11, phase=3)

    c.save("jp-j06-rotenburo-maple")


# ---------------------------------------------------------------------------
# 4. jp-j06-hinoki-bath-lg (64x48, 4x3, Class A)
# ---------------------------------------------------------------------------
def gen_hinoki_bath_lg() -> None:
    c = Canvas(64, 48)
    cd = PAL["cedar"]
    fw = PAL["floorwood"]
    dw = PAL["darkwood"]
    cr = PAL["cream"]
    tl = PAL["teal"]
    gl = PAL["glass"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    kr = PAL["kuro"]
    og = PAL["orange"]
    rd = PAL["red"]

    # Strict Class A Orthographic Rectangular Box: x=4..59 (straight vertical sides!)
    # Bottom-right opaque floor shadow
    c.rect(6, 45, 61, 46, kr[1])
    c.vline(60, 10, 46, kr[1])
    c.vline(61, 11, 45, kr[2])

    # Outer dark outline of hinoki tub (x: 4..59, y: 7..45)
    c.rect(4, 7, 59, 45, dw[1])

    # --- 3/4 Top Rim Frame (Back y: 8..13 [6px], Front y: 28..34 [7px], Sides 6px wide) ---
    # Fill top rim plank wood
    c.rect(5, 8, 58, 34, cd[5])

    # Wood grain texture & plank joints on top rim
    for y in range(8, 35):
        for x in range(5, 59):
            if (x + y * 5) % 11 == 0:
                c.set(x, y, cd[6])
            elif (x * 3 + y * 7) % 17 == 0:
                c.set(x, y, cd[4])
    # Top-back outer bevel highlight
    c.hline(5, 58, 8, cr[4])
    c.hline(5, 58, 10, cd[4])  # double-plank rim seam on back
    c.hline(5, 58, 31, cd[4])  # double-plank rim seam on front
    # Mitered corner joinery lines (45-deg mortise joints at the 4 corners)
    for i in range(6):
        c.set(5 + i, 8 + i, cd[3])
        c.set(58 - i, 8 + i, cd[3])
        c.set(5 + i, 34 - i, cd[3])
        c.set(58 - i, 34 - i, cd[3])
    # Crisp 1px front top-rim edge highlight at y=34
    c.hline(5, 58, 34, cr[5])

    # --- Inner Tub Cavity (x: 11..52, y: 14..27) ---
    # Inner rim outline
    c.hline(10, 53, 13, cd[2])
    c.vline(10, 13, 27, cd[3])
    c.vline(53, 13, 27, cd[2])
    c.hline(10, 53, 27, cd[3])

    # Visible inner northern vertical wet hinoki wall above waterline (y: 14..17, 4px)
    for y in range(14, 18):
        tone = fw[1] if y == 14 else (fw[2] if y == 17 else fw[3])
        c.hline(11, 52, y, tone)
    # Vertical plank seams on inner back wall
    for px in range(17, 52, 7):
        c.vline(px, 14, 17, fw[1])

    # Clear steaming aqua hot-spring water (x: 11..52, y: 18..26)
    for y in range(18, 27):
        for x in range(11, 53):
            # Submerged hinoki bench visible underwater along right side (x: 45..52)
            if x >= 45 and y >= 20:
                col = tl[2] if x == 45 else tl[3]
            elif y == 18:
                col = gl[4]
            elif (x + y * 2) % 9 == 0:
                col = gl[6]
            elif y < 22:
                col = gl[5] if (x // 4) % 2 == 0 else tl[4]
            else:
                col = tl[4] if (x + y) % 5 != 0 else tl[5]
            c.set(x, y, col)

    # Crisp horizontal water highlights
    c.hline(14, 22, 20, cw[5])
    c.hline(16, 26, 24, gl[6])
    c.hline(34, 40, 25, cw[5])

    # --- Wooden Box Water Chute (yuguchi) centered on back rim (x: 26..37, y: 3..19) ---
    c.rect(26, 3, 37, 13, dw[1])
    # 5px 3/4 top cap of box spout (y: 4..8)
    c.rect(27, 4, 36, 8, cd[5])
    c.hline(27, 36, 4, cr[4])
    c.hline(27, 36, 8, cr[5])
    # Inner water channel on top of chute
    c.rect(29, 5, 34, 8, gl[5])
    c.hline(29, 34, 5, cd[2])
    # Front face of box spout overhanging pool (y: 9..13)
    c.rect(27, 9, 36, 12, cd[3])
    # Spout lip opening pouring wide aerated waterfall
    c.rect(29, 9, 34, 19, gl[6])
    for sy in range(9, 20):
        c.set(30, sy, wh[6] if sy % 2 == 0 else cw[5])
        c.set(31, sy, cw[5] if sy % 2 == 0 else wh[6])
        c.set(32, sy, wh[6])
        c.set(33, sy, gl[5] if sy % 2 == 0 else cw[5])
    # Foaming splash bubbles in water below spout
    c.hline(27, 36, 19, wh[6])
    c.hline(26, 37, 20, cw[5])
    c.hline(28, 35, 21, gl[6])

    # --- Floating Hinoki Wood Thermometer (x: 39..45, y: 22..24) ---
    c.rect(39, 22, 45, 24, cd[5])
    c.hline(39, 45, 24, cd[2])
    c.hline(40, 44, 23, wh[6])
    c.set(41, 23, rd[3])
    c.set(42, 23, rd[4])

    # --- Front Vertical Hinoki Tub Exterior Wall (y: 35..44, 10px tall) ---
    # 1px overhanging rim eave shadow at y=35
    c.hline(5, 58, 35, dw[2])
    for y in range(36, 45):
        base_col = cd[4] if y in (36, 37, 40, 41) else fw[4]
        if y == 39 or y == 43:
            base_col = cd[2]  # horizontal plank groove
        elif y == 44:
            base_col = dw[2]  # wet floor base trim
        for x in range(5, 59):
            col = base_col
            if x >= 54 and base_col in (cd[4], fw[4]):
                col = cd[3]  # subtle right-side shading
            elif x <= 9 and base_col == cd[4]:
                col = cd[5]
            c.set(x, y, col)

    # Two traditional copper-riveted hinoki vertical battens / corner straps
    for bx in (8, 55):
        c.vline(bx, 36, 44, cd[3])
        c.vline(bx + 1, 36, 44, dw[2])
        c.set(bx, 37, og[4])
        c.set(bx, 42, og[4])

    # Rising indoor steam wisps
    draw_steam_wisp(c, 18, 17, height=11, phase=1)
    draw_steam_wisp(c, 43, 17, height=11, phase=4)

    c.save("jp-j06-hinoki-bath-lg")


# ---------------------------------------------------------------------------
# 5. jp-j06-hinoki-bath-sm (48x32, 3x2, Class A)
# ---------------------------------------------------------------------------
def gen_hinoki_bath_sm() -> None:
    c = Canvas(48, 32)
    cd = PAL["cedar"]
    fw = PAL["floorwood"]
    dw = PAL["darkwood"]
    cr = PAL["cream"]
    tl = PAL["teal"]
    gl = PAL["glass"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    kr = PAL["kuro"]
    og = PAL["orange"]
    rd = PAL["red"]

    # Ground shadows
    c.rect(4, 30, 46, 31, kr[1])

    # Slatted wooden bath deck (sunoko) on right for the pail (x: 35..46, y: 23..30)
    c.rect(35, 23, 46, 29, dw[2])
    for sy in (24, 26, 28):
        c.hline(36, 45, sy, cd[4])

    # --- Compact Private Hinoki Tub (x: 2..35, y: 4..30) - Strict vertical sides! ---
    c.rect(2, 4, 35, 30, dw[1])

    # 3/4 Top Rim (Back y: 5..9 [5px], Front y: 18..22 [5px], Sides 5px wide)
    c.rect(3, 5, 34, 22, cd[5])
    c.hline(3, 34, 5, cr[4])
    for i in range(4):
        c.set(3 + i, 5 + i, cd[3])
        c.set(34 - i, 5 + i, cd[3])
        c.set(3 + i, 22 - i, cd[3])
        c.set(34 - i, 22 - i, cd[3])
    c.hline(3, 34, 22, cr[5])  # crisp 1px front edge

    # Inner basin (x: 8..29, y: 10..17)
    c.hline(7, 30, 9, cd[2])
    c.vline(7, 9, 17, cd[3])
    c.vline(30, 9, 17, cd[2])
    # Wet inner northern hinoki wall (y: 10..11)
    c.hline(8, 29, 10, fw[1])
    c.hline(8, 29, 11, fw[3])

    # Brimming hot steaming aqua water (x: 8..29, y: 12..17)
    for y in range(12, 18):
        for x in range(8, 30):
            if y == 12:
                col = gl[4]
            elif (x + y * 3) % 7 == 0:
                col = gl[6]
            else:
                col = tl[4] if (x + y) % 2 == 0 else gl[5]
            c.set(x, y, col)
    c.hline(11, 18, 14, cw[5])
    c.hline(19, 25, 16, wh[5])

    # Front vertical hinoki plank wall (y: 23..29, 7px tall)
    c.hline(3, 34, 23, dw[2])  # overhang shadow
    for y in range(24, 30):
        col = cd[2] if y == 26 else (cd[4] if y < 26 else fw[4])
        if y == 29:
            col = dw[2]
        c.hline(3, 34, y, col)
    # Copper corner bands
    c.hline(3, 34, 25, cd[5])
    c.rect(4, 25, 6, 28, cd[3])
    c.rect(31, 25, 33, 28, cd[3])
    c.set(5, 26, og[4])
    c.set(32, 26, og[4])

    # --- Neatly Folded Crisp White Bath Towel on Front-Right Tub Rim (x: 23..33, y: 16..21) ---
    c.rect(23, 16, 33, 21, cw[1])
    c.rect(24, 16, 32, 19, wh[6])  # 3/4 towel top
    c.hline(24, 32, 19, wh[5])
    c.hline(24, 32, 20, cw[4])     # folded towel front layers
    c.hline(24, 32, 21, wh[5])
    # Tiny red onsen mark embroidery on towel
    c.set(28, 17, rd[3])
    c.set(29, 18, rd[4])

    # --- Hinoki Wooden Pail (yuoke) beside Tub (x: 36..45, y: 16..28) ---
    # 3/4 elliptical bucket rim (y: 16..20, 5px tall ellipse!)
    c.rect(37, 16, 44, 20, dw[1])
    c.hline(38, 43, 16, dw[1])
    c.rect(37, 17, 44, 19, cd[6])
    c.rect(38, 17, 43, 19, gl[5])  # hot water inside pail
    c.hline(38, 43, 17, cd[3])     # inner back stave rim
    c.hline(37, 44, 20, cr[5])     # front bucket lip
    # Vertical coopered stave body (y: 21..28) with twin copper hoops
    for y in range(21, 28):
        c.set(36, y, dw[1])
        c.set(45, y, dw[1])
        for x in range(37, 45):
            if y in (22, 26):
                # Gleaming copper hoop
                col = og[5] if x < 40 else (og[4] if x < 43 else og[2])
            else:
                col = cd[5] if x in (38, 39) else (cd[4] if x < 43 else cd[3])
            c.set(x, y, col)
    c.hline(37, 44, 28, dw[1])

    # Rising steam wisps
    draw_steam_wisp(c, 14, 11, height=9, phase=0)
    draw_steam_wisp(c, 23, 11, height=9, phase=3)

    c.save("jp-j06-hinoki-bath-sm")


# ---------------------------------------------------------------------------
# 6. jp-j06-goemon-iron-tub (32x32, 2x2, Class C)
# ---------------------------------------------------------------------------
def gen_goemon_iron_tub() -> None:
    c = Canvas(32, 32)
    kr = PAL["kuro"]
    st = PAL["steel"]
    br = PAL["brick"]
    sn = PAL["stone"]
    cd = PAL["cedar"]
    dw = PAL["darkwood"]
    tl = PAL["teal"]
    gl = PAL["glass"]
    rd = PAL["red"]
    og = PAL["orange"]
    yl = PAL["yellow"]

    # Ground shadow
    c.ellipse_fill(16.5, 25.5, 13.5, 5.5, kr[0])

    # --- Red-Brick Kamado Hearth Base (x: 3..28, y: 11..30) ---
    # 3/4 Top brick collar ring (y: 11..19) + vertical curved brick front wall (y: 19..29)
    for y in range(11, 30):
        if y <= 18:
            dy = (y - 15.0) / 4.8
            hw = int(round(12.8 * math.sqrt(max(0.15, 1.0 - dy * dy * 0.65))))
        else:
            hw = 12 if y < 28 else 11
        lx, rx_e = 16 - hw, 15 + hw
        for x in range(lx, rx_e + 1):
            is_edge = x == lx or x == rx_e or y == 11 or y == 29
            if is_edge:
                c.set(x, y, br[0] if y > 18 else br[1])
                continue
            if y <= 18:
                # 3/4 Brick top collar ledge
                if (x + y) % 5 == 0:
                    col = sn[4]  # mortar
                else:
                    col = br[5] if x < 16 else br[4]
            else:
                # Vertical brick hearth masonry
                row = (y - 19) // 3
                mortar_h = (y - 19) % 3 == 0
                mortar_v = ((x + row * 3) % 6 == 0)
                if mortar_h or mortar_v:
                    col = sn[2] if x > 20 else sn[3]
                else:
                    shade = -1 if x > 21 or y > 26 else (1 if x < 11 else 0)
                    idx = max(2, min(5, 3 + shade + ((x + row) % 2)))
                    col = br[idx]
            c.set(x, y, col)

    # Arched firebox stoke opening at bottom front (x: 11..20, y: 23..29) with glowing embers!
    c.rect(11, 24, 20, 29, kr[0])
    c.hline(12, 19, 23, kr[0])
    c.hline(11, 20, 23, br[1])  # brick arch lintel
    # Soot smudge above firebox
    c.hline(13, 18, 22, kr[2])
    # Charred firewood & glowing orange-yellow embers inside hearth
    c.hline(12, 19, 28, dw[2])
    c.hline(13, 18, 27, rd[3])
    c.hline(14, 17, 26, og[4])
    c.set(15, 26, yl[5])
    c.set(16, 27, yl[4])
    c.set(13, 26, og[3])

    # --- Cast-Iron Cauldron (goemon-gama, elliptical 3/4 rim x: 5..26, y: 6..18) ---
    c.ellipse_fill(15.5, 12.0, 10.5, 6.2, kr[0])
    c.ellipse_fill(15.5, 12.0, 9.6, 5.4, kr[3])
    # Specular metallic iron highlight along top-left & front rim flange
    for x in range(8, 23):
        c.set(x, 7 if 11 <= x <= 20 else 8, st[3] if x < 17 else kr[4])
        if 9 <= x <= 22:
            c.set(x, 17 if 11 <= x <= 20 else 16, st[4] if x < 16 else kr[3])

    # Inner dark cast-iron cauldron wall & steaming hot water (x: 7..24, y: 8..16)
    c.ellipse_fill(15.5, 12.0, 8.2, 4.3, kr[1])
    c.ellipse_fill(15.5, 12.6, 7.8, 3.7, tl[3])
    c.ellipse_fill(15.5, 12.8, 7.0, 3.2, gl[5])

    # --- Floating Slatted Cedar Footboard (gesuita, x: 10..21, y: 10..15) ---
    for y in range(10, 16):
        hw = 5 if 11 <= y <= 14 else 4
        for x in range(16 - hw, 15 + hw + 1):
            if y == 12:
                # Water slot gap between wooden slats
                c.set(x, y, tl[3] if x not in (13, 18) else cd[3])
            elif y == 15:
                c.set(x, y, cd[2])  # wet edge thickness
            else:
                c.set(x, y, cd[5] if (x + y) % 3 != 0 else cd[6])
    # Cross battens on floating cedar lid
    c.vline(13, 10, 14, cd[4])
    c.vline(18, 10, 14, cd[4])
    # Water shimmer highlights around footboard
    c.set(9, 12, gl[6])
    c.set(22, 13, gl[6])

    # Curling white steam wisps above cauldron
    draw_steam_wisp(c, 12, 8, height=7, phase=0)
    draw_steam_wisp(c, 19, 8, height=7, phase=3)

    c.save("jp-j06-goemon-iron-tub")


# ---------------------------------------------------------------------------
# 7. jp-j06-yuzu-bath-winter (48x32, 3x2, Class A)
# ---------------------------------------------------------------------------
def draw_yuzu_fruit(c: Canvas, x: int, y: int, in_water: bool = True) -> None:
    """Bright golden-yellow 3x3 winter-solstice yuzu citrus."""
    yl = PAL["yellow"]
    og = PAL["orange"]
    fl = PAL["foliage"]
    gl = PAL["glass"]
    if in_water:
        c.hline(x - 1, x + 3, y + 2, gl[6])
    # Plump golden fruit body
    c.rect(x, y, x + 2, y + 2, yl[4])
    c.set(x, y, yl[5])          # bright top-left highlight
    c.set(x + 2, y + 1, yl[3])
    c.hline(x, x + 2, y + 2, og[3])
    c.set(x + 1, y - 1, fl[5])  # tiny green citrus leaf/calyx


def gen_yuzu_bath_winter() -> None:
    c = Canvas(48, 32)
    wd = PAL["wood"]
    fw = PAL["floorwood"]
    cd = PAL["cedar"]
    dw = PAL["darkwood"]
    cr = PAL["cream"]
    tl = PAL["teal"]
    gl = PAL["glass"]
    cw = PAL["coolwhite"]
    kr = PAL["kuro"]
    og = PAL["orange"]

    # Ground cast shadow
    c.rect(4, 30, 46, 31, kr[1])
    c.vline(46, 8, 30, kr[1])

    # --- Cozy Winter-Solstice Wooden Soaking Bath (x: 2..45, y: 5..30, Strict Class A) ---
    c.rect(2, 5, 45, 30, dw[1])

    # 3/4 Top Wooden Rim (Back y: 6..10 [5px], Front y: 20..24 [5px], Sides 5px wide)
    c.rect(3, 6, 44, 24, cd[4])
    for y in range(6, 25):
        for x in range(3, 45):
            if (x + y * 3) % 7 == 0:
                c.set(x, y, cd[5])
            elif (x * 5 + y) % 13 == 0:
                c.set(x, y, fw[4])
    c.hline(3, 44, 6, cd[6])
    for i in range(4):
        c.set(3 + i, 6 + i, wd[3])
        c.set(44 - i, 6 + i, wd[3])
        c.set(3 + i, 24 - i, wd[3])
        c.set(44 - i, 24 - i, wd[3])
    # Crisp 1px front rim edge
    c.hline(3, 44, 24, cr[4])

    # Inner bath cavity (x: 8..39, y: 11..19)
    c.hline(7, 40, 10, wd[2])
    c.vline(7, 10, 19, wd[3])
    c.vline(40, 10, 19, wd[2])
    # Wet inner northern wood wall (y: 11..12)
    c.hline(8, 39, 11, dw[3])
    c.hline(8, 39, 12, wd[3])

    # Warm misty jade-aqua hot-spring water (x: 8..39, y: 13..19)
    for y in range(13, 20):
        for x in range(8, 40):
            if y == 13:
                col = tl[3]
            elif (x + y * 2) % 8 == 0:
                col = gl[6]
            else:
                col = tl[4] if (x + y) % 3 != 0 else gl[5]
            c.set(x, y, col)
    c.hline(16, 22, 15, cw[5])
    c.hline(25, 31, 18, cw[5])

    # 7 Bright Golden-Yellow Floating Yuzu Citrus Fruits in the water + 2 on rim!
    yuzu_coords = [
        (10, 14),
        (16, 17),
        (22, 13),
        (28, 16),
        (34, 14),
        (20, 17),
        (35, 17),
    ]
    for yx, yy in yuzu_coords:
        draw_yuzu_fruit(c, yx, yy)

    # Extra pair of whole golden yuzu fruits resting in a small wooden tray on back-right rim!
    c.rect(36, 6, 43, 9, wd[2])
    c.rect(37, 7, 42, 8, wd[3])
    draw_yuzu_fruit(c, 37, 6, in_water=False)
    draw_yuzu_fruit(c, 40, 6, in_water=False)

    # Front vertical coopered/stave wooden bath facade (y: 25..29, 5px + shadow)
    c.hline(3, 44, 25, dw[1])  # rim overhang shadow
    for y in range(26, 30):
        for x in range(3, 45):
            if y == 27:
                # Gleaming copper horizontal strap across front
                col = og[4] if x < 36 else og[3]
            elif x % 4 == 0:
                col = wd[2]  # vertical stave groove
            else:
                col = fw[3] if x < 36 else wd[3]
            c.set(x, y, col)

    # Winter steam wisps
    draw_steam_wisp(c, 14, 12, height=10, phase=1)
    draw_steam_wisp(c, 26, 12, height=10, phase=3)
    draw_steam_wisp(c, 33, 12, height=9, phase=5)

    c.save("jp-j06-yuzu-bath-winter")


# ---------------------------------------------------------------------------
# 8. jp-j06-onsen-bamboo-spout (32x32, 2x2, Class C)
# ---------------------------------------------------------------------------
def gen_onsen_bamboo_spout() -> None:
    c = Canvas(32, 32)
    kr = PAL["kuro"]
    fl = PAL["foliage"]
    md = PAL["midori"]
    cr = PAL["cream"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    tl = PAL["teal"]
    gl = PAL["glass"]
    wd = PAL["wood"]

    # Ground shadow
    c.ellipse_fill(16.5, 25.5, 13, 5.5, kr[0])

    # Back & side mossy volcanic mineral rocks forming the yuguchi mound
    draw_boulder_34(c, 14, 5, 9, 6, 9, "kuro", 61, 0.55)
    draw_boulder_34(c, 8, 12, 6, 5, 8, "ibushi", 62, 0.50)
    draw_boulder_34(c, 22, 11, 6, 5, 8, "stone", 63, 0.48)

    # Lower splash basin rim rocks + mineral sinter crust
    c.ellipse_fill(18, 25, 10, 4.5, kr[1])
    c.ellipse_fill(18, 25, 8.5, 3.5, tl[3])
    c.ellipse_fill(18, 25, 7.0, 2.6, gl[5])
    draw_boulder_34(c, 8, 21, 5, 4, 5, "kuro", 64, 0.45)
    draw_boulder_34(c, 26, 21, 4, 4, 5, "ibushi", 65, 0.40)

    # Pale yellow-cream sulfur/mineral deposit around rock water base
    for sx, sy in [(11, 22), (12, 22), (22, 22), (23, 23), (13, 27), (22, 27)]:
        c.set(sx, sy, cr[4])

    # Crossed rustic wooden bipod support under front of bamboo pipe
    for i in range(8):
        c.set(14 + i // 2, 16 + i, wd[3])
        c.set(20 - i // 2, 16 + i, wd[4])

    # Thick green bamboo pipe protruding forward-right in 3/4 view (x: 7..21, y: 9..17)
    for i in range(14):
        bx = 7 + i
        by = 9 + (i * 5) // 13
        is_node = i in (4, 9)
        c.set(bx, by - 1, fl[0])
        c.set(bx, by, md[6] if not is_node else fl[3])      # top highlight
        c.set(bx, by + 1, fl[5] if not is_node else fl[4])  # upper mid
        c.set(bx, by + 2, fl[4] if not is_node else fl[2])  # lower mid
        c.set(bx, by + 3, fl[2])                            # cylinder shadow
        c.set(bx, by + 4, fl[0])

    # Dark hemp twine lashing around bamboo & bipod (x: 16..17)
    c.vline(16, 12, 17, kr[0])
    c.vline(17, 12, 17, kr[1])

    # Hollow diagonally sliced bamboo mouth (x: 20..22, y: 14..17)
    c.rect(20, 14, 22, 17, fl[1])
    c.set(20, 14, cr[5])
    c.set(21, 14, cr[5])
    c.set(22, 15, cr[4])
    c.set(21, 15, gl[5])

    # Vigorous gushing hot-spring water stream & foaming splash pool
    for sy in range(16, 26):
        wx = 21 if sy < 19 else 20
        c.set(wx - 1, sy, gl[6] if sy % 2 == 0 else cw[5])
        c.set(wx, sy, wh[6])
        c.set(wx + 1, sy, cw[5] if sy % 2 == 0 else wh[6])
    # Churning white foam & turquoise ripples in catch pool
    c.hline(16, 23, 25, wh[6])
    c.hline(14, 24, 26, cw[5])
    c.hline(15, 22, 24, gl[6])
    c.hline(16, 21, 27, tl[5])

    # Rising hot mineral steam wisps
    draw_steam_wisp(c, 19, 13, height=10, phase=1)
    draw_steam_wisp(c, 25, 19, height=9, phase=4)

    c.save("jp-j06-onsen-bamboo-spout")


# ---------------------------------------------------------------------------
# 9. jp-j06-onsen-lion-spout (32x32, 2x2, Class C)
# ---------------------------------------------------------------------------
def gen_onsen_lion_spout() -> None:
    c = Canvas(32, 32)
    kr = PAL["kuro"]
    ib = PAL["ibushi"]
    st = PAL["stone"]
    ti = PAL["tile"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    tl = PAL["teal"]
    gl = PAL["glass"]

    # Ground shadow
    c.rect(5, 29, 28, 30, kr[0])
    c.vline(28, 6, 29, kr[1])

    # --- Retro Bathhouse Tiled Wall Pier with 5px 3/4 Granite Coping Cap ---
    c.rect(4, 3, 27, 29, ib[0])

    # 5px 3/4 Top Granite Coping Slab (y: 4..8)
    c.rect(5, 4, 26, 7, ib[6])
    c.hline(5, 26, 4, ib[7])
    c.hline(5, 26, 8, st[6])  # crisp front edge lip
    c.hline(5, 26, 9, ti[1])  # under-coping shadow

    # Retro Blue-White Ceramic Mosaic Tiled Wall (x: 5..26, y: 10..24)
    for y in range(10, 25):
        for x in range(5, 27):
            if x in (5, 26):
                col = ib[4] if x == 5 else ib[3]  # stone side trim
            elif (x - 6) % 4 == 0 or (y - 10) % 4 == 0:
                col = cw[3]  # clean tile grout lines
            else:
                checker = (((x - 6) // 4) + ((y - 10) // 4)) % 2
                col = ti[5] if checker == 0 else ti[6]
                if y >= 21:
                    col = ti[4]  # wet lower tiles
            c.set(x, y, col)

    # Lower Protruding Granite Splash Basin (x: 5..26, y: 23..29)
    c.rect(5, 23, 26, 28, ib[2])
    c.rect(6, 24, 25, 27, tl[3])
    c.hline(6, 25, 27, ib[5])  # front granite basin rim
    c.hline(6, 25, 28, ib[3])

    # --- Sculpted Stone Shishi Lion-Head Relief (x: 7..24, y: 7..21) ---
    # Drop shadow of lion relief on tiled wall
    c.ellipse_fill(16.5, 15.2, 8.0, 6.5, ti[1])
    # Sculpted curly stone mane & ears silhouette
    c.ellipse_fill(15.5, 14.0, 7.6, 6.2, ib[1])
    c.ellipse_fill(15.5, 14.0, 6.7, 5.3, st[4])

    # Distinct sculpted stone lion ears poking out top-left & top-right
    c.rect(9, 8, 11, 10, ib[1])
    c.rect(9, 9, 10, 10, st[5])
    c.set(10, 9, st[6])
    c.rect(20, 8, 22, 10, ib[1])
    c.rect(21, 9, 22, 10, st[4])
    c.set(21, 9, st[5])

    # Curly shishi mane bosses around crown and sides
    for mx, my, mc in [
        (12, 8, st[6]), (15, 8, st[6]), (18, 8, st[5]),
        (9, 12, st[5]), (9, 15, st[5]), (22, 12, st[3]), (22, 15, st[3]),
        (13, 9, ib[2]), (17, 9, ib[2]), (10, 14, ib[2]), (21, 14, ib[2]),
    ]:
        c.set(mx, my, mc)

    # Bold 3/4 lion forehead & furrowed V-shaped fierce shishi eyebrows
    c.hline(11, 20, 10, st[6])
    c.hline(11, 13, 11, st[6])
    c.hline(18, 20, 11, st[5])
    c.set(14, 11, ib[3])  # brow furrow
    c.set(17, 11, ib[3])
    # Fierce deeply set stone lion eyes with bright golden-white pupils
    c.rect(11, 12, 13, 13, kr[0])
    c.set(12, 12, PAL["yellow"][4])
    c.rect(18, 12, 20, 13, kr[0])
    c.set(19, 12, PAL["yellow"][4])

    # Broad bulbous sculpted stone lion nose (x: 14..17, y: 12..14)
    c.rect(14, 12, 17, 14, st[5])
    c.hline(14, 17, 12, st[6])
    c.set(14, 14, kr[1])  # left flared nostril
    c.set(17, 14, kr[1])  # right flared nostril

    # Prominent curling stone shishi upper-lip / whisker muzzle pads (x: 10..21, y: 15..16)
    c.rect(10, 15, 21, 16, st[5])
    c.hline(11, 14, 15, st[6])
    c.hline(17, 20, 15, st[5])
    c.set(15, 15, st[3])  # philtrum cleft
    c.set(16, 15, st[3])
    c.set(9, 16, st[5])   # left whisker curl
    c.set(22, 16, st[4])  # right whisker curl

    # Wide roaring mouth cavity & sharp stone canine fangs (x: 12..19, y: 17..20)
    c.rect(11, 17, 20, 20, ib[1])
    c.rect(12, 17, 19, 19, kr[0])
    c.set(12, 17, wh[5])  # left stone fang
    c.set(13, 17, st[6])
    c.set(18, 17, st[6])
    c.set(19, 17, wh[5])  # right stone fang
    c.hline(12, 19, 20, st[3])  # sculpted lower jaw chin

    # --- Foaming Turquoise Hot-Spring Water Gushing Down from Mouth (y: 18..26) ---
    for sy in range(18, 27):
        c.set(14, sy, gl[6] if sy % 2 == 0 else tl[5])
        c.set(15, sy, wh[6] if sy % 2 == 0 else cw[5])
        c.set(16, sy, cw[5] if sy % 2 == 1 else wh[6])
        c.set(17, sy, tl[4] if sy % 2 == 0 else gl[5])

    # Bubbling turquoise & white foam in the tiled basin
    c.hline(11, 20, 25, wh[6])
    c.hline(9, 22, 26, cw[5])
    c.set(8, 25, gl[6])
    c.set(23, 25, tl[5])

    # Rising bathhouse steam wisps flanking the lion
    draw_steam_wisp(c, 8, 22, height=9, phase=0)
    draw_steam_wisp(c, 23, 22, height=9, phase=3)

    c.save("jp-j06-onsen-lion-spout")


# ---------------------------------------------------------------------------
# 10. jp-j06-onsen-bamboo-screen (64x32, 4x2, Class A)
# ---------------------------------------------------------------------------
def gen_onsen_bamboo_screen() -> None:
    c = Canvas(64, 32)
    cd = PAL["cedar"]
    dw = PAL["darkwood"]
    sw = PAL["straw"]
    md = PAL["midori"]
    ms = PAL["moss"]
    cr = PAL["cream"]
    ib = PAL["ibushi"]
    kr = PAL["kuro"]

    # Ground cast shadow (bottom-right)
    c.rect(4, 29, 62, 30, kr[1])
    c.hline(5, 61, 31, kr[0])

    # --- Class A 3/4 Top Weathered Cedar Cap Rail (kasagi, x: 2..61, y: 4..9) ---
    # Strict vertical left & right edges, 5px deep horizontal top plane + 1px front bevel!
    c.rect(2, 4, 61, 9, dw[0])
    for y in range(5, 9):
        for x in range(3, 61):
            if y == 5:
                col = cd[6] if (x % 9) != 0 else cr[4]
            elif y in (6, 7):
                col = cd[5] if (x + y * 3) % 7 != 0 else cd[4]
            else:
                col = cd[4]
            # Subtle mossy patina flecks on top of outdoor cedar rail
            if y in (6, 7) and (x * 13 + y * 7) % 29 == 0:
                col = ms[3]
            c.set(x, y, col)

    # End & center post cap joinery accents on the top rail
    for px in (3, 30, 57):
        c.rect(px, 5, px + 3, 8, cd[3])
        c.hline(px, px + 3, 5, cd[5])

    # Crisp 1px front edge highlight of cap rail (y=9) + 1px eave shadow (y=10)
    c.hline(3, 60, 9, cr[4])
    c.hline(3, 60, 10, dw[0])

    # --- Main Fence Body: 3 Charred-Cedar Posts + Split Weathered Bamboo Slats (y: 11..28) ---
    c.rect(3, 11, 60, 28, dw[1])

    # Split weathered bamboo vertical culms (3px per slat) across left & right bays
    bays = [(7, 29), (34, 56)]
    for bx0, bx1 in bays:
        slat_idx = 0
        for sx in range(bx0, bx1 + 1, 3):
            # Alternate warm weathered straw bamboo, sage-green bamboo, and sun-bleached bamboo
            kind = (slat_idx * 3 + (0 if bx0 == 7 else 1)) % 4
            if kind in (0, 2):
                hi, mid, sh = sw[5], sw[4], sw[2]
            elif kind == 1:
                hi, mid, sh = md[6], md[5], md[3]
            else:
                hi, mid, sh = cr[5], sw[4], sw[3]

            node_y1 = 13 + (slat_idx * 5) % 4
            node_y2 = 20 + (slat_idx * 3) % 5

            for y in range(11, 29):
                if y == 11:
                    # Deep eave shadow under top cedar rail
                    c.set(sx, y, sw[1] if kind != 1 else md[2])
                    if sx + 1 <= bx1:
                        c.set(sx + 1, y, sw[1] if kind != 1 else md[2])
                    if sx + 2 <= bx1:
                        c.set(sx + 2, y, dw[0])
                    continue

                is_node = y in (node_y1, node_y2)
                c.set(sx, y, mid if is_node else hi)
                if sx + 1 <= bx1:
                    c.set(sx + 1, y, sh if is_node else mid)
                if sx + 2 <= bx1:
                    c.set(sx + 2, y, sw[0] if kind != 1 else md[1])  # crisp vertical split seam
            slat_idx += 1

    # Three sturdy dark cedar structural posts (left x:3..6, center x:30..33, right x:57..60)
    for px in (3, 30, 57):
        for y in range(11, 27):
            c.set(px, y, dw[1])
            c.set(px + 1, y, dw[4] if y > 11 else dw[2])
            c.set(px + 2, y, dw[3] if y > 11 else dw[1])
            c.set(px + 3, y, dw[1])
        # Stone plinth foot block (tsukaishi) under each post so timber stays above wet ground
        c.rect(px, 27, px + 3, 29, ib[2])
        c.hline(px, px + 3, 27, ib[5])
        c.set(px + 1, 28, ib[4])

    # Two horizontal split-bamboo cross-rails (y: 14..15 and y: 23..24) bound with dark hemp twine knots!
    for ry in (14, 23):
        for bx0, bx1 in bays:
            c.hline(bx0, bx1, ry, sw[5])
            c.hline(bx0, bx1, ry + 1, sw[3])
            c.hline(bx0, bx1, ry + 2, dw[1])  # subtle shadow under horizontal batten
            # Authentic dark shuro-nawa (black palm/hemp twine) cross-knots every 6px
            for kx in range(bx0 + 2, bx1 - 1, 6):
                c.set(kx, ry, kr[0])
                c.set(kx + 1, ry, kr[1])
                c.set(kx, ry + 1, kr[1])
                c.set(kx + 1, ry + 1, kr[0])
                c.set(kx, ry - 1, kr[1])
        # Hemp twine wrap around the 3 cedar posts
        for px in (3, 30, 57):
            c.hline(px + 1, px + 2, ry, kr[0])
            c.hline(px + 1, px + 2, ry + 1, kr[1])

    # Moss tufts along bottom stone plinths
    for mx in (7, 8, 28, 34, 35, 55):
        c.set(mx, 28, ms[2])
        c.set(mx, 29, ms[1])

    c.save("jp-j06-onsen-bamboo-screen")


# ---------------------------------------------------------------------------
# 4x Nearest-Neighbor QA Contact Sheet with 1x Thumbnails & Labels
# ---------------------------------------------------------------------------
ITEMS = [
    ("jp-j06-rotenburo-rock-lg", 4, 3, "A"),
    ("jp-j06-rotenburo-snow", 4, 3, "A"),
    ("jp-j06-rotenburo-maple", 4, 3, "A"),
    ("jp-j06-hinoki-bath-lg", 4, 3, "A"),
    ("jp-j06-hinoki-bath-sm", 3, 2, "A"),
    ("jp-j06-goemon-iron-tub", 2, 2, "C"),
    ("jp-j06-yuzu-bath-winter", 3, 2, "A"),
    ("jp-j06-onsen-bamboo-spout", 2, 2, "C"),
    ("jp-j06-onsen-lion-spout", 2, 2, "C"),
    ("jp-j06-onsen-bamboo-screen", 4, 2, "A"),
]


def build_preview_4x() -> None:
    cols, rows = 5, 2
    cell_w, cell_h = 300, 272
    header_h = 44
    scale = 4

    sheet = Image.new("RGBA", (cols * cell_w, header_h + rows * cell_h), (28, 32, 40, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (16, 14),
        "J06 Onsen, Ryokan & Sento - Batch j06_b01 (4x Nearest-Neighbor QA + 1x Thumbnails | fable-city.json)",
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
        sy = y0 + 10 + (200 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (64, 86, 62, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (56, 76, 55, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(88, 114, 82, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(88, 114, 82, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 150, 140, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 116, 110, 255))

        short_label = name.replace("jp-j06-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 26),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_rotenburo_rock_lg()
    gen_rotenburo_snow()
    gen_rotenburo_maple()
    gen_hinoki_bath_lg()
    gen_hinoki_bath_sm()
    gen_goemon_iron_tub()
    gen_yuzu_bath_winter()
    gen_onsen_bamboo_spout()
    gen_onsen_lion_spout()
    gen_onsen_bamboo_screen()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
