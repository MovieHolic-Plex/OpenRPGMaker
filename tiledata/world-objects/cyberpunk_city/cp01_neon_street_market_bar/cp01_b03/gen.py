#!/usr/bin/env python3
"""Strict 1-pass generator for cyberpunk_city / cp01_neon_street_market_bar / cp01_b03.

10 cyber-arcade, pachinko, and VR center objects locked to fable-city.json (pv=0, av=0, no #000000).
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


def _hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    s = h.strip().lstrip("#")
    r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
    if (r, g, b) == (0, 0, 0):
        raise ValueError("Pure black #000000 is forbidden")
    return (r, g, b, 255)


RAW_PAL = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
P: dict[str, list[tuple[int, int, int, int]]] = {
    k: [_hex_to_rgba(c) for c in v] for k, v in RAW_PAL.items()
}


class PixCanvas:
    """Exact 1x pixel-art RGBA canvas with binary alpha and top-left shading helpers."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px_access = self.im.load()

    def px(self, x: int, y: int, c: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = (0, 0, 0, 0) if c is None else c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int] | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int] | None) -> None:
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

    def bevel_panel(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        hi: tuple[int, int, int, int],
        sh: tuple[int, int, int, int],
    ) -> None:
        """Directional top-left highlight, bottom-right shadow (anti-pillow)."""
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1 - 1, y0, hi)
        self.vline(x0, y0, y1 - 1, hi)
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

    def disc(self, cx: float, cy: float, r: float, c: tuple[int, int, int, int]) -> None:
        r2 = r * r
        for y in range(int(math.floor(cy - r - 1)), int(math.ceil(cy + r + 1)) + 1):
            for x in range(int(math.floor(cx - r - 1)), int(math.ceil(cx + r + 1)) + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.px(x, y, c)

    def ring(self, cx: float, cy: float, r_in: float, r_out: float, c: tuple[int, int, int, int]) -> None:
        ri2, ro2 = r_in * r_in, r_out * r_out
        for y in range(int(math.floor(cy - r_out - 1)), int(math.ceil(cy + r_out + 1)) + 1):
            for x in range(int(math.floor(cx - r_out - 1)), int(math.ceil(cx + r_out + 1)) + 1):
                d2 = (x - cx) ** 2 + (y - cy) ** 2
                if ri2 <= d2 <= ro2:
                    self.px(x, y, c)

    def tri(
        self,
        p0: tuple[float, float],
        p1: tuple[float, float],
        p2: tuple[float, float],
        c: tuple[int, int, int, int],
    ) -> None:
        min_x = int(math.floor(min(p0[0], p1[0], p2[0])))
        max_x = int(math.ceil(max(p0[0], p1[0], p2[0])))
        min_y = int(math.floor(min(p0[1], p1[1], p2[1])))
        max_y = int(math.ceil(max(p0[1], p1[1], p2[1])))

        def edge(a: tuple[float, float], b: tuple[float, float], px_: float, py_: float) -> float:
            return (px_ - a[0]) * (b[1] - a[1]) - (py_ - a[1]) * (b[0] - a[0])

        area = edge(p0, p1, p2[0], p2[1])
        if abs(area) < 1e-6:
            return
        for y in range(min_y, max_y + 1):
            for x in range(min_x, max_x + 1):
                w0 = edge(p1, p2, x + 0.5, y + 0.5)
                w1 = edge(p2, p0, x + 0.5, y + 0.5)
                w2 = edge(p0, p1, x + 0.5, y + 0.5)
                if (area > 0 and w0 >= 0 and w1 >= 0 and w2 >= 0) or (
                    area < 0 and w0 <= 0 and w1 <= 0 and w2 <= 0
                ):
                    self.px(x, y, c)

    def save(self, path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.im.save(path)
        return path


# Shorthand palette aliases
KURO = P["kuro"]        # 0..7 dark indigo-charcoal -> silver
INK = P["ink"]          # 0..2 deep purple-black
STEEL = P["steel"]      # 0..6 dark gunmetal -> bright chrome
KAWARA = P["kawara"]    # 0..7 blue-slate steel
GLASS = P["glass"]      # 0..6 deep navy-teal -> bright neon cyan (#86b8c8, #c4e0e4)
TEAL = P["teal"]        # 0..5 deep teal -> mint cyan
BLUE = P["blue"]        # 0..5 electric blue
NAVY = P["navy"]        # 0..5 deep arcade indigo
PINK = P["pink"]        # 0..5 dark plum -> hot neon magenta/pink
RED = P["red"]          # 0..5 crimson -> bright coral
ORANGE = P["orange"]    # 0..5 burnt orange -> warm neon amber
YELLOW = P["yellow"]    # 0..5 bronze -> bright neon gold (#ecd060, #f8eca0)
GREEN = P["green"]      # 0..5 dark emerald -> glowing matrix green (#68bc74, #a0dca0)
FOLIAGE = P["foliage"]  # 0..6 lime cyber green
WHITE = P["white"]      # 0..6 warm-cool pure bright core (#fcfaf4)
CWHITE = P["coolwhite"] # 0..5 cool metallic white


def gen_arc_cab_a() -> PixCanvas:
    """1. cp-w01-arc-cab-a.png (32x48) — Retro Cyber Fighting Arcade Cabinet."""
    c = PixCanvas(32, 48)
    out = KURO[0]

    # Outer silhouette & 3/4 top hood (y=2..9)
    c.rect(4, 2, 27, 9, out)
    c.bevel_panel(5, 3, 26, 8, KAWARA[3], KAWARA[5], KAWARA[1])
    # Top roof vent louvers + top-left glint
    for vx in (8, 12, 18, 22):
        c.hline(vx, vx + 2, 5, KURO[1])
        c.hline(vx, vx + 2, 6, KAWARA[4])
    c.hline(6, 13, 3, STEEL[5])
    # Front overhang neon strip
    c.hline(4, 27, 9, out)
    c.hline(5, 26, 8, GLASS[5])
    c.hline(9, 17, 8, GLASS[6])

    # Cabinet side cheeks (x=3..28, y=9..45)
    c.rect(3, 9, 28, 45, out)
    c.vline(4, 10, 44, KAWARA[4])   # Left lit cheek edge
    c.vline(5, 10, 44, PINK[4])     # Left neon magenta trim molding
    c.vline(26, 10, 44, PINK[3])    # Right neon magenta trim molding
    c.vline(27, 10, 44, KAWARA[1])  # Right shaded cheek edge

    # Illuminated marquee box (y=10..14, x=6..25)
    c.rect(6, 10, 25, 14, PINK[1])
    c.rect(7, 11, 24, 13, PINK[3])
    c.hline(7, 15, 11, PINK[4])
    # "VS" neon pixel art emblem on marquee
    c.px(9, 11, YELLOW[5]); c.px(10, 12, YELLOW[5]); c.px(11, 13, YELLOW[4]); c.px(12, 12, YELLOW[5]); c.px(13, 11, YELLOW[5])
    c.hline(15, 17, 11, WHITE[6]); c.px(15, 12, GLASS[6]); c.hline(15, 17, 13, GLASS[6])
    c.hline(19, 23, 12, GLASS[5]); c.px(21, 11, YELLOW[5]); c.px(21, 13, PINK[5])

    # Recessed CRT screen bay (y=15..27, x=6..25)
    c.rect(6, 15, 25, 27, KURO[0])
    c.frame(7, 16, 24, 26, KURO[2])
    c.rect(8, 17, 23, 25, NAVY[0])
    # CRT horizon & arena floor
    c.rect(8, 23, 23, 25, NAVY[2])
    c.hline(8, 23, 23, GLASS[4])
    # Dual health bars + timer
    c.hline(9, 14, 18, YELLOW[4])
    c.hline(9, 12, 18, GREEN[5])
    c.px(15, 18, WHITE[6]); c.px(16, 18, WHITE[6])
    c.hline(17, 22, 18, RED[3])
    c.hline(19, 22, 18, YELLOW[4])
    # P1 cyan cyber-fighter (left) + hadouken energy burst
    c.rect(10, 20, 11, 23, GLASS[5])
    c.px(10, 19, WHITE[6])
    c.px(12, 21, GLASS[6]); c.px(13, 21, WHITE[6]); c.px(14, 20, GLASS[5]); c.px(14, 22, GLASS[5])
    # P2 crimson fighter (right)
    c.rect(19, 20, 20, 23, RED[4])
    c.px(19, 19, ORANGE[5])
    c.px(18, 21, ORANGE[4])
    # CRT glass top-left glint
    c.px(8, 17, GLASS[6]); c.px(9, 17, GLASS[5]); c.px(8, 18, GLASS[5])

    # Protruding 3/4 control deck top plane (x=2..29, y=28..33)
    c.rect(2, 28, 29, 34, out)
    c.bevel_panel(3, 28, 28, 32, KAWARA[3], KAWARA[5], KAWARA[2])
    c.hline(3, 28, 33, GLASS[5])  # Glowing cyan deck lip
    # P1 Joystick & 6 buttons
    c.px(7, 31, KURO[1]); c.px(7, 30, STEEL[5]); c.px(7, 29, GLASS[6]); c.px(6, 29, WHITE[6])
    c.px(10, 30, PINK[4]); c.px(11, 30, PINK[5]); c.px(12, 30, YELLOW[4])
    c.px(10, 31, GLASS[5]); c.px(11, 31, GLASS[6]); c.px(12, 31, GREEN[4])
    # P2 Joystick & 6 buttons
    c.px(18, 31, KURO[1]); c.px(18, 30, STEEL[5]); c.px(18, 29, PINK[4]); c.px(17, 29, PINK[5])
    c.px(21, 30, GLASS[5]); c.px(22, 30, GLASS[6]); c.px(23, 30, YELLOW[4])
    c.px(21, 31, PINK[4]); c.px(22, 31, PINK[5]); c.px(23, 31, ORANGE[4])

    # Lower front kickplate & coin door (y=35..45, x=6..25)
    c.bevel_panel(6, 35, 25, 44, KURO[2], KURO[3], KURO[1])
    # Diagonal cyber decal stripes on front corners
    c.line(7, 36, 9, 43, GLASS[4])
    c.line(24, 36, 22, 43, PINK[3])
    # Armored dual coin door (x=11..20, y=36..43)
    c.frame(11, 36, 20, 43, KURO[0])
    c.bevel_panel(12, 37, 19, 42, STEEL[2], STEEL[3], STEEL[1])
    c.rect(13, 38, 14, 39, ORANGE[4]); c.px(13, 38, YELLOW[5])  # Glowing coin reject 1
    c.rect(17, 38, 18, 39, ORANGE[4]); c.px(17, 38, YELLOW[5])  # Glowing coin reject 2
    c.rect(13, 41, 14, 41, KURO[0])
    c.rect(17, 41, 18, 41, KURO[0])

    # Rubberized base plinth & feet (y=45..46)
    c.rect(3, 45, 28, 46, out)
    c.hline(4, 27, 45, KURO[1])
    c.hline(5, 9, 46, STEEL[2])
    c.hline(22, 26, 46, STEEL[2])
    return c


def gen_arc_cab_b() -> PixCanvas:
    """2. cp-w01-arc-cab-b.png (48x48) — Wide Illuminated Rhythm-Game LED Machine."""
    c = PixCanvas(48, 48)
    out = KURO[0]

    # Top canopy & twin angled speaker pods (y=2..11, x=2..45)
    c.rect(3, 2, 44, 11, out)
    # 3/4 top roof bridge
    c.bevel_panel(4, 3, 43, 6, STEEL[3], STEEL[5], STEEL[2])
    c.hline(6, 20, 3, STEEL[6])
    # Left cyan speaker pod (x=3..13, y=5..12)
    c.rect(2, 5, 14, 13, out)
    c.bevel_panel(3, 6, 13, 12, KURO[2], STEEL[4], KURO[1])
    c.ring(8, 9, 1.8, 3.1, GLASS[5])
    c.px(7, 7, GLASS[6]); c.px(8, 9, KURO[0]); c.px(7, 8, WHITE[6])
    # Right cyan speaker pod (x=33..45, y=5..12)
    c.rect(33, 5, 45, 13, out)
    c.bevel_panel(34, 6, 44, 12, KURO[2], STEEL[4], KURO[1])
    c.ring(39, 9, 1.8, 3.1, GLASS[5])
    c.px(38, 7, GLASS[6]); c.px(39, 9, KURO[0]); c.px(38, 8, WHITE[6])

    # Center rhythm marquee (x=15..32, y=7..12)
    c.rect(15, 7, 32, 12, PINK[1])
    c.rect(16, 8, 31, 11, PINK[3])
    for bx, bh, col in ((17, 2, GLASS[6]), (19, 3, WHITE[6]), (21, 1, YELLOW[5]), (23, 3, PINK[5]),
                        (25, 2, GLASS[6]), (27, 3, YELLOW[5]), (29, 2, WHITE[6])):
        c.vline(bx, 11 - bh, 11, col)

    # Main upper cabinet body & side LED equalizer pillars (x=3..44, y=13..27)
    c.rect(3, 13, 44, 27, out)
    # Side equalizer towers
    for row_idx, y in enumerate(range(14, 27)):
        eq_col = PINK[4] if row_idx < 4 else (GLASS[5] if row_idx < 9 else GREEN[4])
        c.hline(4, 6, y, eq_col if row_idx % 2 == 0 else KURO[1])
        c.hline(41, 43, y, eq_col if row_idx % 2 == 0 else KURO[1])

    # Wide widescreen rhythm display (x=7..40, y=13..26)
    c.rect(7, 13, 40, 26, KURO[0])
    c.rect(8, 14, 39, 25, NAVY[0])
    # 6 vertical rhythm note lanes
    lane_xs = (10, 15, 20, 25, 30, 35)
    for lx in lane_xs:
        c.vline(lx, 14, 25, NAVY[2])
        c.vline(lx + 3, 14, 25, NAVY[1])
    # Judgment line near bottom of screen
    c.hline(9, 38, 23, GLASS[5])
    c.hline(12, 35, 23, WHITE[6])
    # Falling neon beat notes & hold trails
    c.rect(11, 16, 12, 17, GLASS[6])
    c.rect(16, 15, 17, 20, PINK[3]); c.hline(16, 17, 20, PINK[5])
    c.rect(21, 19, 22, 20, YELLOW[5])
    c.rect(26, 22, 27, 23, WHITE[6])  # Hit burst!
    c.px(25, 22, YELLOW[5]); c.px(28, 22, YELLOW[5])
    c.rect(31, 17, 32, 18, GLASS[6])
    c.rect(36, 15, 37, 21, TEAL[4]); c.hline(36, 37, 21, GLASS[6])

    # Wide 3/4 touch-slider control deck (x=1..46, y=27..34)
    c.rect(1, 27, 46, 34, out)
    c.bevel_panel(2, 27, 45, 32, STEEL[3], STEEL[5], STEEL[2])
    # Glowing touch slider ribbon across deck
    for sx in range(5, 43):
        sc = GLASS[6] if (sx // 3) % 3 == 0 else (PINK[4] if (sx // 3) % 3 == 1 else YELLOW[4])
        c.px(sx, 30, sc)
        c.px(sx, 31, WHITE[6] if sx % 4 == 0 else sc)
    # 8 illuminated beat buttons above slider
    for bx in range(6, 42, 5):
        c.rect(bx, 28, bx + 2, 29, GLASS[5] if (bx // 5) % 2 == 0 else PINK[4])
        c.px(bx, 28, WHITE[6])
    # Front neon cyan wrist bar
    c.hline(2, 45, 33, GLASS[5])
    c.hline(8, 39, 33, GLASS[6])

    # Lower front cabinet with twin bass subwoofers (x=3..44, y=35..46)
    c.rect(3, 35, 44, 46, out)
    c.bevel_panel(4, 35, 43, 44, KURO[2], KURO[3], KURO[1])
    # Left & Right woofer chambers with cyan underglow rings
    for wx0 in (6, 30):
        c.rect(wx0, 36, wx0 + 11, 43, KURO[0])
        c.ring(wx0 + 5.5, 39.5, 2.0, 3.3, GLASS[5])
        c.disc(wx0 + 5.5, 39.5, 1.3, STEEL[3])
        c.px(wx0 + 5, 39, GLASS[6])
    # Center IC card reader & coin tower (x=20..27)
    c.bevel_panel(20, 36, 27, 43, STEEL[2], STEEL[4], STEEL[1])
    c.rect(22, 37, 25, 39, GREEN[4]); c.px(23, 38, GREEN[5])  # e-Amuse/IC touch pad
    c.rect(23, 41, 24, 42, ORANGE[4])

    # Base feet
    c.hline(4, 43, 45, KURO[1])
    c.hline(5, 12, 46, STEEL[2])
    c.hline(35, 42, 46, STEEL[2])
    return c


def gen_arc_vr() -> PixCanvas:
    """3. cp-w01-arc-vr.png (48x48) — Enclosed Futuristic Motion VR Cockpit Pod."""
    c = PixCanvas(48, 48)
    out = KURO[0]

    # Hydraulic octagonal motion platform at bottom (x=3..44, y=34..46)
    c.rect(5, 34, 42, 46, out)
    c.rect(3, 36, 44, 44, out)
    # 3/4 top deck of platform (y=35..40)
    c.bevel_panel(6, 35, 41, 40, STEEL[2], STEEL[4], STEEL[1])
    c.rect(4, 37, 43, 39, STEEL[3])
    # Hazard chevron stripes along front lip (y=41..42)
    for hx in range(5, 43):
        c.px(hx, 41, YELLOW[4] if (hx // 2) % 2 == 0 else KURO[1])
        c.px(hx, 42, YELLOW[3] if ((hx + 1) // 2) % 2 == 0 else KURO[1])
    # Under-platform neon cyan floor glow + 3 hydraulic pistons
    c.hline(6, 41, 44, GLASS[5])
    c.hline(12, 35, 44, GLASS[6])
    for px0 in (9, 22, 35):
        c.rect(px0, 31, px0 + 3, 36, out)
        c.vline(px0 + 1, 31, 35, STEEL[6])
        c.vline(px0 + 2, 31, 35, STEEL[4])
        c.rect(px0, 43, px0 + 3, 45, STEEL[2])

    # Curved outer aero pod shell & roll-cage arms (x=5..42, y=2..33)
    c.disc(23.5, 18.0, 17.5, out)
    c.rect(6, 12, 41, 32, out)
    # Top aero canopy dome (3/4 top face y=2..12)
    c.bevel_panel(11, 3, 36, 11, CWHITE[3], CWHITE[5], CWHITE[1])
    c.rect(14, 2, 33, 4, CWHITE[4])
    c.hline(15, 27, 3, WHITE[6])  # Crisp top-left dome specular
    # Glowing cyan neural spine down top canopy
    c.rect(22, 3, 25, 11, GLASS[4])
    c.rect(23, 3, 24, 10, GLASS[6])
    c.px(23, 4, WHITE[6])

    # Left & Right armored pod arms (x=6..12 and x=35..41, y=10..32)
    c.bevel_panel(7, 10, 12, 31, CWHITE[2], CWHITE[4], KAWARA[2])
    c.bevel_panel(35, 10, 40, 31, KAWARA[3], CWHITE[3], KAWARA[1])
    # Magenta & cyan telemetry strips on arms
    c.vline(9, 13, 28, PINK[4]); c.vline(8, 14, 20, PINK[5])
    c.vline(38, 13, 28, PINK[3]); c.vline(39, 14, 20, GLASS[5])

    # Dark recessed cockpit interior (x=13..34, y=12..32)
    c.rect(13, 12, 34, 32, KURO[0])
    c.rect(14, 13, 33, 31, NAVY[0])
    # Holographic curved inner HUD walls
    c.vline(14, 14, 29, GLASS[3]); c.vline(33, 14, 29, GLASS[3])
    # Contoured cyber motion seat (x=18..29, y=18..31)
    c.bevel_panel(18, 19, 29, 30, KURO[2], KURO[3], KURO[1])
    # Dual cyan racing harness straps
    c.vline(20, 20, 28, GLASS[5]); c.vline(27, 20, 28, GLASS[5])
    c.rect(21, 25, 26, 26, STEEL[4])  # Harness buckle

    # Articulated suspended VR Visor Helmet Rig (x=17..30, y=12..19)
    c.rect(22, 11, 25, 13, STEEL[4])  # Overhead gimbal arm
    c.rect(17, 13, 30, 19, out)
    c.bevel_panel(18, 14, 29, 18, CWHITE[3], WHITE[6], KAWARA[2])
    # Glowing wrap-around cyber VR eye visor
    c.rect(18, 16, 29, 17, GLASS[5])
    c.hline(19, 25, 16, GLASS[6])
    c.px(20, 16, WHITE[6]); c.px(27, 17, PINK[4])

    # Left & Right motion hand-grip flight controllers (y=24..28)
    c.rect(14, 24, 17, 28, STEEL[3]); c.px(15, 24, YELLOW[5]); c.px(16, 25, GLASS[6])
    c.rect(30, 24, 33, 28, STEEL[3]); c.px(31, 24, YELLOW[5]); c.px(32, 25, GLASS[6])
    return c


def gen_arc_claw() -> PixCanvas:
    """4. cp-w01-arc-claw.png (32x48) — Neon Plushie & Chip Prize Crane Cabinet."""
    c = PixCanvas(32, 48)
    out = KURO[0]

    # 3/4 Top canopy box (x=3..28, y=2..9)
    c.rect(3, 2, 28, 9, out)
    c.bevel_panel(4, 3, 27, 8, PINK[3], PINK[5], PINK[2])
    c.rect(7, 4, 24, 6, PINK[2])
    c.hline(5, 18, 3, WHITE[6])  # Crisp top-left highlight

    # Illuminated top marquee (y=9..13, x=3..28)
    c.rect(3, 9, 28, 13, out)
    c.rect(4, 10, 27, 12, PINK[1])
    # Glowing gold & cyan star / crane header icons
    for sx in (6, 11, 16, 21, 25):
        c.px(sx, 11, YELLOW[5] if sx % 2 == 0 else GLASS[6])
        c.px(sx, 10, YELLOW[4]); c.px(sx, 12, PINK[4])

    # Glass-walled glowing prize showcase (x=3..28, y=14..31)
    c.rect(3, 14, 28, 31, out)
    # Interior lit back/side walls
    c.rect(5, 15, 26, 30, NAVY[1])
    c.hline(5, 26, 15, WHITE[6])  # Bright overhead LED tube
    # Neon corner framing pillars
    c.vline(4, 14, 31, GLASS[6]); c.vline(5, 15, 30, GLASS[4])
    c.vline(27, 14, 31, PINK[4]); c.vline(26, 15, 30, PINK[3])

    # Overhead XY gantry & chrome 3-prong mechanical claw (x=14..20, y=16..22)
    c.hline(6, 25, 16, STEEL[4])
    c.rect(15, 16, 18, 18, YELLOW[4])  # Solenoid trolley
    c.vline(16, 18, 19, STEEL[5])
    c.px(14, 20, STEEL[6]); c.px(15, 19, STEEL[6]); c.px(14, 21, STEEL[5])
    c.px(19, 20, STEEL[5]); c.px(18, 19, STEEL[5]); c.px(19, 21, STEEL[4])
    c.px(16, 20, WHITE[6])

    # Packed cyber plushies & gacha capsules on chamber floor (y=23..30)
    # Prize chute hole on front-left of floor
    c.rect(6, 26, 10, 30, KURO[0])
    c.frame(6, 26, 10, 30, STEEL[4])
    # Pink cyber-bunny plush (x=11..15, y=24..29)
    c.rect(11, 25, 15, 29, PINK[4])
    c.px(11, 23, PINK[5]); c.px(11, 24, PINK[4]); c.px(14, 23, PINK[5]); c.px(14, 24, PINK[4])
    c.px(12, 26, KURO[0]); c.px(14, 26, KURO[0]); c.px(13, 27, WHITE[6])
    # Cyan cyber-cat bot plush (x=16..21, y=24..29)
    c.rect(17, 25, 21, 29, GLASS[5])
    c.px(17, 24, GLASS[6]); c.px(21, 24, GLASS[6])
    c.hline(18, 20, 26, YELLOW[5])  # Cyber visor on plush!
    # Gold data-chip box & spherical gacha capsules (x=21..25, y=23..29)
    c.rect(22, 26, 25, 29, YELLOW[4]); c.px(23, 27, WHITE[6])
    c.rect(7, 23, 9, 25, GREEN[4]); c.px(7, 23, WHITE[6])
    c.rect(22, 23, 24, 25, ORANGE[4]); c.px(22, 23, WHITE[6])
    c.rect(13, 28, 15, 30, GLASS[6]); c.px(14, 29, PINK[5])

    # Crisp diagonal front glass reflection streaks
    c.line(7, 17, 10, 20, GLASS[6])
    c.line(22, 18, 24, 20, WHITE[6])

    # Protruding 3/4 control ledge (x=2..29, y=32..35)
    c.rect(2, 32, 29, 35, out)
    c.bevel_panel(3, 32, 28, 34, PINK[3], PINK[5], PINK[2])
    # Mini cyan joystick + big glowing amber DROP button
    c.px(10, 33, KURO[1]); c.px(10, 32, STEEL[5]); c.px(10, 31, GLASS[6])
    c.rect(18, 32, 20, 33, YELLOW[5]); c.px(18, 32, WHITE[6])

    # Lower front cabinet, prize retrieval flap & coin slot (x=3..28, y=36..46)
    c.rect(3, 36, 28, 46, out)
    c.bevel_panel(4, 36, 27, 44, KAWARA[2], KAWARA[4], KAWARA[1])
    # Neon magenta border panel
    c.frame(5, 37, 26, 43, PINK[3])
    # Left prize retrieval chute flap (x=7..14, y=38..42)
    c.rect(7, 38, 14, 42, KURO[0])
    c.hline(8, 13, 38, STEEL[4])
    c.rect(8, 39, 13, 41, KURO[1])
    # Right coin & IC card module (x=18..24, y=38..42)
    c.bevel_panel(18, 38, 24, 42, STEEL[2], STEEL[4], STEEL[1])
    c.px(20, 39, ORANGE[5]); c.px(22, 39, GLASS[6]); c.hline(19, 23, 41, GREEN[4])

    # Feet
    c.hline(4, 27, 45, KURO[1])
    c.hline(5, 9, 46, STEEL[2]); c.hline(22, 26, 46, STEEL[2])
    return c


def gen_arc_race() -> PixCanvas:
    """5. cp-w01-arc-race.png (48x32) — Sit-On Cyber Hoverbike Racing Arcade Unit."""
    c = PixCanvas(48, 32)
    out = KURO[0]

    # Unified 3/4 arcade platform base (x=2..45, y=22..30)
    c.rect(2, 22, 45, 30, out)
    # Visible 3/4 top diamond-plate floor deck (y=23..26)
    c.bevel_panel(3, 23, 44, 26, STEEL[2], STEEL[4], STEEL[1])
    for gx in range(5, 43, 4):
        c.px(gx, 24, STEEL[3]); c.px(gx + 2, 25, STEEL[3])
    # Front platform fascia with neon cyan racing underglow & hazard accents (y=27..29)
    c.rect(3, 27, 44, 29, KURO[1])
    c.hline(4, 43, 28, GLASS[5])
    c.hline(10, 36, 28, GLASS[6])
    for hx in (4, 5, 42, 43):
        c.px(hx, 27, YELLOW[4]); c.px(hx, 29, YELLOW[3])

    # Left curved cockpit display cabinet facing right toward rider (x=2..18, y=2..25)
    c.rect(2, 3, 18, 25, out)
    # 3/4 top canopy hood (y=3..7)
    c.bevel_panel(3, 3, 17, 7, KAWARA[3], KAWARA[5], KAWARA[2])
    c.hline(4, 14, 3, STEEL[6])
    c.rect(5, 5, 16, 6, PINK[4])  # "TURBO" neon racing marquee strip
    c.hline(7, 13, 5, YELLOW[5])
    # Angled curved cockpit screen (x=5..17, y=8..18)
    c.rect(4, 8, 17, 19, KURO[0])
    c.rect(6, 9, 17, 18, NAVY[0])
    # Cyber highway grid & neon sunset horizon on screen
    c.hline(6, 17, 13, PINK[4])
    c.rect(10, 10, 13, 12, YELLOW[4]); c.hline(11, 12, 10, YELLOW[5])
    c.line(7, 18, 11, 14, GLASS[5])
    c.line(16, 18, 12, 14, GLASS[5])
    c.hline(7, 16, 16, GLASS[4])
    c.px(6, 9, WHITE[6]); c.px(7, 9, GLASS[6])
    # Lower console pedestal & coin box (x=3..16, y=19..25)
    c.bevel_panel(3, 19, 16, 24, KURO[2], STEEL[3], KURO[1])
    c.rect(12, 20, 14, 22, ORANGE[4]); c.px(12, 20, YELLOW[5])

    # Right Sit-On Neon Cyber Hoverbike on hydraulic cradle (x=18..45, y=6..25)
    # Hydraulic chrome motion pivot base (x=25..36, y=20..25)
    c.rect(25, 20, 36, 25, out)
    c.bevel_panel(26, 21, 35, 24, STEEL[3], STEEL[5], STEEL[2])
    c.vline(28, 19, 23, STEEL[6]); c.vline(33, 19, 23, STEEL[6])

    # Hoverbike main sculptural silhouette (x=18..45, y=7..21)
    c.rect(19, 10, 43, 19, out)
    c.rect(21, 8, 27, 13, out)   # Front windscreen & handlebar cowling
    c.rect(36, 8, 44, 16, out)   # Upswept aero tail cowling

    # Front aero nose & glowing cyan windscreen (x=19..26, y=8..16)
    c.tri((18, 14), (25, 8), (25, 17), out)
    c.tri((19, 14), (25, 9), (25, 16), PINK[4])
    c.line(20, 13, 24, 9, GLASS[6])  # Tinted cyan aero visor
    c.px(19, 14, WHITE[6]); c.px(20, 14, YELLOW[5])  # Nose headlight
    # Twin handlebars + glowing HUD dash (x=24..27, y=7..12)
    c.rect(24, 7, 26, 11, KURO[2])
    c.px(25, 7, STEEL[6]); c.px(26, 10, GREEN[5]); c.px(26, 11, GLASS[6])

    # 3/4 Top fuel-cell spine & contoured black rider saddle (x=26..37, y=11..16)
    c.bevel_panel(25, 11, 30, 15, PINK[4], PINK[5], PINK[2])
    c.hline(26, 29, 11, WHITE[6])  # Glossy fairing highlight
    # Stepped black rider seat
    c.bevel_panel(30, 12, 36, 16, KURO[1], KURO[3], KURO[0])
    # Upswept tail cowling & twin plasma thruster nozzles (x=36..44, y=9..16)
    c.bevel_panel(36, 9, 42, 15, PINK[3], PINK[5], PINK[2])
    c.rect(43, 10, 44, 12, GLASS[6]); c.px(44, 11, WHITE[6])
    c.rect(43, 13, 44, 15, YELLOW[5]); c.px(44, 14, WHITE[6])

    # Exposed glowing cyan plasma core & lower hover-fins (x=22..40, y=15..19)
    c.rect(23, 16, 38, 18, KURO[2])
    c.hline(25, 36, 17, GLASS[6])
    c.hline(27, 33, 16, GLASS[5])
    c.hline(21, 26, 19, STEEL[5])  # Front hover-vane
    c.hline(35, 41, 19, STEEL[4])  # Rear hover-vane
    return c


def gen_arc_pach() -> PixCanvas:
    """6. cp-w01-arc-pach.png (48x48) — Twin Chrome-and-Neon Electronic Pachinko/Slot Units."""
    c = PixCanvas(48, 48)
    out = KURO[0]

    # Shared dark base & center chrome conduit pillar
    c.rect(2, 4, 45, 46, out)
    c.vline(23, 5, 45, STEEL[4])
    c.vline(24, 5, 45, STEEL[2])

    # Build Twin Units: Unit 0 (Amber-Gold primary, x=3..22) & Unit 1 (Neon-Pink primary, x=25..44)
    for idx, x0 in enumerate((3, 25)):
        x1 = x0 + 19
        acc_hi = YELLOW[5] if idx == 0 else PINK[5]
        acc_mid = YELLOW[4] if idx == 0 else PINK[4]
        acc_lo = ORANGE[3] if idx == 0 else PINK[2]
        alt_hi = PINK[4] if idx == 0 else YELLOW[4]

        # Top beacon dome lamp sitting on 3/4 roof (y=1..4)
        bx = x0 + 8
        c.rect(bx - 1, 1, bx + 4, 4, out)
        c.rect(bx, 2, bx + 3, 4, acc_mid)
        c.hline(bx, bx + 2, 2, acc_hi)
        c.px(bx, 2, WHITE[6])

        # 3/4 Chrome & steel roof face (y=5..9)
        c.bevel_panel(x0, 5, x1, 9, STEEL[4], STEEL[6], STEEL[2])
        c.hline(x0 + 1, x1 - 3, 5, WHITE[6])

        # Jackpot marquee header (y=10..13)
        c.rect(x0 + 1, 10, x1 - 1, 13, KURO[0])
        c.rect(x0 + 2, 11, x1 - 2, 12, acc_lo)
        # "7 7 7" bright jackpot motif
        for sx in (x0 + 5, x0 + 9, x0 + 13):
            c.hline(sx, sx + 2, 11, WHITE[6])
            c.px(sx + 1, 12, acc_hi)

        # Chrome bezel lined with alternating amber & pink LED bulbs (y=14..29)
        c.bevel_panel(x0, 14, x1, 29, STEEL[4], STEEL[6], STEEL[3])
        for ly in range(15, 29, 2):
            bulb = acc_hi if (ly // 2) % 2 == 0 else alt_hi
            c.px(x0 + 1, ly, bulb)
            c.px(x1 - 1, ly, bulb)

        # Recessed illuminated Pachinko + Digital Slot playfield (x0+2..x1-2, y=15..28)
        c.rect(x0 + 2, 15, x1 - 2, 28, NAVY[0])
        cx, cy = x0 + 9.5, 21.5
        c.ring(cx, cy, 4.2, 5.8, acc_mid)
        # Golden brass pachinko pins & tulip pockets
        for px_off, py_off in ((-4, -3), (4, -3), (-5, 1), (5, 1), (-3, 4), (3, 4), (0, -5), (0, 5)):
            c.px(int(cx + px_off), int(cy + py_off), YELLOW[5])
        # Center 3-reel glowing digital slot LCD (x0+6..x0+13, y=19..23)
        c.frame(x0 + 5, 19, x0 + 14, 24, GLASS[5])
        c.rect(x0 + 6, 20, x0 + 13, 23, KURO[0])
        # Three crisp glowing reel symbols
        c.rect(x0 + 6, 20, x0 + 7, 22, RED[4]); c.px(x0 + 6, 20, WHITE[6])
        c.rect(x0 + 9, 20, x0 + 10, 22, YELLOW[5]); c.px(x0 + 9, 20, WHITE[6])
        c.rect(x0 + 12, 20, x0 + 13, 22, GLASS[6]); c.px(x0 + 12, 20, WHITE[6])
        # Glass reflection glint
        c.line(x0 + 3, 16, x0 + 5, 18, WHITE[6])

        # Protruding 3/4 chrome ball-tray & spin button ledge (y=30..34)
        c.bevel_panel(x0, 30, x1, 34, STEEL[4], STEEL[6], STEEL[2])
        # Tray packed with gleaming silver pachinko balls
        c.rect(x0 + 2, 31, x0 + 12, 32, KURO[1])
        for bx_ball in range(x0 + 3, x0 + 12, 2):
            c.px(bx_ball, 31, WHITE[6])
            c.px(bx_ball + 1, 32, CWHITE[4])
        # Red spin button + chrome rotary shooter dial on right
        c.px(x0 + 14, 31, RED[4]); c.px(x0 + 14, 32, RED[3])
        c.rect(x0 + 16, 31, x0 + 17, 32, YELLOW[5])

        # Lower front cabinet & payout hopper (y=35..45)
        c.bevel_panel(x0, 35, x1, 44, KURO[2], STEEL[3], KURO[1])
        c.frame(x0 + 2, 36, x1 - 2, 43, acc_mid)
        # Lower ball/token payout tray
        c.rect(x0 + 4, 38, x1 - 4, 41, KURO[0])
        c.hline(x0 + 5, x1 - 5, 38, STEEL[4])
        c.hline(x0 + 6, x0 + 11, 40, CWHITE[4])
        # Neon underglow strip at toe kick
        c.hline(x0 + 1, x1 - 1, 45, acc_hi)

    return c


def gen_arc_exch() -> PixCanvas:
    """7. cp-w01-arc-exch.png (32x48) — Armored Steel Token & Credit Exchange Kiosk."""
    c = PixCanvas(32, 48)
    out = KURO[0]

    # Heavy armored 3/4 top roof plate (x=3..28, y=2..10)
    c.rect(3, 2, 28, 46, out)
    c.bevel_panel(4, 3, 27, 9, STEEL[3], STEEL[5], STEEL[2])
    c.hline(5, 19, 3, STEEL[6])
    # Corner armor rivets
    for rx, ry in ((5, 4), (26, 4), (5, 8), (26, 8)):
        c.px(rx, ry, KURO[1])
    # Top glowing emerald status header bar (y=7..8)
    c.rect(7, 6, 24, 8, GREEN[1])
    c.hline(8, 23, 7, GREEN[5])
    c.px(9, 7, WHITE[6]); c.px(13, 7, WHITE[6]); c.px(18, 7, YELLOW[5])

    # Sloped armored cheek guards + recessed upper terminal bay (y=10..26)
    c.bevel_panel(4, 10, 6, 26, STEEL[3], STEEL[5], STEEL[2])
    c.bevel_panel(25, 10, 27, 26, STEEL[2], STEEL[4], STEEL[1])
    c.rect(7, 10, 24, 26, KURO[1])

    # Left: High-contrast credit exchange touchscreen (x=8..17, y=12..24)
    c.frame(8, 12, 17, 24, STEEL[4])
    c.rect(9, 13, 16, 23, TEAL[0])
    c.hline(10, 15, 14, GLASS[6])  # Header UI
    # Token/Credit conversion bars & icon
    c.rect(10, 16, 12, 18, YELLOW[4]); c.px(10, 16, YELLOW[5])  # Coin icon
    c.hline(14, 15, 17, WHITE[6])
    c.hline(10, 15, 20, GREEN[4])
    c.hline(10, 13, 22, GLASS[5])
    c.px(9, 13, WHITE[6])

    # Right: Glowing green card reader & bill acceptor module (x=18..23, y=12..24)
    c.bevel_panel(18, 12, 23, 24, KURO[2], STEEL[3], KURO[0])
    # Luminous green contactless card slot (y=13..18)
    c.rect(19, 13, 22, 18, GREEN[3])
    c.frame(19, 13, 22, 18, GREEN[5])
    c.vline(20, 14, 17, KURO[0])  # Vertical card slit
    c.vline(21, 14, 17, WHITE[6]) # Bright emerald LED guide
    # Bill acceptor slot below (y=20..23)
    c.hline(19, 22, 20, YELLOW[4])
    c.hline(19, 22, 21, KURO[0])
    c.hline(19, 22, 22, GREEN[4])

    # Protruding 3/4 brushed-steel keypad & dispenser shelf (x=4..27, y=27..31)
    c.bevel_panel(4, 27, 27, 31, STEEL[4], STEEL[6], STEEL[2])
    # 3x3 metallic PIN keypad + green confirm button
    for ky in (28, 29, 30):
        for kx in (9, 11, 13):
            c.px(kx, ky, KURO[2])
    c.rect(16, 28, 18, 30, GREEN[4]); c.px(16, 28, GREEN[5])
    c.rect(20, 28, 22, 30, RED[4])

    # Lower reinforced vault cabinet & recessed token cup (x=4..27, y=32..45)
    c.bevel_panel(4, 32, 27, 43, STEEL[2], STEEL[4], STEEL[1])
    c.frame(6, 33, 25, 42, KURO[1])
    # Recessed token dispenser hopper with gleaming gold tokens (x=9..19, y=35..40)
    c.rect(9, 35, 19, 40, KURO[0])
    c.hline(9, 19, 35, STEEL[4])
    for tx in (11, 13, 15, 17):
        c.px(tx, 39, YELLOW[5])
        c.px(tx + 1, 39, YELLOW[3])
    # Heavy vault rotary lock wheel on right (x=21..23, y=36..39)
    c.rect(21, 36, 23, 39, STEEL[5]); c.px(22, 37, KURO[1])

    # Hazard yellow-and-dark steel armored toe kick (y=44..45)
    for hx in range(4, 28):
        c.px(hx, 44, YELLOW[4] if (hx // 2) % 2 == 0 else KURO[1])
        c.px(hx, 45, STEEL[1])
    return c


def gen_arc_prize() -> PixCanvas:
    """8. cp-w01-arc-prize.png (48x32) — Illuminated Arcade Prize Glass Counter."""
    c = PixCanvas(48, 32)
    out = KURO[0]

    # Outer counter silhouette (x=1..46, y=3..30)
    c.rect(1, 3, 46, 30, out)

    # 3/4 Top frame & illuminated glass countertop (y=4..11, x=2..45)
    c.bevel_panel(2, 4, 45, 11, STEEL[4], STEEL[6], STEEL[2])
    c.hline(3, 30, 4, WHITE[6])
    # Inset clear glass top window (x=4..34, y=5..10)
    c.rect(4, 5, 34, 10, GLASS[2])
    c.hline(4, 34, 5, GLASS[4])
    # Diagonal top glass sheen streaks
    c.line(7, 9, 11, 5, GLASS[6])
    c.line(9, 10, 14, 5, WHITE[6])
    c.line(22, 9, 26, 5, GLASS[5])
    # Right-side ticket scanner & POS counter mat (x=36..43, y=5..10)
    c.bevel_panel(36, 5, 43, 10, KURO[1], KURO[3], KURO[0])
    c.rect(38, 6, 41, 8, GLASS[5]); c.px(38, 6, WHITE[6])
    c.px(37, 9, GREEN[5]); c.px(42, 9, PINK[4])

    # Front illuminated glass showcase (y=12..25, x=2..45)
    # Brushed steel corner & divider mullions
    c.vline(2, 12, 25, STEEL[5]); c.vline(45, 12, 25, STEEL[2])
    c.rect(3, 12, 44, 25, NAVY[0])
    # Top internal LED light bar casting glow downward
    c.hline(3, 44, 12, WHITE[6])
    c.hline(3, 44, 13, GLASS[5])
    # Middle horizontal glass shelf (y=19) & bottom showcase deck (y=25)
    c.hline(3, 44, 19, GLASS[5])
    c.hline(3, 44, 25, STEEL[4])
    # Vertical glass bay dividers
    c.vline(16, 13, 24, GLASS[4])
    c.vline(31, 13, 24, GLASS[4])

    # Bay 1 (x=4..15): Hero cyber-mecha figurine (top) & collector game boxes (bottom)
    # Mecha figure
    c.rect(7, 15, 9, 18, WHITE[6]); c.px(8, 14, RED[4]); c.px(6, 16, GLASS[6]); c.px(10, 15, YELLOW[5])
    c.rect(12, 16, 14, 18, PINK[4]); c.px(12, 16, WHITE[6])
    # Lower shelf cartridge boxes
    c.rect(5, 21, 8, 24, PINK[4]); c.px(6, 22, YELLOW[5])
    c.rect(10, 21, 14, 24, GLASS[5]); c.hline(11, 13, 22, WHITE[6])

    # Bay 2 (x=17..30): Neon gaming headsets on stands & glowing cyber-cube
    # Cyan headset on stand (x=19..23, y=14..18)
    c.hline(20, 22, 14, GLASS[6])
    c.vline(19, 15, 17, GLASS[5]); c.vline(23, 15, 17, GLASS[5])
    c.vline(21, 16, 18, STEEL[4])
    # Pink headset on stand (x=25..29, y=14..18)
    c.hline(26, 28, 14, PINK[5])
    c.vline(25, 15, 17, PINK[4]); c.vline(29, 15, 17, PINK[4])
    c.vline(27, 16, 18, STEEL[4])
    # Lower shelf glowing green hyper-cube & plushie
    c.rect(19, 21, 22, 24, GREEN[4]); c.rect(20, 22, 21, 23, WHITE[6])
    c.rect(25, 21, 28, 24, ORANGE[4]); c.px(26, 22, YELLOW[5])

    # Bay 3 (x=32..43): Golden championship trophy, VR visor box & figurines
    c.rect(34, 15, 36, 17, YELLOW[5]); c.px(35, 18, YELLOW[4]); c.px(33, 15, WHITE[6])
    c.rect(39, 15, 42, 18, BLUE[4]); c.hline(39, 42, 16, GLASS[6])
    c.rect(34, 21, 38, 24, KURO[2]); c.hline(35, 37, 22, GLASS[6])  # VR headset box
    c.rect(40, 21, 43, 24, RED[4]); c.px(41, 22, WHITE[6])

    # Subtle front glass reflection highlights
    c.line(5, 15, 7, 17, WHITE[6])
    c.line(33, 20, 35, 22, GLASS[6])

    # Lower armored kickbase with neon cyan/magenta underglow strip (y=26..29)
    c.bevel_panel(2, 26, 45, 29, KURO[2], STEEL[3], KURO[1])
    c.hline(4, 23, 28, GLASS[5])
    c.hline(24, 43, 28, PINK[4])
    return c


def gen_arc_seat() -> PixCanvas:
    """9. cp-w01-arc-seat.png (32x16) — Compact 2-Person Padded Arcade Bench & Drink Holders."""
    c = PixCanvas(32, 16)
    out = KURO[0]

    # Bench outer frame (x=1..30, y=2..13) + 4 legs reaching y=15
    c.rect(1, 2, 30, 13, out)

    # Rear low bolster with bright neon cyan piping (y=3..4, x=2..29)
    c.hline(2, 29, 3, GLASS[6])
    c.hline(2, 29, 4, KURO[2])

    # Left & Right side consoles with built-in circular drink holders (x=2..6, x=25..29, y=4..10)
    c.bevel_panel(2, 4, 6, 10, STEEL[3], STEEL[5], STEEL[2])
    c.rect(3, 6, 5, 8, KURO[0])     # Left cup well
    c.px(3, 5, GLASS[5]); c.px(5, 5, GLASS[5])
    # Tiny neon pink energy drink can sitting in left holder!
    c.rect(4, 5, 5, 7, PINK[4]); c.px(4, 5, WHITE[6])

    c.bevel_panel(25, 4, 29, 10, STEEL[3], STEEL[4], STEEL[1])
    c.rect(26, 6, 28, 8, KURO[0])   # Right empty cup well with cyan LED ring
    c.frame(26, 5, 28, 8, GLASS[5])
    c.px(27, 6, KURO[0]); c.px(27, 7, KURO[0])

    # Twin tufted padded black-vinyl 3/4 seat cushions (Seat 1: x=7..15, Seat 2: x=16..24, y=4..10)
    c.bevel_panel(7, 4, 15, 9, KURO[2], KURO[4], KURO[1])
    c.px(10, 6, KURO[1]); c.px(13, 6, KURO[1])  # Cushion tuft dimples
    c.px(9, 5, KURO[5])                          # Top-left leather sheen

    c.vline(15, 4, 10, KURO[0])                  # Center seam between seats
    c.bevel_panel(16, 4, 24, 9, KURO[2], KURO[3], KURO[1])
    c.px(19, 6, KURO[1]); c.px(22, 6, KURO[1])
    c.px(18, 5, KURO[4])

    # Front cyan seat piping & front steel apron with magenta LED accent (y=10..12)
    c.hline(7, 24, 10, GLASS[5])
    c.hline(8, 14, 10, GLASS[6])
    c.hline(2, 29, 11, STEEL[2])
    c.hline(2, 29, 12, KURO[1])
    c.hline(9, 22, 12, PINK[4])

    # Four sturdy steel legs with rubber feet (y=13..15)
    for lx in (3, 14, 16, 27):
        c.rect(lx, 13, lx + 1, 15, out)
        c.px(lx, 13, STEEL[4])
        c.px(lx, 14, STEEL[3])
    return c


def gen_arc_rug() -> PixCanvas:
    """10. cp-w01-arc-rug.png (48x32, Class C, decal=true) — Neon Geometric Arcade Carpet."""
    c = PixCanvas(48, 32)

    # Full 48x32 walkable rug with 1px beveled corners for clean floor integration
    c.rect(0, 0, 47, 31, KURO[0])
    for cx, cy in ((0, 0), (47, 0), (0, 31), (47, 31)):
        c.px(cx, cy, None)

    # Rubberized carpet binding bevel (top-left lit, bottom-right shaded)
    c.hline(1, 46, 1, KAWARA[3])
    c.vline(1, 1, 30, KAWARA[3])
    c.hline(1, 46, 30, KURO[1])
    c.vline(46, 1, 30, KURO[1])

    # Deep dark-indigo woven carpet pile field (x=2..45, y=2..29)
    for y in range(2, 30):
        for x in range(2, 46):
            # Subtle low-contrast woven wool texture
            weave = NAVY[1] if ((x + y * 2) % 4 == 0) else (INK[0] if ((x * 3 + y) % 7 == 0) else NAVY[0])
            c.px(x, y, weave)

    # Double geometric neon border frame (inset x=3..44, y=3..28)
    c.frame(3, 3, 44, 28, NAVY[3])
    # Corner neon brackets (cyan top-left/bottom-right, magenta top-right/bottom-left)
    c.hline(3, 11, 3, GLASS[5]); c.vline(3, 3, 9, GLASS[5])
    c.hline(36, 44, 28, GLASS[5]); c.vline(44, 22, 28, GLASS[5])
    c.hline(36, 44, 3, PINK[4]); c.vline(44, 3, 9, PINK[4])
    c.hline(3, 11, 28, PINK[4]); c.vline(3, 22, 28, PINK[4])

    # Geometric neon triangles & retro-cyber arcade vector motifs across carpet
    # Triangle 1: Large cyan wireframe/filled triangle (left)
    c.tri((8, 22), (14, 9), (20, 21), NAVY[2])
    c.line(8, 22, 14, 9, GLASS[5])
    c.line(14, 9, 20, 21, GLASS[4])
    c.line(20, 21, 8, 22, GLASS[5])
    c.px(14, 9, GLASS[6])

    # Triangle 2: Overlapping magenta neon triangle (center)
    c.tri((18, 24), (25, 11), (31, 23), PINK[1])
    c.line(18, 24, 25, 11, PINK[4])
    c.line(25, 11, 31, 23, PINK[3])
    c.line(31, 23, 18, 24, PINK[4])
    c.px(25, 11, PINK[5])

    # Triangle 3: Amber-gold inverted cyber triangle (center-right)
    c.tri((29, 8), (40, 9), (34, 20), YELLOW[1])
    c.line(29, 8, 40, 9, YELLOW[4])
    c.line(40, 9, 34, 20, YELLOW[3])
    c.line(34, 20, 29, 8, YELLOW[4])
    c.px(29, 8, YELLOW[5])

    # Small accent triangles, chevrons & pixel confetti sparks
    c.tri((7, 7), (11, 7), (9, 11), YELLOW[4])
    c.tri((37, 24), (41, 20), (42, 25), GLASS[5])
    # Cyber zig-zag wave accents
    for i in range(4):
        zx = 11 + i * 2
        zy = 25 + (i % 2)
        c.px(zx, zy, YELLOW[4])
    for i in range(4):
        zx = 20 + i * 2
        zy = 7 + (i % 2)
        c.px(zx, zy, GLASS[5])
    # Crisp geometric confetti dots
    for dx, dy, dc in (
        (6, 16, PINK[4]),
        (16, 16, YELLOW[4]),
        (24, 18, GLASS[5]),
        (33, 13, PINK[4]),
        (41, 15, YELLOW[4]),
        (28, 25, GLASS[5]),
    ):
        c.px(dx, dy, dc)

    return c


def build_preview_4x(items: list[tuple[str, Path]]) -> Path:
    """Render preview_4x.png: 5x2 grid with 4x NEAREST + 1x native inset."""
    cols, rows = 5, 2
    cell_w, cell_h = 240, 250
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (24, 26, 38, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (name, png_path) in enumerate(items):
        col, row = idx % cols, idx // cols
        x0, y0 = col * cell_w, row * cell_h

        # Card frame & subtle checkerboard stage
        draw.rectangle(
            [x0 + 6, y0 + 24, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(36, 39, 54, 255),
            outline=(70, 78, 104, 255),
        )
        for cy in range(y0 + 28, y0 + cell_h - 10, 12):
            for cx in range(x0 + 10, x0 + cell_w - 10, 12):
                if ((cx // 12) + (cy // 12)) % 2 == 0:
                    draw.rectangle(
                        [cx, cy, min(cx + 11, x0 + cell_w - 10), min(cy + 11, y0 + cell_h - 10)],
                        fill=(42, 46, 63, 255),
                    )

        sp = Image.open(png_path).convert("RGBA")
        w, h = sp.size
        draw.text((x0 + 8, y0 + 6), f"{idx + 1}. {name[:-4]} ({w}x{h})", fill=(228, 234, 246, 255))

        # 4x NEAREST main preview centered in cell
        sp_4x = sp.resize((w * 4, h * 4), Image.NEAREST)
        px = x0 + (cell_w - sp_4x.width) // 2
        py = y0 + 26 + ((cell_h - 34) - sp_4x.height) // 2
        sheet.alpha_composite(sp_4x, (px, py))

        # 1x native inset in top-right corner of stage
        ix = x0 + cell_w - w - 14
        iy = y0 + 30
        draw.rectangle([ix - 3, iy - 3, ix + w + 2, iy + h + 2], fill=(20, 22, 32, 255), outline=(92, 104, 136, 255))
        sheet.alpha_composite(sp, (ix, iy))

    out_path = BATCH_DIR / "preview_4x.png"
    sheet.save(out_path)
    return out_path


def main() -> None:
    specs = [
        ("cp-w01-arc-cab-a.png", (32, 48), gen_arc_cab_a),
        ("cp-w01-arc-cab-b.png", (48, 48), gen_arc_cab_b),
        ("cp-w01-arc-vr.png", (48, 48), gen_arc_vr),
        ("cp-w01-arc-claw.png", (32, 48), gen_arc_claw),
        ("cp-w01-arc-race.png", (48, 32), gen_arc_race),
        ("cp-w01-arc-pach.png", (48, 48), gen_arc_pach),
        ("cp-w01-arc-exch.png", (32, 48), gen_arc_exch),
        ("cp-w01-arc-prize.png", (48, 32), gen_arc_prize),
        ("cp-w01-arc-seat.png", (32, 16), gen_arc_seat),
        ("cp-w01-arc-rug.png", (48, 32), gen_arc_rug),
    ]

    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    written: list[tuple[str, Path]] = []
    for filename, expected_size, fn in specs:
        canvas = fn()
        assert (canvas.w, canvas.h) == expected_size, f"{filename}: got {(canvas.w, canvas.h)} != {expected_size}"
        out_p = canvas.save(PIECES_DIR / filename)
        written.append((filename, out_p))
        print(f"Generated {out_p.relative_to(REPO_ROOT)} ({canvas.w}x{canvas.h})")

    preview_p = build_preview_4x(written)
    print(f"Generated {preview_p.relative_to(REPO_ROOT)} ({len(written)} items, 5x2 grid 4x+1x)")


if __name__ == "__main__":
    main()
