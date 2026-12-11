#!/usr/bin/env python3
"""Bespoke gold-standard pixel art generator for gothic_manor-b02 (10 items).

Rules enforced:
- Locked palette: harness/object-gen-v2/palettes/gothic-manor.json ONLY (pv=0)
- Binary alpha: 0 or 255 ONLY (av=0)
- Zero pure black #000000 (pure_black=0)
- Strict 3/4 top-down orthographic depth with bespoke geometry per item (zero generic box templates)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image


ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/gothic-manor.json"
SPEC_PATH = Path(__file__).resolve().with_suffix(".json")
OUT_DIR = Path(__file__).resolve().parent / "gothic_manor-b02_out"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    pal: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw["ramps"].items():
        ramp: list[tuple[int, int, int, int]] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name} {h}"
            ramp.append((rgb[0], rgb[1], rgb[2], 255))
        pal[name] = ramp
    return pal


P = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[tuple[int, int, int, int]]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if c[3] != 0:
                assert c[3] == 255 and (c[0], c[1], c[2]) != (0, 0, 0)
            self.px[y][x] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def hspan(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vspan(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def fill(
        self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]
    ) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def save(self, path: Path) -> None:
        img = Image.new("RGBA", (self.w, self.h))
        flat = [c for row in self.px for c in row]
        img.putdata(flat)
        img.save(path)


def draw_bark_limb(
    cv: Canvas,
    pts: list[tuple[float, float, float]],
    seed: int = 0,
) -> None:
    """Sculpt a gnarled dead-tree bough along control points (x, y, radius).
    Applies directional upper-left moonlight bark ridges, twisted fissures, and crisp outline.
    """
    mask: set[tuple[int, int]] = set()
    normals: dict[tuple[int, int], tuple[float, float, float]] = {}

    for i in range(len(pts) - 1):
        x0, y0, r0 = pts[i]
        x1, y1, r1 = pts[i + 1]
        dx = x1 - x0
        dy = y1 - y0
        dist = max(1.0, math.hypot(dx, dy))
        steps = int(dist * 3) + 1

        for s in range(steps + 1):
            t = s / steps
            cx = x0 + dx * t
            cy = y0 + dy * t
            cr = r0 + (r1 - r0) * t
            if cr <= 0.55:
                ix, iy = int(round(cx)), int(round(cy))
                if 0 <= ix < cv.w and 0 <= iy < cv.h:
                    mask.add((ix, iy))
                    normals[(ix, iy)] = (0.25, cr, t + i)
                continue
            ir = int(math.ceil(cr + 0.5))
            for oy in range(-ir, ir + 1):
                for ox in range(-ir, ir + 1):
                    px_i = int(round(cx)) + ox
                    py_i = int(round(cy)) + oy
                    if not (0 <= px_i < cv.w and 0 <= py_i < cv.h):
                        continue
                    ddx = px_i - cx
                    ddy = py_i - cy
                    d = math.hypot(ddx, ddy)
                    if d <= cr:
                        lit = (ddx * (-0.74) + ddy * (-0.67)) / max(0.75, cr)
                        prev = normals.get((px_i, py_i))
                        if prev is None or cr > prev[1]:
                            normals[(px_i, py_i)] = (lit, cr, t + i)
                        mask.add((px_i, py_i))

    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    for (x, y) in mask:
        lit, cr, along = normals[(x, y)]
        grain = ((x * 7 + y * 13 + seed * 5 + int(along * 6)) % 7) - 3
        # Diagonal twisting bark fissure on thick trunks/boughs
        fissure = (cr >= 2.8) and (((x * 2 + y + seed) % 6) == 0) and (-0.25 <= lit <= 0.55)
        score = lit + grain * 0.08
        if cr <= 0.72:
            col = cd[3] if score > 0.08 else wd[3]
        elif fissure:
            col = wd[2] if lit > 0.2 else dw[3]
        elif score > 0.44:
            col = cd[4] if cr >= 2.0 else wd[4]
        elif score > 0.10:
            col = wd[4] if (x + y) % 3 == 0 else wd[3]
        elif score > -0.24:
            col = wd[2] if (x * 3 + y) % 4 != 0 else dw[3]
        else:
            col = dw[1] if score < -0.52 else dw[2]
        cv.set(x, y, col)

    # Full outline on main limbs (cr >= 0.95) + lower-right crisp shadow edge on fine twigs
    for (x, y) in list(mask):
        _, cr, _ = normals[(x, y)]
        if cr >= 0.95:
            dirs = ((-1, 0), (1, 0), (0, -1), (0, 1))
        else:
            dirs = ((1, 0), (0, 1))
        for ox, oy in dirs:
            nx_i, ny_i = x + ox, y + oy
            if 0 <= nx_i < cv.w and 0 <= ny_i < cv.h:
                if (nx_i, ny_i) not in mask and cv.get(nx_i, ny_i) == TRANSPARENT:
                    cv.set(nx_i, ny_i, dw[0])


# ---------------------------------------------------------------------------
# 1. gm-clock (16x48): 키 큰 흑단 괘종시계(첨두 갓 윗면, 자정에 멈춘 바늘, 놋쇠 추)
# ---------------------------------------------------------------------------
def draw_gm_clock() -> Canvas:
    cv = Canvas(16, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    ch = P["cha"]
    og = P["orange"]
    cr = P["cream"]
    gl = P["glass"]
    kr = P["kuro"]

    # Grounded contact shadow (bottom-right)
    cv.hspan(2, 14, 46, kr[0])
    cv.hspan(3, 15, 45, kr[0])

    # --- Sculpted Gothic Pointed Hood (첨두 갓 윗면, y=1..9) ---
    # Central pointed Gothic spire finial + side brass pinnacles
    cv.set(7, 1, og[5])
    cv.set(8, 1, og[3])
    cv.set(7, 2, og[4])
    cv.set(8, 2, og[2])
    cv.set(2, 3, og[4])
    cv.set(13, 3, og[3])

    # Back pitched gable ridge (y=2..4) tapering out to x=2..13 so the 3/4 pitched roof top is visible!
    cv.hspan(5, 10, 2, dw[0])
    cv.hspan(3, 12, 3, dw[0])
    cv.set(7, 2, og[5])
    cv.set(8, 2, og[3])

    # Pitched 3/4 ebony hood roof planes (left slope bright moonlit, right slope shaded, 5 rows deep y=3..7)
    cv.hspan(5, 7, 3, wd[5])
    cv.hspan(8, 10, 3, wd[3])

    for y in range(4, 9):
        cv.set(2, y, dw[0])
        cv.set(13, y, dw[0])

    cv.hspan(3, 7, 4, wd[5])
    cv.hspan(8, 12, 4, wd[3])
    cv.hspan(3, 7, 5, wd[4])
    cv.hspan(8, 12, 5, dw[4])
    cv.hspan(3, 7, 6, wd[5])
    cv.hspan(8, 12, 6, wd[3])

    # Pointed Gothic arch front pediment molding (rising to apex at x=7..8, y=5..8)
    cv.set(7, 5, og[5])
    cv.set(8, 5, og[4])
    cv.set(5, 6, og[4])
    cv.set(6, 6, og[5])
    cv.set(9, 6, og[4])
    cv.set(10, 6, og[3])
    cv.hspan(3, 5, 7, og[4])
    cv.hspan(6, 9, 7, ch[5])
    cv.hspan(10, 12, 7, og[3])

    # Eave shadow under pointed pediment (y=8)
    cv.hspan(3, 12, 8, dw[1])
    cv.set(7, 7, og[5])
    cv.set(8, 7, og[4])

    # --- Clock hood dial housing (y=9..19, x=2..13) ---
    for y in range(9, 20):
        cv.set(2, y, dw[0])
        cv.set(13, y, dw[0])
        cv.set(3, y, wd[4] if y < 16 else wd[3])
        cv.set(12, y, dw[3] if y < 15 else dw[2])
        for x in range(4, 12):
            cv.set(x, y, dw[1])
    cv.set(3, 9, og[4])
    cv.set(12, 9, og[2])
    cv.set(3, 19, og[4])
    cv.set(12, 19, og[2])
    for sx, sy in ((4, 10), (11, 10), (4, 18), (11, 18)):
        cv.set(sx, sy, ch[5] if sx == 4 else ch[3])

    # Round ivory clock dial (x=4..11, y=10..18)
    for y in range(10, 19):
        for x in range(4, 12):
            if (x in (4, 11)) and (y in (10, 18)):
                continue
            is_rim = (x in (4, 11)) or (y in (10, 18))
            if is_rim:
                cv.set(x, y, cr[3] if (x + y) < 16 else cr[2])
            else:
                cv.set(x, y, cr[6] if (x + y) <= 18 else cr[5])

    # Cardinal hour markers + hands stopped dead at midnight (12:00)
    cv.set(5, 14, dw[3])
    cv.set(10, 14, dw[3])
    cv.set(7, 17, dw[3])
    cv.set(8, 17, dw[3])
    cv.vspan(7, 11, 13, kr[0])
    cv.vspan(8, 12, 13, dw[2])
    cv.set(7, 14, og[4])
    cv.set(8, 14, ch[4])

    # --- Waist transition ledge (y=20..21) ---
    cv.set(2, 20, dw[0])
    cv.hspan(3, 8, 20, wd[4])
    cv.hspan(9, 12, 20, wd[3])
    cv.set(13, 20, dw[0])
    cv.set(2, 21, dw[0])
    cv.hspan(3, 12, 21, dw[1])
    cv.set(13, 21, dw[0])

    # --- Narrower waist trunk with glass & brass pendulum (y=22..36, x=3..12) ---
    for y in range(22, 37):
        cv.set(3, y, dw[0])
        cv.set(4, y, wd[3] if y < 32 else wd[2])
        cv.set(11, y, dw[2])
        cv.set(12, y, dw[0])
        for x in range(5, 11):
            cv.set(x, y, gl[0] if x >= 8 else gl[1])
    cv.set(5, 22, wd[2])
    cv.set(10, 22, dw[2])
    cv.hspan(5, 10, 36, wd[2])

    # Hanging twin brass weights inside glass
    cv.vspan(6, 23, 27, ch[5])
    cv.set(6, 23, og[3])
    cv.vspan(9, 24, 28, ch[4])
    cv.set(9, 28, ch[3])

    # Vertical pendulum rod + gleaming round brass pendulum bob
    cv.vspan(7, 23, 30, og[3])
    cv.set(8, 25, og[2])
    cv.fill(6, 31, 8, 33, og[4])
    cv.set(6, 31, og[5])
    cv.set(7, 31, og[5])
    cv.set(6, 32, og[5])
    cv.set(8, 33, og[2])
    cv.set(7, 34, og[2])

    # Diagonal glass sheen glints
    cv.set(5, 29, gl[4])
    cv.set(6, 28, gl[5])
    cv.set(9, 34, gl[3])
    cv.set(10, 33, gl[4])

    # --- Wide carved plinth base (y=37..45, x=1..14) ---
    cv.hspan(1, 14, 37, dw[0])
    cv.set(1, 38, dw[0])
    cv.hspan(2, 8, 38, wd[5])
    cv.hspan(9, 13, 38, wd[4])
    cv.set(14, 38, dw[0])

    cv.set(1, 39, dw[0])
    cv.hspan(2, 8, 39, ch[4])
    cv.hspan(9, 13, 39, wd[3])
    cv.set(14, 39, dw[0])

    for y in range(40, 44):
        cv.set(1, y, dw[0])
        cv.set(2, y, wd[3])
        cv.set(13, y, dw[2])
        cv.set(14, y, dw[0])
        for x in range(3, 13):
            cv.set(x, y, dw[1] if y == 40 else dw[2])
    cv.hspan(4, 11, 41, dw[3])
    cv.hspan(4, 11, 43, wd[3])
    cv.set(7, 41, og[4])
    cv.set(8, 41, og[3])
    cv.set(7, 42, og[3])
    cv.set(8, 42, ch[3])

    cv.set(1, 44, dw[0])
    cv.hspan(2, 4, 44, wd[3])
    cv.hspan(5, 10, 44, dw[0])
    cv.hspan(11, 13, 44, dw[2])
    cv.set(14, 44, dw[0])

    cv.hspan(1, 4, 45, dw[0])
    cv.hspan(11, 14, 45, dw[0])
    return cv


# ---------------------------------------------------------------------------
# 2. gm-crates (16x32): 쌓은 나무 상자 둘(위 상자 뚜껑 윗면 5행, 대각 버팀목)
# ---------------------------------------------------------------------------
def draw_gm_crates() -> Canvas:
    cv = Canvas(16, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    ch = P["cha"]
    st = P["steel"]
    ms = P["moss"]
    cr = P["cream"]
    kr = P["kuro"]

    # Grounded contact shadow
    cv.hspan(2, 15, 30, kr[0])
    cv.set(15, 29, kr[0])

    # --- Lower Wider Crate (x=1..14, y=15..29 — drawn first so upper crate sits naturally on its lid!) ---
    cv.hspan(1, 14, 15, dw[0])
    # 3-row visible 3/4 lid top of lower crate (y=16..18)
    for y in range(16, 19):
        cv.set(1, y, dw[0])
        cv.set(14, y, dw[0])
        for x in range(2, 14):
            cv.set(x, y, ch[5] if x <= 7 else cd[3])
    # Cast shadow from offset upper crate (x=3..13) onto lower crate lid
    cv.hspan(4, 13, 16, dw[1])
    cv.hspan(4, 13, 17, dw[1])
    # Bright exposed left shoulder of lower crate lid (x=2..3)
    cv.set(2, 16, cd[4])
    cv.set(2, 17, ch[6])
    cv.set(3, 17, ch[5])
    # Front lid edge of lower crate (y=18) + overhang shadow (y=19)
    cv.hspan(2, 8, 18, ch[5])
    cv.hspan(9, 13, 18, cd[3])
    cv.set(1, 19, dw[0])
    cv.hspan(2, 13, 19, dw[1])
    cv.set(14, 19, dw[0])

    # Lower crate front face (y=20..28, x=1..14)
    for y in range(20, 29):
        cv.set(1, y, dw[0])
        cv.set(14, y, dw[0])
        if y == 28:
            cv.hspan(2, 8, y, wd[3])
            cv.hspan(9, 13, y, dw[3])
            continue
        cv.set(2, y, wd[4])
        cv.set(3, y, ch[4])
        cv.set(12, y, wd[2])
        cv.set(13, y, dw[2])
        for x in range(4, 12):
            if y in (22, 25):
                cv.set(x, y, dw[1])
            else:
                cv.set(x, y, wd[2] if x >= 8 else wd[3])

    # Diagonal brace (\) across lower crate front (x=4..11, y=20..27)
    for step in range(8):
        bx = 4 + step
        by = 20 + step
        cv.set(bx, by, ch[5] if step < 5 else ch[4])
        if bx + 1 <= 11:
            cv.set(bx + 1, by, wd[3])

    # Iron corner brackets on lower crate
    for cx_b, cy_b in ((2, 20), (12, 20), (2, 27), (12, 27)):
        cv.set(cx_b, cy_b, st[4] if cx_b == 2 else st[2])
        cv.set(cx_b + 1, cy_b, st[3] if cx_b == 2 else st[1])

    # Faded parchment shipping tag & damp cellar moss at base
    cv.set(9, 20, cr[4])
    cv.set(10, 20, cr[3])
    cv.set(9, 21, cr[3])
    cv.set(10, 21, cr[1])
    cv.set(2, 28, ms[2])
    cv.set(3, 28, ms[3])
    cv.set(4, 27, ms[2])
    cv.hspan(1, 14, 29, dw[0])

    # --- Upper Offset Stacked Crate (x=3..13, y=2..16 — shifted 1px right for organic stacked silhouette!) ---
    cv.hspan(3, 13, 2, dw[0])
    # Exact 5-row visible lid top plane (y=3..7)
    for y in range(3, 8):
        cv.set(3, y, dw[0])
        cv.set(13, y, dw[0])
        cv.set(4, y, ch[6] if y < 6 else ch[5])
        cv.set(12, y, ch[4])
        for x in range(5, 12):
            if y == 5:
                cv.set(x, y, wd[2])
            elif y < 5:
                cv.set(x, y, cd[4] if x < 9 else cd[3])
            else:
                cv.set(x, y, ch[6] if x < 9 else cd[4])
    for nx, ny in ((4, 3), (12, 3), (4, 7), (12, 7)):
        cv.set(nx, ny, st[4])

    # Front lid rim (y=8) + 1px overhang shadow (y=9)
    cv.set(3, 8, dw[0])
    cv.hspan(4, 9, 8, ch[6])
    cv.hspan(10, 12, 8, ch[5])
    cv.set(13, 8, dw[0])

    cv.set(3, 9, dw[0])
    cv.hspan(4, 12, 9, dw[1])
    cv.set(13, 9, dw[0])

    # Upper crate front face (y=10..15, bottom outline at y=16 resting on lower lid)
    for y in range(10, 16):
        cv.set(3, y, dw[0])
        cv.set(13, y, dw[0])
        if y == 15:
            cv.hspan(4, 8, y, wd[4])
            cv.hspan(9, 12, y, wd[3])
            continue
        cv.set(4, y, ch[5] if y < 14 else ch[4])
        cv.set(12, y, wd[3])
        for x in range(5, 12):
            if y == 12:
                cv.set(x, y, dw[1])
            else:
                cv.set(x, y, wd[3] if (x + y) % 5 != 0 else dw[3])

    # Diagonal wooden brace (/) across upper crate front (x=5..11, y=10..14)
    for step in range(5):
        bx = 5 + step
        by = 14 - step
        cv.set(bx, by, ch[6] if step < 3 else ch[5])
        if bx + 1 <= 11:
            cv.set(bx + 1, by, ch[4])
    cv.set(5, 14, st[4])
    cv.set(11, 10, st[3])
    cv.hspan(3, 13, 16, dw[0])

    return cv


# ---------------------------------------------------------------------------
# 3. gm-dead-tree-s (32x48): 가는 줄기의 작은 고사목, 가지 셋
# ---------------------------------------------------------------------------
def draw_gm_dead_tree_s() -> Canvas:
    cv = Canvas(32, 48)
    kr = P["kuro"]
    st = P["stone"]
    ms = P["moss"]
    sl = P["soil"]

    cv.hspan(10, 23, 44, kr[0])
    cv.hspan(9, 25, 43, kr[0])
    cv.hspan(11, 22, 42, sl[0])

    draw_bark_limb(cv, [(15.5, 41.0, 1.8), (11.5, 43.0, 1.0), (8.5, 43.5, 0.5)], seed=1)
    draw_bark_limb(cv, [(16.0, 41.0, 1.8), (16.5, 43.5, 1.0), (17.5, 44.5, 0.5)], seed=2)
    draw_bark_limb(cv, [(17.0, 41.0, 1.8), (21.0, 42.5, 1.1), (24.0, 43.0, 0.5)], seed=3)

    draw_bark_limb(
        cv,
        [(16.0, 41.5, 2.3), (15.0, 34.0, 2.0), (15.8, 26.0, 1.8)],
        seed=4,
    )

    # Branch 1 (Left crooked limb)
    draw_bark_limb(
        cv,
        [(15.3, 27.5, 1.5), (10.5, 23.5, 1.2), (6.2, 18.5, 0.9), (3.5, 14.0, 0.5)],
        seed=5,
    )
    draw_bark_limb(cv, [(9.5, 22.5, 0.9), (5.0, 22.0, 0.6), (3.0, 23.5, 0.4)], seed=6)
    draw_bark_limb(cv, [(7.5, 19.8, 0.8), (8.5, 15.0, 0.5)], seed=7)

    # Branch 2 (Center-upper tall crooked limb)
    draw_bark_limb(
        cv,
        [(15.8, 26.0, 1.6), (15.2, 18.0, 1.3), (17.0, 10.5, 1.0), (15.0, 4.5, 0.5)],
        seed=8,
    )
    draw_bark_limb(cv, [(15.6, 15.5, 0.9), (12.0, 11.0, 0.6), (10.5, 7.5, 0.4)], seed=9)
    draw_bark_limb(cv, [(16.8, 10.8, 0.8), (20.2, 6.8, 0.5)], seed=10)

    # Branch 3 (Right reaching limb)
    draw_bark_limb(
        cv,
        [(16.2, 25.0, 1.5), (21.5, 20.8, 1.2), (25.8, 15.5, 0.9), (28.2, 11.0, 0.5)],
        seed=11,
    )
    draw_bark_limb(cv, [(22.5, 20.0, 0.9), (26.5, 19.5, 0.6), (29.0, 21.0, 0.4)], seed=12)
    draw_bark_limb(cv, [(24.5, 17.0, 0.7), (23.5, 12.0, 0.4)], seed=13)

    cv.fill(10, 40, 12, 41, st[2])
    cv.set(10, 40, st[4])
    cv.set(11, 40, ms[3])
    cv.set(14, 39, ms[2])
    cv.set(15, 38, ms[3])
    return cv


# ---------------------------------------------------------------------------
# 4. gm-dead-tree (48x64): 큰 고사목(뒤틀린 가지·옹이 구멍·굵은 줄기·뿌리 퍼짐)
# ---------------------------------------------------------------------------
def draw_gm_dead_tree() -> Canvas:
    cv = Canvas(48, 64)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    ik = P["ink"]
    kr = P["kuro"]
    ms = P["moss"]
    sl = P["soil"]

    cv.hspan(8, 41, 59, kr[0])
    cv.hspan(10, 40, 60, kr[0])
    cv.hspan(7, 39, 58, sl[0])
    cv.hspan(12, 36, 57, sl[0])

    # Spreading gnarled buttress roots
    draw_bark_limb(cv, [(21.0, 51.0, 3.2), (14.5, 55.0, 2.1), (9.0, 57.5, 1.2), (6.5, 58.0, 0.6)], seed=21)
    draw_bark_limb(cv, [(22.0, 52.5, 2.8), (17.5, 57.5, 1.7), (14.0, 59.5, 0.8)], seed=22)
    draw_bark_limb(cv, [(24.5, 53.0, 2.7), (24.0, 58.0, 1.6), (22.5, 60.0, 0.7)], seed=23)
    draw_bark_limb(cv, [(26.5, 52.0, 3.0), (31.5, 56.5, 1.9), (35.5, 59.0, 0.9)], seed=24)
    draw_bark_limb(cv, [(28.0, 50.5, 2.9), (35.0, 54.5, 1.9), (40.5, 56.5, 1.0)], seed=25)

    # Thick twisted central trunk
    draw_bark_limb(
        cv,
        [
            (24.5, 53.0, 5.4),
            (23.0, 44.0, 5.0),
            (24.2, 35.5, 4.6),
            (23.5, 28.0, 4.1),
        ],
        seed=26,
    )

    # Left sweeping bough system
    draw_bark_limb(
        cv,
        [(21.5, 29.0, 3.2), (14.5, 24.5, 2.5), (8.5, 18.5, 1.7), (4.5, 12.0, 1.0), (3.0, 7.5, 0.5)],
        seed=27,
    )
    draw_bark_limb(
        cv,
        [(15.0, 24.5, 1.9), (11.5, 15.5, 1.3), (12.5, 8.5, 0.8), (10.5, 4.0, 0.5)],
        seed=28,
    )
    draw_bark_limb(cv, [(11.5, 15.5, 1.0), (7.5, 10.5, 0.6), (6.5, 6.0, 0.4)], seed=29)
    draw_bark_limb(cv, [(9.5, 20.0, 1.2), (4.5, 21.5, 0.8), (2.5, 24.0, 0.4)], seed=30)
    draw_bark_limb(cv, [(16.5, 26.5, 1.2), (11.0, 29.0, 0.7), (8.0, 31.5, 0.4)], seed=31)

    # Towering gnarled center crown
    draw_bark_limb(
        cv,
        [(23.5, 27.5, 3.0), (21.0, 19.0, 2.2), (18.5, 11.5, 1.4), (16.5, 5.5, 0.8), (17.5, 2.5, 0.4)],
        seed=32,
    )
    draw_bark_limb(
        cv,
        [(22.0, 20.5, 1.8), (25.5, 13.0, 1.3), (24.0, 6.5, 0.8), (22.0, 3.0, 0.4)],
        seed=33,
    )
    draw_bark_limb(cv, [(25.5, 13.0, 1.1), (29.5, 7.5, 0.7), (31.0, 3.5, 0.4)], seed=34)
    draw_bark_limb(cv, [(18.8, 12.0, 0.9), (15.0, 9.0, 0.5)], seed=35)

    # Right gnarled bough system
    draw_bark_limb(
        cv,
        [(26.0, 29.0, 3.1), (33.5, 24.0, 2.4), (39.5, 18.0, 1.6), (43.5, 12.0, 0.9), (45.0, 7.5, 0.5)],
        seed=36,
    )
    draw_bark_limb(
        cv,
        [(33.0, 24.0, 1.8), (35.5, 15.0, 1.3), (34.5, 8.5, 0.8), (36.5, 4.5, 0.4)],
        seed=37,
    )
    draw_bark_limb(cv, [(35.5, 15.0, 1.0), (40.0, 10.0, 0.6), (41.5, 5.5, 0.4)], seed=38)
    draw_bark_limb(cv, [(38.5, 19.0, 1.2), (43.0, 21.0, 0.8), (45.5, 24.0, 0.4)], seed=39)
    draw_bark_limb(cv, [(31.0, 26.0, 1.2), (36.0, 29.0, 0.7), (39.0, 31.5, 0.4)], seed=40)

    # --- Teardrop Hollow Knot-Hole (옹이 구멍) on Trunk (x=21..26, y=36..44) ---
    # Raised scarred callused bark rim
    for rx, ry, rc in (
        (23, 36, cd[5]), (24, 36, cd[4]),
        (22, 37, cd[5]), (25, 37, wd[3]),
        (21, 38, cd[4]), (26, 38, dw[3]),
        (21, 39, cd[4]), (26, 39, dw[2]),
        (21, 40, wd[4]), (26, 40, dw[2]),
        (21, 41, wd[4]), (26, 41, dw[2]),
        (21, 42, wd[3]), (26, 42, dw[2]),
        (22, 43, wd[3]), (25, 43, dw[2]),
        (23, 44, wd[4]), (24, 44, wd[3]),
    ):
        cv.set(rx, ry, rc)
    # Deep dark hollow cavity inside rim
    for hx, hy in (
        (23, 37), (24, 37),
        (22, 38), (23, 38), (24, 38), (25, 38),
        (22, 39), (23, 39), (24, 39), (25, 39),
        (22, 40), (23, 40), (24, 40), (25, 40),
        (22, 41), (23, 41), (24, 41), (25, 41),
        (22, 42), (23, 42), (24, 42), (25, 42),
        (23, 43), (24, 43),
    ):
        cv.set(hx, hy, ik[0] if hx >= 23 else dw[0])

    for mx, my, mc in (
        (13, 54, ms[3]), (14, 54, ms[4]), (15, 53, ms[3]), (16, 52, ms[2]),
        (18, 50, ms[3]), (19, 49, ms[2]), (28, 53, ms[2]), (29, 54, ms[3]),
    ):
        cv.set(mx, my, mc)

    return cv


# ---------------------------------------------------------------------------
# 5. gm-dead-tree-crows (48x64): 넓게 뻗은 뒤틀린 고사목 가지에 까마귀 셋
# ---------------------------------------------------------------------------
def draw_crow(cv: Canvas, px: int, py: int, facing_right: bool, alert: bool = False) -> None:
    """Sculpt a high-contrast perched Gothic crow (~9x8 px) with crisp moonlit wing edge & beak."""
    kr = P["kuro"]
    kw = P["kawara"]
    st = P["steel"]
    og = P["orange"]
    rd = P["red"]

    d = 1 if facing_right else -1

    # Talons gripping top of branch
    cv.set(px, py, og[3])
    cv.set(px - d, py, og[2])

    # Plump raven body & folded wing (y = py-4 .. py-1)
    for by in range(py - 4, py):
        for bx_off in range(-3, 3):
            x = px + bx_off * d
            if bx_off == -3 and by in (py - 4, py - 3):
                continue
            if bx_off == 2 and by == py - 1:
                continue
            # Dark obsidian plumage with crisp moonlit slate-blue wing highlight
            if by == py - 4 and -1 <= bx_off <= 1:
                col = kw[5] if bx_off == 0 else kw[4]
            elif by == py - 3 and -2 <= bx_off <= 0:
                col = kw[4] if bx_off == -1 else kw[2]
            elif bx_off == 2 or by == py - 1:
                col = kr[0]
            else:
                col = kr[1]
            cv.set(x, by, col)

    # Rounded crow head positioned cleanly in open air above branch
    hy = py - 6 if not alert else py - 5
    cv.set(px, hy - 1, kw[4])
    cv.set(px + 1 * d, hy - 1, kw[3])
    for hx_off in (0, 1, 2):
        cv.set(px + hx_off * d, hy, kr[1] if hx_off < 2 else kr[0])
        cv.set(px + hx_off * d, hy + 1, kr[0])

    # Sharp pale-horn/steel hooked beak jutting cleanly into open negative space
    cv.set(px + 3 * d, hy, st[5])
    cv.set(px + 4 * d, hy, st[4])
    cv.set(px + 3 * d, hy + 1, st[3])

    # Vivid crimson/amber crow eye
    cv.set(px + 2 * d, hy, og[5] if alert else rd[4])

    # Long tail feathers angling down-back below the branch
    cv.set(px - 3 * d, py, kr[1])
    cv.set(px - 4 * d, py, kw[3])
    cv.set(px - 4 * d, py + 1, kr[0])
    cv.set(px - 5 * d, py + 1, kw[2])
    cv.set(px - 5 * d, py + 2, kr[0])


def draw_gm_dead_tree_crows() -> Canvas:
    cv = Canvas(48, 64)
    kr = P["kuro"]
    st = P["stone"]
    ms = P["moss"]
    sl = P["soil"]
    cd = P["cedar"]
    ch = P["cha"]

    cv.hspan(9, 40, 59, kr[0])
    cv.hspan(11, 39, 60, kr[0])
    cv.hspan(10, 38, 58, sl[0])

    # Half-buried mossy cemetery slab under left root
    cv.fill(10, 55, 17, 58, st[2])
    cv.hspan(10, 16, 55, st[4])
    cv.hspan(10, 17, 58, st[0])
    cv.set(12, 56, ms[3])
    cv.set(13, 56, ms[2])

    # Roots
    draw_bark_limb(cv, [(22.0, 52.0, 3.0), (16.5, 55.0, 1.9), (11.0, 56.5, 0.9)], seed=51)
    draw_bark_limb(cv, [(24.0, 53.0, 2.7), (21.5, 58.0, 1.5), (19.5, 60.0, 0.7)], seed=52)
    draw_bark_limb(cv, [(26.5, 52.5, 2.9), (32.0, 56.5, 1.8), (37.5, 58.5, 0.9)], seed=53)
    draw_bark_limb(cv, [(27.5, 51.0, 2.4), (35.0, 54.0, 1.4), (40.0, 55.5, 0.7)], seed=54)

    # Stout leaning trunk splitting low into wide horizontal perches (open sky pockets left above perches!)
    draw_bark_limb(
        cv,
        [(24.5, 53.0, 5.0), (25.5, 43.0, 4.6), (24.0, 33.5, 4.2)],
        seed=55,
    )

    # Wide left perch bough (open sky above x=8..16, y=15..23 for Crow 1!)
    draw_bark_limb(
        cv,
        [(22.0, 33.5, 3.1), (16.0, 26.5, 2.3), (9.5, 24.5, 1.7), (4.5, 22.0, 1.0), (2.5, 19.0, 0.5)],
        seed=56,
    )
    draw_bark_limb(cv, [(18.5, 29.0, 1.6), (17.5, 18.0, 1.1), (15.0, 9.5, 0.7), (13.0, 5.0, 0.4)], seed=57)
    draw_bark_limb(cv, [(8.5, 24.8, 1.0), (4.5, 27.5, 0.6), (2.5, 30.0, 0.4)], seed=59)

    # Center-upper perch bough (open sky above x=25..34, y=6..14 for Crow 2!)
    draw_bark_limb(
        cv,
        [(24.0, 32.5, 2.7), (23.0, 21.5, 2.0), (21.5, 12.5, 1.3), (20.5, 5.0, 0.5)],
        seed=60,
    )
    draw_bark_limb(
        cv,
        [(23.5, 21.5, 1.8), (28.0, 16.0, 1.5), (34.0, 15.0, 1.1), (38.0, 12.0, 0.5)],
        seed=61,
    )

    # Wide right lower perch bough (open sky above x=34..43, y=22..30 for Crow 3!)
    draw_bark_limb(
        cv,
        [(26.5, 34.0, 3.0), (33.5, 31.5, 2.2), (40.5, 31.0, 1.6), (45.0, 28.5, 0.9)],
        seed=63,
    )
    draw_bark_limb(cv, [(31.5, 32.0, 1.4), (33.0, 23.0, 0.9), (31.5, 18.0, 0.5)], seed=64)
    draw_bark_limb(cv, [(40.5, 31.5, 0.9), (44.0, 35.0, 0.5)], seed=66)

    # Pale lightning-split bark scar winding down trunk
    for sy, sx in ((35, 24), (36, 24), (37, 25), (38, 25), (39, 25), (40, 26), (41, 26), (42, 25), (43, 25)):
        cv.set(sx, sy, ch[5] if sy % 2 == 0 else cd[4])

    # Three perched crows in clean open silhouettes above their boughs!
    draw_crow(cv, 10, 23, facing_right=True, alert=False)
    draw_crow(cv, 31, 14, facing_right=False, alert=False)
    draw_crow(cv, 39, 30, facing_right=False, alert=True)

    return cv


# ---------------------------------------------------------------------------
# 6. gm-dead-tree-swing (48x64): 굵은 가로 가지에 낡은 밧줄 그네가 매달린 고목
# ---------------------------------------------------------------------------
def draw_gm_dead_tree_swing() -> Canvas:
    cv = Canvas(48, 64)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    ch = P["cha"]
    sw = P["straw"]
    ms = P["moss"]
    sl = P["soil"]
    kr = P["kuro"]

    cv.hspan(4, 27, 59, kr[0])
    cv.hspan(6, 26, 60, kr[0])
    cv.hspan(5, 25, 58, sl[0])

    # Detached hovering drop-shadow directly beneath the wooden swing seat
    cv.hspan(27, 39, 58, kr[0])
    cv.hspan(26, 40, 57, kr[0])
    cv.hspan(28, 38, 56, sl[0])

    draw_bark_limb(cv, [(12.5, 51.0, 3.0), (7.5, 55.5, 1.9), (3.5, 57.5, 0.9)], seed=71)
    draw_bark_limb(cv, [(14.5, 52.5, 2.8), (12.0, 58.0, 1.6), (9.5, 60.0, 0.7)], seed=72)
    draw_bark_limb(cv, [(17.0, 52.5, 2.9), (20.5, 57.5, 1.7), (23.5, 59.5, 0.8)], seed=73)
    draw_bark_limb(cv, [(18.5, 50.5, 2.5), (24.0, 54.5, 1.4), (27.0, 56.5, 0.6)], seed=74)

    draw_bark_limb(
        cv,
        [(15.5, 52.5, 5.2), (14.5, 42.0, 4.8), (15.5, 31.0, 4.5), (16.5, 23.0, 4.1)],
        seed=75,
    )

    # Thick heavy horizontal bough extending right for the swing
    draw_bark_limb(
        cv,
        [(17.5, 23.5, 3.5), (26.0, 22.0, 2.9), (35.5, 21.8, 2.5), (42.0, 20.5, 1.5), (45.5, 17.5, 0.6)],
        seed=76,
    )
    draw_bark_limb(cv, [(40.5, 21.0, 1.1), (44.5, 23.5, 0.6)], seed=77)
    draw_bark_limb(cv, [(33.5, 21.0, 1.5), (36.5, 14.0, 1.0), (39.5, 9.0, 0.5)], seed=78)

    draw_bark_limb(
        cv,
        [(14.5, 25.0, 2.7), (8.5, 19.0, 1.9), (4.5, 12.5, 1.1), (3.0, 7.0, 0.5)],
        seed=79,
    )
    draw_bark_limb(cv, [(9.5, 19.5, 1.2), (9.0, 11.5, 0.8), (7.0, 5.5, 0.4)], seed=80)
    draw_bark_limb(
        cv,
        [(16.5, 22.5, 2.6), (17.5, 14.0, 1.8), (15.5, 7.5, 1.1), (14.0, 3.5, 0.5)],
        seed=81,
    )
    draw_bark_limb(
        cv,
        [(18.0, 15.5, 1.6), (23.5, 10.5, 1.1), (27.5, 6.5, 0.6), (29.5, 4.0, 0.4)],
        seed=82,
    )
    draw_bark_limb(cv, [(23.0, 11.0, 0.8), (21.5, 5.5, 0.4)], seed=83)

    for mx, my, mc in ((10, 50, ms[3]), (11, 49, ms[4]), (12, 51, ms[2]), (18, 53, ms[2])):
        cv.set(mx, my, mc)

    # Rope coils wrapped over the thick horizontal bough at x=27..28 and x=37..38
    for rx in (27, 37):
        for ry in range(19, 25):
            cv.set(rx, ry, ch[6] if ry <= 21 else ch[4])
            cv.set(rx + 1, ry, sw[3] if ry % 2 == 0 else wd[2])
        cv.set(rx, 18, dw[0])
        cv.set(rx + 1, 18, dw[0])

    # Twin weathered vertical ropes descending to swing plank (y=25..46)
    for ry in range(25, 47):
        cv.set(27, ry, ch[5] if ry % 3 != 0 else sw[4])
        cv.set(37, ry, ch[5] if (ry + 1) % 3 != 0 else sw[3])

    # Rope knots right above plank
    cv.set(26, 44, ch[4])
    cv.set(27, 44, ch[6])
    cv.set(37, 44, ch[6])
    cv.set(38, 44, ch[4])

    # 3/4 Wooden Swing Seat Plank (x=25..39, y=45..50): 3-row top surface + front edge
    cv.hspan(25, 39, 45, dw[0])
    for sy in range(46, 49):
        cv.set(25, sy, dw[0])
        cv.set(39, sy, dw[0])
        for sx in range(26, 39):
            if sy == 46:
                col = cd[4] if sx < 34 else cd[3]
            elif sy == 47:
                col = wd[3] if sx in (31, 32) else ch[5]
            else:
                col = ch[6] if sx < 35 else ch[5]
            cv.set(sx, sy, col)
    cv.set(27, 46, dw[1])
    cv.set(27, 47, ch[6])
    cv.set(37, 46, dw[1])
    cv.set(37, 47, ch[6])

    cv.set(25, 49, dw[0])
    cv.hspan(26, 33, 49, wd[3])
    cv.hspan(34, 38, 49, dw[3])
    cv.set(39, 49, dw[0])
    cv.hspan(25, 39, 50, dw[0])
    cv.set(27, 51, ch[4])
    cv.set(37, 51, ch[4])

    return cv


# ---------------------------------------------------------------------------
# 7. gm-display-case (32x32): 유리 진열장(해골·보석 목걸이·단검, 붉은 천, 금 테)
# ---------------------------------------------------------------------------
def draw_gm_display_case() -> Canvas:
    cv = Canvas(32, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    og = P["orange"]
    ch = P["cha"]
    rd = P["red"]
    mp = P["maple"]
    gl = P["glass"]
    cr = P["cream"]
    wh = P["white"]
    st = P["steel"]
    tl = P["teal"]
    kr = P["kuro"]

    # Floor contact shadow under legs & cabinet
    cv.hspan(3, 29, 29, kr[0])
    cv.hspan(4, 30, 30, kr[0])

    # --- 3/4 Top Glass Vitrine Lid + Gold Frame (x=2..29, y=3..15 — 13px deep top!) ---
    cv.hspan(2, 29, 3, dw[0])
    for y in range(4, 16):
        cv.set(2, y, dw[0])
        cv.set(29, y, dw[0])

    cv.hspan(3, 18, 4, og[4])
    cv.hspan(19, 28, 4, og[3])
    for y in range(5, 15):
        cv.set(3, y, og[4] if y < 11 else og[5])
        cv.set(28, y, og[2] if y < 11 else og[3])
    cv.hspan(3, 20, 15, og[5])
    cv.hspan(21, 28, 15, og[4])
    for cx_f, cy_f in ((3, 4), (28, 4), (3, 15), (28, 15)):
        cv.set(cx_f, cy_f, og[5] if cx_f == 3 else og[4])

    # Crimson velvet display bed inside top glass (x=4..27, y=5..14)
    for y in range(5, 15):
        for x in range(4, 28):
            if y == 5 or x == 4:
                col = mp[1]
            elif y == 14 or x == 27:
                col = rd[0]
            else:
                col = rd[2] if (x + y) % 5 == 0 else rd[1]
            cv.set(x, y, col)

    # --- Relic 1 (Left): Miniature Ivory Skull (해골, x=5..10, y=6..12) ---
    cv.hspan(6, 9, 6, cr[6])
    cv.hspan(5, 10, 7, cr[5])
    cv.set(6, 7, cr[6])
    cv.set(7, 7, cr[6])
    cv.hspan(5, 10, 8, cr[5])
    cv.set(10, 8, cr[3])
    cv.hspan(5, 10, 9, cr[4])
    cv.set(6, 9, kr[0])
    cv.set(9, 9, kr[0])
    cv.hspan(6, 9, 10, cr[4])
    cv.set(7, 10, dw[1])
    cv.set(6, 11, cr[3])
    cv.set(7, 11, cr[5])
    cv.set(8, 11, cr[3])
    cv.set(9, 11, cr[4])
    cv.hspan(6, 10, 12, mp[0])

    # --- Relic 2 (Center): Jeweled Necklace (보석 목걸이, x=12..19, y=6..13) ---
    for gx, gy in (
        (14, 6), (15, 6), (16, 6), (17, 6),
        (13, 7), (18, 7),
        (12, 8), (19, 8),
        (13, 9), (18, 9),
        (14, 10), (17, 10),
    ):
        cv.set(gx, gy, og[5] if gx <= 15 else og[4])
    cv.set(12, 8, rd[4])
    cv.set(19, 8, rd[3])
    cv.fill(14, 10, 17, 12, og[4])
    cv.set(15, 10, tl[5])
    cv.set(16, 10, tl[4])
    cv.set(15, 11, wh[6])
    cv.set(16, 11, tl[3])
    cv.set(15, 12, og[5])
    cv.set(16, 12, og[3])
    cv.hspan(14, 17, 13, mp[0])

    # --- Relic 3 (Right): Ornate Ritual Dagger (단검, x=21..26, y=6..13) ---
    cv.set(23, 6, og[5])
    cv.set(24, 6, og[4])
    cv.set(23, 7, dw[3])
    cv.set(24, 7, wd[3])
    cv.hspan(21, 26, 8, og[4])
    cv.set(21, 8, og[5])
    cv.set(23, 8, og[5])
    cv.set(23, 9, wh[6])
    cv.set(24, 9, st[4])
    cv.set(23, 10, st[6])
    cv.set(24, 10, st[4])
    cv.set(23, 11, st[6])
    cv.set(24, 11, st[3])
    cv.set(23, 12, st[5])
    cv.set(24, 12, mp[0])
    cv.set(23, 13, mp[0])

    # Clean diagonal glass specular reflection streaks placed in open velvet channels!
    for rx, ry in ((11, 12), (12, 11), (13, 10), (20, 6), (21, 5), (26, 13), (27, 12)):
        cv.set(rx, ry, gl[5])
    cv.set(11, 13, gl[4])
    cv.set(20, 5, wh[5])

    # --- Front Vertical Glass Wall of Vitrine (y=16..19, x=2..29) ---
    for y in range(16, 20):
        cv.set(2, y, dw[0])
        cv.set(3, y, og[4])
        cv.set(28, y, og[2])
        cv.set(29, y, dw[0])
        for x in range(4, 28):
            if x in (15, 16):
                cv.set(x, y, og[4] if x == 15 else og[2])
            elif y == 19:
                cv.set(x, y, rd[1] if x < 16 else mp[1])
            else:
                cv.set(x, y, gl[2] if (x + y) % 7 == 0 else gl[1])
    cv.set(7, 17, gl[4])
    cv.set(8, 16, gl[5])
    cv.set(21, 17, gl[4])
    cv.set(22, 16, gl[5])

    # --- Carved Dark Mahogany Base & Cabriole Legs (y=20..29) ---
    cv.set(2, 20, dw[0])
    cv.hspan(3, 18, 20, ch[4])
    cv.hspan(19, 28, 20, wd[3])
    cv.set(29, 20, dw[0])

    for y in range(21, 25):
        cv.set(2, y, dw[0])
        cv.set(29, y, dw[0])
        for x in range(3, 29):
            if y == 21:
                cv.set(x, y, dw[1])
            elif y == 24:
                cv.set(x, y, dw[0] if 8 <= x <= 23 else wd[2])
            else:
                cv.set(x, y, dw[2] if x >= 16 else wd[2])
    cv.hspan(5, 13, 22, dw[3])
    cv.hspan(18, 26, 22, dw[1])
    cv.set(15, 22, og[5])
    cv.set(16, 22, og[3])
    cv.set(15, 23, og[3])
    cv.set(16, 23, ch[3])

    for y in range(24, 29):
        cv.set(2, y, dw[0])
        cv.set(3, y, wd[4])
        cv.set(4, y, wd[3])
        cv.set(5, y, dw[2])
        cv.set(6, y, dw[0])

        cv.set(25, y, dw[0])
        cv.set(26, y, wd[3])
        cv.set(27, y, dw[2])
        cv.set(28, y, dw[1])
        cv.set(29, y, dw[0])
    cv.hspan(3, 5, 28, og[4])
    cv.hspan(26, 28, 28, og[3])
    cv.hspan(2, 6, 29, dw[0])
    cv.hspan(25, 29, 29, dw[0])

    for y in range(25, 28):
        cv.set(7, y, dw[1])
        cv.set(8, y, dw[0])
        cv.set(23, y, dw[0])
        cv.set(24, y, dw[1])

    return cv


# ---------------------------------------------------------------------------
# 8. gm-fallen-log (48x16): 이끼 낀 쓰러진 통나무(둥근 등, 잘린 끝 나이테, 선반 버섯)
# ---------------------------------------------------------------------------
def draw_gm_fallen_log() -> Canvas:
    cv = Canvas(48, 16)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    ch = P["cha"]
    og = P["orange"]
    cr = P["cream"]
    ms = P["moss"]
    fl = P["foliage"]
    sl = P["soil"]
    kr = P["kuro"]

    cv.hspan(3, 45, 13, kr[0])
    cv.hspan(5, 46, 14, kr[0])
    cv.hspan(8, 42, 12, sl[0])

    for x in range(4, 42):
        y_top = 3 if (12 <= x <= 29) else 4 if x < 8 else 3
        if 20 <= x <= 25:
            y_top = 2
        y_bot = 12 if (10 <= x <= 36) else 11

        cv.set(x, y_top, dw[0])
        cv.set(x, y_bot, dw[0])

        span = y_bot - y_top - 1
        for i, y in enumerate(range(y_top + 1, y_bot)):
            rel = i / max(1, span - 1)
            grain = (x * 5 + y * 11) % 6
            if rel < 0.28:
                col = cd[4] if grain != 0 else wd[5]
            elif rel < 0.58:
                col = wd[3] if grain < 4 else dw[3]
            elif rel < 0.82:
                col = wd[2] if grain != 1 else dw[2]
            else:
                col = dw[1]
            if (y == y_top + 3 and 8 <= x <= 15) or (y == y_top + 4 and 24 <= x <= 33):
                col = dw[2]
            cv.set(x, y, col)

    # Broken splintered branch stub jutting up-back at x=14..18, y=1..3
    cv.hspan(15, 17, 1, dw[0])
    cv.set(14, 2, dw[0])
    cv.set(15, 2, cd[4])
    cv.set(16, 2, ch[5])
    cv.set(17, 2, wd[2])
    cv.set(18, 2, dw[0])
    cv.set(15, 3, wd[4])
    cv.set(16, 3, wd[3])

    # Jagged splintered hollow broken end on left (x=1..6, y=4..11)
    cv.hspan(1, 3, 5, dw[0])
    cv.set(1, 6, dw[0])
    cv.set(2, 6, ch[5])
    cv.set(3, 6, wd[4])
    cv.set(3, 7, dw[0])
    cv.set(4, 7, dw[0])
    cv.set(4, 8, dw[0])
    cv.set(2, 9, dw[0])
    cv.set(3, 9, wd[3])
    cv.set(2, 10, dw[0])
    cv.set(3, 10, dw[1])
    cv.set(4, 10, dw[2])

    # Right Cut End with Concentric Tree Rings (잘린 끝 나이테, x=38..45, y=3..12)
    for y in range(3, 13):
        for x in range(38, 46):
            dx = (x - 41.5) / 3.6
            dy = (y - 7.5) / 4.6
            d = math.hypot(dx, dy)
            if d <= 1.05:
                if d > 0.86:
                    col = dw[0] if x >= 44 or y in (3, 12) else dw[2]
                elif d > 0.66:
                    col = ch[6]
                elif d > 0.48:
                    col = ch[4]
                elif d > 0.26:
                    col = ch[5]
                else:
                    col = dw[1]
                cv.set(x, y, col)
    cv.set(42, 6, dw[2])
    cv.set(43, 5, ch[3])

    # Lush Damp Moss Patches on Rounded Back
    moss_blobs = [
        (7, 4, ms[3]), (8, 4, ms[4]), (9, 4, ms[4]), (10, 4, ms[3]), (11, 4, ms[2]),
        (7, 5, ms[2]), (8, 5, ms[3]), (9, 5, ms[3]), (10, 5, ms[2]), (9, 6, fl[2]),
        (22, 3, ms[4]), (23, 3, ms[5]), (24, 3, ms[4]), (25, 3, ms[3]), (26, 4, ms[4]),
        (27, 4, ms[3]), (28, 4, ms[2]), (22, 4, ms[3]), (23, 4, ms[4]), (24, 4, ms[3]),
        (25, 4, ms[2]), (23, 5, ms[2]), (24, 5, ms[3]), (25, 5, fl[2]), (26, 5, ms[2]),
        (24, 6, ms[1]),
        (35, 4, ms[4]), (36, 4, ms[3]), (35, 5, ms[2]), (36, 5, ms[2]),
    ]
    for mx, my, mc in moss_blobs:
        cv.set(mx, my, mc)

    # Shelf Mushrooms / Bracket Fungi
    cv.hspan(17, 20, 6, cr[5])
    cv.hspan(16, 20, 7, og[4])
    cv.set(17, 7, ch[6])
    cv.hspan(17, 20, 8, dw[1])
    cv.hspan(19, 22, 8, cr[5])
    cv.hspan(19, 22, 9, og[5])
    cv.set(22, 9, og[3])
    cv.hspan(19, 22, 10, dw[0])

    cv.hspan(31, 33, 7, ch[7])
    cv.hspan(30, 34, 8, og[4])
    cv.set(31, 8, og[5])
    cv.hspan(31, 33, 9, dw[1])
    cv.hspan(33, 35, 9, ch[6])
    cv.hspan(33, 35, 10, og[3])

    return cv


# ---------------------------------------------------------------------------
# 9. gm-grave-mound (16x32): 새 무덤 흙더미(위에서 본 둔덕, 나무 십자가, 시든 꽃)
# ---------------------------------------------------------------------------
def draw_gm_grave_mound() -> Canvas:
    cv = Canvas(16, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    ch = P["cha"]
    sw = P["straw"]
    sl = P["soil"]
    st = P["stone"]
    ms = P["moss"]
    rd = P["red"]
    kr = P["kuro"]

    # Organic clumpy earth mound profile per row (y -> (x0, x1)) so silhouette reads as heaped soil!
    spans: dict[int, tuple[int, int]] = {
        12: (4, 11),
        13: (3, 12),
        14: (2, 13),
        15: (2, 13),
        16: (1, 13),
        17: (1, 14),
        18: (2, 14),
        19: (2, 13),
        20: (1, 14),
        21: (1, 14),
        22: (2, 14),
        23: (2, 13),
        24: (1, 14),
        25: (2, 13),
        26: (2, 13),
        27: (3, 12),
        28: (4, 11),
    }

    # Grounded contact shadow hugging the lumpy soil skirt
    for y, (x0, x1) in spans.items():
        if y >= 15 and x1 + 1 < 16:
            cv.set(x1 + 1, y + 1, kr[0])
    cv.hspan(3, 13, 29, kr[0])
    cv.hspan(4, 12, 30, kr[0])

    # Sculpt heaped freshly turned cemetery dirt tumulus (rich brown-slate soil clods + dome ridge)
    for y, (x0, x1) in spans.items():
        for x in range(x0, x1 + 1):
            is_border = (
                x == x0
                or x == x1
                or y == 12
                or y == 28
                or (y - 1 in spans and (x < spans[y - 1][0] or x > spans[y - 1][1]))
                or (y + 1 in spans and (x < spans[y + 1][0] or x > spans[y + 1][1]))
            )
            if is_border:
                col = dw[0] if (x >= 11 or y >= 27) else sl[0]
            else:
                # Distance from upper-left lit crest (center-left ridge x≈5.5, y≈19)
                ridge_d = abs(x - 5.5) + abs(y - 19.5) * 0.28
                clod = ((x * 5 + y * 9) % 7)
                if ridge_d < 2.4:
                    col = cd[3] if clod in (0, 3) else wd[4]
                elif ridge_d < 4.2:
                    col = wd[3] if clod < 4 else sl[3]
                elif ridge_d < 5.8:
                    col = dw[3] if clod < 4 else sl[1]
                else:
                    col = dw[2] if clod != 0 else sl[0]
            cv.set(x, y, col)

    # Distinct 2x2 shoveled dirt clod highlights & crevices for tactile earth texture
    for cx_d, cy_d, cc in (
        (4, 16, cd[3]), (5, 16, wd[4]), (4, 17, dw[2]),
        (5, 23, cd[3]), (6, 23, wd[4]), (6, 24, dw[2]),
        (9, 17, wd[3]), (10, 18, dw[1]),
        (8, 25, wd[3]), (9, 26, dw[1]),
    ):
        cv.set(cx_d, cy_d, cc)

    # Diagonal cast shadow from head wooden cross onto mound top
    for sx, sy in ((8, 13), (9, 13), (9, 14), (10, 14), (10, 15), (11, 15), (11, 16)):
        cv.set(sx, sy, dw[1])

    # Unearthed grey pebbles & damp moss tuft at base skirt
    cv.set(3, 25, st[4])
    cv.set(4, 25, st[2])
    cv.set(11, 22, st[3])
    cv.set(2, 16, ms[3])
    cv.set(3, 15, ms[2])

    # --- Head Wooden Cross (머리맡 나무 십자가, x=3..12, y=1..14) ---
    cv.hspan(6, 9, 1, dw[0])
    cv.set(6, 2, dw[0])
    cv.set(7, 2, ch[6])
    cv.set(8, 2, cd[4])
    cv.set(9, 2, dw[0])

    for y in range(3, 14):
        cv.set(6, y, dw[0])
        cv.set(7, y, ch[5] if y < 10 else wd[4])
        cv.set(8, y, wd[3] if y < 10 else dw[2])
        cv.set(9, y, dw[0])
    cv.set(7, 14, dw[2])
    cv.set(8, 14, dw[1])

    # Slightly weathered crossbar (x=3..12, y=5..8) with 3/4 visible top edge
    cv.hspan(3, 12, 5, dw[0])
    cv.set(3, 6, dw[0])
    cv.hspan(4, 8, 6, ch[6])
    cv.hspan(9, 11, 6, ch[4])
    cv.set(12, 6, dw[0])

    cv.set(3, 7, dw[0])
    cv.hspan(4, 8, 7, wd[3])
    cv.hspan(9, 11, 7, dw[3])
    cv.set(12, 7, dw[0])
    cv.hspan(3, 5, 8, dw[0])
    cv.hspan(10, 12, 8, dw[0])

    # Hemp rope lashing at cross intersection
    cv.set(7, 6, sw[4])
    cv.set(8, 6, sw[3])
    cv.set(7, 7, sw[3])
    cv.set(8, 7, ch[5])

    # --- Single Wilted Crimson Flower on Mound (시든 꽃 한 송이, x=5..10, y=18..22) ---
    cv.set(5, 21, ms[3])
    cv.set(6, 20, ms[4])
    cv.set(6, 21, ms[2])
    cv.set(7, 20, ms[3])
    # Vivid wilted crimson rose blossom + fallen petal
    cv.set(8, 18, rd[4])
    cv.set(9, 18, rd[3])
    cv.set(8, 19, rd[3])
    cv.set(9, 19, rd[5])
    cv.set(10, 19, rd[2])
    cv.set(9, 20, rd[1])
    cv.set(10, 21, rd[3])

    return cv


# ---------------------------------------------------------------------------
# 10. gm-kitchen-table (32x32): 부엌 작업대(넓은 도마·식칼·빵·고깃덩이, 아래 선반 단지)
# ---------------------------------------------------------------------------
def draw_gm_kitchen_table() -> Canvas:
    cv = Canvas(32, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    fw = P["floorwood"]
    cd = P["cedar"]
    ch = P["cha"]
    og = P["orange"]
    rd = P["red"]
    mp = P["maple"]
    cr = P["cream"]
    wh = P["white"]
    st = P["steel"]
    sn = P["stone"]
    kr = P["kuro"]

    cv.hspan(3, 30, 29, kr[0])
    cv.hspan(4, 30, 30, kr[0])
    cv.hspan(6, 26, 28, kr[0])

    # Recessed Back Legs + Lower Slatted Shelf
    for y in range(20, 27):
        cv.set(6, y, dw[1])
        cv.set(7, y, dw[2])
        cv.set(24, y, dw[2])
        cv.set(25, y, dw[1])

    cv.hspan(5, 26, 22, dw[1])
    for y in range(23, 26):
        for x in range(5, 27):
            if x % 4 == 0:
                cv.set(x, y, dw[1])
            else:
                cv.set(x, y, wd[3] if x < 16 else wd[2])
    cv.hspan(5, 26, 26, dw[2])
    cv.hspan(5, 26, 27, dw[0])

    # Stoneware pickle/lard jar on lower shelf (아래 선반의 단지, x=9..15, y=19..25)
    cv.hspan(10, 14, 19, cr[4])
    cv.set(11, 19, cr[5])
    cv.hspan(10, 14, 20, ch[5])
    for jy in range(21, 26):
        cv.set(9, jy, dw[0])
        cv.set(15, jy, dw[0])
        cv.set(10, jy, cd[4] if jy < 24 else cd[3])
        cv.set(11, jy, cd[5] if jy == 22 else cd[4])
        cv.set(12, jy, cd[3])
        cv.set(13, jy, wd[3])
        cv.set(14, jy, wd[2])
    cv.hspan(10, 14, 25, dw[1])

    # Smaller stoneware spice crock on right of lower shelf (x=18..22, y=21..25)
    cv.hspan(19, 21, 21, ch[5])
    for jy in range(22, 26):
        cv.set(18, jy, dw[0])
        cv.set(19, jy, sn[4])
        cv.set(20, jy, sn[3])
        cv.set(21, jy, sn[1])
        cv.set(22, jy, dw[0])

    # Sturdy Front Corner Timber Legs (x=2..5 & x=26..29, y=18..29)
    for y in range(18, 29):
        cv.set(2, y, dw[0])
        cv.set(3, y, wd[4])
        cv.set(4, y, wd[3])
        cv.set(5, y, dw[0])

        cv.set(26, y, dw[0])
        cv.set(27, y, wd[3])
        cv.set(28, y, dw[2])
        cv.set(29, y, dw[0])
    cv.hspan(2, 5, 29, dw[0])
    cv.hspan(26, 29, 29, dw[0])

    # Thick Butcher-Block Tabletop (x=1..30, y=3..15 — 13px deep 3/4 top!)
    cv.hspan(1, 30, 3, dw[0])
    for y in range(4, 15):
        cv.set(1, y, dw[0])
        cv.set(30, y, dw[0])
        for x in range(2, 30):
            if y in (7, 11):
                col = wd[2]
            else:
                col = fw[4] if (x + y < 22) else fw[3]
            cv.set(x, y, col)
    cv.set(18, 5, fw[5])
    cv.set(19, 6, fw[5])
    cv.set(28, 12, fw[2])
    cv.set(3, 13, fw[5])

    # Wide Cutting Board on Tabletop (넓은 도마, x=4..17, y=5..13)
    for y in range(5, 13):
        for x in range(4, 18):
            cv.set(x, y, ch[7] if (x + y) < 18 else ch[6])
    cv.hspan(4, 17, 13, ch[4])
    cv.set(18, 6, wd[2])
    cv.vspan(18, 7, 13, dw[2])

    # Prop 1: Organic Haunch/Steak Raw Red Meat Cut on Board (붉은 고깃덩이, x=5..11, y=6..11)
    cv.hspan(6, 9, 6, rd[4])
    cv.hspan(5, 10, 7, rd[3])
    cv.set(7, 7, cr[5])
    cv.set(8, 7, rd[4])
    cv.hspan(5, 11, 8, rd[3])
    cv.set(6, 8, wh[6])   # white bone eye
    cv.set(7, 8, cr[4])
    cv.set(9, 8, cr[5])   # fat marbling
    cv.hspan(6, 11, 9, rd[2])
    cv.set(8, 9, rd[4])
    cv.hspan(6, 10, 10, rd[1])
    cv.hspan(7, 11, 11, mp[0])

    # Prop 2: Heavy Butcher Cleaver (식칼, x=13..16, y=5..12)
    cv.set(14, 5, dw[2])
    cv.set(15, 5, dw[0])
    cv.set(14, 6, wd[3])
    cv.set(15, 6, og[4])
    cv.set(14, 7, dw[2])
    cv.set(15, 7, dw[0])
    for cy in range(8, 13):
        cv.set(13, cy, wh[6] if cy < 11 else st[6])
        cv.set(14, cy, st[5])
        cv.set(15, cy, st[4])
        cv.set(16, cy, st[1])
    cv.set(15, 11, dw[1])

    # Prop 3: Crusty Rustic Bread Loaf (딱딱한 빵, x=20..27, y=6..12)
    cv.hspan(22, 25, 6, ch[7])
    cv.hspan(21, 26, 7, og[4])
    cv.set(22, 7, cr[5])
    cv.set(23, 7, ch[7])
    cv.hspan(20, 27, 8, og[4])
    cv.set(21, 8, og[5])
    cv.set(24, 8, cr[5])
    cv.set(25, 8, ch[7])
    cv.hspan(20, 27, 9, og[3])
    cv.set(20, 9, og[4])
    cv.hspan(20, 27, 10, ch[4])
    cv.hspan(21, 26, 11, ch[3])
    cv.hspan(21, 27, 12, dw[2])

    # Thick Front Slab Edge & Under-Table Apron (y=15..19)
    cv.set(1, 15, dw[0])
    cv.hspan(2, 18, 15, ch[5])
    cv.hspan(19, 29, 15, ch[4])
    cv.set(30, 15, dw[0])

    cv.set(1, 16, dw[0])
    for x in range(2, 30):
        cv.set(x, 16, wd[3] if x % 5 != 0 else dw[3])
    cv.set(30, 16, dw[0])

    cv.hspan(1, 30, 17, dw[0])
    cv.hspan(3, 28, 18, dw[2])
    cv.hspan(6, 25, 19, dw[0])
    cv.set(10, 18, st[4])
    cv.set(11, 18, st[3])
    cv.set(20, 18, st[4])
    cv.set(21, 18, st[3])

    return cv


GENERATORS = {
    "gm-clock": (16, 48, draw_gm_clock),
    "gm-crates": (16, 32, draw_gm_crates),
    "gm-dead-tree-s": (32, 48, draw_gm_dead_tree_s),
    "gm-dead-tree": (48, 64, draw_gm_dead_tree),
    "gm-dead-tree-crows": (48, 64, draw_gm_dead_tree_crows),
    "gm-dead-tree-swing": (48, 64, draw_gm_dead_tree_swing),
    "gm-display-case": (32, 32, draw_gm_display_case),
    "gm-fallen-log": (48, 16, draw_gm_fallen_log),
    "gm-grave-mound": (16, 32, draw_gm_grave_mound),
    "gm-kitchen-table": (32, 32, draw_gm_kitchen_table),
}


def main() -> None:
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    for item in spec["items"]:
        item_id = item["id"]
        exp_w = item["w"] * 16
        exp_h = item["h"] * 16
        gw, gh, fn = GENERATORS[item_id]
        assert (gw, gh) == (exp_w, exp_h), f"Size mismatch for {item_id}: {(gw, gh)} != {(exp_w, exp_h)}"
        cv = fn()
        assert (cv.w, cv.h) == (exp_w, exp_h)
        out_path = OUT_DIR / f"{item_id}.png"
        cv.save(out_path)
        print(f"Wrote {out_path.name} ({cv.w}x{cv.h})")


if __name__ == "__main__":
    main()
