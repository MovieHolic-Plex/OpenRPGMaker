#!/usr/bin/env python3
"""Gold Standard F33 generator for snow-north Hero Buildings B (ogv2-f180).

Produces ONLY these 4 handcrafted 3/4 pixel-art hero buildings locked 100% to snow-north.json:
  1. sn-f18-bld-icebreaker-wharf-house.png (7x6 tiles = 112x96  px) — signSlot (2, 3, 3, 1)
  2. sn-f18-bld-snow-onsen-bathhouse.png   (7x6 tiles = 112x96  px) — signSlot (2, 3, 3, 1)
  3. sn-f18-bld-fur-apothecary-shop.png    (6x6 tiles =  96x96  px) — signSlot (1, 3, 4, 1)
  4. sn-f18-bld-aurora-watchtower.png      (5x8 tiles =  80x128 px) — fortification beacon tower

Art & Engineering Standards:
  - Strict 3/4 top-down perspective (35-45% visible snow-blanketed roof/parapet top planes
    with north-receding gable ridges and rich rooftop architectural features)
  - Crisp pure Arctic snow white (`white` & `coolwhite` ramps — ZERO yellow cast on snow!)
  - Material-colored [0] ramp contours (ZERO #000000 pixels anywhere)
  - Strict palette lock (pv=0) & binary alpha 0/255 (av=0) against palettes/snow-north.json
  - Signboard Rule (방식 1): ZERO text/letters/runes anywhere; crisp high-contrast Nordic
    pixel-art pictogram plaques aligned cleanly to tile-grid signSlots.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Mapping, Sequence

from PIL import Image

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _hex_to_rgba(hx: str) -> Color:
    s = hx.strip().lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


class PaletteBank:
    """Locked ramp lookup backed strictly by snow-north.json."""

    def __init__(self, palette_path: Path) -> None:
        raw = json.loads(palette_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[Color]] = {
            name: [_hex_to_rgba(hx) for hx in cols]
            for name, cols in raw["ramps"].items()
        }
        self.allowed_rgb: set[tuple[int, int, int]] = {
            (c[0], c[1], c[2]) for cols in self.ramps.values() for c in cols
        }

    def c(self, ramp: str, idx: int) -> Color:
        arr = self.ramps[ramp]
        if idx < 0:
            return arr[0]
        if idx >= len(arr):
            return arr[-1]
        return arr[idx]


class PixelCanvas:
    """Deterministic binary-alpha pixel canvas with crisp 3/4 Nordic architectural helpers."""

    def __init__(self, width: int, height: int, pal: PaletteBank) -> None:
        self.w = width
        self.h = height
        self.pal = pal
        self.img = Image.new("RGBA", (width, height), TRANSPARENT)
        self.px_access = self.img.load()

    def c(self, ramp: str, idx: int) -> Color:
        return self.pal.c(ramp, idx)

    def px(self, x: int, y: int, col: Color | None) -> None:
        if col is None:
            return
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = col

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px_access[x, y]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, col: Color) -> None:
        if not (0 <= y < self.h):
            return
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        for x in range(max(0, xa), min(self.w - 1, xb) + 1):
            self.px_access[x, y] = col

    def vline(self, x: int, y0: int, y1: int, col: Color) -> None:
        if not (0 <= x < self.w):
            return
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            self.px_access[x, y] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            for x in range(max(0, xa), min(self.w - 1, xb) + 1):
                self.px_access[x, y] = col

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def bevel_box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: Color,
        top_left: Color,
        bot_right: Color,
        outline: Color | None = None,
    ) -> None:
        if outline is not None:
            self.rect(x0, y0, x1, y1, outline)
            ix0, iy0, ix1, iy1 = x0 + 1, y0 + 1, x1 - 1, y1 - 1
        else:
            ix0, iy0, ix1, iy1 = x0, y0, x1, y1
        if ix0 <= ix1 and iy0 <= iy1:
            self.rect(ix0, iy0, ix1, iy1, fill)
            self.hline(ix0, ix1, iy0, top_left)
            self.vline(ix0, iy0, iy1, top_left)
            self.hline(ix0, ix1, iy1, bot_right)
            self.vline(ix1, iy0, iy1, bot_right)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def disc(self, cx: float, cy: float, rx: float, ry: float, col: Color) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            dy = (y - cy) / max(0.5, ry)
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                if dx * dx + dy * dy <= 1.0:
                    self.px_access[x, y] = col

    def stamp(
        self,
        ox: int,
        oy: int,
        rows: Sequence[str],
        cmap: Mapping[str, Color | None],
    ) -> None:
        for dy, row in enumerate(rows):
            y = oy + dy
            if not (0 <= y < self.h):
                continue
            for dx, ch in enumerate(row):
                if ch in (".", " "):
                    continue
                col = cmap.get(ch)
                if col is not None:
                    self.px(ox + dx, y, col)

    def snow_mound(self, cx: float, y_base: int, rx: float, height: float, sunlit_left: bool = True) -> None:
        """Paint a pure Arctic white/coolwhite snow pillow with zero yellow cast."""
        x0 = max(0, int(math.floor(cx - rx)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx)))
        for x in range(x0, x1 + 1):
            nx = (x - cx) / max(1.0, rx)
            if abs(nx) > 1.0:
                continue
            h_here = int(round(height * math.sqrt(max(0.0, 1.0 - nx * nx))))
            if h_here <= 0:
                continue
            y_top = y_base - h_here + 1
            for y in range(y_top, y_base + 1):
                if y == y_base:
                    col = self.c("coolwhite", 1 if nx > 0.2 else 2)
                elif y == y_top:
                    col = self.c("white", 6) if (nx < 0.35 if sunlit_left else nx > -0.35) else self.c("white", 5)
                elif y == y_top + 1:
                    col = self.c("white", 6 if nx < 0.0 else 5)
                else:
                    col = self.c("white", 4) if nx < 0.15 else self.c("coolwhite", 3 if nx < 0.55 else 2)
                self.px(x, y, col)

    def steam_puff(self, cx: int, cy: int, r: int = 2) -> None:
        """Paint a visible mineral-steam puff with coolwhite contour & pure white core."""
        if r <= 1:
            self.frame(cx - 1, cy - 1, cx + 1, cy + 1, self.c("coolwhite", 2))
            self.px(cx, cy, self.c("white", 6))
        else:
            self.disc(cx, cy, r + 0.4, r - 0.3, self.c("coolwhite", 1))
            self.disc(cx, cy, r - 0.4, max(1.0, r - 1.1), self.c("coolwhite", 4))
            self.px(cx - 1, cy - 1, self.c("white", 6))
            self.px(cx, cy - 1, self.c("white", 6))
            self.px(cx, cy, self.c("white", 5))

    def icicles(self, x0: int, x1: int, y_eave: int, seed: int = 1, max_len: int = 4) -> None:
        """Hang crisp glacial cyan-white icicles from a snow eave."""
        for x in range(x0, x1 + 1):
            hv = _hash2(x, y_eave, seed)
            if x % 3 == 0:
                ln = 2 + (hv % max(1, max_len - 1))
                for dy in range(ln):
                    yy = y_eave + dy
                    if dy == 0:
                        self.px(x, yy, self.c("white", 6))
                    elif dy == ln - 1:
                        self.px(x, yy, self.c("glass", 6))
                    else:
                        self.px(x, yy, self.c("coolwhite", 4) if dy == 1 else self.c("glass", 5))
            elif x % 3 == 1 and (hv % 3 == 0):
                self.px(x, y_eave, self.c("coolwhite", 3))
                self.px(x, y_eave + 1, self.c("glass", 5))

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.img.save(path, format="PNG")


def _hash2(x: int, y: int, seed: int = 0) -> int:
    n = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    n = ((n >> 13) ^ n) * 1274126177
    return (n ^ (n >> 16)) & 0xFFFF


# ==============================================================================
# 1. sn-f18-bld-icebreaker-wharf-house.png (7x6 tiles = 112x96 px)
#    Fjord Whaler & Ice-Harbor Warehouse — tarred dark-spruce & granite 2-story
#    gable roof with snow cap, cargo pulley jib, coiled hawsers & harpoon rack,
#    and Iron Anchor & Silver Fish Pictogram inside signSlot (2, 3, 3, 1).
# ==============================================================================
def build_icebreaker_wharf_house(pal: PaletteBank) -> PixelCanvas:
    cv = PixelCanvas(112, 96, pal)
    c = cv.c

    # --- A. Grounded Contact Shadow & Battered Fjord Granite Foundation (y=63..95) ---
    cv.rect(7, 92, 106, 94, c("ink", 0))
    cv.hline(9, 104, 95, c("stone", 0))
    cv.rect(6, 89, 105, 92, c("stone", 0))
    cv.rect(7, 88, 104, 91, c("stone", 1))

    # 1st-story rusticated grey granite warehouse masonry (x=8..103, y=63..90)
    for y in range(63, 91):
        course = (y - 63) // 5
        cy = (y - 63) % 5
        for x in range(8, 104):
            if x in (8, 103) or y == 90:
                cv.px(x, y, c("stone", 0))
                continue
            joint = ((x + (6 if course % 2 else 0)) % 11) == 0
            hv = _hash2(x // 2, course, 11) % 7
            # Top-left daylight + under-beam shadow at y=63..65
            if y <= 64:
                col = c("stone", 0) if x > 75 else c("stone", 1)
            elif cy == 0 or joint:
                col = c("stone", 1) if x > 68 else c("stone", 2)
            elif cy == 1 and not joint:
                col = c("stone", 5 if x < 42 else (4 if x < 78 else 3))
            else:
                base_idx = 4 if x < 36 else (3 if x < 76 else 2)
                if hv == 0 and base_idx < 5:
                    base_idx += 1
                elif hv == 6 and base_idx > 1:
                    base_idx -= 1
                col = c("stone", base_idx)
            cv.px(x, y, col)

    # Heavy granite corner quoins (left sunlit, right shaded)
    for qy in range(64, 89, 5):
        w_q = 7 if ((qy - 64) // 5) % 2 == 0 else 5
        cv.bevel_box(8, qy, 8 + w_q, min(89, qy + 4), c("stone", 4), c("stone", 6), c("stone", 2), c("stone", 0))
        cv.bevel_box(103 - w_q, qy, 103, min(89, qy + 4), c("stone", 2), c("stone", 3), c("stone", 1), c("stone", 0))

    # --- B. 2nd-Story Tarred Dark-Spruce Timber Facade (x=8..103, y=40..63) ---
    for y in range(40, 64):
        plank = (y - 40) % 4
        for x in range(8, 104):
            if x in (8, 103):
                cv.px(x, y, c("darkwood", 0))
                continue
            hv = _hash2(x // 3, y // 4, 23) % 6
            if y <= 42:
                col = c("darkwood", 0 if x > 60 else 1)
            elif plank == 0:
                col = c("darkwood", 1 if x < 70 else 0)
            elif plank == 1:
                col = c("wood", 3 if (x < 48 and hv < 4) else 2)
            else:
                col = c("darkwood", 3 if (x < 52 and hv < 4) else (2 if x < 84 else 1))
            cv.px(x, y, col)

    # Heavy tarred spruce structural posts & inter-story belt beam (y=62..64)
    cv.bevel_box(7, 62, 104, 64, c("darkwood", 2), c("wood", 3), c("darkwood", 0), None)
    cv.hline(7, 104, 61, c("darkwood", 0))
    for px0 in (9, 29, 80, 100):
        cv.rect(px0, 41, px0 + 2, 62, c("darkwood", 1))
        cv.vline(px0, 41, 62, c("wood", 3) if px0 < 60 else c("darkwood", 2))
        cv.vline(px0 + 2, 41, 62, c("darkwood", 0))
        cv.rect(px0, 62, px0 + 2, 63, c("steel", 2))
        cv.px(px0 + 1, 62, c("steel", 5))

    # --- C. 2nd-Story Warm Lantern-Lit Maritime Casement Windows (Left & Right) ---
    for wx0, wx1 in ((13, 27), (84, 98)):
        cv.rect(wx0 - 1, 45, wx1 + 1, 59, c("darkwood", 0))
        cv.bevel_box(wx0, 46, wx1, 58, c("wood", 2), c("wood", 4), c("darkwood", 1), None)
        mid_x = (wx0 + wx1) // 2
        for pane_x0, pane_x1 in ((wx0 + 2, mid_x - 1), (mid_x + 1, wx1 - 2)):
            cv.rect(pane_x0, 48, pane_x1, 56, c("orange", 3))
            cv.rect(pane_x0 + 1, 49, pane_x1 - 1, 54, c("orange", 4))
            cv.px(pane_x0 + 1, 49, c("orange", 5))
            cv.px(pane_x0 + 2, 50, c("yellow", 5))
            cv.hline(pane_x0, pane_x1, 52, c("darkwood", 1))
        cv.vline(mid_x, 47, 57, c("darkwood", 1))
        cv.rect(wx0 - 1, 58, wx1 + 1, 60, c("wood", 3))
        cv.hline(wx0 - 1, wx1 + 1, 58, c("white", 6))
        cv.hline(wx0, wx1, 59, c("coolwhite", 3))

    # --- D. 3/4 Pitched Tarred-Slate Roof with Pure Arctic Snow Blanket (y=6..41) ---
    for y in range(7, 40):
        t = (y - 7) / 32.0
        inset = int(round((1.0 - t) * 7.0))
        rx0 = 4 + inset
        rx1 = 107 - inset
        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1):
                cv.px(x, y, c("rooftile", 0))
                continue
            hv = _hash2(x // 4, y // 3, 41)
            shingle_patch = (
                (23 <= y <= 28 and 18 <= x <= 32)
                or (19 <= y <= 24 and 76 <= x <= 91)
                or (31 <= y <= 35 and 81 <= x <= 96)
            )
            if shingle_patch:
                row_line = (y % 3) == 0
                joint_x = ((x + (y // 3) * 3) % 5) == 0
                if row_line:
                    sh_col = c("rooftile", 0)
                elif joint_x:
                    sh_col = c("rooftile", 1)
                else:
                    sh_col = c("rooftile", 3 if x < 56 else 2)
                cv.px(x, y, sh_col)
                continue

            wave = int(round(1.6 * math.sin(x * 0.19 + (y // 6) * 0.9)))
            band = (y + wave) % 8
            if y <= 10:
                col = c("white", 6) if x < 72 else c("white", 5)
            elif x < 48:
                col = c("white", 6 if band < 4 else (5 if band < 7 else 4))
            elif x < 82:
                col = c("white", 5 if band < 3 else 4) if (hv % 4 != 0) else c("coolwhite", 4)
            else:
                col = c("coolwhite", 4 if band < 3 else (3 if band < 6 else 2))
            cv.px(x, y, col)

    # Soft snow lip above each exposed shingle patch
    cv.hline(17, 33, 22, c("white", 6))
    cv.hline(75, 92, 18, c("white", 5))
    cv.hline(80, 97, 30, c("coolwhite", 4))

    # North ridge snow crest & south eave snow overhang
    cv.hline(11, 100, 6, c("rooftile", 1))
    cv.hline(12, 99, 7, c("white", 6))
    cv.hline(11, 100, 8, c("white", 6))
    cv.hline(4, 107, 39, c("white", 6))
    cv.hline(4, 107, 40, c("coolwhite", 3))
    cv.hline(5, 106, 41, c("rooftile", 0))
    cv.icicles(6, 32, 41, seed=7, max_len=4)
    cv.icicles(79, 105, 41, seed=13, max_len=4)

    # Top-left Fjord Granite Chimney Stack (x=16..25, y=2..17)
    cv.rect(16, 4, 25, 17, c("stone", 0))
    for cy in range(5, 17):
        for cx_i in range(17, 25):
            mortar = ((cy % 3) == 0) or ((cx_i + (cy // 3) * 2) % 4 == 0)
            cv.px(cx_i, cy, c("stone", 2 if mortar else (5 if cx_i < 21 else 3)))
    cv.rect(15, 3, 26, 5, c("stone", 1))
    cv.hline(15, 26, 2, c("coolwhite", 2))
    cv.hline(16, 25, 3, c("white", 6))
    cv.snow_mound(20.5, 17, 6.0, 2.8, sunlit_left=True)

    # --- E. Central 3/4 Wharf Hoist Gable & Cargo Pulley Jib (x=33..78, y=4..40) ---
    # North-receding snow ridge connecting gable apex back to main ridge
    cv.rect(53, 4, 58, 7, c("coolwhite", 2))
    cv.rect(54, 5, 57, 8, c("white", 6))
    for y in range(6, 40):
        half_w = min(22, 2 + (y - 6) * 20 // 21)
        gx0 = 55 - half_w
        gx1 = 56 + half_w
        # Outer dark-spruce roof contour + thick pure snow cap on upper slopes
        for x in range(gx0, gx1 + 1):
            dist_edge = min(x - gx0, gx1 - x)
            if dist_edge == 0:
                cv.px(x, y, c("rooftile", 0))
            elif dist_edge == 1:
                cv.px(x, y, c("white", 6) if x <= 55 else c("white", 5))
            elif dist_edge == 2:
                cv.px(x, y, c("white", 5) if x <= 55 else c("coolwhite", 3))
            elif dist_edge == 3:
                cv.px(x, y, c("wood", 4) if x <= 55 else c("wood", 2))
            elif dist_edge == 4:
                cv.px(x, y, c("darkwood", 0))
            else:
                plank = (y % 3) == 0
                cv.px(x, y, c("darkwood", 1 if plank else (3 if x < 56 else 2)))

    # 2nd-story Hoist Loft Double Shutter Hatch inside Gable (x=46..65, y=22..38)
    cv.bevel_box(46, 22, 65, 38, c("wood", 2), c("wood", 4), c("darkwood", 1), c("darkwood", 0))
    for vx in range(49, 63, 3):
        cv.vline(vx, 24, 36, c("darkwood", 1))
    cv.vline(55, 22, 38, c("darkwood", 0))
    cv.vline(56, 22, 38, c("wood", 4))
    for hy in (26, 34):
        cv.hline(47, 54, hy, c("steel", 3))
        cv.hline(57, 64, hy, c("steel", 2))

    # Protruding Timber & Forged-Iron Cargo Pulley Jib Crane (x=53..67, y=12..36)
    cv.rect(54, 12, 66, 15, c("darkwood", 0))
    cv.hline(54, 65, 13, c("cha", 6))
    cv.hline(54, 65, 14, c("cha", 4))
    cv.line(56, 20, 63, 15, c("steel", 4))
    cv.line(56, 21, 64, 15, c("steel", 1))
    cv.disc(64.5, 17.5, 2.3, 2.3, c("steel", 0))
    cv.disc(64.5, 17.5, 1.5, 1.5, c("steel", 5))
    cv.px(64, 17, c("steel", 1))
    for cy in range(20, 32):
        cv.px(64, cy, c("steel", 6 if cy % 2 == 0 else 3))
        cv.px(65, cy, c("steel", 0))
    # Forged cargo hook with dark backing contour
    cv.rect(62, 32, 67, 36, c("darkwood", 0))
    cv.px(64, 32, c("steel", 5))
    cv.px(63, 33, c("steel", 5))
    cv.px(63, 34, c("steel", 4))
    cv.px(64, 35, c("white", 6))
    cv.px(65, 35, c("steel", 5))
    cv.px(66, 34, c("steel", 6))

    # --- F. SignSlot (dx=2, dy=3, w=3, h=1 -> x=32..79, y=48..63) ---
    # Nordic Maritime Plaque: ZERO text/letters! Pure Iron Anchor & Silver Fish Pictogram!
    cv.rect(32, 48, 79, 63, c("darkwood", 0))
    cv.bevel_box(33, 49, 78, 62, c("ink", 0), c("wood", 4), c("darkwood", 1), None)
    cv.rect(35, 51, 76, 60, c("navy", 0))
    cv.hline(35, 76, 51, c("ink", 1))
    for rx_p, ry_p in ((34, 50), (77, 50), (34, 61), (77, 61)):
        cv.px(rx_p, ry_p, c("orange", 4))

    # Left Pictogram (x=38..51, y=51..60): Crisp Forged-Iron Maritime Anchor
    anchor_rows = [
        ".....SS.....",
        "....SWWS....",
        ".....SS.....",
        "..HHHHHHHH..",
        ".....WH.....",
        ".....WH.....",
        ".W...WH...S.",
        ".WW..WH..SS.",
        "..WWWWWHHS..",
        "....WWWW....",
    ]
    cv.stamp(
        38,
        51,
        anchor_rows,
        {
            "W": c("white", 6),
            "H": c("steel", 6),
            "S": c("steel", 4),
        },
    )

    # Center Braided Hawser Knot Divider (x=53..54, y=53..58)
    for ky in range(53, 59):
        cv.px(53 + (ky % 2), ky, c("cha", 6))
        cv.px(54 - (ky % 2), ky, c("cha", 4))

    # Right Pictogram (x=57..74, y=52..59): Crisp Silver-Blue Fjord Fish
    fish_rows = [
        "......GGGG.......",
        "....CCWWWWCC...G.",
        "..CCWWWWWWWWCCGG.",
        ".WWWBWWWWWWWWCCG.",
        "..CCWWWWWWWWCCGG.",
        "....CCCCCCCC...G.",
        "......GGGG.......",
    ]
    cv.stamp(
        57,
        52,
        fish_rows,
        {
            "W": c("white", 6),
            "C": c("coolwhite", 4),
            "G": c("glass", 5),
            "B": c("ink", 0),
        },
    )

    # --- G. 1st-Story Granite Arch Cargo Doors, Harpoon Rack & Coiled Hawsers ---
    for x in range(41, 71):
        arch_dip = int(round(3.2 * (1.0 - ((x - 55.5) / 15.0) ** 2)))
        ay = 69 - max(0, arch_dip)
        cv.vline(x, ay, 70, c("stone", 5 if (x // 3) % 2 == 0 else 3))
        cv.px(x, ay - 1, c("stone", 0))
    cv.rect(43, 70, 68, 91, c("darkwood", 0))
    for y in range(71, 91):
        for x in range(44, 68):
            plank_sep = ((x - 44) % 4) == 0
            if x in (55, 56):
                col = c("darkwood", 0) if x == 55 else c("wood", 4)
            elif plank_sep:
                col = c("darkwood", 1)
            else:
                col = c("cha", 4 if x < 56 else 3) if (y % 6 != 0) else c("cha", 3)
            cv.px(x, y, col)
    for hy in (74, 85):
        cv.rect(44, hy, 53, hy + 1, c("steel", 2))
        cv.hline(44, 53, hy, c("steel", 4))
        cv.rect(58, hy, 67, hy + 1, c("steel", 1))
        cv.hline(58, 67, hy, c("steel", 3))
    cv.rect(52, 79, 53, 81, c("steel", 5))
    cv.rect(58, 79, 59, 81, c("steel", 5))
    cv.bevel_box(40, 90, 71, 93, c("stone", 4), c("white", 5), c("stone", 1), c("stone", 0))

    # Warm Brass Wharf Oil-Lantern beside Arch (x=35..39, y=68..76)
    cv.hline(35, 40, 68, c("steel", 2))
    cv.rect(35, 69, 39, 75, c("darkwood", 0))
    cv.rect(36, 70, 38, 74, c("orange", 4))
    cv.px(37, 71, c("yellow", 5))
    cv.px(37, 72, c("orange", 5))
    cv.hline(35, 39, 69, c("steel", 4))

    # Left Forecourt: Mounted Timber Backboard + 3 Barbed Whaler Harpoons (x=10..26, y=65..91)
    cv.bevel_box(10, 65, 26, 90, c("darkwood", 2), c("wood", 3), c("darkwood", 0), c("darkwood", 0))
    cv.rect(11, 74, 25, 76, c("wood", 4))
    cv.rect(11, 85, 25, 87, c("wood", 3))
    for hx in (13, 18, 23):
        cv.vline(hx, 71, 90, c("cha", 6))
        cv.vline(hx + 1, 71, 90, c("cha", 3))
        # High-contrast forged silver-steel barbed harpoon head against dark spruce rack
        cv.px(hx, 66, c("white", 6))
        cv.vline(hx, 67, 71, c("steel", 6))
        cv.px(hx - 1, 68, c("steel", 6))
        cv.px(hx + 1, 68, c("steel", 5))
        cv.px(hx - 1, 69, c("steel", 4))
        cv.px(hx + 1, 69, c("steel", 3))
    # Hooped oak blubber barrel with snow cap (x=27..36, y=79..92)
    cv.bevel_box(27, 80, 36, 92, c("cha", 4), c("cha", 5), c("cha", 2), c("darkwood", 0))
    cv.vline(30, 81, 91, c("cha", 2))
    cv.vline(33, 81, 91, c("cha", 2))
    cv.hline(28, 35, 83, c("steel", 3))
    cv.hline(28, 35, 89, c("steel", 2))
    cv.snow_mound(31.5, 80, 4.5, 2.5, sunlit_left=True)

    # Right Forecourt: Thick Coiled Hemp Hawsers (x=74..89, y=81..93) & Mooring Crate
    cv.disc(81.5, 88.0, 7.5, 4.8, c("darkwood", 0))
    cv.disc(81.5, 87.5, 6.5, 3.8, c("cha", 4))
    cv.disc(81.5, 86.5, 5.5, 3.2, c("cha", 6))
    cv.disc(81.5, 86.2, 3.8, 2.1, c("cha", 3))
    cv.disc(81.5, 86.0, 2.2, 1.2, c("darkwood", 0))
    for rx_c in range(77, 87, 2):
        cv.px(rx_c, 84, c("cha", 7))
        cv.px(rx_c, 89, c("cha", 5))
    cv.bevel_box(90, 79, 102, 91, c("wood", 3), c("wood", 5), c("darkwood", 1), c("darkwood", 0))
    cv.line(91, 80, 101, 90, c("wood", 4))
    cv.snow_mound(96.0, 79, 5.8, 2.6, sunlit_left=False)
    cv.snow_mound(13.0, 92, 6.5, 3.0, sunlit_left=True)
    cv.snow_mound(99.0, 92, 6.5, 3.0, sunlit_left=False)

    return cv


# ==============================================================================
# 2. sn-f18-bld-snow-onsen-bathhouse.png (7x6 tiles = 112x96 px)
#    Alpine Hot-Spring & Sauna Timber Lodge — snow-blanketed cedar gable roof
#    with steam vent cupola, warm lantern porch & wooden bath buckets, and
#    Rising Steam-Waves & Cedar Tub Pictogram inside signSlot (2, 3, 3, 1).
# ==============================================================================
def build_snow_onsen_bathhouse(pal: PaletteBank) -> PixelCanvas:
    cv = PixelCanvas(112, 96, pal)
    c = cv.c

    # --- A. Grounded Contact Shadow & Thermal River-Stone Plinth (y=64..95) ---
    cv.rect(6, 92, 106, 94, c("ink", 0))
    cv.hline(8, 104, 95, c("stone", 0))
    cv.rect(6, 87, 105, 92, c("stone", 0))
    for y in range(86, 92):
        for x in range(7, 105):
            if x in (7, 104) or y == 91:
                cv.px(x, y, c("stone", 0))
            else:
                cob = ((x + (y % 2) * 4) % 7) == 0 or (y == 88)
                cv.px(x, y, c("stone", 1 if cob else (4 if x < 52 else 3)))

    # --- B. Interlocking Alpine Red-Cedar Timber Log Walls (x=8..103, y=42..86) ---
    for y in range(42, 87):
        log_row = (y - 42) // 4
        ly = (y - 42) % 4
        for x in range(9, 103):
            if x in (9, 102):
                cv.px(x, y, c("darkwood", 0))
                continue
            hv = _hash2(x // 4, log_row, 31) % 5
            if y <= 44:
                col = c("darkwood", 1 if x < 64 else 0)
            elif ly == 0:
                col = c("cedar", 1 if x < 72 else 0)
            elif ly == 1:
                col = c("cha", 5 if (x < 56 and hv < 4) else 4)
            elif ly == 2:
                col = c("cha", 4 if x < 68 else 3)
            else:
                col = c("cedar", 2 if x < 64 else 1)
            cv.px(x, y, col)

    # Protruding Saddle-Notch Round Cedar Log Ends on Left (x=5..11) & Right (x=100..106)
    for log_y in range(45, 85, 4):
        cv.rect(5, log_y, 10, log_y + 3, c("darkwood", 0))
        cv.rect(6, log_y + 1, 9, log_y + 2, c("cha", 6))
        cv.px(7, log_y + 1, c("cha", 7))
        cv.rect(101, log_y, 106, log_y + 3, c("darkwood", 0))
        cv.rect(102, log_y + 1, 105, log_y + 2, c("cha", 4))
        cv.px(103, log_y + 1, c("cha", 5))

    # --- C. Warm Glowing Sauna Shoji-Lattice Windows (Left & Right, y=47..63) ---
    for wx0, wx1 in ((14, 28), (83, 97)):
        cv.rect(wx0 - 1, 47, wx1 + 1, 63, c("darkwood", 0))
        cv.bevel_box(wx0, 48, wx1, 62, c("cha", 4), c("cha", 6), c("cedar", 1), None)
        cv.rect(wx0 + 2, 50, wx1 - 2, 60, c("orange", 3))
        cv.rect(wx0 + 3, 51, wx1 - 3, 58, c("orange", 4))
        cv.rect(wx0 + 4, 52, wx1 - 5, 56, c("orange", 5))
        cv.px(wx0 + 5, 53, c("yellow", 5))
        for gx in range(wx0 + 5, wx1 - 2, 3):
            cv.vline(gx, 50, 60, c("cha", 2))
        for gy in (53, 57):
            cv.hline(wx0 + 2, wx1 - 2, gy, c("cha", 2))
        cv.hline(wx0 - 1, wx1 + 1, 62, c("white", 6))
        cv.hline(wx0, wx1, 63, c("coolwhite", 3))

    # --- D. 3/4 Snow-Blanketed Cedar Gable Roof & Steam Vent Cupola (y=2..44) ---
    for y in range(11, 42):
        t = (y - 11) / 30.0
        inset = int(round((1.0 - t) * 8.0))
        rx0 = 3 + inset
        rx1 = 108 - inset
        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1):
                cv.px(x, y, c("cedar", 0))
                continue
            # Crisp horizontal red-cedar shingle courses melted around warm steam cupola & lower slopes
            cedar_peek = (
                (17 <= y <= 21 and 39 <= x <= 72)
                or (27 <= y <= 31 and 15 <= x <= 29)
                or (28 <= y <= 32 and 81 <= x <= 95)
            )
            if cedar_peek:
                row_sep = (y % 3) == 0
                sh_joint = ((x + (y // 3) * 2) % 5) == 0
                if row_sep:
                    cv.px(x, y, c("darkwood", 1))
                elif sh_joint:
                    cv.px(x, y, c("cha", 2))
                else:
                    cv.px(x, y, c("cha", 5 if x < 56 else 4))
                continue

            wave = int(round(1.8 * math.cos(x * 0.17 + (y // 7) * 0.8)))
            band = (y + wave) % 9
            if y <= 13:
                col = c("white", 6) if x < 74 else c("white", 5)
            elif x < 52:
                col = c("white", 6 if band < 5 else 5)
            elif x < 84:
                col = c("white", 5 if band < 4 else 4)
            else:
                col = c("coolwhite", 4 if band < 4 else (3 if band < 7 else 2))
            cv.px(x, y, col)

    # Soft snow pillows bordering the melted cedar shingle strips
    cv.hline(11, 100, 10, c("coolwhite", 2))
    cv.hline(14, 30, 26, c("white", 6))
    cv.hline(80, 96, 27, c("white", 5))

    # Cedar eave fascia, exposed rafter tails & pure snow overhang (y=40..44)
    cv.hline(3, 108, 40, c("white", 6))
    cv.hline(3, 108, 41, c("coolwhite", 4))
    cv.hline(4, 107, 42, c("cha", 3))
    cv.hline(5, 106, 43, c("darkwood", 0))
    for rx_t in range(8, 104, 6):
        cv.rect(rx_t, 42, rx_t + 1, 43, c("cha", 5 if rx_t < 56 else 4))
    cv.icicles(6, 33, 42, seed=19, max_len=3)
    cv.icicles(78, 105, 42, seed=29, max_len=3)

    # Central Louvered Cedar Steam Vent Cupola on Ridge (x=43..68, y=1..18)
    cv.bevel_box(46, 8, 65, 17, c("cha", 3), c("cha", 5), c("cedar", 1), c("darkwood", 0))
    for ly in (10, 12, 14):
        cv.hline(48, 54, ly, c("darkwood", 0))
        cv.hline(57, 63, ly, c("darkwood", 0))
        cv.hline(48, 54, ly + 1, c("cha", 5))
        cv.hline(57, 63, ly + 1, c("cha", 4))
    cv.vline(55, 8, 17, c("cha", 5))
    cv.vline(56, 8, 17, c("cedar", 1))
    # Miniature snow-capped 3/4 gable cap over cupola (x=43..68, y=3..9)
    for cy in range(3, 9):
        hw = min(13, 2 + (cy - 3) * 2)
        cv.hline(55 - hw, 56 + hw, cy, c("white", 6 if cy <= 6 else 5))
        cv.px(55 - hw, cy, c("coolwhite", 1))
        cv.px(56 + hw, cy, c("coolwhite", 1))
    cv.hline(53, 58, 2, c("coolwhite", 1))
    cv.hline(43, 68, 9, c("cha", 4))
    # Contoured mineral hot-spring steam puffs curling from cupola louvers
    cv.steam_puff(40, 7, r=2)
    cv.steam_puff(38, 3, r=2)
    cv.steam_puff(71, 7, r=2)
    cv.steam_puff(73, 3, r=2)

    # Central 3/4 Porch Gable Hood above Entrance/Sign (x=34..77, y=19..42)
    cv.rect(53, 18, 58, 21, c("coolwhite", 2))
    cv.rect(54, 19, 57, 21, c("white", 6))
    for y in range(20, 42):
        hw = min(21, 2 + (y - 20))
        gx0, gx1 = 55 - hw, 56 + hw
        cv.px(gx0, y, c("darkwood", 0))
        cv.px(gx1, y, c("darkwood", 0))
        cv.px(gx0 + 1, y, c("white", 6))
        cv.px(gx1 - 1, y, c("coolwhite", 4))
        cv.px(gx0 + 2, y, c("cha", 6))
        cv.px(gx1 - 2, y, c("cha", 4))
        if gx0 + 3 <= gx1 - 3:
            for x in range(gx0 + 3, gx1 - 2):
                cv.px(x, y, c("cha", 4 if (y % 3) else 2) if x < 56 else c("cha", 3 if (y % 3) else 1))
    cv.disc(55.5, 31.0, 4.2, 4.2, c("darkwood", 0))
    cv.disc(55.5, 31.0, 3.0, 3.0, c("orange", 4))
    cv.disc(55.5, 31.0, 1.5, 1.5, c("yellow", 5))

    # --- E. SignSlot (dx=2, dy=3, w=3, h=1 -> x=32..79, y=48..63) ---
    # Nordic Onsen Plaque: ZERO text/letters! Rising Steam-Waves & Cedar Tub Pictogram!
    cv.rect(32, 48, 79, 63, c("darkwood", 0))
    cv.bevel_box(33, 49, 78, 62, c("ink", 0), c("cha", 6), c("cedar", 1), None)
    cv.rect(35, 51, 76, 60, c("navy", 0))
    for rx_p, ry_p in ((34, 50), (77, 50), (34, 61), (77, 61)):
        cv.px(rx_p, ry_p, c("orange", 5))

    onsen_rows = [
        "......WW....WW....WW......",
        ".....WC....WC....WC.......",
        "......WW....WW....WW......",
        ".......CW....CW....CW.....",
        "......WW....WW....WW......",
        "..TTTTTTTTTTTTTTTTTTTTTT..",
        "..TGGGGGGGGGGGGGGGGGGGGT..",
        "...CCCCCCCCCCCCCCCCCCCC...",
        "...SSSSSSSSSSSSSSSSSSSS...",
        "....CCCCCCCCCCCCCCCCCC....",
    ]
    cv.stamp(
        43,
        51,
        onsen_rows,
        {
            "W": c("white", 6),
            "C": c("coolwhite", 4),
            "T": c("cha", 7),
            "G": c("glass", 6),
            "S": c("steel", 5),
        },
    )
    for sx in range(46, 66, 3):
        cv.px(sx, 58, c("cha", 5))
        cv.px(sx, 60, c("cha", 5))

    # --- F. 1st-Story Warm Lantern Porch, Sliding Cedar Doors & Bath Buckets ---
    cv.bevel_box(32, 64, 79, 67, c("cha", 4), c("cha", 6), c("cedar", 1), c("darkwood", 0))
    for px0 in (34, 74):
        cv.rect(px0, 67, px0 + 3, 90, c("darkwood", 0))
        cv.vline(px0 + 1, 67, 90, c("cha", 5))
        cv.vline(px0 + 2, 67, 90, c("cha", 3))
        cv.rect(px0 - 1, 88, px0 + 4, 91, c("stone", 3))

    # Twin Hanging Warm Porch Lanterns
    for lx0 in (38, 69):
        cv.vline(lx0 + 2, 67, 69, c("steel", 2))
        cv.rect(lx0, 69, lx0 + 4, 75, c("darkwood", 0))
        cv.hline(lx0 - 1, lx0 + 5, 69, c("cha", 5))
        cv.rect(lx0 + 1, 70, lx0 + 3, 74, c("orange", 4))
        cv.px(lx0 + 2, 71, c("yellow", 5))
        cv.px(lx0 + 2, 72, c("orange", 5))
        cv.hline(lx0, lx0 + 4, 75, c("cha", 3))

    # Central Double Cedar Sliding Bathhouse Entrance (x=44..67, y=68..90)
    cv.rect(44, 68, 67, 90, c("darkwood", 0))
    for door_x0, door_x1 in ((45, 55), (56, 66)):
        cv.bevel_box(door_x0, 69, door_x1, 89, c("cha", 4), c("cha", 6), c("cedar", 2), None)
        cv.rect(door_x0 + 2, 71, door_x1 - 2, 79, c("orange", 3))
        cv.rect(door_x0 + 3, 72, door_x1 - 3, 78, c("orange", 4))
        cv.px(door_x0 + 4, 73, c("yellow", 5))
        cv.vline((door_x0 + door_x1) // 2, 71, 79, c("cha", 2))
        cv.hline(door_x0 + 2, door_x1 - 2, 75, c("cha", 2))
        for vx in range(door_x0 + 2, door_x1 - 1, 2):
            cv.vline(vx, 81, 88, c("cha", 3))
    cv.bevel_box(39, 90, 72, 93, c("cha", 5), c("cha", 7), c("cedar", 2), c("darkwood", 0))

    # Left Forecourt: Cedar Bench with Stacked Wooden Bath Buckets (Oke) & Towels
    cv.bevel_box(10, 84, 31, 87, c("cha", 5), c("cha", 6), c("cedar", 2), c("darkwood", 0))
    cv.rect(12, 87, 14, 92, c("cedar", 1))
    cv.rect(27, 87, 29, 92, c("cedar", 1))
    for bx, by in ((11, 79), (18, 79), (14, 74)):
        cv.bevel_box(bx, by, bx + 5, by + 5, c("cha", 5), c("cha", 7), c("cha", 3), c("darkwood", 0))
        cv.hline(bx + 1, bx + 4, by + 2, c("steel", 4))
        cv.hline(bx + 1, bx + 4, by + 4, c("steel", 3))
    cv.bevel_box(24, 80, 30, 84, c("white", 5), c("white", 6), c("coolwhite", 3), c("coolwhite", 0))
    cv.hline(25, 29, 82, c("coolwhite", 2))

    # Right Forecourt: Steaming Outdoor Cedar Hot-Spring Barrel Tub (x=80..96, y=73..92)
    cv.disc(88.0, 89.5, 8.2, 3.0, c("darkwood", 0))
    cv.rect(80, 79, 96, 90, c("darkwood", 0))
    for x in range(81, 96):
        stave = ((x - 81) % 3) == 0
        cv.vline(x, 80, 89, c("cha", 2 if stave else (5 if x < 89 else 4)))
    cv.hline(81, 95, 83, c("steel", 4))
    cv.hline(81, 95, 87, c("steel", 3))
    cv.disc(88.0, 79.0, 8.0, 2.6, c("cha", 6))
    cv.disc(88.0, 79.0, 6.6, 1.8, c("glass", 5))
    cv.hline(84, 91, 79, c("glass", 6))
    for sx, sy in ((85, 75), (86, 73), (90, 74), (91, 72)):
        cv.px(sx, sy, c("white", 6))
        cv.px(sx + 1, sy + 1, c("coolwhite", 4))

    cv.snow_mound(9.0, 92, 5.5, 3.0, sunlit_left=True)
    cv.snow_mound(101.0, 92, 6.0, 3.2, sunlit_left=False)

    return cv


# ==============================================================================
# 3. sn-f18-bld-fur-apothecary-shop.png (6x6 tiles = 96x96 px)
#    Northern Furrier & Frost-Herb Trading Post — steep snow-laden shingle roof
#    with icicle fringe, warm bay window displaying fur cloaks & glowing
#    cyan/amber tonic flasks, and Fur-Cloak & Herb-Flask Pictogram in signSlot (1, 3, 4, 1).
# ==============================================================================
def build_fur_apothecary_shop(pal: PaletteBank) -> PixelCanvas:
    cv = PixelCanvas(96, 96, pal)
    c = cv.c

    # --- A. Grounded Contact Shadow & Granite Trading-Post Plinth (y=64..95) ---
    cv.rect(5, 92, 91, 94, c("ink", 0))
    cv.hline(7, 89, 95, c("stone", 0))
    cv.rect(5, 87, 90, 92, c("stone", 0))
    for y in range(86, 92):
        for x in range(6, 90):
            if x in (6, 89) or y == 91:
                cv.px(x, y, c("stone", 0))
            else:
                joint = ((x + (y % 2) * 5) % 9) == 0 or y == 88
                cv.px(x, y, c("stone", 1 if joint else (4 if x < 48 else 3)))

    # --- B. Half-Timbered Spruce & Frosted Plaster Shop Facade (x=6..89, y=43..86) ---
    for y in range(43, 87):
        for x in range(6, 90):
            if x in (6, 89):
                cv.px(x, y, c("darkwood", 0))
                continue
            if y <= 45:
                cv.px(x, y, c("darkwood", 0 if x > 54 else 1))
            elif y < 64:
                plank = (y % 4) == 0
                cv.px(x, y, c("darkwood", 1 if plank else 2) if x > 48 else c("wood", 2 if plank else 3))
            else:
                hv = _hash2(x // 2, y // 2, 53) % 5
                cv.px(x, y, c("concrete", 5 if (x < 48 and hv < 3) else 4))

    for px0 in (6, 36, 58, 87):
        cv.rect(px0, 44, min(89, px0 + 2), 86, c("darkwood", 1))
        cv.vline(px0, 44, 86, c("wood", 4) if px0 < 50 else c("darkwood", 2))
    cv.bevel_box(6, 63, 89, 65, c("wood", 3), c("wood", 5), c("darkwood", 0), None)

    # --- C. 3/4 Steep Snow-Laden Shingle Roof, Dormer Gable & Icicle Fringe (y=1..46) ---
    for y in range(6, 43):
        t = (y - 6) / 36.0
        inset = int(round((1.0 - t) * 9.0))
        rx0 = 3 + inset
        rx1 = 92 - inset
        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1):
                cv.px(x, y, c("rooftile", 0))
                continue
            # Crisp horizontal scalloped Nordic slate shingle courses peeking through snow
            shingle_expose = (
                (18 <= y <= 23 and 17 <= x <= 31)
                or (21 <= y <= 26 and 64 <= x <= 79)
                or (31 <= y <= 35 and 13 <= x <= 25)
            )
            if shingle_expose:
                row_line = (y % 3) == 0
                scallop = ((x + (y // 3) * 2) % 4) == 0
                if row_line:
                    cv.px(x, y, c("rooftile", 0))
                elif scallop:
                    cv.px(x, y, c("rooftile", 1))
                else:
                    cv.px(x, y, c("rooftile", 3 if x < 48 else 2))
                continue

            wave = int(round(1.7 * math.sin(x * 0.21 + (y // 6) * 1.1)))
            band = (y + wave) % 8
            if y <= 9:
                col = c("white", 6) if x < 62 else c("white", 5)
            elif x < 44:
                col = c("white", 6 if band < 5 else 5)
            elif x < 70:
                col = c("white", 5 if band < 4 else 4)
            else:
                col = c("coolwhite", 4 if band < 4 else (3 if band < 7 else 2))
            cv.px(x, y, col)

    cv.hline(12, 83, 5, c("rooftile", 1))
    cv.hline(16, 32, 17, c("white", 6))
    cv.hline(63, 80, 20, c("white", 5))
    cv.hline(12, 26, 30, c("white", 6))

    # Top-left Red-Brick & Stone Apothecary Alembic Chimney (x=14..22, y=2..17)
    cv.rect(14, 4, 22, 17, c("brick", 0))
    for cy in range(5, 17):
        for cx_i in range(15, 22):
            mortar = (cy % 3 == 0) or ((cx_i + cy // 3) % 3 == 0)
            cv.px(cx_i, cy, c("stone", 3) if mortar else c("brick", 4 if cx_i < 19 else 2))
    cv.hline(13, 23, 3, c("coolwhite", 2))
    cv.hline(14, 22, 4, c("white", 6))
    cv.steam_puff(19, 1, r=1)

    # Central Steep Nordic Gable Dormer with North-Receding Ridge (x=30..65, y=1..42)
    cv.rect(45, 3, 50, 6, c("coolwhite", 2))
    cv.rect(46, 4, 49, 7, c("white", 6))
    # Carved Nordic elk-antler wooden ridge finial (y=1..4)
    cv.px(46, 2, c("cha", 6))
    cv.px(49, 2, c("cha", 5))
    cv.px(45, 1, c("cha", 7))
    cv.px(50, 1, c("cha", 6))
    for y in range(6, 42):
        hw = min(17, 1 + (y - 6) * 16 // 26)
        gx0, gx1 = 47 - hw, 48 + hw
        cv.px(gx0, y, c("darkwood", 0))
        cv.px(gx1, y, c("darkwood", 0))
        cv.px(gx0 + 1, y, c("white", 6))
        cv.px(gx1 - 1, y, c("coolwhite", 4))
        cv.px(gx0 + 2, y, c("cha", 5))
        cv.px(gx1 - 2, y, c("cha", 3))
        for x in range(gx0 + 3, gx1 - 2):
            plank = (x % 3) == 0
            cv.px(x, y, c("wood", 2 if plank else (4 if x < 48 else 3)))

    # Warm Herb-Loft Bullseye Window inside Dormer (cx=47.5, cy=25.5)
    cv.disc(47.5, 25.5, 5.2, 5.2, c("darkwood", 0))
    cv.disc(47.5, 25.5, 4.0, 4.0, c("cha", 5))
    cv.disc(47.5, 25.5, 2.8, 2.8, c("glass", 5))
    cv.px(46, 24, c("glass", 6))
    cv.px(47, 25, c("foliage", 6))
    cv.hline(45, 50, 25, c("darkwood", 1))
    cv.vline(47, 23, 28, c("darkwood", 1))

    # Rich Snow Eave Overhang & Sparkling Glacial Icicle Fringe (y=41..47)
    cv.hline(3, 92, 41, c("white", 6))
    cv.hline(3, 92, 42, c("coolwhite", 4))
    cv.hline(4, 91, 43, c("rooftile", 0))
    cv.icicles(5, 90, 42, seed=37, max_len=5)

    # Organic Hanging Fox/Sable Pelt (left eave x=8..14, y=49..61) & Tied Herb Bouquet (right x=81..87)
    pelt_rows = [
        "..DDD..",
        ".DWWWD.",
        "DWCCCHD",
        "DCCHHCD",
        "DCCHHCD",
        ".DCHCD.",
        "DCCHHCD",
        "DW.D.WD",
        ".D...D.",
    ]
    cv.stamp(8, 50, pelt_rows, {"D": c("darkwood", 0), "W": c("white", 6), "C": c("cha", 4), "H": c("cha", 6)})
    herb_rows = [
        "..KKK..",
        ".DTTTD.",
        "DTFFFTD",
        "DTFTFTD",
        ".DF.FD.",
        "DF.G.FD",
        ".D...D.",
    ]
    cv.stamp(81, 50, herb_rows, {"K": c("cha", 6), "D": c("foliage", 0), "T": c("teal", 4), "F": c("foliage", 6), "G": c("glass", 6)})

    # --- D. SignSlot (dx=1, dy=3, w=4, h=1 -> x=16..79, y=48..63) ---
    # Nordic Furrier & Apothecary Plaque: ZERO text/letters! Fur-Cloak & Herb-Flask Pictogram!
    cv.rect(16, 48, 79, 63, c("darkwood", 0))
    cv.bevel_box(17, 49, 78, 62, c("ink", 0), c("cha", 6), c("darkwood", 1), None)
    cv.rect(19, 51, 76, 60, c("navy", 0))
    for rx_p, ry_p in ((18, 50), (77, 50), (18, 61), (77, 61)):
        cv.px(rx_p, ry_p, c("orange", 5))

    # Left Emblem (x=22..40, y=51..60): Ermine-Collared Sable Fur Cloak with Golden Clasp
    cloak_rows = [
        "....WWWW.WWWW....",
        "...WWWWGGGWWWW...",
        "..WWWWWWGWWWWWW..",
        "..CCCCDDYDDCCCC..",
        ".CCCCCDDDDDCCCCC.",
        ".CCCCHHD.DHHCCCC.",
        ".CCCHHHD.DHHHCCC.",
        "WWWWWWWW.WWWWWWWW",
    ]
    cv.stamp(
        22,
        52,
        cloak_rows,
        {
            "W": c("white", 6),
            "G": c("orange", 5),
            "Y": c("yellow", 5),
            "D": c("cha", 2),
            "H": c("cha", 6),
            "C": c("cha", 4),
        },
    )

    # Center Frost-Diamond Separator (x=45..48, y=54..57)
    cv.px(46, 54, c("glass", 6))
    cv.hline(45, 47, 55, c("white", 6))
    cv.px(46, 56, c("glass", 5))

    # Right Emblem (x=52..73, y=51..60): Glowing Cyan Tonic Flask + Frost-Herb Sprig
    flask_herb_rows = [
        "...KKK........TT...",
        "....WW.......TTT...",
        "....WW......TTT.TT.",
        "...WGGW....TTT.TTT.",
        "..WGGGGW....TTTTT..",
        ".WGFFFFGW....TTT...",
        ".WGFWWFGW...TT.....",
        "..WGFFGW...TT......",
        "...WWWW............",
    ]
    cv.stamp(
        52,
        51,
        flask_herb_rows,
        {
            "K": c("cha", 6),
            "W": c("white", 6),
            "G": c("glass", 5),
            "F": c("foliage", 6),
            "T": c("teal", 5),
        },
    )

    # --- E. 1st-Story Warm Bay Windows (Fur Cloaks & Tonic Flasks) & Shop Door ---
    cv.snow_mound(21.5, 66, 14.0, 2.5, sunlit_left=True)
    cv.bevel_box(8, 66, 35, 86, c("cha", 3), c("cha", 5), c("darkwood", 1), c("darkwood", 0))
    cv.rect(10, 68, 33, 83, c("orange", 1))
    cv.hline(10, 33, 69, c("orange", 4))
    # Displayed Fur Cloak #1 (sable fur + white ermine collar)
    cv.hline(13, 19, 72, c("white", 6))
    cv.hline(12, 20, 73, c("white", 5))
    cv.rect(12, 74, 20, 82, c("cha", 5))
    cv.vline(16, 74, 82, c("orange", 5))
    cv.vline(13, 75, 82, c("cha", 3))
    cv.vline(19, 75, 82, c("cha", 3))
    # Displayed Fur Cloak #2 (arctic wolf silver-navy pelt)
    cv.hline(24, 30, 72, c("white", 6))
    cv.hline(23, 31, 73, c("coolwhite", 4))
    cv.rect(23, 74, 31, 82, c("navy", 4))
    cv.vline(27, 74, 82, c("white", 5))
    cv.vline(24, 75, 82, c("navy", 2))
    cv.vline(21, 68, 83, c("darkwood", 0))
    cv.vline(22, 68, 83, c("cha", 4))
    cv.bevel_box(7, 84, 36, 87, c("cha", 4), c("white", 6), c("darkwood", 1), c("darkwood", 0))

    # Center Arched Trading-Post Door (x=38..57, y=67..91)
    cv.bevel_box(38, 67, 57, 91, c("cha", 4), c("cha", 6), c("darkwood", 1), c("darkwood", 0))
    for vx in range(41, 56, 3):
        cv.vline(vx, 69, 89, c("cha", 2))
    cv.bevel_box(44, 71, 51, 78, c("glass", 5), c("white", 6), c("glass", 2), c("darkwood", 0))
    cv.px(46, 73, c("glass", 6))
    cv.rect(53, 80, 54, 82, c("orange", 5))
    for hy in (70, 86):
        cv.hline(40, 47, hy, c("steel", 4))
    cv.bevel_box(36, 90, 59, 93, c("stone", 4), c("white", 5), c("stone", 1), c("stone", 0))

    # Right Protruding Bay Window — Glowing Cyan & Amber Tonic Flasks (x=60..87, y=65..86)
    cv.snow_mound(73.5, 66, 14.0, 2.5, sunlit_left=False)
    cv.bevel_box(60, 66, 87, 86, c("cha", 3), c("cha", 5), c("darkwood", 1), c("darkwood", 0))
    cv.rect(62, 68, 85, 83, c("ink", 1))
    cv.hline(62, 85, 75, c("cha", 5))
    cv.hline(62, 85, 76, c("darkwood", 0))
    flask_specs = [
        (64, 69, c("foliage", 6), c("glass", 6)),
        (69, 69, c("orange", 5), c("yellow", 5)),
        (75, 69, c("glass", 5), c("white", 6)),
        (80, 69, c("red", 4), c("orange", 5)),
        (64, 77, c("orange", 4), c("yellow", 5)),
        (70, 77, c("foliage", 5), c("foliage", 6)),
        (76, 77, c("glass", 6), c("white", 6)),
        (81, 77, c("teal", 5), c("white", 6)),
    ]
    for fx, fy, body_col, hi_col in flask_specs:
        cv.px(fx + 1, fy, c("cha", 6))
        cv.hline(fx + 1, fx + 2, fy + 1, c("white", 5))
        cv.rect(fx, fy + 2, fx + 3, fy + 5, body_col)
        cv.px(fx + 1, fy + 2, hi_col)
        cv.px(fx + 1, fy + 3, hi_col)
    cv.vline(73, 68, 83, c("darkwood", 0))
    cv.bevel_box(59, 84, 88, 87, c("cha", 4), c("white", 6), c("darkwood", 1), c("darkwood", 0))

    cv.snow_mound(11.0, 92, 6.5, 3.0, sunlit_left=True)
    cv.snow_mound(85.0, 92, 6.5, 3.0, sunlit_left=False)

    return cv


# ==============================================================================
# 4. sn-f18-bld-aurora-watchtower.png (5x8 tiles = 80x128 px)
#    Fjord Beacon & Frost-Guard Watchtower — battered grey granite base,
#    timbered upper snow-roofed turret, blazing iron signal brazier & horn
#    on parapet, south arched oak door.
# ==============================================================================
def build_aurora_watchtower(pal: PaletteBank) -> PixelCanvas:
    cv = PixelCanvas(80, 128, pal)
    c = cv.c

    # --- A. Grounded Contact Shadow & Battered Grey Granite Tower Shaft (y=58..126) ---
    cv.disc(40.5, 123.5, 35.0, 4.2, c("ink", 0))
    cv.rect(6, 121, 73, 125, c("stone", 0))

    # Battered (sloped) granite masonry shaft: widens from x=15..64 at y=58 to x=7..72 at y=121
    for y in range(58, 122):
        t = (y - 58) / 63.0
        spread = int(round(t * 8.0))
        x0 = 15 - spread
        x1 = 64 + spread
        course = (y - 58) // 6
        cy = (y - 58) % 6
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 121:
                cv.px(x, y, c("stone", 0))
                continue
            if x <= x0 + 3:
                cv.px(x, y, c("stone", 3 if cy == 0 else (6 if x == x0 + 1 else 5)))
                continue
            if x >= x1 - 3:
                cv.px(x, y, c("stone", 0 if cy == 0 else (1 if x == x1 - 1 else 2)))
                continue

            joint = ((x + (5 if course % 2 else 0)) % 10) == 0
            hv = _hash2(x // 2, course, 71) % 7
            if y <= 61:
                col = c("stone", 0 if x > 42 else 1)
            elif cy == 0 or joint:
                col = c("stone", 1 if x > 44 else 2)
            elif cy == 1:
                col = c("stone", 5 if x < 36 else (4 if x < 54 else 3))
            else:
                idx = 4 if x < 34 else (3 if x < 52 else 2)
                if hv == 0 and idx < 5:
                    idx += 1
                elif hv == 6 and idx > 1:
                    idx -= 1
                col = c("stone", idx)
            cv.px(x, y, col)

    # Corbelled Granite Machicolations & Timber Brackets under Parapet (y=55..62)
    cv.bevel_box(10, 55, 69, 58, c("stone", 3), c("stone", 5), c("stone", 1), c("stone", 0))
    for bx in range(13, 66, 8):
        cv.bevel_box(bx, 58, bx + 3, 62, c("stone", 3), c("stone", 5), c("stone", 0), c("stone", 0))

    # Forged-iron structural X/S wall-anchors & frost ledges on battered granite shaft
    for ax, ay in ((15, 95), (62, 95), (17, 74), (60, 74)):
        cv.vline(ax, ay, ay + 4, c("steel", 1))
        cv.vline(ax + 1, ay + 1, ay + 3, c("steel", 5))
        cv.hline(ax - 1, ax + 2, ay + 2, c("steel", 3))
    cv.hline(14, 28, 92, c("coolwhite", 4))
    cv.hline(52, 65, 92, c("coolwhite", 3))

    # Mid-shaft Warm Arrow-Slit Lookout Windows & Carved Nordic Sun-Shield Boss
    for sx, sy in ((23, 68), (55, 68), (21, 82), (57, 82)):
        cv.rect(sx - 1, sy - 1, sx + 2, sy + 9, c("stone", 0))
        cv.vline(sx, sy, sy + 7, c("orange", 4))
        cv.vline(sx + 1, sy, sy + 7, c("orange", 2))
        cv.px(sx, sy + 2, c("yellow", 5))
        cv.hline(sx - 1, sx + 2, sy + 8, c("white", 5))

    # Geometric Forged-Iron & Silver Frost-Guard Shield Boss above Arch (cx=39.5, cy=83.5)
    cv.disc(39.5, 83.5, 5.2, 5.2, c("stone", 0))
    cv.disc(39.5, 83.5, 4.2, 4.2, c("steel", 4))
    cv.disc(39.5, 83.5, 2.8, 2.8, c("navy", 2))
    cv.hline(36, 43, 83, c("steel", 6))
    cv.vline(39, 80, 87, c("steel", 6))
    cv.disc(39.5, 83.5, 1.4, 1.4, c("orange", 5))

    # --- B. 3/4 Parapet Deck, Timbered Snow-Roofed Turret, Brazier & Horn (y=1..55) ---
    cv.bevel_box(8, 34, 71, 55, c("stone", 2), c("stone", 4), c("stone", 0), c("stone", 0))
    for y in range(36, 51):
        for x in range(10, 70):
            grid = ((x % 7) == 0) or ((y % 5) == 0)
            cv.px(x, y, c("stone", 2 if grid else (4 if x < 42 else 3)))
    cv.snow_mound(54.0, 49, 12.0, 3.0, sunlit_left=True)

    # Timbered Upper Watch-Turret Cabin on Left-Center Deck (x=13..46, y=27..49)
    cv.bevel_box(14, 28, 45, 48, c("wood", 3), c("wood", 5), c("darkwood", 1), c("darkwood", 0))
    for y in range(29, 48):
        for x in range(15, 45):
            plank = (y % 3) == 0
            cv.px(x, y, c("darkwood", 1 if plank else (3 if x < 31 else 2)))
    for tx in (15, 29, 43):
        cv.rect(tx, 29, tx + 1, 47, c("cha", 4 if tx < 35 else 3))
    cv.line(17, 46, 22, 36, c("cha", 4))
    cv.line(37, 36, 42, 46, c("cha", 3))
    cv.rect(23, 34, 36, 43, c("darkwood", 0))
    cv.rect(24, 35, 29, 42, c("orange", 4))
    cv.rect(31, 35, 35, 42, c("orange", 3))
    cv.px(25, 36, c("yellow", 5))
    cv.px(32, 36, c("orange", 5))
    cv.hline(23, 36, 43, c("white", 6))

    # Steep Snow-Blanketed 3/4 Pyramid Turret Roof (x=10..49, y=6..30)
    for y in range(7, 30):
        t = (y - 7) / 22.0
        hw = int(round(2 + t * 18.0))
        rx0 = 29 - hw
        rx1 = 30 + hw
        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1):
                cv.px(x, y, c("rooftile", 0))
            elif 23 <= y <= 27 and 33 <= x <= 42:
                # Crisp horizontal slate shingle courses on shaded slope
                row_sep = (y % 2) == 0
                joint_s = ((x + y) % 4) == 0
                cv.px(x, y, c("rooftile", 0 if row_sep else (1 if joint_s else 2)))
            elif x <= 29:
                cv.px(x, y, c("white", 6 if (y + x) % 5 != 0 else 5))
            elif x <= 37:
                cv.px(x, y, c("white", 5 if (y % 4) < 2 else 4))
            else:
                cv.px(x, y, c("coolwhite", 4 if y < 18 else 3))
    cv.hline(32, 43, 22, c("white", 5))
    cv.hline(10, 49, 29, c("white", 6))
    cv.hline(10, 49, 30, c("coolwhite", 3))
    cv.icicles(12, 47, 30, seed=61, max_len=4)
    # Forged-iron spear & crimson pennant weather-vane finial (x=29..35, y=1..7)
    cv.vline(29, 1, 7, c("steel", 5))
    cv.vline(30, 2, 7, c("steel", 2))
    cv.hline(30, 35, 3, c("red", 4))
    cv.hline(30, 34, 4, c("red", 3))
    cv.hline(30, 35, 2, c("red", 1))
    cv.px(29, 1, c("steel", 6))

    # Blazing Forged-Iron Signal Brazier on Right Parapet Deck (x=50..68, y=10..47)
    cv.line(54, 35, 51, 46, c("steel", 2))
    cv.line(55, 35, 52, 46, c("steel", 4))
    cv.vline(59, 35, 47, c("steel", 5))
    cv.vline(60, 35, 47, c("steel", 1))
    cv.line(64, 35, 67, 46, c("steel", 2))
    cv.line(63, 35, 66, 46, c("steel", 1))
    cv.bevel_box(51, 28, 67, 35, c("orange", 3), c("steel", 5), c("steel", 0), c("steel", 0))
    for rx_b in (53, 56, 59, 62, 65):
        cv.vline(rx_b, 28, 35, c("steel", 1 if rx_b > 59 else 3))
    cv.hline(50, 68, 28, c("steel", 5))
    cv.hline(52, 66, 35, c("steel", 2))

    # Multi-Tongue Roaring Signal Beacon Flames (x=51..67, y=12..28)
    flame_rows = [
        "........R........",
        ".......ROR.......",
        "...R...ROOR..R...",
        "..ROR.ROOYORROR..",
        "..ROORROYYYYOOR..",
        ".RROOOYYYYYYOOOR.",
        ".ROOOOYYYYYYOOOR.",
        ".ROOOYYYYYYYYOOR.",
        "..ROOOOYYYYOOOOR.",
        "..RROOOOOOOOOORR.",
    ]
    cv.stamp(
        51,
        18,
        flame_rows,
        {
            "R": c("red", 2),
            "O": c("orange", 4),
            "Y": c("yellow", 5),
        },
    )
    cv.px(59, 16, c("red", 3))
    cv.px(59, 17, c("orange", 5))
    cv.px(55, 15, c("orange", 4))
    cv.px(63, 14, c("red", 3))

    # Front Crenellated Granite Merlons with Snow Caps (y=46..55)
    for mx0 in (8, 22, 36, 50, 63):
        mx1 = min(71, mx0 + 8)
        cv.bevel_box(mx0, 46, mx1, 55, c("stone", 3), c("stone", 5), c("stone", 1), c("stone", 0))
        cv.snow_mound((mx0 + mx1) / 2.0, 46, 4.4, 2.5, sunlit_left=(mx0 < 40))

    # Mounted Bronze & Carved Horn Frost-Guard Signal Horn (Gjallarhorn) in Dark Outline
    horn_rows = [
        "............DDDDD",
        "..........DDBBYYD",
        ".DDDD....DCCWWYYD",
        ".DWWDDDDDCWWWWBBD",
        "..DWWWWWWWWWBBDD.",
        "...DDGGGGGGGDD...",
    ]
    cv.stamp(
        39,
        40,
        horn_rows,
        {
            "D": c("darkwood", 0),
            "W": c("white", 6),
            "C": c("cha", 6),
            "B": c("orange", 3),
            "Y": c("yellow", 5),
            "G": c("orange", 4),
        },
    )
    cv.vline(43, 46, 51, c("darkwood", 0))
    cv.vline(44, 46, 51, c("cha", 5))
    cv.vline(50, 46, 51, c("darkwood", 0))
    cv.vline(51, 46, 51, c("cha", 4))

    # --- C. South Arched Oak Fortress Door, Torch Sconces & Snowdrifts (y=94..126) ---
    for y in range(94, 122):
        for x in range(25, 55):
            dx = (x - 39.5) / 14.5
            dy = (y - 105.0) / 11.0
            if y < 105 and (dx * dx + dy * dy > 1.0):
                continue
            if y < 105 and (dx * dx + dy * dy > 0.62):
                v_joint = (int(round(math.atan2(dy, dx) * 9.0)) % 2) == 0
                cv.px(x, y, c("stone", 5 if (v_joint and x < 42) else (4 if v_joint else 2)))
            elif x in (25, 26, 53, 54):
                cv.px(x, y, c("stone", 4 if x < 30 else 1))
            elif x in (27, 52):
                cv.px(x, y, c("darkwood", 0))
            else:
                plank = ((x - 28) % 4) == 0
                if x in (39, 40):
                    col = c("darkwood", 0) if x == 39 else c("cha", 5)
                elif plank:
                    col = c("darkwood", 1)
                else:
                    col = c("cha", 4 if x < 40 else 3)
                cv.px(x, y, col)

    for hy in (107, 116):
        cv.rect(28, hy, 38, hy + 1, c("steel", 3))
        cv.hline(28, 38, hy, c("steel", 5))
        cv.rect(41, hy, 51, hy + 1, c("steel", 2))
        cv.hline(41, 51, hy, c("steel", 4))
    for sx_d in (31, 35, 44, 48):
        cv.px(sx_d, 102, c("steel", 5))
        cv.px(sx_d, 112, c("steel", 5))
    cv.rect(36, 111, 37, 113, c("orange", 5))
    cv.rect(42, 111, 43, 113, c("orange", 4))

    for tx in (19, 59):
        cv.vline(tx, 105, 110, c("steel", 2))
        cv.hline(tx - 1, tx + 1, 105, c("steel", 4))
        cv.rect(tx - 1, 102, tx + 1, 104, c("orange", 4))
        cv.px(tx, 101, c("red", 4))
        cv.px(tx, 103, c("yellow", 5))

    cv.bevel_box(23, 120, 56, 123, c("stone", 4), c("white", 5), c("stone", 1), c("stone", 0))
    cv.bevel_box(21, 123, 58, 126, c("stone", 3), c("stone", 5), c("stone", 0), c("stone", 0))
    # Stacked beacon pitch-wood bundle beside tower base (x=59..68, y=114..121)
    for lx, ly in ((60, 118), (64, 118), (62, 115)):
        cv.rect(lx, ly, lx + 3, ly + 2, c("darkwood", 0))
        cv.px(lx + 1, ly + 1, c("cha", 6))
        cv.px(lx + 2, ly + 1, c("cha", 4))
    cv.snow_mound(63.5, 115, 4.2, 2.0, sunlit_left=False)
    cv.snow_mound(13.5, 123, 9.5, 4.5, sunlit_left=True)
    cv.snow_mound(66.5, 123, 9.5, 4.5, sunlit_left=False)
    cv.icicles(11, 24, 58, seed=83, max_len=4)
    cv.icicles(56, 68, 58, seed=89, max_len=4)

    return cv


# ==============================================================================
# Strict Programmatic Validation & Batch Runner
# ==============================================================================
SPRITE_BUILDERS = [
    ("sn-f18-bld-icebreaker-wharf-house.png", (112, 96), build_icebreaker_wharf_house),
    ("sn-f18-bld-snow-onsen-bathhouse.png", (112, 96), build_snow_onsen_bathhouse),
    ("sn-f18-bld-fur-apothecary-shop.png", (96, 96), build_fur_apothecary_shop),
    ("sn-f18-bld-aurora-watchtower.png", (80, 128), build_aurora_watchtower),
]


def verify_sprite(img: Image.Image, expected_size: tuple[int, int], pal: PaletteBank) -> dict[str, int]:
    if img.size != expected_size:
        raise ValueError(f"Size mismatch: got {img.size}, expected {expected_size}")
    px = img.load()
    w, h = img.size
    pv = 0
    av = 0
    pure_black = 0
    opaque = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                av += 1
            if a == 255:
                opaque += 1
                if (r, g, b) == (0, 0, 0):
                    pure_black += 1
                if (r, g, b) not in pal.allowed_rgb:
                    pv += 1
    return {
        "w": w,
        "h": h,
        "opaque": opaque,
        "pv": pv,
        "av": av,
        "pure_black": pure_black,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate F33 Snow-North Hero Buildings B")
    parser.add_argument(
        "--palette",
        type=Path,
        default=Path("harness/object-gen-v2/palettes/snow-north.json"),
        help="Path to locked snow-north.json palette",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        required=True,
        help="Directory to write verified 1x PNGs",
    )
    parser.add_argument(
        "--preview-dir",
        type=Path,
        default=None,
        help="Optional directory to write 4x NEAREST preview PNGs",
    )
    args = parser.parse_args()

    pal = PaletteBank(args.palette)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    if args.preview_dir is not None:
        args.preview_dir.mkdir(parents=True, exist_ok=True)

    summary = []
    for fname, expected_sz, fn in SPRITE_BUILDERS:
        canvas = fn(pal)
        stats = verify_sprite(canvas.img, expected_sz, pal)
        if stats["pv"] != 0 or stats["av"] != 0 or stats["pure_black"] != 0:
            raise RuntimeError(f"Validation failed for {fname}: {stats}")
        out_path = args.out_dir / fname
        canvas.save(out_path)
        if args.preview_dir is not None:
            up = canvas.img.resize((expected_sz[0] * 4, expected_sz[1] * 4), Image.Resampling.NEAREST)
            up.save(args.preview_dir / fname, format="PNG")
        summary.append({"file": fname, **stats})

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
