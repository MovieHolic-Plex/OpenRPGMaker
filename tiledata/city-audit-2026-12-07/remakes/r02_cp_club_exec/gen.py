#!/usr/bin/env python3
"""Carbon Medium 1-pass pixel-art generator for r02_cp_club_exec (4 cyberpunk_city objects).

Generates 4 strict orthographic 3/4 top-down cyberpunk indoor/executive sprites
(zero 1-point perspective trapezoid tapering, zero exposed isometric side faces,
>= 5-8px parallel rectangular 3/4 top faces + 1px front edge + 1px eave shadow)
locked to harness/object-gen-v2/palettes/fable-city.json with binary alpha (0/255)
and zero pure black (#000000 == 0px):
  1. cp-ogv2-in-club-speaker-stack.png (32x48, 2x3)
  2. cp-ogv2-in-triple-monitor-rig.png (48x32, 3x2)
  3. cp-ogv2-in-netrunner-recliner.png (32x32, 2x2)
  4. cp-ogv2-in-exec-leather-desk.png  (48x32, 3x2)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent


def _find_repo_root(start: Path) -> Path:
    for p in [start, *start.parents]:
        if (p / "harness" / "object-gen-v2" / "palettes" / "fable-city.json").exists():
            return p
    raise FileNotFoundError("Could not locate repo root containing harness/object-gen-v2")


REPO_ROOT = _find_repo_root(HERE)
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"


def _load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        out[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return out


R = _load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[tuple[int, int, int, int]]] = [
            [CLEAR for _ in range(w)] for _ in range(h)
        ]

    def px(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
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
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.hline(x0, x1, y, c)

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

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

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.buf for px in row]
        im.putdata(flat)
        im.save(path, "PNG")


# ---------------------------------------------------------------------------
# 1. cp-ogv2-in-club-speaker-stack (2x3 -> 32x48)
# Strict orthographic 3/4 view across ALL 3 stacked tiers:
#   - Zero angled side faces; 100% vertical left & right edges on all 3 tiers
#   - Tier 1 Top Amp/EQ Head Unit (x:6..25): clean LED-free 5px brushed-metal
#     parallel rectangular top face (y:2..6) + 1px bright front edge (y:7) +
#     1px dark eave shadow (y:8) + front LED VU/EQ panel & knobs (y:9..12)
#   - Tier 2 Middle Mid-High Speaker Cabinet (x:4..27): clean 5px parallel
#     rectangular top face (y:13..17) + 1px bright front edge (y:18) +
#     1px dark eave shadow (y:19) + vertical horn & twin-mid front (y:20..28)
#   - Tier 3 Lower 18" Subwoofer Bin (x:2..29): clean 5px parallel rectangular
#     top deck (y:29..33) + 1px bright front edge (y:34) + 1px dark eave shadow
#     (y:35) + vertical 18" woofer & dual bass-port front (y:36..45)
# ---------------------------------------------------------------------------
def make_club_speaker_stack() -> Canvas:
    c = Canvas(32, 48)
    kuro = R["kuro"]
    steel = R["steel"]
    asph = R["asphalt"]
    teal = R["teal"]
    pink = R["pink"]
    glass = R["glass"]
    green = R["green"]
    yel = R["yellow"]
    ink = R["ink"]
    pave = R["pavement"]

    # Ground contact shadow & rubber isolation feet strictly under base footprint (x:3..28, y:46)
    c.hline(3, 28, 46, ink[0])
    c.hline(9, 22, 46, pave[0])
    for fx in (4, 5, 6, 7, 24, 25, 26, 27):
        c.px(fx, 46, kuro[1] if fx in (4, 5, 24, 25) else kuro[0])

    # --- TIER 3 (LOWER): Massive 18" Club Subwoofer Bin (x:2..29, y:28..45) ---
    c.hline(2, 29, 28, kuro[0])
    c.vline(2, 28, 45, kuro[0])
    c.vline(29, 28, 45, kuro[0])

    # 5px Clean Parallel Rectangular 3/4 Top Deck (x:3..28, y:29..33)
    c.rect(3, 29, 28, 33, asph[3])
    c.hline(3, 28, 29, steel[3])
    c.hline(5, 26, 29, asph[3])
    c.hline(3, 28, 30, asph[4])
    c.hline(3, 28, 31, asph[3])
    c.hline(3, 28, 32, asph[3])
    c.hline(3, 28, 33, asph[2])
    c.vline(3, 29, 33, steel[3])
    c.vline(28, 29, 33, asph[1])
    # Heavy steel inter-cabinet stacking coupler pads on subwoofer top deck
    c.rect(5, 30, 7, 31, steel[4])
    c.px(5, 30, steel[5])
    c.rect(24, 30, 26, 31, steel[4])
    c.px(24, 30, steel[5])

    # 1px Bright Front Edge Line (y:34) + 1px Dark Eave Shadow (y:35)
    c.hline(3, 28, 34, steel[4])
    c.hline(6, 25, 34, steel[5])
    c.hline(11, 20, 34, glass[6])
    c.hline(2, 29, 35, ink[0])

    # Subwoofer Vertical Front Chassis (x:3..28, y:36..44) + Bottom Frame (y:45)
    c.rect(3, 36, 28, 44, kuro[2])
    c.hline(2, 29, 45, kuro[0])
    c.vline(3, 36, 44, steel[2])
    c.vline(28, 36, 44, kuro[1])

    # Steel corner bumper plates on subwoofer front
    for bx, by in ((3, 36), (27, 36), (3, 43), (27, 43)):
        c.rect(bx, by, bx + 1, by + 1, steel[3])
        c.px(bx, by, steel[5])

    # Inner acoustic baffle (x:5..26, y:36..44)
    c.rect(5, 36, 26, 44, kuro[0])
    for gy in range(37, 42):
        for gx in (6, 7, 24, 25):
            if (gx + gy) % 2 == 0:
                c.px(gx, gy, asph[1])

    # Neon rim lighting inside subwoofer bezel: Magenta top/sides, Cyan bottom
    c.hline(6, 25, 36, pink[4])
    c.hline(10, 21, 36, pink[5])
    c.vline(5, 37, 42, pink[4])
    c.vline(26, 37, 42, pink[3])
    c.px(5, 43, teal[3])
    c.px(26, 43, teal[3])
    c.hline(6, 25, 44, teal[4])
    c.hline(10, 21, 44, glass[5])

    # Dual bass-reflex slot ports (y:42..43)
    c.rect(7, 42, 9, 43, ink[0])
    c.rect(22, 42, 24, 43, ink[0])
    c.hline(7, 9, 41, kuro[1])
    c.hline(22, 24, 41, kuro[1])

    # Massive 18-inch circular subwoofer driver centered at (15.5, 40.0)
    cx, cy = 15.5, 40.0
    for y in range(36, 45):
        for x in range(10, 22):
            dx = x - cx
            dy = y - cy
            d = math.hypot(dx, dy)
            if 3.7 <= d <= 4.6:
                c.px(x, y, steel[3] if (dx + dy) < 0 else kuro[2])
            elif 2.7 <= d < 3.7:
                c.px(x, y, kuro[4] if (dx + dy) < -0.9 else (kuro[3] if (dx + dy) < 0.9 else kuro[1]))
            elif 1.4 <= d < 2.7:
                ang = dx * 0.7 + dy * 0.7
                if ang < -1.1:
                    c.px(x, y, steel[3])
                elif ang < -0.2:
                    c.px(x, y, asph[3])
                elif ang < 0.8:
                    c.px(x, y, asph[2])
                else:
                    c.px(x, y, asph[0])
            elif d < 1.4:
                c.px(x, y, kuro[3] if (dx + dy) <= 0 else kuro[1])
    c.px(15, 39, steel[5])
    c.px(16, 40, pink[3])
    for bx, by in ((12, 37), (19, 37), (12, 43), (19, 43)):
        c.px(bx, by, steel[5])

    # --- TIER 2 (MIDDLE): Dual-Mid + Horn Speaker Cabinet (x:4..27, y:12..28) ---
    c.hline(4, 27, 12, kuro[0])
    c.vline(4, 12, 28, kuro[0])
    c.vline(27, 12, 28, kuro[0])

    # 5px Clean Parallel Rectangular 3/4 Top Face (x:5..26, y:13..17)
    c.rect(5, 13, 26, 17, asph[3])
    c.hline(5, 26, 13, steel[3])
    c.hline(7, 24, 13, asph[3])
    c.hline(5, 26, 14, asph[4])
    c.hline(5, 26, 15, asph[3])
    c.hline(5, 26, 16, asph[3])
    c.hline(5, 26, 17, asph[2])
    c.vline(5, 13, 17, steel[3])
    c.vline(26, 13, 17, asph[2])
    # Flush steel stacking corner plates on middle cabinet top plane
    c.rect(6, 14, 7, 15, steel[4])
    c.px(6, 14, steel[5])
    c.rect(24, 14, 25, 15, steel[4])
    c.px(24, 14, steel[5])

    # 1px Bright Front Edge Line (y:18) + 1px Dark Eave Shadow (y:19)
    c.hline(5, 26, 18, steel[5])
    c.hline(10, 21, 18, glass[6])
    c.hline(4, 27, 19, ink[0])

    # Middle Speaker Cabinet Vertical Front Face (x:5..26, y:20..27) + Bottom Contact Base (y:28)
    c.rect(5, 20, 26, 27, kuro[2])
    c.hline(4, 27, 28, kuro[0])
    c.vline(5, 20, 27, steel[2])
    c.vline(26, 20, 27, kuro[1])

    # Steel corner guards on middle cabinet front
    for bx, by in ((5, 20), (25, 20), (5, 26), (25, 26)):
        c.rect(bx, by, bx + 1, by + 1, steel[3])
        c.px(bx, by, steel[5])

    # Recessed acoustic baffle & Cyan/Magenta side neon rim (x:7..24, y:20..27)
    c.rect(7, 20, 24, 27, kuro[0])
    c.vline(6, 21, 26, teal[4])
    c.vline(25, 21, 26, pink[4])

    # Wide Flare Compression Horn Tweeter (x:8..23, y:20..21)
    c.hline(8, 23, 20, teal[4])
    c.hline(11, 20, 20, glass[5])
    c.hline(8, 23, 21, steel[2])
    c.hline(13, 18, 21, steel[4])
    c.px(15, 21, glass[6])
    c.px(16, 21, teal[5])

    # Twin 8-inch Mid-Woofers side-by-side (y:22..27, centered at x=11.5 and x=19.5)
    for wcx in (11.5, 19.5):
        wcy = 24.5
        for y in range(22, 28):
            for x in range(int(wcx - 3.5), int(wcx + 4.5)):
                dx = x - wcx
                dy = y - wcy
                d = math.hypot(dx, dy)
                if 2.0 <= d <= 3.0:
                    c.px(x, y, kuro[4] if (dx + dy) < 0 else kuro[1])
                elif 1.0 <= d < 2.0:
                    c.px(x, y, asph[3] if (dx + dy) < 0 else asph[1])
                elif d < 1.0:
                    c.px(x, y, steel[5] if (dx + dy) <= 0 else steel[3])

    # --- TIER 1 (TOP): DSP Amp / EQ Rack Head Unit (x:6..25, y:1..12) ---
    c.hline(6, 25, 1, kuro[0])
    c.vline(6, 1, 12, kuro[0])
    c.vline(25, 1, 12, kuro[0])

    # 5px Clean LED-Free Parallel Rectangular Brushed Metal 3/4 Top Plane (x:7..24, y:2..6)
    c.rect(7, 2, 24, 6, asph[3])
    c.hline(7, 24, 2, steel[4])
    c.hline(7, 24, 3, asph[4])
    c.hline(7, 24, 4, asph[4])
    c.hline(7, 24, 5, asph[3])
    c.hline(7, 24, 6, asph[2])
    c.vline(7, 2, 6, steel[3])
    c.vline(24, 2, 6, asph[2])
    # Subtle flush corner rivets on top metal cover (zero LEDs or cutouts)
    c.px(8, 3, steel[4])
    c.px(23, 3, steel[4])
    c.px(8, 5, steel[2])
    c.px(23, 5, steel[2])

    # 1px Bright Front Edge Line (y:7) + 1px Dark Eave Shadow (y:8)
    c.hline(7, 24, 7, steel[5])
    c.hline(11, 20, 7, glass[6])
    c.hline(6, 25, 8, ink[0])

    # Front Control Panel with LED VU/EQ Meter & Rotary Gain Knobs (x:7..24, y:9..11) + Base (y:12)
    c.rect(7, 9, 24, 11, kuro[2])
    c.vline(7, 9, 11, steel[2])
    c.vline(24, 9, 11, kuro[1])
    # Power indicator + input trim knob on left of front panel
    c.px(8, 10, teal[5])
    c.px(9, 10, steel[5])
    c.px(9, 11, kuro[0])
    # Recessed 8-band LED VU/EQ spectrum meter on front panel (x:11..20, y:9..11)
    c.rect(11, 9, 20, 11, kuro[0])
    c.px(12, 10, green[4])
    c.px(12, 9, green[5])
    c.px(13, 10, green[5])
    c.px(14, 10, teal[4])
    c.px(14, 9, teal[5])
    c.px(15, 10, teal[5])
    c.px(15, 9, glass[6])
    c.px(16, 10, yel[4])
    c.px(16, 9, yel[5])
    c.px(17, 10, yel[5])
    c.px(18, 10, pink[4])
    c.px(18, 9, pink[5])
    c.px(19, 10, pink[4])
    c.hline(11, 20, 11, kuro[1])
    # Dual master EQ/gain knobs on right of front panel
    c.px(22, 10, steel[5])
    c.px(23, 10, steel[4])
    c.hline(6, 25, 12, kuro[0])

    return c


# ---------------------------------------------------------------------------
# 2. cp-ogv2-in-triple-monitor-rig (3x2 -> 48x32)
# Strict orthographic 3/4 view:
#   - Zero right side flank or desk corner tapering; desk outer edges x=2 and x=45
#     are 100% straight vertical lines from y=14 down to y=29
#   - 7px parallel rectangular desk top surface (y:15..21) + 1px front edge (y:22)
#     + 1px dark eave shadow (y:23) + vertical front legs/server (y:24..29)
#   - All 3 monitors are pure axis-aligned orthographic rectangles, EACH having
#     a clean 4px parallel rectangular top housing + 1px bright front bezel edge + 1px eave
# ---------------------------------------------------------------------------
def make_triple_monitor_rig() -> Canvas:
    c = Canvas(48, 32)
    kuro = R["kuro"]
    steel = R["steel"]
    asph = R["asphalt"]
    teal = R["teal"]
    pink = R["pink"]
    glass = R["glass"]
    navy = R["navy"]
    green = R["green"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    ink = R["ink"]

    # Contact shadow strictly under floor-touching left leg & right server+leg (NO floating bar or side overhang)
    c.hline(2, 7, 30, ink[0])
    c.hline(32, 45, 30, ink[0])

    # --- UNDER-DESK VERTICAL FRONT STRUCTURE: LEGS, MODESTY RECESS & SERVER (y:24..29) ---
    # Recessed knee space & modesty backplate (x:8..31, y:24..27)
    c.rect(8, 24, 31, 27, ink[0])
    c.hline(8, 31, 27, kuro[0])
    # Braided cables hanging cleanly inside knee recess
    c.line(12, 24, 15, 26, kuro[2])
    c.line(15, 26, 18, 24, teal[2])
    c.line(22, 24, 25, 26, pink[2])
    c.line(25, 26, 28, 24, kuro[2])

    # Under-desk UPS / Cyber-Server Sub-Tower (x:32..39, y:24..29, pure vertical front)
    c.rect(32, 24, 39, 29, kuro[1])
    c.frame(32, 24, 39, 29, kuro[0])
    c.vline(33, 25, 28, steel[2])
    c.hline(34, 38, 25, steel[3])
    c.hline(34, 38, 27, kuro[2])
    c.px(36, 26, green[4])
    c.px(37, 26, teal[5])

    # Left Heavy Steel Desk Leg (x:2..7, y:24..29 - continuous vertical x=2)
    c.rect(2, 24, 7, 29, kuro[2])
    c.frame(2, 24, 7, 29, kuro[0])
    c.vline(3, 24, 28, steel[3])
    c.vline(5, 24, 28, teal[3])

    # Right Heavy Steel Desk Leg (x:40..45, y:24..29 - continuous vertical x=45, ZERO side face)
    c.rect(40, 24, 45, 29, kuro[2])
    c.frame(40, 24, 45, 29, kuro[0])
    c.vline(41, 24, 28, steel[3])
    c.vline(43, 24, 28, teal[3])

    # --- 7px PARALLEL RECTANGULAR 3/4 DESK TOP PLANE (x:2..45, y:14..23) ---
    c.hline(2, 45, 14, kuro[0])
    c.vline(2, 14, 29, kuro[0])   # Continuous vertical left outer edge!
    c.vline(45, 14, 29, kuro[0])  # Continuous vertical right outer edge!

    # 7px flat rectangular brushed carbon-slate desktop surface (x:3..44, y:15..21)
    c.rect(3, 15, 44, 21, asph[2])
    c.hline(3, 44, 15, asph[3])
    c.hline(3, 44, 16, asph[3])
    c.hline(3, 44, 21, kuro[2])
    c.vline(3, 15, 21, steel[2])
    c.vline(44, 15, 21, asph[1])

    # 1px Bright Front Edge Line (y:22) + 1px Dark Eave Shadow (y:23)
    c.hline(3, 44, 22, steel[5])
    c.hline(8, 39, 22, teal[4])
    c.hline(14, 33, 22, glass[5])
    c.hline(2, 45, 23, ink[0])

    # Heavy monitor mount base on rear center of desk (x:21..26, y:15..16)
    c.rect(21, 15, 26, 16, kuro[1])
    c.hline(22, 25, 15, steel[3])

    # --- DESKTOP GEAR ON PARALLEL 7px TOP SURFACE (y:16..20, all axis-aligned) ---
    # Extended dark desk mat (x:14..35, y:16..20)
    c.rect(14, 16, 35, 20, kuro[1])

    # Left Portable Cyberdeck Unit (x:5..12, y:16..20, pure parallel rectangle)
    c.rect(5, 16, 12, 20, steel[3])
    c.frame(5, 16, 12, 20, kuro[0])
    c.rect(6, 17, 11, 18, glass[1])
    c.px(7, 17, teal[5])
    c.px(8, 17, glass[6])
    c.px(10, 17, yel[4])
    c.px(6, 19, red[4])
    c.px(8, 19, yel[4])
    c.hline(9, 11, 19, steel[4])

    # Center Glowing Mechanical Keyboard (x:15..28, y:17..20)
    c.rect(15, 17, 28, 20, kuro[0])
    c.hline(16, 27, 20, kuro[2])
    for kx in range(16, 28):
        c.px(kx, 18, teal[5] if kx % 2 == 0 else glass[5])
        c.px(kx, 19, pink[4] if kx in (16, 26, 27) else teal[4])

    # Gaming Mouse on Pad (x:31..33, y:17..19)
    c.rect(31, 17, 33, 19, steel[3])
    c.px(32, 17, pink[4])

    # Right Neural Audio DAC (x:37..39, y:17..20) & Neon Drink Can (x:41..42, y:16..20)
    c.rect(37, 17, 39, 20, kuro[1])
    c.hline(37, 39, 17, steel[3])
    c.px(37, 19, yel[4])
    c.px(38, 19, teal[4])
    c.rect(41, 16, 42, 20, pink[3])
    c.hline(41, 42, 16, steel[5])
    c.px(41, 18, glass[5])

    # --- ORTHOGRAPHIC TRIPLE MONITOR ARRAY (EACH WITH CLEAN 4px FLAT TOP + 1px EDGE + 1px EAVE) ---
    # 1) Center Primary Ultrawide Monitor (x:16..31, y:1..14)
    c.hline(16, 31, 1, kuro[0])
    c.vline(16, 1, 14, kuro[0])
    c.vline(31, 1, 14, kuro[0])
    # Smooth 4px flat parallel rectangular monitor top housing (y:2..5)
    c.rect(17, 2, 30, 5, asph[3])
    c.hline(17, 30, 2, steel[4])
    c.hline(17, 25, 3, asph[4])
    c.rect(22, 2, 25, 3, steel[3])  # Rear VESA arm bracket cap on top face
    # 1px bright front bezel edge (y:6) + 1px dark screen eave (y:7)
    c.hline(17, 30, 6, steel[5])
    c.hline(16, 31, 7, kuro[0])
    # Glowing center display (y:8..13) + bottom bezel (y:14)
    c.rect(17, 8, 30, 13, navy[0])
    c.hline(17, 30, 8, glass[2])
    c.px(29, 8, pink[4])
    c.px(28, 8, yel[4])
    c.line(19, 12, 22, 9, teal[3])
    c.line(22, 9, 25, 12, teal[3])
    c.line(25, 12, 28, 10, glass[4])
    c.line(19, 12, 25, 12, navy[2])
    for idx, (nx, ny) in enumerate([(19, 12), (22, 9), (25, 12), (28, 10)]):
        c.px(nx, ny, pink[5] if idx in (1, 3) else glass[6])
    c.hline(16, 31, 14, kuro[0])
    c.px(23, 14, teal[5])
    c.px(24, 14, teal[4])

    # 2) Left Wing Monitor (x:4..15, y:2..14 - stepped 1px forward, pure axis-aligned rectangle)
    c.hline(4, 15, 2, kuro[0])
    c.vline(4, 2, 14, kuro[0])
    c.vline(15, 2, 14, kuro[0])
    # Smooth 4px flat parallel rectangular monitor top housing (y:3..6)
    c.rect(5, 3, 14, 6, asph[3])
    c.hline(5, 14, 3, steel[4])
    c.hline(5, 11, 4, asph[4])
    # 1px bright front bezel edge (y:7) + 1px dark screen eave (y:8)
    c.hline(5, 14, 7, steel[5])
    c.hline(4, 15, 8, kuro[0])
    # Glowing green/cyan terminal code display (y:9..13) + bottom bezel (y:14)
    c.rect(5, 9, 14, 13, glass[0])
    c.hline(6, 12, 9, green[4])
    c.hline(6, 10, 10, teal[4])
    c.hline(6, 13, 11, green[5])
    c.hline(6, 9, 12, yel[4])
    c.hline(11, 13, 12, teal[5])
    c.hline(6, 11, 13, green[3])
    c.hline(4, 15, 14, kuro[0])

    # 3) Right Wing Monitor (x:32..43, y:2..14 - stepped 1px forward, pure axis-aligned rectangle)
    c.hline(32, 43, 2, kuro[0])
    c.vline(32, 2, 14, kuro[0])
    c.vline(43, 2, 14, kuro[0])
    # Smooth 4px flat parallel rectangular monitor top housing (y:3..6)
    c.rect(33, 3, 42, 6, asph[3])
    c.hline(33, 42, 3, steel[4])
    c.hline(33, 39, 4, asph[4])
    # 1px bright front bezel edge (y:7) + 1px dark screen eave (y:8)
    c.hline(33, 42, 7, steel[5])
    c.hline(32, 43, 8, kuro[0])
    # Glowing magenta/amber telemetry bars (y:9..13) + bottom bezel (y:14)
    c.rect(33, 9, 42, 13, navy[0])
    c.hline(34, 41, 9, teal[3])
    bar_heights = [2, 4, 3, 4, 2, 3, 4, 2]
    for i, bh in enumerate(bar_heights):
        bx = 34 + i
        for dy in range(bh):
            col = pink[5] if dy == bh - 1 else (pink[3] if i % 2 == 0 else org[4])
            c.px(bx, 13 - dy, col)
    c.hline(32, 43, 14, kuro[0])

    return c


# ---------------------------------------------------------------------------
# 3. cp-ogv2-in-netrunner-recliner (2x2 -> 32x32)
# Strict orthographic 3/4 view:
#   - Smooth unobstructed 5px interior lit parallel rectangular headrest/backrest top plane
#     (y:2..6) + 1px bright front edge (y:7) + 1px dark eave shadow (y:8)
#   - Symmetrical left & right cyber-armrests (x:3..7, x:24..28) with 4px flat top pads
#     (y:14..17) + 1px front edge (y:18) + 1px eave shadow (y:19)
#   - Unbroken 5px interior lit parallel rectangular seat cushion top plane (x:8..23, y:17..21)
#     + 1px bright front edge (y:22) + 1px dark eave shadow (y:23) + 1px front rail (y:24),
#     cleanly separated from the hydraulic swivel pedestal below (y:25..30)
# ---------------------------------------------------------------------------
def make_netrunner_recliner() -> Canvas:
    c = Canvas(32, 32)
    kuro = R["kuro"]
    steel = R["steel"]
    asph = R["asphalt"]
    teal = R["teal"]
    pink = R["pink"]
    glass = R["glass"]
    yel = R["yellow"]
    ink = R["ink"]
    pave = R["pavement"]

    # --- SEPARATED HYDRAULIC COLUMN & 5-STAR PEDESTAL BASE (y:25..30) ---
    # Clear vertical gap around central hydraulic cylinder at y:25..26 (separating seat from base!)
    c.rect(14, 25, 17, 27, kuro[0])
    c.vline(15, 25, 27, steel[4])
    c.vline(16, 25, 27, steel[2])

    # Solid grounded 3/4 pedestal spider base + 4 caster pods (x:6..25, y:27..30, zero pinholes)
    c.hline(7, 24, 27, steel[4])
    c.hline(13, 18, 27, steel[5])
    c.hline(6, 25, 28, kuro[2])
    c.hline(6, 25, 29, ink[0])
    for wx0, wx1 in ((6, 7), (11, 12), (19, 20), (24, 25)):
        c.rect(wx0, 28, wx1, 29, kuro[0])
        c.px(wx0, 28, teal[4])
    c.hline(7, 24, 30, pave[0])

    # --- HIGH-BACK NEURAL-POD BACKREST (x:7..24, y:1..16, pure vertical edges) ---
    c.hline(7, 24, 1, kuro[0])
    c.vline(7, 1, 16, kuro[0])
    c.vline(24, 1, 16, kuro[0])

    # 5px Smooth Lit Parallel Rectangular 3/4 Top Plane of Headrest/Backrest (y:2..6)
    c.rect(8, 2, 23, 6, asph[3])
    c.hline(8, 23, 2, steel[4])
    c.hline(8, 23, 3, asph[4])
    c.hline(8, 23, 4, asph[4])
    c.hline(8, 23, 6, kuro[3])
    # Flush central cybernetic spine Bus-Strip on top plane (unmistakable flat top, not eyes!)
    c.rect(13, 3, 18, 5, steel[2])
    c.hline(14, 17, 4, teal[4])
    c.px(15, 4, glass[6])

    # 1px Bright Front Edge Line (y:7) + 1px Dark Eave Shadow (y:8)
    c.hline(8, 23, 7, steel[5])
    c.hline(12, 19, 7, glass[5])
    c.hline(7, 24, 8, ink[0])

    # Backrest Vertical Front Cushions & Cyan Bucket Piping (x:8..23, y:9..15)
    c.rect(8, 9, 23, 15, kuro[2])
    c.vline(9, 9, 15, teal[4])
    c.vline(22, 9, 15, teal[4])
    # Upper headrest pillow + recessed neural neck-jack port
    c.rect(10, 9, 21, 11, asph[3])
    c.hline(11, 20, 9, asph[4])
    c.rect(14, 10, 17, 11, kuro[0])
    c.px(15, 10, steel[5])
    c.px(16, 10, teal[5])
    # Stitch seam + quilted lumbar cushion
    c.hline(10, 21, 12, kuro[0])
    c.rect(10, 13, 21, 15, asph[2])
    c.hline(11, 20, 13, asph[3])

    # --- SYMMETRICAL LEFT & RIGHT CYBER-DECK ARMRESTS (x:3..7 and x:24..28, y:13..22) ---
    # Left Ergonomic Armrest (x:3..7, pure vertical outer edge x=3)
    c.hline(3, 7, 13, kuro[0])
    c.vline(3, 13, 22, kuro[0])
    c.vline(7, 13, 22, kuro[0])
    c.rect(4, 14, 6, 17, asph[3])  # 4px flat 3/4 top pad
    c.hline(4, 6, 14, asph[4])
    c.px(5, 16, teal[4])
    c.hline(4, 6, 18, steel[5])    # 1px front edge
    c.hline(3, 7, 19, ink[0])      # 1px eave shadow
    c.rect(4, 20, 6, 21, steel[2]) # Front vertical stanchion
    c.hline(3, 7, 22, kuro[0])

    # Right Netrunner Wrist-Keypad Armrest (x:24..28, pure vertical outer edge x=28)
    c.hline(24, 28, 13, kuro[0])
    c.vline(24, 13, 22, kuro[0])
    c.vline(28, 13, 22, kuro[0])
    c.rect(25, 14, 27, 17, kuro[3])  # 4px flat 3/4 cyber-pad top
    c.px(25, 14, teal[5])
    c.px(27, 14, pink[4])
    c.px(25, 16, glass[5])
    c.px(27, 16, yel[4])
    c.hline(25, 27, 18, steel[5])    # 1px front edge
    c.hline(24, 28, 19, ink[0])      # 1px eave shadow
    c.rect(25, 20, 27, 21, steel[2]) # Front vertical stanchion
    c.hline(24, 28, 22, kuro[0])

    # --- 5px PARALLEL RECTANGULAR 3/4 SEAT CUSHION TOP + FRONT EDGE + APRON (x:8..23, y:16..24) ---
    c.hline(8, 23, 16, kuro[0])      # Backrest-to-seat crease
    c.vline(8, 16, 24, kuro[0])
    c.vline(23, 16, 24, kuro[0])

    # 5px flat parallel rectangular seat pan top surface (y:17..21)
    c.rect(9, 17, 22, 21, asph[2])
    c.hline(9, 22, 17, asph[3])
    c.hline(11, 20, 18, asph[4])
    c.hline(11, 20, 19, asph[3])
    c.hline(9, 22, 21, kuro[3])
    # Stitched thigh bolster piping lines on seat top
    c.vline(10, 17, 21, teal[3])
    c.vline(21, 17, 21, teal[3])

    # 1px Bright Front Seat Edge (y:22) + 1px Dark Eave Shadow (y:23) + Front Chassis Rail (y:24)
    c.hline(9, 22, 22, steel[4])
    c.hline(12, 19, 22, glass[5])
    c.hline(8, 23, 23, ink[0])
    c.hline(9, 22, 24, kuro[2])
    c.hline(12, 19, 24, teal[4])
    c.px(8, 24, kuro[0])
    c.px(23, 24, kuro[0])

    return c


# ---------------------------------------------------------------------------
# 4. cp-ogv2-in-exec-leather-desk (3x2 -> 48x32)
# Strict orthographic 3/4 view (Owner-flagged priority fix):
#   - Zero 1-point perspective trapezoid tapering and zero exposed right side flank!
#   - Outer left edge x=3 and outer right edge x=44 are unbroken razor-straight
#     vertical lines from y=7 all the way down to y=28
#   - 8px parallel rectangular dark-walnut + brass-inlay + black-leather top surface (y:8..15)
#     with contract dossier, cyber-slate, banker's lamp & crystal tumbler
#   - 1px gleaming brass front edge line (y:16) + 1px dark eave shadow (y:17)
#   - Symmetrical vertical walnut drawer pedestals & quilted black-leather front (y:18..28)
# ---------------------------------------------------------------------------
def make_exec_leather_desk() -> Canvas:
    c = Canvas(48, 32)
    dw = R["darkwood"]
    wood = R["wood"]
    cedar = R["cedar"]
    kuro = R["kuro"]
    asph = R["asphalt"]
    cream = R["cream"]
    red = R["red"]
    yel = R["yellow"]
    straw = R["straw"]
    org = R["orange"]
    teal = R["teal"]
    glass = R["glass"]
    ink = R["ink"]
    pave = R["pavement"]

    # Ground contact shadow strictly under pedestals (x:3..44, y:29) - NO right flank overhang!
    c.hline(3, 14, 29, ink[0])
    c.hline(15, 32, 29, pave[0])
    c.hline(33, 44, 29, ink[0])

    # Unbroken vertical outer edges x=3 and x=44 from top-back (y=7) to bottom-front (y=28)
    c.hline(3, 44, 7, dw[0])
    c.vline(3, 7, 28, dw[0])
    c.vline(44, 7, 28, dw[0])

    # --- 8px PARALLEL RECTANGULAR WALNUT + BLACK LEATHER DESKTOP (x:4..43, y:8..15) ---
    c.rect(4, 8, 43, 15, dw[4])
    # Rich dark walnut woodgrain highlights across parallel top slab
    c.hline(4, 43, 8, wood[4])
    c.hline(5, 26, 8, wood[5])
    c.hline(4, 43, 15, dw[3])
    c.vline(4, 8, 15, wood[4])
    c.vline(43, 8, 15, dw[2])
    for gy in (10, 12, 14):
        c.hline(5, 8, gy, wood[3])
        c.hline(39, 42, gy, dw[3])

    # Pure Axis-Aligned Brushed Brass Inlay Frame (x:9..38, y:9..14)
    c.hline(9, 38, 9, yel[3])
    c.hline(9, 38, 14, yel[2])
    c.vline(9, 9, 14, yel[4])
    c.vline(38, 9, 14, yel[2])
    c.px(9, 9, yel[5])
    c.px(38, 9, yel[3])

    # Recessed Matte Black Calfskin Leather Desk Pad (x:10..37, y:10..13 - pure parallel rectangle)
    c.rect(10, 10, 37, 13, kuro[1])
    c.line(12, 13, 15, 10, asph[2])
    c.line(13, 13, 16, 10, kuro[2])

    # --- 1px GLEAMING BRASS FRONT EDGE (y:16) + 1px DARK EAVE SHADOW (y:17) ---
    c.hline(4, 43, 16, yel[3])
    c.hline(7, 22, 16, yel[5])
    c.hline(23, 33, 16, yel[4])
    c.hline(3, 44, 17, dw[0])

    # --- SYMMETRICAL VERTICAL FRONT FACADE: WALNUT PEDESTALS & LEATHER CENTER (y:18..28) ---
    # Left Walnut Drawer Pedestal (x:3..14, y:18..28)
    c.rect(4, 18, 13, 27, dw[3])
    c.vline(14, 18, 28, dw[0])
    c.vline(4, 18, 26, yel[3])   # Left brass pilaster
    c.vline(13, 18, 26, yel[2])  # Inner brass pilaster
    # Upper drawer (y:18..21) + brass bar handle
    c.hline(5, 12, 19, wood[3])
    c.hline(7, 10, 20, yel[5])
    # Drawer divider seam (y:22)
    c.hline(5, 12, 22, dw[0])
    # Lower file drawer (y:23..26) + brass bar handle
    c.hline(5, 12, 23, wood[2])
    c.hline(7, 10, 25, yel[4])
    # Brass plinth base (y:27) + bottom border (y:28)
    c.hline(4, 13, 27, yel[3])
    c.hline(3, 14, 28, dw[0])

    # Right Walnut Drawer Pedestal (x:33..44, y:18..28 - 100% symmetrical)
    c.rect(34, 18, 43, 27, dw[2])
    c.vline(33, 18, 28, dw[0])
    c.vline(34, 18, 26, yel[2])  # Inner brass pilaster
    c.vline(43, 18, 26, yel[2])  # Right brass pilaster
    # Upper drawer (y:18..21) + brass bar handle
    c.hline(35, 42, 19, wood[2])
    c.hline(37, 40, 20, yel[4])
    # Drawer divider seam (y:22)
    c.hline(35, 42, 22, dw[0])
    # Lower file drawer (y:23..26) + brass bar handle
    c.hline(35, 42, 23, dw[3])
    c.hline(37, 40, 25, yel[3])
    # Brass plinth base (y:27) + bottom border (y:28)
    c.hline(34, 43, 27, yel[2])
    c.hline(33, 44, 28, dw[0])

    # Center Recessed Quilted Black-Leather Modesty Panel & Megacorp Brass Crest (x:15..32, y:18..28)
    c.rect(15, 18, 32, 26, kuro[1])
    c.hline(15, 32, 18, org[2])  # Subtle warm amber under-eave accent glow
    c.hline(15, 32, 27, ink[0])
    c.hline(15, 32, 28, dw[0])
    for vx in (16, 19, 27, 30):
        c.vline(vx, 19, 25, kuro[0])
        c.vline(vx + 1, 19, 25, asph[2])
    # Central Art-Deco Megacorp Brass Emblem (x:22..25, y:20..24)
    c.rect(22, 20, 25, 24, yel[2])
    c.px(22, 20, yel[5])
    c.px(25, 20, yel[4])
    c.vline(23, 21, 24, yel[4])
    c.vline(24, 21, 24, straw[3])
    c.px(23, 22, kuro[0])
    c.px(24, 22, kuro[0])

    # --- EXECUTIVE DESKTOP PROPS ON 8px TOP SURFACE ---
    # 1) Burnished Brass Banker's Desk Lamp on upper-left (x:5..12, y:2..12)
    c.rect(7, 10, 10, 12, cedar[3])  # Warm golden light pool on walnut
    c.rect(5, 11, 8, 12, yel[3])     # Rectangular brass base
    c.px(5, 11, yel[5])
    c.hline(5, 8, 13, dw[0])
    c.vline(6, 6, 10, yel[3])        # Brass stem
    c.vline(5, 6, 10, dw[1])
    # 3px lit 3/4 rectangular brass lamp hood + 1px front lip + 1px warm glow (x:6..12, y:2..6)
    c.hline(6, 12, 2, dw[0])
    c.rect(6, 3, 12, 4, yel[4])
    c.hline(7, 11, 3, yel[5])
    c.hline(6, 12, 5, yel[5])        # Front brass hood lip
    c.hline(7, 11, 6, org[4])        # Warm glowing filament under-hood

    # 2) Executive Contract Dossier & Glowing Cyber-Slate lying flat on leather pad (y:10..13)
    # Crisp executive paper contract sheet with fine ink lines & red seal (x:16..21, y:10..13)
    c.rect(16, 10, 21, 13, cream[5])
    c.hline(16, 21, 13, cream[3])
    c.hline(17, 19, 11, cream[1])
    c.hline(17, 18, 12, cream[1])
    c.px(20, 12, red[3])             # Crimson corporate seal

    # Sleek obsidian & brass cyber-slate lying flat on leather pad (x:24..31, y:10..13)
    c.rect(24, 10, 31, 13, kuro[0])
    c.hline(24, 31, 13, yel[3])
    c.rect(25, 11, 30, 12, glass[1])
    c.hline(25, 28, 11, teal[5])
    c.px(29, 11, yel[4])
    c.hline(26, 30, 12, glass[5])

    # 3) Gold Fountain Pen, Front Brass Nameplate & Crystal Whiskey Tumbler (x:33..42)
    c.line(33, 12, 35, 10, yel[4])   # Gold pen resting on pad
    c.px(35, 10, yel[5])
    c.rect(33, 13, 37, 14, dw[0])    # Brass executive nameplate
    c.hline(34, 36, 14, yel[5])
    # Crystal whiskey tumbler on brass coaster (x:40..42, y:9..12)
    c.hline(40, 42, 12, yel[3])
    c.rect(40, 9, 42, 11, glass[4])
    c.hline(40, 42, 9, glass[6])     # Crisp 3/4 rim highlight
    c.hline(40, 42, 10, org[4])
    c.px(41, 11, org[3])

    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    sprites = {
        "cp-ogv2-in-club-speaker-stack.png": make_club_speaker_stack(),
        "cp-ogv2-in-triple-monitor-rig.png": make_triple_monitor_rig(),
        "cp-ogv2-in-netrunner-recliner.png": make_netrunner_recliner(),
        "cp-ogv2-in-exec-leather-desk.png": make_exec_leather_desk(),
    }
    for fname, canvas in sprites.items():
        out_path = OUT_DIR / fname
        canvas.save(out_path)
        print(f"Wrote {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
