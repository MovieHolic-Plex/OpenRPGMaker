#!/usr/bin/env python3
"""1-Pass object-gen-v2 generator for J05 Coast & Kamakura Port — Batch j05_b02.

10 coastal summer beach objects (바다의 집 海の家·비치 파라솔·서프보드·감시탑·야자수 10종)
strictly locked to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0px).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def _hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    s = h.strip().lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


RAW_PAL = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    k: [_hex_to_rgba(c) for c in v] for k, v in RAW_PAL.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for ramp in RAMPS.values() for c in ramp
}
CLEAR = (0, 0, 0, 0)


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    arr = RAMPS[ramp]
    return arr[max(0, min(len(arr) - 1, idx))]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def put(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.put(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, col)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        outline: tuple[int, int, int, int],
    ) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.put(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_fill(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        col: tuple[int, int, int, int],
        *,
        only_empty: bool = False,
    ) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.001, rx)
                ny = (y - cy) / max(0.001, ry)
                if nx * nx + ny * ny <= 1.0:
                    if not only_empty or self.get(x, y)[3] == 0:
                        self.put(x, y, col)

    def shadow_oval(self, cx: float, cy: float, rx: float, ry: float) -> None:
        """Crisp opaque coastal ground shadow with pixel-stepped rim."""
        s_core = C("kuro", 1)
        s_rim = C("kuro", 2)
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.001, rx)
                ny = (y - cy) / max(0.001, ry)
                d = nx * nx + ny * ny
                if d <= 0.76:
                    if self.get(x, y)[3] == 0:
                        self.put(x, y, s_core)
                elif d <= 1.0:
                    if (x + y) % 2 == 0 and self.get(x, y)[3] == 0:
                        self.put(x, y, s_rim)

    def shadow_rect(self, x0: int, y0: int, x1: int, y1: int) -> None:
        s_core = C("kuro", 1)
        s_rim = C("kuro", 2)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                is_edge = x in (x0, x1) or y in (y0, y1)
                if (x in (x0, x1)) and (y in (y0, y1)):
                    continue
                if self.get(x, y)[3] == 0:
                    self.put(x, y, s_rim if is_edge and (x + y) % 2 == 1 else s_core)


def _draw_stool(cv: Canvas, cx: int, top_y: int, ramp: str) -> None:
    """3/4 round beach counter stool with 4px elliptical cushion cap and depth-offset legs."""
    # Ground shadow under legs
    cv.hline(cx - 2, cx + 3, top_y + 8, C("kuro", 1))
    # Back legs (darker, higher)
    cv.vline(cx - 2, top_y + 3, top_y + 6, C("wood", 1))
    cv.vline(cx + 2, top_y + 3, top_y + 6, C("wood", 1))
    # Front legs (warmer, lower)
    cv.vline(cx - 1, top_y + 3, top_y + 8, C("cedar", 3))
    cv.vline(cx + 1, top_y + 3, top_y + 8, C("cedar", 2))
    cv.hline(cx - 1, cx + 1, top_y + 6, C("wood", 2))  # footrest rung
    # 4px elliptical cushioned cap
    cv.hline(cx - 2, cx + 2, top_y, C(ramp, 1))
    cv.hline(cx - 3, cx + 3, top_y + 1, C(ramp, 4))
    cv.hline(cx - 2, cx + 1, top_y + 1, C(ramp, 5))
    cv.hline(cx - 3, cx + 3, top_y + 2, C(ramp, 3))
    cv.put(cx - 3, top_y + 1, C(ramp, 1))
    cv.put(cx + 3, top_y + 1, C(ramp, 1))
    cv.put(cx - 3, top_y + 2, C(ramp, 0))
    cv.put(cx + 3, top_y + 2, C(ramp, 0))
    cv.hline(cx - 2, cx + 2, top_y + 3, C(ramp, 0))


# ---------------------------------------------------------------------------
# 1. jp-j05-umi-no-ie-main (64x48, 4x3, Class A)
# ---------------------------------------------------------------------------
def make_umi_no_ie_main() -> Image.Image:
    cv = Canvas(64, 48)

    # Bottom-right cast contact shadow
    cv.shadow_rect(4, 42, 62, 46)

    # Raised slatted wooden beach deck platform (x=2..59, y=40..44)
    cv.rect(2, 40, 59, 44, C("cedar", 3))
    cv.hline(2, 59, 40, C("cedar", 5))
    cv.hline(2, 59, 44, C("wood", 0))
    cv.vline(2, 40, 44, C("wood", 1))
    cv.vline(59, 40, 44, C("wood", 0))
    for sx in range(5, 58, 4):
        cv.vline(sx, 41, 43, C("wood", 2))
        cv.put(sx + 1, 41, C("cedar", 4))

    # Back wall & dark breezy interior (strictly rectangular x=3..58, y=17..39)
    cv.rect(3, 17, 58, 39, C("wood", 1))
    for wy in range(19, 31, 3):
        cv.hline(4, 57, wy, C("wood", 2))
        cv.hline(4, 57, wy + 1, C("darkwood", 2))

    # Interior back shelf with colorful shaved-ice syrup bottles & bowls (NO person!)
    cv.hline(17, 37, 24, C("cedar", 4))
    cv.hline(17, 37, 25, C("wood", 0))
    # Syrup bottles: strawberry red, melon green, lemon yellow, blue hawaii
    syrups = [(19, "red"), (22, "green"), (25, "yellow"), (28, "blue")]
    for bx, sr in syrups:
        cv.rect(bx, 21, bx + 1, 23, C(sr, 4))
        cv.put(bx, 20, C("white", 5))
    # Stacked ceramic ramen bowls on back shelf
    cv.rect(32, 22, 35, 23, C("white", 5))
    cv.hline(32, 35, 21, C("red", 3))

    # Menu wooden札 (fuda) plaques hanging on back wall
    for mx in (18, 22, 26, 31, 35):
        cv.rect(mx, 17, mx + 2, 20, C("cream", 5))
        cv.vline(mx + 1, 18, 19, C("wood", 1))

    # Main vertical timber posts (strictly vertical x=const!)
    for px0 in (3, 38, 56):
        cv.rect(px0, 16, px0 + 2, 41, C("cedar", 3))
        cv.vline(px0, 16, 41, C("cedar", 5))
        cv.vline(px0 + 2, 16, 41, C("wood", 1))

    # Class A Serving Counter (x=15..56, y=28..40): 4px deep 3/4 top + 1px front edge + plank front
    cv.rect(15, 28, 56, 31, C("cedar", 5))  # 4px deep 3/4 top plane
    cv.hline(15, 56, 28, C("wood", 2))
    cv.hline(16, 55, 29, C("cedar", 6))
    cv.hline(15, 56, 32, C("cream", 5))  # 1px crisp front edge
    cv.hline(15, 56, 33, C("wood", 0))  # 1px under-lip shadow
    cv.rect(15, 34, 56, 40, C("cedar", 3))  # front vertical apron
    for cx_plank in range(16, 56, 3):
        cv.vline(cx_plank, 34, 39, C("wood", 2))
        cv.vline(cx_plank + 1, 34, 38, C("cedar", 4))
    cv.hline(15, 56, 40, C("wood", 0))

    # Props on counter: retro blue shaved-ice machine, kakigori bowl, cold mug
    # Vintage kakigori machine (x=17..22, y=22..29)
    cv.rect(18, 24, 21, 29, C("blue", 4))
    cv.vline(18, 24, 29, C("blue", 5))
    cv.hline(17, 22, 23, C("blue", 2))
    cv.put(22, 25, C("steel", 5))  # hand crank wheel
    cv.vline(22, 24, 26, C("steel", 4))
    cv.rect(19, 27, 20, 28, C("white", 6))
    # Shaved ice bowl on counter (x=28..31, y=27..30)
    cv.hline(28, 31, 30, C("glass", 5))
    cv.hline(28, 31, 29, C("white", 6))
    cv.hline(29, 30, 28, C("red", 4))  # strawberry syrup top
    # Ramen bowl & cold mug on right counter (x=46..52)
    cv.rect(45, 28, 48, 30, C("white", 6))
    cv.hline(45, 48, 29, C("red", 3))
    cv.hline(46, 47, 28, C("yellow", 4))
    cv.rect(51, 27, 53, 30, C("yellow", 4))
    cv.hline(51, 53, 27, C("white", 6))  # frothy mug head

    # Left hanging '氷' (Koori / Shaved Ice) banner (x=5..14, y=18..31)
    cv.box(5, 18, 14, 31, C("white", 6), C("coolwhite", 1))
    cv.hline(6, 13, 19, C("blue", 4))
    # Crisp pixel '氷' kanji in crimson red + blue wave hem
    cv.vline(9, 21, 27, C("red", 3))
    cv.vline(10, 21, 27, C("red", 2))
    cv.put(8, 27, C("red", 3))
    cv.put(7, 21, C("red", 3))  # top-left drop
    cv.hline(6, 8, 23, C("red", 3))
    cv.line(8, 24, 6, 26, C("red", 3))
    cv.put(12, 22, C("red", 3))
    cv.put(11, 23, C("red", 3))
    cv.line(11, 24, 13, 26, C("red", 3))
    # Blue wave hem at bottom of '氷' banner
    for wx in range(6, 14):
        cv.put(wx, 29 + (wx % 2), C("blue", 4))
        cv.put(wx, 30, C("blue", 3))

    # Right hanging Ramen Noren split curtain (x=41..55, y=17..25)
    for panel_idx, nx0 in enumerate((41, 46, 51)):
        cv.rect(nx0, 17, nx0 + 3, 24, C("red", 3))
        cv.vline(nx0, 17, 24, C("red", 1))
        cv.vline(nx0 + 3, 17, 24, C("red", 1))
        cv.hline(nx0, nx0 + 3, 24, C("red", 1))
        cv.hline(nx0 + 1, nx0 + 2, 18, C("red", 4))
        # Crisp white pixel motif ('ラーメン' / spiral naruto emblem)
        cv.rect(nx0 + 1, 20, nx0 + 2, 22, C("white", 6))
        if panel_idx == 1:
            cv.put(nx0 + 1, 21, C("red", 3))

    # Deep 3/4 Blue-and-White Striped Tarp Roof Top Plane (x=2..60, y=2..14 -> 13px deep!)
    # Strictly rectangular horizontal span (zero trapezoid, zero side walls)
    for y in range(2, 15):
        for x in range(2, 61):
            stripe = ((x - 2) // 5) % 2
            # Top-left to bottom-right gentle roof slope shading
            if stripe == 0:
                tone = 5 if y <= 5 else (4 if y <= 10 else 3)
                if (x - 2) % 5 == 0:
                    tone = max(2, tone - 1)
                col = C("blue", tone)
            else:
                tone = 6 if y <= 5 else (5 if y <= 10 else 4)
                if (x - 2) % 5 == 0:
                    col = C("coolwhite", 3)
                else:
                    col = C("white", tone)
            cv.put(x, y, col)

    # Roof outer outline & timber ridge pole across upper roof (y=4..5)
    cv.hline(2, 60, 2, C("blue", 1))
    cv.vline(2, 2, 17, C("blue", 1))
    cv.vline(60, 2, 17, C("blue", 0))
    cv.hline(3, 59, 4, C("cedar", 5))
    cv.hline(3, 59, 5, C("wood", 2))
    # Tarp grommets & rope ties along ridge and front eave
    for gx in range(5, 59, 5):
        cv.put(gx, 4, C("straw", 5))
        cv.put(gx, 13, C("coolwhite", 1))

    # Front bright eave crease (y=14) & scalloped valance flap (y=15..17) + under-eave shadow (y=18)
    for x in range(3, 60):
        stripe = ((x - 2) // 5) % 2
        cv.put(x, 14, C("blue", 5) if stripe == 0 else C("white", 6))
        for vy in range(15, 18):
            if vy == 17 and ((x - 2) % 5 in (0, 4)):
                cv.put(x, vy, C("wood", 0))
            else:
                cv.put(x, vy, C("blue", 2 if vy == 17 else 3) if stripe == 0 else C("coolwhite", 3 if vy == 17 else 4))
    cv.hline(3, 58, 18, C("kuro", 1))

    # Three 3/4 counter stools on front boardwalk deck
    _draw_stool(cv, 21, 36, "blue")
    _draw_stool(cv, 32, 36, "red")
    _draw_stool(cv, 47, 36, "blue")

    return cv.im


# ---------------------------------------------------------------------------
# 2. jp-j05-umi-no-ie-rental (64x48, 4x3, Class A)
# ---------------------------------------------------------------------------
def make_umi_no_ie_rental() -> Image.Image:
    cv = Canvas(64, 48)

    cv.shadow_rect(4, 42, 62, 46)

    # Wooden boardwalk deck (x=2..59, y=40..44)
    cv.rect(2, 40, 59, 44, C("cedar", 3))
    cv.hline(2, 59, 40, C("cedar", 5))
    cv.hline(2, 59, 44, C("wood", 0))
    cv.vline(2, 40, 44, C("wood", 1))
    cv.vline(59, 40, 44, C("wood", 0))
    for sx in range(4, 58, 4):
        cv.vline(sx, 41, 43, C("wood", 2))

    # Back wall & interior of seaside rental shack (x=3..58, y=16..39)
    cv.rect(3, 16, 58, 39, C("wood", 1))
    for wy in range(18, 31, 3):
        cv.hline(4, 57, wy, C("wood", 2))

    # Vertical timber corner & divider posts (strictly vertical!)
    for px0 in (3, 20, 43, 56):
        cv.rect(px0, 15, px0 + 2, 40, C("cedar", 3))
        cv.vline(px0, 15, 40, C("cedar", 5))
        cv.vline(px0 + 2, 15, 40, C("wood", 1))

    # Back interior hanging beach gear (goggles, yellow fins, small beach ball)
    cv.ellipse_fill(27, 21, 3.0, 3.0, C("blue", 4))
    cv.put(26, 20, C("white", 6))
    cv.put(28, 22, C("yellow", 4))
    cv.rect(33, 19, 35, 23, C("yellow", 4))
    cv.rect(37, 19, 39, 23, C("teal", 4))
    cv.hline(23, 41, 25, C("cedar", 4))

    # Left Bay (x=5..19): Wooden crate stand holding 4 rolled colorful beach umbrellas!
    rolled_specs = [
        (6, "red", "white"),
        (9, "blue", "white"),
        (12, "teal", "yellow"),
        (15, "pink", "white"),
    ]
    for ux, r_a, r_b in rolled_specs:
        cv.put(ux + 1, 18, C("steel", 6))  # pointed top ferrule
        for uy in range(19, 33):
            col = C(r_a, 4) if ((uy // 2) % 2 == 0) else C(r_b, 5 if r_b != "white" else 6)
            cv.put(ux, uy, col)
            cv.put(ux + 1, uy, col)
            cv.put(ux + 2, uy, C(r_a, 2))
        cv.hline(ux, ux + 2, 25, C("white", 6))  # tie strap
    # Crate front box holding the rolled umbrellas (Class A mini crate: 3px top + front)
    cv.rect(5, 31, 18, 33, C("cedar", 5))
    cv.hline(5, 18, 34, C("wood", 1))
    cv.box(5, 35, 18, 41, C("cedar", 3), C("wood", 1))
    cv.hline(6, 17, 37, C("wood", 2))

    # Center Wooden Rental Deck Counter (Class A: x=20..44, y=28..40)
    cv.rect(20, 28, 44, 31, C("cedar", 5))  # 4px deep 3/4 counter top
    cv.hline(21, 43, 29, C("cedar", 6))
    cv.hline(20, 44, 28, C("wood", 2))
    cv.hline(20, 44, 32, C("cream", 5))  # front edge highlight
    cv.hline(20, 44, 33, C("wood", 0))  # under-lip shadow
    cv.rect(20, 34, 44, 40, C("cedar", 3))
    for cx_p in range(22, 43, 3):
        cv.vline(cx_p, 34, 39, C("wood", 2))
        cv.vline(cx_p + 1, 34, 38, C("cedar", 4))
    cv.hline(20, 44, 40, C("wood", 0))
    # Rental price sign plaque on counter front
    cv.box(27, 35, 37, 39, C("cream", 6), C("wood", 1))
    cv.hline(29, 35, 36, C("blue", 3))
    cv.hline(29, 34, 38, C("red", 3))
    # Folded towels & clipboard on counter top
    cv.rect(23, 27, 27, 29, C("yellow", 5))
    cv.hline(23, 27, 30, C("yellow", 3))
    cv.rect(29, 28, 33, 30, C("teal", 4))
    cv.rect(36, 28, 40, 30, C("white", 6))
    cv.hline(37, 39, 29, C("ink", 1))

    # Right Bay Lower (x=45..59, y=30..44): Stack of 3 plump 3/4 striped swim rings (浮き輪)!
    ring_stack = [
        (52, 40, "blue", "white"),
        (51, 36, "orange", "yellow"),
        (52, 32, "teal", "white"),
    ]
    for rcx, rcy, ra, rb in ring_stack:
        for ry in range(rcy - 3, rcy + 4):
            for rx in range(rcx - 6, rcx + 7):
                nx = (rx - rcx) / 6.2
                ny = (ry - rcy) / 3.4
                d = nx * nx + ny * ny
                if 0.16 <= d <= 1.0:
                    if d >= 0.78:
                        cv.put(rx, ry, C(ra, 1))
                    else:
                        stripe = ((rx - rcx + 8) // 3) % 2
                        if stripe == 0:
                            cv.put(rx, ry, C(ra, 4 if ry <= rcy else 3))
                        else:
                            cv.put(rx, ry, C(rb, 5 if rb != "white" else 6))
                elif d < 0.16:
                    cv.put(rx, ry, C("wood", 0))

    # Right Bay Upper (x=44..61, y=17..29): Iconic Pink Inflatable Dolphin float!
    # Crisp crescent dolphin silhouette: bottle-nose beak left, rounded melon forehead,
    # arched glossy pink back + dorsal fin, pectoral fin, white belly, forked tail right!
    dolphin_rows = [
        (20, 48, 53, 5),
        (21, 46, 55, 5),
        (22, 46, 56, 4),
        (23, 43, 57, 4),
        (24, 43, 58, 3),
        (25, 46, 53, 3),
        (25, 55, 59, 3),
        (26, 56, 60, 4),
    ]
    for dy, dx0, dx1, ti in dolphin_rows:
        cv.hline(dx0, dx1, dy, C("pink", ti))
    # Dorsal fin curving back at top (x=51..54, y=17..19)
    cv.put(53, 17, C("pink", 3))
    cv.hline(52, 53, 18, C("pink", 4))
    cv.hline(51, 53, 19, C("pink", 4))
    # Tail flukes at bottom-right (x=58..61, y=25..28)
    cv.hline(59, 61, 25, C("pink", 4))
    cv.hline(57, 59, 27, C("pink", 3))
    cv.put(57, 28, C("pink", 2))
    # Cute pectoral flipper (x=49..51, y=26..27)
    cv.hline(49, 51, 26, C("pink", 3))
    cv.put(50, 27, C("pink", 2))
    # Glossy white belly & top highlight + dark eye
    cv.hline(46, 53, 25, C("white", 6))
    cv.hline(44, 46, 24, C("white", 6))
    cv.hline(48, 51, 20, C("white", 6))  # specular shine on forehead/back
    cv.put(47, 22, C("ink", 0))  # cute dolphin eye!
    # Soft material-toned outline around dolphin silhouette
    cv.hline(48, 51, 19, C("pink", 1))
    cv.hline(46, 47, 20, C("pink", 1))
    cv.hline(43, 45, 22, C("pink", 1))
    cv.put(42, 23, C("pink", 1))
    cv.put(42, 24, C("pink", 1))
    cv.hline(46, 48, 26, C("pink", 1))
    cv.hline(52, 55, 26, C("pink", 1))

    # Deep 3/4 Woven Reed (よしず) + Striped Canvas Roof Top Plane (x=2..60, y=2..14 -> 13px deep!)
    for y in range(2, 14):
        for x in range(2, 61):
            base_idx = 4 if y <= 6 else (3 if y <= 10 else 2)
            grain = ((x * 3 + y * 5) % 4 == 0)
            col = C("straw", min(5, base_idx + (1 if grain else 0)))
            cv.put(x, y, col)
    # Horizontal bamboo binder poles across reed roof
    for by in (4, 8, 12):
        cv.hline(3, 59, by, C("cedar", 4))
        for lash_x in range(7, 58, 8):
            cv.put(lash_x, by, C("wood", 1))
    cv.hline(2, 60, 2, C("straw", 0))
    cv.vline(2, 2, 16, C("straw", 0))
    cv.vline(60, 2, 16, C("straw", 0))

    # Cheerful Yellow-and-Orange Striped Front Awning Valance (y=14..16) + under-shadow (y=17)
    for x in range(2, 61):
        st = ((x - 2) // 4) % 2
        cv.put(x, 14, C("yellow", 5) if st == 0 else C("orange", 4))
        cv.put(x, 15, C("yellow", 4) if st == 0 else C("orange", 3))
        if (x - 2) % 4 not in (0, 3):
            cv.put(x, 16, C("yellow", 3) if st == 0 else C("orange", 2))
    cv.hline(4, 57, 17, C("kuro", 1))

    # Roofline Rental Signboard Fascia (x=19..43, y=7..14) with crisp katakana 'レンタル'
    cv.box(19, 7, 43, 14, C("blue", 3), C("wood", 0))
    cv.hline(20, 42, 8, C("blue", 4))
    # 'レ' (x=21..24, y=9..12)
    cv.vline(21, 9, 12, C("white", 6))
    cv.put(22, 12, C("white", 6))
    cv.put(23, 11, C("white", 6))
    cv.put(24, 10, C("yellow", 5))
    # 'ン' (x=26..29, y=9..12)
    cv.put(26, 9, C("yellow", 5))
    cv.put(27, 10, C("white", 6))
    cv.put(26, 12, C("white", 6))
    cv.put(27, 12, C("white", 6))
    cv.put(28, 11, C("white", 6))
    cv.put(29, 10, C("white", 6))
    # 'タ' (x=31..35, y=9..12)
    cv.hline(32, 34, 9, C("white", 6))
    cv.put(31, 10, C("white", 6))
    cv.put(34, 10, C("white", 6))
    cv.put(32, 11, C("yellow", 5))
    cv.put(33, 11, C("white", 6))
    cv.put(32, 12, C("white", 6))
    # 'ル' (x=37..41, y=9..12)
    cv.vline(37, 9, 11, C("white", 6))
    cv.put(36, 12, C("white", 6))
    cv.vline(39, 9, 12, C("white", 6))
    cv.put(40, 12, C("white", 6))
    cv.put(41, 11, C("yellow", 5))

    return cv.im


# ---------------------------------------------------------------------------
# 3. jp-j05-beach-parasol-red (48x32, 3x2, Class C)
# ---------------------------------------------------------------------------
def make_beach_parasol_red() -> Image.Image:
    cv = Canvas(48, 32)

    # Cool parasol shade cast on beach ground
    cv.shadow_oval(24, 24, 19, 6)

    # Striped Cotton Beach Towel laid in 3/4 perspective (x=9..42, y=20..29)
    cv.box(10, 20, 41, 29, C("teal", 3), C("teal", 1))
    for ty in range(21, 29):
        for tx in range(11, 41):
            st = ((tx - 11) // 3) % 2
            cv.put(tx, ty, C("teal", 4 if ty < 25 else 3) if st == 0 else C("white", 5 if ty < 25 else 4))
    # Towel fringes on left & right short ends
    for fy in range(21, 29, 2):
        cv.put(9, fy, C("white", 5))
        cv.put(42, fy, C("white", 4))

    # Pale Wooden Deck Chair (x=11..29, y=15..27) in 3/4 view
    # Back & front wooden frame legs
    cv.line(12, 16, 15, 26, C("cedar", 3))
    cv.line(25, 16, 28, 25, C("cedar", 2))
    cv.line(12, 26, 21, 20, C("cedar", 5))
    cv.line(20, 27, 29, 23, C("cedar", 4))
    # Reclined canvas sling backrest & 3/4 seat plane
    for sy in range(15, 24):
        x_l = 13 + (sy - 15) // 3
        x_r = 24 + (sy - 15) // 3
        for sx in range(x_l, x_r + 1):
            st = ((sx - x_l) // 2) % 2
            cv.put(sx, sy, C("cream", 5) if st == 0 else C("red", 4))
        cv.put(x_l, sy, C("cedar", 5))
        cv.put(x_r, sy, C("cedar", 3))
    # Front wooden seat rail (3/4 thickness)
    cv.hline(16, 28, 24, C("cedar", 6))
    cv.hline(16, 28, 25, C("wood", 2))

    # Small wooden beach tray + cold iced drink cup with red straw (x=33..40, y=20..27)
    cv.rect(33, 24, 40, 27, C("cedar", 4))
    cv.hline(33, 40, 24, C("cedar", 6))
    cv.hline(33, 40, 27, C("wood", 1))
    # Iced drink cup
    cv.rect(35, 21, 38, 25, C("glass", 4))
    cv.vline(35, 21, 25, C("glass", 6))
    cv.hline(35, 38, 21, C("white", 6))  # foam / ice rim
    cv.put(37, 22, C("red", 4))  # cherry
    cv.line(37, 21, 39, 18, C("red", 4))  # red drinking straw

    # Parasol center steel pole descending under canopy (x=19..20, y=15..24)
    cv.vline(19, 15, 23, C("steel", 5))
    cv.vline(20, 15, 23, C("steel", 2))

    # Classic Retro Red-and-White 8-Gore 3/4 Parasol Canopy (cx=19.5, cy=9.5, rx=16.5, ry=7.8)
    cx, cy = 19.5, 9.5
    rx, ry = 16.5, 7.6
    apex_x, apex_y = 19.0, 5.2
    for y in range(1, 18):
        for x in range(2, 38):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d = nx * nx + ny * ny
            if d <= 1.0:
                ang = math.atan2((y - apex_y) * 1.45, x - apex_x)
                sector = int(math.floor((ang + math.pi) / (math.pi / 4.0))) % 8
                is_red = (sector % 2 == 0)
                # Top-left light source
                light = -0.55 * nx - 0.65 * ny
                if d >= 0.87:
                    cv.put(x, y, C("red", 1) if is_red else C("coolwhite", 1))
                elif is_red:
                    idx = 5 if light > 0.35 else (4 if light > -0.05 else (3 if light > -0.4 else 2))
                    cv.put(x, y, C("red", idx))
                else:
                    idx = 6 if light > 0.25 else (5 if light > -0.15 else 4)
                    cv.put(x, y, C("white", idx))

    # Scalloped front valance points along lower rim (y=15..17)
    for rib_x in (5, 10, 15, 20, 25, 30, 34):
        if cv.get(rib_x, 15)[3] == 255:
            cv.put(rib_x, 16, C("steel", 4))
    # Top finial cap at apex
    cv.rect(18, 4, 20, 5, C("white", 6))
    cv.put(19, 3, C("steel", 5))

    return cv.im


# ---------------------------------------------------------------------------
# 4. jp-j05-beach-parasol-blue (48x32, 3x2, Class C)
# ---------------------------------------------------------------------------
def make_beach_parasol_blue() -> Image.Image:
    cv = Canvas(48, 32)

    cv.shadow_oval(25, 24, 20, 6)

    # Woven Straw Beach Mat (ござ / Goza, x=5..42, y=18..29)
    cv.rect(6, 18, 41, 29, C("straw", 4))
    for y in range(18, 30):
        for x in range(6, 42):
            weave = ((x + y * 2) % 3 == 0)
            tone = 5 if (y < 23 and weave) else (4 if not weave else 3)
            cv.put(x, y, C("straw", tone))
    # Classic Japanese blue patterned fabric edge trim along short ends & outline
    cv.hline(6, 41, 18, C("straw", 1))
    cv.hline(6, 41, 29, C("straw", 0))
    for y in range(18, 30):
        cv.put(5, y, C("blue", 1))
        cv.put(6, y, C("blue", 4 if y % 2 == 0 else 2))
        cv.put(41, y, C("blue", 4 if y % 2 == 0 else 2))
        cv.put(42, y, C("blue", 1))

    # Hard Cooler Box on left of mat (Class A mini-box: x=8..19, y=17..25)
    # 3px 3/4 white hinged lid top (y=17..19) + 1px front rim + sky-blue body (y=21..25)
    cv.box(8, 17, 19, 20, C("white", 6), C("coolwhite", 1))
    cv.hline(9, 18, 18, C("white", 6))
    cv.hline(9, 18, 19, C("coolwhite", 4))
    cv.hline(11, 16, 16, C("white", 5))  # top carry handle
    cv.rect(8, 21, 19, 25, C("blue", 4))
    cv.vline(8, 21, 25, C("blue", 1))
    cv.vline(19, 21, 25, C("blue", 1))
    cv.hline(8, 19, 25, C("blue", 1))
    cv.rect(13, 21, 14, 22, C("white", 5))  # front latch
    cv.hline(9, 18, 26, C("straw", 1))  # mat contact shadow

    # Pair of cute flip-flop sandals (ビーチサンダル, x=21..28, y=24..28)
    for sx in (21, 25):
        cv.rect(sx, 24, sx + 2, 27, C("cream", 5))
        cv.hline(sx, sx + 2, 28, C("blue", 2))
        cv.put(sx + 1, 25, C("red", 4))
        cv.put(sx, 26, C("red", 3))
        cv.put(sx + 2, 26, C("red", 3))

    # Colorful Striped Beach Ball on right (x=33..41, y=19..27)
    bcx, bcy, br = 37.0, 23.0, 4.2
    cv.shadow_oval(38, 27, 4.2, 1.8)
    for y in range(18, 28):
        for x in range(32, 43):
            nx = (x - bcx) / br
            ny = (y - bcy) / br
            d = nx * nx + ny * ny
            if d <= 1.0:
                if d >= 0.80:
                    cv.put(x, y, C("blue", 1))
                else:
                    ang = math.atan2(y - (bcy - 1.0), x - (bcx - 1.0))
                    sec = int(math.floor((ang + math.pi) / (math.pi / 3.0))) % 6
                    ramp_pick = ("red", "white", "blue", "yellow", "white", "teal")[sec]
                    hi = (nx + ny < -0.25)
                    if ramp_pick == "white":
                        cv.put(x, y, C("white", 6 if hi else 4))
                    else:
                        cv.put(x, y, C(ramp_pick, 5 if hi else 3))
    cv.put(36, 21, C("white", 6))  # polar patch

    # Parasol pole pitched right-of-center (x=27..28, y=15..24)
    cv.vline(27, 15, 23, C("coolwhite", 5))
    cv.vline(28, 15, 23, C("coolwhite", 2))

    # Sunny Sky-Blue & Yellow 8-Gore 3/4 Parasol Canopy (cx=27.5, cy=9.2, rx=16.5, ry=7.5)
    cx, cy = 27.5, 9.2
    rx, ry = 16.5, 7.5
    apex_x, apex_y = 27.0, 5.0
    for y in range(1, 18):
        for x in range(10, 46):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d = nx * nx + ny * ny
            if d <= 1.0:
                ang = math.atan2((y - apex_y) * 1.45, x - apex_x)
                sector = int(math.floor((ang + math.pi) / (math.pi / 4.0))) % 8
                is_blue = (sector % 2 == 0)
                light = -0.55 * nx - 0.65 * ny
                if d >= 0.87:
                    cv.put(x, y, C("blue", 1) if is_blue else C("yellow", 1))
                elif is_blue:
                    idx = 5 if light > 0.3 else (4 if light > -0.1 else 3)
                    cv.put(x, y, C("blue", idx))
                else:
                    idx = 5 if light > 0.25 else (4 if light > -0.15 else 3)
                    cv.put(x, y, C("yellow", idx))

    for rib_x in (13, 18, 23, 28, 33, 38, 42):
        if cv.get(rib_x, 15)[3] == 255:
            cv.put(rib_x, 16, C("yellow", 4))
    cv.rect(26, 4, 28, 5, C("white", 6))
    cv.put(27, 3, C("yellow", 5))

    return cv.im


# ---------------------------------------------------------------------------
# 5. jp-j05-surfboard-rack-wd (48x32, 3x2, Class C)
# ---------------------------------------------------------------------------
def _draw_longboard(
    cv: Canvas,
    cx: int,
    y_top: int,
    y_bot: int,
    main_ramp: str,
    stripe_ramp: str,
    style: int,
) -> None:
    """Draw a standing retro surfboard with smooth surfboard arch, center stringer & stripes."""
    h = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / h  # 0 at pointed nose, 1 at square/rounded tail
        if t < 0.12:
            hw = 1
        elif t < 0.26:
            hw = 2
        elif t < 0.88:
            hw = 3
        else:
            hw = 2
        if y == y_top:
            hw = 0
        for dx in range(-hw, hw + 1):
            x = cx + dx
            is_edge = (abs(dx) == hw)
            if y in (y_top, y_bot) or is_edge:
                cv.put(x, y, C(main_ramp, 1))
                continue
            # Center wooden stringer line
            if dx == 0:
                cv.put(x, y, C("cedar", 3 if style != 3 else 2))
                continue
            # Stripe patterns by board style
            in_stripe = False
            if style == 0 and 0.34 <= t <= 0.50:
                in_stripe = True
            elif style == 1 and (0.22 <= t <= 0.30 or 0.62 <= t <= 0.70):
                in_stripe = True
            elif style == 2 and (abs(t - 0.42 - 0.04 * abs(dx)) < 0.06 or abs(t - 0.56 - 0.04 * abs(dx)) < 0.05):
                in_stripe = True
            elif style == 3 and t >= 0.70:
                in_stripe = True
            elif style == 4 and (0.30 <= t + dx * 0.05 <= 0.48):
                in_stripe = True

            hi = (dx < 0 and t < 0.65)
            if in_stripe:
                s_idx = 6 if (stripe_ramp == "white" and hi) else (5 if hi else 4)
                cv.put(x, y, C(stripe_ramp, s_idx))
            else:
                m_idx = 5 if hi else (4 if dx <= 0 else 3)
                if main_ramp == "cream":
                    m_idx = 6 if hi else (5 if dx <= 0 else 4)
                cv.put(x, y, C(main_ramp, m_idx))


def make_surfboard_rack_wd() -> Image.Image:
    cv = Canvas(48, 32)

    # Ground contact shadow
    cv.shadow_rect(4, 26, 45, 30)

    # Back weathered driftwood A-frame posts & rear notched crossbeam (y=13..27)
    for px0 in (5, 41):
        cv.rect(px0, 11, px0 + 2, 27, C("stone", 3))
        cv.vline(px0, 11, 27, C("stone", 5))
        cv.vline(px0 + 2, 11, 27, C("wood", 1))
        # Base angled support leg forward
        cv.rect(px0 - 1, 25, px0 + 3, 28, C("cedar", 3))
        cv.hline(px0 - 1, px0 + 3, 25, C("stone", 5))
    # Rear upper horizontal driftwood rest bar (y=14..16)
    cv.rect(5, 14, 43, 16, C("stone", 4))
    cv.hline(5, 43, 14, C("stone", 5))
    cv.hline(5, 43, 16, C("wood", 1))

    # Rear lower base rail (y=24..25)
    cv.rect(5, 23, 43, 25, C("stone", 3))

    # Five vibrant retro longboards standing neatly side-by-side:
    # coral, turquoise, sunny yellow, cream woodie, Shonan blue
    boards = [
        (10, 3, 27, "red", "cream", 0),       # Coral & cream band
        (17, 2, 27, "teal", "white", 1),      # Turquoise & white twin stripes
        (24, 1, 27, "yellow", "red", 2),      # Sunny yellow retro chevron centerpiece
        (31, 3, 27, "cream", "blue", 3),      # Cream balsa woodie with blue tail block
        (38, 2, 27, "blue", "teal", 4),       # Ocean blue with turquoise diagonal sash
    ]
    for bcx, yt, yb, mr, sr, st in boards:
        _draw_longboard(cv, bcx, yt, yb, mr, sr, st)

    # Front driftwood cradle rail & hemp rope lashings locking boards in 3/4 foreground!
    cv.rect(4, 26, 44, 28, C("stone", 4))
    cv.hline(4, 44, 26, C("cedar", 5))
    cv.hline(4, 44, 28, C("wood", 0))
    cv.vline(4, 26, 28, C("wood", 1))
    cv.vline(44, 26, 28, C("wood", 0))
    # Hemp rope lashings on left & right posts + wooden pegs between boards
    for lx in (6, 42):
        cv.rect(lx, 14, lx + 1, 16, C("straw", 4))
        cv.rect(lx, 26, lx + 1, 27, C("straw", 4))
    for peg_x in (13, 20, 27, 34):
        cv.vline(peg_x, 13, 15, C("cedar", 5))

    return cv.im


# ---------------------------------------------------------------------------
# 6. jp-j05-lifeguard-tower (32x64, 2x4, Class C)
# ---------------------------------------------------------------------------
def make_lifeguard_tower() -> Image.Image:
    cv = Canvas(32, 64)

    # Crisp bottom-right ground contact shadow
    cv.shadow_oval(17, 59, 12, 3.8)

    # Rear white timber legs (depth-offset higher & cooler shaded: y=34..56)
    for rx0 in (8, 21):
        cv.rect(rx0, 34, rx0 + 1, 56, C("coolwhite", 2))
        cv.vline(rx0, 34, 56, C("coolwhite", 3))
        cv.vline(rx0 + 1, 34, 56, C("coolwhite", 0))
    # Rear X-cross diagonal bracing (y=37..53)
    cv.line(9, 37, 21, 52, C("coolwhite", 1))
    cv.line(21, 37, 9, 52, C("coolwhite", 1))
    cv.hline(8, 22, 45, C("coolwhite", 2))

    # Front white timber legs (wider stance, brighter, reaching y=59)
    cv.line(6, 35, 4, 59, C("coolwhite", 0))
    cv.line(7, 35, 5, 59, C("coolwhite", 5))
    cv.line(8, 35, 6, 59, C("coolwhite", 3))

    cv.line(23, 35, 25, 59, C("coolwhite", 5))
    cv.line(24, 35, 26, 59, C("coolwhite", 3))
    cv.line(25, 35, 27, 59, C("coolwhite", 0))

    # Horizontal front tie beam
    cv.hline(6, 25, 48, C("coolwhite", 4))
    cv.hline(6, 25, 49, C("coolwhite", 1))

    # Front Wooden Access Ladder (x=11..19, y=36..61)
    cv.vline(11, 36, 61, C("coolwhite", 0))
    cv.vline(12, 36, 61, C("white", 6))
    cv.vline(18, 36, 61, C("white", 5))
    cv.vline(19, 36, 61, C("coolwhite", 0))
    for ry in range(39, 60, 4):
        cv.hline(13, 17, ry, C("cedar", 5))
        cv.hline(13, 17, ry + 1, C("wood", 2))

    # Elevated 3/4 Watch Platform Deck (x=4..27, y=30..36 -> 5px deep wooden deck + white trim)
    cv.box(4, 30, 27, 36, C("cedar", 4), C("coolwhite", 0))
    for px in range(6, 26, 3):
        cv.vline(px, 31, 34, C("cedar", 3))
        cv.vline(px + 1, 31, 34, C("cedar", 5))
    # Crisp white front fascia beam of platform
    cv.hline(5, 26, 34, C("white", 6))
    cv.hline(5, 26, 35, C("coolwhite", 3))

    # Rear guard railing & white lifeguard seat inside cab (y=21..30)
    cv.hline(6, 25, 21, C("coolwhite", 3))
    cv.hline(6, 25, 25, C("coolwhite", 2))
    # Lifeguard bench seat inside (3px top + front edge, empty - NO person!)
    cv.rect(9, 26, 21, 28, C("white", 5))
    cv.hline(9, 21, 29, C("coolwhite", 1))

    # Corner canopy posts (rear posts x=6,25; front posts x=5,26)
    for cpx in (6, 24):
        cv.vline(cpx, 15, 30, C("coolwhite", 2))
    for fpx in (5, 26):
        cv.vline(fpx, 16, 34, C("white", 6))
        cv.vline(fpx + 1 if fpx == 5 else fpx - 1, 16, 34, C("coolwhite", 3))

    # Front wrap-around white wooden guardrail with center ladder opening (x=12..18 open)
    cv.hline(5, 11, 23, C("white", 6))
    cv.hline(5, 11, 24, C("coolwhite", 2))
    cv.hline(19, 26, 23, C("white", 6))
    cv.hline(19, 26, 24, C("coolwhite", 2))
    for bal_x in (8, 11, 19, 22):
        cv.vline(bal_x, 24, 33, C("coolwhite", 4))

    # Red/white megaphone perched on left rail (x=3..7, y=21..23)
    cv.rect(4, 21, 6, 22, C("red", 4))
    cv.put(3, 21, C("white", 6))
    cv.put(3, 22, C("white", 5))

    # Iconic Red Torpedo Rescue Buoy (レスキューチューブ) hung vertically on right rail (x=25..29, y=23..33)
    cv.box(25, 24, 29, 33, C("red", 4), C("red", 1))
    cv.vline(26, 25, 32, C("red", 5))
    cv.hline(26, 28, 28, C("white", 6))  # white strap band
    cv.put(27, 23, C("straw", 4))  # lanyard loop

    # Blue Swimming-Safe Flagpole rising from rear-left corner (x=6, y=1..12)
    cv.vline(6, 1, 11, C("steel", 5))
    cv.put(6, 1, C("yellow", 5))  # brass ball finial
    # Fluttering Blue Safe-Swim Flag (x=7..18, y=2..8)
    for fx in range(7, 19):
        wave = 0 if ((fx - 7) // 4) % 2 == 0 else 1
        y0 = 2 + wave
        y1 = 7 + wave
        for fy in range(y0, y1 + 1):
            if fy in (y0, y1) or fx == 18:
                cv.put(fx, fy, C("blue", 1))
            else:
                cv.put(fx, fy, C("blue", 5 if wave == 0 and fy <= y0 + 2 else 4))
    # Tiny white wave crest emblem on blue flag
    cv.hline(10, 13, 5, C("white", 6))
    cv.put(14, 4, C("white", 6))

    # 3/4 Slanted Sunshade Roof Top Plane (x=3..28, y=8..16 -> 9px deep!)
    for y in range(8, 16):
        for x in range(3, 29):
            st = ((x - 3) // 4) % 2
            if st == 0:
                cv.put(x, y, C("white", 6 if y <= 11 else 5))
            else:
                cv.put(x, y, C("blue", 4 if y <= 11 else 3))
    cv.hline(3, 28, 8, C("coolwhite", 1))
    cv.vline(3, 8, 16, C("coolwhite", 1))
    cv.vline(28, 8, 16, C("blue", 1))
    # Bright 1px front eave + 1px under-eave shadow
    cv.hline(3, 28, 16, C("white", 6))
    cv.hline(4, 27, 17, C("kuro", 1))

    return cv.im


# ---------------------------------------------------------------------------
# 7. jp-j05-beach-flag-swim (32x48, 2x3, Class C)
# ---------------------------------------------------------------------------
def make_beach_flag_swim() -> Image.Image:
    cv = Canvas(32, 48)

    # Ground contact shadows for front-left blue pole, mid-back red pole, and front-right life-ring stand
    cv.shadow_oval(6, 43, 4.8, 2.0)
    cv.shadow_oval(15, 39, 4.5, 1.8)
    cv.shadow_oval(23, 44, 6.2, 2.3)

    # Center-back Pole with Red Caution Flag (x=14..15, y=7..39)
    cv.box(12, 37, 18, 40, C("cedar", 3), C("wood", 1))
    cv.hline(13, 17, 37, C("cedar", 5))
    cv.vline(14, 7, 38, C("coolwhite", 4))
    cv.vline(15, 7, 38, C("coolwhite", 1))
    cv.put(14, 6, C("red", 4))
    # Fluttering Red Caution Flag (x=16..27, y=8..16)
    for fx in range(16, 28):
        wv = 1 if ((fx - 16) // 4) % 2 == 1 else 0
        y0, y1 = 8 + wv, 15 + wv
        for fy in range(y0, y1 + 1):
            if fy in (y0, y1) or fx == 27:
                cv.put(fx, fy, C("red", 1))
            elif (fx - 16) == (fy - y0) or (fx - 17) == (fy - y0):
                cv.put(fx, fy, C("white", 6))  # crisp white diagonal caution stripe!
            else:
                cv.put(fx, fy, C("red", 4 if wv == 0 else 3))

    # Front-left Tall Pole with Blue Safe-Swim Flag (x=4..5, y=3..43)
    cv.box(1, 41, 9, 44, C("cedar", 4), C("wood", 1))
    cv.hline(2, 8, 41, C("cedar", 6))
    cv.vline(4, 3, 42, C("white", 6))
    cv.vline(5, 3, 42, C("coolwhite", 2))
    cv.put(4, 2, C("yellow", 5))
    # Breezy Blue Safe-Swim Flag (x=6..17, y=4..12)
    for fx in range(6, 18):
        wv = 0 if ((fx - 6) // 4) % 2 == 0 else 1
        y0, y1 = 4 + wv, 11 + wv
        for fy in range(y0, y1 + 1):
            if fy in (y0, y1) or fx == 17:
                cv.put(fx, fy, C("blue", 1))
            else:
                cv.put(fx, fy, C("blue", 5 if (wv == 0 and fy <= y0 + 3) else 4))
    # Crisp white wave crest icon on safe-swim blue flag
    cv.hline(9, 13, 8, C("white", 6))
    cv.put(11, 7, C("white", 6))

    # Front-right Life-Ring Stand (救命浮環スタンド, x=17..29, y=21..45)
    cv.box(18, 42, 27, 45, C("coolwhite", 4), C("coolwhite", 0))
    cv.hline(19, 26, 42, C("white", 6))
    cv.rect(21, 24, 24, 43, C("white", 5))
    cv.vline(21, 24, 43, C("coolwhite", 1))
    cv.vline(24, 24, 43, C("coolwhite", 0))
    # Small 3/4 red rain-hood cap atop stand (y=21..24, 4px deep!)
    cv.box(17, 21, 28, 24, C("red", 4), C("red", 1))
    cv.hline(18, 27, 22, C("red", 5))
    cv.hline(17, 28, 25, C("kuro", 1))

    # Coiled yellow rescue rope hung below ring (x=20..25, y=38..41)
    cv.box(20, 38, 25, 41, C("yellow", 4), C("yellow", 1))
    cv.put(22, 39, C("yellow", 5))

    # Classic Red/Orange & White Quartered Life Ring (11x11 torus at cx=22.5, cy=32.5)
    lcx, lcy = 22.5, 32.5
    for y in range(27, 39):
        for x in range(17, 29):
            nx = (x - lcx) / 5.4
            ny = (y - lcy) / 5.4
            d = nx * nx + ny * ny
            if 0.18 <= d <= 1.0:
                is_diag_white = (abs(x - lcx) <= 1.6) or (abs(y - lcy) <= 1.6)
                if d >= 0.80:
                    cv.put(x, y, C("coolwhite", 1) if is_diag_white else C("red", 1))
                elif is_diag_white:
                    cv.put(x, y, C("white", 6 if (nx + ny < 0) else 4))
                else:
                    cv.put(x, y, C("red", 5 if (nx + ny < 0) else 3))

    return cv.im


# ---------------------------------------------------------------------------
# 8. jp-j05-beach-shower-hut (48x48, 3x3, Class A)
# ---------------------------------------------------------------------------
def make_beach_shower_hut() -> Image.Image:
    cv = Canvas(48, 48)

    # Bottom-right cast contact shadow
    cv.shadow_rect(5, 41, 45, 46)

    # Front Wooden Duckboard Floor (すのこ, x=3..43, y=38..44) extending onto sand
    cv.box(3, 38, 43, 44, C("cedar", 4), C("wood", 0))
    cv.hline(4, 42, 39, C("cedar", 6))
    for sx in range(5, 42, 3):
        cv.vline(sx, 39, 43, C("wood", 1))  # drainage gap between slats
    # Subtle wet water sheen droplets on duckboard under left shower stall
    cv.hline(9, 14, 41, C("glass", 5))
    cv.put(16, 42, C("glass", 4))

    # Strictly rectangular vertical timber stall walls (x=4..42, y=13..39 — zero trapezoid!)
    cv.box(4, 13, 42, 39, C("cedar", 3), C("wood", 0))
    # Outer left, center divider, and outer right timber posts
    for px0 in (4, 22, 40):
        cv.rect(px0, 13, px0 + 2, 39, C("cedar", 3))
        cv.vline(px0, 13, 39, C("cedar", 5))
        cv.vline(px0 + 2, 13, 39, C("wood", 1))

    # Left Stall Interior (Coin Shower, x=7..21, y=15..38)
    cv.rect(7, 15, 21, 38, C("darkwood", 2))
    for wy in range(18, 37, 3):
        cv.hline(7, 21, wy, C("wood", 2))
    # Chrome showerhead & water pipe inside top of left stall
    cv.vline(17, 15, 18, C("steel", 5))
    cv.hline(15, 18, 18, C("steel", 6))
    cv.put(15, 19, C("glass", 6))
    cv.put(17, 20, C("glass", 5))
    # Curtain rod + Blue-and-White Striped Shower Curtain drawn 2/3 across (x=7..16, y=16..37)
    cv.hline(7, 21, 16, C("steel", 5))
    for cy in range(17, 38):
        for cx in range(7, 17):
            fold = (cx - 7) % 4
            is_blue = (fold < 2)
            bottom_wave = (cy == 37 and fold in (1, 3))
            if bottom_wave:
                continue
            if is_blue:
                cv.put(cx, cy, C("blue", 4 if fold == 0 else 3))
            else:
                cv.put(cx, cy, C("white", 6 if fold == 2 else 4))
    cv.vline(16, 17, 36, C("blue", 1))

    # Center Divider 100-Yen Coin Shower Box (x=21..25, y=22..27)
    cv.box(21, 22, 25, 27, C("yellow", 4), C("wood", 0))
    cv.hline(22, 24, 23, C("yellow", 5))
    cv.put(23, 25, C("steel", 6))  # coin slot

    # Right Stall Interior (Changing Stall 更衣室, x=25..39, y=15..38)
    cv.rect(25, 15, 39, 38, C("darkwood", 1))
    cv.hline(25, 39, 16, C("steel", 5))
    # Red-and-White Striped Curtain hanging across doorway (x=26..39, y=17..37) with center split
    for cy in range(17, 38):
        for cx in range(26, 40):
            if cx == 32 and cy >= 28:
                continue  # slight natural center slit
            fold = (cx - 26) % 4
            is_red = (fold < 2)
            if cy == 37 and fold in (1, 3):
                continue
            if is_red:
                cv.put(cx, cy, C("red", 4 if fold == 0 else 3))
            else:
                cv.put(cx, cy, C("white", 6 if fold == 2 else 4))

    # Small wooden stall plaques under eave ('シャワー' blue / '更衣' red)
    cv.box(11, 14, 17, 16, C("cream", 6), C("wood", 1))
    cv.hline(12, 16, 15, C("blue", 3))
    cv.box(29, 14, 35, 16, C("cream", 6), C("wood", 1))
    cv.hline(30, 34, 15, C("red", 3))

    # Deep 3/4 Corrugated Metal & Timber Roof Top Plane (x=3..43, y=3..12 -> 10px deep!)
    cv.box(3, 3, 43, 12, C("coolwhite", 4), C("steel", 1))
    for rx in range(5, 42):
        rib = (rx - 5) % 3
        tone = 5 if rib == 0 else (4 if rib == 1 else 2)
        for ry in range(4, 12):
            cv.put(rx, ry, C("coolwhite", tone if ry < 9 else max(1, tone - 1)))
    # Timber perimeter roof frame
    cv.hline(4, 42, 4, C("cedar", 5))
    cv.hline(3, 43, 12, C("white", 6))  # 1px crisp front roof eave
    cv.hline(4, 42, 13, C("kuro", 1))   # 1px under-eave shadow

    # Rooftop Blue Solar/Water Barrel Tank perched on 3/4 roof (x=8..21, y=2..7)
    cv.rect(9, 2, 20, 7, C("blue", 4))
    cv.hline(9, 20, 2, C("blue", 1))
    cv.hline(10, 19, 3, C("blue", 5))
    cv.hline(10, 19, 6, C("blue", 2))
    cv.hline(9, 20, 7, C("blue", 1))
    cv.vline(8, 3, 6, C("blue", 1))
    cv.vline(21, 3, 6, C("blue", 1))
    # Tank straps & feed pipe
    cv.vline(12, 3, 6, C("steel", 5))
    cv.vline(17, 3, 6, C("steel", 5))
    cv.hline(21, 24, 5, C("steel", 5))
    cv.vline(24, 5, 10, C("steel", 4))

    return cv.im


# ---------------------------------------------------------------------------
# 9. jp-j05-beach-volleyball (64x32, 4x2, Class C)
# ---------------------------------------------------------------------------
def make_beach_volleyball() -> Image.Image:
    cv = Canvas(64, 32)

    # Crisp 3/4 cast net shadow line on sand below net (shifted down-right from posts!)
    cv.shadow_oval(9, 27, 4.0, 1.8)
    cv.shadow_oval(57, 27, 4.0, 1.8)
    for sx in range(11, 57):
        cv.put(sx, 27, C("kuro", 1))
        if sx % 2 == 0:
            cv.put(sx, 26, C("kuro", 2))

    # Blue court boundary ribbon markers & guy-rope sand pegs on outer left/right
    cv.rect(2, 25, 3, 27, C("yellow", 4))  # left sand stake
    cv.line(3, 25, 6, 8, C("straw", 4))    # left taut guy rope
    cv.rect(60, 25, 61, 27, C("yellow", 4))  # right sand stake
    cv.line(60, 25, 57, 8, C("straw", 4))    # right taut guy rope
    # Partial blue boundary court tape markers at post bases
    cv.hline(5, 16, 28, C("blue", 4))
    cv.hline(47, 58, 28, C("blue", 4))

    # Taut Beach Volleyball Net (x=10..53, y=5..19) with transparent mesh openings!
    # Crisp white canvas top tape (y=5..6) & yellow bottom tension band (y=18..19)
    cv.hline(10, 53, 5, C("white", 6))
    cv.hline(10, 53, 6, C("coolwhite", 3))
    cv.hline(10, 53, 18, C("yellow", 5))
    cv.hline(10, 53, 19, C("yellow", 2))
    # Open pixel grid mesh (y=7..17): 1px cords every 3px horizontally, 2px vertically -> real holes!
    for my in range(7, 18):
        for mx in range(10, 54):
            is_vline = ((mx - 10) % 3 == 0)
            is_hline = ((my - 7) % 2 == 1)
            if is_vline and is_hline:
                cv.put(mx, my, C("white", 5))
            elif is_vline or is_hline:
                cv.put(mx, my, C("coolwhite", 2))

    # Red-and-white vertical fiberglass side antennas rising above net (x=11 and x=52, y=1..18)
    for ax in (11, 52):
        for ay in range(1, 19):
            cv.put(ax, ay, C("red", 4) if ((ay // 2) % 2 == 0) else C("white", 6))

    # Left & Right Sturdy Wooden Posts (4px cylindrical columns + blue safety pads)
    for px0 in (6, 54):
        # Elliptical rounded top cap (y=3..4)
        cv.hline(px0 + 1, px0 + 2, 3, C("cedar", 6))
        cv.hline(px0, px0 + 3, 4, C("cedar", 5))
        for py in range(5, 28):
            if 15 <= py <= 25:
                # Blue safety padding sleeve
                cv.put(px0, py, C("blue", 2))
                cv.put(px0 + 1, py, C("blue", 5))
                cv.put(px0 + 2, py, C("blue", 4))
                cv.put(px0 + 3, py, C("blue", 1))
            else:
                cv.put(px0, py, C("wood", 2))
                cv.put(px0 + 1, py, C("cedar", 5))
                cv.put(px0 + 2, py, C("cedar", 3))
                cv.put(px0 + 3, py, C("wood", 0))
        cv.hline(px0, px0 + 3, 15, C("yellow", 4))
        cv.hline(px0, px0 + 3, 25, C("yellow", 3))

    # Colorful Striped Japanese Summer Beach Volleyball resting on foreground sand (cx=40.5, cy=24.5)
    cv.shadow_oval(41.5, 28.5, 4.5, 1.8)
    vcx, vcy, vr = 40.5, 24.5, 4.1
    for y in range(20, 30):
        for x in range(36, 46):
            nx = (x - vcx) / vr
            ny = (y - vcy) / vr
            d = nx * nx + ny * ny
            if d <= 1.0:
                if d >= 0.78:
                    cv.put(x, y, C("blue", 1))
                else:
                    # Mikasa-style tri-color curved volleyball panels (yellow / blue / white)
                    band = int(math.floor((nx * 1.4 + ny * 0.9 + 2.0) * 1.6)) % 3
                    hi = (nx + ny < -0.25)
                    if band == 0:
                        cv.put(x, y, C("yellow", 5 if hi else 4))
                    elif band == 1:
                        cv.put(x, y, C("blue", 5 if hi else 3))
                    else:
                        cv.put(x, y, C("white", 6 if hi else 4))
    cv.put(39, 22, C("white", 6))  # crisp top-left highlight

    return cv.im


# ---------------------------------------------------------------------------
# 10. jp-j05-palm-tree-shonan (48x64, 3x4, Class C, --urban-class tree-boulevard)
# ---------------------------------------------------------------------------
def _draw_palm_frond(
    cv: Canvas,
    x0: float,
    y0: float,
    ctrl_x: float,
    ctrl_y: float,
    x1: float,
    y1: float,
    *,
    tier: str,
    pinna_len: int,
    droop: float,
) -> None:
    """Sculpt an organic arching Phoenix palm frond with serrated drooping pinnae leaflets."""
    steps = 26
    spine_pts: list[tuple[int, int, float]] = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        bx = mt * mt * x0 + 2 * mt * t * ctrl_x + t * t * x1
        by = mt * mt * y0 + 2 * mt * t * ctrl_y + t * t * y1
        spine_pts.append((int(round(bx)), int(round(by)), t))

    # Tier palette ramps (zero flat lollipop: multi-layered foliage + coastal emerald sheen)
    if tier == "back":
        c_out = C("foliage", 0)
        c_dark = C("foliage", 1)
        c_mid = C("foliage", 2)
        c_lit = C("foliage", 3)
        c_spine = C("foliage", 3)
    elif tier == "mid":
        c_out = C("foliage", 0)
        c_dark = C("foliage", 2)
        c_mid = C("foliage", 3)
        c_lit = C("foliage", 4)
        c_spine = C("foliage", 5)
    else:  # bright sunlit upper-left / crown fronds
        c_out = C("foliage", 1)
        c_dark = C("foliage", 3)
        c_mid = C("foliage", 4)
        c_lit = C("foliage", 5)
        c_spine = C("foliage", 6)

    dir_x = 1 if x1 >= x0 else -1

    # Draw individual feather-like drooping pinnae along the arching rachis
    for idx, (sx, sy, t) in enumerate(spine_pts):
        if idx % 2 == 1 and t > 0.25:
            continue
        taper = math.sin(min(1.0, max(0.05, t)) * math.pi)
        plen = max(2, int(round(pinna_len * (0.45 + 0.70 * taper))))
        # Upper-side leaflets (shorter, catching sun)
        up_len = max(1, plen // 2)
        for k in range(1, up_len + 1):
            ux = sx + dir_x * (k // 2)
            uy = sy - k
            col = c_out if k == up_len else (c_lit if sy < 19 else c_mid)
            if tier == "front" and k == 1 and sy < 16:
                col = C("foliage", 6)
            cv.put(ux, uy, col)
        # Lower drooping feather pinnae (longer, serrated tips separating cleanly!)
        for k in range(1, plen + 1):
            lx = sx + int(round(dir_x * k * 0.28))
            ly = sy + int(round(k * droop))
            if k == plen:
                col = c_out
            elif k >= plen - 1:
                col = c_dark
            elif k <= 2 and sy < 20:
                col = c_lit if tier != "back" else c_mid
            else:
                col = c_mid
            cv.put(lx, ly, col)
            if k < plen - 1 and plen >= 4:
                cv.put(lx - dir_x, ly, c_dark if k >= plen - 2 else c_mid)

    # Central curved rachis spine drawn crisp on top
    for sx, sy, t in spine_pts:
        if t < 0.88:
            cv.put(sx, sy, c_spine if t < 0.55 else c_mid)
        else:
            cv.put(sx, sy, c_out)


def make_palm_tree_shonan() -> Image.Image:
    cv = Canvas(48, 64)

    # 1. Crisp serrated 2-step opaque ground shadow matching mc-c-city-tree-keyaki.png
    s_core = C("kuro", 1)
    s_rim = C("kuro", 2)
    scx, scy, srx, sry = 25.0, 56.5, 16.5, 5.2
    for y in range(50, 63):
        for x in range(7, 45):
            nx = (x - scx) / srx
            ny = (y - scy) / sry
            jag = 0.08 * (((x * 7 + y * 3) % 5) - 2)
            d = nx * nx + ny * ny + jag
            if d <= 0.78:
                cv.put(x, y, s_core)
            elif d <= 0.98 and (x + y) % 2 == 0:
                cv.put(x, y, s_rim)
    # Detached diagonal pixel rim accents on left & right like keyaki gold anchor
    for i in range(4):
        cv.put(8 + i, 56 - i, s_rim)
        cv.put(41 - i, 59 - i, s_rim)

    # 2. Textured diamond-ringed Shonan Phoenix palm trunk (y=28..59)
    for y in range(28, 60):
        if y >= 55:
            # Flared root base anchored into ground shadow
            flare = (y - 54)
            x_l = 20 - flare // 2
            x_r = 28 + (flare + 1) // 2
        elif y <= 33:
            # Swollen pineapple-like leaf-scar crown capital (Phoenix canariensis signature!)
            swell = (34 - y) // 2
            x_l = 20 - swell
            x_r = 27 + swell
        else:
            # Slight graceful coastal curve
            curve = int(round(math.sin((y - 34) / 22.0 * math.pi) * 1.0))
            x_l = 21 - curve
            x_r = 27 - curve

        ring_row = (y % 3)
        width = max(1, x_r - x_l)
        for x in range(x_l, x_r + 1):
            rel = (x - x_l) / width
            if x == x_l or x == x_r:
                cv.put(x, y, C("darkwood", 1))
                continue
            # Diamond leaf-scar pattern every 3px vertically, staggered horizontally
            is_scar_ridge = (ring_row == 0) or (ring_row == 1 and (x + y // 3) % 2 == 0)
            if y <= 33:
                # Fibrous golden-brown pineapple capital scars
                if is_scar_ridge:
                    col = C("cedar", 4 if rel < 0.45 else (3 if rel < 0.75 else 2))
                else:
                    col = C("wood", 2 if rel < 0.55 else 1)
            else:
                if is_scar_ridge:
                    col = C("soil", 5 if rel < 0.35 else (4 if rel < 0.68 else 2))
                else:
                    col = C("wood", 3 if rel < 0.4 else (2 if rel < 0.72 else 1))
            cv.put(x, y, col)

    # Dry golden-olive old petiole stubs right under the green crown (y=27..31)
    for dx, dy in ((-5, 29), (-3, 30), (0, 30), (3, 30), (5, 29)):
        cv.rect(23 + dx, dy, 24 + dx, dy + 1, C("straw", 3 if dx <= 0 else 2))
        cv.put(23 + dx, dy + 2, C("wood", 1))

    # 3. Deep inner crown shadow pocket (never a round lollipop — ragged star core!)
    for rx, ry, rrad in ((23, 21, 6.5), (19, 20, 4.5), (28, 22, 5.0), (24, 16, 4.5)):
        cv.ellipse_fill(rx, ry, rrad, rrad * 0.75, C("foliage", 0))

    # 4. Tier 1 — Back/Lower deep-shaded arching fronds (radiating into distinct separated tips!)
    back_fronds = [
        (22, 24, 11, 21, 3, 31, 5, 0.95),    # Lower-left drooping frond
        (25, 24, 37, 21, 45, 32, 5, 0.95),   # Lower-right drooping frond
        (22, 19, 9, 10, 2, 19, 5, 0.85),     # Mid-back left frond
        (25, 19, 38, 10, 46, 21, 5, 0.85),   # Mid-back right frond
        (23, 17, 16, 4, 9, 8, 4, 0.75),      # High-back upper-left
        (25, 17, 33, 5, 40, 10, 4, 0.80),    # High-back upper-right
    ]
    for x0, y0, cx, cy, x1, y1, plen, drp in back_fronds:
        _draw_palm_frond(cv, x0, y0, cx, cy, x1, y1, tier="back", pinna_len=plen, droop=drp)

    # 5. Tier 2 — Mid-canopy lush coastal emerald arching fronds
    mid_fronds = [
        (23, 22, 12, 16, 3, 25, 6, 0.90),    # Lush left-lower arch
        (25, 22, 36, 17, 44, 27, 6, 0.90),   # Lush right-lower arch
        (23, 23, 18, 25, 13, 34, 4, 0.95),   # Front-left hanging skirt frond
        (25, 23, 30, 25, 35, 34, 4, 0.95),   # Front-right hanging skirt frond
        (24, 18, 24, 4, 27, 2, 4, 0.70),     # Tall cresting central plume
    ]
    for x0, y0, cx, cy, x1, y1, plen, drp in mid_fronds:
        _draw_palm_frond(cv, x0, y0, cx, cy, x1, y1, tier="mid", pinna_len=plen, droop=drp)

    # 6. Tier 3 — Front sunlit Shonan breeze fronds (upper-left bright highlight + foreground arches)
    front_fronds = [
        (23, 19, 12, 8, 4, 14, 5, 0.82),     # Sunlit upper-left main arch
        (24, 18, 18, 5, 13, 4, 4, 0.72),     # Sunlit crown-left fountain frond
        (25, 19, 34, 9, 43, 16, 5, 0.85),    # Breezy upper-right arch
        (24, 21, 22, 15, 18, 26, 4, 0.92),   # Center-front foreshortened frond curving toward viewer!
    ]
    for x0, y0, cx, cy, x1, y1, plen, drp in front_fronds:
        _draw_palm_frond(cv, x0, y0, cx, cy, x1, y1, tier="front", pinna_len=plen, droop=drp)

    # 7. Crisp coastal emerald & sunlit leaflet cluster accents + deep crevice pockets
    emerald_clusters = [
        (14, 9), (16, 8), (19, 6), (22, 6), (11, 12), (9, 14),
        (28, 9), (32, 11), (16, 16), (20, 17),
    ]
    for ex, ey in emerald_clusters:
        if cv.get(ex, ey)[3] == 255:
            cv.put(ex, ey, C("green", 4))
            if cv.get(ex - 1, ey - 1)[3] == 255:
                cv.put(ex - 1, ey - 1, C("foliage", 6))

    # Deep leaf-valley pockets near crown hub so individual fronds stay boldly separated
    for vx, vy in ((20, 21), (24, 22), (27, 21), (17, 19), (30, 20)):
        cv.put(vx, vy, C("foliage", 0))
        cv.put(vx, vy + 1, C("foliage", 1))

    return cv.im


# ---------------------------------------------------------------------------
# Registry & Verification + 4x Contact Sheet Builder
# ---------------------------------------------------------------------------
SPRITES: list[tuple[str, int, int, str, Callable[[], Image.Image]]] = [
    ("jp-j05-umi-no-ie-main", 64, 48, "A", make_umi_no_ie_main),
    ("jp-j05-umi-no-ie-rental", 64, 48, "A", make_umi_no_ie_rental),
    ("jp-j05-beach-parasol-red", 48, 32, "C", make_beach_parasol_red),
    ("jp-j05-beach-parasol-blue", 48, 32, "C", make_beach_parasol_blue),
    ("jp-j05-surfboard-rack-wd", 48, 32, "C", make_surfboard_rack_wd),
    ("jp-j05-lifeguard-tower", 32, 64, "C", make_lifeguard_tower),
    ("jp-j05-beach-flag-swim", 32, 48, "C", make_beach_flag_swim),
    ("jp-j05-beach-shower-hut", 48, 48, "A", make_beach_shower_hut),
    ("jp-j05-beach-volleyball", 64, 32, "C", make_beach_volleyball),
    ("jp-j05-palm-tree-shonan", 48, 64, "C", make_palm_tree_shonan),
]


def _assert_clean(name: str, im: Image.Image, exp_w: int, exp_h: int) -> None:
    assert im.size == (exp_w, exp_h), f"{name}: expected {exp_w}x{exp_h}, got {im.size}"
    pixels = im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata()
    for r, g, b, a in pixels:
        assert a in (0, 255), f"{name}: non-binary alpha {a}"
        if a == 255:
            assert (r, g, b) != (0, 0, 0), f"{name}: pure black #000000 forbidden"
            assert (r, g, b) in ALLOWED_RGB, f"{name}: RGB {(r, g, b)} not in fable-city.json"


def build_preview_4x(written: list[tuple[str, str, Path]]) -> None:
    """Build 4x nearest-neighbor QA contact sheet with labels & 1x corner thumbnails."""
    cols = 5
    rows = (len(written) + cols - 1) // cols
    cell_w, cell_h = 284, 316
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (24, 28, 38, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (sid, fcls, path) in enumerate(written):
        c, r = idx % cols, idx // cols
        x0, y0 = c * cell_w, r * cell_h
        im = Image.open(path).convert("RGBA")
        w, h = im.size

        # Checkerboard stage box so transparent mesh/fronds/shadows read unmistakably
        sx0, sy0, sx1, sy1 = x0 + 8, y0 + 28, x0 + cell_w - 8, y0 + cell_h - 8
        for cy in range(sy0, sy1, 8):
            for cx in range(sx0, sx1, 8):
                chk = ((cx // 8) + (cy // 8)) % 2
                fill = (46, 52, 66, 255) if chk == 0 else (38, 43, 56, 255)
                draw.rectangle([cx, cy, min(sx1, cx + 7), min(sy1, cy + 7)], fill=fill)
        draw.rectangle([sx0, sy0, sx1, sy1], outline=(78, 88, 110, 255))

        label = f"{idx + 1}. {sid}"
        meta = f"{w}x{h} ({w // 16}x{h // 16}t, Class {fcls})"
        draw.text((x0 + 10, y0 + 4), label, fill=(235, 240, 250, 255))
        draw.text((x0 + 10, y0 + 15), meta, fill=(160, 175, 200, 255))

        # 4x nearest-neighbor main sprite centered in stage
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        px = sx0 + ((sx1 - sx0) - im4.width) // 2
        py = sy0 + ((sy1 - sy0) - im4.height) // 2 + 8
        sheet.alpha_composite(im4, (px, py))

        # 1x corner thumbnail badge at top-right of stage
        tx1 = sx1 - 6
        ty0 = sy0 + 6
        tw_box = max(w + 8, 36)
        th_box = h + 16
        tx0 = tx1 - tw_box
        draw.rectangle([tx0, ty0, tx1, ty0 + th_box], fill=(26, 30, 40, 235), outline=(96, 108, 134, 255))
        draw.text((tx0 + 4, ty0 + 2), "1x", fill=(180, 195, 220, 255))
        sheet.alpha_composite(im, (tx0 + (tw_box - w) // 2, ty0 + 13))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    written: list[tuple[str, str, Path]] = []
    for sid, w, h, fcls, fn in SPRITES:
        im = fn()
        _assert_clean(sid, im, w, h)
        out_p = PIECES_DIR / f"{sid}.png"
        im.save(out_p)
        written.append((sid, fcls, out_p))
        print(f"Wrote {out_p.name} ({w}x{h}, Class {fcls})")

    build_preview_4x(written)
    print(f"Wrote 4x QA contact sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
