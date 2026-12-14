#!/usr/bin/env python3
"""wf03_b03 generator: Akkala giant crimson maple tree (OPRN v5 + Derek Yu v3.1)."""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"

ColorSpec = tuple[str, int]


def paint_span(mc: MaterialCanvas, x0: int, x1: int, y: int, col: ColorSpec) -> None:
    """Paint horizontal inclusive pixel span [x0..x1] at row y."""
    if x1 >= x0:
        mc.R(x0, y, x1 - x0 + 1, 1, col[0], col[1])


def paint_thick_limb(
    mc: MaterialCanvas,
    pts: list[tuple[int, int, int]],
    lit: ColorSpec,
    mid: ColorSpec,
    shd: ColorSpec,
    deep: ColorSpec,
) -> None:
    """Sculpt a chunky 3-6px woody branch/root along (x, y, half_w) control points."""
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            t = s / steps
            cx = int(round(x0 + (x1 - x0) * t))
            cy = int(round(y0 + (y1 - y0) * t))
            hw = max(1, int(round(w0 + (w1 - w0) * t)))
            for dy in range(-1, 2):
                for dx in range(-hw, hw + 1):
                    if abs(dx) == hw and abs(dy) == 1 and hw >= 2:
                        continue
                    if dy == -1 and dx <= 0:
                        c = lit
                    elif dx < 0 and dy <= 0:
                        c = lit
                    elif dx <= 0 and dy == 1:
                        c = mid
                    elif dx > 0 and dy <= 0:
                        c = mid if dx < hw else shd
                    else:
                        c = deep if dx >= hw - 1 else shd
                    mc.P(cx + dx, cy + dy, c[0], c[1])


def sculpt_maple_lobe(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    tones: tuple[ColorSpec, ColorSpec, ColorSpec, ColorSpec],
    *,
    tuck_under: ColorSpec | None = None,
    seed: int = 0,
) -> None:
    """Sculpt one 3D multi-tuft maple lobe out of stepped 2-5px leaf shelves (NO radial rings).

    Builds an arched, serrated maple bough mass lit from 45-deg top-left using explicit
    stepped horizontal/diagonal leaf tufts and jagged palmate wing projections, with zero
    dark outline ring on sunlit top-left edges.
    """
    hi, upper, mid, shd = tones
    # Row-by-row stepped polygon profile (stepped 2-3px ledges, never smooth ellipse curves)
    for dy in range(-ry, ry + 1):
        py = cy + dy
        v = dy / max(1.0, float(ry))
        # Arching maple tier profile: dome top + flared serrated skirts + hanging lower apron
        if dy == -ry:
            half_l = max(2, int(rx * 0.36))
            half_r = max(2, int(rx * 0.28))
        elif dy == -ry + 1:
            half_l = max(4, int(rx * 0.64))
            half_r = max(3, int(rx * 0.56))
        elif dy == ry:
            half_l = max(2, int(rx * 0.42))
            half_r = max(3, int(rx * 0.46))
        elif dy == ry - 1:
            half_l = max(4, int(rx * 0.74))
            half_r = max(4, int(rx * 0.78))
        else:
            # Stepped palmate maple serrations (2px shelf pairs, no 1px jitter)
            band = (dy + ry) // 2
            jut_l = 2 if (band + seed) % 2 == 0 else 0
            jut_r = 2 if (band + seed + 1) % 2 == 0 else 0
            arch = 1.0 - 0.16 * (v * v)
            half_l = max(4, int(round(rx * arch)) + jut_l)
            half_r = max(4, int(round(rx * arch)) + jut_r)

        x0 = cx - half_l
        x1 = cx + half_r
        w = x1 - x0 + 1

        # Optional 2px inter-lobe cast crevice tucked beneath lower-right overhang
        if tuck_under is not None and dy >= ry - 1:
            paint_span(mc, x0 + 3, x1, py + 2, tuck_under)

        # Divide row into 2-3 crisp stepped leaf-tuft segments (45-deg top-left lighting)
        step_shift = ((dy + ry) // 2 % 2) * 2
        if v <= -0.45:
            s1 = x0 + max(2, int(w * 0.56) - step_shift)
            paint_span(mc, x0, min(x1, s1), py, hi)
            if s1 + 1 <= x1:
                paint_span(mc, s1 + 1, x1, py, upper)
        elif v <= 0.08:
            s1 = x0 + max(2, int(w * 0.34) - step_shift)
            s2 = x0 + max(4, int(w * 0.74) - step_shift // 2)
            paint_span(mc, x0, min(x1, s1), py, hi)
            if s1 + 1 <= min(x1, s2):
                paint_span(mc, s1 + 1, min(x1, s2), py, upper)
            if s2 + 1 <= x1:
                paint_span(mc, s2 + 1, x1, py, mid)
        elif v <= 0.55:
            s1 = x0 + max(2, int(w * 0.30) + step_shift // 2)
            s2 = x0 + max(4, int(w * 0.68))
            paint_span(mc, x0, min(x1, s1), py, upper)
            if s1 + 1 <= min(x1, s2):
                paint_span(mc, s1 + 1, min(x1, s2), py, mid)
            if s2 + 1 <= x1:
                paint_span(mc, s2 + 1, x1, py, shd)
        else:
            s1 = x0 + max(2, int(w * 0.38))
            paint_span(mc, x0, min(x1, s1), py, mid)
            if s1 + 1 <= x1:
                paint_span(mc, s1 + 1, x1, py, shd)

    # Stamp 2-3 interior overlapping leaf-tuft shingles inside the lobe to break large spans
    tuft_y = cy - max(1, ry // 3)
    mc.R(cx - max(2, rx // 2), tuft_y, max(3, rx // 2), 2, hi[0], hi[1])
    mc.R(cx + 1, tuft_y + 2, max(3, rx // 2), 2, mid[0], mid[1])
    if ry >= 5:
        mc.R(cx - max(2, rx // 3), cy + 2, max(3, rx // 2), 2, upper[0], upper[1])
        mc.R(cx + 2, cy + max(2, ry // 2), max(3, rx // 2), 2, shd[0], shd[1])


def cleanup_single_pixel_noise(mc: MaterialCanvas, passes: int = 3) -> None:
    """Eliminate any isolated 1px tone speckles or interior 1-2px transparent pinholes."""
    for _ in range(passes):
        # Fill tiny interior 1-2px transparent pinholes completely enclosed by canopy/trunk
        for y in range(1, mc.h - 1):
            for x in range(1, mc.w - 1):
                if not mc.on(x, y):
                    up = mc.get(x, y - 1)
                    dn = mc.get(x, y + 1)
                    lf = mc.get(x - 1, y)
                    rt = mc.get(x + 1, y)
                    opaque_nbrs = [n for n in (up, dn, lf, rt) if n is not None]
                    if len(opaque_nbrs) >= 3 and up is not None and dn is not None:
                        best = Counter(opaque_nbrs).most_common(1)[0][0]
                        mc.P(x, y, best[0], best[1])

        updates: list[tuple[int, int, str, int]] = []
        for y in range(mc.h):
            for x in range(mc.w):
                cur = mc.get(x, y)
                if cur is None:
                    continue
                orth = [
                    mc.get(nx, ny)
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                    if 0 <= nx < mc.w and 0 <= ny < mc.h
                ]
                opaque_orth = [n for n in orth if n is not None]
                if not opaque_orth:
                    updates.append((x, y, "", -1))
                elif cur not in opaque_orth:
                    best = Counter(opaque_orth).most_common(1)[0][0]
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, tone in updates:
            mc.P(x, y, None if tone < 0 else mat, max(0, tone))


def build_akkala_crimson_maple(ramps: PaletteRamps) -> MaterialCanvas:
    """Generate wf-w03-tree-akkala-crimson (64x64 px = 4x4 tiles)."""
    mc = MaterialCanvas(64, 64, ramps)

    # Locked fable-city.json crimson, scarlet, darkwood, moss & grounded ink ramps
    M0, M1, M2, M3, M4 = ("maple", 0), ("maple", 1), ("maple", 2), ("maple", 3), ("maple", 4)
    R1, R2, R3, R4 = ("red", 1), ("red", 2), ("red", 3), ("red", 4)
    O3, O4 = ("orange", 3), ("orange", 4)
    DW0, DW1, DW2, DW3, DW4, DW5 = (
        ("darkwood", 0),
        ("darkwood", 1),
        ("darkwood", 2),
        ("darkwood", 3),
        ("darkwood", 4),
        ("darkwood", 5),
    )
    W4 = ("wood", 4)
    F0, F1, F2 = ("foliage", 0), ("foliage", 1), ("foliage", 2)
    MS1, MS2 = ("moss", 1), ("moss", 2)
    INK0, INK1 = ("ink", 0), ("ink", 1)

    # ── 1. Grounded Forest Turf & 2px Base Contact Shadow (y=54..61, x=12..52) ──
    for ry, x0, x1, col in (
        (54, 19, 45, F1),
        (55, 15, 49, F0),
        (56, 13, 51, F0),
        (57, 12, 52, INK1),
        (58, 13, 51, INK0),
        (59, 15, 49, INK0),
        (60, 19, 45, INK0),
    ):
        paint_span(mc, x0, x1, ry, col)

    for mx, my, mw, mh, mcol in (
        (14, 55, 4, 2, F2),
        (18, 54, 4, 2, MS2),
        (23, 55, 4, 2, F1),
        (36, 55, 5, 2, F1),
        (45, 55, 4, 2, MS1),
        (26, 58, 4, 2, F1),
        (35, 58, 4, 2, F0),
    ):
        mc.R(mx, my, mw, mh, mcol[0], mcol[1])

    # ── 2. Sturdy Ancient Darkwood Trunk, Forked Boughs & 3/4 Buttress Roots ──
    paint_thick_limb(mc, [(27, 41, 3), (21, 36, 2), (15, 32, 2)], DW5, DW3, DW2, DW1)
    paint_thick_limb(mc, [(31, 40, 3), (30, 34, 3), (28, 29, 2)], DW4, DW3, DW1, DW0)
    paint_thick_limb(mc, [(35, 41, 3), (42, 36, 2), (48, 33, 2)], DW3, DW2, DW1, DW0)

    trunk_profile = [
        (36, 24, 39),
        (37, 25, 39),
        (38, 25, 38),
        (39, 26, 38),
        (40, 26, 37),
        (41, 26, 37),
        (42, 25, 37),
        (43, 25, 37),
        (44, 25, 37),
        (45, 25, 38),
        (46, 25, 38),
        (47, 25, 38),
        (48, 24, 39),
        (49, 24, 39),
        (50, 23, 40),
        (51, 22, 41),
        (52, 21, 42),
        (53, 20, 43),
        (54, 19, 44),
    ]
    for ty, tx0, tx1 in trunk_profile:
        tw = tx1 - tx0 + 1
        for i in range(tw):
            u = i / max(1, tw - 1)
            if ty <= 40:
                c = DW2 if u < 0.28 else DW1 if u < 0.62 else DW0
            else:
                c = (
                    DW5
                    if u < 0.18
                    else DW4
                    if u < 0.38
                    else DW3
                    if u < 0.58
                    else DW2
                    if u < 0.78
                    else DW1
                    if u < 0.90
                    else DW0
                )
            mc.P(tx0 + i, ty, c[0], c[1])

    # Chunky vertical bark plates & 3/4 bark knot hollow
    mc.R(26, 43, 2, 7, W4[0], W4[1])
    mc.R(28, 41, 2, 5, DW4[0], DW4[1])
    mc.R(29, 49, 2, 5, DW2[0], DW2[1])
    mc.R(34, 41, 2, 11, DW1[0], DW1[1])
    mc.R(30, 44, 3, 4, DW1[0], DW1[1])
    mc.R(31, 45, 2, 2, DW0[0], DW0[1])
    mc.R(29, 46, 2, 2, DW4[0], DW4[1])
    mc.R(30, 48, 2, 1, DW4[0], DW4[1])

    # 5 Spreading 3/4 Buttress Roots
    paint_thick_limb(mc, [(24, 51, 2), (19, 54, 2), (15, 56, 1)], DW5, DW4, DW2, DW1)
    paint_thick_limb(mc, [(27, 52, 2), (24, 56, 2), (21, 58, 1)], W4, DW4, DW2, DW1)
    paint_thick_limb(mc, [(31, 52, 2), (31, 56, 2), (31, 59, 2)], DW4, DW3, DW2, DW0)
    paint_thick_limb(mc, [(35, 52, 2), (39, 56, 2), (42, 58, 1)], DW3, DW2, DW1, DW0)
    paint_thick_limb(mc, [(38, 51, 2), (44, 54, 2), (49, 56, 1)], DW3, DW2, DW0, DW0)

    mc.R(26, 55, 2, 3, DW1[0], DW1[1])
    mc.R(34, 55, 2, 3, DW0[0], DW0[1])
    for lx, ly, lw, lh, lcol in (
        (16, 57, 2, 2, R3),
        (24, 58, 3, 2, R4),
        (36, 58, 2, 2, R3),
        (44, 57, 3, 2, M4),
        (12, 56, 2, 1, O3),
    ):
        mc.R(lx, ly, lw, lh, lcol[0], lcol[1])
    mc.foot_shadow(14, 58, 36, h=2, mat="ink", t=0)

    # ── 3. Multi-Lobed 3/4 Crimson & Scarlet Maple Crown (8 Distinct 3D Masses) ──
    # Deep interior canopy core (frames upper bough forks without pinholes)
    sculpt_maple_lobe(mc, 31, 27, 17, 8, (M2, M1, M0, M0), seed=0)

    # Lobe 1: Back-upper right deep crimson shoulder
    sculpt_maple_lobe(mc, 43, 13, 10, 6, (R3, M3, M2, M1), tuck_under=M0, seed=1)
    # Lobe 2: Back-upper left vibrant scarlet wing
    sculpt_maple_lobe(mc, 17, 13, 10, 6, (R4, R3, R2, M2), tuck_under=M1, seed=2)
    # Lobe 3: Lower-left sweeping crimson-scarlet bough (curved hanging apron)
    sculpt_maple_lobe(mc, 13, 31, 10, 6, (R4, R3, M3, M1), tuck_under=M0, seed=3)
    # Lobe 4: Lower-right sweeping deep crimson bough (asymmetric lower hang)
    sculpt_maple_lobe(mc, 50, 31, 10, 6, (M4, M3, M2, M0), tuck_under=M0, seed=0)
    # Lobe 5: Mid-left projecting scarlet bough (overlaps Lobe 3 with V-crevice)
    sculpt_maple_lobe(mc, 17, 22, 11, 6, (O3, R4, R3, M2), tuck_under=M1, seed=1)
    # Lobe 6: Mid-right rich crimson bough (overlaps Lobe 4 with deep ruby tuck)
    sculpt_maple_lobe(mc, 45, 22, 11, 6, (R3, M4, R2, M1), tuck_under=M0, seed=2)
    # Lobe 7: Front-center lower crimson cluster (overlaps trunk junction in 3/4 depth)
    sculpt_maple_lobe(mc, 31, 30, 9, 6, (R3, R2, M2, M0), tuck_under=M0, seed=3)
    # Lobe 8: Front-center upper scarlet heart lobe
    sculpt_maple_lobe(mc, 31, 20, 10, 6, (R4, R3, R2, M1), tuck_under=M1, seed=0)
    # Lobe 9: Crown apex sunlit scarlet-crimson dome (45-deg top-left sun crest)
    sculpt_maple_lobe(mc, 27, 9, 11, 6, (O3, R4, R3, R1), tuck_under=M1, seed=1)

    # Crisp 2-4px sun-kissed scarlet/amber crown tufts & deep diagonal inter-lobe crevices
    accents = [
        # Sunlit top-left crown crest highlights (selective warm amber-vermilion accents)
        (21, 3, 4, 2, O4),
        (17, 5, 4, 2, O3),
        (23, 5, 5, 2, R4),
        (8, 10, 3, 2, R4),
        (6, 20, 4, 2, R4),
        (3, 29, 3, 2, R3),
        # Rich scarlet stepped leaf clusters inside mid lobes
        (14, 18, 5, 2, R4),
        (26, 16, 5, 2, R4),
        (39, 18, 4, 2, R3),
        (27, 26, 5, 2, R3),
        # Diagonal inter-lobe V-crevices separating the 3D bough masses
        (21, 26, 3, 2, M1),
        (23, 25, 3, 2, M1),
        (36, 25, 3, 2, M1),
        (38, 26, 4, 2, M0),
        (25, 14, 4, 2, M1),
        (35, 15, 4, 2, M1),
        (46, 27, 5, 2, M0),
        (11, 36, 5, 2, M0),
        (29, 36, 5, 2, M0),
        (48, 36, 5, 2, M0),
    ]
    for ax, ay, aw, ah, acol in accents:
        mc.R(ax, ay, aw, ah, acol[0], acol[1])

    cleanup_single_pixel_noise(mc, passes=3)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = {
        "wf-w03-tree-akkala-crimson": build_akkala_crimson_maple,
    }
    for piece_id, builder in targets.items():
        out_path = OUT_DIR / f"{piece_id}.png"
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Generated {out_path}")


if __name__ == "__main__":
    main()
