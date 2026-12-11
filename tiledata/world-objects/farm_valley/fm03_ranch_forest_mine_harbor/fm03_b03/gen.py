#!/usr/bin/env python3
"""Strict 1-Pass generator for farm_valley / fm03_ranch_forest_mine_harbor / fm03_b03.

 Rural harbor, fishing village dock, fishing & lighthouse props (10 items).
 Locked palette: harness/object-gen-v2/palettes/farm-valley.json (pv=0, av=0, no #000000).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


class Palette:
    """Strict lookup against locked farm-valley.json ramps."""

    def __init__(self, path: Path) -> None:
        raw = json.loads(path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        self.allowed_rgb: set[tuple[int, int, int]] = set()
        for name, hexes in raw["ramps"].items():
            cols: list[RGBA] = []
            for h in hexes:
                s = h.strip()
                rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
                if rgb == (0, 0, 0):
                    raise ValueError(f"Pure black forbidden in palette {name}")
                cols.append((rgb[0], rgb[1], rgb[2], 255))
                self.allowed_rgb.add(rgb)
            self.ramps[name] = cols

    def __call__(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        if idx < 0 or idx >= len(arr):
            raise IndexError(f"Ramp {ramp!r} index {idx} out of range 0..{len(arr) - 1}")
        return arr[idx]


class PixelCanvas:
    """Exact binary-alpha pixel canvas with crisp 16-bit drawing primitives."""

    def __init__(self, w: int, h: int, pal: Palette) -> None:
        self.w = w
        self.h = h
        self.pal = pal
        self.px: list[list[RGBA]] = [[CLEAR for _ in range(w)] for _ in range(h)]

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def set(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and col is not None:
            self.px[y][x] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return CLEAR

    def is_opaque(self, x: int, y: int) -> bool:
        return self.get(x, y)[3] == 255

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA, thick: int = 1) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            if thick <= 1:
                self.set(x, y, col)
            else:
                r = thick // 2
                for oy in range(-r, thick - r):
                    for ox in range(-r, thick - r):
                        self.set(x + ox, y + oy, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def rect(self, x0: int, y0: int, x1: int, y1: int, fill: RGBA | None = None, outline: RGBA | None = None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        if fill is not None:
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    self.set(x, y, fill)
        if outline is not None:
            self.hline(x0, x1, y0, outline)
            self.hline(x0, x1, y1, outline)
            self.vline(x0, y0, y1, outline)
            self.vline(x1, y0, y1, outline)

    def ellipse_box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: RGBA | Callable[[int, int], RGBA | None] | None = None,
        outline: RGBA | None = None,
    ) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        cx = (x0 + x1) / 2.0
        cy = (y0 + y1) / 2.0
        rx = max(0.5, (x1 - x0 + 1) / 2.0)
        ry = max(0.5, (y1 - y0 + 1) / 2.0)
        inside: set[tuple[int, int]] = set()
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    inside.add((x, y))
                    if fill is not None:
                        c = fill(x, y) if callable(fill) else fill
                        if c is not None:
                            self.set(x, y, c)
        if outline is not None:
            for (x, y) in inside:
                if (
                    (x - 1, y) not in inside
                    or (x + 1, y) not in inside
                    or (x, y - 1) not in inside
                    or (x, y + 1) not in inside
                ):
                    self.set(x, y, outline)

    def poly(
        self,
        pts: list[tuple[int, int]],
        fill: RGBA | Callable[[int, int], RGBA | None] | None = None,
        outline: RGBA | None = None,
    ) -> None:
        if len(pts) < 3:
            return
        min_y = max(0, min(p[1] for p in pts))
        max_y = min(self.h - 1, max(p[1] for p in pts))
        n = len(pts)
        if fill is not None:
            for y in range(min_y, max_y + 1):
                yc = y + 0.5
                xs: list[float] = []
                for i in range(n):
                    x0, y0 = pts[i]
                    x1, y1 = pts[(i + 1) % n]
                    if (y0 <= yc < y1) or (y1 <= yc < y0):
                        t = (yc - y0) / (y1 - y0)
                        xs.append(x0 + t * (x1 - x0))
                xs.sort()
                for j in range(0, len(xs) - 1, 2):
                    xa = max(0, int(math.floor(xs[j] + 0.5)))
                    xb = min(self.w - 1, int(math.ceil(xs[j + 1] - 0.5)))
                    for x in range(xa, xb + 1):
                        c = fill(x, y) if callable(fill) else fill
                        if c is not None:
                            self.set(x, y, c)
        if outline is not None:
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                self.line(x0, y0, x1, y1, outline)

    def outline_mask(
        self,
        coords: set[tuple[int, int]],
        outline_top_left: RGBA,
        outline_bottom_right: RGBA | None = None,
    ) -> None:
        obr = outline_bottom_right or outline_top_left
        for (x, y) in list(coords):
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.w and 0 <= ny < self.h and (nx, ny) not in coords:
                    if not self.is_opaque(nx, ny):
                        col = outline_top_left if (dx + dy) < 0 else obr
                        self.set(nx, ny, col)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h), CLEAR)
        flat: list[RGBA] = [col for row in self.px for col in row]
        im.putdata(flat)
        return im


# ---------------------------------------------------------------------------
# 1. fm-w03-hrb-boat.png — 64x48 (4x3, Class A)
#    Cheerful wooden coastal fishing boat with wheelhouse cabin, lifebuoy, and coiled nets
# ---------------------------------------------------------------------------
def draw_boat(p: Palette) -> Image.Image:
    cv = PixelCanvas(64, 48, p)

    # Sheer and keel profiles across x = 3..60 (bow at left x=3, stern at right x=60)
    def sheer_top_far(x: int) -> int:
        # Far (starboard) gunwale arc
        t = (x - 3) / 57.0
        return int(round(19 - 5.2 * math.sin(math.pi * (t ** 0.85)) + 1.5 * t))

    def sheer_near(x: int) -> int:
        # Near (port) gunwale arc — lower on screen to expose wide 3/4 deck plane
        t = (x - 3) / 57.0
        return int(round(20 + 7.2 * math.sin(math.pi * (t ** 0.9)) + 1.5 * t))

    def keel_y(x: int) -> int:
        t = (x - 3) / 57.0
        if t < 0.16:
            # Raked bow stem
            u = t / 0.16
            return int(round(22 + 20 * (u ** 0.75)))
        if t > 0.88:
            u = (1.0 - t) / 0.12
            return int(round(35 + 7 * (u ** 0.8)))
        return int(round(42 + 1.5 * math.sin(math.pi * (t - 0.16) / 0.72)))

    # Subtle harbor water contact collar & foam ripples under hull (y=39..46)
    cv.ellipse_box(5, 39, 59, 46, fill=p("glass", 2))
    cv.ellipse_box(7, 40, 57, 45, fill=p("glass", 1))
    for wx in (8, 9, 13, 14, 15, 22, 23, 31, 32, 33, 42, 43, 51, 52, 56):
        wy = min(45, keel_y(wx) + 1)
        cv.set(wx, wy, p("glass", 5))
        if wx % 2 == 0:
            cv.set(wx + 1, wy, p("white", 5))
    for wx in (11, 12, 19, 20, 28, 29, 38, 39, 47, 48, 54):
        cv.set(wx, 46, p("glass", 4))

    # 3/4 Open Deck & Far Bulwark (x = 4..59)
    for x in range(4, 60):
        yf = sheer_top_far(x)
        yn = sheer_near(x)
        # Far gunwale rail outline + honey oak cap
        cv.set(x, yf, p("darkwood", 1))
        cv.set(x, yf + 1, p("cha", 6) if x < 34 else p("cha", 5))
        # Inner starboard white bulwark visible above deck
        if yf + 2 < yn:
            cv.set(x, yf + 2, p("white", 4) if x < 36 else p("coolwhite", 3))
        # Sunlit cedar/oak deck planking (3/4 visible top face!)
        for y in range(yf + 3, yn):
            if (y - yf) % 3 == 0:
                col = p("floorwood", 3) if x < 42 else p("floorwood", 2)
            else:
                if x < 22:
                    col = p("cedar", 5) if (x + y) % 7 != 0 else p("floorwood", 4)
                elif x < 44:
                    col = p("floorwood", 4)
                else:
                    col = p("floorwood", 3) if (x + y) % 5 != 0 else p("floorwood", 4)
            # Deck frame shadow just inside near gunwale
            if y == yn - 1:
                col = p("wood", 3)
            cv.set(x, y, col)

    # Foredeck details (left bow x=6..19): bow stem cap, brass mooring cleat & coiled bow line
    cv.poly([(2, 19), (6, 17), (7, 21), (3, 22)], fill=p("cha", 5), outline=p("darkwood", 1))
    cv.set(4, 19, p("cha", 7))
    # Brass cleat on foredeck
    cv.hline(9, 12, 19, p("yellow", 5))
    cv.set(10, 20, p("cha", 4))
    cv.set(11, 20, p("cha", 3))
    # Coiled hemp bow rope on foredeck
    cv.ellipse_box(13, 19, 17, 22, fill=p("straw", 4), outline=p("cha", 3))
    cv.set(14, 20, p("straw", 5))
    cv.set(15, 20, p("cha", 6))

    # Aft working deck details (x=40..57): wooden fish-hold hatch + coiled turquoise fishing net + floats
    # Fish-hold hatch (3/4 top face + lip)
    cv.rect(40, 19, 47, 23, fill=p("cedar", 4), outline=p("wood", 1))
    cv.hline(41, 46, 20, p("cedar", 6))
    cv.hline(41, 46, 22, p("floorwood", 3))
    cv.set(43, 21, p("steel", 4))
    cv.set(44, 21, p("steel", 2))

    # Coiled coastal fishing net & red/white floats piled on aft deck (x=48..57, y=17..25)
    for ny in range(17, 26):
        for nx in range(48, 57):
            if ((nx - 52) / 4.8) ** 2 + ((ny - 21) / 4.2) ** 2 <= 1.0:
                if (nx + ny) % 2 == 0:
                    cv.set(nx, ny, p("teal", 3) if ny < 21 else p("teal", 2))
                else:
                    cv.set(nx, ny, p("straw", 4) if nx < 53 else p("moss", 2))
    # Tiny net outline & glass/red floats on net pile
    cv.rect(50, 18, 51, 19, fill=p("red", 4))
    cv.set(50, 18, p("white", 6))
    cv.rect(54, 20, 55, 21, fill=p("red", 3))
    cv.set(54, 20, p("white", 5))
    cv.set(52, 22, p("glass", 6))

    # Stern transom top rail & wooden tiller post (x=58..61)
    cv.poly([(58, 17), (61, 19), (60, 35), (57, 37)], fill=p("white", 3), outline=p("ink", 1))
    cv.line(58, 17, 61, 19, p("cha", 5))
    cv.rect(59, 14, 60, 18, fill=p("floorwood", 3))
    cv.set(59, 14, p("cedar", 5))

    # Wheelhouse Cabin (mid-forward x=19..39, y=5..25) — strong 3/4 box + pitched roof!
    # Forward-left bulkhead (angled bow-facing front of cabin, x=20..26, y=8..24)
    cv.poly(
        [(20, 9), (26, 10), (26, 24), (20, 22)],
        fill=lambda x, y: p("white", 6) if y < 16 else p("white", 5),
        outline=p("ink", 1),
    )
    # Port-side broad cabin wall (x=26..38, y=10..25)
    cv.rect(26, 10, 38, 25, fill=p("white", 4), outline=p("ink", 1))
    cv.vline(27, 11, 24, p("white", 5))
    cv.hline(27, 37, 24, p("coolwhite", 2))
    # Lower blue cabin Wainscot trim matching hull
    cv.hline(21, 25, 21, p("blue", 3))
    cv.hline(27, 37, 23, p("blue", 2))

    # Forward wheelhouse windshield panes (cyan glass + diagonal glint)
    cv.rect(21, 11, 22, 15, fill=p("glass", 2))
    cv.set(21, 11, p("glass", 5))
    cv.set(22, 12, p("glass", 4))
    cv.rect(24, 11, 25, 15, fill=p("glass", 3))
    cv.set(24, 11, p("white", 6))
    cv.set(25, 13, p("glass", 5))

    # Port-side wheelhouse window (x=28..31, y=12..16)
    cv.rect(28, 12, 31, 16, fill=p("ink", 1))
    cv.rect(28, 12, 30, 15, fill=p("glass", 3))
    cv.set(28, 12, p("white", 6))
    cv.set(29, 13, p("glass", 5))
    cv.hline(28, 31, 16, p("cha", 5))

    # Warm wooden wheelhouse sliding door (x=33..37, y=12..24)
    cv.rect(33, 12, 37, 24, fill=p("floorwood", 3), outline=p("darkwood", 1))
    cv.vline(34, 13, 23, p("floorwood", 4))
    cv.rect(34, 13, 36, 16, fill=p("glass", 3))
    cv.set(34, 13, p("glass", 6))
    cv.set(34, 19, p("yellow", 5))  # brass door handle

    # Wheelhouse 3/4 Roof (distinct visible top face! x=18..40, y=5..10)
    cv.poly(
        [(21, 5), (39, 6), (40, 10), (26, 10), (18, 9)],
        fill=lambda x, y: p("blue", 5) if y <= 6 or x < 25 else (p("blue", 4) if y <= 8 else p("blue", 3)),
        outline=p("ink", 1),
    )
    cv.hline(22, 37, 6, p("blue", 5))
    cv.hline(26, 39, 10, p("blue", 2))
    # Roof mast stub, amber beacon lamp & brass foghorn
    cv.vline(29, 1, 6, p("cha", 5))
    cv.vline(30, 2, 6, p("wood", 2))
    cv.set(29, 1, p("yellow", 5))
    cv.set(30, 1, p("orange", 4))
    cv.hline(23, 25, 6, p("yellow", 5))
    cv.set(22, 6, p("cha", 6))

    # Outer Near Hull Elevation (port side front face, y = sheer_near(x)..keel_y(x))
    for x in range(3, 60):
        yn = sheer_near(x)
        yk = keel_y(x)
        if yk < yn:
            continue
        # Warm oak gunwale rub-rail along sheer_near
        cv.set(x, yn, p("darkwood", 1))
        cv.set(x, yn + 1, p("cha", 6) if x < 34 else p("cha", 4))
        # Cheerful blue sheer stripe (2..3px tall)
        b_hi = p("blue", 4) if x < 24 else (p("blue", 3) if x < 46 else p("blue", 2))
        b_lo = p("blue", 3) if x < 24 else (p("blue", 2) if x < 46 else p("blue", 1))
        if yn + 2 <= yk:
            cv.set(x, yn + 2, b_hi)
        if yn + 3 <= yk:
            cv.set(x, yn + 3, b_lo)
        # White clinker-planked hull middle + deep blue waterline boot-top
        for y in range(yn + 4, yk):
            dist_from_keel = yk - y
            if dist_from_keel <= 3:
                # Blue antifouling waterline band
                if dist_from_keel == 3:
                    col = p("red", 3) if x < 36 else p("red", 2)  # crisp thin red boot-stripe!
                else:
                    col = p("blue", 2) if x < 25 else (p("blue", 1) if x < 46 else p("navy", 1))
            else:
                # White clinker planks with top-left key light (bright bow, cooler stern/belly)
                rel = y - (yn + 4)
                is_lap = (rel % 4 == 3)
                if is_lap:
                    col = p("coolwhite", 3) if x < 34 else p("coolwhite", 2)
                else:
                    if x < 18 and dist_from_keel > 6:
                        col = p("white", 6)
                    elif x < 38 and dist_from_keel > 5:
                        col = p("white", 5)
                    elif x < 50:
                        col = p("white", 4)
                    else:
                        col = p("coolwhite", 3)
            cv.set(x, y, col)
        # Crisp hull bottom/stem outline (never #000000)
        cv.set(x, yk, p("ink", 0))

    # Connect bow stem crisp edge (x=2..6)
    cv.line(2, 19, 4, 26, p("ink", 0))
    cv.line(3, 19, 5, 26, p("white", 6))
    # Bow hawsehole & small anchor chain detail
    cv.set(8, 25, p("ink", 0))
    cv.set(9, 25, p("steel", 3))
    cv.set(8, 26, p("steel", 4))

    # Cheerful Red-and-White Lifebuoy mounted on cabin/bulwark (x=26..32, y=17..23)
    ring_cx, ring_cy = 29, 20
    for y in range(17, 24):
        for x in range(26, 33):
            d2 = (x - ring_cx) ** 2 + (y - ring_cy) ** 2
            if 3 <= d2 <= 10:
                # Alternating red and white quadrants
                if (x - ring_cx) * (y - ring_cy) >= 0:
                    col = p("red", 4) if (x + y) < (ring_cx + ring_cy) else p("red", 3)
                else:
                    col = p("white", 6) if y <= ring_cy else p("white", 4)
                cv.set(x, y, col)
            elif 11 <= d2 <= 14:
                cv.set(x, y, p("darkwood", 1))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 2. fm-w03-hrb-stall.png — 48x32 (3x2, Class A)
#    Wooden dockside fishmonger stand displaying silver fish on crushed ice and brass scale
# ---------------------------------------------------------------------------
def draw_stall(p: Palette) -> Image.Image:
    cv = PixelCanvas(48, 32, p)

    # Ground contact shadow
    cv.rect(4, 28, 43, 29, fill=p("darkwood", 1))
    cv.hline(5, 42, 30, p("darkwood", 0))

    # Back legs & under-counter storage shelf (y=19..28)
    cv.rect(8, 19, 10, 27, fill=p("wood", 2))
    cv.rect(37, 19, 39, 27, fill=p("wood", 2))
    # Slatted lower shelf (3/4 plane y=23..26)
    cv.rect(6, 23, 41, 26, fill=p("wood", 3), outline=p("darkwood", 1))
    cv.hline(7, 40, 24, p("floorwood", 3))

    # Under-shelf props: cedar brine tub on left (x=9..16, y=19..27) + woven fish basket on right (x=26..35, y=20..27)
    cv.rect(9, 20, 16, 27, fill=p("cedar", 3), outline=p("darkwood", 1))
    cv.vline(10, 21, 26, p("cedar", 5))
    cv.vline(11, 21, 26, p("cedar", 4))
    cv.hline(9, 16, 22, p("steel", 3))
    cv.hline(9, 16, 25, p("steel", 2))
    cv.hline(10, 15, 20, p("glass", 3))  # water inside tub

    # Woven reed basket under right side
    for by in range(20, 27):
        for bx in range(26, 35):
            col = p("cha", 5) if (bx + by) % 2 == 0 else p("cha", 3)
            if bx == 26 or bx == 34 or by == 26:
                col = p("darkwood", 1)
            cv.set(bx, by, col)
    cv.hline(27, 33, 20, p("straw", 5))

    # Front sturdy oak legs (x=4..7 and x=40..43, y=17..29)
    for lx in (4, 40):
        cv.rect(lx, 17, lx + 3, 29, fill=p("floorwood", 3), outline=p("darkwood", 1))
        cv.vline(lx + 1, 18, 28, p("floorwood", 4))
        cv.vline(lx + 2, 18, 28, p("wood", 3))

    # Counter Front Apron (x=3..44, y=15..19)
    cv.rect(3, 15, 44, 19, fill=p("floorwood", 3), outline=p("darkwood", 1))
    cv.hline(4, 43, 16, p("floorwood", 4))
    cv.hline(4, 43, 18, p("wood", 3))
    for nx in (6, 20, 33, 41):
        cv.set(nx, 17, p("steel", 4))

    # Hanging Chalkboard Price Sign on front-center-left (x=15..24, y=16..23)
    cv.rect(15, 16, 24, 23, fill=p("ink", 0), outline=p("floorwood", 3))
    cv.rect(16, 17, 23, 22, fill=p("ink", 1))
    # Tiny chalk fish doodle + price marks
    cv.hline(17, 20, 19, p("coolwhite", 5))
    cv.set(18, 18, p("coolwhite", 5))
    cv.set(21, 18, p("coolwhite", 4))
    cv.set(21, 20, p("coolwhite", 4))
    cv.hline(17, 22, 21, p("yellow", 5))

    # 3/4 Counter Top Plane (x=2..45, y=5..15)
    # Slightly angled perspective trapezoid/box top
    cv.rect(2, 5, 45, 15, fill=p("floorwood", 4), outline=p("darkwood", 1))
    cv.hline(3, 44, 6, p("cedar", 6))
    cv.vline(3, 6, 14, p("cedar", 5))
    # Divider batten between crushed-ice fish bed (left x=4..32) and weighing board (right x=33..43)
    cv.vline(33, 6, 14, p("wood", 2))
    cv.vline(34, 6, 14, p("cedar", 5))

    # Crushed Ice Bed inside tray (x=4..32, y=7..14)
    for iy in range(7, 15):
        for ix in range(4, 33):
            h = (ix * 7 + iy * 13) % 11
            if h in (0, 1):
                col = p("white", 6)
            elif h in (2, 3, 4):
                col = p("coolwhite", 5)
            elif h in (5, 6, 7):
                col = p("coolwhite", 4)
            elif h in (8, 9):
                col = p("glass", 6)
            else:
                col = p("glass", 5)
            if iy == 7 and ix % 3 == 0:
                col = p("glass", 4)  # tray inner shadow
            cv.set(ix, iy, col)

    # Helper to draw plump diagonal coastal fish on ice
    def draw_ice_fish(fx: int, fy: int, red_snapper: bool = False) -> None:
        # Diagonal body from head (fx, fy+3) to tail (fx+5, fy)
        back = p("red", 3) if red_snapper else p("tile", 2)
        mid = p("red", 4) if red_snapper else p("tile", 4)
        belly = p("orange", 5) if red_snapper else p("white", 6)
        tail = p("red", 2) if red_snapper else p("tile", 3)
        # Body pixels
        cv.set(fx, fy + 3, mid)
        cv.set(fx + 1, fy + 2, back)
        cv.set(fx + 1, fy + 3, belly)
        cv.set(fx + 1, fy + 4, mid)
        cv.set(fx + 2, fy + 1, back)
        cv.set(fx + 2, fy + 2, mid)
        cv.set(fx + 2, fy + 3, belly)
        cv.set(fx + 3, fy + 1, back)
        cv.set(fx + 3, fy + 2, belly)
        cv.set(fx + 4, fy + 1, mid)
        # Forked V-tail
        cv.set(fx + 5, fy, tail)
        cv.set(fx + 5, fy + 2, tail)
        # Crisp dark eye
        cv.set(fx + 1, fy + 3, p("ink", 0))
        cv.set(fx + 2, fy + 3, belly)

    draw_ice_fish(5, 8, red_snapper=False)
    draw_ice_fish(12, 8, red_snapper=False)
    draw_ice_fish(19, 8, red_snapper=False)
    draw_ice_fish(25, 8, red_snapper=True)

    # Right counter wooden cutting/weighing deck (x=34..44, y=7..14)
    cv.rect(35, 7, 43, 14, fill=p("cedar", 5))
    cv.hline(35, 43, 10, p("cedar", 4))
    cv.hline(35, 43, 13, p("cedar", 4))

    # Vintage Brass Fishmonger Scale standing above right counter (x=35..43, y=1..13)
    # Scale base on counter
    cv.rect(36, 11, 42, 13, fill=p("cha", 5), outline=p("darkwood", 1))
    cv.hline(37, 41, 11, p("yellow", 5))
    # Pedestal neck
    cv.rect(38, 8, 40, 11, fill=p("cha", 4))
    cv.set(39, 9, p("yellow", 4))
    # Round dial head (x=36..42, y=2..8)
    cv.ellipse_box(36, 2, 42, 8, fill=p("white", 6), outline=p("cha", 3))
    cv.set(37, 3, p("yellow", 5))
    cv.set(39, 5, p("red", 3))  # red dial needle
    cv.set(40, 4, p("red", 4))
    # Brass weighing pan projecting slightly left-top (x=34..39, y=1..3)
    cv.hline(34, 40, 2, p("yellow", 5))
    cv.hline(35, 39, 3, p("cha", 5))
    cv.set(37, 1, p("tile", 4))  # tiny fish on pan
    cv.set(38, 1, p("white", 6))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 3. fm-w03-hrb-net.png — 48x32 (3x2, Class A)
#    Timber harbor drying frame draped with woven fishing nets and red-white glass floats
# ---------------------------------------------------------------------------
def draw_net(p: Palette) -> Image.Image:
    cv = PixelCanvas(48, 32, p)

    # Ground shadow & slatted wooden deck pallet under net (x=4..43, y=25..30)
    cv.hline(5, 42, 29, p("darkwood", 0))
    cv.rect(10, 25, 37, 28, fill=p("wood", 3), outline=p("darkwood", 1))
    for sx in range(12, 36, 4):
        cv.hline(sx, sx + 2, 26, p("cedar", 4))

    # Back-slanted A-frame timber legs (showing 3/4 depth behind net!)
    cv.line(9, 6, 4, 28, p("wood", 1), thick=2)
    cv.line(9, 6, 4, 28, p("wood", 3))
    cv.line(38, 6, 43, 28, p("wood", 1), thick=2)
    cv.line(38, 6, 43, 28, p("wood", 3))

    # Lower horizontal stretcher bar behind net (y=17..18)
    cv.rect(7, 17, 40, 18, fill=p("wood", 2))
    cv.hline(7, 40, 17, p("floorwood", 3))

    # Draped Woven Fishing Net in two billowing catenary swags (x=9..38, y=6..27)
    for x in range(9, 39):
        # Twin swag bottom curve + center gather
        if x < 24:
            u = (x - 16.0) / 7.5
            bot = int(round(26.5 - 3.2 * (u * u)))
        else:
            u = (x - 31.0) / 7.5
            bot = int(round(26.0 - 3.2 * (u * u)))
        top = 6
        for y in range(top, bot + 1):
            # Vertical fold shading + open diamond mesh
            fold_wave = math.sin((x - 9) * 0.55)
            is_strand = ((x + y) % 2 == 0) or (y <= 8) or (y == bot)
            if is_strand:
                if y <= 9:
                    # Sunlit crest draped right over the beam
                    col = p("straw", 5) if fold_wave > -0.2 else p("straw", 4)
                elif y <= 17:
                    col = p("straw", 4) if fold_wave > 0 else p("moss", 3)
                else:
                    # Damp sea-twine lower folds
                    col = p("moss", 3) if fold_wave > 0 else p("teal", 2)
                if x in (9, 38) or y == bot:
                    col = p("straw", 2) if y < 16 else p("moss", 1)
                cv.set(x, y, col)
            else:
                # Mesh holes: upper tight folds show shaded back layers, lower stays airy/open
                if y <= 13 and (x + y * 3) % 4 != 0:
                    cv.set(x, y, p("wood", 2))
                elif 14 <= y <= 21 and fold_wave < -0.25:
                    cv.set(x, y, p("moss", 1))

    # Top Heavy Timber Crossbeam (3/4 top face + front face, x=3..44, y=4..7)
    cv.rect(3, 4, 44, 7, fill=p("floorwood", 3), outline=p("darkwood", 1))
    cv.hline(4, 43, 5, p("cedar", 5))
    cv.hline(4, 43, 6, p("floorwood", 4))
    # Net headline cork rope wrapped over the beam
    for cx in range(10, 38, 3):
        cv.rect(cx, 4, cx + 1, 7, fill=p("straw", 4))
        cv.set(cx, 5, p("orange", 4))  # tan cork float on headline

    # Front-slanted A-frame timber posts (overlapping beam & net sides for 3/4 depth!)
    # Left front post (x=6..9 at top -> x=8..11 at bottom)
    cv.poly([(6, 5), (9, 5), (11, 29), (8, 29)], fill=p("floorwood", 4), outline=p("darkwood", 1))
    cv.line(7, 6, 9, 28, p("cedar", 5))
    # Right front post (x=38..41 at top -> x=36..39 at bottom)
    cv.poly([(38, 5), (41, 5), (39, 29), (36, 29)], fill=p("floorwood", 3), outline=p("darkwood", 1))
    cv.line(39, 6, 37, 28, p("floorwood", 4))
    # Rope lashings at A-frame top joints
    cv.rect(6, 6, 9, 8, fill=p("cha", 5))
    cv.hline(6, 9, 7, p("straw", 5))
    cv.rect(38, 6, 41, 8, fill=p("cha", 5))
    cv.hline(38, 41, 7, p("straw", 5))

    # Helper for crisp round harbor floats (red-white buoy floats & vintage sea-glass orbs)
    def draw_float_orb(ox: int, oy: int, kind: str) -> None:
        # 5x5 round float at (ox..ox+4, oy..oy+4)
        for dy in range(5):
            for dx in range(5):
                if (dx in (0, 4)) and (dy in (0, 4)):
                    continue
                is_edge = dx in (0, 4) or dy in (0, 4)
                if is_edge:
                    cv.set(ox + dx, oy + dy, p("darkwood", 1))
                else:
                    if kind == "redwhite":
                        if dy <= 2 and dx <= 2:
                            col = p("red", 4)
                        elif dy <= 2:
                            col = p("red", 3)
                        else:
                            col = p("white", 6) if dx <= 2 else p("white", 4)
                    else:
                        # Vintage turquoise glass fishing float
                        if dx == 1 and dy == 1:
                            col = p("white", 6)
                        elif dx + dy <= 4:
                            col = p("glass", 5)
                        else:
                            col = p("teal", 3)
                    cv.set(ox + dx, oy + dy, col)

    # Hung & resting floats on the net
    draw_float_orb(11, 10, "redwhite")
    draw_float_orb(22, 13, "glass")
    draw_float_orb(31, 9, "redwhite")
    # Cluster of floats resting at bottom-right pallet
    draw_float_orb(32, 22, "glass")
    draw_float_orb(36, 23, "redwhite")

    return cv.to_image()


# ---------------------------------------------------------------------------
# 4. fm-w03-hrb-trap.png — 32x32 (2x2, Class A)
#    Stacked slatted wooden coastal lobster traps tangled with hemp buoy lines
# ---------------------------------------------------------------------------
def draw_trap(p: Palette) -> Image.Image:
    cv = PixelCanvas(32, 32, p)

    # Dock contact shadow
    cv.rect(3, 28, 28, 29, fill=p("darkwood", 0))

    # Helper to draw a 3/4 slatted wooden lobster trap box
    def draw_slat_trap(x0: int, y0: int, w: int, h_top: int, h_front: int, shaded: bool = False) -> None:
        x1 = x0 + w - 1
        ym = y0 + h_top
        y1 = ym + h_front
        top_hi = p("cedar", 4) if shaded else p("cedar", 6)
        top_mid = p("floorwood", 3) if shaded else p("cedar", 4)
        fr_hi = p("floorwood", 3) if shaded else p("floorwood", 4)
        fr_lo = p("wood", 3) if shaded else p("floorwood", 3)

        # Dark hollow cage interior
        cv.rect(x0, y0, x1, y1, fill=p("darkwood", 1), outline=p("darkwood", 0))

        # 3/4 Arched/slatted top plane (y0..ym)
        for sy in range(y0 + 1, ym):
            if (sy - y0) % 2 == 1:
                cv.hline(x0 + 1, x1 - 1, sy, top_hi if sy <= y0 + 2 else top_mid)
        # End-bow frame timbers on top
        cv.vline(x0 + 1, y0 + 1, ym, fr_hi)
        cv.vline(x1 - 1, y0 + 1, ym, fr_lo)
        cv.hline(x0 + 1, x1 - 1, ym, top_hi)

        # Front slatted elevation (ym+1..y1-1)
        for sy in range(ym + 1, y1):
            if (sy - ym) % 2 == 1:
                col = fr_hi if sy < y1 - 2 else (p("moss", 2) if shaded else fr_lo)
                cv.hline(x0 + 1, x1 - 1, sy, col)
        # Vertical corner & center battens
        cv.vline(x0 + 1, ym, y1 - 1, fr_hi)
        cv.vline(x1 - 1, ym, y1 - 1, fr_lo)
        # Woven twine funnel entrance ring visible on front/end
        fcx = (x0 + x1) // 2
        fcy = (ym + y1) // 2
        cv.rect(fcx - 2, fcy - 2, fcx + 2, fcy + 2, outline=p("straw", 4))
        cv.set(fcx - 2, fcy - 2, p("straw", 5))
        cv.rect(fcx - 1, fcy - 1, fcx + 1, fcy + 1, fill=p("ink", 0))

    # Bottom-right shaded trap (x=15..29, y=15..28)
    draw_slat_trap(15, 15, 14, 4, 8, shaded=True)
    # Damp sea-moss accent at bottom right corner
    cv.set(26, 27, p("moss", 3))
    cv.set(27, 26, p("moss", 2))

    # Bottom-left sunlit trap (x=2..16, y=14..28)
    draw_slat_trap(2, 14, 15, 5, 8, shaded=False)

    # Hero Top Stacked D-arch Lobster Pot (angled slightly, x=6..24, y=3..16)
    # Rounded barrel-arch top face (y=3..9) + slatted front (y=9..16)
    cv.rect(7, 4, 23, 16, fill=p("darkwood", 1))
    cv.hline(8, 22, 3, p("darkwood", 0))
    # Sunlit curved lath slats across top arch
    cv.hline(8, 22, 4, p("cedar", 6))
    cv.hline(7, 23, 6, p("cedar", 5))
    cv.hline(7, 23, 8, p("cedar", 4))
    # Curved oak end ribs (left, mid, right)
    for rx in (7, 15, 23):
        cv.vline(rx, 4, 15, p("floorwood", 4) if rx < 20 else p("wood", 3))
        cv.set(rx, 3, p("darkwood", 0))
    # Front horizontal laths on upper trap
    cv.hline(8, 22, 10, p("floorwood", 4))
    cv.hline(8, 22, 12, p("floorwood", 3))
    cv.hline(8, 22, 14, p("wood", 3))
    cv.hline(7, 23, 16, p("darkwood", 0))
    cv.vline(6, 5, 15, p("darkwood", 0))
    cv.vline(24, 5, 15, p("darkwood", 0))
    # White netted funnel ring on upper trap left-center
    cv.rect(10, 10, 13, 13, outline=p("straw", 5))
    cv.rect(11, 11, 12, 12, fill=p("ink", 0))

    # Tangled Hemp Buoy Rope cascading diagonally down & coiling at bottom-right
    rope_pts = [
        (17, 7), (19, 8), (20, 10), (19, 12), (20, 14),
        (22, 16), (23, 18), (22, 20), (21, 22), (22, 24),
    ]
    for idx, (rx, ry) in enumerate(rope_pts):
        cv.set(rx, ry, p("cha", 6) if idx % 2 == 0 else p("straw", 5))
        cv.set(rx + 1, ry, p("cha", 4))

    # Coiled rope pile + Red-and-White Bullet Buoy Float at front-right (x=20..29, y=21..29)
    cv.ellipse_box(19, 24, 26, 28, fill=p("straw", 4), outline=p("darkwood", 1))
    cv.set(21, 25, p("cha", 6))
    cv.set(23, 26, p("cha", 3))
    # Red-white harbor trap buoy resting beside coil (x=23..28, y=20..26)
    cv.ellipse_box(23, 20, 28, 26, fill=p("white", 5), outline=p("darkwood", 1))
    cv.rect(24, 21, 27, 22, fill=p("red", 4))
    cv.set(24, 21, p("red", 5))
    cv.set(24, 23, p("white", 6))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 5. fm-w03-hrb-bollard.png — 32x32 (2x2, Class A)
#    Weathered heavy iron harbor mooring bollard looped with thick coiled hawser rope
# ---------------------------------------------------------------------------
def draw_bollard(p: Palette) -> Image.Image:
    cv = PixelCanvas(32, 32, p)

    # Weathered 3/4 Timber Dock Curb Pad (x=3..28, y=18..29)
    cv.hline(4, 27, 29, p("darkwood", 0))
    # Top face of dock timber pad (y=18..23)
    cv.poly(
        [(5, 18), (25, 18), (27, 23), (3, 23)],
        fill=lambda x, y: p("cedar", 4) if (x + y) % 5 != 0 else p("floorwood", 4),
        outline=p("darkwood", 1),
    )
    cv.hline(5, 25, 20, p("wood", 3))  # plank seam
    # Front vertical edge of timber pad (y=24..28)
    cv.rect(3, 24, 27, 28, fill=p("wood", 2), outline=p("darkwood", 0))
    cv.hline(4, 26, 24, p("floorwood", 3))
    cv.set(5, 27, p("moss", 2))
    cv.set(6, 27, p("moss", 3))

    # Heavy Bolted Cast-Iron Base Flange (x=7..22, y=17..22)
    cv.poly(
        [(8, 17), (21, 17), (22, 21), (7, 21)],
        fill=p("steel", 2),
        outline=p("steel", 0),
    )
    cv.hline(9, 20, 18, p("steel", 4))
    # 4 crisp corner anchor bolts
    for bx, by in ((9, 18), (20, 18), (8, 20), (21, 20)):
        cv.set(bx, by, p("steel", 6))

    # Cast-Iron Bollard Column Shaft (x=10..19, y=8..20)
    for y in range(8, 21):
        for x in range(10, 20):
            if x in (10, 19):
                col = p("steel", 0)
            elif x == 11:
                col = p("ibushi", 5)
            elif x in (12, 13):
                col = p("steel", 4)
            elif x in (14, 15):
                col = p("steel", 3)
            elif x in (16, 17):
                col = p("steel", 1)
            else:
                col = p("steel", 2)  # subtle reflected rim light
            cv.set(x, y, col)
    # Salt-rust patina fleck on iron shaft
    cv.set(15, 18, p("aka", 3))
    cv.set(16, 19, p("aka", 2))

    # T-Head Mooring Horns (left x=6..10, right x=19..23, y=8..11)
    cv.rect(6, 8, 10, 11, fill=p("steel", 3), outline=p("steel", 0))
    cv.hline(7, 9, 9, p("ibushi", 6))
    cv.rect(19, 8, 23, 11, fill=p("steel", 2), outline=p("steel", 0))
    cv.hline(20, 22, 9, p("steel", 4))

    # Flared Mushroom Cap with Distinct 3/4 Elliptical Top Plane (x=8..21, y=3..9)
    cv.ellipse_box(8, 4, 21, 9, fill=p("steel", 2), outline=p("steel", 0))
    cv.ellipse_box(
        8,
        3,
        21,
        7,
        fill=lambda x, y: p("ibushi", 6) if (x + y) <= 18 else (p("steel", 5) if x < 16 else p("steel", 3)),
        outline=p("steel", 0),
    )
    cv.set(11, 4, p("ibushi", 7))
    cv.set(12, 4, p("ibushi", 7))

    # Thick Braided Hawser Rope Looped Twice Around Bollard Neck (x=8..21, y=11..17)
    for turn_y in (11, 14):
        for dy in range(3):
            y = turn_y + dy
            for x in range(8, 22):
                if x in (8, 21) or (dy == 2 and x in (9, 20)):
                    col = p("darkwood", 1)
                else:
                    twist = (x + turn_y) % 3
                    if dy == 0:
                        col = p("cha", 7) if twist != 0 else p("straw", 5)
                    elif dy == 1:
                        col = p("cha", 5) if twist != 0 else p("cha", 3)
                    else:
                        col = p("cha", 3) if x < 16 else p("cha", 2)
                cv.set(x, y, col)

    # Trailing Hawser Sweeping into a Fat 3/4 Flat Spiral Rope Coil at Front-Right (x=15..29, y=16..29)
    cv.line(18, 16, 22, 21, p("darkwood", 1), thick=3)
    cv.line(18, 16, 22, 21, p("cha", 5))
    cv.line(19, 16, 23, 21, p("cha", 6))

    # 3/4 Elliptical Spiral Coil on Dock Foreground (x=15..29, y=20..28)
    coil_cx, coil_cy = 22.0, 24.0
    for y in range(20, 29):
        for x in range(15, 30):
            nx = (x - coil_cx) / 7.2
            ny = (y - coil_cy) / 4.4
            r = math.sqrt(nx * nx + ny * ny)
            if r <= 1.0:
                if r >= 0.84:
                    col = p("darkwood", 1)
                else:
                    ring = int(r * 5.2) % 2
                    if ring == 0:
                        col = p("cha", 6) if (x + y) % 3 != 0 and y <= 24 else p("cha", 5)
                    else:
                        col = p("straw", 4) if x < 23 else p("cha", 3)
                cv.set(x, y, col)

    return cv.to_image()


# ---------------------------------------------------------------------------
# 6. fm-w03-hrb-crate.png — 32x32 (2x2, Class A)
#    Damp wooden dock crates stenciled with fish icons and packed with ice
# ---------------------------------------------------------------------------
def draw_crate(p: Palette) -> Image.Image:
    cv = PixelCanvas(32, 32, p)

    # Ground contact shadow
    cv.rect(3, 28, 29, 29, fill=p("darkwood", 0))

    # Back-right Taller Lidded Salt Crate (x=14..29, y=3..23)
    # 3/4 Top nailed lid (y=3..8)
    cv.rect(14, 3, 29, 8, fill=p("cedar", 4), outline=p("darkwood", 1))
    cv.hline(15, 28, 4, p("cedar", 6))
    cv.hline(15, 28, 6, p("wood", 3))  # lid plank seam
    cv.hline(15, 28, 7, p("cedar", 5))
    # Front face of rear crate (y=8..23)
    cv.rect(14, 8, 29, 23, fill=p("floorwood", 3), outline=p("darkwood", 1))
    cv.hline(15, 28, 12, p("wood", 2))
    cv.hline(15, 28, 17, p("wood", 2))
    cv.Rect_battens = [(15, 9, 16, 22), (27, 9, 28, 22)]
    for bx0, by0, bx1, by1 in cv.Rect_battens:
        cv.rect(bx0, by0, bx1, by1, fill=p("wood", 3))
    # Iron corner straps & white salt diamond label on rear crate
    cv.rect(27, 3, 29, 5, fill=p("steel", 3))
    cv.set(28, 4, p("steel", 5))
    cv.poly([(22, 10), (25, 13), (22, 16), (19, 13)], fill=p("white", 5))
    cv.set(23, 13, p("blue", 3))
    cv.set(24, 13, p("blue", 4))

    # Front-Left Hero Open Ice-Packed Fish Crate (x=2..22, y=9..28)
    # 3/4 Open Top Rim (x=2..22, y=9..16)
    cv.rect(2, 9, 22, 16, fill=p("floorwood", 4), outline=p("darkwood", 1))
    cv.hline(3, 21, 10, p("cedar", 6))
    # Mounded Crushed Ice overflowing inside top (x=4..20, y=9..15)
    for iy in range(9, 16):
        for ix in range(4, 21):
            if iy == 9 and (ix < 6 or ix > 18):
                continue
            k = (ix * 5 + iy * 9) % 7
            if k in (0, 1):
                col = p("white", 6)
            elif k in (2, 3):
                col = p("coolwhite", 5)
            elif k in (4, 5):
                col = p("glass", 6)
            else:
                col = p("glass", 4)
            cv.set(ix, iy, col)

    # Gleaming Silver Fish Head peeking out on left (x=5..10, y=8..13)
    cv.poly([(5, 11), (8, 8), (11, 10), (9, 13)], fill=p("tile", 4))
    cv.line(6, 10, 9, 9, p("ibushi", 7))
    cv.set(7, 10, p("ink", 0))  # fish eye
    cv.set(8, 11, p("white", 6))

    # Flared Silver Fish Tail sticking out of ice on right (x=14..19, y=7..13)
    cv.line(14, 13, 17, 10, p("tile", 3), thick=2)
    cv.set(15, 12, p("white", 6))
    # Forked tail fin above crate rim!
    cv.poly([(16, 10), (16, 7), (18, 9)], fill=p("tile", 4))
    cv.poly([(16, 10), (20, 9), (18, 11)], fill=p("tile", 2))
    cv.set(16, 7, p("ibushi", 6))
    cv.set(19, 9, p("ibushi", 5))

    # Front Planked Wall of Fish Crate (x=2..22, y=16..28)
    cv.rect(2, 16, 22, 28, fill=p("floorwood", 3), outline=p("darkwood", 1))
    cv.hline(3, 21, 17, p("floorwood", 4))
    # Plank seams & damp salt-darkened bottom plank
    cv.hline(3, 21, 20, p("wood", 2))
    cv.hline(3, 21, 24, p("wood", 2))
    cv.rect(3, 25, 21, 27, fill=p("wood", 2))  # damp lower board
    cv.set(4, 27, p("moss", 2))
    cv.set(5, 27, p("moss", 3))
    cv.set(19, 27, p("moss", 2))

    # Vertical corner battens & nails
    cv.rect(3, 17, 4, 27, fill=p("floorwood", 4))
    cv.rect(20, 17, 21, 27, fill=p("wood", 3))
    for ny in (18, 22, 26):
        cv.set(3, ny, p("steel", 4))
        cv.set(20, ny, p("steel", 3))

    # Hemp rope handle slot at top-center
    cv.hline(10, 14, 18, p("cha", 6))
    cv.set(9, 18, p("darkwood", 1))
    cv.set(15, 18, p("darkwood", 1))

    # Crisp Blue Stenciled Fish Icon on middle plank (x=7..17, y=21..23)
    cv.hline(8, 13, 22, p("blue", 3))
    cv.hline(9, 12, 21, p("blue", 4))
    cv.hline(9, 12, 23, p("blue", 2))
    cv.set(7, 22, p("blue", 4))
    cv.set(9, 22, p("floorwood", 3))  # stencil eye cutout
    cv.set(14, 22, p("blue", 3))
    cv.set(15, 21, p("blue", 3))
    cv.set(15, 23, p("blue", 2))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 7. fm-w03-hrb-anchor.png — 32x32 (2x2, Class A)
#    Heavy rusted-iron ship anchor resting on weathered dockside timber planks
# ---------------------------------------------------------------------------
def draw_anchor(p: Palette) -> Image.Image:
    cv = PixelCanvas(32, 32, p)

    # Weathered 3/4 Dockside Timber Planks / Chock Cradle (x=2..29, y=18..29)
    cv.hline(3, 28, 29, p("darkwood", 0))
    # Rear timber balk (x=4..27, y=18..23)
    cv.rect(4, 18, 27, 20, fill=p("cedar", 4), outline=p("darkwood", 1))
    cv.hline(5, 26, 19, p("cedar", 5))
    cv.rect(4, 21, 27, 23, fill=p("wood", 3), outline=p("darkwood", 1))
    # Front stepped dock timber balk (x=2..29, y=22..28)
    cv.rect(2, 22, 29, 25, fill=p("floorwood", 4), outline=p("darkwood", 1))
    cv.hline(3, 28, 23, p("cedar", 5))
    cv.rect(2, 25, 29, 28, fill=p("wood", 2), outline=p("darkwood", 0))
    # Wood grain, iron bolts & sea-moss on timber cradle
    for bx in (5, 14, 25):
        cv.set(bx, 23, p("wood", 3))
        cv.set(bx + 1, 26, p("steel", 3))
    cv.set(3, 27, p("moss", 2))
    cv.set(4, 27, p("moss", 3))

    # Top Forged Iron Shackle Ring (x=12..18, y=2..7)
    cv.ellipse_box(12, 2, 18, 7, fill=p("steel", 4), outline=p("steel", 0))
    cv.rect(14, 4, 16, 5, fill=CLEAR)
    cv.set(13, 3, p("ibushi", 6))

    # Heavy Timber Cross-Stock Bound with Iron Collars (3/4 view, x=5..25, y=7..11)
    cv.poly(
        [(5, 8), (24, 7), (25, 10), (6, 11)],
        fill=lambda x, y: p("cedar", 5) if y <= 8 else p("floorwood", 3),
        outline=p("darkwood", 1),
    )
    # Iron stock bands
    for sx in (9, 14, 15, 16, 20):
        cv.vline(sx, 7, 10, p("steel", 3) if sx != 14 else p("ibushi", 5))

    # Central Heavy Rusted-Iron Shank (angling slightly forward x=14..17, y=6..24)
    for y in range(6, 25):
        cv.set(13, y, p("steel", 0))
        cv.set(14, y, p("ibushi", 5) if y % 5 != 0 else p("aka", 5))
        cv.set(15, y, p("steel", 3) if (y + 1) % 4 != 0 else p("aka", 4))
        cv.set(16, y, p("steel", 2) if y % 3 != 0 else p("aka", 3))
        cv.set(17, y, p("steel", 0))

    # Sweeping Crescent Arms & Crown Resting Across Front Planks (x=5..26, y=15..27)
    for x in range(6, 26):
        u = (x - 15.5) / 9.5
        yc = int(round(25.0 - 6.5 * (u * u)))
        cv.set(x, yc - 1, p("steel", 0))
        cv.set(x, yc, p("ibushi", 5) if x < 17 else p("steel", 4))
        cv.set(x, yc + 1, p("aka", 4) if (x % 3 == 0) else p("steel", 2))
        cv.set(x, yc + 2, p("steel", 0))

    # Left Broad Triangular Fluke Palm (3/4 top bevel + shaded edge, x=4..10, y=14..20)
    cv.poly(
        [(4, 14), (10, 16), (8, 21), (4, 19)],
        fill=lambda x, y: p("ibushi", 6) if (x + y) <= 21 else (p("aka", 4) if y == 18 else p("steel", 3)),
        outline=p("steel", 0),
    )

    # Right Broad Triangular Fluke Palm (x=21..27, y=14..20)
    cv.poly(
        [(27, 14), (27, 19), (23, 21), (21, 16)],
        fill=lambda x, y: p("steel", 5) if y <= 16 else (p("aka", 3) if x == 24 else p("steel", 2)),
        outline=p("steel", 0),
    )

    # Crown boss highlight at bottom-center (x=14..17, y=24..27)
    cv.rect(14, 24, 17, 26, fill=p("steel", 3), outline=p("steel", 0))
    cv.set(14, 24, p("ibushi", 6))
    cv.set(16, 25, p("aka", 4))

    # Heavy Iron Anchor Chain Links Draped Over Right Timber Base (x=19..28, y=22..28)
    chain_links = [(19, 23), (21, 24), (23, 25), (25, 26), (27, 27)]
    for cx, cy in chain_links:
        cv.rect(cx, cy, cx + 2, cy + 1, fill=p("steel", 4), outline=p("steel", 0))
        cv.set(cx, cy, p("ibushi", 6))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 8. fm-w03-hrb-lamp.png — 16x48 (1x3, Class A)
#    Salt-weathered harbor piling topped with a warm maritime caged glass beacon
# ---------------------------------------------------------------------------
def draw_lamp(p: Palette) -> Image.Image:
    cv = PixelCanvas(16, 48, p)

    # Ground contact shadow & bolted base collar (y=44..46, x=2..13)
    cv.hline(3, 12, 46, p("darkwood", 0))
    cv.rect(3, 43, 12, 45, fill=p("wood", 2), outline=p("darkwood", 0))

    # Salt-Weathered Harbor Timber Piling Post (x=4..11, y=19..44)
    for y in range(19, 45):
        for x in range(4, 12):
            if x in (4, 11):
                col = p("darkwood", 0)
            elif x == 5:
                col = p("cedar", 5) if y < 37 else p("moss", 3)
            elif x in (6, 7):
                if (x + y) % 9 == 0:
                    col = p("wood", 3)  # vertical oak grain crack
                else:
                    col = p("floorwood", 4) if y < 38 else p("wood", 3)
            elif x in (8, 9):
                col = p("floorwood", 3) if y < 36 else p("wood", 2)
            else:
                col = p("wood", 2) if y < 35 else p("moss", 1)
            cv.set(x, y, col)

    # Damp green sea-moss & pale barnacle clusters near tidal base (y=37..44)
    for bx, by in ((6, 42), (7, 43), (8, 40), (9, 43)):
        cv.set(bx, by, p("moss", 2))
    cv.set(6, 41, p("cream", 5))
    cv.set(9, 42, p("cream", 4))

    # Hemp Mooring Rope Lashed Around Piling (3 snug coils at y=27..31, x=3..12)
    for ry in range(27, 32):
        for rx in range(3, 13):
            if rx in (3, 12):
                col = p("darkwood", 1)
            elif (rx + ry) % 2 == 0:
                col = p("cha", 6) if rx < 9 else p("cha", 4)
            else:
                col = p("straw", 5) if rx < 8 else p("cha", 3)
            cv.set(rx, ry, col)

    # Iron Piling Collar, Curved Bracket & 3/4 Stepped Lantern Pedestal (y=16..20, x=2..13)
    cv.rect(3, 18, 12, 20, fill=p("steel", 3), outline=p("steel", 0))
    cv.hline(4, 9, 19, p("ibushi", 5))
    # Small wrought-iron side hook on left (x=2..4, y=20..23)
    cv.set(2, 21, p("steel", 2))
    cv.set(2, 22, p("steel", 4))
    cv.set(3, 22, p("steel", 1))

    # Lantern Brass Base Pan (y=15..17, x=3..12)
    cv.rect(3, 15, 12, 17, fill=p("cha", 4), outline=p("darkwood", 1))
    cv.hline(4, 10, 16, p("yellow", 5))

    # Glowing Caged Maritime Glass Beacon Chamber (y=7..15, x=3..12)
    for y in range(7, 15):
        for x in range(3, 13):
            dist = math.hypot(x - 7.3, y - 11.0)
            if dist <= 1.5:
                col = p("white", 6)  # blazing core flame
            elif dist <= 2.8:
                col = p("yellow", 5)
            elif dist <= 3.9:
                col = p("orange", 5)
            else:
                col = p("aka", 5)
            cv.set(x, y, col)

    # Protective Iron/Brass Wire Cage Ribs Framing the Beacon
    cv.vline(3, 7, 15, p("steel", 0))
    cv.vline(12, 7, 15, p("steel", 0))
    cv.vline(6, 7, 15, p("cha", 3))  # front left cage bar
    cv.vline(10, 7, 15, p("cha", 2))  # front right cage bar
    cv.hline(4, 11, 11, p("cha", 4))  # horizontal guard ring (flame still gleams above & below!)
    cv.set(7, 10, p("white", 6))
    cv.set(8, 10, p("white", 6))
    cv.set(7, 12, p("yellow", 5))

    # Domed Copper/Crimson Storm Hood with 3/4 Curved Top & Brass Finial (y=2..7, x=2..13)
    cv.poly(
        [(5, 3), (10, 3), (13, 6), (2, 6)],
        fill=lambda x, y: p("aka", 6) if (x <= 7 and y <= 4) else (p("aka", 4) if x <= 9 else p("aka", 2)),
        outline=p("darkwood", 1),
    )
    cv.hline(2, 13, 7, p("cha", 4))
    cv.hline(3, 9, 7, p("yellow", 5))
    # Top vent cap & finial ring
    cv.rect(6, 2, 9, 3, fill=p("cha", 5))
    cv.set(7, 1, p("yellow", 5))
    cv.set(8, 1, p("cha", 4))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 9. fm-w03-hrb-buoy.png — 32x32 (2x2, Class A)
#    Floating red-and-white maritime channel buoy with tiny top bell frame
# ---------------------------------------------------------------------------
def draw_buoy(p: Palette) -> Image.Image:
    cv = PixelCanvas(32, 32, p)

    # 3/4 Harbor Waterline Collar & Ripples (x=2..29, y=21..29)
    cv.ellipse_box(2, 21, 29, 28, fill=p("glass", 3), outline=p("glass", 2))
    cv.ellipse_box(4, 22, 27, 27, fill=p("glass", 4))
    # Crisp white sea-foam ring hugging buoy hull + outer ripple sparkles
    for fx in range(5, 27):
        if fx % 3 != 0:
            cv.set(fx, 25, p("white", 6) if fx < 18 else p("coolwhite", 4))
    for rx in (6, 7, 12, 13, 14, 19, 20, 24, 25):
        cv.set(rx, 29, p("glass", 5))

    # Floating Red-and-White Steel Buoy Float Body (x=5..26, y=14..25)
    # Four vertical alternating panels (Red | White | Red | White) with cylindrical 3D lighting
    for y in range(15, 25):
        for x in range(5, 27):
            # Rounded bottom waterline contour
            if y == 24 and (x < 8 or x > 23):
                continue
            if y == 23 and (x < 6 or x > 25):
                continue
            is_border = (
                x in (5, 26)
                or (y == 24 and 8 <= x <= 23)
                or (y == 23 and x in (6, 7, 24, 25))
            )
            if is_border:
                cv.set(x, y, p("ink", 0))
                continue
            if y == 19:
                # Heavy steel fender rub-belt around equator
                col = p("ibushi", 5) if x < 12 else (p("steel", 3) if x < 20 else p("steel", 1))
                cv.set(x, y, col)
                continue
            # Panel stripe selection
            if x < 11:
                col = p("red", 4) if x < 9 else p("red", 3)
            elif x < 16:
                col = p("white", 6) if x < 14 else p("white", 4)
            elif x < 21:
                col = p("red", 3) if x < 19 else p("red", 2)
            else:
                col = p("white", 4) if x < 24 else p("coolwhite", 2)
            cv.set(x, y, col)

    # Distinct 3/4 Elliptical Upper Buoy Deck (x=6..25, y=13..17)
    def deck_col(x: int, y: int) -> RGBA:
        # Alternating red & white pie quadrants on visible top deck
        if (x < 16 and y <= 15) or (x >= 16 and y > 15):
            return p("red", 4) if x < 16 else p("red", 3)
        return p("white", 6) if x < 16 else p("white", 5)

    cv.ellipse_box(6, 13, 25, 17, fill=deck_col, outline=p("ink", 0))

    # Red Lattice Bell-Frame Tower (x=8..23, y=5..16)
    # Back struts (darker crimson)
    cv.line(12, 14, 13, 6, p("red", 1))
    cv.line(19, 14, 18, 6, p("red", 1))
    # Horizontal mid ring behind bell
    cv.hline(11, 20, 10, p("red", 2))

    # Gleaming Golden Brass Harbor Bell Suspended Inside Frame (x=13..18, y=7..13)
    cv.poly(
        [(14, 8), (17, 8), (18, 12), (13, 12)],
        fill=lambda x, y: p("yellow", 5) if x <= 15 else p("cha", 5),
        outline=p("darkwood", 1),
    )
    cv.hline(13, 18, 12, p("yellow", 5))
    cv.set(15, 7, p("steel", 3))  # bell shackle
    cv.set(16, 13, p("cha", 3))  # bell clapper

    # Front Left & Right Red Steel Lattice Legs (overlapping deck & bell sides)
    cv.line(9, 15, 12, 6, p("ink", 0), thick=2)
    cv.line(9, 15, 12, 6, p("red", 4))
    cv.line(22, 15, 19, 6, p("ink", 0), thick=2)
    cv.line(22, 15, 19, 6, p("red", 3))

    # Upper Bell-Cage Cap Ring & Top Navigation Beacon Lamp (x=11..20, y=2..6)
    cv.rect(11, 5, 20, 6, fill=p("red", 4), outline=p("ink", 0))
    cv.hline(12, 17, 5, p("red", 5))
    # Glowing top beacon lens
    cv.rect(14, 2, 17, 5, fill=p("red", 4), outline=p("ink", 0))
    cv.set(15, 3, p("white", 6))
    cv.set(16, 3, p("yellow", 5))
    cv.hline(14, 17, 2, p("steel", 4))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 10. fm-w03-hrb-shell.png — 32x32 (2x2, Class C, decal=true)
#     Walkable sandy beach decal of pastel seashells, starfish, and tide ripples
# ---------------------------------------------------------------------------
def draw_shell(p: Palette) -> Image.Image:
    cv = PixelCanvas(32, 32, p)

    # Organic low-contrast walkable sandy tide-ripple patches & frothy swash curve
    # Soft ripple patch 1 (upper-left to center)
    for y in range(4, 28):
        for x in range(3, 29):
            # Two gentle organic beach swash lobes (leaving transparent natural edge)
            d1 = ((x - 11.0) / 8.5) ** 2 + ((y - 11.0) / 7.5) ** 2
            d2 = ((x - 20.5) / 8.5) ** 2 + ((y - 19.0) / 8.0) ** 2
            d3 = ((x - 11.5) / 7.0) ** 2 + ((y - 23.0) / 5.2) ** 2
            if min(d1, d2, d3) <= 1.0:
                # Gentle diagonal sand ripple waves
                wave = (x + y * 2) % 7
                if wave in (0, 1):
                    col = p("yellow", 5)
                elif wave in (2, 3, 4):
                    col = p("straw", 5)
                else:
                    col = p("cedar", 6)
                cv.set(x, y, col)

    # Delicate lacy white/cyan tide-foam ripple arc sweeping diagonally across sand
    foam_pts = [
        (5, 17), (7, 16), (8, 16), (10, 15), (12, 15), (14, 14),
        (16, 13), (17, 12), (19, 12), (21, 11), (23, 10), (25, 10),
    ]
    for idx, (fx, fy) in enumerate(foam_pts):
        cv.set(fx, fy, p("white", 6) if idx % 2 == 0 else p("coolwhite", 5))
        cv.set(fx + 1, fy + 1, p("glass", 6))

    # 1) Warm Coral-Orange 5-Arm Starfish (x=5..13, y=5..13)
    star_cx, star_cy = 9, 9
    arms = [(9, 5), (13, 8), (12, 13), (6, 13), (5, 8)]
    # Soft 1px wet-sand drop contact under starfish
    for ax, ay in arms:
        cv.line(star_cx, star_cy + 1, ax, ay + 1, p("cedar", 4))
    for ax, ay in arms:
        cv.line(star_cx, star_cy, ax, ay, p("orange", 3), thick=2)
    for ax, ay in arms:
        cv.line(star_cx, star_cy, ax, ay, p("orange", 4))
    cv.rect(8, 8, 10, 10, fill=p("orange", 5))
    # Pale dorsal pearl dots along starfish center & arms
    for px_x, px_y in ((9, 9), (9, 7), (11, 8), (11, 11), (7, 11), (7, 8)):
        cv.set(px_x, px_y, p("yellow", 5))

    # 2) Pastel Pink Ribbed Scallop Fan Shell (x=17..26, y=14..22)
    cv.poly(
        [(20, 22), (23, 22), (26, 17), (24, 14), (19, 14), (17, 17)],
        fill=lambda x, y: p("pink", 5) if (x + y) % 2 == 0 else p("pink", 4),
        outline=p("pink", 2),
    )
    # Radial scallop ribs & pearlescent highlight
    cv.line(21, 21, 19, 15, p("white", 6))
    cv.line(21, 21, 22, 15, p("pink", 3))
    cv.line(22, 21, 24, 15, p("pink", 5))
    cv.hline(19, 24, 22, p("pink", 3))  # scallop hinge ears

    # 3) Cream & Warm Amber Spiral Conch / Whelk Shell (x=7..15, y=20..26)
    cv.ellipse_box(7, 21, 15, 26, fill=p("cream", 5), outline=p("cedar", 3))
    # Pointed spire at left & spiral bands
    cv.set(6, 23, p("cedar", 4))
    cv.vline(9, 22, 25, p("cha", 5))
    cv.vline(11, 21, 25, p("cha", 6))
    cv.vline(13, 22, 25, p("pink", 4))  # rosy shell aperture
    cv.set(10, 22, p("white", 6))
    cv.set(12, 22, p("white", 6))

    # 4) Frosted Turquoise Sea-Glass Pebble & Tiny Ivory Cockle + Seaweed Sprig (x=18..25, y=6..11)
    cv.rect(19, 6, 21, 8, fill=p("teal", 4))
    cv.set(19, 6, p("glass", 6))
    cv.set(21, 8, p("teal", 3))
    # Baby ivory cockle shell
    cv.rect(23, 8, 25, 10, fill=p("cream", 6), outline=p("cedar", 4))
    cv.set(24, 9, p("white", 6))
    # Tiny sea-lettuce / olive kelp curl
    cv.set(16, 19, p("moss", 4))
    cv.set(15, 20, p("moss", 3))

    return cv.to_image()


# ---------------------------------------------------------------------------
# Preview Contact Sheet Builder (5x2 grid, 4x NEAREST + 1x inset)
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, Callable[[Palette], Image.Image]]] = [
    ("fm-w03-hrb-boat.png", 64, 48, draw_boat),
    ("fm-w03-hrb-stall.png", 48, 32, draw_stall),
    ("fm-w03-hrb-net.png", 48, 32, draw_net),
    ("fm-w03-hrb-trap.png", 32, 32, draw_trap),
    ("fm-w03-hrb-bollard.png", 32, 32, draw_bollard),
    ("fm-w03-hrb-crate.png", 32, 32, draw_crate),
    ("fm-w03-hrb-anchor.png", 32, 32, draw_anchor),
    ("fm-w03-hrb-lamp.png", 16, 48, draw_lamp),
    ("fm-w03-hrb-buoy.png", 32, 32, draw_buoy),
    ("fm-w03-hrb-shell.png", 32, 32, draw_shell),
]


def build_preview_4x(rendered: list[tuple[str, Image.Image]], out_path: Path) -> None:
    cols, rows = 5, 2
    cell_w, cell_h = 288, 248
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (24, 30, 42, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (filename, im) in enumerate(rendered):
        c = idx % cols
        r = idx // cols
        x0, y0 = c * cell_w, r * cell_h
        w, h = im.size

        # Card container & subtle checkerboard stage
        sx0, sy0, sx1, sy1 = x0 + 8, y0 + 24, x0 + cell_w - 8, y0 + cell_h - 8
        draw.rectangle([sx0, sy0, sx1, sy1], fill=(38, 45, 58, 255), outline=(72, 82, 102, 255))
        tile_chk = 12
        for cy in range(sy0 + 2, sy1 - 1, tile_chk):
            for cx in range(sx0 + 2, sx1 - 1, tile_chk):
                if ((cx - sx0) // tile_chk + (cy - sy0) // tile_chk) % 2 == 0:
                    draw.rectangle(
                        [cx, cy, min(sx1 - 2, cx + tile_chk - 1), min(sy1 - 2, cy + tile_chk - 1)],
                        fill=(45, 53, 68, 255),
                    )

        # Header label
        stem = filename.removesuffix(".png")
        draw.text((x0 + 10, y0 + 6), f"{idx + 1}. {stem} ({w}x{h})", fill=(235, 240, 248, 255))

        # 4x NEAREST main sprite centered in stage
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        px = sx0 + ((sx1 - sx0) - im4.width) // 2
        py = sy0 + ((sy1 - sy0) - im4.height) // 2 + 4
        sheet.alpha_composite(im4, (px, py))

        # 1x inset box in top-right corner of stage
        ix1 = sx1 - 6
        iy0 = sy0 + 6
        ix0 = ix1 - (w + 8)
        iy1 = iy0 + (h + 8)
        draw.rectangle([ix0, iy0, ix1, iy1], fill=(26, 32, 44, 235), outline=(104, 118, 142, 255))
        sheet.alpha_composite(im, (ix0 + 4, iy0 + 4))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)


def main() -> None:
    pal = Palette(PALETTE_PATH)
    PIECES_DIR.mkdir(parents=True, exist_ok=True)

    rendered: list[tuple[str, Image.Image]] = []
    for filename, exp_w, exp_h, fn in ITEMS:
        im = fn(pal)
        if im.size != (exp_w, exp_h):
            raise RuntimeError(f"{filename}: expected {exp_w}x{exp_h}, got {im.size}")
        out_file = PIECES_DIR / filename
        im.save(out_file)
        rendered.append((filename, im))
        print(f"Wrote {out_file.relative_to(REPO_ROOT)} ({exp_w}x{exp_h})")

    build_preview_4x(rendered, PREVIEW_PATH)
    print(f"Wrote {PREVIEW_PATH.relative_to(REPO_ROOT)} (5x2 grid, 4x NEAREST + 1x inset)")


if __name__ == "__main__":
    main()
