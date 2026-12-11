#!/usr/bin/env python3
"""Gold-standard bespoke pixel-art generator for desert_east-b01 (10 items).

Every sprite is individually hand-authored with bespoke non-boxy geometry,
clear 3/4 orthographic top-down depth (visible top plane / elliptical caps,
upper-left directional sunlight, material-keyed dark contours, grounded
bottom-right contact shadows), and authentic Arabian bazaar & desert oasis
materials (sun-baked sandstone, carved cedar, hammered brass, Persian carpets,
dyed linen, olive acacia foliage, and glazed turquoise zellige tiles).

Strictly uses colors from fable-city.json (pv=0), binary alpha 0/255 (av=0),
and zero pure black #000000 (pure_black=0).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "desert_east-b01_out"


def _load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden in {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = _load_ramps()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    """Bounds-safe RGBA pixel canvas locked strictly to fable-city palette colors."""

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

    def line(
        self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]
    ) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]
    ) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, c)

    def save(self, name: str) -> None:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        img = Image.new("RGBA", (self.w, self.h))
        flat = [c for row in self.buf for c in row]
        img.putdata(flat)
        img.save(OUT_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# 1. de-acacia (48x48) — 우산 아카시아 (Savanna / Oasis Umbrella Acacia)
# ---------------------------------------------------------------------------
def draw_acacia() -> None:
    c = Canvas(48, 48)
    ink = R["ink"]
    asph = R["asphalt"]
    wood = R["wood"]
    dwood = R["darkwood"]
    cedar = R["cedar"]
    moss = R["moss"]
    fol = R["foliage"]
    straw = R["straw"]
    stone = R["stone"]

    # Grounded wide dappled umbrella shadow shifted slightly bottom-right
    c.ellipse_fill(25.5, 41.5, 16.5, 4.2, ink[0])
    c.ellipse_fill(16.0, 41.0, 7.5, 2.8, ink[0])
    c.ellipse_fill(34.5, 41.8, 8.0, 2.8, ink[0])
    c.ellipse_fill(25.0, 41.2, 12.0, 2.6, asph[0])

    # Dry desert pebbles & savanna grass blades near root base
    for sx, sy, col in [
        (14, 41, stone[3]), (15, 41, stone[4]), (14, 42, stone[1]),
        (32, 42, stone[4]), (33, 42, stone[2]), (31, 43, stone[1]),
    ]:
        c.px(sx, sy, col)
    for gx, gy, gc in [
        (17, 39, straw[3]), (18, 38, straw[4]), (18, 39, straw[2]),
        (29, 40, straw[3]), (30, 39, straw[4]), (30, 40, straw[1]),
    ]:
        c.px(gx, gy, gc)

    # Buttress roots (y=38..42)
    root_rows = [
        (38, 21, 26),
        (39, 20, 27),
        (40, 19, 28),
        (41, 18, 29),
        (42, 19, 24),
    ]
    for ry, x0, x1 in root_rows:
        for x in range(x0, x1 + 1):
            if x == x0:
                c.px(x, ry, dwood[1])
            elif x == x1:
                c.px(x, ry, dwood[0])
            elif x <= x0 + 2:
                c.px(x, ry, cedar[3])
            elif x <= x0 + 4:
                c.px(x, ry, wood[4])
            else:
                c.px(x, ry, dwood[2])
    c.px(27, 42, dwood[1])
    c.px(28, 42, dwood[0])

    # Main leaning gnarled trunk (y=28..38)
    for y in range(28, 39):
        shift = 0 if y > 33 else -1
        x0 = 21 + shift
        x1 = 26 + shift
        for x in range(x0, x1 + 1):
            if x == x0:
                c.px(x, y, dwood[1])
            elif x == x0 + 1:
                c.px(x, y, cedar[4])
            elif x == x0 + 2:
                c.px(x, y, cedar[2] if (y % 3 == 0) else wood[4])
            elif x == x1 - 1:
                c.px(x, y, dwood[3])
            else:
                c.px(x, y, dwood[0])

    # Spreading wide Y-branches reaching out under the flat umbrella pads
    limbs = [
        (21, 29, 10, 20),
        (21, 30, 10, 21),
        (22, 28, 17, 17),
        (23, 28, 18, 17),
        (24, 29, 30, 18),
        (25, 29, 31, 18),
        (25, 31, 38, 21),
        (25, 32, 38, 22),
        (14, 22, 7, 18),
        (33, 22, 41, 18),
        (28, 22, 25, 16),
    ]
    for lx0, ly0, lx1, ly1 in limbs:
        c.line(lx0, ly0, lx1, ly1, wood[3])
        c.line(lx0, ly0 + 1, lx1, ly1 + 1, dwood[1])
    for bx, by in [
        (19, 27), (17, 25), (15, 23), (13, 21), (10, 19),
        (20, 24), (19, 21), (26, 26), (28, 23), (30, 20),
        (29, 29), (32, 26), (35, 23),
    ]:
        c.px(bx, by, cedar[4])

    # Organic leaf-clump builder (2-5px clustered leaf puffs, zero horizontal scanline striping!)
    def draw_umbrella_pad(cx: int, cy: int, rx: int, ry: int, tier: int) -> None:
        # Base pad silhouette with scalloped bottom mounds & flat savanna umbrella crown
        for y in range(cy - ry - 1, cy + ry + 2):
            for x in range(cx - rx - 2, cx + rx + 3):
                scallop = 0.22 * math.sin((x - cx) * 0.75 + tier * 1.4)
                ny_scale = 0.85 if y < cy else (1.12 + 0.12 * scallop)
                ny = (y - cy) / max(1.0, ry * ny_scale)
                nx = (x - cx) / max(1.0, float(rx))
                edge_jagger = 0.08 * math.cos(y * 1.6 + x * 0.6)
                d = nx * nx + ny * ny + edge_jagger
                if d <= 1.0:
                    # Cluster-modulated lighting (breaks up straight horizontal bands into 3-4px leaf puffs!)
                    puff = 0.26 * math.sin(x * 0.85 + cy * 1.1) + 0.14 * math.cos(x * 1.7 - y * 0.9)
                    lit_val = -ny - 0.22 * nx + puff
                    if d > 0.85:
                        col = moss[1] if (y < cy and x < cx + 4) else (fol[0] if tier == 0 else moss[0])
                    elif lit_val < -0.42:
                        col = fol[0] if tier == 0 else moss[0]
                    elif lit_val < -0.10:
                        col = fol[1] if tier == 0 else moss[1]
                    elif lit_val < 0.22:
                        col = moss[2] if tier == 0 else moss[3]
                    elif lit_val < 0.54:
                        col = moss[3] if tier == 0 else moss[4]
                    else:
                        col = moss[5] if tier >= 1 else moss[4]
                    c.px(x, y, col)

        # Hand-placed multi-pixel leaf cluster crowns & deep crevice pockets
        step = 5
        for clx in range(cx - rx + 3, cx + rx - 3, step):
            cy_off = ((clx * 7 + cy) % 2)
            # Rounded 3x2 sunlit leaf cluster puff
            if tier >= 1:
                hi = straw[4] if (tier == 2 and clx < cx + 2) else moss[5]
                mid = moss[4] if tier == 2 else moss[3]
                c.px(clx, cy - ry + 1 + cy_off, hi)
                c.px(clx + 1, cy - ry + 1 + cy_off, hi)
                c.px(clx - 1, cy - ry + 2 + cy_off, mid)
                c.px(clx, cy - ry + 2 + cy_off, moss[4])
                c.px(clx + 1, cy - ry + 2 + cy_off, fol[4] if (clx % 2 == 0) else mid)
            # Curved under-cluster shadow pocket
            py = cy + 1 - cy_off
            c.px(clx + 1, py, moss[1])
            c.px(clx + 2, py, fol[1])
            c.px(clx + 2, py + 1, moss[0])

    # Lower/rear horizontal acacia foliage pads (with airy savanna sky/branch gaps!)
    draw_umbrella_pad(10, 18, 8, 3, 0)
    draw_umbrella_pad(38, 19, 8, 3, 0)
    draw_umbrella_pad(23, 20, 8, 2, 0)

    # Mid-tier wide spreading umbrella wings
    draw_umbrella_pad(13, 13, 11, 3, 1)
    draw_umbrella_pad(34, 14, 11, 3, 1)

    # Upper flat-topped savanna crown table
    draw_umbrella_pad(23, 9, 15, 4, 2)
    draw_umbrella_pad(16, 7, 9, 3, 2)
    draw_umbrella_pad(30, 8, 9, 3, 2)

    # Crisp sun-bleached golden-olive crown highlights on upper-left flat umbrella table
    for sx, sy in [
        (11, 6), (12, 6), (15, 5), (16, 5), (20, 5), (21, 5),
        (25, 6), (26, 6), (8, 11), (9, 11), (29, 6),
    ]:
        c.px(sx, sy, straw[4] if sx < 23 else moss[5])

    # Hanging acacia seed pods under lower pads
    for px_x, px_y in [(8, 22), (16, 21), (31, 22), (41, 23)]:
        c.px(px_x, px_y, dwood[2])
        c.px(px_x, px_y + 1, cedar[2])

    c.save("de-acacia")


# ---------------------------------------------------------------------------
# 2. de-banner-pole (16x32) — 깃대(무늬 없는 천) (Plain Cloth Desert Banner Pole)
# ---------------------------------------------------------------------------
def draw_banner_pole() -> None:
    c = Canvas(16, 32)
    ink = R["ink"]
    cream = R["cream"]
    stone = R["stone"]
    wood = R["wood"]
    dwood = R["darkwood"]
    cedar = R["cedar"]
    brass = R["yellow"]
    copper = R["orange"]
    brick = R["brick"]
    aka = R["aka"]

    # Connected grounded contact shadow at base of plinth + cast banner shadow (y=29..31)
    c.hline(2, 10, 30, ink[0])
    c.hline(3, 9, 31, ink[0])
    c.hline(8, 12, 29, ink[0])

    # Carved sandstone weighted pedestal plinth (x=1..8, y=24..30) in 3/4 view
    # 3px-deep 3/4 octagonal/elliptical top cap (y=24..26)
    c.hline(2, 7, 24, stone[1])
    c.px(1, 25, stone[1])
    c.hline(2, 7, 25, cream[5])
    c.px(2, 25, cream[6])
    c.px(3, 25, cream[6])
    c.px(8, 25, stone[1])
    c.px(1, 26, stone[1])
    c.hline(2, 6, 26, cream[4])
    c.px(7, 26, cream[3])
    c.px(8, 26, stone[0])
    # Plinth vertical front face (y=27..29)
    for y in range(27, 30):
        c.px(1, y, stone[1])
        c.px(2, y, cream[4] if y == 27 else cream[3])
        c.px(3, y, cream[4])
        c.px(4, y, cream[3])
        c.px(5, y, cream[2])
        c.px(6, y, stone[3])
        c.px(7, y, stone[2])
        c.px(8, y, stone[0])
    c.hline(2, 7, 30, stone[0])

    # Hammered brass base collar anchoring pole into plinth (y=23..25)
    c.px(3, 24, brass[5])
    c.px(4, 24, brass[4])
    c.px(5, 24, brass[3])
    c.px(6, 24, copper[2])

    # Tall vertical cedar pole on left side (x=3..5, y=4..23)
    for y in range(4, 24):
        c.px(3, y, dwood[1])
        c.px(4, y, cedar[4] if y < 14 else wood[5])
        c.px(5, y, dwood[2])

    # Arabian brass spire & crescent-globe finial at top of pole (y=0..4)
    c.px(4, 0, brass[5])
    c.px(4, 1, brass[4])
    c.hline(3, 5, 2, brass[4])
    c.px(3, 2, brass[5])
    c.px(5, 2, copper[2])
    c.hline(3, 5, 3, copper[2])
    c.px(4, 3, brass[4])

    # Horizontal brass-tipped crossbar arm extending right (x=2..14, y=5..6)
    c.px(2, 5, brass[5])
    c.px(2, 6, copper[2])
    c.hline(3, 13, 5, cedar[4])
    c.hline(3, 13, 6, dwood[2])
    # Brass junction bracket (x=4..5, y=5..6) & right brass finial knob (x=14, y=5..6)
    c.px(4, 5, brass[5])
    c.px(5, 5, brass[3])
    c.px(4, 6, brass[3])
    c.px(5, 6, copper[1])
    c.px(14, 5, brass[5])
    c.px(14, 6, copper[2])

    # Cloth sleeve loops wrapping OVER the crossbar in 3/4 view (x=6,7, 9,10, 12,13 at y=5..6)
    for lx in (6, 9, 12):
        c.px(lx, 5, aka[6])
        c.px(lx + 1, 5, brick[5])
        c.px(lx, 6, brick[4])
        c.px(lx + 1, 6, brick[2])

    # Plain sun-dyed terracotta-crimson woven cloth banner (zero emblem/pattern — pure fabric folds!)
    for y in range(7, 25):
        sway = 1 if 11 <= y <= 18 else 0
        x0 = 6 + (1 if y >= 22 else 0)
        x1 = 13 + sway - (1 if y >= 23 else 0)
        for x in range(x0, x1 + 1):
            if x == x0:
                col = brick[1]
            elif x == x1:
                col = brick[0]
            else:
                wave = (x - x0) + ((y - 7) // 3)
                if y == 7:
                    col = aka[6] if x <= x0 + 3 else brick[5]
                elif wave % 4 == 0:
                    col = aka[6] if y < 17 else aka[5]
                elif wave % 4 == 1:
                    col = brick[5]
                elif wave % 4 == 2:
                    col = brick[4]
                else:
                    col = brick[2]
            c.px(x, y, col)

    # Gently tapered natural wind-draped bottom hem (y=24..26)
    c.px(7, 25, brick[1])
    c.px(8, 25, brick[4])
    c.px(9, 25, brick[3])
    c.px(10, 25, brick[1])
    c.px(11, 24, brick[2])
    c.px(12, 24, brick[0])
    c.px(8, 26, brick[1])
    c.px(9, 26, brick[0])

    c.save("de-banner-pole")


# ---------------------------------------------------------------------------
# 3. de-campfire (16x16) — 돌 둘린 모닥불 (Stone-Ringed Caravan Campfire)
# ---------------------------------------------------------------------------
def draw_campfire() -> None:
    c = Canvas(16, 16)
    ink = R["ink"]
    asph = R["asphalt"]
    stone = R["stone"]
    cream = R["cream"]
    dwood = R["darkwood"]
    wood = R["wood"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]

    # Grounded contact shadow beneath stone ring (y=11..15)
    c.ellipse_fill(8.2, 11.2, 6.8, 4.0, ink[0])

    # Ash & glowing charcoal pit interior (3/4 ellipse)
    c.ellipse_fill(7.5, 10.2, 5.2, 3.0, asph[0])
    c.ellipse_fill(7.5, 10.0, 4.2, 2.2, dwood[1])

    # Back & side sandstone cobbles (y=5..10) with warm inner firelight bounce
    back_stones = [
        (4, 7, 2, 1),
        (7, 6, 2, 1),
        (11, 7, 2, 1),
        (2, 9, 2, 1),
        (13, 9, 2, 1),
    ]
    for sx, sy, rx, ry in back_stones:
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                if abs(dx) == rx and abs(dy) == ry:
                    continue
                px_x, px_y = sx + dx, sy + dy
                if dy == -ry:
                    col = cream[4] if dx <= 0 else stone[4]
                elif dy == 0:
                    col = stone[3] if dx < 0 else stone[2]
                else:
                    col = stone[1]
                c.px(px_x, px_y, col)
    # Warm orange firelight rim glow on inner faces of side & back stones
    c.px(7, 7, orange[3])
    c.px(3, 9, orange[2])
    c.px(12, 9, orange[2])

    # Crossed charred acacia firewood logs poking out inside ring + glowing ember bed
    c.line(3, 10, 11, 8, dwood[3])
    c.line(4, 8, 12, 10, dwood[2])
    c.px(3, 10, wood[4])
    c.px(12, 10, wood[3])
    c.px(4, 8, wood[5])
    for ex, ey, ec in [
        (5, 10, red[3]), (6, 10, orange[4]), (7, 11, orange[4]),
        (8, 10, yellow[4]), (9, 10, orange[3]), (10, 10, red[3]),
        (6, 11, red[3]), (9, 11, red[2]),
    ]:
        c.px(ex, ey, ec)

    # Lively multi-tongue flickering campfire flame rising (y=1..10)
    flame_outer = [
        (7, 2), (6, 3), (7, 3), (8, 3),
        (5, 4), (6, 4), (7, 4), (8, 4), (10, 4),
        (5, 5), (6, 5), (7, 5), (8, 5), (9, 5), (10, 5),
        (4, 6), (5, 6), (6, 6), (7, 6), (8, 6), (9, 6), (10, 6), (11, 6),
        (4, 7), (5, 7), (6, 7), (7, 7), (8, 7), (9, 7), (10, 7), (11, 7),
        (5, 8), (6, 8), (7, 8), (8, 8), (9, 8), (10, 8),
        (5, 9), (6, 9), (7, 9), (8, 9), (9, 9),
    ]
    for fx, fy in flame_outer:
        c.px(fx, fy, red[3] if (fx in (4, 11) or fy <= 3) else orange[3])

    for fx, fy in [
        (7, 3), (6, 4), (7, 4), (8, 5), (6, 5), (7, 5),
        (5, 6), (6, 6), (7, 6), (8, 6), (9, 6),
        (5, 7), (6, 7), (7, 7), (8, 7), (9, 7), (10, 7),
        (6, 8), (7, 8), (8, 8), (9, 8),
        (6, 9), (7, 9), (8, 9),
    ]:
        c.px(fx, fy, orange[4])

    for fx, fy in [
        (7, 4), (7, 5), (6, 6), (7, 6), (8, 6),
        (6, 7), (7, 7), (8, 7), (9, 7),
        (6, 8), (7, 8), (8, 8),
        (7, 9), (8, 9),
    ]:
        c.px(fx, fy, yellow[4])

    for fx, fy in [(7, 6), (7, 7), (8, 7), (7, 8), (8, 8)]:
        c.px(fx, fy, yellow[5])
    c.px(7, 8, cream[6])
    c.px(5, 1, orange[4])
    c.px(9, 2, yellow[4])

    # Front half of sandstone cobble ring (y=11..14) occluding lower fire base for 3/4 depth!
    front_stones = [
        (2, 11, 3),
        (5, 12, 3),
        (8, 12, 3),
        (11, 11, 3),
    ]
    for sx, sy, sw in front_stones:
        c.hline(sx, sx + sw - 1, sy, cream[4])
        c.px(sx, sy, orange[4] if sx in (5, 8) else cream[5])  # warm firelight kiss on inner top edge!
        c.px(sx + sw - 1, sy, stone[3])
        c.hline(sx, sx + sw - 1, sy + 1, stone[3])
        c.px(sx, sy + 1, cream[3])
        c.px(sx + sw - 1, sy + 1, stone[1])
        c.hline(sx, sx + sw - 1, sy + 2, stone[0])

    c.save("de-campfire")


# ---------------------------------------------------------------------------
# 4. de-carpet-rack (32x32) — 양탄자 걸이 (Bazaar Persian Carpet Display Rack)
# ---------------------------------------------------------------------------
def draw_carpet_rack() -> None:
    c = Canvas(32, 32)
    ink = R["ink"]
    wood = R["wood"]
    dwood = R["darkwood"]
    cedar = R["cedar"]
    brass = R["yellow"]
    red = R["red"]
    brick = R["brick"]
    navy = R["navy"]
    teal = R["teal"]
    cream = R["cream"]

    # Grounded contact shadow under splayed A-frame legs & rack (y=28..30)
    c.hline(2, 30, 29, ink[0])
    c.hline(3, 29, 30, ink[0])
    c.hline(1, 6, 28, ink[0])
    c.hline(25, 30, 28, ink[0])

    # Rear splayed feet of A-frame posts (y=23..27, shifted higher for 3/4 depth)
    for side_x in (3, 27):
        c.vline(side_x, 23, 26, dwood[1])
        c.vline(side_x + 1, 23, 26, wood[2])
        c.px(side_x, 27, dwood[0])
        c.px(side_x + 1, 27, dwood[0])

    # Lower horizontal stretcher shelf (y=25..27) holding a rolled bazaar kilim rug
    c.hline(4, 27, 25, wood[4])
    c.hline(4, 27, 26, dwood[2])
    c.hline(4, 27, 27, dwood[0])

    # Rolled turquoise-and-gold kilim cylinder resting on lower shelf (x=6..24, y=22..25)
    c.hline(8, 23, 22, dwood[1])
    c.hline(8, 23, 23, teal[4])
    c.hline(8, 23, 24, teal[3])
    c.hline(8, 23, 25, teal[1])
    for bx in (11, 16, 20):
        c.px(bx, 23, brass[4])
        c.px(bx, 24, brass[3])
        c.px(bx, 25, brass[1])
    # Spiral rolled end-cap visible on left end (x=6..7, y=23..25)
    c.px(6, 23, cream[3])
    c.px(7, 23, cream[5])
    c.px(6, 24, brick[3])
    c.px(7, 24, cream[4])
    c.px(6, 25, dwood[1])
    c.px(7, 25, cream[2])
    c.px(24, 23, teal[2])
    c.px(24, 24, teal[1])
    c.px(24, 25, ink[0])

    # Main top cedar beam (x=1..30, y=5..7)
    c.hline(1, 30, 5, cedar[5])
    c.hline(1, 30, 6, wood[4])
    c.hline(1, 30, 7, dwood[1])
    for ex in (1, 30):
        c.px(ex, 5, brass[5])
        c.px(ex, 6, brass[3])
        c.px(ex, 7, brass[1])

    # Left & Right vertical carved cedar posts + front 3/4 base feet
    for px0 in (2, 27):
        c.px(px0 + 1, 1, brass[5])
        c.hline(px0, px0 + 2, 2, brass[4])
        c.px(px0, 2, brass[5])
        c.px(px0 + 2, 2, brass[2])
        c.hline(px0, px0 + 2, 3, brass[2])
        c.px(px0 + 1, 3, brass[4])
        c.hline(px0, px0 + 2, 4, dwood[2])
        for y in range(5, 29):
            c.px(px0, y, dwood[1])
            c.px(px0 + 1, y, cedar[4] if y % 6 != 0 else brass[3])
            c.px(px0 + 2, y, dwood[2])
        fx0, fx1 = px0 - 1, px0 + 3
        c.hline(fx0, fx1, 26, cedar[5])
        c.px(fx0, 26, dwood[1])
        c.px(fx1, 26, dwood[1])
        c.hline(fx0, fx1, 27, cedar[3])
        c.hline(fx0, fx1, 28, wood[2])
        c.hline(fx0, fx1, 29, dwood[0])

    # --- LEFT HUNG PERSIAN CARPET (x=5..15, y=4..22) ---
    # 4px curved 3/4 top wrap over beam (y=4..7) WITH continuous woven border & pattern!
    c.hline(6, 14, 4, navy[1])
    for y, shade_idx in [(5, 5), (6, 4), (7, 3)]:
        for x in range(5, 16):
            if x == 5:
                col = navy[1]
            elif x == 15:
                col = navy[0]
            elif x in (6, 14):
                col = brass[5] if y == 5 else (teal[4] if y == 6 else brass[3])
            elif x in (9, 10, 11) and y in (5, 6):
                col = teal[5] if y == 5 else cream[5]  # pattern wrapping over top!
            else:
                col = navy[shade_idx]
            c.px(x, y, col)
    # Front hanging face of left Royal Indigo & Turquoise medallion carpet (y=8..20)
    for y in range(8, 21):
        for x in range(5, 16):
            if x == 5:
                col = navy[1]
            elif x == 15:
                col = navy[0]
            elif x in (6, 14) or y == 20:
                col = brass[4] if ((x + y) % 2 == 0) else teal[3]
            else:
                col = navy[2] if x <= 10 else navy[1]
            c.px(x, y, col)
    # Central turquoise & gold diamond medallion (center x=10, y=14)
    for dy in range(-4, 5):
        span = 4 - abs(dy)
        for dx in range(-span, span + 1):
            mx, my = 10 + dx, 14 + dy
            if abs(dx) + abs(dy) == 4:
                c.px(mx, my, cream[5])
            elif abs(dx) + abs(dy) >= 2:
                c.px(mx, my, teal[4] if dx <= 0 else teal[3])
            else:
                c.px(mx, my, brass[4] if (dx == 0 and dy == 0) else red[3])
    c.hline(5, 15, 21, navy[0])
    for tx in range(6, 15, 2):
        c.px(tx, 21, cream[5])
        c.px(tx, 22, cream[3])
        c.px(tx + 1, 21, cream[2])

    # --- RIGHT HUNG CRIMSON ARABESQUE CARPET (x=16..26, y=4..20) ---
    # 4px curved 3/4 top wrap over beam (y=4..7) WITH continuous woven border & motif!
    c.hline(17, 25, 4, red[0])
    for y, r_idx in [(5, 5), (6, 4), (7, 3)]:
        for x in range(16, 27):
            if x == 16:
                col = red[1]
            elif x == 26:
                col = red[0]
            elif x in (17, 25):
                col = cream[6] if y == 5 else (brass[4] if y == 6 else cream[4])
            elif x in (20, 21, 22) and y in (5, 6):
                col = brass[5] if y == 5 else teal[4]  # motif wrapping over top!
            else:
                col = red[r_idx]
            c.px(x, y, col)
    # Front hanging face of right Crimson & Gold carpet (y=8..18)
    for y in range(8, 19):
        for x in range(16, 27):
            if x == 16:
                col = red[1]
            elif x == 26:
                col = red[0]
            elif x in (17, 25) or y == 18:
                col = cream[5] if ((x + y) % 2 == 0) else brass[3]
            else:
                col = red[3] if x <= 21 else red[2]
            c.px(x, y, col)
    star_pts = [
        (0, -3, brass[4]), (-1, -2, brass[4]), (0, -2, cream[5]), (1, -2, brass[3]),
        (-2, -1, brass[4]), (-1, -1, teal[4]), (0, -1, brass[5]), (1, -1, teal[3]), (2, -1, brass[3]),
        (-3, 0, brass[4]), (-2, 0, cream[5]), (-1, 0, brass[5]), (0, 0, navy[2]),
        (1, 0, brass[4]), (2, 0, cream[4]), (3, 0, brass[2]),
        (-2, 1, brass[3]), (-1, 1, teal[3]), (0, 1, brass[4]), (1, 1, teal[2]), (2, 1, brass[2]),
        (-1, 2, brass[3]), (0, 2, cream[4]), (1, 2, brass[2]), (0, 3, brass[2]),
    ]
    for dx, dy, scol in star_pts:
        c.px(21 + dx, 13 + dy, scol)
    for cx_s, cy_s in [(18, 9), (24, 9), (18, 17), (24, 17)]:
        c.px(cx_s, cy_s, teal[3])
    c.hline(16, 26, 19, red[0])
    for tx in range(17, 26, 2):
        c.px(tx, 19, cream[5])
        c.px(tx, 20, cream[3])
        c.px(tx + 1, 19, brass[2])

    c.save("de-carpet-rack")


# ---------------------------------------------------------------------------
# 5. de-carpet-stack (32x16) — 접어 쌓은 양탄자 (Folded Bazaar Carpet Pile)
# ---------------------------------------------------------------------------
def draw_carpet_stack() -> None:
    c = Canvas(32, 16)
    ink = R["ink"]
    red = R["red"]
    teal = R["teal"]
    navy = R["navy"]
    brass = R["yellow"]
    orange = R["orange"]
    cream = R["cream"]

    # Grounded contact shadow with soft staggered textile footprint (y=13..15)
    c.hline(2, 30, 14, ink[0])
    c.hline(4, 29, 15, ink[0])

    # --- BOTTOM CARPET: Wide Folded Saffron-Ochre & Navy Kilim (x=1..29, y=10..13) ---
    # Exposed 3/4 top edge of bottom carpet peeking out on left (x=1..4, y=10..11) & right (x=27..29)
    c.hline(2, 28, 10, orange[2])
    c.hline(1, 29, 11, orange[5])
    c.px(1, 11, orange[1])
    c.px(29, 11, orange[2])
    c.hline(1, 29, 12, orange[3])
    c.hline(2, 29, 13, orange[0])
    # Left rounded folded fabric U-bend loop (x=1..3, y=11..13)
    c.px(1, 12, orange[2])
    c.px(2, 12, orange[4])
    c.px(3, 12, orange[1])  # inner fold crease!
    # Woven navy/cream diamond kilim motifs along bottom rug front
    for x in range(5, 27, 4):
        c.px(x, 11, cream[5])
        c.px(x, 12, navy[2])
        c.px(x + 1, 12, cream[4])
        c.px(x + 2, 12, navy[1])
    # Fringe tassels spilling out on right (x=29..30, y=12..13)
    c.px(29, 12, cream[5])
    c.px(30, 12, cream[4])
    c.px(30, 13, cream[2])

    # --- MIDDLE CARPET: Offset Folded Turquoise & Gold Rug (x=3..28, y=7..10) ---
    # Shifted slightly right so left exposes bottom saffron shelf and right overhangs slightly!
    c.hline(4, 28, 8, teal[4])
    c.hline(4, 28, 9, teal[3])
    c.hline(4, 27, 10, teal[1])
    # Exposed 3/4 top corner of middle turquoise rug on right (x=26..28, y=7..8)
    c.px(26, 7, teal[2])
    c.px(27, 7, teal[5])
    c.px(28, 7, teal[1])
    c.px(28, 8, teal[3])
    c.px(26, 9, teal[0])  # right U-fold crease!
    c.px(27, 9, teal[4])
    c.px(28, 9, teal[1])
    # Left cream tassels draping over bottom rug (x=2..4, y=8..10)
    c.px(3, 8, cream[5])
    c.px(2, 9, cream[5])
    c.px(3, 9, cream[3])
    c.px(2, 10, cream[3])
    for x in range(6, 25, 4):
        c.px(x, 9, brass[4])
        c.px(x + 1, 8, cream[5])
        c.px(x + 1, 9, brass[2])

    # --- TOP CARPET: Plush Royal Crimson & Gold Medallion Carpet (x=4..26, y=1..8) ---
    # Generous 6px 3/4 TOP PLANE (y=1..6) + 2px rounded front folded roll (y=7..8)!
    c.hline(6, 24, 1, red[1])
    c.px(5, 2, red[1])
    c.px(25, 2, red[1])
    for y in range(2, 7):
        x0 = 4 if y >= 3 else 5
        x1 = 26 if y >= 3 else 25
        for x in range(x0, x1 + 1):
            if x == x0:
                col = red[1]
            elif x == x1:
                col = red[0]
            elif x in (x0 + 1, x1 - 1) or y in (2, 6):
                col = brass[4] if ((x + y) % 2 == 0) else cream[5]
            else:
                col = red[4] if (x + y < 22) else red[3]
            c.px(x, y, col)

    # Foreshortened 3/4 Persian lozenge medallion woven across top plane (center x=15, y=4)
    medallion = [
        (15, 2, brass[5]),
        (13, 3, cream[5]), (14, 3, teal[4]), (15, 3, brass[5]), (16, 3, teal[3]), (17, 3, cream[4]),
        (11, 4, brass[4]), (12, 4, cream[5]), (13, 4, teal[4]), (14, 4, navy[3]), (15, 4, cream[6]),
        (16, 4, navy[2]), (17, 4, teal[3]), (18, 4, cream[4]), (19, 4, brass[3]),
        (13, 5, cream[4]), (14, 5, teal[3]), (15, 5, brass[4]), (16, 5, teal[2]), (17, 5, cream[3]),
        (8, 4, brass[4]), (9, 4, teal[4]), (21, 4, teal[3]), (22, 4, brass[3]),
    ]
    for mx, my, mcol in medallion:
        c.px(mx, my, mcol)

    # Front rounded folded roll of top crimson carpet (y=7..8) + left U-crease + right draped tassels
    c.hline(4, 26, 7, red[4])
    c.hline(5, 25, 8, red[1])
    for x in range(7, 24, 3):
        c.px(x, 7, brass[4])
        c.px(x, 8, brass[2])
    c.px(4, 6, red[2])
    c.px(4, 7, red[5])
    c.px(5, 7, red[1])
    c.px(4, 8, red[0])
    # Draped fringe tassels on right edge of top carpet (x=26..27, y=5..7)
    c.px(26, 5, cream[5])
    c.px(27, 6, cream[5])
    c.px(26, 6, cream[4])
    c.px(27, 7, cream[3])

    c.save("de-carpet-stack")


# ---------------------------------------------------------------------------
# 6. de-column (16x48) — 사암 기둥(머리돌) (Sandstone Column with Ornate Capital)
# ---------------------------------------------------------------------------
def draw_column() -> None:
    c = Canvas(16, 48)
    ink = R["ink"]
    cream = R["cream"]
    straw = R["straw"]
    stone = R["stone"]
    roof = R["rooftile"]

    # Grounded contact shadow at column base (y=45..47)
    c.hline(2, 14, 46, ink[0])
    c.hline(4, 13, 47, ink[0])
    c.px(15, 45, ink[0])

    # --- STEPPED SANDSTONE PLINTH & ELLIPTICAL TORUS BASE (y=38..45) ---
    c.hline(2, 13, 41, stone[1])
    c.hline(1, 14, 42, cream[5])
    c.px(1, 42, stone[1])
    c.px(12, 42, cream[3])
    c.px(13, 42, cream[2])
    c.px(14, 42, stone[0])
    for y in range(43, 46):
        c.px(1, y, stone[1])
        for x in range(2, 14):
            if y == 43:
                col = cream[4] if x <= 8 else cream[2]
            else:
                col = cream[3] if x <= 6 else (straw[3] if x <= 10 else stone[2])
            c.px(x, y, col)
        c.px(14, y, stone[0])
    c.hline(2, 13, 45, stone[0])
    c.vline(8, 43, 44, stone[2])

    # Curved elliptical torus moulding cushion sitting on plinth (y=38..41)
    for x in range(2, 14):
        drop = 1 if 5 <= x <= 10 else 0
        lit = cream[5] if x <= 6 else (cream[4] if x <= 9 else cream[2])
        shd = cream[3] if x <= 6 else (straw[2] if x <= 9 else stone[1])
        if x in (2, 13):
            c.px(x, 39, stone[1] if x == 2 else stone[0])
            c.px(x, 40, stone[0])
        else:
            c.px(x, 38 + drop, cream[6] if x <= 5 else lit)
            c.px(x, 39 + drop, lit)
            c.px(x, 40 + drop, shd)
            c.px(x, 41 + drop, stone[1])

    # --- CYLINDRICAL FLUTED SANDSTONE SHAFT (x=3..12, y=13..38) ---
    for y in range(13, 39):
        c.px(3, y, stone[1])
        c.px(4, y, cream[4])
        c.px(5, y, cream[6])
        c.px(6, y, straw[3])
        c.px(7, y, cream[5])
        c.px(8, y, cream[4])
        c.px(9, y, straw[2])
        c.px(10, y, cream[2])
        c.px(11, y, stone[2])
        c.px(12, y, stone[0])

    # Under-capital deep necking shadow at top of shaft (y=13..14)
    c.hline(4, 11, 13, stone[0])
    c.hline(4, 11, 14, stone[1])
    c.px(5, 14, straw[2])

    # Curved 3/4 drum-seam bands along cylindrical shaft
    for ring_y in (21, 30):
        for x in range(4, 12):
            drop = 1 if 6 <= x <= 9 else 0
            c.px(x, ring_y + drop, stone[2] if x <= 8 else stone[1])
            c.px(x, ring_y + 1 + drop, cream[5] if x <= 7 else cream[3])

    for x in range(4, 12):
        drop = 1 if 6 <= x <= 9 else 0
        c.px(x, 15 + drop, roof[5] if (x % 2 == 1 and x <= 9) else straw[3])

    # --- ORNATE LOTUS / PALM-LEAF SANDSTONE CAPITAL & 5px 3/4 CARVED TOP CROWN (y=1..12) ---
    # 5px-tall 3/4 carved sandstone abacus top plane (y=1..5) with recessed stone dowel/panel detail!
    c.hline(2, 13, 1, stone[1])
    c.px(1, 2, stone[1])
    c.hline(2, 10, 2, cream[5])
    c.hline(11, 13, 2, cream[3])
    c.px(14, 2, stone[1])

    # Recessed carved inner ring on top slab (y=2..4) so top reads as textured sandstone!
    for y in (3, 4):
        c.px(1, y, stone[1])
        c.px(2, y, cream[5])
        c.px(3, y, cream[4])
        for x in range(4, 12):
            if y == 3 and x in (5, 6, 7, 8, 9, 10):
                col = straw[3]  # carved recessed top socket shadow
            elif y == 4 and x in (6, 7, 8, 9):
                col = cream[5]  # raised central boss
            else:
                col = cream[3] if x <= 8 else straw[3]
            c.px(x, y, col)
        c.px(12, y, cream[3])
        c.px(13, y, straw[2])
        c.px(14, y, stone[0])

    # Crisp sunlit front lip of 3/4 abacus top (y=5) + carved front fascia (y=6) + eave shadow (y=7)
    c.px(1, 5, stone[1])
    c.hline(2, 9, 5, cream[6])
    c.hline(10, 13, 5, cream[4])
    c.px(14, 5, stone[0])

    c.px(1, 6, stone[1])
    for x in range(2, 14):
        if x in (5, 10):
            c.px(x, 6, straw[2])  # carved metope notch on front fascia
        else:
            c.px(x, 6, cream[4] if x <= 8 else straw[3])
    c.px(14, 6, stone[0])

    c.hline(2, 13, 7, stone[1])
    c.px(12, 7, stone[0])
    c.px(13, 7, stone[0])

    # Flaring carved palm/lotus bell capital (y=8..12)
    petals = [
        (8, [stone[1], cream[5], roof[5], cream[4], cream[5], straw[3], cream[4], straw[2], cream[2], roof[4], stone[2], stone[0]], 2),
        (9, [stone[1], cream[6], cream[3], cream[5], straw[4], cream[5], straw[3], cream[3], straw[2], cream[2], stone[1], stone[0]], 2),
        (10, [stone[1], cream[5], straw[3], cream[5], straw[2], cream[4], straw[2], cream[2], stone[2], stone[0]], 3),
        (11, [stone[1], cream[4], straw[2], cream[4], straw[3], cream[3], straw[1], stone[2], stone[1], stone[0]], 3),
        (12, [stone[1], roof[5], roof[6], roof[5], roof[5], roof[4], straw[2], stone[2], stone[1], stone[0]], 3),
    ]
    for py, row_cols, x_start in petals:
        for i, col in enumerate(row_cols):
            c.px(x_start + i, py, col)

    c.save("de-column")


# ---------------------------------------------------------------------------
# 7. de-column-broken (16x32) — 부러진 기둥 (Shattered Ancient Sandstone Column)
# ---------------------------------------------------------------------------
def draw_column_broken() -> None:
    c = Canvas(16, 32)
    ink = R["ink"]
    cream = R["cream"]
    straw = R["straw"]
    stone = R["stone"]

    # Grounded contact shadow under plinth + fallen column drum fragment (y=28..31)
    c.hline(2, 15, 29, ink[0])
    c.hline(3, 15, 30, ink[0])
    c.hline(10, 14, 31, ink[0])

    # --- WEATHERED SANDSTONE PLINTH & CURVED TORUS BASE (matching de-column width x=1..13, y=20..28) ---
    c.hline(2, 11, 23, stone[1])
    c.hline(1, 11, 24, cream[5])
    c.px(1, 24, stone[1])
    c.px(10, 24, cream[3])
    c.px(11, 24, stone[2])
    for y in range(25, 28):
        c.px(1, y, stone[1])
        for x in range(2, 11):
            col = cream[4] if (y == 25 and x <= 6) else (cream[3] if x <= 6 else straw[2])
            c.px(x, y, col)
        c.px(11, y, stone[0])
    c.px(5, 25, stone[1])
    c.px(6, 26, stone[1])
    c.hline(2, 10, 28, stone[0])

    # Curved elliptical torus ring matching de-column shaft x=3..12 (x=2..12, y=20..23)
    for x in range(2, 13):
        drop = 1 if 5 <= x <= 9 else 0
        if x in (2, 12):
            c.px(x, 21, stone[1] if x == 2 else stone[0])
            c.px(x, 22, stone[0])
        else:
            c.px(x, 20 + drop, cream[5] if x <= 6 else cream[3])
            c.px(x, 21 + drop, cream[4] if x <= 6 else straw[2])
            c.px(x, 22 + drop, stone[2] if x <= 7 else stone[1])

    # --- SHEARED CYLINDRICAL FLUTED SHAFT (exact 10px width x=3..12 matching de-column!) ---
    # Diagonal shear: left side taller, right side sheared lower, with true 3/4 elliptical front arc!
    front_break_y = {
        3: 7,
        4: 9,
        5: 10,
        6: 10,
        7: 11,
        8: 11,
        9: 11,
        10: 10,
        11: 10,
        12: 8,
    }
    back_break_y = {
        3: 6,
        4: 5,
        5: 4,
        6: 5,
        7: 5,
        8: 6,
        9: 6,
        10: 6,
        11: 7,
        12: 7,
    }

    # Draw vertical fluted shaft below front_break_y (y = front_break_y[x] .. 20)
    shaft_palette = {
        3: stone[1],
        4: cream[4],
        5: cream[6],
        6: straw[3],
        7: cream[5],
        8: cream[4],
        9: straw[2],
        10: cream[2],
        11: stone[2],
        12: stone[0],
    }
    for x in range(3, 13):
        for y in range(front_break_y[x], 21):
            c.px(x, y, shaft_palette[x])

    # Curved 3/4 drum joint ring at y=15..16
    for x in range(4, 12):
        drop = 1 if 6 <= x <= 9 else 0
        c.px(x, 15 + drop, stone[2] if x <= 8 else stone[1])
        c.px(x, 16 + drop, cream[5] if x <= 7 else cream[3])

    # Jagged fracture shadow immediately below front broken rim + vertical split crack
    for x in range(4, 12):
        fy = front_break_y[x]
        c.px(x, fy, cream[6] if x <= 8 else cream[4])  # crisp front fracture lip
        c.px(x, fy + 1, stone[2] if x >= 8 else straw[2])
    c.px(8, 12, stone[1])
    c.px(8, 13, stone[1])
    c.px(7, 14, stone[2])

    # --- 5-6px DEEP 3/4 FRACTURED SANDSTONE CROSS-SECTION PLANE (between back_break_y and front_break_y) ---
    for x in range(3, 13):
        yb = back_break_y[x]
        yf = front_break_y[x]
        if x in (3, 12):
            for y in range(yb, yf + 1):
                c.px(x, y, stone[1] if x == 3 else stone[0])
            continue
        c.px(x, yb, stone[1])  # back dark stone rim
        for y in range(yb + 1, yf):
            # Stepped diagonal sandstone break facets inside the sheared core
            if y == yb + 1 and x <= 7:
                col = cream[5]
            elif (x == 6 and y == 7) or (x == 7 and y == 8) or (x == 9 and y == 8):
                col = straw[2]  # internal fracture step shadow!
            elif (x == 5 and y == 7) or (x == 6 and y == 8) or (x == 8 and y == 9):
                col = cream[6]  # sunlit stepped stone ridge!
            else:
                col = cream[4] if x <= 8 else straw[3]
            c.px(x, y, col)

    # --- FALLEN SHATTERED HALF-DRUM FRAGMENT ON GROUND (x=9..15, y=23..30) ---
    c.hline(11, 14, 23, stone[1])
    c.px(10, 24, stone[1])
    c.hline(11, 14, 24, cream[5])
    c.px(15, 24, stone[0])
    c.px(9, 25, stone[1])
    c.hline(10, 14, 25, cream[4])
    c.px(11, 25, cream[6])
    c.px(15, 25, stone[0])
    # Curved fluted front & broken face of fallen drum (y=26..29)
    for y, cols in [
        (26, [stone[1], cream[5], straw[3], cream[4], straw[2], stone[2], stone[0]]),
        (27, [stone[1], cream[4], straw[2], cream[3], stone[2], stone[1], stone[0]]),
        (28, [stone[0], stone[2], straw[2], stone[2], stone[1], stone[0], TRANSPARENT]),
    ]:
        for dx, col in enumerate(cols):
            if col != TRANSPARENT:
                c.px(9 + dx, y, col)
    c.hline(10, 13, 29, stone[0])

    c.save("de-column-broken")


# ---------------------------------------------------------------------------
# 8. de-divan-royal (48x16) — 궁전 긴 의자(금틀) (Royal Palace Gilded Velvet Divan)
# ---------------------------------------------------------------------------
def draw_divan_royal() -> None:
    c = Canvas(48, 16)
    ink = R["ink"]
    gold = R["yellow"]
    copper = R["orange"]
    dwood = R["darkwood"]
    red = R["red"]
    maple = R["maple"]
    pink = R["pink"]
    teal = R["teal"]
    cream = R["cream"]

    # Grounded contact shadow beneath ornate legs & frame (y=14..15)
    c.hline(3, 45, 15, ink[0])
    c.hline(5, 43, 14, ink[0])

    # --- ARCHED SCALLOPED GOLDEN BACKREST CREST (x=8..39, y=0..5) ---
    for x in range(8, 40):
        dist = abs(x - 23.5)
        if dist <= 4.5:
            top_y = 0
        elif dist <= 9.5:
            top_y = 1
        elif dist <= 13.0:
            top_y = 2
        else:
            top_y = 3
        c.px(x, top_y, dwood[2] if x > 28 else copper[1])
        c.px(x, top_y + 1, gold[5] if x < 26 else gold[4])
        for y in range(top_y + 2, 6):
            if x in (8, 39):
                c.px(x, y, copper[1])
            elif y == top_y + 2:
                c.px(x, y, gold[3] if ((x + y) % 2 == 0) else copper[3])
            else:
                c.px(x, y, red[3] if x < 24 else maple[3])

    # Central royal turquoise cabochon jewel & side gem accents in golden crest
    c.px(23, 2, teal[5])
    c.px(24, 2, teal[3])
    c.px(23, 3, teal[4])
    c.px(24, 3, teal[1])
    for gx in (14, 33):
        c.px(gx, 3, teal[4])
        c.px(gx + 1, 3, gold[5])

    # --- PLUMP 5px-DEEP 3/4 TOP SEAT CUSHION IN DIAMOND-TUFTED ROYAL VELVET (x=6..41, y=5..9) ---
    for y in range(5, 10):
        for x in range(6, 42):
            if y == 5:
                col = maple[1] if (11 <= x <= 36) else red[2]
            elif y == 9:
                col = pink[3] if x < 28 else red[4]
            else:
                if (x + y) % 6 == 0 and 12 <= x <= 35 and y in (6, 8):
                    col = gold[4]
                elif (x + y - 1) % 6 == 0 and 12 <= x <= 35 and y == 7:
                    col = maple[1]
                else:
                    col = red[4] if (x + y < 34) else (red[3] if x < 34 else maple[3])
            c.px(x, y, col)

    # Two jewel-toned silk throw pillows resting against backrest (x=14..18 turquoise, x=29..33 saffron-gold)
    # Left turquoise-gold silk pillow (y=3..6)
    for px_x, px_y, pcol in [
        (15, 3, teal[1]), (16, 3, teal[5]), (17, 3, teal[1]),
        (14, 4, teal[1]), (15, 4, teal[5]), (16, 4, gold[5]), (17, 4, teal[3]), (18, 4, teal[1]),
        (14, 5, teal[2]), (15, 5, teal[4]), (16, 5, teal[3]), (17, 5, teal[2]), (18, 5, teal[0]),
        (15, 6, maple[1]), (16, 6, maple[1]), (17, 6, maple[1]),
    ]:
        c.px(px_x, px_y, pcol)

    # Right embroidered gold-brocade pillow (y=3..6)
    for px_x, px_y, pcol in [
        (30, 3, copper[1]), (31, 3, gold[5]), (32, 3, copper[1]),
        (29, 4, copper[1]), (30, 4, gold[5]), (31, 4, red[4]), (32, 4, gold[3]), (33, 4, copper[1]),
        (29, 5, copper[2]), (30, 5, gold[4]), (31, 5, gold[3]), (32, 5, copper[3]), (33, 5, dwood[2]),
        (30, 6, maple[1]), (31, 6, maple[1]), (32, 6, maple[1]),
    ]:
        c.px(px_x, px_y, pcol)

    # --- CYLINDRICAL SILK BOLSTER PILLOWS AT BOTH ENDS (x=6..11 & x=36..41, y=4..9) ---
    for y in range(4, 10):
        for x in range(6, 12):
            if y == 4:
                col = maple[1] if x in (6, 11) else pink[3]
            elif y in (5, 6):
                col = gold[4] if x == 9 else red[5]
            elif y in (7, 8):
                col = gold[3] if x == 9 else red[3]
            else:
                col = maple[1]
            c.px(x, y, col)
    for y in range(4, 10):
        for x in range(36, 42):
            if y == 4:
                col = maple[1] if x in (36, 41) else red[4]
            elif y in (5, 6):
                col = gold[4] if x == 38 else red[4]
            elif y in (7, 8):
                col = gold[3] if x == 38 else maple[3]
            else:
                col = maple[1]
            c.px(x, y, col)

    # --- OUTWARD-SCROLLED SWAN-NECK GILDED ARMRESTS (left x=1..7, right x=40..46) ---
    left_arm = [
        (2, 2, copper[1]), (3, 2, gold[5]), (4, 2, copper[1]),
        (1, 3, copper[1]), (2, 3, gold[5]), (3, 3, teal[4]), (4, 3, gold[4]), (5, 3, copper[2]),
        (1, 4, copper[1]), (2, 4, gold[4]), (3, 4, gold[2]), (4, 4, gold[5]), (5, 4, gold[3]),
        (2, 5, copper[1]), (3, 5, copper[2]), (4, 5, gold[5]), (5, 5, gold[4]), (6, 5, copper[2]),
        (3, 6, copper[1]), (4, 6, gold[5]), (5, 6, gold[4]), (6, 6, copper[2]),
        (3, 7, copper[1]), (4, 7, gold[4]), (5, 7, gold[3]), (6, 7, copper[1]),
        (3, 8, copper[1]), (4, 8, gold[4]), (5, 8, gold[3]), (6, 8, copper[2]),
        (3, 9, copper[1]), (4, 9, gold[5]), (5, 9, gold[3]), (6, 9, copper[2]),
        (3, 10, dwood[2]), (4, 10, gold[4]), (5, 10, gold[3]), (6, 10, gold[4]),
    ]
    for ax, ay, acol in left_arm:
        c.px(ax, ay, acol)

    right_arm = [
        (43, 2, copper[1]), (44, 2, gold[4]), (45, 2, dwood[1]),
        (42, 3, copper[2]), (43, 3, gold[5]), (44, 3, teal[3]), (45, 3, gold[3]), (46, 3, dwood[1]),
        (42, 4, gold[4]), (43, 4, gold[3]), (44, 4, copper[2]), (45, 4, gold[3]), (46, 4, dwood[1]),
        (41, 5, copper[2]), (42, 5, gold[4]), (43, 5, gold[3]), (44, 5, copper[2]), (45, 5, dwood[1]),
        (41, 6, copper[2]), (42, 6, gold[4]), (43, 6, gold[3]), (44, 6, dwood[2]),
        (41, 7, copper[1]), (42, 7, gold[3]), (43, 7, copper[3]), (44, 7, dwood[2]),
        (41, 8, copper[2]), (42, 8, gold[3]), (43, 8, copper[3]), (44, 8, dwood[1]),
        (41, 9, copper[2]), (42, 9, gold[4]), (43, 9, gold[2]), (44, 9, dwood[1]),
        (41, 10, gold[3]), (42, 10, gold[3]), (43, 10, copper[2]), (44, 10, dwood[1]),
    ]
    for ax, ay, acol in right_arm:
        c.px(ax, ay, acol)

    # --- CARVED GILDED FRONT RAIL & SCALLOPED TASSELED APRON (x=4..43, y=10..12) ---
    c.hline(4, 43, 10, gold[5])
    for x in range(10, 39, 4):
        c.px(x, 10, gold[3])
    for x in range(4, 44):
        if x in (4, 43):
            c.px(x, 11, dwood[2])
            c.px(x, 12, dwood[1])
        else:
            c.px(x, 11, copper[3] if (x % 3 == 0) else gold[3])
            if x % 4 in (1, 2):
                c.px(x, 12, maple[2])
                c.px(x, 13, cream[4] if x % 4 == 1 else gold[3])
            else:
                c.px(x, 12, gold[2])

    c.hline(22, 25, 10, gold[5])
    c.px(22, 11, gold[4])
    c.px(23, 11, teal[4])
    c.px(24, 11, teal[3])
    c.px(25, 11, gold[3])
    c.hline(22, 25, 12, copper[2])

    # Four carved golden cabriole feet (y=12..15)
    for lx in (4, 16, 30, 41):
        c.px(lx, 12, gold[4])
        c.px(lx + 1, 12, gold[3])
        c.px(lx + 2, 12, dwood[2])
        c.px(lx, 13, gold[5])
        c.px(lx + 1, 13, copper[3])
        c.px(lx + 2, 13, dwood[1])
        c.px(lx, 14, gold[4])
        c.px(lx + 1, 14, copper[2])
        c.px(lx, 15, dwood[1])
        c.px(lx + 1, 15, dwood[0])

    c.save("de-divan-royal")


# ---------------------------------------------------------------------------
# 9. de-dye-rack (32x32) — 염색 천 건조대 (Bazaar Dyer's 2-Rail Cloth Rack & Dye Vat)
# ---------------------------------------------------------------------------
def draw_dye_rack() -> None:
    c = Canvas(32, 32)
    ink = R["ink"]
    wood = R["wood"]
    dwood = R["darkwood"]
    cedar = R["cedar"]
    straw = R["straw"]
    yellow = R["yellow"]
    orange = R["orange"]
    blue = R["blue"]
    navy = R["navy"]
    pink = R["pink"]
    maple = R["maple"]
    brick = R["brick"]
    glass = R["glass"]

    # Grounded contact shadows for 4-post open frame + round dye vat + fallen dye droplets
    c.hline(3, 27, 25, ink[0])
    c.hline(2, 30, 29, ink[0])
    c.hline(19, 30, 30, ink[0])
    c.px(13, 27, navy[1])
    c.px(15, 28, blue[1])
    c.px(7, 27, orange[1])

    # Back wooden posts & back drying rail (Class C 3/4 depth offset: higher & darker)
    for bx in (4, 24):
        for y in range(3, 26):
            c.px(bx, y, dwood[1])
            c.px(bx + 1, y, wood[3])
        c.px(bx, 2, dwood[2])
        c.px(bx + 1, 2, cedar[3])
    c.hline(3, 26, 4, cedar[3])
    c.hline(3, 26, 5, dwood[2])

    # Open side cross-rafters connecting back posts (y=4) forward-down to front posts (y=8)
    c.line(4, 4, 2, 8, cedar[4])
    c.line(4, 5, 2, 9, dwood[2])
    c.line(25, 4, 27, 8, cedar[3])
    c.line(25, 5, 27, 9, dwood[1])

    # Back hanging cloth tails visible behind front bolts
    for y in range(10, 21):
        c.hline(6, 9, y, orange[1] if y > 17 else orange[2])
    for y in range(10, 22):
        c.hline(13, 16, y, navy[1] if y > 18 else navy[2])
    for y in range(10, 19):
        c.hline(20, 23, y, maple[1] if y > 16 else pink[1])

    # Front horizontal cedar drying pole (x=1..28, y=8..9)
    c.hline(1, 28, 8, cedar[5])
    c.hline(1, 28, 9, wood[3])
    c.px(1, 8, straw[4])
    c.px(28, 9, dwood[1])

    # --- THREE FRESHLY DYED CLOTH BOLTS BRIDGED ACROSS TOP RAILS (y=4..9) & DRAPING DOWN ---
    # 1) Left Bolt: Saffron-Turmeric Gold Cloth (x=5..10)
    for y in range(4, 9):
        for x in range(5, 11):
            if x == 5:
                col = orange[1]
            elif x == 10:
                col = orange[2]
            elif y in (4, 8):
                col = yellow[5]
            elif y == 6:
                col = orange[3]
            else:
                col = yellow[4]
            c.px(x, y, col)
    for y in range(9, 23):
        for x in range(5, 11):
            if x == 5:
                col = orange[1]
            elif x == 10:
                col = orange[0]
            elif x in (6, 8):
                col = yellow[4] if y < 18 else yellow[3]
            elif x == 7:
                col = yellow[5] if y < 15 else yellow[4]
            else:
                col = orange[3]
            c.px(x, y, col)
    # Soft natural draped bottom fold
    c.hline(6, 9, 23, orange[2])
    c.px(7, 23, yellow[3])
    c.px(7, 24, orange[3])
    c.px(8, 24, orange[1])
    c.px(7, 25, orange[4])  # hanging drip!

    # 2) Center Bolt: Deep Desert Lapis-Indigo Cloth (x=12..17)
    for y in range(4, 9):
        for x in range(12, 18):
            if x == 12:
                col = navy[1]
            elif x == 17:
                col = navy[0]
            elif y in (4, 8):
                col = blue[4]
            elif y == 6:
                col = blue[2]
            else:
                col = blue[3]
            c.px(x, y, col)
    for y in range(9, 24):
        for x in range(12, 18):
            if x == 12:
                col = navy[1]
            elif x == 17:
                col = navy[0]
            elif x == 13:
                col = blue[4] if y < 18 else blue[3]
            elif x == 15:
                col = blue[3] if y < 20 else blue[2]
            else:
                col = navy[3] if y < 17 else navy[2]
            c.px(x, y, col)
    c.hline(13, 16, 24, navy[2])
    c.px(14, 24, blue[3])
    c.px(14, 25, navy[1])
    c.px(14, 26, blue[3])

    # 3) Right Bolt: Cochineal Pomegranate Magenta-Crimson Cloth (x=19..24)
    for y in range(4, 9):
        for x in range(19, 25):
            if x == 19:
                col = pink[0]
            elif x == 24:
                col = maple[0]
            elif y in (4, 8):
                col = pink[4]
            elif y == 6:
                col = pink[2]
            else:
                col = pink[3]
            c.px(x, y, col)
    for y in range(9, 20):
        for x in range(19, 25):
            if x == 19:
                col = pink[0]
            elif x == 24:
                col = maple[0]
            elif x in (20, 22):
                col = pink[3] if y < 16 else pink[2]
            elif x == 21:
                col = pink[4] if y < 14 else pink[3]
            else:
                col = maple[3]
            c.px(x, y, col)
    c.hline(20, 23, 20, maple[2])
    c.px(21, 20, pink[3])

    # Front wooden posts (x=2..3 and x=26..27, y=7..29)
    for fx in (2, 26):
        c.px(fx, 7, straw[4])
        c.px(fx + 1, 7, straw[3])
        c.px(fx, 8, straw[5])
        c.px(fx + 1, 8, straw[2])
        for y in range(9, 29):
            c.px(fx, y, dwood[1] if fx == 26 else wood[2])
            c.px(fx + 1, y, cedar[4] if fx == 2 else cedar[3])
        c.px(fx - 1 if fx == 2 else fx, 28, cedar[3])
        c.px(fx, 29, dwood[0])
        c.px(fx + 1, 29, dwood[0])

    # --- GLAZED TERRACOTTA INDIGO DYE VAT ON BOTTOM-RIGHT (x=19..29, y=20..29) ---
    # Deep 5px 3/4 elliptical vat mouth (y=20..24) clearly revealing brimming dark indigo dye liquid!
    c.hline(21, 27, 20, brick[1])
    c.px(20, 21, brick[1])
    c.hline(21, 27, 21, brick[5])  # sunlit back terracotta rim
    c.px(28, 21, brick[1])

    # Visible 2-row brimming indigo dye pool inside terracotta basin (y=22..23)
    c.px(19, 22, brick[1])
    c.px(20, 22, brick[5])
    c.hline(21, 27, 22, blue[3])
    c.px(22, 22, glass[6])  # bright liquid reflection!
    c.px(23, 22, blue[4])
    c.px(26, 22, navy[2])
    c.px(28, 22, brick[3])
    c.px(29, 22, brick[0])

    c.px(19, 23, brick[1])
    c.px(20, 23, brick[4])
    c.hline(21, 27, 23, navy[2])
    c.px(23, 23, blue[3])
    c.px(24, 23, blue[4])  # circular ripple glint!
    c.px(28, 23, brick[2])
    c.px(29, 23, brick[0])

    # Curved front lip of terracotta pot mouth (y=24)
    c.px(19, 24, brick[1])
    c.px(20, 24, brick[4])
    c.hline(21, 26, 24, brick[6])
    c.px(27, 24, brick[4])
    c.px(28, 24, brick[2])
    c.px(29, 24, brick[0])

    # Rounded terracotta belly (y=25..29)
    pot_rows = [
        (25, 19, 29),
        (26, 19, 29),
        (27, 20, 28),
        (28, 20, 28),
        (29, 21, 27),
    ]
    for py, x0, x1 in pot_rows:
        for x in range(x0, x1 + 1):
            if x == x0:
                col = brick[1]
            elif x == x1 or py == 29:
                col = brick[0]
            elif x <= x0 + 2:
                col = brick[5] if py <= 26 else brick[4]
            elif x <= x0 + 5:
                col = brick[4] if py <= 27 else brick[3]
            elif x <= x1 - 2:
                col = brick[2]
            else:
                col = brick[1]
            c.px(x, py, col)
    # Indigo dye drip spilling over front-left lip of vat
    c.px(22, 24, blue[3])
    c.px(22, 25, blue[2])
    c.px(22, 26, navy[2])

    c.save("de-dye-rack")


# ---------------------------------------------------------------------------
# 10. de-fountain (48x48) — 청록 타일 팔각 분수 (Turquoise Zellige Octagonal Fountain)
# ---------------------------------------------------------------------------
def draw_fountain() -> None:
    c = Canvas(48, 48)
    ink = R["ink"]
    teal = R["teal"]
    glass = R["glass"]
    blue = R["blue"]
    navy = R["navy"]
    brass = R["yellow"]
    copper = R["orange"]
    cream = R["cream"]
    stone = R["stone"]
    white = R["white"]

    def oct_dist(x: float, y: float, cx: float, cy: float, rx: float, ry: float) -> float:
        ax = abs(x - cx) / rx
        ay = abs(y - cy) / ry
        return max(ax, ay, (ax + ay) * 0.715)

    # 1) Grounded octagonal contact shadow at base (y=28..46)
    for y in range(28, 47):
        for x in range(2, 47):
            if oct_dist(x, y, 24.8, 32.5, 20.8, 13.0) <= 1.0:
                c.px(x, y, ink[0])

    # 2) Exterior front octagonal zellige walls + cream sandstone base plinth
    front_rim_y: dict[int, int] = {}
    for x in range(2, 46):
        ys = [y for y in range(9, 38) if oct_dist(x, y, 23.5, 23.0, 20.5, 12.2) <= 1.0]
        if ys:
            front_rim_y[x] = max(ys)

    wall_h = 9
    for x, ry_bot in front_rim_y.items():
        for dy in range(1, wall_h + 1):
            y = ry_bot + dy
            if x in (3, 44):
                c.px(x, y, teal[0])
                continue
            if x in (14, 33):
                col = cream[4] if x == 14 else stone[2]
                if dy == wall_h:
                    col = stone[0]
                c.px(x, y, col)
                continue

            if dy == 1:
                col = teal[0] if x > 32 else teal[1]
            elif dy == wall_h - 1:
                col = cream[5] if x < 15 else (cream[4] if x <= 32 else stone[3])
            elif dy == wall_h:
                col = stone[0]
            else:
                if x < 14:
                    if dy in (2, wall_h - 2) or x in (5, 12):
                        col = cream[5] if ((x + dy) % 2 == 0) else teal[4]
                    else:
                        col = teal[4] if ((x + dy) % 3 != 0) else blue[3]
                elif x <= 32:
                    if dy in (2, wall_h - 2) or x in (16, 31):
                        col = cream[4] if ((x + dy) % 2 == 0) else teal[3]
                    elif abs(x - 20) + abs(dy - 5) == 1 or abs(x - 27) + abs(dy - 5) == 1:
                        col = brass[4]
                    elif (x in (20, 27)) and dy == 5:
                        col = cream[6]
                    else:
                        col = teal[3] if ((x + dy) % 2 == 0) else glass[3]
                else:
                    if dy in (2, wall_h - 2) or x in (35, 42):
                        col = stone[3] if ((x + dy) % 2 == 0) else teal[1]
                    else:
                        col = teal[2] if ((x + dy) % 3 != 0) else navy[2]
            c.px(x, y, col)

    # 3) Top 3/4 Foreshortened Octagonal Coping Ledge & Shimmering Water Pool (y=10..35)
    for y in range(10, 36):
        for x in range(3, 45):
            d_out = oct_dist(x, y, 23.5, 23.0, 20.5, 12.2)
            if d_out <= 1.0:
                d_in = oct_dist(x, y, 23.5, 23.2, 16.5, 9.2)
                if d_in > 1.0:
                    if d_out > 0.93:
                        col = teal[1] if (x + y < 44) else teal[0]
                    elif d_in < 1.08:
                        col = cream[6] if (x + y < 46) else cream[4]
                    else:
                        checker = ((x // 2) + (y // 2)) % 3
                        if checker == 0:
                            col = teal[5] if (x + y < 44) else teal[4]
                        elif checker == 1:
                            col = teal[4] if (x + y < 44) else teal[3]
                        else:
                            col = blue[4] if ((x + y) % 4 == 0) else cream[5]
                    c.px(x, y, col)
                else:
                    d_water = oct_dist(x, y, 23.5, 24.8, 16.5, 8.2)
                    if y < 23 and d_water > 0.94:
                        if x < 20:
                            col = teal[2] if ((x + y) % 2 == 0) else teal[1]
                        else:
                            col = teal[1] if ((x + y) % 2 == 0) else teal[0]
                        if d_water <= 1.02:
                            col = glass[5]
                        c.px(x, y, col)
                    else:
                        r_pool = math.hypot((x - 23.5) / 15.0, (y - 24.2) / 7.5)
                        if 0.72 <= r_pool <= 0.79 and ((x + y) % 2 == 0):
                            col = glass[6]
                        elif 0.44 <= r_pool <= 0.51:
                            col = white[6] if (x % 2 == 0) else glass[5]
                        elif x + y < 43:
                            col = glass[4] if ((x * 3 + y) % 5 != 0) else teal[4]
                        else:
                            col = teal[3] if ((x + y) % 4 != 0) else glass[3]
                        c.px(x, y, col)

    for x in range(5, 42):
        ry = front_rim_y.get(x)
        if ry is not None:
            c.px(x, ry - 1, cream[5] if x <= 32 else cream[3])
            c.px(x, ry, teal[1] if x <= 32 else teal[0])

    # 4) Central 2-Tier Sculpted Lotus Pedestal, Brass Dish & Bulbous Onion-Urn Spout!
    c.ellipse_fill(23.5, 24.5, 5.5, 2.6, glass[5])
    c.ellipse_fill(23.5, 24.5, 4.4, 2.0, white[6])

    # Lower cylindrical carved sandstone & turquoise pedestal with curved 3/4 ring bands (x=20..27, y=17..24)
    for y in range(17, 25):
        c.px(20, y, stone[1])
        c.px(21, y, cream[5])
        c.px(22, y, cream[6])
        c.px(23, y, cream[4])
        c.px(24, y, cream[3])
        c.px(25, y, cream[2])
        c.px(26, y, stone[2])
        c.px(27, y, stone[0])
    # Curved turquoise mosaic rings around cylindrical pedestal
    for ry_ring in (19, 22):
        for x in range(21, 27):
            drop = 1 if 23 <= x <= 24 else 0
            c.px(x, ry_ring + drop, teal[4] if x <= 23 else teal[2])
    for fx in (20, 22, 23, 25, 27):
        c.px(fx, 25, white[6] if fx <= 24 else glass[5])

    # Mid-tier scalloped brass & turquoise lotus basin (x=15..32, y=11..17)
    c.hline(18, 29, 17, copper[1])
    c.hline(17, 30, 16, brass[2])
    c.hline(19, 28, 16, brass[4])
    for x in range(15, 33):
        if x in (15, 32):
            c.px(x, 13, copper[1])
            c.px(x, 14, copper[0])
        else:
            c.px(x, 14, brass[5] if (x < 24 and x % 2 == 0) else (brass[4] if x < 26 else brass[2]))
            c.px(x, 15, copper[3] if x < 24 else copper[1])
    c.hline(18, 29, 11, copper[1])
    c.hline(16, 31, 12, brass[5])
    c.px(16, 12, copper[1])
    c.px(31, 12, copper[1])
    c.hline(17, 30, 12, glass[5])
    c.hline(17, 30, 13, white[6])
    c.px(16, 13, brass[5])
    c.px(31, 13, brass[3])

    # Sparkling water streams cascading from mid-tier dish into main pool
    water_streams = [
        (16, 14, 15, 23),
        (19, 15, 18, 24),
        (23, 15, 23, 25),
        (28, 15, 29, 24),
        (31, 14, 32, 23),
    ]
    for wx0, wy0, wx1, wy1 in water_streams:
        for step in range(wy1 - wy0 + 1):
            wy = wy0 + step
            wx = wx0 if step < (wy1 - wy0) // 2 else wx1
            col = white[6] if (step % 2 == 0) else glass[5]
            c.px(wx, wy, col)
        c.px(wx1 - 1, wy1, white[6])
        c.px(wx1 + 1, wy1, glass[6])

    # Sculpted Arabian Onion-Urn Hammered Brass Top Spout (y=5..12, contoured silhouette!)
    urn_rows = [
        # y=5 flared nozzle mouth (x=22..25)
        (5, 22, [copper[1], brass[5], brass[4], copper[2]]),
        # y=6 slender upper neck (x=22..25)
        (6, 22, [copper[1], brass[4], brass[3], copper[1]]),
        # y=7 upper shoulder (x=21..26)
        (7, 21, [copper[1], brass[5], brass[5], brass[4], copper[2], copper[0]]),
        # y=8 widest bulbous onion belly with turquoise zellige jewel band (x=20..27)
        (8, 20, [copper[1], brass[5], teal[4], teal[5], teal[3], brass[3], copper[2], copper[0]]),
        # y=9 lower bulbous belly (x=20..27)
        (9, 20, [copper[1], brass[4], brass[5], brass[4], brass[3], copper[3], copper[1], copper[0]]),
        # y=10 tapered waist (x=21..26)
        (10, 21, [copper[1], brass[4], brass[3], copper[3], copper[2], copper[0]]),
        # y=11-12 pedestal foot sitting in upper basin foam (x=21..26)
        (11, 21, [copper[1], brass[5], brass[4], brass[3], copper[2], copper[0]]),
        (12, 22, [white[6], brass[4], brass[3], white[6]]),
    ]
    for uy, ux0, ucols in urn_rows:
        for i, ucol in enumerate(ucols):
            c.px(ux0 + i, uy, ucol)

    # Crown of lively water arcs erupting from top nozzle (y=1..11)
    jet_pixels = [
        (23, 1, white[6]), (24, 1, white[6]),
        (22, 2, white[6]), (23, 2, glass[6]), (24, 2, white[6]), (25, 2, glass[5]),
        (23, 3, white[6]), (24, 3, glass[6]),
        (23, 4, white[6]), (24, 4, white[6]),
        (21, 2, glass[6]), (20, 3, white[6]), (19, 4, glass[5]), (18, 6, white[6]),
        (18, 8, glass[5]), (17, 10, white[6]), (17, 11, glass[6]),
        (21, 4, white[6]), (20, 6, glass[6]), (20, 8, white[6]), (19, 10, glass[5]),
        (26, 2, glass[6]), (27, 3, white[6]), (28, 4, glass[5]), (29, 6, white[6]),
        (29, 8, glass[5]), (30, 10, white[6]), (30, 11, glass[6]),
        (26, 4, white[6]), (27, 6, glass[6]), (27, 8, white[6]), (28, 10, glass[5]),
        (16, 5, white[6]), (31, 5, glass[6]), (14, 19, white[6]), (33, 19, glass[6]),
    ]
    for jx, jy, jcol in jet_pixels:
        c.px(jx, jy, jcol)

    c.save("de-fountain")


def main() -> None:
    draw_acacia()
    draw_banner_pole()
    draw_campfire()
    draw_carpet_rack()
    draw_carpet_stack()
    draw_column()
    draw_column_broken()
    draw_divan_royal()
    draw_dye_rack()
    draw_fountain()
    print(f"Generated 10 sprites in {OUT_DIR}")


if __name__ == "__main__":
    main()
