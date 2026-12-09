#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J13 Ramen, Izakaya, Sushi, Yakitori & Okonomiyaki — Batch j13_b05
(오코노미야키·몬자야키·타코야키·철판 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people (strictly unmanned okonomiyaki booths, teppan counters, takoyaki shop, kushikatsu bar & noren!)
  - Authentic 3/4 top-down orthographic RPG perspective (Class A/B physical depth rules; Class C flat walkable decal)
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


def _draw_teppan_plate(c: Canvas, x1: int, y1: int, x2: int, y2: int) -> None:
    """Draws a seasoned dark steel Japanese teppanyaki griddle plate with diagonal metallic sheen."""
    kr = P["kuro"]
    st = P["steel"]
    ib = P["ibushi"]
    cw = P["coolwhite"]

    c.fill_rect(x1, y1, x2, y2, kr[0])
    # Raised stainless outer bezel
    c.hline(x1 + 1, x2 - 1, y1, st[4])
    c.hline(x1 + 1, x2 - 1, y2, st[2])
    c.vline(x1, y1 + 1, y2 - 1, st[3])
    c.vline(x2, y1 + 1, y2 - 1, st[1])
    c.set(x1 + 1, y1, cw[4])

    # Dark seasoned oiled steel griddle bed with subtle brushed diagonal sheen
    for gy in range(y1 + 1, y2):
        for gx in range(x1 + 1, x2):
            band = (gx + gy * 2) % 13
            if band in (0, 1):
                col = st[3]
            elif band in (2, 3, 4):
                col = kr[3]
            elif band in (5, 6):
                col = ib[2]
            else:
                col = kr[2]
            c.set(gx, gy, col)
    # Rear grease gutter slot
    if y2 - y1 >= 6 and x2 - x1 >= 14:
        c.hline(x1 + 2, x2 - 2, y1 + 1, kr[0])
        c.set(x2 - 3, y1 + 1, kr[1])


def _draw_okonomiyaki_pancake(
    c: Canvas, cx: int, cy: int, rx: int = 4, ry: int = 3, sauced: bool = True
) -> None:
    """Draws a plump sizzling okonomiyaki pancake with sauce, mayo lattice, aonori & bonito."""
    yl = P["yellow"]
    or_ = P["orange"]
    dw = P["darkwood"]
    ch = P["cha"]
    cr = P["cream"]
    wh = P["white"]
    gr = P["green"]
    kn = P["kinari"]
    pk = P["pink"]

    # Crisp golden-brown grilled batter edge rim
    c.fill_ellipse(cx, cy + 0.3, rx + 0.3, ry + 0.2, or_[2])
    c.fill_ellipse(cx, cy, rx, ry, yl[4])
    c.fill_ellipse(cx, cy - 0.2, rx - 0.6, ry - 0.4, yl[5])

    if sauced:
        # Glossy dark-brown okonomi sauce coat leaving golden crispy edge visible
        c.fill_ellipse(cx, cy - 0.1, rx - 0.9, ry - 0.6, dw[2])
        c.fill_ellipse(cx - 0.3, cy - 0.2, rx - 1.5, ry - 1.0, ch[2])
        # Zig-zag white Kewpie mayonnaise stripes across the sauce
        for dx in range(-rx + 1, rx):
            my = cy - 1 if (dx % 2 == 0) else cy
            if (dx * dx) / max((rx - 0.7) ** 2, 1) <= 0.9:
                c.set(cx + dx, my, wh[6] if dx <= 0 else cr[5])
            if ry >= 3 and dx % 2 != 0 and abs(dx) <= rx - 2:
                c.set(cx + dx, cy + 1, cr[6])
        # Emerald green aonori flecks & dancing pale bonito shavings
        c.set(cx - 1, cy - 1, gr[3])
        c.set(cx + 1, cy, gr[4])
        c.set(cx, cy - 1, kn[4])
        if rx >= 4:
            c.set(cx - 2, cy, gr[3])
            c.set(cx + 2, cy - 1, kn[3])
    else:
        # Mid-grill cabbage & pork-belly ("butatama") raw/golden top before sauce!
        c.set(cx - 2, cy - 1, gr[4])
        c.set(cx + 1, cy + 1, gr[4])
        c.set(cx, cy - 1, pk[4])
        c.set(cx - 1, cy, pk[3])
        c.set(cx + 2, cy, pk[4])
        c.set(cx, cy + 1, or_[3])


# ==============================================================================
# 1. jp-j13-okonomi-teppan-tb (64x32, 4x2, Class B)
# Japanese okonomiyaki restaurant wooden booth table inlaid with a sizzling
# central dark steel griddle cooking two sauce-drizzled savory pancakes with
# spatulas. NO people!
# ==============================================================================
def gen_okonomi_teppan_tb() -> None:
    c = Canvas(64, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    fw = P["floorwood"]
    rd = P["red"]
    bk = P["brick"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    kr = P["kuro"]
    pv = P["pavement"]
    ib = P["ibushi"]

    # 1. Ground contact shadows under booth benches and central table
    c.shadow_rect(2, 27, 13, 30, pv[0], pv[1])
    c.shadow_rect(50, 27, 61, 30, pv[0], pv[1])
    c.shadow_rect(14, 27, 49, 30, pv[0], pv[1])

    # 2. Left & Right Unmanned Wooden Diner Booth Benches with Burgundy Vinyl Cushions
    # Left Booth (facing right: backrest x=2..6, seat x=6..12, y=8..28)
    c.fill_rect(2, 8, 6, 28, dw[0])
    c.fill_rect(3, 9, 5, 27, wd[3])          # wooden backrest outer frame
    c.hline(3, 5, 8, cd[4])                  # top wooden cap highlight
    c.vline(3, 9, 26, cd[3])
    # Red vinyl padded backrest cushion (x=5..6, y=10..20)
    c.fill_rect(5, 10, 6, 20, rd[1])
    c.vline(5, 10, 19, rd[3])
    c.set(5, 10, rd[4])
    # Seat cushion & wooden seat box (x=5..12, y=19..28)
    c.fill_rect(5, 19, 12, 28, dw[0])
    c.fill_rect(6, 19, 11, 21, rd[3])        # 3/4 red padded seat top
    c.hline(6, 11, 19, rd[4])
    c.hline(6, 11, 21, rd[1])
    c.fill_rect(3, 22, 11, 27, wd[2])        # lower booth wooden base skirt
    c.hline(4, 11, 22, wd[4])
    c.fill_rect(4, 24, 10, 26, dw[2])

    # Right Booth (facing left: seat x=51..57, backrest x=57..61, y=8..28)
    c.fill_rect(57, 8, 61, 28, dw[0])
    c.fill_rect(58, 9, 60, 27, wd[2])
    c.hline(58, 60, 8, cd[4])
    c.vline(58, 9, 26, wd[4])
    # Red vinyl padded backrest cushion (x=57..58, y=10..20)
    c.fill_rect(57, 10, 58, 20, rd[1])
    c.vline(57, 10, 19, rd[3])
    c.set(57, 10, rd[4])
    # Seat cushion & wooden seat box (x=51..58, y=19..28)
    c.fill_rect(51, 19, 58, 28, dw[0])
    c.fill_rect(52, 19, 57, 21, rd[3])
    c.hline(52, 57, 19, rd[4])
    c.hline(52, 57, 21, rd[1])
    c.fill_rect(52, 22, 60, 27, wd[2])
    c.hline(52, 59, 22, wd[4])
    c.fill_rect(53, 24, 59, 26, dw[2])

    # 3. Central Teppan-Inlaid Wooden Booth Dining Table (x=14..49, y=9..29)
    # Table legs & central stainless gas-pipe column under table (y=22..29)
    for lx in (16, 45):
        c.fill_rect(lx, 22, lx + 2, 29, dw[0])
        c.vline(lx + 1, 22, 28, wd[3])
    # Under-table brushed-steel burner housing & red gas ignition knob box (x=25..38, y=22..27)
    c.fill_rect(25, 22, 38, 27, st[0])
    c.fill_rect(26, 23, 37, 26, st[2])
    c.hline(26, 37, 23, st[4])
    c.fill_rect(28, 24, 30, 25, kr[0])       # air intake vent
    c.set(34, 24, rd[3])                     # red gas dial
    c.set(36, 24, st[6])                     # pilot indicator

    # Warm Polished Honey-Cedar Table Top Plane (x=14..49, y=9..21) + Skirt (y=21..23)
    _draw_top_plane(c, 14, 9, 49, 21, dw[0], fw[2], cd[4], cd[5], cd[6], wd[2], grain=True)
    c.fill_rect(14, 21, 49, 23, dw[0])
    c.hline(15, 48, 21, wd[4])
    c.hline(15, 48, 22, wd[2])

    # 4. Inlaid Seasoned Dark-Steel Griddle Plate (x=19..44, y=10..18)
    _draw_teppan_plate(c, 19, 10, 44, 18)

    # Two Sizzling Sauce-Drizzled Okonomiyaki Pancakes on the Teppan
    _draw_okonomiyaki_pancake(c, 25, 14, rx=4, ry=3, sauced=True)
    _draw_okonomiyaki_pancake(c, 37, 14, rx=4, ry=3, sauced=True)

    # Rising savory white steam wisps above the two sizzling pancakes (y=5..8)
    for sx, sy in ((24, 7), (25, 5), (36, 6), (38, 5)):
        c.set(sx, sy, wh[6])
        c.set_if_empty(sx + 1, sy + 1, cw[4])

    # Gleaming Metal Kote / Hera Spatulas resting on griddle & wooden table rim!
    # Spatula 1 (bottom-left of left pancake: blade x=20..22, y=16..17, wood handle x=17..19, y=18)
    c.fill_rect(20, 16, 21, 17, cw[5])
    c.set(19, 17, st[4])
    c.hline(17, 18, 18, cd[2])
    # Spatula 2 (top-right of right pancake: blade x=41..42, y=11..12, handle x=43..44, y=10)
    c.fill_rect(41, 11, 42, 12, cw[5])
    c.hline(43, 44, 10, cd[2])
    # Two small individual metal eating monja/kote spatulas & white plates on wooden border
    # Left diner small plate (x=15..17, y=12..14)
    c.fill_rect(15, 12, 17, 14, cw[3])
    c.fill_rect(15, 12, 16, 13, wh[6])
    # Right diner small plate & dark sauce pot (x=46..48, y=12..17)
    c.fill_rect(46, 15, 48, 17, cw[3])
    c.fill_rect(46, 15, 47, 16, wh[6])
    c.fill_rect(46, 10, 48, 13, bk[1])       # tiny tabletop sauce pot
    c.set(47, 10, bk[4])
    c.set(48, 9, cr[5])                      # brush handle sticking out

    c.save("jp-j13-okonomi-teppan-tb")


# ==============================================================================
# 2. jp-j13-okonomi-counter-g (64x32, 4x2, Class B)
# Unmanned long gleaming black-steel Osaka teppanyaki counter sizzling with
# okonomiyaki and yakisoba, metal hera spatulas and squeeze mayo bottles. NO people!
# ==============================================================================
def gen_okonomi_counter_g() -> None:
    c = Canvas(64, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    fw = P["floorwood"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    kr = P["kuro"]
    ib = P["ibushi"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    gr = P["green"]
    ch = P["cha"]
    pk = P["pink"]
    pv = P["pavement"]

    # 1. Ground contact shadows for counter body and 3 unmanned stools
    c.shadow_rect(2, 26, 61, 29, pv[0], pv[1])
    for sx in (13, 31, 49):
        c.shadow_oval(sx, 29.5, 4.5, 1.5, pv[0], pv[1])

    # 2. Main Osaka Teppanyaki Counter Body (x=2..61, y=6..28)
    # Front wooden customer eating ledge (x=2..61, y=16..20) wrapping around black-steel griddle
    _draw_top_plane(c, 2, 16, 61, 20, dw[0], fw[2], cd[4], cd[5], cd[6], wd[2], grain=True)

    # Rear & Central Massive Gleaming Black-Steel Teppan Griddle Deck (x=3..60, y=6..16)
    _draw_teppan_plate(c, 3, 6, 60, 16)
    # Extra gleaming specular polish streak on the black iron teppan
    c.line(6, 14, 13, 8, st[5])
    c.line(47, 14, 53, 8, st[4])

    # 3. Sizzling Osaka Teppan Feast Across the Griddle!
    # (A) Left: Finished Osaka Okonomiyaki with glossy sauce, mayo crosshatch & green aonori (cx=12, cy=11)
    _draw_okonomiyaki_pancake(c, 12, 11, rx=5, ry=3, sauced=True)

    # (B) Center-Left: Second Okonomiyaki mid-grill (golden cabbage & pork-belly top, cx=24, cy=11)
    _draw_okonomiyaki_pancake(c, 24, 11, rx=4, ry=3, sauced=False)

    # Two Large Chef Metal Hera / Teko Spatulas resting between pancakes & yakisoba (x=29..32, y=8..15)
    c.fill_rect(29, 11, 30, 13, wh[6])       # left big metal blade
    c.vline(29, 8, 10, dw[3])                # dark wooden grip
    c.fill_rect(31, 12, 32, 14, cw[4])       # right big metal blade
    c.vline(32, 9, 11, dw[3])

    # (C) Center-Right: Sizzling Heap of Osaka Yakisoba Noodles (x=34..46, y=8..14)
    c.fill_ellipse(40, 11.5, 6.0, 3.0, ch[2])
    for ny in range(9, 14):
        for nx in range(35, 46):
            dx = (nx - 40) / 5.5
            dy = (ny - 11.2) / 2.6
            if dx * dx + dy * dy <= 1.0:
                v = (nx * 3 + ny * 5) % 9
                if v in (0, 1):
                    c.set(nx, ny, or_[3])    # caramelized sauce-tossed noodle strand
                elif v == 2:
                    c.set(nx, ny, yl[3])     # golden noodle highlight
                elif v == 3:
                    c.set(nx, ny, gr[4])     # crisp green cabbage leaf
                elif v == 4:
                    c.set(nx, ny, pk[3])     # pork slice bit
                else:
                    c.set(nx, ny, ch[4])
    # Top pinch of bright crimson Beni-Shoga (pickled red ginger) crowning the yakisoba!
    c.fill_rect(39, 10, 41, 11, rd[4])
    c.set(40, 10, rd[5])

    # (D) Far-Right: Brushed Stainless Teppan Steaming Cloche Dome & Squeeze Mayo/Sauce Bottles (x=48..59)
    # Round silver steaming dome cover ("むし蓋", x=48..53, y=9..14)
    c.fill_ellipse(50.5, 11.8, 2.8, 2.0, st[2])
    c.fill_ellipse(50.5, 11.3, 2.5, 1.8, st[5])
    c.set(49, 10, wh[6])
    c.set(50, 10, wh[6])
    c.set(50, 9, rd[3])                      # heat-proof knob on dome top

    # Iconic Squeeze Mayo Bottle (cream + red cap) & Dark Sauce Squeeze Bottle (x=54..59, y=4..12)
    # Mayo squeeze bottle (x=54..56, y=4..11)
    c.fill_rect(54, 6, 56, 11, cr[5])
    c.vline(54, 6, 10, wh[6])
    c.set(55, 4, rd[4])                      # pointed red nozzle tip
    c.hline(54, 56, 5, rd[3])
    c.set(55, 8, rd[3])                      # tiny red Kewpie stripe
    # Okonomi dark sauce squeeze bottle (x=57..59, y=5..12)
    c.fill_rect(57, 7, 59, 12, dw[2])
    c.vline(57, 7, 11, ch[4])
    c.set(58, 5, yl[4])                      # yellow nozzle cap
    c.hline(57, 59, 6, yl[3])

    # Savory white steam wisps curling off hot griddle (y=2..5)
    for sx, sy in ((11, 4), (12, 3), (24, 4), (39, 4), (40, 2)):
        c.set(sx, sy, wh[6])
        c.set_if_empty(sx + 1, sy + 1, cw[4])

    # Small customer plates & chopsticks spaced cleanly along wooden front ledge (y=17..18)
    for px in (12, 30, 48):
        c.hline(px, px + 3, 17, wh[6])
        c.hline(px, px + 3, 18, cw[3])
        c.hline(px + 5, px + 7, 17, cr[4])   # wooden chopsticks

    # 4. Vertical Cedar-Slat Counter Front Wall (x=3..60, y=20..27)
    c.fill_rect(3, 20, 60, 27, dw[0])
    for x in range(4, 60):
        if x % 3 == 0:
            c.vline(x, 21, 26, dw[2])
        elif x % 3 == 1:
            c.vline(x, 21, 26, cd[3])
        else:
            c.vline(x, 21, 26, wd[3])
    c.hline(4, 59, 20, dw[1])                # overhang shadow under eating counter
    c.hline(3, 60, 27, kr[1])                # dark kickplate base

    # 5. Three Unmanned Round Red-Vinyl Osaka Counter Stools (cx=13, 31, 49, y=21..30)
    for sx in (10, 28, 46):
        # Chrome legs & horizontal footrest ring
        c.vline(sx + 1, 24, 29, st[4])
        c.vline(sx + 5, 24, 29, st[2])
        c.vline(sx + 3, 24, 30, st[5])
        c.hline(sx + 1, sx + 5, 27, st[3])
        # Padded crimson-red round vinyl seat cushion (y=21..24)
        c.fill_rect(sx, 21, sx + 6, 24, dw[0])
        c.fill_rect(sx + 1, 21, sx + 5, 22, rd[4])
        c.hline(sx + 1, sx + 4, 21, rd[5])
        c.hline(sx + 1, sx + 5, 23, rd[2])

    c.save("jp-j13-okonomi-counter-g")


# ==============================================================================
# 3. jp-j13-takoyaki-shop-win (64x48, 4x3, Class A)
# Unmanned cheerful red-and-yellow Osaka street takoyaki storefront window with
# dimpled iron ball-griddle, steaming octopus balls and bold shop banner. NO people!
# ==============================================================================
def gen_takoyaki_shop_win() -> None:
    c = Canvas(64, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    fw = P["floorwood"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    ib = P["ibushi"]
    st = P["steel"]
    gr = P["green"]
    ch = P["cha"]
    pv = P["pavement"]
    sn = P["stone"]

    # 1. Street-front contact shadow
    c.shadow_rect(2, 43, 61, 46, pv[0], pv[1])

    # 2. Storefront Timber Frame & Street Curb Plinth (x=3..60, y=3..45)
    c.fill_rect(3, 8, 60, 45, dw[0])
    # Timber side pillars (x=4..7 and x=56..59, y=11..43)
    for px in (4, 56):
        c.fill_rect(px, 11, px + 3, 43, wd[3])
        c.vline(px, 11, 43, cd[4])
        c.vline(px + 3, 11, 43, dw[2])
    # Stone street curb foundation (y=43..45)
    c.fill_rect(3, 43, 60, 45, sn[1])
    c.hline(4, 59, 43, sn[4])
    c.hline(4, 59, 44, sn[2])

    # 3. Cheerful Red-and-Yellow Striped Osaka Street Awning & Bold Shop Banner (y=1..13)
    # Sloped 3/4 red-and-yellow striped canvas canopy (x=2..61, y=7..13)
    c.fill_rect(2, 7, 61, 13, dw[0])
    for x in range(3, 61):
        stripe = ((x - 3) // 4) % 2
        if stripe == 0:
            c.vline(x, 8, 11, rd[3])
            c.set(x, 8, rd[4])
            c.set(x, 12, rd[2])
        else:
            c.vline(x, 8, 11, yl[4])
            c.set(x, 8, yl[5])
            c.set(x, 12, yl[3])
        # Scalloped valance bottom edge at y=13
        if (x // 2) % 2 == 0:
            c.set(x, 13, rd[2] if stripe == 0 else yl[3])
        else:
            c.set(x, 13, dw[0])

    # Rooftop Bold Osaka Yellow-and-Red Shop Signboard Banner ("元祖 たこ焼", x=9..54, y=1..9)
    c.fill_rect(9, 1, 54, 9, dw[0])
    c.stroke_rect(10, 2, 53, 8, rd[3])
    c.fill_rect(11, 3, 52, 7, yl[5])
    c.hline(11, 52, 3, cr[6])
    # Central cute red octopus crest medallion on the banner (x=28..35, y=2..8)
    c.fill_ellipse(31.5, 5.0, 3.8, 3.2, rd[3])
    c.fill_ellipse(31.5, 4.5, 3.0, 2.4, rd[4])
    c.set(30, 4, wh[6])                      # left eye
    c.set(33, 4, wh[6])                      # right eye
    c.hline(30, 33, 2, wh[6])                # tiny white hachimaki headband!
    # Bold crimson/dark brushstroke kanji glyphs flanking the octopus ("たこ" left, "やき" right)
    # Left glyphs (x=14..25, y=4..6)
    c.vline(15, 4, 6, dw[0])
    c.hline(14, 17, 4, dw[0])
    c.hline(16, 18, 6, rd[2])
    c.hline(21, 24, 4, dw[0])
    c.hline(21, 24, 6, dw[0])
    # Right glyphs (x=38..49, y=4..6)
    c.vline(40, 4, 6, dw[0])
    c.hline(39, 42, 5, dw[0])
    c.vline(46, 4, 6, dw[0])
    c.hline(45, 48, 4, rd[2])
    c.hline(45, 48, 6, dw[0])

    # Two Glowing Red-and-Yellow Chochin Lanterns hanging at left/right eaves (x=4..8, x=55..59, y=14..21)
    for lx in (4, 55):
        c.hline(lx + 1, lx + 3, 14, kr[1])
        c.fill_rect(lx, 15, lx + 4, 19, rd[3])
        c.fill_rect(lx + 1, 15, lx + 3, 19, rd[4])
        c.vline(lx + 2, 16, 18, yl[5])       # warm glowing core
        c.set(lx + 2, 17, dw[0])             # kanji stroke
        c.hline(lx + 1, lx + 3, 20, kr[1])
        c.set(lx + 2, 21, yl[4])

    # 4. Open Unmanned Takeout Service Window Interior (x=9..54, y=14..28)
    c.fill_rect(9, 14, 54, 28, dw[1])        # warm dark shop interior
    # Warm ceiling work lights casting amber glow
    for wx in (17, 31, 45):
        c.hline(wx - 1, wx + 1, 14, yl[5])
        c.hline(wx - 2, wx + 2, 15, or_[3])

    # Back wall vertical wooden price/menu tanzaku strips ("6個 450円", "8個 600円", "ねぎマヨ")
    for mx, col_bg in ((12, cr[6]), (16, yl[5]), (20, cr[6]), (24, yl[5]), (28, rd[4])):
        c.fill_rect(mx, 16, mx + 2, 20, col_bg)
        c.vline(mx + 1, 17, 19, dw[1] if col_bg != rd[4] else wh[6])

    # Right interior shelf holding stacked wooden boat trays ("舟皿 fune") & sauce jars (x=43..53, y=16..26)
    c.hline(42, 53, 21, cd[3])
    # Stacked pale cedar boat trays
    for sy in (17, 19):
        c.hline(44, 51, sy, cr[5])
        c.hline(45, 50, sy + 1, cd[5])
    # Large reserve okonomi sauce bottle & green aonori canister under shelf
    c.fill_rect(44, 22, 47, 26, ch[2])
    c.hline(44, 47, 22, rd[3])
    c.fill_rect(49, 23, 52, 26, gr[3])
    c.hline(49, 52, 22, st[5])

    # 5. Twin Dimpled Black Cast-Iron Takoyaki Ball-Griddles ("たこ焼き銅板/鉄板", x=11..41, y=21..28)
    c.fill_rect(11, 21, 41, 28, kr[0])
    c.stroke_rect(11, 21, 41, 28, st[2])
    c.vline(26, 21, 28, st[3])               # divider between left & right iron plates
    # Glowing gas flame peep-slots under the cast-iron plates at y=28
    for fx in range(13, 40, 4):
        if fx != 25:
            c.set(fx, 28, or_[4])
            c.set(fx + 1, 28, yl[5])

    # Rows of Plump Round Golden Takoyaki Octopus Balls sizzling in the dimpled iron wells!
    # Left griddle (x=13..24, y=22..26): 4x2 grid of freshly turned golden-crispy octopus balls
    for by in (22, 25):
        for bx in (13, 16, 19, 22):
            c.fill_rect(bx, by, bx + 1, by + 1, yl[4])
            c.set(bx, by, yl[5])             # top-left golden batter highlight
            c.set(bx + 1, by + 1, or_[3])    # toasted round underside

    # Right griddle (x=28..39, y=22..26): 4x2 grid of sauced, mayo-drizzled & aonori-dusted balls!
    for by in (22, 25):
        for bx in (28, 31, 34, 37):
            c.fill_rect(bx, by, bx + 1, by + 1, ch[2])
            c.set(bx, by, cr[6])             # creamy mayo dot
            c.set(bx + 1, by, gr[4])         # aonori green fleck

    # Pair of thin steel takoyaki turning picks ("千枚通し") resting on griddle rim (x=24..27, y=20..22)
    c.line(25, 22, 26, 19, wh[6])
    c.set(26, 19, cd[4])

    # Hot savory white steam wisps rising from the takoyaki griddles (y=17..20)
    for sx, sy in ((15, 19), (21, 18), (32, 19), (33, 17), (38, 19)):
        c.set(sx, sy, wh[6])
        c.set_if_empty(sx + 1, sy + 1, cw[4])

    # 6. Front Wooden Takeout Serving Counter Ledge (x=6..57, y=29..33)
    _draw_top_plane(c, 6, 29, 57, 33, dw[0], fw[2], cd[4], cd[5], cd[6], wd[2], grain=True)

    # Freshly packed wooden boat tray ("舟皿") of 6 steaming takoyaki waiting on counter right (x=42..52, y=27..30)
    c.fill_rect(42, 28, 52, 30, cd[4])
    c.hline(43, 51, 28, cr[5])
    for tx in (44, 46, 48, 50):
        c.set(tx, 28, ch[2])
        c.set(tx, 27, yl[4])
        c.set(tx + 1, 28, cr[6])
    c.set(51, 26, cr[6])                     # tiny bamboo toothpick flag!

    # Squeeze mayo & red pickled ginger jar on left counter corner (x=8..12, y=26..30)
    c.fill_rect(8, 27, 9, 30, cr[5])
    c.set(8, 26, rd[4])
    c.fill_rect(11, 28, 12, 30, rd[3])
    c.hline(11, 12, 27, st[5])

    # 7. Festive Red & Yellow Osaka Stall Apron Curtain ("腰幕", x=8..55, y=33..42)
    c.fill_rect(8, 33, 55, 42, rd[2])
    c.hline(8, 55, 33, dw[1])                # counter overhang shadow
    c.fill_rect(9, 34, 54, 41, rd[3])
    # Bold golden-yellow wave pattern & white circular crest panels along the red curtain
    for wx in range(9, 55):
        wy = 39 if ((wx // 3) % 2 == 0) else 40
        c.set(wx, wy, yl[5])
        c.set(wx, wy + 1, yl[3])
    for cx_panel in (16, 31, 46):
        c.fill_rect(cx_panel - 2, 35, cx_panel + 2, 38, wh[6])
        c.stroke_rect(cx_panel - 1, 35, cx_panel + 1, 38, rd[3])
        c.set(cx_panel, 36, dw[0])
        c.set(cx_panel, 37, dw[0])

    c.save("jp-j13-takoyaki-shop-win")


# ==============================================================================
# 4. jp-j13-monja-teppan-set (48x32, 3x2, Class B)
# Tokyo Tsukishima monjayaki steel griddle table showing a cabbage-ring dote
# batter wall, tiny metal monja-bera eating spatulas and sauce pitcher.
# ==============================================================================
def gen_monja_teppan_set() -> None:
    c = Canvas(48, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    fw = P["floorwood"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    kn = P["kinari"]
    kr = P["kuro"]
    yl = P["yellow"]
    or_ = P["orange"]
    ch = P["cha"]
    gr = P["green"]
    pk = P["pink"]
    rd = P["red"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(4, 27, 43, 30, pv[0], pv[1])

    # 2. Sturdy Tsukishima Wooden Table Legs & Steel Heat-Shield Burner Box (y=21..29)
    for lx in (6, 39):
        c.fill_rect(lx, 22, lx + 2, 29, dw[0])
        c.vline(lx + 1, 22, 28, wd[3])
        c.vline(lx + 2, 22, 28, dw[2])
    # Central brushed-stainless under-table heat box & brass gas valve (x=17..30, y=22..27)
    c.fill_rect(17, 22, 30, 27, st[0])
    c.fill_rect(18, 23, 29, 26, st[2])
    c.hline(18, 29, 23, st[4])
    for vx in (20, 22, 24):
        c.set(vx, 25, kr[0])                 # louver vents
    c.set(27, 24, yl[4])                     # brass burner knob

    # 3. 3/4 Honey-Cedar Wooden Table Frame (x=3..44, y=7..22)
    _draw_top_plane(c, 3, 7, 44, 21, dw[0], fw[2], cd[4], cd[5], cd[6], wd[2], grain=True)
    c.fill_rect(3, 21, 44, 22, dw[0])
    c.hline(4, 43, 21, wd[3])

    # 4. Wide Embedded Tokyo Tsukishima Steel Teppan Griddle (x=8..39, y=8..18)
    _draw_teppan_plate(c, 8, 8, 39, 18)

    # 5. Signature Tsukishima Monjayaki "Dote" (土手 — Chopped Cabbage Ring Dam + Liquid Batter Pool!)
    # Outer circular raised ring of chopped cabbage, corn, squid & sakura-ebi (cx=23.5, cy=13.0, rx=7.5, ry=4.0)
    for y in range(9, 18):
        for x in range(15, 33):
            dx = (x - 23.5) / 7.5
            dy = (y - 13.0) / 3.9
            d2 = dx * dx + dy * dy
            if 0.36 < d2 <= 1.02:
                # Textured chopped cabbage & seafood dote wall
                h = (x * 7 + y * 11) % 10
                if h in (0, 1, 2):
                    col = cr[5]              # chopped pale cabbage core
                elif h in (3, 4):
                    col = gr[4]              # green cabbage leaf shreds
                elif h == 5:
                    col = gr[5]              # pale spring cabbage highlight
                elif h == 6:
                    col = pk[4]              # pink sakura-ebi / mentaiko bit
                elif h == 7:
                    col = yl[5]              # sweet corn kernel
                else:
                    col = kn[3]              # toasted batter-coated shred
                c.set(x, y, col)
            elif d2 <= 0.36:
                # Inner crater pool of bubbling glossy amber-brown Worcestershire-dashi monja batter!
                b = (x + y * 3) % 6
                if b == 0:
                    col = cr[6]              # sizzling bubble highlight
                elif b in (1, 2):
                    col = ch[4]              # warm golden-brown dashi pool
                elif b == 3:
                    col = or_[3]             # caramelized bubbling edge
                else:
                    col = ch[3]
                c.set(x, y, col)

    # Gentle savory steam wisps rising from the hot dashi crater (y=4..7)
    c.set(22, 6, wh[6])
    c.set(23, 5, cw[4])
    c.set(26, 6, wh[6])

    # 6. Four Tiny Silver "Hagashi / Monja-Bera" Miniature Eating Spatulas around the Dote!
    # Top-left mini spatula (x=12..14, y=10..11)
    c.hline(13, 14, 10, wh[6])
    c.set(12, 9, st[4])
    # Bottom-left mini spatula (x=12..14, y=16..17)
    c.hline(13, 14, 16, wh[6])
    c.set(11, 17, st[5])
    # Bottom-right mini spatula (x=32..34, y=16..17)
    c.hline(32, 33, 16, wh[6])
    c.set(34, 17, st[5])
    # Top-right larger mixing spatula (x=31..33, y=9..10)
    c.fill_rect(31, 9, 32, 10, cw[5])
    c.set(33, 8, cd[3])

    # 7. Stainless Monja Batter Bowl / Pitcher & Worcestershire Sauce Cruet on Corner Rim
    # Stainless steel monja bowl with pouring spout on back-right (x=36..42, y=5..10)
    c.fill_ellipse(39.0, 8.0, 3.0, 2.2, st[1])
    c.fill_ellipse(39.0, 7.5, 2.6, 1.8, st[5])
    c.fill_rect(38, 7, 40, 8, cr[5])         # pale remaining batter/toppings inside bowl
    c.set(39, 7, pk[4])
    c.set(36, 7, wh[6])                      # pouring lip specular highlight

    # Dark Worcestershire sauce pitcher with red cap on back-left wooden corner (x=4..7, y=5..10)
    c.fill_rect(5, 6, 7, 10, dw[1])
    c.vline(5, 6, 9, ch[3])
    c.set(6, 5, rd[4])                       # red spout cap

    c.save("jp-j13-monja-teppan-set")


# ==============================================================================
# 5. jp-j13-kushikatsu-fryer (64x32, 4x2, Class B)
# Unmanned Shinsekai-style kushikatsu counter with golden deep-fried skewers on
# wire tray, stainless dipping-sauce tub ('No double dipping!') and fresh
# cabbage bowl. NO people!
# ==============================================================================
def gen_kushikatsu_fryer() -> None:
    c = Canvas(64, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    fw = P["floorwood"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    kr = P["kuro"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    gr = P["green"]
    fl = P["foliage"]
    ch = P["cha"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(2, 27, 61, 30, pv[0], pv[1])

    # 2. Two-Tier Osaka Shinsekai Counter Structure (x=2..61, y=7..28)
    # Rear stainless-steel commercial fry worktop (x=3..60, y=7..16)
    _draw_top_plane(c, 3, 7, 60, 16, st[0], st[2], st[3], st[4], st[6], st[1])
    # Front warm cedar customer counter ledge (x=2..61, y=16..20)
    _draw_top_plane(c, 2, 16, 61, 20, dw[0], fw[2], cd[4], cd[5], cd[6], wd[2], grain=True)

    # Lower wooden counter front wall with bold Shinsekai yellow/red placard (x=3..60, y=20..28)
    c.fill_rect(3, 20, 60, 28, dw[0])
    for x in range(4, 60):
        c.vline(x, 21, 27, cd[3] if (x % 3 == 1) else (wd[3] if x % 3 == 2 else dw[2]))
    c.hline(4, 59, 20, dw[1])
    c.hline(3, 60, 28, kr[1])

    # Front counter bold yellow-and-red Osaka warning sign ("二度づけ禁止!" plaque, x=24..39, y=21..26)
    c.fill_rect(24, 21, 39, 26, rd[2])
    c.fill_rect(25, 22, 38, 25, yl[5])
    # Red "NO" slash icon + crisp dark pixel text marks
    c.stroke_rect(26, 22, 28, 24, rd[3])
    c.set(27, 23, rd[4])
    for tx in (30, 32, 34, 36):
        c.vline(tx, 23, 24, dw[0])

    # 3. Left Section: Recessed Commercial Deep-Fryer Vat Bubbling with Golden Oil (x=5..21, y=8..14)
    c.fill_rect(5, 8, 21, 14, st[1])
    c.stroke_rect(5, 8, 21, 14, st[5])
    # Hot shimmering golden frying oil bed (x=6..20, y=9..13)
    for oy in range(9, 14):
        for ox in range(6, 21):
            v = (ox * 5 + oy * 7) % 8
            if v == 0:
                c.set(ox, oy, wh[6])         # lively frying oil bubble!
            elif v in (1, 2):
                c.set(ox, oy, yl[5])
            elif v in (3, 4):
                c.set(ox, oy, yl[4])
            else:
                c.set(ox, oy, or_[4])
    # Skewers actively frying in oil with bamboo tails resting on front rim (x=8, 11, 15, 18)
    for kx in (8, 11, 15, 18):
        c.fill_rect(kx, 10, kx + 1, 12, or_[3])
        c.set(kx, 10, cr[6])                 # sizzling bubble collar around panko
        c.vline(kx, 13, 15, cr[4])           # bamboo skewer stick protruding out

    # Rising hot fry-steam wisps above oil vat (y=4..6)
    c.set(10, 5, wh[6])
    c.set(11, 4, cw[4])
    c.set(16, 5, wh[6])

    # 4. Center Section: Chrome Wire Draining Tray Piled with Crispy Golden Kushikatsu! (x=23..41, y=8..14)
    c.fill_rect(23, 8, 41, 14, st[1])
    c.fill_rect(24, 9, 40, 13, cw[4])        # white oil-absorbent paper / bright rack grid
    for gx in range(24, 41, 2):
        c.vline(gx, 9, 13, st[4])            # chrome wire mesh bars
    c.stroke_rect(23, 8, 41, 14, st[6])

    # 6 Plump Golden Panko-Breaded Kushikatsu Skewers (lotus root, beef, shrimp, asparagus, quail egg)
    skewers = [
        (25, or_[3], yl[4]),
        (28, yl[4], yl[5]),
        (31, or_[4], yl[4]),
        (34, gr[4], yl[4]),                  # asparagus / shishito skewer peek!
        (37, or_[3], yl[5]),
    ]
    for kx, body_c, hi_c in skewers:
        c.fill_rect(kx, 9, kx + 1, 12, body_c)
        c.set(kx, 9, hi_c)
        c.set(kx, 11, hi_c)
        c.vline(kx, 13, 15, cr[5])           # pale bamboo handle pointing toward customer

    # 5. Center-Right: Communal Stainless Dipping-Sauce Tub ("二度づけ禁止" Tare Vat, x=43..51, y=8..14)
    c.fill_rect(43, 8, 51, 14, st[0])
    c.stroke_rect(43, 8, 51, 14, st[6])
    # Glossy rich dark-brown Worcestershire kushikatsu sauce filling the tub
    c.fill_rect(44, 9, 50, 13, dw[1])
    c.hline(45, 49, 9, ch[3])                # liquid meniscus highlight
    c.set(45, 10, wh[6])                     # glossy liquid reflection dot
    # Upright mini tabletop warning stand behind sauce tub (x=45..50, y=3..7)
    c.fill_rect(45, 3, 50, 6, rd[3])
    c.fill_rect(46, 4, 49, 5, yl[5])
    c.set(47, 4, dw[0])
    c.set(48, 5, rd[3])
    c.vline(47, 6, 7, st[4])

    # 6. Far-Right: Brimming Fresh Crisp Green Cabbage Bowl (x=53..59, y=8..14)
    c.fill_ellipse(56.0, 11.8, 3.2, 2.4, st[1])
    c.fill_ellipse(56.0, 11.2, 2.8, 2.0, cw[5])
    # Crisp wedge leaves of raw green cabbage overflowing the bowl
    c.fill_ellipse(56.0, 10.3, 2.5, 1.8, gr[3])
    c.set(55, 9, fl[5])
    c.set(56, 9, fl[6])
    c.set(57, 10, gr[5])
    c.set(54, 10, gr[4])
    c.set(56, 10, cr[6])                     # crisp white cabbage rib highlight

    # 7. Customer Ledge Details (Strictly UNMANNED: bamboo skewer disposal cup & frothy draft beer mug!)
    # Bamboo/wood spent-skewer cylinder cup (x=19..21, y=14..18)
    c.fill_rect(19, 15, 21, 18, cd[2])
    c.vline(19, 15, 17, cd[5])
    c.set(19, 14, cr[5])                     # spent skewer sticks peeking out
    c.set(20, 13, cr[4])
    # Frothy cold draft beer mug ("生ビール", x=40..42, y=14..18)
    c.fill_rect(40, 15, 42, 18, yl[4])
    c.vline(40, 15, 17, yl[5])
    c.hline(40, 42, 14, wh[6])               # snowy white beer foam head!
    c.set(43, 16, cw[4])                     # glass mug handle

    c.save("jp-j13-kushikatsu-fryer")


# ==============================================================================
# 6. jp-j13-teppan-condiment (48x32, 3x2, Class B)
# Compact wooden teppan condiment station holding dark okonomi sauce jar with
# brush, red-cap mayo bottle, green aonori shaker and bonito flake tin.
# ==============================================================================
def gen_teppan_condiment() -> None:
    c = Canvas(48, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    fw = P["floorwood"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    kn = P["kinari"]
    rd = P["red"]
    yl = P["yellow"]
    gr = P["green"]
    fl = P["foliage"]
    gl = P["glass"]
    ch = P["cha"]
    pk = P["pink"]
    pv = P["pavement"]

    # 1. Ground/tabletop contact shadow
    c.shadow_rect(4, 27, 43, 30, pv[0], pv[1])

    # 2. Compact 3/4 Cedar Wooden Teppan Condiment Caddy Box (x=5..42, y=13..28)
    # Sturdy dark wooden corner feet (y=27..28)
    c.fill_rect(6, 27, 9, 28, dw[0])
    c.fill_rect(38, 27, 41, 28, dw[0])

    # Raised wooden caddy side handle-ears (x=5..7 and x=40..42, y=12..26)
    c.fill_rect(5, 13, 42, 27, dw[0])
    # Recessed interior tray bed (x=7..40, y=14..20)
    c.fill_rect(7, 14, 40, 20, dw[2])
    c.hline(6, 41, 13, cd[5])                # back wooden rim highlight
    c.vline(6, 13, 21, cd[5])                # left side rim highlight
    c.vline(41, 13, 21, cd[3])               # right side rim
    # Wooden compartment dividers inside caddy
    for dx in (16, 25, 33):
        c.vline(dx, 14, 20, wd[3])

    # 3. Four Iconic Large Hero Okonomiyaki Condiments Standing in the Caddy!

    # (A) Slot 1 (x=8..15, y=6..19): Glossy Dark Okonomi Sauce Pot + Angled Wooden Basting Brush ("ソース壺とハケ")
    # Angled wooden sauce brush handle sticking out top-right of notched lid (x=13..16, y=5..9)
    c.line(12, 9, 15, 5, cd[5])
    c.line(13, 9, 16, 6, cd[3])
    c.set(16, 5, cr[6])
    # Plump glazed dark-brown ceramic/enamel sauce pot (x=8..14, y=9..19)
    c.fill_rect(8, 10, 14, 19, dw[0])
    c.fill_rect(9, 10, 13, 19, dw[2])
    c.fill_rect(9, 11, 11, 18, ch[2])        # rich brown glaze sheen
    c.vline(9, 11, 17, ch[4])                # ceramic specular highlight
    # Domed notched lid (x=8..14, y=9..10)
    c.hline(9, 13, 9, st[5])
    c.hline(8, 14, 10, st[3])
    c.set(11, 8, st[6])                      # lid knob
    # White paper "濃厚ソース" belly label (x=9..13, y=14..16)
    c.fill_rect(9, 14, 13, 16, cr[6])
    c.hline(10, 12, 15, rd[3])

    # (B) Slot 2 (x=18..24, y=4..19): Plump Soft Squeeze Mayonnaise Bottle with Red Nozzle Cap!
    # Pointed crimson nozzle cap (x=20..22, y=4..7)
    c.set(21, 4, rd[4])
    c.fill_rect(20, 5, 22, 7, rd[3])
    c.vline(20, 5, 7, rd[4])
    # Soft squeezable creamy-yellow mayo bottle body (x=18..24, y=8..19)
    c.fill_rect(18, 8, 24, 19, cr[3])
    c.fill_rect(19, 8, 23, 19, cr[6])
    c.vline(19, 8, 18, wh[6])                # soft plastic highlight
    c.vline(23, 9, 18, yl[5])                # warm cream mayo shadow side
    # Signature red crosshatch / lattice Kewpie band on middle (x=19..23, y=12..15)
    c.hline(19, 23, 12, rd[3])
    c.set(20, 13, rd[4])
    c.set(22, 13, rd[4])
    c.set(21, 14, rd[3])

    # (C) Slot 3 (x=27..32, y=7..19): Clear Glass Green Aonori Seaweed Shaker ("青のり")
    # Perforated stainless dome shaker cap (x=27..32, y=7..9)
    c.hline(28, 31, 7, wh[6])
    c.fill_rect(27, 8, 32, 9, st[5])
    c.hline(27, 32, 9, st[3])
    # Clear glass cylinder showing vibrant emerald-green aonori powder inside (x=27..32, y=10..19)
    c.fill_rect(27, 10, 32, 19, gl[2])
    c.fill_rect(28, 10, 31, 12, gl[5])       # upper clear glass airspace
    c.vline(28, 10, 12, wh[6])
    # Rich green powdered seaweed fill (y=12..19)
    c.fill_rect(28, 12, 31, 19, gr[2])
    c.fill_rect(28, 13, 30, 18, gr[3])
    c.set(28, 13, fl[5])
    c.set(29, 15, gr[4])
    c.set(30, 14, fl[4])
    c.vline(28, 13, 18, gr[4])               # glass highlight over green aonori

    # (D) Slot 4 (x=34..40, y=6..19): Square Bonito Flake Tin ("かつお節") with Peeking Shavings & Mini Tongs
    # Square brushed stainless & crimson-labeled canister (x=34..40, y=8..19)
    c.fill_rect(34, 8, 40, 19, st[1])
    c.fill_rect(35, 9, 39, 19, st[4])
    c.vline(35, 9, 18, st[6])
    # Slightly ajar hinged lid revealing fluffy pinkish-tan katsuobushi bonito flakes! (y=7..9)
    c.hline(34, 39, 7, st[6])
    c.hline(35, 39, 8, kn[4])                # fluffy bonito flakes peeking at top!
    c.set(36, 8, pk[4])
    c.set(38, 8, cr[5])
    # Traditional warm red & cream "かつお" canister front badge (x=35..39, y=12..16)
    c.fill_rect(35, 12, 39, 16, rd[2])
    c.fill_rect(36, 13, 38, 15, cr[6])
    c.set(37, 14, dw[0])
    # Tiny silver mini-tongs resting at top-right of bonito tin (x=39..41, y=5..8)
    c.line(39, 8, 41, 5, wh[6])
    c.set(41, 6, st[4])

    # 4. Front Wall of Wooden Caddy Box (x=5..42, y=20..26) with Grain & Brass Label Plate
    c.hline(6, 41, 20, cd[6])                # crisp 3/4 front wooden rim bevel!
    c.fill_rect(6, 21, 41, 26, cd[3])
    c.hline(6, 41, 21, cd[4])
    c.hline(6, 41, 26, wd[2])
    # Subtle wood grain streaks
    for gx in (9, 14, 31, 36):
        c.hline(gx, gx + 2, 23, wd[3])
    # Small brass/gold diner table-number plaque ("五番", x=21..26, y=22..25)
    c.fill_rect(21, 22, 26, 25, dw[1])
    c.fill_rect(22, 23, 25, 24, yl[4])
    c.set(22, 23, yl[5])
    c.set(24, 23, dw[1])

    c.save("jp-j13-teppan-condiment")


# ==============================================================================
# 7. jp-j13-octopus-neon-sgn (48x32, 3x2, Class A)
# Vibrant Osaka Dotonbori-style playful 3D bright-red cartoon octopus wall
# signboard mounted over a glowing yellow takoyaki plaque.
# ==============================================================================
def gen_octopus_neon_sgn() -> None:
    c = Canvas(48, 32)
    kr = P["kuro"]
    st = P["steel"]
    dw = P["darkwood"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    cr = P["cream"]
    kn = P["kinari"]
    pk = P["pink"]
    wh = P["white"]
    cw = P["coolwhite"]
    ch = P["cha"]
    pv = P["pavement"]

    # 1. Subtle wall-mount drop shadow at bottom
    c.shadow_rect(4, 29, 43, 30, pv[0], pv[1])

    # 2. Heavy Dark-Iron Wall Signboard Backing Frame & Brackets (x=3..44, y=11..29)
    # Top/side iron mounting brackets bolted to wall
    for bx in (6, 40):
        c.fill_rect(bx, 9, bx + 1, 11, st[2])
        c.set(bx, 9, st[5])
    # 3/4 thick dark steel lightbox casing (depth visible at top y=11..12 and sides)
    c.fill_rect(3, 11, 44, 29, kr[0])
    c.hline(4, 43, 11, st[4])                # 3/4 top metal casing plane!
    c.hline(4, 43, 12, kr[2])

    # 3. Glowing Osaka Dotonbori Yellow Takoyaki Plaque with Marquee Bulbs (x=4..43, y=13..28)
    # Bright red-orange neon outer border tube
    c.stroke_rect(4, 13, 43, 28, rd[3])
    c.stroke_rect(5, 14, 42, 27, or_[4])
    # Marquee bulb chase lights sparkling along outer neon frame
    for mx in range(6, 42, 4):
        c.set(mx, 14, wh[6])
        c.set(mx + 2, 27, yl[5])
    # Illuminated golden-yellow acrylic sign face (x=6..41, y=15..26)
    c.fill_rect(6, 15, 41, 26, yl[4])
    c.fill_rect(7, 16, 40, 25, yl[5])
    c.hline(8, 39, 16, cr[6])                # bright inner backlit glow!

    # Bold Osaka crimson-and-black brushstroke glyphs on Left ("たこ") & Right ("やき") of plaque!
    # Left bold character "た" (x=8..13, y=18..24)
    c.hline(8, 12, 19, dw[0])
    c.vline(10, 18, 24, dw[0])
    c.hline(11, 13, 21, rd[2])
    c.hline(11, 13, 23, rd[2])
    # Right bold character "焼" stylized (x=34..40, y=18..24)
    c.vline(35, 18, 24, rd[2])
    c.set(34, 20, or_[3])
    c.hline(37, 40, 19, dw[0])
    c.vline(38, 18, 22, dw[0])
    c.hline(37, 40, 21, dw[0])
    c.set(37, 24, dw[0])
    c.set(40, 24, dw[0])

    # 4. Playful 3D Bright-Red Sculpted Dotonbori Cartoon Octopus Relief! (x=11..36, y=1..26)
    # Back shadow of 3D octopus cast onto the yellow signboard
    c.fill_ellipse(24.5, 18.0, 9.5, 5.5, or_[2])

    # Eight Curling 3D Bright-Red Tentacles draping over the yellow plaque (y=13..25)
    tentacles = [
        # Far-left curling tentacle holding up a celebratory curl (x=11..17, y=13..20)
        [(18, 15), (16, 16), (14, 16), (12, 15), (11, 13), (12, 12)],
        # Lower-left tentacle gripping plaque face (x=14..20, y=17..24)
        [(19, 17), (17, 19), (16, 21), (15, 23), (16, 24)],
        # Center-left front curling tentacle (x=20..23, y=18..25)
        [(22, 18), (21, 20), (20, 22), (21, 24), (22, 25)],
        # Center-right front curling tentacle (x=25..28, y=18..25)
        [(26, 18), (27, 20), (28, 22), (27, 24), (26, 25)],
        # Lower-right tentacle (x=28..33, y=17..24)
        [(29, 17), (31, 19), (32, 21), (33, 23), (32, 24)],
        # Far-right raised waving tentacle holding a golden takoyaki ball on a pick! (x=30..36, y=11..16)
        [(30, 15), (32, 16), (34, 15), (36, 13), (35, 11)],
    ]
    for pts in tentacles:
        for px, py in pts:
            c.fill_rect(px - 1, py - 1, px + 1, py + 1, rd[1])
        for px, py in pts:
            c.fill_rect(px, py - 1, px + 1, py, rd[3])
            c.set(px, py - 1, rd[4])
        # Cream-pink suction cup dots on curled tentacle tips!
        tx, ty = pts[-1]
        c.set(tx, ty, cr[6])
        if len(pts) >= 3:
            mx, my = pts[-2]
            c.set(mx, my + 1, pk[4])

    # Tiny Golden Takoyaki Ball skewered on a pick held by the waving right tentacle! (x=35..38, y=7..10)
    c.fill_rect(35, 8, 37, 10, yl[4])
    c.set(35, 8, yl[5])
    c.hline(35, 37, 8, ch[2])                # glossy sauce cap on the ball
    c.set(36, 8, wh[6])                      # tiny mayo dot
    c.vline(36, 6, 7, cr[6])                 # bamboo toothpick

    # Plump 3D Spherical Glossy Crimson Octopus Head / Mantle (cx=23.5, cy=9.0, rx=7.2, ry=6.8)
    c.fill_ellipse(23.5, 9.2, 7.3, 6.8, rd[0])   # crisp dark crimson silhouette outline
    c.fill_ellipse(23.5, 9.0, 6.4, 6.0, rd[2])   # deep red body
    c.fill_ellipse(22.8, 8.2, 5.2, 4.8, rd[3])   # bright vibrant red midtone
    c.fill_ellipse(21.5, 6.5, 3.3, 2.8, rd[4])   # upper-left 3D spherical highlight
    c.fill_rect(20, 4, 21, 5, rd[5])             # glossy fiberglass specular shine
    c.set(20, 4, wh[6])

    # Twisted Traditional White Chef Headband ("ねじり鉢巻 hachimaki") tied across forehead! (y=5..7)
    c.hline(17, 30, 6, cw[3])
    c.hline(18, 29, 5, wh[6])
    for hx in range(19, 29, 3):
        c.set(hx, 5, rd[3])                  # festive red-and-white twisted rope pattern!
    # Knotted headband tie on left temple (x=15..17, y=5..7)
    c.set(16, 5, wh[6])
    c.set(15, 4, wh[6])
    c.set(15, 7, cw[4])

    # Big Expressive Cartoon Eyes (y=8..11) & Projecting Round Funnel Mouth ("口", y=11..14)
    # Left eye (x=19..21, y=8..10)
    c.fill_rect(19, 8, 21, 10, wh[6])
    c.fill_rect(20, 9, 21, 10, kr[0])
    c.set(20, 8, wh[6])
    # Right eye (x=26..28, y=8..10)
    c.fill_rect(26, 8, 28, 10, wh[6])
    c.fill_rect(26, 9, 27, 10, kr[0])
    c.set(27, 8, wh[6])

    # Cute projecting round cartoon octopus tube-mouth in center (x=22..25, y=11..14)
    c.fill_rect(22, 11, 25, 14, rd[1])
    c.fill_rect(22, 11, 25, 13, rd[4])
    c.hline(23, 24, 11, rd[5])
    c.fill_rect(23, 12, 24, 13, dw[0])       # dark hollow mouth opening

    c.save("jp-j13-octopus-neon-sgn")


# ==============================================================================
# 8. jp-j13-taiyaki-iron-st (48x32, 3x2, Class B)
# Warm nostalgic Japanese taiyaki street-shop counter with hinged black
# cast-iron fish-shaped waffle molds and golden red-bean taiyaki lined on a
# cooling rack.
# ==============================================================================
def gen_taiyaki_iron_st() -> None:
    c = Canvas(48, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    fw = P["floorwood"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    kr = P["kuro"]
    ib = P["ibushi"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    mp = P["maple"]
    ch = P["cha"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(3, 27, 44, 30, pv[0], pv[1])

    # 2. Warm Nostalgic Cedar Street-Shop Baking Counter Base (x=3..44, y=8..28)
    # 3/4 Top Counter Deck: Left stainless heat deck (x=3..27) + Right warm cedar wood counter (x=27..44)
    _draw_top_plane(c, 3, 8, 28, 18, st[0], st[2], st[3], st[4], st[6], st[1])
    _draw_top_plane(c, 27, 8, 44, 18, dw[0], fw[2], cd[4], cd[5], cd[6], wd[2], grain=True)

    # Lower Timber Stall Body (x=4..43, y=18..28)
    c.fill_rect(4, 18, 43, 28, dw[0])
    for x in range(5, 43):
        c.vline(x, 19, 27, cd[3] if (x % 3 == 0) else (wd[3] if x % 3 == 1 else dw[2]))
    c.hline(5, 42, 18, dw[1])                # counter lip shadow
    c.hline(4, 43, 28, kr[1])                # base plinth

    # Traditional Cream & Crimson Paper/Wood Shop Signboard on Front ("たい焼", x=7..21, y=20..26)
    c.fill_rect(7, 20, 21, 26, rd[2])
    c.fill_rect(8, 21, 20, 25, cr[6])
    # Tiny red sea-bream fish emblem on left + dark brush strokes ("たい") on right
    c.fill_rect(9, 22, 11, 23, rd[3])
    c.set(12, 22, rd[4])                     # little red fish tail!
    c.set(12, 24, rd[4])
    c.vline(15, 22, 24, dw[0])
    c.hline(14, 16, 22, dw[0])
    c.vline(18, 22, 24, dw[0])
    c.set(19, 23, dw[0])

    # Sliding wooden storage cabinet door on lower right front (x=26..41, y=20..26)
    c.stroke_rect(26, 20, 41, 26, dw[1])
    c.fill_rect(27, 21, 33, 25, wd[3])
    c.fill_rect(35, 21, 40, 25, wd[2])
    c.vline(34, 20, 26, dw[0])
    c.set(32, 23, dw[0])                     # recessed finger pull
    c.set(36, 23, dw[0])

    # 3. Hinged Black Cast-Iron Taiyaki Waffle Mold Stove ("連式たい焼き器", x=5..24, y=7..16)
    c.fill_rect(5, 8, 24, 16, kr[0])
    c.hline(6, 23, 8, ib[3])
    # Subtle glowing blue-orange gas burner peep line at base of iron stove (y=16)
    for gx in (8, 12, 16, 20):
        c.set(gx, 16, or_[4])
        c.set(gx + 1, 16, yl[5])

    # 3 Hinged Rectangular Cast-Iron Fish Mold Plates ("一丁焼き / 連式鋳物型"):
    # Mold 1 (x=6..10, y=9..14): Closed heavy black cast-iron hinged plate with raised ribs
    c.fill_rect(6, 9, 10, 14, kr[2])
    c.stroke_rect(6, 9, 10, 14, ib[3])
    c.hline(7, 9, 11, kr[0])
    c.hline(7, 9, 13, kr[0])
    c.vline(8, 15, 17, kr[1])                # front iron flip handle!

    # Mold 2 (x=12..16, y=8..14): OPEN cast-iron fish mold showing golden fish taiyaki & sweet anko!
    c.fill_rect(12, 7, 16, 9, kr[2])         # flipped-back upper iron lid at rear!
    c.hline(12, 16, 7, ib[4])
    c.fill_rect(12, 10, 16, 14, kr[1])       # lower open cast-iron cavity
    # Golden fish-shaped batter + dark red-bean anko dollop baking inside cavity (x=13..15, y=11..13)
    c.fill_rect(13, 11, 15, 13, yl[4])
    c.set(13, 11, yl[5])                     # fish head
    c.set(14, 12, mp[2])                     # sweet dark azuki red-bean anko filling!
    c.set(15, 11, or_[4])                    # fanned fish tail fin
    c.vline(14, 15, 17, kr[1])               # front iron handle

    # Mold 3 (x=18..22, y=8..14): OPEN cast-iron mold with freshly baked golden-brown fish taiyaki!
    c.fill_rect(18, 7, 22, 9, kr[2])
    c.hline(18, 22, 7, ib[4])
    c.fill_rect(18, 10, 22, 14, kr[1])
    c.fill_rect(19, 11, 21, 13, or_[3])
    c.hline(19, 20, 11, yl[5])               # crisp golden fish belly/head
    c.set(21, 13, yl[4])                     # fish tail fin
    c.vline(20, 15, 17, kr[1])               # front iron handle

    # Sweet warm steam puff above open cast-iron taiyaki molds (y=4..6)
    c.set(14, 5, wh[6])
    c.set(20, 4, wh[6])
    c.set(21, 5, cw[4])

    # 4. Stainless Batter Funnel ("チャッキリ chakkiri") & Azuki Anko Tray (x=24..28, y=5..14)
    # Conical stainless batter dispenser on mini stand (x=25..27, y=5..10)
    c.fill_rect(25, 5, 27, 7, st[5])
    c.vline(25, 5, 7, wh[6])
    c.set(26, 6, cr[5])                      # creamy wheat batter visible at top
    c.set(26, 8, st[4])                      # cone tip
    c.hline(25, 27, 9, st[2])                # wire rest ring
    # Small stainless pot of glossy dark red-bean anko paste (x=25..28, y=11..14)
    c.fill_rect(25, 11, 28, 14, st[3])
    c.fill_rect(26, 12, 27, 13, mp[1])       # dark sweet azuki bean paste
    c.set(26, 12, mp[3])

    # 5. Chrome Wire Cooling Rack Lined with Golden Fish-Shaped Taiyaki! (x=30..42, y=8..15)
    c.fill_rect(30, 9, 42, 15, dw[1])        # rack shadow on wood
    c.fill_rect(30, 8, 42, 14, cw[3])        # wire grid frame
    for wx in range(31, 42, 2):
        c.vline(wx, 9, 13, st[4])
    c.stroke_rect(30, 8, 42, 14, st[6])

    # Three plump golden-crust fish-shaped Taiyaki standing neatly in a row on the cooling rack!
    for fx in (31, 35, 39):
        # Rounded golden fish head/body (fx..fx+2, y=10..12) + flared tail fin at top-right (y=9)
        c.fill_rect(fx, 10, fx + 2, 12, or_[3])
        c.hline(fx, fx + 1, 10, yl[5])       # plump golden fish head & back highlight
        c.set(fx + 1, 11, yl[4])             # embossed scale belly highlight
        c.set(fx, 11, ch[2])                 # tiny toasted eye dot!
        c.set(fx + 2, 9, yl[4])              # cute upward fish tail fin!
        c.set(fx + 1, 12, mp[2])             # hint of dark sweet red-bean showing through seam!

    # Stack of white paper takeout sleeves at front-right corner (x=39..42, y=15..16)
    c.fill_rect(39, 15, 42, 16, wh[6])
    c.set(40, 15, rd[3])

    c.save("jp-j13-taiyaki-iron-st")


# ==============================================================================
# 9. jp-j13-okonomi-noren-ent (48x32, 3x2, Class A)
# Festive warm orange-and-brown okonomiyaki diner entrance noren curtain paired
# with a decorative giant wooden spatula plaque. Open walkthrough, NO people!
# ==============================================================================
def gen_okonomi_noren_ent() -> None:
    c = Canvas(48, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    fw = P["floorwood"]
    kw = P["kawara"]
    ib = P["ibushi"]
    kr = P["kuro"]
    sn = P["stone"]
    or_ = P["orange"]
    ch = P["cha"]
    rd = P["red"]
    yl = P["yellow"]
    cr = P["cream"]
    wh = P["white"]
    pv = P["pavement"]

    # 1. Ground contact shadows under left/right entrance posts (leaving center walkthrough clean)
    c.shadow_rect(2, 28, 12, 30, pv[0], pv[1])
    c.shadow_rect(37, 28, 45, 30, pv[0], pv[1])

    # 2. Open Inviting Walkthrough Interior Threshold (x=8..39, y=9..29 — ZERO people!)
    c.fill_rect(8, 9, 39, 28, kr[0])
    # Subtle warm amber interior ceiling glow peeking just behind the noren top
    c.hline(14, 36, 10, dw[2])
    # Clean stone & wood recessed doorway floor threshold at bottom (y=27..28)
    c.fill_rect(9, 27, 38, 28, sn[1])
    c.hline(10, 37, 27, sn[2])

    # 3. Traditional Tiled Shop Eave Canopy ("庇 hisashi", x=2..45, y=2..9)
    c.fill_rect(2, 2, 45, 8, kw[0])
    # Sloped kawara ceramic roof tile ribs
    for x in range(3, 45):
        if x % 3 == 0:
            c.vline(x, 3, 7, kw[4])
            c.set(x, 3, kw[6])               # top tile ridge highlight
        elif x % 3 == 1:
            c.vline(x, 3, 7, kw[2])
        else:
            c.vline(x, 3, 7, kw[1])
    c.hline(3, 44, 2, kw[5])                 # upper roof ridge flashing
    # Eave tile round end-caps ("軒丸瓦") along y=7 + cedar lintel beam at y=8..9
    for tx in range(3, 45, 3):
        c.set(tx, 7, ib[5])
    c.fill_rect(3, 8, 44, 9, dw[0])
    c.hline(4, 43, 8, cd[4])
    c.hline(4, 43, 9, wd[2])

    # 4. Left & Right Timber Entrance Pillars & Stone Plinths (x=3..8 and x=39..44, y=9..29)
    # Left wall & pillar section (wider slightly to mount the decorative giant wooden spatula!)
    c.fill_rect(3, 9, 12, 28, dw[0])
    c.fill_rect(4, 10, 11, 26, wd[2])
    c.vline(4, 10, 26, cd[4])
    c.vline(11, 10, 26, cd[3])
    c.fill_rect(3, 27, 12, 29, sn[1])        # left stone base block
    c.hline(4, 11, 27, sn[4])

    # Right timber pillar & warm lattice side trim (x=39..44, y=9..29)
    c.fill_rect(39, 9, 44, 28, dw[0])
    c.fill_rect(40, 10, 43, 26, wd[3])
    c.vline(40, 10, 26, cd[4])
    c.vline(42, 11, 25, dw[1])               # vertical timber groove
    c.fill_rect(39, 27, 44, 29, sn[1])       # right stone base block
    c.hline(40, 43, 27, sn[4])

    # Warm glowing amber entrance sconce lantern mounted on right pillar top (x=40..43, y=11..15)
    c.fill_rect(40, 11, 43, 15, dw[0])
    c.fill_rect(41, 12, 42, 14, yl[5])
    c.set(41, 12, cr[6])

    # 5. Decorative Giant Wooden Okonomiyaki Spatula Plaque ("巨大木製ヘラ看板", x=4..11, y=11..26)
    # Iconic wide beveled trapezoidal spatula blade at top (x=4..11, y=11..18)
    c.hline(5, 10, 11, cr[6])                # sharp beveled top scraping edge!
    c.fill_rect(4, 12, 11, 17, cd[4])
    c.fill_rect(5, 12, 9, 16, cd[5])         # warm golden keyaki/cedar blade face
    c.vline(4, 12, 17, cd[6])                # left blade bevel highlight
    c.vline(11, 12, 17, wd[2])               # right blade thickness shadow
    c.hline(5, 10, 18, cd[3])                # tapered blade shoulder
    # Bold crimson & dark brush emblem painted on the giant wooden spatula blade!
    c.fill_rect(6, 13, 9, 15, rd[3])
    c.set(7, 13, cr[6])
    c.set(8, 15, cr[6])
    c.set(7, 16, dw[0])
    # Sturdy tapered wooden spatula neck & rounded handle below (x=6..9, y=19..25)
    c.fill_rect(7, 19, 8, 21, cd[3])
    c.fill_rect(6, 21, 9, 25, wd[3])
    c.vline(7, 21, 24, cd[5])                # rounded wooden grip highlight
    c.set(7, 24, yl[5])                      # brass hanging rivet on handle end

    # 6. Festive 4-Panel Split Warm Orange & Chestnut-Brown Okonomiyaki Noren Curtain (x=13..38, y=10..21)
    # Bamboo hanging rod across top of doorway (x=13..38, y=10)
    c.hline(13, 38, 10, cr[4])
    for rx in range(15, 38, 6):
        c.set(rx, 10, wd[2])

    # 4 Split Fabric Noren Panels alternating warm burnt-orange and rich chestnut-brown!
    panels = [
        (14, 19, or_[2], or_[3], or_[4], True),   # Panel 1: Warm burnt orange
        (20, 25, ch[2], ch[3], ch[4], False),     # Panel 2: Rich chestnut brown
        (26, 31, or_[2], or_[3], or_[4], False),  # Panel 3: Warm burnt orange
        (32, 37, ch[2], ch[3], ch[4], True),      # Panel 4: Rich chestnut brown
    ]
    for x1, x2, c_dk, c_md, c_lt, is_crest in panels:
        c.fill_rect(x1, 11, x2, 20, c_md)
        c.vline(x1, 11, 19, c_lt)            # left fabric fold catch-light
        c.vline(x2, 11, 20, c_dk)            # right slit edge shadow
        c.hline(x1, x2 - 1, 20, c_lt)        # bottom hem catch-light
        c.hline(x1, x2, 21, dw[0])           # crisp bottom hem outline above open walkthrough

        if is_crest:
            # Crisp cream-white crossed-spatula / round okonomiyaki shop crest!
            if x1 < 20:
                # Left outer panel: crossed mini-hera crest
                c.line(x1 + 1, 14, x1 + 4, 17, cr[6])
                c.line(x1 + 4, 14, x1 + 1, 17, cr[6])
                c.set(x1 + 2, 13, wh[6])
                c.set(x1 + 3, 13, wh[6])
            else:
                # Right outer panel: traditional circular mon seal
                c.stroke_rect(x1 + 1, 14, x1 + 4, 17, cr[6])
                c.set(x1 + 2, 15, yl[5])
                c.set(x1 + 3, 16, cr[6])
        else:
            if x1 < 25:
                # Panel 2: Asymmetric Japanese brush hiragana "お"
                c.hline(x1 + 1, x1 + 3, 14, wh[6])
                c.vline(x1 + 2, 13, 18, wh[6])
                c.set(x1 + 1, 17, cr[6])
                c.hline(x1 + 3, x1 + 4, 16, wh[6])
                c.set(x1 + 4, 17, cr[6])
                c.set(x1 + 4, 13, cr[6])
            else:
                # Panel 3: Asymmetric Japanese brush kanji "焼"
                c.vline(x1 + 1, 13, 18, wh[6])
                c.set(x1 + 2, 15, cr[6])
                c.hline(x1 + 3, x1 + 4, 13, wh[6])
                c.hline(x1 + 3, x1 + 4, 15, wh[6])
                c.set(x1 + 3, 17, cr[6])
                c.set(x1 + 4, 18, wh[6])

    c.save("jp-j13-okonomi-noren-ent")


# ==============================================================================
# 10. jp-j13-grease-floor-mat (48x32, 3x2, Class C)
# Walkable ground decal of a dark perforated rubber commercial kitchen
# anti-fatigue drainage floor mat.
# ==============================================================================
def gen_grease_floor_mat() -> None:
    c = Canvas(48, 32)
    kr = P["kuro"]
    ap = P["asphalt"]
    ib = P["ibushi"]
    pv = P["pavement"]
    st = P["steel"]

    # Class C Flat Walkable Ground Decal Rules:
    # - Zero vertical front wall, zero tall cast drop shadow
    # - Clean beveled anti-trip rubber safety ramp rim lying flush on the floor (x=2..45, y=3..28)

    x1, y1, x2, y2 = 2, 3, 45, 28

    # 1. Outer 1px Flush Floor Contact Perimeter (rounded corners for molded rubber mat)
    c.fill_rect(x1, y1, x2, y2, kr[0])
    for cx_c, cy_c in ((x1, y1), (x2, y1), (x1, y2), (x2, y2)):
        c.set(cx_c, cy_c, TRANSPARENT)

    # 2. Molded Anti-Trip Sloped Safety Bevel Ramp Rim (2px wide sloped rubber border)
    # Top & Left beveled slopes catch top-left overhead kitchen light
    c.hline(x1 + 1, x2 - 1, y1 + 1, ap[4])
    c.hline(x1 + 2, x2 - 2, y1 + 2, ap[3])
    c.vline(x1 + 1, y1 + 1, y2 - 1, ap[4])
    c.vline(x1 + 2, y1 + 2, y2 - 2, ap[3])
    # Bottom & Right beveled slopes step smoothly into dark charcoal rubber shade
    c.hline(x1 + 2, x2 - 2, y2 - 2, ap[1])
    c.hline(x1 + 1, x2 - 1, y2 - 1, kr[1])
    c.vline(x2 - 2, y1 + 2, y2 - 2, ap[1])
    c.vline(x2 - 1, y1 + 1, y2 - 1, kr[1])

    # Diagonal miter bevel lines at all 4 molded rubber corners
    c.set(x1 + 1, y1 + 1, ib[4])
    c.set(x2 - 1, y1 + 1, ap[2])
    c.set(x1 + 1, y2 - 1, ap[2])
    c.set(x2 - 1, y2 - 1, kr[0])

    # 3. Main Flat Heavy-Duty Charcoal Rubber Mat Surface (x=5..42, y=6..25)
    for y in range(6, 26):
        for x in range(5, 43):
            # Subtle central culinary traffic sheen + grippy micro-textured rubber nibs
            dist_mid = abs(x - 23.5) / 19.0 + abs(y - 15.5) / 11.0
            if dist_mid < 0.75 and (x + y) % 2 == 0:
                c.set(x, y, ap[3])
            elif (x * 3 + y * 5) % 7 == 0:
                c.set(x, y, ib[2])           # raised anti-slip rubber nib dot
            else:
                c.set(x, y, ap[2])

    # Interlocking modular 3-section rubber seam grooves at x=17 and x=30 (3x2 tile modularity)
    for sx in (17, 30):
        for sy in range(5, 27):
            if sy % 2 == 0:
                c.set(sx, sy, kr[1])
            else:
                c.set(sx + 1, sy, kr[1])

    # 4. Regular Perforated Circular Anti-Fatigue Drainage Holes Grid!
    # 9 columns x 4 rows of crisp recessed drainage rings (3 columns per modular rubber tile)
    hole_xs = [7, 11, 14, 20, 23, 27, 33, 36, 40]
    hole_ys = [7, 12, 17, 22]

    for hy in hole_ys:
        for hx in hole_xs:
            # 2x2 drainage perforation:
            # Top-left pixel shows inner rubber ring thickness shadow (`kr[0]`)
            # Bottom-right pixels show kitchen floor stone/tile tone (`pv[2]`) & hole rim catch-light (`st[3]`/`ap[4]`)
            c.set(hx, hy, kr[0])             # top-left inner wall shadow of hole
            c.set(hx + 1, hy, kr[1])         # top-right inner wall shadow
            c.set(hx, hy + 1, pv[1])         # recessed drainage floor peek
            c.set(hx + 1, hy + 1, pv[2])     # recessed floor peek catching light
            # Subtle 1px rubber lip highlight along bottom/right edge of each molded hole
            c.set(hx + 1, hy + 2, ap[4] if hy < 22 else ap[3])
            c.set(hx + 2, hy + 1, ap[3])

    c.save("jp-j13-grease-floor-mat")


# ==============================================================================
# QA 4x Preview Sheet Builder
# ==============================================================================
ITEMS = [
    ("jp-j13-okonomi-teppan-tb", 4, 2, "B"),
    ("jp-j13-okonomi-counter-g", 4, 2, "B"),
    ("jp-j13-takoyaki-shop-win", 4, 3, "A"),
    ("jp-j13-monja-teppan-set", 3, 2, "B"),
    ("jp-j13-kushikatsu-fryer", 4, 2, "B"),
    ("jp-j13-teppan-condiment", 3, 2, "B"),
    ("jp-j13-octopus-neon-sgn", 3, 2, "A"),
    ("jp-j13-taiyaki-iron-st", 3, 2, "B"),
    ("jp-j13-okonomi-noren-ent", 3, 2, "A"),
    ("jp-j13-grease-floor-mat", 3, 2, "C"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 376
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
        "J13 Ramen, Izakaya, Sushi & Teppan - Batch j13_b05 Okonomiyaki, Monja, Takoyaki & Teppan (4x QA + 1x | fable-city.json)",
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
        sy = y0 + 12 + (280 - up.height) // 2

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

        short_label = name.replace("jp-j13-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_okonomi_teppan_tb()
    gen_okonomi_counter_g()
    gen_takoyaki_shop_win()
    gen_monja_teppan_set()
    gen_kushikatsu_fryer()
    gen_teppan_condiment()
    gen_octopus_neon_sgn()
    gen_taiyaki_iron_st()
    gen_okonomi_noren_ent()
    gen_grease_floor_mat()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
