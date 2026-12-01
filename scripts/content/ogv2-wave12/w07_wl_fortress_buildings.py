#!/usr/bin/env python3
"""Wave 1+2 object-gen-v2 Worker W07 — Wasteland-Ruins Fortress, Buildings & Terrains.

Produces 4 toroidal-seamless 4x4 low-contrast ground tiles (`place="ground"`) and
8 post-apocalyptic Wasteland settlement structures (`theme_slug="wasteland-ruins"`),
strictly locked to `fable-city.json` with binary alpha and zero `#000000`.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _pal import Canvas, TRANSPARENT, c, verify_and_publish  # noqa: E402


# ---------------------------------------------------------------------------
# Shared Pixel-Art Helpers
# ---------------------------------------------------------------------------

def _hash2(x: int, y: int, seed: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFF


def draw_corrugated_panel(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str,
    dark_i: int = 1,
    mid_i: int = 2,
    lit_i: int = 3,
    hi_i: int = 4,
    period: int = 4,
    vertical: bool = True,
    rust_seed: int = 0,
) -> None:
    """Draw weathered corrugated metal sheeting with subtle rust streaks and rivets."""
    for y in range(y0, y1):
        for x in range(x0, x1):
            t = (x - x0) % period if vertical else (y - y0) % period
            if t == 0:
                col = c(ramp, lit_i)
            elif t == 1:
                col = c(ramp, hi_i if (y - y0) < 4 else mid_i)
            elif t == period - 1:
                col = c(ramp, dark_i)
            else:
                col = c(ramp, mid_i)
            # Top & bottom sheet edge bevel
            if y == y0:
                col = c(ramp, hi_i)
            elif y == y1 - 1:
                col = c(ramp, max(0, dark_i - 1))
            cv.px(x, y, col)

    if rust_seed > 0:
        for x in range(x0 + 1, x1 - 1):
            h = _hash2(x, y0, rust_seed)
            if h % 9 == 0:
                rlen = 2 + (h % max(2, min(8, (y1 - y0) // 2)))
                for dy in range(rlen):
                    yy = y1 - 2 - dy
                    if yy > y0 + 1:
                        cv.px(x, yy, c("cha", 2 if dy == 0 else 3))
            if h % 13 == 0 and y0 + 2 < y1 - 2:
                rlen2 = 1 + (h % 4)
                for dy in range(rlen2):
                    cv.px(x, y0 + 1 + dy, c("cha", 3 if dy > 0 else 2))


def draw_hazard_stripes(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    band: int = 4,
    invert: bool = False,
) -> None:
    """Yellow-and-kuro diagonal caution stripes with weathered top/bottom trim."""
    for y in range(y0, y1):
        for x in range(x0, x1):
            d = (x - x0 + (y - y0 if not invert else -(y - y0))) // band
            if d % 2 == 0:
                yi = 4 if y == y0 else (2 if y == y1 - 1 else 3)
                cv.px(x, y, c("yellow", yi))
            else:
                ki = 2 if y == y0 else 1
                cv.px(x, y, c("kuro", ki))


def draw_tire_stack(cv: Canvas, cx: int, y_bottom: int, count: int = 2, rx: int = 6) -> None:
    """3/4 top-down stacked scrap rubber tires with tread ribs and top rim opening."""
    for i in range(count):
        yc = y_bottom - 3 - i * 4
        # Outer rubber body
        cv.ellipse_fill(cx, yc + 1, rx, 3.2, c("kuro", 0))
        cv.ellipse_fill(cx, yc, rx, 3.0, c("kuro", 2))
        cv.ellipse_fill(cx - 0.5, yc - 0.5, rx - 1, 2.2, c("kuro", 3))
        # Inner tire cavity
        cv.ellipse_fill(cx, yc - 0.3, max(2.0, rx - 3.2), 1.4, c("kuro", 0))
        # Tread notches on front face
        for tx in range(cx - rx + 1, cx + rx, 2):
            cv.px(tx, yc + 2, c("kuro", 1))
            cv.px(tx, yc + 3, c("kuro", 0))


def draw_barbed_coil(cv: Canvas, x0: int, x1: int, y_base: int) -> None:
    """Connected helical razor-wire coil mounted on Y-brackets along `y_base` (zero floating pixels)."""
    # Continuous tension wire + helical loops touching `y_base`
    cv.hline(x0, x1, y_base - 2, c("steel", 1))
    for x in range(x0, x1):
        phase = (x - x0) % 6
        if phase in (0, 5):
            cv.px(x, y_base, c("steel", 2))
            cv.px(x, y_base - 1, c("steel", 3))
        elif phase in (1, 4):
            cv.px(x, y_base - 3, c("steel", 3))
            cv.px(x, y_base - 1, c("steel", 1))
        else:
            cv.px(x, y_base - 4, c("steel", 4))
            if phase == 2:
                cv.px(x, y_base - 3, c("steel", 5))  # barb glint
        # Angle-iron Y-support post every 12px anchoring coil to top rail
        if (x - x0) % 12 == 0:
            cv.vline(x, y_base - 4, y_base + 1, c("steel", 2))


def draw_drum_34(cv: Canvas, x0: int, y0: int, ramp: str = "orange", w: int = 12, h: int = 16) -> None:
    """3/4 steel 55-gallon drum barrel (`w x h`)."""
    cx = x0 + w / 2.0
    # Body cylinder
    for y in range(y0 + 3, y0 + h - 1):
        for x in range(x0 + 1, x0 + w - 1):
            rel = (x - x0) / max(1, w - 1)
            idx = 4 if rel < 0.28 else (3 if rel < 0.62 else (2 if rel < 0.85 else 1))
            if y in (y0 + 7, y0 + 11):  # rolling hoops
                idx = min(5, idx + 1) if rel < 0.6 else max(0, idx - 1)
            cv.px(x, y, c(ramp, idx))
        cv.px(x0, y, c(ramp, 0))
        cv.px(x0 + w - 1, y, c(ramp, 0))
    # Bottom curved skirt
    cv.hline(x0 + 2, x0 + w - 2, y0 + h - 1, c(ramp, 0))
    # Top 3/4 rim ellipse
    cv.ellipse_fill(cx, y0 + 3, w / 2.0 - 0.5, 2.6, c("steel", 1))
    cv.ellipse_fill(cx, y0 + 2.8, w / 2.0 - 1.5, 1.8, c(ramp, 3))
    cv.px(int(cx) - 2, y0 + 2, c("kuro", 1))  # bung cap
    cv.px(int(cx) + 2, y0 + 3, c("steel", 4))


# ---------------------------------------------------------------------------
# 1-4: Seamless 4x4 (64x64) Low-Contrast Ground Tiles (`place="ground"`)
# ---------------------------------------------------------------------------

def build_ter_cracked_tarmac() -> Canvas:
    """`wl-w12-ter-cracked-tarmac` (4x4): ONLY `tarmac[1..4]` (dL = 10.44 <= 14.4)."""
    cv = Canvas(4, 4, c("tarmac", 2))
    W = H = 64

    def p(x: int, y: int, idx: int) -> None:
        cv.px(x % W, y % H, c("tarmac", max(1, min(4, idx))))

    # 1) Rolled weathered asphalt base in 3-5px horizontal aggregate runs (tarmac 2 & 3)
    for y in range(H):
        x = 0
        while x < W:
            h = _hash2(x // 4, y, 101)
            run = 3 + (h % 4)
            tone = 3 if (h % 5 in (0, 1)) else 2
            for dx in range(run):
                if x + dx < W:
                    p(x + dx, y, tone)
            x += run

    # 2) Weathered road slab expansion joints (broken/segmented, 32px toroidal cadence)
    for sy in (15, 47):
        for x in range(W):
            if (x + sy) % 11 not in (0, 1):
                p(x, sy, 1)
                if (x + sy) % 5 in (1, 2):
                    p(x, sy + 1, 4)
                else:
                    p(x, sy + 1, 3)
    for row_band, sx in ((0, 23), (1, 55)):
        y_start = row_band * 32
        for dy in range(32):
            y = y_start + dy
            if dy % 9 not in (0, 1):
                p(sx, y, 1)
                if dy % 4 == 2:
                    p(sx + 1, y, 4)

    # 3) Toroidal branching asphalt crack networks + spalled lip highlights
    cracks = [
        # (start_x, start_y, steps_list_of_(dx, dy))
        (6, 5, [(1, 1), (1, 0), (1, 1), (0, 1), (1, 1), (1, 0), (1, 1), (1, 1), (0, 1), (1, 0), (1, 1), (1, 0), (1, -1), (1, 0)]),
        (11, 10, [(0, 1), (-1, 1), (0, 1), (-1, 1), (-1, 0), (0, 1)]),
        (38, 22, [(1, 0), (1, 1), (1, 0), (0, 1), (1, 1), (1, 0), (1, 1), (1, 0), (1, 1), (0, 1), (1, 1), (1, 0)]),
        (43, 26, [(0, -1), (1, -1), (1, -1), (0, -1), (1, 0)]),
        (52, 50, [(1, 1), (1, 0), (1, 1), (1, 1), (1, 0), (0, 1), (1, 1), (1, 0), (1, 1), (1, 0), (1, 1), (1, 1)]),
        (58, 56, [(-1, 1), (-1, 1), (0, 1), (-1, 1), (-1, 0)]),
        (18, 36, [(1, 0), (1, 1), (1, 0), (1, -1), (1, 0), (1, 1), (1, 1), (0, 1), (1, 0)]),
    ]
    for cx, cy, steps in cracks:
        x, y = cx, cy
        for i, (dx, dy) in enumerate(steps):
            x += dx
            y += dy
            # Shoulder transition so adj_oklab_dl stays very low
            p(x, y - 1, 3)
            p(x - 1, y, 3)
            p(x, y, 1)
            if i % 3 == 1:
                p(x + 1, y + 1, 4)
            else:
                p(x + 1, y + 1, 3)

    # 4) Subtle 2x2 aggregate patches (tarmac 4 & tarmac 1 buffered by 2/3)
    patches = [(14, 24, 4), (46, 8, 4), (29, 53, 4), (3, 42, 4), (34, 40, 1), (60, 19, 1)]
    for px0, py0, ti in patches:
        p(px0, py0, ti)
        p(px0 + 1, py0, ti)
        p(px0 + 2, py0, 3 if ti == 4 else 2)

    return cv


def build_ter_rust_dust() -> Canvas:
    """`wl-w12-ter-rust-dust` (4x4): ONLY `earth[1..4]` (horizontal wind-rippled hardpan + pebbles)."""
    cv = Canvas(4, 4, c("earth", 2))
    W = H = 64

    def p(x: int, y: int, idx: int) -> None:
        cv.px(x % W, y % H, c("earth", max(1, min(4, idx))))

    # 1) Horizontal wind-scoured wasteland hardpan strata (3-6px horizontal runs of earth[2] & earth[3])
    for y in range(H):
        x = 0
        while x < W:
            h = _hash2(x // 5, y, 211)
            run = 4 + (h % 4)
            wave_bias = 1 if math.sin(2.0 * math.pi * y / 16.0 + 0.5 * math.sin(2.0 * math.pi * x / 32.0)) > 0.1 else 0
            tone = 3 if ((h % 3 == 0) or wave_bias) else 2
            for dx in range(run):
                if x + dx < W:
                    p(x + dx, y, tone)
            x += run

    # 2) Gently curved horizontal wind-ripple crests (3/4 top-down perspective, never diagonal stripes)
    ripples = [
        (3, 6, 22), (34, 8, 20), (16, 18, 24), (46, 22, 20),
        (4, 31, 19), (30, 35, 22), (12, 46, 23), (44, 50, 21), (22, 59, 20),
    ]
    for rx, ry, rlen in ripples:
        for i in range(rlen):
            arch = 1 if (rlen // 4 <= i <= 3 * rlen // 4) else 0
            xx = rx + i
            yy = ry - arch
            if 2 <= i <= rlen - 3:
                p(xx, yy, 4)          # sunlit windward sand lip
            p(xx, yy + 1, 3)
            if 3 <= i <= rlen - 4:
                p(xx, yy + 2, 1)      # leeward shallow shadow trough
            p(xx, yy + 3, 2)

    # 3) Shallow desiccated hardpan cracks & rust-shale pebbles
    for cx0, cy0, clen in ((8, 24, 7), (49, 14, 6), (38, 43, 8), (6, 54, 7)):
        for k in range(clen):
            p(cx0 + k, cy0 + (k // 3), 1)
            p(cx0 + k, cy0 + (k // 3) - 1, 3)

    pebbles = [
        (11, 12), (28, 4), (56, 17), (41, 28), (19, 38),
        (59, 39), (26, 51), (48, 58), (7, 61),
    ]
    for px0, py0 in pebbles:
        p(px0, py0, 4)
        p(px0 + 1, py0, 3)
        p(px0, py0 + 1, 1)
        p(px0 + 1, py0 + 1, 2)

    return cv


def build_ter_bunker_slab() -> Canvas:
    """`wl-w12-ter-bunker-slab` (4x4): ONLY `lane[0..4]` (dL = 12.82 <= 14)."""
    cv = Canvas(4, 4, c("lane", 2))
    W = H = 64

    def p(x: int, y: int, idx: int) -> None:
        cv.px(x % W, y % H, c("lane", max(0, min(4, idx))))

    # Beodeul-scale precast bunker slabs: 8px course height (8 courses in 64px), 16px width staggered by 8px
    for y in range(H):
        course = y // 8
        ry = y % 8
        stagger = 8 if (course % 2 == 1) else 0
        for x in range(W):
            slab_col = ((x + stagger) % W) // 16
            rx = (x + stagger) % 16
            slab_hash = _hash2(slab_col, course, 303)
            base_tone = 2 if (slab_hash % 3 != 0) else 3

            if ry == 7:
                # 1px horizontal mortar groove (lane[0] with periodic lane[1] wear)
                p(x, y, 1 if (rx in (0, 7, 8)) else 0)
            elif rx == 0:
                # 1px vertical joint
                p(x, y, 0 if (2 <= ry <= 5) else 1)
            elif ry == 0:
                # Partial top-edge highlight (~6-8% of total pixels, never 4-sided box)
                if 2 <= rx <= 11 and ((rx + course) % 4 != 0):
                    p(x, y, 4)
                else:
                    p(x, y, 3)
            elif rx == 1 and 1 <= ry <= 4:
                p(x, y, 3)
            else:
                # Subtle brushed concrete grain in 3-4px horizontal runs
                grain = _hash2((x // 4), y, 311) % 5
                tone = base_tone
                if grain == 0:
                    tone = min(3, base_tone + 1)
                elif grain == 1 and ry >= 4:
                    tone = 1
                p(x, y, tone)

        # Corner tie-bolt dimples on alternate slabs (gives authentic bunker floor plate feel)
        if ry == 2:
            for s_idx in range(4):
                if (s_idx + course) % 2 == 0:
                    bx = (s_idx * 16 - stagger) % W
                    p(bx + 2, y, 1)
                    p(bx + 13, y, 1)

    # Hairline bunker floor stress cracks (subtle lane[0]/lane[1])
    for x0, y0, ln in ((11, 10, 6), (42, 26, 7), (26, 50, 6)):
        for k in range(ln):
            p(x0 + k, y0 + (k // 2), 1 if k in (0, ln - 1) else 0)
            p(x0 + k, y0 + (k // 2) + 1, 3)

    return cv


def build_ter_toxic_sludge() -> Canvas:
    """`wl-w12-ter-toxic-sludge` (4x4, `passage="blocked"`):
    ONLY `{lawn[1], moss[2], lawn[2], moss[3]}` inside `moss[1..3] + lawn[1..2]` narrow band (`dL = 12.06 <= 15`).
    """
    cv = Canvas(4, 4, c("lawn", 1))
    W = H = 64
    # Ordered narrow-band palette from darkest to lightest Oklab L:
    # 0: lawn[1] (47.10), 1: moss[2] (47.88), 2: lawn[2] (52.50), 3: moss[3] (59.16)
    BAND = [c("lawn", 1), c("moss", 2), c("lawn", 2), c("moss", 3)]

    def p(x: int, y: int, bi: int) -> None:
        cv.px(x % W, y % H, BAND[max(0, min(3, bi))])

    # 1) Toroidal viscous horizontal current bands (lawn[1] & lawn[2], 3/4 liquid flow)
    for y in range(H):
        for x in range(W):
            v = (
                math.sin(2.0 * math.pi * (y / 16.0) + 0.6 * math.sin(2.0 * math.pi * x / 32.0))
                + 0.55 * math.cos(2.0 * math.pi * (x / 32.0 - y / 32.0))
            )
            if v < -0.15:
                p(x, y, 0)  # deep toxic green
            elif v < 0.55:
                p(x, y, 2)  # mid emerald toxic green
            else:
                p(x, y, 1)  # olive-acid scum pocket

    # 2) Swirling acidic scum rings & gas bubble clusters (clustered 2-5px shapes, smooth transitions)
    pools = [
        (14, 12, 9, 4),
        (46, 18, 10, 4),
        (26, 34, 11, 5),
        (56, 44, 8, 4),
        (10, 52, 10, 4),
        (38, 58, 9, 4),
    ]
    for cx, cy, rx, ry in pools:
        for dy in range(-ry - 1, ry + 2):
            for dx in range(-rx - 1, rx + 2):
                d2 = (dx / rx) ** 2 + (dy / ry) ** 2
                if 0.48 <= d2 <= 1.05:
                    p(cx + dx, cy + dy, 1)  # moss[2] scum ring
                elif d2 < 0.48:
                    p(cx + dx, cy + dy, 2)  # lawn[2] inner swirl
        # Crisp 3x2 / 2x2 glowing yellow-green bubble highlights on upper-left crest
        p(cx - rx // 2, cy - 1, 3)
        p(cx - rx // 2 + 1, cy - 1, 3)
        p(cx - rx // 2 + 2, cy - 1, 2)
        p(cx + 2, cy, 3)
        p(cx + 3, cy, 3)

    # 3) Small rising gas bubbles (2x2 moss[3] dome + moss[2] rim)
    bubbles = [(6, 26), (33, 8), (58, 8), (20, 22), (48, 34), (4, 39), (28, 48), (52, 58)]
    for bx, by in bubbles:
        p(bx, by, 3)
        p(bx + 1, by, 3)
        p(bx - 1, by, 2)
        p(bx + 2, by, 2)
        p(bx, by + 1, 1)
        p(bx + 1, by + 1, 1)

    return cv


# ---------------------------------------------------------------------------
# 5: `wl-w12-vault-blast-gate` (`building`, 8x7 = 128x112)
# ---------------------------------------------------------------------------

def build_vault_blast_gate() -> Canvas:
    """Giant gear-tooth steel Vault blast gate set into a concrete retaining bunker (`128x112`)."""
    cv = Canvas(8, 7)

    # Ground contact shadow
    cv.rect(6, 106, 126, 111, c("asphalt", 0))
    cv.rect(122, 34, 127, 108, c("asphalt", 0))

    # 1) Wasteland rocky earth & rubble shoulders flanking bunker overburden (top/sides)
    for y in range(10, 44):
        pad = max(2, 16 - (y - 10) // 2)
        for x in range(pad, 128 - pad):
            tone = 3 if y < 20 else (2 if y < 32 else 1)
            if _hash2(x // 3, y // 2, 501) % 3 == 0:
                tone = min(4, tone + 1)
            cv.px(x, y, c("soil", tone))
    # Scrub moss patches on bunker earth berm
    for mx, my in ((16, 18), (24, 14), (104, 16), (112, 22)):
        cv.ellipse_fill(mx, my, 5, 2.5, c("moss", 1))
        cv.ellipse_fill(mx - 1, my - 1, 3.5, 1.8, c("moss", 3))

    # 2) 3/4 Top Reinforced Concrete Bunker Roof Deck (`x=14..114, y=4..34`)
    cv.outline_box(14, 4, 114, 34, c("concrete", 3), c("concrete", 0), hi=c("concrete", 5), sh=c("concrete", 1))
    # Recessed roof gravel/concrete deck inside parapet
    cv.outline_box(18, 8, 110, 30, c("pavement", 3), c("concrete", 1), hi=c("pavement", 2), sh=c("pavement", 4))
    for y in range(10, 29):
        for x in range(20, 108):
            if (x - 20) % 16 == 0 or (y - 10) % 8 == 0:
                cv.px(x, y, c("pavement", 2))
            elif _hash2(x // 2, y, 509) % 5 == 0:
                cv.px(x, y, c("pavement", 4))

    # Armored air-intake blast vents on roof deck (left & right) + center siren housing
    for vx in (24, 86):
        cv.outline_box(vx, 10, vx + 18, 25, c("steel", 3), c("steel", 0), hi=c("steel", 5), sh=c("steel", 1))
        for ly in range(14, 23, 2):
            cv.hline(vx + 3, vx + 15, ly, c("kuro", 0))
            cv.hline(vx + 3, vx + 15, ly + 1, c("steel", 4))
        cv.drop_shadow(vx + 2, 25, vx + 20, 27, c("pavement", 1))

    # Center roof blast lintel turret + red klaxon beacon
    cv.outline_box(50, 9, 78, 27, c("concrete", 4), c("concrete", 0), hi=c("concrete", 6), sh=c("concrete", 2))
    cv.outline_box(55, 12, 73, 22, c("steel", 2), c("steel", 0), hi=c("steel", 4))
    # Red emergency beacon dome
    cv.rect(61, 13, 67, 19, c("red", 3))
    cv.rect(62, 14, 65, 17, c("red", 5))
    cv.px(63, 14, c("yellow", 5))

    # Heavy overhanging concrete cornice beam across front (`y=32..38`)
    cv.outline_box(8, 31, 120, 38, c("concrete", 4), c("concrete", 0), hi=c("concrete", 6), sh=c("concrete", 1))
    cv.hline(8, 120, 38, c("kuro", 1))

    # 3) Sloped Concrete Retaining Wing-Walls (`x=6..30` and `x=98..122`, `y=38..105`)
    for wx0, wx1 in ((6, 30), (98, 122)):
        cv.outline_box(wx0, 38, wx1, 105, c("concrete", 3), c("concrete", 0), hi=c("concrete", 4), sh=c("concrete", 1))
        for y in range(39, 104):
            if (y - 39) % 8 == 7:
                cv.hline(wx0 + 1, wx1 - 1, y, c("concrete", 1))
                if y + 1 < 104:
                    cv.hline(wx0 + 1, wx1 - 1, y + 1, c("concrete", 4))
        # Formwork tie-rod holes & rust drips
        for ty in range(44, 100, 16):
            for tx in (wx0 + 5, wx1 - 6):
                cv.rect(tx, ty, tx + 2, ty + 2, c("concrete", 0))
                cv.px(tx, ty + 2, c("cha", 3))
                cv.px(tx, ty + 3, c("cha", 4))
        # Vertical armored I-beam buttress + vertical hazard chevron plate near portal
        bx = wx1 - 9 if wx0 < 50 else wx0 + 2
        cv.outline_box(bx, 39, bx + 7, 104, c("steel", 2), c("steel", 0), hi=c("steel", 4))
        draw_hazard_stripes(cv, bx + 1, 44, bx + 6, 98, band=4, invert=(wx0 > 50))

    # 4) Recessed Armored Blast Portal Cavity (`x=28..100, y=38..104`)
    cv.outline_box(28, 38, 100, 104, c("kuro", 0), c("steel", 0))
    # Chamfered steel portal surround frame
    cv.rect(29, 39, 99, 45, c("steel", 3))
    cv.hline(29, 99, 39, c("steel", 5))
    draw_hazard_stripes(cv, 32, 40, 96, 44, band=5)
    cv.rect(29, 45, 36, 102, c("steel", 2))
    cv.rect(92, 45, 99, 102, c("steel", 2))
    # Rivets along portal jambs
    for ry in range(48, 100, 6):
        cv.px(32, ry, c("steel", 5))
        cv.px(95, ry, c("steel", 5))

    # Deep dark bunker interior recess behind gear door
    cv.rect(36, 45, 92, 100, c("kuro", 0))
    cv.rect(38, 47, 90, 98, c("kuro", 1))

    # 5) Monumental 12-Tooth Cogwheel Steel Blast Door (`cx=64, cy=71, R=25`)
    cx, cy = 64.0, 71.0
    for y in range(45, 99):
        for x in range(36, 92):
            dx, dy = x - cx, y - cy
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            # 12 trapezoidal gear teeth around perimeter
            tooth_wave = math.cos(12.0 * ang)
            outer_r = 25.5 if tooth_wave > 0.25 else 21.8
            if r <= outer_r:
                # Top-left directional metallic shading
                lit = (-dx * 0.6 - dy * 0.8) / 26.0
                if r > outer_r - 1.3:
                    col = c("steel", 0)
                elif r > 20.5:
                    col = c("steel", 5 if lit > 0.1 else (3 if lit > -0.2 else 1))
                elif 16.5 <= r <= 18.2:
                    col = c("kuro", 1)  # circular locking groove
                elif 14.5 <= r < 16.5:
                    col = c("steel", 5 if lit > 0 else 2)
                else:
                    # Inner armored disc + 4 radial ribs (avoiding center numeral box)
                    in_num_box = (abs(dx) <= 10 and abs(dy) <= 7)
                    on_rib = (not in_num_box) and (abs(dx) <= 1.5 or abs(dy) <= 1.5)
                    if on_rib:
                        col = c("steel", 4 if lit > -0.1 else 2)
                    else:
                        col = c("ibushi", 4 if lit > 0.15 else (3 if lit > -0.2 else 2))
                cv.px(x, y, col)

    # Heavy hydraulic locking rams gripping left & right of the gear door
    for side_x0, side_x1, piston_x0, piston_x1 in ((35, 45, 45, 51), (83, 93, 77, 83)):
        cv.outline_box(side_x0, 66, side_x1, 77, c("orange", 2), c("cha", 0), hi=c("orange", 4), sh=c("cha", 1))
        cv.rect(piston_x0, 69, piston_x1, 74, c("steel", 5))
        cv.hline(piston_x0, piston_x1, 73, c("steel", 1))

    # Crisp Stenciled Yellow Vault Number "07" on Center Placard (`x=53..75, y=64..78`)
    cv.outline_box(53, 64, 75, 78, c("steel", 1), c("kuro", 0), hi=c("steel", 3))
    glyph_07 = [
        " .####.  ###### ",
        " ##..##  ....## ",
        " ##..##     ##. ",
        " ##..##    .##  ",
        " ##..##    ##.  ",
        " ##..##   .##   ",
        " ##..##   .##   ",
        " .####.   .##   ",
    ]
    for gy, row in enumerate(glyph_07):
        for gx, ch in enumerate(row):
            if ch == "#":
                cv.px(56 + gx, 67 + gy + 1, c("kuro", 0))
                yi = 5 if gy < 2 else (3 if (gx + gy) % 5 == 0 else 4)
                cv.px(56 + gx, 67 + gy, c("yellow", yi))

    # Subtle rust streaks on lower door rim
    for rx in (58, 63, 70):
        cv.vline(rx, 86, 91, c("cha", 3))

    # 6) Forecourt Armored Threshold Apron & Security Bollard (`y=96..109`)
    cv.outline_box(24, 97, 104, 109, c("steel", 2), c("steel", 0), hi=c("steel", 4), sh=c("steel", 1))
    draw_hazard_stripes(cv, 26, 104, 102, 108, band=4)
    for tx in range(28, 100, 4):
        cv.px(tx, 99, c("steel", 4))
        cv.px(tx + 2, 101, c("steel", 4))

    # Right access control terminal bollard (`x=104..114, y=86..107`)
    cv.outline_box(104, 86, 113, 107, c("steel", 2), c("steel", 0), hi=c("steel", 4))
    cv.rect(106, 89, 111, 94, c("teal", 1))
    cv.rect(107, 90, 110, 93, c("teal", 4))
    cv.px(107, 96, c("green", 4))
    cv.px(109, 96, c("red", 4))

    return cv


# ---------------------------------------------------------------------------
# 6: `wl-w12-container-shanty-2f` (`building`, 7x7 = 112x112)
# ---------------------------------------------------------------------------

def build_container_shanty_2f() -> Canvas:
    """2-story stacked rusted blue/red cargo container shanty with iron stairs & rooftop solar (`112x112`)."""
    cv = Canvas(7, 7)

    # Contact shadow
    cv.rect(10, 105, 108, 110, c("asphalt", 0))
    cv.rect(104, 54, 109, 107, c("asphalt", 0))

    # --- 1F Base Foundation Piers & Blue Shipping Container (`x=10..88, y=54..104`) ---
    # Concrete cinderblock foundation piers under 1F container
    for px0 in (12, 36, 60, 80):
        cv.outline_box(px0, 99, px0 + 8, 106, c("concrete", 3), c("concrete", 0), hi=c("concrete", 4))
    cv.rect(20, 101, 36, 106, c("kuro", 0))
    cv.rect(44, 101, 60, 106, c("kuro", 0))
    cv.rect(68, 101, 80, 106, c("kuro", 0))

    # 1F Visible 3/4 Top Ledge on right overhang (`x=10..88, y=50..60`)
    cv.outline_box(10, 50, 88, 60, c("blue", 2), c("navy", 0), hi=c("blue", 4), sh=c("navy", 1))
    for rx in range(13, 86, 4):
        cv.vline(rx, 51, 59, c("blue", 3))

    # 1F Blue Corrugated Front Wall (`x=10..88, y=59..101`)
    cv.outline_box(10, 59, 88, 101, c("blue", 2), c("navy", 0))
    draw_corrugated_panel(cv, 12, 61, 86, 99, "blue", dark_i=1, mid_i=2, lit_i=3, hi_i=4, period=4, rust_seed=601)
    # Corner ISO castings (`steel`)
    for cx0 in (10, 84):
        for cy0 in (59, 96):
            cv.outline_box(cx0, cy0, cx0 + 4, cy0 + 5, c("steel", 3), c("steel", 0), hi=c("steel", 5))
    # Cast shadow right under cantilevered 2F container (`y=59..63`)
    cv.rect(11, 59, 81, 63, c("navy", 0))

    # 1F Reinforced Container Double Entry Door (`x=18..42, y=67..100`) + Tin Awning
    cv.outline_box(18, 67, 42, 100, c("steel", 1), c("kuro", 0))
    cv.outline_box(20, 69, 30, 99, c("cha", 3), c("cha", 0), hi=c("cha", 5))
    cv.outline_box(30, 69, 40, 99, c("cha", 2), c("cha", 0), hi=c("cha", 4))
    # Vertical container locking rods + small barred peep window
    cv.vline(28, 69, 99, c("steel", 4))
    cv.vline(32, 69, 99, c("steel", 4))
    cv.outline_box(22, 73, 27, 79, c("yellow", 4), c("kuro", 0))
    # Sloped corrugated scrap awning above 1F door (`x=15..45, y=63..69`)
    cv.outline_box(15, 63, 45, 69, c("straw", 3), c("wood", 0), hi=c("straw", 5), sh=c("straw", 1))
    for ax in range(17, 44, 3):
        cv.vline(ax, 64, 68, c("cha", 3))

    # 1F Survivor Window with Warm Interior + Patched Metal Shutter (`x=50..76, y=68..87`)
    cv.outline_box(50, 68, 74, 86, c("kuro", 0), c("steel", 0))
    cv.rect(52, 70, 72, 84, c("orange", 3))
    cv.rect(53, 71, 66, 80, c("yellow", 4))
    cv.rect(55, 72, 61, 77, c("yellow", 5))
    # Iron window bars
    for bx in (56, 61, 66):
        cv.vline(bx, 70, 84, c("kuro", 1))
    cv.hline(52, 72, 77, c("kuro", 1))
    # Hinged corrugated side shutter on right (`x=74..82, y=68..86`)
    cv.outline_box(74, 68, 82, 86, c("steel", 3), c("steel", 0), hi=c("steel", 5), sh=c("steel", 1))
    cv.hline(49, 76, 86, c("steel", 4))  # window sill

    # --- 2F Cantilevered Red/Rust Cargo Container (`x=6..80, y=10..59`) ---
    # 2F 3/4 Rooftop (`x=6..80, y=10..29`)
    cv.outline_box(6, 10, 80, 29, c("brick", 3), c("brick", 0), hi=c("brick", 5), sh=c("brick", 1))
    for rx in range(9, 78, 4):
        cv.vline(rx, 12, 28, c("brick", 4 if (rx // 4) % 2 == 0 else 2))
    # Tarp patch on left roof
    cv.outline_box(10, 14, 24, 25, c("straw", 3), c("wood", 1), hi=c("straw", 4))

    # 2 Tilted Rooftop Solar Panels (`x=27..48` & `x=50..71`, `y=6..24`)
    for sx in (27, 50):
        cv.drop_shadow(sx + 2, 23, sx + 22, 26, c("brick", 1))
        cv.outline_box(sx, 7, sx + 20, 23, c("navy", 2), c("coolwhite", 3), hi=c("coolwhite", 5), sh=c("steel", 2))
        cv.rect(sx + 2, 9, sx + 18, 21, c("blue", 2))
        # Photovoltaic cell grid + diagonal glass reflection
        for gx in range(sx + 6, sx + 18, 4):
            cv.vline(gx, 9, 21, c("navy", 1))
        cv.hline(sx + 2, sx + 18, 15, c("navy", 1))
        for d in range(7):
            cv.px(sx + 3 + d, 10 + d, c("blue", 4))
            cv.px(sx + 4 + d, 10 + d, c("glass", 5))

    # Stove smokestack pipe rising on left roof (`x=14..18, y=2..15`)
    cv.outline_box(14, 3, 18, 15, c("kuro", 3), c("kuro", 0), hi=c("kuro", 5))
    cv.hline(13, 19, 3, c("kuro", 4))

    # 2F Red Corrugated Front Wall (`x=6..80, y=29..59`)
    cv.outline_box(6, 29, 80, 59, c("red", 2), c("brick", 0))
    draw_corrugated_panel(cv, 8, 31, 78, 57, "red", dark_i=1, mid_i=2, lit_i=3, hi_i=4, period=4, rust_seed=607)
    for cx0 in (6, 76):
        for cy0 in (29, 54):
            cv.outline_box(cx0, cy0, cx0 + 4, cy0 + 5, c("steel", 3), c("steel", 0), hi=c("steel", 5))

    # Faded white shipping stencil marks on left (`x=12..22, y=35..46`)
    cv.hline(12, 20, 35, c("coolwhite", 3))
    cv.hline(12, 18, 38, c("coolwhite", 2))
    cv.rect(12, 41, 15, 45, c("yellow", 3))

    # 2F Cutout Window with Propped Top Canopy Shutter (`x=28..52, y=36..51`)
    cv.outline_box(28, 37, 52, 51, c("kuro", 0), c("steel", 0))
    cv.rect(30, 39, 50, 49, c("orange", 4))
    cv.rect(32, 40, 44, 46, c("yellow", 5))
    cv.vline(40, 39, 49, c("kuro", 1))
    # Propped corrugated flap canopy above 2F window
    cv.outline_box(27, 33, 53, 38, c("steel", 3), c("steel", 0), hi=c("steel", 5))

    # 2F Side Entry Door leading onto iron stair landing (`x=60..73, y=34..57`)
    cv.outline_box(60, 34, 73, 57, c("steel", 2), c("kuro", 0), hi=c("steel", 4))
    cv.outline_box(63, 37, 70, 44, c("glass", 3), c("kuro", 0), hi=c("glass", 5))
    cv.px(70, 47, c("yellow", 4))

    # --- External 2F Steel Catwalk & Diagonal Iron Staircase (`x=76..106, y=44..106`) ---
    # Upper landing platform (`x=76..98, y=52..58`)
    cv.outline_box(76, 53, 98, 58, c("steel", 3), c("steel", 0), hi=c("steel", 5))
    # Vertical steel support columns under landing
    cv.vline(80, 58, 105, c("steel", 1))
    cv.vline(81, 58, 105, c("steel", 3))
    cv.vline(95, 58, 105, c("steel", 1))
    cv.vline(96, 58, 105, c("steel", 3))
    # Upper landing safety handrail (`y=44..53`)
    cv.hline(76, 98, 44, c("steel", 4))
    cv.hline(76, 98, 48, c("steel", 2))
    for rx in (77, 84, 91, 97):
        cv.vline(rx, 44, 53, c("steel", 3))

    # Diagonal flight of iron stairs descending forward/right (`y=56..105, x=86..105`)
    for step in range(11):
        sy = 56 + step * 4
        sx0 = 86 + (step // 2)
        sx1 = sx0 + 13
        cv.outline_box(sx0, sy, sx1, sy + 3, c("steel", 3), c("kuro", 0), hi=c("steel", 5))
        # Handrail posts & sloped rail
        cv.vline(sx1 - 1, sy - 7, sy + 1, c("steel", 2))
        cv.rect(sx1 - 2, sy - 8, sx1 + 1, sy - 6, c("cha", 4))

    # Foreground wooden crate & scrap tire at base (`y=92..106`)
    cv.outline_box(45, 92, 56, 104, c("cedar", 3), c("wood", 0), hi=c("cedar", 5), sh=c("cedar", 1))
    cv.hline(46, 55, 97, c("wood", 1))
    draw_tire_stack(cv, 68, 104, count=2, rx=6)

    return cv


# ---------------------------------------------------------------------------
# 7: `wl-w12-scrap-saloon-bar` (`building`, 7x6 = 112x96)
# ---------------------------------------------------------------------------

def build_scrap_saloon_bar() -> Canvas:
    """Wasteland survivor scrap saloon bar with neon 'BAR' sign, barrel terrace, awning & propane tanks (`112x96`)."""
    cv = Canvas(7, 6)

    # Contact shadow
    cv.rect(6, 90, 108, 95, c("asphalt", 0))
    cv.rect(102, 34, 107, 92, c("asphalt", 0))

    # 1) 3/4 Patched Scrap Roof & Parapet (`x=14..100, y=4..32`)
    cv.outline_box(14, 4, 100, 32, c("wood", 2), c("wood", 0), hi=c("cedar", 4), sh=c("wood", 1))
    # Patchwork roof sheets: galvanized ibushi, rusted cha, oxidized midori tin
    draw_corrugated_panel(cv, 17, 7, 46, 29, "ibushi", dark_i=2, mid_i=3, lit_i=4, hi_i=5, period=4, rust_seed=701)
    draw_corrugated_panel(cv, 46, 7, 74, 29, "cha", dark_i=2, mid_i=3, lit_i=4, hi_i=5, period=4, rust_seed=0)
    draw_corrugated_panel(cv, 74, 7, 97, 29, "midori", dark_i=2, mid_i=3, lit_i=4, hi_i=5, period=4, rust_seed=709)
    # Scrap tires weighing down roof sheets + rooftop exhaust fan
    draw_tire_stack(cv, 28, 19, count=1, rx=5)
    draw_tire_stack(cv, 85, 22, count=1, rx=5)
    cv.outline_box(76, 8, 90, 17, c("steel", 3), c("steel", 0), hi=c("steel", 5))
    cv.ellipse_fill(83, 12.5, 4, 2.5, c("kuro", 1))

    # 2) Bold Rooftop/Fascia Neon 'BAR' Signboard (`x=24..88, y=17..35`)
    # Iron angle struts behind sign
    for sx in (30, 56, 82):
        cv.vline(sx, 14, 20, c("steel", 2))
    cv.outline_box(24, 18, 88, 35, c("kuro", 0), c("steel", 3), hi=c("steel", 5), sh=c("kuro", 2))
    cv.rect(26, 20, 86, 33, c("kuro", 1))

    # Neon cocktail/mug emblem on left (`x=29..38, y=21..32`) in glowing teal/yellow
    mug = [
        "..####..",
        ".######.",
        ".#....##",
        ".#.####.",
        ".#.#..#.",
        ".#.####.",
        "..####..",
    ]
    for gy, row in enumerate(mug):
        for gx, ch in enumerate(row):
            if ch == "#":
                cv.px(29 + gx, 23 + gy, c("teal", 4 if gy > 1 else 5))
    cv.rect(30, 21, 35, 23, c("white", 5))  # beer foam

    # Crisp 9px-tall hot-pink/red Neon 'B A R' glyphs (`x=42..83, y=22..31`)
    bar_glyphs = [
        "######..  ..###...  ######..",
        "##...##.  .##.##..  ##...##.",
        "##...##.  ##...##.  ##...##.",
        "######..  ##...##.  ######..",
        "######..  #######.  #####...",
        "##...##.  ##...##.  ##..##..",
        "##...##.  ##...##.  ##...##.",
        "######..  ##...##.  ##...##.",
    ]
    for gy, row in enumerate(bar_glyphs):
        for gx, ch in enumerate(row):
            if ch == "#":
                # Subtle neon outer glow on adjacent background pixels
                for ndx, ndy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = 42 + gx + ndx, 22 + gy + ndy
                    if cv.get(nx, ny) == c("kuro", 1):
                        cv.px(nx, ny, c("pink", 1))
    for gy, row in enumerate(bar_glyphs):
        for gx, ch in enumerate(row):
            if ch == "#":
                cv.px(42 + gx, 22 + gy, c("pink", 5 if gy in (0, 1, 4) else 4))

    # 3) Saloon Main Front Facade (`x=14..100, y=35..78`)
    cv.outline_box(14, 35, 100, 78, c("cedar", 2), c("wood", 0))
    # Left half: horizontal weathered timber siding; Right half: corrugated scrap metal
    for y in range(36, 77):
        for x in range(15, 50):
            col = c("cedar", 1 if (y % 4 == 3) else (3 if (y % 4 == 0) else 2))
            cv.px(x, y, col)
    draw_corrugated_panel(cv, 50, 36, 99, 77, "steel", dark_i=1, mid_i=2, lit_i=3, hi_i=4, period=4, rust_seed=719)

    # Patched Striped Canvas & Tin Awning (`x=16..98, y=40..51`)
    for x in range(16, 98):
        stripe = ((x - 16) // 5) % 2
        for y in range(40, 49):
            if stripe == 0:
                col = c("rooftile", 4 if y < 44 else 3)
            else:
                col = c("cream", 4 if y < 44 else 3)
            cv.px(x, y, col)
        # Scalloped valance fringe
        if (x - 16) % 5 != 4:
            cv.px(x, 49, c("rooftile", 2) if stripe == 0 else c("cream", 2))
            cv.px(x, 50, c("wood", 0))
    # Salvaged tin patch sewn onto awning
    cv.outline_box(64, 41, 76, 48, c("teal", 2), c("teal", 0), hi=c("teal", 4))
    cv.rect(15, 51, 99, 53, c("wood", 0))  # cast shadow under awning

    # Saloon Scrap Double Doors on Left (`x=20..40, y=53..77`)
    cv.outline_box(20, 53, 40, 77, c("kuro", 1), c("wood", 0))
    cv.outline_box(22, 55, 30, 76, c("wood", 4), c("wood", 0), hi=c("cedar", 5))
    cv.outline_box(30, 55, 38, 76, c("wood", 3), c("wood", 0), hi=c("cedar", 4))
    # Louvered saloon batwing slats + warm gap glow
    for ly in range(59, 68, 2):
        cv.hline(24, 29, ly, c("wood", 1))
        cv.hline(31, 36, ly, c("wood", 1))
    cv.vline(30, 55, 76, c("yellow", 3))

    # Wide Open Saloon Bar Window (`x=48..92, y=53..71`) with warm back-bar & spaced liquor bottles
    cv.outline_box(48, 53, 92, 71, c("wood", 1), c("wood", 0))
    cv.rect(50, 55, 90, 68, c("darkwood", 4))
    # Warm pendant lamp pools in saloon interior
    for lx in (60, 78):
        cv.ellipse_fill(lx, 59, 6, 4, c("orange", 2))
        cv.ellipse_fill(lx, 58, 3.5, 2.5, c("yellow", 3))
        cv.vline(lx, 55, 57, c("kuro", 1))
        cv.rect(lx - 1, 57, lx + 2, 59, c("yellow", 5))
    # Two horizontal wooden liquor shelves (`y=61` & `y=66`) with spaced bottles
    cv.hline(51, 89, 61, c("cedar", 3))
    cv.hline(51, 89, 66, c("cedar", 2))
    shelf1 = [(53, "green", 4), (58, "amber", 4), (65, "teal", 4), (71, "red", 4), (82, "blue", 4), (86, "green", 3)]
    for bx, br, bi in shelf1:
        ramp_name = "orange" if br == "amber" else br
        cv.rect(bx, 58, bx + 2, 61, c(ramp_name, bi))
        cv.px(bx, 57, c("cream", 5))
    for bx, br, bi in ((55, "red", 3), (62, "teal", 3), (68, "yellow", 4), (75, "pink", 4), (84, "orange", 4)):
        cv.rect(bx, 63, bx + 2, 66, c(br, bi))
        cv.px(bx, 62, c("white", 5))
    # Thick wooden bar counter ledge projecting outward (`x=46..94, y=68..72`)
    cv.outline_box(46, 68, 94, 72, c("cedar", 4), c("wood", 0), hi=c("cedar", 6))

    # String of warm Edison bulbs under awning
    for lx in range(22, 95, 10):
        cv.px(lx, 52, c("yellow", 5))
        cv.px(lx, 53, c("orange", 4))

    # 4) Twin Tall Propane Gas Cylinders on Left Flank (`x=3..15, y=54..86`)
    for px0 in (3, 9):
        cv.outline_box(px0, 58, px0 + 6, 85, c("coolwhite", 2), c("steel", 0), hi=c("coolwhite", 4), sh=c("steel", 2))
        cv.rect(px0 + 1, 55, px0 + 5, 58, c("steel", 3))
        cv.rect(px0 + 2, 53, px0 + 4, 55, c("red", 4))  # brass/red shutoff valve
        cv.hline(px0 + 1, px0 + 5, 69, c("cha", 3))  # rust strap
    # Copper gas pipe running into saloon wall
    cv.hline(6, 15, 56, c("orange", 4))

    # 5) Foreground Plank & Earth Terrace + Rusted Drum Tables (`x=14..104, y=76..92`)
    cv.outline_box(14, 77, 104, 92, c("wood", 2), c("wood", 0), hi=c("cedar", 3), sh=c("wood", 1))
    for tx in range(16, 103, 6):
        cv.vline(tx, 78, 91, c("wood", 1))

    # Two 55-gallon steel drum tables on right terrace (`x=54` & `x=80`) + crate stools
    draw_drum_34(cv, 54, 73, ramp="orange", w=12, h=17)
    cv.rect(58, 72, 61, 75, c("yellow", 5))  # glowing mug on barrel
    draw_drum_34(cv, 80, 73, ramp="teal", w=12, h=17)
    cv.rect(85, 71, 87, 75, c("green", 4))  # bottle on barrel
    # Crate stools flanking barrels
    for sx in (46, 68, 94):
        cv.outline_box(sx, 81, sx + 7, 89, c("cedar", 3), c("wood", 0), hi=c("cedar", 5))

    return cv


# ---------------------------------------------------------------------------
# 8: `wl-w12-water-purifier-tower` (`building`, 6x7 = 96x112)
# ---------------------------------------------------------------------------

def build_water_purifier_tower() -> Canvas:
    """Converted rusted water tower purifier with tank, filtration pipes, red valves & steel trestle (`96x112`)."""
    cv = Canvas(6, 7)

    # Contact shadow & concrete pad base (`x=10..88, y=94..109`)
    cv.rect(12, 106, 90, 111, c("asphalt", 0))
    cv.outline_box(10, 93, 86, 108, c("concrete", 3), c("concrete", 0), hi=c("concrete", 5), sh=c("concrete", 1))
    for px in range(18, 82, 16):
        cv.vline(px, 94, 107, c("concrete", 2))

    # 1) Cross-Braced Steel Girder Trestle Legs (`y=48..102`)
    # Back inner legs (darker steel)
    for lx in (26, 66):
        cv.rect(lx, 50, lx + 4, 96, c("steel", 1))
        cv.vline(lx + 1, 50, 96, c("steel", 2))
    # Diagonal X-bracing struts
    for i in range(38):
        y1 = 54 + i
        x_a = 20 + int(i * 1.35)
        x_b = 72 - int(i * 1.35)
        cv.rect(x_a, y1, x_a + 2, y1 + 2, c("steel", 2))
        cv.rect(x_b, y1, x_b + 2, y1 + 2, c("steel", 1))
    cv.hline(18, 78, 72, c("steel", 3))
    cv.hline(18, 78, 73, c("steel", 0))

    # 2) Suspended Filtration Cylinders, Manifold Pipes & Pressure Valves (`y=54..98`)
    # Left carbon filter tank + Right glass/teal UV purifier column
    cv.outline_box(30, 58, 45, 94, c("steel", 3), c("steel", 0), hi=c("steel", 5), sh=c("steel", 1))
    for fy in (64, 76, 86):
        cv.hline(31, 44, fy, c("cha", 3))
    # Sight-glass clean water column (`x=50..65, y=58..94`)
    cv.outline_box(50, 58, 65, 94, c("teal", 2), c("teal", 0), hi=c("teal", 4))
    cv.rect(53, 62, 62, 88, c("glass", 3))
    cv.rect(54, 64, 58, 86, c("glass", 5))  # bright purified water column + bubbles
    cv.px(57, 70, c("white", 6))
    cv.px(59, 77, c("white", 6))
    cv.px(56, 82, c("white", 6))

    # Connecting iron manifold pipes (`cha` & `steel`)
    cv.rect(45, 65, 50, 69, c("steel", 4))
    cv.rect(45, 82, 50, 86, c("cha", 3))
    cv.rect(36, 48, 40, 58, c("cha", 3))  # downcomer feed pipe from tank
    cv.rect(56, 48, 60, 58, c("steel", 3))

    # Round pressure gauge dial (`x=34..41, y=68..75`) + Two Bright Red Handwheel Valves
    cv.outline_box(34, 68, 41, 75, c("cream", 5), c("kuro", 0))
    cv.px(37, 71, c("red", 4))
    cv.px(38, 70, c("red", 4))
    for vx, vy in ((44, 63), (64, 76)):
        cv.ellipse_fill(vx + 3, vy + 3, 3.5, 3.5, c("red", 1))
        cv.ellipse_fill(vx + 3, vy + 3, 2.6, 2.6, c("red", 4))
        cv.px(vx + 3, vy + 3, c("steel", 5))

    # Foreground outer steel trestle legs (`x=16..21` and `x=74..79`) + Iron Ladder on left
    for lx in (16, 74):
        cv.outline_box(lx, 50, lx + 5, 101, c("steel", 3), c("steel", 0), hi=c("steel", 5))
        cv.outline_box(lx - 1, 98, lx + 6, 103, c("steel", 2), c("steel", 0), hi=c("steel", 4))
    # Iron access ladder (`x=11..16, y=20..100`)
    cv.vline(11, 18, 100, c("steel", 2))
    cv.vline(15, 18, 100, c("steel", 4))
    for ry in range(22, 99, 5):
        cv.hline(12, 15, ry, c("steel", 4))

    # Clean-water dispensing spigot & blue plastic jerrycans on pad (`x=66..84, y=90..105`)
    cv.rect(65, 86, 71, 89, c("steel", 4))
    cv.rect(69, 88, 71, 92, c("steel", 4))
    cv.px(70, 93, c("glass", 6))  # clean water droplet!
    for jx in (67, 76):
        cv.outline_box(jx, 95, jx + 7, 105, c("blue", 3), c("navy", 0), hi=c("blue", 5))
        cv.rect(jx + 2, 93, jx + 5, 95, c("white", 5))

    # 3) Wrap-Around Mid Catwalk Ring (`x=10..86, y=44..53`)
    cv.outline_box(10, 47, 86, 53, c("steel", 3), c("steel", 0), hi=c("steel", 5), sh=c("steel", 1))
    cv.hline(10, 86, 41, c("steel", 4))
    for rx in range(12, 86, 8):
        cv.vline(rx, 41, 47, c("steel", 2))

    # 4) Upper Cylindrical Riveted Water Tank (`x=18..78, y=4..48`)
    # Cylindrical wall shaded across X (`tile` + `steel` + rust patches)
    for y in range(15, 47):
        for x in range(18, 78):
            rel = (x - 18) / 60.0
            if x in (18, 77):
                col = c("steel", 0)
            elif rel < 0.18:
                col = c("tile", 4)
            elif rel < 0.42:
                col = c("tile", 5)
            elif rel < 0.68:
                col = c("tile", 3)
            elif rel < 0.86:
                col = c("tile", 2)
            else:
                col = c("tile", 1)
            # Horizontal iron tension hoops
            if y in (22, 32, 41):
                col = c("cha", 3 if rel < 0.55 else 1)
            elif y in (23, 33, 42):
                col = c("kuro", 0)
            # Vertical riveted plate seams
            elif x in (34, 54, 68) and (y % 3 == 0):
                col = c("steel", 5 if rel < 0.6 else 2)
            cv.px(x, y, col)

    # Heavy rust drips below tension hoops
    for rx, ry, ln in ((27, 24, 6), (48, 34, 7), (62, 24, 8), (39, 43, 4)):
        for dy in range(ln):
            cv.px(rx, ry + dy, c("cha", 3 if dy < ln // 2 else 4))

    # Painted Clean-Water Emblem Drop on Tank Front (`cx=46, y=25..31`)
    drop_rows = [
        "...#...",
        "..###..",
        ".#####.",
        "#######",
        "#######",
        ".#####.",
    ]
    for gy, row in enumerate(drop_rows):
        for gx, ch in enumerate(row):
            if ch == "#":
                cv.px(43 + gx, 25 + gy, c("glass", 5 if gx < 3 else 4))

    # 3/4 Conical/Domed Tank Roof (`x=16..80, y=4..17`)
    cv.ellipse_fill(48, 15, 31, 6.0, c("steel", 0))
    cv.ellipse_fill(48, 14, 30, 5.5, c("steel", 3))
    cv.ellipse_fill(46, 11.5, 25, 4.5, c("steel", 4))
    cv.ellipse_fill(44, 9.5, 17, 3.2, c("steel", 5))
    # Roof inspection hatch + gooseneck breather pipe
    cv.outline_box(54, 8, 64, 13, c("cha", 3), c("cha", 0), hi=c("cha", 5))
    cv.rect(46, 3, 50, 9, c("steel", 4))
    cv.rect(46, 3, 53, 5, c("steel", 5))

    return cv


# ---------------------------------------------------------------------------
# 9: `wl-w12-wind-solar-station` (`structure`, 5x6 = 80x96)
# ---------------------------------------------------------------------------

def build_wind_solar_station() -> Canvas:
    """Scrap wind turbine propeller tower & solar battery bank (`80x96`)."""
    cv = Canvas(5, 6)

    # Base concrete/timber skid pad & contact shadow (`x=6..76, y=76..93`)
    cv.rect(8, 90, 77, 94, c("asphalt", 0))
    cv.outline_box(6, 76, 75, 91, c("pavement", 3), c("concrete", 0), hi=c("pavement", 5), sh=c("pavement", 1))

    # 1) Tapered Steel Lattice Wind Mast (`x=14..38, y=26..86`)
    for y in range(26, 86):
        spread = 3 + (y - 26) // 8
        lx = 25 - spread
        rx = 26 + spread
        cv.px(lx, y, c("steel", 0))
        cv.px(lx + 1, y, c("steel", 4))
        cv.px(rx - 1, y, c("steel", 2))
        cv.px(rx, y, c("steel", 0))
        # Lattice cross-bars
        if (y - 26) % 10 == 0:
            cv.hline(lx + 1, rx, y, c("steel", 3))
        else:
            t = ((y - 26) % 10) / 10.0
            bx1 = int(lx + 1 + t * (rx - lx - 2))
            bx2 = int(rx - 1 - t * (rx - lx - 2))
            cv.px(bx1, y, c("steel", 2))
            cv.px(bx2, y, c("steel", 1))

    # Thick orange/kuro power cable snaking down mast to battery bank
    for y in range(29, 78):
        cx = 26 + int(2.0 * math.sin(y / 5.0))
        cv.px(cx, y, c("orange", 3))

    # 2) Salvaged Drum Alternator Nacelle & Tail Vane (`y=21..31`)
    # Sheet-metal tail boom & yellow/black hazard tail fin extending right (`x=34..58, y=20..29`)
    cv.hline(34, 48, 25, c("steel", 3))
    cv.hline(34, 48, 26, c("steel", 1))
    cv.outline_box(47, 20, 59, 29, c("yellow", 3), c("kuro", 0), hi=c("yellow", 5))
    draw_hazard_stripes(cv, 49, 22, 57, 27, band=3)

    # Alternator nacelle housing (`x=20..36, y=21..31`)
    cv.outline_box(20, 21, 36, 31, c("orange", 3), c("cha", 0), hi=c("orange", 5), sh=c("cha", 2))
    cv.vline(25, 22, 30, c("steel", 4))
    cv.vline(32, 22, 30, c("steel", 2))

    # 3) Three Symmetric 120-deg Salvaged Rotor Blades from Hub `(22, 26)` — clear of mast & tail!
    # Blade A: Straight UP (`0, -1`) -> `y=3..23`
    # Blade B: Upper-Right / Down-Right (`+0.86, +0.50`) -> `x=25..42, y=28..37` (cleanly below tail & above solar!)
    # Blade C: Down-Left (`-0.86, +0.50`) -> `x=3..20, y=28..37` (cleanly left of lattice mast!)
    hx, hy = 22, 26
    blades = [
        (-0.08, -0.99, 22, "steel", 3, 5, "red", 3),
        (0.87, -0.49, 21, "blue", 2, 4, "yellow", 4),
        (-0.82, 0.57, 21, "ibushi", 3, 5, "orange", 3),
    ]
    for ux, uy, blen, bramp, bmid, bhi, tip_r, tip_i in blades:
        px_perp, py_perp = -uy, ux
        for s in range(3, blen + 1):
            half_w = 2.2 if 6 <= s <= blen - 3 else 1.4
            for w_step in (-2, -1, 0, 1, 2):
                wf = w_step * 0.72
                if abs(wf) <= half_w:
                    bx = int(round(hx + ux * s + px_perp * wf))
                    by = int(round(hy + uy * s + py_perp * wf))
                    if s >= blen - 4:
                        col = c(tip_r, tip_i)
                    elif wf < -0.4:
                        col = c(bramp, bhi)
                    elif wf > 0.6:
                        col = c(bramp, 1)
                    else:
                        col = c(bramp, bmid)
                    cv.px(bx, by, col)

    # Rotor nose cone hub
    cv.ellipse_fill(hx, hy, 3.5, 3.5, c("kuro", 0))
    cv.ellipse_fill(hx - 0.5, hy - 0.5, 2.5, 2.5, c("steel", 5))
    cv.px(hx - 1, hy - 1, c("white", 6))

    # 4) Tilted 3/4 Solar Panel Array on Right (`x=36..75, y=46..69`)
    # Rear steel support legs
    cv.vline(42, 64, 79, c("steel", 2))
    cv.vline(70, 64, 79, c("steel", 2))
    cv.outline_box(36, 46, 75, 67, c("navy", 1), c("coolwhite", 3), hi=c("coolwhite", 5), sh=c("steel", 2))
    cv.rect(38, 48, 73, 65, c("blue", 2))
    for gx in range(43, 72, 6):
        cv.vline(gx, 48, 65, c("navy", 1))
    cv.hline(38, 73, 56, c("navy", 1))
    # Specular glass sheen diagonal
    for d in range(12):
        cv.px(40 + d, 49 + d, c("blue", 4))
        cv.px(41 + d, 49 + d, c("glass", 5))
        cv.px(56 + d // 2, 50 + d, c("blue", 4))

    # 5) Wired Battery Bank & Charge Controller Box (`x=34..73, y=70..89`)
    # Charge inverter cabinet on left of bank (`x=34..45, y=68..87`)
    cv.outline_box(34, 68, 45, 87, c("steel", 3), c("steel", 0), hi=c("steel", 5))
    cv.rect(36, 71, 43, 76, c("kuro", 1))
    cv.px(37, 73, c("green", 4))
    cv.px(39, 73, c("green", 5))
    cv.px(41, 73, c("yellow", 4))
    draw_hazard_stripes(cv, 36, 81, 43, 85, band=2)

    # 3 Heavy Salvaged Truck Batteries (`x=47..72, y=74..88`)
    for bx in (47, 55, 63):
        cv.outline_box(bx, 75, bx + 8, 88, c("kuro", 2), c("kuro", 0), hi=c("steel", 3))
        cv.hline(bx + 1, bx + 7, 77, c("yellow", 3))
        cv.px(bx + 2, 74, c("red", 4))   # + terminal
        cv.px(bx + 5, 74, c("blue", 4))  # - terminal
    # Copper jumper busbar connecting batteries
    cv.hline(44, 69, 73, c("orange", 4))

    return cv


# ---------------------------------------------------------------------------
# 10: `wl-w12-scrap-gatehouse` (`structure`, 6x4 = 96x64)
# ---------------------------------------------------------------------------

def build_scrap_gatehouse() -> Canvas:
    """Fortified settlement scrap gatehouse plated with road signs & razor barbed wire (`96x64`)."""
    cv = Canvas(6, 4)

    # Ground contact shadow & steel threshold plate (`y=56..63`)
    cv.rect(4, 59, 94, 63, c("asphalt", 0))
    cv.outline_box(26, 54, 70, 60, c("steel", 2), c("steel", 0), hi=c("steel", 4))
    draw_hazard_stripes(cv, 28, 56, 68, 59, band=4)

    # 1) Overhead Steel I-Beam Gantry Walkway & Razor Wire (`x=22..74, y=4..23`)
    draw_barbed_coil(cv, 24, 72, 8)
    cv.outline_box(22, 8, 74, 17, c("wood", 2), c("wood", 0), hi=c("cedar", 4))  # catwalk deck
    cv.outline_box(22, 16, 74, 23, c("cha", 2), c("kuro", 0), hi=c("cha", 4))     # rusted steel lintel beam
    draw_hazard_stripes(cv, 32, 18, 64, 22, band=4)
    # Hanging amber gate lantern (`x=46..50, y=22..27`)
    cv.rect(46, 22, 50, 27, c("orange", 4))
    cv.rect(47, 23, 49, 26, c("yellow", 5))

    # 2) Recessed Double Scrap Gate Doors (`x=28..68, y=23..56`)
    cv.rect(28, 23, 68, 56, c("kuro", 0))
    # Left & right armored gate leaves
    for gx0, gx1 in ((29, 48), (48, 67)):
        draw_corrugated_panel(cv, gx0, 25, gx1, 55, "steel", dark_i=1, mid_i=2, lit_i=3, hi_i=4, period=4, rust_seed=801)
        cv.hline(gx0, gx1, 25, c("steel", 4))
        cv.hline(gx0, gx1, 38, c("wood", 3))
        cv.hline(gx0, gx1, 39, c("wood", 1))
        cv.hline(gx0, gx1, 53, c("cha", 2))
    # Diagonal iron cross-brace across gate leaves + barred peep grille
    for i in range(16):
        cv.rect(31 + i, 27 + int(i * 1.5), 33 + i, 29 + int(i * 1.5), c("cha", 3))
        cv.rect(63 - i, 27 + int(i * 1.5), 65 - i, 29 + int(i * 1.5), c("cha", 3))
    cv.vline(48, 24, 55, c("kuro", 0))  # center seam
    cv.outline_box(43, 31, 53, 37, c("kuro", 0), c("steel", 4))  # drop bar latch

    # 3) Twin Flanking Scrap Bastion Towers (`x=2..29` and `x=67..94`, `y=4..60`)
    for bx0, bx1, is_left in ((2, 29, True), (67, 94, False)):
        draw_barbed_coil(cv, bx0 + 2, bx1 - 2, 8)
        # 3/4 Top Sandbagged & Timber Lookout Platform (`y=8..22`)
        cv.outline_box(bx0, 8, bx1, 22, c("wood", 2), c("wood", 0), hi=c("cedar", 4), sh=c("wood", 1))
        # Stacked sandbags along parapet (`straw`)
        for sx in range(bx0 + 2, bx1 - 6, 7):
            cv.outline_box(sx, 10, sx + 7, 15, c("straw", 3), c("straw", 0), hi=c("straw", 5))
            cv.outline_box(sx + 1, 14, sx + 7, 19, c("straw", 2), c("straw", 0), hi=c("straw", 4))

        # Bastion Front Corrugated & Bolted Scrap Armor (`y=22..59`)
        cv.outline_box(bx0, 22, bx1, 59, c("ibushi", 2), c("kuro", 0))
        draw_corrugated_panel(
            cv, bx0 + 2, 24, bx1 - 2, 57,
            "cha" if is_left else "ibushi",
            dark_i=1, mid_i=2, lit_i=3, hi_i=4, period=4, rust_seed=811,
        )
        # Heavy steel corner H-beams
        cv.outline_box(bx0, 20, bx0 + 4, 59, c("steel", 3), c("steel", 0), hi=c("steel", 5))
        cv.outline_box(bx1 - 4, 20, bx1, 59, c("steel", 2), c("steel", 0), hi=c("steel", 4))

        if is_left:
            # Red Octagonal STOP Sign bolted as armor (`x=7..18, y=28..39`)
            cv.ellipse_fill(12.5, 33.5, 5.5, 5.5, c("white", 5))
            cv.ellipse_fill(12.5, 33.5, 4.5, 4.5, c("red", 3))
            cv.hline(10, 16, 33, c("white", 6))
            cv.hline(10, 16, 34, c("white", 4))
            # Yellow diamond road sign (`x=17..25, y=38..46`)
            for dy in range(-4, 5):
                w = 4 - abs(dy)
                cv.hline(21 - w, 22 + w, 42 + dy, c("yellow", 4 if dy <= 0 else 3))
            cv.vline(21, 40, 44, c("kuro", 0))
            draw_tire_stack(cv, 11, 58, count=2, rx=6)
        else:
            # Salvaged Green Highway Exit Sign (`x=72..89, y=27..38`)
            cv.outline_box(72, 27, 89, 38, c("midori", 3), c("white", 5), hi=c("midori", 4))
            cv.hline(75, 86, 30, c("white", 5))
            cv.hline(75, 82, 33, c("white", 4))
            # Blue route shield patch (`x=73..81, y=40..48`)
            cv.outline_box(73, 40, 81, 48, c("blue", 3), c("white", 4), hi=c("blue", 5))
            draw_tire_stack(cv, 84, 58, count=2, rx=6)

    return cv


# ---------------------------------------------------------------------------
# 11: `wl-w12-corrugated-wall-h` (`structure`, 4x2 = 64x32)
# ---------------------------------------------------------------------------

def build_corrugated_wall_h() -> Canvas:
    """Horizontal rusted corrugated metal barrier reinforced with scrap tires (`64x32`)."""
    cv = Canvas(4, 2)

    # Ground contact shadow across full horizontal span
    cv.rect(0, 28, 64, 31, c("asphalt", 0))

    # Coiled barbed wire along top crest (`y=2..6`)
    draw_barbed_coil(cv, 1, 63, 6)

    # 3/4 Top Wooden Cap Rail & Corrugated Top Lip (`y=6..11`)
    cv.outline_box(0, 6, 64, 11, c("cedar", 3), c("wood", 0), hi=c("cedar", 5), sh=c("wood", 1))

    # Front Corrugated Sheet Panels (`y=11..28`) — 3 mismatched salvaged sheets
    draw_corrugated_panel(cv, 0, 11, 22, 28, "cha", dark_i=1, mid_i=3, lit_i=4, hi_i=5, period=4, rust_seed=901)
    draw_corrugated_panel(cv, 22, 11, 44, 28, "steel", dark_i=1, mid_i=2, lit_i=4, hi_i=5, period=4, rust_seed=907)
    draw_corrugated_panel(cv, 44, 11, 64, 28, "tile", dark_i=1, mid_i=2, lit_i=3, hi_i=4, period=4, rust_seed=913)

    # Bolted yellow road-sign patch on middle sheet (`x=27..37, y=13..21`)
    cv.outline_box(27, 13, 37, 21, c("yellow", 3), c("cha", 1), hi=c("yellow", 5))
    draw_hazard_stripes(cv, 28, 15, 36, 19, band=3)

    # Heavy vertical steel H-beam stanchions at `x=1..5`, `x=30..34`, `x=59..63` (Wait: move center post to `x=20..24` & `x=42..46` at panel seams!)
    for px0 in (1, 20, 42, 59):
        cv.outline_box(px0, 5, px0 + 4, 29, c("steel", 3), c("steel", 0), hi=c("steel", 5))

    # Stacked scrap tires & sandbag buttresses along front toe (`y=19..29`)
    draw_tire_stack(cv, 12, 28, count=2, rx=5)
    draw_tire_stack(cv, 52, 28, count=2, rx=5)
    cv.outline_box(26, 23, 38, 29, c("straw", 3), c("straw", 0), hi=c("straw", 5))

    return cv


# ---------------------------------------------------------------------------
# 12: `wl-w12-corrugated-wall-v` (`structure`, 1x4 = 16x64)
# ---------------------------------------------------------------------------

def build_corrugated_wall_v() -> Canvas:
    """Vertical rusted corrugated metal & steel girder barrier in 3/4 view (`16x64`)."""
    cv = Canvas(1, 4)

    # Right-side 3/4 ground contact shadow (`x=12..15, y=2..64`)
    cv.rect(12, 2, 15, 64, c("asphalt", 0))

    # Continuous vertical 3/4 wall core (`x=2..12, y=0..64`):
    # Left sunlit corrugated tin cladding (`x=2..5`), center timber/iron spine (`x=5..9`),
    # right shaded corrugated face (`x=9..12`).
    for y in range(0, 64):
        rib = (y % 4)
        # Left sunlit face
        cv.px(2, y, c("cha", 1))
        cv.px(3, y, c("cha", 5 if rib in (0, 1) else 3))
        cv.px(4, y, c("cha", 4 if rib == 0 else 3))
        # Top thickness plane of timber spine & barbed wire
        cv.px(5, y, c("wood", 1))
        cv.px(6, y, c("cedar", 4 if (y % 8 < 6) else 2))
        cv.px(7, y, c("cedar", 3))
        cv.px(8, y, c("wood", 0))
        # Right shaded galvanized/rusted face
        seg_ramp = "steel" if (16 <= y < 44) else "cha"
        cv.px(9, y, c(seg_ramp, 3 if rib == 0 else 2))
        cv.px(10, y, c(seg_ramp, 2 if rib in (0, 1) else 1))
        cv.px(11, y, c("kuro", 0))

        # Coiled razor wire glints along top spine (`x=4..9`)
        phase = y % 6
        if phase == 1:
            cv.px(5, y, c("steel", 5))
            cv.px(6, y, c("steel", 4))
        elif phase == 3:
            cv.px(7, y, c("steel", 4))
            cv.px(8, y, c("steel", 2))

    # Three heavy 3/4 Steel H-Beam Stanchion Posts (`y=1..8`, `y=28..35`, `y=55..63`)
    for py0 in (1, 28, 55):
        # 3/4 top cap plate of H-beam
        cv.outline_box(1, py0, 12, py0 + 5, c("steel", 4), c("steel", 0), hi=c("steel", 6), sh=c("steel", 2))
        cv.hline(3, 10, py0 + 2, c("steel", 1))
        # Short visible front flange skirt below cap
        cv.outline_box(2, py0 + 5, 12, py0 + 8, c("steel", 2), c("steel", 0), hi=c("steel", 3))
        cv.px(3, py0 + 6, c("cha", 4))  # bolt rust

    return cv


# ---------------------------------------------------------------------------
# Preview Contact Sheet Builder (`/tmp/preview_w07.png` at 3x)
# ---------------------------------------------------------------------------

def render_preview_3x(items: list[dict], out_path: Path) -> None:
    scale = 3
    pad = 18
    label_h = 20
    cols = 4
    rows = math.ceil(len(items) / cols)

    cell_w = max(it["canvas"].w * scale for it in items) + pad * 2
    cell_h = max(it["canvas"].h * scale for it in items) + pad * 2 + label_h

    sheet = Image.new("RGBA", (cols * cell_w + pad, rows * cell_h + pad), (34, 34, 42, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, it in enumerate(items):
        r, col = divmod(idx, cols)
        ox = pad + col * cell_w
        oy = pad + r * cell_h
        cv: Canvas = it["canvas"]
        up = cv.im.resize((cv.w * scale, cv.h * scale), Image.Resampling.NEAREST)

        # Subtle checkerboard behind sprite to inspect silhouette & alpha
        sx = ox + (cell_w - up.width) // 2
        sy = oy + label_h + (cell_h - label_h - up.height) // 2
        for cy in range(0, up.height, 12):
            for cx in range(0, up.width, 12):
                chk = (52, 52, 62, 255) if ((cx // 12 + cy // 12) % 2 == 0) else (44, 44, 54, 255)
                draw.rectangle([sx + cx, sy + cy, sx + min(up.width, cx + 12) - 1, sy + min(up.height, cy + 12) - 1], fill=chk)

        sheet.alpha_composite(up, (sx, sy))
        tag = f"{it['id'].replace('wl-w12-', '')} ({it['w']}x{it['h']})"
        draw.text((ox + 6, oy + 4), tag, fill=(230, 228, 216, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")
    print(f"[w07] Saved 3x preview -> {out_path} ({sheet.width}x{sheet.height})")


def main() -> None:
    items = [
        {
            "id": "wl-w12-ter-cracked-tarmac",
            "name": "갈라진 황무지 아스팔트 바닥",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["wasteland", "terrain", "ground", "tarmac", "asphalt", "cracked"],
            "description": "갈라진 틈과 골재 마모가 드러난 저대비 황무지 아스팔트 4x4 심리스 바닥 타일.",
            "canvas": build_ter_cracked_tarmac(),
        },
        {
            "id": "wl-w12-ter-rust-dust",
            "name": "붉은 모래먼지 황무지 바닥",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["wasteland", "terrain", "ground", "dust", "rust", "sand"],
            "description": "바람결 모래 물결과 산화철 자갈이 깔린 저대비 붉은 황무지 흙먼지 4x4 심리스 바닥.",
            "canvas": build_ter_rust_dust(),
        },
        {
            "id": "wl-w12-ter-bunker-slab",
            "name": "방공호 콘크리트 타일 바닥",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["wasteland", "terrain", "ground", "bunker", "concrete", "slab"],
            "description": "볼트 홈과 신축 줄눈이 새겨진 저대비 방공호 프리캐스트 콘크리트 슬래브 4x4 심리스 바닥.",
            "canvas": build_ter_bunker_slab(),
        },
        {
            "id": "wl-w12-ter-toxic-sludge",
            "name": "녹색 방사능 오염 웅덩이 바닥",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "passage": "blocked",
            "tags": ["wasteland", "terrain", "ground", "toxic", "sludge", "radioactive", "hazard"],
            "description": "점성 있는 녹색 오염수와 산성 기포가 소용돌이치는 통행 불가 방사능 슬러지 4x4 심리스 바닥.",
            "canvas": build_ter_toxic_sludge(),
        },
        {
            "id": "wl-w12-vault-blast-gate",
            "name": "지하 방공호 볼트 강철 방폭문 입구",
            "type": "building",
            "w": 8,
            "h": 7,
            "tags": ["wasteland", "building", "vault", "bunker", "blast-gate", "fortress"],
            "description": "노란 경고 줄무늬 콘크리트 옹벽과 '07' 각인 대형 톱니 강철 방폭문을 갖춘 지하 볼트 입구.",
            "canvas": build_vault_blast_gate(),
        },
        {
            "id": "wl-w12-container-shanty-2f",
            "name": "수출 컨테이너 2층 적층 판잣집",
            "type": "building",
            "w": 7,
            "h": 7,
            "tags": ["wasteland", "building", "container", "shanty", "housing", "solar"],
            "description": "파란 1층·붉은 2층 녹슨 컨테이너를 엇갈려 적층하고 외부 철계단과 태양광 패널을 얹은 생존자 주거지.",
            "canvas": build_container_shanty_2f(),
        },
        {
            "id": "wl-w12-scrap-saloon-bar",
            "name": "황무지 생존자 고철 주점",
            "type": "building",
            "w": 7,
            "h": 6,
            "tags": ["wasteland", "building", "saloon", "bar", "neon", "shop"],
            "description": "핑크 네온 'BAR' 간판, 줄무늬 천막 차양, 프로판 가스통, 드럼통 야외 테라스를 갖춘 고철 주점.",
            "canvas": build_scrap_saloon_bar(),
        },
        {
            "id": "wl-w12-water-purifier-tower",
            "name": "급수탑 개조 정수 타워",
            "type": "building",
            "w": 6,
            "h": 7,
            "tags": ["wasteland", "building", "water-tower", "purifier", "utility", "tank"],
            "description": "리벳 물탱크 아래 여과 실린더·수위 투시관·붉은 압력 밸브·철골 다리를 결합한 정착지 정수 타워.",
            "canvas": build_water_purifier_tower(),
        },
        {
            "id": "wl-w12-wind-solar-station",
            "name": "고철 풍력·태양광 발전 스테이션",
            "type": "structure",
            "w": 5,
            "h": 6,
            "tags": ["wasteland", "structure", "wind-turbine", "solar", "power", "battery"],
            "description": "고철 3엽 프로펠러 풍력 타워와 경사 태양광 어레이·배터리 뱅크를 결합한 자가 발전 설비.",
            "canvas": build_wind_solar_station(),
        },
        {
            "id": "wl-w12-scrap-gatehouse",
            "name": "가시철망·표지판 보강 고철 성문",
            "type": "structure",
            "w": 6,
            "h": 4,
            "tags": ["wasteland", "structure", "gatehouse", "gate", "fortress", "barbed-wire"],
            "description": "가시철망, 모래주머니 망루, 도로 표지판 장갑판을 덧댄 정착지 이중 고철 성문.",
            "canvas": build_scrap_gatehouse(),
        },
        {
            "id": "wl-w12-corrugated-wall-h",
            "name": "함석판·폐타이어 가로 방벽",
            "type": "structure",
            "w": 4,
            "h": 2,
            "tags": ["wasteland", "structure", "wall", "barricade", "corrugated", "horizontal"],
            "description": "녹슨 함석판과 철골 기둥, 폐타이어·모래주머니로 하단을 보강한 가로형 방벽.",
            "canvas": build_corrugated_wall_h(),
        },
        {
            "id": "wl-w12-corrugated-wall-v",
            "name": "함석판·철골 세로 방벽",
            "type": "structure",
            "w": 1,
            "h": 4,
            "tags": ["wasteland", "structure", "wall", "barricade", "corrugated", "vertical"],
            "description": "H빔 기둥과 가시철망 상단, 양면 녹슨 함석판을 3/4 시점으로 조형한 세로형 방벽.",
            "canvas": build_corrugated_wall_v(),
        },
    ]

    verify_and_publish("w07", "wasteland-ruins", items)
    render_preview_3x(items, Path("/tmp/preview_w07.png"))


if __name__ == "__main__":
    main()
