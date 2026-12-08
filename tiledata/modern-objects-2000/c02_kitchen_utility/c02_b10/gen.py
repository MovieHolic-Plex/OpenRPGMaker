#!/usr/bin/env python3
"""
Blank-slate 1-Pass generator for Modern Objects 2,000 — Batch c02_b10
(베란다·보조주방·홈가드닝 10종)
Strict 3/4 orthographic projection (Form-Class A/B/C), 100% locked to fable-city.json,
binary alpha (0 or 255), zero #000000 pixels, material-colored dark outlines.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

batch_dir = Path(__file__).resolve().parent
REPO_ROOT = batch_dir.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = batch_dir / "pieces"
PREVIEW_PATH = batch_dir / "preview_4x.png"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in raw["ramps"].items():
        cols = []
        for h in hex_list:
            hs = h.lstrip("#")
            r, g, b = int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


P = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), TRANSPARENT)
        self.pix = self.img.load()

    def px(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = c

    def hline(self, x1: int, x2: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: tuple[int, int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, c)

    def rect(self, x1: int, y1: int, x2: int, y2: int, c: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.px(x, y, c)

    def box_outline(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        outline: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x1 + 1, y1 + 1, x2 - 1, y2 - 1, fill)
        self.hline(x1, x2, y1, outline)
        self.hline(x1, x2, y2, outline)
        self.vline(x1, y1, y2, outline)
        self.vline(x2, y1, y2, outline)

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]
    ) -> None:
        x0 = int(cx - rx - 1)
        x1 = int(cx + rx + 2)
        y0 = int(cy - ry - 1)
        y1 = int(cy + ry + 2)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx if rx > 0 else 0
                dy = (y - cy) / ry if ry > 0 else 0
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, c)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)
        return out


def draw_pot(
    cv: Canvas,
    x1: int,
    y_top: int,
    w: int,
    h: int,
    ramp: list[tuple[int, int, int, int]],
    soil_col: tuple[int, int, int, int],
) -> None:
    """3/4 cylindrical terracotta/ceramic pot with elliptical rim and curved shading."""
    x2 = x1 + w - 1
    y2 = y_top + h - 1
    # Body cylinder (inset 1px below rim lip on wider pots, or straight on tiny pots)
    bx1 = x1 + (1 if w >= 7 else 0)
    bx2 = x2 - (1 if w >= 7 else 0)
    for y in range(y_top + 2, y2 + 1):
        for x in range(bx1, bx2 + 1):
            if x == bx1 or x == bx2 or y == y2:
                cv.px(x, y, ramp[1])
            else:
                t = (x - bx1) / max(1, bx2 - bx1)
                if t < 0.35:
                    cv.px(x, y, ramp[5])
                elif t < 0.7:
                    cv.px(x, y, ramp[4])
                else:
                    cv.px(x, y, ramp[2])
    # Bottom curve corners
    if bx2 - bx1 >= 4:
        cv.px(bx1, y2, TRANSPARENT)
        cv.px(bx2, y2, TRANSPARENT)
        cv.px(bx1 + 1, y2, ramp[1])
        cv.px(bx2 - 1, y2, ramp[1])

    # Elliptical 3/4 rim collar (y_top .. y_top + 2)
    cv.hline(x1 + 1, x2 - 1, y_top, ramp[1])
    cv.hline(x1, x2, y_top + 1, ramp[4])
    cv.px(x1, y_top + 1, ramp[1])
    cv.px(x2, y_top + 1, ramp[1])
    cv.hline(x1 + 1, x2 - 1, y_top + 1, soil_col)
    cv.hline(x1, x2, y_top + 2, ramp[5])
    cv.px(x1, y_top + 2, ramp[2])
    cv.px(x2, y_top + 2, ramp[1])
    if w >= 6:
        cv.px(x2 - 1, y_top + 2, ramp[3])
    # Under-lip shadow
    if y_top + 3 < y2:
        cv.hline(bx1 + 1, bx2 - 1, y_top + 3, ramp[2])


# ==============================================================================
# 1. mo2k-c02-veranda-herb-rack (2x2 = 32x32, Form-Class C)
#    2-tier wooden balcony herb rack overflowing with lush basil, rosemary, mint
# ==============================================================================
def gen_veranda_herb_rack() -> Path:
    cv = Canvas(2, 2)
    wd = P["wood"]
    cd = P["cedar"]
    fl = P["foliage"]
    gr = P["green"]
    md = P["midori"]
    br = P["brick"]
    cr = P["cream"]
    so = P["soil"]
    pv = P["pavement"]

    # Ground contact shadows under legs (rear legs y=28, front legs y=30)
    cv.rect(4, 28, 28, 29, pv[1])
    cv.hline(3, 29, 30, pv[0])
    cv.px(3, 30, TRANSPARENT)
    cv.px(29, 30, TRANSPARENT)

    # Strict vertical outer frame uprights (x=3..4 and x=27..28, y=7..30 — zero stair notch!)
    cv.vline(3, 7, 30, wd[0])
    cv.vline(4, 7, 29, cd[4])
    cv.vline(27, 7, 29, cd[3])
    cv.vline(28, 7, 30, wd[0])
    # Rear inner support posts (darker depth behind shelves)
    cv.vline(5, 6, 28, wd[1])
    cv.vline(26, 6, 28, wd[1])
    # Rear top safety rail bar
    cv.hline(4, 27, 7, wd[1])
    cv.hline(5, 26, 8, cd[3])

    # Upper Shelf (y=11..14, x=4..27): 3px slatted top + 1px front lip
    cv.rect(4, 11, 27, 13, cd[4])
    cv.hline(5, 26, 11, cd[5])
    cv.hline(5, 26, 12, cd[3])  # slat gap
    cv.hline(5, 26, 13, cd[5])
    cv.hline(4, 27, 14, cd[2])  # 1px front edge
    cv.hline(5, 26, 15, wd[1])  # under-shelf shadow

    # Lower Shelf (y=21..25, x=3..28): 4px slatted top + 1px front rail
    cv.rect(4, 21, 27, 24, cd[4])
    cv.hline(4, 27, 21, cd[5])
    cv.hline(4, 27, 22, cd[2])  # slat gap
    cv.hline(4, 27, 23, cd[5])
    cv.hline(4, 27, 24, cd[6])  # bright front lip
    cv.hline(3, 28, 25, cd[3])  # front apron
    cv.hline(3, 28, 26, wd[1])  # bottom apron outline
    cv.vline(3, 21, 26, wd[0])
    cv.vline(28, 21, 26, wd[0])

    # Legs clearly distinct (rear legs darker ending y=28, front legs brighter ending y=30)
    cv.rect(5, 27, 6, 28, wd[1])
    cv.rect(25, 27, 26, 28, wd[1])
    cv.rect(3, 27, 4, 30, wd[0])
    cv.vline(4, 27, 29, cd[4])
    cv.rect(27, 27, 28, 30, wd[0])
    cv.vline(27, 27, 29, cd[3])

    # --- TOP TIER POTS & OVERFLOWING HERBS ---
    # 1) Left top: Terracotta pot with lush Sweet Basil
    draw_pot(cv, 5, 8, 7, 6, br, so[1])
    basil_pts = [
        (6, 5, fl[4]), (7, 4, fl[5]), (8, 3, fl[6]), (9, 4, fl[5]), (10, 5, fl[3]),
        (5, 6, fl[4]), (6, 6, fl[5]), (7, 5, fl[6]), (8, 5, fl[4]), (9, 5, fl[5]), (10, 6, fl[4]), (11, 6, fl[2]),
        (5, 7, fl[3]), (6, 7, fl[6]), (7, 7, fl[4]), (8, 6, fl[5]), (9, 7, fl[3]), (10, 7, fl[5]), (11, 7, fl[2]),
        (7, 3, fl[5]), (9, 3, fl[4]), (6, 4, fl[4]), (10, 4, fl[3]),
        # Cascading basil leaf over front-left of pot
        (5, 9, fl[5]), (6, 9, fl[3]), (5, 10, fl[3]),
    ]
    for x, y, c in basil_pts:
        # Outline dark foliage behind cluster
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if cv.pix[x + dx, y + dy] == TRANSPARENT:
                cv.px(x + dx, y + dy, fl[1])
    for x, y, c in basil_pts:
        cv.px(x, y, c)

    # 2) Center top: Cream ceramic pot with upright spiky Rosemary sprigs
    draw_pot(cv, 13, 8, 6, 6, cr, so[1])
    rosemary_sprigs = [
        # Left sprig
        (14, 7, md[3]), (13, 6, md[4]), (13, 5, md[5]), (12, 4, md[5]), (12, 3, md[6]),
        # Center tall sprig
        (15, 7, md[2]), (15, 6, md[4]), (15, 5, md[5]), (15, 4, md[4]), (15, 3, md[6]), (15, 2, md[6]),
        (16, 7, md[3]), (16, 6, md[2]), (16, 5, md[4]), (16, 4, md[5]), (16, 3, md[4]),
        # Right sprig
        (17, 7, md[2]), (17, 6, md[4]), (18, 5, md[4]), (18, 4, md[5]), (19, 3, md[4]),
    ]
    for x, y, c in rosemary_sprigs:
        for dx, dy in ((-1, 0), (1, 0), (0, -1)):
            if 0 <= x + dx < 32 and 0 <= y + dy < 32 and cv.pix[x + dx, y + dy] == TRANSPARENT:
                cv.px(x + dx, y + dy, md[1])
    for x, y, c in rosemary_sprigs:
        cv.px(x, y, c)
    # Tiny rosemary lavender-blue blossoms
    cv.px(13, 4, P["blue"][5])
    cv.px(16, 2, P["blue"][5])
    cv.px(18, 6, P["blue"][4])

    # 3) Right top: Terracotta pot with fresh bright Mint
    draw_pot(cv, 20, 8, 7, 6, P["rooftile"], so[1])
    mint_pts = [
        (21, 5, gr[4]), (22, 4, gr[5]), (23, 4, gr[4]), (24, 5, gr[5]), (25, 5, gr[3]),
        (20, 6, gr[4]), (21, 6, gr[5]), (22, 6, gr[3]), (23, 5, gr[5]), (24, 6, gr[4]), (25, 6, gr[4]), (26, 6, gr[2]),
        (21, 7, gr[3]), (22, 7, gr[5]), (23, 7, gr[4]), (24, 7, gr[2]), (25, 7, gr[4]),
        # Trailing mint leaves on right
        (25, 9, gr[4]), (26, 9, gr[3]), (26, 10, gr[2]),
    ]
    for x, y, c in mint_pts:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if cv.pix[x + dx, y + dy] == TRANSPARENT:
                cv.px(x + dx, y + dy, gr[1])
    for x, y, c in mint_pts:
        cv.px(x, y, c)

    # --- LOWER TIER POTS & GARDEN PROPS ---
    # 4) Lower left: Wide terracotta pot with bushy Thyme/Parsley + wooden label tag
    draw_pot(cv, 5, 18, 7, 6, br, so[1])
    thyme_pts = [
        (6, 16, fl[5]), (7, 15, fl[6]), (8, 15, fl[4]), (9, 16, fl[5]), (10, 16, fl[3]),
        (5, 17, fl[4]), (6, 17, fl[6]), (7, 17, fl[3]), (8, 16, fl[5]), (9, 17, fl[4]), (10, 17, fl[3]), (11, 17, fl[2]),
        (6, 18, fl[4]), (8, 18, fl[5]), (9, 18, fl[3]),
    ]
    for x, y, c in thyme_pts:
        for dx, dy in ((-1, 0), (1, 0), (0, -1)):
            if cv.pix[x + dx, y + dy] in (TRANSPARENT, wd[1]):
                cv.px(x + dx, y + dy, fl[1])
    for x, y, c in thyme_pts:
        cv.px(x, y, c)
    # Little white plant label stake
    cv.px(10, 14, cr[6])
    cv.px(11, 14, cr[5])
    cv.px(10, 15, cr[4])

    # 5) Lower center: Sage glazed pot with Purple Basil / Oregano
    draw_pot(cv, 13, 18, 7, 6, md, so[1])
    pbasil_pts = [
        (14, 15, fl[5]), (15, 14, P["maple"][4]), (16, 15, fl[5]), (17, 15, P["maple"][5]), (18, 16, fl[3]),
        (13, 16, fl[4]), (14, 16, P["maple"][4]), (15, 16, fl[6]), (16, 16, fl[4]), (17, 16, fl[5]), (18, 17, fl[3]),
        (14, 17, fl[5]), (15, 17, fl[3]), (16, 17, P["maple"][3]), (17, 17, fl[4]), (19, 17, fl[2]),
        (14, 19, fl[4]), (15, 19, fl[3]),
    ]
    for x, y, c in pbasil_pts:
        for dx, dy in ((-1, 0), (1, 0), (0, -1)):
            if cv.pix[x + dx, y + dy] == TRANSPARENT:
                cv.px(x + dx, y + dy, fl[0])
    for x, y, c in pbasil_pts:
        cv.px(x, y, c)

    # 6) Lower right: Small chive pot + brass/teal plant mister bottle
    draw_pot(cv, 21, 19, 4, 5, br, so[1])
    for x, yh in ((21, 16), (22, 15), (23, 16), (24, 17)):
        cv.vline(x, yh, 19, gr[4] if x <= 22 else gr[3])
        cv.px(x, yh, gr[5])
    # Brass & teal mister spray bottle at x=25..27, y=17..23
    tl = P["teal"]
    yl = P["yellow"]
    cv.rect(25, 20, 27, 23, tl[3])
    cv.vline(25, 20, 23, tl[4])
    cv.vline(27, 20, 23, tl[1])
    cv.hline(25, 27, 23, tl[1])
    cv.px(26, 19, yl[3])
    cv.px(26, 18, yl[5])
    cv.px(25, 18, yl[4])  # spray nozzle tip
    cv.px(27, 19, yl[2])  # trigger

    return cv.save("mo2k-c02-veranda-herb-rack")


# ==============================================================================
# 2. mo2k-c02-hydroponic-grower (2x2 = 32x32, Form-Class B)
#    Modern matte-white indoor hydroponic garden with bright LED light & lettuce
# ==============================================================================
def gen_hydroponic_grower() -> Path:
    cv = Canvas(2, 2)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    fl = P["foliage"]
    gr = P["green"]
    mp = P["maple"]
    pk = P["pink"]
    yl = P["yellow"]
    gl = P["glass"]
    pv = P["pavement"]

    # Ground shadow
    cv.rect(4, 29, 28, 30, pv[1])
    cv.hline(5, 27, 30, pv[0])

    # --- CLASS B BASE: Deep Matte-White Water Reservoir (x=3..28, y=19..29) ---
    # Strict vertical side walls at x=3 and x=28
    cv.box_outline(3, 19, 28, 29, cw[0], wh[4])
    # 5px horizontal top grow-deck plane (y=19..23)
    cv.hline(4, 27, 19, cw[1])
    cv.rect(4, 20, 27, 23, wh[5])
    # Recessed inner grow-tray slot (x=6..25, y=20..22)
    cv.rect(6, 20, 25, 22, cw[2])
    cv.hline(6, 25, 20, cw[1])
    # 1px crisp front top bevel highlight at y=24
    cv.hline(4, 23, 24, wh[6])
    cv.hline(24, 27, 24, wh[5])
    # Vertical front reservoir face (y=25..28)
    cv.rect(4, 25, 19, 28, wh[4])
    cv.rect(20, 25, 27, 28, wh[3])
    cv.hline(4, 27, 28, cw[2])
    # Rounded bottom corners look cleaner
    cv.px(3, 29, TRANSPARENT)
    cv.px(28, 29, TRANSPARENT)
    cv.px(4, 29, cw[0])
    cv.px(27, 29, cw[0])

    # Front reservoir details: illuminated water-level gauge + smart touch control pill
    cv.rect(6, 25, 7, 28, kr[2])
    cv.px(6, 26, gl[6])
    cv.px(7, 26, gl[5])
    cv.px(6, 27, gl[4])
    cv.px(7, 27, gl[3])
    # Smart control panel on right
    cv.rect(20, 26, 25, 27, kr[1])
    cv.px(21, 26, gr[5])  # active grow cycle LED
    cv.px(23, 26, yl[5])  # light timer LED
    cv.px(24, 26, cw[4])

    # --- VERTICAL TELESCOPIC SUPPORT POSTS (x=4..5 and x=26..27, y=6..20) ---
    for px0 in (4, 26):
        cv.vline(px0, 6, 20, st[2])
        cv.vline(px0 + 1, 6, 20, st[5])
    cv.vline(3, 6, 19, cw[0])
    cv.vline(28, 6, 19, cw[0])

    # --- LUSH ILLUMINATED HYDROPONIC LETTUCE HEADS (y=10..22) ---
    # Dark pod collars in deck
    for pod_x in (8, 15, 22):
        cv.rect(pod_x - 1, 20, pod_x + 2, 22, kr[1])

    # Head 1 (Left x=6..12, y=11..21): Bright Butterhead Green Lettuce
    h1 = [
        (8, 12, gr[5]), (9, 11, fl[6]), (10, 12, gr[5]),
        (7, 13, gr[4]), (8, 13, fl[6]), (9, 13, gr[5]), (10, 13, fl[5]), (11, 13, gr[4]),
        (6, 14, gr[4]), (7, 14, gr[5]), (8, 14, gr[3]), (9, 14, fl[6]), (10, 14, gr[4]), (11, 14, gr[3]),
        (6, 15, gr[3]), (7, 15, gr[5]), (8, 15, gr[4]), (9, 15, gr[3]), (10, 15, gr[5]), (11, 15, gr[3]), (12, 15, gr[2]),
        (6, 16, gr[3]), (7, 16, gr[4]), (8, 16, fl[5]), (9, 16, gr[4]), (10, 16, gr[3]), (11, 16, gr[4]), (12, 16, gr[2]),
        (6, 17, gr[2]), (7, 17, gr[4]), (8, 17, gr[3]), (9, 17, gr[5]), (10, 17, gr[4]), (11, 17, gr[2]),
        (7, 18, gr[3]), (8, 18, gr[4]), (9, 18, gr[3]), (10, 18, gr[2]), (11, 18, gr[3]),
        (7, 19, gr[2]), (8, 19, gr[3]), (9, 19, gr[4]), (10, 19, gr[2]),
        (8, 20, gr[3]), (9, 20, gr[2]),
    ]
    for x, y, _ in h1:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if cv.pix[x + dx, y + dy] == TRANSPARENT:
                cv.px(x + dx, y + dy, gr[1])
    for x, y, c in h1:
        cv.px(x, y, c)

    # Head 2 (Center x=12..19, y=10..21): Red-Leaf Oak / Lollo Rosso Lettuce
    h2 = [
        (14, 11, pk[4]), (15, 10, pk[5]), (16, 11, mp[5]), (17, 11, pk[4]),
        (13, 12, mp[4]), (14, 12, fl[6]), (15, 12, mp[5]), (16, 12, fl[6]), (17, 12, mp[4]), (18, 12, mp[3]),
        (13, 13, mp[5]), (14, 13, fl[5]), (15, 13, fl[6]), (16, 13, mp[4]), (17, 13, fl[5]), (18, 13, mp[4]),
        (12, 14, mp[3]), (13, 14, fl[5]), (14, 14, fl[4]), (15, 14, fl[6]), (16, 14, fl[5]), (17, 14, mp[4]), (18, 14, mp[3]),
        (13, 15, mp[4]), (14, 15, fl[5]), (15, 15, fl[4]), (16, 15, fl[5]), (17, 15, fl[4]), (18, 15, mp[2]),
        (13, 16, fl[3]), (14, 16, fl[5]), (15, 16, mp[3]), (16, 16, fl[4]), (17, 16, fl[3]), (18, 16, fl[2]),
        (13, 17, fl[3]), (14, 17, fl[4]), (15, 17, fl[5]), (16, 17, fl[3]), (17, 17, fl[4]),
        (14, 18, fl[3]), (15, 18, fl[4]), (16, 18, fl[3]), (17, 18, fl[2]),
        (14, 19, fl[2]), (15, 19, fl[3]), (16, 19, fl[2]),
        (15, 20, fl[3]), (16, 20, fl[2]),
    ]
    for x, y, _ in h2:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if cv.pix[x + dx, y + dy] == TRANSPARENT:
                cv.px(x + dx, y + dy, mp[1])
    for x, y, c in h2:
        cv.px(x, y, c)

    # Head 3 (Right x=19..25, y=11..21): Crisp Romaine & Baby Greens
    h3 = [
        (21, 11, fl[6]), (22, 11, fl[5]), (24, 12, fl[5]),
        (20, 12, fl[5]), (21, 12, fl[6]), (22, 12, fl[4]), (23, 12, fl[6]), (24, 13, fl[4]),
        (20, 13, fl[4]), (21, 13, fl[5]), (22, 13, fl[6]), (23, 13, fl[5]), (25, 14, fl[3]),
        (19, 14, fl[4]), (20, 14, fl[5]), (21, 14, fl[4]), (22, 14, fl[6]), (23, 14, fl[4]), (24, 14, fl[5]),
        (20, 15, fl[3]), (21, 15, fl[5]), (22, 15, fl[5]), (23, 15, fl[3]), (24, 15, fl[4]), (25, 15, fl[2]),
        (20, 16, fl[4]), (21, 16, fl[4]), (22, 16, fl[5]), (23, 16, fl[4]), (24, 16, fl[3]),
        (20, 17, fl[3]), (21, 17, fl[4]), (22, 17, fl[5]), (23, 17, fl[3]), (24, 17, fl[2]),
        (21, 18, fl[3]), (22, 18, fl[4]), (23, 18, fl[3]),
        (21, 19, fl[2]), (22, 19, fl[4]), (23, 19, fl[2]),
        (22, 20, fl[3]),
    ]
    for x, y, _ in h3:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if cv.pix[x + dx, y + dy] == TRANSPARENT:
                cv.px(x + dx, y + dy, fl[1])
    for x, y, c in h3:
        cv.px(x, y, c)

    # --- CLASS B SLIM LED GROW-LIGHT CANOPY (x=3..28, y=2..7) ---
    cv.hline(4, 27, 2, cw[0])
    cv.px(3, 3, cw[0])
    cv.px(28, 3, cw[0])
    # Slim 2px matte-white top hood surface (y=3..4)
    cv.hline(4, 27, 3, wh[6])
    cv.hline(4, 27, 4, wh[5])
    # Subtle aluminum heat-sink vent slots on hood top
    for vx in (11, 13, 15, 17, 19):
        cv.px(vx, 3, cw[2])
    # 1px brushed silver bezel (y=5)
    cv.hline(3, 28, 5, cw[2])
    cv.px(3, 5, cw[0])
    cv.px(28, 5, cw[0])
    # Glowing full-spectrum LED underside strip (y=6..7)
    cv.vline(3, 4, 6, cw[0])
    cv.vline(28, 4, 6, cw[0])
    for x in range(4, 28):
        if x % 4 == 1:
            cv.px(x, 6, pk[5])   # red/pink grow spectrum LED
        elif x % 4 == 3:
            cv.px(x, 6, yl[5])   # warm sun spectrum LED
        else:
            cv.px(x, 6, wh[6])   # bright white LED
    cv.hline(5, 26, 7, P["cream"][6])
    # Inner glow reflection along inner edges of vertical posts
    cv.vline(6, 8, 12, wh[6])
    cv.px(6, 8, pk[5])

    return cv.save("mo2k-c02-hydroponic-grower")


# ==============================================================================
# 3. mo2k-c02-veranda-bench-box (3x2 = 48x32, Form-Class A)
#    Warm cedar balcony storage bench (6px top plank, outdoor cushion) + watering can
# ==============================================================================
def gen_veranda_bench_box() -> Path:
    cv = Canvas(3, 2)
    cd = P["cedar"]
    wd = P["wood"]
    cr = P["cream"]
    ak = P["aka"]
    st = P["steel"]
    kr = P["kuro"]
    md = P["midori"]
    yl = P["yellow"]
    pv = P["pavement"]

    # --- PART A: Warm Cedar Storage Bench (x=1..33, y=7..29) ---
    # Ground contact shadow
    cv.rect(2, 29, 34, 30, pv[1])
    cv.hline(3, 33, 30, pv[0])

    # Strict vertical left & right side edges (x=1 and x=33, y=7..29) — ZERO trapezoid!
    cv.box_outline(1, 7, 33, 28, wd[0], cd[3])

    # 6px horizontal hinged cedar top plank lid (y=8..13, x=2..32)
    # 3 distinct cedar slats + woodgrain accents
    cv.hline(2, 32, 8, cd[5])
    cv.hline(2, 32, 9, cd[4])
    cv.hline(2, 32, 10, cd[2])  # plank groove 1
    cv.hline(2, 32, 11, cd[5])
    cv.hline(2, 32, 12, cd[4])
    # Crisp 1px bright front bullnose edge at y=13
    cv.hline(2, 23, 13, cd[6])
    cv.hline(24, 32, 13, cd[5])
    # Subtle woodgrain knots on visible right half of top lid (x=18..31)
    for gx, gy in ((20, 8), (24, 9), (29, 8), (22, 11), (27, 12), (30, 11)):
        cv.px(gx, gy, cd[3])
    # Two dark steel rear hinges along y=7..8
    for hx in (7, 26):
        cv.rect(hx, 7, hx + 1, 8, st[2])
        cv.px(hx, 8, st[4])

    # 1px deep overhang lid shadow at y=14
    cv.hline(2, 32, 14, wd[1])
    # Recessed center latch handle (x=16..18, y=14..15)
    cv.rect(16, 14, 18, 15, kr[1])
    cv.hline(16, 18, 15, st[4])

    # Vertical paneled cedar chest front face (y=15..27, x=2..32)
    # Top/bottom rails & vertical stiles
    cv.rect(2, 15, 32, 27, cd[3])
    cv.hline(2, 32, 15, cd[4])
    cv.vline(2, 15, 27, cd[4])
    cv.vline(3, 15, 27, cd[4])
    cv.vline(16, 16, 26, cd[4])
    cv.vline(17, 16, 26, cd[2])
    cv.vline(31, 15, 27, cd[2])
    cv.vline(32, 15, 27, wd[2])
    cv.hline(2, 32, 27, wd[2])

    # Two recessed ventilated louver panels on front (x=5..14 and x=19..29, y=17..25)
    for px1, px2 in ((5, 14), (19, 29)):
        cv.box_outline(px1, 17, px2, 25, wd[1], cd[2])
        for ly in (19, 21, 23):
            cv.hline(px1 + 1, px2 - 1, ly, wd[2])
            cv.hline(px1 + 1, px2 - 1, ly + 1, cd[3])

    # Sturdy corner cedar block feet (y=28..29)
    cv.rect(1, 28, 5, 29, wd[0])
    cv.rect(2, 28, 4, 28, cd[2])
    cv.rect(29, 28, 33, 29, wd[0])
    cv.rect(30, 28, 32, 28, wd[2])
    # Under-bench clearance shadow gap
    cv.hline(6, 28, 28, wd[0])

    # --- Outdoor Woven Cushion resting on left side of bench lid (x=4..15, y=5..11) ---
    # Leaves x=16..32 (17px wide!) of the 6px cedar top completely visible!
    # Cast shadow on bench planks
    cv.hline(5, 16, 12, cd[2])
    cv.vline(16, 7, 11, cd[2])
    # Cushion outline & 3/4 top surface + 2px front bolster thickness
    cv.box_outline(4, 5, 15, 11, ak[1], cr[5])
    cv.px(4, 5, TRANSPARENT)
    cv.px(15, 5, TRANSPARENT)
    cv.px(5, 5, ak[2])
    cv.px(14, 5, ak[2])
    # Plump cushion top (y=6..9)
    cv.rect(5, 6, 14, 8, cr[6])
    cv.hline(5, 14, 9, cr[4])
    # Cushion front 2px thickness (y=10)
    cv.hline(5, 14, 10, cr[3])
    # Woven terracotta resort stripes across cushion top & front edge
    for sx in (7, 10, 13):
        cv.vline(sx, 6, 9, ak[5])
        cv.px(sx, 10, ak[3])

    # --- PART B: Garden Watering Can beside bench (x=35..46, y=15..29, clean 1px gap at x=34!) ---
    cv.rect(38, 29, 46, 30, pv[1])
    cv.hline(39, 45, 30, pv[0])

    # Spout rising on left (x=36..39, y=18..25)
    spout_pts = [
        (39, 25, md[3]), (38, 24, md[4]), (38, 23, md[4]), (37, 22, md[5]),
        (37, 21, md[5]), (36, 20, md[4]),
    ]
    for x, y, _ in spout_pts:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if cv.pix[x + dx, y + dy] == TRANSPARENT:
                cv.px(x + dx, y + dy, md[0])
    for x, y, c in spout_pts:
        cv.px(x, y, c)
    # Clear x=34 separation gap!
    cv.vline(34, 16, 29, TRANSPARENT)
    # Brass rose sprinkler head at tip (x=35..36, y=18..19)
    cv.rect(35, 18, 36, 19, yl[4])
    cv.px(35, 18, yl[5])
    cv.px(36, 19, yl[2])
    cv.px(35, 17, yl[2])

    # Cylindrical sage-green metal body (x=39..45, y=19..28)
    for y in range(20, 29):
        for x in range(39, 46):
            if x in (39, 45) or y == 28:
                cv.px(x, y, md[0])
            elif x == 40:
                cv.px(x, y, md[5])
            elif x in (41, 42):
                cv.px(x, y, md[4])
            elif x == 43:
                cv.px(x, y, md[3])
            else:
                cv.px(x, y, md[2])
    # Brass horizontal band accent
    cv.hline(40, 44, 23, yl[3])
    cv.px(40, 23, yl[5])
    # Elliptical 3/4 top opening (y=18..20)
    cv.hline(40, 44, 18, md[1])
    cv.hline(39, 45, 19, md[5])
    cv.px(39, 19, md[0])
    cv.px(45, 19, md[0])
    cv.hline(41, 43, 19, P["glass"][2])  # water opening inside half-hooded top
    cv.hline(40, 44, 20, md[6])
    # Open arched top handle (y=15..17 with transparent gap at y=17) & right side D-handle
    cv.hline(41, 43, 15, md[0])
    cv.hline(40, 44, 16, md[4])
    cv.px(40, 16, md[0]); cv.px(44, 16, md[0])
    cv.px(40, 17, md[3]); cv.px(44, 17, md[2])
    cv.vline(46, 21, 26, md[3])
    cv.vline(47, 22, 25, md[0])
    cv.px(46, 21, md[0])
    cv.px(46, 26, md[0])

    return cv.save("mo2k-c02-veranda-bench-box")


# ==============================================================================
# 4. mo2k-c02-veranda-bistro-set (2x2 = 32x32, Form-Class C)
#    Compact round folding cafe table + two 3/4 slatted bistro chairs + iced coffee
# ==============================================================================
def gen_veranda_bistro_set() -> Path:
    cv = Canvas(2, 2)
    cd = P["cedar"]
    wd = P["wood"]
    md = P["midori"]
    gl = P["glass"]
    cr = P["cream"]
    wh = P["white"]
    og = P["orange"]
    rd = P["red"]
    st = P["steel"]
    pv = P["pavement"]

    # Floor shadows under 2 chairs and center folding table
    cv.rect(2, 26, 9, 28, pv[1])
    cv.rect(11, 27, 20, 29, pv[1])
    cv.rect(22, 26, 29, 28, pv[1])
    cv.hline(12, 19, 30, pv[0])

    # --- LEFT 3/4 ANGLED SLATTED BISTRO CHAIR (true 3/4 chair: 5px wide angled backrest + 5px deep seat top + 4 offset legs!) ---
    # Rear legs (darker, tucked up at y=25..26)
    cv.vline(2, 20, 26, md[1])
    cv.vline(7, 19, 25, md[1])
    # Front legs (brighter, reaching y=28)
    cv.vline(4, 21, 28, md[4])
    cv.px(4, 28, md[0])
    cv.vline(9, 21, 28, md[3])
    cv.px(9, 28, md[0])
    cv.hline(5, 8, 25, md[1])
    # 3/4 Slatted Seat Top Plane (x=2..9, y=17..21 — generous 4px visible top surface + 1px front lip)
    cv.rect(2, 17, 8, 18, cd[5])
    cv.rect(3, 19, 9, 20, cd[4])
    cv.hline(3, 8, 18, cd[3])   # slat line
    cv.hline(4, 9, 20, cd[6])   # front bullnose highlight
    cv.hline(4, 9, 21, cd[2])   # 1px front seat thickness
    cv.vline(2, 17, 19, wd[1])
    cv.vline(9, 19, 21, wd[1])
    # 3/4 Angled Backrest spanning BOTH posts (outer-rear post x=1, inner-back post x=5, y=9..17)
    cv.vline(1, 10, 18, md[2])
    cv.vline(5, 9, 17, md[3])
    # Two horizontal/angled cedar backrest slats spanning x=1..5 (clearly 3D 3/4 chair back, NOT 2D side profile!)
    cv.hline(2, 5, 9, cd[6])
    cv.rect(1, 10, 5, 11, cd[5])
    cv.px(1, 10, wd[1]); cv.px(5, 11, cd[3])
    cv.hline(2, 5, 13, cd[5])
    cv.hline(1, 5, 14, cd[4])
    cv.px(1, 14, wd[1])

    # --- RIGHT 3/4 ANGLED SLATTED BISTRO CHAIR (facing table, true 3/4 depth) ---
    # Rear legs
    cv.vline(24, 19, 25, md[1])
    cv.vline(29, 20, 26, md[1])
    # Front legs
    cv.vline(22, 21, 28, md[4])
    cv.px(22, 28, md[0])
    cv.vline(27, 21, 28, md[3])
    cv.px(27, 28, md[0])
    cv.hline(23, 26, 25, md[1])
    # 3/4 Slatted Seat Top Plane (x=22..29, y=17..21)
    cv.rect(23, 17, 29, 18, cd[5])
    cv.rect(22, 19, 28, 20, cd[4])
    cv.hline(23, 28, 18, cd[3])
    cv.hline(22, 27, 20, cd[5])
    cv.hline(22, 27, 21, cd[2])
    cv.vline(22, 19, 21, wd[1])
    cv.vline(29, 17, 19, wd[1])
    # 3/4 Angled Backrest spanning BOTH posts (inner-back post x=26, outer-rear post x=30, y=9..17)
    cv.vline(26, 9, 17, md[3])
    cv.vline(30, 10, 18, md[1])
    cv.hline(26, 29, 9, cd[5])
    cv.rect(26, 10, 30, 11, cd[4])
    cv.px(26, 10, cd[6]); cv.px(30, 10, wd[1])
    cv.hline(26, 29, 13, cd[5])
    cv.hline(26, 30, 14, cd[3])
    cv.px(30, 14, wd[1])

    # --- CENTER ROUND FOLDING BISTRO TABLE (x=9..22, y=10..29) ---
    # X-folding slim steel legs under table (y=17..29)
    # Rear cross-frame (darker)
    for i in range(11):
        y = 17 + i
        x_a = 12 + (i * 6) // 10
        x_b = 19 - (i * 6) // 10
        cv.px(x_a, y, md[1])
        cv.px(x_b, y, md[1])
    # Front cross-frame (brighter, reaching y=29)
    for i in range(13):
        y = 17 + i
        x_a = 11 + (i * 8) // 12
        x_b = 20 - (i * 8) // 12
        cv.px(x_a, y, md[4] if x_a <= 15 else md[3])
        cv.px(x_b, y, md[4] if x_b <= 15 else md[3])
    cv.px(15, 23, st[5])  # center pivot rivet
    cv.px(11, 29, md[0])
    cv.px(20, 29, md[0])
    cv.hline(13, 18, 27, md[1])  # rear foot bar

    # Elliptical 3/4 Round Bistro Tabletop (cx=15.5, cy=13, rx=6.5, ry=3.3 -> x=9..22, y=10..16)
    # 1px front rim thickness at y+1 first
    cv.ellipse_fill(15.5, 14.0, 6.6, 3.1, wd[1])
    cv.ellipse_fill(15.5, 13.7, 6.2, 2.7, cd[2])
    # Top slatted wood surface
    cv.ellipse_fill(15.5, 12.8, 6.6, 3.0, wd[1])
    cv.ellipse_fill(15.5, 12.8, 5.9, 2.4, cd[5])
    # Slat lines & top-left sunny highlight on round wood tabletop
    cv.hline(11, 20, 11, cd[6])
    cv.hline(10, 21, 13, cd[3])
    cv.hline(11, 19, 14, cd[5])

    # --- CAFE PROPS ON TABLETOP: Iced Coffee + Croissant Saucer ---
    # 1) Tall glass of Iced Latte (x=12..14, y=6..13) + red straw
    cv.px(14, 5, rd[4])
    cv.px(13, 6, rd[4])
    cv.hline(12, 14, 7, gl[6])   # glass rim
    cv.hline(12, 14, 8, cr[6])   # cold foam / ice cubes
    cv.px(12, 9, gl[5])
    cv.px(13, 9, cr[4])          # milk swirl
    cv.px(14, 9, wd[3])
    cv.rect(12, 10, 14, 12, wd[2])  # espresso bottom
    cv.px(12, 10, wd[4])            # ice highlight
    cv.px(12, 11, gl[4])
    cv.hline(12, 14, 12, wd[1])
    cv.hline(13, 15, 13, cd[2])     # cup coaster shadow

    # 2) Small white saucer + golden pastry (x=16..20, y=11..13)
    cv.hline(16, 20, 12, wh[5])
    cv.hline(17, 19, 13, wh[3])
    cv.px(17, 11, og[5])
    cv.px(18, 11, og[4])
    cv.px(19, 12, og[3])

    return cv.save("mo2k-c02-veranda-bistro-set")


# ==============================================================================
# 5. mo2k-c02-kitchen-cart-narrow (1x2 = 16x32, Form-Class C)
#    Ultra-slim white rolling 4-tier kitchen gap trolley with sauces, spices, foil
# ==============================================================================
def gen_kitchen_cart_narrow() -> Path:
    cv = Canvas(1, 2)
    wh = P["white"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    dw = P["darkwood"]
    rd = P["red"]
    og = P["orange"]
    yl = P["yellow"]
    fl = P["foliage"]
    bl = P["blue"]
    st = P["steel"]
    cr = P["cream"]
    tl = P["teal"]
    pv = P["pavement"]

    # Ground shadow & 4 slim rolling casters (y=29..30)
    cv.hline(3, 12, 30, pv[1])
    # Rear wheels tucked higher (y=28..29), front wheels at y=29..30
    cv.rect(3, 29, 4, 30, kr[1])
    cv.px(3, 29, kr[3])
    cv.rect(11, 29, 12, 30, kr[1])
    cv.px(11, 29, kr[2])

    # Strict vertical side frame columns (x=2..3 left, x=12..13 right, y=2..28) — ZERO trapezoid!
    cv.vline(2, 2, 28, cw[0])
    cv.vline(3, 2, 28, wh[6])
    cv.vline(12, 2, 28, wh[4])
    cv.vline(13, 2, 28, cw[0])

    # Top arched pull-handle bar (y=1..2)
    cv.hline(3, 12, 1, cw[0])
    cv.hline(3, 12, 2, wh[6])
    cv.px(12, 2, wh[4])
    cv.hline(4, 11, 3, cw[2])

    # --- TIER 1 (y=4..8): Spice Jars + Basket Rim ---
    cv.rect(4, 5, 11, 6, cw[1])  # inner back shadow of basket
    # 3 spice jars: paprika (red), basil flakes (green), turmeric/garlic (yellow)
    # Jar 1 (x=4..5)
    cv.px(4, 3, rd[4]); cv.px(5, 3, rd[3])
    cv.rect(4, 4, 5, 6, rd[4]); cv.px(4, 5, cr[6])
    # Jar 2 (x=7..8)
    cv.px(7, 3, kr[2]); cv.px(8, 3, kr[1])
    cv.rect(7, 4, 8, 6, fl[4]); cv.px(7, 5, fl[6])
    # Jar 3 (x=10..11)
    cv.px(10, 3, st[5]); cv.px(11, 3, st[3])
    cv.rect(10, 4, 11, 6, yl[4]); cv.px(10, 5, yl[5])
    # Tier 1 Front White Basket Rim (y=7..8)
    cv.hline(3, 12, 7, wh[6]); cv.px(11, 7, wh[4]); cv.px(12, 7, wh[3])
    cv.hline(3, 12, 8, cw[3]); cv.hline(4, 11, 9, cw[0])

    # --- TIER 2 (y=10..15): Soy Sauce, Sesame Oil, Salt Grinder ---
    cv.rect(4, 11, 11, 13, cw[1])
    # Korean Soy Sauce bottle (x=4..6, y=9..13)
    cv.px(5, 9, rd[4])  # red spout cap
    cv.rect(4, 10, 6, 13, dw[1])
    cv.vline(4, 10, 13, dw[3])
    cv.px(5, 11, cr[6]); cv.px(5, 12, rd[4])  # label
    # Amber Sesame Oil bottle (x=7..9, y=10..13)
    cv.px(8, 9, yl[4])
    cv.rect(7, 10, 9, 13, og[3])
    cv.vline(7, 10, 13, og[4])
    cv.px(8, 11, yl[5])
    # Salt mill (x=10..11, y=10..13)
    cv.px(10, 10, st[5]); cv.px(11, 10, st[3])
    cv.rect(10, 11, 11, 13, wh[5])
    # Tier 2 Front White Basket Rim (y=14..15)
    cv.hline(3, 12, 14, wh[6]); cv.px(11, 14, wh[4]); cv.px(12, 14, wh[3])
    cv.hline(3, 12, 15, cw[3]); cv.hline(4, 11, 16, cw[0])

    # --- TIER 3 (y=17..22): Aluminum Foil, Cling Wrap & Herb Oil ---
    cv.rect(4, 18, 11, 20, cw[1])
    # Blue Aluminum Foil box (x=4..6, y=16..20)
    cv.rect(4, 16, 6, 20, bl[4])
    cv.vline(4, 16, 20, bl[5])
    cv.hline(4, 6, 18, st[6])  # silver cutter stripe
    # Yellow/Red Cling Wrap box (x=7..9, y=17..20)
    cv.rect(7, 17, 9, 20, yl[4])
    cv.vline(7, 17, 20, yl[5])
    cv.hline(7, 9, 18, rd[4])
    # Small olive oil cruet (x=10..11, y=17..20)
    cv.px(10, 17, st[5])
    cv.rect(10, 18, 11, 20, P["moss"][4])
    # Tier 3 Front White Basket Rim (y=21..22)
    cv.hline(3, 12, 21, wh[6]); cv.px(11, 21, wh[4]); cv.px(12, 21, wh[3])
    cv.hline(3, 12, 22, cw[3]); cv.hline(4, 11, 23, cw[0])

    # --- TIER 4 (y=24..28): Bottom Deep Bin with Oil Jug & Stock Carton ---
    cv.rect(4, 24, 7, 26, yl[4])
    cv.px(4, 24, yl[5]); cv.px(5, 23, rd[3])
    cv.rect(8, 24, 11, 26, cr[5])
    cv.hline(8, 11, 24, tl[4])
    # Deeper bottom basket front (y=26..28)
    cv.hline(3, 12, 26, wh[6]); cv.px(11, 26, wh[4]); cv.px(12, 26, wh[3])
    cv.hline(3, 12, 27, wh[4]); cv.px(11, 27, wh[3]); cv.px(12, 27, cw[2])
    cv.hline(3, 12, 28, cw[0])

    return cv.save("mo2k-c02-kitchen-cart-narrow")


# ==============================================================================
# 6. mo2k-c02-sink-mat-board (2x1 = 32x16, Form-Class A)
#    Flat floor-layer cushioned geometric beige-and-terracotta anti-fatigue mat
# ==============================================================================
def gen_sink_mat_board() -> Path:
    cv = Canvas(2, 1)
    cr = P["cream"]
    kn = P["kinari"]
    ak = P["aka"]
    sn = P["stone"]
    cd = P["cedar"]

    # Rounded-corner cushioned anti-fatigue floor mat (x=1..30, y=2..14)
    # Strict vertical side walls at x=1 and x=30 (y=4..12)
    # Contact floor shadow at y=14
    cv.hline(2, 29, 14, sn[0])

    # Outer outline of cushioned mat
    cv.hline(3, 28, 2, sn[1])
    cv.px(2, 3, sn[1]); cv.px(29, 3, sn[1])
    cv.vline(1, 4, 12, sn[1])
    cv.vline(30, 4, 12, sn[1])
    cv.px(2, 13, sn[0]); cv.px(29, 13, sn[0])
    cv.hline(3, 28, 13, sn[0])

    # 3/4 Cushioned Memory-Foam Front Bevel Thickness (y=11..12)
    cv.hline(2, 29, 12, ak[2])
    cv.hline(3, 28, 11, ak[4])  # front bevel ridge

    # Top Horizontal Cushioned Surface (x=2..29, y=3..10 — 8px tall horizontal top)
    # Terracotta woven frame border
    cv.rect(2, 3, 29, 10, ak[4])
    cv.hline(3, 28, 3, ak[5])   # top-lit inner bevel
    cv.vline(2, 4, 10, ak[5])

    # Inner Geometric Beige/Oatmeal Cushioned Field (x=4..21, y=4..9)
    cv.rect(4, 4, 21, 9, cr[4])
    cv.hline(4, 21, 4, cr[5])
    cv.hline(4, 21, 9, kn[2])

    # Crisp Modern Terracotta & Cream Geometric Chevron-Trellis Pattern (no eye-circles!)
    for x in range(5, 21):
        # Zigzag chevron trellis across y=5..8
        phase = (x - 5) % 6
        if phase in (0, 5):
            cv.px(x, 5, ak[4])
            cv.px(x, 8, ak[3])
        elif phase in (1, 4):
            cv.px(x, 6, ak[5])
            cv.px(x, 7, ak[4])
        else:
            # Diamond cream highlight center + warm stone accent
            cv.px(x, 5, cr[6])
            cv.px(x, 6, sn[3])
            cv.px(x, 7, sn[3])
            cv.px(x, 8, cr[5])

    # Right Integrated Ergonomic Footrest / Acupressure Bolster Pad (x=22..28, y=4..10)
    cv.vline(22, 4, 10, sn[2])
    cv.rect(23, 4, 28, 9, cd[3])
    # Raised 3D ribbed massage bolster cylinder on footrest zone
    cv.hline(23, 28, 4, sn[1])
    cv.hline(23, 28, 5, cd[6])  # bright top ridge of bolster
    cv.hline(23, 28, 6, cd[5])
    cv.hline(23, 28, 7, cd[4])
    cv.hline(23, 28, 8, cd[2])  # underside curve shadow of bolster
    cv.hline(23, 28, 9, ak[3])
    # Acupressure dimple dots along bolster
    for dx in (24, 26, 28):
        cv.px(dx, 6, cd[3])
    cv.hline(23, 28, 11, cd[3])
    cv.hline(23, 28, 12, cd[1])

    return cv.save("mo2k-c02-sink-mat-board")


# ==============================================================================
# 7. mo2k-c02-coffee-capsule-rack (1x1 = 16x16, Form-Class C)
#    Rotating chrome capsule rack with colorful espresso pods + wooden 4-mug tree
# ==============================================================================
def gen_coffee_capsule_rack() -> Path:
    cv = Canvas(1, 1)
    st = P["steel"]
    cd = P["cedar"]
    wd = P["wood"]
    rd = P["red"]
    yl = P["yellow"]
    tl = P["teal"]
    bl = P["blue"]
    cr = P["cream"]
    ak = P["aka"]
    md = P["midori"]
    gl = P["glass"]
    pv = P["pavement"]

    # Subtle contact shadows
    cv.hline(1, 7, 14, pv[1])
    cv.hline(9, 14, 14, pv[1])

    # --- LEFT (x=1..7, y=1..14): Rotating Chrome Espresso Capsule Tower ---
    # Top chrome loop handle (x=3..5, y=1..2)
    cv.hline(3, 5, 1, st[5])
    cv.px(3, 1, st[3])
    cv.px(3, 2, st[4]); cv.px(5, 2, st[2])
    # Turntable circular chrome base (x=1..7, y=13..14)
    cv.hline(2, 6, 13, st[5])
    cv.px(1, 13, st[2]); cv.px(7, 13, st[1])
    cv.hline(2, 6, 14, st[1])
    # Wire frame rails & central chrome spine
    cv.vline(1, 3, 12, st[1])
    cv.vline(4, 3, 12, st[5])
    cv.vline(7, 3, 12, st[1])
    cv.hline(2, 6, 3, st[4])

    # Stacked colorful espresso pods in left track (x=2..3) & right track (x=5..6)
    pod_rows = [
        (4, rd[5], rd[3]),   # Lungo Red
        (6, yl[5], yl[3]),   # Volluto Gold
        (8, tl[5], tl[3]),   # Mint/Stockholm Teal
        (10, bl[5], bl[3]),  # Dharkan Cobalt Blue
        (12, P["maple"][5], P["maple"][3]),  # Ristretto Burgundy
    ]
    for py, c_hi, c_sh in pod_rows:
        # Left column pod
        cv.px(2, py, c_hi); cv.px(3, py, c_sh)
        cv.px(2, py - 1, st[6] if py == 4 else st[3])  # foil rim glint
        # Right column pod
        cv.px(5, py, c_hi); cv.px(6, py, c_sh)
        if py + 1 <= 12:
            cv.px(2, py + 1, st[2]); cv.px(3, py + 1, st[1])
            cv.px(5, py + 1, st[2]); cv.px(6, py + 1, st[1])

    # --- RIGHT (x=8..15, y=1..14): Wooden 4-Mug Tree ---
    # Turned wooden disc base (x=9..14, y=13..14)
    cv.hline(10, 13, 13, cd[5])
    cv.px(9, 13, cd[3]); cv.px(14, 13, cd[2])
    cv.hline(9, 14, 14, wd[1])
    # Central wooden post (x=11..12, y=1..12)
    cv.vline(11, 2, 12, cd[5])
    cv.vline(12, 2, 12, cd[3])
    cv.px(11, 1, cd[6]); cv.px(12, 1, cd[4])  # rounded top finial

    # Pegs & 4 Hanging Ceramic Mugs
    # 1) Upper-left Cream Mug (x=8..10, y=3..6)
    cv.px(10, 3, cd[4])  # peg
    cv.rect(8, 4, 10, 6, cr[5])
    cv.vline(8, 4, 6, cr[6])
    cv.hline(8, 10, 6, cr[2])
    cv.px(9, 4, wd[2])   # mug interior rim

    # 2) Upper-right Coral/Terracotta Mug (x=13..15, y=4..7)
    cv.px(13, 4, cd[3])  # peg
    cv.rect(13, 5, 15, 7, ak[4])
    cv.vline(13, 5, 7, ak[5])
    cv.hline(13, 15, 7, ak[2])
    cv.px(14, 5, ak[1])

    # 3) Lower-left Sage-Mint Mug (x=8..10, y=8..11)
    cv.px(10, 8, cd[4])
    cv.rect(8, 9, 10, 11, md[5])
    cv.vline(8, 9, 11, md[6])
    cv.hline(8, 10, 11, md[2])
    cv.px(9, 9, md[1])

    # 4) Lower-right Sky-Blue Mug (x=13..15, y=9..12)
    cv.px(13, 9, cd[3])
    cv.rect(13, 10, 15, 12, gl[5])
    cv.vline(13, 10, 12, gl[6])
    cv.hline(13, 15, 12, gl[2])
    cv.px(14, 10, gl[1])

    return cv.save("mo2k-c02-coffee-capsule-rack")


# ==============================================================================
# 8. mo2k-c02-dish-towel-rack (1x1 = 16x16, Form-Class C)
#    Stainless countertop bar rack draping checkered dish towels & pink gloves
# ==============================================================================
def gen_dish_towel_rack() -> Path:
    cv = Canvas(1, 1)
    st = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    bl = P["blue"]
    pk = P["pink"]
    pv = P["pavement"]

    # Weighted stainless steel rectangular base (x=1..14, y=13..14)
    cv.hline(2, 13, 15, pv[1])
    cv.rect(2, 13, 13, 13, st[5])
    cv.hline(2, 8, 13, st[6])
    cv.hline(1, 14, 14, st[1])
    cv.px(1, 13, st[2]); cv.px(14, 13, st[1])

    # Twin stepped horizontal stainless bars + vertical side posts (strictly vertical x=2 and x=13)
    # Rear taller bar (y=2, posts at x=3 and x=12)
    cv.hline(2, 13, 2, st[5])
    cv.px(2, 2, st[2]); cv.px(13, 2, st[2])
    # Front bar (y=4)
    cv.hline(1, 14, 4, st[6])
    cv.px(1, 4, st[2]); cv.px(14, 4, st[2])
    # Vertical posts on left (x=1..2) and right (x=13..14)
    cv.vline(2, 2, 13, st[3])
    cv.vline(1, 4, 13, st[4])
    cv.vline(13, 2, 13, st[2])
    cv.vline(14, 4, 13, st[1])

    # --- LEFT (x=3..8, y=2..11): Folded Blue-and-White Gingham Checkered Dish Towel ---
    # Back towel peek on rear bar (x=4..8, y=2..3)
    cv.hline(4, 8, 2, wh[6])
    cv.px(5, 2, bl[4]); cv.px(7, 2, bl[4])
    cv.hline(4, 8, 3, cw[3])
    # Main front checkered dish towel draped over y=4 bar (x=3..8, y=4..11)
    for y in range(4, 12):
        for x in range(3, 9):
            if x == 3 or x == 8:
                # Soft cloth edge outline
                is_blue = ((x + y) % 2 == 0)
                cv.px(x, y, bl[2] if is_blue else cw[1])
            else:
                gx = (x - 3) % 2
                gy = (y - 4) % 2
                if gx == 0 and gy == 0:
                    cv.px(x, y, wh[6])
                elif gx == 1 and gy == 1:
                    cv.px(x, y, bl[4])
                else:
                    cv.px(x, y, bl[5])
    # Top fold highlight over bar & bottom hem fringe
    cv.px(4, 4, wh[6]); cv.px(6, 4, wh[6])
    cv.hline(4, 7, 11, bl[3])
    cv.px(5, 11, wh[5]); cv.px(7, 11, wh[5])

    # --- RIGHT (x=9..13, y=2..12): Pair of Iconic Pink Kitchen Rubber Gloves ---
    # Rear glove draped over rear bar y=2..3 (x=11..13)
    cv.hline(11, 12, 2, pk[4])
    cv.vline(11, 3, 10, pk[2])
    cv.vline(12, 3, 11, pk[3])
    cv.vline(13, 3, 10, pk[0])
    cv.px(11, 11, pk[1]); cv.px(12, 11, pk[2])
    # Front pink rubber glove draped over front bar y=4 (x=9..11, y=4..12)
    cv.rect(9, 4, 11, 10, pk[4])
    cv.vline(9, 4, 11, pk[1])
    cv.vline(11, 5, 11, pk[1])   # crisp separation crease between front & rear glove!
    cv.hline(9, 11, 4, pk[5])    # bright folded cuff over bar
    cv.vline(10, 5, 10, pk[5])   # glossy rubber sheen
    # Distinct glove thumb & fingers hanging at bottom (y=10..12)
    cv.px(8, 9, pk[3]); cv.px(8, 10, pk[1])    # thumb sticking out left
    cv.px(9, 11, pk[4]); cv.px(9, 12, pk[1])   # index/middle finger
    cv.px(10, 11, pk[3]); cv.px(10, 12, pk[0]) # ring/pinky finger

    return cv.save("mo2k-c02-dish-towel-rack")


# ==============================================================================
# 9. mo2k-c02-air-fryer-oven (1x1 = 16x16, Form-Class A)
#    Brushed stainless countertop rotisserie air-fryer oven with glowing window
# ==============================================================================
def gen_air_fryer_oven() -> Path:
    cv = Canvas(1, 1)
    st = P["steel"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    og = P["orange"]
    yl = P["yellow"]
    rd = P["red"]
    tl = P["teal"]
    pv = P["pavement"]

    # Ground shadow & non-slip dark rubber feet (y=14)
    cv.hline(2, 13, 14, pv[1])
    cv.rect(2, 14, 3, 14, kr[0])
    cv.rect(12, 14, 13, 14, kr[0])

    # Outer chassis box (x=1..14, y=1..13) — STRICT vertical sides at x=1 and x=14!
    cv.box_outline(1, 1, 14, 13, st[0], st[4])

    # --- CLASS A 4px Horizontal Top Plane (y=2..5, x=2..13) ---
    cv.hline(2, 13, 2, st[4])
    cv.hline(2, 13, 3, st[5])
    cv.hline(2, 13, 4, st[4])
    # Subtle brushed sheen diagonal on top + rear exhaust vent slots
    cv.hline(3, 7, 2, st[5])
    cv.hline(4, 9, 3, st[6])
    for vx in (9, 11, 12):
        cv.px(vx, 2, st[2])
    # Crisp 1px bright front bevel edge at y=5
    cv.hline(2, 10, 5, cw[5])
    cv.hline(11, 13, 5, st[5])

    # 1px top overhang shadow / door seam at y=6
    cv.hline(2, 13, 6, st[1])

    # --- VERTICAL FRONT FACE (y=6..13) ---
    # Left section (x=2..10, y=6..12): Pull-down Glass Oven Door
    cv.rect(2, 7, 10, 12, st[4])
    cv.vline(2, 7, 12, st[5])
    # Brushed chrome handle bar at y=6..7
    cv.hline(3, 9, 6, st[6])
    cv.px(3, 6, st[3]); cv.px(9, 6, st[3])
    # Dark glass window frame (x=3..9, y=7..12)
    cv.rect(3, 7, 9, 12, kr[1])
    # Warm glowing oven interior (x=4..8, y=8..11) with rotisserie roast!
    cv.rect(4, 8, 8, 11, og[3])
    cv.hline(4, 8, 8, rd[4])      # glowing upper heating element
    cv.px(5, 8, og[5]); cv.px(7, 8, og[5])
    # Golden roast chicken / basket on rotisserie spit in center
    cv.hline(4, 8, 10, kr[2])     # spit rod / rack line
    cv.rect(5, 9, 7, 10, og[4])
    cv.px(5, 9, yl[5])            # crispy golden highlight
    cv.px(6, 9, og[5])
    cv.px(6, 10, P["brick"][4])
    cv.hline(4, 8, 11, yl[4])     # warm bottom cavity glow

    # Right section (x=11..13, y=6..12): Digital Touch & Dial Control Column
    cv.rect(11, 6, 13, 12, kr[0])
    # Cyan/teal LED digital timer display
    cv.px(11, 7, tl[5]); cv.px(12, 7, tl[4])
    cv.px(11, 8, rd[4])           # heat indicator dot
    # Two brushed silver rotary knobs
    cv.px(12, 10, st[6]); cv.px(13, 10, st[3])
    cv.px(12, 12, st[5]); cv.px(13, 12, st[2])

    return cv.save("mo2k-c02-air-fryer-oven")


# ==============================================================================
# 10. mo2k-c02-kitchen-scale-bowl (1x1 = 16x16, Form-Class B)
#     Sleek white digital scale topped with stainless bowl, flour jar & rolling pin
# ==============================================================================
def gen_kitchen_scale_bowl() -> Path:
    cv = Canvas(1, 1)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    tl = P["teal"]
    gl = P["glass"]
    cr = P["cream"]
    cd = P["cedar"]
    wd = P["wood"]
    pv = P["pavement"]

    # --- 1) Background-Right: Clear Glass Flour Canister Jar (x=10..14, y=1..11) ---
    # Airtight wooden lid (y=1..3)
    cv.hline(11, 13, 1, wd[1])
    cv.hline(10, 14, 2, cd[5])
    cv.px(10, 2, wd[1]); cv.px(14, 2, wd[1])
    cv.hline(10, 14, 3, cd[3])
    cv.px(11, 2, cd[6])
    # Glass jar walls & creamy flour fill (y=4..11)
    cv.rect(10, 4, 14, 10, gl[3])
    cv.vline(10, 4, 10, gl[2])
    cv.vline(14, 4, 10, gl[1])
    cv.vline(11, 4, 6, gl[6])     # glass specular highlight
    # Flour inside lower half of jar (y=6..10)
    cv.rect(11, 6, 13, 10, cr[6])
    cv.vline(13, 7, 10, cr[4])
    cv.hline(10, 14, 11, gl[1])

    # --- 2) Midground-Left: Sleek Matte-White Digital Kitchen Scale (x=1..10, y=9..13) ---
    cv.hline(2, 9, 13, cw[0])
    # Slim scale platform (3px visible top plane y=9..11 + 1px front LCD bezel y=12)
    cv.rect(1, 9, 10, 12, cw[0])
    cv.rect(2, 9, 9, 11, wh[5])
    cv.hline(2, 9, 11, wh[6])     # crisp bright front edge
    cv.hline(2, 9, 12, cw[3])     # front bezel
    # Glowing digital weight LCD screen (x=4..7, y=12)
    cv.rect(4, 12, 7, 12, kr[0])
    cv.px(5, 12, tl[5]); cv.px(6, 12, tl[4])

    # --- 3) On Scale: Brushed Stainless Mixing Bowl mounded with Flour (x=2..9, y=3..10) ---
    # Bowl curved exterior body (y=6..10)
    for y, (xL, xR) in ((6, (2, 9)), (7, (2, 9)), (8, (2, 9)), (9, (3, 8)), (10, (4, 7))):
        for x in range(xL, xR + 1):
            if x == xL or x == xR or y == 10:
                cv.px(x, y, st[1])
            elif x <= xL + 1:
                cv.px(x, y, st[6])
            elif x <= xL + 3:
                cv.px(x, y, st[4])
            else:
                cv.px(x, y, st[2])
    # Elliptical 3/4 bowl rim (x=2..9, y=4..6) + fluffy flour mound inside!
    cv.hline(3, 8, 3, cw[1])
    cv.hline(2, 9, 4, st[3])
    cv.px(2, 4, st[1]); cv.px(9, 4, st[1])
    # Fluffy white flour mound rising inside bowl (x=3..8, y=3..5)
    cv.hline(4, 7, 3, wh[6])
    cv.hline(3, 8, 4, wh[6])
    cv.px(7, 4, cr[5]); cv.px(8, 4, cr[4])
    cv.hline(3, 8, 5, cr[5])
    cv.px(4, 5, wh[6]); cv.px(5, 5, wh[6])
    # Front metallic rim lip of bowl at y=6
    cv.hline(3, 8, 6, st[5])
    cv.px(4, 6, st[6])

    # --- 4) Foreground: Classic Wooden Rolling Pin (x=5..15, y=13..15) ---
    cv.hline(6, 14, 15, pv[1])
    # Left & right narrow turned handles
    cv.px(5, 14, wd[2]); cv.px(6, 14, cd[4])
    cv.px(14, 14, cd[3]); cv.px(15, 14, wd[1])
    # Main wooden rolling cylinder (x=7..13, y=13..14)
    cv.hline(7, 13, 13, cd[5])
    cv.px(8, 13, cd[6]); cv.px(9, 13, cd[6])
    cv.px(7, 13, wd[2]); cv.px(13, 13, wd[2])
    cv.hline(7, 13, 14, cd[3])
    cv.px(7, 14, wd[1]); cv.px(13, 14, wd[1])

    return cv.save("mo2k-c02-kitchen-scale-bowl")


def build_preview_4x(paths: list[Path]) -> None:
    """Render clean 4x visual inspection sheet with dark & light backdrops + 16px tile bounds."""
    scale = 4
    cols = 5
    rows = 2
    cell_w = 56 * scale
    cell_h = 44 * scale
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (34, 34, 46, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, p in enumerate(paths):
        im = Image.open(p).convert("RGBA")
        c = idx % cols
        r = idx // cols
        ox = c * cell_w
        oy = r * cell_h

        # Subtle card frame
        draw.rectangle([ox + 4, oy + 4, ox + cell_w - 5, oy + cell_h - 5], fill=(46, 46, 60, 255), outline=(82, 82, 102, 255))
        # Split backdrop: left/top dark checker, right strip light stone test
        up = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        sx = ox + (cell_w - up.width) // 2
        sy = oy + 26 + (cell_h - 32 - up.height) // 2

        # Draw 16px grid bounding box behind sprite
        for ty in range(0, im.height, 16):
            for tx in range(0, im.width, 16):
                gx = sx + tx * scale
                gy = sy + ty * scale
                bg = (58, 58, 74, 255) if ((tx // 16 + ty // 16) % 2 == 0) else (50, 50, 64, 255)
                draw.rectangle([gx, gy, gx + 16 * scale - 1, gy + 16 * scale - 1], fill=bg)

        sheet.alpha_composite(up, (sx, sy))
        label = p.stem.replace("mo2k-c02-", "")
        draw.text((ox + 10, oy + 8), f"{idx + 1}. {label} ({im.width}x{im.height})", fill=(230, 228, 216, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    generators = [
        gen_veranda_herb_rack,
        gen_hydroponic_grower,
        gen_veranda_bench_box,
        gen_veranda_bistro_set,
        gen_kitchen_cart_narrow,
        gen_sink_mat_board,
        gen_coffee_capsule_rack,
        gen_dish_towel_rack,
        gen_air_fryer_oven,
        gen_kitchen_scale_bowl,
    ]
    paths = [fn() for fn in generators]
    build_preview_4x(paths)
    print(f"Generated {len(paths)} sprites into {PIECES_DIR} and preview {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
