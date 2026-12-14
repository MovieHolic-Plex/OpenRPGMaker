#!/usr/bin/env python3
"""Generator for hunter_gate forest ecosystem micro-batch hg05_b13 (1 sprite).

Target:
  - hg-w05-log-crystal-bridge (80x32 px = 5x2 tiles, formClass=B, decal=False)
    Fallen massive 3/4 hollow trunk bridge encrusted with cyan mana crystals
    and flat mossy top bark plane.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(
    0,
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2",
)
from objectgen_v2.primitives import MaterialCanvas, PaletteRamps  # noqa: E402

PALETTE_PATH = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/"
    "harness/object-gen-v2/palettes/hunter-gate.json"
)
PIECES_DIR = Path(__file__).resolve().parent / "pieces"


def paint_lobe_cluster(
    mc: MaterialCanvas,
    lobes: list[tuple[float, float, float, float]],
    mat: str,
    *,
    tones: tuple[int, int, int, int] = (2, 3, 5, 6),
) -> None:
    """Sculpt overlapping 3D clay lobes lit from 45-deg top-left (zero 1px noise, sel-out)."""
    t_sh, t_mid, t_lit, t_hi = tones
    pts: dict[tuple[int, int], tuple[int, float, float, float]] = {}
    for k, (cx, cy, rx, ry) in enumerate(lobes):
        for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
            for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
                dx = (x + 0.5 - cx) / max(0.5, rx)
                dy = (y + 0.5 - cy) / max(0.5, ry)
                d = dx * dx + dy * dy
                if d <= 1.0:
                    pts[(x, y)] = (k, dx, dy, d)

    for (x, y), (_k, dx, dy, d) in pts.items():
        nz = math.sqrt(max(0.0, 1.0 - d))
        lit = (-0.62 * dx - 0.78 * dy) * 0.82 + nz * 0.34
        t = t_hi if lit > 0.56 else t_lit if lit > 0.14 else t_mid if lit > -0.26 else t_sh
        mc.P(x, y, mat, t)

    # Soft inter-lobe crease where later lobe overlaps earlier lobe
    for (x, y), (k, _dx, dy, d) in pts.items():
        nb = pts.get((x, y - 1))
        if nb is not None and nb[0] < k and dy < -0.15 and d > 0.58:
            mc.P(x, y - 1, mat, t_mid)

    # Selective outlining: ONLY shaded bottom/right overhangs get dark sel-out; top-left stays open!
    for (x, y), (_k, dx, dy, _d) in pts.items():
        dn_out = (x, y + 1) not in pts
        rt_out = (x + 1, y) not in pts
        up_out = (x, y - 1) not in pts
        lf_out = (x - 1, y) not in pts
        if dn_out and (not up_out):
            mc.P(x, y, mat, max(0, t_sh - 1))
        elif rt_out and dy > -0.10 and (not lf_out):
            mc.P(x, y, mat, t_sh)
        elif (up_out or lf_out) and dx < 0.25 and dy < 0.15:
            cur = mc.get(x, y)
            if cur and cur[1] < t_lit:
                mc.P(x, y, mat, t_lit)


def paint_crystal_prism(
    mc: MaterialCanvas,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    half_w: float,
    *,
    primary_mat: str = "glass",
    accent_mat: str = "teal",
) -> None:
    """Draw a chunky (>=3-6px thick) faceted 3/4 hexagonal mana crystal shard."""
    vx, vy = x1 - x0, y1 - y0
    length = max(1.0, math.hypot(vx, vy))
    ux, uy = vx / length, vy / length
    nx, ny = -uy, ux
    if nx + ny > 0:
        nx, ny = -nx, -ny

    tip_len = max(2.0, half_w * 1.25)
    bx0 = int(math.floor(min(x0, x1) - half_w - 2))
    bx1 = int(math.ceil(max(x0, x1) + half_w + 2))
    by0 = int(math.floor(min(y0, y1) - half_w - 2))
    by1 = int(math.ceil(max(y0, y1) + half_w + 2))

    pts: dict[tuple[int, int], tuple[float, float]] = {}
    for py in range(by0, by1 + 1):
        for px in range(bx0, bx1 + 1):
            rx, ry = px + 0.5 - x0, py + 0.5 - y0
            along = rx * ux + ry * uy
            across = rx * nx + ry * ny
            if along < -0.5 or along > length + tip_len:
                continue
            if along <= length:
                taper = half_w * (1.0 - 0.10 * (along / length))
            else:
                taper = max(0.0, half_w * 0.90 * (1.0 - (along - length) / tip_len))
            if abs(across) <= taper:
                pts[(px, py)] = (along, across / max(0.35, taper))

    for (px, py), (along, side) in pts.items():
        near_tip = along > length * 0.72
        near_base = along < length * 0.22
        if side >= 0.28:
            mc.P(px, py, "coolwhite" if (near_tip or side > 0.72) else primary_mat, 5 if (near_tip or side > 0.72) else 6)
        elif side >= -0.22:
            mc.P(px, py, accent_mat, 5 if near_tip else 4)
        else:
            if near_base:
                mc.P(px, py, primary_mat, 2)
            elif side < -0.68:
                mc.P(px, py, "blue", 2)
            else:
                mc.P(px, py, primary_mat, 3)

    # Selective dark base/underside socket crease ONLY on shaded side & bark socket
    for (px, py), (along, side) in pts.items():
        if along < 1.2:
            mc.P(px, py, primary_mat, 1)
        elif side < -0.45 and ((px + 1, py) not in pts or (px, py + 1) not in pts) and along < length * 0.85:
            mc.P(px, py, primary_mat, 1)


def paint_root_buttress(
    mc: MaterialCanvas,
    pts_spine: list[tuple[float, float, float]],
    *,
    mat: str = "wood",
) -> None:
    """Sculpt a chunky 3-5px thick tapering 3/4 root buttress with top-left highlight."""
    pts: dict[tuple[int, int], float] = {}
    for idx in range(len(pts_spine) - 1):
        x0, y0, r0 = pts_spine[idx]
        x1, y1, r1 = pts_spine[idx + 1]
        steps = max(4, int(math.hypot(x1 - x0, y1 - y0) * 2))
        vx, vy = x1 - x0, y1 - y0
        ln = max(0.5, math.hypot(vx, vy))
        nx, ny = -vy / ln, vx / ln
        if nx + ny > 0:
            nx, ny = -nx, -ny
        for s in range(steps + 1):
            u = s / steps
            cx, cy = x0 + vx * u, y0 + vy * u
            rad = r0 + (r1 - r0) * u
            for py in range(int(cy - rad - 1), int(cy + rad + 2)):
                for px in range(int(cx - rad - 1), int(cx + rad + 2)):
                    dx, dy = px + 0.5 - cx, py + 0.5 - cy
                    if dx * dx + dy * dy <= rad * rad:
                        side = (dx * nx + dy * ny) / max(0.5, rad)
                        pts[(px, py)] = max(pts.get((px, py), -2.0), side)

    for (px, py), side in pts.items():
        mc.P(px, py, mat, 5 if side > 0.35 else 4 if side > -0.20 else 2)
    for (px, py), side in pts.items():
        if (px, py + 1) not in pts and side <= 0.15:
            mc.P(px, py, mat, 1)


def build_log_crystal_bridge(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-log-crystal-bridge (80x32 px = 5x2 tiles)."""
    mc = MaterialCanvas(80, 32, ramps)

    def top_back_y(x: int) -> int:
        arch = -1.5 * math.sin(((x - 7) / 66.0) * math.pi)
        return int(round(8.2 + arch + 0.5 * math.sin(x * 0.24)))

    def top_front_y(x: int) -> int:
        arch = -1.3 * math.sin(((x - 7) / 66.0) * math.pi)
        return int(round(16.6 + arch + 0.4 * math.cos(x * 0.19)))

    def bot_front_y(x: int) -> int:
        span_u = max(0.0, min(1.0, (x - 8) / 64.0))
        arch = -2.2 * math.sin(span_u * math.pi)
        flare = 1.2 if (x < 18 or x > 61) else 0.0
        return int(round(26.8 + arch + flare))

    # Back-side bank anchor roots
    paint_root_buttress(mc, [(11, 10, 2.2), (6, 9, 1.8), (3, 8, 1.4)], mat="wood")
    paint_root_buttress(mc, [(67, 10, 2.2), (73, 9, 1.8), (76, 8, 1.3)], mat="wood")

    # ── Flat 3/4 Top Bark & Heartwood Walkway Plane (~42% of trunk height) ──
    slab_layout = [
        (9, 18, 0, 3, "cedar", 5),
        (18, 29, 0, 3, "wood", 5),
        (29, 40, 0, 3, "wood", 4),
        (40, 52, 0, 3, "cedar", 5),
        (52, 63, 0, 3, "wood", 5),
        (63, 73, 0, 3, "cedar", 4),
        (10, 22, 3, 6, "wood", 5),
        (22, 35, 3, 6, "cedar", 5),
        (35, 48, 3, 6, "wood", 5),
        (48, 60, 3, 6, "cedar", 4),
        (60, 73, 3, 6, "wood", 5),
        (11, 25, 6, 10, "cedar", 5),
        (25, 38, 6, 10, "wood", 6),
        (38, 53, 6, 10, "cedar", 5),
        (53, 66, 6, 10, "wood", 5),
        (66, 74, 6, 10, "cedar", 4),
    ]
    for x in range(9, 74):
        yb, yf = top_back_y(x), top_front_y(x)
        for y in range(yb, yf + 1):
            dy = y - yb
            mat, tone = "wood", 5
            for sx0, sx1, dy0, dy1, smat, stone in slab_layout:
                if sx0 <= x < sx1 and dy0 <= dy < dy1:
                    mat, tone = smat, stone
                    break
            mc.P(x, y, mat, tone)

    for gx0, gx1, g_off in ((13, 23, 3), (26, 35, 5), (46, 57, 3), (58, 69, 6)):
        for x in range(gx0, gx1):
            gy = top_back_y(x) + g_off
            if gy < top_front_y(x) - 1:
                mc.P(x, gy, "wood", 3)

    # Open sunlit north/back rim + 1px bright front bevel
    for x in range(9, 74):
        mc.P(x, top_back_y(x), "wood", 4 if x < 48 else 3)
        mc.P(x, top_front_y(x), "cedar", 6 if 14 <= x <= 58 else 5)

    # ── Curved 3/4 Front Bark Cylinder Wall & Chunky Bark Plates ──
    for x in range(9, 74):
        yf, ybot = top_front_y(x), bot_front_y(x)
        span = max(1, ybot - (yf + 1))
        for y in range(yf + 1, ybot + 1):
            rel = (y - (yf + 1)) / float(span)
            if y == yf + 1:
                mc.P(x, y, "wood", 2)
            elif rel < 0.34:
                mc.P(x, y, "wood", 4)
            elif rel < 0.68:
                mc.P(x, y, "wood", 3)
            elif rel < 0.88:
                mc.P(x, y, "wood", 2)
            else:
                mc.P(x, y, "darkwood", 1)

    for cx0, cx1, dy_off, ct in (
        (15, 25, 3, 2),
        (27, 36, 5, 2),
        (50, 61, 4, 2),
        (62, 71, 6, 2),
        (19, 31, 7, 1),
        (53, 65, 8, 1),
    ):
        for x in range(cx0, cx1):
            cy = top_front_y(x) + dy_off
            if cy < bot_front_y(x) - 1:
                mc.P(x, cy, "wood", ct)
                if cy - 1 > top_front_y(x) + 1 and ct == 2:
                    mc.P(x, cy - 1, "wood", 5)

    # ── Left-End 3/4 Hollow Trunk Cross-Section Mouth (x=3..14, y=8..27) ──
    for y in range(8, 28):
        for x in range(3, 15):
            dx, dy = (x + 0.5 - 8.5) / 5.6, (y + 0.5 - 18.0) / 8.6
            d = dx * dx + dy * dy
            if d <= 1.05:
                if d > 0.72:
                    mc.P(x, y, "wood", 5 if (dx + dy < -0.15) else 3 if dy < 0.35 else 1)
                elif d > 0.36:
                    mc.P(x, y, "cedar", 6 if (dx + dy < -0.2) else 4 if dy < 0.35 else 2)
                else:
                    mc.P(x, y, "darkwood", 0 if dy < 0.2 else 1)

    paint_crystal_prism(mc, 7.2, 21.2, 4.4, 18.0, 1.6, primary_mat="glass", accent_mat="teal")
    paint_crystal_prism(mc, 9.2, 22.2, 6.8, 19.8, 1.4, primary_mat="teal", accent_mat="glass")

    # ── Right-End Split Timber Splinters & Flaring Bank Buttress Roots ──
    for sx0, sx1, sy0, sy1, smat, st_top, st_bot in (
        (71, 76, 10, 13, "cedar", 5, 3),
        (72, 78, 13, 17, "cedar", 4, 2),
        (70, 76, 17, 21, "wood", 4, 2),
        (71, 77, 21, 25, "darkwood", 3, 1),
    ):
        for y in range(sy0, sy1):
            t = st_top if y < (sy0 + sy1) // 2 else st_bot
            for x in range(sx0, sx1 - (1 if y == sy1 - 1 else 0)):
                mc.P(x, y, smat, t)

    paint_root_buttress(mc, [(14, 22, 2.6), (9, 25, 2.3), (4, 27, 1.8)], mat="wood")
    paint_root_buttress(mc, [(19, 22, 2.5), (16, 26, 2.1), (13, 27, 1.7)], mat="wood")
    paint_root_buttress(mc, [(63, 22, 2.5), (67, 26, 2.1), (70, 27, 1.7)], mat="wood")
    paint_root_buttress(mc, [(69, 21, 2.6), (73, 25, 2.2), (76, 27, 1.8)], mat="wood")

    # ── Mid-Span Hollow Arch Knothole & Glowing Mana Rift Fissure ──
    for step in range(9):
        fx, fy = 37 + step, 8 + (step * 7) // 9
        mc.P(fx - 1, fy, "cedar", 6)
        mc.P(fx, fy, "glass", 6 if step % 3 != 2 else 5)
        mc.P(fx + 1, fy, "teal", 4)
        mc.P(fx + 2, fy, "glass", 2)

    for y in range(18, 26):
        for x in range(35, 50):
            dx, dy = (x + 0.5 - 42.5) / 7.2, (y + 0.5 - 22.2) / 4.4
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d > 0.66:
                    mc.P(x, y, "cedar" if dy < -0.2 else "wood", 4 if dx < 0 else 2)
                else:
                    mc.P(x, y, "darkwood", 0 if dy < 0.1 else 1)

    mc.R(40, 20, 3, 2, "teal", 4)
    mc.R(41, 19, 2, 2, "glass", 6)
    mc.R(43, 21, 3, 2, "glass", 4)
    mc.R(38, 22, 2, 2, "blue", 3)

    # ── Multi-Lobed 3D Moss & Forest Foliage Cushions (7 distinct clusters) ──
    paint_lobe_cluster(
        mc,
        [(13.5, 8.4, 4.2, 2.5), (17.5, 7.6, 4.6, 2.7), (21.5, 8.5, 3.8, 2.3)],
        "foliage",
        tones=(2, 3, 5, 6),
    )
    paint_lobe_cluster(
        mc,
        [(28.0, 7.2, 4.5, 2.5), (32.5, 6.9, 4.2, 2.4), (30.5, 8.8, 3.6, 2.1)],
        "moss",
        tones=(1, 3, 4, 5),
    )
    paint_lobe_cluster(
        mc,
        [(25.5, 15.0, 3.8, 2.2), (29.2, 15.6, 3.4, 2.3)],
        "foliage",
        tones=(1, 3, 4, 5),
    )
    paint_lobe_cluster(
        mc,
        [
            (52.5, 7.2, 4.4, 2.5),
            (57.0, 6.8, 4.8, 2.8),
            (61.8, 7.6, 4.4, 2.6),
            (65.8, 8.5, 3.6, 2.2),
        ],
        "foliage",
        tones=(2, 3, 5, 6),
    )
    paint_lobe_cluster(
        mc,
        [(49.5, 14.5, 3.9, 2.2), (53.2, 15.2, 3.5, 2.3)],
        "moss",
        tones=(1, 2, 4, 5),
    )

    # ── Encrusted Cyan Mana Crystal Formations (4 chunky multi-shard clusters) ──
    paint_crystal_prism(mc, 20.0, 9.0, 16.0, 3.8, 2.2, primary_mat="glass", accent_mat="teal")
    paint_crystal_prism(mc, 22.5, 9.0, 22.0, 3.2, 2.4, primary_mat="glass", accent_mat="teal")
    paint_crystal_prism(mc, 24.5, 9.4, 27.5, 4.8, 1.9, primary_mat="teal", accent_mat="glass")

    paint_crystal_prism(mc, 24.0, 21.0, 18.8, 25.4, 2.3, primary_mat="glass", accent_mat="teal")
    paint_crystal_prism(mc, 25.5, 20.4, 23.0, 26.2, 2.1, primary_mat="teal", accent_mat="glass")
    paint_crystal_prism(mc, 27.5, 21.2, 28.5, 25.6, 1.8, primary_mat="glass", accent_mat="teal")

    paint_crystal_prism(mc, 44.5, 8.6, 42.2, 3.5, 2.0, primary_mat="teal", accent_mat="glass")
    paint_crystal_prism(mc, 47.0, 8.8, 47.4, 2.8, 2.4, primary_mat="glass", accent_mat="teal")
    paint_crystal_prism(mc, 49.5, 9.0, 53.2, 4.2, 1.9, primary_mat="glass", accent_mat="teal")

    paint_crystal_prism(mc, 58.0, 20.2, 55.8, 25.6, 1.9, primary_mat="teal", accent_mat="glass")
    paint_crystal_prism(mc, 60.0, 19.6, 63.2, 26.0, 2.4, primary_mat="glass", accent_mat="teal")
    paint_crystal_prism(mc, 62.0, 19.0, 67.6, 23.2, 2.0, primary_mat="glass", accent_mat="teal")

    # ── Tightly Grounded 2px Opaque Contact Shadow hugging roots, crystals & arch ──
    for x in range(4, 77):
        max_y = -1
        for y in range(20, 30):
            if mc.on(x, y):
                max_y = y
        if max_y >= 22:
            sh_mat, sh_t = ("ink", 1) if 30 <= x <= 52 else ("ink", 0)
            for dy in (1, 2):
                sy = max_y + dy
                if sy < 32 and not mc.on(x, sy):
                    if dy == 2 and (x <= 5 or x >= 75):
                        continue
                    mc.P(x, sy, sh_mat, sh_t)

    return mc


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    target_out = PIECES_DIR / "hg-w05-log-crystal-bridge.png"
    build_log_crystal_bridge(ramps).save(target_out)
    print(f"Generated {target_out}")


if __name__ == "__main__":
    main()
