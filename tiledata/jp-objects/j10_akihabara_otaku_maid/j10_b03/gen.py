#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J10 Japanese Akihabara, Otaku, Retro Game Shop, Gacha & Maid Cafe — Batch j10_b03
(가챠폰(캡슐토이)·피규어·프라모델샵 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in living people (strictly unmanned gachapon dispensers, collector display cases, hobby racks & floor mats!)
  - Authentic 3/4 top-down orthographic RPG perspective (top surface + front face + contact shadow, vertical sides; flat Class C mat)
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


def _draw_pop_tag(c: Canvas, x: int, y: int, w: int = 5) -> None:
    """Draws a classic Akihabara yellow-and-red price/POP tag."""
    yl = P["yellow"]
    rd = P["red"]
    wh = P["white"]
    c.fill_rect(x, y, x + w - 1, y + 2, yl[4])
    c.hline(x, x + w - 1, y, rd[3])
    if w >= 4:
        c.set(x + 1, y + 1, rd[2])
        c.set(x + w - 2, y + 1, wh[6])


def _draw_mini_capsule_2x2(c: Canvas, x: int, y: int, col_bot: RGBA, col_top: RGBA | None = None) -> None:
    """Draws a crisp 2x2 glossy gachapon capsule (clear/white top half + colored bottom shell)."""
    top_c = col_top if col_top is not None else P["white"][6]
    c.set(x, y, top_c)
    c.set(x + 1, y, col_bot)
    c.set(x, y + 1, col_bot)
    c.set(x + 1, y + 1, col_bot)


def _draw_chrome_dial(c: Canvas, cx: int, cy: int) -> None:
    """Draws a 4x4 brushed-chrome gachapon rotary coin crank mechanism at (cx..cx+3, cy..cy+3)."""
    sl = P["steel"]
    wh = P["white"]
    kr = P["kuro"]
    c.fill_rect(cx, cy, cx + 3, cy + 3, sl[4])
    c.set(cx, cy, sl[5])
    c.set(cx + 3, cy + 3, sl[2])
    # Horizontal raised turn-handle bar with specular glint
    c.hline(cx, cx + 3, cy + 1, wh[6])
    c.hline(cx, cx + 3, cy + 2, sl[3])
    c.set(cx + 2, cy, kr[1])  # vertical coin slot at top


# ==============================================================================
# 1. jp-j10-gacha-bank-3col (48x48, 3x3, Class A) — 가챠폰 2단 3열 머신 뱅크
# ==============================================================================
def gen_gacha_bank_3col() -> None:
    """
    Colorful stacked two-tier bank of six Japanese capsule-toy gachapon machines
    packed with red, yellow, blue and pink plastic balls.
    """
    c = Canvas(48, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    sl = P["steel"]
    gl = P["glass"]
    kr = P["kuro"]
    nv = P["navy"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    bl = P["blue"]
    tl = P["teal"]
    pk = P["pink"]
    gn = P["green"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(3, 43, 45, 46, pv[0], pv[1])

    # --- 1. Class A Orthographic 3/4 Top Plane (3 Machine Lids Side by Side, x=3..44, y=2..9) ---
    # Machine Col 1 Top Lid (Red, x=3..16), Col 2 Top Lid (Yellow, x=17..30), Col 3 Top Lid (Blue, x=31..44)
    _draw_top_plane(c, 3, 2, 16, 9, kr[1], rd[2], rd[3], rd[4], rd[5], rd[1])
    _draw_top_plane(c, 17, 2, 30, 9, kr[1], or_[3], yl[3], yl[4], yl[5], or_[2])
    _draw_top_plane(c, 31, 2, 44, 9, kr[1], bl[2], bl[3], bl[4], bl[5], nv[1])

    # Chrome key-lock lid cylinders centered on each of the 3 top caps (y=4..5)
    for lx in (9, 23, 37):
        c.fill_rect(lx, 4, lx + 1, 5, sl[5])
        c.set(lx, 4, wh[6])

    # Main machine bank outer cabinet frame (x=3..44, y=10..45) — strict vertical sides!
    c.fill_rect(3, 10, 44, 45, kr[1])
    # Crisp white Gashapon housing dividers (x=4, 16..17, 30..31, 43)
    for vx in (4, 16, 17, 30, 31, 43):
        c.vline(vx, 10, 42, wh[5] if vx in (4, 16, 30) else cw[3])

    # Helper to draw one gachapon machine unit inside a 11px-wide bay (bx..bx+10)
    def draw_gacha_unit(
        bx: int,
        wy1: int,
        wy2: int,
        py1: int,
        py2: int,
        body_lt: RGBA,
        body_dk: RGBA,
        card_bg: RGBA,
        card_acc: RGBA,
        balls: list[RGBA],
        card_left: bool = True,
    ) -> None:
        # Clear acrylic capsule hopper window (bx..bx+10, wy1..wy2)
        c.fill_rect(bx, wy1, bx + 10, wy2, gl[1])
        c.hline(bx, bx + 10, wy1, gl[4])
        # Packed colorful round 2x2 gachapon balls inside hopper
        coords = [
            (bx + 1, wy2 - 1), (bx + 3, wy2 - 1), (bx + 5, wy2 - 1), (bx + 7, wy2 - 1), (bx + 9, wy2 - 1),
            (bx + 1, wy2 - 3), (bx + 4, wy2 - 3), (bx + 6, wy2 - 3), (bx + 8, wy2 - 3),
            (bx + 2, wy2 - 5), (bx + 5, wy2 - 5), (bx + 8, wy2 - 5),
        ]
        for idx_b, (qx, qy) in enumerate(coords):
            bcol = balls[idx_b % len(balls)]
            if qx + 1 <= bx + 10 and qy >= wy1 + 1:
                _draw_mini_capsule_2x2(c, qx, qy, bcol)

        # Mini illustrated Gacha Series Display Card inside top of window (5x4 px)
        cx1 = bx + 1 if card_left else bx + 5
        c.fill_rect(cx1, wy1 + 1, cx1 + 4, wy1 + 4, card_bg)
        c.hline(cx1, cx1 + 4, wy1 + 1, wh[6])
        c.fill_rect(cx1 + 1, wy1 + 2, cx1 + 2, wy1 + 3, card_acc)
        c.set(cx1 + 3, wy1 + 3, rd[3])  # tiny ¥300 price dot

        # Diagonal clear acrylic glare highlight
        c.line(bx + 7, wy1 + 3, bx + 9, wy1 + 1, gl[6])

        # Lower Dispenser Faceplate (bx..bx+10, py1..py2)
        c.fill_rect(bx, py1, bx + 10, py2, body_lt)
        c.hline(bx, bx + 10, py1, wh[6])
        c.hline(bx, bx + 10, py2, body_dk)
        # Left: Recessed dark capsule exit chute flap (bx+1..bx+4, py1+1..py2-1)
        c.fill_rect(bx + 1, py1 + 1, bx + 4, py2 - 1, kr[0])
        c.hline(bx + 1, bx + 4, py1 + 1, sl[4])  # silver chute flap hinge
        c.set(bx + 2, py2 - 1, balls[0])  # colorful capsule peeking in chute!
        # Right: Round Chrome Coin Dial & Rotary Crank (bx+6..bx+9, py1+1..py1+4)
        _draw_chrome_dial(c, bx + 6, py1 + 1)

    # --- 2. Upper Tier of 3 Gachapon Machines (y=10..24) ---
    # Unit U1 (Left, x=5..15): Classic Crimson-Red faceplate, packed with Red/Yellow/Blue/Pink balls
    draw_gacha_unit(
        5, 10, 17, 18, 24,
        rd[3], rd[2], yl[4], bl[3],
        [rd[4], yl[4], bl[4], pk[4], gn[4]],
        card_left=True,
    )
    # Unit U2 (Center, x=18..29 -> 18..28 + 1px white margin at 29): Sunny-Yellow faceplate
    c.vline(29, 10, 42, wh[5])
    draw_gacha_unit(
        18, 10, 17, 18, 24,
        yl[4], or_[3], wh[6], pk[3],
        [pk[4], tl[4], yl[4], rd[4], bl[4]],
        card_left=False,
    )
    # Unit U3 (Right, x=32..42): Electric Sky-Blue faceplate
    draw_gacha_unit(
        32, 10, 17, 18, 24,
        bl[3], bl[2], tl[4], yl[5],
        [bl[4], yl[5], rd[4], gn[4], pk[3]],
        card_left=True,
    )

    # Mid-tier coupling shelf bevel & shadow separating Tier 1 and Tier 2 (y=25..26)
    c.hline(4, 43, 25, wh[6])
    c.hline(4, 43, 26, sl[2])

    # --- 3. Lower Tier of 3 Gachapon Machines (y=27..41) ---
    # Unit L1 (Bottom-Left, x=5..15): Pastel-Pink / Magenta Anime Gacha unit
    draw_gacha_unit(
        5, 27, 34, 35, 41,
        pk[3], pk[2], wh[6], pk[4],
        [pk[4], yl[5], tl[4], bl[4], rd[3]],
        card_left=False,
    )
    # Unit L2 (Bottom-Center, x=18..28): Crisp White-and-Teal Gashapon unit
    draw_gacha_unit(
        18, 27, 34, 35, 41,
        tl[3], tl[2], yl[5], rd[3],
        [rd[4], bl[4], yl[4], pk[4], or_[4]],
        card_left=True,
    )
    # Unit L3 (Bottom-Right, x=32..42): Vibrant Orange-Red Mecha Gacha unit
    draw_gacha_unit(
        32, 27, 34, 35, 41,
        or_[3], rd[2], nv[2], yl[4],
        [yl[4], bl[4], rd[4], pk[4], tl[5]],
        card_left=False,
    )

    # --- 4. Heavy Steel Stabilizer Base & Locking Caster Feet (y=42..45) ---
    c.fill_rect(4, 42, 43, 44, sl[2])
    c.hline(4, 43, 42, sl[5])
    c.hline(3, 44, 45, kr[1])
    for fx in (5, 16, 29, 40):
        c.fill_rect(fx, 44, fx + 2, 45, kr[0])
        c.set(fx + 1, 44, sl[4])

    c.save("jp-j10-gacha-bank-3col")


# ==============================================================================
# 2. jp-j10-gacha-single-twr (32x48, 2x3, Class A) — 매장 앞 가챠폰 2단 스탠드
# ==============================================================================
def gen_gacha_single_twr() -> None:
    """
    Narrow two-high white-and-red gachapon capsule dispenser tower with
    chrome coin crank and colorful display cards.
    """
    c = Canvas(32, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    sl = P["steel"]
    gl = P["glass"]
    kr = P["kuro"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    bl = P["blue"]
    tl = P["teal"]
    pk = P["pink"]
    gn = P["green"]
    nv = P["navy"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(5, 43, 27, 46, pv[0], pv[1])

    # --- 1. Class A Orthographic 3/4 Top Lid Cap (x=6..25, y=2..8, 7px total) ---
    _draw_top_plane(c, 6, 2, 25, 8, rd[0], rd[2], rd[3], rd[4], rd[5], rd[1])
    # Recessed silver maintenance key-lock cylinder on top center (x=14..17, y=4..5)
    c.fill_rect(14, 4, 17, 5, sl[4])
    c.hline(14, 16, 4, wh[6])
    c.set(15, 5, kr[1])

    # Main narrow two-high tower chassis (x=6..25, y=9..42) — strict vertical sides!
    c.fill_rect(6, 9, 25, 42, kr[1])
    # Crisp white outer side pillars (x=7..8 and x=23..24)
    c.fill_rect(7, 9, 8, 41, wh[5])
    c.vline(7, 9, 41, wh[6])
    c.fill_rect(23, 9, 24, 41, cw[4])

    # --- 2. Upper Gachapon Unit (y=9..24) ---
    # Clear capsule hopper window (x=9..22, y=9..17)
    c.fill_rect(9, 9, 22, 17, gl[1])
    c.hline(9, 22, 9, gl[4])

    # Colorful Gacha Capsules Piled Inside Upper Hopper (y=13..17)
    upper_balls = [
        (9, 15, rd[4]), (12, 15, yl[4]), (15, 15, bl[4]), (18, 15, pk[4]), (20, 15, gn[4]),
        (10, 13, tl[4]), (13, 13, rd[3]), (17, 13, yl[5]), (20, 13, bl[3]),
        (18, 11, or_[4]), (20, 11, pk[3]),
    ]
    for bx, by, bcol in upper_balls:
        _draw_mini_capsule_2x2(c, bx, by, bcol)

    # Illustrated Series Display Card inside left-center of upper window (x=10..16, y=10..14)
    c.fill_rect(10, 10, 16, 14, wh[6])
    c.hline(10, 16, 10, bl[3])  # series title banner
    c.fill_rect(11, 11, 13, 13, tl[4])  # cute mascot/mecha art
    c.set(12, 11, yl[5])
    c.fill_rect(14, 12, 15, 13, rd[3])  # red "¥300" price circle!

    # Diagonal clear acrylic specular glare
    c.line(18, 13, 21, 10, gl[6])
    c.set(20, 10, wh[6])

    # Upper Crimson-Red & White Dispenser Control Panel (x=8..23, y=18..24)
    c.fill_rect(8, 18, 23, 24, rd[3])
    c.hline(8, 23, 18, wh[6])
    c.hline(8, 23, 24, rd[1])
    # Left capsule retrieval chute door (x=9..13, y=20..23)
    c.fill_rect(9, 20, 13, 23, kr[0])
    c.hline(9, 13, 20, sl[5])
    c.set(11, 22, yl[4])  # capsule inside chute
    # Right prominent Chrome Coin Mechanism & Rotary Crank (x=16..21, y=19..23)
    c.fill_rect(16, 19, 21, 23, sl[3])
    c.fill_rect(17, 19, 20, 22, sl[5])
    c.hline(16, 21, 21, wh[6])  # chrome turn-knob bar!
    c.hline(16, 21, 22, sl[2])
    c.vline(19, 19, 20, kr[1])  # 100-yen coin slot
    c.set(15, 19, yl[4])  # tiny coin-insert arrow sticker

    # --- 3. Mid-Tower Coupling Collar (y=25..26) ---
    c.hline(7, 24, 25, wh[6])
    c.hline(7, 24, 26, cw[2])

    # --- 4. Lower Gachapon Unit (y=27..41) ---
    # Clear capsule hopper window (x=9..22, y=27..34)
    c.fill_rect(9, 27, 22, 34, gl[1])
    c.hline(9, 22, 27, gl[4])

    # Colorful Capsules Piled Inside Lower Hopper
    lower_balls = [
        (9, 32, bl[4]), (12, 32, pk[4]), (15, 32, yl[4]), (18, 32, rd[4]), (20, 32, tl[4]),
        (10, 30, yl[5]), (13, 30, gn[4]), (16, 30, or_[4]),
        (10, 28, pk[3]), (12, 28, bl[3]),
    ]
    for bx, by, bcol in lower_balls:
        _draw_mini_capsule_2x2(c, bx, by, bcol)

    # Illustrated Series Display Card inside right of lower window (x=15..21, y=28..32)
    c.fill_rect(15, 28, 21, 32, yl[4])
    c.hline(15, 21, 28, rd[3])
    c.fill_rect(16, 29, 18, 31, pk[3])
    c.set(17, 29, wh[6])
    c.fill_rect(19, 30, 20, 31, nv[2])  # ¥400 badge

    c.line(10, 31, 13, 28, gl[6])

    # Lower White-and-Red Dispenser Control Panel (x=8..23, y=35..41)
    c.fill_rect(8, 35, 23, 41, wh[5])
    c.hline(8, 23, 35, rd[3])
    c.hline(8, 23, 41, cw[2])
    # Left capsule chute (x=9..13, y=37..40)
    c.fill_rect(9, 37, 13, 40, kr[0])
    c.hline(9, 13, 37, rd[4])
    c.set(10, 39, pk[4])
    # Right Chrome Coin Crank (x=16..21, y=36..40)
    c.fill_rect(16, 36, 21, 40, sl[3])
    c.fill_rect(17, 36, 20, 39, sl[5])
    c.hline(16, 21, 38, wh[6])
    c.hline(16, 21, 39, sl[2])
    c.vline(19, 36, 37, kr[1])

    # --- 5. Sturdy Wheeled Sidewalk Stabilizer Baseplate (x=5..26, y=42..45) ---
    c.fill_rect(5, 42, 26, 44, sl[2])
    c.hline(6, 25, 42, sl[5])
    c.hline(6, 25, 43, rd[3])  # red bumper stripe
    # Front locking caster wheels (x=7..9 and x=22..24, y=44..45)
    for wx in (7, 22):
        c.fill_rect(wx, 44, wx + 2, 45, kr[0])
        c.set(wx + 1, 44, sl[4])

    c.save("jp-j10-gacha-single-twr")


# ==============================================================================
# 3. jp-j10-capsule-recycle-bn (32x32, 2x2, Class B) — 빈 캡슐 수거함
# ==============================================================================
def gen_capsule_recycle_bn() -> None:
    """
    Bright yellow Akiba gacha-hall empty plastic capsule recycling bin
    overflowing with colorful half-shells.
    """
    c = Canvas(32, 32)
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    bl = P["blue"]
    tl = P["teal"]
    pk = P["pink"]
    gn = P["green"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    sl = P["steel"]
    kr = P["kuro"]
    nv = P["navy"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(5, 27, 27, 30, pv[0], pv[1])

    # --- 1. Upright Back POP Header Board ("空カプセル回収 / RECYCLE", x=7..24, y=2..9) ---
    # Class B thin backboard sign mounted on rear rim of bin
    c.fill_rect(7, 2, 24, 9, or_[1])
    c.fill_rect(8, 3, 23, 8, yl[5])
    c.hline(8, 23, 3, wh[6])
    # Green pixel recycle symbol on left (x=9..11, y=4..6)
    c.stroke_rect(9, 4, 11, 6, gn[3])
    c.set(10, 4, gn[4])
    c.set(9, 6, yl[5])
    # Crisp crimson & navy pixel text ("空カプセル") on right (x=13..22, y=4..7)
    c.hline(13, 21, 4, rd[3])
    for tx in (13, 16, 19, 21):
        c.vline(tx, 6, 7, nv[1])
    c.set(14, 6, nv[1])

    # --- 2. Deep 3/4 Open Bin Mouth Overflowing with Empty Capsule Half-Shells (x=6..25, y=9..16) ---
    c.fill_rect(6, 9, 25, 16, or_[1])
    c.hline(7, 24, 9, yl[5])   # rear bin rim highlight
    c.vline(7, 9, 15, yl[5])   # left inner rim
    c.vline(24, 9, 15, yl[3])  # right inner rim
    c.fill_rect(8, 10, 23, 14, kr[1])  # dark open bin interior cavity

    # Overflowing jumble of popped-open hollow plastic half-shells!
    # Each half-shell is a 3x2 dome or crescent with hollow/clear rim glint
    half_shells = [
        (8, 11, pk[4], wh[6]),     # pastel pink half-dome
        (11, 9, gl[5], wh[6]),     # clear plastic top dome poking above rim!
        (14, 11, rd[4], yl[5]),    # red capsule half
        (17, 9, tl[4], wh[6]),     # cyan dome poking up!
        (20, 11, bl[4], cw[5]),    # blue capsule half
        (9, 13, yl[5], wh[6]),     # yellow shell
        (12, 12, gn[4], wh[6]),    # green shell
        (16, 13, gl[6], gl[4]),    # clear hollow shell
        (19, 12, pk[3], pk[5]),    # magenta shell
        (21, 13, or_[4], wh[6]),   # orange shell
    ]
    for sx, sy, c_main, c_rim in half_shells:
        c.fill_rect(sx, sy, sx + 2, sy + 1, c_main)
        c.set(sx + 1, sy, c_rim)
        c.set(sx + 2, sy + 1, kr[1])  # hollow concave opening shadow!

    # Crisp 3/4 front lip highlight of bin collar (y=15) + 1px overhang shadow (y=16)
    c.hline(6, 25, 15, yl[5])
    c.set(6, 15, or_[1])
    c.set(25, 15, or_[1])
    c.hline(6, 25, 16, or_[2])

    # --- 3. Bright Yellow Front Bin Body with Clear Inspection Window (x=6..25, y=17..28) ---
    c.fill_rect(6, 17, 25, 28, or_[1])
    c.fill_rect(7, 17, 24, 26, yl[4])
    c.vline(7, 17, 26, yl[5])
    c.vline(24, 17, 26, or_[3])

    # Red/White label band just above window ("カプセル専用", x=9..22, y=17..18)
    c.fill_rect(9, 17, 22, 18, rd[3])
    for lx in (11, 14, 17, 20):
        c.set(lx, 17, wh[6])

    # Clear Acrylic Front Inspection Window Showing Stacked Discarded Shells Inside! (x=9..22, y=19..25)
    c.fill_rect(9, 19, 22, 25, gl[1])
    c.stroke_rect(9, 19, 22, 25, sl[4])
    # Visible colorful discarded half-capsules piled behind the clear window (y=21..24)
    window_shells = [
        (10, 23, rd[4]), (12, 23, gl[5]), (14, 23, yl[4]), (16, 23, bl[4]), (18, 23, pk[4]), (20, 23, gn[4]),
        (10, 21, tl[4]), (13, 21, pk[3]), (15, 21, gl[6]), (18, 21, or_[4]), (20, 22, yl[5]),
        (14, 20, rd[3]), (17, 20, bl[3]),
    ]
    for wx, wy, wcol in window_shells:
        c.fill_rect(wx, wy, wx + 1, wy + 1, wcol)
        c.set(wx, wy, wh[6])
    # Diagonal clear acrylic glare across front window
    c.line(11, 23, 14, 20, gl[6])

    # Dark rubber base bumper skirt (x=6..25, y=27..28)
    c.fill_rect(6, 27, 25, 28, kr[1])
    c.hline(7, 24, 27, kr[2])

    c.save("jp-j10-capsule-recycle-bn")


# ==============================================================================
# 4. jp-j10-figure-acrylic-twr (48x48, 3x3, Class A) — LED 피규어 유리 쇼케이스
# ==============================================================================
def gen_figure_acrylic_twr() -> None:
    """
    Tall illuminated glass collector display tower showcasing colorful scale
    anime/mecha statuettes on tiered acrylic risers.
    """
    c = Canvas(48, 48)
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    gl = P["glass"]
    sl = P["steel"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    pk = P["pink"]
    gn = P["green"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(5, 43, 43, 46, pv[0], pv[1])

    # --- 1. Class A Orthographic 3/4 Illuminated Tower Canopy Top (x=6..41, y=2..8, 7px total) ---
    _draw_top_plane(c, 6, 2, 41, 8, kr[0], nv[1], nv[2], sl[3], sl[5], nv[0])
    # Recessed glowing LED ceiling diffuser panel inside top slab (x=10..37, y=4..5)
    c.fill_rect(10, 4, 37, 5, gl[5])
    c.hline(12, 35, 4, wh[6])

    # --- 2. Tall Illuminated Glass Collector Showcase Body (x=6..41, y=9..39) ---
    # Strict vertical left & right aluminum mullions!
    c.fill_rect(6, 9, 41, 39, kr[0])
    c.vline(7, 9, 39, sl[5])
    c.vline(40, 9, 39, sl[4])
    # Cool backlit collector glass interior (x=8..39, y=9..39)
    c.fill_rect(8, 9, 39, 39, gl[2])
    # Vertical side LED light rails glowing down inner pillars (x=8, x=39)
    c.vline(8, 9, 39, gl[5])
    c.vline(39, 9, 39, gl[5])
    c.hline(8, 39, 9, wh[6])  # top ceiling LED strip!

    # Two horizontal tempered-glass shelves dividing 3 display tiers (y=19, y=29)
    for sy in (19, 29):
        c.hline(8, 39, sy, gl[6])
        c.hline(8, 39, sy + 1, gl[3])

    # --- Tier 1 (Top, y=10..18): Heroic Winged Mecha Statue & Crimson Flame Knight Figure ---
    # (A) Left: 1/8 Winged White-Blue-Gold Mecha Statuette on Clear Acrylic Riser (x=10..21, y=11..18)
    c.fill_rect(12, 17, 19, 18, gl[5])  # clear acrylic riser block
    c.hline(12, 19, 17, wh[6])
    # Spread blue/teal mecha wings (x=10..13 and x=18..21, y=12..15)
    c.line(10, 12, 13, 14, bl[4])
    c.line(21, 12, 18, 14, bl[4])
    c.set(11, 13, tl[5])
    c.set(20, 13, tl[5])
    # Mecha torso, legs & gold V-fin crest (x=14..17, y=11..16)
    c.fill_rect(14, 13, 17, 15, wh[6])
    c.hline(14, 17, 14, bl[3])
    c.set(15, 13, rd[4])  # red chest core
    c.set(14, 16, wh[5])  # left leg
    c.set(17, 16, wh[5])  # right leg
    c.hline(14, 17, 11, yl[5])  # golden V-fin antenna!
    c.fill_rect(15, 11, 16, 12, wh[6])
    # Glowing green beam saber held diagonally!
    c.line(11, 16, 13, 14, gn[5])
    # Mini white/yellow spec plaque
    c.fill_rect(20, 17, 22, 18, yl[4])

    # (B) Right: Crimson & Gold Flame-Effect Statuette on Black Pedestal (x=26..37, y=11..18)
    c.hline(28, 35, 18, kr[1])  # round black collector pedestal
    # Swirling translucent flame effect parts around base (x=27..36, y=14..17)
    c.line(27, 17, 28, 14, or_[4])
    c.set(27, 15, yl[5])
    c.line(36, 17, 35, 14, or_[4])
    c.set(36, 15, rd[4])
    # Crimson-armored statuette with gold crown & silver spear (x=30..33, y=12..17)
    c.fill_rect(30, 14, 33, 16, rd[3])
    c.hline(30, 33, 15, yl[4])
    c.fill_rect(31, 12, 32, 13, yl[5])
    c.set(30, 17, rd[2])
    c.set(33, 17, rd[2])
    c.vline(34, 11, 17, wh[6])  # gleaming silver lance

    # --- Tier 2 (Middle, y=21..28): 3-Step Tiered Acrylic Risers with Colorful Scale Figures ---
    # Left Low Riser + Emerald Mecha/Monster Figurine (x=10..16, y=23..28)
    c.hline(10, 16, 28, gl[5])
    c.fill_rect(11, 24, 15, 27, gn[3])
    c.hline(12, 14, 23, gn[4])
    c.set(12, 25, yl[5])
    c.set(14, 25, yl[5])
    c.set(13, 26, rd[4])

    # Center Elevated Tall Acrylic Riser + Pastel-Pink & Gold Star Figure (x=19..28, y=21..28)
    c.stroke_rect(20, 26, 27, 28, gl[6])  # 3px tall hollow clear acrylic riser!
    c.fill_rect(22, 22, 25, 25, pk[4])
    c.hline(21, 26, 24, wh[6])  # frilly skirt/cape silhouette of mini resin statue
    c.hline(22, 25, 21, yl[5])  # golden star halo/crest
    c.set(20, 22, yl[5])        # floating star wand tip!
    c.vline(20, 23, 25, wh[6])

    # Right Mid Riser + Deep-Blue & Cyan Heavy Cannon Mecha Figure (x=30..37, y=22..28)
    c.fill_rect(30, 27, 37, 28, gl[5])
    c.fill_rect(31, 23, 36, 26, bl[3])
    c.vline(31, 22, 24, sl[6])  # twin shoulder railguns!
    c.vline(36, 22, 24, sl[6])
    c.hline(32, 35, 24, tl[5])  # glowing cyan visor
    c.fill_rect(36, 27, 38, 28, yl[4])  # tiny price tag

    # --- Tier 3 (Bottom, y=31..39): Giant Boss Mecha Diorama Statue & Collector Window Box ---
    c.fill_rect(8, 38, 39, 39, nv[1])  # dark velvet bottom display floor
    # (A) Left: Deluxe Black-Crimson-Cyan Quad-Wing Boss Statue (x=10..23, y=31..38)
    c.fill_rect(12, 37, 21, 38, kr[1])  # heavy diorama rock pedestal
    c.hline(13, 20, 37, sl[4])
    # Sweeping crimson wings
    c.fill_rect(10, 32, 13, 35, rd[3])
    c.vline(10, 32, 34, rd[4])
    c.fill_rect(20, 32, 23, 35, rd[3])
    c.vline(23, 32, 34, rd[4])
    # Dark armor body + glowing cyan core
    c.fill_rect(14, 32, 19, 36, kr[2])
    c.hline(15, 18, 31, yl[4])  # horned crest
    c.fill_rect(16, 34, 17, 35, tl[5])
    c.set(16, 33, wh[6])

    # (B) Right: Collector Black & Gold Window Box ("1/7 SCALE") + Mini Mascot Figurine (x=26..37, y=32..38)
    c.fill_rect(29, 32, 37, 38, kr[1])
    c.stroke_rect(29, 32, 37, 38, yl[4])
    c.fill_rect(31, 33, 35, 36, gl[4])  # box blister window
    c.fill_rect(32, 34, 34, 36, pk[4])  # figure visible inside box
    c.set(33, 34, wh[6])
    # Tiny companion chibi slime/mascot figure displayed in front-left of box (x=25..28, y=35..38)
    c.fill_rect(25, 36, 27, 37, tl[4])
    c.set(26, 35, wh[6])
    c.hline(25, 27, 38, yl[5])  # yellow POP price sticker

    # Subtle front glass door seam (x=24), chrome lock (y=24..25) & diagonal glass specular streaks
    c.vline(24, 9, 39, gl[4])
    c.fill_rect(23, 24, 24, 25, sl[6])
    c.line(10, 17, 14, 13, gl[6])
    c.line(31, 27, 35, 23, gl[6])
    c.line(11, 37, 14, 34, gl[6])

    # --- 3. Lower Dark-Navy & Brushed-Steel Base Cabinet Plinth (x=6..41, y=40..45) ---
    c.fill_rect(6, 40, 41, 45, kr[0])
    c.fill_rect(7, 40, 40, 44, nv[1])
    c.hline(7, 40, 40, sl[5])
    c.hline(9, 38, 42, tl[4])  # glowing cyan LED accent strip on plinth!
    c.fill_rect(7, 44, 11, 45, kr[0])
    c.fill_rect(36, 44, 40, 45, kr[0])

    c.save("jp-j10-figure-acrylic-twr")


# ==============================================================================
# 5. jp-j10-gunpla-box-wall (64x48, 4x3, Class A) — 프라모델·메카 박스 진열 벽
# ==============================================================================
def gen_gunpla_box_wall() -> None:
    """
    Tall Akiba hobby shop wall stacked high with vivid mecha plastic-model boxes
    in blue, red, white and gold box art.
    """
    c = Canvas(64, 48)
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    gn = P["green"]
    wh = P["white"]
    cw = P["coolwhite"]
    sl = P["steel"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(3, 43, 61, 46, pv[0], pv[1])

    # --- 1. Class A Orthographic 3/4 Hobby Rack Top Plane (x=2..61, y=2..9, 8px total) ---
    _draw_top_plane(c, 2, 2, 61, 9, kr[0], nv[1], nv[2], nv[3], sl[5], kr[1])
    # Subtle structural steel bay seams across top plane (x=21, x=42)
    c.vline(21, 3, 7, nv[1])
    c.vline(42, 3, 7, nv[1])

    # Main 4-tile hobby wall outer frame (x=2..61, y=10..45) — strict vertical sides!
    c.fill_rect(2, 10, 61, 45, kr[0])
    c.fill_rect(3, 10, 4, 44, sl[4])
    c.vline(3, 10, 44, sl[5])
    c.fill_rect(59, 10, 60, 44, sl[3])

    # --- 2. Akiba Plastic-Model Header Sign ("PLASTIC MODEL / ガンプラ・メカ", x=5..58, y=10..13) ---
    c.fill_rect(5, 10, 58, 13, bl[2])
    c.hline(5, 58, 10, bl[4])
    # Iconic Red-White-Gold Mecha V-Fin Crest Emblem on Left (x=7..14, y=11..12)
    c.fill_rect(7, 11, 14, 12, rd[3])
    c.line(8, 12, 10, 11, yl[5])
    c.line(13, 12, 11, 11, yl[5])
    c.set(10, 12, wh[6])
    c.set(11, 12, wh[6])
    # Crisp white & yellow pixel lettering across center (x=17..42)
    for tx in range(17, 42, 3):
        c.fill_rect(tx, 11, tx + 1, 12, wh[6] if tx < 30 else yl[4])
    # Grade category badges on right: "HG" (blue), "RG" (silver), "MG" (gold/red) (x=45..56)
    c.fill_rect(45, 11, 47, 12, tl[4])
    c.fill_rect(49, 11, 51, 12, wh[6])
    c.fill_rect(53, 11, 56, 12, yl[4])
    c.set(54, 11, rd[3])

    # Three deep recessed hobby shelf bays (y=14..22, y=24..32, y=34..42)
    for sy1, sy2 in ((14, 22), (24, 32), (34, 42)):
        c.fill_rect(5, sy1, 58, sy2, kr[1])
        c.hline(4, 59, sy2 + 1, sl[4])

    # Helper to draw a stacked pile of horizontal Gunpla kit boxes (showing colorful box-side strips!)
    def draw_box_stack(x1: int, x2: int, y_bot: int, specs: list[tuple[RGBA, RGBA, RGBA]]) -> None:
        cy = y_bot
        for main_c, acc_c, tag_c in specs:
            c.fill_rect(x1, cy - 1, x2, cy, main_c)
            c.hline(x1, x2, cy - 1, wh[6] if main_c == wh[5] else main_c)
            c.fill_rect(x1 + 1, cy - 1, x1 + 3, cy, acc_c)  # box side art thumbnail
            c.set(x2 - 1, cy - 1, tag_c)                    # grade logo badge on right end
            c.vline(x2, cy - 1, cy, kr[2])
            cy -= 2

    # --- 3. Shelf 1 (y=14..22): Face-Out Hero Mecha Boxes & Stacked HG Kits ---
    # (A) Face-Out RX-Style White/Blue/Red Hero Mecha Box (x=6..17, y=15..22)
    c.fill_rect(6, 15, 17, 22, nv[1])
    c.stroke_rect(6, 15, 17, 22, wh[6])
    c.fill_rect(7, 15, 9, 22, bl[3])   # blue left brand band!
    c.set(8, 16, rd[3])
    # Hero mecha head/torso art inside box (x=11..15, y=16..20)
    c.fill_rect(11, 17, 15, 20, wh[6])
    c.fill_rect(12, 18, 14, 20, bl[3])
    c.set(13, 19, rd[4])
    c.hline(11, 15, 16, yl[5])         # iconic golden V-fin!
    c.hline(10, 16, 21, rd[3])         # lower red box banner

    # (B) Stack of 4 Horizontal 1/144 HG Model Boxes (x=19..30, y=15..22)
    draw_box_stack(19, 30, 22, [
        (wh[5], bl[3], rd[3]),
        (rd[3], yl[4], wh[6]),
        (tl[3], wh[6], yl[4]),
        (nv[2], or_[4], yl[5]),
    ])

    # (C) Face-Out Crimson Commander Mono-Eye Mecha Box (x=32..43, y=15..22)
    c.fill_rect(32, 15, 43, 22, rd[1])
    c.stroke_rect(32, 15, 43, 22, rd[4])
    c.fill_rect(34, 16, 41, 20, rd[3])
    c.hline(35, 40, 18, kr[0])         # dark mono-eye visor track
    c.set(38, 18, tl[5])               # glowing cyan/pink mono-eye glint!
    c.vline(37, 15, 17, rd[5])         # commander horn antenna!
    c.hline(33, 42, 21, yl[4])

    # (D) Deluxe White & Gold "Ver.Ka" Clean Designer Mecha Box (x=45..57, y=15..22)
    c.fill_rect(45, 15, 57, 22, wh[6])
    c.stroke_rect(45, 15, 57, 22, yl[4])
    c.fill_rect(48, 16, 54, 20, cw[4])
    c.line(48, 20, 53, 16, nv[2])      # sleek technical mecha silhouette
    c.set(51, 17, rd[3])               # red Ver.Ka decal stamp
    c.hline(46, 50, 21, yl[4])

    # --- 4. Shelf 2 (y=24..32): Landscape Battle Box Art & Dense Kit Stacks ---
    # (A) Horizontal stack of 4 medium mecha kits (x=6..17, y=25..32)
    draw_box_stack(6, 17, 32, [
        (bl[3], yl[4], wh[6]),
        (wh[6], rd[3], bl[3]),
        (gn[3], or_[4], yl[5]),
        (cw[4], nv[2], rd[3]),
    ])

    # (B) Wide Landscape Space-Battle Mecha Box (x=19..34, y=25..32)
    c.fill_rect(19, 25, 34, 32, nv[0])
    c.stroke_rect(19, 25, 34, 32, bl[4])
    # Dynamic space laser clash & explosion burst on cover!
    c.line(21, 30, 27, 26, tl[5])      # cyan beam rifle shot
    c.line(32, 30, 26, 27, or_[4])     # orange beam clash
    c.fill_rect(22, 27, 24, 30, wh[6]) # white hero mecha silhouette
    c.set(23, 27, yl[5])
    c.fill_rect(29, 27, 31, 30, rd[3]) # red rival mecha silhouette
    c.hline(20, 33, 31, yl[4])         # golden series logo strip

    # (C) Horizontal stack of 4 RG Real-Grade glossy black/silver boxes (x=36..45, y=25..32)
    draw_box_stack(36, 45, 32, [
        (kr[2], yl[4], wh[6]),
        (sl[4], rd[3], yl[5]),
        (kr[2], tl[4], wh[6]),
        (wh[5], bl[4], rd[3]),
    ])

    # (D) Face-Out Emerald Heavy-Armor Sniper Mecha Box (x=47..57, y=25..32)
    c.fill_rect(47, 25, 57, 32, gn[1])
    c.stroke_rect(47, 25, 57, 32, gn[4])
    c.fill_rect(49, 26, 55, 30, gn[3])
    c.hline(50, 54, 27, or_[4])        # orange sniper visor!
    c.line(48, 30, 56, 26, sl[6])      # long sniper rifle barrel
    c.hline(48, 56, 31, wh[6])

    # --- 5. Shelf 3 (y=34..42): Oversized Perfect-Grade (PG) Flagship Boxes at Bottom! ---
    # (A) Oversized Black & Gold Foil Perfect-Grade Mecha Box (x=6..20, y=35..42)
    c.fill_rect(6, 35, 20, 42, kr[1])
    c.stroke_rect(6, 35, 20, 42, yl[4])
    # Gleaming gold & cyan psycho-frame mecha bust emblem!
    c.fill_rect(10, 36, 16, 40, yl[4])
    c.fill_rect(11, 37, 15, 40, kr[2])
    c.line(9, 36, 12, 38, yl[5])       # golden V-crest left
    c.line(17, 36, 14, 38, yl[5])      # golden V-crest right
    c.set(12, 38, tl[5])               # glowing teal eyes
    c.set(14, 38, tl[5])
    c.fill_rect(7, 36, 8, 41, rd[3])   # red PG vertical crest strip

    # (B) Oversized Royal-Blue, White & Red Ultimate Winged Mecha Box (x=22..36, y=35..42)
    c.fill_rect(22, 35, 36, 42, bl[2])
    c.stroke_rect(22, 35, 36, 42, wh[6])
    # Spread white-and-cyan angel/booster wings across cover
    c.line(23, 36, 27, 39, wh[6])
    c.line(24, 38, 27, 40, tl[5])
    c.line(35, 36, 31, 39, wh[6])
    c.line(34, 38, 31, 40, tl[5])
    c.fill_rect(28, 37, 30, 40, wh[6])
    c.set(29, 36, yl[5])
    c.set(29, 38, rd[4])
    c.hline(24, 34, 41, yl[4])

    # (C) Two Thick Stacked Master-Grade Box Piles on Bottom Right (x=38..47 and x=49..57, y=35..42)
    draw_box_stack(38, 47, 42, [
        (wh[6], rd[3], yl[4]),
        (bl[3], wh[6], yl[5]),
        (rd[3], yl[5], wh[6]),
        (yl[4], nv[2], rd[3]),
    ])
    draw_box_stack(49, 57, 42, [
        (nv[2], tl[4], yl[4]),
        (wh[5], bl[3], rd[3]),
        (or_[3], wh[6], yl[5]),
        (tl[3], yl[4], wh[6]),
    ])

    # Hanging Akihabara Yellow/Red "20% OFF / 新製品" POP Tags on Shelf Rails!
    _draw_pop_tag(c, 13, 23, 6)
    _draw_pop_tag(c, 45, 23, 6)
    _draw_pop_tag(c, 28, 33, 6)

    # Steel kickplate base (y=43..45)
    c.fill_rect(3, 43, 60, 44, sl[2])
    c.hline(4, 59, 43, sl[4])
    c.hline(2, 61, 45, kr[0])

    c.save("jp-j10-gunpla-box-wall")


# ==============================================================================
# 6. jp-j10-model-paint-rack (48x48, 3x3, Class A) — 모형 도료·공구 진열대
# ==============================================================================
def gen_model_paint_rack() -> None:
    """
    Hobby shop stepped paint rack stocked with tiny color-coded lacquer paint jars,
    nippers, glue bottles and brushes.
    """
    c = Canvas(48, 48)
    sl = P["steel"]
    kr = P["kuro"]
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    gn = P["green"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    pk = P["pink"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    wd = P["wood"]
    cd = P["cedar"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(3, 43, 45, 46, pv[0], pv[1])

    # --- 1. Class A Orthographic 3/4 Metal Fixture Top Plane (x=4..43, y=2..8, 7px total) ---
    _draw_top_plane(c, 4, 2, 43, 8, kr[0], sl[2], sl[3], sl[4], sl[5], kr[1])

    # Main hobby paint & tool rack cabinet body (x=4..43, y=9..45) — strict vertical sides!
    c.fill_rect(4, 9, 43, 45, kr[0])
    c.fill_rect(5, 9, 5, 44, sl[4])
    c.fill_rect(42, 9, 42, 44, sl[3])

    # --- 2. Hobby Color Brand Header ("HOBBY COLOR & TOOL", x=6..41, y=9..12) ---
    c.fill_rect(6, 9, 41, 12, wh[6])
    c.hline(6, 41, 12, sl[3])
    # 7-color rainbow paint-swatch bar on left (x=7..13, y=10..11)
    rainbow = [rd[3], or_[4], yl[4], gn[3], tl[4], bl[3], pk[3]]
    for idx_r, rcol in enumerate(rainbow):
        c.vline(7 + idx_r, 10, 11, rcol)
    # Crisp navy brand lettering blocks on right (x=16..39, y=10..11)
    for tx in (16, 19, 22, 25, 29, 32, 35, 38):
        c.fill_rect(tx, 10, tx + 1, 11, nv[2] if tx < 27 else bl[3])

    # --- 3. Upper Stepped Lacquer Paint Jar Grid (4 Rows x 12 Spectrum Columns, y=13..28) ---
    c.fill_rect(6, 13, 41, 28, kr[1])
    # 12 color-coded spectrum columns across x=6..41 (each 2px jar + 1px dark wire slot)
    jar_spectrum = [
        (rd[3], rd[4]),      # 1. Crimson Red
        (or_[3], or_[4]),    # 2. Mecha Orange
        (yl[4], yl[5]),      # 3. Character Yellow
        (gn[3], gn[4]),      # 4. Zaku Olive/Emerald Green
        (tl[3], tl[4]),      # 5. Cyan / Ver.Ka Teal
        (bl[3], bl[4]),      # 6. Cobalt Hero Blue
        (nv[2], nv[4]),      # 7. Midnight Titan Navy
        (pk[3], pk[4]),      # 8. Pastel / Magenta Pink
        (wh[5], wh[6]),      # 9. Base White / Primer
        (sl[4], sl[6]),      # 10. Gunmetal / Chrome Silver
        (yl[3], yl[5]),      # 11. Metallic Gold
        (wd[3], cd[4]),      # 12. Weathering Earth / Wood Brown
    ]
    paint_rows = [14, 18, 22, 26]
    for r_idx, ry in enumerate(paint_rows):
        for c_idx, (c_cap, c_body) in enumerate(jar_spectrum):
            jx = 6 + c_idx * 3
            # Tiny 2x3 glass lacquer paint jar: colored cap at ry, glass glint + pigment at ry+1
            cap_col = c_body if r_idx % 2 == 0 else c_cap
            c.hline(jx, jx + 1, ry, cap_col)
            c.set(jx, ry + 1, wh[6] if c_body != wh[6] else gl[5])  # glass jar shoulder glint!
            c.set(jx + 1, ry + 1, c_body)
        # Brushed steel stepped tray lip under each row of jars (ry+2)
        c.hline(6, 41, ry + 2, sl[4])

    # Divider rail with tiny Akiba yellow POP tag between Paint Grid & Tool Section (y=29)
    c.hline(5, 42, 29, bl[3])
    _draw_pop_tag(c, 21, 28, 5)

    # --- 4. Lower Pegboard Hobby Tools, Cement Bottles & Topcoat Spray Cans (y=30..42) ---
    # Left Bay (x=6..19, y=30..42): Bright Pegboard Hanging Blister-Packed Blue Hobby Nippers & Brushes!
    c.fill_rect(6, 30, 19, 42, cw[3])
    for px in range(7, 19, 3):
        c.set(px, 31, sl[3])  # pegboard hook dots
    # Blister Pack 1: Ultimate Blue-Handled Precision Nippers ("薄刃ニッパー", x=7..12, y=31..39)
    c.fill_rect(7, 31, 12, 39, wh[6])
    c.hline(7, 12, 31, bl[3])           # blue blister header card
    c.set(9, 33, sl[5])                 # nipper steel cutting jaws!
    c.set(10, 33, sl[4])
    c.vline(8, 35, 38, bl[4])           # left blue ergonomic grip handle!
    c.vline(11, 35, 38, bl[4])          # right blue ergonomic grip handle!
    # Blister Pack 2: Precision Hobby Knife & Fine Detail Brushes (x=14..18, y=31..39)
    c.fill_rect(14, 31, 18, 39, yl[5])
    c.hline(14, 18, 31, rd[3])          # red/yellow tool blister header
    c.vline(15, 33, 38, cd[4])          # wooden detail brush handle
    c.set(15, 33, kr[1])                # fine brush tip
    c.vline(17, 34, 38, yl[3])          # hobby knife handle
    c.set(17, 33, sl[6])                # steel blade tip
    # Bottom tray under pegboard: Sanding sponges (x=7..18, y=40..42)
    c.fill_rect(7, 40, 12, 42, tl[4])
    c.fill_rect(13, 40, 18, 42, pk[3])

    # Vertical steel bay mullion at x=20
    c.vline(20, 30, 42, sl[3])

    # Center-Right Bay (x=21..41, y=30..42): Square Hobby Cement Jars & Topcoat Spray Cans!
    c.fill_rect(21, 30, 41, 42, kr[1])
    # Sub-shelf 1 (y=31..35): Iconic Square Glass Hobby Cement / Glue Bottles!
    # Orange-cap plastic cement, Green-cap extra-thin cement, Blue-cap decal setter, Yellow-cap putty
    cements = [
        (22, or_[4], wh[6]),   # classic orange-cap Tamiya-style cement!
        (26, gn[4], gl[6]),    # iconic green-cap extra-thin cement!
        (30, bl[4], gl[5]),    # blue-cap mark-setter bottle
        (34, yl[4], wh[5]),    # yellow-cap liquid primer
        (38, rd[3], cw[5]),    # red-cap masking sol
    ]
    for cx, cap_c, jar_c in cements:
        c.hline(cx, cx + 1, 31, cap_c)          # colored brush-in-cap lid
        c.fill_rect(cx, 32, cx + 2, 34, jar_c)  # square glass bottle body
        c.set(cx + 1, 33, cap_c)                # tiny label dot
    c.hline(21, 41, 35, sl[4])

    # Sub-shelf 2 (y=36..42): Tall Aerosol Hobby Topcoat & Surfacer Spray Cans!
    spray_cans = [
        (22, sl[5], wh[6]),    # Mr.Surfacer 1000 Grey Primer Can
        (25, bl[4], wh[6]),    # Gloss Topcoat Blue Spray Can
        (28, tl[4], wh[6]),    # Matte Flat-Clear Teal Spray Can
        (31, rd[3], wh[6]),    # Metallic Red Spray Can
        (34, yl[4], wh[6]),    # Gold Spray Can
        (37, kr[2], sl[5]),    # Semi-Gloss Black Spray Can
    ]
    for sx, can_c, cap_c in spray_cans:
        c.hline(sx, sx + 1, 37, cap_c)          # spray nozzle cap
        c.fill_rect(sx, 38, sx + 1, 42, can_c)  # cylindrical aerosol can
        c.set(sx, 39, wh[6])                    # label highlight

    # Solid steel kickplate base (y=43..45)
    c.fill_rect(5, 43, 42, 44, sl[2])
    c.hline(5, 42, 43, sl[4])
    c.hline(4, 43, 45, kr[0])

    c.save("jp-j10-model-paint-rack")


# ==============================================================================
# 7. jp-j10-diorama-display-cs (48x32, 3x2, Class B) — 프라모델 디오라마 전시 케이스
# ==============================================================================
def gen_diorama_display_cs() -> None:
    """
    Tabletop glass hobby display case housing a miniature city-and-mecha battle
    diorama with tiny top spotlight.
    """
    c = Canvas(48, 32)
    sl = P["steel"]
    gl = P["glass"]
    kr = P["kuro"]
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    gn = P["green"]
    fl = P["foliage"]
    cn = P["concrete"]
    ap = P["asphalt"]
    dw = P["darkwood"]
    cd = P["cedar"]
    wh = P["white"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(3, 28, 45, 30, pv[0], pv[1])

    # --- 1. Clear Acrylic / Glass Display Hood 3/4 Top Plane (x=4..43, y=4..9, 6px total) ---
    c.fill_rect(4, 4, 43, 8, sl[2])
    c.hline(5, 42, 4, gl[5])
    c.fill_rect(5, 5, 42, 7, gl[3])
    # Warm spotlight beam glow diffusing across center of top glass (x=18..29, y=5..7)
    c.fill_rect(19, 5, 28, 7, gl[4])
    c.hline(21, 26, 5, gl[6])
    # Crisp diagonal top-glass specular reflection lines
    c.line(8, 7, 11, 5, gl[6])
    c.line(33, 7, 36, 5, gl[6])
    # Front acrylic top bevel edge (y=8) + subtle inner ceiling line (y=9)
    c.hline(4, 43, 8, gl[6])
    c.set(4, 8, sl[2])
    c.set(43, 8, sl[2])
    c.hline(4, 43, 9, gl[2])

    # --- 2. Tiny Top Clip-On LED Museum Spotlight Fixture (x=21..26, y=1..5) ---
    c.fill_rect(22, 1, 25, 3, kr[1])      # compact black spotlight hood
    c.hline(22, 25, 1, sl[5])             # brushed metal top highlight
    c.vline(23, 3, 4, sl[4])              # mounting clip arm onto rear rim
    c.hline(22, 25, 3, yl[5])             # glowing warm-white LED spotlight lens!
    c.hline(23, 24, 3, wh[6])

    # --- 3. Glass Case Front Enclosure & Miniature City-and-Mecha Battle Diorama (x=4..43, y=9..22) ---
    # Left & right clear acrylic vertical case walls
    c.vline(4, 9, 22, sl[3])
    c.vline(5, 9, 22, gl[5])
    c.vline(42, 9, 22, gl[4])
    c.vline(43, 9, 22, sl[2])

    # Moody twilight battle-sky backdrop inside case + central spotlight illumination cone (x=6..41, y=9..19)
    c.fill_rect(6, 9, 41, 19, nv[1])
    c.fill_rect(16, 9, 31, 18, nv[2])     # subtle spotlight cone wash
    c.hline(20, 27, 9, gl[4])

    # Miniature Diorama City Street & Ruined Highway Terrain Slab (x=6..41, y=19..22)
    c.fill_rect(6, 19, 41, 21, ap[3])
    c.hline(6, 41, 22, ap[1])
    # Tiny white dashed highway lane markings across miniature street! (y=20)
    for rx in range(8, 40, 5):
        c.hline(rx, rx + 2, 20, wh[5])
    # Tiny scale street trees / park bushes along diorama sidewalk (fl[4..5])
    for tx in (12, 20, 35):
        c.fill_rect(tx, 18, tx + 1, 19, fl[4])
        c.set(tx, 18, fl[5])

    # Miniature Scale Skyscraper Buildings (1/144 N-gauge hobby architecture!)
    # Building 1 (Left Ruined Office Tower, x=7..11, y=11..19)
    c.fill_rect(7, 12, 11, 19, cn[2])
    c.vline(7, 12, 19, cn[4])
    c.hline(7, 9, 11, cn[4])              # jagged battle-damaged rooftop!
    for wy in (13, 15, 17):
        c.set(8, wy, yl[4])               # tiny lit office windows!
        c.set(10, wy, gl[5])
    # Building 2 (Background Center-Left Tower, x=20..24, y=12..18)
    c.fill_rect(20, 12, 24, 18, sl[2])
    c.hline(20, 24, 12, sl[4])
    c.set(21, 14, gl[5])
    c.set(23, 14, yl[4])
    c.set(21, 16, gl[5])
    # Building 3 (Right High-Rise Tower, x=36..40, y=11..19)
    c.fill_rect(36, 11, 40, 19, cn[3])
    c.hline(36, 40, 11, cn[5])
    for wy in (13, 15, 17):
        c.set(37, wy, gl[6])
        c.set(39, wy, yl[4] if wy != 15 else gl[5])

    # Heroic White-Blue-Gold Mecha on Left-Center of Diorama (x=13..19, y=12..20)!
    c.fill_rect(14, 14, 17, 17, wh[6])    # white mecha torso
    c.hline(14, 17, 15, bl[3])            # blue chest armor
    c.set(15, 15, rd[4])                  # red cockpit hatch
    c.hline(14, 17, 12, yl[5])            # golden V-fin head crest!
    c.fill_rect(15, 12, 16, 13, wh[6])
    c.vline(13, 14, 17, rd[3])            # red-and-white defense shield on left arm!
    c.set(13, 15, wh[6])
    c.set(14, 18, wh[5])                  # planted left mecha leg
    c.set(14, 19, rd[3])
    c.set(17, 18, wh[5])                  # lunging right mecha leg
    c.set(18, 19, rd[3])
    # Glowing Cyan Beam-Saber Slash Arcing Right! (x=18..22, y=13..15)
    c.line(18, 15, 22, 13, tl[5])
    c.set(21, 13, wh[6])

    # Dramatic Mid-Diorama Explosion Fireball & Smoke Plume! (x=23..27, y=14..18)
    c.fill_rect(23, 15, 27, 18, rd[3])
    c.fill_rect(24, 15, 26, 17, or_[4])
    c.fill_rect(24, 16, 25, 17, yl[5])
    c.set(25, 16, wh[6])                  # white-hot blast core!

    # Rival Crimson Heavy Mecha on Right-Center of Diorama (x=28..34, y=13..20)!
    c.fill_rect(29, 14, 33, 17, rd[3])    # crimson heavy armor torso
    c.vline(33, 13, 16, rd[4])            # spiked shoulder pauldron
    c.set(31, 12, rd[4])                  # commander horn
    c.set(30, 14, yl[5])                  # glowing mono-eye!
    c.line(27, 16, 29, 15, gn[4])         # green beam axe / heat hawk!
    c.set(29, 18, rd[2])                  # left leg
    c.set(29, 19, kr[2])
    c.set(33, 18, rd[2])                  # right leg
    c.set(33, 19, kr[2])

    # Crisp diagonal acrylic front-glass reflection streaks
    c.line(7, 20, 10, 17, gl[6])
    c.line(37, 15, 39, 13, gl[6])

    # --- 4. Dark Walnut Museum Pedestal Base & Brass Contest Winner Plaque (x=3..44, y=23..29) ---
    c.fill_rect(3, 23, 44, 29, dw[0])
    c.fill_rect(4, 24, 43, 28, dw[2])
    c.hline(4, 43, 23, cd[5])             # warm bevel trim along pedestal top lip
    # Golden Brass Title & Award Plaque Centered on Pedestal Front (x=18..29, y=25..27)
    c.fill_rect(18, 25, 29, 27, yl[4])
    c.hline(18, 29, 25, yl[5])
    c.set(19, 26, rd[3])                  # tiny red contest award rosette!
    c.hline(21, 27, 26, dw[1])            # engraved title line
    # Sturdy corner rubber/wood feet
    c.fill_rect(4, 28, 8, 29, dw[0])
    c.fill_rect(39, 28, 43, 29, dw[0])

    c.save("jp-j10-diorama-display-cs")


# ==============================================================================
# 8. jp-j10-rental-box-wall (48x48, 3x3, Class A) — 위탁판매 아크릴 렌탈쇼케이스
# ==============================================================================
def gen_rental_box_wall() -> None:
    """
    Classic Akiba grid of 9 clear numbered consignment rental display cubes
    stuffed with mini figures, keychains and rare collectibles.
    """
    c = Canvas(48, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    sl = P["steel"]
    gl = P["glass"]
    kr = P["kuro"]
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    pk = P["pink"]
    gn = P["green"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(3, 43, 45, 46, pv[0], pv[1])

    # --- 1. Class A Orthographic 3/4 White Showcase Top Plane (x=3..44, y=2..8, 7px total) ---
    _draw_top_plane(c, 3, 2, 44, 8, cw[0], cw[3], cw[4], wh[5], wh[6], cw[1])

    # Main white & acrylic showcase cabinet body (x=3..44, y=9..45) — strict vertical sides!
    c.fill_rect(3, 9, 44, 45, cw[0])
    c.vline(4, 9, 43, wh[6])
    c.vline(43, 9, 43, cw[4])

    # --- 2. Akiba Consignment Header ("レンタルショーケース / RENTAL BOX", x=5..42, y=9..12) ---
    c.fill_rect(5, 9, 42, 12, tl[3])
    c.hline(5, 42, 9, tl[4])
    # Yellow "OWNER BOX" badge on left (x=6..12, y=10..11)
    c.fill_rect(6, 10, 12, 11, yl[4])
    c.set(7, 10, rd[3])
    c.set(10, 11, rd[3])
    # Crisp white pixel lettering blocks across header (x=15..35)
    for tx in (15, 18, 21, 24, 28, 31, 34):
        c.fill_rect(tx, 10, tx + 1, 11, wh[6])
    # Red "人気!" tag on right (x=37..41, y=10..11)
    c.fill_rect(37, 10, 41, 11, rd[3])
    c.hline(38, 40, 10, yl[5])

    # --- 3. 3x3 Grid of 9 Clear Numbered Acrylic Rental Cubes (x=5..42, y=13..41) ---
    # Exact symmetrical 3x3 grid:
    # Cols: (5..16), (18..29), (31..42) -> 12px wide each, separated by white acrylic dividers x=17, x=30
    # Rows: (13..21), (23..31), (33..41) -> 9px tall each, separated by white acrylic shelves y=22, y=32
    col_x = [5, 18, 31]
    row_y = [13, 23, 33]

    # Fill crisp white acrylic grid dividers first
    c.fill_rect(5, 13, 42, 42, wh[6])
    c.hline(5, 42, 22, cw[5])
    c.hline(5, 42, 32, cw[5])
    c.hline(5, 42, 42, cw[4])

    # Pre-fill all 9 backlit cube interiors + number sticker (top-left) + chrome lock (mid-right)
    for r_i, cy in enumerate(row_y):
        for c_i, cx in enumerate(col_x):
            c.fill_rect(cx, cy, cx + 11, cy + 8, gl[2])
            c.hline(cx, cx + 11, cy, gl[5])            # individual cube top LED strip!
            c.hline(cx, cx + 11, cy + 8, nv[1])        # cube floor liner
            # Numbered cube badge in top-left corner (e.g. A-1 .. C-3)
            c.fill_rect(cx, cy + 1, cx + 1, cy + 2, yl[5] if (r_i + c_i) % 2 == 0 else wh[6])
            c.set(cx, cy + 1, rd[3] if r_i == 0 else bl[3])
            # Tiny silver cylinder key-lock on right edge of clear acrylic cube door
            c.set(cx + 11, cy + 4, sl[6])
            c.set(cx + 11, cy + 5, sl[3])

    # Populate each of the 9 rental cubes with distinct Akiba collector treasures!
    # Cube 1 (Top-Left, x=5..16, y=13..21): Trio of Chibi Gacha Mini-Figures on Stands
    for fx, fcol, hcol in ((7, rd[4], yl[5]), (10, bl[4], wh[6]), (13, gn[4], yl[4])):
        c.fill_rect(fx, 17, fx + 1, 19, fcol)
        c.set(fx, 16, hcol)
        c.hline(fx, fx + 1, 20, wh[5])  # mini stand + price tag

    # Cube 2 (Top-Center, x=18..29, y=13..21): Hanging Row of Pastel Acrylic Keychains & Charms
    for kx, kcol in ((20, pk[4]), (23, tl[4]), (26, yl[4])):
        c.set(kx, 14, sl[5])            # ball-chain hook
        c.fill_rect(kx, 15, kx + 1, 17, kcol)
        c.set(kx + 1, 19, wh[6])        # tiny price sticker below

    # Cube 3 (Top-Right, x=31..42, y=13..21): Rare Gold-Plated Mecha Figurine on Red Velvet Riser
    c.fill_rect(33, 19, 39, 20, rd[2])  # red velvet riser
    c.fill_rect(35, 15, 37, 18, yl[5])
    c.hline(34, 38, 15, yl[4])          # golden wing/crest
    c.set(36, 16, wh[6])
    c.fill_rect(40, 19, 41, 20, yl[4])  # price card

    # Cube 4 (Mid-Left, x=5..16, y=23..31): Graded Holo Trading Cards in Slabs
    for sx, scol, hcol in ((7, tl[4], rd[3]), (12, pk[4], bl[3])):
        c.fill_rect(sx, 25, sx + 2, 30, wh[5])
        c.hline(sx, sx + 2, 25, hcol)   # graded slab header
        c.fill_rect(sx + 1, 27, sx + 1, 28, scol)
        c.set(sx + 1, 27, yl[5])

    # Cube 5 (Center, x=18..29, y=23..31): Pastel Idol Character Acrylic Standees
    for ax, acol in ((20, pk[4]), (24, tl[5])):
        c.fill_rect(ax, 25, ax + 2, 29, acol)
        c.set(ax + 1, 25, wh[6])
        c.hline(ax, ax + 2, 30, gl[6])  # clear acrylic stand base
    c.fill_rect(27, 29, 28, 30, yl[5])

    # Cube 6 (Mid-Right, x=31..42, y=23..31): Tokusatsu Transformation Belt & Henshin Gems
    c.fill_rect(33, 27, 39, 29, sl[5])  # silver belt buckle
    c.fill_rect(35, 27, 37, 29, rd[4])  # glowing red core turbine!
    c.set(36, 28, yl[5])
    c.set(33, 30, gn[4])                # accessory crystal 1
    c.set(39, 30, bl[4])                # accessory crystal 2

    # Cube 7 (Bot-Left, x=5..16, y=33..41): Cute Chibi Slime & Mascot Plush Straps
    c.fill_rect(7, 37, 9, 40, tl[4])    # cyan slime plush
    c.set(8, 36, wh[6])
    c.fill_rect(11, 37, 14, 40, pk[4])  # pink bunny mascot ball
    c.set(12, 38, wh[6])
    c.set(15, 40, yl[5])

    # Cube 8 (Bot-Center, x=18..29, y=33..41): Orange-and-White Nendoroid Chibi Window Box + Loose Figure
    c.fill_rect(20, 35, 25, 40, wh[6])
    c.hline(20, 25, 35, or_[4])         # iconic orange-and-white chibi figure box!
    c.fill_rect(21, 37, 23, 39, gl[4])
    c.set(22, 38, or_[3])
    c.fill_rect(26, 38, 27, 40, bl[4])  # displayed mini figure beside box

    # Cube 9 (Bot-Right, x=31..42, y=33..41): Grid of Shiny Character Tin Can Badges ("缶バッジ")
    badges = [(33, 36, rd[4]), (36, 36, yl[5]), (39, 36, bl[4]), (34, 39, pk[4]), (38, 39, gn[4])]
    for bx, by, bcol in badges:
        c.fill_rect(bx, by, bx + 1, by + 1, bcol)
        c.set(bx, by, wh[6])

    # Subtle diagonal acrylic door glare across selected cubes
    c.line(13, 16, 15, 14, gl[6])
    c.line(26, 26, 28, 24, gl[6])
    c.line(39, 36, 41, 34, gl[6])

    # --- 4. Lower White & Brushed-Steel Base Plinth (x=3..44, y=43..45) ---
    c.fill_rect(4, 43, 43, 44, cw[3])
    c.hline(4, 43, 43, wh[6])
    c.hline(3, 44, 45, cw[0])

    c.save("jp-j10-rental-box-wall")


# ==============================================================================
# 9. jp-j10-plush-claw-shelf (48x48, 3x3, Class A) — 봉제인형·쿠지 경품 진열대
# ==============================================================================
def gen_plush_claw_shelf() -> None:
    """
    Bright store shelving filled with cute pastel mascot plushies and
    lottery prize tickets (Ichiban Kuji / Mascot Prize Rack).
    """
    c = Canvas(48, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    pk = P["pink"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    tl = P["teal"]
    bl = P["blue"]
    gn = P["green"]
    nv = P["navy"]
    ti = P["tile"]
    kr = P["kuro"]
    sl = P["steel"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(3, 43, 45, 46, pv[0], pv[1])

    # --- 1. Class A Orthographic 3/4 Bright White-and-Pink Shelving Top Plane (x=3..44, y=2..8) ---
    _draw_top_plane(c, 3, 2, 44, 8, pk[1], pk[3], wh[5], wh[6], wh[6], pk[2])
    # Cute pink trim stripe along front bevel of top slab
    c.hline(5, 42, 6, pk[4])

    # Main bright boutique prize rack frame (x=3..44, y=9..45) — strict vertical sides!
    c.fill_rect(3, 9, 44, 45, pk[0])
    c.fill_rect(4, 9, 5, 43, wh[6])
    c.vline(5, 9, 43, pk[4])
    c.fill_rect(42, 9, 43, 43, wh[5])

    # --- 2. Festive Kuji Lottery Header ("一番くじ / PRIZE KUJI", x=6..41, y=9..13) ---
    c.fill_rect(6, 9, 41, 13, rd[3])
    c.hline(6, 41, 9, rd[4])
    # Golden ticket/crown emblem on left (x=7..12, y=10..12)
    c.fill_rect(7, 10, 12, 12, yl[4])
    c.hline(8, 11, 10, yl[5])
    c.set(9, 11, rd[3])
    # Bold white & yellow pixel lettering blocks ("KUJI PRIZE")
    for tx in (15, 18, 21, 24, 28, 31):
        c.fill_rect(tx, 10, tx + 1, 12, wh[6] if tx < 26 else yl[5])
    # Pastel star badge on right (x=35..40, y=10..12)
    c.fill_rect(35, 10, 40, 12, yl[5])
    c.fill_rect(36, 11, 39, 11, rd[3])

    # Three deep shelf bays with soft deep-slate backing (ti[2]) so pastel plushies pop!
    for sy1, sy2 in ((14, 22), (24, 32), (34, 42)):
        c.fill_rect(6, sy1, 41, sy2, ti[1])
        c.hline(6, 41, sy1, ti[0])
        c.hline(5, 42, sy2 + 1, wh[6])

    # --- 3. Shelf 1 (y=14..22): Jumbo "A賞 · B賞 · LAST" Mascot Plushies! ---
    # (A) Left: Jumbo Pastel-Pink Lop-Ear Bunny Mascot Plush (x=7..16, y=15..22)
    c.fill_rect(8, 15, 9, 16, pk[5])      # left bunny ear
    c.fill_rect(13, 15, 14, 16, pk[5])    # right bunny ear
    c.fill_rect(7, 17, 15, 22, pk[4])     # chubby plush body
    c.fill_rect(8, 17, 14, 21, pk[5])
    c.fill_rect(9, 20, 13, 22, wh[6])     # soft white plush tummy
    c.set(9, 18, kr[1])                   # tiny button eye L
    c.set(13, 18, kr[1])                  # tiny button eye R
    c.set(11, 19, rd[4])                  # tiny pink/red nose
    # Golden "A賞" prize ribbon badge (x=15..17, y=20..22)
    c.fill_rect(15, 20, 17, 22, yl[4])
    c.set(16, 21, rd[3])

    # (B) Center: Jumbo Mint-Aqua Crowned Slime/Bear Plush (x=19..29, y=15..22)
    c.hline(23, 25, 15, yl[5])            # tiny golden plush crown!
    c.set(24, 14, yl[4])
    c.fill_rect(19, 17, 28, 22, tl[4])
    c.fill_rect(20, 16, 27, 21, tl[5])
    c.fill_rect(22, 19, 25, 21, wh[6])    # white muzzle/belly
    c.set(21, 18, kr[1])                  # button eye L
    c.set(26, 18, kr[1])                  # button eye R
    c.set(20, 19, pk[4])                  # rosy cheek blush!
    c.set(27, 19, pk[4])
    # Blue "B賞" badge (x=28..30, y=20..22)
    c.fill_rect(28, 20, 30, 22, bl[4])
    c.set(29, 21, wh[6])

    # (C) Right: Sunny Cream-Yellow Star Chick Mascot Plush ("LAST賞", x=32..40, y=16..22)
    c.fill_rect(32, 17, 39, 22, yl[4])
    c.fill_rect(33, 16, 38, 21, yl[5])
    c.set(34, 18, kr[1])
    c.set(37, 18, kr[1])
    c.hline(35, 36, 19, or_[4])           # cute orange beak!
    c.set(32, 19, wh[6])                  # tiny wing L
    c.set(39, 19, wh[6])                  # tiny wing R
    c.fill_rect(39, 20, 41, 22, rd[3])    # crimson "LAST" tag!
    c.set(40, 21, yl[5])

    # --- 4. Shelf 2 (y=24..32): Snuggly Row of 5 Cute Medium Pastel Mascot Plushies ("C賞 · D賞") ---
    mini_plushies = [
        (7, wh[6], pk[4], True),      # 1. White kitty plush with pink ears
        (14, pk[4], rd[4], False),    # 2. Strawberry pink bear plush
        (21, cw[5], bl[4], True),     # 3. Pastel sky-blue puppy/cat plush
        (28, gn[4], yl[5], False),    # 4. Pastel melon frog plush
        (35, yl[5], or_[4], True),    # 5. Custard pudding fox plush
    ]
    for mx, b_col, acc_c, has_ears in mini_plushies:
        if has_ears:
            c.set(mx, 26, acc_c)
            c.set(mx + 4, 26, acc_c)
        c.fill_rect(mx, 27, mx + 4, 32, b_col)
        c.set(mx + 1, 28, kr[1])      # tiny dark button eye L
        c.set(mx + 3, 28, kr[1])      # tiny dark button eye R
        c.set(mx + 2, 29, acc_c)      # tiny nose/bow
        c.hline(mx + 1, mx + 3, 31, wh[6] if b_col != wh[6] else pk[5])

    # Cute pink/yellow prize-tier strips along middle shelf rail (y=33)
    c.hline(8, 13, 33, pk[4])
    c.hline(20, 26, 33, yl[4])
    c.hline(33, 39, 33, tl[4])

    # --- 5. Shelf 3 (y=34..42): Official Kuji Lottery Draw Box, Ticket Stack & Prize Board! ---
    # (A) Left: Crimson & Gold "一番くじ" Paper Ticket Draw Box (x=7..15, y=35..42)
    c.fill_rect(7, 35, 15, 36, rd[4])     # box top lid
    c.fill_rect(10, 35, 12, 36, kr[0])    # round top hand-draw hole!
    c.fill_rect(7, 37, 15, 42, rd[3])
    c.stroke_rect(7, 37, 15, 42, yl[4])
    c.fill_rect(9, 38, 13, 40, wh[6])     # white front logo diamond
    c.hline(10, 12, 39, rd[3])

    # Fanned folded white & yellow paper Kuji lottery tickets beside draw box (x=16..20, y=39..42)
    c.fill_rect(16, 39, 18, 42, yl[5])
    c.set(17, 40, rd[3])
    c.fill_rect(18, 40, 20, 42, wh[6])
    c.set(19, 41, bl[3])

    # (B) Center: Laminated Kuji Remaining-Prizes Sticker Poster Chart (x=22..31, y=35..42)
    c.fill_rect(22, 35, 31, 42, wh[6])
    c.hline(22, 31, 35, rd[3])
    # Tiny pasted prize-ticket stubs on chart (showing which A/B/C tickets were pulled!)
    for py_s, sc1, sc2 in ((37, yl[4], rd[4]), (39, tl[4], pk[4]), (41, bl[4], gn[4])):
        c.hline(23, 25, py_s, sc1)
        c.hline(27, 29, py_s, sc2)

    # (C) Right: Neatly Stacked Pastel Mascot Muffler Towels & Mini Prize Boxes (x=33..40, y=36..42)
    for ty, tcol in ((36, pk[4]), (38, tl[4]), (40, yl[4]), (42, wh[6])):
        c.fill_rect(33, ty, 40, min(ty + 1, 42), tcol)
        c.set(35, ty, wh[6] if tcol != wh[6] else pk[3])

    # Bright white & pink base kickplate (y=43..45)
    c.fill_rect(4, 43, 43, 44, pk[3])
    c.hline(4, 43, 43, wh[6])
    c.hline(3, 44, 45, pk[0])

    c.save("jp-j10-plush-claw-shelf")


# ==============================================================================
# 10. jp-j10-gacha-floor-mat (48x32, 3x2, Class C) — 가챠샵 알록달록 입구 매트
# ==============================================================================
def gen_gacha_floor_mat() -> None:
    """
    Walkable ground decal of a cheerful colorful capsule-icon patterned
    welcome floor mat for a gacha shop.
    Class C flat walkable floor decal (1-2px low rubber bevel, zero vertical furniture wall).
    """
    c = Canvas(48, 32)
    ap = P["asphalt"]
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    pk = P["pink"]
    gn = P["green"]
    wh = P["white"]
    cw = P["coolwhite"]

    # --- 1. Low-Profile Beveled Dark Rubber Entrance-Mat Rim (x=2..45, y=3..29) ---
    # 1px bottom rubber thickness bevel at y=29 (rounded corners) so mat lies completely flat on floor
    c.hline(3, 44, 29, ap[0])
    # Main rubber outer border (x=2..45, y=3..28) with 1px chamfered corners
    c.fill_rect(2, 4, 45, 27, ap[1])
    c.hline(3, 44, 3, ap[3])              # top-edge rubber highlight
    c.hline(3, 44, 28, ap[1])
    c.vline(2, 4, 27, ap[2])
    c.vline(45, 4, 27, ap[0])

    # --- 2. Cheerful Colorful Gacha-Shop Woven Carpet Field (x=4..43, y=5..26) ---
    c.fill_rect(4, 5, 43, 26, bl[2])
    # Subtle woven nylon carpet tuft texture across blue field
    for ty in range(6, 26, 2):
        for tx in range(5, 43, 4):
            c.set(tx + (ty % 4) // 2, ty, bl[1])

    # Festive Multi-Colored Capsule-Stripe Inner Border Frame (x=4..43, y=5 and y=26; x=4, x=43)
    border_cycle = [rd[4], yl[4], tl[4], pk[4], gn[4], or_[4]]
    for bx in range(4, 44):
        bcol = border_cycle[((bx - 4) // 3) % len(border_cycle)]
        c.set(bx, 5, bcol)
        c.set(bx, 26, bcol)
    for by in range(6, 26):
        bcol = border_cycle[((by - 5) // 3) % len(border_cycle)]
        c.set(4, by, bcol)
        c.set(43, by, bcol)
    # Thin crisp cream/white pin-line inset at (x=5..42, y=6..25)
    c.stroke_rect(5, 6, 42, 25, cw[4])

    # --- 3. Crisp Pixel "GACHA" Welcome Typography Across Upper Carpet Band (y=8..12) ---
    # 5 bold 4x5 pixel letters centered at x=12..35: G(12..15), A(17..20), C(22..25), H(27..30), A(32..35)
    glyphs = {
        "G": ["1111", "1000", "1011", "1001", "1111"],
        "A": ["0110", "1001", "1111", "1001", "1001"],
        "C": ["1111", "1000", "1000", "1000", "1111"],
        "H": ["1001", "1001", "1111", "1001", "1001"],
    }
    word = [("G", 12), ("A", 17), ("C", 22), ("H", 27), ("A", 32)]
    for ch, gx0 in word:
        rows = glyphs[ch]
        # 1px dark navy drop shadow first for crisp readability
        for dy, row_s in enumerate(rows):
            for dx, bit in enumerate(row_s):
                if bit == "1":
                    c.set(gx0 + dx, 9 + dy, nv[0])
        # Bright golden-yellow & white letter face
        for dy, row_s in enumerate(rows):
            for dx, bit in enumerate(row_s):
                if bit == "1":
                    c.set(gx0 + dx, 8 + dy, wh[6] if dy == 0 else yl[5])

    # Tiny cheerful 4-point sparkle stars flanking "GACHA" (x=8, x=39, y=9..11)
    for sx in (8, 39):
        c.set(sx, 9, yl[5])
        c.hline(sx - 1, sx + 1, 10, wh[6])
        c.set(sx, 11, yl[5])

    # --- 4. Four Adorable Round Two-Tone Gachapon Capsule Icons Across Lower Mat (y=15..23) ---
    def draw_mat_capsule_icon(cx: int, cy: int, bot_lt: RGBA, bot_dk: RGBA) -> None:
        """Draws a crisp 6x6 round two-tone capsule icon (cx..cx+5, cy..cy+5) woven into the mat."""
        # Drop shadow outline in deep navy
        c.hline(cx + 1, cx + 4, cy + 6, nv[0])
        # Upper glossy white/clear capsule dome (rows cy..cy+2)
        c.hline(cx + 1, cx + 4, cy, wh[6])
        c.hline(cx, cx + 5, cy + 1, wh[5])
        c.set(cx + 1, cy + 1, wh[6])      # top-left specular gleam
        c.hline(cx, cx + 5, cy + 2, cw[3])
        # Center equatorial seam & round clasp button!
        # Lower vibrant colored plastic half-shell (rows cy+3..cy+5)
        c.hline(cx, cx + 5, cy + 3, bot_lt)
        c.hline(cx, cx + 5, cy + 4, bot_lt)
        c.set(cx + 5, cy + 4, bot_dk)
        c.hline(cx + 1, cx + 4, cy + 5, bot_dk)
        # Center circular latch button spanning seam (cx+2..cx+3, cy+2..cy+3)
        c.fill_rect(cx + 2, cy + 2, cx + 3, cy + 3, wh[6])

    draw_mat_capsule_icon(8, 15, rd[4], rd[3])    # 1. Crimson-Red Gacha Ball
    draw_mat_capsule_icon(17, 16, yl[5], or_[3])  # 2. Sunny-Yellow Gacha Ball
    draw_mat_capsule_icon(25, 16, tl[4], tl[3])   # 3. Aqua-Cyan Gacha Ball
    draw_mat_capsule_icon(34, 15, pk[4], pk[3])   # 4. Pastel-Pink Gacha Ball

    # Confetti dots woven cheerfully around the capsules
    c.set(15, 16, gn[4])
    c.set(23, 15, pk[4])
    c.set(32, 16, yl[5])
    c.set(15, 22, wh[6])
    c.set(32, 22, tl[5])

    c.save("jp-j10-gacha-floor-mat")


ITEMS = [
    ("jp-j10-gacha-bank-3col", 3, 3, "A"),
    ("jp-j10-gacha-single-twr", 2, 3, "A"),
    ("jp-j10-capsule-recycle-bn", 2, 2, "B"),
    ("jp-j10-figure-acrylic-twr", 3, 3, "A"),
    ("jp-j10-gunpla-box-wall", 4, 3, "A"),
    ("jp-j10-model-paint-rack", 3, 3, "A"),
    ("jp-j10-diorama-display-cs", 3, 2, "B"),
    ("jp-j10-rental-box-wall", 3, 3, "A"),
    ("jp-j10-plush-claw-shelf", 3, 3, "A"),
    ("jp-j10-gacha-floor-mat", 3, 2, "C"),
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
        "J10 Akihabara Gachapon Capsule Toys, Figure Towers & Gunpla Hobby Shop - Batch j10_b03 (4x QA + 1x | fable-city.json)",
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
    gen_gacha_bank_3col()
    gen_gacha_single_twr()
    gen_capsule_recycle_bn()
    gen_figure_acrylic_twr()
    gen_gunpla_box_wall()
    gen_model_paint_rack()
    gen_diorama_display_cs()
    gen_rental_box_wall()
    gen_plush_claw_shelf()
    gen_gacha_floor_mat()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
