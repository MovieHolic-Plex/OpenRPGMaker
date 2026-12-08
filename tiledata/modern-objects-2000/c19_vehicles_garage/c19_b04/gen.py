#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c19_b04
1톤 포터·택배탑차·승합밴·푸드트럭 (truck-side 5x2 & truck-nose 2x3) 10종
Blank-slate 1-Pass object-gen-v2 pixel art locked 100% to fable-city.json.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    vals = R[ramp]
    return vals[max(0, min(len(vals) - 1, idx))]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            if x0 > x1:
                x0, x1 = x1, x0
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.px[x, y] = col

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            if y0 > y1:
                y0, y1 = y1, y0
            for y in range(max(0, y0), min(self.h - 1, y1) + 1):
                self.px[x, y] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, col)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        border: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def mirror_x(self) -> None:
        orig = self.im.copy()
        opx = orig.load()
        for y in range(self.h):
            for x in range(self.w):
                self.px[x, y] = opx[self.w - 1 - x, y]


# ---------------------------------------------------------------------------
# Shared urban vehicle components (anchored to mc-prop-kr-porter-blue-r & nose)
# ---------------------------------------------------------------------------

def draw_side_shadow(cv: Canvas, x0: int = 5, x1: int = 77) -> None:
    """2-step crisp opaque bottom-right urban contact shadow (y=26..30)."""
    cv.hline(x0 + 1, x1 - 2, 26, C("tarmac", 0))
    cv.hline(x0, x1, 27, C("asphalt", 0))
    cv.set(x1 + 1, 27, C("tarmac", 0))
    cv.hline(x0 + 1, x1, 28, C("asphalt", 0))
    cv.set(x0, 28, C("tarmac", 0))
    cv.set(x1 + 1, 28, C("tarmac", 0))
    cv.hline(x0 + 2, x1 - 1, 29, C("asphalt", 0))
    cv.set(x0 + 1, 29, C("tarmac", 0))
    cv.set(x1, 29, C("tarmac", 0))
    cv.hline(x0 + 3, x1 - 2, 30, C("tarmac", 0))


def draw_wheel_10(cv: Canvas, cx: int, cy: int = 24, style: str = "alloy") -> None:
    """10px diameter front/van wheel with kuro[0] wheel-well arch, rubber tire, and sculpted rim."""
    # Wheel well arch (radius ~5)
    arch_pts = [
        (-2, -5), (-1, -5), (0, -5), (1, -5), (2, -5),
        (-4, -4), (-3, -4), (3, -4), (4, -4),
        (-5, -3), (5, -3),
        (-5, -2), (5, -2),
        (-5, -1), (5, -1),
        (-5, 0), (5, 0),
        (-5, 1), (5, 1),
    ]
    for dx, dy in arch_pts:
        cv.set(cx + dx, cy + dy, C("kuro", 0))

    # Outer tire silhouette (9x9 circle-ish centered at cx, cy)
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            d2 = dx * dx + dy * dy
            if d2 <= 20:
                col = C("kuro", 1)
                if dx <= -1 and dy <= -1 and d2 >= 9:
                    col = C("kuro", 2)  # top-left tire rubber sheen
                if d2 >= 16:
                    col = C("kuro", 0)
                cv.set(cx + dx, cy + dy, col)

    # Rim / hubcap (5x5 inner)
    if style == "steel":
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) == 2 and abs(dy) == 2:
                    continue
                col = C("steel", 4) if (dx + dy <= 0) else C("steel", 2)
                cv.set(cx + dx, cy + dy, col)
        cv.set(cx, cy, C("kuro", 2))
        cv.set(cx - 1, cy - 1, C("steel", 5))
        cv.set(cx + 1, cy - 1, C("kuro", 1))
        cv.set(cx - 1, cy + 1, C("kuro", 1))
    elif style == "whitewall":
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) == 2 and abs(dy) == 2:
                    continue
                if abs(dx) == 2 or abs(dy) == 2:
                    cv.set(cx + dx, cy + dy, C("white", 5))
                else:
                    cv.set(cx + dx, cy + dy, C("steel", 5) if (dx + dy <= 0) else C("steel", 3))
        cv.set(cx, cy, C("steel", 6))
    else:  # alloy
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) == 2 and abs(dy) == 2:
                    continue
                col = C("steel", 5) if (dx + dy < 0) else C("steel", 3)
                cv.set(cx + dx, cy + dy, col)
        cv.set(cx - 1, cy - 1, C("steel", 6))
        cv.set(cx, cy, C("kuro", 2))
        cv.set(cx + 1, cy, C("kuro", 1))
        cv.set(cx, cy + 1, C("kuro", 1))


def draw_wheel_9(cv: Canvas, cx: int, cy: int = 24, style: str = "steel") -> None:
    """9px rear commercial dual/cargo wheel (x: cx-4..cx+4, y: cy-3..cy+4)."""
    for dx in range(-2, 3):
        cv.set(cx + dx, cy - 4, C("kuro", 0))
    for dx in (-3, 3):
        cv.set(cx + dx, cy - 3, C("kuro", 0))
    for dy in range(-2, 2):
        cv.set(cx - 4, cy + dy, C("kuro", 0))
        cv.set(cx + 4, cy + dy, C("kuro", 0))

    for dy in range(-3, 5):
        for dx in range(-3, 4):
            if abs(dx) == 3 and (dy == -3 or dy == 4):
                continue
            col = C("kuro", 1)
            if dx <= -1 and dy <= -1:
                col = C("kuro", 2)
            if abs(dx) == 3 or dy == 4 or dy == -3:
                col = C("kuro", 0)
            cv.set(cx + dx, cy + dy, col)

    # Hubcap
    cv.set(cx - 1, cy, C("steel", 5 if style != "dark" else 3))
    cv.set(cx + 1, cy, C("steel", 4 if style != "dark" else 2))
    cv.set(cx, cy - 1, C("steel", 5 if style != "dark" else 3))
    cv.set(cx, cy + 1, C("steel", 3))
    cv.set(cx, cy, C("kuro", 1))
    cv.set(cx - 1, cy + 2, C("steel", 3))
    cv.set(cx + 1, cy + 2, C("steel", 3))


def tint_window_glint(cv: Canvas, x0: int, y0: int, x1: int, y1: int, dark: bool = False) -> None:
    """Fill cabin window with 3/4 top-left dark tint + crisp diagonal sky glints."""
    base_top = C("glass", 1 if dark else 2)
    base_bot = C("glass", 0 if dark else 1)
    glint_hi = C("glass", 4 if dark else 5)
    glint_sec = C("glass", 3 if dark else 4)
    mid_y = (y0 + y1) // 2
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            col = base_top if y <= mid_y else base_bot
            d = (x - x0) + (y - y0)
            if d in (3, 4):
                col = glint_hi
            elif d == 7:
                col = glint_sec
            cv.set(x, y, col)


def draw_porter_cab_right(
    cv: Canvas,
    ramp: str,
    contour_ramp: str = "navy",
    x_cab: int = 50,
    y_top: int = 3,
    is_white: bool = False,
) -> None:
    """
    Sculpted 3/4 Korean 1-ton Porter / Bongo cab-over cab facing right (x=x_cab..76, y=y_top..25).
    Shows deep 3/4 cab roof, smoothly curved 3/4 windshield, door window, wing mirror,
    vertical headlamp/turn-signal cluster, and front bumper.
    """
    c_out = C(contour_ramp, 0)
    if is_white:
        c_hi = C("white", 6)
        c_bright = C("white", 5)
        c_mid = C("coolwhite", 4)
        c_sh = C("coolwhite", 2)
        c_deep = C("coolwhite", 1)
    else:
        c_hi = C(ramp, 5)
        c_bright = C(ramp, 4)
        c_mid = C(ramp, 3)
        c_sh = C(ramp, 2)
        c_deep = C(ramp, 1)

    y_roof_end = y_top + 7  # e.g. 3..10 (8px) or 5..11 (7px)
    if y_top >= 5:
        y_roof_end = 11

    # Top back roof edge (y=y_top)
    cv.hline(x_cab + 1, 63, y_top, c_deep)
    cv.set(x_cab, y_top, c_out)
    cv.set(64, y_top, c_out)

    # 3/4 Roof slab + angled 3/4 windshield stepping smoothly 1px/row down-right
    for y in range(y_top + 1, y_roof_end + 1):
        dy = y - (y_top + 1)
        ws_r = min(72, 65 + dy)
        ws_l = min(69, 63 + (dy + 1) // 2)
        cv.set(x_cab, y, c_out)
        is_rim = y in (y_top + 1, y_roof_end)
        cv.hline(x_cab + 1, ws_l - 1, y, c_hi if is_rim else c_bright)
        if not is_rim and (dy % 2 == 1):
            cv.hline(x_cab + 3, ws_l - 3, y, c_mid)
        # Windshield strip
        cv.set(ws_l, y, c_mid)
        for wx in range(ws_l + 1, ws_r + 1):
            g = C("glass", 2)
            if (wx + y) % 5 in (0, 1) and y <= y_roof_end - 1:
                g = C("glass", 6 if wx == ws_l + 2 else 5)
            elif y >= y_roof_end - 1:
                g = C("glass", 1)
            cv.set(wx, y, g)
        cv.set(ws_r + 1, y, C("kuro", 0))

    # Cab door & smoothly rounded 1px-step cab-over nose (y=y_roof_end+1 .. 25)
    base_r = min(72, 65 + (y_roof_end - (y_top + 1))) + 1
    for y in range(y_roof_end + 1, 26):
        nose_r = min(76, base_r + (y - y_roof_end))
        cv.set(x_cab, y, c_out)
        body_col = c_bright if y <= 20 else (c_mid if y <= 23 else c_deep)
        if y == 18:
            body_col = c_hi  # crisp beltline highlight
        cv.hline(x_cab + 1, nose_r - 1, y, body_col)
        # Lower front windshield wrap corner on first 2 rows below roof brow
        if y <= y_roof_end + 2:
            cv.hline(nose_r - 3, nose_r - 2, y, C("glass", 1))
        cv.set(nose_r, y, c_out)

    # Cab rear pillar seam & door panel seam
    cv.vline(x_cab + 2, y_roof_end + 1, 24, c_sh)
    cv.vline(69, 17, 23, c_sh)

    # Side door window (x=x_cab+3 .. 64, y=y_roof_end+1 .. 17)
    win_y0 = y_roof_end + 1
    cv.box(x_cab + 3, win_y0, 64, 17, C("kuro", 1))
    tint_window_glint(cv, x_cab + 4, win_y0 + 1, 63, 16, dark=False)
    # Tapered front quarter window (x=65..67, y=13..17)
    for y in range(max(13, win_y0 + 1), 18):
        cv.hline(65, 65 + (y - 13) // 2, y, C("glass", 1))

    # Black side wing mirror (x=66..69, y=13..16)
    cv.rect(66, 13, 68, 16, C("kuro", 0))
    cv.vline(67, 14, 15, C("kuro", 2))
    cv.set(69, 15, C("kuro", 1))

    # Door handle & side repeater turn signal
    cv.hline(x_cab + 4, x_cab + 6, 19, C("kuro", 1))
    cv.hline(67, 68, 20, C("orange", 4))

    # 3/4 Front nose column: amber corner blinker + vertical headlamp + dark bumper
    cv.rect(73, 16, 75, 16, C("orange", 4))
    cv.rect(73, 17, 75, 20, C("coolwhite", 5))
    cv.set(74, 18, C("white", 6))
    cv.set(75, 19, C("glass", 5))
    cv.rect(71, 22, 76, 25, C("kuro", 1))
    cv.hline(72, 76, 22, C("kuro", 2))
    cv.set(74, 23, C("yellow", 4))  # fog lamp


# ---------------------------------------------------------------------------
# 1. mo2k-c19-porter-blue-s (5x2 = 80x32, truck-side)
# ---------------------------------------------------------------------------
def make_porter_blue_s() -> Image.Image:
    cv = Canvas(80, 32)
    draw_side_shadow(cv, 5, 77)

    # Underbody chassis, fuel tank & rear mudflap (y=24..26)
    cv.rect(5, 24, 7, 27, C("kuro", 0))  # rear mudflap
    cv.box(27, 24, 35, 26, C("steel", 1), C("steel", 3))
    cv.hline(28, 34, 24, C("steel", 4))
    cv.set(31, 25, C("kuro", 1))
    cv.rect(38, 24, 45, 26, C("kuro", 1))
    cv.vline(40, 24, 26, C("steel", 2))
    cv.vline(43, 24, 26, C("steel", 2))

    # Stacked cardboard cartons on rear flatbed (x=5..20, y=5..17)
    # Taller middle carton stack (x=13..20, y=5..17)
    cv.rect(13, 5, 20, 5, C("wood", 1))
    cv.rect(13, 6, 20, 8, C("floorwood", 5))  # 3/4 box top plane
    cv.hline(13, 20, 8, C("cedar", 6))
    cv.rect(13, 9, 20, 17, C("floorwood", 3))
    cv.hline(13, 20, 11, C("wood", 2))  # two-box horizontal seam
    # Shipping label sticker
    cv.rect(15, 12, 18, 15, C("white", 5))
    cv.set(16, 13, C("kuro", 2))
    cv.set(17, 14, C("red", 3))
    # Packing tape on tall box
    cv.vline(17, 6, 11, C("orange", 4))

    # Left rear carton stack (x=6..12, y=8..17)
    cv.hline(6, 12, 8, C("wood", 1))
    cv.rect(6, 9, 12, 11, C("cedar", 5))  # 3/4 box top plane
    cv.hline(6, 12, 11, C("cedar", 6))
    cv.rect(6, 12, 12, 17, C("cedar", 3))
    cv.vline(5, 13, 17, C("kuro", 1))  # rear tailgate stake
    cv.vline(12, 9, 17, C("wood", 1))
    cv.vline(9, 9, 17, C("orange", 4))  # vertical packing tape

    # Green waterproof canvas tarp covering main cargo (x=21..48, y=3..17)
    cv.hline(23, 46, 3, C("moss", 0))
    cv.set(22, 4, C("moss", 0))
    cv.set(47, 4, C("moss", 0))
    # 3/4 Tarp sunlit top deck (y=4..7, 4px + curve = 30%+ top volume)
    for y in range(4, 8):
        cv.set(21, y, C("moss", 0))
        cv.set(48, y, C("moss", 0))
        for x in range(22, 48):
            col = C("moss", 5) if y == 4 or (x % 7 in (1, 2)) else C("moss", 4)
            if x % 6 == 4 and y >= 5:
                col = C("midori", 3)  # tarp fold valley
            cv.set(x, y, col)
    # Tarp front/side vertical wall (y=8..17)
    for y in range(8, 18):
        cv.set(21, y, C("moss", 0))
        cv.set(48, y, C("moss", 0))
        for x in range(22, 48):
            base = C("moss", 4) if y <= 10 else (C("moss", 3) if y <= 14 else C("moss", 2))
            if (x + y // 2) % 6 == 0:
                base = C("midori", 2)
            elif x % 7 == 2 and y <= 12:
                base = C("moss", 4)
            cv.set(x, y, base)

    # Orange criss-cross lashing ropes over the green tarp
    for rx in (26, 35, 43):
        cv.vline(rx, 4, 17, C("orange", 4))
    for step in range(13):
        # Diagonal X-straps anchored at x=35, y=11
        lx = 23 + step
        ly = 17 - step // 2
        rx = 47 - step
        ry = 17 - step // 2
        cv.set(lx, ly, C("orange", 4))
        cv.set(rx, ry, C("orange", 3 if step % 2 else 4))

    # Royal-blue steel drop-side flatbed (x=3..49, y=18..23)
    cv.vline(49, 4, 23, C("steel", 3))  # cab headache rack post
    for ry in (5, 8, 11, 14, 17):
        cv.set(49, ry, C("blue", 1))
    cv.hline(3, 49, 18, C("blue", 5))  # sunlit top bed lip
    cv.hline(4, 48, 19, C("blue", 2))
    cv.hline(4, 48, 20, C("blue", 4))
    cv.hline(4, 48, 21, C("blue", 2))
    cv.hline(4, 48, 22, C("blue", 4))
    cv.hline(4, 48, 23, C("blue", 1))
    cv.vline(3, 19, 21, C("navy", 0))
    # Vertical silver drop-side hinges/latches
    for hx in (4, 19, 34, 48):
        cv.set(hx, 18, C("blue", 3))
        cv.set(hx, 19, C("steel", 5))
        cv.set(hx, 20, C("steel", 3))
        cv.vline(hx, 21, 23, C("blue", 3))
    # Rear combination tail light
    cv.rect(3, 22, 4, 24, C("red", 4))
    cv.set(4, 22, C("orange", 4))

    # Royal-blue Porter cab on right (x=50..76)
    draw_porter_cab_right(cv, "blue", "navy", x_cab=50, is_white=False)

    # Rear & front wheels
    draw_wheel_9(cv, 18, 24, style="steel")
    draw_wheel_10(cv, 61, 24, style="alloy")
    return cv.im


# ---------------------------------------------------------------------------
# 2. mo2k-c19-porter-white-n (2x3 = 32x48, truck-nose)
# ---------------------------------------------------------------------------
def make_porter_white_n() -> Image.Image:
    cv = Canvas(32, 48)

    # Bottom-right contact shadow
    cv.vline(28, 10, 44, C("tarmac", 0))
    cv.vline(29, 12, 44, C("tarmac", 0))
    cv.hline(8, 28, 45, C("asphalt", 0))
    cv.hline(6, 29, 46, C("tarmac", 0))

    # Rear cargo bed wooden headboard slats & strapped boxes rising behind cab (y=2..12, x=5..27)
    cv.box(5, 2, 26, 12, C("wood", 1), C("cedar", 3))
    # 3/4 Top edge of wooden headboard & boxes (y=3..7)
    cv.rect(6, 3, 25, 5, C("cedar", 5))
    cv.hline(6, 25, 3, C("cedar", 6))
    # Horizontal oak/cedar cargo slats with vertical steel posts
    for sy in (5, 8, 10):
        cv.hline(6, 25, sy, C("wood", 2))
        cv.hline(6, 25, sy + 1, C("cedar", 5))
    for px in (9, 15, 22):
        cv.vline(px, 3, 11, C("steel", 3))
    # Taped cardboard parcel boxes visible behind slats (x=7..14 and x=17..24)
    cv.rect(7, 4, 13, 8, C("floorwood", 4))
    cv.hline(7, 13, 4, C("floorwood", 5))
    cv.vline(10, 4, 8, C("orange", 4))
    cv.rect(17, 5, 24, 9, C("cedar", 4))
    cv.hline(17, 24, 5, C("cedar", 6))
    cv.vline(20, 5, 9, C("orange", 4))
    # Cab-to-bed shadow seam
    cv.hline(5, 26, 12, C("coolwhite", 0))

    # 3/4 Flat Pearl-White Cab Roof (y=13..20, x=4..27 — 8px deep!)
    cv.box(4, 13, 27, 20, C("coolwhite", 0), C("white", 5))
    cv.hline(5, 24, 13, C("white", 6))
    cv.rect(5, 14, 17, 19, C("white", 6))
    cv.rect(18, 14, 23, 19, C("white", 5))
    cv.rect(24, 14, 26, 19, C("coolwhite", 3))
    # Stamped longitudinal roof ribs
    for rx in (10, 15, 21):
        cv.vline(rx, 15, 18, C("coolwhite", 3))
    cv.hline(5, 24, 20, C("white", 6))  # front roof brow highlight

    # Wide front windshield (y=21..30, x=5..26) + protruding truck side mirrors
    cv.vline(4, 21, 30, C("coolwhite", 2))
    cv.vline(27, 21, 30, C("coolwhite", 0))
    cv.box(5, 21, 26, 30, C("kuro", 0), C("glass", 2))
    cv.rect(6, 26, 25, 29, C("glass", 1))
    # Twin parallel diagonal glass reflections
    for y in range(22, 29):
        sh = 28 - y
        for gx in (7 + sh, 8 + sh):
            if 6 <= gx <= 25:
                cv.set(gx, y, C("glass", 6 if gx == 7 + sh else 5))
        gx2 = 13 + sh
        if 6 <= gx2 <= 25:
            cv.set(gx2, y, C("glass", 5))
            if gx2 + 1 <= 25:
                cv.set(gx2 + 1, y, C("glass", 4))
    # Rearview mirror, steering wheel & twin wipers
    cv.hline(14, 17, 22, C("kuro", 2))
    cv.hline(19, 23, 27, C("kuro", 2))
    cv.hline(19, 23, 28, C("kuro", 0))
    cv.hline(8, 13, 29, C("kuro", 0))
    cv.hline(17, 22, 29, C("kuro", 0))

    # Left & right protruding commercial side mirrors (x=1..3 & x=28..30, y=24..28)
    cv.hline(2, 4, 24, C("kuro", 0))
    cv.rect(1, 25, 3, 28, C("kuro", 0))
    cv.vline(2, 26, 27, C("kuro", 2))
    cv.hline(27, 29, 24, C("kuro", 0))
    cv.rect(28, 25, 30, 28, C("kuro", 0))
    cv.vline(29, 26, 27, C("kuro", 1))

    # White cab front panel (y=31..39, x=4..27)
    cv.box(4, 31, 27, 39, C("coolwhite", 0), C("white", 5))
    cv.hline(5, 25, 31, C("white", 6))
    cv.rect(5, 32, 19, 39, C("white", 5))
    cv.rect(20, 32, 26, 39, C("coolwhite", 3))
    cv.vline(9, 32, 39, C("coolwhite", 3))
    cv.vline(22, 32, 39, C("coolwhite", 2))
    # Chrome emblem & twin horizontal radiator grille slots
    cv.hline(15, 16, 34, C("steel", 5))
    cv.hline(10, 21, 36, C("kuro", 1))
    cv.hline(10, 21, 38, C("kuro", 1))
    # Vertical Korean Porter headlamp clusters (left x=5..8, right x=23..26, y=34..39)
    for lx0 in (5, 23):
        cv.rect(lx0, 34, lx0 + 3, 34, C("orange", 4))
        cv.rect(lx0, 35, lx0 + 3, 35, C("yellow", 4))
        cv.rect(lx0, 36, lx0 + 3, 39, C("coolwhite", 5))
        cv.rect(lx0 + 1, 36, lx0 + 2, 37, C("white", 6))
        cv.set(lx0 + 1, 38, C("glass", 5))

    # Dark commercial bumper + fog lamps + Korean YELLOW commercial plate (y=40..43)
    cv.box(4, 40, 27, 42, C("kuro", 0), C("kuro", 1))
    cv.hline(5, 10, 40, C("kuro", 2))
    cv.hline(21, 26, 40, C("kuro", 2))
    # Fog lamps
    cv.rect(6, 41, 7, 42, C("yellow", 5))
    cv.set(6, 41, C("white", 6))
    cv.rect(24, 41, 25, 42, C("yellow", 5))
    cv.set(24, 41, C("white", 6))
    # Korean commercial yellow license plate (x=11..20, y=40..42)
    cv.box(10, 40, 21, 42, C("kuro", 0), C("yellow", 4))
    cv.hline(11, 20, 40, C("yellow", 5))
    for dx in (12, 14, 17, 19):
        cv.set(dx, 41, C("kuro", 1))

    # Front left & right rubber tires (y=43..46)
    cv.rect(4, 43, 8, 45, C("kuro", 0))
    cv.vline(5, 43, 44, C("kuro", 2))
    cv.rect(23, 43, 27, 45, C("kuro", 0))
    cv.vline(24, 43, 44, C("kuro", 2))
    cv.hline(9, 22, 43, C("kuro", 0))
    cv.hline(9, 22, 44, C("asphalt", 0))
    return cv.im


# ---------------------------------------------------------------------------
# 3. mo2k-c19-courier-box-tr-s (5x2 = 80x32, truck-side)
# ---------------------------------------------------------------------------
def make_courier_box_tr_s() -> Image.Image:
    cv = Canvas(80, 32)
    draw_side_shadow(cv, 5, 77)

    # Underbody side guard rails & battery box
    cv.rect(26, 24, 47, 25, C("steel", 2))
    cv.hline(26, 47, 24, C("steel", 4))
    cv.vline(30, 23, 25, C("kuro", 1))
    cv.vline(43, 23, 25, C("kuro", 1))

    # High-cube enclosed parcel cargo box (x=3..50, y=2..23)
    # 3/4 Box Roof (y=2..8, 7px deep!)
    cv.hline(5, 49, 2, C("coolwhite", 1))
    for y in range(3, 9):
        lx = 4 if y >= 4 else 5
        cv.set(lx - 1, y, C("coolwhite", 1))
        cv.hline(lx, 49, y, C("white", 6) if y in (3, 8) else C("coolwhite", 5))
        cv.set(50, y, C("coolwhite", 2))
    # Transverse aluminum roof ribs on 3/4 top deck
    for rx in (12, 21, 30, 39, 46):
        cv.vline(rx, 3, 7, C("coolwhite", 4))
    # Branded teal corner header cap along roof front/top lip (y=8..9)
    cv.hline(4, 49, 8, C("teal", 4))
    cv.hline(4, 49, 9, C("teal", 3))

    # Rear roll-up shutter door recess visible on left 3/4 rear frame (x=3..6, y=4..23)
    cv.rect(3, 4, 6, 23, C("steel", 2))
    cv.vline(3, 4, 23, C("steel", 1))
    cv.vline(6, 8, 23, C("steel", 4))
    for sy in range(6, 22, 2):
        cv.hline(4, 5, sy, C("steel", 5))  # roll-up door slats
        cv.hline(4, 5, sy + 1, C("steel", 2))
    # Rear upper marker & lower tail/turn lamps
    cv.set(3, 5, C("red", 4))
    cv.rect(3, 21, 4, 23, C("red", 4))
    cv.set(4, 21, C("orange", 4))

    # Main branded box side wall (x=7..50, y=10..23)
    cv.rect(7, 10, 49, 22, C("white", 5))
    cv.hline(7, 49, 10, C("white", 6))
    cv.vline(50, 9, 23, C("coolwhite", 1))
    # Lower teal & vivid orange Korean courier livery bands
    cv.rect(7, 18, 49, 19, C("orange", 4))
    cv.hline(7, 49, 18, C("orange", 5))
    cv.rect(7, 20, 49, 22, C("teal", 2))
    cv.hline(7, 49, 23, C("teal", 1))

    # Bold teal + orange diagonal express parcel emblem / arrow on box side (x=11..32, y=11..17)
    for dy in range(6):
        sh = dy // 2
        cv.hline(12 + sh, 22 + sh, 11 + dy, C("teal", 3))
        cv.hline(23 + sh, 26 + sh, 11 + dy, C("orange", 4))
    # Crisp white speed chevron + mini cardboard parcel icon inside emblem
    cv.hline(14, 18, 13, C("white", 6))
    cv.hline(15, 19, 14, C("white", 6))
    cv.rect(28, 12, 32, 16, C("orange", 3))
    cv.rect(28, 12, 32, 13, C("orange", 5))
    cv.vline(30, 12, 15, C("white", 6))

    # Vertical panel seams & side cargo access door (x=36..45, y=11..21)
    for sx in (16, 26, 49):
        cv.vline(sx, 10, 17, C("coolwhite", 4))
    cv.box(36, 11, 45, 21, C("coolwhite", 2))
    cv.vline(43, 12, 20, C("steel", 4))  # stainless cam-lock bar
    cv.set(43, 16, C("kuro", 1))

    # Pearl-white Porter cab on right (x=51..76, y_top=6 so high box rises above cab!)
    draw_porter_cab_right(cv, "white", "coolwhite", x_cab=51, y_top=6, is_white=True)
    # Sculpted aerodynamic roof wind-deflector fairing mounted ATOP white cab (x=51..61, y=2..6)
    cv.hline(51, 53, 2, C("coolwhite", 1))
    for y in range(3, 7):
        fx1 = 54 + (y - 3) * 2
        cv.set(51, y, C("coolwhite", 2))
        cv.hline(52, min(61, fx1), y, C("white", 6) if y <= 4 else C("white", 5))
        cv.set(min(62, fx1 + 1), y, C("coolwhite", 1))
    cv.hline(52, 58, 5, C("teal", 3))  # matching teal courier accent on aero fairing
    # Cab door courier teal/orange accent decal
    cv.hline(54, 67, 20, C("teal", 3))
    cv.hline(54, 62, 21, C("orange", 4))

    # Wheels
    draw_wheel_9(cv, 19, 24, style="steel")
    draw_wheel_10(cv, 62, 24, style="steel")
    return cv.im


# ---------------------------------------------------------------------------
# 4. mo2k-c19-courier-box-tr-n (2x3 = 32x48, truck-nose — rear view facing away!)
# ---------------------------------------------------------------------------
def make_courier_box_tr_n() -> Image.Image:
    cv = Canvas(32, 48)

    # Bottom-right contact shadow
    cv.vline(29, 9, 44, C("tarmac", 0))
    cv.hline(7, 28, 45, C("asphalt", 0))
    cv.hline(5, 29, 46, C("tarmac", 0))

    # Front cab roof & side wing mirrors subtly peeking ahead of box (y=2..9)
    cv.rect(7, 2, 24, 4, C("coolwhite", 3))
    cv.hline(8, 23, 2, C("coolwhite", 1))
    # Protruding front cab wing mirrors on far left/right (y=7..11)
    cv.rect(1, 8, 2, 11, C("kuro", 0))
    cv.set(2, 7, C("kuro", 1))
    cv.rect(29, 8, 30, 11, C("kuro", 0))
    cv.set(29, 7, C("kuro", 1))

    # High-cube 3/4 White Box Roof (y=4..21, x=3..28 — 18px deep 3/4 top plane!)
    cv.box(3, 4, 28, 21, C("coolwhite", 1), C("coolwhite", 5))
    cv.rect(4, 5, 19, 20, C("white", 5))
    cv.hline(4, 22, 5, C("white", 6))
    cv.vline(4, 5, 20, C("white", 6))
    cv.rect(24, 5, 27, 20, C("coolwhite", 4))
    # Transverse corrugated aluminum roof ribs
    for ry in (8, 11, 14, 17):
        cv.hline(5, 26, ry, C("coolwhite", 3))
        cv.hline(5, 22, ry + 1, C("white", 6))
    # Rear top portal header beam with teal trim & red LED clearance markers (y=20..22)
    cv.hline(4, 27, 20, C("teal", 3))
    cv.hline(3, 28, 21, C("steel", 2))
    cv.set(5, 21, C("red", 4))
    cv.hline(14, 17, 21, C("red", 5))  # center high-mount brake lamp
    cv.set(26, 21, C("red", 4))

    # Crisp double rear container doors inside stainless portal frame (y=22..39, x=3..28)
    cv.box(3, 22, 28, 39, C("steel", 1), C("white", 5))
    cv.vline(4, 22, 39, C("steel", 4))
    cv.vline(27, 22, 39, C("steel", 2))
    # Shaded right door slightly cooler for 3D volume
    cv.rect(16, 23, 26, 38, C("coolwhite", 5))
    # Center rubber door seal & outer door hinges
    cv.vline(15, 22, 39, C("kuro", 1))
    cv.vline(16, 22, 39, C("coolwhite", 2))
    for hy in (25, 31, 36):
        cv.hline(4, 5, hy, C("steel", 2))
        cv.hline(26, 27, hy, C("steel", 1))

    # Teal & orange courier branding band across rear doors (y=27..32)
    cv.rect(5, 27, 14, 29, C("teal", 3))
    cv.rect(17, 27, 26, 29, C("teal", 2))
    cv.rect(5, 30, 14, 31, C("orange", 4))
    cv.rect(17, 30, 26, 31, C("orange", 3))
    # Crisp parcel box icon on left rear door
    cv.rect(7, 24, 10, 26, C("orange", 4))
    cv.vline(8, 24, 26, C("white", 6))

    # Vertical stainless steel cam-lock bars & handles on both rear doors (x=12 & x=19)
    for lx in (12, 19):
        cv.vline(lx, 23, 38, C("steel", 5))
        cv.set(lx, 23, C("steel", 2))
        cv.set(lx, 38, C("steel", 2))
        cv.hline(lx - 1, lx + 1, 33, C("kuro", 1))  # latch handle

    # Red/white reflective safety chevron tape at bottom of doors (y=38)
    for x in range(5, 27):
        if x in (15, 16):
            continue
        cv.set(x, 38, C("red", 4) if (x // 2) % 2 == 0 else C("white", 6))

    # Rear steel step bumper, red/amber taillights, and yellow commercial plate (y=40..43)
    cv.box(3, 40, 28, 42, C("kuro", 0), C("steel", 1))
    cv.hline(4, 27, 40, C("steel", 3))
    # Left taillight cluster (x=4..9, y=40..41): amber outer + red brake + white reverse
    cv.rect(4, 40, 5, 41, C("orange", 4))
    cv.rect(6, 40, 8, 41, C("red", 4))
    cv.set(7, 40, C("red", 5))
    cv.rect(9, 40, 9, 41, C("white", 6))
    # Right taillight cluster (x=22..27, y=40..41)
    cv.rect(22, 40, 22, 41, C("white", 6))
    cv.rect(23, 40, 25, 41, C("red", 4))
    cv.set(24, 40, C("red", 5))
    cv.rect(26, 40, 27, 41, C("orange", 4))

    # Commercial yellow license plate (x=12..19, y=40..42)
    cv.box(11, 40, 20, 42, C("kuro", 0), C("yellow", 4))
    cv.hline(12, 19, 40, C("yellow", 5))
    for dx in (13, 15, 17, 18):
        cv.set(dx, 41, C("kuro", 1))

    # Rear dual tires (y=43..45)
    cv.rect(4, 43, 9, 45, C("kuro", 0))
    cv.vline(5, 43, 44, C("kuro", 2))
    cv.vline(8, 43, 44, C("kuro", 2))
    cv.rect(22, 43, 27, 45, C("kuro", 0))
    cv.vline(23, 43, 44, C("kuro", 2))
    cv.vline(26, 43, 44, C("kuro", 1))
    cv.hline(10, 21, 43, C("kuro", 0))
    cv.hline(10, 21, 44, C("asphalt", 0))
    return cv.im


# ---------------------------------------------------------------------------
# 5. mo2k-c19-school-van-yl-s (5x2 = 80x32, truck-side)
# ---------------------------------------------------------------------------
def make_school_van_yl_s() -> Image.Image:
    cv = Canvas(80, 32)
    draw_side_shadow(cv, 5, 77)

    c_out = C("yellow", 0)
    c_deep = C("yellow", 1)
    c_sh = C("yellow", 2)
    c_mid = C("yellow", 3)
    c_main = C("yellow", 4)
    c_hi = C("yellow", 5)

    # Monocoque Staria Kinder / Starex yellow shuttle minivan body facing right (x=4..76, y=4..25)
    # 3/4 Roof Deck (y=4..10, 7px deep!)
    cv.hline(9, 61, 4, C("yellow", 1))
    for y in range(5, 11):
        lx = 6 if y >= 6 else 7
        ws_l = 62 + (y - 5) // 2
        ws_r = 64 + (y - 5) + (1 if y >= 9 else 0)
        cv.set(lx - 1, y, c_out)
        cv.hline(lx, ws_l - 1, y, c_hi if y in (5, 10) else c_main)
        if y in (7, 8):
            cv.hline(lx + 3, ws_l - 3, y, c_mid)  # stamped minivan roof ribs
        # Sloped 3/4 Staria windshield
        cv.set(ws_l, y, c_mid)
        for wx in range(ws_l + 1, ws_r + 1):
            g = C("glass", 2) if y <= 8 else C("glass", 1)
            if (wx + y) % 5 in (0, 1) and y <= 9:
                g = C("glass", 5)
            cv.set(wx, y, g)
        cv.set(ws_r + 1, y, C("kuro", 0))

    # Twin flashing rooftop child-safety warning beacons (rear red/amber & front red/amber, y=2..4)
    # Rear pod (x=10..15)
    cv.rect(10, 3, 15, 4, C("kuro", 1))
    cv.rect(10, 2, 12, 3, C("red", 4))
    cv.set(11, 2, C("red", 5))
    cv.rect(13, 2, 15, 3, C("orange", 4))
    cv.set(14, 2, C("yellow", 5))
    # Front lightbar pod (x=55..61)
    cv.rect(55, 3, 61, 4, C("kuro", 1))
    cv.rect(55, 2, 57, 3, C("red", 4))
    cv.set(56, 2, C("red", 5))
    cv.set(58, 2, C("white", 6))
    cv.rect(59, 2, 61, 3, C("orange", 4))
    cv.set(60, 2, C("yellow", 5))

    # Main van side & smooth 1px-step Staria bullet nose (y=11..25)
    for y in range(11, 26):
        lx = 5 if y <= 13 else 4
        rx = min(76, 71 + (y - 10))
        cv.set(lx, y, c_out)
        fill = c_main
        if y == 18:
            fill = c_hi
        elif y in (21, 22):
            fill = c_mid
        elif y >= 23:
            fill = c_sh
        cv.hline(lx + 1, rx - 1, y, fill)
        if y <= 13:
            cv.hline(rx - 3, rx - 1, y, C("glass", 1))  # continuous panoramic windshield slope
        cv.set(rx, y, c_out)

    # Flush dark-tinted panoramic passenger & driver windows (y=11..17, x=7..65)
    cv.box(7, 11, 65, 17, C("kuro", 0), C("glass", 1))
    # Split into 3 wide passenger bays + driver window
    tint_window_glint(cv, 8, 12, 22, 16, dark=True)
    tint_window_glint(cv, 25, 12, 39, 16, dark=True)
    tint_window_glint(cv, 42, 12, 51, 16, dark=True)
    tint_window_glint(cv, 54, 12, 64, 16, dark=True)
    for px in (23, 24, 40, 41, 52, 53):
        cv.vline(px, 11, 17, C("kuro", 0))

    # Black side wing mirror (x=65..68, y=14..17)
    cv.rect(65, 14, 67, 17, C("kuro", 0))
    cv.set(66, 15, C("kuro", 2))

    # Korean school bus safety waist stripe (black/white hazard accent + red STOP '정지' sign!)
    cv.hline(6, 70, 19, C("white", 6))
    cv.hline(6, 70, 20, C("orange", 3))
    # Sliding passenger door track & vertical door seams
    cv.hline(9, 25, 18, C("kuro", 1))
    cv.vline(25, 18, 24, c_sh)
    cv.vline(41, 18, 24, c_sh)
    cv.vline(53, 18, 24, c_sh)
    cv.hline(37, 39, 19, C("kuro", 1))  # sliding door handle
    cv.hline(55, 57, 19, C("kuro", 1))  # driver door handle

    # Iconic Korean red swing-out '정지' STOP paddle behind driver door (x=49..52, y=17..20)
    cv.rect(49, 17, 52, 20, C("red", 4))
    cv.set(49, 17, C("red", 2))
    cv.set(52, 20, C("red", 2))
    cv.hline(50, 51, 18, C("white", 6))

    # Rear vertical Staria LED taillight (x=4..5, y=12..21)
    cv.rect(4, 12, 5, 21, C("red", 4))
    cv.vline(5, 13, 16, C("red", 5))
    cv.set(5, 18, C("orange", 4))

    # Futuristic Staria front horizontal LED DRL light bar & lower grille/headlamps
    cv.hline(72, 76, 16, C("white", 6))
    cv.set(71, 16, C("yellow", 5))
    cv.rect(73, 18, 75, 21, C("coolwhite", 5))
    cv.set(74, 19, C("white", 6))
    cv.rect(71, 22, 76, 25, C("kuro", 1))
    cv.hline(5, 71, 24, C("kuro", 1))

    # Minivan alloy wheels
    draw_wheel_10(cv, 19, 24, style="alloy")
    draw_wheel_10(cv, 60, 24, style="alloy")
    return cv.im


# ---------------------------------------------------------------------------
# 6. mo2k-c19-cargo-van-white-s (5x2 = 80x32, truck-side — FACING LEFT!)
# ---------------------------------------------------------------------------
def make_cargo_van_white_s() -> Image.Image:
    """
    Sleek pearl-white modern urban utility cargo van (Staria Cargo) FACING LEFT.
    We author directly in left-facing coordinates so top-left lighting (sunlit roof top-left,
    bottom-right shadow) stays 100% consistent without flipping light direction!
    """
    cv = Canvas(80, 32)
    draw_side_shadow(cv, 5, 77)

    c_out = C("coolwhite", 0)
    c_sh = C("coolwhite", 2)
    c_panel = C("coolwhite", 3)
    c_mid = C("coolwhite", 4)
    c_main = C("white", 5)
    c_hi = C("white", 6)

    # 3/4 Expansive Pearl-White Cargo Van Roof (y=4..10, x=17..74 — 7px deep!)
    cv.hline(18, 72, 4, C("coolwhite", 1))
    for y in range(5, 11):
        rx = 74 if y >= 6 else 73
        ws_r = 17 - (y - 5) // 2
        ws_l = 15 - (y - 5) - (1 if y >= 9 else 0)
        # Left-facing sloped 3/4 Staria panoramic windshield (x=ws_l..ws_r)
        cv.set(ws_l - 1, y, C("kuro", 0))
        for wx in range(ws_l, ws_r):
            g = C("glass", 2) if y <= 8 else C("glass", 1)
            if (wx + y) % 5 in (1, 2) and y <= 9:
                g = C("glass", 6 if wx == ws_l + 1 else 5)
            cv.set(wx, y, g)
        cv.set(ws_r, y, c_mid)
        # Roof plane to rear right
        cv.hline(ws_r + 1, rx - 1, y, c_hi if y in (5, 10) else c_main)
        if y in (7, 8):
            cv.hline(ws_r + 4, rx - 4, y, c_mid)  # stamped longitudinal roof ribs
        cv.set(rx, y, c_out)

    # Sleek left-facing 1px-step bullet nose & long panel-van body (y=11..25, x=4..75)
    for y in range(11, 26):
        lx = max(4, 9 - (y - 10))
        rx = 74 if y <= 12 else 75
        cv.set(lx, y, c_out)
        fill = c_main
        if y == 18:
            fill = c_hi
        elif y in (21, 22):
            fill = c_mid
        elif y >= 23:
            fill = c_sh
        cv.hline(lx + 1, rx - 1, y, fill)
        if y <= 13:
            cv.hline(lx + 1, lx + 3, y, C("glass", 1))
        cv.set(rx, y, c_out)

    # Driver side cab window (x=15..29, y=10..17 — low Staria beltline dip at front!)
    cv.box(15, 11, 29, 17, C("kuro", 1))
    tint_window_glint(cv, 16, 12, 28, 16, dark=False)
    # Tapered front A-pillar glass corner (x=11..14, y=12..17)
    for y in range(12, 18):
        cv.hline(max(11, 15 - (y - 11)), 14, y, C("glass", 1))
        cv.set(max(10, 14 - (y - 11)), y, C("kuro", 1))

    # Left side wing mirror (x=12..14, y=14..17)
    cv.rect(12, 14, 14, 17, C("kuro", 0))
    cv.set(13, 15, C("kuro", 2))

    # Blinded steel cargo panels (recessed stamped window blanks at x=33..50 & x=53..71, y=11..16)
    for bx0, bx1 in ((33, 50), (53, 71)):
        cv.hline(bx0, bx1, 11, c_panel)
        cv.vline(bx0, 11, 16, c_panel)
        cv.hline(bx0 + 1, bx1, 16, c_hi)
        cv.vline(bx1, 12, 16, c_hi)
        cv.rect(bx0 + 1, 12, bx1 - 1, 15, C("coolwhite", 5))

    # Sliding side cargo door seams (x=31..51) + dark sliding door rail track (x=51..71, y=17)
    cv.vline(30, 11, 23, c_panel)  # cab door rear seam
    cv.vline(51, 11, 23, c_panel)  # sliding cargo door rear seam
    cv.hline(51, 71, 17, C("kuro", 1))  # exposed sliding door guide rail!
    cv.hline(51, 71, 18, c_sh)
    # Door handles (cab door & sliding cargo door)
    cv.hline(26, 28, 19, C("kuro", 1))
    cv.hline(33, 35, 19, C("kuro", 1))

    # Subtle grey/blue modern commercial body accent crease + lower dark rocker guard
    cv.hline(12, 73, 21, c_panel)
    cv.hline(8, 74, 24, C("kuro", 1))

    # Futuristic left-facing Staria horizontal LED DRL bar + vertical cube headlamps
    cv.hline(4, 8, 15, C("white", 6))
    cv.set(9, 15, C("glass", 6))
    cv.rect(4, 17, 7, 20, C("kuro", 1))
    cv.rect(5, 17, 6, 19, C("coolwhite", 5))
    cv.set(5, 18, C("white", 6))
    cv.rect(4, 22, 9, 25, C("kuro", 1))

    # Tall vertical pixel-LED rear taillight column on right rear (x=74..75, y=11..21)
    cv.rect(74, 11, 75, 21, C("red", 4))
    cv.vline(74, 12, 16, C("red", 5))
    cv.set(74, 18, C("orange", 4))
    cv.set(74, 19, C("white", 6))

    # Commercial stamped steel wheels (front left x=19, rear right x=60)
    draw_wheel_10(cv, 19, 24, style="steel")
    draw_wheel_10(cv, 60, 24, style="steel")
    return cv.im


# ---------------------------------------------------------------------------
# 7. mo2k-c19-foodtruck-taco-s (5x2 = 80x32, truck-side)
# ---------------------------------------------------------------------------
def make_foodtruck_taco_s() -> Image.Image:
    cv = Canvas(80, 32)
    draw_side_shadow(cv, 5, 77)

    # Pastel-mint & warm cedar wood street food truck facing right (x=4..76, y=2..30)
    # High food-box (x=4..52, y=3..24) + cute mint cab (x=53..76, y=6..25)

    # 3/4 Mint Box Roof (y=3..8, x=5..52 — 6px deep!)
    cv.hline(6, 51, 3, C("teal", 1))
    for y in range(4, 9):
        cv.set(4, y, C("teal", 1))
        cv.hline(5, 51, y, C("teal", 5) if y in (4, 8) else C("teal", 4))
        cv.set(52, y, C("teal", 2))

    # Rooftop stainless exhaust vent hood (x=8..15, y=2..5) & glowing night-market marquee sign (x=21..45, y=1..5)
    cv.box(8, 2, 15, 5, C("steel", 1), C("steel", 4))
    cv.hline(9, 14, 2, C("steel", 5))
    cv.hline(9, 14, 4, C("kuro", 1))
    # Festive wooden/coral marquee signboard with warm Edison bulb dots
    cv.box(21, 1, 45, 5, C("wood", 1), C("wood", 2))
    cv.hline(22, 44, 2, C("orange", 4))
    for bx in range(23, 44, 3):
        cv.set(bx, 3, C("yellow", 5))
        cv.set(bx + 1, 3, C("cream", 6))

    # Main mint food-box body (x=4..52, y=9..24)
    cv.box(4, 9, 52, 24, C("teal", 1), C("teal", 4))
    cv.rect(5, 9, 10, 19, C("teal", 4))
    cv.vline(5, 9, 23, C("teal", 5))
    # Warm natural cedar wood-slat lower wainscoting (y=20..23, x=5..51)
    cv.rect(5, 20, 51, 23, C("cedar", 4))
    cv.hline(5, 51, 20, C("cedar", 6))
    for wx in range(8, 50, 4):
        cv.vline(wx, 21, 23, C("wood", 2))
    cv.rect(4, 21, 5, 23, C("red", 4))  # rear taillight

    # Lifted side serving hatch canopy with coral-orange & cream-white stripes (x=10..47, y=7..10)
    cv.hline(10, 47, 7, C("wood", 2))
    for x in range(10, 48):
        stripe = ((x - 10) // 3) % 2 == 0
        top_c = C("orange", 4) if stripe else C("cream", 6)
        bot_c = C("red", 3) if stripe else C("cream", 4)
        cv.set(x, 8, top_c)
        cv.set(x, 9, top_c)
        cv.set(x, 10, bot_c)  # scalloped striped awning rim!
    # Hydraulic gas-strut arms propping hatch open
    cv.vline(11, 10, 13, C("steel", 4))
    cv.vline(46, 10, 13, C("steel", 4))

    # Warm glowing kitchen interior & chalkboard menu (x=12..45, y=11..17)
    cv.box(11, 11, 46, 17, C("wood", 1), C("cream", 5))
    cv.hline(12, 45, 11, C("yellow", 5))  # warm under-awning LED strip!
    cv.rect(12, 12, 45, 16, C("cream", 6))
    # Dark chalkboard menu on left inside window (x=13..20, y=12..16)
    cv.rect(13, 12, 20, 16, C("kuro", 1))
    cv.hline(14, 18, 13, C("yellow", 5))
    cv.hline(14, 19, 15, C("white", 5))
    # Stainless grill hood, taco/skewer trays & warm food pans inside (x=22..44)
    cv.rect(22, 12, 34, 13, C("steel", 4))
    cv.rect(23, 15, 28, 16, C("orange", 4))  # golden tacos
    cv.set(25, 15, C("green", 4))  # cilantro/lime garnish
    cv.set(27, 15, C("red", 4))  # salsa
    cv.rect(31, 14, 36, 16, C("steel", 5))  # stainless prep bain-marie
    # Small menu hanging board on right (x=39..44, y=12..15)
    cv.rect(39, 12, 44, 15, C("wood", 2))
    cv.hline(40, 43, 13, C("orange", 4))
    cv.hline(40, 42, 14, C("cream", 6))

    # Fold-out cedar wood customer serving counter shelf + condiment bottles (x=9..48, y=18..19)
    cv.hline(9, 48, 18, C("cedar", 6))
    cv.hline(9, 48, 19, C("wood", 2))
    # Tiny red hot-sauce & yellow mustard squeeze bottles on counter!
    cv.vline(14, 16, 17, C("red", 4))
    cv.vline(16, 16, 17, C("yellow", 4))
    cv.rect(41, 16, 42, 17, C("white", 6))  # napkin holder

    # Charming pastel-mint cab on right (x=53..76, y=6..25)
    cv.hline(54, 64, 6, C("teal", 1))
    for y in range(7, 12):
        ws_l = 64 + (y - 7) // 2
        ws_r = 66 + (y - 7)
        cv.set(53, y, C("teal", 1))
        cv.hline(54, ws_l - 1, y, C("teal", 5) if y in (7, 11) else C("teal", 4))
        for wx in range(ws_l, ws_r + 1):
            cv.set(wx, y, C("glass", 5) if (wx + y) % 4 == 0 else C("glass", 2))
        cv.set(ws_r + 1, y, C("kuro", 0))
    for y in range(12, 25):
        rx = min(76, 72 + (y - 11))
        cv.set(53, y, C("teal", 1))
        col = C("teal", 5) if y == 18 else (C("teal", 4) if y <= 20 else C("teal", 3))
        cv.hline(54, rx - 1, y, col)
        cv.set(rx, y, C("teal", 1))
    # Cream waist stripe on cab
    cv.hline(54, 73, 19, C("cream", 5))
    # Cab door window & mirror
    cv.box(55, 12, 65, 17, C("kuro", 1))
    tint_window_glint(cv, 56, 13, 64, 16, dark=False)
    cv.rect(66, 14, 68, 17, C("kuro", 0))
    cv.set(67, 15, C("steel", 5))
    # Cute round retro cream/warm headlamp + chrome bumper
    cv.rect(73, 17, 75, 20, C("yellow", 5))
    cv.set(74, 18, C("white", 6))
    cv.set(73, 16, C("orange", 4))
    cv.rect(71, 22, 76, 24, C("steel", 4))
    cv.hline(71, 76, 24, C("steel", 2))

    # Retro whitewall wheels
    draw_wheel_10(cv, 19, 24, style="whitewall")
    draw_wheel_10(cv, 62, 24, style="whitewall")
    return cv.im


# ---------------------------------------------------------------------------
# 8. mo2k-c19-foodtruck-caf-s (5x2 = 80x32, truck-side — FACING LEFT!)
# ---------------------------------------------------------------------------
def make_foodtruck_caf_s() -> Image.Image:
    """
    Vibrant mustard-yellow & espresso-brown mobile coffee & hotdog food truck FACING LEFT
    with 3D rooftop coffee-cup emblem and warm glowing serving counter window.
    """
    cv = Canvas(80, 32)
    draw_side_shadow(cv, 5, 77)

    # Mustard-yellow cab on LEFT (x=4..27, y=6..25)
    cv.hline(16, 26, 6, C("yellow", 0))
    for y in range(7, 12):
        ws_r = 16 - (y - 7) // 2
        ws_l = 14 - (y - 7)
        cv.set(ws_l - 1, y, C("kuro", 0))
        for wx in range(ws_l, ws_r + 1):
            cv.set(wx, y, C("glass", 5) if (wx + y) % 4 == 1 else C("glass", 2))
        cv.hline(ws_r + 1, 26, y, C("yellow", 5) if y in (7, 11) else C("yellow", 4))
        cv.set(27, y, C("yellow", 0))

    for y in range(12, 25):
        lx = max(4, 8 - (y - 11))
        cv.set(lx, y, C("yellow", 0))
        col = C("yellow", 5) if y == 18 else (C("yellow", 4) if y <= 20 else C("orange", 3))
        cv.hline(lx + 1, 26, y, col)
        cv.set(27, y, C("yellow", 0))

    # Espresso-brown cab waist stripe & retro round headlamp
    cv.hline(7, 26, 19, C("wood", 2))
    cv.hline(7, 26, 20, C("red", 3))
    cv.box(15, 12, 25, 17, C("kuro", 1))
    tint_window_glint(cv, 16, 13, 24, 16, dark=False)
    cv.rect(12, 14, 14, 17, C("kuro", 0))
    cv.set(13, 15, C("steel", 5))
    cv.rect(5, 17, 7, 20, C("yellow", 5))
    cv.set(6, 18, C("white", 6))
    cv.set(7, 16, C("orange", 4))
    cv.rect(4, 22, 9, 24, C("wood", 1))
    cv.hline(4, 9, 22, C("steel", 4))

    # High Mustard-Yellow Cafe Box on RIGHT (x=28..75, y=4..24)
    # 3/4 Box Roof (y=4..9, 6px deep!)
    cv.hline(29, 74, 4, C("yellow", 1))
    for y in range(5, 10):
        cv.set(28, y, C("yellow", 1))
        cv.hline(29, 74, y, C("yellow", 5) if y in (5, 9) else C("yellow", 4))
        if y == 7:
            cv.hline(31, 72, y, C("yellow", 3))
        cv.set(75, y, C("yellow", 0))

    # Iconic 3D Rooftop Espresso Coffee-Cup Sculpture & Hotdog Sign Wings
    # Left & right low espresso-brown menu sign wings (leaving clean sky around cup!)
    cv.box(34, 3, 42, 6, C("wood", 0), C("wood", 1))
    cv.hline(36, 40, 4, C("orange", 4))  # hotdog motif
    cv.hline(36, 40, 5, C("yellow", 5))
    cv.box(58, 3, 68, 6, C("wood", 0), C("wood", 1))
    cv.hline(60, 66, 4, C("yellow", 5))
    cv.hline(60, 64, 5, C("cream", 5))
    # Giant 3D white porcelain coffee cup & saucer at center (x=44..56, y=1..6)
    cv.hline(44, 54, 6, C("coolwhite", 2))
    cv.hline(45, 53, 5, C("white", 6))  # porcelain saucer
    cv.box(46, 1, 52, 5, C("coolwhite", 1), C("white", 6))
    cv.hline(47, 51, 1, C("white", 5))
    cv.hline(47, 51, 2, C("wood", 2))  # rich dark espresso surface in 3/4 oval!
    cv.rect(47, 3, 50, 4, C("white", 6))
    cv.vline(51, 3, 4, C("coolwhite", 4))
    # Crisp C-shaped porcelain handle on right (x=53..55, y=2..4)
    cv.hline(53, 54, 2, C("coolwhite", 2))
    cv.set(55, 3, C("coolwhite", 2))
    cv.set(54, 3, C("white", 6))
    cv.hline(53, 54, 4, C("coolwhite", 2))
    # Warm rising aroma steam wisps
    cv.set(48, 0, C("cream", 5))
    cv.set(50, 0, C("cream", 6))

    # Main mustard cafe box wall (x=28..75, y=10..24)
    cv.box(28, 10, 75, 24, C("yellow", 0), C("yellow", 4))
    cv.vline(29, 10, 23, C("yellow", 5))
    # Lower espresso-brown & hotdog-crimson trim bands (y=20..24)
    cv.hline(29, 74, 20, C("red", 3))
    cv.rect(29, 21, 74, 23, C("wood", 2))
    cv.hline(29, 74, 21, C("wood", 3))
    # Rear lights on right edge (x=74..75, y=21..23)
    cv.rect(74, 21, 75, 23, C("red", 4))
    cv.set(74, 21, C("orange", 4))

    # Espresso-brown awning hood over glowing serving counter window (x=33..69, y=8..10)
    cv.box(33, 8, 69, 10, C("wood", 0), C("wood", 2))
    for x in range(34, 69, 2):
        cv.set(x, 9, C("orange", 4))

    # Glowing cafe & hotdog serving counter window (x=34..68, y=11..17)
    cv.box(34, 11, 68, 17, C("wood", 1), C("cream", 6))
    cv.hline(35, 67, 11, C("yellow", 5))  # warm interior pendant glow
    # Gleaming 2-group chrome espresso machine (x=36..43, y=13..17)
    cv.box(36, 13, 43, 17, C("steel", 2), C("steel", 5))
    cv.hline(37, 42, 13, C("steel", 6))
    cv.set(38, 15, C("kuro", 1))  # portafilter 1
    cv.set(41, 15, C("kuro", 1))  # portafilter 2
    cv.set(37, 12, C("white", 6))  # stacked espresso cups on warmer!
    cv.set(40, 12, C("white", 6))
    # Warm glass hotdog roller / bun display case (x=47..56, y=14..17)
    cv.box(47, 14, 56, 17, C("wood", 2), C("yellow", 5))
    cv.hline(48, 55, 15, C("red", 4))  # grilled hotdogs!
    cv.hline(48, 54, 16, C("orange", 4))
    # Dark espresso menu board on right inside window (x=59..66, y=12..16)
    cv.rect(59, 12, 66, 16, C("wood", 0))
    cv.hline(60, 64, 13, C("yellow", 5))
    cv.hline(60, 65, 15, C("cream", 5))

    # Rich walnut fold-out serving counter ledge + paper coffee cup (x=32..70, y=18..19)
    cv.hline(32, 70, 18, C("cedar", 5))
    cv.hline(32, 70, 19, C("wood", 1))
    cv.rect(45, 16, 46, 17, C("white", 6))  # takeaway coffee cup with brown sleeve
    cv.set(45, 17, C("cedar", 4))

    # Wheels
    draw_wheel_10(cv, 17, 24, style="whitewall")
    draw_wheel_10(cv, 60, 24, style="whitewall")
    return cv.im


# ---------------------------------------------------------------------------
# 9. mo2k-c19-camper-van-rv-s (5x2 = 80x32, truck-side)
# ---------------------------------------------------------------------------
def make_camper_van_rv_s() -> Image.Image:
    cv = Canvas(80, 32)
    draw_side_shadow(cv, 5, 77)

    # Rear-mounted spare tire & black ladder on left back of RV (x=3..5, y=11..22)
    cv.vline(5, 9, 22, C("kuro", 1))
    cv.rect(3, 14, 5, 20, C("kuro", 0))
    cv.vline(4, 15, 19, C("kuro", 2))

    # Raised fiberglass pop-top sleeper pod on roof (x=19..49, y=2..7)
    cv.hline(21, 47, 2, C("coolwhite", 1))
    cv.box(20, 3, 48, 5, C("coolwhite", 1), C("white", 6))
    cv.hline(21, 47, 4, C("white", 5))
    cv.hline(20, 48, 5, C("coolwhite", 3))
    # Breathable tan/terracotta canvas sleeper bellows + mesh zip window (y=5..7)
    cv.rect(21, 5, 47, 7, C("cream", 4))
    cv.vline(20, 5, 7, C("cream", 1))
    cv.vline(48, 5, 7, C("cream", 1))
    cv.rect(27, 5, 39, 6, C("kuro", 2))  # mesh ventilation window in pop-top
    cv.hline(27, 39, 5, C("brick", 4))

    # Main 3/4 RV Roof Deck (y=5..10, x=6..63) + Rooftop Solar Panel Strip (x=7..18, y=5..8)
    for y in range(6, 11):
        ws_l = 62 + (y - 6) // 2
        ws_r = 66 + (y - 6)
        cv.set(6, y, C("coolwhite", 1))
        cv.hline(7, ws_l - 1, y, C("white", 6) if y in (6, 10) else C("white", 5))
        # Angled 3/4 cab windshield
        for wx in range(ws_l, ws_r + 1):
            cv.set(wx, y, C("glass", 5) if (wx + y) % 5 == 0 else C("glass", 2))
        cv.set(ws_r + 1, y, C("kuro", 0))

    # Monocrystalline rooftop solar panel array on rear roof (x=7..18, y=5..8)
    cv.box(7, 5, 18, 8, C("steel", 4), C("navy", 1))
    for sx in (10, 13, 16):
        cv.vline(sx, 6, 7, C("steel", 3))
    cv.hline(8, 17, 6, C("glass", 2))

    # Side-mounted retractable cassette awning box along upper roof rail (x=13..51, y=9..10)
    cv.box(13, 9, 51, 10, C("coolwhite", 2), C("white", 6))
    cv.hline(14, 50, 9, C("steel", 5))
    cv.set(13, 9, C("kuro", 1))
    cv.set(51, 9, C("kuro", 1))

    # Main pearl-white & terracotta camper van body (x=5..76, y=11..25)
    for y in range(11, 26):
        rx = min(76, 72 + (y - 10))
        cv.set(5, y, C("coolwhite", 1))
        if y <= 18:
            col = C("white", 6) if y == 18 else C("white", 5)
        elif y <= 20:
            col = C("brick", 5)  # warm terracotta upper stripe!
        elif y <= 23:
            col = C("brick", 4)  # terracotta lower body!
        else:
            col = C("kuro", 1)  # rugged off-road black rocker cladding
        cv.hline(6, rx - 1, y, col)
        if y <= 12:
            cv.hline(rx - 3, rx - 1, y, C("glass", 1))
        cv.set(rx, y, C("brick", 1) if y >= 19 else C("coolwhite", 0))

    # Adventure diagonal ochre/terracotta mountain graphic on side (x=14..26, y=16..19)
    for step in range(6):
        cv.hline(15 + step, 22 + step, 19 - step // 2, C("rooftile", 4))
        cv.set(15 + step, 18 - step // 2, C("brick", 3))

    # Living cabin panoramic window with warm interior lamp glow (x=24..39, y=12..17)
    cv.box(24, 12, 39, 17, C("kuro", 1), C("glass", 1))
    tint_window_glint(cv, 25, 13, 38, 16, dark=True)
    # Warm camper curtain/table lamp glow peeking inside bottom of window
    cv.hline(26, 29, 15, C("yellow", 4))
    cv.hline(26, 30, 16, C("orange", 4))

    # Rear sleeping berth window (x=8..16, y=12..16)
    cv.box(8, 12, 16, 16, C("kuro", 1), C("glass", 1))
    tint_window_glint(cv, 9, 13, 15, 15, dark=True)

    # Camper side habitation entry door with porthole window & step (x=42..49, y=11..23)
    cv.box(42, 11, 49, 23, C("coolwhite", 2))
    cv.box(44, 12, 47, 16, C("kuro", 1), C("glass", 2))
    cv.set(45, 13, C("glass", 5))
    cv.set(43, 18, C("kuro", 1))  # door latch
    # External fridge louver vents & shore-power hatch (x=18..22, y=18..21)
    cv.rect(18, 13, 21, 15, C("coolwhite", 3))
    cv.set(19, 20, C("white", 5))

    # Cab driver door window & wing mirror (x=53..65, y=11..17)
    cv.vline(51, 11, 23, C("coolwhite", 2))
    cv.box(53, 11, 64, 17, C("kuro", 1))
    tint_window_glint(cv, 54, 12, 63, 16, dark=False)
    cv.rect(65, 14, 67, 17, C("kuro", 0))
    cv.set(66, 15, C("kuro", 2))
    cv.hline(54, 56, 19, C("kuro", 1))

    # Rear taillights & rugged front LED headlamps + bull-bar bumper
    cv.rect(5, 19, 6, 22, C("red", 4))
    cv.set(6, 19, C("orange", 4))
    cv.rect(73, 16, 75, 19, C("coolwhite", 5))
    cv.set(74, 17, C("white", 6))
    cv.set(73, 16, C("orange", 4))
    cv.rect(71, 21, 76, 25, C("kuro", 1))
    cv.hline(72, 76, 21, C("kuro", 2))
    cv.set(74, 23, C("yellow", 4))

    # Rugged all-terrain alloy wheels
    draw_wheel_10(cv, 20, 24, style="alloy")
    draw_wheel_10(cv, 60, 24, style="alloy")
    return cv.im


# ---------------------------------------------------------------------------
# 10. mo2k-c19-garbage-truck-s (5x2 = 80x32, truck-side)
# ---------------------------------------------------------------------------
def make_garbage_truck_s() -> Image.Image:
    cv = Canvas(80, 32)
    draw_side_shadow(cv, 5, 77)

    # Underbody hydraulic tank & heavy chassis rail (x=30..50, y=23..25)
    cv.box(31, 23, 42, 25, C("steel", 1), C("steel", 3))
    cv.hline(32, 41, 23, C("steel", 4))
    cv.rect(44, 23, 51, 25, C("kuro", 1))

    # Hydraulic gap & silver ejector column between cab and compactor (x=51..53, y=8..23)
    cv.rect(51, 8, 53, 23, C("kuro", 1))
    cv.vline(52, 9, 22, C("steel", 4))

    # Emerald-Green Ribbed Compactor Body (x=15..50, y=3..23)
    # 3/4 Curved/Ribbed Emerald Compactor Roof (y=3..9, 7px deep!)
    cv.hline(16, 49, 3, C("green", 0))
    for y in range(4, 10):
        cv.set(15, y, C("green", 0))
        col = C("green", 5) if y in (4, 9) else C("green", 4)
        cv.hline(16, 49, y, col)
        cv.set(50, y, C("green", 1))
    # Structural reinforcement ribs across 3/4 top plane
    for rx in (22, 30, 38, 45):
        cv.vline(rx, 4, 8, C("green", 3))
        cv.vline(rx + 1, 4, 8, C("green", 5))

    # Vertical emerald-green compactor wall with crisp white municipal sanitation band (y=10..22)
    cv.box(15, 10, 50, 22, C("green", 0), C("green", 3))
    cv.hline(16, 49, 10, C("green", 4))
    cv.rect(16, 19, 49, 21, C("green", 2))
    # Crisp white municipal ecological waist band (y=15..17)
    cv.rect(16, 15, 49, 17, C("white", 6))
    cv.hline(16, 49, 17, C("coolwhite", 4))
    # Green eco-circle motif on white band
    cv.rect(32, 15, 35, 17, C("green", 4))
    cv.set(33, 16, C("white", 6))
    # External vertical steel stiffening ribs along compactor wall
    for rx in (22, 30, 38, 45):
        cv.vline(rx, 10, 21, C("green", 1))
        cv.vline(rx + 1, 10, 21, C("green", 4))
        cv.set(rx + 1, 16, C("coolwhite", 5))

    # Angled Rear Tailgate Hopper & Bin-Lifter Mechanism (x=3..15, y=4..24)
    for y in range(4, 24):
        lx = max(3, 11 - (y - 4) // 2)
        cv.set(lx, y, C("green", 0))
        fill = C("green", 4) if y <= 9 else (C("green", 3) if y <= 17 else C("green", 2))
        cv.hline(lx + 1, 14, y, fill)
    cv.vline(15, 4, 22, C("green", 0))

    # Dark recessed rear loading hopper mouth (x=4..9, y=14..21)
    for y in range(14, 22):
        lx = max(4, 10 - (y - 4) // 2)
        cv.hline(lx, 9, y, C("kuro", 1) if y <= 17 else C("kuro", 0))
    # Compressed refuse bags hint inside hopper mouth
    cv.rect(5, 18, 8, 20, C("coolwhite", 3))
    cv.set(6, 19, C("orange", 4))

    # Heavy diagonal silver/yellow hydraulic lift arm & bin comb on rear hopper
    for step in range(9):
        hx = 13 - step // 2
        hy = 7 + step
        cv.set(hx, hy, C("steel", 5))
        cv.set(hx + 1, hy, C("steel", 2))
    # Yellow/black safety hazard chevron bar + steel rear operator step + work lights
    for x in range(6, 15):
        cv.set(x, 22, C("yellow", 4) if x % 2 == 0 else C("kuro", 1))
    cv.rect(3, 23, 7, 24, C("steel", 3))  # operator riding step
    cv.hline(3, 7, 23, C("steel", 5))
    cv.set(12, 5, C("orange", 4))  # upper rear amber strobe
    cv.rect(4, 21, 5, 22, C("red", 4))

    # Crisp White Municipal Cab on right (x=54..76, y_top=5 so emerald compactor looms higher!)
    draw_porter_cab_right(cv, "white", "coolwhite", x_cab=54, y_top=5, is_white=True)
    # Municipal emerald-green stripe across cab door (y=19..20)
    cv.hline(56, 71, 19, C("green", 4))
    cv.hline(56, 71, 20, C("green", 3))
    # Glowing amber municipal roof beacon mounted cleanly atop white cab roof (x=58..61, y=3..5)
    cv.hline(58, 61, 5, C("kuro", 1))
    cv.rect(58, 3, 61, 4, C("orange", 4))
    cv.hline(59, 60, 3, C("yellow", 5))

    # Heavy-duty municipal truck wheels
    draw_wheel_9(cv, 20, 24, style="steel")
    draw_wheel_10(cv, 63, 24, style="steel")
    return cv.im


# ---------------------------------------------------------------------------
# Batch Registry & 4x QA Preview Sheet Builder
# ---------------------------------------------------------------------------
ITEMS = [
    ("mo2k-c19-porter-blue-s", "5x2 truck-side", make_porter_blue_s),
    ("mo2k-c19-porter-white-n", "2x3 truck-nose", make_porter_white_n),
    ("mo2k-c19-courier-box-tr-s", "5x2 truck-side", make_courier_box_tr_s),
    ("mo2k-c19-courier-box-tr-n", "2x3 truck-nose", make_courier_box_tr_n),
    ("mo2k-c19-school-van-yl-s", "5x2 truck-side", make_school_van_yl_s),
    ("mo2k-c19-cargo-van-white-s", "5x2 truck-side (L)", make_cargo_van_white_s),
    ("mo2k-c19-foodtruck-taco-s", "5x2 truck-side", make_foodtruck_taco_s),
    ("mo2k-c19-foodtruck-caf-s", "5x2 truck-side (L)", make_foodtruck_caf_s),
    ("mo2k-c19-camper-van-rv-s", "5x2 truck-side", make_camper_van_rv_s),
    ("mo2k-c19-garbage-truck-s", "5x2 truck-side", make_garbage_truck_s),
]


def build_preview_4x(rendered: list[tuple[str, str, Image.Image]]) -> None:
    cols = 2
    rows = (len(rendered) + cols - 1) // cols
    cell_w = 380
    cell_h = 244
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w + (cols - 1) * 12
    sheet_h = header_h + pad + rows * cell_h + (rows - 1) * 12 + pad

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 23, 34, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    dr.text(
        (pad, 14),
        "Modern Objects 2000 - c19_b04 (1-Ton Porter, Courier Box, Shuttle, Food Trucks, RV, Garbage) 4x QA",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (item_id, tag, im) in enumerate(rendered):
        r = idx // cols
        c = idx % cols
        x0 = pad + c * (cell_w + 12)
        y0 = header_h + r * (cell_h + 12)
        dr.rectangle([x0, y0, x0 + cell_w - 1, y0 + cell_h - 1], fill=(38, 36, 52, 255), outline=(76, 74, 96, 255))

        # Checkerboard stage behind 4x sprite
        up = im.resize((im.width * 4, im.height * 4), Image.Resampling.NEAREST)
        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 34 + (cell_h - 44 - up.height) // 2
        for cy in range(0, up.height, 16):
            for cx in range(0, up.width, 16):
                chk = (52, 50, 68, 255) if ((cx // 16 + cy // 16) % 2 == 0) else (44, 42, 58, 255)
                dr.rectangle([sx + cx, sy + cy, sx + cx + 15, sy + cy + 15], fill=chk)
        # Subtle 16px tile boundary lines (64px at 4x)
        for gx in range(0, up.width + 1, 64):
            dr.line([sx + gx, sy, sx + gx, sy + up.height], fill=(68, 66, 88, 255))
        for gy in range(0, up.height + 1, 64):
            dr.line([sx, sy + gy, sx + up.width, sy + gy], fill=(68, 66, 88, 255))

        sheet.alpha_composite(up, (sx, sy))
        # Also composite 1x actual size in top-right corner of card
        sheet.alpha_composite(im, (x0 + cell_w - im.width - 10, y0 + 8))

        label = f"{item_id}  [{im.width}x{im.height} | {tag}]"
        dr.text((x0 + 10, y0 + 10), label, fill=(220, 226, 236, 255), font=font)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, Image.Image]] = []
    for item_id, tag, fn in ITEMS:
        im = fn()
        out_path = PIECES_DIR / f"{item_id}.png"
        im.save(out_path)
        rendered.append((item_id, tag, im))
        print(f"Wrote {out_path.name} ({im.width}x{im.height})")
    build_preview_4x(rendered)
    print(f"Wrote 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
