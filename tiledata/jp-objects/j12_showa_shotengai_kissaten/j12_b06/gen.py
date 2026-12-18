#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J12 Japanese Showa Shotengai, Dagashiya, Kissaten & Nostalgic Neighborhood — Batch j12_b06
(쇼와 전파상·자전거포·철물점·약국·담배가게 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in living people (strictly unmanned bicycle workstand, cobbler bench, tobacco kiosk, etc.)
  - Authentic 3/4 top-down orthographic RPG perspective (top surface + front face + contact shadow, strict vertical sides)
"""

from __future__ import annotations

import json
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
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden!"
    return (r, g, b, 255)


def load_palette() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    pal: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        pal[name] = [hex_to_rgba(h) for h in hex_list]
    return pal


P = load_palette()
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class Canvas:
    """Integer-coordinate binary-alpha pixel canvas strictly locked to palette RGBA tuples."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self._px = self.img.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert c[3] in (0, 255), f"Non-binary alpha {c}"
            if c[3] == 255:
                assert c[:3] != (0, 0, 0), "Pure black #000000 forbidden"
                assert c[:3] in ALLOWED_RGB, f"Color {c} outside fable-city.json"
            self._px[x, y] = c

    def set_if_empty(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self._px[x, y][3] == 0:
            self.set(x, y, c)

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._px[x, y]
        return TRANSPARENT

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, c)

    def fill_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, c)

    def stroke_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x_min = int(cx - rx - 1)
        x_max = int(cx + rx + 1)
        y_min = int(cy - ry - 1)
        y_max = int(cy + ry + 1)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def shadow_rect(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        inner_col: RGBA,
        outer_col: RGBA | None = None,
    ) -> None:
        """Opaque rounded rectangular contact shadow on empty pixels."""
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                is_corner = (x in (x1, x2)) and (y in (y1, y2))
                if is_corner:
                    continue
                is_rim = x in (x1, x2) or y in (y1, y2)
                if is_rim and outer_col is not None:
                    self.set_if_empty(x, y, outer_col)
                else:
                    self.set_if_empty(x, y, inner_col)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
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

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)


def _draw_top_plane(
    c: Canvas,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    out: RGBA,
    dk: RGBA,
    md: RGBA,
    lt: RGBA,
    hi: RGBA,
    eave: RGBA,
    grain: bool = False,
) -> None:
    """
    Draws an orthographic 3/4 rectangular top plane (y1..y2-2),
    1px front bevel highlight at y2-1, and 1px overhang shadow at y2.
    Strict vertical left/right edges (no trapezoid, no isometric side face).
    """
    ty2 = y2 - 2
    for y in range(y1, ty2 + 1):
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == y1:
                c.set(x, y, out)
            else:
                col = lt if (x + (y - y1) * 3 < x1 + (x2 - x1) * 0.68) else md
                if grain and (y - y1) % 2 == 1 and ((x + y * 5) % 7 in (0, 1)):
                    col = dk if col == md else md
                c.set(x, y, col)
    if x2 - x1 >= 6 and ty2 - y1 >= 3:
        c.hline(x1 + 1, x2 - 2, y1 + 1, hi)
        c.vline(x1 + 1, y1 + 1, ty2, hi)
    c.set(x1, y2 - 1, out)
    c.set(x2, y2 - 1, out)
    c.hline(x1 + 1, x2 - 1, y2 - 1, hi)
    c.set(x2 - 1, y2 - 1, lt)
    c.set(x1, y2, out)
    c.set(x2, y2, out)
    c.hline(x1 + 1, x2 - 1, y2, eave)


# ==============================================================================
# 1. jp-j12-appliance-tv-wall (64x48, 4x3, Class A) — 쇼와 전파상 브라운관 TV 진열벽
# ==============================================================================
def gen_appliance_tv_wall() -> None:
    """
    Nostalgic neighborhood electronics shop display wall stacked with glowing
    boxy CRT televisions, retro electric fans, boomboxes and colorful manufacturer banners.
    """
    c = Canvas(64, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    sl = P["steel"]
    kr = P["kuro"]
    bl = P["blue"]
    nv = P["navy"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    gn = P["green"]
    tl = P["teal"]
    gl = P["glass"]
    wh = P["white"]
    cr = P["cream"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(2, 41, 61, 46, pv[0], pv[1])

    # --- 1. Main Heavy Steel-and-Wood Display Rack Body (x=3..60, y=2..44) ---
    # 7px-deep 3/4 cabinet top canopy (x=3..60, y=2..8)
    _draw_top_plane(c, 3, 2, 60, 8, kr[0], sl[2], sl[3], sl[4], sl[5], kr[1], grain=False)
    # Subtle wood/steel ribs across top deck
    for rx in (17, 31, 45):
        c.vline(rx, 3, 6, sl[2])
        c.vline(rx + 1, 3, 6, sl[4])

    # Outer cabinet frame & dark interior backing (x=3..60, y=9..44)
    c.fill_rect(3, 9, 60, 44, kr[0])
    c.fill_rect(4, 9, 59, 43, kr[1])
    # Side steel pillars
    c.fill_rect(4, 9, 5, 42, sl[2])
    c.vline(4, 9, 42, sl[4])
    c.fill_rect(58, 9, 59, 42, sl[2])
    c.vline(58, 9, 42, sl[3])

    # --- 2. Colorful Showa Manufacturer Signboard Fascia Strip (x=6..57, y=9..13) ---
    # Left Blue Brand Banner ("NATIONAL"-vibe blue & white)
    c.fill_rect(6, 9, 23, 12, bl[3])
    c.hline(6, 23, 9, bl[4])
    c.hline(8, 19, 10, wh[6])
    c.hline(8, 16, 11, wh[5])
    c.fill_rect(20, 10, 22, 11, rd[3])
    # Center Yellow Bargain Electronics Banner
    c.fill_rect(24, 9, 39, 12, yl[4])
    c.hline(24, 39, 9, yl[5])
    for tx in (26, 29, 32, 35, 37):
        c.vline(tx, 10, 11, rd[2])
    # Right Crimson Brand Banner ("TOSHIBA/SONY"-vibe red & white)
    c.fill_rect(40, 9, 57, 12, rd[2])
    c.hline(40, 57, 9, rd[3])
    c.hline(42, 54, 10, wh[6])
    c.hline(44, 52, 11, yl[4])
    c.hline(6, 57, 13, kr[0])

    # --- 3. Upper Shelf Bay (y=14..26): 3 Glowing Boxy Showa CRT TVs ---
    def draw_crt_tv(
        tx1: int,
        ty1: int,
        tw: int,
        th: int,
        case_dk: RGBA,
        case_md: RGBA,
        case_hi: RGBA,
        scr_mode: str,
    ) -> None:
        tx2 = tx1 + tw - 1
        ty2 = ty1 + th - 1
        # Boxy 3/4 top rim of TV (2px top bevel inside shelf)
        c.fill_rect(tx1, ty1, tx2, ty2, kr[0])
        c.hline(tx1 + 1, tx2 - 1, ty1 + 1, case_hi)
        c.fill_rect(tx1 + 1, ty1 + 2, tx2 - 1, ty2 - 1, case_md)
        c.vline(tx2 - 1, ty1 + 2, ty2 - 1, case_dk)
        # Control panel strip on right side (rotary channel dials & speaker grille)
        px = tx2 - 3
        c.fill_rect(px, ty1 + 2, tx2 - 1, ty2 - 1, kr[2])
        c.set(px + 1, ty1 + 3, sl[5])  # UHF dial
        c.set(px + 1, ty1 + 5, sl[4])  # VHF dial
        for sy in range(ty1 + 7, ty2 - 1):
            c.hline(px, px + 1, sy, kr[1] if sy % 2 == 0 else sl[2])
        # Glowing curved CRT glass screen (tx1+2 .. px-2, ty1+3 .. ty2-2)
        sx1, sx2 = tx1 + 2, px - 2
        sy1, sy2 = ty1 + 3, ty2 - 2
        c.stroke_rect(sx1 - 1, sy1 - 1, sx2 + 1, sy2 + 1, kr[0])
        if scr_mode == "fuji":
            # Cyan sky + white snow-capped Mt. Fuji broadcast!
            c.fill_rect(sx1, sy1, sx2, sy2, gl[4])
            c.hline(sx1, sx2, sy1, gl[5])
            mid = (sx1 + sx2) // 2
            c.hline(mid - 1, mid + 1, sy1 + 2, wh[6])
            c.hline(mid - 2, mid + 2, sy1 + 3, bl[3])
            c.hline(sx1, sx2, sy2, gn[3])
        elif scr_mode == "bars":
            # Classic Showa SMPTE/NTSC glowing color test bars!
            cols = [wh[5], yl[4], gl[5], gn[4], rd[3], bl[4]]
            for bx in range(sx1, sx2 + 1):
                c.vline(bx, sy1, sy2, cols[(bx - sx1) % len(cols)])
        elif scr_mode == "sunset":
            # Warm anime/drama sunset glow
            c.fill_rect(sx1, sy1, sx2, sy2, or_[3])
            c.hline(sx1, sx2, sy1, yl[4])
            c.hline(sx1, sx2, sy1 + 1, or_[4])
            c.fill_rect(sx1 + 2, sy1 + 2, sx1 + 3, sy1 + 3, yl[5])
            c.hline(sx1, sx2, sy2, rd[2])
        else:
            # Baseball green field broadcast
            c.fill_rect(sx1, sy1, sx2, sy2, gn[3])
            c.hline(sx1, sx2, sy1, gl[5])
            c.hline(sx1 + 1, sx2 - 1, sy2 - 1, cd[5])
        # Specular CRT glass dot top-left
        c.set(sx1, sy1, wh[6])

    # TV 1 (Left, Walnut wood cabinet, Mt. Fuji screen): x=7..21, y=15..25
    draw_crt_tv(7, 15, 15, 11, dw[2], wd[3], cd[4], "fuji")
    # Rabbit-ears V-antenna atop TV 1
    c.line(13, 14, 11, 13, sl[5])
    c.line(15, 14, 17, 13, sl[5])

    # TV 2 (Center, Iconic Showa Red Plastic Cabinet, Color Bars): x=24..39, y=14..25
    draw_crt_tv(24, 14, 16, 12, rd[1], rd[3], rd[4], "bars")
    # Small yellow "NEW!" price star tag on top-left corner of TV 2
    c.fill_rect(24, 14, 26, 15, yl[4])

    # TV 3 (Right, Retro Cream/Ivory Cabinet, Baseball broadcast): x=42..55, y=15..25
    draw_crt_tv(42, 15, 14, 11, cr[2], cr[4], wh[6], "baseball")

    # Middle Steel Shelf Plank (x=5..58, y=26..28) with dangling yellow/red price tags!
    c.hline(5, 58, 26, sl[5])
    c.hline(5, 58, 27, sl[3])
    c.hline(5, 58, 28, kr[0])
    for tag_x in (12, 30, 47):
        c.fill_rect(tag_x, 27, tag_x + 3, 29, yl[4])
        c.hline(tag_x, tag_x + 3, 27, rd[3])

    # --- 4. Lower Shelf Bay (y=29..41): Retro Electric Fans, Boomboxes & Console TV ---
    # (A) Pair of Showa Pastel-Blue & Mint-Green Electric Desk Fans (x=7..22, y=30..41)
    for fx, fan_col, blade_col in ((10, gl[4], bl[3]), (18, tl[4], gn[3])):
        # Fan wire cage circle (r=3.5 at cy=33)
        c.fill_ellipse(fx, 33, 3.3, 3.3, sl[5])
        c.fill_ellipse(fx, 33, 2.3, 2.3, kr[1])
        # 3 pastel fan blades + center chrome cap
        c.set(fx - 1, 32, blade_col)
        c.set(fx + 1, 32, blade_col)
        c.set(fx, 34, blade_col)
        c.set(fx - 2, 33, sl[4])
        c.set(fx + 2, 33, sl[4])
        c.set(fx, 33, fan_col)
        # Neck & trapezoidal push-button base (y=37..41)
        c.vline(fx, 37, 38, fan_col)
        c.fill_rect(fx - 2, 39, fx + 2, 41, fan_col)
        c.hline(fx - 2, fx + 2, 39, wh[5])
        c.set(fx - 1, 40, rd[3])
        c.set(fx + 1, 40, bl[4])

    # (B) Center Large Wood-Grain Console CRT TV (x=24..38, y=30..41)
    draw_crt_tv(24, 30, 15, 12, dw[1], wd[4], cd[5], "sunset")

    # (C) Right Stacked Silver & Red Double-Cassette Boomboxes ("Radikase", x=40..54, y=30..41)
    # Bottom silver stereo boombox (x=40..53, y=35..41)
    c.fill_rect(40, 35, 53, 41, kr[0])
    c.fill_rect(41, 36, 52, 40, sl[4])
    c.hline(41, 52, 36, sl[6])
    # Twin round dark speaker woofers
    c.fill_rect(42, 37, 44, 39, kr[1])
    c.set(43, 38, sl[3])
    c.fill_rect(49, 37, 51, 39, kr[1])
    c.set(50, 38, sl[3])
    # Center cassette deck window
    c.fill_rect(46, 37, 47, 39, gl[2])
    c.hline(45, 48, 36, rd[3])
    # Upper compact red boombox resting on top (x=42..51, y=30..34)
    c.hline(43, 50, 30, sl[5])  # chrome carry handle
    c.fill_rect(42, 31, 51, 34, rd[3])
    c.hline(42, 51, 31, rd[4])
    c.fill_rect(43, 32, 44, 33, kr[1])
    c.fill_rect(49, 32, 50, 33, kr[1])
    c.fill_rect(46, 32, 47, 33, wh[5])

    # --- 5. Vertical Promotional Sale Banner on Right Frame Post (x=55..60, y=14..39) ---
    c.fill_rect(55, 14, 59, 38, rd[3])
    c.stroke_rect(55, 14, 59, 38, yl[4])
    for by in (17, 21, 25, 29, 33):
        c.fill_rect(56, by, 58, by + 2, wh[6] if by % 2 == 1 else yl[5])

    # Protruding 3/4 Base Plinth Ledge (x=3..60, y=42..44)
    c.hline(4, 59, 42, sl[4])
    c.hline(4, 59, 43, sl[2])
    c.hline(3, 60, 44, kr[0])

    c.save("jp-j12-appliance-tv-wall")


# ==============================================================================
# 2. jp-j12-bike-shop-repair (64x32, 4x2, Class B) — 동네 자전거포 정비대와 타이어 벽
# ==============================================================================
def gen_bike_shop_repair() -> None:
    """
    Cozy Japanese Shotengai bicycle repair shop workstand holding a mint mamachari
    bicycle, hanging rubber tires, red floor air pump and tool pegboard. NO people!
    """
    c = Canvas(64, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    sl = P["steel"]
    kr = P["kuro"]
    as_ = P["asphalt"]
    bl = P["blue"]
    rd = P["red"]
    yl = P["yellow"]
    gn = P["green"]
    tl = P["teal"]
    md = P["midori"]
    wh = P["white"]
    cr = P["cream"]
    pv = P["pavement"]

    # Ground contact shadows under tool chest, bike repair platform, and floor pump
    c.shadow_rect(2, 24, 13, 30, pv[0], pv[1])
    c.shadow_rect(14, 24, 49, 30, pv[0], pv[1])
    c.shadow_rect(50, 24, 61, 30, pv[0], pv[1])

    # --- 1. Rear Shop Tire & Tool Pegboard Wall Rack (x=4..47, y=2..21) ---
    # 5px-deep 3/4 wooden/steel header cap (x=4..47, y=2..6)
    _draw_top_plane(c, 4, 2, 47, 6, dw[0], wd[2], wd[3], wd[4], cd[4], dw[1], grain=True)
    c.fill_rect(4, 7, 47, 21, dw[0])
    # Left wall bay: weathered cream/wood tire hanging board (x=5..23, y=7..20)
    c.fill_rect(5, 7, 23, 20, cd[2])
    for wy in range(9, 20, 3):
        c.hline(5, 23, wy, wd[3])
    # Two overlapping hanging black rubber bicycle tires on wall hooks (cx=10, cy=13 & cx=18, cy=13)
    for tcx, rim_col in ((10, as_[2]), (18, sl[4])):
        # Hook at top
        c.vline(tcx, 7, 8, sl[5])
        # Tire ring (outer radius ~4.5, hollow center)
        for ty in range(8, 19):
            for tx in range(tcx - 5, tcx + 6):
                d2 = (tx - tcx) ** 2 + (ty - 13) ** 2
                if 8 <= d2 <= 21:
                    c.set(tx, ty, kr[0] if d2 >= 16 else as_[1])
                elif 5 <= d2 < 8:
                    c.set(tx, ty, rim_col)
        c.set(tcx - 2, 10, as_[3])  # rubber highlight

    # Right wall bay: Blue mechanic tool pegboard (x=25..46, y=7..20)
    c.fill_rect(25, 7, 46, 20, bl[1])
    c.stroke_rect(25, 7, 46, 20, sl[2])
    # Pegboard dot texture + neatly hung silver wrenches, spanners, pliers & yellow parts bin
    for py in range(9, 19, 2):
        for px in range(27, 45, 3):
            c.set(px, py, bl[0])
    # Hanging silver combination wrenches (x=27, 30, 33)
    for wx, wh_len in ((27, 7), (30, 6), (33, 5)):
        c.vline(wx, 9, 9 + wh_len, sl[5])
        c.set(wx - 1, 9, sl[4])
        c.set(wx + 1, 9, sl[4])
    # Orange-handle screwdriver & red pliers (x=36, 39)
    c.vline(36, 9, 11, rd[3])
    c.vline(36, 12, 15, sl[5])
    c.vline(39, 9, 11, yl[4])
    c.vline(39, 12, 14, sl[4])
    # Mini yellow parts trays mounted at right (x=41..45, y=9..15)
    c.fill_rect(41, 9, 45, 11, yl[4])
    c.fill_rect(41, 13, 45, 15, rd[3])

    # --- 2. Left Foreground Red Mechanic Tool Chest (x=2..12, y=15..28) ---
    # 6px-deep 3/4 top surface (x=2..12, y=15..20)
    _draw_top_plane(c, 2, 15, 12, 20, kr[0], rd[2], rd[3], rd[4], wh[5], rd[1])
    # Small yellow oil squirt can sitting on chest top
    c.fill_rect(5, 14, 7, 17, yl[4])
    c.set(6, 13, sl[5])
    # 3 red drawer fronts with silver bar handles (y=21..28)
    c.fill_rect(2, 21, 12, 28, kr[0])
    c.fill_rect(3, 21, 11, 27, rd[2])
    for dy in (22, 24, 26):
        c.hline(4, 10, dy, sl[5])

    # --- 3. Steel Floor Repair Workstand Platform & Mint Mamachari Bicycle (x=14..48, y=10..29) ---
    # 3/4 Heavy dark-steel repair stand base platform on floor (x=16..46, y=24..29)
    _draw_top_plane(c, 16, 24, 46, 28, kr[0], sl[1], sl[2], sl[3], sl[4], kr[1])
    c.hline(16, 46, 29, kr[0])
    # Twin vertical repair clamp arms rising from stand to hold rear axle & bottom bracket
    c.vline(30, 19, 25, sl[3])
    c.vline(31, 19, 25, kr[0])
    c.vline(41, 20, 25, sl[3])

    # Classic Showa Mint-Green Mamachari Bicycle elevated on stand!
    # Rear & Front spoked wheels (front cx=20, cy=21; rear cx=41, cy=21, radius=5)
    for wcx in (20, 41):
        for wy in range(15, 28):
            for wx in range(wcx - 6, wcx + 7):
                d2 = (wx - wcx) ** 2 + (wy - 21) ** 2
                if 19 <= d2 <= 30:
                    c.set(wx, wy, kr[0] if wy > 21 else as_[1])
                elif 13 <= d2 < 19:
                    c.set(wx, wy, sl[5])
        # Spokes & hub
        c.hline(wcx - 3, wcx + 3, 21, sl[4])
        c.vline(wcx, 18, 24, sl[4])
        c.set(wcx, 21, sl[6])
    # Mint-green rear fender & front fender (arch over top of wheels)
    for fx_off in range(-4, 5):
        fy_off = -5 if abs(fx_off) <= 2 else -4
        c.set(20 + fx_off, 21 + fy_off, tl[4])
        c.set(41 + fx_off, 21 + fy_off, tl[4])

    # Step-through mint-green mamachari tubular frame
    # Front fork & head tube (x=20..23, y=13..21)
    c.line(20, 21, 23, 14, tl[4])
    c.line(21, 21, 23, 15, tl[3])
    # Curved step-through down tube to bottom bracket (x=23,y=16 -> x=31,y=22)
    c.line(23, 16, 28, 21, tl[4])
    c.line(28, 21, 31, 22, tl[4])
    # Seat tube (x=31,y=22 -> x=33,y=15) & rear stays to rear hub (x=41,y=21)
    c.line(31, 22, 33, 15, tl[4])
    c.line(33, 16, 41, 21, tl[4])
    # Cream/mint full chain-case cover (iconic mamachari chain guard x=30..41, y=20..22)
    c.fill_rect(30, 20, 40, 22, cr[4])
    c.hline(30, 40, 20, wh[5])
    c.hline(30, 40, 22, tl[2])

    # Chrome handlebars (x=22..25, y=10..13) + brown rubber grips
    c.vline(23, 11, 14, sl[5])
    c.hline(21, 25, 11, sl[6])
    c.set(25, 11, wd[3])
    c.set(21, 10, wd[3])
    # Wire front shopping basket (x=15..20, y=12..16)
    c.stroke_rect(15, 12, 20, 16, sl[4])
    c.hline(15, 20, 12, sl[6])
    c.vline(17, 13, 15, sl[3])
    c.vline(19, 13, 15, sl[3])
    # Brown leather spring saddle (x=31..35, y=13..14) + rear silver luggage rack (x=36..45, y=15..16)
    c.fill_rect(31, 13, 35, 14, wd[3])
    c.hline(32, 34, 13, cd[4])
    c.hline(36, 45, 15, sl[5])
    c.hline(37, 44, 16, sl[3])

    # --- 4. Right Foreground: Bright Red Floor Air Pump & Green Toolbox (x=49..61, y=11..29) ---
    # Black rubber air hose snaking from pump base to rear tire valve
    c.line(55, 27, 50, 28, kr[1])
    c.line(50, 28, 45, 24, kr[1])
    # Red vertical floor pump (x=54..60, y=11..28)
    # Wooden T-handle at top (x=54..60, y=11..12)
    c.hline(54, 60, 11, cd[4])
    c.hline(54, 60, 12, wd[2])
    # Chrome piston rod + red pump barrel cylinder (x=56..58, y=13..26)
    c.vline(57, 13, 15, sl[5])
    c.fill_rect(56, 16, 58, 26, rd[2])
    c.vline(56, 16, 26, rd[4])
    c.vline(58, 16, 26, kr[0])
    # Cast-iron foot stirrups at base (x=54..60, y=27..28)
    c.hline(54, 60, 27, sl[3])
    c.hline(54, 60, 28, kr[0])

    # Small green metal mechanic toolbox beside stand (x=47..53, y=22..28, 4px 3/4 lid)
    _draw_top_plane(c, 47, 22, 53, 25, md[0], gn[2], gn[3], gn[4], gn[5], md[1])
    c.fill_rect(47, 26, 53, 28, md[0])
    c.hline(48, 52, 26, gn[2])
    c.set(50, 26, yl[4])  # brass latch

    c.save("jp-j12-bike-shop-repair")


# ==============================================================================
# 3. jp-j12-hardware-tool-wl (64x48, 4x3, Class A) — 동네 철물점 빗자루·양동이 진열대
# ==============================================================================
def gen_hardware_tool_wl() -> None:
    """
    Cluttered old Japanese neighborhood hardware store (kanamonoya) rack packed with
    straw brooms, blue plastic buckets, aluminum kettles, hammers and rope coils.
    """
    c = Canvas(64, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    st = P["straw"]
    sl = P["steel"]
    kr = P["kuro"]
    bl = P["blue"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    gn = P["green"]
    md = P["midori"]
    wh = P["white"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(2, 41, 61, 46, pv[0], pv[1])

    # --- 1. Main Hardware Store Wooden & Painted-Green Angle-Iron Rack (x=3..60, y=2..44) ---
    # 7px-deep 3/4 weathered cedar top canopy shelf (x=4..59, y=2..8)
    _draw_top_plane(c, 4, 2, 59, 8, dw[0], wd[3], cd[3], cd[4], cd[5], dw[1], grain=True)

    # Rack body backing (x=4..59, y=9..35)
    c.fill_rect(4, 9, 59, 35, dw[0])
    c.fill_rect(5, 9, 16, 35, dw[1])   # Left tall broom bay interior
    c.fill_rect(18, 9, 58, 35, dw[2])  # Right 2-tier shelving interior
    # Green painted angle-iron vertical posts (x=4, 17, 59)
    for px in (4, 17, 59):
        c.vline(px, 9, 35, md[2])
    c.vline(5, 9, 35, md[4])
    c.vline(18, 9, 35, md[4])

    # --- 2. Left Tall Corral Bay: Straw Brooms (ほうき) & Deck Brush (x=3..17, y=9..44) ---
    # Broom handles & flared golden straw heads standing upright (y=10..33)
    # Broom 1 (x=6..9): red-bound bamboo pole + wide woven straw head
    c.vline(7, 10, 21, st[4])
    c.set(7, 11, rd[3])
    c.set(7, 18, rd[3])
    c.fill_rect(5, 22, 9, 32, st[3])
    c.vline(5, 23, 32, st[4])
    c.vline(7, 23, 32, st[2])
    c.vline(9, 23, 32, st[1])
    c.hline(5, 9, 22, rd[3])  # red stitching band on straw broom

    # Broom 2 (x=10..13): taller straw zashiki-bouki
    c.vline(11, 9, 19, cd[5])
    c.set(11, 10, gn[3])
    c.fill_rect(10, 20, 14, 32, st[4])
    c.vline(12, 21, 32, st[2])
    c.vline(14, 21, 32, st[1])
    c.hline(10, 13, 20, gn[3])

    # Deck scrub brush handle on right of corral (x=15)
    c.vline(15, 11, 32, bl[4])
    c.hline(14, 16, 11, wh[5])

    # 3/4 Wooden Broom Corral Box at Bottom Left (x=3..17, y=32..44)
    _draw_top_plane(c, 3, 32, 17, 35, dw[0], wd[2], wd[3], cd[3], cd[4], dw[1])
    c.fill_rect(3, 36, 17, 44, dw[0])
    c.fill_rect(4, 36, 16, 43, wd[3])
    c.hline(4, 16, 39, dw[1])  # crate slat seam
    # Handwritten white/red "ほうき" price card nailed to corral front
    c.fill_rect(7, 37, 13, 41, wh[5])
    c.hline(7, 13, 37, rd[3])
    c.set(9, 39, kr[1])
    c.set(11, 39, rd[2])

    # --- 3. Upper Shelf (x=19..58, y=10..20): Anodized Gold Alumite & Silver Kettles ---
    # Classic Showa golden alumite kettles (アルマイトやかん) & silver aluminum pots!
    def draw_kettle(kx: int, ky: int, body_dk: RGBA, body_md: RGBA, body_hi: RGBA) -> None:
        # Arch handle above lid
        c.hline(kx + 1, kx + 4, ky, kr[1])
        c.vline(kx + 1, ky + 1, ky + 2, body_md)
        c.vline(kx + 4, ky + 1, ky + 2, body_md)
        # Kettle lid knob & rounded pot belly (6px wide x 5px tall)
        c.set(kx + 2, ky + 2, body_hi)
        c.fill_rect(kx, ky + 3, kx + 5, ky + 7, body_md)
        c.hline(kx + 1, kx + 4, ky + 3, body_hi)
        c.vline(kx + 1, ky + 4, ky + 6, body_hi)
        c.vline(kx + 5, ky + 4, ky + 7, body_dk)
        c.hline(kx, kx + 5, ky + 7, body_dk)
        # Spout on left
        c.set(kx - 1, ky + 4, body_hi)
        c.set(kx - 1, ky + 5, body_md)

    # Two golden Showa alumite kettles + one gleaming silver kettle + stacked aluminum pots
    draw_kettle(21, 12, yl[2], yl[4], yl[5])
    draw_kettle(30, 12, yl[2], or_[4], yl[5])
    draw_kettle(39, 12, sl[2], sl[4], sl[6])
    # Stacked silver ryou-te-nabe cooking pots with yellow handles (x=47..56, y=11..19)
    for py_top, hi_c in ((11, sl[6]), (15, sl[5])):
        c.fill_rect(48, py_top, 55, py_top + 3, sl[4])
        c.hline(48, 55, py_top, hi_c)
        c.vline(55, py_top, py_top + 3, sl[2])
        c.set(47, py_top + 1, yl[4])
        c.set(56, py_top + 1, yl[4])

    # Shelf 1 wooden plank (x=18..58, y=20..21)
    c.hline(18, 58, 20, cd[4])
    c.hline(18, 58, 21, dw[0])

    # --- 4. Middle Shelf (x=19..58, y=22..32): Hammers, Saws, Toolboxes & Hemp Rope Coils ---
    # Hanging claw hammers & handsaw (x=20..32, y=22..31)
    for hx in (21, 25, 29):
        c.hline(hx - 1, hx + 1, 23, sl[5])  # steel hammer head
        c.vline(hx, 24, 30, cd[4])          # wooden handle
    # Handsaw blade (x=33..35, y=23..30)
    c.fill_rect(33, 23, 34, 28, sl[5])
    c.fill_rect(33, 29, 35, 30, rd[3])

    # Coiled tan hemp rope spools (x=38..48, y=23..31)
    for rcx in (40, 46):
        c.fill_ellipse(rcx, 27, 2.8, 3.5, st[3])
        c.fill_ellipse(rcx, 27, 2.0, 2.6, st[4])
        c.fill_rect(rcx, 26, rcx, 28, dw[1])  # hollow center of coil
        c.hline(rcx - 2, rcx + 2, 26, st[2])
        c.hline(rcx - 2, rcx + 2, 28, st[2])

    # Bright red steel cantilever toolbox on right (x=50..57, y=25..31)
    c.hline(52, 55, 24, sl[4])
    c.fill_rect(50, 25, 57, 31, rd[3])
    c.hline(50, 57, 25, rd[4])
    c.hline(50, 57, 28, kr[1])
    c.set(53, 28, yl[4])

    # --- 5. Protruding Lower 3/4 Step Platform: Blue Plastic Buckets & Tin Tubs (x=17..60, y=32..44) ---
    # 4px-deep 3/4 lower display deck protruding forward (x=17..60, y=32..35)
    _draw_top_plane(c, 17, 32, 60, 35, dw[0], wd[2], wd[3], cd[3], cd[4], dw[1])
    c.fill_rect(17, 36, 60, 44, dw[0])
    c.fill_rect(18, 36, 59, 43, wd[2])

    # Nested Bright Blue Plastic Buckets (파란 플라스틱 양동이, x=20..38, y=31..43)
    for bx in (20, 30):
        # Nested bucket rims (3/4 elliptical blue mouths!)
        c.fill_rect(bx + 1, 34, bx + 7, 42, bl[3])
        c.vline(bx + 1, 34, 42, bl[4])
        c.vline(bx + 7, 34, 42, bl[1])
        c.hline(bx + 2, bx + 6, 43, bl[1])
        # Stacked second bucket rim peeking at top (y=31..34)
        c.hline(bx, bx + 8, 32, bl[5])
        c.hline(bx + 1, bx + 7, 31, bl[4])
        c.hline(bx + 2, bx + 6, 32, bl[1])  # dark inside opening of top bucket!
        c.hline(bx, bx + 8, 34, bl[5])      # rim of lower nested bucket
        # White wire bail handle resting across front
        c.line(bx, 34, bx + 3, 37, wh[5])
        c.line(bx + 8, 34, bx + 5, 37, wh[5])

    # Galvanized Silver Metal Washbasin Tubs (타라이, x=40..50, y=34..42)
    c.fill_ellipse(45, 36, 4.8, 2.2, sl[5])
    c.fill_ellipse(45, 36, 3.5, 1.3, sl[2])
    c.fill_rect(41, 37, 49, 41, sl[4])
    c.vline(41, 37, 41, sl[5])
    c.vline(49, 37, 41, sl[2])
    c.hline(42, 48, 42, sl[2])

    # Green Plastic Dustpans & Red Scoop on far right (x=52..58, y=33..42)
    c.vline(55, 31, 35, gn[4])
    c.fill_rect(52, 35, 58, 41, gn[3])
    c.hline(52, 58, 35, gn[4])
    c.fill_rect(53, 37, 57, 40, gn[1])
    c.fill_rect(54, 39, 57, 42, rd[3])

    c.save("jp-j12-hardware-tool-wl")


# ==============================================================================
# 4. jp-j12-pawnshop-window (48x48, 3x3, Class A) — 쇼와 전당포(시치야) 철창 진열창
# ==============================================================================
def gen_pawnshop_window() -> None:
    """
    Retro Japanese pawnshop storefront barred display window showing vintage
    cameras, guitars, luxury watches and bold traditional '質' crest plaque.
    """
    c = Canvas(48, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    fw = P["floorwood"]
    kw = P["kawara"]
    sl = P["steel"]
    kr = P["kuro"]
    mp = P["maple"]
    rd = P["red"]
    yl = P["yellow"]
    gl = P["glass"]
    wh = P["white"]
    cr = P["cream"]
    br = P["brick"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(2, 41, 45, 46, pv[0], pv[1])

    # --- 1. Traditional Dark Kawara/Copper-Trimmed 8px-Deep 3/4 Storefront Roof Box (x=2..45, y=2..9) ---
    _draw_top_plane(c, 2, 2, 45, 9, kw[0], kw[2], kw[3], kw[4], kw[5], kw[1])
    # Traditional vertical tile seam ribs on 3/4 roof plane
    for rx in range(6, 43, 5):
        c.vline(rx, 3, 7, kw[2])
        c.vline(rx + 1, 3, 7, kw[4])

    # Storefront dark-cedar outer pillar frame (x=3..44, y=10..44)
    c.fill_rect(3, 10, 44, 44, dw[0])
    c.fill_rect(4, 10, 43, 36, dw[2])

    # --- 2. Upper Fascia & Bold Traditional '質' (Shichi) Crest Plaque (y=10..16) ---
    # Deep indigo/navy noren-style transom trim flanking central plaque
    c.fill_rect(5, 10, 16, 15, P["navy"][1])
    c.hline(5, 16, 14, wh[4])
    c.fill_rect(31, 10, 42, 15, P["navy"][1])
    c.hline(31, 42, 14, wh[4])
    # Warm glowing brass coach lanterns on left & right pillars (x=7, x=40)
    for lx in (7, 40):
        c.fill_rect(lx - 1, 11, lx + 1, 13, yl[5])
        c.set(lx, 10, yl[3])
        c.set(lx, 14, yl[3])

    # Central Gold-Rimmed Traditional '質' Plaque (x=17..30, y=9..16)
    c.fill_rect(17, 9, 30, 16, dw[0])
    c.stroke_rect(18, 9, 29, 16, yl[4])
    c.fill_rect(19, 10, 28, 15, cr[5])
    # Crisp pixel '質' kanji silhouette (upper twin '斤斤' ticks at y=10..11 + lower '貝' box y=12..14 & legs y=15)
    c.hline(20, 22, 10, dw[0])
    c.set(20, 11, dw[0])
    c.set(22, 11, dw[0])
    c.hline(25, 27, 10, dw[0])
    c.set(25, 11, dw[0])
    c.set(27, 11, dw[0])
    c.stroke_rect(22, 12, 25, 14, dw[0])
    c.set(21, 15, dw[0])
    c.set(26, 15, dw[0])

    # --- 3. Illuminated Velvet Display Window Behind Security Bars (x=5..42, y=17..35) ---
    c.stroke_rect(5, 17, 42, 35, dw[0])
    # Warm burgundy-and-cream lit display interior
    c.fill_rect(6, 18, 41, 30, cr[3])
    c.fill_rect(6, 31, 41, 34, mp[2])  # plush burgundy velvet floor deck
    c.hline(6, 41, 31, rd[3])
    # Subtle glass sheen in upper background
    c.line(8, 19, 13, 24, cr[5])
    c.line(9, 19, 14, 24, cr[4])

    # (A) Left Pane Treasure (x=7..16): Vintage Acoustic Guitar on Stand!
    # Guitar neck & headstock (x=11..12, y=19..24)
    c.fill_rect(11, 19, 12, 20, dw[2])
    c.set(10, 19, yl[4])
    c.set(13, 19, yl[4])
    c.vline(11, 21, 24, dw[1])
    c.vline(12, 21, 24, cd[3])
    # Honey-amber figure-8 acoustic guitar body (x=8..15, y=24..33)
    c.fill_rect(9, 24, 14, 27, fw[4])
    c.fill_rect(8, 28, 15, 32, fw[4])
    c.hline(9, 14, 33, fw[2])
    c.vline(9, 25, 27, fw[5])
    c.vline(8, 28, 31, fw[5])
    c.vline(15, 28, 32, fw[2])
    # Dark soundhole & bridge
    c.fill_rect(11, 27, 12, 28, dw[0])
    c.hline(10, 13, 31, dw[1])

    # (B) Center Pane Treasures (x=19..28): Luxury Gold & Silver Watches + Pearl Necklace!
    # Burgundy velvet T-bust necklace stand (x=21..26, y=19..25)
    c.fill_rect(21, 20, 26, 25, mp[1])
    c.hline(22, 25, 19, mp[2])
    # Gleaming white pearl necklace draped around bust
    c.set(22, 20, wh[6])
    c.set(25, 20, wh[6])
    c.set(22, 22, wh[6])
    c.set(25, 22, wh[6])
    c.hline(23, 24, 23, wh[6])
    # Two luxury wristwatches on velvet watch pillows (x=19..23 & x=25..28, y=27..33)
    for wx, band_c, dial_c in ((20, yl[4], wh[6]), (26, sl[5], gl[5])):
        c.fill_rect(wx - 1, 28, wx + 2, 32, mp[3])  # cushion
        c.vline(wx, 27, 33, band_c)
        c.vline(wx + 1, 27, 33, band_c)
        c.fill_rect(wx, 29, wx + 1, 30, dial_c)     # watch face
    # Tiny white pawnshop price tag
    c.fill_rect(23, 32, 24, 33, yl[5])

    # (C) Right Pane Treasures (x=31..40): Vintage Rangefinder & Twin-Lens Cameras!
    # Wooden display riser block (x=31..40, y=29..33)
    c.fill_rect(31, 29, 40, 33, wd[2])
    c.hline(31, 40, 29, cd[4])
    # Upper vintage silver/black 35mm SLR camera on riser (x=32..39, y=23..28)
    c.fill_rect(34, 23, 37, 24, sl[5])  # pentaprism hump
    c.fill_rect(32, 25, 39, 28, kr[1])  # black leatherette body
    c.hline(32, 39, 25, sl[5])          # chrome top plate
    c.fill_rect(34, 26, 37, 28, sl[3])  # camera lens barrel
    c.fill_rect(35, 26, 36, 27, gl[2])  # glass lens reflection
    c.set(35, 26, gl[6])
    # Lower compact rangefinder camera in front (x=32..37, y=30..33)
    c.fill_rect(32, 30, 37, 33, kr[2])
    c.hline(32, 37, 30, yl[4])          # brass top plate Leica-style
    c.fill_rect(34, 31, 35, 32, gl[4])
    c.fill_rect(38, 31, 39, 33, wh[5])  # price card

    # (D) Iconic Pawnshop Vertical Iron Security Bars (철창 — gunmetal bars with collar rings!)
    # Horizontal top & bottom iron rails at y=19 and y=33
    c.hline(6, 41, 19, kr[2])
    c.hline(6, 41, 33, kr[2])
    for bx in (7, 16, 23, 30, 40):
        c.vline(bx, 18, 34, kr[1])
        c.set(bx, 19, sl[4])  # iron rail collar highlight top
        c.set(bx, 26, sl[3])  # mid bar sheen
        c.set(bx, 33, sl[4])  # iron rail collar highlight bottom

    # --- 4. Protruding 3/4 Stone Window Sill & Retro Brick-Tile Base Wall (x=3..44, y=36..44) ---
    _draw_top_plane(c, 3, 36, 44, 38, dw[0], sl[2], sl[3], sl[4], sl[5], kr[1])
    # Glazed brown Showa tile lower wall (x=4..43, y=39..43)
    c.fill_rect(4, 39, 43, 43, br[1])
    for ty in (39, 41, 43):
        offset = 0 if ty != 41 else 3
        for tx in range(4 + offset, 43, 6):
            c.fill_rect(tx, ty, min(tx + 4, 42), min(ty + 1, 43), br[2])
            c.set(tx, ty, br[3])
    c.hline(3, 44, 44, dw[0])

    c.save("jp-j12-pawnshop-window")


# ==============================================================================
# 5. jp-j12-shoe-repair-bench (48x32, 3x2, Class B) — 구두·우산 수선방 작업대
# ==============================================================================
def gen_shoe_repair_bench() -> None:
    """
    Compact Shotengai cobbler workbench cluttered with iron shoe anvil,
    leather sole strips, polish tins and repaired umbrellas in a bucket. NO people!
    """
    c = Canvas(48, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    ch = P["cha"]
    sl = P["steel"]
    kr = P["kuro"]
    bl = P["blue"]
    nv = P["navy"]
    rd = P["red"]
    yl = P["yellow"]
    gn = P["green"]
    wh = P["white"]
    pv = P["pavement"]

    # Ground contact shadows under workbench & umbrella bucket
    c.shadow_rect(2, 24, 35, 30, pv[0], pv[1])
    c.shadow_rect(35, 24, 46, 30, pv[0], pv[1])

    # --- 1. Raised Wooden Back Cubby Rack on Left-Rear of Bench (x=4..25, y=3..10) ---
    # 4px-deep 3/4 top ledge of back tool cubby (x=4..25, y=3..6)
    _draw_top_plane(c, 4, 3, 25, 6, dw[0], wd[2], wd[3], cd[3], cd[4], dw[1], grain=True)
    c.fill_rect(4, 7, 25, 10, dw[0])
    c.fill_rect(5, 7, 24, 9, dw[2])
    # Colorful round Kiwi-style shoe polish tins & glue jars inside cubby (y=7..9)
    c.fill_rect(6, 7, 8, 9, rd[3])   # red polish tin
    c.hline(6, 8, 7, rd[4])
    c.fill_rect(10, 7, 12, 9, yl[4]) # yellow wax tin
    c.fill_rect(14, 7, 16, 9, kr[2]) # black polish tin
    c.hline(14, 16, 7, sl[4])
    c.fill_rect(18, 7, 20, 9, gn[3]) # green leather dye bottle
    c.fill_rect(22, 7, 23, 9, wh[5]) # adhesive tube

    # --- 2. Broad 9px-Deep 3/4 Weathered Cobbler Workbench Deck (x=3..34, y=10..18) ---
    _draw_top_plane(c, 3, 10, 34, 18, dw[0], wd[2], wd[3], wd[4], cd[4], dw[1], grain=True)

    # Props cluttered on the 3/4 workbench deck (NO people!):
    # (A) Iconic Cast-Iron Cobbler's Shoe Anvil / Last (구두 쇠모루, x=15..22, y=7..15)
    # Inverted shoe-shaped iron horn on top (x=15..21, y=7..9)
    c.fill_rect(15, 8, 21, 9, kr[2])
    c.hline(16, 20, 7, sl[4])
    c.set(15, 8, sl[5])
    # Heavy vertical iron post & flared pedestal base bolted to bench (x=17..20, y=10..15)
    c.fill_rect(17, 10, 19, 13, kr[1])
    c.vline(17, 10, 13, sl[3])
    c.fill_rect(16, 14, 20, 15, kr[0])
    c.hline(16, 20, 14, sl[2])

    # (B) Pair of Brown Leather Shoes / Half-Soles on Left of Bench (x=5..12, y=12..15)
    c.fill_rect(5, 13, 9, 15, ch[3])
    c.hline(5, 8, 12, ch[5])
    c.set(9, 14, dw[0])
    c.fill_rect(10, 11, 13, 13, cd[4])  # fresh tan leather sole cutout

    # (C) Cobbler Hammer & Open Red Polish Tin on Right of Bench (x=24..32, y=11..15)
    c.hline(25, 27, 12, sl[5])          # hammer head
    c.line(26, 13, 28, 15, cd[4])       # wooden handle
    c.fill_rect(30, 12, 32, 14, rd[3])  # open red shoe-cream tin
    c.set(31, 13, yl[5])

    # --- 3. Workbench Drawer Apron & Open Lower Leather Shelf (x=4..33, y=19..28) ---
    c.fill_rect(4, 19, 33, 28, dw[0])
    # Twin tool drawers (y=19..22)
    c.fill_rect(5, 19, 18, 21, wd[3])
    c.fill_rect(20, 19, 32, 21, wd[3])
    c.hline(10, 13, 20, yl[4])
    c.hline(25, 27, 20, yl[4])
    # Open lower storage bay (y=23..27) stacked with tan leather sole rolls & wooden shoe lasts
    c.fill_rect(6, 23, 31, 27, dw[1])
    # Left stack of rolled tan leather hides
    c.fill_rect(7, 24, 15, 26, cd[4])
    c.hline(7, 15, 24, cd[5])
    c.hline(7, 15, 26, wd[3])
    # Right wooden shoe lasts & black rubber heel stacks
    c.fill_rect(18, 24, 23, 26, ch[4])
    c.fill_rect(25, 24, 30, 26, kr[2])
    c.hline(25, 30, 24, sl[3])

    # --- 4. Right Side: Blue/Metal Bucket Holding 3 Repaired Umbrellas (x=36..45, y=5..28) ---
    # Repaired folded umbrellas sticking up out of bucket (y=5..19):
    # 1) Crimson Red umbrella with curved wooden J-handle (left, x=36..39)
    c.hline(36, 38, 6, cd[4])
    c.set(36, 7, cd[4])
    c.vline(38, 7, 10, sl[4])
    c.line(38, 10, 39, 18, rd[3])
    c.line(37, 11, 38, 18, rd[4])
    # 2) Mustard Yellow umbrella in middle-back (x=40..41)
    c.hline(40, 41, 5, dw[2])
    c.vline(41, 6, 9, sl[5])
    c.vline(40, 9, 18, yl[4])
    c.vline(41, 9, 18, yl[3])
    # 3) Classic Navy Blue umbrella on right (x=42..45)
    c.hline(43, 45, 7, cd[5])
    c.set(45, 8, cd[5])
    c.vline(43, 8, 11, sl[4])
    c.line(43, 11, 42, 18, bl[3])
    c.line(44, 12, 43, 18, nv[2])

    # Cylindrical galvanized/blue umbrella bucket with 4px 3/4 elliptical open mouth (x=36..45, y=17..28)
    c.fill_rect(37, 19, 44, 27, bl[2])
    c.vline(37, 19, 27, bl[4])
    c.vline(38, 19, 27, bl[3])
    c.vline(44, 19, 27, bl[0])
    c.hline(38, 43, 28, bl[0])
    # Elliptical 3/4 bucket mouth rim at y=17..20
    c.hline(37, 44, 17, sl[5])
    c.set(36, 18, sl[5])
    c.set(45, 18, sl[3])
    c.hline(38, 43, 18, kr[1])  # dark hollow interior behind umbrella shafts
    # Re-poke umbrella bottoms inside mouth
    c.set(39, 18, rd[3])
    c.set(40, 18, yl[4])
    c.set(42, 18, bl[3])
    c.hline(37, 44, 19, sl[5])
    c.hline(37, 44, 23, sl[4])  # metal hoop band around bucket

    c.save("jp-j12-shoe-repair-bench")


# ==============================================================================
# 6. jp-j12-pharmacy-frog-sgn (32x48, 2x3, Class A) — 쇼와 약국 입구 개구리·코끼리 마스코트
# ==============================================================================
def gen_pharmacy_frog_sgn() -> None:
    """
    Iconic nostalgic Showa Japanese neighborhood pharmacy sidewalk fiberglass
    mascot figure: cute bright green frog and orange baby elephant duo on small stand.
    """
    c = Canvas(32, 48)
    gn = P["green"]
    fl = P["foliage"]
    or_ = P["orange"]
    rd = P["red"]
    pk = P["pink"]
    bl = P["blue"]
    yl = P["yellow"]
    wh = P["white"]
    cr = P["cream"]
    sl = P["steel"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(2, 41, 29, 46, pv[0], pv[1])

    # --- 1. Sidewalk Fiberglass/Steel Display Pedestal Stand (x=3..28, y=31..44) ---
    # 6px-deep 3/4 rectangular top platform (x=3..28, y=31..36)
    _draw_top_plane(c, 3, 31, 28, 36, kr[0], sl[3], wh[3], wh[5], wh[6], sl[2])
    # Front signboard skirt with green border & red medical '+' cross (x=4..27, y=37..43)
    c.fill_rect(4, 37, 27, 43, kr[0])
    c.fill_rect(5, 37, 26, 42, wh[5])
    c.hline(5, 26, 37, gn[3])
    c.hline(5, 26, 42, gn[3])
    # Crisp red pharmacy '+' cross emblem in center (x=14..17, y=38..41)
    c.fill_rect(15, 38, 16, 41, rd[3])
    c.fill_rect(14, 39, 17, 40, rd[3])
    # Tiny pixel text accents flanking the cross ("くすり")
    for tx in (7, 9, 11, 20, 22, 24):
        c.set(tx, 39, gn[2])
        c.set(tx, 40, gn[1])
    # Small caster feet under pedestal (y=44)
    c.fill_rect(6, 44, 8, 44, kr[1])
    c.fill_rect(23, 44, 25, 44, kr[1])

    # --- 2. Left Mascot: Cute Glossy Bright-Green Pharmacy Frog (x=3..15, y=6..33) ---
    # Feet planted on the 3/4 pedestal deck (y=31..33)
    c.fill_rect(5, 31, 8, 33, fl[2])
    c.hline(5, 7, 32, gn[4])
    c.fill_rect(11, 31, 14, 33, fl[2])
    c.hline(11, 13, 32, gn[4])

    # Chubby frog legs & red shorts + white pharmacy vest (x=5..14, y=20..30)
    c.fill_rect(5, 26, 14, 30, rd[3])   # bright red shorts
    c.hline(6, 13, 26, rd[4])
    c.vline(9, 28, 30, rd[1])           # leg separation
    # White collared pharmacy jacket with creamy belly center (y=20..25)
    c.fill_rect(5, 20, 14, 25, wh[5])
    c.fill_rect(8, 21, 11, 25, cr[5])   # yellow-cream frog tummy
    c.vline(5, 21, 25, wh[6])
    c.vline(14, 21, 25, wh[3])
    # Friendly waving left green frog arm (x=2..4, y=17..22) & right arm (x=14..15, y=21..24)
    c.fill_rect(2, 17, 4, 21, gn[4])
    c.set(2, 17, gn[5])  # glossy fiberglass highlight on waving paw!
    c.set(4, 22, gn[3])
    c.fill_rect(14, 21, 15, 24, gn[3])

    # Big Plump Rounded Frog Head (x=3..15, y=10..19)
    c.fill_ellipse(9, 15, 6.2, 4.8, fl[2])
    c.fill_ellipse(9, 15, 5.3, 4.0, gn[4])
    # Shiny fiberglass top-left dome highlight
    c.hline(6, 10, 11, gn[5])
    c.set(5, 12, wh[6])

    # Two Iconic Big Bulging Top-Mounted Frog Eyes (x=4..8 & x=10..14, y=6..11)
    for ecx in (6, 12):
        c.fill_rect(ecx - 2, 6, ecx + 1, 10, fl[2])
        c.fill_rect(ecx - 1, 7, ecx + 1, 10, wh[6])
        c.fill_rect(ecx, 8, ecx + 1, 9, kr[0])  # big cheerful pupil
        c.set(ecx, 8, wh[6])                    # glossy eye sparkle!

    # Rosy pink cheeks & cheerful wide red smile (y=15..18)
    c.set(4, 15, pk[4])
    c.set(14, 15, pk[4])
    c.hline(6, 12, 16, rd[2])
    c.hline(7, 11, 17, pk[4])

    # --- 3. Right Mascot: Cute Glossy Orange Baby Elephant (x=16..29, y=9..33) ---
    # Stubby orange elephant feet with cream toenails on the 3/4 pedestal (y=31..33)
    c.fill_rect(18, 31, 21, 33, or_[2])
    c.hline(18, 20, 32, cr[5])
    c.fill_rect(23, 31, 26, 33, or_[2])
    c.hline(23, 25, 32, cr[5])

    # Sky-blue pharmacy overalls / bib outfit (x=18..27, y=21..30)
    c.fill_rect(18, 21, 27, 30, bl[3])
    c.fill_rect(19, 22, 25, 29, bl[4])
    c.vline(22, 28, 30, bl[1])
    # Tiny white pocket with red dot badge on overalls
    c.fill_rect(21, 24, 24, 26, wh[6])
    c.set(22, 25, rd[3])
    # Chubby orange arms at sides (x=16..17 & x=27..28, y=22..26)
    c.fill_rect(16, 22, 17, 25, or_[4])
    c.fill_rect(27, 22, 28, 26, or_[3])

    # Big Floppy Rounded Elephant Ears (left ear x=15..17, right ear x=27..30, y=12..19)
    c.fill_rect(15, 12, 17, 18, or_[3])
    c.vline(16, 14, 17, pk[4])
    c.fill_rect(27, 12, 30, 19, or_[2])
    c.fill_rect(28, 13, 29, 18, or_[3])
    c.vline(28, 14, 17, pk[3])

    # Rounded Glossy Orange Baby Elephant Head (x=17..28, y=9..20)
    c.fill_ellipse(22.5, 14.5, 5.5, 5.2, or_[2])
    c.fill_ellipse(22.5, 14.5, 4.6, 4.4, or_[4])
    # Fiberglass specular dome highlight top-left
    c.hline(20, 24, 10, or_[5])
    c.set(19, 11, wh[6])

    # Happy twinkling eyes (x=20, x=25, y=13..14) + rosy cheeks
    c.fill_rect(19, 13, 20, 14, kr[0])
    c.set(19, 13, wh[6])
    c.fill_rect(25, 13, 26, 14, kr[0])
    c.set(25, 13, wh[6])
    c.set(27, 16, pk[4])

    # Cute curled-up orange baby elephant trunk (x=19..23, y=15..20)!
    c.fill_rect(21, 15, 23, 19, or_[4])
    c.fill_rect(19, 17, 21, 20, or_[4])
    c.hline(19, 20, 17, or_[5])  # upturned trunk tip highlight!
    c.set(19, 16, pk[4])
    c.hline(20, 23, 20, or_[2])

    c.save("jp-j12-pharmacy-frog-sgn")


# ==============================================================================
# 7. jp-j12-pharmacy-med-cab (48x48, 3x3, Class A) — 동네 약국 한약·감기약 나무 약장
# ==============================================================================
def gen_pharmacy_med_cab() -> None:
    """
    Old-school Japanese neighborhood pharmacy glass-fronted wooden apothecary
    cabinet lined with retro cold-medicine boxes, herbal drawers and amber bottles.
    """
    c = Canvas(48, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    ch = P["cha"]
    or_ = P["orange"]
    rd = P["red"]
    yl = P["yellow"]
    gn = P["green"]
    bl = P["blue"]
    gl = P["glass"]
    wh = P["white"]
    cr = P["cream"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(2, 41, 45, 46, pv[0], pv[1])

    # --- 1. Upper Wooden Apothecary Cabinet Body & 7px-Deep 3/4 Top Plane (x=4..43, y=2..29) ---
    _draw_top_plane(c, 4, 2, 43, 8, dw[0], wd[2], wd[3], wd[4], cd[4], dw[1], grain=True)

    c.fill_rect(4, 9, 43, 29, dw[0])
    c.fill_rect(5, 9, 42, 29, wd[2])

    # Traditional Pharmacy Header Sign Strip (x=6..41, y=9..12): Cream band + Green '+' cross!
    c.fill_rect(6, 9, 41, 11, cr[5])
    c.hline(6, 41, 9, wh[6])
    # Green pharmacy cross in center (x=22..25, y=9..11)
    c.hline(22, 25, 10, gn[3])
    c.vline(23, 9, 11, gn[3])
    c.vline(24, 9, 11, gn[3])
    # Vintage green/red lettering accents flanking cross
    for lx in (9, 12, 15, 18, 29, 32, 35, 38):
        c.set(lx, 10, gn[2] if lx < 22 else rd[2])
    c.hline(5, 42, 12, dw[0])

    # --- 2. Twin Sliding Glass-Fronted Medicine Display Shelves (x=5..42, y=13..29) ---
    # Left pane x=6..22, Right pane x=25..41, wooden center mullion x=23..24
    for px1, px2 in ((6, 22), (25, 41)):
        c.fill_rect(px1, 13, px2, 28, cr[2])
        c.hline(px1, px2, 20, wd[3])  # middle wooden shelf inside glass
        c.hline(px1, px2, 21, dw[1])

    # Shelf 1 (y=14..19): Colorful Retro Showa Cold-Medicine, Vitamin & Plaster Boxes!
    med_boxes = [
        (7, 15, 3, 5, rd[3], wh[6]),   # Red-top cold medicine box ("パブロン"-vibe)
        (11, 14, 4, 6, wh[5], rd[3]),  # Tall white/red box
        (16, 15, 3, 5, yl[4], bl[3]),  # Yellow vitamin box
        (20, 16, 2, 4, gn[3], wh[6]),  # Green stomach medicine box
        (26, 14, 4, 6, bl[3], wh[6]),  # Blue cold/headache box
        (31, 15, 3, 5, or_[4], wh[6]), # Orange vitamin C box
        (35, 14, 3, 6, wh[6], gn[3]),  # White/green herbal box
        (39, 16, 2, 4, rd[4], yl[4]),  # Red eye-drop pack
    ]
    for bx, by, bw, bh, c_main, c_band in med_boxes:
        c.fill_rect(bx, by, bx + bw - 1, by + bh - 1, c_main)
        c.hline(bx, bx + bw - 1, by + 1, c_band)

    # Shelf 2 (y=22..28): Row of Glowing Dark-Amber Apothecary Glass Bottles & Blue Jars!
    amber_xs = (7, 11, 15, 19, 26, 30, 34)
    for ax in amber_xs:
        c.set(ax + 1, 22, wh[5])                  # white screw cap / glass stopper
        c.fill_rect(ax, 23, ax + 2, 28, ch[2])    # dark amber glass body
        c.vline(ax, 23, 27, or_[3])               # warm amber glow on left
        c.set(ax, 23, yl[5])                      # specular bottle shoulder glint
        c.fill_rect(ax, 25, ax + 1, 26, cr[5])    # tiny cream paper apothecary label
    # Classic blue-and-white porcelain ointment jar on far right (x=38..40, y=24..28)
    c.hline(38, 40, 24, bl[3])
    c.fill_rect(38, 25, 40, 28, wh[5])
    c.hline(38, 40, 26, bl[4])

    # Subtle diagonal pale-cyan glass door sheen + brass sliding finger notches
    c.line(8, 14, 12, 18, gl[6])
    c.line(27, 14, 31, 18, gl[6])
    c.vline(21, 20, 22, yl[4])
    c.vline(26, 20, 22, yl[4])
    # Center wooden sliding frame mullion
    c.fill_rect(23, 13, 24, 28, wd[3])
    c.vline(23, 13, 28, dw[0])

    # --- 3. Lower Kampo Herbal Drawer Chest (`百味箪笥` Hyakumi-Dansu, x=3..44, y=30..44) ---
    # Protruding 3px 3/4 counter waist ledge (x=3..44, y=30..32)
    _draw_top_plane(c, 3, 30, 44, 32, dw[0], wd[2], wd[3], cd[3], cd[4], dw[1])

    # 4 columns x 3 rows = 12 traditional small cedar herbal drawers (y=33..43)
    c.fill_rect(3, 33, 44, 44, dw[0])
    c.fill_rect(4, 33, 43, 43, dw[2])
    col_ranges = [(5, 13), (15, 23), (24, 32), (34, 42)]
    row_ys = [33, 37, 41]
    for ry in row_ys:
        for cx1, cx2 in col_ranges:
            c.fill_rect(cx1, ry, cx2, ry + 2, wd[3])
            c.hline(cx1, cx2, ry, cd[3])
            mid_x = (cx1 + cx2) // 2
            # Tiny white kampo herb name card + gleaming brass pull dot
            c.fill_rect(mid_x - 1, ry + 1, mid_x, ry + 1, wh[5])
            c.set(mid_x + 1, ry + 1, yl[4])

    c.hline(3, 44, 44, dw[0])

    c.save("jp-j12-pharmacy-med-cab")


# ==============================================================================
# 8. jp-j12-tobacco-window-sh (48x48, 3x3, Class A) — 쇼와 모퉁이 담배가게(타바코야) 창구
# ==============================================================================
def gen_tobacco_window_sh() -> None:
    """
    Iconic nostalgic Showa corner tobacco kiosk glass slide window displaying
    colorful retro cigarette packs, red 'たばこ' sign and vintage red payphone beside it.
    NO people!
    """
    c = Canvas(48, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    kw = P["kawara"]
    tl = P["teal"]
    md = P["midori"]
    rd = P["red"]
    yl = P["yellow"]
    gn = P["green"]
    bl = P["blue"]
    nv = P["navy"]
    gl = P["glass"]
    wh = P["white"]
    cr = P["cream"]
    sl = P["steel"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow under kiosk & payphone stand
    c.shadow_rect(2, 41, 46, 46, pv[0], pv[1])

    # --- 1. Showa Corner Tabakoya Kiosk Booth (x=2..34, y=2..44) ---
    # 7px-deep 3/4 weathered blue-grey kawara/metal kiosk roof overhang (x=2..35, y=2..8)
    _draw_top_plane(c, 2, 2, 35, 8, kw[0], kw[2], kw[3], kw[4], kw[5], kw[1])
    for rx in range(6, 33, 5):
        c.vline(rx, 3, 6, kw[2])
        c.vline(rx + 1, 3, 6, kw[5])

    # Kiosk wooden/tile frame body (x=3..34, y=9..44)
    c.fill_rect(3, 9, 34, 44, dw[0])
    c.fill_rect(4, 9, 33, 30, cd[2])

    # Iconic Glossy Crimson-Red 'たばこ' Enamel Header Signboard (x=4..33, y=9..15)
    c.fill_rect(4, 9, 33, 15, rd[2])
    c.stroke_rect(4, 9, 33, 15, wh[5])
    c.hline(5, 32, 10, rd[3])
    # Crisp legible 1x white pixel hiragana: 「た ば こ」
    # 'た' (x=9..12, y=10..14)
    c.hline(9, 11, 11, wh[6])
    c.vline(10, 10, 14, wh[6])
    c.hline(11, 12, 12, wh[6])
    c.hline(11, 12, 14, wh[6])
    # 'ば' (x=16..20, y=10..14)
    c.vline(16, 11, 14, wh[6])
    c.hline(18, 19, 11, wh[6])
    c.vline(19, 10, 14, wh[6])
    c.set(18, 13, wh[6])
    c.set(20, 10, wh[5])  # dakuten
    # 'こ' (x=24..27, y=11..14)
    c.hline(24, 27, 11, wh[6])
    c.hline(24, 27, 14, wh[6])
    c.set(24, 13, wh[5])

    # --- 2. Unmanned Glass Sliding Service Window & Cigarette Pack Display (x=5..32, y=16..30) ---
    c.stroke_rect(5, 16, 32, 30, dw[1])
    # Warm lit wooden interior (ZERO people — strictly unmanned!)
    c.fill_rect(6, 17, 31, 29, cr[3])
    c.hline(6, 31, 22, wd[3])  # upper cigarette display shelf

    # Row 1 (y=18..21) & Row 2 (y=23..26): Colorful Iconic Showa Cigarette Packs!
    # (Navy Peace-style, Red/White Seven/Hope-style, Green Wakaba-style, Yellow Hi-Lite-style)
    packs_top = [
        (7, nv[2], yl[4]),
        (10, rd[3], wh[6]),
        (13, wh[6], rd[3]),
        (16, gn[3], wh[6]),
        (19, yl[4], bl[3]),
        (22, bl[3], wh[6]),
        (25, rd[2], yl[4]),
        (28, tl[3], wh[6]),
    ]
    for px, c1, c2 in packs_top:
        c.fill_rect(px, 18, px + 1, 21, c1)
        c.hline(px, px + 1, 19, c2)

    # Row 2 on flanking display racks (x=7..13 & x=24..30), leaving center pass-through window open!
    for px, c1, c2 in ((7, wh[6], bl[3]), (10, rd[3], wh[6]), (25, gn[4], yl[4]), (28, nv[2], yl[5])):
        c.fill_rect(px, 24, px + 1, 28, c1)
        c.hline(px, px + 1, 25, c2)

    # Center small sliding glass pass-through opening (x=15..22, y=24..29) + blue coin tray
    c.stroke_rect(15, 23, 22, 29, sl[4])
    c.fill_rect(16, 24, 21, 28, dw[2])  # cozy dark wood interior depth, NO person!
    c.fill_rect(17, 28, 20, 29, bl[4])  # blue rubber/ceramic coin tray on counter sill
    c.set(18, 28, yl[5])                # gleaming 100-yen coin
    # Glass reflection diagonal on outer window panes
    c.line(7, 17, 10, 20, gl[6])
    c.line(26, 17, 29, 20, gl[6])

    # --- 3. Protruding 3/4 Counter Ledge & Classic Retro Green-Tiled Kiosk Skirt (x=3..34, y=31..44) ---
    _draw_top_plane(c, 3, 31, 34, 33, dw[0], cr[3], cr[4], cr[5], wh[6], cd[2])
    # Nostalgic Showa retro seafoam/emerald ceramic mosaic tile lower wall (x=4..33, y=34..43)
    c.fill_rect(4, 34, 33, 43, md[2])
    for ty in range(34, 44, 3):
        for tx in range(4, 33, 4):
            c.fill_rect(tx, ty, min(tx + 2, 32), min(ty + 1, 43), md[4])
            c.set(tx, ty, md[5])
    # Vintage vertical red-and-white enamel tobacco/salt license tin plate on tiled wall (x=8..11, y=35..41)
    c.fill_rect(8, 35, 11, 41, wh[5])
    c.fill_rect(9, 36, 10, 38, rd[3])
    c.set(9, 40, bl[3])
    c.hline(3, 34, 44, dw[0])

    # --- 4. Right Side: Vintage Bright-Red Showa Rotary Payphone (`赤電話`) on Stand (x=35..45, y=17..44) ---
    # Cream/steel telephone stand cabinet (x=35..45, y=30..44) with 4px 3/4 top shelf
    _draw_top_plane(c, 35, 30, 45, 33, kr[0], sl[3], cr[4], cr[5], wh[6], sl[2])
    c.fill_rect(35, 34, 45, 44, kr[0])
    c.fill_rect(36, 34, 44, 43, cr[4])
    # Red vertical payphone stripe & emblem on stand front
    c.fill_rect(39, 35, 41, 42, rd[3])
    c.set(40, 37, wh[6])
    c.set(40, 39, wh[6])

    # Plump Glossy Bright-Red Rotary Public Telephone (`赤電話`, x=35..45, y=17..30)
    # Heavy black/dark-red Bakelite handset cradled horizontally across top (x=35..45, y=17..19)
    c.fill_rect(35, 18, 37, 20, kr[1])  # left earpiece cup
    c.fill_rect(43, 18, 45, 20, kr[1])  # right mouthpiece cup
    c.hline(36, 44, 17, kr[2])          # handset bridge bar
    c.hline(37, 43, 18, kr[0])
    # Chrome cradle prongs
    c.set(38, 19, sl[5])
    c.set(42, 19, sl[5])
    # Glossy red rounded 3/4 telephone body (x=36..44, y=20..30)
    c.fill_rect(36, 20, 44, 30, rd[2])
    c.fill_rect(37, 20, 43, 29, rd[3])
    c.hline(37, 43, 20, rd[4])          # 3/4 top bevel highlight on red phone housing
    c.set(37, 21, wh[6])                # glossy plastic highlight
    # Top right 10-yen brass coin slot
    c.set(42, 21, yl[5])
    # White circular rotary dial on front face (x=38..42, y=23..27)
    c.fill_rect(38, 23, 42, 27, wh[6])
    c.set(38, 23, rd[3])
    c.set(42, 23, rd[3])
    c.set(38, 27, rd[3])
    c.set(42, 27, rd[3])
    c.set(40, 25, sl[3])                # rotary center hub
    # Chrome coin return chute at bottom left (x=37..38, y=28..29)
    c.fill_rect(37, 28, 38, 29, sl[4])

    c.save("jp-j12-tobacco-window-sh")


# ==============================================================================
# 9. jp-j12-photo-studio-win (48x48, 3x3, Class A) — 동네 사진관 필름 현상 진열창
# ==============================================================================
def gen_photo_studio_win() -> None:
    """
    Warm retro Japanese neighborhood photo shop window showcasing framed
    portrait albums, green-yellow 35mm film rolls and disposable camera packs.
    """
    c = Canvas(48, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    gn = P["green"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    pk = P["pink"]
    bl = P["blue"]
    gl = P["glass"]
    wh = P["white"]
    cr = P["cream"]
    sl = P["steel"]
    kr = P["kuro"]
    br = P["brick"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(2, 41, 45, 46, pv[0], pv[1])

    # --- 1. Nostalgic Emerald-Green & Cream 7px-Deep 3/4 Storefront Canopy Box (x=2..45, y=2..8) ---
    _draw_top_plane(c, 2, 2, 45, 8, gn[0], gn[2], gn[3], gn[4], gn[5], gn[1])
    # Cheerful cream/yellow awning stripe accents along 3/4 roof plane
    for sx in range(8, 41, 8):
        c.fill_rect(sx, 3, sx + 2, 6, yl[4])
        c.hline(sx, sx + 2, 6, yl[5])

    # Warm cedar storefront outer frame (x=3..44, y=9..44)
    c.fill_rect(3, 9, 44, 44, dw[0])
    c.fill_rect(4, 9, 43, 36, wd[3])

    # --- 2. Iconic Green-Yellow-Red 35mm Film Shop Signboard Fascia (x=5..42, y=9..14) ---
    c.fill_rect(5, 9, 42, 14, gn[3])
    # Film-strip sprocket border along top & bottom of signboard!
    c.hline(5, 42, 9, yl[4])
    c.hline(5, 42, 14, yl[4])
    for fx in range(6, 42, 3):
        c.set(fx, 9, kr[1])
        c.set(fx, 14, kr[1])
    # Red accent badge on left + crisp white "DPE" pixel letters with dark green drop-shadow!
    c.fill_rect(6, 10, 12, 13, rd[3])
    c.fill_rect(8, 11, 10, 12, wh[6])
    c.fill_rect(15, 10, 30, 13, gn[2])
    # 'D' (x=16..18)
    c.vline(16, 10, 13, wh[6])
    c.set(17, 10, wh[6])
    c.set(17, 13, wh[6])
    c.vline(18, 11, 12, wh[6])
    c.vline(19, 11, 13, gn[0])
    # 'P' (x=21..23)
    c.vline(21, 10, 13, wh[6])
    c.hline(22, 23, 10, wh[6])
    c.hline(22, 23, 12, wh[6])
    c.set(23, 11, wh[6])
    c.vline(24, 10, 12, gn[0])
    # 'E' (x=26..28)
    c.vline(26, 10, 13, wh[6])
    c.hline(27, 28, 10, wh[6])
    c.set(27, 11, wh[6])
    c.hline(27, 28, 13, wh[6])
    c.vline(29, 10, 13, gn[0])
    # Yellow/white film roll emblem on right (x=34..40, y=10..13)
    c.fill_rect(34, 10, 38, 13, yl[4])
    c.fill_rect(35, 11, 37, 12, kr[1])
    c.hline(39, 40, 11, or_[4])

    # --- 3. Warm Lit Photo Studio & Film Showcase Window (x=5..42, y=16..35) ---
    c.stroke_rect(5, 16, 42, 35, dw[0])
    # Warm cream wall & burgundy display step shelf inside glass
    c.fill_rect(6, 17, 41, 28, cr[4])
    c.fill_rect(6, 29, 41, 34, wd[2])
    c.hline(6, 41, 29, cd[4])
    c.line(7, 18, 12, 23, wh[6])  # window glass reflection

    # (A) Upper Display (y=18..28): Framed Scenic/Floral Portrait Prints & Open Studio Album
    # (Strictly scenic/floral prints & leather album covers — ZERO human/character sprites!)
    # Frame 1 (Left gold frame: Mt. Fuji & blue sky landscape photo, x=7..14, y=18..26)
    c.stroke_rect(7, 18, 14, 26, yl[3])
    c.set(7, 18, yl[5])
    c.fill_rect(8, 19, 13, 25, bl[4])
    c.hline(10, 11, 21, wh[6])
    c.hline(9, 12, 22, wh[5])
    c.hline(8, 13, 24, bl[3])
    c.hline(8, 13, 25, gn[3])

    # Open White-and-Burgundy Leather Studio Photo Album in Center (x=16..28, y=19..27)
    c.fill_rect(16, 19, 28, 27, rd[1])  # burgundy leather album cover
    c.fill_rect(17, 20, 21, 26, wh[6])  # left album page
    c.fill_rect(23, 20, 27, 26, wh[5])  # right album page
    c.vline(22, 19, 27, cd[3])          # center spine crease
    # Tiny pastel sakura/floral bouquet print & gold border on album pages
    c.fill_rect(18, 21, 20, 23, pk[4])
    c.set(19, 24, gn[3])
    c.fill_rect(24, 21, 26, 23, yl[4])
    c.hline(24, 26, 25, sl[3])

    # Classic Black SLR Camera on Mini Tripod on Upper Right Riser (x=31..40, y=19..28)
    c.fill_rect(34, 19, 37, 20, sl[5])
    c.fill_rect(32, 21, 39, 24, kr[1])
    c.hline(32, 39, 21, sl[4])
    c.fill_rect(34, 22, 37, 24, gl[3])
    c.set(35, 22, gl[6])
    # Mini chrome tripod legs
    c.line(35, 25, 33, 28, sl[4])
    c.vline(35, 25, 28, sl[5])
    c.line(36, 25, 38, 28, sl[4])

    # (B) Lower Front Display Shelf (y=28..34): Green-Yellow 35mm Film Rolls & Disposable Cameras!
    # Stack/pyramid of iconic green-and-yellow 35mm film boxes (x=7..19, y=28..34)
    film_boxes = [(7, 31), (11, 31), (15, 31), (9, 28), (13, 28)]
    for fbx, fby in film_boxes:
        c.fill_rect(fbx, fby, fbx + 3, fby + 2, gn[3])
        c.set(fbx, fby, gn[4])
        c.set(fbx + 2, fby + 1, yl[4])
        c.set(fbx + 3, fby + 1, rd[3])

    # Unboxed black-and-gold 35mm film canisters with brown film leader tongues (x=21..27, y=30..34)
    for cx_can in (21, 25):
        c.hline(cx_can, cx_can + 1, 30, sl[5])
        c.fill_rect(cx_can, 31, cx_can + 1, 34, kr[1])
        c.hline(cx_can, cx_can + 1, 32, yl[4])
        c.set(cx_can + 2, 33, cd[3])  # brown film leader tongue!

    # Two Iconic Green-and-Black Disposable Camera Packs ("写ルンです"-vibe, x=29..40, y=29..34)
    for dcx in (29, 35):
        c.fill_rect(dcx, 30, dcx + 4, 34, gn[4])
        c.fill_rect(dcx + 1, 31, dcx + 3, 33, kr[1])
        c.set(dcx + 2, 32, gl[5])  # tiny disposable lens
        c.set(dcx + 3, 31, wh[6])  # tiny flash window
        c.set(dcx, 30, rd[3])      # red shutter accent

    # --- 4. Protruding 3/4 Wood Sill & Warm Brick/Cream Storefront Base (x=3..44, y=36..44) ---
    _draw_top_plane(c, 3, 36, 44, 38, dw[0], wd[2], cd[3], cd[4], cd[5], dw[1])
    c.fill_rect(4, 39, 43, 43, br[2])
    for tx in range(5, 42, 6):
        c.fill_rect(tx, 39, min(tx + 4, 42), 40, br[3])
        c.fill_rect(min(tx + 2, 42), 42, min(tx + 5, 42), 43, br[1])
    # Yellow & green "COLOR PRINT 30分" promo plaque mounted on base center (x=15..32, y=39..42)
    c.fill_rect(15, 39, 32, 42, yl[4])
    c.stroke_rect(15, 39, 32, 42, gn[2])
    for px in (17, 19, 22, 24, 27, 29):
        c.set(px, 40, rd[2] if px > 25 else gn[1])
        c.set(px, 41, rd[3] if px > 25 else gn[2])
    c.hline(3, 44, 44, dw[0])

    c.save("jp-j12-photo-studio-win")


# ==============================================================================
# 10. jp-j12-key-copy-machine (48x32, 3x2, Class B) — 열쇠복제 기계와 열쇠고리 벽판
# ==============================================================================
def gen_key_copy_machine() -> None:
    """
    Shotengai locksmith counter holding a brass key-cutting duplicator machine
    below a blue pegboard hung with neat rows of blank brass and silver keys.
    """
    c = Canvas(48, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    sl = P["steel"]
    kr = P["kuro"]
    bl = P["blue"]
    nv = P["navy"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    wh = P["white"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(2, 25, 45, 30, pv[0], pv[1])

    # --- 1. Upper Blue Locksmith Key Pegboard Frame (x=4..43, y=2..15) ---
    # 4px-deep 3/4 wooden/steel top frame cap (x=4..43, y=2..5)
    _draw_top_plane(c, 4, 2, 43, 5, kr[0], sl[2], sl[3], sl[4], sl[5], kr[1])
    c.fill_rect(4, 6, 43, 15, kr[0])
    # Rich blue locksmith pegboard panel (x=5..42, y=6..15)
    c.fill_rect(5, 6, 42, 15, bl[2])
    c.hline(5, 42, 6, bl[1])

    # Neat gleaming rows of blank Brass & Silver keys hanging on pegboard hooks!
    # Row 1 (y=7..10): 9 keys alternating gold brass & gleaming silver
    for idx, kx in enumerate(range(7, 41, 4)):
        is_brass = idx % 2 == 0
        bow_c = yl[5] if is_brass else sl[6]
        stem_c = yl[3] if is_brass else sl[4]
        # Key bow head (2x2) + hanging blade stem (1x2)
        c.fill_rect(kx, 7, kx + 1, 8, bow_c)
        c.set(kx, 7, bl[0])  # tiny key-ring hook dot
        c.vline(kx + 1, 9, 10, stem_c)

    # Row 2 (y=11..14) on right side (x=27..41) where machine doesn't overlap
    for idx, kx in enumerate(range(27, 41, 4)):
        is_brass = idx % 2 == 1
        bow_c = yl[4] if is_brass else sl[5]
        stem_c = or_[3] if is_brass else sl[3]
        c.fill_rect(kx, 11, kx + 1, 12, bow_c)
        c.vline(kx + 1, 13, 14, stem_c)

    # --- 2. Broad 6px-Deep 3/4 Locksmith Counter Top (x=3..44, y=16..21) ---
    _draw_top_plane(c, 3, 16, 44, 21, dw[0], wd[2], wd[3], cd[3], cd[4], dw[1], grain=True)

    # --- 3. Brass & Cast-Iron Key-Cutting Duplicator Machine on Counter (x=7..26, y=10..19) ---
    # Heavy 3/4 dark-teal/steel machine bed base sitting on counter (x=8..24, y=15..19)
    c.fill_rect(8, 15, 24, 19, kr[0])
    c.fill_rect(9, 15, 23, 18, nv[2])
    c.hline(9, 23, 15, bl[4])  # 3/4 top edge of machine base
    # Left electric motor housing cylinder (x=8..13, y=11..15)
    c.fill_rect(8, 11, 13, 15, kr[2])
    c.hline(9, 12, 11, sl[4])
    c.hline(9, 12, 13, kr[1])
    # Center rotary brass cutter wheel & protective hood (x=14..17, y=10..15)
    c.fill_rect(14, 10, 17, 13, or_[4])  # brass cutter guard hood
    c.hline(14, 17, 10, yl[5])
    c.vline(15, 12, 15, sl[6])           # gleaming circular cutting disc!
    c.vline(16, 12, 15, sl[4])
    # Twin brass key-clamping vises on carriage (x=18..23, y=12..16)
    c.fill_rect(18, 13, 20, 16, yl[4])
    c.set(19, 12, yl[5])                 # brass wingnut 1
    c.fill_rect(21, 13, 23, 16, yl[4])
    c.set(22, 12, yl[5])                 # brass wingnut 2
    # Tiny silver blank key clamped in vise
    c.hline(17, 22, 14, sl[6])
    # Right hand-crank feed wheel (x=24..26, y=13..17)
    c.vline(25, 13, 17, sl[5])
    c.set(24, 15, sl[4])
    c.set(26, 15, rd[3])                 # red knob on handwheel

    # --- 4. Right Counter Props: Red Key Tray, Brass Padlock & Oil Can (x=29..42, y=13..19) ---
    # Red parts tray with freshly cut keys & colorful keytags (x=29..35, y=16..19)
    c.fill_rect(29, 16, 35, 19, rd[2])
    c.hline(29, 35, 16, rd[4])
    c.hline(30, 32, 17, yl[5])
    c.hline(32, 34, 18, sl[6])
    # Heavy brass padlock sitting beside tray (x=37..39, y=15..18)
    c.hline(37, 39, 15, sl[5])           # chrome U-shackle
    c.fill_rect(37, 16, 39, 18, yl[4])   # solid brass body
    c.set(38, 17, dw[0])                 # keyhole
    # Blue/yellow lubricant spray can on far right (x=41..42, y=13..18)
    c.set(41, 13, rd[3])
    c.fill_rect(41, 14, 42, 18, bl[4])
    c.hline(41, 42, 16, yl[4])

    # --- 5. Locksmith Counter Front Cabinet & Bold Yellow Key Signboard (x=4..43, y=22..29) ---
    c.fill_rect(4, 22, 43, 29, dw[0])
    c.fill_rect(5, 22, 42, 28, wd[2])
    # Bold yellow-and-black locksmith front signboard plaque featuring a crisp pixel KEY icon! (x=13..34, y=23..27)
    c.fill_rect(13, 23, 34, 27, yl[4])
    c.hline(13, 34, 23, yl[5])
    # Crisp dark pixel key silhouette (left round bow x=16..19, shaft x=20..30, teeth at x=28, 30)
    c.stroke_rect(16, 24, 19, 26, kr[0])
    c.hline(20, 31, 25, kr[0])
    c.set(28, 26, kr[0])
    c.set(30, 26, kr[0])

    c.save("jp-j12-key-copy-machine")


ITEMS = [
    ("jp-j12-appliance-tv-wall", 4, 3, "A"),
    ("jp-j12-bike-shop-repair", 4, 2, "B"),
    ("jp-j12-hardware-tool-wl", 4, 3, "A"),
    ("jp-j12-pawnshop-window", 3, 3, "A"),
    ("jp-j12-shoe-repair-bench", 3, 2, "B"),
    ("jp-j12-pharmacy-frog-sgn", 2, 3, "A"),
    ("jp-j12-pharmacy-med-cab", 3, 3, "A"),
    ("jp-j12-tobacco-window-sh", 3, 3, "A"),
    ("jp-j12-photo-studio-win", 3, 3, "A"),
    ("jp-j12-key-copy-machine", 3, 2, "B"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 358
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
        "J12 Showa Shotengai, Dagashiya & Kissaten - Batch j12_b06 (4x QA + 1x | fable-city.json)",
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
        sy = y0 + 10 + (266 - up.height) // 2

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

        short_label = name.replace("jp-j12-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_appliance_tv_wall()
    gen_bike_shop_repair()
    gen_hardware_tool_wl()
    gen_pawnshop_window()
    gen_shoe_repair_bench()
    gen_pharmacy_frog_sgn()
    gen_pharmacy_med_cab()
    gen_tobacco_window_sh()
    gen_photo_studio_win()
    gen_key_copy_machine()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
