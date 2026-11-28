#!/usr/bin/env python3
"""Worker P1-02: Korean Residential & Sangga Buildings (Oneroomtel, Officetel, Convenience Stores).

Generates 6 pure 1-pass pixel-art 3/4 top-down sprites locked to `fable-city.json`:
  - mc-bld-kr-gosiwon-A.png   (64x112, 4x7 tiles)
  - mc-bld-kr-gosiwon-B.png   (64x112, 4x7 tiles)
  - mc-bld-kr-officetel-A.png (80x144, 5x9 tiles)
  - mc-bld-kr-officetel-B.png (80x144, 5x9 tiles)
  - mc-bld-kr-conv-A.png      (64x80,  4x5 tiles)
  - mc-bld-kr-conv-B.png      (80x80,  5x5 tiles)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-phase1-kr-blds" / "pieces"


def load_ramps(path: Path) -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps(PALETTE_PATH)
TRANSPARENT = (0, 0, 0, 0)

# Hand-crafted 9x11 Korean Hangul pixel glyphs (zero English)
GLYPHS_9X11: dict[str, list[str]] = {
    "원": [
        ".1111..1.",
        "1....1.1.",
        "1....1.1.",
        ".1111..1.",
        ".......1.",
        "111111.1.",
        "..1..111.",
        "..1....1.",
        ".1.......",
        ".1.......",
        ".1111111.",
    ],
    "룸": [
        ".1111111.",
        ".......1.",
        ".1111111.",
        ".1.......",
        ".1111111.",
        ".........",
        "111111111",
        "....1....",
        ".1111111.",
        ".1.....1.",
        ".1111111.",
    ],
    "텔": [
        "1111..1.1",
        "1.....1.1",
        "1111.11.1",
        "1.....1.1",
        "1111..1.1",
        ".........",
        ".1111111.",
        ".......1.",
        ".1111111.",
        ".1.......",
        ".1111111.",
    ],
    "고": [
        ".........",
        ".1111111.",
        ".......1.",
        ".......1.",
        ".......1.",
        ".......1.",
        "....1....",
        "....1....",
        "111111111",
        ".........",
        ".........",
    ],
    "시": [
        ".......1.",
        "..1....1.",
        "..1....1.",
        ".1.1...1.",
        ".1.1...1.",
        "1...1..1.",
        "1...1..1.",
        "1...1..1.",
        ".......1.",
        ".......1.",
        ".........",
    ],
    "별": [
        "1..1...1.",
        "1..1.111.",
        "1111...1.",
        "1..1.111.",
        "1111...1.",
        ".........",
        ".1111111.",
        ".......1.",
        ".1111111.",
        ".1.......",
        ".1111111.",
    ],
    "빛": [
        "1...1..1.",
        "1...1..1.",
        "11111..1.",
        "1...1..1.",
        "11111..1.",
        ".........",
        "....1....",
        ".1111111.",
        "...1.1...",
        "..1...1..",
        ".1.....1.",
    ],
    "편": [
        "11111..1.",
        ".1.1...1.",
        ".1.1.111.",
        ".1.1...1.",
        ".1.1.111.",
        "11111..1.",
        ".......1.",
        ".1.......",
        ".1.......",
        ".1.......",
        ".1111111.",
    ],
    "의": [
        ".......1.",
        ".1111..1.",
        "1....1.1.",
        "1....1.1.",
        ".1111..1.",
        ".......1.",
        ".......1.",
        "111111.1.",
        ".......1.",
        ".......1.",
        ".........",
    ],
    "하": [
        "..11..1..",
        "......1..",
        "11111.1..",
        "......1..",
        ".111..111",
        "1...1.1..",
        "1...1.1..",
        ".111..1..",
        "......1..",
        "......1..",
        ".........",
    ],
    "루": [
        ".1111111.",
        ".......1.",
        ".1111111.",
        ".1.......",
        ".1111111.",
        ".........",
        "111111111",
        "....1....",
        "....1....",
        "....1....",
        ".........",
    ],
}

GLYPHS_9X9: dict[str, list[str]] = {
    "복": [
        ".1.....1.",
        ".1111111.",
        ".1.....1.",
        ".1111111.",
        "....1....",
        "111111111",
        ".1111111.",
        ".......1.",
        ".......1.",
    ],
    "사": [
        "..1...1..",
        "..1...1..",
        ".1.1..1..",
        ".1.1..111",
        "1...1.1..",
        "1...1.1..",
        "......1..",
        "......1..",
        "......1..",
    ],
}

GLYPHS_MINI_5: dict[str, list[str]] = {
    "고": [
        "11111",
        "....1",
        "....1",
        "..1..",
        "11111",
    ],
    "시": [
        ".1..1",
        ".1..1",
        "1.1.1",
        "1.1.1",
        "....1",
        "....1",
    ],
    "텔": [
        "11.11",
        "1..11",
        "11111",
        "1..11",
        "11.11",
        ".....",
        "11111",
        "....1",
        "11111",
        "1....",
        "11111",
    ],
}


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[tuple[int, int, int, int]] = [TRANSPARENT] * (w * h)

    def px(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y * self.w + x] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        xa, xb = max(0, x0), min(self.w - 1, x1)
        ya, yb = max(0, y0), min(self.h - 1, y1)
        for y in range(ya, yb + 1):
            row = y * self.w
            for x in range(xa, xb + 1):
                self.buf[row + x] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.rect(x, y0, x, y1, c)

    def box(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def bitmap(
        self,
        x0: int,
        y0: int,
        rows: list[str],
        fg: tuple[int, int, int, int],
        shadow: tuple[int, int, int, int] | None = None,
        hi: tuple[int, int, int, int] | None = None,
    ) -> None:
        if shadow is not None:
            for dy, row in enumerate(rows):
                for dx, ch in enumerate(row):
                    if ch == "1":
                        self.px(x0 + dx + 1, y0 + dy + 1, shadow)
                        self.px(x0 + dx, y0 + dy + 1, shadow)
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == "1":
                    col = hi if (hi is not None and dy <= 2) else fg
                    self.px(x0 + dx, y0 + dy, col)

    def text_kr(
        self,
        x0: int,
        y0: int,
        text: str,
        glyph_map: dict[str, list[str]],
        fg: tuple[int, int, int, int],
        shadow: tuple[int, int, int, int] | None = None,
        hi: tuple[int, int, int, int] | None = None,
        gap: int = 2,
    ) -> None:
        cx = x0
        for ch in text:
            rows = glyph_map[ch]
            self.bitmap(cx, y0, rows, fg=fg, shadow=shadow, hi=hi)
            cx += len(rows[0]) + gap

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata(self.buf)
        im.save(path)


# ---------------------------------------------------------------------------
# Shared architectural helpers (3/4 roofs, equipment, textured walls, windows)
# ---------------------------------------------------------------------------

def draw_parapet_roof(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    wall_ramp: list[tuple[int, int, int, int]],
    deck_style: str = "urethane",
) -> None:
    """Draw authentic 3/4 top-down flat roof with parapet thickness, inner shadows & cornice."""
    # Outer parapet boundary (material ramp dark, never pure black)
    c.rect(x0, y0, x1, y1, wall_ramp[1])
    c.vline(x0, y0, y1, wall_ramp[0])
    c.vline(x1, y0, y1, wall_ramp[0])
    c.hline(x0, x1, y0, wall_ramp[0])

    # Top parapet coping highlight (left & back catch top-left sun)
    c.hline(x0 + 1, x1 - 1, y0 + 1, wall_ramp[5])
    c.hline(x0 + 1, x1 - 1, y0 + 2, wall_ramp[4])
    c.vline(x0 + 1, y0 + 1, y1 - 3, wall_ramp[5])
    c.vline(x0 + 2, y0 + 2, y1 - 3, wall_ramp[3])
    c.vline(x1 - 1, y0 + 1, y1 - 3, wall_ramp[4])
    c.vline(x1 - 2, y0 + 2, y1 - 3, wall_ramp[2])

    # Coping stone joints along back & front parapet
    for jx in range(x0 + 10, x1 - 4, 12):
        c.px(jx, y0 + 1, wall_ramp[3])
        c.px(jx, y0 + 2, wall_ramp[2])

    # Recessed roof deck area
    dx0, dy0, dx1, dy1 = x0 + 3, y0 + 3, x1 - 3, y1 - 4
    if deck_style == "urethane":
        gr = R["green"]
        md = R["midori"]
        for y in range(dy0, dy1 + 1):
            for x in range(dx0, dx1 + 1):
                # Subtle urethane sheen gradient + fine texture
                rel = (x - dx0) * 2 + (y - dy0) * 3
                if y <= dy0 + 1 or x <= dx0 + 1:
                    col = gr[1]  # inner parapet shadow
                elif y == dy0 + 2 or x == dx0 + 2:
                    col = gr[2]
                else:
                    if (x - dx0) % 12 == 0 or (y - dy0) % 7 == 0:
                        col = md[3]
                    elif (x + y * 3) % 11 == 0:
                        col = gr[4]
                    elif rel < 42:
                        col = gr[3]
                    else:
                        col = md[4] if (x + y) % 5 == 0 else gr[2]
                c.px(x, y, col)
    elif deck_style == "concrete":
        pr = R["pavement"]
        for y in range(dy0, dy1 + 1):
            for x in range(dx0, dx1 + 1):
                if y <= dy0 + 1 or x <= dx0 + 1:
                    col = pr[1]
                elif (x - dx0) % 11 == 0 or (y - dy0) % 7 == 0:
                    col = pr[2]
                elif (x * 5 + y * 3) % 13 == 0:
                    col = pr[4]
                else:
                    col = pr[3]
                c.px(x, y, col)
    else:  # warm terrace tile
        sr = R["stone"]
        for y in range(dy0, dy1 + 1):
            for x in range(dx0, dx1 + 1):
                if y <= dy0 + 1 or x <= dx0 + 1:
                    col = sr[1]
                elif (x - dx0) % 8 == 0 or (y - dy0) % 6 == 0:
                    col = sr[2]
                elif ((x - dx0) // 8 + (y - dy0) // 6) % 2 == 0:
                    col = sr[4]
                else:
                    col = sr[3]
                c.px(x, y, col)

    # Corner roof drain grates
    c.rect(dx0 + 1, dy1 - 1, dx0 + 2, dy1, R["kuro"][1])
    c.rect(dx1 - 2, dy1 - 1, dx1 - 1, dy1, R["kuro"][1])

    # Front parapet wall + projecting cornice
    c.hline(x0 + 1, x1 - 1, y1 - 3, wall_ramp[2])
    c.hline(x0 - 1, x1 + 1, y1 - 2, wall_ramp[0])
    c.hline(x0 - 1, x1 + 1, y1 - 1, wall_ramp[6])
    c.hline(x0 - 1, x1 + 1, y1, wall_ramp[3])
    for jx in range(x0 + 8, x1 - 2, 12):
        c.px(jx, y1 - 1, wall_ramp[4])
        c.px(jx, y1, wall_ramp[2])


def draw_water_tank(c: Canvas, x0: int, y0: int, ramp: list[tuple[int, int, int, int]]) -> None:
    """Cylindrical Korean rooftop water tank (13x18) on steel frame with cast shadow."""
    st = R["steel"]
    sh = R["kuro"][1]
    # Cast shadow on roof deck to bottom-right
    c.rect(x0 + 3, y0 + 13, x0 + 15, y0 + 18, sh)
    c.rect(x0 + 12, y0 + 7, x0 + 15, y0 + 14, sh)

    # Steel stand legs
    for lx in (x0 + 2, x0 + 5, x0 + 8, x0 + 10):
        c.vline(lx, y0 + 13, y0 + 17, st[1])
    c.hline(x0 + 1, x0 + 11, y0 + 14, st[2])
    c.hline(x0 + 1, x0 + 11, y0 + 16, st[0])

    # Tank dome cap
    c.hline(x0 + 4, x0 + 8, y0, ramp[0])
    c.hline(x0 + 2, x0 + 10, y0 + 1, ramp[0])
    c.hline(x0 + 3, x0 + 9, y0 + 1, ramp[5])
    c.hline(x0 + 1, x0 + 11, y0 + 2, ramp[4])
    c.px(x0 + 1, y0 + 2, ramp[0])
    c.px(x0 + 11, y0 + 2, ramp[0])

    # Cylindrical body with vertical highlight & horizontal reinforcement ribs
    for y in range(y0 + 3, y0 + 13):
        is_rib = (y - y0) in (5, 8, 11)
        for dx in range(13):
            x = x0 + dx
            if dx in (0, 12):
                col = ramp[0]
            elif dx in (1, 2):
                col = ramp[4] if not is_rib else ramp[3]
            elif dx in (3, 4):
                col = ramp[5] if not is_rib else ramp[4]
            elif dx in (5, 6, 7):
                col = ramp[3] if not is_rib else ramp[2]
            elif dx in (8, 9):
                col = ramp[2] if not is_rib else ramp[1]
            else:
                col = ramp[1]
            c.px(x, y, col)
    c.hline(x0 + 1, x0 + 11, y0 + 13, ramp[0])
    # Water level gauge tube on side
    c.vline(x0 + 9, y0 + 4, y0 + 11, R["coolwhite"][5])
    c.vline(x0 + 9, y0 + 7, y0 + 11, R["yellow"][4])


def draw_ac_unit(c: Canvas, x0: int, y0: int, w: int = 11, h: int = 8) -> None:
    """Outdoor AC condenser unit with dark fan grille, panel & shadow."""
    cw = R["coolwhite"]
    kr = R["kuro"]
    # Shadow
    c.rect(x0 + 2, y0 + 2, x0 + w + 1, y0 + h + 1, kr[1])
    # Body
    c.rect(x0, y0, x0 + w - 1, y0 + h - 1, cw[4])
    c.box(x0, y0, x0 + w - 1, y0 + h - 1, kr[2])
    c.hline(x0 + 1, x0 + w - 2, y0 + 1, cw[5])
    c.hline(x0 + 1, x0 + w - 2, y0 + h - 2, cw[2])
    # Circular fan grille on left
    fx, fy = x0 + 2, y0 + 2
    c.rect(fx, fy, fx + 4, fy + 4, kr[1])
    c.px(fx, fy, cw[3])
    c.px(fx + 4, fy, cw[3])
    c.px(fx, fy + 4, cw[3])
    c.px(fx + 4, fy + 4, cw[3])
    c.px(fx + 2, fy + 2, cw[2])
    # Side vent slots & badge
    if w >= 10:
        c.px(x0 + w - 3, y0 + 2, R["blue"][3])
        c.hline(x0 + w - 3, x0 + w - 2, y0 + 4, cw[1])
        c.hline(x0 + w - 3, x0 + w - 2, y0 + 5, cw[1])
    # Feet
    c.px(x0 + 1, y0 + h, kr[0])
    c.px(x0 + w - 2, y0 + h, kr[0])


def draw_room_window(
    c: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    frame_ramp: list[tuple[int, int, int, int]],
    variant: int = 0,
) -> None:
    """Detailed residential/gosiwon/study window with inner reveal, frame, sill & interior."""
    # Outer dark border & bright sill
    c.box(x0, y0, x0 + w - 1, y0 + h - 1, frame_ramp[1])
    c.hline(x0 - 1, x0 + w, y0 + h - 1, frame_ramp[5])
    c.hline(x0 - 1, x0 + w, y0 + h, frame_ramp[0])  # under-sill shadow
    # Inner sash frame
    c.box(x0 + 1, y0 + 1, x0 + w - 2, y0 + h - 2, frame_ramp[4])

    ix0, iy0, ix1, iy1 = x0 + 2, y0 + 2, x0 + w - 3, y0 + h - 3
    iw = ix1 - ix0 + 1
    mid_x = ix0 + iw // 2

    if variant == 0:
        # Warm lit room with curtain on left & tiny study desk/lamp
        c.rect(ix0, iy0, ix1, iy1, R["cream"][5])
        c.hline(ix0, ix1, iy0, R["cream"][3])  # top reveal shadow
        c.px(ix0 + iw - 2, iy0 + 1, R["yellow"][5])  # ceiling light
        c.rect(ix0, iy0 + 1, ix0 + 2, iy1, R["orange"][4])  # warm curtain
        c.vline(ix0 + 2, iy0 + 1, iy1, R["orange"][2])
        c.rect(mid_x + 1, iy1 - 2, ix1, iy1, R["cedar"][3])  # desk
        c.px(ix1 - 1, iy1 - 3, R["foliage"][4])  # tiny desk plant
    elif variant == 1:
        # Evening blue-tinted glass with diagonal reflection & half blinds
        gl = R["glass"]
        for y in range(iy0, iy1 + 1):
            for x in range(ix0, ix1 + 1):
                d = (x - ix0) + (y - iy0)
                if y <= iy0 + 2 and (y - iy0) % 2 == 0:
                    col = R["coolwhite"][3]  # venetian blind slats
                elif d in (3, 4):
                    col = gl[5]
                elif d == 5:
                    col = gl[4]
                else:
                    col = gl[1] if y < (iy0 + iy1) // 2 else gl[2]
                c.px(x, y, col)
    elif variant == 2:
        # Study room with wooden bookshelf & blue monitor/curtain
        c.rect(ix0, iy0, ix1, iy1, R["cream"][4])
        c.hline(ix0, ix1, iy0, R["cream"][2])
        c.rect(ix0, iy0 + 2, ix0 + 2, iy1, R["cedar"][3])
        c.px(ix0 + 1, iy0 + 3, R["blue"][4])
        c.px(ix0 + 1, iy0 + 5, R["red"][4])
        c.rect(ix1 - 2, iy0 + 1, ix1, iy1, R["teal"][3])
        c.rect(mid_x - 1, iy1 - 1, mid_x + 1, iy1, R["wood"][3])
    else:
        # Half-open sliding window with dark screen on right & warm glow on left
        c.rect(ix0, iy0, mid_x, iy1, R["yellow"][5])
        c.hline(ix0, mid_x, iy0, R["yellow"][3])
        c.rect(ix0 + 1, iy1 - 2, mid_x - 1, iy1, R["wood"][4])
        for y in range(iy0, iy1 + 1):
            for x in range(mid_x + 1, ix1 + 1):
                c.px(x, y, R["kuro"][2] if (x + y) % 2 == 0 else R["glass"][1])

    # Center sliding sash mullion
    c.vline(mid_x, iy0, iy1, frame_ramp[3])


def draw_double_glass_door(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    frame_ramp: list[tuple[int, int, int, int]],
    warm_lobby: bool = False,
) -> None:
    """Framed Korean 1F double glass entrance door with transom, reflections & handles."""
    c.rect(x0, y0, x1, y1, frame_ramp[1])
    c.box(x0, y0, x1, y1, frame_ramp[0])
    c.box(x0 + 1, y0 + 1, x1 - 1, y1 - 1, frame_ramp[5])

    # Transom window at top
    ty1 = y0 + 4
    c.hline(x0 + 1, x1 - 1, ty1, frame_ramp[4])
    for x in range(x0 + 2, x1 - 1):
        c.vline(x, y0 + 2, ty1 - 1, R["cream"][5] if warm_lobby else R["glass"][3])

    mid = (x0 + x1) // 2
    c.vline(mid, ty1, y1 - 1, frame_ramp[4])
    c.vline(mid + 1, ty1, y1 - 1, frame_ramp[1])

    # Left and right glass door leaves
    for lx0, lx1 in ((x0 + 2, mid - 1), (mid + 2, x1 - 2)):
        c.box(lx0, ty1 + 1, lx1, y1 - 2, frame_ramp[3])
        for y in range(ty1 + 2, y1 - 2):
            for x in range(lx0 + 1, lx1):
                d = (x - lx0) + (y - ty1)
                if warm_lobby:
                    if y <= ty1 + 4 and abs(x - (lx0 + lx1) // 2) <= 1:
                        col = R["yellow"][5]  # lobby chandelier glow
                    elif d in (5, 6):
                        col = R["cream"][6]
                    elif y > y1 - 6:
                        col = R["cedar"][4]
                    else:
                        col = R["orange"][4] if (x + y) % 5 == 0 else R["cream"][4]
                else:
                    if d in (4, 5, 11):
                        col = R["glass"][6]
                    elif d in (6, 12):
                        col = R["glass"][4]
                    elif y > y1 - 6:
                        col = R["glass"][2]
                    else:
                        col = R["glass"][1]
                c.px(x, y, col)

    # Vertical stainless push handles
    hy0 = (ty1 + y1) // 2 - 2
    c.vline(mid - 2, hy0, hy0 + 4, R["white"][6])
    c.vline(mid + 3, hy0, hy0 + 4, R["white"][6])
    # Kickplate & threshold step
    c.hline(x0 + 2, x1 - 2, y1 - 2, frame_ramp[3])
    c.hline(x0 - 1, x1 + 1, y1, R["concrete"][5])


# ---------------------------------------------------------------------------
# 1. mc-bld-kr-gosiwon-A.png (64x112, 4x7 tiles)
# ---------------------------------------------------------------------------

def build_gosiwon_a() -> Canvas:
    c = Canvas(64, 112)
    cr = R["cream"]
    st = R["stone"]

    # 3/4 Green urethane roof (y=4..27) + blue water tank protruding at y=1..20
    draw_parapet_roof(c, 2, 4, 61, 27, R["concrete"], deck_style="urethane")
    draw_water_tank(c, 7, 1, R["blue"])
    draw_ac_unit(c, 43, 9, w=11, h=8)
    # Small roof exhaust hood
    c.rect(28, 8, 34, 15, R["steel"][3])
    c.box(28, 8, 34, 15, R["steel"][1])
    c.hline(27, 35, 8, R["steel"][5])
    c.rect(30, 15, 37, 17, R["kuro"][1])  # shadow

    # Main 4-story buff ceramic-tile facade (y=28..89)
    for y in range(28, 90):
        for x in range(2, 62):
            if x in (2, 61):
                col = st[0]
            elif y == 28:
                col = st[1]  # under-cornice shadow
            elif x == 3:
                col = cr[5]  # left sunlight edge
            elif x >= 59:
                col = cr[2]  # right shade edge
            else:
                if y % 4 == 0:
                    col = cr[2]
                elif (x + (y // 4) * 3) % 7 == 0:
                    col = cr[2]
                elif (x * 3 + y) % 11 == 0:
                    col = cr[4]
                else:
                    col = cr[3]
            c.px(x, y, col)

    # Left vertical rainwater drainpipe (x=4..5)
    c.vline(4, 28, 89, R["concrete"][5])
    c.vline(5, 28, 89, R["concrete"][2])
    for py in (36, 48, 60, 72, 84):
        c.hline(4, 5, py, R["steel"][1])

    # 4F compact gosiwon room windows (y=30..40)
    win_xs = (8, 21, 34, 47)
    for idx, wx in enumerate(win_xs):
        draw_room_window(c, wx, 30, 11, 10, R["coolwhite"], variant=idx % 4)

    # Crisp Korean signboard between 3F-4F: "원룸텔" on royal blue banner (y=42..56)
    bl = R["blue"]
    nv = R["navy"]
    c.rect(2, 42, 61, 56, nv[0])
    c.box(3, 43, 60, 55, R["coolwhite"][5])
    for y in range(44, 55):
        band = bl[3] if y < 47 else (bl[2] if y < 52 else bl[1])
        c.hline(4, 59, y, band)
    # Tiny house/key emblem on left of banner (x=6..13, y=45..53)
    for dy, row in enumerate([
        "...11...",
        "..1111..",
        ".111111.",
        "11111111",
        ".11..11.",
        ".11..11.",
        ".111111.",
        "........",
    ]):
        for dx, ch in enumerate(row):
            if ch == "1":
                c.px(6 + dx, 45 + dy, R["yellow"][5])
                c.px(6 + dx, 46 + dy, nv[0] if row[dx] != "1" else R["yellow"][5])
    c.text_kr(
        18, 44, "원룸텔", GLYPHS_9X11,
        fg=R["white"][6], shadow=nv[0], hi=R["coolwhite"][5], gap=3,
    )

    # 3F compact gosiwon room windows (y=58..68)
    for idx, wx in enumerate(win_xs):
        draw_room_window(c, wx, 58, 11, 10, R["coolwhite"], variant=(idx + 2) % 4)

    # 2F copy shop windows (y=70..78) showing copier & colored paper stacks
    for wx0, wx1 in ((8, 31), (35, 58)):
        c.box(wx0, 70, wx1, 78, R["steel"][1])
        c.rect(wx0 + 1, 71, wx1 - 1, 77, R["cream"][5])
        c.hline(wx0 + 1, wx1 - 1, 71, R["cream"][3])
        if wx0 == 8:
            # Commercial copier machine + cyan lid
            c.rect(11, 73, 19, 77, R["coolwhite"][4])
            c.hline(11, 19, 73, R["blue"][3])
            c.rect(13, 75, 17, 76, R["kuro"][2])
            # Stacked paper reams
            c.rect(22, 74, 25, 77, R["white"][6])
            c.rect(26, 73, 29, 77, R["yellow"][4])
        else:
            # Binding shelves & colored paper stacks
            c.rect(38, 73, 42, 77, R["pink"][4])
            c.rect(44, 74, 48, 77, R["teal"][4])
            c.rect(50, 72, 55, 77, R["cedar"][3])

    # 2F copy shop banner: "복사" (y=79..89)
    c.rect(3, 79, 60, 89, R["kuro"][0])
    c.box(4, 79, 59, 89, R["yellow"][4])
    for y in range(80, 89):
        c.hline(5, 58, y, R["yellow"][5] if y < 84 else R["orange"][4])
    # Stacked paper icon on left (x=8..16)
    c.rect(8, 82, 15, 87, R["kuro"][1])
    c.rect(7, 81, 14, 86, R["white"][6])
    c.hline(8, 13, 83, R["blue"][3])
    c.hline(8, 12, 85, R["red"][3])
    c.text_kr(
        21, 80, "복사", GLYPHS_9X9,
        fg=R["kuro"][0], shadow=R["white"][6], gap=4,
    )
    # Right accent stripes on copy banner
    c.rect(47, 82, 55, 83, R["blue"][3])
    c.rect(47, 85, 53, 86, R["red"][3])

    # 1F granite base facade (y=90..111) with glass entrance door at dx=1..2 (x=20..43) & mailboxes
    c.hline(2, 61, 90, R["pavement"][5])
    for y in range(91, 110):
        for x in range(2, 62):
            if x in (2, 61):
                col = R["pavement"][0]
            elif y % 5 == 0 or (x + (y // 5) * 4) % 9 == 0:
                col = R["pavement"][1]
            else:
                col = R["pavement"][2] if x < 54 else R["pavement"][1]
            c.px(x, y, col)

    # Entrance canopy & double glass door spanning dx=1..2 (x=20..43)
    c.rect(18, 90, 45, 92, R["steel"][5])
    c.hline(18, 45, 92, R["steel"][1])
    draw_double_glass_door(c, 20, 93, 43, 109, R["steel"], warm_lobby=False)
    # Digital doorlock keypad beside door
    c.rect(45, 99, 47, 103, R["kuro"][0])
    c.px(46, 100, R["teal"][4])

    # Wall-mounted mailbox bank on left (x=5..17, y=94..104) + red postbox slot
    c.rect(5, 94, 17, 104, R["steel"][1])
    c.box(5, 94, 17, 104, R["steel"][5])
    for mr in range(3):
        for mc in range(3):
            mx, my = 7 + mc * 3, 96 + mr * 3
            c.rect(mx, my, mx + 1, my + 1, R["steel"][4])
            if (mr + mc) % 2 == 0:
                c.px(mx, my, R["white"][6])  # mail peeking out
    # Red Korea Post mini wall box + gas meter & green planter on right
    c.rect(49, 94, 57, 101, R["steel"][3])
    c.box(49, 94, 57, 101, R["steel"][1])
    c.rect(51, 96, 55, 98, R["glass"][5])
    c.rect(48, 104, 58, 106, R["foliage"][3])
    c.hline(49, 57, 103, R["foliage"][5])
    c.rect(48, 107, 58, 109, R["stone"][4])

    # Ground plinth & grounding shadow (y=110..111)
    c.hline(2, 61, 110, R["pavement"][4])
    c.hline(19, 44, 110, R["concrete"][6])
    c.hline(1, 62, 111, R["kuro"][0])
    return c


# ---------------------------------------------------------------------------
# 2. mc-bld-kr-gosiwon-B.png (64x112, 4x7 tiles)
# ---------------------------------------------------------------------------

def build_gosiwon_b() -> Canvas:
    c = Canvas(64, 112)
    ib = R["ibushi"]

    # Main building spans x=2..54; right side x=55..62 holds projecting vertical signboard!
    draw_parapet_roof(c, 2, 4, 54, 27, ib, deck_style="concrete")

    # Rooftop penthouse stairwell on back-right (x=37..50, y=1..17)
    c.rect(39, 13, 52, 19, R["kuro"][1])  # cast shadow
    c.rect(37, 2, 50, 17, ib[5])
    c.box(37, 2, 50, 17, ib[1])
    c.hline(36, 51, 1, R["tile"][4])
    c.hline(36, 51, 2, R["tile"][1])
    c.rect(41, 6, 46, 16, R["steel"][2])
    c.box(41, 6, 46, 16, R["steel"][0])
    c.px(45, 11, R["white"][6])

    # Twin AC units on left roof + wooden rest bench on front-center roof
    draw_ac_unit(c, 6, 6, w=10, h=8)
    draw_ac_unit(c, 18, 6, w=10, h=8)
    # Wooden rooftop bench (x=15..32, y=17..22)
    c.rect(16, 21, 34, 23, R["kuro"][1])
    c.hline(15, 32, 17, R["cedar"][5])
    c.hline(15, 32, 18, R["cedar"][3])
    c.hline(15, 32, 20, R["cedar"][4])
    for lx in (16, 23, 31):
        c.vline(lx, 21, 22, R["kuro"][0])

    # Speckled cool granite ashlar facade (x=2..54, y=28..88)
    for y in range(28, 89):
        for x in range(2, 55):
            if x in (2, 54):
                col = ib[0]
            elif y == 28:
                col = ib[1]
            elif x == 3:
                col = ib[6]
            elif x >= 52:
                col = ib[3]
            else:
                if y % 6 == 0 or (x + (y // 6) * 5) % 11 == 0:
                    col = ib[3]
                elif (x * 7 + y * 3) % 13 == 0:
                    col = ib[6]
                elif (x + y) % 4 == 0:
                    col = ib[5]
                else:
                    col = ib[4]
            c.px(x, y, col)

    # 4F studytel windows (y=30..40)
    for idx, wx in enumerate((6, 18, 30, 42)):
        draw_room_window(c, wx, 30, 10, 10, R["steel"], variant=(idx + 1) % 4)

    # 3F-4F warm yellow Korean signboard: "고시텔" (y=42..56)
    yl = R["yellow"]
    c.rect(2, 42, 54, 56, R["wood"][0])
    c.box(3, 43, 53, 55, R["orange"][4])
    for y in range(44, 55):
        c.hline(4, 52, y, yl[5] if y < 48 else (yl[4] if y < 53 else yl[3]))
    # Warm study lamp emblem on left (x=6..12, y=45..53)
    for dy, row in enumerate([
        "..111..",
        ".11111.",
        "1111111",
        "...1...",
        "...1...",
        ".11111.",
    ]):
        for dx, ch in enumerate(row):
            if ch == "1":
                c.px(6 + dx, 46 + dy, R["wood"][1])
    c.text_kr(
        16, 44, "고시텔", GLYPHS_9X11,
        fg=R["kuro"][0], shadow=R["cream"][6], gap=3,
    )

    # Projecting vertical side signboard on right (x=55..62, y=33..74)
    c.hline(54, 56, 37, R["steel"][2])  # steel mounting brackets
    c.hline(54, 56, 69, R["steel"][2])
    c.rect(56, 33, 62, 74, R["kuro"][0])
    c.box(56, 33, 62, 74, R["steel"][5])
    c.rect(57, 34, 61, 73, yl[4])
    c.hline(57, 61, 34, yl[5])
    c.bitmap(57, 36, GLYPHS_MINI_5["고"], fg=R["kuro"][0])
    c.bitmap(57, 44, GLYPHS_MINI_5["시"], fg=R["kuro"][0])
    c.bitmap(57, 53, GLYPHS_MINI_5["텔"], fg=R["kuro"][0])
    c.rect(57, 67, 61, 72, R["navy"][2])
    c.hline(58, 60, 69, R["white"][6])
    c.hline(58, 60, 71, yl[5])

    # 3F studytel room windows (y=58..68)
    for idx, wx in enumerate((6, 18, 30, 42)):
        draw_room_window(c, wx, 58, 10, 10, R["steel"], variant=idx % 4)

    # 2F study room windows (y=71..85) showing wooden reading carrels & desk lamps
    for wx0, wx1 in ((6, 20), (22, 36), (38, 51)):
        c.box(wx0, 71, wx1, 85, R["steel"][1])
        c.hline(wx0 - 1, wx1 + 1, 85, R["steel"][5])
        c.rect(wx0 + 1, 72, wx1 - 1, 84, R["cream"][5])
        c.hline(wx0 + 1, wx1 - 1, 72, R["cream"][3])
        # Carrel partitions & study lamps inside
        for cx in range(wx0 + 3, wx1 - 2, 4):
            c.vline(cx, 77, 84, R["cedar"][2])
            c.rect(cx + 1, 80, min(cx + 2, wx1 - 2), 84, R["cedar"][4])
            c.px(cx + 1, 75, R["yellow"][5])
        c.rect(wx1 - 3, 80, wx1 - 2, 84, R["foliage"][4])

    # 1F charcoal granite base (y=89..111) with glass entrance door at dx=2 (x=31..48)
    c.hline(2, 54, 89, R["steel"][5])
    for y in range(90, 110):
        for x in range(2, 55):
            if x in (2, 54):
                col = R["kuro"][0]
            elif y % 5 == 0 or (x + (y // 5) * 4) % 10 == 0:
                col = R["kuro"][1]
            else:
                col = R["kuro"][2] if (x + y) % 7 != 0 else R["kuro"][3]
            c.px(x, y, col)

    # Glass entrance door squarely on dx=2 (x=31..48, center=39.5 in tile 2 [32..47])
    c.rect(30, 90, 49, 92, R["steel"][5])
    draw_double_glass_door(c, 31, 92, 48, 109, R["steel"], warm_lobby=True)

    # Left 1F illuminated vacancy/directory display case & planter (x=6..27)
    c.rect(6, 93, 26, 104, R["steel"][4])
    c.box(6, 93, 26, 104, R["kuro"][0])
    c.rect(8, 95, 24, 102, R["cream"][6])
    c.rect(9, 96, 15, 98, R["blue"][3])
    c.rect(17, 96, 23, 98, R["yellow"][4])
    c.hline(9, 22, 100, R["kuro"][2])
    c.hline(9, 19, 101, R["orange"][4])
    # Evergreen planter box below directory
    c.rect(6, 105, 26, 107, R["foliage"][3])
    c.hline(7, 25, 105, R["foliage"][5])
    c.rect(6, 108, 26, 109, R["stone"][4])

    c.hline(2, 54, 110, ib[4])
    c.hline(30, 49, 110, R["concrete"][6])
    c.hline(1, 55, 111, R["kuro"][0])
    return c


# ---------------------------------------------------------------------------
# 3. mc-bld-kr-officetel-A.png (80x144, 5x9 tiles)
# ---------------------------------------------------------------------------

def build_officetel_a() -> Canvas:
    c = Canvas(80, 144)
    cw = R["coolwhite"]
    kw = R["kawara"]
    tl = R["tile"]
    gl = R["glass"]

    # Flat mechanical roof (y=4..36, ~25% of 144px height)
    draw_parapet_roof(c, 2, 4, 77, 36, kw, deck_style="concrete")

    # Left-back cooling tower (x=8..26, y=2..24)
    c.rect(12, 18, 30, 26, R["kuro"][1])  # shadow
    c.rect(8, 5, 26, 23, cw[4])
    c.box(8, 5, 26, 23, kw[1])
    # Top fan deck & dark circular intake fan
    c.rect(10, 2, 24, 6, cw[5])
    c.box(10, 2, 24, 6, kw[1])
    c.rect(13, 3, 21, 5, R["kuro"][1])
    c.hline(15, 19, 4, kw[4])
    # Vertical cooling tower intake louvers & ribs
    for lx in range(10, 25, 3):
        c.vline(lx, 7, 21, cw[2])
    for ly in (10, 15, 20):
        c.hline(9, 25, ly, kw[3])
    # Chilled-water pipe running across roof
    c.hline(26, 36, 19, R["steel"][4])
    c.hline(26, 36, 20, R["steel"][1])

    # Center elevator penthouse (x=35..52, y=3..21)
    c.rect(38, 16, 56, 23, R["kuro"][1])
    c.rect(35, 3, 52, 20, kw[5])
    c.box(35, 3, 52, 20, kw[1])
    c.hline(34, 53, 3, cw[5])
    c.rect(41, 9, 46, 19, R["steel"][2])
    c.box(41, 9, 46, 19, kw[0])
    c.px(45, 14, cw[5])

    # Right rooftop vent bank & AC condensers
    draw_ac_unit(c, 57, 7, w=13, h=8)
    draw_ac_unit(c, 57, 19, w=13, h=8)
    # Twin exhaust mushroom vents on front-left roof
    for vx in (12, 23):
        c.rect(vx + 1, 29, vx + 6, 31, R["kuro"][1])
        c.rect(vx + 1, 26, vx + 4, 30, R["steel"][3])
        c.hline(vx, vx + 5, 25, R["steel"][5])
        c.hline(vx, vx + 5, 26, R["steel"][1])

    # 6-story facade: 5 curtain-wall upper stories (2F..6F, y=37..116) + 1F granite lobby (y=117..143)
    c.rect(2, 37, 77, 116, kw[1])
    # Outer vertical stone piers & 4 intermediate vertical stone mullions -> 5 bays
    mullion_xs = [(2, 5), (18, 19), (33, 34), (45, 46), (60, 61), (74, 77)]
    for mx0, mx1 in mullion_xs:
        for x in range(mx0, mx1 + 1):
            if x in (2, 77):
                col = kw[0]
            elif x == mx0:
                col = cw[5]
            else:
                col = cw[3] if x < 70 else cw[2]
            c.vline(x, 37, 116, col)

    # 5 upper curtain-wall stories (16px per story: 3px spandrel + 13px tinted glass)
    bays = [(6, 17), (20, 32), (35, 44), (47, 59), (62, 73)]
    for floor_idx in range(5):
        fy0 = 37 + floor_idx * 16
        # Spandrel band between floors
        c.hline(6, 73, fy0, kw[0])
        c.hline(6, 73, fy0 + 1, tl[2])
        c.hline(6, 73, fy0 + 2, tl[1])
        gy0, gy1 = fy0 + 3, fy0 + 15

        for b_idx, (bx0, bx1) in enumerate(bays):
            mid = (bx0 + bx1) // 2
            warm_unit = (floor_idx * 3 + b_idx * 2) % 5 == 1
            vent_on_left = (floor_idx + b_idx) % 2 == 0

            for y in range(gy0, gy1 + 1):
                for x in range(bx0, bx1 + 1):
                    # Curtain-wall diagonal sky reflection + subtle interior life
                    diag = (x + y) % 19
                    if warm_unit and y >= gy0 + 4 and x not in (bx0, bx1, mid):
                        col = R["cream"][4] if y < gy1 - 2 else R["cedar"][4]
                    elif diag in (0, 1):
                        col = gl[5]
                    elif diag in (2, 3):
                        col = gl[4]
                    elif y <= gy0 + 1:
                        col = gl[1]
                    elif (x + floor_idx) % 4 == 0:
                        col = tl[3]
                    else:
                        col = gl[2] if y < (gy0 + gy1) // 2 else gl[3]
                    c.px(x, y, col)

            # Center sub-mullion inside bay
            c.vline(mid, gy0, gy1, kw[2])
            # Alternating openable silver project/vent pane!
            vx0, vx1 = (bx0, mid - 1) if vent_on_left else (mid + 1, bx1)
            vy0, vy1 = gy0 + 1, gy0 + 6
            c.box(vx0, vy0, vx1, vy1, cw[4])
            if (floor_idx + b_idx) % 3 == 0:
                # Slightly propped open awning vent showing dark bottom gap
                c.hline(vx0 + 1, vx1 - 1, vy1, R["kuro"][0])
                c.hline(vx0 + 1, vx1 - 1, vy0 + 1, gl[6])

    # 1F Monumental Granite Lobby (y=117..143) with centered double glass doors at dx=2 (x=30..49)
    st = R["stone"]
    c.hline(1, 78, 117, st[6])
    c.hline(1, 78, 118, st[3])
    c.hline(2, 77, 119, st[1])
    for y in range(120, 142):
        for x in range(2, 78):
            if x in (2, 77):
                col = st[0]
            elif y % 5 == 0 or (x + (y // 5) * 6) % 12 == 0:
                col = st[3]
            elif x <= 4:
                col = st[6]
            elif x >= 74:
                col = st[3]
            else:
                col = st[5] if (x + y) % 5 != 0 else st[4]
            c.px(x, y, col)

    # Projecting stainless & charcoal lobby canopy over central entrance (x=24..55, y=119..123)
    c.rect(24, 119, 55, 122, R["kuro"][2])
    c.hline(23, 56, 119, cw[5])
    c.hline(24, 55, 122, R["kuro"][0])
    # Warm architectural downlights under canopy
    for lx in (28, 36, 43, 51):
        c.hline(lx, lx + 1, 123, R["yellow"][5])

    # Centered double glass lobby doors at dx=2 (x=30..49, centered on x=40 in tile 2 [32..47])
    draw_double_glass_door(c, 30, 124, 49, 141, R["steel"], warm_lobby=True)

    # Flanking tall lobby sidelight windows + manicured boxwood planters
    for wx0, wx1 in ((9, 24), (55, 70)):
        c.box(wx0, 123, wx1, 136, R["kuro"][1])
        c.box(wx0 + 1, 124, wx1 - 1, 135, R["steel"][4])
        for y in range(125, 135):
            for x in range(wx0 + 2, wx1 - 1):
                if y <= 126:
                    col = R["cream"][5]
                elif (x + y) % 7 == 0:
                    col = R["cream"][6]
                else:
                    col = R["cream"][3] if y > 131 else R["cream"][4]
                c.px(x, y, col)
        c.vline((wx0 + wx1) // 2, 124, 135, R["steel"][3])
        # Boxwood hedge & granite planter box
        c.rect(wx0, 136, wx1, 138, R["foliage"][3])
        c.hline(wx0 + 1, wx1 - 1, 136, R["foliage"][5])
        for gx in range(wx0 + 2, wx1 - 1, 3):
            c.px(gx, 137, R["foliage"][4])
        c.rect(wx0 - 1, 139, wx1 + 1, 141, st[3])
        c.hline(wx0 - 1, wx1 + 1, 139, st[5])

    # Wide granite lobby steps & ground shadow (y=142..143)
    c.hline(2, 77, 142, R["pavement"][3])
    c.hline(27, 52, 141, st[6])
    c.hline(26, 53, 142, st[4])
    c.hline(1, 78, 143, R["kuro"][0])
    return c


# ---------------------------------------------------------------------------
# 4. mc-bld-kr-officetel-B.png (80x144, 5x9 tiles)
# ---------------------------------------------------------------------------

def build_officetel_b() -> Canvas:
    c = Canvas(80, 144)
    cr = R["cream"]
    kr = R["kuro"]
    ch = R["cha"]
    fl = R["foliage"]

    # Two-tone roof terrace (y=4..36): warm stone left/center + charcoal right wing
    draw_parapet_roof(c, 2, 4, 77, 36, R["stone"], deck_style="terrace")
    # Charcoal accent coping on right wing (x=55..77)
    c.hline(55, 77, 5, kr[4])
    c.hline(55, 77, 35, kr[4])
    c.hline(55, 77, 36, kr[2])

    # Rooftop stairwell hatch (x=27..42, y=2..16)
    c.rect(30, 12, 45, 18, kr[1])
    c.rect(27, 2, 42, 16, cr[5])
    c.box(27, 2, 42, 16, R["stone"][1])
    c.hline(26, 43, 2, cr[6])
    c.rect(32, 6, 37, 15, ch[3])
    c.box(32, 6, 37, 15, ch[0])

    # Lush rooftop planter garden on left-front (x=7..36, y=17..30)
    c.rect(9, 26, 38, 31, kr[1])  # shadow
    c.rect(7, 24, 36, 29, R["cedar"][3])
    c.box(7, 24, 36, 29, R["wood"][1])
    c.hline(8, 35, 24, R["cedar"][5])
    # Shrubs & small ornamental rooftop trees
    for x in range(8, 36):
        top = 18 if (x in range(11, 17) or x in range(25, 31)) else 20
        for y in range(top, 25):
            if y == top:
                col = fl[5] if x % 2 == 0 else fl[6]
            elif y == top + 1:
                col = fl[4]
            elif (x + y) % 3 == 0:
                col = fl[3]
            else:
                col = fl[2]
            c.px(x, y, col)

    # Rooftop AC bank on right (x=46..72, y=7..28) — 4 condensers in 2x2 bank
    draw_ac_unit(c, 46, 7, w=11, h=8)
    draw_ac_unit(c, 60, 7, w=11, h=8)
    draw_ac_unit(c, 46, 19, w=11, h=8)
    draw_ac_unit(c, 60, 19, w=11, h=8)

    # Two-tone 5 upper residential floors (2F..6F, y=37..115)
    # Left/center wing (x=2..54): warm beige travertine + bronze vertical louvers + recessed windows
    # Right wing (x=55..77): sleek charcoal cladding + tall modern slot windows
    for y in range(37, 116):
        for x in range(2, 55):
            if x == 2:
                col = R["stone"][0]
            elif y == 37:
                col = cr[1]
            elif x == 3:
                col = cr[6]
            else:
                col = cr[5] if (x + y // 4) % 6 != 0 else cr[4]
            c.px(x, y, col)
        for x in range(55, 78):
            if x in (55, 77):
                col = kr[0]
            elif y == 37:
                col = kr[1]
            elif x == 56:
                col = kr[4]
            else:
                col = kr[2] if (x + y // 5) % 7 != 0 else kr[3]
            c.px(x, y, col)

    # Floor slab bands + vertical louver panels & recessed residential windows
    for f_idx in range(5):
        fy0 = 38 + f_idx * 15
        c.hline(3, 54, fy0, cr[2])
        c.hline(3, 54, fy0 + 1, cr[6])
        c.hline(56, 76, fy0, kr[1])

        wy0, wy1 = fy0 + 3, fy0 + 13
        # 3 bays on warm beige wing: louver strip + recessed residential window
        for b_idx, bx0 in enumerate((6, 22, 38)):
            # Vertical bronze/wood architectural louver panel (4px wide)
            for lx in range(bx0, bx0 + 4):
                lcol = ch[4] if (lx - bx0) % 2 == 0 else ch[1]
                c.vline(lx, wy0, wy1, lcol)
            # Deeply recessed window (10px wide: bx0+4 .. bx0+13)
            wx0, wx1 = bx0 + 4, bx0 + 13
            c.hline(wx0, wx1, wy0, R["stone"][1])      # top deep reveal shadow
            c.vline(wx0, wy0, wy1, R["stone"][1])      # left deep reveal shadow
            c.vline(wx1, wy0, wy1, cr[6])              # right sunlit reveal
            draw_room_window(
                c, wx0 + 1, wy0 + 1, 8, 9, R["coolwhite"],
                variant=(f_idx + b_idx) % 4,
            )
            # Juliet glass/metal safety railing across lower half of recessed window
            c.hline(wx0 + 1, wx1 - 1, wy1 - 2, R["steel"][4])

        # Charcoal right wing: twin tall architectural windows (x=59..65, x=68..74)
        for rwx in (59, 68):
            c.box(rwx, wy0, rwx + 5, wy1, kr[0])
            lit = (f_idx + rwx) % 3 == 0
            for y in range(wy0 + 1, wy1):
                for x in range(rwx + 1, rwx + 5):
                    if lit:
                        col = cr[5] if y < wy1 - 2 else ch[4]
                    else:
                        col = R["glass"][4] if (x + y) % 6 == 0 else R["glass"][2]
                    c.px(x, y, col)
            c.hline(rwx, rwx + 5, wy1, kr[5])

    # 1F Commercial Arcade + Central Glass Lobby Entrance at dx=2 (y=116..143)
    c.hline(1, 78, 116, kr[5])
    c.hline(1, 78, 117, kr[1])
    for y in range(118, 142):
        for x in range(2, 78):
            if x in (2, 77):
                col = kr[0]
            elif 29 <= x <= 50:
                col = cr[5] if x not in (29, 50) else R["stone"][1]  # stone lobby portal
            else:
                col = kr[2] if y % 4 != 0 else kr[1]
            c.px(x, y, col)

    # Central glass lobby entrance at dx=2 (x=31..48, centered on x=39.5)
    c.rect(28, 117, 51, 120, kr[3])
    c.hline(28, 51, 117, cr[6])
    c.hline(28, 51, 120, kr[0])
    draw_double_glass_door(c, 31, 121, 48, 141, R["steel"], warm_lobby=True)

    # Left 1F arcade cafe storefront (x=4..27) with terracotta-and-cream striped awning
    for x in range(4, 28):
        stripe = ((x - 4) // 3) % 2 == 0
        for y in range(118, 124):
            if y == 123:
                col = R["brick"][4] if stripe else cr[5]
            elif y >= 121:
                col = R["brick"][3] if stripe else cr[4]
            else:
                col = R["brick"][4] if stripe else cr[6]
            c.px(x, y, col)
        if x % 3 == 0:
            c.px(x, 124, kr[0])  # scalloped awning shadow
    # Warm wood-framed bakery/cafe window
    c.rect(5, 125, 26, 139, ch[2])
    c.box(5, 125, 26, 139, ch[0])
    c.rect(7, 127, 24, 135, cr[5])
    c.px(11, 128, R["yellow"][5])
    c.px(19, 128, R["yellow"][5])
    c.rect(8, 132, 23, 135, ch[5])  # pastry counter
    c.rect(9, 131, 13, 132, R["orange"][4])
    c.rect(16, 131, 21, 132, R["yellow"][4])
    c.rect(5, 138, 12, 141, fl[3])
    c.hline(6, 11, 138, fl[5])

    # Right 1F arcade shop (x=52..75) with forest-green & cream striped awning
    md = R["midori"]
    for x in range(52, 76):
        stripe = ((x - 52) // 3) % 2 == 0
        for y in range(118, 124):
            if y >= 121:
                col = md[2] if stripe else cr[4]
            else:
                col = md[4] if stripe else cr[6]
            c.px(x, y, col)
    c.rect(53, 125, 74, 139, R["steel"][3])
    c.box(53, 125, 74, 139, kr[0])
    c.rect(55, 127, 72, 136, R["coolwhite"][5])
    for sy in (130, 133, 135):
        c.hline(56, 71, sy, R["teal"][3])
    c.rect(58, 128, 62, 129, R["pink"][4])
    c.rect(65, 128, 69, 129, R["blue"][4])

    c.hline(2, 77, 142, R["pavement"][4])
    c.hline(29, 50, 142, cr[6])
    c.hline(1, 78, 143, kr[0])
    return c


# ---------------------------------------------------------------------------
# 5. mc-bld-kr-conv-A.png (64x80, 4x5 tiles)
# ---------------------------------------------------------------------------

def build_conv_a() -> Canvas:
    c = Canvas(64, 80)
    tl = R["teal"]
    og = R["orange"]
    kn = R["kinari"]

    # 3/4 Green urethane flat roof (y=2..22, ~26% of 80px height) + AC condenser
    draw_parapet_roof(c, 2, 2, 61, 22, R["concrete"], deck_style="urethane")
    draw_ac_unit(c, 43, 5, w=12, h=8)
    # Small roof vent hood on left (x=10..17, y=6..14)
    c.rect(12, 11, 19, 15, R["kuro"][1])
    c.rect(10, 7, 16, 13, R["steel"][3])
    c.box(10, 7, 16, 13, R["steel"][1])
    c.hline(9, 17, 6, R["steel"][5])

    # 2F Warm residential tile/brick apartment floor (y=23..42)
    for y in range(23, 43):
        for x in range(2, 62):
            if x in (2, 61):
                col = kn[0]
            elif y == 23:
                col = kn[1]
            elif x == 3:
                col = kn[5]
            elif y % 4 == 0 or (x + (y // 4) * 3) % 7 == 0:
                col = kn[2]
            else:
                col = kn[3] if x < 58 else kn[2]
            c.px(x, y, col)

    # Rainwater pipe on left (x=4)
    c.vline(4, 23, 42, R["concrete"][5])
    c.vline(5, 23, 42, R["concrete"][2])

    # Two 2F apartment windows (x=9..27, x=35..53, y=25..39)
    draw_room_window(c, 9, 25, 19, 14, R["coolwhite"], variant=0)
    draw_room_window(c, 35, 25, 19, 14, R["coolwhite"], variant=3)
    # Wall-mounted 2F apartment mini AC on far right
    draw_ac_unit(c, 54, 31, w=7, h=7)

    # Fictional Teal & Orange Signband: "별빛편의" (y=43..56) — zero real chain colors!
    c.rect(1, 43, 62, 56, tl[0])
    c.hline(2, 61, 43, og[4])
    c.hline(2, 61, 44, R["cream"][6])
    for y in range(45, 54):
        c.hline(2, 61, y, tl[3] if y < 48 else (tl[2] if y < 52 else tl[1]))
    c.hline(2, 61, 54, og[4])
    c.hline(2, 61, 55, og[3])
    c.hline(2, 61, 56, R["white"][6])  # bright under-sign LED bar

    # Cute pixel yellow star icon on left (x=4..10, y=46..52)
    for dy, row in enumerate([
        "...1...",
        ".11111.",
        "..111..",
        ".11.11.",
        "1.....1",
    ]):
        for dx, ch in enumerate(row):
            if ch == "1":
                c.px(4 + dx + 1, 47 + dy + 1, tl[0])
                c.px(4 + dx, 47 + dy, R["yellow"][5])

    c.text_kr(
        13, 44, "별빛편의", GLYPHS_9X11,
        fg=R["white"][6], shadow=tl[0], hi=R["cream"][6], gap=2,
    )

    # 1F Illuminated Glass Storefront (y=57..79)
    c.rect(2, 57, 61, 78, R["kuro"][1])

    # Left storefront window (x=4..20, y=58..74): snack gondolas & window counter
    c.box(4, 58, 20, 74, R["steel"][3])
    c.rect(5, 59, 19, 73, R["cream"][6])
    c.hline(6, 18, 59, R["white"][6])
    # Snack shelves with colorful packages
    for sy, cols in (
        (62, (og[4], R["red"][4], R["yellow"][4], tl[4])),
        (66, (R["green"][4], og[5], R["pink"][4], R["blue"][4])),
    ):
        c.hline(6, 18, sy + 2, R["cedar"][3])
        for idx, col in enumerate(cols):
            c.rect(6 + idx * 3, sy, 7 + idx * 3, sy + 1, col)
    # Window eat-in bar counter
    c.hline(5, 19, 70, R["cedar"][5])
    c.rect(5, 71, 19, 73, R["cedar"][2])
    c.rect(4, 75, 20, 77, tl[2])  # teal kickplate

    # Right storefront window (x=43..59, y=58..74): bright upright drink coolers!
    c.box(43, 58, 59, 74, R["steel"][3])
    c.rect(44, 59, 58, 73, R["coolwhite"][5])
    c.vline(51, 59, 73, R["steel"][4])  # twin cooler doors
    for sy, row_cols in (
        (61, (R["blue"][4], tl[4], R["green"][4], og[4])),
        (65, (R["red"][4], R["yellow"][4], R["blue"][3], R["pink"][4])),
        (69, (tl[3], R["green"][3], og[4], R["blue"][4])),
    ):
        c.hline(45, 57, sy + 2, R["steel"][3])
        for idx, col in enumerate(row_cols):
            bx = 45 + idx * 3 + (1 if idx >= 2 else 0)
            c.rect(bx, sy, bx + 1, sy + 1, col)
    c.rect(43, 75, 59, 77, tl[2])

    # Sliding automatic glass door spanning dx=1..2 (x=21..42, y=58..77)
    c.rect(21, 58, 42, 60, R["kuro"][0])
    c.hline(23, 40, 59, R["steel"][5])  # automatic door sensor header
    c.px(31, 59, tl[4])
    c.box(21, 60, 42, 77, R["steel"][4])
    c.vline(31, 60, 77, R["steel"][3])
    c.vline(32, 60, 77, R["kuro"][1])
    for lx0, lx1 in ((22, 30), (33, 41)):
        for y in range(61, 77):
            for x in range(lx0, lx1 + 1):
                d = (x - lx0) + (y - 61)
                if y == 68:
                    col = tl[4] if x % 2 == 0 else og[4]  # safety waist band
                elif y <= 63:
                    col = R["cream"][6]  # bright store ceiling inside
                elif d in (5, 6, 12):
                    col = R["glass"][6]
                elif y >= 73:
                    col = R["cream"][4]
                else:
                    col = R["glass"][4] if (x + y) % 5 == 0 else R["cream"][5]
                c.px(x, y, col)

    # Dark entrance mat & sidewalk curb shadow (y=78..79)
    c.hline(2, 61, 78, R["pavement"][4])
    c.hline(23, 40, 78, R["kuro"][2])
    c.hline(1, 62, 79, R["kuro"][0])
    return c


# ---------------------------------------------------------------------------
# 6. mc-bld-kr-conv-B.png (80x80, 5x5 tiles)
# ---------------------------------------------------------------------------

def build_conv_b() -> Canvas:
    c = Canvas(80, 80)
    nv = R["navy"]
    yl = R["yellow"]
    cw = R["coolwhite"]

    # Grey parapet roof (y=2..22) with skylight hatch, vent & refrigeration AC bank
    draw_parapet_roof(c, 2, 2, 77, 22, R["pavement"], deck_style="concrete")
    # Rooftop skylight hatch on left (x=10..23, y=7..16)
    c.rect(12, 13, 25, 17, R["kuro"][1])
    c.rect(10, 7, 23, 15, R["steel"][4])
    c.box(10, 7, 23, 15, R["steel"][1])
    c.rect(12, 9, 21, 13, R["glass"][4])
    c.hline(12, 21, 9, R["glass"][6])
    # Stainless exhaust stack + twin refrigeration AC units
    c.rect(33, 4, 37, 15, R["steel"][4])
    c.vline(34, 4, 15, R["steel"][6])
    c.hline(32, 38, 4, R["steel"][2])
    c.rect(35, 13, 40, 16, R["kuro"][1])
    draw_ac_unit(c, 46, 5, w=12, h=8)
    draw_ac_unit(c, 60, 5, w=12, h=8)

    # 2F Corner commercial storage/office floor (y=23..42)
    for y in range(23, 43):
        for x in range(2, 78):
            if x in (2, 77):
                col = R["concrete"][0]
            elif x in (3, 4, 75, 76):
                # Corner stone quoins
                col = R["concrete"][5] if (y // 4) % 2 == 0 else R["concrete"][3]
            elif y == 23:
                col = cw[1]
            elif y % 5 == 0 or (x + (y // 5) * 5) % 10 == 0:
                col = cw[2]
            else:
                col = cw[3] if (x + y) % 6 != 0 else cw[4]
            c.px(x, y, col)

    # Three 2F storage/office windows (x=8..24, x=31..48, x=55..71, y=26..39)
    for idx, (wx0, wx1) in enumerate(((8, 24), (31, 48), (55, 71))):
        c.box(wx0, 26, wx1, 39, R["steel"][1])
        c.hline(wx0 - 1, wx1 + 1, 39, R["steel"][5])
        c.box(wx0 + 1, 27, wx1 - 1, 38, R["steel"][4])
        if idx == 0:
            # Storage room with stacked cardboard delivery cartons behind glass
            c.rect(wx0 + 2, 28, wx1 - 2, 37, R["cream"][3])
            c.rect(wx0 + 3, 32, wx0 + 8, 37, R["cedar"][4])
            c.box(wx0 + 3, 32, wx0 + 8, 37, R["wood"][2])
            c.rect(wx0 + 9, 30, wx0 + 14, 37, R["cedar"][5])
            c.box(wx0 + 9, 30, wx0 + 14, 37, R["wood"][2])
        elif idx == 1:
            # Office window with horizontal Venetian blinds & blue binders
            for by in range(28, 34):
                c.hline(wx0 + 2, wx1 - 2, by, cw[5] if by % 2 == 0 else cw[2])
            c.rect(wx0 + 2, 34, wx1 - 2, 37, R["cream"][5])
            c.rect(wx0 + 4, 35, wx0 + 9, 37, R["blue"][3])
            c.rect(wx0 + 11, 35, wx0 + 14, 37, yl[4])
        else:
            # Tinted storage/staff room window
            for y in range(28, 38):
                for x in range(wx0 + 2, wx1 - 1):
                    c.px(x, y, R["glass"][5] if (x + y) % 9 in (0, 1) else R["glass"][2])
        c.vline((wx0 + wx1) // 2, 27, 38, R["steel"][3])

    # Fictional Navy & Warm Gold Signband: "하루편의" (y=43..56)
    c.rect(1, 43, 78, 56, nv[0])
    c.hline(2, 77, 43, yl[4])
    c.hline(2, 77, 44, yl[5])
    for y in range(45, 54):
        c.hline(2, 77, y, nv[2] if y < 49 else nv[1])
    c.hline(2, 77, 54, yl[4])
    c.hline(2, 77, 55, yl[3])
    c.hline(2, 77, 56, R["white"][6])

    # Warm gold sunrise emblem on left (x=5..13, y=46..52)
    for dy, row in enumerate([
        "...111...",
        ".1111111.",
        ".1111111.",
        "111111111",
        ".........",
        ".1111111.",
    ]):
        for dx, ch in enumerate(row):
            if ch == "1":
                c.px(5 + dx, 46 + dy, yl[5] if dy < 4 else yl[3])

    c.text_kr(
        18, 44, "하루편의", GLYPHS_9X11,
        fg=R["white"][6], shadow=nv[0], hi=yl[5], gap=3,
    )

    # Numeric "24" badge on right of signband (x=66..75, y=46..52 — digits only, zero English!)
    c.rect(66, 46, 75, 52, yl[4])
    for dy, row in enumerate([
        "111.1.1",
        "..1.1.1",
        "111.111",
        "1.....1",
        "111...1",
    ]):
        for dx, ch in enumerate(row):
            if ch == "1":
                c.px(67 + dx, 47 + dy, nv[0])

    # 1F Wide Glass Storefront (y=57..79)
    c.rect(2, 57, 77, 78, R["kuro"][1])

    # Left wide storefront window (x=4..30, y=58..73) with "1+1" & "2+1" promotional posters!
    c.box(4, 58, 30, 73, R["steel"][3])
    c.rect(5, 59, 29, 72, R["cream"][5])
    # Interior drink cooler & shelves visible behind posters
    for sy in (64, 68, 71):
        c.hline(6, 28, sy, R["steel"][3])
    for sx in range(6, 28, 3):
        c.px(sx, 69, R["blue"][4])
        c.px(sx + 1, 69, R["orange"][4])

    # Poster 1 (x=7..16, y=60..66): coral-orange promo poster with crisp "1+1" pixel block
    c.rect(7, 60, 16, 66, R["orange"][4])
    c.box(7, 60, 16, 66, R["white"][6])
    for dy, row in enumerate([
        "1...1",
        "1.1.1",
        "11111",
        "1.1.1",
        "1...1",
    ]):
        # Crisp 1 + 1 in 7px width: col0='1', cols 2..4='+', col6='1'
        pass
    for dy, row in enumerate([
        "1.....1",
        "1..1..1",
        "1.111.1",
        "1..1..1",
        "1.....1",
    ]):
        for dx, ch in enumerate(row):
            if ch == "1":
                c.px(8 + dx, 61 + dy, R["white"][6])

    # Poster 2 (x=19..28, y=60..66): bright gold promo poster with "2+1" pixel block
    c.rect(19, 60, 28, 66, yl[5])
    c.box(19, 60, 28, 66, nv[1])
    for dy, row in enumerate([
        "11....1",
        ".1.1..1",
        "11111.1",
        "1..1..1",
        "11....1",
    ]):
        for dx, ch in enumerate(row):
            if ch == "1":
                c.px(20 + dx, 61 + dy, nv[0])

    # Ice-cream freezer chest by left storefront wall (x=5..22, y=69..78)
    c.rect(6, 76, 24, 78, R["kuro"][0])  # cast shadow
    c.rect(5, 72, 22, 77, cw[5])
    c.box(5, 72, 22, 77, R["blue"][2])
    c.hline(6, 21, 73, R["blue"][4])
    # Angled sliding glass freezer lid (y=69..72) showing colorful ice-cream tubs
    c.rect(5, 69, 22, 72, R["blue"][3])
    c.rect(6, 70, 13, 71, R["glass"][5])
    c.rect(14, 70, 21, 71, R["glass"][6])
    c.px(7, 71, R["pink"][4])
    c.px(10, 71, yl[5])
    c.px(15, 71, R["green"][4])
    c.px(18, 71, R["orange"][4])

    # Centered glass door at dx=2 (x=31..48, centered on x=39.5 in tile 2 [32..47])
    c.rect(31, 58, 48, 60, nv[0])
    c.hline(33, 46, 59, yl[4])
    draw_double_glass_door(c, 31, 60, 48, 77, R["steel"], warm_lobby=True)

    # Right wide storefront window (x=49..75, y=58..74): eat-in counter, stools & snack aisles
    c.box(49, 58, 75, 74, R["steel"][3])
    c.rect(50, 59, 74, 73, R["cream"][6])
    # Warm pendant lights
    for lx in (54, 62, 70):
        c.vline(lx, 59, 60, R["kuro"][2])
        c.hline(lx - 1, lx + 1, 61, yl[5])
    # Rear snack shelves
    for sy in (64, 67):
        c.hline(51, 73, sy, R["cedar"][4])
    for sx in range(52, 72, 4):
        c.rect(sx, 62, sx + 1, 63, R["red"][4] if sx % 8 == 0 else R["teal"][4])
        c.rect(sx, 65, sx + 1, 66, yl[4] if sx % 8 == 0 else R["blue"][4])
    # Window bar counter & 3 stools
    c.hline(50, 74, 69, R["cedar"][5])
    c.hline(50, 74, 70, R["cedar"][3])
    for stx in (54, 62, 70):
        c.rect(stx - 1, 71, stx + 1, 72, R["red"][4])
        c.vline(stx, 73, 73, R["kuro"][1])
    c.rect(49, 75, 75, 77, nv[1])
    c.hline(24, 30, 75, nv[1])
    c.hline(24, 30, 76, nv[1])
    c.hline(24, 30, 77, nv[1])

    # Sidewalk threshold & grounding shadow (y=78..79)
    c.hline(2, 77, 78, R["pavement"][4])
    c.hline(32, 47, 78, R["kuro"][2])
    c.hline(1, 78, 79, R["kuro"][0])
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    targets = [
        ("mc-bld-kr-gosiwon-A.png", (64, 112), build_gosiwon_a),
        ("mc-bld-kr-gosiwon-B.png", (64, 112), build_gosiwon_b),
        ("mc-bld-kr-officetel-A.png", (80, 144), build_officetel_a),
        ("mc-bld-kr-officetel-B.png", (80, 144), build_officetel_b),
        ("mc-bld-kr-conv-A.png", (64, 80), build_conv_a),
        ("mc-bld-kr-conv-B.png", (80, 80), build_conv_b),
    ]

    passed = 0
    for filename, expected_size, builder in targets:
        canvas = builder()
        assert (canvas.w, canvas.h) == expected_size, f"{filename}: got {(canvas.w, canvas.h)}"
        out_path = OUT_DIR / filename
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL({rep.errors})"
        print(
            f"{filename:28s} {rep.width:3d}x{rep.height:<3d} "
            f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:3d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"black={rep.pure_black_pixels} -> {status}"
        )
        if rep.ok:
            passed += 1

    print(f"\nSummary: {passed}/{len(targets)} PASS")
    if passed != len(targets):
        sys.exit(1)


if __name__ == "__main__":
    main()
