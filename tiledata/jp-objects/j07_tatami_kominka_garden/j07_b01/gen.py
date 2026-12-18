#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J07 Tatami, Kominka & Japanese Garden — Batch j07_b01
(코타츠·난방·겨울 거실 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people (calico cat rear/tail in kotatsu-cat allowed)
  - Authentic 3/4 top-down orthographic RPG perspective (top surface + front face + contact shadow)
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

    def stroke_ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x_min = int(cx - rx - 1)
        x_max = int(cx + rx + 1)
        y_min = int(cy - ry - 1)
        y_max = int(cy + ry + 1)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    # Check if 4-neighbor is outside
                    out = False
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        ndx = (nx - cx) / max(rx, 0.5)
                        ndy = (ny - cy) / max(ry, 0.5)
                        if ndx * ndx + ndy * ndy > 1.0:
                            out = True
                            break
                    if out:
                        self.set(x, y, c)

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
# Shared helper: Kotatsu Drape Geometry & Wood Tabletop
# ==============================================================================
def _kotatsu_quilt_mask(w: int = 48, h: int = 32) -> list[tuple[int, int, str]]:
    """
    Returns pixels (x, y, zone) for a plush billowing 3/4 kotatsu comforter skirt.
    Zones: 'outline', 'back', 'left', 'right', 'front', 'hem'
    Tabletop sits at x=10..37, y=5..18.
    """
    pts: list[tuple[int, int, str]] = []
    for y in range(3, 29):
        if y < 6:
            # Back shoulder roll behind tabletop
            spread = (6 - y)  # y=3 -> 3, y=4 -> 2, y=5 -> 1
            xl = 9 - (3 - spread)
            xr = 38 + (3 - spread)
        elif y <= 18:
            # Side drapes flaring outward gently down toward the tatami floor
            t = (y - 6) / 12.0
            flare = int(round(2 + t * 5.0))  # 2px at top -> 7px flare at bottom
            xl = 10 - flare
            xr = 37 + flare
        else:
            # Front floor spread (y=19..28), gently rounding inward near bottom corners
            if y <= 24:
                xl, xr = 3, 44
            elif y == 25:
                xl, xr = 4, 43
            elif y == 26:
                xl, xr = 5, 42
            elif y == 27:
                # Scalloped drapery waves along floor hem
                xl, xr = 7, 40
            else:
                xl, xr = 10, 37

        for x in range(xl, xr + 1):
            # Scallop wave modulation on bottom hem (y=26..28)
            wave = int(round(math.sin((x - 6) * 0.55) * 0.9))
            eff_bot = 27 + (1 if wave > 0 and 10 <= x <= 37 else 0) - (1 if wave < 0 and (x < 9 or x > 38) else 0)
            if y > eff_bot:
                continue
            is_edge = (x == xl or x == xr or y == 3 or y == eff_bot)
            if is_edge:
                pts.append((x, y, "outline"))
            elif y == eff_bot - 1:
                pts.append((x, y, "hem"))
            elif y < 6:
                pts.append((x, y, "back"))
            elif x < 11 and y <= 20:
                pts.append((x, y, "left"))
            elif x > 36 and y <= 20:
                pts.append((x, y, "right"))
            else:
                pts.append((x, y, "front"))
    return pts


def _draw_kotatsu_tabletop(
    c: Canvas,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    tone: str = "oak",
) -> None:
    """
    Draws an orthographic 3/4 rectangular wooden kotatsu tabletop (tenban)
    with rich grain, rounded corners, mitered frame border, 1px front highlight,
    2px vertical slab front face, and cast shadow onto the quilt beneath.
    """
    if tone == "oak":
        out = P["wood"][1]
        slab_dk = P["wood"][2]
        slab_md = P["wood"][3]
        top_dk = P["cedar"][3]
        top_md = P["cedar"][4]
        top_lt = P["cedar"][5]
        top_hi = P["cedar"][6]
        grain = P["floorwood"][3]
    elif tone == "chestnut":
        out = P["darkwood"][1]
        slab_dk = P["wood"][1]
        slab_md = P["wood"][2]
        top_dk = P["wood"][3]
        top_md = P["wood"][4]
        top_lt = P["wood"][5]
        top_hi = P["cedar"][5]
        grain = P["cha"][3]
    else:  # dark walnut
        out = P["darkwood"][0]
        slab_dk = P["darkwood"][1]
        slab_md = P["darkwood"][2]
        top_dk = P["darkwood"][3]
        top_md = P["darkwood"][4]
        top_lt = P["darkwood"][5]
        top_hi = P["wood"][5]
        grain = P["darkwood"][2]

    # Top plane: y1..y2-2, front vertical slab: y2-1..y2
    ty2 = y2 - 2

    # Rounded top rectangle fill
    for y in range(y1, ty2 + 1):
        for x in range(x1, x2 + 1):
            if (x in (x1, x2)) and (y in (y1, ty2)):
                continue
            if x == x1 or x == x2 or y == y1:
                c.set(x, y, out)
            else:
                # Top-left lighting gradient + subtle wood grain planks
                base = top_lt if (x + y * 2 < x1 + y1 * 2 + 22) else top_md
                if (y - y1) in (3, 7, 10) and ((x + y * 3) % 5 != 0):
                    base = grain if base == top_md else top_md
                c.set(x, y, base)

    # Inner mitered frame groove (1px inset from border)
    c.hline(x1 + 2, x2 - 2, y1 + 1, top_hi)
    c.vline(x1 + 1, y1 + 2, ty2 - 1, top_hi)
    c.vline(x2 - 1, y1 + 2, ty2 - 1, top_dk)
    c.hline(x1 + 3, x2 - 3, y1 + 2, top_dk)

    # Diagonal sheen highlight near top-left
    for d in range(5):
        c.set(x1 + 4 + d, y1 + 3 + (d // 2), top_hi)
        c.set(x1 + 5 + d, y1 + 3 + (d // 2), top_hi)

    # 1px crisp front bevel edge at ty2
    c.hline(x1 + 1, x2 - 1, ty2, top_hi)
    c.set(x1 + 1, ty2, top_lt)
    c.set(x2 - 1, ty2, top_md)

    # 2px front vertical slab thickness (y2-1 .. y2)
    c.hline(x1 + 1, x2 - 1, y2 - 1, slab_md)
    c.vline(x1, y2 - 2, y2 - 1, out)
    c.vline(x2, y2 - 2, y2 - 1, out)
    c.hline(x1 + 1, x2 - 1, y2, out)


# ==============================================================================
# 1. jp-j07-kotatsu-mikan (48x32, 3x2, Class B)
# Warm Japanese kotatsu low table with plaid crimson-cream quilt blanket draped
# on sides, wooden tabletop holding woven basket of orange mikan tangerines
# and two green teacups. NO people.
# ==============================================================================
def gen_kotatsu_mikan() -> None:
    c = Canvas(48, 32)
    sh = P["kuro"][1]

    # Soft tatami contact shadow under billowing quilt skirt
    c.fill_ellipse(24.0, 27.2, 19.5, 3.2, sh)
    c.hline(8, 40, 29, sh)

    rd_out = P["maple"][0]
    rd_dk = P["maple"][2]
    rd_md = P["red"][2]
    rd_lt = P["red"][3]
    rd_hi = P["red"][4]

    cr_dk = P["cream"][2]
    cr_md = P["cream"][4]
    cr_lt = P["cream"][5]
    cr_hi = P["cream"][6]
    gd_md = P["yellow"][3]

    # Paint billowing crimson-and-cream tartan plaid quilt
    for x, y, zone in _kotatsu_quilt_mask():
        if zone == "outline":
            c.set(x, y, rd_out)
            continue

        # Warp plaid coordinates subtly along radial drape folds from table center (23.5, 11)
        dx = x - 23.5
        dy = max(1.0, y - 8.0)
        u = int(round(x - dx * 0.14))
        v = y

        v_band = (u % 6 == 0)
        v_thin = (u % 6 == 3)
        h_band = (v % 5 == 0)

        # Drapery fold shading (pleat valleys at regular radial intervals)
        pleat = math.sin(dx * 0.65)
        shade = 0
        if zone == "left":
            shade = 1
        elif zone == "right":
            shade = -1
        elif zone == "front":
            shade = 1 if pleat > 0.35 else (-1 if pleat < -0.4 else 0)
            if y <= 20:  # shadow directly beneath tabletop overhang
                shade = -1

        if v_band and h_band:
            col = cr_hi if shade >= 0 else cr_md
        elif v_band or h_band:
            col = cr_lt if shade > 0 else (cr_md if shade == 0 else cr_dk)
        elif v_thin:
            col = gd_md if shade >= 0 else rd_lt
        else:
            if zone == "hem":
                col = cr_md if (x % 2 == 0) else rd_lt
            else:
                col = rd_hi if shade > 0 else (rd_lt if shade == 0 else rd_dk)

        # Deepen fold creases on front skirt
        if zone == "front" and x in (13, 20, 28, 35) and y >= 20:
            col = rd_dk if not (v_band or h_band) else cr_dk
        c.set(x, y, col)

    # Cast drop shadow of tabletop onto quilt (y=19..20, x=10..38)
    for x in range(10, 38):
        if c.get(x, 19)[3] == 255:
            c.set(x, 19, rd_out)
        if c.get(x, 20)[3] == 255 and (x % 3 != 0):
            c.set(x, 20, rd_dk)
    for y in range(7, 19):
        if c.get(38, y)[3] == 255:
            c.set(38, y, rd_dk)

    # Honey-oak wooden tabletop (x=10..37, y=5..18)
    _draw_kotatsu_tabletop(c, 10, 5, 37, 18, tone="oak")

    # PROP 1: Woven bamboo mikan basket (x=14..24, y=7..14)
    # Basket shadow on wood
    c.fill_ellipse(19.5, 12.8, 5.5, 2.5, P["wood"][2])
    # Bamboo basket bowl & braided rim
    c.fill_ellipse(19.0, 11.8, 5.2, 2.6, P["straw"][2])
    c.stroke_ellipse(19.0, 11.8, 5.2, 2.6, P["wood"][1])
    c.fill_ellipse(19.0, 11.0, 4.4, 2.0, P["straw"][4])
    # Basket weave cross-dots on front rim
    for bx in range(15, 24, 2):
        c.set(bx, 13, P["straw"][4])
        c.set(bx + 1, 13, P["straw"][1])

    # Pile of plump bright-orange mikan tangerines inside basket
    mikans = [(16, 10), (19, 9), (22, 10), (18, 11), (21, 11), (19, 8)]
    for mx, my in mikans:
        c.fill_rect(mx - 1, my - 1, mx + 1, my + 1, P["orange"][3])
        c.set(mx - 1, my - 1, P["orange"][4])
        c.set(mx, my - 1, P["yellow"][4])  # specular
        c.set(mx + 1, my + 1, P["orange"][2])
        c.set(mx, my, P["foliage"][4])  # tiny green stem calyx dot
    # Re-touch top mikan crown so it pops cleanly
    c.set(19, 8, P["orange"][4])
    c.set(18, 8, P["yellow"][5])
    c.set(19, 9, P["foliage"][3])

    # One cute peeled mikan + orange peel flower resting beside basket (x=25..27, y=12..14)
    c.set(25, 13, P["orange"][3])
    c.set(26, 13, P["orange"][4])
    c.set(26, 12, P["yellow"][5])
    c.set(27, 13, P["cream"][5])

    # PROP 2: Two ceramic yunomi teacups of hot green sencha tea
    # Cup A (x=28..31, y=7..10) & Cup B (x=31..34, y=11..14)
    for cx0, cy0 in ((28, 7), (31, 11)):
        c.fill_rect(cx0, cy0 + 1, cx0 + 3, cy0 + 3, P["wood"][2])  # shadow
        c.fill_rect(cx0, cy0, cx0 + 2, cy0 + 3, P["cream"][5])
        c.vline(cx0 + 2, cy0, cy0 + 3, P["cream"][3])
        c.hline(cx0, cx0 + 2, cy0 + 3, P["stone"][2])
        # Bright emerald green tea surface at top ellipse
        c.set(cx0, cy0, P["cream"][6])
        c.set(cx0 + 1, cy0, P["foliage"][5])
        c.set(cx0 + 1, cy0 + 1, P["foliage"][4])
        c.set(cx0 + 2, cy0, P["cream"][4])

    c.save("jp-j07-kotatsu-mikan")


# ==============================================================================
# 2. jp-j07-kotatsu-cat (48x32, 3x2, Class B)
# Cozy mustard-olive quilted kotatsu table with wooden top, remote control and
# teapot on top, and a calico cat rear/tail peeking out from under the warm
# quilt hem. NO people.
# ==============================================================================
def gen_kotatsu_cat() -> None:
    c = Canvas(48, 32)
    sh = P["kuro"][1]

    # Floor contact shadow
    c.fill_ellipse(24.0, 27.2, 19.5, 3.2, sh)
    c.fill_ellipse(36.5, 28.5, 6.5, 2.2, sh)  # extra shadow under peeking cat

    ms_out = P["yellow"][0]
    ms_dk = P["yellow"][1]
    ms_md = P["yellow"][2]
    ms_lt = P["yellow"][3]
    ms_hi = P["yellow"][4]

    ol_dk = P["moss"][1]
    ol_md = P["moss"][2]
    ol_lt = P["moss"][3]
    ol_hi = P["moss"][4]

    # Draw mustard-and-olive diamond-quilted comforter
    for x, y, zone in _kotatsu_quilt_mask():
        # Slight upward arch in front-right hem (x=30..39) where calico cat crawls under
        cat_arch = 1 if (31 <= x <= 38 and y >= 21) else 0
        wy = y + cat_arch

        if zone == "outline":
            c.set(x, y, ol_dk if y >= 25 else ms_out)
            continue

        if zone == "hem":
            # Olive-sage piped border hem
            c.set(x, y, ol_hi if (x % 3 == 0) else ol_lt)
            continue

        # Diamond quilting stitch lattice + patchwork olive side/corner panels
        d1 = (x + wy) % 5 == 0
        d2 = (x - wy) % 5 == 0
        is_olive_patch = ((x < 13 or x > 34) and ((x // 5 + wy // 4) % 2 == 0))

        dx = x - 23.5
        pleat = math.sin(dx * 0.6)
        bright = (zone == "left") or (zone == "front" and pleat > 0.25 and y > 20)
        dark = (zone == "right") or (zone == "front" and (y <= 20 or pleat < -0.35))

        # Extra rounded highlight over the cat bulge (x=31..38, y=21..24)
        if 31 <= x <= 37 and 21 <= y <= 24:
            bright = True
            dark = False

        if is_olive_patch:
            if d1 and d2:
                col = ol_dk
            elif d1 or d2:
                col = ol_md
            else:
                col = ol_hi if bright else (ol_md if dark else ol_lt)
        else:
            if d1 and d2:
                col = P["cream"][5]  # little cream yarn quilt tuft knot
            elif d1 or d2:
                col = ms_md if not dark else ms_dk
            else:
                col = ms_hi if bright else (ms_md if dark else ms_lt)

        c.set(x, y, col)

    # Shadow under tabletop overhang
    for x in range(10, 38):
        if c.get(x, 19)[3] == 255:
            c.set(x, 19, ms_out)
        if c.get(x, 20)[3] == 255:
            c.set(x, 20, ms_dk)

    # Chestnut wooden tabletop (x=10..37, y=5..18)
    _draw_kotatsu_tabletop(c, 10, 5, 37, 18, tone="chestnut")

    # CALICO CAT REAR & CURLED TAIL peeking out from under front-right quilt hem!
    # Lifted quilt arch shadow pocket at x=30..38, y=24..25
    c.hline(31, 38, 24, ol_lt)
    c.hline(31, 38, 25, P["darkwood"][0])

    # Plump calico cat hindquarters / rump (x=32..38, y=25..29)
    cat_out = P["darkwood"][1]
    w_hi, w_lt, w_md = P["white"][6], P["white"][5], P["cream"][4]
    or_lt, or_md = P["orange"][4], P["orange"][3]
    sp_dk = P["darkwood"][2]

    # Rounded furry rump silhouette
    c.fill_rect(32, 25, 38, 28, w_lt)
    c.hline(33, 37, 29, cat_out)
    c.vline(31, 26, 28, cat_out)
    c.vline(39, 26, 28, cat_out)
    # Fur highlights + calico patches (bright orange patch on left hip, dark brown spot on right hip)
    c.fill_rect(32, 25, 34, 27, or_lt)
    c.set(32, 27, or_md)
    c.set(35, 25, w_hi)
    c.set(35, 26, w_hi)
    c.set(36, 26, w_lt)
    c.fill_rect(37, 25, 38, 27, sp_dk)
    # Two cute tucked hind paws peeking out (x=32..33 and x=37..38 at y=28..29)
    c.set(32, 28, w_hi)
    c.set(33, 28, P["pink"][4])  # tiny pink toe bean!
    c.set(37, 28, w_hi)
    c.set(38, 28, P["pink"][4])
    c.set(32, 29, cat_out)
    c.set(38, 29, cat_out)

    # Expressive S-curved calico tail curling out from rump center (35, 27) to right (x=36..44, y=24..29)
    tail_pixels = [
        (35, 27, w_hi),
        (36, 28, w_lt),
        (37, 29, or_lt),
        (38, 29, or_lt),
        (39, 29, or_md),
        (40, 28, w_hi),
        (41, 27, w_hi),
        (42, 26, sp_dk),
        (43, 25, sp_dk),
        (43, 24, or_lt),  # cute orange-and-brown tail tip curl!
        (42, 24, or_lt),
    ]
    # Outline around tail first so it reads crisply against shadow & floor
    for tx, ty, _ in tail_pixels:
        for nx, ny in ((tx - 1, ty), (tx + 1, ty), (tx, ty - 1), (tx, ty + 1)):
            if c.get(nx, ny)[3] == 0 or c.get(nx, ny) == sh:
                c.set(nx, ny, cat_out)
    for tx, ty, tcol in tail_pixels:
        c.set(tx, ty, tcol)

    # PROPS ON TABLETOP:
    # 1. TV Remote Control (x=13..16, y=10..15)
    c.fill_rect(13, 10, 16, 15, P["kuro"][1])
    c.fill_rect(13, 10, 15, 14, P["kuro"][3])
    c.set(13, 10, P["red"][4])     # red power button
    c.set(15, 10, P["green"][4])   # input button
    c.set(14, 12, P["blue"][4])    # channel rocker
    c.set(13, 13, P["white"][5])
    c.set(15, 13, P["white"][5])

    # 2. Glazed teal-celadon Kyusu teapot + matching teacup on bamboo coaster (x=22..34, y=7..14)
    # Coaster under teapot
    c.fill_ellipse(26.0, 11.5, 3.8, 2.0, P["straw"][2])
    # Round kyusu teapot body (x=23..29, y=7..12)
    c.fill_ellipse(26.0, 9.8, 3.0, 2.4, P["teal"][2])
    c.fill_ellipse(25.7, 9.4, 2.3, 1.8, P["teal"][3])
    c.set(25, 8, P["teal"][5])  # ceramic specular
    c.set(26, 8, P["straw"][4])  # wooden lid knob
    # Side wooden handle sticking out to back-right (x=29..31, y=8..9) & short spout at front-left (x=22, y=10)
    c.set(29, 8, P["wood"][4])
    c.set(30, 8, P["wood"][5])
    c.set(31, 7, P["wood"][3])
    c.set(22, 10, P["teal"][4])
    # Matching celadon teacup at x=31..33, y=11..13
    c.fill_rect(31, 11, 33, 13, P["teal"][3])
    c.set(31, 11, P["teal"][5])
    c.set(32, 11, P["yellow"][3])  # warm roasted hojicha tea inside
    c.hline(31, 33, 14, P["darkwood"][2])

    c.save("jp-j07-kotatsu-cat")


# ==============================================================================
# 3. jp-j07-kotatsu-navy (48x32, 3x2, Class B)
# Deep indigo-navy quilted kotatsu table with dark walnut square top, folded
# newspaper, cast-iron teapot and small snack bowl. NO people.
# ==============================================================================
def gen_kotatsu_navy() -> None:
    c = Canvas(48, 32)
    sh = P["kuro"][1]

    # Floor contact shadow
    c.fill_ellipse(24.0, 27.2, 19.5, 3.2, sh)
    c.hline(8, 40, 29, sh)

    nv_out = P["navy"][0]
    nv_dk = P["navy"][1]
    nv_md = P["navy"][2]
    nv_lt = P["navy"][3]
    nv_hi = P["navy"][4]
    bl_hi = P["blue"][4]
    st_dot = P["coolwhite"][4]

    # Deep indigo sashiko-quilted kotatsu blanket with cream inner lining trim
    for x, y, zone in _kotatsu_quilt_mask():
        if zone == "outline":
            c.set(x, y, nv_out)
            continue

        if zone == "hem":
            # Soft cream cotton inner lining peeking at bottom edge
            c.set(x, y, P["cream"][5] if (x % 2 == 0) else P["cream"][3])
            continue

        dx = x - 23.5
        pleat = math.sin(dx * 0.68)
        bright = (zone == "left") or (zone == "front" and pleat > 0.3 and y > 20)
        dark = (zone == "right") or (zone == "front" and (y <= 20 or pleat < -0.38))

        # Traditional Japanese sashiko stitch grid + subtle kasuri cross-tufts
        is_tuft = ((x % 5 == 2) and (y % 4 == 2))
        is_stitch = ((x % 5 == 2) and (y % 2 == 0)) or ((y % 4 == 2) and (x % 2 == 0))

        if is_tuft:
            col = st_dot if not dark else bl_hi
        elif is_stitch and not dark:
            col = bl_hi if bright else nv_hi
        else:
            col = nv_hi if bright else (nv_dk if dark else nv_lt)
            if zone == "front" and x in (14, 22, 30, 36) and y >= 21:
                col = nv_dk

        c.set(x, y, col)

    # Cast shadow of dark walnut tabletop onto navy quilt
    for x in range(10, 38):
        if c.get(x, 19)[3] == 255:
            c.set(x, 19, nv_out)
        if c.get(x, 20)[3] == 255:
            c.set(x, 20, nv_dk)

    # Rich dark walnut tabletop (x=10..37, y=5..18)
    _draw_kotatsu_tabletop(c, 10, 5, 37, 18, tone="walnut")

    # PROP 1: Folded morning newspaper (x=12..20, y=8..14)
    # Shadow
    c.hline(13, 21, 15, P["darkwood"][0])
    c.vline(21, 9, 14, P["darkwood"][0])
    # Folded multi-layer paper stack
    c.fill_rect(12, 8, 20, 14, P["white"][5])
    c.hline(12, 20, 8, P["white"][6])
    c.vline(12, 8, 14, P["white"][6])
    c.hline(12, 20, 14, P["coolwhite"][2])  # folded thickness bottom edge
    # Newspaper header bar, photo block, and grey column lines
    c.hline(13, 19, 9, P["navy"][2])  # masthead banner
    c.fill_rect(13, 11, 15, 12, P["blue"][3])  # printed photo
    c.set(14, 11, P["coolwhite"][4])
    for lx in (17, 19):
        c.vline(lx, 11, 13, P["coolwhite"][1])
    c.set(14, 13, P["coolwhite"][2])

    # PROP 2: Black cast-iron Tetsubin kettle on round straw trivet (x=22..28, y=6..13)
    c.fill_ellipse(25.5, 11.5, 3.4, 1.8, P["straw"][3])  # woven trivet
    c.fill_ellipse(25.5, 9.8, 3.0, 2.3, P["kuro"][1])
    c.stroke_ellipse(25.5, 9.8, 3.0, 2.3, P["kuro"][0])
    # Arare hobnail specular dots + lid + arched iron bail handle
    c.set(24, 9, P["kuro"][4])
    c.set(26, 9, P["kuro"][3])
    c.set(25, 10, P["kuro"][3])
    c.set(25, 8, P["yellow"][3])  # tiny bronze lid knob
    # Arched handle over top (y=6..8)
    c.hline(24, 27, 6, P["kuro"][2])
    c.set(23, 7, P["kuro"][1])
    c.set(28, 7, P["kuro"][1])
    c.set(22, 9, P["kuro"][2])  # short iron spout

    # PROP 3: Vermilion lacquer snack bowl of golden senbei rice crackers (x=30..35, y=10..15)
    c.fill_ellipse(32.5, 13.0, 3.0, 2.0, P["red"][1])
    c.stroke_ellipse(32.5, 13.0, 3.0, 2.0, P["darkwood"][0])
    c.fill_ellipse(32.5, 12.2, 2.4, 1.5, P["kuro"][1])  # black lacquer inside
    # Golden round senbei crackers with dark nori wrap
    c.fill_rect(31, 11, 32, 12, P["orange"][4])
    c.set(31, 11, P["yellow"][4])
    c.set(32, 12, P["kuro"][0])  # nori strip
    c.fill_rect(33, 11, 34, 12, P["orange"][3])
    c.set(33, 11, P["orange"][5])

    c.save("jp-j07-kotatsu-navy")


# ==============================================================================
# 4. jp-j07-irori-hearth (48x48, 3x3, Class A)
# Traditional sunken square wooden-framed irori hearth filled with pale ash,
# glowing red charcoal embers, wooden jizaikagi pothook hanging a black iron
# tetsubin kettle above, and skewered sweetfish grilling in ash. NO people.
# ==============================================================================
def gen_irori_hearth() -> None:
    c = Canvas(48, 48)
    sh = P["kuro"][1]

    # Floor contact shadow around outer wooden hearth curb (x=4..44, y=14..45)
    c.fill_rect(5, 43, 44, 45, sh)
    c.vline(44, 16, 44, sh)

    wd_out = P["darkwood"][0]
    wd_dk = P["darkwood"][2]
    wd_md = P["wood"][3]
    wd_lt = P["wood"][4]
    wd_hi = P["wood"][5]
    wd_sp = P["cedar"][5]

    # OUTER SUNKEN HEARTH TIMBER FRAME (robuchi): x=4..43, y=14..44
    # Top surfaces: back beam y=14..18 (5px), side beams x=4..9 & x=38..43,
    # front beam top surface y=37..41 (5px), front vertical timber curb face y=42..44 (3px)!
    c.fill_rect(4, 14, 43, 41, wd_lt)
    c.stroke_rect(4, 14, 43, 41, wd_out)

    # Wood grain + mitered corner joints on the 4 frame beams
    for y in range(15, 41):
        for x in range(5, 43):
            if 10 <= x <= 37 and 19 <= y <= 36:
                continue  # inner pit
            # Determine if horizontal plank (top/bottom beams) or vertical plank (left/right beams)
            in_left = (x - 4) < (y - 14) and (x - 4) < (41 - y) and x <= 9
            in_right = (43 - x) < (y - 14) and (43 - x) < (41 - y) and x >= 38
            if in_left or in_right:
                col = wd_hi if (in_left and x in (5, 7)) else (wd_md if in_right else wd_lt)
                if (y + x * 2) % 6 == 0:
                    col = wd_dk if in_right else wd_md
                # Miter seam lines at corners
                if (x - 4 == y - 14) or (x - 4 == 41 - y) or (43 - x == y - 14) or (43 - x == 41 - y):
                    col = wd_dk
            else:
                col = wd_hi if y in (15, 37) else wd_lt
                if (x + y * 3) % 7 == 0:
                    col = wd_md
                if y == 41:
                    col = wd_sp  # crisp 1px front bevel highlight!
            c.set(x, y, col)

    # Front vertical curb face of wooden hearth frame (y=42..44, 3px Class A vertical face)
    c.hline(5, 42, 42, wd_md)
    c.hline(5, 42, 43, wd_dk)
    c.hline(4, 43, 44, wd_out)
    c.vline(4, 41, 44, wd_out)
    c.vline(43, 41, 44, wd_out)
    # Subtle wood grain knots on front face
    for gx in (11, 19, 28, 36):
        c.set(gx, 42, wd_dk)
        c.set(gx + 1, 43, wd_out)

    # INNER SUNKEN PIT (x=10..37, y=19..36)
    c.stroke_rect(9, 18, 38, 37, wd_out)
    # 3/4 Inner North vertical pit wall (y=19..22, 4px deep drop into sunken hearth!)
    c.hline(10, 37, 19, P["darkwood"][1])
    c.hline(10, 37, 20, P["stone"][1])
    c.hline(10, 37, 21, P["stone"][2])
    c.hline(10, 37, 22, P["stone"][1])
    # Side pit shadow ledges
    c.vline(10, 19, 36, P["stone"][2])
    c.vline(37, 19, 36, P["stone"][3])

    # Raked pale grey-white ash bed (x=11..36, y=23..36)
    ash_sh = P["concrete"][3]
    ash_md = P["concrete"][4]
    ash_lt = P["concrete"][5]
    ash_hi = P["concrete"][6]
    for y in range(23, 37):
        for x in range(11, 37):
            # Subtle raked ash grooves (gotoku comb lines every 2 rows)
            if y == 23:
                col = ash_sh
            elif (y % 2 == 0) and ((x + y) % 5 != 0):
                col = ash_lt
            else:
                col = ash_md
            if 13 <= x <= 34 and 25 <= y <= 35 and (y % 2 == 1) and (x % 3 == 0):
                col = ash_hi
            c.set(x, y, col)

    # Warm firelight glow halo on surrounding ash (cx=23.5, cy=30.0)
    c.fill_ellipse(23.5, 30.2, 8.5, 4.5, P["cream"][3])
    c.fill_ellipse(23.5, 30.2, 6.8, 3.6, P["orange"][2])

    # CHARCOAL LOGS & GLOWING RED EMBERS in center pit (x=18..29, y=27..33)
    # Iron trivet ring (gotoku) half-buried in ash
    c.set(19, 28, P["kuro"][1])
    c.set(28, 28, P["kuro"][1])
    c.set(19, 32, P["kuro"][1])
    c.set(28, 32, P["kuro"][1])

    # Charred binchotan charcoal sticks + glowing red-orange-yellow core
    charcoal_pts = [
        (18, 30), (19, 29), (19, 31), (20, 32), (28, 29), (29, 30), (28, 31), (27, 32),
        (21, 28), (26, 28), (23, 33), (24, 33),
    ]
    for cx0, cy0 in charcoal_pts:
        c.set(cx0, cy0, P["kuro"][0])
    # Glowing ember bed
    c.fill_ellipse(23.5, 30.2, 4.5, 2.3, P["red"][2])
    c.fill_ellipse(23.5, 30.2, 3.4, 1.7, P["orange"][4])
    c.fill_ellipse(23.5, 30.0, 2.0, 1.0, P["yellow"][5])
    # Ember cracks & sparks
    for ex, ey, ecol in (
        (20, 30, P["red"][4]), (27, 30, P["red"][4]), (22, 29, P["orange"][5]),
        (25, 31, P["orange"][5]), (23, 30, P["white"][6]), (21, 31, P["red"][3]),
    ):
        c.set(ex, ey, ecol)

    # SKEWERED SWEETFISH (Ayu no Shioyaki) planted in the ash leaning toward the embers!
    # Left fish skewer (x=13..17, y=26..33)
    c.line(16, 33, 13, 26, P["straw"][4])  # bamboo skewer planted in ash
    # Silver-golden grilled fish body along skewer (13..15, 26..30)
    c.set(13, 26, P["steel"][5])  # tail fin
    c.set(12, 26, P["steel"][4])
    c.set(14, 27, P["orange"][4])  # golden grilled flank
    c.set(13, 27, P["steel"][6])   # silver belly highlight
    c.set(14, 28, P["orange"][3])
    c.set(15, 28, P["cream"][5])
    c.set(15, 29, P["steel"][4])   # head pointing toward fire
    c.set(14, 29, P["kuro"][1])    # tiny eye

    # Right fish skewer (x=30..34, y=26..33)
    c.line(31, 33, 34, 26, P["straw"][4])
    c.set(34, 26, P["steel"][5])  # tail fin
    c.set(35, 26, P["steel"][4])
    c.set(33, 27, P["orange"][4])
    c.set(34, 27, P["steel"][6])
    c.set(33, 28, P["orange"][3])
    c.set(32, 28, P["cream"][5])
    c.set(32, 29, P["steel"][4])
    c.set(33, 29, P["kuro"][1])

    # Front-left third fish skewer (x=15..18, y=32..36)
    c.line(18, 35, 14, 32, P["straw"][3])
    c.set(14, 32, P["steel"][5])
    c.set(15, 33, P["orange"][4])
    c.set(16, 33, P["cream"][5])
    c.set(16, 34, P["steel"][4])

    # OVERHEAD JIZAIKAGI POTHOOK & SUSPENDED CAST-IRON TETSUBIN KETTLE (y=0..26)
    # Smoked bamboo hanging pole descending from ceiling beam (x=23..25, y=0..12)
    for y in range(0, 13):
        c.set(23, y, P["wood"][2])
        c.set(24, y, P["straw"][3] if y % 4 != 0 else P["wood"][4])
        c.set(25, y, P["darkwood"][1])
    # Tension rope & carved wooden carp (koi fish) counterweight lever (x=19..29, y=8..11)
    c.line(27, 2, 27, 9, P["straw"][2])  # adjustment cord
    # Wooden koi lever body
    c.fill_rect(20, 9, 27, 11, P["rooftile"][3])
    c.hline(21, 26, 8, P["rooftile"][4])
    c.hline(21, 26, 11, P["darkwood"][1])
    # Koi tail fin on right (x=28..29, y=8..11) & head/eye on left (x=19..20)
    c.set(28, 9, P["rooftile"][4])
    c.set(29, 8, P["rooftile"][3])
    c.set(29, 11, P["rooftile"][2])
    c.set(19, 10, P["rooftile"][3])
    c.set(20, 9, P["yellow"][4])  # fish eye highlight!

    # Iron hook rod & kettle bail handle (y=12..19)
    c.vline(24, 12, 16, P["kuro"][2])
    c.set(23, 16, P["kuro"][3])
    # Wide arched iron bail handle of suspended kettle (x=19..28, y=15..20)
    c.hline(21, 26, 15, P["kuro"][2])
    c.set(20, 16, P["kuro"][2])
    c.set(27, 16, P["kuro"][1])
    c.vline(19, 17, 20, P["kuro"][1])
    c.vline(28, 17, 20, P["kuro"][0])

    # Large suspended black cast-iron Tetsubin / Chagama kettle (x=18..29, y=18..26)
    c.fill_ellipse(23.5, 22.2, 5.2, 3.6, P["kuro"][1])
    c.stroke_ellipse(23.5, 22.2, 5.2, 3.6, P["kuro"][0])
    # Wide flanged iron rim skirt around equator (hagama style, x=17..30, y=22)
    c.hline(17, 30, 22, P["kuro"][2])
    c.set(17, 22, P["kuro"][3])
    c.set(30, 22, P["kuro"][0])
    # Kettle upper shoulder sheen & wooden/bronze lid (x=21..26, y=18..20)
    c.fill_ellipse(23.5, 19.3, 3.2, 1.4, P["wood"][4])
    c.hline(22, 25, 19, P["cedar"][5])
    c.set(23, 18, P["yellow"][4])  # brass lid knob
    c.set(24, 18, P["orange"][3])
    # Iron specular highlights (top-left) + warm orange ember under-lighting (bottom)
    c.set(20, 20, P["kuro"][4])
    c.set(21, 20, P["kuro"][5])
    c.set(20, 21, P["kuro"][3])
    c.hline(21, 26, 25, P["orange"][2])  # warm firelight reflected on bottom of kettle!
    c.hline(22, 25, 25, P["orange"][3])
    # Kettle spout on left (x=16..18, y=20..21) + gentle wisps of white steam
    c.set(17, 20, P["kuro"][2])
    c.set(16, 19, P["kuro"][3])
    c.set(15, 17, P["white"][6])
    c.set(14, 15, P["coolwhite"][4])
    c.set(15, 14, P["white"][5])

    c.save("jp-j07-irori-hearth")


# ==============================================================================
# 5. jp-j07-chabudai-round (32x32, 2x2, Class B)
# Classic round dark-wood Showa folding chabudai low dining table set with
# barley tea pitcher, two rice balls on ceramic plate, and yellow takuan pickles.
# NO people.
# ==============================================================================
def gen_chabudai_round() -> None:
    c = Canvas(32, 32)
    sh = P["kuro"][1]

    # Floor contact shadow under four legs & table overhang
    c.fill_ellipse(15.5, 26.2, 12.2, 3.8, sh)

    wd_out = P["darkwood"][0]
    wd_dk = P["darkwood"][1]
    wd_md = P["darkwood"][3]
    wd_lt = P["cha"][3]
    wd_hi = P["cha"][4]
    wd_sp = P["cha"][5]

    # Four short Showa folding wooden legs
    # Back inner legs (glimpsed slightly darker behind front apron, x=8..9 and x=22..23, y=21..25)
    c.fill_rect(8, 22, 9, 25, wd_dk)
    c.fill_rect(22, 22, 23, 25, wd_dk)
    # Front left leg (x=5..7, y=20..28) & Front right leg (x=24..26, y=20..28)
    for lx in (5, 24):
        c.fill_rect(lx, 20, lx + 2, 28, wd_md)
        c.vline(lx, 20, 27, wd_lt if lx == 5 else wd_md)
        c.vline(lx + 2, 20, 28, wd_out)
        c.hline(lx, lx + 2, 28, wd_out)
        if lx == 5:
            c.vline(lx - 1, 21, 27, wd_out)

    # Round 3/4 elliptical tabletop:
    # Vertical molded apron skirt (cx=15.5, cy=15.5, rx=13.5, ry=9.2)
    c.fill_ellipse(15.5, 15.8, 13.5, 9.0, wd_out)
    c.fill_ellipse(15.5, 15.2, 13.0, 8.4, wd_dk)
    # Top polished Showa mahogany/urushi surface (cx=15.5, cy=13.6, rx=13.2, ry=8.4)
    cx, cy, rx, ry = 15.5, 13.6, 13.2, 8.4
    for y in range(4, 24):
        for x in range(2, 30):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.87:
                    # Outer rim bevel: bright on front-bottom & top-left, dark outline on outer edge
                    col = wd_out if y < 12 and x > 22 else (wd_sp if y >= 18 else wd_hi)
                else:
                    # Smooth wood grain horizontal bands + warm top-left urushi sheen
                    col = wd_lt if (dx + dy < 0.15) else wd_md
                    if (y % 3 == 0) and ((x + y * 2) % 5 != 0):
                        col = wd_hi if col == wd_lt else wd_lt
                    if -0.65 < dx < -0.15 and -0.65 < dy < -0.2:
                        col = wd_hi
                c.set(x, y, col)
    c.stroke_ellipse(cx, cy, rx, ry, wd_out)
    # Restore crisp 1px front-edge specular bevel along lower arc (y=20..22)
    for x in range(7, 25):
        for y in range(19, 23):
            if c.get(x, y) == wd_out and c.get(x, y - 1)[3] == 255 and c.get(x, y - 1) != wd_out:
                c.set(x, y - 1, wd_sp)

    # PROP 1: Chilled Mugicha (barley tea) glass pitcher + small cup (x=8..15, y=6..14)
    # Pitcher shadow
    c.fill_rect(8, 12, 13, 14, wd_dk)
    # Glass pitcher filled with amber barley tea (x=8..12, y=7..13)
    c.fill_rect(8, 8, 12, 13, P["orange"][2])
    c.fill_rect(9, 9, 11, 12, P["orange"][3])
    c.vline(8, 8, 12, P["glass"][5])   # glass wall highlight
    c.set(9, 9, P["white"][6])         # crisp specular reflection
    c.vline(12, 8, 12, P["orange"][1])
    # Dark pitcher lid & handle on left (x=7, y=8..11)
    c.hline(8, 12, 7, P["white"][5])   # retro white plastic/enamel cap
    c.hline(9, 11, 6, P["white"][6])
    c.vline(7, 8, 11, P["glass"][4])   # glass handle
    # Small glass cup of barley tea (x=14..16, y=8..11)
    c.fill_rect(14, 8, 16, 11, P["glass"][5])
    c.set(15, 9, P["orange"][3])
    c.set(15, 10, P["orange"][2])
    c.set(14, 8, P["white"][6])

    # PROP 2: Dark Bizen/Oribe stoneware plate with TWO crisp triangular Onigiri rice balls (x=15..26, y=11..17)
    c.fill_rect(15, 13, 26, 17, wd_dk)  # plate shadow
    c.fill_rect(15, 12, 26, 16, P["midori"][2])  # deep Oribe green glazed ceramic plate so white rice pops!
    c.stroke_rect(15, 12, 26, 16, P["midori"][1])
    c.hline(16, 25, 12, P["midori"][4])
    # Onigiri 1 (left: x=16..19, y=10..14) & Onigiri 2 (right: x=21..24, y=11..15) with 1px gap at x=20!
    for ox, oy in ((16, 10), (21, 11)):
        # Triangular plump white rice ball (1-2px apex -> 3px mid -> 4px base)
        c.hline(ox + 1, ox + 2, oy, P["white"][6])
        c.hline(ox + 1, ox + 2, oy + 1, P["white"][6])
        c.set(ox, oy + 2, P["white"][6])
        c.hline(ox + 1, ox + 2, oy + 2, P["white"][5])
        c.set(ox + 3, oy + 2, P["coolwhite"][3])
        c.hline(ox, ox + 3, oy + 3, P["white"][5])
        c.set(ox + 3, oy + 3, P["coolwhite"][2])
        # Crisp dark nori seaweed wrap at bottom center
        c.fill_rect(ox + 1, oy + 2, ox + 2, oy + 3, P["kuro"][0])

    # PROP 3: Small white dish with 3 bright yellow Takuan pickled radish slices (x=8..14, y=15..19)
    c.fill_ellipse(11.0, 17.5, 3.2, 2.0, wd_dk)
    c.fill_ellipse(11.0, 17.0, 3.0, 1.8, P["white"][5])
    c.set(9, 16, P["white"][6])
    # Three bright golden-yellow takuan rounds
    for tx, ty in ((9, 17), (11, 16), (12, 17)):
        c.set(tx, ty, P["yellow"][4])
        c.set(tx + 1, ty, P["yellow"][3])
    c.set(11, 16, P["yellow"][5])

    c.save("jp-j07-chabudai-round")


# ==============================================================================
# 6. jp-j07-kerosene-stove-jp (32x32, 2x2, Class B)
# Retro Japanese cylindrical cream-enamel kerosene room heater with glowing
# orange glass flame guard and silver aluminum kettle steaming on top grate.
# ==============================================================================
def gen_kerosene_stove_jp() -> None:
    c = Canvas(32, 32)
    sh = P["kuro"][1]

    # Floor contact shadow under circular drip tray
    c.fill_ellipse(15.5, 27.5, 12.0, 3.3, sh)

    cr_out = P["cream"][0]
    cr_dk = P["cream"][1]
    cr_md = P["cream"][3]
    cr_lt = P["cream"][5]
    cr_hi = P["cream"][6]

    st_out = P["steel"][0]
    st_dk = P["steel"][2]
    st_md = P["steel"][3]
    st_lt = P["steel"][5]
    st_hi = P["steel"][6]

    # Circular base drip pan (oki-dai, cx=15.5, cy=26.2, rx=11.2, ry=3.3)
    c.fill_ellipse(15.5, 26.5, 11.2, 3.2, cr_out)
    c.fill_ellipse(15.5, 26.0, 10.8, 2.9, cr_md)
    c.fill_ellipse(15.2, 25.8, 9.6, 2.3, cr_lt)
    c.stroke_ellipse(15.5, 26.2, 11.2, 3.2, cr_out)

    # Lower cream-enamel fuel tank skirt & front ignition dial panel (x=8..23, y=21..27)
    for y in range(21, 27):
        for x in range(8, 24):
            if x == 8 or x == 23:
                c.set(x, y, cr_out)
            elif x <= 11:
                c.set(x, y, cr_hi if x == 10 else cr_lt)
            elif x <= 19:
                c.set(x, y, cr_lt if y < 24 else cr_md)
            else:
                c.set(x, y, cr_dk)
    c.hline(9, 22, 27, cr_out)

    # Front control panel plate (x=11..20, y=23..26) with rotary dial & fuel indicator
    c.fill_rect(11, 23, 20, 26, P["kuro"][2])
    c.stroke_rect(11, 23, 20, 26, st_out)
    c.fill_rect(15, 24, 16, 25, cr_hi)  # white rotary flame control knob
    c.set(13, 24, P["red"][4])          # ignition switch button
    c.set(18, 25, P["green"][4])        # full fuel gauge indicator

    # GLOWING ORANGE GLASS FLAME CHAMBER & WIRE CAGE (x=8..23, y=13..21)
    for y in range(13, 22):
        for x in range(8, 24):
            if x in (8, 23):
                c.set(x, y, st_out)
            else:
                c.set(x, y, P["kuro"][1])

    # Warm orange-red-yellow catalytic burner core glowing inside glass cylinder
    c.fill_ellipse(15.5, 17.2, 5.8, 3.2, P["red"][2])
    c.fill_ellipse(15.5, 17.2, 4.6, 2.5, P["orange"][3])
    c.fill_ellipse(15.5, 17.2, 3.2, 1.8, P["orange"][4])
    c.fill_ellipse(15.5, 17.0, 2.0, 1.1, P["yellow"][5])
    c.set(15, 17, P["white"][6])  # incandescent mantle center
    c.set(16, 17, P["yellow"][5])

    # Warm orange bounce glow onto upper edge of lower cream skirt (y=22)
    c.hline(11, 20, 22, P["orange"][4])
    c.set(10, 22, P["cream"][4])
    c.set(21, 22, P["cream"][3])

    # Chrome safety guard wire bars across combustion cage (vertical struts + horizontal hoops)
    for gy in (15, 18, 20):
        c.hline(7, 24, gy, st_md)
        c.set(7, gy, st_dk)
        c.set(24, gy, st_out)
        c.set(9, gy, st_hi)
        c.set(10, gy, st_lt)
    for gx in (10, 13, 18, 21):
        for gy in range(13, 22):
            if gy not in (16, 17):  # keep center flame super bright and readable
                c.set(gx, gy, st_lt if gx < 16 else st_md)

    # Upper cream-enamel louvered crown & elliptical top grate (x=8..23, y=9..13)
    c.fill_rect(8, 10, 23, 13, cr_lt)
    c.vline(8, 10, 13, cr_out)
    c.vline(23, 10, 13, cr_out)
    c.vline(9, 10, 13, cr_hi)
    c.vline(22, 10, 13, cr_dk)
    # Vent slots around upper crown
    for vx in (11, 14, 17, 20):
        c.set(vx, 12, cr_dk)
        c.set(vx + 1, 12, P["orange"][3])  # warm internal glow peeking through vents!

    # Top elliptical stove grate (cx=15.5, cy=10.0, rx=7.5, ry=2.4)
    c.fill_ellipse(15.5, 10.0, 7.5, 2.4, st_dk)
    c.stroke_ellipse(15.5, 10.0, 7.5, 2.4, cr_out)
    c.fill_ellipse(15.5, 10.0, 5.8, 1.6, P["kuro"][1])

    # SILVER ALUMINUM KETTLE (Yakan) STEAMING ON TOP GRATE (x=9..21, y=2..10)
    # Kettle body (x=11..20, y=5..10)
    c.fill_ellipse(15.5, 8.0, 4.8, 2.6, st_md)
    c.stroke_ellipse(15.5, 8.0, 4.8, 2.6, st_out)
    c.fill_ellipse(15.0, 7.6, 3.6, 1.9, st_lt)
    c.set(13, 7, st_hi)
    c.set(14, 7, P["white"][6])  # bright metallic specular!
    c.set(13, 8, st_hi)
    # Kettle lid & knob
    c.hline(14, 17, 5, st_hi)
    c.set(15, 4, P["kuro"][1])   # black phenolic lid knob
    # Arched kettle handle with black heat-proof grip (y=2..5, x=13..18)
    c.hline(14, 17, 2, P["kuro"][1])
    c.set(15, 2, P["kuro"][3])
    c.vline(13, 3, 5, st_lt)
    c.vline(18, 3, 5, st_md)
    # Curved aluminum spout on left (x=9..11, y=5..8)
    c.set(10, 7, st_lt)
    c.set(9, 6, st_hi)
    c.set(9, 5, st_out)
    # Delicate white steam puffs rising from spout (x=5..8, y=1..5)
    c.set(8, 4, P["white"][6])
    c.set(7, 3, P["white"][5])
    c.set(6, 3, P["coolwhite"][4])
    c.set(7, 1, P["white"][6])
    c.set(5, 2, P["coolwhite"][3])

    c.save("jp-j07-kerosene-stove-jp")


# ==============================================================================
# 7. jp-j07-hibachi-ceramic (32x32, 2x2, Class B)
# Round blue-and-white glazed ceramic hibachi brazier filled with white ash,
# red glowing binchotan charcoal, and metal hibashi tongs resting across rim.
# ==============================================================================
def gen_hibachi_ceramic() -> None:
    c = Canvas(32, 32)
    sh = P["kuro"][1]

    # Floor contact shadow + round dark-wood trivet stand (kuroki-dai)
    c.fill_ellipse(15.5, 27.8, 10.8, 3.0, sh)
    c.fill_ellipse(15.5, 26.2, 9.5, 2.8, P["darkwood"][0])
    c.fill_ellipse(15.5, 25.8, 8.8, 2.3, P["darkwood"][3])
    # Three short carved wooden stand feet at bottom front
    for fx in (8, 15, 22):
        c.fill_rect(fx, 27, fx + 1, 28, P["darkwood"][1])
        c.set(fx, 27, P["wood"][4])

    bl_out = P["navy"][0]
    bl_dk = P["blue"][1]
    bl_md = P["blue"][2]
    bl_lt = P["blue"][3]
    bl_hi = P["blue"][4]

    cw_dk = P["coolwhite"][1]
    cw_md = P["coolwhite"][3]
    cw_lt = P["coolwhite"][5]
    wh_lt = P["white"][5]
    wh_hi = P["white"][6]

    # PLUMP BARREL-SHAPED BLUE & WHITE PORCELAIN BODY (y=9..26)
    for y in range(10, 27):
        # Barrel curve profile: widest around y=17..18 (rx=11.2), tapering to rx=9.0 at top/bottom
        t = (y - 18.0) / 8.5
        rx = 11.2 - 2.2 * (t * t)
        xl = int(round(15.5 - rx))
        xr = int(round(15.5 + rx))
        for x in range(xl, xr + 1):
            if x == xl or x == xr or (y == 26 and (x <= xl + 2 or x >= xr - 2)):
                c.set(x, y, bl_out)
                continue
            if y == 26:
                c.set(x, y, bl_dk)
                continue

            # Porcelain cylinder shading (luminous top-left glaze, cool shaded right)
            nx = (x - 15.5) / rx
            if nx < -0.45:
                base = wh_lt
            elif nx < 0.2:
                base = wh_hi if y <= 19 else wh_lt
            elif nx < 0.6:
                base = cw_lt
            else:
                base = cw_md if nx < 0.82 else cw_dk

            # Hand-painted cobalt sometsuke blue bands & karakusa scroll motifs!
            is_blue_band = (y in (14, 24))
            # Flowing karakusa wave & blossom motif across belly (y=16..22)
            wave_y = 19 + int(round(math.sin((x - 5) * 0.65) * 1.8))
            is_motif = (16 <= y <= 22) and (
                y == wave_y
                or (x in (9, 15, 21) and abs(y - 19) <= 1)
                or (x in (12, 18) and y == 17)
            )

            if is_blue_band:
                col = bl_lt if nx < 0.1 else (bl_md if nx < 0.6 else bl_dk)
            elif is_motif:
                col = bl_hi if nx < -0.2 else (bl_lt if nx < 0.35 else bl_md)
            else:
                col = base

            c.set(x, y, col)

    # Crisp glazed ceramic specular highlight on upper-left belly (x=7..9, y=15..18)
    c.vline(8, 15, 18, wh_hi)
    c.set(9, 15, wh_hi)
    c.set(9, 16, wh_hi)

    # 3/4 ELLIPTICAL PORCELAIN TOP RIM & WHITE ASH BOWL (cx=15.5, cy=10.5, rx=10.0, ry=4.6)
    c.fill_ellipse(15.5, 10.5, 10.2, 4.7, bl_out)
    c.fill_ellipse(15.5, 10.5, 9.5, 4.1, wh_lt)
    c.stroke_ellipse(15.5, 10.5, 9.5, 4.1, bl_lt)
    # Highlight along front porcelain lip
    for x in range(9, 23):
        if c.get(x, 14) != bl_out:
            c.set(x, 14, wh_hi if x < 18 else cw_lt)

    # Inner bowl opening filled with fine white wood ash (cx=15.5, cy=10.5, rx=7.8, ry=3.0)
    c.fill_ellipse(15.5, 10.5, 7.8, 3.0, P["concrete"][4])
    c.fill_ellipse(15.5, 10.7, 7.2, 2.5, P["white"][4])
    c.fill_ellipse(15.2, 10.8, 5.8, 2.0, P["white"][5])
    # Inner North wall shadow of porcelain rim above ash (y=8)
    c.hline(10, 21, 8, cw_dk)

    # GLOWING RED BINCHOTAN CHARCOAL EMBERS nestled in white ash (x=12..18, y=9..12)
    c.fill_ellipse(15.0, 10.6, 3.4, 1.5, P["cream"][4])  # warm glow on ash
    # Three glowing charcoal sticks
    c.fill_rect(13, 10, 17, 11, P["red"][3])
    c.set(12, 10, P["kuro"][0])
    c.set(17, 11, P["kuro"][1])
    c.set(14, 9, P["kuro"][0])
    c.set(14, 10, P["orange"][4])
    c.set(15, 10, P["yellow"][5])
    c.set(16, 10, P["orange"][5])
    c.set(15, 11, P["red"][4])

    # METAL HIBASHI CHARCOAL CHOPSTICKS/TONGS resting diagonally across right rim (x=17..27, y=6..12)
    # Pair of slender iron-and-brass rods resting from ash (18, 11) out past upper-right rim (26, 6)
    c.line(18, 11, 25, 6, P["steel"][2])
    c.line(19, 12, 26, 7, P["steel"][4])
    c.set(18, 11, P["steel"][5])  # hot tips near embers
    c.set(19, 12, P["steel"][5])
    # Brass grip finials at top-right ends (25,6) and (26,7)
    c.set(25, 6, P["yellow"][4])
    c.set(26, 5, P["kuro"][0])
    c.set(26, 7, P["yellow"][4])
    c.set(27, 6, P["kuro"][0])

    c.save("jp-j07-hibachi-ceramic")


# ==============================================================================
# 8. jp-j07-zabuton-stack (32x32, 2x2, Class B)
# Neat stack of four plush square Japanese zabuton floor cushions in crimson,
# indigo, mustard, and sage fabrics with corner tassels.
# ==============================================================================
def _draw_zabuton_layer(
    c: Canvas,
    x1: int,
    y_top: int,
    x2: int,
    depth_top: int,
    thick: int,
    ramp: list[RGBA],
    show_full_top: bool = False,
) -> None:
    """
    Draws one plush 3/4 square zabuton cushion layer with rounded side bolsters,
    center seam crease, optional top brocade & tuft, and corner silk tassels.
    ramp = [outline, dark, mid, light, highlight]
    """
    c_out, c_dk, c_md, c_lt, c_hi = ramp
    y_front_top = y_top + depth_top
    y_bot = y_front_top + thick

    # Top plane (visible completely on top cushion, or 1-2px shoulder rim on lower cushions)
    for y in range(y_top, y_front_top + 1):
        for x in range(x1, x2 + 1):
            if (x in (x1, x2)) and (y == y_top):
                continue
            if y == y_top or x == x1 or x == x2:
                c.set(x, y, c_out)
            else:
                # Soft pillow puff curvature (brightest toward upper-left pillow dome)
                dist_edge = min(x - x1, x2 - x, y - y_top, y_front_top - y + 2)
                if dist_edge >= 3 and (x + y < x1 + y_top + 16):
                    col = c_hi
                elif x > (x1 + x2) // 2 + 4:
                    col = c_md
                else:
                    col = c_lt
                # Subtle woven brocade dots on top surface
                if show_full_top and ((x + y) % 4 == 0) and (x1 + 3 <= x <= x2 - 3) and (y_top + 2 <= y <= y_front_top - 1):
                    col = c_hi if col != c_hi else c_lt
                c.set(x, y, col)

    # Plump front bolster face (y_front_top .. y_bot)
    for y in range(y_front_top, y_bot + 1):
        for x in range(x1, x2 + 1):
            if (x in (x1, x2)) and (y == y_bot):
                continue
            if x == x1 or x == x2 or y == y_bot:
                c.set(x, y, c_out)
            elif y == y_front_top:
                # Rounded front crest highlight
                c.set(x, y, c_hi if x < (x1 + x2) // 2 + 3 else c_lt)
            elif y == y_front_top + (thick // 2):
                # Side seam piping along center of bolster
                c.set(x, y, c_md if (x % 2 == 0) else c_lt)
            elif y == y_bot - 1:
                c.set(x, y, c_dk)
            else:
                c.set(x, y, c_md if x <= (x1 + x2) // 2 + 2 else c_dk)

    # Crisp white/cream silk corner tassels (fusa) at front-left and front-right corners!
    c.set(x1, y_front_top + 1, P["cream"][6])
    c.set(x1 - 1, y_front_top + 2, P["cream"][5])
    c.set(x2, y_front_top + 1, P["cream"][5])
    c.set(x2 + 1, y_front_top + 2, P["cream"][4])

    if show_full_top:
        # Back-left and back-right corner silk tassels
        c.set(x1, y_top + 1, P["cream"][6])
        c.set(x2, y_top + 1, P["cream"][5])
        # Center cross-stitch silk tuft dimple (nakatoji)
        mx = (x1 + x2) // 2
        my = (y_top + y_front_top) // 2
        c.fill_rect(mx - 1, my, mx + 1, my + 1, c_dk)
        c.set(mx, my, P["cream"][6])
        c.set(mx - 1, my, P["cream"][4])
        c.set(mx + 1, my, P["cream"][4])


def gen_zabuton_stack() -> None:
    c = Canvas(32, 32)
    sh = P["kuro"][1]

    # Floor contact shadow under bottom cushion
    c.fill_rect(5, 27, 27, 29, sh)
    c.set(4, 28, sh)
    c.set(28, 28, sh)

    # 1. Bottom cushion: Deep Indigo (x=5..26, front bolster y=23..27)
    indigo_ramp = [P["navy"][0], P["navy"][1], P["navy"][2], P["navy"][3], P["blue"][4]]
    _draw_zabuton_layer(c, 5, 16, 26, depth_top=7, thick=4, ramp=indigo_ramp, show_full_top=False)

    # Cast shadow from Layer 2 onto Layer 1
    c.hline(6, 25, 23, P["navy"][0])

    # 2. Second cushion: Sage Green (shifted 1px right for organic stacked charm: x=6..27, front y=19..23)
    sage_ramp = [P["midori"][0], P["midori"][2], P["midori"][4], P["midori"][5], P["midori"][6]]
    _draw_zabuton_layer(c, 6, 12, 27, depth_top=7, thick=4, ramp=sage_ramp, show_full_top=False)
    c.hline(6, 26, 19, P["midori"][1])

    # 3. Third cushion: Warm Mustard Gold (x=5..26, front y=15..19)
    mustard_ramp = [P["yellow"][0], P["yellow"][1], P["yellow"][2], P["yellow"][3], P["yellow"][4]]
    _draw_zabuton_layer(c, 5, 8, 26, depth_top=7, thick=4, ramp=mustard_ramp, show_full_top=False)
    c.hline(6, 25, 15, P["yellow"][1])

    # 4. Top cushion: Rich Crimson / Plum (x=5..26, full 3/4 top y=3..11 + front bolster y=11..15)
    crimson_ramp = [P["maple"][0], P["maple"][2], P["red"][2], P["red"][3], P["red"][4]]
    _draw_zabuton_layer(c, 5, 3, 26, depth_top=8, thick=4, ramp=crimson_ramp, show_full_top=True)

    c.save("jp-j07-zabuton-stack")


# ==============================================================================
# 9. jp-j07-zaisu-low-table (48x32, 3x2, Class B)
# Low wooden fumizukue writing desk with open paperback bunkobon book, brass
# lamp, wooden zaisu legless floor chair tucked in front. NO people.
# ==============================================================================
def gen_zaisu_low_table() -> None:
    c = Canvas(48, 32)
    sh = P["kuro"][1]

    wd_out = P["darkwood"][0]
    wd_dk = P["darkwood"][2]
    wd_md = P["wood"][3]
    wd_lt = P["wood"][4]
    wd_hi = P["wood"][5]
    wd_sp = P["cedar"][5]

    # Floor contact shadow under low fumizukue desk (x=5..43, y=20..22)
    c.fill_rect(6, 20, 43, 22, sh)
    # Dark recessed knee-well shadow under center of desk (x=16..31, y=14..20)
    c.fill_rect(16, 14, 31, 20, P["darkwood"][1])

    # FUMIZUKUE WRITING DESK:
    # 1. Left & Right drawer pedestals (x=6..16 and x=32..41, y=14..21)
    for px1, px2 in ((6, 16), (32, 41)):
        c.fill_rect(px1, 14, px2, 21, wd_md)
        c.stroke_rect(px1, 14, px2, 21, wd_out)
        # Upper & lower shallow drawer fronts
        c.stroke_rect(px1 + 1, 15, px2 - 1, 17, wd_dk)
        c.stroke_rect(px1 + 1, 18, px2 - 1, 20, wd_dk)
        c.hline(px1 + 2, px2 - 2, 15, wd_lt)
        c.hline(px1 + 2, px2 - 2, 18, wd_lt)
        # Brass drawer ring pulls
        mx = (px1 + px2) // 2
        c.set(mx, 16, P["yellow"][4])
        c.set(mx, 19, P["yellow"][4])

    # Center shallow apron rail above knee-well (x=16..32, y=14..15)
    c.hline(16, 32, 14, wd_md)
    c.hline(16, 32, 15, wd_out)

    # 2. Desk 3/4 Top Plane (x=5..42, y=4..13 -> 10px deep!) + 1px front bevel (y=13)
    c.fill_rect(5, 4, 42, 13, wd_lt)
    c.stroke_rect(5, 4, 42, 13, wd_out)
    for y in range(5, 13):
        for x in range(6, 42):
            col = wd_hi if (x + y < 28) else wd_lt
            if y in (7, 10) and ((x + y) % 5 != 0):
                col = wd_md if col == wd_lt else wd_lt
            c.set(x, y, col)
    # Warm golden lamp light pool cast onto left-center desktop (x=8..22, y=6..12)
    c.fill_ellipse(14.5, 9.2, 6.5, 2.8, wd_hi)
    c.fill_ellipse(13.0, 9.0, 3.8, 1.8, wd_sp)
    # Crisp 1px front edge bevel highlight
    c.hline(6, 41, 13, wd_sp)
    c.hline(6, 41, 14, wd_out)

    # DESK PROP 1: Vintage Brass Desk Lamp on left (x=8..15, y=1..11)
    # Weighted round brass base (x=9..13, y=9..11)
    c.fill_rect(9, 10, 13, 11, P["yellow"][2])
    c.hline(10, 12, 9, P["yellow"][4])
    c.set(10, 10, P["yellow"][5])
    c.hline(9, 13, 11, wd_out)
    # Slender brass gooseneck stem (x=10..11, y=5..9)
    c.vline(10, 5, 9, P["yellow"][3])
    c.vline(11, 6, 9, P["yellow"][1])
    # Domed antique brass / warm-amber banker's lamp shade (x=8..15, y=1..5)
    c.fill_rect(9, 2, 14, 4, P["yellow"][3])
    c.hline(10, 13, 1, P["yellow"][1])
    c.hline(9, 14, 2, P["yellow"][4])
    c.set(10, 2, P["yellow"][5])
    c.set(11, 2, P["white"][6])  # gleaming brass specular
    c.vline(8, 3, 4, P["yellow"][1])
    c.vline(15, 3, 4, P["yellow"][1])
    # Warm glowing bulb underside at y=5
    c.hline(9, 14, 5, P["yellow"][5])
    c.set(11, 5, P["white"][6])
    c.set(12, 5, P["white"][6])

    # DESK PROP 2: Open Paperback Bunkobon Book in center (x=18..29, y=6..12)
    # Dark blue/green paperback cover peeking 1px around creamy open pages
    c.fill_rect(18, 6, 29, 12, P["navy"][1])
    # Left page (x=19..23, y=6..11) & Right page (x=24..28, y=6..11)
    c.fill_rect(19, 6, 23, 11, P["cream"][6])
    c.fill_rect(24, 6, 28, 11, P["cream"][5])
    # Page thickness along bottom front edge (y=11..12) & center spine valley (x=23..24)
    c.vline(23, 6, 11, P["cream"][3])
    c.hline(19, 28, 11, P["cream"][4])
    # Vertical Japanese bunkobon text columns + red silk bookmark ribbon
    for tx in (20, 22, 25, 27):
        c.vline(tx, 7, 10, P["stone"][2])
    c.set(22, 10, P["cream"][6])  # paragraph break!
    c.set(23, 12, P["red"][4])    # red shiori bookmark ribbon tail
    c.set(22, 13, P["red"][3])

    # Fountain pen resting beside open book (x=31, y=7..11)
    c.vline(31, 7, 10, P["kuro"][0])
    c.set(31, 8, P["yellow"][4])  # gold pocket clip
    c.set(31, 11, P["yellow"][5]) # gold nib

    # DESK PROP 3: Small stack of two books + ceramic brush/pen cup on right (x=34..40, y=5..11)
    c.fill_rect(34, 7, 39, 11, P["aka"][2])
    c.hline(34, 39, 7, P["aka"][4])
    c.hline(35, 38, 10, P["cream"][5])  # book page fore-edge
    c.hline(35, 39, 11, wd_out)
    # Tiny celadon pen/brush cup at back-right (x=38..40, y=4..7)
    c.fill_rect(38, 5, 40, 7, P["midori"][5])
    c.set(38, 5, P["midori"][6])
    c.set(39, 3, P["straw"][4])   # bamboo brush handle sticking up
    c.set(39, 4, P["wood"][3])

    # WOODEN ZAISU LEGLESS FLOOR CHAIR tucked neatly in front of knee-well (x=17..30, y=17..30)
    # Contact shadow on tatami around zaisu sled base
    c.fill_rect(17, 27, 31, 30, sh)

    # Side wooden floor runners (sled rails resting on tatami: x=18 and x=29, y=17..28)
    c.vline(18, 17, 28, wd_out)
    c.vline(19, 17, 27, wd_lt)
    c.vline(28, 17, 27, wd_md)
    c.vline(29, 17, 28, wd_out)

    # Plush crimson/sage seat cushion (zabuton pad on zaisu seat, x=19..28, y=16..22)
    # Visible ahead of the angled backrest so you clearly see the L-shaped chair seat + back!
    c.fill_rect(19, 16, 28, 22, P["midori"][4])
    c.hline(19, 28, 16, P["midori"][1])
    c.hline(20, 27, 17, P["midori"][6])  # bright top-left lit seat cushion
    c.fill_rect(20, 18, 25, 20, P["midori"][5])

    # Curved wooden Zaisu backrest rising in foreground (x=18..29, y=21..29), facing the desk
    # 2px 3/4 top rail thickness of curved backrest (y=21..22)
    c.hline(19, 28, 21, wd_out)
    c.hline(19, 28, 22, wd_sp)
    c.set(18, 22, wd_out)
    c.set(29, 22, wd_out)
    # Back face of zaisu backrest (y=23..28) with carved lattice/slat window
    c.fill_rect(19, 23, 28, 28, wd_lt)
    c.vline(18, 23, 28, wd_out)
    c.vline(29, 23, 28, wd_out)
    c.hline(18, 29, 29, wd_out)
    c.hline(19, 28, 28, wd_dk)
    # Recessed decorative back frame & vertical slats (x=20..27, y=24..27)
    c.stroke_rect(20, 24, 27, 27, wd_dk)
    for sx in (21, 23, 25, 26):
        c.vline(sx, 24, 27, wd_md if sx < 25 else wd_dk)
    # Glimpse of sage back-cushion fabric through center lattice openings
    c.vline(22, 25, 26, P["midori"][3])
    c.vline(24, 25, 26, P["midori"][2])

    c.save("jp-j07-zaisu-low-table")


# ==============================================================================
# 10. jp-j07-folding-screen-plum (48x32, 3x2, Class A)
# Four-panel zigzag folding byobu screen with warm gold-leaf background painted
# with gnarled dark plum branches and crimson plum blossoms, dark lacquer trim.
# ==============================================================================
def gen_folding_screen_plum() -> None:
    c = Canvas(48, 32)
    sh = P["kuro"][1]

    # 4-panel zigzag folding geometry (/\/\ accordion footprint):
    # Panel 0: x=4..13  (forward:  y_top 3 -> 6, y_bot 24 -> 27) — LIT
    # Panel 1: x=14..23 (backward: y_top 6 -> 3, y_bot 27 -> 24) — SHADED
    # Panel 2: x=24..33 (forward:  y_top 3 -> 6, y_bot 24 -> 27) — LIT
    # Panel 3: x=34..43 (backward: y_top 6 -> 3, y_bot 27 -> 24) — SHADED
    def panel_y_bounds(x: int) -> tuple[int, int, int]:
        p_idx = (x - 4) // 10
        lx = (x - 4) % 10  # 0..9
        if p_idx in (0, 2):
            off = int(round(lx * 3.0 / 9.0))  # 0..3
        else:
            off = int(round((9 - lx) * 3.0 / 9.0))  # 3..0
        return p_idx, 3 + off, 25 + off

    # Zigzag ground contact shadow underneath all 4 folding panels
    for x in range(4, 45):
        px_clamped = min(43, max(4, x))
        _, _, yb = panel_y_bounds(px_clamped)
        c.set(x, yb + 1, sh)
        c.set(x, yb + 2, sh)

    lac_out = P["kuro"][0]
    lac_md = P["kuro"][2]
    lac_hi = P["kuro"][4]
    brass = P["yellow"][4]
    brass_hi = P["yellow"][5]

    # Gold-leaf palette tones (lit panels vs angled shaded panels, with kinpaku foil squares)
    gd_lit_a = P["yellow"][4]
    gd_lit_b = P["cream"][4]
    gd_lit_hi = P["yellow"][5]
    gd_shd_a = P["yellow"][3]
    gd_shd_b = P["straw"][4]
    gd_shd_dk = P["yellow"][2]

    # 1. Paint 4 zigzag panels: 2px 3/4 black-lacquer top edge + brocade silk mat border + gold-leaf canvas
    for x in range(4, 44):
        p_idx, yt, yb = panel_y_bounds(x)
        lx = (x - 4) % 10
        is_lit = p_idx in (0, 2)
        is_hinge = lx in (0, 9)
        is_outer = x in (4, 43)

        for y in range(yt, yb + 1):
            if is_outer:
                c.set(x, y, lac_out)
            elif y == yt:
                # 3/4 Top plane back edge of black-lacquer frame
                c.set(x, y, lac_out)
            elif y == yt + 1:
                # 3/4 Top plane front highlight of frame!
                c.set(x, y, lac_hi if is_lit else lac_md)
            elif y == yb:
                # Bottom lacquer frame rail
                c.set(x, y, lac_out)
            elif y == yb - 1:
                c.set(x, y, lac_md if is_lit else lac_out)
            elif is_hinge:
                # Vertical lacquer hinge stiles between panels
                if (y - yt) % 5 == 0:
                    c.set(x, y, brass if is_lit else P["yellow"][2])  # brass hinge plates
                else:
                    c.set(x, y, lac_out if lx == 9 else lac_md)
            elif y == yt + 2 or y == yb - 2:
                # Thin dark-green/gold silk brocade mounting border inside lacquer frame
                c.set(x, y, P["moss"][2] if not is_lit else P["moss"][3])
            else:
                # Shimmering Kinpaku Gold-Leaf Foil Grid (4x4 foil leaf squares!)
                foil_seam_x = (lx in (4,))
                foil_seam_y = ((y - yt) % 5 == 2)
                if is_lit:
                    if foil_seam_x or foil_seam_y:
                        col = gd_lit_b if ((lx + y) % 2 == 0) else gd_shd_a
                    elif (lx + y) % 7 == 0:
                        col = gd_lit_hi
                    else:
                        col = gd_lit_a
                else:
                    if foil_seam_x or foil_seam_y:
                        col = gd_shd_dk
                    elif (lx + y) % 6 == 0:
                        col = gd_shd_b
                    else:
                        col = gd_shd_a
                c.set(x, y, col)

        # Gilded brass corner fittings (kanagu) at top & bottom corners of each panel
        if lx in (0, 9):
            c.set(x, yt + 1, brass_hi if is_lit else brass)
            c.set(x, yb - 1, brass)

    # Helper to paint only onto interior gold-leaf canvas pixels (never overwriting outer lacquer frame!)
    def set_canvas_px(x: int, y: int, col: RGBA) -> None:
        if 5 <= x <= 42:
            _, yt, yb = panel_y_bounds(x)
            lx = (x - 4) % 10
            if (yt + 2 <= y <= yb - 2) and not (x in (4, 43)):
                # Dim slightly if crossing a hinge fold so the 3D crease still reads!
                if lx == 9 and col == P["red"][4]:
                    col = P["red"][2]
                c.set(x, y, col)

    # 2. PAINT GNARLED INK-AND-BARK PLUM TREE (Rimpa Koubai-zu style across all 4 panels!)
    bk_dk = P["darkwood"][0]
    bk_md = P["darkwood"][2]
    bk_lt = P["wood"][3]
    moss_dot = P["moss"][3]

    # Thick ancient gnarled trunk rising from Panel 3 bottom-right (x=39, y=23)
    # sweeping down-left into Panel 2 (x=27, y=21) and arching upward across Panel 1 & Panel 0!
    trunk_segments = [
        # Base trunk on Panel 3 & 2
        (40, 22, 36, 18), (39, 22, 35, 18), (36, 18, 30, 19), (36, 19, 30, 20),
        (30, 19, 25, 15), (30, 20, 25, 16),
        # Sweeping main bough across Panel 1 into Panel 0
        (25, 15, 19, 13), (25, 16, 19, 14),
        (19, 13, 13, 15), (19, 14, 13, 16),
        (13, 15, 7, 11),
        # Vigorous vertical & angular plum shoots (classic Rimpa upward twigs!)
        (35, 18, 39, 10),
        (37, 14, 41, 9),
        (29, 19, 28, 9),
        (28, 13, 31, 8),
        (21, 13, 20, 7),
        (16, 14, 15, 9),
        (11, 14, 10, 8),
        (9, 12, 6, 8),
        (14, 16, 11, 22),
    ]
    for x0, y0, x1, y1 in trunk_segments:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        cx0, cy0 = x0, y0
        step = 0
        while True:
            tcol = bk_md if (step % 3 == 1) else bk_dk
            set_canvas_px(cx0, cy0, tcol)
            if cx0 == x1 and cy0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                cx0 += sx
            if e2 <= dx:
                err += dx
                cy0 += sy
            step += 1

    # Highlight bark & green lichen flecks on thick trunk boughs
    for lx, ly, lcol in (
        (38, 20, bk_lt), (35, 18, moss_dot), (31, 19, bk_lt),
        (26, 15, moss_dot), (20, 13, bk_lt), (14, 15, moss_dot),
    ):
        set_canvas_px(lx, ly, lcol)

    # 3. CRIMSON & PINK PLUM BLOSSOMS (Koubai) + UNOPENED RED BUDS across all 4 panels!
    def draw_plum_blossom(bx: int, by: int, bright: bool = True) -> None:
        p_main = P["red"][4] if bright else P["red"][3]
        p_shd = P["red"][2] if bright else P["maple"][3]
        p_pink = P["pink"][4] if bright else P["pink"][3]
        # 5-petal cross/cluster with bright golden stamen center
        set_canvas_px(bx, by - 1, p_pink)
        set_canvas_px(bx - 1, by, p_main)
        set_canvas_px(bx + 1, by, p_shd)
        set_canvas_px(bx, by + 1, p_main)
        set_canvas_px(bx, by, P["cream"][6] if bright else P["yellow"][5])

    blossoms = [
        # Panel 0 (left lit)
        (7, 9, True), (10, 8, True), (11, 12, True), (8, 13, False),
        # Panel 1 (mid-left shaded)
        (15, 9, False), (18, 11, False), (20, 7, True), (12, 20, False),
        # Panel 2 (mid-right lit)
        (28, 9, True), (31, 8, True), (26, 13, True), (31, 15, False),
        # Panel 3 (right shaded)
        (39, 10, True), (41, 8, False), (36, 14, False),
    ]
    for bx, by, br in blossoms:
        draw_plum_blossom(bx, by, bright=br)

    # Tiny unopened round crimson & pink plum buds along the twigs
    buds = [
        (6, 7, P["pink"][4]), (12, 10, P["red"][4]), (16, 7, P["red"][3]),
        (22, 9, P["pink"][4]), (27, 7, P["red"][4]), (32, 11, P["pink"][3]),
        (38, 8, P["red"][3]), (34, 16, P["red"][4]), (10, 22, P["pink"][3]),
    ]
    for ux, uy, ucol in buds:
        set_canvas_px(ux, uy, ucol)

    c.save("jp-j07-folding-screen-plum")


# ==============================================================================
# QA 4x Contact Sheet Builder
# ==============================================================================
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j07-kotatsu-mikan", 3, 2, "B"),
    ("jp-j07-kotatsu-cat", 3, 2, "B"),
    ("jp-j07-kotatsu-navy", 3, 2, "B"),
    ("jp-j07-irori-hearth", 3, 3, "A"),
    ("jp-j07-chabudai-round", 2, 2, "B"),
    ("jp-j07-kerosene-stove-jp", 2, 2, "B"),
    ("jp-j07-hibachi-ceramic", 2, 2, "B"),
    ("jp-j07-zabuton-stack", 2, 2, "B"),
    ("jp-j07-zaisu-low-table", 3, 2, "B"),
    ("jp-j07-folding-screen-plum", 3, 2, "A"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 330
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
        "J07 Tatami, Kominka & Garden - Batch j07_b01 (4x Nearest-Neighbor QA + 1x Thumbnails | fable-city.json)",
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
        sy = y0 + 10 + (260 - up.height) // 2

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
    gen_kotatsu_mikan()
    gen_kotatsu_cat()
    gen_kotatsu_navy()
    gen_irori_hearth()
    gen_chabudai_round()
    gen_kerosene_stove_jp()
    gen_hibachi_ceramic()
    gen_zabuton_stack()
    gen_zaisu_low_table()
    gen_folding_screen_plum()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
