#!/usr/bin/env python3
"""OGv2 Murim W06 — Bamboo Forest, Cliff Pines, Peach Blossoms & Scholar Rocks.

Generates 6 strict 3/4 top-down pixel-art sprites into tiledata/murim-ogv2-bundle/pieces/
locked 100% to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, pure_black=0).
"""
from __future__ import annotations

import json
import math
import sys
import shutil
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "murim-ogv2-bundle" / "pieces"


def _load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


RAMPS = _load_ramps()


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    arr = RAMPS[ramp]
    return arr[max(0, min(len(arr) - 1, idx))]


TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.im.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = TRANSPARENT

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y][3]
        return 0

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]
    ) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.set(x, y, col)

    def cluster2x2(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x, y, x + 1, y + 1, col)

    def cluster3x2(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x, y, x + 2, y + 1, col)


def _draw_sword_leaf(
    cv: Canvas,
    ox: int,
    oy: int,
    dx: float,
    dy: float,
    length: int,
    c_tip: tuple[int, int, int, int],
    c_mid: tuple[int, int, int, int],
    c_base: tuple[int, int, int, int],
) -> None:
    """Draws a graceful tapering sword-shaped bamboo leaf blade (2px belly, 1px sharp tip)."""
    for step in range(length):
        t = step / max(1, length - 1)
        px = int(round(ox + dx * step))
        py = int(round(oy + dy * step + (t * t) * 1.4))
        col = c_base if t < 0.28 else (c_mid if t < 0.75 else c_tip)
        cv.set(px, py, col)
        if 0.18 <= t <= 0.68:
            if abs(dx) >= abs(dy):
                cv.set(px, py + 1, c_base if t < 0.45 else c_mid)
            else:
                cv.set(px + (1 if dx >= 0 else -1), py, c_base if t < 0.45 else c_mid)


def _draw_bamboo_spray(
    cv: Canvas,
    cx: int,
    cy: int,
    side: int,
    tier_light: int,
) -> None:
    """Draws a classic Chinese-ink '개(介)/개(个)' radiating bamboo leaf fan cluster."""
    if tier_light == 0:
        c_dark = C("foliage", 0)
        c_mid = C("foliage", 1)
        c_lit = C("green", 2)
        c_hi = C("foliage", 3)
    elif tier_light == 1:
        c_dark = C("foliage", 1)
        c_mid = C("green", 2)
        c_lit = C("foliage", 4)
        c_hi = C("foliage", 5)
    else:
        c_dark = C("foliage", 2)
        c_mid = C("foliage", 4)
        c_lit = C("foliage", 5)
        c_hi = C("foliage", 6)

    s = 1 if side >= 0 else -1
    _draw_sword_leaf(cv, cx, cy + 1, 0.45 * s, 0.85, 7, c_mid, c_dark, c_dark)
    _draw_sword_leaf(cv, cx - s, cy + 1, -0.55 * s, 0.78, 6, c_mid, c_dark, c_dark)
    _draw_sword_leaf(cv, cx, cy, 0.95 * s, 0.28, 8, c_lit, c_mid, c_dark)
    _draw_sword_leaf(cv, cx, cy, 0.78 * s, 0.62, 8, c_lit, c_lit, c_mid)
    _draw_sword_leaf(cv, cx, cy - 1, 0.85 * s, -0.22, 7, c_hi, c_lit, c_mid)
    _draw_sword_leaf(cv, cx - s, cy - 1, -0.72 * s, 0.22, 6, c_hi, c_lit, c_mid)
    cv.cluster2x2(cx - (0 if s > 0 else 1), cy, c_lit if tier_light > 0 else c_mid)


# ---------------------------------------------------------------------------
# 1. mu-nat-bamboo-grove.png (48x64, 3x4)
# ---------------------------------------------------------------------------
def build_bamboo_grove() -> Image.Image:
    cv = Canvas(48, 64)

    # 1) Ground contact shadow (3/4 elliptical opaque dark shadow)
    cv.ellipse_fill(24.0, 58.2, 16.5, 4.2, C("asphalt", 0))
    cv.ellipse_fill(24.0, 57.5, 14.2, 3.4, C("ink", 0))

    # 2) Mossy earth mound & weathered garden stones at base (y=50..59)
    cv.ellipse_fill(24.0, 55.8, 13.5, 3.6, C("soil", 1))
    cv.ellipse_fill(23.5, 55.0, 12.0, 3.0, C("earth", 0))
    cv.ellipse_fill(22.5, 54.4, 10.0, 2.4, C("earth", 2))

    # Left root rock (x=9..17, y=52..58)
    cv.ellipse_fill(13.0, 55.5, 4.2, 2.5, C("stone", 1))
    cv.ellipse_fill(12.8, 54.8, 3.6, 2.0, C("stone", 3))
    cv.hline(10, 14, 53, C("stone", 5))
    cv.hline(11, 13, 52, C("stone", 6))
    cv.hline(10, 16, 57, C("ink", 0))

    # Right low stone (x=31..39, y=53..59)
    cv.ellipse_fill(35.0, 56.2, 4.0, 2.3, C("kawara", 1))
    cv.ellipse_fill(34.6, 55.5, 3.3, 1.8, C("stone", 3))
    cv.hline(32, 36, 54, C("stone", 5))
    cv.hline(32, 38, 58, C("ink", 0))

    # Moss cushions across earth & stones
    for mx, my, mr in [
        (14, 54, 4), (18, 56, 3), (22, 57, 4), (26, 56, 3), (30, 55, 4),
        (16, 53, 5), (21, 54, 5), (28, 54, 4),
    ]:
        cv.cluster3x2(mx, my, C("moss", mr))
    cv.cluster2x2(15, 53, C("moss", 5))
    cv.cluster2x2(22, 56, C("foliage", 4))

    # Bamboo shoots (죽순) sprouting at left (x=14..15) and right (x=32..33)
    for sx, sy in [(15, 51), (32, 52)]:
        cv.vline(sx, sy, sy + 4, C("straw", 3))
        cv.vline(sx + 1, sy + 1, sy + 4, C("soil", 2))
        cv.set(sx, sy, C("foliage", 5))
        cv.set(sx, sy + 2, C("straw", 5))
        cv.set(sx + 1, sy + 3, C("straw", 1))

    # 3) Back-layer deep canopy shadow sprays (behind stalks, bridging upper interior airily)
    for bx, by, side in [
        (14, 15, -1), (33, 16, 1), (21, 11, -1), (26, 15, 1), (19, 17, -1),
        (12, 26, -1), (35, 27, 1), (20, 23, -1), (28, 25, 1),
        (14, 36, -1), (33, 37, 1),
    ]:
        _draw_bamboo_spray(cv, bx, by, side, 0)

    def draw_culm(
        x_base: float,
        y_base: int,
        y_top: int,
        lean: float,
        curve: float,
        width: int,
        style: str,
        node_step: int = 7,
    ) -> list[tuple[int, int]]:
        nodes: list[tuple[int, int]] = []
        span = max(1, y_base - y_top)
        for y in range(y_base, y_top - 1, -1):
            t = (y_base - y) / span
            cx = int(round(x_base + lean * t + curve * math.sin(t * math.pi)))
            w = width if t < 0.72 else max(2, width - 1)
            if style == "back":
                c_l, c_m, c_r = C("midori", 4), C("midori", 2), C("midori", 0)
                c_node_hi, c_node_sh = C("midori", 6), C("ink", 0)
            elif style == "jade":
                c_l, c_m, c_r = C("foliage", 5), C("green", 3), C("green", 0)
                c_node_hi, c_node_sh = C("straw", 5), C("foliage", 0)
            else:
                c_l, c_m, c_r = C("green", 5), C("foliage", 4), C("foliage", 1)
                c_node_hi, c_node_sh = C("foliage", 6), C("green", 0)

            if w == 4:
                cv.set(cx - 1, y, c_l)
                cv.set(cx, y, c_l if (y % node_step) in (1, 2) else c_m)
                cv.set(cx + 1, y, c_m)
                cv.set(cx + 2, y, c_r)
            elif w == 3:
                cv.set(cx - 1, y, c_l)
                cv.set(cx, y, c_m)
                cv.set(cx + 1, y, c_r)
            else:
                cv.set(cx, y, c_l)
                cv.set(cx + 1, y, c_r)

            if y < y_base - 2 and y > y_top + 2 and (y - y_top) % node_step == 0:
                x0 = cx - 1 if w >= 3 else cx
                x1 = cx + (2 if w == 4 else 1)
                cv.hline(x0, x1, y, c_node_hi)
                cv.set(x1, y, c_m)
                cv.hline(x0, x1, y + 1, c_node_sh)
                nodes.append((cx, y))
        return nodes

    # 4) 5 Slender Segmented Bamboo Stalks (back-to-front painter's order)
    n1 = draw_culm(18.0, 54, 12, -5.0, -1.2, 3, "back", 7)
    n2 = draw_culm(29.0, 54, 14, 5.0, 1.2, 3, "back", 7)
    n3 = draw_culm(23.5, 55, 6, -0.8, -0.8, 4, "jade", 7)
    n4 = draw_culm(20.0, 56, 18, -3.2, -0.6, 3, "front", 6)
    n5 = draw_culm(26.5, 56, 20, 3.5, 0.8, 3, "jade", 6)

    for nx, ny in n1[:3] + n3[:4] + n4[:2]:
        cv.line(nx - 1, ny, nx - 5, ny - 3, C("foliage", 3))
    for nx, ny in n2[:3] + n5[:3]:
        cv.line(nx + 1, ny, nx + 5, ny - 3, C("green", 3))

    for rx, ry in [(18, 54), (20, 56), (24, 55), (27, 56), (29, 54)]:
        cv.hline(rx - 1, rx + 1, ry, C("straw", 2))
        cv.set(rx - 1, ry - 1, C("straw", 4))
        cv.hline(rx - 1, rx + 1, ry + 1, C("darkwood", 1))

    # 5) Mid & Sunlit Crown Sword-Shaped Leaf Sprays
    _draw_bamboo_spray(cv, 11, 37, -1, 1)
    _draw_bamboo_spray(cv, 36, 38, 1, 1)
    _draw_bamboo_spray(cv, 15, 41, -1, 2)
    _draw_bamboo_spray(cv, 33, 42, 1, 1)

    _draw_bamboo_spray(cv, 9, 26, -1, 2)
    _draw_bamboo_spray(cv, 15, 23, -1, 2)
    _draw_bamboo_spray(cv, 38, 27, 1, 1)
    _draw_bamboo_spray(cv, 32, 24, 1, 2)
    _draw_bamboo_spray(cv, 23, 27, 1, 1)

    _draw_bamboo_spray(cv, 11, 15, -1, 2)
    _draw_bamboo_spray(cv, 17, 13, -1, 2)
    _draw_bamboo_spray(cv, 35, 16, 1, 2)
    _draw_bamboo_spray(cv, 29, 14, 1, 1)

    _draw_bamboo_spray(cv, 20, 6, -1, 2)
    _draw_bamboo_spray(cv, 26, 7, 1, 2)
    _draw_bamboo_spray(cv, 23, 4, -1, 2)
    _draw_sword_leaf(cv, 22, 3, -0.85, -0.15, 6, C("foliage", 6), C("foliage", 6), C("foliage", 5))
    _draw_sword_leaf(cv, 18, 5, -0.92, 0.18, 7, C("foliage", 6), C("foliage", 5), C("foliage", 4))
    _draw_sword_leaf(cv, 10, 13, -0.90, 0.15, 6, C("foliage", 6), C("foliage", 5), C("foliage", 4))

    return cv.im


# ---------------------------------------------------------------------------
# 2. mu-nat-cliff-pine.png (48x64, 3x4)
# ---------------------------------------------------------------------------
def _draw_pine_cloud_pad(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    sun_bias: int = 0,
) -> None:
    """Draws a classic Chinese-ink cloud-tiered pine needle pad (운편) with 3/4 fullness."""
    # 1) Billowed multi-dome top + flat-bottomed underside shadow
    for y in range(cy - ry - 1, cy + 4):
        for x in range(cx - rx - 1, cx + rx + 2):
            nx = (x - cx) / max(1.0, float(rx))
            if y <= cy + 1:
                ny = (y - (cy + 1)) / max(1.0, float(ry + 1.2))
                lobe = 0.11 * math.cos(nx * math.pi * 3.0)
                if nx * nx + (ny + lobe) ** 2 <= 1.02:
                    cv.set(x, y, C("foliage", 0))
            else:
                ny_bot = (y - (cy + 1)) / 2.2
                if abs(nx) <= 0.96 and ny_bot <= 1.0 and nx * nx * 0.65 + ny_bot * ny_bot <= 1.0:
                    cv.set(x, y, C("ink", 0) if y >= cy + 2 else C("teal", 0))

    # 2) Rich layered mid-tones (foliage / midori / teal) so sun tufts blend organically
    cv.ellipse_fill(cx, cy, rx - 1.0, ry - 0.5, C("midori", 1))
    cv.ellipse_fill(cx - 0.6, cy - 0.5, rx - 1.8, ry - 1.0, C("foliage", 1))
    cv.ellipse_fill(cx - 1.2, cy - 1.0, rx - 2.6, ry - 1.5, C("midori", 2))

    # 3) Radiating pine-needle fan clusters (2-4px painterly tufts)
    n_lobes = max(3, rx // 3)
    for i in range(n_lobes):
        frac = (i / max(1, n_lobes - 1)) * 2.0 - 1.0
        lx = int(round(cx + frac * (rx - 2.5)))
        ly = int(round(cy - (1.0 - frac * frac * 0.52) * (ry * 0.45)))

        c_mid = C("foliage", 2) if frac <= 0.25 else C("teal", 1)
        c_lit = C("foliage", 3) if frac <= 0.35 else C("midori", 3)
        c_hi = C("foliage", 5) if frac <= -0.05 + sun_bias * 0.25 else C("foliage", 4)

        cv.ellipse_fill(lx, ly, 3.2, 2.1, c_mid)
        cv.cluster3x2(lx - 1, ly - 1, c_lit)
        for dx, dy in [(-2, -1), (0, -2), (2, -1)]:
            cv.set(lx + dx, ly + dy, c_lit)
        if frac <= 0.35 + sun_bias * 0.2:
            cv.cluster2x2(lx - 2, ly - 2, c_hi)
            cv.set(lx, ly - 2, C("midori", 4))
            if frac <= -0.15 and sun_bias >= 0:
                cv.set(lx - 1, ly - 2, C("foliage", 5))
                cv.set(lx - 2, ly - 1, C("teal", 4))

    # Crisp flat shadowed bottom ledge of the cloud tier
    for x in range(cx - rx + 1, cx + rx):
        if cv.get_a(x, cy + 2) > 0:
            cv.set(x, cy + 2, C("foliage", 0) if (x % 4) != 0 else C("ink", 0))


def build_cliff_pine() -> Image.Image:
    cv = Canvas(48, 64)

    # 1) Ground contact shadow (x=5..38, y=55..62)
    cv.ellipse_fill(21.0, 58.5, 15.5, 3.8, C("asphalt", 0))
    cv.ellipse_fill(20.0, 58.0, 13.0, 3.0, C("ink", 0))

    # 2) Sculpted Craggy Cliff-Root Rock at base (asymmetric stepped mountain boulder, y=46..59)
    crag_spans = {
        46: (12, 17),
        47: (10, 20),
        48: (9, 26),
        49: (8, 29),
        50: (8, 30),
        51: (7, 31),
        52: (7, 31),
        53: (7, 32),
        54: (8, 32),
        55: (8, 31),
        56: (9, 31),
        57: (9, 30),
        58: (10, 29),
    }
    for y, (x0, x1) in crag_spans.items():
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 58 or (y == 46) or (y == 48 and x > 21):
                cv.set(x, y, C("ink", 0) if (x == x1 or y == 58) else C("stone", 1))
            elif y <= 48 and x < 20:
                cv.set(x, y, C("stone", 6) if x < 16 else C("stone", 5))
            elif y <= 50 and x >= 20:
                cv.set(x, y, C("stone", 5) if x < 26 else C("kawara", 5))
            elif x < 15:
                cv.set(x, y, C("stone", 4))
            elif x < 23:
                cv.set(x, y, C("stone", 3) if (x + y) % 5 != 0 else C("kawara", 3))
            else:
                cv.set(x, y, C("kawara", 2) if x < 28 else C("kawara", 1))

    # Chiseled vertical crag fissures & moss cushions
    cv.line(15, 49, 14, 57, C("stone", 1))
    cv.line(24, 50, 25, 57, C("kawara", 1))
    cv.cluster3x2(10, 47, C("moss", 4))
    cv.set(11, 47, C("moss", 5))
    cv.cluster3x2(23, 49, C("moss", 3))
    cv.set(24, 49, C("moss", 5))
    cv.cluster3x2(17, 56, C("moss", 2))

    # 3) Back needle pads (behind upper branches for true 3/4 depth)
    _draw_pine_cloud_pad(cv, 12, 28, 7, 3, sun_bias=0)
    _draw_pine_cloud_pad(cv, 33, 21, 10, 4, sun_bias=-1)

    # 4) Twisted Windswept Trunk & Dragon-Scale Bark (`darkwood`/`wood`)
    def draw_bark_segment(pts: list[tuple[float, float, float]]) -> None:
        steps = 48
        for i in range(steps + 1):
            u = i / steps * (len(pts) - 1)
            idx = min(len(pts) - 2, int(math.floor(u)))
            f = u - idx
            x0, y0, r0 = pts[idx]
            x1, y1, r1 = pts[idx + 1]
            cx = x0 + (x1 - x0) * f
            cy = y0 + (y1 - y0) * f
            rad = r0 + (r1 - r0) * f
            ix0 = int(math.floor(cx - rad))
            ix1 = int(math.ceil(cx + rad))
            iy0 = int(math.floor(cy - rad * 0.85))
            iy1 = int(math.ceil(cy + rad * 0.85))
            for y in range(iy0, iy1 + 1):
                for x in range(ix0, ix1 + 1):
                    dx = (x - cx) / max(0.8, rad)
                    dy = (y - cy) / max(0.8, rad * 0.85)
                    d2 = dx * dx + dy * dy
                    if d2 <= 1.0:
                        scale_pit = ((x // 2 + y // 2) % 3 == 0) and (abs(dx) < 0.65)
                        if d2 >= 0.74 and (dx > 0.2 or dy > 0.25):
                            col = C("darkwood", 0)
                        elif dx < -0.30 and dy < 0.18:
                            col = C("wood", 5) if not scale_pit else C("wood", 3)
                        elif dx < 0.20 and dy < 0.28:
                            col = C("wood", 4) if not scale_pit else C("darkwood", 2)
                        elif scale_pit:
                            col = C("darkwood", 1)
                        else:
                            col = C("darkwood", 4) if dx < 0.45 else C("darkwood", 2)
                        cv.set(x, y, col)

    # Gnarled surface roots gripping over cliff rock
    draw_bark_segment([(18.5, 47.5, 2.6), (14.5, 51.5, 1.8), (11.5, 55.5, 1.1)])
    draw_bark_segment([(20.5, 48.0, 2.5), (24.5, 52.0, 1.7), (28.0, 55.5, 1.1)])
    draw_bark_segment([(19.5, 49.0, 2.0), (19.0, 54.5, 1.3)])

    # Dramatic S-curve main trunk rising solidly into high crown!
    draw_bark_segment([
        (19.5, 48.0, 3.5),
        (14.5, 42.0, 3.2),
        (13.0, 35.5, 2.9),
        (18.5, 28.5, 2.6),
        (24.5, 21.5, 2.3),
        (23.0, 11.5, 1.9),
    ])
    # Fork into crown pad
    draw_bark_segment([(23.5, 15.0, 1.7), (19.5, 11.0, 1.3)])
    draw_bark_segment([(24.0, 15.0, 1.7), (27.5, 11.0, 1.3)])

    # Welcoming-pine (영객송) sweeping right horizontal bough
    draw_bark_segment([
        (18.0, 31.0, 2.2),
        (26.0, 32.5, 1.9),
        (34.5, 33.5, 1.5),
        (39.0, 32.5, 1.1),
    ])

    # Upper-left bough supporting Tier 2
    draw_bark_segment([
        (17.5, 28.0, 1.9),
        (12.5, 22.0, 1.5),
        (10.0, 18.5, 1.2),
    ])

    # Bleached deadwood 'jin' stub on outer left bend
    cv.line(11, 36, 8, 34, C("cream", 4))
    cv.set(8, 33, C("cream", 5))
    cv.set(10, 36, C("wood", 5))

    # 5) Foreground Cloud-Like Pine Needle Tiers (운편)
    _draw_pine_cloud_pad(cv, 35, 33, 10, 4, sun_bias=-1)
    _draw_pine_cloud_pad(cv, 12, 18, 9, 4, sun_bias=1)
    _draw_pine_cloud_pad(cv, 23, 9, 12, 5, sun_bias=1)

    return cv.im


# ---------------------------------------------------------------------------
# 3. mu-nat-peach-tree.png (48x64, 3x4)
# ---------------------------------------------------------------------------
def _draw_blossom_dome(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    brightness: int,
) -> None:
    """Draws a voluminous 3D puff of peach blossoms with 2-4px painterly petal clusters."""
    for y in range(cy - ry - 1, cy + ry + 2):
        for x in range(cx - rx - 1, cx + rx + 2):
            nx = (x - cx) / max(1.0, float(rx))
            ny = (y - cy) / max(1.0, float(ry))
            ang = math.atan2(ny, nx)
            scallop = 0.09 * math.cos(ang * 7.0)
            d2 = nx * nx + ny * ny
            if d2 <= (1.0 + scallop) ** 2:
                illum = -0.52 * nx - 0.65 * ny + (0.12 * brightness)
                if d2 > 0.80 and (nx > 0.25 or ny > 0.35):
                    col = C("pink", 0)
                elif illum < -0.28:
                    col = C("pink", 1)
                elif illum < 0.02:
                    col = C("pink", 2)
                elif illum < 0.30:
                    col = C("pink", 3)
                elif illum < 0.56:
                    col = C("pink", 4)
                else:
                    col = C("pink", 5)
                cv.set(x, y, col)

    # Painterly 2-4px blossom rosette clusters
    rosettes = [
        (-rx // 2, -ry // 2, 2),
        (-rx // 5, -ry // 3, 2),
        (rx // 4, -ry // 2, 1),
        (-rx // 2, ry // 6, 1),
        (0, 0, 1),
        (rx // 3, ry // 5, 0),
        (-rx // 5, ry // 2, 0),
    ]
    for dx, dy, tier in rosettes:
        px, py = cx + dx, cy + dy
        if tier + brightness >= 3:
            cv.cluster3x2(px, py, C("pink", 5))
            cv.cluster2x2(px, py, C("white", 5))
            cv.set(px + 1, py + 1, C("pink", 4))
        elif tier + brightness == 2:
            cv.cluster3x2(px, py, C("pink", 4))
            cv.cluster2x2(px, py, C("pink", 5))
        else:
            cv.cluster2x2(px, py, C("pink", 3))
            cv.set(px + 1, py + 1, C("pink", 2))

    # Paired 2px crimson peach-bud accents (never isolated 1px noise!)
    for bx, by in [
        (cx - rx + 3, cy + 1),
        (cx + rx - 4, cy + 2),
    ]:
        if cv.get_a(bx, by) > 0 and cv.get_a(bx + 1, by) > 0:
            cv.set(bx, by, C("red", 3))
            cv.set(bx + 1, by, C("pink", 2))


def build_peach_tree() -> Image.Image:
    cv = Canvas(48, 64)

    # 1) Ground shadow & mossy root mound (y=52..62)
    cv.ellipse_fill(24.0, 57.6, 16.8, 4.3, C("asphalt", 0))
    cv.ellipse_fill(24.0, 57.0, 13.8, 3.3, C("ink", 0))
    cv.ellipse_fill(23.5, 55.6, 8.8, 2.4, C("soil", 1))
    cv.ellipse_fill(23.0, 55.2, 7.0, 1.8, C("moss", 2))
    cv.cluster2x2(18, 55, C("moss", 4))
    cv.cluster2x2(27, 55, C("moss", 3))

    # Scattered fallen peach petals on ground shadow & root grass!
    fallen_petals = [
        (9, 57, C("pink", 4)), (10, 57, C("pink", 5)),
        (13, 59, C("pink", 5)), (14, 59, C("red", 3)),
        (16, 56, C("pink", 4)),
        (19, 60, C("white", 5)), (20, 60, C("pink", 4)),
        (25, 59, C("pink", 5)), (26, 59, C("pink", 3)),
        (30, 58, C("pink", 4)), (31, 58, C("white", 5)),
        (34, 56, C("pink", 5)), (35, 57, C("red", 3)),
        (37, 58, C("pink", 4)), (38, 58, C("pink", 5)),
        (12, 55, C("pink", 3)), (29, 54, C("pink", 4)),
    ]
    for px, py, pcol in fallen_petals:
        cv.set(px, py, pcol)

    # 2) Back blossom domes (behind gnarled crotch forks for rich depth)
    _draw_blossom_dome(cv, 12, 26, 9, 7, brightness=0)
    _draw_blossom_dome(cv, 36, 27, 9, 7, brightness=0)
    _draw_blossom_dome(cv, 24, 14, 11, 8, brightness=1)

    # 3) Gnarled Winding Wuxia Peach Trunk & Spreading Forks (`wood`/`darkwood`)
    def draw_peach_limb(pts: list[tuple[float, float, float]]) -> None:
        steps = 36
        for i in range(steps + 1):
            u = i / steps * (len(pts) - 1)
            idx = min(len(pts) - 2, int(math.floor(u)))
            f = u - idx
            x0, y0, r0 = pts[idx]
            x1, y1, r1 = pts[idx + 1]
            cx = x0 + (x1 - x0) * f
            cy = y0 + (y1 - y0) * f
            rad = r0 + (r1 - r0) * f
            for y in range(int(cy - rad), int(cy + rad) + 1):
                for x in range(int(cx - rad), int(cx + rad) + 1):
                    dx = (x - cx) / max(0.8, rad)
                    dy = (y - cy) / max(0.8, rad)
                    d2 = dx * dx + dy * dy
                    if d2 <= 1.0:
                        knot = ((x + y * 2) % 7 == 0) and abs(dx) < 0.5
                        if d2 >= 0.72 and (dx > 0.25 or dy > 0.35):
                            col = C("darkwood", 0)
                        elif dx < -0.28:
                            col = C("wood", 5) if not knot else C("wood", 3)
                        elif dx < 0.22:
                            col = C("wood", 3) if not knot else C("darkwood", 2)
                        else:
                            col = C("darkwood", 2) if dx < 0.6 else C("darkwood", 1)
                        cv.set(x, y, col)

    # Flaring gnarled roots
    draw_peach_limb([(21.5, 51.0, 2.3), (17.0, 55.8, 1.3)])
    draw_peach_limb([(24.5, 51.0, 2.3), (29.5, 55.8, 1.3)])
    draw_peach_limb([(23.0, 52.0, 1.8), (22.5, 56.2, 1.2)])

    # Expressive curved trunk leaning left then sweeping up into a wide V-crotch!
    draw_peach_limb([
        (23.0, 53.0, 3.3),
        (20.5, 46.5, 2.9),
        (21.5, 40.0, 2.6),
        (23.5, 35.0, 2.4),
    ])
    # Wide gnarled left & right boughs visible in lower canopy gap
    draw_peach_limb([(22.5, 37.0, 2.2), (16.5, 32.5, 1.8), (12.0, 27.0, 1.3)])
    draw_peach_limb([(24.0, 36.5, 2.1), (30.5, 32.5, 1.7), (35.5, 27.5, 1.3)])
    draw_peach_limb([(23.0, 35.0, 1.8), (22.5, 26.0, 1.3)])

    # 4) Lush Billowing Blossom Canopies (framing the gnarled V-crotch!)
    _draw_blossom_dome(cv, 11, 20, 9, 7, brightness=1)
    _draw_blossom_dome(cv, 36, 21, 9, 7, brightness=0)
    _draw_blossom_dome(cv, 15, 30, 7, 5, brightness=1)
    _draw_blossom_dome(cv, 32, 30, 7, 5, brightness=0)
    _draw_blossom_dome(cv, 23, 12, 11, 8, brightness=2)
    _draw_blossom_dome(cv, 23, 22, 9, 6, brightness=2)

    # Subtle fresh spring leaf peeps at outer edges
    for lx, ly in [(5, 24), (14, 34), (34, 34), (42, 24), (15, 6)]:
        cv.set(lx, ly, C("foliage", 5))
        cv.set(lx + 1, ly, C("foliage", 3))

    return cv.im


# ---------------------------------------------------------------------------
# 4. mu-nat-taihu-rock.png (32x48, 2x3)
# ---------------------------------------------------------------------------
def build_taihu_rock() -> Image.Image:
    cv = Canvas(32, 48)

    # 1) Ground shadow & sculpted garden rock base (y=38..46)
    cv.ellipse_fill(16.0, 43.2, 11.4, 3.0, C("asphalt", 0))
    cv.ellipse_fill(16.0, 42.6, 9.6, 2.3, C("ink", 0))

    # Low carved stone garden base boulder (x=6..25, y=38..43)
    for y in range(38, 44):
        x0 = 7 if y in (38, 43) else 6
        x1 = 24 if y in (38, 43) else 25
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 43:
                cv.set(x, y, C("ink", 0))
            elif y <= 39:
                cv.set(x, y, C("stone", 5) if x < 18 else C("kawara", 5))
            elif x < 15:
                cv.set(x, y, C("stone", 3))
            else:
                cv.set(x, y, C("kawara", 2))

    # 2) Dramatic Asymmetric Craggy Taihu Scholar's Rock Silhouette (수·투·누·주)
    # Overhanging upper-left cloud peak + jutting right lobe + narrow eroded waist!
    row_spans: dict[int, tuple[int, int]] = {
        3: (11, 16),
        4: (9, 19),
        5: (7, 21),
        6: (6, 23),
        7: (5, 25),
        8: (5, 26),
        9: (4, 27),
        10: (4, 27),
        11: (4, 28),
        12: (5, 28),
        13: (5, 27),
        14: (6, 27),
        15: (7, 28),
        16: (6, 28),
        17: (5, 27),
        18: (5, 27),
        19: (5, 26),
        20: (6, 25),
        21: (8, 24),
        22: (8, 24),
        23: (7, 25),
        24: (6, 26),
        25: (6, 26),
        26: (6, 25),
        27: (7, 25),
        28: (7, 24),
        29: (8, 23),
        30: (9, 22),
        31: (10, 21),
        32: (10, 21),
        33: (10, 20),
        34: (9, 21),
        35: (9, 22),
        36: (8, 22),
        37: (8, 23),
        38: (8, 23),
    }

    for y, (x0, x1) in row_spans.items():
        w = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            rel_x = (x - x0) / w
            # Crisp closed outline all around including top crest y=3!
            if y == 3 or x == x0:
                col = C("stone", 2) if y < 22 else C("ink", 0)
            elif x == x1:
                col = C("ink", 0)
            elif y <= 5:
                col = C("white", 5) if rel_x < 0.55 else C("stone", 6)
            elif y <= 8 and rel_x < 0.62:
                col = C("stone", 6) if rel_x < 0.35 else C("stone", 5)
            elif rel_x < 0.30:
                col = C("stone", 6) if y < 20 else C("stone", 5)
            elif rel_x < 0.56:
                col = C("stone", 4) if (y // 3 + x // 4) % 2 == 0 else C("kawara", 5)
            elif rel_x < 0.78:
                col = C("kawara", 4) if (y // 4) % 2 == 0 else C("kawara", 3)
            else:
                col = C("kawara", 2) if rel_x < 0.90 else C("kawara", 1)
            cv.set(x, y, col)

    # 3) Painterly Chiseled 3/4 Top Facets & Limestone Folds (NO 1px speckle noise!)
    # Crown 3/4 top table
    cv.hline(10, 17, 4, C("white", 5))
    cv.hline(8, 19, 5, C("white", 4))
    cv.hline(7, 17, 6, C("stone", 6))
    # Mid-left jutting 3/4 ledge (y=16..18)
    cv.hline(6, 12, 17, C("white", 4))
    cv.hline(6, 13, 18, C("stone", 6))
    cv.hline(6, 12, 19, C("stone", 2))
    # Right lobe 3/4 top facet (y=15..16)
    cv.hline(21, 27, 15, C("stone", 5))
    cv.hline(22, 27, 16, C("kawara", 5))
    cv.hline(21, 26, 17, C("kawara", 2))
    # Lower-left jutting shelf (y=23..24)
    cv.hline(7, 11, 23, C("stone", 6))
    cv.hline(7, 11, 24, C("stone", 5))
    # Sculpted vertical/diagonal limestone fold channels (주름 주)
    cv.line(15, 7, 14, 18, C("kawara", 3))
    cv.line(16, 7, 15, 18, C("stone", 5))
    cv.line(12, 29, 16, 36, C("kawara", 1))
    cv.line(13, 29, 17, 36, C("stone", 5))

    # 4) Characteristic Hollow Erosion Windows / Cavities (투·누 구멍)
    def carve_window(cx: int, cy: int, rx: int, ry: int) -> None:
        for y in range(cy - ry - 2, cy + ry + 3):
            for x in range(cx - rx - 2, cx + rx + 3):
                dx = (x - cx) / (rx + 1.8)
                dy = (y - cy) / (ry + 1.8)
                if dx * dx + dy * dy <= 1.0 and cv.get_a(x, y) > 0:
                    if dx < 0.15 and dy < 0.25:
                        cv.set(x, y, C("kawara", 1))
                    else:
                        cv.set(x, y, C("stone", 6) if dy > 0.2 else C("kawara", 5))
        for y in range(cy - ry - 1, cy + ry + 2):
            for x in range(cx - rx - 1, cx + rx + 2):
                dx = (x - cx) / (rx + 0.9)
                dy = (y - cy) / (ry + 0.9)
                if dx * dx + dy * dy <= 1.0 and cv.get_a(x, y) > 0:
                    if dy > 0.45 and dx > -0.2:
                        cv.set(x, y, C("white", 4))
                    else:
                        cv.set(x, y, C("ink", 0))
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                if ((x - cx) / max(0.9, float(rx))) ** 2 + ((y - cy) / max(0.9, float(ry))) ** 2 <= 1.0:
                    cv.clear(x, y)

    # Three distinct asymmetric erosion windows!
    carve_window(20, 12, 1, 2)   # Upper-right crescent window
    carve_window(12, 25, 1, 2)   # Lower-left kidney window
    carve_window(10, 11, 0, 1)   # Upper-left eye aperture

    # Deep non-through erosion pocket on right waist (x=17..19, y=27..30)
    cv.rect(17, 27, 19, 29, C("kawara", 1))
    cv.set(18, 28, C("ink", 0))
    cv.hline(17, 19, 30, C("stone", 5))

    # 5) Clinging Moss & Crevice Foliage (`moss`/`foliage`)
    cv.cluster3x2(6, 7, C("moss", 4))
    cv.set(7, 7, C("moss", 5))
    cv.set(8, 8, C("foliage", 3))

    cv.cluster3x2(6, 16, C("moss", 4))
    cv.set(7, 16, C("foliage", 5))

    cv.cluster2x2(22, 18, C("moss", 3))
    cv.set(22, 18, C("moss", 4))

    cv.cluster3x2(7, 38, C("moss", 4))
    cv.set(8, 37, C("foliage", 5))
    cv.cluster3x2(20, 39, C("moss", 3))
    cv.set(21, 39, C("moss", 4))

    return cv.im


# ---------------------------------------------------------------------------
# 5. mu-nat-stone-lantern.png (16x32, 1x2)
# ---------------------------------------------------------------------------
def build_stone_lantern() -> Image.Image:
    cv = Canvas(16, 32)

    # 1) Ground contact shadow (y=28..30, x=2..14)
    cv.hline(3, 13, 28, C("ink", 0))
    cv.hline(2, 14, 29, C("asphalt", 0))
    cv.hline(4, 12, 30, C("asphalt", 0))

    # 2) Hexagonal Base Plinth & Carved Lotus Pedestal (하대석, y=22..28)
    cv.hline(3, 12, 26, C("stone", 6))
    cv.set(2, 26, C("stone", 2))
    cv.set(13, 26, C("ink", 0))
    cv.hline(2, 13, 27, C("stone", 3))
    cv.hline(3, 7, 27, C("stone", 4))
    cv.set(2, 27, C("stone", 1))
    cv.set(12, 27, C("kawara", 2))
    cv.set(13, 27, C("ink", 0))
    cv.hline(2, 13, 28, C("ink", 0))

    # Carved lotus pedestal collar (연화대, x=3..12, y=22..25)
    cv.hline(4, 11, 22, C("white", 4))
    cv.set(3, 23, C("stone", 1))
    cv.hline(4, 11, 23, C("stone", 5))
    for px in (4, 6, 8, 10):
        cv.set(px, 23, C("stone", 6))
        cv.set(px + 1, 23, C("stone", 2))
        cv.set(px, 24, C("stone", 4))
        cv.set(px + 1, 24, C("kawara", 2))
    cv.set(3, 24, C("ink", 0))
    cv.set(12, 23, C("kawara", 2))
    cv.set(12, 24, C("ink", 0))
    cv.hline(4, 11, 25, C("stone", 1))
    cv.set(3, 26, C("moss", 4))
    cv.set(4, 27, C("moss", 3))

    # 3) Carved Octagonal Stone Shaft (간주석, x=5..10, y=16..21)
    for y in range(16, 22):
        cv.set(5, y, C("stone", 1))
        cv.set(6, y, C("stone", 5))
        cv.set(7, y, C("stone", 4))
        cv.set(8, y, C("stone", 3))
        cv.set(9, y, C("kawara", 2))
        cv.set(10, y, C("ink", 0))
    cv.hline(5, 10, 18, C("stone", 5))
    cv.set(6, 18, C("white", 4))
    cv.set(10, 18, C("kawara", 2))
    cv.hline(5, 10, 19, C("stone", 1))

    # 4) Upper Lotus Platform (상대석, x=3..12, y=14..15)
    cv.hline(3, 12, 14, C("stone", 5))
    cv.hline(5, 10, 14, C("cream", 5))
    cv.hline(6, 9, 14, C("yellow", 4))
    cv.set(3, 14, C("stone", 2))
    cv.set(12, 14, C("kawara", 2))
    cv.hline(4, 11, 15, C("stone", 2))
    cv.set(5, 15, C("stone", 4))
    cv.set(11, 15, C("ink", 0))

    # 5) Warm Glowing Paper-Lattice Firebox (화사석, x=4..11, y=9..13)
    for y in range(9, 14):
        cv.set(4, y, C("stone", 3) if y > 9 else C("stone", 1))
        cv.set(11, y, C("ink", 0))
        cv.set(5, y, C("orange", 3))
        cv.set(6, y, C("yellow", 4))
        cv.set(7, y, C("yellow", 5))
        cv.set(8, y, C("yellow", 5))
        cv.set(9, y, C("orange", 4))
        cv.set(10, y, C("orange", 2))

    cv.hline(5, 10, 9, C("orange", 2))
    cv.hline(5, 10, 11, C("orange", 3))
    cv.set(7, 11, C("yellow", 4))
    cv.vline(7, 9, 13, C("orange", 3))
    cv.set(8, 10, C("yellow", 5))
    cv.set(8, 12, C("yellow", 5))

    # 6) Hexagonal Stone Pagoda Roof Cap (옥개석 + 보주, x=1..14, y=1..8)
    # Crisp lotus jewel finial (보주, y=1..3) with defined stone silhouette
    cv.set(7, 1, C("stone", 4))
    cv.set(8, 1, C("stone", 2))
    cv.set(6, 2, C("stone", 3))
    cv.set(7, 2, C("white", 5))
    cv.set(8, 2, C("stone", 5))
    cv.set(9, 2, C("ink", 0))
    cv.hline(6, 9, 3, C("stone", 2))
    cv.set(7, 3, C("stone", 4))

    # Sloped hexagonal roof body (y=4..7) with upturned corner eaves at y=6
    cv.set(4, 4, C("stone", 2))
    cv.hline(5, 7, 4, C("stone", 6))
    cv.hline(8, 9, 4, C("stone", 4))
    cv.set(10, 4, C("kawara", 2))
    cv.set(11, 4, C("ink", 0))

    cv.set(2, 5, C("stone", 2))
    cv.hline(3, 6, 5, C("stone", 6))
    cv.set(7, 5, C("white", 4))
    cv.hline(8, 9, 5, C("stone", 4))
    cv.hline(10, 12, 5, C("kawara", 3))
    cv.set(13, 5, C("ink", 0))

    cv.set(1, 6, C("stone", 3))
    cv.hline(2, 6, 6, C("stone", 6))
    cv.hline(7, 9, 6, C("stone", 4))
    cv.hline(10, 13, 6, C("kawara", 3))
    cv.set(14, 6, C("ink", 0))

    cv.set(1, 7, C("stone", 1))
    cv.hline(2, 6, 7, C("stone", 5))
    cv.hline(7, 10, 7, C("stone", 3))
    cv.hline(11, 13, 7, C("kawara", 2))
    cv.set(14, 7, C("ink", 0))

    cv.hline(2, 13, 8, C("ink", 0))
    cv.hline(5, 9, 8, C("orange", 1))

    return cv.im


# ---------------------------------------------------------------------------
# 6. mu-nat-bixi-stele.png (32x48, 2x3)
# ---------------------------------------------------------------------------
def build_bixi_stele() -> Image.Image:
    cv = Canvas(32, 48)

    # 1) Ground shadow & beveled rectangular stone plinth (지대석, y=37..46)
    cv.ellipse_fill(16.0, 43.2, 13.5, 3.2, C("asphalt", 0))
    cv.ellipse_fill(16.0, 42.5, 12.0, 2.5, C("ink", 0))

    for y in range(37, 44):
        x0 = 5 if y == 37 else (4 if y == 38 else 3)
        x1 = 27 if y == 37 else 28
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 43:
                cv.set(x, y, C("ink", 0))
            elif y <= 38:
                cv.set(x, y, C("stone", 5) if x < 19 else C("kawara", 5))
            elif y == 39:
                cv.set(x, y, C("stone", 6) if x < 16 else C("stone", 4))
            elif x < 18:
                cv.set(x, y, C("stone", 3))
            else:
                cv.set(x, y, C("kawara", 2))

    cv.cluster2x2(5, 40, C("moss", 3))
    cv.set(6, 40, C("moss", 4))
    cv.cluster2x2(24, 41, C("moss", 2))

    # 2) Carved Stone Tortoise (귀부 / 비희, x=3..27, y=28..41)
    # Rear-right clawed leg (x=22..26, y=35..39)
    cv.rect(22, 35, 25, 38, C("kawara", 3))
    cv.hline(22, 25, 35, C("stone", 4))
    cv.hline(22, 26, 39, C("ink", 0))
    cv.set(23, 38, C("stone", 5))
    cv.set(25, 38, C("stone", 5))

    # Broad, solid domed hexagonal-scute carapace centered under stele (cx=16.5, cy=34, rx=9.5, ry=5.8)
    for y in range(28, 40):
        for x in range(7, 26):
            nx = (x - 16.5) / 9.5
            ny = (y - 34.0) / 5.8
            if nx * nx + ny * ny <= 1.0:
                scute_seam = ((x + (y // 2) * 2) % 4 == 0) or (y in (31, 35) and (x % 3 != 0))
                if nx * nx + ny * ny >= 0.80:
                    col = C("ink", 0) if (ny > 0.2 or nx > 0.3) else C("stone", 2)
                elif scute_seam:
                    col = C("kawara", 2) if nx < 0.2 else C("stone", 1)
                elif nx < -0.22 and ny < 0.15:
                    col = C("stone", 6)
                elif nx < 0.25 and ny < 0.25:
                    col = C("stone", 4)
                else:
                    col = C("kawara", 3) if nx < 0.55 else C("kawara", 2)
                cv.set(x, y, col)

    # Molded carapace rim (귀갑 테두리) along y=37..38
    cv.hline(9, 23, 37, C("stone", 5))
    cv.hline(18, 23, 37, C("kawara", 4))
    cv.hline(9, 24, 38, C("ink", 0))

    # Front-right sturdy clawed tortoise leg (x=14..18, y=37..41)
    cv.rect(14, 37, 17, 40, C("stone", 4))
    cv.vline(14, 37, 40, C("stone", 5))
    cv.vline(18, 37, 40, C("ink", 0))
    cv.hline(14, 18, 41, C("ink", 0))
    for cx_claw in (14, 16):
        cv.set(cx_claw, 40, C("white", 4))

    # Fierce protruding Dragon-Tortoise Head (용두 귀부 머리, x=3..11, y=31..39)
    cv.ellipse_fill(7.5, 35.0, 4.2, 3.3, C("stone", 3))
    cv.ellipse_fill(7.0, 34.2, 3.5, 2.5, C("stone", 5))
    cv.hline(5, 9, 31, C("stone", 5))
    cv.hline(6, 8, 31, C("white", 4))
    cv.hline(9, 11, 31, C("stone", 6))
    cv.hline(4, 7, 33, C("stone", 6))
    cv.set(3, 34, C("stone", 4))
    cv.set(4, 34, C("ink", 0))
    cv.set(6, 33, C("ink", 0))
    cv.set(7, 33, C("yellow", 4))
    cv.hline(4, 8, 36, C("ink", 0))
    cv.set(5, 36, C("white", 5))
    cv.hline(4, 9, 37, C("stone", 4))
    cv.hline(5, 9, 38, C("stone", 1))
    cv.hline(4, 8, 39, C("ink", 0))

    # Carved lotus saddle plinth sitting FLUSH into carapace (비좌, x=9..23, y=26..30)
    cv.hline(9, 22, 26, C("stone", 6))
    cv.hline(18, 22, 26, C("kawara", 5))
    cv.set(9, 26, C("stone", 2))
    cv.set(23, 26, C("ink", 0))
    for px in range(9, 23, 2):
        cv.set(px, 27, C("stone", 5) if px < 17 else C("kawara", 4))
        cv.set(px + 1, 27, C("stone", 2))
        cv.set(px, 28, C("stone", 4) if px < 17 else C("kawara", 3))
        cv.set(px + 1, 28, C("kawara", 1))
    cv.set(9, 27, C("stone", 1))
    cv.set(23, 27, C("ink", 0))
    cv.set(9, 28, C("ink", 0))
    cv.set(23, 28, C("ink", 0))
    cv.hline(10, 22, 29, C("ink", 0))

    # 3) Upright Tall Stone Martial Tablet (비신, x=9..22, y=10..25)
    for y in range(10, 26):
        cv.set(9, y, C("stone", 1))
        cv.set(10, y, C("stone", 5) if y < 21 else C("stone", 4))
        for x in range(11, 20):
            if y == 10:
                col = C("ink", 0)
            else:
                col = C("kawara", 2) if (x + y < 33) else C("kawara", 1)
            cv.set(x, y, col)
        cv.set(20, y, C("kawara", 4))
        cv.set(21, y, C("kawara", 2))
        cv.set(22, y, C("ink", 0))

    # Clean vertical stele inscription grooves (3 crisp vertical columns with subtle breaks, NO text)
    for gx, breaks in [
        (12, {15, 19}),
        (15, {14, 18, 22}),
        (18, {16, 20}),
    ]:
        for gy in range(12, 24):
            if gy not in breaks:
                cv.set(gx, gy, C("ink", 0))
                cv.set(gx + 1, gy, C("kawara", 4) if gy < 19 else C("kawara", 3))

    # Ancient diagonal sword-cut / weathering crack & crimson martial seal dot
    cv.line(11, 18, 15, 20, C("ink", 0))
    cv.line(11, 19, 15, 21, C("stone", 5))
    cv.cluster2x2(11, 22, C("red", 2))
    cv.set(11, 22, C("red", 3))

    # 4) Intertwined Dragon-Cloud Cap (이수 螭首, x=7..24, y=2..10)
    cap_spans = {
        2: (11, 20),
        3: (9, 22),
        4: (8, 23),
        5: (7, 24),
        6: (7, 24),
        7: (7, 24),
        8: (7, 24),
        9: (8, 23),
        10: (8, 23),
    }
    for y, (x0, x1) in cap_spans.items():
        for x in range(x0, x1 + 1):
            if y == 2 or x == x0:
                col = C("stone", 2)
            elif x == x1 or y == 10:
                col = C("ink", 0)
            elif y == 3:
                col = C("white", 4) if x < 17 else C("stone", 5)
            elif x < 13:
                col = C("stone", 5)
            elif x < 19:
                col = C("stone", 4)
            else:
                col = C("kawara", 3) if x < 22 else C("kawara", 2)
            cv.set(x, y, col)

    # Intertwined twin dragon coils curving over crown around central boss plaque
    cv.line(9, 8, 10, 4, C("stone", 6))
    cv.line(10, 4, 13, 3, C("white", 5))
    cv.line(10, 8, 11, 5, C("stone", 2))
    cv.line(21, 8, 20, 4, C("kawara", 5))
    cv.line(20, 4, 17, 3, C("stone", 5))
    cv.line(19, 8, 19, 5, C("ink", 0))

    # Central forehead plaque / sacred pearl boss (액 額 / 보주, x=13..17, y=5..8)
    cv.rect(13, 5, 17, 8, C("kawara", 2))
    cv.hline(13, 17, 5, C("white", 4))
    cv.vline(13, 5, 8, C("stone", 5))
    cv.cluster2x2(14, 6, C("stone", 6))
    cv.set(14, 6, C("white", 5))

    # Ancient moss touch on cap shoulder
    cv.cluster2x2(9, 4, C("moss", 4))
    cv.set(9, 4, C("moss", 5))

    return cv.im


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    _stage_tmp = tempfile.TemporaryDirectory()
    _stage_dir = Path(_stage_tmp.name)
    allowed_rgb = load_palette(PALETTE_PATH)

    specs = [
        ("mu-nat-bamboo-grove.png", (48, 64), build_bamboo_grove),
        ("mu-nat-cliff-pine.png", (48, 64), build_cliff_pine),
        ("mu-nat-peach-tree.png", (48, 64), build_peach_tree),
        ("mu-nat-taihu-rock.png", (32, 48), build_taihu_rock),
        ("mu-nat-stone-lantern.png", (16, 32), build_stone_lantern),
        ("mu-nat-bixi-stele.png", (32, 48), build_bixi_stele),
    ]

    all_ok = True
    for filename, expected_size, builder in specs:
        im = builder()
        assert im.size == expected_size, f"{filename}: got {im.size}, expected {expected_size}"
        out_path = _stage_dir / filename
        im.save(out_path, format="PNG")
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{filename:28s} | {rep.width:2d}x{rep.height:2d} | opaque={rep.opaque_pixels:4d} "
            f"| colors={rep.unique_colors:2d} | pv={rep.palette_violations} "
            f"av={rep.alpha_violations} pb={rep.pure_black_pixels} "
            f"| sha256={rep.pixel_sha256[:12]} | {status}"
        )
        if not rep.ok:
            all_ok = False

    if not all_ok:
        _stage_tmp.cleanup()
        sys.exit(1)
    for _f in _stage_dir.glob('*.png'):
        shutil.copy2(_f, OUT_DIR / _f.name)
    _stage_tmp.cleanup()


if __name__ == "__main__":
    main()
