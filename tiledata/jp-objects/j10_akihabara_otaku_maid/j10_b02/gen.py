#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J10 Akihabara, Otaku, Game Shop, Gacha & Maid Cafe — Batch j10_b02
(게임센터(오락실)·아케이드·UFO 캐처 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in living people (strictly unmanned cabinets, booths, stools & screens!)
  - Authentic 3/4 top-down orthographic RPG perspective (Class A top surface + front bevel + eave shadow + vertical front face + contact shadow)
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

    def shadow_oval(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        inner_col: RGBA,
        outer_col: RGBA | None = None,
    ) -> None:
        """Opaque 1- or 2-tier stepped ground contact shadow on empty pixels."""
        x_min = int(cx - rx - 2)
        x_max = int(cx + rx + 2)
        y_min = int(cy - ry - 2)
        y_max = int(cy + ry + 2)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                d2 = dx * dx + dy * dy
                if d2 <= 0.80:
                    self.set_if_empty(x, y, inner_col)
                elif d2 <= 1.04:
                    if outer_col is not None:
                        if (x + y) % 2 == 0 or d2 <= 0.92:
                            self.set_if_empty(x, y, outer_col)
                    elif (x + y) % 2 == 0:
                        self.set_if_empty(x, y, inner_col)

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
    """
    ty2 = y2 - 2
    for y in range(y1, ty2 + 1):
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == y1:
                c.set(x, y, out)
            else:
                col = lt if (x + (y - y1) * 3 < x1 + (x2 - x1) * 0.68) else md
                if grain and (y - y1) % 2 == 1 and ((x + y * 5) % 8 in (0, 1)):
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


def _draw_arcade_stool(
    c: Canvas,
    cx: int,
    cy: int,
    cushion_ramp: list[RGBA],
) -> None:
    """
    Draws an unmanned Japanese round vinyl arcade stool in 3/4 top-down perspective:
    - 5px tall elliptical seat cushion cap + 1px front rim (per view34-guide.png)
    - Chrome tubular legs with front/back depth offset + ground contact shadow.
    """
    st = P["steel"]
    pv = P["pavement"]
    wh = P["white"]

    # Ground contact shadow under stool legs
    c.shadow_oval(cx + 0.5, cy + 5.5, 4.8, 2.0, pv[0], pv[1])

    # Back legs (darker, shorter depth offset)
    c.vline(cx - 2, cy + 1, cy + 4, st[1])
    c.vline(cx + 2, cy + 1, cy + 4, st[1])
    # Chrome footrest ring
    c.hline(cx - 3, cx + 3, cy + 4, st[3])
    c.set(cx - 2, cy + 4, st[5])

    # Front legs (brighter chrome, reaching lower)
    c.vline(cx - 3, cy + 1, cy + 6, st[2])
    c.vline(cx - 2, cy + 2, cy + 6, st[5])
    c.vline(cx + 3, cy + 1, cy + 6, st[2])
    c.vline(cx + 2, cy + 2, cy + 6, st[4])
    # Rubber leg caps
    c.set(cx - 3, cy + 6, P["kuro"][1])
    c.set(cx + 3, cy + 6, P["kuro"][1])

    # 3/4 Round Vinyl Seat Cushion (5px tall ellipse cap: cy-2..cy+2)
    out = cushion_ramp[0]
    dk = cushion_ramp[1]
    md = cushion_ramp[3]
    lt = cushion_ramp[4]
    hi = cushion_ramp[5]

    # Bottom cylinder thickness of padded cushion (cy+2)
    c.hline(cx - 3, cx + 3, cy + 2, out)
    c.hline(cx - 2, cx + 2, cy + 2, dk)

    # Top elliptical padded surface (cy-2..cy+1)
    c.hline(cx - 2, cx + 2, cy - 2, out)
    c.hline(cx - 3, cx + 3, cy - 1, lt)
    c.set(cx - 4, cy - 1, out)
    c.set(cx + 4, cy - 1, out)
    c.hline(cx - 3, cx + 3, cy, md)
    c.set(cx - 4, cy, out)
    c.set(cx + 4, cy, out)
    c.hline(cx - 2, cx + 2, cy + 1, hi)
    c.set(cx - 3, cy + 1, dk)
    c.set(cx + 3, cy + 1, out)
    # Top-left specular vinyl highlight
    c.hline(cx - 2, cx, cy - 1, hi)
    c.set(cx - 2, cy - 1, wh[6])


def _draw_candy_cab_unit(
    c: Canvas,
    x1: int,
    x2: int,
    accent_ramp: list[RGBA],
    screen_mode: str,
    stick1_col: RGBA,
    btn1_ramp: list[RGBA],
    stick2_col: RGBA,
    btn2_ramp: list[RGBA],
) -> None:
    """
    Draws one authentic Japanese Astro/Blast-style white sit-down candy cabinet
    spanning x1..x2 (width ~24-28px) and y=2..42 with strict Class A 3/4 top plane.
    """
    wh = P["white"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    st = P["steel"]
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    yl = P["yellow"]
    rd = P["red"]
    pk = P["pink"]
    or_ = P["orange"]
    gr = P["green"]

    # 1. Deep Class A Top Shell Plane (y=2..9, 8px total: 6px flat top + 1px front bevel + 1px shadow)
    _draw_top_plane(c, x1, 2, x2, 9, cw[0], cw[2], wh[4], wh[5], wh[6], cw[1])
    # Colored Astro racing decals inlaid on top shell roof
    c.fill_rect(x1 + 2, 3, x1 + 4, 7, accent_ramp[3])
    c.vline(x1 + 2, 3, 6, accent_ramp[4])
    c.fill_rect(x2 - 4, 3, x2 - 2, 7, accent_ramp[3])
    c.vline(x2 - 4, 3, 6, accent_ramp[4])
    # Top service hatch seam
    c.stroke_rect(x1 + 7, 4, x2 - 7, 6, cw[2])

    # 2. Upper Marquee & Stereo Speaker Hood (y=10..13)
    c.fill_rect(x1, 10, x2, 13, wh[5])
    c.vline(x1, 10, 13, cw[0])
    c.vline(x2, 10, 13, cw[0])
    c.vline(x1 + 1, 10, 13, wh[6])
    c.vline(x2 - 1, 10, 13, cw[3])
    # Left & Right stereo speaker dot grilles
    for sy in (11, 12):
        for sx in (x1 + 2, x1 + 4):
            c.set(sx, sy, kr[1])
        for sx in (x2 - 4, x2 - 2):
            c.set(sx, sy, kr[1])
    # Center glowing mini marquee ("100¥ / VS")
    mx1, mx2 = x1 + 6, x2 - 6
    c.fill_rect(mx1, 10, mx2, 12, nv[1])
    c.hline(mx1 + 1, mx2 - 1, 11, yl[5])
    c.set(mx1 + 2, 11, accent_ramp[4])
    c.set(mx2 - 2, 11, rd[4])
    c.hline(x1 + 1, x2 - 1, 13, cw[2])

    # 3. Recessed 4:3 CRT Monitor Bezel & Glowing Game Screen (y=14..25)
    c.fill_rect(x1, 14, x2, 25, wh[5])
    c.vline(x1, 14, 25, cw[0])
    c.vline(x2, 14, 25, cw[0])
    c.vline(x1 + 1, 14, 25, wh[6])
    c.vline(x2 - 1, 14, 25, cw[2])

    # Dark molded CRT surround bezel
    bx1, bx2 = x1 + 2, x2 - 2
    c.fill_rect(bx1, 14, bx2, 25, kr[1])
    c.hline(bx1, bx2, 14, kr[0])
    c.hline(bx1, bx2, 25, kr[3])

    # Glowing 4:3 CRT Screen (sx1..sx2, y=15..24)
    sx1, sx2 = bx1 + 1, bx2 - 1
    sw = sx2 - sx1 + 1
    smid = (sx1 + sx2) // 2

    if screen_mode == "fighter":
        # Vibrant Arcade Fighting-Game Clash Screen (NO human people — pure energy wave clash + HUD!)
        c.fill_rect(sx1, 15, sx2, 21, bl[1])
        c.hline(sx1, sx2, 19, bl[2])
        c.hline(sx1, sx2, 20, tl[2])
        c.fill_rect(sx1, 22, sx2, 24, st[2])
        c.hline(sx1, sx2, 22, st[4])
        # P1 & P2 HUD Health Bars + Timer at y=16
        c.hline(sx1 + 1, smid - 2, 16, yl[5])
        c.set(sx1 + 1, 16, gr[4])
        c.set(smid, 16, wh[6])
        c.hline(smid + 2, sx2 - 1, 16, rd[3])
        c.hline(smid + 2, smid + max(3, sw // 4), 16, yl[5])
        # Blazing Cyan Hadouken Plasma Beam vs Fiery Dragon Wave Clash (NO people!)
        c.hline(sx1 + 2, smid - 1, 19, tl[4])
        c.hline(sx1 + 3, smid, 20, tl[5])
        c.fill_rect(smid - 1, 18, smid + 1, 21, wh[6])
        c.set(smid, 17, yl[5])
        c.set(smid, 22, yl[5])
        c.hline(smid + 1, sx2 - 2, 19, or_[4])
        c.hline(smid + 1, sx2 - 3, 20, rd[4])
        c.set(sx2 - 3, 18, yl[5])
        # CRT glass top-left specular glint
        c.set(sx1 + 1, 15, wh[6])
        c.set(sx1 + 2, 15, tl[5])

    elif screen_mode == "shmup":
        # Vibrant Vertical Bullet-Hell Shoot-'Em-Up (Danmaku STG) Screen!
        c.fill_rect(sx1, 15, sx2, 24, nv[0])
        # Starfield background dots
        c.set(sx1 + 2, 17, bl[4])
        c.set(sx2 - 2, 18, wh[5])
        c.set(sx1 + 3, 22, bl[3])
        # Top mechanical boss core (y=16..18)
        c.fill_rect(smid - 3, 16, smid + 3, 18, or_[3])
        c.hline(smid - 2, smid + 2, 17, yl[5])
        c.set(smid, 17, wh[6])
        # Radial Danmaku pink & cyan bullet curtains!
        for dx in (-5, -3, -1, 1, 3, 5):
            bx = smid + dx
            if sx1 < bx < sx2:
                c.set(bx, 19 + (abs(dx) % 2), pk[4] if abs(dx) % 2 == 1 else tl[5])
                c.set(bx, 21 - (abs(dx) % 2), pk[5] if abs(dx) % 2 == 0 else tl[4])
        # Player pixel starfighter delta-jet at bottom + twin laser streams (NO people!)
        c.vline(smid, 19, 21, tl[5])
        c.set(smid, 22, wh[6])
        c.hline(smid - 1, smid + 1, 23, bl[4])
        c.set(smid, 23, wh[6])
        c.set(smid, 24, or_[4])
        # CRT glass glint
        c.set(sx1 + 1, 15, wh[6])

    elif screen_mode == "versus":
        # Cyber Mecha / Lightning Clash VS Screen (NO people!)
        c.fill_rect(sx1, 15, sx2, 21, P["maple"][1])
        c.hline(sx1, sx2, 20, P["maple"][2])
        c.fill_rect(sx1, 22, sx2, 24, kr[2])
        c.hline(sx1, sx2, 22, pk[3])
        # Health bars at y=16
        c.hline(sx1 + 1, smid - 2, 16, gr[4])
        c.set(smid, 16, yl[5])
        c.hline(smid + 2, sx2 - 1, 16, yl[4])
        c.set(sx2 - 1, 16, rd[4])
        #Diagonal golden lightning bolt & magenta shockwave rings
        c.line(sx1 + 3, 21, smid, 18, yl[5])
        c.line(smid, 18, sx2 - 3, 21, tl[5])
        c.fill_rect(smid - 1, 19, smid + 1, 20, wh[6])
        c.set(smid - 3, 19, pk[4])
        c.set(smid + 3, 19, pk[5])
        c.set(sx1 + 1, 15, wh[6])

    # 4. Projecting 3/4 Control Panel Deck (x1-1..x2+1, y=26..32, 7px deep!)
    dx1, dx2 = x1 - 1, x2 + 1
    _draw_top_plane(c, dx1, 26, dx2, 32, cw[0], cw[2], wh[4], wh[5], wh[6], cw[1])
    # Accent stripe under control deck lip
    c.hline(dx1 + 2, dx2 - 2, 27, accent_ramp[4])

    # 1P Joystick & 6-button arc (left side)
    j1x = dx1 + 5
    c.set(j1x, 29, kr[1])  # washer dust cover
    c.set(j1x, 28, stick1_col)  # ball-top
    c.set(j1x - 1, 28, wh[6])  # shine
    for bx_off in (3, 5, 7):
        if j1x + bx_off < smid + 1:
            c.set(j1x + bx_off, 28, btn1_ramp[4])
            c.set(j1x + bx_off, 29, btn1_ramp[3])

    # 2P Joystick & 6-button arc (right side)
    j2x = smid + 2
    c.set(j2x, 29, kr[1])
    c.set(j2x, 28, stick2_col)
    for bx_off in (3, 5, 7):
        if j2x + bx_off <= dx2 - 3:
            c.set(j2x + bx_off, 28, btn2_ramp[4])
            c.set(j2x + bx_off, 29, btn2_ramp[3])

    # Tiny yellow 1P / 2P start buttons along rear of deck
    c.set(dx1 + 4, 27, yl[5])
    c.set(smid + 1, 27, yl[5])

    # 5. Lower White-and-Accent Candy Cabinet Base & Coin Door (y=33..42)
    c.fill_rect(x1, 33, x2, 41, wh[4])
    c.vline(x1, 33, 42, cw[0])
    c.vline(x2, 33, 42, cw[0])
    c.vline(x1 + 1, 33, 41, wh[5])
    c.fill_rect(x2 - 3, 33, x2 - 1, 41, cw[3])
    # Top overhang cast shadow under projecting deck
    c.hline(x1 + 1, x2 - 1, 33, cw[2])

    # Classic Astro blue/accent geometric side stripes on lower front face
    c.fill_rect(x1 + 2, 34, x1 + 5, 40, accent_ramp[3])
    c.vline(x1 + 2, 34, 40, accent_ramp[4])
    c.fill_rect(x2 - 5, 34, x2 - 2, 40, accent_ramp[2])
    c.vline(x2 - 5, 34, 40, accent_ramp[3])

    # Central Steel 100-Yen Coin Door & Red Reject Slot
    cx1, cx2 = smid - 2, smid + 2
    c.fill_rect(cx1, 34, cx2, 40, st[3])
    c.stroke_rect(cx1, 34, cx2, 40, st[1])
    c.set(smid + 1, 35, rd[4])  # glowing 100-yen coin return button
    c.set(smid - 1, 38, kr[0])  # coin box lock

    # Dark steel kickplate base (y=42)
    c.hline(x1, x2, 42, kr[1])
    c.set(x1 + 2, 42, kr[2])
    c.set(x2 - 2, 42, kr[0])


# ==============================================================================
# 1. jp-j10-arcade-candy-cab (32x48, 2x3, Class A)
# 일본 캔디 캐비닛 아케이드 (Classic white-and-blue Japanese Astro-style sit-down
# arcade cabinet with glowing fighting-game screen, pink/green buttons and small stool. NO people!)
# ==============================================================================
def gen_arcade_candy_cab() -> None:
    c = Canvas(32, 48)
    pv = P["pavement"]
    bl = P["blue"]
    pk = P["pink"]
    gr = P["green"]

    # Ground contact shadow behind & beside cabinet (bottom-right bias)
    c.shadow_rect(4, 40, 29, 44, pv[0], pv[1])

    # Main Astro-style White & Blue Candy Cabinet (x=4..27, y=2..42)
    # 1P Pink balltop + Green buttons, 2P Green balltop + Pink buttons
    _draw_candy_cab_unit(
        c,
        x1=4,
        x2=27,
        accent_ramp=bl,
        screen_mode="fighter",
        stick1_col=pk[4],
        btn1_ramp=gr,
        stick2_col=gr[4],
        btn2_ramp=pk,
    )

    # Small Unmanned Round Blue Vinyl Arcade Stool in Front (cx=16, cy=39)
    _draw_arcade_stool(c, cx=16, cy=39, cushion_ramp=bl)

    c.save("jp-j10-arcade-candy-cab")


# ==============================================================================
# 2. jp-j10-arcade-cab-pair (64x48, 4x3, Class A)
# 오락실 대전 아케이드 2열 (Twin linked Japanese sit-down arcade cabinets side by side
# showing vibrant shoot-'em-up and fighting screens with joystick decks. NO people!)
# ==============================================================================
def gen_arcade_cab_pair() -> None:
    c = Canvas(64, 48)
    pv = P["pavement"]
    bl = P["blue"]
    tl = P["teal"]
    pk = P["pink"]
    rd = P["red"]
    yl = P["yellow"]
    gr = P["green"]
    kr = P["kuro"]
    nv = P["navy"]
    st = P["steel"]
    wh = P["white"]

    # Ground contact shadows under twin cabinets
    c.shadow_rect(3, 40, 62, 44, pv[0], pv[1])

    # Central Link Conduit Cable Box between the two cabinets (x=30..33, y=12..42)
    c.fill_rect(30, 14, 33, 42, kr[2])
    c.vline(31, 14, 41, st[3])
    c.hline(30, 33, 20, yl[4])
    c.hline(30, 33, 36, yl[4])

    # Left Cabinet (x=3..29): Blue/Cyan trim + Shoot-'Em-Up (STG) Screen
    _draw_candy_cab_unit(
        c,
        x1=3,
        x2=29,
        accent_ramp=bl,
        screen_mode="shmup",
        stick1_col=rd[4],
        btn1_ramp=yl,
        stick2_col=bl[4],
        btn2_ramp=tl,
    )

    # Right Cabinet (x=34..60): Pink/Crimson trim + Fighting VS Screen
    _draw_candy_cab_unit(
        c,
        x1=34,
        x2=60,
        accent_ramp=pk,
        screen_mode="versus",
        stick1_col=pk[4],
        btn1_ramp=pk,
        stick2_col=gr[4],
        btn2_ramp=gr,
    )

    # Overhead "VS LINK" Sign Bridge Connecting Both Cabinet Roofs (x=26..37, y=1..7)
    _draw_top_plane(c, 26, 1, 37, 4, kr[0], kr[2], st[3], st[4], st[6], kr[1])
    c.fill_rect(26, 5, 37, 8, nv[0])
    c.stroke_rect(26, 5, 37, 8, st[2])
    # Glowing "VS" pixel emblem
    c.set(28, 6, yl[5])
    c.set(29, 7, yl[5])
    c.set(30, 6, yl[5])
    c.hline(32, 34, 6, rd[4])
    c.hline(33, 35, 7, wh[6])

    # Two Unmanned Round Cushioned Arcade Stools in Front (Left Blue, Right Crimson)
    _draw_arcade_stool(c, cx=16, cy=39, cushion_ramp=bl)
    _draw_arcade_stool(c, cx=47, cy=39, cushion_ramp=rd)

    c.save("jp-j10-arcade-cab-pair")


# ==============================================================================
# 3. jp-j10-ufo-catcher-plush (48x48, 3x3, Class A)
# 인형뽑기 UFO 캐처 머신 (Bright pink-and-white Japanese claw crane machine with
# chrome gantry claw hovering over pastel plushies behind clear glass.)
# ==============================================================================
def gen_ufo_catcher_plush() -> None:
    c = Canvas(48, 48)
    pk = P["pink"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    yl = P["yellow"]
    tl = P["teal"]
    bl = P["blue"]
    rd = P["red"]
    or_ = P["orange"]
    st = P["steel"]
    gl = P["glass"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Soft ground contact shadow (bottom-right bias)
    c.shadow_rect(4, 42, 46, 46, pv[0], pv[1])

    # 1. Deep Class A Pink-and-White Roof Canopy (x=3..44, y=2..9, 8px total)
    _draw_top_plane(c, 3, 2, 44, 9, pk[1], pk[2], pk[3], pk[4], pk[5], pk[1])
    # Central glossy white skylight diffuser panel inlaid in top roof
    c.fill_rect(10, 3, 37, 6, wh[5])
    c.hline(10, 37, 3, wh[6])
    c.hline(10, 37, 6, pk[4])
    for sx in (15, 23, 31):
        c.vline(sx, 3, 6, pk[4])

    # 2. Bright Illuminated UFO Catcher Marquee Fascia (x=4..43, y=10..14)
    c.fill_rect(4, 10, 43, 14, pk[3])
    c.vline(4, 10, 14, pk[1])
    c.vline(43, 10, 14, pk[1])
    c.hline(5, 42, 10, pk[5])
    # Glowing yellow corner marquee lights
    for lx in (6, 8, 39, 41):
        c.fill_rect(lx, 11, lx + 1, 12, yl[5])
    # Central white pill badge with pixel "UFO" wing logo (x=12..35, y=10..13)
    c.fill_rect(13, 10, 34, 13, wh[6])
    c.stroke_rect(12, 10, 35, 13, pk[2])
    # Yellow star wings flanking "UFO"
    c.hline(14, 16, 11, yl[4])
    c.hline(31, 33, 11, yl[4])
    # Bold magenta pixel letters U - F - O
    # U (x=18..20)
    c.vline(18, 11, 12, pk[1])
    c.vline(20, 11, 12, pk[1])
    c.set(19, 12, pk[1])
    # F (x=22..24)
    c.vline(22, 11, 12, bl[3])
    c.hline(22, 24, 11, bl[3])
    c.set(23, 12, bl[3])
    # O (x=26..28)
    c.stroke_rect(26, 11, 28, 12, pk[1])
    c.hline(5, 42, 14, pk[1])

    # 3. Clear Glass Showcase Interior & Corner Pillars (x=4..43, y=15..30)
    # Warm pastel-lit backwall inside glass cabinet
    c.fill_rect(6, 15, 41, 28, cr[6])
    c.hline(6, 41, 15, wh[6])  # ceiling LED tube glow!
    # Soft pastel pink & cream striped back wallpaper
    for bx in range(7, 41, 4):
        c.vline(bx, 16, 26, pk[5])
    # Interior prize deck floor (y=27..30)
    c.fill_rect(6, 27, 41, 30, pk[4])
    c.hline(6, 41, 27, wh[5])

    # Left Prize Drop Chute Opening (x=7..13, y=26..30)
    c.fill_rect(7, 27, 13, 30, kr[1])
    c.stroke_rect(7, 26, 13, 30, st[4])
    c.hline(8, 12, 26, wh[6])

    # Cute Pastel Animal/Mascot Plushies Piled on Deck (NO humans!)
    # Back-row pastel cream & lavender plushies (y=21..26)
    c.fill_ellipse(18, 24, 3.2, 2.5, cr[4])
    c.set(17, 23, wh[6])
    c.fill_ellipse(36, 24, 3.0, 2.5, bl[4])
    c.set(35, 23, bl[5])

    # Plush 1: Round Pastel Pink Bunny Mascot (x=15..22, y=22..29)
    c.vline(17, 22, 24, pk[4])  # left bunny ear
    c.vline(20, 22, 24, pk[4])  # right bunny ear
    c.set(17, 23, wh[6])
    c.fill_ellipse(18.5, 27, 3.5, 2.6, pk[3])
    c.fill_ellipse(18.2, 26.8, 2.5, 2.0, pk[4])
    c.fill_rect(18, 27, 19, 28, wh[6])  # white tummy
    c.set(17, 26, kr[1])  # button eye
    c.set(20, 26, kr[1])  # button eye

    # Plush 2: Sunny Yellow Bear / Chick Plush directly beneath Claw! (x=23..30, y=24..30)
    c.set(24, 24, yl[4])  # left bear ear
    c.set(29, 24, yl[4])  # right bear ear
    c.fill_ellipse(26.5, 27.2, 3.5, 2.6, yl[3])
    c.fill_ellipse(26.2, 26.8, 2.6, 2.0, yl[5])
    c.set(25, 26, kr[1])
    c.set(28, 26, kr[1])
    c.hline(26, 27, 27, or_[4])  # cute orange snout/beak

    # Plush 3: Mint-Teal Chibi Cat / Slime Mascot Plush (x=31..39, y=24..30)
    c.set(32, 24, tl[4])  # cat ear
    c.set(37, 24, tl[4])  # cat ear
    c.fill_ellipse(34.8, 27.2, 3.4, 2.6, tl[3])
    c.fill_ellipse(34.5, 26.8, 2.5, 1.9, tl[5])
    c.set(33, 27, kr[1])
    c.set(36, 27, kr[1])
    c.set(34, 25, wh[6])  # top-left shine

    # Chrome X-Y Overhead Gantry Rail & Hovering UFO Saucer Claw (y=16..23)
    c.hline(6, 41, 16, st[3])
    c.hline(6, 41, 17, st[5])
    # Pink UFO saucer carriage centered at x=23..29, y=17..19
    c.fill_rect(23, 17, 29, 19, pk[3])
    c.hline(24, 28, 17, wh[6])
    c.set(24, 18, yl[5])
    c.set(26, 18, yl[5])
    c.set(28, 18, yl[5])
    # Steel cable & open 2-prong chrome claw hovering over yellow bear plush!
    c.vline(26, 20, 21, st[2])
    c.line(26, 21, 23, 22, st[5])
    c.line(23, 22, 24, 24, st[4])
    c.set(24, 24, rd[4])  # red rubber claw tip
    c.line(26, 21, 29, 22, st[5])
    c.line(29, 22, 28, 24, st[3])
    c.set(28, 24, rd[4])  # red rubber claw tip

    # Vertical White & Pink Glass Showcase Frame Pillars & Specular Glass Glints
    c.fill_rect(4, 15, 5, 30, wh[5])
    c.vline(4, 15, 30, pk[1])
    c.fill_rect(42, 15, 43, 30, cw[3])
    c.vline(43, 15, 30, pk[1])
    # Center thin glass divider mullion
    c.vline(23, 15, 30, gl[5])
    # Crisp diagonal clear-glass reflection streaks
    c.line(8, 18, 11, 21, wh[6])
    c.line(9, 21, 11, 23, gl[6])
    c.line(38, 17, 40, 19, wh[6])

    # 4. Projecting 3/4 Control Button Ledge (x=3..44, y=31..35, 5px deep)
    _draw_top_plane(c, 3, 31, 44, 35, pk[1], cw[2], wh[5], wh[6], wh[6], pk[2])
    # Left station Step 1 & Step 2 glowing buttons
    c.fill_rect(10, 32, 11, 33, yl[5])
    c.fill_rect(14, 32, 15, 33, pk[4])
    # Center digital credit LED ("100")
    c.fill_rect(22, 32, 25, 33, kr[1])
    c.set(23, 32, rd[4])
    c.set(24, 32, yl[5])
    # Right station Step 1 & Step 2 glowing buttons
    c.fill_rect(31, 32, 32, 33, yl[5])
    c.fill_rect(35, 32, 36, 33, pk[4])

    # 5. Lower Pink-and-White Cabinet Front Face, Coin Mech & Prize Door (x=4..43, y=36..44)
    c.fill_rect(4, 36, 43, 43, wh[5])
    c.vline(4, 36, 44, pk[1])
    c.vline(43, 36, 44, pk[1])
    c.fill_rect(40, 36, 42, 43, cw[3])
    # Decorative pastel pink side panels & central stripe
    c.fill_rect(5, 36, 16, 43, pk[4])
    c.fill_rect(31, 36, 42, 43, pk[3])
    c.hline(5, 42, 36, pk[2])  # shadow under ledge

    # Recessed Prize Retrieval Flap Door on Left (x=7..14, y=38..43)
    c.fill_rect(7, 38, 14, 43, kr[1])
    c.stroke_rect(7, 38, 14, 43, st[4])
    c.hline(8, 13, 39, st[5])  # push flap hinge bar

    # Central Chrome Coin Box & Pink Heart Decal (x=21..26, y=37..42)
    c.fill_rect(21, 37, 26, 42, st[4])
    c.stroke_rect(21, 37, 26, 42, st[1])
    c.set(24, 38, rd[4])  # coin return LED
    c.set(23, 40, kr[0])  # lock
    # Cute yellow/pink star accent on right door
    c.fill_rect(35, 39, 37, 41, wh[6])
    c.set(36, 40, yl[5])

    # Dark base trim & leveling caster feet (y=44..45)
    c.hline(4, 43, 44, kr[2])
    c.fill_rect(6, 44, 8, 45, kr[1])
    c.fill_rect(39, 44, 41, 45, kr[1])

    c.save("jp-j10-ufo-catcher-plush")


# ==============================================================================
# 4. jp-j10-ufo-catcher-fig (48x48, 3x3, Class A)
# 피규어 박스 크레인 게임기 (Blue-and-white Japanese arcade crane machine displaying
# boxed anime figures balanced on acrylic prize bars.)
# ==============================================================================
def gen_ufo_catcher_fig() -> None:
    c = Canvas(48, 48)
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    wh = P["white"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    rd = P["red"]
    pk = P["pink"]
    or_ = P["orange"]
    st = P["steel"]
    gl = P["glass"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(4, 42, 46, 46, pv[0], pv[1])

    # 1. Deep Class A Electric-Blue & White Roof Canopy (x=3..44, y=2..9, 8px total)
    _draw_top_plane(c, 3, 2, 44, 9, nv[0], bl[2], bl[3], bl[4], bl[5], nv[1])
    # Cool-white LED diffuser skylight panel on top roof
    c.fill_rect(9, 3, 38, 6, cw[5])
    c.hline(9, 38, 3, wh[6])
    c.stroke_rect(9, 3, 38, 6, bl[4])
    c.vline(23, 3, 6, bl[3])
    c.vline(24, 3, 6, bl[3])

    # 2. Sleek Blue-and-Cyan Marquee Fascia (x=4..43, y=10..14)
    c.fill_rect(4, 10, 43, 14, nv[2])
    c.vline(4, 10, 14, nv[0])
    c.vline(43, 10, 14, nv[0])
    c.hline(5, 42, 10, tl[4])
    # Glowing cyan LED strips flanking center badge
    c.hline(6, 12, 12, tl[5])
    c.hline(35, 41, 12, tl[5])
    # Center "PRIZE" illuminated badge (x=14..33, y=11..13)
    c.fill_rect(14, 11, 33, 13, bl[4])
    c.hline(14, 33, 11, wh[6])
    for px in (16, 19, 22, 25, 28, 31):
        c.vline(px, 11, 12, yl[5])
    c.hline(5, 42, 14, nv[0])

    # 3. Illuminated Glass Showcase with Acrylic Hashiwatashi Prize Bars (x=4..43, y=15..30)
    # Bright cool-cyan backlit display interior
    c.fill_rect(6, 15, 41, 29, cw[5])
    c.hline(6, 41, 15, wh[6])
    c.hline(6, 41, 16, gl[6])
    # Subtle modern blue grid lines on back display wall
    for gx in (12, 18, 24, 30, 36):
        c.vline(gx, 16, 25, cw[3])
    c.hline(6, 41, 21, cw[3])
    # Dark open prize drop pit floor below the bars! (y=28..30)
    c.fill_rect(6, 28, 41, 30, nv[1])
    c.hline(6, 41, 28, nv[2])

    # Back-Left Standing Promo Sample Figure Box on Acrylic Riser (x=7..14, y=18..26)
    c.fill_rect(7, 26, 14, 27, gl[6])  # clear acrylic shelf riser
    # 3/4 Collector Figure Box 1 (Navy & Gold Mecha/Hero Box)
    c.fill_rect(8, 18, 14, 19, yl[4])  # 2px mini box top face
    c.fill_rect(8, 20, 14, 25, nv[2])
    c.stroke_rect(8, 18, 14, 25, nv[0])
    c.fill_rect(9, 21, 12, 24, wh[6])  # blister window
    c.vline(10, 22, 24, bl[4])  # miniature figure silhouette inside window
    c.set(11, 22, yl[5])

    # Back-Right Standby Figure Box on Riser (x=34..40, y=18..25)
    c.fill_rect(34, 25, 40, 26, gl[6])
    c.fill_rect(34, 18, 40, 19, pk[4])  # mini box top
    c.fill_rect(34, 20, 40, 24, wh[5])
    c.stroke_rect(34, 18, 40, 24, pk[2])
    c.fill_rect(35, 21, 38, 23, pk[5])
    c.set(36, 22, tl[4])

    # Parallel Acrylic/Silicone "Hashiwatashi" (橋渡し) Prize Bars across Pit (y=25 & y=28)
    # Rear acrylic bar (y=25)
    c.hline(14, 34, 25, gl[5])
    c.set(14, 25, rd[4])  # red silicone grip ring
    c.set(24, 25, rd[4])
    c.set(34, 25, rd[4])

    # Balanced Boxed Anime Figure #1 (Crimson & White Collector Box, x=15..22, y=22..28)
    c.fill_rect(15, 22, 22, 23, rd[4])  # 3/4 top lid of figure box
    c.hline(16, 21, 23, wh[6])
    c.fill_rect(15, 24, 22, 28, wh[5])  # front face of box
    c.stroke_rect(15, 22, 22, 28, rd[1])
    c.fill_rect(16, 25, 19, 27, yl[5])  # gold window backing
    c.set(17, 26, rd[4])  # mini statuette color inside window
    c.vline(21, 24, 27, rd[3])  # spine art stripe

    # Balanced Target Boxed Figure #2 under Claw (Cyan/Teal & Gold Box, x=25..33, y=22..28)
    c.fill_rect(25, 22, 33, 23, tl[4])  # 3/4 top lid
    c.hline(26, 32, 23, wh[6])
    c.fill_rect(25, 24, 33, 28, nv[2])  # front face
    c.stroke_rect(25, 22, 33, 28, nv[0])
    c.fill_rect(26, 25, 30, 27, cw[5])  # clear blister window
    c.set(28, 26, pk[4])  # figure color accent inside window
    c.set(29, 25, yl[5])
    c.vline(32, 24, 27, yl[4])

    # Front acrylic prize bar running across front edge of balanced boxes (y=28..29)
    c.hline(13, 35, 29, wh[6])
    c.hline(13, 35, 28, gl[6])
    for rx in (13, 23, 35):
        c.set(rx, 28, rd[4])
        c.set(rx, 29, rd[3])

    # Chrome Gantry Rail & Precision Twin-Arm Figure Claw Hovering Over Box #2 (x=25..33, y=16..22)
    c.hline(6, 41, 16, st[3])
    c.hline(6, 41, 17, st[5])
    c.fill_rect(26, 17, 32, 19, bl[4])
    c.hline(27, 31, 17, wh[6])
    c.set(29, 18, tl[5])
    c.vline(29, 19, 20, st[3])
    # Precision metal arms with pink silicone tips
    c.line(29, 20, 25, 21, st[5])
    c.set(25, 22, pk[4])
    c.line(29, 20, 33, 21, st[5])
    c.set(33, 22, pk[4])

    # Side Pillars & Clear Glass Reflections
    c.fill_rect(4, 15, 5, 30, cw[5])
    c.vline(4, 15, 30, nv[0])
    c.fill_rect(42, 15, 43, 30, cw[3])
    c.vline(43, 15, 30, nv[0])
    c.line(9, 17, 12, 20, wh[6])
    c.line(38, 18, 40, 20, wh[6])

    # 4. Projecting 3/4 Blue-and-White Control Ledge (x=3..44, y=31..35)
    _draw_top_plane(c, 3, 31, 44, 35, nv[0], cw[2], cw[4], cw[5], wh[6], bl[1])
    c.hline(5, 42, 32, bl[4])
    # Illuminated cyan & yellow pushbuttons + IC card reader
    c.fill_rect(11, 32, 12, 33, tl[5])
    c.fill_rect(15, 32, 16, 33, yl[5])
    c.fill_rect(28, 32, 29, 33, tl[5])
    c.fill_rect(32, 32, 33, 33, yl[5])
    c.fill_rect(37, 32, 40, 33, nv[1])
    c.set(38, 32, tl[5])

    # 5. Lower Blue-and-White Cabinet Base & Wide Prize Retrieval Door (x=4..43, y=36..44)
    c.fill_rect(4, 36, 43, 43, cw[5])
    c.vline(4, 36, 44, nv[0])
    c.vline(43, 36, 44, nv[0])
    c.fill_rect(5, 36, 12, 43, bl[3])
    c.vline(12, 36, 43, tl[4])
    c.fill_rect(35, 36, 42, 43, bl[2])
    c.vline(35, 36, 43, tl[4])
    c.hline(5, 42, 36, bl[1])

    # Wide Central Prize Drop Retrieval Bay (x=15..32, y=38..43)
    c.fill_rect(15, 38, 32, 43, kr[1])
    c.stroke_rect(15, 38, 32, 43, st[4])
    c.hline(16, 31, 39, st[5])

    # Right Coin Mech (x=37..40, y=37..42)
    c.fill_rect(37, 37, 40, 42, st[4])
    c.stroke_rect(37, 37, 40, 42, nv[0])
    c.set(39, 38, rd[4])

    # Dark base feet (y=44..45)
    c.hline(4, 43, 44, kr[1])
    c.fill_rect(6, 44, 8, 45, nv[0])
    c.fill_rect(39, 44, 41, 45, nv[0])

    c.save("jp-j10-ufo-catcher-fig")


# ==============================================================================
# 5. jp-j10-rhythm-arcade-cab (48x48, 3x3, Class A)
# 리듬게임 발광 아케이드 기기 (Flashy neon-lit Japanese music rhythm game cabinet
# with sloped illuminated button/touch deck, top speakers and vibrant screen. NO people!)
# ==============================================================================
def gen_rhythm_arcade_cab() -> None:
    c = Canvas(48, 48)
    kr = P["kuro"]
    st = P["steel"]
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    pk = P["pink"]
    yl = P["yellow"]
    or_ = P["orange"]
    wh = P["white"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(5, 42, 45, 46, pv[0], pv[1])

    # 1. Deep Class A Overhead Speaker & Neon Light Canopy (x=4..43, y=2..9, 8px total)
    _draw_top_plane(c, 4, 2, 43, 9, kr[0], kr[2], kr[3], kr[4], st[5], kr[0])
    # Inlaid glowing cyan & magenta LED light bars on top canopy surface!
    c.hline(6, 21, 4, tl[5])
    c.hline(26, 41, 4, pk[5])
    c.hline(6, 41, 6, bl[4])
    c.hline(5, 42, 8, tl[5])  # bright neon front canopy bevel!

    # 2. Twin Overhead Concert Woofer Speaker Pods & Neon Equalizer Marquee (x=4..43, y=10..15)
    c.fill_rect(4, 10, 43, 15, kr[1])
    c.vline(4, 10, 15, kr[0])
    c.vline(43, 10, 15, kr[0])

    # Left speaker pod with glowing cyan LED ring (x=6..12, y=10..14)
    c.stroke_rect(6, 10, 12, 14, tl[4])
    c.set(6, 10, tl[5])
    c.fill_rect(7, 11, 11, 13, kr[0])
    c.set(9, 12, st[5])  # silver speaker dustcap

    # Right speaker pod with glowing magenta LED ring (x=35..41, y=10..14)
    c.stroke_rect(35, 10, 41, 14, pk[4])
    c.set(41, 10, pk[5])
    c.fill_rect(36, 11, 40, 13, kr[0])
    c.set(38, 12, st[5])

    # Center Illuminated Rhythm Game Logo & Equalizer Marquee (x=14..33, y=10..14)
    c.fill_rect(14, 10, 33, 14, nv[1])
    c.stroke_rect(14, 10, 33, 14, bl[4])
    # Mini neon spectrum analyzer bars across marquee!
    eq_cols = [pk[4], pk[5], yl[5], tl[5], bl[4], pk[5], yl[5], tl[5]]
    for idx, ex in enumerate(range(16, 32, 2)):
        col = eq_cols[idx % len(eq_cols)]
        h_top = 11 if idx % 2 == 0 else 12
        c.vline(ex, h_top, 13, col)
        c.set(ex, h_top, wh[6])

    # 3. Neon Side Wing Pillars & Vibrant Note-Highway Screen (x=5..42, y=16..28)
    c.fill_rect(5, 16, 42, 28, kr[1])
    c.vline(5, 16, 28, kr[0])
    c.vline(42, 16, 28, kr[0])

    # Left & Right segmented RGB Neon Wing Pillars (x=6..8 and x=39..41)
    wing_cols = [tl[5], tl[4], bl[4], pk[4], pk[5], yl[5]]
    for wy in range(17, 28, 2):
        wc = wing_cols[((wy - 17) // 2) % len(wing_cols)]
        c.hline(6, 8, wy, wc)
        c.hline(39, 41, wy, wc)

    # Central Rhythm Game Note-Highway Screen (x=10..37, y=16..28)
    c.stroke_rect(10, 16, 37, 28, st[2])
    c.fill_rect(11, 17, 36, 27, nv[0])
    # Top cyber horizon & score HUD
    c.hline(11, 36, 17, nv[2])
    c.hline(13, 18, 18, yl[5])  # "COMBO" bar
    c.hline(29, 34, 18, tl[5])  # Song gauge
    # Perspective Note Highway Lanes converging toward top!
    c.line(18, 19, 13, 27, bl[2])
    c.line(21, 19, 19, 27, bl[3])
    c.line(26, 19, 28, 27, bl[3])
    c.line(29, 19, 34, 27, bl[2])
    # Glowing Judgment Line near bottom of screen (y=26)
    c.hline(13, 34, 26, wh[6])
    c.hline(12, 35, 27, pk[4])
    # Cascading colorful rhythm note bars & hold streams!
    c.hline(16, 18, 24, pk[5])  # Lane 1 pink tap note
    c.vline(21, 20, 24, tl[4])  # Lane 2 cyan hold stream
    c.hline(20, 22, 24, wh[6])
    c.hline(24, 26, 22, yl[5])  # Lane 3 gold note
    c.hline(29, 31, 25, tl[5])  # Lane 4 cyan tap note
    # Hit burst sparkle on judgment line!
    c.set(17, 25, yl[5])
    c.set(17, 26, wh[6])
    c.set(30, 26, wh[6])

    # 4. Projecting Sloped Illuminated Button / Touch Slider Deck (x=3..44, y=29..36, 8px deep!)
    _draw_top_plane(c, 3, 29, 44, 36, kr[0], kr[1], kr[2], st[3], st[5], kr[0])
    # Neon wrist-rest edge glow along front lip (y=34)
    c.hline(4, 23, 34, tl[5])
    c.hline(24, 43, 34, pk[5])

    # Left Cyan & Right Magenta Rotary Analog Effect Knobs
    c.fill_rect(6, 30, 7, 31, tl[5])
    c.set(6, 30, wh[6])
    c.fill_rect(40, 30, 41, 31, pk[5])
    c.set(40, 30, wh[6])

    # Upper Row of 4 Illuminated Square Rhythm Buttons (y=30..31)
    for bx in (12, 18, 24, 30):
        c.fill_rect(bx, 30, bx + 3, 31, wh[6])
        c.hline(bx, bx + 3, 31, tl[4] if bx < 22 else pk[4])

    # Wide Illuminated Golden Touch Slider Bar across foreground of deck (x=10..37, y=32..33)
    c.fill_rect(10, 32, 37, 33, yl[5])
    for sx in range(13, 36, 4):
        c.vline(sx, 32, 33, or_[4])
    c.set(15, 32, wh[6])
    c.set(27, 32, wh[6])

    # IC Card Reader Pad on right of deck (x=35..38, y=30..31)
    c.fill_rect(35, 30, 38, 31, bl[4])
    c.set(36, 30, tl[5])

    # 5. Lower Subwoofer Base & Glowing Under-Glow Plinth (x=5..42, y=37..45)
    c.fill_rect(5, 37, 42, 44, kr[2])
    c.vline(5, 37, 45, kr[0])
    c.vline(42, 37, 45, kr[0])
    c.hline(6, 41, 37, kr[0])
    # Side metallic armor struts
    c.fill_rect(6, 38, 10, 43, st[2])
    c.vline(6, 38, 43, tl[4])
    c.fill_rect(37, 38, 41, 43, st[2])
    c.vline(41, 38, 43, pk[4])

    # Central Illuminated Hex Bass Woofer Grille (x=17..30, y=38..43)
    c.fill_rect(17, 38, 30, 43, kr[0])
    c.stroke_rect(17, 38, 30, 43, st[3])
    c.stroke_rect(19, 39, 28, 42, tl[4])
    c.hline(21, 26, 40, pk[5])
    c.hline(21, 26, 41, tl[5])

    # Coin Acceptor on right-center (x=32..35, y=38..42)
    c.fill_rect(32, 38, 35, 42, st[3])
    c.set(34, 39, yl[5])

    # Neon floor underglow strip at bottom plinth (y=44..45)
    c.hline(5, 42, 45, kr[0])
    c.hline(7, 23, 44, tl[4])
    c.hline(24, 40, 44, pk[4])

    c.save("jp-j10-rhythm-arcade-cab")


# ==============================================================================
# 6. jp-j10-taiko-arcade-cab (48x48, 3x3, Class A)
# 태고 리듬 북 아케이드 기기 (Cheerful red-and-yellow Japanese drum rhythm arcade
# machine featuring twin round white taiko drums and wooden bachi sticks. NO people!)
# ==============================================================================
def gen_taiko_arcade_cab() -> None:
    c = Canvas(48, 48)
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    wd = P["wood"]
    cd = P["cedar"]
    bl = P["blue"]
    tl = P["teal"]
    pk = P["pink"]
    kr = P["kuro"]
    st = P["steel"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(5, 42, 45, 46, pv[0], pv[1])

    # 1. Deep Class A Festival Red-and-Yellow Yagura Top Roof Box (x=4..43, y=2..9, 8px total)
    _draw_top_plane(c, 4, 2, 43, 9, rd[0], rd[2], rd[3], rd[4], yl[5], rd[1])
    # Golden yellow festival trim & warm cream lantern lightbox inlaid on roof
    c.stroke_rect(6, 3, 41, 6, yl[4])
    c.fill_rect(14, 4, 33, 6, cr[5])
    c.hline(15, 32, 4, wh[6])

    # 2. Festive Kohaku Red-White Bunting & Chochin Lantern Header (x=5..42, y=10..15)
    c.fill_rect(5, 10, 42, 15, cr[5])
    c.vline(5, 10, 15, rd[0])
    c.vline(42, 10, 15, rd[0])
    # Alternating red-and-white Matsuri bunting stripes along y=10..11
    for bx in range(6, 42, 3):
        is_red = ((bx - 6) // 3) % 2 == 0
        col = rd[4] if is_red else wh[6]
        c.fill_rect(bx, 10, min(41, bx + 2), 11, col)

    # Left & Right Miniature Red Festival Chochin Paper Lantern Emblems
    for lx in (7, 38):
        c.hline(lx, lx + 2, 12, kr[1])
        c.fill_rect(lx, 13, lx + 2, 14, rd[4])
        c.set(lx + 1, 13, yl[5])

    # Central Golden Matsuri Title Plaque (x=12..35, y=12..15)
    c.fill_rect(12, 12, 35, 15, yl[4])
    c.stroke_rect(12, 12, 35, 15, rd[2])
    c.fill_rect(14, 13, 33, 14, cr[6])
    # Bold crimson festive calligraphy strokes + central mini taiko icon
    c.fill_rect(22, 13, 25, 14, rd[4])
    c.set(23, 13, wh[6])
    for kx in (16, 19, 28, 31):
        c.vline(kx, 13, 14, rd[2])

    # 3. Cheerful Yellow/Red Frame & Widescreen Taiko Rhythm Monitor (x=5..42, y=16..27)
    c.fill_rect(5, 16, 42, 27, yl[4])
    c.vline(5, 16, 27, rd[0])
    c.vline(42, 16, 27, rd[0])
    c.vline(6, 16, 27, yl[5])
    c.vline(41, 16, 27, or_[3])

    # Screen bezel (x=8..39, y=16..27)
    c.fill_rect(8, 16, 39, 27, kr[1])
    # Vibrant Festival Taiko Screen (x=9..38, y=17..26)
    # Upper festival sky with tiny fireworks (y=17..21)
    c.fill_rect(9, 17, 38, 21, bl[3])
    c.hline(9, 38, 17, bl[2])
    # Firework bursts
    c.set(16, 18, yl[5])
    c.set(15, 19, pk[4])
    c.set(17, 19, yl[4])
    c.set(32, 18, tl[5])
    c.set(31, 19, yl[5])
    c.set(33, 19, or_[4])
    # Lower Horizontal Taiko Note Lane (y=22..26)
    c.fill_rect(9, 22, 38, 26, kr[2])
    c.hline(9, 38, 22, yl[4])
    c.hline(9, 38, 26, rd[3])
    # Target judgment circle on left (x=11..13, y=23..25)
    c.stroke_rect(11, 23, 13, 25, wh[5])
    # Scrolling "Don" (Red) and "Ka" (Blue) round drum notes with white rims!
    # Red Don note 1 (x=17..19)
    c.fill_rect(17, 23, 19, 25, wh[6])
    c.set(18, 24, rd[4])
    # Blue Ka note (x=23..25)
    c.fill_rect(23, 23, 25, 25, wh[6])
    c.set(24, 24, bl[4])
    # Big Red Don note (x=29..32)
    c.fill_rect(29, 23, 32, 25, rd[4])
    c.set(30, 23, wh[6])
    # Blue Ka note (x=35..36)
    c.fill_rect(35, 23, 36, 25, bl[4])

    # 4. Projecting Red-and-Yellow Drum Pedestal Stand & Lower Cabinet (x=3..44, y=28..44)
    _draw_top_plane(c, 3, 28, 44, 33, rd[0], rd[2], rd[3], rd[4], yl[5], rd[1])

    # Sturdy festival drum stand lower body (x=4..43, y=34..44)
    c.fill_rect(4, 34, 43, 43, rd[3])
    c.vline(4, 34, 44, rd[0])
    c.vline(43, 34, 44, rd[0])
    c.fill_rect(5, 34, 8, 43, yl[4])
    c.vline(5, 34, 43, yl[5])
    c.fill_rect(39, 34, 42, 43, yl[3])
    # Traditional warm wood decorative panel inset across front
    c.fill_rect(10, 37, 37, 43, wd[3])
    c.stroke_rect(10, 37, 37, 43, wd[1])

    # Central Steel 100-Yen Coin Box (x=21..26, y=38..43)
    c.fill_rect(21, 38, 26, 43, st[3])
    c.stroke_rect(21, 38, 26, 43, kr[0])
    c.set(24, 39, rd[4])
    c.set(23, 41, kr[0])
    c.hline(4, 43, 44, kr[1])

    # 5. Twin 3/4 Round White Taiko Drums Mounted on Pedestal!
    # Left 1P Drum (cx=14, cy=33, red-accented) & Right 2P Drum (cx=33, cy=33, blue-accented)
    for d_idx, (dcx, accent_col) in enumerate(((14, rd[4]), (33, bl[4]))):
        # Wooden barrel body underneath tilted drumhead (y=34..39)
        c.fill_ellipse(dcx, 35.5, 6.2, 3.8, wd[1])
        c.fill_ellipse(dcx, 35.0, 5.5, 3.2, cd[3])
        c.hline(dcx - 3, dcx + 3, 37, wd[4])
        # Black iron drum tacks (byo) along front rim of barrel
        for tx in (dcx - 4, dcx - 2, dcx, dcx + 2, dcx + 4):
            c.set(tx, 36, kr[0])

        # Tilted 3/4 Round White Taiko Drumhead Face (y=29..35, 7px tall ellipse!)
        c.fill_ellipse(dcx, 32.0, 6.2, 3.8, cw[1])  # outer rim border
        c.fill_ellipse(dcx, 32.0, 5.4, 3.1, cr[6])  # taut white skin
        c.fill_ellipse(dcx - 0.5, 31.6, 4.0, 2.2, wh[6])  # top-left bright skin highlight
        # Subtle 1P red / 2P blue player indicator badge at top of drum cradle
        c.hline(dcx - 1, dcx + 1, 28, accent_col)

    # 6. Twin Pairs of Wooden Bachi Drumsticks Holstered in Side Cradles!
    # Left 1P Red-tassel wooden bachi sticks (x=4..6, y=30..37)
    c.fill_rect(4, 33, 6, 37, kr[1])  # side holster cup
    c.vline(4, 29, 33, cd[6])  # stick 1
    c.set(4, 29, rd[4])  # grip tape
    c.vline(6, 30, 33, cd[5])  # stick 2
    c.set(6, 30, rd[4])

    # Right 2P Blue-tassel wooden bachi sticks (x=41..43, y=30..37)
    c.fill_rect(41, 33, 43, 37, kr[1])  # side holster cup
    c.vline(41, 30, 33, cd[5])  # stick 1
    c.set(41, 30, bl[4])
    c.vline(43, 29, 33, cd[6])  # stick 2
    c.set(43, 29, bl[4])

    c.save("jp-j10-taiko-arcade-cab")


# ==============================================================================
# 7. jp-j10-purikura-booth (64x48, 4x3, Class A)
# 스티커사진 프리쿠라 부스 (Unmanned pastel-pink illuminated Japanese purikura photo
# sticker booth with patterned entry curtain and heart-framed sample prints. NO people!)
# ==============================================================================
def gen_purikura_booth() -> None:
    c = Canvas(64, 48)
    pk = P["pink"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    yl = P["yellow"]
    tl = P["teal"]
    bl = P["blue"]
    rd = P["red"]
    st = P["steel"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(4, 42, 61, 46, pv[0], pv[1])

    # 1. Full-Width Deep Class A Purikura Roof Box (x=3..59, y=2..9, 8px total)
    _draw_top_plane(c, 3, 2, 59, 9, pk[1], cw[2], wh[5], wh[6], wh[6], pk[2])
    # Pastel pink roof perimeter band & top studio flash diffuser box
    c.stroke_rect(5, 3, 57, 6, pk[4])
    c.fill_rect(10, 4, 30, 5, pk[5])
    c.fill_rect(35, 4, 54, 5, cr[6])

    # 2. Illuminated Pastel Heart & Sparkle Marquee Header (x=4..58, y=10..15)
    c.fill_rect(4, 10, 58, 15, pk[4])
    c.vline(4, 10, 15, pk[1])
    c.vline(58, 10, 15, pk[1])
    c.hline(5, 57, 10, pk[5])
    c.hline(5, 57, 15, pk[2])

    # Left & Right glowing pixel heart emblems on marquee
    for hx in (8, 52):
        c.set(hx, 11, rd[4])
        c.set(hx + 2, 11, rd[4])
        c.hline(hx, hx + 2, 12, rd[4])
        c.set(hx + 1, 13, rd[4])
    # Twinkling yellow sparkles
    c.set(14, 12, yl[5])
    c.set(48, 12, yl[5])

    # White Ribbon Title Pill reading "PURI" (x=18..44, y=11..14)
    c.fill_rect(18, 11, 44, 14, wh[6])
    c.hline(18, 44, 14, pk[5])
    # Crisp pixel "P U R I" letters in berry-pink & sky-blue
    # P (x=22..24)
    c.vline(22, 11, 13, pk[1])
    c.hline(22, 24, 11, pk[1])
    c.hline(22, 24, 12, pk[1])
    # U (x=27..29)
    c.vline(27, 11, 13, bl[4])
    c.vline(29, 11, 13, bl[4])
    c.set(28, 13, bl[4])
    # R (x=32..34)
    c.vline(32, 11, 13, pk[1])
    c.hline(32, 34, 11, pk[1])
    c.set(33, 12, pk[1])
    c.set(34, 13, pk[1])
    # I (x=37)
    c.vline(37, 11, 13, tl[4])
    # Mini yellow crown accent at x=40..42
    c.hline(40, 42, 13, yl[4])
    c.set(40, 12, yl[5])
    c.set(42, 12, yl[5])

    # 3. LEFT HALF: Unmanned Photo Booth Enclosure & Patterned Privacy Curtain (x=4..32, y=16..44)
    # Booth outer white/pink vertical pillars
    c.fill_rect(4, 16, 6, 44, wh[5])
    c.vline(4, 16, 44, pk[1])
    c.vline(5, 16, 43, wh[6])
    c.fill_rect(31, 16, 33, 44, wh[5])
    c.vline(32, 16, 43, cw[3])

    # Dark unmanned studio floor strip peeking below curtain (y=42..44)
    c.fill_rect(7, 41, 30, 44, kr[1])
    c.hline(7, 30, 44, st[2])  # threshold step bar

    # Chrome Curtain Rod at y=16
    c.hline(7, 30, 16, st[5])
    c.hline(7, 30, 17, st[2])

    # Pleated Pastel-Pink & Rose Patterned Entry Curtain (x=7..30, y=17..41) — CLOSED, NO PEOPLE!
    pleat_tones = [pk[4], pk[5], pk[4], pk[3], pk[2], pk[3]]
    for x in range(7, 31):
        tone = pleat_tones[(x - 7) % len(pleat_tones)]
        # Slight scalloped drape hem at bottom
        hem_y = 41 if ((x - 7) % 4 in (1, 2)) else 40
        c.vline(x, 17, hem_y, tone)
        c.set(x, hem_y, cr[6])  # cream lace trim along curtain hem!
        # Curtain ring eyelet at y=17
        if (x - 7) % 3 == 0:
            c.set(x, 17, st[6])

    # Cute Repeating Star, Heart & Polka-Dot Pattern Printed on Curtain!
    for py in (20, 26, 32, 37):
        for px in (9, 15, 21, 27):
            offset_x = px + (2 if (py // 6) % 2 == 1 else 0)
            if offset_x <= 29:
                if (px + py) % 2 == 0:
                    c.set(offset_x, py, yl[5])  # tiny yellow star dot
                    c.set(offset_x, py + 1, wh[6])
                else:
                    c.hline(offset_x - 1, offset_x, py, wh[6])  # tiny white heart/bow
                    c.set(offset_x, py + 1, pk[5])

    # 4. RIGHT HALF: Heart-Framed Sample Sticker Board & Doodle Touch Kiosk (x=33..58, y=16..44)
    c.fill_rect(33, 16, 58, 44, wh[5])
    c.vline(58, 16, 44, pk[1])
    c.fill_rect(56, 16, 57, 43, pk[4])

    # Upper Illuminated Heart-Framed Sample Prints Display Board (x=35..55, y=17..28)
    # NOTE: Zero human portraits! Pure cute kawaii heart frames, ribbons, stars & mascot icons!
    c.fill_rect(35, 17, 55, 28, cr[6])
    c.stroke_rect(35, 17, 55, 28, pk[3])
    c.hline(36, 54, 18, wh[6])

    # Sample Card 1: Big Pink Heart Frame with Golden Star Emblem (x=37..44, y=19..26)
    c.fill_rect(37, 19, 44, 26, wh[6])
    c.stroke_rect(37, 19, 44, 26, pk[4])
    # Pixel heart inside sample card 1
    c.hline(39, 40, 21, rd[4])
    c.hline(41, 42, 21, rd[4])
    c.hline(38, 43, 22, pk[4])
    c.hline(39, 42, 23, pk[4])
    c.hline(40, 41, 24, rd[4])
    c.set(40, 22, yl[5])  # sparkle inside heart

    # Sample Card 2: Sky-Blue & Mint Pastel Sticker Grid (x=46..53, y=19..26)
    c.fill_rect(46, 19, 53, 26, tl[5])
    c.stroke_rect(46, 19, 53, 26, bl[4])
    # 4 mini pastel deco sticker squares (ribbon, star, heart, crown — NO faces!)
    c.fill_rect(47, 20, 49, 22, wh[6])
    c.set(48, 21, pk[4])
    c.fill_rect(50, 20, 52, 22, yl[5])
    c.set(51, 21, rd[4])
    c.fill_rect(47, 23, 49, 25, pk[5])
    c.set(48, 24, yl[5])
    c.fill_rect(50, 23, 52, 25, wh[6])
    c.set(51, 24, bl[4])

    # Projecting 3/4 Rakugaki Touch-Screen Doodle Ledge (x=33..59, y=29..34, 6px deep)
    _draw_top_plane(c, 33, 29, 59, 34, pk[1], pk[2], pk[4], pk[5], wh[6], pk[2])
    # Dual Glowing Touch Tablets inlaid in sloped counter!
    c.fill_rect(36, 30, 43, 32, tl[5])
    c.hline(37, 42, 31, wh[6])
    c.fill_rect(47, 30, 54, 32, tl[5])
    c.hline(48, 53, 31, pk[5])
    # Tethered Pink & Blue Stylus Pens in Holders
    c.vline(45, 29, 31, pk[2])
    c.vline(56, 29, 31, bl[4])

    # Lower Kiosk Body: Coin Mech & Glowing Photo Sticker Output Slot (x=34..58, y=35..44)
    c.fill_rect(34, 35, 57, 43, pk[4])
    c.hline(34, 57, 35, pk[2])
    c.fill_rect(36, 36, 55, 42, wh[5])

    # 100-Yen Coin Acceptor on left of kiosk (x=37..40, y=37..41)
    c.fill_rect(37, 37, 40, 41, st[4])
    c.stroke_rect(37, 37, 40, 41, st[1])
    c.set(39, 38, rd[4])

    # Illuminated Sticker Print Dispensing Tray with Fresh Sticker Sheet Peeking Out! (x=44..53, y=37..41)
    c.hline(45, 52, 37, yl[5])  # glowing "PRINT" indicator bar
    c.fill_rect(44, 38, 53, 41, kr[1])
    c.stroke_rect(44, 38, 53, 41, st[3])
    # Tiny glossy white & pink sticker sheet dispensed in tray!
    c.fill_rect(47, 39, 50, 41, wh[6])
    c.set(48, 40, pk[4])
    c.set(49, 40, tl[4])

    c.hline(33, 58, 44, pk[1])

    c.save("jp-j10-purikura-booth")


# ==============================================================================
# 8. jp-j10-medal-coin-changer (32x48, 2x3, Class A)
# 오락실 100엔 동전 교환기 (Slim metallic blue-and-yellow arcade 1000-yen bill-to-
# 100-yen coin changer machine with glowing indicator panel.)
# ==============================================================================
def gen_medal_coin_changer() -> None:
    c = Canvas(32, 48)
    bl = P["blue"]
    nv = P["navy"]
    yl = P["yellow"]
    or_ = P["orange"]
    tl = P["teal"]
    gr = P["green"]
    rd = P["red"]
    st = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(5, 42, 29, 46, pv[0], pv[1])

    # 1. Deep Class A Metallic Blue Top Box Plane (x=6..25, y=2..8, 7px total)
    _draw_top_plane(c, 6, 2, 25, 8, nv[0], bl[2], bl[3], bl[4], bl[5], nv[1])
    # Top status beacon lamp on right corner of roof (x=21..23, y=2..4)
    c.fill_rect(21, 2, 23, 4, gr[4])
    c.set(22, 2, wh[6])

    # 2. Bright Arcade Yellow Illuminated Header Panel (x=6..25, y=9..15)
    c.fill_rect(6, 9, 25, 15, bl[3])
    c.vline(6, 9, 42, nv[0])
    c.vline(25, 9, 42, nv[0])
    c.fill_rect(7, 9, 24, 14, yl[5])
    c.stroke_rect(7, 9, 24, 14, or_[3])
    c.hline(8, 23, 10, wh[6])
    # Bold crimson/navy "100¥" pixel emblem on yellow header
    # "1" (x=10)
    c.vline(10, 11, 13, rd[2])
    # "0" (x=12..14)
    c.stroke_rect(12, 11, 14, 13, rd[2])
    # "0" (x=16..18)
    c.stroke_rect(16, 11, 18, 13, rd[2])
    # Coin circle icon (x=20..22)
    c.fill_rect(20, 11, 22, 13, or_[4])
    c.set(21, 12, wh[6])

    # 3. Recessed Brushed Stainless-Steel Operations Faceplate (x=6..25, y=16..32)
    c.fill_rect(6, 16, 25, 32, bl[3])
    c.vline(7, 16, 42, bl[4])
    c.vline(24, 16, 42, bl[2])

    c.fill_rect(8, 16, 23, 31, st[5])
    c.stroke_rect(8, 16, 23, 31, st[2])
    c.hline(9, 22, 17, wh[6])

    # Glowing Digital LED Indicator Screen (x=9..22, y=18..22)
    c.fill_rect(9, 18, 22, 22, kr[0])
    # Glowing cyan "1000" -> yellow "100" status pixels + green OK lamp
    c.hline(10, 14, 19, tl[5])
    c.set(16, 20, yl[5])
    c.hline(18, 21, 19, yl[5])
    c.set(11, 21, gr[5])  # "IN SERVICE" green LED
    c.set(13, 21, gr[4])
    c.set(20, 21, rd[4])

    # 1000-Yen Banknote Insertion Slot with Green LED Guide Arrows (x=9..16, y=24..27)
    c.fill_rect(9, 24, 16, 27, st[2])
    c.hline(10, 15, 24, gr[5])  # glowing bill entry guide strip
    c.hline(10, 15, 26, kr[0])  # dark bill throat

    # 500-Yen Coin Insert Slot & Chrome Return Lever (x=18..22, y=24..27)
    c.fill_rect(18, 24, 22, 27, st[3])
    c.vline(19, 25, 26, kr[0])  # vertical coin slot
    c.set(21, 25, wh[6])  # chrome return lever
    c.set(21, 26, rd[4])

    # Yellow Downward Arrow Strip Pointing to Coin Cup (x=10..21, y=29..30)
    c.hline(10, 21, 29, yl[4])
    c.hline(14, 17, 30, or_[4])

    # 4. Recessed Heavy Coin Catch Tray & Lower Metallic Blue Vault (x=6..25, y=33..45)
    c.fill_rect(6, 33, 25, 42, bl[3])
    c.vline(7, 33, 42, bl[4])
    c.vline(24, 33, 42, bl[1])

    # Deep Coin Dispensing Cup (x=9..22, y=33..37)
    c.fill_rect(9, 33, 22, 37, kr[1])
    c.stroke_rect(9, 33, 22, 37, st[2])
    c.hline(10, 21, 36, st[5])  # gleaming stainless basin floor
    # Glinting 100-yen silver coins dispensed in the cup!
    c.set(13, 35, wh[6])
    c.set(15, 35, cw[5])
    c.set(17, 35, wh[6])

    # Locked Lower Vault Panel with Yellow Arcade Stripe (y=38..42)
    c.hline(8, 23, 39, yl[5])
    c.hline(8, 23, 40, yl[4])
    c.set(21, 41, st[5])  # security key cylinder
    c.set(21, 41, kr[0])
    c.set(20, 41, st[6])

    # Heavy Wider Dark-Steel Floor Stabilizer Base Plate (x=4..27, y=43..45)
    c.fill_rect(4, 43, 27, 45, kr[2])
    c.stroke_rect(4, 43, 27, 45, kr[0])
    c.hline(5, 26, 43, st[4])

    c.save("jp-j10-medal-coin-changer")


# ==============================================================================
# 9. jp-j10-racing-sit-cab (48x48, 3x3, Class A)
# 레이싱 시트 아케이드 기기 (Red-and-black sit-down arcade racing simulator cabinet
# with steering wheel, gear shifter, bucket seat and glowing track screen. NO people!)
# ==============================================================================
def gen_racing_sit_cab() -> None:
    c = Canvas(48, 48)
    rd = P["red"]
    kr = P["kuro"]
    st = P["steel"]
    yl = P["yellow"]
    or_ = P["orange"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    gr = P["green"]
    wh = P["white"]
    pv = P["pavement"]

    # Ground contact shadow under full simulator sled & monitor tower
    c.shadow_rect(6, 38, 44, 46, pv[0], pv[1])

    # 1. Deep Class A Red-and-Carbon Overhead Roll-Cage Marquee Canopy (x=5..42, y=2..9, 8px total)
    _draw_top_plane(c, 5, 2, 42, 9, rd[0], rd[2], rd[3], rd[4], rd[5], rd[1])
    # Twin black carbon racing stripes & chrome roll-bar accents across roof!
    c.fill_rect(17, 3, 21, 7, kr[2])
    c.fill_rect(26, 3, 30, 7, kr[2])
    c.vline(17, 3, 6, kr[3])
    c.vline(26, 3, 6, kr[3])

    # 2. Checkered Flag Racing Header & "GT" Marquee (x=6..41, y=10..13)
    c.fill_rect(6, 10, 41, 13, kr[1])
    c.vline(6, 10, 13, kr[0])
    c.vline(41, 10, 13, kr[0])
    # Left & Right black-and-white checkered racing flag pattern
    for cy in (10, 11, 12):
        for cx in list(range(7, 15)) + list(range(33, 41)):
            col = wh[6] if (cx + cy) % 2 == 0 else kr[1]
            c.set(cx, cy, col)
    # Center glowing red/gold "GT" badge (x=16..31, y=10..12)
    c.fill_rect(16, 10, 31, 12, rd[3])
    c.stroke_rect(16, 10, 31, 12, yl[4])
    c.hline(20, 22, 11, wh[6])
    c.hline(25, 27, 11, yl[5])

    # 3. Widescreen Glowing 1st-Person Race Track Monitor (x=6..41, y=14..24)
    c.fill_rect(6, 14, 41, 24, kr[1])
    c.vline(6, 14, 24, rd[1])
    c.vline(7, 14, 24, rd[4])
    c.vline(40, 14, 24, rd[3])
    c.vline(41, 14, 24, rd[0])

    # Track Screen (x=9..38, y=14..23)
    # Twilight Tokyo highway sky & glowing skyline (y=14..17)
    c.fill_rect(9, 14, 38, 17, nv[2])
    c.hline(9, 38, 17, bl[4])
    # Distant city skyline blocks & lights
    for sx in (11, 15, 29, 34):
        c.fill_rect(sx, 15, sx + 2, 17, nv[0])
        c.set(sx + 1, 16, yl[5])
    # Grass / trackside shoulders (y=18..23)
    c.fill_rect(9, 18, 38, 23, gr[2])
    # Perspective Tarmac Race Track Trapezoid widening toward bottom!
    for ty in range(18, 24):
        half_w = 3 + (ty - 18) * 2
        rx1, rx2 = 24 - half_w, 23 + half_w
        c.hline(rx1, rx2, ty, kr[2])
        # Red-and-white racing rumble curbs!
        curb_col = rd[4] if ty % 2 == 0 else wh[6]
        c.set(rx1, ty, curb_col)
        c.set(rx2, ty, curb_col)
        # Center dashed white lane line
        if ty % 2 == 1:
            c.hline(23, 24, ty, wh[6])
    # Glowing cyan/yellow digital speedometer HUD in bottom-right of screen
    c.fill_rect(33, 15, 37, 16, tl[5])
    c.set(10, 14, wh[6])  # screen glint

    # 4. Sculpted Red-and-Black Racing Dashboard, Steering Wheel & 6-Speed Gear Shifter (y=25..33)
    # 3/4 Dashboard Cowl Top Plane (x=6..41, y=25..29)
    _draw_top_plane(c, 6, 25, 41, 29, kr[0], kr[1], kr[2], kr[3], st[4], kr[0])
    # Sporty red front fender cheeks flanking dashboard
    c.fill_rect(7, 26, 11, 32, rd[4])
    c.vline(7, 26, 32, rd[5])
    c.fill_rect(36, 26, 40, 32, rd[3])

    # Dashboard instrument panel & Start/View arcade buttons (x=12..35, y=29..32)
    c.fill_rect(12, 29, 35, 32, kr[1])
    c.set(13, 28, yl[5])  # View Change button
    c.set(15, 28, gr[4])  # Start button
    c.hline(19, 25, 27, rd[4])  # glowing tachometer rev-counter bar!

    # Sport Racing Steering Wheel (cx=22, cy=29, r=3.5) — 100% visible above seat!
    c.fill_ellipse(22, 29.5, 4.0, 3.2, kr[0])
    c.fill_ellipse(22, 29.5, 2.5, 1.8, st[4])  # brushed silver 3-spoke hub
    c.set(22, 29, rd[4])  # center horn badge
    c.hline(21, 23, 26, rd[4])  # red 12-o'clock rally center stripe on wheel rim!
    c.set(19, 28, kr[4])  # left grip leather highlight
    c.set(25, 28, kr[3])

    # Dedicated Side Gear Shifter Console Pod on Right (x=31..38, y=27..34)
    c.fill_rect(31, 28, 37, 33, kr[2])
    c.stroke_rect(31, 28, 37, 33, st[3])
    c.fill_rect(32, 29, 36, 32, st[4])  # brushed aluminum H-gate plate
    c.vline(34, 27, 30, st[6])  # chrome shifter shaft
    c.fill_rect(33, 26, 35, 27, rd[4])  # glossy red ball shift knob!
    c.set(33, 26, wh[6])  # specular dot on shift knob

    # 5. Cockpit Steel Floor Pan, Pedals & Unmanned Red/Black Bucket Seat (y=33..45)
    # Cockpit base sled platform (x=6..41, y=33..44)
    c.fill_rect(6, 33, 41, 44, kr[1])
    c.vline(6, 33, 44, kr[0])
    c.vline(41, 33, 44, kr[0])
    # Red side floor sills along sled rails
    c.fill_rect(7, 33, 9, 43, rd[3])
    c.vline(7, 33, 43, rd[4])
    c.fill_rect(38, 33, 40, 43, rd[2])
    # Brushed Aluminum Gas / Brake / Clutch Pedals visible in footwell (y=33..34)!
    c.vline(19, 33, 34, st[5])
    c.vline(22, 33, 34, st[5])
    c.vline(25, 33, 34, st[6])

    # Sculpted Red-and-Black Racing Bucket Seat on Rear Sled (x=14..30, y=35..45) — NO PEOPLE!
    # Positioned on rear sled so screen (y=14..23), wheel (y=26..32) & shifter (x=31..37) stay 100% clear!
    # 3/4 Contoured Top Headrest & Shoulder Bolster Cap (y=35..38, 4px thick!)
    c.fill_rect(15, 35, 29, 38, rd[4])
    c.stroke_rect(15, 35, 29, 38, rd[0])
    c.hline(16, 28, 36, rd[5])  # top-left bolster highlight
    c.fill_rect(19, 35, 25, 38, kr[2])  # black Alcantara center headrest pad
    c.hline(20, 24, 36, kr[4])

    # Flared Red Side Shoulder Wings & Ribbed Carbon-Black Rear Shell (x=14..30, y=38..44)
    c.fill_rect(14, 38, 17, 43, rd[3])
    c.vline(14, 38, 43, rd[0])
    c.vline(15, 38, 42, rd[4])
    c.fill_rect(27, 38, 30, 43, rd[2])
    c.vline(30, 38, 43, rd[0])

    # Center carbon-black bucket backrest shell (x=18..26, y=39..44)
    c.fill_rect(18, 39, 26, 44, kr[2])
    # Twin racing harness pass-through slots at y=39
    c.fill_rect(19, 39, 20, 40, st[4])
    c.fill_rect(24, 39, 25, 40, st[4])
    # Vertical red center racing stripe on seat shell
    c.vline(22, 40, 43, rd[4])

    # Heavy steel seat slider rails at bottom (y=44..45)
    c.hline(7, 40, 44, kr[0])
    c.fill_rect(16, 44, 18, 45, st[3])
    c.fill_rect(26, 44, 28, 45, st[3])

    c.save("jp-j10-racing-sit-cab")


# ==============================================================================
# 10. jp-j10-arcade-neon-sign (48x32, 3x2, Class A)
# 게임센터 네온 간판 (Vivid electric-blue and magenta Akiba game-center wall
# signboard reading 'GAME' with glowing pixel stars and arrow.)
# ==============================================================================
def gen_arcade_neon_sign() -> None:
    c = Canvas(48, 32)
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    pk = P["pink"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    wh = P["white"]
    st = P["steel"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Subtle bottom-right wall/ground projection shadow behind heavy sign housing
    c.shadow_rect(4, 27, 46, 30, pv[0], pv[1])

    # 1. Deep Class A Metal Neon Sign Cabinet Top Plane (x=2..45, y=2..8, 7px total)
    _draw_top_plane(c, 2, 2, 45, 8, nv[0], st[2], st[3], st[4], st[5], nv[0])
    # Heavy steel wall-mounting brackets & transformer conduit caps on top surface
    for bx in (8, 23, 38):
        c.fill_rect(bx, 3, bx + 2, 5, kr[2])
        c.set(bx + 1, 3, st[6])
    # Electric-blue neon top rim glow along front bevel (y=7)
    c.hline(4, 43, 7, tl[5])

    # 2. Vivid Electric-Blue & Magenta Double-Tube Neon Signboard Face (x=2..45, y=9..28)
    c.fill_rect(2, 9, 45, 28, nv[0])
    # Outer dark steel bezel outline
    c.stroke_rect(2, 9, 45, 28, kr[0])

    # Outer Electric-Blue / Cyan Neon Tube Border (x=3..44, y=9..27)
    c.stroke_rect(3, 9, 44, 27, bl[4])
    c.hline(5, 42, 9, tl[5])
    c.hline(5, 42, 27, bl[5])
    c.vline(3, 11, 25, tl[5])
    c.vline(44, 11, 25, bl[5])
    # Hot white corner electrodes
    for cx, cy in ((4, 10), (43, 10), (4, 26), (43, 26)):
        c.set(cx, cy, wh[6])

    # Inner Magenta-Pink Neon Frame (x=5..42, y=11..25)
    c.stroke_rect(5, 11, 42, 25, pk[3])
    c.hline(7, 40, 11, pk[4])
    # Deep midnight indigo sign face interior with subtle horizontal scan ribs
    c.fill_rect(6, 12, 41, 24, nv[0])
    for ry in range(13, 25, 2):
        c.hline(6, 41, ry, nv[1])

    # 3. Sparkling Golden Pixel Stars Flanking 'GAME'
    # Left glowing 4-point star (cx=8, cy=16)
    c.set(8, 16, wh[6])
    c.set(8, 15, yl[5])
    c.set(8, 17, yl[5])
    c.set(7, 16, yl[5])
    c.set(9, 16, yl[5])
    c.set(7, 13, pk[5])  # tiny sparkle dot

    # Right glowing 4-point star (cx=39, cy=15)
    c.set(39, 15, wh[6])
    c.set(39, 14, yl[5])
    c.set(39, 16, yl[5])
    c.set(38, 15, yl[5])
    c.set(40, 15, yl[5])
    c.set(40, 18, tl[5])

    # 4. Bold Glowing Neon Pixel Lettering: 'G A M E' (y=13..19, 100% legible at 1x!)
    # Helper to draw each letter with magenta/blue neon aura + hot yellow/white tube core
    glyphs = {
        "G": [
            " ####",
            "#    ",
            "# ###",
            "#   #",
            " ####",
        ],
        "A": [
            " ### ",
            "#   #",
            "#####",
            "#   #",
            "#   #",
        ],
        "M": [
            "#   #",
            "## ##",
            "# # #",
            "#   #",
            "#   #",
        ],
        "E": [
            "#####",
            "#    ",
            "#### ",
            "#    ",
            "#####",
        ],
    }
    letter_positions = [("G", 12), ("A", 18), ("M", 24), ("E", 30)]
    # Pass 1: 1px neon drop-glow in vibrant magenta/blue
    for ch, lx in letter_positions:
        rows = glyphs[ch]
        for dy, row_str in enumerate(rows):
            for dx, cell in enumerate(row_str):
                if cell == "#":
                    c.set(lx + dx + 1, 13 + dy + 1, pk[2])
                    c.set(lx + dx, 13 + dy + 1, bl[3])

    # Pass 2: Bright glowing neon letter strokes (top hot white/cyan -> golden yellow)
    for ch, lx in letter_positions:
        rows = glyphs[ch]
        for dy, row_str in enumerate(rows):
            for dx, cell in enumerate(row_str):
                if cell == "#":
                    if dy == 0:
                        col = wh[6]
                    elif dy in (1, 2):
                        col = yl[5]
                    else:
                        col = tl[5]
                    c.set(lx + dx, 13 + dy, col)

    # 5. Glowing Magenta & Golden Chasing Neon Arrow Bar Below 'GAME' (x=10..38, y=20..24)
    # Chasing chevrons ">>" on left (x=11..18)
    for cx in (11, 15):
        c.set(cx, 21, pk[4])
        c.set(cx + 1, 22, pk[5])
        c.set(cx, 23, pk[4])
    # Illuminated neon arrow shaft & bold right-pointing arrow head (x=19..37, y=20..24)
    c.hline(19, 34, 21, pk[4])
    c.hline(19, 36, 22, wh[6])
    c.hline(19, 34, 23, pk[5])
    # Arrowhead tip pointing right (x=33..37, y=20..24)
    c.set(33, 20, yl[5])
    c.hline(34, 35, 21, yl[5])
    c.hline(35, 37, 22, yl[5])
    c.set(37, 22, wh[6])
    c.hline(34, 35, 23, yl[5])
    c.set(33, 24, yl[5])

    c.save("jp-j10-arcade-neon-sign")


ITEMS = [
    ("jp-j10-arcade-candy-cab", 2, 3, "A"),
    ("jp-j10-arcade-cab-pair", 4, 3, "A"),
    ("jp-j10-ufo-catcher-plush", 3, 3, "A"),
    ("jp-j10-ufo-catcher-fig", 3, 3, "A"),
    ("jp-j10-rhythm-arcade-cab", 3, 3, "A"),
    ("jp-j10-taiko-arcade-cab", 3, 3, "A"),
    ("jp-j10-purikura-booth", 4, 3, "A"),
    ("jp-j10-medal-coin-changer", 2, 3, "A"),
    ("jp-j10-racing-sit-cab", 3, 3, "A"),
    ("jp-j10-arcade-neon-sign", 3, 2, "A"),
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
        "J10 Akihabara Game Center, Arcade Cabinets, Rhythm & UFO Catchers - Batch j10_b02 (4x QA + 1x | fable-city.json)",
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

        short_label = name.replace("jp-j10-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_arcade_candy_cab()
    gen_arcade_cab_pair()
    gen_ufo_catcher_plush()
    gen_ufo_catcher_fig()
    gen_rhythm_arcade_cab()
    gen_taiko_arcade_cab()
    gen_purikura_booth()
    gen_medal_coin_changer()
    gen_racing_sit_cab()
    gen_arcade_neon_sign()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
