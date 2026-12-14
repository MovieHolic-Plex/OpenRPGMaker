#!/usr/bin/env python3
"""mu05_b06 generator — Murim Wuxia Living Forest Ecosystem (5 sprites, OPRN v5 + Derek Yu v3.1).

Targets:
  - mu-w05-rock-sword-mound (48x48, 3x3, formClass=B): 3/4 mossy boulder pierced by two rusted ancient iron longswords w/ red tassel
  - mu-w05-log-mossy-bamboo (48x32, 3x2, formClass=B): Fallen 3/4 hollow timber log crossed by broken green bamboo culms & shelf fungi
  - mu-w05-stump-sword-cut (32x32, 2x2, formClass=B): 3/4 wide tree stump cleanly sliced diagonally by a sword strike w/ heartwood rings
  - mu-w05-stump-lingzhi (32x32, 2x2, formClass=B): 3/4 rotting darkwood stump sprouting glossy crimson-and-gold Lingzhi mushrooms
  - mu-w05-water-spring-bamboo (48x48, 3x3, formClass=B): 3/4 mossy rock basin fed by tilted bamboo spout spilling sparkling blue water
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/murim-wuxia.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
TARGETS = (
    "mu-w05-rock-sword-mound",
    "mu-w05-log-mossy-bamboo",
    "mu-w05-stump-sword-cut",
    "mu-w05-stump-lingzhi",
    "mu-w05-water-spring-bamboo",
)


def paint_moss_cushion(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, seed: int = 1, bright: bool = True) -> None:
    """Sculpt a stepped multi-tone 3/4 emerald moss cushion with top-left catchlight & overhang crease."""
    for dy in range(h):
        in_l = 1 if (dy in (0, h - 1) and w >= 5) else 0
        in_r = 1 if (dy == 0 and w >= 5) else (1 if dy == h - 1 and w >= 6 else 0)
        rw = max(2, w - in_l - in_r)
        for dx in range(rw):
            px, py = x + in_l + dx, y + dy
            fx = dx / max(1, rw - 1)
            if dy == h - 1 and fx > 0.28:
                c.P(px, py, "foliage", 1)
            elif dy == 0 and fx < 0.58 and bright:
                c.P(px, py, "moss", 5 if fx < 0.32 else 4)
            elif fx > 0.78 and dy >= 1:
                c.P(px, py, "foliage", 2)
            else:
                mat = "moss" if ((px // 3 + py // 2 + seed) % 3 != 0) else "foliage"
                base = 4 if (mat == "moss" and fx < 0.55) else 3
                _, t = tex_cluster(px, py, mat, base, s=seed, scale=3, amt=0.28)
                c.P(px, py, mat, t)


def rock_lobe_34(
    c: MaterialCanvas,
    top_pts: list[tuple[float, float]],
    front_h: int,
    *,
    top_mat: str = "stone",
    front_mat: str = "kawara",
    top_t: int = 5,
    front_t: int = 3,
    seed: int = 7,
) -> None:
    """Sculpt a 3/4 faceted Jianghu boulder lobe with clear horizontal top plane, 1px bevel, and striated cliff face."""
    xs = [int(round(p[0])) for p in top_pts]
    x_min, x_max = min(xs), max(xs)
    w_span = max(1, x_max - x_min)

    tmp = MaterialCanvas(c.w, c.h, {"m": [(40, 40, 50), (90, 90, 100)]})
    tmp.poly(top_pts, lambda x, y: ("m", 1))
    mask: set[tuple[int, int]] = set()
    col_top: dict[int, int] = {}
    col_bot: dict[int, int] = {}
    for y in range(c.h):
        for x in range(c.w):
            if tmp.on(x, y):
                mask.add((x, y))
                col_top[x] = min(y, col_top.get(x, y))
                col_bot[x] = max(y, col_bot.get(x, y))

    fn_max = c.ramp_len(front_mat) - 1
    for x, yb in sorted(col_bot.items()):
        nx = (x - x_min) / float(w_span)
        rag = ((x // 4 + seed) % 3) - 1
        fh = max(2, front_h + rag - (1 if nx > 0.80 else 0))
        base_ft = front_t + (1 if nx < 0.30 else 0 if nx < 0.68 else -1)
        for dy in range(1, fh + 1):
            py = yb + dy
            if dy == 1:
                t = max(1, base_ft - 1)
            elif dy == fh:
                t = max(0, base_ft - 2)
            else:
                _, ct = tex_cluster(x, py, front_mat, base_ft, s=seed + 23, scale=3, amt=0.34)
                t = ct
            c.P(x, py, front_mat, max(0, min(fn_max, t)))

    tn_max = c.ramp_len(top_mat) - 1
    for x, y in mask:
        nx = (x - x_min) / float(w_span)
        if y == col_bot[x] and nx < 0.84:
            t = min(tn_max, top_t + 1)
        elif y == col_top[x] and nx > 0.42:
            t = max(2, top_t - 1)
        else:
            _, ct = tex_cluster(x, y, top_mat, top_t, s=seed + 11, scale=3, amt=0.32)
            t = ct - (1 if nx > 0.74 else 0)
        c.P(x, y, top_mat, max(2, min(tn_max, t)))


def grounded_shadow(c: MaterialCanvas, spans: list[tuple[int, int, int]]) -> None:
    """Paint an organic 2-tone 2px grounded contact shadow (avoids large flat single-color bars)."""
    for x0, y0, w in spans:
        for dy in range(2):
            ins = 1 if (dy == 1 and w >= 5) else 0
            for dx in range(ins, max(ins, w - ins)):
                px, py = x0 + dx, y0 + dy
                if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                    edge = dx < ins + 2 or dx >= w - ins - 2 or dy == 1
                    mat, tone = ("pavement", 0) if (edge and (dx // 3 + dy) % 2 == 0) else ("ink", 1 if edge else 0)
                    c.P(px, py, mat, tone)


def cleanup_and_selout(c: MaterialCanvas, *, keep_mats: set[str] | None = None) -> None:
    """Merge isolated 1px orphan confetti, then apply Derek Yu v3.1 45-deg directional sel-out."""
    protected = {"ink", "red", "pink", "orange", "cream", "blue", "glass", "coolwhite"} | (keep_mats or set())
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
    foliage_mats = {"foliage", "green", "moss", "midori", "teal"}
    for y in range(c.h):
        for x in range(c.w):
            cell = snap[y][x]
            if cell is None or cell[0] in ("ink", "pavement"):
                continue
            mat, tone = cell
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            if mat in ("cream", "pink", "red", "orange", "steel", "cha") and up_e:
                continue
            if mat in foliage_mats:
                if dn_e or (rt_e and not up_e and y > c.h * 0.45):
                    c.P(x, y, mat, min(tone, 1))
                elif up_e and x < c.w * 0.68:
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, 3)))
            else:
                if dn_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 2))


def build_sword_mound(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-rock-sword-mound (48x48): 3/4 mossy boulder pierced by two rusted ancient iron longswords w/ faded red tassel."""
    c = MaterialCanvas(48, 48, ramps)

    # 1. Multi-tiered 3/4 crag sword-tomb boulder (검총 바위, broad horizontal rock shelves + stepped flanks)
    rock_lobe_34(
        c,
        [(25, 19), (41, 18), (44, 24), (39, 28), (24, 27)],
        13,
        top_mat="kawara",
        front_mat="ibushi",
        top_t=5,
        front_t=2,
        seed=17,
    )
    rock_lobe_34(
        c,
        [(6, 17), (26, 15), (32, 21), (28, 27), (12, 28), (4, 23)],
        15,
        top_mat="stone",
        front_mat="kawara",
        top_t=5,
        front_t=3,
        seed=29,
    )
    rock_lobe_34(
        c,
        [(4, 29), (17, 28), (21, 33), (15, 36), (3, 34)],
        8,
        top_mat="stone",
        front_mat="kawara",
        top_t=5,
        front_t=3,
        seed=41,
    )
    rock_lobe_34(
        c,
        [(18, 31), (36, 30), (39, 35), (33, 38), (17, 37)],
        6,
        top_mat="stone",
        front_mat="rooftile",
        top_t=5,
        front_t=3,
        seed=53,
    )

    # Chiseled rock cleft fissures & dark sword-impact sockets on the 3/4 horizontal top shelves
    c.R(15, 19, 7, 3, "kawara", 0)
    c.HL(15, 22, 7, "stone", 6)
    c.R(31, 21, 6, 3, "ibushi", 0)
    c.HL(31, 24, 6, "kawara", 6)
    c.R(23, 28, 2, 13, "kawara", 1)

    # Velvet emerald moss cushions blanketing rock shoulders & base
    paint_moss_cushion(c, 6, 16, 9, 5, seed=61, bright=True)
    paint_moss_cushion(c, 22, 16, 8, 4, seed=62, bright=True)
    paint_moss_cushion(c, 35, 19, 8, 4, seed=63, bright=False)
    paint_moss_cushion(c, 5, 29, 9, 4, seed=64, bright=True)
    paint_moss_cushion(c, 25, 32, 10, 4, seed=65, bright=True)

    # 2. Sword 1 (Hero tall ancient Wuxia jian longsword plunged slightly tilted into upper-left shelf, y=2..21)
    # Wrapped darkwood grip (y=3..7) + bronze pommel ring (y=1..2)
    c.R(15, 1, 4, 2, "cha", 6)
    c.P(15, 1, "orange", 5)
    for dy in range(5):
        gx = 15 + (dy // 3)
        c.P(gx, 3 + dy, "wood", 5 if dy % 2 == 0 else 3)
        c.P(gx + 1, 3 + dy, "darkwood", 3 if dy % 2 == 0 else 1)
        c.P(gx + 2, 3 + dy, "darkwood", 1)
    # Faded crimson Wuxia silk tassel streaming left-downward from the pommel ring (x=8..15, y=2..12)
    tassel_pts = [(14, 2), (12, 3), (10, 5), (9, 8), (8, 11)]
    for idx, (tx, ty) in enumerate(tassel_pts):
        c.R(tx, ty, 2, 2, "red", 4 if idx < 2 else 3)
        if idx >= 2:
            c.P(tx + 2, ty + 1, "maple", 2)
    c.R(7, 10, 3, 3, "red", 3)
    c.P(7, 10, "pink", 4)
    c.R(8, 12, 3, 2, "maple", 1)

    # Winged ancient bronze crossguard (y=8..9, x=13..22)
    c.HL(13, 8, 9, "cha", 6)
    c.HL(14, 9, 8, "cha", 3)
    c.R(16, 8, 3, 2, "orange", 4)

    # Rusted broad iron jian blade (y=10..20, 4px wide: sunlit steel left bevel, rusted brick/cha fuller, dark steel right)
    for dy in range(11):
        bx = 16 + (dy // 5)
        py = 10 + dy
        rust = (dy // 2) % 3 == 1
        c.P(bx, py, "steel", 6 if dy < 7 else 5)
        c.P(bx + 1, py, "brick" if rust else "steel", 4 if rust else 4)
        c.P(bx + 2, py, "cha" if rust else "steel", 3 if rust else 2)
        c.P(bx + 3, py, "steel", 1)

    # 3. Sword 2 (Second shorter rusted broadsword driven diagonally from upper-right into right terrace, y=7..22)
    # Pommel & grip (x=37..40, y=7..11)
    c.R(38, 6, 3, 2, "cha", 5)
    for dy in range(4):
        gx = 37 - (dy // 2)
        c.R(gx, 8 + dy, 3, 1, "darkwood", 3 if dy % 2 == 0 else 1)
        c.P(gx, 8 + dy, "wood", 4)
    # Tilted iron crossguard (x=33..39, y=12..13)
    c.HL(33, 12, 7, "cha", 5)
    c.HL(33, 13, 6, "cha", 2)
    # Rusted diagonal iron blade (y=14..22, angling down-left into socket at x=32..35)
    for dy in range(9):
        bx = 34 - (dy // 3)
        py = 14 + dy
        rust = (dy // 2) % 2 == 0
        c.P(bx, py, "steel", 5)
        c.P(bx + 1, py, "brick" if rust else "steel", 3)
        c.P(bx + 2, py, "cha" if rust else "steel", 2)
        c.P(bx + 3, py, "steel", 1)

    cleanup_and_selout(c, keep_mats={"steel", "cha", "brick"})
    grounded_shadow(c, [(3, 42, 16), (17, 43, 22), (37, 41, 7)])
    return c


def draw_bamboo_culm(
    c: MaterialCanvas,
    pts: list[tuple[int, int]],
    *,
    thick: int = 3,
    node_step: int = 6,
) -> None:
    """Paint a 3/4 jointed jade-green broken bamboo culm with sunlit top rib & pale nodal rings."""
    dist = 0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        steps = max(1, max(abs(x1 - x0), abs(y1 - y0)))
        horiz = abs(x1 - x0) >= abs(y1 - y0)
        for k in range(steps + 1):
            px = int(round(x0 + (x1 - x0) * k / steps))
            py = int(round(y0 + (y1 - y0) * k / steps))
            is_node = (dist % node_step) == 0 and dist > 0
            for o in range(thick):
                rx = px + (0 if horiz else o)
                ry = py + (o if horiz else 0)
                if is_node:
                    c.P(rx, ry, "moss" if o == 0 else "foliage", 5 if o == 0 else 2)
                elif o == 0:
                    c.P(rx, ry, "green", 5)
                elif o == 1 and thick >= 3:
                    c.P(rx, ry, "foliage", 4)
                else:
                    c.P(rx, ry, "foliage", 1)
            dist += 1


def build_log_mossy_bamboo(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-log-mossy-bamboo (48x32): Fallen 3/4 hollow timber log crossed by broken green bamboo culms & shelf fungi."""
    c = MaterialCanvas(48, 32, ramps)

    # 1. Rear broken bamboo culm passing behind the fallen timber log (staggered 3/4 depth)
    draw_bamboo_culm(c, [(15, 5), (24, 11), (35, 19), (44, 25)], thick=3, node_step=6)
    # Small jade bamboo leaf cluster on rear culm tip
    c.R(12, 3, 5, 2, "green", 5)
    c.R(10, 5, 5, 2, "foliage", 4)
    c.R(14, 6, 4, 2, "foliage", 2)

    # 2. Heavy fallen 3/4 hollow timber log body (x=5..43, y=11..26 — clear 3/4 top cylinder spine + shaded front belly)
    for y in range(11, 27):
        for x in range(7, 43):
            # Slight organic taper and jagged weathered right end
            if x >= 40 and (y <= 12 or y >= 25):
                continue
            if y == 26 and (x < 10 or x > 39):
                continue
            plate = ((x // 4) + (y // 2)) % 3
            if y <= 13:
                mat = "cedar" if (y == 12 and plate != 2 and x < 34) else "wood"
                t = 5 if (y <= 12 and plate != 1) else (4 if plate != 2 else 3)
            elif y <= 16:
                mat, t = "wood", (4 if plate == 0 else 3)
            elif y <= 20:
                mat, t = "wood", (3 if plate == 1 else 2)
            elif y <= 23:
                mat, t = "darkwood", (3 if plate == 0 else (1 if plate == 2 else 2))
            else:
                mat, t = "darkwood", (2 if (y == 24 and plate == 0) else (1 if y == 24 or plate == 1 else 0))
            c.P(x, y, mat, t)

    # Deep bark furrows along the log cylinder (chunky 2px horizontal/diagonal seams)
    c.R(16, 18, 9, 2, "darkwood", 1)
    c.R(29, 20, 9, 2, "darkwood", 0)
    c.HL(15, 17, 8, "cedar", 4)

    # 3. Visible 3/4 elliptical hollowed cut end-cap on the left (x=3..10, y=12..25 — bright heartwood rim + dark hollow cavity!)
    for y in range(12, 26):
        for x in range(3, 11):
            dx, dy = (x - 6.5) / 3.6, (y - 18.5) / 6.8
            d2 = dx * dx + dy * dy
            if d2 > 1.04:
                continue
            if d2 < 0.44:
                # Deep hollow log interior with subtle lower inner wood floor
                c.P(x, y, "ink" if y < 20 else "darkwood", 0 if y < 19 else 2)
            elif d2 < 0.80:
                c.P(x, y, "cedar" if (x <= 7 and y <= 20) else "floorwood", 5 if y <= 16 else 4)
            else:
                c.P(x, y, "wood", 4 if y <= 16 else 1)

    # 4. Lush emerald moss blankets draping the 3/4 top spine of the log
    paint_moss_cushion(c, 9, 10, 13, 5, seed=71, bright=True)
    paint_moss_cushion(c, 28, 11, 11, 5, seed=72, bright=True)
    paint_moss_cushion(c, 13, 23, 8, 4, seed=73, bright=False)

    # 5. Second broken green bamboo culm crossing OVER the log top + splintered hollow bamboo tip & leaf sprig
    c.HL(19, 15, 13, "darkwood", 0)  # cast shadow of bamboo across log
    draw_bamboo_culm(c, [(17, 25), (23, 18), (30, 11), (38, 5)], thick=3, node_step=5)
    # Pale hollow cut end on upper-right bamboo tip + vibrant jade leaf tufts
    c.R(38, 4, 2, 2, "cream", 5)
    c.R(34, 3, 4, 2, "green", 5)
    c.R(39, 7, 5, 2, "foliage", 5)
    c.R(38, 9, 4, 2, "foliage", 2)
    c.R(14, 24, 4, 3, "green", 4)

    # 6. Tiered golden-amber bracket shelf fungi sprouting on the shaded front bark (x=21..36, y=18..25)
    for fx, fy, fw in ((22, 18, 6), (25, 21, 5), (33, 19, 6)):
        c.HL(fx + 1, fy, fw - 2, "cream", 5)
        c.HL(fx, fy + 1, fw, "orange", 5)
        c.HL(fx, fy + 2, fw, "cha", 5)
        c.HL(fx + 1, fy + 3, fw - 2, "wood", 0)

    cleanup_and_selout(c)
    grounded_shadow(c, [(4, 27, 40)])
    return c


def build_stump_sword_cut(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-stump-sword-cut (32x32): 3/4 wide tree stump cleanly sliced diagonally by a sword strike, revealing heartwood rings."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Wide gnarled 3/4 ancient tree stump bark cylinder & flared root buttresses (x=3..29, y=11..28)
    for y in range(11, 28):
        # Diagonal sword-cleaved upper edge: higher on left (y=9), cleanly sliced down-right (y=14)!
        cut_y = 9 + ((16 * 5) // 20)
        flare = max(0, (y - 19) * 3 // 4)
        x0, x1 = max(2, 6 - flare), min(29, 25 + flare)
        for x in range(x0, x1 + 1):
            diag_top = 8 + ((x - 5) * 6) // 20
            if y < diag_top:
                continue
            if y == 27 and (x in (11, 12, 19, 20)):
                continue  # organic root-arch notches
            fx = (x - x0) / max(1, x1 - x0)
            ridge = (x // 2 + y // 4) % 4
            if fx < 0.24:
                c.P(x, y, "cedar" if ridge == 0 else "wood", 5 if fx < 0.14 else 4)
            elif fx < 0.56:
                c.P(x, y, "wood", 4 if ridge in (0, 1) else 3)
            elif fx < 0.80:
                c.P(x, y, "wood", 2 if ridge != 3 else 1)
            else:
                c.P(x, y, "darkwood", 2 if (ridge == 0 and y < 23) else (1 if (y < 24 and ridge != 2) else 0))
        _ = cut_y

    # Chunky 3D root toes extending forward-left & forward-right
    c.R(3, 25, 5, 3, "wood", 4)
    c.HL(3, 27, 5, "darkwood", 1)
    c.R(24, 25, 5, 3, "darkwood", 2)
    c.HL(24, 27, 5, "darkwood", 0)

    # 2. Razor-clean tilted 3/4 elliptical sword-sliced planar face (일검양단 절단면, tilted down-right!)
    # Center of tilted ellipse at (15.5, 11.5), tilted by slope +0.26 so it reads unmistakably diagonal!
    for y in range(4, 19):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.2
            y_center = 10.8 + (x - 15.5) * 0.26
            dy = (y - y_center) / 4.6
            d2 = dx * dx + dy * dy
            if d2 > 1.04:
                continue
            r = math.sqrt(d2)
            if r >= 0.88:
                # Outer bark bevel & razor-sharp sunlit front-left sword-cut edge!
                if dy > 0.15 and dx < 0.65:
                    c.P(x, y, "cream", 6)
                else:
                    c.P(x, y, "wood", 4 if dx < 0 else 2)
            else:
                # Concentric golden-cream & warm cedar heartwood growth rings!
                ring = int(round(r * 5.2))
                if ring == 0:
                    c.P(x, y, "floorwood", 3)  # central pith core
                elif ring % 2 == 1:
                    c.P(x, y, "cream" if dx < 0.25 else "cedar", 6 if dx < 0.0 else 5)
                else:
                    c.P(x, y, "cha" if dx < 0.35 else "floorwood", 6 if dx < 0.0 else 4)

    # Crisp diagonal sword-qi step scar across the cut plane (1px bright catchlight + 1px warm shadow seam)
    for x in range(8, 24):
        sy = 9 + ((x - 8) * 4) // 15
        c.P(x, sy, "floorwood", 2)
        c.P(x, sy + 1, "cream", 6)
    # 1px dark overhang lip directly under the front-right sliced rim so the planar tilt pops in 3D
    for x in range(9, 25):
        ly = int(round(10.8 + (x - 15.5) * 0.26 + 4.8 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 10.2) ** 2))))
        if c.on(x, ly):
            c.P(x, ly, "darkwood", 1)

    # 3. Emerald forest moss cushions & fallen wood chip at root base
    paint_moss_cushion(c, 4, 21, 7, 5, seed=31, bright=True)
    paint_moss_cushion(c, 19, 23, 7, 4, seed=32, bright=False)
    c.R(12, 26, 4, 2, "cedar", 5)  # freshly cleaved pale wood splinter chip on ground!

    cleanup_and_selout(c)
    grounded_shadow(c, [(3, 28, 26)])
    return c


def stamp_lingzhi_fan(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, stem_dx: int = 0) -> None:
    """Sculpt a 3/4 glossy crimson-lacquer & golden-rimmed Lingzhi (영지버섯) kidney fan cap."""
    # Dark glossy lacquered stem below cap
    c.R(cx + stem_dx - 1, cy + ry, 3, 3, "brick", 1)
    c.P(cx + stem_dx - 1, cy + ry, "red", 2)
    # 3/4 layered concentric Lingzhi fan cap: bright golden-cream growing margin + crimson lacquer dome
    for dy in range(-ry, ry + 1):
        ny = dy / max(1.0, float(ry))
        span = int(round(rx * math.sqrt(max(0.0, 1.0 - ny * ny * 0.88))))
        if span < 1:
            continue
        for dx in range(-span, span + 1):
            # Subtle kidney notch near stem side
            if dy == ry and abs(dx - stem_dx) <= 1 and rx >= 4:
                continue
            r = math.hypot(dx / max(1.0, float(rx)), ny)
            px, py = cx + dx, cy + dy
            if r >= 0.78:
                # Iconic golden-yellow & cream outer Lingzhi margin!
                if dy < 0 and dx <= 1:
                    c.P(px, py, "orange", 5)
                elif dy <= 0:
                    c.P(px, py, "cha", 7)
                else:
                    c.P(px, py, "orange", 4 if dx < 0 else 3)
            elif r >= 0.48:
                c.P(px, py, "red", 4 if (dx <= 0 and dy <= 0) else 3)
            else:
                c.P(px, py, "red" if dx < 0 else "brick", 2 if dy >= 0 else 3)
    # Glossy lacquer specular highlight on upper-left dome (>=2px cluster)
    c.R(cx - max(1, rx // 2), cy - max(1, ry // 2), 2, 2, "pink", 5)
    # Under-cap dark shadow lip on bark
    c.HL(cx - rx + 1, cy + ry + 1, max(2, rx * 2 - 2), "darkwood", 0)


def build_stump_lingzhi(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-stump-lingzhi (32x32): 3/4 rotting darkwood stump sprouting glossy crimson-and-gold Lingzhi mushrooms."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Ancient rotting 3/4 darkwood stump occupying all four 16x16 quadrants (x=3..29, y=5..28)
    for y in range(7, 28):
        flare = max(0, (y - 18) * 3 // 4)
        x0, x1 = max(3, 7 - flare), min(28, 24 + flare)
        for x in range(x0, x1 + 1):
            # Jagged decayed upper bark rim notches
            if y == 7 and (x in (11, 12, 18, 19, 20)):
                continue
            if y == 27 and (x in (13, 14)):
                continue
            fx = (x - x0) / max(1, x1 - x0)
            rot = (x // 3 + y // 3) % 4
            if fx < 0.25:
                c.P(x, y, "wood", 4 if rot != 2 else 3)
            elif fx < 0.56:
                c.P(x, y, "darkwood" if rot == 1 else "wood", 4 if rot == 1 else 2)
            elif fx < 0.80:
                c.P(x, y, "darkwood", 2 if rot != 3 else 1)
            else:
                c.P(x, y, "darkwood", 1 if y < 24 else 0)

    # 2. 3/4 hollowed rotting top rim (y=5..13): weathered cedar sapwood ring around dark mossy humus hollow
    for y in range(5, 14):
        for x in range(7, 25):
            dx, dy = (x - 15.5) / 8.8, (y - 9.2) / 3.9
            d2 = dx * dx + dy * dy
            if d2 > 1.05:
                continue
            if d2 < 0.50:
                c.P(x, y, "darkwood" if y < 10 else "soil", 0 if y < 9 else 2)
            elif d2 < 0.84:
                c.P(x, y, "cedar" if dx < 0.3 else "floorwood", 4 if dy > 0 else 3)
            else:
                c.P(x, y, "wood", 4 if dx < 0 else 2)

    # Velvet damp moss cushions blanketing rotting rim & roots
    paint_moss_cushion(c, 6, 6, 8, 5, seed=81, bright=True)
    paint_moss_cushion(c, 19, 22, 8, 5, seed=82, bright=False)
    paint_moss_cushion(c, 4, 23, 7, 4, seed=83, bright=True)

    # 3. Four tiered glossy crimson-and-gold Lingzhi immortality mushrooms (영지버섯) sprouting from stump & hollow
    stamp_lingzhi_fan(c, 20, 7, 5, 3, stem_dx=-1)   # upper-right rim crown Lingzhi
    stamp_lingzhi_fan(c, 8, 15, 5, 3, stem_dx=1)    # mid-left bark shelf Lingzhi
    stamp_lingzhi_fan(c, 18, 16, 6, 3, stem_dx=-1)  # hero center-right large Lingzhi fan
    stamp_lingzhi_fan(c, 12, 22, 4, 2, stem_dx=1)   # lower-front young Lingzhi sprout

    cleanup_and_selout(c, keep_mats={"orange", "cha", "red", "pink"})
    grounded_shadow(c, [(3, 28, 26)])
    return c


def build_water_spring_bamboo(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-water-spring-bamboo (48x48): 3/4 mossy rock basin fed by tilted bamboo spout spilling sparkling blue water."""
    c = MaterialCanvas(48, 48, ramps)

    # 1. Elevated back-left 3/4 mossy cliff boulder supporting the bamboo aqueduct pipe (x=3..24, y=4..24)
    rock_lobe_34(
        c,
        [(5, 5), (17, 4), (23, 8), (20, 14), (8, 14), (3, 10)],
        12,
        top_mat="stone",
        front_mat="kawara",
        top_t=5,
        front_t=3,
        seed=141,
    )
    rock_lobe_34(
        c,
        [(23, 12), (38, 13), (43, 18), (38, 22), (24, 20)],
        10,
        top_mat="kawara",
        front_mat="ibushi",
        top_t=5,
        front_t=2,
        seed=147,
    )

    # 2. Sculpted 3/4 stone spring basin walls & recessed inner wet stone collar (x=6..44, y=19..42)
    rock_lobe_34(
        c,
        [(4, 20), (13, 19), (15, 27), (10, 31), (3, 26)],
        11,
        top_mat="stone",
        front_mat="kawara",
        top_t=5,
        front_t=3,
        seed=153,
    )
    rock_lobe_34(
        c,
        [(36, 19), (44, 20), (46, 27), (41, 31), (35, 26)],
        11,
        top_mat="kawara",
        front_mat="ibushi",
        top_t=4,
        front_t=2,
        seed=159,
    )
    # Dark wet inner basin back wall (3/4 inner depth thickness above water surface!)
    c.poly([(11, 19), (37, 20), (38, 25), (10, 25)], lambda x, y: ("rooftile", 1 if y > 22 else 2))
    c.HL(12, 19, 24, "stone", 5)

    # 3. Sparkling azure spring water pool inside the 3/4 stone basin (rich `blue` ramp pixels for animation hook!)
    water_poly = [(10, 23), (25, 22), (38, 24), (40, 31), (35, 37), (22, 38), (11, 36), (8, 29)]
    c.poly(
        water_poly,
        lambda x, y: (
            "blue",
            2 if y < 25 else (3 if (x > 33 or y > 35) else (5 if (17 <= x <= 28 and 26 <= y <= 32) else 4)),
        ),
    )
    # Concentric sparkling splash ripples around plunge zone (x=21..29, y=25..32) using blue 4..5 + glass 5..6 + coolwhite 5
    c.R(18, 26, 13, 6, "blue", 4)
    c.R(20, 27, 9, 4, "blue", 5)
    c.R(21, 27, 7, 3, "glass", 6)
    c.R(22, 28, 4, 2, "coolwhite", 5)
    c.HL(14, 32, 6, "blue", 5)
    c.HL(29, 32, 6, "glass", 5)
    c.HL(13, 24, 8, "blue", 5)

    # 4. Foreground 3/4 stone basin rim boulders (overlapping lower edge of water pool with clear horizontal top planes!)
    rock_lobe_34(
        c,
        [(5, 31), (15, 32), (17, 36), (13, 39), (4, 36)],
        6,
        top_mat="stone",
        front_mat="kawara",
        top_t=5,
        front_t=3,
        seed=163,
    )
    rock_lobe_34(
        c,
        [(15, 35), (31, 35), (33, 38), (29, 40), (14, 39)],
        5,
        top_mat="stone",
        front_mat="kawara",
        top_t=5,
        front_t=3,
        seed=169,
    )
    rock_lobe_34(
        c,
        [(30, 32), (41, 31), (44, 35), (39, 38), (29, 37)],
        6,
        top_mat="kawara",
        front_mat="ibushi",
        top_t=4,
        front_t=2,
        seed=173,
    )

    # 5. Wooden Y-fork rest & tilted jointed jade-green bamboo water spout + pouring blue water stream!
    # Crossed wooden support post holding bamboo pipe at (16, 12..19)
    c.R(15, 13, 3, 7, "wood", 3)
    c.VL(15, 13, 7, "cedar", 5)
    # Tilted 4px-thick jointed green bamboo spout pipe from (6, 8) down-right to (23, 17)
    draw_bamboo_culm(c, [(6, 7), (14, 11), (23, 16)], thick=4, node_step=5)
    # Open diagonal cut bamboo spout mouth at (22..24, 16..18)
    c.R(22, 16, 3, 3, "cedar", 5)
    c.P(23, 17, "blue", 4)

    # Pouring sparkling blue spring water column plunging from spout mouth (23, 18) into basin splash (23, 28)!
    for py in range(18, 29):
        w_str = 3 if py < 25 else 4
        c.P(22, py, "coolwhite" if py % 3 != 2 else "glass", 5 if py % 3 != 2 else 6)
        c.P(23, py, "blue", 5 if py % 2 == 0 else 4)
        c.P(24, py, "blue", 3)
        if w_str == 4:
            c.P(25, py, "glass", 5)

    # 6. Lush emerald moss cushions & bamboo leaf sprig crowning the rocks
    paint_moss_cushion(c, 6, 4, 11, 4, seed=181, bright=True)
    paint_moss_cushion(c, 27, 13, 10, 4, seed=182, bright=True)
    paint_moss_cushion(c, 5, 31, 8, 4, seed=183, bright=True)
    paint_moss_cushion(c, 33, 32, 8, 4, seed=184, bright=False)
    # Small bamboo leaf tuft beside upper pipe
    c.R(9, 4, 4, 2, "green", 5)
    c.R(12, 6, 4, 2, "foliage", 4)

    cleanup_and_selout(c, keep_mats={"blue", "glass", "coolwhite"})
    grounded_shadow(c, [(4, 42, 12), (14, 44, 19), (32, 42, 11)])
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    builders = {
        "mu-w05-rock-sword-mound": build_sword_mound,
        "mu-w05-log-mossy-bamboo": build_log_mossy_bamboo,
        "mu-w05-stump-sword-cut": build_stump_sword_cut,
        "mu-w05-stump-lingzhi": build_stump_lingzhi,
        "mu-w05-water-spring-bamboo": build_water_spring_bamboo,
    }
    for sprite_id in TARGETS:
        canvas = builders[sprite_id](ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
