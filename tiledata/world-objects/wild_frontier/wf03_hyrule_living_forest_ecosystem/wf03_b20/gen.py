#!/usr/bin/env python3
"""wf03_b20 generator: Feathered Forest-Edge Sapling, Berry Bush & Fern Thicket (OPRN v5 + Derek Yu v3.1)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
TARGETS = ("wf-w03-grove-sapling-thicket",)


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-6px chunky leaf, moss, or berry cluster (never 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def thick_stem(
    c: MaterialCanvas,
    pts: list[tuple[float, float, int]],
    mat_lit: str = "cedar",
    mat_mid: str = "wood",
    mat_shd: str = "darkwood",
    *,
    lit_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    horiz: bool = False,
) -> None:
    """Sculpt a chunky 2-5px 3/4 sapling stem, fork bough, or root flare with 45-deg top-left light."""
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
                if frac <= 0.34:
                    c.P(px, py, mat_lit, lit_t)
                elif frac <= 0.70:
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
    accent_mat: str | None = "moss",
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    seed: int = 1,
) -> None:
    """Sculpt one distinct 3D Keyaki leaf-tuft lobe with serrated tabs & 45-deg top-left light."""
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

    n_tabs = max(7, (rx + ry) // 2 + 2)
    for k in range(n_tabs):
        ang = (k / n_tabs) * math.tau + (h32(k, 3, seed) % 5 - 2) * 0.07
        tx = int(round(cx + math.cos(ang) * (rx - 0.5)))
        ty = int(round(cy + math.sin(ang) * (ry - 0.5)))
        tw, th = 3 + (h32(k, 4, seed) % 2), 2 + (h32(k, 5, seed) % 2)
        for dy in range(th):
            for dx in range(tw):
                if tw >= 4 and th >= 3 and dy in (0, th - 1) and dx in (0, tw - 1):
                    continue
                mask.add((tx - tw // 2 + dx, ty - th // 2 + dy))

    # Cast inter-lobe overhang shadow crease onto underlying foliage
    for (x, y) in mask:
        for ox, oy in ((0, 1), (0, 2), (1, 1), (2, 1), (-1, 1)):
            qx, qy = x + ox, y + oy
            if (qx, qy) not in mask and c.on(qx, qy):
                g = c.get(qx, qy)
                if g and g[0] in ("foliage", "green", "moss", "midori", "lawn"):
                    c.P(qx, qy, g[0], min(g[1], max(0, shd_t - 1)))

    n_main, n_sec = c.ramp_len(main_mat), c.ramp_len(sec_mat)
    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry))
        bx, by = x // 3, y // 2
        lit = -0.52 * nx - 0.80 * ny + ((h32(bx, by, seed + 17) % 3) - 1) * 0.14
        use_sec = h32(bx, by, seed + 31) % 3 == 0
        mat = sec_mat if use_sec else main_mat
        rmax = (n_sec if use_sec else n_main) - 1
        if ny > 0.50 or lit < -0.44:
            t = min(rmax, shd_t)
        elif lit < -0.06:
            t = min(rmax, max(shd_t, mid_t - 1))
        elif lit < 0.34:
            t = min(rmax, mid_t)
        else:
            t = min(rmax, max(mid_t, top_t - 1))
        c.P(x, y, mat, max(0, t))

    fans = [
        (-rx // 2, -ry // 2, 4, 2, top_t, main_mat),
        (-2, -ry + 1, 4, 2, top_t, accent_mat or main_mat),
        (1, -ry // 2 + 1, 4, 2, max(mid_t, top_t - 1), main_mat),
        (-rx // 2 + 1, 0, 4, 2, min(n_main - 1, mid_t + 1), main_mat),
        (1, 1, 3, 2, mid_t, sec_mat),
    ]
    for ox, oy, fw, fh, ft, fmat in fans:
        tone = max(1, min(c.ramp_len(fmat) - 1, ft))
        fx, fy = cx + ox, cy + oy
        for dy in range(fh):
            for dx in range(fw):
                if not (dx in (0, fw - 1) and dy == fh - 1) and (fx + dx, fy + dy) in mask:
                    c.P(fx + dx, fy + dy, fmat, tone)
        for dx in range(1, fw - 1):
            if (fx + dx, fy + fh) in mask:
                c.P(fx + dx, fy + fh, sec_mat, max(0, min(n_sec - 1, shd_t)))


def sculpt_mossy_stone(
    c: MaterialCanvas, x: int, y: int, w: int, top_h: int, front_h: int, *, seed: int = 11
) -> None:
    """Sculpt a low 3/4 forest-edge fieldstone (>=45% top plane) with sunlit moss cap."""
    tot_h = top_h + front_h
    for dy in range(tot_h):
        in_l = 2 if dy == 0 else (1 if dy in (1, tot_h - 1) else 0)
        in_r = 2 if dy in (0, tot_h - 1) else 1
        x0, rw = x + in_l, max(3, w - in_l - in_r)
        for dx in range(rw):
            wx, wy = x0 + dx, y + dy
            if dy < top_h:
                _, t = tex_cluster(wx, wy, "stone", 4, s=seed, scale=3, amt=0.28)
                if dy == top_h - 1 and dx < rw - 2:
                    t = 5
                elif dx >= rw - 2:
                    t = 3
                c.P(wx, wy, "stone", t)
            else:
                fdy, fx = dy - top_h, dx / max(1, rw - 1)
                _, t = tex_cluster(wx, wy, "flagstone", 2, s=seed + 13, scale=3, amt=0.30)
                if fdy == 0 or fx > 0.72 or fdy == front_h - 1:
                    t = 1
                elif fx < 0.30:
                    t = 3
                c.P(wx, wy, "flagstone", t)
    stamp_pad(c, x + 2, y, max(3, w - 5), max(2, top_h - 1), "moss", 4)
    c.R(x + 2, y, 2, 2, "moss", 5)


def sculpt_fern_rosette(c: MaterialCanvas, cx: int, cy: int, *, scale: float = 1.0, shaded: bool = False) -> None:
    """Sculpt a splayed 3/4 woodland fern rosette out of chunky 3-4px arched fronds."""
    hi = 4 if shaded else 5
    mid = 3 if shaded else 4
    low = 1 if shaded else 2
    fronds = [
        (-8, -3, -4, -4, "foliage", hi, mid),
        (8, -2, 4, -4, "foliage", mid, low),
        (-9, 2, -5, -1, "foliage", hi, mid),
        (9, 2, 5, -1, "green", mid, low),
        (-5, 4, -3, 1, "moss", hi, mid),
        (5, 4, 3, 1, "green", mid, low),
    ]
    # Dark center hollow beneath overarching fern blades
    c.R(cx - 2, cy - 1, 5, 3, "green", 0 if shaded else 1)
    for dx1, dy1, dxm, dym, mat, t_top, t_sub in fronds:
        x1 = int(round(cx + dx1 * scale))
        y1 = int(round(cy + dy1 * scale))
        xm = int(round(cx + dxm * scale))
        ym = int(round(cy + dym * scale))
        steps = max(6, int(abs(dx1) * 2))
        for k in range(steps + 1):
            u, inv = k / steps, 1.0 - k / steps
            px = int(round(inv * inv * cx + 2 * inv * u * xm + u * u * x1))
            py = int(round(inv * inv * cy + 2 * inv * u * ym + u * u * y1))
            # 2-3px chunky serrated fern blade with sunlit top rib and cool underside
            c.P(px, py, mat, t_top if u < 0.78 else max(2, t_top - 1))
            c.P(px + (1 if dx1 < 0 else -1), py, mat, t_sub)
            c.P(px, py + 1, "green", low)
            if k % 2 == 1 and 0.25 <= u <= 0.80:
                c.P(px, py - 1, "moss" if not shaded and dx1 < 0 else mat, t_top)
    c.R(cx - 1, cy - 1, 2, 2, "moss", hi)


def stamp_berry_cluster(
    c: MaterialCanvas, x: int, y: int, *, mat: str = "red", shaded: bool = False
) -> None:
    """Paint a chunky 4x3 or 3x3 3D wild berry cluster tucked into a dark leaf pocket (zero 1px noise)."""
    c.R(x - 1, y - 1, 5, 2, "foliage", 1)
    c.R(x, y, 3, 3, mat, 2 if shaded else 3)
    c.R(x, y, 2, 2, mat, 4 if shaded else 5)
    c.R(x + 2, y + 1, 2, 2, mat, 1)


def cleanup_confetti_and_selout(c: MaterialCanvas) -> None:
    """Merge isolated 1px orphan pixels, then enforce Derek Yu v3.1 45-deg selective outlining."""
    protected = {"ink", "red", "orange"}
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] in protected:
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
    foliage_mats = {"foliage", "green", "moss", "midori", "lawn"}
    for y in range(c.h):
        for x in range(c.w):
            cell = snap[y][x]
            if cell is None or cell[0] == "ink":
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
                    floor_t = 3 if (x < c.w * 0.75 and y < c.h * 0.55) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            else:
                if dn_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 7 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif lf_e and not up_e:
                    c.P(x, y, mat, min(tone, 2))


def build_sapling_thicket(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-grove-sapling-thicket (64x48): Feathered 3/4 forest-edge cluster of saplings, berry bushes & ferns."""
    c = MaterialCanvas(64, 48, ramps)

    # 1. Deep rear underbrush pockets setting 3/4 depth behind sapling stems (staggered higher Y, zero sliver gaps)
    sculpt_tuft_lobe(c, 32, 23, 11, 6, main_mat="green", sec_mat="foliage", accent_mat=None, top_t=4, mid_t=2, shd_t=0, seed=101)
    sculpt_tuft_lobe(c, 42, 26, 9, 5, main_mat="midori", sec_mat="green", accent_mat=None, top_t=3, mid_t=2, shd_t=0, seed=102)

    # 2. Companion Back-Right Sapling Trunk & Forked Boughs (staggered deeper at y=36)
    thick_stem(c, [(44, 36, 4), (44, 27, 4), (45, 19, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_stem(c, [(43, 34, 3), (40, 37, 3)], "cedar", "wood", "wood", lit_t=4, mid_t=3, shd_t=1)
    thick_stem(c, [(46, 34, 3), (50, 37, 3)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # 3. Primary Left-Center Sapling Trunk & Root Buttresses (staggered forward at y=39)
    thick_stem(c, [(23, 39, 5), (22, 29, 4), (21, 18, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    c.R(20, 19, 4, 2, "wood", 2)  # crisp 2px under-canopy cast shadow collar on trunk
    thick_stem(c, [(21, 36, 3), (17, 40, 3)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_stem(c, [(25, 36, 3), (28, 40, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)

    # 4. Stepped Multi-Lobed Keyaki Sapling Crowns (6 distinct overlapping 3D leaf-tuft lobes)
    # Companion right sapling crown (y=8..24)
    sculpt_tuft_lobe(c, 39, 17, 7, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=201)
    sculpt_tuft_lobe(c, 50, 18, 7, 5, main_mat="green", sec_mat="foliage", accent_mat=None, top_t=4, mid_t=3, shd_t=1, seed=202)
    sculpt_tuft_lobe(c, 45, 12, 7, 4, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=203)

    # Taller primary left sapling crown (y=3..22)
    sculpt_tuft_lobe(c, 14, 15, 8, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=204)
    sculpt_tuft_lobe(c, 28, 16, 8, 5, main_mat="foliage", sec_mat="green", accent_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=205)
    sculpt_tuft_lobe(c, 21, 9, 8, 5, main_mat="foliage", sec_mat="moss", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=206)
    stamp_pad(c, 16, 5, 5, 2, "foliage", 6)
    stamp_pad(c, 10, 11, 4, 2, "foliage", 6)

    # 5. Feathered Mid-Foreground Wild Berry Bushes (4 overlapping 3D shrub lobes across forest edge)
    sculpt_tuft_lobe(c, 13, 32, 8, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=301)
    sculpt_tuft_lobe(c, 52, 32, 8, 5, main_mat="green", sec_mat="foliage", accent_mat="foliage", top_t=4, mid_t=3, shd_t=1, seed=302)
    sculpt_tuft_lobe(c, 33, 33, 9, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=303)
    sculpt_tuft_lobe(c, 42, 35, 7, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=304)

    # Plump chunky 3D wild berry clusters nestled into the berry shrubs
    for bx, by, bmat, shd in (
        (10, 30, "red", False),
        (15, 33, "red", True),
        (29, 30, "red", False),
        (35, 33, "red", False),
        (41, 35, "orange", False),
        (49, 30, "red", False),
        (54, 33, "red", True),
    ):
        stamp_berry_cluster(c, bx, by, mat=bmat, shaded=shd)

    # 6. Forest-Edge 3/4 Mossy Stone & Feathered Woodland Fern Rosettes along the front skirt
    sculpt_mossy_stone(c, 46, 36, 12, 3, 3, seed=41)
    sculpt_fern_rosette(c, 11, 38, scale=0.95, shaded=False)
    sculpt_fern_rosette(c, 26, 39, scale=0.90, shaded=False)
    sculpt_fern_rosette(c, 56, 36, scale=0.75, shaded=True)

    # Low feathered moss & clover pads tying roots, ferns, and berry bushes together
    stamp_pad(c, 18, 39, 5, 3, "moss", 4)
    stamp_pad(c, 35, 39, 6, 3, "foliage", 3)
    stamp_pad(c, 36, 39, 4, 2, "moss", 4)

    cleanup_confetti_and_selout(c)

    # 7. Grounded 2px opaque contact shadow along the staggered forest-edge base
    c.foot_shadow(5, 42, 18, h=2, mat="ink", t=0)
    c.foot_shadow(20, 43, 25, h=2, mat="ink", t=0)
    c.foot_shadow(45, 42, 14, h=2, mat="ink", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    builders = {
        "wf-w03-grove-sapling-thicket": build_sapling_thicket,
    }
    for sprite_id in TARGETS:
        canvas = builders[sprite_id](ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
