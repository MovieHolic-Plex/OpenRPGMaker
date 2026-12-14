#!/usr/bin/env python3
"""Generator for beodeul_city forest ecosystem micro-batch bd_eco_b21.

Produces:
  - bd-eco-log-bridge-ns.png (32x80 px = 2x5 tiles, formClass=B, decal=False)
    North-south 3/4 mossy fallen trunk bridge with flattened top bark walkway.
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_oak_ecosystem_24.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def _trunk_x_offset(y: int) -> int:
    """Subtle organic bow along the 80px fallen oak trunk (chunky multi-row steps)."""
    if y < 19:
        return 0
    if y < 38:
        return -1
    if y < 56:
        return 0
    if y < 67:
        return 1
    return 0


def _paint_moss_tuft_lobe(
    mc: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    cast_shadow: bool = True,
) -> None:
    """Single crisp stepped Keyaki-style moss sub-lobe (not a smooth oval, sel-out top-left)."""
    for dy in range(h):
        # Stepped pixel silhouette corners (chunky 2-4px tuft steps)
        in_l = 1 if (dy in (0, h - 1) and w >= 5) else 0
        in_r = 1 if (dy == 0 and w >= 4) or (dy == h - 1 and w >= 6) else 0
        for dx in range(in_l, w - in_r):
            # 45-deg top-left stepped value planes (distinct value steps, zero concentric rings)
            if dx + dy <= (w + h) // 4:
                t = 5
            elif dx < (w * 3) // 5 and dy < h - 2:
                t = 4
            elif dx < w - 2 and dy < h - 1:
                t = 3
            elif dx == w - 1 - in_r and dy >= h - 2:
                t = 0
            else:
                t = 2 if dy < h - 1 else 1
            mc.P(x + dx, y + dy, "moss", t)

    # Extra stepped 2x2 leaf/moss crown notch on top-left
    if w >= 5 and h >= 4:
        mc.R(x + 1, y, 2, 2, "moss", 5)
        mc.R(x, y + 1, 2, 2, "moss", 5)
        mc.R(x + 2, y + 1, 2, 2, "moss", 4)

    # Crisp 1px cast shadow under bottom-right overhang
    if cast_shadow:
        for dx in range(2, w):
            px, py = x + dx, y + h
            cur = mc.get(px, py)
            if cur is not None and cur[0] in ("bark", "wood"):
                mc.P(px, py, cur[0], 0)
            elif cur is not None and cur[0] == "stone":
                mc.P(px, py, "stone", 0)
            elif cur is not None and cur[0] == "moss" and cur[1] >= 3:
                mc.P(px, py, "moss", 1)


def _paint_moss_cluster(
    mc: MaterialCanvas,
    lobes: list[tuple[int, int, int, int]],
) -> None:
    """Multi-lobed overlapping stepped 3D moss cluster with inter-lobe crevices."""
    # Paint back/lower lobes first, then overlapping upper-left front/crown lobes
    for idx, (lx, ly, lw, lh) in enumerate(lobes):
        _paint_moss_tuft_lobe(mc, lx, ly, lw, lh, cast_shadow=True)
        # Carve a 2-3px inter-lobe crevice shadow where this lobe overlaps an earlier lobe
        if idx > 0:
            for dx in range(1, lw - 1):
                cur = mc.get(lx + dx, ly + lh - 1)
                below = mc.get(lx + dx, ly + lh)
                if cur and below and below[0] == "moss":
                    mc.P(lx + dx, ly + lh, "moss", 1)


def _paint_shelf_fungus(mc: MaterialCanvas, x: int, y: int, wide: bool = True) -> None:
    """Chunky 3/4 bracket/shelf fungus (4-5px wide x 3px tall, lit top + pore underside)."""
    w = 5 if wide else 4
    for dx in range(1, w + 1):
        cur = mc.get(x + dx, y + 3)
        if cur is not None and cur[0] in ("bark", "wood"):
            mc.P(x + dx, y + 3, cur[0], 0)
    mc.R(x, y, w - 1, 1, "fungi", 3)
    mc.P(x + w - 1, y, "fungi", 2)
    mc.R(x, y + 1, 2, 1, "fungi", 3)
    mc.R(x + 2, y + 1, w - 2, 1, "fungi", 2)
    mc.R(x + 1, y + 2, w - 2, 1, "fungi", 1)
    mc.P(x + w - 1, y + 2, "fungi", 0)


def _paint_bank_boulder(mc: MaterialCanvas, x: int, y: int, w: int, h: int) -> None:
    """Chunky 3/4 mossy slate bank stone with 45% top plane + vertical front face."""
    top_h = max(3, int(round(h * 0.46)))
    for dy in range(top_h):
        inset = 1 if dy == 0 else 0
        for dx in range(inset, w - inset):
            t = 4 if (dx < w * 0.6 and dy < top_h - 1) else 3
            if dx >= w - 2:
                t = 2
            mc.P(x + dx, y + dy, "stone", t)
    mc.R(x + 1, y + top_h - 1, max(2, w - 3), 1, "stone", 4)
    for dy in range(top_h, h):
        inset = 1 if dy == h - 1 else 0
        for dx in range(inset, w - inset):
            t = 2 if dx < w * 0.45 else 1
            if dx >= w - 2 or dy == h - 1:
                t = 0
            mc.P(x + dx, y + dy, "stone", t)


def _paint_root_limb(
    mc: MaterialCanvas,
    pts: list[tuple[int, int, int]],
) -> None:
    """Contiguous row-by-row chunky 3-5px 3/4 root buttress (lit top-left, shaded underside)."""
    for idx, (rx, ry, rw) in enumerate(pts):
        for dx in range(rw):
            if dx == 0:
                t = 3
            elif dx == 1 and rw >= 4:
                t = 3 if idx < len(pts) - 2 else 2
            elif dx < rw - 1:
                t = 2 if dx <= rw // 2 else 1
            else:
                t = 0
            mc.P(rx + dx, ry, "bark", t)
        if idx == len(pts) - 1:
            for dx in range(1, rw):
                mc.P(rx + dx, ry, "bark", 0)


def build_log_bridge_ns(ramps: PaletteRamps) -> MaterialCanvas:
    """Build bd-eco-log-bridge-ns (32x80 px = 2x5 tiles)."""
    mc = MaterialCanvas(32, 80, ramps)

    # 1. Bank anchor stones at North (top) and South (bottom) stream banks
    _paint_bank_boulder(mc, 1, 6, 8, 6)
    _paint_bank_boulder(mc, 23, 7, 8, 6)
    _paint_bank_boulder(mc, 1, 66, 8, 7)
    _paint_bank_boulder(mc, 23, 65, 8, 8)

    # 2. North bank splayed root buttresses (contiguous every row, 3-5px wide)
    _paint_root_limb(
        mc,
        [
            (7, 2, 4),
            (6, 3, 4),
            (5, 4, 4),
            (4, 5, 4),
            (3, 6, 4),
            (2, 7, 4),
            (2, 8, 3),
        ],
    )
    _paint_root_limb(
        mc,
        [
            (13, 1, 5),
            (13, 2, 5),
            (12, 3, 6),
            (12, 4, 6),
        ],
    )
    _paint_root_limb(
        mc,
        [
            (20, 3, 4),
            (21, 4, 4),
            (22, 5, 4),
            (23, 6, 5),
            (24, 7, 5),
            (25, 8, 4),
            (26, 9, 3),
        ],
    )

    # 3. Main North-South fallen oak trunk body (y=4..70)
    #    - Left sunlit rounded bark wall: 4px (x_left .. x_left+3)
    #    - Flattened 3/4 top adze-hewn bark walkway: 11px (x_left+4 .. x_left+14)
    #    - Right shaded 3/4 cylinder bark wall: 6px (x_left+15 .. x_left+20)
    for y in range(4, 71):
        ox = _trunk_x_offset(y)
        x_left = 6 + ox
        w_walk = 11

        # Left sunlit bark shoulder (sel-out bark[1..2], never pitch-dark on sunlit left)
        mc.P(x_left, y, "bark", 1 if (y // 7) % 2 == 0 else 2)
        mc.P(x_left + 1, y, "bark", 2 if (y // 6) % 3 == 0 else 3)
        mc.P(x_left + 2, y, "bark", 3)
        mc.P(x_left + 3, y, "bark", 1 if (y // 5) % 3 == 1 else 2)  # bark rim groove

        # Flattened 3/4 top walkway (warm lit oak bark/hewn wood plane)
        wx0 = x_left + 4
        for i in range(w_walk):
            if i in (0, 1):
                t = 3  # sunlit left bevel strip of flat walkway
            elif i == w_walk - 1:
                t = 1  # crisp right step-down lip onto curved shaded side
            elif i == w_walk - 2:
                t = 2
            else:
                t = 3
            mc.P(wx0 + i, y, "bark", t)

        # Long flowing wood-grain bands on flattened top walkway (2px x 7-11px strips, not checker blocks)
        if 8 <= y <= 18 or 34 <= y <= 45 or 56 <= y <= 65:
            mc.R(wx0 + 3, y, 2, 1, "bark", 2)
        if 16 <= y <= 28 or 44 <= y <= 55:
            mc.R(wx0 + 6, y, 2, 1, "bark", 2)
        if 22 <= y <= 31 or 50 <= y <= 58:
            mc.R(wx0 + 4, y, 2, 1, "bark", 2)
        # Deep longitudinal hewn grain crevices (2px x 5px)
        if 12 <= y <= 16:
            mc.R(wx0 + 5, y, 2, 1, "bark", 1)
        elif 29 <= y <= 33:
            mc.R(wx0 + 7, y, 2, 1, "bark", 1)
        elif 46 <= y <= 50:
            mc.R(wx0 + 3, y, 2, 1, "bark", 1)

        # Sunlit sapwood edge catchlights along left bevel of flattened walkway (2px x 5-6px)
        if (11 <= y <= 15) or (26 <= y <= 31) or (43 <= y <= 48) or (59 <= y <= 63):
            mc.R(wx0, y, 2, 1, "fungi", 2)

        # Right shaded curved cylinder bark wall (3D cylindrical rolloff + bark fissures)
        rx0 = wx0 + w_walk
        mc.P(rx0, y, "bark", 2 if (y // 7) % 2 == 0 else 1)
        mc.P(rx0 + 1, y, "bark", 1)
        mc.P(rx0 + 2, y, "bark", 1 if (y // 6) % 3 != 0 else 0)
        mc.P(rx0 + 3, y, "bark", 0 if (y // 5) % 2 == 0 else 1)
        mc.P(rx0 + 4, y, "bark", 0)
        if 15 <= y <= 59:
            mc.P(rx0 + 5, y, "bark", 0)

    # 4. Chunky broken side branch stubs mid-span (4-5px thick, lit top + shaded bottom)
    mc.R(2, 34, 4, 2, "bark", 3)
    mc.R(1, 36, 4, 2, "bark", 2)
    mc.R(2, 38, 4, 2, "bark", 1)
    mc.R(3, 40, 3, 1, "bark", 0)

    mc.R(26, 45, 3, 2, "bark", 2)
    mc.R(27, 47, 4, 2, "bark", 1)
    mc.R(26, 49, 4, 2, "bark", 0)

    # 5. North threshold lip (hewn step onto north bank, y=3..5)
    mc.R(10, 3, 7, 2, "bark", 3)
    mc.R(17, 3, 4, 2, "bark", 2)
    mc.R(10, 5, 7, 1, "fungi", 2)

    # 6. South 3/4 front cross-section face & staggered hollow heartwood core (y=68..75)
    mc.R(9, 68, 8, 1, "fungi", 3)
    mc.R(17, 68, 5, 1, "fungi", 2)
    mc.R(8, 69, 15, 1, "bark", 1)

    cross_rows = [
        (70, 7, 24),
        (71, 7, 24),
        (72, 7, 24),
        (73, 8, 23),
        (74, 9, 22),
        (75, 11, 20),
    ]
    for cy, cx0, cx1 in cross_rows:
        for cx in range(cx0, cx1 + 1):
            if cx <= cx0 + 1:
                mc.P(cx, cy, "bark", 2 if cy <= 72 else 1)
            elif cx >= cx1 - 1 or cy >= 74:
                mc.P(cx, cy, "bark", 0)
            elif cx <= 14 and cy <= 72:
                mc.P(cx, cy, "fungi", 2)
            else:
                mc.P(cx, cy, "bark", 3 if cx < 18 else 1)

    # Staggered dark hollow core with inner wall/soffit thickness
    mc.R(13, 71, 6, 3, "moss", 0)
    mc.R(14, 74, 4, 1, "moss", 0)
    mc.R(12, 71, 1, 3, "bark", 1)
    mc.R(13, 70, 5, 1, "bark", 1)
    mc.R(18, 72, 2, 2, "bark", 2)

    # 7. South splayed root buttresses (contiguous every row y=63..75 gripping south bank!)
    _paint_root_limb(
        mc,
        [
            (7, 63, 4),
            (6, 64, 4),
            (6, 65, 4),
            (5, 66, 4),
            (5, 67, 4),
            (4, 68, 5),
            (4, 69, 4),
            (3, 70, 4),
            (3, 71, 4),
            (2, 72, 4),
            (2, 73, 4),
            (2, 74, 3),
        ],
    )
    _paint_root_limb(
        mc,
        [
            (21, 63, 4),
            (22, 64, 4),
            (22, 65, 4),
            (23, 66, 4),
            (23, 67, 5),
            (24, 68, 5),
            (24, 69, 5),
            (25, 70, 5),
            (25, 71, 5),
            (26, 72, 4),
            (26, 73, 4),
            (27, 74, 3),
        ],
    )

    # 8. Grounded 2px opaque contact shadows at North & South bank anchors (decal=False)
    mc.foot_shadow(1, 73, 8, h=2, mat="moss", t=0)
    mc.foot_shadow(9, 75, 14, h=2, mat="moss", t=0)
    mc.foot_shadow(23, 73, 8, h=2, mat="moss", t=0)
    mc.foot_shadow(1, 12, 7, h=2, mat="moss", t=0)
    mc.foot_shadow(24, 13, 7, h=2, mat="moss", t=0)

    # 9. Multi-lobed stepped 3D moss clusters (6 asymmetric multi-lobe clusters along edges,
    #    keeping central flattened bark walkway cleanly open!)
    # North-left 3-lobe moss cluster draping over root & shoulder
    _paint_moss_cluster(mc, [(5, 8, 6, 5), (2, 6, 5, 5), (4, 5, 6, 4)])
    # North-right 2-lobe moss cluster on shaded trunk shoulder + boulder
    _paint_moss_cluster(mc, [(23, 9, 6, 5), (20, 7, 5, 4)])
    # Upper-mid left 2-lobe moss cluster
    _paint_moss_cluster(mc, [(4, 21, 6, 5), (5, 19, 5, 4)])
    # Mid-right 3-lobe cascading moss cluster draping down shaded cylinder wall
    _paint_moss_cluster(mc, [(22, 29, 6, 6), (20, 26, 6, 5), (23, 25, 5, 4)])
    # Lower-mid left moss cluster on stub branch & trunk edge
    _paint_moss_cluster(mc, [(3, 51, 6, 5), (2, 33, 5, 4), (4, 49, 5, 4)])
    # South-right 2-lobe moss cluster above south root buttress
    _paint_moss_cluster(mc, [(23, 59, 6, 5), (21, 57, 5, 4)])

    # 10. Overlapping 3/4 bracket / shelf fungi pairs on shaded bark & root pocket
    _paint_shelf_fungus(mc, 21, 16, wide=True)
    _paint_shelf_fungus(mc, 23, 18, wide=False)
    _paint_shelf_fungus(mc, 22, 38, wide=True)
    _paint_shelf_fungus(mc, 21, 51, wide=True)
    _paint_shelf_fungus(mc, 23, 53, wide=False)
    _paint_shelf_fungus(mc, 5, 62, wide=False)

    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    target = OUT_DIR / "bd-eco-log-bridge-ns.png"
    mc = build_log_bridge_ns(ramps)
    mc.save(target)
    print(f"Generated {target} ({mc.w}x{mc.h})")


if __name__ == "__main__":
    main()
