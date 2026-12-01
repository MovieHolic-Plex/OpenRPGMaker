#!/usr/bin/env python3
"""Worker A18 — `sky-island` Terrains, Celestial Buildings & Sky Bridges (Floor-180 P1).

Authors 29 authentic 3/4 top-down Sky-Island / Floating Kingdom / Aether Airship Port sprites:
  Part A — 6 Toroidal Seamless 4x4 (64x64px) Ground Terrains (`type="terrain"`, `place="ground"`):
    1. si-f18-ter-sky-meadow      (4x4, emerald sky meadow, lawn 2..4)
    2. si-f18-ter-cloud-sea       (4x4, billowy silver-blue cloud sea, blocked)
    3. si-f18-ter-aether-water    (4x4, luminous sky-cyan aether spring water, blocked)
    4. si-f18-ter-marble-plaza    (4x4, white-cream marble ashlar plaza)
    5. si-f18-ter-sunstone-road   (4x4, warm golden sunstone cobbles)
    6. si-f18-ter-sanctum-mosaic  (4x4, azure lapis-lazuli sanctum floor mosaic)
  Part B — 13 Sky-Kingdom Buildings (`type="building"`):
    7. si-f18-bld-skyship-dockhouse      (9x6)
    8. si-f18-bld-wind-crystal-cathedral (8x7)
    9. si-f18-bld-celestial-observatory  (7x6)
   10. si-f18-bld-cloud-weaver-atelier   (6x5)
   11. si-f18-bld-skyknight-barracks     (7x5)
   12. si-f18-bld-griffin-aviary         (6x6)
   13. si-f18-bld-cloudberry-bakery      (6x5)
   14. si-f18-bld-aether-forge-smithy    (7x5)
   15. si-f18-bld-council-spire-hall     (8x6)
   16. si-f18-bld-skypirate-tavern       (7x5)
   17. si-f18-bld-sunstone-greenhouse    (6x5)
   18. si-f18-bld-aether-lighthouse      (5x7)
   19. si-f18-bld-ancient-sky-shrine     (7x6)
  Part C — 10 Balustrades, Sky-Gates & Bridges (`type="structure"`):
   20. si-f18-str-marble-balustrade-h    (4x2)
   21. si-f18-str-marble-balustrade-v    (2x4)
   22. si-f18-str-golden-wing-gate       (6x4)
   23. si-f18-str-rainbow-aether-bridge-h(6x3)
   24. si-f18-str-skyplank-bridge-v      (3x5)
   25. si-f18-str-cliff-retaining-wall-h (4x3)
   26. si-f18-str-mooring-gangway-h      (5x3)
   27. si-f18-str-wind-vane-pylon        (3x5)
   28. si-f18-str-floating-step-stones   (4x2)
   29. si-f18-str-winged-colonnade-h     (5x4)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from _pal import TRANSPARENT, Canvas, c, verify_and_publish  # noqa: E402


# ===========================================================================
# Architectural & Celestial Craftsmanship Helpers
# ===========================================================================


def marble_ashlar(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "white",
    mortar_i: int = 2,
    shade_i: int = 3,
    body_i: int = 5,
    hi_i: int = 6,
    row_h: int = 5,
    block_w: int = 10,
    warm_vein: bool = True,
) -> None:
    """Dressed celestial white/cream marble wall with subtle bevels and warm veins."""
    for y in range(y0, y1):
        ry = (y - y0) % row_h
        r_idx = (y - y0) // row_h
        off = (block_w // 2) if (r_idx % 2 == 1) else 0
        for x in range(x0, x1):
            rx = (x - x0 + off) % block_w
            b_idx = (x - x0 + off) // block_w
            hv = (b_idx * 7 + r_idx * 13) % 11
            if ry == row_h - 1 or rx == 0:
                cv.px(x, y, c(ramp, mortar_i))
            elif ry == 0 and rx > 1 and hv < 7:
                cv.px(x, y, c(ramp, hi_i))
            elif warm_vein and hv in (2, 9) and ry in (2, 3):
                cv.px(x, y, c("cream", min(6, body_i)))
            elif hv in (0, 5):
                cv.px(x, y, c(ramp, shade_i))
            else:
                cv.px(x, y, c(ramp, body_i))
    # Subtle cornice shadow at top of wall
    if y1 - y0 >= 4:
        cv.hline(x0, x1, y0, c(ramp, max(1, mortar_i - 1)))
        cv.hline(x0, x1, y0 + 1, c(ramp, mortar_i))


def marble_quoins(
    cv: Canvas,
    x: int,
    y0: int,
    y1: int,
    side: str = "left",
    ramp: str = "white",
    gold_trim: bool = False,
) -> None:
    """Alternating long-short marble corner quoins with optional gold accent."""
    step = 4
    for idx, y in enumerate(range(y0, y1, step)):
        yb = min(y1, y + step)
        w = 5 if (idx % 2 == 0) else 3
        xa = x if side == "left" else x - w
        xb = x + w if side == "left" else x
        cv.rect(xa, y, xb, yb, c(ramp, 5))
        cv.hline(xa, xb, y, c(ramp, 6))
        cv.hline(xa, xb, yb - 1, c(ramp, 2))
        if side == "left":
            cv.vline(xa, y, yb, c(ramp, 1))
            cv.vline(xb - 1, y, yb, c("yellow", 3) if gold_trim and idx % 2 == 0 else c(ramp, 2))
        else:
            cv.vline(xb - 1, y, yb, c(ramp, 1))
            cv.vline(xa, y, yb, c("yellow", 3) if gold_trim and idx % 2 == 0 else c(ramp, 2))


def fluted_column(
    cv: Canvas,
    cx: int,
    y0: int,
    y1: int,
    half_w: int = 3,
    gold_cap: bool = True,
    weathered: bool = False,
) -> None:
    """Classical fluted marble pillar with Attic base and golden/Ionic capital."""
    ramp = "stone" if weathered else "white"
    # Base plinth
    cv.rect(cx - half_w - 1, y1 - 3, cx + half_w + 2, y1, c(ramp, 3))
    cv.hline(cx - half_w - 1, cx + half_w + 2, y1 - 3, c(ramp, 6))
    cv.hline(cx - half_w - 1, cx + half_w + 2, y1 - 1, c(ramp, 1))
    # Shaft with vertical flutes (top-left lit)
    for x in range(cx - half_w, cx + half_w + 1):
        dx = x - cx
        if dx == -half_w:
            col = c(ramp, 2)
        elif dx == half_w:
            col = c(ramp, 1)
        elif (dx + half_w) % 2 == 1:
            col = c(ramp, 6 if dx <= 0 else 5)
        else:
            col = c(ramp, 4 if dx <= 0 else 3)
        cv.vline(x, y0 + 3, y1 - 3, col)
    # Capital
    if gold_cap:
        cv.rect(cx - half_w - 1, y0, cx + half_w + 2, y0 + 3, c("yellow", 3))
        cv.hline(cx - half_w - 1, cx + half_w + 2, y0, c("yellow", 5))
        cv.hline(cx - half_w - 1, cx + half_w + 2, y0 + 2, c("yellow", 1))
        cv.px(cx - half_w - 1, y0 + 1, c("yellow", 4))
        cv.px(cx + half_w + 1, y0 + 1, c("yellow", 2))
    else:
        cv.rect(cx - half_w - 1, y0, cx + half_w + 2, y0 + 3, c(ramp, 5))
        cv.hline(cx - half_w - 1, cx + half_w + 2, y0, c(ramp, 6))
        cv.hline(cx - half_w - 1, cx + half_w + 2, y0 + 2, c(ramp, 2))


def sky_shingle_slope(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "blue",
    dark_i: int = 1,
    mid_i: int = 3,
    hi_i: int = 5,
    step_y: int = 4,
    step_x: int = 6,
) -> None:
    """3/4 scalloped sky-kingdom slate/ceramic roof slope with upper-sun sheen."""
    span = max(1, y1 - y0)
    for y in range(y0, y1):
        ry = (y - y0) % step_y
        r_idx = (y - y0) // step_y
        off = (step_x // 2) if (r_idx % 2 == 1) else 0
        upper = (y - y0) < (span * 0.42)
        lower = (y - y0) > (span * 0.78)
        for x in range(x0, x1):
            rx = (x - x0 + off) % step_x
            if ry == step_y - 1:
                cv.px(x, y, c(ramp, dark_i if rx not in (0, step_x - 1) else max(0, dark_i - 1)))
            elif rx == 0:
                cv.px(x, y, c(ramp, max(0, mid_i - 1)))
            elif ry == 0:
                cv.px(x, y, c(ramp, hi_i if upper else min(hi_i, mid_i + 1)))
            else:
                tone = mid_i + (1 if upper and rx in (1, 2) else (-1 if lower and ry == 2 else 0))
                cv.px(x, y, c(ramp, max(dark_i, min(hi_i, tone))))


def draw_gable_roof(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "blue",
    gold_trim: bool = True,
    pediment_fill: str = "white",
    gable_w: int | None = None,
) -> tuple[int, int]:
    """3/4 pitched roof with receding north ridge + south-facing triangular pediment."""
    cx = (x0 + x1) // 2
    gw = gable_w or max(16, (x1 - x0) // 3)
    # Main pitched horizontal roof block (3/4 top surface visible!)
    sky_shingle_slope(cv, x0 + 2, y0 + 2, x1 - 2, y1 - 2, ramp=ramp, dark_i=1, mid_i=3, hi_i=5)
    # Outline & ridge beam
    outline_col = c(ramp, 0)
    trim_hi = c("yellow", 5) if gold_trim else c("white", 6)
    trim_mid = c("yellow", 3) if gold_trim else c("white", 4)
    trim_dk = c("yellow", 1) if gold_trim else c("white", 2)
    cv.hline(x0 + 2, x1 - 2, y0, outline_col)
    cv.hline(x0 + 1, x1 - 1, y0 + 1, trim_hi)
    cv.hline(x0 + 1, x1 - 1, y0 + 2, trim_mid)
    # Eaves Fascia at south edge
    cv.hline(x0, x1, y1 - 3, trim_hi)
    cv.hline(x0, x1, y1 - 2, trim_mid)
    cv.hline(x0, x1, y1 - 1, outline_col)
    cv.vline(x0, y0 + 2, y1, outline_col)
    cv.vline(x1 - 1, y0 + 2, y1, outline_col)
    cv.vline(x0 + 1, y0 + 2, y1 - 2, trim_mid)
    cv.vline(x1 - 2, y0 + 2, y1 - 2, trim_dk)

    # Central forward gable pediment (receding ridge line going north!)
    apex_y = y0 + 3
    cv.vline(cx - 1, y0, apex_y + 1, trim_hi)
    cv.vline(cx, y0, apex_y + 1, trim_mid)
    gh = max(8, y1 - apex_y - 1)
    for dy in range(gh + 1):
        y = apex_y + dy
        hw = int((gw // 2) * (dy / max(1, gh)))
        # Fill triangular pediment face
        if dy >= 2 and hw >= 2:
            for x in range(cx - hw + 2, cx + hw - 1):
                cv.px(x, y, c(pediment_fill, 5 if x < cx else 4))
        # Sloped bargeboards
        cv.px(cx - hw - 1, y, outline_col)
        cv.px(cx + hw + 1, y, outline_col)
        cv.px(cx - hw, y, trim_hi)
        cv.px(cx + hw, y, trim_mid)
        if hw >= 1:
            cv.px(cx - hw + 1, y, trim_mid)
            cv.px(cx + hw - 1, y, trim_dk)
    cv.hline(cx - gw // 2, cx + gw // 2 + 1, y1 - 1, outline_col)
    cv.hline(cx - gw // 2 + 1, cx + gw // 2, y1 - 2, trim_mid)
    return cx, (apex_y + y1) // 2


def golden_wing_crest(cv: Canvas, cx: int, cy: int, span: int = 8, gem_ramp: str = "teal") -> None:
    """Sculpted golden pair of celestial wings flanking a glowing aether gem."""
    for s in (-1, 1):
        for dx in range(2, span + 1):
            lift = (dx - 1) // 2
            wy = cy - lift
            feather_len = max(2, 4 - dx // 3)
            hi = c("yellow", 5 if s < 0 else 4)
            mid = c("yellow", 3)
            dk = c("yellow", 1)
            cv.px(cx + s * dx, wy - 1, c("yellow", 0))
            cv.px(cx + s * dx, wy, hi)
            for fy in range(1, feather_len):
                cv.px(cx + s * dx, wy + fy, mid if fy < feather_len - 1 else dk)
    # Central gem & gold bezel
    cv.rect(cx - 2, cy - 2, cx + 3, cy + 3, c("yellow", 1))
    cv.rect(cx - 1, cy - 1, cx + 2, cy + 2, c(gem_ramp, 4))
    cv.px(cx - 1, cy - 1, c(gem_ramp, 5))
    cv.px(cx + 1, cy + 1, c(gem_ramp, 2))


def arched_doorway(
    cv: Canvas,
    cx: int,
    y0: int,
    y1: int,
    half_w: int = 6,
    frame_ramp: str = "white",
    door_ramp: str = "wood",
    gold_arch: bool = True,
) -> None:
    """South-facing arched building entrance with depth recess, double doors & threshold."""
    arch_r = half_w
    spring_y = y0 + arch_r
    # Outer arch surround
    for y in range(y0, y1):
        for x in range(cx - half_w - 2, cx + half_w + 3):
            dx = x - cx
            if y < spring_y:
                dist = math.hypot(dx, (spring_y - y) * 1.05)
                if dist > arch_r + 2.2:
                    continue
                if dist >= arch_r + 1.1:
                    cv.px(x, y, c(frame_ramp, 1))
                elif dist >= arch_r - 0.3:
                    cv.px(x, y, c("yellow", 4 if dx <= 0 else 3) if gold_arch else c(frame_ramp, 6 if dx <= 0 else 4))
                else:
                    # Recessed tympanum / fanlight
                    cv.px(x, y, c("teal", 4 if (dx + y) % 3 else 5))
            else:
                if abs(dx) == half_w + 2:
                    cv.px(x, y, c(frame_ramp, 1))
                elif abs(dx) == half_w + 1:
                    cv.px(x, y, c(frame_ramp, 6 if dx < 0 else 4))
                elif abs(dx) == half_w:
                    cv.px(x, y, c(door_ramp, 0))
                else:
                    # Wood door panels
                    tone = 3 if abs(dx) in (1, half_w - 1) else 4
                    if (y - spring_y) < 2:
                        tone = 1  # arch soffit shadow
                    cv.px(x, y, c(door_ramp, tone))
    # Center seam & brass handles
    cv.vline(cx, spring_y, y1 - 1, c(door_ramp, 1))
    handle_y = (spring_y + y1) // 2
    cv.px(cx - 2, handle_y, c("yellow", 5))
    cv.px(cx + 2, handle_y, c("yellow", 4))
    # Marble threshold step
    cv.rect(cx - half_w - 3, y1 - 2, cx + half_w + 4, y1, c("white", 5))
    cv.hline(cx - half_w - 3, cx + half_w + 4, y1 - 2, c("white", 6))
    cv.hline(cx - half_w - 3, cx + half_w + 4, y1 - 1, c("white", 2))


def arched_window(
    cv: Canvas,
    cx: int,
    y0: int,
    w: int = 8,
    h: int = 12,
    glow_ramp: str = "glass",
    gold_mullion: bool = True,
) -> None:
    """Celestial arched window with diagonal sky reflection and stone sill."""
    x0 = cx - w // 2
    x1 = x0 + w
    y1 = y0 + h
    # Frame
    cv.rect(x0 - 1, y0 + 1, x1 + 1, y1, c("white", 2))
    cv.hline(x0, x1, y0, c("white", 2))
    cv.rect(x0, y0 + 1, x1, y1 - 1, c(glow_ramp, 3))
    # Arch top corners clipped back to wall frame
    cv.px(x0, y0 + 1, c("white", 5))
    cv.px(x1 - 1, y0 + 1, c("white", 4))
    # Glass sky reflection & inner shadow
    cv.hline(x0 + 1, x1 - 1, y0 + 1, c(glow_ramp, 1))
    for k in range(min(w - 2, h - 4)):
        cv.px(x0 + 1 + k, y0 + 2 + k, c(glow_ramp, 6))
        if x0 + 2 + k < x1 - 1:
            cv.px(x0 + 2 + k, y0 + 2 + k, c(glow_ramp, 5))
    # Mullions
    mc = c("yellow", 3) if gold_mullion else c("white", 5)
    cv.vline(cx, y0 + 1, y1 - 1, mc)
    cv.hline(x0, x1, y0 + h // 2, mc)
    # Stone sill
    cv.hline(x0 - 2, x1 + 2, y1 - 1, c("white", 6))
    cv.hline(x0 - 2, x1 + 2, y1, c("white", 2))


def striped_awning(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp_a: str = "blue",
    ramp_b: str = "cream",
    stripe_w: int = 4,
) -> None:
    """3/4 sloped cloth awning with scalloped valance & cast shadow beneath."""
    cv.hline(x0, x1, y0, c(ramp_a, 0))
    for y in range(y0 + 1, y1 - 2):
        shade_shift = -1 if y == y1 - 3 else (1 if y == y0 + 1 else 0)
        for x in range(x0, x1):
            is_a = ((x - x0) // stripe_w) % 2 == 0
            rmp = ramp_a if is_a else ramp_b
            base = 4 if is_a else 5
            cv.px(x, y, c(rmp, max(1, min(5, base + shade_shift))))
    # Scalloped valance fringe
    for x in range(x0, x1):
        is_a = ((x - x0) // stripe_w) % 2 == 0
        rmp = ramp_a if is_a else ramp_b
        cv.px(x, y1 - 2, c(rmp, 2 if is_a else 3))
        if (x - x0) % 2 == 0:
            cv.px(x, y1 - 1, c("yellow", 4))
        else:
            cv.px(x, y1 - 1, c(ramp_a, 0))


# ===========================================================================
# PART A — 6 Toroidal Seamless 4x4 (64x64px) Ground Terrains
# ===========================================================================


def _torus_blob(cv: Canvas, cx: int, cy: int, rx: int, ry: int, col: tuple[int, int, int, int]) -> None:
    """Toroidally wrapped ellipse on a 64x64 seamless terrain canvas."""
    w, h = cv.w, cv.h
    for dy in range(-ry - 1, ry + 2):
        for dx in range(-rx - 1, rx + 2):
            if (dx / max(1.0, rx)) ** 2 + (dy / max(1.0, ry)) ** 2 <= 1.0:
                cv.px((cx + dx) % w, (cy + dy) % h, col)


def build_ter_sky_meadow() -> Canvas:
    """1. si-f18-ter-sky-meadow: breezy emerald sky-island grass using lawn 2,3,4."""
    cv = Canvas(4, 4, c("lawn", 3))
    # Soft 64x64 toroidal wind-rippled grass bands in lawn 3 & lawn 4 (dL = 5.06)
    for y in range(64):
        for x in range(64):
            wave = math.sin((x + y * 0.75) * 2 * math.pi / 32.0) + 0.5 * math.cos((x * 0.5 - y) * 2 * math.pi / 32.0)
            if wave > 0.45:
                cv.px(x, y, c("lawn", 4))
    # Clustered 3x2 / 4x2 leaf blades (no 1px salt-and-pepper noise!)
    tufts_hi = [
        (4, 6), (18, 12), (34, 4), (50, 10),
        (10, 22), (26, 26), (44, 20), (58, 28),
        (6, 38), (22, 42), (38, 36), (54, 44),
        (14, 54), (30, 58), (46, 52), (60, 60),
    ]
    for tx, ty in tufts_hi:
        for dy in range(2):
            for dx in range(4):
                cv.px((tx + dx) % 64, (ty + dy) % 64, c("lawn", 4))
        cv.px((tx + 1) % 64, (ty - 1) % 64, c("lawn", 4))
        cv.px((tx + 2) % 64, (ty - 1) % 64, c("lawn", 4))
    tufts_sh = [
        (12, 8), (28, 16), (46, 12), (60, 4),
        (4, 28), (20, 32), (36, 24), (52, 34),
        (14, 46), (30, 48), (48, 40), (2, 52),
        (22, 60), (40, 56), (56, 50),
    ]
    for tx, ty in tufts_sh:
        for dy in range(2):
            for dx in range(3):
                cv.px((tx + dx) % 64, (ty + dy) % 64, c("lawn", 2))
    return cv


def build_ter_cloud_sea() -> Canvas:
    """2. si-f18-ter-cloud-sea: billowy silver-blue cloud sea (coolwhite 3,4,5 + glass 6)."""
    # L values: coolwhite[3]=83.8, glass[6]=88.7, coolwhite[4]=91.1, coolwhite[5]=95.8 (span=12.0 <= 20)
    cv = Canvas(4, 4, c("coolwhite", 4))
    # Silver-blue troughs
    troughs = [
        (16, 14, 14, 8), (48, 16, 15, 8),
        (32, 34, 16, 9), (0, 36, 14, 8),
        (18, 52, 15, 8), (50, 54, 14, 8),
    ]
    for cx, cy, rx, ry in troughs:
        _torus_blob(cv, cx, cy, rx, ry, c("glass", 6))
        _torus_blob(cv, cx + 2, cy + 3, rx - 4, ry - 3, c("coolwhite", 3))
    # Billowy sunlit cloud crowns (top-left lit)
    puffs = [
        (12, 8, 12, 7), (28, 10, 10, 6), (46, 8, 13, 7),
        (6, 26, 11, 7), (24, 24, 13, 8), (54, 26, 12, 7),
        (14, 42, 13, 7), (38, 44, 14, 8), (58, 42, 10, 6),
        (32, 58, 13, 7), (4, 58, 11, 6),
    ]
    for cx, cy, rx, ry in puffs:
        _torus_blob(cv, cx, cy, rx, ry, c("coolwhite", 4))
        _torus_blob(cv, cx - 2, cy - 2, max(4, rx - 3), max(3, ry - 2), c("coolwhite", 5))
    return cv


def build_ter_aether_water() -> Canvas:
    """3. si-f18-ter-aether-water: luminous sky-cyan spring water using teal 3,4 + glass 4,5."""
    # L values: teal[3]=62.0, glass[4]=62.2, teal[4]=73.6, glass[5]=75.3 (span=13.3 <= 20.0)
    cv = Canvas(4, 4, c("teal", 3))
    for y in range(64):
        for x in range(64):
            phase1 = math.sin((x * 2 * math.pi / 32.0) + math.sin(y * 2 * math.pi / 32.0) * 1.1)
            phase2 = math.cos((y * 2 * math.pi / 16.0) + (x * 2 * math.pi / 64.0))
            val = phase1 * 0.55 + phase2 * 0.45
            if val > 0.52:
                cv.px(x, y, c("teal", 4))
            elif val < -0.35:
                cv.px(x, y, c("glass", 4))
    # Horizontal luminous caustic ribbons (4-7px wide, 2px tall so adj_dl stays very low)
    ribbons = [
        (6, 5, 7), (36, 9, 8), (18, 19, 6), (48, 23, 7),
        (8, 35, 8), (38, 41, 6), (22, 51, 7), (52, 57, 6),
    ]
    for rx, ry, rw in ribbons:
        for dy in range(2):
            for dx in range(rw):
                cv.px((rx + dx) % 64, (ry + dy) % 64, c("teal", 4))
        for dx in range(1, rw - 1):
            cv.px((rx + dx) % 64, ry % 64, c("glass", 5))
    return cv


def build_ter_marble_plaza() -> Canvas:
    """4. si-f18-ter-marble-plaza: white-cream marble ashlar tiles using white 3..5 & cream 4,5."""
    # L values: white[3]=85.1, cream[4]=87.6, white[4]=91.0, cream[5]=93.0, white[5]=95.1 (span=10.0)
    cv = Canvas(4, 4, c("white", 4))
    row_h = 8  # 8 rows per 64px (exact divisor)
    slab_w = 16  # 4 slabs per 64px (exact divisor)
    for y in range(64):
        yy = (y + 4) % 64  # phase-shift so mortar never sits on y=0/63 wrap seam
        ry = yy % row_h
        r_idx = yy // row_h
        off = (slab_w // 2) if (r_idx % 2 == 1) else 4
        for x in range(64):
            sx = (x + off) % 64
            rx = sx % slab_w
            s_idx = sx // slab_w
            hv = (s_idx * 5 + r_idx * 3) % 7
            if ry == row_h - 1 or rx == 0:
                cv.px(x, y, c("white", 3))
            elif ry == 0 and 1 <= rx <= slab_w - 2:
                cv.px(x, y, c("white", 5) if hv != 2 else c("cream", 5))
            else:
                if hv in (1, 5):
                    cv.px(x, y, c("cream", 4) if (rx + ry) % 5 in (0, 1) else c("cream", 5))
                else:
                    cv.px(x, y, c("white", 4))
    return cv


def build_ter_sunstone_road() -> Canvas:
    """5. si-f18-ter-sunstone-road: warm golden sandstone cobbles using straw 3,4 + cream 2,3."""
    # L values: straw[3]=69.0, cream[2]=69.2, straw[4]=79.6, cream[3]=80.1 (span=11.1 <= 20.0)
    cv = Canvas(4, 4, c("straw", 3))
    row_h = 8  # 8 rows across 64px
    stone_w = 16  # 4 rounded cobbles per 64px width
    for r_idx in range(8):
        y0 = r_idx * row_h
        off = 8 if (r_idx % 2 == 1) else 0
        for s_idx in range(4):
            x0 = (s_idx * stone_w + off) % 64
            warm = (r_idx + s_idx) % 3 == 0
            body_col = c("cream", 3) if warm else c("straw", 4)
            joint_col = c("cream", 2) if warm else c("straw", 3)
            # Rounded cobble interior (14x6 inside 16x8 cell)
            for dy in range(1, 7):
                for dx in range(1, 15):
                    # Chamfer corners for rounded sunstone cobble look
                    if (dx in (1, 14) and dy in (1, 6)):
                        cv.px((x0 + dx) % 64, (y0 + dy) % 64, joint_col)
                    else:
                        cv.px((x0 + dx) % 64, (y0 + dy) % 64, body_col)
    return cv


def build_ter_sanctum_mosaic() -> Canvas:
    """6. si-f18-ter-sanctum-mosaic: azure lapis-lazuli indoor floor tiles (blue 2,3 + tile 3)."""
    # L values: blue[2]=43.0, tile[3]=51.9, blue[3]=54.4 (span=11.4 <= 20.0, rich lapis azure)
    cv = Canvas(4, 4, c("blue", 3))
    # 16x16 repeating sanctum mosaic tile (phase-shifted by +8px so mortar sits inside tile, wrap seam=0)
    for y in range(64):
        yy = (y + 8) % 64
        ty, dy = yy // 16, yy % 16
        for x in range(64):
            xx = (x + 8) % 64
            tx, dx = xx // 16, xx % 16
            alt = (tx + ty) % 2 == 0
            md = abs(dx - 7.5) + abs(dy - 7.5)
            if dx == 0 or dy == 0:
                cv.px(x, y, c("blue", 2))
            elif dx in (1, 15) or dy in (1, 15):
                cv.px(x, y, c("tile", 3))
            elif 3.8 <= md <= 5.6:
                cv.px(x, y, c("blue", 2) if alt else c("tile", 3))
            elif md < 3.8:
                cv.px(x, y, c("tile", 3) if alt else c("blue", 3))
            else:
                cv.px(x, y, c("blue", 3))
    return cv


# ===========================================================================
# PART B — 13 Sky-Kingdom Buildings (`type="building"`)
# ===========================================================================


def build_skyship_dockhouse() -> Canvas:
    """7. si-f18-bld-skyship-dockhouse (9x6 = 144x96): cobalt hangar roof, brass clock & double arch."""
    cv = Canvas(9, 6)
    w, h = cv.w, cv.h  # 144 x 96
    # Ground contact shadow
    cv.rect(6, h - 4, w - 3, h - 1, c("navy", 0))

    # Marble side wings & central terminal facade (y: 40..92)
    marble_ashlar(cv, 6, 42, w - 6, h - 4, ramp="white", mortar_i=2, shade_i=4, body_i=5, hi_i=6)
    marble_quoins(cv, 6, 42, h - 4, side="left", gold_trim=True)
    marble_quoins(cv, w - 6, 42, h - 4, side="right", gold_trim=True)
    cv.vline(5, 42, h - 3, c("white", 0))
    cv.vline(w - 6, 42, h - 3, c("white", 0))
    # Stone plinth base
    cv.rect(5, h - 8, w - 5, h - 4, c("coolwhite", 2))
    cv.hline(5, w - 5, h - 8, c("white", 6))
    cv.hline(5, w - 5, h - 4, c("navy", 0))

    # Cobalt-blue vaulted hangar barrel roof (y: 12..44, ~34% height)
    for y in range(14, 44):
        t = (y - 14) / 30.0
        inset = int((1.0 - math.sin(min(1.0, t * 1.25) * math.pi / 2)) * 12)
        xa, xb = 4 + inset, w - 4 - inset
        # Barrel vault shading + steel/brass hangar ribs
        for x in range(xa, xb):
            rib = (x - 12) % 20 in (0, 1)
            if rib:
                cv.px(x, y, c("yellow", 4 if t < 0.45 else 2))
            else:
                ry = (y - 14) % 4
                if ry == 3:
                    cv.px(x, y, c("navy", 2))
                elif t < 0.30:
                    cv.px(x, y, c("blue", 5 if (x + y) % 5 else 4))
                elif t < 0.70:
                    cv.px(x, y, c("blue", 4 if ry == 0 else 3))
                else:
                    cv.px(x, y, c("blue", 2))
        cv.px(xa, y, c("navy", 0))
        cv.px(xb - 1, y, c("navy", 0))
    cv.hline(16, w - 16, 13, c("navy", 0))
    cv.hline(16, w - 16, 14, c("yellow", 4))
    # Eaves cornice trim
    cv.rect(3, 41, w - 3, 45, c("yellow", 3))
    cv.hline(3, w - 3, 41, c("yellow", 5))
    cv.hline(3, w - 3, 44, c("navy", 0))

    # Central brass clock dormer & weathervane (top y: 1..40)
    cx = w // 2
    # Weathervane airship spire
    cv.vline(cx, 1, 12, c("yellow", 4))
    cv.vline(cx - 1, 3, 10, c("yellow", 1))
    cv.hline(cx - 5, cx + 6, 5, c("yellow", 5))
    cv.rect(cx + 2, 3, cx + 6, 7, c("teal", 4))  # wind-fin
    # Dormer clock housing
    cv.outline_box(cx - 13, 18, cx + 14, 43, c("white", 5), c("navy", 0), hi=c("white", 6), sh=c("white", 2))
    # Pediment cap over clock
    for dy in range(7):
        hw = 15 - dy * 2
        cv.hline(cx - hw, cx + hw + 1, 18 - dy, c("yellow", 4 if dy < 3 else 5))
        cv.px(cx - hw - 1, 18 - dy, c("navy", 0))
        cv.px(cx + hw + 1, 18 - dy, c("navy", 0))
    # Round brass clock face
    cv.ellipse_fill(cx, 30, 8.5, 8.5, c("yellow", 1))
    cv.ellipse_fill(cx, 30, 7.2, 7.2, c("yellow", 4))
    cv.ellipse_fill(cx, 30, 5.5, 5.5, c("cream", 6))
    cv.vline(cx, 25, 31, c("navy", 1))
    cv.hline(cx, cx + 5, 30, c("navy", 1))
    cv.px(cx, 30, c("red", 3))

    # Twin wide skyship/passenger boarding archways + central pillar
    arched_doorway(cv, cx - 18, 56, h - 4, half_w=10, frame_ramp="white", door_ramp="wood", gold_arch=True)
    arched_doorway(cv, cx + 18, 56, h - 4, half_w=10, frame_ramp="white", door_ramp="wood", gold_arch=True)
    fluted_column(cv, cx, 46, h - 4, half_w=3, gold_cap=True)
    golden_wing_crest(cv, cx, 50, span=9, gem_ramp="teal")

    # Side ticket windows & mooring bollards
    arched_window(cv, 22, 54, w=10, h=16, glow_ramp="glass", gold_mullion=True)
    arched_window(cv, w - 22, 54, w=10, h=16, glow_ramp="glass", gold_mullion=True)
    # Brass mooring rings on outer walls
    for bx in (20, w - 21):
        cv.rect(bx - 2, 76, bx + 3, 81, c("yellow", 2))
        cv.rect(bx - 1, 77, bx + 2, 80, c("yellow", 5))
    return cv


def build_wind_crystal_cathedral() -> Canvas:
    """8. si-f18-bld-wind-crystal-cathedral (8x7 = 128x112): soaring spire, rose stained glass & colonnade."""
    cv = Canvas(8, 7)
    w, h = cv.w, cv.h  # 128 x 112
    cx = w // 2
    cv.rect(8, h - 4, w - 5, h - 1, c("navy", 0))

    # Main nave walls (y: 48..108)
    marble_ashlar(cv, 10, 48, w - 10, h - 4, ramp="white", mortar_i=2, shade_i=3, body_i=5, hi_i=6)
    cv.vline(9, 48, h - 3, c("white", 0))
    cv.vline(w - 10, 48, h - 3, c("white", 0))

    # Nave azure/cobalt pitched roof (y: 24..50)
    draw_gable_roof(cv, 6, 24, w - 6, 50, ramp="blue", gold_trim=True, pediment_fill="white", gable_w=46)

    # Twin side pinnacles
    for px_c in (16, w - 17):
        for dy in range(14):
            hw = max(1, (14 - dy) // 3)
            cv.hline(px_c - hw, px_c + hw + 1, 12 + dy, c("blue", 4 if dy < 7 else 3))
            cv.px(px_c - hw - 1, 12 + dy, c("navy", 0))
            cv.px(px_c + hw + 1, 12 + dy, c("navy", 0))
        cv.vline(px_c, 8, 13, c("yellow", 5))
        cv.rect(px_c - 5, 26, px_c + 6, h - 4, c("white", 5))
        cv.vline(px_c - 5, 26, h - 4, c("white", 6))
        cv.vline(px_c + 5, 26, h - 4, c("white", 2))
        arched_window(cv, px_c, 58, w=6, h=18, glow_ramp="teal", gold_mullion=True)

    # Soaring central spire (y: 1..30)
    for dy in range(28):
        hw = int(1 + dy * 0.36)
        y = 2 + dy
        for x in range(cx - hw, cx + hw + 1):
            if abs(x - cx) == hw:
                cv.px(x, y, c("navy", 0))
            elif x == cx:
                cv.px(x, y, c("yellow", 5))
            else:
                cv.px(x, y, c("blue", 5 if x < cx else 3))
    # Floating wind-crystal finial at apex
    cv.rect(cx - 2, 0, cx + 3, 5, c("teal", 5))
    cv.px(cx, 0, c("white", 6))

    # Grand Rose Stained-Glass Window (center cx, cy=56)
    rcy = 56
    cv.ellipse_fill(cx, rcy, 11.5, 11.5, c("white", 1))
    cv.ellipse_fill(cx, rcy, 10.2, 10.2, c("yellow", 4))
    cv.ellipse_fill(cx, rcy, 8.6, 8.6, c("navy", 1))
    for dy in range(-8, 9):
        for dx in range(-8, 9):
            r2 = dx * dx + dy * dy
            if r2 <= 64:
                ang = int((math.atan2(dy, dx) + math.pi) / (math.pi / 4)) % 8
                if dx == 0 or dy == 0 or abs(dx) == abs(dy):
                    cv.px(cx + dx, rcy + dy, c("yellow", 3))
                elif r2 <= 10:
                    cv.px(cx + dx, rcy + dy, c("teal", 5))
                elif ang % 2 == 0:
                    cv.px(cx + dx, rcy + dy, c("teal", 4))
                else:
                    cv.px(cx + dx, rcy + dy, c("pink", 4))

    # Colonnade portal & wide marble sanctuary steps
    for col_x in (cx - 22, cx - 13, cx + 13, cx + 22):
        fluted_column(cv, col_x, 70, h - 7, half_w=2, gold_cap=True)
    arched_doorway(cv, cx, 74, h - 7, half_w=8, frame_ramp="white", door_ramp="cedar", gold_arch=True)
    golden_wing_crest(cv, cx, 40, span=10, gem_ramp="teal")
    # 3-tier sanctuary steps
    for s in range(3):
        sy = h - 7 + s * 1
        cv.hline(cx - 26 - s, cx + 27 + s, sy, c("white", 6 - s))
    cv.hline(cx - 28, cx + 29, h - 4, c("white", 1))
    return cv


def build_celestial_observatory() -> Canvas:
    """9. si-f18-bld-celestial-observatory (7x6 = 112x96): brass-sapphire slit dome, telescope & drum."""
    cv = Canvas(7, 6)
    w, h = cv.w, cv.h  # 112 x 96
    cx = w // 2
    cv.ellipse_fill(cx + 2, h - 6, 44, 6, c("navy", 0))

    # Cylindrical marble drum wall (y: 44..90) with radial shading for 3D roundness
    drum_rx = 42
    for y in range(44, h - 6):
        ry = (y - 44) % 5
        for x in range(cx - drum_rx, cx + drum_rx):
            nx = (x - cx) / drum_rx  # -1..1
            curve_drop = int((1.0 - math.sqrt(max(0.0, 1.0 - nx * nx))) * 5)
            yy = y + curve_drop
            if yy >= h - 4:
                continue
            if abs(x - cx) >= drum_rx - 1:
                col = c("white", 0)
            elif ry == 4:
                col = c("white", 2 if nx > 0.2 else 3)
            elif nx < -0.45:
                col = c("white", 5)
            elif nx < 0.15:
                col = c("white", 6 if ry == 0 else 5)
            elif nx < 0.60:
                col = c("white", 4)
            else:
                col = c("white", 2)
            cv.px(x, yy, col)

    # Brass equatorial ring cornice around top of drum
    for dx in range(-drum_rx - 2, drum_rx + 3):
        nx = dx / (drum_rx + 2)
        drop = int((1.0 - math.sqrt(max(0.0, 1.0 - nx * nx))) * 4)
        cv.px(cx + dx, 42 + drop, c("yellow", 5 if nx < 0.2 else 3))
        cv.px(cx + dx, 43 + drop, c("yellow", 3 if nx < 0.2 else 2))
        cv.px(cx + dx, 44 + drop, c("yellow", 0))

    # Sapphire & brass hemispherical dome (center cx, 42, rx=40, ry=34)
    dome_cy = 42
    rx, ry = 40.0, 34.0
    for y in range(6, 44):
        for x in range(cx - 41, cx + 42):
            dx, dy = (x - cx) / rx, (y - dome_cy) / ry
            r2 = dx * dx + dy * dy
            if r2 <= 1.03:
                if r2 >= 0.94:
                    cv.px(x, y, c("navy", 0))
                else:
                    # Open dark observatory slit on upper-right quadrant
                    if 3 <= x - cx <= 15 and y < 39:
                        if x - cx in (3, 15):
                            cv.px(x, y, c("yellow", 4))
                        else:
                            cv.px(x, y, c("navy", 0 if (x + y) % 5 else 2))
                        continue
                    # Brass meridian ribs
                    meridian = abs(dx) < 0.05 or abs(dx + 0.52) < 0.05 or abs(dx - 0.58) < 0.05
                    if meridian:
                        cv.px(x, y, c("yellow", 5 if dx < 0 else 3))
                    else:
                        # Specular sun highlight top-left
                        lit = (-dx * 0.6 - dy * 0.8)
                        if lit > 0.62:
                            cv.px(x, y, c("blue", 5))
                        elif lit > 0.22:
                            cv.px(x, y, c("blue", 4))
                        elif lit > -0.15:
                            cv.px(x, y, c("blue", 3))
                        else:
                            cv.px(x, y, c("blue", 2 if dx < 0.5 else 1))

    # Protruding gleaming brass telescope tube emerging from slit toward upper-right!
    for t in range(28):
        tx = cx + 8 + int(t * 0.95)
        ty = 28 - int(t * 0.72)
        barrel_r = 3 if t < 18 else 4
        for oy in range(-barrel_r, barrel_r + 1):
            for ox in range(-barrel_r, barrel_r + 1):
                if ox * ox + oy * oy <= barrel_r * barrel_r + 1:
                    if ox * ox + oy * oy >= barrel_r * barrel_r - 1:
                        cv.px(tx + ox, ty + oy, c("yellow", 0))
                    elif oy < 0:
                        cv.px(tx + ox, ty + oy, c("yellow", 5))
                    elif oy == 0:
                        cv.px(tx + ox, ty + oy, c("yellow", 3))
                    else:
                        cv.px(tx + ox, ty + oy, c("yellow", 1))
    # Glowing cyan aether lens at telescope mouth
    lx, ly = cx + 8 + int(28 * 0.95), 28 - int(28 * 0.72)
    cv.ellipse_fill(lx, ly, 3.5, 3.5, c("teal", 4))
    cv.ellipse_fill(lx - 1, ly - 1, 1.8, 1.8, c("glass", 6))

    # Zodiac frieze windows & arched south portal
    arched_window(cv, cx - 22, 56, w=8, h=14, glow_ramp="teal", gold_mullion=True)
    arched_window(cv, cx + 22, 56, w=8, h=14, glow_ramp="teal", gold_mullion=True)
    arched_doorway(cv, cx, 62, h - 3, half_w=8, frame_ramp="white", door_ramp="wood", gold_arch=True)
    golden_wing_crest(cv, cx, 53, span=7, gem_ramp="teal")
    return cv


def build_cloud_weaver_atelier() -> Canvas:
    """10. si-f18-bld-cloud-weaver-atelier (6x5 = 96x80): pastel sky-blue shingles, yarn spools & silk awning."""
    cv = Canvas(6, 5)
    w, h = cv.w, cv.h  # 96 x 80
    cv.rect(6, h - 4, w - 4, h - 1, c("stone", 0))

    # White plaster & warm cedar half-timber walls (y: 34..76)
    cv.rect(7, 34, w - 7, h - 4, c("white", 5))
    # Plaster subtle texture
    for y in range(36, h - 6, 4):
        for x in range(10, w - 10, 9):
            cv.rect(x, y, x + 3, y + 1, c("cream", 5))
    # Cedar timber framing beams
    for bx in (7, 8, w - 9, w - 8, 34, w - 35):
        cv.vline(bx, 34, h - 4, c("cedar", 2 if bx in (7, w - 8) else 3))
    cv.hline(7, w - 7, 52, c("cedar", 3))
    cv.hline(7, w - 7, 53, c("cedar", 1))
    cv.hline(6, w - 6, h - 5, c("stone", 2))
    cv.hline(6, w - 6, h - 4, c("stone", 0))

    # Pastel sky-blue shingle roof (tile 3..6 + blue 4..5, y: 6..36)
    draw_gable_roof(cv, 3, 6, w - 3, 36, ramp="tile", gold_trim=False, pediment_fill="cream", gable_w=32)
    # Dormer round attic window with pink silk curtain
    cv.ellipse_fill(w // 2, 24, 5.2, 5.2, c("cedar", 1))
    cv.ellipse_fill(w // 2, 24, 3.8, 3.8, c("pink", 4))
    cv.px(w // 2 - 1, 23, c("pink", 5))

    # Pastel pink & white silk awning over boutique display window (left side)
    striped_awning(cv, 11, 50, 50, 58, ramp_a="pink", ramp_b="white", stripe_w=4)
    # Display window showing draped azure/gold sky-silk bolts
    cv.outline_box(13, 58, 48, 71, c("glass", 2), c("cedar", 1), hi=c("glass", 5))
    cv.rect(16, 61, 23, 69, c("blue", 4))
    cv.rect(25, 60, 32, 69, c("pink", 4))
    cv.rect(34, 62, 41, 69, c("yellow", 4))
    cv.hline(15, 46, 69, c("cedar", 4))

    # South doorway on right
    arched_doorway(cv, 68, 52, h - 4, half_w=6, frame_ramp="cream", door_ramp="cedar", gold_arch=True)

    # Outdoor basket & wooden rack of fluffy cloud-yarn spools (front-left)
    cv.outline_box(10, 68, 34, 76, c("cedar", 4), c("cedar", 1), hi=c("cedar", 5))
    for idx, (sx, rmp) in enumerate([(15, "coolwhite"), (22, "pink"), (29, "teal")]):
        cv.ellipse_fill(sx, 67, 3.2, 2.8, c(rmp, 4))
        cv.ellipse_fill(sx - 1, 66, 2.0, 1.8, c(rmp, 5))
    # Hanging silk banner on upper wall
    cv.rect(64, 38, 72, 49, c("blue", 4))
    cv.hline(63, 73, 38, c("yellow", 4))
    cv.px(68, 43, c("yellow", 5))
    return cv


def build_skyknight_barracks() -> Canvas:
    """11. si-f18-bld-skyknight-barracks (7x5 = 112x80): fortified white ashlar, navy roof, shield & lances."""
    cv = Canvas(7, 5)
    w, h = cv.w, cv.h  # 112 x 80
    cx = w // 2
    cv.rect(6, h - 4, w - 4, h - 1, c("navy", 0))

    # Fortified white marble ashlar walls (y: 34..76)
    marble_ashlar(cv, 8, 34, w - 8, h - 4, ramp="white", mortar_i=2, shade_i=3, body_i=5, hi_i=6, row_h=5, block_w=12)
    marble_quoins(cv, 8, 34, h - 4, side="left", gold_trim=False)
    marble_quoins(cv, w - 8, 34, h - 4, side="right", gold_trim=False)
    cv.vline(7, 34, h - 3, c("navy", 0))
    cv.vline(w - 8, 34, h - 3, c("navy", 0))

    # Azure/navy pitched slate roof + crenellated parapet merlons (y: 6..36)
    sky_shingle_slope(cv, 8, 8, w - 8, 33, ramp="navy", dark_i=1, mid_i=3, hi_i=5)
    cv.hline(8, w - 8, 7, c("navy", 0))
    cv.hline(8, w - 8, 8, c("yellow", 4))
    # Battlement parapet along front eaves
    cv.rect(6, 30, w - 6, 35, c("white", 5))
    cv.hline(6, w - 6, 34, c("navy", 0))
    for mx in range(6, w - 10, 10):
        cv.outline_box(mx, 25, mx + 6, 31, c("white", 5), c("navy", 0), hi=c("white", 6))

    # Central raised gatehouse tower & Golden Winged Shield Crest
    cv.outline_box(cx - 16, 20, cx + 17, h - 4, c("white", 5), c("navy", 0), hi=c("white", 6))
    marble_ashlar(cv, cx - 15, 22, cx + 16, h - 5, ramp="white", mortar_i=2, shade_i=4, body_i=5, hi_i=6)
    # Winged shield crest
    golden_wing_crest(cv, cx, 34, span=10, gem_ramp="blue")
    cv.rect(cx - 4, 32, cx + 5, 41, c("yellow", 3))
    cv.rect(cx - 3, 33, cx + 4, 40, c("blue", 4))
    cv.vline(cx, 33, 40, c("yellow", 5))
    cv.hline(cx - 3, cx + 4, 36, c("yellow", 5))

    # Fortified arched gate
    arched_doorway(cv, cx, 48, h - 4, half_w=8, frame_ramp="white", door_ramp="darkwood", gold_arch=True)
    # Narrow tall barracks windows
    for wx in (22, 34, w - 34, w - 22):
        arched_window(cv, wx, 44, w=6, h=14, glow_ramp="glass", gold_mullion=False)

    # Flanking sky-knight lance racks with cobalt pennants
    for rx_base in (14, w - 32):
        # Timber rack
        cv.rect(rx_base, 66, rx_base + 18, 75, c("wood", 3))
        cv.hline(rx_base, rx_base + 18, 66, c("wood", 5))
        cv.hline(rx_base, rx_base + 18, 71, c("wood", 1))
        for lx in range(rx_base + 2, rx_base + 17, 4):
            cv.vline(lx, 46, 75, c("steel", 5))
            cv.vline(lx, 43, 47, c("yellow", 5))  # spearhead
            cv.rect(lx + 1, 47, lx + 4, 50, c("blue", 4))  # azure pennant
    return cv


def build_griffin_aviary() -> Canvas:
    """12. si-f18-bld-griffin-aviary (6x6 = 96x96): open-arched upper roost, straw perches & stable door."""
    cv = Canvas(6, 6)
    w, h = cv.w, cv.h  # 96 x 96
    cx = w // 2
    cv.rect(8, h - 4, w - 6, h - 1, c("stone", 0))

    # Lower stone & marble stable story (y: 56..92)
    marble_ashlar(cv, 10, 56, w - 10, h - 4, ramp="white", mortar_i=2, shade_i=3, body_i=5, hi_i=6)
    marble_quoins(cv, 10, 56, h - 4, side="left")
    marble_quoins(cv, w - 10, 56, h - 4, side="right")
    cv.vline(9, 56, h - 3, c("stone", 0))
    cv.vline(w - 10, 56, h - 3, c("stone", 0))

    # Upper open-arched timber & marble roost gallery (y: 28..56)
    cv.rect(8, 53, w - 8, 57, c("cedar", 3))
    cv.hline(8, w - 8, 53, c("cedar", 5))
    cv.hline(8, w - 8, 56, c("wood", 0))
    # Dark interior roost cavity
    cv.rect(12, 29, w - 12, 53, c("wood", 1))
    # 3 open flight arches with golden straw nests inside!
    for arch_cx in (24, cx, w - 24):
        # Golden straw nest mound on sill
        cv.ellipse_fill(arch_cx, 50, 7, 3.5, c("straw", 3))
        cv.ellipse_fill(arch_cx, 49, 5.5, 2.5, c("straw", 5))
        cv.px(arch_cx - 2, 48, c("white", 6))  # griffin egg peek!
        cv.px(arch_cx + 1, 48, c("cream", 6))
    # Marble pillars separating open roost arches
    for px_c in (12, 36, 60, w - 13):
        fluted_column(cv, px_c, 29, 53, half_w=2, gold_cap=True)
    # Protruding cedar landing perches jutting out from upper arches
    for pch_x in (24, cx, w - 24):
        cv.rect(pch_x - 5, 52, pch_x + 6, 55, c("cedar", 5))
        cv.hline(pch_x - 5, pch_x + 6, 55, c("wood", 1))
        cv.vline(pch_x, 54, 59, c("yellow", 3))

    # Conical/octagonal terracotta-and-gold roost roof (rooftile, y: 4..30)
    for y in range(5, 30):
        t = (y - 5) / 25.0
        hw = int(4 + t * 40)
        for x in range(cx - hw, cx + hw + 1):
            if abs(x - cx) >= hw - 1:
                cv.px(x, y, c("rooftile", 0))
            elif (y - 5) % 4 == 3:
                cv.px(x, y, c("rooftile", 2))
            elif x < cx - hw // 3:
                cv.px(x, y, c("rooftile", 5))
            elif x < cx + hw // 3:
                cv.px(x, y, c("rooftile", 4))
            else:
                cv.px(x, y, c("rooftile", 3))
    # Golden griffin finial
    cv.vline(cx, 1, 6, c("yellow", 5))
    golden_wing_crest(cv, cx, 5, span=5, gem_ramp="yellow")
    cv.hline(6, w - 6, 29, c("yellow", 4))
    cv.hline(6, w - 6, 30, c("rooftile", 0))

    # Ground arched stable double door & hay bale beside entrance
    arched_doorway(cv, cx, 64, h - 4, half_w=9, frame_ramp="white", door_ramp="wood", gold_arch=False)
    # Hay bale & water trough at left
    cv.outline_box(13, 81, 27, 91, c("straw", 4), c("straw", 1), hi=c("straw", 5))
    cv.hline(14, 26, 86, c("red", 3))  # baling twine
    cv.outline_box(w - 28, 83, w - 13, 91, c("teal", 4), c("wood", 1), hi=c("cedar", 5))
    return cv


def build_cloudberry_bakery() -> Canvas:
    """13. si-f18-bld-cloudberry-bakery (6x5 = 96x80): coral shingle roof, blue/cream awning & pastry window."""
    cv = Canvas(6, 5)
    w, h = cv.w, cv.h  # 96 x 80
    cv.rect(6, h - 4, w - 4, h - 1, c("brick", 0))

    # Warm cream & brick-quoin bakery walls (y: 34..76)
    marble_ashlar(cv, 7, 34, w - 7, h - 4, ramp="cream", mortar_i=3, shade_i=4, body_i=6, hi_i=6, warm_vein=False)
    marble_quoins(cv, 7, 34, h - 4, side="left", ramp="brick")
    marble_quoins(cv, w - 7, 34, h - 4, side="right", ramp="brick")
    cv.vline(6, 34, h - 3, c("brick", 0))
    cv.vline(w - 7, 34, h - 3, c("brick", 0))

    # Brick oven chimney on right with warm puff of cloud-steam
    cv.outline_box(w - 22, 4, w - 12, 22, c("brick", 4), c("brick", 0), hi=c("brick", 5))
    cv.rect(w - 23, 3, w - 11, 6, c("brick", 5))
    cv.ellipse_fill(w - 16, 1, 3.5, 1.8, c("coolwhite", 5))

    # Warm coral/terracotta shingle roof (aka/brick, y: 8..36)
    draw_gable_roof(cv, 3, 8, w - 3, 36, ramp="aka", gold_trim=True, pediment_fill="cream", gable_w=34)
    # Croissant / berry golden emblem on gable
    cv.ellipse_fill(w // 2, 24, 5, 4, c("yellow", 4))
    cv.ellipse_fill(w // 2, 24, 2.2, 2.2, c("pink", 3))

    # Striped sky-blue & cream awning across front
    striped_awning(cv, 10, 48, 60, 57, ramp_a="blue", ramp_b="cream", stripe_w=5)

    # Glowing pastry display window (x: 13..56, y: 57..71)
    cv.outline_box(13, 57, 56, 71, c("yellow", 5), c("wood", 1), hi=c("cream", 6))
    cv.rect(15, 59, 54, 69, c("cream", 5))
    cv.hline(15, 54, 64, c("wood", 3))  # pastry shelf
    # Golden loaves & pink cloudberry tarts on shelves
    for px_i in range(17, 52, 8):
        cv.rect(px_i, 61, px_i + 5, 64, c("orange", 4))
        cv.px(px_i + 2, 60, c("pink", 3))
        cv.rect(px_i, 66, px_i + 6, 69, c("yellow", 4))
        cv.px(px_i + 1, 65, c("cream", 6))
    # Window sill flowerbox
    cv.rect(12, 71, 57, 74, c("cedar", 3))
    for fx in range(14, 55, 5):
        cv.rect(fx, 69, fx + 3, 72, c("foliage", 4))
        cv.px(fx + 1, 69, c("pink", 4))

    # Bakery south doorway on right
    arched_doorway(cv, 72, 50, h - 4, half_w=6, frame_ramp="white", door_ramp="cedar", gold_arch=True)
    return cv


def build_aether_forge_smithy() -> Canvas:
    """14. si-f18-bld-aether-forge-smithy (7x5 = 112x80): copper/slate roof, cyan mana flue & brass gear door."""
    cv = Canvas(7, 5)
    w, h = cv.w, cv.h  # 112 x 80
    cx = w // 2
    cv.rect(6, h - 4, w - 4, h - 1, c("kuro", 0))

    # Heavy ashlar & dark slate workshop walls (y: 34..76)
    marble_ashlar(cv, 8, 34, w - 8, h - 4, ramp="stone", mortar_i=1, shade_i=3, body_i=5, hi_i=6)
    marble_quoins(cv, 8, 34, h - 4, side="left", ramp="white")
    marble_quoins(cv, w - 8, 34, h - 4, side="right", ramp="white")
    cv.vline(7, 34, h - 3, c("kuro", 0))
    cv.vline(w - 8, 34, h - 3, c("kuro", 0))

    # Copper-and-slate roof (`kawara` main slope + `orange` copper standing-seam side bay)
    sky_shingle_slope(cv, 6, 10, w - 6, 35, ramp="kawara", dark_i=1, mid_i=4, hi_i=6)
    # Copper-clad forge hood section on left
    for y in range(10, 35):
        for x in range(10, 44):
            seam = (x - 10) % 6 == 0
            if seam:
                cv.px(x, y, c("orange", 2))
            elif y < 20:
                cv.px(x, y, c("orange", 5 if (x % 6) in (1, 2) else 4))
            else:
                cv.px(x, y, c("orange", 3))
    cv.hline(6, w - 6, 9, c("kuro", 0))
    cv.hline(6, w - 6, 10, c("orange", 5))
    cv.hline(5, w - 5, 34, c("orange", 4))
    cv.hline(5, w - 5, 35, c("kuro", 0))

    # Glowing Cyan Mana Furnace Flue Chimney (left-top y: 1..28)
    cv.outline_box(18, 2, 34, 24, c("steel", 3), c("kuro", 0), hi=c("steel", 5))
    cv.rect(16, 1, 36, 5, c("orange", 4))
    cv.hline(16, 36, 1, c("orange", 5))
    # Glowing cyan aether vent slots & core
    cv.rect(21, 7, 31, 19, c("teal", 2))
    cv.rect(23, 9, 29, 17, c("teal", 4))
    cv.rect(24, 10, 28, 15, c("teal", 5))

    # Open glowing cyan mana hearth bay on left ground floor
    cv.outline_box(14, 50, 40, 73, c("steel", 1), c("kuro", 0), hi=c("orange", 4))
    cv.ellipse_fill(27, 64, 9, 6, c("teal", 3))
    cv.ellipse_fill(27, 65, 6, 4, c("teal", 5))
    cv.rect(22, 69, 33, 73, c("steel", 4))  # anvil silhouette in front of mana fire!

    # South Brass Gear Doorway (center-right)
    door_cx = 68
    # Giant toothed brass gear arch around doorway!
    for ang_i in range(13):
        ang = math.pi * (ang_i / 12.0)
        gx = door_cx + int(math.cos(ang) * 15)
        gy = 56 - int(math.sin(ang) * 15)
        cv.rect(gx - 2, gy - 2, gx + 2, gy + 2, c("yellow", 4))
        cv.px(gx - 1, gy - 1, c("yellow", 5))
    arched_doorway(cv, door_cx, 48, h - 4, half_w=9, frame_ramp="orange", door_ramp="steel", gold_arch=True)
    # Small round brass gear emblem on right wall
    cv.ellipse_fill(94, 52, 6, 6, c("yellow", 2))
    cv.ellipse_fill(94, 52, 4.5, 4.5, c("yellow", 4))
    cv.ellipse_fill(94, 52, 2, 2, c("teal", 5))
    return cv


def build_council_spire_hall() -> Canvas:
    """15. si-f18-bld-council-spire-hall (8x6 = 128x96): white pediment, golden dome, fluted pillars & steps."""
    cv = Canvas(8, 6)
    w, h = cv.w, cv.h  # 128 x 96
    cx = w // 2
    cv.rect(6, h - 4, w - 4, h - 1, c("navy", 0))

    # Classical marble main block (y: 42..92)
    marble_ashlar(cv, 8, 42, w - 8, h - 6, ramp="white", mortar_i=2, shade_i=3, body_i=5, hi_i=6)
    cv.vline(7, 42, h - 4, c("navy", 0))
    cv.vline(w - 8, 42, h - 4, c("navy", 0))

    # Flanking azure roof wings (y: 24..43)
    sky_shingle_slope(cv, 6, 25, w - 6, 42, ramp="blue", dark_i=1, mid_i=3, hi_i=5)
    cv.hline(6, w - 6, 24, c("navy", 0))
    cv.hline(5, w - 5, 41, c("yellow", 4))
    cv.hline(5, w - 5, 42, c("navy", 0))

    # Central Golden Dome & spire (y: 2..32)
    for y in range(6, 30):
        for x in range(cx - 24, cx + 25):
            dx, dy = (x - cx) / 23.0, (y - 29) / 22.0
            r2 = dx * dx + dy * dy
            if r2 <= 1.04:
                if r2 >= 0.92:
                    cv.px(x, y, c("yellow", 0))
                elif abs(dx) < 0.06 or abs(dx - 0.48) < 0.05 or abs(dx + 0.48) < 0.05:
                    cv.px(x, y, c("yellow", 5))
                else:
                    lit = -dx * 0.65 - dy * 0.75
                    tone = 5 if lit > 0.55 else (4 if lit > 0.15 else (3 if lit > -0.2 else 2))
                    cv.px(x, y, c("yellow", tone))
    cv.vline(cx, 1, 7, c("yellow", 5))
    cv.px(cx, 1, c("teal", 5))

    # Classical white triangular pediment over central portico (x: cx-34..cx+34, y: 26..44)
    for dy in range(18):
        hw = int(dy * 2.0)
        y = 26 + dy
        cv.hline(cx - hw, cx + hw + 1, y, c("white", 6 if dy < 3 else 5))
        cv.px(cx - hw - 1, y, c("navy", 0))
        cv.px(cx + hw + 1, y, c("navy", 0))
        if dy >= 4 and hw > 4:
            cv.hline(cx - hw + 3, cx + hw - 2, y, c("cream", 5))
    cv.hline(cx - 36, cx + 37, 43, c("yellow", 4))
    cv.hline(cx - 36, cx + 37, 44, c("white", 1))
    golden_wing_crest(cv, cx, 37, span=10, gem_ramp="teal")

    # 6 fluted marble columns across grand portico + recessed sanctum doorway
    cv.rect(cx - 30, 46, cx + 31, h - 8, c("white", 3))
    arched_doorway(cv, cx, 54, h - 8, half_w=8, frame_ramp="white", door_ramp="cedar", gold_arch=True)
    for col_x in (cx - 30, cx - 19, cx - 11, cx + 11, cx + 19, cx + 30):
        fluted_column(cv, col_x, 45, h - 8, half_w=2, gold_cap=True)
    # Wing windows
    arched_window(cv, 18, 52, w=8, h=18, glow_ramp="glass", gold_mullion=True)
    arched_window(cv, w - 18, 52, w=8, h=18, glow_ramp="glass", gold_mullion=True)

    # Wide 4-step grand marble staircase
    for s in range(4):
        sy = h - 8 + s
        cv.hline(cx - 34 - s * 2, cx + 35 + s * 2, sy, c("white", 6 if s % 2 == 0 else 4))
    cv.hline(cx - 42, cx + 43, h - 4, c("navy", 0))
    return cv


def build_skypirate_tavern() -> Canvas:
    """16. si-f18-bld-skypirate-tavern (7x5 = 112x80): ship-hull timber, blue slate gable, propeller & wheel."""
    cv = Canvas(7, 5)
    w, h = cv.w, cv.h  # 112 x 80
    cx = w // 2
    cv.rect(6, h - 4, w - 4, h - 1, c("wood", 0))

    # Inverted airship-hull planked timber walls (y: 34..76)
    for y in range(34, h - 4):
        plank = (y - 34) % 4
        for x in range(8, w - 8):
            if plank == 3:
                cv.px(x, y, c("wood", 1))
            elif plank == 0:
                cv.px(x, y, c("wood", 5 if 16 < x < w - 16 else 4))
            else:
                cv.px(x, y, c("wood", 4 if (x // 14 + y // 4) % 3 else 3))
    # Curved ship-rib timber knees at sides
    for bx in (8, 9, w - 10, w - 9):
        cv.vline(bx, 34, h - 4, c("darkwood", 1))
    # Stone dock foundation
    cv.rect(7, h - 8, w - 7, h - 4, c("stone", 3))
    cv.hline(7, w - 7, h - 8, c("stone", 5))
    cv.hline(7, w - 7, h - 4, c("wood", 0))

    # Blue slate gable roof shaped like upturned keel (y: 6..36)
    draw_gable_roof(cv, 4, 6, w - 4, 36, ramp="blue", gold_trim=False, pediment_fill="cedar", gable_w=38)
    # Brass 3-blade airship propeller mounted on dark iron boss at gable peak!
    px_c, py_c = cx, 23
    cv.ellipse_fill(px_c, py_c, 4.5, 4.5, c("wood", 0))
    for ang_deg in (30, 150, 270):
        rad = math.radians(ang_deg)
        for r in range(2, 12):
            bx = px_c + int(math.cos(rad) * r)
            by = py_c + int(math.sin(rad) * r * 0.85)
            cv.rect(bx - 1, by - 1, bx + 2, by + 2, c("yellow", 1))
            cv.rect(bx - 1, by - 1, bx + 1, by + 1, c("yellow", 5))
            cv.px(bx, by, c("yellow", 4))
    cv.ellipse_fill(px_c, py_c, 2.5, 2.5, c("orange", 4))
    cv.px(px_c - 1, py_c - 1, c("yellow", 5))

    # Warm lantern-lit porthole windows on either side
    for wx in (24, w - 24):
        cv.ellipse_fill(wx, 52, 7.2, 7.2, c("yellow", 2))
        cv.ellipse_fill(wx, 52, 5.8, 5.8, c("yellow", 4))
        cv.ellipse_fill(wx, 52, 4.2, 4.2, c("orange", 5))
        cv.vline(wx, 48, 57, c("wood", 1))
        cv.hline(wx - 4, wx + 5, 52, c("wood", 1))

    # Ship-wheel sign over tavern swinging doors
    cv.ellipse_fill(cx, 44, 5.5, 5.5, c("yellow", 3))
    cv.ellipse_fill(cx, 44, 3.2, 3.2, c("wood", 2))
    cv.px(cx, 37, c("yellow", 5))
    cv.px(cx - 6, 44, c("yellow", 5))
    cv.px(cx + 6, 44, c("yellow", 5))
    arched_doorway(cv, cx, 51, h - 4, half_w=7, frame_ramp="cedar", door_ramp="floorwood", gold_arch=True)

    # Ale barrels & glowing lantern outside tavern
    for br_x in (13, 22):
        cv.outline_box(br_x, 65, br_x + 8, 76, c("cedar", 4), c("wood", 0), hi=c("cedar", 5))
        cv.hline(br_x + 1, br_x + 7, 68, c("steel", 3))
        cv.hline(br_x + 1, br_x + 7, 73, c("steel", 3))
    # Hanging amber lantern right of door
    cv.rect(cx + 12, 50, cx + 16, 56, c("yellow", 5))
    cv.hline(cx + 11, cx + 17, 50, c("wood", 0))
    return cv


def build_sunstone_greenhouse() -> Canvas:
    """17. si-f18-bld-sunstone-greenhouse (6x5 = 96x80): golden brass ribs, sky-glass vault & glowing flora."""
    cv = Canvas(6, 5)
    w, h = cv.w, cv.h  # 96 x 80
    cx = w // 2
    cv.rect(6, h - 4, w - 4, h - 1, c("teal", 0))

    # Low sunstone/marble dwarf wall base (y: 62..76)
    marble_ashlar(cv, 8, 62, w - 8, h - 4, ramp="cream", mortar_i=2, shade_i=3, body_i=5, hi_i=6, warm_vein=False)
    cv.hline(7, w - 7, 61, c("yellow", 5))
    cv.hline(7, w - 7, h - 4, c("yellow", 0))

    # Glass wall conservatory bays (y: 36..61) with lush glowing flora visible inside!
    cv.rect(8, 36, w - 8, 61, c("glass", 3))
    # Lush indoor botanical foliage & glowing pink/cyan blossoms behind glass
    cv.foliage_mound(24, 53, 12, 8, ramp="foliage", seed=3)
    cv.foliage_mound(w - 24, 53, 12, 8, ramp="green", seed=11)
    cv.foliage_mound(cx, 50, 14, 9, ramp="foliage", seed=7)
    for fx, fy, col_r in [(18, 49, "pink"), (28, 54, "teal"), (cx - 5, 47, "pink"), (cx + 7, 51, "yellow"), (w - 20, 49, "pink"), (w - 29, 55, "teal")]:
        cv.rect(fx, fy, fx + 3, fy + 3, c(col_r, 5))
        cv.px(fx + 1, fy + 1, c("white", 6))

    # Specular glass sheen streaks + golden brass mullions on vertical wall
    for gx in range(12, w - 12, 14):
        for k in range(8):
            cv.px(gx + k, 39 + k, c("glass", 6))
    for mx in range(8, w - 7, 14):
        cv.vline(mx, 36, 62, c("yellow", 4))
        cv.vline(mx + 1, 36, 62, c("yellow", 2))
    cv.hline(8, w - 8, 48, c("yellow", 3))

    # Vaulted sky-glass barrel roof with arched golden brass ribs (y: 8..37)
    for y in range(8, 37):
        t = (y - 8) / 29.0
        inset = int((1.0 - math.sin(min(1.0, t * 1.3) * math.pi / 2)) * 14)
        xa, xb = 7 + inset, w - 7 - inset
        for x in range(xa, xb):
            rib = (x - 8) % 14 in (0, 1)
            if rib or x in (xa, xb - 1):
                cv.px(x, y, c("yellow", 5 if t < 0.45 else 3))
            else:
                if (x + y) % 11 in (0, 1):
                    cv.px(x, y, c("glass", 6))
                elif t < 0.38:
                    cv.px(x, y, c("glass", 5))
                else:
                    cv.px(x, y, c("teal", 4 if (x // 7 + y // 5) % 2 == 0 else 3))
        cv.px(xa - 1, y, c("yellow", 0))
        cv.px(xb, y, c("yellow", 0))
    cv.hline(20, w - 20, 7, c("yellow", 0))
    cv.hline(20, w - 20, 8, c("yellow", 5))
    cv.hline(6, w - 6, 35, c("yellow", 5))
    cv.hline(6, w - 6, 36, c("yellow", 1))

    # Brass & glass conservatory south doorway
    arched_doorway(cv, cx, 46, h - 4, half_w=7, frame_ramp="yellow", door_ramp="teal", gold_arch=True)
    return cv


def build_aether_lighthouse() -> Canvas:
    """18. si-f18-bld-aether-lighthouse (5x7 = 80x112): white-and-gold striped marble tower & cyan crystal beacon."""
    cv = Canvas(5, 7)
    w, h = cv.w, cv.h  # 80 x 112
    cx = w // 2
    cv.ellipse_fill(cx + 2, h - 5, 26, 5, c("navy", 0))

    # Octagonal stepped marble base plinth (y: 88..107)
    cv.outline_box(14, 88, w - 14, h - 5, c("white", 5), c("navy", 0), hi=c("white", 6), sh=c("white", 2))
    marble_ashlar(cv, 15, 90, w - 15, h - 6, ramp="white", mortar_i=2, shade_i=3, body_i=5, hi_i=6)

    # Tapered white-and-gold striped marble tower shaft (y: 36..89)
    for y in range(36, 89):
        t = (y - 36) / 53.0
        hw = int(14 + t * 8)  # tapers 14px -> 22px half-width
        gold_band = ((y - 36) // 11) % 3 == 1
        rmp = "yellow" if gold_band else "white"
        for x in range(cx - hw, cx + hw + 1):
            nx = (x - cx) / max(1.0, hw)
            if abs(x - cx) == hw:
                cv.px(x, y, c("navy", 0))
            elif nx < -0.45:
                cv.px(x, y, c(rmp, 5))
            elif nx < 0.18:
                cv.px(x, y, c(rmp, 6 if not gold_band else 5))
            elif nx < 0.62:
                cv.px(x, y, c(rmp, 4 if not gold_band else 3))
            else:
                cv.px(x, y, c(rmp, 2))

    # Brass observation balcony with balustrade (y: 30..37)
    cv.outline_box(cx - 20, 32, cx + 21, 37, c("yellow", 4), c("navy", 0), hi=c("yellow", 5))
    for bx in range(cx - 18, cx + 19, 4):
        cv.vline(bx, 28, 33, c("white", 6))
    cv.hline(cx - 19, cx + 20, 28, c("yellow", 5))

    # Lantern housing & Blazing Cyan Aether Crystal Beacon (y: 10..31)
    cv.outline_box(cx - 13, 12, cx + 14, 32, c("glass", 4), c("navy", 0), hi=c("glass", 6))
    # Faceted blazing cyan crystal diamond inside lantern
    for dy in range(-8, 9):
        cw = 7 - abs(dy) * 7 // 9
        for dx in range(-cw, cw + 1):
            if abs(dx) + abs(dy) <= 4:
                cv.px(cx + dx, 22 + dy, c("white", 6))
            elif dx <= 0:
                cv.px(cx + dx, 22 + dy, c("glass", 6))
            else:
                cv.px(cx + dx, 22 + dy, c("teal", 5))
    # Brass lantern struts & mini conical cupola
    for sx in (cx - 12, cx - 5, cx + 5, cx + 12):
        cv.vline(sx, 13, 31, c("yellow", 3))
    for dy in range(10):
        hw = max(1, 15 - int(dy * 1.5))
        cv.hline(cx - hw, cx + hw + 1, 12 - dy, c("blue", 4 if dy < 5 else 5))
        cv.px(cx - hw - 1, 12 - dy, c("navy", 0))
        cv.px(cx + hw + 1, 12 - dy, c("navy", 0))
    cv.vline(cx, 0, 4, c("yellow", 5))

    # Slit tower window + south arched entrance
    arched_window(cv, cx, 54, w=6, h=14, glow_ramp="teal", gold_mullion=True)
    arched_doorway(cv, cx, 84, h - 5, half_w=6, frame_ramp="white", door_ramp="cedar", gold_arch=True)
    return cv


def build_ancient_sky_shrine() -> Canvas:
    """19. si-f18-bld-ancient-sky-shrine (7x6 = 112x96): weathered marble columns, mossy lintel & levitating gold ring."""
    cv = Canvas(7, 6)
    w, h = cv.w, cv.h  # 112 x 96
    cx = w // 2
    cv.rect(8, h - 4, w - 6, h - 1, c("stone", 0))

    # Stepped ancient stone dais (y: 74..92)
    for step in range(3):
        sx0 = 8 + (2 - step) * 4
        sx1 = w - 8 - (2 - step) * 4
        sy0 = 76 + step * 5
        cv.outline_box(sx0, sy0, sx1, sy0 + 6, c("stone", 5 - step // 2), c("stone", 0), hi=c("white", 6))
    # Glowing cyan rune circle inlaid on upper sanctuary floor (3/4 top surface y: 46..76)
    cv.rect(16, 46, w - 16, 77, c("stone", 4))
    marble_ashlar(cv, 17, 47, w - 17, 76, ramp="white", mortar_i=2, shade_i=3, body_i=4, hi_i=5)
    cv.ellipse_fill(cx, 62, 18, 8, c("teal", 3))
    cv.ellipse_fill(cx, 62, 15, 6.5, c("stone", 4))
    cv.ellipse_fill(cx, 62, 8, 3.8, c("teal", 5))

    # Weathered rear sanctum wall & mossy carved lintel entablature (y: 28..48)
    cv.outline_box(12, 28, w - 12, 42, c("white", 4), c("stone", 0), hi=c("white", 6), sh=c("stone", 2))
    # Cracked stone notch + lush hanging moss clusters on lintel
    cv.rect(w - 30, 28, w - 25, 31, TRANSPARENT)
    for mx, mw, mh in [(16, 12, 6), (38, 10, 5), (68, 14, 7), (86, 9, 5)]:
        for dy in range(mh):
            for dx in range(mw - dy):
                cv.px(mx + dx, 28 + dy, c("moss", 4 if dy < 2 else (3 if dy < 4 else 2)))

    # 6 weathered fluted columns (front & rear rows)
    for col_x in (18, 35, cx + 17, w - 19):
        fluted_column(cv, col_x, 41, 77, half_w=3, gold_cap=False, weathered=True)
    # Moss creeping at column bases
    for bx in (17, w - 20):
        cv.rect(bx - 3, 73, bx + 4, 77, c("moss", 3))

    # Levitating Golden Ring Relic & Aether Core floating above shrine roof (y: 3..25)!
    rcy = 14
    for y in range(2, 27):
        for x in range(cx - 16, cx + 17):
            dist = math.hypot((x - cx) * 0.9, (y - rcy) * 1.15)
            if 8.2 <= dist <= 12.2:
                if dist <= 8.9 or dist >= 11.5:
                    cv.px(x, y, c("yellow", 1))
                elif x < cx and y < rcy + 2:
                    cv.px(x, y, c("yellow", 5))
                else:
                    cv.px(x, y, c("yellow", 3))
    # Sculpted golden wings flanking floating ring + glowing cyan prism core
    golden_wing_crest(cv, cx, rcy, span=18, gem_ramp="teal")
    cv.ellipse_fill(cx, rcy, 4.0, 4.0, c("teal", 4))
    cv.ellipse_fill(cx - 1, rcy - 1, 2.0, 2.0, c("white", 6))
    # Sanctuary south altar entrance stairs
    cv.rect(cx - 9, 76, cx + 10, h - 4, c("white", 5))
    for sy in range(77, h - 4, 3):
        cv.hline(cx - 9, cx + 10, sy, c("stone", 2))
    return cv


# ===========================================================================
# PART C — 10 Balustrades, Sky-Gates & Bridges (`type="structure"`)
# ===========================================================================


def build_marble_balustrade_h() -> Canvas:
    """20. si-f18-str-marble-balustrade-h (4x2 = 64x32): white marble rail with gold cap trim."""
    cv = Canvas(4, 2)
    w, h = cv.w, cv.h  # 64 x 32
    # Ground contact shadow
    cv.rect(0, 26, w, 29, c("coolwhite", 0))
    # Bottom plinth rail (3/4 top bevel + front face)
    cv.rect(0, 21, w, 26, c("white", 4))
    cv.hline(0, w, 20, c("coolwhite", 0))
    cv.hline(0, w, 21, c("white", 6))
    cv.hline(0, w, 25, c("coolwhite", 1))
    # Turned marble balusters every 8px + end newel posts with gold caps
    for post_x in (0, 60):
        cv.outline_box(post_x, 5, post_x + 4, 26, c("white", 5), c("coolwhite", 0), hi=c("white", 6))
        cv.rect(post_x, 4, post_x + 4, 7, c("yellow", 4))
        cv.hline(post_x, post_x + 4, 4, c("yellow", 5))
    for bx in range(7, 58, 7):
        cv.vline(bx, 11, 21, c("coolwhite", 1))
        cv.vline(bx + 1, 11, 21, c("white", 6))
        cv.vline(bx + 2, 11, 21, c("white", 4))
        cv.vline(bx + 3, 11, 21, c("coolwhite", 1))
        # Baluster belly bulge
        cv.hline(bx, bx + 4, 15, c("white", 5))
        cv.hline(bx, bx + 4, 16, c("white", 5))
        cv.px(bx + 1, 15, c("white", 6))
    # Top marble handrail with gleaming gold cap trim (y: 6..12)
    cv.hline(0, w, 6, c("yellow", 0))
    cv.hline(0, w, 7, c("yellow", 5))
    cv.hline(0, w, 8, c("yellow", 3))
    cv.hline(0, w, 9, c("white", 6))
    cv.hline(0, w, 10, c("white", 4))
    cv.hline(0, w, 11, c("coolwhite", 1))
    return cv


def build_marble_balustrade_v() -> Canvas:
    """21. si-f18-str-marble-balustrade-v (2x4 = 32x64): vertical marble edge railing with gold trim."""
    cv = Canvas(2, 4)
    w, h = cv.w, cv.h  # 32 x 64
    # Contact shadow to right of vertical railing
    cv.rect(20, 0, 23, h, c("coolwhite", 0))
    # Stone curb base (x: 9..20)
    cv.rect(9, 0, 20, h, c("white", 4))
    cv.vline(8, 0, h, c("coolwhite", 0))
    cv.vline(9, 0, h, c("white", 6))
    cv.vline(19, 0, h, c("coolwhite", 0))
    # Top continuous marble + gold handrail (3/4 top plane x: 10..18)
    for y in range(0, h):
        cv.px(10, y, c("coolwhite", 0))
        cv.px(11, y, c("yellow", 5))
        cv.px(12, y, c("yellow", 4))
        cv.px(13, y, c("white", 6))
        cv.px(14, y, c("white", 5))
        cv.px(15, y, c("white", 5))
        cv.px(16, y, c("yellow", 3))
        cv.px(17, y, c("coolwhite", 1))
    # North & south square marble newel bollards with golden finials
    for py in (2, h - 14):
        cv.outline_box(7, py, 21, py + 12, c("white", 5), c("coolwhite", 0), hi=c("white", 6), sh=c("coolwhite", 2))
        cv.rect(9, py + 2, 19, py + 6, c("yellow", 4))
        cv.hline(9, 19, py + 2, c("yellow", 5))
    return cv


def build_golden_wing_gate() -> Canvas:
    """22. si-f18-str-golden-wing-gate (6x4 = 96x64): twin marble pillars crowned with golden wings & arch."""
    cv = Canvas(6, 4)
    w, h = cv.w, cv.h  # 96 x 64
    cx = w // 2
    # Center 2 cols (x: 32..64) strictly clear/passable across lower 2.5 tiles!
    for px_c in (18, w - 19):
        # Shadow only under each outer pillar (stays within 0..31 and 65..95)
        cv.rect(px_c - 11, h - 4, px_c + 13, h - 1, c("navy", 0))
        # Stepped marble pedestal
        cv.outline_box(px_c - 11, h - 14, px_c + 12, h - 4, c("white", 5), c("navy", 0), hi=c("white", 6), sh=c("white", 2))
        # Tall fluted marble shaft
        fluted_column(cv, px_c, 18, h - 14, half_w=6, gold_cap=True)
        # Sculpted golden wings atop each pillar!
        golden_wing_crest(cv, px_c, 13, span=12, gem_ramp="teal")

    # Soaring overhead golden & marble sky-arch spanning between pillars (y: 2..22, high overhead!)
    for x in range(18, w - 18):
        nx = (x - cx) / 30.0
        arch_y = int(4 + nx * nx * 13)
        cv.vline(x, arch_y, arch_y + 6, c("white", 5))
        cv.px(x, arch_y - 1, c("navy", 0))
        cv.px(x, arch_y, c("yellow", 5))
        cv.px(x, arch_y + 1, c("yellow", 3))
        cv.px(x, arch_y + 5, c("white", 2))
        cv.px(x, arch_y + 6, c("navy", 0))
    # Central overhead keystone crest with blazing cyan crystal
    golden_wing_crest(cv, cx, 6, span=9, gem_ramp="teal")
    return cv


def build_rainbow_aether_bridge_h() -> Canvas:
    """23. si-f18-str-rainbow-aether-bridge-h (6x3 = 96x48): marble piers + cyan/gold/pink crystal deck."""
    cv = Canvas(6, 3)
    w, h = cv.w, cv.h  # 96 x 48
    cx = w // 2
    # Underside dark shadow arch
    for x in range(0, w):
        nx = (x - cx) / 48.0
        rise = int((1.0 - nx * nx) * 7)
        y_top = 14 - rise
        y_bot = 36 - rise
        # Luminous prism deck surface (y_top+4 .. y_bot-5)
        for y in range(y_top + 4, y_bot - 4):
            band = (y - (y_top + 4))
            if band < 4:
                rmp = "teal"
            elif band < 8:
                rmp = "yellow"
            else:
                rmp = "pink"
            shimmer = 5 if ((x + band * 3) % 9 in (0, 1, 2)) else 4
            cv.px(x, y, c(rmp, shimmer))
        # North handrail (marble + gold)
        cv.px(x, y_top, c("navy", 0))
        cv.px(x, y_top + 1, c("yellow", 5))
        cv.px(x, y_top + 2, c("white", 6))
        cv.px(x, y_top + 3, c("white", 3))
        # South handrail + arched stone/crystal spandrel thickness
        cv.px(x, y_bot - 4, c("yellow", 5))
        cv.px(x, y_bot - 3, c("white", 6))
        cv.px(x, y_bot - 2, c("white", 4))
        for sy in range(y_bot - 1, y_bot + 5):
            cv.px(x, sy, c("teal", 3) if sy < y_bot + 2 else c("white", 3))
        cv.px(x, y_bot + 5, c("navy", 0))

    # Marble end piers at left & right abutments
    for px0 in (0, w - 12):
        cv.outline_box(px0, 10, px0 + 12, 44, c("white", 5), c("navy", 0), hi=c("white", 6), sh=c("white", 2))
        cv.rect(px0 + 2, 8, px0 + 10, 12, c("yellow", 4))
        cv.rect(px0 + 4, 22, px0 + 8, 28, c("teal", 5))
    return cv


def build_skyplank_bridge_v() -> Canvas:
    """24. si-f18-str-skyplank-bridge-v (3x5 = 48x80): brass-chained cedar plank bridge north-south."""
    cv = Canvas(3, 5)
    w, h = cv.w, cv.h  # 48 x 80
    # Left & right stone anchor bolsters at north & south ends
    for py0 in (0, h - 10):
        cv.outline_box(6, py0, w - 6, py0 + 10, c("white", 5), c("wood", 0), hi=c("white", 6), sh=c("white", 2))

    # Continuous cedar longitudinal stringers under deck
    cv.rect(10, 0, 14, h, c("wood", 2))
    cv.rect(w - 14, 0, w - 10, h, c("wood", 2))

    # Horizontal cedar planks across x: 9..39
    for py in range(0, h, 5):
        yb = min(h, py + 4)
        tone = 5 if (py // 5) % 3 == 0 else 4
        cv.rect(9, py, w - 9, yb, c("cedar", tone))
        cv.hline(9, w - 9, py, c("cedar", min(6, tone + 1)))
        cv.hline(9, w - 9, yb - 1, c("cedar", 2))
        if py + 4 < h:
            cv.hline(9, w - 9, py + 4, c("wood", 0))  # gap between planks
        # Brass rivets at plank ends
        cv.px(11, py + 2, c("yellow", 4))
        cv.px(w - 12, py + 2, c("yellow", 4))

    # Brass chain side railings & timber posts along left (x=7) and right (x=w-9)
    for y in range(0, h):
        sag = int(abs((y % 20) - 10) * 0.15)
        for rx in (7 + sag, w - 9 - sag):
            cv.px(rx, y, c("yellow", 5 if (y % 3 == 0) else 3))
            cv.px(rx + 1, y, c("yellow", 1))
    for post_y in (2, 22, 42, 62, h - 8):
        for px0 in (6, w - 10):
            cv.outline_box(px0, post_y, px0 + 4, post_y + 7, c("cedar", 4), c("wood", 0), hi=c("yellow", 5))
    return cv


def build_cliff_retaining_wall_h() -> Canvas:
    """25. si-f18-str-cliff-retaining-wall-h (4x3 = 64x48): carved white stone ledge wall with hanging sky-vines."""
    cv = Canvas(4, 3)
    w, h = cv.w, cv.h  # 64 x 48
    # 3/4 Top stone coping ledge (y: 0..13, ~28% height)
    cv.rect(0, 0, w, 13, c("white", 5))
    for x in range(0, w, 16):
        cv.vline(x, 0, 13, c("white", 3))
        cv.hline(x + 1, min(w, x + 15), 1, c("white", 6))
    cv.hline(0, w, 11, c("white", 6))
    cv.hline(0, w, 12, c("stone", 1))

    # Carved white & weathered stone retaining wall face (y: 13..45)
    marble_ashlar(cv, 0, 13, w, 45, ramp="stone", mortar_i=1, shade_i=3, body_i=5, hi_i=6, row_h=6, block_w=16, warm_vein=False)
    # Recessed blind-arch pilasters
    for px0 in (0, 30, 60):
        pw = 4 if px0 < 60 else 4
        cv.rect(px0, 13, min(w, px0 + pw), 45, c("white", 5))
        cv.vline(px0, 13, 45, c("white", 6))
    # Bottom contact shadow
    cv.rect(0, 45, w, 48, c("stone", 0))

    # Lush hanging sky-vines cascading from top ledge
    vines = [(8, 28), (12, 22), (22, 18), (40, 32), (45, 24), (52, 19)]
    for vx, vlen in vines:
        for dy in range(vlen):
            sway = int(math.sin(dy * 0.45 + vx) * 1.5)
            col = c("foliage", 5 if dy < 6 else (4 if dy < 16 else 3))
            cv.rect(vx + sway - 1, 9 + dy, vx + sway + 2, 10 + dy, col)
            if dy % 6 == 3:
                cv.px(vx + sway - 2, 9 + dy, c("foliage", 2))
            if dy == vlen - 2:
                cv.px(vx + sway, 9 + dy, c("teal", 5))  # sky-blossom tip
    return cv


def build_mooring_gangway_h() -> Canvas:
    """26. si-f18-str-mooring-gangway-h (5x3 = 80x48): cantilevered timber-and-brass pier jutting over clouds."""
    cv = Canvas(5, 3)
    w, h = cv.w, cv.h  # 80 x 48
    # Left stone abutment anchored to island edge (x: 0..18)
    cv.outline_box(0, 8, 18, 42, c("white", 5), c("wood", 0), hi=c("white", 6), sh=c("white", 2))
    # Heavy brass & timber diagonal cantilever struts underneath (y: 28..42)
    for t in range(36):
        sx = 16 + t
        sy = 40 - int(t * 0.34)
        cv.rect(sx, sy, sx + 3, sy + 3, c("yellow", 3 if t % 4 else 5))
        cv.px(sx, sy + 3, c("wood", 0))

    # 3/4 Top planked boarding gangway deck (x: 12..76, y: 12..29)
    cv.outline_box(12, 12, 76, 30, c("wood", 4), c("wood", 0), hi=c("cedar", 5), sh=c("wood", 2))
    for px in range(15, 74, 4):
        cv.vline(px, 13, 28, c("wood", 2))
        cv.vline(px + 1, 13, 28, c("cedar", 5 if (px // 4) % 2 == 0 else 4))
    # Yellow safety boarding stripe & brass bumper nose at right tip
    cv.rect(72, 12, 78, 31, c("yellow", 4))
    cv.vline(77, 13, 30, c("yellow", 1))
    cv.vline(73, 13, 30, c("yellow", 5))
    # Mooring bollard + coiled rope on abutment & brass side rails
    cv.hline(12, 74, 9, c("yellow", 5))
    cv.hline(12, 74, 10, c("yellow", 2))
    for bx in range(14, 73, 14):
        cv.vline(bx, 9, 14, c("yellow", 4))
        cv.vline(bx, 25, 31, c("yellow", 4))
    cv.hline(12, 74, 27, c("yellow", 5))
    # Glowing cyan docking beacon at pier tip
    cv.rect(73, 5, 77, 10, c("teal", 5))
    cv.px(74, 6, c("white", 6))
    return cv


def build_wind_vane_pylon() -> Canvas:
    """27. si-f18-str-wind-vane-pylon (3x5 = 48x80): white marble & brass pylon with white cloth sail-blades."""
    cv = Canvas(3, 5)
    w, h = cv.w, cv.h  # 48 x 80
    cx = w // 2
    cv.ellipse_fill(cx + 1, h - 4, 14, 3.5, c("navy", 0))

    # Marble & brass lattice pylon tower (y: 34..76)
    cv.outline_box(cx - 11, h - 14, cx + 12, h - 4, c("white", 5), c("navy", 0), hi=c("white", 6), sh=c("white", 2))
    cv.rect(cx - 3, h - 11, cx + 4, h - 6, c("teal", 4))  # glowing mana battery gauge
    for y in range(30, h - 14):
        t = (y - 30) / max(1, (h - 44))
        hw = int(4 + t * 5)
        cv.vline(cx - hw, y, y + 1, c("navy", 0))
        cv.vline(cx + hw, y, y + 1, c("navy", 0))
        for x in range(cx - hw + 1, cx + hw):
            if (y // 8) % 2 == 0:
                cv.px(x, y, c("white", 6 if x < cx else 4))
            else:
                cv.px(x, y, c("yellow", 4 if x <= cx else 2))

    # 4 White Cloth Windmill Sail-Blades radiating from brass hub (cx, cy=24)
    cy = 24
    for sx, sy in [(1, -1), (1, 1), (-1, 1), (-1, -1)]:
        for r in range(3, 21):
            bx = cx + sx * r
            by = cy + sy * r
            # Wooden spar
            cv.px(bx, by, c("cedar", 3))
            cv.px(bx, by - 1, c("wood", 0))
            # Billowing white cloth sail perpendicular to spar
            sail_w = 5 if 6 <= r <= 18 else 2
            perp_x, perp_y = -sy, sx
            for sw in range(1, sail_w + 1):
                px_s = bx + perp_x * sw
                py_s = by + perp_y * sw
                if sw == sail_w or r in (3, 20):
                    cv.px(px_s, py_s, c("coolwhite", 2))
                else:
                    cv.px(px_s, py_s, c("white", 6 if sw <= 2 else 5))
    # Gleaming brass & aether rotor hub
    cv.ellipse_fill(cx, cy, 4.2, 4.2, c("yellow", 2))
    cv.ellipse_fill(cx, cy, 3.0, 3.0, c("yellow", 5))
    cv.ellipse_fill(cx, cy, 1.5, 1.5, c("teal", 5))
    return cv


def build_floating_step_stones() -> Canvas:
    """28. si-f18-str-floating-step-stones (4x2 = 64x32): 3 levitating rune-lit marble slabs."""
    cv = Canvas(4, 2)
    stones = [
        (12, 16, 9, 5),
        (32, 11, 10, 5.5),
        (52, 17, 9, 5),
    ]
    for cx, cy, rx, ry in stones:
        # Floating ground shadow detached 6px below slab to convey levitation!
        cv.ellipse_fill(cx + 1, cy + 10, rx * 0.65, 2.2, c("navy", 1))
        # Tapered craggy marble underside
        for dy in range(2, 7):
            sub_rx = max(2.0, rx - dy * 1.15)
            cv.ellipse_fill(cx, cy + dy, sub_rx, ry * 0.55, c("white", 2 if dy > 3 else 3))
        # Cyan aether levitation glow band around rim
        cv.ellipse_fill(cx, cy + 1, rx + 0.5, ry, c("white", 0))
        cv.ellipse_fill(cx, cy, rx - 0.5, ry - 0.8, c("white", 6))
        cv.ellipse_fill(cx, cy, rx - 2.0, ry - 1.5, c("white", 5))
        # Glowing cyan rune sigil inlaid on top face
        cv.hline(cx - 3, cx + 4, cy, c("teal", 4))
        cv.vline(cx, cy - 2, cy + 3, c("teal", 4))
        cv.px(cx, cy, c("glass", 6))
    return cv


def build_winged_colonnade_h() -> Canvas:
    """29. si-f18-str-winged-colonnade-h (5x4 = 80x64): 4 fluted marble columns supporting carved architrave."""
    cv = Canvas(5, 4)
    w, h = cv.w, cv.h  # 80 x 64
    # Stylobate marble base platform (y: 50..61)
    cv.rect(2, 58, w - 2, 62, c("navy", 0))
    cv.outline_box(2, 50, w - 2, 59, c("white", 5), c("navy", 0), hi=c("white", 6), sh=c("white", 3))
    for sx in range(18, w - 2, 20):
        cv.vline(sx, 51, 58, c("white", 3))

    # 4 fluted marble columns (x = 10, 30, 50, 70) leaving open sky spaces between!
    for col_x in (10, 30, 50, 70):
        fluted_column(cv, col_x, 18, 51, half_w=4, gold_cap=True)

    # Carved classical marble & cream architrave + frieze + top slab (y: 3..19, 3/4 top visible)
    # 3/4 Top surface of entablature (y: 3..10)
    cv.outline_box(1, 3, w - 1, 11, c("white", 6), c("navy", 0), hi=c("white", 6), sh=c("cream", 5))
    for jx in range(20, w - 4, 20):
        cv.vline(jx, 4, 10, c("white", 4))
    # Carved golden & cream frieze face (y: 10..19)
    cv.outline_box(1, 10, w - 1, 19, c("cream", 5), c("navy", 0), hi=c("yellow", 5), sh=c("white", 2))
    # Triglyphs & golden wing reliefs along frieze
    for gx in (20, 40, 60):
        golden_wing_crest(cv, gx, 14, span=6, gem_ramp="teal")
    return cv


# ===========================================================================
# Assembly, Verification & Publishing
# ===========================================================================


def main() -> None:
    items: list[dict] = [
        # --- Part A: 6 Ground Terrains (4x4, 64x64px, toroidal, dL<=20, adj<=3.2) ---
        {
            "id": "si-f18-ter-sky-meadow",
            "name": "천공섬 에메랄드 초원 바탕",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["sky-island", "terrain", "grass", "meadow", "ground"],
            "description": "산들바람에 결이 일렁이는 천공섬의 밝은 에메랄드빛 초원 잔디 지형",
            "canvas": build_ter_sky_meadow(),
        },
        {
            "id": "si-f18-ter-cloud-sea",
            "name": "운해 구름바다 심연",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "passage": "blocked",
            "tags": ["sky-island", "terrain", "cloud", "abyss", "blocked"],
            "description": "부유섬 아래로 끝없이 펼쳐진 은청색 뭉게구름 운해 심연",
            "canvas": build_ter_cloud_sea(),
        },
        {
            "id": "si-f18-ter-aether-water",
            "name": "천공 에테르 샘물 수면",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "passage": "blocked",
            "tags": ["sky-island", "terrain", "water", "aether", "blocked"],
            "description": "맑은 청록빛 마나 물결이 은은하게 빛나는 천공 에테르 샘물 수면",
            "canvas": build_ter_aether_water(),
        },
        {
            "id": "si-f18-ter-marble-plaza",
            "name": "백옥 성소 대리석 광장",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["sky-island", "terrain", "marble", "plaza", "stone"],
            "description": "따뜻한 크림빛 결이 스민 백옥 마름돌을 정교하게 맞춘 천공 성소 광장 바닥",
            "canvas": build_ter_marble_plaza(),
        },
        {
            "id": "si-f18-ter-sunstone-road",
            "name": "황금 태양석 포장도로",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["sky-island", "terrain", "road", "sunstone", "cobble"],
            "description": "햇살을 머금은 황금빛 사암 포석을 둥글게 다듬어 깐 천공 왕국 포장도로",
            "canvas": build_ter_sunstone_road(),
        },
        {
            "id": "si-f18-ter-sanctum-mosaic",
            "name": "천공 신전 청금석 타일 마루",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["sky-island", "terrain", "floor", "mosaic", "indoor"],
            "description": "청금석과 하늘빛 석재 마름모 문양을 상감한 천공 신전 실내 타일 마루",
            "canvas": build_ter_sanctum_mosaic(),
        },
        # --- Part B: 13 Sky-Kingdom Buildings ---
        {
            "id": "si-f18-bld-skyship-dockhouse",
            "name": "비공정 중앙 계류 터미널",
            "type": "building",
            "w": 9,
            "h": 6,
            "tags": ["sky-island", "building", "airship", "terminal", "dock"],
            "description": "코발트 아치 격납고 지붕과 황동 풍향 시계탑, 쌍아치 정문을 갖춘 비공정 중앙 계류 터미널",
            "canvas": build_skyship_dockhouse(),
        },
        {
            "id": "si-f18-bld-wind-crystal-cathedral",
            "name": "바람의 수정 대성당",
            "type": "building",
            "w": 8,
            "h": 7,
            "tags": ["sky-island", "building", "cathedral", "temple", "crystal"],
            "description": "황금 테두리 청색 첨탑과 장미 스테인드글라스, 백옥 열주 현관이 솟은 바람의 수정 대성당",
            "canvas": build_wind_crystal_cathedral(),
        },
        {
            "id": "si-f18-bld-celestial-observatory",
            "name": "천문 별자리 관측 돔",
            "type": "building",
            "w": 7,
            "h": 6,
            "tags": ["sky-island", "building", "observatory", "dome", "astronomy"],
            "description": "사파이어 슬릿 돔 밖으로 거대한 황동 천체망원경이 뻗어 나온 백옥 원통 천문 관측소",
            "canvas": build_celestial_observatory(),
        },
        {
            "id": "si-f18-bld-cloud-weaver-atelier",
            "name": "구름실 방직 의상 공방",
            "type": "building",
            "w": 6,
            "h": 5,
            "tags": ["sky-island", "building", "atelier", "tailor", "shop"],
            "description": "파스텔 하늘색 기와 지붕과 비단 차양, 폭신한 구름실 타래 바구니가 놓인 방직 의상 공방",
            "canvas": build_cloud_weaver_atelier(),
        },
        {
            "id": "si-f18-bld-skyknight-barracks",
            "name": "천공 기사단 병영관",
            "type": "building",
            "w": 7,
            "h": 5,
            "tags": ["sky-island", "building", "barracks", "military", "knight"],
            "description": "총안 백옥 성벽과 감청색 슬레이트 지붕, 황금 날개 방패 문장과 창 거치대를 갖춘 기사단 병영관",
            "canvas": build_skyknight_barracks(),
        },
        {
            "id": "si-f18-bld-griffin-aviary",
            "name": "그리폰 조련 둥지탑",
            "type": "building",
            "w": 6,
            "h": 6,
            "tags": ["sky-island", "building", "aviary", "griffin", "tower"],
            "description": "상층 개방형 아치 둥지와 밀짚 횃대, 하층 마구간 아치문을 갖춘 그리폰 조련 둥지탑",
            "canvas": build_griffin_aviary(),
        },
        {
            "id": "si-f18-bld-cloudberry-bakery",
            "name": "구름열매 베이커리 카페",
            "type": "building",
            "w": 6,
            "h": 5,
            "tags": ["sky-island", "building", "bakery", "cafe", "shop"],
            "description": "따뜻한 산호빛 기와 지붕과 하늘색·크림 줄무늬 차양, 구운 빵과 타르트가 진열된 베이커리 카페",
            "canvas": build_cloudberry_bakery(),
        },
        {
            "id": "si-f18-bld-aether-forge-smithy",
            "name": "에테르 수정 기관 공방",
            "type": "building",
            "w": 7,
            "h": 5,
            "tags": ["sky-island", "building", "smithy", "forge", "aether"],
            "description": "적동·슬레이트 지붕 위로 청록 마나 용광로 굴뚝이 빛나고 황동 톱니바퀴 문이 달린 기관 공방",
            "canvas": build_aether_forge_smithy(),
        },
        {
            "id": "si-f18-bld-council-spire-hall",
            "name": "천공 원로원 의사당",
            "type": "building",
            "w": 8,
            "h": 6,
            "tags": ["sky-island", "building", "council", "hall", "civic"],
            "description": "고전 백옥 삼각 박공과 황금 돔, 주름 기둥 열주와 넓은 대리석 계단을 갖춘 원로원 의사당",
            "canvas": build_council_spire_hall(),
        },
        {
            "id": "si-f18-bld-skypirate-tavern",
            "name": "비공정 선원 주점 순풍정",
            "type": "building",
            "w": 7,
            "h": 5,
            "tags": ["sky-island", "building", "tavern", "inn", "airship"],
            "description": "선체 목재 외벽과 청색 박공에 황동 프로펠러와 조타륜 간판을 내건 비공정 선원 주점",
            "canvas": build_skypirate_tavern(),
        },
        {
            "id": "si-f18-bld-sunstone-greenhouse",
            "name": "태양석 부유 식물 온실",
            "type": "building",
            "w": 6,
            "h": 5,
            "tags": ["sky-island", "building", "greenhouse", "glass", "flora"],
            "description": "황금 황동 갈빗대 아치 유리 지붕 너머로 발광 천공 화초가 무성히 자라는 식물 온실",
            "canvas": build_sunstone_greenhouse(),
        },
        {
            "id": "si-f18-bld-aether-lighthouse",
            "name": "항로 유도 에테르 등대",
            "type": "building",
            "w": 5,
            "h": 7,
            "tags": ["sky-island", "building", "lighthouse", "beacon", "tower"],
            "description": "백옥과 황금 줄무늬 원뿔 탑 꼭대기에서 청록 에테르 수정 등불이 항로를 비추는 천공 등대",
            "canvas": build_aether_lighthouse(),
        },
        {
            "id": "si-f18-bld-ancient-sky-shrine",
            "name": "고대 익인족 유적 신전",
            "type": "building",
            "w": 7,
            "h": 6,
            "tags": ["sky-island", "building", "shrine", "ruins", "ancient"],
            "description": "이끼 낀 석조 상인방과 풍화된 대리석 기둥 위로 황금 고리 성물이 공중 부유하는 고대 신전",
            "canvas": build_ancient_sky_shrine(),
        },
        # --- Part C: 10 Balustrades, Sky-Gates & Bridges ---
        {
            "id": "si-f18-str-marble-balustrade-h",
            "name": "천공 백옥 난간 가로",
            "type": "structure",
            "w": 4,
            "h": 2,
            "tags": ["sky-island", "structure", "balustrade", "fence", "horizontal"],
            "description": "황금 상단 몰딩과 깎은 동자주 기둥이 연속되는 부유섬 가장자리 백옥 가로 난간",
            "canvas": build_marble_balustrade_h(),
        },
        {
            "id": "si-f18-str-marble-balustrade-v",
            "name": "천공 백옥 난간 세로",
            "type": "structure",
            "w": 2,
            "h": 4,
            "tags": ["sky-island", "structure", "balustrade", "fence", "vertical"],
            "description": "남북 절벽 가장자리를 따라 이어지는 황금 장식 백옥 세로 난간",
            "canvas": build_marble_balustrade_v(),
        },
        {
            "id": "si-f18-str-golden-wing-gate",
            "name": "황금 날개 천공 성문",
            "type": "structure",
            "w": 6,
            "h": 4,
            "tags": ["sky-island", "structure", "gate", "arch", "wing"],
            "description": "황금 날개 조각상과 청록 보석을 인 쌍둥이 백옥 기둥 사이로 중앙 2칸 통로가 열린 천공 성문",
            "canvas": build_golden_wing_gate(),
        },
        {
            "id": "si-f18-str-rainbow-aether-bridge-h",
            "name": "에테르 프리즘 아치교 가로",
            "type": "structure",
            "w": 6,
            "h": 3,
            "tags": ["sky-island", "structure", "bridge", "aether", "horizontal"],
            "description": "백옥 교각 사이를 청록·황금·분홍 프리즘 결정 상판으로 이은 에테르 아치 다리",
            "canvas": build_rainbow_aether_bridge_h(),
        },
        {
            "id": "si-f18-str-skyplank-bridge-v",
            "name": "부유섬 구름 나무다리 세로",
            "type": "structure",
            "w": 3,
            "h": 5,
            "tags": ["sky-island", "structure", "bridge", "wood", "vertical"],
            "description": "황동 사슬 난간과 삼나무 널빤지로 부유섬 남북 협곡을 잇는 구름 나무다리",
            "canvas": build_skyplank_bridge_v(),
        },
        {
            "id": "si-f18-str-cliff-retaining-wall-h",
            "name": "부유섬 석조 옹벽 가로",
            "type": "structure",
            "w": 4,
            "h": 3,
            "tags": ["sky-island", "structure", "wall", "cliff", "retaining"],
            "description": "하늘 덩굴이 드리워진 백옥·화강석 마름돌 단차 석조 옹벽",
            "canvas": build_cliff_retaining_wall_h(),
        },
        {
            "id": "si-f18-str-mooring-gangway-h",
            "name": "비공정 접안 탑승교",
            "type": "structure",
            "w": 5,
            "h": 3,
            "tags": ["sky-island", "structure", "pier", "gangway", "airship"],
            "description": "운해 위로 돌출된 목재 상판과 황동 지지대, 유도 등불을 갖춘 비공정 접안 탑승교",
            "canvas": build_mooring_gangway_h(),
        },
        {
            "id": "si-f18-str-wind-vane-pylon",
            "name": "풍력 에테르 회전 탑",
            "type": "structure",
            "w": 3,
            "h": 5,
            "tags": ["sky-island", "structure", "windmill", "pylon", "aether"],
            "description": "백옥·황동 격자 철탑 위에서 흰 돛천 날개가 바람을 받아 에테르를 모으는 풍력 회전 탑",
            "canvas": build_wind_vane_pylon(),
        },
        {
            "id": "si-f18-str-floating-step-stones",
            "name": "공중 부유 징검돌 묶음",
            "type": "structure",
            "w": 4,
            "h": 2,
            "tags": ["sky-island", "structure", "stepping-stones", "floating", "rune"],
            "description": "청록 룬 문양이 새겨진 세 장의 백옥 판석이 허공에 떠 있는 부유 징검돌 묶음",
            "canvas": build_floating_step_stones(),
        },
        {
            "id": "si-f18-str-winged-colonnade-h",
            "name": "고대 백옥 열주 회랑",
            "type": "structure",
            "w": 5,
            "h": 4,
            "tags": ["sky-island", "structure", "colonnade", "pillars", "marble"],
            "description": "황금 날개 부조가 새겨진 상인방을 네 개의 주름 백옥 기둥이 받치는 고대 열주 회랑",
            "canvas": build_winged_colonnade_h(),
        },
    ]

    verify_and_publish("a18", "sky-island", items)


if __name__ == "__main__":
    main()
