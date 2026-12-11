#!/usr/bin/env python3
"""1-Pass generator for cyberpunk_city / cp02_corp_clinic_netrunner / cp02_b08.

Produces 10 3/4 top-down pixel-art RPG objects locked to `fable-city.json`
(`pv=0`, `av=0`, `pure_black=0`) plus `preview_4x.png` (5x2 grid, 4x NEAREST + 1x inset).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"


def _load_ramps(path: Path) -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hexes in raw.items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden in palette: {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


RAMPS, ALLOWED_RGB = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    arr = RAMPS[ramp]
    if idx < 0:
        idx = 0
    elif idx >= len(arr):
        idx = len(arr) - 1
    return arr[idx]


CLEAR = (0, 0, 0, 0)


class Canvas:
    """Strict palette-locked binary-alpha pixel canvas."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[tuple[int, int, int, int]] = [CLEAR] * (w * h)

    def px(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if c[3] == 255:
                rgb = (c[0], c[1], c[2])
                assert rgb in ALLOWED_RGB and rgb != (0, 0, 0), f"Illegal RGB {rgb}"
            elif c[3] != 0:
                raise AssertionError(f"Non-binary alpha {c}")
            self.buf[y * self.w + x] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y * self.w + x]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, c)

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def panel(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        hi: tuple[int, int, int, int],
        sh: tuple[int, int, int, int],
        outline: tuple[int, int, int, int] | None = None,
    ) -> None:
        self.rect(x0, y0, x1, y1, fill)
        if outline is not None:
            self.frame(x0, y0, x1, y1, outline)
            if x1 - x0 >= 2 and y1 - y0 >= 2:
                self.hline(x0 + 1, x1 - 1, y0 + 1, hi)
                self.vline(x0 + 1, y0 + 1, y1 - 1, hi)
                self.hline(x0 + 1, x1 - 1, y1 - 1, sh)
                self.vline(x1 - 1, y0 + 2, y1 - 1, sh)
        else:
            self.hline(x0, x1, y0, hi)
            self.vline(x0, y0, y1, hi)
            self.hline(x0 + 1, x1, y1, sh)
            self.vline(x1, y0 + 1, y1, sh)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x0, x1 = int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1))
        y0, y1 = int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.px(x, y, c)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata(self.buf)
        return im

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.to_image().save(path)


# ---------------------------------------------------------------------------
# 1. cp-w02-neo-gate.png — 64x64 (4x4, Class A)
# Crimson lacquered street archway retrofitted with glowing cyan neon tubes and cables.
# ---------------------------------------------------------------------------
def gen_neo_gate() -> Canvas:
    cv = Canvas(64, 64)
    OUT = C("kuro", 0)

    # --- Plinth bases (left x=4..17, right x=46..59, y=52..62) ---
    for bx in (4, 46):
        # 3/4 top octagonal stone bevel (y=52..55)
        cv.rect(bx + 1, 52, bx + 12, 52, OUT)
        cv.rect(bx + 1, 53, bx + 12, 54, C("stone", 4))
        cv.hline(bx + 2, bx + 9, 53, C("stone", 5))
        cv.px(bx, 53, OUT)
        cv.px(bx + 13, 53, OUT)
        cv.hline(bx + 1, bx + 12, 55, C("stone", 3))
        cv.px(bx, 54, OUT)
        cv.px(bx + 13, 54, OUT)
        cv.px(bx, 55, OUT)
        cv.px(bx + 13, 55, OUT)
        # Front armored steel + carved stone face (y=56..61)
        cv.rect(bx, 56, bx + 13, 61, C("kuro", 2))
        cv.frame(bx, 56, bx + 13, 62, OUT)
        cv.hline(bx + 1, bx + 12, 56, C("steel", 4))
        cv.rect(bx + 2, 57, bx + 11, 60, C("stone", 2))
        cv.vline(bx + 2, 57, 60, C("stone", 3))
        # Steel corner brackets + cyan LED marker
        cv.rect(bx + 1, 57, bx + 2, 61, C("steel", 2))
        cv.rect(bx + 11, 57, bx + 12, 61, C("kuro", 1))
        cv.hline(bx + 5, bx + 8, 59, C("teal", 4))
        cv.px(bx + 6, 59, C("glass", 6))
        cv.hline(bx + 1, bx + 12, 61, C("kuro", 1))

    # --- Twin crimson lacquered columns (left x=7..14, right x=49..56, y=24..53) ---
    col_profile = [
        OUT,
        C("maple", 2),
        C("red", 3),
        C("red", 4),
        C("red", 3),
        C("maple", 2),
        C("maple", 1),
        OUT,
    ]
    for px0 in (7, 49):
        for dx, col_c in enumerate(col_profile):
            cv.vline(px0 + dx, 24, 52, col_c)
        # Gold collar rings under beam and above plinth
        for gy in (25, 26, 50, 51):
            cv.hline(px0 + 1, px0 + 6, gy, C("yellow", 3 if gy % 2 else 4))
            cv.px(px0 + 2, gy, C("yellow", 5))
            cv.px(px0 + 6, gy, C("yellow", 1))
        # Mid-column cyber steel clamp & conduit collar (y=36..43)
        cv.panel(px0 - 1, 36, px0 + 8, 43, C("kuro", 2), C("steel", 4), C("kuro", 1), OUT)
        cv.hline(px0 + 1, px0 + 6, 38, C("yellow", 4))
        cv.px(px0 + 2, 38, C("kuro", 1))
        cv.px(px0 + 5, 38, C("kuro", 1))
        cv.hline(px0 + 1, px0 + 6, 41, C("steel", 3))
        # Vertical glowing cyan neon retrofit tube along column front
        nx = px0 + 3 if px0 == 7 else px0 + 4
        cv.vline(nx - 1, 28, 48, C("teal", 2))
        cv.vline(nx, 28, 48, C("glass", 6))
        for ny in range(29, 48, 4):
            cv.px(nx, ny, C("teal", 5))
        # Neon tube mounts
        cv.hline(nx - 1, nx + 1, 28, C("steel", 4))
        cv.hline(nx - 1, nx + 1, 48, C("steel", 4))

    # --- Side cyber junction boxes & draped power cables ---
    # Left junction box (x=14..17, y=28..34)
    cv.panel(14, 28, 17, 34, C("kuro", 2), C("steel", 4), C("kuro", 1), OUT)
    cv.px(15, 30, C("teal", 5))
    cv.px(15, 32, C("orange", 4))
    cv.vline(15, 35, 39, C("kuro", 1))
    # Right transformer box (x=46..49, y=27..34)
    cv.panel(46, 27, 49, 34, C("kuro", 2), C("steel", 3), C("kuro", 1), OUT)
    cv.px(47, 29, C("pink", 4))
    cv.px(47, 31, C("glass", 6))

    # --- Crimson Lacquered Main Crossbeam & Dougong Brackets (y=14..25) ---
    # 3/4 Top Lintel Shelf (y=14..15, x=5..58)
    cv.hline(5, 58, 14, C("teal", 3))
    cv.hline(5, 58, 15, C("red", 4))
    cv.px(4, 15, OUT)
    cv.px(59, 15, OUT)
    # Front Lintel Beam (y=16..24, x=5..58)
    cv.panel(5, 16, 58, 24, C("maple", 2), C("red", 3), C("maple", 0), OUT)
    # Gold fretwork trim along beam
    for gx in range(8, 56, 3):
        cv.px(gx, 18, C("yellow", 4))
        cv.px(gx + 1, 22, C("yellow", 3))
    # Archway curved corner brackets (spandrels) inside passage (x=15..20, x=43..48, y=25..28)
    for dy, w in enumerate((5, 3, 2, 1)):
        cv.hline(15, 15 + w - 1, 25 + dy, C("maple", 2))
        cv.px(15 + w, 25 + dy, OUT)
        cv.hline(48 - w + 1, 48, 25 + dy, C("maple", 1))
        cv.px(48 - w, 25 + dy, OUT)
    cv.px(16, 26, C("yellow", 4))
    cv.px(47, 26, C("yellow", 3))

    # Dougong stepped bracket clusters under roof eaves (left x=8..16, right x=47..55, y=14..17)
    for bx0 in (8, 13, 47, 52):
        cv.rect(bx0, 14, bx0 + 3, 17, C("red", 3))
        cv.hline(bx0, bx0 + 3, 14, C("yellow", 4))
        cv.vline(bx0, 14, 17, OUT)
        cv.vline(bx0 + 3, 14, 17, OUT)

    # Draped catenary cyber cables across beam & under arch
    for x in range(17, 47):
        t = (x - 31.5) / 14.5
        cy1 = int(round(27.2 - 2.2 * (t * t)))
        cy2 = int(round(25.2 - 1.8 * ((t - 0.15) ** 2)))
        cv.px(x, cy1, C("kuro", 1))
        if x % 4 == 0:
            cv.px(x, cy1, C("steel", 3))
        cv.px(x, cy2, OUT)

    # --- Twin Hanging Cyber Red Lanterns (x=18..23 and x=40..45, y=25..36) ---
    for lx in (18, 40):
        cv.vline(lx + 2, 24, 26, C("yellow", 3))
        cv.vline(lx + 3, 24, 26, OUT)
        # Top cap (3/4 ring)
        cv.hline(lx + 1, lx + 4, 26, C("yellow", 4))
        cv.px(lx, 27, OUT)
        cv.px(lx + 5, 27, OUT)
        # Glowing vermilion globe (y=27..32)
        cv.rect(lx, 27, lx + 5, 32, OUT)
        cv.rect(lx + 1, 27, lx + 4, 32, C("red", 3))
        cv.rect(lx + 1, 28, lx + 3, 31, C("orange", 4))
        cv.px(lx + 2, 29, C("yellow", 5))
        cv.px(lx + 2, 30, C("orange", 5))
        cv.vline(lx + 4, 28, 31, C("red", 2))
        # Bottom gold cap + cyber cyan tassel
        cv.hline(lx + 1, lx + 4, 33, C("yellow", 3))
        cv.px(lx + 2, 34, C("red", 4))
        cv.px(lx + 3, 34, C("teal", 5))
        cv.px(lx + 2, 35, C("glass", 6))

    # --- Upper Pitched 3/4 Chinese Tiled Roof (y=1..14, x=1..62) ---
    # Swooping roof silhouette from ridge (y=3..4, x=8..55) out to flared eaves (y=11..12, x=1..62)
    for y in range(4, 13):
        t = (y - 4) / 8.0
        half = int(round(23 + t * 8))
        x_l = 31 - half
        x_r = 32 + half
        cv.hline(x_l, x_r, y, OUT)
        for x in range(x_l + 1, x_r):
            rib = (x + (y // 3)) % 3
            on_left = x < 32
            if rib == 0:
                tc = C("kawara", 5 if on_left else 4)
            elif rib == 1:
                tc = C("kawara", 3 if on_left else 2)
            else:
                tc = C("kawara", 2 if on_left else 1)
            if y == 5:
                tc = C("kawara", 6 if on_left else 4)
            cv.px(x, y, tc)

    # Upturned swooping flying-eave wingtips (left x=1..6, right x=57..62, y=5..11)
    for dx in range(6):
        wy = 6 + dx // 2
        # Left upturned eave
        cv.px(1 + dx, wy - 1, OUT)
        cv.px(1 + dx, wy, C("yellow", 4 if dx < 3 else 3))
        cv.px(1 + dx, wy + 1, C("kawara", 4))
        cv.px(1 + dx, wy + 2, OUT)
        # Right upturned eave
        rx = 62 - dx
        cv.px(rx, wy - 1, OUT)
        cv.px(rx, wy, C("yellow", 4 if dx < 3 else 3))
        cv.px(rx, wy + 1, C("kawara", 2))
        cv.px(rx, wy + 2, OUT)

    # Main roof gold ridge beam & dragon-tail finials (y=1..4)
    cv.hline(8, 55, 2, OUT)
    cv.hline(8, 55, 3, C("yellow", 5))
    cv.hline(8, 55, 4, C("yellow", 3))
    # Left & right ridge chiwei dragon finials
    for fx, sgn in ((7, 1), (56, -1)):
        cv.rect(fx - 1, 1, fx + 1, 4, OUT)
        cv.px(fx, 1, C("yellow", 5))
        cv.px(fx, 2, C("yellow", 4))
        cv.px(fx + sgn, 2, C("teal", 5))
        cv.px(fx, 3, C("yellow", 3))
    # Central roof crest beacon
    cv.rect(30, 1, 33, 3, OUT)
    cv.hline(31, 32, 1, C("glass", 6))
    cv.hline(31, 32, 2, C("teal", 4))

    # Continuous glowing cyan neon tube mounted under roof eaves (y=13, x=3..60)
    cv.hline(3, 60, 12, C("kuro", 1))
    cv.hline(3, 60, 13, C("glass", 6))
    for x in range(4, 60, 4):
        cv.px(x, 13, C("teal", 4))
    cv.px(2, 13, OUT)
    cv.px(61, 13, OUT)

    # --- Central Holo-Signboard Plaque overlapping beam & lower roof (x=21..42, y=12..23) ---
    cv.panel(21, 12, 42, 23, C("navy", 0), C("steel", 4), C("kuro", 1), OUT)
    # Magenta neon inner tube border
    cv.frame(22, 13, 41, 22, C("pink", 4))
    cv.px(22, 13, C("yellow", 5))
    cv.px(41, 13, C("yellow", 5))
    cv.px(22, 22, C("yellow", 4))
    cv.px(41, 22, C("yellow", 4))
    cv.rect(23, 14, 40, 21, C("navy", 1))
    # 3 crisp glowing cyber-kanji glyphs inside plaque
    # Glyph 1 (x=24..28)
    cv.hline(24, 28, 15, C("glass", 6))
    cv.vline(26, 15, 20, C("glass", 6))
    cv.hline(25, 27, 18, C("teal", 5))
    cv.px(24, 20, C("teal", 4))
    cv.px(28, 20, C("teal", 4))
    # Glyph 2 (x=30..33)
    cv.frame(30, 15, 33, 18, C("yellow", 5))
    cv.vline(31, 18, 20, C("orange", 4))
    cv.px(33, 20, C("yellow", 4))
    # Glyph 3 (x=35..39)
    cv.hline(35, 39, 15, C("glass", 6))
    cv.hline(36, 38, 17, C("teal", 5))
    cv.vline(37, 15, 20, C("glass", 6))
    cv.px(35, 19, C("pink", 5))
    cv.px(39, 19, C("pink", 5))

    return cv


# ---------------------------------------------------------------------------
# 2. cp-w02-neo-lant.png — 16x48 (1x3, Class A)
# Dark iron street post hanging twin glowing vermilion cyber-paper lanterns.
# ---------------------------------------------------------------------------
def gen_neo_lant() -> Canvas:
    cv = Canvas(16, 48)
    OUT = C("kuro", 0)

    # --- 3/4 Octagonal Iron Base Plinth (x=2..13, y=39..46) ---
    cv.hline(4, 11, 39, OUT)
    cv.hline(3, 12, 40, C("steel", 4))
    cv.px(2, 40, OUT)
    cv.px(13, 40, OUT)
    cv.hline(3, 12, 41, C("steel", 3))
    cv.px(4, 40, C("steel", 5))
    cv.px(2, 41, OUT)
    cv.px(13, 41, OUT)
    # Front base skirt (y=42..46)
    cv.panel(2, 42, 13, 46, C("kuro", 2), C("kuro", 3), C("kuro", 1), OUT)
    cv.px(4, 44, C("yellow", 3))
    cv.px(11, 44, C("yellow", 3))
    cv.hline(6, 9, 44, C("teal", 4))
    cv.px(7, 44, C("glass", 6))

    # --- Central Wrought-Iron Street Post (x=7..8, y=4..40) ---
    cv.vline(6, 5, 39, OUT)
    cv.vline(7, 3, 39, C("steel", 3))
    cv.vline(8, 3, 39, C("kuro", 2))
    cv.vline(9, 5, 39, OUT)
    # Top spire finial (y=1..5)
    cv.hline(7, 8, 1, C("glass", 6))
    cv.hline(6, 9, 2, C("teal", 4))
    cv.hline(5, 10, 3, C("kawara", 4))
    cv.hline(4, 11, 4, OUT)
    cv.px(5, 4, C("yellow", 4))
    cv.px(10, 4, C("yellow", 3))

    # Cyber power box on lower shaft (x=5..10, y=32..37)
    cv.panel(5, 32, 10, 37, C("kuro", 2), C("steel", 4), C("kuro", 1), OUT)
    cv.px(7, 34, C("teal", 5))
    cv.px(8, 35, C("pink", 4))

    # Helper to draw one crisp 7x13 glowing vermilion holo-kanji cyber lantern
    def draw_lantern(lx: int, ly: int) -> None:
        # Hanger chain
        cv.px(lx + 3, ly - 1, C("yellow", 4))
        # 3/4 Top Gold/Steel Cap
        cv.hline(lx + 1, lx + 5, ly, OUT)
        cv.hline(lx + 1, lx + 5, ly + 1, C("yellow", 4))
        cv.px(lx + 2, ly + 1, C("yellow", 5))
        cv.px(lx, ly + 1, OUT)
        cv.px(lx + 6, ly + 1, OUT)
        # Vermilion paper-cyber body (ly+2 .. ly+9)
        cv.rect(lx, ly + 2, lx + 6, ly + 9, OUT)
        cv.rect(lx + 1, ly + 2, lx + 5, ly + 9, C("red", 3))
        # Horizontal ribs + warm core gradient
        cv.rect(lx + 1, ly + 3, lx + 4, ly + 8, C("red", 4))
        cv.rect(lx + 2, ly + 3, lx + 4, ly + 7, C("orange", 4))
        cv.hline(lx + 1, lx + 5, ly + 5, C("red", 2))
        # Glowing holo-kanji strokes on lantern face
        cv.px(lx + 3, ly + 3, C("yellow", 5))
        cv.hline(lx + 2, lx + 4, ly + 4, C("yellow", 5))
        cv.px(lx + 3, ly + 6, C("yellow", 5))
        cv.px(lx + 2, ly + 7, C("orange", 5))
        cv.px(lx + 4, ly + 7, C("glass", 6))  # tiny holo cyan pip
        # Right-edge shadow
        cv.vline(lx + 5, ly + 3, ly + 8, C("red", 2))
        # Bottom gold cap & glowing cyber tassel
        cv.hline(lx + 1, lx + 5, ly + 10, C("yellow", 3))
        cv.px(lx, ly + 10, OUT)
        cv.px(lx + 6, ly + 10, OUT)
        cv.hline(lx + 2, lx + 4, ly + 11, OUT)
        cv.px(lx + 3, ly + 11, C("teal", 5))
        cv.px(lx + 3, ly + 12, C("red", 4))
        cv.px(lx + 3, ly + 13, C("glass", 6))

    # Left upper iron scroll arm (x=1..6, y=6..8) + Lantern 1 (x=0..6, y=9..22)
    cv.hline(1, 6, 6, OUT)
    cv.hline(1, 6, 7, C("steel", 4))
    cv.px(1, 5, C("yellow", 4))
    cv.px(5, 8, C("kuro", 2))
    draw_lantern(0, 9)

    # Right lower iron scroll arm (x=9..14, y=15..17) + Lantern 2 (x=9..15, y=18..31)
    cv.hline(9, 14, 15, OUT)
    cv.hline(9, 14, 16, C("steel", 3))
    cv.px(14, 14, C("yellow", 4))
    cv.px(10, 17, C("kuro", 2))
    draw_lantern(9, 18)

    # Small vertical holo-kanji banner tag clamped on left of lower pole (x=2..5, y=25..30)
    cv.frame(2, 25, 5, 30, C("teal", 2))
    cv.rect(3, 26, 4, 29, C("teal", 4))
    cv.px(3, 27, C("glass", 6))
    cv.px(4, 28, C("glass", 6))
    cv.px(6, 27, C("steel", 4))

    return cv


# ---------------------------------------------------------------------------
# 3. cp-w02-neo-alt.png — 48x48 (3x3, Class A)
# Blend of lacquered shrine altar with glowing LED incense sticks and digital offerings.
# ---------------------------------------------------------------------------
def gen_neo_alt() -> Canvas:
    cv = Canvas(48, 48)
    OUT = C("kuro", 0)

    # --- Back Mini Cyber-Shrine Canopy Roof (x=4..43, y=2..10) ---
    for y in range(3, 10):
        half = 16 + (y - 3)
        xl, xr = 23 - half, 24 + half
        cv.hline(xl, xr, y, OUT)
        for x in range(xl + 1, xr):
            rib = (x + y // 2) % 3
            left = x < 24
            c_idx = (5 if rib == 0 else (3 if rib == 1 else 2)) if left else (4 if rib == 0 else 1)
            cv.px(x, y, C("kawara", c_idx))
    # Gold roof ridge & upturned eave tips
    cv.hline(8, 39, 2, OUT)
    cv.hline(8, 39, 3, C("yellow", 5))
    cv.px(7, 2, C("yellow", 4))
    cv.px(40, 2, C("yellow", 4))
    cv.px(2, 8, C("yellow", 4))
    cv.px(3, 8, C("yellow", 5))
    cv.px(44, 8, C("yellow", 4))
    cv.px(45, 8, C("yellow", 3))
    # Under-eave glowing cyan LED bar (y=10)
    cv.hline(5, 42, 10, OUT)
    cv.hline(7, 40, 10, C("glass", 6))
    for x in range(8, 40, 4):
        cv.px(x, 10, C("teal", 4))

    # --- Back Shrine Reredos & Holo-Talisman Niche (x=6..41, y=11..22) ---
    cv.panel(6, 11, 41, 22, C("kuro", 1), C("red", 3), C("maple", 0), OUT)
    # Left & right crimson lacquered reredos pillars
    cv.rect(7, 11, 9, 22, C("red", 3))
    cv.vline(7, 11, 22, C("red", 4))
    cv.rect(38, 11, 40, 22, C("maple", 2))
    cv.vline(38, 11, 22, C("red", 3))
    # Dark recessed cyber-niche (x=10..37, y=11..21)
    cv.rect(10, 11, 37, 21, C("navy", 0))
    cv.hline(10, 37, 11, OUT)

    # Center glowing holographic ancestral/deity tablet (x=20..27, y=12..20)
    cv.frame(20, 12, 27, 20, C("teal", 3))
    cv.rect(21, 13, 26, 19, C("teal", 1))
    cv.vline(23, 13, 18, C("glass", 6))
    cv.vline(24, 14, 18, C("teal", 5))
    cv.px(22, 15, C("glass", 6))
    cv.px(25, 16, C("glass", 6))
    cv.hline(19, 28, 20, C("yellow", 4))

    # Left & right floating holo-talismans (홀로 부적)
    # Left magenta ofuda (x=12..15, y=12..19)
    cv.frame(12, 12, 15, 19, C("pink", 3))
    cv.rect(13, 13, 14, 18, C("pink", 5))
    cv.px(13, 14, C("yellow", 5))
    cv.px(14, 16, C("yellow", 5))
    cv.px(13, 17, C("pink", 2))
    # Right amber/cyan ofuda (x=32..35, y=12..19)
    cv.frame(32, 12, 35, 19, C("orange", 3))
    cv.rect(33, 13, 34, 18, C("yellow", 5))
    cv.px(33, 14, C("red", 4))
    cv.px(34, 16, C("red", 4))
    cv.px(33, 17, C("teal", 5))

    # --- 3/4 Altar Table Top Plane (x=3..44, y=22..31) ---
    cv.panel(3, 22, 44, 31, C("maple", 2), C("red", 4), C("maple", 1), OUT)
    # Inlaid glowing cyan circuit rectangle on tabletop
    cv.frame(6, 24, 41, 29, C("teal", 4))
    cv.px(6, 24, C("glass", 6))
    cv.px(41, 24, C("glass", 6))
    cv.px(6, 29, C("teal", 5))
    cv.px(41, 29, C("teal", 5))
    cv.rect(7, 25, 40, 28, C("darkwood", 3))

    # --- Offerings on the 3/4 Tabletop ---
    # 1) Center Electronic Censer + 3 Glowing LED Incense Sticks (x=19..28, y=14..29)
    # LED incense sticks rising into niche
    for sx, tip_c in ((22, C("pink", 5)), (24, C("glass", 6)), (26, C("yellow", 5))):
        cv.vline(sx, 17, 24, C("red", 3))
        cv.px(sx, 16, tip_c)
        cv.px(sx, 15, C("white", 6))
        # Pixel holo-smoke wisp
        cv.px(sx - 1 if sx == 22 else sx + 1, 13, C("glass", 4))
    # Bronze/steel censer bowl (x=19..28, y=24..29)
    cv.frame(19, 24, 28, 29, OUT)
    cv.hline(20, 27, 24, C("yellow", 4))
    cv.hline(20, 27, 25, C("orange", 4))  # glowing LED ember bed
    cv.px(23, 25, C("yellow", 5))
    cv.rect(20, 26, 27, 28, C("steel", 3))
    cv.hline(20, 25, 26, C("steel", 5))
    cv.hline(21, 26, 28, C("teal", 5))  # LED ring around censer waist
    cv.px(18, 26, C("yellow", 4))  # censer ear handles
    cv.px(29, 26, C("yellow", 3))

    # 2) Left Digital Fruit / Cyber-Lotus Offering Bowl (x=8..15, y=23..28)
    cv.hline(9, 14, 28, C("teal", 4))
    cv.hline(8, 15, 27, C("steel", 4))
    cv.rect(9, 24, 14, 26, C("orange", 4))
    cv.px(10, 24, C("yellow", 5))
    cv.px(12, 23, C("pink", 5))
    cv.px(13, 25, C("green", 4))

    # 3) Right Digital Prayer Pad & Twin LED Candles (x=32..40, y=22..28)
    for cx in (33, 39):
        cv.vline(cx, 24, 27, C("white", 5))
        cv.px(cx, 22, C("yellow", 5))
        cv.px(cx, 23, C("orange", 4))
        cv.px(cx, 28, C("yellow", 3))
    cv.rect(35, 25, 37, 28, C("glass", 5))
    cv.px(36, 26, C("white", 6))

    # --- Front Altar Elevation Apron, Cyber Core & Base Plinth (x=4..43, y=32..46) ---
    cv.panel(4, 32, 43, 44, C("maple", 1), C("red", 3), C("darkwood", 1), OUT)
    # Gold corner brackets & carved crimson side panels
    cv.frame(6, 34, 15, 42, C("yellow", 3))
    cv.rect(7, 35, 14, 41, C("red", 2))
    cv.hline(9, 12, 38, C("yellow", 4))
    cv.frame(32, 34, 41, 42, C("yellow", 2))
    cv.rect(33, 35, 40, 41, C("maple", 2))
    cv.hline(35, 38, 38, C("yellow", 3))

    # Central recessed cyber-power module & cooling louvers (x=17..30, y=34..42)
    cv.panel(17, 34, 30, 42, C("kuro", 1), C("steel", 3), OUT, OUT)
    cv.hline(19, 28, 36, C("teal", 5))
    cv.px(20, 36, C("glass", 6))
    cv.px(23, 36, C("glass", 6))
    for ly in (38, 40):
        cv.hline(19, 25, ly, C("kuro", 3))
    cv.px(27, 38, C("pink", 4))
    cv.px(27, 40, C("yellow", 5))

    # Heavy stone/steel altar foot step (x=3..44, y=44..46)
    cv.panel(3, 44, 44, 46, C("kuro", 2), C("steel", 4), OUT, OUT)
    cv.hline(18, 29, 45, C("teal", 3))

    return cv


# ---------------------------------------------------------------------------
# 4. cp-w02-neo-lion.png — 32x48 (2x3, Class A)
# Traditional guardian lion statue upgraded with chrome plates and glowing amber eyes.
# ---------------------------------------------------------------------------
def gen_neo_lion() -> Canvas:
    cv = Canvas(32, 48)
    OUT = C("kuro", 0)

    # --- Heavy 3/4 Pedestal Plinth (x=3..28, y=33..46) ---
    # 3/4 top platform (y=33..37)
    cv.hline(5, 26, 33, OUT)
    cv.rect(4, 34, 27, 36, C("stone", 4))
    cv.hline(5, 24, 34, C("stone", 5))
    cv.vline(3, 34, 37, OUT)
    cv.vline(28, 34, 37, OUT)
    cv.hline(4, 27, 37, C("steel", 4))
    # Front sculpted plinth face (y=38..46)
    cv.panel(3, 38, 28, 46, C("stone", 2), C("stone", 3), C("kuro", 1), OUT)
    # Steel corner clamps
    cv.rect(4, 38, 6, 45, C("steel", 2))
    cv.vline(4, 38, 44, C("steel", 4))
    cv.rect(25, 38, 27, 45, C("kuro", 2))
    # Inset glowing cyan cyber-seal plaque (x=9..22, y=39..43)
    cv.frame(9, 39, 22, 43, OUT)
    cv.rect(10, 40, 21, 42, C("teal", 1))
    cv.hline(11, 20, 41, C("teal", 4))
    cv.px(13, 41, C("glass", 6))
    cv.px(16, 40, C("teal", 5))
    cv.px(18, 41, C("glass", 6))
    cv.hline(2, 29, 45, C("kuro", 2))
    cv.hline(2, 29, 46, OUT)

    # --- Curled Tail & Back Haunch on Right for 3/4 Depth (x=24..28, y=21..32) ---
    cv.rect(24, 22, 27, 31, OUT)
    cv.rect(25, 22, 26, 30, C("stone", 3))
    cv.px(26, 21, C("steel", 5))
    cv.px(27, 23, C("steel", 4))

    # --- Seated Guardian Lion Body & Chrome Armor (x=6..25, y=19..35) ---
    cv.panel(7, 19, 24, 33, C("steel", 3), C("steel", 5), C("kuro", 2), OUT)
    # Segmented chrome breastplate + specular highlights
    cv.rect(9, 20, 22, 27, C("steel", 4))
    cv.hline(10, 17, 20, C("steel", 6))
    cv.hline(9, 22, 24, C("kuro", 2))
    # Crimson & gold shrine collar + glowing cyan arc-core bell (x=14..17, y=20..24)
    cv.hline(9, 22, 20, C("red", 3))
    cv.px(10, 20, C("yellow", 4))
    cv.px(21, 20, C("yellow", 4))
    cv.frame(13, 20, 18, 25, C("yellow", 4))
    cv.rect(14, 21, 17, 24, C("teal", 4))
    cv.px(15, 22, C("glass", 6))
    cv.px(16, 22, C("white", 6))
    # Hydraulic dark cables on torso flanks
    cv.vline(8, 21, 27, C("kuro", 1))
    cv.vline(23, 21, 27, C("kuro", 1))

    # Left planted chrome foreleg & claws (x=6..12, y=25..35)
    cv.panel(6, 25, 11, 35, C("steel", 4), C("steel", 6), C("steel", 2), OUT)
    cv.px(7, 34, C("coolwhite", 5))
    cv.px(9, 34, C("coolwhite", 5))
    cv.px(10, 34, C("steel", 5))
    # Shoulder pauldron left
    cv.panel(5, 20, 9, 25, C("steel", 4), C("steel", 6), C("steel", 2), OUT)
    cv.px(7, 22, C("yellow", 4))

    # Right foreleg resting paw atop Glowing Cyber Data-Sphere (x=18..25, y=25..35)
    cv.panel(21, 20, 26, 25, C("steel", 3), C("steel", 5), C("kuro", 2), OUT)
    cv.px(23, 22, C("yellow", 3))
    cv.panel(19, 25, 24, 30, C("steel", 3), C("steel", 5), C("kuro", 2), OUT)
    # Cyber data-orb under right paw (x=18..25, y=29..35)
    cv.ellipse_fill(21.5, 32.0, 3.6, 3.2, OUT)
    cv.ellipse_fill(21.5, 32.0, 2.7, 2.3, C("teal", 3))
    cv.px(20, 31, C("glass", 6))
    cv.px(21, 31, C("white", 6))
    cv.px(22, 32, C("teal", 5))
    cv.hline(19, 24, 32, C("yellow", 4))  # golden equatorial ring on orb

    # --- Sculpted Haetae Head, Mane Curls & Glowing Amber Eyes (x=5..26, y=2..19) ---
    # 3/4 Top Cranium & Curled Mane Bosses (y=4..11)
    cv.panel(6, 5, 25, 19, C("steel", 3), C("steel", 5), C("kuro", 2), OUT)
    # Curled mane tufts around crown & cheeks
    for mx, my, hi in (
        (7, 5, True), (11, 4, True), (19, 4, False), (23, 5, False),
        (5, 9, True), (5, 13, True), (25, 9, False), (25, 13, False),
    ):
        cv.rect(mx, my, mx + 2, my + 2, C("stone", 5 if hi else 3))
        cv.px(mx, my, C("steel", 6 if hi else 4))
        cv.px(mx + 2, my + 2, OUT)

    # Central Haetae Unicorn Horn / Cyber Antenna Crest (x=14..17, y=2..6)
    cv.rect(14, 2, 17, 6, OUT)
    cv.vline(15, 2, 6, C("yellow", 5))
    cv.vline(16, 3, 6, C("yellow", 3))
    cv.px(15, 1, C("orange", 5))

    # Chrome Brow Plate (x=8..23, y=8..11)
    cv.rect(8, 8, 23, 10, C("steel", 5))
    cv.hline(9, 17, 8, C("coolwhite", 5))
    cv.hline(8, 23, 11, OUT)

    # Fierce Glowing Amber-Gold Neon Eyes (left x=8..12, right x=19..23, y=12..13)
    for ex in (8, 19):
        cv.rect(ex, 12, ex + 4, 13, C("orange", 3))
        cv.rect(ex + 1, 12, ex + 3, 13, C("orange", 4))
        cv.px(ex + 1, 12, C("yellow", 5))
        cv.px(ex + 2, 12, C("yellow", 5))
        cv.px(ex + 2, 13, C("orange", 5))

    # Broad Chrome Snout & Roaring Fang Maw (x=10..21, y=12..19)
    cv.panel(13, 11, 18, 15, C("steel", 4), C("steel", 6), C("steel", 2), OUT)
    cv.px(14, 14, OUT)
    cv.px(17, 14, OUT)
    # Roaring mouth cavity (x=10..21, y=15..18)
    cv.frame(10, 15, 21, 19, OUT)
    cv.rect(11, 16, 20, 18, C("ink", 0))
    # Chrome fangs
    cv.px(11, 16, C("coolwhite", 5))
    cv.px(11, 17, C("steel", 5))
    cv.px(20, 16, C("coolwhite", 5))
    cv.px(20, 17, C("steel", 4))
    cv.px(13, 18, C("coolwhite", 5))
    cv.px(18, 18, C("coolwhite", 5))
    # Glowing red/amber vocal emitter inside throat
    cv.hline(14, 17, 17, C("red", 4))
    cv.px(15, 17, C("orange", 5))

    return cv


# ---------------------------------------------------------------------------
# 5. cp-w02-neo-tea.png — 48x32 (3x2, Class A)
# Dark rosewood tea table inlaid with glowing cyan circuit strip and porcelain teapot.
# ---------------------------------------------------------------------------
def gen_neo_tea() -> Canvas:
    cv = Canvas(48, 32)
    OUT = C("darkwood", 0)

    # --- Recessed Back Rosewood Legs & Side Stretchers (3/4 depth, y=21..27) ---
    for lx in (9, 36):
        cv.rect(lx, 22, lx + 2, 27, C("darkwood", 1))
        cv.vline(lx, 22, 27, OUT)
        cv.vline(lx + 2, 22, 27, OUT)
        cv.hline(lx, lx + 2, 27, C("yellow", 2))
    # Side stretchers connecting front & back legs
    cv.line(6, 27, 9, 25, C("darkwood", 2))
    cv.line(41, 27, 38, 25, C("darkwood", 1))

    # --- Front Carved Apron & Cyber Tea-Heater Module (x=5..42, y=19..24) ---
    cv.rect(4, 19, 43, 21, C("darkwood", 2))
    cv.hline(4, 43, 19, C("wood", 3))
    # Thin under-bevel cyan LED accent strip
    cv.hline(6, 41, 20, C("teal", 3))
    for x in range(8, 41, 6):
        cv.px(x, 20, C("teal", 5))
    # Scroll-carved rosewood apron with open cutouts
    cv.rect(5, 21, 42, 24, OUT)
    cv.rect(6, 21, 41, 23, C("maple", 1))
    for hx in (11, 15, 31, 35):
        cv.rect(hx, 23, hx + 2, 24, CLEAR)
    # Central under-table cyber induction module (x=20..27, y=21..24)
    cv.panel(20, 21, 27, 24, C("kuro", 2), C("steel", 4), OUT, C("kuro", 0))
    cv.px(22, 22, C("teal", 5))
    cv.px(25, 22, C("orange", 4))

    # --- Front Rosewood Legs with Brass Feet (x=4..7 and x=40..43, y=19..30) ---
    for lx in (4, 40):
        cv.panel(lx, 19, lx + 3, 30, C("darkwood", 2), C("wood", 4), C("darkwood", 1), OUT)
        cv.rect(lx + 1, 28, lx + 2, 29, C("yellow", 4))
        cv.hline(lx, lx + 3, 30, OUT)

    # --- Broad 3/4 Rosewood Tabletop (x=3..44, y=4..18) ---
    cv.panel(3, 4, 44, 18, C("darkwood", 3), C("wood", 5), C("darkwood", 1), OUT)
    # Brass corner miter inlays
    for cx, cy in ((4, 5), (43, 5), (4, 17), (43, 17)):
        cv.px(cx, cy, C("yellow", 4))

    # Recessed Dark Cyber-Glass Inlay Panel (x=6..41, y=6..16)
    cv.frame(6, 6, 41, 16, C("darkwood", 1))
    cv.rect(7, 7, 40, 15, C("glass", 0))
    # Luminous Cyan Circuit-Meander Strip inlaid under glass
    cv.frame(8, 8, 39, 14, C("teal", 3))
    for x in range(9, 39, 4):
        cv.px(x, 8, C("glass", 6))
        cv.px(x + 2, 14, C("teal", 5))
    # Key-fret circuit nodes on left & right wings of glass
    cv.hline(9, 12, 11, C("teal", 4))
    cv.px(11, 10, C("glass", 6))
    cv.hline(35, 38, 11, C("teal", 4))
    cv.px(36, 12, C("glass", 6))

    # --- Dark Slate Tea Tray on Tabletop (x=14..33, y=7..15) ---
    cv.panel(14, 7, 33, 15, C("kuro", 1), C("kuro", 3), C("kuro", 0), C("kuro", 0))

    # --- Classic White-and-Cobalt Porcelain Teapot (x=14..25, y=3..13) ---
    # Spout (left x=14..15, y=8..9) & handle (right x=24..25, y=7..11)
    cv.px(14, 8, C("white", 6))
    cv.px(15, 9, C("white", 4))
    cv.px(14, 9, C("kuro", 0))
    cv.vline(25, 7, 10, C("white", 3))
    cv.px(24, 7, C("white", 5))
    cv.px(24, 11, C("kuro", 0))
    # Round porcelain body (x=16..23, y=5..12)
    cv.ellipse_fill(19.5, 9.0, 4.2, 3.8, C("kuro", 0))
    cv.ellipse_fill(19.5, 9.0, 3.3, 2.9, C("white", 5))
    cv.px(18, 7, C("white", 6))
    cv.px(19, 7, C("white", 6))
    # Cobalt blue porcelain band
    cv.hline(17, 22, 9, C("blue", 4))
    cv.px(18, 10, C("blue", 3))
    cv.px(21, 10, C("blue", 3))
    # Lid & gold knob (y=4..6)
    cv.hline(18, 21, 5, C("white", 6))
    cv.px(19, 4, C("yellow", 5))
    cv.px(20, 4, C("yellow", 3))
    # Tiny warm steam pixel
    cv.px(13, 6, C("coolwhite", 4))

    # --- Three 3/4 Porcelain Teacups with Glowing Jade Tea ---
    for tx, ty in ((27, 7), (28, 11), (9, 10)):
        cv.frame(tx, ty, tx + 3, ty + 3, C("kuro", 0))
        cv.hline(tx + 1, tx + 2, ty, C("white", 6))
        cv.px(tx, ty + 1, C("white", 5))
        cv.px(tx + 3, ty + 1, C("white", 3))
        cv.hline(tx + 1, tx + 2, ty + 1, C("teal", 5))  # jade tea surface
        cv.hline(tx + 1, tx + 2, ty + 2, C("white", 4))

    # Glowing magenta holo-menu coaster on right table corner (x=35..39, y=9..12)
    cv.frame(35, 9, 39, 12, C("pink", 3))
    cv.rect(36, 10, 38, 11, C("pink", 5))
    cv.px(37, 10, C("white", 6))

    return cv


# ---------------------------------------------------------------------------
# 6. cp-w02-neo-herb.png — 48x48 (3x3, Class A)
# Grid of dark lacquered apothecary drawers labelled with glowing micro-LED tags.
# ---------------------------------------------------------------------------
def gen_neo_herb() -> Canvas:
    cv = Canvas(48, 48)
    OUT = C("darkwood", 0)

    # --- 3/4 Top Cabinet Plane (x=3..44, y=4..9) ---
    cv.panel(3, 4, 44, 9, C("wood", 3), C("wood", 5), C("darkwood", 2), OUT)
    cv.px(4, 5, C("yellow", 4))
    cv.px(43, 5, C("yellow", 4))

    # --- Synth-Herb Canisters & Brass Mortar resting ON Top Plane (y=1..7) ---
    # Two glowing glass bio-specimen jars (x=7..12, x=14..19)
    for jx, herb_c, glow_c in ((7, C("green", 4), C("teal", 5)), (14, C("teal", 4), C("glass", 6))):
        cv.frame(jx, 1, jx + 5, 7, C("kuro", 0))
        cv.hline(jx + 1, jx + 4, 1, C("steel", 5))
        cv.rect(jx + 1, 2, jx + 4, 6, C("glass", 2))
        cv.vline(jx + 1, 2, 6, C("glass", 5))
        cv.px(jx + 2, 4, herb_c)
        cv.px(jx + 3, 3, glow_c)
        cv.px(jx + 3, 5, herb_c)
        cv.hline(jx + 1, jx + 4, 6, C("teal", 4))

    # Brass apothecary mortar & pestle (x=24..29, y=2..7)
    cv.line(27, 2, 25, 4, C("yellow", 5))
    cv.frame(24, 4, 29, 7, OUT)
    cv.rect(25, 4, 28, 6, C("yellow", 4))
    cv.px(25, 5, C("yellow", 5))
    cv.px(28, 6, C("yellow", 2))

    # Glowing amber elixir bottle (x=33..36, y=2..7) & red lacquer pill box (x=38..42, y=4..7)
    cv.hline(34, 35, 2, C("yellow", 4))
    cv.frame(33, 3, 36, 7, C("kuro", 0))
    cv.rect(34, 4, 35, 6, C("orange", 4))
    cv.px(34, 4, C("yellow", 5))
    cv.panel(38, 4, 42, 7, C("red", 3), C("red", 4), C("maple", 1), OUT)

    # --- Crown Cornice with Cyan Bus Strip (x=3..44, y=9..11) ---
    cv.panel(3, 9, 44, 11, C("maple", 2), C("red", 3), OUT, OUT)
    cv.hline(6, 41, 10, C("teal", 4))
    for x in range(8, 41, 6):
        cv.px(x, 10, C("glass", 6))

    # --- Main Cabinet Frame & 6x4 Apothecary Drawer Grid (x=4..43, y=12..35) ---
    cv.rect(4, 12, 43, 35, OUT)
    cv.vline(5, 12, 35, C("darkwood", 3))
    cv.vline(42, 12, 35, C("darkwood", 2))

    # 6 columns (x=6..41, width 6 each) x 4 rows (y=12..35, height 6 each)
    special_tags: dict[tuple[int, int], tuple[int, int, int, int]] = {
        (1, 0): C("orange", 5),
        (4, 1): C("pink", 5),
        (0, 2): C("yellow", 5),
        (5, 2): C("orange", 4),
        (3, 3): C("pink", 4),
    }
    for row in range(4):
        for col in range(6):
            dx = 6 + col * 6
            dy = 12 + row * 6
            # Slightly pulled-out 3/4 open drawer at (col=2, row=1) showing synth-herbs!
            if col == 2 and row == 1:
                cv.rect(dx, dy, dx + 5, dy + 5, OUT)
                # Visible 3/4 open top interior with glowing green herb sachets
                cv.hline(dx + 1, dx + 4, dy + 1, C("green", 4))
                cv.px(dx + 2, dy + 1, C("green", 5))
                # Protruding drawer front shifted 1px down-left
                cv.rect(dx, dy + 2, dx + 4, dy + 5, C("wood", 4))
                cv.hline(dx, dx + 4, dy + 2, C("wood", 5))
                cv.px(dx + 1, dy + 3, C("glass", 6))
                cv.px(dx + 2, dy + 3, C("teal", 5))
                cv.px(dx + 3, dy + 4, C("yellow", 4))
                continue

            cv.rect(dx, dy, dx + 5, dy + 5, OUT)
            face_c = C("wood", 3) if (row + col) % 2 == 0 else C("maple", 2)
            cv.rect(dx + 1, dy + 1, dx + 4, dy + 4, face_c)
            cv.hline(dx + 1, dx + 4, dy + 1, C("wood", 4))
            cv.vline(dx + 1, dy + 1, dy + 4, C("wood", 4))
            # Glowing micro-LED tag (top-left of drawer face)
            tag_c = special_tags.get((col, row), C("glass", 6))
            tag_c2 = C("teal", 4) if (col, row) not in special_tags else tag_c
            cv.px(dx + 1, dy + 2, tag_c)
            cv.px(dx + 2, dy + 2, tag_c2)
            # Tiny brass ring pull
            cv.px(dx + 3, dy + 3, C("yellow", 4))

    # --- Protruding Waist Ledge & Lower Sliding Cupboard + Smart-Lock (y=36..46) ---
    cv.panel(3, 36, 44, 37, C("wood", 4), C("wood", 5), OUT, OUT)
    cv.panel(4, 38, 43, 44, C("darkwood", 2), C("maple", 3), C("darkwood", 1), OUT)
    # Left & right recessed crimson cupboard doors
    cv.frame(6, 39, 19, 43, OUT)
    cv.rect(7, 40, 18, 42, C("maple", 2))
    cv.frame(28, 39, 41, 43, OUT)
    cv.rect(29, 40, 40, 42, C("maple", 1))
    # Central cyber smart-lock keypad (x=21..26, y=39..43)
    cv.panel(21, 39, 26, 43, C("kuro", 2), C("steel", 4), OUT, C("kuro", 0))
    cv.px(22, 40, C("teal", 5))
    cv.px(24, 40, C("glass", 6))
    cv.px(22, 42, C("red", 4))
    cv.px(24, 42, C("yellow", 4))

    # Footed base plinth (y=45..46)
    cv.rect(4, 45, 9, 46, OUT)
    cv.hline(5, 8, 45, C("yellow", 3))
    cv.rect(38, 45, 43, 46, OUT)
    cv.hline(39, 42, 45, C("yellow", 3))
    cv.hline(10, 37, 45, C("kuro", 1))

    return cv


# ---------------------------------------------------------------------------
# 7. cp-w02-neo-bons.png — 32x32 (2x2, Class A)
# Clustered miniature cyber-bonsai tree thriving under an illuminated glass halo dome.
# ---------------------------------------------------------------------------
def gen_neo_bons() -> Canvas:
    cv = Canvas(32, 32)
    OUT = C("kuro", 0)

    # --- Illuminated Glass Halo Dome Background (x=4..27, y=2..21) ---
    # Dome interior filled with dark cyber-glass so bonsai & halo ring pop
    for y in range(2, 21):
        if y < 13:
            dy = 12.5 - y
            rx = math.sqrt(max(0.0, 11.6 ** 2 - (dy * 1.08) ** 2))
        else:
            rx = 11.6
        xl = int(round(15.5 - rx))
        xr = int(round(15.5 + rx))
        for x in range(xl, xr + 1):
            on_edge = (x == xl or x == xr or y == 2)
            if on_edge:
                cv.px(x, y, C("glass", 3) if x < 16 else C("glass", 2))
            else:
                cv.px(x, y, C("glass", 1) if (x + y < 22) else C("glass", 0))
    # Top dome outline crown
    cv.hline(11, 20, 2, C("glass", 4))

    # --- Overhead Illuminated LED Halo Ring inside Upper Dome (y=4..7, x=8..23) ---
    for x in range(9, 23):
        cv.px(x, 4, C("teal", 4))
        cv.px(x, 6, C("glass", 6))
    cv.px(8, 5, C("glass", 6))
    cv.px(23, 5, C("teal", 5))
    cv.hline(11, 20, 5, C("glass", 1))
    for x in (11, 15, 16, 20):
        cv.px(x, 6, C("yellow", 5))

    # --- 3/4 Soil & Moss Bed + Glowing Cyan Collar Ring (x=4..27, y=19..23) ---
    cv.panel(4, 20, 27, 23, C("kuro", 2), C("steel", 4), OUT, OUT)
    # Continuous glowing cyan LED ring around dome base
    cv.hline(5, 26, 20, C("teal", 4))
    for x in range(6, 26, 3):
        cv.px(x, 20, C("glass", 6))
    # Moss & soil bed inside basin (x=6..25, y=19..21)
    cv.hline(7, 24, 19, C("moss", 3))
    cv.hline(6, 25, 21, C("soil", 2))
    for mx in (8, 10, 11, 19, 22):
        cv.px(mx, 20, C("moss", 4))
    # Small ornamental garden rock on right of soil bed
    cv.rect(20, 18, 22, 20, C("stone", 3))
    cv.px(20, 18, C("stone", 5))

    # --- Miniature Cyber-Bonsai Tree: Gnarled S-Trunk + Jagged Layered Leaf Clusters ---
    # Twisted gnarled wood trunk & roots (NEVER straight stick)
    trunk_pts = [
        (14, 20), (15, 20), (16, 20), (17, 20),
        (15, 19), (16, 19),
        (16, 18), (17, 18),
        (15, 17), (16, 17),
        (14, 16), (15, 16),
        (13, 15), (14, 15), (15, 15),
        (14, 14), (15, 14),
        (15, 13), (16, 13),
        (15, 12), (16, 12),
        (15, 11),
    ]
    for tx, ty in trunk_pts:
        cv.px(tx, ty, C("wood", 4) if tx <= 15 else C("darkwood", 3))
    # Left & right branch arms
    cv.line(13, 15, 10, 13, C("wood", 3))
    cv.line(16, 13, 20, 12, C("darkwood", 3))
    # Glowing cyan fiber-optic vein along trunk
    cv.px(15, 19, C("teal", 4))
    cv.px(16, 18, C("teal", 5))
    cv.px(15, 16, C("teal", 4))
    cv.px(15, 13, C("teal", 5))

    # Helper to stamp jagged notched mini leaf-pad tufts (NEVER a smooth oval!)
    def draw_leaf_pad(rows: list[tuple[int, int, int]]) -> None:
        # rows: list of (y, x0, x1) with irregular jagged widths & notches
        for idx, (ly, x0, x1) in enumerate(rows):
            for x in range(x0, x1 + 1):
                # Intentional tuft notches so silhouette is ragged miniature foliage
                if idx == 0 and (x - x0) % 3 == 2 and x < x1:
                    continue
                if idx == len(rows) - 1 and (x - x0) % 2 == 1:
                    cv.px(x, ly, C("foliage", 1))
                    continue
                if idx == 0:
                    c = C("foliage", 6) if (x - x0) % 2 == 0 else C("green", 4)
                elif idx == 1:
                    c = C("foliage", 5) if x < (x0 + x1) // 2 else C("foliage", 4)
                else:
                    c = C("foliage", 3) if (x + ly) % 2 == 0 else C("foliage", 2)
                cv.px(x, ly, c)

    # Cluster 1: Left sweeping lower cloud-pad (y=11..14, x=6..13)
    draw_leaf_pad([
        (11, 8, 12),
        (12, 6, 13),
        (13, 7, 13),
        (14, 8, 11),
    ])
    cv.px(7, 12, C("teal", 5))  # bioluminescent cyber-leaf tip

    # Cluster 2: Right mid cloud-pad (y=10..13, x=17..24)
    draw_leaf_pad([
        (10, 18, 23),
        (11, 17, 24),
        (12, 17, 23),
        (13, 19, 22),
    ])
    cv.px(23, 11, C("teal", 5))

    # Cluster 3: Upper apex crown cloud-pad (y=7..10, x=10..20)
    draw_leaf_pad([
        (7, 12, 18),
        (8, 10, 20),
        (9, 11, 19),
        (10, 12, 17),
    ])
    cv.px(13, 7, C("glass", 6))
    cv.px(17, 8, C("teal", 5))

    # Crisp curved glass specular reflection on upper-left of dome (over interior)
    for gx, gy in ((8, 5), (7, 6), (6, 7), (6, 8), (5, 9), (5, 10), (5, 12)):
        cv.px(gx, gy, C("coolwhite", 5))
    cv.px(9, 4, C("glass", 6))

    # --- Front Octagonal Display Pedestal (x=5..26, y=24..30) ---
    cv.panel(5, 24, 26, 29, C("kuro", 2), C("steel", 3), C("kuro", 1), OUT)
    # Crimson lacquer center inset + glowing nutrient readout
    cv.frame(10, 25, 21, 28, OUT)
    cv.rect(11, 26, 20, 27, C("maple", 2))
    cv.hline(12, 16, 26, C("teal", 5))
    cv.px(18, 26, C("yellow", 5))
    cv.px(19, 26, C("pink", 4))
    # Pedestal feet (y=30)
    cv.hline(5, 9, 30, OUT)
    cv.hline(22, 26, 30, OUT)
    cv.hline(6, 8, 29, C("yellow", 3))
    cv.hline(23, 25, 29, C("yellow", 3))

    return cv


# ---------------------------------------------------------------------------
# 8. cp-w02-neo-kiosk.png — 32x48 (2x3, Class A)
# Red-and-gold shrine fortune vending terminal dispensing glowing digital slips.
# ---------------------------------------------------------------------------
def gen_neo_kiosk() -> Canvas:
    cv = Canvas(32, 48)
    OUT = C("kuro", 0)

    # --- 3/4 Shrine-Gable Roof Cap (x=1..30, y=2..11) ---
    for y in range(3, 10):
        half = 10 + (y - 3)
        xl, xr = 15 - half, 16 + half
        cv.hline(xl, xr, y, OUT)
        for x in range(xl + 1, xr):
            rib = (x + y) % 3
            c_idx = (5 if rib == 0 else 3) if x < 16 else (4 if rib == 0 else 2)
            cv.px(x, y, C("kawara", c_idx))
    # Gold ridge beam & upturned crimson-gold eaves
    cv.hline(6, 25, 2, OUT)
    cv.hline(7, 24, 3, C("yellow", 5))
    cv.px(2, 8, C("yellow", 5))
    cv.px(3, 9, C("red", 4))
    cv.px(29, 8, C("yellow", 4))
    cv.px(28, 9, C("red", 3))
    # Central golden shrine crest on roof front (x=13..18, y=5..9)
    cv.frame(13, 5, 18, 9, OUT)
    cv.rect(14, 6, 17, 8, C("yellow", 4))
    cv.px(15, 6, C("yellow", 5))
    cv.px(16, 7, C("red", 4))
    # Eave crimson fascia & warm LED bulbs (y=10..11)
    cv.hline(3, 28, 10, C("red", 4))
    cv.px(2, 10, OUT)
    cv.px(29, 10, OUT)
    cv.px(5, 11, C("orange", 5))
    cv.px(26, 11, C("orange", 5))

    # --- Main 3/4 Red-and-Gold Kiosk Body (x=4..28, y=11..46) ---
    # Right-side dark steel tech flank (x=26..28) for 3/4 cabinet depth
    cv.panel(25, 11, 28, 45, C("kuro", 2), C("steel", 3), C("kuro", 1), OUT)
    for vy in range(16, 40, 4):
        cv.hline(26, 27, vy, C("kuro", 0))
    cv.px(26, 14, C("teal", 5))

    # Front crimson-and-gold shrine cabinet (x=4..25, y=11..45)
    cv.panel(4, 11, 25, 45, C("red", 3), C("red", 4), C("maple", 1), OUT)
    # Gold trim stiles on left & right pillars
    cv.vline(5, 12, 43, C("yellow", 4))
    cv.vline(24, 12, 43, C("yellow", 3))

    # --- Upper Holo-Omikuji Touch Screen (x=7..22, y=13..25) ---
    cv.panel(7, 13, 22, 25, C("navy", 1), C("teal", 4), C("navy", 0), OUT)
    # Rotating golden hexagonal omikuji shaker icon (x=9..14, y=15..22)
    cv.rect(10, 16, 13, 21, C("yellow", 4))
    cv.vline(10, 16, 21, C("yellow", 5))
    cv.hline(10, 13, 18, C("red", 4))
    cv.px(12, 15, C("white", 6))  # stick emerging from shaker!
    # Glowing holo-kanji fortune characters on right of screen (x=16..20, y=15..23)
    cv.hline(16, 20, 15, C("glass", 6))
    cv.vline(18, 15, 19, C("glass", 6))
    cv.px(16, 18, C("teal", 5))
    cv.px(20, 18, C("teal", 5))
    cv.hline(16, 20, 21, C("pink", 5))
    cv.px(17, 22, C("pink", 4))
    cv.px(19, 22, C("yellow", 5))

    # --- 3/4 Angled Control Deck Shelf (x=5..24, y=26..30) ---
    cv.panel(5, 26, 24, 30, C("steel", 3), C("steel", 5), C("kuro", 2), OUT)
    # Arcade fortune buttons & glowing cyan NFC credchip pad
    cv.px(8, 28, C("yellow", 5))
    cv.px(10, 28, C("pink", 5))
    cv.px(12, 28, C("red", 4))
    cv.rect(17, 27, 21, 29, C("teal", 4))
    cv.px(18, 28, C("glass", 6))
    cv.px(19, 28, C("white", 6))

    # --- Dispenser Bay with Glowing Digital Omikuji Slip (x=7..22, y=31..39) ---
    cv.panel(7, 31, 22, 39, C("kuro", 1), OUT, C("steel", 3), OUT)
    cv.hline(9, 20, 32, C("teal", 5))  # illuminated exit slot
    # Glowing digital fortune slip actively dispensing (x=11..17, y=33..38)
    cv.frame(11, 33, 17, 38, C("pink", 4))
    cv.rect(12, 33, 16, 37, C("cream", 6))
    cv.hline(12, 16, 33, C("red", 4))
    cv.px(13, 35, C("red", 4))
    cv.px(15, 35, C("teal", 4))
    cv.px(14, 36, C("pink", 4))

    # --- Lower Gold Auspicious Lattice & Heavy Steel Base (y=40..46) ---
    cv.rect(7, 40, 22, 43, C("maple", 2))
    for gx in range(8, 22, 3):
        cv.px(gx, 41, C("yellow", 4))
        cv.px(gx + 1, 42, C("yellow", 3))
    cv.panel(3, 44, 28, 46, C("kuro", 2), C("steel", 4), OUT, OUT)
    cv.hline(11, 18, 45, C("teal", 4))

    return cv


# ---------------------------------------------------------------------------
# 9. cp-w02-neo-scr.png — 48x32 (3x2, Class A)
# Folding dark frame partition etched with a luminous magenta-gold cyber dragon.
# ---------------------------------------------------------------------------
def gen_neo_scr() -> Canvas:
    cv = Canvas(48, 32)
    OUT = C("kuro", 0)

    # 4 accordion-folded 10px-wide panels: P0(4..13), P1(14..23), P2(24..33), P3(34..43)
    def panel_y_bounds(x: int) -> tuple[int, int, int]:
        p = (x - 4) // 10
        lx = (x - 4) % 10
        slope = lx // 3  # 0..3 px vertical shift across 10px width
        if p % 2 == 0:
            # Forward-angled panel (steps down left->right)
            y_top = 2 + slope
            y_bot = 25 + slope
        else:
            # Receding-angled panel (steps up left->right)
            y_top = 5 - slope
            y_bot = 28 - slope
        return p, y_top, y_bot

    # Draw panel frames & dark translucent-look acrylic glass
    for x in range(4, 44):
        p, yt, yb = panel_y_bounds(x)
        lx = (x - 4) % 10
        fwd = (p % 2 == 0)
        # 2px 3/4 top rail thickness
        cv.px(x, yt, OUT)
        cv.px(x, yt + 1, C("steel", 5 if fwd else 3))
        cv.px(x, yt + 2, C("kuro", 3 if fwd else 2))
        # Bottom frame rail
        cv.px(x, yb - 1, C("kuro", 3 if fwd else 2))
        cv.px(x, yb, OUT)
        # Acrylic interior fill
        if lx == 0 or lx == 9:
            cv.vline(x, yt + 2, yb - 1, C("kuro", 2 if fwd else 1))
        else:
            acrylic_c = C("glass", 1) if fwd else C("navy", 0)
            for y in range(yt + 3, yb - 1):
                # Subtle diagonal acrylic sheen lines
                if (x + y) % 11 == 0 and fwd:
                    cv.px(x, y, C("glass", 2))
                else:
                    cv.px(x, y, acrylic_c)
            # Thin glowing inner LED channel along top & bottom of acrylic
            cv.px(x, yt + 3, C("teal", 3) if fwd else C("teal", 2))
            cv.px(x, yb - 2, C("pink", 2) if fwd else C("pink", 1))

    # Outer left & right vertical outlines + brass hinge knuckles at seams
    _, yt_l, yb_l = panel_y_bounds(4)
    cv.vline(3, yt_l, yb_l + 1, OUT)
    _, yt_r, yb_r = panel_y_bounds(43)
    cv.vline(44, yt_r, yb_r + 1, OUT)

    for seam_x in (13, 23, 33):
        _, yt, yb = panel_y_bounds(seam_x)
        for hy in (yt + 4, (yt + yb) // 2, yb - 4):
            cv.px(seam_x, hy, C("yellow", 4))
            cv.px(seam_x + 1, hy, C("yellow", 3))

    # 3/4 Perpendicular Stabilizer T-Feet at fold vertices (y=26..30)
    for fx, fy in ((4, 26), (13, 29), (23, 26), (33, 29), (43, 26)):
        cv.rect(fx - 1, fy, fx + 2, fy + 1, OUT)
        cv.hline(fx, fx + 1, fy, C("steel", 4))
        cv.px(fx, fy + 1, C("teal", 5))

    # --- Luminous Magenta-Gold Cyber Dragon Etched Across All 4 Panels ---
    # Continuous sinuous spine curve from head (x=8, y=12) across P0..P3 to tail (x=41, y=13)
    spine_pts: list[tuple[int, int]] = []
    for x in range(8, 41):
        # Skip vertical hinge bars so dragon reads behind/inside the 4 framed acrylic panes!
        lx = (x - 4) % 10
        t = (x - 8) / 32.0
        sy = int(round(15.0 - 4.2 * math.sin(t * 2.3 * math.pi)))
        spine_pts.append((x, sy))
        if lx in (0, 9):
            continue
        # Gold belly below, luminous neon magenta body & dorsal scales above
        cv.px(x, sy - 1, C("pink", 4))
        cv.px(x, sy, C("pink", 5) if x % 2 == 0 else C("white", 6))
        cv.px(x, sy + 1, C("yellow", 5) if x % 2 == 0 else C("yellow", 4))
        if x % 3 == 0:
            cv.px(x, sy - 2, C("yellow", 4))  # golden dorsal spines

    # Panel 0 (x=5..12): Fierce Cyber-Dragon Head & Glowing Cyan Pearl
    # Horns & mane
    cv.line(9, 11, 11, 8, C("yellow", 5))
    cv.line(8, 11, 6, 9, C("pink", 5))
    # Snout, glowing cyan eye & open golden jaws
    cv.rect(6, 12, 10, 14, C("pink", 5))
    cv.hline(5, 9, 12, C("yellow", 5))
    cv.px(8, 12, C("glass", 6))  # glowing cyan dragon eye
    cv.hline(6, 9, 15, C("yellow", 4))
    cv.px(5, 14, C("white", 6))  # fang/whisker
    # Glowing cyan cyber-pearl chased by dragon (x=6..8, y=18..20)
    cv.rect(6, 18, 8, 20, C("teal", 4))
    cv.px(7, 19, C("glass", 6))
    cv.px(6, 18, C("white", 6))

    # Panel 1 (x=15..22): Golden 3-Clawed Forelimb & Cyber Cloud Scroll
    cv.line(18, 13, 17, 18, C("pink", 4))
    cv.px(16, 19, C("yellow", 5))
    cv.px(17, 19, C("yellow", 5))
    cv.px(18, 18, C("yellow", 4))
    cv.hline(19, 21, 21, C("teal", 4))

    # Panel 2 (x=25..32): Golden Hind Claw & Circuit Cloud
    cv.line(28, 17, 29, 12, C("pink", 4))
    cv.px(28, 11, C("yellow", 5))
    cv.px(30, 11, C("yellow", 5))
    cv.hline(26, 28, 22, C("teal", 4))
    cv.px(27, 21, C("glass", 6))

    # Panel 3 (x=35..42): Flaring Magenta-Gold Cyber Tail Fin
    cv.line(39, 14, 41, 11, C("pink", 5))
    cv.line(39, 15, 41, 17, C("yellow", 5))
    cv.px(41, 14, C("white", 6))
    cv.px(37, 20, C("teal", 4))
    cv.px(38, 20, C("glass", 5))

    return cv


# ---------------------------------------------------------------------------
# 10. cp-w02-neo-tile.png — 48x32 (3x2, Class C, decal=true)
# Walkable dark slate floor inlaid with glowing crimson and teal octagonal motif.
# ---------------------------------------------------------------------------
def gen_neo_tile() -> Canvas:
    cv = Canvas(48, 32)

    # Base walkable dark slate floor tiles (full 48x32 decal)
    for y in range(32):
        for x in range(48):
            # Subtle dark slate stone variation
            h = (x * 7 + y * 13) % 11
            if h == 0:
                c = C("pavement", 1)
            elif h < 4:
                c = C("asphalt", 2)
            else:
                c = C("asphalt", 1)
            cv.px(x, y, c)

    # Outer beveled slate border & 16px tile mortar seams
    cv.frame(0, 0, 47, 31, C("kuro", 1))
    cv.hline(1, 46, 1, C("asphalt", 3))
    cv.vline(1, 1, 30, C("asphalt", 3))
    for sx in (16, 32):
        cv.vline(sx, 1, 30, C("asphalt", 0))
    cv.hline(1, 46, 16, C("asphalt", 0))

    # Corner crimson & teal temple bracket inlays on the 4 outer corners
    for cx, cy, dx, dy in ((2, 2, 1, 1), (45, 2, -1, 1), (2, 29, 1, -1), (45, 29, -1, -1)):
        cv.hline(cx, cx + 4 * dx, cy, C("teal", 3))
        cv.vline(cx, cy, cy + 3 * dy, C("teal", 3))
        cv.px(cx, cy, C("teal", 5))
        cv.px(cx + 2 * dx, cy + dy, C("red", 3))

    # 3/4 Foreshortened Concentric Octagonal Cyber-Temple Motif centered at (23.5, 15.5)
    for y in range(2, 30):
        for x in range(3, 45):
            dx = abs(x - 23.5)
            dy = abs(y - 15.5) * 1.48  # 3/4 vertical foreshortening
            oct_r = max(dx, dy, (dx + dy) * 0.7071)

            if 19.6 <= oct_r <= 21.0:
                cv.px(x, y, C("kuro", 0))
            elif 18.2 <= oct_r < 19.6:
                # Outer glowing teal octagon ring
                is_vertex = (abs(dx - dy) < 1.2) or dx < 1.2 or dy < 1.5
                cv.px(x, y, C("teal", 4) if is_vertex else C("teal", 3))
            elif 14.5 <= oct_r < 18.2:
                # Recessed dark slate Bagua ring
                cv.px(x, y, C("pavement", 0))
            elif 12.9 <= oct_r < 14.5:
                # Middle glowing crimson lacquer octagon ring
                is_vertex = (abs(dx - dy) < 1.1)
                cv.px(x, y, C("yellow", 3) if is_vertex else C("red", 3))
            elif 7.8 <= oct_r < 12.9:
                # Inner slate ring with radial circuit spokes
                on_axial = (dx < 0.9) or (dy < 1.1)
                on_diag = abs(dx - dy) < 1.0
                if on_axial:
                    cv.px(x, y, C("teal", 3))
                elif on_diag:
                    cv.px(x, y, C("maple", 3))
                else:
                    cv.px(x, y, C("asphalt", 1))
            elif 6.2 <= oct_r < 7.8:
                # Inner glowing teal cyber-octagon
                cv.px(x, y, C("teal", 4))
            elif oct_r < 6.2:
                cv.px(x, y, C("kuro", 1))

    # Crisp Bagua (Eight Trigrams) crimson bars along N, S, E, W of the Bagua ring
    for by in (5, 26):
        cv.hline(21, 26, by, C("red", 4))
    for bx in (8, 39):
        cv.vline(bx, 14, 17, C("red", 4))
    # Diagonal Bagua accent pips
    for px0, py0 in ((13, 7), (34, 7), (13, 24), (34, 24)):
        cv.hline(px0 - 1, px0 + 1, py0, C("maple", 4))

    # Central calm temple lotus-circuit core (x=21..26, y=13..18)
    cv.hline(22, 25, 15, C("red", 3))
    cv.hline(22, 25, 16, C("red", 3))
    cv.vline(23, 14, 17, C("teal", 4))
    cv.vline(24, 14, 17, C("teal", 4))
    cv.px(23, 15, C("yellow", 4))
    cv.px(24, 16, C("yellow", 4))

    return cv


# ---------------------------------------------------------------------------
# Batch Orchestration & 5x2 Contact Sheet (`preview_4x.png` with 4x + 1x inset)
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, object]] = [
    ("cp-w02-neo-gate.png", 64, 64, gen_neo_gate),
    ("cp-w02-neo-lant.png", 16, 48, gen_neo_lant),
    ("cp-w02-neo-alt.png", 48, 48, gen_neo_alt),
    ("cp-w02-neo-lion.png", 32, 48, gen_neo_lion),
    ("cp-w02-neo-tea.png", 48, 32, gen_neo_tea),
    ("cp-w02-neo-herb.png", 48, 48, gen_neo_herb),
    ("cp-w02-neo-bons.png", 32, 32, gen_neo_bons),
    ("cp-w02-neo-kiosk.png", 32, 48, gen_neo_kiosk),
    ("cp-w02-neo-scr.png", 48, 32, gen_neo_scr),
    ("cp-w02-neo-tile.png", 48, 32, gen_neo_tile),
]


def build_preview_4x(saved_paths: list[Path], out_path: Path) -> None:
    cols, rows = 5, 2
    cell_w, cell_h = 300, 320
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (20, 18, 31, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, sp in enumerate(saved_paths):
        c, r = idx % cols, idx // cols
        x0, y0 = c * cell_w, r * cell_h
        # Stage card
        draw.rectangle(
            [x0 + 6, y0 + 24, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(32, 30, 48, 255),
            outline=(65, 66, 87, 255),
        )
        # Subtle 16px-grid checkerboard inside stage
        for cy in range(y0 + 28, y0 + cell_h - 10, 16):
            for cx in range(x0 + 10, x0 + cell_w - 10, 16):
                if ((cx // 16) + (cy // 16)) % 2 == 0:
                    draw.rectangle(
                        [cx, cy, min(cx + 15, x0 + cell_w - 10), min(cy + 15, y0 + cell_h - 10)],
                        fill=(38, 36, 56, 255),
                    )

        im = Image.open(sp).convert("RGBA")
        w, h = im.size
        draw.text((x0 + 8, y0 + 6), f"{idx + 1}. {sp.stem} ({w}x{h})", fill=(221, 226, 232, 255))

        # 4x NEAREST main render
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        px = x0 + (cell_w - im4.width) // 2
        py = y0 + 26 + ((cell_h - 36) - im4.height) // 2
        sheet.alpha_composite(im4, (px, py))

        # 1x inset box in top-right corner of stage
        ib_w = max(w + 10, 36)
        ib_h = max(h + 10, 36)
        ix0 = x0 + cell_w - 10 - ib_w
        iy0 = y0 + 28
        draw.rectangle([ix0, iy0, ix0 + ib_w, iy0 + ib_h], fill=(20, 18, 31, 255), outline=(108, 188, 160, 255))
        sheet.alpha_composite(im, (ix0 + (ib_w - w) // 2, iy0 + (ib_h - h) // 2))

    sheet.save(out_path)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    saved: list[Path] = []
    for fname, ew, eh, fn in ITEMS:
        cv = fn()
        assert (cv.w, cv.h) == (ew, eh), f"{fname}: expected {ew}x{eh}, got {cv.w}x{cv.h}"
        out_p = PIECES_DIR / fname
        cv.save(out_p)
        saved.append(out_p)
        print(f"Wrote {out_p.relative_to(REPO_ROOT)} ({cv.w}x{cv.h})")

    preview_path = BATCH_DIR / "preview_4x.png"
    build_preview_4x(saved, preview_path)
    print(f"Wrote {preview_path.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
