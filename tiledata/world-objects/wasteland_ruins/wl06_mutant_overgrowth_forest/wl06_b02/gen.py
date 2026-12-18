#!/usr/bin/env python3
"""Generator for wasteland_ruins micro-batch wl06_b02 (1 sprite, <= 480 lines).

Target:
  - wl-w06-tree-rad-deadwood (48x64 px = 3x4 tiles, 방사능 백골 고사목, formClass=A)
    Bleached bone-pale 3/4 gnarled deadwood tree with chunky 3-4px twisted limbs,
    peeling dark bark base, and amber fungus brackets.
"""
from __future__ import annotations

import math
from pathlib import Path
import sys

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/wasteland-ruins.json"
OUT_DIR = (
    REPO_ROOT
    / "tiledata/world-objects/wasteland_ruins/wl06_mutant_overgrowth_forest/wl06_b02/pieces"
)


def _dist_seg(
    px: float, py: float, x0: float, y0: float, x1: float, y1: float
) -> tuple[float, float, float, float]:
    vx, vy = x1 - x0, y1 - y0
    l2 = vx * vx + vy * vy
    if l2 <= 1e-6:
        dx, dy = px - x0, py - y0
        d = math.hypot(dx, dy)
        return d, 0.0, (dx / d if d > 1e-6 else 0.0), (dy / d if d > 1e-6 else 0.0)
    t = max(0.0, min(1.0, ((px - x0) * vx + (py - y0) * vy) / l2))
    dx, dy = px - (x0 + t * vx), py - (y0 + t * vy)
    d = math.hypot(dx, dy)
    return d, t, (dx / d if d > 1e-6 else 0.0), (dy / d if d > 1e-6 else 0.0)


def paint_limb(
    mc: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    *,
    mat_lit: str = "yellow",
    mat_shd: str = "cedar",
    bias: int = 0,
    sun_rim: bool = True,
    peel_y: float | None = None,
) -> None:
    """Sculpt a chunky 3D twisted limb/trunk chain (x, y, radius) lit from 45-deg top-left."""
    rmax = max(p[2] for p in pts) + 2.0
    x0_b = max(0, int(min(p[0] for p in pts) - rmax))
    x1_b = min(mc.w - 1, int(max(p[0] for p in pts) + rmax))
    y0_b = max(0, int(min(p[1] for p in pts) - rmax))
    y1_b = min(mc.h - 1, int(max(p[1] for p in pts) + rmax))
    lx, ly = -0.68, -0.73

    for y in range(y0_b, y1_b + 1):
        for x in range(x0_b, x1_b + 1):
            px, py = x + 0.5, y + 0.5
            bu, bnx, bny, br, balong = 999.0, 0.0, 0.0, 1.0, 0.0
            for i in range(len(pts) - 1):
                ax, ay, ar = pts[i]
                bx, by, br1 = pts[i + 1]
                d, t, nx, ny = _dist_seg(px, py, ax, ay, bx, by)
                r = ar + (br1 - ar) * t
                u = d / max(0.5, r)
                if u < bu:
                    bu, bnx, bny, br, balong = u, nx, ny, r, i + t
            if bu > 1.0:
                continue

            nz = math.sqrt(max(0.0, 1.0 - bu * bu))
            ndl = bnx * lx + bny * ly
            shade = ndl * 0.72 + nz * 0.44
            twist = math.sin(balong * 2.1 + (bnx - bny) * 1.3)
            if twist > 0.52 and bu < 0.76:
                shade += 0.13
            elif twist < -0.55 and bu < 0.80:
                shade -= 0.15

            # Organic peeling dark bark sheath on lower trunk & root collar
            in_bark = False
            peel_lip = False
            if peel_y is not None:
                # Jagged organic V-tongues of dark bark climbing higher on shaded right & flanks
                tongue = (
                    peel_y
                    - 5.5 * max(0.0, bnx)
                    - 3.2 * abs(math.sin(px * 0.42 + 0.7))
                    + (3.5 if -0.48 <= bnx <= 0.08 else 0.0)
                )
                if py >= tongue:
                    in_bark = True
                    if py <= tongue + 1.5 and bu < 0.82:
                        peel_lip = True

            is_rim = bu >= max(0.68, 1.0 - 0.95 / max(1.4, br))
            if in_bark:
                if peel_lip:
                    mc.P(x, y, "wood", 5 if ndl >= -0.1 else 4)
                elif is_rim:
                    mc.P(x, y, "wood", 3 if (ndl >= 0.15 and sun_rim) else 0 if ndl < -0.25 else 1)
                else:
                    bt = 4 if shade >= 0.48 else 3 if shade >= 0.10 else 2 if shade >= -0.25 else 1
                    mc.P(x, y, "wood", max(0, min(5, bt + bias)))
                continue

            if is_rim:
                if ndl >= 0.12 and sun_rim:
                    # Selective sunlit rim: warm medium-light bone (no dark ring!)
                    mc.P(x, y, mat_lit, max(2, min(4, 3 + bias)))
                elif ndl >= -0.28:
                    mc.P(x, y, mat_shd, max(1, min(5, 2 + bias)))
                else:
                    mc.P(x, y, "wood", 1)
            else:
                if shade >= 0.62:
                    mc.P(x, y, mat_lit, max(2, min(5, 5 + bias)))
                elif shade >= 0.26:
                    mc.P(x, y, mat_lit, max(2, min(5, 4 + bias)))
                elif shade >= -0.06:
                    mc.P(x, y, mat_lit, max(1, min(5, 3 + bias)))
                elif shade >= -0.35:
                    mc.P(x, y, mat_shd, max(1, min(5, 3 + bias)))
                else:
                    mc.P(x, y, mat_shd, max(1, min(4, 2 + bias)))


def paint_burl(mc: MaterialCanvas, cx: float, cy: float, rx: float, ry: float, *, bias: int = 0) -> None:
    """Sculpt a 3D gnarled knuckle/burl mass with 45-deg top-left lighting."""
    lx, ly = -0.68, -0.73
    for y in range(max(0, int(cy - ry - 1)), min(mc.h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(mc.w, int(cx + rx + 2))):
            dx, dy = (x + 0.5 - cx) / max(0.5, rx), (y + 0.5 - cy) / max(0.5, ry)
            d2 = dx * dx + dy * dy
            if d2 > 1.0:
                continue
            ndl = dx * lx + dy * ly
            shade = ndl * 0.72 + math.sqrt(max(0.0, 1.0 - d2)) * 0.44
            if d2 >= 0.74:
                if ndl >= 0.12:
                    mc.P(x, y, "yellow", max(2, min(4, 3 + bias)))
                elif ndl >= -0.28:
                    mc.P(x, y, "cedar", 2)
                else:
                    mc.P(x, y, "wood", 1)
            else:
                t = 5 if shade >= 0.62 else 4 if shade >= 0.26 else 3 if shade >= -0.06 else 2
                mc.P(x, y, "yellow" if t >= 3 else "cedar", max(1, min(5, t + bias)))


def paint_top_cut(mc: MaterialCanvas, cx: float, cy: float, rx: float, ry: float, *, pith: bool = True) -> None:
    """Paint a 3/4 elliptical broken deadwood cross-section top plane with 1px front bevel."""
    for y in range(max(0, int(cy - ry - 1)), min(mc.h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(mc.w, int(cx + rx + 2))):
            dx, dy = (x + 0.5 - cx) / max(0.5, rx), (y + 0.5 - cy) / max(0.5, ry)
            d2 = dx * dx + dy * dy
            if d2 > 1.04:
                continue
            if d2 >= 0.70:
                if dy >= 0.15 and dx < 0.75:
                    mc.P(x, y, "cream", 6)
                elif dx + dy < 0.0:
                    mc.P(x, y, "yellow", 4)
                else:
                    mc.P(x, y, "cedar", 2)
            elif pith and d2 <= 0.22:
                mc.P(x, y, "wood", 2)
            else:
                mc.P(x, y, "yellow", 5 if (dx + dy < 0.18) else 4)


def paint_fungus_bracket(mc: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, facing: int = 1) -> None:
    """Paint a chunky 3/4 amber shelf polypore with 40% sunlit top cap & shaded gill underside."""
    for dx in range(-rx, rx + 1):
        if (dx / max(1.0, float(rx))) ** 2 <= 0.85 and mc.on(cx + dx, cy + ry + 1):
            mc.shift(cx + dx, cy + ry + 1, -2, keep=("ink", "cha", "aka"))
    for dy in range(0, ry + 2):
        for dx in range(-rx, rx + 1):
            nx, ny = dx / max(1.0, float(rx)), dy / max(1.0, float(ry + 1))
            if nx * nx + ny * ny <= 1.04:
                t = 1 if (ny >= 0.72 or abs(nx) >= 0.82) else 2 if (nx * facing > 0.2) else 3
                mc.P(cx + dx, cy + 1 + dy, "cha", t)
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            nx, ny = dx / max(1.0, float(rx)), dy / max(1.0, float(ry))
            d2 = nx * nx + ny * ny
            if d2 > 1.02:
                continue
            if d2 >= 0.72:
                if dy > 0 and dx < rx:
                    mc.P(cx + dx, cy + dy, "aka", 7)
                elif dx + dy <= 0:
                    mc.P(cx + dx, cy + dy, "cha", 7)
                else:
                    mc.P(cx + dx, cy + dy, "cha", 4)
            elif 0.22 <= d2 <= 0.48 and dy <= 0:
                mc.P(cx + dx, cy + dy, "aka", 5)
            else:
                mc.P(cx + dx, cy + dy, "cha", 7 if (dx + dy <= 0.15) else 6)


def build_rad_deadwood(ramps: PaletteRamps) -> MaterialCanvas:
    mc = MaterialCanvas(48, 64, ramps)

    # 1. Rear shaded depth roots & back deadwood sub-limbs (multi-layered 3D depth)
    paint_limb(mc, [(19.5, 49.5, 2.8), (13.5, 51.0, 2.2), (9.5, 53.0, 1.6)],
               mat_lit="cedar", mat_shd="wood", bias=-1, sun_rim=False, peel_y=47.0)
    paint_limb(mc, [(28.0, 49.5, 2.8), (34.0, 51.0, 2.2), (38.0, 52.5, 1.6)],
               mat_lit="cedar", mat_shd="wood", bias=-1, sun_rim=False, peel_y=47.0)
    paint_limb(mc, [(21.5, 23.0, 2.6), (17.5, 15.5, 2.0), (19.0, 9.5, 1.6)],
               mat_lit="cedar", mat_shd="wood", bias=0, sun_rim=False)
    paint_limb(mc, [(26.5, 24.5, 2.5), (30.5, 16.5, 2.0), (29.0, 10.0, 1.6)],
               mat_lit="cedar", mat_shd="wood", bias=-1, sun_rim=False)

    # 2. Asymmetric wind-blasted S-curved main trunk (with organic peeling dark bark base)
    paint_limb(
        mc,
        [(23.5, 53.5, 6.8), (21.5, 46.5, 6.1), (22.5, 39.0, 5.6), (25.0, 31.5, 5.9), (23.5, 25.0, 5.2)],
        peel_y=45.5,
    )
    paint_burl(mc, 20.5, 34.5, 4.3, 3.6)
    paint_burl(mc, 26.2, 28.5, 4.9, 4.0)
    paint_burl(mc, 21.5, 25.5, 4.5, 3.6)

    # 3. Asymmetric 7-lobe gnarled crown & chunky 3-5px twisted limbs (zero lollipop circles)
    # Tall swept left-center crown leader + high hooked bone claw
    paint_limb(mc, [(22.0, 23.5, 3.6), (16.5, 17.5, 3.0), (13.0, 11.0, 2.4), (15.0, 5.0, 1.8)])
    paint_burl(mc, 13.5, 12.0, 3.2, 2.6)
    paint_limb(mc, [(12.5, 12.5, 2.3), (7.5, 8.5, 1.8), (4.5, 10.5, 1.5)])
    paint_limb(mc, [(15.5, 16.5, 2.2), (9.0, 16.5, 1.8), (5.5, 19.0, 1.5)])

    # Crooked lower-left deadwood arm ending in sheared 3/4 cross-section stub
    paint_limb(mc, [(19.0, 31.5, 3.0), (12.0, 29.0, 2.5), (6.5, 31.0, 2.1), (5.0, 35.0, 1.9)])
    paint_top_cut(mc, 5.0, 35.4, 2.1, 1.5, pith=False)

    # Heavy wind-bent right bough + gnarled elbow burl + forked bleached tines
    paint_limb(mc, [(27.5, 27.0, 3.9), (34.5, 22.0, 3.2), (39.5, 15.5, 2.5), (43.0, 10.5, 1.8)])
    paint_burl(mc, 36.5, 19.5, 3.5, 2.8)
    paint_limb(mc, [(36.0, 18.0, 2.2), (34.5, 11.0, 1.7)])
    paint_limb(mc, [(38.5, 19.5, 2.1), (43.5, 18.5, 1.6)])

    # Lower-right gnarled horizontal limb with snapped 3/4 cylinder face
    paint_limb(mc, [(28.0, 32.0, 3.3), (35.5, 31.5, 2.7), (41.0, 34.0, 2.4), (42.5, 36.5, 2.2)])
    paint_top_cut(mc, 42.8, 36.8, 2.3, 1.7, pith=True)

    # Central broken heartwood saddle 3/4 top plane (unmistakable 3/4 view anchor)
    paint_limb(mc, [(24.0, 25.0, 3.9), (24.5, 20.0, 3.5)])
    paint_top_cut(mc, 24.5, 19.3, 3.6, 2.2, pith=True)

    # 4. Foreground splayed 3/4 buttress roots (chunky 3-5px organic claws with peeling bark)
    paint_limb(mc, [(19.5, 50.0, 3.5), (14.5, 54.5, 2.7), (10.5, 58.0, 1.9)], peel_y=48.0)
    paint_limb(mc, [(23.0, 51.5, 3.7), (21.5, 56.0, 2.9), (19.5, 59.0, 2.1)], peel_y=52.5)
    paint_limb(mc, [(27.0, 50.5, 3.5), (32.0, 54.8, 2.7), (36.0, 58.0, 1.9)],
               mat_lit="cedar", mat_shd="wood", bias=-1, sun_rim=False, peel_y=47.5)

    # 5. Deep hollow split trunk fissure, owl-knot cavity & sun-bleached bone catchlights
    for fy in range(41, 51):
        ox = 22 if fy < 46 else 21
        for dx in range(2 if 42 <= fy <= 49 else 1):
            if mc.on(ox + dx, fy):
                mc.P(ox + dx, fy, "darkwood", 0 if dx == 0 else 1)
        if mc.on(ox - 1, fy) and fy < 48:
            mc.P(ox - 1, fy, "yellow", 5)  # bright bleached wood split edge
    for ky in range(28, 31):
        for kx in range(23, 25):
            if mc.on(kx, ky):
                mc.P(kx, ky, "darkwood", 0 if kx == 23 else 1)
    mc.HL(23, 31, 2, "yellow", 4)

    # Contiguous 3-5px chalk-bone highlights on top-left sun-blasted limbs
    for px, py in (
        (14, 5), (13, 6), (13, 7), (12, 8), (12, 9),
        (7, 8), (8, 8), (9, 9), (10, 10),
        (10, 28), (11, 28), (12, 28), (13, 28),
        (39, 13), (40, 12), (41, 11),
    ):
        if mc.on(px, py):
            mc.P(px, py, "cream", 6)

    # Subtle chunky mutant lichen pads at shaded root crevices (wl06 biome tie-in)
    for lx_p, ly_p, lt in (
        (15, 54, 5), (16, 54, 5), (15, 55, 4), (16, 55, 3), (17, 55, 3),
        (26, 54, 4), (27, 54, 4), (27, 55, 3), (28, 55, 2),
    ):
        if mc.on(lx_p, ly_p):
            mc.P(lx_p, ly_p, "midori", lt)

    # 6. Amber fungus brackets (4 multi-shelf 3/4 polypore clusters)
    paint_fungus_bracket(mc, 18, 37, 3, 2, facing=-1)
    paint_fungus_bracket(mc, 20, 40, 4, 2, facing=-1)
    paint_fungus_bracket(mc, 29, 28, 4, 2, facing=1)
    paint_fungus_bracket(mc, 27, 31, 3, 2, facing=1)
    paint_fungus_bracket(mc, 28, 45, 4, 2, facing=1)
    paint_fungus_bracket(mc, 26, 48, 3, 1, facing=1)
    paint_fungus_bracket(mc, 15, 20, 3, 1, facing=-1)

    # 7. Grounded 2px opaque contact shadow pool beneath splayed roots
    for sy, x0, x1, it in ((57, 12, 35, 1), (58, 9, 37, 0), (59, 8, 38, 0), (60, 10, 36, 0), (61, 14, 32, 1)):
        for sx in range(x0, x1 + 1):
            if not mc.on(sx, sy):
                mc.P(sx, sy, "ink", it)

    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    target = OUT_DIR / "wl-w06-tree-rad-deadwood.png"
    mc = build_rad_deadwood(ramps)
    mc.save(target)
    print(f"Generated {target} ({mc.w}x{mc.h})")


if __name__ == "__main__":
    main()
