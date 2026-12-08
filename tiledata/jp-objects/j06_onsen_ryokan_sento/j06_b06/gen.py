#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J06 Onsen, Ryokan & Sento — Batch j06_b06
(료칸 객실 가구·화장대·다다미 침구·발코니 히로엔 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - No baked-in people
  - Form-Class 3/4 top-down orthographic RPG perspective (zero trapezoid / isometric side faces)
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
# 1. jp-j06-ryokan-futon-pair (48x32, 3x2, Class A)
# Inviting Japanese ryokan guestroom pair of plump crisp white-and-indigo
# patterned futons laid neatly side by side with buckwheat pillows
# ==============================================================================
def _draw_single_futon(c: Canvas, x0: int, y0: int, variant: int = 0) -> None:
    """Draws one plump 20x28 3/4 ryokan futon bed at (x0, y0)."""
    w_sh, w_dk, w_md, w_lt, w_hi = (
        P["white"][1],
        P["white"][3],
        P["white"][4],
        P["white"][5],
        P["white"][6],
    )
    nv_out, nv_dk, nv_md, nv_lt, nv_hi = (
        P["navy"][0],
        P["navy"][1],
        P["navy"][2],
        P["navy"][3],
        P["navy"][4],
    )
    bl_md, bl_lt, bl_hi = P["blue"][2], P["blue"][3], P["blue"][4]
    cr_md, cr_lt, cr_hi = P["cream"][3], P["cream"][5], P["cream"][6]
    gd_md, gd_hi = P["yellow"][3], P["yellow"][4]
    shadow = P["kuro"][1]

    # Cast ground shadow (bottom-right offset)
    c.fill_rect(x0 + 2, y0 + 26, x0 + 19, y0 + 28, shadow)
    c.vline(x0 + 20, y0 + 5, y0 + 27, shadow)
    c.set(x0 + 1, y0 + 27, shadow)

    # Bottom under-mattress (shikibuton) - visible at head (y0+1..y0+8) and bottom roll (y0+24..y0+26)
    c.fill_rect(x0 + 1, y0 + 2, x0 + 18, y0 + 25, w_lt)
    c.hline(x0 + 2, x0 + 17, y0 + 1, w_md)
    c.vline(x0, y0 + 3, y0 + 25, P["coolwhite"][1])
    c.vline(x0 + 19, y0 + 3, y0 + 25, P["coolwhite"][0])
    # Head sheet highlights
    c.fill_rect(x0 + 2, y0 + 2, x0 + 17, y0 + 6, w_hi)
    c.hline(x0 + 2, x0 + 17, y0 + 2, w_lt)

    # Shikibuton plump front edge peeking under comforter at bottom (y0+25..y0+26)
    c.hline(x0 + 1, x0 + 18, y0 + 25, w_md)
    c.hline(x0 + 1, x0 + 18, y0 + 26, P["coolwhite"][1])
    c.set(x0, y0 + 25, P["coolwhite"][0])
    c.set(x0 + 19, y0 + 25, P["coolwhite"][0])

    # Plump buckwheat pillow (sobagara makura) centered at head (x0+5..x0+14, y0+1..y0+6)
    # Pillow shadow on sheet
    c.hline(x0 + 5, x0 + 15, y0 + 6, P["coolwhite"][2])
    c.set(x0 + 15, y0 + 4, P["coolwhite"][2])
    c.set(x0 + 15, y0 + 5, P["coolwhite"][2])
    # Pillow body (indigo-piped buckwheat roll wrapped in crisp white centre band)
    c.fill_rect(x0 + 5, y0 + 1, x0 + 14, y0 + 5, nv_md)
    c.hline(x0 + 6, x0 + 13, y0 + 0, nv_out)
    c.hline(x0 + 6, x0 + 13, y0 + 5, nv_dk)
    c.vline(x0 + 4, y0 + 2, y0 + 4, nv_out)
    c.vline(x0 + 15, y0 + 2, y0 + 4, nv_out)
    # Crisp white linen pillow cover band over middle
    c.fill_rect(x0 + 6, y0 + 1, x0 + 13, y0 + 4, w_hi)
    c.hline(x0 + 6, x0 + 13, y0 + 4, w_md)
    c.set(x0 + 9, y0 + 2, w_lt)
    c.set(x0 + 10, y0 + 3, w_md)  # head dimple crease
    # Buckwheat end pleats
    c.vline(x0 + 5, y0 + 2, y0 + 4, bl_lt)
    c.vline(x0 + 14, y0 + 2, y0 + 4, nv_lt)

    # Plump quilted comforter (kakebuton) — 3/4 top plane (y0+7..y0+21) + front bolster face (y0+22..y0+24)
    # Outer comforter silhouette
    c.fill_rect(x0 + 1, y0 + 8, x0 + 18, y0 + 23, nv_md)
    c.vline(x0, y0 + 8, y0 + 23, nv_out)
    c.vline(x0 + 19, y0 + 8, y0 + 23, nv_out)
    c.hline(x0 + 1, x0 + 18, y0 + 24, nv_out)

    # Crisp white sheet collar turn-down (eri-ate) at top of kakebuton (y0+7..y0+10)
    c.hline(x0 + 2, x0 + 17, y0 + 7, P["coolwhite"][2])
    c.fill_rect(x0 + 1, y0 + 8, x0 + 18, y0 + 10, w_hi)
    c.hline(x0 + 1, x0 + 18, y0 + 8, w_lt)
    c.hline(x0 + 2, x0 + 17, y0 + 10, w_md)
    c.set(x0 + 1, y0 + 7, P["coolwhite"][1])
    c.set(x0 + 18, y0 + 7, P["coolwhite"][1])
    # Subtle fold shadow below collar
    c.hline(x0 + 1, x0 + 18, y0 + 11, nv_dk)

    # Indigo brocade top plane (y0+12..y0+21) with white silk center window (naka-mado)
    c.fill_rect(x0 + 1, y0 + 12, x0 + 18, y0 + 21, nv_lt)
    # Left luminous puff highlight & right shaded puff curvature
    c.vline(x0 + 1, y0 + 12, y0 + 20, bl_lt)
    c.vline(x0 + 2, y0 + 12, y0 + 20, bl_md)
    c.vline(x0 + 17, y0 + 12, y0 + 21, nv_md)
    c.vline(x0 + 18, y0 + 12, y0 + 21, nv_dk)

    # Traditional Japanese ryokan white silk center panel (naka-mado) with quilted stitching
    c.fill_rect(x0 + 5, y0 + 13, x0 + 14, y0 + 19, w_hi)
    c.stroke_rect(x0 + 5, y0 + 13, x0 + 14, y0 + 19, w_md)
    c.fill_rect(x0 + 6, y0 + 14, x0 + 13, y0 + 18, w_hi)
    # Delicate blue/gold quilt tufts inside center window
    c.set(x0 + 8, y0 + 16, P["coolwhite"][2])
    c.set(x0 + 11, y0 + 16, P["coolwhite"][2])
    c.set(x0 + 7, y0 + 15, cr_lt)
    c.set(x0 + 12, y0 + 17, cr_lt)

    # Seigaiha / Asanoha white-and-gold brocade motifs on indigo border
    motifs_left = [(x0 + 3, y0 + 13), (x0 + 2, y0 + 16), (x0 + 3, y0 + 19)]
    motifs_right = [(x0 + 16, y0 + 13), (x0 + 15, y0 + 16), (x0 + 16, y0 + 19)]
    for mx, my in motifs_left + motifs_right:
        c.set(mx, my, cr_hi)
        c.set(mx, my + 1, bl_hi)
    for mx in (x0 + 5, x0 + 9, x0 + 13):
        c.set(mx + (variant % 2), y0 + 20, gd_hi)
        c.set(mx + 1 - (variant % 2), y0 + 12, bl_hi)

    # 3/4 Front puffed edge & vertical thickness of comforter (y0+21..y0+23)
    c.hline(x0 + 2, x0 + 17, y0 + 21, bl_hi)  # bright front puff crest
    c.hline(x0 + 1, x0 + 18, y0 + 22, nv_md)  # vertical front bolster mid
    c.hline(x0 + 1, x0 + 18, y0 + 23, nv_dk)  # vertical front bolster shadow
    # Motif dots continuing onto front roll
    for mx in (x0 + 4, x0 + 8, x0 + 12, x0 + 15):
        c.set(mx, y0 + 22, bl_lt)


def gen_ryokan_futon_pair() -> None:
    c = Canvas(48, 32)
    # Left futon at x=2, y=2; Right futon at x=26, y=2
    _draw_single_futon(c, 2, 2, variant=0)
    _draw_single_futon(c, 26, 2, variant=1)

    # Small dark-cedar bedside tray / mini night-lamp coaster tucked neatly between heads (x=22..25, y=4..10)
    c.fill_rect(22, 5, 25, 10, P["kuro"][1])  # shadow
    c.fill_rect(22, 4, 25, 8, P["darkwood"][3])
    c.stroke_rect(22, 4, 25, 8, P["darkwood"][1])
    c.hline(22, 25, 9, P["darkwood"][1])
    # Tiny glowing brass/amber night button light + water carafe dot
    c.set(23, 5, P["yellow"][5])
    c.set(24, 5, P["orange"][4])
    c.set(23, 7, P["white"][6])
    c.set(24, 7, P["glass"][5])

    c.save("jp-j06-ryokan-futon-pair")


# ==============================================================================
# 2. jp-j06-ryokan-zabuton-tbl (48x32, 3x2, Class A)
# Classic ryokan low glossy cedar table flanked by twin curved wooden legless
# floor chairs (zaisu), green zabuton cushions, and tea set
# ==============================================================================
def _draw_zaisu_left(c: Canvas, x0: int, y0: int) -> None:
    """3/4 left zaisu floor chair facing right toward the low cedar table."""
    wd_out, wd_dk, wd_md, wd_lt, wd_hi = (
        P["darkwood"][1],
        P["wood"][2],
        P["wood"][4],
        P["cedar"][4],
        P["cedar"][5],
    )
    zb_out, zb_dk, zb_md, zb_lt, zb_hi = (
        P["midori"][1],
        P["midori"][2],
        P["midori"][4],
        P["midori"][5],
        P["green"][4],
    )
    shadow = P["kuro"][1]

    # Ground shadow
    c.fill_rect(x0 + 1, y0 + 17, x0 + 11, y0 + 19, shadow)

    # Flat wooden base runner board on tatami (y0+15..y0+17, x0+1..x0+10)
    c.fill_rect(x0 + 1, y0 + 15, x0 + 10, y0 + 17, wd_dk)
    c.hline(x0 + 1, x0 + 10, y0 + 17, wd_out)
    c.hline(x0 + 2, x0 + 10, y0 + 15, wd_md)

    # Plump green zabuton cushion resting on zaisu seat (3/4 top y0+9..y0+14 + 2px front thickness y0+15..y0+16)
    c.fill_rect(x0 + 2, y0 + 9, x0 + 10, y0 + 14, zb_md)
    c.hline(x0 + 3, x0 + 9, y0 + 8, zb_dk)
    c.vline(x0 + 11, y0 + 10, y0 + 15, zb_out)
    c.fill_rect(x0 + 3, y0 + 9, x0 + 9, y0 + 12, zb_lt)
    c.set(x0 + 4, y0 + 10, zb_hi)
    # Gold/cream center tuft stitch of zabuton
    c.set(x0 + 6, y0 + 11, P["yellow"][4])
    c.set(x0 + 7, y0 + 11, P["cream"][5])
    # Zabuton front thickness
    c.hline(x0 + 3, x0 + 10, y0 + 13, zb_hi)
    c.hline(x0 + 2, x0 + 10, y0 + 14, zb_dk)
    c.hline(x0 + 2, x0 + 10, y0 + 15, zb_out)

    # Curved bentwood backrest rising on outer-left in 3/4 view (wrapping slightly around rear corner x0+1..x0+6)
    c.fill_rect(x0 + 4, y0 + 1, x0 + 6, y0 + 9, wd_dk)
    c.hline(x0 + 4, x0 + 6, y0 + 0, wd_out)
    c.vline(x0 + 6, y0 + 1, y0 + 8, wd_out)
    c.hline(x0 + 4, x0 + 5, y0 + 1, wd_lt)
    c.fill_rect(x0 + 1, y0 + 2, x0 + 4, y0 + 14, wd_md)
    c.vline(x0, y0 + 3, y0 + 15, wd_out)
    c.hline(x0 + 1, x0 + 4, y0 + 1, wd_out)
    # 3/4 top edge thickness of angled wooden backrest
    c.hline(x0 + 1, x0 + 4, y0 + 2, wd_hi)
    c.vline(x0 + 1, y0 + 3, y0 + 14, wd_lt)
    # Decorative vertical cutout slot inside zaisu backrest
    c.vline(x0 + 3, y0 + 5, y0 + 10, wd_out)
    c.vline(x0 + 4, y0 + 3, y0 + 13, wd_dk)
    # Smooth bentwood L-curve joining front lower base
    c.set(x0 + 1, y0 + 15, wd_lt)
    c.set(x0 + 2, y0 + 16, wd_md)


def _draw_zaisu_right(c: Canvas, x0: int, y0: int) -> None:
    """3/4 right zaisu floor chair facing left toward the low cedar table."""
    wd_out, wd_dk, wd_md, wd_lt, wd_hi = (
        P["darkwood"][1],
        P["wood"][2],
        P["wood"][4],
        P["cedar"][4],
        P["cedar"][5],
    )
    zb_out, zb_dk, zb_md, zb_lt, zb_hi = (
        P["midori"][1],
        P["midori"][2],
        P["midori"][4],
        P["midori"][5],
        P["green"][4],
    )
    shadow = P["kuro"][1]

    # Ground shadow
    c.fill_rect(x0 + 1, y0 + 17, x0 + 11, y0 + 19, shadow)

    # Flat wooden base runner
    c.fill_rect(x0 + 1, y0 + 15, x0 + 10, y0 + 17, wd_dk)
    c.hline(x0 + 1, x0 + 10, y0 + 17, wd_out)

    # Plump green zabuton cushion (x0+1..x0+9)
    c.fill_rect(x0 + 1, y0 + 9, x0 + 9, y0 + 14, zb_md)
    c.hline(x0 + 2, x0 + 8, y0 + 8, zb_dk)
    c.vline(x0, y0 + 10, y0 + 15, zb_out)
    c.fill_rect(x0 + 2, y0 + 9, x0 + 8, y0 + 12, zb_lt)
    c.set(x0 + 3, y0 + 10, zb_hi)
    # Center tuft stitch
    c.set(x0 + 5, y0 + 11, P["yellow"][4])
    c.set(x0 + 4, y0 + 11, P["cream"][5])
    # Front thickness
    c.hline(x0 + 1, x0 + 8, y0 + 13, zb_hi)
    c.hline(x0 + 1, x0 + 9, y0 + 14, zb_dk)
    c.hline(x0 + 1, x0 + 9, y0 + 15, zb_out)

    # Curved bentwood backrest rising on outer-right in 3/4 view (wrapping around rear corner x0+5..x0+10)
    c.fill_rect(x0 + 5, y0 + 1, x0 + 7, y0 + 9, wd_dk)
    c.hline(x0 + 5, x0 + 7, y0 + 0, wd_out)
    c.vline(x0 + 5, y0 + 1, y0 + 8, wd_out)
    c.hline(x0 + 6, x0 + 7, y0 + 1, wd_lt)
    c.fill_rect(x0 + 7, y0 + 2, x0 + 10, y0 + 14, wd_md)
    c.vline(x0 + 11, y0 + 3, y0 + 15, wd_out)
    c.hline(x0 + 7, x0 + 10, y0 + 1, wd_out)
    c.hline(x0 + 7, x0 + 10, y0 + 2, wd_hi)
    c.vline(x0 + 7, y0 + 3, y0 + 13, wd_lt)
    # Cutout slot
    c.vline(x0 + 8, y0 + 5, y0 + 10, wd_out)
    c.vline(x0 + 10, y0 + 3, y0 + 14, wd_dk)
    c.set(x0 + 10, y0 + 15, wd_md)
    c.set(x0 + 9, y0 + 16, wd_dk)


def gen_ryokan_zabuton_tbl() -> None:
    c = Canvas(48, 32)
    shadow = P["kuro"][1]

    # Left & Right Zaisu chairs with green zabutons
    _draw_zaisu_left(c, 1, 10)
    _draw_zaisu_right(c, 36, 10)

    # Central low glossy cedar table (zataku) — x=13..34, y=6..28 (Class A: 12px deep 3/4 top!)
    # Cast shadow under table
    c.fill_rect(14, 26, 35, 29, shadow)

    # Back recessed table leg hints (depth cue)
    c.fill_rect(15, 21, 17, 25, P["darkwood"][1])
    c.fill_rect(30, 21, 32, 25, P["darkwood"][1])

    # Broad parallel rectangular 3/4 tabletop (x=13..34, y=6..17 -> 12px deep!)
    c.stroke_rect(13, 6, 34, 18, P["darkwood"][1])
    c.fill_rect(14, 7, 33, 17, P["cedar"][4])
    # Warm keyaki/cedar woodgrain & glossy diagonal sheen
    c.hline(14, 33, 7, P["cedar"][3])
    c.hline(15, 28, 9, P["cedar"][5])
    c.hline(19, 32, 12, P["floorwood"][4])
    c.hline(14, 25, 15, P["cedar"][5])
    for gx, gy in [(16, 8), (17, 8), (22, 10), (23, 10), (29, 14), (30, 14)]:
        c.set(gx, gy, P["cedar"][6])
    # Inner mitered border groove on glossy zataku top
    c.stroke_rect(15, 8, 32, 16, P["floorwood"][3])
    c.fill_rect(16, 9, 31, 15, P["cedar"][4])
    c.hline(17, 24, 10, P["cedar"][5])
    c.hline(23, 30, 14, P["cedar"][5])

    # 1px crisp front tabletop edge + 2px carved apron + curved zataku legs
    c.hline(14, 33, 18, P["cedar"][6])  # bright front lip
    c.hline(13, 34, 19, P["wood"][2])   # under-lip eave shadow
    c.hline(14, 33, 20, P["wood"][3])   # carved apron rail
    c.hline(18, 29, 21, P["darkwood"][1])  # decorative arched apron bottom edge
    # Sturdy low curved front legs (left x=14..16, right x=31..33, y=20..27)
    for lx in (14, 31):
        c.fill_rect(lx, 20, lx + 2, 27, P["wood"][3])
        c.vline(lx, 20, 27, P["darkwood"][1])
        c.vline(lx + 1, 21, 26, P["cedar"][3])
        c.vline(lx + 2, 20, 27, P["darkwood"][2])
        c.hline(lx, lx + 2, 27, P["darkwood"][0])

    # Hospitality Tea Set on Tabletop!
    # Dark urushi round/oval tea tray (x=18..29, y=8..15)
    c.fill_rect(18, 9, 29, 14, P["aka"][1])
    c.stroke_rect(18, 9, 29, 14, P["darkwood"][0])
    c.hline(19, 28, 9, P["aka"][3])

    # Cast-iron Tetsubin / dark ceramic kyusu teapot (x=20..23, y=8..12)
    c.fill_rect(20, 9, 23, 12, P["kuro"][2])
    c.hline(21, 22, 8, P["kuro"][4])  # lid & knob
    c.set(21, 9, P["kuro"][5])        # specular highlight
    c.set(19, 10, P["kuro"][2])       # spout left
    c.hline(20, 23, 7, P["kuro"][1])  # arched iron handle

    # Two white/celadon teacups with green tea (left x=16..17, right x=30..31)
    for cx, cy in [(16, 11), (30, 11)]:
        c.fill_rect(cx, cy, cx + 1, cy + 2, P["white"][5])
        c.set(cx, cy, P["green"][4])
        c.set(cx + 1, cy, P["white"][6])
        c.hline(cx, cx + 1, cy + 3, P["wood"][2])  # wooden saucer

    # Small plate with twin brown-and-white onsen manju buns (x=25..28, y=10..13)
    c.fill_rect(25, 11, 28, 13, P["cream"][5])
    c.set(25, 11, P["wood"][4])   # brown manju 1
    c.set(26, 11, P["cedar"][5])
    c.set(27, 12, P["white"][6])  # white manju 2

    c.save("jp-j06-ryokan-zabuton-tbl")


# ==============================================================================
# 3. jp-j06-ryokan-hiroen-set (48x32, 3x2, Class A)
# Iconic Japanese hot-spring inn window-alcove (hiroen) set: two cozy curved
# rattan armchairs flanking a round glass-top coffee table
# ==============================================================================
def _draw_rattan_armchair(c: Canvas, x0: int, y0: int, side: str) -> None:
    """
    Draws a 14x23 3/4 top-down cozy curved rattan armchair (NOT side-elevation!).
    Shows arched woven back, twin curved armrests stepping forward, 5px deep cream
    seat cushion + 2px front cushion bolster, and woven rattan skirt/legs.
    """
    rt_out = P["wood"][1]
    rt_dk = P["wood"][3]
    rt_md = P["cedar"][3]
    rt_lt = P["cedar"][5]
    rt_hi = P["straw"][4]
    wv_dk = P["straw"][1]
    wv_lt = P["straw"][3]
    cu_dk, cu_md, cu_lt, cu_hi = (
        P["cream"][2],
        P["cream"][4],
        P["cream"][5],
        P["cream"][6],
    )
    shadow = P["kuro"][1]

    # Ground cast shadow
    c.fill_rect(x0 + 1, y0 + 20, x0 + 13, y0 + 22, shadow)

    # Arched woven rattan backrest (3/4 view visible behind seat: x0+1..x0+12, y0+0..y0+10)
    # Slight asymmetric turn inward toward center coffee table
    bx1 = x0 + (0 if side == "left" else 1)
    bx2 = x0 + (12 if side == "left" else 13)
    c.fill_rect(bx1 + 1, y0 + 1, bx2 - 1, y0 + 10, rt_md)
    c.hline(bx1 + 2, bx2 - 2, y0, rt_out)
    c.hline(bx1 + 2, bx2 - 2, y0 + 1, rt_hi)  # thick rolled rattan top rail
    c.set(bx1 + 1, y0 + 1, rt_out)
    c.set(bx2 - 1, y0 + 1, rt_out)
    c.vline(bx1, y0 + 2, y0 + 10, rt_out)
    c.vline(bx2, y0 + 2, y0 + 10, rt_out)
    c.vline(bx1 + 1, y0 + 2, y0 + 9, rt_lt)
    c.vline(bx2 - 1, y0 + 2, y0 + 9, rt_dk)

    # Woven cane mesh checkerboard pattern on inner backrest (y0+3..y0+9)
    for wy in range(y0 + 3, y0 + 10):
        for wx in range(bx1 + 2, bx2 - 1):
            c.set(wx, wy, wv_lt if (wx + wy) % 2 == 0 else wv_dk)
    # Small lumbar pillow in muted warm kinari/teal stripe
    c.fill_rect(bx1 + 3, y0 + 6, bx2 - 3, y0 + 9, P["kinari"][4])
    c.hline(bx1 + 3, bx2 - 3, y0 + 6, P["kinari"][5])
    c.hline(bx1 + 3, bx2 - 3, y0 + 8, P["teal"][3])

    # Deep 3/4 Cream Seat Cushion (5px top surface y0+10..y0+14 + 2px front bolster y0+15..y0+16)
    c.fill_rect(x0 + 2, y0 + 10, x0 + 11, y0 + 14, cu_lt)
    c.hline(x0 + 2, x0 + 11, y0 + 10, cu_md)
    c.fill_rect(x0 + 3, y0 + 11, x0 + 10, y0 + 13, cu_hi)
    # Front cushion edge & vertical thickness
    c.hline(x0 + 2, x0 + 11, y0 + 14, cu_hi)
    c.hline(x0 + 2, x0 + 11, y0 + 15, cu_md)
    c.hline(x0 + 2, x0 + 11, y0 + 16, cu_dk)

    # Left & Right Curved Rattan Armrests flanking the seat in 3/4 depth (y0+8..y0+17)
    # Left armrest (x0+0..x0+2)
    c.fill_rect(x0, y0 + 8, x0 + 2, y0 + 16, rt_md)
    c.vline(x0, y0 + 8, y0 + 17, rt_out)
    c.vline(x0 + 1, y0 + 8, y0 + 13, rt_hi)  # top plane of left armrest
    c.vline(x0 + 2, y0 + 9, y0 + 16, rt_dk)
    # Right armrest (x0+11..x0+13)
    c.fill_rect(x0 + 11, y0 + 8, x0 + 13, y0 + 16, rt_md)
    c.vline(x0 + 13, y0 + 8, y0 + 17, rt_out)
    c.vline(x0 + 12, y0 + 8, y0 + 13, rt_lt)  # top plane of right armrest
    c.vline(x0 + 11, y0 + 9, y0 + 16, rt_dk)

    # Woven rattan arched front apron & 4 legs (y0+17..y0+21)
    c.hline(x0 + 1, x0 + 12, y0 + 17, rt_lt)
    c.hline(x0 + 1, x0 + 12, y0 + 18, wv_dk)
    for wx in range(x0 + 2, x0 + 12, 2):
        c.set(wx, y0 + 18, rt_md)
    c.hline(x0 + 2, x0 + 11, y0 + 19, rt_out)

    # Front legs (x0+1..x0+2 and x0+11..x0+12, y0+18..y0+21)
    c.fill_rect(x0 + 1, y0 + 18, x0 + 2, y0 + 21, rt_md)
    c.vline(x0 + 1, y0 + 18, y0 + 21, rt_out)
    c.set(x0 + 2, y0 + 19, rt_lt)
    c.fill_rect(x0 + 11, y0 + 18, x0 + 12, y0 + 21, rt_dk)
    c.vline(x0 + 12, y0 + 18, y0 + 21, rt_out)
    # Back legs peeking slightly higher & darker
    c.set(x0 + 3, y0 + 20, rt_out)
    c.set(x0 + 10, y0 + 20, rt_out)


def gen_ryokan_hiroen_set() -> None:
    c = Canvas(48, 32)
    shadow = P["kuro"][1]

    # Twin cozy rattan armchairs on left (x=2, y=6) & right (x=32, y=6)
    _draw_rattan_armchair(c, 2, 6, side="left")
    _draw_rattan_armchair(c, 32, 6, side="right")

    # Center Round Glass-Top Rattan Coffee Table (x=17..30, y=12..28, Class A ellipse top = 8px tall!)
    # Ground cast shadow
    c.fill_ellipse(24.0, 26.5, 6.5, 2.5, shadow)

    # Lower rattan magazine ring/shelf & 4 rattan legs (y=19..27)
    for lx, ly1, ly2, col in [
        (18, 19, 26, P["cedar"][4]),
        (29, 19, 26, P["wood"][3]),
        (21, 20, 24, P["wood"][2]),
        (26, 20, 24, P["wood"][2]),
    ]:
        c.vline(lx, ly1, ly2, col)
        c.vline(lx + (1 if lx < 24 else -1), ly1, ly2, P["wood"][1])

    # Lower woven rattan shelf visible between legs (y=22..24, x=19..28)
    c.fill_ellipse(23.5, 23.0, 4.5, 1.8, P["straw"][2])
    c.hline(20, 27, 23, P["straw"][4])
    # Tiny ryokan travel brochure on lower shelf
    c.fill_rect(22, 22, 25, 23, P["white"][5])
    c.set(23, 22, P["red"][3])

    # Round table rim & 8px tall elliptical glass top (cx=23.5, cy=16.0, rx=6.5, ry=4.0 -> y=12..20)
    c.fill_ellipse(23.5, 16.5, 6.6, 4.2, P["wood"][1])    # outer dark outline + 1px front rim thickness
    c.fill_ellipse(23.5, 15.8, 6.4, 3.8, P["cedar"][4])   # warm rattan rim
    c.fill_ellipse(23.5, 15.6, 5.8, 3.3, P["straw"][4])   # bright top rattan braid
    # Recessed circular glass surface (cx=23.5, cy=15.6, rx=4.7, ry=2.5)
    c.fill_ellipse(23.5, 15.6, 4.7, 2.5, P["glass"][3])
    c.fill_ellipse(23.2, 15.4, 3.8, 1.9, P["glass"][4])
    # Crisp diagonal specular glass reflection streaks
    c.line(20, 16, 23, 14, P["glass"][6])
    c.line(22, 17, 26, 14, P["coolwhite"][5])
    c.set(26, 16, P["glass"][5])
    # Front rattan rim highlight
    c.hline(20, 27, 19, P["cedar"][5])
    c.hline(20, 27, 20, P["wood"][2])

    # Small ceramic teacup / coaster resting on glass tabletop
    c.fill_rect(24, 15, 25, 16, P["white"][6])
    c.set(24, 15, P["green"][4])

    c.save("jp-j06-ryokan-hiroen-set")


# ==============================================================================
# 4. jp-j06-ryokan-safe-fridge (32x32, 2x2, Class A)
# Authentic Japanese ryokan guestroom amenity cabinet housing a compact hotel
# safe, mini fridge, electric kettle, and cream rotary/button room phone
# ==============================================================================
def gen_ryokan_safe_fridge() -> None:
    c = Canvas(32, 32)
    shadow = P["kuro"][1]
    wd_out = P["darkwood"][0]
    wd_dk = P["darkwood"][2]
    wd_md = P["wood"][3]
    wd_lt = P["cedar"][3]
    wd_hi = P["cedar"][5]

    # Ground shadow
    c.fill_rect(3, 29, 30, 31, shadow)
    c.vline(30, 9, 30, shadow)

    # Cabinet Class A Body (x=2..29, y=6..29)
    # 6px deep 3/4 cedar countertop (y=6..11) + 1px front highlight lip (y=11) + 1px eave shadow (y=12)
    c.stroke_rect(2, 6, 29, 29, wd_out)
    c.fill_rect(3, 7, 28, 11, wd_lt)
    c.hline(3, 28, 7, P["cedar"][2])
    c.hline(4, 27, 9, P["cedar"][4])
    c.hline(3, 28, 11, wd_hi)    # crisp 1px front counter edge
    c.hline(3, 28, 12, wd_dk)    # 1px under-counter shadow

    # Cabinet front carcass (y=13..29) with central wooden divider at x=15..16
    c.fill_rect(3, 13, 28, 28, wd_md)
    c.vline(3, 13, 28, P["wood"][4])
    c.vline(28, 13, 28, wd_dk)
    c.fill_rect(15, 13, 16, 28, wd_md)
    c.vline(15, 13, 28, wd_out)
    # Bottom wooden plinth kickboard (y=28..29)
    c.hline(3, 28, 28, wd_dk)
    c.hline(2, 29, 29, wd_out)

    # LEFT COMPARTMENT (x=4..14, y=13..27): Compact Ryokan Mini-Fridge
    c.stroke_rect(4, 13, 14, 27, P["steel"][1])
    c.fill_rect(5, 14, 13, 25, P["coolwhite"][4])
    # Fridge door subtle 3D bevel
    c.hline(5, 13, 14, P["coolwhite"][5])
    c.vline(5, 14, 25, P["coolwhite"][5])
    c.vline(13, 15, 25, P["coolwhite"][2])
    # Recessed top handle pocket & tiny silver brand badge
    c.fill_rect(6, 15, 10, 16, P["coolwhite"][1])
    c.hline(6, 10, 16, P["coolwhite"][5])
    c.set(11, 18, P["steel"][3])
    c.set(12, 18, P["steel"][4])
    # Fridge lower vent grille
    c.hline(5, 13, 26, P["steel"][2])
    for vx in range(6, 13, 2):
        c.set(vx, 26, P["kuro"][1])

    # RIGHT UPPER COMPARTMENT (x=17..27, y=13..20): Compact Hotel Safe (金庫)
    c.fill_rect(17, 13, 27, 20, P["kuro"][1])  # dark recess
    c.stroke_rect(17, 14, 27, 20, P["steel"][1])
    c.fill_rect(18, 15, 26, 19, P["steel"][3])
    c.hline(18, 26, 15, P["steel"][5])
    # Safe digital keypad + green LED + turn knob
    c.fill_rect(19, 16, 21, 18, P["kuro"][2])
    c.set(19, 16, P["coolwhite"][4])
    c.set(21, 16, P["coolwhite"][4])
    c.set(19, 18, P["coolwhite"][4])
    c.set(21, 18, P["green"][4])  # ready indicator LED
    # Turn handle / key cylinder on right
    c.fill_rect(23, 16, 25, 18, P["steel"][5])
    c.set(24, 17, P["steel"][1])

    # Shelf divider at y=21
    c.hline(17, 27, 21, wd_lt)
    c.hline(17, 27, 22, wd_out)

    # RIGHT LOWER CUBBY (x=17..27, y=23..27): Ice bucket & twin inverted water glasses on tray
    c.fill_rect(17, 23, 27, 27, P["darkwood"][1])
    # Stainless/wooden ice bucket (x=18..21, y=24..27)
    c.fill_rect(18, 24, 21, 27, P["cedar"][4])
    c.hline(18, 21, 24, P["steel"][5])
    c.vline(18, 24, 27, P["wood"][2])
    # Twin clear glasses (x=23..26, y=25..27)
    c.fill_rect(23, 25, 24, 27, P["glass"][5])
    c.set(23, 25, P["white"][6])
    c.fill_rect(25, 25, 26, 27, P["glass"][4])
    c.set(25, 25, P["glass"][6])

    # ON TOP LEFT (x=4..13, y=3..10): Classic Cream Ryokan Room Telephone
    c.fill_rect(5, 9, 13, 10, wd_dk)  # contact shadow on counter
    # Sloped cream phone body
    c.fill_rect(5, 5, 12, 9, P["cream"][5])
    c.stroke_rect(5, 5, 12, 9, P["cream"][1])
    c.fill_rect(6, 5, 11, 8, P["cream"][5])
    c.hline(6, 11, 8, P["cream"][6])
    # Push-button keypad matrix (3x2 dots)
    for kx in (7, 9, 10):
        c.set(kx, 6, P["stone"][2])
        c.set(kx, 7, P["stone"][3])
    # Cradled cream handset across top (x=4..13, y=3..5)
    c.fill_rect(4, 3, 6, 5, P["cream"][4])   # left earpiece
    c.fill_rect(11, 3, 13, 5, P["cream"][4])  # right mouthpiece
    c.fill_rect(6, 3, 11, 4, P["cream"][6])   # handset grip bar
    c.hline(5, 12, 2, P["cream"][1])
    c.set(4, 4, P["cream"][1])
    c.set(13, 4, P["cream"][1])
    # Coiled phone cord on left
    c.set(4, 7, P["cream"][2])
    c.set(4, 8, P["cream"][3])

    # ON TOP RIGHT (x=18..26, y=1..10): Japanese Electric Hot-Water Kettle Pot (湯沸かしポット)
    c.fill_rect(19, 9, 26, 10, wd_dk)  # contact shadow
    # Cylindrical white/silver pot body
    c.fill_rect(19, 3, 25, 9, P["white"][5])
    c.vline(18, 3, 9, P["coolwhite"][1])
    c.vline(26, 3, 9, P["coolwhite"][1])
    c.hline(19, 25, 9, P["coolwhite"][1])
    c.vline(19, 3, 8, P["white"][6])      # left highlight
    c.vline(25, 3, 8, P["coolwhite"][3])  # right cylinder shading
    # Elliptical top lid cap (y=1..3) with dark dispense button
    c.hline(19, 25, 1, P["coolwhite"][1])
    c.fill_rect(19, 2, 25, 3, P["coolwhite"][4])
    c.hline(20, 24, 2, P["white"][6])
    c.set(22, 2, P["kuro"][3])            # push/dispense button
    c.set(18, 4, P["kuro"][2])            # front-left spout lip
    # Vertical blue water-level sight gauge window
    c.vline(22, 5, 8, P["glass"][3])
    c.set(22, 5, P["glass"][5])
    c.set(21, 8, P["red"][3])             # tiny warm indicator lamp
    # Side handle loop (x=26..27)
    c.vline(27, 4, 7, P["coolwhite"][2])

    c.save("jp-j06-ryokan-safe-fridge")


# ==============================================================================
# 5. jp-j06-ryokan-yukata-chest (32x32, 2x2, Class C)
# Traditional ryokan guestroom cedar clothes rack draped with crisp guest yukata
# and woven bamboo bath-tote basket at its feet
# ==============================================================================
def gen_ryokan_yukata_chest() -> None:
    c = Canvas(32, 32)
    shadow = P["kuro"][1]
    rk_out = P["darkwood"][0]
    rk_dk = P["darkwood"][2]
    rk_md = P["wood"][3]
    rk_lt = P["cedar"][4]
    rk_hi = P["cedar"][5]

    # Ground cast shadows for clothes rack feet + bath-tote basket
    c.hline(2, 9, 28, shadow)
    c.hline(16, 23, 28, shadow)
    c.fill_rect(18, 28, 30, 30, shadow)

    # Cedar Clothes Rack (衣桁 iko) — Class C open frame (x=3..22, y=2..28)
    # 3/4 perpendicular trestle feet (back foot higher y=25..26, front foot lower y=27..28)
    for fx in (4, 20):
        # Back splayed foot
        c.hline(fx - 2, fx, 25, rk_dk)
        c.hline(fx - 2, fx, 26, rk_out)
        # Front splayed foot
        c.hline(fx, fx + 3, 27, rk_lt)
        c.hline(fx, fx + 3, 28, rk_out)

    # Vertical outer cedar posts (x=4..5 and x=19..20, y=2..27)
    for px in (4, 19):
        c.vline(px, 2, 27, rk_out)
        c.vline(px + 1, 2, 27, rk_lt)
    # Lower horizontal stretcher bar (y=24..25) & mid bar (y=13)
    c.hline(5, 19, 24, rk_md)
    c.hline(5, 19, 25, rk_out)
    c.hline(5, 19, 13, rk_dk)

    # Top crossbar with projecting finial ends (x=2..22, y=3..4)
    c.hline(2, 22, 3, rk_hi)
    c.hline(2, 22, 4, rk_out)
    c.set(2, 2, rk_lt)
    c.set(22, 2, rk_lt)

    # Draped Crisp White-and-Indigo Guest Yukata over left/center of rack (x=5..15, y=3..23)
    w_md, w_lt, w_hi = P["white"][3], P["white"][5], P["white"][6]
    nv_dk, nv_md, nv_lt = P["navy"][1], P["navy"][2], P["navy"][4]

    # Top folded shoulder thickness over crossbar (y=3..5)
    c.fill_rect(6, 3, 15, 5, w_hi)
    c.hline(6, 15, 2, P["coolwhite"][2])
    # Left hanging wide yukata sleeve (tamoto, x=5..8, y=5..15)
    c.fill_rect(5, 5, 8, 15, w_lt)
    c.vline(5, 5, 15, P["coolwhite"][1])
    c.hline(5, 8, 15, P["coolwhite"][1])
    c.vline(6, 5, 14, w_hi)
    # Main hanging yukata body (x=8..15, y=5..23)
    c.fill_rect(8, 5, 15, 23, w_lt)
    c.vline(15, 5, 23, P["coolwhite"][1])
    c.hline(8, 15, 23, P["coolwhite"][1])
    c.vline(9, 5, 22, w_hi)
    c.vline(12, 8, 22, w_md)  # center overlap vertical fold
    # Indigo collar lapel band (eri) diagonal across chest
    c.line(8, 4, 12, 11, nv_dk)
    c.line(9, 4, 13, 11, nv_md)
    # Traditional indigo geometric kasuri diamonds scattered cleanly on white fabric
    for kx, ky in [(6, 8), (7, 12), (10, 13), (14, 9), (10, 18), (13, 16), (11, 21)]:
        c.set(kx, ky, nv_md)
        c.set(kx + 1, ky, nv_lt)

    # Draped Crimson Obi Sash beside yukata on right side of rack (x=16..18, y=3..17)
    c.fill_rect(16, 3, 18, 17, P["red"][3])
    c.vline(16, 3, 17, P["red"][4])
    c.vline(18, 3, 17, P["red"][1])
    c.hline(16, 18, 17, P["red"][1])
    c.hline(16, 17, 15, P["yellow"][4])  # gold brocade stripe near obi tip

    # Woven Bamboo Bath-Tote Basket (湯かご) at feet on right-front (x=17..29, y=17..29)
    bm_out = P["wood"][1]
    bm_dk = P["straw"][1]
    bm_md = P["straw"][3]
    bm_lt = P["straw"][4]
    bm_hi = P["straw"][5]

    # Arched bamboo carry handle above basket (x=20..26, y=16..20)
    c.hline(21, 25, 16, bm_out)
    c.hline(21, 25, 17, bm_lt)
    c.vline(20, 17, 20, bm_out)
    c.vline(26, 17, 20, bm_out)

    # Basket tapered woven body (y=21..28, x=18..28)
    c.fill_rect(18, 21, 28, 28, bm_md)
    c.vline(17, 21, 27, bm_out)
    c.vline(29, 21, 27, bm_out)
    c.hline(18, 28, 28, bm_out)
    # Bamboo cross-weave texture
    for by in range(22, 28):
        for bx in range(18, 29):
            c.set(bx, by, bm_lt if (bx + by) % 2 == 0 else bm_dk)
    c.vline(18, 22, 27, bm_hi)

    # Elliptical open basket rim (y=19..22, x=17..29) packed with rolled white towels & soap pouch
    c.fill_rect(18, 19, 28, 22, bm_dk)
    c.hline(18, 28, 19, bm_out)
    c.hline(18, 28, 22, bm_hi)  # bright front rim braid
    # Rolled white bath towels inside basket
    c.fill_rect(19, 19, 22, 21, P["white"][6])
    c.set(20, 20, P["red"][3])   # tiny red '♨' crest accent on towel
    c.fill_rect(23, 19, 25, 21, P["white"][5])
    c.set(24, 19, P["white"][6])
    # Tiny amber shampoo bottle peeking on right of basket
    c.fill_rect(26, 18, 27, 21, P["orange"][3])
    c.set(26, 18, P["white"][5])

    c.save("jp-j06-ryokan-yukata-chest")


# ==============================================================================
# 6. jp-j06-ryokan-shoji-lamp (16x32, 1x2, Class A)
# Warm glowing shoji-lattice cedar floor lantern (andon) casting cozy amber
# hallway illumination in a traditional Japanese inn
# ==============================================================================
def gen_ryokan_shoji_lamp() -> None:
    c = Canvas(16, 32)
    shadow = P["kuro"][1]
    wd_out = P["darkwood"][0]
    wd_dk = P["darkwood"][2]
    wd_md = P["wood"][3]
    wd_lt = P["cedar"][4]
    wd_hi = P["cedar"][5]

    # Ground cast shadow
    c.fill_rect(3, 29, 14, 30, shadow)
    c.vline(14, 27, 29, shadow)

    # Class A 5px deep 3/4 Top Cap (x=2..13, y=3..8)
    # Tiny top wooden handle arch / corner ears
    c.set(3, 2, wd_out)
    c.set(12, 2, wd_out)
    c.stroke_rect(2, 3, 13, 8, wd_out)
    c.fill_rect(3, 4, 12, 7, wd_lt)
    # Recessed glowing open/washi top aperture inside cedar top frame (x=5..10, y=4..6)
    c.fill_rect(5, 4, 10, 6, P["orange"][4])
    c.fill_rect(6, 5, 9, 6, P["yellow"][5])
    # 1px bright front cedar cornice edge (y=7) + dark eave shadow (y=8..9)
    c.hline(3, 12, 7, wd_hi)
    c.hline(2, 13, 8, wd_out)
    c.hline(3, 12, 9, wd_dk)

    # Tall Shoji-Lattice Lantern Body (x=3..12, y=9..25)
    c.vline(3, 9, 25, wd_out)
    c.vline(12, 9, 25, wd_out)
    c.vline(4, 9, 25, wd_md)
    c.vline(11, 9, 25, wd_dk)

    # Warm Glowing Washi Paper Core (x=5..10, y=10..24) — radial warm amber gradient
    for wy in range(10, 25):
        for wx in range(5, 11):
            dist = abs(wx - 7.5) + abs(wy - 17.5) * 0.45
            if dist < 1.8:
                col = P["cream"][6]
            elif dist < 2.9:
                col = P["yellow"][5]
            elif dist < 4.0:
                col = P["orange"][5]
            else:
                col = P["orange"][4]
            c.set(wx, wy, col)

    # Fine Cedar Kumiko Lattice Grid across glowing shoji paper
    for ly in (13, 17, 21):
        c.hline(5, 10, ly, wd_md)
    c.vline(7, 10, 12, wd_md)
    c.vline(8, 18, 24, wd_md)
    # Delicate traditional pine/wave silhouette motif at center pane (y=14..16)
    c.set(7, 15, P["orange"][3])
    c.set(8, 15, P["orange"][3])
    c.set(8, 14, P["orange"][4])

    # Sturdy Stepped Cedar Base Plinth & Corner Feet (x=2..13, y=25..29)
    c.stroke_rect(2, 25, 13, 28, wd_out)
    c.hline(3, 12, 25, wd_hi)  # warm upward-lit top lip of base!
    c.hline(3, 12, 26, wd_lt)
    c.hline(3, 12, 27, wd_dk)
    # Twin corner block feet (y=28..29)
    c.fill_rect(2, 28, 4, 29, wd_dk)
    c.hline(2, 4, 29, wd_out)
    c.fill_rect(11, 28, 13, 29, wd_dk)
    c.hline(11, 13, 29, wd_out)

    c.save("jp-j06-ryokan-shoji-lamp")


# ==============================================================================
# 7. jp-j06-ryokan-mirror-van (32x32, 2x2, Class A)
# Refined Japanese traditional low wooden dressing mirror stand (kyodai) with
# red brocade mirror cover and cosmetic box
# ==============================================================================
def gen_ryokan_mirror_van() -> None:
    c = Canvas(32, 32)
    shadow = P["kuro"][1]
    ur_out = P["darkwood"][0]
    ur_dk = P["aka"][1]
    ur_md = P["aka"][2]
    ur_lt = P["aka"][4]
    ur_hi = P["cedar"][5]

    # Ground shadow under kyodai & side cosmetic box
    c.fill_rect(3, 28, 30, 30, shadow)

    # MAIN KYODAI LOW DRAWER PEDESTAL (x=2..21, y=18..29) — Class A 5px deep 3/4 top (y=18..22)
    c.stroke_rect(2, 18, 21, 29, ur_out)
    c.fill_rect(3, 19, 20, 22, ur_lt)
    c.hline(3, 20, 19, ur_md)
    c.hline(3, 20, 22, ur_hi)  # bright front edge of vanity counter
    c.hline(3, 20, 23, ur_out)

    # Drawers on front face (y=24..28): two small upper drawers + one wide lower drawer
    c.fill_rect(3, 24, 20, 28, ur_md)
    c.hline(3, 20, 26, ur_out)  # horizontal drawer seam
    c.vline(11, 24, 25, ur_out) # upper split seam
    c.vline(12, 24, 25, ur_dk)
    # Brass drawer pulls
    c.set(7, 25, P["yellow"][4])
    c.set(16, 25, P["yellow"][4])
    c.hline(11, 12, 27, P["yellow"][4])

    # Cosmetics & Tsugegushi Boxwood Comb resting on 5px 3/4 counter (y=18..21)
    # Boxwood comb on left (x=4..7, y=20..21)
    c.hline(4, 7, 20, P["yellow"][4])
    c.set(5, 21, P["yellow"][2])
    c.set(7, 21, P["yellow"][2])
    # Tiny porcelain lotion bottle & pink powder jar on right of mirror base (x=17..20, y=17..21)
    c.fill_rect(18, 17, 19, 20, P["white"][6])
    c.set(18, 16, P["pink"][3])
    c.fill_rect(15, 19, 16, 20, P["pink"][4])

    # UPRIGHT MIRROR STAND & MIRROR FRAME (x=5..18, y=2..19)
    # Twin carved upright support posts anchored on pedestal top (x=5..6 and x=17..18)
    for px in (5, 17):
        c.vline(px, 4, 19, ur_out)
        c.vline(px + 1, 4, 19, ur_md)
        c.set(px, 3, ur_lt)

    # Mirror wooden frame (x=7..16, y=2..17)
    c.stroke_rect(7, 2, 16, 17, ur_out)
    c.hline(7, 16, 3, ur_lt)  # 2px top bezel cap

    # Gleaming Beveled Mirror Glass (x=8..15, y=4..16)
    c.fill_rect(8, 4, 15, 16, P["glass"][4])
    c.fill_rect(9, 5, 14, 15, P["glass"][5])
    # Crisp diagonal mirror reflections
    c.line(9, 13, 14, 8, P["coolwhite"][5])
    c.line(9, 15, 14, 10, P["glass"][6])
    c.vline(8, 8, 16, P["glass"][2])
    c.hline(8, 15, 16, P["glass"][2])

    # Draped Red-and-Gold Silk Brocade Mirror Cover (鏡掛け kagami-kake) over top half (x=7..16, y=2..9)
    c.fill_rect(7, 2, 16, 8, P["red"][2])
    c.hline(7, 16, 2, P["red"][1])
    c.hline(8, 15, 3, P["red"][4])  # top fold highlight
    c.fill_rect(8, 4, 15, 7, P["red"][3])
    # Asymmetrical folded-up corner & golden floral crest + gold fringe tassels at y=8..9
    c.set(10, 5, P["yellow"][5])
    c.set(11, 5, P["yellow"][4])
    c.set(10, 6, P["cream"][6])
    c.set(13, 6, P["yellow"][4])
    c.hline(7, 13, 8, P["yellow"][4])  # gold tassel hem on left-center
    c.hline(14, 16, 7, P["yellow"][4]) # lifted corner on right revealing more mirror!
    c.set(8, 9, P["yellow"][3])
    c.set(10, 9, P["yellow"][3])
    c.set(12, 9, P["yellow"][3])

    # MATCHING SIDE COSMETIC BOX (化粧箱 haribako/keshobako) on right (x=22..29, y=19..29)
    # Class A mini chest: 4px 3/4 lid top (y=19..22) + front body (y=23..29)
    c.stroke_rect(22, 19, 29, 29, ur_out)
    c.fill_rect(23, 20, 28, 22, P["aka"][3])
    c.hline(23, 28, 20, P["aka"][2])
    c.hline(23, 28, 22, P["aka"][5])  # lid front bevel
    c.hline(23, 28, 23, ur_out)       # lid seam
    c.fill_rect(23, 24, 28, 28, ur_dk)
    c.hline(23, 28, 26, ur_out)
    # Tiny gold clasp & drawer pull
    c.set(25, 23, P["yellow"][5])
    c.set(26, 23, P["yellow"][4])
    c.set(25, 27, P["yellow"][4])

    c.save("jp-j06-ryokan-mirror-van")


# ==============================================================================
# 8. jp-j06-ryokan-ikebana-alc (32x48, 2x3, Class C)
# Stately ceramic vase overflowing with seasonal plum/cherry branches and white
# lilies arranged artfully on a dark lacquered display stand
# ==============================================================================
def _draw_blossom_cluster(c: Canvas, cx: int, cy: int, bright: bool = True) -> None:
    """Draws a multi-pixel layered pink plum/sakura blossom cluster (no flat single dots)."""
    p_dk, p_md, p_lt, p_hi = P["pink"][1], P["pink"][3], P["pink"][4], P["pink"][5]
    c.set(cx, cy, P["red"][3])  # crimson stamen center
    c.set(cx - 1, cy, p_hi if bright else p_lt)
    c.set(cx + 1, cy, p_lt if bright else p_md)
    c.set(cx, cy - 1, P["white"][6] if bright else p_hi)
    c.set(cx, cy + 1, p_md if bright else p_dk)


def _draw_white_lily(c: Canvas, cx: int, cy: int) -> None:
    """Draws a sculpted 5x5 white lily blossom with golden stamen core."""
    w_sh, w_lt, w_hi = P["coolwhite"][3], P["white"][5], P["white"][6]
    # Star-shaped 6-petal silhouette
    for dx, dy, col in [
        (-2, -1, w_hi), (-1, -1, w_hi), (0, -2, w_hi), (0, -1, w_hi),
        (1, -1, w_lt), (2, -1, w_lt),
        (-2, 1, w_lt), (-1, 0, w_hi), (1, 0, w_lt), (2, 1, w_sh),
        (-1, 1, w_lt), (0, 1, w_lt), (0, 2, w_sh), (1, 1, w_sh),
    ]:
        c.set(cx + dx, cy + dy, col)
    # Golden-orange lily stamen center
    c.set(cx, cy, P["yellow"][4])
    c.set(cx + 1, cy, P["orange"][4])


def gen_ryokan_ikebana_alc() -> None:
    c = Canvas(32, 48)
    shadow = P["kuro"][1]

    # Ground cast shadow beneath display stand
    c.fill_rect(4, 43, 28, 46, shadow)

    # DARK LACQUERED DISPLAY STAND (花台 kadai) — x=4..27, y=33..45
    # 6px deep 3/4 glossy urushi top plane (y=33..38) + carved cabriole legs (y=39..45)
    ur_out = P["darkwood"][0]
    ur_dk = P["darkwood"][1]
    ur_md = P["darkwood"][3]
    ur_lt = P["aka"][2]
    ur_hi = P["aka"][4]

    # Back recessed stand legs (depth offset: higher & darker)
    c.fill_rect(7, 39, 9, 43, ur_out)
    c.fill_rect(22, 39, 24, 43, ur_out)

    # Glossy 3/4 Stand Top Surface (x=4..27, y=33..38)
    c.stroke_rect(4, 33, 27, 38, ur_out)
    c.fill_rect(5, 34, 26, 37, ur_dk)
    # Subtle crimson-urushi lacquer sheen & gold/crimson woven mat center
    c.hline(5, 26, 34, ur_md)
    c.fill_rect(8, 34, 23, 37, P["red"][1])
    c.stroke_rect(8, 34, 23, 37, P["aka"][3])
    c.hline(5, 26, 38, ur_hi)  # bright crimson-lacquer front bevel edge
    c.hline(4, 27, 39, ur_out) # carved apron top rail
    c.hline(7, 24, 40, ur_lt)  # decorative openwork stretcher

    # Curved front scroll legs (left x=5..7, right x=24..26, y=39..45)
    for lx in (5, 24):
        c.fill_rect(lx, 39, lx + 2, 44, ur_dk)
        c.vline(lx, 39, 44, ur_out)
        c.vline(lx + 1, 40, 44, ur_lt)
        c.vline(lx + 2, 39, 44, ur_out)
    c.hline(4, 7, 45, ur_out)   # left scrolled foot toe
    c.hline(24, 27, 45, ur_out) # right scrolled foot toe

    # STATELY GLAZED CERAMIC VASE (x=9..22, y=21..36) resting on display stand
    # Contact shadow ellipse on stand top
    c.hline(10, 21, 36, ur_out)
    c.hline(11, 20, 37, ur_out)

    # Baluster amphora profile (width per row y=21..35)
    vase_spans = {
        21: (12, 19),  # flared mouth rim top
        22: (11, 20),  # flared mouth lip
        23: (12, 19),  # neck constriction
        24: (11, 20),
        25: (10, 21),  # broad shoulder
        26: (9, 22),
        27: (9, 22),
        28: (9, 22),
        29: (9, 22),
        30: (10, 21),  # tapering belly
        31: (10, 21),
        32: (10, 21),
        33: (11, 20),
        34: (11, 20),
        35: (12, 19),  # foot ring
    }
    for vy, (vx1, vx2) in vase_spans.items():
        for vx in range(vx1, vx2 + 1):
            if vx == vx1 or vx == vx2:
                col = P["tile"][0]
            else:
                rel = (vx - vx1) / max(1, (vx2 - vx1))
                # Upper shoulder teal-celadon ash-glaze drip over deep indigo-slate ceramic
                in_glaze_drip = vy <= 27 + ((vx * 3) % 3)
                if in_glaze_drip:
                    if rel < 0.28:
                        col = P["teal"][4]
                    elif rel < 0.55:
                        col = P["teal"][3]
                    elif rel < 0.8:
                        col = P["teal"][2]
                    else:
                        col = P["teal"][1]
                else:
                    if rel < 0.28:
                        col = P["tile"][4]
                    elif rel < 0.55:
                        col = P["tile"][3]
                    elif rel < 0.8:
                        col = P["tile"][2]
                    else:
                        col = P["tile"][1]
            c.set(vx, vy, col)
    # Specular ceramic highlight on upper-left shoulder & elliptical mouth interior
    c.vline(11, 25, 28, P["teal"][5])
    c.hline(12, 19, 21, P["cream"][4])  # unglazed stoneware rim lip
    c.hline(13, 18, 22, P["kuro"][1])   # dark vase opening

    # SWEEPING ASYMMETRIC IKEBANA ARRANGEMENT (y=2..23, x=2..29)
    br_dk, br_md, br_lt = P["darkwood"][1], P["wood"][2], P["wood"][4]

    # 1) Tall 'Shin' gnarled plum/cherry branch sweeping high upper-left (y=3..21)
    c.fill_rect(14, 19, 16, 22, br_dk)  # sturdy gnarled main stem base anchored in vase mouth
    c.set(14, 20, br_md)
    c.line(15, 21, 12, 14, br_dk)
    c.line(14, 21, 11, 14, br_md)
    c.line(11, 14, 8, 7, br_dk)
    c.line(12, 13, 9, 7, br_lt)
    c.line(8, 7, 5, 3, br_dk)
    c.line(11, 11, 15, 5, br_md)  # secondary upper fork
    c.line(8, 9, 3, 9, br_md)     # left lateral twig

    # 2) Graceful 'Soe' branch arching wide to the right (y=8..21)
    c.line(17, 21, 22, 14, br_dk)
    c.line(18, 20, 23, 14, br_md)
    c.line(23, 14, 28, 11, br_dk)
    c.line(22, 15, 28, 17, br_md) # lower-right cascading twig
    c.line(20, 13, 24, 8, br_md)  # upper-right sprig

    # Deep emerald foliage leaves around vase mouth & mid stems (before flowers so blossoms pop on top!)
    lf_dk, lf_md, lf_lt, lf_hi = (
        P["foliage"][1],
        P["foliage"][3],
        P["foliage"][4],
        P["foliage"][5],
    )
    # Arching lily blades left, right, and center
    c.line(13, 21, 6, 17, lf_md)
    c.line(13, 22, 5, 19, lf_lt)
    c.line(12, 22, 7, 23, lf_dk)
    c.line(18, 21, 25, 19, lf_md)
    c.line(19, 22, 26, 22, lf_dk)
    c.line(16, 18, 18, 12, lf_lt)
    for lx, ly, col in [
        (10, 16, lf_hi), (11, 17, lf_lt), (20, 17, lf_lt), (21, 18, lf_md),
        (14, 13, lf_lt), (17, 13, lf_md), (9, 12, lf_md), (22, 12, lf_lt),
    ]:
        c.fill_rect(lx, ly, lx + 1, ly + 1, col)

    # Seasonal pink-and-white plum/cherry blossom clusters along gnarled twigs
    for bx, by, br in [
        (5, 3, True),
        (8, 6, True),
        (4, 9, True),
        (15, 5, True),
        (13, 9, False),
        (24, 8, True),
        (27, 11, False),
        (23, 13, True),
        (28, 17, False),
    ]:
        _draw_blossom_cluster(c, bx, by, bright=br)
    # Extra crisp cherry buds at branch tips
    for px, py in [(3, 3), (16, 3), (26, 7), (29, 11), (2, 9)]:
        c.set(px, py, P["pink"][4])

    # Focal 'Hikae' twin white lilies arranged artfully above vase mouth
    _draw_white_lily(c, 12, 18)
    _draw_white_lily(c, 18, 16)

    c.save("jp-j06-ryokan-ikebana-alc")


# ==============================================================================
# 9. jp-j06-ryokan-scroll-stand (48x32, 3x2, Class B)
# Serene ryokan tokonoma display shelf featuring an ink-wash mountain hanging
# scroll beside a sculpted miniature pine bonsai
# ==============================================================================
def gen_ryokan_scroll_stand() -> None:
    c = Canvas(48, 32)
    shadow = P["kuro"][1]

    # Ground shadow under tokonoma dais
    c.fill_rect(3, 29, 46, 30, shadow)

    # TOKONOMA STEPPED DISPLAY DAIS & CHIGAIDANA LOW SHELF (x=2..45, y=20..29)
    # Class B thick lower platform: 5px deep 3/4 tatami/lacquer dais top (y=22..26) + dark urushi front rail (y=27..29)
    ur_out = P["darkwood"][0]
    ur_dk = P["darkwood"][2]
    ur_md = P["wood"][3]
    ur_lt = P["cedar"][3]

    # Main full-width tokonoma platform (x=2..45, y=22..29)
    c.stroke_rect(2, 22, 45, 29, ur_out)
    # 5px deep 3/4 woven tatami alcove mat surface (y=23..26)
    c.fill_rect(3, 23, 44, 26, P["moss"][4])
    for ty in range(23, 27):
        for tx in range(4, 44, 2):
            c.set(tx, ty, P["straw"][3] if (tx + ty) % 4 == 0 else P["moss"][3])
    # Dark brocade tatami beri border on left & right edges
    c.vline(3, 23, 26, P["midori"][1])
    c.vline(44, 23, 26, P["midori"][1])
    # Glossy dark keyaki tokogamachi front rail (y=27..29)
    c.hline(3, 44, 27, ur_lt)  # crisp 1px front highlight bevel
    c.hline(3, 44, 28, ur_dk)
    c.hline(2, 45, 29, ur_out)

    # Slightly elevated keyaki bonsai display board (花台 / 地板) on right half (x=26..44, y=19..25)
    c.fill_rect(27, 25, 44, 26, P["moss"][2])  # board shadow on tatami
    c.stroke_rect(26, 19, 43, 24, ur_out)
    c.fill_rect(27, 20, 42, 23, P["wood"][4])
    c.hline(27, 42, 20, P["wood"][3])
    c.hline(27, 42, 23, P["cedar"][5])  # bright front lip of display shelf
    c.hline(27, 42, 24, ur_dk)          # front thickness

    # LEFT HALF (x=5..22, y=1..22): INK-WASH MOUNTAIN HANGING SCROLL (掛け軸 kakejiku — Class B flat panel)
    # Hanging cord triangle at top center (x=11..16, y=1..2) & brass nail
    c.set(13, 0, P["yellow"][4])
    c.set(14, 0, P["yellow"][3])
    c.line(13, 1, 9, 2, P["straw"][2])
    c.line(14, 1, 18, 2, P["straw"][2])

    # Top thin wooden hanging rod (hassoh, x=6..21, y=2)
    c.hline(6, 21, 2, ur_dk)
    c.set(5, 2, P["cream"][5])
    c.set(22, 2, P["cream"][4])

    # Scroll subtle drop shadow to the right
    c.vline(22, 3, 21, P["kuro"][2])

    # Celadon-sage silk brocade mounting (hyogu, x=6..21, y=3..20)
    c.stroke_rect(6, 3, 21, 20, P["midori"][2])
    c.fill_rect(7, 3, 20, 20, P["midori"][5])
    c.hline(7, 20, 3, P["midori"][4])
    # Two vertical golden silk futai streamers hanging from top rod
    c.vline(10, 3, 5, P["straw"][4])
    c.vline(17, 3, 5, P["straw"][4])

    # Inner Washi Paper Sumi-e Artwork Frame (x=8..19, y=5..18)
    c.stroke_rect(8, 5, 19, 18, P["straw"][3])
    c.fill_rect(9, 6, 18, 17, P["cream"][6])
    c.hline(9, 18, 6, P["cream"][5])

    # Ink-Wash (水墨画) Distant Misty Mountain Peaks & Waterfall + Cliff Pine!
    # Distant pale misty mountain peak on right (x=13..18, y=7..12)
    c.line(13, 11, 16, 7, P["ibushi"][5])
    c.line(16, 7, 18, 10, P["ibushi"][4])
    c.fill_rect(14, 9, 17, 11, P["ibushi"][6])
    c.set(16, 8, P["ibushi"][4])

    # Foreground bold sumi-ink craggy mountain peak on left-center (x=9..15, y=8..16)
    c.line(9, 14, 12, 8, P["kuro"][2])
    c.line(12, 8, 15, 14, P["kuro"][3])
    c.fill_rect(10, 11, 14, 15, P["kuro"][4])
    c.vline(11, 10, 14, P["kuro"][2])
    # Misty cloud band floating across mountain waist (y=13,15)
    c.hline(10, 17, 13, P["cream"][6])
    c.hline(12, 18, 15, P["white"][6])
    # Tiny white waterfall thread plunging down cliff
    c.vline(13, 11, 16, P["white"][6])
    # Tiny dark ink pine silhouette jutting from left cliff
    c.hline(9, 11, 11, P["kuro"][1])
    c.set(10, 10, P["kuro"][1])
    # Crimson 1x2 artist hanko seal stamp in lower-right corner of painting!
    c.set(17, 16, P["red"][3])
    c.set(17, 17, P["red"][4])

    # Bottom heavy cylindrical roller rod (軸棒 jiku, x=5..22, y=21..22) with ivory end knobs
    c.hline(6, 21, 21, ur_md)
    c.hline(6, 21, 22, ur_out)
    c.fill_rect(4, 21, 5, 22, P["cream"][5])
    c.set(4, 22, P["cream"][3])
    c.fill_rect(22, 21, 23, 22, P["cream"][4])
    c.set(23, 22, P["cream"][2])

    # COMPANION INCENSE BURNER / VIEWING STONE between scroll & bonsai (x=21..24, y=22..25)
    c.fill_rect(22, 22, 24, 24, P["teal"][4])
    c.set(23, 21, P["yellow"][4])  # tiny brass lid finial
    c.hline(22, 24, 24, P["teal"][1])

    # RIGHT HALF (x=27..44, y=4..22): SCULPTED MINIATURE PINE BONSAI (松盆栽)
    # Oval glazed cobalt-blue ceramic bonsai pot (x=30..40, y=17..21)
    c.fill_rect(30, 18, 40, 20, P["tile"][3])
    c.hline(29, 41, 17, P["tile"][1])
    c.hline(30, 40, 18, P["tile"][5])  # glazed pot rim highlight
    c.vline(29, 18, 20, P["tile"][0])
    c.vline(41, 18, 20, P["tile"][0])
    c.hline(30, 40, 21, P["tile"][0])
    # Tiny pot feet at corners (y=21..22)
    c.set(31, 21, P["tile"][2])
    c.set(39, 21, P["tile"][1])
    # Green velvety moss mound inside pot top (x=30..40, y=16..17)
    c.hline(31, 39, 16, P["moss"][3])
    c.hline(30, 40, 17, P["lawn"][3])
    c.set(32, 16, P["lawn"][4])

    # Gnarled sweeping aged pine bonsai trunk & branches (y=8..17)
    tr_out, tr_dk, tr_lt = P["darkwood"][1], P["wood"][3], P["cedar"][4]
    # Root flare (nebari) + S-curve trunk
    c.fill_rect(34, 15, 36, 17, tr_dk)
    c.set(33, 17, tr_lt)
    c.line(35, 15, 33, 11, tr_dk)
    c.line(34, 15, 32, 11, tr_lt)
    c.vline(36, 12, 16, tr_out)
    # Branch to left pad, top apex crown, and sweeping right cascade pad
    c.line(32, 12, 29, 12, tr_dk)
    c.line(33, 10, 35, 7, tr_lt)
    c.line(35, 12, 40, 13, tr_dk)

    # Three Distinct Cloud-Pruned Pine Needle Pads (layered dark-to-bright pixel clusters!)
    nd_out, nd_dk, nd_md, nd_lt, nd_hi = (
        P["foliage"][0],
        P["foliage"][1],
        P["foliage"][3],
        P["foliage"][4],
        P["foliage"][5],
    )

    def _pine_pad(px1: int, py1: int, px2: int, py2: int) -> None:
        c.fill_rect(px1 + 1, py1, px2 - 1, py2, nd_md)
        c.hline(px1, px2, py2 - 1, nd_dk)
        c.hline(px1 + 1, px2 - 1, py2, nd_out)
        c.hline(px1 + 1, px2 - 2, py1, nd_lt)
        c.hline(px1 + 2, (px1 + px2) // 2, py1, nd_hi)
        c.set(px1, py1 + 1, nd_lt)
        c.set(px2, py1 + 1, nd_dk)

    # Left lower needle cloud (x=26..32, y=10..13)
    _pine_pad(26, 10, 32, 13)
    # Right sweeping needle cloud (x=37..44, y=11..14)
    _pine_pad(37, 11, 44, 14)
    # Top apex crown needle cloud (x=31..39, y=5..8)
    _pine_pad(31, 5, 39, 8)
    c.hline(33, 36, 4, nd_hi)

    c.save("jp-j06-ryokan-scroll-stand")


# ==============================================================================
# 10. jp-j06-ryokan-washbasin (32x32, 2x2, Class A)
# Artisanal glazed-ceramic round hand-wash basin set into a warm cedar ryokan
# vanity topped with brass tap and rolled white hand towels
# ==============================================================================
def gen_ryokan_washbasin() -> None:
    c = Canvas(32, 32)
    shadow = P["kuro"][1]
    wd_out = P["darkwood"][0]
    wd_dk = P["wood"][2]
    wd_md = P["wood"][4]
    wd_lt = P["cedar"][4]
    wd_hi = P["cedar"][5]

    # Ground cast shadow
    c.fill_rect(3, 29, 30, 31, shadow)
    c.vline(30, 10, 30, shadow)

    # Cedar Vanity Back Splash Rail (x=2..29, y=5..7)
    c.stroke_rect(2, 5, 29, 7, wd_out)
    c.hline(3, 28, 6, wd_hi)

    # Class A 8px Deep Warm Cedar Vanity Countertop (x=2..29, y=7..15)
    c.stroke_rect(2, 7, 29, 15, wd_out)
    c.fill_rect(3, 8, 28, 14, wd_lt)
    # Warm hinoki woodgrain lines across counter
    c.hline(3, 28, 8, P["cedar"][3])
    c.hline(19, 27, 10, P["cedar"][5])
    c.hline(3, 28, 14, P["cedar"][6])  # bright 1px front lip
    c.hline(2, 29, 15, wd_out)
    c.hline(3, 28, 16, wd_dk)          # 1px under-counter eave shadow

    # Lower Cedar Vanity Body (x=3..28, y=16..29)
    # Left 2/3: Traditional Japanese vertical koshi cedar slat doors (x=4..20, y=17..26)
    c.fill_rect(3, 17, 28, 27, wd_md)
    c.vline(3, 16, 29, wd_out)
    c.vline(28, 16, 29, wd_out)
    c.stroke_rect(4, 17, 20, 26, wd_out)
    for sx in range(5, 20):
        col = wd_lt if sx % 2 == 1 else P["darkwood"][1]
        c.vline(sx, 18, 25, col)
    # Small dark wooden door pulls
    c.set(11, 21, P["yellow"][4])
    c.set(13, 21, P["yellow"][4])

    # Right 1/3: Open towel alcove / side brass ring with hanging white hand towel (x=21..27, y=17..26)
    c.fill_rect(21, 17, 27, 26, P["darkwood"][1])
    c.hline(22, 26, 18, P["yellow"][4])  # brass towel bar
    # Crisp hanging white guest towel
    c.fill_rect(22, 19, 26, 25, P["white"][5])
    c.vline(22, 19, 25, P["white"][6])
    c.hline(22, 26, 24, P["teal"][3])    # decorative indigo/teal stripe near hem
    c.hline(22, 26, 25, P["white"][3])

    # Bottom wooden apron & short sturdy vanity legs (y=27..29)
    c.hline(3, 28, 27, wd_dk)
    c.fill_rect(3, 28, 5, 29, wd_dk)
    c.hline(3, 5, 29, wd_out)
    c.fill_rect(26, 28, 28, 29, wd_dk)
    c.hline(26, 28, 29, wd_out)
    # Open slatted bottom gap shadow
    c.hline(6, 25, 28, wd_out)

    # ARTISANAL GLAZED-CERAMIC ROUND VESSEL HAND-WASH BASIN (陶器手洗い鉢, x=5..18, y=6..14)
    # Vessel exterior lower bowl wall curving onto cedar countertop (y=11..14)
    c.fill_ellipse(11.5, 11.2, 6.6, 3.3, P["tile"][0])   # outer dark ceramic outline & contact shadow
    c.fill_ellipse(11.5, 10.6, 6.3, 3.0, P["tile"][2])   # lower stoneware curved exterior
    # Upper elliptical glazed rim & interior bowl (cx=11.5, cy=9.6, rx=6.2, ry=2.7)
    c.fill_ellipse(11.5, 9.6, 6.2, 2.7, P["cream"][4])   # speckled Shigaraki ceramic rim lip
    c.fill_ellipse(11.5, 9.7, 5.2, 2.0, P["teal"][2])    # deep cobalt-teal glazed interior
    c.fill_ellipse(11.5, 10.0, 4.0, 1.4, P["teal"][3])   # clear shimmering water pool
    c.hline(9, 12, 9, P["teal"][5])                      # water highlight
    c.set(11, 10, P["yellow"][3])                        # brass center drain dot
    # Front exterior bowl highlight
    c.hline(8, 14, 12, P["tile"][4])
    c.hline(9, 12, 12, P["teal"][4])

    # ANTIQUE BRASS GOOSENECK / BAMBOO-SPOUT WATER TAP behind basin (x=10..15, y=2..8)
    br_dk, br_md, br_lt, br_hi = (
        P["yellow"][1],
        P["yellow"][3],
        P["yellow"][4],
        P["yellow"][5],
    )
    c.vline(11, 2, 6, br_md)
    c.vline(12, 2, 6, br_lt)
    c.hline(11, 13, 2, br_hi)   # arched top of tap
    c.set(13, 3, br_lt)
    c.set(13, 4, br_dk)         # downward spout tip over basin!
    c.set(13, 6, P["glass"][6]) # tiny sparkling water droplet!
    # Brass hot/cold cross handles flanking tap base
    c.set(9, 5, br_lt)
    c.set(9, 6, br_dk)
    c.set(15, 5, br_lt)
    c.set(15, 6, br_dk)

    # ROLLED WHITE HAND TOWELS ON WOODEN TRAY + AMBER SOAP DISPENSER on right counter (x=20..27, y=6..13)
    # Dark cedar towel tray (x=21..27, y=9..13)
    c.fill_rect(21, 9, 27, 13, P["darkwood"][2])
    c.stroke_rect(21, 9, 27, 13, wd_out)
    # Pyramid of 3 rolled crisp white oshibori hand towels
    # Bottom two rolls
    c.fill_rect(22, 10, 24, 12, P["white"][5])
    c.set(22, 10, P["white"][6])
    c.set(23, 11, P["coolwhite"][2])  # spiral end
    c.fill_rect(25, 10, 26, 12, P["white"][5])
    c.set(25, 11, P["coolwhite"][2])
    # Top pyramid towel roll
    c.fill_rect(23, 8, 25, 10, P["white"][6])
    c.set(24, 9, P["coolwhite"][3])

    # Tiny amber glass pump hand-soap bottle at x=19..20, y=6..9
    c.fill_rect(19, 7, 20, 9, P["orange"][3])
    c.set(19, 7, P["orange"][4])
    c.set(19, 6, br_lt)  # brass pump head

    c.save("jp-j06-ryokan-washbasin")


# ==============================================================================
# QA 4x Contact Sheet Builder
# ==============================================================================
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j06-ryokan-futon-pair", 3, 2, "A"),
    ("jp-j06-ryokan-zabuton-tbl", 3, 2, "A"),
    ("jp-j06-ryokan-hiroen-set", 3, 2, "A"),
    ("jp-j06-ryokan-safe-fridge", 2, 2, "A"),
    ("jp-j06-ryokan-yukata-chest", 2, 2, "C"),
    ("jp-j06-ryokan-shoji-lamp", 1, 2, "A"),
    ("jp-j06-ryokan-mirror-van", 2, 2, "A"),
    ("jp-j06-ryokan-ikebana-alc", 2, 3, "C"),
    ("jp-j06-ryokan-scroll-stand", 3, 2, "B"),
    ("jp-j06-ryokan-washbasin", 2, 2, "A"),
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
        "J06 Onsen, Ryokan & Sento - Batch j06_b06 (4x Nearest-Neighbor QA + 1x Thumbnails | fable-city.json)",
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

        short_label = name.replace("jp-j06-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_ryokan_futon_pair()
    gen_ryokan_zabuton_tbl()
    gen_ryokan_hiroen_set()
    gen_ryokan_safe_fridge()
    gen_ryokan_yukata_chest()
    gen_ryokan_shoji_lamp()
    gen_ryokan_mirror_van()
    gen_ryokan_ikebana_alc()
    gen_ryokan_scroll_stand()
    gen_ryokan_washbasin()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
