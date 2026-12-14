#!/usr/bin/env python3
"""fm05_b04 generator: Blueberry Clump, Sunflower Patch, Hydrangea Farm, Forsythia Hedge, Pasture Bracken Fern."""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/farm-valley.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
TARGETS = (
    "fm-w05-bush-blueberry-clump",
    "fm-w05-bush-sunflower-patch",
    "fm-w05-bush-hydrangea-farm",
    "fm-w05-bush-forsythia-hedge",
    "fm-w05-fern-pasture-bracken",
)


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-6px chunky leaf, floret, or petal cluster."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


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
    """Sculpt one distinct 3D Keyaki leaf/flower lobe with serrated tabs & 45-deg top-left light."""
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

    n_tabs = max(6, (rx + ry) // 2 + 2)
    for k in range(n_tabs):
        ang = (k / n_tabs) * math.tau + (h32(k, 3, seed) % 5 - 2) * 0.07
        tx = int(round(cx + math.cos(ang) * (rx - 0.4)))
        ty = int(round(cy + math.sin(ang) * (ry - 0.4)))
        tw, th = 3 + (h32(k, 4, seed) % 2), 2 + (h32(k, 5, seed) % 2)
        for dy in range(th):
            for dx in range(tw):
                if tw >= 4 and th >= 3 and dy in (0, th - 1) and dx in (0, tw - 1):
                    continue
                mask.add((tx - tw // 2 + dx, ty - th // 2 + dy))

    cast_mats = {"foliage", "green", "moss", "lawn", "teal", "blue", "coolwhite", "cream", "yellow", "orange"}
    for (x, y) in mask:
        for ox, oy in ((0, 1), (0, 2), (1, 1), (-1, 1)):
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
        lit = -0.54 * nx - 0.80 * ny + cj
        use_sec = h32(bx, by, seed + 31) % 3 == 0
        mat = sec_mat if use_sec else main_mat
        rmax = (n_sec if use_sec else n_main) - 1
        if ny > 0.52 or lit < -0.44:
            t = min(rmax, shd_t)
        elif lit < -0.08:
            t = min(rmax, max(shd_t, mid_t - 1))
        elif lit < 0.34:
            t = min(rmax, mid_t)
        else:
            t = min(rmax, max(mid_t, top_t - 1))
        c.P(x, y, mat, max(0, t))

    for ox, oy, fw, fh, ft, fmat in (
        (-rx // 2, -ry // 2, 3, 2, top_t, accent_mat or main_mat),
        (-1, -ry + 1, 3, 2, top_t, sec_mat),
        (1, 0, 3, 2, mid_t, main_mat),
    ):
        rmax = c.ramp_len(fmat) - 1
        tone = max(1, min(rmax, ft))
        for dy in range(fh):
            for dx in range(fw):
                if (cx + ox + dx, cy + oy + dy) in mask:
                    c.P(cx + ox + dx, cy + oy + dy, fmat, tone)


def stamp_sunflower_head(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int) -> None:
    """Sculpt a 3/4 golden-yellow sunflower head with chunky 2-3px ray petals and dark brown seed disc."""
    # 8 chunky radial petal paddles around the 3/4 tilted bloom
    for k in range(8):
        ang = k * (math.tau / 8.0) + 0.2
        px = int(round(cx + math.cos(ang) * (rx - 1.0)))
        py = int(round(cy + math.sin(ang) * (ry - 0.8)))
        is_lit = math.cos(ang) + math.sin(ang) < 0.25
        pmat = "yellow" if is_lit else "orange"
        pt = 5 if (math.cos(ang) < 0 and math.sin(ang) < 0) else (4 if is_lit else 3)
        stamp_pad(c, px - 1, py - 1, 3, 3 if abs(math.sin(ang)) > 0.5 else 2, pmat, pt)

    # Inner golden petal collar
    for dy in range(-ry + 1, ry):
        for dx in range(-rx + 1, rx):
            if (dx * dx) / max(1.0, (rx - 0.5) ** 2) + (dy * dy) / max(1.0, (ry - 0.5) ** 2) <= 1.0:
                lit = -dx - dy
                c.P(cx + dx, cy + dy, "yellow" if lit >= -1 else "orange", 5 if lit > 1 else (4 if lit >= -1 else 3))

    # 3/4 dark brown seed disc center with warm tangerine-amber pollen rim
    drx, dry = max(2, rx // 2), max(2, ry // 2)
    for dy in range(-dry, dry + 1):
        for dx in range(-drx, drx + 1):
            d2 = (dx * dx) / max(1.0, drx * drx) + (dy * dy) / max(1.0, dry * dry)
            if d2 <= 1.05:
                if dy == -dry or dx == -drx:
                    c.P(cx + dx, cy + dy, "maple", 5)
                elif dx + dy <= 0:
                    c.P(cx + dx, cy + dy, "wood", 2)
                else:
                    c.P(cx + dx, cy + dy, "darkwood", 1)


def draw_fern_frond(
    c: MaterialCanvas,
    pts: list[tuple[float, float]],
    *,
    mat_lit: str = "green",
    mat_shd: str = "foliage",
    lit_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
) -> None:
    """Sculpt a chunky 3-5px arching pinnate fern frond with serrated leaflet pairs."""
    total_segs = len(pts) - 1
    for idx in range(total_segs):
        x0, y0 = pts[idx]
        x1, y1 = pts[idx + 1]
        dx_seg, dy_seg = x1 - x0, y1 - y0
        seg_len = max(1.0, math.hypot(dx_seg, dy_seg))
        nx, ny = -dy_seg / seg_len, dx_seg / seg_len
        steps = max(2, int(seg_len * 2))
        for s in range(steps + 1):
            u = (idx + s / steps) / max(1, total_segs)
            cx = x0 + dx_seg * (s / steps)
            cy = y0 + dy_seg * (s / steps)
            # Taper width from 2.4 at base/mid to 1.2 at tip, with pinnate serration every 3 steps
            pinna = 0.7 if ((idx * steps + s) % 3 != 2 and u < 0.86) else 0.0
            hw = max(1.0, (2.1 * (1.0 - 0.45 * u)) + pinna)
            ihw = int(math.ceil(hw))
            for o in range(-ihw, ihw + 1):
                if abs(o) > hw:
                    continue
                px = int(round(cx + nx * o))
                py = int(round(cy + ny * o))
                if abs(o) <= 0.65:
                    c.P(px, py, mat_lit, lit_t)
                elif px + py < cx + cy:
                    c.P(px, py, mat_lit, mid_t + 1 if lit_t >= 5 else mid_t)
                else:
                    c.P(px, py, mat_shd, shd_t)


def cleanup_confetti_and_selout(c: MaterialCanvas) -> None:
    """Merge isolated 1px speckles, then apply 45-deg top-left Derek Yu v3.1 sel-out."""
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] == "ink":
                    continue
                orth = [
                    snap[y + dy][x + dx]
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] is not None
                ]
                if len(orth) >= 3 and cur not in orth:
                    best = max(sorted(set(orth)), key=orth.count)
                    c.P(x, y, best[0], best[1])

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    organic_mats = {"foliage", "green", "moss", "lawn", "teal", "blue", "coolwhite", "cream", "yellow", "orange"}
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
            if mat in organic_mats:
                if dn_e or (rt_e and not up_e):
                    c.P(x, y, mat, min(tone, 0 if (dn_e and rt_e) else 1))
                elif up_e or lf_e:
                    floor_t = 3 if (x < c.w * 0.65 and y < c.h * 0.45) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            else:
                if dn_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 5 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))


def grounded_bush_shadow(c: MaterialCanvas, x: int, y: int, w: int) -> None:
    """Paint a stepped 2-tone organic contact shadow under 32x32 shrubs (avoids flat single-color bar)."""
    c.R(x + 2, y, w - 4, 1, "ink", 0)
    c.R(x, y, 3, 1, "ink", 1)
    c.R(x + w - 3, y, 3, 1, "ink", 1)
    mid = x + w // 2
    c.R(x + 3, y + 1, max(3, w // 3 - 1), 1, "ink", 1)
    c.R(mid - 2, y + 1, 5, 1, "ink", 0)
    c.R(mid + 3, y + 1, max(3, x + w - 3 - (mid + 3)), 1, "ink", 1)


def build_bush_blueberry_clump(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-bush-blueberry-clump (32x32): 3/4 rounded foliage bush dotted with clusters of blue berries."""
    c = MaterialCanvas(32, 32, ramps)

    c.R(12, 24, 8, 4, "wood", 2)
    c.R(12, 24, 3, 4, "cedar", 4)

    sculpt_tuft_lobe(c, 9, 20, 7, 5, main_mat="foliage", sec_mat="teal", accent_mat="green", top_t=5, mid_t=3, shd_t=1, seed=11)
    sculpt_tuft_lobe(c, 22, 20, 7, 5, main_mat="foliage", sec_mat="teal", top_t=4, mid_t=2, shd_t=0, seed=12)
    sculpt_tuft_lobe(c, 15, 22, 8, 5, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=13)

    sculpt_tuft_lobe(c, 10, 13, 8, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=14)
    sculpt_tuft_lobe(c, 21, 14, 7, 5, main_mat="foliage", sec_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=15)
    sculpt_tuft_lobe(c, 16, 9, 7, 5, main_mat="green", sec_mat="foliage", accent_mat="moss", top_t=5, mid_t=4, shd_t=2, seed=16)

    cleanup_confetti_and_selout(c)

    # Plump 3x3 powdery sky-blue & navy blueberry clusters!
    for bx, by in ((6, 16), (10, 10), (16, 7), (22, 11), (14, 15), (22, 18), (10, 21), (18, 21)):
        c.R(bx + 1, by + 3, 2, 1, "foliage", 0)
        c.R(bx, by, 3, 3, "blue", 3)
        c.R(bx, by, 2, 1, "blue", 5)
        c.R(bx + 1, by + 2, 2, 1, "blue", 1)

    grounded_bush_shadow(c, 6, 28, 20)
    return c


def build_bush_sunflower_patch(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-bush-sunflower-patch (32x32): Tall 3/4 golden-yellow sunflower heads over broad green leaves."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Broad heart-shaped 3/4 green sunflower leaves & sturdy stalks filling lower canopy (occupying all 4 16x16 cells)
    sculpt_tuft_lobe(c, 9, 22, 7, 5, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=21)
    sculpt_tuft_lobe(c, 22, 22, 7, 5, main_mat="foliage", sec_mat="green", top_t=4, mid_t=2, shd_t=0, seed=22)
    sculpt_tuft_lobe(c, 15, 23, 8, 5, main_mat="green", sec_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=23)
    sculpt_tuft_lobe(c, 16, 15, 10, 6, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=24)

    # Sturdy vertical green stalks anchoring the 3 sunflower heads
    for sx, sy, sh in ((9, 13, 14), (21, 15, 13), (14, 20, 8)):
        c.R(sx, sy, 3, sh, "foliage", 2)
        c.VL(sx, sy, sh, "green", 4)

    # 2. Three cheerful sculpted 3/4 golden-yellow sunflower heads with dark brown seed discs!
    stamp_sunflower_head(c, 22, 13, 5, 4)  # Mid-right bloom
    stamp_sunflower_head(c, 10, 10, 6, 5)  # Tall top-left hero bloom
    stamp_sunflower_head(c, 15, 20, 5, 4)  # Front-center lower bloom

    cleanup_confetti_and_selout(c)
    grounded_bush_shadow(c, 5, 28, 22)
    return c


def build_bush_hydrangea_farm(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-bush-hydrangea-farm (32x32): 3/4 lush shrub bursting with sky-blue and cream hydrangea flower balls."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Deep lush broad-leaf hydrangea shrub cushion
    sculpt_tuft_lobe(c, 9, 21, 7, 5, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=31)
    sculpt_tuft_lobe(c, 22, 21, 7, 5, main_mat="foliage", sec_mat="lawn", top_t=4, mid_t=2, shd_t=0, seed=32)
    sculpt_tuft_lobe(c, 15, 16, 11, 7, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=33)

    # 2. Five plump 3D globose sky-blue & cream hydrangea pom-poms!
    sculpt_tuft_lobe(c, 9, 13, 5, 4, main_mat="blue", sec_mat="coolwhite", accent_mat="cream", top_t=5, mid_t=4, shd_t=2, seed=34)
    sculpt_tuft_lobe(c, 22, 13, 5, 4, main_mat="blue", sec_mat="teal", accent_mat="coolwhite", top_t=5, mid_t=3, shd_t=1, seed=35)
    sculpt_tuft_lobe(c, 15, 8, 5, 4, main_mat="coolwhite", sec_mat="blue", accent_mat="cream", top_t=5, mid_t=4, shd_t=2, seed=36)
    sculpt_tuft_lobe(c, 11, 20, 5, 4, main_mat="blue", sec_mat="coolwhite", top_t=5, mid_t=3, shd_t=1, seed=37)
    sculpt_tuft_lobe(c, 21, 20, 5, 4, main_mat="cream", sec_mat="blue", top_t=6, mid_t=4, shd_t=2, seed=38)

    cleanup_confetti_and_selout(c)
    grounded_bush_shadow(c, 5, 28, 22)
    return c


def build_bush_forsythia_hedge(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-bush-forsythia-hedge (32x32): 3/4 arching bright-yellow spring forsythia shrub."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Arching woody basal twigs & fresh spring-green inner leaf core
    c.R(12, 23, 8, 5, "wood", 2)
    c.R(12, 23, 3, 5, "cedar", 4)
    sculpt_tuft_lobe(c, 15, 19, 10, 6, main_mat="green", sec_mat="foliage", top_t=4, mid_t=3, shd_t=1, seed=41)

    # 2. Fountain-arching golden-yellow forsythia blossom sprays splaying outward!
    sculpt_tuft_lobe(c, 7, 19, 5, 5, main_mat="yellow", sec_mat="orange", top_t=5, mid_t=4, shd_t=1, seed=42)
    sculpt_tuft_lobe(c, 24, 20, 5, 5, main_mat="yellow", sec_mat="orange", top_t=4, mid_t=3, shd_t=1, seed=43)
    sculpt_tuft_lobe(c, 10, 12, 6, 5, main_mat="yellow", sec_mat="straw", accent_mat="orange", top_t=5, mid_t=4, shd_t=2, seed=44)
    sculpt_tuft_lobe(c, 21, 13, 6, 5, main_mat="yellow", sec_mat="orange", top_t=5, mid_t=3, shd_t=1, seed=45)
    sculpt_tuft_lobe(c, 15, 8, 6, 4, main_mat="yellow", sec_mat="straw", top_t=5, mid_t=4, shd_t=2, seed=46)
    sculpt_tuft_lobe(c, 15, 21, 6, 4, main_mat="yellow", sec_mat="orange", top_t=5, mid_t=3, shd_t=1, seed=47)

    cleanup_confetti_and_selout(c)

    # Peeking spring-green leaf shoots between arching yellow flower wands
    for gx, gy in ((13, 14), (18, 17), (9, 23), (21, 23)):
        c.R(gx, gy, 3, 2, "green", 4)
        c.R(gx + 1, gy + 1, 2, 1, "foliage", 2)

    grounded_bush_shadow(c, 6, 28, 20)
    return c


def build_fern_pasture_bracken(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-fern-pasture-bracken (32x32): 3/4 crisp green pasture fern fronds."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Deep shaded central fern root rosette & mossy base pad
    sculpt_tuft_lobe(c, 15, 21, 7, 4, main_mat="foliage", sec_mat="moss", top_t=3, mid_t=2, shd_t=0, seed=51)
    c.R(13, 19, 6, 4, "wood", 1)

    # 2. Eight chunky 3-5px arching 3/4 pinnate fern fronds radiating from center (15, 19)
    # Rear fronds first
    draw_fern_frond(c, [(15, 18), (11, 11), (6, 6)], mat_lit="green", mat_shd="foliage", lit_t=5, mid_t=4, shd_t=1)
    draw_fern_frond(c, [(16, 18), (16, 10), (16, 4)], mat_lit="moss", mat_shd="foliage", lit_t=5, mid_t=4, shd_t=1)
    draw_fern_frond(c, [(17, 18), (21, 11), (26, 7)], mat_lit="green", mat_shd="foliage", lit_t=4, mid_t=3, shd_t=1)
    # Lateral wide arching fronds
    draw_fern_frond(c, [(14, 19), (8, 16), (3, 16)], mat_lit="green", mat_shd="foliage", lit_t=5, mid_t=4, shd_t=1)
    draw_fern_frond(c, [(17, 19), (23, 16), (28, 17)], mat_lit="foliage", mat_shd="teal", lit_t=5, mid_t=3, shd_t=1)
    # Front drooping 3/4 fronds
    draw_fern_frond(c, [(14, 20), (9, 23), (4, 26)], mat_lit="green", mat_shd="foliage", lit_t=5, mid_t=3, shd_t=1)
    draw_fern_frond(c, [(17, 20), (22, 23), (27, 26)], mat_lit="foliage", mat_shd="green", lit_t=4, mid_t=2, shd_t=0)
    draw_fern_frond(c, [(15, 20), (15, 24), (14, 27)], mat_lit="moss", mat_shd="foliage", lit_t=5, mid_t=3, shd_t=1)

    cleanup_confetti_and_selout(c)

    # Two bright curled spring fiddlehead shoots unfurling in the center crown!
    c.R(13, 14, 3, 3, "green", 5)
    c.R(13, 14, 2, 2, "yellow", 4)
    c.R(17, 15, 3, 3, "moss", 5)
    c.R(18, 15, 2, 2, "yellow", 4)

    grounded_bush_shadow(c, 5, 28, 22)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    builders = {
        "fm-w05-bush-blueberry-clump": build_bush_blueberry_clump,
        "fm-w05-bush-sunflower-patch": build_bush_sunflower_patch,
        "fm-w05-bush-hydrangea-farm": build_bush_hydrangea_farm,
        "fm-w05-bush-forsythia-hedge": build_bush_forsythia_hedge,
        "fm-w05-fern-pasture-bracken": build_fern_pasture_bracken,
    }
    for sprite_id in TARGETS:
        canvas = builders[sprite_id](ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
