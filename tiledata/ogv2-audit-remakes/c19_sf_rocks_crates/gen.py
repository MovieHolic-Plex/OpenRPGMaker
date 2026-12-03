#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for c19_sf_rocks_crates.

Generates 6 Gold-standard 3/4 top-down sci-fi colony rocks, cargo crates & vending
sprites for sf_station using strictly the locked fable-city.json palette, binary
alpha (0 or 255), material-tinted outlines (#000000 == 0px), and crisp 3/4 planes.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def load_ramps(path: Path) -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            r = int(hx[1:3], 16)
            g = int(hx[3:5], 16)
            b = int(hx[5:7], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


class Canvas:
    def __init__(self, w: int, h: int, ramps: dict[str, list[tuple[int, int, int, int]]]) -> None:
        self.w = w
        self.h = h
        self.ramps = ramps
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.pix = self.im.load()

    def c(self, ramp: str, idx: int) -> tuple[int, int, int, int]:
        return self.ramps[ramp][idx]

    def px(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def poly(self, pts: list[tuple[int, int]], col: tuple[int, int, int, int]) -> None:
        mask = Image.new("1", (self.w, self.h), 0)
        ImageDraw.Draw(mask).polygon(pts, fill=1, outline=1)
        mp = mask.load()
        for y in range(self.h):
            for x in range(self.w):
                if mp[x, y]:
                    self.pix[x, y] = col

    def polyline(self, pts: list[tuple[int, int]], col: tuple[int, int, int, int], closed: bool = False) -> None:
        for i in range(len(pts) - 1):
            self.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], col)
        if closed and len(pts) >= 2:
            self.line(pts[-1][0], pts[-1][1], pts[0][0], pts[0][1], col)

    def save(self, name: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / name
        self.im.save(out, format="PNG")
        return out


# ---------------------------------------------------------------------------
# 1. sf-ogv2-boulder-cluster.png (48x32, 3x2)
# ---------------------------------------------------------------------------
def build_boulder_cluster(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(48, 32, ramps)
    c = cv.c

    # Opaque bottom-right lunar dust & cast ground shadow
    cv.poly([(6, 25), (25, 24), (45, 25), (46, 28), (42, 30), (26, 30), (14, 31), (6, 29), (4, 27)], c("kuro", 0))
    cv.poly([(5, 25), (18, 24), (38, 25), (43, 27), (35, 29), (15, 29), (5, 28)], c("pavement", 0))
    # Regolith dust fringes along shadow edge
    for dx, dy, ci in [(4, 26, 2), (5, 27, 1), (44, 25, 2), (45, 26, 1), (31, 29, 1), (10, 29, 1)]:
        cv.px(dx, dy, c("pavement", ci))

    # --- BOULDER A: Rear-left tall faceted basalt mass (x=3..25, y=2..26) ---
    cv.poly([(7, 2), (16, 2), (23, 5), (25, 10), (25, 23), (20, 26), (7, 26), (3, 22), (3, 9)], c("kuro", 0))
    # Left sunlit cliff facet
    cv.poly([(4, 9), (7, 4), (10, 9), (10, 24), (7, 25), (4, 21)], c("kawara", 4))
    cv.poly([(4, 17), (10, 18), (10, 24), (7, 25), (4, 21)], c("kawara", 3))
    cv.hline(5, 9, 17, c("kawara", 5))  # horizontal basalt strata catchlight
    # Center fractured vertical cliff
    cv.poly([(10, 9), (18, 10), (18, 25), (10, 25)], c("kawara", 2))
    cv.poly([(10, 10), (14, 10), (14, 23), (10, 24)], c("kawara", 3))
    # Right deep-shaded facet
    cv.poly([(18, 10), (24, 9), (24, 23), (18, 25)], c("kawara", 1))
    cv.vline(24, 10, 22, c("kuro", 1))

    # Sunlit stepped top ridges of Boulder A (~9px tall = 38% of rock A)
    # Upper-left main basalt table
    cv.poly([(7, 3), (16, 3), (18, 6), (15, 10), (9, 10), (5, 8)], c("kawara", 6))
    cv.hline(7, 15, 3, c("kawara", 7))
    cv.line(5, 8, 7, 3, c("kawara", 7))
    cv.line(6, 8, 10, 10, c("kawara", 7))
    # Lower-right stepped terrace shelf on Boulder A
    cv.poly([(16, 5), (22, 6), (24, 9), (19, 11), (15, 10)], c("kawara", 5))
    cv.line(16, 5, 22, 6, c("kawara", 6))
    cv.line(15, 6, 17, 9, c("kawara", 2))  # step riser shadow
    # Lunar impact pockmark crater on Boulder A crown
    cv.rect(10, 5, 13, 7, c("kawara", 4))
    cv.hline(10, 12, 5, c("kawara", 2))
    cv.px(10, 6, c("kawara", 2))
    cv.hline(11, 13, 7, c("kawara", 7))
    cv.px(13, 6, c("kawara", 7))
    # Basalt fracture cracks + glowing cyan-teal crystal vein on Boulder A
    cv.line(10, 10, 10, 24, c("kuro", 1))
    cv.line(18, 10, 17, 23, c("kuro", 0))
    # Alien mineral crystal vein in central cleft
    for vx, vy, col in [
        (13, 12, c("teal", 1)), (14, 12, c("glass", 5)),
        (13, 13, c("glass", 6)), (14, 13, c("teal", 4)),
        (14, 14, c("teal", 5)), (15, 14, c("teal", 2)),
        (14, 15, c("glass", 4)), (15, 15, c("glass", 6)),
        (15, 16, c("teal", 3)), (15, 17, c("teal", 4)),
        (16, 17, c("teal", 1)), (15, 18, c("glass", 3)),
    ]:
        cv.px(vx, vy, col)
    # Material-tinted NW outline on Boulder A
    cv.line(3, 9, 7, 2, c("kawara", 1))
    cv.hline(7, 16, 2, c("kawara", 1))

    # --- BOULDER B: Right interlocking craggy boulder (x=21..44, y=6..28) ---
    cv.poly([(25, 6), (36, 6), (42, 9), (44, 14), (44, 24), (39, 28), (26, 28), (21, 24), (21, 12)], c("kuro", 0))
    # Vertical cliff facets of Boulder B
    # Left-front sunlit/mid facet
    cv.poly([(22, 13), (31, 15), (31, 26), (25, 27), (22, 23)], c("ibushi", 3))
    cv.poly([(22, 13), (27, 14), (27, 20), (22, 19)], c("ibushi", 4))
    cv.hline(23, 30, 20, c("ibushi", 5))  # stepped rock shelf lip
    cv.hline(23, 30, 19, c("ibushi", 1))  # undercut crack
    # Center cliff facet
    cv.poly([(31, 15), (38, 14), (38, 27), (31, 27)], c("ibushi", 2))
    cv.line(32, 16, 36, 24, c("kuro", 0))  # diagonal fracture
    cv.line(32, 17, 35, 24, c("ibushi", 4))  # fracture lower lip highlight
    # Right deep shadow facet
    cv.poly([(38, 14), (43, 12), (43, 24), (38, 27)], c("ibushi", 1))
    cv.vline(42, 13, 23, c("kuro", 1))

    # Sunlit 3/4 top crown of Boulder B (y=7..15, ~8px = 38% of height)
    cv.poly([(25, 7), (35, 7), (38, 10), (35, 15), (27, 15), (22, 12)], c("ibushi", 5))
    cv.hline(25, 34, 7, c("ibushi", 7))
    cv.line(22, 12, 25, 7, c("ibushi", 7))
    cv.hline(26, 35, 8, c("ibushi", 6))
    cv.line(23, 12, 28, 14, c("ibushi", 6))
    # Secondary east bevel plane on crown
    cv.poly([(35, 7), (41, 10), (43, 13), (38, 14), (35, 14)], c("ibushi", 4))
    cv.line(35, 7, 41, 10, c("ibushi", 5))
    # Impact pockmark on Boulder B crown
    cv.rect(30, 10, 33, 12, c("ibushi", 3))
    cv.hline(30, 32, 10, c("ibushi", 2))
    cv.px(30, 11, c("ibushi", 2))
    cv.hline(31, 33, 12, c("ibushi", 7))
    # Interlocking seam shadow + secondary mineral crystal cluster between A & B
    cv.line(21, 12, 22, 21, c("kuro", 0))
    for vx, vy, col in [
        (23, 15, c("glass", 6)), (24, 15, c("teal", 4)),
        (23, 16, c("teal", 5)), (24, 16, c("glass", 4)),
        (24, 17, c("teal", 2)), (35, 19, c("glass", 5)), (35, 20, c("teal", 3)),
    ]:
        cv.px(vx, vy, col)
    cv.hline(25, 36, 6, c("ibushi", 1))

    # --- BOULDER C: Foreground lower-center wedged boulder (x=11..29, y=15..29) ---
    # Separation shadow cast behind C onto A & B
    cv.hline(13, 27, 15, c("kuro", 0))
    cv.poly([(14, 16), (24, 16), (28, 19), (29, 26), (25, 29), (14, 29), (11, 26), (11, 19)], c("kuro", 0))
    # Sunlit 3/4 top wedge of Boulder C (y=17..22, 6px = 43% of its 14px height)
    cv.poly([(14, 17), (23, 17), (27, 20), (23, 22), (14, 22), (12, 19)], c("kawara", 5))
    cv.hline(14, 22, 17, c("kawara", 7))
    cv.line(12, 19, 14, 17, c("kawara", 7))
    cv.hline(14, 23, 18, c("kawara", 6))
    cv.poly([(23, 17), (27, 20), (24, 22), (22, 21)], c("kawara", 4))
    # Pockmark on C
    cv.px(18, 19, c("kawara", 3))
    cv.px(19, 20, c("kawara", 7))
    # Vertical front facets of Boulder C (y=22..28)
    cv.poly([(12, 20), (16, 22), (16, 28), (14, 28), (12, 25)], c("kawara", 4))
    cv.poly([(16, 22), (23, 22), (23, 28), (16, 28)], c("kawara", 2))
    cv.hline(16, 22, 22, c("kawara", 6))  # crisp front ridge bevel
    cv.poly([(23, 22), (28, 20), (28, 26), (24, 28), (23, 28)], c("kawara", 1))
    cv.line(19, 23, 20, 27, c("kuro", 1))
    cv.px(18, 25, c("teal", 4))
    cv.px(18, 24, c("glass", 6))

    # --- Foreground lunar basalt pebbles ---
    # Left pebble (x=2..5, y=25..28)
    cv.rect(2, 26, 5, 28, c("kuro", 0))
    cv.hline(2, 4, 25, c("kawara", 6))
    cv.hline(2, 4, 26, c("kawara", 4))
    cv.px(4, 27, c("kawara", 2))
    # Right pebble (x=42..45, y=26..29)
    cv.rect(42, 27, 45, 29, c("kuro", 0))
    cv.hline(42, 44, 26, c("ibushi", 6))
    cv.hline(42, 44, 27, c("ibushi", 3))
    cv.px(44, 28, c("ibushi", 1))

    return cv.save("sf-ogv2-boulder-cluster.png")


# ---------------------------------------------------------------------------
# 2. sf-ogv2-rock-regolith-l.png (32x32, 2x2)
# ---------------------------------------------------------------------------
def build_rock_regolith_l(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(32, 32, ramps)
    c = cv.c

    # Opaque ground shadow (bottom-right)
    cv.poly([(6, 24), (27, 23), (30, 26), (29, 29), (21, 30), (8, 30), (4, 27)], c("ink", 0))
    cv.poly([(6, 24), (24, 24), (27, 27), (19, 29), (7, 28)], c("pavement", 0))

    # Main Meteorite Regolith Boulder silhouette (x=3..26, y=2..28)
    cv.poly([(9, 2), (19, 2), (24, 5), (26, 10), (26, 23), (21, 27), (10, 28), (4, 24), (3, 16), (4, 8)], c("stone", 0))

    # Vertical cliff faces (y=12..27)
    # Left sunlit vertical facet
    cv.poly([(4, 9), (10, 12), (10, 26), (5, 23), (4, 16)], c("stone", 4))
    cv.poly([(4, 18), (10, 19), (10, 26), (5, 23)], c("stone", 3))
    cv.hline(5, 9, 18, c("stone", 5))   # stepped ledge highlight
    cv.hline(5, 9, 17, c("stone", 1))   # horizontal fracture shadow

    # Center broad layered cliff face
    cv.poly([(10, 12), (19, 13), (19, 27), (10, 27)], c("pavement", 3))
    cv.poly([(10, 13), (15, 13), (14, 21), (10, 21)], c("stone", 3))
    cv.poly([(10, 22), (19, 22), (19, 27), (10, 27)], c("pavement", 2))
    # Stepped cliff fractures across center face
    cv.line(10, 18, 18, 20, c("ink", 0))
    cv.line(11, 19, 18, 21, c("stone", 5))
    cv.line(11, 23, 17, 24, c("stone", 1))
    cv.line(12, 24, 16, 25, c("stone", 4))
    # Metallic iron-nickel chondrite flecks embedded in meteorite cliff
    cv.px(13, 15, c("steel", 6))
    cv.px(14, 15, c("steel", 4))
    cv.px(12, 16, c("orange", 3))
    cv.px(16, 16, c("steel", 5))
    cv.px(15, 22, c("steel", 5))

    # Right deep-shaded vertical facet
    cv.poly([(19, 13), (25, 10), (25, 22), (20, 26), (19, 26)], c("pavement", 1))
    cv.poly([(19, 13), (22, 12), (22, 20), (19, 21)], c("stone", 1))
    cv.line(20, 19, 24, 17, c("ink", 0))
    cv.line(20, 20, 24, 18, c("pavement", 2))

    # Sharp sunlit beveled rock crown (y=3..13, 10-11px = ~41% of boulder height)
    # Main upper crown plateau
    cv.poly([(9, 3), (19, 3), (22, 6), (19, 12), (10, 12), (5, 9)], c("stone", 5))
    # Crisp NW sunlit bevel edges
    cv.hline(9, 18, 3, c("stone", 6))
    cv.line(5, 9, 9, 3, c("stone", 6))
    cv.hline(9, 17, 4, c("ibushi", 7))
    cv.line(6, 9, 9, 4, c("ibushi", 6))
    # Front-crown chiseled bevel lip (y=11..12)
    cv.hline(10, 18, 12, c("stone", 6))
    cv.line(5, 9, 10, 12, c("stone", 6))
    # Stepped right bevel shelf of crown
    cv.poly([(19, 4), (23, 6), (25, 10), (19, 12)], c("stone", 4))
    cv.line(19, 4, 23, 6, c("stone", 5))
    cv.line(19, 6, 20, 11, c("stone", 2))

    # Regmaglypt meteorite ablation craters on crown
    # Main crater (x=11..15, y=6..9)
    cv.rect(11, 6, 15, 9, c("stone", 3))
    cv.hline(11, 14, 6, c("stone", 2))
    cv.vline(11, 6, 8, c("stone", 2))
    cv.px(12, 7, c("pavement", 2))
    cv.hline(12, 15, 9, c("stone", 6))
    cv.vline(15, 7, 9, c("stone", 6))
    # Secondary small pit (x=17..19, y=8..9)
    cv.px(17, 8, c("stone", 2))
    cv.px(18, 8, c("stone", 3))
    cv.px(18, 9, c("stone", 6))

    # Material-tinted NW outline
    cv.line(4, 8, 9, 2, c("stone", 1))
    cv.hline(9, 19, 2, c("stone", 1))

    # Surrounding gravel pebbles (5 faceted chunks)
    # 1. NW small pebble (x=1..3, y=21..23)
    cv.rect(1, 22, 3, 23, c("ink", 0))
    cv.hline(1, 2, 21, c("stone", 5))
    cv.px(2, 22, c("stone", 3))
    # 2. SW faceted pebble (x=2..5, y=26..29)
    cv.rect(2, 27, 5, 29, c("ink", 0))
    cv.hline(2, 4, 26, c("stone", 6))
    cv.hline(2, 4, 27, c("stone", 4))
    cv.px(4, 28, c("stone", 2))
    # 3. South-center chip (x=9..11, y=29..30)
    cv.hline(9, 10, 29, c("stone", 5))
    cv.hline(9, 11, 30, c("ink", 0))
    # 4. SE medium gravel chunk (x=24..28, y=27..30)
    cv.rect(24, 28, 28, 30, c("ink", 0))
    cv.hline(25, 27, 27, c("stone", 5))
    cv.hline(24, 27, 28, c("stone", 3))
    cv.px(27, 29, c("pavement", 1))
    # 5. NE gravel pebble (x=27..30, y=20..22)
    cv.rect(27, 21, 30, 22, c("ink", 0))
    cv.hline(27, 29, 20, c("stone", 5))
    cv.hline(27, 29, 21, c("pavement", 3))

    return cv.save("sf-ogv2-rock-regolith-l.png")


# ---------------------------------------------------------------------------
# 3. sf-ogv2-crate-stack.png (32x32, 2x2)
# ---------------------------------------------------------------------------
def build_crate_stack(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(32, 32, ramps)
    c = cv.c

    # Ground shadow (bottom-right)
    cv.rect(3, 28, 30, 30, c("kuro", 0))
    cv.rect(17, 29, 31, 31, c("kuro", 0))
    cv.hline(2, 16, 29, c("asphalt", 0))
    cv.px(31, 28, c("asphalt", 0))

    # --- BASE CRATE 1 (Left: x=1..15, y=13..28) ---
    cv.rect(1, 13, 15, 28, c("kuro", 0))
    cv.hline(2, 14, 13, c("steel", 1))
    cv.vline(1, 14, 27, c("steel", 1))
    # Beveled sunlit 3/4 lid (y=14..18)
    cv.rect(2, 14, 14, 18, c("steel", 5))
    cv.hline(2, 14, 14, c("coolwhite", 5))
    cv.vline(2, 14, 18, c("coolwhite", 4))
    cv.rect(4, 15, 13, 17, c("steel", 4))
    # Lid handle clasp on left crate
    cv.hline(4, 6, 16, c("steel", 1))
    cv.hline(4, 6, 17, c("coolwhite", 4))
    # Front vertical face (y=19..27)
    cv.rect(2, 19, 14, 27, c("steel", 3))
    cv.hline(2, 14, 19, c("coolwhite", 4))  # crisp lid-front edge
    # Corner bumpers
    cv.rect(2, 19, 3, 27, c("steel", 4))
    cv.px(2, 19, c("coolwhite", 5))
    cv.rect(13, 19, 14, 27, c("steel", 2))
    # Recessed interior panel
    cv.rect(4, 20, 12, 26, c("tile", 2))
    cv.hline(4, 12, 20, c("tile", 1))
    # Hazard orange diagonal stripe decal (y=21..22)
    for sx in range(4, 13):
        is_orange = ((sx - 4) % 3 != 2)
        cv.px(sx, 21, c("orange", 4) if is_orange else c("kuro", 1))
        cv.px(sx, 22, c("orange", 3) if ((sx - 3) % 3 != 2) else c("kuro", 1))
    # Recessed front clasp & cyan LED
    cv.rect(7, 24, 9, 25, c("steel", 1))
    cv.px(8, 24, c("coolwhite", 4))
    cv.px(5, 25, c("glass", 6))
    # Reinforced base feet
    cv.hline(2, 4, 27, c("steel", 2))
    cv.hline(12, 14, 27, c("steel", 1))

    # --- BASE CRATE 2 (Right, stepped 1px forward: x=15..29, y=14..29) ---
    cv.rect(15, 14, 29, 29, c("kuro", 0))
    cv.hline(16, 28, 14, c("steel", 1))
    # Beveled sunlit 3/4 lid (y=15..19)
    cv.rect(16, 15, 28, 19, c("steel", 5))
    cv.hline(16, 27, 15, c("coolwhite", 4))
    cv.vline(16, 15, 19, c("coolwhite", 4))
    cv.rect(18, 16, 26, 18, c("tile", 4))
    cv.hline(24, 26, 17, c("steel", 1))  # right lid clasp
    # Shaded right bevel of lid
    cv.vline(28, 15, 19, c("steel", 3))
    # Front vertical face (y=20..28)
    cv.rect(16, 20, 28, 28, c("steel", 3))
    cv.hline(16, 27, 20, c("coolwhite", 4))
    # Left & right titanium bumpers
    cv.rect(16, 20, 17, 28, c("steel", 4))
    cv.rect(27, 20, 28, 28, c("steel", 1))
    cv.vline(26, 20, 28, c("steel", 2))
    # Recessed bay (x=18..25, y=21..27)
    cv.rect(18, 21, 25, 27, c("tile", 1))
    cv.vline(20, 24, 27, c("tile", 2))
    cv.vline(23, 24, 27, c("tile", 2))
    # Glowing cyan logistics stripe decal (y=22..23)
    cv.hline(18, 25, 22, c("glass", 6))
    cv.hline(18, 23, 23, c("glass", 4))
    cv.hline(24, 25, 23, c("teal", 3))
    # Clasp + amber indicator pip
    cv.rect(21, 25, 22, 26, c("steel", 4))
    cv.px(19, 26, c("orange", 4))

    # --- Cast shadow from Top Crate onto Base Lids ---
    cv.rect(7, 16, 25, 17, c("kuro", 1))
    cv.hline(16, 25, 18, c("steel", 2))

    # --- TOP OFFSET/ANGLED CRATE (x=6..24, y=2..16) ---
    # Chamfered outer silhouette
    cv.poly([(8, 2), (22, 2), (24, 4), (24, 15), (23, 16), (7, 16), (6, 15), (6, 4)], c("kuro", 0))
    cv.hline(8, 22, 2, c("steel", 1))
    cv.line(6, 4, 8, 2, c("steel", 1))
    cv.vline(6, 4, 14, c("steel", 1))

    # Beveled sunlit 3/4 lid (y=3..8, 6px interior = ~43% of crate height)
    cv.poly([(8, 3), (22, 3), (23, 4), (23, 8), (7, 8), (7, 4)], c("steel", 5))
    cv.hline(8, 21, 3, c("coolwhite", 5))
    cv.vline(7, 4, 8, c("coolwhite", 5))
    cv.px(8, 4, c("coolwhite", 5))
    # Recessed inner top deck (x=9..21, y=4..7)
    cv.rect(9, 4, 21, 7, c("steel", 4))
    # Raised stiffening ribs on lid
    for rx in (12, 15, 18):
        cv.vline(rx, 4, 7, c("coolwhite", 4))
        cv.vline(rx + 1, 4, 7, c("steel", 3))
    # Recessed dark handle clasps on left & right of lid
    cv.rect(9, 5, 10, 6, c("steel", 1))
    cv.hline(9, 10, 7, c("coolwhite", 4))
    cv.rect(20, 5, 21, 6, c("steel", 1))
    cv.hline(20, 21, 7, c("coolwhite", 3))
    # Right lid bevel shade
    cv.vline(23, 4, 8, c("steel", 3))

    # Front vertical face of top crate (y=9..15)
    cv.rect(7, 9, 23, 15, c("steel", 3))
    cv.hline(7, 22, 9, c("coolwhite", 5))  # bright sunlit front bevel
    # Reinforced corner bumpers
    cv.rect(7, 9, 8, 15, c("steel", 4))
    cv.px(7, 9, c("coolwhite", 5))
    cv.rect(22, 9, 23, 15, c("steel", 2))
    cv.vline(23, 10, 15, c("steel", 1))
    # Recessed front armor plate
    cv.rect(9, 10, 21, 14, c("tile", 2))
    cv.hline(9, 21, 10, c("tile", 1))
    # Central recessed lid latch clasp
    cv.rect(14, 9, 16, 12, c("steel", 1))
    cv.px(15, 10, c("coolwhite", 5))
    cv.px(15, 11, c("steel", 4))
    # Left hazard orange + white stencil decal
    cv.rect(10, 12, 12, 13, c("orange", 4))
    cv.px(10, 12, c("orange", 5))
    cv.px(12, 13, c("orange", 3))
    cv.px(13, 12, c("coolwhite", 5))
    # Right cyan stripe decal & LED
    cv.hline(18, 20, 12, c("glass", 6))
    cv.hline(18, 20, 13, c("teal", 4))
    cv.px(17, 13, c("orange", 5))

    return cv.save("sf-ogv2-crate-stack.png")


# ---------------------------------------------------------------------------
# 4. sf-ogv2-cargo-container-int.png (32x32, 2x2)
# ---------------------------------------------------------------------------
def build_cargo_container_int(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(32, 32, ramps)
    c = cv.c

    # Opaque ground shadow (bottom-right)
    cv.poly([(4, 27), (29, 26), (31, 28), (30, 30), (5, 30), (3, 28)], c("kuro", 0))
    cv.hline(4, 28, 30, c("ink", 0))

    # Heavy Armored Colony Cargo Pod outer silhouette (x=2..28, y=3..28)
    cv.poly([(4, 3), (26, 3), (28, 5), (28, 26), (26, 28), (4, 28), (2, 26), (2, 5)], c("kuro", 0))
    cv.hline(5, 25, 3, c("cha", 1))
    cv.vline(2, 5, 25, c("steel", 1))

    # --- SUNLIT RIBBED AMBER-BROWN TOP LID (y=4..13, 10px = 40% of pod height) ---
    cv.rect(3, 4, 27, 13, c("orange", 3))
    # Sunlit NW zone & shaded SE zone on amber lid
    cv.rect(5, 4, 24, 8, c("orange", 4))
    cv.hline(5, 24, 4, c("orange", 5))
    cv.hline(5, 18, 5, c("cha", 7))
    cv.rect(5, 10, 25, 12, c("floorwood", 4))
    cv.hline(5, 25, 13, c("orange", 5))  # bright front lid lip bevel

    # 4 raised structural ribs across amber top lid (x=8, 12, 17, 21)
    for rx in (8, 12, 17, 21):
        cv.vline(rx, 5, 12, c("orange", 5))
        cv.vline(rx + 1, 5, 12, c("floorwood", 2))
    # Central recessed spine band on top lid
    cv.hline(6, 24, 8, c("floorwood", 3))
    cv.hline(6, 24, 9, c("orange", 4))

    # 4 Reinforced steel corner bumper caps on top lid
    # NW bumper
    cv.rect(3, 4, 5, 6, c("steel", 5))
    cv.px(3, 4, c("coolwhite", 5))
    cv.px(5, 6, c("steel", 2))
    # NE bumper
    cv.rect(25, 4, 27, 6, c("steel", 4))
    cv.px(25, 4, c("coolwhite", 4))
    cv.vline(27, 5, 6, c("steel", 2))
    # SW lid corner bumper
    cv.rect(3, 11, 5, 13, c("steel", 5))
    cv.px(3, 11, c("coolwhite", 5))
    cv.px(4, 12, c("steel", 2))
    # SE lid corner bumper
    cv.rect(25, 11, 27, 13, c("steel", 3))
    cv.px(25, 11, c("steel", 5))
    cv.px(27, 13, c("steel", 1))

    # --- ARMORED VERTICAL FRONT FACE (y=14..25) ---
    # Lid-to-body dark gasket seam
    cv.hline(3, 27, 14, c("cha", 0))
    # Left & Right heavy reinforced vertical corner bumpers
    cv.rect(3, 14, 5, 26, c("steel", 4))
    cv.vline(3, 14, 25, c("steel", 5))
    cv.vline(5, 14, 26, c("steel", 2))
    cv.rect(25, 14, 27, 26, c("steel", 2))
    cv.vline(25, 14, 25, c("steel", 3))
    cv.vline(27, 14, 26, c("steel", 1))
    # Caution yellow/dark bumper ticks near bottom corners
    cv.px(3, 23, c("yellow", 4))
    cv.px(4, 23, c("kuro", 1))
    cv.px(3, 24, c("kuro", 1))
    cv.px(4, 24, c("yellow", 3))
    cv.px(26, 23, c("yellow", 3))
    cv.px(25, 24, c("yellow", 3))

    # Amber-brown armored front hull bay (x=6..24, y=15..25)
    cv.rect(6, 15, 24, 25, c("floorwood", 2))
    cv.rect(6, 15, 14, 24, c("floorwood", 3))
    cv.hline(6, 24, 15, c("cha", 2))
    # Vertical corrugated armor ribs on front hull
    for rx in (7, 10, 20, 23):
        cv.vline(rx, 16, 24, c("floorwood", 4))
        cv.vline(rx + 1, 16, 24, c("floorwood", 1))

    # Two heavy bolted steel clamp latches bridging lid & hull (x=8..10, x=20..22)
    for lx in (8, 20):
        cv.rect(lx, 11, lx + 2, 17, c("steel", 1))
        cv.rect(lx + 1, 11, lx + 1, 16, c("steel", 5))
        cv.px(lx + 1, 11, c("coolwhite", 5))  # upper bolt
        cv.px(lx + 1, 16, c("coolwhite", 4))  # lower bolt

    # Central recessed status LED & manifest panel (x=12..18, y=16..22)
    cv.rect(12, 16, 18, 22, c("kuro", 1))
    cv.hline(12, 18, 22, c("steel", 3))
    # Glowing green status LED + halo
    cv.rect(13, 17, 14, 18, c("green", 3))
    cv.px(13, 17, c("green", 5))
    cv.px(14, 18, c("green", 4))
    # Secondary amber lock LED
    cv.px(13, 20, c("orange", 5))
    # Crisp white data stencil lines
    cv.hline(16, 17, 17, c("coolwhite", 4))
    cv.hline(16, 17, 19, c("steel", 5))
    cv.px(16, 20, c("glass", 5))

    # --- HEAVY STEEL SKID BASE (y=26..27) ---
    cv.rect(4, 26, 26, 27, c("steel", 2))
    cv.hline(4, 25, 26, c("steel", 3))
    # Recessed dark forklift pockets
    cv.hline(7, 11, 27, c("kuro", 0))
    cv.hline(19, 23, 27, c("kuro", 0))

    return cv.save("sf-ogv2-cargo-container-int.png")


# ---------------------------------------------------------------------------
# 5. sf-ogv2-cargo-pallet.png (32x16, 2x1)
# ---------------------------------------------------------------------------
def build_cargo_pallet(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(32, 16, ramps)
    c = cv.c

    # Opaque ground shadow (bottom-right)
    cv.rect(3, 13, 30, 15, c("kuro", 0))
    cv.px(31, 14, c("asphalt", 0))
    cv.px(2, 14, c("asphalt", 0))

    # --- LOW STEEL CARGO PALLET BASE (x=1..29, y=9..14) ---
    cv.rect(1, 9, 29, 14, c("kuro", 0))
    # Visible 3/4 sunlit steel deck top (y=9..11)
    cv.rect(2, 9, 28, 11, c("steel", 4))
    cv.hline(2, 27, 9, c("steel", 5))
    cv.vline(2, 9, 11, c("coolwhite", 4))
    cv.hline(2, 28, 11, c("steel", 6))  # front deck bevel highlight
    # Front steel skirt with forklift slots (y=12..14)
    cv.rect(2, 12, 28, 14, c("steel", 2))
    cv.vline(2, 12, 14, c("steel", 3))
    cv.vline(28, 12, 14, c("steel", 1))
    # Left & right dark forklift slots
    cv.rect(5, 12, 10, 13, c("kuro", 0))
    cv.hline(5, 10, 14, c("steel", 3))
    cv.rect(19, 12, 24, 13, c("kuro", 0))
    cv.hline(19, 24, 14, c("steel", 3))
    # Center pallet pillar with yellow safety tick
    cv.rect(13, 12, 16, 14, c("steel", 3))
    cv.hline(14, 15, 13, c("yellow", 4))

    # --- LEFT CARGO: Strapped Supply Boxes (x=3..17, y=1..10) ---
    # Box A: Rear-left tan polymer supply crate (x=3..11, y=1..10)
    cv.rect(3, 1, 11, 10, c("cha", 1))
    # 3/4 sunlit top plane (y=1..4)
    cv.rect(4, 1, 10, 4, c("cream", 4))
    cv.hline(4, 10, 1, c("cream", 6))
    cv.vline(4, 1, 4, c("cream", 5))
    # Shaded vertical front (y=5..9)
    cv.rect(4, 5, 10, 9, c("cream", 2))
    cv.hline(4, 10, 5, c("cream", 5))
    cv.vline(4, 5, 9, c("cream", 3))
    cv.vline(10, 5, 9, c("cream", 1))

    # Box B: Front-center compact titanium-slate case (x=10..17, y=4..10)
    cv.rect(10, 4, 17, 10, c("steel", 1))
    # 3/4 sunlit top lid (y=4..6)
    cv.rect(11, 4, 16, 6, c("coolwhite", 3))
    cv.hline(11, 16, 4, c("coolwhite", 5))
    # Vertical front (y=7..9)
    cv.rect(11, 7, 16, 9, c("tile", 3))
    cv.hline(11, 16, 7, c("coolwhite", 4))
    cv.vline(16, 7, 9, c("tile", 1))
    cv.px(12, 8, c("coolwhite", 5))  # label pip

    # High-vis orange tie-down straps + silver ratchet buckles
    # Strap 1 over Box A (x=7)
    cv.vline(7, 1, 4, c("orange", 5))
    cv.vline(7, 5, 10, c("orange", 3))
    cv.px(7, 7, c("steel", 6))  # buckle
    # Strap 2 over Box B (x=14)
    cv.vline(14, 4, 6, c("orange", 5))
    cv.vline(14, 7, 10, c("orange", 4))
    cv.px(14, 8, c("steel", 6))  # buckle

    # --- RIGHT CARGO: Pair of Glowing Blue Coolant Canisters (x=18..27, y=2..10) ---
    for cx in (18, 23):
        # Outer dark steel silhouette of cylinder (5px wide x 9px tall)
        cv.rect(cx, 3, cx + 4, 10, c("navy", 0))
        # 3/4 circular sunlit steel top cap (y=2..4)
        cv.hline(cx + 1, cx + 3, 2, c("coolwhite", 5))
        cv.hline(cx, cx + 4, 3, c("steel", 5))
        cv.px(cx + 2, 3, c("steel", 1))  # top center valve port
        cv.hline(cx + 1, cx + 3, 4, c("steel", 6))
        cv.px(cx, 4, c("steel", 4))
        cv.px(cx + 4, 4, c("steel", 2))
        # Glowing cryo-blue glass core (y=5..9)
        cv.vline(cx, 5, 9, c("blue", 2))
        cv.vline(cx + 1, 5, 9, c("glass", 6))  # bright left specular glow!
        cv.px(cx + 1, 8, c("blue", 5))
        cv.vline(cx + 2, 5, 9, c("blue", 4))   # luminous blue core
        cv.px(cx + 2, 6, c("blue", 5))
        cv.vline(cx + 3, 5, 9, c("blue", 2))
        cv.vline(cx + 4, 5, 9, c("navy", 1))
        # Bottom steel collar (y=10)
        cv.hline(cx, cx + 4, 10, c("steel", 2))
        cv.hline(cx + 1, cx + 2, 10, c("steel", 4))

    # Horizontal steel retaining strap clamping both canisters together at y=7
    cv.hline(18, 27, 7, c("steel", 4))
    cv.px(19, 7, c("coolwhite", 5))
    cv.px(24, 7, c("coolwhite", 5))
    cv.px(22, 7, c("steel", 1))
    cv.px(27, 7, c("steel", 2))

    return cv.save("sf-ogv2-cargo-pallet.png")


# ---------------------------------------------------------------------------
# 6. sf-ogv2-street-vending-cyan.png (16x32, 1x2)
# ---------------------------------------------------------------------------
def build_street_vending_cyan(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(16, 32, ramps)
    c = cv.c

    # Opaque ground shadow (bottom-right)
    cv.rect(2, 29, 14, 31, c("kuro", 0))
    cv.rect(13, 27, 15, 30, c("kuro", 0))
    cv.px(15, 31, c("teal", 0))

    # Main machine silhouette (x=1..13, y=1..29)
    cv.poly([(2, 1), (12, 1), (13, 2), (13, 29), (1, 29), (1, 2)], c("teal", 0))
    cv.hline(2, 11, 1, c("steel", 2))
    cv.vline(1, 2, 28, c("steel", 2))

    # --- 3/4 ANGLED TOP ROOF WITH VENT LOUVER (y=2..8, 7-8px visible roof!) ---
    cv.rect(2, 2, 12, 7, c("coolwhite", 4))
    cv.hline(2, 11, 2, c("white", 6))       # sunlit NW roof crest
    cv.vline(2, 2, 7, c("white", 6))        # sunlit left roof bevel
    cv.vline(11, 2, 7, c("teal", 4))        # teal roof right trim
    cv.vline(12, 2, 7, c("teal", 3))
    cv.hline(2, 11, 7, c("white", 6))       # crisp roof-to-front eave highlight

    # Recessed top vent louver grille (x=4..9, y=3..6)
    cv.rect(4, 3, 9, 6, c("coolwhite", 2))
    cv.hline(4, 9, 3, c("steel", 1))        # louver slot 1
    cv.hline(4, 9, 4, c("coolwhite", 3))    # louver fin 1
    cv.hline(4, 9, 5, c("steel", 1))        # louver slot 2
    cv.hline(4, 9, 6, c("coolwhite", 3))    # louver fin 2

    # Glowing cyan marquee header band (y=8..9)
    cv.hline(2, 11, 8, c("glass", 6))
    cv.hline(2, 11, 9, c("teal", 4))
    cv.px(4, 8, c("white", 6))
    cv.px(6, 8, c("teal", 5))
    cv.px(8, 8, c("white", 6))
    cv.px(12, 8, c("teal", 2))
    cv.px(12, 9, c("teal", 2))

    # --- CHASSIS COLUMNS (y=10..28) ---
    # Left sleek white sunlit frame column (x=2)
    cv.vline(2, 10, 28, c("coolwhite", 5))
    cv.vline(2, 22, 28, c("teal", 4))       # two-tone teal lower trim
    # Right 3/4 side depth panel in rich teal (x=12..13)
    cv.vline(12, 10, 28, c("teal", 2))
    cv.vline(13, 3, 28, c("teal", 0))
    cv.vline(12, 10, 20, c("teal", 3))

    # --- GLOWING GLASS BEVERAGE SHOWCASE (x=3..9, y=10..20) ---
    cv.rect(3, 10, 9, 20, c("glass", 1))
    cv.rect(4, 11, 8, 19, c("glass", 4))
    # Diagonal cyan glass reflection
    cv.line(4, 12, 6, 10, c("glass", 5))
    cv.px(4, 11, c("glass", 6))
    cv.px(5, 11, c("glass", 6))
    # 3 Illuminated shelves + colorful pixel energy-drink cans
    # Shelf 1 (y=13) + cans (y=11..12)
    cv.hline(4, 8, 13, c("coolwhite", 4))
    for cx_can, col_top, col_bot in [
        (4, c("glass", 6), c("teal", 4)),
        (5, c("orange", 5), c("orange", 3)),
        (6, c("white", 6), c("pink", 4)),
        (7, c("teal", 5), c("teal", 3)),
        (8, c("glass", 6), c("blue", 4)),
    ]:
        cv.px(cx_can, 11, col_top)
        cv.px(cx_can, 12, col_bot)

    # Shelf 2 (y=16) + cans (y=14..15)
    cv.hline(4, 8, 16, c("coolwhite", 4))
    for cx_can, col_top, col_bot in [
        (4, c("green", 5), c("green", 3)),
        (5, c("yellow", 5), c("yellow", 3)),
        (6, c("glass", 6), c("teal", 4)),
        (7, c("blue", 5), c("blue", 3)),
        (8, c("orange", 5), c("orange", 4)),
    ]:
        cv.px(cx_can, 14, col_top)
        cv.px(cx_can, 15, col_bot)

    # Shelf 3 (y=19) + cans (y=17..18)
    cv.hline(4, 8, 19, c("coolwhite", 4))
    for cx_can, col_top, col_bot in [
        (4, c("teal", 5), c("teal", 3)),
        (5, c("glass", 6), c("glass", 4)),
        (6, c("orange", 5), c("orange", 3)),
        (7, c("green", 5), c("green", 4)),
        (8, c("pink", 5), c("pink", 3)),
    ]:
        cv.px(cx_can, 17, col_top)
        cv.px(cx_can, 18, col_bot)

    # --- RIGHT CONTROL & DIGITAL PAY STRIP (x=10..11, y=10..20) ---
    cv.rect(10, 10, 11, 20, c("kuro", 1))
    # Mini cyan digital screen
    cv.rect(10, 11, 11, 12, c("glass", 5))
    cv.px(10, 11, c("glass", 6))
    # Glowing selection buttons
    cv.px(10, 14, c("teal", 5))
    cv.px(11, 14, c("orange", 4))
    cv.px(10, 16, c("green", 4))
    cv.px(11, 16, c("glass", 5))
    # Contactless card reader + coin return
    cv.rect(10, 18, 11, 19, c("blue", 4))
    cv.px(10, 18, c("glass", 6))

    # --- LOWER TEAL APRON & ILLUMINATED DISPENSE SLOT (y=21..29) ---
    # Sleek white waist belt
    cv.hline(2, 11, 21, c("white", 6))
    cv.px(12, 21, c("coolwhite", 3))
    # Teal lower body panel
    cv.rect(3, 22, 11, 28, c("teal", 3))
    cv.vline(3, 22, 28, c("teal", 4))
    cv.vline(11, 22, 28, c("teal", 2))
    # Illuminated dispense pickup slot (x=3..9, y=23..26)
    cv.rect(3, 23, 9, 26, c("glass", 0))
    cv.hline(4, 8, 24, c("glass", 6))       # bright cyan internal slot light!
    cv.hline(4, 8, 25, c("glass", 3))       # illuminated pickup well
    cv.hline(3, 9, 26, c("steel", 5))       # brushed steel tray lip
    cv.px(9, 26, c("steel", 3))
    # Small glowing cyan accent badge at bottom right
    cv.px(10, 25, c("glass", 6))
    cv.px(10, 26, c("teal", 5))

    # Dark base plinth & leveling feet (y=28..29)
    cv.hline(2, 12, 28, c("teal", 1))
    cv.hline(1, 13, 29, c("teal", 0))
    cv.hline(2, 3, 29, c("kuro", 1))
    cv.hline(10, 12, 29, c("kuro", 1))

    return cv.save("sf-ogv2-street-vending-cyan.png")


def main() -> None:
    ramps = load_ramps(PALETTE_PATH)
    outputs = [
        build_boulder_cluster(ramps),
        build_rock_regolith_l(ramps),
        build_crate_stack(ramps),
        build_cargo_container_int(ramps),
        build_cargo_pallet(ramps),
        build_street_vending_cyan(ramps),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
