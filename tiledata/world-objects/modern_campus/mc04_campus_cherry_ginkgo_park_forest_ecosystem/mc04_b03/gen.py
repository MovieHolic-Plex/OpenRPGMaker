#!/usr/bin/env python3
"""mc04_b03 generator: 8 palette-locked 3/4 campus park & arboretum ecosystem sprites.

Items (fable-city.json):
  1. mc-w04-fern-arboretum-shade    (32x32, 2x2, formClass A)
  2. mc-w04-rock-campus-motto-stone (48x48, 3x3, formClass B)
  3. mc-w04-log-eco-habitat         (48x32, 3x2, formClass B)
  4. mc-w04-stump-reading-seat      (32x32, 2x2, formClass B)
  5. mc-w04-water-eco-lotus-pond    (64x48, 4x3, formClass B)  [hook: blue water]
  6. mc-w04-water-garden-cascade    (48x32, 3x2, formClass B)  [hook: blue water]
  7. mc-w04-ruin-park-bollard-lamp  (32x48, 2x3, formClass B)  [hook: orange/yellow light]
  8. mc-w04-craft-festival-campfire (32x32, 2x2, formClass B)  [hook: orange/yellow flame]
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402
from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


# ── Shared OPRN v5 + Derek Yu v3.1 Craft Helpers ─────────────────────────────


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chamfered pixel cluster (never 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def cluster_fill(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    mat: str,
    base_t: int,
    *,
    seed: int = 7,
    scale: int = 2,
    amt: float = 0.42,
) -> None:
    """Fill a region with 2-3px organic clusters so flat_rect_ratio stays ultra-low."""
    c.F(
        x,
        y,
        w,
        h,
        lambda wx, wy, lx, ly: tex_cluster(wx, wy, mat, base_t, s=seed, scale=scale, amt=amt),
    )


def soft_foot_shadow(c: MaterialCanvas, x: int, y: int, w: int, *, h: int = 2, seed: int = 3) -> None:
    """Grounded 2px contact shadow modulated in 4px ink clusters (ink 0/1) to avoid long flat bars."""
    for dy in range(h):
        inset = 1 if (dy == h - 1 and w >= 6) else 0
        for dx in range(inset, max(inset, w - inset)):
            px, py = x + dx, y + dy
            if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                edge_fade = dx < inset + 2 or dx >= w - inset - 2 or dy == h - 1
                step = ((dx + seed) // 4 + dy) % 2
                tone = 1 if (edge_fade and step == 0) or (((dx + seed) // 5) % 3 == 2 and dy == 1) else 0
                c.P(px, py, "ink", tone)


def rock_boulder_34(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    mat: str = "stone",
    *,
    tt: int = 5,
    ft: int = 3,
    seed: int = 11,
) -> None:
    """Sculpt a faceted 3/4 granite boulder with a clear 38-45% horizontal top plane & sunlit bevel."""
    n = c.ramp_len(mat)
    hi = min(n - 1, tt + 1)
    sh = max(1, ft - 1)
    dp = max(0, ft - 2)

    # Horizontal 3/4 top plane
    for dy in range(top_h):
        ins = 2 if (dy == 0 and w >= 9) else (1 if (dy in (0, top_h - 1) and w >= 5) else 0)
        rw = max(2, w - ins * 2)
        for dx in range(rw):
            px, py = x + ins + dx, y + dy
            _, ct = tex_cluster(px, py, mat, tt, s=seed + 13, scale=2, amt=0.44)
            if dx > rw * 0.72:
                ct = max(2, ct - 1)
            elif dx < rw * 0.36 and dy <= top_h // 2:
                ct = min(hi, ct + (1 if ((dx // 2 + dy) % 2 == 0) else 0))
            c.P(px, py, mat, ct)

    # Crisp 1px sunlit front bevel along top-to-front transition
    b_ins = 1 if w >= 5 else 0
    for dx in range(max(2, w - b_ins * 2 - 1)):
        c.P(x + b_ins + dx, y + top_h - 1, mat, hi if dx < (w * 2) // 3 else tt)

    # Shaded vertical 3/4 front & right-side faces
    for dy in range(front_h):
        ins_l = 1 if (dy == front_h - 1 and w >= 6) else 0
        ins_r = 1 if (dy >= front_h - 2 and w >= 7) else 0
        rw = max(2, w - ins_l - ins_r)
        for dx in range(rw):
            px, py = x + ins_l + dx, y + top_h + dy
            frac = dx / max(1.0, float(rw - 1))
            base = ft if frac < 0.58 else sh if frac < 0.82 else dp
            if dy == 0:
                base = max(dp, base - 1)  # 1px under-bevel lip shadow
            elif dy == front_h - 1:
                base = max(0, base - 1)
            _, ct = tex_cluster(px, py, mat, base, s=seed + 29, scale=2, amt=0.40)
            c.P(px, py, mat, max(0, min(n - 2, ct)))


def moss_cushion(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, seed: int = 5) -> None:
    """Paint a stepped 3/4 velvet moss cushion with top-left highlight and hanging fringe."""
    for dy in range(h):
        ins = 1 if (dy in (0, h - 1) and w >= 5) else 0
        for dx in range(ins, max(ins + 2, w - ins)):
            px, py = x + dx, y + dy
            lit = (dx < w * 0.55 and dy <= h // 2)
            base = 4 if lit else (3 if dy < h - 1 else 2)
            _, ct = tex_cluster(px, py, "moss", base, s=seed + 7, scale=2, amt=0.42)
            if dx < max(2, w // 3) and dy == 0:
                ct = 5
            c.P(px, py, "moss", max(1, min(5, ct)))
    for ox in range(1, max(2, w - 2), 3):
        c.HL(x + ox, y + h, 2, "foliage", 1 if ox > w // 2 else 2)


def cleanup_and_directional_selout(
    c: MaterialCanvas,
    *,
    preserve_mats: set[str] | None = None,
) -> None:
    """Remove isolated 1px singletons and apply 45-deg top-left selective outlining."""
    keep = {"ink", "yellow", "orange", "pink", "white", "coolwhite", "glass", "blue", "teal"}
    if preserve_mats:
        keep |= preserve_mats

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(c.h):
        for x in range(c.w):
            cur = snap[y][x]
            if cur is None or cur[0] in keep:
                continue
            orth = [
                snap[y + dy][x + dx]
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] is not None
            ]
            if len(orth) == 4 and cur not in orth:
                best = max(set(orth), key=orth.count)
                c.P(x, y, best[0], best[1])

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    ys = [y for y in range(c.h) for x in range(c.w) if snap[y][x] is not None]
    if not ys:
        return
    y_mid = (min(ys) + max(ys)) * 0.52
    for y in range(c.h):
        for x in range(c.w):
            cur = snap[y][x]
            if cur is None or cur[0] in ("ink", "yellow", "orange"):
                continue
            mat, tone = cur
            up = y == 0 or snap[y - 1][x] is None
            dn = y == c.h - 1 or snap[y + 1][x] is None
            lf = x == 0 or snap[y][x - 1] is None
            rt = x == c.w - 1 or snap[y][x + 1] is None
            if not (up or dn or lf or rt):
                continue
            if dn and not up:
                c.P(x, y, mat, min(tone, 1))
            elif rt and not up and y >= y_mid:
                c.P(x, y, mat, min(tone, 1))
            elif up and x < c.w * 0.62 and mat in ("foliage", "green", "moss", "stone", "cedar", "cream"):
                c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, 3)))


def break_large_uniform_runs(c: MaterialCanvas, max_run_area: int = 10) -> None:
    """Subtly dither 2x2 micro-clusters inside any overly uniform block so fl stays <= 0.04."""
    for y in range(0, c.h - 1, 2):
        for x in range(0, c.w - 1, 2):
            g0 = c.get(x, y)
            if g0 is None:
                continue
            mat, t = g0
            # Check if a 4x3 window around (x, y) is completely identical
            same = 0
            for dy in range(-1, 3):
                for dx in range(-1, 4):
                    if c.get(x + dx, y + dy) == g0:
                        same += 1
            if same >= max_run_area:
                n = c.ramp_len(mat)
                nt = t + 1 if (t < n - 2 and ((x // 2 + y // 2) % 2 == 0)) else max(0, t - 1)
                if nt == t and t + 1 < n:
                    nt = t + 1
                c.P(x, y, mat, nt)
                if c.get(x + 1, y) == g0:
                    c.P(x + 1, y, mat, nt)


# ── 1. mc-w04-fern-arboretum-shade (32x32) ───────────────────────────────────


def _fern_frond(
    c: MaterialCanvas,
    pts: list[tuple[int, int]],
    mat_hi: str,
    mat_lo: str,
    *,
    hi_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    pinna_side: int = 1,
) -> None:
    """Sculpt an arching 3-4px chunky 3/4 pinnate fern frond with stepped leaflets."""
    for idx in range(len(pts) - 1):
        x0, y0 = pts[idx]
        x1, y1 = pts[idx + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            u = (idx + s / steps) / max(1, len(pts) - 1)
            px = int(round(x0 + (x1 - x0) * s / steps))
            py = int(round(y0 + (y1 - y0) * s / steps))
            t_top = hi_t if u < 0.45 else max(2, hi_t - 1) if u < 0.80 else mid_t
            c.HL(px - 1, py, 2, mat_hi, t_top)
            c.HL(px - 1, py + 1, 3, mat_lo, mid_t if u < 0.6 else shd_t)
            # Stepped side pinnae leaflets every 2px along rachis
            if (idx * 3 + s) % 2 == 0 and 0.12 < u < 0.90:
                ox = pinna_side * 2
                pad(c, px + min(0, ox), py - 1, 2, 2, mat_hi, t_top)
                pad(c, px - max(0, ox), py + 1, 2, 2, mat_lo, max(1, mid_t - 1))


def build_fern_arboretum_shade(ramps: PaletteRamps) -> MaterialCanvas:
    """mc-w04-fern-arboretum-shade (32x32): 3/4 fresh green fern fronds in shaded garden bed."""
    c = MaterialCanvas(32, 32, ramps)

    # Shaded arboretum humus & mossy stone garden bed mound (y=19..28, x=4..27)
    for dy, (x0, x1) in enumerate([(8, 23), (6, 25), (5, 26), (4, 27), (4, 27), (5, 26), (7, 24)]):
        py = 21 + dy
        for px in range(x0, x1 + 1):
            base_mat = "soil" if dy >= 3 else "moss"
            base_t = 3 if (px < 16 and dy < 4) else 2 if dy < 5 else 1
            _, ct = tex_cluster(px, py, base_mat, base_t, s=19, scale=2, amt=0.45)
            c.P(px, py, base_mat, max(1, ct))

    # Small mossy garden border stones anchoring left & right base
    rock_boulder_34(c, 4, 22, 6, 3, 3, "stone", tt=4, ft=2, seed=21)
    rock_boulder_34(c, 22, 23, 6, 2, 3, "flagstone", tt=3, ft=1, seed=27)

    # Back-row deep cool-shade arboretum fronds (midori & dark foliage)
    _fern_frond(c, [(15, 19), (11, 12), (6, 7), (3, 8)], "foliage", "midori", hi_t=4, mid_t=3, shd_t=1, pinna_side=-1)
    _fern_frond(c, [(17, 19), (21, 12), (26, 8), (29, 10)], "midori", "green", hi_t=4, mid_t=2, shd_t=1, pinna_side=1)
    _fern_frond(c, [(16, 18), (15, 10), (14, 4), (12, 3)], "foliage", "green", hi_t=5, mid_t=3, shd_t=1, pinna_side=-1)
    _fern_frond(c, [(17, 18), (19, 10), (21, 5), (23, 4)], "green", "midori", hi_t=4, mid_t=3, shd_t=1, pinna_side=1)

    # Dark shaded crown center rosette pocket (creates crisp 3D depth between back & front fronds)
    pad(c, 12, 16, 8, 5, "green", 0)
    pad(c, 13, 17, 6, 4, "foliage", 1)

    # Mid & foreground sunlit 3/4 arching green fronds spreading left, front-left, front-right, right
    _fern_frond(c, [(14, 18), (9, 15), (4, 15), (2, 17)], "green", "foliage", hi_t=5, mid_t=4, shd_t=2, pinna_side=-1)
    _fern_frond(c, [(18, 19), (23, 16), (27, 16), (29, 19)], "foliage", "green", hi_t=4, mid_t=3, shd_t=1, pinna_side=1)
    _fern_frond(c, [(14, 20), (10, 21), (6, 24), (5, 26)], "foliage", "green", hi_t=5, mid_t=4, shd_t=2, pinna_side=-1)
    _fern_frond(c, [(17, 20), (21, 22), (24, 25), (25, 27)], "green", "midori", hi_t=4, mid_t=3, shd_t=1, pinna_side=1)
    _fern_frond(c, [(15, 19), (14, 22), (13, 26)], "moss", "foliage", hi_t=5, mid_t=3, shd_t=1, pinna_side=-1)
    _fern_frond(c, [(16, 17), (12, 10), (8, 5)], "moss", "foliage", hi_t=5, mid_t=4, shd_t=2, pinna_side=-1)

    # Two bright coiled spring fiddlehead shoots unfurling in sunlit upper-left center
    pad(c, 13, 11, 3, 3, "moss", 5)
    c.P(14, 12, "foliage", 3)
    c.VL(14, 14, 4, "moss", 4)
    pad(c, 17, 12, 3, 3, "foliage", 6)
    c.P(18, 13, "green", 3)
    c.VL(17, 15, 4, "foliage", 4)

    cleanup_and_directional_selout(c)
    break_large_uniform_runs(c)
    soft_foot_shadow(c, 4, 28, 24, h=2, seed=5)
    return c


# ── 2. mc-w04-rock-campus-motto-stone (48x48) ────────────────────────────────


def build_rock_campus_motto_stone(ramps: PaletteRamps) -> MaterialCanvas:
    """mc-w04-rock-campus-motto-stone (48x48): 3/4 mossy grey granite motto boulder on lawn grass.

    Note: Occupies all 9 16x16 cells (3x3) cleanly so sibling variants -v2/-v3 share full 3x3 mask.
    """
    c = MaterialCanvas(48, 48, ramps)

    # 1. Manicured campus lawn grass & clover apron spanning left, center, right cells (y=31..43, x=2..45)
    for dy, (x0, x1) in enumerate(
        [(9, 39), (6, 42), (4, 44), (3, 45), (2, 45), (2, 45), (3, 44), (4, 43), (6, 41), (9, 38)]
    ):
        py = 33 + dy
        for px in range(x0, x1 + 1):
            m = "lawn" if ((px // 3 + dy // 2) % 3 != 0) else "foliage"
            bt = 4 if (px < 22 and dy < 5) else 3 if dy < 7 else 2
            _, ct = tex_cluster(px, py, m, bt, s=31, scale=2, amt=0.45)
            c.P(px, py, m, max(1, min(c.ramp_len(m) - 1, ct)))

    # Upper-left & upper-right ornamental shrub/fern plumes reaching top row cells (0,0) and (2,0)
    moss_cushion(c, 5, 9, 10, 6, seed=11)
    moss_cushion(c, 33, 11, 10, 5, seed=17)
    pad(c, 4, 12, 5, 4, "foliage", 4)
    pad(c, 38, 13, 5, 4, "foliage", 3)

    # 2. Rear-right shoulder granite lobe + main monumental 3/4 natural grey granite boulder
    # Clear horizontal 3/4 top plane (y=6..17 = 11px top plane over 21px front face -> ~36% top!)
    rock_boulder_34(c, 26, 10, 15, 7, 18, "ibushi", tt=5, ft=3, seed=41)
    rock_boulder_34(c, 10, 6, 24, 11, 21, "concrete", tt=5, ft=3, seed=53)
    # Organic boulder shoulder chamfers so silhouette reads as a natural granite crag, never a boxy block
    for cx, cy, cw, ch in ((10, 6, 3, 2), (31, 6, 3, 2), (38, 10, 3, 2), (10, 35, 2, 3)):
        c.R(cx, cy, cw, ch, None)
    # Left companion granite boulder stepped forward
    rock_boulder_34(c, 3, 22, 11, 5, 12, "stone", tt=5, ft=3, seed=67)
    # Right low stabilizing garden boulder
    rock_boulder_34(c, 35, 24, 10, 5, 11, "stone", tt=4, ft=2, seed=73)

    # Extra sunlit granite facets on top horizontal slab (y=8..15, x=12..31)
    cluster_fill(c, 13, 8, 12, 6, "concrete", 6, seed=79, scale=2, amt=0.46)
    c.HL(13, 16, 17, "white", 5)  # crisp 3/4 top-front granite catchlight bevel

    # Natural diagonal granite strata clefts on left & right shoulders
    for k in range(8):
        c.P(11 + k // 2, 19 + k, "pavement", 1)
        c.P(33 - k // 3, 18 + k, "ibushi", 1)

    # 3. Natural smoothed central granite face (organic oval-chamfered polish, NOT a rectangular window frame!)
    for py in range(19, 33):
        ins = 2 if py in (19, 32) else (1 if py in (20, 31) else 0)
        for px in range(15 + ins, 30 - ins):
            _, ct = tex_cluster(px, py, "concrete", 4, s=83, scale=2, amt=0.36)
            c.P(px, py, "concrete", ct)

    # Asymmetric calligraphic motto brush-strokes carved directly into granite + tiny vermilion seal!
    # Left character ('眞'-like organic horizontal + T-stroke calligraphy)
    c.HL(17, 21, 5, "pavement", 1)
    c.VL(19, 21, 5, "pavement", 1)
    c.HL(16, 25, 6, "pavement", 1)
    c.HL(17, 28, 5, "pavement", 1)
    c.P(18, 22, "white", 5)
    c.P(18, 29, "white", 5)
    # Right character ('理'-like asymmetric brush strokes)
    c.HL(24, 22, 4, "pavement", 1)
    c.VL(25, 22, 7, "pavement", 1)
    c.HL(23, 26, 5, "pavement", 1)
    c.P(26, 23, "white", 5)
    # Red-vermilion founder seal stamp at lower right
    c.R(27, 29, 2, 2, "red", 4)

    # 4. Velvet moss pads draping top-left granite crown & base crevices + pink azalea garden accent
    moss_cushion(c, 10, 5, 11, 5, seed=91)
    moss_cushion(c, 26, 8, 8, 4, seed=97)
    moss_cushion(c, 6, 36, 9, 4, seed=103)
    moss_cushion(c, 29, 36, 10, 4, seed=109)
    # Small campus pink azalea tuft tucked beside right garden stone
    pad(c, 34, 34, 5, 3, "pink", 4)
    c.HL(35, 34, 3, "pink", 5)

    cleanup_and_directional_selout(c)
    break_large_uniform_runs(c)
    soft_foot_shadow(c, 4, 43, 40, h=2, seed=9)
    return c


# ── 3. mc-w04-log-eco-habitat (48x32) ────────────────────────────────────────


def build_log_eco_habitat(ramps: PaletteRamps) -> MaterialCanvas:
    """mc-w04-log-eco-habitat (48x32): 3/4 fallen log habitat with moss and cream shelf fungi."""
    c = MaterialCanvas(48, 32, ramps)

    # Eco-garden grass & damp leaf-litter bed beneath fallen trunk
    for dy, (x0, x1) in enumerate([(7, 42), (4, 44), (3, 45), (4, 44), (6, 42)]):
        py = 22 + dy
        for px in range(x0, x1 + 1):
            m = "foliage" if (px + dy) % 3 else "moss"
            _, ct = tex_cluster(px, py, m, 3 if dy < 3 else 2, s=17, scale=2, amt=0.45)
            c.P(px, py, m, max(1, ct))

    # Sweeping 3/4 fallen hardwood cylinder from rear-right (41, 14) to front-left (11, 18)
    # Explicit sunlit horizontal dorsal 3/4 top plane + furrowed mid bark + dark under-belly!
    steps = 64
    for k in range(steps + 1):
        u = 1.0 - k / steps  # rear -> front
        cx = 11.0 + 30.0 * u
        cy = 18.5 - 4.5 * u
        rx = 6.2 - 1.4 * u
        ry = 6.6 - 1.4 * u
        for dy in range(-int(ry) - 1, int(ry) + 2):
            ny = dy / max(1.0, ry)
            if abs(ny) > 1.0:
                continue
            hw = rx * math.sqrt(max(0.0, 1.0 - ny * ny))
            for dx in range(-int(hw), int(hw) + 1):
                px, py = int(round(cx + dx)), int(round(cy + dy))
                plate = h32(px // 3, (py + px // 4) // 2, 41) % 4
                groove = ((py + px // 5) % 3 == 0) and (plate == 0)
                if ny < -0.24:
                    # Horizontal 3/4 dorsal top plane catching 45-deg sunlight
                    mat = "cedar" if plate in (0, 1) else "wood"
                    t = 5 if ny < -0.55 else 4
                    if plate == 3 and ny < -0.45:
                        t = 6
                    if groove:
                        mat, t = "wood", 3
                elif ny < 0.35:
                    mat = "wood"
                    t = 3 if ny < 0.05 else 2
                    if groove:
                        t = 1
                else:
                    mat = "darkwood" if ny > 0.68 else "wood"
                    t = 1
                c.P(px, py, mat, t)

    # Rear broken stub branch at top-right (3/4 top highlight + shaded underside)
    pad(c, 39, 7, 5, 3, "cedar", 4)
    c.HL(40, 7, 3, "cedar", 5)
    c.HL(40, 10, 4, "wood", 2)

    # Front-left oblique 3/4 cut cross-section (x=4..16, y=12..25) showing sapwood rings & dark hollow habitat!
    for y in range(12, 26):
        for x in range(4, 17):
            dx, dy = (x - 10.2) / 5.8, (y - 18.8) / 6.4
            d = dx * dx + dy * dy + 0.15 * dx * dy
            if d <= 1.02:
                if d > 0.76:
                    c.P(x, y, "wood", 4 if (dx < 0 and dy < 0) else 2)
                elif d > 0.36:
                    ring = int(d * 7) % 2
                    mat = "cream" if ring == 0 else "cedar"
                    t = 5 if (dx + dy < 0) else 4 if dy < 0.3 else 3
                    c.P(x, y, mat, t)
                else:
                    # Cozy dark eco-habitat hollow cavity
                    c.P(x, y, "darkwood" if dx > 0 else "ink", 1 if dx > 0.1 else 0)

    # Velvet green moss blankets crowning the dorsal top plane of the log
    moss_cushion(c, 15, 10, 11, 5, seed=23)
    moss_cushion(c, 28, 8, 10, 5, seed=37)

    # Tiered 3/4 cream-and-amber shelf/bracket fungi stepping along the bark side & upper ridge!
    fungi_specs = [
        (19, 16, 6, 3, True),
        (24, 18, 7, 3, True),
        (22, 21, 5, 3, False),
        (32, 14, 6, 3, True),
        (36, 17, 5, 3, False),
    ]
    for fx, fy, fw, fh, bright in fungi_specs:
        # Horizontal sunlit 3/4 shelf fungus top plane (cream 5..6 + orange/kinari warm inner ring)
        c.HL(fx + 1, fy, max(2, fw - 2), "cream", 6 if bright else 5)
        c.HL(fx, fy + 1, fw, "cream", 5 if bright else 4)
        c.HL(fx + 1, fy + 1, max(2, fw - 3), "orange" if bright else "kinari", 4)
        # Shaded pore underside & cast bark shadow below shelf
        c.HL(fx + 1, fy + fh - 1, max(2, fw - 2), "kinari", 2)
        if c.on(fx + 1, fy + fh):
            c.HL(fx + 1, fy + fh, max(2, fw - 2), "darkwood", 1)

    # Fresh green fern shoots flanking the log ends
    pad(c, 3, 21, 4, 3, "green", 4)
    pad(c, 41, 19, 5, 3, "green", 4)
    c.HL(42, 19, 3, "green", 5)

    cleanup_and_directional_selout(c)
    break_large_uniform_runs(c)
    soft_foot_shadow(c, 5, 27, 39, h=2, seed=11)
    return c


# ── 4. mc-w04-stump-reading-seat (32x32) ─────────────────────────────────────


def build_stump_reading_seat(ramps: PaletteRamps) -> MaterialCanvas:
    """mc-w04-stump-reading-seat (32x32): 3/4 smooth cut tree stump with open textbook resting on top."""
    c = MaterialCanvas(32, 32, ramps)

    # Lawn grass & moss base pads around stump roots
    for dy, (x0, x1) in enumerate([(6, 25), (4, 27), (3, 28), (4, 27), (6, 25)]):
        py = 23 + dy
        for px in range(x0, x1 + 1):
            m = "moss" if (px // 2 + dy) % 2 == 0 else "foliage"
            _, ct = tex_cluster(px, py, m, 3 if dy < 3 else 2, s=29, scale=2, amt=0.44)
            c.P(px, py, m, max(1, ct))

    # Flared 3/4 cylindrical stump bark body (y=11..26, x=6..25) + root toes
    for y in range(11, 27):
        flare = max(0, (y - 20) * 3 // 4)
        x0, x1 = 7 - flare, 24 + flare
        for x in range(x0, x1 + 1):
            frac = (x - x0) / max(1.0, float(x1 - x0))
            flute = (x + (y // 4)) % 4
            if y == 26:
                mat, t = "darkwood", (2 if frac < 0.4 else 1)
            elif frac < 0.25:
                mat, t = ("cedar" if flute == 0 else "wood"), 5
            elif frac < 0.56:
                mat, t = "wood", (4 if flute in (0, 1) else 3)
            elif frac < 0.80:
                mat, t = "wood", (2 if flute != 3 else 1)
            else:
                mat, t = "darkwood", 1
            c.P(x, y, mat, t)

    # Root buttress toes gripping lawn
    pad(c, 3, 24, 5, 3, "wood", 4)
    pad(c, 13, 25, 5, 3, "wood", 3)
    pad(c, 23, 24, 5, 3, "darkwood", 2)
    moss_cushion(c, 5, 21, 5, 3, seed=43)

    # Broad horizontal 3/4 cut-wood elliptical top seat plane (cx=15.5, cy=10.5, rx=9.2, ry=4.8 -> 10px tall!)
    for y in range(6, 16):
        for x in range(6, 26):
            dx, dy = (x - 15.5) / 9.2, (y - 10.5) / 4.8
            d = dx * dx + dy * dy
            if d <= 1.04:
                if d > 0.84:
                    # Bark collar & sunlit front cut bevel
                    c.P(x, y, "cedar" if dy > 0.2 else "wood", 6 if (dy > 0.3 and dx < 0.4) else 3)
                else:
                    ring = int(math.sqrt(d) * 5.5) % 2
                    mat = "cream" if ring == 0 else "cedar"
                    t = 5 if (dx + dy < 0.1) else 4
                    c.P(x, y, mat, t)

    # Forgotten Open 3/4 Campus Textbook resting flat on the stump top plane (x=9..23, y=5..13)
    # Cast shadow of book onto cut wood
    c.HL(10, 13, 13, "cedar", 2)
    # Navy-blue hardcover jacket peeking 1px around open pages
    pad(c, 9, 6, 14, 7, "navy", 3)
    c.HL(9, 12, 14, "blue", 2)
    c.HL(9, 6, 6, "blue", 4)

    # Open left page (x=10..15, y=5..11) & open right page (x=16..21, y=5..11) in crisp 3/4 perspective
    for py in range(5, 12):
        # Left page (tilted toward top-left sun -> brightest!)
        for px in range(10, 16):
            t = 6 if py <= 8 and px <= 14 else 5
            if py == 11:
                t = 4  # thick page-block fore-edge
            c.P(px, py, "white", t)
        # Center binding gutter crease
        c.P(16, py, "cream" if py < 11 else "kinari", 2 if py < 11 else 1)
        # Right page (gentle 3/4 angle -> warm cream/white)
        for px in range(17, 22):
            t = 5 if py <= 8 else 4
            if py == 11:
                t = 3
            c.P(px, py, "cream" if px >= 20 else "white", t)

    # Tiny printed text/diagram clusters on both pages (2px strokes, zero 1px noise)
    c.HL(11, 7, 3, "steel", 3)
    c.HL(11, 9, 4, "steel", 3)
    c.R(18, 7, 2, 2, "blue", 4)  # little textbook figure diagram
    c.HL(18, 10, 3, "steel", 3)

    # Trailing crimson ribbon bookmark hanging over the front bevel of the stump!
    c.VL(15, 11, 6, "red", 4)
    c.VL(16, 12, 5, "red", 3)
    c.P(15, 12, "red", 5)

    cleanup_and_directional_selout(c)
    break_large_uniform_runs(c)
    soft_foot_shadow(c, 4, 28, 24, h=2, seed=15)
    return c


# ── 5. mc-w04-water-eco-lotus-pond (64x48) [hook: blue water] ────────────────


def _lilypad_34(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, notch_dir: str = "right") -> None:
    """Paint a foreshortened 3/4 oval green lilypad with upturned lit rim & V-notch."""
    for dy in range(h):
        ins = 2 if (dy in (0, h - 1) and w >= 9) else (1 if dy in (0, h - 1) else 0)
        for dx in range(ins, w - ins):
            if notch_dir == "right" and dy == h // 2 and dx >= w - ins - 2:
                continue
            if notch_dir == "left" and dy == h // 2 and dx < ins + 2:
                continue
            px, py = x + dx, y + dy
            if dy == 0 and dx < (w * 2) // 3:
                c.P(px, py, "foliage", 6)
            elif dy == h - 1:
                c.P(px, py, "green", 2)
            else:
                base = 5 if dx < w // 2 and dy <= h // 2 else 4 if dx < (w * 3) // 4 else 3
                _, ct = tex_cluster(px, py, "foliage", base, s=61, scale=2, amt=0.35)
                c.P(px, py, "foliage", max(2, min(6, ct)))


def _lotus_34(c: MaterialCanvas, cx: int, cy: int) -> None:
    """Paint a chunky 3/4 blooming pink-and-cream lotus flower with golden center."""
    # Outer pink petal cup
    c.HL(cx - 4, cy + 1, 9, "pink", 3)
    c.HL(cx - 3, cy + 2, 7, "pink", 2)
    pad(c, cx - 4, cy - 1, 3, 3, "pink", 4)
    pad(c, cx + 2, cy - 1, 3, 3, "pink", 3)
    # Inner sunlit upper petals + golden stamen heart
    pad(c, cx - 2, cy - 2, 5, 3, "pink", 5)
    c.HL(cx - 1, cy - 2, 3, "white", 6)
    c.HL(cx - 1, cy, 3, "yellow", 5)
    c.P(cx, cy - 1, "yellow", 4)


def build_water_eco_lotus_pond(ramps: PaletteRamps) -> MaterialCanvas:
    """mc-w04-water-eco-lotus-pond (64x48): 3/4 stone-edged park pond with blue water, lilypads & pink lotus."""
    c = MaterialCanvas(64, 48, ramps)

    # 1. Back rim 3/4 boulders (each with clear horizontal 3/4 top plane!)
    rock_boulder_34(c, 10, 4, 15, 5, 6, "stone", tt=5, ft=3, seed=11)
    rock_boulder_34(c, 24, 3, 17, 5, 6, "flagstone", tt=4, ft=2, seed=17)
    rock_boulder_34(c, 40, 5, 14, 5, 6, "stone", tt=5, ft=2, seed=23)
    rock_boulder_34(c, 3, 11, 11, 5, 8, "stone", tt=5, ft=3, seed=29)
    rock_boulder_34(c, 50, 12, 11, 5, 8, "ibushi", tt=4, ft=2, seed=31)

    # Visible 3/4 submerged inner back stone wall thickness below rear rim before water line!
    for y in range(10, 15):
        for x in range(10, 54):
            c.P(x, y, "pavement" if y >= 12 else "stone", 1 if y >= 13 else 2)
    c.HL(12, 10, 40, "stone", 4)

    # 2. Rippling crystal-BLUE pond water basin (x=7..56, y=13..37) — unmistakable blue water hook!
    for y in range(13, 38):
        ny = (y - 25.0) / 12.5
        span = int(round(24.5 * math.sqrt(max(0.0, 1.0 - ny * ny * 0.86))))
        for x in range(32 - span, 32 + span + 1):
            nx = (x - 32.0) / 25.0
            # Shaded back-edge water reflection -> rich mid blue -> sunlit forward sky reflection
            if y <= 15 or nx > 0.72:
                base_t = 2
            elif nx < -0.25 and ny < 0.25:
                base_t = 4
            elif ny > 0.45:
                base_t = 4
            else:
                base_t = 3
            _, ct = tex_cluster(x, y, "blue", base_t, s=47, scale=3, amt=0.45)
            # Blend subtle teal depth patches so water looks deep & natural
            if ((x // 4 + y // 3) % 5 == 0) and 17 <= y <= 31:
                c.P(x, y, "glass", max(2, min(5, ct + 1)))
            else:
                c.P(x, y, "blue", max(1, min(5, ct)))

    # Sparkling horizontal water ripple bands (blue 5, glass 5..6, coolwhite 5)
    for rx, ry, rw in ((14, 16, 7), (29, 15, 8), (42, 18, 6), (13, 27, 6), (36, 31, 8), (22, 33, 7)):
        c.HL(rx, ry, rw, "blue", 5)
        c.HL(rx + 1, ry, max(2, rw - 3), "glass", 6)
    c.R(17, 17, 4, 2, "coolwhite", 5)

    # 3. Foreshortened 3/4 emerald lilypads + 2 blooming pink-and-cream lotus flowers
    _lilypad_34(c, 14, 19, 11, 6, notch_dir="right")
    _lilypad_34(c, 28, 17, 10, 5, notch_dir="left")
    _lilypad_34(c, 38, 22, 11, 6, notch_dir="right")
    _lilypad_34(c, 22, 26, 11, 6, notch_dir="left")

    _lotus_34(c, 20, 18)
    _lotus_34(c, 42, 21)

    # 4. Foreground & flank 3/4 rim boulders (clear horizontal 3/4 top planes enclosing front of pond!)
    rock_boulder_34(c, 3, 21, 10, 5, 11, "flagstone", tt=4, ft=2, seed=53)
    rock_boulder_34(c, 51, 22, 10, 5, 11, "stone", tt=4, ft=2, seed=59)
    rock_boulder_34(c, 8, 31, 14, 5, 7, "stone", tt=5, ft=3, seed=67)
    rock_boulder_34(c, 21, 34, 20, 5, 6, "stone", tt=5, ft=3, seed=71)
    rock_boulder_34(c, 40, 32, 15, 5, 7, "ibushi", tt=4, ft=2, seed=79)

    # Velvet moss cushions & waterside grassy tufts bridging boulder joints
    moss_cushion(c, 12, 4, 8, 4, seed=83)
    moss_cushion(c, 36, 4, 8, 4, seed=89)
    moss_cushion(c, 4, 19, 7, 4, seed=97)
    moss_cushion(c, 10, 31, 8, 4, seed=101)
    moss_cushion(c, 44, 32, 8, 4, seed=107)
    pad(c, 49, 10, 6, 4, "green", 4)
    pad(c, 5, 36, 5, 4, "foliage", 4)

    cleanup_and_directional_selout(c)
    break_large_uniform_runs(c)
    soft_foot_shadow(c, 7, 43, 49, h=2, seed=21)
    return c


# ── 6. mc-w04-water-garden-cascade (48x32) [hook: blue water] ────────────────


def build_water_garden_cascade(ramps: PaletteRamps) -> MaterialCanvas:
    """mc-w04-water-garden-cascade (48x32): 3/4 landscaped rock basin with sparkling blue trickling water."""
    c = MaterialCanvas(48, 32, ramps)

    # 1. Upper-left headstone spring ledge & flanking boulders (clear horizontal 3/4 top planes!)
    rock_boulder_34(c, 5, 3, 18, 6, 8, "stone", tt=5, ft=3, seed=13)
    rock_boulder_34(c, 22, 4, 14, 5, 8, "flagstone", tt=4, ft=2, seed=19)
    rock_boulder_34(c, 34, 8, 10, 5, 9, "stone", tt=4, ft=2, seed=23)
    rock_boulder_34(c, 3, 12, 10, 5, 9, "ibushi", tt=4, ft=2, seed=29)

    # Upper spring source pocket (blue 3..5 water pooled on top-left stone shelf)
    cluster_fill(c, 11, 6, 10, 4, "blue", 4, seed=31, scale=2, amt=0.40)
    c.HL(12, 6, 8, "stone", 2)  # inner stone lip behind upper pool
    c.HL(13, 8, 6, "glass", 6)

    # 2. Lower 3/4 stone-rimmed catch basin water pool (x=10..39, y=13..24) — rich BLUE water!
    for y in range(13, 25):
        for x in range(10, 40):
            dx, dy = (x - 25.0) / 14.5, (y - 18.8) / 5.8
            if dx * dx + dy * dy <= 1.04:
                bt = 2 if y <= 14 else (4 if x < 27 and y >= 17 else 3)
                _, ct = tex_cluster(x, y, "blue", bt, s=37, scale=2, amt=0.45)
                c.P(x, y, "blue", max(2, min(5, ct)))

    # 3. Stepped two-drop sparkling BLUE waterfall chute spilling from upper pool (x=15..22, y=9..18)
    for py in range(9, 18):
        w_chute = 6 if py < 14 else 8
        x0 = 15 - (1 if py >= 14 else 0)
        for dx in range(w_chute):
            px = x0 + dx
            if py in (9, 13):
                # Waterfall lip foam crest
                c.P(px, py, "coolwhite" if dx < w_chute - 2 else "glass", 5 if dx < w_chute - 2 else 6)
            else:
                mat = "glass" if (dx in (1, 4) or py == 17) else "blue"
                tone = 6 if mat == "glass" else (5 if dx < 4 else 3)
                c.P(px, py, mat, tone)

    # Plunge splash foam ring & horizontal blue/glass ripples across lower basin
    pad(c, 14, 17, 9, 3, "glass", 5)
    c.HL(15, 18, 6, "coolwhite", 5)
    c.HL(26, 17, 7, "blue", 5)
    c.HL(27, 17, 4, "glass", 6)
    c.HL(22, 21, 8, "blue", 5)
    c.HL(24, 21, 4, "glass", 5)

    # 4. Foreground 3/4 stone basin curb boulders (clear horizontal 3/4 top planes!)
    rock_boulder_34(c, 5, 20, 13, 4, 5, "stone", tt=5, ft=3, seed=43)
    rock_boulder_34(c, 17, 22, 16, 4, 4, "flagstone", tt=5, ft=2, seed=47)
    rock_boulder_34(c, 32, 20, 12, 4, 5, "stone", tt=4, ft=2, seed=53)

    # Moss cushions & dwarf creek ferns softening the cascade rocks
    moss_cushion(c, 6, 3, 7, 4, seed=59)
    moss_cushion(c, 26, 4, 7, 3, seed=61)
    moss_cushion(c, 35, 19, 7, 3, seed=67)
    pad(c, 4, 18, 5, 3, "green", 4)
    c.HL(5, 18, 3, "green", 5)

    cleanup_and_directional_selout(c)
    break_large_uniform_runs(c)
    soft_foot_shadow(c, 5, 28, 38, h=2, seed=17)
    return c


# ── 7. mc-w04-ruin-park-bollard-lamp (32x48) [hook: orange/yellow light] ─────


def build_ruin_park_bollard_lamp(ramps: PaletteRamps) -> MaterialCanvas:
    """mc-w04-ruin-park-bollard-lamp (32x48): 3/4 warm park pathway bollard lantern glowing amber-yellow."""
    c = MaterialCanvas(32, 48, ramps)

    # 1. Landscaped park pathway lawn & stone border bed illuminated by warm evening lantern spill!
    for dy, (x0, x1) in enumerate([(7, 24), (5, 26), (4, 27), (3, 28), (4, 27), (5, 26), (7, 24)]):
        py = 36 + dy
        for px in range(x0, x1 + 1):
            dist = math.hypot(px - 15.5, (py - 38.0) * 1.4)
            if dist < 6.8:
                # Warm golden light pool on lawn around bollard plinth!
                m = "yellow" if dist < 4.5 else "moss"
                bt = 4 if m == "yellow" else 5
            else:
                m = "lawn" if (px + dy) % 2 == 0 else "foliage"
                bt = 3 if px < 16 else 2
            _, ct = tex_cluster(px, py, m, bt, s=41, scale=2, amt=0.40)
            c.P(px, py, m, max(1, min(c.ramp_len(m) - 1, ct)))

    # Flanking park curb stone & small evening azalea shrub so 2x3 silhouette feels lush & grounded
    rock_boulder_34(c, 3, 33, 8, 4, 5, "stone", tt=5, ft=3, seed=51)
    moss_cushion(c, 21, 34, 8, 4, seed=57)
    pad(c, 22, 32, 5, 3, "pink", 4)
    c.HL(22, 32, 3, "orange", 4)  # warm lantern kiss on nearby blossoms!

    # 2. Carved granite pedestal plinth (x=10..21, y=34..40) with 3/4 horizontal top collar
    c.box3(10, 34, 12, 3, 4, "stone", tt=5, ft=3, seed=63)
    c.HL(11, 35, 10, "orange", 4)  # warm downward amber bounce on stone collar

    # 3. Architectural cast-iron / dark-bronze bollard shaft (x=11..20, y=23..35)
    for y in range(23, 35):
        for x in range(11, 21):
            frac = (x - 11) / 9.0
            t = 5 if frac < 0.22 else 4 if frac < 0.50 else 2 if frac < 0.78 else 1
            if y == 23:
                # Warm amber reflection under lantern sill
                mat, tone = ("orange", 4 if frac < 0.6 else 3)
            else:
                mat = "kuro" if frac >= 0.55 else "steel"
                _, tone = tex_cluster(x, y, mat, t, s=71, scale=2, amt=0.32)
            c.P(x, y, mat, max(1, tone))

    # 4. Glowing Amber-Yellow Louvered Lantern Chamber (x=11..20, y=12..23) — bright orange/yellow hook!
    # Outer dark corner mullions + blazing warm core
    for y in range(12, 23):
        for x in range(11, 21):
            if x in (11, 20):
                c.P(x, y, "kuro", 3 if x == 11 else 1)
            elif y in (15, 19):
                # Architectural horizontal louver fin catching golden fire-glow
                c.P(x, y, "orange", 3 if x < 17 else 2)
            else:
                # Blazing white-gold center -> yellow 5 -> rich orange 4..5
                dist_c = abs(x - 15.0) + abs(y - 17.0) * 0.45
                if dist_c < 1.8:
                    c.P(x, y, "cream", 6)
                elif dist_c < 3.2:
                    c.P(x, y, "yellow", 5)
                elif dist_c < 4.5:
                    c.P(x, y, "yellow" if y < 18 else "orange", 4 if y < 18 else 5)
                else:
                    c.P(x, y, "orange", 4)

    # Soft warm halo fringes (2px stepped amber glow tabs flanking lantern glass, zero semi-alpha)
    pad(c, 9, 15, 2, 6, "orange", 4)
    pad(c, 21, 15, 2, 6, "orange", 3)
    c.R(10, 16, 2, 4, "yellow", 5)

    # 5. Overhanging 3/4 bevelled bollard lantern hood cap (x=9..22, y=7..12 -> clear 5px horizontal top!)
    c.box3(9, 7, 14, 4, 2, "kuro", tt=5, ft=2, seed=83)
    c.HL(10, 7, 12, "steel", 5)
    c.HL(10, 9, 9, "steel", 6)  # bright 45-deg top-left bevel
    pad(c, 13, 5, 6, 2, "steel", 5)  # top finial cap
    c.HL(13, 5, 4, "coolwhite", 5)

    cleanup_and_directional_selout(c)
    break_large_uniform_runs(c)
    soft_foot_shadow(c, 4, 43, 24, h=2, seed=19)
    return c


# ── 8. mc-w04-craft-festival-campfire (32x32) [hook: orange/yellow flame] ────


def build_craft_festival_campfire(ramps: PaletteRamps) -> MaterialCanvas:
    """mc-w04-craft-festival-campfire (32x32): 3/4 neat stone-ringed firepit with orange-gold flames."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Back half of 3/4 stone firepit ring (each stone has a clear horizontal 3/4 top plane!)
    rock_boulder_34(c, 8, 12, 6, 3, 3, "stone", tt=5, ft=3, seed=11)
    rock_boulder_34(c, 14, 11, 6, 3, 3, "flagstone", tt=4, ft=2, seed=17)
    rock_boulder_34(c, 19, 12, 6, 3, 3, "stone", tt=4, ft=2, seed=23)
    rock_boulder_34(c, 4, 15, 6, 3, 4, "flagstone", tt=5, ft=3, seed=29)
    rock_boulder_34(c, 22, 15, 6, 3, 4, "stone", tt=4, ft=2, seed=31)

    # 2. Glowing charcoal & ember basin inside stone ring (x=8..23, y=15..23)
    for y in range(15, 24):
        for x in range(8, 24):
            dx, dy = (x - 15.5) / 7.5, (y - 19.0) / 4.2
            if dx * dx + dy * dy <= 1.0:
                mat = "red" if (x + y) % 3 == 0 else ("orange" if abs(dx) < 0.55 else "darkwood")
                tone = 4 if mat == "red" else (4 if mat == "orange" else 1)
                c.P(x, y, mat, tone)

    # Criss-crossed 3/4 split firewood logs inside pit with glowing orange char rims
    for k in range(11):
        # Left-front to back-right log
        lx, ly = 9 + k, 21 - k // 2
        c.HL(lx, ly, 3, "cedar" if k < 5 else "wood", 4 if k < 5 else 3)
        c.P(lx + 1, ly + 1, "darkwood", 1)
        # Right-front to back-left log
        rx, ry = 21 - k, 21 - k // 2
        c.HL(rx - 1, ry, 3, "wood", 3)
    # Cut log-end cross-sections peeking out front-left & front-right
    pad(c, 8, 20, 3, 3, "cream", 5)
    pad(c, 21, 20, 3, 3, "cedar", 4)

    # 3. Sculptural multi-tongued flickering 3/4 orange-gold campfire flames (y=3..20, x=9..22)
    # Outer scarlet/deep-orange flame silhouette tongues
    flame_rows = [
        (4, 14, 16, "orange", 4),
        (5, 13, 17, "orange", 5),
        (6, 13, 18, "orange", 5),
        (7, 11, 19, "orange", 4),
        (8, 10, 20, "red", 4),
        (9, 10, 21, "red", 4),
        (10, 9, 22, "orange", 4),
        (11, 9, 22, "orange", 4),
        (12, 8, 23, "red", 4),
        (13, 8, 23, "orange", 3),
        (14, 8, 23, "orange", 4),
        (15, 9, 22, "orange", 4),
        (16, 9, 22, "red", 3),
        (17, 10, 21, "orange", 4),
        (18, 11, 20, "orange", 4),
    ]
    for fy, x0, x1, fm, ft in flame_rows:
        for px in range(x0, x1 + 1):
            c.P(px, fy, fm, ft)
    # Left & right dancing secondary flame licks (2-3px chunky tongues!)
    pad(c, 9, 8, 3, 4, "orange", 5)
    pad(c, 20, 9, 3, 4, "orange", 4)
    pad(c, 18, 6, 3, 4, "yellow", 4)

    # Bright golden-yellow inner flame tongues (`yellow` 4..5) + white-hot heart (`cream` 6)
    for fy, x0, x1 in [
        (6, 14, 16),
        (7, 13, 17),
        (8, 12, 18),
        (9, 11, 19),
        (10, 11, 20),
        (11, 10, 20),
        (12, 10, 21),
        (13, 10, 21),
        (14, 11, 20),
        (15, 11, 20),
        (16, 12, 19),
        (17, 12, 19),
    ]:
        for px in range(x0, x1 + 1):
            c.P(px, fy, "yellow", 5 if abs(px - 15) <= 2 else 4)
    pad(c, 13, 11, 5, 6, "cream", 6)
    pad(c, 14, 9, 3, 3, "yellow", 5)

    # Two chunky 2x2 rising festival ember sparks (zero 1px confetti)
    c.R(10, 4, 2, 2, "yellow", 5)
    c.R(20, 4, 2, 2, "orange", 5)

    # 4. Front half of 3/4 stone firepit ring (inner top edges warmed by orange firelight!)
    rock_boulder_34(c, 5, 20, 7, 3, 4, "stone", tt=5, ft=3, seed=41)
    rock_boulder_34(c, 12, 22, 8, 3, 4, "flagstone", tt=5, ft=3, seed=47)
    rock_boulder_34(c, 20, 20, 7, 3, 4, "stone", tt=4, ft=2, seed=53)
    # Firelight orange rim kiss along inner stone top bevels
    c.HL(7, 20, 4, "orange", 4)
    c.HL(13, 22, 6, "yellow", 4)
    c.HL(20, 20, 4, "orange", 3)

    cleanup_and_directional_selout(c)
    break_large_uniform_runs(c)
    soft_foot_shadow(c, 5, 27, 22, h=2, seed=23)
    return c


BUILDERS = {
    "mc-w04-fern-arboretum-shade": build_fern_arboretum_shade,
    "mc-w04-rock-campus-motto-stone": build_rock_campus_motto_stone,
    "mc-w04-log-eco-habitat": build_log_eco_habitat,
    "mc-w04-stump-reading-seat": build_stump_reading_seat,
    "mc-w04-water-eco-lotus-pond": build_water_eco_lotus_pond,
    "mc-w04-water-garden-cascade": build_water_garden_cascade,
    "mc-w04-ruin-park-bollard-lamp": build_ruin_park_bollard_lamp,
    "mc-w04-craft-festival-campfire": build_craft_festival_campfire,
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    allowed = load_palette(PALETTE_PATH)

    for item_id, fn in BUILDERS.items():
        canvas = fn(ramps)
        out_path = OUT_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True, check_craft=True)
        assert rep.ok, f"{item_id} failed verify: {rep.errors}"
        assert rep.dark_outline_ratio == 0.0, f"{item_id} dk={rep.dark_outline_ratio}"
        assert rep.flat_rect_ratio <= 0.05, f"{item_id} fl={rep.flat_rect_ratio:.3f} > 0.05"
        assert rep.unique_colors >= 9, f"{item_id} colors={rep.unique_colors} < 9"
        assert rep.oklab_dl_span >= 42.0, f"{item_id} dL={rep.oklab_dl_span:.1f} < 42"
        print(
            f"[OK] {item_id:34s} {rep.width:2d}x{rep.height:<2d} "
            f"colors={rep.unique_colors:2d} dL={rep.oklab_dl_span:4.1f} "
            f"dk={rep.dark_outline_ratio:.2f} fl={rep.flat_rect_ratio:.2f}"
        )


if __name__ == "__main__":
    main()
