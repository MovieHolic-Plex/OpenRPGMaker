#!/usr/bin/env python3
"""Gold-standard bespoke pixel-art generator for sengoku_edo-b03 (4 items).

Finale batch of sengoku_edo — Edo & Sengoku botanical trees:
  1. se-tree-maple      (48x48, 3x3): Momiji autumn temple maple (tiered palmate crimson/scarlet canopy)
  2. se-tree-pine-small (32x32, 2x2): Niwaki manicured garden dwarf pine (S-trunk, 5 cloud pads, keiseki rock)
  3. se-tree-pine       (48x48, 3x3): Kuromatsu castle black pine (gnarled fissured bark, layered needle plates)
  4. se-tree-willow     (48x48, 3x3): Shidare-yanagi moat weeping willow (3/4 multi-lobe fountain crown + flowing tresses)

Strictly locked to sengoku-edo.json (pv=0, av=0, pure_black=0).
Zero shared box templates or lollipop circles.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/sengoku-edo.json"
OUT_DIR = Path(__file__).resolve().parent / "sengoku_edo-b03_out"


def _load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = _load_ramps()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    """Bounds-safe RGBA pixel canvas locked strictly to sengoku-edo palette colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[tuple[int, int, int, int]]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]

    def px(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
            row = self.buf[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
            for y in range(ya, yb + 1):
                self.buf[y][x] = c

    def prune_isolated_specks(self) -> None:
        """Remove any accidental 1px disconnected floating islands outside main silhouette."""
        to_clear: list[tuple[int, int]] = []
        for y in range(self.h):
            for x in range(self.w):
                if self.buf[y][x][3] == 0:
                    continue
                # Keep ground fallen-leaf / shadow band untouched
                if y >= self.h - 8:
                    continue
                nbrs = 0
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        if dx == 0 and dy == 0:
                            continue
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < self.w and 0 <= ny < self.h and self.buf[ny][nx][3] > 0:
                            nbrs += 1
                if nbrs == 0:
                    to_clear.append((x, y))
        for x, y in to_clear:
            self.buf[y][x] = TRANSPARENT

    def save(self, path: Path) -> None:
        img = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.buf for px in row]
        img.putdata(flat)
        img.save(path)


def _hash2d(x: int, y: int, seed: int) -> int:
    n = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    n = ((n >> 13) ^ n) * 1274126177
    return ((n >> 16) ^ n) & 0xFFFF


# ==============================================================================
# 1. se-tree-maple (48x48, 3x3) — 단풍나무(붉은 잎 수관) / Momiji Autumn Maple
# ==============================================================================
def draw_se_tree_maple() -> Canvas:
    c = Canvas(48, 48)
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    mp = R["maple"]
    rd = R["red"]
    og = R["orange"]
    ak = R["aka"]
    ms = R["moss"]

    # 1) Grounded down-right canopy & root contact shadow (y=40..46)
    shadow_spans = [
        (40, 14, 33),
        (41, 10, 37),
        (42, 8, 39),
        (43, 7, 40),
        (44, 9, 39),
        (45, 12, 36),
        (46, 17, 31),
    ]
    for y, x0, x1 in shadow_spans:
        for x in range(x0, x1 + 1):
            if (x == x0 or x == x1) and ((x + y) % 2 == 1):
                continue
            c.px(x, y, ink[0])

    # 2) Palmate leaf-shelf sculptor (feathery 7-lobed maple serration + 3/4 shelf lighting)
    def _stamp_palmate_tuft(
        cx: int,
        cy: int,
        rx: int,
        ry: int,
        pal: list[tuple[int, int, int, int]],
        seed: int,
        light_bias: float = 0.0,
    ) -> None:
        for y in range(cy - ry - 2, cy + ry + 3):
            for x in range(cx - rx - 2, cx + rx + 3):
                dx = (x - cx) / max(1.0, float(rx))
                dy = (y - cy) / max(1.0, float(ry))
                ang = math.atan2(dy, dx)
                lobe = 0.14 * math.cos(ang * 7.0 + seed * 0.7) + 0.07 * math.sin(
                    ang * 11.0 - seed * 1.3
                )
                dist = math.sqrt(dx * dx + dy * dy)
                if dist > 1.0 + lobe:
                    continue

                h = (_hash2d(x // 2, y // 2, seed) % 100) / 100.0
                fine = (_hash2d(x, y, seed + 17) % 100) / 100.0
                lit = (
                    -0.46 * dx
                    - 0.68 * dy
                    + light_bias
                    + (h - 0.5) * 0.32
                    + (fine - 0.5) * 0.16
                )

                if dist > 0.85 + lobe and (dy > 0.16 or dx > 0.36):
                    col = pal[0]
                elif dy > 0.50 + lobe * 0.4:
                    col = pal[1] if lit > -0.22 else pal[0]
                elif lit > 0.54:
                    col = pal[5]
                elif lit > 0.24:
                    col = pal[4]
                elif lit > -0.05:
                    col = pal[3]
                elif lit > -0.32:
                    col = pal[2]
                else:
                    col = pal[1]
                c.px(x, y, col)

    # Deep rear burgundy foliage pocket behind forked limbs
    back_pal = [mp[0], mp[0], mp[1], mp[2], rd[2], mp[3]]
    _stamp_palmate_tuft(17, 17, 9, 6, back_pal, 11, -0.20)
    _stamp_palmate_tuft(29, 17, 10, 6, back_pal, 23, -0.22)
    _stamp_palmate_tuft(23, 22, 11, 6, back_pal, 31, -0.28)

    # 3) Graceful sinuous forked Momiji trunk & inner limbs
    trunk_rows = [
        (43, 17, 28),
        (42, 18, 27),
        (41, 19, 26),
        (40, 20, 25),
        (39, 20, 25),
        (38, 21, 25),
        (37, 21, 25),
        (36, 21, 25),
        (35, 21, 25),
        (34, 21, 24),
        (33, 20, 24),
        (32, 20, 24),
        (31, 20, 24),
        (30, 20, 24),
        (29, 20, 24),
        (28, 19, 25),
        (27, 18, 26),
    ]
    for y, x0, x1 in trunk_rows:
        w_span = x1 - x0
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                c.px(x, y, dw[0] if x == x1 else dw[1])
            else:
                rel = (x - x0) / max(1, w_span)
                if y <= 30:
                    c.px(x, y, dw[2] if rel < 0.45 else dw[1])
                elif rel < 0.35:
                    c.px(x, y, cd[3] if (y % 3 != 0) else wd[4])
                elif rel < 0.68:
                    c.px(x, y, wd[3] if ((x + y) % 4 != 0) else wd[2])
                else:
                    c.px(x, y, wd[1])

    # Flaring root toes & temple moss patches
    root_pixels = [
        (15, 43, dw[1]), (16, 43, wd[3]), (16, 44, dw[0]), (17, 44, wd[2]),
        (18, 44, cd[2]), (21, 44, dw[1]), (22, 44, wd[2]), (23, 44, dw[0]),
        (27, 43, wd[1]), (28, 43, dw[1]), (29, 44, dw[0]), (26, 44, wd[1]),
    ]
    for rx, ry, rc in root_pixels:
        c.px(rx, ry, rc)

    moss_pts = [
        (18, 42, ms[3]), (19, 42, ms[4]), (19, 43, ms[2]), (20, 43, ms[1]),
        (25, 42, ms[2]), (26, 42, ms[1]), (25, 43, ms[2]),
    ]
    for mx, my, mc in moss_pts:
        c.px(mx, my, mc)

    # Three forked limbs fanning out into layered maple shelves
    for step in range(9):
        lx = 19 - step
        ly = 27 - (step * 5) // 8
        c.px(lx, ly - 1, wd[3] if step < 5 else wd[2])
        c.px(lx, ly, wd[1])
        c.px(lx, ly + 1, dw[0])
    for step in range(10):
        rx = 25 + step
        ry = 27 - (step * 5) // 9
        c.px(rx, ry - 1, wd[2])
        c.px(rx, ry, dw[2])
        c.px(rx, ry + 1, dw[0])
    for step in range(8):
        ux = 22 - (step // 3)
        uy = 26 - step
        c.px(ux - 1, uy, wd[3])
        c.px(ux, uy, wd[1])
        c.px(ux + 1, uy, dw[0])

    # 4) Multi-tiered 3/4 Momiji crimson-scarlet leaf shelves ("붉은 잎 수관"!)
    # Rich crimson/vermilion dominant body with warm vermilion-amber sun-kissed highlights
    deep_crimson_pal = [mp[0], mp[1], mp[2], rd[2], mp[3], mp[4]]
    bright_scarlet_pal = [mp[0], mp[1], mp[2], mp[3], mp[4], mp[5]]
    sun_scarlet_pal = [mp[0], mp[2], rd[2], mp[3], mp[4], og[3]]

    _stamp_palmate_tuft(36, 24, 9, 5, deep_crimson_pal, 41, -0.08)
    _stamp_palmate_tuft(11, 23, 8, 5, bright_scarlet_pal, 53, 0.10)
    _stamp_palmate_tuft(23, 21, 8, 4, deep_crimson_pal, 67, -0.02)

    _stamp_palmate_tuft(34, 15, 10, 6, bright_scarlet_pal, 79, 0.02)
    _stamp_palmate_tuft(12, 14, 9, 6, sun_scarlet_pal, 83, 0.18)

    _stamp_palmate_tuft(28, 9, 9, 5, bright_scarlet_pal, 97, 0.08)
    _stamp_palmate_tuft(18, 8, 10, 6, sun_scarlet_pal, 109, 0.22)
    _stamp_palmate_tuft(23, 6, 8, 4, sun_scarlet_pal, 127, 0.18)

    # 5) Crisp sun-kissed vermilion/amber rim accents & branch-peek windows
    star_highlights = [
        (13, 4, og[4]), (14, 4, mp[5]), (13, 5, mp[5]),
        (17, 3, og[4]), (18, 3, mp[5]), (16, 4, ak[5]),
        (9, 10, og[4]), (10, 10, mp[5]), (8, 11, mp[4]),
        (6, 12, mp[5]), (5, 13, mp[4]),
        (7, 19, mp[5]), (8, 19, mp[4]), (6, 20, mp[3]),
        (22, 3, mp[5]), (23, 4, mp[5]), (21, 4, og[3]),
        (15, 11, mp[5]), (16, 11, mp[4]), (17, 12, mp[4]),
        (20, 16, mp[5]), (21, 16, mp[4]), (22, 17, mp[3]),
        (29, 11, mp[5]), (30, 11, mp[4]), (31, 12, mp[3]),
        (34, 19, mp[4]), (35, 19, mp[4]), (36, 20, mp[3]),
    ]
    for sx, sy, sc in star_highlights:
        c.px(sx, sy, sc)

    branch_peeks = [
        (17, 24, wd[2]), (18, 25, wd[3]), (18, 24, mp[0]), (16, 25, mp[0]),
        (26, 24, wd[1]), (27, 23, dw[2]), (26, 23, mp[0]), (28, 24, mp[0]),
    ]
    for bx, by, bc in branch_peeks:
        c.px(bx, by, bc)

    # 6) Scattered fallen crimson & vermilion maple leaves on ground shadow
    fallen_leaves = [
        (10, 42, mp[4]), (11, 42, mp[5]),
        (14, 44, og[3]),
        (29, 42, mp[4]), (30, 42, mp[3]),
        (34, 43, mp[5]),
        (37, 42, mp[3]),
        (22, 45, mp[4]),
    ]
    for fx, fy, fc in fallen_leaves:
        c.px(fx, fy, fc)

    c.prune_isolated_specks()
    return c


# ==============================================================================
# 2. se-tree-pine-small (32x32, 2x2) — 작은 소나무(정원 다듬은 솔) / Niwaki Pine
# ==============================================================================
def draw_se_tree_pine_small() -> Canvas:
    c = Canvas(32, 32)
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    ch = R["cha"]
    st = R["stone"]
    ms = R["moss"]
    fl = R["foliage"]
    gn = R["green"]
    md = R["midori"]

    # 1) Grounded contact shadow (y=25..30) uniting root mound + garden rock
    shadow_rows = [
        (25, 8, 26),
        (26, 5, 28),
        (27, 4, 29),
        (28, 5, 29),
        (29, 8, 27),
        (30, 12, 23),
    ]
    for y, x0, x1 in shadow_rows:
        for x in range(x0, x1 + 1):
            c.px(x, y, ink[0])

    # 2) Mossy garden mound bed (y=24..28, x=7..19)
    mound = [
        (24, 10, 17, [ms[2], ms[3], ms[4], ms[3], ms[2]]),
        (25, 8, 18, [ms[1], ms[3], ms[4], ms[3], ms[1]]),
        (26, 7, 18, [ms[0], ms[2], ms[3], ms[2], ms[1]]),
        (27, 8, 17, [ms[0], ms[1], ms[2], ms[1], ms[0]]),
        (28, 10, 15, [ms[0], ms[1], ms[0]]),
    ]
    for y, x0, x1, cols in mound:
        for x in range(x0, x1 + 1):
            idx = min(len(cols) - 1, ((x - x0) * len(cols)) // max(1, x1 - x0 + 1))
            c.px(x, y, cols[idx])

    # 3) Angular weathered Edo garden stone (keiseki 景石) at lower-right (x=18..27, y=22..27)
    # 3/4 flat top facet + dark granite diagonal fissure + lush moss cap (not a shiny round ball!)
    rock_pixels = [
        # Mossy top-left cap & 3/4 flat stone top plane
        (19, 22, ms[2]), (20, 22, ms[4]), (21, 22, st[3]), (22, 22, st[4]), (23, 22, st[3]), (24, 22, st[2]),
        (18, 23, st[1]), (19, 23, ms[3]), (20, 23, ms[3]), (21, 23, st[4]), (22, 23, st[3]), (23, 23, st[3]), (24, 23, st[2]), (25, 23, st[1]),
        # Sharp 1px 3/4 front bevel edge + vertical granite front faces
        (18, 24, st[0]), (19, 24, st[2]), (20, 24, ms[2]), (21, 24, st[3]), (22, 24, st[1]), (23, 24, st[2]), (24, 24, st[2]), (25, 24, st[1]), (26, 24, st[0]),
        (18, 25, st[0]), (19, 25, st[2]), (20, 25, st[2]), (21, 25, st[1]), (22, 25, st[2]), (23, 25, st[1]), (24, 25, st[1]), (25, 25, st[1]), (26, 25, st[0]),
        (18, 26, st[0]), (19, 26, st[1]), (20, 26, st[1]), (21, 26, st[2]), (22, 26, st[1]), (23, 26, st[1]), (24, 26, st[0]), (25, 26, st[0]), (26, 26, st[0]),
        (19, 27, st[0]), (20, 27, st[1]), (21, 27, st[1]), (22, 27, st[0]), (23, 27, st[0]), (24, 27, st[0]),
    ]
    for rx, ry, rc in rock_pixels:
        c.px(rx, ry, rc)

    # 4) Manicured cloud-pad sculptor
    def _niwaki_pad(cx: int, cy: int, rx: int, ry_top: int, ry_bot: int, seed: int, lit_boost: float = 0.0) -> None:
        for y in range(cy - ry_top - 1, cy + ry_bot + 2):
            for x in range(cx - rx - 1, cx + rx + 2):
                dx = (x - cx) / max(1.0, float(rx))
                if y <= cy:
                    dy = (y - cy) / max(1.0, float(ry_top))
                    tuft = 0.14 * ((_hash2d(x, cy, seed) % 3) - 1)
                    inside = (dx * dx + dy * dy) <= (1.0 + tuft)
                else:
                    dy = (y - cy) / max(1.0, float(ry_bot))
                    inside = (abs(dx) ** 2.4 + (dy ** 1.8)) <= 1.04
                if not inside:
                    continue

                n = ((_hash2d(x, y, seed + 5) % 100) / 100.0 - 0.5) * 0.24
                if y >= cy + ry_bot:
                    col = fl[0]
                elif y == cy + ry_bot - 1:
                    col = fl[1] if dx < 0.2 else fl[0]
                else:
                    lit = -0.45 * dx - 0.65 * ((y - cy) / max(1.0, float(ry_top))) + lit_boost + n
                    if abs(dx) > 0.84 and dx > 0:
                        col = fl[0]
                    elif abs(dx) > 0.84 and dx <= 0:
                        col = gn[1]
                    elif lit > 0.46:
                        col = gn[4]
                    elif lit > 0.18:
                        col = gn[3] if ((x + y) % 2 == 0) else fl[4]
                    elif lit > -0.10:
                        col = gn[2] if ((x ^ y) & 1) else fl[3]
                    else:
                        col = fl[2]
                c.px(x, y, col)

    # Back-center depth cloud pad BEHIND upper trunk (adds lush 3D garden pine depth!)
    _niwaki_pad(17, 11, 5, 2, 2, 11, -0.16)

    # 5) Sculpted S-curved Niwaki reddish-brown pine trunk & exposed branches
    trunk_rows = [
        (26, 11, 16),
        (25, 11, 16),
        (24, 12, 15),
        (23, 11, 15),
        (22, 11, 14),
        (21, 11, 14),
        (20, 11, 14),
        (19, 12, 15),
        (18, 13, 16),
        (17, 13, 16),
        (16, 14, 17),
        (15, 14, 17),
        (14, 14, 17),
        (13, 14, 17),
        (12, 14, 16),
        (11, 14, 16),
        (10, 14, 16),
        (9, 14, 16),
    ]
    for y, x0, x1 in trunk_rows:
        for x in range(x0, x1 + 1):
            if x == x0:
                c.px(x, y, dw[1])
            elif x == x1:
                c.px(x, y, dw[0])
            elif x == x0 + 1:
                c.px(x, y, ch[4] if (y % 2 == 0) else wd[4])
            else:
                c.px(x, y, ch[2] if (y % 2 == 0) else wd[2])

    branch_arms = [
        (10, 20, ch[3]), (9, 20, ch[3]), (8, 20, dw[1]),
        (10, 21, dw[0]), (9, 21, dw[0]),
        (17, 16, ch[3]), (18, 16, ch[3]), (19, 16, ch[2]), (20, 16, ch[2]),
        (17, 17, dw[0]), (18, 17, dw[0]), (19, 17, dw[0]), (20, 17, dw[0]),
        (13, 13, ch[3]), (12, 13, ch[3]), (11, 12, ch[2]), (10, 12, ch[3]),
        (13, 14, dw[0]), (12, 14, dw[0]), (11, 13, dw[0]),
    ]
    for bx, by, bc in branch_arms:
        c.px(bx, by, bc)

    # Foreground manicured horizontal cloud pads
    _niwaki_pad(8, 11, 5, 3, 2, 19, 0.12)
    _niwaki_pad(23, 15, 6, 3, 2, 37, 0.00)
    _niwaki_pad(7, 18, 5, 3, 2, 53, 0.08)
    _niwaki_pad(16, 6, 8, 4, 2, 71, 0.18)

    # 6) Crisp 1px upward pine-needle spikes on each cloud pad
    needle_tips = [
        (12, 2, gn[4]), (14, 2, gn[4]), (16, 2, md[5]), (18, 2, gn[3]), (20, 3, gn[3]),
        (10, 3, gn[4]), (15, 4, md[5]), (17, 4, gn[4]),
        (6, 8, gn[4]), (8, 8, md[5]), (10, 8, gn[3]),
        (5, 15, gn[4]), (7, 15, md[5]), (9, 15, gn[3]),
        (20, 12, gn[4]), (22, 12, gn[4]), (24, 12, gn[3]), (26, 13, gn[2]),
    ]
    for nx, ny, nc in needle_tips:
        c.px(nx, ny, nc)

    c.prune_isolated_specks()
    return c


# ==============================================================================
# 3. se-tree-pine (48x48, 3x3) — 흑송(구부러진 줄기 + 층진 잎 판) / Kuromatsu Pine
# ==============================================================================
def draw_se_tree_pine() -> Canvas:
    c = Canvas(48, 48)
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    st = R["stone"]
    ms = R["moss"]
    fl = R["foliage"]
    gn = R["green"]
    md = R["midori"]

    # 1) Wide castle-garden grounded shadow (y=40..46)
    shadow_spans = [
        (40, 12, 35),
        (41, 8, 39),
        (42, 6, 41),
        (43, 6, 42),
        (44, 8, 40),
        (45, 12, 37),
        (46, 17, 32),
    ]
    for y, x0, x1 in shadow_spans:
        for x in range(x0, x1 + 1):
            if (x == x0 or x == x1) and ((x + y) % 2 == 0):
                continue
            c.px(x, y, ink[0])

    # 2) Cloud-plate sculptor for majestic Kuromatsu
    def _kuromatsu_plate(
        cx: int,
        cy: int,
        rx: int,
        ry_top: int,
        ry_bot: int,
        seed: int,
        lit_bias: float = 0.0,
    ) -> None:
        for y in range(cy - ry_top - 2, cy + ry_bot + 2):
            for x in range(cx - rx - 2, cx + rx + 3):
                dx = (x - cx) / max(1.0, float(rx))
                if y <= cy:
                    dy = (y - cy) / max(1.0, float(ry_top))
                    ang = math.atan2(dy, dx)
                    spike = 0.13 * math.cos(ang * 9.0 + seed) + 0.06 * math.sin(ang * 15.0)
                    inside = (dx * dx + dy * dy) <= (1.0 + spike)
                else:
                    dy = (y - cy) / max(1.0, float(ry_bot))
                    ledge = 0.08 * math.cos(dx * 6.0 + seed)
                    inside = (abs(dx) ** 2.3 + (dy ** 1.7)) <= (1.05 + ledge)
                if not inside:
                    continue

                clump = ((_hash2d(x // 2, y, seed + 3) % 100) / 100.0 - 0.5) * 0.30
                needle = ((_hash2d(x, y, seed + 19) % 100) / 100.0 - 0.5) * 0.18
                if y >= cy + ry_bot:
                    col = fl[0]
                elif y >= cy + ry_bot - 1:
                    col = fl[1] if (dx < -0.1 and lit_bias >= 0) else fl[0]
                else:
                    lit = -0.42 * dx - 0.68 * ((y - cy) / max(1.0, float(ry_top))) + lit_bias + clump + needle
                    if abs(dx) > 0.86 and dx > 0.2:
                        col = fl[0]
                    elif lit > 0.50:
                        col = gn[4] if ((x + y) % 3 == 0) else fl[5]
                    elif lit > 0.24:
                        col = gn[3] if ((x + y) % 2 == 0) else fl[4]
                    elif lit > -0.04:
                        col = fl[3] if ((x ^ y) & 1) else gn[2]
                    elif lit > -0.28:
                        col = fl[2] if ((x + y) % 2 == 0) else gn[1]
                    else:
                        col = fl[1]
                c.px(x, y, col)

    # Deep rear interior pine volume behind trunk & boughs (eliminates sparse holes while keeping tiered plates!)
    _kuromatsu_plate(23, 14, 12, 5, 3, 7, -0.34)
    _kuromatsu_plate(18, 22, 9, 4, 2, 13, -0.36)
    _kuromatsu_plate(30, 20, 9, 4, 2, 29, -0.36)

    # 3) Heroic crooked Kuromatsu trunk with organic vertical-diagonal interlocking bark scales (zero zebra stripes!)
    trunk_profile = [
        (44, 16, 30),
        (43, 17, 29),
        (42, 18, 27),
        (41, 18, 26),
        (40, 17, 25),
        (39, 17, 24),
        (38, 16, 23),
        (37, 16, 23),
        (36, 15, 22),
        (35, 15, 22),
        (34, 15, 22),
        (33, 16, 22),
        (32, 16, 23),
        (31, 17, 24),
        (30, 18, 25),
        (29, 19, 26),
        (28, 20, 27),
        (27, 21, 27),
        (26, 21, 27),
        (25, 22, 27),
        (24, 22, 27),
        (23, 21, 26),
        (22, 21, 26),
        (21, 21, 25),
        (20, 21, 25),
        (19, 21, 25),
        (18, 21, 25),
        (17, 22, 25),
        (16, 22, 25),
        (15, 22, 25),
    ]
    for y, x0, x1 in trunk_profile:
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            if x == x0:
                c.px(x, y, dw[1])
            elif x == x1:
                c.px(x, y, dw[0])
            else:
                rel = (x - x0) / span
                # Organic 2x3 staggered bark plates (vertical/diagonal crevices)
                plate_h = _hash2d(x, y // 3, 61) % 100
                crevice = ((x - x0) == 3 and (y % 5 in (1, 2))) or (
                    (x - x0) == 5 and (y % 5 in (3, 4))
                )
                if y < 25:
                    # Upper trunk shaded under heavy pine tiers
                    c.px(x, y, dw[3] if rel < 0.4 else dw[1])
                elif crevice:
                    c.px(x, y, dw[1])
                elif rel < 0.34:
                    c.px(x, y, wd[4] if plate_h < 68 else st[2])
                elif rel < 0.68:
                    c.px(x, y, wd[3] if plate_h < 55 else wd[2])
                else:
                    c.px(x, y, wd[1] if plate_h < 70 else dw[1])

    # Grasping ancient root claws & organic asymmetric moss pockets (no horizontal moss bar!)
    roots = [
        # Left claw
        (13, 44, dw[1]), (14, 44, wd[3]), (15, 43, wd[4]), (15, 44, wd[3]),
        (14, 45, dw[0]), (15, 45, wd[2]), (16, 44, wd[3]), (17, 44, wd[2]),
        # Center claw ridge
        (20, 43, wd[3]), (21, 43, wd[4]), (21, 44, wd[3]), (21, 45, wd[2]),
        (22, 44, wd[2]), (22, 45, dw[1]), (23, 45, dw[0]),
        # Right claw
        (27, 43, wd[2]), (28, 43, wd[2]), (29, 44, wd[2]), (30, 44, wd[1]),
        (31, 44, dw[1]), (31, 45, dw[0]), (29, 45, dw[0]),
        # Asymmetric moss pockets nestled between root toes
        (18, 43, ms[3]), (19, 43, ms[2]), (18, 44, ms[2]), (19, 44, ms[1]),
        (25, 43, ms[2]), (26, 44, ms[2]), (25, 44, ms[1]),
    ]
    for rx, ry, rc in roots:
        c.px(rx, ry, rc)

    # Heavy gnarled horizontal boughs bridging out to the pine cloud plates
    for step in range(10):
        bx = 16 - step
        by = 33 - (step // 3)
        c.px(bx, by - 1, wd[4] if step < 6 else wd[3])
        c.px(bx, by, wd[2])
        c.px(bx, by + 1, dw[0])
    for step in range(12):
        bx = 27 + step
        by = 28 - (1 if step > 5 else 0)
        c.px(bx, by - 1, wd[3])
        c.px(bx, by, wd[1])
        c.px(bx, by + 1, dw[0])
    for step in range(11):
        bx = 21 - step
        by = 21 - (step // 5)
        c.px(bx, by - 1, wd[3])
        c.px(bx, by, wd[2])
        c.px(bx, by + 1, dw[0])
    for step in range(11):
        bx = 25 + step
        by = 17 - (step // 6)
        c.px(bx, by - 1, wd[2])
        c.px(bx, by, wd[1])
        c.px(bx, by + 1, dw[0])

    # 4) Eight layered horizontal Kuromatsu needle plates
    _kuromatsu_plate(10, 28, 8, 4, 2, 101, 0.08)
    _kuromatsu_plate(37, 26, 9, 4, 2, 113, -0.06)
    _kuromatsu_plate(12, 19, 10, 4, 2, 131, 0.14)
    _kuromatsu_plate(35, 16, 10, 4, 2, 149, 0.02)
    _kuromatsu_plate(24, 21, 8, 3, 2, 163, 0.05)
    _kuromatsu_plate(16, 11, 10, 4, 2, 179, 0.18)
    _kuromatsu_plate(31, 10, 9, 4, 2, 191, 0.08)
    _kuromatsu_plate(23, 6, 10, 4, 2, 211, 0.22)

    # 5) Hand-tuned radiating pine-needle cluster highlights
    needle_accents = [
        (18, 2, gn[4]), (20, 2, md[5]), (22, 2, gn[4]), (25, 2, gn[3]),
        (16, 3, gn[4]), (19, 4, md[5]), (21, 4, gn[4]),
        (10, 7, gn[4]), (12, 7, md[5]), (14, 7, gn[4]), (8, 8, gn[3]),
        (5, 16, gn[4]), (7, 15, md[5]), (9, 15, gn[4]), (11, 16, gn[3]),
        (5, 25, gn[4]), (7, 24, gn[4]), (9, 25, gn[3]),
        (28, 7, gn[4]), (30, 7, gn[3]),
        (32, 13, gn[3]), (34, 13, fl[4]),
        (34, 23, gn[3]), (36, 23, fl[4]),
    ]
    for nx, ny, nc in needle_accents:
        c.px(nx, ny, nc)

    c.prune_isolated_specks()
    return c


# ==============================================================================
# 4. se-tree-willow (48x48, 3x3) — 수양버들(강가, 늘어진 가지) / Shidare-yanagi
# ==============================================================================
def draw_se_tree_willow() -> Canvas:
    c = Canvas(48, 48)
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ms = R["moss"]
    md = R["midori"]
    lw = R["lawn"]
    fl = R["foliage"]

    # 1) Grounded riverbank contact shadow (y=41..46)
    shadow_spans = [
        (41, 11, 36),
        (42, 8, 39),
        (43, 7, 40),
        (44, 9, 39),
        (45, 13, 35),
        (46, 18, 30),
    ]
    for y, x0, x1 in shadow_spans:
        for x in range(x0, x1 + 1):
            if (x == x0 or x == x1) and ((x + y) % 2 == 1):
                continue
            c.px(x, y, ink[0])

    # 2) Rear shaded weeping willow curtain (curved tresses hanging BEHIND trunk for 3D hollow!)
    rear_tresses = [
        (9.5, 14, 35, -0.8),
        (12.0, 12, 38, -0.5),
        (14.5, 11, 36, -0.3),
        (17.0, 12, 34, 0.2),
        (19.0, 13, 31, 0.3),
        (28.0, 13, 32, 0.4),
        (30.5, 12, 35, 0.6),
        (33.0, 11, 37, 0.8),
        (35.5, 12, 39, 1.0),
        (38.0, 14, 36, 1.1),
    ]
    for x_top, y0, y1, drift in rear_tresses:
        length = max(1, y1 - y0)
        for y in range(y0, y1 + 1):
            t = (y - y0) / length
            cx = int(round(x_top + drift * (t ** 1.4)))
            c.px(cx, y, md[0] if (t > 0.72 or (y % 3 == 0)) else md[1])
            if t < 0.55:
                c.px(cx + 1, y, fl[0] if (y % 2 == 0) else md[0])

    # Deep shaded interior vault under the fountain crown (y=8..21, x=11..36)
    for y in range(8, 22):
        for x in range(11, 37):
            dx = (x - 23.5) / 12.5
            dy = (y - 14.5) / 6.5
            if dx * dx + dy * dy <= 1.0:
                c.px(x, y, md[0] if dy > -0.1 else md[1])

    # 3) Furrowed riverbank willow trunk (leaning gently left-to-right, seated inside weeping vault)
    trunk_rows = [
        (44, 16, 29),
        (43, 17, 28),
        (42, 18, 27),
        (41, 19, 26),
        (40, 20, 26),
        (39, 20, 26),
        (38, 20, 26),
        (37, 21, 26),
        (36, 21, 26),
        (35, 21, 26),
        (34, 21, 25),
        (33, 21, 25),
        (32, 21, 25),
        (31, 21, 25),
        (30, 21, 25),
        (29, 21, 25),
        (28, 21, 25),
        (27, 20, 26),
        (26, 20, 26),
        (25, 19, 27),
        (24, 19, 27),
    ]
    for y, x0, x1 in trunk_rows:
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            if x == x0:
                c.px(x, y, dw[1])
            elif x == x1:
                c.px(x, y, dw[0])
            else:
                rel = (x - x0) / span
                furrow = ((x * 3 + y) % 5 == 0)
                if y < 28:
                    c.px(x, y, dw[2] if rel < 0.5 else dw[1])
                elif furrow:
                    c.px(x, y, wd[2] if rel < 0.5 else wd[1])
                elif rel < 0.38:
                    c.px(x, y, cd[3] if (y % 3 != 0) else wd[4])
                elif rel < 0.72:
                    c.px(x, y, wd[3])
                else:
                    c.px(x, y, wd[1])

    # Connected flaring riverbank roots & mossy root toes (zero floating detached squares!)
    willow_roots = [
        (14, 44, dw[1]), (15, 44, wd[3]), (16, 43, wd[4]), (15, 45, dw[0]),
        (16, 45, wd[2]), (17, 44, wd[3]), (18, 44, ms[3]), (19, 44, ms[4]),
        (20, 44, ms[2]), (21, 45, wd[2]), (22, 45, dw[1]),
        (26, 44, ms[2]), (27, 44, ms[3]), (28, 44, wd[1]), (29, 44, wd[1]),
        (30, 45, dw[0]), (29, 45, dw[0]),
    ]
    for rx, ry, rc in willow_roots:
        c.px(rx, ry, rc)

    # Arching fountain limbs rising from trunk fork into the crown lobes
    for step in range(9):
        lx = 20 - step
        ly = 24 - int(6 * math.sin((step / 8.0) * (math.pi * 0.65)))
        c.px(lx, ly, wd[3] if step < 5 else wd[2])
        c.px(lx, ly + 1, dw[1])
        rx = 26 + step
        ry = 24 - int(6 * math.sin((step / 8.0) * (math.pi * 0.65)))
        c.px(rx, ry, wd[2])
        c.px(rx, ry + 1, dw[0])

    # 4) Sculpted Multi-Lobe 3/4 Fountain Crown (6 overlapping arching willow bough clusters, NOT a smooth oval!)
    def _willow_crown_lobe(cx: int, cy: int, rx: int, ry: int, seed: int, lit_bias: float) -> None:
        for y in range(cy - ry - 1, cy + ry + 2):
            for x in range(cx - rx - 1, cx + rx + 2):
                dx = (x - cx) / max(1.0, float(rx))
                dy = (y - cy) / max(1.0, float(ry))
                ang = math.atan2(dy, dx)
                leaf_bumpy = 0.12 * math.cos(ang * 8.0 + seed) + 0.06 * math.sin(ang * 13.0)
                dist = math.sqrt(dx * dx + dy * dy)
                if dist > 1.0 + leaf_bumpy:
                    continue

                clump = ((_hash2d(x // 2, y // 2, seed) % 100) / 100.0 - 0.5) * 0.28
                fine = ((_hash2d(x, y, seed + 23) % 100) / 100.0 - 0.5) * 0.14
                lit = -0.45 * dx - 0.62 * dy + lit_bias + clump + fine

                # Dark crease along lower-right under-arch of each crown lobe (separates lobes in 3/4!)
                if dist > 0.82 + leaf_bumpy and (dy > 0.28 or dx > 0.45):
                    col = md[1] if lit < -0.15 else md[2]
                elif lit > 0.50:
                    col = md[6] if ((x + y) % 3 != 0) else lw[5]
                elif lit > 0.24:
                    col = md[5] if ((x + y) % 2 == 0) else lw[4]
                elif lit > -0.02:
                    col = md[4] if ((x ^ y) & 1) else ms[4]
                elif lit > -0.26:
                    col = md[3]
                else:
                    col = md[2]
                c.px(x, y, col)

    # Layer back-to-front / outer-to-crown arching fountain lobes
    _willow_crown_lobe(35, 12, 7, 5, 17, -0.14)
    _willow_crown_lobe(12, 12, 7, 5, 31, 0.12)
    _willow_crown_lobe(30, 8, 8, 5, 47, 0.00)
    _willow_crown_lobe(16, 8, 8, 5, 61, 0.20)
    _willow_crown_lobe(24, 11, 8, 4, 79, 0.04)
    _willow_crown_lobe(23, 6, 8, 4, 97, 0.22)

    # 5) Flowing parabolic weeping tresses (organic irregular spacing + gentle river-breeze arc, zero barcode!)
    # Each tuple: (x_anchor, y_start, y_end, curve_dx, width_top, light_tier, seed)
    tresses = [
        # Left outer cascading waterfall of willow tresses (curving slightly outward then swaying right)
        (6.5, 13, 34, -1.2, 1, 2, 10),
        (8.5, 11, 39, -0.8, 2, 2, 20),
        (11.5, 10, 41, 0.6, 2, 2, 30),
        (14.0, 11, 37, 0.9, 1, 2, 40),
        (16.5, 12, 34, 0.7, 2, 1, 50),
        # Central front arching strands (short staggered fringe framing the upper trunk fork!)
        (19.5, 12, 27, 0.4, 1, 2, 60),
        (22.0, 13, 23, 0.3, 2, 1, 70),
        (25.0, 13, 25, 0.5, 1, 1, 80),
        (27.5, 12, 28, 0.7, 2, 1, 90),
        # Right flank cascading waterfall of willow tresses
        (30.5, 12, 35, 1.0, 2, 1, 100),
        (33.5, 11, 39, 1.3, 2, 0, 110),
        (36.0, 10, 41, 1.5, 2, 0, 120),
        (38.5, 12, 38, 1.4, 1, 0, 130),
        (41.0, 13, 34, 1.2, 1, 0, 140),
    ]

    for x_anc, y0, y1, cdx, w_top, tier, seed in tresses:
        length = max(1, y1 - y0)
        for y in range(y0, y1 + 1):
            t = (y - y0) / length
            # Smooth fountain arch outward at top + gentle breeze drift toward lower tip
            arc_x = x_anc + cdx * (math.sin(t * math.pi * 0.75) * 0.7 + (t ** 1.6) * 0.6)
            px_x = int(round(arc_x))

            # Delicate beaded willow tip gap near very bottom
            if y == y1 - 1 and (seed % 20 == 0):
                continue

            if tier == 2:
                if t < 0.26:
                    core = md[6] if ((y + seed) % 2 == 0) else lw[5]
                elif t < 0.60:
                    core = md[5] if ((y + seed) % 3 != 0) else lw[4]
                elif t < 0.85:
                    core = md[4]
                else:
                    core = md[3]
                shade = md[3] if t < 0.5 else md[2]
            elif tier == 1:
                if t < 0.25:
                    core = md[5]
                elif t < 0.58:
                    core = md[4] if ((y + seed) % 2 == 0) else ms[4]
                elif t < 0.85:
                    core = md[3]
                else:
                    core = md[2]
                shade = md[2] if t < 0.55 else md[1]
            else:
                if t < 0.25:
                    core = md[4]
                elif t < 0.58:
                    core = md[3]
                elif t < 0.85:
                    core = md[2]
                else:
                    core = fl[1]
                shade = md[1] if t < 0.55 else md[0]

            c.px(px_x, y, core)
            # Upper half of 2px-wide tresses has a shaded companion ribbon + occasional lance-leaf flick
            if w_top == 2 and t < 0.58:
                c.px(px_x + 1, y, shade)
            elif ((y + seed // 10) % 4 == 0) and t < 0.82:
                flick_dx = -1 if ((y // 4 + seed) % 2 == 0 and tier == 2) else 1
                c.px(px_x + flick_dx, y, shade)

    # 6) Crisp sunlit top-crown leaf-cluster highlights
    crown_highlights = [
        (14, 5, md[7]), (15, 5, md[6]), (13, 6, lw[5]),
        (19, 3, md[7]), (20, 3, md[6]), (18, 4, lw[5]),
        (22, 3, md[6]), (23, 4, md[6]),
        (9, 8, md[6]), (10, 8, lw[5]), (8, 9, md[5]),
    ]
    for hx, hy, hc in crown_highlights:
        c.px(hx, hy, hc)

    c.prune_isolated_specks()
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    sprites: dict[str, tuple[Canvas, int, int]] = {
        "se-tree-maple": (draw_se_tree_maple(), 48, 48),
        "se-tree-pine-small": (draw_se_tree_pine_small(), 32, 32),
        "se-tree-pine": (draw_se_tree_pine(), 48, 48),
        "se-tree-willow": (draw_se_tree_willow(), 48, 48),
    }
    for item_id, (canvas, exp_w, exp_h) in sprites.items():
        assert (canvas.w, canvas.h) == (exp_w, exp_h), (
            f"Size mismatch for {item_id}: {(canvas.w, canvas.h)} != {(exp_w, exp_h)}"
        )
        out_path = OUT_DIR / f"{item_id}.png"
        canvas.save(out_path)
        print(f"Wrote {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
