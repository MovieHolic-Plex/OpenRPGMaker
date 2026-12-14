#!/usr/bin/env python3
"""ph05_b01 generator: 8 palette-locked 3/4 Jurassic forest base sprites (PH05).

Items:
  1. ph-w05-elder-geyser-sequoia    (80x80, 5x5) - Hook: cascading blue/teal waterfall (>=8px run)
  2. ph-w05-elder-amber-nest-tree   (80x80, 5x5) - Golden amber resin + dino egg nest in fork
  3. ph-w05-grove-jurassic-treeferns(80x64, 5x4) - Stand of 4 scaly-trunked Jurassic tree ferns
  4. ph-w05-arch-dino-rib-vines     (80x64, 5x4) - Hook: open 2-tile center walkway (x=24..55, y>=28)
  5. ph-w05-tree-giant-treefern     (64x64, 4x4) - Fibrous brown trunk + arching emerald frond rosette
  6. ph-w05-tree-king-cycad         (48x64, 3x4) - Pineapple-textured trunk + stiff fronds + golden cone
  7. ph-w05-tree-araucaria-monkey   (64x80, 4x5) - Whorl-tiered spiky Jurassic monkey-puzzle conifer
  8. ph-w05-tree-primeval-ginkgo    (48x64, 3x4) - Golden-green primeval ginkgo with fissured dark bark
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/prehistoric.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


# ── Shared Sculpting Primitives (Derek Yu v3.1 + OPRN v5) ────────────────────


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chunky leaf, moss, scale, or foam cluster (never 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def draw_tuft(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    w: int,
    h: int,
    mat: str,
    top_t: int,
    bot_t: int | None = None,
    *,
    crest_dx: int = 0,
) -> None:
    """Paint one chunky 3-5px stepped leaf/moss tuft (lit top crest + shaded belly)."""
    bt = max(0, top_t - 1) if bot_t is None else bot_t
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        trim_l = 1 if (dy in (0, h - 1) and w >= 4) else 0
        trim_r = 1 if (dy in (0, h - 1) and w >= 4) else 0
        if dy == 0 and crest_dx < 0 and w >= 5:
            trim_r = 2
        elif dy == 0 and crest_dx > 0 and w >= 5:
            trim_l = 2
        tone = top_t if dy < max(1, (h + 1) // 2) else bt
        for dx in range(trim_l, max(trim_l + 2, w - trim_r)):
            c.P(x0 + dx, y0 + dy, mat, tone)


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
    """Sculpt a curved 3-7px 3D root, bough, or fossil rib with 45-deg top-left lighting."""
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2), 1)
        for k in range(steps + 1):
            u = k / steps
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            w = max(2, int(round(w0 + (w1 - w0) * u)))
            half = w // 2
            for o in range(-half, -half + w):
                px = int(round(cx)) + (0 if horiz else o)
                py = int(round(cy)) + (o if horiz else 0)
                frac = (o + half) / max(1, w - 1)
                if frac <= 0.30:
                    c.P(px, py, mat_lit, lit_t)
                elif frac <= 0.66:
                    c.P(px, py, mat_mid, mid_t)
                else:
                    c.P(px, py, mat_shd, shd_t)


def sculpt_tuft_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    main_mat: str = "foliage",
    sec_mat: str = "green",
    accent_mat: str | None = None,
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    seed: int = 1,
) -> None:
    """Sculpt one distinct 3D Keyaki leaf-tuft lobe with serrated 2-5px tufts & top-left light."""
    mask: set[tuple[int, int]] = set()
    for row in range(-ry + 1, ry):
        ny = row / max(1.0, float(ry))
        span = int(round(rx * math.sqrt(max(0.0, 1.0 - ny * ny * 0.90))))
        if span < 2:
            continue
        band = (row + ry) // 2
        jl = (h32(band, 1, seed) % 3) - 1
        jr = (h32(band, 2, seed) % 3) - 1
        for x in range(cx - span + jl, cx + span + jr + 1):
            mask.add((x, cy + row))

    n_tabs = max(7, (rx + ry) // 2 + 1)
    for k in range(n_tabs):
        ang = (k / n_tabs) * math.tau + (h32(k, 3, seed) % 5 - 2) * 0.07
        tx = int(round(cx + math.cos(ang) * (rx - 0.5)))
        ty = int(round(cy + math.sin(ang) * (ry - 0.5)))
        tw, th = 3 + (h32(k, 4, seed) % 3), 2 + (h32(k, 5, seed) % 2)
        for dy in range(th):
            for dx in range(tw):
                if tw >= 4 and th >= 3 and dy in (0, th - 1) and dx in (0, tw - 1):
                    continue
                mask.add((tx - tw // 2 + dx, ty - th // 2 + dy))

    cast_mats = ("foliage", "green", "moss", "midori", "lawn", "yellow", "orange")
    for (x, y) in mask:
        for ox, oy in ((0, 1), (0, 2), (1, 1), (2, 1), (-1, 1)):
            qx, qy = x + ox, y + oy
            if (qx, qy) not in mask and c.on(qx, qy):
                g = c.get(qx, qy)
                if g and g[0] in cast_mats:
                    c.P(qx, qy, g[0], min(g[1], max(0, shd_t - 1)))

    n_main, n_sec = c.ramp_len(main_mat), c.ramp_len(sec_mat)
    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry))
        bx, by = x // 3, y // 2
        cj = ((h32(bx, by, seed + 17) % 3) - 1) * 0.14
        lit = -0.52 * nx - 0.80 * ny + cj
        use_sec = h32(bx, by, seed + 31) % 3 == 0
        mat = sec_mat if use_sec else main_mat
        rmax = (n_sec if use_sec else n_main) - 1
        if ny > 0.52 or lit < -0.45:
            t = min(rmax, shd_t)
        elif lit < -0.08:
            t = min(rmax, max(shd_t, mid_t - 1))
        elif lit < 0.34:
            t = min(rmax, mid_t)
        else:
            t = min(rmax, max(mid_t, top_t - 1))
        c.P(x, y, mat, max(0, t))

    fan_offsets = [
        (-rx // 2, -ry // 2, 4, 2, top_t, accent_mat or main_mat),
        (-2, -ry + 2, 4, 2, top_t, accent_mat or main_mat),
        (2, -ry // 2 + 1, 4, 2, max(mid_t, top_t - 1), main_mat),
        (-rx // 2 + 1, 0, 4, 3, mid_t + (1 if top_t >= 5 else 0), main_mat),
        (1, 1, 4, 2, mid_t, sec_mat),
    ]
    for ox, oy, fw, fh, ft, fmat in fan_offsets:
        rmax = c.ramp_len(fmat) - 1
        tone = max(1, min(rmax, ft))
        fx, fy = cx + ox, cy + oy
        for dy in range(fh):
            for dx in range(fw):
                if (dx in (0, fw - 1) and dy == fh - 1) or (fx + dx, fy + dy) not in mask:
                    continue
                c.P(fx + dx, fy + dy, fmat, tone)
        for dx in range(1, fw - 1):
            if (fx + dx, fy + fh) in mask:
                c.P(fx + dx, fy + fh, sec_mat, max(0, min(n_sec - 1, shd_t)))


def draw_curved_vine(
    c: MaterialCanvas,
    pts: list[tuple[int, int]],
    *,
    width: int = 2,
    mat_l: str = "moss",
    mat_r: str = "foliage",
    lit_t: int = 4,
    shd_t: int = 1,
    tuft_at: tuple[int, int] | None = None,
) -> None:
    """Paint an organically swaying 2-3px moss vine or jungle liana."""
    for idx in range(len(pts) - 1):
        x0, y0 = pts[idx]
        x1, y1 = pts[idx + 1]
        steps = max(1, abs(y1 - y0), abs(x1 - x0))
        for s in range(steps + 1):
            x = int(round(x0 + (x1 - x0) * s / steps))
            y = int(round(y0 + (y1 - y0) * s / steps))
            w = 2 if (width == 3 and idx == len(pts) - 2 and s > steps - 3) else width
            c.P(x, y, mat_l, lit_t if idx == 0 else max(2, lit_t - 1))
            if w == 3:
                c.P(x + 1, y, mat_l, max(2, lit_t - 1))
            c.P(x + w - 1, y, mat_r, shd_t)
    if tuft_at is not None:
        stamp_pad(c, tuft_at[0] - 1, tuft_at[1], 4, 3, mat_l, lit_t)
        c.HL(tuft_at[0], tuft_at[1] + 2, 3, mat_r, shd_t)


def draw_pinnate_frond(
    c: MaterialCanvas,
    pts: list[tuple[float, float]],
    *,
    pinna_len: int = 5,
    main_mat: str = "foliage",
    sec_mat: str = "green",
    rib_mat: str = "green",
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    stiff: bool = False,
    seed: int = 7,
) -> None:
    """Sculpt a 3/4 Jurassic tree-fern or cycad pinnate frond with stepped 2-5px leaflet clusters."""
    sampled: list[tuple[float, float, float, float]] = []
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        dx, dy = x1 - x0, y1 - y0
        ln = max(1.0, math.hypot(dx, dy))
        n = max(1, int(round(ln)))
        for k in range(n + (1 if i == len(pts) - 2 else 0)):
            u = k / n
            sampled.append((x0 + dx * u, y0 + dy * u, dx / ln, dy / ln))

    total = max(1, len(sampled) - 1)
    # 1. Paint stepped 2-5px lateral pinnae clusters every 3px along rachis
    step_stride = 2 if stiff else 3
    for idx in range(1, len(sampled), step_stride):
        px, py, tx, ty = sampled[idx]
        u = idx / total
        taper = math.sin(min(1.0, u * 1.12) * math.pi * 0.88)
        plen = max(2, int(round(pinna_len * (0.45 + 0.65 * taper))))
        nx, ny = -ty, tx
        for side in (-1, 1):
            ang_push = 0.55 if stiff else 0.35
            vx = nx * side + tx * ang_push
            vy = ny * side + ty * (0.25 if stiff else 0.42)
            vlen = max(0.01, math.hypot(vx, vy))
            vx, vy = vx / vlen, vy / vlen
            # 45-deg top-left lighting per leaflet
            sun = -0.58 * vx - 0.78 * vy - 0.25 * u
            mat = main_mat if (side > 0 or h32(idx, side + 3, seed) % 3 != 0) else sec_mat
            rmax = c.ramp_len(mat) - 1
            if sun > 0.18:
                lt = min(rmax, top_t)
            elif sun > -0.18:
                lt = min(rmax, mid_t + 1 if top_t >= 5 else mid_t)
            elif sun > -0.48:
                lt = min(rmax, mid_t)
            else:
                lt = min(rmax, shd_t)
            for s in range(1, plen + 1):
                lx = int(round(px + vx * s))
                ly = int(round(py + vy * s))
                bw = 2 if (stiff or s >= plen) else 3
                bh = 2
                for oy in range(bh):
                    for ox in range(bw):
                        tone = max(0, lt - (1 if (oy == bh - 1 and ox == bw - 1) else 0))
                        c.P(lx + ox - bw // 2, ly + oy, mat, tone)

    # 2. Paint crisp 2px central rachis spine over pinnae bases so frond structure reads clearly
    rmax_rib = c.ramp_len(rib_mat) - 1
    rmax_shd = c.ramp_len(main_mat) - 1
    for idx, (px, py, tx, ty) in enumerate(sampled):
        u = idx / total
        ix, iy = int(round(px)), int(round(py))
        rt = min(rmax_rib, max(2, top_t - (1 if u > 0.62 else 0)))
        c.P(ix, iy, rib_mat, rt)
        if u < 0.82:
            c.P(ix, iy + 1, main_mat, min(rmax_shd, max(1, mid_t - 1)))


def draw_fiddlehead(c: MaterialCanvas, cx: int, cy: int, lean: int = -1) -> None:
    """Paint a coiled golden-green Jurassic fern fiddlehead crozier (chunky 4x4 spiral + 2px stem)."""
    c.R(cx, cy + 2, 2, 4, "green", 3)
    c.VL(cx, cy + 2, 4, "green", 4)
    bx = cx + lean
    stamp_pad(c, bx - 1, cy - 2, 4, 4, "green", 4)
    c.R(bx, cy - 2, 2, 2, "yellow", 4)
    c.P(bx + 1, cy - 1, "orange", 4)
    c.P(bx + 1, cy + 1, "foliage", 2)


def draw_scaly_fern_trunk(
    c: MaterialCanvas,
    pts: list[tuple[float, float, int]],
    *,
    seed: int = 1,
) -> None:
    """Sculpt a fibrous diamond-scaled Jurassic tree-fern trunk with 45-deg top-left lighting."""
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        dy_tot = max(1, abs(int(round(y1 - y0))))
        for s in range(dy_tot + 1):
            u = s / dy_tot
            cx = x0 + (x1 - x0) * u
            y = int(round(y0 + (y1 - y0) * u))
            w = max(4, int(round(w0 + (w1 - w0) * u)))
            xl = int(round(cx - w / 2))
            row_band = y // 3
            stag = (row_band % 2) * 2
            for dx in range(w):
                x = xl + dx
                fx = dx / max(1, w - 1)
                cell = (dx + stag) % 4
                is_notch = (y % 3 == 2) and (cell in (1, 2))
                if fx < 0.24:
                    mat, t = ("cha", 5) if not is_notch else ("wood", 3)
                elif fx < 0.56:
                    mat, t = ("cha", 4) if cell == 0 else (("wood", 2) if is_notch else ("wood", 4))
                elif fx < 0.82:
                    mat, t = ("wood", 2) if not is_notch else ("darkwood", 1)
                else:
                    mat, t = ("darkwood", 1 if fx < 0.93 else 0)
                if h32(x // 2, row_band, seed) % 7 == 0 and 0.2 < fx < 0.7:
                    mat, t = "moss", 3 if fx < 0.45 else 2
                c.P(x, y, mat, t)


def draw_volcanic_rock(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    mossy: bool = True,
    seed: int = 5,
) -> None:
    """Sculpt a 3/4 faceted dark basalt boulder with lit top plane, bevel, and shaded front."""
    top_h = max(3, int(round(h * 0.44)))
    for dy in range(h):
        trim = 2 if dy in (0, h - 1) and w >= 8 else (1 if dy in (0, 1, h - 1) else 0)
        for dx in range(trim, w - trim):
            px, py = x + dx, y + dy
            fx = dx / max(1, w - 1)
            cl = ((h32(px // 3, py // 2, seed) % 3) - 1)
            if dy < top_h - 1:
                t = 4 + (1 if fx < 0.38 else 0) + (0 if cl >= 0 else -1)
                c.P(px, py, "kuro", max(2, min(6, t)))
            elif dy == top_h - 1:
                c.P(px, py, "stone" if fx < 0.55 else "kuro", 4 if fx < 0.55 else 3)
            elif dy == top_h:
                c.P(px, py, "asphalt", 1)
            else:
                t = 3 if fx < 0.30 else (2 if fx < 0.68 else 1)
                if cl < 0 and fx > 0.4:
                    t = max(0, t - 1)
                c.P(px, py, "kuro" if fx < 0.75 else "asphalt", t)
    if mossy and w >= 7:
        stamp_pad(c, x + 1, y, max(3, w // 2 - 1), 3, "moss", 4)
        c.HL(x + 2, y + 2, max(2, w // 2 - 2), "foliage", 2)


def cleanup_confetti_and_selout(
    c: MaterialCanvas,
    *,
    protect_mats: set[str] | None = None,
) -> None:
    """Remove isolated 1px single-tone confetti, then apply Derek Yu v3.1 selective outline."""
    prot = {"ink"} | (protect_mats or set())
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] in prot:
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
    foliage_mats = {"foliage", "green", "moss", "midori", "lawn", "yellow"}
    water_mats = {"blue", "teal", "coolwhite", "white"}
    for y in range(c.h):
        for x in range(c.w):
            cell = snap[y][x]
            if cell is None or cell[0] == "ink" or cell[0] in water_mats:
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
                    c.P(x, y, mat, min(tone, 0 if (dn_e and rt_e) else 1))
                elif up_e or lf_e:
                    floor_t = 3 if (x < c.w * 0.65 and y < c.h * 0.46) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            else:
                if dn_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 6 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif lf_e and not up_e:
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, 2)))


# ── Sprite Builders (ph05_b01: 8 items) ──────────────────────────────────────


def build_elder_geyser_sequoia(ramps: PaletteRamps) -> MaterialCanvas:
    """ph-w05-elder-geyser-sequoia (80x80): Colossal redwood bridging steaming hot-spring waterfall."""
    c = MaterialCanvas(80, 80, ramps)

    # 1. Rear shaded primeval sequoia bough pockets
    sculpt_tuft_lobe(c, 19, 32, 13, 7, main_mat="green", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=101)
    sculpt_tuft_lobe(c, 61, 33, 13, 7, main_mat="green", sec_mat="foliage", top_t=3, mid_t=1, shd_t=0, seed=102)

    # 2. Volcanic basalt cliff ledges & travertine mineral terraces flanking hot-spring gorge
    draw_volcanic_rock(c, 5, 50, 24, 24, mossy=True, seed=11)
    draw_volcanic_rock(c, 51, 51, 24, 24, mossy=True, seed=12)
    # Recessed dark basalt gorge wall behind waterfall (x=26..54, y=46..72)
    c.F(26, 46, 28, 26, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "kuro", 1 if lx > 14 else 2, s=19, scale=3))
    # Warm travertine mineral rims at upper basin (y=45..52)
    stamp_pad(c, 27, 45, 7, 4, "cream", 4)
    stamp_pad(c, 46, 46, 7, 4, "kinari", 3)

    # 3. HOOK: Steaming turquoise/blue hot-spring upper pool + >=20px vertical waterfall + plunge pool!
    # Upper hot-spring pool (x=31..49, y=45..51)
    c.R(31, 45, 18, 6, "teal", 3)
    c.R(33, 46, 14, 4, "blue", 4)
    c.HL(34, 46, 8, "teal", 5)
    c.HL(33, 50, 14, "coolwhite", 5)  # sunlit waterfall crest lip

    # Vertical cascading waterfall (x=32..47, y=51..72 -> 22px continuous vertical blue/teal water run!)
    for wy in range(51, 73):
        for wx in range(32, 48):
            col = wx - 32
            band = (wy + col * 2) % 7
            if col in (0, 15):
                c.P(wx, wy, "blue", 1 if col == 15 else 2)
            elif col in (3, 4, 10, 11):
                c.P(wx, wy, "teal", 5 if band < 3 else 4)
            elif col in (6, 7):
                c.P(wx, wy, "coolwhite" if band < 2 else "teal", 5 if band < 2 else 4)
            else:
                c.P(wx, wy, "blue", 4 if band < 4 else 3)

    # Lower hot-spring plunge pool (x=24..56, y=70..77) with foam & travertine pebbles
    for py in range(70, 78):
        trim = 3 if py in (70, 77) else 1
        for px in range(24 + trim, 56 - trim):
            d_mid = abs(px - 40)
            if py in (70, 71) and d_mid < 9:
                c.P(px, py, "coolwhite" if (px + py) % 3 != 0 else "teal", 5)
            elif py == 77 or px >= 52:
                c.P(px, py, "blue", 1)
            elif d_mid < 11 and py < 75:
                c.P(px, py, "teal" if (px // 2 + py) % 2 == 0 else "blue", 4)
            else:
                c.P(px, py, "blue", 3 if py < 75 else 2)
    # Rising hot-spring steam wisps (chunky 2-3px pale mineral mist pads)
    stamp_pad(c, 28, 66, 4, 3, "coolwhite", 4)
    stamp_pad(c, 48, 65, 4, 3, "teal", 5)
    stamp_pad(c, 37, 68, 6, 3, "white", 5)

    # 4. Colossal Primeval Redwood Trunk & Dual Straddling Root-Buttress Pillars Bridging Waterfall
    # Upper central trunk body (x=25..55, y=28..47)
    for y in range(28, 47):
        xl, xr = 25 - max(0, (y - 36) // 2), 54 + max(0, (y - 36) // 2)
        w = xr - xl + 1
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            flute = ((x - 24) // 4) % 3
            if fx < 0.22:
                c.P(x, y, "floorwood" if flute != 1 else "aka", 4 if fx < 0.12 else 3)
            elif fx < 0.52:
                c.P(x, y, "cha" if flute == 0 else "floorwood", 4 if flute == 0 else 2)
            elif fx < 0.78:
                c.P(x, y, "wood", 3 if flute == 2 else 2)
            else:
                c.P(x, y, "darkwood", 1 if fx < 0.90 else 0)

    # Natural living redwood arch soffit over the upper waterfall pool (y=43..50)
    thick_limb(c, [(21, 50, 7), (28, 43, 7), (40, 41, 6), (52, 43, 7), (59, 51, 7)], "floorwood", "cha", "darkwood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    c.HL(32, 45, 16, "darkwood", 0)  # deep arch underside shadow directly above steaming pool

    # Massive Left & Right Straddling Redwood Root Pillars gripping basalt banks
    thick_limb(c, [(25, 44, 9), (20, 56, 9), (16, 67, 8), (13, 75, 7)], "floorwood", "cha", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(21, 54, 6), (13, 64, 5), (8, 73, 5)], "aka", "floorwood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(24, 55, 5), (25, 66, 5), (24, 74, 5)], "cha", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)

    thick_limb(c, [(54, 44, 9), (59, 56, 9), (63, 67, 8), (66, 75, 7)], "cha", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0)
    thick_limb(c, [(58, 55, 6), (66, 65, 5), (71, 73, 5)], "cha", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    thick_limb(c, [(55, 55, 5), (54, 66, 5), (55, 74, 5)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=1, shd_t=0)

    # Lush hot-spring moss & Jurassic root-pocket ferns thriving in the warm mist
    stamp_pad(c, 15, 50, 6, 4, "moss", 4)
    stamp_pad(c, 16, 49, 4, 2, "moss", 5)
    stamp_pad(c, 58, 52, 6, 4, "moss", 3)
    draw_pinnate_frond(c, [(21, 71), (15, 66), (9, 66)], pinna_len=3, top_t=5, mid_t=3, shd_t=1, seed=14)
    draw_pinnate_frond(c, [(58, 71), (64, 66), (70, 67)], pinna_len=3, top_t=4, mid_t=3, shd_t=1, seed=15)

    # Heavy spreading upper redwood boughs + hanging moss lianas
    thick_limb(c, [(27, 34, 6), (17, 29, 5), (9, 27, 4)], "floorwood", "cha", "wood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(53, 34, 6), (63, 30, 5), (71, 28, 4)], "cha", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0, horiz=True)
    draw_curved_vine(c, [(10, 31), (11, 41), (10, 49)], width=2, mat_l="moss", mat_r="foliage", lit_t=5, tuft_at=(10, 40))
    draw_curved_vine(c, [(69, 32), (68, 41), (69, 49)], width=2, mat_l="moss", mat_r="green", lit_t=3, tuft_at=(68, 40))

    # 5. Multi-Tiered Colossal Sequoia Conifer Canopy (stepped 2-5px emerald/sage bough shelves)
    sculpt_tuft_lobe(c, 13, 27, 11, 7, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=111)
    sculpt_tuft_lobe(c, 67, 28, 11, 7, main_mat="green", sec_mat="foliage", top_t=4, mid_t=2, shd_t=0, seed=112)
    sculpt_tuft_lobe(c, 29, 30, 12, 7, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=113)
    sculpt_tuft_lobe(c, 50, 31, 12, 7, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=114)

    sculpt_tuft_lobe(c, 18, 19, 13, 7, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=115)
    sculpt_tuft_lobe(c, 61, 20, 13, 7, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=116)
    sculpt_tuft_lobe(c, 39, 21, 14, 7, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=117)

    sculpt_tuft_lobe(c, 26, 11, 12, 6, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=118)
    sculpt_tuft_lobe(c, 53, 12, 12, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=119)
    sculpt_tuft_lobe(c, 39, 7, 12, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=2, seed=120)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(6, 74, 20, h=2, mat="ink", t=0)
    c.foot_shadow(54, 75, 20, h=2, mat="ink", t=0)
    return c


def build_elder_amber_nest_tree(ramps: PaletteRamps) -> MaterialCanvas:
    """ph-w05-elder-amber-nest-tree (80x80): Ancient canopy tree oozing amber resin + dino egg nest."""
    c = MaterialCanvas(80, 80, ramps)

    # 1. Rear shaded jungle canopy & wide supporting limbs
    sculpt_tuft_lobe(c, 18, 33, 12, 7, main_mat="green", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=201)
    sculpt_tuft_lobe(c, 60, 31, 12, 7, main_mat="green", sec_mat="foliage", top_t=3, mid_t=1, shd_t=0, seed=202)

    # Back roots & basal Jurassic ferns
    thick_limb(c, [(29, 54, 5), (19, 63, 5), (10, 71, 4)], "cedar", "wood", "wood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(45, 55, 5), (56, 64, 5), (67, 72, 4)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    draw_pinnate_frond(c, [(17, 68), (11, 63), (5, 64)], pinna_len=3, top_t=5, mid_t=3, shd_t=1, seed=203)
    draw_pinnate_frond(c, [(58, 69), (65, 64), (72, 65)], pinna_len=3, top_t=4, mid_t=2, shd_t=1, seed=204)

    # 2. Massive Ancient Trunk + Heavy Lower-Right Nest Fork Limb
    thick_limb(c, [(29, 41, 7), (18, 34, 6), (9, 29, 5)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    # Heavy lower-right fork cradle limb (x=42..69, y=42..52)
    thick_limb(c, [(41, 51, 8), (52, 48, 7), (64, 45, 6), (71, 42, 4)], "cha", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(42, 40, 6), (52, 33, 5), (63, 29, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)

    for y in range(34, 75):
        tf = max(0.0, (y - 48) / 26.0)
        xl, xr = int(round(25 - 6 * tf)), int(round(45 + 6 * tf))
        w = xr - xl + 1
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            plate = (y // 5 + x // 3) % 3
            if fx < 0.24:
                c.P(x, y, "cedar" if plate == 0 else "cha", 5 if fx < 0.13 else 4)
            elif fx < 0.54:
                c.P(x, y, "wood" if plate != 1 else "cha", 4 if plate == 1 else 3)
            elif fx < 0.78:
                c.P(x, y, "wood", 2)
            else:
                c.P(x, y, "darkwood", 1 if fx < 0.90 else 0)

    # Front buttress roots
    c.R(23, 67, 8, 8, "darkwood", 0)
    c.R(39, 67, 8, 8, "darkwood", 0)
    thick_limb(c, [(28, 54, 6), (21, 65, 6), (15, 75, 5)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(35, 56, 6), (34, 67, 6), (33, 76, 6)], "cha", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(43, 55, 6), (49, 65, 6), (55, 75, 5)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0)

    # 3. Glowing Golden Amber Resin Oozing from Deep Bark Wounds + Pooling at Root Crotch
    c.R(30, 41, 6, 4, "darkwood", 0)  # deep resin fissure hollow
    # Thick amber cascade #1 (x=30..35, y=42..64) + golden root-crotch amber pool (x=24..32, y=64..70)
    for ay in range(42, 65):
        ax = 31 - (1 if ay > 54 else 0)
        aw = 4 if (ay % 6 in (2, 3, 4)) else 3
        c.P(ax, ay, "yellow", 5 if ay < 52 else 4)
        c.P(ax + 1, ay, "orange", 5 if (ay % 5 < 3) else 4)
        c.P(ax + 2, ay, "orange", 3)
        if aw == 4:
            c.P(ax + 3, ay, "floorwood", 3)
    # Hardened glowing amber resin mound in root pocket
    stamp_pad(c, 23, 65, 9, 5, "orange", 3)
    stamp_pad(c, 24, 65, 6, 4, "orange", 4)
    stamp_pad(c, 25, 65, 4, 2, "yellow", 5)
    # Secondary hanging amber tear droplets on right bark & under nest bough
    c.R(40, 46, 3, 7, "orange", 4)
    c.R(40, 47, 2, 3, "yellow", 5)
    c.R(52, 51, 3, 6, "orange", 4)
    c.R(52, 53, 2, 3, "yellow", 5)

    # 4. Dinosaur / Pterosaur Egg Nest in Lower-Right Fork (x=47..68, y=36..49)
    # 3/4 woven twig & straw nest bowl (back rim -> dark interior -> 3 spotted dino eggs -> front woven rim)
    stamp_pad(c, 48, 38, 19, 8, "straw", 3)
    c.R(50, 39, 15, 5, "darkwood", 1)  # recessed nest bowl shadow
    # 3 plump 3D spotted prehistoric eggs nestled in bowl
    egg_specs = [(51, 36, 5, 6), (56, 35, 5, 6), (61, 37, 4, 5)]
    for ex, ey, ew, eh in egg_specs:
        stamp_pad(c, ex, ey, ew, eh, "cream", 4)
        c.R(ex + 1, ey, max(2, ew - 2), 2, "cream", 6)
        c.VL(ex + ew - 1, ey + 1, eh - 2, "cream", 2)
        c.R(ex + 1, ey + 2, 2, 2, "teal", 3)  # prehistoric teal shell speckles
    # Front woven 3/4 nest rim & protruding twigs overlapping bottom of eggs
    for nx in range(47, 68):
        dy_rim = 0 if 51 <= nx <= 63 else -1
        ry = 43 + dy_rim
        weave = (nx // 2) % 3
        c.P(nx, ry, "straw", 5 if weave == 0 else 4)
        c.P(nx, ry + 1, "cha" if weave == 1 else "straw", 3)
        c.P(nx, ry + 2, "wood", 2 if nx < 60 else 1)
        if 49 <= nx <= 65:
            c.P(nx, ry + 3, "darkwood", 1)

    # Hanging jungle vines & root moss cushions
    stamp_pad(c, 16, 72, 6, 3, "moss", 4)
    stamp_pad(c, 39, 72, 6, 3, "foliage", 2)
    draw_curved_vine(c, [(8, 32), (9, 43), (8, 53)], width=2, mat_l="moss", mat_r="foliage", lit_t=5, tuft_at=(8, 42))
    draw_curved_vine(c, [(17, 36), (18, 45), (17, 52)], width=3, mat_l="foliage", mat_r="green", lit_t=4, tuft_at=(17, 44))

    # 5. Towering Primeval Rainforest Canopy (9 overlapping stepped lobes)
    sculpt_tuft_lobe(c, 12, 28, 11, 7, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=211)
    sculpt_tuft_lobe(c, 66, 27, 11, 6, main_mat="green", sec_mat="foliage", top_t=4, mid_t=2, shd_t=0, seed=212)
    sculpt_tuft_lobe(c, 36, 30, 14, 7, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=213)

    sculpt_tuft_lobe(c, 19, 19, 13, 7, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=214)
    sculpt_tuft_lobe(c, 58, 19, 13, 7, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=215)
    sculpt_tuft_lobe(c, 38, 20, 14, 7, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=216)

    sculpt_tuft_lobe(c, 26, 11, 12, 6, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=217)
    sculpt_tuft_lobe(c, 51, 11, 12, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=218)
    sculpt_tuft_lobe(c, 38, 7, 12, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=2, seed=219)

    cleanup_confetti_and_selout(c, protect_mats={"yellow", "orange"})
    c.foot_shadow(9, 72, 10, h=2, mat="ink", t=0)
    c.foot_shadow(62, 73, 9, h=2, mat="ink", t=0)
    c.foot_shadow(14, 76, 44, h=2, mat="ink", t=0)
    return c


def _paint_treefern_crown(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    scale: float = 1.0,
    *,
    lit_boost: int = 0,
    seed: int = 1,
) -> None:
    """Paint a radiating 3/4 tree-fern frond rosette (back fronds -> central fiddleheads -> front fronds)."""
    s = scale
    # Back arching fronds (slightly darker/cooler for 3/4 depth)
    back_fronds = [
        [(cx - 2, cy), (cx - int(9 * s), cy - int(9 * s)), (cx - int(17 * s), cy - int(8 * s))],
        [(cx + 2, cy), (cx + int(9 * s), cy - int(9 * s)), (cx + int(17 * s), cy - int(7 * s))],
        [(cx, cy - 1), (cx - int(3 * s), cy - int(11 * s)), (cx - int(7 * s), cy - int(14 * s))],
        [(cx + 1, cy - 1), (cx + int(4 * s), cy - int(11 * s)), (cx + int(8 * s), cy - int(13 * s))],
    ]
    for idx, pts in enumerate(back_fronds):
        draw_pinnate_frond(
            c,
            pts,
            pinna_len=max(2, int(round(3.5 * s))),
            main_mat="green",
            sec_mat="foliage",
            rib_mat="green",
            top_t=min(5, 4 + lit_boost),
            mid_t=2,
            shd_t=0,
            seed=seed + idx * 7,
        )

    # Golden-green coiled fiddlehead croziers rising from crown heart
    draw_fiddlehead(c, cx - 2, cy - 3, lean=-1)
    if s >= 0.85:
        draw_fiddlehead(c, cx + 2, cy - 2, lean=1)

    # Lateral & forward-arching 3/4 sunlit emerald fronds
    front_fronds = [
        [(cx - 2, cy + 1), (cx - int(12 * s), cy - int(3 * s)), (cx - int(22 * s), cy + int(4 * s))],
        [(cx + 2, cy + 1), (cx + int(12 * s), cy - int(2 * s)), (cx + int(22 * s), cy + int(5 * s))],
        [(cx - 1, cy + 2), (cx - int(9 * s), cy + int(4 * s)), (cx - int(16 * s), cy + int(12 * s))],
        [(cx + 1, cy + 2), (cx + int(9 * s), cy + int(4 * s)), (cx + int(16 * s), cy + int(13 * s))],
        [(cx, cy + 2), (cx - int(2 * s), cy + int(7 * s)), (cx - int(4 * s), cy + int(13 * s))],
    ]
    for idx, pts in enumerate(front_fronds):
        is_left = idx in (0, 2, 4)
        draw_pinnate_frond(
            c,
            pts,
            pinna_len=max(3, int(round(4.5 * s))),
            main_mat="foliage",
            sec_mat="lawn" if is_left else "green",
            rib_mat="green",
            top_t=min(6, (6 if is_left else 5) + lit_boost),
            mid_t=4 if is_left else 3,
            shd_t=1,
            seed=seed + 50 + idx * 11,
        )


def build_grove_jurassic_treeferns(ramps: PaletteRamps) -> MaterialCanvas:
    """ph-w05-grove-jurassic-treeferns (80x64): Dense 3/4 stand of 4 scaly-trunked Jurassic tree ferns."""
    c = MaterialCanvas(80, 64, ramps)

    # Mossy volcanic hummock & fallen frond litter connecting the 4 fern trunks
    draw_volcanic_rock(c, 28, 49, 18, 10, mossy=True, seed=301)
    stamp_pad(c, 12, 52, 54, 7, "moss", 2)
    stamp_pad(c, 16, 51, 22, 5, "moss", 3)
    stamp_pad(c, 42, 52, 20, 5, "foliage", 2)

    # Back-Left Fern #1 (medium-tall, cx=26, crown cy=20)
    draw_scaly_fern_trunk(c, [(26, 20, 5), (27, 36, 6), (28, 54, 8)], seed=311)
    _paint_treefern_crown(c, 26, 19, scale=0.78, lit_boost=0, seed=312)

    # Back-Right Elder Fern #2 (tallest dominant spire, cx=50, crown cy=15)
    draw_scaly_fern_trunk(c, [(50, 15, 6), (49, 34, 7), (48, 55, 9)], seed=321)
    _paint_treefern_crown(c, 50, 14, scale=0.92, lit_boost=0, seed=322)

    # Front-Left Stout Fern #3 (cx=17, crown cy=32, grounded y=59)
    draw_scaly_fern_trunk(c, [(17, 31, 6), (18, 45, 7), (18, 59, 9)], seed=331)
    stamp_pad(c, 13, 55, 11, 5, "darkwood", 1)
    stamp_pad(c, 14, 54, 6, 3, "moss", 4)
    _paint_treefern_crown(c, 17, 30, scale=0.72, lit_boost=0, seed=332)

    # Front-Right Fern #4 (cx=61, crown cy=29, grounded y=59)
    draw_scaly_fern_trunk(c, [(61, 28, 6), (60, 44, 7), (59, 59, 9)], seed=341)
    stamp_pad(c, 54, 55, 11, 5, "darkwood", 0)
    stamp_pad(c, 55, 54, 6, 3, "moss", 3)
    _paint_treefern_crown(c, 61, 27, scale=0.76, lit_boost=-1, seed=342)

    # Foreground young fern shoots & amber spore mushrooms between trunks
    draw_pinnate_frond(c, [(37, 58), (33, 51), (28, 49)], pinna_len=3, top_t=5, mid_t=3, shd_t=1, seed=351)
    draw_pinnate_frond(c, [(39, 58), (44, 51), (49, 50)], pinna_len=3, top_t=5, mid_t=3, shd_t=1, seed=352)
    draw_fiddlehead(c, 38, 53, lean=-1)
    stamp_pad(c, 43, 56, 4, 3, "orange", 4)
    c.HL(44, 56, 2, "yellow", 5)

    cleanup_confetti_and_selout(c, protect_mats={"yellow", "orange"})
    c.foot_shadow(11, 59, 57, h=2, mat="ink", t=0)
    return c


def build_arch_dino_rib_vines(ramps: PaletteRamps) -> MaterialCanvas:
    """ph-w05-arch-dino-rib-vines (80x64): Walkable megafauna rib archway (x=24..55, y>=28 strictly open!)."""
    c = MaterialCanvas(80, 64, ramps)

    # 1. Left & Right Volcanic Rock + Gnarled Root Pedestals (strictly outside x=24..55!)
    draw_volcanic_rock(c, 4, 43, 19, 17, mossy=True, seed=401)
    draw_volcanic_rock(c, 57, 43, 19, 17, mossy=True, seed=402)

    # 2. Rear Pair of Colossal Curved Megafauna Ribs (slightly recessed & shaded bone)
    thick_limb(
        c,
        [(13, 47, 5), (10, 32, 5), (15, 18, 5), (26, 10, 5), (39, 8, 5)],
        "cream",
        "straw",
        "soil",
        lit_t=4,
        mid_t=3,
        shd_t=2,
    )
    thick_limb(
        c,
        [(67, 47, 5), (70, 32, 5), (65, 18, 5), (54, 10, 5), (41, 8, 5)],
        "cream",
        "straw",
        "soil",
        lit_t=3,
        mid_t=2,
        shd_t=1,
    )

    # 3. Foreground Primary Colossal Sauropod/Megafauna Ribs (sunlit bleached ivory + marrow groove)
    thick_limb(
        c,
        [(17, 55, 7), (14, 41, 7), (15, 27, 7), (22, 16, 6), (34, 12, 6)],
        "cream",
        "cream",
        "straw",
        lit_t=6,
        mid_t=4,
        shd_t=2,
    )
    thick_limb(
        c,
        [(63, 55, 7), (66, 41, 7), (65, 27, 7), (58, 16, 6), (46, 12, 6)],
        "cream",
        "kinari",
        "straw",
        lit_t=5,
        mid_t=3,
        shd_t=1,
    )
    # Bone suture lines & weathered marrow hollows along lower ribs
    c.VL(16, 33, 14, "straw", 2)
    c.VL(65, 33, 14, "soil", 2)

    # 4. Massive Fossilized Dorsal Vertebra Keystone at Apex (x=32..48, y=4..22 — all y <= 23!)
    stamp_pad(c, 33, 9, 14, 11, "cream", 4)
    stamp_pad(c, 34, 9, 11, 5, "cream", 6)
    # Tall neural spine crest & transverse bone processes
    stamp_pad(c, 37, 3, 6, 8, "cream", 5)
    c.VL(37, 4, 6, "cream", 6)
    c.VL(42, 4, 7, "straw", 2)
    stamp_pad(c, 29, 12, 6, 5, "cream", 5)
    stamp_pad(c, 45, 12, 6, 5, "kinari", 3)
    # Dark fossilized neural canal hollow in center of vertebra (gives instant 3/4 bone read!)
    c.R(38, 14, 4, 4, "soil", 1)
    c.HL(38, 18, 4, "cream", 5)
    c.HL(34, 20, 12, "straw", 1)

    # 5. Living Gnarled Roots & Emerald Jungle Vines Binding the Fossil Ribs
    thick_limb(c, [(8, 58, 4), (13, 48, 4), (16, 37, 3), (18, 25, 3)], "cha", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(71, 58, 4), (66, 48, 4), (64, 37, 3), (62, 25, 3)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # Lush emerald vine canopy pads & tropical prehistoric blooms wrapping upper arch (strictly y <= 26 in center!)
    sculpt_tuft_lobe(c, 23, 13, 7, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=411)
    sculpt_tuft_lobe(c, 56, 14, 7, 5, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=412)
    stamp_pad(c, 32, 19, 6, 4, "foliage", 4)
    stamp_pad(c, 43, 19, 6, 4, "green", 3)
    # Short hanging vine tufts at arch crown staying strictly at y <= 26!
    draw_curved_vine(c, [(28, 18), (28, 25)], width=2, mat_l="moss", mat_r="foliage", lit_t=5)
    draw_curved_vine(c, [(50, 18), (50, 25)], width=2, mat_l="foliage", mat_r="green", lit_t=4)
    # Side hanging lianas (x <= 22 and x >= 57)
    draw_curved_vine(c, [(19, 23), (20, 34), (19, 44)], width=2, mat_l="moss", mat_r="foliage", lit_t=5, tuft_at=(19, 34))
    draw_curved_vine(c, [(59, 23), (58, 34), (59, 44)], width=2, mat_l="moss", mat_r="green", lit_t=4, tuft_at=(58, 34))

    # Vivid prehistoric amber-crimson vine blossoms & basal fern fronds on outer pillars
    stamp_pad(c, 21, 11, 4, 3, "red", 4)
    c.P(22, 12, "yellow", 5)
    stamp_pad(c, 55, 12, 4, 3, "orange", 4)
    c.P(56, 13, "yellow", 5)

    draw_pinnate_frond(c, [(15, 57), (9, 50), (3, 49)], pinna_len=3, top_t=5, mid_t=3, shd_t=1, seed=421)
    draw_pinnate_frond(c, [(19, 58), (21, 51), (22, 46)], pinna_len=2, top_t=5, mid_t=3, shd_t=1, seed=422)
    draw_pinnate_frond(c, [(64, 57), (70, 50), (76, 49)], pinna_len=3, top_t=4, mid_t=3, shd_t=1, seed=423)
    draw_pinnate_frond(c, [(60, 58), (58, 51), (57, 46)], pinna_len=2, top_t=4, mid_t=2, shd_t=1, seed=424)

    cleanup_confetti_and_selout(c, protect_mats={"yellow"})

    # Grounded foot shadows ONLY under left & right pillars (never entering x=24..55!)
    c.foot_shadow(4, 59, 19, h=2, mat="ink", t=0)
    c.foot_shadow(57, 59, 19, h=2, mat="ink", t=0)

    # HOOK ENFORCEMENT: Open 2-tile center walkway (x=24..55, y>=28) 100% clear!
    for wy in range(28, 64):
        for wx in range(24, 56):
            c.P(wx, wy, None)
    return c


def build_tree_giant_treefern(ramps: PaletteRamps) -> MaterialCanvas:
    """ph-w05-tree-giant-treefern (64x64): Iconic 3/4 Jurassic tree fern + wide emerald frond rosette."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Mossy volcanic stones & flared fibrous root skirt at base (occupies all 4 bottom cells cleanly!)
    draw_volcanic_rock(c, 11, 51, 13, 8, mossy=True, seed=501)
    draw_volcanic_rock(c, 41, 52, 12, 7, mossy=True, seed=502)

    # Fibrous brown diamond-scale trunk (y=23..58) flaring into dark root-fiber skirt
    draw_scaly_fern_trunk(c, [(32, 22, 7), (31, 38, 8), (32, 51, 10), (32, 59, 14)], seed=503)
    # Dried ochre-brown lower frond stubs under crown & fibrous root ridges
    stamp_pad(c, 26, 26, 5, 4, "cha", 3)
    stamp_pad(c, 33, 27, 5, 4, "wood", 2)
    thick_limb(c, [(28, 50, 4), (24, 56, 4), (20, 59, 3)], "cha", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(35, 50, 4), (39, 56, 4), (43, 59, 3)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    stamp_pad(c, 25, 54, 6, 4, "moss", 4)
    stamp_pad(c, 33, 55, 6, 4, "moss", 3)

    # Young basal fern fronds flanking the root mound
    draw_pinnate_frond(c, [(23, 57), (16, 51), (9, 52)], pinna_len=3, top_t=5, mid_t=3, shd_t=1, seed=505)
    draw_pinnate_frond(c, [(41, 57), (48, 52), (54, 53)], pinna_len=3, top_t=4, mid_t=3, shd_t=1, seed=506)

    # 2. Magnificent Wide Arching 10-Frond 3/4 Emerald Rosette (x=4..59, y=4..42)
    # Rear upward-arching fronds (occupying all 4 top cells ry=0!)
    rear_fronds = [
        [(30, 21), (20, 11), (10, 8)],
        [(34, 21), (44, 11), (54, 9)],
        [(31, 20), (26, 10), (21, 5)],
        [(33, 20), (38, 10), (43, 6)],
    ]
    for idx, pts in enumerate(rear_fronds):
        draw_pinnate_frond(
            c,
            pts,
            pinna_len=4,
            main_mat="green",
            sec_mat="foliage",
            rib_mat="green",
            top_t=5 if idx in (0, 2) else 4,
            mid_t=3 if idx in (0, 2) else 2,
            shd_t=0,
            seed=510 + idx * 7,
        )

    # Central cluster of golden-lime coiled fiddlehead croziers
    draw_fiddlehead(c, 29, 18, lean=-1)
    draw_fiddlehead(c, 34, 18, lean=1)
    stamp_pad(c, 29, 20, 6, 4, "cha", 4)

    # Wide sweeping lateral & forward-drooping emerald fronds (occupying ry=1 and ry=2 across all 4 columns!)
    front_fronds = [
        [(29, 22), (16, 18), (5, 24)],
        [(35, 22), (48, 19), (58, 25)],
        [(29, 23), (18, 27), (8, 36)],
        [(35, 23), (46, 28), (55, 37)],
        [(31, 24), (25, 31), (21, 39)],
        [(33, 24), (38, 31), (41, 39)],
    ]
    for idx, pts in enumerate(front_fronds):
        is_left = idx in (0, 2, 4)
        draw_pinnate_frond(
            c,
            pts,
            pinna_len=5 if idx < 4 else 4,
            main_mat="foliage",
            sec_mat="lawn" if is_left else "green",
            rib_mat="green",
            top_t=6 if is_left else 5,
            mid_t=4 if is_left else 3,
            shd_t=1,
            seed=530 + idx * 9,
        )

    cleanup_confetti_and_selout(c, protect_mats={"yellow", "orange"})
    c.foot_shadow(11, 59, 42, h=2, mat="ink", t=0)
    return c


def build_tree_king_cycad(ramps: PaletteRamps) -> MaterialCanvas:
    """ph-w05-tree-king-cycad (48x64): Pineapple-textured cycad trunk + stiff fronds + golden cone."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Grounded volcanic stones & mossy root collar (x=7..40, y=51..60 -> occupies all 3 bottom cells)
    draw_volcanic_rock(c, 6, 51, 12, 8, mossy=True, seed=601)
    draw_volcanic_rock(c, 31, 52, 11, 7, mossy=True, seed=602)

    # 2. Chunky Barrel-Shaped Pineapple-Textured Cycad Caudex Trunk (x=14..33, y=28..58)
    for y in range(28, 59):
        ny = (y - 43) / 15.0
        bulge = int(round(2.5 * (1.0 - ny * ny)))
        xl, xr = 16 - bulge, 31 + bulge
        w = xr - xl + 1
        row_b = (y - 28) // 4
        stag = (row_b % 2) * 3
        for dx in range(w):
            x = xl + dx
            fx = dx / max(1, w - 1)
            lx = (dx + stag) % 5
            ly = (y - 28) % 4
            # Diamond armor scale geometry: top-left bevel lit, bottom-right crevice dark
            is_crevice = (ly == 3) or (lx == 4)
            is_crest = (ly == 0 and lx in (1, 2)) or (lx == 0 and ly in (1, 2))
            if is_crevice:
                c.P(x, y, "darkwood" if fx > 0.35 else "wood", 0 if fx > 0.6 else 1)
            elif fx < 0.28:
                c.P(x, y, "floorwood" if is_crest else "cha", 5 if is_crest else 4)
            elif fx < 0.62:
                c.P(x, y, "cha" if is_crest else "wood", 4 if is_crest else 3)
            elif fx < 0.84:
                c.P(x, y, "wood", 3 if is_crest else 2)
            else:
                c.P(x, y, "darkwood", 1)

    stamp_pad(c, 15, 55, 7, 4, "moss", 4)
    stamp_pad(c, 26, 56, 7, 3, "moss", 3)

    # 3. Rear Whorl of Stiff Spiky Dark-Green Cycad Fronds (occupying all 3 top cells ry=0!)
    rear_fronds = [
        [(21, 25), (12, 15), (4, 10)],
        [(27, 25), (36, 15), (43, 11)],
        [(22, 24), (17, 13), (12, 6)],
        [(26, 24), (31, 13), (35, 7)],
    ]
    for idx, pts in enumerate(rear_fronds):
        draw_pinnate_frond(
            c,
            pts,
            pinna_len=4,
            main_mat="midori",
            sec_mat="foliage",
            rib_mat="green",
            top_t=5 if idx in (0, 2) else 4,
            mid_t=3 if idx in (0, 2) else 2,
            shd_t=0,
            stiff=True,
            seed=610 + idx * 5,
        )

    # 4. Prominent Central Golden-Orange Cycad Strobilus Cone (x=19..28, y=10..26)
    for cy in range(10, 27):
        ny = (cy - 18) / 8.5
        hw = max(2, int(round(4.6 * math.sqrt(max(0.15, 1.0 - ny * ny * 0.85)))))
        for dx in range(-hw, hw + 1):
            px = 24 + dx
            fx = (dx + hw) / max(1, 2 * hw)
            scale_row = (cy - 10) % 3
            scale_col = (dx + hw + (cy // 3) % 2) % 3
            if scale_row == 2 and scale_col == 2:
                c.P(px, cy, "orange", 2)
            elif fx < 0.34:
                c.P(px, cy, "yellow", 5 if cy < 20 else 4)
            elif fx < 0.70:
                c.P(px, cy, "orange", 4 if scale_row == 0 else 3)
            else:
                c.P(px, cy, "orange", 2 if cy < 21 else 1)
    # Fuzzy woolly brown bract collar around base of golden cone
    stamp_pad(c, 18, 24, 12, 4, "cha", 4)
    c.HL(20, 24, 6, "straw", 4)

    # 5. Front & Lateral Stiff Spiky Emerald Cycad Fronds (occupying ry=1 and ry=2 across all 3 columns)
    front_fronds = [
        [(20, 26), (11, 24), (3, 27)],
        [(28, 26), (37, 24), (44, 28)],
        [(20, 27), (12, 32), (5, 39)],
        [(28, 27), (36, 32), (42, 40)],
        [(23, 28), (19, 34), (16, 41)],
        [(25, 28), (29, 34), (31, 41)],
    ]
    for idx, pts in enumerate(front_fronds):
        is_left = idx in (0, 2, 4)
        draw_pinnate_frond(
            c,
            pts,
            pinna_len=4,
            main_mat="foliage",
            sec_mat="green" if is_left else "midori",
            rib_mat="green",
            top_t=6 if is_left else 5,
            mid_t=3,
            shd_t=1,
            stiff=True,
            seed=630 + idx * 7,
        )

    cleanup_confetti_and_selout(c, protect_mats={"yellow", "orange"})
    c.foot_shadow(7, 59, 34, h=2, mat="ink", t=0)
    return c


def _draw_araucaria_bough(
    c: MaterialCanvas,
    pts: list[tuple[int, int]],
    *,
    is_left: bool,
    lit_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    has_cone: bool = False,
) -> None:
    """Sculpt a spiky imbricate Jurassic monkey-puzzle (Araucaria) upturned bough arm."""
    # Woody limb core
    thick_limb(
        c,
        [(x, y, 3) for x, y in pts],
        "cedar" if is_left else "wood",
        "wood",
        "darkwood",
        lit_t=4 if is_left else 3,
        mid_t=2,
        shd_t=1,
        horiz=True,
    )
    # Armored spiky 3-5px scale-leaf sleeves wrapping and upturning at the bough tip
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        steps = max(1, int(math.hypot(x1 - x0, y1 - y0)) // 3)
        for s in range(steps + 1):
            u = s / max(1, steps)
            bx = int(round(x0 + (x1 - x0) * u))
            by = int(round(y0 + (y1 - y0) * u))
            is_tip = (i == len(pts) - 2 and s >= steps - 1)
            tw, th = (5, 4) if is_tip else (4, 4)
            draw_tuft(
                c,
                bx,
                by - (1 if is_tip else 0),
                tw,
                th,
                "foliage" if (i + s) % 2 == 0 else "green",
                lit_t if is_left or is_tip else max(mid_t, lit_t - 1),
                shd_t if not is_tip else mid_t,
                crest_dx=-1 if is_left else 1,
            )
            # Spiky 2x2 dorsal scale teeth along top of monkey-puzzle bough
            c.R(bx - 1, by - 3, 2, 2, "lawn" if is_left else "green", min(5, lit_t))
    if has_cone:
        tx, ty = pts[-1]
        cx_cone = tx + (2 if is_left else -4)
        stamp_pad(c, cx_cone, ty - 5, 4, 4, "cha", 5)
        c.R(cx_cone + 1, ty - 5, 2, 2, "yellow", 4)
        c.P(cx_cone + 2, ty - 3, "orange", 3)


def build_tree_araucaria_monkey(ramps: PaletteRamps) -> MaterialCanvas:
    """ph-w05-tree-araucaria-monkey (64x80): Tall whorl-tiered Jurassic monkey-puzzle conifer."""
    c = MaterialCanvas(64, 80, ramps)

    # 1. Basal mossy volcanic rocks & fallen Araucaria cone + ferns (all 4 bottom cells ry=4 occupied!)
    draw_volcanic_rock(c, 9, 66, 13, 9, mossy=True, seed=701)
    draw_volcanic_rock(c, 43, 67, 12, 8, mossy=True, seed=702)
    draw_pinnate_frond(c, [(23, 73), (15, 67), (7, 68)], pinna_len=3, top_t=5, mid_t=3, shd_t=1, seed=703)
    draw_pinnate_frond(c, [(41, 73), (49, 68), (56, 69)], pinna_len=3, top_t=4, mid_t=3, shd_t=1, seed=704)

    # 2. Straight Columnar Ring-Barked Araucaria Trunk (x=27..36, y=18..75)
    for y in range(18, 76):
        flare = max(0, (y - 60) // 3)
        xl, xr = 28 - flare, 35 + flare
        w = xr - xl + 1
        is_hoop = (y % 5 == 0)
        for dx in range(w):
            x = xl + dx
            fx = dx / max(1, w - 1)
            if is_hoop:
                c.P(x, y, "cedar" if fx < 0.35 else ("soil" if fx < 0.7 else "darkwood"), 4 if fx < 0.35 else 1)
            elif fx < 0.26:
                c.P(x, y, "cedar", 5 if y < 52 else 4)
            elif fx < 0.58:
                c.P(x, y, "wood", 4 if (y // 5) % 2 == 0 else 3)
            elif fx < 0.82:
                c.P(x, y, "wood", 2)
            else:
                c.P(x, y, "darkwood", 1 if fx < 0.92 else 0)

    # Flared root toes & fallen golden seed cone at trunk base
    thick_limb(c, [(29, 64, 5), (24, 71, 5), (19, 76, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(32, 66, 5), (32, 76, 5)], "wood", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(35, 64, 5), (40, 71, 5), (45, 76, 4)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    stamp_pad(c, 22, 72, 4, 4, "orange", 4)
    c.R(23, 72, 2, 2, "yellow", 5)

    # 3. Four Distinct Whorl-Tiered Candelabra Spiky Bough Shelves (y=56, y=43, y=31, y=21)
    # Tier 1 (lowest wide whorl, y=48..57 -> occupies ry=3 across all 4 columns!)
    _draw_araucaria_bough(c, [(28, 53), (17, 56), (7, 53)], is_left=True, lit_t=5, mid_t=3, shd_t=1)
    _draw_araucaria_bough(c, [(35, 53), (46, 56), (56, 54)], is_left=False, lit_t=4, mid_t=2, shd_t=0)
    draw_tuft(c, 31, 55, 9, 4, "foliage", 4, 1)

    # Tier 2 (mid-lower whorl, y=36..45 -> occupies ry=2 across all 4 columns!)
    _draw_araucaria_bough(c, [(28, 41), (16, 44), (6, 40)], is_left=True, lit_t=5, mid_t=3, shd_t=1, has_cone=True)
    _draw_araucaria_bough(c, [(35, 41), (47, 44), (57, 41)], is_left=False, lit_t=4, mid_t=3, shd_t=1)
    draw_tuft(c, 32, 43, 10, 4, "foliage", 5, 1)

    # Tier 3 (mid-upper whorl, y=25..33 -> occupies ry=1 across all 4 columns!)
    _draw_araucaria_bough(c, [(29, 29), (17, 32), (8, 28)], is_left=True, lit_t=6, mid_t=4, shd_t=1)
    _draw_araucaria_bough(c, [(35, 29), (47, 32), (56, 29)], is_left=False, lit_t=5, mid_t=3, shd_t=1, has_cone=True)
    draw_tuft(c, 32, 31, 11, 5, "foliage", 5, 2)

    # 4. Iconic Domed Umbrella Apex Crown (y=4..22 -> occupies all 4 top cells ry=0!)
    _draw_araucaria_bough(c, [(29, 19), (18, 20), (9, 15)], is_left=True, lit_t=6, mid_t=4, shd_t=1, has_cone=True)
    _draw_araucaria_bough(c, [(35, 19), (46, 20), (54, 15)], is_left=False, lit_t=5, mid_t=3, shd_t=1)
    sculpt_tuft_lobe(c, 21, 12, 11, 5, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=711)
    sculpt_tuft_lobe(c, 43, 13, 11, 5, main_mat="foliage", sec_mat="midori", top_t=5, mid_t=3, shd_t=1, seed=712)
    sculpt_tuft_lobe(c, 32, 8, 12, 5, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=6, mid_t=4, shd_t=2, seed=713)

    cleanup_confetti_and_selout(c, protect_mats={"yellow", "orange"})
    c.foot_shadow(9, 75, 46, h=2, mat="ink", t=0)
    return c


def build_tree_primeval_ginkgo(ramps: PaletteRamps) -> MaterialCanvas:
    """ph-w05-tree-primeval-ginkgo (48x64): Ancient golden-green ginkgo biloba with fissured dark bark."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Rear shaded emerald-olive inner canopy pockets
    sculpt_tuft_lobe(c, 13, 29, 8, 6, main_mat="green", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=801)
    sculpt_tuft_lobe(c, 35, 30, 8, 6, main_mat="green", sec_mat="foliage", top_t=3, mid_t=1, shd_t=0, seed=802)

    # 2. Deeply Fissured Dark Charcoal-Walnut Bark Trunk & Gnarled Roots (x=14..34, y=26..59)
    thick_limb(c, [(21, 36, 4), (14, 30, 4), (9, 26, 3)], "wood", "darkwood", "kuro", lit_t=4, mid_t=2, shd_t=1, horiz=True)
    thick_limb(c, [(27, 35, 4), (34, 30, 4), (39, 27, 3)], "darkwood", "darkwood", "kuro", lit_t=3, mid_t=1, shd_t=0, horiz=True)

    for y in range(28, 58):
        flare = max(0, (y - 47) // 2)
        xl, xr = 19 - flare, 28 + flare
        w = xr - xl + 1
        for dx in range(w):
            x = xl + dx
            fx = dx / max(1, w - 1)
            fissure = ((x + y // 4) % 3 == 1) and (0.20 < fx < 0.85)
            if fissure:
                c.P(x, y, "kuro" if fx > 0.45 else "darkwood", 1)
            elif fx < 0.28:
                c.P(x, y, "cedar" if y < 44 else "wood", 4)
            elif fx < 0.62:
                c.P(x, y, "wood", 3 if (y // 3) % 2 == 0 else 2)
            else:
                c.P(x, y, "darkwood", 1 if fx < 0.88 else 0)

    thick_limb(c, [(20, 51, 4), (15, 56, 4), (11, 59, 3)], "wood", "darkwood", "kuro", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(24, 53, 4), (24, 59, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    thick_limb(c, [(28, 51, 4), (33, 56, 4), (37, 59, 3)], "darkwood", "darkwood", "kuro", lit_t=3, mid_t=1, shd_t=0)

    # Fallen golden-green ginkgo fan-leaf drift cushions around root base
    stamp_pad(c, 8, 56, 7, 3, "yellow", 4)
    stamp_pad(c, 10, 57, 4, 2, "orange", 4)
    stamp_pad(c, 32, 57, 8, 3, "green", 3)
    stamp_pad(c, 34, 57, 4, 2, "yellow", 3)

    # 3. Flame-Tiered Primeval Golden-Green Ginkgo Biloba Canopy (fan-leaf clusters!)
    # Lower lateral bough fans (jade-green belly -> golden-chartreuse sunlit crests)
    sculpt_tuft_lobe(c, 11, 27, 8, 6, main_mat="green", sec_mat="yellow", accent_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=811)
    sculpt_tuft_lobe(c, 37, 28, 8, 6, main_mat="green", sec_mat="foliage", accent_mat="yellow", top_t=4, mid_t=2, shd_t=0, seed=812)
    sculpt_tuft_lobe(c, 24, 30, 9, 6, main_mat="green", sec_mat="yellow", accent_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=813)

    # Mid-crown ascending ginkgo fan lobes
    sculpt_tuft_lobe(c, 14, 18, 9, 6, main_mat="yellow", sec_mat="green", accent_mat="orange", top_t=5, mid_t=4, shd_t=2, seed=814)
    sculpt_tuft_lobe(c, 34, 19, 9, 6, main_mat="green", sec_mat="yellow", accent_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=815)
    sculpt_tuft_lobe(c, 24, 20, 9, 6, main_mat="green", sec_mat="yellow", accent_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=816)

    # Sunlit golden-chartreuse upper flame spire
    sculpt_tuft_lobe(c, 19, 11, 8, 5, main_mat="yellow", sec_mat="green", accent_mat="orange", top_t=5, mid_t=4, shd_t=2, seed=817)
    sculpt_tuft_lobe(c, 29, 12, 8, 5, main_mat="green", sec_mat="yellow", accent_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=818)
    sculpt_tuft_lobe(c, 23, 7, 7, 4, main_mat="yellow", sec_mat="green", accent_mat="orange", top_t=5, mid_t=4, shd_t=2, seed=819)

    # Crisp 4x3 notched ginkgo biloba fan-leaf accents on sunlit top-left crests + orange ginkgo seeds
    draw_tuft(c, 15, 8, 5, 3, "yellow", 5, 4, crest_dx=-1)
    draw_tuft(c, 9, 16, 5, 3, "yellow", 5, 4, crest_dx=-1)
    draw_tuft(c, 22, 5, 5, 3, "yellow", 5, 4, crest_dx=-1)
    stamp_pad(c, 18, 23, 3, 2, "orange", 4)
    stamp_pad(c, 29, 25, 3, 2, "orange", 4)

    cleanup_confetti_and_selout(c, protect_mats={"orange"})
    c.foot_shadow(8, 59, 32, h=2, mat="ink", t=0)
    return c


BUILDERS = {
    "ph-w05-elder-geyser-sequoia": build_elder_geyser_sequoia,
    "ph-w05-elder-amber-nest-tree": build_elder_amber_nest_tree,
    "ph-w05-grove-jurassic-treeferns": build_grove_jurassic_treeferns,
    "ph-w05-arch-dino-rib-vines": build_arch_dino_rib_vines,
    "ph-w05-tree-giant-treefern": build_tree_giant_treefern,
    "ph-w05-tree-king-cycad": build_tree_king_cycad,
    "ph-w05-tree-araucaria-monkey": build_tree_araucaria_monkey,
    "ph-w05-tree-primeval-ginkgo": build_tree_primeval_ginkgo,
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, builder in BUILDERS.items():
        canvas = builder(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
