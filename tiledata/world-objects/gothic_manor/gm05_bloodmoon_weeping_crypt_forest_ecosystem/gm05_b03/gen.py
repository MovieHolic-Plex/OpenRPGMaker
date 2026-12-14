#!/usr/bin/env python3
"""GM05 gm05_b03 generator: 8 palette-locked 3/4 Gothic Manor Crypt-Forest props.

Sprites (8):
  1. gm-w05-rock-gargoyle-moss        (48x48, 3x3, formClass=B)
  2. gm-w05-log-coffin-moss-oak       (48x32, 3x2, formClass=B)
  3. gm-w05-stump-candle-offering     (32x32, 2x2, formClass=B) [orange/yellow flame hook]
  4. gm-w05-water-gothic-fountain-pool(64x48, 4x3, formClass=B) [blue water hook]
  5. gm-w05-water-weeping-brook       (48x32, 3x2, formClass=B) [blue water hook]
  6. gm-w05-ruin-wrought-gaslamp      (32x48, 2x3, formClass=B) [orange/yellow flame hook]
  7. gm-w05-craft-candelabra-brazier  (32x32, 2x2, formClass=B) [orange/yellow flame hook]
  8. gm-w05-fungi-phantom-glow        (32x32, 2x2, formClass=A) [teal/blue glow hook]
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/gothic-manor.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


# ── Shared OPRN v5 + Derek Yu v3.1 Craft Helpers ─────────────────────────────


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chamfered cluster block (never 1px confetti or huge flat bars)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def thick_limb(
    c: MaterialCanvas,
    pts: list[tuple[float, float, int]],
    mat_lit: str,
    mat_mid: str,
    mat_shd: str,
    *,
    lit_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    horiz: bool = False,
) -> None:
    """Sculpt a curved 2-6px 3D root, branch, or stone molding with 45-deg top-left lighting."""
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.2), 1)
        for k in range(steps + 1):
            u = k / steps
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            w = max(2, int(round(w0 + (w1 - w0) * u)))
            half = w // 2
            for o in range(-half, -half + w):
                px = int(round(cx)) + (0 if horiz else o)
                py = int(round(cy)) + (o if horiz else 0)
                frac = (o + half) / max(1, w - 1)
                if frac <= 0.34:
                    c.P(px, py, mat_lit, lit_t)
                elif frac <= 0.68:
                    c.P(px, py, mat_mid, mid_t)
                else:
                    c.P(px, py, mat_shd, shd_t)


def sculpt_stone_34(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    mat: str = "stone",
    *,
    alt_mat: str = "flagstone",
    tt: int = 4,
    ft: int = 2,
    seed: int = 1,
) -> None:
    """Sculpt a chamfered 3/4 stone block with clear horizontal top plane, bevel, and textured front."""
    n = c.ramp_len(mat)
    hi = min(n - 1, tt + 1)
    sh = max(0, ft - 1)
    dp = max(0, ft - 2)

    for dy in range(top_h):
        inset_l = 2 if (dy == 0 and w >= 9) else (1 if (dy in (0, top_h - 1) and w >= 5) else 0)
        inset_r = 2 if (dy == 0 and w >= 8) else (1 if (dy == 1 and w >= 10) else 0)
        for dx in range(inset_l, max(inset_l + 2, w - inset_r)):
            wx, wy = x + dx, y + dy
            use_alt = h32(wx // 3, wy // 2, seed + 5) % 3 == 0
            m_cur = alt_mat if use_alt else mat
            tb = min(c.ramp_len(m_cur) - 2, tt + (1 if dx < w // 3 and dy < top_h // 2 else 0))
            _, t = tex_cluster(wx, wy, m_cur, tb, s=seed + 13, scale=2, amt=0.42)
            c.P(wx, wy, m_cur, max(1, min(c.ramp_len(m_cur) - 1, t)))

    if w >= 6 and top_h >= 3:
        stamp_pad(c, x + 2, y + 1, min(5, max(2, w // 3)), 2, mat, hi)
    # Broken/stepped 1px bright front bevel (modulated so no long flat line)
    for dx in range(1, max(3, w - 2)):
        tone = hi if ((dx + seed) // 3) % 3 != 2 else tt
        c.P(x + dx, y + top_h - 1, mat, tone)

    for dy in range(front_h):
        inset_l = 1 if (dy == front_h - 1 and w >= 6) else 0
        inset_r = 1 if (dy >= front_h - 2 and w >= 7) else 0
        base_t = sh if dy >= front_h - 2 else ft
        for dx in range(inset_l, max(inset_l + 2, w - inset_r)):
            wx, wy = x + dx, y + top_h + dy
            rt_bias = -1 if dx >= (w * 2) // 3 else (1 if dx < w // 4 and dy > 0 else 0)
            use_alt = h32(wx // 3, wy // 2, seed + 29) % 3 == 0
            m_cur = alt_mat if use_alt else mat
            tb = max(0, min(c.ramp_len(m_cur) - 2, base_t + rt_bias))
            _, t = tex_cluster(wx, wy, m_cur, tb, s=seed + 37, scale=2, amt=0.45)
            c.P(wx, wy, m_cur, max(0, min(c.ramp_len(m_cur) - 1, t)))

    if front_h >= 2:
        for dx in range(1, max(3, w - 2)):
            c.P(x + dx, y + top_h, alt_mat if dx % 4 == 0 else mat, dp if dx >= w // 2 else sh)


def paint_moss_blanket(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, seed: int = 1) -> None:
    """Paint a thick 3/4 velvet Gothic moss cushion with 2-4px clusters & overhang lip."""
    for dy in range(h):
        inset = 1 if (dy in (0, h - 1) and w >= 5) else 0
        for dx in range(inset, max(inset + 2, w - inset)):
            wx, wy = x + dx, y + dy
            sel = h32(wx // 2, wy // 2, seed) % 4
            mat = "foliage" if sel == 0 else ("midori" if sel == 1 else "moss")
            base = 4 if (dy < h // 2 and dx < (w * 3) // 5) else (3 if dy < h - 1 else 1)
            _, t = tex_cluster(wx, wy, mat, base, s=seed + 11, scale=2, amt=0.40)
            c.P(wx, wy, mat, max(1, min(c.ramp_len(mat) - 1, t)))
    stamp_pad(c, x + 1, y, min(4, max(2, w // 3)), 2, "moss", 5)
    for dx in range(1, max(3, w - 1)):
        if c.on(x + dx, y + h):
            c.P(x + dx, y + h, "foliage", 0 if (dx // 2) % 2 == 0 else 1)


def paint_rose_bloom(c: MaterialCanvas, x: int, y: int, *, big: bool = False) -> None:
    """Paint a sculpted 3/4 crimson Gothic rose blossom (4x4 or 5x4) with dark thorny calyx."""
    if big:
        c.HL(x + 1, y, 3, "red", 4)
        c.P(x + 1, y, "pink", 4)
        c.HL(x, y + 1, 5, "red", 3)
        c.HL(x + 1, y + 1, 2, "red", 5)
        c.P(x + 3, y + 1, "maple", 2)
        c.HL(x, y + 2, 5, "maple", 3)
        c.HL(x + 1, y + 2, 2, "red", 4)
        c.P(x + 4, y + 2, "red", 1)
        c.HL(x + 1, y + 3, 3, "red", 1)
    else:
        c.HL(x + 1, y, 2, "red", 5)
        c.P(x, y + 1, "red", 4)
        c.P(x + 1, y + 1, "pink", 4)
        c.HL(x + 2, y + 1, 2, "red", 3)
        c.HL(x, y + 2, 2, "maple", 3)
        c.HL(x + 2, y + 2, 2, "red", 1)
        c.HL(x + 1, y + 3, 2, "maple", 1)


def clustered_foot_shadow(c: MaterialCanvas, x: int, y: int, w: int, *, h: int = 2, seed: int = 1) -> None:
    """Paint a grounded 2px opaque contact shadow modulated across ink/asphalt/kuro tones."""
    for dy in range(h):
        inset = 1 if (dy == h - 1 and w >= 6) else 0
        for dx in range(inset, max(inset, w - inset)):
            px, py = x + dx, y + dy
            if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                band = ((dx + seed) // 3 + dy) % 3
                mat, tone = ("ink", 0) if band == 0 else (("kuro", 1) if band == 1 else ("asphalt", 0))
                c.P(px, py, mat, tone)


def break_large_flats(c: MaterialCanvas, *, max_run: int = 4, preserve: set[str] | None = None) -> None:
    """Break up any overly large single-tone solid blocks into crisp 2-3px micro-clusters (fl <= 0.05)."""
    keep = preserve or set()
    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(1, c.h - 1):
        run = 1
        for x in range(1, c.w):
            cur = snap[y][x]
            prev = snap[y][x - 1]
            if cur is not None and cur == prev and cur[0] not in keep:
                run += 1
                if run >= max_run and ((x // 2 + y // 2) % 2 == 0):
                    mat, t = cur
                    n = c.ramp_len(mat)
                    nt = t - 1 if t > 1 else min(n - 1, t + 1)
                    c.P(x, y, mat, nt)
                    if x + 1 < c.w and snap[y][x + 1] == cur:
                        c.P(x + 1, y, mat, nt)
                    run = 0
            else:
                run = 1


def polish_prop(c: MaterialCanvas, *, preserve_mats: set[str] | None = None) -> None:
    """Eliminate 1px isolated speckles and apply Derek Yu v3.1 45-deg top-left selective outline."""
    keep = (preserve_mats or set()) | {"ink", "orange", "yellow", "red", "pink"}
    for _ in range(2):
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
                if len(orth) >= 3 and cur not in orth:
                    best = max(set(orth), key=orth.count)
                    c.P(x, y, best[0], best[1])

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    foliage_mats = {"foliage", "green", "moss", "midori"}
    for y in range(c.h):
        for x in range(c.w):
            cell = snap[y][x]
            if cell is None or cell[0] in keep:
                continue
            mat, tone = cell
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            if mat in foliage_mats:
                if dn_e or (rt_e and not up_e):
                    c.P(x, y, mat, min(tone, 1))
                elif up_e or lf_e:
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, 3)))
            else:
                if dn_e:
                    c.P(x, y, mat, min(tone, 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))


# ── 1. gm-w05-rock-gargoyle-moss (48x48, 3x3) ────────────────────────────────


def build_rock_gargoyle_moss(ramps: PaletteRamps) -> MaterialCanvas:
    """gm-w05-rock-gargoyle-moss (48x48): 3/4 weathered Gothic gargoyle stone fragment & mossy boulder."""
    c = MaterialCanvas(48, 48, ramps)

    # Rear-left weathered slate boulder shoulder (occupies top-left & mid-left 16x16 cells)
    sculpt_stone_34(c, 3, 7, 20, 8, 12, "kawara", alt_mat="stone", tt=4, ft=2, seed=11)
    paint_moss_blanket(c, 4, 6, 15, 6, seed=17)

    # Rear-right carved Gothic wing-finial block (occupies top-right 16x16 cell)
    sculpt_stone_34(c, 24, 5, 19, 8, 13, "stone", alt_mat="flagstone", tt=5, ft=2, seed=23)
    # Stepped Gothic wing ribs carved across the 3/4 wing slab top & front
    c.HL(27, 7, 12, "stone", 6)
    c.HL(28, 10, 11, "flagstone", 2)
    c.R(27, 14, 3, 8, "stone", 4)
    c.R(32, 14, 3, 9, "flagstone", 3)
    c.R(37, 15, 3, 8, "kawara", 1)

    # Main central-foreground 3/4 Gothic gargoyle corbel cornice & grotesque head-block (x=10..38, y=15..41)
    sculpt_stone_34(c, 10, 15, 27, 9, 16, "stone", alt_mat="concrete", tt=5, ft=2, seed=31)
    # Chiseled 3/4 gargoyle horns/ears sweeping back across the horizontal top slab
    thick_limb(c, [(14, 15, 4), (11, 11, 3)], "stone", "flagstone", "kawara", lit_t=6, mid_t=4, shd_t=2)
    thick_limb(c, [(29, 15, 4), (33, 11, 3)], "stone", "flagstone", "kawara", lit_t=5, mid_t=3, shd_t=1)

    # Sculpted 3/4 gargoyle brow ridge, recessed dark sockets, snout bridge & fang corbel on front face
    stamp_pad(c, 15, 23, 7, 3, "concrete", 5)
    stamp_pad(c, 25, 23, 6, 3, "stone", 4)
    c.R(17, 26, 4, 3, "kuro", 1)      # left recessed stone eye socket
    c.R(26, 26, 4, 3, "kuro", 0)      # right recessed stone eye socket
    stamp_pad(c, 20, 25, 6, 6, "stone", 5)  # 3/4 projecting stone snout top & bridge
    c.HL(21, 25, 4, "concrete", 6)
    c.R(18, 31, 10, 3, "kuro", 1)     # open roaring stone maw recess
    c.R(19, 31, 2, 2, "concrete", 5)  # left stone fang
    c.R(25, 31, 2, 2, "stone", 4)     # right stone fang
    stamp_pad(c, 13, 33, 6, 6, "stone", 4)  # left clawed stone forepaw gripping plinth
    stamp_pad(c, 28, 33, 6, 6, "flagstone", 2)  # right clawed stone forepaw

    # Lower-left & lower-right companion rubble boulders anchoring all bottom 16x16 cells
    sculpt_stone_34(c, 2, 27, 13, 6, 9, "flagstone", alt_mat="kawara", tt=4, ft=2, seed=41)
    sculpt_stone_34(c, 33, 26, 12, 6, 10, "kawara", alt_mat="stone", tt=4, ft=1, seed=47)

    # Thick velvet Gothic moss cushions draping over top planes & fracture crevices
    paint_moss_blanket(c, 13, 15, 13, 6, seed=53)
    paint_moss_blanket(c, 31, 5, 11, 5, seed=59)
    paint_moss_blanket(c, 3, 27, 9, 4, seed=61)
    paint_moss_blanket(c, 34, 26, 9, 5, seed=67)

    # Thorny dark-green briar vines & vivid crimson Gothic roses blooming across stone & moss
    thick_limb(c, [(6, 22, 2), (12, 27, 2), (16, 37, 2)], "green", "foliage", "foliage", lit_t=3, mid_t=2, shd_t=0)
    thick_limb(c, [(35, 19, 2), (32, 27, 2), (36, 36, 2)], "foliage", "foliage", "green", lit_t=3, mid_t=1, shd_t=0)
    paint_rose_bloom(c, 7, 19, big=True)
    paint_rose_bloom(c, 12, 25, big=False)
    paint_rose_bloom(c, 33, 17, big=True)
    paint_rose_bloom(c, 36, 31, big=False)
    paint_rose_bloom(c, 22, 37, big=False)

    break_large_flats(c, max_run=4, preserve={"red", "pink", "maple"})
    polish_prop(c)
    clustered_foot_shadow(c, 3, 42, 41, h=2, seed=7)
    clustered_foot_shadow(c, 10, 44, 27, h=2, seed=13)
    return c


# ── 2. gm-w05-log-coffin-moss-oak (48x32, 3x2) ───────────────────────────────


def build_log_coffin_moss_oak(ramps: PaletteRamps) -> MaterialCanvas:
    """gm-w05-log-coffin-moss-oak (48x32): Fallen 3/4 rotting darkwood trunk with crimson & pale shelf fungi."""
    c = MaterialCanvas(48, 32, ramps)

    # Rear-top broken stub boughs & fern tufts (ensures top row 16x16 cells are richly populated)
    thick_limb(c, [(13, 9, 4), (9, 4, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(33, 10, 4), (38, 5, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    stamp_pad(c, 17, 5, 6, 4, "foliage", 3)
    stamp_pad(c, 18, 4, 4, 2, "moss", 4)

    # Main 3/4 horizontal-diagonal fallen ancient oak trunk (x=4..43, y=8..25)
    # Clear 7px horizontal sunlit 3/4 cylinder top deck (y=8..14) + 11px curved front bark belly (y=15..25)
    for dx in range(38):
        x = 5 + dx
        y_off = int(round(dx * 0.08))
        # Top plane (y_off + 8 .. y_off + 14)
        for dy in range(7):
            wy = y_off + 8 + dy
            mat = "cedar" if (dy in (1, 2) and (dx // 4) % 2 == 0) else "wood"
            base = 5 if dy <= 2 else (4 if dy <= 4 else 3)
            _, t = tex_cluster(x, wy, mat, base, s=21, scale=3, amt=0.38)
            c.P(x, wy, mat, t)
        # Shaded ribbed bark belly (y_off + 15 .. y_off + 24)
        for dy in range(10):
            wy = y_off + 15 + dy
            groove = (dy in (3, 7)) and ((dx + dy) % 5 != 0)
            mat = "darkwood" if (dy >= 6 or groove) else "wood"
            base = 1 if groove else (3 if dy <= 2 else (2 if dy <= 5 else 1))
            _, t = tex_cluster(x, wy, mat, base, s=33, scale=2, amt=0.40)
            c.P(x, wy, mat, max(0, t))

    # Jagged hollow coffin-like rot cavity along upper-front trunk spine (x=18..31, y=12..18)
    c.R(18, 13, 13, 5, "darkwood", 0)
    c.HL(18, 12, 12, "floorwood", 4)  # sunlit splintered upper rim of hollow
    c.HL(19, 18, 12, "cedar", 4)      # lower sunlit splinter lip catching top-left light

    # Left 3/4 elliptical fractured heartwood cut face (cx=6, cy=16, rx=3, ry=7)
    for dy in range(-7, 8):
        for dx in range(-3, 4):
            d = (dx / 3.2) ** 2 + (dy / 7.2) ** 2
            if d <= 1.0:
                if d < 0.25:
                    c.P(6 + dx, 16 + dy, "darkwood", 0)  # hollow pith core
                elif d < 0.65:
                    c.P(6 + dx, 16 + dy, "floorwood", 4 if dx <= 0 else 3)
                else:
                    c.P(6 + dx, 16 + dy, "cedar", 5 if dy < 0 else 2)

    # Right splintered root flare & damp slate stone
    sculpt_stone_34(c, 37, 19, 8, 4, 5, "kawara", alt_mat="stone", tt=4, ft=1, seed=71)

    # Thick velvet moss cushions & creeping briar vine over the log's 3/4 top deck
    paint_moss_blanket(c, 9, 7, 11, 5, seed=81)
    paint_moss_blanket(c, 29, 9, 11, 5, seed=89)
    thick_limb(c, [(11, 12, 2), (16, 19, 2), (24, 24, 2)], "moss", "foliage", "foliage", lit_t=4, mid_t=2, shd_t=1)

    # Crimson & bone-pale 3/4 tiered shelf mushrooms (bracket fungi) sprouting in stepped clusters
    # Crimson bracket fungi group (left-mid & lower-right)
    for sx, sy, sw in ((12, 16, 5), (15, 19, 4), (33, 17, 5)):
        c.HL(sx + 1, sy, sw - 1, "red", 5)
        c.HL(sx, sy + 1, sw, "red", 4)
        c.HL(sx + 1, sy + 2, sw - 1, "maple", 2)
    # Bone-pale / moonlight shelf fungi group (around hollow rim & right shoulder)
    for sx, sy, sw in ((23, 10, 5), (27, 15, 5), (36, 13, 4)):
        c.HL(sx + 1, sy, sw - 1, "coolwhite", 5)
        c.HL(sx, sy + 1, sw, "cream", 4)
        c.HL(sx + 1, sy + 2, sw - 1, "kinari", 2)

    break_large_flats(c, max_run=4, preserve={"red", "coolwhite", "cream"})
    polish_prop(c)
    clustered_foot_shadow(c, 4, 26, 41, h=2, seed=19)
    return c


# ── 3. gm-w05-stump-candle-offering (32x32, 2x2) ─────────────────────────────


def _paint_candle_with_flame(c: MaterialCanvas, x: int, y_wax: int, wax_h: int, *, tall: bool = True) -> None:
    """Paint a 3/4 melted ivory wax candle with vivid orange/yellow teardrop flame."""
    w = 4 if tall else 3
    # Wax cylinder body with 3/4 elliptical top cup & melted wax drips
    for dy in range(wax_h):
        for dx in range(w):
            tone = 5 if dx == 0 else (4 if dx < w - 1 else 2)
            mat = "cream" if (dx + dy) % 3 != 0 else "coolwhite"
            c.P(x + dx, y_wax + dy, mat, min(c.ramp_len(mat) - 1, tone))
    c.HL(x, y_wax, w, "white", 5)
    # Melted wax rivulets cascading down front
    c.VL(x + 1, y_wax + wax_h, 3 if tall else 2, "cream", 5)
    c.P(x + 2, y_wax + wax_h, "kinari", 3)

    # Vivid flickering orange/yellow flame hook above wick
    fy = y_wax - (5 if tall else 4)
    c.HL(x + 1, fy, 2, "orange", 4)
    c.HL(x, fy + 1, w, "orange", 5)
    c.HL(x + 1, fy + 1, 2, "yellow", 5)
    c.HL(x, fy + 2, w, "orange", 4)
    c.HL(x + 1, fy + 2, 2, "yellow", 4)
    c.HL(x + 1, fy + 3, 2, "orange", 3)
    if tall:
        c.HL(x + 1, fy + 4, 2, "red", 4)


def build_stump_candle_offering(ramps: PaletteRamps) -> MaterialCanvas:
    """gm-w05-stump-candle-offering (32x32): 3/4 mossy oak stump topped with two burning wax candles."""
    c = MaterialCanvas(32, 32, ramps)

    # Gnarled 3/4 stump cylinder + flaring root toes (cx=16, top plane y=11..18, bark wall y=18..26)
    c.cyl3(16, 14, 9, 4, 10, "wood", top_t=4, seed=19)

    # Re-sculpt broad 3/4 cut-heartwood top table (cx=16, cy=14, rx=8, ry=4) with warm candlelit glow
    for dy in range(-4, 5):
        for dx in range(-8, 9):
            d = (dx / 8.3) ** 2 + (dy / 4.2) ** 2
            if d <= 1.0:
                if d > 0.78:
                    c.P(16 + dx, 14 + dy, "wood", 5 if dy > 0 else 2)
                elif abs(d - 0.42) < 0.13:
                    c.P(16 + dx, 14 + dy, "cha", 5 if dx < 2 else 4)  # warm candle-lit growth ring
                else:
                    c.P(16 + dx, 14 + dy, "floorwood", 5 if dx <= 1 else 4)

    # Flared gnarled 3/4 root buttresses gripping ground & damp stone
    thick_limb(c, [(10, 19, 4), (6, 24, 4), (4, 27, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(15, 21, 4), (14, 26, 4), (13, 28, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0)
    thick_limb(c, [(21, 19, 4), (25, 24, 4), (27, 27, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    c.R(10, 23, 3, 5, "darkwood", 0)
    c.R(18, 23, 3, 5, "darkwood", 0)

    # Lush Gothic moss cushions & small offering rose on stump skirt
    paint_moss_blanket(c, 6, 16, 7, 5, seed=29)
    paint_moss_blanket(c, 20, 21, 7, 5, seed=37)
    paint_rose_bloom(c, 8, 22, big=False)

    # Pooled melted wax puddle on the 3/4 stump top & dripping over the front bevel
    stamp_pad(c, 11, 13, 9, 3, "cream", 4)
    c.VL(14, 17, 5, "cream", 5)
    c.VL(15, 17, 4, "kinari", 3)
    c.VL(19, 17, 3, "cream", 4)

    # Two staggered burning wax candles on the flat 3/4 stump top (left taller, right shorter)
    _paint_candle_with_flame(c, 12, 8, 6, tall=True)
    _paint_candle_with_flame(c, 18, 10, 5, tall=False)

    break_large_flats(c, max_run=4, preserve={"orange", "yellow", "cream", "white", "red"})
    polish_prop(c, preserve_mats={"orange", "yellow", "cream", "white"})
    clustered_foot_shadow(c, 4, 28, 24, h=2, seed=23)
    return c


# ── 4. gm-w05-water-gothic-fountain-pool (64x48, 4x3) ────────────────────────


def build_water_gothic_fountain_pool(ramps: PaletteRamps) -> MaterialCanvas:
    """gm-w05-water-gothic-fountain-pool (64x48): Ruined 3/4 carved Gothic fountain basin with blue water & rose petals."""
    c = MaterialCanvas(64, 48, ramps)

    # Outer 3/4 octagonal Gothic carved stone basin rim (x=5..58, y=10..39)
    for y in range(10, 40):
        dy_c = (y - 24.5) / 14.5
        span = int(round(26.5 * math.sqrt(max(0.0, 1.0 - dy_c * dy_c * 0.88))))
        for x in range(32 - span, 32 + span + 1):
            wx, wy = x, y
            if y >= 34:
                # 6px carved Gothic front stone apron wall with recessed quatrefoil panels
                panel = ((x - 10) % 9 in (2, 3, 4, 5)) and (35 <= y <= 38)
                mat = "kawara" if (panel or x > 42) else "stone"
                base = 1 if panel else (3 if x < 30 else 2)
                _, t = tex_cluster(wx, wy, mat, base, s=41, scale=2, amt=0.42)
                c.P(wx, wy, mat, max(0, t))
            else:
                # Wide 3/4 horizontal carved stone coping rim
                mat = "flagstone" if ((x // 4 + y // 3) % 3 == 0) else "stone"
                base = 5 if (y < 22 and x < 36) else 4
                _, t = tex_cluster(wx, wy, mat, base, s=43, scale=2, amt=0.40)
                c.P(wx, wy, mat, t)

    # Inner recessed 3/4 basin water pool (cx=32, cy=22, rx=21, ry=9) — rich moonlight `blue` water hook!
    for y in range(13, 32):
        ny = (y - 22.0) / 9.2
        span = int(round(21.0 * math.sqrt(max(0.0, 1.0 - ny * ny))))
        for x in range(32 - span, 32 + span + 1):
            if y <= 14:
                # Recessed wet north inner stone wall above water line
                c.P(x, y, "kawara", 1 if x > 32 else 2)
            else:
                # Shimmering 3/4 moonlight-blue water surface (stepped 2-4px wave bands)
                d_center = math.hypot((x - 31) / 2.2, y - 22)
                band = int(d_center) % 4
                if band == 0 and y < 29:
                    mat, t = "blue", 5 if x < 36 else 4
                elif band == 1:
                    mat, t = "blue", 4 if y < 25 else 3
                elif band == 2:
                    mat, t = "blue", 3 if x < 40 else 2
                else:
                    mat, t = "blue", 2 if y < 28 else 1
                if ((x // 3 + y // 2) % 7 == 0) and 17 <= y <= 28:
                    mat, t = "glass", 5
                c.P(x, y, mat, t)

    # Bright 1px stone coping front bevel along south inner & outer rim
    c.HL(14, 32, 35, "concrete", 5)

    # Central weathered 3/4 Gothic quatrefoil spout pedestal rising from upper-center pool (x=25..38, y=3..22)
    sculpt_stone_34(c, 26, 4, 12, 5, 11, "stone", alt_mat="concrete", tt=5, ft=3, seed=55)
    sculpt_stone_34(c, 24, 15, 16, 4, 4, "flagstone", alt_mat="stone", tt=4, ft=2, seed=59)
    # Cascading vertical moonlight-blue water spouts pouring from upper bowl into main pool (>=6px tall for waterfall hook!)
    for wx in (27, 28, 35, 36):
        for wy in range(10, 21):
            wt = 5 if ((wy + wx) // 2) % 2 == 0 else 3
            c.P(wx, wy, "blue", wt)
    stamp_pad(c, 26, 20, 4, 2, "glass", 6)
    stamp_pad(c, 34, 20, 4, 2, "glass", 6)

    # Breached front-left stone rim & overflowing moonlight-blue cascade + foreground puddle (x=14..29, y=31..44)
    for wy in range(31, 39):
        for wx in range(18, 24):
            c.P(wx, wy, "blue", 5 if (wx + wy) % 3 == 0 else (4 if wx < 21 else 2))
    for py in range(39, 45):
        p_span = 8 - abs(py - 41) * 2
        for px in range(21 - p_span, 21 + p_span + 1):
            c.P(px, py, "blue", 4 if (px + py) % 3 == 0 else (3 if py < 43 else 2))
    stamp_pad(c, 19, 39, 4, 2, "glass", 5)

    # Flanking mossy rubble stones & thick velvet moss cushions on left/right coping wings
    sculpt_stone_34(c, 3, 28, 10, 5, 7, "kawara", alt_mat="flagstone", tt=4, ft=2, seed=63)
    sculpt_stone_34(c, 51, 29, 10, 5, 7, "flagstone", alt_mat="kawara", tt=3, ft=1, seed=67)
    paint_moss_blanket(c, 7, 15, 10, 6, seed=71)
    paint_moss_blanket(c, 46, 16, 11, 6, seed=73)
    paint_moss_blanket(c, 39, 31, 11, 5, seed=79)
    paint_moss_blanket(c, 27, 3, 7, 3, seed=83)

    # Blooming crimson roses on mossy rim + floating crimson rose petals on blue water
    paint_rose_bloom(c, 8, 20, big=True)
    paint_rose_bloom(c, 49, 21, big=False)
    for rx, ry in ((18, 23), (39, 25), (29, 28), (22, 41)):
        c.HL(rx, ry, 2, "red", 5)
        c.HL(rx + 1, ry + 1, 2, "maple", 3)

    break_large_flats(c, max_run=4, preserve={"blue", "glass", "red", "maple"})
    polish_prop(c, preserve_mats={"blue", "glass"})
    clustered_foot_shadow(c, 4, 40, 13, h=2, seed=31)
    clustered_foot_shadow(c, 29, 40, 31, h=2, seed=37)
    return c


# ── 5. gm-w05-water-weeping-brook (48x32, 3x2) ───────────────────────────────


def build_water_weeping_brook(ramps: PaletteRamps) -> MaterialCanvas:
    """gm-w05-water-weeping-brook (48x32): 3/4 slate-banked forest stream pool with deep blue shimmering water."""
    c = MaterialCanvas(48, 32, ramps)

    # Meandering diagonal-horizontal 3/4 forest brook water bed (x=2..45, y=4..28) — rich `blue` water hook!
    for y in range(4, 29):
        shift = int(round(math.sin(y * 0.22) * 3.0))
        x0 = max(2, 4 + shift - (2 if 10 <= y <= 22 else 0))
        x1 = min(45, 43 + shift + (2 if 9 <= y <= 23 else 0))
        if y in (4, 28):
            x0 += 6
            x1 -= 6
        elif y in (5, 27):
            x0 += 3
            x1 -= 3
        for x in range(x0, x1 + 1):
            # Deep submerged north bank shadow -> mid Prussian azure -> shimmering moonlight ribbon
            flow = ((x // 3) + (y // 2)) % 5
            if y <= 8 or x >= x1 - 2:
                mat, t = "blue", 1 if flow < 2 else 2
            elif flow == 0 and 10 <= y <= 23:
                mat, t = "blue", 5
            elif flow in (1, 2):
                mat, t = "blue", 4 if y < 21 else 3
            else:
                mat, t = "blue", 3 if x < 30 else 2
            if flow == 0 and ((x + y) % 7 == 0) and 11 <= y <= 21:
                mat, t = "glass", 5
            c.P(x, y, mat, t)

    # Upper-left & upper-right 3/4 layered Prussian slate stream banks (flat horizontal top + wet dark front wall!)
    sculpt_stone_34(c, 3, 2, 18, 5, 4, "kawara", alt_mat="stone", tt=5, ft=1, seed=101)
    sculpt_stone_34(c, 22, 3, 15, 4, 4, "stone", alt_mat="flagstone", tt=4, ft=1, seed=103)
    sculpt_stone_34(c, 35, 5, 10, 5, 4, "kawara", alt_mat="ibushi", tt=4, ft=1, seed=107)

    # Mid-stream 3/4 mossy slate stepping stone (flat sunlit top plane y=13..16, wet vertical wall y=17..19)
    sculpt_stone_34(c, 19, 13, 10, 4, 3, "stone", alt_mat="kawara", tt=5, ft=1, seed=109)
    stamp_pad(c, 16, 15, 3, 2, "glass", 5)  # upstream current glint arc wrapping stone nose

    # Foreground lower-left & lower-right 3/4 slate bank ledges framing the shimmering pool
    sculpt_stone_34(c, 4, 21, 16, 5, 4, "stone", alt_mat="flagstone", tt=5, ft=2, seed=113)
    sculpt_stone_34(c, 27, 22, 17, 4, 4, "kawara", alt_mat="stone", tt=4, ft=1, seed=127)

    # Damp dark-emerald moss cushions & fallen crimson rose on the slate stream banks
    paint_moss_blanket(c, 5, 2, 11, 4, seed=131)
    paint_moss_blanket(c, 36, 5, 8, 4, seed=137)
    paint_moss_blanket(c, 6, 21, 9, 4, seed=139)
    paint_moss_blanket(c, 31, 22, 10, 3, seed=149)
    paint_rose_bloom(c, 13, 21, big=False)

    break_large_flats(c, max_run=3, preserve={"glass", "red"})
    polish_prop(c, preserve_mats={"blue", "glass"})
    clustered_foot_shadow(c, 5, 29, 39, h=2, seed=41)
    return c


# ── 6. gm-w05-ruin-wrought-gaslamp (32x48, 2x3) ──────────────────────────────


def build_ruin_wrought_gaslamp(ramps: PaletteRamps) -> MaterialCanvas:
    """gm-w05-ruin-wrought-gaslamp (32x48): 3/4 ornate dark-iron Gothic lamp post with warm amber flame."""
    c = MaterialCanvas(32, 48, ramps)

    # 1. Grounded 3/4 carved stone plinth base (x=8..23, y=34..43: 4px flat 3/4 top + 6px carved front)
    sculpt_stone_34(c, 8, 34, 16, 4, 6, "stone", alt_mat="flagstone", tt=5, ft=2, seed=151)
    paint_moss_blanket(c, 8, 34, 8, 4, seed=157)

    # Moulded wrought-iron bell pedestal foot sitting on stone plinth top (x=11..20, y=29..36)
    sculpt_stone_34(c, 11, 31, 10, 2, 4, "kuro", alt_mat="steel", tt=5, ft=2, seed=163)

    # 2. Fluted wrought-iron Gothic lamp post shaft (x=14..17, y=18..31) + ornate scroll cross-arms
    for wy in range(18, 32):
        c.P(14, wy, "steel", 5 if wy % 4 != 0 else 6)
        c.P(15, wy, "kuro", 4 if wy % 3 != 0 else 5)
        c.P(16, wy, "kuro", 2)
        c.P(17, wy, "kuro", 1)
    # Ornate wrought-iron cross-bar & C-scroll brackets at y=20..24 (widens upper-mid silhouette cleanly)
    c.HL(9, 20, 14, "steel", 5)
    c.HL(9, 21, 14, "kuro", 2)
    c.R(8, 19, 2, 3, "steel", 6)
    c.R(22, 19, 2, 3, "kuro", 3)
    thick_limb(c, [(10, 21, 2), (13, 24, 2)], "steel", "kuro", "kuro", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(21, 21, 2), (18, 24, 2)], "kuro", "kuro", "kuro", lit_t=3, mid_t=2, shd_t=1)

    # Warm amber lantern bounce-light collar on iron capital (y=17..19)
    c.HL(12, 18, 8, "cha", 5)
    c.HL(13, 19, 6, "orange", 2)

    # 3. Hexagonal 3/4 Gothic lantern head (x=9..22, y=2..18)
    # Pointed iron finial spire + tiered 3/4 sloped metal hood (y=2..8)
    c.R(15, 2, 2, 2, "steel", 6)
    c.HL(13, 4, 6, "steel", 5)
    c.HL(11, 5, 10, "steel", 5)
    c.HL(11, 5, 4, "steel", 6)
    c.HL(9, 6, 14, "kuro", 4)
    c.HL(9, 6, 6, "steel", 5)
    c.HL(8, 7, 16, "kuro", 2)
    c.HL(9, 8, 14, "kuro", 1)

    # Glowing glass lantern chamber (x=10..21, y=9..16) with vivid `orange`/`yellow` gas-flame mantle!
    for wy in range(9, 17):
        inset = 1 if wy >= 15 else 0
        for wx in range(10 + inset, 22 - inset):
            d = math.hypot(wx - 15.5, (wy - 12.5) * 1.1)
            if d <= 1.8:
                c.P(wx, wy, "yellow", 5)
            elif d <= 3.1:
                c.P(wx, wy, "orange", 5)
            elif d <= 4.5:
                c.P(wx, wy, "orange", 4 if wx < 16 else 3)
            else:
                c.P(wx, wy, "cha", 6 if wx < 15 else 4)

    # Crisp wrought-iron corner mullions framing the glowing glass without drowning the flame
    c.VL(10, 9, 6, "steel", 4)
    c.VL(15, 9, 7, "kuro", 2)
    c.VL(21, 9, 6, "kuro", 1)
    c.HL(11, 17, 10, "kuro", 2)

    # Climbing thorny rose vine wrapping the lower iron shaft & stone plinth
    thick_limb(c, [(11, 39, 2), (14, 33, 2), (17, 27, 2)], "foliage", "green", "foliage", lit_t=4, mid_t=2, shd_t=1)
    paint_rose_bloom(c, 17, 36, big=False)
    paint_rose_bloom(c, 11, 27, big=False)

    break_large_flats(c, max_run=4, preserve={"orange", "yellow", "cha", "red"})
    polish_prop(c, preserve_mats={"orange", "yellow", "cha"})
    clustered_foot_shadow(c, 7, 44, 18, h=2, seed=47)
    return c


# ── 7. gm-w05-craft-candelabra-brazier (32x32, 2x2) ──────────────────────────


def build_craft_candelabra_brazier(ramps: PaletteRamps) -> MaterialCanvas:
    """gm-w05-craft-candelabra-brazier (32x32): 3/4 Gothic stone-pedestal bronze brazier with orange-gold flames."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Stepped 3/4 Gothic carved stone pedestal base (x=6..25, y=19..27)
    sculpt_stone_34(c, 6, 22, 20, 3, 4, "stone", alt_mat="flagstone", tt=5, ft=2, seed=173)
    sculpt_stone_34(c, 9, 18, 14, 2, 4, "flagstone", alt_mat="stone", tt=4, ft=2, seed=179)
    paint_moss_blanket(c, 6, 22, 7, 3, seed=181)

    # 2. Ornate 3/4 dark-bronze & wrought-iron clawed fire basin (x=5..26, y=11..19)
    for wy in range(12, 19):
        shrink = max(0, wy - 14)
        for wx in range(6 + shrink, 26 - shrink):
            nx = (wx - 16) / 10.0
            if wy == 12:
                c.P(wx, wy, "cha" if nx < 0.2 else "kuro", 6 if nx < -0.2 else 4)
            elif wy == 15:
                # Warm bronze decorative relief band
                c.P(wx, wy, "cha", 5 if nx < 0 else (4 if nx < 0.4 else 2))
            else:
                mat = "steel" if nx < -0.35 else ("kuro" if nx > 0.25 else "ibushi")
                tone = 5 if nx < -0.35 else (3 if nx < 0.25 else 1)
                c.P(wx, wy, mat, tone)

    # Side Gothic iron scroll handles / candelabra prongs flanking the basin
    stamp_pad(c, 4, 12, 3, 3, "steel", 5)
    stamp_pad(c, 25, 12, 3, 3, "kuro", 3)

    # 3. Elliptical 3/4 open brazier coal bed (x=7..24, y=10..14) glowing with crimson-amber embers
    for wy in range(10, 15):
        span = 9 - abs(wy - 12) * 2
        for wx in range(16 - span, 16 + span):
            sel = (wx // 2 + wy) % 3
            if sel == 0:
                c.P(wx, wy, "orange", 4)
            elif sel == 1:
                c.P(wx, wy, "red", 4)
            else:
                c.P(wx, wy, "orange", 3)
    # Bright bronze front rim bevel below ember bed
    c.HL(8, 14, 16, "cha", 6)

    # 4. Roaring stepped 3/4 tongues of vivid `orange`/`yellow` flame rising from the brazier (y=3..11)
    # Left-center main flame tongue
    c.HL(13, 3, 2, "orange", 4)
    c.HL(12, 4, 4, "orange", 5)
    c.HL(11, 5, 6, "orange", 5)
    c.HL(13, 5, 2, "yellow", 5)
    c.HL(10, 6, 8, "orange", 4)
    c.HL(12, 6, 4, "yellow", 5)
    # Right secondary flame tongue + lower left tongue
    c.HL(19, 5, 2, "orange", 4)
    c.HL(18, 6, 4, "orange", 5)
    c.HL(9, 7, 13, "orange", 4)
    c.HL(12, 7, 4, "yellow", 5)
    c.HL(18, 7, 3, "yellow", 4)
    c.HL(8, 8, 15, "orange", 4)
    c.HL(11, 8, 6, "yellow", 5)
    c.HL(18, 8, 3, "orange", 5)
    c.HL(8, 9, 16, "orange", 3)
    c.HL(11, 9, 8, "orange", 5)
    c.HL(13, 9, 4, "yellow", 4)

    break_large_flats(c, max_run=4, preserve={"orange", "yellow", "red", "cha"})
    polish_prop(c, preserve_mats={"orange", "yellow", "red"})
    clustered_foot_shadow(c, 6, 27, 20, h=2, seed=53)
    return c


# ── 8. gm-w05-fungi-phantom-glow (32x32, 2x2) ────────────────────────────────


def _paint_glow_shroom(
    c: MaterialCanvas,
    cx: int,
    cy_cap: int,
    rx: int,
    ry: int,
    stalk_h: int,
    *,
    sway: int = 0,
    blue_tint: bool = False,
) -> None:
    """Paint one 3/4 bioluminescent mushroom with glowing teal/blue umbrella cap, pale gills & curved stalk."""
    # Curved pale-cyan luminescent stalk first (underneath cap)
    for sy in range(stalk_h):
        sx = cx + (sway if sy >= stalk_h // 2 else 0)
        c.P(sx - 1, cy_cap + ry + sy, "glass", 5 if sy < 2 else 4)
        c.P(sx, cy_cap + ry + sy, "teal" if not blue_tint else "blue", 3)

    # 3/4 domed glowing umbrella cap (vivid `teal` & `blue` glow hook!)
    main_m = "blue" if blue_tint else "teal"
    alt_m = "teal" if blue_tint else "blue"
    for dy in range(-ry, ry + 1):
        span = int(round(rx * math.sqrt(max(0.0, 1.0 - (dy / max(1.0, ry + 0.4)) ** 2))))
        for dx in range(-span, span + 1):
            px, py = cx + dx, cy_cap + dy
            if dy == ry:
                # Subtle 3/4 recessed gilled underside rim
                c.P(px, py, "glass", 3 if dx > 0 else 4)
            elif dy <= -ry + 1 and dx <= 1:
                c.P(px, py, "coolwhite" if (dx == -1 and dy == -ry + 1) else main_m, 5)
            elif dx < 0 and dy <= 0:
                c.P(px, py, main_m, 5)
            elif dx > span // 2 or dy == ry - 1:
                c.P(px, py, alt_m, 3)
            else:
                c.P(px, py, main_m, 4)


def build_fungi_phantom_glow(ramps: PaletteRamps) -> MaterialCanvas:
    """gm-w05-fungi-phantom-glow (32x32): Eerie cyan-blue glowing mushrooms clustered around a mossy skull stone."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Mossy 3/4 skull-shaped weathered limestone boulder (x=9..24, y=10..26)
    # Broad rounded 3/4 cranium top plane (y=10..16) + angled cheekbones & recessed dark eye/nasal sockets (y=17..25)
    sculpt_stone_34(c, 10, 11, 14, 6, 9, "stone", alt_mat="coolwhite", tt=5, ft=3, seed=191)
    # Tapered lower jaw/cheek contour & dark skull hollows
    c.R(10, 23, 2, 3, None)
    c.R(22, 23, 2, 3, None)
    c.R(12, 18, 3, 3, "kuro", 0)      # left skull eye socket
    c.R(18, 18, 3, 3, "kuro", 0)      # right skull eye socket
    c.R(16, 21, 2, 2, "kuro", 1)      # nasal cavity
    c.HL(13, 24, 8, "kawara", 2)      # weathered tooth/jaw ridges
    # Soft cyan bioluminescent bounce-light catching left/right stone brow & cheek
    stamp_pad(c, 10, 16, 3, 2, "glass", 5)
    stamp_pad(c, 21, 17, 3, 2, "teal", 4)

    # Thick dark-emerald moss cushion crowning the skull cranium & damp base hummock
    paint_moss_blanket(c, 11, 10, 11, 4, seed=197)
    paint_moss_blanket(c, 5, 22, 22, 5, seed=199)

    # 2. Five staggered 3/4 glowing phantom mushrooms (`teal` + `blue` glow hook!) arching around the skull stone
    _paint_glow_shroom(c, 8, 9, 4, 3, 7, sway=1, blue_tint=False)     # tall upper-left teal king cap
    _paint_glow_shroom(c, 6, 17, 3, 2, 5, sway=1, blue_tint=True)     # mid-left azure cap
    _paint_glow_shroom(c, 24, 12, 4, 3, 7, sway=-1, blue_tint=True)   # upper-right azure-cyan cap
    _paint_glow_shroom(c, 26, 20, 3, 2, 4, sway=-1, blue_tint=False)  # lower-right teal cap
    _paint_glow_shroom(c, 14, 22, 3, 2, 3, sway=0, blue_tint=False)   # foreground young glowing sprout

    break_large_flats(c, max_run=4, preserve={"teal", "blue", "glass", "coolwhite"})
    polish_prop(c, preserve_mats={"teal", "blue", "glass", "coolwhite"})
    clustered_foot_shadow(c, 5, 27, 23, h=2, seed=61)
    return c


BUILDERS = {
    "gm-w05-rock-gargoyle-moss": build_rock_gargoyle_moss,
    "gm-w05-log-coffin-moss-oak": build_log_coffin_moss_oak,
    "gm-w05-stump-candle-offering": build_stump_candle_offering,
    "gm-w05-water-gothic-fountain-pool": build_water_gothic_fountain_pool,
    "gm-w05-water-weeping-brook": build_water_weeping_brook,
    "gm-w05-ruin-wrought-gaslamp": build_ruin_wrought_gaslamp,
    "gm-w05-craft-candelabra-brazier": build_craft_candelabra_brazier,
    "gm-w05-fungi-phantom-glow": build_fungi_phantom_glow,
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, fn in BUILDERS.items():
        canvas = fn(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
