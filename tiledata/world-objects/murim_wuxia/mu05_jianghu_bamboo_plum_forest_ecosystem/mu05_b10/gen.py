#!/usr/bin/env python3
"""mu05_b10 generator — Murim Wuxia Sibling Variants (8 sprites, -v2/-v3, OPRN v5 + Derek Yu v3.1).

Targets (distinct non-mirrored 3/4 geometry + strict basePng 16x16 cell mask enforcement):
  - mu-w05-rock-taihu-moss-v2 / -v3 (48x48, 3x3, formClass=B) -> base mu05_b05/pieces/mu-w05-rock-taihu-moss.png
  - mu-w05-stump-lingzhi-v2 / -v3 (32x32, 2x2, formClass=B) -> base mu05_b06/pieces/mu-w05-stump-lingzhi.png
  - mu-w05-flora-plum-petal-mat-v2 / -v3 (32x32, 2x2, formClass=C, decal=True) -> base mu05_b08/pieces/mu-w05-flora-plum-petal-mat.png
  - mu-w05-water-petal-puddle-v2 / -v3 (32x32, 2x2, formClass=C, decal=True) -> base mu05_b08/pieces/mu-w05-water-petal-puddle.png
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/murim-wuxia.json"
ECOSYSTEM_DIR = Path(__file__).resolve().parent.parent
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def enforce_base_cell_mask(c: MaterialCanvas, base_rel: str) -> None:
    """Clear any 16x16 cell where basePng has alpha.max() == 0, and verify occupied 16x16 cells match."""
    base_path = ECOSYSTEM_DIR / base_rel
    with Image.open(base_path) as im:
        rgba = im.convert("RGBA")
        assert (rgba.width, rgba.height) == (c.w, c.h), f"Size mismatch vs {base_rel}"
        alpha = rgba.getchannel("A")
        tw, th = c.w // 16, c.h // 16
        for cy in range(th):
            for cx in range(tw):
                box = (cx * 16, cy * 16, (cx + 1) * 16, (cy + 1) * 16)
                base_has = alpha.crop(box).getextrema()[1] > 0
                if not base_has:
                    c.R(cx * 16, cy * 16, 16, 16, None)
                else:
                    var_has = any(
                        c.on(x, y)
                        for y in range(cy * 16, (cy + 1) * 16)
                        for x in range(cx * 16, (cx + 1) * 16)
                    )
                    assert var_has, f"Occupied 16x16 cell ({cx},{cy}) in {base_rel} is empty in variant!"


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
            rt_e = x == c.w - 1 or snap[y + 1][x] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            if mat in ("cream", "pink", "red", "orange", "cha") and up_e:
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


# ═══════════════════════════════════════════════════════════════════════════
# 1. Taihu Moss Sibling Variants (-v2 & -v3, 48x48)
# ═══════════════════════════════════════════════════════════════════════════


def carve_taihu_window(c: MaterialCanvas, cx: float, cy: float, rx: float, ry: float) -> None:
    """Carve a true perforated Taihu stone window with lit 3/4 left inner jamb & sunlit bottom sill."""
    x0, x1 = int(cx - rx - 1), int(cx + rx + 1)
    y0, y1 = int(cy - ry - 1), int(cy + ry + 1)
    for py in range(y0, y1 + 1):
        ny = (py - cy) / ry
        for px in range(x0, x1 + 1):
            nx = (px - cx) / rx
            if nx * nx + ny * ny <= 0.96:
                c.P(px, py, None)
    # Lit 2px 3/4 left inner jamb thickness & top soffit lip
    for py in range(y0 + 1, y1):
        for px in range(x0, int(cx)):
            if not c.on(px + 1, py) and c.on(px - 1, py):
                c.P(px, py, "stone", 4)
                c.P(px + 1, py, "kawara", 3)
                break
    sill_x0 = int(cx - rx * 0.7)
    sill_w = max(3, int(rx * 1.4))
    c.HL(sill_x0, int(cy + ry), sill_w, "stone", 5)
    c.HL(sill_x0, int(cy + ry) + 1, sill_w, "kawara", 2)


def build_taihu_moss_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-rock-taihu-moss-v2 (48x48): Twin-windowed soaring left spire + stepped right Taihu terrace."""
    c = MaterialCanvas(48, 48, ramps)

    # Lower 3-lobe Taihu stone pedestal across all 3 bottom tiles
    rock_lobe_34(c, [(4, 30), (19, 29), (23, 34), (17, 38), (3, 36)], 6, top_mat="stone", front_mat="kawara", seed=211)
    rock_lobe_34(c, [(23, 27), (42, 26), (45, 32), (40, 37), (22, 35)], 8, top_mat="kawara", front_mat="ibushi", seed=217)
    rock_lobe_34(c, [(12, 34), (32, 34), (35, 38), (29, 40), (11, 39)], 5, top_mat="stone", front_mat="kawara", seed=223)

    # Mid-right terrace boulder & tall sculpted left-center scholar peak
    rock_lobe_34(c, [(22, 15), (41, 14), (44, 19), (39, 23), (21, 22)], 12, top_mat="stone", front_mat="kawara", seed=229)
    rock_lobe_34(c, [(5, 13), (24, 12), (28, 17), (23, 22), (4, 19)], 15, top_mat="stone", front_mat="kawara", seed=233)

    # Soaring upper-left Taihu scholar crown (x=6..33, y=3..14) + secondary right pinnacle (x=31..42, y=7..15)
    rock_lobe_34(c, [(31, 8), (41, 8), (43, 12), (38, 15), (30, 13)], 6, top_mat="kawara", front_mat="ibushi", seed=239)
    rock_lobe_34(c, [(7, 4), (22, 3), (31, 6), (29, 11), (18, 13), (6, 9)], 7, top_mat="stone", front_mat="kawara", seed=241)

    # Twin offset Taihu hollow perforations (upper-left-center eye + lower-right arch window!)
    carve_taihu_window(c, 19.5, 19.5, 3.6, 3.8)
    carve_taihu_window(c, 31.5, 27.5, 4.2, 4.2)

    # Eroded clefts & lush emerald moss blankets
    c.R(11, 22, 2, 10, "kawara", 1)
    paint_moss_cushion(c, 8, 3, 15, 6, seed=251, bright=True)
    paint_moss_cushion(c, 32, 8, 8, 4, seed=252, bright=True)
    paint_moss_cushion(c, 25, 14, 12, 5, seed=253, bright=True)
    paint_moss_cushion(c, 5, 30, 11, 4, seed=254, bright=True)
    paint_moss_cushion(c, 21, 34, 10, 4, seed=255, bright=False)
    # Fallen crimson plum petal cluster resting on right terrace
    c.R(36, 17, 3, 2, "pink", 5)
    c.P(38, 18, "red", 4)

    cleanup_and_selout(c)
    grounded_shadow(c, [(4, 42, 13), (12, 44, 23), (34, 42, 10)])
    return c


def build_taihu_moss_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-rock-taihu-moss-v3 (48x48): Cantilevered cloud-bridge Taihu boulder w/ wide left-center hollow arch."""
    c = MaterialCanvas(48, 48, ramps)

    # Grounded stepped Taihu base across bottom 3 tiles
    rock_lobe_34(c, [(4, 28), (16, 27), (19, 32), (14, 36), (3, 33)], 8, top_mat="stone", front_mat="kawara", seed=261)
    rock_lobe_34(c, [(25, 29), (42, 28), (45, 33), (39, 37), (24, 36)], 7, top_mat="kawara", front_mat="ibushi", seed=263)
    rock_lobe_34(c, [(11, 33), (31, 32), (34, 37), (28, 40), (10, 39)], 5, top_mat="stone", front_mat="kawara", seed=269)

    # Heavy right-center vertical column + left cloud-hook pier
    c.poly([(22, 15), (28, 14), (28, 33), (22, 32)], lambda x, y: ("kawara", 1 if y < 21 else 2))
    rock_lobe_34(c, [(26, 12), (43, 11), (45, 17), (41, 22), (27, 20)], 14, top_mat="stone", front_mat="kawara", seed=271)
    rock_lobe_34(c, [(4, 15), (15, 14), (17, 19), (13, 23), (3, 20)], 12, top_mat="stone", front_mat="kawara", seed=277)

    # Broad cantilevered cloud-head crown sweeping toward upper-right (x=9..43, y=3..15)
    c.poly([(14, 13), (30, 12), (29, 17), (15, 18)], lambda x, y: ("ibushi", 0 if y < 16 else 1))
    rock_lobe_34(
        c,
        [(11, 5), (27, 3), (41, 5), (43, 10), (35, 13), (18, 14), (8, 10)],
        6,
        top_mat="stone",
        front_mat="kawara",
        seed=281,
    )

    # Wide asymmetric hollow Taihu window shifted left-center + deep dimple pocket on right column
    carve_taihu_window(c, 19.5, 24.5, 4.8, 5.5)
    c.R(33, 20, 5, 6, "kawara", 1)
    c.R(34, 21, 3, 4, "ibushi", 0)
    c.HL(34, 26, 4, "stone", 5)

    # Lush emerald moss cushions & hanging moss vine
    paint_moss_cushion(c, 13, 4, 16, 5, seed=283, bright=True)
    paint_moss_cushion(c, 28, 4, 12, 5, seed=284, bright=True)
    paint_moss_cushion(c, 4, 14, 10, 5, seed=285, bright=True)
    paint_moss_cushion(c, 31, 12, 10, 4, seed=286, bright=False)
    paint_moss_cushion(c, 13, 33, 12, 4, seed=287, bright=True)
    c.R(17, 15, 2, 5, "foliage", 3)
    c.P(17, 15, "moss", 5)

    cleanup_and_selout(c)
    grounded_shadow(c, [(4, 41, 12), (11, 44, 23), (33, 42, 11)])
    return c


# ═══════════════════════════════════════════════════════════════════════════
# 2. Stump Lingzhi Sibling Variants (-v2 & -v3, 32x32)
# ═══════════════════════════════════════════════════════════════════════════


def stamp_lingzhi_fan(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, stem_dx: int = 0) -> None:
    """Sculpt a 3/4 glossy crimson-lacquer & golden-rimmed Lingzhi (영지버섯) kidney fan cap."""
    c.R(cx + stem_dx - 1, cy + ry, 3, 3, "brick", 1)
    c.P(cx + stem_dx - 1, cy + ry, "red", 2)
    for dy in range(-ry, ry + 1):
        ny = dy / max(1.0, float(ry))
        span = int(round(rx * math.sqrt(max(0.0, 1.0 - ny * ny * 0.88))))
        if span < 1:
            continue
        for dx in range(-span, span + 1):
            if dy == ry and abs(dx - stem_dx) <= 1 and rx >= 4:
                continue
            r = math.hypot(dx / max(1.0, float(rx)), ny)
            px, py = cx + dx, cy + dy
            if r >= 0.78:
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
    c.R(cx - max(1, rx // 2), cy - max(1, ry // 2), 2, 2, "pink", 5)
    c.HL(cx - rx + 1, cy + ry + 1, max(2, rx * 2 - 2), "darkwood", 0)


def build_stump_lingzhi_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-stump-lingzhi-v2 (32x32): Split V-cleft decaying darkwood stump w/ 5 spiral-staircase Lingzhi fans."""
    c = MaterialCanvas(32, 32, ramps)

    # Split twin-horn 3/4 rotting darkwood stump with front V-breach revealing mossy humus core
    for y in range(6, 28):
        flare = max(0, (y - 17) * 3 // 4)
        x0, x1 = max(2, 6 - flare), min(29, 25 + flare)
        for x in range(x0, x1 + 1):
            # Front V-cleft breach on upper rim (x=14..18, y=6..12)
            if y <= 11 and abs(x - 16) <= (12 - y) // 2:
                continue
            if y == 27 and x in (11, 12, 20, 21):
                continue
            fx = (x - x0) / max(1, x1 - x0)
            rot = (x // 3 + y // 3) % 4
            if fx < 0.26:
                c.P(x, y, "wood", 5 if (rot == 0 and y < 18) else 4)
            elif fx < 0.55:
                c.P(x, y, "wood" if rot != 2 else "darkwood", 3)
            elif fx < 0.80:
                c.P(x, y, "darkwood", 2 if rot != 3 else 1)
            else:
                c.P(x, y, "darkwood", 2 if (rot == 0 and y < 22) else (1 if y < 24 else 0))

    # Left & right broken 3/4 rim caps + deep humus hollow in between
    c.R(12, 9, 8, 6, "soil", 1)
    for cx_h, rx_h in ((10.5, 4.2), (21.5, 4.2)):
        for y in range(5, 11):
            for x in range(6, 26):
                d2 = ((x - cx_h) / rx_h) ** 2 + ((y - 7.8) / 2.6) ** 2
                if d2 <= 1.0:
                    c.P(x, y, "cedar" if d2 < 0.65 else "wood", 5 if x < 16 else 4)

    paint_moss_cushion(c, 19, 6, 7, 5, seed=301, bright=True)
    paint_moss_cushion(c, 4, 21, 8, 5, seed=302, bright=True)
    paint_moss_cushion(c, 21, 23, 7, 4, seed=303, bright=False)

    # 5 spiral-staircase Lingzhi mushrooms descending from upper-left crown down to front-right root!
    stamp_lingzhi_fan(c, 10, 7, 5, 3, stem_dx=1)
    stamp_lingzhi_fan(c, 16, 12, 5, 3, stem_dx=0)
    stamp_lingzhi_fan(c, 22, 16, 5, 3, stem_dx=-1)
    stamp_lingzhi_fan(c, 10, 19, 4, 2, stem_dx=1)
    stamp_lingzhi_fan(c, 17, 22, 5, 3, stem_dx=-1)

    cleanup_and_selout(c, keep_mats={"orange", "cha", "red", "pink"})
    grounded_shadow(c, [(3, 28, 26)])
    return c


def build_stump_lingzhi_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-stump-lingzhi-v3 (32x32): Broad hollow stump crowning a royal double Cloud-Crown Lingzhi in center."""
    c = MaterialCanvas(32, 32, ramps)

    # Squat wide-flared ancient 3/4 stump with tall weathered back-right bark horn
    for y in range(5, 28):
        flare = max(0, (y - 17) * 4 // 5)
        x0, x1 = max(2, 7 - flare), min(29, 24 + flare)
        for x in range(x0, x1 + 1):
            if y < 9 and x < 18:
                continue  # tall back-right bark spire at x=18..24, y=5..8
            if y == 27 and x in (14, 15, 16):
                continue
            fx = (x - x0) / max(1, x1 - x0)
            rot = (x // 2 + y // 3) % 4
            if fx < 0.25:
                c.P(x, y, "wood", 4 if rot != 2 else 3)
            elif fx < 0.56:
                c.P(x, y, "darkwood" if rot == 1 else "wood", 4 if rot == 1 else 2)
            elif fx < 0.80:
                c.P(x, y, "darkwood", 2 if rot != 3 else 1)
            else:
                c.P(x, y, "darkwood", 2 if (rot == 0 and y < 22) else (1 if y < 24 else 0))

    # Wide 3/4 hollow basin at y=8..15
    for y in range(8, 16):
        for x in range(6, 25):
            d2 = ((x - 15.0) / 8.8) ** 2 + ((y - 11.5) / 3.6) ** 2
            if d2 <= 1.04:
                if d2 < 0.52:
                    c.P(x, y, "darkwood" if y < 12 else "soil", 0 if y < 11 else 2)
                else:
                    c.P(x, y, "cedar" if x < 16 else "floorwood", 5 if y > 11 else 3)

    paint_moss_cushion(c, 18, 5, 7, 5, seed=311, bright=True)
    paint_moss_cushion(c, 5, 11, 6, 4, seed=312, bright=True)
    paint_moss_cushion(c, 11, 23, 9, 4, seed=313, bright=True)

    # Royal double "Cloud-Crown" Lingzhi sprouting directly out of the hollow center + 2 flanking root Lingzhi
    stamp_lingzhi_fan(c, 18, 11, 5, 3, stem_dx=-1)
    stamp_lingzhi_fan(c, 13, 9, 6, 3, stem_dx=1)
    stamp_lingzhi_fan(c, 7, 19, 5, 3, stem_dx=1)
    stamp_lingzhi_fan(c, 23, 20, 5, 3, stem_dx=-1)

    cleanup_and_selout(c, keep_mats={"orange", "cha", "red", "pink"})
    grounded_shadow(c, [(3, 28, 26)])
    return c


# ═══════════════════════════════════════════════════════════════════════════
# 3. Plum Petal Mat Decal Sibling Variants (-v2 & -v3, 32x32, decal=True)
# ═══════════════════════════════════════════════════════════════════════════


def paint_tuft_cluster(
    c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, hi: int, mid: int, sh: int, *, seed: int = 1
) -> None:
    """Paint a stepped 3-5px organic moss/grass cluster (zero 1px confetti)."""
    w, h = max(2, w), max(2, h)
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and ((dx == 0 and dy == 0) or (dx == w - 1 and dy == 0) or (dx == w - 1 and dy == h - 1)):
                continue
            if dy == 0 and dx < max(2, w - 1):
                t = hi
            elif dy == h - 1 and dx >= 1:
                t = sh
            elif dx == w - 1:
                t = sh
            else:
                _, ct = tex_cluster(x + dx, y + dy, mat, mid, s=seed, scale=2, amt=0.32)
                t = max(sh, min(hi, ct))
            c.P(x + dx, y + dy, mat, t)


def paint_plum_blossom_drift(
    c: MaterialCanvas, cx: int, cy: int, *, crimson: bool = True, whole_flower: bool = False
) -> None:
    """Stamp a chunky 3-5px fallen plum-petal cluster or fallen 5-petal whole blossom."""
    if whole_flower:
        pmat = "red" if crimson else "pink"
        c.R(cx - 1, cy - 2, 2, 2, pmat, 5)
        c.R(cx - 2, cy - 1, 2, 2, "pink", 5)
        c.R(cx + 1, cy - 1, 2, 2, pmat, 4)
        c.R(cx - 1, cy + 1, 3, 2, pmat, 3)
        c.R(cx - 1, cy, 2, 2, "cream", 6)
        c.P(cx, cy, "orange", 4)
        return
    if crimson:
        c.R(cx, cy, 3, 2, "red", 4)
        c.R(cx, cy, 2, 1, "pink", 5)
        c.R(cx + 2, cy + 1, 2, 2, "maple", 2)
    else:
        c.R(cx, cy, 3, 2, "pink", 5)
        c.P(cx + 1, cy, "cream", 6)
        c.R(cx + 1, cy + 1, 3, 2, "pink", 3)


def build_plum_petal_mat_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-flora-plum-petal-mat-v2 (32x32, decal=True): Crescent wind-eddy from upper-right to lower-left + fallen twig."""
    c = MaterialCanvas(32, 32, ramps)

    grass_pads = [
        (19, 4, 8, 5, "moss", 4, 3, 1),
        (5, 6, 7, 5, "foliage", 4, 3, 0),
        (14, 9, 8, 5, "foliage", 4, 3, 1),
        (21, 13, 7, 5, "moss", 3, 2, 1),
        (8, 14, 8, 5, "moss", 4, 3, 1),
        (4, 20, 9, 5, "foliage", 4, 2, 0),
        (13, 20, 8, 5, "moss", 4, 3, 1),
        (20, 22, 8, 5, "foliage", 3, 2, 0),
    ]
    for gx, gy, gw, gh, gmat, ghi, gmid, gsh in grass_pads:
        paint_tuft_cluster(c, gx, gy, gw, gh, gmat, ghi, gmid, gsh, seed=gx * 5 + gy + 11)

    # Small fallen darkwood plum twig with pink buds resting across center (x=11..19, y=15..18)
    for k in range(8):
        c.P(11 + k, 17 - (k // 3), "wood", 4)
        c.P(11 + k, 18 - (k // 3), "darkwood", 1)

    petals = [
        (7, 7, False, True),
        (21, 5, True, True),
        (16, 8, False, False),
        (24, 10, True, False),
        (10, 12, True, False),
        (18, 13, False, True),
        (23, 16, True, False),
        (6, 19, True, True),
        (11, 22, False, False),
        (16, 20, True, False),
        (22, 23, False, False),
        (8, 24, True, False),
    ]
    for px, py, crim, whole in petals:
        paint_plum_blossom_drift(c, px, py, crimson=crim, whole_flower=whole)
    return c


def build_plum_petal_mat_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-flora-plum-petal-mat-v3 (32x32, decal=True): Twin-pocket blossom ring drift around open mossy glade."""
    c = MaterialCanvas(32, 32, ramps)

    grass_pads = [
        (4, 4, 9, 5, "moss", 4, 3, 1),
        (12, 5, 7, 4, "foliage", 4, 2, 0),
        (20, 6, 8, 5, "moss", 4, 3, 1),
        (4, 13, 7, 5, "foliage", 4, 3, 0),
        (21, 14, 8, 5, "foliage", 3, 2, 0),
        (6, 21, 8, 5, "moss", 4, 3, 1),
        (14, 22, 8, 5, "foliage", 4, 2, 0),
        (20, 21, 8, 5, "moss", 3, 2, 1),
    ]
    for gx, gy, gw, gh, gmat, ghi, gmid, gsh in grass_pads:
        paint_tuft_cluster(c, gx, gy, gw, gh, gmat, ghi, gmid, gsh, seed=gx * 7 + gy + 29)

    petals = [
        (6, 5, True, True),
        (12, 6, False, False),
        (18, 5, True, False),
        (23, 8, False, True),
        (5, 12, False, False),
        (8, 15, True, False),
        (22, 14, True, False),
        (25, 17, False, False),
        (7, 21, False, True),
        (13, 23, True, False),
        (18, 24, False, False),
        (23, 22, True, True),
    ]
    for px, py, crim, whole in petals:
        paint_plum_blossom_drift(c, px, py, crimson=crim, whole_flower=whole)
    return c


# ═══════════════════════════════════════════════════════════════════════════
# 4. Water Petal Puddle Decal Sibling Variants (-v2 & -v3, 32x32, decal=True)
# ═══════════════════════════════════════════════════════════════════════════


def stamp_floating_petal(c: MaterialCanvas, px: int, py: int) -> None:
    """Paint a chunky 3x2 floating soft-pink & cream peach blossom petal on blue puddle water."""
    c.R(px, py, 3, 2, "pink", 5)
    c.P(px + 1, py, "cream", 6)
    c.P(px + 2, py + 1, "pink", 3)
    c.HL(px, py + 2, 3, "blue", 2)


def build_petal_puddle_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-water-petal-puddle-v2 (32x32, decal=True): Twin connected upper-right & lower-left rain pools w/ blue water."""
    c = MaterialCanvas(32, 32, ramps)

    # Upper-right pool + connecting neck + broader lower-left pool + small upper-left splash puddle
    ur_rim = [(15, 4), (25, 4), (29, 8), (27, 14), (19, 16), (13, 12)]
    ll_rim = [(5, 14), (16, 13), (21, 18), (19, 25), (10, 27), (3, 23), (3, 18)]
    ul_rim = [(4, 6), (10, 5), (12, 9), (9, 11), (4, 10)]
    lr_rim = [(20, 20), (27, 20), (28, 25), (23, 27), (19, 24)]
    for poly in (ur_rim, ll_rim, ul_rim, lr_rim):
        c.poly(poly, lambda x, y: ("soil" if (x + y) % 3 else "stone", 2 if y < 15 else 3))

    def shade_pool(x: int, y: int) -> tuple[str, int]:
        cl = ((x // 3) + (y // 2)) % 3
        if cl == 0:
            return ("blue", 5 if (8 <= y <= 22 and 6 <= x <= 24) else 3)
        return ("blue", 4 if cl == 1 else 2)

    c.poly([(16, 6), (24, 6), (27, 9), (25, 13), (19, 14), (15, 11)], shade_pool)
    c.poly([(6, 16), (16, 15), (19, 19), (17, 24), (10, 25), (5, 22), (5, 18)], shade_pool)
    c.poly([(5, 7), (9, 7), (10, 9), (6, 9)], lambda x, y: ("blue", 3 if x > 6 else 4))
    c.poly([(21, 22), (26, 22), (26, 25), (21, 25)], lambda x, y: ("blue", 4 if x < 24 else 2))

    # Sky glint streaks (`glass` 6 + `coolwhite` 5 + `blue` 1 deep rim)
    c.HL(17, 6, 6, "blue", 1)
    c.HL(7, 16, 7, "blue", 1)
    c.R(18, 8, 5, 2, "glass", 6)
    c.HL(19, 8, 3, "coolwhite", 5)
    c.R(8, 19, 5, 2, "glass", 6)
    c.HL(9, 19, 3, "coolwhite", 5)

    # Moss cushions & trail pebble bridging the pools
    paint_tuft_cluster(c, 11, 9, 5, 4, "moss", 4, 3, 1, seed=41)
    paint_tuft_cluster(c, 18, 16, 6, 4, "stone", 5, 4, 2, seed=43)
    paint_tuft_cluster(c, 23, 15, 5, 4, "foliage", 4, 2, 1, seed=47)
    paint_tuft_cluster(c, 4, 23, 5, 4, "moss", 4, 3, 1, seed=53)

    for px, py in ((21, 10), (14, 17), (7, 21), (22, 23)):
        stamp_floating_petal(c, px, py)
    return c


def build_petal_puddle_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-water-petal-puddle-v3 (32x32, decal=True): Crescent rain puddle wrapping around a mossy trail stone."""
    c = MaterialCanvas(32, 32, ramps)

    # Crescent-shaped outer shoreline wrapping around right-center mossy pebble (occupies all 4 16x16 quadrants, ~60% transparent!)
    outer_rim = [(7, 5), (20, 4), (28, 8), (28, 15), (22, 16), (17, 13), (12, 15), (15, 20), (25, 20), (27, 25), (17, 28), (7, 25), (3, 18), (4, 10)]
    c.poly(outer_rim, lambda x, y: ("soil" if (x + y) % 3 else "stone", 2 if y < 14 else 3))

    water_crescent = [(8, 7), (19, 6), (26, 9), (26, 13), (21, 14), (16, 11), (10, 14), (12, 21), (23, 22), (25, 24), (17, 26), (8, 23), (5, 17), (6, 11)]

    def shade_crescent(x: int, y: int) -> tuple[str, int]:
        cl = ((x // 3) + (y // 2)) % 3
        if y <= 8:
            return ("blue", 1 if cl == 0 else 2)
        if cl == 0:
            return ("blue", 5)
        return ("blue", 4 if cl == 1 else 3)

    c.poly(water_crescent, shade_crescent)

    # Sky specular highlights (`glass` 6 + `coolwhite` 5)
    c.R(11, 8, 5, 2, "glass", 6)
    c.HL(12, 8, 3, "coolwhite", 5)
    c.R(7, 16, 4, 2, "glass", 5)
    c.R(16, 23, 5, 2, "glass", 6)

    # Central-right nestled mossy trail stone inside the crescent bend (x=15..23, y=13..19) + bank moss tufts
    paint_tuft_cluster(c, 15, 14, 8, 5, "stone", 5, 4, 2, seed=61)
    paint_tuft_cluster(c, 16, 13, 6, 3, "moss", 5, 4, 2, seed=67)
    paint_tuft_cluster(c, 4, 6, 5, 4, "moss", 4, 3, 1, seed=71)
    paint_tuft_cluster(c, 23, 24, 5, 4, "foliage", 4, 2, 1, seed=73)

    for px, py in ((18, 9), (7, 13), (10, 21), (21, 22)):
        stamp_floating_petal(c, px, py)
    # Whole fallen pink peach blossom resting beside the mossy stone
    paint_plum_blossom_drift(c, 22, 16, crimson=False, whole_flower=True)
    return c


TARGETS = (
    ("mu-w05-rock-taihu-moss-v2", build_taihu_moss_v2, "mu05_b05/pieces/mu-w05-rock-taihu-moss.png", False),
    ("mu-w05-rock-taihu-moss-v3", build_taihu_moss_v3, "mu05_b05/pieces/mu-w05-rock-taihu-moss.png", False),
    ("mu-w05-stump-lingzhi-v2", build_stump_lingzhi_v2, "mu05_b06/pieces/mu-w05-stump-lingzhi.png", False),
    ("mu-w05-stump-lingzhi-v3", build_stump_lingzhi_v3, "mu05_b06/pieces/mu-w05-stump-lingzhi.png", False),
    ("mu-w05-flora-plum-petal-mat-v2", build_plum_petal_mat_v2, "mu05_b08/pieces/mu-w05-flora-plum-petal-mat.png", True),
    ("mu-w05-flora-plum-petal-mat-v3", build_plum_petal_mat_v3, "mu05_b08/pieces/mu-w05-flora-plum-petal-mat.png", True),
    ("mu-w05-water-petal-puddle-v2", build_petal_puddle_v2, "mu05_b08/pieces/mu-w05-water-petal-puddle.png", True),
    ("mu-w05-water-petal-puddle-v3", build_petal_puddle_v3, "mu05_b08/pieces/mu-w05-water-petal-puddle.png", True),
)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, builder, base_rel, is_decal in TARGETS:
        canvas = builder(ramps)
        enforce_base_cell_mask(canvas, base_rel)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        opaque = sum(1 for y in range(canvas.h) for x in range(canvas.w) if canvas.on(x, y))
        trans_pct = 100.0 * (1.0 - opaque / (canvas.w * canvas.h))
        if is_decal:
            assert trans_pct >= 35.0, f"Decal {sprite_id} transparent={trans_pct:.1f}% < 35%"
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h}, transparent={trans_pct:.1f}%)")


if __name__ == "__main__":
    main()
