#!/usr/bin/env python3
"""Carbon Medium 1-pass pixel-art generator for r01_cp_med (5 cyberpunk_city objects).

Generates 5 Gold-standard 3/4 top-down cyberpunk medical/office sprites strictly
locked to harness/object-gen-v2/palettes/fable-city.json with binary alpha (0/255)
and zero pure black (#000000 == 0px):
  1. cp-ogv2-in-surgical-cyber-chair      (2x3 -> 32x48)
  2. cp-ogv2-in-cyberarm-display-case     (3x3 -> 48x48)
  3. cp-ogv2-in-biomonitor-console        (2x2 -> 32x32)
  4. cp-ogv2-in-prototype-cyber-stasis-vat(2x3 -> 32x48)
  5. cp-ogv2-in-smart-glass-partition     (3x2 -> 48x32)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent


def _find_repo_root(start: Path) -> Path:
    for p in (start, *start.parents):
        if (p / "harness" / "object-gen-v2" / "palettes" / "fable-city.json").exists():
            return p
    raise FileNotFoundError("Could not locate repo root containing fable-city.json")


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

    def box(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(rx, 0.001)
                dy = (y - cy) / max(ry, 0.001)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, c)

    def rot_ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        deg: float,
        c: tuple[int, int, int, int],
    ) -> None:
        rad = math.radians(deg)
        ca, sa = math.cos(rad), math.sin(rad)
        pad = max(rx, ry) + 2
        x0 = max(0, int(math.floor(cx - pad)))
        x1 = min(self.w - 1, int(math.ceil(cx + pad)))
        y0 = max(0, int(math.floor(cy - pad)))
        y1 = min(self.h - 1, int(math.ceil(cy + pad)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                ux = (x - cx) * ca + (y - cy) * sa
                uy = -(x - cx) * sa + (y - cy) * ca
                if (ux / rx) ** 2 + (uy / ry) ** 2 <= 1.0:
                    self.px(x, y, c)

    def poly(self, pts: list[tuple[float, float]], c: tuple[int, int, int, int]) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.01
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[i] - 0.5))
                xb = int(math.floor(xs[i + 1] + 0.5))
                self.hline(xa, xb, y, c)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.buf for px in row]
        im.putdata(flat)
        im.save(path, "PNG")


def draw_ground_shadow(c: Canvas, cx: float, cy: float, rx: float, ry: float, deg: float = 0.0) -> None:
    c.rot_ellipse(cx, cy, rx, ry, deg, R["pavement"][0])
    c.rot_ellipse(cx + 0.4, cy, max(1.0, rx - 1.3), max(1.0, ry - 0.7), deg, R["asphalt"][0])


# ---------------------------------------------------------------------------
# 1. cp-ogv2-in-surgical-cyber-chair (32x48, 2x3)
# Strict orthographic 3/4 view:
#   - Vertical outer outlines on all parts (zero octagonal/trapezoid bevels)
#   - Overhead surgical head-unit: 5px flat rectangular top (y=1..5) + 1px edge (y=6) + 1px shadow (y=7)
#   - Upright backrest housing: 5px flat rectangular top (y=11..15) + 1px edge (y=16) + 1px shadow (y=17)
#   - Flanking robotic arm gantries: 4px flat rectangular shoulder tops + vertical chrome actuators
#   - Padded armrests: 5px flat rectangular top (y=22..26) + 1px edge (y=27) + 1px shadow (y=28)
#   - Main seat pan: 6px unified flat rectangular cushion top (y=24..29) + 1px edge (y=30) + 1px shadow (y=31)
#   - Hydraulic base deck: 5px flat rectangular metal top (y=37..41) + 1px edge (y=42) + front plinth
# ---------------------------------------------------------------------------
def build_surgical_cyber_chair() -> Canvas:
    c = Canvas(32, 48)
    K = R["kuro"]
    S = R["steel"]
    T = R["teal"]
    G = R["glass"]
    CW = R["coolwhite"]
    NV = R["navy"]
    RD = R["red"]
    YL = R["yellow"]
    OR = R["orange"]
    PK = R["pink"]

    # Strictly aligned orthogonal ground contact shadow (x=6..25, y=46 — zero right overhang)
    c.hline(6, 25, 46, R["pavement"][0])
    c.hline(8, 24, 46, R["asphalt"][0])

    # --- 1) Rectangular 3/4 Hydraulic Base Platform (x=6..25, y=36..45) ---
    c.rect(6, 36, 25, 45, S[0])
    # 5px smooth flat rectangular brushed-steel base top plane (y=37..41, x=7..24)
    c.rect(7, 37, 24, 41, S[3])
    c.hline(7, 24, 41, S[4])
    # Localized brushed-metal flecks & recessed caution pips on flat deck
    c.hline(8, 11, 38, S[4])
    c.hline(20, 23, 39, S[2])
    c.px(8, 40, YL[4])
    c.px(23, 40, YL[4])
    c.vline(11, 37, 41, S[2])
    c.vline(20, 37, 41, S[2])
    # 1px bright front-edge highlight line (y=42)
    c.hline(7, 24, 42, CW[5])
    c.hline(19, 24, 42, S[6])
    # 1px dark eave/riser shadow (y=43) + 1px vertical front base face (y=44)
    c.hline(7, 24, 43, NV[0])
    c.hline(7, 24, 44, S[2])
    c.hline(11, 20, 44, T[3])
    c.px(9, 44, OR[3])
    c.px(22, 44, OR[3])

    # Central hydraulic piston column rising from rear-center of base deck (x=12..19, y=35..38)
    c.rect(12, 35, 19, 38, S[0])
    c.vline(13, 35, 38, S[4])
    c.vline(14, 35, 38, S[5])
    c.vline(15, 35, 38, S[3])
    c.vline(16, 35, 38, S[2])
    c.vline(17, 35, 38, S[1])
    c.vline(18, 35, 38, K[1])
    c.hline(13, 18, 39, K[2])

    # --- 2) Overhead Surgical Head-Unit / Laser Visor Box (x=10..21, y=0..9) ---
    c.rect(10, 0, 21, 9, S[0])
    # 5px smooth parallel rectangular brushed-steel top surface (y=1..5, x=11..20)
    c.rect(11, 1, 20, 5, S[3])
    c.hline(11, 20, 5, S[4])
    c.hline(12, 16, 2, S[4])
    c.hline(16, 19, 4, S[2])
    # 1px bright front-edge highlight line (y=6)
    c.hline(11, 20, 6, CW[5])
    c.hline(18, 20, 6, S[6])
    # 1px dark eave shadow (y=7)
    c.hline(11, 20, 7, NV[0])
    # Vertical front surgical visor lamp face (y=8..9)
    c.hline(11, 20, 8, T[5])
    c.hline(13, 18, 8, G[6])
    c.hline(11, 20, 9, G[0])
    c.hline(12, 19, 9, T[2])

    # --- 3) Upright Cybernetic Backrest Housing (x=7..24, y=10..23) ---
    c.rect(7, 10, 24, 23, K[0])
    # 5px smooth parallel rectangular top surface of backrest housing (y=11..15, x=8..23)
    c.rect(8, 11, 23, 15, S[3])
    c.hline(8, 23, 15, S[4])
    c.hline(12, 19, 11, S[2])  # subtle contact under head-unit
    c.hline(9, 13, 13, S[4])
    c.hline(19, 22, 13, S[2])
    c.px(14, 13, T[4])
    c.px(17, 13, T[4])
    # 1px bright front-edge highlight line of backrest (y=16)
    c.hline(8, 23, 16, CW[5])
    c.hline(19, 23, 16, S[6])
    # 1px dark eave shadow under backrest top rim (y=17)
    c.hline(8, 23, 17, NV[0])
    # Shaded Vertical Front Backrest Face (y=18..23, x=8..23 — clearly darker than horizontal seat!)
    c.vline(8, 18, 23, S[4])
    c.vline(9, 18, 23, S[2])
    c.vline(22, 18, 23, S[2])
    c.vline(23, 18, 23, S[1])
    c.rect(10, 18, 21, 23, NV[0])
    c.hline(10, 21, 18, K[2])
    c.hline(10, 21, 19, NV[1])
    c.hline(10, 21, 21, K[2])
    c.hline(10, 21, 22, NV[1])
    # Central neural-jack spine rail on vertical backrest face
    c.vline(15, 18, 22, K[0])
    c.vline(16, 18, 22, S[2])
    c.px(15, 19, T[5])
    c.px(16, 21, T[4])

    # --- 4) Upper Flanking Robotic Surgical Arm Gantries (Left x=2..6, Right x=25..29, y=11..20) ---
    # Left robotic surgical arm unit (strictly vertical outer edge x=2)
    c.rect(2, 11, 6, 20, S[0])
    # 4px flat rectangular shoulder top (y=12..15, x=3..6)
    c.rect(3, 12, 6, 15, S[3])
    c.hline(3, 6, 15, S[4])
    c.px(4, 13, S[5])
    # 1px bright front edge (y=16) + 1px dark shadow (y=17) + vertical servo & laser head (y=18..20)
    c.hline(3, 6, 16, CW[5])
    c.hline(3, 6, 17, NV[0])
    c.rect(3, 18, 5, 19, S[3])
    c.px(3, 18, S[5])
    c.px(4, 18, RD[4])
    c.px(6, 19, T[5])

    # Right robotic surgical arm unit (strictly vertical outer edge x=29)
    c.rect(25, 11, 29, 20, S[0])
    # 4px flat rectangular shoulder top (y=12..15, x=25..28)
    c.rect(25, 12, 28, 15, S[3])
    c.hline(25, 28, 15, S[4])
    c.px(27, 13, S[2])
    # 1px bright front edge (y=16) + 1px dark shadow (y=17) + vertical servo & optical sensor (y=18..20)
    c.hline(25, 28, 16, S[6])
    c.hline(25, 28, 17, NV[0])
    c.rect(26, 18, 28, 19, S[2])
    c.px(26, 18, S[4])
    c.px(27, 18, PK[4])
    c.px(25, 19, T[4])

    # --- 5) Main 3/4 Horizontal Seat Pan Cushion + Vertical Front Apron (x=8..23, y=23..35) ---
    c.rect(8, 23, 23, 35, K[0])
    # 6px smooth, unmistakably lit horizontal sitting cushion top surface (y=24..29, x=9..22)
    c.rect(9, 24, 22, 29, K[4])
    c.hline(9, 22, 24, K[3])
    c.hline(9, 22, 29, K[5])
    # Subtle medical upholstery grain dots (keeps entire 14x6 seat top ONE unified horizontal plane!)
    c.hline(11, 15, 26, K[5])
    c.hline(17, 20, 27, K[3])
    c.px(10, 25, T[3])
    c.px(21, 25, T[3])
    # 1px crisp bright front-edge highlight line of seat cushion (y=30)
    c.hline(9, 22, 30, CW[5])
    c.hline(18, 22, 30, CW[4])
    # 2px dark under-seat eave shadow (y=31..32)
    c.hline(9, 22, 31, NV[0])
    c.hline(9, 22, 32, K[0])
    # Vertical front seat fascia & sterile chrome leg-restraint bar (y=33..34, x=9..22)
    c.hline(9, 22, 33, S[4])
    c.px(10, 33, T[5])
    c.px(21, 33, T[4])
    c.px(13, 33, CW[5])
    c.px(18, 33, CW[5])
    c.hline(9, 22, 34, K[2])

    # --- 6) Left & Right 3/4 Padded Armrests (x=3..7 and x=24..28, y=21..33 — 3x5 flat tops!) ---
    # Left armrest (strictly vertical sides x=3..7, separate from seat x=8..23!)
    c.rect(3, 21, 7, 33, K[0])
    # 5px flat rectangular padded armrest top (y=22..26, x=4..6)
    c.rect(4, 22, 6, 26, K[4])
    c.hline(4, 6, 24, S[4])      # flush chrome wrist-restraint strap
    c.hline(4, 6, 26, K[5])
    # 1px bright front edge (y=27) + 1px dark shadow (y=28) + 4px vertical front post (y=29..32)
    c.hline(4, 6, 27, CW[5])
    c.hline(4, 6, 28, NV[0])
    c.rect(4, 29, 6, 32, S[3])
    c.vline(4, 29, 32, S[4])
    c.px(5, 30, T[5])

    # Right armrest (strictly vertical sides x=24..28)
    c.rect(24, 21, 28, 33, K[0])
    # 5px flat rectangular padded armrest top (y=22..26, x=25..27)
    c.rect(25, 22, 27, 26, K[4])
    c.hline(25, 27, 24, S[3])    # flush wrist clamp
    c.px(25, 26, T[5])           # flush holo-control pip
    c.px(27, 26, OR[4])
    # 1px bright front edge (y=27) + 1px dark shadow (y=28) + 4px vertical front post (y=29..32)
    c.hline(25, 27, 27, CW[4])
    c.hline(25, 27, 28, NV[0])
    c.rect(25, 29, 27, 32, S[2])
    c.vline(25, 29, 32, S[3])
    c.px(26, 30, T[4])

    return c


# ---------------------------------------------------------------------------
# 2. cp-ogv2-in-cyberarm-display-case (48x48, 3x3)
# Strict orthographic 3/4 view:
#   - 100% straight vertical left/right outer outlines (x=3 and x=44 from y=2 to y=44)
#   - 6px uninterrupted parallel rectangular brushed-metal top plane (y=3..8)
#   - 1px bright front-edge line (y=9) + 2px dark eave shadow (y=10..11)
#   - Vertical front header with 2 status modules (y=12..15), vertical glass vitrine (y=16..32),
#     and vertical lower security drawer cabinet (y=33..44)
# ---------------------------------------------------------------------------
def build_cyberarm_display_case() -> Canvas:
    c = Canvas(48, 48)
    K = R["kuro"]
    S = R["steel"]
    T = R["teal"]
    G = R["glass"]
    CW = R["coolwhite"]
    NV = R["navy"]
    RD = R["red"]
    YL = R["yellow"]
    PK = R["pink"]
    TL = R["tile"]

    # Strictly aligned orthogonal ground contact shadow (x=3..44, y=45 — zero side overhang)
    c.hline(3, 44, 45, R["pavement"][0])
    c.hline(5, 42, 45, R["asphalt"][0])

    # Master rectangular cabinet silhouette: strictly vertical outer edges x=3 and x=44 (y=2..44)
    c.rect(3, 2, 44, 44, S[0])

    # --- 1) 6px Smooth Parallel Rectangular Brushed-Metal Top Plane (y=3..8, x=4..43) ---
    c.rect(4, 3, 43, 8, S[3])
    c.hline(4, 43, 7, S[4])
    c.hline(4, 43, 8, S[4])
    # Subtle localized brushed-steel grain streaks & flush roof seam (no scanlines, no boxes!)
    c.hline(7, 17, 4, S[4])
    c.hline(29, 39, 5, S[4])
    c.hline(12, 20, 6, S[2])
    c.hline(27, 35, 4, S[2])
    c.vline(23, 3, 8, S[2])
    c.vline(24, 3, 8, S[4])
    for rx_p, ry_p in [(6, 4), (41, 4), (6, 7), (41, 7)]:
        c.px(rx_p, ry_p, S[5] if rx_p < 24 else S[2])

    # 1px Bright Front-Edge Highlight Line (y=9, x=4..43)
    c.hline(4, 43, 9, CW[4])
    c.hline(4, 26, 9, CW[5])
    c.hline(36, 43, 9, S[6])

    # 2px Dark Eave Overhang Shadow (y=10..11, x=4..43)
    c.hline(4, 43, 10, NV[0])
    c.hline(4, 43, 11, K[0])

    # --- 2) Vertical Front Upper Header Fascia (y=12..15, x=4..43) ---
    c.rect(4, 12, 43, 15, K[2])
    c.vline(4, 12, 15, S[3])
    c.vline(43, 12, 15, S[1])
    c.vline(23, 12, 15, K[0])
    c.vline(24, 12, 15, S[2])
    # Left & Right vertical front status indicator modules on header fascia (y=13..14)
    for hx0, hx1, badge in ((8, 19, RD[4]), (28, 39, YL[4])):
        c.rect(hx0, 13, hx1, 14, NV[0])
        c.px(hx0 + 1, 13, badge)
        c.px(hx0 + 3, 13, T[5])
        c.px(hx0 + 4, 13, T[4])
        c.hline(hx0 + 6, hx1 - 2, 13, S[4])
    # Continuous cyan neon under-header light bar (y=15)
    c.hline(5, 42, 15, T[4])
    c.hline(10, 19, 15, T[5])
    c.hline(28, 37, 15, T[5])

    # --- 3) Vertical Glass Vitrine Chamber (y=16..32, x=4..43) ---
    # Deep dark glass interior backdrop (orthogonal, zero trapezoid side walls!)
    c.rect(5, 16, 42, 27, NV[0])
    c.hline(5, 42, 16, G[0])
    # Soft vertical spotlight columns illuminating the two cyberarm bays
    for sx in (14, 33):
        c.rect(sx - 4, 17, sx + 4, 27, G[1])
        c.rect(sx - 2, 17, sx + 2, 27, T[0])

    # Orthogonal 3/4 Horizontal Interior Display Deck visible inside bottom of glass (y=28..31, x=5..42)
    c.rect(5, 28, 42, 30, K[3])
    c.hline(5, 42, 28, S[3])
    c.hline(5, 42, 31, S[4])  # interior shelf front edge behind glass
    # Glowing cyan circular display pads on interior horizontal deck
    for px_c in (14, 33):
        c.ellipse(px_c, 29.5, 5.0, 1.4, K[0])
        c.ellipse(px_c, 29.3, 4.2, 1.0, T[3])
        c.hline(px_c - 2, px_c + 2, 29, T[5])

    # --- Exhibit A (Left Bay x=7..21, y=17..29): Heavy Chrome Combat Cyberarm ---
    c.rect(13, 27, 15, 29, K[1])
    c.px(14, 28, S[4])
    # Heavy shoulder pauldron (x=10..15, y=18..21)
    c.rect(10, 18, 15, 21, K[0])
    c.rect(11, 18, 14, 20, S[5])
    c.px(11, 18, CW[5])
    c.px(12, 18, CW[5])
    c.hline(11, 14, 20, RD[3])
    c.px(12, 20, RD[4])
    # Articulated elbow & brass piston (x=11..14, y=21..24)
    c.rect(11, 21, 14, 24, K[1])
    c.px(12, 22, S[4])
    c.px(13, 22, S[6])
    c.px(12, 23, YL[4])
    # Forearm raised up-right to mechanical hand (x=13..20, y=17..26)
    c.poly([(12, 24), (17, 20), (19, 22), (15, 27)], K[0])
    c.line(13, 25, 17, 21, S[5])
    c.line(13, 24, 17, 20, CW[5])
    c.line(14, 26, 18, 22, S[3])
    c.px(15, 23, T[5])
    c.px(14, 24, T[4])
    # Splayed chrome cyber-fingers
    c.px(17, 19, S[6])
    c.px(18, 18, CW[5])
    c.px(19, 17, S[5])
    c.px(19, 19, CW[5])
    c.px(20, 20, S[4])

    # --- Exhibit B (Right Bay x=26..40, y=18..29): Sleek White/Gold Netrunner Cyberarm ---
    c.vline(29, 26, 29, S[2])
    c.vline(36, 25, 29, S[2])
    c.rect(27, 22, 31, 26, K[0])
    c.rect(28, 23, 30, 25, CW[4])
    c.px(28, 23, CW[5])
    c.px(30, 24, YL[4])
    c.rect(31, 21, 33, 24, K[1])
    c.px(32, 22, YL[5])
    c.px(32, 23, PK[4])
    c.poly([(32, 21), (36, 18), (38, 20), (34, 24)], K[0])
    c.line(33, 21, 36, 19, CW[5])
    c.line(33, 22, 37, 20, CW[3])
    c.px(34, 21, T[5])
    c.px(35, 20, PK[4])
    c.px(37, 17, CW[5])
    c.px(38, 18, S[6])
    c.px(38, 20, YL[4])

    # Vertical Front Glass Frame Pillars, Center Mullion & Specular Glare
    c.vline(4, 16, 32, S[4])
    c.vline(43, 16, 32, S[2])
    c.vline(23, 16, 31, K[0])
    c.vline(24, 16, 31, G[4])
    c.line(6, 23, 10, 17, G[5])
    c.line(7, 23, 11, 17, CW[5])
    c.line(6, 27, 8, 24, G[4])
    c.line(26, 21, 29, 17, G[5])
    c.line(27, 21, 30, 17, CW[5])
    c.line(38, 29, 41, 25, G[5])
    # Vitrine lower steel sill bar (y=32) + 1px shadow (y=33)
    c.hline(4, 43, 32, S[6])
    c.hline(4, 23, 32, CW[4])
    c.hline(4, 43, 33, NV[0])

    # --- 4) Vertical Lower Security Drawer Cabinet (y=34..44, x=3..44) ---
    c.rect(4, 34, 43, 42, K[2])
    c.vline(4, 34, 43, S[3])
    c.vline(43, 34, 43, K[1])
    # Twin symmetrical security drawers (left x=6..21, right x=26..41, y=35..40) + center lock
    c.vline(23, 34, 41, K[0])
    c.vline(24, 34, 41, S[1])
    c.rect(22, 36, 25, 38, S[3])
    c.px(23, 37, T[5])
    for dx0, dx1, accent in ((6, 20, RD[4]), (27, 41, YL[4])):
        c.box(dx0, 35, dx1, 40, K[0])
        c.hline(dx0 + 1, dx1 - 1, 35, S[3])
        c.rect(dx0 + 2, 37, dx1 - 2, 39, NV[0])
        c.px(dx0 + 3, 38, accent)
        c.px(dx0 + 5, 38, T[5])
        c.px(dx0 + 6, 38, T[4])
        c.hline(dx0 + 8, dx1 - 3, 38, TL[5])

    # Cyan neon kickplate strip (y=42) & solid vertical corner feet (y=43..44)
    c.hline(5, 42, 41, K[1])
    c.hline(5, 42, 42, T[4])
    c.hline(10, 18, 42, T[5])
    c.hline(29, 37, 42, T[5])
    c.hline(10, 37, 44, CLEAR)
    c.hline(10, 37, 43, K[0])
    c.rect(3, 43, 9, 44, S[0])
    c.rect(38, 43, 44, 44, S[0])
    c.hline(4, 8, 43, S[3])
    c.hline(39, 43, 43, S[2])

    return c


# ---------------------------------------------------------------------------
# 3. cp-ogv2-in-biomonitor-console (32x32, 2x2)
# Strict orthographic 3/4 view:
#   - Strictly vertical left/right outer outlines (no side cable overhang, no trapezoid desk)
#   - Dual monitor housing (x=4..27): 5px parallel rectangular top (y=1..5) + 1px front edge (y=6)
#     + 1px dark eave shadow (y=7) + vertical dual vital screens (y=8..12)
#   - Console desk & cart (x=3..28): 5px parallel rectangular desk top (y=15..19) + 1px front edge (y=20)
#     + 1px dark eave shadow (y=21) + vertical steel drawer/CPU cabinet & casters (y=22..30)
# ---------------------------------------------------------------------------
def build_biomonitor_console() -> Canvas:
    c = Canvas(32, 32)
    K = R["kuro"]
    S = R["steel"]
    T = R["teal"]
    G = R["glass"]
    CW = R["coolwhite"]
    NV = R["navy"]
    GR = R["green"]
    RD = R["red"]
    YL = R["yellow"]
    PK = R["pink"]

    # Strictly aligned orthogonal ground contact shadow (x=3..28, y=31 — zero right overhang)
    c.hline(3, 28, 31, R["pavement"][0])
    c.hline(5, 26, 31, R["asphalt"][0])

    # --- 1) Dual Biomonitor Upper Housing (x=4..27, y=0..13 — vertical sides x=4, x=27) ---
    c.rect(4, 0, 27, 13, S[0])
    # 5px Smooth Parallel Rectangular Brushed-Steel Top Plane (y=1..5, x=5..26)
    c.rect(5, 1, 26, 5, S[3])
    c.hline(5, 26, 5, S[4])
    c.vline(15, 1, 5, S[2])
    c.vline(16, 1, 5, S[4])
    c.hline(7, 12, 2, S[4])
    c.hline(19, 24, 3, S[2])
    # 1px Bright Front-Edge Highlight Line of Monitor Hood (y=6, x=5..26)
    c.hline(5, 26, 6, CW[5])
    c.hline(17, 26, 6, CW[4])
    # 1px Dark Eave Overhang Shadow above screens (y=7, x=5..26)
    c.hline(5, 26, 7, NV[0])

    # Left Vertical Screen (x=5..14, y=8..12): Green ECG Heartbeat Trace
    c.rect(5, 8, 14, 12, GR[0])
    c.px(7, 9, GR[1])
    c.px(11, 9, GR[1])
    for ex, ey, ec in [
        (5, 11, GR[3]),
        (6, 11, GR[4]),
        (7, 10, GR[4]),
        (8, 8, GR[5]),
        (9, 9, GR[5]),
        (10, 12, GR[4]),
        (11, 10, GR[5]),
        (12, 11, GR[4]),
        (13, 11, GR[5]),
    ]:
        c.px(ex, ey, ec)
    c.px(13, 8, YL[4])  # BPM readout pip

    # Center Vertical Bezel Divider (x=15..16, y=8..12)
    c.vline(15, 8, 12, K[1])
    c.vline(16, 8, 12, S[2])

    # Right Vertical Screen (x=17..26, y=8..12): Cyan SpO2 Wave & Bio-Bars
    c.rect(17, 8, 26, 12, G[0])
    for wx, wy, wc in [
        (18, 10, T[3]),
        (19, 9, T[5]),
        (20, 10, T[4]),
        (21, 9, G[6]),
        (22, 10, T[4]),
        (23, 9, T[5]),
    ]:
        c.px(wx, wy, wc)
    c.hline(18, 22, 11, T[4])
    c.px(25, 8, PK[4])
    c.px(25, 9, PK[3])
    c.vline(25, 11, 12, T[5])

    # Bottom monitor bezel (y=13)
    c.hline(5, 26, 13, K[2])

    # --- 2) Console Desk & Medical Cart Cabinet (x=3..28, y=14..28 — vertical sides x=3, x=28) ---
    c.rect(3, 14, 28, 28, S[0])
    # 5px Smooth Parallel Rectangular Console Desk Top Plane (y=15..19, x=4..27 — zero trapezoid!)
    c.rect(4, 15, 27, 19, CW[2])
    c.hline(4, 27, 19, CW[3])
    # Flush inset medical keyboard pad on flat tabletop (x=6..18, y=16..18, framed by y=15 & y=19 deck!)
    c.rect(6, 16, 18, 18, K[2])
    for kx in range(7, 18, 2):
        c.px(kx, 16, T[5])
        c.px(kx + 1, 16, CW[4])
        c.px(kx, 17, CW[4])
        c.px(kx + 1, 17, T[3])
    c.hline(9, 15, 18, T[4])  # flush cyan spacebar
    # Flush trackball & red emergency bio-stop button on right tabletop (x=20..25, y=16..18)
    c.rect(20, 16, 22, 18, S[3])
    c.px(21, 17, T[5])
    c.px(21, 16, CW[5])
    c.rect(24, 16, 25, 17, RD[2])
    c.px(24, 16, RD[4])

    # 1px Bright Front-Edge Highlight Line of Console Desk (y=20, x=4..27)
    c.hline(4, 27, 20, CW[5])
    c.hline(18, 27, 20, S[6])

    # 1px Dark Eave Overhang Shadow under Desk Edge (y=21, x=4..27)
    c.hline(4, 27, 21, NV[0])

    # --- 3) Vertical Front Stainless Drawer & Diagnostic CPU Cabinet (y=22..28, x=4..27) ---
    c.rect(4, 22, 27, 27, S[3])
    c.vline(4, 22, 27, S[4])
    c.vline(27, 22, 27, S[1])

    # Left medical supply drawer (x=6..15, y=23..26)
    c.box(6, 23, 15, 26, S[2])
    c.hline(7, 14, 23, CW[3])
    c.hline(9, 12, 24, S[5])
    c.hline(9, 12, 25, K[1])

    # Right diagnostic CPU bay with LEDs & dark louver vents (x=17..25, y=23..26)
    c.rect(17, 23, 25, 26, K[2])
    c.px(18, 24, GR[4])
    c.px(20, 24, T[5])
    c.px(22, 24, YL[4])
    c.hline(18, 24, 25, NV[0])
    c.hline(18, 24, 26, S[2])

    # Lower steel base rail (y=27) & vertical locking medical casters (y=28..30)
    c.hline(4, 27, 27, S[4])
    for wx in (5, 24):
        c.rect(wx, 28, wx + 2, 30, S[0])
        c.px(wx + 1, 28, S[5])
        c.px(wx + 1, 29, K[3])

    return c


# ---------------------------------------------------------------------------
# 4. cp-ogv2-in-prototype-cyber-stasis-vat (32x48, 2x3)
# ---------------------------------------------------------------------------
def build_prototype_cyber_stasis_vat() -> Canvas:
    c = Canvas(32, 48)
    K = R["kuro"]
    S = R["steel"]
    T = R["teal"]
    G = R["glass"]
    CW = R["coolwhite"]
    GR = R["green"]
    RD = R["red"]
    YL = R["yellow"]
    OR = R["orange"]
    PK = R["pink"]

    # Bottom-right elliptical opaque ground shadow
    draw_ground_shadow(c, 16.8, 42.8, 12.6, 4.2)

    # --- Side Pressure Pipes (drawn behind/flanking tank, x=2..6 and x=25..30) ---
    # Left heavy pressure pipe (x=2..5, y=10..39)
    c.rect(2, 11, 5, 39, K[0])
    c.vline(3, 11, 38, S[5])
    c.vline(4, 11, 38, S[2])
    # Top & bottom elbow couplings into cap/base
    c.rect(3, 10, 6, 12, K[0])
    c.hline(3, 6, 11, S[4])
    c.rect(3, 37, 6, 39, K[0])
    c.hline(3, 6, 38, S[3])
    # Brass/copper pressure valve rings on left pipe
    for vy in (17, 25, 32):
        c.hline(2, 5, vy, OR[2])
        c.px(3, vy, YL[4])
        c.px(4, vy, OR[3])

    # Right coolant conduit & circular analog pressure gauge (x=25..30, y=11..39)
    c.rect(26, 11, 29, 39, K[0])
    c.vline(27, 12, 38, S[4])
    c.vline(28, 12, 38, S[1])
    # Glowing cyan sight-glass segment on right pipe (y=26..32)
    c.vline(27, 26, 32, T[5])
    c.vline(28, 26, 32, T[2])
    c.hline(25, 28, 12, S[3])
    c.hline(25, 28, 38, S[2])

    # --- 1) Heavy Cylindrical Top Metal Cap (3/4 top ellipse y=2..11 + collar y=9..15) ---
    # Vertical cylindrical collar first (x=5..26, y=7..15)
    for y in range(7, 15):
        for x in range(5, 27):
            # Bottom curve of cap collar bows downward in 3/4 view!
            dx = (x - 15.5) / 10.8
            arch = int(round(1.8 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            if y <= 13 + arch:
                if x in (5, 26) or y == 13 + arch:
                    col = K[0]
                elif x <= 8:
                    col = S[3]
                elif x <= 13:
                    col = S[5] if y < 12 + arch else S[4]
                elif x <= 18:
                    col = S[4]
                elif x <= 22:
                    col = S[2]
                else:
                    col = S[1]
                c.px(x, y, col)
    # Caution hazard ticks on top collar
    for hx in (9, 13, 17, 21):
        c.px(hx, 12, YL[4])
        c.px(hx + 1, 12, K[1])

    # Prominent 3/4 Top Ellipse of Metal Cap (cx=15.5, cy=6.8, rx=10.5, ry=4.6 -> ~10px deep!)
    c.ellipse(15.5, 6.8, 10.6, 4.7, K[0])
    c.ellipse(15.5, 6.8, 9.7, 3.9, S[3])
    c.ellipse(15.0, 6.5, 8.6, 3.2, S[4])
    c.ellipse(14.0, 5.9, 5.8, 2.0, S[5])
    # Recessed inner hatch ring & glowing cyan nutrient injection core on top plane
    c.ellipse(15.5, 6.7, 5.4, 2.2, K[1])
    c.ellipse(15.5, 6.7, 4.2, 1.6, S[2])
    c.ellipse(15.5, 6.7, 2.4, 1.0, T[4])
    c.px(15, 6, G[6])
    c.px(16, 6, T[5])
    # Radial rivets around top rim
    for rx_p, ry_p in [(8, 6), (11, 4), (20, 4), (23, 6), (11, 9), (20, 9)]:
        c.px(rx_p, ry_p, CW[5])

    # --- 2) Bioluminescent Cyan Glass Cylinder Tank (x=6..25, y=14..36) ---
    for y in range(15, 37):
        for x in range(6, 26):
            if x in (6, 25):
                c.px(x, y, G[0])
                continue
            # Radial cylindrical fluid glow (deeper teal at edges, bright cyan core)
            dist = abs(x - 15.5)
            if dist > 7.5:
                col = G[2]
            elif dist > 5.5:
                col = T[2]
            elif dist > 3.2:
                col = T[3]
            else:
                col = T[4] if (y < 30) else T[3]
            c.px(x, y, col)

    # 3/4 Upper Liquid Meniscus Ring visible just below metal cap (y=15..17)
    c.ellipse(15.5, 16.0, 8.4, 1.6, T[5])
    c.hline(11, 20, 16, G[6])
    c.hline(10, 21, 15, T[3])

    # Submerged Prototype Cyber-Endoskeleton / Neural Spine Silhouette (x=12..19, y=18..31)
    # Cranial / upper neural pod
    c.rect(14, 18, 17, 20, T[1])
    c.px(15, 19, G[6])   # glowing optic sensor
    c.px(16, 19, T[5])
    # Cybernetic ribcage & chrome shoulder nodes
    c.hline(12, 19, 22, T[1])
    c.hline(13, 18, 24, T[1])
    c.hline(13, 18, 26, T[2])
    c.px(12, 22, G[5])   # submerged chrome shoulder glint
    c.px(19, 22, T[4])
    # Central articulated spine & glowing magenta bio-core
    c.vline(15, 21, 30, G[1])
    c.vline(16, 21, 30, T[2])
    c.px(15, 23, PK[4])  # prototype heart/neural core LED!
    c.px(16, 23, PK[3])
    # Trailing neural umbilical tubes down into base
    c.line(14, 28, 12, 34, T[1])
    c.line(17, 28, 19, 34, T[1])

    # Rising oxygen/nutrient bubbles inside tank
    # 2x2 ring bubble
    c.px(11, 26, G[6])
    c.px(12, 26, T[5])
    c.px(11, 27, T[5])
    c.px(12, 27, G[4])
    # Crisp 1px bubbles
    for bx, by, bc in [
        (20, 31, G[6]),
        (18, 27, CW[5]),
        (12, 20, G[6]),
        (20, 21, G[6]),
        (17, 17, CW[5]),
        (13, 32, T[5]),
    ]:
        c.px(bx, by, bc)

    # Crisp Vertical Curved Glass Specular Highlights (left primary + right rim)
    c.vline(9, 16, 34, G[6])
    c.vline(10, 17, 32, CW[5])
    c.vline(8, 18, 33, G[5])
    c.vline(23, 17, 33, G[4])

    # Round Analog Pressure Gauge on right conduit (x=25..30, y=19..24) — drawn in front!
    c.rect(25, 19, 30, 24, K[0])
    c.rect(26, 20, 29, 23, CW[5])
    c.px(26, 20, CW[4])
    c.px(29, 23, CW[3])
    c.px(27, 22, RD[3])  # gauge needle
    c.px(28, 21, RD[4])

    # --- 3) Heavy Cylindrical Lower Containment Base (y=34..45, x=4..27) ---
    # 3/4 Elliptical upper cradle rim curving around bottom of glass tank
    c.ellipse(15.5, 35.5, 11.4, 3.0, K[0])
    c.ellipse(15.5, 35.3, 10.5, 2.3, S[4])
    # Re-carve bottom arc of glowing cyan glass sitting inside the metal rim!
    c.ellipse(15.5, 34.4, 8.8, 1.8, T[2])
    c.hline(9, 12, 35, G[5])

    # Cylindrical armored lower body (y=36..45, x=4..27)
    for y in range(36, 45):
        for x in range(4, 28):
            dx = (x - 15.5) / 11.6
            arch = int(round(2.0 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            if y <= 42 + arch:
                if x in (4, 27) or y == 42 + arch:
                    col = K[0]
                elif y == 36 + (arch // 2):
                    col = S[5] if x < 16 else S[3]
                elif x <= 8:
                    col = K[3]
                elif x <= 13:
                    col = S[3]
                elif x <= 19:
                    col = K[2]
                else:
                    col = K[1]
                c.px(x, y, col)

    # Front Bio-Status Readout Console on Base (x=11..20, y=38..42)
    c.rect(11, 38, 20, 42, K[0])
    c.rect(12, 39, 19, 41, R["navy"][0])
    c.px(13, 40, GR[4])
    c.px(14, 40, T[5])
    c.px(15, 40, T[4])
    c.px(17, 40, OR[4])
    c.px(18, 40, YL[4])

    # Heavy bolted base anchor tabs
    c.px(7, 42, S[5])
    c.px(10, 43, S[5])
    c.px(21, 43, S[3])
    c.px(24, 42, S[2])

    return c


# ---------------------------------------------------------------------------
# 5. cp-ogv2-in-smart-glass-partition (48x32, 3x2)
# Strict orthographic 3/4 view:
#   - 100% straight vertical left/right outer outlines (x=2 and x=45 from y=2 to y=30)
#   - 5px uninterrupted parallel rectangular brushed-metal top beam plane (y=3..7)
#   - 1px bright front-edge highlight line (y=8) + 2px dark eave shadow & fascia (y=9..10)
#   - Vertical mullions + 3 frosted smart-glass bays (y=11..23)
#   - Base sill + 4 rectangular 3/4 stabilizer feet (4px flat top + 1px front edge + front toe)
# ---------------------------------------------------------------------------
def build_smart_glass_partition() -> Canvas:
    c = Canvas(48, 32)
    K = R["kuro"]
    S = R["steel"]
    T = R["teal"]
    G = R["glass"]
    CW = R["coolwhite"]
    NV = R["navy"]
    TL = R["tile"]
    WH = R["white"]

    # Strictly aligned orthogonal ground contact shadow (x=2..45, y=31 — zero side overhang)
    c.hline(2, 45, 31, R["pavement"][0])
    c.hline(4, 43, 31, R["asphalt"][0])

    # Master rectangular partition silhouette: pure vertical sides x=2 and x=45 (y=2..28)
    c.rect(2, 2, 45, 28, S[0])

    # --- 1) 5px Smooth Parallel Rectangular Brushed-Metal Top Beam Plane (y=3..7, x=3..44) ---
    c.rect(3, 3, 44, 7, S[3])
    c.hline(3, 44, 7, S[4])
    # Subtle localized horizontal brushed-steel grain & flush panel joints (zero scanlines!)
    c.hline(6, 14, 4, S[4])
    c.hline(20, 28, 5, S[4])
    c.hline(34, 41, 4, S[2])
    c.vline(16, 3, 7, S[2])
    c.vline(30, 3, 7, S[2])
    for nx in (10, 23, 37):
        c.px(nx, 5, T[4])
        c.px(nx + 1, 5, S[5])

    # 1px Bright Front-Edge Highlight Line of Top Beam (y=8, x=3..44)
    c.hline(3, 44, 8, CW[4])
    c.hline(3, 24, 8, CW[5])
    c.hline(34, 44, 8, S[6])

    # 2px Dark Eave Overhang Shadow & Upper Transom Under-Trim (y=9..10, x=3..44)
    c.hline(3, 44, 9, NV[0])
    c.hline(3, 44, 10, K[1])

    # --- 2) Vertical Steel Mullions & 3 Frosted Electrochromic Glass Bays (y=11..23, x=2..45) ---
    post_xs = [(2, 5), (15, 18), (29, 32), (42, 45)]
    for idx, (px0, px1) in enumerate(post_xs):
        c.rect(px0, 10, px1, 24, S[0])
        c.vline(px0 + 1, 10, 23, S[4] if idx == 0 else S[3])
        c.vline(px0 + 2, 10, 23, K[2])

    # 3 Frosted Smart-Glass Bays: (6..14), (19..28), (33..41), y=11..23
    bays = [(6, 14), (19, 28), (33, 41)]
    for b_idx, (bx0, bx1) in enumerate(bays):
        for y in range(11, 24):
            for x in range(bx0, bx1 + 1):
                v = (x - bx0) + (y - 11)
                if y % 3 == 0 and x not in (bx0, bx1):
                    col = TL[5] if (v % 5 < 3) else CW[3]
                else:
                    col = G[4] if y > 19 else (G[5] if y > 14 else TL[6])
                c.px(x, y, col)

        # 3D inner mullion reveal on left & glowing cyan LED perimeter inside glass
        c.vline(bx0, 11, 23, S[1])
        c.hline(bx0 + 1, bx1, 11, T[5])
        c.hline(bx0 + 1, bx1, 23, T[4])
        c.vline(bx0 + 1, 11, 23, T[4])
        c.vline(bx1, 11, 23, T[3])
        c.px(bx0 + 1, 11, G[6])

        # Diagonal frosted specular sheen bands across each glass pane
        offset = b_idx * 2
        for y in range(12, 23):
            for x in range(bx0 + 2, bx1):
                d = (x - bx0) + (y - 12) - offset
                if d in (4, 5):
                    c.px(x, y, CW[5])
                elif d == 6:
                    c.px(x, y, WH[6])
                elif d in (3, 7):
                    c.px(x, y, G[6])
                elif d == 10:
                    c.px(x, y, CW[4])

    # Smart-Opacity Touch Control Switch on Right End Mullion (x=43..44, y=15..19)
    c.rect(43, 15, 44, 19, K[0])
    c.px(43, 16, T[5])
    c.px(44, 16, G[6])
    c.px(43, 18, CW[4])

    # --- 3) Base Plinth Sill & 4 Rectangular 3/4 Stabilizer Feet (y=24..30, aligned x=2..45) ---
    # Sill bar + shadow + glowing cyan kickplate across recessed bays
    c.hline(3, 44, 24, S[5])
    c.hline(3, 24, 24, CW[4])
    c.hline(3, 44, 25, NV[0])
    c.hline(3, 44, 26, T[4])
    c.hline(3, 44, 27, K[1])

    # 4 Forward-Protruding Rectangular Stabilizer Feet (strictly flush with outer x=2..45!)
    foot_xs = [(2, 6), (15, 19), (28, 32), (41, 45)]
    for fx0, fx1 in foot_xs:
        c.rect(fx0, 24, fx1, 30, S[0])
        # 4px smooth flat rectangular brushed-steel top surface of protruding foot (y=24..27)
        c.rect(fx0 + 1, 24, fx1 - 1, 27, S[3])
        c.hline(fx0 + 1, fx1 - 1, 27, S[4])
        # 1px bright front-edge highlight (y=28) + 1px front vertical face (y=29)
        c.hline(fx0 + 1, fx1 - 1, 28, CW[4])
        c.hline(fx0 + 1, fx1 - 1, 29, K[2])
        c.px(fx0 + 2, 29, T[4])  # cyan anchor LED pip

    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "cp-ogv2-in-surgical-cyber-chair": build_surgical_cyber_chair,
        "cp-ogv2-in-cyberarm-display-case": build_cyberarm_display_case,
        "cp-ogv2-in-biomonitor-console": build_biomonitor_console,
        "cp-ogv2-in-prototype-cyber-stasis-vat": build_prototype_cyber_stasis_vat,
        "cp-ogv2-in-smart-glass-partition": build_smart_glass_partition,
    }
    for name, fn in builders.items():
        canvas = fn()
        out_path = OUT_DIR / f"{name}.png"
        canvas.save(out_path)
        print(f"Wrote {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
