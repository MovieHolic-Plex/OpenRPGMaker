#!/usr/bin/env python3
"""
Modern Objects 2000 — Category 20 (c20_urban_nature_life), Batch c20_b02
10 Urban Planters, Hedges, Flowerbeds, Rooftop Gardens & Zen Landscaping Sprites.
Pure 1-Pass blank-slate pixel art locked 100% to fable-city.json (pv=0, av=0, no #000000).
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
ROOT_DIR = BATCH_DIR.parents[3]
PALETTE_PATH = ROOT_DIR / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_4X_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            hs = h.lstrip("#")
            r, g, b = int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ground_shadow_rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int] | None = None) -> None:
        sc = col or R["pavement"][0]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x == x0 or x == x1) and (y == y0 or y == y1):
                    continue
                if self.get(x, y)[3] == 0:
                    self.set(x, y, sc)

    def ground_shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int] | None = None) -> None:
        sc = col or R["pavement"][0]
        sc2 = R["kuro"][1]
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                d = ((x - cx) / max(rx, 0.5)) ** 2 + ((y - cy) / max(ry, 0.5)) ** 2
                if d <= 0.86:
                    if self.get(x, y)[3] == 0:
                        self.set(x, y, sc2 if d < 0.45 else sc)
                elif d <= 1.03 and (x + y) % 2 == 0:
                    if self.get(x, y)[3] == 0:
                        self.set(x, y, sc)

    def leaf_cluster(
        self,
        cx: int,
        cy: int,
        rx: int,
        ry: int,
        tones: list[tuple[int, int, int, int]],
        seed: int = 1,
        notched: bool = True,
    ) -> None:
        """
        Organic layered foliage cluster (keyaki standard):
        tones = [deep_outline, dark_crevice, mid_dark, mid, lit, bright_tip]
        Uses 2px/3px micro-tuft offsets instead of smooth geometric ovals.
        """
        rng = random.Random(seed)
        lobes = [rng.uniform(0.78, 1.18) for _ in range(12)]
        for dy in range(-ry - 1, ry + 2):
            for dx in range(-rx - 1, rx + 2):
                ang = math.atan2(dy, dx)
                idx = int(((ang + math.pi) / (2 * math.pi)) * 12) % 12
                lobe_scale = lobes[idx] if notched else 1.0
                nx = dx / max(rx * lobe_scale, 0.8)
                ny = dy / max(ry * lobe_scale, 0.8)
                dist = nx * nx + ny * ny
                if dist > 1.02:
                    continue
                tuft = ((dx // 2) * 7 + (dy // 2) * 13 + seed) % 5
                light = (-nx * 0.55 - ny * 0.62) + (tuft - 2) * 0.09
                if dist > 0.80:
                    if nx + ny < -0.35:
                        c = tones[2]
                    elif nx + ny < 0.25:
                        c = tones[1]
                    else:
                        c = tones[0]
                else:
                    if light > 0.42:
                        c = tones[5]
                    elif light > 0.16:
                        c = tones[4]
                    elif light > -0.10:
                        c = tones[3]
                    elif light > -0.36:
                        c = tones[2]
                    else:
                        c = tones[1]
                self.set(cx + dx, cy + dy, c)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)
        return out


def stamp_tulip(cv: Canvas, cx: int, cy: int, ramp: list[tuple[int, int, int, int]], stem_len: int = 5) -> None:
    """Sculpted 4x4 3-petal goblet tulip blossom + upright green stem."""
    for sy in range(cy + 3, cy + 3 + stem_len):
        cv.set(cx, sy, R["foliage"][3] if sy < cy + 5 else R["foliage"][2])
    cv.set(cx - 1, cy, ramp[5])
    cv.set(cx, cy + 1, ramp[4])
    cv.set(cx, cy, ramp[4])
    cv.set(cx + 1, cy + 1, ramp[3])
    cv.set(cx + 2, cy, ramp[3])
    cv.set(cx - 1, cy + 1, ramp[5])
    cv.set(cx - 1, cy + 2, ramp[4])
    cv.set(cx, cy + 2, ramp[3])
    cv.set(cx + 1, cy + 2, ramp[2])
    cv.set(cx + 2, cy + 1, ramp[2])
    cv.set(cx + 2, cy + 2, ramp[1])
    cv.set(cx, cy + 3, ramp[2])
    cv.set(cx + 1, cy + 3, ramp[1])


def stamp_pansy_organic(
    cv: Canvas,
    cx: int,
    cy: int,
    petal_hi: tuple[int, int, int, int],
    petal_mid: tuple[int, int, int, int],
    petal_dark: tuple[int, int, int, int],
    variant: int = 0,
) -> None:
    """Organic 5-petal / 3-lobe pansy blossom (never a rigid 3x3 square block!)."""
    # Upper two Mickey-ear petals + lower fan lip + yellow center eye
    cv.set(cx - 1, cy - 1, petal_hi)
    cv.set(cx + 1, cy - 1, petal_mid)
    cv.set(cx - 1, cy, petal_hi)
    cv.set(cx + 1, cy, petal_dark)
    cv.set(cx, cy + 1, petal_mid)
    if variant % 2 == 0:
        cv.set(cx - 1, cy + 1, petal_dark)
    else:
        cv.set(cx + 1, cy + 1, petal_dark)
    cv.set(cx, cy, R["yellow"][5])


# ==============================================================================
# 1. mo2k-c20-hedge-boxwood-3 (3x2 = 48x32, Form-Class A)
# Neatly trimmed textured emerald boxwood sidewalk hedge planted inside a crisp
# light-grey granite street curb planter.
# ==============================================================================
def gen_hedge_boxwood_3() -> Path:
    cv = Canvas(48, 32)
    con = R["concrete"]
    fol = R["foliage"]
    grn = R["green"]
    soil = R["soil"]

    # Ground shadow (shifted down-right for top-left light)
    cv.ground_shadow_rect(4, 28, 46, 31, R["pavement"][0])
    cv.hline(5, 45, 30, R["kuro"][1])

    # --- Form-Class A Granite Curb Planter (x=2..44, y=17..29) ---
    cv.rect(2, 17, 44, 22, con[4])
    cv.hline(3, 43, 17, con[5])           # Back coping top highlight
    cv.vline(2, 17, 29, con[1])           # Strictly vertical left outer edge
    cv.vline(44, 17, 29, con[0])          # Strictly vertical right outer edge
    cv.vline(3, 18, 22, con[6])           # Left coping sunlit top bevel
    cv.vline(43, 18, 22, con[3])          # Right coping inner bevel

    # Dark moist soil bed inside 3/4 rim (x=5..41, y=18..20)
    cv.rect(5, 18, 41, 20, soil[1])
    for sx in range(5, 42):
        if sx % 3 == 0:
            cv.set(sx, 19, soil[2])
        elif sx % 4 == 1:
            cv.set(sx, 20, soil[0])
    cv.hline(5, 41, 18, soil[0])

    # Crisp 2px front granite coping ledge (y=21..22)
    cv.hline(3, 43, 21, con[5])
    cv.hline(3, 36, 22, con[6])
    cv.hline(37, 43, 22, con[5])
    for jx in (13, 24, 35):
        cv.set(jx, 21, con[3])
        cv.set(jx, 22, con[4])

    # 1px under-coping eave shadow (y=23)
    cv.hline(3, 43, 23, con[1])

    # Front granite masonry curb wall (y=24..28) + dark base seam (y=29)
    cv.rect(3, 24, 43, 28, con[4])
    for y in range(24, 29):
        for x in range(3, 44):
            if x < 16 and (x + y * 3) % 5 == 0:
                cv.set(x, y, con[5])
            elif x > 32 and (x + y * 2) % 3 == 0:
                cv.set(x, y, con[3])
            elif (x * 7 + y * 11) % 13 == 0:
                cv.set(x, y, con[3])
    cv.hline(3, 30, 24, con[5])
    for jx in (13, 24, 35):
        cv.vline(jx, 24, 28, con[2])
        cv.vline(jx + 1, 24, 27, con[5])
    cv.hline(2, 44, 29, con[0])

    # --- Form-Class A Trimmed Emerald Boxwood Hedge (x=6..40, y=3..20) ---
    # 1) Shaded vertical front hedge face (x=6..40, y=11..20, 10px tall)
    front_tones = [fol[0], fol[1], fol[2], grn[2], fol[3], fol[4]]
    for idx, cx in enumerate((9, 15, 21, 27, 33, 38)):
        cv.leaf_cluster(cx, 15 + (idx % 2), 4, 4, front_tones, seed=100 + idx)
    # Fill remaining front block cleanly with clipped vertical boxwood leaf texture
    for y in range(11, 21):
        for x in range(6, 41):
            if y >= 19:
                cv.set(x, y, fol[0] if (x + y) % 2 == 0 else fol[1])
            elif x == 6:
                cv.set(x, y, fol[3] if y < 16 else fol[2])
            elif x == 40:
                cv.set(x, y, fol[0] if y > 14 else fol[1])
            elif cv.get(x, y)[3] == 0:
                cv.set(x, y, fol[2] if y < 17 else fol[1])

    # Deep leaf-pocket crevices across the front vertical hedge face
    for cx, cy in [(10, 14), (11, 17), (16, 13), (18, 16), (23, 15), (28, 13), (30, 17), (35, 14), (37, 17)]:
        cv.set(cx, cy, fol[1])
        cv.set(cx + 1, cy + 1, fol[0])
        cv.set(cx - 1, cy - 1, fol[3] if cx < 34 else grn[2])

    # 2) Flat-sheared 3/4 Top Canopy Plane (x=6..40, y=3..10, 8px deep!)
    # Crafted with interlocking 2x2 / 3x2 boxwood leaf tufts (no repetitive circular arcs!)
    rng = random.Random(2026)
    for y in range(3, 11):
        for x in range(6, 41):
            if (x in (6, 40)) and (y in (3, 10)):
                continue
            c = fol[4] if x < 34 else grn[3]
            cv.set(x, y, c)

    # Stamp staggered 2-3px boxwood leaf clusters across the sheared top plane
    for ty in range(4, 10, 2):
        offset = 1 if (ty // 2) % 2 == 1 else 0
        for tx in range(7 + offset, 39, 3):
            v = rng.randint(0, 4)
            hi = fol[6] if (tx < 31 and v in (0, 1)) else fol[5]
            mid = fol[4] if v != 2 else grn[4]
            cv.set(tx, ty, hi)
            cv.set(tx + 1, ty, mid)
            if ty + 1 <= 9:
                cv.set(tx, ty + 1, mid)
                if v == 0:
                    cv.set(tx + 1, ty + 1, fol[3])  # Tiny sheared pinhole shadow
                elif v == 3 and tx + 2 < 39:
                    cv.set(tx + 2, ty + 1, fol[2])  # Deeper leaf dimple

    # Outer sheared top-back & side contour + tiny natural leaf sprouts
    for x in range(7, 40):
        cv.set(x, 3, fol[4] if (x % 3 != 0 and x < 33) else fol[3])
    for sx in (9, 15, 22, 29, 35):
        cv.set(sx, 2, fol[4] if sx < 32 else fol[3])
        cv.set(sx + 1, 2, fol[3] if sx < 32 else fol[2])
    for sy in (5, 8):
        cv.set(6, sy, fol[5]); cv.set(5, sy + 1, fol[3])
        cv.set(40, sy, fol[2]); cv.set(41, sy + 1, fol[1])

    # Crisp sunlit 3/4 front-top shoulder ridge (y=9..10) + subtle under-ridge dip (y=11)
    for x in range(7, 40):
        m = (x * 7) % 5
        if m in (0, 1, 2):
            cv.set(x, 9, fol[5])
            cv.set(x, 10, fol[6] if x < 33 else fol[5])
        elif m == 3:
            cv.set(x, 9, grn[4])
            cv.set(x, 10, fol[5] if x < 33 else fol[4])
        else:
            cv.set(x, 10, fol[4])
            cv.set(x, 11, fol[1])

    return cv.save("mo2k-c20-hedge-boxwood-3")


# ==============================================================================
# 2. mo2k-c20-flowerbed-tulip (3x2 = 48x32, Form-Class A)
# Vibrant spring urban plaza raised brick planter bursting with clusters of
# crimson, yellow, and pink tulips and pansies.
# ==============================================================================
def gen_flowerbed_tulip() -> Path:
    cv = Canvas(48, 32)
    brk = R["brick"]
    stn = R["stone"]
    soil = R["soil"]
    fol = R["foliage"]
    grn = R["green"]

    # Ground shadow
    cv.ground_shadow_rect(4, 28, 46, 31, R["pavement"][0])
    cv.hline(5, 45, 30, R["kuro"][1])

    # --- Form-Class A Raised Brick Planter with Stone Coping (x=2..44, y=15..29) ---
    cv.rect(2, 15, 44, 20, stn[5])
    cv.hline(3, 43, 15, stn[6])
    cv.vline(2, 15, 20, stn[2])
    cv.vline(44, 15, 20, stn[1])
    cv.vline(3, 16, 19, stn[6])
    cv.vline(43, 16, 19, stn[4])

    # Rich dark mulched garden soil bed (x=5..41, y=16..18)
    cv.rect(5, 16, 41, 18, soil[1])
    for y in range(16, 19):
        for x in range(5, 42):
            if (x * 3 + y * 5) % 4 == 0:
                cv.set(x, y, soil[0])
            elif (x * 7 + y) % 6 == 0:
                cv.set(x, y, soil[2])

    # Crisp 2px front stone coping ledge (y=19..20)
    cv.hline(3, 43, 19, stn[5])
    cv.hline(3, 35, 20, stn[6])
    cv.hline(36, 43, 20, stn[5])
    for jx in (12, 23, 34):
        cv.set(jx, 19, stn[3])
        cv.set(jx, 20, stn[4])

    # 1px under-coping overhang shadow (y=21)
    cv.hline(2, 44, 21, brk[0])
    cv.hline(3, 43, 21, brk[1])

    # Running-bond red/terracotta brick masonry front wall (x=2..44, y=22..29)
    cv.rect(2, 22, 44, 29, brk[3])
    cv.vline(2, 21, 29, brk[0])
    cv.vline(44, 21, 29, brk[0])
    cv.hline(3, 43, 24, stn[2])
    cv.hline(3, 43, 27, stn[2])
    courses = [(22, 23, 0), (25, 26, 4), (28, 28, 1)]
    brick_tones = [brk[3], brk[4], brk[5], R["rooftile"][3], R["aka"][4], brk[2]]
    for cy0, cy1, offset in courses:
        for bx in range(3 - offset, 44, 7):
            tone = brick_tones[((bx + cy0 * 3) // 3) % len(brick_tones)]
            x_start = max(3, bx)
            x_end = min(43, bx + 5)
            for yy in range(cy0, cy1 + 1):
                for xx in range(x_start, x_end + 1):
                    c = tone
                    if xx > 36 and tone in (brk[5], R["aka"][4]):
                        c = brk[3]
                    cv.set(xx, yy, c)
                if yy == 25 and x_start < 34:
                    cv.set(x_start, yy, brk[5])
            if 3 <= bx + 6 <= 43:
                cv.vline(bx + 6, cy0, cy1, stn[2])
    cv.hline(2, 44, 29, brk[0])

    # --- Lush Tulip & Pansy Foliage Base (y=9..18) ---
    leaf_tones = [fol[0], fol[1], fol[2], grn[2], fol[4], fol[5]]
    for idx, cx in enumerate((8, 14, 20, 26, 32, 38)):
        cv.leaf_cluster(cx, 13 + (idx % 2), 4, 4, leaf_tones, seed=310 + idx)
    blade_specs = [
        (5, 16, 4, 9, grn[3]), (7, 17, 6, 8, fol[4]), (11, 16, 12, 8, grn[2]),
        (16, 16, 15, 7, fol[4]), (21, 16, 20, 7, grn[3]), (25, 17, 26, 8, fol[3]),
        (29, 16, 30, 8, grn[3]), (35, 16, 34, 8, fol[4]), (40, 16, 41, 9, grn[2]),
    ]
    for x0, y0, x1, y1, col in blade_specs:
        cv.line(x0, y0, x1, y1, col)
        cv.line(x0 + 1, y0, x1 + 1, y1 + 1, fol[1])

    # --- Clustered Spring Tulip Goblets ---
    red_r = R["red"]
    stamp_tulip(cv, 7, 5, red_r, stem_len=6)
    stamp_tulip(cv, 11, 3, red_r, stem_len=7)
    stamp_tulip(cv, 15, 6, red_r, stem_len=6)
    stamp_tulip(cv, 9, 9, R["maple"], stem_len=5)

    yel_r = R["yellow"]
    org_r = R["orange"]
    stamp_tulip(cv, 19, 4, yel_r, stem_len=7)
    stamp_tulip(cv, 23, 2, yel_r, stem_len=8)
    stamp_tulip(cv, 27, 4, org_r, stem_len=7)
    stamp_tulip(cv, 21, 8, org_r, stem_len=5)
    stamp_tulip(cv, 25, 8, yel_r, stem_len=5)

    pnk_r = R["pink"]
    stamp_tulip(cv, 32, 4, pnk_r, stem_len=7)
    stamp_tulip(cv, 36, 3, pnk_r, stem_len=7)
    stamp_tulip(cv, 39, 6, pnk_r, stem_len=6)
    stamp_tulip(cv, 34, 8, pnk_r, stem_len=5)

    # --- Organic 5-Petal Foreground Pansy Clusters + Leaf Accents (y=14..19) ---
    pansies = [
        (8, 16, R["blue"][5], R["navy"][4], R["navy"][2], 0),
        (11, 17, R["blue"][4], R["navy"][3], R["navy"][1], 1),
        (15, 16, R["white"][6], R["coolwhite"][4], R["navy"][3], 0),
        (20, 16, R["orange"][5], R["orange"][4], R["red"][2], 1),
        (24, 17, R["navy"][5], R["navy"][4], R["navy"][1], 0),
        (29, 16, R["yellow"][5], R["yellow"][4], R["orange"][3], 1),
        (33, 17, R["pink"][5], R["pink"][4], R["pink"][2], 0),
        (37, 16, R["pink"][5], R["pink"][3], R["maple"][2], 1),
        (40, 15, R["blue"][5], R["blue"][3], R["navy"][2], 0),
    ]
    for px, py, hi, mid, dk, var in pansies:
        stamp_pansy_organic(cv, px, py, hi, mid, dk, var)
        cv.set(px - 2, py + 1, fol[3])

    return cv.save("mo2k-c20-flowerbed-tulip")


# ==============================================================================
# 3. mo2k-c20-planter-olive-m (2x3 = 32x48, Form-Class C)
# Stylish boutique-front large terracotta urn planter growing a silvery-green
# Mediterranean olive tree with organic clustered foliage.
# ==============================================================================
def gen_planter_olive_m() -> Path:
    cv = Canvas(32, 48)
    brk = R["brick"]
    rft = R["rooftile"]
    aka = R["aka"]
    mid = R["midori"]
    mos = R["moss"]
    stn = R["stone"]

    # Ground oval cast shadow
    cv.ground_shadow_ellipse(16.8, 44.5, 9.5, 2.5)

    # --- Large Boutique Terracotta Urn Planter (x=7..24, y=28..45) ---
    urn_rows = {
        32: (8, 23),
        33: (9, 22),
        34: (8, 23),
        35: (7, 24),
        36: (7, 24),
        37: (7, 24),
        38: (8, 23),
        39: (8, 23),
        40: (9, 22),
        41: (10, 21),
        42: (11, 20),
        43: (9, 22),
        44: (9, 22),
    }
    for y, (x0, x1) in urn_rows.items():
        w = max(x1 - x0, 1)
        for x in range(x0, x1 + 1):
            t = (x - x0) / w
            if x == x0 or x == x1:
                c = brk[1] if x == x0 else brk[0]
            elif y == 33:
                c = brk[2] if t < 0.45 else brk[1]
            elif y == 34:
                if (x - x0) % 3 == 1 and t < 0.7:
                    c = aka[6]
                else:
                    c = rft[5] if t < 0.45 else (brk[4] if t < 0.75 else brk[2])
            elif y == 43:
                c = aka[5] if t < 0.45 else (brk[4] if t < 0.75 else brk[2])
            elif y == 44:
                c = brk[0]
            else:
                if t < 0.16:
                    c = brk[4]
                elif t < 0.38:
                    c = aka[5] if y < 39 else brk[5]
                elif t < 0.62:
                    c = brk[4]
                elif t < 0.84:
                    c = brk[2]
                else:
                    c = brk[1]
            cv.set(x, y, c)

    # 3/4 Elliptical Terracotta Rim & Rich Soil Top (y=28..32, clean natural soil + 2 subtle pebbles!)
    for y in range(28, 33):
        for x in range(7, 25):
            dx = (x - 15.5) / 8.5
            dy = (y - 30.0) / 2.5
            d = dx * dx + dy * dy
            if d <= 1.08:
                if d >= 0.56:
                    if y <= 29 and x < 18:
                        c = aka[5]
                    elif y >= 31 and x < 19:
                        c = aka[6] if x < 15 else rft[5]
                    elif x >= 21:
                        c = brk[2]
                    else:
                        c = brk[4]
                    if d > 0.90 and (y == 32 or x >= 23 or x <= 7):
                        c = brk[1] if x <= 14 else brk[0]
                    cv.set(x, y, c)
                else:
                    # Deep rich Mediterranean soil bed (no noisy checkerboard!)
                    c = R["soil"][1] if (x + y) % 2 == 0 else R["soil"][0]
                    if y == 30 and x in (11, 19):
                        c = R["soil"][3]  # Subtle warm terracotta gravel accent
                    cv.set(x, y, c)

    # --- Gnarled Mediterranean Olive Trunk & Forked Boughs (y=18..30) ---
    trunk_pts = [
        (14, 30, stn[3]), (15, 30, stn[4]), (16, 30, stn[2]), (17, 30, stn[0]),
        (14, 29, stn[4]), (15, 29, stn[5]), (16, 29, stn[3]), (17, 29, stn[1]),
        (14, 28, stn[4]), (15, 28, stn[5]), (16, 28, stn[2]),
        (13, 27, stn[3]), (14, 27, stn[5]), (15, 27, stn[3]), (16, 27, stn[1]),
        (13, 26, stn[4]), (14, 26, stn[5]), (15, 26, stn[2]), (16, 26, stn[0]),
        (14, 25, stn[4]), (15, 25, stn[5]), (16, 25, stn[2]),
        (14, 24, stn[3]), (15, 24, stn[4]), (16, 24, stn[2]), (17, 24, stn[1]),
        (13, 23, stn[4]), (14, 23, stn[5]), (15, 23, stn[2]), (16, 23, stn[3]), (17, 23, stn[1]),
    ]
    for tx, ty, tc in trunk_pts:
        cv.set(tx, ty, tc)
    cv.line(13, 23, 10, 19, stn[4])
    cv.line(14, 23, 11, 19, stn[2])
    cv.line(16, 23, 20, 19, stn[3])
    cv.line(17, 23, 21, 19, stn[1])

    # --- Silvery-Green Clustered Mediterranean Olive Foliage (y=2..23) ---
    olive_back = [mid[0], mid[1], mid[2], mid[3], mid[4], mid[5]]
    olive_mid = [mid[0], mid[1], mid[3], mos[3], mid[5], mid[6]]
    olive_sun = [mid[1], mid[2], mid[4], mid[5], mid[6], mid[7]]

    cv.leaf_cluster(8, 17, 5, 4, olive_back, seed=401)
    cv.leaf_cluster(22, 17, 6, 4, olive_back, seed=402)
    cv.leaf_cluster(16, 19, 5, 3, olive_back, seed=403)

    cv.leaf_cluster(7, 12, 5, 5, olive_mid, seed=404)
    cv.leaf_cluster(23, 12, 6, 5, olive_mid, seed=405)
    cv.leaf_cluster(16, 14, 6, 5, olive_mid, seed=406)

    cv.leaf_cluster(11, 7, 5, 4, olive_sun, seed=407)
    cv.leaf_cluster(20, 8, 5, 4, olive_mid, seed=408)
    cv.leaf_cluster(15, 5, 4, 3, olive_sun, seed=409)
    cv.leaf_cluster(11, 13, 4, 3, olive_sun, seed=410)
    # Carve 2 subtle dark sub-canopy crevices so clusters separate like keyaki!
    cv.set(14, 9, mid[2]); cv.set(15, 10, mid[1]); cv.set(16, 10, mid[1])
    cv.set(11, 15, mid[1]); cv.set(12, 16, mid[0])

    sprigs = [
        (4, 11, mid[6]), (3, 12, mid[5]), (6, 6, mid[6]), (11, 2, mid[6]), (15, 2, mid[5]),
        (21, 4, mid[5]), (27, 9, mid[4]), (28, 13, mid[3]), (3, 17, mid[4]), (27, 17, mid[2]),
    ]
    for sx, sy, sc in sprigs:
        cv.set(sx, sy, sc)
        cv.set(sx + (1 if sx < 16 else -1), sy + 1, mid[3])

    for ox, oy, is_ripe in [(10, 15, True), (18, 16, True), (14, 11, False), (22, 14, True), (8, 10, False)]:
        if is_ripe:
            cv.set(ox, oy, R["ink"][1])
            cv.set(ox, oy - 1, R["navy"][2])
        else:
            cv.set(ox, oy, mos[4])
            cv.set(ox + 1, oy, mos[2])

    return cv.save("mo2k-c20-planter-olive-m")


# ==============================================================================
# 4. mo2k-c20-planter-bamboo (3x3 = 48x48, Form-Class C)
# Sleek architectural concrete trough planter sprouting slender segmented
# emerald bamboo stalks and feathery leaf clusters.
# ==============================================================================
def gen_planter_bamboo() -> Path:
    cv = Canvas(48, 48)
    con = R["concrete"]
    asp = R["asphalt"]
    fol = R["foliage"]
    grn = R["green"]
    strw = R["straw"]

    # Ground shadow
    cv.ground_shadow_rect(5, 44, 46, 47, R["pavement"][0])
    cv.hline(6, 45, 46, R["kuro"][1])

    # --- Sleek Architectural 3/4 Concrete Trough Planter (x=3..44, y=32..45) ---
    cv.rect(3, 32, 44, 37, con[4])
    cv.hline(4, 43, 32, con[5])
    cv.vline(3, 32, 45, con[0])
    cv.vline(44, 32, 45, con[0])
    cv.vline(4, 33, 36, con[6])
    cv.vline(43, 33, 36, con[3])

    cv.rect(5, 33, 42, 35, asp[1])
    for y in range(33, 36):
        for x in range(5, 43):
            v = (x * 5 + y * 9) % 7
            if v == 0:
                cv.set(x, y, R["pavement"][3])
            elif v == 1:
                cv.set(x, y, asp[3])
            elif v == 2:
                cv.set(x, y, R["soil"][0])

    cv.hline(4, 43, 36, con[5])
    cv.hline(4, 36, 37, con[6])
    cv.hline(37, 43, 37, con[5])
    cv.hline(4, 43, 38, con[1])

    cv.rect(4, 39, 43, 43, con[4])
    for y in range(39, 44):
        for x in range(4, 44):
            if x < 15 and (x + y) % 4 == 0:
                cv.set(x, y, con[5])
            elif x > 33 and (x + y) % 3 == 0:
                cv.set(x, y, con[3])
    cv.hline(4, 32, 39, con[5])
    cv.vline(23, 39, 43, con[2])
    cv.vline(24, 39, 43, con[5])
    for tx, ty in [(9, 41), (18, 41), (29, 41), (38, 41)]:
        cv.set(tx, ty, con[1])
        cv.set(tx + 1, ty, con[5])
    cv.rect(4, 44, 43, 45, asp[1])
    cv.hline(4, 43, 44, asp[0])
    cv.hline(3, 44, 45, asp[0])

    def stamp_feathery_bamboo_tuft(cx: int, cy: int, bright: bool = True) -> None:
        """
        Lush 2px-thick drooping bamboo leaf cluster (3 overlapping pointed lancet plumes
        fanning left-down, center-down, right-down — rich leaf mass, zero spidery 1px X-lines!).
        """
        hi = fol[6] if bright else fol[4]
        lit = fol[5] if bright else grn[3]
        mid = fol[4] if bright else grn[2]
        sh = fol[2] if bright else grn[1]
        dk = fol[0]

        # Dark backing pocket under cluster heart
        cv.rect(cx - 2, cy, cx + 2, cy + 2, dk)
        # Left drooping lancet leaf (2px thick tapering to 1px point)
        for dx, dy, c in [(-1, -1, hi), (-2, 0, hi), (-1, 0, lit), (-3, 1, hi), (-2, 1, lit), (-4, 2, lit), (-3, 2, mid), (-5, 3, mid)]:
            cv.set(cx + dx, cy + dy, c)
        # Center-left & center drooping lancet leaf
        for dx, dy, c in [(0, -1, hi), (0, 0, hi), (-1, 1, lit), (0, 1, mid), (-1, 2, lit), (0, 2, sh), (0, 3, mid), (0, 4, sh)]:
            cv.set(cx + dx, cy + dy, c)
        # Right drooping lancet leaf
        for dx, dy, c in [(1, -1, lit), (1, 0, lit), (2, 0, mid), (2, 1, mid), (3, 1, sh), (3, 2, sh), (4, 2, dk), (4, 3, sh)]:
            cv.set(cx + dx, cy + dy, c)

    def draw_bamboo_culm(x_base: int, y_top: int, y_bot: int, sway: float, is_front: bool) -> list[tuple[int, int]]:
        nodes: list[tuple[int, int]] = []
        step = 5 if is_front else 6
        for y in range(y_bot, y_top - 1, -1):
            prog = (y_bot - y) / max(y_bot - y_top, 1)
            cx = int(round(x_base + sway * (prog ** 1.6)))
            is_node = ((y_bot - y) % step == 2) and (y > y_top + 1)
            if is_front:
                if is_node:
                    cv.set(cx - 1, y, strw[4])
                    cv.set(cx, y, strw[5])
                    cv.set(cx + 1, y, fol[3])
                    if y + 1 <= y_bot:
                        cv.set(cx, y + 1, fol[1])
                        cv.set(cx + 1, y + 1, fol[0])
                    nodes.append((cx, y))
                else:
                    cv.set(cx, y, fol[5] if y < 22 else fol[4])
                    cv.set(cx + 1, y, fol[2] if y >= 22 else fol[3])
            else:
                if is_node:
                    cv.set(cx, y, grn[3])
                    cv.set(cx + 1, y, grn[1])
                    nodes.append((cx, y))
                else:
                    cv.set(cx, y, grn[2])
                    cv.set(cx + 1, y, grn[0])
        return nodes

    # 1) Back bamboo foliage & darker culms
    back_specs = [(8, 8, -1.4), (15, 5, -0.7), (22, 6, 0.3), (30, 5, 0.8), (38, 8, 1.5)]
    back_nodes: list[tuple[int, int]] = []
    for xb, yt, sw in back_specs:
        back_nodes.extend(draw_bamboo_culm(xb, yt, 34, sw, is_front=False))
    for nx, ny in back_nodes:
        if ny <= 21:
            stamp_feathery_bamboo_tuft(nx, ny - 1, bright=False)

    # 2) Front vivid emerald segmented culms (drawn over back leaves so stalks read crisply!)
    front_specs = [(11, 6, -1.6), (18, 4, -0.8), (25, 3, 0.2), (33, 4, 1.0), (40, 7, 1.8)]
    front_nodes: list[tuple[int, int]] = []
    for xb, yt, sw in front_specs:
        ns = draw_bamboo_culm(xb, yt, 35, sw, is_front=True)
        front_nodes.extend(ns)
        top_x = int(round(xb + sw))
        stamp_feathery_bamboo_tuft(top_x, yt, bright=True)

    # Front feathery bamboo leaf clusters at upper & mid nodes (leaving y=22..35 culms cleanly exposed!)
    for i, (nx, ny) in enumerate(front_nodes):
        if ny <= 15:
            stamp_feathery_bamboo_tuft(nx + (-1 if i % 2 == 0 else 1), ny, bright=True)
        elif 16 <= ny <= 21 and i % 2 == 0:
            stamp_feathery_bamboo_tuft(nx, ny, bright=True)

    return cv.save("mo2k-c20-planter-bamboo")


# ==============================================================================
# 5. mo2k-c20-rooftop-garden-b (3x2 = 48x32, Form-Class A)
# Sunny urban rooftop wooden garden planter box overflowing with leafy lettuce,
# red cherry tomatoes on bamboo stakes, and basil.
# ==============================================================================
def gen_rooftop_garden_b() -> Path:
    cv = Canvas(48, 32)
    ced = R["cedar"]
    wd = R["wood"]
    stl = R["steel"]
    soil = R["soil"]
    fol = R["foliage"]
    grn = R["green"]
    strw = R["straw"]

    # Ground shadow
    cv.ground_shadow_rect(4, 28, 46, 31, R["pavement"][0])
    cv.hline(5, 45, 30, R["kuro"][1])

    # --- Form-Class A Rooftop Cedar Wooden Planter Box (x=2..44, y=15..29) ---
    cv.rect(2, 15, 44, 20, ced[4])
    cv.hline(3, 43, 15, ced[5])
    cv.vline(2, 15, 29, wd[0])
    cv.vline(44, 15, 29, wd[0])
    cv.vline(3, 16, 19, ced[6])
    cv.vline(43, 16, 19, ced[3])

    cv.rect(5, 16, 41, 18, soil[1])
    for y in range(16, 19):
        for x in range(5, 42):
            if (x * 5 + y * 3) % 4 == 0:
                cv.set(x, y, soil[0])
            elif (x + y * 2) % 5 == 0:
                cv.set(x, y, soil[2])
            elif (x * 7 + y) % 11 == 0:
                cv.set(x, y, R["cream"][5])

    cv.hline(3, 43, 19, ced[5])
    cv.hline(3, 36, 20, ced[6])
    cv.hline(37, 43, 20, ced[5])
    for bx in (3, 4, 42, 43):
        cv.set(bx, 15, stl[2])
        cv.set(bx, 20, stl[2])

    cv.hline(3, 43, 21, wd[1])

    cv.rect(3, 22, 43, 28, ced[4])
    for y in (22, 23, 24, 26, 27, 28):
        for x in range(6, 41):
            g = (x // 3 + y * 2) % 5
            if y in (22, 26) and x < 34:
                cv.set(x, y, ced[5] if g != 0 else ced[4])
            elif g == 0:
                cv.set(x, y, ced[3])
            elif g == 3 and x < 30:
                cv.set(x, y, ced[5])
            elif x > 35:
                cv.set(x, y, ced[3] if g < 3 else wd[3])
    cv.hline(6, 40, 25, wd[1])
    for px0, px1, lit in [(3, 5, True), (41, 43, False)]:
        cv.rect(px0, 21, px1, 28, ced[4] if lit else ced[2])
        cv.vline(px0, 21, 28, ced[5] if lit else wd[2])
        cv.vline(px1, 21, 28, wd[2] if lit else wd[1])
        for by in (23, 27):
            cv.set(px0 + 1, by, stl[2])
            cv.set(px0 + 1, by - 1, stl[4] if lit else stl[3])
    cv.hline(2, 44, 29, wd[0])

    # --- Zone 1 (Left x=4..17, y=10..19): Frilly Ruffled Leafy Lettuce Heads ---
    def stamp_ruffled_lettuce(cx: int, cy: int, seed: int) -> None:
        # Organic notched 5-leaf rosette (not a smooth circular coin!)
        lettuce_tones = [fol[1], fol[2], fol[3], fol[5], fol[6], R["cream"][5]]
        cv.leaf_cluster(cx, cy, 3, 3, lettuce_tones, seed=seed)
        # Frilly curled leaf ribs & tender heart
        cv.set(cx, cy, R["cream"][5])
        cv.set(cx - 1, cy, fol[6])
        cv.set(cx, cy - 1, fol[6])
        cv.set(cx + 1, cy + 1, fol[3])
        # Notched outer leaf ruffles
        for ox, oy, oc in [(-3, -1, fol[5]), (-2, -3, fol[6]), (2, -2, fol[5]), (-3, 2, fol[4]), (3, 1, fol[3])]:
            cv.set(cx + ox, cy + oy, oc)

    stamp_ruffled_lettuce(10, 13, seed=521)   # Back crisphead lettuce
    stamp_ruffled_lettuce(7, 16, seed=522)    # Front-left overflowing butterhead
    stamp_ruffled_lettuce(13, 16, seed=523)   # Front-mid curly lettuce
    # Small young romaine sprout bridging toward center while leaving dark soil visible at x=16..18
    cv.set(16, 15, fol[5]); cv.set(16, 16, fol[4]); cv.set(17, 16, fol[3]); cv.set(17, 17, fol[1])

    # --- Zone 2 (Center x=18..31, y=1..18): Cherry Tomatoes on Tall Bamboo Stakes ---
    # 3 slender golden bamboo stakes rising to y=1 + horizontal bamboo cross-tie at y=4
    for sx in (20, 25, 29):
        cv.vline(sx, 1, 17, strw[4])
        cv.vline(sx + 1, 1, 17, strw[2])
    cv.hline(19, 31, 4, strw[5])

    tom_tones = [fol[0], fol[1], fol[2], fol[3], fol[4], fol[5]]
    cv.leaf_cluster(22, 14, 4, 4, tom_tones, seed=501)
    cv.leaf_cluster(27, 14, 4, 4, tom_tones, seed=502)
    cv.leaf_cluster(24, 9, 5, 4, tom_tones, seed=503)
    cv.leaf_cluster(22, 7, 3, 2, tom_tones, seed=504)
    cv.leaf_cluster(28, 7, 3, 2, tom_tones, seed=505)
    # Re-expose bamboo stake tips (y=1..3) + horizontal bamboo tie bar (y=4) + twine knots!
    cv.hline(19, 31, 4, strw[4])
    for sx in (20, 25, 29):
        cv.set(sx, 1, strw[5]); cv.set(sx + 1, 1, strw[3])
        cv.set(sx, 2, strw[5]); cv.set(sx + 1, 2, strw[2])
        cv.set(sx, 3, strw[4]); cv.set(sx + 1, 3, strw[2])
        cv.set(sx, 4, wd[2]); cv.set(sx + 1, 4, wd[1])  # Twine knot

    tomatoes = [
        (20, 8, True), (23, 7, True), (26, 9, False), (29, 10, True),
        (19, 13, True), (22, 12, True), (25, 14, True), (28, 13, False), (24, 16, True),
    ]
    for tx, ty, is_red in tomatoes:
        if is_red:
            cv.set(tx, ty, R["red"][5])
            cv.set(tx + 1, ty, R["red"][3])
            cv.set(tx, ty + 1, R["red"][3])
            cv.set(tx + 1, ty + 1, R["red"][1])
        else:
            cv.set(tx, ty, R["orange"][5])
            cv.set(tx + 1, ty, R["orange"][4])
            cv.set(tx, ty + 1, R["orange"][3])
            cv.set(tx + 1, ty + 1, R["orange"][2])

    # --- Zone 3 (Right x=32..42, y=9..19): Bushy Sweet Basil Mound ---
    basil_tones = [grn[0], grn[1], grn[2], grn[3], grn[4], fol[5]]
    cv.leaf_cluster(35, 13, 3, 3, basil_tones, seed=511)
    cv.leaf_cluster(39, 14, 3, 3, basil_tones, seed=512)
    cv.leaf_cluster(36, 16, 4, 3, basil_tones, seed=513)
    for bx, by in [(34, 10), (38, 11), (36, 14), (40, 15)]:
        cv.set(bx, by, grn[5])
        cv.set(bx + 1, by, grn[4])
        cv.set(bx - 1, by + 1, grn[4])
        cv.set(bx + 1, by + 1, grn[2])

    return cv.save("mo2k-c20-rooftop-garden-b")


# ==============================================================================
# 6. mo2k-c20-vertical-green-w (3x3 = 48x48, Form-Class B)
# Modern eco-building vertical living plant wall frame richly textured with
# layered ferns, trailing ivy, and contrasting lime/emerald foliage.
# ==============================================================================
def gen_vertical_green_w() -> Path:
    cv = Canvas(48, 48)
    kur = R["kuro"]
    stl = R["steel"]
    con = R["concrete"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    tel = R["teal"]

    # Ground shadow
    cv.ground_shadow_rect(4, 44, 46, 47, R["pavement"][0])
    cv.hline(5, 45, 46, kur[1])

    # --- Form-Class B Architectural Frame + 3/4 Top Hood + 3/4 Lower Trough ---
    cv.rect(3, 2, 44, 6, kur[4])
    cv.hline(4, 43, 2, stl[5])
    cv.rect(4, 3, 43, 5, stl[4])
    for x in range(13, 43, 10):
        cv.vline(x, 3, 5, stl[3])
        cv.vline(x + 1, 3, 5, stl[5])
    cv.hline(4, 38, 6, stl[6])
    cv.hline(39, 43, 6, stl[5])
    cv.hline(4, 43, 7, kur[0])

    # Strictly vertical dark steel side mullions
    cv.rect(3, 2, 5, 38, kur[2])
    cv.vline(3, 2, 38, kur[0])
    cv.vline(4, 3, 37, kur[4])
    cv.vline(5, 7, 37, kur[1])

    cv.rect(42, 2, 44, 38, kur[1])
    cv.vline(42, 7, 37, kur[0])
    cv.vline(43, 3, 37, kur[3])
    cv.vline(44, 2, 38, kur[0])

    cv.rect(6, 8, 41, 37, kur[0])

    # Thick 3/4 Lower Drainage Trough Base (x=2..45, y=37..45)
    cv.rect(2, 37, 45, 45, con[3])
    cv.vline(2, 37, 45, kur[0])
    cv.vline(45, 37, 45, kur[0])
    cv.hline(3, 44, 37, con[5])
    cv.rect(5, 38, 42, 39, kur[1])
    for gx in range(6, 42, 3):
        cv.set(gx, 38, stl[3])
        cv.set(gx + 1, 39, kur[0])
    cv.hline(3, 38, 40, con[6])
    cv.hline(39, 44, 40, con[5])
    cv.hline(3, 44, 41, con[1])
    cv.rect(3, 42, 44, 44, con[4])
    for x in range(32, 45):
        cv.vline(x, 42, 44, con[3])
    cv.hline(2, 45, 45, kur[0])

    # --- Rich Sweeping Diagonal Living-Wall Tapestry (100% lush lime/emerald/teal/olive/fern!) ---
    lime_tones = [fol[1], fol[3], fol[4], mos[4], fol[5], fol[6]]
    em_tones = [grn[0], grn[1], grn[2], grn[3], grn[4], grn[5]]
    deep_teal = [fol[0], tel[0], tel[1], tel[2], grn[3], tel[4]]
    sage_olive = [mos[0], mos[1], mos[2], mos[3], R["midori"][5], R["midori"][6]]

    for cy in range(10, 37, 5):
        for cx in range(8, 41, 5):
            band = cx + cy * 1.15
            if 26 <= band <= 41 or 58 <= band <= 70:
                t = lime_tones
            elif 42 <= band <= 57:
                t = em_tones if (cx + cy) % 2 == 0 else sage_olive
            else:
                t = deep_teal
            cv.leaf_cluster(cx, cy, 4, 3, t, seed=600 + cx * 3 + cy)

    # Diagonal sweeping bright chartreuse/lime Pothos & Hosta drift
    for idx, (lx, ly) in enumerate([(26, 11), (31, 12), (21, 15), (16, 19), (11, 23), (24, 27), (19, 31), (13, 34)]):
        cv.leaf_cluster(lx, ly, 4, 3, lime_tones, seed=650 + idx)

    # Contrasting deep emerald & blue-green Monstera / Philodendron drifts
    for idx, (ex, ey) in enumerate([(36, 13), (38, 19), (26, 20), (21, 23), (9, 29), (30, 33)]):
        cv.leaf_cluster(ex, ey, 4, 3, em_tones if idx % 2 == 0 else deep_teal, seed=680 + idx)

    # Feathery radiating Sword-Fern Rosettes (3 distinct fern clusters across the living wall!)
    def stamp_fern_rosette(fx: int, fy: int) -> None:
        fronds = [(-5, -3), (-6, 1), (-4, 4), (0, -4), (4, -3), (6, 1), (4, 4), (0, 5)]
        for dx, dy in fronds:
            cv.line(fx, fy, fx + dx, fy + dy, fol[5] if dx + dy <= 0 else fol[3])
            mx, my = fx + dx // 2, fy + dy // 2
            cv.set(mx - 1, my, fol[6] if dx <= 0 else fol[4])
            cv.set(mx + 1, my + 1, fol[1])
        cv.set(fx, fy, fol[4])
        cv.set(fx + 1, fy + 1, fol[0])

    stamp_fern_rosette(12, 13)
    stamp_fern_rosette(28, 22)
    stamp_fern_rosette(35, 30)

    # Cascading trailing English Ivy strands draping down the wall & over the bottom 3/4 trough lip
    ivy_strands = [
        [(10, 26), (9, 29), (10, 32), (9, 35), (9, 38), (8, 40), (9, 42)],
        [(14, 35), (14, 38), (13, 41)],
        [(23, 28), (22, 31), (23, 34), (22, 37), (23, 40), (22, 42), (23, 43)],
        [(27, 36), (27, 39), (26, 41)],
        [(36, 35), (37, 38), (36, 40), (37, 42)],
    ]
    for strand in ivy_strands:
        for i, (ix, iy) in enumerate(strand):
            cv.set(ix, iy, grn[4] if i % 2 == 0 else fol[5])
            cv.set(ix - 1, iy, grn[3] if i % 2 == 1 else fol[4])
            cv.set(ix + 1, iy + 1, con[1] if iy >= 40 else fol[0])

    for x in range(6, 42):
        if x % 3 != 0:
            cv.set(x, 8, fol[0])

    return cv.save("mo2k-c20-vertical-green-w")


# ==============================================================================
# 7. mo2k-c20-hydrangea-bush (2x2 = 32x32, Form-Class C)
# Lush early-summer urban garden hydrangea shrub packed with rounded sky-blue,
# periwinkle, and soft-pink blossom clusters.
# ==============================================================================
def gen_hydrangea_bush() -> Path:
    cv = Canvas(32, 32)
    fol = R["foliage"]
    grn = R["green"]
    blu = R["blue"]
    nav = R["navy"]
    pnk = R["pink"]
    cwh = R["coolwhite"]
    kin = R["kinari"]

    # Ground shadow + woody stems at base
    cv.ground_shadow_ellipse(16.5, 28.0, 11.5, 2.6)
    for sx, c in [(13, R["wood"][3]), (14, R["wood"][1]), (17, R["wood"][2]), (18, R["wood"][0])]:
        cv.vline(sx, 25, 28, c)

    # Broad serrated dark-emerald hydrangea foliage mound
    shrub_back = [fol[0], fol[1], grn[1], fol[2], fol[3], fol[4]]
    shrub_lit = [fol[0], fol[1], fol[2], grn[2], fol[4], fol[5]]
    for idx, (lx, ly, rx, ry) in enumerate([
        (8, 22, 6, 4), (23, 22, 6, 4), (16, 23, 7, 4),
        (6, 15, 5, 5), (25, 15, 5, 5), (15, 14, 8, 7),
        (10, 9, 5, 4), (21, 9, 5, 4),
    ]):
        cv.leaf_cluster(lx, ly, rx, ry, shrub_lit if ly < 16 and lx < 18 else shrub_back, seed=700 + idx)

    rim_leaves = [
        (3, 19, fol[4], fol[2]), (2, 14, fol[5], fol[3]), (5, 7, fol[5], grn[3]),
        (15, 3, fol[5], fol[3]), (25, 6, fol[4], grn[2]), (28, 13, grn[3], grn[1]),
        (28, 20, grn[2], fol[1]), (7, 25, fol[3], fol[1]), (16, 26, grn[2], fol[0]), (23, 25, fol[2], fol[0]),
    ]
    for lx, ly, hi, sh in rim_leaves:
        cv.set(lx, ly, hi)
        cv.set(lx + (1 if lx < 16 else -1), ly, hi)
        cv.set(lx, ly + 1, sh)
        cv.set(lx + (1 if lx < 16 else -1), ly + 1, fol[0])

    # --- Organic Scalloped Floret Hydrangea Mopheads (built from bumpy floret puffs, zero egg-ovals!) ---
    def stamp_floret_cross(fx: int, fy: int, hi: tuple[int, int, int, int], mid: tuple[int, int, int, int], sh: tuple[int, int, int, int]) -> None:
        cv.set(fx, fy - 1, hi)
        cv.set(fx - 1, fy, hi)
        cv.set(fx, fy, mid)
        cv.set(fx + 1, fy, mid)
        cv.set(fx, fy + 1, sh)

    def stamp_hydrangea_corymb(cx: int, cy: int, pal: list[tuple[int, int, int, int]], seed: int) -> None:
        """
        pal = [deep_leaf_collar, dark_petal, mid_dark, mid, bright, specular]
        Composes each mophead out of 6 overlapping 4-petal floret crosses for authentic bumpy scalloped edges!
        """
        rng = random.Random(seed)
        # Dark leaf crevice cup underneath
        for dx in range(-4, 5):
            if abs(dx) < 4:
                cv.set(cx + dx, cy + 3, pal[0])
        # Lower/right shaded florets first
        puffs = [
            (2, 1, pal[3], pal[2], pal[1]),
            (0, 2, pal[3], pal[2], pal[1]),
            (-2, 1, pal[4], pal[3], pal[2]),
            (2, -1, pal[4], pal[3], pal[2]),
            (0, 0, pal[5], pal[4], pal[3]),
            (-2, -1, pal[5], pal[4], pal[3]),
            (0, -2, pal[5], pal[4], pal[3]),
        ]
        for ox, oy, hi, mid, sh in puffs:
            jx = ox + (1 if rng.random() > 0.82 and ox == 0 else 0)
            stamp_floret_cross(cx + jx, cy + oy, hi, mid, sh)
        # Tiny floret eye accents
        cv.set(cx - 1, cy - 1, pal[5])
        cv.set(cx + 1, cy, pal[2])

    sky_blue = [fol[0], blu[2], blu[3], blu[4], blu[5], cwh[5]]
    periwinkle = [fol[0], nav[2], nav[3], nav[4], nav[5], blu[5]]
    soft_pink = [fol[0], pnk[2], pnk[3], pnk[4], pnk[5], kin[5]]

    stamp_hydrangea_corymb(16, 7, soft_pink, seed=71)
    stamp_hydrangea_corymb(9, 10, sky_blue, seed=72)
    stamp_hydrangea_corymb(23, 11, periwinkle, seed=73)
    stamp_hydrangea_corymb(7, 18, periwinkle, seed=74)
    stamp_hydrangea_corymb(23, 19, soft_pink, seed=75)
    stamp_hydrangea_corymb(15, 15, sky_blue, seed=76)
    stamp_hydrangea_corymb(15, 22, sky_blue, seed=77)

    # Tuck 3 small serrated emerald leaf tips peeking naturally between flower heads!
    for lx, ly in [(12, 12), (19, 13), (11, 20), (19, 20)]:
        cv.set(lx, ly, fol[4])
        cv.set(lx + 1, ly + 1, fol[1])

    return cv.save("mo2k-c20-hydrangea-bush")


# ==============================================================================
# 8. mo2k-c20-pampas-grass-pl (3x2 = 48x32, Form-Class C)
# Dreamy autumn urban landscaping bed swaying with soft pastel-pink muhly grass
# plumes and silvery-gold pampas reeds.
# ==============================================================================
def gen_pampas_grass_pl() -> Path:
    cv = Canvas(48, 32)
    mos = R["moss"]
    strw = R["straw"]
    crm = R["cream"]
    wht = R["white"]
    pnk = R["pink"]
    kin = R["kinari"]
    stn = R["stone"]
    soil = R["soil"]

    # Ground shadow
    cv.ground_shadow_ellipse(24.5, 28.5, 20.5, 2.8)

    # Low natural river-cobble & dark mulch urban landscaping bed (x=4..43, y=24..29)
    for y in range(24, 29):
        for x in range(5, 43):
            dx = (x - 24.0) / 19.5
            dy = (y - 26.5) / 2.8
            if dx * dx + dy * dy <= 1.0:
                cv.set(x, y, soil[0] if (x + y) % 2 == 0 else soil[1])

    # Basal arching autumn-olive grass blades fanning from 4 tussock clumps
    for cx in (11, 20, 29, 37):
        for spread in range(-6, 7):
            bx_end = cx + spread + (1 if spread >= 0 else 0)
            by_end = 15 + abs(spread) // 2 + (cx + spread) % 2
            tone = mos[3] if spread < -1 else (mos[2] if spread < 2 else mos[1])
            if abs(spread) % 3 == 0:
                tone = strw[2] if spread > 0 else mos[4]
            cv.line(cx + spread // 3, 26, bx_end, by_end, tone)
        cv.rect(cx - 2, 25, cx + 2, 26, mos[0])

    # --- Graceful Tapered Silvery-Gold Pampas Reeds (feathery pointed plumes, zero blocky white bricks!) ---
    def draw_pampas_plume(x_base: int, y_base: int, x_tip: int, y_tip: int, plume_len: int) -> None:
        # Slender golden reed culm
        cv.line(x_base, y_base, x_tip, y_tip + plume_len // 2, strw[3])
        for i in range(plume_len + 1):
            t = i / max(plume_len, 1)
            py = y_tip + i
            # Gentle rightward breeze arch toward plume tip
            arch = (1.0 - t) ** 1.4 * 1.8
            px = int(round(x_tip + arch))
            if i == 0:
                # Delicate 1px silky pointed tip
                cv.set(px, py, wht[6])
            elif i in (1, plume_len):
                cv.set(px - 1, py, crm[6] if i == 1 else strw[4])
                cv.set(px, py, crm[4] if i == 1 else strw[3])
            else:
                # 3px silky core + airy alternating 1px feather barbs on windward/leeward sides
                cv.set(px - 1, py, wht[6] if t < 0.45 else crm[6])
                cv.set(px, py, crm[5] if t < 0.65 else strw[4])
                cv.set(px + 1, py, crm[3] if i % 2 == 0 else strw[3])
                if i % 2 == 1 and 2 <= i <= plume_len - 2:
                    cv.set(px + 2, py, crm[4])

    pampas_specs = [
        (9, 23, 10, 4, 9),
        (13, 23, 15, 1, 10),
        (18, 23, 19, 3, 9),
        (27, 23, 29, 2, 10),
        (32, 23, 34, 1, 10),
        (36, 23, 38, 4, 9),
        (40, 24, 42, 7, 8),
    ]
    for xb, yb, xt, yt, plen in pampas_specs:
        draw_pampas_plume(xb, yb, xt, yt, plen)

    # --- Dreamy Pastel-Pink Muhly Grass Clouds ---
    def stamp_muhly_cloud(cx: int, cy: int, rx: int, ry: int, seed: int) -> None:
        rng = random.Random(seed)
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                nx = dx / max(rx, 1.0)
                ny = dy / max(ry, 1.0)
                d = nx * nx + ny * ny
                if d > 1.05:
                    continue
                wisp = (dx + dy * 2 + seed) % 4
                if d > 0.70 and wisp == 0:
                    continue
                light = -nx * 0.45 - ny * 0.65 + (rng.random() - 0.5) * 0.22
                if light > 0.38:
                    c = kin[5] if wisp == 1 else pnk[5]
                elif light > 0.12:
                    c = pnk[4]
                elif light > -0.18:
                    c = pnk[3]
                elif light > -0.42:
                    c = pnk[2]
                else:
                    c = pnk[1]
                cv.set(cx + dx, cy + dy, c)
                if 0.55 < d <= 0.85 and wisp == 2 and dy <= 0:
                    cv.set(cx + dx + 1, cy + dy, pnk[4] if dy < -1 else pnk[3])

    stamp_muhly_cloud(10, 16, 6, 5, seed=801)
    stamp_muhly_cloud(23, 14, 7, 5, seed=802)
    stamp_muhly_cloud(36, 17, 6, 5, seed=803)
    stamp_muhly_cloud(17, 19, 5, 4, seed=804)

    for gx, gy in [(8, 21), (14, 20), (21, 19), (26, 20), (33, 21), (39, 21)]:
        cv.line(gx, gy + 4, gx + 1, gy, mos[3])
        cv.set(gx + 1, gy - 1, mos[4])

    cobbles = [
        (6, 27, 3), (10, 28, 4), (15, 28, 3), (20, 28, 4),
        (25, 28, 4), (30, 28, 3), (35, 28, 4), (40, 27, 3),
    ]
    for rx_c, ry_c, cw in cobbles:
        cv.hline(rx_c, rx_c + cw - 1, ry_c - 1, stn[5] if rx_c < 28 else stn[4])
        cv.hline(rx_c, rx_c + cw - 1, ry_c, stn[3] if rx_c < 28 else stn[2])
        cv.set(rx_c + cw - 1, ry_c, stn[1])
        cv.hline(rx_c, rx_c + cw - 1, ry_c + 1, stn[0])

    return cv.save("mo2k-c20-pampas-grass-pl")


# ==============================================================================
# 9. mo2k-c20-flower-tower-st (2x3 = 32x48, Form-Class C)
# Festive municipal 3-tier cascading vertical flower-tower planter overflowing
# with bright petunias, marigolds, and trailing greenery.
# ==============================================================================
def gen_flower_tower_st() -> Path:
    cv = Canvas(32, 48)
    kur = R["kuro"]
    fol = R["foliage"]
    grn = R["green"]
    pnk = R["pink"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    blu = R["blue"]
    nav = R["navy"]
    wht = R["white"]

    # Ground circular cast shadow
    cv.ground_shadow_ellipse(16.8, 44.5, 10.0, 2.5)

    # --- Heavy Municipal Cast-Iron Pedestal Base & Post (x=9..22, y=1..45) ---
    base_rows = [
        (44, 9, 22, [kur[0]] * 14),
        (43, 9, 22, [kur[2], kur[4], kur[5], kur[6], kur[5], kur[4], kur[3], kur[2], kur[2], kur[1], kur[1], kur[0], kur[0], kur[0]]),
        (42, 10, 21, [kur[3], kur[5], kur[6], kur[5], kur[4], kur[3], kur[2], kur[2], kur[1], kur[1], kur[0], kur[0]]),
        (41, 11, 20, [kur[1], kur[3], kur[4], kur[3], kur[2], kur[1], kur[1], kur[0], kur[0], kur[0]]),
        (40, 12, 19, [kur[3], kur[5], kur[6], kur[4], kur[3], kur[2], kur[1], kur[0]]),
    ]
    for y, x0, x1, cols in base_rows:
        for i, x in enumerate(range(x0, x1 + 1)):
            cv.set(x, y, cols[min(i, len(cols) - 1)])

    for y in range(4, 40):
        cv.set(14, y, kur[3])
        cv.set(15, y, kur[5])
        cv.set(16, y, kur[2])
        cv.set(17, y, kur[0])
    # Crisp metallic wrought-iron ring finial at apex (y=1..4)
    cv.set(15, 1, kur[6]); cv.set(16, 1, kur[4])
    cv.set(14, 2, kur[6]); cv.set(17, 2, kur[3])
    cv.set(14, 3, kur[4]); cv.set(17, 3, kur[1])
    cv.set(15, 4, kur[5]); cv.set(16, 4, kur[2])

    def stamp_bloom_cluster(cx: int, cy: int, hi: tuple[int, int, int, int], mid: tuple[int, int, int, int], dk: tuple[int, int, int, int], eye: tuple[int, int, int, int]) -> None:
        cv.set(cx - 1, cy, hi)
        cv.set(cx, cy - 1, hi)
        cv.set(cx - 1, cy - 1, hi)
        cv.set(cx + 1, cy, mid)
        cv.set(cx, cy + 1, mid)
        cv.set(cx + 1, cy + 1, dk)
        cv.set(cx, cy, eye)

    def build_tier_bowl_and_foliage(cy_bowl: int, rx: int, seed_base: int) -> None:
        for dy in range(0, 3):
            hw = rx - dy - 1
            for dx in range(-hw, hw + 1):
                t = (dx + hw) / max(2 * hw, 1)
                c = kur[4] if t < 0.30 else (kur[3] if t < 0.55 else (kur[1] if t < 0.82 else kur[0]))
                if dy == 2:
                    c = kur[0]
                cv.set(15 + dx, cy_bowl + dy, c)
        fol_t = [fol[0], fol[1], fol[2], grn[2], fol[4], fol[5]]
        cv.leaf_cluster(15 - rx // 2, cy_bowl - 2, rx // 2 + 2, 3, fol_t, seed=seed_base)
        cv.leaf_cluster(16 + rx // 2, cy_bowl - 2, rx // 2 + 2, 3, fol_t, seed=seed_base + 1)
        cv.leaf_cluster(15, cy_bowl - 3, rx // 2 + 2, 4, fol_t, seed=seed_base + 2)

    # --- Tier 1 (Bottom Wide Bowl, y=26..37) ---
    build_tier_bowl_and_foliage(35, 11, 910)
    for tx in (7, 12, 19, 24):
        cv.vline(tx, 35, 38, grn[3] if tx < 16 else grn[2])
        cv.set(tx - 1, 36, fol[5] if tx < 16 else fol[3])
        cv.set(tx + 1, 37, fol[1])
    # Grouped floral drifts on Tier 1: Left marigold gold/orange drift, Center crimson-magenta drift, Right marigold/rose drift
    t1_blooms = [
        (6, 31, yel[5], org[4], org[2], org[5]),
        (9, 33, org[5], org[4], org[2], yel[5]),
        (10, 29, org[5], org[3], org[2], yel[5]),
        (14, 31, pnk[5], pnk[4], pnk[2], yel[5]),
        (16, 34, red[5], red[3], red[1], yel[5]),
        (19, 32, pnk[5], pnk[3], pnk[1], wht[6]),
        (22, 30, yel[5], org[4], org[2], org[4]),
        (25, 32, org[5], org[3], org[1], yel[4]),
        (23, 34, pnk[4], pnk[3], pnk[1], yel[5]),
    ]
    for bx, by, hi, mid, dk, eye in t1_blooms:
        stamp_bloom_cluster(bx, by, hi, mid, dk, eye)

    for x in range(8, 24):
        if cv.get(x, 26)[3] > 0:
            cv.set(x, 26, fol[0])

    # --- Tier 2 (Middle Bowl, y=15..25) ---
    build_tier_bowl_and_foliage(23, 9, 920)
    for vx in (9, 15, 21):
        cv.set(vx, 23, fol[6]); cv.set(vx + 1, 24, fol[5]); cv.set(vx, 25, fol[5]); cv.set(vx + 1, 26, fol[3])
    t2_blooms = [
        (8, 20, wht[6], wht[4], wht[2], yel[5]),
        (11, 18, wht[6], wht[5], wht[2], yel[5]),
        (13, 21, pnk[5], pnk[4], pnk[2], wht[6]),
        (16, 17, pnk[5], pnk[4], pnk[2], yel[5]),
        (19, 19, blu[5], nav[4], nav[2], wht[6]),
        (22, 20, nav[5], nav[3], nav[1], yel[5]),
    ]
    for bx, by, hi, mid, dk, eye in t2_blooms:
        stamp_bloom_cluster(bx, by, hi, mid, dk, eye)

    for x in range(10, 22):
        if cv.get(x, 15)[3] > 0:
            cv.set(x, 15, fol[0])

    # --- Tier 3 (Top Crown Bowl, y=5..14) ---
    build_tier_bowl_and_foliage(12, 7, 930)
    for vx in (11, 19):
        cv.set(vx, 12, fol[5]); cv.set(vx, 13, fol[4]); cv.set(vx + 1, 14, fol[2])
    t3_blooms = [
        (10, 9, yel[5], yel[4], org[3], org[4]),
        (13, 7, red[5], red[4], red[2], yel[5]),
        (16, 10, red[5], red[3], red[1], yel[5]),
        (18, 7, pnk[5], pnk[4], pnk[2], wht[6]),
        (20, 9, org[5], org[4], org[2], yel[5]),
    ]
    for bx, by, hi, mid, dk, eye in t3_blooms:
        stamp_bloom_cluster(bx, by, hi, mid, dk, eye)

    return cv.save("mo2k-c20-flower-tower-st")


# ==============================================================================
# 10. mo2k-c20-moss-rock-zen (3x2 = 48x32, Form-Class C)
# Refined contemporary courtyard zen landscaping cluster of mossy granite
# boulders, white pebbles, dwarf fern, and small stone lantern.
# ==============================================================================
def gen_moss_rock_zen() -> Path:
    cv = Canvas(48, 32)
    cwh = R["coolwhite"]
    wht = R["white"]
    con = R["concrete"]
    stn = R["stone"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    mos = R["moss"]
    fol = R["foliage"]

    # Ground shadow
    cv.ground_shadow_ellipse(24.5, 27.5, 21.0, 3.2)

    # --- Raked White Pebble Karesansui Bed & Charcoal Slate Edging (x=3..44, y=16..29) ---
    for y in range(16, 29):
        for x in range(3, 45):
            nx = (x - 23.5) / 20.5
            ny = (y - 22.5) / 6.2
            wobble = 0.06 * math.sin(x * 0.25)
            d = nx * nx + (ny + wobble) ** 2
            if d > 1.04:
                continue
            if d > 0.80:
                seg = (x // 4 + y) % 3
                if y < 21:
                    c = ibu[4] if seg == 0 else ibu[3]
                elif y >= 27:
                    c = kur[0] if d > 0.93 else ibu[2]
                else:
                    c = ibu[3] if x < 24 else ibu[1]
                cv.set(x, y, c)
            else:
                d_boulder = math.hypot((x - 14.0) * 0.7, (y - 20.5) * 1.4)
                d_lantern = math.hypot((x - 35.5) * 0.8, (y - 22.0) * 1.5)
                ring = int(min(d_boulder, d_lantern) * 1.6) % 3
                if ring == 0:
                    c = wht[5] if (x + y) % 3 != 0 else cwh[5]
                elif ring == 1:
                    c = cwh[4]
                else:
                    c = cwh[3] if (x + y) % 2 == 0 else cwh[2]
                cv.set(x, y, c)

    for sx in range(9, 39, 5):
        if cv.get(sx, 27)[3] > 0:
            cv.set(sx, 27, ibu[4])
            cv.set(sx + 1, 27, ibu[3])

    # --- Dwarf Fern Cluster (x=18..28, y=9..19) ---
    fern_fronds = [
        (22, 18, 17, 11, fol[5]),
        (22, 18, 20, 9, fol[6]),
        (23, 18, 23, 8, fol[5]),
        (23, 18, 26, 10, fol[4]),
        (24, 18, 28, 13, fol[3]),
        (21, 18, 17, 14, fol[4]),
    ]
    for x0, y0, x1, y1, col in fern_fronds:
        cv.line(x0, y0, x1, y1, col)
        steps = max(abs(x1 - x0), abs(y1 - y0))
        for s in range(1, steps, 2):
            px = x0 + (x1 - x0) * s // steps
            py = y0 + (y1 - y0) * s // steps
            cv.set(px - 1, py, fol[5] if px <= 23 else fol[3])
            cv.set(px + 1, py + 1, fol[2])
    cv.rect(21, 17, 24, 19, fol[1])

    # --- Hero Mossy Granite Boulder (natural stepped craggy silhouette & diagonal ridge!) ---
    boulder_spans = {
        7: (11, 15),
        8: (10, 16),
        9: (9, 17),
        10: (8, 18),
        11: (8, 19),
        12: (7, 19),
        13: (7, 20),
        14: (6, 20),
        15: (6, 21),
        16: (6, 21),
        17: (5, 21),
        18: (5, 21),
        19: (5, 21),
        20: (6, 20),
        21: (6, 20),
        22: (7, 20),
        23: (8, 19),
    }
    for y, (bx0, bx1) in boulder_spans.items():
        # Diagonal natural granite ridge line shifts naturally with y
        ridge_x = 13 + (y - 10) // 4
        for x in range(bx0, bx1 + 1):
            if y == 23:
                c = stn[0]
            elif x == bx0:
                c = stn[2] if y < 18 else stn[1]
            elif x == bx1:
                c = stn[0] if y >= 15 else stn[1]
            elif x == ridge_x and 11 <= y <= 21:
                c = stn[2]  # Stepped diagonal fracture crease
            elif x < ridge_x:
                if y < 13:
                    c = stn[6] if (x + y) % 4 != 0 else stn[5]
                elif y < 19:
                    c = stn[5] if (x * 3 + y) % 5 != 0 else stn[4]
                else:
                    c = stn[3]
            else:
                if y < 15:
                    c = stn[4] if x < ridge_x + 3 else stn[3]
                else:
                    c = stn[2] if x < bx1 - 1 else stn[1]
            cv.set(x, y, c)

    # Velvety cushion moss draped over upper-left boulder ridge & crevices
    moss_tones = [mos[0], mos[1], mos[2], mos[3], mos[4], mos[5]]
    cv.leaf_cluster(12, 10, 4, 3, moss_tones, seed=1001)
    cv.leaf_cluster(9, 13, 3, 2, moss_tones, seed=1002)
    cv.leaf_cluster(15, 13, 2, 2, [mos[0], mos[1], mos[2], mos[3], mos[4], mos[4]], seed=1003)
    cv.hline(8, 20, 24, cwh[1])

    # Companion mossy rocks
    for y in range(16, 25):
        for x in range(20, 29):
            dx = (x - 24.0) / 4.2
            dy = (y - 20.5) / 3.8
            if dx * dx + dy * dy <= 1.0:
                if y >= 23:
                    c = stn[0]
                elif x < 24 and y < 20:
                    c = stn[5]
                elif x < 25:
                    c = stn[4]
                else:
                    c = stn[2] if x < 27 else stn[1]
                cv.set(x, y, c)
    cv.leaf_cluster(23, 17, 3, 2, moss_tones, seed=1004)
    cv.hline(21, 28, 24, cwh[1])

    for y in range(22, 26):
        for x in range(14, 20):
            if (x in (14, 19)) and y == 22:
                continue
            c = stn[5] if (x < 17 and y < 24) else (stn[3] if x < 18 else stn[1])
            if y == 25:
                c = stn[0]
            cv.set(x, y, c)
    cv.hline(15, 17, 22, mos[4])
    cv.set(16, 21, mos[5]); cv.set(17, 21, mos[3])

    # --- Small Courtyard Yukimi Stone Lantern (석등, x=29..42, y=3..24) ---
    cv.vline(32, 19, 23, con[4]); cv.vline(33, 19, 23, con[2])
    cv.vline(38, 19, 23, con[3]); cv.vline(39, 19, 23, con[1])
    cv.set(32, 24, con[0]); cv.set(33, 24, con[0])
    cv.set(38, 24, con[0]); cv.set(39, 24, con[0])
    cv.hline(34, 37, 23, cwh[1])
    cv.hline(33, 41, 24, cwh[1])

    cv.hline(31, 37, 17, con[5]); cv.hline(38, 40, 17, con[4])
    cv.hline(31, 36, 18, con[3]); cv.hline(37, 40, 18, con[1])

    cv.rect(32, 12, 39, 16, con[3])
    cv.vline(32, 12, 16, con[4])
    cv.vline(39, 12, 16, con[1])
    cv.hline(32, 39, 12, con[1])
    cv.rect(34, 13, 37, 15, R["yellow"][4])
    cv.set(35, 13, R["yellow"][5]); cv.set(35, 14, R["yellow"][5])
    cv.set(36, 14, R["yellow"][4]); cv.set(37, 15, R["orange"][3])
    cv.vline(36, 13, 15, con[2])

    cv.set(35, 3, con[6]); cv.set(36, 3, con[4])
    cv.set(35, 4, con[5]); cv.set(36, 4, con[2])
    roof_rows = [
        (5, 34, 37),
        (6, 32, 39),
        (7, 31, 40),
        (8, 30, 41),
        (9, 29, 42),
        (10, 29, 42),
        (11, 30, 41),
    ]
    for ry, rx0, rx1 in roof_rows:
        for rx in range(rx0, rx1 + 1):
            if ry == 11:
                c = con[1] if rx >= 35 else con[2]
            elif rx == rx0 and ry in (9, 10):
                c = con[6]
            elif rx == rx1 and ry in (9, 10):
                c = con[1]
            elif rx < 35:
                c = con[6] if ry <= 8 else con[5]
            elif rx == 35:
                c = con[5] if ry <= 8 else con[4]
            elif rx < 39:
                c = con[3]
            else:
                c = con[2] if ry < 10 else con[1]
            cv.set(rx, ry, c)
    cv.set(31, 8, mos[4]); cv.set(32, 8, mos[5]); cv.set(31, 9, mos[3]); cv.set(32, 9, mos[2])

    return cv.save("mo2k-c20-moss-rock-zen")


# ==============================================================================
# Build 4x Labeled QA Contact Sheet (preview_4x.png)
# ==============================================================================
SPRITE_META = [
    ("mo2k-c20-hedge-boxwood-3", "3x2 (48x32) | Class A", gen_hedge_boxwood_3),
    ("mo2k-c20-flowerbed-tulip", "3x2 (48x32) | Class A", gen_flowerbed_tulip),
    ("mo2k-c20-planter-olive-m", "2x3 (32x48) | Class C", gen_planter_olive_m),
    ("mo2k-c20-planter-bamboo", "3x3 (48x48) | Class C", gen_planter_bamboo),
    ("mo2k-c20-rooftop-garden-b", "3x2 (48x32) | Class A", gen_rooftop_garden_b),
    ("mo2k-c20-vertical-green-w", "3x3 (48x48) | Class B", gen_vertical_green_w),
    ("mo2k-c20-hydrangea-bush", "2x2 (32x32) | Class C", gen_hydrangea_bush),
    ("mo2k-c20-pampas-grass-pl", "3x2 (48x32) | Class C", gen_pampas_grass_pl),
    ("mo2k-c20-flower-tower-st", "2x3 (32x48) | Class C", gen_flower_tower_st),
    ("mo2k-c20-moss-rock-zen", "3x2 (48x32) | Class C", gen_moss_rock_zen),
]


def build_preview_4x(paths: list[tuple[str, str, Path]]) -> Path:
    cols = 5
    rows = 2
    cell_w = 244
    cell_h = 264
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (34, 36, 46, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c20_urban_nature_life / c20_b02 (4x Nearest-Neighbor QA Sheet | fable-city.json)",
        fill=(235, 238, 245, 255),
        font=font,
    )

    for idx, (name, sub, p) in enumerate(paths):
        r = idx // cols
        c = idx % cols
        cx0 = pad + c * cell_w
        cy0 = header_h + pad + r * cell_h

        draw.rectangle([cx0 + 4, cy0 + 4, cx0 + cell_w - 6, cy0 + cell_h - 6], fill=(46, 49, 62, 255), outline=(76, 82, 102, 255))

        sp = Image.open(p).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), resample=Image.Resampling.NEAREST)

        bx0 = cx0 + (cell_w - sw * 4) // 2
        by0 = cy0 + 18 + (192 - sh * 4) // 2
        for ty in range(0, sh * 4, 16):
            for tx in range(0, sw * 4, 16):
                chk = (58, 62, 76, 255) if ((tx // 16 + ty // 16) % 2 == 0) else (50, 54, 68, 255)
                draw.rectangle([bx0 + tx, by0 + ty, bx0 + min(tx + 16, sw * 4) - 1, by0 + min(ty + 16, sh * 4) - 1], fill=chk)
        draw.rectangle([bx0 - 1, by0 - 1, bx0 + sw * 4, by0 + sh * 4], outline=(98, 106, 130, 255))

        sheet.alpha_composite(sp4, (bx0, by0))

        short_name = name.replace("mo2k-c20-", "")
        draw.text((cx0 + 12, cy0 + cell_h - 42), f"{idx + 1}. {short_name}", fill=(240, 242, 248, 255), font=font)
        draw.text((cx0 + 12, cy0 + cell_h - 26), sub, fill=(168, 180, 204, 255), font=font)

    sheet.save(PREVIEW_4X_PATH)
    return PREVIEW_4X_PATH


def main() -> None:
    generated: list[tuple[str, str, Path]] = []
    for name, sub, fn in SPRITE_META:
        out = fn()
        generated.append((name, sub, out))
        print(f"Generated: {out.relative_to(ROOT_DIR)} ({out.stat().st_size} bytes)")
    sheet_path = build_preview_4x(generated)
    print(f"Generated 4x QA sheet: {sheet_path.relative_to(ROOT_DIR)}")


if __name__ == "__main__":
    main()
