#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J07 Tatami, Kominka & Japanese Garden — Batch j07_b08
(다다미·창고(쿠라)·마당 생활 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people (cute sleeping Shiba Inu dog in doghouse-shiba allowed)
  - Authentic 3/4 top-down orthographic RPG perspective (top surface + front face + contact shadow;
    stepping-slab-ent & tatami-mat-spare are flat walkable ground decals)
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


# ==============================================================================
# 1. jp-j07-kura-door-heavy (48x48, 3x3, Class A)
# Heavy fireproof Japanese kura storehouse thick black-plastered double vault
# doors set in white stucco surround with ornate iron hinges and brass lock bar.
# ==============================================================================
def gen_kura_door_heavy() -> None:
    c = Canvas(48, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    ib = P["ibushi"]
    stl = P["steel"]
    kw = P["kawara"]
    st = P["stone"]
    yl = P["yellow"]
    og = P["orange"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # 1. Opaque ground contact shadow under thick kura wall & threshold (y=44..47)
    c.fill_rect(4, 45, 44, 46, asph[0])
    c.hline(3, 45, 45, pv[0])
    c.hline(5, 43, 47, pv[0])

    # 2. Class A Deep 3/4 Top Wall & Kawara-Coping Cornice (y=2..9, 7px horizontal top!)
    # Strictly vertical left/right sides (x=3..44 for eaves/cap, x=4..43 for wall body)
    c.hline(3, 44, 2, kw[1])  # back top edge
    for y in range(3, 8):
        for x in range(3, 45):
            if x == 3:
                col = kw[2]
            elif x == 44:
                col = kw[0]
            else:
                # Subtle kawara coping tile ribs every 4px across the 3/4 top cap
                rib = ((x - 4) % 4 == 0)
                if y == 3:
                    col = kw[6] if not rib else kw[4]
                elif y in (4, 5):
                    col = kw[5] if (x < 30 and not rib) else (kw[3] if rib else kw[4])
                else:
                    col = kw[4] if not rib else kw[2]
            c.set(x, y, col)
    # Crisp 1px front lip of top cornice (y=8) + dark under-eave cast shadow (y=9..10)
    c.hline(3, 44, 8, kw[6])
    c.hline(32, 44, 8, kw[5])
    c.set(3, 8, kw[3])
    c.set(44, 8, kw[0])
    c.hline(3, 44, 9, kw[0])

    # 3. Thick White Shikkui Plaster Surround Wall (白漆喰壁, x=4..43, y=10..42)
    for y in range(10, 43):
        for x in range(4, 44):
            if x == 4:
                col = cw[1]
            elif x == 43:
                col = wh[0]
            elif y == 10:
                col = wh[2]  # cast shadow directly below cornice
            elif y == 11:
                col = wh[4]
            else:
                # Clean hand-troweled white shikkui plaster with soft top-left warmth
                if x < 14 and y < 28:
                    col = wh[6] if (x + y * 3) % 11 != 0 else wh[5]
                elif x > 36 or y > 38:
                    col = wh[4] if (x * 2 + y) % 9 != 0 else cw[3]
                else:
                    col = wh[5] if (x + y * 2) % 13 != 0 else wh[6]
            c.set(x, y, col)

    # Traditional Kura Lower Namako-kabe / Granite Plinth Base Flanking the Vault (y=37..43)
    for side_x1, side_x2 in ((4, 9), (38, 43)):
        c.hline(side_x1, side_x2, 37, st[4])
        for y in range(38, 44):
            for x in range(side_x1, side_x2 + 1):
                if x in (4, 43) or y == 43:
                    col = st[0]
                elif x in (9, 38):
                    col = st[1]
                else:
                    col = st[4] if (x < 24 and y < 41) else st[3]
                c.set(x, y, col)

    # 4. Deep Stepped Kakego-Nuri Fireproof Plaster Vault Portal (掛子塗り段差枠, x=9..38, y=12..42)
    # Outer plaster reveal border (x=9..38, y=12..42) showing 3px thick vault depth!
    c.hline(9, 38, 12, cw[0])
    c.hline(10, 37, 13, cw[1])
    c.hline(11, 36, 14, wh[1])
    for y in range(13, 43):
        # Left stepped jamb (receives angled light on inner right-facing reveal? Top-left light puts left jamb in shadow!)
        c.set(9, y, cw[1])
        c.set(10, y, cw[2])
        c.set(11, y, wh[2])
        # Right stepped jamb (catches top-left light on its left-facing reveal!)
        c.set(36, y, wh[5])
        c.set(37, y, wh[6] if y < 34 else wh[4])
        c.set(38, y, wh[1])

    # 5. Twin Heavy Black-Plastered & Ironclad Kura Vault Doors (黒漆喰土戸, x=12..35, y=15..41)
    # Left leaf: x=12..23 | Right leaf: x=24..35
    for leaf_idx, (lx1, lx2) in enumerate(((12, 23), (24, 35))):
        for y in range(15, 42):
            for x in range(lx1, lx2 + 1):
                if y == 15 or y == 41 or x in (lx1, lx2):
                    # Forged dark-iron perimeter frame around each vault leaf
                    if x == lx1 and y < 38:
                        col = kr[3] if leaf_idx == 0 else kr[2]
                    elif y == 15:
                        col = kr[3]
                    else:
                        col = kr[0]
                else:
                    # Polished mirror-like kuro-shikkui (black lime plaster) door surface
                    sheen = (x - lx1) + (y - 15) * 0.42
                    if 2.0 <= sheen <= 5.2 and y < 34:
                        col = kr[4] if sheen < 3.6 else kr[3]
                    elif sheen < 2.0:
                        col = kr[2]
                    elif x >= lx2 - 2 or y >= 38:
                        col = kr[0]
                    else:
                        col = kr[1] if (x + y) % 7 != 0 else kr[2]
                c.set(x, y, col)

        # Iron corner brackets & perimeter silver rivets on each vault leaf
        for ry in range(17, 40, 4):
            c.set(lx1 + 1, ry, stl[4])
            c.set(lx2 - 1, ry, stl[3])

    # Deep central vertical door-meeting astragal overlap (定規縁, x=23..24, y=15..41)
    c.vline(23, 15, 41, kr[0])
    c.vline(24, 15, 41, kr[3])
    c.vline(24, 35, 41, kr[2])

    # 6. Four Heavy Ornate Forged-Iron Strap Hinges (八双金具, y=19..21 and y=34..36)
    for hy in (19, 34):
        # Left strap hinge (x=11..21) ending in traditional foliate diamond tip
        c.fill_rect(11, hy, 20, hy + 2, stl[1])
        c.hline(11, 19, hy, stl[3])
        c.set(21, hy + 1, stl[3])  # spearhead finial tip
        c.set(20, hy + 1, stl[4])
        for rx in (13, 16, 19):
            c.set(rx, hy + 1, stl[5])  # bright iron rivet bosses
        # Heavy hinge pintle knuckle at jamb (x=11..12)
        c.vline(11, hy - 1, hy + 3, kr[0])
        c.vline(12, hy - 1, hy + 3, stl[4])

        # Right strap hinge (x=26..36)
        c.fill_rect(27, hy, 36, hy + 2, stl[1])
        c.hline(28, 36, hy, stl[3])
        c.set(26, hy + 1, stl[3])  # spearhead finial tip
        c.set(27, hy + 1, stl[4])
        for rx in (28, 31, 34):
            c.set(rx, hy + 1, stl[5])
        c.vline(36, hy - 1, hy + 3, kr[0])
        c.vline(35, hy - 1, hy + 3, stl[4])

    # Decorative circular brass/iron family crest bosses (乳金具) on upper panels (y=24)
    for cx_b in (18, 29):
        c.fill_rect(cx_b - 1, 24, cx_b + 1, 26, kr[0])
        c.set(cx_b, 24, stl[5])
        c.set(cx_b - 1, 25, stl[4])
        c.set(cx_b, 25, yl[4])

    # 7. Gleaming Heavy Brass Locking Bar (かんぬき) & Antique Kura Padlock (蔵錠, y=27..32)
    # Horizontal brass locking bar spanning across central seam (x=16..31, y=27..28)
    c.hline(16, 31, 29, kr[0])  # bar drop shadow
    c.hline(16, 31, 27, yl[4])  # sunlit brass top edge
    c.hline(17, 25, 27, yl[5])  # specular brass highlight
    c.hline(16, 31, 28, og[3])  # warm shaded brass underside
    # Iron U-brackets holding the brass bar at x=18 and x=29
    for bx in (18, 29):
        c.vline(bx, 26, 29, stl[4])
        c.set(bx, 29, kr[0])
    # Heavy traditional Japanese brass kura padlock hanging at center (x=22..25, y=28..32)
    c.fill_rect(22, 29, 25, 32, yl[2])
    c.hline(22, 25, 29, yl[5])
    c.set(22, 30, yl[4])
    c.set(23, 30, yl[4])
    c.set(24, 31, kr[0])  # tiny keyhole on brass lock!
    c.hline(22, 25, 32, yl[0])

    # 8. Dressed Granite Stone Threshold Step (敷居石, x=8..39, y=42..45)
    # 2px 3/4 horizontal granite step top (y=42..43) + 2px front stone riser (y=44..45)
    c.hline(8, 39, 42, st[6])
    c.hline(28, 39, 42, st[5])
    c.hline(8, 39, 43, st[4])
    c.set(8, 42, st[2])
    c.set(39, 42, st[1])
    for x in range(8, 40):
        if x in (8, 39):
            c.set(x, 44, st[0])
            c.set(x, 45, st[0])
        else:
            c.set(x, 44, st[3] if x < 26 else st[2])
            c.set(x, 45, st[0])

    c.save("jp-j07-kura-door-heavy")


# ==============================================================================
# 2. jp-j07-rain-barrel-wood (32x32, 2x2, Class B)
# Weathered cedar stave rainwater barrel bound with iron hoops sitting below a
# downspout with clear water sheen and wooden ladle.
# ==============================================================================
def gen_rain_barrel_wood() -> None:
    c = Canvas(32, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    kr = P["kuro"]
    stl = P["steel"]
    tl = P["teal"]
    gl = P["glass"]
    wh = P["white"]
    cr = P["cream"]
    ms = P["moss"]
    ch = P["cha"]
    md = P["midori"]
    st = P["stone"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # 1. Ground contact shadow & damp stone chocks under barrel (y=26..30)
    c.shadow_oval(15.5, 28.0, 11.2, 3.0, asph[0], pv[0])

    # Two flat river-stone support pads peeking under front-left and front-right base
    for sx1, sx2 in ((6, 10), (19, 23)):
        c.hline(sx1, sx2, 27, st[4])
        c.hline(sx1, sx2, 28, st[2])
        c.hline(sx1, sx2, 29, st[0])

    # 2. Barrel cylindrical stave body (cx=15.0, top ellipse cy=10.5, rx=9.5, ry=4.6 -> 9px tall ellipse!)
    cx, top_cy, rx, ry = 15.0, 10.5, 9.5, 4.6
    bot_cy = 25.0

    # Stave x boundaries along cylinder height (slight barrel bilge in middle!)
    for y in range(11, 29):
        t = (y - 11) / 16.0
        bilge = 0.7 * math.sin(min(t, 1.0) * math.pi)
        cur_rx = rx + bilge
        for x in range(4, 27):
            dx = (x - cx) / cur_rx
            if abs(dx) > 1.0:
                continue
            # Bottom elliptical curve check
            bot_y_at_x = bot_cy + 3.2 * math.sqrt(max(0.0, 1.0 - dx * dx))
            if y > int(round(bot_y_at_x)):
                continue
            is_bot_edge = (y == int(round(bot_y_at_x)))
            is_side_edge = (abs(dx) > 0.90)

            # Vertical cedar stave plank seams every 3px
            stave_idx = (x - 5) // 3
            is_seam = ((x - 5) % 3 == 0)

            if is_bot_edge or (is_side_edge and dx > 0):
                col = dw[0]
            elif is_side_edge and dx < 0:
                col = dw[1]
            elif is_seam:
                col = dw[2] if dx < 0.2 else dw[1]
            else:
                # Cylindrical top-left lighting across weathered cedar staves + subtle lower damp moss patina!
                near_bottom = (y >= int(round(bot_y_at_x)) - 2)
                if near_bottom and ((x + y) % 3 == 0) and abs(dx) < 0.75:
                    col = ms[2] if dx < 0.1 else ms[1]
                elif dx < -0.35:
                    col = cd[3] if (stave_idx % 2 == 0) else wd[4]
                elif dx < 0.12:
                    col = cd[5] if (y < 21 and stave_idx % 2 == 0) else cd[4]
                elif dx < 0.52:
                    col = cd[3] if (stave_idx % 2 == 0) else wd[3]
                else:
                    col = wd[2] if dx < 0.78 else dw[2]
            c.set(x, y, col)

    # 3. Two Curved Forged-Iron Barrel Hoops (鉄タガ) following 3/4 elliptical curvature!
    for hoop_base_y in (15.5, 22.2):
        for x in range(5, 26):
            dx = (x - cx) / (rx + 0.6)
            if abs(dx) > 0.98:
                continue
            hy = int(round(hoop_base_y + 2.7 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            if abs(dx) > 0.90:
                c.set(x, hy, kr[0])
                c.set(x, hy + 1, kr[0])
            else:
                top_col = stl[4] if dx < -0.05 else (kr[3] if dx < 0.45 else kr[1])
                bot_col = kr[1] if dx < 0.2 else kr[0]
                if x in (11, 18):  # forged iron hoop rivet dots
                    top_col = stl[5] if dx < 0.3 else stl[3]
                c.set(x, hy, top_col)
                c.set(x, hy + 1, bot_col)

    # 4. Wide 3/4 Elliptical Cedar Stave Rim & Crystal Rainwater Interior (cy=10.5, rx=9.5, ry=4.6 -> y=6..15!)
    for y in range(5, 17):
        for x in range(4, 27):
            dx = (x - cx) / rx
            dy = (y - top_cy) / ry
            d2 = dx * dx + dy * dy
            if d2 > 1.06:
                continue
            # Outer wooden stave rim thickness
            in_dx = (x - cx) / (rx - 1.5)
            in_dy = (y - (top_cy + 0.20)) / (ry - 1.15)
            in_d2 = in_dx * in_dx + in_dy * in_dy

            if in_d2 > 1.0:
                # Crisp uninterrupted 3/4 elliptical cedar rim ring!
                if d2 > 0.86 and (y < top_cy - 1 or abs(dx) > 0.86):
                    col = dw[1] if x < cx else dw[0]
                elif y >= top_cy + 2.0:
                    col = cd[6] if x < cx + 1 else cd[4]  # sunlit front wooden rim lip!
                else:
                    col = cd[4] if x < cx else wd[3]
                c.set(x, y, col)
            else:
                # Rich deep rainwater interior contrasting cleanly against warm cedar rim!
                if y <= 7:
                    col = dw[1]  # wet inner stave wall above waterline
                else:
                    r_dist = math.hypot((x - 18.5) * 0.80, (y - 10.8) * 1.45)
                    if 1.8 <= r_dist <= 2.45:
                        col = gl[6]  # crisp inner droplet ripple ring
                    elif 3.6 <= r_dist <= 4.15:
                        col = gl[4]  # outer ripple ring
                    elif r_dist < 0.95:
                        col = wh[6]  # bright droplet splash core
                    elif y < 10 or x < 11:
                        col = tl[1]
                    else:
                        col = tl[2] if (x + y) % 3 != 0 else gl[3]
                c.set(x, y, col)

    # Crisp dark separation line directly beneath front rim lip so 3/4 rim thickness pops
    for x in range(6, 25):
        dx = (x - cx) / rx
        if abs(dx) <= 0.95:
            rim_bot_y = int(round(top_cy + ry * math.sqrt(max(0.0, 1.0 - dx * dx))))
            c.set(x, rim_bot_y + 1, dw[1] if x < cx else dw[0])

    # 5. Weathered Copper/Patina Eave Downspout Pipe Entering Upper-Right (雨樋, x=19..27, y=1..9)
    for y in range(1, 6):
        c.set(23, y, ch[1])
        c.set(24, y, ch[5])
        c.set(25, y, md[4] if y % 2 == 0 else ch[3])
        c.set(26, y, ch[1])
    c.hline(23, 26, 3, ch[6])
    c.set(26, 3, ch[2])
    c.line(24, 5, 20, 7, ch[5])
    c.line(25, 6, 21, 8, ch[3])
    c.line(23, 5, 19, 7, ch[1])
    c.set(19, 7, kr[0])
    c.set(20, 8, ch[1])
    c.set(19, 9, wh[6])  # falling water droplet

    # 6. Hinoki Wooden Water Ladle (柄杓 / hishaku) resting cleanly across upper-left rim
    # leaving the front curved barrel rim 100% unobstructed!
    # Handle extending out to upper-left (x=3..11, y=7..9) + small round hinoki cup at (11..14, 8..11)
    c.line(3, 7, 11, 9, cr[6])
    c.line(3, 8, 11, 10, cd[3])
    c.set(2, 7, dw[1])
    c.fill_rect(11, 8, 14, 11, cd[4])
    c.hline(11, 14, 8, cr[6])   # sunlit ladle cup rim
    c.hline(12, 13, 9, gl[5])   # water inside ladle cup
    c.hline(11, 14, 11, dw[1])  # cup base shadow in water
    c.set(14, 9, dw[1])
    c.set(14, 10, dw[1])

    c.save("jp-j07-rain-barrel-wood")


# ==============================================================================
# 3. jp-j07-firewood-shed-sm (48x32, 3x2, Class B)
# Compact timber firewood shelter with slanted corrugated/wood shingle roof
# packed full of neatly stacked split oak firewood logs and chopping block.
# ==============================================================================
def gen_firewood_shed_sm() -> None:
    c = Canvas(48, 32)
    wd = P["wood"]
    dw = P["darkwood"]
    cd = P["cedar"]
    cr = P["cream"]
    sw = P["straw"]
    ib = P["ibushi"]
    stl = P["steel"]
    kr = P["kuro"]
    st = P["stone"]
    ms = P["moss"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # 1. Ground contact shadows for shed (left/center) & chopping block (right)
    c.fill_rect(4, 27, 34, 29, asph[0])
    c.hline(3, 35, 28, pv[0])
    c.hline(5, 34, 30, pv[0])
    c.shadow_oval(40.0, 28.0, 5.8, 2.2, asph[0], pv[0])

    # 2. Shed stone corner footing blocks (束石, x=4..7 and x=30..33, y=26..28)
    for fx1, fx2 in ((4, 7), (30, 33)):
        c.hline(fx1, fx2, 26, st[5])
        c.hline(fx1, fx2, 27, st[3])
        c.hline(fx1, fx2, 28, st[0])

    # Raised timber floor sill keeping firewood dry (x=5..32, y=25..26)
    c.hline(5, 32, 25, wd[4])
    c.hline(5, 32, 26, dw[1])

    # Dark recessed interior cavity behind stacked firewood (x=6..31, y=10..24)
    c.fill_rect(6, 10, 31, 24, dw[1])

    # 3. Densely Stacked Split Oak Firewood Logs (薪, x=7..30, y=11..24)
    # Tightly packed staggered brick-bond courses of half-round & wedge split oak logs
    # with warm heartwood end-grains and brown bark rinds (no starry dark crosses!)
    def draw_split_log(lx: int, ly: int, w_log: int, tone: int) -> None:
        end_hi = cr[5] if tone == 0 else (cd[6] if tone == 1 else sw[5])
        end_mid = cd[5] if tone == 0 else (cd[4] if tone == 1 else sw[4])
        end_sh = cd[3] if tone != 2 else sw[2]
        bark = wd[2] if tone == 0 else dw[2]
        # 2px tall heartwood face + 1px dark bark/crevice cap
        c.hline(lx, lx + w_log - 1, ly, bark)
        for dx_l in range(w_log):
            px_l = lx + dx_l
            if dx_l == w_log - 1:
                c.set(px_l, ly + 1, end_sh)
                c.set(px_l, ly + 2, dw[1])
            elif dx_l == 0:
                c.set(px_l, ly + 1, end_hi)
                c.set(px_l, ly + 2, end_mid)
            else:
                c.set(px_l, ly + 1, end_hi if dx_l == 1 else end_mid)
                c.set(px_l, ly + 2, end_mid)

    rows_spec = [
        (22, [(7, 4, 0), (11, 3, 1), (14, 4, 2), (18, 3, 0), (21, 4, 1), (25, 3, 0), (28, 3, 2)]),
        (19, [(7, 3, 1), (10, 4, 0), (14, 3, 2), (17, 4, 1), (21, 3, 0), (24, 4, 2), (28, 3, 1)]),
        (16, [(7, 4, 2), (11, 3, 0), (14, 4, 1), (18, 4, 0), (22, 3, 2), (25, 3, 1), (28, 3, 0)]),
        (13, [(7, 3, 0), (10, 4, 2), (14, 3, 1), (17, 4, 0), (21, 4, 1), (25, 3, 2), (28, 3, 0)]),
    ]
    for ry, logs in rows_spec:
        for lx, lw_i, tn in logs:
            draw_split_log(lx, ry, lw_i, tn)

    # Shadow directly under roof eave across top firewood row (y=11..12)
    for x in range(7, 31):
        if c.get(x, 12)[3] == 255:
            c.set(x, 11, dw[0])

    # 4. Sturdy Timber Corner Posts & Center Brace (x=5..6, x=31..32, y=10..26)
    for px in (5, 31):
        for y in range(10, 27):
            c.set(px, y, cd[4] if y > 11 else dw[1])
            c.set(px + 1, y, wd[2] if px == 5 else dw[1])
        c.vline(px - 1 if px == 5 else px + 2, 10, 26, dw[0])

    # 5. Deep 3/4 Slanted Weathered Cedar-Shingle / Corrugated Roof (x=3..34, y=2..10, 8px deep!)
    c.hline(3, 34, 2, dw[1])  # upper ridge back edge
    for y in range(3, 9):
        for x in range(3, 35):
            if x == 3:
                col = wd[2]
            elif x == 34:
                col = dw[0]
            else:
                # Weathered corrugated/wood-shingle vertical ribs every 3px + horizontal shingle lap at y=6
                rib_phase = (x - 4) % 3
                if y == 6:
                    # Horizontal overlapping shingle course shadow step!
                    col = dw[2] if rib_phase == 2 else wd[2]
                elif rib_phase == 0:
                    col = cd[5] if (y < 6 and x < 25) else cd[4]
                elif rib_phase == 1:
                    col = ib[5] if (y < 6 and x < 22 and (x // 3) % 2 == 0) else wd[4]
                else:
                    col = wd[2] if y < 7 else dw[2]
            c.set(x, y, col)
    # Moss tuft settled naturally on weathered roof upper-left corner!
    for mx, my in ((5, 4), (6, 4), (5, 5), (7, 5)):
        c.set(mx, my, ms[3] if my == 5 else ms[4])
    # Crisp 1px front roof eave fascia board (y=9) + dark underside shadow line (y=10)
    c.hline(3, 34, 9, cd[5])
    c.hline(24, 34, 9, cd[3])
    c.set(3, 9, wd[2])
    c.set(34, 9, dw[0])
    c.hline(4, 33, 10, dw[0])

    # 6. Rustic Oak Chopping Block Stump (薪割り台, cx=40, top cy=19, y=17..28) + Splitting Hatchet!
    # Cylindrical rough-bark oak stump body (x=36..44, y=19..28)
    for y in range(19, 29):
        for x in range(36, 45):
            dx = (x - 40.0) / 4.4
            if abs(dx) > 1.0:
                continue
            bot_y = int(round(26.8 + 1.5 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            if y > bot_y:
                continue
            if y == bot_y or dx > 0.78:
                col = dw[0]
            elif dx < -0.75:
                col = dw[1]
            elif (x + y * 2) % 4 == 0:
                col = dw[2]  # vertical bark fissure
            else:
                col = wd[4] if dx < -0.1 else (wd[3] if dx < 0.4 else dw[3])
            c.set(x, y, col)

    # 3/4 Elliptical growth-ring pale wood top of chopping block (cx=40.0, cy=19.0, rx=4.4, ry=2.2 -> 5px tall!)
    for y in range(17, 22):
        for x in range(36, 45):
            dx = (x - 40.0) / 4.4
            dy = (y - 19.0) / 2.2
            d2 = dx * dx + dy * dy
            if d2 <= 1.05:
                if d2 > 0.78:
                    col = dw[2] if y < 19 else cd[3]
                elif 0.25 <= d2 <= 0.48:
                    col = cd[4]  # concentric growth ring!
                else:
                    col = cr[5] if x <= 40 else cr[4]
                c.set(x, y, col)

    # Forged Japanese splitting hatchet (手斧) bitten cleanly into top of chopping block!
    # Dark steel axe head embedded at (39..41, 15..18) + angled oak handle rising to (45, 11)
    c.fill_rect(39, 15, 41, 18, kr[1])
    c.vline(39, 15, 18, stl[4])  # gleaming steel cheek
    c.set(38, 17, stl[5])        # sharp bevel edge bitten into wood
    c.line(41, 15, 45, 11, cd[5])
    c.line(41, 16, 45, 12, wd[3])
    c.set(45, 11, cr[5])

    # Two freshly split firewood pieces resting on the ground beside the chopping block (x=34..37, y=26..29)
    c.hline(34, 36, 27, cr[5])
    c.hline(34, 36, 28, wd[2])
    c.set(37, 28, cd[5])
    c.set(37, 29, dw[1])

    c.save("jp-j07-firewood-shed-sm")


# ==============================================================================
# 4. jp-j07-doghouse-shiba (32x32, 2x2, Class B)
# Cozy pitched-roof wooden garden doghouse with red collar tag, steel food bowl,
# and an adorable tan-and-cream Shiba Inu curled up napping in front.
# ==============================================================================
def gen_doghouse_shiba() -> None:
    c = Canvas(32, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    bk = P["brick"]
    rd = P["red"]
    og = P["orange"]
    yl = P["yellow"]
    cr = P["cream"]
    wh = P["white"]
    stl = P["steel"]
    kr = P["kuro"]
    sw = P["straw"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # 1. Ground contact shadows for doghouse, napping Shiba & food bowl
    c.fill_rect(3, 22, 23, 25, asph[0])
    c.shadow_oval(16.0, 27.5, 8.2, 3.0, asph[0], pv[0])
    c.shadow_oval(26.0, 24.5, 4.0, 1.8, asph[0], pv[0])

    # 2. Wooden Doghouse Body (x=4..22, y=9..23) — strictly vertical edges (orthographic 3/4!)
    # Raised darkwood base runners keeping floor dry (y=22..23)
    c.hline(4, 22, 22, wd[2])
    c.hline(4, 22, 23, dw[0])

    # Warm cedar horizontal clapboard front wall (x=4..22, y=10..21)
    for y in range(10, 22):
        for x in range(4, 23):
            if x == 4:
                col = wd[1]
            elif x == 22:
                col = dw[0]
            elif y == 10:
                col = wd[1]  # deep eave shadow under overhanging roof!
            elif y % 3 == 0:
                col = wd[2]  # horizontal plank seam
            else:
                col = cd[5] if (x < 16 and y < 18) else cd[4]
            c.set(x, y, col)
    # Corner trim posts (x=5, x=21)
    c.vline(5, 11, 21, cd[6])
    c.vline(21, 11, 21, wd[3])

    # Cozy Arched Doghouse Doorway (x=9..17, y=13..22)
    for y in range(13, 23):
        for x in range(9, 18):
            if y == 13 and x in (9, 17):
                continue
            if y == 14 and x in (9, 17):
                c.set(x, y, wd[1])
                continue
            # Door arch wooden trim vs cozy dark interior with warm straw bedding
            is_arch_trim = (
                (y == 13 and 10 <= x <= 16)
                or (x in (9, 17) and y >= 15)
                or (y == 14 and x in (10, 16))
            )
            if is_arch_trim:
                c.set(x, y, wd[2] if x < 14 else dw[1])
            elif y >= 20:
                # Warm golden straw/cushion peeking inside doorway!
                c.set(x, y, sw[3] if (x + y) % 2 == 0 else sw[2])
            else:
                c.set(x, y, dw[0] if y < 17 else dw[1])

    # 3. Deep 3/4 Pitched Red-Shingle Doghouse Roof (x=2..24, y=2..10, 7px deep top slope + front gable peak!)
    # Main 3/4 rectangular pitched roof plane (x=2..24, y=2..8)
    c.hline(3, 23, 2, bk[1])  # roof ridge top outline
    c.hline(3, 20, 3, bk[6])  # sunlit ridge cap!
    c.hline(21, 23, 3, bk[4])
    for y in range(4, 9):
        for x in range(2, 25):
            if x == 2:
                col = bk[2]
            elif x == 24:
                col = bk[0]
            elif y == 6:
                col = bk[2]  # shingle course overlap line
            else:
                shingle_sep = ((x - 3 + (y // 3)) % 4 == 0)
                if shingle_sep:
                    col = bk[2]
                else:
                    col = bk[5] if (x < 16 and y < 7) else (bk[4] if x < 20 else bk[3])
            c.set(x, y, col)

    # Cute centered front gable trim pediment & cream wooden bargeboard fascia (y=7..9)
    c.hline(2, 24, 9, cr[5])  # crisp cream front eave trim
    c.hline(19, 24, 9, cr[3])
    c.set(2, 9, wd[2])
    c.set(24, 9, dw[0])
    # Mini peaked pediment accent centered above doorway (x=10..16, y=7..9)
    c.hline(12, 14, 7, cr[6])
    c.hline(11, 15, 8, cr[5])
    c.hline(12, 14, 8, cd[5])

    # Mini Red-Lacquer Collar Plaque / Nameplate hung cleanly over the arch (x=11..15, y=10..11)
    c.fill_rect(11, 10, 15, 11, rd[4])
    c.hline(12, 14, 10, cr[6])  # clean white painted name stroke (no twin eye dots!)
    # Tiny golden collar tag bell hanging at right corner of doorway (x=18, y=11..12)
    c.set(18, 11, rd[4])
    c.set(18, 12, yl[5])

    # 4. Stainless-Steel Dog Food Bowl on Right (x=23..29, y=20..24)
    # Bowl 3/4 flared base & metallic front body
    c.hline(23, 29, 24, kr[0])
    c.hline(23, 29, 23, stl[3])
    c.hline(24, 26, 23, stl[5])
    c.hline(23, 29, 22, stl[4])
    c.set(24, 22, stl[6])  # bright metallic specular glint!
    c.set(29, 22, stl[1])
    # 3/4 elliptical bowl opening filled with crunchy brown dog kibble (x=24..28, y=20..21)
    c.hline(24, 28, 20, stl[5])
    c.hline(24, 28, 21, wd[3])
    c.set(25, 20, og[3])   # heaped kibble morsels
    c.set(26, 21, cd[4])
    c.set(27, 20, wd[4])
    c.set(23, 21, stl[3])
    c.set(29, 21, stl[1])

    # 5. Adorable Plump Tan-and-Cream Shiba Inu Curled Up Napping in Front! (x=9..22, y=20..29)
    # Coiled golden-tan body oval (cx=15.8, cy=25.0, rx=5.8, ry=3.4)
    for y in range(21, 29):
        for x in range(10, 22):
            dx = (x - 15.8) / 5.8
            dy = (y - 25.0) / 3.4
            d2 = dx * dx + dy * dy
            if d2 <= 1.05:
                if y == 28 or d2 > 0.84:
                    col = dw[1] if y >= 26 else wd[3]
                elif y <= 23 and x < 18:
                    col = og[5] if x < 15 else og[4]  # warm sunlit golden-sesame Shiba fur!
                elif y >= 26 and 12 <= x <= 17:
                    col = cr[5]  # creamy white Shiba belly/paws tucked underneath
                else:
                    col = og[4] if x < 18 else og[3]
                c.set(x, y, col)

    # Iconic Fluffy Curled Shiba "Makio" Tail resting over right rump (x=18..22, y=21..25)
    c.fill_rect(19, 22, 21, 24, og[4])
    c.set(19, 21, cr[6])  # fluffy white tail tip curled on top!
    c.set(20, 21, cr[6])
    c.set(20, 22, cr[5])
    c.set(21, 22, og[5])
    c.set(22, 23, wd[3])
    c.set(18, 23, wd[3])  # curl crease

    # Cute Napping Shiba Head resting on front paws on the left (x=9..15, y=21..27)
    # Pointy triangular prick ears at (10, 20..21) and (14, 20..21)!
    c.set(10, 20, wd[3])
    c.set(10, 21, og[4])
    c.set(11, 21, cr[5])  # cream inner ear tuft
    c.set(14, 20, wd[3])
    c.set(14, 21, og[4])
    c.set(13, 21, cr[5])

    # Round Shiba head with tan crown & white urajiro cheeks/muzzle
    c.hline(10, 14, 22, og[5])
    c.hline(9, 15, 23, og[4])
    c.set(11, 23, cr[6])  # tiny Shiba white eyebrow dot (麻呂眉)!
    c.set(13, 23, cr[6])
    c.hline(9, 15, 24, cr[6])   # plush white urajiro cheeks
    c.set(10, 24, og[4])
    c.set(14, 24, og[3])
    # Happy closed sleeping eyes & cute black button nose!
    c.set(11, 24, dw[1])        # closed sleeping left eye
    c.set(13, 24, dw[1])        # closed sleeping right eye
    c.hline(10, 14, 25, cr[6])  # white muzzle resting on paws
    c.set(12, 25, kr[0])        # cute tiny dark nose!
    # Red collar peeking behind Shiba's neck (x=14..15, y=23..25)
    c.set(15, 24, rd[4])
    c.set(15, 25, rd[3])
    # Tucked cream front paws under chin (x=10..14, y=26..27)
    c.hline(10, 14, 26, cr[5])
    c.hline(10, 14, 27, dw[1])

    c.save("jp-j07-doghouse-shiba")


# ==============================================================================
# 5. jp-j07-garden-shed-tools (48x32, 3x2, Class B)
# Wooden garden tool rack holding bamboo leaf rake, long-handled pruning shears,
# spade, rolled straw mat and clay flowerpots.
# ==============================================================================
def gen_garden_shed_tools() -> None:
    c = Canvas(48, 32)
    wd = P["wood"]
    dw = P["darkwood"]
    cd = P["cedar"]
    sw = P["straw"]
    cr = P["cream"]
    wh = P["white"]
    stl = P["steel"]
    kr = P["kuro"]
    bk = P["brick"]
    rt = P["rooftile"]
    rd = P["red"]
    fl = P["foliage"]
    ms = P["moss"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # 1. Ground contact shadows for tool rack (x=3..37) & clay flowerpots (x=37..46)
    c.fill_rect(4, 27, 36, 29, asph[0])
    c.hline(3, 37, 28, pv[0])
    c.shadow_oval(41.0, 28.0, 5.2, 2.2, asph[0], pv[0])

    # 2. Wooden Garden Tool Rack Frame (x=4..35, y=3..28)
    # Deep 3/4 Top Wooden Rain-Hood / Shelf Cap (x=3..36, y=3..8 -> 5px horizontal top + 1px front lip!)
    c.hline(3, 36, 3, dw[1])
    for y in range(4, 8):
        for x in range(3, 37):
            if x == 3:
                col = wd[2]
            elif x == 36:
                col = dw[0]
            elif y == 6:
                col = wd[3]  # plank joint seam across top shelf
            else:
                col = cd[5] if (x < 24 and y < 6) else cd[4]
            c.set(x, y, col)
    c.hline(3, 36, 8, cd[6])   # crisp sunlit 1px front lip
    c.hline(26, 36, 8, cd[4])
    c.set(3, 8, wd[2])
    c.set(36, 8, dw[0])

    # Small terracotta seedling pot & green trowel/coil sitting on top left of the 3/4 rack shelf! (x=6..10, y=1..5)
    c.hline(6, 9, 3, bk[5])
    c.hline(6, 9, 4, bk[4])
    c.hline(7, 8, 5, bk[2])
    c.set(7, 2, fl[5])  # tiny fresh green sprout leaves on top shelf pot!
    c.set(8, 1, fl[6])
    c.set(9, 2, fl[4])

    # Slatted wooden back panel & side upright posts (x=4..35, y=9..27)
    for y in range(9, 24):
        c.set(4, y, wd[1])
        c.set(5, y, cd[4] if y > 9 else dw[1])
        c.set(34, y, wd[3] if y > 9 else dw[1])
        c.set(35, y, dw[0])

    # Three horizontal cedar back rails holding tools (y=11..12, y=17..18)
    for ry in (11, 17):
        c.hline(6, 33, ry, wd[3])
        c.hline(6, 33, ry + 1, dw[2])
        c.hline(6, 33, ry + 2, dw[0])

    # Deep 3/4 Bottom Slotted Timber Base Trough (x=4..35, y=23..28)
    c.hline(5, 34, 23, wd[2])
    c.fill_rect(5, 24, 34, 25, wd[3])  # 3/4 recessed base deck
    c.hline(4, 35, 26, cd[5])          # front curb lip
    c.hline(4, 35, 27, wd[2])          # front curb riser
    c.hline(4, 35, 28, dw[0])

    # 3. Tool 1: Traditional Fanned Bamboo Leaf Rake (熊手 / kumade, x=7..14, y=7..26)
    # Bamboo shaft standing vertically at x=10, y=13..26
    for y in range(13, 27):
        c.set(10, y, sw[5] if y % 4 != 0 else sw[3])
        c.set(11, y, sw[2])
    # Iconic wide arched fan of golden bamboo tines at top (x=7..14, y=8..14) + black twine weave!
    tine_tips = [7, 8, 9, 10, 11, 12, 13, 14]
    for tx in tine_tips:
        c.line(10, 14, tx, 8 if 8 <= tx <= 13 else 9, sw[4] if tx <= 11 else sw[3])
        c.set(tx, 8 if 8 <= tx <= 13 else 9, sw[5])  # curved bamboo claw tips
    # Black palm-twine horizontal spreader bar across the bamboo fan (y=11)
    c.hline(8, 13, 11, kr[0])
    c.set(10, 14, kr[1])

    # 4. Tool 2: Long-Handled Japanese Pruning Shears (刈込鋏 / karikomi-basami, x=16..21, y=8..26)
    # Twin long oak handles rising from base (17,26) and (20,26) to pivot bolt at (18..19, 15)
    c.line(17, 26, 18, 16, cd[5])
    c.line(20, 26, 19, 16, cd[4])
    c.set(18, 15, kr[0])  # iron pivot bolt
    c.set(19, 15, stl[4])
    # Long gleaming crossed steel shear blades pointing upward (x=17..20, y=8..14)
    c.line(18, 14, 17, 8, stl[6])
    c.line(19, 14, 18, 9, stl[4])
    c.line(19, 14, 20, 8, stl[5])
    c.set(17, 8, wh[6])   # sharp steel blade tip glint

    # 5. Tool 3: Pointed Steel Garden Spade (剣先スコップ, x=23..28, y=9..27)
    # Red-painted D-grip handle at top (x=24..27, y=9..11)
    c.hline(24, 27, 9, rd[4])
    c.set(24, 10, rd[3])
    c.set(27, 10, rd[2])
    c.hline(24, 27, 11, rd[3])
    # Wooden spade shaft (x=25..26, y=12..20)
    for y in range(12, 21):
        c.set(25, y, cd[5])
        c.set(26, y, wd[3])
    # Pointed brushed-steel spade blade resting cleanly inside trough (x=23..28, y=19..25)
    c.hline(23, 28, 19, stl[5])  # top treadle shoulder of spade blade
    for y in range(20, 24):
        c.set(23, y, stl[5])
        c.set(24, y, stl[6] if y < 22 else stl[5])
        c.set(25, y, stl[4])
        c.set(26, y, stl[3])
        c.set(27, y, stl[2])
        c.set(28, y, kr[1])
    c.hline(24, 27, 24, stl[4])
    c.hline(25, 26, 25, stl[5])

    # 6. Tool 4: Upright Rolled Golden Straw Garden Mat (菰 / むしろ巻, x=29..34, y=9..26)
    # Cylindrical golden woven straw body (x=29..33, y=11..26)
    for y in range(11, 27):
        for x in range(29, 34):
            if x == 29:
                col = sw[2]
            elif x == 33:
                col = sw[0]
            else:
                weave = ((x + y) % 2 == 0)
                if x == 30:
                    col = sw[5] if weave else sw[4]
                elif x == 31:
                    col = sw[4] if weave else sw[3]
                else:
                    col = sw[2]
            c.set(x, y, col)
    # Two dark hemp-rope binding bands around the rolled straw mat (y=15, y=22)
    for ty in (15, 22):
        c.hline(29, 33, ty, dw[1])
        c.set(30, ty, wd[3])
    # 3/4 elliptical spiral straw roll top end (x=29..33, y=9..11)
    c.hline(30, 32, 9, sw[4])
    c.hline(29, 33, 10, sw[5])
    c.set(31, 10, sw[1])  # spiral roll core dot!
    c.hline(30, 32, 11, sw[4])

    # 7. Nested Terracotta Clay Flowerpots Beside Rack on Right (素焼き植木鉢, x=37..45, y=17..29)
    # Tall nested stack of 2 terracotta pots at (x=37..42, y=17..27)
    # Upper stacked pot rim (y=17..19) + second pot rim peeking below (y=20..21) + tapered clay base (y=22..27)
    c.hline(37, 42, 17, bk[6])  # 3/4 elliptical rim top
    c.hline(38, 41, 18, dw[1])  # dark potting soil inside top pot!
    c.set(37, 18, bk[5])
    c.set(42, 18, bk[2])
    c.hline(37, 42, 19, rt[5])  # thick terracotta collar lip
    c.hline(37, 42, 20, bk[2])  # shadow under first pot collar
    c.hline(37, 42, 21, rt[5])  # second nested pot collar!
    for y in range(22, 28):
        x1 = 38 if y >= 25 else 37
        x2 = 41 if y >= 25 else 42
        for x in range(x1, x2 + 1):
            if x == x1:
                col = rt[5]
            elif x == x2 or y == 27:
                col = bk[1]
            else:
                col = bk[4] if x < 40 else bk[3]
            c.set(x, y, col)

    # Smaller clay flowerpot sitting in front-right with a lush green garden herb tuft! (x=41..46, y=22..29)
    c.set(43, 20, fl[5])
    c.set(42, 21, fl[6])
    c.set(43, 21, fl[4])
    c.set(44, 21, fl[5])
    c.set(45, 22, fl[3])
    c.hline(41, 46, 23, rt[5])  # pot rim
    c.hline(42, 45, 22, dw[1])  # dark soil inside rim
    c.set(43, 22, fl[4])
    for y in range(24, 29):
        for x in range(42, 46):
            if y == 28 or x == 45:
                col = bk[1]
            elif x == 42:
                col = bk[5]
            else:
                col = bk[4]
            c.set(x, y, col)

    c.save("jp-j07-garden-shed-tools")


# ==============================================================================
# 6. jp-j07-stepping-slab-ent (48x32, 3x2, Class C — Walkable Flat Ground Decal)
# Walkable flat ground decal of a wide smooth granite veranda entrance stepping
# slab flanked by river pebbles and moss tufts.
# ==============================================================================
def gen_stepping_slab_ent() -> None:
    c = Canvas(48, 32)
    st = P["stone"]
    cn = P["concrete"]
    kw = P["kawara"]
    pv = P["pavement"]
    ms = P["moss"]
    fl = P["foliage"]
    asph = P["asphalt"]

    # 1. Soft low-profile ground contact bed for pebbles, moss & flat granite entrance slab
    c.shadow_oval(24.0, 17.5, 20.5, 8.8, pv[0], None)

    # 2. Lush Emerald Moss Cushions flanking left, right & tucked into slab crevices
    moss_patches = [
        (8.5, 13.5, 5.2, 3.4, 1),
        (10.5, 21.5, 5.8, 3.0, 4),
        (38.5, 13.0, 5.4, 3.3, 7),
        (37.0, 21.5, 6.0, 3.2, 2),
        (23.5, 9.0, 8.0, 2.2, 5),
    ]
    for mcx, mcy, mrx, mry, seed in moss_patches:
        for y in range(int(mcy - mry - 1), int(mcy + mry + 2)):
            for x in range(int(mcx - mrx - 1), int(mcx + mrx + 2)):
                dx = (x - mcx) / mrx
                dy = (y - mcy) / mry
                wob = 0.12 * math.sin((x * 1.7 + y * 2.3 + seed))
                if dx * dx + dy * dy <= 1.0 + wob:
                    if dy > 0.68:
                        col = fl[0]
                    elif dy < -0.25 and dx < 0.25:
                        col = ms[4] if (x + y + seed) % 3 != 0 else ms[3]
                    else:
                        col = ms[3] if (x * 2 + y + seed) % 3 != 0 else ms[2]
                    c.set(x, y, col)

    # 3. Smooth Rounded River Pebbles (川砂利) clustered organically on both flanks
    def draw_pebble(px: int, py: int, rx_p: float, ry_p: float, tone: str) -> None:
        ramp = kw if tone == "bluegrey" else (pv if tone == "dark" else st)
        for y in range(int(py - ry_p - 1), int(py + ry_p + 2)):
            for x in range(int(px - rx_p - 1), int(px + rx_p + 2)):
                dx = (x - px) / max(rx_p, 0.8)
                dy = (y - py) / max(ry_p, 0.8)
                if dx * dx + dy * dy <= 1.0:
                    if dy > 0.55 or dx > 0.65:
                        col = ramp[1]
                    elif dx < -0.15 and dy < 0.15:
                        col = ramp[5] if len(ramp) > 5 else ramp[4]
                    else:
                        col = ramp[3]
                    c.set(x, y, col)

    pebbles = [
        (5, 16, 2.1, 1.4, "bluegrey"),
        (7, 19, 2.4, 1.6, "stone"),
        (11, 24, 2.2, 1.4, "dark"),
        (6, 12, 1.9, 1.3, "stone"),
        (42, 16, 2.3, 1.5, "bluegrey"),
        (40, 20, 2.5, 1.6, "stone"),
        (36, 24, 2.1, 1.4, "bluegrey"),
        (41, 12, 1.9, 1.3, "dark"),
        (16, 25, 2.0, 1.2, "bluegrey"),
        (31, 25, 2.1, 1.3, "stone"),
    ]
    for pbx, pby, prx, pry, ptone in pebbles:
        draw_pebble(pbx, pby, prx, pry, ptone)

    # 4. Wide Smooth Hand-Dressed Granite Entrance Stepping Slab (沓脱石, x=9..38, y=8..24)
    # Rounded natural-oblong rectangular granite silhouette with flat walkable top (y=8..21)
    # and crisp low 2px beveled 3/4 stone rim thickness (y=22..23) embedded in ground!
    def in_slab_top(px: int, py: int) -> bool:
        # Rounded superellipse (squircle) for hand-dressed wide oblong granite slab!
        dx = abs((px - 23.5) / 14.6)
        dy = abs((py - 14.8) / 6.8)
        wob = 0.03 * math.sin(px * 0.6 + py * 0.9)
        return (dx ** 3.2 + dy ** 2.8) <= (1.0 + wob)

    # 2px low-profile dressed stone front face (walkable ground decal thickness!)
    for y in range(10, 26):
        for x in range(8, 40):
            if not in_slab_top(x, y):
                if in_slab_top(x, y - 1):
                    c.set(x, y, st[2] if x < 28 else st[1])
                elif in_slab_top(x, y - 2):
                    c.set(x, y, st[0])
                    c.set_if_empty(x, y + 1, asph[0])

    # Smooth pale granite top surface (low-contrast calm walkable surface!)
    for y in range(7, 24):
        for x in range(8, 40):
            if not in_slab_top(x, y):
                continue
            en = not in_slab_top(x, y - 1)
            es = not in_slab_top(x, y + 1)
            ew = not in_slab_top(x - 1, y)
            ee = not in_slab_top(x + 1, y)

            if en or ew:
                # Soft top-left granite bevel outline
                c.set(x, y, st[2] if en and y < 10 else st[5])
                if en:
                    c.set(x, y, st[2])
            elif ee:
                c.set(x, y, st[1])
            elif es:
                # Crisp sunlit 1px front granite chamfer lip
                c.set(x, y, st[6] if x < 28 else st[5])
            else:
                # Calm, natural speckled granite texture (organic stone mineral flecks, no straight line!)
                fleck = ((x // 2) * 7 + (y // 2) * 13 + x + y) % 17
                if fleck in (0, 1) and (x < 30 and y < 18):
                    col = st[6]
                elif fleck in (5, 6, 12):
                    col = cn[4]
                elif fleck == 11 and (x > 26 or y > 17):
                    col = st[4]
                else:
                    col = st[5]
                c.set(x, y, col)

    # Subtle top-left inner chamfer highlight along upper granite edge
    for x in range(12, 34):
        for y in range(8, 12):
            if in_slab_top(x, y) and not in_slab_top(x, y - 1):
                c.set(x, y + 1, st[6])
                break

    # Tiny natural velvet moss creeping gently onto the upper-left & lower-right granite corners!
    for mx, my, mc in (
        (11, 11, ms[3]), (12, 11, ms[4]), (10, 12, ms[2]),
        (35, 19, ms[3]), (36, 19, ms[2]), (35, 20, ms[2]),
    ):
        if in_slab_top(mx, my):
            c.set(mx, my, mc)

    c.save("jp-j07-stepping-slab-ent")


# ==============================================================================
# 7. jp-j07-tatami-mat-spare (48x32, 3x2, Class C — Walkable Flat Ground Decal)
# Flat walkable woven green-gold rush tatami mat bordered with dark emerald
# brocade heri edging.
# ==============================================================================
def gen_tatami_mat_spare() -> None:
    c = Canvas(48, 32)
    ms = P["moss"]
    sw = P["straw"]
    md = P["midori"]
    gr = P["green"]
    tl = P["teal"]
    fl = P["foliage"]
    dw = P["darkwood"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # Traditional 2:1 Japanese Tatami Mat in 3/4 orthographic floor projection:
    # Span: x=3..44 (42px wide), top surface y=5..24 (20px foreshortened depth),
    # 2px compressed straw core & folded heri front edge thickness y=25..26, 1px soft shadow y=27.
    x1, x2 = 3, 44
    y1, y2 = 5, 24

    # 1. Soft 1px ground contact shadow directly under spare tatami mat (y=27)
    c.hline(x1 + 1, x2 + 1, 27, asph[0])
    c.vline(x2 + 1, y1 + 2, 27, pv[0])

    # 2. Woven Green-Gold Igusa Rush Body (い草畳表, x=4..43, y=8..21)
    # Calm low-contrast rush-grass weave with delicate vertical reed stitch columns & gentle golden-green sheen
    for y in range(8, 22):
        for x in range(x1 + 1, x2):
            # Subtle rush-grass horizontal fiber grain + faint traditional 6px warp stitch rhythm
            warp_seam = ((x - 4) % 7 == 0)
            rush_rib = (y % 2 == 0)
            # Soft natural green-gold gradient from sunlit upper-left to warm lower-right
            zone = (x - 4) * 0.35 + (y - 8) * 0.8
            if warp_seam and rush_rib:
                col = ms[3] if zone < 15 else sw[2]
            elif rush_rib:
                if zone < 10:
                    col = ms[5] if (x + y) % 4 != 0 else sw[4]
                elif zone < 18:
                    col = ms[4] if (x % 3 != 0) else sw[3]
                else:
                    col = sw[3] if (x % 2 == 0) else ms[3]
            else:
                if zone < 12:
                    col = sw[4] if (x % 3 == 0) else ms[4]
                else:
                    col = ms[3] if (x % 3 != 0) else sw[3]
            c.set(x, y, col)

    # Crisp short-end tightly bound straw cut edges on left (x=3) and right (x=44)
    for y in range(y1, y2 + 1):
        c.set(x1, y, ms[2] if y % 2 == 0 else sw[1])
        c.set(x2, y, fl[1] if y % 2 == 0 else sw[0])
        # Subtle inner highlight along left cut edge
        if 8 <= y <= 21:
            c.set(x1 + 1, y, sw[4] if y % 2 == 0 else ms[5])

    # 3. Iconic Dark-Emerald Silk Brocade Heri Edging (畳縁) along Both Long Horizontal Edges!
    # Top long border: y=5..7 (3px wide) | Bottom long border: y=22..24 (3px wide)
    for by0 in (5, 22):
        for dy in range(3):
            y = by0 + dy
            for x in range(x1, x2 + 1):
                if x in (x1, x2):
                    col = gr[0]
                elif dy == 0 and by0 == 5:
                    col = fl[1]  # crisp top outer outline
                elif dy == 2 and by0 == 5:
                    col = gr[0]  # inner stitched seam against igusa rush
                elif dy == 0 and by0 == 22:
                    col = gr[0]  # inner stitched seam against igusa rush
                else:
                    # Rich dark-emerald silk brocade woven with repeating gold-jade kikko diamond crests (菱菊紋)!
                    motif = (x - 5) % 4
                    if dy == 1 and motif == 1:
                        col = sw[4]  # tiny gold-thread brocade diamond center!
                    elif dy == 1 and motif in (0, 2):
                        col = md[4]  # jade-emerald silk diamond facet
                    elif (x + dy) % 2 == 0:
                        col = gr[2] if x < 32 else gr[1]
                    else:
                        col = tl[1]
                c.set(x, y, col)

    # 4. 2px Front Mat Thickness (y=25..26): Dark-emerald heri cloth wrapping cleanly down the front face,
    # with tiny golden compressed straw-core (畳床) corner stitches visible at the left & right ends!
    for x in range(x1, x2 + 1):
        if x in (x1, x2):
            c.set(x, 25, sw[1])
            c.set(x, 26, dw[1])
        elif x in (x1 + 1, x2 - 1):
            # Authentic exposed compressed straw core (畳床) at the two short ends!
            c.set(x, 25, sw[3])
            c.set(x, 26, sw[1])
        else:
            # Folded dark-emerald silk heri wrapping the front vertical edge
            c.set(x, 25, gr[1] if (x - 5) % 4 != 1 else md[2])
            c.set(x, 26, gr[0])

    c.save("jp-j07-tatami-mat-spare")


# ==============================================================================
# 8. jp-j07-wooden-veranda-st (48x32, 3x2, Class B)
# Two-step aged timber veranda stair landing leading onto a wide mossy stone
# step with neat slippers beside it.
# ==============================================================================
def gen_wooden_veranda_st() -> None:
    c = Canvas(48, 32)
    wd = P["wood"]
    dw = P["darkwood"]
    cd = P["cedar"]
    fw = P["floorwood"]
    cr = P["cream"]
    st = P["stone"]
    cn = P["concrete"]
    ms = P["moss"]
    fl = P["foliage"]
    rd = P["red"]
    bk = P["brick"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # 1. Opaque ground contact shadows under veranda stair, wide stone step & side slipper slate
    c.fill_rect(4, 18, 44, 21, asph[0])
    c.fill_rect(6, 27, 34, 30, asph[0])
    c.hline(5, 35, 29, pv[0])
    c.fill_rect(34, 26, 44, 29, asph[0])
    c.hline(34, 45, 28, pv[0])

    # 2. Step 1 (Upper Aged Timber Veranda Landing, x=4..43, y=2..11)
    # 6px deep horizontal weathered timber plank top (y=2..7) + 1px nosing (y=8) + 3px riser/skirt (y=9..11)
    c.hline(4, 43, 2, dw[1])
    for y in range(3, 8):
        for x in range(4, 44):
            if x == 4:
                col = wd[2]
            elif x == 43:
                col = dw[0]
            elif y == 5:
                col = wd[2]  # horizontal plank seam between two deep engawa boards
            elif (x == 18 and y < 5) or (x == 31 and y > 5):
                col = wd[2]  # staggered vertical board butt-joints
            else:
                grain = ((x * 3 + y * 5) % 11 == 0)
                if y < 5:
                    col = cd[5] if (x < 32 and not grain) else cd[4]
                else:
                    col = cd[4] if (x < 30 and not grain) else wd[4]
            c.set(x, y, col)
    # Crisp sunlit front nosing of upper veranda landing (y=8) + dark riser shadow (y=9..11)
    c.hline(4, 43, 8, cd[6])
    c.hline(32, 43, 8, cd[4])
    c.set(4, 8, wd[2])
    c.set(43, 8, dw[0])
    c.hline(4, 43, 9, dw[1])
    c.hline(4, 43, 10, wd[2])
    c.hline(4, 43, 11, dw[0])
    # Exposed veranda support posts on far left (x=5..6) & far right (x=41..42) extending down to y=19
    for px in (5, 41):
        for y in range(11, 19):
            c.set(px, y, wd[3] if px == 5 else wd[2])
            c.set(px + 1, y, dw[2] if px == 5 else dw[0])
        c.hline(px, px + 1, 19, st[3])  # small stone post pad (束石)
        c.hline(px, px + 1, 20, st[0])

    # 3. Step 2 (Lower Aged Timber Stair Tread with Thick Side Stringers, x=8..33, y=10..19)
    # 5px deep horizontal wooden tread (y=11..15) + 1px front nosing (y=16) + 3px riser (y=17..19)
    c.hline(8, 33, 10, dw[0])  # cast shadow from upper landing overhang
    for y in range(11, 16):
        for x in range(8, 34):
            if x in (8, 9):
                col = cd[5] if x == 9 else wd[2]  # thick left timber cheek stringer
            elif x in (32, 33):
                col = wd[3] if x == 32 else dw[0]  # thick right timber cheek stringer
            elif y == 11:
                col = wd[2]  # overhang shadow at back of lower tread
            elif y == 13:
                col = wd[3]  # twin tread board seam
            else:
                col = cd[5] if (x < 24 and y == 14) else cd[4]
            c.set(x, y, col)
    c.hline(8, 33, 16, cd[6])  # sunlit front nosing of lower step
    c.hline(25, 33, 16, cd[4])
    c.set(8, 16, wd[2])
    c.set(33, 16, dw[0])
    for y in range(17, 20):
        for x in range(8, 34):
            if x == 8 or x == 33 or y == 19:
                col = dw[0]
            elif y == 17:
                col = dw[2]
            else:
                col = wd[2] if x < 24 else dw[2]
            c.set(x, y, col)

    # 4. Wide Mossy Granite Stepping Stone at Foot of Stairs (沓脱石, x=7..33, y=19..29)
    # 6px deep 3/4 granite top surface (y=19..24) + 1px sunlit front lip (y=25) + 4px dressed granite front face (y=26..29)
    for y in range(19, 25):
        for x in range(7, 34):
            if (x in (7, 33) and y in (19, 24)):
                continue  # slightly rounded stone corners
            if x == 7:
                col = st[3]
            elif x == 33:
                col = st[1]
            elif y == 19:
                col = st[1]  # shadow directly at base of wooden step riser
            else:
                speck = (x * 5 + y * 11) % 13
                if speck == 0:
                    col = st[6]
                elif speck == 4:
                    col = cn[3]
                else:
                    col = st[5] if x < 25 else st[4]
            c.set(x, y, col)
    # Crisp 1px front lip of granite step (y=25)
    c.hline(8, 32, 25, st[6])
    c.hline(25, 32, 25, st[4])
    c.set(7, 24, st[2])
    c.set(33, 24, st[0])
    # 4px chiseled granite front face (y=26..29)
    for y in range(26, 30):
        for x in range(7, 34):
            if x in (7, 33) and y == 29:
                continue
            if y == 29 or x == 33:
                col = st[0]
            elif x == 7:
                col = st[1]
            else:
                chisel = ((x + y) % 5 == 0)
                if y == 26:
                    col = st[3] if x < 24 else st[2]
                else:
                    col = st[2] if (x < 22 and not chisel) else st[1]
            c.set(x, y, col)

    # Lush emerald velvet moss patches hugging the left & lower-right corners of the granite step!
    moss_coords = [
        (8, 20, ms[4]), (9, 20, ms[4]), (10, 20, ms[3]), (8, 21, ms[4]), (9, 21, ms[3]),
        (11, 21, ms[3]), (8, 22, ms[3]), (9, 22, ms[2]), (8, 26, ms[2]), (9, 26, ms[3]),
        (10, 27, ms[2]), (29, 23, ms[3]), (30, 23, ms[4]), (31, 23, ms[3]), (31, 24, ms[3]),
        (32, 24, ms[2]), (30, 26, ms[2]), (31, 26, ms[3]), (31, 27, ms[1]),
    ]
    for mx, my, mcol in moss_coords:
        c.set(mx, my, mcol)

    # 5. Neat Pair of Veranda Slippers / Sandals Beside the Step on a Flat Slate Rest (x=35..43, y=20..28)
    # Flat dark-slate footwear pad nestled right beside the granite step (x=34..44, y=21..27)
    for y in range(21, 27):
        for x in range(34, 45):
            if (x == 44 and y in (21, 26)):
                continue
            if y == 26 or x == 44:
                col = pv[0]
            elif y == 25:
                col = pv[3]
            else:
                col = pv[4] if x < 41 else pv[3]
            c.set(x, y, col)
    c.hline(35, 43, 27, asph[0])

    # Two neatly aligned traditional Japanese veranda slippers (woven rush insole + crimson-red strap vamp!)
    # Left slipper: x=36..38, y=21..25 | Right slipper: x=40..42, y=21..25
    for sx in (36, 40):
        # Slipper drop shadow on slate
        c.vline(sx + 3, 22, 25, pv[1])
        # Rounded cream/straw woven footbed (3x5 px)
        c.hline(sx, sx + 2, 21, cr[5])
        c.fill_rect(sx, 22, sx + 2, 24, cr[4])
        c.hline(sx, sx + 2, 25, wd[2])  # dark sole thickness!
        # Cozy crimson-brick cloth slipper vamp strap across upper half (y=22..23)
        c.hline(sx, sx + 2, 22, rd[4])
        c.set(sx + 1, 22, rd[5])        # sunlit vamp highlight
        c.hline(sx, sx + 2, 23, bk[3])

    c.save("jp-j07-wooden-veranda-st")


# ==============================================================================
# 9. jp-j07-lotus-pot-ceramic (32x32, 2x2, Class B)
# Large blue-glazed ceramic garden water bowl (suiren-bachi) floating green
# lily pads, pink lotus flower and tiny orange medaka ricefish.
# ==============================================================================
def gen_lotus_pot_ceramic() -> None:
    c = Canvas(32, 32)
    bl = P["blue"]
    nv = P["navy"]
    gl = P["glass"]
    tl = P["teal"]
    ti = P["tile"]
    wh = P["white"]
    fl = P["foliage"]
    gr = P["green"]
    lw = P["lawn"]
    pk = P["pink"]
    yl = P["yellow"]
    og = P["orange"]
    rd = P["red"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # 1. Ground contact shadow under ceramic water bowl (y=26..30)
    c.shadow_oval(16.0, 28.0, 11.5, 3.0, asph[0], pv[0])

    cx, rim_cy = 15.5, 12.0
    rim_rx, rim_ry = 12.2, 6.2

    # 2. Rounded Blue-Glazed Ceramic Pot Belly (睡蓮鉢 / suiren-bachi, y=13..28)
    for y in range(13, 29):
        t = (y - 13) / 15.0  # 0 at rim shoulder, 1 at base foot
        # Full rounded ceramic belly tapering gracefully toward base foot
        belly_rx = 11.8 * math.cos(t * 0.68) + 0.6
        for x in range(3, 29):
            dx = (x - cx) / belly_rx
            if abs(dx) > 1.0:
                continue
            bot_curve_y = 26.2 + 2.4 * math.sqrt(max(0.0, 1.0 - dx * dx))
            if y > int(round(bot_curve_y)):
                continue
            is_bot = (y == int(round(bot_curve_y)))
            is_side = (abs(dx) > 0.89)

            if is_bot or (is_side and dx > 0):
                col = nv[0]
            elif is_side and dx < 0:
                col = bl[0]
            else:
                # Traditional Namako / Cobalt-Celadon drip glaze on upper belly + carved relief band!
                band_y = int(round(17.5 + 2.4 * math.sqrt(max(0.0, 1.0 - dx * dx))))
                drip = ((int(x * 3) % 5 == 0) and y <= band_y + 1)
                if y == band_y:
                    # Raised celadon-blue decorative ceramic relief ring
                    col = gl[5] if dx < -0.1 else (bl[4] if dx < 0.4 else bl[2])
                elif y == band_y + 1:
                    col = nv[1] if dx > -0.2 else bl[1]
                elif dx < -0.35 and y < band_y + 2:
                    # Glossy ceramic specular highlight on left-front curvature!
                    col = gl[6] if (-0.58 < dx < -0.40 and y < band_y) else bl[4]
                elif dx < 0.15:
                    if y < band_y or drip:
                        col = gl[4] if y < band_y - 1 else bl[3]
                    else:
                        col = bl[2] if y < 24 else bl[1]
                elif dx < 0.55:
                    col = bl[2] if (y < band_y or drip) else bl[1]
                else:
                    col = nv[1] if y < 24 else nv[0]
            c.set(x, y, col)

    # 3. Wide Rolled Blue-Celadon Glazed Ceramic Rim & Deep Water Interior (cy=12.0, rx=12.2, ry=6.2 -> 12px tall ellipse!)
    for y in range(5, 20):
        for x in range(3, 29):
            dx = (x - cx) / rim_rx
            dy = (y - rim_cy) / rim_ry
            d2 = dx * dx + dy * dy
            if d2 > 1.05:
                continue

            in_dx = (x - cx) / (rim_rx - 2.0)
            in_dy = (y - (rim_cy + 0.3)) / (rim_ry - 1.5)
            in_d2 = in_dx * in_dx + in_dy * in_dy

            if in_d2 > 1.0:
                # Thick rolled glazed ceramic rim!
                if d2 > 0.88 and (y < rim_cy - 1.5 or dx > 0.82):
                    col = bl[1] if y < rim_cy else nv[0]
                elif d2 > 0.90 and dx < -0.75:
                    col = bl[2]
                elif (y < rim_cy - 2.5 and -0.65 < dx < 0.15) or (y > rim_cy + 3.2 and -0.55 < dx < 0.20):
                    # Glossy wet glaze highlights along rolled porcelain lip!
                    col = wh[6] if (-0.45 < dx < -0.15 and y > rim_cy) else gl[6]
                elif x < cx + 2:
                    col = gl[5] if y > rim_cy else ti[5]
                else:
                    col = bl[3] if y > rim_cy else ti[3]
                c.set(x, y, col)
            else:
                # Deep tranquil dark-teal water inside ceramic pot!
                if y < 9 and in_d2 > 0.65:
                    col = bl[1]  # inner glazed wall just above water
                else:
                    depth_shade = (x - cx) * 0.08 + (y - rim_cy) * 0.18
                    if depth_shade < -0.35:
                        col = gl[0]
                    elif depth_shade < 0.25:
                        col = tl[1] if (x + y) % 4 != 0 else gl[2]
                    else:
                        col = tl[2] if x < 19 else gl[2]
                c.set(x, y, col)

    # Crisp dark separation shadow immediately below front rolled ceramic rim
    for x in range(5, 27):
        dx = (x - cx) / rim_rx
        if abs(dx) <= 0.94:
            ry_front = int(round(rim_cy + rim_ry * math.sqrt(max(0.0, 1.0 - dx * dx))))
            c.set(x, ry_front + 1, bl[1] if x < cx else nv[0])

    # 4. Three Floating Green Water-Lily Pads (睡蓮の葉) with characteristic V-notches!
    def draw_lily_pad(px: float, py: float, prx: float, pry: float, notch_dir: str) -> None:
        for y in range(int(py - pry - 1), int(py + pry + 2)):
            for x in range(int(px - prx - 1), int(px + prx + 2)):
                dx = (x - px) / prx
                dy = (y - py) / pry
                if dx * dx + dy * dy > 1.0:
                    continue
                # Classic V-notch slice in lily pad!
                if notch_dir == "right" and x >= int(px + 1) and abs(y - round(py)) <= 0:
                    continue
                if notch_dir == "down" and y >= int(py + 1) and abs(x - round(px)) <= 0:
                    continue
                if dy > 0.55 or dx > 0.65:
                    col = fl[1]
                elif dx < 0.1 and dy < 0.15:
                    col = fl[5] if (x + y) % 2 == 0 else lw[4]
                else:
                    col = gr[3] if (x + y) % 2 == 0 else fl[4]
                c.set(x, y, col)

    draw_lily_pad(10.0, 12.5, 3.3, 2.0, "right")   # Left lily pad
    draw_lily_pad(18.5, 9.8, 2.8, 1.7, "down")     # Upper-right lily pad
    draw_lily_pad(13.5, 15.0, 2.7, 1.6, "right")   # Front-center lily pad

    # 5. Tiny Bright Orange Medaka Ricefish (緋メダカ) darting in open right water! (x=18..23, y=12..15)
    # Medaka 1 swimming upper-left at (20..22, 13)
    c.set(20, 13, og[5])  # bright orange head
    c.set(21, 13, og[4])  # orange body
    c.set(22, 14, rd[4])  # tiny forked tail
    c.set(19, 12, gl[6])  # delicate water ripple glint ahead of fish!
    # Medaka 2 swimming at (17..18, 15)
    c.set(18, 15, og[5])
    c.set(17, 15, og[3])

    # 6. Blooming Multi-Petaled Pink Water-Lily / Lotus Flower (睡蓮の花, x=11..16, y=8..12)
    # Dark petal base shadow on pad
    c.hline(12, 15, 12, pk[1])
    # Outer lower pink lotus petals spreading radially
    c.set(11, 10, pk[3])
    c.set(11, 11, pk[2])
    c.set(16, 10, pk[3])
    c.set(16, 11, pk[2])
    c.hline(12, 15, 11, pk[3])
    # Inner upright pale-pink & white-tipped petals framing golden stamen heart!
    c.hline(12, 15, 10, pk[4])
    c.set(12, 9, pk[5])
    c.set(13, 8, wh[6])   # sunlit lotus crown petal tip!
    c.set(14, 8, pk[5])
    c.set(15, 9, pk[4])
    # Glowing golden-yellow lotus stamen center (x=13..14, y=10)
    c.set(13, 10, yl[5])
    c.set(14, 10, yl[4])
    c.set(13, 9, pk[5])
    c.set(14, 9, pk[5])

    c.save("jp-j07-lotus-pot-ceramic")


# ==============================================================================
# 10. jp-j07-crane-stone-orn (32x32, 2x2, Class B)
# Traditional auspicious mossy garden rock arrangement sculpted like a low
# turtle stone beside a slender standing crane stone.
# ==============================================================================
def gen_crane_stone_orn() -> None:
    c = Canvas(32, 32)
    st = P["stone"]
    kw = P["kawara"]
    ib = P["ibushi"]
    ms = P["moss"]
    fl = P["foliage"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # 1. Ground contact shadow & emerald garden moss bed tying the Crane & Turtle rocks together!
    c.shadow_oval(16.5, 26.5, 13.0, 4.0, asph[0], pv[0])

    for y in range(21, 29):
        for x in range(4, 29):
            dx = (x - 16.5) / 12.2
            dy = (y - 25.0) / 3.5
            wob = 0.10 * math.sin(x * 1.3 + y * 2.1)
            if dx * dx + dy * dy <= 1.0 + wob:
                if y >= 27 or dy > 0.70:
                    col = fl[0]
                elif y <= 23 and x < 20:
                    col = ms[4] if (x + y) % 2 == 0 else fl[4]
                else:
                    col = ms[3] if (x * 2 + y) % 3 != 0 else ms[2]
                c.set(x, y, col)

    # 2. Tall Slender Standing Crane Stone (鶴石 / Tsuru-ishi, x=17..27, y=2..25)
    # Sculptural natural standing blue-grey garden rock with graceful crane-neck taper (y=5..10),
    # angled beak/crest peak pointing left (x=17..22, y=2..5), and chiseled folded-wing facets!
    crane_profile: dict[int, tuple[int, int, int]] = {
        # y: (left_x, ridge_x, right_x)
        2: (20, 21, 22),
        3: (18, 20, 22),   # poised crane head & beak pointing left!
        4: (17, 20, 23),   # crisp beak tip at x=17
        5: (19, 21, 23),   # slender crane neck curve
        6: (20, 21, 23),
        7: (19, 21, 24),
        8: (19, 21, 24),
        9: (18, 21, 25),   # graceful wing shoulder flare
        10: (18, 21, 25),
        11: (17, 21, 26),
        12: (17, 21, 26),
        13: (17, 22, 26),
        14: (17, 22, 27),
        15: (17, 22, 27),
        16: (17, 22, 27),
        17: (17, 22, 27),
        18: (17, 22, 27),
        19: (18, 22, 27),
        20: (18, 22, 27),
        21: (18, 22, 26),
        22: (18, 22, 26),
        23: (18, 22, 26),
        24: (19, 22, 25),
    }
    for y, (lx, rx_mid, rx) in crane_profile.items():
        prev_l = crane_profile.get(y - 1, (99, 99, -1))[0]
        prev_r = crane_profile.get(y - 1, (99, 99, -1))[2]
        for x in range(lx, rx + 1):
            if y == 2 or x < prev_l:
                col = kw[1] if x > rx_mid else kw[2]  # crisp dark rock top/left silhouette edge
                if y in (3, 4) and x == lx:
                    col = kw[5]  # sunlit crane beak crest edge
            elif x == rx or y == 24:
                col = kw[0]
            elif x == lx:
                col = kw[2]
            elif x < rx_mid:
                # Sunlit front-left chiseled rock facet (top-left lighting!)
                diag_vein = ((x + y) % 7 == 0 and 11 <= y <= 20)
                if diag_vein:
                    col = kw[3]  # diagonal folded-wing fissure line!
                elif y < 13:
                    col = kw[6] if x == lx + 1 else kw[5]
                else:
                    col = kw[5] if x <= lx + 2 else kw[4]
            elif x == rx_mid:
                # Sharp central rock arris ridge catching light on upper half
                col = kw[6] if y < 12 else kw[3]
            else:
                # Shaded right rock face
                col = kw[2] if x < rx - 1 else kw[1]
            c.set(x, y, col)

    # Emerald moss tufts clinging to the Crane Stone's wing shoulder cleft & base!
    for mx, my, mc in (
        (19, 10, ms[4]), (20, 10, ms[5]), (20, 11, ms[3]),
        (21, 17, ms[3]), (22, 17, ms[4]), (22, 18, ms[2]),
        (19, 23, ms[4]), (20, 23, ms[3]), (21, 24, ms[2]),
    ):
        c.set(mx, my, mc)

    # 3. Low Domed Turtle Stone (亀石 / Kame-ishi, x=3..19, y=14..27) in Foreground-Left!
    # Broad domed 3/4 hexagonal-faceted carapace boulder (cx=12.2, cy=19.5, rx=6.6, ry=4.0, front_h=3)
    tcx, tcy, trx, try_ = 12.2, 19.5, 6.6, 4.0
    front_h = 3

    def in_carapace(px: int, py: int) -> bool:
        dx = (px - tcx) / trx
        dy = (py - tcy) / try_
        # Slightly hexagonal shell-facet silhouette
        ang = math.atan2(dy, dx)
        hex_mod = 0.05 * math.cos(ang * 6.0)
        return (dx * dx + dy * dy) <= (1.0 + hex_mod)

    # Chiseled 3px front rock wall of Turtle Stone carapace (y=19..27)
    for y in range(16, 28):
        for x in range(5, 20):
            if not in_carapace(x, y):
                hit = 0
                for k in range(1, front_h + 1):
                    if in_carapace(x, y - k):
                        hit = k
                        break
                if hit:
                    bot = (hit == front_h) or (not in_carapace(x, y + 1 - front_h) and hit == front_h)
                    side = (not in_carapace(x - 1, y - hit)) or (not in_carapace(x + 1, y - hit))
                    if bot or side:
                        c.set(x, y, st[0])
                    else:
                        # Subtle vertical carapace skirt ribs
                        rib = ((x - 7) % 4 == 0)
                        c.set(x, y, st[1] if rib else (st[3] if (x < 13 and hit == 1) else st[2]))

    # Domed 3/4 Turtle Stone carapace top with natural kikko hexagonal rock facets & mossy back!
    for y in range(14, 25):
        for x in range(5, 20):
            if not in_carapace(x, y):
                continue
            en = not in_carapace(x, y - 1)
            es = not in_carapace(x, y + 1)
            ew = not in_carapace(x - 1, y)
            ee = not in_carapace(x + 1, y)

            if en or ew:
                c.set(x, y, st[1])
            elif ee:
                c.set(x, y, st[0])
            elif es:
                c.set(x, y, st[5] if x < 14 else st[3])  # crisp 3/4 carapace rim highlight!
            else:
                # Sculpted hexagonal shell-ridge facets + auspicious mossy turtle-back crown!
                facet_groove = (
                    (y == 18 and 9 <= x <= 15)
                    or (y == 21 and 9 <= x <= 15)
                    or (x in (9, 15) and 18 <= y <= 21)
                )
                if 16 <= y <= 19 and 10 <= x <= 15 and not facet_groove:
                    # Lush auspicious moss blanket on the turtle shell crown (蓑亀 / minogame motif!)
                    col = ms[5] if (x <= 12 and y <= 17) else (ms[4] if (x + y) % 2 == 0 else ms[3])
                elif facet_groove:
                    col = st[2]
                else:
                    light = -(x - tcx) * 0.12 - (y - tcy) * 0.20
                    col = st[6] if light > 0.22 else (st[5] if light > -0.10 else st[4])
                c.set(x, y, col)

    # Distinct Sculpted Low Stone "Turtle Head" Rock (亀頭石, x=3..6, y=20..25) jutting forward-left!
    c.hline(4, 6, 20, st[1])
    c.set(3, 21, st[2])
    c.hline(4, 6, 21, st[6])   # sunlit turtle-head stone crown raised slightly alert!
    c.set(3, 22, st[5])
    c.set(4, 22, st[4])
    c.set(5, 22, st[3])
    c.set(6, 22, st[2])
    c.hline(3, 6, 23, st[2])
    c.set(3, 23, st[0])
    c.hline(4, 6, 24, st[0])

    # Two small stubby front & rear stone "flipper" rocks anchoring Turtle Stone into moss!
    # Front-left flipper stone (x=7..10, y=25..27)
    c.hline(7, 9, 25, st[5])
    c.hline(7, 10, 26, st[3])
    c.hline(7, 10, 27, st[0])
    # Front-right flipper stone (x=14..17, y=25..27)
    c.hline(14, 16, 25, st[4])
    c.hline(14, 17, 26, st[2])
    c.hline(14, 17, 27, st[0])

    # Small dark river accent pebble on right edge of moss bed (x=26..28, y=24..26)
    c.hline(26, 27, 24, ib[5])
    c.hline(26, 28, 25, ib[3])
    c.hline(26, 28, 26, kw[0])

    c.save("jp-j07-crane-stone-orn")


# ==============================================================================
# QA 4x Contact Sheet Builder (matching j07_b07 convention)
# ==============================================================================
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j07-kura-door-heavy", 3, 3, "A"),
    ("jp-j07-rain-barrel-wood", 2, 2, "B"),
    ("jp-j07-firewood-shed-sm", 3, 2, "B"),
    ("jp-j07-doghouse-shiba", 2, 2, "B"),
    ("jp-j07-garden-shed-tools", 3, 2, "B"),
    ("jp-j07-stepping-slab-ent", 3, 2, "C"),
    ("jp-j07-tatami-mat-spare", 3, 2, "C"),
    ("jp-j07-wooden-veranda-st", 3, 2, "B"),
    ("jp-j07-lotus-pot-ceramic", 2, 2, "B"),
    ("jp-j07-crane-stone-orn", 2, 2, "B"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 344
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
        "J07 Tatami, Kominka & Garden - Batch j07_b08 (4x Nearest-Neighbor QA + 1x Thumbnails | fable-city.json)",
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
        sy = y0 + 10 + (268 - up.height) // 2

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

        short_label = name.replace("jp-j07-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_kura_door_heavy()
    gen_rain_barrel_wood()
    gen_firewood_shed_sm()
    gen_doghouse_shiba()
    gen_garden_shed_tools()
    gen_stepping_slab_ent()
    gen_tatami_mat_spare()
    gen_wooden_veranda_st()
    gen_lotus_pot_ceramic()
    gen_crane_stone_orn()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
