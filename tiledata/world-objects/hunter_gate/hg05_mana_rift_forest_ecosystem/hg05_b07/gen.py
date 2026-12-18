#!/usr/bin/env python3
"""Generator for hunter_gate hg05_b07 (2 forest grove sprites, OPRN v5 + Derek Yu v3.1)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2")
from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2/palettes/hunter-gate.json"
)
OUT_DIR = Path(__file__).resolve().parent / "pieces"
TARGETS = ("hg-w05-grove-mana-triad", "hg-w05-grove-rift-windbreak")


def clean_isolated_specks(cv: MaterialCanvas, passes: int = 2) -> None:
    """Merge isolated 1px color specks into dominant neighbors so clusters stay >= 2-8px."""
    for _ in range(passes):
        updates: list[tuple[int, int, str, int]] = []
        for y in range(cv.h):
            for x in range(cv.w):
                cur = cv.get(x, y)
                if cur is None:
                    continue
                nbrs: list[tuple[str, int]] = []
                same = 0
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    g = cv.get(x + dx, y + dy)
                    if g is not None:
                        nbrs.append(g)
                        if g == cur:
                            same += 1
                if same == 0 and len(nbrs) >= 3:
                    counts: dict[tuple[str, int], int] = {}
                    for n in nbrs:
                        counts[n] = counts.get(n, 0) + 1
                    best = max(counts.items(), key=lambda kv: kv[1])[0]
                    updates.append((x, y, best[0], best[1]))
        for x, y, m, t in updates:
            cv.P(x, y, m, t)


def ground_contact_shadow(cv: MaterialCanvas, x0: int, x1: int, y_min: int = 48) -> None:
    """Paint a 2px opaque grounded contact shadow along the bottom silhouette."""
    snap = [row[:] for row in cv.m_grid]
    for x in range(max(1, x0), min(cv.w - 1, x1)):
        bot = -1
        for y in range(cv.h - 3, y_min, -1):
            if snap[y][x] >= 0:
                bot = y
                break
        if bot >= 0:
            for dy in (1, 2):
                py = bot + dy
                if py < cv.h and cv.m_grid[py][x] < 0:
                    cv.P(x, py, "ink", 0 if dy == 1 else 1)


def paint_mossy_berm(cv: MaterialCanvas, x0: int, x1: int, y_top: int, y_bot: int, *, seed: int = 1) -> None:
    """Sculpt a 3/4 mossy forest floor & slate ledge base with clear 40% lit top plane."""
    w = x1 - x0
    mid_y = y_top + max(5, int((y_bot - y_top) * 0.46))
    for y in range(y_top, y_bot):
        t_row = (y - y_top) / max(1.0, float(y_bot - 1 - y_top))
        inset = int(round((1.0 - math.sin(math.pi * min(1.0, 0.15 + t_row * 0.85))) * 6))
        for x in range(max(1, x0 + inset), min(cv.w - 1, x1 - inset)):
            wave = int(round(1.5 * math.sin((x + seed * 5) * 0.15)))
            if y < y_top + 1 + max(0, wave) or y > y_bot - 1 + min(0, wave):
                continue
            lip_y = mid_y + wave // 2
            if y < lip_y:
                m, bt = tex_cluster(x, y, "moss", 3 if x < x0 + w * 0.65 else 2, s=seed + 3, scale=3, amt=0.34)
                if y <= y_top + 2 + max(0, wave) and (x // 4 + seed) % 3 != 0:
                    bt = min(4, bt + 1)
                cv.P(x, y, m, bt)
            elif y == lip_y:
                use_st = (x // 5 + seed) % 3 == 0
                cv.P(x, y, "stone" if use_st else "moss", 4)
            else:
                use_st = (x // 6 + seed) % 2 == 0
                mat = "stone" if use_st else "wood"
                m, bt = tex_cluster(x, y, mat, 2 if x < x0 + w * 0.55 else 1, s=seed + 9, scale=3, amt=0.30)
                if y >= y_bot - 2:
                    bt = max(0, bt - 1)
                cv.P(x, y, m, bt)

    for sx, sy, sw in ((x0 + 7, mid_y, 11), (x0 + w // 2 - 6, mid_y + 1, 13), (x1 - 18, mid_y, 11)):
        cv.box3(sx, sy, sw, 3, 2, "stone", tt=4, ft=2, back=False, grain=True, seed=seed + sx)


def paint_gnarled_trunk(
    cv: MaterialCanvas,
    cx: int,
    y_top: int,
    y_bot: int,
    *,
    w_top: int = 7,
    w_bot: int = 12,
    lean: float = 0.0,
    bark: str = "wood",
    seed: int = 0,
) -> None:
    """Sculpt a 3/4 gnarled trunk with flared buttress roots gripping the berm & glowing mana rift."""
    h = max(4, y_bot - y_top)
    n_bark = cv.ramp_len(bark)
    for dy in range(h + 1):
        py = y_top + dy
        t = dy / float(h)
        half_w = 0.5 * w_top + 0.5 * (t ** 2.2) * (w_bot - w_top + 3.0)
        rcx = cx + lean * (1.0 - t) * 5.0 + math.sin(t * 3.0 + seed) * 0.7
        xl, xr = int(round(rcx - half_w)), int(round(rcx + half_w))
        span = max(2, xr - xl + 1)
        for i, px in enumerate(range(xl, xr + 1)):
            nx = (i / max(1.0, float(span - 1))) * 2.0 - 1.0
            occ = -1 if t < 0.25 else 0
            fur = -1 if (h32((px - int(rcx) + 12) // 3, dy // 4, seed + 17) % 4 == 0 and abs(nx) < 0.7) else 0
            tone = (3 if nx < -0.6 else 4 if nx < -0.05 else 3 if nx < 0.4 else 2 if nx < 0.78 else 1) + occ + fur
            if nx >= 0.78 or (dy >= h - 1 and nx > -0.25):
                tone = 1
            cv.P(px, py, bark, max(0, min(n_bark - 2, tone)))

    # Grounded 3-4px buttress roots splaying across the mossy berm (no dangling legs below y_bot+1)
    for r_dx, side in ((-w_bot // 2 - 2, -1), (0, 0), (w_bot // 2 + 2, 1)):
        rx0 = cx + (-w_top // 3 if side < 0 else (w_top // 3 if side > 0 else 0))
        ry0, rx1, ry1 = y_bot - 4, cx + r_dx, y_bot
        steps = max(abs(rx1 - rx0), abs(ry1 - ry0), 1)
        for k in range(steps + 1):
            u = k / float(steps)
            px, py = int(round(rx0 + (rx1 - rx0) * u)), int(round(ry0 + (ry1 - ry0) * u))
            cv.R(px - 1, py, 3, 2, bark, 4 if side <= 0 else 3)
            cv.HL(px - 1, py + 2, 3, "darkwood", 1)

    # Glowing 2-3px cyan mana rift fissure splitting the bark
    for py in range(y_top + 3, y_bot - 1):
        u = (py - (y_top + 3)) / max(1.0, float(y_bot - 4 - y_top))
        vx = int(round(cx - 1 + lean * (1.0 - u) * 3.0 + math.sin(u * 4.0 + seed) * 1.0))
        cv.P(vx - 1, py, bark, 1)
        cv.P(vx, py, "glass", 6 if 0.2 < u < 0.82 else 5)
        cv.P(vx + 1, py, "glass", 4 if u < 0.75 else 3)
        if (py // 3 + seed) % 2 == 0:
            cv.P(vx + 2, py, "teal", 2)


def paint_crystal_prism(
    cv: MaterialCanvas, bx: int, by: int, tx: int, ty: int, *, width: int = 4, mat_shd: str = "blue"
) -> None:
    """Sculpt a chunky (3-5px) 3/4 cyan crystal prism with bright top-left bevel & sapphire shade."""
    dx, dy = tx - bx, ty - by
    length = max(1.0, math.hypot(dx, dy))
    nx, ny = -dy / length, dx / length
    if nx + ny > 0:
        nx, ny = -nx, -ny
    steps = int(math.ceil(length * 2.0))
    for s in range(steps + 1):
        u = s / float(steps)
        hw = max(1.0, 0.5 * width * (1.0 if u < 0.70 else max(0.32, (1.0 - u) / 0.30)))
        cx, cy = bx + dx * u, by + dy * u
        samples = max(3, int(math.ceil(hw * 3.0)))
        for k in range(samples + 1):
            off = -hw + 2.0 * hw * k / float(samples)
            px, py = int(round(cx + nx * off)), int(round(cy + ny * off))
            if u > 0.83:
                cv.P(px, py, "glass", 6 if off >= 0 else 5)
            elif off >= hw * 0.25:
                cv.P(px, py, "glass", 6 if u > 0.32 else 5)
            elif off >= -hw * 0.22:
                cv.P(px, py, "glass", 4 if u > 0.22 else 3)
            else:
                cv.P(px, py, mat_shd, 2 if u > 0.28 else 1)
    cv.HL(bx - width // 2, by + 1, width, "ink", 1)


def paint_bough(
    cv: MaterialCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    mat: str,
    *,
    hi_mat: str | None = None,
    bias: int = 0,
    open_tl: bool = True,
    cast_occ: bool = True,
    seed: int = 0,
) -> None:
    """Sculpt one bumpy 3D foliage bough cluster (3 sub-spheres) with 45-deg top-left clay volume."""
    n = cv.ramp_len(mat)
    hmat = hi_mat or mat
    hn = cv.ramp_len(hmat)
    subs = (
        (cx - rx * 0.36, cy + ry * 0.14, rx * 0.70, ry * 0.82),
        (cx + rx * 0.36, cy + ry * 0.18, rx * 0.68, ry * 0.82),
        (cx - rx * 0.05, cy - ry * 0.16, rx * 0.78, ry * 0.86),
    )
    pts: dict[tuple[int, int], tuple[float, float, float]] = {}
    for k, (sx, sy, srx, sry) in enumerate(subs):
        for y in range(int(sy - sry - 2), int(sy + sry + 3)):
            for x in range(int(sx - srx - 2), int(sx + srx + 3)):
                if not (0 <= x < cv.w and 0 <= y < cv.h):
                    continue
                dx, dy = (x + 0.5 - sx) / max(0.5, srx), (y + 0.5 - sy) / max(0.5, sry)
                ang = int((math.atan2(dy, dx) + math.pi) * 2.8)
                sc = 0.88 + 0.16 * ((h32(ang, k, seed + 23) % 3) / 2.0)
                d = (dx * dx + dy * dy) / (sc * sc)
                if d <= 1.0:
                    gdx, gdy = (x + 0.5 - cx) / max(1.0, rx), (y + 0.5 - cy) / max(1.0, ry)
                    pts[(x, y)] = (gdx, gdy, min(1.0, d))

    if cast_occ:
        for (x, y) in pts:
            for ox, oy in ((0, 2), (1, 2), (2, 1)):
                tx, ty = x + ox, y + oy
                if (tx, ty) not in pts and cv.on(tx, ty):
                    g = cv.get(tx, ty)
                    if g and g[0] in ("foliage", "teal", "green", "moss", "lawn", "midori"):
                        cv.P(tx, ty, g[0], max(0, min(g[1], 1)))

    for (x, y), (gdx, gdy, d) in pts.items():
        nz = math.sqrt(max(0.0, 1.0 - d * 0.85))
        cl = ((h32(x // 3, y // 2, seed + 7) % 5) - 2) * 0.10
        lit = (-0.58 * gdx - 0.78 * gdy) * 0.78 + nz * 0.30 + cl
        if lit > 0.62:
            cv.P(x, y, hmat, max(2, min(hn - 1, (n - 1) + bias)))
        elif lit > 0.24:
            cv.P(x, y, mat, max(2, min(n - 1, (n - 2) + bias)))
        elif lit > -0.14:
            cv.P(x, y, mat, max(1, min(n - 2, (n - 3) + bias)))
        elif lit > -0.48:
            cv.P(x, y, mat, max(1, min(n - 3, (n - 4) + bias)))
        else:
            cv.P(x, y, mat, max(0, min(n - 4, 1 + min(0, bias))))

    # Selective outlining: sunlit upper-left rim open (mid/lit), bottom-right overhang shaded (0..1)
    for (x, y), (gdx, gdy, _) in pts.items():
        up = (x, y - 1) not in pts
        dn = (x, y + 1) not in pts
        lf = (x - 1, y) not in pts
        rt = (x + 1, y) not in pts
        if not (up or dn or lf or rt):
            continue
        g = cv.get(x, y)
        if g is None:
            continue
        cm, ct = g
        cn = cv.ramp_len(cm)
        if dn or (rt and gdy > -0.05):
            cv.P(x, y, mat, min(ct, 0 if (dn and gdx > -0.1) else 1))
        elif rt or (lf and gdy > 0.35):
            cv.P(x, y, mat, min(ct, 2))
        elif open_tl and (up or lf):
            cv.P(x, y, cm, max(min(cn - 2, 3), min(ct, cn - 2)))


def paint_broadleaf_crown(
    cv: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    mat: str,
    *,
    hi_mat: str | None = None,
    lean: int = 0,
    seed: int = 0,
) -> None:
    """Sculpt a 7-bough multi-lobed 3D tree crown (like tree-keyaki & hg-mana-rift-tree-4x4)."""
    boughs = (
        (-0.52, 0.38, 0.52, 0.44, -1, False),  # lower-left skirt
        (0.54, 0.40, 0.54, 0.44, -1, False),   # lower-right shaded overhang
        (0.02, 0.48, 0.58, 0.44, -1, False),   # front-bottom belly bough
        (0.48, -0.04, 0.54, 0.46, 0, False),   # mid-right bough
        (-0.48, -0.08, 0.56, 0.48, 0, True),   # mid-left sunlit bough
        (0.14, -0.36, 0.52, 0.45, 0, True),    # upper-right crown lobe
        (-0.18, -0.46, 0.54, 0.46, 0, True),   # upper-left apex sunlit crown
    )
    for i, (ox, oy, srx, sry, bias, open_tl) in enumerate(boughs):
        shift = int(round(lean * (0.5 - oy)))
        paint_bough(
            cv,
            cx + ox * rx + shift,
            cy + oy * ry,
            max(4.5, rx * srx),
            max(3.8, ry * sry),
            mat,
            hi_mat=hi_mat if bias >= 0 else None,
            bias=bias,
            open_tl=open_tl,
            cast_occ=(i > 0),
            seed=seed + i * 13,
        )


def paint_pine_crown(cv: MaterialCanvas, cx: int, y_apex: int, tiers: list[tuple[int, int, int]], mat: str, *, lean: int = 0, seed: int = 0) -> None:
    """Sculpt stacked 3/4 prism-pine needle pads from bottom skirt up to sunlit apex."""
    n = len(tiers)
    for i in range(n - 1, -1, -1):
        dy, rx, ry = tiers[i]
        tcx = cx + int(round(lean * (1.0 - i / max(1.0, float(n - 1)))))
        paint_bough(
            cv, tcx, y_apex + dy, rx, ry, mat,
            bias=-1 if i == n - 1 else 0, open_tl=(i <= 2), cast_occ=True, seed=seed + i * 17,
        )


def build_grove_mana_triad(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-grove-mana-triad (80x64 = 5x4): 3-tree mana oak & prism pine copse + crystal base."""
    cv = MaterialCanvas(80, 64, ramps)
    paint_mossy_berm(cv, 6, 74, 47, 60, seed=11)

    # 1. Rear-center tall Mana Oak trunk, deep forest pocket, and 7-bough emerald crown
    paint_gnarled_trunk(cv, 44, 28, 54, w_top=8, w_bot=13, lean=0.2, bark="wood", seed=21)
    paint_bough(cv, 35, 28, 12, 8, "foliage", bias=-2, open_tl=False, cast_occ=False, seed=25)
    paint_bough(cv, 52, 29, 12, 8, "foliage", bias=-2, open_tl=False, cast_occ=False, seed=27)
    paint_broadleaf_crown(cv, 44, 17, 19, 14, "foliage", hi_mat="foliage", lean=1, seed=31)

    # 2. Front-left leaning Mana Oak trunk + deep inter-tree occlusion pocket + lush green/emerald crown
    paint_gnarled_trunk(cv, 21, 34, 57, w_top=6, w_bot=11, lean=-0.35, bark="cedar", seed=41)
    paint_bough(cv, 32, 26, 6.5, 8.5, "foliage", bias=-3, open_tl=False, cast_occ=False, seed=43)
    paint_broadleaf_crown(cv, 20, 25, 16, 13, "green", hi_mat="foliage", lean=-1, seed=47)

    # 3. Front-right Prism Pine trunk + 4 stacked 3/4 teal needle tiers
    paint_gnarled_trunk(cv, 61, 36, 57, w_top=5, w_bot=9, lean=0.25, bark="darkwood", seed=53)
    paint_pine_crown(cv, 61, 12, [(1, 6, 4), (8, 9, 5), (16, 12, 5), (23, 14, 6)], "teal", lean=2, seed=61)

    # 4. Cyan crystal clusters nestled in the mossy triad root hollow + mossy pads
    paint_crystal_prism(cv, 34, 56, 29, 45, width=4, mat_shd="blue")
    paint_crystal_prism(cv, 41, 56, 46, 46, width=4, mat_shd="teal")
    paint_crystal_prism(cv, 37, 57, 38, 42, width=5, mat_shd="blue")
    paint_crystal_prism(cv, 13, 55, 8, 47, width=3, mat_shd="blue")
    paint_crystal_prism(cv, 67, 55, 73, 47, width=4, mat_shd="teal")
    paint_bough(cv, 27, 56, 4.5, 2.3, "moss", bias=0, open_tl=True, cast_occ=False, seed=71)
    paint_bough(cv, 50, 56, 5.0, 2.4, "moss", bias=0, open_tl=True, cast_occ=False, seed=73)

    clean_isolated_specks(cv, passes=2)
    ground_contact_shadow(cv, 7, 73, y_min=49)
    return cv


def build_grove_rift_windbreak(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-grove-rift-windbreak (96x64 = 6x4): 4 staggered windbreak trees + protruding cyan shards."""
    cv = MaterialCanvas(96, 64, ramps)
    paint_mossy_berm(cv, 4, 92, 47, 60, seed=103)

    # 1. Rear-row staggered trees (Tree 1 @ x=16 teal pine, Tree 3 @ x=59 tall jade tree)
    paint_gnarled_trunk(cv, 16, 30, 54, w_top=5, w_bot=9, lean=0.5, bark="darkwood", seed=111)
    paint_gnarled_trunk(cv, 59, 25, 54, w_top=7, w_bot=12, lean=0.55, bark="wood", seed=121)
    for sx in (27, 49, 61, 70):
        paint_bough(cv, sx, 28, 9.5, 7.5, "foliage", bias=-2, open_tl=False, cast_occ=False, seed=120 + sx)
    paint_pine_crown(cv, 16, 9, [(1, 6, 4), (8, 9, 5), (15, 11, 5), (22, 13, 6)], "teal", lean=3, seed=131)
    paint_broadleaf_crown(cv, 60, 17, 16, 13, "green", hi_mat="foliage", lean=2, seed=141)

    # 2. Front-row staggered trees (Tree 2 @ x=37 mana oak, Tree 4 @ x=78 teal-mint dungeon tree)
    paint_gnarled_trunk(cv, 37, 35, 57, w_top=7, w_bot=12, lean=0.45, bark="wood", seed=151)
    paint_gnarled_trunk(cv, 78, 36, 57, w_top=6, w_bot=11, lean=0.5, bark="cedar", seed=161)

    # Protruding cyan mana shards jutting diagonally from trunks & root fissures
    paint_crystal_prism(cv, 11, 55, 5, 45, width=4, mat_shd="blue")
    paint_crystal_prism(cv, 26, 56, 21, 46, width=4, mat_shd="teal")
    paint_crystal_prism(cv, 41, 48, 48, 41, width=4, mat_shd="blue")
    paint_crystal_prism(cv, 49, 56, 46, 45, width=4, mat_shd="blue")
    paint_crystal_prism(cv, 52, 57, 56, 43, width=5, mat_shd="teal")
    paint_crystal_prism(cv, 81, 48, 90, 41, width=4, mat_shd="blue")
    paint_crystal_prism(cv, 82, 54, 91, 49, width=4, mat_shd="teal")

    paint_broadleaf_crown(cv, 37, 25, 16, 12, "foliage", hi_mat="foliage", lean=2, seed=171)
    paint_broadleaf_crown(cv, 79, 26, 15, 12, "teal", hi_mat="teal", lean=2, seed=181)

    for mx in (20, 65, 72):
        paint_bough(cv, mx, 56, 4.4, 2.2, "moss", bias=0, open_tl=True, cast_occ=False, seed=190 + mx)

    clean_isolated_specks(cv, passes=2)
    ground_contact_shadow(cv, 5, 91, y_min=49)
    return cv


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "hg-w05-grove-mana-triad": build_grove_mana_triad,
        "hg-w05-grove-rift-windbreak": build_grove_rift_windbreak,
    }
    for sprite_id in TARGETS:
        cv = builders[sprite_id](ramps)
        cv.save(OUT_DIR / f"{sprite_id}.png")


if __name__ == "__main__":
    main()
