#!/usr/bin/env python3
"""
object-gen-v2 Gold Standard Worker F11 — Sky-Island Seamless Indoor Walls & Sanctum Interiors A
Produces ONLY these 6 strict 3/4 top-down pixel-art sprites locked 100% to
harness/object-gen-v2/palettes/sky-island.json (pv=0, av=0, #000000=0, zero text):

  1. si-f18-in-wall-sanctum-marble.png  (64x48, 4x3, structure) — Celeste Marble Sanctum Wall (mod-64 seamless, 100% opaque)
  2. si-f18-in-wall-airship-cabin.png   (64x48, 4x3, structure) — Airship Teak & Riveted-Brass Bulkhead Wall (mod-64 seamless, 100% opaque)
  3. si-f18-in-airship-helm-console.png (64x48, 4x3, furniture) — 3/4 Airship Bridge Helm Console
  4. si-f18-in-star-chart-table.png     (64x48, 4x3, furniture) — Grand Navigator's 3/4 Oak Star-Chart Table
  5. si-f18-in-sanctum-high-altar.png   (64x48, 4x3, furniture) — Draped Celeste-Silk & White-Marble Temple High Altar
  6. si-f18-in-aether-core-reactor.png  (48x64, 3x4, furniture) — Shipboard Glass-Cylinder Aether Engine Core Reactor
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import tempfile
from pathlib import Path
from PIL import Image


RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(hex_code: str) -> RGBA:
    s = hex_code.strip().lstrip("#")
    r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
    if (r, g, b) == (0, 0, 0):
        raise ValueError("Pure black #000000 is strictly forbidden!")
    return (r, g, b, 255)


def load_sky_ramps(palette_path: Path) -> tuple[dict[str, list[RGBA]], set[tuple[int, int, int]]]:
    raw = json.loads(palette_path.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    allowed_rgb: set[tuple[int, int, int]] = set()
    for name, colors in raw["ramps"].items():
        rgba_list = [hex_to_rgba(c) for c in colors]
        ramps[name] = rgba_list
        for r, g, b, _ in rgba_list:
            allowed_rgb.add((r, g, b))

    # Semantic aliases mapped 100% to exact locked sky-island.json colors:
    ramps["brass"] = [
        ramps["cha"][1],
        ramps["orange"][1],
        ramps["orange"][2],
        ramps["orange"][3],
        ramps["orange"][4],
        ramps["orange"][5],
        ramps["yellow"][5],
    ]
    ramps["gold"] = [
        ramps["yellow"][0],
        ramps["yellow"][1],
        ramps["yellow"][2],
        ramps["yellow"][3],
        ramps["orange"][4],
        ramps["yellow"][4],
        ramps["yellow"][5],
    ]
    ramps["teak"] = [
        ramps["darkwood"][0],
        ramps["cha"][1],
        ramps["cha"][2],
        ramps["cha"][3],
        ramps["cha"][4],
        ramps["cha"][5],
        ramps["cha"][6],
        ramps["cha"][7],
    ]
    ramps["aether"] = [
        ramps["teal"][0],
        ramps["teal"][1],
        ramps["teal"][2],
        ramps["teal"][3],
        ramps["foliage"][5],
        ramps["teal"][5],
        ramps["white"][6],
    ]
    return ramps, allowed_rgb


class PixelCanvas:
    """Integer-coordinate RGBA pixel buffer locked strictly to sky-island.json tuples."""

    def __init__(
        self,
        width: int,
        height: int,
        ramps: dict[str, list[RGBA]],
        allowed_rgb: set[tuple[int, int, int]],
    ) -> None:
        self.w = width
        self.h = height
        self.R = ramps
        self.allowed_rgb = allowed_rgb
        self.buf: list[list[RGBA]] = [
            [TRANSPARENT for _ in range(width)] for _ in range(height)
        ]

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.R[ramp]
        clamped = max(0, min(len(arr) - 1, idx))
        return arr[clamped]

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def pget(self, x: int, y: int) -> RGBA:
        if self.in_bounds(x, y):
            return self.buf[y][x]
        return TRANSPARENT

    def pset(self, x: int, y: int, col: RGBA) -> None:
        if self.in_bounds(x, y):
            self.buf[y][x] = col

    def pset_w(self, x: int, y: int, col: RGBA) -> None:
        """Horizontal mod-W wrap-around pixel setter for seamless indoor walls."""
        if 0 <= y < self.h:
            self.buf[y][x % self.w] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if not (0 <= y < self.h):
            return
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        for x in range(max(0, xa), min(self.w - 1, xb) + 1):
            self.buf[y][x] = col

    def hline_w(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if not (0 <= y < self.h):
            return
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        for x in range(xa, xb + 1):
            self.buf[y][x % self.w] = col

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if not (0 <= x < self.w):
            return
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            self.buf[y][x] = col

    def vline_w(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        xw = x % self.w
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            self.buf[y][xw] = col

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        cx, cy = x0, y0
        while True:
            self.pset(cx, cy, col)
            if cx == x1 and cy == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                cx += sx
            if e2 <= dx:
                err += dx
                cy += sy

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            row = self.buf[y]
            for x in range(max(0, xa), min(self.w - 1, xb) + 1):
                row[x] = col

    def rect_w(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            row = self.buf[y]
            for x in range(xa, xb + 1):
                row[x % self.w] = col

    def rect_outline(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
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
        fill_col: RGBA,
        top_col: RGBA,
        left_col: RGBA,
        right_col: RGBA,
        bot_col: RGBA,
    ) -> None:
        self.rect(x0, y0, x1, y1, fill_col)
        self.hline(x0, x1 - 1, y0, top_col)
        self.vline(x0, y0, y1 - 1, left_col)
        self.vline(x1, y0 + 1, y1, right_col)
        self.hline(x0 + 1, x1, y1, bot_col)

    def bevel_box_w(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill_col: RGBA,
        top_col: RGBA,
        left_col: RGBA,
        right_col: RGBA,
        bot_col: RGBA,
    ) -> None:
        self.rect_w(x0, y0, x1, y1, fill_col)
        self.hline_w(x0, x1 - 1, y0, top_col)
        self.vline_w(x0, y0, y1 - 1, left_col)
        self.vline_w(x1, y0 + 1, y1, right_col)
        self.hline_w(x0 + 1, x1, y1, bot_col)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            dy = (y - cy) / max(0.001, ry)
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.001, rx)
                if dx * dx + dy * dy <= 1.0:
                    self.buf[y][x] = col

    def draw_glyph_map(
        self, ox: int, oy: int, rows: list[str], legend: dict[str, RGBA], wrap_x: bool = False
    ) -> None:
        for dy, line_str in enumerate(rows):
            y = oy + dy
            if not (0 <= y < self.h):
                continue
            for dx, ch in enumerate(line_str):
                if ch == "." or ch == " ":
                    continue
                col = legend.get(ch)
                if col is not None:
                    if wrap_x:
                        self.pset_w(ox + dx, y, col)
                    else:
                        self.pset(ox + dx, y, col)

    def assert_locked_invariants(self, require_opaque: bool = False) -> None:
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.buf[y][x]
                if a == 0:
                    if require_opaque:
                        raise AssertionError(f"Opaque wall violation (transparent pixel) at ({x},{y})")
                    continue
                if a != 255:
                    raise AssertionError(f"Alpha violation at ({x},{y}): a={a}")
                if (r, g, b) == (0, 0, 0):
                    raise AssertionError(f"Pure black violation at ({x},{y})")
                if (r, g, b) not in self.allowed_rgb:
                    raise AssertionError(f"Palette violation at ({x},{y}): {(r, g, b)}")

    def to_image(self, require_opaque: bool = False) -> Image.Image:
        self.assert_locked_invariants(require_opaque=require_opaque)
        img = Image.new("RGBA", (self.w, self.h))
        flat: list[RGBA] = [px for row in self.buf for px in row]
        img.putdata(flat)
        return img

    def save(self, out_path: Path, also_x4: bool = False, require_opaque: bool = False) -> None:
        img = self.to_image(require_opaque=require_opaque)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(out_path, format="PNG")
        if also_x4:
            x4 = img.resize((self.w * 4, self.h * 4), resample=Image.Resampling.NEAREST)
            x4_path = out_path.with_name(out_path.stem + "-x4.png")
            x4.save(x4_path, format="PNG")


# =============================================================================
# 1. si-f18-in-wall-sanctum-marble.png (64x48, 4x3 — Celeste Marble Sanctum Wall)
#    Horizontally seamless mod 64 & 100% opaque structure wall:
#    - y=0..4: 3/4 top wall thickness cornice in celeste marble & gilt fillet
#    - Fluted Corinthian celeste-marble pilaster straddling seam x=60..63, 0..3
#    - Upper veined marble ashlar courses + twin cyan-aether crystal sconces
#    - Central arched azure stained-glass window (x=21..42, y=8..29)
#    - Projecting 3/4 gilded dado rail (y=30..32) & inlaid marble wainscot (y=33..47)
# =============================================================================
def build_wall_sanctum_marble(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 1A. 3/4 Top Wall-Thickness Celeste Marble Cornice (y=0..6, mod-64 seamless) ---
    cv.hline_w(0, 63, 0, c("stone", 1))
    cv.hline_w(0, 63, 1, c("coolwhite", 4))
    cv.hline_w(0, 63, 2, c("white", 5))
    cv.hline_w(0, 63, 3, c("white", 6))
    cv.hline_w(0, 63, 4, c("gold", 5))

    # 16px-periodic carved marble coping joints & gold inlay line on 3/4 top thickness
    for k in range(4):
        bx = k * 16
        cv.pset_w(bx, 1, c("coolwhite", 2))
        cv.pset_w(bx, 2, c("coolwhite", 3))
        cv.pset_w(bx, 3, c("coolwhite", 4))
        cv.hline_w(bx + 3, bx + 13, 2, c("gold", 4))
        cv.pset_w(bx + 6, 1, c("white", 6))
        cv.pset_w(bx + 7, 1, c("white", 6))
        cv.pset_w(bx + 11, 3, c("coolwhite", 4))
        cv.pset_w(bx + 12, 3, c("coolwhite", 4))

    # Pilaster abacus projection on 3/4 top cornice straddling x=60..63, 0..3
    for sx in (60, 61, 62, 63, 0, 1, 2, 3):
        cv.pset_w(sx, 0, c("stone", 0))
        cv.pset_w(sx, 1, c("white", 6))
        cv.pset_w(sx, 2, c("gold", 5))
        cv.pset_w(sx, 3, c("white", 6))
        cv.pset_w(sx, 4, c("gold", 6))
    cv.pset_w(60, 4, c("gold", 3))
    cv.pset_w(3, 4, c("gold", 3))

    # Classical carved dentil frieze & cornice throat (y=5..6, 4px periodic -> 16 dentils)
    cv.hline_w(0, 63, 5, c("coolwhite", 3))
    cv.hline_w(0, 63, 6, c("stone", 2))
    for x in range(0, 64, 4):
        cv.pset_w(x, 5, c("white", 6))
        cv.pset_w(x + 1, 5, c("coolwhite", 5))
        cv.pset_w(x + 2, 5, c("gold", 3))
        cv.pset_w(x, 6, c("coolwhite", 4))
        cv.pset_w(x + 1, 6, c("coolwhite", 2))

    # --- 1B. Upper Veined Celeste-Marble Ashlar Wall Field (y=7..29, mod-64 seamless) ---
    cv.rect_w(0, 7, 63, 29, c("white", 5))
    # Subtle celeste marble veins & ashlar stone courses (height 6px, staggered mod-16)
    vein_pat = [
        "5554556655545555",
        "5544566555455565",
        "5455555554555665",
        "5555655544556555",
        "6555665455565555",
        "3333333333333333",
    ]
    v_map = {
        "3": c("coolwhite", 3),
        "4": c("coolwhite", 4),
        "5": c("white", 5),
        "6": c("white", 6),
    }
    for y in range(7, 30):
        ry = (y - 7) % 6
        shift = 8 if (((y - 7) // 6) % 2 == 1) else 0
        prow = vein_pat[ry]
        for x in range(64):
            col = v_map[prow[(x + shift) % 16]]
            cv.pset_w(x, y, col)
            if ry != 5 and ((x + shift) % 16 == 0):
                cv.pset_w(x, y, c("coolwhite", 3))
    # Soft cornice soffit shadow at y=7 and pre-dado shadow at y=29
    cv.hline_w(0, 63, 7, c("coolwhite", 2))
    cv.hline_w(0, 63, 29, c("coolwhite", 3))

    # --- 1C. Fluted Celeste-Marble Pilaster Straddling Seam (x=60..63, 0..3, y=5..29) ---
    # Drop shadow cast onto adjacent wall bays at x=59 and x=4
    cv.vline_w(59, 7, 29, c("coolwhite", 2))
    cv.vline_w(4, 7, 29, c("stone", 3))

    # Gilded Corinthian/Ionic Pilaster Capital (y=5..9, x=60..63, 0..3)
    capital_rows = [
        "gGGGGGGg",
        "GWWWWWWG",
        "gGyyyyGg",
        "sGWWWWGs",
        ".gGGGGg.",
    ]
    cap_legend = {
        "g": c("gold", 3),
        "G": c("gold", 5),
        "y": c("gold", 6),
        "W": c("white", 6),
        "s": c("coolwhite", 3),
    }
    cv.draw_glyph_map(60, 5, capital_rows, cap_legend, wrap_x=True)

    # Fluted Marble Shaft (y=10..26, x=60..63, 0..3 -> 8px wide with 3 carved flutes)
    for y in range(10, 27):
        cv.pset_w(60, y, c("coolwhite", 3))
        cv.pset_w(61, y, c("white", 6))
        cv.pset_w(62, y, c("coolwhite", 2))  # left flute channel
        cv.pset_w(63, y, c("white", 6))      # sunlit spine left of seam
        cv.pset_w(0, y, c("white", 5))       # sunlit spine right of seam
        cv.pset_w(1, y, c("coolwhite", 2))   # right flute channel
        cv.pset_w(2, y, c("white", 5))
        cv.pset_w(3, y, c("stone", 3))
        if y in (10, 26):
            cv.pset_w(62, y, c("coolwhite", 4))
            cv.pset_w(1, y, c("coolwhite", 4))

    # Molded Gilded Attic Pilaster Base above Dado Rail (y=27..29, x=60..63, 0..3)
    cv.hline_w(60, 67, 27, c("gold", 4))
    cv.hline_w(60, 67, 28, c("white", 6))
    cv.hline_w(60, 67, 29, c("coolwhite", 3))
    cv.pset_w(60, 28, c("coolwhite", 4))
    cv.pset_w(3, 28, c("stone", 4))

    # --- 1D. Twin Gilded Cyan-Aether Sanctum Wall Sconces (cx=12 & cx=51, y=10..24) ---
    for scx in (12, 51):
        # Soft cyan-celeste radiance on marble around each aether crystal torch
        for gy in range(10, 22):
            for gx in range(scx - 5, scx + 6):
                dist = math.hypot(gx - scx, gy - 14)
                if dist <= 2.6:
                    cv.pset_w(gx, gy, c("white", 6))
                elif dist <= 4.3:
                    cv.pset_w(gx, gy, c("glass", 6) if ((gx + gy) % 2 == 0) else c("white", 6))
                elif dist <= 5.6 and 5 <= (gx % 64) <= 58:
                    if (gx + gy) % 2 == 0:
                        cv.pset_w(gx, gy, c("coolwhite", 5))

        # Gilded Winged Backplate & Bracket (scx-2..scx+2, y=16..23)
        cv.vline_w(scx, 16, 23, c("gold", 4))
        cv.hline_w(scx - 2, scx + 2, 18, c("gold", 5))
        cv.pset_w(scx - 2, 17, c("gold", 6))
        cv.pset_w(scx + 2, 17, c("gold", 3))
        cv.hline_w(scx - 1, scx + 1, 19, c("brass", 3))
        cv.pset_w(scx, 21, c("gold", 5))
        cv.pset_w(scx, 23, c("brass", 1))
        cv.pset_w(scx, 24, c("stone", 3))

        # Faceted Cyan Aether Crystal Torch Flame (scx-1..scx+1, y=11..17)
        cv.pset_w(scx, 11, c("aether", 5))
        cv.hline_w(scx - 1, scx + 1, 12, c("aether", 4))
        cv.pset_w(scx, 12, c("white", 6))
        cv.hline_w(scx - 1, scx + 1, 13, c("aether", 5))
        cv.pset_w(scx, 13, c("white", 6))
        cv.hline_w(scx - 1, scx + 1, 14, c("glass", 5))
        cv.pset_w(scx - 1, 14, c("aether", 5))
        cv.pset_w(scx, 14, c("white", 6))
        cv.hline_w(scx - 1, scx + 1, 15, c("aether", 3))
        cv.pset_w(scx, 15, c("aether", 5))
        cv.hline_w(scx - 1, scx + 1, 16, c("gold", 5))

    # --- 1E. Central Arched Azure Stained-Glass Sanctum Window (x=21..42, y=8..29) ---
    # Molded white-marble & gold pointed/round arch frame (22x22 px)
    win_rows = [
        ".......ssWWWWss.......",
        ".....ssWWGGGGWWss.....",
        "....sWWGGiiiiGGWWs....",
        "...sWGGii4554iiGGWs...",
        "..sWGii346WW643iiGWs..",
        ".sWGi2346WaaW6432iGWs.",
        ".sWGi345aWWWWa543iGWs.",
        "sWGii45aaWAAWaa54iiGWs",
        "sWGii56aaWAAWaa65iiGWs",
        "sWGi2iiiiiiiiiiii2iGWs",
        "sWGi234i45WW54i432iGWs",
        "sWGi345i56aa65i543iGWs",
        "sWGi346i5aAAa5i643iGWs",
        "sWGi235i45aa54i532iGWs",
        "sWGiiiiiiiiiiiiiiiiGWs",
        "sWGi124i346643i421iGWs",
        "sWGi235i45aa54i532iGWs",
        "sWGi234i345543i432iGWs",
        "sWGi123i234432i321iGWs",
        "sGGGGGGGGGGGGGGGGGGGGs",
        "WWWWWWWWWWWWWWWWWWWWWW",
        ".ssssssssssssssssssss.",
    ]
    win_legend = {
        "s": c("stone", 2),       # carved marble outer reveal contour
        "W": c("white", 6),       # sunlit carved celeste marble archivolt & sill
        "G": c("gold", 5),        # gilded inner window frame & tracery sill
        "i": c("ink", 1),         # dark stained-glass lead came mullions
        "1": c("navy", 2),        # deep celestial indigo glass
        "2": c("blue", 2),        # royal azure glass
        "3": c("blue", 3),        # mid celeste blue glass
        "4": c("blue", 4),        # sky azure glass
        "5": c("glass", 5),       # bright cerulean glass
        "6": c("glass", 6),       # pale sky-ice glass
        "a": c("aether", 4),      # luminous cyan-teal stained glass
        "A": c("aether", 5),      # radiant cyan sanctum starburst center
    }
    cv.draw_glyph_map(21, 8, win_rows, win_legend, wrap_x=True)
    # Gilded keystone crest at apex (x=31..32, y=8..9) & sunlit sill bevel
    cv.hline_w(31, 32, 8, c("gold", 6))
    cv.hline_w(31, 32, 9, c("gold", 4))
    cv.hline_w(22, 41, 28, c("white", 6))
    cv.pset_w(21, 28, c("coolwhite", 4))
    cv.pset_w(42, 28, c("stone", 3))

    # --- 1F. Projecting 3/4 Gilded Dado Rail (y=30..32, mod-64 seamless) ---
    cv.hline_w(0, 63, 30, c("gold", 6))      # sunlit 3/4 horizontal top gold ledge
    cv.hline_w(0, 63, 31, c("brass", 4))     # sculpted gilt dado frieze
    cv.hline_w(0, 63, 32, c("stone", 1))     # crisp overhang shadow beneath dado
    # Greek-key / bead gilt ornament along y=31 (4px repeat -> mod-64 seamless)
    for x in range(0, 64, 4):
        cv.pset_w(x, 30, c("white", 6))
        cv.pset_w(x, 31, c("gold", 5))
        cv.pset_w(x + 1, 31, c("gold", 6))
        cv.pset_w(x + 2, 31, c("brass", 3))
        cv.pset_w(x + 3, 31, c("brass", 2))
    # Pilaster dado projection block across x=60..63, 0..3
    for sx in (60, 61, 62, 63, 0, 1, 2, 3):
        cv.pset_w(sx, 30, c("white", 6) if sx in (61, 62, 63, 0) else c("gold", 5))
        cv.pset_w(sx, 31, c("gold", 5))

    # --- 1G. Celeste-Blue & White Marble Dado Wainscoting (y=33..43) + Baseboard (y=44..47) ---
    cv.rect_w(0, 33, 63, 43, c("coolwhite", 4))
    # Lower pilaster pedestal straddling x=60..63, 0..3
    cv.bevel_box_w(
        60, 33, 67, 43,
        c("white", 5), c("white", 6), c("white", 6), c("stone", 3), c("coolwhite", 3)
    )
    cv.bevel_box_w(
        62, 35, 65, 41,
        c("tile", 5), c("stone", 2), c("stone", 2), c("white", 6), c("white", 6)
    )

    # Three Recessed Celeste-Azure & Gilded Marble Dado Panels across x=5..58:
    #   Left (x=6..19), Center under window (x=22..41), Right (x=44..57)
    for px0, px1 in ((6, 19), (22, 41), (44, 57)):
        cv.bevel_box_w(
            px0, 34, px1, 42,
            c("coolwhite", 3), c("stone", 2), c("stone", 2), c("white", 6), c("white", 6)
        )
        cv.rect_outline(px0 + 1, 35, px1 - 1, 41, c("gold", 4))
        cv.rect_w(px0 + 2, 36, px1 - 2, 40, c("tile", 5))
        cv.hline_w(px0 + 2, px1 - 2, 36, c("tile", 4))
        cv.hline_w(px0 + 2, px1 - 2, 40, c("tile", 6))
        # Central gilded celeste diamond lozenge inside each dado panel
        midx = (px0 + px1) // 2
        cv.hline_w(midx - 1, midx + 1, 38, c("gold", 6))
        cv.pset_w(midx, 37, c("gold", 5))
        cv.pset_w(midx, 39, c("gold", 4))
        cv.pset_w(midx, 38, c("aether", 5))

    # Molded Celeste-Marble & Gilt Baseboard Plinth (y=44..47, mod-64 seamless)
    cv.hline_w(0, 63, 44, c("white", 6))
    cv.hline_w(0, 63, 45, c("gold", 4))
    cv.hline_w(0, 63, 46, c("coolwhite", 2))
    cv.hline_w(0, 63, 47, c("stone", 0))
    for k in range(4):
        jx = k * 16 + 8
        cv.pset_w(jx, 44, c("coolwhite", 4))
        cv.pset_w(jx, 46, c("stone", 2))

    cv.assert_locked_invariants(require_opaque=True)
    return cv


# =============================================================================
# 2. si-f18-in-wall-airship-cabin.png (64x48, 4x3 — Airship Teak & Riveted-Brass Bulkhead Wall)
#    Horizontally seamless mod 64 & 100% opaque structure wall:
#    - y=0..4: 3/4 top bulkhead thickness deckhead beam & riveted brass crown flange
#    - Seamless riveted steel-and-brass bulkhead rib straddling x=61..63, 0..2
#    - Continuous copper pressure pipe (y=8..10) with pressure gauge & valve wheel
#    - Central riveted-brass porthole (cx=32, cy=19) revealing bright sky & clouds
#    - Brass dado belt & 16px-periodic fielded teak cabin wainscoting (y=29..47)
# =============================================================================
def build_wall_airship_cabin(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 2A. 3/4 Top Bulkhead Deckhead Thickness & Riveted Brass Crown (y=0..6, mod-64 seamless) ---
    cv.hline_w(0, 63, 0, c("steel", 0))
    cv.hline_w(0, 63, 1, c("teak", 3))
    cv.hline_w(0, 63, 2, c("teak", 4))
    cv.hline_w(0, 63, 3, c("teak", 5))
    cv.hline_w(0, 63, 4, c("brass", 5))

    # 16px-periodic riveted steel deck-beam tie plates across y=1..3 + brass rivets along y=4
    for k in range(4):
        bx = k * 16
        cv.rect_w(bx - 1, 1, bx + 1, 3, c("steel", 3))
        cv.pset_w(bx - 1, 1, c("steel", 5))
        cv.pset_w(bx + 1, 3, c("steel", 1))
        cv.pset_w(bx + 6, 2, c("teak", 6))
        cv.pset_w(bx + 7, 2, c("teak", 6))
        cv.pset_w(bx + 11, 1, c("teak", 2))
    for rx in range(2, 64, 4):
        cv.pset_w(rx, 4, c("brass", 6))
        cv.pset_w(rx + 1, 4, c("brass", 3))

    # Riveted-Brass Under-Cornice Angle Iron & Shadow Band (y=5..6)
    cv.hline_w(0, 63, 5, c("brass", 3))
    cv.hline_w(0, 63, 6, c("teak", 1))
    for rx in range(0, 64, 8):
        cv.pset_w(rx, 5, c("brass", 5))
        cv.pset_w(rx + 1, 6, c("steel", 1))

    # --- 2B. Varnished Airship Teak Horizontal Tongue-and-Groove Upper Bulkhead (y=7..28) ---
    for y in range(7, 29):
        plank_row = (y - 7) % 4
        if plank_row == 0:
            base_col = c("teak", 5)
        elif plank_row == 1:
            base_col = c("teak", 4)
        elif plank_row == 2:
            base_col = c("teak", 3)
        else:
            base_col = c("teak", 1)  # crisp tongue-and-groove shadow seam
        cv.hline_w(0, 63, y, base_col)
        if plank_row in (1, 2):
            shift = ((y - 7) // 4) * 11
            for x in range(64):
                h = (x + shift) % 16
                if h in (3, 4, 5) and plank_row == 1:
                    cv.pset_w(x, y, c("teak", 5))
                elif h == 11 and plank_row == 2:
                    cv.pset_w(x, y, c("teak", 2))
                elif h == 0:
                    cv.pset_w(x, y, c("teak", 2))  # staggered plank butt joint

    # --- 2C. Seamless Riveted Steel-and-Brass Hull Rib Straddling x=61..63, 0..2 (y=1..46) ---
    cv.vline_w(60, 7, 28, c("teak", 1))
    cv.vline_w(3, 7, 28, c("teak", 1))
    for y in range(1, 47):
        cv.pset_w(61, y, c("steel", 2))
        cv.pset_w(62, y, c("steel", 4))
        cv.pset_w(63, y, c("steel", 5))
        cv.pset_w(0, y, c("steel", 3))
        cv.pset_w(1, y, c("steel", 2))
        cv.pset_w(2, y, c("steel", 0))
        if (y % 4) == 2 and 6 <= y <= 43:
            cv.pset_w(62, y, c("brass", 5))  # port rivet column
            cv.pset_w(1, y, c("brass", 4))   # starboard rivet column
    # Top gusset plate on hull rib (y=4..7)
    cv.rect_w(60, 4, 67, 6, c("brass", 4))
    cv.hline_w(60, 67, 4, c("brass", 6))
    cv.hline_w(60, 67, 6, c("brass", 2))

    # --- 2D. Seamless Copper/Brass Pressure Pipe (y=8..11), Gauge Dial & Valve Wheel ---
    # Continuous horizontal pressure conduit wrapping 0..63 across bulkhead!
    cv.hline_w(0, 63, 8, c("brass", 5))      # sunlit top highlight of cylindrical pipe
    cv.hline_w(0, 63, 9, c("brass", 3))      # mid burnished copper-brass body
    cv.hline_w(0, 63, 10, c("brass", 1))     # underside pipe shadow
    cv.hline_w(0, 63, 11, c("teak", 0))      # cast drop shadow on teak wall
    # Bolted brass pipe union collars at x=61..63, 0..2, x=20..21, x=43..44
    for fx in (61, 0, 20, 43):
        cv.vline_w(fx, 7, 11, c("brass", 5))
        cv.vline_w(fx + 1, 7, 11, c("brass", 2))

    # Left Bay Instrument: Brass Pressure Gauge & Red Shutoff Handwheel (x=8..17, y=11..24)
    cv.vline_w(12, 10, 14, c("brass", 4))    # vertical branch tee down from pipe
    cv.vline_w(13, 10, 14, c("brass", 2))
    # Round Brass Pressure Manometer Dial (x=9..15, y=14..20)
    gauge_rows = [
        "..bBBBb..",
        ".bBWWWBb.",
        "bBWWRWWBb",
        "bBWWiWWBb",
        "bBWWWWWBb",
        ".bBWWWBb.",
        "..bbbbb..",
    ]
    g_legend = {
        "b": c("brass", 1),
        "B": c("brass", 5),
        "W": c("cream", 6),
        "R": c("red", 4),        # crimson pressure needle!
        "i": c("ink", 0),        # center pivot pin
    }
    cv.draw_glyph_map(8, 14, gauge_rows, g_legend, wrap_x=True)
    # Red Cast-Iron Shutoff Valve Wheel at x=16..19, y=12..15
    cv.rect_w(16, 12, 18, 14, c("red", 3))
    cv.pset_w(16, 12, c("red", 5))
    cv.pset_w(17, 13, c("brass", 5))
    cv.pset_w(18, 14, c("red", 1))

    # Right Bay Fixture: Caged Cyan-Aether Cabin Bulkhead Lantern (x=49..55, y=12..23)
    cv.vline_w(52, 10, 13, c("brass", 3))    # conduit feed from overhead pipe
    lantern_rows = [
        "..bBBb..",
        ".bGGGGb.",
        "bGaWWaGb",
        "bGaWWaGb",
        "bGiiiiGb",
        "bGaWWaGb",
        ".bGGGGb.",
        "..bbbb..",
    ]
    l_legend = {
        "b": c("brass", 1),
        "B": c("brass", 5),
        "G": c("brass", 4),
        "i": c("steel", 2),      # protective brass/iron cage bar
        "a": c("aether", 4),
        "W": c("white", 6),
    }
    cv.draw_glyph_map(48, 13, lantern_rows, l_legend, wrap_x=True)

    # --- 2E. Central Riveted-Brass Porthole Showing Bright Sky & Clouds (x=22..41, y=11..28) ---
    # Cast drop shadow beneath circular brass bezel
    for y in range(12, 29):
        for x in range(22, 42):
            dist = math.hypot(x - 31.5, y - 19.5)
            if 8.2 < dist <= 9.3 and (x >= 31 or y >= 20):
                cv.pset_w(x, y, c("teak", 0))

    # Porthole Outer Bezel, Inner Brass Throat, and Bright Sky/Cumulus Cloud View!
    for y in range(11, 29):
        for x in range(22, 42):
            dx = x - 31.5
            dy = y - 19.5
            dist = math.hypot(dx, dy)
            if dist <= 5.8:
                # Bright Sky & Drifting White Cumulus Clouds inside porthole!
                if y <= 16:
                    sky_col = c("blue", 3) if y <= 14 else c("blue", 4)
                elif y <= 19:
                    sky_col = c("blue", 5)
                else:
                    sky_col = c("glass", 6)
                cv.pset_w(x, y, sky_col)
            elif dist <= 6.8:
                # 3/4 Recessed inner brass porthole barrel (dark top-left shadow, lit bottom-right!)
                cv.pset_w(x, y, c("brass", 1) if (dx + dy < 0) else c("brass", 4))
            elif dist <= 8.5:
                # Heavy cast-brass outer ring bezel (sunlit top-left, shaded bottom-right)
                if dx + dy < -3.0:
                    cv.pset_w(x, y, c("brass", 6))
                elif dx + dy < 2.5:
                    cv.pset_w(x, y, c("brass", 4))
                elif dx + dy < 6.5:
                    cv.pset_w(x, y, c("brass", 2))
                else:
                    cv.pset_w(x, y, c("brass", 0))

    # Sculpted Fluffy White Cumulus Cloud Bank + Specular Glass Glint inside Porthole (r <= 5.6)
    cloud_rows = [
        "....WWw.....",
        "..wWWWWww...",
        ".WWWWWWWWw..",
        "wWWWWWWcccw.",
        "cccccccccc..",
    ]
    cl_legend = {
        "W": c("white", 6),
        "w": c("white", 5),
        "c": c("coolwhite", 4),
    }
    for cy_off, crow in enumerate(cloud_rows):
        yy = 19 + cy_off
        for cx_off, ch in enumerate(crow):
            xx = 26 + cx_off
            if ch in cl_legend and math.hypot(xx - 31.5, yy - 19.5) <= 5.7:
                cv.pset_w(xx, yy, cl_legend[ch])
    # Crisp diagonal glass reflection streak in upper-left sky quadrant
    cv.line(28, 16, 30, 14, c("white", 6))
    cv.pset_w(28, 17, c("glass", 6))

    # 8 Rivet Bolts around Brass Porthole Ring + Hinged Dog-Latch at Right (x=40..41, y=19..20)
    for bx, by in ((31, 12), (32, 27), (24, 19), (39, 19), (26, 14), (37, 14), (26, 25), (37, 25)):
        cv.pset_w(bx, by, c("brass", 6) if by <= 19 else c("brass", 4))
    cv.rect_w(39, 19, 41, 20, c("brass", 5))
    cv.pset_w(41, 20, c("brass", 2))

    # --- 2F. Projecting 3/4 Brass-Trimmed Dado Belt (y=29..31) & Teak Wainscoting (y=32..43) ---
    cv.hline_w(0, 63, 29, c("brass", 5))
    cv.hline_w(0, 63, 30, c("teak", 5))
    cv.hline_w(0, 63, 31, c("teak", 0))
    for rx in range(3, 64, 8):
        cv.pset_w(rx, 29, c("brass", 6))

    # Fielded Teak Cabin Wainscot Bays: Left (x=4..19), Center (x=21..42), Right (x=44..59)
    cv.rect_w(3, 32, 60, 43, c("teak", 3))
    for wx0, wx1 in ((5, 18), (21, 42), (45, 58)):
        cv.bevel_box_w(
            wx0, 33, wx1, 42,
            c("teak", 2), c("teak", 0), c("teak", 0), c("teak", 5), c("teak", 5)
        )
        cv.bevel_box_w(
            wx0 + 2, 35, wx1 - 2, 40,
            c("teak", 4), c("teak", 6), c("teak", 5), c("teak", 2), c("teak", 2)
        )
        # Brass L-corner brackets on each fielded cabin panel!
        for cx_b, cy_b in ((wx0 + 1, 34), (wx1 - 1, 34), (wx0 + 1, 41), (wx1 - 1, 41)):
            cv.pset_w(cx_b, cy_b, c("brass", 5))
        # Warm burled teak grain streaks
        cv.hline_w(wx0 + 4, wx1 - 5, 37, c("teak", 5))
        cv.hline_w(wx0 + 5, wx1 - 4, 39, c("teak", 3))

    # --- 2G. Riveted Steel-and-Brass Deck Kickplate Baseboard (y=44..47, mod-64 seamless) ---
    cv.hline_w(0, 63, 44, c("brass", 4))
    cv.hline_w(0, 63, 45, c("steel", 3))
    cv.hline_w(0, 63, 46, c("steel", 1))
    cv.hline_w(0, 63, 47, c("steel", 0))
    for rx in range(2, 64, 6):
        cv.pset_w(rx, 45, c("steel", 5))

    cv.assert_locked_invariants(require_opaque=True)
    return cv


# =============================================================================
# 3. si-f18-in-airship-helm-console.png (64x48, 4x3 — 3/4 Airship Bridge Helm)
#    Furniture centerpiece for skyship bridge:
#    - Raised 3/4 beveled teak & riveted-brass bridge helm dais (x=4..59, y=27..45)
#    - Left mahogany & brass engine telegraph / 3-lever throttle quadrant (x=7..20, y=15..38)
#    - Center 8-spoked mahogany steering wheel & brass gear pedestal (cx=31, y=2..41)
#    - Right glowing cyan aether-compass binnacle with Kelvin spheres (x=42..57, y=11..38)
# =============================================================================
def build_airship_helm_console(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 3A. Grounded 3/4 Bridge Helm Dais Platform & Brass Deck Grating (x=4..59, y=27..46) ---
    # Soft bottom-right bridge deck contact shadow (y=46, x=5..60)
    cv.hline(5, 59, 46, c("ink", 0))
    cv.vline(60, 30, 45, c("ink", 0))

    # Outer 3/4 Horizontal Teak & Brass Platform Top Plane (x=4..59, y=27..41 = 15px 3/4 top!)
    cv.bevel_box(
        4, 27, 59, 41,
        c("teak", 4), c("teak", 6), c("teak", 5), c("teak", 2), c("teak", 2)
    )
    cv.rect_outline(4, 27, 59, 41, c("teak", 0))
    cv.hline(5, 58, 28, c("teak", 6))
    cv.vline(5, 28, 40, c("teak", 5))

    # Inlaid Non-Slip Slotted Brass Helmsman Grating Mat across Dais Top (x=8..55, y=29..39)
    cv.bevel_box(
        8, 29, 55, 39,
        c("teak", 3), c("brass", 2), c("brass", 2), c("brass", 5), c("brass", 5)
    )
    for gy in range(30, 39, 2):
        cv.hline(9, 54, gy, c("teak", 2))
    for gx in range(10, 54, 3):
        cv.vline(gx, 30, 38, c("brass", 3))
        cv.pset(gx, 30, c("brass", 4))

    # Front Stepped Bulkhead Dais Riser & Riveted Brass Kickplate (x=4..59, y=42..45)
    cv.hline(5, 58, 42, c("brass", 5))       # gleaming brass bullnose step edge!
    cv.hline(5, 58, 43, c("teak", 3))
    cv.hline(5, 58, 44, c("teak", 1))
    cv.hline(5, 58, 45, c("teak", 0))
    cv.vline(4, 42, 45, c("teak", 0))
    cv.vline(59, 42, 45, c("teak", 0))
    # Riveted brass corner bumper plates & center step tread
    for bx0 in (5, 25, 54):
        w_plate = 13 if bx0 == 25 else 4
        cv.rect(bx0, 42, bx0 + w_plate, 44, c("brass", 4))
        cv.hline(bx0, bx0 + w_plate, 42, c("brass", 6))
        cv.hline(bx0, bx0 + w_plate, 44, c("brass", 2))

    # --- 3B. Left Wing: 3/4 Brass Throttle Levers & Mahogany Quadrant Console (x=7..21, y=14..38) ---
    # Dais contact shadow around throttle cabinet
    cv.hline(7, 22, 39, c("teak", 0))
    cv.vline(22, 23, 38, c("teak", 0))

    # 3/4 Sloped Instrument Top Deck of Throttle Console (x=7..21, y=19..26)
    cv.bevel_box(
        7, 19, 21, 26,
        c("steel", 2), c("brass", 5), c("brass", 4), c("brass", 2), c("brass", 3)
    )
    cv.rect_outline(7, 19, 21, 26, c("teak", 0))
    # Three Slotted Brass Quadrant Tracks on Top Plane (x=10, 14, 18; y=20..25)
    for lx in (10, 14, 18):
        cv.vline(lx - 1, 20, 25, c("brass", 4))
        cv.vline(lx, 20, 25, c("ink", 0))    # dark lever slot
        cv.vline(lx + 1, 20, 25, c("brass", 2))

    # Three staggered Brass Throttle Levers with Crimson/Amber/Cyan Grip Knobs!
    lever_specs = [
        (10, 15, c("red", 4), c("red", 5)),          # Port Engine Full-Ahead (forward)
        (14, 14, c("red", 4), c("red", 5)),          # Main Lift Drive
        (18, 17, c("aether", 4), c("aether", 5)),    # Aether Trim Lever (mid-aft)
    ]
    for lx, top_ly, knob_mid, knob_hi in lever_specs:
        cv.vline(lx, top_ly + 2, 23, c("brass", 5))
        cv.vline(lx + 1, top_ly + 2, 23, c("brass", 2))
        # Cylindrical T-grip handle at top of lever
        cv.rect(lx - 1, top_ly, lx + 1, top_ly + 1, knob_mid)
        cv.pset(lx - 1, top_ly, knob_hi)
        cv.pset(lx, top_ly, c("white", 6))

    # Mahogany Front Cabinet Face of Throttle Console (x=7..21, y=27..38)
    cv.bevel_box(
        8, 27, 20, 37,
        c("teak", 3), c("teak", 5), c("teak", 4), c("teak", 1), c("teak", 1)
    )
    cv.vline(7, 27, 38, c("teak", 0))
    cv.vline(21, 27, 38, c("teak", 0))
    cv.hline(7, 21, 38, c("teak", 0))
    # Twin Round Brass RPM / Altitude Gauges inset on front face (x=9..13 & x=15..19, y=29..33)
    for gx0 in (9, 15):
        cv.bevel_box(gx0, 29, gx0 + 4, 33, c("cream", 5), c("brass", 5), c("brass", 4), c("brass", 1), c("brass", 2))
        cv.pset(gx0 + 2, 31, c("ink", 0))
        cv.pset(gx0 + 3, 30, c("red", 4))
    # Brass nameplate bar below gauges (zero text — pure 2px metallic bevel!)
    cv.hline(10, 18, 35, c("brass", 5))
    cv.hline(10, 18, 36, c("brass", 2))

    # --- 3C. Center Pedestal & Spoked Mahogany Ship's Steering Wheel (cx=31, y=2..41) ---
    # Dais contact shadow around central helm pedestal
    cv.hline(25, 38, 41, c("teak", 0))

    # Heavy Mahogany & Brass Gear Housing Pedestal (x=26..36, y=21..40)
    cv.bevel_box(
        26, 22, 36, 39,
        c("teak", 3), c("teak", 5), c("teak", 5), c("teak", 1), c("teak", 1)
    )
    cv.rect_outline(26, 22, 36, 40, c("teak", 0))
    # Bolted Brass Deck Collar at Base of Pedestal (x=25..37, y=38..40)
    cv.rect(25, 38, 37, 40, c("brass", 4))
    cv.hline(25, 37, 38, c("brass", 6))
    cv.hline(25, 37, 40, c("teak", 0))
    for bx in (26, 29, 33, 36):
        cv.pset(bx, 39, c("brass", 6))
    # Recessed Brass Bevel-Gear Inspection Window on Pedestal Front (x=28..34, y=28..35)
    cv.bevel_box(28, 28, 34, 35, c("ink", 1), c("brass", 4), c("brass", 4), c("brass", 2), c("brass", 2))
    cv.hline(29, 33, 31, c("brass", 5))
    cv.vline(31, 29, 34, c("brass", 4))
    cv.pset(31, 31, c("aether", 5))          # glowing cyan rudder-center jewel indicator!

    # 3/4 Rear Brass Axle Barrel behind Steering Wheel (x=28..34, y=13..22)
    cv.bevel_box(28, 13, 34, 21, c("brass", 3), c("brass", 6), c("brass", 5), c("brass", 1), c("brass", 1))

    # Magnificent 8-Spoked Mahogany Ship's Steering Wheel (cx=31, cy=14, rx=10.5, ry=9.5)
    # 1) Draw 8 turned spokes + outer grip handles radiating from (31, 14)
    spoke_angles = [0, 45, 90, 135, 180, 225, 270, 315]
    for deg in spoke_angles:
        rad = math.radians(deg)
        ux = math.cos(rad)
        uy = math.sin(rad) * 0.90  # slight 3/4 vertical foreshortening
        # Inner brass-and-mahogany spoke (r = 2..8)
        sx0, sy0 = int(round(31 + ux * 2.0)), int(round(14 + uy * 2.0))
        sx1, sy1 = int(round(31 + ux * 8.2)), int(round(14 + uy * 8.2))
        cv.line(sx0, sy0, sx1, sy1, c("teak", 5) if uy <= 0 else c("teak", 4))
        # Outer turned mahogany grip handle projecting past rim (r = 10.2..12.6)
        hx0, hy0 = int(round(31 + ux * 10.2)), int(round(14 + uy * 10.2))
        hx1, hy1 = int(round(31 + ux * 12.5)), int(round(14 + uy * 12.5))
        cv.line(hx0, hy0, hx1, hy1, c("teak", 0))
        cv.pset(hx0, hy0, c("brass", 5))     # brass ferrule collar at rim
        cv.pset(hx1, hy1, c("teak", 6) if uy <= 0 else c("teak", 4))
        # King-spoke brass cap on top-dead-center handle (deg == 270 -> straight up!)
        if deg == 270:
            cv.pset(hx1, hy1, c("brass", 6))
            cv.pset(hx1, hy1 + 1, c("brass", 5))

    # 2) Thick 3/4 Double-Beveled Mahogany Wheel Rim (elliptical ring r_norm = 7.4..10.1)
    for y in range(3, 26):
        for x in range(19, 44):
            dx = (x - 31.0) / 10.0
            dy = (y - 14.0) / 9.0
            rn = math.hypot(dx, dy)
            if 0.73 <= rn <= 1.02:
                if rn <= 0.78 or rn >= 0.97:
                    cv.pset(x, y, c("teak", 0))  # soft mahogany[0] contour
                elif (dx + dy) < -0.35:
                    cv.pset(x, y, c("teak", 6))  # sunlit top-left mahogany rim
                elif (dx + dy) < 0.45:
                    cv.pset(x, y, c("teak", 5))
                else:
                    cv.pset(x, y, c("teak", 3))
            elif 0.85 <= rn <= 0.90:
                pass
    # Inlaid Brass Strengthening Ring along Wheel Face
    for deg in range(0, 360, 12):
        rad = math.radians(deg)
        bx = int(round(31.0 + math.cos(rad) * 8.7))
        by = int(round(14.0 + math.sin(rad) * 7.8))
        cv.pset(bx, by, c("brass", 5) if by <= 14 else c("brass", 3))

    # 3) Gleaming Central Brass Wheel Hub Boss (x=29..33, y=12..16)
    cv.bevel_box(29, 12, 33, 16, c("brass", 4), c("brass", 6), c("brass", 5), c("brass", 1), c("brass", 2))
    cv.pset(31, 14, c("white", 6))

    # --- 3D. Right Wing: Glowing Cyan Aether-Compass Binnacle & Kelvin Balls (x=41..58, y=10..39) ---
    # Dais contact shadow around binnacle pedestal (strictly on dais y=28..38!)
    cv.hline(42, 56, 39, c("teak", 0))
    cv.vline(55, 28, 38, c("teak", 0))

    # Octagonal Mahogany & Brass Binnacle Stand (x=44..54, y=22..38)
    cv.bevel_box(
        44, 22, 54, 37,
        c("teak", 4), c("teak", 6), c("teak", 5), c("teak", 2), c("teak", 1)
    )
    cv.rect_outline(44, 22, 54, 38, c("teak", 0))
    # Brass Decorative Bands & Recessed Mahogany Flutes on Binnacle Column
    cv.hline(44, 54, 23, c("brass", 5))
    cv.hline(44, 54, 24, c("brass", 3))
    cv.hline(43, 55, 36, c("brass", 5))
    cv.hline(43, 55, 37, c("brass", 2))
    cv.hline(43, 55, 38, c("teak", 0))
    for fx in (46, 49, 52):
        cv.vline(fx, 26, 34, c("teak", 2))
        cv.pset(fx - 1, 26, c("teak", 5))

    # Twin Magnetic Compensating Kelvin Spheres on Side Brass Arms!
    #   Port (left, x=41..43, y=17..20) = Crimson Iron Ball; Starboard (right, x=55..57, y=17..20) = Emerald-Teal Ball
    cv.hline(42, 44, 21, c("brass", 4))
    cv.hline(54, 56, 21, c("brass", 3))
    cv.rect(41, 18, 43, 20, c("red", 3))
    cv.pset(41, 18, c("red", 5))
    cv.pset(43, 20, c("red", 1))
    cv.rect(55, 18, 57, 20, c("foliage", 4))
    cv.pset(55, 18, c("foliage", 6))
    cv.pset(57, 20, c("foliage", 1))

    # Domed Brass Binnacle Hood & Glowing Cyan Aether-Compass Bowl (x=44..54, y=10..22)
    binnacle_rows = [
        "...bbBBBbb...",
        "..bBBBBBBBb..",
        ".bBGGGGGGGBb.",
        "bBGiiiaiiGGBb",
        "bBGiaaWaaGiBb",
        "bBGiAWYWAiiBb",
        "bBGiaaWaaGiBb",
        "bBGiiiaiiiGBb",
        ".bBGGGGGGGBb.",
        "..bBBBBBBBb..",
        "..bbbbbbbbb..",
    ]
    b_legend = {
        "b": c("brass", 1),
        "B": c("brass", 5),
        "G": c("brass", 6),
        "i": c("glass", 2),       # deep sapphire binnacle bowl interior
        "a": c("aether", 4),      # glowing cyan aether fluid ring
        "A": c("aether", 5),      # bright cyan cardinal points
        "W": c("white", 6),       # incandescent cyan-white core
        "Y": c("gold", 6),        # golden north-seeking compass needle!
    }
    cv.draw_glyph_map(43, 11, binnacle_rows, b_legend)
    # Specular brass dome highlight at top-left of binnacle hood
    cv.pset(47, 12, c("white", 6))
    cv.pset(48, 12, c("brass", 6))

    return cv


# =============================================================================
# 4. si-f18-in-star-chart-table.png (64x48, 4x3 — Grand Navigator's 3/4 Oak Table)
#    Furniture centerpiece for skyship chartroom / observatory:
#    - Deep 3/4 beveled golden-oak tabletop (x=4..59, y=11..29) with brass corners
#    - Unrolled azure celestial star chart (x=14..45, y=12..27) with gold astrolabe
#      orbits, cyan/white constellations, compass star & parchment scroll curls
#    - Brass sextant (left), navigator's brass dividers & inkwell/quill
#    - Crystal celestial globe in brass armillary gimbal rising at back-right (x=46..57, y=4..23)
#    - Carved map-drawer front apron, turned oak legs & rolled-chart lower stretcher
# =============================================================================
def build_star_chart_table(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 4A. Ground Contact Shadow, Central Trestle & Turned Oak Legs (y=30..46) ---
    # Grounded contact shadows beneath left leg, central trestle pedestal, and right leg
    cv.hline(4, 10, 46, c("ink", 0))
    cv.hline(27, 36, 46, c("ink", 0))
    cv.hline(53, 59, 46, c("ink", 0))

    # Recessed Under-Table Shadow Cavity & H-Stretcher Shelf (x=9..54, y=37..42)
    cv.rect(9, 37, 54, 41, c("teak", 1))
    # Central Carved Oak Trestle Support Post anchoring stretcher to floor (x=28..35, y=37..45)
    cv.bevel_box(28, 37, 35, 45, c("teak", 3), c("teak", 5), c("teak", 5), c("teak", 1), c("teak", 0))
    cv.hline(27, 36, 44, c("brass", 4))
    cv.hline(27, 36, 45, c("teak", 0))
    # Horizontal Oak Stretcher Shelf carrying spare rolled star charts (x=9..54, y=40..42)
    cv.hline(9, 54, 40, c("teak", 5))
    cv.hline(9, 54, 41, c("teak", 3))
    cv.hline(9, 54, 42, c("teak", 0))
    # Spare Rolled Azure & Cream Star-Chart Tubes resting on lower shelf (x=15..39, y=38..40)
    for rx0, body_c, end_c in (
        (16, c("cream", 5), c("gold", 4)),
        (23, c("blue", 4), c("cream", 6)),
        (31, c("cream", 4), c("red", 3)),
    ):
        cv.hline(rx0, rx0 + 5, 38, body_c)
        cv.hline(rx0, rx0 + 5, 39, c("stone", 3))
        cv.pset(rx0 + 5, 38, end_c)
        cv.pset(rx0 + 2, 38, c("red", 4))     # crimson ribbon tie around map roll

    # Four Heavy Turned Golden-Oak Baluster Legs (Front-Left x=5..8, Front-Right x=55..58, y=31..45)
    for lx0 in (5, 55):
        cv.rect(lx0, 31, lx0 + 3, 45, c("teak", 3))
        cv.vline(lx0, 31, 44, c("teak", 0))
        cv.vline(lx0 + 1, 31, 44, c("teak", 5))
        cv.vline(lx0 + 2, 31, 44, c("teak", 4))
        cv.vline(lx0 + 3, 31, 45, c("teak", 0))
        # Turned baluster rings & brass foot ferrules (y=38, 43..44)
        cv.hline(lx0 + 1, lx0 + 2, 38, c("teak", 6))
        cv.hline(lx0 + 1, lx0 + 2, 39, c("teak", 1))
        cv.hline(lx0 + 1, lx0 + 2, 43, c("brass", 5))
        cv.hline(lx0 + 1, lx0 + 2, 44, c("brass", 3))
        cv.hline(lx0, lx0 + 3, 45, c("teak", 0))

    # --- 4B. Carved Oak Flat-File Map-Drawer Front Apron (x=9..54, y=31..37) ---
    cv.rect(9, 31, 54, 37, c("teak", 3))
    cv.hline(9, 54, 31, c("teak", 0))         # crisp tabletop overhang shadow
    cv.hline(9, 54, 37, c("teak", 0))
    # Left Drawer (x=10..20), Wide Center Chart Drawer (x=22..41), Right Drawer (x=43..53)
    for dx0, dx1 in ((10, 20), (22, 41), (43, 53)):
        cv.bevel_box(
            dx0, 32, dx1, 36,
            c("teak", 4), c("teak", 5), c("teak", 5), c("teak", 1), c("teak", 1)
        )
        mid_dx = (dx0 + dx1) // 2
        if dx1 - dx0 > 14:
            # Twin brass bail pulls on wide flat-file star-chart drawer!
            for px in (mid_dx - 5, mid_dx + 5):
                cv.hline(px - 1, px + 1, 34, c("brass", 5))
                cv.pset(px, 35, c("brass", 2))
            # Central brass card-frame escutcheon (zero text!)
            cv.rect(mid_dx - 1, 33, mid_dx + 1, 35, c("brass", 4))
            cv.pset(mid_dx, 34, c("cream", 5))
        else:
            cv.hline(mid_dx - 1, mid_dx + 1, 34, c("brass", 5))
            cv.pset(mid_dx, 35, c("brass", 2))

    # --- 4C. Broad 3/4 Golden-Oak Tabletop & Brass Corner Brackets (x=3..60, y=10..30) ---
    # Soft outer contour in teak[0]
    cv.rect_outline(3, 10, 60, 30, c("teak", 0))
    # 3/4 Horizontal Planked Oak Top Plane (x=4..59, y=11..28 = 18px deep!)
    cv.bevel_box(
        4, 11, 59, 28,
        c("earth", 3), c("teak", 7), c("teak", 6), c("teak", 3), c("teak", 5)
    )
    # Subtle horizontal oak board seams & warm wood grain across tabletop
    for py in (15, 20, 25):
        cv.hline(5, 58, py, c("earth", 2))
        cv.hline(5, 58, py + 1, c("earth", 4))
    for gx, gy in ((8, 13), (9, 13), (50, 24), (51, 24), (11, 27), (47, 26)):
        cv.pset(gx, gy, c("teak", 6))

    # Front Vertical Molded Oak Slab Edge (y=29..30)
    cv.hline(4, 59, 29, c("teak", 5))
    cv.hline(4, 59, 30, c("teak", 2))

    # Flush Riveted Brass Navigator Corner Braces at all 4 tabletop corners!
    for cx0, cy0 in ((4, 11), (56, 11), (4, 26), (56, 26)):
        cv.rect(cx0, cy0, cx0 + 3, cy0 + 2, c("brass", 4))
        cv.pset(cx0, cy0, c("brass", 6))
        cv.pset(cx0 + 3, cy0 + 2, c("brass", 2))

    # --- 4D. Unrolled Azure Celestial Star Chart on Center Tabletop (x=14..45, y=12..27) ---
    # Drop shadow of parchment scroll edges on oak tabletop
    cv.hline(15, 46, 28, c("teak", 2))
    cv.vline(46, 13, 27, c("teak", 2))

    # Cream Parchment Scroll Border & Left/Right Rolled Cylinders (x=14..45, y=12..27)
    cv.bevel_box(
        16, 12, 43, 27,
        c("cream", 5), c("white", 6), c("cream", 6), c("cream", 3), c("cream", 4)
    )
    # Left & Right 3D Rolled Parchment Scroll Ends (x=14..16 and x=43..45)
    for sx0 in (14, 43):
        cv.vline(sx0, 12, 27, c("cream", 4))
        cv.vline(sx0 + 1, 12, 27, c("white", 6))
        cv.vline(sx0 + 2, 12, 27, c("cream", 3))
        # Spiral scroll end-cap shadow at bottom (y=26..27) & top (y=12)
        cv.pset(sx0 + 1, 12, c("gold", 3))
        cv.pset(sx0 + 1, 27, c("teak", 2))

    # Deep Celestial Indigo-Azure Star Map Field (x=18..41, y=13..26 = 24x14 px)
    chart_rows = [
        "112223334433322211122211",
        "1223gGGGGGGGGg322123W321",
        "223g2223333222g3223aWa21",
        "23g22W223322a22g3223a322",
        "2g223a32GG2aWa22g2122221",
        "3g23333GaaG3a332g311g211",
        "3G33WaaGWYWGaa33G31gGg11",
        "3G333a3GaaG33W33G321g211",
        "2g223322GG22a322g2222321",
        "23g2aW2233223a2g32234432",
        "223g222333322Wg32234aa42",
        "1223gGGGGGGGGg3221234321",
        "112223334433322211122211",
    ]
    ch_legend = {
        "1": c("navy", 1),
        "2": c("navy", 2),
        "3": c("blue", 2),
        "4": c("blue", 3),
        "g": c("gold", 4),        # golden astrolabe orbit & compass points
        "G": c("gold", 5),        # sunlit ecliptic ring
        "Y": c("gold", 6),        # central pole star / armillary cross
        "a": c("aether", 5),      # cyan constellation lines & nebulae
        "W": c("white", 6),       # first-magnitude navigation stars!
    }
    cv.draw_glyph_map(18, 13, chart_rows, ch_legend)

    # Small Brass Ingot Paperweights holding down top-left & bottom-left chart corners
    cv.rect(17, 13, 18, 14, c("brass", 5))
    cv.pset(17, 13, c("brass", 6))
    cv.rect(17, 25, 18, 26, c("brass", 5))

    # --- 4E. Navigator's Brass Sextant, Caliper Dividers & Aether Inkwell/Quill ---
    # 1) Gleaming Brass Sextant on Left Tabletop (x=6..12, y=19..25)
    sextant_rows = [
        "...iBi.",
        "..bBBb.",
        ".bB.Bb.",
        "bBBBBBb",
        "GGGGGGG",
        ".sbbbs.",
    ]
    sx_legend = {
        "i": c("steel", 1),       # sighting telescope eyepiece
        "b": c("brass", 3),
        "B": c("brass", 5),       # A-frame brass index arm
        "G": c("gold", 6),        # graduated silver-gold degree arc!
        "s": c("teak", 2),        # tabletop shadow under sextant arc
    }
    cv.draw_glyph_map(6, 19, sextant_rows, sx_legend)

    # 2) Glass Cyan-Inkwell & White Albatross Quill at Top-Left (x=7..12, y=11..16)
    cv.rect(7, 14, 9, 16, c("glass", 3))
    cv.pset(8, 14, c("aether", 5))
    cv.pset(8, 13, c("brass", 5))
    # Angled white feather quill rising from inkwell (x=9..12, y=10..14)
    cv.line(9, 14, 12, 11, c("white", 6))
    cv.line(10, 14, 12, 12, c("coolwhite", 4))

    # 3) Brass Navigator's Walking Dividers / Calipers resting on Chart Right Corner (x=37..42, y=21..26)
    cv.pset(40, 21, c("brass", 6))            # circular hinge head
    cv.line(40, 22, 38, 26, c("brass", 5))    # left divider leg
    cv.line(40, 22, 42, 25, c("brass", 4))    # right divider leg
    cv.pset(38, 26, c("steel", 5))            # steel needle point
    cv.pset(42, 26, c("steel", 5))

    # --- 4F. Crystal Celestial Globe in Brass Armillary Gimbal at Back-Right (x=46..57, y=4..23) ---
    # Tabletop contact shadow under brass tripod base (x=48..55, y=23)
    cv.hline(48, 55, 23, c("teak", 1))
    # Turned Brass Tripod Stand on Oak Tabletop (x=48..55, y=19..22)
    cv.hline(48, 55, 22, c("brass", 4))
    cv.hline(49, 54, 21, c("brass", 5))
    cv.vline(51, 18, 21, c("brass", 5))
    cv.vline(52, 18, 21, c("brass", 2))

    # Faceted Glowing Crystal Celestial Globe + Tilted Brass Meridian & Horizon Rings (x=46..57, y=4..18)
    globe_rows = [
        ".....bBBb...",
        "...bbiaaibb.",
        "..bi34aa43ib",
        ".bi34WWaa32b",
        "bG4aWWaa432b",
        "BGGGGGGGGGGB",
        "b234aaaa43GB",
        ".b234aa432b.",
        "..bi2332ib..",
        "...bbBBBBb..",
        ".....bbbb...",
    ]
    gl_legend = {
        "b": c("brass", 2),
        "B": c("brass", 5),
        "G": c("gold", 6),        # tilted brass equatorial horizon ring!
        "i": c("glass", 2),       # crystal sphere contour
        "2": c("blue", 3),        # deep azure celestial ocean
        "3": c("glass", 4),       # mid cerulean crystal
        "4": c("glass", 5),       # bright sky-crystal
        "a": c("aether", 5),      # glowing cyan star-leyline inside crystal!
        "W": c("white", 6),       # brilliant top-left crystal specular glint!
    }
    cv.draw_glyph_map(46, 8, globe_rows, gl_legend)
    # Finial spire atop brass meridian ring (x=51..52, y=6..7)
    cv.pset(51, 6, c("gold", 6))
    cv.pset(51, 7, c("brass", 5))

    return cv


# =============================================================================
# 5. si-f18-in-sanctum-high-altar.png (64x48, 4x3 — Celeste-Silk & Marble Temple Altar)
#    Sacred focal centerpiece for Sky-Island Sanctum:
#    - Stepped 3/4 white-marble sanctuary dais (x=3..60, y=35..45) & celeste carpet runner
#    - Sculpted white-marble high altar mensa (x=8..55, y=17..38) with fluted colonnettes
#    - Draped celeste-azure silk cloth & gold-fringed antependium with winged sun crest
#    - Winged golden chalice (center), twin tall gilded sanctum candlesticks (left & right)
#    - Levitating cyan-white octahedral aether prism & halo hovering above (y=1..13)
# =============================================================================
def build_sanctum_high_altar(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 5A. Stepped Two-Tier 3/4 Celeste White-Marble Dais & Carpet Runner (x=3..60, y=34..46) ---
    # Soft floor contact shadow beneath lower marble step (y=46)
    cv.hline(4, 59, 46, c("stone", 0))

    # Upper Dais Marble Platform Top (x=5..58, y=34..39) & Riser (y=40..41)
    cv.bevel_box(
        5, 34, 58, 39,
        c("white", 5), c("white", 6), c("white", 6), c("coolwhite", 3), c("coolwhite", 4)
    )
    cv.rect_outline(5, 34, 58, 41, c("stone", 1))
    cv.hline(6, 57, 40, c("gold", 4))         # gilded upper step trim
    cv.hline(6, 57, 41, c("coolwhite", 3))

    # Lower Projecting Marble Step Tread (x=3..60, y=42..43) & Front Riser (y=44..45)
    cv.rect_outline(3, 42, 60, 45, c("stone", 1))
    cv.hline(4, 59, 42, c("white", 6))        # sunlit 3/4 step tread!
    cv.hline(4, 59, 43, c("coolwhite", 4))
    cv.hline(4, 59, 44, c("gold", 4))         # gilded lower step trim
    cv.hline(4, 59, 45, c("coolwhite", 2))
    for jx in (12, 51):
        cv.vline(jx, 42, 45, c("coolwhite", 3))

    # Royal Celeste-Azure & Gold-Fringed Sanctum Runner Cascading Down Dais Steps (x=21..42, y=35..45)
    cv.rect(21, 35, 42, 45, c("blue", 3))
    cv.hline(22, 41, 39, c("blue", 4))        # sunlit upper step nose fold
    cv.hline(22, 41, 40, c("navy", 2))        # vertical step riser shadow
    cv.hline(22, 41, 41, c("navy", 1))
    cv.hline(22, 41, 42, c("blue", 5))        # sunlit lower step tread fold!
    cv.hline(22, 41, 43, c("blue", 3))
    cv.hline(22, 41, 44, c("navy", 2))
    # Embroidered gold side borders & bullion fringe along y=45
    cv.vline(21, 35, 45, c("gold", 5))
    cv.vline(42, 35, 45, c("gold", 4))
    for tx in range(21, 43):
        cv.pset(tx, 45, c("gold", 6) if (tx % 2 == 0) else c("brass", 3))

    # --- 5B. Carved White-Marble High Altar Mensa & Colonnette Base (x=8..55, y=17..38) ---
    # Dais contact shadow around altar plinth
    cv.hline(8, 56, 38, c("stone", 2))

    # Molded Marble & Gilt Altar Plinth Base (x=8..55, y=36..37)
    cv.hline(8, 55, 36, c("gold", 5))
    cv.hline(8, 55, 37, c("coolwhite", 3))
    cv.pset(8, 36, c("stone", 1))
    cv.pset(55, 36, c("stone", 1))

    # Front Sculpted Marble Altar Chest (x=9..54, y=27..35)
    cv.rect(9, 27, 54, 35, c("white", 5))
    cv.vline(9, 27, 35, c("stone", 1))
    cv.vline(54, 27, 35, c("stone", 1))
    cv.hline(10, 53, 27, c("coolwhite", 2))   # mensa slab overhang shadow!

    # Fluted Marble & Gold Corner Colonnettes (x=10..11 & x=52..53, y=28..35)
    for cx0 in (10, 52):
        cv.vline(cx0, 28, 35, c("white", 6))
        cv.vline(cx0 + 1, 28, 35, c("coolwhite", 3))
        cv.hline(cx0, cx0 + 1, 28, c("gold", 5))
        cv.hline(cx0, cx0 + 1, 35, c("gold", 4))

    # Recessed Celeste-Inlaid Arcade Niches on Left (x=13..18) & Right (x=45..50) Flanks
    for nx0 in (13, 45):
        cv.bevel_box(
            nx0, 28, nx0 + 5, 35,
            c("tile", 5), c("stone", 2), c("stone", 2), c("white", 6), c("white", 6)
        )
        cv.rect_outline(nx0 + 1, 29, nx0 + 4, 34, c("gold", 4))
        cv.vline(nx0 + 2, 30, 33, c("aether", 5))
        cv.vline(nx0 + 3, 30, 33, c("glass", 5))

    # Broad 3/4 Horizontal Polished White-Marble Mensa Top Slab (x=8..55, y=17..26 = 10px 3/4 top!)
    cv.rect_outline(8, 16, 55, 26, c("stone", 1))
    cv.bevel_box(
        9, 17, 54, 25,
        c("white", 6), c("white", 6), c("white", 6), c("coolwhite", 4), c("coolwhite", 4)
    )
    # Subtle celeste marble veins on exposed left & right mensa wings
    for vx, vy in ((11, 19), (12, 20), (16, 23), (48, 18), (49, 19), (51, 23)):
        cv.pset(vx, vy, c("coolwhite", 4))
    # Gilded & Molded Marble Mensa Front Lip (y=25..26)
    cv.hline(9, 54, 25, c("white", 6))
    cv.hline(9, 54, 26, c("gold", 5))

    # --- 5C. Draped Celeste-Azure Silk Cloth & Gold-Embroidered Antependium (x=19..44, y=16..36) ---
    # 3/4 Top Silk Runner across Center of Mensa (x=19..44, y=17..25)
    cv.rect(19, 17, 44, 25, c("blue", 4))
    # Luminous cyan-white reflection pool under the floating prism & chalice (x=25..38, y=17..21)
    cv.ellipse_fill(31.5, 19.0, 6.0, 2.2, c("blue", 5))
    cv.ellipse_fill(31.5, 19.0, 3.8, 1.4, c("glass", 6))
    cv.vline(19, 17, 25, c("gold", 5))
    cv.vline(44, 17, 25, c("gold", 4))

    # Front Hanging Celeste-Silk Antependium Frontal & Winged-Sun Gold Embroidery (x=19..44, y=26..36)
    cv.rect(19, 26, 44, 35, c("blue", 3))
    cv.hline(19, 44, 26, c("blue", 5))        # sunlit cloth fold over mensa edge!
    cv.hline(20, 43, 27, c("navy", 2))
    cv.vline(19, 26, 35, c("gold", 5))
    cv.vline(44, 26, 35, c("gold", 4))
    cv.hline(19, 44, 35, c("gold", 5))
    # Hanging gold bullion tassels along bottom hem y=36
    for tx in range(19, 45, 2):
        cv.pset(tx, 36, c("gold", 6))
        cv.pset(tx + 1, 36, c("brass", 2))

    # Sacred Embroidered Golden Sky-Wings & Cyan Sunburst Crest on Antependium (x=24..39, y=28..33)
    crest_rows = [
        "GGgg..gYYg..ggGG",
        ".GGGgGWWWWGgGGG.",
        "..gGGWaAAaWGGg..",
        "...gGGWWWWGGg...",
        ".....ggYYgg.....",
    ]
    cr_legend = {
        "g": c("brass", 3),
        "G": c("gold", 5),
        "Y": c("gold", 6),
        "W": c("white", 6),
        "a": c("aether", 4),
        "A": c("aether", 5),
    }
    cv.draw_glyph_map(24, 29, crest_rows, cr_legend)

    # --- 5D. Twin Tall Gilded Sanctum Candlesticks on Left & Right Mensa Wings (cx=14 & cx=49) ---
    for cx in (14, 49):
        # Soft shadow on white marble top (y=24)
        cv.hline(cx - 2, cx + 2, 24, c("coolwhite", 3))
        # Tripartite Gilded Base (y=21..23)
        cv.hline(cx - 2, cx + 2, 23, c("brass", 3))
        cv.hline(cx - 2, cx + 2, 22, c("gold", 5))
        cv.pset(cx, 21, c("gold", 6))
        # Fluted Gold Stem & Central Knop (y=15..20)
        cv.vline(cx, 15, 20, c("gold", 5))
        cv.hline(cx - 1, cx + 1, 18, c("gold", 4))
        cv.pset(cx - 1, 18, c("gold", 6))
        # Wide Gold Drip Saucer / Bobeche (y=14)
        cv.hline(cx - 2, cx + 2, 14, c("gold", 6))
        cv.pset(cx + 2, 14, c("brass", 3))
        # Pure Ivory Beeswax Altar Candle Taper with crisp shaded cylinder edge (y=10..13)
        cv.vline(cx - 1, 10, 13, c("white", 6))
        cv.vline(cx, 10, 13, c("cream", 5))
        cv.vline(cx + 1, 10, 13, c("coolwhite", 2))
        # Radiant Sanctum Candle Flame & Cyan-Gold Halo Spark (y=6..9)
        cv.pset(cx, 9, c("aether", 5))
        cv.hline(cx - 1, cx, 8, c("gold", 6))
        cv.pset(cx - 1, 8, c("white", 6))
        cv.pset(cx - 1, 7, c("brass", 5))
        cv.pset(cx - 1, 6, c("gold", 4))

    # --- 5E. Center Gilded Winged Chalice on Silk Altar Cloth (x=26..37, y=15..24) ---
    chalice_rows = [
        "Y..........Y",
        "GY..bbbb..YG",
        "gGYbWWWWbYGg",
        ".gGBaAAaBGg.",
        "..gBBBBBBg..",
        "....bGGb....",
        "....gYYg....",
        "...bGGGGb...",
        "..bBBBBBBb..",
    ]
    ch_map = {
        "Y": c("gold", 6),        # sunlit wingtips & knop jewel
        "G": c("gold", 5),        # sculpted golden angel wings
        "g": c("brass", 3),       # wing feather contour
        "B": c("brass", 5),       # burnished golden goblet cup & foot
        "b": c("brass", 2),
        "W": c("white", 6),       # gleaming rim highlight
        "a": c("aether", 4),
        "A": c("aether", 5),      # sacred glowing cyan ambrosia inside cup!
    }
    cv.draw_glyph_map(26, 15, chalice_rows, ch_map)

    # --- 5F. Floating Octahedral Cyan Aether Prism & Golden Halo (x=24..39, y=1..13) ---
    prism_rows = [
        ".......WW.......",
        "......Waa6......",
        " ..Y.WWaa64.Y.. ",
        ".Y..WWWaa543..Y.",
        "Y..WWWWAA5542..Y",
        "G..36aaAA5432..G",
        ".g..35aa5432..g.",
        " ..g.355432.g.. ",
        "......3432......",
        ".......22.......",
        ".......aa.......",
    ]
    pr_legend = {
        "W": c("white", 6),       # incandescent sunlit upper-left crystal facet
        "6": c("glass", 6),
        "a": c("aether", 5),      # radiant cyan crystal core
        "A": c("foliage", 6),     # brilliant emerald-cyan heart
        "5": c("aether", 4),
        "4": c("glass", 4),
        "3": c("blue", 3),        # refracted celeste lower-left facet
        "2": c("navy", 2),        # deep sapphire shadow facet (zero pure black!)
        "Y": c("gold", 6),        # floating golden celestial halo ring
        "G": c("gold", 5),
        "g": c("brass", 4),
    }
    cv.draw_glyph_map(24, 1, prism_rows, pr_legend)
    # Floating cyan levitation sparkles around prism
    for sx, sy in ((23, 3), (40, 3), (25, 11), (38, 11), (31, 13)):
        cv.pset(sx, sy, c("aether", 5))

    return cv


# =============================================================================
# 6. si-f18-in-aether-core-reactor.png (48x64, 3x4 — Shipboard Aether Core Reactor)
#    Vertical 3/4 skyship engine-room centerpiece (48x64 px):
#    - Top 3/4 turbine manifold dome (x=9..38, y=2..14) with cyan sight-lens,
#      brass relief valves & curved copper coolant return pipes
#    - Armored quartz-glass containment cylinder (x=12..35, y=13..47) pulsing with
#      a jagged levitating cyan aether crystal spire & plasma arcs
#    - Three 3/4 elliptical riveted-brass containment rings + side steel struts
#    - Heavy 3/4 octagonal steel/brass reactor base & sloped diagnostic console (y=46..62)
# =============================================================================
def build_aether_core_reactor(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(48, 64, ramps, allowed_rgb)
    c = cv.c

    # --- 6A. Heavy 3/4 Octagonal Reactor Pedestal, Anchor Feet & Diagnostic Console (y=46..62) ---
    # Ground contact shadow on engine-room deck (y=62, x=5..43)
    cv.hline(5, 43, 62, c("ink", 0))
    cv.hline(6, 42, 61, c("steel", 0))

    # Four Heavy Bolted Steel & Brass Deck Anchor Lugs (Left x=4..12, Right x=35..43, y=55..61)
    for ax0 in (4, 35):
        cv.bevel_box(
            ax0, 55, ax0 + 8, 60,
            c("steel", 2), c("steel", 4), c("steel", 4), c("steel", 0), c("steel", 0)
        )
        # Brass hazard bumper stripe & hex anchor bolts
        cv.hline(ax0 + 1, ax0 + 7, 58, c("brass", 5))
        cv.hline(ax0 + 1, ax0 + 7, 59, c("brass", 2))
        cv.pset(ax0 + 2, 56, c("steel", 6))
        cv.pset(ax0 + 6, 56, c("steel", 5))

    # Main 3/4 Stepped Reactor Base Collar & Octagonal Plinth (x=8..39, y=46..60)
    cv.bevel_box(
        8, 47, 39, 60,
        c("steel", 2), c("steel", 5), c("steel", 4), c("steel", 0), c("steel", 0)
    )
    cv.rect_outline(8, 47, 39, 60, c("steel", 0))
    # Upper 3/4 Elliptical Brass Cylinder-Seating Ring (x=10..37, y=45..49)
    cv.bevel_box(
        10, 45, 37, 49,
        c("brass", 4), c("brass", 6), c("brass", 5), c("brass", 1), c("brass", 1)
    )
    for rx in range(12, 36, 4):
        cv.pset(rx, 48, c("brass", 6))

    # Sloped 3/4 Front Engineering Diagnostic & Scram Panel (x=14..33, y=50..60)
    cv.bevel_box(
        14, 50, 33, 60,
        c("steel", 1), c("brass", 5), c("brass", 4), c("brass", 1), c("steel", 0)
    )
    # Glowing Cyan Aether Output Bargraph (x=16..22, y=52..57)
    cv.rect(16, 52, 22, 57, c("ink", 0))
    for by, bcol in ((56, c("aether", 3)), (55, c("aether", 4)), (54, c("aether", 5)), (53, c("white", 6))):
        cv.hline(17, 21, by, bcol)
    # Round Brass Pressure Dial (x=24..28, y=52..56) + Crimson Emergency Scram Button (x=30..31, y=53..55)
    cv.bevel_box(24, 52, 28, 56, c("cream", 5), c("brass", 5), c("brass", 4), c("brass", 2), c("brass", 2))
    cv.pset(26, 54, c("ink", 0))
    cv.pset(27, 53, c("red", 4))
    cv.rect(30, 53, 31, 55, c("red", 4))
    cv.pset(30, 53, c("red", 5))
    # Lower exhaust louver slots on pedestal skirt (y=58..59)
    for vx in range(16, 32, 3):
        cv.hline(vx, vx + 1, 58, c("aether", 3))

    # --- 6B. Twin External Vertical Steel Struts & Glowing Cyan Return Conduits (y=11..48) ---
    # Port Strut (x=6..10) & Starboard Strut (x=37..41) flanking the glass cylinder!
    for sx0, is_left in ((6, True), (37, False)):
        cv.rect(sx0, 12, sx0 + 4, 48, c("steel", 2))
        cv.vline(sx0, 12, 48, c("steel", 0))
        cv.vline(sx0 + 4, 12, 48, c("steel", 0))
        cv.vline(sx0 + 1, 12, 47, c("steel", 5) if is_left else c("steel", 3))
        # Glowing cyan capillary conduit inlaid down middle of each strut!
        cap_x = sx0 + 2
        cv.vline(cap_x, 14, 46, c("aether", 4))
        for py in range(16, 46, 6):
            cv.pset(cap_x, py, c("white", 6))
            cv.pset(cap_x, py + 1, c("aether", 5))
        # Brass strut clamp collars aligned with containment rings (y=16, 28, 40)
        for ry in (16, 28, 40):
            cv.rect(sx0, ry - 1, sx0 + 4, ry + 1, c("brass", 4))
            cv.hline(sx0, sx0 + 4, ry - 1, c("brass", 6))
            cv.hline(sx0, sx0 + 4, ry + 1, c("brass", 1))

    # --- 6C. Armored Quartz-Glass Cylinder & Pulsing Cyan Aether Crystal Core (x=12..35, y=13..46) ---
    # 1) Cylindrical Sapphire-Glass Chamber Interior with radial cyan energy falloff
    for y in range(13, 47):
        for x in range(12, 36):
            if x in (12, 35):
                cv.pset(x, y, c("glass", 0))  # dark sapphire glass outer contour
                continue
            dx_center = abs(x - 23.5)
            dy_center = abs(y - 29.5)
            core_dist = math.hypot(dx_center * 1.15, dy_center * 0.55)
            if core_dist <= 4.2:
                col = c("aether", 5)
            elif core_dist <= 7.2:
                col = c("aether", 4) if ((x + y) % 2 == 0) else c("glass", 5)
            elif core_dist <= 9.8:
                col = c("glass", 4) if x < 24 else c("aether", 2)
            else:
                col = c("glass", 3) if x < 20 else c("glass", 1)
            cv.pset(x, y, col)

    # 2) Jagged Suspended Cyan-White Aether Crystal Spire along Central Axis (x=18..29, y=16..43)
    crystal_rows = [
        ".....WW.....",
        "....Waa6....",
        "....WWa6....",
        "...WWWaa5...",
        "...WWWAA5...",
        "..WWWWAA54..",
        "..WWWWAAa4..",
        ".WWWWWAAA54.",
        ".WWWWWAAA54.",
        ".6WWWWAAA54.",
        ".6aWWWAAA53.",
        "..6aWWAA54..",
        "..6aaWAA54..",
        "...6aaAA4...",
        "...6aaA54...",
        "....6aa4....",
        "....6a54....",
        ".....64.....",
    ]
    cr_map = {
        "W": c("white", 6),       # blinding cyan-white sunlit crystal spine!
        "6": c("glass", 6),
        "a": c("aether", 5),
        "A": c("foliage", 6),     # electric emerald-cyan crystal facets
        "5": c("aether", 4),
        "4": c("aether", 3),
        "3": c("teal", 2),
    }
    cv.draw_glyph_map(18, 20, crystal_rows, cr_map)

    # Top & Bottom Magnetic Suspension Emitter Cones inside cylinder (y=14..18 & y=41..45)
    for ey, step in ((15, 1), (43, -1)):
        cv.hline(20, 27, ey, c("brass", 5))
        cv.hline(21, 26, ey + step, c("steel", 5))
        cv.hline(22, 25, ey + 2 * step, c("white", 6))

    # Crackling Cyan Plasma Filaments & Rising Aether Bubbles inside Glass Tube
    plasma_pts = [
        (16, 22), (17, 23), (18, 24),
        (31, 25), (30, 26), (29, 27),
        (16, 34), (17, 33), (18, 32),
        (31, 36), (30, 35), (29, 34),
        (17, 18), (30, 19), (17, 41), (30, 40),
    ]
    for px, py in plasma_pts:
        cv.pset(px, py, c("white", 6) if (px + py) % 2 == 0 else c("aether", 5))

    # 3) Crisp Curved Quartz-Glass Specular Reflection Ribbon (x=14..15 & x=33)
    cv.vline(14, 14, 45, c("white", 6))
    cv.vline(15, 15, 44, c("glass", 6))
    cv.vline(33, 15, 44, c("glass", 4))

    # --- 6D. Three 3/4 Elliptical Riveted-Brass Containment Rings Wrapping Cylinder ---
    # Each ring curves downward +2px across the front of the cylinder (true 3/4 cylinder wrap!)
    for ry_base in (15, 27, 39):
        for x in range(11, 37):
            # Parabolic 3/4 front drop: 0px at edges (x=11,36), +2px at center (x=23..24)
            norm = (x - 23.5) / 12.5
            drop = int(round((1.0 - norm * norm) * 2.0))
            yy = ry_base + drop
            cv.pset(x, yy - 1, c("brass", 0) if x > 32 else c("brass", 6))
            cv.pset(x, yy, c("brass", 5) if x < 28 else c("brass", 3))
            cv.pset(x, yy + 1, c("brass", 2) if x < 28 else c("brass", 1))
            # Rivet studs spaced around brass containment ring
            if x in (13, 18, 23, 28, 33):
                cv.pset(x, yy, c("white", 6) if x <= 23 else c("brass", 5))

    # --- 6E. Top 3/4 Turbine Manifold Dome, Sight-Lens & Copper Coolant Pipes (y=2..15) ---
    # Curved Copper Coolant Return Pipes arcing from Top Dome (y=5..7) out into Side Struts (x=8 & x=39)
    for sign, start_x, strut_x in ((-1, 13, 8), (1, 34, 39)):
        cv.hline(min(start_x, strut_x), max(start_x, strut_x), 6, c("brass", 5))
        cv.hline(min(start_x, strut_x), max(start_x, strut_x), 7, c("brass", 3))
        cv.vline(strut_x, 7, 12, c("brass", 5) if sign < 0 else c("brass", 4))
        cv.vline(strut_x + 1, 7, 12, c("brass", 2))

    # Upper 3/4 Octagonal Brass-and-Steel Manifold Cap (x=10..37, y=4..14)
    dome_rows = [
        "....bb..ssssss..bb....",
        "...bBBbsSSSSSSsbBBb...",
        "..sSSSSSSSSSSSSSSSSs..",
        ".sSSBBBBBBBBBBBBBBSSs.",
        "sSSBGGiiiiiiiiiBGGBSSs",
        "sSSBGiiaaWWWWaaiBGBSSs",
        "sSSBGiiaaWWWWaaiBGBSSs",
        ".sSSBBBBBBBBBBBBBBSSs.",
        ".bBBBBBBBBBBBBBBBBBBb.",
        "..bbbbbbbbbbbbbbbbbb..",
    ]
    dm_legend = {
        "s": c("steel", 0),
        "S": c("steel", 4),
        "b": c("brass", 1),
        "B": c("brass", 4),
        "G": c("brass", 6),
        "i": c("glass", 1),
        "a": c("aether", 5),      # glowing top 3/4 circular aether sight-glass!
        "W": c("white", 6),
    }
    cv.draw_glyph_map(13, 4, dome_rows, dm_legend)
    # Twin Brass Pressure-Relief Finial Valves atop Dome (x=16 & x=31, y=2..4)
    for vx in (16, 31):
        cv.pset(vx, 2, c("gold", 6))
        cv.hline(vx - 1, vx + 1, 3, c("brass", 5))
        cv.pset(vx + 1, 3, c("brass", 2))

    return cv


# =============================================================================
# CLI Entry Point — Stage, Verify (pv=0, av=0, #000000=0), and Emit PNGs
# =============================================================================
BUILDERS = [
    ("si-f18-in-wall-sanctum-marble.png", build_wall_sanctum_marble, True),
    ("si-f18-in-wall-airship-cabin.png", build_wall_airship_cabin, True),
    ("si-f18-in-airship-helm-console.png", build_airship_helm_console, False),
    ("si-f18-in-star-chart-table.png", build_star_chart_table, False),
    ("si-f18-in-sanctum-high-altar.png", build_sanctum_high_altar, False),
    ("si-f18-in-aether-core-reactor.png", build_aether_core_reactor, False),
]


def verify_png_against_palette(
    png_path: Path,
    allowed_rgb: set[tuple[int, int, int]],
    require_opaque: bool = False,
) -> dict[str, int]:
    with Image.open(png_path) as im:
        rgba = im.convert("RGBA")
        w, h = rgba.size
        pxs = list(rgba.get_flattened_data()) if hasattr(rgba, "get_flattened_data") else list(rgba.getdata())
    pv = 0
    av = 0
    pure_black = 0
    transparent = 0
    for r, g, b, a in pxs:
        if a == 0:
            transparent += 1
            continue
        if a != 255:
            av += 1
        if (r, g, b) == (0, 0, 0):
            pure_black += 1
        if (r, g, b) not in allowed_rgb:
            pv += 1
    if pv != 0 or av != 0 or pure_black != 0:
        raise AssertionError(
            f"{png_path.name}: pv={pv}, av={av}, pure_black={pure_black}"
        )
    if require_opaque and transparent != 0:
        raise AssertionError(
            f"{png_path.name}: expected 100% opaque wall, found {transparent} transparent px"
        )
    return {
        "w": w,
        "h": h,
        "pv": pv,
        "av": av,
        "pure_black": pure_black,
        "transparent": transparent,
    }


def main() -> int:
    repo_root = Path(__file__).resolve().parents[3]
    default_palette = repo_root / "harness" / "object-gen-v2" / "palettes" / "sky-island.json"
    default_pieces = repo_root / "tiledata" / "sky-island" / "ogv2-f180" / "pieces"

    ap = argparse.ArgumentParser(
        description="Generate F11 Sky-Island Seamless Indoor Walls & Sanctum Interiors A (6 Gold PNGs)"
    )
    ap.add_argument("--palette", type=Path, default=default_palette, help="Path to sky-island.json")
    ap.add_argument("--out-dir", type=Path, default=default_pieces, help="Final 1x PNG destination directory")
    ap.add_argument("--preview-dir", type=Path, default=None, help="Optional directory to write 4x nearest previews")
    args = ap.parse_args()

    ramps, allowed_rgb = load_sky_ramps(args.palette)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    if args.preview_dir is not None:
        args.preview_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_f11_sky_") as tmp:
        stage_dir = Path(tmp)
        for filename, builder_fn, req_opaque in BUILDERS:
            canvas = builder_fn(ramps, allowed_rgb)
            staged_png = stage_dir / filename
            canvas.save(staged_png, also_x4=(args.preview_dir is not None), require_opaque=req_opaque)
            stats = verify_png_against_palette(staged_png, allowed_rgb, require_opaque=req_opaque)
            dest_png = args.out_dir / filename
            shutil.copy2(staged_png, dest_png)
            if args.preview_dir is not None:
                staged_x4 = stage_dir / (staged_png.stem + "-x4.png")
                shutil.copy2(staged_x4, args.preview_dir / staged_x4.name)
            print(
                f"OK {filename}: {stats['w']}x{stats['h']} "
                f"pv={stats['pv']} av={stats['av']} #000000={stats['pure_black']} "
                f"transparent={stats['transparent']}"
            )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
