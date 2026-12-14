#!/usr/bin/env python3
"""Generator for beodeul_city forest ecosystem micro-batch bd_eco_b26 (4 sprites).

Targets (Derek Yu v3.1 + OPRN v5 craft mode):
  - bd-eco-rock-mushroom-nook (32x32 px = 2x2 tiles, formClass=B, decal=False)
  - bd-eco-rock-mossy-trio    (32x16 px = 2x1 tiles, formClass=B, decal=False)
  - bd-eco-rock-slate-step    (32x16 px = 2x1 tiles, formClass=C, decal=True)
  - bd-eco-rock-pebble-bed    (32x16 px = 2x1 tiles, formClass=C, decal=True)
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9"
sys.path.insert(0, f"{REPO_ROOT}/harness/object-gen-v2")

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = Path(f"{REPO_ROOT}/tiledata/beodeul-forest-ecosystem/palette_oak_ecosystem_24.json")
PIECES_DIR = Path(f"{REPO_ROOT}/tiledata/beodeul-forest-ecosystem/bd_eco_b26/pieces")


def _moss_tuft(
    mc: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    cast_shadow: bool = True,
) -> None:
    """Crisp stepped Keyaki-style moss lobe (top-left sunlit, zero dark top ring)."""
    for dy in range(h):
        in_l = 1 if (dy in (0, h - 1) and w >= 5) else 0
        in_r = 1 if ((dy == 0 and w >= 4) or (dy == h - 1 and w >= 5)) else 0
        for dx in range(in_l, w - in_r):
            if dx + dy <= max(1, (w + h) // 4):
                t = 5
            elif dx < (w * 3) // 5 and dy < max(1, h - 1):
                t = 4
            elif dx < w - 1 - in_r and dy < h - 1:
                t = 3
            elif dx == w - 1 - in_r and dy == h - 1 and w >= 5:
                t = 1
            else:
                t = 2
            mc.P(x + dx, y + dy, "moss", t)

    if w >= 5 and h >= 3:
        mc.R(x + 1, y, 2, 2, "moss", 5)
        mc.R(x + 3, y + 1, 2, 1, "moss", 4)

    if cast_shadow:
        for dx in range(1, w):
            cur = mc.get(x + dx, y + h)
            if cur is not None:
                if cur[0] == "stone":
                    mc.P(x + dx, y + h, "stone", max(0, cur[1] - 2))
                elif cur[0] == "moss" and cur[1] >= 3:
                    mc.P(x + dx, y + h, "moss", 1)


def _moss_cluster(mc: MaterialCanvas, lobes: list[tuple[int, int, int, int]], *, cast_shadow: bool = True) -> None:
    """Multi-lobed overlapping stepped moss mass with inter-lobe shadow pockets."""
    for idx, (lx, ly, lw, lh) in enumerate(lobes):
        _moss_tuft(mc, lx, ly, lw, lh, cast_shadow=cast_shadow)
        if idx > 0 and lw >= 4:
            for dx in range(1, lw - 1):
                below = mc.get(lx + dx, ly + lh)
                if below is not None and below[0] == "moss":
                    mc.P(lx + dx, ly + lh, "moss", 1)


def _sculpt_boulder(
    mc: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    top_h: int,
    seed: int,
    shadow_base: bool = True,
) -> None:
    """Stepped 3/4 slate boulder mass with 35-45% sunlit top plane & faceted front wall."""
    # 1. Sunlit 3/4 top plane (sel-out free on sunlit top-left crown)
    for dy in range(top_h):
        in_l = 2 if (dy == 0 and w >= 10) else (1 if dy <= 1 and w >= 6 else 0)
        in_r = 2 if (dy == 0 and w >= 9) else (1 if dy == 1 and w >= 6 else 0)
        for dx in range(in_l, w - in_r):
            _, gt = tex_cluster(x + dx, y + dy, "stone", 3, s=seed, scale=3, amt=0.34)
            if dx < (w * 2) // 5 and dy < max(2, top_h - 1):
                t = 4
            elif dx >= w - in_r - 2:
                t = 2
            else:
                t = max(3, min(4, gt))
            mc.P(x + dx, y + dy, "stone", t)

    # Crisp 2px-chunky sunlit front brow bevel along top-front lip
    bevel_w = max(2, (w * 3) // 5)
    mc.R(x + 1, y + top_h - 1, bevel_w, 1, "stone", 4)
    if w - bevel_w - 2 >= 2:
        mc.R(x + 1 + bevel_w, y + top_h - 1, w - bevel_w - 2, 1, "stone", 3)

    # 2. Shaded 3/4 front & right vertical rock facets
    front_h = h - top_h
    for fdy in range(front_h):
        py = y + top_h + fdy
        in_l = 1 if (fdy == front_h - 1 and w >= 7) else 0
        in_r = 1 if (fdy == front_h - 1 and w >= 6) else 0
        for dx in range(in_l, w - in_r):
            if dx < (w * 2) // 5:
                t = 2
            elif dx < (w * 3) // 4:
                t = 1
            else:
                t = 0
            # Overhang lip shadow directly beneath front bevel on shaded right half
            if fdy == 0 and dx >= w // 2:
                t = min(t, 1)
            if shadow_base and fdy == front_h - 1 and dx >= w // 3:
                t = 0
            mc.P(x + dx, y + top_h + fdy, "stone", t)

    # Stepped 2-4px natural slate strata blocks on front face (no 1px noise)
    if w >= 9 and front_h >= 4:
        mc.R(x + 2, y + top_h + 1, 3, 2, "stone", 3)
        mc.R(x + w // 2 - 1, y + top_h + front_h // 2, 3, 2, "stone", 0)


def _paint_mushroom(
    mc: MaterialCanvas,
    cx: int,
    cap_y: int,
    cap_w: int,
    cap_h: int,
    stalk_h: int,
    *,
    kind: str = "red",
) -> None:
    """Chunky 3/4 forest mushroom (>=2-3px stalk, 3D domed cap, optional 2px cream spots)."""
    stalk_w = 3 if cap_w >= 6 else 2
    sx = cx - stalk_w // 2
    sy = cap_y + cap_h

    # Stalk: lit cream left, warm shaded right, 1px gill shadow directly under cap
    for dy in range(stalk_h):
        mc.P(sx, sy + dy, "fungi", 2 if dy == 0 else 3)
        if stalk_w == 3:
            mc.P(sx + 1, sy + dy, "stone", 3 if dy == 0 else 4)
            mc.P(sx + 2, sy + dy, "stone", 2)
        else:
            mc.P(sx + 1, sy + dy, "stone", 2 if dy == 0 else 4)

    # Cap: 45-deg top-left shaded 3/4 dome
    x0 = cx - cap_w // 2
    for dy in range(cap_h):
        in_l = 1 if (dy == 0 and cap_w >= 5) else 0
        in_r = 1 if (dy == 0 and cap_w >= 5) else 0
        for dx in range(in_l, cap_w - in_r):
            if kind == "red":
                # Crimson/russet cap (fungi 0..1, warm catchlight 2 on top-left)
                if dx <= cap_w // 3 and dy <= 1:
                    t = 2 if (dx == in_l + 1 and dy == 0) else 1
                elif dx < (cap_w * 2) // 3 and dy < cap_h - 1:
                    t = 1
                else:
                    t = 0
            else:
                # Golden-amber bolete cap (fungi 1..3)
                if dx <= cap_w // 3 and dy <= 1:
                    t = 3 if dy == 0 else 2
                elif dx < (cap_w * 3) // 4 and dy < cap_h - 1:
                    t = 2
                else:
                    t = 1 if dy < cap_h - 1 else 0
            mc.P(x0 + dx, cap_y + dy, "fungi", t)

    # Chunky 2px cream spots on larger red Amanita cap (never 1px salt-and-pepper)
    if kind == "red" and cap_w >= 7 and cap_h >= 4:
        mc.R(x0 + 1, cap_y + 1, 2, 1, "fungi", 3)
        mc.R(x0 + 4, cap_y + 2, 2, 1, "stone", 4)


def gen_rock_mushroom_nook(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-rock-mushroom-nook (32x32, formClass=B, decal=False)."""
    mc = MaterialCanvas(32, 32, ramps)

    # 1. Back-center/right main overhanging slate outcrop (x=8..28, y=2..23)
    _sculpt_boulder(mc, 8, 2, 20, 21, top_h=8, seed=17)
    # Additional upper-right stepped crown slab for organic multi-lobed silhouette
    _sculpt_boulder(mc, 14, 1, 11, 10, top_h=5, seed=23, shadow_base=False)

    # 2. Left protective wing boulder (staggered forward, x=2..12, y=8..25)
    _sculpt_boulder(mc, 2, 8, 11, 17, top_h=6, seed=31)
    # Inter-boulder vertical cleft seam
    mc.R(12, 10, 2, 7, "stone", 0)

    # 3. Right lower cheek stone framing the damp alcove (x=22..30, y=14..26)
    _sculpt_boulder(mc, 22, 14, 8, 12, top_h=5, seed=43)

    # 4. Carve deep damp rock nook hollow under overhanging brow (x=10..22, y=12..26)
    mc.R(11, 11, 10, 2, "stone", 1)  # thick stone brow lintel
    mc.R(11, 13, 11, 11, "stone", 0)  # recessed damp alcove interior
    mc.R(13, 13, 8, 8, "moss", 0)    # deepest wet shadow pocket inside nook
    mc.R(10, 22, 13, 4, "moss", 1)   # damp mossy humus floor of the nook
    mc.R(11, 26, 11, 1, "moss", 0)   # dark humus lip grounding the nook floor

    # 5. Stepped Keyaki-style moss mantle on upper-left brow & damp base cushions
    _moss_cluster(
        mc,
        [
            (10, 3, 6, 4),
            (6, 4, 7, 4),
            (4, 7, 6, 4),
            (14, 6, 6, 3),
        ],
    )
    _moss_cluster(mc, [(3, 21, 6, 4), (23, 22, 6, 4)], cast_shadow=False)

    # 6. Small shelf bracket fungus on shaded right rock cheek (4x3px chunky)
    mc.R(23, 12, 3, 1, "fungi", 3)
    mc.R(23, 13, 4, 1, "fungi", 2)
    mc.R(24, 14, 3, 1, "fungi", 1)

    # 7. Sheltered red & amber mushroom family inside the nook (staggered Y-depth)
    # Back-left hero red spotted mushroom
    _paint_mushroom(mc, cx=14, cap_y=15, cap_w=7, cap_h=4, stalk_h=7, kind="red")
    # Foreground-right golden-amber bolete mushroom
    _paint_mushroom(mc, cx=20, cap_y=18, cap_w=6, cap_h=4, stalk_h=5, kind="amber")
    # Foreground-left young red-russet sprout tucked by the left boulder toe
    _paint_mushroom(mc, cx=9, cap_y=21, cap_w=4, cap_h=3, stalk_h=3, kind="red")

    # 8. Grounded 2px opaque contact shadow (decal=False)
    mc.foot_shadow(3, 25, 8, h=2, mat="moss", t=0)
    mc.foot_shadow(8, 27, 16, h=2, mat="moss", t=0)
    mc.foot_shadow(22, 26, 8, h=2, mat="moss", t=0)
    return mc


def gen_rock_mossy_trio(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-rock-mossy-trio (32x16, formClass=B, decal=False)."""
    mc = MaterialCanvas(32, 16, ramps)

    # Staggered Y-depth triad (back-center eldest -> mid-right second -> front-left youngest)
    # 1. Eldest brother boulder (back-center, y=1..12, w=14, h=11)
    _sculpt_boulder(mc, 8, 1, 14, 11, top_h=5, seed=51)

    # 2. Second brother stone (mid-right, overlapping forward-right, y=4..13, w=12, h=9)
    mc.R(18, 5, 2, 7, "stone", 0)  # deep occlusion crevice behind overlap
    _sculpt_boulder(mc, 19, 4, 11, 9, top_h=4, seed=67)

    # 3. Youngest brother stone (foreground-left, overlapping forward-left, y=6..14, w=11, h=8)
    mc.R(8, 6, 5, 2, "stone", 0)  # occlusion pocket under overlap onto eldest stone
    _sculpt_boulder(mc, 2, 6, 11, 8, top_h=4, seed=79)

    # 4. Multi-lobed stepped moss cushions linking the three brother stones
    _moss_cluster(
        mc,
        [
            (11, 1, 6, 3),
            (8, 2, 5, 4),
            (18, 4, 6, 3),
            (3, 6, 5, 3),
        ],
    )
    # Damp basal moss tuft nestled in the front hollow between stones 1, 2, and 3
    _moss_tuft(mc, 13, 10, 6, 4, cast_shadow=False)

    # 5. Grounded 2px opaque contact shadow hugging staggered bottom base (decal=False)
    mc.foot_shadow(10, 12, 10, h=2, mat="moss", t=0)
    mc.foot_shadow(19, 13, 10, h=2, mat="moss", t=0)
    mc.foot_shadow(3, 14, 10, h=2, mat="moss", t=0)
    return mc


def _paint_slate_slab(
    mc: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    tread_h: int,
    riser_h: int,
    *,
    seed: int,
) -> None:
    """Broad flat walkable 3/4 slate stepping slab (decal=True: subtle lower-right tuck only)."""
    # Broad flat 3/4 walkable top tread (sel-out free sunlit top-left)
    for dy in range(tread_h):
        in_l = 2 if dy == 0 else (1 if dy in (1, tread_h - 1) else 0)
        in_r = 2 if dy == 0 else (1 if dy == tread_h - 1 else 0)
        for dx in range(in_l, w - in_r):
            _, gt = tex_cluster(x + dx, y + dy, "stone", 3, s=seed, scale=4, amt=0.30)
            if (dy == 0 and dx < (w * 2) // 3) or (dx <= in_l + 1 and dy < tread_h - 1):
                t = 4
            elif dx >= w - in_r - 2 and dy >= 2:
                t = 2
            else:
                t = max(3, min(4, gt))
            mc.P(x + dx, y + dy, "stone", t)

    # Chunky 2px horizontal slate cleavage step & sunlit front tread bevel
    if w >= 12 and tread_h >= 5:
        mc.R(x + 4, y + 2, 5, 2, "stone", 4)
        mc.R(x + w // 2, y + tread_h // 2, 5, 1, "stone", 2)
    mc.R(x + 2, y + tread_h - 1, max(3, (w * 3) // 5), 1, "stone", 4)

    # Low layered slate front riser thickness (2-3px)
    for rdy in range(riser_h):
        py = y + tread_h + rdy
        in_l = 1 if rdy == riser_h - 1 else 0
        in_r = 1 if rdy == riser_h - 1 else 0
        for dx in range(in_l, w - in_r):
            if dx < (w * 2) // 5:
                t = 2
            elif dx < (w * 4) // 5:
                t = 1
            else:
                t = 0
            mc.P(x + dx, py, "stone", t)

    # Subtle 1px lower-right contact tuck under raised front-right lip (NO heavy box foot_shadow)
    tuck_x = x + w // 2
    tuck_w = max(2, w - w // 2 - 2)
    for dx in range(tuck_w):
        if not mc.on(tuck_x + dx, y + tread_h + riser_h):
            mc.P(tuck_x + dx, y + tread_h + riser_h, "stone", 0)


def gen_rock_slate_step(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-rock-slate-step (32x16, formClass=C, decal=True)."""
    mc = MaterialCanvas(32, 16, ramps)

    # 1. Upper-left feeder slate step slab embedded in forest slope (x=2..15, y=2..10)
    _paint_slate_slab(mc, 2, 2, 14, tread_h=6, riser_h=2, seed=91)

    # 2. Overlap seam shadow & main wide foreground stepping flagstone (x=8..29, y=4..13)
    mc.R(8, 4, 7, 1, "stone", 1)
    _paint_slate_slab(mc, 8, 4, 22, tread_h=7, riser_h=2, seed=107)

    # 3. Encroaching stepped moss tufts along outer clefts (leaving central tread open & walkable)
    _moss_cluster(
        mc,
        [
            (11, 2, 5, 3),
            (23, 3, 6, 3),
            (4, 7, 5, 4),
        ],
    )
    _moss_tuft(mc, 25, 10, 5, 3, cast_shadow=False)
    return mc


def _paint_pebble(
    mc: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    warm: bool = False,
) -> None:
    """Chunky 3/4 forest cobble (4x4 to 8x6px, clear top plane + 1px lower-right contact)."""
    top_h = max(2, (h * 3) // 5)
    for dy in range(h):
        in_l = 1 if (dy in (0, h - 1) and w >= 5) else 0
        in_r = 1 if (dy in (0, h - 1) and w >= 5) else 0
        for dx in range(in_l, w - in_r):
            if dy < top_h:
                if dx < max(2, (w * 3) // 5) and dy < max(1, top_h - 1):
                    t = 4
                elif dx >= w - in_r - 1 and w >= 5:
                    t = 2
                else:
                    t = 3
            else:
                if dx < w // 2:
                    t = 2
                elif dx < w - in_r - 1:
                    t = 1
                else:
                    t = 0
            mc.P(x + dx, y + dy, "stone", t)

    if warm and w >= 6 and h >= 5:
        mc.R(x + 2, y + 1, 2, 2, "stone", 3)

    # Subtle 1px lower-right contact shadow on transparent ground (decal=True organic blend)
    for dx in range(max(1, w // 2), w):
        if not mc.on(x + dx, y + h):
            mc.P(x + dx, y + h, "stone", 0)


def gen_rock_pebble_bed(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-rock-pebble-bed (32x16, formClass=C, decal=True)."""
    mc = MaterialCanvas(32, 16, ramps)

    # 7 staggered chunky 3/4 cobbles (back-to-front Y order, zero 1px confetti)
    _paint_pebble(mc, 21, 2, 7, 5, warm=True)   # 1. Back-right flat river cobble
    _paint_pebble(mc, 4, 3, 7, 5)               # 2. Back-left slate pebble
    _paint_pebble(mc, 14, 4, 6, 4, warm=True)   # 3. Mid-center stepping pebble

    # Moss tufts tucked into damp pockets behind foreground stones
    _moss_tuft(mc, 10, 4, 5, 3, cast_shadow=True)
    _moss_tuft(mc, 19, 6, 5, 3, cast_shadow=True)

    _paint_pebble(mc, 7, 7, 8, 5, warm=True)    # 4. Main foreground-left chunky cobble
    _paint_pebble(mc, 2, 8, 4, 4)               # 5. Small outer-left chunky pebble
    _paint_pebble(mc, 23, 8, 7, 5)              # 6. Main foreground-right cobble
    _paint_pebble(mc, 15, 10, 5, 4)             # 7. Foreground center-right cobble

    # Foreground damp moss sprout tying left cluster together
    _moss_tuft(mc, 5, 11, 4, 3, cast_shadow=False)
    return mc


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    PIECES_DIR.mkdir(parents=True, exist_ok=True)

    targets = {
        "bd-eco-rock-mushroom-nook": gen_rock_mushroom_nook,
        "bd-eco-rock-mossy-trio": gen_rock_mossy_trio,
        "bd-eco-rock-slate-step": gen_rock_slate_step,
        "bd-eco-rock-pebble-bed": gen_rock_pebble_bed,
    }
    for slug, builder in targets.items():
        out_path = PIECES_DIR / f"{slug}.png"
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
