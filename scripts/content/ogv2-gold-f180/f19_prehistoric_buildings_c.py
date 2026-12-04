#!/usr/bin/env python3
"""OGv2 Gold Standard Floor-180 (F19) — Prehistoric Signature Buildings C.

Handcrafted 3/4 RPG pixel-art generator strictly locked to `palettes/prehistoric.json`
(`pv=0, av=0, #000000=0`) with material-colored ramp[0] contours, rich 3/4 top-plane
roof architecture (35-45% height), tactile primeval bone, smoked-timber, palm/fern
thatch, red-ochre clay, and megalithic granite detailing, plus zero-text Primeval
Pictogram Plaques (`방식 1` + `signSlot`).

Generates 4 Prehistoric buildings (260-350 lines of dedicated pixel craft per sprite):
  1. pr-f18-bld-meat-smokehouse.png      (6x6 =  96x96px)  — Clan Meat-Smoking & Fish-Drying Lodge
  2. pr-f18-bld-treehouse-watch-hut.png  (6x7 =  96x112px) — Elevated Jungle Stilt Watch-Lodge
  3. pr-f18-bld-clay-pottery-kiln-hut.png(6x5 =  96x80px)  — Red-Ochre Pottery & Basketry Workshop
  4. pr-f18-bld-stone-dolmen-dwelling.png(5x5 =  80x80px)  — Megalithic Slab & Moss-Turf Cavern Hut
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "prehistoric.json"
DEFAULT_OUT_DIR = ROOT / "tiledata" / "prehistoric" / "ogv2-f180" / "pieces"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> Color:
    arr = R[ramp]
    if idx < 0:
        return arr[0]
    if idx >= len(arr):
        return arr[-1]
    return arr[idx]


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    """Pixel-exact RGBA canvas with ramp-aware shading helpers."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]
        self._color_to_ramp: dict[Color, tuple[str, int]] = {}
        for rname, cols in R.items():
            for i, col in enumerate(cols):
                if col not in self._color_to_ramp:
                    self._color_to_ramp[col] = (rname, i)

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def p_under(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[y][x][3] == 0:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        for y in range(ya, yb + 1):
            row = self.px[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.p(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def darken(self, x: int, y: int, steps: int = 1, floor_idx: int = 0) -> None:
        if not (0 <= x < self.w and 0 <= y < self.h):
            return
        cur = self.px[y][x]
        if cur[3] == 0:
            return
        info = self._color_to_ramp.get(cur)
        if info is not None:
            rname, idx = info
            self.px[y][x] = C(rname, max(floor_idx, idx - steps))

    def brighten(self, x: int, y: int, steps: int = 1) -> None:
        if not (0 <= x < self.w and 0 <= y < self.h):
            return
        cur = self.px[y][x]
        if cur[3] == 0:
            return
        info = self._color_to_ramp.get(cur)
        if info is not None:
            rname, idx = info
            self.px[y][x] = C(rname, idx + steps)

    def darken_rect(
        self, x0: int, y0: int, x1: int, y1: int, steps: int = 1, floor_idx: int = 0
    ) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.darken(x, y, steps=steps, floor_idx=floor_idx)

    def ground_shadow_ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        ramp: str = "soil",
    ) -> None:
        """2-tone opaque ground contact shadow (only fills transparent pixels)."""
        inner = C(ramp, 0)
        outer = C(ramp, 1)
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        for y in range(y0, y1 + 1):
            dy = (y - cy) / max(0.5, ry)
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                d2 = dx * dx + dy * dy
                if d2 <= 0.72:
                    self.p_under(x, y, inner)
                elif d2 <= 1.0:
                    self.p_under(x, y, outer)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([c for row in self.px for c in row])
        im.save(path, format="PNG")


# ==============================================================================
# Shared Prehistoric Architectural Micro-Helpers
# ==============================================================================
def draw_cobble_stone_course(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "stone",
    base_idx: int = 3,
    seed: int = 11,
) -> None:
    """Polygonal primeval river-cobble / basalt rubble masonry with ramp[0] joints."""
    mid_x = (x0 + x1) * 0.5
    for y in range(y0, y1 + 1):
        row_h = 4 if ((y - y0) // 4) % 2 == 0 else 5
        course = (y - y0) // row_h
        ry = (y - y0) % row_h
        stagger = (course * 4) % 7
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == y0 or y == y1:
                cv.p(x, y, C(ramp, 0 if (x == x1 or y == y1) else 1))
                continue
            bx = (x - x0 + stagger) // 7
            rx = (x - x0 + stagger) % 7
            jitter = (_hnoise(bx, course, seed) % 3) - 1
            is_joint = (ry == 0) or (rx == (0 if jitter <= 0 else 6))
            sun = 1 if x < mid_x - 4 else (0 if x <= mid_x + 6 else -1)
            if is_joint:
                cv.p(x, y, C(ramp, max(0, base_idx - 2 + min(0, sun))))
            else:
                v = _hnoise(bx * 3 + (1 if ry > 2 else 0), course * 5, seed + 3)
                top_lip = 1 if (ry == 1 and rx in (1, 2, 3, 4)) else 0
                bot_lip = -1 if ry == row_h - 1 else 0
                tone = base_idx + sun + top_lip + bot_lip + (1 if v > 210 else 0)
                cv.p(x, y, C(ramp, max(1, min(5, tone))))


def draw_bone_horn_finial(
    cv: Canvas, cx: int, cy: int, flip_x: bool = False
) -> None:
    """Bleached mammoth-ivory horn finial lashed with rawhide sinew."""
    s = -1 if flip_x else 1
    pts = [
        (0, 0, 3),
        (s * 1, -1, 4),
        (s * 2, -2, 5),
        (s * 3, -4, 6),
        (s * 4, -6, 6),
        (s * 4, -7, 5),
        (0, 1, 2),
        (s * 1, 0, 3),
        (s * 2, -1, 4),
        (s * 3, -3, 4),
    ]
    for dx, dy, tone in pts:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            cv.p_under(cx + dx + ox, cy + dy + oy, C("cream", 0))
    for dx, dy, tone in pts:
        cv.p(cx + dx, cy + dy, C("cream", tone))
    # Rawhide lashing wrap at base
    cv.p(cx, cy, C("orange", 2))
    cv.p(cx + s, cy, C("orange", 4))
    cv.p(cx, cy + 1, C("cha", 2))


def draw_fern_tuft(
    cv: Canvas, cx: int, cy: int, radius: int = 6, bright: bool = True, seed: int = 1
) -> None:
    """Clustered prehistoric fern-and-moss frond tuft (no smooth circles)."""
    fronds = [
        (-radius, -2, -2, 0),
        (-radius + 1, -radius + 1, -1, -1),
        (0, -radius, 0, -1),
        (radius - 1, -radius + 2, 1, -1),
        (radius, -1, 2, 0),
        (-radius + 2, 2, -1, 1),
        (radius - 2, 2, 1, 1),
    ]
    base_ramp = "foliage" if bright else "green"
    for fx, fy, mx, my in fronds:
        steps = max(abs(fx), abs(fy), 1)
        for st in range(steps + 1):
            px = cx + round(fx * st / steps)
            py = cy + round(fy * st / steps)
            leaf_n = _hnoise(px, py, seed)
            idx = 5 if (fx <= 0 and fy <= -1 and bright) else (4 if st < steps else 3)
            if fx > 1 or fy > 0:
                idx = max(1, idx - 1)
            if leaf_n < 50:
                idx = max(1, idx - 1)
            cv.p(px, py, C(base_ramp, idx))
            if st % 2 == 1 and st < steps:
                cv.p(px + my, py - mx, C(base_ramp, max(1, idx - 1)))
    # Deep recess heart + bright apex leaflet
    cv.p(cx, cy, C("foliage", 1))
    cv.p(cx - 1, cy - 1, C("foliage", 6 if bright else 5))
    cv.p(cx + 1, cy + 1, C("foliage", 2))


# ==============================================================================
# Building 1: pr-f18-bld-meat-smokehouse.png (6x6 tiles = 96x96 px)
# Clan Meat-Smoking & Fish-Drying Lodge + Bone-Rib Roast & Smoke-Swirl Pictogram
# ==============================================================================
def build_meat_smokehouse() -> Canvas:
    cv = Canvas(96, 96)

    # 1. Soft bottom-right primeval earth contact shadow & stone plinth skirt
    cv.ground_shadow_ellipse(50, 88, 44, 7, ramp="soil")
    cv.ground_shadow_ellipse(21, 88, 16, 5, ramp="soil")
    cv.ground_shadow_ellipse(77, 88, 15, 5, ramp="soil")

    # Foundation basalt cobble plinth across full lodge width (x=6..89, y=82..90)
    draw_cobble_stone_course(cv, 7, 82, 88, 90, ramp="stone", base_idx=3, seed=21)

    # 2. Main Smoked-Timber & Daub Lodge Wall + Side Drying Bays (y=48..85)
    # Central enclosed smokehouse chamber (x=28..67, y=47..85)
    for y in range(47, 86):
        for x in range(28, 68):
            if x in (28, 67):
                cv.p(x, y, C("darkwood", 0))
                continue
            # Horizontal smoked log courses (each log 5px tall)
            ly = (y - 47) % 5
            log_idx = (y - 47) // 5
            sun = 1 if x < 44 else (0 if x < 56 else -1)
            soot = -1 if (y < 56 or x > 58) else 0
            grain = 1 if _hnoise(x // 3, log_idx, 33) > 185 else 0
            if ly == 0:
                cv.p(x, y, C("darkwood", 1))
            elif ly == 1:
                cv.p(x, y, C("wood", max(2, min(5, 4 + sun + soot + grain))))
            elif ly in (2, 3):
                cv.p(x, y, C("wood", max(1, min(5, 3 + sun + soot + grain))))
            else:
                cv.p(x, y, C("darkwood", max(1, 2 + min(0, sun))))

    # Left & Right open-sided drying bay back-screens (woven smoked wattle, dark recess)
    for bx0, bx1 in ((8, 28), (67, 87)):
        for y in range(48, 83):
            for x in range(bx0, bx1 + 1):
                if x in (8, 87):
                    cv.p(x, y, C("darkwood", 0))
                    continue
                weave = ((x + (y // 2)) % 3 == 0)
                tone = 2 if (bx0 < 30 and x < 20 and y > 55) else 1
                cv.p(
                    x,
                    y,
                    C("darkwood", tone + (1 if weave else 0))
                    if y > 53
                    else C("darkwood", 0),
                )

    # Stout vertical smoked-log support posts with rawhide cross-lashings
    for px0 in (8, 28, 65, 84):
        for y in range(47, 87):
            cv.p(px0, y, C("darkwood", 0))
            cv.p(px0 + 1, y, C("wood", 4 if px0 < 50 else 3))
            cv.p(px0 + 2, y, C("wood", 3 if px0 < 50 else 2))
            cv.p(px0 + 3, y, C("darkwood", 1))
        for ly in (53, 54, 71, 72):
            cv.hline(px0 + 1, px0 + 2, ly, C("cha", 5))
            cv.p(px0 + 3, ly, C("cha", 3))

    # 3. LEFT BAY (x=10..27, y=52..88): Cured Red Haunch & Rib Rack + Glowing Smoke Box
    # Horizontal bone-lashed hanging pole
    cv.hline(10, 27, 54, C("cedar", 4))
    cv.hline(10, 27, 55, C("wood", 2))
    cv.p(11, 54, C("cream", 5))
    cv.p(26, 54, C("cream", 4))

    # Two plump cured red-ochre meat haunches on white marrow bones (x=12..18, x=20..26)
    for hx, hy_top in ((14, 56), (22, 57)):
        # Bone hook & top marrow knuckle
        cv.vline(hx, 54, hy_top + 1, C("cream", 5))
        cv.p(hx - 1, hy_top, C("cream", 6))
        cv.p(hx + 1, hy_top, C("cream", 4))
        # Plump tear-shaped cured red haunch body (9px tall, 5-6px wide)
        for dy in range(2, 12):
            hw = 1 if dy in (2, 11) else (2 if dy in (3, 10) else 3)
            for dx in range(-hw, hw + 1):
                if abs(dx) == hw or dy == 11:
                    cv.p(hx + dx, hy_top + dy, C("red", 0))
                else:
                    lit = 4 if (dx <= 0 and dy <= 6) else (3 if dx <= 1 else 2)
                    # Smoked sear stripes across meat
                    if dy in (5, 8) and abs(dx) <= 1:
                        cv.p(hx + dx, hy_top + dy, C("red", 1))
                    elif dx == -1 and dy in (4, 6):
                        cv.p(hx + dx, hy_top + dy, C("aka", 6))
                    else:
                        cv.p(hx + dx, hy_top + dy, C("red", lit))
        # Bottom protruding shank bone tip
        cv.p(hx, hy_top + 12, C("cream", 5))
        cv.p(hx, hy_top + 13, C("cream", 3))

    # Low mortared river-stone smoke pit under meat rack (x=9..27, y=74..88)
    draw_cobble_stone_course(cv, 9, 75, 27, 88, ramp="flagstone", base_idx=3, seed=41)
    cv.hline(9, 27, 74, C("stone", 4))
    # Ironwood grate & glowing red-orange smoldering coals peeking through vents
    for gx in range(11, 26, 2):
        cv.p(gx, 74, C("darkwood", 1))
        cv.p(gx + 1, 74, C("orange", 4 if gx % 4 == 1 else 3))
    for vx in (13, 18, 23):
        cv.rect(vx, 80, vx + 2, 83, C("red", 1))
        cv.p(vx + 1, 81, C("orange", 5))
        cv.p(vx + 1, 82, C("red", 3))

    # 4. RIGHT BAY (x=68..86, y=52..89): 2-Tier Smoked Fish Drying Rack & Split Firewood
    # Bamboo drying crossbars (y=55 and y=66)
    for ry_bar in (55, 66):
        cv.hline(68, 84, ry_bar, C("straw", 4))
        cv.hline(68, 84, ry_bar + 1, C("straw", 1))

    # 5 Hanging Cured Silver-Teal & Golden-Smoked Fish (3 on upper bar, 2 on lower bar)
    fish_specs = [
        (71, 56, "teal"),
        (76, 56, "orange"),
        (81, 56, "teal"),
        (73, 67, "orange"),
        (79, 67, "teal"),
    ]
    for fx, fy, framp in fish_specs:
        cv.p(fx, fy, C("straw", 5))  # twine tie
        # V-tail fin at top (hung by tail)
        cv.p(fx - 1, fy + 1, C(framp, 3))
        cv.p(fx + 1, fy + 1, C(framp, 2))
        for dy in range(2, 8):
            fw = 1 if dy in (2, 7) else 2
            for dx in range(-fw, fw + 1):
                if abs(dx) == fw:
                    cv.p(fx + dx, fy + dy, C(framp, 0))
                elif dx == 0 and dy in (4, 5):
                    # Split smoked amber belly
                    cv.p(fx + dx, fy + dy, C("aka", 5 if framp == "teal" else 6))
                else:
                    cv.p(fx + dx, fy + dy, C(framp, 4 if dx <= 0 else 2))
        cv.p(fx, fy + 8, C("ink", 0))  # fish head tip

    # Stacked split hardwood billets & woven salt basket at base (x=68..86, y=77..89)
    log_ends = [
        (70, 85), (73, 85), (76, 85), (79, 85),
        (71, 82), (74, 82), (77, 82),
        (73, 79), (76, 79),
    ]
    for lx, ly in log_ends:
        cv.rect(lx - 1, ly - 1, lx + 1, ly + 1, C("wood", 1))
        cv.p(lx, ly, C("cedar", 5))
        cv.p(lx - 1, ly, C("floorwood", 4))
        cv.p(lx, ly - 1, C("cedar", 6))
    # Coiled reed salt basket with white sea-salt mound (x=81..87, y=80..88)
    cv.rect(81, 81, 86, 88, C("straw", 1))
    for by in range(82, 88):
        cv.hline(82, 85, by, C("straw", 4 if by % 2 == 0 else 2))
    cv.hline(82, 85, 80, C("white", 6))
    cv.hline(81, 86, 81, C("white", 4))

    # 5. CENTER DOORWAY (x=32..63, y=63..92) — Aligned with `dx=2, w=2` entrance!
    # Heavy smoked timber post-and-lintel doorway frame
    cv.rect(33, 62, 62, 89, C("darkwood", 0))
    cv.rect(34, 62, 61, 64, C("wood", 3))
    cv.hline(34, 61, 62, C("cedar", 4))
    for jx in (34, 35, 60, 61):
        cv.vline(jx, 64, 88, C("wood", 3 if jx < 48 else 2))
    # Interior dark smokehouse chamber + glowing central ember hearth
    cv.rect(36, 65, 59, 87, C("darkwood", 0))
    cv.rect(39, 67, 56, 85, C("ink", 0))
    # Hanging interior smoked ribs silhouette & glowing ember pit at floor
    for rx_in in (43, 48, 53):
        cv.vline(rx_in, 67, 74, C("aka", 2))
        cv.p(rx_in, 68, C("cream", 3))
    # Glowing hearth bed inside doorway (x=41..54, y=80..85)
    for ex in range(41, 55):
        cv.p(ex, 84, C("stone", 2 if ex % 3 == 0 else 1))
        cv.p(ex, 83, C("red", 2 + (ex % 2)))
        if 43 <= ex <= 52:
            cv.p(ex, 82, C("orange", 4 + (ex % 2)))
    cv.hline(45, 50, 81, C("yellow", 5))

    # Parted red-ochre tanned hide smoke curtains tied to jambs (left & right)
    for y in range(65, 86):
        t = (y - 65) / 20.0
        lw = int(round(7 - 4 * abs(t - 0.35)))
        rw = int(round(7 - 4 * abs(t - 0.35)))
        for dx in range(max(2, lw)):
            tone = 4 if dx < lw - 2 else (2 if dx == lw - 2 else 0)
            cv.p(36 + dx, y, C("aka", tone))
        for dx in range(max(2, rw)):
            tone = 3 if dx < rw - 2 else (1 if dx == rw - 2 else 0)
            cv.p(59 - dx, y, C("aka", tone))
    # Rawhide tiebacks at y=74
    cv.hline(35, 39, 74, C("yellow", 4))
    cv.hline(56, 60, 74, C("yellow", 3))

    # Wide basalt threshold steps at south access (x=31..64, y=87..93)
    for step_i, sy in enumerate((87, 90)):
        sx0 = 32 - step_i * 2
        sx1 = 63 + step_i * 2
        cv.hline(sx0, sx1, sy, C("stone", 5 - step_i))
        cv.hline(sx0, sx1, sy + 1, C("stone", 3 - step_i))
        cv.hline(sx0, sx1, sy + 2, C("stone", 0))
        for jx in (40, 48, 56):
            cv.p(jx + step_i, sy, C("stone", 2))

    # 6. PRIMEVAL PICTOGRAM PLAQUE (`signSlot`: dx=2, dy=3, w=2, h=1 -> x=32..63, y=48..63)
    # Framed charred-oak & bleached-bone signboard (x=33..62, y=49..62) — ZERO text!
    cv.rect(33, 49, 62, 62, C("darkwood", 0))
    cv.rect(34, 50, 61, 61, C("wood", 2))
    cv.hline(34, 61, 50, C("cedar", 4))
    cv.rect(35, 51, 60, 60, C("darkwood", 1))
    # Four lashed ivory corner pegs
    for px_c, py_c in ((35, 51), (60, 51), (35, 60), (60, 60)):
        cv.p(px_c, py_c, C("cream", 5))

    # Pictogram Left (x=37..50, y=52..59): Crisp Bone-Rib Roast Haunch over Embers
    # Protruding white bone shank ends (left & right of meat roast)
    cv.hline(37, 39, 55, C("cream", 6))
    cv.p(37, 54, C("cream", 5))
    cv.p(37, 56, C("cream", 4))
    cv.hline(48, 50, 55, C("cream", 5))
    cv.p(50, 54, C("cream", 6))
    cv.p(50, 56, C("cream", 4))
    # Plump roasted red-ochre haunch oval (x=39..48, y=52..58)
    for py in range(52, 59):
        for px in range(39, 49):
            if py in (52, 58) and px in (39, 48):
                continue
            if py in (52, 58) or px in (39, 48):
                cv.p(px, py, C("red", 1))
            elif (px - py) % 3 == 0 and 41 <= px <= 46:
                # Crisp grill/rib sear marks
                cv.p(px, py, C("aka", 1))
            elif py <= 54 and px <= 45:
                cv.p(px, py, C("red", 5))
            else:
                cv.p(px, py, C("red", 3))
    cv.hline(41, 44, 53, C("orange", 5))  # glazed highlight
    # Glowing ember dots beneath roast
    for ex in (40, 43, 46):
        cv.p(ex, 59, C("orange", 5 if ex == 43 else 4))

    # Pictogram Right (x=52..58, y=52..59): Twin Rising Smoke-Swirl S-Curves
    smoke_a = [(53, 59), (52, 58), (52, 57), (53, 56), (54, 55), (54, 54), (53, 53), (54, 52)]
    smoke_b = [(57, 59), (56, 58), (56, 57), (57, 56), (58, 55), (58, 54), (57, 53), (58, 52)]
    for idx_s, (sx, sy) in enumerate(smoke_a):
        cv.p(sx, sy, C("cream", 6 if idx_s >= 4 else 4))
    for idx_s, (sx, sy) in enumerate(smoke_b):
        cv.p(sx, sy, C("coolwhite", 5 if idx_s >= 4 else 3))

    # 7. 3/4 Steep Smoked-Timber & Layered Palm-Thatch Roof (y=11..49)
    # Deep eave shadow cast onto lodge wall (y=48..50)
    for x in range(8, 88):
        if not (33 <= x <= 62):
            cv.darken(x, 49, steps=2)
            cv.darken(x, 50, steps=1)

    for y in range(12, 49):
        t = (y - 12) / 36.0
        half_w = int(round(30 + 16 * t))
        lx = 48 - half_w
        rx = 47 + half_w
        tier = (y - 12) // 7
        tier_y = (y - 12) % 7
        for x in range(lx, rx + 1):
            if x == lx or x == rx:
                cv.p(x, y, C("straw", 0))
                continue
            # Top-left sunlight vs right-side chimney soot darkening
            sun = 1 if (x < 44 and y < 34) else (0 if x < 58 else -1)
            chimney_soot = -1 if (x >= 56 and y <= 35) else 0
            rib = ((x + tier * 2) % 4 == 0)
            n = _hnoise(x, y, 55)
            # Ragged scalloped palm-frond tier bottom edge
            if tier_y == 6:
                jag = (x + tier) % 3 == 0
                cv.p(x, y, C("straw", 0 if jag else 1))
            elif tier_y == 5:
                cv.p(x, y, C("straw", max(1, 2 + sun + chimney_soot)))
            else:
                ramp = "yellow" if (sun > 0 and not rib and n > 90) else "straw"
                base_t = 3 + sun + chimney_soot + (1 if tier_y <= 1 else 0) - (1 if rib else 0)
                if chimney_soot < 0 and n < 110:
                    cv.p(x, y, C("soil", max(1, min(4, base_t + 1))))
                else:
                    cv.p(x, y, C(ramp, max(1, min(5, base_t))))

    # Ragged hanging palm-thatch eave fringe along y=48..49
    for x in range(3, 93):
        if (x * 5) % 3 != 0:
            cv.p(x, 48, C("straw", 2 if x < 48 else 1))
        if x % 3 == 0 and not (34 <= x <= 61):
            cv.p(x, 49, C("straw", 0))

    # Heavy charred ridgepole beam (x=16..79, y=10..13) + lashed bone horn finials
    cv.rect(17, 10, 78, 13, C("darkwood", 1))
    cv.hline(18, 77, 10, C("wood", 4))
    cv.hline(18, 77, 11, C("wood", 3))
    cv.hline(17, 78, 13, C("darkwood", 0))
    for lx in (24, 36, 48, 60):
        cv.vline(lx, 10, 13, C("yellow", 4))
        cv.vline(lx + 1, 10, 13, C("cha", 3))
    draw_bone_horn_finial(cv, 17, 11, flip_x=True)
    draw_bone_horn_finial(cv, 78, 11, flip_x=False)

    # 8. Mortared River-Cobble Smoke-Vent Chimney (x=63..79, y=5..31) + Smoke Wisps
    # Roof flashing shadow around chimney base
    for x in range(62, 81):
        cv.p(x, 31, C("darkwood", 0))
        if 63 <= x <= 79:
            cv.p(x, 32, C("soil", 0))
    draw_cobble_stone_course(cv, 64, 11, 78, 30, ramp="stone", base_idx=3, seed=77)
    # Stepped basalt chimney cap & soot-blackened flue opening (y=7..12)
    cv.rect(63, 8, 79, 11, C("stone", 1))
    cv.hline(63, 79, 8, C("stone", 5))
    cv.hline(64, 78, 7, C("stone", 4))
    cv.rect(66, 8, 76, 9, C("kuro", 0))
    # Warm ember reflection inside chimney throat + side smoke louver slit
    cv.hline(69, 73, 9, C("red", 3))
    cv.p(71, 9, C("orange", 4))
    cv.rect(69, 16, 73, 20, C("kuro", 0))
    cv.vline(71, 17, 19, C("orange", 4))
    cv.p(70, 18, C("red", 3))

    # Crisp clustered smoke puffs rising from chimney vent (y=1..7, binary alpha!)
    smoke_clusters = [
        (71, 6, 3, 2, 3),
        (74, 4, 4, 2, 4),
        (78, 2, 3, 2, 5),
    ]
    for scx, scy, srx, sry, st_idx in smoke_clusters:
        for sy in range(scy - sry, scy + sry + 1):
            for sx in range(scx - srx, scx + srx + 1):
                d = ((sx - scx) / max(1, srx)) ** 2 + ((sy - scy) / max(1, sry)) ** 2
                if d <= 0.95:
                    edge = d > 0.55
                    cv.p(
                        sx,
                        sy,
                        C("stone", 2 if sy > scy else 3)
                        if edge
                        else C("coolwhite", st_idx if sy <= scy else st_idx - 1),
                    )

    return cv


# ==============================================================================
# Building 2: pr-f18-bld-treehouse-watch-hut.png (6x7 tiles = 96x112 px)
# Elevated Jungle Stilt Watch-Lodge — Liana Stilts, Bamboo Deck, Horn & Rope Ladder
# ==============================================================================
def build_treehouse_watch_hut() -> Canvas:
    cv = Canvas(96, 112)

    # 1. Ground canopy shadow + individual stilt root contact shadows (y=96..110)
    cv.ground_shadow_ellipse(49, 102, 40, 8, ramp="soil")
    cv.ground_shadow_ellipse(18, 104, 11, 4, ramp="foliage")
    cv.ground_shadow_ellipse(78, 104, 11, 4, ramp="foliage")

    # 2. Rear Shadowed Jungle Trunk Stilts & Under-Deck Cross-Bracing (x=27..33, x=62..68)
    for rx0 in (28, 63):
        for y in range(74, 101):
            for dx in range(5):
                c = C("darkwood", 0 if dx in (0, 4) else (2 if dx == 1 else 1))
                cv.p(rx0 + dx, y, c)
    # Diagonal X-braces lashed under platform deck (y=75..96)
    for step in range(20):
        # Left brace pair
        cv.line(19, 76, 31, 92, C("wood", 2))
        cv.line(19, 77, 31, 93, C("darkwood", 1))
        cv.line(31, 76, 19, 92, C("wood", 1))
        # Right brace pair
        cv.line(76, 76, 64, 92, C("wood", 2))
        cv.line(76, 77, 64, 93, C("darkwood", 1))
        cv.line(64, 76, 76, 92, C("wood", 1))
        break
    # Horizontal tie-beam between rear stilts
    cv.rect(28, 84, 67, 86, C("darkwood", 1))
    cv.hline(28, 67, 84, C("wood", 2))

    # 3. Front Stout Liana-Lashed Tree-Trunk Stilts (x=13..22 and x=73..82, y=73..106)
    for tx0, is_left in ((13, True), (73, False)):
        for y in range(73, 106):
            # Flare outward at root base (y >= 98)
            flare = max(0, (y - 97) // 2)
            x_start = tx0 - flare
            x_end = tx0 + 8 + flare
            for x in range(x_start, x_end + 1):
                if x in (x_start, x_end):
                    cv.p(x, y, C("darkwood", 0))
                    continue
                rel = (x - x_start) / max(1, x_end - x_start)
                bark = _hnoise(x, y // 3, 91 if is_left else 97)
                furrow = (x + y // 5) % 3 == 0
                base_idx = 4 if (rel < 0.42 and is_left) else (3 if rel < 0.62 else 2)
                if furrow and bark < 150:
                    base_idx = max(1, base_idx - 1)
                cv.p(x, y, C("wood", base_idx))

        # Criss-cross emerald liana vine bindings & hanging vine tendrils on stilts
        for vy_base in (77, 86, 95):
            for dx in range(1, 8):
                vy1 = vy_base + dx // 2
                vy2 = vy_base + 3 - dx // 2
                cv.p(tx0 + dx, vy1, C("foliage", 4 if dx < 4 else 2))
                cv.p(tx0 + dx, vy1 + 1, C("foliage", 1))
                cv.p(tx0 + dx, vy2, C("green", 3 if dx < 5 else 1))

        # Lush jungle fern tufts around flared stilt roots
        draw_fern_tuft(cv, tx0 + (1 if is_left else 7), 104, radius=5, bright=is_left, seed=tx0)

    # Hanging bone & red-feather wind fetish under left deck beam (x=24..26, y=76..86)
    cv.vline(25, 76, 81, C("straw", 3))
    cv.vline(25, 81, 84, C("cream", 5))
    cv.p(24, 82, C("cream", 4))
    cv.p(26, 82, C("cream", 3))
    cv.vline(25, 85, 87, C("red", 4))
    cv.p(24, 86, C("orange", 4))

    # 4. Bamboo & Log Platform Deck Base (x=8..87, y=64..76)
    for y in range(64, 73):
        inset = max(0, (68 - y))
        lx = 8 + inset
        rx = 87 - inset
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 64:
                cv.p(x, y, C("wood", 0))
            else:
                slat = (y - 64) % 2 == 0
                joint = (x + y * 3) % 9 == 0
                sun = 1 if x < 44 else (0 if x < 68 else -1)
                if joint:
                    cv.p(x, y, C("straw", 1))
                else:
                    cv.p(x, y, C("straw", max(2, min(5, (4 if slat else 3) + sun))))

    # Projecting round log-joist cross-section fascia along front edge (y=72..76)
    cv.rect(8, 72, 87, 76, C("darkwood", 0))
    cv.hline(9, 86, 72, C("wood", 3))
    for lx in range(10, 86, 5):
        cv.rect(lx, 73, lx + 2, 75, C("cedar", 4 if lx < 55 else 3))
        cv.p(lx + 1, 74, C("cedar", 6 if lx < 55 else 5))
        cv.p(lx, 75, C("wood", 2))
        if lx + 3 <= 86:
            cv.vline(lx + 3, 73, 75, C("foliage", 2))

    # 5. Watch-Hut Woven Split-Bamboo Cabin & Lookout Gallery (x=18..77, y=42..67)
    # Drawn BEFORE front guardrail, horn, shield, and ladder for true 3/4 occlusion!
    for y in range(42, 67):
        for x in range(18, 78):
            if x in (18, 77):
                cv.p(x, y, C("darkwood", 0))
                continue
            sun = 1 if x < 45 else (0 if x < 63 else -1)
            checker = ((x // 2) + (y // 2)) % 2 == 0
            if y < 45:
                cv.p(x, y, C("darkwood", 1))
            else:
                ramp = "cedar" if checker else "straw"
                cv.p(x, y, C(ramp, max(1, min(5, 3 + sun + (1 if checker else 0)))))

    for cpx in (18, 56, 74):
        cv.rect(cpx, 42, cpx + 2, 66, C("wood", 2))
        cv.vline(cpx + 1, 42, 66, C("wood", 4 if cpx < 60 else 3))
        cv.hline(cpx, cpx + 2, 49, C("foliage", 3))

    # Wide Lookout Window with propped reed awning & warm watch-torch glow (x=27..53, y=47..59)
    cv.rect(27, 47, 53, 59, C("darkwood", 0))
    cv.rect(29, 50, 51, 57, C("ink", 0))
    cv.rect(36, 52, 44, 57, C("red", 2))
    cv.rect(38, 53, 42, 56, C("orange", 4))
    cv.hline(39, 41, 54, C("yellow", 5))
    cv.rect(26, 45, 54, 48, C("straw", 4))
    cv.hline(26, 54, 45, C("yellow", 5))
    cv.hline(26, 54, 49, C("wood", 1))
    cv.line(28, 49, 30, 55, C("cedar", 4))
    cv.line(52, 49, 50, 55, C("cedar", 3))
    cv.hline(27, 53, 58, C("cedar", 5))

    # Cabin doorway behind deck (x=59..71, y=49..66)
    cv.rect(59, 49, 71, 66, C("darkwood", 0))
    cv.hline(59, 71, 49, C("wood", 4))
    for y in range(51, 66):
        for x in range(61, 70):
            if x in (61, 62, 68, 69):
                cv.p(x, y, C("cha", 4 if y % 3 != 0 else 2))
            else:
                cv.p(x, y, C("orange", 3) if 56 <= y <= 62 else C("darkwood", 1))

    # Two obsidian-tipped lookout spears resting against left cabin wall (x=21..25, y=46..64)
    for spx in (22, 24):
        cv.vline(spx, 49, 64, C("cedar", 5 if spx == 22 else 4))
        cv.vline(spx, 45, 48, C("kuro", 2))
        cv.p(spx - 1, 47, C("kuro", 4))
        cv.p(spx, 49, C("red", 4))

    # 6. Perimeter Foreground Lashed Bamboo Guardrail + Tribal Shield + Bone Warning Horn
    for gx0, gx1 in ((9, 37), (58, 86)):
        for px in range(gx0, gx1 + 1, 7):
            cv.vline(px, 60, 72, C("wood", 0))
            cv.vline(px + 1, 60, 72, C("straw", 4 if px < 50 else 3))
        for ry in (61, 66):
            cv.hline(gx0, gx1, ry, C("straw", 5 if gx0 < 50 else 4))
            cv.hline(gx0, gx1, ry + 1, C("straw", 2))
            for px in range(gx0, gx1 + 1, 7):
                cv.rect(px, ry, px + 1, ry + 1, C("cha", 4))

    # Complete Painted Tribal Watch-Shield hung on front left guardrail (x=19..27, y=61..71)
    for sy in range(61, 72):
        sw = 3 if 63 <= sy <= 69 else (2 if sy in (62, 70) else 1)
        for sx in range(23 - sw, 24 + sw):
            if abs(sx - 23) == sw or sy in (61, 71):
                cv.p(sx, sy, C("darkwood", 0))
            elif sy in (65, 66) and abs(sx - 23) <= 2:
                cv.p(sx, sy, C("ink", 0) if sx == 23 else C("cream", 6))
            elif abs(sx - 23) + abs(sy - 66) <= 3:
                cv.p(sx, sy, C("red", 4))
            else:
                cv.p(sx, sy, C("yellow", 4))

    # Grand Curved Mammoth-Ivory Bone Warning Horn mounted on right rail (x=68..88, y=50..66)
    cv.vline(73, 57, 66, C("wood", 1))
    cv.vline(74, 58, 66, C("cedar", 4))
    cv.p(72, 56, C("wood", 3))
    cv.p(75, 56, C("wood", 2))
    horn_arc = [
        (68, 59, 1), (70, 59, 1), (72, 59, 2), (74, 58, 2), (76, 58, 2),
        (78, 57, 2), (80, 56, 2), (82, 54, 3), (84, 52, 3), (86, 50, 4),
    ]
    for hx, hy, hr in horn_arc:
        for dy in range(-hr, hr + 1):
            for dx in range(-1, 2):
                if cv.get(hx + dx, hy + dy)[3] == 0:
                    cv.p(hx + dx, hy + dy, C("cream", 0))
    for step_i, (hx, hy, hr) in enumerate(horn_arc):
        is_band = step_i in (3, 7)
        for dy in range(-hr, hr + 1):
            if abs(dy) == hr:
                cv.p(hx, hy + dy, C("cream", 1))
            elif is_band:
                cv.p(hx, hy + dy, C("red", 4 if dy <= 0 else 2))
            else:
                cv.p(hx, hy + dy, C("cream", 6 if dy < 0 else (5 if dy == 0 else 3)))
    cv.vline(87, 48, 53, C("cream", 2))
    cv.vline(86, 49, 52, C("darkwood", 1))
    cv.p(87, 48, C("cream", 6))

    # 7. South Access Braided Rope & Hardwood Rung Ladder (x=40..55, y=70..109)
    for ax in (39, 54):
        cv.rect(ax - 2, 106, ax + 3, 109, C("stone", 1))
        cv.rect(ax - 1, 106, ax + 2, 108, C("stone", 4))
        cv.hline(ax - 1, ax + 1, 105, C("moss", 4))
    for y in range(70, 108):
        shift = (y - 70) // 14
        lx_r = 42 - shift
        rx_r = 53 + shift
        twist = (y % 3 == 0)
        cv.p(lx_r - 1, y, C("straw", 0))
        cv.p(lx_r, y, C("yellow", 5 if twist else 3))
        cv.p(lx_r + 1, y, C("straw", 2))
        cv.p(rx_r - 1, y, C("straw", 2))
        cv.p(rx_r, y, C("yellow", 4 if twist else 2))
        cv.p(rx_r + 1, y, C("straw", 0))

    for rung_y in (74, 80, 86, 92, 98, 104):
        shift = (rung_y - 70) // 14
        rx0 = 42 - shift
        rx1 = 53 + shift
        cv.hline(rx0 + 1, rx1 - 1, rung_y - 1, C("cedar", 5))
        cv.hline(rx0 + 1, rx1 - 1, rung_y, C("floorwood", 3))
        cv.hline(rx0 + 1, rx1 - 1, rung_y + 1, C("darkwood", 0))
        cv.rect(rx0, rung_y - 1, rx0 + 1, rung_y, C("cha", 5))
        cv.rect(rx1 - 1, rung_y - 1, rx1, rung_y, C("cha", 4))

    # 8. Living Jungle Canopy Tree Crown (NW corner x=4..31, y=2..28) + Fern-Thatch Roof (y=9..44)
    for y in range(14, 44):
        for x in range(13, 22):
            cv.p(x, y, C("wood", 3 if x < 17 else (2 if x < 20 else 0)))

    # Unified clustered tropical foliage crown (no dark bubble outlines between lobes!)
    canopy_lobes = [
        (14, 14, 7),
        (23, 12, 6),
        (10, 19, 5),
        (27, 17, 5),
        (18, 8, 6),
    ]
    canopy_pts: set[tuple[int, int]] = set()
    for clx, cly, clr in canopy_lobes:
        for dy in range(-clr, clr + 1):
            for dx in range(-clr - 1, clr + 2):
                px, py = clx + dx, cly + dy
                jag = 0.16 if (_hnoise(px, py, 61) > 130) else -0.06
                if (dx / (clr + 1.0)) ** 2 + (dy / float(clr)) ** 2 <= 0.92 + jag:
                    canopy_pts.add((px, py))
    for px, py in canopy_pts:
        is_border = any(
            (px + ox, py + oy) not in canopy_pts
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            cv.p(px, py, C("foliage", 0 if py > 15 else 1))
        else:
            tuft = _hnoise(px // 2, py // 2, 63)
            recess = ((px + py * 2) % 7 == 0) and py > 10
            if recess:
                cv.p(px, py, C("foliage", 1))
            elif py < 12 and px < 22:
                cv.p(px, py, C("foliage", 6 if tuft > 150 else 5))
            elif py < 17 and px < 25:
                cv.p(px, py, C("foliage", 4 if tuft > 90 else 3))
            else:
                cv.p(px, py, C("green", 2 if tuft > 80 else 1))

    # Steep 3/4 Layered Fern-Frond & Reed Watch-Hut Roof (y=10..44, x=11..85)
    for y in range(11, 44):
        t = (y - 11) / 32.0
        half_w = int(round(19 + 18 * t))
        lx = 48 - half_w
        rx = 48 + half_w
        course = (y - 11) // 6
        cy_mod = (y - 11) % 6
        for x in range(lx, rx + 1):
            if x in (lx, rx):
                cv.p(x, y, C("foliage", 0))
                continue
            sun = 1 if (x < 46 and y < 31) else (0 if x < 62 else -1)
            frond_rib = ((x + course * 3) % 5 == 0)
            n = _hnoise(x, y, 108)
            if cy_mod == 5:
                # Serrated fern-tip overlap fringe
                tip = (x + course) % 2 == 0
                cv.p(x, y, C("foliage", 0 if tip else max(1, 2 + sun)))
            elif frond_rib:
                # Golden-olive dried palm midrib spine
                cv.p(x, y, C("midori", max(2, min(6, 4 + sun))))
            else:
                ramp = "foliage" if (course % 2 == 0 or n > 85) else "green"
                idx = max(1, min(5, 3 + sun + (1 if cy_mod <= 1 else 0)))
                cv.p(x, y, C(ramp, idx))

    # Lashed dried-reed roof ridgepole + Raptor-Skull Lookout Totem (x=29..67, y=9..12)
    cv.rect(29, 9, 67, 12, C("straw", 1))
    cv.hline(30, 66, 9, C("yellow", 5))
    cv.hline(30, 66, 10, C("straw", 4))
    for kx in (34, 48, 62):
        cv.vline(kx, 9, 12, C("cha", 4))
    # Bleached raptor skull + scarlet tail-feathers at center ridge apex (x=46..51, y=4..10)
    cv.rect(46, 6, 50, 9, C("cream", 5))
    cv.p(48, 5, C("cream", 6))
    cv.p(47, 8, C("ink", 0))
    cv.p(49, 8, C("ink", 0))
    cv.vline(48, 9, 11, C("cream", 4))  # beak
    cv.line(45, 7, 43, 4, C("red", 4))
    cv.line(51, 7, 53, 4, C("red", 3))
    cv.p(43, 3, C("orange", 5))
    cv.p(53, 3, C("orange", 4))

    return cv


# ==============================================================================
# Building 3: pr-f18-bld-clay-pottery-kiln-hut.png (6x5 tiles = 96x80 px)
# Red-Ochre Pottery & Basketry Workshop + Beehive Kiln + Painted Clay Jar Pictogram
# ==============================================================================
def build_clay_pottery_kiln_hut() -> Canvas:
    cv = Canvas(96, 80)

    # 1. Ground contact shadows for workshop + side beehive kiln (y=68..78)
    cv.ground_shadow_ellipse(36, 72, 31, 6, ramp="soil")
    cv.ground_shadow_ellipse(77, 71, 16, 6, ramp="soil")

    # 2. Sun-Baked Red-Ochre Mud-Brick & Earthen Plaster Workshop Body (x=6..64, y=34..73)
    draw_cobble_stone_course(cv, 6, 67, 64, 73, ramp="soil", base_idx=2, seed=51)
    for y in range(34, 68):
        course = (y - 34) // 5
        ry = (y - 34) % 5
        stagger = (course % 2) * 5
        for x in range(7, 64):
            if x in (7, 63):
                cv.p(x, y, C("aka", 0))
                continue
            sun = 1 if (x < 34 and y < 56) else (0 if x < 51 else -1)
            rx = (x - 7 + stagger) % 10
            n = _hnoise(x // 2, course, 121)
            # Painted kaolin-white & red-ochre geometric chevron frieze under eave (y=36..39)
            if 36 <= y <= 39 and not (32 <= x <= 62):
                zig = abs(((x - 8) % 6) - 3)
                if y - 36 == zig:
                    cv.p(x, y, C("cream", 5))
                elif y == 39:
                    cv.p(x, y, C("red", 2))
                else:
                    cv.p(x, y, C("aka", 3 + max(0, sun)))
                continue
            # Exposed mud-brick patches mixed with smooth ochre adobe plaster
            if (ry == 0 or rx == 0) and n > 105:
                cv.p(x, y, C("aka", max(1, 3 + sun)))
            else:
                ramp = "aka" if (n > 70 or y < 44) else "cha"
                cv.p(x, y, C(ramp, max(2, min(6, 5 + sun - (1 if n < 40 else 0)))))

    # Timber corner & doorway posts
    for px in (7, 31, 61):
        cv.vline(px, 34, 70, C("wood", 1))
        cv.vline(px + 1, 34, 70, C("wood", 3 if px < 50 else 2))

    # 3. RIGHT SIDE BEEHIVE TERRACOTTA FIRING KILN (x=62..91, y=15..73)
    # Circular basalt rubble kiln plinth (x=62..91, y=64..73)
    draw_cobble_stone_course(cv, 62, 65, 91, 73, ramp="stone", base_idx=3, seed=88)

    # Sculpted 3/4 Domed Beehive Terracotta Coil-Clay Body (cx=77, y=17..66)
    for y in range(17, 67):
        t = (y - 17) / 49.0
        half_w = int(round(5 + 9.5 * math.sin(min(1.0, t * 1.12) * math.pi * 0.5)))
        lx = 77 - half_w
        rx = 77 + half_w
        coil_ring = (y - 17) % 5 == 0
        for x in range(lx, rx + 1):
            if x in (lx, rx):
                cv.p(x, y, C("rooftile", 0))
                continue
            rel_x = (x - 77) / max(1.0, float(half_w))
            # Strong 3/4 top-left highlight + warm internal kiln heat toward bottom
            lit = 5 if (rel_x < -0.25 and t < 0.55) else (4 if rel_x < 0.25 else (3 if rel_x < 0.65 else 1))
            if y <= 23:
                # Soot-darkened crown around top smoke vent
                cv.p(x, y, C("soil", max(1, lit - 2)))
            elif coil_ring:
                cv.p(x, y, C("rooftile", max(1, lit - 1)))
            else:
                ramp = "rooftile" if (t > 0.35 and rel_x > -0.1) else "aka"
                cv.p(x, y, C(ramp, max(1, min(6, lit))))

    # Soot-rimmed top flue hole + rising pale smoke/heat curl (x=73..81, y=9..20)
    cv.rect(74, 16, 80, 19, C("darkwood", 0))
    cv.hline(75, 79, 18, C("orange", 4))
    cv.hline(74, 80, 16, C("soil", 3))
    for sx, sy, cidx in ((76, 13, 4), (77, 12, 5), (78, 10, 4), (79, 8, 5), (77, 14, 3)):
        cv.p(sx, sy, C("cream", cidx))
        cv.p_under(sx + 1, sy, C("stone", 3))

    # Arched Kiln Stoking Firebox Mouth with Molten Orange-Yellow Glow (x=70..84, y=49..67)
    for y in range(49, 67):
        arch_w = 5 if y <= 51 else (6 if y <= 54 else 7)
        for x in range(77 - arch_w, 77 + arch_w + 1):
            dist_edge = arch_w - abs(x - 77)
            if dist_edge <= 1 or y in (49, 50):
                # Thick fire-brick arch voussoirs
                cv.p(x, y, C("brick", 1 if x > 77 else 3))
            elif y >= 64:
                # Ash & glowing coal hearth lip
                cv.p(x, y, C("red", 2 if (x + y) % 2 == 0 else 4))
            else:
                # Fierce glowing kiln interior (yellow core -> orange -> red)
                core = abs(x - 77) + abs(y - 59) // 2
                if core <= 2:
                    cv.p(x, y, C("yellow", 5))
                elif core <= 4:
                    cv.p(x, y, C("orange", 5 if y > 56 else 4))
                else:
                    cv.p(x, y, C("red", 3))
    # Charred stoking billets sticking out of firebox threshold (y=65..69)
    cv.line(73, 65, 71, 69, C("darkwood", 1))
    cv.line(79, 65, 81, 69, C("darkwood", 0))
    cv.p(74, 65, C("orange", 5))

    # Molded clay buttress ribs flanking kiln firebox & wooden kiln-peel paddle (x=62..90)
    for bx_rib, is_lrib in ((67, True), (86, False)):
        for ry_b in range(44, 65):
            cv.p(bx_rib, ry_b, C("rooftile", 4 if is_lrib else 1))
            cv.p(bx_rib + (1 if is_lrib else -1), ry_b, C("aka", 5 if is_lrib else 2))
    # Long-handled hardwood kiln stoking paddle leaning between workshop & kiln (x=62..65, y=43..72)
    for py_s in range(43, 67):
        px_s = 63 + (1 if py_s > 55 else 0)
        cv.p(px_s, py_s, C("cedar", 5))
        cv.p(px_s + 1, py_s, C("wood", 2))
    cv.rect(63, 66, 66, 71, C("wood", 3))
    cv.rect(64, 67, 65, 70, C("cedar", 5))

    # Small red-ochre pigment grinding mortar at right front of kiln plinth (x=84..90, y=68..74)
    cv.rect(84, 70, 90, 74, C("stone", 1))
    cv.rect(85, 70, 89, 73, C("stone", 3))
    cv.hline(85, 89, 69, C("red", 4))
    cv.p(87, 68, C("aka", 6))  # ochre powder mound + stone pestle
    cv.line(88, 68, 90, 66, C("stone", 5))

    # Hanging woven willow-reed rings & herb/fiber skeins under left workshop eave (x=9..28, y=35..43)
    for hx_r in (12, 24):
        cv.vline(hx_r, 35, 38, C("straw", 4))
        for ox, oy in ((-2, 4), (-1, 3), (0, 3), (1, 3), (2, 4), (-2, 5), (2, 5), (-1, 6), (0, 6), (1, 6)):
            cv.p(hx_r + ox, 35 + oy, C("yellow", 5 if oy <= 4 else 3))

    # 4. CENTER SOUTH DOORWAY (x=34..58, y=48..75) — Aligned with `dx=2..3` (`x=32..63`)!
    cv.rect(34, 48, 58, 72, C("darkwood", 0))
    cv.rect(35, 48, 57, 50, C("wood", 4))
    for jx in (35, 36, 56, 57):
        cv.vline(jx, 50, 71, C("wood", 3 if jx < 46 else 2))
    # Rolled woven reed doorway curtain tied under lintel (x=37..55, y=50..54)
    cv.rect(37, 50, 55, 53, C("straw", 4))
    cv.hline(37, 55, 51, C("yellow", 5))
    cv.hline(37, 55, 53, C("straw", 1))
    for tx in (41, 51):
        cv.vline(tx, 50, 54, C("red", 3))
    # Warm workshop interior showing wooden shelf of unpainted/fired pots
    cv.rect(37, 54, 55, 71, C("darkwood", 1))
    cv.hline(38, 54, 61, C("wood", 3))
    for pot_x, pot_r in ((40, "aka"), (46, "straw"), (51, "rooftile")):
        cv.rect(pot_x - 1, 57, pot_x + 1, 60, C(pot_r, 4))
        cv.hline(pot_x - 1, pot_x + 1, 56, C(pot_r, 5))
    # Earthen & flagstone threshold slab at south access (x=32..60, y=71..76)
    draw_cobble_stone_course(cv, 32, 71, 60, 75, ramp="stone", base_idx=4, seed=131)
    cv.hline(33, 59, 71, C("stone", 5))

    # 5. LEFT ARTISAN DISPLAY APRON (x=8..30, y=45..75): Pots, Potter's Wheel & Baskets
    # 2-tier timber drying rack on left wall (x=10..29, y=46..61)
    for sy in (51, 59):
        cv.hline(10, 29, sy, C("cedar", 4))
        cv.hline(10, 29, sy + 1, C("wood", 1))
    # Row of 3 painted prehistoric vessels on upper & lower shelves
    shelf_pots = [
        (13, 47, "rooftile", True),
        (19, 46, "aka", True),
        (25, 48, "kuro", False),
        (14, 54, "straw", False),
        (23, 53, "rooftile", True),
    ]
    for px_p, py_p, pramp, has_stripe in shelf_pots:
        cv.rect(px_p - 2, py_p + 1, px_p + 2, py_p + 3, C(pramp, 4))
        cv.hline(px_p - 1, px_p + 1, py_p, C(pramp, 5))
        cv.vline(px_p + 2, py_p + 1, py_p + 3, C(pramp, 1))
        if has_stripe:
            cv.hline(px_p - 1, px_p + 1, py_p + 2, C("cream", 5))

    # Low stone potter's hand-wheel bench + wet red-ochre clay jar in progress (x=9..19, y=64..74)
    draw_cobble_stone_course(cv, 9, 68, 19, 74, ramp="stone", base_idx=3, seed=137)
    cv.hline(9, 19, 67, C("stone", 5))
    # Round stone flywheel disc + wet red clay vessel centered on wheel
    cv.hline(11, 17, 66, C("concrete", 5))
    cv.rect(13, 62, 15, 65, C("red", 4))
    cv.p(13, 63, C("aka", 6))

    # Large woven reed storage basket & tall painted amphora at x=21..30, y=62..75
    # Coiled basket
    cv.rect(21, 66, 26, 74, C("straw", 1))
    for by in range(67, 74):
        cv.hline(22, 25, by, C("yellow", 4 if by % 2 == 0 else 2))
    cv.hline(21, 26, 65, C("straw", 5))
    # Tall red-ochre amphora leaning beside doorway
    cv.rect(27, 63, 30, 73, C("rooftile", 3))
    cv.vline(28, 63, 72, C("rooftile", 5))
    cv.hline(27, 30, 67, C("cream", 5))
    cv.hline(28, 29, 61, C("rooftile", 5))

    # 6. PRIMEVAL PICTOGRAM PLAQUE (`signSlot`: dx=2, dy=2, w=2, h=1 -> x=32..63, y=32..47)
    # Framed buff-clay & dark-timber plaque mounted at x=33..61, y=34..46 — ZERO text!
    cv.rect(33, 34, 61, 46, C("darkwood", 0))
    cv.rect(34, 35, 60, 45, C("wood", 3))
    cv.rect(35, 36, 59, 44, C("darkwood", 1))
    # Corner lashed bone beads
    for bx_c, by_c in ((35, 36), (59, 36), (35, 44), (59, 44)):
        cv.p(bx_c, by_c, C("cream", 5))

    # Crisp Painted Clay Amphora/Jar Pictogram centered at x=42..52, y=36..44
    # Flared rim (y=36), narrow neck (y=37), wide rounded belly (y=38..42), foot (y=43..44)
    cv.hline(45, 49, 36, C("aka", 6))
    cv.hline(46, 48, 37, C("rooftile", 4))
    for py, hw in ((38, 3), (39, 4), (40, 4), (41, 4), (42, 3), (43, 2)):
        for px in range(47 - hw, 47 + hw + 1):
            if abs(px - 47) == hw:
                cv.p(px, py, C("rooftile", 1))
            elif py == 40:
                # Crisp white kaolin wave/dot band across amphora belly!
                cv.p(px, py, C("cream", 6 if px % 2 == 1 else 3))
            else:
                cv.p(px, py, C("rooftile", 5 if px <= 47 else 3))
    # Twin curved lug handles on left & right of amphora shoulder (y=38..40)
    for hy_h in (38, 39, 40):
        cv.p(42 if hy_h == 39 else 43, hy_h, C("aka", 6))
        cv.p(52 if hy_h == 39 else 51, hy_h, C("aka", 4))
    # Flanking decorative woven-basket reed diamond emblems (x=38, x=56)
    for ex in (38, 56):
        cv.p(ex, 39, C("yellow", 5))
        cv.hline(ex - 1, ex + 1, 40, C("yellow", 4))
        cv.p(ex, 41, C("yellow", 3))

    # 7. Thick Golden-Reed & Sedge Thatch Workshop Roof (x=3..67, y=6..35)
    for y in range(7, 35):
        t = (y - 7) / 27.0
        half_w = int(round(21 + 11 * t))
        lx = 35 - half_w
        rx = 35 + half_w
        tier = (y - 7) // 6
        ty = (y - 7) % 6
        for x in range(lx, rx + 1):
            if x in (lx, rx):
                cv.p(x, y, C("straw", 0))
                continue
            sun = 1 if (x < 33 and y < 24) else (0 if x < 49 else -1)
            bundle = ((x + tier * 2) % 4 == 0)
            if ty == 5:
                cv.p(x, y, C("straw", 0 if (x + tier) % 3 == 0 else 1))
            elif bundle:
                cv.p(x, y, C("cha", max(2, min(6, 4 + sun))))
            else:
                cv.p(x, y, C("yellow", max(1, min(5, 3 + sun + (1 if ty <= 1 else 0)))))

    # Projecting rafter pole tips under reed eaves (y=34..35)
    for rx_p in range(6, 65, 6):
        if not (33 <= rx_p <= 61):
            cv.rect(rx_p, 34, rx_p + 1, 35, C("wood", 3))
            cv.p(rx_p, 34, C("cedar", 5))
    # Bundled reed ridge roll secured with crossed wooden X-spars (x=14..56, y=5..8)
    cv.rect(14, 6, 56, 8, C("straw", 2))
    cv.hline(15, 55, 6, C("yellow", 5))
    for xx in (19, 29, 41, 51):
        cv.line(xx - 1, 5, xx + 1, 8, C("wood", 3))
        cv.line(xx + 1, 5, xx - 1, 8, C("wood", 2))

    return cv


# ==============================================================================
# Building 4: pr-f18-bld-stone-dolmen-dwelling.png (5x5 tiles = 80x80 px)
# Megalithic Slab & Moss-Turf Cavern Hut — Granite Capstone, Moss/Ferns, Hide Door
# ==============================================================================
def build_stone_dolmen_dwelling() -> Canvas:
    cv = Canvas(80, 80)

    # 1. Broad Megalithic Ground Contact Shadow (y=66..77)
    cv.ground_shadow_ellipse(41, 71, 36, 7, ramp="soil")

    # 2. Outer Earthen & Mossy Basalt Berm Buttresses (x=5..15 and x=64..74, y=42..72)
    for bx0, bx1, is_left in ((5, 16, True), (63, 74, False)):
        for y in range(42, 72):
            slope = (72 - y) // 5
            lx = bx0 + (slope if is_left else 0)
            rx = bx1 - (0 if is_left else slope)
            for x in range(lx, rx + 1):
                if x in (lx, rx) or y == 71:
                    cv.p(x, y, C("stone", 0))
                elif y < 53:
                    # Mossy turf shoulder banking against orthostats
                    n = _hnoise(x, y, 141)
                    cv.p(x, y, C("moss", (4 if is_left else 3) - (1 if n < 80 else 0)))
                else:
                    n = _hnoise(x // 2, y // 3, 145)
                    cv.p(x, y, C("flagstone", (3 if is_left else 2) + (1 if n > 170 else 0)))

    # 3. Massive Megalithic Orthostat Support Pillars (Left x=12..29, Right x=50..67, y=36..74)
    for ox0, ox1, is_left in ((12, 29, True), (50, 67, False)):
        for y in range(36, 74):
            taper = (y - 36) // 14
            lx = ox0 - (taper if is_left else 0)
            rx = ox1 + (0 if is_left else taper)
            for x in range(lx, rx + 1):
                if x in (lx, rx) or y == 73:
                    cv.p(x, y, C("stone", 0))
                    continue
                # Deep overhang shadow immediately under capstone slab (y=36..41)
                if y <= 40:
                    cv.p(x, y, C("stone", 1 if y >= 39 else 0))
                    continue
                rel = (x - lx) / max(1, rx - lx)
                sun = 1 if (is_left and rel < 0.55) else (0 if rel < 0.45 else -1)
                fissure = ((x * 3 + y) % 19 == 0) and 46 <= y <= 67
                n = _hnoise(x // 2, y // 2, 161 if is_left else 167)
                if fissure:
                    cv.p(x, y, C("stone", 1))
                else:
                    tone = 3 + sun + (1 if n > 190 else (-1 if n < 45 else 0))
                    cv.p(x, y, C("stone", max(1, min(5, tone))))

        # Carved Prehistoric Spiral Petroglyph on each granite orthostat face!
        scx = (ox0 + ox1) // 2
        scy = 54
        spiral_pts = [
            (0, 0), (1, 0), (1, -1), (0, -2), (-1, -2), (-2, -1),
            (-2, 0), (-2, 1), (-1, 2), (0, 2), (1, 2), (2, 1),
        ]
        for sdx, sdy in spiral_pts:
            cv.p(scx + sdx, scy + sdy, C("stone", 1))
            cv.p_under(scx + sdx, scy + sdy + 1, C("stone", 5))

    # 4. Recessed Trilithon Lintel & Hide Curtain Doorway (x=29..50, y=39..75)
    # Centered on `dx=2, w=1` (`x=32..47`)!
    # Massive horizontal inner lintel stone (x=27..52, y=39..45)
    cv.rect(27, 39, 52, 45, C("stone", 1))
    cv.rect(28, 40, 51, 44, C("stone", 3))
    cv.hline(28, 51, 40, C("stone", 4))
    # Bleached cervid skull + red-ochre dots mounted on lintel center (x=37..43, y=40..45)
    cv.rect(38, 41, 41, 43, C("cream", 5))
    cv.p(39, 40, C("cream", 6))
    cv.line(37, 41, 35, 39, C("cream", 4))
    cv.line(42, 41, 44, 39, C("cream", 4))
    cv.p(33, 42, C("red", 3))
    cv.p(46, 42, C("red", 3))

    # Cavern doorway recess + warm golden-orange hearth glow inside (x=30..49, y=46..72)
    cv.rect(30, 46, 49, 72, C("darkwood", 0))
    cv.rect(32, 47, 47, 71, C("ink", 0))
    # Glowing interior firelight gleam on right side where hide curtain is tied back
    for y in range(54, 71):
        for x in range(41, 47):
            dist = abs(x - 44) + abs(y - 66) // 2
            if dist <= 2:
                cv.p(x, y, C("yellow", 5))
            elif dist <= 4:
                cv.p(x, y, C("orange", 4))
            elif dist <= 7:
                cv.p(x, y, C("red", 2))

    # Supple tanned mammoth-hide doorway curtain with red-ochre chevron trim (x=31..44, y=46..71)
    cv.hline(31, 48, 46, C("wood", 4))  # bone/timber curtain rod
    for y in range(47, 71):
        # Sweeps inward on the right where tied back at y=59
        right_edge = 46 - int(round(5 * math.sin(((y - 47) / 24.0) * math.pi)))
        for x in range(32, right_edge + 1):
            fold = (x - 32) % 4 == 0
            if x == right_edge or y == 70:
                cv.p(x, y, C("cha", 1))
            elif y in (65, 66):
                # Red-ochre & cream tribal hem band
                cv.p(x, y, C("red", 4) if (x + y) % 2 == 0 else C("cream", 5))
            elif fold:
                cv.p(x, y, C("cha", 3))
            else:
                cv.p(x, y, C("cha", 5 if x < 38 else 4))
    # Rawhide tieback cord securing curtain to left jamb at y=59
    cv.hline(31, 36, 59, C("yellow", 5))

    # Flat megalithic granite threshold slab at south access (x=28..51, y=71..76)
    draw_cobble_stone_course(cv, 28, 71, 51, 76, ramp="stone", base_idx=4, seed=193)
    cv.hline(29, 50, 71, C("stone", 6))
    cv.hline(35, 45, 71, C("yellow", 4))  # warm hearthlight reflection on threshold!

    # Red-ochre sacred sun-wheel & hand-dot petroglyph painted on upper left orthostat (x=18..24, y=43..49)
    cv.p(21, 46, C("red", 4))
    for ox_p, oy_p in ((-2, 0), (2, 0), (0, -2), (0, 2), (-1, -1), (1, -1), (-1, 1), (1, 1)):
        cv.p(21 + ox_p, 46 + oy_p, C("aka", 4 if oy_p <= 0 else 3))

    # Home life props flanking doorway: stacked firewood + antler pick (left) & stone lamp (right)
    for lx, ly in ((19, 72), (22, 72), (25, 72), (20, 69), (23, 69)):
        cv.rect(lx - 1, ly - 1, lx + 1, ly + 1, C("wood", 1))
        cv.p(lx, ly, C("cedar", 5))
    # Leaning bone-and-antler digging pick beside left orthostat (x=14..17, y=62..73)
    cv.line(15, 63, 17, 73, C("cedar", 4))
    cv.line(14, 64, 17, 62, C("cream", 5))
    cv.p(13, 65, C("cream", 6))
    cv.p(15, 63, C("red", 3))

    # Carved stone tallow lamp pedestal with burning flame + flint bowl on right (x=53..62, y=66..74)
    draw_cobble_stone_course(cv, 54, 70, 60, 74, ramp="stone", base_idx=3, seed=199)
    cv.hline(54, 60, 69, C("stone", 5))
    cv.hline(55, 59, 68, C("darkwood", 1))
    cv.p(56, 67, C("orange", 5))
    cv.p(57, 67, C("red", 4))
    cv.p(56, 66, C("yellow", 5))

    # Lush emerald fern & moss tufts rooted around outer orthostat bases (y=68..74)
    for fx_b, is_lb in ((10, True), (69, False)):
        for dx_f, dy_f, fi in (
            (-2, 0, 3), (-1, -1, 5), (0, -2, 6), (1, -1, 4), (2, 0, 2),
            (-1, 0, 4), (0, -1, 5), (1, 0, 3), (0, 0, 1),
        ):
            cv.p(
                fx_b + dx_f,
                72 + dy_f,
                C("foliage", max(1, fi - (0 if is_lb else 1))),
            )

    # 5. Colossal 3/4 Flat Granite Capstone Slab Roof (x=3..76, y=7..39)
    for y in range(8, 39):
        # Irregular chiselled polygonal megalithic silhouette
        if y < 18:
            t = (y - 8) / 10.0
            lx = int(round(16 - 11 * t))
            rx = int(round(63 + 11 * t))
        elif y <= 30:
            jag_l = 1 if y in (22, 23, 28) else 0
            jag_r = 1 if y in (20, 26, 27) else 0
            lx = 4 + jag_l
            rx = 75 - jag_r
        else:
            # Thick 9px bevelled front cliff-face of the colossal capstone (y=31..38)
            bevel = (y - 30) // 3
            lx = 5 + bevel
            rx = 74 - bevel

        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 8 or y == 38:
                cv.p(x, y, C("stone", 0))
                continue
            if y <= 29:
                # Broad 3/4 weathered granite top plane
                sun = 1 if (x < 42 and y < 22) else (0 if x < 58 else -1)
                crack = ((x * 2 - y * 3) % 29 == 0) and 18 <= x <= 62
                n = _hnoise(x // 2, y // 2, 181)
                if crack:
                    cv.p(x, y, C("stone", 2))
                else:
                    ramp = "concrete" if (sun > 0 and n > 120) else "stone"
                    cv.p(x, y, C(ramp, max(2, min(6, 4 + sun + (1 if n > 200 else 0)))))
            elif y == 30:
                # Crisp sunlit front brow ridge of capstone slab!
                cv.p(x, y, C("stone", 6 if x < 48 else 5))
            else:
                # Vertical chiselled granite cliff-edge of capstone (y=31..37)
                facet = (x // 7) % 3
                sun = 1 if x < 38 else (0 if x < 56 else -1)
                tone = 3 + sun - (1 if y >= 36 else 0) + (1 if facet == 0 and y <= 33 else 0)
                cv.p(x, y, C("stone", max(1, min(5, tone))))

    # 6. Lush Unified Clustered Emerald Moss Carpet & Prehistoric Ferns Overgrowing Capstone
    moss_patches = [
        (22, 14, 11, 5),
        (36, 12, 12, 5),
        (52, 15, 10, 5),
        (15, 22, 9, 4),
        (61, 22, 9, 4),
        (30, 20, 9, 4),
        (44, 18, 8, 4),
    ]
    moss_pts: set[tuple[int, int]] = set()
    for mcx, mcy, mrx, mry in moss_patches:
        for y in range(max(9, mcy - mry), min(29, mcy + mry) + 1):
            for x in range(mcx - mrx, mcx + mrx + 1):
                if cv.get(x, y)[3] == 0:
                    continue
                d = ((x - mcx) / float(mrx)) ** 2 + ((y - mcy) / float(mry)) ** 2
                jag = 0.22 if _hnoise(x, y, 203) > 125 else -0.08
                if d <= 0.90 + jag:
                    moss_pts.add((x, y))
    for mx, my in moss_pts:
        south_edge = (mx, my + 1) not in moss_pts
        east_edge = (mx + 1, my) not in moss_pts
        n = _hnoise(mx // 2, my // 2, 207)
        pocket = ((mx * 3 + my * 2) % 11 == 0)
        if south_edge or east_edge:
            cv.p(mx, my, C("foliage", 1 if south_edge else 2))
        elif pocket:
            cv.p(mx, my, C("green", 2))
        elif mx < 44 and my < 19:
            cv.p(mx, my, C("foliage", 6 if n > 175 else (5 if n > 75 else 4)))
        else:
            cv.p(mx, my, C("lawn", 5 if (mx < 42 and n > 140) else (4 if n > 70 else 2)))

    # Sculpted prehistoric fern fronds sprouting on capstone + trailing moss vines over brow
    draw_fern_tuft(cv, 21, 12, radius=6, bright=True, seed=211)
    draw_fern_tuft(cv, 39, 10, radius=6, bright=True, seed=223)
    draw_fern_tuft(cv, 56, 14, radius=5, bright=False, seed=229)

    # Trailing emerald moss tendrils dripping down over the granite capstone brow (y=29..36)
    for vx, vlen in ((13, 5), (16, 7), (19, 4), (58, 6), (61, 8), (64, 4)):
        for dy in range(vlen):
            tone = 5 if (vx < 30 and dy < 2) else (3 if dy < vlen - 1 else 1)
            cv.p(vx, 29 + dy, C("foliage", tone))
            if dy < 3:
                cv.p(vx + 1, 29 + dy, C("green", max(1, tone - 1)))

    # Stone-ringed rooftop hearth smoke-hole on rear-right capstone + gentle smoke wisp (x=59..68, y=9..17)
    for sx_v in range(60, 68):
        for sy_v in range(12, 17):
            d_v = ((sx_v - 63.5) / 3.5) ** 2 + ((sy_v - 14.0) / 2.2) ** 2
            if d_v <= 0.45:
                cv.p(sx_v, sy_v, C("kuro", 0))
            elif d_v <= 1.0:
                cv.p(sx_v, sy_v, C("stone", 5 if sy_v <= 13 else 2))
    cv.p(63, 14, C("orange", 4))
    for wx, wy, wi in ((64, 10, 4), (65, 9, 5), (66, 7, 4), (67, 6, 5)):
        cv.p(wx, wy, C("coolwhite", wi))
        cv.p_under(wx - 1, wy, C("stone", 3))

    # Pale crustose lichen clusters speckled across exposed sunlit granite capstone
    for lx_c, ly_c in ((26, 25), (34, 26), (47, 24), (52, 27)):
        cv.p(lx_c, ly_c, C("moss", 5))
        cv.p(lx_c + 1, ly_c, C("moss", 4))
        cv.p(lx_c, ly_c + 1, C("straw", 4))

    return cv


# ==============================================================================
# CLI Entrypoint — Tempfile Staging + Strict Palette/Alpha/Zero-Black Verification
# ==============================================================================
BUILDERS = [
    ("pr-f18-bld-meat-smokehouse.png", build_meat_smokehouse, (96, 96)),
    ("pr-f18-bld-treehouse-watch-hut.png", build_treehouse_watch_hut, (96, 112)),
    ("pr-f18-bld-clay-pottery-kiln-hut.png", build_clay_pottery_kiln_hut, (96, 80)),
    ("pr-f18-bld-stone-dolmen-dwelling.png", build_stone_dolmen_dwelling, (80, 80)),
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help="Destination directory for verified 1x PNGs",
    )
    ap.add_argument(
        "--preview-4x-dir",
        type=Path,
        default=None,
        help="Optional directory to emit 4x NEAREST preview PNGs for visual inspection",
    )
    args = ap.parse_args()

    out_dir: Path = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)

    with tempfile.TemporaryDirectory(prefix="ogv2_f19_prehistoric_") as tmp_str:
        stage_dir = Path(tmp_str)
        staged_ok: list[tuple[Path, str]] = []

        for filename, builder, expected_size in BUILDERS:
            cv = builder()
            assert (cv.w, cv.h) == expected_size, (
                f"{filename}: {(cv.w, cv.h)} != {expected_size}"
            )
            stage_path = stage_dir / filename
            cv.save(stage_path)

            rep = verify_sprite(stage_path, allowed, forbid_pure_black=True)
            status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
            print(
                f"[{status}] {filename:40s} {rep.width:3d}x{rep.height:<3d} "
                f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"black={rep.pure_black_pixels}"
            )
            if (
                not rep.ok
                or rep.palette_violations > 0
                or rep.alpha_violations > 0
                or rep.pure_black_pixels > 0
            ):
                return 1
            staged_ok.append((stage_path, filename))

        for stage_path, filename in staged_ok:
            dst = out_dir / filename
            shutil.copy2(stage_path, dst)
            if args.preview_4x_dir is not None:
                pdir = args.preview_4x_dir.resolve()
                pdir.mkdir(parents=True, exist_ok=True)
                im = Image.open(dst).convert("RGBA")
                im4 = im.resize(
                    (im.width * 4, im.height * 4), Image.Resampling.NEAREST
                )
                im4.save(pdir / filename, format="PNG")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
