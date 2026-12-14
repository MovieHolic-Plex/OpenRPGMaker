#!/usr/bin/env python3
"""GM05 gm05_b04 generator: 3 Gothic Forest Props + 5 Walkable Ground Decals (8 sprites).

Sprites (8):
  1. gm-w05-fauna-dew-cobweb-branch   (32x32, 2x2, formClass=B) [coolwhite web threads hook]
  2. gm-w05-fauna-wisp-reeds          (32x32, 2x2, formClass=A) [yellow wisps hook]
  3. gm-w05-ruin-rose-headstone       (32x32, 2x2, formClass=B)
  4. gm-w05-flora-blood-rose-petal-mat(32x32, 2x2, formClass=C, decal=True)
  5. gm-w05-flora-autumn-crypt-leaves (32x32, 2x2, formClass=C, decal=True)
  6. gm-w05-water-moonlight-puddle    (32x32, 2x2, formClass=C, decal=True) [blue water hook]
  7. gm-w05-flora-cracked-flagstones  (32x32, 2x2, formClass=C, decal=True)
  8. gm-w05-flora-lichen-moss-mat     (32x32, 2x2, formClass=C, decal=True)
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


# ── Shared Craft Primitives ───────────────────────────────────────────────────


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chamfered cluster block."""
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
    """Sculpt a curved 2-5px 3D branch, root, or reed stem with 45-deg top-left lighting."""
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
    """Sculpt a flat-topped 3/4 stone slab with clear horizontal top plane, bevel & shaded front."""
    n = c.ramp_len(mat)
    hi = min(n - 1, tt + 1)
    sh = max(0, ft - 1)
    dp = max(0, ft - 2)
    for dy in range(top_h):
        inset = 1 if (dy in (0, top_h - 1) and w >= 5) else 0
        for dx in range(inset, max(inset + 2, w - inset)):
            wx, wy = x + dx, y + dy
            m_cur = alt_mat if (h32(wx // 3, wy // 2, seed + 5) % 3 == 0) else mat
            tb = min(c.ramp_len(m_cur) - 2, tt)
            _, t = tex_cluster(wx, wy, m_cur, tb, s=seed + 13, scale=2, amt=0.42)
            c.P(wx, wy, m_cur, max(1, min(c.ramp_len(m_cur) - 1, t)))
    for dx in range(1, max(3, w - 2)):
        c.P(x + dx, y + top_h - 1, mat, hi if ((dx + seed) // 2) % 3 != 2 else tt)
    for dy in range(front_h):
        inset = 1 if (dy == front_h - 1 and w >= 6) else 0
        bt = sh if dy >= front_h - 1 else ft
        for dx in range(inset, max(inset + 2, w - inset)):
            wx, wy = x + dx, y + top_h + dy
            bias = -1 if dx >= (w * 2) // 3 else 0
            m_cur = alt_mat if (h32(wx // 3, wy // 2, seed + 29) % 3 == 0) else mat
            tb = max(0, min(c.ramp_len(m_cur) - 2, bt + bias))
            _, t = tex_cluster(wx, wy, m_cur, tb, s=seed + 37, scale=2, amt=0.44)
            c.P(wx, wy, m_cur, max(0, min(c.ramp_len(m_cur) - 1, t)))
    if front_h >= 2:
        for dx in range(1, max(3, w - 2)):
            c.P(x + dx, y + top_h, alt_mat if dx % 3 == 0 else mat, dp if dx >= w // 2 else sh)


def paint_moss_blanket(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, seed: int = 1) -> None:
    """Paint a thick 3/4 velvet Gothic moss cushion."""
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


def paint_rose_bloom(c: MaterialCanvas, x: int, y: int, *, big: bool = False) -> None:
    """Paint a sculpted 3/4 crimson Gothic rose blossom."""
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


def paint_spans_clustered(
    c: MaterialCanvas,
    x_off: int,
    y_off: int,
    spans: list[tuple[int, int]],
    mat_a: str,
    mat_b: str,
    base_t: int,
    *,
    seed: int = 1,
) -> None:
    """Paint an organic walkable decal cushion with 2-3px cluster texture (zero flat bars)."""
    h = len(spans)
    for dy, (x0, x1) in enumerate(spans):
        for dx in range(x0, x1 + 1):
            wx, wy = x_off + dx, y_off + dy
            use_b = h32(wx // 2, wy // 2, seed) % 3 == 0
            mat = mat_b if use_b else mat_a
            n = c.ramp_len(mat)
            tb = base_t + (1 if (dy == 0 and dx < (x0 + x1) // 2) else (-1 if dy == h - 1 else 0))
            tb = max(1, min(n - 2, tb))
            _, t = tex_cluster(wx, wy, mat, tb, s=seed + 17, scale=2, amt=0.45)
            c.P(wx, wy, mat, max(0, min(n - 1, t)))


def clustered_foot_shadow(c: MaterialCanvas, x: int, y: int, w: int, *, h: int = 2, seed: int = 1) -> None:
    """Paint a grounded 2px opaque contact shadow ONLY for non-decal props."""
    for dy in range(h):
        inset = 1 if (dy == h - 1 and w >= 6) else 0
        for dx in range(inset, max(inset, w - inset)):
            px, py = x + dx, y + dy
            if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                band = ((dx + seed) // 3 + dy) % 3
                mat, tone = ("ink", 0) if band == 0 else (("kuro", 1) if band == 1 else ("asphalt", 0))
                c.P(px, py, mat, tone)


def break_large_flats(c: MaterialCanvas, *, max_run: int = 3, preserve: set[str] | None = None) -> None:
    """Ensure largest solid single-color rectangle stays tiny (fl <= 0.04)."""
    keep = preserve or set()
    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(c.h):
        run = 1
        for x in range(1, c.w):
            cur = snap[y][x]
            prev = snap[y][x - 1]
            if cur is not None and cur == prev and cur[0] not in keep:
                run += 1
                if run >= max_run and ((x // 2 + y) % 2 == 0):
                    mat, t = cur
                    n = c.ramp_len(mat)
                    nt = t - 1 if t > 1 else min(n - 1, t + 1)
                    c.P(x, y, mat, nt)
                    run = 0
            else:
                run = 1


def polish_prop(c: MaterialCanvas, *, preserve_mats: set[str] | None = None) -> None:
    """Remove 1px speckles (except delicate silk/wisps) and apply 45-deg top-left sel-out."""
    keep = (preserve_mats or set()) | {"ink", "orange", "yellow", "red", "pink", "coolwhite"}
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
                if dn_e or (rt_e and not up_e):
                    c.P(x, y, mat, min(tone, 1))


def polish_decal(c: MaterialCanvas, *, preserve_mats: set[str] | None = None) -> None:
    """Clean 1px isolated speckles on walkable decals without adding any foot_shadow."""
    keep = preserve_mats or set()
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


# ── 1. gm-w05-fauna-dew-cobweb-branch (32x32, 2x2, formClass=B) ───────────────


def build_fauna_dew_cobweb_branch(ramps: PaletteRamps) -> MaterialCanvas:
    """gm-w05-fauna-dew-cobweb-branch (32x32): 3/4 gnarled branch spanning a coolwhite spiderweb with dew."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Crisp `coolwhite` radial & concentric orb spiderweb spun across the forked branch hollow (cx=17, cy=14)
    cx, cy = 17, 14
    anchors = [(7, 7), (16, 4), (26, 6), (27, 15), (24, 23), (15, 23), (8, 18)]
    for ax, ay in anchors:
        c.line(cx, cy, ax, ay, "coolwhite", 2)
    # Concentric polygonal silk rings in crisp moonlit `coolwhite[3..4]`
    for ring_f, wt in ((0.35, 4), (0.62, 3), (0.86, 4)):
        ring_pts = [
            (int(round(cx + (ax - cx) * ring_f)), int(round(cy + (ay - cy) * ring_f)))
            for ax, ay in anchors
        ]
        for idx in range(len(ring_pts)):
            p0, p1 = ring_pts[idx], ring_pts[(idx + 1) % len(ring_pts)]
            c.line(p0[0], p0[1], p1[0], p1[1], "coolwhite", wt)

    # Glistening 2x2 moonlight dew beads along the coolwhite silk threads (`coolwhite[5]` + `glass[5]`/`teal[4]`)
    for dx, dy, accent in ((13, 10, "glass"), (21, 9, "teal"), (22, 16, "glass"), (14, 18, "teal"), (17, 13, "glass")):
        c.P(dx, dy, "coolwhite", 5)
        c.P(dx + 1, dy, "coolwhite", 4)
        c.P(dx, dy + 1, accent, 5 if accent == "glass" else 4)
        c.P(dx + 1, dy + 1, "coolwhite", 2)

    # 2. Grounded 3/4 mossy slate stone & gnarled forked Gothic deadwood arch framing the web
    sculpt_stone_34(c, 4, 22, 14, 3, 3, "kawara", alt_mat="stone", tt=4, ft=2, seed=11)
    paint_moss_blanket(c, 5, 21, 9, 4, seed=17)

    # Thick lower trunk rising from left-base and bifurcating into arching top-left & right-sweeping prongs
    thick_limb(c, [(10, 26, 5), (8, 19, 5), (6, 11, 4), (7, 5, 3)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(7, 9, 4), (15, 4, 3), (25, 5, 3), (28, 10, 3)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(9, 20, 4), (17, 24, 4), (25, 23, 3), (28, 16, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0, horiz=True)

    # Tiny dark-crimson garden spider perched at upper-right web margin + base crimson rosebud
    c.R(20, 11, 2, 2, "kuro", 1)
    c.P(20, 11, "red", 4)
    paint_rose_bloom(c, 13, 23, big=False)

    break_large_flats(c, max_run=3, preserve={"coolwhite", "glass", "teal", "red"})
    polish_prop(c, preserve_mats={"coolwhite", "glass", "teal"})
    clustered_foot_shadow(c, 4, 28, 22, h=2, seed=19)
    return c


# ── 2. gm-w05-fauna-wisp-reeds (32x32, 2x2, formClass=A) ─────────────────────


def _paint_spirit_wisp(c: MaterialCanvas, cx: int, cy: int, *, cyan_mode: bool = False) -> None:
    """Paint a glowing golden-silver or spectral-cyan spirit wisp with `yellow[4..5]` core hook."""
    aura_m = "teal" if cyan_mode else "orange"
    rim_m = "blue" if cyan_mode else "cha"
    # Outer 4x4 luminous halo + trailing 2px wisp tail
    c.HL(cx, cy - 2, 2, aura_m, 4)
    c.HL(cx - 1, cy - 1, 4, aura_m, 5)
    c.HL(cx - 1, cy, 4, aura_m, 4)
    c.HL(cx, cy + 1, 2, rim_m, 4 if cyan_mode else 6)
    c.HL(cx + 1, cy + 2, 2, aura_m, 3)
    # Hot silver-white `yellow[4..5]` core (triggers animate_world_forests wisp hook!)
    c.P(cx, cy - 1, "yellow", 5)
    c.P(cx + 1, cy - 1, "yellow", 4)
    c.P(cx, cy, "yellow", 5)
    c.P(cx + 1, cy, "orange" if not cyan_mode else "teal", 5)


def build_fauna_wisp_reeds(ramps: PaletteRamps) -> MaterialCanvas:
    """gm-w05-fauna-wisp-reeds (32x32): 3/4 dark marsh reeds hovered by glowing golden-and-cyan spirit wisps."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Damp 3/4 dark-slate marsh hummock & shallow moonlit water pocket at base (y=21..27)
    for wy in range(23, 28):
        span = 11 - abs(wy - 25) * 2
        for wx in range(16 - span, 16 + span + 1):
            c.P(wx, wy, "blue", 3 if (wx + wy) % 3 == 0 else (2 if wy < 26 else 1))
    sculpt_stone_34(c, 4, 21, 12, 3, 3, "kawara", alt_mat="stone", tt=4, ft=1, seed=23)
    paint_moss_blanket(c, 5, 20, 14, 5, seed=29)
    paint_moss_blanket(c, 18, 21, 10, 5, seed=31)

    # 2. Swaying 2-3px dark-teal marsh reed blades & velvet-brown cattail spikes (y=6..24)
    reed_blades = [
        [(8, 22, 2), (6, 15, 2), (5, 8, 2)],
        [(11, 22, 3), (10, 14, 2), (11, 6, 2)],
        [(15, 23, 3), (15, 15, 2), (16, 8, 2)],
        [(20, 23, 3), (21, 15, 2), (23, 7, 2)],
        [(24, 23, 2), (26, 17, 2), (27, 11, 2)],
    ]
    for idx, pts in enumerate(reed_blades):
        lit_m = "teal" if idx % 2 == 0 else "foliage"
        thick_limb(c, pts, lit_m, "foliage", "green", lit_t=4, mid_t=2, shd_t=0)

    # Chunky 3/4 dark-walnut cattail spikes (`wood`/`darkwood`/`cedar`) on two tall central reeds
    for tx, ty in ((10, 8), (21, 9)):
        c.R(tx, ty, 3, 5, "wood", 2)
        c.VL(tx, ty, 5, "cedar", 4)
        c.VL(tx + 2, ty, 5, "darkwood", 1)
        c.P(tx + 1, ty - 1, "cedar", 4)

    # 3. Three hovering spirit wisps (two golden-silver, one spectral cyan — all carrying `yellow[4..5]` cores!)
    _paint_spirit_wisp(c, 6, 6, cyan_mode=False)
    _paint_spirit_wisp(c, 16, 5, cyan_mode=True)
    _paint_spirit_wisp(c, 25, 15, cyan_mode=False)

    break_large_flats(c, max_run=3, preserve={"yellow", "orange", "teal", "blue", "cha"})
    polish_prop(c, preserve_mats={"yellow", "orange", "teal", "blue", "cha"})
    clustered_foot_shadow(c, 4, 28, 24, h=2, seed=37)
    return c


# ── 3. gm-w05-ruin-rose-headstone (32x32, 2x2, formClass=B) ──────────────────


def build_ruin_rose_headstone(ramps: PaletteRamps) -> MaterialCanvas:
    """gm-w05-ruin-rose-headstone (32x32): 3/4 tilted mossy stone cross monument wrapped in crimson roses."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Grounded 3/4 beveled stone plinth base (x=5..26, y=21..27: 3px flat top + 4px front)
    sculpt_stone_34(c, 6, 21, 20, 3, 4, "stone", alt_mat="flagstone", tt=5, ft=2, seed=41)

    # 2. Slightly right-tilted 3/4 Gothic Celtic stone cross rising from plinth (y=3..22)
    # Vertical cross shaft with sunlit 3/4 top finial plane (y=3..5), front face, and dark right side thickness!
    for wy in range(4, 23):
        tilt = (22 - wy) // 7  # subtle monument lean toward upper-left/right
        sx = 13 + (1 if wy < 10 else 0) - (1 if wy > 17 else 0) + (tilt - 1)
        for dx in range(7):
            px = sx + dx
            if wy <= 5:
                # 3/4 horizontal top cap of the upper cross finial
                c.P(px, wy, "concrete" if wy == 5 and dx < 5 else "stone", 6 if wy == 5 else 5)
            elif dx >= 5:
                # Shaded 2px right-side 3/4 stone depth wall
                c.P(px, wy, "kawara", 1 if dx == 6 else 2)
            else:
                mat = "stone" if (px + wy) % 3 != 0 else "flagstone"
                base = 5 if dx == 0 else (4 if dx <= 2 else 3)
                _, t = tex_cluster(px, wy, mat, base, s=47, scale=2, amt=0.38)
                c.P(px, wy, mat, t)

    # Horizontal 3/4 cross-arms (x=6..25, y=9..14: 2px flat sunlit top plane y=9..10 + 4px carved front y=11..14)
    sculpt_stone_34(c, 7, 9, 18, 2, 4, "stone", alt_mat="concrete", tt=5, ft=3, seed=53)
    c.R(23, 10, 2, 4, "kawara", 1)  # right cross-arm side depth wall

    # Carved Gothic circle-halo ring & recessed center boss around the cross intersection
    c.R(14, 10, 4, 4, "kawara", 2)
    c.R(15, 11, 2, 2, "concrete", 5)

    # 3. Thick velvet moss blanket draping upper-left cross arm & plinth corner
    paint_moss_blanket(c, 7, 8, 7, 4, seed=59)
    paint_moss_blanket(c, 6, 21, 9, 4, seed=61)

    # 4. Coiling thorny dark-emerald briar vine & 3 vivid blooming crimson Gothic roses
    thick_limb(c, [(10, 23, 2), (14, 18, 2), (18, 13, 2), (21, 9, 2)], "green", "foliage", "foliage", lit_t=4, mid_t=2, shd_t=0)
    paint_rose_bloom(c, 18, 10, big=True)
    paint_rose_bloom(c, 11, 16, big=False)
    paint_rose_bloom(c, 18, 21, big=False)

    break_large_flats(c, max_run=3, preserve={"red", "pink", "maple"})
    polish_prop(c)
    clustered_foot_shadow(c, 5, 27, 22, h=2, seed=67)
    return c


# ── 4. gm-w05-flora-blood-rose-petal-mat (32x32, 2x2, decal=True) ────────────


def build_flora_blood_rose_petal_mat(ramps: PaletteRamps) -> MaterialCanvas:
    """gm-w05-flora-blood-rose-petal-mat (32x32, decal=True): Walkable scattered crimson rose petals on dark moss."""
    c = MaterialCanvas(32, 32, ramps)

    # 5 organic low-profile dark-velvet moss cushions spanning all 4 16x16 cells (~52% transparent, 0 foot_shadow)
    moss_pads = (
        (2, 3, [(2, 9), (1, 11), (0, 12), (0, 11), (1, 10), (3, 8)], 11),
        (17, 2, [(2, 9), (0, 11), (0, 12), (1, 11), (2, 9)], 23),
        (9, 10, [(2, 11), (0, 13), (0, 13), (1, 12), (3, 10)], 37),
        (2, 19, [(2, 10), (0, 12), (0, 12), (1, 11), (2, 9)], 49),
        (16, 18, [(2, 10), (0, 12), (0, 13), (0, 12), (1, 10), (3, 8)], 61),
    )
    for px, py, spans, s in moss_pads:
        paint_spans_clustered(c, px, py, spans, "foliage", "moss", 2, seed=s)

    # Fallen whole crimson rose blossoms + wind-drifted 2-4px crimson/scarlet/burgundy petal clusters
    paint_rose_bloom(c, 5, 4, big=False)
    paint_rose_bloom(c, 13, 12, big=True)
    paint_rose_bloom(c, 20, 20, big=False)

    petal_clusters = (
        (10, 6, 3, 2, "red", 5),
        (19, 4, 4, 2, "red", 4),
        (23, 6, 3, 2, "maple", 4),
        (21, 5, 2, 2, "pink", 4),
        (10, 11, 3, 2, "red", 5),
        (19, 13, 3, 2, "maple", 3),
        (4, 20, 4, 2, "red", 4),
        (8, 22, 3, 2, "pink", 4),
        (6, 23, 3, 2, "maple", 2),
        (18, 19, 3, 2, "red", 5),
        (24, 22, 3, 2, "maple", 4),
        (16, 23, 3, 2, "red", 3),
    )
    for rx, ry, rw, rh, rmat, rt in petal_clusters:
        stamp_pad(c, rx, ry, rw, rh, rmat, rt)

    break_large_flats(c, max_run=3, preserve={"pink"})
    polish_decal(c, preserve_mats={"red", "pink", "maple"})
    return c


# ── 5. gm-w05-flora-autumn-crypt-leaves (32x32, 2x2, decal=True) ─────────────


def _paint_maple_leaf(c: MaterialCanvas, x: int, y: int, mat_hi: str, t_hi: int, mat_lo: str, t_lo: int) -> None:
    """Paint a 4x3 3/4 fallen lobed crypt maple/oak leaf cluster."""
    c.HL(x + 1, y, 2, mat_hi, t_hi)
    c.HL(x, y + 1, 3, mat_hi, max(1, t_hi - 1))
    c.P(x + 3, y + 1, mat_lo, t_lo)
    c.HL(x + 1, y + 2, 3, mat_lo, max(0, t_lo - 1))


def build_flora_autumn_crypt_leaves(ramps: PaletteRamps) -> MaterialCanvas:
    """gm-w05-flora-autumn-crypt-leaves (32x32, decal=True): Walkable drift of scarlet, russet & ash-grey leaves."""
    c = MaterialCanvas(32, 32, ramps)

    # Damp dark soil & ash-leaf bedding drifts across all 4 quadrants (~52% transparent, 0 foot_shadow)
    drifts = (
        (2, 3, [(2, 9), (0, 11), (0, 12), (1, 10), (3, 8)], "soil", "brick", 2, 13),
        (17, 3, [(2, 9), (0, 11), (0, 11), (1, 10), (3, 8)], "stone", "soil", 2, 29),
        (8, 10, [(2, 11), (0, 13), (0, 14), (1, 12), (3, 10)], "maple", "soil", 2, 43),
        (3, 19, [(2, 10), (0, 12), (0, 12), (1, 10), (3, 8)], "soil", "stone", 2, 57),
        (16, 18, [(2, 10), (0, 12), (0, 12), (1, 11), (3, 9)], "brick", "soil", 2, 71),
    )
    for px, py, spans, ma, mb, bt, s in drifts:
        paint_spans_clustered(c, px, py, spans, ma, mb, bt, seed=s)

    # Layered scarlet (`red`/`maple`), russet-amber (`orange`/`cha`), and desiccated ash-silver (`stone`/`straw`) leaves
    leaves = (
        (4, 4, "red", 5, "maple", 3),
        (9, 5, "orange", 4, "cha", 3),
        (6, 6, "stone", 5, "flagstone", 3),
        (19, 4, "straw", 5, "stone", 3),
        (23, 5, "red", 4, "maple", 2),
        (10, 11, "orange", 5, "cha", 4),
        (15, 11, "red", 5, "maple", 3),
        (13, 13, "stone", 6, "straw", 3),
        (18, 13, "cha", 6, "brick", 3),
        (5, 20, "orange", 4, "brick", 3),
        (9, 21, "red", 5, "maple", 3),
        (6, 22, "straw", 4, "stone", 2),
        (18, 19, "red", 4, "maple", 2),
        (22, 20, "orange", 5, "cha", 4),
        (20, 22, "stone", 5, "flagstone", 2),
    )
    for lx, ly, mhi, thi, mlo, tlo in leaves:
        _paint_maple_leaf(c, lx, ly, mhi, thi, mlo, tlo)

    break_large_flats(c, max_run=3)
    polish_decal(c, preserve_mats={"orange", "red"})
    return c


# ── 6. gm-w05-water-moonlight-puddle (32x32, 2x2, decal=True) ────────────────


def build_water_moonlight_puddle(ramps: PaletteRamps) -> MaterialCanvas:
    """gm-w05-water-moonlight-puddle (32x32, decal=True): Walkable blue rain puddle on cobblestones with rose petal."""
    c = MaterialCanvas(32, 32, ramps)

    # Sunken wet Gothic cobblestone border clusters across all 4 quadrants (~49% transparent, 0 foot_shadow)
    cobbles = (
        (4, 3, 6, 4, "pavement", 4),
        (11, 2, 6, 4, "kawara", 4),
        (19, 4, 6, 4, "stone", 4),
        (2, 10, 5, 5, "kawara", 3),
        (24, 10, 5, 5, "pavement", 3),
        (3, 19, 6, 5, "stone", 4),
        (23, 19, 6, 5, "kawara", 3),
        (10, 24, 6, 4, "pavement", 3),
        (17, 24, 6, 4, "stone", 3),
    )
    for cx0, cy0, cw, ch, cmat, ct in cobbles:
        sculpt_stone_34(c, cx0, cy0, cw, max(2, ch - 1), 1, cmat, alt_mat="flagstone", tt=ct, ft=1, seed=cx0 * 7 + cy0)

    # Damp moss tucked into wet cobblestone joints
    stamp_pad(c, 3, 8, 4, 2, "moss", 3)
    stamp_pad(c, 23, 8, 4, 2, "foliage", 3)
    stamp_pad(c, 7, 23, 4, 2, "moss", 4)
    stamp_pad(c, 21, 23, 4, 2, "foliage", 2)

    # Irregular 3/4 rainwater puddle filled with shimmering moonlight `blue` water hook (x=6..25, y=6..24)
    puddle_spans = [
        (10, 20), (8, 22), (7, 23), (6, 24), (6, 24), (5, 25),
        (5, 25), (6, 25), (6, 24), (6, 24), (7, 23), (7, 23),
        (8, 22), (9, 21), (11, 19),
    ]
    for idx, (x0, x1) in enumerate(puddle_spans):
        wy = 7 + idx
        for wx in range(x0, x1 + 1):
            if idx <= 1 or wx >= x1 - 1:
                # Wet recessed cobblestone lip submerged under north/east edge
                c.P(wx, wy, "blue", 1 if (wx + wy) % 2 == 0 else 2)
            else:
                d_moon = math.hypot((wx - 13.5) / 1.4, wy - 13.5)
                if d_moon <= 2.1:
                    c.P(wx, wy, "coolwhite" if d_moon <= 1.1 else "blue", 5)
                elif d_moon <= 4.0:
                    c.P(wx, wy, "blue", 5 if (wx + wy) % 3 != 0 else 4)
                elif ((wx // 3 + wy // 2) % 3 == 0):
                    c.P(wx, wy, "glass", 4)
                else:
                    c.P(wx, wy, "blue", 3 if wy < 18 else 2)

    # Floating crimson Gothic rose petals drifting on the moonlit puddle surface
    c.HL(17, 15, 3, "red", 5)
    c.HL(18, 16, 2, "maple", 3)
    c.HL(11, 18, 2, "red", 4)
    c.P(12, 19, "pink", 4)

    break_large_flats(c, max_run=3, preserve={"coolwhite", "red", "pink"})
    polish_decal(c, preserve_mats={"blue", "glass", "coolwhite", "red", "pink"})
    return c


# ── 7. gm-w05-flora-cracked-flagstones (32x32, 2x2, decal=True) ──────────────


def build_flora_cracked_flagstones(ramps: PaletteRamps) -> MaterialCanvas:
    """gm-w05-flora-cracked-flagstones (32x32, decal=True): Walkable cracked grey paving slabs rimmed with moss."""
    c = MaterialCanvas(32, 32, ramps)

    # Four staggered 3/4 weathered Gothic cemetery flagstones across the 4 quadrants (~49% transparent, 0 foot_shadow)
    slabs = (
        (2, 3, 12, 7, 1, "stone", "concrete", 5, 11),
        (17, 2, 12, 7, 1, "flagstone", "stone", 4, 23),
        (3, 17, 11, 8, 1, "flagstone", "pavement", 4, 37),
        (16, 16, 13, 8, 1, "stone", "flagstone", 5, 51),
    )
    for sx, sy, sw, st_h, sf_h, m1, m2, tt, s in slabs:
        sculpt_stone_34(c, sx, sy, sw, st_h, sf_h, m1, alt_mat=m2, tt=tt, ft=1, seed=s)
        # Chiseled corner chips so slabs look ancient & irregular
        c.P(sx, sy, None)
        c.P(sx + sw - 1, sy, None)

    # Diagonal fracture cracks + bright top-left crack catchlights across the stone tables
    c.line(6, 4, 10, 9, "kuro", 1)
    c.line(7, 4, 11, 9, "concrete", 6)
    c.line(24, 3, 20, 8, "kuro", 1)
    c.line(21, 17, 25, 23, "kuro", 1)
    c.line(22, 17, 26, 23, "stone", 6)
    c.line(6, 18, 9, 23, "kuro", 2)

    # Creeping velvet cemetery moss cushions rimming slab joints + a single fallen crimson petal
    moss_rims = (
        (12, 5, 5, 4, 61),
        (5, 10, 7, 3, 67),
        (19, 9, 7, 3, 71),
        (13, 19, 4, 5, 73),
        (5, 25, 7, 3, 79),
        (19, 24, 7, 3, 83),
    )
    for mx, my, mw, mh, ms in moss_rims:
        paint_moss_blanket(c, mx, my, mw, mh, seed=ms)

    stamp_pad(c, 18, 19, 3, 2, "red", 4)

    break_large_flats(c, max_run=3, preserve={"red"})
    polish_decal(c, preserve_mats={"red"})
    return c


# ── 8. gm-w05-flora-lichen-moss-mat (32x32, 2x2, decal=True) ─────────────────


def _paint_lichen_rosette(c: MaterialCanvas, x: int, y: int) -> None:
    """Paint a 4x3 pale silver-sage crustose lichen rosette on dark moss."""
    c.HL(x + 1, y, 2, "coolwhite", 4)
    c.HL(x, y + 1, 4, "straw", 4)
    c.P(x + 1, y + 1, "coolwhite", 5)
    c.HL(x + 1, y + 2, 2, "moss", 4)


def build_flora_lichen_moss_mat(ramps: PaletteRamps) -> MaterialCanvas:
    """gm-w05-flora-lichen-moss-mat (32x32, decal=True): Walkable dark-teal and olive moss cushion decal."""
    c = MaterialCanvas(32, 32, ramps)

    # 5 multi-lobed dark-teal (`foliage`/`teal`) & olive (`midori`/`moss`) cushions (~51% transparent, 0 foot_shadow)
    cushions = (
        (2, 3, [(2, 9), (0, 11), (0, 12), (0, 11), (1, 10), (3, 8)], "foliage", "teal", 3, 17),
        (17, 2, [(2, 9), (0, 11), (0, 12), (1, 11), (2, 9)], "midori", "moss", 3, 31),
        (8, 10, [(2, 11), (0, 13), (0, 14), (0, 13), (1, 11), (3, 9)], "foliage", "midori", 3, 47),
        (2, 18, [(2, 10), (0, 12), (0, 12), (1, 11), (2, 9)], "midori", "foliage", 3, 59),
        (16, 18, [(2, 10), (0, 12), (0, 13), (0, 12), (1, 10), (3, 8)], "teal", "moss", 2, 73),
    )
    for px, py, spans, ma, mb, bt, s in cushions:
        paint_spans_clustered(c, px, py, spans, ma, mb, bt, seed=s)

    # Raised 3/4 velvet moss pillows & pale silver-sage crustose lichen rosettes
    stamp_pad(c, 5, 4, 4, 3, "teal", 4)
    stamp_pad(c, 20, 4, 4, 3, "midori", 5)
    stamp_pad(c, 13, 12, 5, 3, "moss", 4)
    stamp_pad(c, 5, 20, 4, 3, "midori", 5)
    stamp_pad(c, 20, 20, 4, 3, "foliage", 4)

    for lx, ly in ((8, 6), (22, 5), (11, 13), (7, 21), (22, 22)):
        _paint_lichen_rosette(c, lx, ly)

    break_large_flats(c, max_run=3, preserve={"coolwhite"})
    polish_decal(c, preserve_mats={"coolwhite", "straw"})
    return c


BUILDERS = {
    "gm-w05-fauna-dew-cobweb-branch": build_fauna_dew_cobweb_branch,
    "gm-w05-fauna-wisp-reeds": build_fauna_wisp_reeds,
    "gm-w05-ruin-rose-headstone": build_ruin_rose_headstone,
    "gm-w05-flora-blood-rose-petal-mat": build_flora_blood_rose_petal_mat,
    "gm-w05-flora-autumn-crypt-leaves": build_flora_autumn_crypt_leaves,
    "gm-w05-water-moonlight-puddle": build_water_moonlight_puddle,
    "gm-w05-flora-cracked-flagstones": build_flora_cracked_flagstones,
    "gm-w05-flora-lichen-moss-mat": build_flora_lichen_moss_mat,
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
