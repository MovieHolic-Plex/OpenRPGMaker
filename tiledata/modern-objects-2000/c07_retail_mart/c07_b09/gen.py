#!/usr/bin/env python3
"""
Blank-slate 1-Pass generator for Modern Objects 2000 — Batch c07_b09
(꽃집·반려동물숍·생활잡화·다이소 10종)
Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Perspective: Form-Class A/C Physical-Depth 3/4 Top-Down Orthographic
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black found in palette: {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


P, ALLOWED_RGB = load_palette()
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
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = c

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h, y1 + 1)):
                self.px[x, y] = c

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        outline: tuple[int, int, int, int],
    ) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)

    def ground_shadow(self, x0: int, y0: int, x1: int, y1: int) -> None:
        """Opaque warm-dark ground contact shadow biased right/bottom."""
        sh_outer = P["pavement"][1]
        sh_core = P["pavement"][0]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x == x0 and y == y0) or (x == x1 and y == y0) or (x == x0 and y == y1):
                    continue
                c = sh_outer if (x == x0 or x == x1 or y == y1) else sh_core
                self.set(x, y, c)


def draw_flower_cluster(
    cv: Canvas,
    cx: int,
    cy: int,
    petal_ramp: str,
    center_col: tuple[int, int, int, int] | None = None,
    style: str = "rose",
) -> None:
    """Draws organic multi-shaded flower & leaf cluster around (cx, cy)."""
    fol = P["foliage"]
    pr = P[petal_ramp]
    # Base dark foliage pocket
    leaf_pts = [
        (-3, 0, fol[2]), (-2, -1, fol[3]), (2, -1, fol[2]), (3, 0, fol[1]),
        (-3, 1, fol[1]), (-2, 2, fol[3]), (0, 2, fol[2]), (2, 2, fol[1]),
        (-1, -2, fol[4]), (1, -2, fol[3]), (-4, 1, fol[3]), (4, 1, fol[2]),
    ]
    for dx, dy, col in leaf_pts:
        cv.set(cx + dx, cy + dy, col)

    if style == "rose":
        # 3 clustered rose buds with top-left warm light
        buds = [(-2, -1), (2, -1), (0, 1), (-1, -3), (1, -2)]
        for i, (bx, by) in enumerate(buds):
            x, y = cx + bx, cy + by
            cv.set(x, y, pr[3])
            cv.set(x - 1, y, pr[4])
            cv.set(x, y - 1, pr[5 if len(pr) > 5 else 4])
            cv.set(x + 1, y, pr[2])
            cv.set(x, y + 1, pr[1])
            if i % 2 == 0:
                cv.set(x - 1, y - 1, fol[5] if i == 4 else pr[4])
    elif style == "sunflower":
        # Two sunny blooms with dark seed centers
        for bx, by in [(-2, -1), (2, 0), (0, -3)]:
            x, y = cx + bx, cy + by
            for dx, dy, idx in [
                (-1, -1, 5), (0, -1, 5), (1, -1, 4),
                (-1, 0, 4), (1, 0, 3),
                (-1, 1, 3), (0, 1, 2), (1, 1, 2),
            ]:
                cv.set(x + dx, y + dy, pr[idx])
            cv.set(x, y, center_col or P["wood"][1])
    elif style == "tulip":
        # Upright cup-shaped tulip buds
        for bx, by in [(-2, -2), (0, -3), (2, -1), (-1, 0), (1, 1)]:
            x, y = cx + bx, cy + by
            cv.set(x, y - 1, pr[5 if len(pr) > 5 else 4])
            cv.set(x - 1, y, pr[4])
            cv.set(x, y, pr[3])
            cv.set(x + 1, y, pr[2])
            cv.set(x, y + 1, fol[4])
    elif style == "hydrangea":
        # Cloud-like pom-pom cluster of tiny florets
        pts = [
            (-2, -3, 5), (-1, -3, 5), (0, -3, 4), (1, -3, 4),
            (-3, -2, 5), (-2, -2, 4), (-1, -2, 5), (0, -2, 3), (1, -2, 4), (2, -2, 3),
            (-3, -1, 4), (-2, -1, 5), (-1, -1, 3), (0, -1, 4), (1, -1, 2), (2, -1, 3),
            (-2, 0, 3), (-1, 0, 4), (0, 0, 2), (1, 0, 3), (2, 0, 2),
        ]
        for dx, dy, idx in pts:
            cv.set(cx + dx, cy + dy, pr[min(idx, len(pr) - 1)])
        cv.set(cx - 1, cy - 2, P["white"][6])
        cv.set(cx + 1, cy - 3, P["coolwhite"][5])


def draw_zinc_bucket(cv: Canvas, cx: int, top_y: int, h: int = 7) -> None:
    """Cylindrical galvanized zinc bucket with 3/4 rim and specular highlight."""
    st = P["steel"]
    # Body (width 7: cx-3..cx+3)
    for dy in range(1, h):
        y = top_y + dy
        w_half = 3 if dy < h - 1 else 2
        for dx in range(-w_half, w_half + 1):
            if dx == -w_half:
                c = st[2]
            elif dx == -w_half + 1:
                c = st[5]
            elif dx == 0:
                c = st[4]
            elif dx == w_half - 1:
                c = st[3]
            else:
                c = st[1]
            cv.set(cx + dx, y, c)
    # Middle rib band
    mid_y = top_y + h // 2
    cv.set(cx - 2, mid_y, st[6])
    cv.set(cx - 1, mid_y, st[5])
    cv.set(cx, mid_y, st[3])
    cv.set(cx + 1, mid_y, st[2])
    # Top elliptical rim
    for dx, c in [(-3, st[2]), (-2, st[5]), (-1, st[6]), (0, st[5]), (1, st[4]), (2, st[3]), (3, st[1])]:
        cv.set(cx + dx, top_y, c)
    # Bottom dark base contour
    for dx in range(-2, 3):
        cv.set(cx + dx, top_y + h, st[1])


# ==============================================================================
# 1. mo2k-c07-florist-tier-stand (3x2 = 48x32, Class C)
# ==============================================================================
def gen_florist_tier_stand() -> Image.Image:
    cv = Canvas(48, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]

    # Ground shadow (open-frame stepped stand)
    cv.ground_shadow(3, 28, 46, 31)

    # Back vertical support legs (recessed & darker for Class C 3/4 depth)
    for lx in (5, 23, 41):
        cv.rect(lx, 10, lx + 1, 27, dw[2])
        cv.vline(lx, 10, 27, dw[3])

    # Cross-brace under stand
    cv.hline(6, 41, 24, dw[2])
    cv.hline(6, 41, 18, dw[1])

    # Helper to draw a wooden step shelf (3px 3/4 plank top + 1px front lip + 1px underside)
    def draw_step_plank(x0: int, x1: int, y_top: int, shade_shift: int = 0) -> None:
        cv.hline(x0, x1, y_top, wd[1])
        cv.rect(x0 + 1, y_top + 1, x1 - 1, y_top + 2, cd[min(4 + shade_shift, 6)])
        cv.hline(x0 + 1, x1 - 1, y_top + 1, cd[min(5 + shade_shift, 6)])
        # Plank vertical joints
        for jx in range(x0 + 8, x1 - 2, 9):
            cv.vline(jx, y_top + 1, y_top + 2, cd[2 + shade_shift])
        # Front edge highlight + front fascia
        cv.hline(x0 + 1, x1 - 1, y_top + 3, cd[6])
        cv.hline(x0, x1, y_top + 4, wd[2])
        cv.vline(x0, y_top + 1, y_top + 4, wd[1])
        cv.vline(x1, y_top + 1, y_top + 4, wd[1])

    # Tier 3 (Back/highest tier: y=8..12)
    draw_step_plank(3, 44, 8, 0)
    for bx, p_ramp, st_kind in [
        (9, "red", "rose"),
        (19, "yellow", "sunflower"),
        (29, "blue", "hydrangea"),
        (38, "pink", "tulip"),
    ]:
        draw_zinc_bucket(cv, bx, 5, h=5)
        draw_flower_cluster(cv, bx, 4, p_ramp, style=st_kind)

    # Tier 2 (Middle tier: y=14..18 — organically staggered horizontally)
    draw_step_plank(3, 44, 14, 0)
    for bx, p_ramp, st_kind in [
        (7, "pink", "hydrangea"),
        (16, "cream", "tulip"),
        (25, "orange", "rose"),
        (35, "red", "rose"),
    ]:
        draw_zinc_bucket(cv, bx, 11, h=5)
        draw_flower_cluster(cv, bx, 10, p_ramp, style=st_kind)
    # Trailing green eucalyptus foliage on right of middle tier
    for ex, ey, ec in [(41, 10, P["foliage"][4]), (42, 11, P["foliage"][5]), (41, 12, P["foliage"][2]), (43, 12, P["foliage"][3])]:
        cv.set(ex, ey, ec)

    # Tier 1 (Front/lowest tier: y=20..24)
    draw_step_plank(2, 45, 20, 1)
    # Front leg posts descending cleanly to y=30 (brighter than back legs)
    for lx in (3, 23, 43):
        cv.rect(lx, 25, lx + 1, 30, wd[3])
        cv.vline(lx, 25, 30, cd[4])
        cv.vline(lx + 1, 25, 30, wd[1])
        cv.hline(lx, lx + 1, 30, dw[1])

    # Front row buckets + small terracotta pot & brass watering can
    for bx, p_ramp, st_kind in [
        (8, "yellow", "sunflower"),
        (17, "red", "tulip"),
        (27, "blue", "hydrangea"),
        (36, "pink", "rose"),
    ]:
        draw_zinc_bucket(cv, bx, 17, h=6)
        draw_flower_cluster(cv, bx, 16, p_ramp, style=st_kind)

    # Small green metal watering can on right end of front step (x=41..45, y=18..23)
    gr = P["teal"]
    cv.rect(41, 19, 44, 22, gr[3])
    cv.vline(41, 19, 22, gr[4])
    cv.vline(44, 19, 22, gr[1])
    cv.hline(41, 44, 18, gr[5])
    cv.set(40, 20, gr[4])  # spout
    cv.set(39, 19, P["yellow"][4])  # brass rose head
    cv.set(45, 20, gr[2])  # handle

    # Tiny blackboard price clips on front tier rail
    for tx in (11, 20, 30):
        cv.rect(tx, 23, tx + 3, 25, P["kuro"][1])
        cv.set(tx + 1, 24, P["cream"][5])
        cv.set(tx + 2, 24, P["yellow"][4])

    return cv.img


# ==============================================================================
# 2. mo2k-c07-florist-cooler-cab (2x3 = 32x48, Class A)
# ==============================================================================
def gen_florist_cooler_cab() -> Image.Image:
    cv = Canvas(32, 48)
    md = P["midori"]
    st = P["steel"]
    gl = P["glass"]
    kr = P["kuro"]

    # Ground shadow
    cv.ground_shadow(3, 45, 30, 47)

    # Strict vertical outer cabinet silhouette (x=2..29, y=2..45)
    cv.box(2, 2, 29, 45, md[2], md[0])

    # Class A Top Deck (6px deep: y=2..7)
    cv.rect(3, 3, 28, 7, md[3])
    cv.hline(3, 28, 3, md[4])
    cv.vline(3, 3, 7, md[4])
    # Top stainless condenser grille inset on roof deck
    cv.box(7, 4, 24, 6, st[3], st[1])
    for gx in range(9, 24, 3):
        cv.vline(gx, 5, 5, st[1])
        cv.vline(gx + 1, 5, 5, st[5])

    # 1px crisp front edge highlight (y=8) + 2px fascia/eave (y=9..10)
    cv.hline(3, 28, 8, md[6])
    cv.rect(3, 9, 28, 10, md[1])
    # Tiny glowing temperature badge & floral shop emblem on fascia
    cv.rect(5, 9, 10, 10, kr[1])
    cv.set(6, 9, P["teal"][5])
    cv.set(8, 9, P["teal"][4])
    cv.set(15, 9, P["pink"][4])
    cv.set(16, 9, P["cream"][5])
    cv.set(17, 9, P["pink"][4])

    # Double Glass Doors frame (y=11..40): Left door x=3..15, Right door x=16..28
    for dx0, dx1 in [(3, 15), (16, 28)]:
        cv.box(dx0, 11, dx1, 40, gl[2], st[2])
        cv.hline(dx0 + 1, dx1 - 1, 11, st[5])
        cv.vline(dx0, 11, 40, st[4])
        # Illuminated chilled interior backdrop
        cv.rect(dx0 + 1, 12, dx1 - 1, 39, gl[4])
        # Top warm-white LED strip glow inside door
        cv.hline(dx0 + 1, dx1 - 1, 12, P["coolwhite"][5])
        cv.hline(dx0 + 1, dx1 - 1, 13, gl[5])

    # Interior glass shelves (y=24, y=38)
    for sy in (24, 38):
        cv.hline(4, 14, sy, gl[6])
        cv.hline(17, 27, sy, gl[6])
        cv.hline(4, 14, sy + 1, gl[2])
        cv.hline(17, 27, sy + 1, gl[2])

    # --- Upper Shelf Contents (y=14..23): White & Pink Orchids + Wrapped Roses ---
    # Left top: Tall white Phalaenopsis orchid pot
    cv.rect(5, 20, 8, 23, P["brick"][4])
    cv.vline(5, 20, 23, P["brick"][5])
    cv.hline(5, 8, 20, P["brick"][6])
    for lx, ly in [(4, 19), (5, 19), (8, 19), (9, 19)]:
        cv.set(lx, ly, P["foliage"][3])
    cv.vline(6, 15, 19, P["foliage"][2])
    for ox, oy in [(5, 15), (7, 14), (8, 15), (9, 16), (6, 16)]:
        cv.set(ox, oy, P["white"][6])
    cv.set(7, 15, P["pink"][4])

    # Left top right-side: Blush rose bouquet in craft cone
    cv.rect(10, 19, 13, 23, P["cream"][4])
    cv.vline(10, 19, 23, P["cream"][5])
    cv.set(11, 21, P["red"][3])
    for rx, ry, rc in [
        (10, 17, P["foliage"][3]), (13, 17, P["foliage"][2]), (10, 18, P["foliage"][2]),
        (11, 16, P["red"][4]), (12, 15, P["red"][5]), (13, 16, P["red"][3]),
        (10, 16, P["pink"][5]), (11, 18, P["pink"][4]), (12, 17, P["red"][2]), (13, 18, P["pink"][3]),
    ]:
        cv.set(rx, ry, rc)

    # Right top: Pink orchid + pastel hydrangea wrap
    cv.rect(18, 20, 21, 23, P["white"][5])
    cv.vline(18, 20, 23, P["white"][6])
    cv.vline(21, 20, 23, P["white"][2])
    cv.vline(19, 15, 19, P["foliage"][3])
    cv.set(18, 19, P["foliage"][2])
    cv.set(21, 19, P["foliage"][3])
    for ox, oy in [(18, 15), (20, 14), (21, 15), (20, 16), (18, 17)]:
        cv.set(ox, oy, P["pink"][4])
    cv.set(19, 14, P["pink"][5])

    cv.rect(23, 19, 26, 23, P["kinari"][4])
    cv.set(24, 21, P["blue"][3])
    for hx, hy, hc in [
        (23, 16, P["blue"][4]), (24, 15, P["blue"][5]), (25, 16, P["blue"][3]),
        (26, 17, P["blue"][4]), (23, 18, P["foliage"][2]), (24, 17, P["foliage"][3]),
        (25, 18, P["foliage"][4]), (26, 16, P["white"][6]),
    ]:
        cv.set(hx, hy, hc)

    # --- Lower Shelf Contents (y=26..37): Clear glass vases with colorful wrapped bouquets ---
    bouquets = [
        (6, "yellow", P["cream"][4]),
        (12, "pink", P["pink"][5]),
        (19, "red", P["cream"][5]),
        (25, "orange", P["kinari"][4]),
    ]
    for bx, ramp_name, wrap_col in bouquets:
        # Clear water vase
        cv.rect(bx - 1, 34, bx + 1, 37, gl[3])
        cv.vline(bx - 1, 34, 37, gl[6])
        cv.set(bx, 35, P["foliage"][3])
        cv.set(bx, 36, P["foliage"][2])
        # Paper cone wrap collar
        cv.rect(bx - 2, 31, bx + 1, 33, wrap_col)
        cv.set(bx - 1, 33, P["red"][3])  # ribbon tie
        # Flower head cluster
        pr = P[ramp_name]
        cv.set(bx - 2, 30, P["foliage"][4])
        cv.set(bx + 1, 30, P["foliage"][2])
        cv.set(bx - 1, 29, pr[4])
        cv.set(bx, 28, pr[5])
        cv.set(bx + 1, 29, pr[3])
        cv.set(bx - 1, 28, pr[5])
        cv.set(bx, 30, pr[2])

    # Subtle diagonal 1px glass specular glints (clean, non-intrusive)
    for gx, gy in [(5, 14), (6, 13), (18, 26), (19, 25), (20, 24)]:
        cv.set(gx, gy, P["white"][6])

    # Center stainless door handles
    cv.vline(14, 22, 29, st[5])
    cv.vline(17, 22, 29, st[5])
    cv.set(14, 22, st[6])
    cv.set(17, 22, st[6])

    # Bottom compressor louver base (y=41..45)
    cv.rect(3, 41, 28, 44, kr[2])
    for ly in (42, 44):
        cv.hline(5, 26, ly, kr[0])
    cv.hline(5, 26, 41, st[3])
    # Leveling feet
    cv.rect(4, 45, 7, 46, kr[1])
    cv.rect(24, 45, 27, 46, kr[1])

    return cv.img


# ==============================================================================
# 3. mo2k-c07-florist-wrap-table (3x2 = 48x32, Class A)
# ==============================================================================
def gen_florist_wrap_table() -> Image.Image:
    cv = Canvas(48, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    st = P["steel"]

    # Ground shadow
    cv.ground_shadow(3, 28, 46, 31)

    # Recessed back legs + lower storage shelf (y=17..28)
    for lx in (5, 41):
        cv.rect(lx, 17, lx + 1, 27, dw[2])

    # Lower slatted shelf at y=22..25
    cv.box(4, 22, 43, 25, wd[2], dw[1])
    cv.hline(5, 42, 22, cd[3])
    # Spare kraft rolls, floral oasis bricks, and stem bucket under table
    cv.rect(7, 20, 15, 23, P["cream"][3])
    cv.hline(7, 15, 20, P["cream"][5])
    cv.rect(8, 22, 16, 24, P["cha"][4])
    # Green floral foam bricks
    cv.box(19, 20, 24, 24, P["midori"][4], P["midori"][1])
    cv.hline(20, 23, 20, P["midori"][5])
    cv.box(25, 21, 29, 24, P["midori"][3], P["midori"][1])
    # Galvanized bucket with extra greenery under right side
    draw_zinc_bucket(cv, 35, 19, h=5)
    for fx, fy, fc in [(33, 18, P["foliage"][3]), (35, 18, P["foliage"][5]), (37, 18, P["foliage"][2])]:
        cv.set(fx, fy, fc)

    # Front sturdy oak legs (x=3..5, x=42..44, y=17..29)
    for lx in (3, 42):
        cv.rect(lx, 17, lx + 2, 29, wd[3])
        cv.vline(lx, 17, 29, cd[4])
        cv.vline(lx + 2, 17, 29, wd[1])
        cv.hline(lx, lx + 2, 29, dw[0])

    # Class A Tabletop (9px deep top plane: y=5..13 + 1px front highlight y=14 + 2px apron y=15..16)
    cv.box(2, 5, 45, 16, cd[4], wd[0])
    cv.rect(3, 6, 44, 13, cd[4])
    # Subtle horizontal wood plank grain lines
    cv.hline(3, 44, 6, cd[5])
    cv.hline(3, 44, 9, cd[3])
    cv.hline(3, 44, 12, cd[3])
    for gx, gy in [(10, 7), (26, 8), (34, 11), (15, 11)]:
        cv.set(gx, gy, cd[5])

    # Crisp 1px front bevel highlight (y=14) & front apron with small tool drawer (y=15..16)
    cv.hline(3, 44, 14, cd[6])
    cv.rect(3, 15, 44, 16, wd[2])
    cv.hline(3, 44, 16, wd[1])
    # Apron drawer pulls
    cv.hline(14, 16, 15, P["yellow"][4])
    cv.hline(31, 33, 15, P["yellow"][4])

    # --- Tabletop Props ---
    # 1. Left: Mounted Kraft Paper Roll Dispenser (x=4..10, y=4..12) + unrolled craft wrap sheet
    cv.rect(4, 5, 5, 12, st[2])
    cv.rect(5, 4, 9, 12, P["cha"][5])
    cv.vline(6, 4, 12, P["cream"][5])
    cv.vline(9, 4, 12, P["cha"][3])
    # Unrolled kraft wrap sheet angled on table (x=10..27, y=6..13)
    cv.rect(10, 7, 26, 12, P["cream"][4])
    cv.hline(10, 25, 7, P["cream"][6])
    cv.vline(26, 8, 12, P["cream"][2])

    # 2. Center: Lush Half-Tied Bouquet resting on the kraft paper!
    # Green stems gathered toward bottom-left (x=11..16, y=9..12)
    for sx, sy, sc in [
        (11, 11, P["foliage"][2]), (12, 11, P["foliage"][3]), (13, 11, P["foliage"][4]),
        (14, 10, P["foliage"][2]), (12, 12, P["foliage"][1]), (13, 12, P["foliage"][2]),
        (15, 11, P["foliage"][3]),
    ]:
        cv.set(sx, sy, sc)
    # Wrapping paper cone fold over bouquet waist + trailing red ribbon tails
    cv.rect(14, 8, 19, 11, P["kinari"][5])
    cv.hline(14, 18, 11, P["kinari"][2])
    cv.set(16, 9, P["red"][4])
    cv.set(16, 10, P["red"][5])
    cv.set(16, 11, P["red"][3])
    cv.set(15, 12, P["red"][4])
    cv.set(17, 12, P["red"][3])
    cv.set(17, 13, P["red"][4])
    # Bursting floral crown framed by dark green foliage leaves (x=18..26, y=4..11)
    bloom_pixels = [
        (18, 6, P["foliage"][2]), (19, 5, P["foliage"][3]), (20, 4, P["foliage"][4]),
        (24, 5, P["foliage"][2]), (25, 7, P["foliage"][1]), (25, 9, P["foliage"][2]),
        (22, 10, P["foliage"][2]), (24, 10, P["foliage"][3]), (19, 10, P["foliage"][2]),
        (20, 6, P["red"][5]), (21, 6, P["red"][3]), (20, 7, P["red"][4]), (19, 7, P["red"][2]),
        (22, 6, P["yellow"][5]), (23, 6, P["yellow"][4]), (22, 5, P["yellow"][3]),
        (23, 8, P["pink"][5]), (24, 8, P["pink"][4]), (23, 9, P["pink"][3]),
        (21, 8, P["white"][6]), (21, 9, P["red"][4]), (19, 8, P["pink"][4]), (24, 6, P["red"][4]),
    ]
    for bx, by, bc in bloom_pixels:
        cv.set(bx, by, bc)

    # 3. Right-Center: Gleaming Floral Shears / Scissors on tabletop (x=28..33, y=8..12)
    cv.set(28, 9, st[6])
    cv.set(29, 9, st[5])
    cv.set(28, 11, st[5])
    cv.set(29, 10, st[2])  # pivot screw
    cv.set(30, 10, st[4])
    cv.rect(31, 8, 32, 9, P["orange"][4])
    cv.set(31, 8, P["orange"][5])
    cv.rect(31, 11, 32, 12, P["orange"][3])
    cv.set(32, 11, P["orange"][4])

    # 4. Right: Standing Wooden Ribbon Spool Stand (3 colorful satin spools, x=35..43, y=2..12)
    cv.rect(35, 9, 43, 11, wd[2])
    cv.vline(35, 3, 11, wd[1])
    cv.vline(43, 3, 11, wd[1])
    # 3 ribbon spools on dowel bar (pink, crimson, mint-teal)
    for sx, r_name in [(36, "pink"), (39, "red"), (41, "teal")]:
        rr = P[r_name]
        cv.rect(sx, 3, sx + 1, 8, rr[4])
        cv.vline(sx, 3, 8, rr[5])
        cv.hline(sx, sx + 1, 3, P["cream"][5])
        cv.hline(sx, sx + 1, 8, P["cream"][3])
    # Trailing ribbon tail onto table
    cv.set(37, 9, P["pink"][4])
    cv.set(37, 10, P["pink"][5])
    cv.set(36, 11, P["pink"][3])

    return cv.img


# ==============================================================================
# 4. mo2k-c07-petshop-food-rack (3x3 = 48x48, Class A)
# ==============================================================================
def gen_petshop_food_rack() -> Image.Image:
    cv = Canvas(48, 48)
    cw = P["coolwhite"]
    wh = P["white"]
    tl = P["teal"]
    og = P["orange"]
    kr = P["kuro"]

    # Ground shadow
    cv.ground_shadow(3, 45, 46, 47)

    # Strict vertical outer gondola frame (x=2..45, y=2..46)
    cv.box(2, 2, 45, 46, cw[4], cw[0])

    # Class A Top Canopy Deck (6px deep: y=2..7)
    cv.rect(3, 3, 44, 7, tl[3])
    cv.hline(3, 44, 3, tl[5])
    cv.hline(3, 44, 4, tl[4])
    cv.vline(3, 3, 7, tl[4])
    # Top recess panel
    cv.rect(6, 4, 41, 6, tl[2])

    # 1px crisp front edge highlight (y=8)
    cv.hline(3, 44, 8, tl[5])

    # Cheerful Pet-Shop Header Fascia (y=9..12)
    cv.rect(3, 9, 44, 12, og[4])
    cv.hline(3, 44, 9, og[5])
    cv.hline(3, 44, 12, og[2])
    # Cute pixel paw-print badge on left & right + white text bars in center
    for px0 in (7, 39):
        cv.rect(px0, 10, px0 + 1, 11, wh[6])
        cv.set(px0 - 1, 9, wh[6])
        cv.set(px0 + 2, 9, wh[6])
    # Bold pixel lettering "PET FOOD" motif
    for tx in (14, 15, 17, 18, 20, 21, 25, 26, 28, 29, 31, 32, 34):
        cv.set(tx, 10, wh[6])
    for tx in (14, 17, 18, 20, 25, 28, 29, 31, 32, 34):
        cv.set(tx, 11, P["cream"][5])

    # Side upright pillars
    cv.rect(2, 9, 3, 45, cw[2])
    cv.vline(2, 2, 46, cw[0])
    cv.vline(3, 9, 45, wh[5])
    cv.rect(44, 9, 45, 45, cw[2])
    cv.vline(45, 2, 46, cw[0])
    # Center divider upright
    cv.vline(23, 13, 44, cw[2])
    cv.vline(24, 13, 44, cw[3])

    # 3 Shelf Bays:
    # Shelf 1: y=13..21 (rail at y=22..23)
    # Shelf 2: y=24..32 (rail at y=33..34)
    # Shelf 3: y=35..43 (base plinth at y=44..46)
    for y0, y1, ry in [(13, 21, 22), (24, 32, 33), (35, 43, 44)]:
        cv.rect(4, y0, 43, y1, cw[2])
        cv.hline(4, 43, y0, cw[1])  # under-shelf eave shadow
        cv.hline(4, 43, ry, wh[6])
        cv.hline(4, 43, ry + 1, og[3])
        # Price tags along orange shelf lip
        for ptx in (7, 15, 27, 36):
            cv.hline(ptx, ptx + 2, ry + 1, wh[6])

    # --- Shelf 1 (y=14..21): Canned gourmet cat/dog tins (3-high stacks) + Knotted Chew Bones ---
    can_specs = [
        (5, "teal"), (9, "pink"), (14, "yellow"), (18, "blue"),
    ]
    for cx0, cramp in can_specs:
        cr = P[cramp]
        for cy0 in (14, 17, 19):
            h_can = 2 if cy0 < 19 else 3
            cv.rect(cx0, cy0, cx0 + 3, cy0 + h_can - 1, cr[3])
            cv.vline(cx0, cy0, cy0 + h_can - 1, cr[5])
            cv.vline(cx0 + 3, cy0, cy0 + h_can - 1, cr[1])
            cv.hline(cx0, cx0 + 3, cy0, P["steel"][5])
            cv.set(cx0 + 1, cy0 + 1, wh[6])

    # Right half of Shelf 1: Carded rawhide chew bones & biscuit jars (x=25..42)
    for bx0, card_col in [(26, P["blue"][4]), (32, P["green"][3]), (38, P["red"][3])]:
        cv.rect(bx0, 14, bx0 + 4, 21, card_col)
        cv.hline(bx0, bx0 + 4, 14, wh[5])
        # Cream dog bone silhouette vertically on blister card
        cv.vline(bx0 + 2, 16, 19, P["cream"][6])
        for by in (16, 19):
            cv.set(bx0 + 1, by, P["cream"][5])
            cv.set(bx0 + 3, by, P["cream"][4])

    # --- Shelf 2 (y=25..32): Stand-up Kibble & Treat Pouches with Dog/Cat Faces ---
    pouches = [
        (5, "orange", "dog"),
        (11, "blue", "cat"),
        (17, "green", "dog"),
        (26, "pink", "cat"),
        (32, "yellow", "dog"),
        (38, "teal", "cat"),
    ]
    for px0, pramp, pet in pouches:
        pr = P[pramp]
        cv.box(px0, 25, px0 + 4, 32, pr[3], pr[1])
        cv.hline(px0 + 1, px0 + 3, 25, pr[5])
        cv.vline(px0 + 1, 25, 31, pr[4])
        # Illustrated pet face patch in center of bag
        face_col = P["cream"][6] if pet == "cat" else P["cha"][5]
        cv.rect(px0 + 1, 28, px0 + 3, 30, face_col)
        if pet == "cat":
            cv.set(px0 + 1, 27, face_col)
            cv.set(px0 + 3, 27, face_col)
        else:
            cv.set(px0 + 1, 28, P["wood"][2])
            cv.set(px0 + 3, 28, P["wood"][2])
        cv.set(px0 + 2, 29, kr[1])  # little nose

    # --- Shelf 3 (y=36..43): Plump Bulk 10kg Kibble Sacks (stacked & upright) ---
    # Left bay: 2 tall plump kibble bags
    for sx0, b_ramp, stripe_col in [
        (5, "cream", og[4]),
        (14, "blue", P["yellow"][4]),
    ]:
        br = P[b_ramp]
        cv.box(sx0, 36, sx0 + 7, 43, br[4], br[1])
        cv.hline(sx0 + 1, sx0 + 6, 36, br[5])
        cv.vline(sx0 + 1, 36, 42, br[5])
        cv.rect(sx0 + 1, 38, sx0 + 6, 39, stripe_col)
        # Kibble bowl icon on bag
        cv.hline(sx0 + 2, sx0 + 5, 41, P["wood"][3])
        cv.hline(sx0 + 3, sx0 + 4, 40, P["cha"][4])

    # Right bay: Horizontally stacked heavy kibble sacks (2 piles of 2 sacks)
    for hx0, r_top, r_bot in [(26, "green", "orange"), (35, "red", "cream")]:
        rt, rb = P[r_top], P[r_bot]
        # Bottom sack
        cv.box(hx0, 40, hx0 + 7, 43, rb[3], rb[1])
        cv.hline(hx0 + 1, hx0 + 6, 40, rb[5])
        # Top sack
        cv.box(hx0, 36, hx0 + 7, 39, rt[4], rt[1])
        cv.hline(hx0 + 1, hx0 + 6, 36, rt[5])
        cv.hline(hx0 + 2, hx0 + 5, 38, wh[6])

    # Bottom steel kickplate
    cv.hline(3, 44, 46, cw[0])

    return cv.img


# ==============================================================================
# 5. mo2k-c07-petshop-toy-bin (2x2 = 32x32, Class A)
# ==============================================================================
def gen_petshop_toy_bin() -> Image.Image:
    cv = Canvas(32, 32)
    cd = P["cedar"]
    wd = P["wood"]
    cr = P["cream"]
    tl = P["teal"]

    # Ground shadow
    cv.ground_shadow(3, 29, 30, 31)

    # Strict vertical outer wooden boutique rack (x=2..29, y=2..30)
    cv.box(2, 2, 29, 30, cd[3], wd[0])

    # Class A Top Deck (5px deep: y=2..6) + 1px front edge (y=7) + 1px eave shadow (y=8)
    cv.rect(3, 3, 28, 6, tl[4])
    cv.hline(3, 28, 3, tl[5])
    cv.vline(3, 3, 6, tl[5])
    # Wooden trim inset on top deck
    cv.rect(5, 4, 26, 5, tl[3])
    cv.hline(3, 28, 7, cd[6])
    cv.hline(3, 28, 8, wd[1])

    # Side wooden cheeks
    cv.vline(3, 8, 29, cd[5])
    cv.vline(28, 8, 29, wd[2])

    # Upper Slatwall Peg Zone (x=4..27, y=9..18)
    cv.rect(4, 9, 27, 18, cr[5])
    for sy in (11, 14, 17):
        cv.hline(4, 27, sy, cr[3])

    # Hanging Leashes, Collars & Wand Toys from chrome pegs (y=9..18)
    st = P["steel"]
    # 1. Red nylon leash + loop (x=5..8)
    cv.set(7, 9, st[5])
    cv.vline(6, 10, 16, P["red"][4])
    cv.vline(7, 10, 15, P["red"][2])
    cv.vline(8, 11, 16, cr[2])  # pegboard drop shadow
    cv.set(6, 10, P["red"][5])
    cv.set(7, 16, st[5])  # snap hook

    # 2. Sky-blue & yellow circular dog collars (x=10..14)
    cv.set(12, 9, st[5])
    cv.box(10, 10, 13, 13, cr[4], P["blue"][3])
    cv.set(10, 10, P["blue"][5])
    cv.set(11, 10, P["blue"][5])
    cv.set(12, 13, P["yellow"][4])  # brass buckle
    cv.box(11, 14, 14, 17, cr[4], P["orange"][3])
    cv.hline(11, 13, 14, P["yellow"][4])

    # 3. Mint-green braided rope tug toy (x=16..18)
    cv.set(17, 9, st[5])
    for ry in range(10, 17):
        cv.set(17, ry, tl[3 if ry % 2 == 0 else 1])
        cv.set(18, ry, cr[2])
    cv.rect(16, 16, 18, 17, cr[6])
    cv.hline(16, 18, 17, cr[2])

    # 4. Pink & feather cat teaser wands + harness (x=20..26)
    cv.set(21, 9, st[5])
    cv.vline(21, 10, 16, P["pink"][3])
    cv.vline(22, 11, 16, cr[2])
    cv.set(20, 16, P["pink"][4])
    cv.set(21, 17, P["pink"][2])
    cv.set(22, 17, P["white"][6])
    cv.set(25, 9, st[5])
    cv.box(24, 10, 26, 16, P["orange"][4], P["orange"][2])
    cv.vline(24, 10, 15, P["orange"][5])
    cv.hline(24, 26, 13, st[5])

    # Lower Open Toy Bin Box (y=19..30) — 4px visible 3/4 open top brimming with plushies!
    cv.box(3, 19, 28, 29, cd[4], wd[1])
    cv.rect(4, 19, 27, 22, wd[1])  # bin interior recess

    # Plush squeaky toys & balls overflowing in bin cavity (y=18..22)
    # Orange plush fox/dog head
    cv.rect(5, 19, 8, 22, P["orange"][4])
    cv.set(5, 18, P["orange"][5])
    cv.set(8, 18, P["orange"][3])
    cv.set(6, 20, P["white"][6])
    cv.set(7, 21, P["kuro"][1])
    # Lime green squeaky tennis balls
    cv.rect(10, 20, 12, 22, P["foliage"][6])
    cv.set(10, 20, P["white"][6])
    cv.rect(13, 19, 15, 21, P["yellow"][5])
    # Pink squeaky plush pig/bunny
    cv.rect(16, 18, 20, 22, P["pink"][4])
    cv.hline(17, 19, 18, P["pink"][5])
    cv.set(18, 20, P["kuro"][1])
    # Blue plush duck/bone
    cv.rect(22, 19, 26, 22, P["blue"][4])
    cv.hline(22, 25, 19, P["blue"][5])
    cv.set(25, 20, P["yellow"][4])

    # Bin front lip highlight (y=23) + wooden front panel (y=24..29)
    cv.hline(3, 28, 23, cd[6])
    cv.rect(4, 24, 27, 29, cd[4])
    cv.hline(4, 27, 29, wd[2])
    # Cute cream bone-shaped emblem centered on front wooden panel
    cv.hline(13, 18, 26, cr[6])
    cv.hline(13, 18, 27, cr[4])
    for bx in (12, 19):
        cv.set(bx, 25, cr[6])
        cv.set(bx, 28, cr[4])

    return cv.img


# ==============================================================================
# 6. mo2k-c07-daiso-peg-aisle (3x3 = 48x48, Class A)
# ==============================================================================
def gen_daiso_peg_aisle() -> Image.Image:
    cv = Canvas(48, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    pk = P["pink"]
    rd = P["red"]
    yl = P["yellow"]

    # Ground shadow
    cv.ground_shadow(3, 45, 46, 47)

    # Strict vertical outer white steel gondola (x=2..45, y=2..46)
    cv.box(2, 2, 45, 46, wh[5], cw[0])

    # Class A Top Deck (6px deep: y=2..7) + 1px front edge (y=8)
    cv.rect(3, 3, 44, 7, cw[4])
    cv.hline(3, 44, 3, wh[6])
    cv.vline(3, 3, 7, wh[6])
    # Signature Daiso crimson-magenta top trim band inset
    cv.rect(5, 5, 42, 6, pk[2])
    cv.hline(3, 44, 8, wh[6])

    # Bold Daiso-style Red/Magenta Header Fascia + Yellow "1000" Price Pill (y=9..12)
    cv.rect(3, 9, 44, 12, rd[3])
    cv.hline(3, 44, 9, pk[4])
    cv.hline(3, 44, 12, rd[1])
    # Yellow value badge on left (x=5..13, y=10..11)
    cv.rect(5, 10, 13, 11, yl[4])
    cv.set(6, 10, rd[2])
    cv.set(8, 10, rd[2])
    cv.set(10, 10, rd[2])
    cv.set(12, 10, rd[2])
    # Crisp white header category glyphs
    for gx in (17, 18, 20, 22, 23, 26, 27, 29, 30, 33, 35, 36, 39, 40):
        cv.set(gx, 10, wh[6])
        if gx % 2 == 1:
            cv.set(gx, 11, wh[5])

    # Left/Right white steel pillars + center pegboard seam
    cv.vline(3, 9, 45, wh[6])
    cv.vline(44, 9, 45, cw[2])

    # Pegboard Backwall (x=4..43, y=13..29)
    cv.rect(4, 13, 43, 29, cw[5])
    cv.hline(4, 43, 13, cw[2])  # eave shadow under header
    for py in range(15, 29, 3):
        for px in range(5, 43, 3):
            cv.set(px, py, cw[3])
    cv.vline(24, 13, 29, cw[3])

    # Dense Hanging Pegboard Merchandise (6 neat columns of gadgets & blister packs!)
    st = P["steel"]
    # Col 1 (x=5..9): Pastel pink & mint silicone spatulas/turners
    cv.rect(5, 14, 9, 15, rd[3])  # header card
    cv.vline(6, 16, 21, st[4])
    cv.rect(5, 22, 7, 26, pk[4])
    cv.vline(5, 22, 26, pk[5])
    cv.vline(8, 16, 21, st[4])
    cv.rect(8, 22, 9, 26, P["teal"][4])

    # Col 2 (x=11..16): Stainless mesh strainers / whisks
    cv.rect(11, 14, 16, 15, P["blue"][3])
    cv.vline(13, 16, 20, rd[4])  # red handle
    cv.box(11, 21, 15, 25, st[5], st[2])
    cv.set(12, 22, st[6])
    cv.set(14, 24, st[3])

    # Col 3 (x=18..22): Bright yellow kitchen scissors & peeler blister cards
    cv.rect(18, 15, 22, 27, wh[6])
    cv.hline(18, 22, 15, yl[4])
    cv.rect(19, 17, 21, 20, yl[4])
    cv.vline(20, 21, 25, st[4])
    cv.set(19, 26, yl[5])

    # Col 4 (x=26..30): Colorful sponge 4-pack in clear wrap
    cv.hline(27, 29, 14, rd[3])
    for sy, scol in [(16, yl[4]), (19, pk[4]), (22, P["teal"][4]), (25, P["blue"][4])]:
        cv.rect(26, sy, 30, sy + 2, scol)
        cv.hline(26, 30, sy, wh[6] if scol == yl[4] else scol)

    # Col 5 (x=32..37): Mini lint rollers & measuring spoons
    cv.rect(32, 15, 36, 26, P["cream"][5])
    cv.hline(32, 36, 15, pk[3])
    cv.rect(33, 17, 35, 20, wh[6])
    cv.vline(34, 21, 25, pk[4])

    # Col 6 (x=38..42): Microfiber kitchen towels & hooks
    cv.rect(38, 15, 42, 21, P["blue"][4])
    cv.hline(38, 42, 15, P["blue"][5])
    cv.hline(39, 41, 18, wh[6])
    cv.rect(38, 23, 42, 28, P["green"][4])
    cv.hline(39, 41, 25, yl[4])

    # Middle Shelf Rail + Bold Red/Yellow Price Flags (y=30..31)
    cv.hline(4, 43, 30, wh[6])
    cv.hline(4, 43, 31, cw[2])
    for fx in (6, 16, 27, 37):
        cv.rect(fx, 30, fx + 3, 32, yl[4])
        cv.hline(fx, fx + 3, 30, rd[3])

    # Lower Basket & Organizer Storage Zone (y=32..44)
    cv.rect(4, 32, 43, 44, cw[2])
    # 4 neat stacks of perforated plastic Daiso storage baskets!
    baskets = [
        (5, 13, "white"),
        (15, 23, "pink"),
        (25, 33, "teal"),
        (35, 42, "blue"),
    ]
    for bx0, bx1, bramp in baskets:
        br = P[bramp]
        # Top open basket 3/4 rim + dark interior cavity + nested basket rims below
        cv.hline(bx0, bx1, 33, br[4])
        cv.hline(bx0 + 1, bx1 - 1, 33, br[1])  # inner basket depth
        cv.hline(bx0, bx1, 34, br[5])
        cv.hline(bx0, bx1, 35, br[2])
        cv.hline(bx0, bx1, 36, br[5])
        cv.hline(bx0, bx1, 37, br[2])
        cv.box(bx0, 38, bx1, 43, br[4], br[1])
        cv.hline(bx0 + 1, bx1 - 1, 38, br[5])
        # Handle cutout & grid perforations
        cv.hline(bx0 + 3, bx1 - 3, 40, cw[1])
        for hx in range(bx0 + 2, bx1 - 1, 2):
            cv.set(hx, 42, br[2])

    # Base deck & kickplate (y=44..46)
    cv.hline(3, 44, 44, wh[6])
    cv.hline(3, 44, 45, cw[3])

    return cv.img


# ==============================================================================
# 7. mo2k-c07-ceramic-shop-tbl (3x2 = 48x32, Class A)
# ==============================================================================
def gen_ceramic_shop_tbl() -> Image.Image:
    cv = Canvas(48, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    kn = P["kinari"]
    tl_r = P["tile"]

    # Ground shadow
    cv.ground_shadow(3, 28, 46, 31)

    # Back recessed wooden legs
    for lx in (6, 40):
        cv.rect(lx, 18, lx + 1, 27, dw[2])

    # Lower slatted lifestyle shelf (y=23..26) with woven baskets & plate stacks
    cv.box(5, 23, 42, 26, wd[2], dw[1])
    cv.hline(6, 41, 23, cd[3])
    # Woven rattan basket (left)
    st_rw = P["straw"]
    cv.box(8, 20, 16, 24, st_rw[3], st_rw[1])
    cv.hline(9, 15, 20, st_rw[5])
    for wx in range(9, 16, 2):
        cv.set(wx, 22, st_rw[2])
    # Stack of stoneware dinner plates (center)
    for py, pc in [(24, kn[3]), (23, kn[5]), (22, P["white"][5]), (21, P["white"][6])]:
        cv.hline(20, 27, py, pc)
    # Folded sage & cream linen throws (right)
    cv.rect(31, 22, 39, 24, P["midori"][4])
    cv.hline(31, 39, 22, P["midori"][6])
    cv.rect(32, 20, 38, 21, kn[4])

    # Front sturdy ash-oak legs (x=3..5, x=42..44, y=18..29)
    for lx in (3, 42):
        cv.rect(lx, 18, lx + 2, 29, wd[3])
        cv.vline(lx, 18, 29, cd[4])
        cv.vline(lx + 2, 18, 29, wd[1])
        cv.hline(lx, lx + 2, 29, dw[0])

    # Class A Tabletop (10px deep top plane: y=6..15 + 1px front edge y=16 + 2px apron y=17..18)
    cv.box(2, 6, 45, 18, cd[4], wd[0])
    cv.rect(3, 7, 44, 15, cd[4])
    cv.hline(3, 44, 7, cd[5])
    cv.hline(3, 44, 11, cd[3])

    # Central draped oat-linen table runner across top plane and hanging 2px over front edge!
    cv.rect(14, 6, 33, 15, kn[4])
    cv.vline(14, 6, 15, kn[5])
    cv.vline(33, 6, 15, kn[2])

    # Crisp 1px front bevel highlight (y=16) + apron (y=17..18)
    cv.hline(3, 44, 16, cd[6])
    cv.rect(3, 17, 44, 18, wd[2])
    cv.hline(3, 44, 18, wd[1])
    # Linen runner overhang fold on front apron
    cv.rect(14, 16, 33, 18, kn[3])
    cv.hline(14, 33, 16, kn[5])
    cv.hline(14, 33, 18, kn[1])

    # --- Curated Stoneware & Ceramics on Tabletop (with 3/4 elliptical rims!) ---
    # 1. Left: Nested Stoneware Bowls (celadon blue-grey & warm oatmeal)
    # Big celadon bowl (x=5..11, y=8..13)
    cv.rect(5, 10, 11, 13, tl_r[4])
    cv.vline(5, 10, 12, tl_r[5])
    cv.vline(11, 10, 12, tl_r[2])
    cv.hline(6, 10, 13, tl_r[2])
    # Elliptical open bowl rim (4px tall: y=7..10)
    cv.hline(6, 10, 7, tl_r[6])
    cv.rect(5, 8, 11, 9, tl_r[3])
    cv.hline(6, 10, 8, tl_r[2])  # dark inner cavity
    cv.hline(6, 10, 10, tl_r[6])  # front rim highlight

    # Smaller cream bowl beside it (x=10..14, y=11..14)
    cv.rect(10, 12, 14, 14, P["cream"][4])
    cv.hline(10, 14, 14, P["cream"][1])  # crisp base contour
    cv.hline(11, 13, 11, P["cream"][6])
    cv.hline(11, 13, 12, P["cream"][2])
    cv.hline(11, 13, 13, P["cream"][6])

    # 2. Center on Linen Runner: Folded Sage Napkins + Artisanal Ceramic Teapot & Pour-Over
    # Folded sage linen napkins stack (x=16..21, y=10..14)
    cv.box(16, 10, 21, 14, P["midori"][5], P["midori"][2])
    cv.hline(17, 20, 10, P["midori"][6])
    cv.set(18, 12, P["straw"][4])  # twine tie

    # Artisanal stoneware teapot (x=23..29, y=5..12)
    cv.rect(24, 7, 28, 11, P["cha"][5])
    cv.vline(24, 7, 11, P["cha"][6])
    cv.vline(28, 7, 11, P["cha"][3])
    cv.hline(25, 27, 12, P["cha"][2])
    # Elliptical lid + wooden knob
    cv.hline(25, 27, 6, P["cha"][6])
    cv.set(26, 5, wd[2])
    cv.set(23, 9, P["cha"][5])  # spout
    cv.set(29, 8, wd[2])  # handle
    cv.set(29, 10, wd[2])

    # Small white ceramic cup beside teapot (x=29..31, y=11..14)
    cv.rect(29, 12, 31, 14, P["white"][5])
    cv.hline(29, 31, 14, kn[1])  # subtle base shadow on linen runner
    cv.vline(31, 12, 13, P["white"][3])
    cv.hline(29, 31, 11, P["white"][6])
    cv.set(30, 12, P["cha"][3])

    # 3. Right: Wooden Display Riser Block (x=35..43, y=6..11) + 4 Handmade Mugs
    cv.box(35, 6, 43, 11, wd[3], wd[1])
    cv.rect(36, 7, 42, 9, cd[5])
    # Top 2 mugs on riser (terracotta blush & seafoam teal)
    for mx, mramp in [(36, "pink"), (40, "teal")]:
        mr = P[mramp]
        cv.rect(mx, 4, mx + 2, 7, mr[4])
        cv.vline(mx, 4, 7, mr[5])
        cv.hline(mx, mx + 2, 3, P["white"][6])
        cv.set(mx + 1, 4, mr[2])
        cv.set(mx + 3, 5, mr[3])  # mug ear handle
    # Front 2 mugs on tabletop in front of riser (slate blue & speckled cream)
    for mx, mramp in [(35, "kawara"), (39, "cream")]:
        mr = P[mramp]
        cv.rect(mx, 11, mx + 2, 14, mr[5])
        cv.vline(mx, 11, 14, mr[6])
        cv.hline(mx, mx + 2, 10, P["white"][6])
        cv.set(mx + 1, 11, mr[3])
        cv.set(mx + 3, 12, mr[4])

    return cv.img


# ==============================================================================
# 8. mo2k-c07-candle-soap-shop (2x2 = 32x32, Class A)
# ==============================================================================
def gen_candle_soap_shop() -> Image.Image:
    cv = Canvas(32, 32)
    cd = P["cedar"]
    wd = P["wood"]
    kn = P["kinari"]
    wh = P["white"]

    # Ground shadow
    cv.ground_shadow(3, 29, 30, 31)

    # Strict vertical boutique bath display cabinet (x=2..29, y=4..30)
    cv.box(2, 4, 29, 30, kn[4], wd[1])

    # Upper Riser Deck (5px deep: y=4..8 + 1px front edge y=9)
    cv.rect(3, 5, 28, 8, cd[4])
    cv.hline(3, 28, 5, cd[5])
    cv.hline(3, 28, 9, cd[6])
    cv.hline(3, 28, 10, wd[2])

    # Main Counter Deck (6px deep: y=11..16 + 1px front edge y=17 + 1px eave y=18)
    cv.rect(3, 11, 28, 16, kn[5])
    cv.hline(3, 28, 17, wh[6])
    cv.hline(3, 28, 18, kn[1])

    # --- Upper Riser Contents: Artisanal Scented Jar Candles (y=2..8) ---
    candles = [
        (5, "orange", True),   # Amber lit candle!
        (10, "pink", False),   # Rose quartz jar
        (15, "teal", False),   # Eucalyptus sage jar
        (20, "cream", False),  # Vanilla bean jar
        (25, "blue", False),   # Lavender apothecary jar
    ]
    for cx0, cramp, is_lit in candles:
        cr = P[cramp]
        # Jar body (width 3..4)
        cv.rect(cx0, 4, cx0 + 2, 8, cr[4])
        cv.vline(cx0, 4, 8, cr[5])
        cv.vline(cx0 + 2, 4, 8, cr[2])
        # Cream apothecary label on jar front
        cv.rect(cx0, 6, cx0 + 1, 7, wh[6])
        if is_lit:
            cv.hline(cx0, cx0 + 2, 3, wh[6])
            cv.set(cx0 + 1, 2, P["yellow"][5])
            cv.set(cx0 + 1, 1, P["orange"][4])
        else:
            # Cork / brass lid
            cv.hline(cx0, cx0 + 2, 3, P["yellow"][4] if cx0 % 2 == 0 else wd[3])

    # --- Main Deck Contents: Pastel Marbled Soap Loaves & Sliced Bars (y=10..16) ---
    soaps = [
        (4, "pink", wh[6]),        # Rose marble loaf
        (10, "teal", P["cream"][6]),  # Mint sea-salt loaf
        (16, "yellow", P["orange"][4]),  # Honey oat loaf
        (22, "blue", P["pink"][5]),   # Lavender swirl loaf
    ]
    for sx0, sramp, swirl_col in soaps:
        sr = P[sramp]
        # 3/4 rectangular soap loaf block (width 5, top y=11..13, front y=14..15)
        cv.rect(sx0, 11, sx0 + 4, 13, sr[5])
        cv.rect(sx0, 14, sx0 + 4, 15, sr[3])
        # Pastel marble swirl pixels
        cv.set(sx0 + 1, 12, swirl_col)
        cv.set(sx0 + 3, 11, swirl_col)
        cv.set(sx0 + 2, 14, swirl_col)
        # Kraft paper belly band around middle of soap loaf
        cv.vline(sx0 + 2, 11, 15, P["cha"][4])
        cv.set(sx0 + 2, 13, wh[6])

    # --- Lower Boutique Cabinet Front (y=19..29): Left Drawers + Right Rolled Towel Cubby ---
    cv.rect(3, 19, 28, 29, kn[3])
    cv.vline(3, 19, 29, kn[5])
    cv.vline(28, 19, 29, kn[1])
    # Left 2 drawers (x=4..15)
    for dy0 in (20, 25):
        cv.box(4, dy0, 15, dy0 + 3, kn[4], kn[1])
        cv.hline(5, 14, dy0, kn[5])
        cv.hline(9, 10, dy0 + 1, P["yellow"][4])  # brass pull
    # Right recessed wooden cubby with rolled white & pastel spa towels (x=17..27, y=20..28)
    cv.box(17, 20, 27, 28, wd[1], wd[0])
    for tx, tc in [(18, wh[6]), (21, P["pink"][5]), (24, P["teal"][5]), (19, wh[5]), (23, P["cream"][5])]:
        ty = 25 if tx in (18, 21, 24) else 22
        cv.rect(tx, ty, tx + 2, ty + 2, tc)
        cv.set(tx + 1, ty + 1, kn[2])  # spiral towel swirl

    return cv.img


# ==============================================================================
# 9. mo2k-c07-thrift-crate-rack (3x2 = 48x32, Class A)
# ==============================================================================
def gen_thrift_crate_rack() -> Image.Image:
    cv = Canvas(48, 32)
    wd = P["wood"]
    dw = P["darkwood"]
    cd = P["cedar"]
    st = P["steel"]
    yl = P["yellow"]

    # Ground shadow
    cv.ground_shadow(3, 28, 46, 31)

    # Recessed back legs
    for lx in (6, 40):
        cv.rect(lx, 18, lx + 1, 27, dw[1])

    # Two vintage wooden crates tucked beneath table (y=20..28) filled with LP vinyls & books
    for cx0, items_mode in [(8, "vinyl"), (25, "books")]:
        # Crate contents poking up
        if items_mode == "vinyl":
            for vx, vc in [
                (9, P["red"][4]), (11, P["blue"][4]), (13, P["yellow"][4]),
                (15, P["teal"][4]), (17, P["cream"][5]), (19, P["orange"][4]),
            ]:
                cv.rect(vx, 19, vx + 1, 22, vc)
        else:
            cv.rect(26, 20, 31, 22, P["maple"][3])
            cv.rect(32, 19, 37, 22, P["navy"][3])
        # Slatted wooden crate body
        cv.box(cx0, 22, cx0 + 13, 28, cd[3], dw[1])
        cv.hline(cx0 + 1, cx0 + 12, 22, cd[5])
        cv.hline(cx0 + 1, cx0 + 12, 25, wd[1])  # slat gap

    # Front turned dark-walnut table legs (x=3..5, x=42..44, y=18..29)
    for lx in (3, 42):
        cv.rect(lx, 18, lx + 2, 29, dw[4])
        cv.vline(lx, 18, 29, wd[4])
        cv.vline(lx + 2, 18, 29, dw[1])
        cv.hline(lx, lx + 2, 27, yl[3])  # brass ferrule
        cv.hline(lx, lx + 2, 29, dw[0])

    # Class A Dark Walnut Tabletop (9px deep top plane: y=7..15 + 1px front edge y=16 + 2px apron y=17..18)
    cv.box(2, 7, 45, 18, dw[4], dw[0])
    cv.rect(3, 8, 44, 15, wd[3])
    cv.hline(3, 44, 8, wd[4])
    cv.hline(3, 44, 11, dw[4])
    cv.hline(3, 44, 14, dw[3])
    # Brass corner inlays + crisp 1px front bevel highlight
    cv.hline(3, 4, 16, yl[4])
    cv.hline(43, 44, 16, yl[4])
    cv.hline(5, 42, 16, wd[5])
    # Apron with antique brass handles
    cv.rect(3, 17, 44, 18, dw[2])
    cv.hline(13, 16, 17, yl[3])
    cv.hline(31, 34, 17, yl[3])

    # --- Eclectic Vintage Treasures on Tabletop (y=1..15) ---
    # 1. Left: Brass Banker's / Dome Lamp with glowing emerald shade (x=5..11, y=1..13)
    # Round brass base
    cv.hline(6, 10, 13, yl[3])
    cv.hline(7, 9, 12, yl[5])
    # Brass stem
    cv.vline(8, 6, 11, yl[4])
    cv.vline(9, 7, 11, yl[2])
    # Emerald glass dome shade (y=2..6)
    gr = P["green"]
    cv.hline(7, 9, 2, gr[5])
    cv.rect(6, 3, 10, 4, gr[4])
    cv.hline(5, 11, 5, gr[3])
    cv.vline(6, 3, 5, gr[5])
    cv.set(7, 3, P["white"][6])  # glass gleam
    cv.hline(6, 10, 6, yl[5])  # warm bulb glow under rim

    # 2. Left-Center: Stack of Old Hardcover Books (x=12..19, y=8..14)
    # Bottom crimson book
    cv.box(12, 11, 19, 14, P["maple"][3], P["maple"][0])
    cv.hline(13, 18, 11, P["maple"][4])
    cv.hline(13, 18, 13, P["cream"][4])  # aged pages
    # Top navy book
    cv.box(13, 8, 18, 11, P["navy"][3], P["navy"][0])
    cv.hline(14, 17, 8, P["navy"][4])
    cv.hline(14, 17, 10, P["cream"][5])

    # 3. Center: Two Retro 35mm SLR Film Cameras (x=21..31)
    # Camera 1 (raised on vintage wooden cigar box x=21..27, y=6..12)
    cv.rect(20, 10, 27, 13, cd[3])
    cv.hline(20, 27, 10, cd[5])
    # Silver top plate + black leatherette body
    cv.rect(21, 6, 26, 7, st[5])
    cv.rect(23, 5, 24, 6, st[6])  # pentaprism hump
    cv.set(21, 5, st[4])  # shutter dial
    cv.rect(21, 8, 26, 10, P["kuro"][1])
    # Round camera lens barrel
    cv.rect(22, 8, 24, 10, st[3])
    cv.set(23, 9, P["glass"][2])
    cv.set(22, 8, P["white"][6])

    # Camera 2 (compact brass/black rangefinder forward at x=27..32, y=10..14)
    cv.rect(27, 10, 32, 11, yl[4])
    cv.rect(27, 12, 32, 14, P["kuro"][2])
    cv.rect(29, 12, 30, 14, P["glass"][3])
    cv.set(29, 12, P["white"][6])

    # 4. Right: Vintage Camping Enamel Mugs + Retro Teal Radio (x=34..43)
    # Retro teal transistor radio at back-right (x=36..43, y=5..10)
    tl = P["teal"]
    cv.box(36, 5, 43, 10, tl[3], tl[0])
    cv.hline(37, 42, 5, tl[5])
    cv.rect(37, 7, 40, 9, P["cream"][5])  # speaker grille
    cv.set(41, 7, yl[4])  # tuning dial
    cv.set(41, 9, yl[3])
    cv.hline(38, 41, 4, st[4])  # chrome carry handle

    # Cobalt-blue & crimson speckled enamel mugs in front (x=34..41, y=10..14)
    for mx, mramp in [(34, "blue"), (39, "red")]:
        mr = P[mramp]
        cv.rect(mx, 11, mx + 2, 14, mr[4])
        cv.vline(mx, 11, 14, mr[5])
        cv.hline(mx, mx + 2, 10, P["kuro"][1])  # dark enamel rim
        cv.set(mx + 1, 10, P["white"][6])  # white enamel inside
        cv.set(mx + 2, 13, P["white"][5])  # speckle
        cv.set(mx + 3, 12, mr[3])  # handle

    return cv.img


# ==============================================================================
# 10. mo2k-c07-shopping-bag-pile (1x2 = 16x32, Class A)
# ==============================================================================
def gen_shopping_bag_pile() -> Image.Image:
    cv = Canvas(16, 32)
    cd = P["cedar"]
    wd = P["wood"]
    ch = P["cha"]
    pk = P["pink"]
    tl = P["teal"]
    wh = P["white"]

    # Ground shadow
    cv.ground_shadow(2, 29, 15, 31)

    # Strict vertical outer retail wooden bag stand (x=1..14, y=4..30)
    cv.box(1, 4, 14, 30, cd[3], wd[0])
    cv.vline(2, 5, 29, cd[5])
    cv.vline(13, 5, 29, wd[2])

    # Class A Top Deck of Stand + Top Kraft Bag Stack (5px deep top plane y=4..8 + 1px front lip y=9)
    cv.rect(2, 5, 13, 8, cd[4])
    cv.hline(2, 13, 5, cd[5])

    # Arched rope handles of top kraft shopping bags rising at y=2..4
    for hx in (5, 10):
        cv.hline(hx, hx + 1, 2, wd[2])
        cv.set(hx - 1, 3, wd[3])
        cv.set(hx + 2, 3, wd[1])

    # Top Tier: Kraft brown shopping bags standing in back slot (x=3..12, y=4..12)
    cv.box(3, 4, 12, 12, ch[5], ch[2])
    cv.hline(4, 11, 4, ch[6])  # bag top gusset depth
    cv.hline(4, 11, 5, ch[3])
    cv.vline(4, 6, 11, ch[6])
    # Small white boutique crest on kraft bag
    cv.rect(7, 8, 8, 9, wh[6])

    # Tier divider lip 1 (y=12..13)
    cv.hline(2, 13, 12, cd[6])
    cv.hline(2, 13, 13, wd[1])

    # Middle Tier: Pastel Blush & Cream Boutique Gift Bags with Ribbon Handles (y=14..21)
    # Ribbon handle loops rising at y=12..13
    cv.hline(5, 6, 12, P["red"][4])
    cv.hline(10, 11, 12, P["navy"][3])
    # Left blush bag (x=3..7) + Right cream luxury bag (x=8..12)
    cv.box(3, 14, 7, 21, pk[4], pk[2])
    cv.hline(4, 6, 14, pk[5])
    cv.set(5, 17, P["yellow"][4])  # gold foil dot
    cv.box(8, 14, 12, 21, P["cream"][5], P["cream"][2])
    cv.hline(9, 11, 14, wh[6])
    cv.hline(9, 11, 18, P["navy"][3])  # navy ribbon stripe

    # Tier divider lip 2 (y=21..22)
    cv.hline(2, 13, 21, cd[6])
    cv.hline(2, 13, 22, wd[1])

    # Front Tier: Mint-Teal & Navy Boutique Bags behind Front Wooden Retaining Panel (y=23..29)
    cv.hline(6, 9, 21, wh[6])  # white silk cord handle
    cv.box(3, 23, 8, 27, tl[4], tl[1])
    cv.hline(4, 7, 23, tl[5])
    cv.box(9, 23, 12, 27, P["navy"][3], P["navy"][1])
    cv.hline(10, 11, 23, P["navy"][4])

    # Front wooden retaining kick-board with brass corner studs (y=26..30)
    cv.box(2, 26, 13, 29, cd[4], wd[1])
    cv.hline(3, 12, 26, cd[6])
    cv.set(3, 28, P["yellow"][4])
    cv.set(12, 28, P["yellow"][4])

    return cv.img


# ==============================================================================
# Batch Manifest & QA 4x Contact Sheet
# ==============================================================================
ITEMS = [
    ("mo2k-c07-florist-tier-stand", 3, 2, "C", gen_florist_tier_stand),
    ("mo2k-c07-florist-cooler-cab", 2, 3, "A", gen_florist_cooler_cab),
    ("mo2k-c07-florist-wrap-table", 3, 2, "A", gen_florist_wrap_table),
    ("mo2k-c07-petshop-food-rack", 3, 3, "A", gen_petshop_food_rack),
    ("mo2k-c07-petshop-toy-bin", 2, 2, "A", gen_petshop_toy_bin),
    ("mo2k-c07-daiso-peg-aisle", 3, 3, "A", gen_daiso_peg_aisle),
    ("mo2k-c07-ceramic-shop-tbl", 3, 2, "A", gen_ceramic_shop_tbl),
    ("mo2k-c07-candle-soap-shop", 2, 2, "A", gen_candle_soap_shop),
    ("mo2k-c07-thrift-crate-rack", 3, 2, "A", gen_thrift_crate_rack),
    ("mo2k-c07-shopping-bag-pile", 1, 2, "A", gen_shopping_bag_pile),
]


def assert_strict_palette(name: str, img: Image.Image, expected_w: int, expected_h: int) -> None:
    assert img.size == (expected_w, expected_h), f"{name}: wrong size {img.size}"
    px = img.load()
    opaque = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            assert a in (0, 255), f"{name}: non-binary alpha {a} at ({x},{y})"
            if a == 255:
                opaque += 1
                assert (r, g, b) != (0, 0, 0), f"{name}: pure black at ({x},{y})"
                assert (r, g, b) in ALLOWED_RGB, f"{name}: unlocked RGB {(r,g,b)} at ({x},{y})"
    assert opaque > 0, f"{name}: empty image"


def build_preview_4x(rendered: list[tuple[str, int, int, str, Image.Image]]) -> None:
    scale = 4
    cols = 5
    rows = 2
    cell_w = 240
    cell_h = 250
    pad = 16
    header_h = 44

    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 28, 42, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c07_b09 (Florist / Pet Shop / Lifestyle / Daiso) - 4x QA Sheet (fable-city locked)",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (item_id, tw, th, fclass, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx = pad + col * cell_w
        cy = header_h + pad + row * cell_h

        # Card background
        draw.rectangle(
            [cx + 4, cy + 4, cx + cell_w - 6, cy + cell_h - 6],
            fill=(44, 41, 58, 255),
            outline=(84, 78, 104, 255),
            width=1,
        )

        # Checkerboard stage sized to sprite 4x
        up_w, up_h = img.width * scale, img.height * scale
        sx = cx + (cell_w - up_w) // 2
        sy = cy + 24 + (192 - up_h) // 2

        for ty in range(0, up_h, 8):
            for tx in range(0, up_w, 8):
                chk = (62, 59, 78, 255) if ((tx // 8 + ty // 8) % 2 == 0) else (52, 49, 66, 255)
                draw.rectangle([sx + tx, sy + ty, sx + min(tx + 8, up_w) - 1, sy + min(ty + 8, up_h) - 1], fill=chk)

        # 16px tile grid lines (at 4x = 64px)
        for gx in range(0, up_w + 1, 16 * scale):
            draw.line([(sx + gx, sy), (sx + gx, sy + up_h)], fill=(92, 88, 114, 255), width=1)
        for gy in range(0, up_h + 1, 16 * scale):
            draw.line([(sx, sy + gy), (sx + up_w, sy + gy)], fill=(92, 88, 114, 255), width=1)

        up_img = img.resize((up_w, up_h), resample=Image.Resampling.NEAREST)
        sheet.alpha_composite(up_img, (sx, sy))

        short_id = item_id.replace("mo2k-c07-", "")
        draw.text((cx + 10, cy + 8), f"{idx+1}. {short_id}", fill=(252, 250, 244, 255), font=font)
        draw.text(
            (cx + 10, cy + cell_h - 22),
            f"{tw}x{th} ({img.width}x{img.height}px)  Class {fclass}",
            fill=(164, 220, 192, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, int, int, str, Image.Image]] = []
    for item_id, tw, th, fclass, fn in ITEMS:
        img = fn()
        assert_strict_palette(item_id, img, tw * 16, th * 16)
        out_path = PIECES_DIR / f"{item_id}.png"
        img.save(out_path)
        rendered.append((item_id, tw, th, fclass, img))
        print(f"Wrote {out_path.name} ({img.width}x{img.height}, Class {fclass})")

    build_preview_4x(rendered)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
