#!/usr/bin/env python3
"""DE05 de05_b03 generator: Oasis Fern, Eroded Sandstone Outcrop, Fallen Palm Log,
Amber Resin Stump, Mirage Lotus Spring, Stepped Wadi Trickle, Brass Lantern Pillar & Nomad Campfire.

Sprites (8, locked to fable-city.json):
  1. de-w05-fern-oasis-fronds        (32x32, 2x2, formClass=A)
  2. de-w05-rock-sandstone-arch-sm   (48x48, 3x3, formClass=B)  [basePng for de05_v02]
  3. de-w05-log-palm-moss            (48x32, 3x2, formClass=B)
  4. de-w05-stump-amber-resin        (32x32, 2x2, formClass=B)
  5. de-w05-water-mirage-spring      (64x48, 4x3, formClass=B)  [blue water hook]
  6. de-w05-water-wadi-trickle       (48x32, 3x2, formClass=B)  [blue water hook]
  7. de-w05-ruin-brass-lantern-pillar(32x48, 2x3, formClass=B)  [orange/yellow flame hook]
  8. de-w05-craft-nomad-campfire     (32x32, 2x2, formClass=B)  [orange/yellow flame hook]
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped >=2x2 chamfered cluster block (zero 1px confetti)."""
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
    """Sculpt a curved 2-5px 3D stem, root, log, or bracket with 45-deg top-left lighting."""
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


def sculpt_sandstone_34(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    top_mat: str = "cream",
    warm_mat: str = "straw",
    face_mat: str = "cedar",
    shd_mat: str = "cha",
    tt: int = 5,
    ft: int = 4,
    seed: int = 1,
) -> None:
    """Sculpt a warm 3/4 desert sandstone mesa/block with clear horizontal top plane, sunlit bevel, & eroded strata."""
    nt = c.ramp_len(top_mat)
    hi = min(nt - 1, tt + 1)

    # 1. Clear horizontal 3/4 sandstone top plane (sunlit top-left cream/straw clusters)
    for dy in range(top_h):
        inset_l = 2 if (dy == 0 and w >= 9) else (1 if (dy in (0, top_h - 1) and w >= 5) else 0)
        inset_r = 2 if (dy == 0 and w >= 8) else (1 if (dy == 1 and w >= 10) else 0)
        for dx in range(inset_l, max(inset_l + 2, w - inset_r)):
            wx, wy = x + dx, y + dy
            use_warm = (h32(wx // 3, wy // 2, seed + 7) % 3 == 0)
            m_cur = warm_mat if use_warm else top_mat
            tb = min(c.ramp_len(m_cur) - 2, tt - (1 if dx > (w * 2) // 3 else 0))
            _, t = tex_cluster(wx, wy, m_cur, tb, s=seed + 13, scale=3, amt=0.32)
            c.P(wx, wy, m_cur, max(2, min(c.ramp_len(m_cur) - 1, t)))

    if w >= 6 and top_h >= 3:
        stamp_pad(c, x + 2, y + 1, max(3, (w * 2) // 5), max(2, top_h // 2), top_mat, hi)
    # Crisp 1px sunlit front lip bevel separating horizontal top plane from vertical cliff front
    c.HL(x + 1, y + top_h - 1, max(2, w - 3), top_mat, hi)

    # 2. Wind-eroded sedimentary 3/4 vertical front face (horizontal ochre/tan strata bands + right-side shade)
    for dy in range(front_h):
        inset_l = 1 if (dy == front_h - 1 and w >= 6) else 0
        inset_r = 1 if (dy >= front_h - 2 and w >= 7) else 0
        is_groove = (dy > 0 and dy < front_h - 1 and dy % 4 == 2)
        for dx in range(inset_l, max(inset_l + 2, w - inset_r)):
            wx, wy = x + dx, y + top_h + dy
            rt_shd = dx >= (w * 2) // 3
            if dy == 0:
                # Overhang under-lip crease
                c.P(wx, wy, shd_mat, 3 if not rt_shd else 2)
            elif is_groove:
                c.P(wx, wy, shd_mat if not rt_shd else "soil", 3 if not rt_shd else 1)
            else:
                m_cur = shd_mat if (rt_shd or (h32(wx // 4, wy // 2, seed + 29) % 3 == 0)) else face_mat
                tb = (ft - 2) if rt_shd else (ft - 1 if dy >= front_h - 2 else ft)
                tb = max(1, min(c.ramp_len(m_cur) - 2, tb))
                _, t = tex_cluster(wx, wy, m_cur, tb, s=seed + 41, scale=3, amt=0.34)
                c.P(wx, wy, m_cur, max(1, min(c.ramp_len(m_cur) - 1, t)))


def paint_oasis_moss(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, cool: bool = False, seed: int = 1) -> None:
    """Paint a damp 3/4 oasis moss/succulent cushion in 2-4px stepped clusters."""
    mat_a = "green" if cool else "moss"
    mat_b = "teal" if cool else "foliage"
    for dy in range(h):
        inset = 1 if (dy in (0, h - 1) and w >= 5) else 0
        for dx in range(inset, max(inset + 2, w - inset)):
            wx, wy = x + dx, y + dy
            mat = mat_b if (h32(wx // 3, wy // 2, seed) % 3 == 0) else mat_a
            base = 4 if (dy < h // 2 and dx < (w * 3) // 5) else (3 if dy < h - 1 else 2)
            _, t = tex_cluster(wx, wy, mat, base, s=seed + 17, scale=3, amt=0.32)
            c.P(wx, wy, mat, max(1, min(c.ramp_len(mat) - 1, t)))
    stamp_pad(c, x + 1, y, max(2, w // 3), 2, mat_a, 5)


def clustered_foot_shadow(c: MaterialCanvas, x: int, y: int, w: int, *, h: int = 2, seed: int = 1) -> None:
    """Paint a grounded 2px opaque contact shadow modulated across ink/soil/pavement so fl stays low."""
    for dy in range(h):
        inset = 1 if (dy == h - 1 and w >= 6) else 0
        for dx in range(inset, max(inset, w - inset)):
            px, py = x + dx, y + dy
            if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                band = ((dx + seed) // 4 + dy) % 3
                mat, tone = ("ink", 0) if band == 0 else (("soil", 0) if band == 1 else ("ink", 1))
                c.P(px, py, mat, tone)


def polish_canvas(c: MaterialCanvas, *, preserve_mats: tuple[str, ...] = ("ink", "yellow", "orange")) -> None:
    """Eliminate 1px isolated speckles and apply Derek Yu v3.1 directional bottom-right sel-out."""
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] in preserve_mats:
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
    cy_mid = c.h * 0.50
    for y in range(c.h):
        for x in range(c.w):
            cur = snap[y][x]
            if cur is None or cur[0] in preserve_mats:
                continue
            mat, tone = cur
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if dn_e or (rt_e and not up_e and y >= cy_mid):
                floor_t = 1 if (x // 3) % 2 == 0 else 0
                c.P(x, y, mat, min(tone, floor_t))
            elif rt_e and not up_e:
                c.P(x, y, mat, min(tone, max(1, tone - 1)))
            elif (up_e or lf_e) and x < c.w * 0.65 and y < c.h * 0.45:
                c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, 3)))


def paint_fern_frond(
    c: MaterialCanvas,
    pts: list[tuple[int, int]],
    *,
    mat_hi: str = "green",
    mat_lo: str = "foliage",
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    pinna_dir: int = 1,
) -> None:
    """Sculpt an arching 3/4 serrated oasis fern frond with chunky 2-4px pinnae leaflets."""
    for idx in range(len(pts) - 1):
        x0, y0 = pts[idx]
        x1, y1 = pts[idx + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            px = int(round(x0 + (x1 - x0) * s / steps))
            py = int(round(y0 + (y1 - y0) * s / steps))
            t_cur = top_t if (idx == 0 and s < steps // 2) else mid_t
            c.R(px, py, 2, 2, mat_hi, t_cur)
            if (idx * steps + s) % 3 == 0:
                # Serrated 3x2 lateral leaflet tabs
                lx = px + (-2 if pinna_dir < 0 else 1)
                c.R(lx, py, 3, 2, mat_hi if py < 16 else mat_lo, t_cur)
                c.HL(lx, py + 2, 3, mat_lo, shd_t)


def build_fern_oasis_fronds(ramps: PaletteRamps) -> MaterialCanvas:
    """de-w05-fern-oasis-fronds (32x32): Lush 3/4 cool-green oasis fern cluster beside damp sandstone."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Rear-right damp 3/4 desert sandstone ledge (x=15..29, y=12..27 -> clear 5px 3/4 top plane!)
    sculpt_sandstone_34(c, 15, 13, 14, 5, 8, top_mat="cream", warm_mat="straw", face_mat="cedar", shd_mat="cha", tt=5, ft=4, seed=11)
    # Damp seep dark band & cool teal-moss blanket over sandstone corner
    c.R(16, 22, 12, 4, "soil", 2)
    paint_oasis_moss(c, 16, 12, 8, 4, cool=True, seed=19)

    # 2. Deep shaded fern crown pocket & back cool-teal fronds (y=5..25)
    stamp_pad(c, 8, 16, 12, 9, "foliage", 1)
    stamp_pad(c, 6, 13, 12, 8, "teal", 1)
    paint_fern_frond(c, [(13, 17), (9, 10), (4, 6)], mat_hi="teal", mat_lo="midori", top_t=4, mid_t=3, shd_t=1, pinna_dir=-1)
    paint_fern_frond(c, [(15, 16), (18, 9), (23, 6)], mat_hi="midori", mat_lo="foliage", top_t=4, mid_t=3, shd_t=1, pinna_dir=1)
    paint_fern_frond(c, [(14, 16), (14, 8), (13, 3)], mat_hi="green", mat_lo="teal", top_t=5, mid_t=4, shd_t=1, pinna_dir=-1)

    # 3. Sunlit overarching 3/4 foreground cool-green fern fronds radiating in 5 distinct directions
    paint_fern_frond(c, [(12, 19), (7, 15), (2, 16)], mat_hi="green", mat_lo="foliage", top_t=5, mid_t=4, shd_t=2, pinna_dir=-1)
    paint_fern_frond(c, [(13, 20), (8, 22), (3, 25)], mat_hi="green", mat_lo="teal", top_t=5, mid_t=3, shd_t=1, pinna_dir=-1)
    paint_fern_frond(c, [(15, 20), (14, 24), (11, 27)], mat_hi="foliage", mat_lo="green", top_t=6, mid_t=4, shd_t=1, pinna_dir=-1)
    paint_fern_frond(c, [(16, 19), (21, 20), (26, 23)], mat_hi="teal", mat_lo="foliage", top_t=4, mid_t=3, shd_t=1, pinna_dir=1)

    # Central unfurling bright lime-green fiddlehead spirals (chunky 3x3 curls)
    c.R(12, 13, 3, 3, "foliage", 6)
    c.P(14, 14, "green", 3)
    c.R(16, 14, 3, 3, "green", 5)
    c.P(17, 15, "teal", 2)

    # Damp sandstone pebble & tiny oasis dew-blossom at front-right
    sculpt_sandstone_34(c, 20, 23, 8, 3, 3, top_mat="straw", warm_mat="cedar", face_mat="cha", shd_mat="soil", tt=4, ft=3, seed=37)
    c.R(6, 25, 3, 2, "teal", 5)

    polish_canvas(c)
    clustered_foot_shadow(c, 3, 27, 26, h=2, seed=4)
    return c


def build_rock_sandstone_arch_sm(ramps: PaletteRamps) -> MaterialCanvas:
    """de-w05-rock-sandstone-arch-sm (48x48): Layered 3/4 warm ochre-and-tan eroded desert sandstone outcrop with shaded alcove.
    Occupies all 9 16x16 cells cleanly (basePng for -v2/-v3 in de05_v02).
    """
    c = MaterialCanvas(48, 48, ramps)

    # 1. Rear-right secondary eroded sandstone buttress (occupies top-right cell (2,0) & mid-right (2,1))
    sculpt_sandstone_34(
        c, 26, 8, 18, 6, 16,
        top_mat="straw", warm_mat="cream", face_mat="cedar", shd_mat="cha",
        tt=5, ft=4, seed=13,
    )
    # Warm terracotta-ochre ironstone band across upper strata
    c.R(28, 17, 14, 2, "rooftile", 4)
    c.R(36, 18, 6, 2, "brick", 4)

    # 2. Towering main upper-left 3/4 sandstone mesa caprock (x=4..34, y=4..32 -> wide 8px horizontal plateau top!)
    sculpt_sandstone_34(
        c, 4, 4, 30, 8, 20,
        top_mat="cream", warm_mat="straw", face_mat="cedar", shd_mat="cha",
        tt=5, ft=4, seed=27,
    )
    # Sunlit top-left desert wind-scoured ridge & shallow sand-pocket depression on horizontal plateau
    stamp_pad(c, 7, 5, 6, 3, "cream", 6)
    stamp_pad(c, 13, 6, 5, 3, "straw", 5)
    stamp_pad(c, 19, 7, 6, 3, "straw", 4)
    c.HL(18, 9, 8, "cedar", 4)

    # Distinct wind-eroded ochre/terracotta sedimentary bands across main cliff face
    for sy, mat_s, t_s in ((15, "rooftile", 5), (19, "brick", 5), (23, "floorwood", 4)):
        for sx in range(5, 33):
            if (sx + sy) % 5 != 0:
                c.P(sx, sy, mat_s, t_s - (1 if sx > 23 else 0))

    # 3. Mid-left & mid-right stepped 3/4 sandstone flank terraces framing the central alcove (cells (0,2), (2,2))
    sculpt_sandstone_34(
        c, 2, 24, 16, 6, 13,
        top_mat="cream", warm_mat="straw", face_mat="cedar", shd_mat="cha",
        tt=5, ft=4, seed=41,
    )
    sculpt_sandstone_34(
        c, 30, 23, 16, 6, 14,
        top_mat="straw", warm_mat="cedar", face_mat="cha", shd_mat="soil",
        tt=4, ft=3, seed=53,
    )

    # 4. Deep shaded wind-carved sandstone arch/alcove hollow (x=15..31, y=21..39)!
    for y in range(21, 40):
        ny = (y - 31.0) / 10.0
        half_w = int(round(7.8 * math.sqrt(max(0.15, 1.0 - min(0.0, ny) ** 2 * 0.92))))
        cx_a = 23
        for x in range(cx_a - half_w, cx_a + half_w + 1):
            if y <= 23:
                # Underside of overhanging sandstone arch lintel
                c.P(x, y, "wood", 2 if x < cx_a else 1)
            elif y >= 36:
                # Shaded sandy alcove floor plane (3/4 depth!)
                band = (x // 3 + y) % 3
                c.P(x, y, "soil" if band != 0 else "cedar", 2 if x < cx_a + 2 else 1)
            else:
                # Deep recessed alcove interior shadow (clustered 2-3px depth bands, zero flat box)
                deep = (x > cx_a - 3) and (25 <= y <= 34)
                band_d = ((x // 3) + (y // 2)) % 3
                if deep:
                    mat_i = "ink" if band_d == 0 else ("darkwood" if band_d == 1 else "soil")
                    t_i = 0 if band_d < 2 else 1
                else:
                    mat_i = "soil" if band_d != 0 else "wood"
                    t_i = 1 if x >= cx_a else 2
                c.P(x, y, mat_i, t_i)

    # Carved sandstone arch brow rim & warm reflected sand-bounce on left inner jamb
    c.HL(17, 20, 13, "cha", 3)
    c.VL(15, 24, 12, "cedar", 4)
    # Small flat sandstone cobble threshold at front of alcove
    sculpt_sandstone_34(
        c, 16, 37, 13, 3, 3,
        top_mat="straw", warm_mat="cedar", face_mat="cha", shd_mat="soil",
        tt=4, ft=2, seed=67,
    )

    # 5. Hardy desert agave/moss tuft tucked in sunlit left rock pocket & lower-right scree cobble
    paint_oasis_moss(c, 4, 37, 9, 4, cool=True, seed=79)
    c.R(7, 36, 3, 2, "yellow", 5)
    sculpt_sandstone_34(
        c, 33, 36, 11, 3, 4,
        top_mat="straw", warm_mat="cedar", face_mat="cha", shd_mat="soil",
        tt=4, ft=2, seed=89,
    )

    polish_canvas(c)
    clustered_foot_shadow(c, 3, 41, 42, h=2, seed=7)
    return c


def build_log_palm_moss(ramps: PaletteRamps) -> MaterialCanvas:
    """de-w05-log-palm-moss (48x32): Fallen 3/4 ringed palm trunk colonized by oasis succulents and lizards' shade."""
    c = MaterialCanvas(48, 32, ramps)

    # 1. Warm sandstone prop rock supporting the right end of the fallen palm trunk (creates shaded lizard crevice!)
    sculpt_sandstone_34(
        c, 31, 14, 14, 4, 8,
        top_mat="cream", warm_mat="straw", face_mat="cedar", shd_mat="soil",
        tt=5, ft=3, seed=17,
    )
    # Deep cool lizard's shade hollow beneath the elevated middle span of the fallen palm trunk (x=15..32, y=21..25)
    for y in range(21, 26):
        for x in range(15, 33):
            band = ((x // 3) + y) % 3
            c.P(x, y, "ink" if band == 0 else ("darkwood" if band == 1 else "soil"), 0 if band < 2 else 1)

    # 2. Fallen 3/4 curved diamond-ringed date-palm trunk (x=5..43, y=9..23)
    # Clear 5px horizontal/cylindrical 3/4 upper top plane + 7px ringed front face!
    for x in range(7, 43):
        y_off = int(round(math.sin((x - 7) / 35.0 * math.pi) * -2.0 + (x - 7) * 0.06))
        yt = 11 + y_off
        ring_idx = (x - 7) // 4
        is_seam = ((x - 7) % 4 == 3)
        # 3/4 sunlit upper top plane of fallen palm log (5px tall!)
        for dy in range(5):
            py = yt + dy
            if is_seam:
                c.P(x, py, "wood" if dy >= 3 else "cha", 3 if dy < 3 else 2)
            elif dy == 0:
                c.P(x, py, "cedar", 4)
            elif dy in (1, 2):
                c.P(x, py, "straw" if (ring_idx + dy) % 2 == 0 else "cedar", 5 if dy == 1 else 6)
            else:
                c.P(x, py, "cedar", 5)
        # 3/4 shaded diamond-scale front cylinder face (6px tall)
        for dy in range(5, 11):
            py = yt + dy
            diamond = ((x + dy * 2) % 5 == 0) or is_seam
            if dy == 10:
                c.P(x, py, "darkwood", 1)
            elif diamond:
                c.P(x, py, "darkwood" if dy >= 8 else "wood", 1 if dy >= 8 else 2)
            else:
                mat_f = "cha" if ring_idx % 2 == 0 else "wood"
                t_f = 4 if dy == 5 else (3 if dy <= 7 else 2)
                c.P(x, py, mat_f, t_f)

    # 3. Foreshortened 3/4 sawn/snapped fibrous palm heartwood cross-section on left end (x=3..10, y=11..23)
    for y in range(11, 23):
        for x in range(3, 11):
            dx = (x - 6.5) / 3.6
            dy = (y - 17.0) / 5.6
            d = dx * dx + dy * dy
            if d <= 1.05:
                if d >= 0.72:
                    c.P(x, y, "wood" if dy > 0.3 else "cedar", 2 if dy > 0.3 else 4)
                elif (x + y * 2) % 3 == 0:
                    # Palm vascular fiber speckles (2px stepped)
                    c.P(x, y, "cha", 4)
                else:
                    c.P(x, y, "cream" if dx < 0.2 else "straw", 5 if dy < 0 else 4)

    # 4. Oasis blue-green agave/echeveria succulents & damp moss colonizing the palm trunk top ridge
    paint_oasis_moss(c, 13, 8, 10, 5, cool=True, seed=29)
    # Chunky 3/4 spiky teal succulent rosette perched on log top (x=16..23, y=5..11)
    c.R(18, 5, 3, 3, "teal", 5)
    c.R(15, 7, 3, 3, "green", 5)
    c.R(21, 7, 3, 3, "teal", 4)
    c.R(17, 8, 5, 3, "midori", 4)
    c.R(19, 4, 2, 2, "yellow", 5)  # tiny golden succulent bud

    paint_oasis_moss(c, 28, 8, 8, 4, cool=False, seed=43)
    c.R(31, 7, 3, 2, "pink", 5)    # desert sedum bloom
    paint_oasis_moss(c, 8, 21, 8, 4, cool=True, seed=57)

    polish_canvas(c)
    clustered_foot_shadow(c, 4, 24, 41, h=2, seed=6)
    return c


def paint_amber_droplet(c: MaterialCanvas, x: int, y: int, *, large: bool = True) -> None:
    """Paint a plump glowing 3/4 golden-amber frankincense resin tear (yellow + orange + white glint)."""
    if large:
        c.HL(x + 1, y, 2, "yellow", 5)
        c.P(x, y + 1, "yellow", 5)
        c.P(x + 1, y + 1, "white", 6)
        c.HL(x + 2, y + 1, 2, "yellow", 4)
        c.HL(x, y + 2, 2, "orange", 5)
        c.HL(x + 2, y + 2, 2, "orange", 4)
        c.HL(x + 1, y + 3, 2, "orange", 3)
    else:
        c.HL(x, y, 2, "yellow", 5)
        c.P(x, y, "white", 6)
        c.HL(x, y + 1, 3, "orange", 5)
        c.HL(x + 1, y + 2, 2, "orange", 3)


def build_stump_amber_resin(ramps: PaletteRamps) -> MaterialCanvas:
    """de-w05-stump-amber-resin (32x32): 3/4 weathered desert tree stump exuding glowing golden amber resin droplets."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Sun-bleached sandstone base slab & gnarled frankincense roots (x=3..28, y=11..27)
    sculpt_sandstone_34(
        c, 3, 21, 11, 3, 4,
        top_mat="straw", warm_mat="cream", face_mat="cedar", shd_mat="soil",
        tt=4, ft=3, seed=11,
    )
    for y in range(11, 27):
        flare = max(0, (y - 18)) // 2
        xl, xr = 7 - flare, 24 + flare
        w = xr - xl + 1
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            fissure = ((x // 3 + y // 3) % 4 == 0) and 0.20 < fx < 0.82
            if fissure:
                c.P(x, y, "darkwood", 1 if fx < 0.6 else 0)
            elif fx < 0.28:
                c.P(x, y, "straw" if y < 19 else "cedar", 5)
            elif fx < 0.64:
                c.P(x, y, "cedar" if (x + y) // 3 % 2 == 0 else "wood", 4 if fx < 0.46 else 3)
            else:
                c.P(x, y, "wood" if fx < 0.84 else "darkwood", 2 if fx < 0.84 else 1)

    # Flared 3D gnarled desert root toes
    thick_limb(c, [(9, 20, 4), (5, 26, 4)], "straw", "cedar", "wood", lit_t=5, mid_t=4, shd_t=2)
    thick_limb(c, [(16, 21, 4), (16, 27, 5)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(22, 20, 4), (27, 26, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=1)

    # 2. Wide clear horizontal 3/4 weathered heartwood top plane (center=(15.5, 10.0), y=6..15)
    for y in range(6, 15):
        for x in range(7, 25):
            dx = (x - 15.5) / 8.8
            dy = (y - 10.2) / 4.2
            d = dx * dx + dy * dy
            if d <= 1.05:
                if d >= 0.76:
                    # Sun-bleached bark bevel rim
                    c.P(x, y, "cream" if (dy > 0.2 and dx < 0.4) else "cedar", 6 if dy > 0.2 else 4)
                elif 0.26 <= d <= 0.48:
                    # Concentric desert heartwood ring
                    c.P(x, y, "cha", 5 if dx < 0 else 4)
                elif d < 0.14:
                    # Resin-filled heartwood core crack!
                    c.P(x, y, "orange", 5)
                else:
                    use_s = (dx >= -0.1) or ((x // 3 + y // 2) % 3 == 0)
                    c.P(x, y, "straw" if use_s else "cream", 5 if dy < 0.2 else 4)

    # 3. Glowing golden-amber frankincense resin tears exuding from top crack, bark fissures, & pooling on root!
    c.R(14, 9, 3, 2, "yellow", 5)
    paint_amber_droplet(c, 11, 14, large=True)
    paint_amber_droplet(c, 18, 16, large=True)
    paint_amber_droplet(c, 9, 20, large=False)
    # Pooled translucent golden amber puddle on front-right sandstone/root pocket
    c.R(19, 23, 6, 3, "orange", 4)
    c.R(20, 23, 4, 2, "yellow", 5)
    c.P(20, 23, "white", 6)

    # Small hardy desert sprout & oasis moss pad on left shoulder
    paint_oasis_moss(c, 4, 23, 6, 3, cool=True, seed=31)
    c.R(7, 5, 3, 3, "green", 5)
    c.HL(8, 7, 2, "foliage", 3)

    polish_canvas(c)
    clustered_foot_shadow(c, 3, 27, 26, h=2, seed=5)
    return c


def paint_lotus_pad_34(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, flower: bool = False) -> None:
    """Paint a floating 3/4 emerald oasis lotus pad (+ optional pink-and-gold lotus blossom)."""
    for dy in range(h):
        inset = 1 if (dy in (0, h - 1) and w >= 5) else 0
        for dx in range(inset, w - inset):
            # V-notch on right edge of lily pad
            if dy == h // 2 and dx >= w - 2:
                continue
            mat = "green" if (dx < w * 0.6 and dy < h - 1) else "foliage"
            tone = 5 if (dx < w // 2 and dy == 0) else (4 if dy < h - 1 else 2)
            c.P(x + dx, y + dy, mat, tone)
    if flower:
        fx, fy = x + w // 2 - 2, y - 2
        c.HL(fx + 1, fy, 3, "white", 6)
        c.P(fx, fy + 1, "pink", 5)
        c.HL(fx + 1, fy + 1, 2, "yellow", 5)
        c.HL(fx + 3, fy + 1, 2, "pink", 5)
        c.HL(fx, fy + 2, 2, "pink", 4)
        c.HL(fx + 2, fy + 2, 3, "pink", 3)
        c.HL(fx + 1, fy + 3, 3, "red", 3)


def build_water_mirage_spring(ramps: PaletteRamps) -> MaterialCanvas:
    """de-w05-water-mirage-spring (64x48): 3/4 sandstone-rimmed desert spring filled with sparkling turquoise-blue water & lotus."""
    c = MaterialCanvas(64, 48, ramps)

    # 1. Outer sculpted 3/4 warm desert sandstone rim basin (x=3..60, y=4..43)
    # Upper/back sandstone terrace blocks (wide horizontal 3/4 top planes!)
    sculpt_sandstone_34(c, 6, 3, 26, 6, 6, top_mat="cream", warm_mat="straw", face_mat="cedar", shd_mat="cha", tt=5, ft=4, seed=11)
    sculpt_sandstone_34(c, 31, 4, 25, 6, 6, top_mat="straw", warm_mat="cream", face_mat="cedar", shd_mat="cha", tt=5, ft=4, seed=23)
    # Left & right curved sandstone rim shoulders
    sculpt_sandstone_34(c, 2, 11, 11, 14, 10, top_mat="cream", warm_mat="straw", face_mat="cedar", shd_mat="cha", tt=5, ft=4, seed=35)
    sculpt_sandstone_34(c, 51, 12, 11, 13, 10, top_mat="straw", warm_mat="cedar", face_mat="cha", shd_mat="soil", tt=4, ft=3, seed=47)

    # 2. Inner 3/4 vertical sandstone basin drop wall (y=10..15) + sparkling turquoise-BLUE spring pool (x=10..53, y=13..37)!
    for y in range(11, 38):
        ny = (y - 24.5) / 13.5
        span = int(round(22.0 * math.sqrt(max(0.18, 1.0 - ny * ny * 0.82))))
        cx_p = 31
        for x in range(cx_p - span, cx_p + span + 1):
            if y <= 13:
                # Submerged inner 3/4 vertical sandstone rim wall above waterline!
                c.P(x, y, "cedar" if y == 11 else ("cha" if y == 12 else "teal"), 3 if x < 36 else 2)
            else:
                # Rich sparkling BLUE & turquoise oasis water (animation hook!)
                edge_d = min(x - (cx_p - span), (cx_p + span) - x, y - 13, 38 - y)
                band = ((x // 3) + (y // 2) + h32(x // 3, y // 2, 61)) % 5
                if edge_d <= 1:
                    # Turquoise shallow sandstone shelf around spring perimeter
                    c.P(x, y, "teal", 4 if (x + y) % 3 != 0 else 3)
                elif band == 0:
                    c.P(x, y, "blue", 5)
                elif band in (1, 2):
                    c.P(x, y, "blue", 4)
                elif band == 3:
                    c.P(x, y, "teal", 4 if y < 27 else 3)
                else:
                    c.P(x, y, "blue", 3 if y < 31 else 2)

    # Sparkling sky-reflection & spring bubble ribbons on the blue water surface (2-5px clusters)
    for rx, ry, rw in ((18, 17, 6), (34, 16, 7), (25, 24, 6), (40, 27, 6), (17, 30, 5)):
        c.R(rx, ry, rw, 2, "glass", 5)
        c.HL(rx + 1, ry, max(2, rw - 2), "coolwhite", 5)

    # 3. Floating 3/4 emerald lotus pads & blooming pink-and-gold oasis lotuses
    paint_lotus_pad_34(c, 16, 20, 9, 5, flower=True)
    paint_lotus_pad_34(c, 36, 21, 8, 4, flower=True)
    paint_lotus_pad_34(c, 27, 29, 8, 4, flower=False)

    # 4. Foreground 3/4 sandstone rim blocks (clear 5px horizontal top planes closing the basin front!) + oasis greenery
    sculpt_sandstone_34(c, 6, 33, 21, 5, 5, top_mat="cream", warm_mat="straw", face_mat="cedar", shd_mat="cha", tt=5, ft=4, seed=73)
    sculpt_sandstone_34(c, 25, 35, 16, 5, 4, top_mat="straw", warm_mat="cream", face_mat="cedar", shd_mat="cha", tt=5, ft=3, seed=83)
    sculpt_sandstone_34(c, 39, 33, 19, 5, 5, top_mat="straw", warm_mat="cedar", face_mat="cha", shd_mat="soil", tt=4, ft=3, seed=97)

    # Damp emerald moss & miniature desert reed/fern tufts thriving on the sandstone spring verge
    paint_oasis_moss(c, 7, 8, 9, 4, cool=True, seed=101)
    paint_oasis_moss(c, 46, 9, 8, 4, cool=False, seed=109)
    paint_oasis_moss(c, 8, 32, 8, 4, cool=True, seed=113)
    paint_oasis_moss(c, 43, 32, 8, 4, cool=True, seed=127)
    c.R(11, 31, 3, 2, "yellow", 5)

    polish_canvas(c, preserve_mats=("ink", "yellow", "orange", "white", "coolwhite"))
    clustered_foot_shadow(c, 5, 43, 54, h=2, seed=8)
    return c


def build_water_wadi_trickle(ramps: PaletteRamps) -> MaterialCanvas:
    """de-w05-water-wadi-trickle (48x32): 3/4 stepped sandstone basin with rippling clear blue desert spring water."""
    c = MaterialCanvas(48, 32, ramps)

    # 1. Upper-left Tier-1 3/4 sandstone spring shelf (x=2..23, y=3..20 -> clear horizontal stone rim + blue upper pool!)
    sculpt_sandstone_34(c, 2, 3, 21, 5, 12, top_mat="cream", warm_mat="straw", face_mat="cedar", shd_mat="cha", tt=5, ft=4, seed=15)
    # Carved upper spring water pocket inside Tier-1 horizontal top (x=6..19, y=5..10)
    for y in range(5, 11):
        for x in range(6, 20):
            if y == 5:
                c.P(x, y, "cha", 3)
            else:
                band = ((x + y) // 2) % 3
                c.P(x, y, "blue" if band != 2 else "teal", 5 if band == 0 else 4)
    c.HL(9, 7, 5, "coolwhite", 5)

    # 2. Lower-right Tier-2 wider 3/4 stepped sandstone receiving basin (x=14..45, y=10..27)
    sculpt_sandstone_34(c, 16, 9, 28, 4, 5, top_mat="straw", warm_mat="cream", face_mat="cedar", shd_mat="cha", tt=5, ft=4, seed=29)
    sculpt_sandstone_34(c, 38, 12, 8, 8, 6, top_mat="straw", warm_mat="cedar", face_mat="cha", shd_mat="soil", tt=4, ft=3, seed=41)

    # Rippling clear BLUE desert spring water filling Tier-2 basin (x=16..40, y=13..23 — rich blue hook!)
    for y in range(13, 24):
        for x in range(16, 41):
            if y == 13:
                c.P(x, y, "cedar" if x < 30 else "cha", 3)
            else:
                band = ((x // 3) + (y // 2) + h32(x // 3, y // 2, 53)) % 4
                mat_w = "teal" if (x in (16, 40) or y == 23) else "blue"
                t_w = 5 if band == 0 else (4 if band in (1, 2) else 3)
                c.P(x, y, mat_w, t_w)

    # 3. Sparkling waterfall cascade pouring from Tier-1 sandstone spout into Tier-2 blue pool (x=17..22, y=9..18)
    c.R(18, 9, 4, 9, "blue", 4)
    c.VL(19, 9, 9, "coolwhite", 5)
    c.VL(20, 10, 8, "glass", 5)
    # White-blue foam splash ring & concentric ripples in lower basin
    c.R(16, 17, 7, 2, "coolwhite", 5)
    c.HL(25, 16, 6, "glass", 5)
    c.HL(26, 16, 4, "coolwhite", 5)
    c.HL(31, 19, 6, "glass", 5)

    # 4. Foreground 3/4 sandstone rim wall closing lower basin (clear 3px horizontal top plane + 4px front!)
    sculpt_sandstone_34(c, 13, 21, 30, 3, 4, top_mat="cream", warm_mat="straw", face_mat="cedar", shd_mat="cha", tt=5, ft=3, seed=67)
    # Trickle overflow notch & damp oasis moss cushions
    c.R(28, 21, 4, 6, "blue", 4)
    c.VL(29, 21, 5, "coolwhite", 5)
    paint_oasis_moss(c, 4, 16, 8, 4, cool=True, seed=73)
    paint_oasis_moss(c, 12, 20, 7, 4, cool=True, seed=85)
    paint_oasis_moss(c, 37, 20, 7, 4, cool=False, seed=91)

    polish_canvas(c, preserve_mats=("ink", "coolwhite"))
    clustered_foot_shadow(c, 3, 21, 10, h=2, seed=3)
    clustered_foot_shadow(c, 13, 27, 31, h=2, seed=9)
    return c


def build_ruin_brass_lantern_pillar(ramps: PaletteRamps) -> MaterialCanvas:
    """de-w05-ruin-brass-lantern-pillar (32x48): 3/4 carved sandstone obelisk hanging an ornate brass lantern with flickering orange flame."""
    c = MaterialCanvas(32, 48, ramps)

    # 1. Wide stepped 3/4 carved sandstone caravan plinth at base (x=3..25, y=33..44 -> clear 4px horizontal top plane!)
    sculpt_sandstone_34(c, 3, 33, 20, 4, 7, top_mat="cream", warm_mat="straw", face_mat="cedar", shd_mat="cha", tt=5, ft=4, seed=17)
    sculpt_sandstone_34(c, 18, 36, 10, 3, 5, top_mat="straw", warm_mat="cedar", face_mat="cha", shd_mat="soil", tt=4, ft=3, seed=29)
    # Warm golden-orange lantern light pool cast onto the sandstone plinth top!
    stamp_pad(c, 18, 35, 7, 3, "orange", 4)
    c.R(20, 35, 3, 2, "yellow", 5)
    paint_oasis_moss(c, 3, 39, 7, 4, cool=True, seed=37)

    # 2. Tall 3/4 carved sandstone obelisk shaft (x=6..15, y=5..35) with horizontal cap & turquoise glazed relief inlay
    for y in range(8, 35):
        for dx in range(9):
            px = 6 + dx
            if dx <= 2:
                mat_p, t_p = ("cream", 6 if dx == 0 else 5)
            elif dx <= 5:
                _, t_p = tex_cluster(px, y, "straw", 4, s=43, scale=3, amt=0.28)
                mat_p = "straw"
            else:
                mat_p, t_p = ("cedar" if dx == 6 else "cha", 3 if dx == 6 else 2)
            # Warm orange-gold flame reflection along right face of sandstone shaft (y=16..27)
            if dx >= 7 and 16 <= y <= 27:
                mat_p, t_p = ("orange" if dx == 8 else "straw", 4 if dx == 8 else 5)
            c.P(px, y, mat_p, t_p)

    # Carved desert geometric relief & glazed turquoise-teal diamond tile on obelisk front (y=19..26)
    c.R(8, 19, 5, 7, "cha", 3)
    c.R(9, 21, 3, 3, "teal", 4)
    c.P(9, 21, "teal", 5)
    c.HL(7, 14, 7, "cha", 3)
    c.HL(7, 29, 7, "cha", 3)

    # Stepped 3/4 sandstone obelisk capital & flat top capstone (x=5..16, y=3..8 -> clear 3px top plane!)
    sculpt_sandstone_34(c, 5, 3, 11, 3, 3, top_mat="cream", warm_mat="straw", face_mat="cedar", shd_mat="cha", tt=5, ft=4, seed=59)

    # 3. Projecting ornate hammered-brass scroll arm (x=14..26, y=7..13; uses straw/cha/floorwood so bracket stays stationary!)
    c.R(14, 7, 12, 2, "straw", 5)
    c.HL(14, 7, 11, "cream", 6)
    c.HL(15, 9, 10, "cha", 4)
    # Scrolled brass support brace under arm
    thick_limb(c, [(15, 13, 2), (18, 10, 2), (21, 9, 2)], "straw", "cha", "wood", lit_t=5, mid_t=4, shd_t=2, horiz=True)
    # Brass suspension chain
    c.R(22, 10, 2, 3, "cha", 4)
    c.P(22, 10, "straw", 5)

    # 4. Ornate Arabian pierced-brass hanging dome lantern (x=18..28, y=13..28) with VIVID ORANGE/YELLOW FLAME!
    # Brass onion-dome hood (y=13..18)
    c.R(22, 13, 2, 2, "straw", 5)
    c.R(20, 15, 6, 2, "cha", 6)
    c.HL(20, 15, 4, "cream", 6)
    c.R(18, 17, 10, 2, "cha", 4)
    c.HL(18, 17, 6, "straw", 5)

    # Glowing flickering ORANGE & YELLOW flame chamber inside lantern glass (x=19..27, y=19..26 — fire hook!)
    c.R(19, 19, 8, 7, "red", 4)
    c.R(19, 19, 7, 6, "orange", 4)
    c.R(20, 19, 6, 5, "orange", 5)
    c.R(21, 20, 4, 4, "yellow", 4)
    c.R(22, 20, 3, 3, "yellow", 5)
    c.R(22, 21, 2, 2, "white", 6)

    # Pierced brass corner mullions & bottom finial tray (y=26..29)
    c.VL(19, 19, 7, "cha", 4)
    c.VL(26, 19, 7, "wood", 2)
    c.R(18, 26, 10, 2, "cha", 4)
    c.HL(18, 26, 6, "straw", 5)
    c.R(22, 28, 2, 2, "cha", 3)

    polish_canvas(c, preserve_mats=("ink", "yellow", "orange", "red", "white"))
    clustered_foot_shadow(c, 3, 44, 25, h=2, seed=11)
    return c


def build_craft_nomad_campfire(ramps: PaletteRamps) -> MaterialCanvas:
    """de-w05-craft-nomad-campfire (32x32): 3/4 desert stone-ring campfire with warm dancing orange-yellow flames."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Rear arc of 3/4 flat-topped desert sandstone fire-ring blocks (y=13..20)
    sculpt_sandstone_34(c, 6, 14, 7, 3, 3, top_mat="straw", warm_mat="cedar", face_mat="cha", shd_mat="soil", tt=4, ft=3, seed=11)
    sculpt_sandstone_34(c, 13, 13, 7, 3, 3, top_mat="cream", warm_mat="straw", face_mat="cedar", shd_mat="cha", tt=5, ft=3, seed=19)
    sculpt_sandstone_34(c, 20, 14, 7, 3, 3, top_mat="straw", warm_mat="cedar", face_mat="cha", shd_mat="soil", tt=4, ft=3, seed=27)

    # Glowing charcoal & crimson ember bed inside ring (x=8..24, y=17..24)
    c.R(8, 17, 16, 7, "darkwood", 1)
    c.R(10, 18, 12, 5, "maple", 4)
    c.R(12, 19, 8, 4, "red", 4)

    # Crossed desert acacia & palm firewood logs extending diagonally across the fire pit
    thick_limb(c, [(6, 23, 3), (15, 19, 3), (25, 17, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)
    thick_limb(c, [(7, 17, 3), (16, 20, 3), (25, 23, 3)], "straw", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, horiz=True)

    # 2. Tall dancing 3/4 ORANGE & YELLOW nomad campfire flames (chunky 2-4px stepped clusters, y=5..21 — fire hook!)
    # Outer crimson-orange flame envelope modulated with 3x2 stepped clusters
    for fy in range(10, 21):
        span = 6 if fy >= 13 else 5
        for fx in range(16 - span, 16 + span):
            band = ((fx // 3) + (fy // 2)) % 3
            c.P(fx, fy, "red" if (fy >= 16 and band == 0) else "orange", 4 if band != 2 else 3)
    # Three distinct asymmetric dancing flame tongues (left-mid, tall center-left, right lick)
    c.R(10, 11, 3, 5, "orange", 5)
    c.R(13, 6, 4, 5, "orange", 5)
    c.R(14, 11, 3, 4, "orange", 4)
    c.R(15, 4, 3, 3, "orange", 4)
    c.R(18, 9, 3, 5, "orange", 5)
    # Bright golden-yellow inner flame core + white-hot heart (stepped 2-4px clusters)
    c.R(12, 12, 3, 3, "yellow", 4)
    c.R(16, 13, 3, 4, "yellow", 4)
    c.R(13, 8, 3, 4, "yellow", 5)
    c.R(15, 11, 2, 3, "yellow", 5)
    c.R(17, 10, 2, 3, "yellow", 5)
    c.R(14, 15, 4, 3, "cream", 6)
    c.R(15, 15, 2, 2, "white", 6)
    # Rising warm 2x2 ember spark above main tongue (never 1px speckle)
    c.R(18, 4, 2, 2, "yellow", 5)

    # 3. Foreground arc of 3/4 desert sandstone fire-ring cobbles (clear 3px horizontal top planes catching warm firelight!)
    sculpt_sandstone_34(c, 3, 19, 7, 3, 4, top_mat="cream", warm_mat="straw", face_mat="cedar", shd_mat="cha", tt=5, ft=3, seed=33)
    sculpt_sandstone_34(c, 22, 19, 7, 3, 4, top_mat="straw", warm_mat="cedar", face_mat="cha", shd_mat="soil", tt=4, ft=2, seed=41)
    sculpt_sandstone_34(c, 8, 22, 8, 3, 4, top_mat="cream", warm_mat="straw", face_mat="cedar", shd_mat="cha", tt=5, ft=4, seed=53)
    sculpt_sandstone_34(c, 16, 22, 8, 3, 4, top_mat="straw", warm_mat="cedar", face_mat="cha", shd_mat="soil", tt=4, ft=3, seed=61)
    # Warm orange firelight rim along inner top bevel of front stones
    c.HL(10, 22, 12, "orange", 5)

    # Small brass nomad coffee pot (dallah) warming beside front-right stone (x=24..29, y=21..27)
    c.R(25, 22, 4, 5, "cha", 5)
    c.VL(25, 22, 5, "straw", 5)
    c.HL(25, 21, 3, "cream", 6)
    c.R(23, 23, 2, 2, "straw", 5)  # curved brass spout

    polish_canvas(c, preserve_mats=("ink", "yellow", "orange", "red", "white", "cream"))
    clustered_foot_shadow(c, 3, 27, 27, h=2, seed=9)
    return c


BUILDERS = (
    ("de-w05-fern-oasis-fronds", build_fern_oasis_fronds),
    ("de-w05-rock-sandstone-arch-sm", build_rock_sandstone_arch_sm),
    ("de-w05-log-palm-moss", build_log_palm_moss),
    ("de-w05-stump-amber-resin", build_stump_amber_resin),
    ("de-w05-water-mirage-spring", build_water_mirage_spring),
    ("de-w05-water-wadi-trickle", build_water_wadi_trickle),
    ("de-w05-ruin-brass-lantern-pillar", build_ruin_brass_lantern_pillar),
    ("de-w05-craft-nomad-campfire", build_craft_nomad_campfire),
)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, fn in BUILDERS:
        canvas = fn(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
