#!/usr/bin/env python3
"""Micro-batch hg05_b15 generator — hunter_gate mana rift forest ecosystem (4 sprites).

OPRN v5 + Derek Yu v3.1 craft mode:
- Multi-lobed 3D clay volumes lit from 45-deg top-left
- Selective outlining (sunlit upper crowns open/mid-toned; darks reserved for crevices & grounded shadow)
- Chunky 2-5px anatomy (roots, bark ridges, fern fronds, vine coils, crystal barbs) & 30-45% 3/4 top planes
- Zero 1px salt-and-pepper noise, zero pure #000000, strict locked hunter-gate.json ramps
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_HARNESS = "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2"
sys.path.insert(0, REPO_HARNESS)

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = Path(REPO_HARNESS) / "palettes" / "hunter-gate.json"
OUT_DIR = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/"
    "tiledata/world-objects/hunter_gate/hg05_mana_rift_forest_ecosystem/hg05_b15/pieces"
)


def paint_lobe(
    cv: MaterialCanvas, cx: float, cy: float, rx: float, ry: float, mat: str,
    *, lo: int = 1, mid: int = 3, hi: int = 5, seed: int = 1,
) -> None:
    """Sculpt a 3D normal-lit organic ellipsoid lobe without dark halo rings."""
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx, dy = (x + 0.5 - cx) / max(0.5, rx), (y + 0.5 - cy) / max(0.5, ry)
            d2 = dx * dx + dy * dy
            if d2 > 1.0:
                continue
            nz = math.sqrt(max(0.0, 1.0 - d2))
            lit = (-0.62 * dx - 0.74 * dy) + nz * 0.38
            _, ct = tex_cluster(x, y, mat, mid, s=seed, scale=3, amt=0.24)
            delta = ct - mid
            if lit > 0.50:
                t = hi
            elif lit > 0.12:
                t = max(lo, min(hi, mid + 1 + min(0, delta)))
            elif lit > -0.26:
                t = max(lo, min(hi, mid + delta))
            else:
                t = lo
            cv.P(x, y, mat, t)


def apply_selective_rim(
    cv: MaterialCanvas, *, light_center: tuple[float, float],
    lit_min_tone: int = 2, shade_mat: str | None = None, shade_tone: int = 0,
) -> None:
    """Derek Yu selective outline: sunlit top-left keeps mid/lit tone; bottom-right gets shaded sel-out."""
    snap = [[cv.get(x, y) for x in range(cv.w)] for y in range(cv.h)]
    cx0, cy0 = light_center
    for y in range(cv.h):
        for x in range(cv.w):
            cur = snap[y][x]
            if cur is None:
                continue
            up = y == 0 or snap[y - 1][x] is None
            dn = y == cv.h - 1 or snap[y + 1][x] is None
            lf = x == 0 or snap[y][x - 1] is None
            rt = x == cv.w - 1 or snap[y][x + 1] is None
            if not (up or dn or lf or rt):
                continue
            mat, t = cur
            sunlit = (up or lf) and not dn and ((x - cx0) + (y - cy0) < 3.0)
            if sunlit:
                cv.P(x, y, mat, max(lit_min_tone, min(t, cv.ramp_len(mat) - 2)))
            elif dn or (rt and y >= cy0):
                if shade_mat is not None and dn:
                    cv.P(x, y, shade_mat, shade_tone)
                else:
                    cv.P(x, y, mat, min(t, 1))
            else:
                cv.P(x, y, mat, max(1, min(t, 2)))


def draw_stump_volume(
    cv: MaterialCanvas, cx: int, top_y: int, rx: int, ry: int, body_h: int,
    *, roots: list[tuple[int, int, int]], seed: int = 1,
) -> None:
    """Sculpt a weathered 3/4 bark stump with 35-45% cut sapwood top plane, bark ridges, and chunky roots."""
    for dy in range(0, body_h + ry + 1):
        py = top_y + dy
        cur_rx = rx + (1 if dy > body_h - 2 else 0)
        for dx in range(-cur_rx, cur_rx + 1):
            px = cx + dx
            nx = dx / max(1.0, float(cur_rx))
            bot_curve = top_y + body_h + int(round(ry * 0.85 * math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx)))))
            if py > bot_curve:
                continue
            ridge = ((dx + rx + seed) // 2) % 3
            if nx < -0.38:
                mat, base_t = "wood", (5 if ridge == 0 else 4)
            elif nx < 0.22:
                mat, base_t = "wood", (4 if ridge == 1 else 3)
            elif nx < 0.65:
                mat, base_t = "wood", (2 if ridge != 2 else 1)
            else:
                mat, base_t = "darkwood", (2 if ridge == 0 else 1)
            if dx in (-1, 3) and (ry + 2 <= dy < body_h):
                mat, base_t = "darkwood", (1 if dx > 0 else 2)
            if py == bot_curve:
                mat, base_t = "darkwood", 1
            cv.P(px, py, mat, base_t)

    base_y = top_y + body_h
    for rdx, rdy, rw in roots:
        steps = max(abs(rdx), abs(rdy), 2)
        for s_i in range(steps + 1):
            f = s_i / float(steps)
            rx_p = int(round(cx + rdx * 0.45 + rdx * 0.55 * f))
            ry_p = int(round(base_y - 1 + rdy * f))
            half = max(1, int(round(rw * (1.0 - 0.35 * f))))
            for ox in range(-half, half + 1):
                if ox == -half:
                    cv.P(rx_p + ox, ry_p, "wood", 4 if rdx <= 0 else 3)
                    cv.P(rx_p + ox, ry_p - 1, "wood", 5 if rdx <= 0 else 4)
                elif ox == half:
                    cv.P(rx_p + ox, ry_p, "darkwood", 1)
                else:
                    cv.P(rx_p + ox, ry_p, "wood", 3 if ox <= 0 else 2)

    # Smooth 3/4 elliptical cut sapwood top plane with heartwood core & front bevel
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            nx, ny = dx / (rx + 0.35), dy / (ry + 0.35)
            d2 = nx * nx + ny * ny
            if d2 > 1.0:
                continue
            px, py = cx + dx, top_y + dy
            if d2 >= 0.72:
                if dy > 0 and dx < rx - 1:
                    cv.P(px, py, "cedar", 6)
                    if py + 1 < cv.h:
                        cv.P(px, py + 1, "darkwood", 2)
                elif dx <= 0 and dy <= 0:
                    cv.P(px, py, "wood", 4)
                else:
                    cv.P(px, py, "wood", 2)
            elif d2 <= 0.20:
                cv.P(px, py, "cedar", 3 if (dx + dy <= 0) else 2)
            elif 0.36 <= d2 <= 0.54 and not (dx < 0 and dy < 0):
                cv.P(px, py, "cedar", 4)
            else:
                cv.P(px, py, "cedar", 6 if (dx <= 0 and dy <= 0) else 5)


def gen_stump_mossy_pair(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-stump-mossy-pair (32x32, 2x2): Two weathered 3/4 bark stumps with pale rings & teal moss caps."""
    cv = MaterialCanvas(32, 32, ramps)
    draw_stump_volume(cv, cx=10, top_y=8, rx=7, ry=4, body_h=15, roots=[(-7, 4, 2), (-2, 5, 2), (4, 4, 2)], seed=3)
    for lx, ly, lrx, lry, sd in ((6.0, 6.5, 3.6, 2.5, 11), (9.5, 5.2, 3.4, 2.2, 13), (4.8, 9.5, 2.8, 2.8, 17), (7.5, 11.2, 2.6, 2.2, 19)):
        paint_lobe(cv, lx, ly, lrx, lry, "teal", lo=1, mid=3, hi=5, seed=sd)
    for sx, sy in ((8, 8), (9, 8), (10, 7), (5, 12), (6, 13), (7, 13), (8, 13)):
        g = cv.get(sx, sy)
        if g and g[0] in ("cedar", "wood"):
            cv.P(sx, sy, g[0], max(1, g[1] - 2))

    for y in range(13, 25):
        for x in range(13, 17):
            if cv.on(x, y):
                cv.P(x, y, "darkwood", 1)

    draw_stump_volume(cv, cx=21, top_y=15, rx=7, ry=4, body_h=10, roots=[(-5, 4, 2), (1, 4, 2), (7, 3, 2)], seed=9)
    for lx, ly, lrx, lry, mat, sd in (
        (17.5, 13.5, 3.5, 2.4, "foliage", 23), (20.8, 12.6, 3.2, 2.2, "teal", 29),
        (16.2, 16.5, 2.5, 2.4, "foliage", 31), (13.5, 24.5, 2.6, 1.8, "teal", 37),
    ):
        paint_lobe(cv, lx, ly, lrx, lry, mat, lo=1, mid=3, hi=5, seed=sd)

    cv.R(13, 22, 2, 2, "glass", 5)
    cv.P(13, 22, "coolwhite", 5)
    cv.R(15, 23, 2, 2, "teal", 4)
    cv.foot_shadow(3, 25, 14, h=3, mat="ink", t=0)
    cv.foot_shadow(14, 27, 15, h=3, mat="ink", t=0)
    return cv


def gen_stump_sapwood_sm(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-stump-sapwood-sm (16x16, 1x1): Compact 3/4 cut stump with bright wood top & cyan mana sap."""
    cv = MaterialCanvas(16, 16, ramps)
    draw_stump_volume(cv, cx=8, top_y=5, rx=5, ry=3, body_h=6, roots=[(-5, 2, 1), (-1, 3, 2), (5, 2, 1)], seed=5)
    cv.R(3, 3, 3, 2, "teal", 3)
    cv.R(3, 3, 2, 1, "teal", 5)
    cv.R(5, 4, 4, 2, "cedar", 6)
    cv.R(7, 5, 3, 2, "cedar", 3)
    cv.HL(5, 7, 5, "cedar", 6)

    # Glowing cyan mana sap pool on front-right cut rim + plump 3px droplet dripping down bark
    cv.R(9, 6, 3, 2, "glass", 5)
    cv.P(9, 6, "coolwhite", 5)
    cv.R(9, 8, 3, 3, "glass", 5)
    cv.P(9, 8, "coolwhite", 5)
    cv.P(10, 8, "glass", 6)
    cv.VL(11, 8, 3, "glass", 3)
    cv.R(10, 11, 2, 2, "teal", 4)
    cv.P(11, 12, "glass", 2)
    cv.foot_shadow(2, 12, 12, h=3, mat="ink", t=0)
    return cv


def draw_arching_frond(
    cv: MaterialCanvas, pts: list[tuple[float, float, float]], *, mat: str = "teal", back_row: bool = False,
) -> None:
    """Sculpt a 3/4 arching fern frond with chunky lateral pinnae clusters, lit spine & glowing seafoam-cyan tip."""
    n_seg = len(pts) - 1
    samples: list[tuple[float, float, float, float, float, float]] = []
    for idx in range(n_seg):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(3, int(math.hypot(x1 - x0, y1 - y0) * 2.2))
        for k in range(steps + (1 if idx == n_seg - 1 else 0)):
            u = k / float(steps)
            ta = (idx + u) / float(max(1, n_seg))
            tx, ty = x1 - x0, y1 - y0
            tl = max(0.01, math.hypot(tx, ty))
            samples.append((x0 + tx * u, y0 + ty * u, r0 + (r1 - r0) * u, ta, tx / tl, ty / tl))

    # Lateral chunky 2-3px pinnae leaflet pairs along frond before painting central lit midrib
    for i, (cx, cy, rad, ta, ux, uy) in enumerate(samples):
        if i % 3 != 1 or ta > 0.88:
            continue
        px_n, py_n = -uy, ux
        span = rad + (1.1 if 0.18 < ta < 0.72 else 0.5)
        for side in (-1.0, 1.0):
            lx = int(round(cx + px_n * side * span))
            ly = int(round(cy + py_n * side * span * 0.8))
            tip_zone = ta > 0.68
            p_mat = "teal" if tip_zone else mat
            p_t = (5 if (lx + ly < cx + cy) else 4) if tip_zone else ((3 if back_row else 4) if (lx + ly < cx + cy) else (1 if back_row else 2))
            cv.R(lx - 1, ly - 1, 2, 2, p_mat, p_t)

    # Central 3-4px arching frond blade + seafoam-cyan glowing tip
    for cx, cy, rad, ta, _, _ in samples:
        ir = int(math.ceil(rad))
        for dy in range(-ir - 1, ir + 2):
            for dx in range(-ir - 1, ir + 2):
                if math.hypot(dx, dy) > rad:
                    continue
                px, py = int(round(cx + dx)), int(round(cy + dy))
                lit = (dx * -0.65 + dy * -0.75) / max(0.6, rad)
                if ta > 0.74:
                    cv.P(px, py, "glass" if lit > 0.05 else "teal", 6 if lit > 0.30 else 5 if lit > -0.25 else 3)
                elif ta < 0.22:
                    cv.P(px, py, "navy" if lit < -0.05 else mat, 1 if lit < -0.05 else (2 if back_row else 3))
                else:
                    base = 3 if back_row else 4
                    cv.P(px, py, mat, base + (1 if lit > 0.30 else 0 if lit > -0.25 else -2))


def gen_fern_glow_thicket(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-fern-glow-thicket (32x32, 2x2): Foreshortened 3/4 rosette of chunky arching teal fern fronds."""
    cv = MaterialCanvas(32, 32, ramps)
    paint_lobe(cv, 16.0, 21.2, 11.2, 6.6, "navy", lo=0, mid=1, hi=2, seed=2)
    paint_lobe(cv, 16.0, 17.8, 10.8, 6.2, "foliage", lo=0, mid=1, hi=2, seed=4)

    # Back foreshortened 3/4 fronds (arching up then outward)
    draw_arching_frond(cv, [(14, 16, 2.0), (10, 10, 2.1), (5, 9, 1.3)], mat="foliage", back_row=True)
    draw_arching_frond(cv, [(16, 15, 2.0), (16, 9, 2.1), (15, 5, 1.3)], mat="teal", back_row=True)
    draw_arching_frond(cv, [(18, 16, 2.0), (22, 10, 2.1), (27, 9, 1.3)], mat="foliage", back_row=True)

    # Deep navy core shadow pocket in center of rosette
    cv.ell(16.0, 17.5, 5.2, 3.2, lambda x, y, dx, dy, d: ("navy", 0 if d < 0.60 else 1))

    # Wide lateral sweeping 3/4 fronds (curving out and drooping down at tips)
    draw_arching_frond(cv, [(13, 17, 2.1), (6, 15, 2.3), (2, 19, 1.4)], mat="teal")
    draw_arching_frond(cv, [(19, 17, 2.1), (26, 15, 2.3), (30, 19, 1.4)], mat="foliage")

    # Forward-arching lower 3/4 fronds (drooping toward viewer)
    draw_arching_frond(cv, [(13, 19, 2.1), (8, 22, 2.2), (4, 26, 1.4)], mat="foliage")
    draw_arching_frond(cv, [(19, 19, 2.1), (24, 22, 2.2), (28, 26, 1.4)], mat="teal")
    draw_arching_frond(cv, [(16, 19, 2.2), (16, 24, 2.3), (15, 28, 1.4)], mat="teal")

    # Central glowing curled fiddlehead bud emerging from deep navy core
    cv.R(14, 15, 3, 3, "teal", 4)
    cv.R(14, 14, 2, 2, "glass", 6)
    cv.P(14, 14, "coolwhite", 5)

    apply_selective_rim(cv, light_center=(14.0, 14.0), lit_min_tone=3, shade_mat="navy", shade_tone=0)
    cv.foot_shadow(4, 27, 24, h=2, mat="navy", t=0)
    return cv


def draw_crystal_barb(cv: MaterialCanvas, bx: int, by: int, dx: int, dy: int) -> None:
    """Sculpt a solid 4px-wide polygonal pale-cyan crystal barb matching hg-mana-rift-tree-4x4."""
    tx, ty = bx + dx, by + dy
    ln = max(1.0, math.hypot(dx, dy))
    nx, ny = -dy / ln, dx / ln
    if nx + ny > 0:
        nx, ny = -nx, -ny  # ensure (nx, ny) points toward sunlit top-left
    hw = 1.9
    p_lit = (bx + nx * hw, by + ny * hw)
    p_shd = (bx - nx * hw, by - ny * hw)
    p_tip = (float(tx), float(ty))

    def shade_shard(x: int, y: int) -> tuple[str, int]:
        # Signed side relative to spine (bx,by)->(tx,ty)
        vx, vy = x + 0.5 - bx, y + 0.5 - by
        along = (vx * dx + vy * dy) / (ln * ln)
        side = vx * nx + vy * ny
        if along > 0.82:
            return ("glass", 4 if side >= 0 else 2)
        if side >= 0.25:
            return ("coolwhite", 5) if along > 0.30 else ("glass", 6)
        if side >= -0.35:
            return ("glass", 5 if along > 0.35 else 4)
        return ("glass", 2)

    cv.poly([p_lit, p_tip, p_shd], shade_shard)
    cv.P(tx, ty, "glass", 3)
    cv.R(bx - 1, by + 1, 3, 1, "navy", 1)


def gen_bramble_crystal_thorn(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-bramble-crystal-thorn (48x32, 3x2): Dense 3/4 dark-teal bramble hedge studded with pale-cyan crystal barbs."""
    cv = MaterialCanvas(48, 32, ramps)
    for cx, cy, rx, ry in ((14.0, 21.0, 10.5, 6.8), (24.5, 20.5, 12.0, 7.2), (35.5, 21.0, 10.0, 6.8)):
        paint_lobe(cv, cx, cy, rx, ry, "navy", lo=0, mid=1, hi=2, seed=5)

    lobes = [
        (10.0, 17.0, 6.8, 5.8, "foliage", 1, 2, 4, 11),
        (18.5, 13.5, 7.5, 6.2, "teal", 1, 2, 4, 17),
        (29.0, 13.0, 7.8, 6.2, "foliage", 1, 2, 4, 23),
        (38.0, 17.0, 6.8, 5.8, "teal", 1, 2, 4, 29),
        (7.5, 22.5, 5.6, 4.8, "teal", 0, 2, 3, 31),
        (16.0, 22.5, 7.0, 5.5, "foliage", 0, 2, 4, 37),
        (26.5, 22.0, 7.4, 5.6, "teal", 0, 2, 4, 41),
        (36.5, 22.5, 6.6, 5.2, "foliage", 0, 2, 3, 43),
    ]
    for cx, cy, rx, ry, mat, lo, mid, hi, sd in lobes:
        paint_lobe(cv, cx, cy, rx, ry, mat, lo=lo, mid=mid, hi=hi, seed=sd)
        for ang in (0.4, 0.8, 1.2):
            sx, sy = int(round(cx + math.cos(ang) * (rx - 0.5))), int(round(cy + math.sin(ang) * (ry - 0.5)))
            if cv.on(sx, sy):
                cv.P(sx, sy, "navy", 0)

    vine_arcs = [
        [(6, 25), (10, 19), (16, 16), (22, 20), (26, 26)],
        [(18, 26), (23, 18), (30, 15), (36, 19), (41, 25)],
        [(12, 14), (19, 11), (26, 13), (32, 11), (38, 15)],
    ]
    for arc in vine_arcs:
        for i in range(len(arc) - 1):
            x0, y0 = arc[i]
            x1, y1 = arc[i + 1]
            steps = max(abs(x1 - x0), abs(y1 - y0), 1)
            for k in range(steps + 1):
                vx, vy = int(round(x0 + (x1 - x0) * k / float(steps))), int(round(y0 + (y1 - y0) * k / float(steps)))
                cv.P(vx, vy - 1, "wood", 4)
                cv.P(vx, vy, "darkwood", 3)
                cv.P(vx + 1, vy + 1, "navy", 0)

    for hx, hy, hw, hh, mat in (
        (8, 13, 4, 2, "foliage"), (15, 9, 5, 3, "teal"), (26, 9, 5, 3, "foliage"),
        (35, 13, 4, 2, "teal"), (13, 19, 4, 2, "foliage"), (23, 18, 5, 2, "teal"),
    ):
        cv.R(hx, hy, hw, hh, mat, 4)
        cv.R(hx, hy, max(2, hw - 2), 1, mat, 5)

    apply_selective_rim(cv, light_center=(20.0, 13.0), lit_min_tone=2, shade_mat="navy", shade_tone=0)

    for bx, by, dx, dy in (
        (9, 14, -4, -4), (16, 10, -2, -5), (22, 12, 2, -5), (30, 10, 3, -5), (38, 14, 5, -4),
        (6, 21, -4, -1), (14, 22, -3, 3), (24, 19, 1, -4), (28, 23, 3, 3), (41, 21, 4, -1),
    ):
        draw_crystal_barb(cv, bx, by, dx, dy)

    cv.foot_shadow(5, 26, 38, h=4, mat="ink", t=0)
    return cv


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    targets = {
        "hg-w05-stump-mossy-pair.png": gen_stump_mossy_pair,
        "hg-w05-stump-sapwood-sm.png": gen_stump_sapwood_sm,
        "hg-w05-fern-glow-thicket.png": gen_fern_glow_thicket,
        "hg-w05-bramble-crystal-thorn.png": gen_bramble_crystal_thorn,
    }
    for fname, builder in targets.items():
        cv = builder(ramps)
        cv.save(OUT_DIR / fname)
        print(f"Wrote {OUT_DIR / fname} ({cv.w}x{cv.h})")


if __name__ == "__main__":
    main()
