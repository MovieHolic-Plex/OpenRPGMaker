#!/usr/bin/env python3
"""
object-gen-v2 Gold Standard Wave 12 — Worker G25 (Occult-Zombie Interiors A)
=============================================================================
Generates ONLY the 6 assigned `occult-zombie` Haunted Hospital & Shaman Shrine
Gold Standard 1x pixel-art sprites anchored to:
  - `references/mc-c-campus-aid-counter.png`
  - `references/jp-bldg-c-teishoku.png`
locked strictly to `harness/object-gen-v2/palettes/occult-zombie.json`:

  1. oz-in-wall-hospital.png         (4x3 = 64x48px, seamless mod 64)
  2. oz-in-wall-shrine.png           (4x3 = 64x48px, seamless mod 64)
  3. oz-in-shaman-main-altar.png     (5x3 = 80x48px)
  4. oz-in-talisman-desk.png         (3x2 = 48x32px)
  5. oz-in-cursed-jar-cabinet.png    (3x3 = 48x48px)
  6. oz-in-operating-table-light.png (4x3 = 64x48px)

All 6 sprites enforce:
  - palette_violations == 0 against palettes/occult-zombie.json
  - alpha_violations == 0 (strictly binary alpha 0 or 255)
  - pure_black (#000000) == 0
  - Material-colored [0] ramp contours (darkwood[0], steel[0], kuro[0], teal[0], red[0])
  - Rich 3/4 top-down perspective (clear 3/4 top planes, zero crude black boxes)
  - Horizontal mod-64 seamless tiling + y=0..4 3/4 cornice + y=44..47 baseboard on walls
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from PIL import Image

RGBA = Tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata" / "occult-zombie" / "ogv2-w12" / "_stage_g25"


# ---------------------------------------------------------------------------
# Locked Palette Loader & Deterministic Micro-Grain Hash
# ---------------------------------------------------------------------------


def hex_to_rgba(hex_str: str) -> RGBA:
    s = hex_str.strip().lstrip("#")
    if len(s) != 6:
        raise ValueError(f"Invalid hex color: {hex_str}")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


class PaletteBank:
    """Strict locked palette accessor guaranteeing zero off-palette RGB tuples."""

    def __init__(self, palette_path: Path = DEFAULT_PALETTE_PATH) -> None:
        raw = json.loads(palette_path.read_text(encoding="utf-8"))
        self.ramps: Dict[str, List[RGBA]] = {}
        self.allowed_rgb: set[Tuple[int, int, int]] = set()
        for name, hex_list in raw["ramps"].items():
            cols = [hex_to_rgba(h) for h in hex_list]
            self.ramps[name] = cols
            for r, g, b, _ in cols:
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"Pure black #000000 found in ramp {name}")
                self.allowed_rgb.add((r, g, b))

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        clamped = max(0, min(len(arr) - 1, idx))
        return arr[clamped]


def dhash(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer hash in 0..255 for subtle plaster/wood/glaze grain."""
    v = (x * 374761393 + y * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


# ---------------------------------------------------------------------------
# Exact 1x Pixel Canvas with Optional Horizontal Mod-W Wrapping
# ---------------------------------------------------------------------------


class PixelCanvas:
    """Integer-coordinate RGBA buffer with binary alpha & palette validation."""

    def __init__(self, w: int, h: int, wrap_x: bool = False) -> None:
        self.w = w
        self.h = h
        self.wrap_x = wrap_x
        self.buf: List[List[RGBA]] = [[CLEAR for _ in range(w)] for _ in range(h)]

    def _norm_x(self, x: int) -> Optional[int]:
        if self.wrap_x:
            return x % self.w
        if 0 <= x < self.w:
            return x
        return None

    def px(self, x: int, y: int, color: RGBA) -> None:
        if not (0 <= y < self.h):
            return
        nx = self._norm_x(x)
        if nx is None:
            return
        if color[3] == 0:
            self.buf[y][nx] = CLEAR
        else:
            self.buf[y][nx] = (color[0], color[1], color[2], 255)

    def px_if_empty(self, x: int, y: int, color: RGBA) -> None:
        if not (0 <= y < self.h):
            return
        nx = self._norm_x(x)
        if nx is None:
            return
        if self.buf[y][nx][3] == 0:
            self.px(nx, y, color)

    def get(self, x: int, y: int) -> RGBA:
        if not (0 <= y < self.h):
            return CLEAR
        nx = self._norm_x(x)
        if nx is None:
            return CLEAR
        return self.buf[y][nx]

    def hline(self, x1: int, x2: int, y: int, color: RGBA) -> None:
        if x2 < x1:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, color)

    def vline(self, x: int, y1: int, y2: int, color: RGBA) -> None:
        if y2 < y1:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, color)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: RGBA, step_skip: int = 1) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        n = 0
        cx, cy = x0, y0
        while True:
            if step_skip <= 1 or (n % step_skip == 0):
                self.px(cx, cy, color)
            if cx == x1 and cy == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                cx += sx
            if e2 <= dx:
                err += dx
                cy += sy
            n += 1

    def rect(self, x1: int, y1: int, x2: int, y2: int, color: RGBA) -> None:
        if x2 < x1:
            x1, x2 = x2, x1
        if y2 < y1:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.px(x, y, color)

    def box3d(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        top_col: RGBA,
        left_col: RGBA,
        right_col: RGBA,
        bot_col: RGBA,
        fill_col: Optional[RGBA] = None,
    ) -> None:
        if fill_col is not None and (x2 - x1) >= 2 and (y2 - y1) >= 2:
            self.rect(x1 + 1, y1 + 1, x2 - 1, y2 - 1, fill_col)
        self.hline(x1, x2, y1, top_col)
        self.hline(x1, x2, y2, bot_col)
        self.vline(x1, y1 + 1, y2 - 1, left_col)
        self.vline(x2, y1 + 1, y2 - 1, right_col)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, color: RGBA) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                dy = (y - cy) / max(0.5, ry)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, color)

    def poly_fill(self, pts: Sequence[Tuple[float, float]], color: RGBA) -> None:
        if len(pts) < 3:
            return
        min_y = max(0, int(math.floor(min(p[1] for p in pts))))
        max_y = min(self.h - 1, int(math.ceil(max(p[1] for p in pts))))
        n = len(pts)
        for y in range(min_y, max_y + 1):
            yc = y + 0.5
            xs: List[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[k] - 0.5))
                xb = int(math.floor(xs[k + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, color)

    def stamp(self, x0: int, y0: int, rows: Sequence[str], cmap: Dict[str, RGBA]) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == "." or ch == " ":
                    continue
                if ch not in cmap:
                    raise KeyError(f"Unmapped glyph char {ch!r}")
                self.px(x0 + dx, y0 + dy, cmap[ch])

    def validate(self, pal: PaletteBank, check_full_wall: bool = False) -> None:
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.buf[y][x]
                if a not in (0, 255):
                    raise AssertionError(f"Alpha violation at ({x},{y}): a={a}")
                if a == 255:
                    if (r, g, b) == (0, 0, 0):
                        raise AssertionError(f"Pure black pixel at ({x},{y})")
                    if (r, g, b) not in pal.allowed_rgb:
                        raise AssertionError(f"Palette violation at ({x},{y}): {(r, g, b)}")
                elif check_full_wall:
                    raise AssertionError(f"Unexpected transparent hole in wall at ({x},{y})")

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h))
        flat: List[RGBA] = []
        for y in range(self.h):
            flat.extend(self.buf[y])
        img.putdata(flat)
        return img


# ---------------------------------------------------------------------------
# Reusable Korean Occult Micro-Motifs (Talismans, Brass Bells, Candles)
# ---------------------------------------------------------------------------


def draw_yellow_talisman(
    cv: PixelCanvas,
    pal: PaletteBank,
    x0: int,
    y0: int,
    w: int,
    h: int,
    peeled_br: bool = False,
) -> None:
    """Draws a crisp yellow mulberry talisman (`괴황지 부적`) with cinnabar sigils."""
    for dy in range(h):
        for dx in range(w):
            if peeled_br and dx == w - 1 and dy == h - 1:
                # Curled bottom-right corner reveals dark shadow underneath
                cv.px(x0 + dx, y0 + dy, pal.c("concrete", 2))
                continue
            if dy == 0 or dx == 0:
                col = pal.c("yellow", 5)
            elif dy == h - 1 or dx == w - 1:
                col = pal.c("yellow", 2 if (dy == h - 1 and dx == w - 1) else 3)
            else:
                col = pal.c("yellow", 4 if (dx + dy) % 3 != 0 else 5)
            cv.px(x0 + dx, y0 + dy, col)
    if peeled_br and w >= 3 and h >= 4:
        cv.px(x0 + w - 2, y0 + h - 1, pal.c("yellow", 5))
        cv.px(x0 + w - 1, y0 + h - 2, pal.c("yellow", 5))

    # Cinnabar red esoteric strokes (`경면주사 부적문`)
    mid_x = x0 + w // 2
    if h >= 5:
        # Top three-star / thunder header dot & horizontal bar
        cv.px(mid_x, y0 + 1, pal.c("red", 3))
        if w >= 5:
            cv.px(mid_x - 1, y0 + 2, pal.c("red", 2))
            cv.px(mid_x + 1, y0 + 2, pal.c("red", 2))
        # Central cinnabar spine with alternating talismanic cross-glyphs
        for sy in range(y0 + 2, y0 + h - 1):
            cv.px(mid_x, sy, pal.c("red", 2 if (sy - y0) % 2 == 0 else 3))
            if w >= 5 and (sy - y0) in (4, h - 3):
                cv.px(mid_x - 1, sy, pal.c("red", 3))
                cv.px(mid_x + 1, sy, pal.c("red", 3))


def draw_brass_bell(
    cv: PixelCanvas,
    pal: PaletteBank,
    cx: int,
    cy: int,
    with_tassel: bool = True,
) -> None:
    """Draws a gleaming round Korean shamanic brass bell (`무구 방울`) + crimson tassel."""
    # 3x3 round brass bell body centered at (cx, cy)
    cv.px(cx, cy - 1, pal.c("yellow", 5))
    cv.px(cx - 1, cy, pal.c("yellow", 5))
    cv.px(cx, cy, pal.c("white", 6))
    cv.px(cx + 1, cy, pal.c("yellow", 3))
    cv.px(cx - 1, cy + 1, pal.c("yellow", 4))
    cv.px(cx, cy + 1, pal.c("orange", 2))  # resonant sound slit at bottom
    cv.px(cx + 1, cy + 1, pal.c("yellow", 2))
    if with_tassel:
        cv.px(cx, cy + 2, pal.c("red", 4))
        cv.px(cx, cy + 3, pal.c("red", 3))


# ---------------------------------------------------------------------------
# SPRITE 1: oz-in-wall-hospital.png (4x3 = 64x48px, SEAMLESS MOD 64)
# ---------------------------------------------------------------------------


def build_wall_hospital(pal: PaletteBank) -> PixelCanvas:
    """
    Seamless 4x3 (64x48px) abandoned Korean hospital ward wall:
      - y=0..4: dark 3/4 top wall-thickness concrete/aluminum ceiling cornice
      - y=5..26: stained upper plaster (coolwhite/concrete) with damp leaks & cracks
      - Left: flickering green Korean emergency exit sign (`녹색 비상구` 유도등)
      - Center: cracked plaster sealed with yellow/cinnabar shamanic talismans
      - Right: cracked-glass quarantine ward notice & wall call-box
      - y=27..30: continuous brushed stainless hospital crash handrail (mod 64)
      - y=31..43: mint-green lower ceramic tile wainscot (teal/midori, 8x4 grid mod 64)
      - y=44..47: crisp hospital vinyl/slate coved baseboard (mod 64)
    """
    cv = PixelCanvas(64, 48, wrap_x=True)

    # --- 1. Crisp 3/4 Top Wall-Thickness Hospital Partition Cornice (y=0..4) ---
    for x in range(64):
        cv.px(x, 0, pal.c("kuro", 0))
        # 3/4 horizontal concrete/steel top wall-thickness slab (y=1..2), 16px joints
        joint = (x % 16) == 15
        bolt = (x % 16) in (4, 11)
        g1 = dhash(x % 16, 1, 101)
        g2 = dhash(x % 16, 2, 103)
        if joint:
            cv.px(x, 1, pal.c("concrete", 1))
            cv.px(x, 2, pal.c("concrete", 1))
        else:
            cv.px(x, 1, pal.c("concrete", 3 if g1 > 80 else 2))
            cv.px(x, 2, pal.c("steel", 4) if bolt else pal.c("concrete", 3 if g2 > 95 else 2))
        # Front-top sunlit aluminum/plaster cornice lip (y=3)
        damp_lip = 30 <= x <= 41
        cv.px(x, 3, pal.c("concrete", 4) if damp_lip else pal.c("coolwhite", 4 if not joint else 3))
        # Molded lower ceiling trim channel (y=4)
        cv.px(x, 4, pal.c("steel", 2 if (x % 8 != 7) else 1))

    # --- 2. Ceiling Conduit & Stained Upper Hospital Plaster (y=5..26, Mod-64 Seamless) ---
    for y in range(5, 27):
        for x in range(64):
            if y == 5:
                # Recessed ceiling cove shadow + continuous steel oxygen pipe clamps every 16px
                clamp = (x % 16) == 7
                cv.px(x, y, pal.c("steel", 4) if clamp else pal.c("coolwhite", 1))
                continue
            if y == 6:
                # Continuous horizontal hospital utility conduit along upper wall
                clamp = (x % 16) == 7
                cv.px(x, y, pal.c("steel", 2) if clamp else pal.c("steel", 3))
                continue

            # Base clinical coolwhite plaster with subtle vertical panel seam at x=31 only
            h = dhash(x % 32, y, 131)
            if x == 31:
                col = pal.c("coolwhite", 2 if y < 12 else 3)
            elif y == 7:
                col = pal.c("coolwhite", 2)
            else:
                if h < 45:
                    col = pal.c("coolwhite", 3)
                elif h < 195:
                    col = pal.c("coolwhite", 4)
                else:
                    col = pal.c("coolwhite", 5)
            cv.px(x, y, col)

    # Water-leak damp streaks trickling down from upper conduit (interior x ranges, seam-safe!)
    leak_columns = [
        (2, 7, 15, 2),
        (3, 7, 19, 1),
        (4, 7, 13, 2),
        (27, 7, 21, 2),
        (28, 7, 24, 1),
        (29, 7, 18, 2),
        (42, 7, 16, 2),
    ]
    for lx, ly0, ly1, shade in leak_columns:
        for ly in range(ly0, ly1 + 1):
            cv.px(lx, ly, pal.c("coolwhite", shade if ly < ly1 - 1 else shade + 1))

    # --- 3. Left Feature: Flickering Korean Emergency Exit Sign (`녹색 비상구`, x=5..24, y=7..20) ---
    # Dual steel suspension rods from conduit (x=8, x=21)
    cv.vline(8, 6, 8, pal.c("steel", 2))
    cv.vline(21, 6, 8, pal.c("steel", 2))

    # Soft eerie green luminescence cast onto surrounding plaster (x=4..25, y=9..20)
    cv.vline(4, 10, 18, pal.c("midori", 6))
    cv.vline(25, 10, 17, pal.c("coolwhite", 3))  # right side flickering dimmer
    cv.hline(6, 20, 20, pal.c("midori", 6))
    cv.hline(21, 24, 20, pal.c("coolwhite", 2))

    # Brushed aluminum housing (x=5..24, y=8..19) — soft steel[0..5] bevels, zero #000000!
    cv.hline(5, 24, 8, pal.c("steel", 5))    # 3/4 top housing surface
    cv.hline(5, 24, 9, pal.c("steel", 3))    # upper bezel rim
    cv.hline(5, 24, 19, pal.c("steel", 0))   # soft steel[0] bottom contour
    cv.vline(5, 9, 18, pal.c("steel", 4))    # sunlit left aluminum bezel
    cv.vline(24, 9, 18, pal.c("steel", 1))   # shaded right aluminum bezel

    # Backlit emerald acrylic sign face (x=6..23, y=10..18) with right-side flicker dropoff
    for sy in range(10, 19):
        for sx in range(6, 24):
            if sx >= 20 and sy >= 15:
                # Flickering burnt-cathode corner on lower-right of exit sign
                col = pal.c("midori", 2 if (sx + sy) % 2 == 0 else 3)
            elif sx >= 18:
                col = pal.c("green", 2 if sy in (10, 18) else 3)
            elif sy == 10:
                col = pal.c("green", 4)
            elif sy == 18:
                col = pal.c("teal", 2)
            else:
                col = pal.c("green", 3 if (sx + sy) % 4 != 0 else 4)
            cv.px(sx, sy, col)

    # Crisp Korean `비상구` running-person + open-door + arrow pictogram (x=7..22, y=11..17)
    exit_glyph = [
        ".WWWW....WW.....",  # y=11: open exit doorframe + runner head
        ".WggW...WWW..g..",  # y=12: lit doorway + runner torso/arms + arrow top
        ".WggW..W.WW.gWg.",  # y=13: runner striding toward door + arrow shaft
        ".WggW...WW..WWWW",  # y=14: runner waist + crisp right/left exit arrow
        ".WggW..W..W..Wg.",  # y=15: runner legs sprinting
        ".WWWW.W....W..g.",  # y=16: doorway threshold + rear foot
    ]
    cv.stamp(
        7,
        11,
        exit_glyph,
        {
            "W": pal.c("white", 6),
            "g": pal.c("green", 5),
        },
    )

    # --- 4. Center Feature: Structural Plaster Crack & Pasted Yellow Talismans (x=29..44, y=8..26) ---
    # Exposed dark concrete fissure behind peeling plaster (soft irregular fracture, NOT an ellipse!)
    crack_patch = [
        "....cc........",
        "...ccCCc......",
        "..cCCCCcc.....",
        ".cCCddCCCcc...",
        "cCCddddCCCCc..",
        ".cCCdddCCCc...",
        "..ccCCCCCc....",
        "....ccCCcc....",
    ]
    cv.stamp(
        30,
        11,
        crack_patch,
        {
            "c": pal.c("coolwhite", 2),
            "C": pal.c("concrete", 2),
            "d": pal.c("concrete", 0),
        },
    )
    # Hairline plaster fracture lines radiating diagonally
    cv.line(27, 8, 32, 12, pal.c("concrete", 1))
    cv.line(40, 17, 45, 23, pal.c("concrete", 1))
    cv.px(44, 21, pal.c("coolwhite", 2))

    # Two overlapping yellow mulberry talismans (`부적`) sealing the plaster fissure
    draw_yellow_talisman(cv, pal, 31, 11, 5, 11, peeled_br=False)
    draw_yellow_talisman(cv, pal, 37, 13, 5, 11, peeled_br=True)
    # Tiny cinnabar-red corner seal dabs holding talismans to damp plaster
    cv.px(31, 11, pal.c("red", 3))
    cv.px(35, 11, pal.c("red", 3))
    cv.px(37, 13, pal.c("red", 3))

    # --- 5. Right Feature: Cracked Glass Quarantine Ward Notice & Call Box (x=46..62, y=9..24) ---
    # Aluminum-framed ward notice board (x=46..57, y=9..21)
    cv.hline(47, 58, 22, pal.c("coolwhite", 2))  # soft wall shadow
    cv.box3d(
        46,
        9,
        57,
        21,
        pal.c("steel", 5),
        pal.c("steel", 4),
        pal.c("steel", 1),
        pal.c("steel", 0),
        pal.c("white", 5),
    )
    # Red hospital quarantine banner header inside frame (x=47..56, y=10..11)
    cv.hline(47, 56, 10, pal.c("red", 3))
    cv.hline(47, 56, 11, pal.c("red", 4))
    cv.px(48, 10, pal.c("white", 6))
    cv.px(50, 10, pal.c("white", 6))
    # Schematic floorplan & text rows on notice paper (y=13..19)
    cv.rect(48, 13, 51, 16, pal.c("teal", 4))
    cv.rect(49, 14, 50, 15, pal.c("white", 6))
    cv.hline(53, 55, 13, pal.c("steel", 3))
    cv.hline(53, 55, 15, pal.c("steel", 3))
    cv.hline(48, 53, 18, pal.c("steel", 2))
    cv.hline(48, 51, 19, pal.c("red", 3))

    # Diagonal glass reflection + jagged broken-glass lower-right corner!
    cv.line(47, 14, 51, 10, pal.c("glass", 6))
    # Missing broken glass triangle at lower-right (x=53..56, y=16..20) exposing dark backing
    for gy in range(16, 21):
        for gx in range(53 + (20 - gy), 57):
            cv.px(gx, gy, pal.c("concrete", 1))
    # Crisp white/glass fracture lines spidering from (53,16)
    cv.line(51, 14, 56, 16, pal.c("glass", 2))
    cv.line(52, 15, 53, 20, pal.c("white", 6))
    cv.px(54, 16, pal.c("white", 6))

    # Vertical steel conduit drop + Nurse Call / Medical Gas Wall Box (x=59..62, y=7..24)
    # Note: x=63 stays untouched plaster so x=63 -> x=0 tiles seamlessly!
    cv.vline(60, 7, 17, pal.c("steel", 4))
    cv.vline(61, 7, 17, pal.c("steel", 2))
    cv.box3d(
        59,
        18,
        62,
        24,
        pal.c("steel", 5),
        pal.c("steel", 4),
        pal.c("steel", 1),
        pal.c("steel", 0),
        pal.c("steel", 2),
    )
    cv.px(60, 20, pal.c("red", 4))    # glowing red emergency call LED
    cv.px(61, 22, pal.c("teal", 4))   # oxygen port cap

    # --- 6. Seamless Stainless-Steel Hospital Corridor Handrail (y=27..30, Mod-64!) ---
    for x in range(64):
        bracket = (x % 16) in (7, 8)
        # 3/4 top mint ceramic cap ledge (y=27)
        cv.px(x, 27, pal.c("midori", 6) if (x % 8 != 7) else pal.c("teal", 4))
        # Brushed stainless-steel top specular bar (y=28)
        cv.px(x, 28, pal.c("white", 6) if not bracket else pal.c("steel", 5))
        # Central teal vinyl crash-bumper strip inlaid into stainless rail (y=29)
        cv.px(x, 29, pal.c("steel", 3) if bracket else pal.c("teal", 3 if (x % 16 != 15) else 2))
        # Shaded lower stainless rail lip (y=30)
        cv.px(x, 30, pal.c("steel", 1) if not bracket else pal.c("steel", 0))

    # --- 7. Mint-Green Lower Ceramic Tile Wainscot (y=31..43, 8x4 Grid = Exact Mod-64!) ---
    for y in range(31, 44):
        for x in range(64):
            if y == 31:
                # Subtle cast shadow directly under handrail
                cv.px(x, y, pal.c("teal", 2 if (x % 8 != 7) else 1))
                continue
            row_in_tile = (y - 32) % 4
            # Staggered half-bond ceramic courses every 4px vertically (`4px * 3 = 12px`)
            course = (y - 32) // 4
            tx = (x + (4 if course % 2 == 1 else 0)) % 8
            if row_in_tile == 3 or tx == 7:
                # Subtle 1-step darker mortar line (NO harsh scanlines or black grid!)
                col = pal.c("teal", 2) if row_in_tile == 3 else pal.c("midori", 3)
            elif row_in_tile == 0 and tx in (0, 1, 2):
                # Crisp top-left glazed ceramic highlight
                col = pal.c("teal", 5) if (course + x // 8) % 2 == 0 else pal.c("midori", 6)
            else:
                g = dhash(x % 16, y, 173)
                col = pal.c("teal", 4) if g > 110 else pal.c("midori", 5)
            cv.px(x, y, col)

    # Chipped missing ceramic tiles on lower-left wainscot (x=11..18, y=35..41) exposing concrete
    chip_rows = [
        "..hCCCCd",
        ".hCCCccd",
        "hCCCCccd",
        "hCCcccc.",
        ".ddccd..",
    ]
    cv.stamp(
        11,
        36,
        chip_rows,
        {
            "h": pal.c("teal", 5),      # broken white/mint glaze edge
            "C": pal.c("concrete", 2),  # exposed cement mortar bed
            "c": pal.c("concrete", 1),  # mortar trowel ridges
            "d": pal.c("teal", 1),      # recessed tile shadow
        },
    )

    # Half-torn yellow talisman pasted right across the stainless handrail (x=25..29, y=25..34)
    draw_yellow_talisman(cv, pal, 25, 25, 5, 9, peeled_br=True)

    # Dried dark-crimson smear & drip on lower-right mint tiles (x=44..48, y=34..42)
    blood_drip = [
        ".MMm.",
        "mMMMm",
        ".mMmM",
        ".m..m",
        ".d..m",
        "....d",
    ]
    cv.stamp(
        44,
        35,
        blood_drip,
        {
            "M": pal.c("maple", 2),
            "m": pal.c("red", 2),
            "d": pal.c("maple", 1),
        },
    )

    # --- 8. Crisp Hospital Terrazzo/Vinyl Coved Baseboard (y=44..47, 100% Mod-64!) ---
    for x in range(64):
        seam = (x % 16) == 15
        cv.px(x, 44, pal.c("steel", 3 if seam else 4))     # 3/4 top coved baseboard lip
        cv.px(x, 45, pal.c("pavement", 2 if not seam else 1))
        cv.px(x, 46, pal.c("asphalt", 2))
        cv.px(x, 47, pal.c("kuro", 0))                     # floor-junction shadow contour

    cv.validate(pal, check_full_wall=True)
    return cv


# ---------------------------------------------------------------------------
# SPRITE 2: oz-in-wall-shrine.png (4x3 = 64x48px, SEAMLESS MOD 64)
# ---------------------------------------------------------------------------


def build_wall_shrine(pal: PaletteBank) -> PixelCanvas:
    """
    Seamless 4x3 (64x48px) traditional Korean Shaman Shrine (`신당`) interior wall:
      - y=0..4: 3/4 top wall-thickness dark cedar beam cornice (`상인방/도리` darkwood)
      - 32px-periodic cedar columns: straddling x=62,63,0,1 and x=30..33 (zero double-border seam!)
      - Continuous 8px-scalloped Obangsaek silk valance (`오방색 당휘장`) + hung brass bells
      - Bay A (x=2..29): traditional Korean `세살` lattice hanji window + flanking talismans
      - Bay B (x=34..61): vibrant folk shamanic deity scroll paintings (`무신도` & `산신탱화`)
        framed in red/yellow/teal/blue silk brocade borders + brass ritual bells
      - y=44..47: crisp dark cedar baseboard molding (`걸레받이` darkwood/wood)
    """
    cv = PixelCanvas(64, 48, wrap_x=True)

    # --- 1. Crisp 3/4 Top Wall-Thickness Dark Cedar Beam Cornice (y=0..4) ---
    for x in range(64):
        cv.px(x, 0, pal.c("darkwood", 0))
        # 3/4 horizontal aged cedar top plate (y=1..2) with tenon pegs every 16px
        peg = (x % 16) in (7, 8)
        g1 = dhash(x % 32, 1, 211)
        g2 = dhash(x % 32, 2, 213)
        cv.px(x, 1, pal.c("cedar", 4) if peg else pal.c("darkwood", 4 if g1 > 85 else 5))
        cv.px(x, 2, pal.c("wood", 4) if peg else pal.c("darkwood", 5 if g2 > 100 else 4))
        # Sunlit front-top timber arris (y=3)
        cv.px(x, 3, pal.c("wood", 5 if (x % 16 != 0) else 4))
        # Lower molded beam step (y=4)
        cv.px(x, 4, pal.c("darkwood", 3 if (x % 8 in (2, 3, 4, 5)) else 2))

    # --- 2. Clay/Hanji Wall Backing & 32px-Periodic Dark Cedar Pillars (y=5..40) ---
    for y in range(5, 41):
        for x in range(64):
            # Warm aged hanji wallpaper texture inside bays
            h = dhash(x % 32, y, 223)
            if y == 5:
                col = pal.c("darkwood", 1)
            elif h < 55:
                col = pal.c("cream", 3)
            elif h < 190:
                col = pal.c("cream", 4)
            else:
                col = pal.c("cream", 5)
            cv.px(x, y, col)

    # Shared 4px dark cedar timber columns (`기둥`) at x=(62,63,0,1) AND x=(30,31,32,33)!
    # When tiled mod 64, x=62,63 + x=0,1 unite into a single crisp 4px column every 32px!
    for px0 in (-2, 30):
        for y in range(5, 44):
            grain = dhash(y, 7, 229)
            cv.px(px0 + 0, y, pal.c("darkwood", 2))
            cv.px(px0 + 1, y, pal.c("darkwood", 5 if grain > 150 else 4))
            cv.px(px0 + 2, y, pal.c("darkwood", 4 if grain > 95 else 3))
            cv.px(px0 + 3, y, pal.c("darkwood", 1))
            # Cast shadow 1px to the right of column onto hanji wall
            if y >= 10 and y <= 40:
                cv.px(px0 + 4, y, pal.c("cream", 2))

    # --- 3. Seamless Scalloped Obangsaek Silk Valance (`오방색 당휘장`, y=5..10, Mod-64!) ---
    # 8 scalloped silk swags x 8px = 64px exact cycle across the upper shrine lintel:
    # Obangsaek ramp order across the 8 swags: blue, red, yellow, white, teal, red, yellow, blue-navy
    swag_ramps = ["blue", "red", "yellow", "white", "teal", "red", "yellow", "navy"]
    cv.hline(0, 63, 5, pal.c("yellow", 4))  # golden silk suspension cord across lintel
    for swag_idx, sramp in enumerate(swag_ramps):
        sx0 = swag_idx * 8
        for dx in range(8):
            x = sx0 + dx
            # Scallop bottom curve: y_bot = 8 at ends (dx=0,7), 9 at (1,6), 10 at middle (2..5)
            if dx in (0, 7):
                y_bot = 8
            elif dx in (1, 6):
                y_bot = 9
            else:
                y_bot = 10
            pleat_shade = -1 if dx in (2, 5) else (1 if dx in (1, 3) else 0)
            base_idx = 4 if sramp == "white" else 3
            for y in range(6, y_bot):
                idx = max(1, min(5, base_idx + pleat_shade + (1 if y == 6 else 0)))
                cv.px(x, y, pal.c(sramp, idx))
            # Golden brocade fringe border along bottom scallop curve!
            cv.px(x, y_bot, pal.c("yellow", 4 if dx not in (0, 7) else 3))
            if y_bot + 1 <= 11:
                cv.px(x, y_bot + 1, pal.c("darkwood", 1))

    # Hung brass shamanic bells (`방울`) at column junctions (x=0, x=32) & bay midpoints
    draw_brass_bell(cv, pal, 0, 10, with_tassel=True)
    draw_brass_bell(cv, pal, 32, 10, with_tassel=True)

    # --- 4. Bay A (x=2..29): Traditional Lattice Hanji Window (`세살창`) & Talismans ---
    # Outer dark cedar window frame (x=7..24, y=13..35) with projecting bottom sill
    cv.rect(8, 14, 25, 36, pal.c("cream", 2))  # subtle wall drop shadow
    cv.box3d(
        7,
        13,
        24,
        34,
        pal.c("wood", 5),
        pal.c("wood", 4),
        pal.c("darkwood", 1),
        pal.c("darkwood", 1),
        pal.c("darkwood", 3),
    )
    # Inner translucent hanji paper panes (x=8..23, y=14..33) with warm candle/moonlight glow
    for wy in range(14, 34):
        for wx in range(8, 24):
            dist = abs(wx - 15.5) / 8.0 + abs(wy - 23.5) / 10.0
            if dist < 0.65:
                col = pal.c("cream", 6)
            elif dist < 1.15:
                col = pal.c("cream", 5)
            else:
                col = pal.c("cream", 4)
            # Subtle eerie night bamboo/pine shadow glimpsed through upper-right hanji
            if (wx, wy) in ((19, 17), (20, 16), (20, 17), (21, 15), (21, 18), (22, 17)):
                col = pal.c("coolwhite", 2)
            cv.px(wx, wy, col)

    # Crisp traditional Korean `세살/아자살` cedar lattice mullions & muntins
    # Center double-casement meeting stiles at x=15, 16
    cv.vline(15, 14, 33, pal.c("darkwood", 3))
    cv.vline(16, 14, 33, pal.c("darkwood", 2))
    # Finer vertical `세살` ribs at x=11, 13, 18, 20
    for lx in (11, 13, 18, 20):
        cv.vline(lx, 14, 33, pal.c("wood", 3))
    # Horizontal lattice crossbars (`가로살`) at y=18, 23, 28
    for ly in (18, 23, 28):
        cv.hline(8, 23, ly, pal.c("wood", 3))
        cv.px(15, ly, pal.c("darkwood", 3))
        cv.px(16, ly, pal.c("darkwood", 2))
    # Brass casement ring pulls (`돌쩌귀 고리`) at center y=24..25
    cv.px(14, 24, pal.c("yellow", 5))
    cv.px(17, 24, pal.c("yellow", 4))

    # Projecting 3/4 cedar window sill (`창대` x=6..25, y=34..36)
    cv.hline(6, 25, 34, pal.c("cedar", 5))
    cv.hline(6, 25, 35, pal.c("wood", 3))
    cv.hline(7, 25, 36, pal.c("darkwood", 1))

    # Pasted yellow cinnabar talisman on left jamb (x=3..6, y=17..26) + hung bell & white hanji
    draw_yellow_talisman(cv, pal, 3, 17, 3, 9, peeled_br=False)
    draw_brass_bell(cv, pal, 27, 15, with_tassel=False)
    # Folded white spirit paper streamer (`백지 고깔/명주`) hanging under bell at x=26..28, y=17..27
    for py in range(17, 27):
        zig = (py % 2)
        cv.px(26 + zig, py, pal.c("white", 6))
        cv.px(27, py, pal.c("coolwhite", 4 if zig == 0 else 5))
    draw_yellow_talisman(cv, pal, 26, 28, 3, 8, peeled_br=False)

    # --- 5. Bay B (x=34..61): Twin Folk Shamanic Deity Scroll Paintings (`무신도` & `산신탱화`) ---
    # 5a) Left Scroll (x=35..46, y=12..38) — Fierce Obang Guardian General (`오방신장 무신도`)
    # Top & bottom wooden scroll rollers with golden brass end caps
    cv.hline(34, 47, 12, pal.c("wood", 4))
    cv.px(34, 12, pal.c("yellow", 5))
    cv.px(47, 12, pal.c("yellow", 4))
    cv.hline(34, 47, 38, pal.c("wood", 3))
    cv.px(34, 38, pal.c("yellow", 5))
    cv.px(47, 38, pal.c("yellow", 4))
    cv.hline(35, 47, 39, pal.c("cream", 2))  # soft scroll shadow

    # Teal & gold silk brocade mounting border (`비단 표구`, x=35..46, y=13..37)
    cv.box3d(
        35,
        13,
        46,
        37,
        pal.c("teal", 4),
        pal.c("teal", 3),
        pal.c("teal", 1),
        pal.c("teal", 0),
        pal.c("teal", 2),
    )
    # Inner golden silk fillet (`x=36..45, y=14..36`) + deep crimson cinnabar silk canvas
    cv.box3d(
        36,
        14,
        45,
        36,
        pal.c("yellow", 5),
        pal.c("yellow", 4),
        pal.c("yellow", 2),
        pal.c("yellow", 2),
        pal.c("red", 1),
    )

    # Painted General Deity (`신장님`) inside x=37..44, y=15..35 (8x20 canvas!)
    general_art = [
        "..gYYg..",  # dy=0: emerald/gold divine nimbus halo
        ".gYYYYg.",  # dy=1: winged golden helmet crown
        ".rBBBBW.",  # dy=2: helmet crest + raised silver exorcism sword tip
        ".fkffkfW",  # dy=3: distinct two eyes & nose bridge + gleaming sword
        "..ffffW.",  # dy=4: stern cheeks + sword blade
        "..kKKkW.",  # dy=5: full dark general's beard + sword
        ".tYYYYy.",  # dy=6: golden shoulder pauldrons + crossguard
        "tbrYYrbB",  # dy=7: crimson & gold lamellar armor chest
        "tbYYYYbB",  # dy=8: armored torso + blue sleeve
        "tbrYYrb.",  # dy=9: armored waist belt
        ".bRRRRb.",  # dy=10: flowing crimson battle surcoat + blue robe
        ".bRYYRb.",  # dy=11: gold dragon-apron motif
        ".bRRRRb.",  # dy=12: lower robe folds
        ".bbRRbb.",  # dy=13: deep indigo hem
        "..k..k..",  # dy=14: armored boots
        ".tGGGGt.",  # dy=15: swirling turquoise cloud pedestal
        "ttggggtt",  # dy=16: lower cloud mist filling silk base
        ".tttttt.",  # dy=17
    ]
    cv.stamp(
        37,
        16,
        general_art,
        {
            "G": pal.c("teal", 5),
            "g": pal.c("teal", 4),
            "t": pal.c("teal", 3),
            "Y": pal.c("yellow", 5),
            "y": pal.c("yellow", 4),
            "r": pal.c("red", 3),
            "R": pal.c("red", 4),
            "B": pal.c("blue", 4),
            "b": pal.c("blue", 3),
            "f": pal.c("kinari", 4),
            "k": pal.c("darkwood", 1),
            "K": pal.c("darkwood", 0),
            "W": pal.c("white", 6),
        },
    )

    # Hung triple brass bell string between the two scrolls (x=48, y=11..32)
    cv.vline(48, 11, 28, pal.c("red", 3))
    for by in (15, 21, 27):
        cv.px(48, by, pal.c("yellow", 5))
        cv.px(47, by, pal.c("yellow", 4))
        cv.px(48, by + 1, pal.c("orange", 3))
    cv.vline(48, 29, 32, pal.c("red", 4))

    # 5b) Right Scroll (x=50..60, y=12..38) — Sansin Sun-Moon & White Tiger `산신·일월 탱화`
    cv.hline(49, 61, 12, pal.c("wood", 4))
    cv.px(49, 12, pal.c("yellow", 5))
    cv.px(61, 12, pal.c("yellow", 4))
    cv.hline(49, 61, 38, pal.c("wood", 3))
    cv.px(49, 38, pal.c("yellow", 5))
    cv.px(61, 38, pal.c("yellow", 4))
    cv.hline(50, 61, 39, pal.c("cream", 2))

    # Royal-blue & crimson silk brocade border (`x=50..60, y=13..37`)
    cv.box3d(
        50,
        13,
        60,
        37,
        pal.c("blue", 4),
        pal.c("blue", 3),
        pal.c("navy", 1),
        pal.c("navy", 0),
        pal.c("blue", 2),
    )
    cv.box3d(
        51,
        14,
        59,
        36,
        pal.c("red", 4),
        pal.c("yellow", 4),
        pal.c("red", 2),
        pal.c("red", 1),
        pal.c("cream", 5),
    )

    # Painted Sun, Pine, Robed Mountain Spirit (`산신`) & White Tiger (`백호`) inside x=52..58, y=16..34
    sansin_art = [
        "....RR.",  # dy=0: crimson sun (`일월`)
        "FFy.RR.",  # dy=1: pine needles + golden cloud + sun
        "pFF..T.",  # dy=2: gnarled pine bough + distant turquoise peak
        ".w.yYYy",  # dy=3: pine trunk + Sansin golden halo
        ".w..fkf",  # dy=4: Sansin face
        "...rWWw",  # dy=5: Sansin flowing white beard + staff
        "..rRRRw",  # dy=6: Sansin crimson robe
        ".ttWWk.",  # dy=7: crouching White Tiger (`백호`) head & ears
        "WkWWkWW",  # dy=8: striped white tiger body
        ".WWWWkW",  # dy=9: white tiger chest & paws
        "tttttt.",  # dy=10: sacred moss rock ledge
        "bbWWbb.",  # dy=11: cascading mountain waterfall
        "BBBBBBB",  # dy=12: cobalt sacred stream
        "bbWWbbb",  # dy=13: white foam ripples at scroll base
    ]
    cv.stamp(
        52,
        17,
        sansin_art,
        {
            "R": pal.c("red", 4),
            "r": pal.c("red", 3),
            "Y": pal.c("yellow", 5),
            "y": pal.c("yellow", 4),
            "f": pal.c("kinari", 4),
            "F": pal.c("foliage", 3),
            "p": pal.c("foliage", 2),
            "w": pal.c("wood", 3),
            "T": pal.c("teal", 3),
            "t": pal.c("teal", 2),
            "W": pal.c("white", 6),
            "k": pal.c("kuro", 2),
            "B": pal.c("blue", 4),
            "b": pal.c("blue", 3),
        },
    )

    # --- 6. Lower Cedar Dado Rail (`하인방`, y=41..43) & Baseboard (`걸레받이`, y=44..47) ---
    for x in range(64):
        in_col = x in (0, 1, 30, 31, 32, 33, 62, 63)
        plank_seam = (x % 16) == 15
        # y=41: 3/4 sunlit cedar wainscot rail continuous across room
        cv.px(x, 41, pal.c("wood", 5 if not plank_seam else 3))
        # y=42..43: dark cedar horizontal dado plank course
        cv.px(x, 42, pal.c("darkwood", 4 if not in_col else 3))
        cv.px(x, 43, pal.c("darkwood", 2 if plank_seam else 3))
        # y=44..47: crisp 3/4 dark cedar baseboard (`걸레받이`, 100% seamless mod 64!)
        cv.px(x, 44, pal.c("cedar", 4 if not plank_seam else 3))  # 3/4 top baseboard ledge
        cv.px(x, 45, pal.c("darkwood", 3))                        # upper baseboard fascia
        cv.px(x, 46, pal.c("darkwood", 2 if (x % 8 != 7) else 1)) # lower shoe molding
        cv.px(x, 47, pal.c("darkwood", 0))                        # floor-junction shadow

    cv.validate(pal, check_full_wall=True)
    return cv


# ---------------------------------------------------------------------------
# SPRITE 3: oz-in-shaman-main-altar.png (5x3 = 80x48px)
# ---------------------------------------------------------------------------


def build_shaman_main_altar(pal: PaletteBank) -> PixelCanvas:
    """
    Grand 3-tier Korean Shaman Main Altar (`신당 본제단`, 80x48px):
      - Accordion-folded 6-panel painted shamanic folding screen backdrop (`6폭 신장·십장생 병풍`)
      - Tier 3 (upper shelf): flanking brass 3-pronged candlesticks (`삼지 놋촛대`),
        stacked ritual fruit & rainbow rice-cake towers on brass footed bowls, rayed `명두` mirror
      - Tier 2 (wide 3/4 rosewood main table): crimson & gold brocade altar cloth (`홍단 금수 제단보`),
        brass pure-water & rice bowls (`옥수/메밥`), 3 libation cups, talismans & ritual `신칼`
      - Tier 1 (front low incense table `향상` + carved rosewood cabinet base):
        patinated bronze tripod censer (`청동 향로`) with curling sacred incense smoke
    """
    cv = PixelCanvas(80, 48, wrap_x=False)

    # --- 1. Grounded Soft Floor Contact Shadow (x=5..75, y=44..47, NO blocky side slab!) ---
    cv.hline(6, 74, 45, pal.c("darkwood", 0))
    cv.hline(5, 75, 46, pal.c("ink", 0))
    cv.hline(8, 72, 47, pal.c("ink", 0))

    # --- 2. 6-Panel Painted Shamanic Folding Screen Backdrop (`6폭 무속 병풍`, x=5..74, y=1..26) ---
    # Each panel is 11px wide (panels 0..5 -> x=6..16, 17..27, 28..38, 39..49, 50..60, 61..71..73)
    panel_spans = [
        (6, 16, True, "general_blue"),
        (17, 27, False, "sun_crag"),
        (28, 38, True, "deity_red"),
        (39, 49, False, "deity_teal"),
        (50, 60, True, "moon_pine"),
        (61, 72, False, "general_green"),
    ]
    # Outer rosewood end stiles of folding screen (x=5 and x=73)
    cv.vline(5, 2, 26, pal.c("darkwood", 0))
    cv.vline(73, 3, 26, pal.c("darkwood", 0))

    for p_idx, (px1, px2, slants_down, theme) in enumerate(panel_spans):
        pw = px2 - px1 + 1
        for dx in range(pw):
            x = px1 + dx
            # Accordion 3/4 top edge zig-zag (y_top alternates between 1 and 3!)
            if slants_down:
                y_top = 1 + (dx * 2) // max(1, pw - 1)
            else:
                y_top = 3 - (dx * 2) // max(1, pw - 1)

            # Top rosewood cap & golden silk brocade header
            cv.px(x, y_top, pal.c("darkwood", 1 if not slants_down else 2))
            cv.px(x, y_top + 1, pal.c("wood", 4) if slants_down else pal.c("darkwood", 3))
            cv.px(x, y_top + 2, pal.c("yellow", 4 if slants_down else 3))

            # Panel silk interior (shaded slightly darker on receding panels for true 3D fold!)
            silk_col = pal.c("cream", 5 if slants_down else 4)
            brocade_col = pal.c("teal" if p_idx % 2 == 0 else "blue", 2 if slants_down else 1)
            for y in range(y_top + 3, 25):
                if dx == 0:
                    cv.px(x, y, pal.c("darkwood", 1))
                elif dx == pw - 1:
                    cv.px(x, y, pal.c("darkwood", 2))
                elif dx in (1, pw - 2) or y == y_top + 3:
                    cv.px(x, y, brocade_col)
                else:
                    cv.px(x, y, silk_col)

        # Tiny golden brass hinge plates (`경첩`) along internal fold stiles
        if p_idx < 5:
            cv.px(px2, 8, pal.c("yellow", 4))
            cv.px(px2, 16, pal.c("yellow", 4))

        # Rich folk artwork inside each screen panel (inner canvas px1+2 .. px2-2, y=6..19)
        ix = px1 + 2
        if theme == "general_blue":
            cv.stamp(
                ix,
                6,
                [
                    "..yYYy.",
                    "..fkkf.",
                    ".bYYYYb",
                    ".bBRRBb",
                    ".bBBBBb",
                    ".rBBBBW",
                ],
                {
                    "y": pal.c("yellow", 4),
                    "Y": pal.c("yellow", 5),
                    "f": pal.c("kinari", 4),
                    "k": pal.c("darkwood", 1),
                    "b": pal.c("blue", 2),
                    "B": pal.c("blue", 4),
                    "R": pal.c("red", 4),
                    "r": pal.c("red", 3),
                    "W": pal.c("white", 6),
                },
            )
        elif theme == "sun_crag":
            cv.stamp(
                ix,
                6,
                [
                    "....RR.",
                    ".FF.RR.",
                    "fFF..T.",
                    ".w..TTT",
                    ".w.tTTT",
                    "..ttTTT",
                ],
                {
                    "R": pal.c("red", 4),
                    "F": pal.c("foliage", 3),
                    "f": pal.c("foliage", 2),
                    "w": pal.c("wood", 3),
                    "T": pal.c("teal", 3),
                    "t": pal.c("teal", 2),
                },
            )
        elif theme == "deity_red":
            cv.stamp(
                ix,
                6,
                [
                    ".tYYYYt",
                    "..fkkf.",
                    ".rYYYYr",
                    "rRYYYYRr",
                    "rRRRRRR",
                    "rRYYYYR",
                ],
                {
                    "t": pal.c("teal", 4),
                    "Y": pal.c("yellow", 5),
                    "f": pal.c("kinari", 4),
                    "k": pal.c("darkwood", 1),
                    "r": pal.c("red", 2),
                    "R": pal.c("red", 3),
                },
            )
        elif theme == "deity_teal":
            cv.stamp(
                ix,
                6,
                [
                    ".yYYYYy",
                    "..fkkf.",
                    ".bTTTTb",
                    "bTYYYYT",
                    "bTTTTTT",
                    "bTYYYYT",
                ],
                {
                    "y": pal.c("yellow", 4),
                    "Y": pal.c("yellow", 5),
                    "f": pal.c("kinari", 4),
                    "k": pal.c("darkwood", 1),
                    "b": pal.c("blue", 3),
                    "T": pal.c("teal", 4),
                },
            )
        elif theme == "moon_pine":
            cv.stamp(
                ix,
                6,
                [
                    ".WW....",
                    ".WW.FF.",
                    "..T.FFf",
                    ".TT..w.",
                    "TTTt.w.",
                    "TTTtt..",
                ],
                {
                    "W": pal.c("white", 6),
                    "F": pal.c("foliage", 3),
                    "f": pal.c("foliage", 2),
                    "w": pal.c("wood", 3),
                    "T": pal.c("teal", 3),
                    "t": pal.c("teal", 2),
                },
            )
        elif theme == "general_green":
            cv.stamp(
                ix,
                6,
                [
                    ".yYYy..",
                    ".fkkf..",
                    "WYYYYg.",
                    "WgRRgg.",
                    ".gGGGGr",
                    ".gYYYYr",
                ],
                {
                    "y": pal.c("yellow", 4),
                    "Y": pal.c("yellow", 5),
                    "f": pal.c("kinari", 4),
                    "k": pal.c("darkwood", 1),
                    "g": pal.c("green", 2),
                    "G": pal.c("green", 3),
                    "R": pal.c("red", 4),
                    "r": pal.c("red", 3),
                    "W": pal.c("white", 6),
                },
            )

    # --- 3. Tier 3: Upper Stepped Offering Shelf (`상단 제단`, x=10..69, y=18..24) ---
    # 3/4 crimson-runner & darkwood upper tier top plane (y=18..21) + front riser (y=22..23)
    cv.hline(10, 69, 18, pal.c("darkwood", 1))
    for ty in range(19, 22):
        for tx in range(10, 70):
            if tx in (10, 69):
                cv.px(tx, ty, pal.c("darkwood", 2))
            else:
                # Crimson silk altar runner with golden border dots
                cv.px(tx, ty, pal.c("red", 3 if ty == 19 else 2))
    cv.hline(11, 68, 21, pal.c("yellow", 4))   # gold brocade front edge of Tier 3
    cv.hline(10, 69, 22, pal.c("darkwood", 2)) # Tier 3 wood fascia
    cv.hline(10, 69, 23, pal.c("darkwood", 0)) # shadow cast onto Tier 2

    # 3a) Flanking Brass 3-Pronged Candlesticks (`삼지 놋촛대`) at x=11..19 and x=60..68!
    candelabra_glyph = [
        ".o..O..o.",  # y=8: outer flame tips
        ".Y..W..Y.",  # y=9: bright yellow/white candle flames (3 prongs!)
        ".W..W..W.",  # y=10: 3 white beeswax candles
        ".W..w..W.",  # y=11: candle shafts
        ".w..w..w.",  # y=12: candle bases
        "yYyyYyyYy",  # y=13: 3 brass drip pans & curved arms!
        ".yyYYYyy.",  # y=14: curved 3-branch brass yoke
        "...YYY...",  # y=15: central turned brass stem
        "...yYy...",  # y=16: brass knop
        "...yYy...",  # y=17: lower stem
        "..yYYYy..",  # y=18: bell pedestal
        ".yYYYYYy.",  # y=19: wide gleaming brass foot on Tier 3
    ]
    for cx0 in (11, 60):
        cv.stamp(
            cx0,
            9,
            candelabra_glyph,
            {
                "O": pal.c("red", 4),
                "o": pal.c("orange", 4),
                "Y": pal.c("yellow", 5),
                "y": pal.c("yellow", 3),
                "W": pal.c("white", 6),
                "w": pal.c("coolwhite", 4),
            },
        )

    # 3b) Stacked Ritual Fruit & Rice-Cake Towers on Brass Footed Bowls (`굽다리 놋제기`)
    # Helper for brass footed `제기` pedestal bowl (width 7)
    def draw_brass_jegi(bx: int, by: int) -> None:
        cv.hline(bx, bx + 6, by, pal.c("yellow", 5))
        cv.px(bx + 6, by, pal.c("yellow", 3))
        cv.hline(bx + 1, bx + 5, by + 1, pal.c("yellow", 4))
        cv.hline(bx + 2, bx + 4, by + 2, pal.c("yellow", 3))

    # Tower 1 (x=21..27): Glossy Red Jujube / Apple Pyramid (`홍옥 사과 고임`)
    cv.stamp(
        21,
        13,
        [
            "..rRr..",
            ".rWRRr.",
            ".rRRdRr",
            "rWRRRdR",
        ],
        {"W": pal.c("white", 6), "R": pal.c("red", 4), "r": pal.c("red", 3), "d": pal.c("red", 2)},
    )
    draw_brass_jegi(21, 17)

    # Tower 2 (x=29..35): Golden Asian Pear Pyramid (`황배 고임`)
    cv.stamp(
        29,
        13,
        [
            "..cCc..",
            ".cWCyc.",
            ".cCCyCc",
            "cWCCCyC",
        ],
        {
            "W": pal.c("white", 6),
            "C": pal.c("cream", 5),
            "c": pal.c("yellow", 4),
            "y": pal.c("yellow", 3),
        },
    )
    draw_brass_jegi(29, 17)

    # Center Sacred Brass Sun-Moon Mirror (`명두/일월경`, x=37..42, y=12..19)
    cv.stamp(
        37,
        12,
        [
            ".yYYy.",
            "yYWWYy",
            "YWggWY",
            "YWWWWY",
            ".yYYy.",
            "..yy..",
            ".yYYy.",
        ],
        {
            "Y": pal.c("yellow", 5),
            "y": pal.c("yellow", 3),
            "W": pal.c("white", 6),
            "g": pal.c("glass", 5),
        },
    )

    # Tower 3 (x=44..50): Stacked Rainbow Steamed Rice Cake (`삼색 무지개 시루떡`)
    cv.hline(45, 49, 13, pal.c("red", 2))       # adzuki red-bean top crust
    cv.hline(44, 50, 14, pal.c("white", 6))     # white steamed rice layer
    cv.hline(44, 50, 15, pal.c("pink", 4))      # pink omija rice-cake layer
    cv.hline(44, 50, 16, pal.c("midori", 5))    # mugwort green rice-cake layer
    draw_brass_jegi(44, 17)

    # Tower 4 (x=52..58): Ripe Persimmon Pyramid (`홍시/단감 고임`)
    cv.stamp(
        52,
        13,
        [
            "..gOg..",
            ".oWOOo.",
            ".oOOdOo",
            "oWOOOdO",
        ],
        {
            "g": pal.c("foliage", 3),
            "W": pal.c("white", 6),
            "O": pal.c("orange", 4),
            "o": pal.c("orange", 3),
            "d": pal.c("orange", 2),
        },
    )
    draw_brass_jegi(52, 17)

    # --- 4. Tier 2: Wide 3/4 Rosewood Main Altar Table (`중단 대탁`, x=6..73, y=24..33) ---
    # 7px-deep 3/4 horizontal oiled rosewood tabletop (y=24..30)
    for y in range(24, 31):
        for x in range(6, 74):
            if y == 24 or x in (6, 73):
                col = pal.c("darkwood", 1 if x == 73 else 2)
            elif y == 30:
                col = pal.c("wood", 5 if x < 68 else 4)  # sunlit front-top mitered edge!
            else:
                g = dhash(x, y, 311)
                if g > 195:
                    col = pal.c("floorwood", 3)
                elif g > 90:
                    col = pal.c("darkwood", 5)
                else:
                    col = pal.c("darkwood", 4)
            cv.px(x, y, col)
    # Molded front table apron fascia (y=31..32)
    cv.hline(6, 73, 31, pal.c("darkwood", 3))
    cv.hline(6, 73, 32, pal.c("darkwood", 1))

    # --- 5. Crimson & Gold Brocade Altar Cloth (`홍단 금수 제단보`, x=27..52, y=24..44) ---
    # Drapes across the 3/4 tabletop (y=24..30) and cascades down the front (y=31..43)
    for y in range(24, 44):
        for x in range(27, 53):
            is_side_gold = x in (27, 28, 51, 52)
            is_fold_crease = y in (30, 42)
            if is_side_gold or is_fold_crease:
                col = pal.c("yellow", 5 if (y == 30 or x in (27, 51)) else 4)
            elif y < 30:
                # 3/4 horizontal brocade top plane
                col = pal.c("red", 3 if (x + y) % 4 != 0 else 4)
            else:
                # Vertical front brocade drop with subtle damask weave
                col = pal.c("red", 2 if (x + y) % 3 != 0 else 3)
            cv.px(x, y, col)
    # Golden silk tassels hanging along bottom of altar cloth (y=44)
    for tx in range(28, 52, 2):
        cv.px(tx, 44, pal.c("yellow", 4))

    # Tier 2 Ritual Props on Left & Right Rosewood Wings (y=24..29):
    # Left: Stack of yellow cinnabar talismans (x=9..14, y=25..29) + shaman's brass `신칼` & bell
    draw_yellow_talisman(cv, pal, 9, 25, 6, 5, peeled_br=False)
    # Shaman's exorcism knife (`신칼`, x=16..20, y=26..28) + white silk handle streamers
    cv.hline(16, 18, 27, pal.c("white", 6))
    cv.px(19, 27, pal.c("yellow", 5))
    cv.hline(20, 21, 27, pal.c("white", 5))
    cv.px(21, 28, pal.c("coolwhite", 4))
    # Pure-water & heaped white rice bowl with upright brass spoon (`옥수·메밥`, x=22..25, y=24..28)
    cv.px(24, 23, pal.c("yellow", 5))           # upright ritual spoon handle (`꽂은 숟가락`)!
    cv.hline(22, 25, 25, pal.c("white", 6))     # heaped white rice mound
    cv.hline(22, 25, 26, pal.c("yellow", 5))    # gleaming brass `주발` rim
    cv.hline(22, 25, 27, pal.c("yellow", 4))
    cv.hline(23, 24, 28, pal.c("yellow", 2))

    # Right: 3 Brass Libation Wine Cups (`삼헌 술잔`, x=54..63, y=25..28) + Bound Dried Pollack (`북어`)
    for cup_x in (54, 58, 62):
        cv.hline(cup_x, cup_x + 2, 25, pal.c("white", 6))   # clear rice wine meniscus
        cv.hline(cup_x, cup_x + 2, 26, pal.c("yellow", 5))  # brass cup bowl
        cv.px(cup_x + 1, 27, pal.c("yellow", 3))            # cup stem
        cv.hline(cup_x, cup_x + 2, 28, pal.c("yellow", 4))  # saucer
    # Ritual dried pollack (`명태/북어`) bound in red/white thread (x=66..71, y=26..28)
    cv.hline(66, 70, 26, pal.c("cream", 5))
    cv.hline(66, 71, 27, pal.c("cream", 4))
    cv.px(68, 26, pal.c("red", 4))  # crimson silk binding thread
    cv.px(68, 27, pal.c("red", 3))
    cv.px(66, 26, pal.c("kuro", 1)) # pollack eye

    # --- 6. Carved Rosewood Lower Cabinet Wings (x=8..26 & x=53..71, y=33..45) ---
    for wx1, wx2 in ((8, 26), (53, 71)):
        # Vertical corner legs (`기둥 다리`) ending in carved horse-hoof feet at y=45
        cv.vline(wx1, 33, 45, pal.c("darkwood", 2))
        cv.vline(wx1 + 1, 33, 45, pal.c("darkwood", 4))
        cv.vline(wx2 - 1, 33, 45, pal.c("darkwood", 3))
        cv.vline(wx2, 33, 45, pal.c("darkwood", 0))
        # Recessed dark-crimson lacquer panel (`주칠 알판`) with brass butterfly hardware
        cv.box3d(
            wx1 + 3,
            34,
            wx2 - 3,
            41,
            pal.c("wood", 4),
            pal.c("wood", 3),
            pal.c("darkwood", 1),
            pal.c("darkwood", 1),
            pal.c("aka", 1),
        )
        mid_wx = (wx1 + wx2) // 2
        cv.rect(mid_wx - 1, 37, mid_wx + 1, 38, pal.c("yellow", 5))
        cv.px(mid_wx, 37, pal.c("yellow", 3))
        # Openwork bottom stretcher rail at y=43
        cv.hline(wx1 + 2, wx2 - 2, 42, pal.c("darkwood", 2))

    # --- 7. Tier 1: Projecting Front Low Incense Table (`향상`, x=30..49, y=31..46) & Censer ---
    # 3/4 top surface of projecting front incense table (x=30..49, y=32..36)
    cv.box3d(
        30,
        32,
        49,
        36,
        pal.c("wood", 5),
        pal.c("wood", 4),
        pal.c("darkwood", 2),
        pal.c("wood", 5),
        pal.c("darkwood", 4),
    )
    # Embroidered gold/crimson mat on center of incense table (`x=34..45, y=33..35`)
    cv.rect(34, 33, 45, 35, pal.c("red", 3))
    cv.hline(34, 45, 33, pal.c("yellow", 4))
    # Carved front apron + curved cabriole tiger-legs (`호족반 다리`, y=37..46)
    cv.hline(31, 48, 37, pal.c("darkwood", 3))
    cv.hline(31, 48, 38, pal.c("darkwood", 1))
    # Central golden `수복` medallion visible on front apron (x=38..41, y=37..39)
    cv.rect(38, 37, 41, 39, pal.c("yellow", 4))
    cv.rect(39, 38, 40, 38, pal.c("red", 4))
    # Curved cabriole legs at left (x=31..33) and right (x=46..48)
    for lx, dir_s in ((31, -1), (47, 1)):
        cv.vline(lx, 38, 43, pal.c("darkwood", 4))
        cv.vline(lx + 1, 38, 43, pal.c("darkwood", 2))
        cv.px(lx + dir_s, 44, pal.c("darkwood", 3))
        cv.hline(lx - 1, lx + 1, 45, pal.c("darkwood", 2))

    # Small round brass incense box (`향합`) on left of incense table (x=32..34, y=33..35)
    cv.rect(32, 33, 34, 34, pal.c("yellow", 5))
    cv.hline(32, 34, 35, pal.c("yellow", 3))

    # Patinated Bronze Tripod Censer (`청동 삼족 향로`, x=36..43, y=26..35) + Curling Smoke!
    censer_glyph = [
        "...rr...",  # y=26: glowing red incense stick tips!
        "...ss...",  # y=27: sandalwood incense sticks
        ".yTTTTy.",  # y=28: brass dragon-ear handles + bronze rim (`ash` inside)
        "yTGGGGTy",  # y=29: sunlit patinated bronze belly
        ".tTTTTt.",  # y=30: rounded tripod bowl
        "..tttt..",  # y=31: lower bronze belly
        "..k..k..",  # y=32: tripod bronze legs resting on incense table!
    ]
    cv.stamp(
        36,
        26,
        censer_glyph,
        {
            "r": pal.c("red", 4),
            "s": pal.c("straw", 4),
            "y": pal.c("yellow", 5),
            "G": pal.c("teal", 5),
            "T": pal.c("teal", 3),
            "t": pal.c("teal", 2),
            "k": pal.c("darkwood", 1),
        },
    )

    # Delicate curling sacred incense smoke wisps (`향 연기`, y=15..25)
    smoke_pts = [
        (39, 25, 6),
        (40, 24, 5),
        (38, 23, 5),
        (39, 22, 6),
        (41, 21, 5),
        (40, 19, 4),
        (38, 18, 5),
        (39, 16, 4),
        (41, 15, 4),
    ]
    for sx, sy, s_idx in smoke_pts:
        cv.px(sx, sy, pal.c("white", 6) if s_idx == 6 else pal.c("coolwhite", s_idx))

    cv.validate(pal, check_full_wall=False)
    return cv


# ---------------------------------------------------------------------------
# SPRITE 4: oz-in-talisman-desk.png (3x2 = 48x32px)
# ---------------------------------------------------------------------------


def build_talisman_desk(pal: PaletteBank) -> PixelCanvas:
    """
    Low Korean rosewood floor desk (`서안`, 48x32px):
      - Plump crimson/gold embroidered silk sitting cushion (`비단 방석`) tucked in front
      - Iconic Joseon `서안` desk with upturned rolled scroll ends (`두루마리 귀솟음`),
        rich 38%-deep 3/4 oiled rosewood/floorwood burl desktop, central drawer & runner feet
      - Yellow mulberry talisman sheets (`부적지`) weighted by celadon jade bar & painted in
        cinnabar red (`경면주사`), black-slate inkstone (`벼루`), vermilion cinnabar bowl,
        upright 3-brush celadon pot (`필통`), rolled scrolls & brass shaman bell (`방울`)
    """
    cv = PixelCanvas(48, 32, wrap_x=False)

    # --- 1. Grounded Soft Floor Contact Shadow (x=4..43, y=27..29, zero blocky side slab!) ---
    cv.hline(5, 42, 27, pal.c("darkwood", 0))
    cv.hline(4, 43, 28, pal.c("ink", 0))
    cv.hline(15, 32, 29, pal.c("ink", 0))

    # --- 2. Embroidered Silk Sitting Cushion (`비단 보료/방석`, x=14..33, y=22..30) ---
    cushion_glyph = [
        "..rrrrrrrrrrrrrrrr..",  # y=22: back edge under desk kneehole
        ".rRRRRRRRRRRRRRRRRr.",  # y=23: 3/4 sunlit crimson silk cushion top
        "yRRRRRyyBBBBByyRRRRRy", # y=24: gold brocade + blue/red Taegeuk center
        "YRRRRRyBBBRRRByRRRRRY", # y=25: plump embroidered silk top
        "rRRRRRyyRRRRRyyRRRRRd", # y=26: silk cushion front-top curve
        ".dyyyyyyyyyyyyyyyyyd.",  # y=27: golden piped seam around cushion belly
        "..dddddddddddddddd..",   # y=28: soft red[0] bottom contour
    ]
    cv.stamp(
        14,
        22,
        cushion_glyph,
        {
            "r": pal.c("red", 2),
            "R": pal.c("red", 3),
            "d": pal.c("red", 0),
            "y": pal.c("yellow", 4),
            "Y": pal.c("yellow", 5),
            "B": pal.c("blue", 4),
        },
    )
    # Corner silk tassels on cushion (`x=14, 33, y=26..27`)
    cv.px(14, 27, pal.c("yellow", 4))
    cv.px(33, 27, pal.c("yellow", 3))

    # --- 3. Low Joseon Rosewood Floor Desk (`서안`, x=3..44, y=4..27) ---
    # 3a) Pierced side leg panels (`풍혈 다리`) & horizontal sled runner feet (`족대`, y=19..27)
    for lx0, is_left in ((5, True), (39, False)):
        # Sled runner foot (`족대`) along floor y=26..27
        cv.hline(lx0 - 1, lx0 + 4, 26, pal.c("wood", 4 if is_left else 3))
        cv.hline(lx0 - 1, lx0 + 4, 27, pal.c("darkwood", 1))
        # Vertical side leg stiles (`y=19..25`) with openwork slot between them
        cv.vline(lx0, 19, 25, pal.c("darkwood", 4 if is_left else 3))
        cv.vline(lx0 + 1, 19, 25, pal.c("darkwood", 2))
        cv.vline(lx0 + 3, 19, 25, pal.c("darkwood", 3 if is_left else 1))

    # 3b) Recessed front frieze & central shallow drawer (`문갑 서랍`, x=9..38, y=19..23)
    cv.rect(9, 19, 38, 22, pal.c("darkwood", 2))
    cv.hline(9, 38, 23, pal.c("darkwood", 0))
    # Central drawer face (x=17..30, y=19..22) with brass bat-shaped pull (`박쥐 들쇠`)
    cv.box3d(
        17,
        19,
        30,
        22,
        pal.c("wood", 3),
        pal.c("wood", 3),
        pal.c("darkwood", 1),
        pal.c("darkwood", 0),
        pal.c("darkwood", 3),
    )
    cv.hline(22, 25, 20, pal.c("yellow", 5))
    cv.hline(23, 24, 21, pal.c("yellow", 3))

    # 3c) Wide 3/4 Oiled Rosewood & Burl Desktop (`서안 상판`, x=6..41, y=5..18 — 14px deep!)
    for y in range(5, 19):
        for x in range(6, 42):
            if y == 5:
                col = pal.c("darkwood", 0)
            elif y == 6:
                col = pal.c("wood", 4)
            elif y == 17:
                col = pal.c("floorwood", 4 if x < 36 else 3)  # crisp sunlit front-top arris!
            elif y == 18:
                col = pal.c("darkwood", 2)                     # molded front desk lip
            else:
                g = dhash(x, y, 409)
                if g > 205:
                    col = pal.c("floorwood", 3)
                elif g > 120:
                    col = pal.c("darkwood", 5)
                elif g > 45:
                    col = pal.c("darkwood", 4)
                else:
                    col = pal.c("floorwood", 2)
            cv.px(x, y, col)

    # 3d) Iconic Upturned Rolled Scroll Ends (`두루마리 귀솟음`, x=3..6 & x=41..44, y=4..18)
    for sx0, is_left in ((3, True), (41, False)):
        # Top rounded scroll cylinder end (y=4..5)
        cv.hline(sx0 + 1, sx0 + 2, 4, pal.c("floorwood", 4))
        cv.px(sx0, 4, pal.c("darkwood", 2))
        cv.px(sx0 + 3, 4, pal.c("darkwood", 1))
        for y in range(5, 18):
            cv.px(sx0, y, pal.c("darkwood", 2 if is_left else 3))
            cv.px(sx0 + 1, y, pal.c("floorwood", 5 if y < 15 else 4))
            cv.px(sx0 + 2, y, pal.c("floorwood", 3))
            cv.px(sx0 + 3, y, pal.c("darkwood", 1 if is_left else 0))
        cv.hline(sx0, sx0 + 3, 18, pal.c("darkwood", 0))

    # --- 4. Desktop Ritual Talisman-Painting Props (x=7..40, y=1..16) ---
    # 4a) Left-Back (x=9..14, y=6..10): White Porcelain Cinnabar Bowl (`경면주사 사발`)
    cinnabar_bowl = [
        ".WWWW.",  # y=6: porcelain rim
        "WRROOW",  # y=7: glowing vermilion/cinnabar paste inside
        "WRRRRd",  # y=8: rich cinnabar pool
        ".wWWd.",  # y=9: rounded white porcelain belly
        "..dd..",  # y=10: soft foot shadow on wood
    ]
    cv.stamp(
        9,
        6,
        cinnabar_bowl,
        {
            "W": pal.c("white", 6),
            "w": pal.c("coolwhite", 4),
            "O": pal.c("orange", 4),
            "R": pal.c("red", 4),
            "d": pal.c("darkwood", 1),
        },
    )

    # 4b) Left-Front (x=8..13, y=11..16): Carved Black-Slate Inkstone (`벼루`) + Fine Brush
    # Soft kuro[0..3] stone bevels (never a harsh black border!)
    cv.box3d(
        8,
        11,
        13,
        16,
        pal.c("kuro", 4),
        pal.c("kuro", 3),
        pal.c("kuro", 1),
        pal.c("kuro", 0),
        pal.c("kuro", 2),
    )
    # Glistening red cinnabar ink well ground inside upper inkstone (`x=9..11, y=12..13`)
    cv.rect(9, 12, 11, 13, pal.c("red", 3))
    cv.px(10, 12, pal.c("red", 5))
    # Active bamboo calligraphy brush resting beside inkstone (`x=14..15, y=9..16`)
    cv.vline(14, 9, 13, pal.c("straw", 4))
    cv.px(14, 14, pal.c("white", 6))
    cv.px(14, 15, pal.c("red", 4))  # brush tip freshly dipped in red cinnabar!

    # 4c) Center (x=16..29, y=7..16): Fanned Yellow Mulberry Talisman Sheets (`괴황지 부적`)
    # Underneath fanned blank yellow sheets (`x=22..29, y=7..15`)
    cv.rect(23, 7, 29, 15, pal.c("yellow", 3))
    cv.hline(23, 29, 7, pal.c("yellow", 4))
    cv.vline(29, 8, 15, pal.c("yellow", 2))

    # Active main talisman sheet (`x=16..26, y=8..16`) with intricate cinnabar exorcism sigil!
    talisman_sheet = [
        "YYYYYYYYYYY",  # y=8: sunlit top paper edge
        "YyrrYrYrrYy",  # y=9: top 3-star constellation & cloud-thunder header
        "Yy..rRr..Yy",  # y=10: upper talismanic spiral
        "Yy.rRRRr.Yy",  # y=11: upper cinnabar crossbar
        "Yy.r.R.r.Yy",  # y=12: flanking star dots + central spine
        "Yy..rRr..Yy",  # y=13: middle seal knot
        "Yy.rRRRr.Yy",  # y=14: lower cinnabar crossbar
        "Yy...R...Yd",  # y=15: tail sword stroke
        ".dddddddddd",  # y=16: paper edge shadow on rosewood
    ]
    cv.stamp(
        16,
        8,
        talisman_sheet,
        {
            "Y": pal.c("yellow", 5),
            "y": pal.c("yellow", 4),
            "R": pal.c("red", 3),
            "r": pal.c("red", 4),
            "d": pal.c("yellow", 2),
        },
    )
    # Carved celadon-jade & brass paperweight (`옥서진`, x=18..24, y=7..8) holding top of sheet
    cv.hline(18, 24, 7, pal.c("teal", 5))
    cv.hline(18, 24, 8, pal.c("teal", 3))
    cv.px(21, 7, pal.c("yellow", 5))  # tiny golden knob in center of jade paperweight

    # 4d) Right-Back (x=32..38, y=1..13): Celadon Porcelain Brush Holder (`청자 필통`) + 3 Brushes!
    # 3 upright calligraphy brushes rising above the desk back edge (y=1..6) for crisp silhouette!
    # Brush 1 (left, x=33): cinnabar-stained tip
    cv.px(33, 2, pal.c("red", 4))
    cv.px(33, 3, pal.c("white", 6))
    cv.vline(33, 4, 6, pal.c("straw", 4))
    # Brush 2 (center tallest, x=35): white goat-hair bristle plume
    cv.px(35, 1, pal.c("white", 6))
    cv.px(35, 2, pal.c("coolwhite", 5))
    cv.vline(35, 3, 6, pal.c("wood", 4))
    # Brush 3 (right, x=37): dark ink-tipped weasel brush
    cv.px(37, 2, pal.c("kuro", 2))
    cv.px(37, 3, pal.c("straw", 5))
    cv.vline(37, 4, 6, pal.c("straw", 3))

    # Cylindrical celadon-glaze brush pot (`x=32..38, y=6..13`)
    pot_glyph = [
        ".tGGGGt.",  # y=6: 3/4 celadon rim (`dark` interior hole around stems)
        "tGkktkGt",  # y=7: dark pot opening
        "tGTTTTtd",  # y=8: sunlit celadon glaze shoulder
        "tWTTTTtd",  # y=9: vertical white ceramic specular glint!
        "tGTTTTtd",  # y=10: celadon body
        "tTTTTttd",  # y=11: lower glaze taper
        ".ttttdd.",  # y=12: celadon foot
    ]
    cv.stamp(
        31,
        6,
        pot_glyph,
        {
            "W": pal.c("white", 6),
            "G": pal.c("teal", 5),
            "T": pal.c("teal", 4),
            "t": pal.c("teal", 2),
            "d": pal.c("teal", 1),
            "k": pal.c("darkwood", 1),
        },
    )

    # 4e) Right-Front (x=30..39, y=13..16): Rolled Yellow Talisman Scroll & Brass Shaman Bell
    cv.hline(30, 36, 14, pal.c("yellow", 5))
    cv.hline(30, 36, 15, pal.c("yellow", 3))
    cv.px(33, 14, pal.c("red", 4))  # crimson silk ribbon tie around scroll
    cv.px(33, 15, pal.c("red", 3))
    cv.px(30, 14, pal.c("cream", 6)) # spiral paper end of scroll
    draw_brass_bell(cv, pal, 38, 14, with_tassel=False)
    cv.px(39, 15, pal.c("red", 4))

    cv.validate(pal, check_full_wall=False)
    return cv


# ---------------------------------------------------------------------------
# SPRITE 5: oz-in-cursed-jar-cabinet.png (3x3 = 48x48px)
# ---------------------------------------------------------------------------


def draw_sealed_onggi(
    cv: PixelCanvas,
    pal: PaletteBank,
    x0: int,
    y0: int,
    size: str = "large",
) -> None:
    """
    Sculpts a glossy Korean black-glaze earthenware `옹기` jar capped with folded
    white hanji cloth, bound in twisted straw `금줄`, and sealed with a yellow/red talisman.
    """
    if size == "large":
        # 13x12 plump cursed Onggi jar
        rows = [
            "...WWWWWWW...",  # dy=0: folded white hanji cloth cap (`한지 보자기 뚜껑`)
            "..WWWWWWWWWd.",  # dy=1: cloth overhang
            "..rRRRRRRRRr.",  # dy=2: crimson binding cord under cloth lip
            ".kHKKKKKKKKd.",  # dy=3: upper dark iron-glaze shoulder + ceramic glint H
            "kHHcKKKKKKKdd",  # dy=4: plump shoulder with bright glaze arc
            "sSsYYYYYsSsSd",  # dy=5: braided golden straw `금줄` + yellow talisman top!
            "kHwYrRrYKKKKd",  # dy=6: white paper knot `w` + cinnabar talisman + dark glaze
            "kKKYrrrYKKrKd",  # dy=7: talisman spine + tucked red chili `r` on right!
            ".kKYrRrYKKKd.",  # dy=8: lower belly taper
            ".kKYYYYYKKdd.",  # dy=9: bottom of talisman seal
            "..kKKKKKKdd..",  # dy=10: earthenware foot
            "...ddddddd...",  # dy=11: soft shelf contact shadow
        ]
    else:
        # 10x9 medium cursed Onggi jar
        rows = [
            "..WWWWWW..",  # dy=0: white hanji cap
            ".rRRRRRRr.",  # dy=1: red cord tie
            "kHHKKKKKKd",  # dy=2: glossy dark earthenware shoulder
            "sSsYYYYsSd",  # dy=3: twisted straw `금줄` + talisman
            "kKKYrRYKKd",  # dy=4: cinnabar seal strokes
            "kKKYrrYKKd",  # dy=5: jar belly
            ".kKYYYYKd.",  # dy=6: lower belly
            "..kKKKKd..",  # dy=7: foot
            "...dddd...",  # dy=8: shadow
        ]
    cv.stamp(
        x0,
        y0,
        rows,
        {
            "W": pal.c("cream", 6),
            "w": pal.c("white", 6),
            "R": pal.c("red", 3),
            "r": pal.c("red", 4),
            "H": pal.c("coolwhite", 4),
            "c": pal.c("cha", 3),
            "K": pal.c("darkwood", 2),
            "k": pal.c("kuro", 2),
            "d": pal.c("darkwood", 0),
            "s": pal.c("straw", 3),
            "S": pal.c("straw", 5),
            "Y": pal.c("yellow", 5),
        },
    )


def build_cursed_jar_cabinet(pal: PaletteBank) -> PixelCanvas:
    """
    Dark Joseon rosewood apothecary/relic cabinet (`머릿장/사방탁자`, 48x48px):
      - Clear 6px-deep 3/4 rosewood crown top (`y=6..11`) topped with a sealed `옹기` jar,
        weathered ritual skull relic (`백골 두개골`), burning candle & twin brass bells (`방울`)
      - Upper open `사방탁자` display shelf (`y=12..25`) holding large & medium black-glaze
        `옹기` jars bound in straw `금줄` & red-ink talisman seals
      - Middle tier (`y=26..35`): `2x2` Joseon apothecary herb drawers + cursed straw effigy
        (`제웅`) & stitched occult grimoires (`고서`)
      - Lower `머릿장` double-door base (`y=36..46`) locked by brass `태극` hardware &
        cross-pasted yellow exorcism seal strips on carved `마제족` bracket feet
    """
    cv = PixelCanvas(48, 48, wrap_x=False)

    # --- 1. Grounded Soft Floor Contact Shadow (x=4..43, y=45..47, NO right-side rectangle!) ---
    cv.hline(5, 42, 45, pal.c("darkwood", 0))
    cv.hline(4, 43, 46, pal.c("ink", 0))
    cv.hline(7, 40, 47, pal.c("ink", 0))

    # --- 2. Joseon Rosewood `사방탁자 / 머릿장` Structural Frame (x=4..43, y=6..45) ---
    # 2a) Clear 3/4 Top Crown Board (`천판`, x=4..43, y=6..11 — 6px visible top depth!)
    # Upturned Joseon wing tips (`귀솟음`) at x=4 and x=43
    cv.px(4, 5, pal.c("wood", 4))
    cv.px(43, 5, pal.c("darkwood", 3))
    for y in range(6, 12):
        for x in range(4, 44):
            if y == 6:
                col = pal.c("darkwood", 1)
            elif y == 11:
                col = pal.c("wood", 5 if x < 39 else 4)  # sunlit front-top crown arris!
            elif x in (4, 43):
                col = pal.c("darkwood", 3 if x == 4 else 1)
            else:
                g = dhash(x, y, 503)
                col = pal.c("darkwood", 5 if g > 115 else 4)
            cv.px(x, y, col)

    # 2b) Recessed Interior Back Panel & Corner Rosewood Posts (x=5..42, y=12..43)
    for y in range(12, 44):
        for x in range(5, 43):
            if y < 25:
                # Open upper `사방탁자` tier: deep warm-dark recessed alcove + back posts at x=8,39
                if x in (8, 39):
                    col = pal.c("darkwood", 2)
                else:
                    col = pal.c("darkwood", 1 if (x + y) % 5 != 0 else 0)
            else:
                col = pal.c("darkwood", 2)
            cv.px(x, y, col)

    # Full-height square Joseon rosewood corner posts (`기둥`, x=5..6 & x=41..42, y=12..45)
    for y in range(12, 46):
        cv.px(5, y, pal.c("darkwood", 2))
        cv.px(6, y, pal.c("wood", 4 if y % 7 != 0 else 5))
        cv.px(41, y, pal.c("darkwood", 4))
        cv.px(42, y, pal.c("darkwood", 0))
    # Brass corner post fittings (`감잡이`) at shelf intersections
    for fy in (12, 25, 35, 43):
        cv.px(6, fy, pal.c("yellow", 4))
        cv.px(41, fy, pal.c("yellow", 4))

    # --- 3. Props Perched on the 3/4 Crown Top (`y=1..10`) ---
    # 3a) Left-Top (x=7..16, y=2..10): Small Sealed `옹기` Spirit Jar
    draw_sealed_onggi(cv, pal, 7, 2, size="small")

    # 3b) Center-Top (x=19..28, y=2..10): Weathered Ritual Skull Relic (`백골 두개골`) on Silk Pad!
    # Crimson silk cushion pad (`x=19..28, y=9..10`)
    cv.hline(19, 28, 9, pal.c("red", 3))
    cv.hline(19, 28, 10, pal.c("yellow", 4))
    skull_glyph = [
        "..WWWWWW..",  # y=2: sunlit bone cranium crown
        ".WWCrRCcW.",  # y=3: red cinnabar seal painted on skull forehead!
        "WWCCCCCCcd",  # y=4: rounded brow ridge
        "WCkkWCkkcd",  # y=5: deep hollow eye sockets (`kk`) + nasal bridge
        ".CCcckCcd.",  # y=6: cheekbones + dark nasal cavity
        "..Cwwwwc..",  # y=7: upper teeth row (`w` ivory teeth)
        "..dddddd..",  # y=8: jaw shadow on silk pad
    ]
    cv.stamp(
        19,
        2,
        skull_glyph,
        {
            "W": pal.c("cream", 6),
            "C": pal.c("cream", 5),
            "c": pal.c("cream", 3),
            "w": pal.c("white", 5),
            "r": pal.c("red", 4),
            "R": pal.c("red", 3),
            "k": pal.c("darkwood", 0),
            "d": pal.c("darkwood", 1),
        },
    )

    # 3c) Right-Top (x=31..40, y=2..10): Burning Ritual Candle + Twin Brass Shaman Bells (`방울`)
    # Beeswax candle in brass dish (x=31..34, y=2..10)
    cv.px(32, 2, pal.c("orange", 4))
    cv.px(32, 3, pal.c("yellow", 5))
    cv.vline(32, 4, 8, pal.c("white", 6))
    cv.vline(33, 5, 8, pal.c("coolwhite", 4))
    cv.hline(30, 34, 9, pal.c("yellow", 5))
    # Pair of gleaming brass ritual bells (`무구 방울`) + crimson ribbon at x=36..40, y=6..10
    draw_brass_bell(cv, pal, 37, 8, with_tassel=False)
    draw_brass_bell(cv, pal, 39, 9, with_tassel=False)
    cv.hline(36, 40, 10, pal.c("red", 3))

    # --- 4. Upper Open Display Tier (`y=12..25`): Straw-Bound Cursed `옹기` Jars ---
    # 3/4 shelf floor (x=7..40, y=23..25)
    cv.hline(7, 40, 23, pal.c("darkwood", 3))
    cv.hline(7, 40, 24, pal.c("darkwood", 4))
    cv.hline(6, 41, 25, pal.c("wood", 5))  # sunlit shelf front arris

    # Large Cursed `옹기` Jar on left-center (x=9..21, y=13..24)
    draw_sealed_onggi(cv, pal, 9, 13, size="large")
    # Medium Cursed `옹기` Jar on right (x=27..36, y=16..24) + hung bell from top crown!
    draw_sealed_onggi(cv, pal, 27, 16, size="small")
    cv.vline(25, 12, 14, pal.c("red", 3))
    draw_brass_bell(cv, pal, 25, 15, with_tassel=True)

    # --- 5. Middle Tier (`y=26..35`): Joseon Apothecary Drawers (`약서랍`) & Straw Effigy ---
    # Central vertical divider post (`중설주`, x=23..24, y=26..35)
    cv.vline(23, 26, 35, pal.c("wood", 4))
    cv.vline(24, 26, 35, pal.c("darkwood", 1))

    # 5a) Left Half (x=7..22, y=26..34): 2x2 Grid of Apothecary Herb Drawers (`약장`)
    drawer_coords = [
        (7, 26, 14, 29, False),
        (15, 26, 22, 29, False),
        (7, 30, 14, 34, False),
        (15, 30, 22, 34, True),  # slightly ajar drawer with yellow talisman corner!
    ]
    for dx1, dy1, dx2, dy2, is_ajar in drawer_coords:
        cv.box3d(
            dx1,
            dy1,
            dx2,
            dy2,
            pal.c("wood", 4),
            pal.c("wood", 3),
            pal.c("darkwood", 1),
            pal.c("darkwood", 0),
            pal.c("darkwood", 3),
        )
        # White hanji herb-name label (`백지 약명표`) + brass ring pull
        cv.px(dx1 + 2, dy1 + 1, pal.c("cream", 6))
        cv.px(dx1 + 3, dy1 + 1, pal.c("cream", 5))
        cv.px((dx1 + dx2) // 2 + 1, dy1 + 2, pal.c("yellow", 5))
        if is_ajar:
            # Dark ajar gap at top + bright yellow/red talisman corner sticking out!
            cv.hline(dx1 + 1, dx2 - 1, dy1, pal.c("darkwood", 0))
            cv.px(dx2 - 2, dy1 + 1, pal.c("yellow", 5))
            cv.px(dx2 - 1, dy1 + 1, pal.c("red", 4))
            cv.px(dx2 - 2, dy1 + 2, pal.c("yellow", 4))

    # 5b) Right Half (x=25..40, y=26..34): Open Relic Niche with Cursed Straw Effigy & Grimoires
    cv.rect(25, 26, 40, 34, pal.c("darkwood", 1))
    # Bound Cursed Straw Effigy Doll (`제웅 짚인형`, x=26..32, y=27..34) with red heart-seal!
    effigy_glyph = [
        "..SSs..",  # y=27: bound straw head
        "..Srs..",  # y=28: face knot
        "sSSRRss", # y=29: outstretched straw arms + crimson cinnabar chest seal!
        ".sSRss.", # y=30: pierced torso
        "..Sss..", # y=31: waist
        ".sS.Ss.", # y=32: straw legs
        ".s...s.", # y=33: feet
    ]
    cv.stamp(
        26,
        27,
        effigy_glyph,
        {
            "S": pal.c("straw", 5),
            "s": pal.c("straw", 3),
            "R": pal.c("red", 4),
            "r": pal.c("red", 3),
        },
    )
    # Thread-bound Joseon Exorcism Grimoires (`청색 고서`, x=34..39, y=27..34)
    for bx, bramp in ((34, "navy"), (36, "blue"), (38, "aka")):
        cv.vline(bx, 27, 34, pal.c(bramp, 3))
        cv.vline(bx + 1, 27, 34, pal.c(bramp, 2))
        for sy in (28, 30, 32):
            cv.px(bx, sy, pal.c("cream", 6))  # traditional 4-hole white thread spine binding!

    # Middle shelf front arris at y=35
    cv.hline(6, 41, 35, pal.c("wood", 5))

    # --- 6. Lower Enclosed `머릿장` Double-Door Base (`y=36..45`) & Cross-Talisman Seal ---
    # Twin burl-wood doors (`알판 문짝`, x=7..23 & x=24..40, y=36..42)
    for mx1, mx2 in ((7, 23), (24, 40)):
        cv.box3d(
            mx1,
            36,
            mx2,
            42,
            pal.c("wood", 4),
            pal.c("wood", 3),
            pal.c("darkwood", 1),
            pal.c("darkwood", 1),
            pal.c("floorwood", 2),
        )
        # Subtle warm burl-wood grain in door center
        cv.rect(mx1 + 2, 38, mx2 - 2, 40, pal.c("floorwood", 3))

    # Iconic Circular Brass `태극/앞바탕` Lockplate across door seam (x=21..26, y=38..41)
    cv.rect(22, 38, 25, 41, pal.c("yellow", 5))
    cv.px(21, 39, pal.c("yellow", 4))
    cv.px(26, 39, pal.c("yellow", 3))
    cv.px(23, 39, pal.c("yellow", 2))  # brass padlock hasp (`자물쇠`)
    cv.px(23, 40, pal.c("yellow", 3))

    # Diagonal Cross-Pasted Yellow Exorcism Seal Strips (`봉인 부적`) locking the cabinet doors!
    cv.line(18, 36, 29, 42, pal.c("yellow", 5))
    cv.line(19, 36, 28, 42, pal.c("red", 3), step_skip=2)
    cv.line(29, 36, 18, 42, pal.c("yellow", 4))
    cv.line(28, 36, 19, 42, pal.c("red", 4), step_skip=2)

    # Carved `마제족/운각` Base Apron & Bracket Feet (y=43..45)
    cv.hline(5, 42, 43, pal.c("darkwood", 3))
    # Cloud-cutout openwork apron (`운각`) at y=44..45: solid bracket feet at x=5..11 and x=36..42
    cv.rect(5, 44, 11, 45, pal.c("darkwood", 3))
    cv.rect(36, 44, 42, 45, pal.c("darkwood", 2))
    cv.hline(12, 35, 44, pal.c("darkwood", 1))

    cv.validate(pal, check_full_wall=False)
    return cv


# ---------------------------------------------------------------------------
# SPRITE 6: oz-in-operating-table-light.png (4x3 = 64x48px)
# ---------------------------------------------------------------------------


def build_operating_table_light(pal: PaletteBank) -> PixelCanvas:
    """
    Eerie abandoned Hospital Operating Table & Overhead Surgical Lamp (`64x48px`):
      - Brushed-steel stanchion & counterbalanced articulated boom arm (`무영등 암`)
      - Sculpted 3/4 circular multi-bulb surgical dome (`무영등`) with 5 glowing LED/halogen
        pods casting airy cold `teal`/`white` light rays onto the operating table
      - Articulated 3-section stainless-steel operating table (`수술대`) with rich 3/4
        clinical teal cushions (brighter inside the spotlight cone!), blood-stained sterile
        drape, buckled & dangling brown leather restraint straps, hydraulic pedestal & casters
      - Rolling stainless Mayo instrument tray (`수술 도구 트레이`) holding scalpel, forceps,
        bloodied kidney dish & antiseptic vial
    """
    cv = PixelCanvas(64, 48, wrap_x=False)

    # --- 1. Grounded Floor Contact Shadows (Table Base x=11..42, Mayo Stand x=48..61) ---
    cv.hline(12, 41, 45, pal.c("steel", 0))
    cv.hline(11, 42, 46, pal.c("kuro", 0))
    cv.hline(48, 61, 46, pal.c("kuro", 0))

    # --- 2. Articulated Overhead Surgical Lamp Boom & Multi-Bulb Dome (`무영등`, y=1..22) ---
    # 2a) Rear Vertical Steel Stanchion Mast rising behind head section (x=8..11, y=5..22)
    for y in range(5, 23):
        cv.px(8, y, pal.c("steel", 1))
        cv.px(9, y, pal.c("white", 5) if y % 4 != 0 else pal.c("steel", 5))
        cv.px(10, y, pal.c("steel", 3))
        cv.px(11, y, pal.c("steel", 0))
    # Rust/wear fleck on stanchion joint
    cv.px(10, 13, pal.c("brick", 3))

    # 2b) Elbow Joint & Angled Counterbalanced Overhead Boom Arm (x=8..31, y=1..6)
    cv.box3d(
        8,
        3,
        12,
        6,
        pal.c("steel", 5),
        pal.c("steel", 4),
        pal.c("steel", 1),
        pal.c("steel", 0),
        pal.c("steel", 3),
    )
    cv.px(10, 4, pal.c("yellow", 4))  # brass tension knob
    # Angled upper boom arm reaching from (12,4) up-right to central swivel mount (30,2)
    cv.line(12, 3, 30, 1, pal.c("white", 6))
    cv.line(12, 4, 30, 2, pal.c("coolwhite", 4))
    cv.line(12, 5, 30, 3, pal.c("steel", 2))
    # Swivel turret & C-shaped gimbal yoke (`x=20..42, y=2..8`)
    cv.rect(28, 1, 33, 4, pal.c("steel", 3))
    cv.hline(28, 33, 1, pal.c("steel", 5))
    cv.px(30, 2, pal.c("teal", 4))
    cv.line(28, 3, 20, 7, pal.c("steel", 4))
    cv.line(33, 3, 42, 8, pal.c("steel", 3))

    # 2c) Sculpted 3/4 Circular Multi-Bulb Surgical Dome (`x=19..43, y=5..15`)
    dome_glyph = [
        ".....sssssssssssss.....",  # y=5: soft steel[1] top dome contour
        "...ssWWWWWWWWWccccc....",  # y=6: 3/4 sunlit white enameled crown
        "..sWWWWWtttttttccccds..",  # y=7: clinical teal band on dome rim
        ".sWWcccnnnnnnnnnncccds.",  # y=8: front bezel overhanging dark reflector
        "sWccnnnGGGGnGGGGnnncdds",  # y=9: reflector dish + upper bulb halos
        "sccnnGWWHGnGWWHGnroonds",  # y=10: 2 blazing white/teal pods + 1 sparking amber pod!
        "scnnGGGGnnhnnGGGGnnndds",  # y=11: central sterile handle mount `h`
        ".snnnGWWHGnnhnGWWHGnnds",  # y=12: 2 lower blazing surgical LED pods!
        "..snnnGGGGnnhnnGGGGnds.",  # y=13: lower pod teal halos
        "...ssnnnnnnnhnnnnnnds..",  # y=14: front-bottom bezel contour
        "...........th..........",  # y=15: sterile green positioning grip handle!
        "...........tt..........",  # y=16: handle tip
    ]
    cv.stamp(
        19,
        5,
        dome_glyph,
        {
            "s": pal.c("steel", 1),
            "d": pal.c("steel", 2),
            "W": pal.c("white", 6),
            "H": pal.c("glass", 6),
            "c": pal.c("coolwhite", 4),
            "t": pal.c("teal", 4),
            "G": pal.c("teal", 5),
            "n": pal.c("navy", 0),
            "h": pal.c("steel", 5),
            "r": pal.c("red", 3),
            "o": pal.c("yellow", 4),
        },
    )

    # --- 3. Airy Cold `teal`/`white` Surgical Light Rays Across Air Gap (y=15..20) ---
    # Binary-alpha ray shafts + floating dust motes funneling from dome (x=22..40) to bed (x=18..43)
    ray_segments = [
        (22, 14, 18, 20, "glass", 5),
        (26, 15, 23, 20, "teal", 5),
        (30, 16, 29, 20, "white", 6),
        (35, 15, 36, 20, "glass", 6),
        (39, 14, 43, 21, "teal", 4),
    ]
    for rx0, ry0, rx1, ry1, rramp, ridx in ray_segments:
        cv.line(rx0, ry0, rx1, ry1, pal.c(rramp, ridx), step_skip=2)
    # Tiny crisp dust motes gleaming inside the surgical cone
    for mx, my in ((24, 17), (33, 17), (27, 19), (38, 18)):
        cv.px(mx, my, pal.c("white", 6))

    # --- 4. Hydraulic Pedestal Column & Heavy Stainless T-Base (x=12..41, y=31..45) ---
    # Telescoping brushed-chrome central hydraulic column (`x=23..30, y=31..40`)
    for y in range(31, 41):
        bellows = y in (34, 37)
        cv.px(23, y, pal.c("steel", 1))
        cv.px(24, y, pal.c("steel", 3 if not bellows else 1))
        cv.px(25, y, pal.c("white", 6) if not bellows else pal.c("steel", 4))
        cv.px(26, y, pal.c("steel", 5 if not bellows else 3))
        cv.px(27, y, pal.c("steel", 4 if not bellows else 2))
        cv.px(28, y, pal.c("steel", 2))
        cv.px(29, y, pal.c("steel", 1))
        cv.px(30, y, pal.c("steel", 0))

    # Foot-operated hydraulic elevation pedal sticking out on left (`x=14..22, y=38..41`)
    cv.hline(15, 22, 39, pal.c("steel", 4))
    cv.hline(15, 22, 40, pal.c("steel", 1))
    cv.rect(14, 38, 17, 40, pal.c("teal", 3))  # rubber pedal pad
    cv.hline(14, 17, 38, pal.c("teal", 5))

    # Heavy beveled 3/4 stainless-steel hospital base (`x=12..41, y=40..45`)
    cv.hline(13, 40, 40, pal.c("white", 6))      # 3/4 top front-left highlight
    cv.hline(12, 41, 41, pal.c("coolwhite", 4))  # 3/4 sloped stainless top deck
    cv.hline(12, 41, 42, pal.c("steel", 4))      # upper base fascia
    cv.hline(12, 41, 43, pal.c("steel", 2))      # lower base fascia
    cv.hline(12, 41, 44, pal.c("steel", 1))
    # Rust stain & locking hospital caster wheels under ends (`x=13..16` and `x=37..40`)
    cv.px(21, 42, pal.c("brick", 3))
    cv.px(34, 43, pal.c("brick", 2))
    for wx in (13, 38):
        cv.rect(wx, 44, wx + 2, 45, pal.c("asphalt", 1))
        cv.px(wx + 1, 44, pal.c("steel", 4))

    # --- 5. Angled 3-Section 3/4 Stainless Operating Table (`x=4..47, y=17..33`) ---
    # 3 articulated sections with rich 3/4 top cushion planes (NO flat rectangular borders!):
    #   Sec A: Inclined Headrest (`x=5..15, y=17..27`)
    #   Sec B: Illuminated Torso Section (`x=16..35, y=20..30`, bathed in cold spotlight!)
    #   Sec C: Slightly Dropped Split-Leg Section (`x=36..46, y=22..32`)

    # 5a) Sec A — Inclined Headrest Cushion + Moulded Head Pillow (`x=5..15, y=17..27`)
    for y in range(17, 28):
        for x in range(5, 16):
            if y == 17:
                col = pal.c("teal", 1)
            elif y <= 23:
                # 3/4 visible top plane of vinyl headrest (outside main spotlight -> rich mid teal)
                if x == 5:
                    col = pal.c("teal", 3)
                elif x == 15:
                    col = pal.c("teal", 1)
                else:
                    col = pal.c("teal", 3 if y < 21 else 4)
            elif y == 24:
                col = pal.c("midori", 6)  # crisp front-top cushion bolster highlight
            elif y <= 26:
                col = pal.c("teal", 2 if y == 25 else 1)  # front cushion thickness
            else:
                col = pal.c("steel", 4)   # stainless frame rail underneath
            cv.px(x, y, col)
    # Recessed dark-teal horseshoe head-immobilizer pillow (`x=7..13, y=19..22`)
    cv.box3d(
        7,
        19,
        13,
        22,
        pal.c("teal", 4),
        pal.c("teal", 4),
        pal.c("teal", 1),
        pal.c("teal", 1),
        pal.c("teal", 2),
    )

    # 5b) Sec B — Main Torso Cushion + Spotlight-Lit Sterile Sheet & Blood Pool (`x=16..35, y=20..30`)
    for y in range(20, 31):
        for x in range(16, 36):
            # Inside cold surgical spotlight (`x=19..35`) -> glowing teal[5]/glass[6]/white[6]!
            in_beam = x >= 19
            if y == 20:
                col = pal.c("teal", 3 if in_beam else 2)
            elif y <= 26:
                col = pal.c("teal", 5 if in_beam else 4)
            elif y == 27:
                col = pal.c("glass", 6) if in_beam else pal.c("teal", 4)
            elif y <= 29:
                col = pal.c("teal", 3 if y == 28 else 2)
            else:
                col = pal.c("white", 6) if in_beam else pal.c("steel", 4)
            cv.px(x, y, col)

    # Draped Sterile White Surgical Sheet (`x=19..33, y=20..34`) overhanging front rail!
    for y in range(20, 28):
        for x in range(19, 34):
            # Bright surgical-lamp glare (`white[6]`) in center, cool `glass[6]`/`coolwhite[5]` edges
            dist = abs(x - 26.0)
            if dist < 4.5:
                col = pal.c("white", 6)
            elif dist < 6.5:
                col = pal.c("coolwhite", 5)
            else:
                col = pal.c("glass", 6)
            cv.px(x, y, col)
    # Overhanging pleated sheet flap draping down past front rail (`x=21..30, y=28..34`)
    for y in range(28, 35):
        for x in range(21, 31):
            if y == 34 and x in (21, 30):
                continue
            pleat = (x - 21) % 3 == 1
            col = pal.c("coolwhite", 3 if pleat else 4) if y < 33 else pal.c("coolwhite", 2)
            cv.px(x, y, col)

    # Chilling Dark-Crimson Surgical Blood Stain on Sheet (`x=22..29, y=22..32`)
    blood_pool = [
        "..mMMMm.",  # y=22: upper splatter on top plane
        ".mMMMMMm",  # y=23: dark arterial pool under cold spotlight
        "mMMkMMmr",  # y=24: deep coagulated center
        ".mMMMMm.",  # y=25: lower pool
        "..rMMr..",  # y=26: seep toward edge
        "...rr...",  # y=27: front edge drip
        "...mr...",  # y=28: streak down overhanging drape
        "...m....",  # y=29
        "...r....",  # y=30
    ]
    cv.stamp(
        22,
        22,
        blood_pool,
        {
            "k": pal.c("maple", 0),
            "M": pal.c("maple", 2),
            "m": pal.c("red", 2),
            "r": pal.c("red", 3),
        },
    )

    # 5c) Sec C — Dropped Split-Leg Cushion Section (`x=36..47, y=22..32`)
    for y in range(22, 33):
        for x in range(36, 48):
            in_beam = x <= 42
            if y == 22:
                col = pal.c("teal", 2)
            elif y == 26:
                # Split seam between left & right leg cushions!
                col = pal.c("teal", 1)
            elif y <= 28:
                col = pal.c("teal", 5 if (in_beam and y in (23, 27)) else (4 if in_beam else 3))
            elif y == 29:
                col = pal.c("teal", 4)
            elif y <= 31:
                col = pal.c("teal", 2 if y == 30 else 1)
            else:
                col = pal.c("steel", 4)
            cv.px(x, y, col)

    # Continuous Brushed-Stainless Side Accessory Rail & Frame Shadow (`y=28..33`)
    cv.hline(5, 15, 28, pal.c("steel", 1))
    cv.hline(16, 20, 31, pal.c("steel", 1))
    cv.hline(31, 35, 31, pal.c("steel", 1))
    cv.hline(36, 47, 33, pal.c("steel", 1))

    # 5d) Brown Leather Restraint Straps (`가죽 구속 벨트` + Brass Buckles!)
    # Buckled ankle restraint strap across leg cushions (`x=41..42, y=22..31`)
    cv.vline(41, 22, 31, pal.c("floorwood", 2))
    cv.vline(42, 22, 31, pal.c("wood", 2))
    cv.px(41, 25, pal.c("yellow", 5))  # brass buckle on upper leg
    cv.px(41, 29, pal.c("yellow", 5))  # brass buckle on lower leg

    # Two unbuckled leather wrist/chest straps dangling eerily below side rail!
    # Left dangling strap at x=14..15, y=24..35
    cv.vline(14, 24, 34, pal.c("floorwood", 2))
    cv.vline(15, 24, 33, pal.c("wood", 1))
    cv.px(14, 35, pal.c("yellow", 5))  # gleaming brass buckle hanging at tip!
    cv.px(15, 35, pal.c("yellow", 3))
    # Right dangling strap at x=33..34, y=25..36
    cv.vline(33, 25, 35, pal.c("floorwood", 2))
    cv.vline(34, 25, 34, pal.c("wood", 1))
    cv.px(33, 36, pal.c("yellow", 5))
    cv.px(34, 36, pal.c("yellow", 3))

    # --- 6. Rolling Stainless Mayo Surgical Instrument Tray (`x=48..62, y=26..45`) ---
    # Slender chrome support pole (`x=53..55, y=34..43`) + rolling caster base (`x=48..61, y=43..45`)
    for y in range(34, 44):
        cv.px(53, y, pal.c("steel", 3))
        cv.px(54, y, pal.c("white", 6) if y % 3 != 0 else pal.c("steel", 5))
        cv.px(55, y, pal.c("steel", 1))
    cv.px(56, 37, pal.c("yellow", 4))  # height-lock thumbscrew
    cv.hline(49, 60, 43, pal.c("steel", 5))
    cv.hline(48, 61, 44, pal.c("steel", 2))
    cv.px(49, 45, pal.c("asphalt", 1))
    cv.px(60, 45, pal.c("asphalt", 1))

    # 3/4 Stainless Surgical Instrument Tray (`x=48..62, y=26..34`) — soft steel bevels, NO black box!
    cv.box3d(
        48,
        26,
        62,
        33,
        pal.c("white", 6),
        pal.c("steel", 5),
        pal.c("steel", 2),
        pal.c("steel", 4),
        pal.c("steel", 3),
    )
    cv.hline(48, 62, 34, pal.c("steel", 1))  # 1px front tray lip thickness
    # Green sterile surgical towel lining left half of tray (`x=49..55, y=27..32`)
    cv.rect(49, 27, 55, 32, pal.c("teal", 3))
    # Gleaming surgical scalpel + hemostat forceps (`x=50..54, y=28..31`)
    cv.hline(50, 52, 28, pal.c("brick", 4))   # scalpel handle
    cv.hline(53, 54, 28, pal.c("white", 6))   # razor scalpel blade!
    cv.px(53, 28, pal.c("red", 4))            # blood speck on blade
    cv.hline(50, 54, 30, pal.c("white", 6))   # stainless forceps
    cv.px(50, 31, pal.c("steel", 5))
    # Stainless kidney basin (`농반`) with blood-soaked gauze (`x=56..61, y=28..32`)
    cv.box3d(
        56,
        28,
        61,
        32,
        pal.c("steel", 5),
        pal.c("steel", 5),
        pal.c("steel", 2),
        pal.c("steel", 2),
        pal.c("steel", 4),
    )
    cv.rect(57, 29, 59, 31, pal.c("red", 3))
    cv.px(58, 29, pal.c("white", 5))          # corner of bloodied surgical gauze

    # Dropped bloodied gauze pad on floor between table & Mayo stand (`x=44..46, y=43..44`)
    cv.hline(44, 46, 43, pal.c("white", 5))
    cv.px(45, 43, pal.c("red", 3))
    cv.hline(44, 46, 44, pal.c("coolwhite", 2))

    cv.validate(pal, check_full_wall=False)
    return cv


# ---------------------------------------------------------------------------
# Horizontal Mod-64 Seamlessness Self-Test & CLI Runner
# ---------------------------------------------------------------------------


def assert_horizontal_seamless_mod64(name: str, cv: PixelCanvas) -> None:
    """Verifies that a 64x48 wall has zero accidental vertical border cliffs at x=63 -> x=0."""
    if cv.w != 64 or cv.h != 48:
        raise AssertionError(f"{name}: expected 64x48, got {cv.w}x{cv.h}")
    # Compare mean RGB step across seam (63 -> 0) vs internal columns (31 -> 32)
    seam_diff = 0.0
    for y in range(cv.h):
        r0, g0, b0, a0 = cv.buf[y][63]
        r1, g1, b1, a1 = cv.buf[y][0]
        if a0 != 255 or a1 != 255:
            raise AssertionError(f"{name}: non-opaque seam pixel at y={y}")
        seam_diff += abs(r0 - r1) + abs(g0 - g1) + abs(b0 - b1)
    mean_seam_l1 = seam_diff / cv.h
    if mean_seam_l1 > 70.0:
        raise AssertionError(f"{name}: seam discontinuity too high (mean L1={mean_seam_l1:.1f})")


BUILDERS = [
    ("oz-in-wall-hospital.png", build_wall_hospital, True),
    ("oz-in-wall-shrine.png", build_wall_shrine, True),
    ("oz-in-shaman-main-altar.png", build_shaman_main_altar, False),
    ("oz-in-talisman-desk.png", build_talisman_desk, False),
    ("oz-in-cursed-jar-cabinet.png", build_cursed_jar_cabinet, False),
    ("oz-in-operating-table-light.png", build_operating_table_light, False),
]


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Generate G25 Occult-Zombie Interiors A (ONLY 6 Gold Standard PNGs)"
    )
    ap.add_argument("--palette", type=Path, default=DEFAULT_PALETTE_PATH, help="Locked occult-zombie.json")
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR, help="Output directory")
    ap.add_argument("--also-x4", action="store_true", help="Also emit 4x NEAREST preview PNGs")
    args = ap.parse_args()

    pal = PaletteBank(args.palette)
    args.out_dir.mkdir(parents=True, exist_ok=True)

    for filename, fn, is_wall in BUILDERS:
        cv = fn(pal)
        if is_wall:
            assert_horizontal_seamless_mod64(filename, cv)
        img = cv.to_image()
        out_path = args.out_dir / filename
        img.save(out_path, format="PNG")
        if args.also_x4:
            x4 = img.resize((cv.w * 4, cv.h * 4), resample=Image.Resampling.NEAREST)
            x4.save(args.out_dir / filename.replace(".png", "-x4.png"), format="PNG")
        print(f"[G25] Wrote {out_path} ({cv.w}x{cv.h}, wall={is_wall})")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
