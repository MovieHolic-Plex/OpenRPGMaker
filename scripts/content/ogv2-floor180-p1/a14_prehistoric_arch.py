#!/usr/bin/env python3
"""Worker A14 — Prehistoric Terrains & Stone-Age Architecture (21 pieces).

Authors 21 authentic 16px-grid 3/4 top-down Prehistoric / Stone-Age / Dino-Tribal
ground terrains, buildings, and defensive/bridge structures strictly locked to
`fable-city.json` (0 palette violations, binary alpha, 0 #000000):
  - Part A: 6 toroidal seamless 4x4 (64x64) low-contrast ground terrains
            (`--max-oklab-dl 20.0 --max-adj-dl 3.2`)
  - Part B: 9 Stone-Age / Tribal 3/4 buildings (roof + facade + south doorway)
  - Part C: 6 Tribal palisades, mammoth-rib gate, megalith wall, vine bridge & barricade
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _pal import TRANSPARENT, Canvas, c, verify_and_publish  # noqa: E402


# ---------------------------------------------------------------------------
# Deterministic Hash & Prehistoric Pixel-Art Drawing Primitives
# ---------------------------------------------------------------------------

def h2(x: int, y: int, seed: int = 17) -> int:
    """Deterministic 0..99 integer hash (toroidal-safe when x, y passed modulo N)."""
    v = (x * 374761393 + y * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((v ^ (v >> 16)) & 0x7FFFFFFF) % 100


def wrap_px(cv: Canvas, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    """Plot pixel wrapped toroidally onto `cv.w x cv.h`."""
    cv.px_access[x % cv.w, y % cv.h] = col


def draw_thick_curve(
    cv: Canvas,
    pts: list[tuple[float, float]],
    r0: float,
    r1: float,
    ramp: str = "cream",
    dark_i: int = 1,
    mid_i: int = 4,
    hi_i: int = 6,
    steps: int = 48,
) -> None:
    """Quadratic/cubic polyline/Bezier curve with 3D cylindrical top-left lit ivory/bone shading."""
    n = len(pts)
    if n < 2:
        return

    def eval_pt(t: float) -> tuple[float, float]:
        if n == 2:
            return (
                pts[0][0] + (pts[1][0] - pts[0][0]) * t,
                pts[0][1] + (pts[1][1] - pts[0][1]) * t,
            )
        if n == 3:
            u = 1.0 - t
            return (
                u * u * pts[0][0] + 2 * u * t * pts[1][0] + t * t * pts[2][0],
                u * u * pts[0][1] + 2 * u * t * pts[1][1] + t * t * pts[2][1],
            )
        u = 1.0 - t
        return (
            u * u * u * pts[0][0]
            + 3 * u * u * t * pts[1][0]
            + 3 * u * t * t * pts[2][0]
            + t * t * t * pts[3][0],
            u * u * u * pts[0][1]
            + 3 * u * u * t * pts[1][1]
            + 3 * u * t * t * pts[2][1]
            + t * t * t * pts[3][1],
        )

    # Pass 1: outer dark contour
    samples = []
    for s in range(steps + 1):
        t = s / max(1, steps)
        cx, cy = eval_pt(t)
        rad = r0 + (r1 - r0) * t
        samples.append((cx, cy, rad, t))
        ir = max(1, int(math.ceil(rad + 1)))
        for dy in range(-ir, ir + 1):
            for dx in range(-ir, ir + 1):
                if dx * dx + dy * dy <= (rad + 0.75) ** 2:
                    cv.px(int(round(cx)) + dx, int(round(cy)) + dy, c(ramp, dark_i))

    # Pass 2: mid ivory body + top-left highlight ridge
    for cx, cy, rad, t in samples:
        if rad < 0.45:
            cv.px(int(round(cx)), int(round(cy)), c(ramp, hi_i))
            continue
        ir = max(1, int(math.ceil(rad)))
        for dy in range(-ir, ir + 1):
            for dx in range(-ir, ir + 1):
                d2 = dx * dx + dy * dy
                if d2 <= rad * rad:
                    if dx + dy < -0.25 * rad:
                        ci = hi_i
                    elif dx + dy > 0.55 * rad:
                        ci = max(dark_i + 1, mid_i - 1)
                    else:
                        ci = mid_i if t < 0.75 else min(hi_i, mid_i + 1)
                    cv.px(int(round(cx)) + dx, int(round(cy)) + dy, c(ramp, ci))


def draw_horned_skull(
    cv: Canvas,
    cx: int,
    cy: int,
    scale: int = 1,
    horn_span: int = 9,
    war_paint: bool = True,
    spirit_eyes: bool = False,
) -> None:
    """Draw a prehistoric mammoth/carnosaur/ceratopsian skull crest at `(cx, cy)`."""
    rx = 5 * scale + 2
    ry = 4 * scale + 2
    # Curved side horns/tusks jutting outward and upward
    draw_thick_curve(
        cv,
        [(cx - rx + 2, cy + 1), (cx - rx - horn_span // 2, cy - 1), (cx - rx - horn_span, cy - 5 * scale - 1)],
        r0=1.8 * scale,
        r1=0.6,
        ramp="cream",
        dark_i=0,
        mid_i=4,
        hi_i=6,
        steps=20,
    )
    draw_thick_curve(
        cv,
        [(cx + rx - 2, cy + 1), (cx + rx + horn_span // 2, cy - 1), (cx + rx + horn_span, cy - 5 * scale - 1)],
        r0=1.8 * scale,
        r1=0.6,
        ramp="cream",
        dark_i=0,
        mid_i=4,
        hi_i=6,
        steps=20,
    )
    # Cranium outline & dome
    cv.ellipse_fill(cx, cy, rx + 1, ry + 1, c("cream", 0))
    cv.ellipse_fill(cx, cy, rx, ry, c("cream", 4))
    cv.ellipse_fill(cx - 1, cy - 1, max(2, rx - 2), max(2, ry - 2), c("cream", 5))
    cv.hline(cx - rx + 3, cx + rx - 2, cy - ry + 1, c("cream", 6))
    # Snout / nasal bridge tapering south
    sn_w = max(3, rx - 2)
    sn_h = 3 * scale + 3
    for dy in range(sn_h):
        w_cur = max(2, sn_w - dy // 2)
        cv.hline(cx - w_cur - 1, cx + w_cur + 2, cy + dy + 1, c("cream", 0))
        cv.hline(cx - w_cur, cx + w_cur + 1, cy + dy + 1, c("cream", 4 if dy < sn_h - 2 else 3))
    cv.vline(cx, cy - 1, cy + sn_h - 1, c("cream", 5))
    # Jagged teeth along jaw bottom
    for tx in range(cx - sn_w + 1, cx + sn_w, 2):
        cv.px(tx, cy + sn_h + 1, c("cream", 6))
        cv.px(tx, cy + sn_h + 2, c("cream", 2))
    # Eye sockets & nasal cavity
    eye_col = c("teal", 4) if spirit_eyes else c("ink", 0)
    cv.rect(cx - rx + 2, cy, cx - rx + 4 + scale, cy + 2 + scale, c("ink", 0))
    cv.rect(cx + rx - 3 - scale, cy, cx + rx - 1, cy + 2 + scale, c("ink", 0))
    if spirit_eyes:
        cv.px(cx - rx + 3, cy + 1, eye_col)
        cv.px(cx + rx - 3, cy + 1, eye_col)
        cv.px(cx - rx + 2, cy, c("teal", 5))
        cv.px(cx + rx - 2, cy, c("teal", 5))
    cv.rect(cx - 1, cy + sn_h - 2, cx + 2, cy + sn_h, c("ink", 0))
    # Red ochre war paint chevrons on forehead
    if war_paint:
        cv.hline(cx - 3, cx + 4, cy - 2, c("red", 3))
        cv.px(cx, cy - 1, c("red", 4))
        cv.px(cx - 2, cy - 3, c("red", 2))
        cv.px(cx + 2, cy - 3, c("red", 2))


def draw_ochre_spiral(cv: Canvas, cx: int, cy: int, rad: int = 5, ramp: str = "red") -> None:
    """Paint a crisp tribal red-ochre spiral + cream dots on stretched hide or stone."""
    for a_deg in range(0, 560, 12):
        ang = math.radians(a_deg)
        r = (a_deg / 560.0) * rad
        px = int(round(cx + math.cos(ang) * r))
        py = int(round(cy + math.sin(ang) * r * 0.85))
        cv.px(px, py, c(ramp, 3 if a_deg > 180 else 4))
    cv.px(cx, cy, c("cream", 5))
    for dx, dy in ((-rad - 1, 0), (rad + 1, 0), (0, -rad), (0, rad)):
        cv.px(cx + dx, cy + dy, c("cream", 4))


def draw_log_post_v(
    cv: Canvas,
    x0: int,
    y0: int,
    y1: int,
    w: int = 6,
    ramp: str = "wood",
    pointed_top: bool = False,
    seed: int = 11,
) -> None:
    """Vertical bark log post with 3D cylindrical lighting, optional sharpened sapwood cone, and bark knots."""
    tip_h = (w + 1) if pointed_top else 2
    body_y0 = y0 + tip_h
    # Cylindrical vertical trunk
    for y in range(body_y0, y1):
        for dx in range(w):
            x = x0 + dx
            if dx == 0 or dx == w - 1:
                col = c("darkwood", 0)
            elif dx == 1:
                col = c(ramp, 5 if h2(x, y // 3, seed) < 40 else 4)
            elif dx == 2 and w >= 5:
                col = c(ramp, 4 if h2(x, y // 4, seed + 3) < 65 else 3)
            elif dx == w - 2:
                col = c(ramp, 1)
            else:
                col = c(ramp, 3 if h2(x, y // 3, seed + 7) < 60 else 2)
            cv.px(x, y, col)
    cv.hline(x0, x0 + w, y1 - 1, c("darkwood", 0))

    if pointed_top:
        # Sharpened conical sapwood stake tip in 3/4 view
        mid = x0 + (w - 1) / 2.0
        for ty in range(tip_h + 1):
            frac = ty / max(1.0, float(tip_h))
            hw = max(0.6, (w / 2.0) * frac)
            lx = int(round(mid - hw))
            rx = int(round(mid + hw))
            for x in range(lx, rx + 1):
                if x == lx or x == rx:
                    cv.px(x, y0 + ty, c("wood", 1))
                elif x < mid:
                    cv.px(x, y0 + ty, c("cream", 5 if ty < 3 else 4))
                else:
                    cv.px(x, y0 + ty, c("cedar", 4 if ty < 3 else 3))
    else:
        # Flat cut end-grain disc at top of log post
        cv.hline(x0 + 1, x0 + w - 1, y0, c("darkwood", 1))
        cv.hline(x0 + 1, x0 + w - 1, y0 + 1, c("cream", 4))
        if w >= 4:
            cv.hline(x0 + 2, x0 + w - 2, y0 + 1, c("cream", 5))
        cv.hline(x0 + 1, x0 + w - 1, y0 + 2, c("wood", 2))


def draw_vine_lashing(cv: Canvas, x0: int, y0: int, w: int, h: int = 4, ramp: str = "foliage") -> None:
    """Crisp X-crossed green jungle vine / sinew lashing band across timber."""
    cv.rect(x0, y0, x0 + w, y0 + h, c(ramp, 1))
    for dx in range(w):
        cv.px(x0 + dx, y0 + (dx % max(2, h - 1)), c(ramp, 4 if dx < w // 2 else 3))
        cv.px(x0 + dx, y0 + h - 1 - (dx % max(2, h - 1)), c(ramp, 3))
    if w >= 4:
        cv.px(x0 + 1, y0 + 1, c(ramp, 5))


def draw_conical_thatch_roof(
    cv: Canvas,
    cx: int,
    y_top: int,
    y_eave: int,
    rx_eave: int,
    ramp: str = "straw",
    accent_ramp: str | None = None,
    tiers: int = 3,
    seed: int = 31,
) -> None:
    """3/4 conical/domed shaggy thatch roof with layered overlapping reed tiers & fringed eaves."""
    total_h = max(8, y_eave - y_top)
    for tier in range(tiers - 1, -1, -1):
        # Draw from bottom tier up so upper tiers cast crisp shadow onto lower tiers
        t0 = tier / tiers
        t1 = (tier + 1) / tiers
        ya = y_top + int(total_h * (t0 * 0.82))
        yb = y_top + int(total_h * t1)
        for y in range(ya, yb + 2):
            prog = max(0.0, min(1.0, (y - y_top) / float(total_h)))
            # Dome-cone profile: wider shoulders for clear 3/4 roof mass
            rx = max(3, int(round(rx_eave * (prog ** 0.68))))
            for dx in range(-rx, rx + 1):
                x = cx + dx
                nx = dx / max(1.0, float(rx))
                reed = h2(x + tier * 7, y // 2, seed)
                # Shaggy serrated drip fringe at bottom of each tier
                fringe_drop = (reed % 3) if abs(dx) < rx - 1 else 0
                if y > yb + fringe_drop - 1:
                    continue
                if abs(dx) == rx or y == ya:
                    col = c(ramp, 0)
                elif y >= yb - 1 + fringe_drop:
                    col = c(ramp, 0 if dx > 0 else 1)
                else:
                    # Top-left directional lighting + radial reed bundle streaks
                    angle_slot = int((math.atan2(max(1, y - y_top), dx) + 3.15) * 9.0)
                    use_acc = accent_ramp and ((angle_slot + tier) % 4 == 0) and reed < 55
                    r_use = accent_ramp if use_acc else ramp
                    if nx < -0.32 and prog < 0.72:
                        ci = 5 if (angle_slot % 2 == 0 and reed < 65) else 4
                    elif nx < 0.18:
                        ci = 4 if (angle_slot % 2 == 0 and reed < 55) else 3
                    elif nx < 0.58:
                        ci = 3 if reed < 45 else 2
                    else:
                        ci = 2 if reed < 35 else 1
                    col = c(r_use, ci)
                cv.px(x, y, col)
            # Dark tier overlap shadow on lower tier right below `yb`
            if tier < tiers - 1 and y == yb + 1:
                for dx in range(-rx + 2, rx - 1):
                    if cv.get(cx + dx, y + 1)[3] == 255:
                        cv.px(cx + dx, y + 1, c(ramp, 1))


# ---------------------------------------------------------------------------
# PART A — 6 Toroidal Seamless 4x4 (64x64) Ground Terrains
# (`--max-oklab-dl 20.0 --max-adj-dl 3.2`, 100% opaque)
# ---------------------------------------------------------------------------

def build_ter_savanna_earth() -> Canvas:
    """1. ph-f18-ter-savanna-earth (4x4): warm primeval packed savanna earth (`earth` 1..4)."""
    cv = Canvas(4, 4, c("earth", 2))
    # Sun-baked interlocking savanna clay plates (8px courses, toroidal modulo 64)
    plate_splits = [
        (0, 14, 29, 46),
        (7, 22, 38, 53),
        (3, 18, 34, 50),
        (11, 26, 42, 58),
        (2, 16, 31, 48),
        (9, 24, 40, 56),
        (5, 20, 36, 51),
        (12, 28, 44, 60),
    ]
    for y in range(64):
        row = y // 8
        ly = y % 8
        wob = 1 if ((x_seed := h2(y // 4, row, 13)) > 65) else 0
        _ = wob
        splits = plate_splits[row]
        for x in range(64):
            # Gently undulate horizontal seam by 0..1px toroidally
            wy = (ly + (1 if ((x // 6 + row) % 3 == 0) else 0)) % 8
            in_v_seam = any((x - s) % 64 == 0 for s in splits)
            after_v = any((x - s - 1) % 64 == 0 for s in splits)
            n = h2((x // 2) % 32, (y // 2) % 32, 101)
            if wy == 7 or in_v_seam:
                # Soft 1-step clay crack cushioned by earth[2]
                col = c("earth", 1 if n < 45 else 2)
            elif wy == 0 and not after_v and n < 58:
                col = c("earth", 3)
            else:
                col = c("earth", 3 if n < 48 else 2)
            cv.px(x, y, col)

    # Scatter small sun-baked savanna grit pebbles (2x2 earth[4] cushioned by earth[3])
    pebbles = [
        (6, 5), (23, 11), (41, 4), (55, 14),
        (12, 21), (33, 27), (51, 22), (60, 30),
        (4, 37), (19, 44), (38, 36), (48, 45),
        (15, 53), (29, 59), (44, 52), (58, 61),
    ]
    for px0, py0 in pebbles:
        for dy in range(-1, 3):
            for dx in range(-1, 3):
                wrap_px(cv, px0 + dx, py0 + dy, c("earth", 3))
        wrap_px(cv, px0, py0, c("earth", 4))
        wrap_px(cv, px0 + 1, py0, c("earth", 4))
        wrap_px(cv, px0 + 1, py0 + 2, c("earth", 2))
    return cv


def build_ter_tar_swamp() -> Canvas:
    """2. ph-f18-ter-tar-swamp (4x4, blocked): murky primeval bog & tar pits (`asphalt` 0..2 + `midori` 1 + `tarmac` 2)."""
    cv = Canvas(4, 4, c("asphalt", 1))
    # Smooth toroidal viscous tar swirls + murky green bog-scum currents
    for y in range(64):
        ay = 2.0 * math.pi * y / 64.0
        for x in range(64):
            ax = 2.0 * math.pi * x / 64.0
            swirl = (
                0.58 * math.sin(3.0 * ay + 1.2 * math.sin(2.0 * ax + 0.4))
                + 0.34 * math.cos(2.0 * ay - ax)
                + 0.18 * math.sin(4.0 * ay + 2.0 * ax)
            )
            scum = math.sin(2.0 * ax - 2.0 * ay + 1.1) + 0.5 * math.cos(ax + 3.0 * ay)
            if scum > 0.92:
                col = c("midori", 1)
            elif swirl > 0.46:
                col = c("asphalt", 2)
            elif swirl < -0.48:
                col = c("asphalt", 0)
            else:
                col = c("asphalt", 1)
            cv.px(x, y, col)

    # Toroidal glossy tar-gas bubbles (elliptical 3/4 blisters on surface)
    bubbles = [
        (10, 9, 4, 2),
        (34, 6, 3, 2),
        (54, 15, 5, 3),
        (20, 26, 5, 3),
        (45, 30, 3, 2),
        (8, 44, 4, 2),
        (31, 48, 5, 3),
        (56, 53, 4, 2),
        (16, 60, 3, 2),
    ]
    for bx, by, rx, ry in bubbles:
        for dy in range(-ry - 1, ry + 2):
            for dx in range(-rx - 1, rx + 2):
                d = (dx / max(1.0, float(rx))) ** 2 + (dy / max(1.0, float(ry))) ** 2
                if d <= 0.45:
                    wrap_px(cv, bx + dx, by + dy, c("asphalt", 0))
                elif d <= 1.05:
                    if dy <= 0 and dx <= 0:
                        wrap_px(cv, bx + dx, by + dy, c("tarmac", 2))
                    else:
                        wrap_px(cv, bx + dx, by + dy, c("asphalt", 2))
                elif d <= 1.45:
                    wrap_px(cv, bx + dx, by + dy, c("asphalt", 1))
    return cv


def build_ter_jungle_fern_turf() -> Canvas:
    """3. ph-f18-ter-jungle-fern-turf (4x4): lush primeval jungle turf & fern rosettes (`lawn` 1..4 + `moss` 3)."""
    cv = Canvas(4, 4, c("lawn", 2))
    # 2..4px clustered turf weave (zero 1px sand-grain noise)
    for gy in range(32):
        for gx in range(32):
            n = h2(gx, gy, 307)
            if n < 38:
                base = c("lawn", 3)
            elif n < 82:
                base = c("lawn", 2)
            elif n < 92:
                base = c("moss", 3)
            else:
                base = c("lawn", 1)
            for dy in range(2):
                for dx in range(2):
                    wrap_px(cv, gx * 2 + dx + (gy % 2), gy * 2 + dy, base)

    # Stamp 10 toroidal primeval fern-frond rosettes across 64x64
    ferns = [
        (8, 8), (28, 6), (50, 11),
        (18, 22), (40, 24), (60, 27),
        (7, 39), (29, 42), (51, 44),
        (20, 56), (44, 58),
    ]
    frond_dirs = [(-1.0, -0.7), (1.0, -0.7), (-1.1, 0.35), (1.1, 0.35), (0.0, -1.0)]
    for fx, fy in ferns:
        # Cushioned root shadow center
        for dy in range(-1, 2):
            for dx in range(-1, 2):
                wrap_px(cv, fx + dx, fy + dy, c("lawn", 1))
        for vx, vy in frond_dirs:
            lit = vy < 0 and vx <= 0.5
            for step in range(1, 6):
                px = int(round(fx + vx * step))
                py = int(round(fy + vy * step))
                col = c("lawn", 4 if (lit and step <= 4) else 3)
                wrap_px(cv, px, py, col)
                # Pinnae side leaflets
                if step in (2, 4):
                    wrap_px(cv, px - int(round(vy)), py + int(round(vx)), c("moss", 3) if lit else c("lawn", 3))
                    wrap_px(cv, px + int(round(vy)), py - int(round(vx)), c("lawn", 3))
        wrap_px(cv, fx, fy, c("moss", 3))
    return cv


def build_ter_trampled_trail() -> Canvas:
    """4. ph-f18-ter-trampled-trail (4x4): packed sand-clay trail stamped with dino footprints (`earth` 2..5 + `cedar` 3..4)."""
    cv = Canvas(4, 4, c("earth", 4))
    # Smooth packed sand-clay bands (`earth` 3,4 + `cedar` 4)
    for y in range(64):
        ay = 2.0 * math.pi * y / 64.0
        for x in range(64):
            ax = 2.0 * math.pi * x / 64.0
            grain = math.sin(2.0 * ay + 0.6 * math.sin(ax)) + 0.5 * math.cos(3.0 * ax - ay)
            n = h2((x // 2) % 32, (y // 2) % 32, 419)
            if grain > 0.55:
                col = c("cedar", 4) if n < 55 else c("earth", 4)
            elif grain < -0.58:
                col = c("earth", 3)
            else:
                col = c("earth", 4 if n < 62 else 3)
            cv.px(x, y, col)

    # Stamp toroidal 3-toed theropod dinosaur tracks marching diagonally/across the trail
    tracks = [
        (11, 10, 1),
        (26, 20, -1),
        (43, 12, 1),
        (57, 26, -1),
        (14, 38, -1),
        (33, 44, 1),
        (50, 40, 1),
        (22, 56, 1),
        (46, 58, -1),
    ]
    for tx, ty, flip in tracks:
        # Pushed-clay sunlit outer rim (earth[5])
        for dy in range(-4, 6):
            for dx in range(-5, 6):
                if 14 <= dx * dx + dy * dy <= 28:
                    wrap_px(cv, tx + dx, ty + dy, c("earth", 5 if (dx + dy < 0) else 3))
        # Heel pad
        for dy in range(0, 4):
            for dx in range(-2, 3):
                if dx * dx + dy * dy <= 6:
                    wrap_px(cv, tx + dx, ty + dy, c("earth", 2))
        # Three forward-splayed theropod toes
        toes = [(-3, -3 * flip), (0, -4 * flip), (3, -3 * flip)]
        for ox, oy in toes:
            for s in range(1, 4):
                px = tx + int(round(ox * s / 3.0))
                py = ty + int(round(oy * s / 3.0))
                wrap_px(cv, px, py, c("cedar", 3 if s == 3 else 3))
                wrap_px(cv, px, py, c("earth", 2))
                wrap_px(cv, px + 1, py, c("earth", 3))
    return cv


def build_ter_volcanic_basalt() -> Canvas:
    """5. ph-f18-ter-volcanic-basalt (4x4): polygonal dark volcanic basalt rock ground (`tarmac` 1..4)."""
    cv = Canvas(4, 4, c("tarmac", 2))
    # Toroidal Voronoi polygonal columnar basalt cells across 64x64
    seeds = [
        (7, 6, 2), (23, 8, 3), (39, 5, 2), (55, 9, 3),
        (14, 20, 3), (31, 21, 2), (47, 19, 3), (62, 22, 2),
        (6, 35, 3), (21, 36, 2), (38, 34, 3), (53, 37, 2),
        (13, 50, 2), (29, 51, 3), (45, 49, 2), (60, 52, 3),
    ]
    for y in range(64):
        for x in range(64):
            d1 = 1e9
            d2 = 1e9
            best_tone = 2
            best_dx = 0
            best_dy = 0
            for sx, sy, tone in seeds:
                dx = ((x - sx + 32) % 64) - 32
                dy = (((y - sy + 32) % 64) - 32) * 1.18  # 3/4 foreshortening
                dist = math.hypot(dx, dy)
                if dist < d1:
                    d2 = d1
                    d1 = dist
                    best_tone = tone
                    best_dx = dx
                    best_dy = dy
                elif dist < d2:
                    d2 = dist
            edge_gap = d2 - d1
            n = h2((x // 2) % 32, (y // 2) % 32, 523)
            if edge_gap < 1.35:
                # Cooling-crack joint between basalt columns
                col = c("tarmac", 1)
            elif edge_gap < 2.6 and (best_dx > 0 or best_dy > 0):
                # Top-left beveled lip of basalt polygon (best_dx > 0 means pixel is south-east of seed -> wait: top-left edge has best_dx < 0 and best_dy < 0!)
                col = c("tarmac", 2)
            elif edge_gap < 2.55 and best_dx <= 0 and best_dy <= 0:
                col = c("tarmac", 4)
            else:
                col = c("tarmac", best_tone if n < 68 else (5 - best_tone))
            cv.px(x, y, col)
    return cv


def build_ter_cave_ochre_floor() -> Canvas:
    """6. ph-f18-ter-cave-ochre-floor (4x4): smooth cave red-ochre sandstone floor (`soil` 2..3 + `cha` 3 + `aka` 3 + `earth` 2)."""
    cv = Canvas(4, 4, c("soil", 3))
    # Smooth cave sandstone strata + warm red-ochre pigment dust pockets (dL span ~15.2)
    slab_splits = [
        (0, 18, 37, 52),
        (9, 27, 45, 60),
        (4, 21, 39, 55),
        (13, 31, 48, 62),
    ]
    for y in range(64):
        course = y // 16
        ly = y % 16
        splits = slab_splits[course]
        ay = 2.0 * math.pi * y / 64.0
        for x in range(64):
            ax = 2.0 * math.pi * x / 64.0
            wy = (ly + (1 if ((x // 8 + course) % 2 == 0) else 0)) % 16
            in_seam = (wy == 15) or any((x - s) % 64 == 0 for s in splits)
            ochre = math.sin(2.0 * ax + ay) + 0.6 * math.cos(ax - 2.0 * ay)
            n = h2((x // 2) % 32, (y // 2) % 32, 613)
            if in_seam:
                col = c("soil", 2) if n < 55 else c("cha", 3)
            elif wy == 0 and n < 55:
                col = c("earth", 2)
            elif ochre > 0.72:
                col = c("aka", 3) if n < 55 else c("cha", 3)
            elif ochre < -0.68:
                col = c("earth", 2)
            else:
                col = c("soil", 3) if n < 72 else c("earth", 2)
            cv.px(x, y, col)
    return cv


# ---------------------------------------------------------------------------
# PART B — 9 Stone-Age / Tribal Buildings (`type="building"`, 3/4 view)
# ---------------------------------------------------------------------------

def build_mammoth_chieftain_lodge() -> Canvas:
    """7. ph-f18-bld-mammoth-chieftain-lodge (8x6 = 128x96): mammoth-hide lodge + curved ivory tusks + ochre spirals + skull crest."""
    cv = Canvas(8, 6)
    cx = 64

    # Ground contact shadow + stone ring foundation
    cv.ellipse_fill(cx + 2, 83, 56, 10, c("asphalt", 0))
    for bx in range(14, 114, 8):
        by = 80 + int(round(4.0 * math.sin(math.pi * (bx - 14) / 100.0)))
        cv.ellipse_fill(bx, by, 5, 3, c("stone", 0))
        cv.ellipse_fill(bx, by - 1, 4, 2, c("stone", 3 if bx < 68 else 2))
        cv.px(bx - 1, by - 2, c("stone", 5))

    # Front curved stitched-hide lower wall (y=50..82)
    for y in range(50, 82):
        hw = 49 + (y - 50) // 6
        for dx in range(-hw, hw + 1):
            x = cx + dx
            nx = dx / float(hw)
            panel = (dx + 60) // 16
            if abs(dx) == hw or y == 81:
                col = c("darkwood", 0)
            elif (dx + 60) % 16 == 0:
                # Vertical stitched hide seam + cream bone-needle stitches
                col = c("cream", 4) if (y % 4 == 1) else c("darkwood", 1)
            else:
                r_name = "cha" if (panel % 2 == 0) else "earth"
                if nx < -0.35:
                    ci = 5 if r_name == "cha" else 4
                elif nx < 0.25:
                    ci = 4 if r_name == "cha" else 3
                else:
                    ci = 2 if r_name == "cha" else 1
                if y < 54:
                    ci = max(1, ci - 2)  # Eaves overhang cast shadow
                col = c(r_name, ci)
            cv.px(x, y, col)

    # Massive 3/4 Mammoth-Hide Dome Roof (y=12..54)
    for y in range(12, 54):
        prog = (y - 12) / 41.0
        rx = int(round(14 + 40 * (prog ** 0.62)))
        for dx in range(-rx, rx + 1):
            x = cx + dx
            nx = dx / max(1.0, float(rx))
            fur = h2(x, y // 2, 71)
            if abs(dx) == rx or y == 12:
                col = c("cha", 0)
            elif y >= 51 - (fur % 3):
                # Shaggy mammoth-fur eave fringe
                col = c("darkwood", 1 if dx > 0 else 2)
            elif abs(dx) in (18, 34) and y > 20:
                col = c("cream", 4) if (y % 5 == 0) else c("cha", 1)
            elif abs(y - 31) == 0 and abs(dx) < rx - 3:
                col = c("cream", 4) if (x % 5 == 0) else c("cha", 1)
            else:
                use_earth = ((dx + 50) // 18) % 2 == 1
                rmp = "earth" if use_earth else "cha"
                if nx < -0.35 and prog < 0.78:
                    ci = 4 if use_earth else 6
                elif nx < 0.15:
                    ci = 3 if use_earth else 5
                elif nx < 0.55:
                    ci = 2 if use_earth else 4
                else:
                    ci = 1 if use_earth else 2
                col = c(rmp, ci)
            cv.px(x, y, col)

    # Smoke oculus & crossed rib crown at dome apex
    cv.ellipse_fill(cx, 15, 11, 4, c("darkwood", 0))
    cv.ellipse_fill(cx, 15, 8, 2, c("ink", 0))
    draw_thick_curve(cv, [(cx - 14, 18), (cx, 6), (cx + 14, 18)], 2.0, 1.5, "cream", 0, 4, 6, 24)
    draw_thick_curve(cv, [(cx - 10, 11), (cx, 15), (cx + 10, 20)], 1.6, 1.2, "cream", 0, 4, 5, 20)

    # Red-ochre tribal spirals painted on left & right front roof slopes
    draw_ochre_spiral(cv, cx - 25, 36, rad=6, ramp="red")
    draw_ochre_spiral(cv, cx + 25, 36, rad=6, ramp="red")

    # Giant sweeping Mammoth Ivory Tusks buttressing left/right flanks & arching over entrance
    draw_thick_curve(cv, [(14, 80), (6, 48), (18, 20), (38, 8)], 3.8, 1.0, "cream", 0, 4, 6, 48)
    draw_thick_curve(cv, [(114, 80), (122, 48), (110, 20), (90, 8)], 3.8, 1.0, "cream", 0, 4, 6, 48)
    # Sinew + red hide lashing bands on outer tusks
    for lx, ly in ((10, 56), (14, 34), (116, 56), (112, 34)):
        cv.rect(lx - 2, ly - 1, lx + 3, ly + 2, c("red", 2))
        cv.hline(lx - 2, lx + 3, ly, c("red", 4))

    # South Entrance: Twin tusk portal + dark hide doorway + warm hearth glimpse
    draw_thick_curve(cv, [(cx - 18, 86), (cx - 17, 58), (cx - 4, 42)], 3.0, 1.1, "cream", 0, 4, 6, 36)
    draw_thick_curve(cv, [(cx + 18, 86), (cx + 17, 58), (cx + 4, 42)], 3.0, 1.1, "cream", 0, 4, 6, 36)
    # Recessed dark hide doorway (`x=51..77, y=56..86`)
    cv.rect(cx - 13, 56, cx + 13, 86, c("ink", 0))
    # Parted fur curtain drapes framing inner glow
    for dy in range(28):
        w_curt = max(2, 9 - dy // 3)
        cv.hline(cx - 13, cx - 13 + w_curt, 57 + dy, c("cha", 4 if dy % 3 else 3))
        cv.hline(cx + 13 - w_curt, cx + 13, 57 + dy, c("cha", 3 if dy % 3 else 2))
    # Warm ancestral fire glow deep inside lodge + stone threshold slab
    cv.ellipse_fill(cx, 78, 5, 3, c("red", 2))
    cv.ellipse_fill(cx, 78, 3, 2, c("orange", 4))
    cv.px(cx, 78, c("yellow", 4))
    cv.outline_box(cx - 16, 84, cx + 16, 90, c("stone", 4), c("stone", 0), hi=c("stone", 5), sh=c("stone", 2))

    # Grand Chieftain Skull Crest & dangling red/teal fetishes above doorway
    draw_horned_skull(cv, cx, 46, scale=1, horn_span=11, war_paint=True, spirit_eyes=False)
    for fx, col_r in ((cx - 12, "red"), (cx + 12, "red"), (cx - 8, "teal"), (cx + 8, "teal")):
        cv.vline(fx, 51, 58, c("cream", 4))
        cv.rect(fx - 1, 56, fx + 2, 60, c(col_r, 4))

    # Flanking bone-stake fire torches at entrance
    for tx in (cx - 26, cx + 26):
        draw_log_post_v(cv, tx - 2, 68, 88, w=4, ramp="wood", pointed_top=False)
        cv.ellipse_fill(tx, 67, 4, 2, c("stone", 2))
        cv.ellipse_fill(tx, 64, 3, 4, c("orange", 3))
        cv.ellipse_fill(tx, 64, 2, 2, c("yellow", 5))
        cv.px(tx, 60, c("red", 4))
    return cv


def build_cliff_cave_dwelling() -> Canvas:
    """8. ph-f18-bld-cliff-cave-dwelling (7x6 = 112x96): mossy layered sandstone cliff + ochre handprints + cave mouth & bone awning."""
    cv = Canvas(7, 6)
    cv.ellipse_fill(57, 85, 50, 9, c("asphalt", 0))

    # Craggy 3/4 sandstone cliff silhouette + horizontal sedimentary strata
    for y in range(6, 86):
        top_taper = max(0, (24 - y) // 2)
        lx = 5 + top_taper + (h2(y // 4, 1, 83) % 4)
        rx = 107 - top_taper - (h2(y // 4, 2, 89) % 4)
        for x in range(lx, rx):
            if x == lx or x == rx - 1 or y == 6 or y == 85:
                cv.px(x, y, c("stone", 0))
                continue
            if y < 34:
                # 3/4 Upper plateau top surface of sandstone cliff
                ledge = (y - 6) // 9
                n = h2(x // 2, y // 2, 91)
                if (y - 6) % 9 == 8:
                    col = c("stone", 2)
                elif x < 56:
                    col = c("earth", 5 if n < 45 else 4) if ledge == 1 else c("stone", 6 if n < 35 else 5)
                else:
                    col = c("earth", 4 if n < 50 else 3) if ledge == 1 else c("stone", 4 if n < 55 else 3)
                cv.px(x, y, col)
            else:
                # Vertical stratified sandstone cliff wall
                strata = (y - 34) // 7
                sy = (y - 34) % 7
                fissure = ((x + strata * 11) % 23 == 0)
                n = h2(x // 2, strata, 97)
                use_earth = (strata % 2 == 1)
                rmp = "earth" if use_earth else "stone"
                if sy == 6 or fissure:
                    col = c(rmp, 1 if use_earth else 1)
                elif sy == 0:
                    col = c(rmp, 4 if x < 64 else 3)
                else:
                    base_i = 3 if x < 58 else 2
                    col = c(rmp, base_i + (1 if n < 30 else 0))
                cv.px(x, y, col)

    # Cliff rim brow line separating 3/4 plateau top from vertical cliff face
    for x in range(9, 103):
        by = 33 + int(round(2.0 * math.sin(x / 14.0)))
        cv.px(x, by, c("stone", 5))
        cv.px(x, by + 1, c("stone", 1))

    # Lush prehistoric moss cushions & hanging vines draped over upper cliff shoulders
    moss_patches = [(24, 14, 14, 7), (48, 11, 16, 6), (78, 16, 15, 7), (20, 31, 13, 5), (86, 32, 12, 5)]
    for mx, my, mrx, mry in moss_patches:
        cv.ellipse_fill(mx, my + 1, mrx, mry, c("moss", 1))
        cv.ellipse_fill(mx - 1, my, mrx - 2, mry - 1, c("moss", 3))
        cv.ellipse_fill(mx - 3, my - 1, max(3, mrx // 2), max(2, mry // 2), c("moss", 4))
        cv.rect(mx - 4, my - 2, mx - 1, my, c("moss", 5))
    # Hanging cliff vines on left & right
    for vx, vlen in ((16, 18), (21, 12), (91, 16), (95, 11)):
        for dy in range(vlen):
            cv.px(vx + (dy % 2), 34 + dy, c("foliage", 4 if dy < 7 else 2))

    # Smooth prepared sandstone rock-art panels flanking cave entrance + Red Ochre Handprints!
    cv.rect(16, 52, 35, 75, c("earth", 3))
    cv.rect(77, 52, 96, 75, c("earth", 3))
    # Handprint stencils (left panel: 3 ochre handprints; right panel: handprint + spear hunter & bison)
    for hx, hy, col_r in ((21, 58, "red"), (29, 63, "orange"), (22, 69, "red"), (82, 57, "red")):
        cv.rect(hx - 1, hy, hx + 2, hy + 3, c(col_r, 3))
        cv.px(hx, hy + 1, c("cream", 4))
        for fx in (-2, -1, 0, 1, 2):
            cv.px(hx + fx, hy - 2 + abs(fx) // 2, c(col_r, 4))
    # Tiny ochre bison + hunter petroglyph on right rock panel
    cv.rect(84, 66, 91, 70, c("red", 3))
    cv.rect(83, 65, 86, 68, c("red", 4))
    cv.px(82, 64, c("cream", 5))  # horns
    cv.vline(85, 70, 73, c("red", 2))
    cv.vline(89, 70, 73, c("red", 2))
    cv.vline(79, 66, 72, c("orange", 4))  # hunter figure
    cv.hline(78, 83, 67, c("cream", 4))   # spear

    # Dark Arched Cave Entrance (`x=39..73, y=50..85`)
    for y in range(50, 86):
        prog = max(0.0, (58 - y) / 8.0)
        arch_in = int(round(prog * prog * 9))
        cv.hline(38 + arch_in, 74 - arch_in, y, c("stone", 0))
        cv.hline(40 + arch_in, 72 - arch_in, y, c("asphalt", 0 if y < 60 else 0))
        if y > 54:
            cv.hline(43 + arch_in, 69 - arch_in, y, c("ink", 0))
    # Warm cave hearth embers glowing inside + stone threshold steps
    cv.ellipse_fill(56, 79, 6, 3, c("red", 2))
    cv.ellipse_fill(56, 79, 4, 2, c("orange", 4))
    cv.px(56, 79, c("yellow", 5))
    cv.outline_box(38, 83, 74, 89, c("stone", 4), c("stone", 0), hi=c("stone", 5), sh=c("stone", 2))

    # Jutting Bone-Rib & Hide Awning over cave mouth (`y=43..57`)
    draw_log_post_v(cv, 36, 54, 86, w=5, ramp="wood", pointed_top=False)
    draw_log_post_v(cv, 71, 54, 86, w=5, ramp="wood", pointed_top=False)
    for y in range(43, 56):
        in_x = (55 - y) // 3
        for x in range(34 + in_x, 78 - in_x):
            if y in (43, 55) or x in (34 + in_x, 77 - in_x):
                cv.px(x, y, c("darkwood", 0))
            elif (x - 36) % 9 == 0:
                # White dino-rib awning rafters
                cv.px(x, y, c("cream", 5 if y < 50 else 3))
                cv.px(x + 1, y, c("cream", 3))
            else:
                cv.px(x, y, c("cha", 5 if (y < 49 and x < 58) else 3))
    draw_vine_lashing(cv, 36, 55, 5, 3)
    draw_vine_lashing(cv, 71, 55, 5, 3)
    return cv


def build_swamp_stilt_hut() -> Canvas:
    """9. ph-f18-bld-swamp-stilt-hut (6x6 = 96x96): palm-thatch roof + woven bamboo walls + lashed stilts & front log ramp."""
    cv = Canvas(6, 6)
    cx = 48

    # Under-stilt murky swamp contact shadow
    cv.ellipse_fill(cx + 2, 85, 38, 8, c("asphalt", 0))

    # 6 Lashed Timber Stilts + diagonal cross-bracing (`y=62..88`)
    for sx in (15, 31, 61, 77):
        draw_log_post_v(cv, sx, 60, 86, w=5, ramp="wood", pointed_top=False)
        draw_vine_lashing(cv, sx, 68, 5, 3)
    # Cross-brace poles under platform
    draw_thick_curve(cv, [(18, 82), (33, 66)], 1.3, 1.3, "darkwood", 0, 3, 4, 18)
    draw_thick_curve(cv, [(63, 66), (78, 82)], 1.3, 1.3, "darkwood", 0, 3, 4, 18)

    # Raised Lashed Log Deck Platform (`y=56..64`)
    cv.outline_box(10, 56, 86, 64, c("wood", 3), c("darkwood", 0), hi=c("cedar", 5), sh=c("wood", 1))
    for lx in range(13, 84, 5):
        # Protruding round log joist end-grain circles along front edge!
        cv.rect(lx, 60, lx + 4, 64, c("darkwood", 0))
        cv.rect(lx + 1, 61, lx + 3, 63, c("cream", 4))

    # Woven Split-Bamboo Hut Walls (`x=16..80, y=34..57`)
    cv.outline_box(16, 34, 80, 57, c("straw", 3), c("darkwood", 0))
    for y in range(36, 56):
        for x in range(18, 78):
            bx = (x - 18) // 3
            by = (y - 36) // 3
            chk = (bx + by) % 2
            if y < 39:
                col = c("straw", 1 if chk else 2)  # Eaves drop shadow
            elif x < 52:
                col = c("straw", 4) if chk else c("cedar", 4)
            else:
                col = c("straw", 3) if chk else c("cedar", 2)
            cv.px(x, y, col)
    # Timber corner & door posts
    for px0 in (16, 38, 55, 76):
        draw_log_post_v(cv, px0, 34, 57, w=4, ramp="wood")
    # Woven bamboo window on left wall + hanging fish basket on right wall
    cv.outline_box(23, 41, 34, 50, c("ink", 0), c("wood", 1), hi=c("straw", 4))
    cv.hline(23, 34, 40, c("straw", 5))
    cv.ellipse_fill(67, 47, 5, 6, c("cedar", 1))
    cv.ellipse_fill(67, 47, 4, 5, c("straw", 3))
    cv.hline(64, 70, 45, c("foliage", 3))

    # South Doorway with rolled reed curtain (`x=42..55, y=38..57`)
    cv.rect(42, 38, 55, 57, c("ink", 0))
    cv.outline_box(41, 37, 56, 42, c("straw", 4), c("darkwood", 0), hi=c("straw", 5))

    # Steep 3/4 Palm-Thatch Gable/Conical Roof (`y=6..38`) with moss patches & crossed ridge poles
    draw_conical_thatch_roof(cv, cx, 7, 37, rx_eave=41, ramp="straw", accent_ramp="moss", tiers=3, seed=43)
    # Crossed bamboo ridge finials at roof peak
    draw_thick_curve(cv, [(cx - 8, 12), (cx + 7, 2)], 1.4, 0.8, "wood", 0, 4, 6, 16)
    draw_thick_curve(cv, [(cx + 8, 12), (cx - 7, 2)], 1.4, 0.8, "wood", 0, 4, 6, 16)
    draw_vine_lashing(cv, cx - 2, 6, 5, 3)

    # Front Notched Log Ramp / Ladder descending south (`x=39..57, y=58..92`)
    for ry in range(58, 92):
        prog = (ry - 58) / 33.0
        lx = int(round(41 - prog * 3))
        rx = int(round(55 + prog * 3))
        cv.rect(lx, ry, lx + 4, ry + 1, c("wood", 4 if ry % 2 else 3))
        cv.px(lx, ry, c("darkwood", 0))
        cv.rect(rx - 4, ry, rx, ry + 1, c("wood", 3 if ry % 2 else 2))
        cv.px(rx - 1, ry, c("darkwood", 0))
        if (ry - 58) % 5 in (0, 1):
            # Lashed horizontal log rungs
            cv.hline(lx + 3, rx - 3, ry, c("cedar", 5 if (ry - 58) % 5 == 0 else 3))
            cv.hline(lx + 3, rx - 3, ry + 1, c("darkwood", 1))
            cv.px(lx + 2, ry, c("foliage", 3))
            cv.px(rx - 3, ry, c("foliage", 3))
    return cv


def build_flint_knapper_hut() -> Canvas:
    """10. ph-f18-bld-flint-knapper-hut (6x5 = 96x80): rough stone base + shaggy thatch roof + open flint/obsidian knapping porch."""
    cv = Canvas(6, 5)
    cv.ellipse_fill(49, 69, 43, 8, c("asphalt", 0))

    # Left Round Dry-Stone Workshop Base (`x=8..58, y=38..69`)
    for y in range(38, 69):
        row = (y - 38) // 6
        ry = (y - 38) % 6
        stag = 5 if (row % 2) else 0
        for x in range(10, 58):
            if x in (10, 57) or y == 68:
                cv.px(x, y, c("stone", 0))
            elif ry == 5 or ((x + stag) % 10 == 0):
                cv.px(x, y, c("stone", 1))
            elif y < 42:
                cv.px(x, y, c("stone", 2))
            else:
                cv.px(x, y, c("stone", 5 if (ry == 0 and x < 38) else (4 if x < 38 else 3)))

    # South Doorway on stone workshop (`x=26..40, y=45..69`)
    cv.outline_box(24, 43, 42, 47, c("wood", 4), c("darkwood", 0), hi=c("cedar", 5))
    cv.rect(26, 47, 40, 69, c("ink", 0))
    cv.outline_box(24, 66, 42, 71, c("stone", 4), c("stone", 0), hi=c("stone", 5))

    # Shaggy Conical Thatch Roof over left hut (`cx=34, y=6..42`)
    draw_conical_thatch_roof(cv, 34, 6, 41, rx_eave=29, ramp="straw", accent_ramp=None, tiers=3, seed=61)
    cv.ellipse_fill(34, 7, 5, 2, c("wood", 2))

    # Right Open Work Porch (`x=56..90, y=20..70`): Timber lean-to roof + packed earth floor + obsidian & antlers!
    cv.outline_box(55, 56, 89, 70, c("earth", 3), c("stone", 1), hi=c("earth", 4), sh=c("earth", 1))
    # Sloped 3/4 thatch lean-to awning (`y=18..40`)
    for y in range(18, 40):
        prog = (y - 18) / 21.0
        lx = 53
        rx = int(round(86 + prog * 5))
        for x in range(lx, rx):
            if y in (18, 39) or x == rx - 1:
                cv.px(x, y, c("straw", 0))
            elif (x + y) % 5 == 0:
                cv.px(x, y, c("straw", 2))
            else:
                cv.px(x, y, c("straw", 4 if y < 29 else 3))
    draw_log_post_v(cv, 55, 39, 68, w=4, ramp="wood")
    draw_log_post_v(cv, 84, 39, 69, w=4, ramp="wood")
    draw_vine_lashing(cv, 84, 40, 4, 3)

    # Porch details: flat knapping anvil stone + glossy black-blue obsidian nodules + deer-antler hammers!
    cv.ellipse_fill(66, 61, 6, 4, c("stone", 1))
    cv.ellipse_fill(66, 60, 5, 3, c("stone", 4))
    cv.hline(63, 69, 59, c("stone", 5))
    # Glossy volcanic obsidian cores & flaked spear blades (`kuro` + `glass` conchoidal glints)
    for ox, oy, rx in ((77, 62, 4), (73, 65, 3), (80, 65, 3)):
        cv.ellipse_fill(ox, oy, rx, rx - 1, c("kuro", 0))
        cv.ellipse_fill(ox, oy - 1, max(1, rx - 1), max(1, rx - 2), c("kuro", 2))
        cv.px(ox - 1, oy - 1, c("glass", 5))
        cv.px(ox, oy - 1, c("glass", 3))
    # Branched deer-antler hammer/billet resting on hide mat
    cv.rect(58, 63, 67, 68, c("cha", 4))
    draw_thick_curve(cv, [(59, 66), (63, 64), (66, 65)], 1.1, 0.8, "cream", 1, 5, 6, 12)
    cv.px(63, 62, c("cream", 6))
    cv.px(65, 63, c("cream", 5))
    # Finished stone-head spears leaning against hut wall (`x=14..20`)
    cv.vline(16, 45, 68, c("wood", 4))
    cv.rect(15, 41, 18, 45, c("kuro", 2))
    cv.px(16, 40, c("glass", 5))
    return cv


def build_shaman_totem_sanctum() -> Canvas:
    """11. ph-f18-bld-shaman-totem-sanctum (7x6 = 112x96): horned dino-skull & hide dome + teal spirit feathers + smoking fire bowls."""
    cv = Canvas(7, 6)
    cx = 56
    cv.ellipse_fill(cx + 2, 84, 48, 9, c("asphalt", 0))

    # Ritual stone dais ring (`y=75..85`)
    cv.outline_box(16, 76, 96, 85, c("stone", 3), c("stone", 0), hi=c("stone", 5), sh=c("stone", 1))

    # Dark Smoked-Hide Sanctum Dome (`y=14..77`) with glowing red/teal tribal geometric bands
    for y in range(14, 77):
        prog = (y - 14) / 62.0
        rx = int(round(12 + 34 * (prog ** 0.58)))
        for dx in range(-rx, rx + 1):
            x = cx + dx
            nx = dx / max(1.0, float(rx))
            if abs(dx) == rx or y == 14:
                col = c("darkwood", 0)
            elif y in (49, 50):
                # Sacred zig-zag ochre & spirit-teal ritual frieze
                zig = (x + y) % 6
                col = c("teal", 4) if zig == 0 else (c("red", 4) if zig == 3 else c("darkwood", 2))
            else:
                rmp = "darkwood" if ((dx + 50) // 14) % 2 == 0 else "cha"
                if nx < -0.30 and y < 52:
                    ci = 4 if rmp == "darkwood" else 4
                elif nx < 0.25:
                    ci = 3 if rmp == "darkwood" else 3
                else:
                    ci = 1 if rmp == "darkwood" else 1
                col = c(rmp, ci)
            cv.px(x, y, col)

    # External Giant Dino-Rib Exoskeleton arching over the hide dome!
    for end_x, mid_x in ((16, 22), (30, 34), (82, 78), (96, 90)):
        draw_thick_curve(
            cv,
            [(end_x, 76), (mid_x, 38), (cx + (end_x - cx) // 4, 12)],
            2.6,
            1.2,
            "cream",
            0,
            4,
            6,
            38,
        )

    #Glowing Teal Spirit Feathers hanging along ribs & Flanking Carved Totem Poles!
    for tx in (11, 97):
        draw_log_post_v(cv, tx, 34, 84, w=6, ramp="darkwood", pointed_top=True)
        # Carved glowing totem eyes & ochre mouth on totem post
        cv.rect(tx + 1, 45, tx + 5, 47, c("teal", 5))
        cv.rect(tx + 1, 51, tx + 5, 54, c("red", 4))
        cv.rect(tx + 1, 60, tx + 5, 62, c("teal", 4))
    # Luminescent cyan-teal spirit feathers dangling from ribs and totems
    feathers = [(18, 42), (24, 32), (88, 32), (94, 42), (37, 46), (75, 46)]
    for fx, fy in feathers:
        cv.vline(fx, fy - 2, fy + 7, c("teal", 2))
        cv.rect(fx - 1, fy, fx + 2, fy + 5, c("teal", 4))
        cv.px(fx, fy + 1, c("teal", 5))
        cv.px(fx, fy + 6, c("white", 5))

    # South Sanctum Doorway (`x=44..68, y=54..84`) + Giant Horned Dino Skull Crown (`cy=41`)
    cv.rect(44, 54, 68, 84, c("ink", 0))
    # Beaded bone & spirit-feather curtain strands at top of doorway
    for bx in range(46, 67, 3):
        cv.vline(bx, 54, 63 + (bx % 4), c("cream", 4))
        cv.px(bx, 62 + (bx % 4), c("teal", 4 if bx % 2 else 5))
    draw_horned_skull(cv, cx, 41, scale=2, horn_span=15, war_paint=True, spirit_eyes=True)

    # Twin Smoking Ritual Fire Bowls flanking doorway (`x=31` & `x=81`)
    for bx in (31, 81):
        # Carved stone tripod pedestal
        cv.rect(bx - 5, 76, bx + 6, 86, c("stone", 1))
        cv.outline_box(bx - 6, 71, bx + 7, 77, c("stone", 3), c("stone", 0), hi=c("stone", 5))
        # Blazing coals + mystic spirit-incense smoke wisps rising!
        cv.ellipse_fill(bx, 69, 4, 3, c("red", 3))
        cv.ellipse_fill(bx, 69, 3, 2, c("orange", 4))
        cv.px(bx, 68, c("yellow", 5))
        for sy in range(1, 13):
            sx = bx + int(round(1.8 * math.sin(sy * 0.7)))
            cv.px(sx, 67 - sy, c("teal", 5 if sy < 5 else 3))
            if sy % 3 == 0:
                cv.px(sx + 1, 67 - sy, c("white", 4))
    return cv


def build_dino_hatchery_hut() -> Canvas:
    """12. ph-f18-bld-dino-hatchery-hut (6x5 = 96x80): mud-cob & fern-thatch dome + fenced nest alcove with spotted dino eggs."""
    cv = Canvas(6, 5)
    cv.ellipse_fill(48, 69, 42, 8, c("asphalt", 0))

    # Warm Terracotta Mud-Cob Dome Hut (`cx=36, y=34..69`)
    for y in range(34, 69):
        hw = 27 + (y - 34) // 7
        for dx in range(-hw, hw + 1):
            x = 36 + dx
            nx = dx / float(hw)
            n = h2(x // 2, y // 2, 131)
            if abs(dx) == hw or y == 68:
                col = c("soil", 0)
            elif y < 38:
                col = c("soil", 2)
            elif nx < -0.30:
                col = c("earth", 5 if n < 45 else 4)
            elif nx < 0.30:
                col = c("earth", 3 if n < 65 else 4)
            else:
                col = c("soil", 2 if n < 55 else 3)
            cv.px(x, y, col)
    # Protruding timber beam pegs & warm clay vent chimney on dome
    for px0, py0 in ((18, 46), (26, 44), (46, 44), (54, 46)):
        cv.rect(px0, py0, px0 + 3, py0 + 3, c("darkwood", 1))
        cv.px(px0, py0, c("cream", 4))

    # Lush Fern-Frond & Golden Straw Insulated Dome Roof (`cx=36, y=8..38`)
    draw_conical_thatch_roof(cv, 36, 8, 38, rx_eave=30, ramp="foliage", accent_ramp="straw", tiers=3, seed=137)
    # Warm clay vent pot at apex
    cv.outline_box(32, 4, 40, 11, c("brick", 4), c("soil", 1), hi=c("brick", 5))
    cv.hline(33, 39, 5, c("ink", 0))

    # Warm-lit South Hatchery Doorway (`x=25..41, y=46..69`)
    cv.outline_box(23, 44, 43, 48, c("wood", 4), c("darkwood", 0), hi=c("cedar", 5))
    cv.rect(25, 48, 41, 69, c("soil", 0))
    cv.ellipse_fill(33, 62, 5, 4, c("orange", 2))
    cv.ellipse_fill(33, 63, 3, 2, c("orange", 4))

    # Right Fenced Dino-Egg Nest Alcove (`x=54..90, y=42..71`)
    # Low fern-roofed shelter hood over nest
    for y in range(30, 44):
        rx = 86 + (y - 30) // 3
        for x in range(56, rx):
            cv.px(x, y, c("foliage", 0 if (y in (30, 43) or x == rx - 1) else (4 if y < 37 else 2)))
    # Golden straw nest bed (`x=56..88, y=50..68`)
    cv.ellipse_fill(72, 60, 16, 8, c("straw", 1))
    cv.ellipse_fill(72, 59, 14, 6, c("straw", 4))
    cv.ellipse_fill(70, 58, 10, 4, c("straw", 5))

    # 3 Plump Spotted Dinosaur Eggs (`cream` shells + `green`/`teal` spots!) nestled in straw
    eggs = [(65, 55), (73, 53), (79, 56)]
    for ex, ey in eggs:
        cv.ellipse_fill(ex, ey, 5, 6, c("cream", 1))
        cv.ellipse_fill(ex, ey, 4, 5, c("cream", 5))
        cv.ellipse_fill(ex - 1, ey - 2, 2, 2, c("cream", 6))
        # Distinctive green prehistoric dino-egg speckles!
        for sx, sy in ((-1, 0), (2, -1), (0, 2), (-2, 2)):
            cv.rect(ex + sx, ey + sy, ex + sx + 2, ey + sy + 2, c("green", 3))
        cv.px(ex + 1, ey - 2, c("teal", 3))

    # Low woven wattle fence around front of nest (`x=55..89, y=61..71`) + warm ember stone
    for fx in range(56, 89, 6):
        draw_log_post_v(cv, fx, 59, 71, w=3, ramp="wood", pointed_top=True)
    for ry in (63, 67):
        cv.hline(56, 89, ry, c("cedar", 4))
        cv.hline(56, 89, ry + 1, c("wood", 1))
    return cv


def build_mud_thatch_granary() -> Canvas:
    """13. ph-f18-bld-mud-thatch-granary (5x5 = 80x80): raised log legs + round mud-plaster cylinder + thick conical straw cap."""
    cv = Canvas(5, 5)
    cx = 40
    cv.ellipse_fill(cx + 1, 70, 29, 7, c("asphalt", 0))

    # 5 Raised Timber Stilt Legs + flat rat-guard stone discs (`y=56..72`)
    for lx, ly in ((18, 69), (60, 69), (25, 72), (53, 72), (39, 73)):
        draw_log_post_v(cv, lx - 2, ly - 14, ly, w=5, ramp="wood")
        # Wide stone rat-baffle cap disc on top of leg
        cv.ellipse_fill(lx, ly - 14, 5, 2, c("stone", 0))
        cv.hline(lx - 4, lx + 5, ly - 15, c("stone", 5))

    # Timber ring platform (`y=53..57`)
    cv.ellipse_fill(cx, 55, 25, 4, c("darkwood", 0))
    cv.ellipse_fill(cx, 54, 24, 3, c("wood", 3))

    # Plump Round Mud-Plaster Cylinder (`y=30..55, rx=22`)
    for y in range(30, 55):
        curve_dy = int(round(3.0 * math.sqrt(max(0.0, 1.0 - 0.0))))
        _ = curve_dy
        for dx in range(-22, 23):
            x = cx + dx
            nx = dx / 22.0
            bot_y = 52 + int(round(3.0 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            if y > bot_y:
                continue
            if abs(dx) == 22 or y == bot_y:
                col = c("earth", 0)
            elif y in (41, 42):
                # Twisted vine & split-reed reinforcement hoop around cylinder
                col = c("foliage", 3 if dx < 0 else 2) if (x % 3 == 0) else c("straw", 3 if dx < 0 else 1)
            elif y < 34:
                col = c("earth", 1)  # Deep thatch overhang shadow
            elif nx < -0.38:
                col = c("cream", 5 if h2(x, y, 151) < 55 else 4)
            elif nx < 0.15:
                col = c("cream", 4) if h2(x, y, 157) < 60 else c("earth", 4)
            elif nx < 0.58:
                col = c("earth", 3)
            else:
                col = c("earth", 1)
            cv.px(x, y, col)

    # Elevated Wooden Granary Hatch Door (`x=33..47, y=36..51`) + Hanging Dried Jerky Meat Strips!
    cv.outline_box(33, 36, 47, 51, c("wood", 3), c("darkwood", 0), hi=c("cedar", 5), sh=c("wood", 1))
    cv.vline(40, 37, 50, c("darkwood", 1))
    cv.rect(42, 43, 45, 45, c("cream", 5))  # Bone latch pin
    # Smoked red jerky meat strips drying on sinew line (`x=19..31`)
    cv.hline(19, 32, 35, c("straw", 3))
    for jx in (21, 25, 29):
        cv.rect(jx, 36, jx + 2, 42, c("red", 3))
        cv.px(jx, 37, c("red", 4))

    # Thick Conical Straw Thatch Cap (`cx=40, y=4..34, rx=30`)
    draw_conical_thatch_roof(cv, cx, 5, 34, rx_eave=29, ramp="straw", accent_ramp=None, tiers=3, seed=163)
    # Bound straw topknot + bone skewer finial at apex
    cv.outline_box(cx - 4, 2, cx + 4, 8, c("straw", 4), c("straw", 0), hi=c("straw", 5))
    cv.hline(cx - 7, cx + 8, 5, c("cream", 5))

    # Notched Single-Log Climbing Ladder leaning up to hatch (`x=36..44, y=51..75`)
    for ly in range(51, 75):
        cv.rect(38, ly, 42, ly + 1, c("cedar", 4 if ly % 2 else 3))
        cv.px(37, ly, c("darkwood", 0))
        cv.px(42, ly, c("darkwood", 0))
        if (ly - 51) % 4 == 0:
            cv.hline(36, 44, ly, c("cream", 4))
            cv.hline(36, 44, ly + 1, c("wood", 1))
    return cv


def build_obsidian_fire_pit_shed() -> Canvas:
    """14. ph-f18-bld-obsidian-fire-pit-shed (6x5 = 96x80): basalt stone shelter + hide roof + glowing lava-ember hearth in doorway."""
    cv = Canvas(6, 5)
    cx = 48
    cv.ellipse_fill(cx + 2, 69, 42, 8, c("asphalt", 0))

    # Heavy Dry-Stacked Basalt & Obsidian Stone Walls (`x=11..85, y=34..69`)
    for y in range(34, 69):
        row = (y - 34) // 6
        ry = (y - 34) % 6
        stag = 6 if (row % 2) else 0
        for x in range(11, 85):
            if x in (11, 84) or y == 68:
                cv.px(x, y, c("asphalt", 0))
            elif ry == 5 or ((x + stag) % 12 == 0):
                cv.px(x, y, c("tarmac", 0))
            elif y < 38:
                cv.px(x, y, c("tarmac", 1))
            else:
                # Occasional glossy obsidian block glints!
                is_obs = ((x // 12 + row) % 5 == 0)
                if is_obs:
                    cv.px(x, y, c("glass", 4) if (ry == 1 and (x + stag) % 12 == 2) else c("kuro", 1))
                else:
                    cv.px(x, y, c("tarmac", 5 if (ry == 0 and x < 54) else (3 if x < 54 else 2)))

    # 3/4 Stretched Fire-Cured Hide Roof weighted with basalt stones (`y=8..37`)
    for y in range(8, 37):
        prog = (y - 8) / 28.0
        in_x = int(round((1.0 - prog) * 14))
        lx, rx = 8 + in_x, 88 - in_x
        for x in range(lx, rx):
            if y in (8, 36) or x in (lx, rx - 1):
                cv.px(x, y, c("darkwood", 0))
            elif (x - 12) % 16 == 0:
                # Timber roof rafters + stitched seam
                cv.px(x, y, c("cream", 4) if (y % 4 == 0) else c("wood", 2))
            else:
                nx = (x - cx) / 40.0
                cv.px(x, y, c("cha", 5 if (nx < -0.2 and y < 26) else (4 if nx < 0.25 else 2)))
    # Basalt weight stones along roof eaves + stone smoke collar with rising sparks
    for wx in range(14, 84, 10):
        cv.ellipse_fill(wx, 34, 3, 2, c("stone", 3 if wx < 52 else 2))
    cv.ellipse_fill(cx, 14, 9, 4, c("tarmac", 1))
    cv.ellipse_fill(cx, 14, 6, 2, c("red", 2))
    cv.px(cx - 1, 13, c("orange", 4))
    cv.px(cx + 2, 9, c("orange", 5))
    cv.px(cx - 2, 5, c("red", 4))

    # Wide Arched Basalt South Doorway (`x=31..65, y=42..69`) revealing Glowing Lava-Ember Hearth!
    for y in range(42, 70):
        arch = max(0, (49 - y))
        cv.hline(29 + arch, 67 - arch, y, c("stone", 4 if y < 48 else 2))
        cv.hline(32 + arch, 64 - arch, y, c("ink", 0))

    # Sunken Volcanic Ember Pit inside doorway + warm bounce light on threshold!
    cv.ellipse_fill(cx, 66, 16, 4, c("red", 1))
    cv.ellipse_fill(cx, 62, 12, 5, c("tarmac", 1))
    cv.ellipse_fill(cx, 61, 10, 4, c("red", 3))
    cv.ellipse_fill(cx, 61, 7, 3, c("orange", 4))
    cv.ellipse_fill(cx, 61, 4, 2, c("yellow", 5))
    # Glowing lava cracks & floating embers inside doorway
    for ex, ey, rmp, idx in ((43, 56, "orange", 5), (52, 54, "yellow", 4), (47, 51, "red", 4), (50, 58, "yellow", 5)):
        cv.px(ex, ey, c(rmp, idx))
    # Warm-lit stone hearth apron in front + stacked firewood bundle on left (`x=14..26`)
    cv.hline(34, 62, 68, c("orange", 2))
    cv.hline(38, 58, 69, c("orange", 3))
    for lx, ly in ((16, 65), (20, 65), (18, 62), (22, 65)):
        cv.ellipse_fill(lx, ly, 3, 2, c("wood", 3))
        cv.px(lx, ly, c("cream", 4))
    return cv


def build_canopy_watch_hut() -> Canvas:
    """15. ph-f18-bld-canopy-watch-hut (6x6 = 96x96): thick buttress tree trunk + lashed log platform + thatch shelter + vine rope ladder."""
    cv = Canvas(6, 6)
    cx = 48
    cv.ellipse_fill(cx + 2, 86, 38, 8, c("asphalt", 0))

    # Upper Canopy Leafy Jungle Boughs framing the watch-hut (`foliage` clusters)
    cv.foliage_mound(22, 22, 17, 13, ramp="foliage", seed=17)
    cv.foliage_mound(74, 24, 17, 13, ramp="foliage", seed=29)
    cv.foliage_mound(48, 12, 20, 10, ramp="foliage", seed=41)

    # Massive Gnarled Buttress Tree Trunk & Flaring Roots (`y=46..90`)
    for y in range(46, 89):
        prog = (y - 46) / 42.0
        hw = int(round(13 + 18 * (prog ** 1.7)))
        for dx in range(-hw, hw + 1):
            x = cx + dx
            nx = dx / max(1.0, float(hw))
            # Carve organic root bays at bottom
            root_wave = math.cos(nx * math.pi * 2.5)
            if prog > 0.72 and root_wave < -0.35 and abs(dx) > 6:
                continue
            bark = (dx + int(prog * 6)) % 5
            if abs(dx) == hw or y == 88:
                col = c("darkwood", 0)
            elif bark == 0:
                col = c("darkwood", 1)
            elif nx < -0.25:
                col = c("wood", 4 if y > 54 else 3)
            elif nx < 0.25:
                col = c("darkwood", 4 if bark < 3 else 3)
            else:
                col = c("darkwood", 2 if bark < 2 else 1)
            cv.px(x, y, col)
    # Angled timber knee-struts supporting platform from trunk (`y=48..62`)
    draw_thick_curve(cv, [(36, 60), (20, 48)], 1.8, 1.5, "wood", 0, 3, 4, 18)
    draw_thick_curve(cv, [(60, 60), (76, 48)], 1.8, 1.5, "wood", 0, 2, 3, 18)

    # Cantilevered Lashed Log Lookout Platform (`x=14..82, y=42..49`)
    cv.outline_box(14, 42, 82, 49, c("wood", 3), c("darkwood", 0), hi=c("cedar", 5), sh=c("darkwood", 1))
    for lx in range(17, 80, 6):
        cv.rect(lx, 45, lx + 4, 49, c("darkwood", 0))
        cv.rect(lx + 1, 46, lx + 3, 48, c("cream", 4))

    # Thatch Watch Shelter & Sharpened Stake Parapet (`y=12..43`)
    cv.outline_box(24, 27, 72, 43, c("wood", 2), c("darkwood", 0))
    # Open dark lookout aperture + signal horn mounted on right rail!
    cv.rect(32, 29, 64, 42, c("ink", 0))
    for sx in (16, 21, 26, 70, 75, 80):
        draw_log_post_v(cv, sx, 34, 44, w=3, ramp="wood", pointed_top=True)
    cv.hline(16, 32, 38, c("foliage", 3))
    cv.hline(64, 82, 38, c("foliage", 3))
    # Curved ivory war-horn trumpet on right lookout post
    draw_thick_curve(cv, [(74, 37), (81, 35), (86, 29)], 1.2, 2.2, "cream", 0, 4, 6, 16)

    # Compact 3/4 Conical Thatch Shelter Roof (`cx=48, y=10..30`)
    draw_conical_thatch_roof(cv, cx, 10, 30, rx_eave=29, ramp="straw", accent_ramp="foliage", tiers=2, seed=181)

    # Hanging Vine Rope Ladder (`x=42..54, y=45..90`)
    for ly in range(45, 90):
        sway = int(round(1.2 * math.sin((ly - 45) * 0.14)))
        lx, rx = 43 + sway, 52 + sway
        # Drop shadow of ladder onto bark
        cv.px(lx + 1, ly + 1, c("darkwood", 0))
        cv.px(rx + 1, ly + 1, c("darkwood", 0))
        # Twisted green-vine side ropes
        cv.px(lx, ly, c("foliage", 4 if ly % 2 else 3))
        cv.px(rx, ly, c("foliage", 3 if ly % 2 else 2))
        if (ly - 45) % 5 == 0 and ly < 88:
            cv.hline(lx, rx + 1, ly, c("cedar", 5))
            cv.hline(lx, rx + 1, ly + 1, c("wood", 1))
    return cv


# ---------------------------------------------------------------------------
# PART C — 6 Tribal Palisades, Gates & Bridges (`type="structure"`)
# ---------------------------------------------------------------------------

def build_log_palisade_h() -> Canvas:
    """16. ph-f18-str-log-palisade-h (4x3 = 64x48): horizontal sharpened-log tribal palisade + vine lashings + skull spikes."""
    cv = Canvas(4, 3)
    cv.rect(0, 39, 64, 44, c("asphalt", 0))

    # Row of 10 thick bark logs (`w=6..7px`) spanning full x=0..64 for seamless horizontal chaining
    heights = [7, 10, 6, 9, 5, 10, 7, 9, 6, 8]
    for i in range(10):
        x0 = i * 6 + (2 if i >= 5 else 0)
        w = 7 if i in (4, 9) else 6
        draw_log_post_v(cv, x0, heights[i], 42, w=w, ramp="wood", pointed_top=True, seed=200 + i * 7)
        # Red-ochre tribal war-paint chevrons on alternating stakes
        if i % 2 == 1:
            cv.hline(x0 + 1, x0 + w - 1, 24, c("red", 4))
            cv.hline(x0 + 1, x0 + w - 1, 25, c("red", 2))

    # Horizontal cross-poles + green jungle vine lashings (`y=19..22` and `y=32..35`)
    for ry in (19, 32):
        cv.hline(0, 64, ry, c("cedar", 4))
        cv.hline(0, 64, ry + 1, c("wood", 2))
        cv.hline(0, 64, ry + 2, c("darkwood", 0))
        for lx in range(1, 64, 6):
            draw_vine_lashing(cv, lx, ry - 1, 4, 4, ramp="foliage")

    # Forward-angled brace stakes & 2 small beast skulls impaled on spikes
    for bx in (12, 46):
        draw_thick_curve(cv, [(bx, 28), (bx + 2, 44)], 1.8, 1.4, "wood", 0, 3, 5, 14)
    draw_horned_skull(cv, 21, 13, scale=1, horn_span=4, war_paint=True)
    draw_horned_skull(cv, 51, 14, scale=1, horn_span=4, war_paint=False)
    return cv


def build_log_palisade_v() -> Canvas:
    """17. ph-f18-str-log-palisade-v (2x4 = 32x64): vertical 3/4 timber palisade wall."""
    cv = Canvas(2, 4)
    # East-side ground contact shadow
    cv.rect(20, 4, 26, 64, c("asphalt", 0))

    # Staggered vertical march of overlapping 3/4 sharpened logs from north (`y=0`) to south (`y=63`)
    for step in range(7):
        y_top = step * 8
        y_bot = min(64, y_top + 18)
        # Back-left & front-right paired logs forming a thick 16px palisade wall
        draw_log_post_v(cv, 6, y_top, y_bot, w=8, ramp="wood", pointed_top=True, seed=300 + step)
        draw_log_post_v(cv, 13, min(60, y_top + 3), min(64, y_bot + 2), w=8, ramp="cedar", pointed_top=True, seed=330 + step)
        # Vine lashing binding each tier
        draw_vine_lashing(cv, 7, min(60, y_top + 10), 13, 3, ramp="foliage")

    # Small tribal skull trophy mounted on mid-wall stake
    draw_horned_skull(cv, 14, 30, scale=1, horn_span=4, war_paint=True)
    return cv


def build_mammoth_rib_gate() -> Canvas:
    """18. ph-f18-str-mammoth-rib-gate (6x4 = 96x64): twin log towers + giant ivory tusks & horned skull arch (center 2 cols passable)."""
    cv = Canvas(6, 4)

    # Contact shadows ONLY under left tower (`cols 0..1: x=2..31`) and right tower (`cols 4..5: x=64..94`)
    # leaving center 2 cols (`x=32..63, y=28..63`) open walkable gateway!
    cv.ellipse_fill(17, 58, 14, 5, c("asphalt", 0))
    cv.ellipse_fill(79, 58, 14, 5, c("asphalt", 0))

    # Left & Right Lashed Log Bastion Towers (`x=3..31` and `x=65..93`, `y=16..59`)
    for tx0 in (3, 65):
        # Stone plinth base
        cv.outline_box(tx0, 51, tx0 + 28, 59, c("stone", 3), c("stone", 0), hi=c("stone", 5), sh=c("stone", 1))
        # 5 upright sharpened logs forming tower bastion
        for i in range(5):
            ly0 = 15 + (i % 2) * 3
            draw_log_post_v(cv, tx0 + 1 + i * 5, ly0, 53, w=6, ramp="wood", pointed_top=True, seed=400 + tx0 + i)
        # Horizontal log beams + green vine lashings
        for ry in (27, 43):
            cv.hline(tx0 + 1, tx0 + 27, ry, c("cedar", 5))
            cv.hline(tx0 + 1, tx0 + 27, ry + 1, c("wood", 2))
            draw_vine_lashing(cv, tx0 + 3, ry - 1, 5, 4)
            draw_vine_lashing(cv, tx0 + 19, ry - 1, 5, 4)
        # Red-ochre war paint hide banner hanging on front of each tower
        cv.outline_box(tx0 + 9, 30, tx0 + 19, 46, c("cha", 4), c("darkwood", 0), hi=c("cream", 4))
        cv.hline(tx0 + 11, tx0 + 17, 34, c("red", 4))
        cv.hline(tx0 + 12, tx0 + 16, 37, c("red", 3))
        cv.px(tx0 + 14, 40, c("cream", 5))

    # Overhead Giant Ivory Mammoth Tusks & Rib Cross-Beams bridging `cols 2..3` (`y=2..27`)!
    draw_thick_curve(cv, [(22, 26), (34, 8), (48, 5)], 3.4, 1.6, "cream", 0, 4, 6, 30)
    draw_thick_curve(cv, [(74, 26), (62, 8), (48, 5)], 3.4, 1.6, "cream", 0, 4, 6, 30)
    draw_thick_curve(cv, [(26, 29), (48, 16), (70, 29)], 2.4, 2.4, "cream", 0, 3, 5, 32)
    # Red war-paint bands & hanging bone teeth along upper arch (`y <= 27`)
    for bx in (35, 41, 55, 61):
        cv.rect(bx - 1, 12, bx + 2, 17, c("red", 3))
        cv.vline(bx, 20, 25, c("cream", 5))

    # Giant Horned Chieftain Skull crowning the center of the gate (`cx=48, cy=14`)
    draw_horned_skull(cv, 48, 14, scale=2, horn_span=12, war_paint=True, spirit_eyes=False)
    return cv


def build_megalith_wall_h() -> Canvas:
    """19. ph-f18-str-megalith-wall-h (4x3 = 64x48): cyclopean mossy standing boulders & dolmen capstone."""
    cv = Canvas(4, 3)
    cv.rect(1, 39, 63, 45, c("asphalt", 0))

    # Helper for faceted 3/4 cyclopean standing boulder (`stone` + `moss`)
    def draw_megalith(x0: int, y0: int, x1: int, y1: int, seed: int) -> None:
        top_h = max(6, (y1 - y0) // 3)
        for y in range(y0, y1):
            in_top = max(0, (y0 + 5 - y))
            lx = x0 + in_top + (h2(y // 4, 1, seed) % 2)
            rx = x1 - in_top - (h2(y // 4, 2, seed + 5) % 2)
            for x in range(lx, rx):
                if x in (lx, rx - 1) or y in (y0, y1 - 1):
                    cv.px(x, y, c("stone", 0))
                elif y < y0 + top_h:
                    # 3/4 sunlit top facet of standing boulder
                    cv.px(x, y, c("stone", 6 if x < (lx + rx) // 2 else 5))
                elif y == y0 + top_h:
                    cv.px(x, y, c("stone", 6 if x < (lx + rx) // 2 else 4))
                else:
                    # Front weathered stone face with strata crack
                    nx = (x - lx) / max(1.0, float(rx - lx))
                    n = h2(x // 2, y // 2, seed + 9)
                    if (y - y0) == (y1 - y0) * 2 // 3 and n < 50:
                        cv.px(x, y, c("stone", 1))
                    elif nx < 0.42:
                        cv.px(x, y, c("stone", 4 if n < 60 else 3))
                    elif nx < 0.75:
                        cv.px(x, y, c("stone", 3 if n < 55 else 2))
                    else:
                        cv.px(x, y, c("stone", 1))

    # Chink rubble stones between standing boulders
    for cx0 in (21, 43):
        cv.ellipse_fill(cx0, 35, 5, 7, c("stone", 2))
        cv.ellipse_fill(cx0, 26, 4, 5, c("stone", 3))

    # Three massive standing menhir boulders spanning 64px
    draw_megalith(1, 11, 22, 43, seed=501)
    draw_megalith(21, 13, 43, 43, seed=517)
    draw_megalith(42, 9, 63, 43, seed=533)

    # Heavy horizontal Dolmen Capstone slab bridging left & middle menhirs (`x=3..41, y=4..15`)
    draw_megalith(3, 4, 41, 16, seed=547)
    cv.hline(6, 39, 16, c("stone", 1))  # Cast shadow of capstone onto pillars

    # Velvety Moss Cushions draped across boulder tops + ancient spiral carving!
    for mx, my, rx, ry in ((14, 7, 7, 3), (30, 8, 6, 3), (52, 12, 7, 4), (40, 39, 5, 2)):
        cv.ellipse_fill(mx, my + 1, rx, ry, c("moss", 1))
        cv.ellipse_fill(mx, my, max(2, rx - 1), max(1, ry - 1), c("moss", 3))
        cv.hline(mx - rx // 2, mx + 1, my - 1, c("moss", 5))
    draw_ochre_spiral(cv, 31, 29, rad=4, ramp="stone")
    return cv


def build_vine_log_bridge_h() -> Canvas:
    """20. ph-f18-str-vine-log-bridge-h (6x3 = 96x48): twin giant felled tree trunks lashed with jungle lianas."""
    cv = Canvas(6, 3)

    # Drop shadow along underside of logs (`y=36..41`)
    cv.rect(0, 36, 96, 41, c("asphalt", 0))

    # Stone & stake bank abutments at left (`x=0..8`) & right (`x=88..96`)
    for ax in (3, 92):
        cv.ellipse_fill(ax, 15, 4, 4, c("stone", 3))
        cv.ellipse_fill(ax, 33, 4, 4, c("stone", 3))

    # Twin Giant Felled Tree Trunks spanning `x=0..96` + split-log cross-planks (`y=13..36`)
    # North carrier trunk (`y=13..22`) & South carrier trunk (`y=26..36`)
    for ty0 in (13, 26):
        for y in range(ty0, ty0 + 10):
            dy = y - ty0
            for x in range(96):
                bark = h2(x // 3, dy, 601 + ty0)
                if dy in (0, 9):
                    col = c("darkwood", 0)
                elif dy in (1, 2):
                    col = c("wood", 5 if bark < 45 else 4)
                elif dy < 6:
                    col = c("wood", 3 if bark < 65 else 4)
                else:
                    col = c("wood", 1 if dy == 8 else 2)
                cv.px(x, y, col)

    # Walkable adze-hewn cross-deck planks lashed across the twin trunks (`y=15..34`)
    for px0 in range(2, 95, 6):
        plank_hi = (px0 // 6) % 2 == 0
        for x in range(px0, min(96, px0 + 5)):
            for y in range(15, 34):
                if x == px0:
                    col = c("cedar", 5 if y < 26 else 4)
                elif x == px0 + 4:
                    col = c("wood", 1)
                else:
                    col = c("cedar", 4 if plank_hi else 3) if y < 29 else c("wood", 3)
                cv.px(x, y, col)
        # Continuous green liana binding cord along north & south edges of deck!
        draw_vine_lashing(cv, px0, 14, 5, 3, ramp="foliage")
        draw_vine_lashing(cv, px0, 31, 5, 3, ramp="foliage")

    # North (`y=2..15`) & South (`y=29..45`) Upright Log Rail Posts + Sagging Jungle Liana Handrails!
    post_xs = [6, 26, 48, 70, 90]
    # North handrail (drawn behind deck front)
    for i in range(len(post_xs) - 1):
        xa, xb = post_xs[i], post_xs[i + 1]
        draw_thick_curve(cv, [(xa + 2, 5), ((xa + xb) // 2, 10), (xb + 2, 5)], 1.4, 1.4, "foliage", 0, 3, 5, 22)
    for px0 in post_xs:
        draw_log_post_v(cv, px0, 3, 16, w=4, ramp="wood", pointed_top=False, seed=640 + px0)
        draw_vine_lashing(cv, px0, 5, 4, 3, ramp="foliage")

    # South handrail + dangling leafy liana tendrils in foreground!
    for i in range(len(post_xs) - 1):
        xa, xb = post_xs[i], post_xs[i + 1]
        mid = (xa + xb) // 2
        draw_thick_curve(cv, [(xa + 2, 31), (mid, 37), (xb + 2, 31)], 1.5, 1.5, "foliage", 0, 3, 5, 22)
        # Hanging jungle vine tendril beneath mid-span
        for dy in range(6):
            cv.px(mid + (dy % 2), 38 + dy, c("foliage", 4 if dy < 3 else 2))
    for px0 in post_xs:
        draw_log_post_v(cv, px0, 28, 43, w=4, ramp="wood", pointed_top=False, seed=660 + px0)
        draw_vine_lashing(cv, px0, 30, 4, 3, ramp="foliage")
    return cv


def build_bone_thorn_barricade() -> Canvas:
    """21. ph-f18-str-bone-thorn-barricade (3x2 = 48x32): crossed giant dinosaur ribs & thorny darkwood branches."""
    cv = Canvas(3, 2)
    cv.ellipse_fill(25, 27, 21, 4, c("asphalt", 0))

    # Heavy gnarled darkwood base beam (`x=4..44, y=20..27`)
    cv.outline_box(5, 21, 43, 27, c("darkwood", 3), c("darkwood", 0), hi=c("wood", 4), sh=c("darkwood", 1))

    # Intertwined thorny bramble branches (`darkwood` + sharp `moss`/`cedar` thorns)
    brambles = [
        [(3, 25), (16, 13), (32, 22), (45, 10)],
        [(4, 12), (20, 23), (35, 12), (45, 24)],
        [(10, 27), (24, 9), (39, 27)],
    ]
    for pts in brambles:
        draw_thick_curve(cv, pts, 1.5, 1.0, "darkwood", 0, 3, 5, 28)
    for tx, ty in ((9, 17), (15, 11), (23, 15), (30, 11), (37, 16), (42, 12), (13, 22), (34, 21)):
        cv.px(tx, ty, c("moss", 4))
        cv.px(tx + 1, ty - 1, c("cream", 4))

    # Giant Crossed Dinosaur Ribs jutting upward & forward (`cream` + red-ochre warning stripes)
    ribs = [
        ([(6, 28), (13, 14), (20, 3)], False),
        ([(19, 28), (13, 15), (5, 5)], True),
        ([(18, 28), (25, 13), (32, 2)], True),
        ([(31, 28), (24, 14), (17, 4)], False),
        ([(29, 28), (36, 14), (43, 3)], False),
        ([(42, 28), (35, 15), (28, 5)], True),
    ]
    for pts, paint in ribs:
        draw_thick_curve(cv, pts, 2.3, 0.7, "cream", 0, 4, 6, 24)
        if paint:
            mx = int((pts[0][0] + pts[2][0]) / 2)
            my = int((pts[0][1] + pts[2][1]) / 2)
            cv.rect(mx - 1, my - 1, mx + 2, my + 1, c("red", 3))

    # Vine & sinew lashings at X-crossings
    for lx in (11, 23, 34):
        draw_vine_lashing(cv, lx, 15, 4, 3, ramp="foliage")
    return cv


# ---------------------------------------------------------------------------
# Assemble, Verify & Publish All 21 Prehistoric Pieces
# ---------------------------------------------------------------------------

def build_all() -> list[dict]:
    _ = TRANSPARENT
    return [
        # Part A — 6 Seamless 4x4 Ground Terrains
        {
            "id": "ph-f18-ter-savanna-earth",
            "name": "원시 사바나 황토 대지",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["prehistoric", "terrain", "savanna", "earth", "ground"],
            "description": "원시 사바나 햇볕에 다져진 황토 대지 심리스 지형(4x4)",
            "canvas": build_ter_savanna_earth(),
        },
        {
            "id": "ph-f18-ter-tar-swamp",
            "name": "원시 늪지 검은 타르 수면",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "passage": "blocked",
            "tags": ["prehistoric", "terrain", "tar", "swamp", "water", "blocked"],
            "description": "가스 기포가 올라오는 원시 늪지 검은 타르 수면(통행 불가, 4x4)",
            "canvas": build_ter_tar_swamp(),
        },
        {
            "id": "ph-f18-ter-jungle-fern-turf",
            "name": "원시 양치식물 정글 초지",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["prehistoric", "terrain", "jungle", "fern", "turf", "grass"],
            "description": "양치식물 로제트가 우거진 원시 정글 초지 심리스 지형(4x4)",
            "canvas": build_ter_jungle_fern_turf(),
        },
        {
            "id": "ph-f18-ter-trampled-trail",
            "name": "공룡 발자국 다진 흙길",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["prehistoric", "terrain", "trail", "dinosaur", "footprints", "road"],
            "description": "수각류 공룡 발자국이 찍힌 다진 황토 모래 흙길 심리스 지형(4x4)",
            "canvas": build_ter_trampled_trail(),
        },
        {
            "id": "ph-f18-ter-volcanic-basalt",
            "name": "화산 지대 현무암 암반",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["prehistoric", "terrain", "volcanic", "basalt", "rock"],
            "description": "다각형 주상절리 균열이 난 화산 지대 현무암 암반 바닥(4x4)",
            "canvas": build_ter_volcanic_basalt(),
        },
        {
            "id": "ph-f18-ter-cave-ochre-floor",
            "name": "동굴 주거지 적토 바닥",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["prehistoric", "terrain", "cave", "ochre", "sandstone", "floor"],
            "description": "붉은 황토 안료가 스민 매끄러운 동굴 사암 적토 바닥(4x4)",
            "canvas": build_ter_cave_ochre_floor(),
        },

        # Part B — 9 Stone-Age / Tribal Buildings
        {
            "id": "ph-f18-bld-mammoth-chieftain-lodge",
            "name": "매머드 엄니 족장 대움집",
            "type": "building",
            "w": 8,
            "h": 6,
            "passage": "blocked",
            "tags": ["prehistoric", "building", "mammoth", "chieftain", "lodge", "tribal"],
            "description": "거대 매머드 상아 엄니 골조 위에 꿰맨 가죽과 붉은 나선 문양·두개골 장식을 올린 족장 대움집",
            "canvas": build_mammoth_chieftain_lodge(),
        },
        {
            "id": "ph-f18-bld-cliff-cave-dwelling",
            "name": "절벽 동굴 부족 거처",
            "type": "building",
            "w": 7,
            "h": 6,
            "passage": "blocked",
            "tags": ["prehistoric", "building", "cliff", "cave", "dwelling", "ochre"],
            "description": "이끼 낀 사암 단층 절벽과 붉은 손바닥 암각화·공룡뼈 가죽 차양이 달린 동굴 부족 거처",
            "canvas": build_cliff_cave_dwelling(),
        },
        {
            "id": "ph-f18-bld-swamp-stilt-hut",
            "name": "원시 습지 수상 고상가옥",
            "type": "building",
            "w": 6,
            "h": 6,
            "passage": "blocked",
            "tags": ["prehistoric", "building", "swamp", "stilt-hut", "thatch"],
            "description": "야자 초가지붕과 엮은 대나무 벽·덩굴 결속 통나무 기둥 및 전면 경사로가 있는 원시 습지 고상가옥",
            "canvas": build_swamp_stilt_hut(),
        },
        {
            "id": "ph-f18-bld-flint-knapper-hut",
            "name": "부싯돌·흑요석 석기 공방",
            "type": "building",
            "w": 6,
            "h": 5,
            "passage": "blocked",
            "tags": ["prehistoric", "building", "flint", "obsidian", "workshop", "craft"],
            "description": "거친 돌담 초가 움집과 흑요석 원석·사슴뿔 망치가 놓인 야외 타제석기 작업 포치 공방",
            "canvas": build_flint_knapper_hut(),
        },
        {
            "id": "ph-f18-bld-shaman-totem-sanctum",
            "name": "대주술사 뼈토템 성소",
            "type": "building",
            "w": 7,
            "h": 6,
            "passage": "blocked",
            "tags": ["prehistoric", "building", "shaman", "totem", "sanctum", "skull"],
            "description": "뿔 달린 공룡 두개골과 청록 영혼 깃털 토템·연기 피어오르는 제단 화로가 있는 대주술사 성소",
            "canvas": build_shaman_totem_sanctum(),
        },
        {
            "id": "ph-f18-bld-dino-hatchery-hut",
            "name": "공룡알 부화 사육 움집",
            "type": "building",
            "w": 6,
            "h": 5,
            "passage": "blocked",
            "tags": ["prehistoric", "building", "dinosaur", "hatchery", "eggs", "nest"],
            "description": "따뜻한 황토 흙벽·양치식물 지붕 움집과 점박이 공룡알 3개가 담긴 울타리 부화 둥지",
            "canvas": build_dino_hatchery_hut(),
        },
        {
            "id": "ph-f18-bld-mud-thatch-granary",
            "name": "원시 토담 곡물·건육 창고",
            "type": "building",
            "w": 5,
            "h": 5,
            "passage": "blocked",
            "tags": ["prehistoric", "building", "granary", "storage", "thatch", "mud"],
            "description": "쥐막이 돌판 통나무 다리 위에 세운 원통형 토담·건육 건조대·두꺼운 원추 초가지붕 창고",
            "canvas": build_mud_thatch_granary(),
        },
        {
            "id": "ph-f18-bld-obsidian-fire-pit-shed",
            "name": "화산석 불씨 보존 화덕막",
            "type": "building",
            "w": 6,
            "h": 5,
            "passage": "blocked",
            "tags": ["prehistoric", "building", "obsidian", "fire-pit", "hearth", "basalt"],
            "description": "현무암·흑요석 돌담과 가죽 지붕 아래 붉은 용암 불씨 화덕이 타오르는 불씨 보존 막사",
            "canvas": build_obsidian_fire_pit_shed(),
        },
        {
            "id": "ph-f18-bld-canopy-watch-hut",
            "name": "거목 위 망루 초소 움집",
            "type": "building",
            "w": 6,
            "h": 6,
            "passage": "blocked",
            "tags": ["prehistoric", "building", "canopy", "watchtower", "treehouse", "tribal"],
            "description": "판근 거목 줄기 위 통나무 전망대·초가 초소와 덩굴 밧줄 사다리가 늘어진 정글 망루 움집",
            "canvas": build_canopy_watch_hut(),
        },

        # Part C — 6 Tribal Palisades, Gates & Bridges
        {
            "id": "ph-f18-str-log-palisade-h",
            "name": "뾰족 통나무 부족 방책 가로",
            "type": "structure",
            "w": 4,
            "h": 3,
            "passage": "blocked",
            "tags": ["prehistoric", "structure", "palisade", "wall", "horizontal", "tribal"],
            "description": "덩굴로 결속한 뾰족 통나무 말뚝과 짐승 두개골 창끝이 꽂힌 부족 가로 방책",
            "canvas": build_log_palisade_h(),
        },
        {
            "id": "ph-f18-str-log-palisade-v",
            "name": "뾰족 통나무 부족 방책 세로",
            "type": "structure",
            "w": 2,
            "h": 4,
            "passage": "blocked",
            "tags": ["prehistoric", "structure", "palisade", "wall", "vertical", "tribal"],
            "description": "덩굴 결속 뾰족 통나무 말뚝이 남북으로 이어지는 부족 세로 방책",
            "canvas": build_log_palisade_v(),
        },
        {
            "id": "ph-f18-str-mammoth-rib-gate",
            "name": "매머드 갈비뼈 부족 대문",
            "type": "structure",
            "w": 6,
            "h": 4,
            "block": [[0, 2], [1, 2], [4, 2], [5, 2], [0, 3], [1, 3], [4, 3], [5, 3]],
            "tags": ["prehistoric", "structure", "gate", "mammoth", "skull", "tribal"],
            "description": "쌍둥이 통나무 망루 사이를 거대 매머드 상아와 뿔 두개골 아치로 이은 부족 대문(중앙 2칸 통행 가능)",
            "canvas": build_mammoth_rib_gate(),
        },
        {
            "id": "ph-f18-str-megalith-wall-h",
            "name": "거석 고인돌 석벽 가로",
            "type": "structure",
            "w": 4,
            "h": 3,
            "passage": "blocked",
            "tags": ["prehistoric", "structure", "megalith", "dolmen", "stone-wall"],
            "description": "이끼 덮인 선돌과 고인돌 덮개돌·나선 암각화가 새겨진 거석 석벽 가로",
            "canvas": build_megalith_wall_h(),
        },
        {
            "id": "ph-f18-str-vine-log-bridge-h",
            "name": "통나무 덩굴 다리 가로",
            "type": "structure",
            "w": 6,
            "h": 3,
            "block": [[x, 0] for x in range(6)] + [[x, 2] for x in range(6)],
            "tags": ["prehistoric", "structure", "bridge", "log", "vine", "horizontal"],
            "description": "거대 통나무 두 그루와 정글 덩굴 난간을 엮어 만든 원시 통나무 덩굴 다리 가로",
            "canvas": build_vine_log_bridge_h(),
        },
        {
            "id": "ph-f18-str-bone-thorn-barricade",
            "name": "공룡뼈 가시 바리케이드",
            "type": "structure",
            "w": 3,
            "h": 2,
            "passage": "blocked",
            "tags": ["prehistoric", "structure", "barricade", "bone", "thorns", "tribal"],
            "description": "거대 공룡 갈비뼈 창끝과 가시 덤불 가지를 X자로 결속한 원시 방어 바리케이드",
            "canvas": build_bone_thorn_barricade(),
        },
    ]


if __name__ == "__main__":
    built = build_all()
    verify_and_publish("a14", "prehistoric", built)
