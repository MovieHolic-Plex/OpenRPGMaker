#!/usr/bin/env python3
"""Worker A04 — wasteland-ruins Terrains, Settlement Buildings & Road Ruin Structures (19 pieces).

Carbon Medium 1-Pass (`object-gen-v2`) pixel-art generator locked strictly to `fable-city.json`.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _pal import TRANSPARENT, Canvas, c, verify_and_publish  # noqa: E402

THEME_SLUG = "wasteland-ruins"
WORKER_ID = "a04"


# ---------------------------------------------------------------------------
# Shared wasteland pixel-art helpers
# ---------------------------------------------------------------------------


def _hash2(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFFFF


def tpx(cv: Canvas, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    """Toroidal modulo pixel write for seamless 64x64 ground terrains."""
    cv.px(x % cv.w, y % cv.h, col)


def tblob(cv: Canvas, cx: int, cy: int, rx: int, ry: int, col: tuple[int, int, int, int]) -> None:
    """Toroidally wrapped elliptical cluster for low-contrast terrains."""
    for dy in range(-ry - 1, ry + 2):
        for dx in range(-rx - 1, rx + 2):
            if (dx / max(1.0, rx)) ** 2 + (dy / max(1.0, ry)) ** 2 <= 1.0:
                tpx(cv, cx + dx, cy + dy, col)


def corrugated_wall(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "steel",
    dark_i: int = 1,
    mid_i: int = 3,
    hi_i: int = 4,
    period: int = 4,
) -> None:
    """Vertical corrugated sheet-metal siding with top highlight & base grime."""
    for y in range(y0, y1):
        for x in range(x0, x1):
            ph = (x - x0) % period
            if ph == 0:
                ci = dark_i
            elif ph == 1:
                ci = hi_i if (y - y0) < (y1 - y0) - 4 else mid_i
            elif ph == 2:
                ci = mid_i
            else:
                ci = max(0, mid_i - 1)
            if y == y0:
                ci = min(hi_i + 1, 6)
            elif y >= y1 - 2:
                ci = dark_i
            cv.px(x, y, c(ramp, ci))


def rust_patch(cv: Canvas, cx: int, cy: int, rx: int, ry: int, seed: int = 1) -> None:
    """Clustered oxidized rust stain (`brick[2..4]`) that respects existing opaque pixels."""
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            x, y = cx + dx, cy + dy
            if cv.get(x, y)[3] == 0:
                continue
            d2 = (dx / max(1.0, rx)) ** 2 + (dy / max(1.0, ry)) ** 2
            h = (_hash2(x, y, seed) % 100) / 100.0
            if d2 <= 0.45:
                cv.px(x, y, c("brick", 2 if dy > 0 else 3))
            elif d2 <= 0.95 and h < 0.72:
                cv.px(x, y, c("brick", 3 if h < 0.4 else 4))
    # Vertical rust drip streak
    drip_len = ry + 2 + (seed % 4)
    for dy in range(0, drip_len):
        if cv.get(cx, cy + dy)[3] != 0:
            cv.px(cx, cy + dy, c("brick", 2 if dy < drip_len - 1 else 3))


def salvage_plate(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "steel",
    base_i: int = 3,
) -> None:
    """Welded scrap metal patch with corner rivets and material-ramp border."""
    cv.outline_box(
        x0,
        y0,
        x1,
        y1,
        fill=c(ramp, base_i),
        border=c(ramp, max(0, base_i - 2)),
        hi=c(ramp, min(6, base_i + 1)),
        sh=c(ramp, max(0, base_i - 1)),
    )
    riv = c(ramp, min(6, base_i + 2))
    for rx, ry in ((x0 + 1, y0 + 1), (x1 - 2, y0 + 1), (x0 + 1, y1 - 2), (x1 - 2, y1 - 2)):
        cv.px(rx, ry, riv)


def hazard_stripes(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    stripe_w: int = 4,
) -> None:
    """Diagonal yellow-and-dark-kuro industrial hazard chevron band."""
    for y in range(y0, y1):
        for x in range(x0, x1):
            band = ((x - x0) + (y - y0)) // stripe_w
            if band % 2 == 0:
                col = c("yellow", 4 if y == y0 else 3)
            else:
                col = c("kuro", 1 if y > y0 else 2)
            cv.px(x, y, col)


def sandbag_row(
    cv: Canvas,
    x0: int,
    y0: int,
    count: int,
    bag_w: int = 9,
    bag_h: int = 4,
    stagger: int = 0,
    ramp: str = "straw",
) -> None:
    """Row of plump 3/4 burlap sandbags with upper-left highlight and seam shadows."""
    for i in range(count):
        bx = x0 + stagger + i * (bag_w - 1)
        cv.rect(bx + 1, y0, bx + bag_w - 1, y0 + bag_h, c(ramp, 3))
        cv.vline(bx, y0 + 1, y0 + bag_h - 1, c("earth", 1))
        cv.vline(bx + bag_w - 1, y0 + 1, y0 + bag_h - 1, c("earth", 0))
        cv.hline(bx + 1, bx + bag_w - 1, y0, c(ramp, 4))
        cv.hline(bx + 1, bx + bag_w - 1, y0 + bag_h - 1, c("earth", 1))
        # Tied neck crease
        cv.px(bx + bag_w // 2, y0 + 1, c(ramp, 2))


def draw_line(cv: Canvas, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    """Bresenham integer pixel line."""
    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        cv.px(x0, y0, col)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


MINI_FONT: dict[str, tuple[str, ...]] = {
    "A": ("0110", "1001", "1111", "1001", "1001"),
    "B": ("1110", "1001", "1110", "1001", "1110"),
    "C": ("0111", "1000", "1000", "1000", "0111"),
    "D": ("1110", "1001", "1001", "1001", "1110"),
    "E": ("1111", "1000", "1110", "1000", "1111"),
    "I": ("111", "010", "010", "010", "111"),
    "L": ("1000", "1000", "1000", "1000", "1111"),
    "M": ("10001", "11011", "10101", "10001", "10001"),
    "N": ("1001", "1101", "1011", "1001", "1001"),
    "O": ("0110", "1001", "1001", "1001", "0110"),
    "P": ("1110", "1001", "1110", "1000", "1000"),
    "R": ("1110", "1001", "1110", "1010", "1001"),
    "S": ("0111", "1000", "0110", "0001", "1110"),
    "T": ("111", "010", "010", "010", "010"),
    "1": ("010", "110", "010", "010", "111"),
    "8": ("0110", "1001", "0110", "1001", "0110"),
}


def draw_text(
    cv: Canvas,
    x: int,
    y: int,
    text: str,
    fg: tuple[int, int, int, int],
    sh: tuple[int, int, int, int] | None = None,
) -> None:
    cx = x
    for ch in text:
        glyph = MINI_FONT.get(ch)
        if not glyph:
            cx += 3
            continue
        gw = len(glyph[0])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    if sh is not None:
                        cv.px(cx + gx + 1, y + gy + 1, sh)
                    cv.px(cx + gx, y + gy, fg)
        cx += gw + 1


# ===========================================================================
# PART A — 5 Toroidal Seamless 4x4 (64x64) Ground Terrains
#   Strict constraint: 100% opaque, oklab_dl_span <= 20.0, adj_oklab_dl <= 3.2
# ===========================================================================


def make_ter_wasteland_dust() -> Canvas:
    """1. Cracked dry ochre wasteland soil (`earth` 1..4, centered on 2,3)."""
    cv = Canvas(4, 4, bg=c("earth", 2))
    # Broad wind-swept ochre clay plates in earth[3]
    plates = [
        (10, 8, 9, 5),
        (36, 12, 11, 6),
        (56, 6, 8, 5),
        (22, 26, 10, 6),
        (50, 28, 11, 5),
        (8, 44, 10, 6),
        (34, 48, 12, 6),
        (58, 52, 8, 5),
    ]
    for cx, cy, rx, ry in plates:
        tblob(cv, cx, cy, rx, ry, c("earth", 3))
        # Subtle upper-left dry crust highlight (1 step up -> earth[4])
        tblob(cv, cx - 2, cy - 2, max(2, rx // 3), max(2, ry // 3), c("earth", 4))

    # Polygonal desiccation cracks wrapping seamlessly across 64x64
    crack_chains = [
        [(0, 14), (11, 18), (23, 15), (35, 21), (49, 17), (64, 14)],
        [(0, 46), (14, 42), (28, 49), (43, 44), (55, 50), (64, 46)],
        [(18, 0), (23, 15), (19, 31), (28, 49), (21, 58), (18, 64)],
        [(49, 0), (49, 17), (54, 33), (43, 44), (51, 57), (49, 64)],
    ]
    for chain in crack_chains:
        for (ax, ay), (bx, by) in zip(chain, chain[1:]):
            steps = max(abs(bx - ax), abs(by - ay), 1)
            for s in range(steps + 1):
                px = round(ax + (bx - ax) * s / steps)
                py = round(ay + (by - ay) * s / steps)
                # Cushion crack with earth[2] so earth[1] never touches earth[4] directly
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    tpx(cv, px + ox, py + oy, c("earth", 2))
            for s in range(steps + 1):
                px = round(ax + (bx - ax) * s / steps)
                py = round(ay + (by - ay) * s / steps)
                tpx(cv, px, py, c("earth", 1))
                # Slight sunlit lip below crack
                tpx(cv, px, py + 1, c("earth", 3))

    # Small wind-blown grit clusters (2x1) in earth[3] / earth[1]
    for k in range(18):
        gx = (k * 19 + 5) % 64
        gy = (k * 29 + 11) % 64
        tpx(cv, gx, gy, c("earth", 3))
        tpx(cv, gx + 1, gy, c("earth", 3))
    return cv


def make_ter_rad_sludge() -> Canvas:
    """2. Toxic olive-green radioactive sludge (`lawn` 1..4 + `moss` 2,3)."""
    cv = Canvas(4, 4, bg=c("lawn", 2))
    # Viscous swirling current bands wrapping mod 64
    for y in range(64):
        for x in range(64):
            wave = math.sin((x + y * 0.5) * math.pi / 16.0) + 0.7 * math.cos((y - x * 0.5) * math.pi / 16.0)
            if wave > 0.75:
                cv.px(x, y, c("lawn", 3))
            elif wave < -0.85:
                cv.px(x, y, c("moss", 2))
            elif -0.35 < wave < -0.10:
                cv.px(x, y, c("lawn", 1))

    # Olive chemical scum eddies
    eddies = [(14, 14, 7, 4), (46, 10, 8, 5), (28, 34, 9, 5), (56, 44, 7, 4), (12, 52, 8, 4)]
    for cx, cy, rx, ry in eddies:
        tblob(cv, cx, cy, rx, ry, c("lawn", 3))
        tblob(cv, cx - 1, cy - 1, max(2, rx - 3), max(2, ry - 2), c("moss", 3))

    # Glowing toxic gas bubbles (1 ramp step rings -> low adj_dl)
    bubbles = [(8, 22, 3), (24, 10, 2), (40, 24, 3), (54, 18, 2), (18, 40, 3), (44, 52, 3), (60, 60, 2), (32, 58, 2)]
    for bx, by, r in bubbles:
        tblob(cv, bx, by, r + 1, r + 1, c("lawn", 2))
        tblob(cv, bx, by, r, r, c("lawn", 3))
        tblob(cv, bx - 1, by - 1, max(1, r - 1), max(1, r - 1), c("lawn", 4))
    return cv


def make_ter_rubble_gravel() -> Canvas:
    """3. Shattered concrete rubble & gravel (`pavement` 2,3 + `tarmac` 5 + `lane` 0,1)."""
    cv = Canvas(4, 4, bg=c("tarmac", 5))
    # Base gravel bed in pavement[2] & lane[0] (2x2 grain -> wraps mod 64 cleanly)
    for y in range(64):
        for x in range(64):
            v = (_hash2((x // 2) % 32, (y // 2) % 32, 31) % 10)
            if v < 4:
                cv.px(x, y, c("pavement", 2))
            elif v < 7:
                cv.px(x, y, c("tarmac", 5))
            else:
                cv.px(x, y, c("lane", 0))

    # Broken angular concrete slab fragments (8px-scale Beodeul masonry grammar, wrapped mod 64)
    slabs = [
        (5, 4, 13, 7),
        (23, 7, 15, 8),
        (44, 5, 14, 7),
        (13, 19, 16, 8),
        (35, 21, 13, 7),
        (52, 18, 14, 8),
        (6, 35, 15, 8),
        (26, 37, 14, 7),
        (46, 34, 15, 8),
        (15, 51, 15, 8),
        (37, 52, 14, 7),
        (54, 48, 13, 8),
    ]
    for sx, sy, sw, sh in slabs:
        # Dark crevice under south/east edge
        for dy in range(1, sh + 1):
            for dx in range(1, sw + 1):
                tpx(cv, sx + dx, sy + dy, c("pavement", 2))
        # Main concrete chunk body in pavement[3]
        for dy in range(sh):
            for dx in range(sw):
                if (dx + dy < 2) or (dx > sw - 3 and dy > sh - 3):
                    continue
                col = c("pavement", 3)
                if dy == 0 and dx < sw - 2:
                    col = c("lane", 1)
                elif dy == sh - 1 or dx == sw - 1:
                    col = c("lane", 0)
                tpx(cv, sx + dx, sy + dy, col)
        if (sx + sy) % 2 == 0:
            for k in range(min(sw, sh) - 2):
                tpx(cv, sx + 3 + k, sy + 1 + k, c("tarmac", 5))
    return cv


def make_ter_rusted_grating() -> Canvas:
    """4. Rusted industrial diamond steel deck (`tarmac` 1..4 + subtle `earth` 0 rust)."""
    cv = Canvas(4, 4, bg=c("tarmac", 2))
    # 16x16 bolted steel deck tiles shifted by +6px so plate seams never sit on the 63->0 wrap edge
    shift = 6
    for ty in range(4):
        for tx in range(4):
            ox, oy = tx * 16 + shift, ty * 16 + shift
            plate_col = c("tarmac", 2 if (tx + ty) % 2 == 0 else 3)
            for dy in range(16):
                for dx in range(16):
                    tpx(cv, ox + dx, oy + dy, plate_col)
            for i in range(16):
                tpx(cv, ox + i, oy + 15, c("tarmac", 1))
                tpx(cv, ox + 15, oy + i, c("tarmac", 1))
                tpx(cv, ox + i, oy, c("tarmac", 3))
                tpx(cv, ox, oy + i, c("tarmac", 3))
            for rx, ry in ((2, 2), (13, 2), (2, 13), (13, 13)):
                tpx(cv, ox + rx, oy + ry, c("tarmac", 4))
                tpx(cv, ox + rx + 1, oy + ry, c("tarmac", 1))
            for ly, lx_list in ((5, (5, 10)), (8, (7, 12)), (11, (5, 10))):
                for lx in lx_list:
                    tpx(cv, ox + lx, oy + ly, c("tarmac", 4))
                    tpx(cv, ox + lx + 1, oy + ly + 1, c("tarmac", 3))

    rust_spots = [(21, 21, 5, 3), (53, 22, 6, 4), (37, 53, 6, 3), (4, 38, 5, 4), (22, 54, 4, 3)]
    for cx, cy, rx, ry in rust_spots:
        tblob(cv, cx, cy, rx, ry, c("earth", 0))
    return cv


def make_ter_bunker_tile() -> Canvas:
    """5. Worn underground Vault bunker linoleum tiles (`stone` 2,3,4 + `lane` 1)."""
    cv = Canvas(4, 4, bg=c("stone", 3))
    # 16x16 institutional linoleum tiles shifted by +6px so grout seams stay interior to 64x64 wrap
    shift = 6
    for ty in range(4):
        for tx in range(4):
            ox, oy = tx * 16 + shift, ty * 16 + shift
            is_light = (tx + ty) % 2 == 0
            body = c("stone", 4 if is_light else 3)
            sub = c("stone", 3 if is_light else 4)
            for dy in range(16):
                for dx in range(16):
                    tpx(cv, ox + dx, oy + dy, body)
            for f in range(4):
                fx = (tx * 7 + ty * 11 + f * 5 + 3) % 12 + 2
                fy = (ty * 5 + tx * 9 + f * 3 + 2) % 12 + 2
                tpx(cv, ox + fx, oy + fy, sub)
                tpx(cv, ox + fx + 1, oy + fy, sub)
            for i in range(16):
                tpx(cv, ox + i, oy + 15, c("lane", 1))
                tpx(cv, ox + 15, oy + i, c("lane", 1))
            if (tx * 3 + ty) % 3 == 0:
                tpx(cv, ox + 14, oy + 14, c("stone", 2))
                tpx(cv, ox + 13, oy + 14, c("lane", 1))
                tpx(cv, ox + 14, oy + 13, c("lane", 1))
    return cv


# ===========================================================================
# PART B — 8 Settlement Buildings (type="building")
# ===========================================================================


def make_bld_rust_diner() -> Canvas:
    """6. 폐허 레트로 다이너 식당 (w=7, h=5 -> 112x80px)."""
    cv = Canvas(7, 5)
    # Ground contact shadow
    cv.rect(8, 74, 108, 78, c("asphalt", 0))
    cv.rect(104, 38, 109, 76, c("asphalt", 0))

    # Streamlined barrel-vaulted roof plane (y=16..37) with rounded end-caps
    for y in range(16, 38):
        dy = y - 16
        inset = 6 if dy < 3 else (4 if dy < 6 else 3)
        x0, x1 = 4 + inset, 106 - inset
        # Curved stainless specular band across roof
        if dy < 3:
            col = c("steel", 2)
        elif dy < 7:
            col = c("steel", 5)
        elif dy < 12:
            col = c("steel", 6 if dy in (8, 9) else 5)
        elif dy < 18:
            col = c("steel", 4)
        else:
            col = c("steel", 3)
        cv.hline(x0, x1, y, col)
    # Roof rib seams
    for rx in range(18, 96, 14):
        cv.vline(rx, 18, 37, c("steel", 2))
        cv.vline(rx + 1, 18, 37, c("steel", 5))
    # Roof rust streaks
    rust_patch(cv, 26, 25, 7, 4, seed=11)
    rust_patch(cv, 84, 28, 8, 5, seed=22)

    # Rooftop HVAC / AC unit on left roof (x=15..33, y=10..24)
    cv.outline_box(15, 10, 33, 24, fill=c("steel", 3), border=c("steel", 1), hi=c("steel", 5), sh=c("steel", 2))
    cv.hline(16, 32, 15, c("steel", 2))  # 3/4 top edge of AC
    cv.ellipse_fill(22, 12, 4, 2, c("kuro", 1))  # Exhaust fan grille
    cv.px(22, 12, c("steel", 4))
    for lx in range(27, 31):
        cv.vline(lx, 17, 22, c("kuro", 1))

    # Rooftop faded neon DINER sign + steaming retro coffee cup (x=40..92, y=3..20)
    # Sign struts
    for sx in (44, 66, 86):
        cv.vline(sx, 16, 22, c("steel", 1))
    # Neon DINER fascia board
    cv.outline_box(40, 6, 78, 17, fill=c("red", 1), border=c("brick", 0), hi=c("red", 3), sh=c("brick", 1))
    draw_text(cv, 43, 9, "DINER", fg=c("cream", 6), sh=c("red", 0))
    # Flickering/faded letter wear on 'N'
    cv.px(56, 10, c("red", 2))
    cv.px(57, 11, c("red", 2))
    # Retro neon coffee cup icon on right of sign (x=80..93, y=4..17)
    cv.rect(82, 9, 90, 15, c("teal", 4))
    cv.hline(81, 91, 9, c("cream", 6))
    cv.hline(81, 91, 15, c("teal", 2))
    cv.rect(90, 10, 92, 14, c("teal", 3))  # Cup handle
    cv.px(90, 11, TRANSPARENT)
    # Neon steam wisps
    cv.px(84, 5, c("pink", 4))
    cv.px(85, 6, c("pink", 5))
    cv.px(88, 4, c("pink", 4))
    cv.px(87, 6, c("pink", 5))

    # Diner front & rounded end body (x=5..105, y=37..75)
    cv.rect(5, 37, 105, 75, c("steel", 4))
    # Rounded streamlined left/right pilasters
    cv.vline(5, 39, 74, c("steel", 1))
    cv.vline(6, 38, 75, c("steel", 5))
    cv.vline(104, 39, 74, c("steel", 0))
    cv.vline(103, 38, 75, c("steel", 2))

    # Teal Art-Deco upper cornice & lower wainscot with stainless fluting
    cv.rect(6, 37, 104, 42, c("teal", 3))
    cv.hline(6, 104, 37, c("teal", 5))
    cv.hline(6, 104, 41, c("teal", 1))
    cv.rect(6, 61, 104, 73, c("teal", 2))
    for fy in (63, 66, 69):
        cv.hline(7, 103, fy, c("steel", 5))
        cv.hline(7, 103, fy + 1, c("teal", 1))
    # Concrete/steel foundation plinth
    cv.rect(5, 73, 105, 76, c("concrete", 2))
    cv.hline(5, 105, 73, c("concrete", 4))

    # Booth windows left (x=11..27, 30..46) & right (x=66..82, 85..100), y=44..59
    win_spans = [(11, 27, False), (30, 45, False), (66, 81, True), (84, 99, False)]
    for wx0, wx1, boarded in win_spans:
        cv.outline_box(wx0, 44, wx1, 59, fill=c("glass", 1), border=c("steel", 1), hi=c("steel", 5))
        # Warm diner red booth & table silhouette inside
        cv.rect(wx0 + 2, 53, wx0 + 6, 57, c("red", 3))
        cv.rect(wx1 - 6, 53, wx1 - 2, 57, c("red", 2))
        cv.hline(wx0 + 5, wx1 - 5, 54, c("cream", 4))
        #Warm overhead pendant glow
        cv.rect(wx0 + (wx1 - wx0) // 2 - 1, 46, wx0 + (wx1 - wx0) // 2 + 2, 48, c("yellow", 4))
        # Diagonal glass reflection
        draw_line(cv, wx0 + 2, 55, wx0 + 8, 46, c("glass", 4))
        if boarded:
            # Nailed salvage wooden planks across broken window
            cv.rect(wx0 + 1, 47, wx1 - 1, 50, c("wood", 4))
            cv.hline(wx0 + 1, wx1 - 1, 49, c("wood", 2))
            cv.rect(wx0 + 1, 52, wx1 - 1, 55, c("cedar", 3))
            cv.hline(wx0 + 1, wx1 - 1, 54, c("wood", 2))

    # Welded scrap patch & heavy rust stains on diner hull
    salvage_plate(cv, 67, 61, 80, 72, ramp="steel", base_i=2)
    rust_patch(cv, 16, 65, 6, 4, seed=33)
    rust_patch(cv, 92, 64, 7, 5, seed=44)
    rust_patch(cv, 44, 41, 4, 3, seed=55)

    # Central stainless south doorway (x=47..63, y=43..75) with chrome awning hood
    cv.rect(45, 41, 65, 45, c("teal", 4))
    cv.hline(45, 65, 41, c("cream", 5))
    cv.hline(45, 65, 44, c("teal", 1))
    cv.outline_box(47, 45, 63, 75, fill=c("steel", 3), border=c("steel", 0), hi=c("steel", 5))
    # Upper glass pane in door with warm interior glow
    cv.outline_box(50, 48, 60, 60, fill=c("orange", 3), border=c("steel", 1))
    cv.rect(52, 50, 58, 56, c("yellow", 4))
    draw_line(cv, 51, 57, 56, 49, c("cream", 6))
    # Lower kickplate & door handle
    cv.rect(49, 62, 61, 73, c("steel", 4))
    cv.rect(58, 60, 60, 63, c("yellow", 4))
    # Concrete threshold step
    cv.rect(45, 74, 65, 77, c("concrete", 3))
    cv.hline(45, 65, 74, c("concrete", 5))
    return cv


def make_bld_scrap_clinic() -> Canvas:
    """7. 생존자 응급 의무소 (w=6, h=5 -> 96x80px)."""
    cv = Canvas(6, 5)
    # Contact shadow
    cv.rect(7, 73, 93, 78, c("asphalt", 0))
    cv.rect(88, 36, 94, 76, c("asphalt", 0))

    # 3/4 Sloped whitewashed corrugated metal roof (x=6..88, y=9..35)
    cv.outline_box(6, 9, 88, 35, fill=c("coolwhite", 3), border=c("steel", 1), hi=c("coolwhite", 5), sh=c("steel", 2))
    for rx in range(10, 86, 6):
        cv.vline(rx, 11, 34, c("coolwhite", 1))
        cv.vline(rx + 1, 11, 34, c("coolwhite", 4))
    # Patched galvanized sheet + tarp on roof + rust
    salvage_plate(cv, 54, 13, 76, 26, ramp="steel", base_i=3)
    rust_patch(cv, 24, 20, 7, 5, seed=7)
    rust_patch(cv, 78, 27, 5, 4, seed=19)
    # Rooftop medical ventilator & red emergency beacon
    cv.outline_box(16, 5, 28, 15, fill=c("steel", 4), border=c("steel", 1), hi=c("steel", 6))
    cv.rect(34, 6, 39, 12, c("red", 4))
    cv.px(35, 7, c("red", 5))
    cv.hline(33, 40, 12, c("steel", 2))

    # Front corrugated whitewashed steel walls (x=8..86, y=35..74)
    corrugated_wall(cv, 8, 35, 86, 74, ramp="coolwhite", dark_i=0, mid_i=2, hi_i=4, period=4)
    cv.vline(8, 35, 74, c("steel", 1))
    cv.vline(85, 35, 74, c("steel", 1))
    rust_patch(cv, 14, 44, 5, 4, seed=21)
    rust_patch(cv, 80, 42, 4, 5, seed=29)

    # Prominent Painted Red Cross Emblem & placard on upper-left facade (x=14..32, y=38..56)
    cv.outline_box(14, 38, 32, 56, fill=c("white", 5), border=c("steel", 1), hi=c("white", 6), sh=c("coolwhite", 2))
    # Bold Red Cross
    cv.rect(21, 41, 25, 53, c("red", 3))
    cv.rect(17, 45, 29, 49, c("red", 3))
    cv.hline(21, 25, 41, c("red", 4))
    cv.hline(17, 29, 45, c("red", 4))
    # Chipped paint speck
    cv.px(27, 52, c("coolwhite", 2))

    # Frosted medical window on right (x=56..72, y=40..53)
    cv.outline_box(56, 40, 72, 53, fill=c("glass", 3), border=c("steel", 1), hi=c("coolwhite", 4))
    cv.vline(64, 41, 52, c("coolwhite", 4))
    cv.hline(57, 71, 46, c("coolwhite", 4))
    cv.rect(58, 42, 62, 45, c("teal", 5))  # Lit sterile lamp inside

    # Central clinic south doorway with canvas triage flap (x=36..52, y=42..74)
    cv.rect(34, 38, 54, 42, c("red", 3))
    cv.hline(34, 54, 38, c("white", 5))
    cv.outline_box(36, 42, 52, 74, fill=c("kuro", 1), border=c("steel", 1), hi=c("steel", 4))
    # Warm lit clinic interior & tied-back canvas curtain
    cv.rect(38, 44, 46, 72, c("teal", 1))
    cv.rect(40, 46, 44, 54, c("yellow", 4))
    # Canvas curtain draped on right side of doorway
    for cy in range(44, 72):
        w = 5 if cy < 56 else 4
        cv.hline(50 - w, 50, cy, c("cream", 3 if cy % 3 else 2))
    cv.rect(35, 73, 53, 76, c("concrete", 3))

    # Stacked sandbag defensive wall along left base (x=6..35, y=61..75)
    sandbag_row(cv, 6, 70, count=3, bag_w=10, bag_h=5, stagger=0)
    sandbag_row(cv, 7, 66, count=3, bag_w=10, bag_h=5, stagger=3)
    sandbag_row(cv, 8, 62, count=2, bag_w=10, bag_h=5, stagger=1)

    # Portable diesel generator unit beside right side of door + power cable (x=62..88, y=56..75)
    # Exhaust pipe rising up wall
    cv.vline(83, 39, 58, c("kuro", 2))
    cv.vline(84, 39, 58, c("steel", 2))
    cv.rect(82, 37, 86, 40, c("kuro", 1))
    # Power conduit cable into clinic wall
    draw_line(cv, 62, 62, 53, 56, c("kuro", 1))
    # Generator 3/4 body (yellow housing + steel engine cage)
    cv.outline_box(62, 56, 86, 63, fill=c("yellow", 4), border=c("yellow", 1), hi=c("yellow", 5))
    cv.outline_box(62, 62, 86, 75, fill=c("yellow", 3), border=c("kuro", 1), sh=c("yellow", 1))
    cv.outline_box(65, 64, 76, 73, fill=c("steel", 1), border=c("kuro", 0))
    for gx in range(67, 75, 2):
        cv.vline(gx, 65, 72, c("steel", 3))
    # Fuel cap & meter
    cv.rect(71, 57, 75, 60, c("red", 3))
    cv.rect(78, 65, 83, 69, c("glass", 5))
    cv.px(80, 67, c("green", 4))
    return cv


def make_bld_radio_shack() -> Canvas:
    """8. 황무지 단파 통신소 (w=6, h=6 -> 96x96px)."""
    cv = Canvas(6, 6)
    # Contact shadow
    cv.rect(10, 89, 91, 94, c("asphalt", 0))
    cv.rect(86, 54, 92, 92, c("asphalt", 0))

    # Reinforced concrete bunker roof slab (x=8..86, y=34..56)
    cv.outline_box(8, 34, 86, 56, fill=c("concrete", 3), border=c("concrete", 0), hi=c("concrete", 5), sh=c("concrete", 1))
    # Recessed tar-sealed roof deck (x=12..82, y=38..52)
    cv.outline_box(12, 38, 82, 52, fill=c("asphalt", 2), border=c("concrete", 1), sh=c("asphalt", 3))
    rust_patch(cv, 24, 45, 6, 4, seed=61)
    # Rooftop junction transformer box
    salvage_plate(cv, 15, 40, 29, 49, ramp="steel", base_i=3)

    # Tall lattice steel antenna mast on right-center of roof (x=50..68, y=3..46)
    # Base mount pad
    cv.outline_box(52, 41, 66, 48, fill=c("steel", 2), border=c("kuro", 0), hi=c("steel", 4))
    # Tapered steel lattice legs
    for y in range(6, 43):
        spread = 1 + (y - 6) * 5 // 37
        lx, rx = 59 - spread, 59 + spread
        cv.px(lx, y, c("steel", 2))
        cv.px(lx + 1, y, c("steel", 4))
        cv.px(rx, y, c("steel", 1))
        if (y - 6) % 5 == 0:
            cv.hline(lx, rx + 1, y, c("steel", 3))
        elif (y - 6) % 5 == 2 and rx - lx >= 3:
            cv.px((lx + rx) // 2, y, c("brick", 3))  # Rusty cross-brace
    # Horizontal dipole crossbars near top
    cv.hline(48, 71, 11, c("steel", 4))
    cv.hline(52, 67, 18, c("steel", 4))
    for dx in (48, 70, 52, 66):
        cv.vline(dx, 9, 14, c("steel", 5))
    # Glowing red aviation beacon at mast tip (y=2..6)
    cv.rect(58, 2, 61, 5, c("red", 4))
    cv.px(59, 2, c("red", 5))
    cv.px(57, 3, c("orange", 4))
    cv.px(61, 3, c("orange", 4))

    # Parabolic satellite/shortwave dish on left roof (cx=34, cy=24)
    cv.vline(34, 30, 44, c("steel", 1))
    cv.vline(35, 30, 44, c("steel", 3))
    cv.rect(30, 42, 40, 46, c("steel", 2))
    cv.ellipse_fill(34, 24, 11, 9, c("steel", 2))
    cv.ellipse_fill(33, 23, 9, 7, c("coolwhite", 3))
    cv.ellipse_fill(31, 21, 6, 4, c("coolwhite", 5))
    rust_patch(cv, 38, 27, 4, 3, seed=77)
    # Dish feed horn strut
    draw_line(cv, 34, 24, 26, 17, c("steel", 1))
    cv.rect(25, 16, 28, 19, c("yellow", 4))
    # Coax cables snaking across roof into wall
    draw_line(cv, 35, 44, 48, 49, c("kuro", 0))
    draw_line(cv, 56, 46, 48, 52, c("kuro", 0))

    # Brutalist concrete bunker walls (x=9..85, y=56..90)
    cv.rect(9, 56, 85, 90, c("concrete", 3))
    # Formwork horizontal tie lines & vertical joints
    for fy in (63, 71, 79):
        cv.hline(9, 85, fy, c("concrete", 2))
        cv.hline(9, 85, fy + 1, c("concrete", 4))
    cv.vline(9, 56, 90, c("concrete", 1))
    cv.vline(10, 56, 90, c("concrete", 4))
    cv.vline(84, 56, 90, c("concrete", 0))
    cv.vline(83, 56, 90, c("concrete", 1))
    # Exposed rebar spalling & rust patch on right wall
    cv.rect(72, 65, 80, 74, c("concrete", 1))
    for rx in (74, 76, 78):
        cv.vline(rx, 66, 73, c("brick", 3))
    rust_patch(cv, 15, 76, 5, 5, seed=88)

    # Lit warm yellow radio operator window on left (x=18..42, y=61..76)
    cv.outline_box(17, 60, 43, 77, fill=c("steel", 1), border=c("kuro", 0), hi=c("steel", 4))
    cv.rect(19, 62, 41, 75, c("orange", 3))
    cv.rect(20, 63, 39, 71, c("yellow", 4))
    cv.rect(22, 64, 34, 68, c("yellow", 5))
    # Operator desk & radio transceiver silhouette inside window
    cv.rect(22, 70, 30, 75, c("kuro", 1))
    cv.px(25, 72, c("green", 4))
    cv.px(27, 72, c("red", 4))
    # Protective steel security bars over window
    for bx in range(23, 40, 5):
        cv.vline(bx, 62, 75, c("steel", 1))

    # Heavy steel bunker south door (x=50..68, y=60..90)
    cv.outline_box(50, 60, 68, 90, fill=c("steel", 2), border=c("kuro", 0), hi=c("steel", 4))
    salvage_plate(cv, 52, 62, 66, 88, ramp="steel", base_i=3)
    # Circular wheel dog-latch on bunker door
    cv.ellipse_fill(61, 75, 3, 3, c("yellow", 3))
    cv.px(61, 75, c("steel", 1))
    # Stenciled radio wave emblem above window
    cv.rect(26, 56, 35, 59, c("yellow", 3))
    # Base plinth & cable spool beside left corner
    cv.rect(8, 88, 86, 91, c("concrete", 1))
    cv.ellipse_fill(14, 85, 5, 5, c("wood", 3))
    cv.ellipse_fill(14, 85, 2, 2, c("kuro", 1))
    return cv


def make_bld_scavenger_saloon() -> Canvas:
    """9. 고철 주점 살룬 (w=7, h=5 -> 112x80px)."""
    cv = Canvas(7, 5)
    # Contact shadow
    cv.rect(7, 73, 108, 78, c("asphalt", 0))
    cv.rect(103, 38, 109, 76, c("asphalt", 0))

    # Stovepipe chimney on right roof (x=86..93, y=2..20)
    cv.rect(87, 5, 92, 20, c("kuro", 2))
    cv.vline(88, 5, 20, c("steel", 3))
    cv.hline(85, 94, 5, c("steel", 2))
    cv.ellipse_fill(91, 2, 3, 2, c("asphalt", 4))

    # Patchwork multi-material 3/4 roof plane (x=6..104, y=12..36)
    cv.outline_box(6, 12, 104, 36, fill=c("wood", 3), border=c("wood", 0), hi=c("cedar", 4), sh=c("wood", 1))
    # Timber plank seams on roof
    for ry in range(16, 35, 4):
        cv.hline(8, 102, ry, c("wood", 1))
    # Overlapping corrugated rusted tin sheets & tar-paper patches
    salvage_plate(cv, 10, 15, 38, 30, ramp="brick", base_i=3)
    for rx in range(13, 36, 4):
        cv.vline(rx, 16, 29, c("brick", 2))
    salvage_plate(cv, 64, 14, 96, 32, ramp="tarmac", base_i=2)
    salvage_plate(cv, 72, 18, 90, 29, ramp="steel", base_i=3)

    # Western false-front wooden parapet & bulb-lit "BAR" sign (x=28..82, y=5..24)
    cv.outline_box(28, 7, 82, 24, fill=c("wood", 2), border=c("wood", 0), hi=c("cedar", 4), sh=c("wood", 1))
    cv.outline_box(32, 9, 78, 22, fill=c("brick", 1), border=c("yellow", 3))
    # Warm string-bulb dots around signboard
    for bx in range(34, 77, 6):
        cv.px(bx, 9, c("yellow", 5))
        cv.px(bx, 21, c("yellow", 5))
    draw_text(cv, 40, 13, "BAR", fg=c("yellow", 5), sh=c("orange", 1))
    # Foaming beer mug pixel icon next to BAR (x=63..72, y=12..19)
    cv.rect(64, 14, 70, 19, c("orange", 4))
    cv.hline(64, 70, 12, c("cream", 6))
    cv.hline(64, 70, 13, c("cream", 5))
    cv.rect(70, 15, 72, 18, c("yellow", 3))

    # Main salvage wood & corrugated tin walls (x=8..102, y=36..73)
    for y in range(36, 73):
        plank_i = 3 if ((y - 36) // 4) % 2 == 0 else 4
        if (y - 36) % 4 == 3:
            plank_i = 1
        cv.hline(8, 102, y, c("wood", plank_i))
    cv.vline(8, 36, 73, c("wood", 0))
    cv.vline(101, 36, 73, c("wood", 0))
    # Corrugated tin scrap patches on lower walls
    corrugated_wall(cv, 10, 52, 30, 72, ramp="steel", dark_i=1, mid_i=2, hi_i=4, period=4)
    rust_patch(cv, 20, 62, 7, 5, seed=91)
    salvage_plate(cv, 80, 54, 99, 71, ramp="brick", base_i=3)

    # Slanted porch awning (x=20..90, y=39..49)
    for dy in range(10):
        ax0, ax1 = 20 - dy // 3, 90 + dy // 3
        stripe_ramp = "brick" if ((dy // 2) % 2 == 0) else "steel"
        for x in range(ax0, ax1):
            band = (x // 5) % 2
            col = c("brick", 3 if dy < 7 else 2) if band == 0 else c("cream", 3 if dy < 7 else 1)
            cv.px(x, 39 + dy, col)
    cv.hline(17, 93, 48, c("wood", 1))
    # Porch posts
    for px in (21, 88):
        cv.rect(px, 49, px + 3, 73, c("wood", 2))
        cv.vline(px, 49, 73, c("cedar", 4))
    # Dangling colorful glass bottles & warm bulbs strung under awning (y=49..53)
    bottle_cols = [c("teal", 4), c("green", 4), c("orange", 4), c("blue", 4)]
    for i, bx in enumerate(range(26, 86, 6)):
        if i % 2 == 0:
            bc = bottle_cols[(i // 2) % len(bottle_cols)]
            cv.px(bx, 49, c("wood", 1))
            cv.rect(bx, 50, bx + 2, 53, bc)
        else:
            cv.px(bx, 50, c("yellow", 5))

    # Warm lit windows flanking saloon door
    for wx0, wx1 in ((27, 41), (69, 83)):
        cv.outline_box(wx0, 53, wx1, 65, fill=c("orange", 3), border=c("wood", 0), hi=c("cedar", 4))
        cv.rect(wx0 + 2, 55, wx1 - 2, 62, c("yellow", 4))
        cv.vline((wx0 + wx1) // 2, 54, 64, c("wood", 1))
        cv.hline(wx0 + 1, wx1 - 1, 59, c("wood", 1))

    # Glowing warm saloon double doorway (x=45..65, y=50..72) + batwing doors
    cv.outline_box(45, 50, 65, 73, fill=c("orange", 4), border=c("wood", 0))
    cv.rect(48, 52, 62, 71, c("yellow", 4))
    cv.rect(51, 54, 59, 68, c("yellow", 5))
    # Swinging wooden batwing half-doors
    cv.outline_box(46, 57, 53, 68, fill=c("cedar", 3), border=c("wood", 1))
    cv.outline_box(57, 57, 64, 68, fill=c("cedar", 3), border=c("wood", 1))

    # Wooden boardwalk porch deck & warm light spill + whiskey barrels
    cv.outline_box(18, 71, 92, 76, fill=c("wood", 3), border=c("wood", 0), hi=c("cedar", 4))
    cv.rect(47, 71, 63, 74, c("orange", 4))  # Warm doorway light spill
    # Rust drum / wood barrel on left & right of porch
    for bx in (9, 94):
        cv.outline_box(bx, 62, bx + 9, 75, fill=c("cedar", 3), border=c("wood", 0), hi=c("cedar", 5))
        cv.hline(bx + 1, bx + 8, 66, c("steel", 2))
        cv.hline(bx + 1, bx + 8, 71, c("steel", 2))
    return cv


def make_bld_hydro_dome() -> Canvas:
    """10. 폐수 정화 수경재배 온실 (w=6, h=5 -> 96x80px)."""
    cv = Canvas(6, 5)
    # Contact shadow
    cv.rect(10, 72, 92, 78, c("asphalt", 0))

    # External wastewater filtration tank & pipes on left (x=4..20, y=38..73)
    cv.outline_box(5, 42, 18, 73, fill=c("teal", 2), border=c("teal", 0), hi=c("teal", 4), sh=c("teal", 1))
    cv.ellipse_fill(11, 42, 6, 3, c("steel", 4))
    cv.hline(6, 17, 52, c("steel", 2))
    cv.hline(6, 17, 62, c("steel", 2))
    # Glowing green filtered water sight-gauge
    cv.vline(11, 47, 68, c("lawn", 4))
    cv.vline(12, 47, 68, c("teal", 5))
    # Connecting pipe into dome
    cv.rect(17, 56, 23, 60, c("brick", 3))
    cv.hline(17, 23, 56, c("brick", 5))

    # Geodesic glass-and-steel dome (cx=53, cy=48, rx=37, ry=40, truncated at y=73)
    cx, cy, rx, ry = 53, 47, 36, 40
    for y in range(7, 73):
        for x in range(16, 90):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 > 0.90:
                    cv.px(x, y, c("brick", 2 if nx > 0 else 3))  # Outer rusty steel frame
                elif y < 35:
                    # Upper 3/4 dome roof facets: sky-reflecting glass & teal
                    if nx + ny < -0.35:
                        col = c("glass", 5)
                    elif nx + ny < 0.15:
                        col = c("glass", 4)
                    else:
                        col = c("teal", 2 if nx > 0.3 else 3)
                    cv.px(x, y, col)
                else:
                    # Lower transparent greenhouse bay showing lush crops inside
                    cv.px(x, y, c("teal", 1))

    # Lush hydroponic crop beds visible inside lower glass bays (y=44..67)
    for row_y, col_hi in ((48, 5), (56, 6), (63, 5)):
        # Nutrient trough
        cv.rect(24, row_y + 3, 82, row_y + 6, c("teal", 2))
        for lx in range(25, 81, 5):
            cv.ellipse_fill(lx + 1, row_y + 1, 3, 2, c("foliage", 3))
            cv.rect(lx, row_y - 1, lx + 2, row_y + 1, c("foliage", col_hi))
    # Warm grow-light tube suspended inside dome
    cv.hline(32, 74, 40, c("yellow", 5))
    cv.hline(34, 72, 41, c("orange", 4))

    # Geodesic steel & rust triangulation ribs across the dome!
    lat_ys = [16, 26, 37, 50, 62]
    for ly in lat_ys:
        span = int(rx * math.sqrt(max(0.0, 1.0 - ((ly - cy) / ry) ** 2)))
        rib_c = c("brick", 3) if ly in (26, 50) else c("steel", 2)
        cv.hline(cx - span, cx + span + 1, ly, rib_c)
        if ly < 40:
            cv.hline(cx - span + 2, cx + span - 1, ly - 1, c("steel", 4))
    # Meridian & diagonal geodesic struts
    for m_off in (-22, -10, 0, 10, 22):
        for y in range(10, 69):
            ny = (y - cy) / ry
            if abs(ny) >= 0.96:
                continue
            arc = math.sqrt(max(0.0, 1.0 - ny * ny))
            mx = int(cx + m_off * arc)
            cv.px(mx, y, c("steel", 2 if m_off >= 0 else 3))
            if (y + m_off) % 9 == 0:
                cv.px(mx, y, c("brick", 3))

    # Patched geodesic facet (corrugated steel & amber tarp repair on upper-right dome)
    salvage_plate(cv, 62, 20, 76, 31, ramp="steel", base_i=3)
    salvage_plate(cv, 30, 27, 42, 36, ramp="yellow", base_i=3)
    # Specular glass sheen streaks on upper-left dome
    draw_line(cv, 30, 22, 38, 14, c("glass", 6))
    draw_line(cv, 31, 23, 39, 15, c("glass", 6))

    # Reinforced concrete stem-wall ring around base of dome (x=17..89, y=67..75)
    cv.outline_box(17, 67, 89, 75, fill=c("concrete", 3), border=c("concrete", 0), hi=c("concrete", 5), sh=c("concrete", 1))
    rust_patch(cv, 74, 70, 5, 3, seed=52)

    # Central airlock south doorway protruding slightly (x=44..62, y=47..76)
    cv.outline_box(44, 47, 62, 76, fill=c("steel", 3), border=c("steel", 0), hi=c("steel", 5))
    cv.hline(43, 63, 47, c("brick", 4))
    cv.outline_box(48, 51, 58, 65, fill=c("glass", 3), border=c("steel", 1))
    cv.rect(50, 55, 56, 63, c("foliage", 5))  # Greenery glimpse through door glass
    draw_line(cv, 49, 62, 55, 52, c("glass", 6))
    cv.rect(45, 74, 61, 77, c("concrete", 4))
    return cv


def make_bld_vault_blast_entry() -> Canvas:
    """11. 지하 방공호 기어 방폭문 입구 (w=8, h=6 -> 128x96px)."""
    cv = Canvas(8, 6)
    # Contact shadow
    cv.rect(6, 89, 124, 95, c("asphalt", 0))

    # Hillside earthen/rubble shoulders flanking the concrete bunker portal
    cv.ellipse_fill(18, 52, 15, 34, c("earth", 1))
    cv.ellipse_fill(16, 48, 12, 26, c("earth", 2))
    cv.ellipse_fill(110, 52, 15, 34, c("earth", 0))
    cv.ellipse_fill(109, 48, 12, 26, c("earth", 1))

    # Massive 3/4 reinforced concrete bunker upper slab & stepped headwall (x=14..114, y=6..36)
    cv.outline_box(18, 6, 110, 22, fill=c("concrete", 3), border=c("concrete", 0), hi=c("concrete", 5), sh=c("concrete", 2))
    cv.outline_box(12, 18, 116, 36, fill=c("concrete", 4), border=c("concrete", 0), hi=c("concrete", 5), sh=c("concrete", 2))
    # Armored exhaust blast vents & hazard beacons on concrete roof plane
    for vx in (28, 84):
        cv.outline_box(vx, 10, vx + 16, 19, fill=c("asphalt", 1), border=c("concrete", 1), hi=c("steel", 4))
        for ly in range(12, 18, 2):
            cv.hline(vx + 2, vx + 14, ly, c("steel", 2))
    # Central top vault number concrete pediment
    cv.outline_box(50, 12, 78, 28, fill=c("steel", 2), border=c("kuro", 0), hi=c("steel", 4))
    hazard_stripes(cv, 52, 14, 76, 18, stripe_w=3)
    draw_text(cv, 59, 20, "18", fg=c("yellow", 4), sh=c("kuro", 0))

    # Massive sloped concrete portal cheeks / wing-walls (x=12..116, y=36..90)
    cv.outline_box(12, 36, 34, 90, fill=c("concrete", 3), border=c("concrete", 0), hi=c("concrete", 4), sh=c("concrete", 1))
    cv.outline_box(94, 36, 116, 90, fill=c("concrete", 2), border=c("concrete", 0), hi=c("concrete", 3), sh=c("concrete", 1))
    # Vertical hazard stripes framing the blast portal
    hazard_stripes(cv, 29, 38, 34, 88, stripe_w=4)
    hazard_stripes(cv, 94, 38, 99, 88, stripe_w=4)
    rust_patch(cv, 20, 62, 6, 8, seed=101)
    rust_patch(cv, 106, 58, 6, 9, seed=102)

    # Deeply recessed armored tunnel alcove (x=34..94, y=32..88)
    cv.rect(34, 32, 94, 88, c("kuro", 0))
    cv.rect(36, 34, 92, 86, c("asphalt", 1))
    # Curved vaulted ceiling arch inside alcove
    for x in range(36, 92):
        arch_y = 34 + int(((x - 64) / 28.0) ** 2 * 8)
        cv.vline(x, 32, arch_y, c("concrete", 1))
        cv.px(x, arch_y, c("steel", 1))

    # ICONIC TOOTHED GEAR VAULT BLAST DOOR (cx=64, cy=61, outer_r=23)
    gcx, gcy = 64, 61
    # Heavy hydraulic hinge arm on right side
    cv.outline_box(80, 55, 92, 67, fill=c("steel", 2), border=c("kuro", 0), hi=c("steel", 4))
    cv.rect(82, 58, 90, 64, c("yellow", 3))
    # 12 massive gear teeth around perimeter
    for i in range(12):
        ang = i * math.pi / 6.0
        tx = int(round(gcx + math.cos(ang) * 21))
        ty = int(round(gcy + math.sin(ang) * 21))
        cv.rect(tx - 3, ty - 3, tx + 4, ty + 4, c("steel", 1))
        cv.rect(tx - 2, ty - 2, tx + 3, ty + 3, c("steel", 4 if ty < gcy else 2))
    # Main steel gear disc
    cv.ellipse_fill(gcx, gcy, 19, 19, c("steel", 1))
    cv.ellipse_fill(gcx, gcy, 17, 17, c("steel", 3))
    cv.ellipse_fill(gcx - 1, gcy - 1, 14, 14, c("steel", 4))
    # Bold Vault yellow circular ring & central bar
    for y in range(gcy - 15, gcy + 16):
        for x in range(gcx - 15, gcx + 16):
            d = math.hypot(x - gcx, y - gcy)
            if 10.5 <= d <= 13.5:
                cv.px(x, y, c("yellow", 4 if (x + y) < gcx + gcy else 3))
    cv.rect(gcx - 13, gcy - 3, gcx + 14, gcy + 4, c("yellow", 3))
    cv.hline(gcx - 13, gcx + 14, gcy - 3, c("yellow", 5))
    # Central axial lock hub & Vault "18" stencil
    cv.ellipse_fill(gcx, gcy, 7, 7, c("steel", 1))
    cv.ellipse_fill(gcx, gcy, 6, 6, c("steel", 2))
    draw_text(cv, gcx - 4, gcy - 2, "18", fg=c("yellow", 5))
    rust_patch(cv, gcx + 9, gcy + 8, 4, 4, seed=108)

    # Heavy steel grated approach ramp at south entrance (x=30..98, y=84..93)
    cv.outline_box(30, 84, 98, 93, fill=c("tarmac", 2), border=c("kuro", 0), hi=c("steel", 4))
    for rx in range(34, 95, 6):
        cv.vline(rx, 86, 92, c("tarmac", 1))
        cv.vline(rx + 1, 86, 92, c("tarmac", 4))
    return cv


def make_bld_solar_power_shed() -> Canvas:
    """12. 태양광 축전지 변전소 (w=6, h=5 -> 96x80px)."""
    cv = Canvas(6, 5)
    # Contact shadow
    cv.rect(8, 73, 93, 78, c("asphalt", 0))
    cv.rect(87, 38, 93, 76, c("asphalt", 0))

    # Tilted 3/4 rooftop blue photovoltaic solar panel array (x=6..76, y=6..40)
    # Steel rack support frame underneath
    cv.outline_box(6, 8, 76, 40, fill=c("steel", 2), border=c("steel", 0), hi=c("steel", 5))
    # 3 columns x 2 rows of PV panels
    for py_i, py0 in enumerate((10, 24)):
        for px_i, px0 in enumerate((9, 31, 53)):
            pw, ph = 19, 12
            cv.outline_box(px0, py0, px0 + pw, py0 + ph, fill=c("blue", 2), border=c("steel", 5), sh=c("navy", 1))
            # Solar cell grid & specular diagonal sheen
            for cy_l in range(py0 + 1, py0 + ph - 1):
                for cx_l in range(px0 + 1, px0 + pw - 1):
                    d = (cx_l - px0) + (cy_l - py0)
                    if d in (6, 7):
                        col = c("blue", 5)
                    elif d in (8, 14):
                        col = c("blue", 4)
                    elif (cy_l - py0) < 5:
                        col = c("blue", 3)
                    else:
                        col = c("navy", 2)
                    cv.px(cx_l, cy_l, col)
            # Silver busbars
            cv.vline(px0 + 6, py0 + 1, py0 + ph - 1, c("blue", 4))
            cv.vline(px0 + 13, py0 + 1, py0 + ph - 1, c("blue", 4))
            cv.hline(px0 + 1, px0 + pw - 1, py0 + 6, c("navy", 1))
            # Cracked dusty wasteland panel on top-right
            if py_i == 0 and px_i == 2:
                draw_line(cv, px0 + 3, py0 + 2, px0 + 14, py0 + 10, c("coolwhite", 4))
                draw_line(cv, px0 + 9, py0 + 5, px0 + 15, py0 + 3, c("coolwhite", 3))
                rust_patch(cv, px0 + 13, py0 + 8, 4, 3, seed=65)

    # High-voltage ceramic transformer coils & copper bushings on right roof/side (x=76..90, y=14..44)
    cv.outline_box(75, 22, 89, 42, fill=c("steel", 3), border=c("steel", 0), hi=c("steel", 5))
    for cx_b in (78, 84):
        # Ribbed ceramic insulator coil
        for by in range(11, 23):
            w = 2 if by % 2 == 0 else 1
            cv.hline(cx_b - w, cx_b + w + 1, by, c("brick", 4 if by % 2 == 0 else 2))
        cv.px(cx_b, 9, c("teal", 5))  # Electric arc tip
        cv.px(cx_b, 10, c("steel", 5))

    # Substation concrete & steel front wall (x=8..88, y=40..74)
    cv.outline_box(8, 40, 88, 74, fill=c("concrete", 3), border=c("concrete", 0), hi=c("steel", 4), sh=c("concrete", 1))
    corrugated_wall(cv, 10, 42, 86, 65, ramp="steel", dark_i=1, mid_i=3, hi_i=4, period=4)
    # Bold yellow-and-black hazard stripe band across lower front wall (y=65..71)
    hazard_stripes(cv, 10, 65, 86, 71, stripe_w=4)
    rust_patch(cv, 34, 48, 5, 4, seed=71)

    # Battery charge meter & cooling louver grille on left (x=14..34, y=45..62)
    cv.outline_box(14, 45, 33, 62, fill=c("steel", 2), border=c("kuro", 0), hi=c("steel", 4))
    for ly in range(48, 60, 3):
        cv.hline(16, 25, ly, c("kuro", 0))
        cv.hline(16, 25, ly + 1, c("steel", 3))
    # LED charge status bars (green/yellow)
    cv.rect(27, 48, 31, 59, c("kuro", 0))
    cv.hline(28, 30, 50, c("green", 4))
    cv.hline(28, 30, 53, c("green", 4))
    cv.hline(28, 30, 56, c("yellow", 4))

    # High-voltage yellow diamond warning sign on right (x=64..78, y=46..59)
    cv.outline_box(65, 46, 79, 60, fill=c("yellow", 4), border=c("kuro", 0))
    # Lightning bolt icon
    draw_line(cv, 73, 48, 70, 53, c("kuro", 0))
    draw_line(cv, 70, 53, 74, 53, c("kuro", 0))
    draw_line(cv, 74, 53, 71, 58, c("kuro", 0))

    # Reinforced south service doorway (x=40..58, y=45..74)
    cv.outline_box(40, 45, 58, 74, fill=c("steel", 2), border=c("kuro", 0), hi=c("steel", 4))
    cv.outline_box(43, 48, 55, 62, fill=c("steel", 3), border=c("steel", 1))
    cv.rect(46, 51, 52, 56, c("glass", 4))
    cv.rect(53, 60, 55, 63, c("yellow", 4))
    cv.rect(39, 72, 59, 76, c("concrete", 4))
    return cv


def make_bld_armory_container() -> Canvas:
    """13. 중무장 컨테이너 무기고 (w=6, h=4 -> 96x64px)."""
    cv = Canvas(6, 4)
    # Contact shadow
    cv.rect(7, 57, 93, 62, c("asphalt", 0))
    cv.rect(88, 24, 94, 60, c("asphalt", 0))

    # Upper half-height turret/ammo container pod on left roof (x=10..46, y=3..18)
    cv.outline_box(10, 3, 46, 18, fill=c("midori", 3), border=c("midori", 0), hi=c("midori", 5), sh=c("midori", 1))
    for rx in range(13, 44, 4):
        cv.vline(rx, 9, 17, c("midori", 1))
    # Roof sandbag parapet on right half (x=50..84, y=9..18)
    sandbag_row(cv, 50, 13, count=4, bag_w=9, bag_h=5)

    # Main shipping container 3/4 corrugated roof plane (x=5..89, y=15..29)
    cv.outline_box(5, 15, 89, 29, fill=c("midori", 3), border=c("midori", 0), hi=c("midori", 5), sh=c("midori", 2))
    for rx in range(9, 86, 4):
        cv.vline(rx, 17, 28, c("midori", 2))
        cv.vline(rx + 1, 17, 28, c("midori", 4))
    # ISO corner castings in steel
    for cx_c, cy_c in ((5, 15), (85, 15), (5, 25), (85, 25)):
        cv.outline_box(cx_c, cy_c, cx_c + 4, cy_c + 4, fill=c("steel", 4), border=c("steel", 1))
    rust_patch(cv, 64, 21, 7, 4, seed=131)

    # Main olive-drab corrugated container front wall (x=5..89, y=29..59)
    corrugated_wall(cv, 5, 29, 89, 59, ramp="midori", dark_i=1, mid_i=2, hi_i=4, period=4)
    cv.vline(5, 29, 59, c("midori", 0))
    cv.vline(88, 29, 59, c("midori", 0))
    rust_patch(cv, 8, 50, 5, 5, seed=132)
    rust_patch(cv, 82, 48, 5, 6, seed=133)

    # Welded steel up-armor plates with horizontal recessed SLIT GUN PORTS (left & right)
    for gx0, gx1 in ((10, 34), (60, 84)):
        salvage_plate(cv, gx0, 33, gx1, 49, ramp="steel", base_i=3)
        # Sloped armored gun-port hood & dark firing slit
        cv.rect(gx0 + 3, 38, gx1 - 3, 43, c("kuro", 0))
        cv.hline(gx0 + 2, gx1 - 2, 37, c("steel", 5))
        cv.hline(gx0 + 3, gx1 - 3, 43, c("steel", 4))
        # Gun muzzle glint inside left port
        cv.rect(gx0 + 9, 40, gx0 + 13, 42, c("steel", 4))

    # Stenciled white military star on upper-left armor plate
    cv.px(22, 34, c("cream", 5))
    cv.hline(20, 25, 35, c("cream", 5))
    cv.px(21, 36, c("cream", 4))
    cv.px(23, 36, c("cream", 4))

    # Heavy double-locking central armory blast door (x=37..57, y=31..59)
    cv.outline_box(37, 31, 57, 59, fill=c("steel", 2), border=c("kuro", 0), hi=c("steel", 5))
    cv.vline(47, 32, 58, c("kuro", 0))
    # Vertical container locking rods
    cv.vline(41, 32, 58, c("steel", 4))
    cv.vline(53, 32, 58, c("steel", 4))
    # Red ordnance hazard band across door
    cv.rect(39, 42, 55, 46, c("red", 3))
    cv.hline(39, 55, 42, c("red", 4))
    cv.rect(36, 57, 58, 60, c("concrete", 3))
    return cv


# ===========================================================================
# PART C — 6 Perimeter & Road Ruin Structures (type="structure")
# ===========================================================================


def make_str_overpass_ruin() -> Canvas:
    """14. 끊어진 고속도로 고가 교각 (w=7, h=4 -> 112x64px)."""
    cv = Canvas(7, 4)

    # Twin weathered concrete T-piers & ground contact shadows (x=22..42 & 70..90, y=32..60)
    for px0 in (23, 71):
        cv.rect(px0 - 2, 56, px0 + 22, 62, c("asphalt", 0))
        # Flared pier footing
        cv.outline_box(px0 - 2, 52, px0 + 18, 59, fill=c("concrete", 2), border=c("concrete", 0), hi=c("concrete", 4))
        # Pier column shaft
        cv.outline_box(px0 + 1, 33, px0 + 15, 53, fill=c("concrete", 3), border=c("concrete", 0), sh=c("concrete", 1))
        cv.vline(px0 + 2, 34, 52, c("concrete", 4))
        # Deep shadow directly under deck soffit
        cv.rect(px0 + 1, 33, px0 + 15, 38, c("concrete", 1))
        # Exposed rusted rebar spalling on pier
        cv.rect(px0 + 7, 42, px0 + 12, 49, c("concrete", 1))
        cv.vline(px0 + 8, 43, 49, c("brick", 3))
        cv.vline(px0 + 10, 43, 49, c("brick", 4))
    # Fallen concrete rubble chunks between piers
    cv.outline_box(49, 53, 60, 59, fill=c("concrete", 3), border=c("concrete", 0), hi=c("concrete", 4))
    cv.rect(52, 57, 63, 60, c("asphalt", 0))

    # Elevated cracked highway deck (x=11..101, y=5..34)
    # North jersey parapet along back edge (y=5..10)
    for x in range(13, 99):
        if 52 <= x <= 57:  # Broken gap in north guardrail
            continue
        cv.vline(x, 5, 10, c("concrete", 4))
        cv.px(x, 5, c("concrete", 5))
    # 3/4 Asphalt roadbed surface (y=9..26) with jagged collapsed ends
    for y in range(9, 27):
        jag_l = 11 + ((y * 5 + 3) % 5)
        jag_r = 100 - ((y * 7 + 2) % 5)
        for x in range(jag_l, jag_r):
            col = c("tarmac", 2 if (x + y) % 7 != 0 else 3)
            cv.px(x, y, col)
        # Broken pale concrete fracture edge at left & right collapse
        cv.px(jag_l, y, c("concrete", 4))
        cv.px(jag_l + 1, y, c("concrete", 3))
        cv.px(jag_r - 1, y, c("concrete", 2))
        cv.px(jag_r - 2, y, c("concrete", 3))

    # Faded yellow dashed highway centerline (y=17..18) & white shoulder line
    for dx in range(18, 94, 12):
        cv.rect(dx, 17, dx + 7, 19, c("yellow", 3))
        cv.px(dx + 1, 17, c("yellow", 4))
    cv.hline(16, 95, 11, c("coolwhite", 2))
    # Transverse crack fissure across highway deck
    for y in range(9, 27):
        cx_f = 55 + ((y - 9) // 3) - 2
        cv.px(cx_f, y, c("asphalt", 0))
        cv.px(cx_f + 1, y, c("tarmac", 4))

    # South concrete deck parapet & deep box-girder fascia (y=25..35)
    for x in range(12, 100):
        if x < 14 or x > 97:
            continue
        cv.px(x, 25, c("concrete", 5))
        cv.vline(x, 26, 30, c("concrete", 3 if x < 55 or x > 59 else 1))
        cv.vline(x, 30, 35, c("concrete", 1))
        cv.px(x, 34, c("concrete", 0))
    rust_patch(cv, 38, 29, 6, 3, seed=141)
    rust_patch(cv, 76, 29, 7, 3, seed=142)

    # Protruding twisted rusty REBAR RODS jutting from collapsed left & right ends!
    for ry in (11, 15, 20, 24, 29):
        # Left rebar rods
        rlen = 6 + (ry % 4)
        cv.hline(12 - rlen, 14, ry, c("brick", 3 if ry % 2 else 2))
        cv.px(12 - rlen, ry + (1 if ry > 18 else -1), c("brick", 4))
        # Right rebar rods
        rlen_r = 6 + ((ry + 2) % 4)
        cv.hline(98, 98 + rlen_r, ry, c("brick", 2 if ry % 2 else 3))
        cv.px(98 + rlen_r - 1, ry + 1, c("steel", 2))
    return cv


def make_str_jersey_barrier_h() -> Canvas:
    """15. 콘크리트 도로 방호벽 가로 (w=4, h=2 -> 64x32px)."""
    cv = Canvas(4, 2)
    # Contact shadow
    cv.rect(4, 26, 62, 30, c("asphalt", 0))

    # Classic Jersey barrier profile (x=3..61):
    #   Top flat 3/4 ridge (y=5..10)
    #   Sloped upper face with hazard chevrons (y=10..19)
    #   Flared wide base foot (y=19..27) with forklift scupper slots
    cv.outline_box(5, 5, 59, 11, fill=c("concrete", 4), border=c("concrete", 0), hi=c("concrete", 6))
    cv.outline_box(4, 10, 60, 20, fill=c("concrete", 3), border=c("concrete", 0), hi=c("concrete", 4))
    cv.outline_box(2, 19, 62, 27, fill=c("concrete", 2), border=c("concrete", 0), hi=c("concrete", 4), sh=c("concrete", 1))

    # Yellow/black diagonal hazard chevron band across middle face (x=7..57, y=12..18)
    hazard_stripes(cv, 7, 12, 57, 18, stripe_w=4)
    # Weather/chip some hazard paint off in center-right
    cv.rect(36, 13, 44, 18, c("concrete", 3))
    cv.rect(38, 14, 42, 17, c("concrete", 2))

    # Chipped V-notch on top ridge exposing rusted rebar rods (x=22..31, y=5..11)
    cv.rect(22, 5, 31, 9, TRANSPARENT)
    cv.rect(23, 8, 30, 12, c("concrete", 1))
    cv.hline(22, 31, 8, c("brick", 3))
    cv.hline(24, 29, 6, c("brick", 4))
    cv.px(22, 9, c("concrete", 2))
    cv.px(30, 9, c("concrete", 4))

    # Forklift drainage slots along bottom foot
    cv.rect(14, 24, 22, 27, c("asphalt", 0))
    cv.rect(42, 24, 50, 27, c("asphalt", 0))
    # Vertical expansion joint & rust stain
    cv.vline(32, 6, 26, c("concrete", 1))
    rust_patch(cv, 12, 21, 4, 3, seed=151)
    return cv


def make_str_jersey_barrier_v() -> Canvas:
    """16. 콘크리트 도로 방호벽 세로 (w=2, h=3 -> 32x48px)."""
    cv = Canvas(2, 3)
    # Contact shadow
    cv.rect(7, 42, 29, 46, c("asphalt", 0))
    cv.rect(25, 8, 29, 44, c("asphalt", 0))

    # North-south Jersey barrier:
    #   Left flared base (x=5..11), top narrow ridge (x=11..21), right shaded slope & base (x=21..27)
    for y in range(4, 35):
        # Left flared foot & slope (lit from top-left)
        cv.px(5, y + 4, c("concrete", 0))
        cv.rect(6, y + 4, 9, y + 5, c("concrete", 3))
        cv.rect(9, y + 2, 12, y + 3, c("concrete", 4))
        # 3/4 Top flat ridge
        cv.rect(12, y, 20, y + 1, c("concrete", 5 if y < 18 else 4))
        cv.px(11, y, c("concrete", 1))
        cv.px(20, y, c("concrete", 1))
        # Right shaded slope & flared foot
        cv.rect(20, y + 2, 23, y + 3, c("concrete", 2))
        cv.rect(23, y + 4, 26, y + 5, c("concrete", 1))
        cv.px(26, y + 4, c("concrete", 0))
    cv.hline(11, 21, 4, c("concrete", 0))
    cv.hline(12, 20, 5, c("concrete", 6))

    # Hazard stripe patch along left visible slope (y=14..28)
    hazard_stripes(cv, 8, 15, 12, 29, stripe_w=3)

    # South cross-section trapezoidal end face (y=32..44) showing classic flared Jersey silhouette!
    for dy in range(12):
        y = 32 + dy
        half = 4 + (dy // 3) if dy < 7 else 6 + ((dy - 7) // 2)
        x0, x1 = 16 - half, 16 + half
        cv.hline(x0, x1, y, c("concrete", 2 if dy < 8 else 1))
        cv.px(x0, y, c("concrete", 0))
        cv.px(x1 - 1, y, c("concrete", 0))
        if dy == 0:
            cv.hline(x0 + 1, x1 - 1, y, c("concrete", 5))
    cv.hline(7, 25, 43, c("concrete", 0))

    # Chipped upper chunk with protruding rusty rebar rod
    cv.rect(13, 9, 19, 14, c("concrete", 2))
    cv.vline(15, 7, 14, c("brick", 3))
    cv.vline(17, 8, 13, c("brick", 4))
    return cv


def make_str_sandbag_mg_nest() -> Canvas:
    """17. 모래주머니 중기관총 진지 (w=4, h=3 -> 64x48px)."""
    cv = Canvas(4, 3)
    # Contact shadow
    cv.rect(6, 39, 60, 45, c("asphalt", 0))

    # Interior dugout dirt floor & olive ammo crate behind the bags (y=12..30)
    cv.ellipse_fill(32, 24, 22, 10, c("earth", 0))
    # Wooden & steel ammo crate on left interior (x=13..26, y=14..24)
    cv.outline_box(13, 14, 26, 24, fill=c("wood", 3), border=c("wood", 0), hi=c("cedar", 4), sh=c("wood", 1))
    cv.hline(14, 25, 18, c("steel", 2))

    # Curved U-shaped stacked sandbag parapet!
    # Left & right rear wings (y=15..29)
    for wing_x in (5, 49):
        sandbag_row(cv, wing_x, 23, count=1, bag_w=10, bag_h=5)
        sandbag_row(cv, wing_x, 19, count=1, bag_w=10, bag_h=5, stagger=1)
        sandbag_row(cv, wing_x + 1, 15, count=1, bag_w=9, bag_h=4)

    # Front curved multi-course sandbag wall (x=7..57, y=24..41) with central MG firing embrasure
    sandbag_row(cv, 7, 36, count=6, bag_w=9, bag_h=5, stagger=0)
    sandbag_row(cv, 8, 32, count=6, bag_w=9, bag_h=5, stagger=2)
    sandbag_row(cv, 9, 28, count=5, bag_w=10, bag_h=5, stagger=1)
    # Top course split left & right to leave central firing notch (x=26..39 open)
    sandbag_row(cv, 10, 24, count=2, bag_w=9, bag_h=5, stagger=0)
    sandbag_row(cv, 39, 24, count=2, bag_w=9, bag_h=5, stagger=0)

    # Mounted heavy scrap machinegun (Browning M2 / twin wasteland MG) on tripod!
    # Tripod legs behind receiver
    draw_line(cv, 32, 21, 24, 27, c("steel", 1))
    draw_line(cv, 33, 21, 41, 27, c("steel", 1))
    # Gunner spade grips at rear (y=11..16)
    cv.rect(29, 11, 31, 15, c("wood", 2))
    cv.rect(35, 11, 37, 15, c("wood", 2))
    cv.hline(29, 37, 14, c("steel", 2))
    # Heavy boxy steel receiver (x=29..37, y=15..26)
    cv.outline_box(29, 15, 37, 26, fill=c("steel", 2), border=c("kuro", 0), hi=c("steel", 4))
    # Green ammo box & brass 50-cal belt feeding from left (x=21..29, y=18..25)
    cv.outline_box(21, 18, 28, 25, fill=c("midori", 2), border=c("midori", 0), hi=c("midori", 4))
    for bx in range(26, 30):
        cv.px(bx, 19, c("yellow", 4))
        cv.px(bx, 21, c("yellow", 3))
    # Scrap gun shield plate across front of receiver (x=26..40, y=22..28)
    salvage_plate(cv, 26, 22, 40, 28, ramp="steel", base_i=3)
    rust_patch(cv, 37, 25, 2, 2, seed=171)
    # Perforated air-cooled heavy barrel & flash suppressor jutting south over sandbags (y=26..40)
    cv.rect(31, 26, 35, 36, c("kuro", 1))
    cv.vline(32, 26, 36, c("steel", 4))
    for py in range(28, 35, 2):
        cv.px(33, py, c("kuro", 0))
    # Heavy barrel tip & pronged muzzle brake extending to y=41
    cv.rect(32, 36, 34, 41, c("steel", 3))
    cv.px(31, 40, c("steel", 2))
    cv.px(34, 40, c("steel", 2))
    return cv


def make_str_ruined_billboard() -> Canvas:
    """18. 녹슨 대형 도로 광고판 (w=6, h=4 -> 96x64px)."""
    cv = Canvas(6, 4)

    # Twin weathered steel I-beam truss support towers (x=18..28 & 68..78, y=38..60)
    for tx in (18, 68):
        cv.rect(tx - 2, 56, tx + 14, 61, c("asphalt", 0))
        # Concrete footing block
        cv.outline_box(tx - 1, 53, tx + 11, 59, fill=c("concrete", 3), border=c("concrete", 0), hi=c("concrete", 5))
        # Twin vertical steel legs + diagonal truss cross-bracing
        cv.vline(tx + 1, 39, 54, c("steel", 1))
        cv.vline(tx + 2, 39, 54, c("steel", 4))
        cv.vline(tx + 7, 39, 54, c("steel", 2))
        cv.vline(tx + 8, 39, 54, c("kuro", 0))
        draw_line(cv, tx + 2, 41, tx + 7, 47, c("brick", 3))
        draw_line(cv, tx + 7, 47, tx + 2, 53, c("brick", 3))

    # 3/4 Top steel frame cap & overhead floodlight hoods (x=5..91, y=4..10)
    cv.outline_box(5, 5, 91, 10, fill=c("steel", 3), border=c("steel", 0), hi=c("steel", 5))
    for lx in (20, 48, 74):
        cv.rect(lx - 2, 2, lx + 3, 6, c("steel", 2))
        cv.hline(lx - 2, lx + 3, 2, c("steel", 5))

    # Main billboard frame (x=5..91, y=9..40)
    cv.outline_box(5, 9, 91, 40, fill=c("brick", 2), border=c("steel", 0), sh=c("steel", 1))

    # Peeling retro Fallout soda/shelter graphic (x=8..88, y=11..38)
    # Left half: vibrant retro red background (`red[3]`) + cream sunburst
    cv.rect(8, 11, 52, 38, c("red", 3))
    cv.rect(8, 11, 52, 14, c("red", 4))
    # Right half: pre-war Vault shelter blue (`blue[2..3]`) with yellow shelter arrow
    cv.rect(52, 11, 88, 38, c("blue", 2))
    cv.rect(52, 11, 88, 15, c("blue", 3))

    # Retro glass fizzing SODA BOTTLE angled on left (x=13..25, y=13..36)
    cv.rect(17, 13, 21, 17, c("yellow", 4))  # Bottle cap
    cv.rect(17, 17, 21, 21, c("glass", 5))   # Neck
    cv.outline_box(14, 21, 24, 36, fill=c("brick", 1), border=c("cream", 5), hi=c("red", 4))
    cv.rect(15, 25, 23, 30, c("cream", 6))   # White soda ribbon label
    cv.hline(16, 22, 27, c("red", 3))
    # Bold retro "COLA" lettering on cream banner (x=27..50, y=16..25)
    cv.outline_box(26, 15, 51, 25, fill=c("cream", 5), border=c("red", 1))
    draw_text(cv, 28, 18, "COLA", fg=c("red", 3))

    # Right half: yellow Vault sunburst emblem & shelter arrow
    cv.ellipse_fill(70, 22, 7, 7, c("yellow", 4))
    cv.ellipse_fill(70, 22, 4, 4, c("blue", 2))
    cv.rect(63, 21, 78, 24, c("yellow", 4))
    # Shelter directional arrow below
    cv.rect(60, 31, 76, 34, c("cream", 5))
    draw_line(cv, 76, 29, 80, 32, c("cream", 5))
    draw_line(cv, 76, 35, 80, 32, c("cream", 5))

    # WASTELAND RUIN DAMAGE: missing upper-right corner slats & diagonal peeling poster strips!
    # Exposed rusty steel backing & open sky holes (x=76..89, y=11..22)
    cv.rect(78, 11, 88, 21, c("steel", 1))
    for hy in range(13, 20, 3):
        cv.rect(80, hy, 87, hy + 2, TRANSPARENT)
    # Torn diagonal paper tear exposing rusted corrugated backing (x=44..58, y=24..38)
    for dy in range(14):
        tx0 = 45 + dy // 2
        cv.hline(tx0, tx0 + 8, 24 + dy, c("brick", 2 if dy % 3 else 1))
        # Curled cream paper edge along tear
        cv.px(tx0 - 1, 24 + dy, c("cream", 4))
        cv.px(tx0 + 8, 24 + dy, c("cream", 3))
    rust_patch(cv, 35, 32, 5, 4, seed=181)

    # Maintenance steel catwalk grating projecting along bottom of billboard (x=4..92, y=39..45)
    cv.outline_box(4, 39, 92, 44, fill=c("tarmac", 2), border=c("kuro", 0), hi=c("steel", 4))
    # Catwalk handrail
    cv.hline(6, 90, 37, c("steel", 3))
    for rx in range(8, 90, 10):
        cv.vline(rx, 37, 43, c("steel", 2))
    return cv


def make_str_rad_checkpoint_gate() -> Canvas:
    """19. 방사능 검문소 차단봉 게이트 (w=6, h=3 -> 96x48px)."""
    cv = Canvas(6, 3)
    # Contact shadows
    cv.rect(4, 39, 41, 45, c("asphalt", 0))
    cv.rect(40, 38, 82, 41, c("asphalt", 0))
    cv.rect(77, 38, 94, 45, c("asphalt", 0))

    # LEFT ARMORED GUARD POST BOOTH (x=5..31, y=5..42)
    # 3/4 Sloped corrugated steel roof (y=5..16) + rotating amber beacon
    cv.outline_box(4, 6, 32, 16, fill=c("steel", 3), border=c("steel", 0), hi=c("steel", 5), sh=c("steel", 2))
    for rx in range(7, 30, 4):
        cv.vline(rx, 8, 15, c("steel", 2))
    cv.rect(16, 2, 20, 6, c("yellow", 4))
    cv.px(17, 3, c("yellow", 5))
    cv.hline(15, 21, 6, c("steel", 1))

    # Guard booth olive & concrete armored walls (x=6..30, y=16..42)
    cv.outline_box(6, 16, 30, 42, fill=c("midori", 2), border=c("kuro", 0), hi=c("midori", 4), sh=c("midori", 1))
    # Tinted observation window across upper booth (x=9..27, y=18..26)
    cv.outline_box(9, 18, 27, 26, fill=c("glass", 2), border=c("steel", 1))
    draw_line(cv, 11, 24, 16, 19, c("glass", 5))
    cv.rect(20, 21, 24, 25, c("yellow", 3))  # Guard lamp glow

    # RADIATION TREFOIL WARNING SIGN mounted on booth front (x=11..25, y=28..40)
    cv.outline_box(11, 28, 25, 40, fill=c("yellow", 4), border=c("kuro", 0), hi=c("yellow", 5))
    # Classic 3-blade radiation trefoil in kuro[0] around (18, 34)
    cv.px(18, 34, c("kuro", 0))
    # Top-left, top-right, and bottom blades
    cv.rect(14, 30, 17, 33, c("kuro", 0))
    cv.rect(20, 30, 23, 33, c("kuro", 0))
    cv.rect(17, 36, 20, 39, c("kuro", 0))
    rust_patch(cv, 8, 36, 3, 4, seed=191)

    # Mechanical boom pivot pedestal beside guard booth (x=31..40, y=20..42)
    cv.outline_box(31, 20, 40, 26, fill=c("yellow", 4), border=c("kuro", 0), hi=c("yellow", 5))
    cv.outline_box(31, 25, 40, 42, fill=c("steel", 2), border=c("kuro", 0), hi=c("steel", 4))
    cv.ellipse_fill(35, 29, 3, 3, c("steel", 4))
    cv.px(35, 29, c("kuro", 0))

    # Striped yellow-and-black BOOM ARM spanning across road (x=38..83, y=26..31)
    cv.hline(38, 83, 25, c("kuro", 0))
    hazard_stripes(cv, 38, 26, 83, 30, stripe_w=4)
    cv.hline(38, 83, 30, c("kuro", 0))
    # Red STOP placard hanging under center of boom arm (x=54..66, y=31..38)
    cv.vline(56, 30, 32, c("steel", 3))
    cv.vline(64, 30, 32, c("steel", 3))
    cv.outline_box(53, 31, 68, 39, fill=c("red", 3), border=c("white", 5))
    cv.hline(55, 66, 34, c("white", 6))
    cv.hline(55, 66, 35, c("white", 5))

    # RIGHT CATCH POST + SANDBAG BOLLARD (x=78..93, y=19..42)
    cv.outline_box(81, 19, 90, 42, fill=c("concrete", 3), border=c("concrete", 0), hi=c("concrete", 5))
    hazard_stripes(cv, 82, 22, 89, 32, stripe_w=3)
    # Catch fork holding tip of boom arm
    cv.rect(79, 25, 83, 32, c("steel", 2))
    # Sandbags stacked around right catch post base
    sandbag_row(cv, 77, 37, count=2, bag_w=9, bag_h=5)
    return cv


# ===========================================================================
# Batch assembly & verification
# ===========================================================================


def build_all() -> list[dict]:
    return [
        # --- Part A: 5 Seamless 4x4 Ground Terrains ---
        {
            "id": "wl-f18-ter-wasteland-dust",
            "name": "황무지 메마른 황토 먼지땅",
            "type": "terrain",
            "place": "ground",
            "w": 4,
            "h": 4,
            "tags": ["wasteland", "terrain", "ground", "dust", "ochre", "soil", "cracked"],
            "description": "갈라진 건열과 황토 먼지가 바람에 쓸린 포스트 아포칼립스 황무지 기본 지형 타일.",
            "canvas": make_ter_wasteland_dust(),
        },
        {
            "id": "wl-f18-ter-rad-sludge",
            "name": "방사능 형광 폐수 웅덩이",
            "type": "terrain",
            "place": "ground",
            "passage": "blocked",
            "w": 4,
            "h": 4,
            "tags": ["wasteland", "terrain", "ground", "radiation", "sludge", "toxic", "hazard"],
            "description": "유독성 기포와 올리브빛 형광 부유물이 소용돌이치는 통행 불가 방사능 폐수 지형.",
            "canvas": make_ter_rad_sludge(),
        },
        {
            "id": "wl-f18-ter-rubble-gravel",
            "name": "붕괴 콘크리트 파편 자갈땅",
            "type": "terrain",
            "place": "ground",
            "w": 4,
            "h": 4,
            "tags": ["wasteland", "terrain", "ground", "rubble", "concrete", "gravel", "ruins"],
            "description": "무너진 회색 콘크리트 판석 조각과 파쇄 자갈이 깔린 폐허 지면 타일.",
            "canvas": make_ter_rubble_gravel(),
        },
        {
            "id": "wl-f18-ter-rusted-grating",
            "name": "녹슨 철판 그레이팅 바닥",
            "type": "terrain",
            "place": "ground",
            "w": 4,
            "h": 4,
            "tags": ["wasteland", "terrain", "ground", "steel", "grating", "industrial", "rusted"],
            "description": "리벳과 다이아몬드 미끄럼 방지 돌기가 박힌 산화 철판 산업용 바닥 지형.",
            "canvas": make_ter_rusted_grating(),
        },
        {
            "id": "wl-f18-ter-bunker-tile",
            "name": "지하 볼트 방공호 리놀륨 타일",
            "type": "terrain",
            "place": "ground",
            "w": 4,
            "h": 4,
            "tags": ["wasteland", "terrain", "ground", "vault", "bunker", "linoleum", "indoor"],
            "description": "모서리가 닳고 세월의 흔적이 남은 지하 볼트 방공호 시설용 리놀륨 바닥 타일.",
            "canvas": make_ter_bunker_tile(),
        },
        # --- Part B: 8 Settlement Buildings ---
        {
            "id": "wl-f18-bld-rust-diner",
            "name": "폐허 레트로 다이너 식당",
            "type": "building",
            "w": 7,
            "h": 5,
            "tags": ["wasteland", "building", "diner", "retro", "settlement", "shop"],
            "description": "청록색·스테인리스 유선형 외벽에 녹 얼룩과 옥상 에어컨, 네온 커피컵 간판이 남은 폐허 다이너 식당.",
            "canvas": make_bld_rust_diner(),
        },
        {
            "id": "wl-f18-bld-scrap-clinic",
            "name": "생존자 응급 의무소",
            "type": "building",
            "w": 6,
            "h": 5,
            "tags": ["wasteland", "building", "clinic", "medical", "settlement", "hospital"],
            "description": "흰색 골함석 외벽의 붉은 십자 표식과 모래주머니 방호벽, 소형 발전기를 갖춘 생존자 의무소.",
            "canvas": make_bld_scrap_clinic(),
        },
        {
            "id": "wl-f18-bld-radio-shack",
            "name": "황무지 단파 통신소",
            "type": "building",
            "w": 6,
            "h": 6,
            "tags": ["wasteland", "building", "radio", "antenna", "bunker", "communication"],
            "description": "옥상 파라볼라 접시와 철골 송신탑, 노란 불빛이 새어 나오는 창문을 지닌 콘크리트 단파 통신소.",
            "canvas": make_bld_radio_shack(),
        },
        {
            "id": "wl-f18-bld-scavenger-saloon",
            "name": "고철 주점 살룬",
            "type": "building",
            "w": 7,
            "h": 5,
            "tags": ["wasteland", "building", "saloon", "bar", "tavern", "settlement"],
            "description": "덧댄 양철·목재 판자와 유리병 전구 줄이 매달린 차양 아래 따뜻한 주황 불빛이 새어 나오는 고철 주점.",
            "canvas": make_bld_scavenger_saloon(),
        },
        {
            "id": "wl-f18-bld-hydro-dome",
            "name": "폐수 정화 수경재배 온실",
            "type": "building",
            "w": 6,
            "h": 5,
            "tags": ["wasteland", "building", "greenhouse", "hydroponic", "dome", "farm"],
            "description": "녹슨 철골 지오데식 유리 돔 너머로 수경재배 작물과 정화 물탱크가 보이는 황무지 온실.",
            "canvas": make_bld_hydro_dome(),
        },
        {
            "id": "wl-f18-bld-vault-blast-entry",
            "name": "지하 방공호 기어 방폭문 입구",
            "type": "building",
            "w": 8,
            "h": 6,
            "tags": ["wasteland", "building", "vault", "bunker", "blast-door", "entrance"],
            "description": "거대한 콘크리트 옹벽 안쪽에 노란색·강철 톱니 기어형 방폭문이 박힌 지하 볼트 방공호 입구.",
            "canvas": make_bld_vault_blast_entry(),
        },
        {
            "id": "wl-f18-bld-solar-power-shed",
            "name": "태양광 축전지 변전소",
            "type": "building",
            "w": 6,
            "h": 5,
            "tags": ["wasteland", "building", "solar", "power", "substation", "industrial"],
            "description": "기울어진 청색 태양광 패널 지붕과 고압 변압 코일, 노랑·검정 경고 띠가 둘러진 축전지 변전소.",
            "canvas": make_bld_solar_power_shed(),
        },
        {
            "id": "wl-f18-bld-armory-container",
            "name": "중무장 컨테이너 무기고",
            "type": "building",
            "w": 6,
            "h": 4,
            "tags": ["wasteland", "building", "armory", "container", "bunker", "military"],
            "description": "국방색 컨테이너에 장갑판과 사격 총안구, 이중 잠금 철문을 용접한 중무장 무기고.",
            "canvas": make_bld_armory_container(),
        },
        # --- Part C: 6 Perimeter & Road Ruin Structures ---
        {
            "id": "wl-f18-str-overpass-ruin",
            "name": "끊어진 고속도로 고가 교각",
            "type": "structure",
            "w": 7,
            "h": 4,
            "tags": ["wasteland", "structure", "highway", "overpass", "bridge", "ruins"],
            "description": "양끝이 무너져 붉게 녹슨 철근이 삐죽 튀어나온 아스팔트 상판과 쌍둥이 콘크리트 고가 교각.",
            "canvas": make_str_overpass_ruin(),
        },
        {
            "id": "wl-f18-str-jersey-barrier-h",
            "name": "콘크리트 도로 방호벽 가로",
            "type": "structure",
            "w": 4,
            "h": 2,
            "tags": ["wasteland", "structure", "barrier", "concrete", "roadblock", "horizontal"],
            "description": "상단이 깨져 철근이 드러나고 노랑·검정 경고 사선이 칠해진 가로형 콘크리트 저지 방호벽.",
            "canvas": make_str_jersey_barrier_h(),
        },
        {
            "id": "wl-f18-str-jersey-barrier-v",
            "name": "콘크리트 도로 방호벽 세로",
            "type": "structure",
            "w": 2,
            "h": 3,
            "tags": ["wasteland", "structure", "barrier", "concrete", "roadblock", "vertical"],
            "description": "사다리꼴 단면과 노출 철근 디테일이 살아 있는 세로 배치형 콘크리트 도로 방호벽.",
            "canvas": make_str_jersey_barrier_v(),
        },
        {
            "id": "wl-f18-str-sandbag-mg-nest",
            "name": "모래주머니 중기관총 진지",
            "type": "structure",
            "w": 4,
            "h": 3,
            "tags": ["wasteland", "structure", "sandbag", "machinegun", "defense", "turret"],
            "description": "반원형으로 쌓은 마대 모래주머니 방벽 위로 탄띠 급탄식 고철 중기관총을 거치한 방어 진지.",
            "canvas": make_str_sandbag_mg_nest(),
        },
        {
            "id": "wl-f18-str-ruined-billboard",
            "name": "녹슨 대형 도로 광고판",
            "type": "structure",
            "w": 6,
            "h": 4,
            "tags": ["wasteland", "structure", "billboard", "sign", "retro", "roadside"],
            "description": "녹슨 철골 트러스 위에 복고풍 콜라병·방공호 포스터가 찢겨 벗겨진 채 서 있는 대형 도로 광고판.",
            "canvas": make_str_ruined_billboard(),
        },
        {
            "id": "wl-f18-str-rad-checkpoint-gate",
            "name": "방사능 검문소 차단봉 게이트",
            "type": "structure",
            "w": 6,
            "h": 3,
            "tags": ["wasteland", "structure", "checkpoint", "gate", "radiation", "barrier"],
            "description": "방사능 삼엽 표지판이 붙은 초소와 노랑·검정 줄무늬 차단봉, 정지 표지판으로 구성된 검문소 게이트.",
            "canvas": make_str_rad_checkpoint_gate(),
        },
    ]


def main() -> None:
    items = build_all()
    assert len(items) == 19, f"Expected 19 items, got {len(items)}"
    verify_and_publish(WORKER_ID, THEME_SLUG, items)


if __name__ == "__main__":
    main()
