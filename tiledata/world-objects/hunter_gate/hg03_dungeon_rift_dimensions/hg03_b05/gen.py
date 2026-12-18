#!/usr/bin/env python3
"""1-Pass pixel-art generator for HG03 batch hg03_b05.

World: hunter_gate
Wave: hg03_dungeon_rift_dimensions / Batch: hg03_b05
Title: 개미굴·거대 곤충 군락 던전 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct visible top plane + front elevation,
             top-left directional lighting; Class D decal lies flat and walkable on ground).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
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
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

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

    def outline_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def polygon(self, pts: list[tuple[int, int]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, min(ys))
        y_max = min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if y1 == y2:
                    continue
                if min(y1, y2) <= y < max(y1, y2):
                    x_int = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
                    xs.append(x_int)
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.hline(int(round(xs[j])), int(round(xs[j + 1])), y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px_if_empty(x, y, col)

    def outline_silhouette(self, col: RGBA) -> None:
        h, w = self.h, self.w
        snap = self.buf[:, :, 3].copy()
        for y in range(h):
            for x in range(w):
                if snap[y, x] == 0:
                    continue
                if (
                    x == 0
                    or x == w - 1
                    or y == 0
                    or y == h - 1
                    or snap[y - 1, x] == 0
                    or snap[y + 1, x] == 0
                    or snap[y, x - 1] == 0
                    or snap[y, x + 1] == 0
                ):
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# Organic resin / chitin shading helpers
# ---------------------------------------------------------------------------
def draw_chitin_tube_segment(
    c: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    ramp: list[RGBA],
    bias: int = 0,
) -> None:
    """Render a plump organic top-left lit chitin/resin lobe."""
    n = len(ramp)
    x_min = max(0, int(cx - rx - 1))
    x_max = min(c.w - 1, int(cx + rx + 1))
    y_min = max(0, int(cy - ry - 1))
    y_max = min(c.h - 1, int(cy + ry + 1))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = (x - cx) / max(rx, 0.5)
            dy = (y - cy) / max(ry, 0.5)
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                # Lit from top-left (-0.45, -0.45)
                ld = math.sqrt((dx + 0.42) ** 2 + (dy + 0.42) ** 2)
                idx = int(round((n - 1) - ld * (n * 0.58))) + bias
                idx = max(1, min(n - 1, idx))
                c.px(x, y, ramp[idx])


# ---------------------------------------------------------------------------
# 1. hg-w03-ant-mnd — 64x64 (4x4, Class A)
# 거대 키틴 개미탑 둥지
# ---------------------------------------------------------------------------
def make_ant_mnd() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    dw = R["darkwood"]
    cha = R["cha"]
    sol = R["soil"]
    org = R["orange"]

    c.shadow_under(6, 59, 58, 61, dw[0])

    # Spreading organic root buttresses at base (y=48..60)
    for bx, bw in ((11, 8), (22, 10), (35, 10), (49, 8)):
        draw_chitin_tube_segment(c, bx, 55, bw, 5, sol, bias=0)

    # Stacked ribbed mud-and-chitin spire tiers tapering upward (y=6..58)
    tiers = [
        (31.5, 52, 25, 7, 0),
        (31.5, 45, 22, 7, 0),
        (31.0, 38, 19, 6, 0),
        (31.0, 31, 16, 6, 1),
        (31.0, 24, 14, 5, 1),
        (31.5, 18, 12, 5, 1),
        (31.5, 12, 10, 4, 1),
    ]
    for cx, cy, rx, ry, b in tiers:
        draw_chitin_tube_segment(c, cx, cy, rx, ry, cha, bias=b)
        # Organic horizontal suture crease under each chitin fold
        c.hline(int(cx - rx + 3), int(cx + rx - 3), int(cy + ry - 1), dw[1])

    # Secondary side chimney turrets on left (x=10..21, y=22..44) & right (x=42..53, y=26..48)
    for scx, y_top, y_bot, srx in ((15.5, 22, 42, 6.0), (47.5, 26, 46, 6.0)):
        for sy in range(y_bot, y_top, -4):
            draw_chitin_tube_segment(c, scx, sy, srx, 3.5, cha, bias=0)
            srx = max(4.0, srx - 0.35)
        # 3/4 Open Chimney Vent on top of side turret
        c.ellipse(scx, y_top + 1, 4.2, 2.2, cha[6])
        c.ellipse(scx, y_top + 1, 2.8, 1.3, dw[0])

    # Main 3/4 Open Crater Vent at Summit (cx=31.5, cy=7, rx=8.5, ry=3.8)
    c.ellipse(31.5, 7.5, 8.8, 3.8, cha[6])
    c.ellipse(31.5, 7.3, 6.6, 2.5, dw[1])
    c.ellipse(31.5, 7.5, 4.8, 1.7, dw[0])
    c.hline(26, 36, 10, cha[7])  # sunlit 3/4 front crater lip

    # Burrowed Dark Ant-Tunnel Holes with glossy amber-resin rims
    holes = [
        (31, 49, 6, 5),   # Grand lower entrance burrow
        (22, 34, 4, 3),   # Mid-left tunnel mouth
        (40, 37, 4, 3),   # Mid-right tunnel mouth
        (31, 21, 3, 2.5), # Upper scout hole
    ]
    for hx, hy, hrx, hry in holes:
        c.ellipse(hx, hy, hrx + 1.3, hry + 1.2, cha[5])
        c.ellipse(hx, hy + 0.5, hrx, hry, dw[0])
        c.hline(int(hx - hrx + 1), int(hx + hrx - 1), int(hy + hry), org[4])
        c.px(int(hx - hrx // 2), int(hy + hry + 1), org[5])

    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 2. hg-w03-ant-egg — 48x32 (3x2, Class C)
# 반투명 발광 마수 알주머니
# ---------------------------------------------------------------------------
def draw_egg_sac(c: Canvas, cx: int, cy: int, rx: int, ry: int) -> None:
    """Translucent glowing pale-teal insect egg sac with curled dark embryo silhouette."""
    tel = R["teal"]
    gls = R["glass"]
    wht = R["white"]
    dw = R["darkwood"]

    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            dx = (x - cx) / max(1.0, float(rx))
            dy = (y - cy) / max(1.0, float(ry))
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.78:
                    col = tel[1] if (dx + dy) > 0 else tel[2]
                elif d2 > 0.45:
                    col = tel[3] if (dx + dy) > 0.2 else tel[4]
                else:
                    col = tel[5]
                c.px(x, y, col)

    # Curled dark larva embryo silhouette faintly visible inside glowing membrane
    c.px(cx, cy, tel[1])
    c.px(cx + 1, cy, tel[1])
    c.px(cx + 1, cy + 1, dw[2])
    c.px(cx, cy + 1, tel[2])
    c.px(cx - 1, cy, tel[2])

    # Wet specular highlight on top-left of translucent sac
    c.px(cx - rx // 2, cy - ry // 2, wht[6])
    c.px(cx - rx // 2 + 1, cy - ry // 2, gls[6])
    c.px(cx - rx // 2, cy - ry // 2 + 1, gls[6])


def make_ant_egg() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    cha = R["cha"]
    sol = R["soil"]

    c.shadow_under(4, 44, 27, 29, dw[0])

    # Sticky organic resin bed & nest cradle (x=3..44, y=18..28)
    c.ellipse(23.5, 23.0, 20.0, 5.5, dw[1])
    c.ellipse(23.5, 22.5, 18.5, 4.5, sol[2])
    c.ellipse(23.5, 22.0, 16.0, 3.5, cha[3])

    # Back row of glowing egg sacs
    draw_egg_sac(c, 15, 13, 5, 7)
    draw_egg_sac(c, 32, 14, 5, 7)
    # Central largest queen-brood egg sac
    draw_egg_sac(c, 24, 13, 6, 8)
    # Front row smaller egg sacs
    draw_egg_sac(c, 10, 19, 4, 5)
    draw_egg_sac(c, 37, 19, 4, 5)
    draw_egg_sac(c, 20, 20, 4, 5)
    draw_egg_sac(c, 29, 20, 4, 5)

    # Sticky amber resin filaments wrapping the lower bases of eggs
    for lx0, ly0, lx1, ly1 in (
        (6, 24, 15, 19),
        (14, 25, 24, 20),
        (24, 21, 33, 25),
        (32, 20, 41, 24),
    ):
        c.line(lx0, ly0, lx1, ly1, cha[5])

    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 3. hg-w03-ant-web — 64x48 (4x3, Class A)
# 끈적한 수지 격벽 막
# ---------------------------------------------------------------------------
def make_ant_web() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dw = R["darkwood"]
    cha = R["cha"]
    sol = R["soil"]
    org = R["orange"]

    c.shadow_under(3, 61, 43, 46, dw[0])

    # Stretched amber-chitin membrane backing across cavern opening (x=10..53, y=8..43)
    c.polygon(
        [(10, 8), (22, 11), (32, 9), (42, 11), (53, 8), (54, 42), (41, 40), (32, 43), (21, 40), (10, 42)],
        cha[2],
    )
    # Top-left lit glossy resin sheet shading
    for y in range(10, 42):
        for x in range(11, 53):
            if c.get_a(x, y) == 255:
                val = 4 if (x + y < 48) else (3 if (x + y < 68) else 2)
                if (x * 3 + y * 5) % 11 == 0:
                    val += 1
                c.px(x, y, cha[val])

    # Thick braided organic chitin tendon strands crisscross across membrane
    tendons = [
        (9, 10, 54, 13),
        (10, 9, 53, 39),
        (10, 39, 53, 10),
        (10, 24, 53, 25),
        (22, 10, 20, 41),
        (32, 9, 32, 43),
        (42, 10, 44, 41),
    ]
    for x0, y0, x1, y1 in tendons:
        c.line(x0, y0, x1, y1, cha[5])
        c.line(x0, y0 - 1, x1, y1 - 1, cha[6])
        c.line(x0, y0 + 1, x1, y1 + 1, dw[2])

    # Punch oval organic fenestrations (transparent holes) between tendons for genuine webbed look!
    holes = [
        (16, 17, 3.2, 2.5),
        (27, 16, 3.0, 2.5),
        (37, 16, 3.0, 2.5),
        (47, 18, 3.2, 2.5),
        (16, 32, 3.2, 2.8),
        (27, 33, 3.2, 2.6),
        (37, 33, 3.2, 2.6),
        (47, 31, 3.0, 2.6),
        (25, 24, 2.2, 1.8),
        (39, 24, 2.2, 1.8),
    ]
    for hcx, hcy, hrx, hry in holes:
        # Rim around hole
        c.ellipse(hcx, hcy, hrx + 1.0, hry + 1.0, cha[5])
        # Punch transparent center
        for yy in range(int(hcy - hry - 1), int(hcy + hry + 2)):
            for xx in range(int(hcx - hrx - 1), int(hcx + hrx + 2)):
                dx = (xx - hcx) / hrx
                dy = (yy - hcy) / hry
                if dx * dx + dy * dy <= 1.0:
                    c.px(xx, yy, None)

    # Left & Right Organic Chitin-Rock Cavern Buttress Pillars (x=2..12 and x=51..61, y=4..44)
    for px0, px1, is_left in ((2, 12, True), (51, 61, False)):
        mid = (px0 + px1) / 2.0
        for sy in range(41, 7, -4):
            draw_chitin_tube_segment(c, mid, sy, 5.2, 3.6, sol, bias=1 if is_left else 0)
        # Visible 3/4 top cap of organic pillar (y=4..10)
        c.ellipse(mid, 7.0, 5.2, 3.0, cha[5] if is_left else cha[4])
        c.hline(px0 + 2, px1 - 2, 6, cha[6])

    # Glistening amber sap droplets hanging from web strands
    for dx, dy in ((22, 27), (32, 28), (42, 26), (19, 13), (45, 14)):
        c.vline(dx, dy, dy + 2, org[4])
        c.px(dx, dy + 2, org[5])

    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 4. hg-w03-ant-arc — 64x48 (4x3, Class A)
# 곤충 군락 유기체 아치
# ---------------------------------------------------------------------------
def make_ant_arc() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dw = R["darkwood"]
    cha = R["cha"]
    sol = R["soil"]
    org = R["orange"]

    c.shadow_under(3, 60, 43, 46, dw[0])

    # Curved segmented rib-arch built from overlapping 3/4 organic chitin rings!
    # Arc path from left foot (10, 42) -> crown (31.5, 9) -> right foot (53, 42)
    steps = 19
    for i in range(steps):
        t = i / (steps - 1)
        angle = math.pi * (1.0 - t)  # pi (left) to 0 (right)
        cx = 31.5 + 21.5 * math.cos(angle)
        cy = 41.0 - 31.0 * math.sin(angle)
        rx = 7.5 - 1.2 * math.sin(angle)
        ry = 5.5 + 1.0 * math.sin(angle)
        bias = 1 if cx < 34 else 0
        draw_chitin_tube_segment(c, cx, cy, rx, ry, cha if i % 2 == 0 else sol, bias=bias)
        # Segment suture groove
        c.ellipse(cx, cy, rx - 0.5, ry - 0.5, cha[4 + bias] if i % 2 == 0 else sol[3 + bias])
        draw_chitin_tube_segment(c, cx, cy, rx - 1.2, ry - 1.2, cha, bias=bias)

    # Extra 3/4 dorsal spine ridge plates along top of arch (y=3..13)
    for sx, sy in ((22, 9), (27, 7), (32, 6), (37, 7), (42, 9)):
        c.ellipse(sx, sy, 3.8, 2.2, cha[6])
        c.hline(sx - 2, sx + 1, sy - 1, cha[7])

    # Dark recessed tunnel shadow under inner arch soffit for clear 3/4 depth (x=18..45, y=15..22)
    for x in range(18, 46):
        dx = (x - 31.5) / 14.5
        if abs(dx) <= 1.0:
            y_arch = int(round(41.0 - 25.0 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            c.vline(x, y_arch - 2, y_arch + 1, dw[1])

    # Dripping golden-amber sap stalactites hanging inside tunnel mouth
    drips = [(24, 20, 4), (29, 17, 5), (34, 17, 4), (39, 20, 3)]
    for dx, dy, dh in drips:
        c.vline(dx, dy, dy + dh, org[3])
        c.px(dx, dy + dh, org[5])
        c.px(dx, dy + dh - 1, org[4])

    # Flared organic mud-root bases anchoring left & right arch legs (y=40..44)
    draw_chitin_tube_segment(c, 10, 42, 8.5, 3.5, sol, bias=1)
    draw_chitin_tube_segment(c, 53, 42, 8.5, 3.5, sol, bias=0)

    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 5. hg-w03-ant-shl — 48x32 (3x2, Class C)
# 거대 갑각 파편 더미
# ---------------------------------------------------------------------------
def draw_carapace_plate(
    c: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    tilt: float = 0.0,
) -> None:
    """Curved dark-violet iridescent giant-ant exoskeleton shell plate."""
    kaw = R["kawara"]
    nav = R["navy"]
    pnk = R["pink"]
    blu = R["blue"]
    wht = R["white"]
    dw = R["darkwood"]

    for y in range(cy - ry - 2, cy + ry + 3):
        for x in range(cx - rx - 2, cx + rx + 3):
            dx = ((x - cx) + (y - cy) * tilt) / max(1.0, float(rx))
            dy = (y - cy) / max(1.0, float(ry))
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.82:
                    col = dw[0]
                elif dx + dy < -0.55:
                    col = blu[5]
                elif dx + dy < -0.15:
                    col = nav[4] if (x + y) % 3 != 0 else pnk[2]
                elif dx + dy < 0.35:
                    col = kaw[2] if (x % 4 != 0) else pnk[1]
                else:
                    col = nav[1]
                c.px(x, y, col)
    # Specular iridescent ridge highlight & segmented grooves
    c.hline(cx - rx // 2, cx, cy - ry // 2, wht[5])
    for gx in range(cx - rx + 3, cx + rx - 2, 4):
        c.vline(gx, cy - ry // 2 + 1, cy + ry // 2, nav[0])


def make_ant_shl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    sol = R["soil"]
    nav = R["navy"]
    blu = R["blue"]

    c.shadow_under(4, 45, 27, 29, dw[0])

    # Dark hive dirt base scatter
    c.ellipse(24.0, 24.5, 19.5, 4.5, sol[1])

    # Jagged chitinous insect legs sticking out from debris pile
    legs = [
        [(8, 17), (4, 11), (9, 7)],
        [(39, 17), (44, 11), (39, 8)],
        [(18, 12), (14, 5), (20, 4)],
    ]
    for p0, p1, p2 in legs:
        c.line(p0[0], p0[1], p1[0], p1[1], nav[3])
        c.line(p0[0], p0[1] + 1, p1[0], p1[1] + 1, dw[0])
        c.line(p1[0], p1[1], p2[0], p2[1], blu[4])
        c.line(p1[0], p1[1] + 1, p2[0], p2[1] + 1, nav[1])

    # Overlapping broken carapace thorax & abdomen plates
    draw_carapace_plate(c, 15, 18, 9, 6, tilt=-0.25)
    draw_carapace_plate(c, 33, 19, 9, 6, tilt=0.25)
    draw_carapace_plate(c, 24, 16, 10, 7, tilt=0.05)
    draw_carapace_plate(c, 21, 23, 8, 4, tilt=-0.15)

    # Serrated curved giant mandible pincers in front-right
    c.line(29, 24, 38, 22, nav[4])
    c.line(38, 22, 42, 25, blu[5])
    c.px(33, 22, blu[5])
    c.px(36, 21, blu[5])

    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 6. hg-w03-ant-pod — 32x48 (2x3, Class A)
# 산성 점액 분비 포자 주머니
# ---------------------------------------------------------------------------
def make_ant_pod() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    cha = R["cha"]
    sol = R["soil"]
    grn = R["green"]
    fol = R["foliage"]
    wht = R["white"]

    c.shadow_under(5, 27, 43, 45, dw[0])

    # Acid puddle & fleshy root collar at base (x=4..27, y=36..44)
    c.ellipse(16.0, 41.0, 11.5, 3.8, grn[1])
    c.ellipse(16.5, 41.2, 9.5, 2.7, grn[3])
    draw_chitin_tube_segment(c, 15.5, 38.0, 9.5, 4.2, sol, bias=0)

    # Swollen bulbous ribbed organic spore sac (x=5..26, y=10..37)
    draw_chitin_tube_segment(c, 15.5, 25.0, 10.2, 12.0, cha, bias=0)
    # Vertical organic pod ribs & glowing translucent green acid veins pulsing inside
    for rx, col_rib in ((9, cha[5]), (13, cha[6]), (18, cha[4]), (22, cha[2])):
        for yy in range(14, 35):
            if c.get_a(rx, yy) == 255:
                c.px(rx, yy, col_rib)
    for vx in (11, 16, 20):
        for yy in range(17, 33):
            if (yy + vx) % 3 != 0:
                c.px(vx, yy, fol[3])

    # 3/4 Open Puckered Spore Orifice at Top Plane (cx=15.5, cy=10, rx=7.2, ry=3.6)
    c.ellipse(15.5, 10.5, 7.5, 3.6, cha[5])
    c.ellipse(15.5, 10.3, 5.6, 2.4, grn[1])
    c.ellipse(15.5, 10.5, 4.3, 1.7, grn[4])
    c.hline(13, 17, 10, grn[5])
    c.px(14, 9, wht[6])  # popping acid bubble specular

    # Bright Green Acidic Slime Oozing over front lip & dripping down pod!
    ooze_streams = [
        (13, 13, 27),
        (14, 13, 24),
        (17, 13, 31),
        (18, 14, 21),
        (10, 14, 19),
    ]
    for ox, y0, y1 in ooze_streams:
        for yy in range(y0, y1 + 1):
            c.px(ox, yy, grn[4] if yy < (y0 + y1) // 2 else grn[3])
        c.px(ox, y1, grn[5])
        c.px(ox, y0 + 1, grn[5])

    # Floating glowing acid spore motes above mouth
    c.px(11, 5, grn[5])
    c.px(19, 4, grn[4])
    c.px(15, 3, grn[5])

    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 7. hg-w03-ant-ger — 48x32 (3x2, Class C)
# 버려진 헌터 장비·해골 더미
# ---------------------------------------------------------------------------
def make_ant_ger() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    cha = R["cha"]
    sol = R["soil"]
    stl = R["steel"]
    ibu = R["ibushi"]
    mos = R["moss"]
    crm = R["cream"]
    blu = R["blue"]
    gls = R["glass"]

    c.shadow_under(4, 44, 27, 29, dw[0])

    # Sticky dark-amber hive resin bed trapping the gear (x=3..44, y=17..28)
    c.ellipse(23.5, 23.0, 20.0, 5.5, sol[1])
    c.ellipse(23.0, 22.5, 17.5, 4.3, cha[3])

    # 1) Torn Olive Tactical Raid Backpack on left (x=6..18, y=10..23)
    c.polygon([(7, 12), (16, 10), (19, 17), (17, 23), (6, 22)], dw[0])
    c.polygon([(8, 13), (15, 11), (18, 17), (16, 22), (7, 21)], mos[2])
    c.hline(9, 15, 12, mos[4])  # top 3/4 flap highlight
    c.rect(10, 15, 15, 19, mos[1])
    c.px(11, 15, stl[5])        # metal buckle
    c.px(14, 15, stl[5])

    # 2) Cracked Modern Hunter Chestplate & Pauldron in center (x=17..32, y=9..24)
    c.polygon([(19, 10), (29, 10), (32, 16), (29, 24), (18, 23), (17, 16)], stl[1])
    c.polygon([(20, 11), (28, 11), (30, 16), (28, 22), (19, 22), (18, 16)], stl[4])
    c.hline(20, 27, 11, ibu[6])  # 3/4 collar rim highlight
    # Shattered diagonal claw slash across breastplate + flickering dim blue mana core
    c.line(21, 13, 28, 20, dw[0])
    c.line(22, 13, 29, 20, stl[2])
    c.rect(23, 15, 25, 17, blu[3])
    c.px(24, 15, gls[5])

    # 3) Snapped Hunter Sword Blade jutting diagonally at back-right (x=29..39, y=5..16)
    c.line(29, 15, 37, 7, ibu[6])
    c.line(30, 15, 38, 7, stl[4])
    c.line(31, 16, 38, 9, stl[2])
    c.line(27, 13, 32, 18, cha[6])  # crossguard

    # 4) Weathered Pale Skull half-sunk in resin at front-right (x=32..40, y=16..25)
    c.ellipse(36.0, 19.5, 4.0, 3.5, crm[5])
    c.hline(34, 37, 17, crm[6])
    c.rect(34, 22, 38, 24, crm[4])
    # Dark eye sockets & nasal cavity
    c.px(34, 20, dw[0])
    c.px(35, 20, dw[0])
    c.px(38, 20, dw[0])
    c.px(36, 22, dw[1])

    # Sticky amber resin webbing threads stretched over the trapped armor & skull
    c.line(9, 24, 22, 18, cha[5])
    c.line(25, 25, 35, 19, cha[5])
    c.line(16, 25, 29, 21, cha[4])

    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 8. hg-w03-ant-fng — 32x32 (2x2, Class C)
# 지하 굴 발광 균류 군락
# ---------------------------------------------------------------------------
def draw_glow_mushroom(
    c: Canvas,
    stem_x0: int,
    stem_y0: int,
    cap_cx: int,
    cap_cy: int,
    rx: int,
    ry: int,
) -> None:
    """Bioluminescent 3/4 cavern mushroom with glowing gills, spotted dome cap & curved stalk."""
    tel = R["teal"]
    gls = R["glass"]
    grn = R["green"]
    wht = R["white"]

    # Curved pale-green bioluminescent stalk
    c.line(stem_x0, stem_y0, cap_cx, cap_cy + 1, tel[4])
    c.line(stem_x0 + 1, stem_y0, cap_cx + 1, cap_cy + 1, grn[4])
    c.line(stem_x0 + 2, stem_y0, cap_cx + 2, cap_cy + 1, tel[2])

    # Glowing underside gill ring
    c.ellipse(cap_cx + 0.5, cap_cy + 1.2, rx - 0.5, max(1.5, ry * 0.48), grn[4])

    # 3/4 Bioluminescent Cyan-Teal Dome Cap
    for y in range(cap_cy - ry, cap_cy + 2):
        for x in range(cap_cx - rx, cap_cx + rx + 2):
            dx = (x - (cap_cx + 0.5)) / max(1.0, float(rx))
            dy = (y - (cap_cy + 0.5)) / max(1.0, float(ry))
            if dx * dx + dy * dy <= 1.0:
                if dx + dy < -0.45:
                    col = tel[5]
                elif dx + dy < 0.15:
                    col = tel[3]
                else:
                    col = tel[1]
                c.px(x, y, col)

    # Luminous spore spots across 3/4 cap dome
    c.px(cap_cx - rx // 2, cap_cy - ry // 2, wht[6])
    c.px(cap_cx + 1, cap_cy - ry + 2, gls[6])
    if rx >= 5:
        c.px(cap_cx + rx // 2, cap_cy - 1, tel[5])
        c.px(cap_cx - 1, cap_cy - 1, wht[6])


def make_ant_fng() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    sol = R["soil"]
    mos = R["moss"]
    tel = R["teal"]
    grn = R["green"]

    c.shadow_under(5, 27, 27, 29, dw[0])

    # Damp mossy hive soil mound (x=5..26, y=23..28)
    c.ellipse(15.5, 25.5, 10.5, 3.0, sol[1])
    c.ellipse(15.5, 25.0, 8.8, 2.2, mos[2])

    # Back-left medium mushroom
    draw_glow_mushroom(c, 11, 24, 9, 13, 5, 4)
    # Tall central hero mushroom
    draw_glow_mushroom(c, 15, 25, 16, 8, 7, 5)
    # Right leaning medium mushroom
    draw_glow_mushroom(c, 19, 25, 23, 15, 5, 4)
    # Tiny front sprout mushroom
    draw_glow_mushroom(c, 13, 26, 13, 20, 3, 2)

    # Floating bioluminescent spore motes
    for sx, sy, scol in ((5, 8, tel[5]), (25, 7, grn[5]), (11, 3, tel[5]), (27, 19, tel[4])):
        c.px(sx, sy, scol)

    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 9. hg-w03-ant-pil — 32x64 (2x4, Class A)
# 유기체 수지 지지 기둥
# ---------------------------------------------------------------------------
def make_ant_pil() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    dw = R["darkwood"]
    cha = R["cha"]
    sol = R["soil"]
    org = R["orange"]

    c.shadow_under(4, 28, 59, 62, dw[0])

    # Flared root-buttress base anchoring into cave floor (y=49..60)
    draw_chitin_tube_segment(c, 15.5, 56.0, 12.0, 4.5, sol, bias=0)
    draw_chitin_tube_segment(c, 15.5, 52.0, 9.5, 4.0, cha, bias=0)

    # Twisted double-helix organic resin tendon shaft (y=10..51)
    for y in range(50, 10, -2):
        wave = 2.0 * math.sin(y * 0.22)
        rx = 5.6 + 0.8 * math.cos(y * 0.16)
        draw_chitin_tube_segment(c, 15.5 + wave * 0.45, y, rx, 2.6, cha, bias=1 if wave < 0 else 0)
        # Counter-twisting amber tendon strand
        tx = int(round(15.5 - wave * 1.1))
        c.px(tx, y, cha[6])
        c.px(tx + 1, y, org[4] if y % 4 == 0 else cha[5])

    # Small dark breathing pores along organic shaft
    for px_h, py_h in ((15, 22), (17, 33), (14, 43)):
        c.rect(px_h, py_h, px_h + 1, py_h + 2, dw[0])
        c.px(px_h, py_h + 3, org[4])

    # Flared ceiling attachment crown + Visible 3/4 Top Cross-Section Plane (y=2..12)
    draw_chitin_tube_segment(c, 15.5, 9.5, 9.5, 3.8, cha, bias=1)
    c.ellipse(15.5, 5.5, 11.5, 3.6, sol[3])
    c.ellipse(15.5, 5.2, 9.8, 2.6, cha[5])
    c.ellipse(15.5, 5.2, 5.5, 1.5, cha[6])
    c.hline(10, 20, 4, cha[7])

    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 10. hg-w03-ant-slm — 48x32 (3x2, Class D, decal=True)
# 끈적한 군락 점액 바닥 (Walkable flat decal)
# ---------------------------------------------------------------------------
def make_ant_slm() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    cha = R["cha"]
    tel = R["teal"]
    grn = R["green"]

    # Flat multi-lobed sticky resin puddle silhouette (no standing height, walkable floor decal)
    lobes = [
        (23.0, 16.0, 15.0, 7.5),
        (11.5, 14.5, 7.5, 5.0),
        (36.0, 17.5, 8.0, 5.2),
        (18.0, 22.0, 8.5, 4.2),
        (30.0, 10.5, 7.5, 4.0),
        (6.5, 19.0, 3.2, 2.0),
        (42.0, 12.0, 2.8, 1.8),
    ]
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx, cy, rx, ry, dw[1])
    for cx, cy, rx, ry in lobes[:5]:
        c.ellipse(cx, cy, rx - 1.4, ry - 1.1, cha[2])
    for cx, cy, rx, ry in lobes[:3]:
        c.ellipse(cx - 0.5, cy - 0.4, rx - 3.2, ry - 2.3, cha[3])

    # Viscous green-teal acid-slime swirls suspended inside the dark resin trail
    c.ellipse(21.0, 15.5, 8.0, 3.4, tel[1])
    c.ellipse(20.5, 15.2, 5.5, 2.1, grn[2])
    c.ellipse(34.5, 17.5, 4.2, 2.0, tel[1])
    c.ellipse(34.2, 17.3, 2.5, 1.1, grn[3])

    # Crisp wet specular shine streaks on top-left of flat slime pools
    c.hline(16, 21, 13, tel[5])
    c.hline(9, 13, 11, cha[6])
    c.hline(27, 31, 8, cha[5])
    c.hline(33, 36, 16, grn[4])
    c.px(15, 21, cha[5])

    return c


# ---------------------------------------------------------------------------
# Batch registry, strict verifier & 5x2 4x QA preview sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("hg-w03-ant-mnd", 4, 4, "Class A", make_ant_mnd),
    ("hg-w03-ant-egg", 3, 2, "Class C", make_ant_egg),
    ("hg-w03-ant-web", 4, 3, "Class A", make_ant_web),
    ("hg-w03-ant-arc", 4, 3, "Class A", make_ant_arc),
    ("hg-w03-ant-shl", 3, 2, "Class C", make_ant_shl),
    ("hg-w03-ant-pod", 2, 3, "Class A", make_ant_pod),
    ("hg-w03-ant-ger", 3, 2, "Class C", make_ant_ger),
    ("hg-w03-ant-fng", 2, 2, "Class C", make_ant_fng),
    ("hg-w03-ant-pil", 2, 4, "Class A", make_ant_pil),
    ("hg-w03-ant-slm", 3, 2, "Class D (Decal)", make_ant_slm),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha values {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 316, 336
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "HG03 Dungeon Rift Dimensions - Batch hg03_b05 Giant Ant-Hive Chitin Nest (4x QA + 1x | hunter-gate.json)",
        fill=(228, 236, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 34, 46, 255),
            outline=(56, 68, 88, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (264 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 49, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 58, 75, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 74, 96, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 74, 96, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(82, 96, 120, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(40, 47, 62, 255),
            outline=(86, 100, 126, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("hg-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(235, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(150, 166, 190, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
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
