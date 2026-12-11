#!/usr/bin/env python3
"""Bespoke object-gen-v2 pixel art generator for micro-batch prehistoric-b06 (10 items).

Every sprite is individually hand-crafted in 3/4 top-down orthographic projection
using ONLY colors from harness/object-gen-v2/palettes/prehistoric.json, binary alpha
(0 or 255), and zero pure black (#000000).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image


ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/prehistoric.json"
OUT_DIR = Path(__file__).resolve().parent / "prehistoric-b06_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            hs = h.lstrip("#")
            r, g, b = int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black in palette: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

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

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]
    ) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(rx, 0.001)
                dy = (y - cy) / max(ry, 0.001)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, col)

    def save(self, name: str) -> None:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(OUT_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# 1. ph-straw-bed (32x16) — 짚 잠자리 (woven straw mat + fur pelt + hide bolster)
# ---------------------------------------------------------------------------
def make_straw_bed() -> None:
    c = Canvas(32, 16)
    kuro = R["kuro"]
    dw = R["darkwood"]
    wood = R["wood"]
    straw = R["straw"]
    yel = R["yellow"]
    cha = R["cha"]
    crm = R["cream"]
    stone = R["stone"]

    # Grounded contact shadow (offset down-right)
    for y, x0, x1 in [(13, 3, 29), (14, 4, 30), (15, 7, 27)]:
        c.hline(x0, x1, y, kuro[0])

    # Organic scalloped bundled straw bed silhouette: top plane y=3..9, front skirt y=10..13
    row_spans = {
        2: (7, 23),
        3: (4, 27),
        4: (3, 28),
        5: (2, 29),
        6: (2, 29),
        7: (2, 29),
        8: (2, 29),
        9: (2, 29),
        10: (2, 29),
        11: (3, 29),
        12: (3, 28),
        13: (5, 27),
    }
    for y, (x0, x1) in row_spans.items():
        c.hline(x0, x1, y, dw[1] if y >= 10 else straw[0])
    # Break top row slightly so silhouette feels like fluffy bundled straw sheaves
    for gap_x in (11, 17, 22):
        c.px[gap_x, 2] = (0, 0, 0, 0)
        c.set(gap_x, 3, straw[0])

    # Fill 3/4 top sleeping plane (y=3..9) with warm bundled golden straw texture
    for y in range(3, 10):
        x0, x1 = row_spans[y]
        for x in range(x0 + 1, x1):
            if c.get(x, y) == straw[0] and y == 3:
                continue
            base = yel[4] if (y <= 5 and x <= 18) else (yel[3] if y <= 7 else straw[3])
            if (x + y * 2) % 5 == 0:
                base = yel[4] if y >= 5 else yel[5]
            elif (x * 3 + y) % 6 == 0:
                base = straw[2]
            c.set(x, y, base)

    # Organic straw sheaf texture along y=3..8
    for x in range(5, 26):
        if c.get(x, 3) != straw[0]:
            c.set(x, 3, yel[4] if x % 3 != 0 else straw[3])
    for x in range(4, 28, 3):
        c.set(x, 6, straw[2])
        c.set(x + 1, 8, yel[4])

    # 1px front lip ridge at y=9 separating top plane from front straw skirt
    for x in range(3, 29):
        c.set(x, 9, yel[4] if x % 2 == 0 else straw[4])

    # Thick front straw fringe/skirt (y=10..12) with vertical tufted stalks
    for x in range(3, 29):
        s_top = yel[2] if x % 3 != 0 else straw[2]
        s_mid = yel[1] if x % 2 == 0 else straw[1]
        s_bot = straw[0] if x % 3 == 0 else dw[2]
        c.set(x, 10, s_top)
        if row_spans[11][0] < x < row_spans[11][1]:
            c.set(x, 11, s_mid)
        if row_spans[12][0] < x < row_spans[12][1]:
            c.set(x, 12, s_bot if x > 18 else s_mid)

    # Stray organic straw wisps poking out left, right, and front
    for wx, wy, wc in [
        (1, 6, straw[2]), (1, 9, yel[2]), (0, 9, straw[1]),
        (30, 7, straw[2]), (30, 10, yel[1]), (2, 12, straw[1]),
        (8, 13, yel[2]), (14, 13, straw[2]), (22, 13, yel[1]), (26, 13, straw[1]),
    ]:
        c.set(wx, wy, wc)

    # Rolled pale fur/hide head bolster on the left side (x=4..9, y=3..9)
    for y in range(3, 10):
        for x in range(4, 10):
            if (x in (4, 9)) and y in (3, 9):
                continue
            if x == 4 or y == 3:
                col = crm[5] if y <= 6 else crm[3]
            elif x == 9 or y == 9:
                col = wood[2]
            elif y <= 5:
                col = crm[6] if x <= 7 else crm[4]
            elif y <= 7:
                col = crm[4] if x <= 7 else crm[3]
            else:
                col = crm[2]
            c.set(x, y, col)
    c.set(6, 8, wood[3])
    c.set(7, 8, dw[2])
    c.set(6, 5, cha[5])

    # Stitched spotted beast-pelt throw draped across center-right (x=12..24, y=4..11)
    pelt_rows = {
        4: (13, 23),
        5: (12, 24),
        6: (12, 24),
        7: (11, 24),
        8: (12, 25),
        9: (13, 24),
        10: (14, 23),
        11: (16, 21),
    }
    for y, (px0, px1) in pelt_rows.items():
        for x in range(px0, px1 + 1):
            if x == px0 or x == px1 or y == 11:
                c.set(x, y, cha[1] if y >= 9 else cha[2])
            elif y <= 6:
                c.set(x, y, cha[6] if x <= 18 else cha[5])
            elif y <= 8:
                c.set(x, y, cha[5] if x <= 19 else cha[4])
            else:
                c.set(x, y, cha[3] if y == 9 else cha[2])

    for sx, sy in [(15, 5), (19, 6), (14, 7), (21, 5), (18, 8), (22, 8), (17, 10)]:
        c.set(sx, sy, cha[2])
        c.set(sx + 1, sy, cha[3])
    for sx, sy in [(13, 6), (23, 7)]:
        c.set(sx, sy, crm[4])

    # Two small corner anchor stones holding the straw mat
    for sx, sy, sc in [
        (3, 11, stone[1]), (4, 11, stone[4]), (5, 11, stone[2]),
        (3, 12, stone[0]), (4, 12, stone[2]), (5, 12, stone[1]),
        (26, 11, stone[3]), (27, 11, stone[2]), (26, 12, stone[1]), (27, 12, stone[0]),
    ]:
        c.set(sx, sy, sc)

    c.save("ph-straw-bed")


# ---------------------------------------------------------------------------
# 2. ph-stump-stool (16x16) — 그루터기 걸상 (3/4 cut tree stump with 5px top cap)
# ---------------------------------------------------------------------------
def make_stump_stool() -> None:
    c = Canvas(16, 16)
    kuro = R["kuro"]
    dw = R["darkwood"]
    wood = R["wood"]
    cha = R["cha"]
    crm = R["cream"]
    fol = R["foliage"]

    # Contact shadow
    c.hline(3, 13, 14, kuro[0])
    c.hline(4, 12, 15, kuro[0])
    c.set(13, 13, kuro[0])

    # Cylindrical bark trunk + flaring root base (y=6..14)
    trunk_spans = {
        6: (3, 12),
        7: (3, 12),
        8: (3, 12),
        9: (3, 12),
        10: (3, 12),
        11: (2, 13),
        12: (2, 13),
        13: (1, 14),
    }
    for y, (x0, x1) in trunk_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                col = dw[0]
            elif x <= 5:
                col = wood[4] if (x + y) % 3 != 0 else wood[3]
            elif x <= 8:
                col = wood[3] if x != 7 else dw[2]
            elif x <= 10:
                col = wood[2]
            else:
                col = wood[1] if y < 12 else dw[1]
            c.set(x, y, col)

    c.set(2, 14, dw[0])
    c.set(3, 14, wood[2])
    c.set(7, 14, dw[0])
    c.set(8, 14, wood[2])
    c.set(12, 14, dw[0])
    c.set(5, 13, dw[1])
    c.set(10, 13, dw[1])

    # 3/4 Elliptical cut wood top cap (5px tall: y=2..6, x=3..12)
    cap_spans = {
        1: (5, 10),
        2: (4, 11),
        3: (3, 12),
        4: (3, 12),
        5: (3, 12),
        6: (4, 11),
    }
    for y, (x0, x1) in cap_spans.items():
        for x in range(x0, x1 + 1):
            if y == 1 or x == x0 or x == x1:
                c.set(x, y, dw[1] if y == 1 else wood[1])
            elif y == 6:
                c.set(x, y, crm[5] if x <= 8 else cha[6])
                c.set(x, y + 1, dw[1])
            else:
                c.set(x, y, crm[5] if (x <= 7 and y <= 3) else cha[6])

    # Concentric growth rings & radial split crack on top face
    for rx, ry in [(6, 3), (7, 3), (8, 3), (9, 3), (5, 4), (10, 4), (6, 5), (7, 5), (8, 5), (9, 5)]:
        c.set(rx, ry, cha[4])
    c.set(7, 4, cha[3])
    c.set(8, 4, cha[4])
    c.set(10, 3, dw[2])
    c.set(9, 4, wood[3])

    # Emerald moss tuft growing on left root base
    c.set(3, 11, fol[3])
    c.set(4, 11, fol[5])
    c.set(3, 12, fol[2])
    c.set(4, 12, fol[4])

    c.save("ph-stump-stool")


# ---------------------------------------------------------------------------
# 3. ph-swamp-tree (48x64) — 늪 나무(버팀 뿌리 + 늘어진 이끼)
# ---------------------------------------------------------------------------
def make_swamp_tree() -> None:
    c = Canvas(48, 64)
    kuro = R["kuro"]
    dw = R["darkwood"]
    wood = R["wood"]
    cedar = R["cedar"]
    cha = R["cha"]
    fol = R["foliage"]
    moss = R["moss"]
    grn = R["green"]
    mid = R["midori"]

    # Grounded bog/root shadow pool at bottom (y=56..62)
    c.ellipse_fill(24.5, 59.2, 19.0, 3.2, kuro[0])
    c.ellipse_fill(9.0, 58.5, 4.0, 1.8, kuro[0])
    c.ellipse_fill(39.0, 58.5, 4.2, 1.8, kuro[0])

    # Two-pass limb painter: first fill warm wood interior, then clean 1px dark bark outline on exterior
    wood_layer: dict[tuple[int, int], tuple[int, int, int, int]] = {}

    def add_limb(pts: list[tuple[float, float, float]], back: bool = False) -> None:
        for i in range(len(pts) - 1):
            x0, y0, r0 = pts[i]
            x1, y1, r1 = pts[i + 1]
            steps = max(2, int(max(abs(x1 - x0), abs(y1 - y0)) * 2.5))
            for s in range(steps + 1):
                t = s / steps
                cx = x0 + (x1 - x0) * t
                cy = y0 + (y1 - y0) * t
                rad = r0 + (r1 - r0) * t
                ir = int(math.ceil(rad))
                for dy in range(-ir, ir + 1):
                    for dx in range(-ir, ir + 1):
                        d = math.hypot(dx, dy)
                        if d <= rad:
                            px, py = int(round(cx + dx)), int(round(cy + dy))
                            if back and (px, py) in wood_layer:
                                continue
                            nx = (dx + 0.35 * dy) / max(rad, 0.6)
                            if back:
                                col = wood[2] if nx < 0.0 else dw[2]
                            else:
                                if nx < -0.30:
                                    col = cedar[4] if (px + py) % 4 == 0 else wood[5]
                                elif nx < 0.18:
                                    col = wood[4] if py % 3 != 0 else cha[3]
                                elif nx < 0.55:
                                    col = wood[3]
                                else:
                                    col = wood[1]
                            wood_layer[(px, py)] = col

    # Back arched buttress roots (darker)
    add_limb([(21, 43, 2.0), (14, 49, 1.7), (9, 56, 1.3)], back=True)
    add_limb([(27, 43, 2.0), (34, 49, 1.7), (39, 56, 1.3)], back=True)

    # Central ancient gnarled swamp trunk + spreading lower & upper limbs
    add_limb([(23.5, 20, 3.0), (24.0, 29, 3.8), (23.5, 38, 4.4), (24.0, 44, 4.6)])
    add_limb([(21.5, 31, 2.2), (13.0, 28, 1.8), (8.0, 27, 1.4)])
    add_limb([(26.5, 30, 2.2), (35.0, 27, 1.8), (40.0, 26, 1.4)])
    add_limb([(22, 24, 2.3), (14, 18, 1.8), (9, 15, 1.4)])
    add_limb([(26, 23, 2.3), (34, 17, 1.8), (39, 15, 1.4)])

    # Prominent front arched stilt/buttress roots with wide clear hollow arches between them!
    add_limb([(20.0, 42, 2.4), (13.5, 48, 2.1), (9.5, 55, 1.7), (7.0, 59, 1.4)])
    add_limb([(22.5, 44, 2.2), (18.5, 52, 1.9), (16.5, 59, 1.5)])
    add_limb([(25.5, 44, 2.2), (29.5, 52, 1.9), (31.5, 59, 1.5)])
    add_limb([(28.0, 42, 2.4), (34.5, 48, 2.1), (38.5, 55, 1.7), (41.0, 59, 1.4)])

    # Render wood pixels + 1px darkwood[0] exterior silhouette outline
    for (px, py), col in wood_layer.items():
        if 0 <= px < 48 and 0 <= py < 61:
            c.set(px, py, col)
            for ox, oy in [(px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)]:
                if (ox, oy) not in wood_layer and 0 <= ox < 48 and 0 <= oy < 61:
                    if c.get(ox, oy)[3] == 0:
                        c.set(ox, oy, dw[0])

    # Vertical bark furrows on main trunk for crisp ancient wood grain
    for fy in range(30, 44):
        c.set(22, fy, wood[2] if fy % 2 == 0 else wood[3])
        c.set(25, fy, dw[2])

    # Cypress root knees ("pneumatophores") poking up around the swamp base
    for kx, ky, kh in [(5, 58, 4), (13, 59, 4), (24, 59, 3), (35, 59, 4), (43, 58, 4)]:
        for dy in range(kh):
            y = ky - dy
            c.set(kx - 1, y, dw[0])
            c.set(kx, y, cedar[4] if dy >= kh - 2 else wood[4])
            c.set(kx + 1, y, wood[2] if dy >= kh - 2 else dw[1])
            c.set(kx + 2, y, dw[0])
        c.hline(kx, kx + 1, ky - kh, dw[0])

    # Mossy emerald cushions clinging to buttress knees & root arches
    for mx, my in [(9, 55), (17, 56), (30, 56), (38, 55), (21, 41), (25, 42)]:
        c.set(mx, my, fol[4])
        c.set(mx + 1, my, grn[4])
        c.set(mx, my + 1, fol[2])

    # Multi-tiered billowing 3/4 swamp canopy (upper crown + mid spread + lower side boughs!)
    clusters = [
        # Lower side bough pads (breaks any single-dome mushroom look!)
        (8, 28, 6.2, 3.8, 1),
        (40, 27, 6.2, 3.8, 0),
        # Back/lower shadow clusters
        (12, 21, 8.5, 5.2, 0),
        (36, 21, 8.5, 5.2, 0),
        (24, 23, 11.0, 5.5, 0),
        # Mid wing clusters
        (8, 17, 7.2, 4.8, 1),
        (40, 17, 7.2, 4.8, 1),
        (16, 13, 8.8, 5.4, 2),
        (32, 13, 8.8, 5.4, 1),
        # Upper crown & front lit clusters
        (24, 8, 9.8, 5.6, 2),
        (17, 18, 7.8, 4.8, 2),
        (31, 18, 7.8, 4.8, 1),
        (24, 15, 9.2, 5.2, 2),
    ]

    canopy_mask: dict[tuple[int, int], int] = {}
    for cx, cy, rx, ry, tier in clusters:
        for y in range(max(1, int(cy - ry - 2)), min(36, int(cy + ry + 2))):
            for x in range(max(1, int(cx - rx - 2)), min(47, int(cx + rx + 2))):
                wobble = 0.12 * math.sin(x * 1.3 + cy) + 0.10 * math.cos(y * 1.5 + cx)
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0 + wobble:
                    prev = canopy_mask.get((x, y), -1)
                    score = tier * 2
                    if dy < -0.35 and dx < 0.25:
                        score += 3
                    elif dy < 0.05 and dx < 0.35:
                        score += 2
                    elif dy < 0.42:
                        score += 1
                    else:
                        score -= 1
                    if dx > 0.5:
                        score -= 1
                    canopy_mask[(x, y)] = max(prev, score)

    palette_ramp = [fol[0], fol[1], fol[2], fol[3], fol[4], grn[3], fol[5], grn[4]]
    for (x, y), sc in canopy_mask.items():
        is_edge = any((x + dx, y + dy) not in canopy_mask for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if is_edge:
            c.set(x, y, fol[0] if y >= 14 or x >= 28 else fol[1])
        else:
            bump = 1 if ((x // 2 + y // 2) % 3 == 0 and sc >= 3) else (-1 if ((x // 3 - y // 2) % 4 == 0) else 0)
            idx = max(1, min(len(palette_ramp) - 1, sc + bump))
            c.set(x, y, palette_ramp[idx])

    # Signature Hanging Spanish Moss ("늘어진 이끼") draping from upper & lower boughs!
    moss_strands = [
        (4, 30, 8), (8, 31, 9), (12, 25, 10), (16, 23, 9),
        (20, 26, 7), (28, 26, 8), (32, 23, 10), (36, 25, 8),
        (40, 30, 10), (44, 29, 7), (6, 20, 6), (42, 20, 6),
    ]
    for sx, sy, length in moss_strands:
        for dy in range(length):
            yy = sy + dy
            sway = 1 if (dy >= 5 and sx % 2 == 0) else (-1 if (dy >= 6 and sx % 3 == 0) else 0)
            xx = sx + sway
            if dy == 0:
                col = moss[2]
            elif dy < length - 2:
                col = mid[5] if (dy % 2 == 0 and sx < 32) else moss[4]
            else:
                col = mid[6] if dy == length - 2 else moss[3]
            c.set(xx, yy, col)
            if dy in (1, 2) and length >= 8:
                c.set(xx + (1 if sx < 24 else -1), yy, moss[3])

    c.save("ph-swamp-tree")


# ---------------------------------------------------------------------------
# 4. ph-torch (16x32) — 횃불 말뚝 (rough timber stake + lashed pitch bowl + blaze)
# ---------------------------------------------------------------------------
def make_torch() -> None:
    c = Canvas(16, 32)
    kuro = R["kuro"]
    dw = R["darkwood"]
    wood = R["wood"]
    cha = R["cha"]
    straw = R["straw"]
    crm = R["cream"]
    stone = R["stone"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]

    # Grounded contact shadow
    c.hline(4, 13, 29, kuro[0])
    c.hline(5, 12, 30, kuro[0])

    # Rough-hewn wooden stake post with subtle knot & grain (x=5..10, y=17..28)
    for y in range(17, 29):
        c.set(5, y, dw[0])
        c.set(6, y, cha[5] if y <= 20 else (wood[4] if y % 3 != 0 else wood[3]))
        c.set(7, y, wood[4] if y == 19 else (dw[2] if y == 23 else wood[3]))
        c.set(8, y, wood[2] if y % 4 != 0 else wood[3])
        c.set(9, y, wood[1])
        c.set(10, y, dw[0])

    # Wedged flint stones bracing the stake base (y=26..29)
    stones = [
        (3, 28, stone[0]), (4, 27, stone[3]), (5, 27, stone[4]), (4, 28, stone[2]), (5, 28, stone[1]),
        (10, 27, stone[3]), (11, 27, stone[2]), (10, 28, stone[1]), (11, 28, stone[0]), (12, 28, stone[0]),
        (6, 28, stone[3]), (7, 28, stone[4]), (8, 28, stone[2]), (9, 28, stone[1]),
        (6, 29, stone[0]), (7, 29, stone[1]), (8, 29, stone[0]),
    ]
    for sx, sy, sc in stones:
        c.set(sx, sy, sc)

    # Flared pitch-soaked torch basket wrapped with diagonal rawhide & sinew (y=12..17)
    for y in range(12, 18):
        x0 = 4 if y <= 15 else 5
        x1 = 11 if y <= 15 else 10
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                col = dw[0]
            elif y in (14, 16) or (x + y) == 21:
                col = straw[4] if x <= 7 else (straw[3] if x <= 9 else straw[1])
            else:
                col = cha[3] if x <= 7 else wood[1]
            c.set(x, y, col)

    # 3/4 Elliptical glowing pitch & ember bowl top (y=11..13, x=4..11)
    c.set(4, 12, dw[1]); c.set(11, 12, dw[0])
    c.hline(5, 10, 13, dw[1])
    c.hline(5, 10, 12, red[3])
    c.hline(6, 9, 12, org[4])

    # Dynamic flickering S-curve prehistoric flame (y=1..11)
    flame_pixels = [
        # Outer crimson/ember licks
        (4, 11, red[2]), (5, 11, red[3]), (10, 11, red[3]), (11, 11, red[2]),
        (4, 10, red[3]), (5, 10, org[3]), (10, 10, org[3]), (11, 10, red[2]),
        (4, 9, red[3]), (5, 9, org[4]), (10, 9, org[3]), (11, 9, red[2]),
        (4, 8, red[2]), (5, 8, org[3]), (10, 8, red[3]), (11, 8, red[2]),
        (5, 7, red[3]), (6, 7, org[4]), (9, 7, org[3]), (10, 7, red[2]),
        (5, 6, red[2]), (6, 6, org[4]), (9, 6, org[3]), (10, 6, red[3]),
        (6, 5, red[3]), (7, 5, org[4]), (8, 5, org[4]), (9, 5, red[2]),
        (6, 4, red[3]), (7, 4, org[5]), (8, 4, org[3]),
        (6, 3, red[3]), (7, 3, org[4]),
        (7, 2, red[3]),
        # Mid bright golden-orange body
        (6, 11, org[4]), (9, 11, org[4]),
        (6, 10, org[5]), (9, 10, org[4]),
        (6, 9, org[5]), (9, 9, org[4]),
        (6, 8, org[5]), (9, 8, org[4]),
        (7, 7, org[5]), (8, 7, org[5]),
        (7, 6, yel[5]), (8, 6, org[4]),
        # Blazing white-hot core
        (7, 11, crm[6]), (8, 11, yel[5]),
        (7, 10, crm[6]), (8, 10, crm[6]),
        (7, 9, crm[6]), (8, 9, yel[5]),
        (7, 8, yel[5]), (8, 8, org[5]),
        # Floating sparks!
        (4, 4, org[4]),
        (10, 3, red[4]),
        (8, 1, yel[5]),
    ]
    for fx, fy, fc in flame_pixels:
        c.set(fx, fy, fc)

    c.save("ph-torch")


# ---------------------------------------------------------------------------
# 5. ph-totem (16x48) — 토템 기둥(새·짐승·눈)
# ---------------------------------------------------------------------------
def make_totem() -> None:
    c = Canvas(16, 48)
    kuro = R["kuro"]
    dw = R["darkwood"]
    wood = R["wood"]
    cedar = R["cedar"]
    cha = R["cha"]
    crm = R["cream"]
    red = R["red"]
    teal = R["teal"]
    straw = R["straw"]
    stone = R["stone"]
    fol = R["foliage"]
    org = R["orange"]

    # Grounded contact shadow
    c.hline(3, 14, 45, kuro[0])
    c.hline(4, 13, 46, kuro[0])

    # Cylindrical totem trunk slice (x=4..11, y=5..43)
    for y in range(5, 44):
        c.set(3, y, dw[0])
        c.set(4, y, cedar[4])
        c.set(5, y, cedar[3])
        c.set(6, y, wood[4])
        c.set(7, y, wood[4])
        c.set(8, y, wood[3])
        c.set(9, y, wood[2])
        c.set(10, y, wood[1])
        c.set(11, y, dw[1])
        c.set(12, y, dw[0])

    # Rounded 5px 3/4 Elliptical cylinder top cap (per view34-guide.png: y=1..5)
    c.hline(6, 9, 0, dw[0])
    c.set(4, 1, dw[0]); c.set(5, 1, dw[1]); c.hline(6, 9, 1, cedar[5]); c.set(10, 1, dw[1]); c.set(11, 1, dw[0])
    c.set(3, 2, dw[0]); c.hline(4, 11, 2, cedar[5]); c.set(12, 2, dw[0])
    c.set(3, 3, dw[0]); c.hline(4, 11, 3, cedar[4]); c.set(7, 3, wood[3]); c.set(8, 3, wood[3]); c.set(12, 3, dw[0])
    c.set(3, 4, dw[0]); c.set(4, 4, wood[2]); c.hline(5, 10, 4, cedar[5]); c.set(11, 4, wood[2]); c.set(12, 4, dw[0])
    c.set(4, 5, dw[1]); c.hline(5, 10, 5, cedar[3]); c.set(11, 5, dw[1])
    c.hline(5, 10, 6, dw[1])  # curved front rim shadow under elliptical cap

    # --- TOP TIER (y=7..17): Carved Terror-Bird / Thunderbird ---
    for wy, lx0, rx1 in [(8, 1, 14), (9, 0, 15), (10, 0, 15), (11, 1, 14), (12, 1, 14), (13, 2, 13)]:
        c.set(lx0, wy, dw[0])
        for wx in range(lx0 + 1, 4):
            col = teal[4] if wy <= 10 else (red[4] if wy == 11 else cedar[3])
            c.set(wx, wy, col)
        c.set(rx1, wy, dw[0])
        for wx in range(12, rx1):
            col = teal[2] if wy <= 10 else (red[2] if wy == 11 else wood[2])
            c.set(wx, wy, col)
    c.hline(1, 3, 7, dw[0])
    c.hline(12, 14, 7, dw[0])
    c.hline(2, 3, 14, dw[0])
    c.hline(12, 13, 14, dw[0])

    c.hline(4, 11, 7, red[3])
    c.set(5, 8, crm[6]); c.set(6, 8, dw[0])
    c.set(9, 8, dw[0]); c.set(10, 8, crm[5])
    # Projecting 3/4 hooked beak (x=6..9, y=9..14)
    c.hline(6, 9, 9, org[5])
    c.hline(6, 9, 10, org[4])
    c.set(5, 10, dw[0]); c.set(10, 10, dw[0])
    c.hline(7, 8, 11, org[4]); c.set(6, 11, org[5]); c.set(9, 11, org[2])
    c.set(7, 12, org[4]); c.set(8, 12, org[2])
    c.set(7, 13, dw[0]); c.set(8, 13, dw[0])
    for fx in (5, 7, 9):
        c.set(fx, 15, teal[3]); c.set(fx + 1, 15, wood[2])

    # Lashed sinew divider ring (y=16..17)
    c.hline(3, 12, 16, straw[4]); c.set(2, 16, dw[0]); c.set(13, 16, dw[0])
    c.hline(3, 12, 17, straw[2]); c.set(10, 16, straw[2]); c.set(11, 16, straw[1])

    # --- MIDDLE TIER (y=18..30): Snarling Sabertooth / Primal Beast ---
    c.set(2, 18, dw[0]); c.set(3, 18, cha[5]); c.set(2, 19, cha[3])
    c.set(13, 18, dw[0]); c.set(12, 18, cha[3]); c.set(13, 19, cha[1])
    c.hline(4, 11, 19, cha[5]); c.set(7, 19, dw[1]); c.set(8, 19, dw[1])
    c.set(5, 20, org[5]); c.set(6, 20, dw[0])
    c.set(9, 20, dw[0]); c.set(10, 20, org[4])
    c.hline(5, 10, 21, cha[6])
    c.hline(5, 10, 22, cha[5]); c.set(7, 22, dw[0]); c.set(8, 22, dw[0])
    c.hline(4, 11, 23, red[3])
    for my in range(24, 28):
        c.hline(4, 11, my, red[1] if my >= 26 else red[2])
    for fy in range(24, 29):
        c.set(5, fy, crm[6] if fy <= 26 else crm[4])
        c.set(10, fy, crm[5] if fy <= 26 else crm[3])
    c.set(7, 25, crm[4]); c.set(8, 25, crm[4])
    c.hline(4, 11, 28, cha[3])
    c.hline(5, 10, 29, dw[1])

    # Lashed sinew divider ring (y=30)
    c.hline(3, 12, 30, straw[3]); c.set(4, 30, straw[5]); c.set(11, 30, straw[1])

    # --- LOWER TIER (y=31..42): Shamanic All-Seeing Eye ---
    c.hline(5, 10, 32, red[4])
    c.hline(4, 11, 33, teal[3])
    for ey in range(34, 39):
        c.set(4, ey, teal[4]); c.set(11, ey, teal[2])
    c.hline(6, 9, 34, crm[5])
    c.hline(5, 10, 35, crm[6])
    c.hline(5, 10, 36, crm[6])
    c.hline(6, 9, 37, crm[4])
    for py in (35, 36):
        c.set(6, py, org[4]); c.set(9, py, org[3])
        c.set(7, py, dw[0]); c.set(8, py, dw[0])
    c.set(7, 35, crm[6])
    c.hline(4, 11, 38, teal[2])
    c.hline(5, 10, 39, red[3])
    c.set(5, 40, crm[4]); c.set(7, 41, crm[4]); c.set(8, 41, crm[3]); c.set(10, 40, crm[3])

    # Mossy chipped basalt stone collar pedestal at ground (y=41..45)
    for y, x0, x1 in [(41, 3, 12), (42, 2, 13), (43, 2, 13), (44, 2, 13), (45, 3, 12)]:
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 45:
                col = stone[0]
            elif y == 41:
                col = stone[4] if x <= 8 else stone[3]
            elif x <= 6:
                col = stone[3]
            elif x <= 9:
                col = stone[2]
            else:
                col = stone[1]
            c.set(x, y, col)
    c.set(3, 42, fol[5]); c.set(4, 42, fol[4]); c.set(3, 43, fol[3])
    c.set(11, 43, fol[3]); c.set(10, 44, fol[2])

    c.save("ph-totem")


# ---------------------------------------------------------------------------
# 6. ph-totem-b (16x48) — 토템 기둥(짐승 넷: 뿔소 · 매머드 · 공룡 · 곰)
# ---------------------------------------------------------------------------
def make_totem_b() -> None:
    c = Canvas(16, 48)
    kuro = R["kuro"]
    dw = R["darkwood"]
    wood = R["wood"]
    cha = R["cha"]
    crm = R["cream"]
    yel = R["yellow"]
    red = R["red"]
    org = R["orange"]
    moss = R["moss"]
    straw = R["straw"]
    stone = R["stone"]

    # Grounded contact shadow
    c.hline(3, 14, 45, kuro[0])
    c.hline(4, 13, 46, kuro[0])

    # Darker warm heartwood totem column core (x=4..11, y=5..43)
    for y in range(5, 44):
        c.set(3, y, dw[0])
        c.set(4, y, cha[5])
        c.set(5, y, cha[4])
        c.set(6, y, cha[4])
        c.set(7, y, cha[3])
        c.set(8, y, cha[3])
        c.set(9, y, cha[2])
        c.set(10, y, cha[1])
        c.set(11, y, dw[1])
        c.set(12, y, dw[0])

    # Rounded 5px 3/4 Elliptical wood top cap (y=1..5)
    c.hline(6, 9, 0, dw[0])
    c.set(4, 1, dw[0]); c.set(5, 1, dw[1]); c.hline(6, 9, 1, cha[6]); c.set(10, 1, dw[1]); c.set(11, 1, dw[0])
    c.set(3, 2, dw[0]); c.hline(4, 11, 2, cha[6]); c.set(12, 2, dw[0])
    c.set(3, 3, dw[0]); c.hline(4, 11, 3, cha[5]); c.set(7, 3, cha[3]); c.set(8, 3, cha[3]); c.set(12, 3, dw[0])
    c.set(3, 4, dw[0]); c.set(4, 4, cha[3]); c.hline(5, 10, 4, cha[6]); c.set(11, 4, cha[2]); c.set(12, 4, dw[0])
    c.set(4, 5, dw[1]); c.hline(5, 10, 5, cha[4]); c.set(11, 5, dw[1])
    c.hline(5, 10, 6, dw[1])

    # --- BEAST 1 (y=6..13): Horned Aurochs / Prehistoric Bull ---
    left_horn = [
        (1, 4, crm[6]), (0, 5, dw[0]), (1, 5, crm[6]), (2, 5, crm[5]),
        (0, 6, dw[0]), (1, 6, crm[5]), (2, 6, crm[4]), (3, 6, crm[3]),
        (1, 7, dw[0]), (2, 7, dw[1]), (3, 7, crm[3]),
    ]
    right_horn = [
        (14, 4, crm[5]), (13, 5, crm[4]), (14, 5, crm[5]), (15, 5, dw[0]),
        (12, 6, crm[3]), (13, 6, crm[3]), (14, 6, crm[4]), (15, 6, dw[0]),
        (12, 7, crm[2]), (13, 7, dw[1]), (14, 7, dw[0]),
    ]
    for hx, hy, hc in left_horn + right_horn:
        c.set(hx, hy, hc)
    c.hline(4, 11, 7, cha[5])
    c.set(5, 8, crm[5]); c.set(6, 8, dw[0]); c.set(9, 8, dw[0]); c.set(10, 8, crm[4])
    c.hline(5, 10, 9, cha[6])
    c.hline(5, 10, 10, cha[5]); c.set(6, 10, dw[0]); c.set(9, 10, dw[0])
    c.set(7, 11, yel[5]); c.set(8, 11, yel[4])
    c.hline(4, 11, 12, dw[1])

    # --- BEAST 2 (y=13..23): Woolly Mammoth ---
    c.hline(4, 11, 13, wood[4])
    c.hline(4, 11, 14, wood[3])
    c.set(5, 15, crm[6]); c.set(6, 15, dw[0]); c.set(9, 15, dw[0]); c.set(10, 15, crm[5])
    mammoth_tusks = [
        (3, 17, crm[4]), (2, 18, crm[5]), (1, 18, crm[6]), (1, 17, crm[6]), (0, 17, dw[0]),
        (2, 19, crm[4]), (3, 19, crm[3]), (1, 19, dw[0]), (2, 20, dw[0]),
        (12, 17, crm[3]), (13, 18, crm[4]), (14, 18, crm[5]), (14, 17, crm[5]), (15, 17, dw[0]),
        (13, 19, crm[3]), (12, 19, crm[2]), (14, 19, dw[0]), (13, 20, dw[0]),
    ]
    for tx, ty, tc in mammoth_tusks:
        c.set(tx, ty, tc)
    for ty in range(16, 23):
        c.set(6, ty, dw[1])
        c.set(7, ty, wood[5] if ty % 2 == 0 else wood[3])
        c.set(8, ty, wood[3] if ty % 2 == 0 else wood[2])
        c.set(9, ty, dw[0])
    c.hline(4, 11, 23, straw[3])

    # --- BEAST 3 (y=24..33): Carnosaur / Reptile Jaw ---
    for ry in range(24, 33):
        c.set(4, ry, moss[4]); c.set(5, ry, moss[3])
        c.set(6, ry, moss[3]); c.set(7, ry, moss[2])
        c.set(8, ry, moss[2]); c.set(9, ry, moss[1])
        c.set(10, ry, moss[1])
    c.set(2, 25, dw[0]); c.set(3, 25, red[4])
    c.set(13, 25, dw[0]); c.set(12, 25, red[2])
    c.set(5, 26, org[5]); c.set(6, 26, dw[0]); c.set(9, 26, dw[0]); c.set(10, 26, org[4])
    c.hline(5, 10, 28, moss[4])
    c.hline(4, 11, 29, red[2])
    for tx in (5, 7, 9):
        c.set(tx, 29, crm[6])
        c.set(tx + 1, 30, crm[5])
    c.hline(4, 11, 31, moss[2])
    c.hline(4, 11, 32, dw[1])

    # --- BEAST 4 (y=33..43): Cave Bear / Great Boar Guardian Base ---
    c.set(2, 33, dw[0]); c.set(3, 33, cha[4]); c.set(2, 34, dw[0]); c.set(3, 34, cha[3])
    c.set(13, 33, dw[0]); c.set(12, 33, cha[2]); c.set(13, 34, dw[0]); c.set(12, 34, cha[1])
    c.hline(4, 11, 34, cha[5])
    c.set(5, 35, yel[5]); c.set(6, 35, dw[0]); c.set(9, 35, dw[0]); c.set(10, 35, yel[4])
    c.hline(6, 9, 36, cha[6])
    c.set(7, 37, dw[0]); c.set(8, 37, dw[0])
    c.set(4, 38, crm[6]); c.set(5, 39, crm[5]); c.hline(6, 9, 38, red[2]); c.set(10, 39, crm[4]); c.set(11, 38, crm[5])
    for px in (4, 5, 6):
        c.set(px, 40, cha[5]); c.set(px, 41, crm[5] if px != 5 else cha[3])
    for px in (9, 10, 11):
        c.set(px, 40, cha[3]); c.set(px, 41, crm[4] if px != 10 else cha[2])

    # Lashed rope & wedged fieldstone base (y=42..45)
    c.hline(3, 12, 42, straw[4]); c.set(10, 42, straw[2]); c.set(11, 42, straw[1])
    for x in range(2, 14):
        c.set(x, 43, stone[0] if x in (2, 13) else (stone[3] if x <= 7 else stone[2]))
        c.set(x, 44, stone[0] if x in (2, 13) else (stone[2] if x <= 7 else stone[1]))
    c.hline(3, 12, 45, stone[0])

    c.save("ph-totem-b")


# ---------------------------------------------------------------------------
# 7. ph-tree-fern (32x64) — 나무고사리(가는 줄기 + 우산 잎)
# ---------------------------------------------------------------------------
def make_tree_fern() -> None:
    c = Canvas(32, 64)
    kuro = R["kuro"]
    dw = R["darkwood"]
    wood = R["wood"]
    cha = R["cha"]
    fol = R["foliage"]
    grn = R["green"]

    # Grounded contact shadow under fibrous root mound
    c.ellipse_fill(16.5, 60.0, 7.5, 2.3, kuro[0])

    # Slender slightly curved fibrous tree-fern trunk (y=16..60)
    for y in range(16, 61):
        t = (y - 16) / 44.0
        cx = 15.6 + 1.1 * math.sin(t * 3.0)
        half_w = 1.9 + 0.6 * t + (2.8 * ((y - 52) / 8.0) ** 1.5 if y > 52 else 0.0)
        x0 = int(round(cx - half_w))
        x1 = int(round(cx + half_w))
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                col = dw[0]
            else:
                scar = ((x + y) % 3 == 0) and ((x - y) % 3 == 0)
                if scar:
                    col = cha[4] if x <= cx else wood[2]
                elif x < cx - 0.3:
                    col = wood[4] if y % 2 == 0 else cha[3]
                elif x <= cx + 0.6:
                    col = wood[2]
                else:
                    col = dw[1]
            c.set(x, y, col)

    # Small mossy root tufts & baby curled fern shoot at the trunk base (y=54..60)
    for bx, by, bc in [
        (11, 58, fol[3]), (12, 57, grn[4]), (12, 58, fol[4]),
        (19, 58, fol[2]), (20, 58, fol[3]), (20, 59, fol[1]),
        (10, 55, grn[4]), (10, 54, grn[5]), (11, 54, grn[4]), (11, 56, fol[3]),
    ]:
        c.set(bx, by, bc)

    def draw_frond(
        x0: float,
        y0: float,
        x_ctrl: float,
        y_ctrl: float,
        x1: float,
        y1: float,
        pinna_len: float,
        pinna_dir_y: float,
        tone: int,
    ) -> None:
        steps = 30
        pts = []
        for i in range(steps + 1):
            t = i / steps
            u = 1.0 - t
            px = u * u * x0 + 2 * u * t * x_ctrl + t * t * x1
            py = u * u * y0 + 2 * u * t * y_ctrl + t * t * y1
            pts.append((px, py, t))

        for i in range(2, len(pts) - 1, 2):
            px, py, t = pts[i]
            tx = pts[min(len(pts) - 1, i + 1)][0] - pts[max(0, i - 1)][0]
            ty = pts[min(len(pts) - 1, i + 1)][1] - pts[max(0, i - 1)][1]
            mag = max(0.001, math.hypot(tx, ty))
            nx, ny = -ty / mag, tx / mag
            envelope = math.sin(math.pi * min(0.95, max(0.14, t)))
            plen = max(1.3, pinna_len * envelope)

            for side in (-1, 1):
                sx = nx * side * 0.85
                sy = ny * side * 0.65 + pinna_dir_y * 0.45
                psteps = max(2, int(plen * 2))
                for s in range(1, psteps + 1):
                    f = s / psteps
                    lx = int(round(px + sx * plen * f))
                    ly = int(round(py + sy * plen * f))
                    if tone == 0:
                        col = fol[1] if f > 0.65 else (fol[2] if side < 0 else fol[3])
                    elif tone == 1:
                        col = fol[2] if f > 0.75 else (fol[4] if side < 0 or ly < 14 else fol[3])
                    else:
                        col = fol[3] if f > 0.8 else (grn[4] if (ly <= 15 and lx <= 20) else fol[5])
                    c.set(lx, ly, col)
                    if f > 0.5 and c.get(lx, ly + 1)[3] == 0:
                        c.set(lx, ly + 1, fol[0] if tone == 0 else fol[1])

        for px, py, t in pts:
            ix, iy = int(round(px)), int(round(py))
            if tone == 0:
                rcol = fol[3] if t < 0.7 else fol[2]
            elif tone == 1:
                rcol = grn[3] if t < 0.6 else fol[4]
            else:
                rcol = grn[5] if t < 0.55 else grn[4]
            c.set(ix, iy, rcol)

    cx, cy = 15.5, 13.5

    # Wide spreading 3/4 umbrella crown of pinnate fern fronds
    draw_frond(cx, cy, 10, 5, 4, 7, 3.1, -0.15, tone=0)
    draw_frond(cx, cy, 21, 5, 27, 7, 3.1, -0.15, tone=0)
    draw_frond(cx, cy, 15.5, 4, 15.5, 4, 3.3, -0.1, tone=0)
    draw_frond(cx, cy, 5, 7, 1, 11, 3.3, 0.2, tone=0)
    draw_frond(cx, cy, 26, 7, 30, 11, 3.3, 0.2, tone=0)

    # Wide lateral umbrella fronds
    draw_frond(cx, cy, 5, 10, 0, 16, 3.7, 0.45, tone=1)
    draw_frond(cx, cy, 26, 10, 31, 16, 3.7, 0.45, tone=1)
    draw_frond(cx, cy, 8, 8, 2, 13, 3.4, 0.25, tone=1)
    draw_frond(cx, cy, 23, 8, 29, 13, 3.4, 0.25, tone=1)

    # Front-arching sunlit & drooping umbrella fronds
    draw_frond(cx, cy, 7, 14, 2, 23, 3.5, 0.65, tone=2)
    draw_frond(cx, cy, 24, 14, 29, 23, 3.5, 0.65, tone=1)
    draw_frond(cx, cy, 11, 17, 8, 26, 3.1, 0.75, tone=2)
    draw_frond(cx, cy, 20, 17, 23, 26, 3.1, 0.75, tone=2)
    draw_frond(cx, cy, 15.5, 18, 15.5, 25, 2.7, 0.7, tone=2)

    bright_set = {grn[4], grn[5], fol[5]}
    to_outline = []
    for y in range(1, 31):
        for x in range(0, 32):
            if c.get(x, y) in bright_set:
                if c.get(x, y - 1)[3] == 0:
                    to_outline.append((x, y - 1, fol[1]))
                if c.get(x, y + 1)[3] == 0:
                    to_outline.append((x, y + 1, fol[0]))
    for ox, oy, oc in to_outline:
        c.set(ox, oy, oc)

    # Asymmetric coiled emerald-lime fiddlehead crozier sprout in center rosette (no symmetric eye-dots!)
    croziers = [
        (15, 14, cha[3]), (16, 14, wood[2]),
        (15, 13, cha[4]), (14, 12, grn[4]), (14, 11, grn[5]), (15, 11, grn[4]),
        (16, 13, grn[3]), (17, 12, fol[5]), (18, 11, grn[4]),
        (15, 10, grn[5]), (16, 9, grn[4]),
    ]
    for fx, fy, fc in croziers:
        c.set(fx, fy, fc)

    c.save("ph-tree-fern")


# ---------------------------------------------------------------------------
# 8. ph-vent (16x16) — 증기 구멍(화산 김)
# ---------------------------------------------------------------------------
def make_vent() -> None:
    c = Canvas(16, 16)
    kuro = R["kuro"]
    asp = R["asphalt"]
    stone = R["stone"]
    yel = R["yellow"]
    red = R["red"]
    org = R["orange"]
    cw = R["coolwhite"]
    wht = R["white"]

    # Grounded asymmetric rock contact shadow
    c.hline(2, 14, 14, kuro[0])
    c.hline(4, 13, 15, kuro[0])

    # Craggy asymmetric basalt & sulfur-crusted fumarole rock mound (y=7..14)
    cone_rows = {
        7: (5, 10),
        8: (3, 12),
        9: (3, 13),
        10: (2, 13),
        11: (2, 14),
        12: (1, 14),
        13: (1, 13),
        14: (3, 12),
    }
    for y, (x0, x1) in cone_rows.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 14:
                col = kuro[0] if y >= 13 else asp[0]
            elif y <= 8:
                col = stone[3] if x <= 8 else stone[2]
            elif x <= 5:
                col = stone[4] if (y == 10 and x == 4) else (stone[3] if y <= 11 else stone[2])
            elif x <= 9:
                col = stone[2] if y <= 11 else asp[2]
            else:
                col = asp[2] if y <= 10 else asp[1]
            c.set(x, y, col)

    # Craggy side boulder facet notches so base feels organic rocky basalt
    c.set(6, 13, asp[0])
    c.set(10, 12, asp[0])
    c.set(2, 13, stone[1])

    # Sulfur mineral crust spots around the rim
    for sx, sy, sc in [
        (4, 9, yel[4]), (4, 10, yel[3]), (11, 9, yel[3]), (12, 10, yel[2]),
        (5, 11, yel[4]), (10, 11, yel[2]),
    ]:
        c.set(sx, sy, sc)

    # 3/4 Elliptical glowing fumarole throat opening (y=8..10, x=5..10)
    c.hline(5, 10, 8, asp[0])
    c.hline(5, 10, 9, red[2])
    c.hline(6, 9, 9, org[4])
    c.set(7, 9, yel[5]); c.set(8, 9, org[5])
    c.hline(6, 9, 10, red[3])
    c.set(6, 11, stone[3]); c.set(7, 11, stone[4]); c.set(8, 11, stone[3]); c.set(9, 11, stone[2])

    # Billowing volcanic steam plume rising from the vent throat (y=0..8, binary alpha 255)
    steam = [
        (7, 8, cw[4]), (8, 8, cw[3]),
        (6, 7, cw[3]), (7, 7, wht[5]), (8, 7, cw[4]), (9, 7, cw[2]),
        (5, 6, cw[2]), (6, 6, wht[5]), (7, 6, wht[6]), (8, 6, cw[4]), (9, 6, cw[2]),
        (4, 5, cw[2]), (5, 5, wht[5]), (6, 5, wht[6]), (7, 5, wht[5]), (8, 5, cw[4]), (9, 5, cw[3]), (10, 5, cw[1]),
        (5, 4, wht[5]), (6, 4, wht[6]), (7, 4, cw[4]), (8, 4, cw[3]), (9, 4, cw[2]),
        (6, 3, cw[3]), (7, 3, wht[5]), (8, 3, wht[6]), (9, 3, cw[4]), (10, 3, cw[2]),
        (7, 2, wht[5]), (8, 2, wht[6]), (9, 2, cw[4]), (10, 2, cw[3]), (11, 2, cw[1]),
        (8, 1, wht[5]), (9, 1, cw[4]), (10, 1, cw[2]),
        (5, 1, cw[4]), (6, 0, wht[5]), (7, 0, cw[3]),
    ]
    for sx, sy, sc in steam:
        c.set(sx, sy, sc)

    c.save("ph-vent")


# ---------------------------------------------------------------------------
# 9. ph-volcano-s (80x64) — 작은 화산 언덕(빛나는 분화구)
# ---------------------------------------------------------------------------
def make_volcano_s() -> None:
    c = Canvas(80, 64)
    kuro = R["kuro"]
    asp = R["asphalt"]
    stone = R["stone"]
    soil = R["soil"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    brick = R["brick"]
    fol = R["foliage"]
    cw = R["coolwhite"]
    wht = R["white"]
    crm = R["cream"]

    # Grounded contact shadow skirt around the base (y=53..62)
    c.ellipse_fill(41.0, 56.8, 37.5, 6.0, kuro[0])

    # Volcanic cone geometry with 6 craggy radial basalt ridges & gullies
    cone_pixels: set[tuple[int, int]] = set()
    slope_info: dict[tuple[int, int], tuple[float, float]] = {}

    for y in range(8, 61):
        for x in range(2, 78):
            inside = False
            best_h = -1.0
            best_ang = 0.0
            for hi in range(0, 45):
                h = hi / 44.0
                cy = 52.5 - h * 36.5
                rx = 35.8 * (1.0 - 0.50 * (h ** 0.85))
                ry = 9.0 * (1.0 - 0.20 * h)
                dx = x - 39.5
                dy = y - cy
                ang = math.atan2(dy / max(ry, 1.0), dx / max(rx, 1.0))
                # Craggy rocky shoulder steps along the left & right flanks so outer slope is jagged rock, not ruler-straight
                shoulder = 0.065 * math.sin(h * 10.5 + (0.0 if dx < 0 else 1.7)) * (1.0 - 0.4 * abs(math.sin(ang)))
                rib = (
                    0.075 * math.cos(ang * 6.0 + 0.4)
                    + 0.045 * math.sin(ang * 11.0 - h * 1.8)
                    + 0.03 * math.cos(ang * 3.0 - 0.9)
                ) * (1.0 - 0.30 * h) + shoulder
                dist2 = (dx / (rx * (1.0 + rib))) ** 2 + (dy / (ry * (1.0 + rib))) ** 2
                if dist2 <= 1.0:
                    inside = True
                    if h > best_h:
                        best_h = h
                        best_ang = ang
            if inside:
                cone_pixels.add((x, y))
                slope_info[(x, y)] = (best_h, best_ang)

    # Render craggy radial basalt spurs & faceted volcanic rock (zero horizontal contour bands, zero abrupt brown patch!)
    for (x, y) in cone_pixels:
        is_edge = any((x + dx, y + dy) not in cone_pixels for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if is_edge:
            c.set(x, y, kuro[0] if y >= 46 or x >= 50 else asp[0])
            continue

        h, ang = slope_info[(x, y)]
        nx = math.cos(ang)
        ny = math.sin(ang)
        # Radial ridge normal perturbation so each of the 6 volcanic spurs has a sunlit NW facet & shadowed SE facet!
        ridge_wave = math.cos(ang * 6.0 + 0.4)
        ridge_slope = -math.sin(ang * 6.0 + 0.4) * 0.28
        light = (-0.72 * nx - 0.42 * ny) + ridge_slope + 0.10 * ridge_wave

        # Discrete rocky crag pockets (3x2 block facets, not horizontal lines)
        facet = ((x // 3 + y // 2 + int(ridge_wave * 2)) % 4 == 0)

        if ridge_wave < -0.58:
            # Deep radial erosion gully
            col = asp[1] if light > 0.05 else kuro[1]
        elif light > 0.44:
            col = stone[4] if facet else stone[3]
        elif light > 0.16:
            col = stone[3] if facet else stone[2]
        elif light > -0.14:
            col = asp[3] if facet else asp[2]
        elif light > -0.42:
            col = asp[2] if facet else asp[1]
        else:
            col = asp[1] if facet else kuro[1]

        c.set(x, y, col)

    # Chunky overlapping basalt boulder skirt around the entire lower base (y=47..60)
    boulders = [
        (9, 50, 4, 3), (14, 53, 5, 3), (21, 56, 6, 3), (29, 58, 5, 3),
        (42, 58, 5, 3), (51, 58, 6, 3), (60, 56, 6, 3), (67, 53, 5, 3), (72, 49, 4, 3),
    ]
    for bx, by, brx, bry in boulders:
        for yy in range(by - bry, by + bry + 1):
            for xx in range(bx - brx, bx + brx + 1):
                d = ((xx - bx) / brx) ** 2 + ((yy - by) / bry) ** 2
                if d <= 1.0:
                    if d > 0.70:
                        c.set(xx, yy, kuro[0] if yy >= by else asp[0])
                    elif xx <= bx and yy <= by:
                        c.set(xx, yy, stone[3] if bx < 42 else asp[3])
                    else:
                        c.set(xx, yy, asp[2] if bx < 42 else asp[1])

    # Prehistoric emerald moss tufts on cool outer base boulders
    for mx, my in [(9, 49), (15, 52), (22, 55), (61, 55), (68, 52)]:
        c.set(mx, my, fol[4]); c.set(mx + 1, my, fol[3]); c.set(mx, my + 1, fol[2])

    # --- 3/4 GLOWING SUMMIT CALDERA (x=21..58, y=8..23) ---
    for y in range(7, 25):
        for x in range(21, 59):
            dx = (x - 39.5) / 17.5
            dy = (y - 15.5) / 7.5
            r2 = dx * dx + dy * dy
            if 0.73 <= r2 <= 1.10:
                if 36 <= x <= 43 and y >= 20:
                    continue
                if r2 >= 0.96 and y <= 14:
                    c.set(x, y, asp[0])
                elif y <= 14:
                    c.set(x, y, stone[4] if x < 40 else stone[2])
                else:
                    c.set(x, y, soil[3] if x < 39 else asp[2])

    # Inner north cliff wall + bubbling molten magma pool inside caldera
    for y in range(9, 22):
        for x in range(24, 56):
            dx = (x - 39.5) / 14.6
            dy = (y - 15.6) / 5.7
            if dx * dx + dy * dy <= 1.0:
                if y <= 12 + int(1.2 * (dx * dx)):
                    if y <= 10:
                        c.set(x, y, soil[0] if x > 38 else brick[0])
                    elif y == 11:
                        c.set(x, y, brick[2] if (x % 3 != 0) else red[1])
                    else:
                        c.set(x, y, red[2] if (x % 2 == 0) else brick[2])
                else:
                    md = math.hypot((x - 39.5) / 13.0, (y - 16.8) / 4.3)
                    if md < 0.35:
                        c.set(x, y, yel[5] if (x + y) % 3 != 0 else org[5])
                    elif md < 0.64:
                        c.set(x, y, org[5] if (x * 2 + y) % 4 != 0 else org[4])
                    elif md < 0.86:
                        c.set(x, y, org[3] if (x + y) % 2 == 0 else red[3])
                    else:
                        c.set(x, y, red[2])

    # Dark floating basalt crust islands + bright bubbling magma blisters in crater
    for cx_i, cy_i in [(32, 16), (33, 16), (46, 17), (47, 17), (46, 18)]:
        c.set(cx_i, cy_i, brick[0])
    for bx_i, by_i in [(36, 15), (42, 16), (39, 18), (35, 18)]:
        c.set(bx_i, by_i, crm[6])

    # --- OVERFLOWING MOLTEN LAVA STREAM & COOLING PAHOEHOE LEVEES ---
    def paint_lava_channel(pts: list[tuple[float, float, float]]) -> None:
        for pass_id in (0, 1, 2):
            for i in range(len(pts) - 1):
                x0, y0, w0 = pts[i]
                x1, y1, w1 = pts[i + 1]
                steps = max(2, int(max(abs(x1 - x0), abs(y1 - y0)) * 2))
                for s in range(steps + 1):
                    t = s / steps
                    cx = x0 + (x1 - x0) * t
                    cy = y0 + (y1 - y0) * t
                    hw = w0 + (w1 - w0) * t
                    rad = hw + (1.7 if pass_id == 0 else (0.7 if pass_id == 1 else -0.35))
                    if rad <= 0:
                        continue
                    ir = int(math.ceil(rad))
                    for dy in range(-ir, ir + 1):
                        for dx in range(-ir, ir + 1):
                            if math.hypot(dx, dy) <= rad:
                                px, py = int(round(cx + dx)), int(round(cy + dy))
                                if pass_id == 0:
                                    c.set(px, py, brick[0] if (px + py) % 2 == 0 else red[1])
                                elif pass_id == 1:
                                    c.set(px, py, red[3] if py < 46 else red[2])
                                else:
                                    c.set(px, py, yel[5] if (py < 35 and abs(dx) < 0.7) else org[4])

    paint_lava_channel([
        (39.5, 20.0, 2.4),
        (39.0, 26.0, 2.0),
        (37.5, 33.0, 1.8),
        (35.0, 41.0, 1.6),
        (34.0, 49.0, 1.4),
        (35.0, 55.0, 1.1),
    ])
    paint_lava_channel([
        (38.5, 32.0, 1.4),
        (42.5, 39.0, 1.3),
        (45.5, 46.0, 1.2),
        (46.5, 52.0, 0.9),
    ])

    for y in range(20, 28):
        c.set(39, y, yel[5])
        if y <= 24:
            c.set(40, y, org[5])

    # Two glowing thermal fissures on the flanks
    for fx, fy, fc in [
        (23, 30, red[2]), (22, 31, org[4]), (21, 32, org[3]), (21, 33, red[2]),
        (55, 28, red[2]), (56, 29, org[3]), (57, 30, red[3]), (57, 31, brick[1]),
    ]:
        c.set(fx, fy, fc)

    # Vertical billowing volcanic steam/ash plume rising from inside the caldera + detached upper puff!
    smoke_puffs = [
        (34.5, 11.2, 2.2, 1.5),
        (35.5, 8.8, 3.0, 1.9),
        (37.5, 6.2, 3.8, 2.2),
        (40.5, 3.8, 3.4, 2.0),
        (44.8, 2.2, 2.2, 1.3),
    ]
    smoke_mask: set[tuple[int, int]] = set()
    for scx, scy, srx, sry in smoke_puffs:
        for yy in range(max(1, int(scy - sry - 1)), int(scy + sry + 2)):
            for xx in range(int(scx - srx - 1), int(scx + srx + 2)):
                if ((xx - scx) / srx) ** 2 + ((yy - scy) / sry) ** 2 <= 1.0:
                    smoke_mask.add((xx, yy))
    for (xx, yy) in smoke_mask:
        if yy >= 10:
            col = org[4] if (xx + yy) % 2 == 0 else brick[4]
        elif (xx, yy + 1) not in smoke_mask and yy >= 7:
            col = brick[3] if xx <= 38 else stone[2]
        elif (xx, yy - 1) not in smoke_mask or xx <= 36:
            col = wht[4] if yy <= 5 else cw[4]
        else:
            col = cw[3] if yy <= 6 else stone[3]
        c.set(xx, yy, col)

    # Floating glowing volcanic ember sparks above the crater!
    for ex, ey, ec in [(31, 5, org[4]), (43, 7, yel[5]), (46, 5, org[5]), (29, 9, red[4])]:
        c.set(ex, ey, ec)

    c.save("ph-volcano-s")


# ---------------------------------------------------------------------------
# 10. ph-woodpile (32x16) — 장작더미 (chunky 3/4 stacked logs + lashed stakes)
# ---------------------------------------------------------------------------
def make_woodpile() -> None:
    c = Canvas(32, 16)
    kuro = R["kuro"]
    dw = R["darkwood"]
    wood = R["wood"]
    cedar = R["cedar"]
    cha = R["cha"]
    crm = R["cream"]
    yel = R["yellow"]
    straw = R["straw"]
    fol = R["foliage"]

    # Grounded contact shadow
    c.hline(2, 30, 14, kuro[0])
    c.hline(4, 29, 15, kuro[0])

    # Helper to draw one chunky 3/4 log (5px wide x 4px tall cut oval front + 6px receding sunlit bark cylinder!)
    def draw_chunky_log(x0: int, y_front: int, depth: int, variant: int) -> None:
        # x0..x0+4 (5px wide), front face y_front..y_front+3 (4px tall)
        bark_hi = wood[6] if variant == 0 else (cedar[5] if variant == 1 else cha[5])
        bark_mid = wood[5] if variant == 0 else (cedar[4] if variant == 1 else cha[4])
        bark_sh = wood[3] if variant == 0 else (cedar[2] if variant == 1 else cha[3])

        # 3/4 receding top bark cylinder (tilted gently up-left by 1px over depth)
        for d in range(depth, 0, -1):
            yy = y_front - d + 1
            shift = -1 if d >= 4 else 0
            lx = x0 + shift
            if d == depth:
                c.hline(lx + 1, lx + 3, yy, dw[1])
                continue
            c.set(lx, yy, wood[2])  # warm groove between adjacent logs
            c.set(lx + 1, yy, bark_hi if (d + x0) % 4 != 0 else bark_mid)
            c.set(lx + 2, yy, bark_hi if d >= 2 else bark_mid)
            c.set(lx + 3, yy, bark_mid if d <= 3 else bark_sh)
            c.set(lx + 4, yy, wood[1])

        # Clean 5x4 cut heartwood end-grain oval on the south front face!
        c.hline(x0 + 1, x0 + 3, y_front, wood[1])
        c.hline(x0 + 1, x0 + 3, y_front + 3, dw[0])
        for row_off in (1, 2):
            yy = y_front + row_off
            c.set(x0, yy, wood[1])
            c.set(x0 + 4, yy, dw[1])
            for ix in (1, 2, 3):
                if ix == 2 and row_off == 2:
                    col = cha[4]
                elif ix <= 2 and row_off == 1:
                    col = crm[5] if variant != 2 else yel[4]
                else:
                    col = cha[6] if variant == 0 else (cedar[5] if variant == 1 else yel[3])
                c.set(x0 + ix, yy, col)

    # Bottom tier: 4 chunky logs side-by-side (x=5, 10, 15, 20 -> spans x=5..24, y_front=10..13)
    for i, lx in enumerate([5, 10, 15, 20]):
        draw_chunky_log(lx, y_front=10, depth=5, variant=i % 3)

    # Middle tier: 3 chunky logs nested cleanly in the valleys (x=7, 12, 17 -> y_front=7..10)
    for i, lx in enumerate([7, 12, 17]):
        draw_chunky_log(lx, y_front=7, depth=5, variant=(i + 1) % 3)

    # Extra split log on right shoulder (x=21, y_front=7)
    draw_chunky_log(21, y_front=7, depth=5, variant=1)

    # Top tier: 3 chunky logs crowning the pile with bright sunlit 3/4 bark backs! (x=9, 14, 19 -> y_front=5..8, bark y=1..5)
    for i, lx in enumerate([9, 14, 19]):
        draw_chunky_log(lx, y_front=5, depth=5, variant=(i + 2) % 3)

    # Clean outer darkwood[0] silhouette outline around the log stack exterior only
    stack_pts = [(x, y) for y in range(0, 15) for x in range(1, 31) if c.get(x, y)[3] == 255 and c.get(x, y) != kuro[0]]
    stack_set = set(stack_pts)
    for x, y in stack_pts:
        for ox, oy in [(x - 1, y), (x + 1, y), (x, y - 1)]:
            if (ox, oy) not in stack_set and c.get(ox, oy)[3] == 0:
                c.set(ox, oy, dw[0])

    # Left & right upright driven wooden retaining stakes with vine lashing (x=3..4 and x=26..27)
    for sx in (3, 26):
        for y in range(4, 14):
            c.set(sx - 1, y, dw[0])
            c.set(sx, y, wood[4] if sx == 3 else wood[3])
            c.set(sx + 1, y, wood[2] if sx == 3 else dw[1])
            c.set(sx + 2, y, dw[0])
        # 3/4 cut top of stakes (y=3)
        c.set(sx - 1, 3, dw[0])
        c.set(sx, 3, crm[5])
        c.set(sx + 1, 3, cha[5])
        c.set(sx + 2, 3, dw[0])
        c.hline(sx, sx + 1, 2, dw[0])
        # Sinew/vine lashing band around each stake (y=8..9)
        c.set(sx, 8, straw[4]); c.set(sx + 1, 8, straw[2])
        c.set(sx, 9, straw[3]); c.set(sx + 1, 9, straw[1])

    # Tiny emerald moss tuft on left log & split kindling stick at bottom-right
    c.set(6, 8, fol[4]); c.set(7, 8, fol[3])
    c.set(28, 13, cha[6]); c.set(29, 13, cha[4])

    c.save("ph-woodpile")


def main() -> None:
    make_straw_bed()
    make_stump_stool()
    make_swamp_tree()
    make_torch()
    make_totem()
    make_totem_b()
    make_tree_fern()
    make_vent()
    make_volcano_s()
    make_woodpile()
    print("Generated 10 sprites in", OUT_DIR)


if __name__ == "__main__":
    main()
