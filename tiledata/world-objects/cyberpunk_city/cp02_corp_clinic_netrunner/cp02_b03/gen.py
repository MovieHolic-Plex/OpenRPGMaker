#!/usr/bin/env python3
"""Strict 1-Pass pixel-art generator for Cyberpunk City batch cp02_b03.

World: cyberpunk_city
Wave: cp02_corp_clinic_netrunner / Batch: cp02_b03
Title: 넷러너 아지트·아이스배스·서버 랙 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct visible top face + front elevation,
             top-left directional lighting + neon cyan/magenta/amber accents; Class C walkable floor decal).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to palette RGBA tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
            self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def box(self, x0: int, y0: int, x1: int, y1: int, fill: RGBA, border: RGBA) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x0 = int(cx - rx - 1)
        x1 = int(cx + rx + 1)
        y0 = int(cy - ry - 1)
        y1 = int(cy + ry + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, col)

    def outline_auto(self, col: RGBA) -> None:
        snap = self.buf[:, :, 3].copy()
        for y in range(self.h):
            for x in range(self.w):
                if snap[y, x] == 0:
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                            self.buf[y, x] = col
                            break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# Shorthand palette aliases (all 100% from fable-city.json)
KU = R["kuro"]       # 0..7 matte dark slate-indigo to light grey
ST = R["steel"]      # 0..6 brushed dark steel to bright steel
KW = R["kawara"]     # 0..7 cold cyber blue-steel
AS = R["asphalt"]    # 0..5 dark rubber / cable jacket
INK = R["ink"]       # 0..2 deep purple-indigo outline/shadow
CW = R["coolwhite"]  # 0..5 frost / cold highlight
WH = R["white"]      # 0..6 neutral white specular
GL = R["glass"]      # 0..6 deep cryo navy to icy cyan-white
TL = R["teal"]       # 0..5 deep cyber teal to bright neon aqua
BL = R["blue"]       # 0..5 electric blue ramp
NV = R["navy"]       # 0..5 deep terminal screen indigo
PK = R["pink"]       # 0..5 dark plum to neon magenta-pink
RD = R["red"]        # 0..5 crimson pulse LED ramp
OR = R["orange"]     # 0..5 copper / amber LED ramp
YL = R["yellow"]     # 0..5 hazard yellow / gold contact ramp
GN = R["green"]      # 0..5 PCB green / charge bar ramp


# ---------------------------------------------------------------------------
# 1. cp-w02-net-bath.png — 48x32 (3x2, Class A)
#    냉각수 넷러너 딥다이브 아이스 배스
# ---------------------------------------------------------------------------
def draw_net_bath() -> Canvas:
    c = Canvas(3, 2)  # 48x32

    # Ground shadow / rubberized stabilizer skids
    c.rect(4, 29, 43, 30, KU[0])
    for sx in (6, 15, 29, 38):
        c.rect(sx, 29, sx + 3, 30, KU[1])
        c.hline(sx, sx + 3, 30, KU[0])

    # Chamfered octagonal tub silhouette: top rim plane y=3..18, front armor wall y=19..29
    for y in range(3, 19):
        inset = 0
        if y == 3:
            inset = 3
        elif y == 4:
            inset = 2
        elif y in (5, 18):
            inset = 1
        c.hline(2 + inset, 45 - inset, y, KW[4])

    # Top rim directional shading (top-left bright frosted steel, bottom-right cooler steel)
    c.hline(5, 42, 3, KU[0])
    c.hline(5, 38, 4, CW[4])
    c.hline(39, 43, 4, KW[5])
    for y in range(5, 18):
        x_l = 3 if y in (5, 18) else 2
        x_r = 44 if y in (5, 18) else 45
        c.px(x_l, y, KU[0])
        c.px(x_r, y, KU[0])
        c.px(x_l + 1, y, CW[3] if y < 13 else KW[5])
        c.px(x_r - 1, y, KW[3])
    c.hline(3, 44, 18, KW[6])  # bright front lip bevel before front drop

    # Frost rime clusters on steel rim
    for fx, fy in ((6, 4), (7, 4), (16, 4), (17, 4), (31, 4), (4, 9), (4, 10), (39, 17), (40, 17), (10, 18), (11, 18)):
        c.px(fx, fy, CW[5])

    # Inner recessed tub wall & icy cryo-gel bath (x=6..41, y=5..16)
    c.rect(6, 5, 41, 16, KU[1])
    c.hline(7, 40, 5, KW[1])
    c.rect(7, 6, 40, 8, KW[2])   # visible inner back wall (3/4 depth!)
    c.hline(7, 40, 6, KW[1])

    # Coolant circulation vents along inner back wall
    for vx in (16, 22, 28, 34):
        c.rect(vx, 7, vx + 2, 8, TL[1])
        c.px(vx + 1, 7, TL[4])

    # Luminous icy-blue gel surface (y=9..16)
    c.rect(7, 9, 40, 16, GL[3])
    c.rect(8, 9, 39, 11, GL[2])  # deeper shadow under back overhang
    c.rect(8, 11, 39, 15, GL[4])
    c.hline(8, 38, 12, GL[5])
    c.hline(12, 34, 14, GL[5])

    # Submerged neural headrest / neck cradle on left (x=8..14, y=8..14)
    c.rect(8, 8, 13, 14, KU[2])
    c.rect(9, 9, 12, 13, KW[3])
    c.hline(9, 12, 9, KW[5])
    c.px(10, 11, TL[5])  # neural jack port LED
    c.px(11, 11, PK[4])

    # Floating ice cubes / crystalline frost highlights in gel
    for ix, iy in ((16, 11), (17, 11), (17, 12), (23, 13), (24, 13), (25, 14), (31, 10), (32, 10), (35, 13), (36, 14)):
        c.px(ix, iy, GL[6])
    c.px(17, 11, CW[5])
    c.px(24, 13, CW[5])
    c.px(32, 10, CW[5])

    # Inner basin dark rim border
    c.hline(6, 41, 16, KW[2])
    c.vline(6, 5, 16, KU[1])
    c.vline(41, 5, 16, KW[2])

    # Front elevation armor chassis (y=19..29)
    for y in range(19, 29):
        inset = 2 if y >= 27 else (1 if y >= 25 else 0)
        x0, x1 = 2 + inset, 45 - inset
        shade = KW[3] if y < 22 else (KW[2] if y < 26 else KW[1])
        c.hline(x0, x1, y, shade)
        c.px(x0, y, KU[0])
        c.px(x1, y, KU[0])
        if x0 + 1 < x1:
            c.px(x0 + 1, y, KW[4] if y < 24 else KW[2])
            c.px(x1 - 1, y, KU[1])
    c.hline(4, 43, 28, KU[0])

    # Frost condensation drips down front steel lip
    for fx, flen in ((9, 2), (10, 3), (26, 2), (27, 3), (28, 1), (39, 2)):
        for dy in range(flen):
            c.px(fx, 19 + dy, CW[4 - min(2, dy)])

    # Ribbed armor panel seams on front chassis
    for px_x in (14, 33):
        c.vline(px_x, 19, 27, KU[1])
        c.vline(px_x + 1, 19, 27, KW[4])

    # Center cryo telemetry panel & sub-zero digital readout (x=17..30, y=21..26)
    c.box(17, 21, 30, 26, KU[1], KU[0])
    # "-18" cyan readout pixels + amber power indicator
    c.hline(19, 20, 23, TL[5])
    c.vline(22, 22, 25, GL[6])
    c.rect(24, 22, 26, 25, TL[4])
    c.px(25, 23, KU[1])
    c.px(25, 24, GL[6])
    c.px(28, 22, OR[4])
    c.px(28, 24, TL[5])

    # Left cryo drain valve wheel & hazard chevron
    c.rect(6, 22, 11, 26, KU[1])
    c.rect(7, 23, 9, 25, BL[3])
    c.px(8, 24, GL[6])
    for hx in range(35, 42):
        c.px(hx, 25, YL[4] if (hx % 2 == 0) else KU[1])
        c.px(hx, 26, YL[3] if ((hx + 1) % 2 == 0) else KU[1])

    # Heavy neural umbilical cable bundles draping over left & right rim
    # Top-left bundle emerging from cradle over left rim
    for pt in ((10, 7), (9, 6), (8, 5), (7, 4), (5, 5), (4, 6), (3, 7), (3, 8)):
        c.px(pt[0], pt[1], KU[1])
    for pt in ((11, 7), (10, 6), (9, 5), (6, 5), (5, 6), (4, 7)):
        c.px(pt[0], pt[1], TL[4])
    # Front-right neural cable bundle draping over front lip into bulkhead jack
    c.rect(35, 20, 37, 23, KU[0])
    c.px(36, 21, PK[4])
    for cy in range(15, 22):
        c.px(35, cy, KU[1])
        c.px(36, cy, PK[3] if cy < 19 else PK[4])
        c.px(37, cy, TL[3] if cy % 2 == 0 else KU[2])
    # Top-right power conduit stub
    c.rect(42, 7, 45, 10, KU[1])
    c.hline(42, 44, 8, OR[4])

    return c


# ---------------------------------------------------------------------------
# 2. cp-w02-net-rig.png — 64x48 (4x3, Class A)
#    6면 곡면 모니터 넷러너 해킹 커맨드 리그
# ---------------------------------------------------------------------------
def draw_net_rig() -> Canvas:
    c = Canvas(4, 3)  # 64x48

    # Heavy octagonal command floor platform (x=6..57, y=29..45)
    for y in range(29, 46):
        inset = max(0, abs(y - 37) - 3) * 2
        x0, x1 = 6 + inset, 57 - inset
        c.hline(x0, x1, y, KU[1] if y < 43 else KU[0])
        if y == 29:
            c.hline(x0, x1, y, KU[3])
        elif 30 <= y <= 43:
            c.hline(x0 + 2, x1 - 2, y, KU[2] if y < 39 else KU[1])

    # Floor cable channels & neon perimeter markers on deck mat
    c.hline(14, 49, 44, TL[2])
    c.hline(18, 25, 44, TL[4])
    c.hline(38, 45, 44, OR[4])
    for rx in (12, 51):
        c.line(rx, 35, 32, 33, KU[0])

    # Rear hydraulic monitor support arch & articulated arms (x=10..53, y=8..31)
    c.rect(17, 22, 20, 31, KU[1])
    c.vline(18, 22, 30, ST[3])
    c.rect(43, 22, 46, 31, KU[1])
    c.vline(44, 22, 30, ST[3])
    c.rect(29, 18, 34, 26, KU[1])
    c.hline(14, 49, 13, KU[2])
    c.hline(14, 49, 14, KU[0])

    def draw_screen(x0: int, y0: int, x1: int, y1: int, theme: str, slant: int = 0) -> None:
        """Draw a framed 3/4 monitor with top bezel thickness and glowing code UI."""
        # Top bezel thickness (2px visible 3/4 top edge)
        for x in range(x0, x1 + 1):
            dy = ((x - x0) * slant) // max(1, (x1 - x0))
            c.px(x, y0 + dy, KU[0])
            c.px(x, y0 + 1 + dy, ST[4] if slant <= 0 else ST[3])
            for y in range(y0 + 2 + dy, y1 + 1 + dy):
                is_border = (x in (x0, x1)) or (y in (y0 + 2 + dy, y1 + dy))
                if is_border:
                    c.px(x, y, KU[0] if y == y1 + dy or x == x1 else KU[2])
                else:
                    c.px(x, y, NV[0] if (y + x) % 5 != 0 else NV[1])

        # Interior UI content
        ix0, ix1 = x0 + 2, x1 - 2
        for x in range(ix0, ix1 + 1):
            dy = ((x - x0) * slant) // max(1, (x1 - x0))
            sy0 = y0 + 4 + dy
            sy1 = y1 - 2 + dy
            if sy1 <= sy0:
                continue
            if theme == "cyan_code":
                # Terminal code lines
                for ly in range(sy0, sy1 + 1, 2):
                    length = ((ly * 3 + x0) % max(2, (ix1 - ix0)))
                    if (x - ix0) <= length:
                        c.px(x, ly, TL[5] if x == ix0 else (TL[4] if (x + ly) % 3 else GL[5]))
            elif theme == "magenta_wave":
                mid = (sy0 + sy1) // 2
                wy = mid + ((x * 2) % 3 - 1)
                c.px(x, sy0, PK[3])
                c.px(x, wy, PK[5] if x % 2 == 0 else PK[4])
                if wy + 1 <= sy1:
                    c.px(x, wy + 1, PK[2])
            elif theme == "amber_tele":
                bar_h = ((x * 5 + 1) % max(2, (sy1 - sy0)))
                for by in range(sy1 - bar_h, sy1 + 1):
                    c.px(x, by, YL[4] if by == sy1 - bar_h else OR[3])
            elif theme == "holo_net":
                c.px(x, sy0, BL[4])
                if (x - ix0) in (2, 5, 8):
                    c.px(x, (sy0 + sy1) // 2, GL[6])
                elif sy0 + 2 <= sy1:
                    c.px(x, (sy0 + sy1) // 2, TL[3])

        # Status power LED on bottom bezel
        dy_led = slant
        c.px(x1 - 2, y1 + dy_led, TL[5] if theme != "magenta_wave" else PK[4])

    # --- 6 Curved Monitors (Upper Tier x3 + Lower Wrap-Around Tier x3) ---
    # Upper-center screen (x=24..39, y=1..10)
    draw_screen(24, 1, 39, 10, "holo_net", slant=0)
    # Upper-left angled screen (x=8..22, y=3..12, slants up toward center)
    draw_screen(8, 5, 22, 13, "cyan_code", slant=-2)
    # Upper-right angled screen (x=41..55, y=3..12, slants down away from center)
    draw_screen(41, 3, 55, 11, "magenta_wave", slant=2)

    # Lower-center main curved widescreen (x=23..40, y=11..21)
    draw_screen(23, 11, 40, 21, "cyan_code", slant=0)
    # Highlight wireframe box inside main center screen
    c.box(32, 15, 37, 19, NV[1], PK[4])
    c.px(34, 17, YL[5])

    # Lower-left wing curved screen (x=4..21, y=15..25, angled inward)
    draw_screen(4, 17, 21, 26, "amber_tele", slant=-3)
    # Lower-right wing curved screen (x=42..59, y=14..26, angled inward)
    draw_screen(42, 14, 59, 23, "magenta_wave", slant=3)

    # --- Heavily Wired Neural Netrunner Chair (center foreground x=20..43, y=20..45) ---
    # Neural crown halo / cranial interface arch at headrest (x=26..37, y=19..25)
    c.rect(26, 20, 37, 25, KU[0])
    c.rect(27, 21, 36, 24, ST[3])
    c.hline(28, 35, 20, ST[5])
    # Glowing cyan neural halo nodes
    for nx in (28, 30, 33, 35):
        c.px(nx, 22, TL[5])
    c.hline(30, 33, 21, GL[6])

    # Reclining high-back exoskeleton seat (y=25..38)
    c.box(24, 25, 39, 36, KU[2], KU[0])
    c.rect(26, 26, 37, 34, KU[3])
    # Ribbed synth-leather spine cushions
    for ry in (27, 30, 33):
        c.hline(27, 36, ry, KU[4])
        c.hline(27, 36, ry + 1, KU[1])
    # Side bolsters
    c.rect(23, 27, 25, 36, ST[2])
    c.vline(24, 27, 35, ST[4])
    c.rect(38, 27, 40, 36, ST[2])
    c.vline(39, 27, 35, ST[3])

    # Cybernetic armrests with mini keypads & deck mounts (x=19..24 and x=39..44, y=31..39)
    # Left armrest
    c.box(19, 31, 24, 38, KU[2], KU[0])
    c.rect(20, 32, 23, 34, ST[4])  # top pad
    c.px(21, 33, TL[5])
    c.px(22, 33, OR[4])
    # Right armrest
    c.box(39, 31, 44, 38, KU[2], KU[0])
    c.rect(40, 32, 43, 34, ST[3])
    c.px(41, 33, PK[4])
    c.px(42, 33, TL[4])

    # Seat cushion front & heavy hydraulic pedestal base (y=36..44)
    c.box(24, 36, 39, 41, KU[2], KU[0])
    c.hline(25, 38, 37, KU[4])
    c.rect(28, 41, 35, 44, KU[1])
    c.hline(26, 37, 44, ST[3])
    c.hline(25, 38, 45, KU[0])

    # Thick tangled neural & power cable harnesses draping from chair & screens to floor
    # Left cable cascade
    c.line(26, 23, 16, 32, KU[0])
    c.line(26, 24, 15, 35, TL[3])
    c.line(20, 37, 13, 41, PK[3])
    c.line(14, 26, 12, 38, KU[1])
    # Right cable cascade
    c.line(37, 23, 47, 32, KU[0])
    c.line(37, 24, 48, 35, PK[4])
    c.line(43, 37, 50, 41, TL[4])
    c.line(49, 24, 51, 38, OR[3])

    return c


# ---------------------------------------------------------------------------
# 3. cp-w02-net-rack.png — 32x48 (2x3, Class A)
#    냉각팬 점멸 블랙 서버 타워 랙
# ---------------------------------------------------------------------------
def draw_net_rack() -> Canvas:
    c = Canvas(2, 3)  # 32x48

    # Base plinth & heavy rubberized leveling feet (y=44..46)
    c.rect(4, 45, 27, 46, KU[0])
    c.rect(5, 44, 9, 46, ST[2])
    c.rect(22, 44, 26, 46, ST[2])
    c.hline(5, 8, 45, ST[3])
    c.hline(22, 25, 45, ST[3])

    # Visible 3/4 Top Roof Face (x=3..28, y=2..11)
    c.box(3, 2, 28, 11, KU[3], KU[0])
    c.hline(4, 27, 3, ST[4])   # top-left lit bevel
    c.vline(4, 3, 10, ST[3])
    c.hline(4, 27, 10, ST[4])  # crisp front roof edge separating top from front

    # Twin recessed exhaust fan grilles on top face (x=6..14 and x=17..25, y=4..9)
    for fx in (6, 17):
        c.box(fx, 4, fx + 8, 9, KU[1], KU[0])
        c.hline(fx + 2, fx + 6, 6, KU[2])
        c.hline(fx + 2, fx + 6, 7, KU[2])
        c.px(fx + 4, 6, TL[3])  # subtle internal cyan glow through exhaust blades
        c.px(fx + 3, 7, ST[3])
        c.px(fx + 5, 5, ST[3])

    # Main Front Chassis Body (x=3..28, y=11..44)
    c.box(3, 11, 28, 44, KU[1], KU[0])
    # Left & right heavy rack frame posts
    c.rect(4, 12, 5, 43, KU[3])
    c.vline(4, 12, 43, ST[3])  # left key-light edge
    c.rect(26, 12, 27, 43, KU[2])

    # Rack mounting screw dots along left post
    for sy in range(14, 43, 5):
        c.px(5, sy, ST[5])

    # Upper 4 Blade Server Bays (1U/2U blades, y=12..28)
    blade_specs = [
        (12, 15, [TL[5], TL[4], GL[6], OR[4]]),
        (16, 19, [TL[4], PK[4], TL[5], TL[3]]),
        (20, 23, [OR[5], YL[4], TL[5], TL[4]]),
        (24, 28, [TL[5], GL[6], TL[4], RD[4]]),
    ]
    for y0, y1, leds in blade_specs:
        c.box(6, y0, 22, y1, KU[2], KU[0])
        c.hline(7, 21, y0 + 1, KU[3])
        # Perforated mesh / drive caddy slots
        for mx in range(8, 17, 2):
            c.px(mx, y0 + 2, KU[0])
        # Blinking status LEDs cluster on right of blade
        for li, lcol in enumerate(leds):
            c.px(18 + li, y0 + 1 + (li % 2), lcol)

    # Vertical braided cable management channel on right interior (x=23..25, y=12..42)
    c.rect(23, 12, 25, 42, KU[0])
    for cy in range(13, 42):
        c.px(24, cy, TL[4] if cy % 4 in (0, 1) else (PK[3] if cy % 4 == 2 else OR[4]))
        if cy % 5 == 0:
            c.hline(23, 25, cy, ST[3])  # cable velcro clip

    # Lower Twin Cooling Fan Intake Array (x=6..22, y=29..43)
    for fy0 in (29, 36):
        c.box(6, fy0, 22, fy0 + 6, KU[1], KU[0])
        # Twin side-by-side 7x5 circular fan housings per module (4 blinking fans!)
        for fcx in (10, 18):
            fcy = fy0 + 3
            c.ellipse(fcx, fcy, 3.2, 2.3, KU[0])
            c.ellipse(fcx, fcy, 2.3, 1.6, KU[2])
            # Spinning fan blades & glowing LED hub
            c.px(fcx - 1, fcy - 1, ST[4])
            c.px(fcx + 1, fcy + 1, ST[3])
            c.px(fcx + 1, fcy - 1, TL[3])
            c.px(fcx - 1, fcy + 1, TL[2])
            c.px(fcx, fcy, TL[5] if (fcx + fy0) % 4 != 0 else OR[5])
        # Corner amber/cyan activity LEDs
        c.px(7, fy0 + 1, TL[5])
        c.px(21, fy0 + 1, OR[4])

    return c


# ---------------------------------------------------------------------------
# 4. cp-w02-net-deck.png — 48x32 (3x2, Class A)
#    개조 사이버덱·오실로스코프 작업대
# ---------------------------------------------------------------------------
def draw_net_deck() -> Canvas:
    c = Canvas(3, 2)  # 48x32

    # Under-desk shadow & table legs / knee space (y=20..30)
    c.hline(3, 44, 30, KU[0])
    # Left heavy steel leg (x=3..6, y=20..30)
    c.box(3, 20, 6, 30, KU[2], KU[0])
    c.vline(4, 21, 29, ST[3])
    # Rear cross-brace & mounted glowing power strip under knee space (x=7..30, y=22..29)
    c.rect(7, 22, 30, 24, KU[1])
    c.hline(7, 30, 24, KU[0])
    # Under-desk power strip (x=11..23, y=23..25)
    c.box(11, 23, 23, 25, KU[2], KU[0])
    c.px(13, 24, RD[4])
    for px_i in (15, 17, 19, 21):
        c.px(px_i, 24, TL[4] if px_i != 19 else OR[4])

    # Right under-desk tool drawer cabinet (x=31..44, y=20..30)
    c.box(31, 20, 44, 30, KU[2], KU[0])
    c.vline(32, 21, 29, ST[3])
    # Two drawers
    c.box(33, 21, 42, 24, KU[3], KU[1])
    c.hline(36, 39, 22, ST[5])  # handle
    c.box(33, 25, 42, 29, KU[2], KU[1])
    c.hline(36, 39, 26, ST[5])
    # Neon hacker sticker on lower drawer
    c.rect(40, 27, 41, 28, PK[4])

    # Workbench Desktop Top Plane (x=2..45, y=6..20)
    c.box(2, 6, 45, 20, KU[3], KU[0])
    c.hline(3, 44, 7, ST[4])   # top rear metal trim
    c.vline(3, 7, 19, ST[4])   # left lit edge
    c.hline(3, 44, 19, ST[5])  # crisp front desk bevel
    c.hline(3, 44, 20, KU[1])  # desk apron lip

    # Anti-static dark teal ESD workbench mat (x=5..42, y=8..18)
    c.box(5, 8, 42, 18, TL[0], KU[1])
    c.hline(6, 41, 9, TL[1])

    # --- Item A: Benchtop Oscilloscope on top-left (x=4..17, y=1..13) ---
    # 3/4 top casing (y=1..5) + front instrument panel (y=5..13)
    c.box(4, 1, 17, 5, ST[4], KU[0])
    c.hline(5, 16, 2, CW[4])
    c.box(4, 5, 17, 13, ST[2], KU[0])
    # CRT Screen (x=5..12, y=6..11)
    c.box(5, 6, 12, 11, GN[0], KU[0])
    # Glowing sine-wave trace across CRT
    wave_pts = [(6, 9), (7, 7), (8, 8), (9, 10), (10, 8), (11, 7)]
    for wx, wy in wave_pts:
        c.px(wx, wy, GN[5])
        if wy + 1 <= 10:
            c.px(wx, wy + 1, TL[3])
    # Rotary knobs & BNC ports on right of scope (x=13..16)
    c.px(14, 7, CW[4])
    c.px(15, 7, ST[5])
    c.px(14, 9, YL[4])
    c.px(15, 9, PK[4])
    c.px(14, 11, TL[5])
    c.px(15, 11, OR[4])

    # --- Item B: Modified Custom Cyberdeck in center (x=18..33, y=9..18) ---
    # Anodized magenta/gunmetal cyberdeck chassis angled on mat
    c.box(19, 10, 32, 17, KU[1], KU[0])
    c.hline(20, 31, 10, PK[3])  # custom magenta top trim
    c.vline(19, 10, 17, PK[4])
    # Mini flip-up cyberdeck display (x=20..26, y=8..12)
    c.box(20, 8, 26, 12, NV[0], KU[0])
    c.hline(21, 25, 9, TL[5])
    c.hline(21, 24, 11, PK[4])
    # Exposed green mod PCB & gold pins on right half of deck (x=27..31, y=11..14)
    c.rect(27, 11, 31, 14, GN[2])
    c.px(28, 12, YL[5])
    c.px(30, 12, YL[4])
    c.px(29, 13, GN[5])
    # Compact mechanical key matrix (x=20..30, y=14..16)
    for kx in range(20, 31):
        c.px(kx, 15, CW[4] if kx % 2 == 0 else KU[4])
        c.px(kx, 16, PK[4] if kx in (20, 30) else ST[3])

    # --- Item C: Soldering Station & Iron on right (x=34..43, y=4..15) ---
    c.box(35, 4, 42, 8, ST[3], KU[0])   # top of soldering base
    c.box(35, 8, 42, 13, KU[2], KU[0])  # front of soldering base
    c.rect(36, 9, 39, 11, KU[0])
    c.hline(37, 38, 10, OR[5])          # glowing 380C amber readout
    c.px(40, 10, YL[4])                 # temp dial
    # Soldering iron resting diagonally in holder with glowing hot tip
    c.line(34, 15, 41, 12, ST[4])
    c.px(34, 15, OR[5])
    c.px(35, 15, YL[5])
    # Solder wire spool at front-right corner
    c.rect(39, 15, 41, 17, YL[3])
    c.px(40, 16, ST[5])

    # --- Tangled Patch Cords across desk & draping over front edge ---
    # Cyan probe wire from oscilloscope to cyberdeck PCB
    c.line(15, 12, 18, 15, TL[4])
    c.line(18, 15, 27, 13, TL[5])
    # Magenta & yellow patch cords looping off front lip (y=17..26)
    for pt in ((14, 17), (13, 18), (13, 19), (13, 20), (14, 21), (15, 22), (16, 21), (17, 20), (17, 18)):
        c.px(pt[0], pt[1], PK[4])
    for pt in ((24, 18), (24, 19), (25, 20), (26, 22), (27, 23), (28, 22), (29, 20), (29, 19)):
        c.px(pt[0], pt[1], YL[4])

    return c


# ---------------------------------------------------------------------------
# 5. cp-w02-net-cool.png — 32x48 (2x3, Class A)
#    액체질소 서버 냉각 탱크·호스
# ---------------------------------------------------------------------------
def draw_net_cool() -> Canvas:
    c = Canvas(2, 3)  # 32x48

    # Heavy steel ring base & floor shadow (x=4..24, y=41..46)
    c.ellipse(14, 44, 10.0, 2.2, KU[0])
    c.rect(5, 41, 23, 44, KU[2])
    c.hline(5, 23, 41, KU[0])
    c.hline(6, 22, 42, ST[4])
    for foot_x in (6, 13, 20):
        c.rect(foot_x, 44, foot_x + 2, 46, KU[1])
        c.hline(foot_x, foot_x + 2, 46, KU[0])

    # Main Frosted Cryo Cylinder Body (x=5..23, y=13..41)
    # Cylindrical directional shading from left-top light:
    # x=5 outline, 6=mid, 7..10=bright frost/steel highlight, 11..16=cold blue-steel, 17..21=core shadow, 22=rim bounce, 23=outline
    col_ramp = [
        KU[0],   # 5
        KW[4],   # 6
        KW[6],   # 7
        CW[4],   # 8 (key specular column)
        CW[5],   # 9 (frost peak)
        KW[6],   # 10
        KW[5],   # 11
        KW[4],   # 12
        KW[4],   # 13
        KW[3],   # 14
        KW[3],   # 15
        KW[2],   # 16
        KW[2],   # 17
        KW[1],   # 18
        KW[1],   # 19
        KU[1],   # 20 (core shadow)
        KW[2],   # 21 (reflected cyan/steel bounce)
        KU[0],   # 22
    ]
    for y in range(13, 42):
        for idx, col in enumerate(col_ramp):
            c.px(5 + idx, y, col)

    # Rounded 3/4 Top Dome of Tank (y=8..14)
    c.ellipse(13.5, 13.0, 8.6, 4.2, KU[0])
    c.ellipse(13.5, 13.0, 7.6, 3.3, KW[5])
    c.ellipse(11.8, 12.2, 4.8, 2.0, CW[4])
    c.hline(9, 14, 11, CW[5])
    # Subtle lower elliptical seam of top dome (3/4 top face clarity!)
    for x in range(6, 22):
        dy = 1 if 8 <= x <= 19 else 0
        c.px(x, 15 + dy, KW[3] if x < 14 else KW[1])

    # Protective Top Steel Guard Collar & Brass Pressure Manifold (y=2..11)
    # Guard ring posts
    c.vline(7, 5, 11, KU[0])
    c.vline(8, 5, 11, ST[4])
    c.vline(19, 5, 11, ST[2])
    c.vline(20, 5, 11, KU[0])
    c.hline(7, 20, 4, KU[0])
    c.hline(8, 19, 5, ST[5])
    c.hline(8, 19, 6, KU[1])

    # Central brass valve stem & circular pressure dial gauge (x=11..17, y=2..11)
    c.rect(12, 7, 15, 11, KU[1])
    c.vline(13, 7, 11, YL[3])
    # Red valve handwheel on left of stem (x=9..12, y=6..8)
    c.rect(9, 6, 11, 8, RD[3])
    c.px(10, 6, RD[5])
    # Circular white pressure gauge dial at top (x=12..16, y=2..6)
    c.box(12, 2, 16, 6, WH[5], KU[0])
    c.px(14, 4, RD[4])  # gauge needle
    c.px(15, 3, RD[3])

    # Cryo Blue & Hazard Yellow Horizontal Band around tank (y=19..23)
    for x in range(6, 22):
        shade_b = BL[4] if x < 12 else (BL[3] if x < 17 else BL[1])
        c.px(x, 19, KU[1])
        c.px(x, 20, shade_b)
        c.px(x, 21, shade_b)
        c.px(x, 22, YL[4] if (x % 3 != 0 and x < 18) else KU[1])
    c.px(9, 20, GL[6])
    c.px(10, 20, GL[6])

    # Vertical Glowing Icy-Blue Sight-Glass Level Gauge (x=13..15, y=25..38)
    c.box(12, 24, 16, 39, KU[1], KU[0])
    for gy in range(25, 39):
        if gy < 28:
            c.hline(13, 15, gy, NV[1])  # headspace gas
        else:
            c.px(13, gy, GL[6] if gy % 3 == 0 else GL[5])
            c.px(14, gy, TL[4] if gy > 30 else GL[6])
            c.px(15, gy, BL[3])

    # Rime-Frost Crystal Patches clinging to cold cylinder
    frost_pts = [
        (7, 17), (8, 17), (8, 18), (7, 26), (8, 27), (9, 27), (8, 28),
        (7, 34), (8, 35), (9, 36), (17, 31), (18, 32), (10, 39), (11, 39),
    ]
    for fx, fy in frost_pts:
        c.px(fx, fy, CW[5])

    # Side Outlet Manifold & Dual Insulated Cryo Hoses (x=21..29, y=13..45)
    # Brass/steel side manifold block at x=21..25, y=13..17
    c.box(21, 13, 25, 17, ST[3], KU[0])
    c.px(23, 14, YL[4])
    c.px(23, 15, TL[5])

    # Hose 1 (outer thick frosted braided hose curving to bottom-right floor coupler x=25..29)
    hose1_path = [
        (25, 15), (26, 16), (27, 18), (28, 21), (28, 24), (28, 27),
        (27, 30), (27, 33), (27, 36), (28, 39), (28, 42), (28, 44),
    ]
    for i in range(len(hose1_path) - 1):
        x0, y0 = hose1_path[i]
        x1, y1 = hose1_path[i + 1]
        c.line(x0 - 1, y0, x1 - 1, y1, KU[0])
        c.line(x0 + 1, y0, x1 + 1, y1, KU[0])
        c.line(x0, y0, x1, y1, ST[4] if i % 2 == 0 else CW[4])

    # Hose 2 (inner dark insulated return hose with glowing cyan tracer stripe x=23..25)
    for hy in range(17, 44):
        hx = 24 if hy < 32 else 25
        c.px(hx - 1, hy, KU[0])
        c.px(hx, hy, TL[4] if hy % 3 == 0 else AS[2])
        c.px(hx + 1, hy, KU[0])

    # Floor bulkhead quick-coupler block at bottom right (x=23..29, y=43..46)
    c.box(23, 43, 29, 46, ST[2], KU[0])
    c.hline(24, 28, 44, ST[4])
    c.px(25, 45, TL[5])
    c.px(27, 45, OR[4])

    return c


# ---------------------------------------------------------------------------
# 6. cp-w02-net-holo.png — 48x32 (3x2, Class A)
#    3D 네트워크 방화벽 홀로 투영 테이블
# ---------------------------------------------------------------------------
def draw_net_holo() -> Canvas:
    c = Canvas(3, 2)  # 48x32

    # Anchored tactical base struts & floor contact shadow (x=5..42, y=22..30)
    c.hline(6, 41, 30, KU[0])
    # Pedestal body (y=22..29)
    for y in range(22, 30):
        inset = 0 if y < 25 else (y - 24)
        c.hline(5 + inset, 42 - inset, y, KU[1] if y < 27 else KU[0])
        c.px(5 + inset, y, KU[0])
        c.px(42 - inset, y, KU[0])
    # Heavy corner stabilizer pods
    for fx0, fx1 in ((4, 11), (36, 43)):
        c.box(fx0, 23, fx1, 29, KU[2], KU[0])
        c.hline(fx0 + 1, fx1 - 1, 24, ST[3])
        c.px((fx0 + fx1) // 2, 27, OR[4])

    # Front recessed vent grille with cyan underglow (x=14..33, y=24..28)
    c.box(14, 24, 33, 28, KU[0], KU[2])
    for vx in range(16, 32, 2):
        c.vline(vx, 25, 27, TL[2] if vx % 4 == 0 else KU[2])
    c.hline(19, 28, 26, TL[4])

    # Chamfered Octagonal Tactical Tabletop (x=2..45, y=11..22)
    for y in range(11, 23):
        inset = 0
        if y == 11:
            inset = 4
        elif y == 12:
            inset = 2
        elif y in (13, 22):
            inset = 1
        x0, x1 = 2 + inset, 45 - inset
        c.hline(x0, x1, y, KU[2] if y < 21 else ST[4])
        c.px(x0, y, KU[0])
        c.px(x1, y, KU[0])
        if y == 12:
            c.hline(x0 + 1, x1 - 1, y, ST[3])
    c.hline(6, 41, 11, KU[0])
    c.hline(3, 44, 22, KU[0])

    # Perimeter tactical touch-console pads on tabletop (left & right wings)
    # Left keypad
    c.rect(5, 15, 9, 19, NV[1])
    c.px(6, 16, TL[5])
    c.px(8, 16, OR[4])
    c.hline(6, 8, 18, TL[3])
    # Right keypad
    c.rect(38, 15, 42, 19, NV[1])
    c.px(39, 16, PK[4])
    c.px(41, 16, YL[4])
    c.hline(39, 41, 18, PK[3])

    # Central Recessed Optical Holo-Emitter Lens Array (x=12..35, y=13..20)
    c.ellipse(23.5, 16.5, 11.5, 3.8, KU[0])
    c.ellipse(23.5, 16.5, 10.2, 3.0, NV[1])
    c.ellipse(23.5, 16.5, 7.5, 2.2, BL[2])
    c.ellipse(23.5, 16.5, 4.5, 1.4, TL[4])
    c.hline(21, 26, 16, GL[6])

    # --- Floating 3D Wireframe Cyberspace Firewall Hologram (y=1..17) ---
    # Subtle vertical projection light pillars rising from emitter (crisp pixel dither, binary alpha!)
    for px_x in (16, 20, 23, 24, 27, 31):
        for py in range(10, 17, 2):
            c.px(px_x, py, BL[3] if py > 13 else NV[3])

    # Isometric / 3/4 Wireframe Polyhedral Firewall Node hovering at x=13..34, y=1..15
    # Back diamond / cube edges in electric blue
    c.line(23, 1, 31, 4, BL[4])
    c.line(23, 1, 15, 4, BL[4])
    c.line(15, 4, 15, 11, BL[3])
    c.line(31, 4, 31, 11, BL[3])
    c.line(15, 11, 23, 14, BL[4])
    c.line(31, 11, 23, 14, BL[4])

    # Inner firewall lattice & front isometric wireframe edges in bright neon cyan/ice
    c.line(15, 4, 23, 7, TL[5])
    c.line(31, 4, 23, 7, TL[5])
    c.line(23, 7, 23, 14, GL[6])
    # Orbiting firewall barrier ring around mid-plane
    c.line(12, 8, 23, 11, TL[4])
    c.line(35, 8, 23, 11, TL[4])
    c.line(12, 8, 17, 6, TL[3])
    c.line(35, 8, 30, 6, TL[3])

    # Pulsing Red/Magenta Black-ICE Firewall Core inside the wireframe cube (x=21..25, y=6..10)
    c.rect(22, 7, 24, 9, PK[4])
    c.px(23, 8, PK[5])
    c.px(23, 6, RD[4])
    c.px(23, 10, RD[4])
    c.px(21, 8, RD[4])
    c.px(25, 8, RD[4])

    # Bright vertex nodes (cyan & amber data packets)
    for vx, vy, vcol in (
        (23, 1, GL[6]),
        (15, 4, GL[6]),
        (31, 4, GL[6]),
        (23, 7, CW[5]),
        (15, 11, TL[5]),
        (31, 11, TL[5]),
        (23, 14, GL[6]),
        (12, 8, YL[5]),
        (35, 8, YL[5]),
    ):
        c.px(vx, vy, vcol)

    return c


# ---------------------------------------------------------------------------
# 7. cp-w02-net-ups.png — 32x32 (2x2, Class A)
#    대용량 무정전 배터리 백업 뱅크
# ---------------------------------------------------------------------------
def draw_net_ups() -> Canvas:
    c = Canvas(2, 2)  # 32x32

    # Heavy industrial base skids & floor contact (y=29..30)
    c.rect(3, 29, 28, 30, KU[0])
    c.rect(4, 28, 8, 30, KU[1])
    c.rect(23, 28, 27, 30, KU[1])

    # Visible 3/4 Top Plate of Lithium UPS Bank (x=2..29, y=3..12)
    c.box(2, 3, 29, 12, KU[3], KU[0])
    c.hline(3, 28, 4, ST[4])   # top-left bright bevel
    c.vline(3, 4, 11, ST[4])
    c.hline(3, 28, 11, ST[5])  # crisp front top edge

    # Recessed side lift handles on top face
    c.rect(4, 6, 6, 9, KU[1])
    c.vline(5, 6, 9, ST[3])
    c.rect(25, 6, 27, 9, KU[1])
    c.vline(26, 6, 9, ST[3])

    # Heavy copper/red positive & blue negative DC busbar terminals on top (x=8..23, y=5..9)
    c.box(8, 5, 23, 9, KU[1], KU[0])
    # Positive copper/red terminal block
    c.rect(10, 6, 13, 8, OR[4])
    c.px(11, 6, YL[5])
    c.px(12, 7, RD[4])
    # Inter-cell copper busbar bridge
    c.hline(14, 17, 7, OR[3])
    # Negative blue/steel terminal block
    c.rect(18, 6, 21, 8, BL[4])
    c.px(19, 6, GL[5])

    # Front Elevation: Stacked Modular Lithium Cells & Digital Charge Readout (x=2..29, y=12..29)
    c.box(2, 12, 29, 29, KU[2], KU[0])
    c.vline(3, 13, 28, ST[3])
    c.vline(28, 13, 28, KU[1])

    # Upper Control & Digital Charge Percentage Module (y=13..19)
    # Recessed OLED screen (x=5..18, y=13..18)
    c.box(5, 13, 18, 18, NV[0], KU[0])
    # Battery charge bar + "98%" crisp pixel indicator in bright green/cyan
    c.rect(7, 15, 11, 16, GN[4])
    c.vline(7, 15, 16, GN[5])
    c.vline(9, 15, 16, GN[5])
    # Crisp bright digits / percent pips on right of OLED
    c.rect(13, 14, 14, 17, TL[5])
    c.px(16, 14, YL[5])
    c.px(15, 17, YL[5])
    c.px(16, 15, GL[6])
    c.px(15, 16, GL[6])

    # Main Red Circuit Breaker Toggle & High-Voltage Lightning Badge (x=20..27, y=13..18)
    c.box(20, 13, 23, 18, KU[1], KU[0])
    c.rect(21, 14, 22, 16, RD[4])
    c.px(21, 14, RD[5])
    # Yellow warning triangle badge
    c.rect(25, 14, 27, 17, YL[4])
    c.px(26, 15, KU[0])
    c.px(26, 16, KU[0])

    # Mid & Lower Stacked Lithium Power Cell Packs (y=19..23 and y=23..27)
    for py0 in (19, 23):
        c.hline(3, 28, py0, KU[0])
        c.hline(4, 27, py0 + 1, ST[3])
        # Heatsink louver slots on left
        for lx in range(5, 16, 2):
            c.vline(lx, py0 + 2, py0 + 3, KU[0])
        # Individual cell balance LEDs on right
        for cx_i, lcol in enumerate((GN[5], GN[4], GN[5], TL[5])):
            c.px(19 + cx_i * 2, py0 + 2, lcol)

    # Bottom Hazard Yellow-Black Bumper Strip (y=27..28)
    for hx in range(4, 28):
        is_yel = ((hx + 0) // 2) % 2 == 0
        c.px(hx, 27, YL[4] if is_yel else KU[1])
        is_yel2 = ((hx + 1) // 2) % 2 == 0
        c.px(hx, 28, YL[3] if is_yel2 else KU[0])

    # Thick armored AC output cable gland protruding slightly on right side (x=29..31, y=21..26)
    c.rect(29, 21, 30, 25, KU[0])
    c.px(29, 22, OR[4])
    c.px(29, 23, ST[3])

    return c


# ---------------------------------------------------------------------------
# 8. cp-w02-net-ant.png — 32x48 (2x3, Class A)
#    실내 신호 증폭·전파 교란기 어레이
# ---------------------------------------------------------------------------
def draw_net_ant() -> Canvas:
    c = Canvas(2, 3)  # 32x48

    # --- Central Vertical Telescoping Mast (x=14..17, y=4..43) ---
    c.box(14, 5, 17, 43, ST[2], KU[0])
    c.vline(15, 6, 42, ST[5])  # bright cylindrical left highlight

    # --- Top Glowing Red Pulse Beacon LED Dome (x=13..18, y=2..6) ---
    c.rect(13, 5, 18, 6, KU[1])
    c.box(13, 2, 18, 5, RD[3], RD[0])
    c.rect(14, 3, 17, 4, RD[4])
    c.px(15, 3, PK[5])  # blazing hot LED core
    c.px(16, 3, RD[5])
    # Subtle RF status collar just below beacon
    c.hline(13, 18, 7, KU[0])
    c.px(15, 8, YL[4])

    # --- Twin Directional Fin Phased-Array Antennas (y=5..22) ---
    # Left Fin Blade (x=3..12, y=5..21) — angled outward with visible 3/4 top edge
    for x in range(3, 13):
        top_y = 5 + (12 - x) // 3
        bot_y = 21 - (12 - x) // 4
        c.px(x, top_y, KU[0])
        c.px(x, top_y + 1, CW[4])  # crisp 3/4 top fin thickness!
        c.px(x, bot_y, KU[0])
        for y in range(top_y + 2, bot_y):
            if x in (3, 12):
                c.px(x, y, KU[0])
            else:
                c.px(x, y, KW[2] if x < 9 else KW[1])
    # Gold/copper RF dipole microstrip traces on Left Fin
    for gy in (10, 13, 16):
        c.hline(5, 10, gy, YL[4])
        c.px(5, gy, OR[4])
    c.vline(8, 9, 17, YL[3])

    # Right Fin Blade (x=19..28, y=5..21) — symmetric directional phased array
    for x in range(19, 29):
        top_y = 5 + (x - 19) // 3
        bot_y = 21 - (x - 19) // 4
        c.px(x, top_y, KU[0])
        c.px(x, top_y + 1, ST[4])  # 3/4 top fin thickness
        c.px(x, bot_y, KU[0])
        for y in range(top_y + 2, bot_y):
            if x in (19, 28):
                c.px(x, y, KU[0])
            else:
                c.px(x, y, KW[2] if x < 24 else KU[2])
    # Gold/copper RF dipole microstrip traces on Right Fin
    for gy in (10, 13, 16):
        c.hline(21, 26, gy, YL[3])
        c.px(26, gy, OR[4])
    c.vline(23, 9, 17, YL[4])

    # Horizontal Mounting Cross-Boom linking Twin Fins to Mast (y=12..15)
    c.rect(12, 12, 19, 15, KU[1])
    c.hline(12, 19, 13, ST[4])
    c.px(13, 14, RD[4])
    c.px(18, 14, RD[4])

    # --- Mid Transceiver / Signal Jammer Amplifier Box (x=8..23, y=21..31) ---
    # 3/4 top lid (y=21..24)
    c.box(8, 21, 23, 24, ST[3], KU[0])
    c.hline(9, 22, 22, ST[5])
    # Front ruggedized chassis (y=24..31)
    c.box(8, 24, 23, 31, KU[2], KU[0])
    # Side cooling heatsink fins (x=6..8 and x=23..25)
    for hy in range(23, 31, 2):
        c.hline(6, 7, hy, ST[3])
        c.hline(6, 7, hy + 1, KU[0])
        c.hline(24, 25, hy, ST[2])
        c.hline(24, 25, hy + 1, KU[0])

    # Jammer RF power bargraph & pulse indicator on transceiver front
    c.rect(10, 26, 17, 29, KU[0])
    c.px(11, 27, GN[4])
    c.px(12, 27, YL[4])
    c.px(13, 27, OR[5])
    c.px(14, 27, RD[4])
    c.px(15, 27, RD[5])
    c.px(16, 27, PK[5])
    c.hline(11, 15, 28, TL[4])
    # Coax SMA connectors & toggle switch
    c.px(19, 26, YL[5])
    c.px(21, 26, YL[4])
    c.px(20, 28, RD[5])

    # Coax feeder loops from box up to left & right fin antennas
    c.line(9, 21, 7, 19, KU[0])
    c.line(22, 21, 24, 19, KU[0])

    # --- Heavy Splayed Tripod Base (y=31..46) ---
    # Tripod hub collar (x=12..19, y=31..34)
    c.box(12, 31, 19, 34, KU[1], KU[0])
    c.hline(13, 18, 32, YL[4])  # locking clamp ring

    # Left splayed leg (from x=13,y=34 down to x=4,y=45)
    c.line(12, 34, 3, 44, KU[0])
    c.line(13, 34, 4, 44, ST[4])
    c.line(14, 34, 5, 44, KU[2])
    c.line(14, 35, 6, 44, KU[0])
    c.box(2, 44, 6, 46, KU[1], KU[0])  # left rubber foot
    c.hline(3, 5, 44, ST[3])

    # Right splayed leg (from x=18,y=34 down to x=27,y=45)
    c.line(17, 35, 25, 44, KU[0])
    c.line(17, 34, 26, 44, KU[2])
    c.line(18, 34, 27, 44, ST[3])
    c.line(19, 34, 28, 44, KU[0])
    c.box(25, 44, 29, 46, KU[1], KU[0])  # right rubber foot
    c.hline(26, 28, 44, ST[3])

    # Horizontal tripod spreader bars at y=39
    c.hline(9, 22, 39, KU[0])
    c.hline(10, 21, 38, ST[2])

    # Center-front tripod leg (x=14..17, y=34..46, projecting slightly forward)
    c.box(14, 34, 17, 45, KU[2], KU[0])
    c.vline(15, 35, 44, ST[4])
    c.box(13, 44, 18, 46, KU[1], KU[0])
    c.hline(14, 17, 45, YL[3])

    return c


# ---------------------------------------------------------------------------
# 9. cp-w02-net-box.png — 32x32 (2x2, Class A)
#    회로기판·케이블 릴 보관 플라스틱 상자
# ---------------------------------------------------------------------------
def draw_net_box() -> Canvas:
    c = Canvas(2, 2)  # 32x32

    # Ground contact shadow
    c.hline(3, 28, 30, KU[0])

    # Outer Rugged Polymer Crate Top Rim & Open Interior (x=2..29, y=4..18)
    c.box(2, 4, 29, 18, KW[4], KU[0])
    c.hline(3, 28, 5, KW[6])   # top-left lit rim
    c.vline(3, 5, 17, KW[5])

    # Yellow reinforced corner bumper clips on all 4 corners of rim
    for cx0, cy0 in ((2, 4), (27, 4), (2, 16), (27, 16)):
        c.rect(cx0, cy0, cx0 + 2, cy0 + 2, KU[0])
        c.px(cx0 + 1, cy0 + 1, YL[4])

    # Dark recessed open bin interior + center divider (x=5..26, y=6..16)
    c.rect(5, 6, 26, 16, KU[0])
    c.rect(5, 6, 26, 8, KW[1])  # visible back inner wall of bin (3/4 depth)
    c.vline(15, 6, 16, KW[2])   # bin divider

    # --- Left Bin Contents: Spare GPUs & Green PCBs sticking up (x=6..14, y=3..15) ---
    # Back PCB board (green solder mask + gold PCIe fingers)
    c.box(6, 3, 13, 10, GN[2], KU[0])
    c.hline(7, 12, 4, GN[4])
    for gx in range(7, 13, 2):
        c.px(gx, 5, YL[5])  # gold pins
        c.px(gx, 7, KU[1])  # VRAM chips
    # Front Dual-Fan GPU card angled in front (x=7..14, y=7..15)
    c.box(7, 7, 14, 15, KU[2], KU[0])
    c.vline(7, 6, 12, ST[5])  # silver PCIe I/O bracket
    c.hline(8, 13, 8, ST[4])  # top GPU shroud edge
    # Twin mini GPU cooling fans
    c.rect(8, 10, 10, 12, KU[0])
    c.px(9, 11, ST[4])
    c.rect(11, 10, 13, 12, KU[0])
    c.px(12, 11, PK[4])  # RGB accent on GPU shroud
    c.hline(8, 13, 14, YL[4])  # gold PCIe edge connector

    # --- Right Bin Contents: Fiber-Optic Spools & Cooling Fan (x=16..26, y=3..16) ---
    # Spool 1: Bright Cyan Fiber-Optic Reel (x=16..21, y=3..11)
    c.box(16, 3, 21, 11, KU[2], KU[0])
    c.vline(17, 4, 10, ST[3])  # left reel flange
    c.vline(20, 4, 10, ST[2])  # right reel flange
    for fy in range(4, 11):
        c.px(18, fy, TL[5] if fy < 8 else TL[4])
        c.px(19, fy, GL[6] if fy == 5 else TL[3])

    # Spool 2: Neon Magenta Fiber-Optic Reel (x=21..26, y=5..13)
    c.box(21, 5, 26, 13, KU[2], KU[0])
    c.vline(22, 6, 12, ST[3])
    c.vline(25, 6, 12, ST[2])
    for fy in range(6, 13):
        c.px(23, fy, PK[4] if fy < 10 else PK[3])
        c.px(24, fy, PK[5] if fy == 7 else PK[2])

    # Spare square 80mm Case Cooling Fan tucked in front-right (x=17..23, y=11..16)
    c.box(17, 11, 23, 16, KU[1], KU[0])
    c.hline(18, 22, 12, ST[3])
    c.ellipse(20, 14, 1.8, 1.3, KU[3])
    c.px(20, 14, CW[4])

    # Front rim lip of crate (y=17..18)
    c.hline(4, 27, 17, KW[5])
    c.hline(3, 28, 18, KU[0])

    # Crate Front Elevation Wall with Molded Ribs & Inventory Label (x=3..28, y=19..29)
    c.box(3, 19, 28, 29, KW[2], KU[0])
    c.vline(4, 19, 28, KW[4])  # left key-light bevel
    c.vline(27, 19, 28, KW[1])

    # Recessed front hand-grip slot (x=12..19, y=20..22)
    c.box(12, 20, 19, 22, KU[0], KW[1])
    c.hline(13, 18, 22, KW[3])

    # Vertical molded structural ribs on front wall
    for rx in (7, 10, 21, 24):
        c.vline(rx, 20, 28, KU[1])
        c.vline(rx + 1, 20, 28, KW[3])

    # Barcode / orange hazard parts sticker on front-left (x=12..19, y=24..27)
    c.box(12, 24, 19, 27, WH[5], KU[0])
    c.hline(13, 18, 25, OR[4])
    c.px(14, 26, KU[1])
    c.px(16, 26, KU[1])
    c.px(17, 26, KU[1])

    # Loose glowing cyan fiber pigtail hanging out over the front crate lip!
    for fx, fy, fcol in (
        (19, 15, TL[4]),
        (20, 16, TL[5]),
        (20, 17, GL[6]),
        (20, 18, TL[5]),
        (21, 19, TL[4]),
        (22, 20, TL[4]),
        (22, 21, YL[5]),  # gold LC fiber ferrule tip
    ):
        c.px(fx, fy, fcol)

    return c


# ---------------------------------------------------------------------------
# 10. cp-w02-net-cbl.png — 48x16 (3x1, Class C, decal=true)
#     바닥 테이핑된 다발 광케이블 라인(바닥)
# ---------------------------------------------------------------------------
def draw_net_cbl() -> Canvas:
    c = Canvas(3, 1)  # 48x16 — Flat walkable ground decal (calm profile, zero pure black)

    # Slight organic wave offset along the 48px horizontal floor cable run
    def wave(x: int) -> int:
        # Gentle +/-1px floor settle wave so cables feel laid by hand, seamless at ends
        phase = (x % 24)
        if 5 <= phase <= 11:
            return 0
        if 17 <= phase <= 22:
            return 1
        return 0

    # Draw 4 bundled parallel floor cables spanning x=0..47 (y around 4..11)
    for x in range(0, 48):
        wy = wave(x)
        # Top ground contact edge (low-profile slate, never harsh)
        c.px(x, 3 + wy, KU[1])

        # Cable 1: Armored dark steel power conduit (y=4..5 + wy)
        c.px(x, 4 + wy, ST[3] if x % 3 != 0 else ST[2])
        c.px(x, 5 + wy, KU[2])

        # Cable 2: Cyan fiber-optic trunk line (y=6..7 + wy, calm floor-safe sheen)
        c.px(x, 6 + wy, TL[3] if x % 4 != 0 else TL[4])
        c.px(x, 7 + wy, TL[1])

        # Cable 3: Heavy rubber main trunk (y=8..9 + wy)
        c.px(x, 8 + wy, AS[3] if (x // 2) % 2 == 0 else AS[2])
        c.px(x, 9 + wy, KU[1])

        # Cable 4: Muted magenta data line (y=10 + wy)
        c.px(x, 10 + wy, PK[2] if x % 3 != 0 else PK[3])

        # Bottom ground contact edge
        c.px(x, 11 + wy, KU[0])

    # Metal inline splice collar on main trunk around x=16..18
    for sx in range(16, 19):
        wy = wave(sx)
        c.vline(sx, 4 + wy, 9 + wy, ST[4] if sx == 17 else ST[2])
        c.px(sx, 10 + wy, KU[1])

    # Three Yellow-and-Dark-Slate Hazard Gaffer Tape Strips holding bundle flat to floor!
    # Placed at x=6..11, x=21..26, x=35..40 spanning y=2..13
    tape_zones = [(6, 11), (21, 26), (35, 40)]
    for tx0, tx1 in tape_zones:
        for x in range(tx0, tx1 + 1):
            # Slight ragged gaffer-tape ends at y=2 and y=13
            y_top = 2 if (x + tx0) % 3 != 0 else 3
            y_bot = 13 if (x + tx1) % 3 != 1 else 12

            c.px(x, y_top - 1, KU[1]) if y_top > 2 else None
            for y in range(y_top, y_bot + 1):
                if x in (tx0, tx1):
                    # Crisp vertical tape cut edge
                    c.px(x, y, KU[1])
                else:
                    # 45-degree diagonal yellow-black(slate) hazard stripes
                    diag = ((x + y) // 2) % 2 == 0
                    # Slightly raised center bulge over cable bundle (y=5..10 brighter than flat floor tabs y=2..4, 11..13)
                    on_hump = 5 <= y <= 10
                    if diag:
                        col = YL[4] if (on_hump and y <= 7) else (YL[3] if on_hump else YL[2])
                    else:
                        col = KU[2] if (on_hump and y <= 7) else KU[1]
                    c.px(x, y, col)
            c.px(x, y_bot, KU[0])

    return c


# ---------------------------------------------------------------------------
# Batch registry & strict verification / preview sheet builder
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("cp-w02-net-bath", 3, 2, "Class A", draw_net_bath),
    ("cp-w02-net-rig", 4, 3, "Class A", draw_net_rig),
    ("cp-w02-net-rack", 2, 3, "Class A", draw_net_rack),
    ("cp-w02-net-deck", 3, 2, "Class A", draw_net_deck),
    ("cp-w02-net-cool", 2, 3, "Class A", draw_net_cool),
    ("cp-w02-net-holo", 3, 2, "Class A", draw_net_holo),
    ("cp-w02-net-ups", 2, 2, "Class A", draw_net_ups),
    ("cp-w02-net-ant", 2, 3, "Class A", draw_net_ant),
    ("cp-w02-net-box", 2, 2, "Class A", draw_net_box),
    ("cp-w02-net-cbl", 3, 1, "Class C (decal)", draw_net_cbl),
]


def verify_buffer_strict(item_id: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{item_id}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255]
    assert len(opaque) > 0, f"{item_id}: empty sprite"
    for r, g, b, _ in opaque:
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{item_id}: pure black #000000 forbidden"
        assert rgb in allowed_rgbs, f"{item_id}: color {rgb} outside fable-city.json"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    cols, rows = 5, 2
    cell_w, cell_h = 300, 268
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 18, 31, 255))
    draw = ImageDraw.Draw(sheet)
    draw.rectangle([0, 0, sheet.width - 1, hdr_h - 1], fill=(28, 26, 44, 255))
    draw.text(
        (14, 10),
        "CP02 Cyberpunk City Netrunner Den - Batch cp02_b03 Ice Bath, Rig & Server Rack (4x QA + 1x | fable-city.json)",
        fill=(196, 224, 228, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 28, 44, 255),
            outline=(59, 66, 99, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (204 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 40, 56, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 48, 68, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(65, 66, 87, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(65, 66, 87, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(84, 144, 168, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(42, 40, 56, 255),
            outline=(84, 144, 168, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("cp-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(238, 242, 242, 255))
        draw.text(
            (x0 + 12, y0 + cell_h - 22),
            f"{wt}x{ht} ({sw}x{sh}px) | {fcls}",
            fill=(138, 148, 168, 255),
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
