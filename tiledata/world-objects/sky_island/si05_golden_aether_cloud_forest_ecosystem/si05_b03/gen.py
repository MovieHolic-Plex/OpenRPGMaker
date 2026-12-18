#!/usr/bin/env python3
"""si05_b03 generator: 8 palette-locked 3/4 sky-island props (OPRN v5 + Derek Yu v3.1).

Items:
  1. si-w05-rock-aether-marble-crag   (48x48, 3x3, formClass B)
  2. si-w05-log-golden-moss-column    (48x32, 3x2, formClass B)
  3. si-w05-stump-sundial-root        (32x32, 2x2, formClass B)
  4. si-w05-water-celestial-basin     (64x48, 4x3, formClass B)
  5. si-w05-water-aether-fountain     (48x32, 3x2, formClass B)
  6. si-w05-craft-sacred-flame-brazier(32x48, 2x3, formClass B)
  7. si-w05-fungi-aether-lumen        (32x32, 2x2, formClass A)
  8. si-w05-craft-ambrosia-beehive    (32x32, 2x2, formClass B)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/sky-island.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chunky pixel cluster (never 1px salt-and-pepper)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def sculpt_marble_mass(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    top_mat: str = "white",
    front_mat: str = "coolwhite",
    shd_mat: str = "stone",
    tt: int = 5,
    ft: int = 3,
    seed: int = 1,
) -> None:
    """Sculpt a stepped 3/4 sky-marble boulder block with clear horizontal top plane & bevel."""
    nt = c.ramp_len(top_mat)
    nf = c.ramp_len(front_mat)
    ns = c.ramp_len(shd_mat)
    hi = min(nt - 1, tt + 1)

    for dy in range(top_h):
        inset = 2 if (dy == 0 and w >= 9) else (1 if (dy in (0, top_h - 1) and w >= 5) else 0)
        rw = max(2, w - inset * 2)
        c.F(
            x + inset,
            y + dy,
            rw,
            1,
            lambda wx, wy, lx, ly: tex_cluster(wx, wy, top_mat, tt, s=seed + 13, scale=2, amt=0.38),
        )
    if w >= 5 and top_h >= 2:
        stamp_pad(c, x + 1, y + 1, max(2, (w * 2) // 5), max(2, top_h // 2), top_mat, hi)
    c.HL(x + 1, y + top_h - 1, max(2, w - 3), top_mat, hi)

    for dy in range(front_h):
        inset_l = 1 if (dy == front_h - 1 and w >= 6) else 0
        inset_r = 1 if (dy >= front_h - 2 and w >= 7) else 0
        rw = max(2, w - inset_l - inset_r)
        use_shd = dy >= front_h - 2
        m = shd_mat if use_shd else front_mat
        bt = max(1, min((ns if use_shd else nf) - 2, ft - (1 if dy >= front_h // 2 else 0)))
        c.F(
            x + inset_l,
            y + top_h + dy,
            rw,
            1,
            lambda wx, wy, lx, ly, mm=m, b=bt: tex_cluster(wx, wy, mm, b, s=seed + 31, scale=2, amt=0.38),
        )

    if front_h >= 2:
        c.HL(x + 1, y + top_h, max(2, w - 2), shd_mat, max(1, min(ns - 2, ft)))
        rw = max(2, w // 4)
        for dy in range(1, max(2, front_h - 1)):
            for dx in range(rw):
                px = x + w - rw - 1 + dx
                py = y + top_h + dy
                t = 1 if (dx + dy) % 3 == 0 else 2
                c.P(px, py, shd_mat, min(ns - 1, t))


def paint_golden_moss(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, gold: bool = True, seed: int = 7) -> None:
    """Paint a stepped 3/4 emerald-and-golden sky-moss pad overhanging marble edges."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and ((dx == 0 and dy == 0) or (dx == w - 1 and dy == h - 1)):
                continue
            bx, by = (x + dx) // 2, (y + dy) // 2
            r = h32(bx, by, seed) % 5
            if gold and dy < max(2, (h + 1) // 2) and dx < (w * 3) // 4 and r in (0, 1, 2):
                c.P(x + dx, y + dy, "yellow" if r != 2 else "orange", 4 if dy == 0 else 3)
            else:
                c.P(x + dx, y + dy, "moss" if r % 2 == 0 else "foliage", 4 if dy == 0 else (3 if dy < h - 1 else 2))
    c.HL(x + 1, y + h, max(2, w - 2), "foliage", 1)


def paint_aether_prism(
    c: MaterialCanvas,
    cx: int,
    base_y: int,
    w: int,
    h: int,
    *,
    tilt: int = 0,
    seed: int = 19,
) -> None:
    """Sculpt a 3/4 hexagonal glowing cyan-azure crystal prism with top facet & inner core glow."""
    top_y = base_y - h
    # Top 3/4 oblique hexagonal crystal facet (3-4px tall bright horizontal/oblique cap)
    cap_h = max(3, min(4, h // 3 + 1))
    cap_cx = cx + tilt
    for dy in range(cap_h):
        span = max(1, (w // 2) - (1 if dy in (0, cap_h - 1) and w >= 5 else 0))
        for dx in range(-span, span + 1):
            mat = "teal" if dx <= 0 else "blue"
            tone = 5 if (dx <= 0 and dy <= 1) else 4
            c.P(cap_cx + dx, top_y + dy, mat, tone)
    c.P(cap_cx - 1, top_y + 1, "white", 6)
    c.P(cap_cx, top_y + 1, "teal", 5)

    # Prism vertical/tilted 3-facet shaft (left sunlit teal, center glowing blue-teal, right deep blue)
    body_h = max(2, h - cap_h + 1)
    for dy in range(body_h):
        u = dy / max(1, body_h - 1)
        row_cx = int(round(cap_cx * (1.0 - u) + cx * u))
        half = w // 2
        for dx in range(-half, -half + w):
            px = row_cx + dx
            py = top_y + cap_h + dy - 1
            frac = (dx + half) / max(1, w - 1)
            j = h32(px // 2, py // 2, seed) % 3
            if frac < 0.34:
                c.P(px, py, "teal", 5 if dy < body_h // 2 and j != 0 else 4)
            elif frac < 0.68:
                c.P(px, py, "blue" if j == 0 else "teal", 4 if dy < body_h - 2 else 3)
            else:
                c.P(px, py, "blue", 2 if dy < body_h - 2 else 1)

    # Socket cyan rim-glow collar onto surrounding white stone
    for dx in range(-w // 2 - 1, w // 2 + 2):
        gx, gy = cx + dx, base_y
        if c.on(gx, gy):
            c.P(gx, gy, "glass" if dx > 0 else "teal", 3 if dx > 0 else 4)


def grounded_shadow(c: MaterialCanvas, x: int, y: int, w: int, *, h: int = 2) -> None:
    """Paint an opaque 2px grounded contact shadow with stepped ink[0]/ink[1] AO clusters (avoids wide flat bar)."""
    for dy in range(h):
        inset = 1 if (dy == h - 1 and w >= 6) else 0
        for dx in range(inset, max(inset, w - inset)):
            px, py = x + dx, y + dy
            if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                edge_dist = min(dx - inset, (w - inset - 1) - dx)
                tone = 1 if (dy == h - 1 and (px // 3) % 2 == 1) or edge_dist < 2 or ((px // 4 + dy) % 3 == 0) else 0
                c.P(px, py, "ink", tone)


def break_large_flat_runs(c: MaterialCanvas) -> None:
    """Break any accidental uniform single-tone blocks with subtle +/-1 step 2px grain so fl <= 0.04."""
    for y in range(0, c.h, 2):
        for x in range(0, c.w, 2):
            g = c.get(x, y)
            if g is None or g[0] == "ink":
                continue
            mat, t = g
            same = 0
            for dy in range(-1, 3):
                for dx in range(-1, 3):
                    if c.get(x + dx, y + dy) == g:
                        same += 1
            if same >= 8 and (h32(x // 2, y // 2, 97) % 2 == 0):
                n = c.ramp_len(mat)
                nt = t - 1 if t >= n - 1 else (t + 1 if t <= 1 else (t + 1 if (x // 2 + y // 2) % 2 == 0 else t - 1))
                for dy in range(2):
                    for dx in range(2):
                        if c.get(x + dx, y + dy) == g:
                            c.P(x + dx, y + dy, mat, max(0, min(n - 1, nt)))


def cleanup_and_selout(c: MaterialCanvas, *, skip_mats: tuple[str, ...] = ("ink",)) -> None:
    """Remove isolated 1px confetti and apply Derek Yu v3.1 top-left sunlit selective outline."""
    glow_keep = {"yellow", "orange", "red", "teal", "blue", "white"}
    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(c.h):
        for x in range(c.w):
            cur = snap[y][x]
            if cur is None or cur[0] in skip_mats or cur[0] in glow_keep:
                continue
            orth = [
                snap[y + dy][x + dx]
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] is not None
            ]
            if len(orth) == 4 and cur not in orth:
                best = max(set(orth), key=orth.count)
                c.P(x, y, best[0], best[1])

    break_large_flat_runs(c)

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    cx_mid, cy_mid = c.w * 0.50, c.h * 0.52
    for y in range(c.h):
        for x in range(c.w):
            cur = snap[y][x]
            if cur is None or cur[0] in skip_mats:
                continue
            mat, tone = cur
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            # Keep active flame/bee/glow crests bright on upper edges
            if mat in ("yellow", "orange", "red") and (up_e or lf_e):
                continue
            if dn_e or (rt_e and not up_e and y >= cy_mid - 2):
                floor_t = 0 if y >= c.h - 5 else 1
                if mat in ("white", "coolwhite", "cream"):
                    c.P(x, y, "stone", floor_t + 1)
                else:
                    c.P(x, y, mat, min(tone, floor_t))
            elif rt_e and not up_e:
                if mat in ("white", "coolwhite"):
                    c.P(x, y, "coolwhite", min(tone, 2))
                else:
                    c.P(x, y, mat, min(tone, max(1, tone - 1)))
            elif up_e or lf_e:
                n = c.ramp_len(mat)
                if mat in ("white", "coolwhite") and tone >= n - 1 and x > cx_mid:
                    c.P(x, y, "coolwhite", 4)


# ── 1. si-w05-rock-aether-marble-crag (48x48, 3x3) ────────────────────────────


def build_rock_aether_marble_crag(ramps: PaletteRamps) -> MaterialCanvas:
    """48x48: 3/4 white-and-grey sky stone boulder embedded with glowing cyan aether prisms."""
    c = MaterialCanvas(48, 48, ramps)

    # Upper-right & upper-left back marble tiers (occupying top row cells 0,0 / 1,0 / 2,0 cleanly)
    sculpt_marble_mass(c, 25, 8, 18, 6, 10, top_mat="coolwhite", front_mat="stone", shd_mat="pavement", tt=4, ft=3, seed=11)
    sculpt_marble_mass(c, 5, 6, 22, 8, 12, top_mat="white", front_mat="coolwhite", shd_mat="stone", tt=5, ft=3, seed=23)

    # Broad mid-central 3/4 marble plateau (9px flat top plane!)
    sculpt_marble_mass(c, 9, 15, 29, 9, 13, top_mat="white", front_mat="coolwhite", shd_mat="stone", tt=5, ft=3, seed=37)

    # Flanking lower-left and lower-right stepped boulder spurs (staggered Y-depth: y=43 left, y=41 right)
    sculpt_marble_mass(c, 3, 24, 17, 7, 12, top_mat="cream", front_mat="coolwhite", shd_mat="stone", tt=5, ft=3, seed=49)
    sculpt_marble_mass(c, 28, 23, 17, 6, 12, top_mat="coolwhite", front_mat="stone", shd_mat="pavement", tt=4, ft=2, seed=61)
    sculpt_marble_mass(c, 15, 29, 18, 6, 9, top_mat="white", front_mat="coolwhite", shd_mat="stone", tt=5, ft=3, seed=73)

    # Carved golden sanctuary vein & fissure glowing with cyan aether light
    c.R(18, 22, 11, 2, "blue", 2)
    c.R(19, 24, 5, 7, "blue", 3)
    c.R(20, 25, 3, 5, "teal", 5)
    stamp_pad(c, 11, 23, 5, 2, "yellow", 4)
    stamp_pad(c, 27, 30, 5, 2, "yellow", 3)

    # Three distinct 3/4 faceted glowing cyan-azure aether crystal prisms bursting from the marble crag
    paint_aether_prism(c, 15, 16, 7, 13, tilt=-2, seed=101)   # Tall dominant upper-left prism (y=3..16)
    paint_aether_prism(c, 34, 18, 6, 12, tilt=2, seed=107)    # Upper-right angled prism (y=6..18)
    paint_aether_prism(c, 28, 29, 6, 10, tilt=1, seed=113)    # Mid-front-right prism cluster (y=19..29)
    paint_aether_prism(c, 11, 31, 5, 8, tilt=-1, seed=119)    # Lower-left minor crystal spur (y=23..31)

    # Velvet golden & emerald sky-moss cushions on marble shoulders
    paint_golden_moss(c, 6, 14, 9, 4, gold=True, seed=5)
    paint_golden_moss(c, 21, 15, 8, 3, gold=True, seed=9)
    paint_golden_moss(c, 32, 23, 9, 3, gold=False, seed=13)
    paint_golden_moss(c, 16, 39, 8, 3, gold=True, seed=17)

    cleanup_and_selout(c)
    grounded_shadow(c, 4, 43, 15, h=2)
    grounded_shadow(c, 15, 44, 18, h=2)
    grounded_shadow(c, 29, 41, 15, h=2)
    return c


# ── 2. si-w05-log-golden-moss-column (48x32, 3x2) ─────────────────────────────


def build_log_golden_moss_column(ramps: PaletteRamps) -> MaterialCanvas:
    """48x32: Fallen 3/4 fluted white marble column segment wrapped in golden moss and roots."""
    c = MaterialCanvas(48, 32, ramps)

    # Molded Doric/Celestial column capital/base ring on the left (x=3..11, y=6..26)
    sculpt_marble_mass(c, 3, 6, 9, 8, 12, top_mat="white", front_mat="cream", shd_mat="stone", tt=5, ft=3, seed=14)
    c.VL(11, 8, 17, "yellow", 4)  # Gold bronze collar trim
    c.VL(12, 9, 16, "cha", 3)

    # Main horizontal fallen fluted marble barrel (x=12..38, top deck y=8..15, front belly y=16..26)
    for y in range(8, 16):
        inset_r = 1 if y in (8, 15) else 0
        for x in range(12, 39 - inset_r):
            flute = (y - 8) % 3
            mat = "white" if y <= 13 else "cream"
            base_t = 6 if (y in (9, 12) and (x + y) % 3 != 0) else (4 if flute == 2 else 5)
            t = tex_cluster(x, y, mat, min(c.ramp_len(mat) - 1, base_t), s=21, scale=2, amt=0.30)[1]
            c.P(x, y, mat, t)
    # 1px sunlit front cylinder crest bevel
    c.HL(12, 14, 25, "white", 6)

    # Shaded fluted front cylinder belly (y=16..26)
    for y in range(16, 27):
        for x in range(12, 38 - (1 if y >= 25 else 0)):
            flute_groove = (y in (18, 21, 24))
            mat = "stone" if (y >= 23 or flute_groove) else "coolwhite"
            bt = 1 if y >= 25 else (2 if (y >= 22 or flute_groove) else 3)
            t = tex_cluster(x, y, mat, bt, s=33, scale=2, amt=0.32)[1]
            c.P(x, y, mat, t)

    # Broken 3/4 elliptical cross-section fracture face on the right (x=35..41, y=9..25) + fallen rubble chunk
    for dy in range(-7, 8):
        for dx in range(-3, 4):
            if (dx / 3.2) ** 2 + (dy / 7.5) ** 2 <= 1.0:
                px, py = 38 + dx, 17 + dy
                mat = "cream" if dx <= 0 and dy <= 1 else "stone"
                tone = 4 if (dx < 0 and dy < 0) else (3 if dy < 3 else 2)
                c.P(px, py, mat, tone)
    # Center dowel socket inside broken marble core
    c.R(37, 16, 2, 3, "pavement", 1)
    # Detached broken marble fragment on ground at right (x=39..45, y=19..27)
    sculpt_marble_mass(c, 39, 19, 6, 4, 4, top_mat="white", front_mat="coolwhite", shd_mat="stone", tt=5, ft=2, seed=55)

    # Lush golden-amber & emerald moss blanket + pale celestial roots wrapping over the column barrel
    paint_golden_moss(c, 14, 7, 11, 6, gold=True, seed=41)
    paint_golden_moss(c, 16, 13, 7, 6, gold=True, seed=43)
    paint_golden_moss(c, 27, 8, 8, 5, gold=True, seed=47)
    paint_golden_moss(c, 5, 22, 7, 4, gold=False, seed=51)
    paint_golden_moss(c, 33, 23, 7, 4, gold=True, seed=53)

    # Pale-wood creeping roots gripping the fluted marble
    for step, (rx, ry) in enumerate([(13, 12), (14, 15), (15, 19), (14, 23), (13, 26)]):
        c.R(rx, ry, 2, 2, "cedar" if step < 3 else "wood", 5 - min(3, step))
    for step, (rx, ry) in enumerate([(26, 11), (27, 15), (28, 19), (29, 23), (30, 26)]):
        c.R(rx, ry, 2, 2, "cedar" if step < 2 else "wood", 4 - min(3, step))

    cleanup_and_selout(c)
    grounded_shadow(c, 3, 26, 35, h=2)
    grounded_shadow(c, 39, 27, 6, h=2)
    return c


# ── 3. si-w05-stump-sundial-root (32x32, 2x2) ─────────────────────────────────


def build_stump_sundial_root(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32: 3/4 pale-barked stump with golden heartwood and tiny cyan sprouts."""
    c = MaterialCanvas(32, 32, ramps)

    # Back root toes (higher Y depth)
    stamp_pad(c, 4, 19, 5, 4, "cedar", 4)
    stamp_pad(c, 23, 19, 5, 4, "wood", 2)

    # Vertical fluted cream-white & pale-cedar stump trunk (x=7..24, y=10..26)
    for y in range(11, 27):
        flare = max(0, (y - 17) // 2)
        xl, xr = 7 - flare, 24 + flare
        w = xr - xl + 1
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            groove = (x in (12, 17, 21))
            if fx < 0.28:
                c.P(x, y, "cream" if not groove else "cedar", 5 if fx < 0.14 else 4)
            elif fx < 0.62:
                c.P(x, y, "cedar" if groove else "cream", 3 if not groove else 2)
            else:
                c.P(x, y, "wood" if (fx > 0.82 or groove) else "cedar", 1 if fx > 0.84 else 2)

    # Flaring front 3D root buttresses (staggered Y-depth)
    for step, (rx, ry, rw) in enumerate([(8, 22, 4), (6, 25, 5), (4, 27, 5)]):
        stamp_pad(c, rx, ry, rw, 3, "cream" if step == 0 else "cedar", 5 - step)
    for step, (rx, ry, rw) in enumerate([(14, 23, 4), (13, 26, 5)]):
        stamp_pad(c, rx, ry, rw, 3, "cedar", 4 - step)
    for step, (rx, ry, rw) in enumerate([(20, 22, 4), (22, 25, 5), (23, 26, 5)]):
        stamp_pad(c, rx, ry, rw, 3, "wood", 3 - min(2, step))
    # Dark root-arch hollow
    c.R(10, 25, 3, 3, "darkwood", 1)
    c.R(19, 25, 3, 3, "darkwood", 0)

    # Wide 3/4 horizontal elliptical cut-top plane (cx=15.5, cy=10.5, rx=9.5, ry=5.5 -> 11px tall top!)
    for y in range(5, 17):
        for x in range(6, 26):
            dx = (x - 15.5) / 9.5
            dy = (y - 10.5) / 5.5
            d = math.sqrt(dx * dx + dy * dy)
            if d <= 1.03:
                if d >= 0.84:
                    # Pale cream-white outer bark collar
                    c.P(x, y, "white" if (dy > 0.1 and dx < 0.4) else "cream", 6 if dy > 0.2 else 4)
                elif d >= 0.60:
                    # Outer golden sapwood ring
                    c.P(x, y, "yellow", 5 if (dx < 0.2 and dy < 0.2) else 4)
                elif d >= 0.38:
                    # Warm amber sundial growth ring
                    c.P(x, y, "orange", 4 if dx < 0 else 3)
                elif d >= 0.18:
                    # Bright golden inner ring
                    c.P(x, y, "yellow", 5)
                else:
                    # Glowing amber heartwood core
                    c.P(x, y, "cha", 5)
    # 1px overhang shadow beneath front bark collar
    c.HL(8, 16, 15, "wood", 2)

    # Velvet moss pad & tiny glowing cyan aether sprouts budding on left rim & front-right root
    paint_golden_moss(c, 5, 16, 6, 3, gold=False, seed=61)
    # Left rim cyan sprout (2-3px chunky leaves)
    c.R(5, 11, 3, 2, "teal", 5)
    c.R(4, 12, 2, 2, "teal", 4)
    c.R(6, 13, 2, 2, "blue", 4)
    # Front-right root cyan twin-leaf sprout
    c.R(23, 19, 3, 2, "teal", 5)
    c.R(25, 20, 3, 2, "blue", 4)
    c.R(22, 21, 3, 2, "foliage", 4)

    cleanup_and_selout(c)
    grounded_shadow(c, 4, 28, 24, h=2)
    return c


# ── 4. si-w05-water-celestial-basin (64x48, 4x3) ──────────────────────────────


def build_water_celestial_basin(ramps: PaletteRamps) -> MaterialCanvas:
    """64x48: 3/4 white-stone rimmed sky pool filled with sparkling azure water and golden petals."""
    c = MaterialCanvas(64, 48, ramps)

    # Carved octagonal 3/4 marble sanctuary pool footprint (x=3..60, y=5..43)
    # 1. Shaded 3/4 front marble apron wall (y=29..43)
    for y in range(29, 44):
        chamfer = max(0, 6 - (43 - y) * 2) if y >= 41 else 0
        xl, xr = 4 + chamfer, 59 - chamfer
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, xr - xl)
            panel = (14 <= x <= 26 or 37 <= x <= 49) and (33 <= y <= 40)
            if panel:
                mat = "stone" if y in (33, 40) or x in (14, 26, 37, 49) else "coolwhite"
                bt = 2 if mat == "stone" else (3 if fx < 0.5 else 2)
            else:
                mat = "stone" if (fx > 0.78 or y >= 41 or y == 31) else "coolwhite"
                bt = 1 if (y >= 42 and fx > 0.7) else (2 if mat == "stone" else (4 if fx < 0.25 else 3))
            t = tex_cluster(x, y, mat, bt, s=77, scale=2, amt=0.35)[1]
            c.P(x, y, mat, t)

    # Gold relief trim band along front marble apron
    for x in range(15, 26):
        c.P(x, 36, "yellow" if x % 3 != 0 else "orange", 4 if x < 21 else 3)
    for x in range(38, 49):
        c.P(x, 36, "yellow" if x % 3 != 0 else "orange", 3)

    # 2. Wide 3/4 horizontal carved marble top rim deck (y=6..31, elliptical/octagonal ring)
    for y in range(6, 32):
        dy = (y - 18.5) / 12.8
        if abs(dy) > 1.0:
            continue
        half_w = int(round(28.5 * math.sqrt(max(0.0, 1.0 - dy * dy * 0.82))))
        for x in range(32 - half_w, 32 + half_w):
            mat = "white" if (x < 44 and y < 27) else "cream"
            bt = 6 if (x < 26 and y < 16) else 5
            t = tex_cluster(x, y, mat, bt, s=83, scale=2, amt=0.36)[1]
            c.P(x, y, mat, t)

    # Four carved corner marble finial blocks on the rim (adds crisp 3/4 architectural silhouette!)
    sculpt_marble_mass(c, 8, 6, 8, 4, 4, top_mat="white", front_mat="coolwhite", shd_mat="stone", tt=5, ft=3, seed=91)
    sculpt_marble_mass(c, 48, 6, 8, 4, 4, top_mat="cream", front_mat="coolwhite", shd_mat="stone", tt=5, ft=2, seed=92)
    sculpt_marble_mass(c, 5, 25, 8, 4, 5, top_mat="white", front_mat="coolwhite", shd_mat="stone", tt=5, ft=3, seed=93)
    sculpt_marble_mass(c, 51, 25, 8, 4, 5, top_mat="cream", front_mat="stone", shd_mat="pavement", tt=4, ft=2, seed=94)
    # Golden inlay medallions on corner pedestals
    stamp_pad(c, 10, 7, 4, 2, "yellow", 4)
    stamp_pad(c, 50, 7, 4, 2, "yellow", 4)
    stamp_pad(c, 7, 26, 4, 2, "yellow", 5)
    stamp_pad(c, 53, 26, 4, 2, "orange", 4)

    # 3. Recessed inner pool cavity: 3px visible vertical back stone wall + sparkling azure water plane!
    for y in range(10, 28):
        dy = (y - 19.0) / 9.2
        if abs(dy) > 1.0:
            continue
        half_w = int(round(22.5 * math.sqrt(max(0.0, 1.0 - dy * dy * 0.85))))
        for x in range(32 - half_w, 32 + half_w):
            # Inner north marble basin drop wall (3px vertical drop at top of cavity -> unmistakable 3/4 depth!)
            north_y = 19.0 - 9.2 * math.sqrt(max(0.0, 1.0 - ((x - 32) / 23.0) ** 2 * 0.85))
            depth_from_rim = y - int(round(north_y))
            if depth_from_rim <= 2:
                c.P(x, y, "stone" if depth_from_rim < 2 else "blue", 2 if x > 32 else 3)
            else:
                # Sparkling azure sky-water surface (blue + teal + glass ripples)
                bx, by = x // 3, y // 2
                r = h32(bx, by, 131) % 6
                if r == 0:
                    c.P(x, y, "teal", 4 if y < 22 else 3)
                elif r in (1, 2):
                    c.P(x, y, "blue", 4 if (x < 38 and y < 23) else 3)
                elif r == 3:
                    c.P(x, y, "glass", 4)
                else:
                    c.P(x, y, "blue", 2 if y < 16 else 3)

    # Crisp horizontal water-ripple highlight bars & cloud-white sparkles
    c.HL(18, 16, 7, "blue", 5)
    c.HL(20, 15, 4, "white", 6)
    c.HL(34, 18, 8, "teal", 5)
    c.HL(25, 22, 9, "blue", 5)
    c.HL(27, 22, 3, "white", 6)
    c.HL(39, 24, 6, "blue", 5)

    # Floating 2-4px golden celestial petals drifting on the azure water
    stamp_pad(c, 15, 19, 3, 2, "yellow", 5)
    c.P(17, 20, "orange", 4)
    stamp_pad(c, 30, 15, 3, 2, "yellow", 5)
    stamp_pad(c, 42, 20, 4, 2, "orange", 4)
    c.R(42, 20, 2, 2, "yellow", 5)
    stamp_pad(c, 22, 24, 3, 2, "yellow", 4)

    # Sunlit front inner rim bevel (y=28) + emerald/gold moss cushions along stone base
    c.HL(14, 28, 36, "white", 6)
    paint_golden_moss(c, 8, 39, 8, 3, gold=True, seed=141)
    paint_golden_moss(c, 47, 39, 8, 3, gold=False, seed=143)

    cleanup_and_selout(c)
    grounded_shadow(c, 5, 43, 54, h=2)
    return c


# ── 5. si-w05-water-aether-fountain (48x32, 3x2) ──────────────────────────────


def build_water_aether_fountain(ramps: PaletteRamps) -> MaterialCanvas:
    """48x32: 3/4 carved marble spout pouring rippling blue sky-water."""
    c = MaterialCanvas(48, 32, ramps)

    # 1. Lower-front/right 3/4 carved marble catch basin (x=10..44, y=11..28)
    # Shaded front stone curb (y=22..28)
    sculpt_marble_mass(c, 11, 12, 33, 10, 6, top_mat="white", front_mat="coolwhite", shd_mat="stone", tt=5, ft=3, seed=31)
    # Carve recessed water trough inside catch basin (x=15..40, y=14..21)
    c.R(15, 14, 25, 2, "stone", 2)  # Visible 2px inner back basin wall!
    for y in range(16, 22):
        for x in range(15, 40):
            bx, by = x // 3, y // 2
            r = h32(bx, by, 67) % 5
            if r == 0:
                c.P(x, y, "teal", 4)
            elif r in (1, 2):
                c.P(x, y, "blue", 4 if y >= 18 else 3)
            else:
                c.P(x, y, "blue", 2 if y == 16 else 3)
    c.HL(15, 22, 25, "white", 6)  # Front inner rim highlight

    # 2. Elevated upper-left 3/4 carved marble fountain head pier (x=4..22, y=3..24)
    sculpt_marble_mass(c, 4, 3, 18, 7, 15, top_mat="white", front_mat="cream", shd_mat="stone", tt=5, ft=3, seed=17)
    # Gold celestial relief crest & wing motif on fountain pier
    c.R(7, 5, 11, 2, "yellow", 4)
    c.R(8, 12, 8, 5, "stone", 2)
    c.R(9, 13, 6, 3, "yellow", 4)
    c.R(10, 13, 3, 2, "orange", 4)

    # 3. Projecting 3/4 carved stone water spout channel (x=18..27, y=8..13)
    sculpt_marble_mass(c, 18, 8, 9, 3, 3, top_mat="cream", front_mat="coolwhite", shd_mat="stone", tt=5, ft=3, seed=29)
    # Azure water flowing along open top trough of spout
    c.R(18, 9, 8, 2, "blue", 4)
    c.HL(19, 9, 6, "teal", 5)

    # 4. Arching 4px waterfall stream pouring from spout lip (x=25..29, y=10..19) + white foam ring!
    for y in range(10, 20):
        sx = 25 + (1 if y >= 13 else 0) + (1 if y >= 17 else 0)
        c.P(sx, y, "white" if y in (10, 14, 18) else "teal", 6 if y in (10, 14, 18) else 5)
        c.P(sx + 1, y, "blue", 5)
        c.P(sx + 2, y, "teal" if y % 2 == 0 else "blue", 4)
        c.P(sx + 3, y, "blue", 3)

    # Splash foam crown & concentric azure ripples in basin around impact (x=23..36, y=17..21)
    stamp_pad(c, 25, 18, 6, 3, "white", 6)
    c.HL(23, 19, 3, "blue", 5)
    c.HL(31, 19, 5, "teal", 5)
    c.HL(18, 18, 4, "blue", 5)
    c.HL(34, 17, 4, "blue", 5)

    # Golden & emerald moss pads hugging fountain base
    paint_golden_moss(c, 5, 21, 7, 4, gold=True, seed=71)
    paint_golden_moss(c, 36, 24, 7, 3, gold=True, seed=73)

    cleanup_and_selout(c)
    grounded_shadow(c, 4, 25, 8, h=2)
    grounded_shadow(c, 11, 28, 33, h=2)
    return c


# ── 6. si-w05-craft-sacred-flame-brazier (32x48, 2x3) ─────────────────────────


def build_craft_sacred_flame_brazier(ramps: PaletteRamps) -> MaterialCanvas:
    """32x48: 3/4 white-stone tripod brazier burning with vivid orange-gold sacred flame."""
    c = MaterialCanvas(32, 48, ramps)

    # 1. Stepped 3/4 circular/octagonal white-marble base plinth (x=6..25, y=37..44)
    sculpt_marble_mass(c, 6, 37, 20, 4, 4, top_mat="cream", front_mat="coolwhite", shd_mat="stone", tt=5, ft=3, seed=19)
    # Recessed rear tripod leg (x=14..17, y=30..38)
    c.R(14, 30, 4, 8, "stone", 1)
    c.VL(15, 31, 7, "stone", 2)

    # 2. Wide 3/4 fluted white-marble & bronze-gold fire bowl (x=4..27, y=19..31)
    # Bowl lower fluted belly (y=24..31)
    for y in range(24, 32):
        taper = max(0, (y - 24) * 3 // 2)
        xl, xr = 5 + taper, 26 - taper
        w = max(4, xr - xl + 1)
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            flute = (x % 3 == 0)
            if y == 25:
                # Golden bronze decorative band around bowl waist
                c.P(x, y, "yellow" if fx < 0.45 else "cha", 5 if fx < 0.25 else (4 if fx < 0.65 else 2))
            elif fx < 0.30:
                c.P(x, y, "white" if not flute else "cream", 5)
            elif fx < 0.66:
                c.P(x, y, "coolwhite" if not flute else "stone", 3)
            else:
                c.P(x, y, "stone", 1 if fx > 0.85 else 2)

    # Front-left and front-right sculpted 3D marble-and-gold tripod legs (y=29..42)
    for step, (lx, ly) in enumerate([(7, 29), (6, 32), (6, 35), (5, 38), (5, 40)]):
        c.R(lx, ly, 4, 3, "white" if step < 3 else "cream", 5 if step < 2 else 4)
        c.P(lx, ly, "yellow", 5 if step == 0 else 4)  # Gold claw knee mount
        c.P(lx + 3, ly + 1, "stone", 2)
    for step, (rx, ry) in enumerate([(21, 29), (22, 32), (22, 35), (23, 38), (23, 40)]):
        c.R(rx, ry, 4, 3, "coolwhite" if step < 2 else "stone", 3 if step < 2 else 2)
        c.P(rx + 1, ry, "cha", 4)
        c.P(rx + 3, ry + 1, "pavement", 1)

    # 3. Clear 3/4 horizontal elliptical bowl rim & glowing sacred coal bed (x=4..27, y=18..24)
    for y in range(18, 25):
        for x in range(4, 28):
            dx = (x - 15.5) / 11.8
            dy = (y - 21.0) / 3.4
            d = math.sqrt(dx * dx + dy * dy)
            if d <= 1.04:
                if d >= 0.74:
                    # Warm flame-lit marble rim top!
                    c.P(x, y, "white" if (dy > 0 or dx < 0.3) else "cream", 6 if dy > 0.1 else 5)
                else:
                    # Glowing crimson-amber coal bed inside 3/4 bowl
                    c.P(x, y, "red" if (x + y) % 3 == 0 else "orange", 3 if d > 0.45 else 4)

    # 4. Roaring multi-tongued vivid orange-gold sacred flame (y=3..21, stepped 2-5px tongues!)
    # Outer crimson-orange flame envelope
    stamp_pad(c, 8, 15, 16, 6, "red", 4)
    stamp_pad(c, 9, 11, 14, 7, "orange", 3)
    stamp_pad(c, 7, 13, 5, 5, "red", 4)     # Left outer lick
    stamp_pad(c, 20, 14, 5, 5, "red", 3)    # Right outer lick
    stamp_pad(c, 11, 7, 10, 7, "orange", 4)
    stamp_pad(c, 13, 4, 5, 5, "orange", 4)  # Tall main flame tongue crest
    stamp_pad(c, 9, 9, 4, 4, "orange", 4)   # Left secondary tongue
    stamp_pad(c, 19, 10, 4, 4, "orange", 3) # Right secondary tongue

    # Bright golden-orange & vivid yellow inner flame tongues
    stamp_pad(c, 10, 13, 12, 7, "orange", 5)
    stamp_pad(c, 12, 8, 8, 8, "yellow", 4)
    stamp_pad(c, 14, 5, 3, 5, "yellow", 5)
    stamp_pad(c, 10, 11, 3, 4, "yellow", 4)
    stamp_pad(c, 12, 13, 8, 6, "yellow", 5)

    # Dazzling white-gold sacred heart core + two 2x2 rising golden sparks
    stamp_pad(c, 13, 15, 6, 4, "white", 6)
    c.R(8, 5, 2, 2, "yellow", 5)
    c.R(21, 6, 2, 2, "orange", 5)

    cleanup_and_selout(c)
    grounded_shadow(c, 5, 44, 22, h=2)
    return c


# ── 7. si-w05-fungi-aether-lumen (32x32, 2x2) ─────────────────────────────────


def _paint_lumen_mushroom(
    c: MaterialCanvas,
    cx: int,
    cap_y: int,
    rx: int,
    ry: int,
    stalk_end_y: int,
    *,
    stalk_dx: int = 0,
    dom_mat: str = "teal",
    sub_mat: str = "blue",
    seed: int = 1,
) -> None:
    """Paint one 3/4 bioluminescent translucent sky mushroom (domed top + glowing gill underside + curved stalk)."""
    # 1. Curved cream-and-cyan bioluminescent stalk
    stalk_top_y = cap_y + ry
    sw = 4 if rx >= 7 else 3
    for y in range(stalk_top_y, stalk_end_y + 1):
        u = (y - stalk_top_y) / max(1, stalk_end_y - stalk_top_y)
        sx = cx + int(round(stalk_dx * math.sin(u * math.pi))) - sw // 2
        for dx in range(sw):
            if dx == 0:
                c.P(sx + dx, y, "teal" if y < stalk_top_y + 3 else "cream", 5)
            elif dx < sw - 1:
                c.P(sx + dx, y, "coolwhite", 4 if u < 0.6 else 3)
            else:
                c.P(sx + dx, y, "blue", 2)

    # 2. Visible 2px 3/4 gill underside crescent beneath cap
    for dx in range(-rx + 1, rx):
        c.P(cx + dx, cap_y + ry, "blue", 2 if dx < 0 else 1)
        if abs(dx) < rx - 2:
            c.P(cx + dx, cap_y + ry + 1, "glass", 3 if dx % 2 == 0 else 2)

    # 3. Domed 3/4 translucent cyan-and-blue mushroom cap
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            nx = dx / max(1.0, float(rx))
            ny = dy / max(1.0, float(ry))
            d = nx * nx + ny * ny
            if d <= 1.04:
                lit = -0.55 * nx - 0.75 * ny
                use_sub = (h32((cx + dx) // 2, (cap_y + dy) // 2, seed) % 3 == 0) or (nx > 0.35)
                mat = sub_mat if use_sub else dom_mat
                if lit > 0.32:
                    t = 5
                elif lit > -0.10:
                    t = 4
                elif lit > -0.48:
                    t = 3
                else:
                    t = 2
                c.P(cx + dx, cap_y + dy, mat, t)

    # Glowing lumen spots (2-3px clusters on 3/4 cap dome)
    c.R(cx - rx // 2, cap_y - ry // 2, 3, 2, "white", 6)
    c.R(cx + 1, cap_y - ry + 2, 2, 2, "yellow", 5)
    if rx >= 6:
        c.R(cx + 2, cap_y, 3, 2, "teal", 5)
        c.R(cx - 2, cap_y + 1, 2, 2, "white", 5)


def build_fungi_aether_lumen(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32: 3/4 glowing cyan-and-blue translucent sky mushrooms."""
    c = MaterialCanvas(32, 32, ramps)

    # Mossy pale sky-stone & root hummock base (x=4..27, y=22..28)
    sculpt_marble_mass(c, 5, 22, 22, 3, 4, top_mat="coolwhite", front_mat="stone", shd_mat="pavement", tt=4, ft=2, seed=41)
    paint_golden_moss(c, 5, 21, 14, 4, gold=False, seed=43)
    paint_golden_moss(c, 17, 22, 10, 4, gold=True, seed=47)

    # Back-right medium azure mushroom (cap cx=21, cy=13, rx=6, ry=4, stalk to 25)
    _paint_lumen_mushroom(c, 21, 13, 6, 4, 25, stalk_dx=1, dom_mat="blue", sub_mat="teal", seed=11)

    # Dominant upper-left cyan-teal lumen mushroom (cap cx=12, cy=9, rx=8, ry=5, stalk to 25)
    _paint_lumen_mushroom(c, 12, 9, 8, 5, 25, stalk_dx=-1, dom_mat="teal", sub_mat="blue", seed=23)

    # Front-left young glowing mushroom (cap cx=8, cy=19, rx=4, ry=3, stalk to 27)
    _paint_lumen_mushroom(c, 8, 19, 4, 3, 27, stalk_dx=0, dom_mat="teal", sub_mat="blue", seed=37)

    # Front-right tiny twin-cap bud (x=22..27, y=20..26)
    c.R(23, 23, 2, 4, "cream", 4)
    stamp_pad(c, 22, 20, 5, 3, "teal", 5)
    c.R(24, 21, 3, 2, "blue", 4)

    cleanup_and_selout(c)
    grounded_shadow(c, 5, 28, 22, h=2)
    return c


# ── 8. si-w05-craft-ambrosia-beehive (32x32, 2x2) ─────────────────────────────


def _paint_bee(c: MaterialCanvas, x: int, y: int, *, face_left: bool = False) -> None:
    """Paint a crisp 4x3 orbiting golden honeybee (bright yellow thorax/abdomen + dark stripe + white wings)."""
    # 2x2 coolwhite translucent wing pair above body
    wx = x + 1 if face_left else x + 1
    c.R(wx, y, 2, 1, "white", 6)
    c.P(wx + (1 if face_left else 0), y - 1, "coolwhite", 5)
    # 3x2 bright yellow bee body + 1x2 darkwood stripe
    if face_left:
        c.R(x, y + 1, 2, 2, "yellow", 5)
        c.R(x + 2, y + 1, 1, 2, "darkwood", 1)
        c.R(x + 3, y + 1, 1, 2, "orange", 4)
    else:
        c.R(x, y + 1, 1, 2, "orange", 4)
        c.R(x + 1, y + 1, 1, 2, "darkwood", 1)
        c.R(x + 2, y + 1, 2, 2, "yellow", 5)


def build_craft_ambrosia_beehive(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32: 3/4 golden-domed celestial beehive with orbiting golden honeybees."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Low 3/4 carved white-marble & cedar apiary stand (x=5..26, y=21..28)
    sculpt_marble_mass(c, 5, 21, 22, 4, 4, top_mat="white", front_mat="cream", shd_mat="stone", tt=5, ft=3, seed=51)
    # Little front wooden alighting board under hive entrance
    c.R(12, 23, 8, 2, "cedar", 5)
    c.HL(12, 25, 8, "wood", 2)
    paint_golden_moss(c, 5, 24, 5, 3, gold=False, seed=59)

    # 2. Tiered 3/4 golden-domed celestial skep beehive (5 thick coiled horizontal straw-and-gold rings, y=5..23)
    coils = [
        # (cy, rx, ry) from bottom coil up to top crown knob
        (20, 9, 3),
        (16, 9, 3),
        (12, 8, 3),
        (9, 6, 3),
        (6, 3, 2),
    ]
    for idx, (cy, rx, ry) in enumerate(coils):
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                nx = dx / max(1.0, float(rx))
                ny = dy / max(1.0, float(ry))
                if nx * nx + ny * ny <= 1.05:
                    px, py = 16 + dx, cy + dy
                    if dy == ry and idx > 0:
                        # Deep coil seam crease between tiers
                        c.P(px, py, "cha", 2 if nx < 0.3 else 1)
                    elif nx < -0.25 and dy <= 0:
                        c.P(px, py, "yellow", 5)
                    elif nx < 0.30 and dy <= 0:
                        c.P(px, py, "yellow" if (px + idx) % 3 != 0 else "orange", 4)
                    elif nx < 0.55:
                        c.P(px, py, "orange", 4 if dy < 0 else 3)
                    else:
                        c.P(px, py, "cha", 3 if dy < 0 else 2)

    # Rich ambrosia golden honey glaze dripping over top-left & front rim + woven straw texture knots
    stamp_pad(c, 11, 7, 5, 3, "yellow", 5)
    c.R(12, 11, 2, 2, "orange", 4)
    c.R(10, 15, 2, 2, "yellow", 4)
    c.R(14, 13, 2, 2, "yellow", 5)
    c.R(11, 10, 2, 3, "orange", 5)
    c.R(19, 11, 2, 4, "orange", 4)

    # Arched 3/4 dark hive doorway with golden rim molding (x=13..19, y=17..22)
    c.R(13, 17, 6, 5, "orange", 4)
    c.HL(14, 16, 4, "yellow", 5)
    c.R(14, 18, 4, 5, "darkwood", 1)
    c.R(15, 19, 3, 4, "darkwood", 0)

    # 3. Three orbiting bright yellow honeybees!
    _paint_bee(c, 2, 7, face_left=False)
    _paint_bee(c, 25, 8, face_left=True)
    _paint_bee(c, 26, 16, face_left=True)

    cleanup_and_selout(c)
    grounded_shadow(c, 6, 28, 20, h=2)
    return c


BUILDERS = {
    "si-w05-rock-aether-marble-crag": build_rock_aether_marble_crag,
    "si-w05-log-golden-moss-column": build_log_golden_moss_column,
    "si-w05-stump-sundial-root": build_stump_sundial_root,
    "si-w05-water-celestial-basin": build_water_celestial_basin,
    "si-w05-water-aether-fountain": build_water_aether_fountain,
    "si-w05-craft-sacred-flame-brazier": build_craft_sacred_flame_brazier,
    "si-w05-fungi-aether-lumen": build_fungi_aether_lumen,
    "si-w05-craft-ambrosia-beehive": build_craft_ambrosia_beehive,
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for item_id, fn in BUILDERS.items():
        canvas = fn(ramps)
        out_path = OUT_DIR / f"{item_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
