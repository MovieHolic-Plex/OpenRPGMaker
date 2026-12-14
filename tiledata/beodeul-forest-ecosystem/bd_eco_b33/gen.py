#!/usr/bin/env python3
"""Generator for beodeul_city forest ecosystem micro-batch bd_eco_b33 (4 forest ruin sprites)."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_oak_ecosystem_24.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b33/pieces"


def _stone_slab(
    mc: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    cut_tl: int = 1,
    cut_tr: int = 1,
    cut_br: int = 1,
    top_bias: int = 4,
    seed: int = 7,
    plates: tuple[tuple[int, int, int, int, int], ...] = (),
    cracks: tuple[tuple[int, int, int], ...] = (),
) -> None:
    """Sculpt a 3/4 faceted stone block with sel-out sunlit top-left crown & 30-45% top plane."""
    for dy in range(top_h):
        in_l = max(0, cut_tl - dy)
        in_r = max(0, cut_tr - dy)
        if dy == top_h - 1 and w >= 9:
            in_l, in_r = max(in_l, 1), max(in_r, 1)
        for dx in range(in_l, max(in_l, w - in_r)):
            bt = top_bias if (dx * 2 + dy < int(w * 1.35)) else max(2, top_bias - 1)
            if dx >= w - in_r - 2 and top_bias >= 3:
                bt = max(2, top_bias - 1)
            _, ct = tex_cluster(x + dx, y + dy, "stone", bt, s=seed, scale=3, amt=0.28)
            ct = max(3, ct) if (dy <= 1 and dx <= w // 2) else max(2, min(4, ct))
            mc.P(x + dx, y + dy, "stone", ct)

    for px, py, pw, ph, pt in plates:
        mc.R(x + px, y + py, pw, ph, "stone", pt)

    bev_l = 1 if w >= 9 else 0
    bev_w = max(2, w - bev_l - (2 if w >= 7 else 1))
    split = max(1, (bev_w * 2) // 3)
    mc.R(x + bev_l, y + top_h - 1, split, 1, "stone", min(4, top_bias))
    if bev_w > split:
        mc.R(x + bev_l + split, y + top_h - 1, bev_w - split, 1, "stone", max(3, top_bias - 1))

    for dy in range(front_h):
        py = y + top_h + dy
        in_l = 1 if (dy == front_h - 1 and w >= 8) else 0
        in_r = max(0, cut_br - (front_h - 1 - dy))
        for dx in range(in_l, max(in_l, w - in_r)):
            if dy == 0:
                ft = 1 if dx < (w * 3) // 5 else 0
            elif dx >= w - in_r - 2 or dy == front_h - 1:
                ft = 0 if (dx > w // 3 or dy == front_h - 1) else 1
            elif dx < (w * 2) // 5:
                _, ft = tex_cluster(x + dx, py, "stone", 2, s=seed + 17, scale=3, amt=0.28)
                ft = max(1, min(3, ft))
            elif dx < (w * 3) // 4:
                _, ft = tex_cluster(x + dx, py, "stone", 1, s=seed + 29, scale=3, amt=0.26)
                ft = max(0, min(2, ft))
            else:
                ft = 0
            mc.P(x + dx, py, "stone", ft)

    for cx, cy0, ch in cracks:
        for k in range(ch):
            sx, sy = x + cx + (k // 3), y + top_h + cy0 + k
            if mc.on(sx, sy):
                mc.P(sx, sy, "stone", 0)
            if mc.on(sx + 1, sy) and k < ch - 1:
                mc.P(sx + 1, sy, "stone", 2)


def _moss_lobe(mc: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str = "moss") -> None:
    """Stepped Keyaki-style 2-5px tuft lobe (45-deg top-left lit, zero dark ring on crown)."""
    for dy in range(h):
        in_l = 1 if (dy in (0, h - 1) and w >= 5) else 0
        in_r = 1 if ((dy == 0 and w >= 4) or (dy == h - 1 and w >= 5)) else 0
        for dx in range(in_l, max(in_l, w - in_r)):
            if dx + dy <= (w + h) // 4:
                t = 5
            elif dx < (w * 3) // 5 and dy < h - 2:
                t = 4
            elif dx < w - 2 and dy < h - 1:
                t = 3
            elif dx == w - 1 - in_r and dy >= h - 2:
                t = 1
            else:
                t = 2 if dy < h - 1 else 1
            mc.P(x + dx, y + dy, mat, t)
    if w >= 5 and h >= 4:
        mc.R(x + 1, y, 2, 2, mat, 5)
        mc.R(x, y + 1, 2, 2, mat, 5)
        mc.R(x + 2, y + 1, 2, 2, mat, 4)
    for dx in range(1, w):
        cur = mc.get(x + dx, y + h)
        if cur and cur[0] in ("stone", "bark", "wood"):
            mc.P(x + dx, y + h, cur[0], 0)
        elif cur and cur[0] in ("moss", "foliage") and cur[1] >= 3:
            mc.P(x + dx, y + h, cur[0], 1)


def _moss_cluster(mc: MaterialCanvas, lobes: list[tuple[int, int, int, int]], mat: str = "moss") -> None:
    """Multi-lobed overlapping 3D moss/ivy cushions with deep inter-lobe crevices."""
    for idx, (lx, ly, lw, lh) in enumerate(lobes):
        _moss_lobe(mc, lx, ly, lw, lh, mat=mat)
        if idx > 0:
            for dx in range(1, max(1, lw - 1)):
                below = mc.get(lx + dx, ly + lh)
                if below and below[0] in ("moss", "foliage"):
                    mc.P(lx + dx, ly + lh, below[0], 1)


def _fern_rosette(mc: MaterialCanvas, cx: int, cy: int, scale: int = 0) -> None:
    """Chunky 2-4px multi-frond 3/4 woodland fern rosette (zero 1px confetti)."""
    mc.R(cx - 2, cy - 1, 5, 3, "foliage", 1)
    mc.R(cx - 5 - scale, cy - 4, 4, 2, "foliage", 5)
    mc.R(cx - 4 - scale, cy - 2, 4, 2, "foliage", 4)
    mc.R(cx + 1, cy - 4, 4 + scale, 2, "foliage", 4)
    mc.R(cx + 1, cy - 2, 4, 2, "foliage", 3)
    mc.R(cx - 6 - scale, cy - 1, 4, 2, "foliage", 5)
    mc.R(cx - 4 - scale, cy, 4, 2, "foliage", 4)
    mc.R(cx + 2, cy - 1, 4 + scale, 2, "foliage", 4)
    mc.R(cx + 4, cy + 1, 3 + scale, 2, "foliage", 2)
    mc.R(cx - 4, cy + 2, 3, 2, "foliage", 5)
    mc.R(cx - 5, cy + 3, 3, 2, "foliage", 3)
    mc.R(cx + 1, cy + 2, 3, 2, "foliage", 3)
    mc.R(cx + 2, cy + 3, 3, 2, "foliage", 1)
    mc.R(cx - 1, cy - 2, 2, 2, "foliage", 5)


def _bellflower_cluster(mc: MaterialCanvas, x: int, y: int, flip: bool = False) -> None:
    """Chunky 2-3px woodland bellflower stems & drooping violet-blue blossoms."""
    # Chunky 2-3px foliage stem & basal leaves
    mc.R(x + 1, y + 3, 5, 3, "foliage", 3)
    mc.R(x, y + 2, 3, 2, "foliage", 5)
    mc.R(x + 3, y + 4, 3, 2, "foliage", 2)
    sx = x + (1 if flip else 2)
    mc.R(sx, y, 2, 4, "foliage", 4)
    # Upper drooping bellflower blossom (3x3 chunky bell)
    bx0 = x + (3 if flip else -1)
    mc.R(bx0, y - 1, 3, 2, "bloom", 2)
    mc.R(bx0, y - 1, 2, 1, "bloom", 3)
    mc.R(bx0 + 1, y + 1, 2, 1, "bloom", 1)
    # Lower staggered bellflower blossom (3x2 bell)
    bx1 = x + (-1 if flip else 3)
    mc.R(bx1, y + 1, 3, 2, "bloom", 2)
    mc.P(bx1, y + 1, "bloom", 3)
    mc.R(bx1 + 1, y + 2, 2, 1, "bloom", 1)


def build_ruin_waystone_moss(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-ruin-waystone-moss (32x32): Weathered 3/4 carved stone trail marker with moss & bellflowers."""
    mc = MaterialCanvas(32, 32, ramps)

    # Broad 3/4 mossy stone plinth base + flanking corner rubble stone (staggered Y-depth)
    _stone_slab(
        mc, 5, 20, 22, 4, 5, cut_tl=2, cut_tr=2, cut_br=1, top_bias=3, seed=13,
        plates=((2, 1, 6, 2, 4), (14, 1, 5, 2, 3)), cracks=((9, 1, 3), (17, 1, 3)),
    )
    _stone_slab(mc, 3, 24, 7, 3, 3, cut_tl=1, cut_tr=1, top_bias=4, seed=29)

    # Main 3/4 carved trail monolith shaft (w=14, y=4..23 -> top_h=6 [32% top plane], front_h=13)
    _stone_slab(
        mc, 9, 4, 14, 6, 13, cut_tl=2, cut_tr=2, cut_br=1, top_bias=4, seed=41,
        plates=((2, 1, 5, 3, 4), (7, 2, 4, 2, 3)),
        cracks=((10, 4, 7),),
    )
    # Receding shaded 3/4 right thickness plane of the monolith (x=20..22)
    mc.R(20, 9, 3, 14, "stone", 1)
    mc.R(21, 10, 2, 13, "stone", 0)
    mc.R(20, 6, 2, 3, "stone", 2)

    # Contact shadow around monolith base sitting on the plinth top plane
    mc.R(9, 23, 13, 1, "stone", 0)
    mc.R(22, 21, 2, 2, "stone", 1)

    # Chiseled weathered trail rune / compass diamond relief on front face (x=11..18, y=12..20)
    mc.R(13, 12, 3, 2, "stone", 0)
    mc.R(11, 14, 7, 3, "stone", 0)
    mc.R(13, 17, 3, 3, "stone", 0)
    # Lit inner relief core & bottom-right chiseled catchlights
    mc.R(13, 14, 3, 3, "stone", 3)
    mc.R(13, 14, 2, 2, "stone", 4)
    mc.R(14, 15, 2, 2, "stone", 1)
    mc.R(12, 17, 2, 1, "stone", 3)
    mc.R(16, 17, 2, 1, "stone", 3)
    mc.R(14, 20, 3, 1, "stone", 3)

    # Stepped multi-lobed Keyaki moss draping over top-right crown & left plinth shoulder
    _moss_cluster(mc, [
        (14, 3, 7, 4),
        (17, 6, 7, 5),
        (18, 10, 6, 4),
        (6, 18, 6, 4),
    ])

    # Drooping woodland bellflowers flanking left & right base in staggered 3/4 depth
    _bellflower_cluster(mc, 4, 21, flip=False)
    _bellflower_cluster(mc, 22, 20, flip=True)

    mc.foot_shadow(3, 29, 25, h=2, mat="moss", t=0)
    return mc


def build_ruin_wood_sign(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-ruin-wood-sign (32x32): 3/4 rustic timber signpost overgrown with ivy at base."""
    mc = MaterialCanvas(32, 32, ramps)

    # Staggered 3/4 bracing stones around post base (back-right higher, front-left lower)
    _stone_slab(mc, 16, 20, 10, 3, 4, cut_tl=1, cut_tr=2, top_bias=3, seed=19)
    _stone_slab(mc, 6, 22, 9, 3, 4, cut_tl=1, cut_tr=1, top_bias=4, seed=31)

    # Main 6px square-hewn 3/4 oak timber post (x=12..17, y=4..27)
    # 3px 3/4 flat-hewn top cap plane (y=4..6)
    mc.R(12, 4, 5, 3, "wood", 3)
    mc.R(15, 4, 3, 2, "wood", 2)
    mc.P(17, 4, "wood", 1)
    mc.R(12, 6, 5, 1, "wood", 3)  # bright 1px front bevel
    # Post vertical body (left lit wood:2..3, right shaded wood:1..0 + 2-4px grain clusters)
    for py in range(7, 27):
        for dx in range(6):
            bt = 3 if dx == 0 else (2 if dx <= 2 else (1 if dx <= 4 else 0))
            if py == 7 and dx >= 1:
                bt = max(0, bt - 1)
            _, wt = tex_cluster(12 + dx, py, "wood", bt, s=53, scale=3, amt=0.25)
            wt = max(1, min(3, wt)) if dx <= 2 else max(0, min(2, wt))
            if dx == 5:
                wt = 0
            mc.P(12 + dx, py, "wood", wt)

    # Lower-left angled cross-plank pointing left (x=4..13, y=13..18) with 2px 3/4 top plane
    mc.R(6, 13, 7, 2, "wood", 3)
    mc.R(5, 14, 8, 1, "wood", 3)
    mc.R(6, 15, 7, 4, "wood", 2)
    mc.R(4, 15, 2, 3, "wood", 2)
    mc.R(4, 14, 2, 1, "wood", 3)
    mc.R(6, 15, 6, 1, "wood", 1)  # overhang lip shadow
    mc.R(5, 18, 8, 1, "wood", 0)  # bottom shaded plank thickness
    mc.R(8, 16, 3, 2, "wood", 1)  # carved trail groove

    # Upper-right main directional timber arrow sign (x=13..28, y=7..14) with 3px 3/4 top plane
    mc.R(13, 7, 13, 3, "wood", 3)
    mc.R(22, 7, 4, 2, "wood", 2)
    mc.R(26, 8, 2, 2, "wood", 3)
    mc.R(13, 9, 13, 1, "wood", 3)  # bright front bevel
    # Front plank face (y=10..14) tapering to chunky arrow point at x=26..29
    mc.R(13, 10, 13, 5, "wood", 2)
    mc.R(26, 10, 2, 4, "wood", 2)
    mc.R(28, 11, 2, 2, "wood", 1)
    mc.R(13, 10, 13, 1, "wood", 1)  # lip crease under 3/4 top edge
    mc.R(14, 14, 12, 1, "wood", 0)  # shaded underside
    mc.R(26, 13, 2, 1, "wood", 0)
    # Chunky 2px wooden peg & weathered trailblaze mark on upper signboard
    mc.R(14, 11, 2, 2, "stone", 3)
    mc.P(15, 12, "stone", 1)
    mc.R(18, 11, 4, 2, "fungi", 3)
    mc.R(22, 11, 3, 2, "fungi", 2)
    mc.R(19, 13, 4, 1, "wood", 1)

    # Cast shadow of upper signboard across the post
    mc.R(15, 15, 3, 2, "wood", 0)

    # Multi-lobed stepped Keyaki ivy & moss climbing up from base stones around timber post
    _moss_cluster(mc, [
        (7, 23, 7, 4),
        (15, 22, 7, 5),
        (10, 20, 6, 4),
        (13, 17, 6, 4),
    ], mat="foliage")
    # Small moss pad perched on top-right of signboard & left base stone
    _moss_lobe(mc, 19, 6, 6, 3, mat="moss")

    # Warm woodland mushroom pair tucked by right bracing stone
    mc.R(23, 24, 4, 2, "fungi", 2)
    mc.R(23, 24, 2, 1, "fungi", 3)
    mc.R(24, 26, 2, 2, "fungi", 3)

    mc.foot_shadow(5, 28, 23, h=2, mat="moss", t=0)
    return mc


def build_ruin_low_wall(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-ruin-low-wall (48x32): Crumbling 3/4 mossy dry-stone wall reclaimed by ferns."""
    mc = MaterialCanvas(48, 32, ramps)

    # 1. Left corner pier block (x=3..13, y=6..26 -> top_h=7 [35% top plane], front_h=13)
    _stone_slab(
        mc, 3, 6, 11, 7, 13, cut_tl=2, cut_tr=1, cut_br=1, top_bias=4, seed=11,
        plates=((2, 2, 5, 3, 4), (6, 3, 4, 2, 3)),
        cracks=((5, 2, 9),),
    )

    # 2. Middle standing dry-stone wall course with broad 3/4 coping slabs (x=13..28, y=8..26, top_h=6, front_h=12)
    _stone_slab(
        mc, 13, 8, 15, 6, 12, cut_tl=1, cut_tr=2, cut_br=1, top_bias=4, seed=23,
        plates=((2, 1, 6, 3, 4), (9, 2, 5, 3, 3)),
        cracks=((6, 1, 10), (12, 3, 8)),
    )
    # Dry-stone horizontal masonry course joints & fitted stone catchlights on standing wall face
    mc.R(4, 17, 8, 1, "stone", 0)
    mc.R(5, 18, 5, 2, "stone", 3)
    mc.R(14, 18, 13, 1, "stone", 0)
    mc.R(15, 19, 5, 2, "stone", 3)
    mc.R(22, 19, 4, 2, "stone", 2)
    mc.R(7, 22, 18, 1, "stone", 0)
    mc.R(13, 9, 1, 16, "stone", 0)  # vertical pier joint

    # 3. Stepped crumbling breach & lower ruined wall footing on right (x=27..42, y=13..26)
    _stone_slab(
        mc, 27, 11, 8, 5, 10, cut_tl=1, cut_tr=2, cut_br=1, top_bias=3, seed=37,
        plates=((1, 1, 4, 2, 4),),
    )
    _stone_slab(
        mc, 34, 14, 10, 5, 7, cut_tl=1, cut_tr=2, cut_br=2, top_bias=3, seed=47,
        plates=((2, 1, 5, 2, 4),), cracks=((5, 1, 5),),
    )

    # 4. Staggered foreground tumbled fieldstones spilled forward in 3/4 Y-depth (y=20..28)
    _stone_slab(mc, 24, 21, 8, 3, 4, cut_tl=1, cut_tr=1, top_bias=4, seed=59)
    _stone_slab(mc, 36, 21, 9, 4, 4, cut_tl=1, cut_tr=2, top_bias=4, seed=71)

    # 5. Multi-lobed stepped Keyaki moss cushions draping coping joints & tumbled stones
    _moss_cluster(mc, [
        (9, 5, 8, 5),
        (16, 7, 8, 4),
        (22, 9, 7, 4),
        (38, 13, 6, 4),
    ])

    # 6. Chunky multi-frond woodland ferns reclaiming the crumbled breach & left wall base
    _fern_rosette(mc, 32, 13, scale=1)
    _fern_rosette(mc, 15, 23, scale=0)

    # Small warm woodland mushroom pair by tumbled stone
    mc.R(21, 24, 3, 2, "fungi", 2)
    mc.R(21, 24, 2, 1, "fungi", 3)
    mc.R(22, 26, 2, 2, "fungi", 3)

    mc.foot_shadow(3, 27, 22, h=2, mat="moss", t=0)
    mc.foot_shadow(24, 28, 21, h=2, mat="moss", t=0)
    return mc


def build_ruin_trail_cairn(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-ruin-trail-cairn (16x32): Balanced 3/4 stack of mossy forest stones."""
    mc = MaterialCanvas(16, 32, ramps)

    # Tier 1 (bottom): broad 3/4 foundation slate boulder (x=1..14, y=21..28, top_h=3, front_h=5)
    _stone_slab(
        mc, 1, 21, 14, 3, 5, cut_tl=2, cut_tr=2, cut_br=1, top_bias=3, seed=11,
        plates=((2, 1, 5, 2, 4),), cracks=((8, 1, 3),),
    )
    # Small foreground wedging pebble at bottom-left for 3/4 Y-depth
    _stone_slab(mc, 2, 25, 5, 2, 3, cut_tl=1, cut_tr=1, top_bias=4, seed=17)

    # Cast shadow of Tier 2 onto Tier 1 top plane
    mc.R(3, 21, 10, 2, "stone", 0)

    # Tier 2: thick flat river-slate slab (x=2..13, y=16..22, top_h=3, front_h=4)
    _stone_slab(
        mc, 2, 16, 12, 3, 4, cut_tl=2, cut_tr=1, cut_br=1, top_bias=4, seed=29,
        plates=((2, 1, 5, 2, 4),),
    )
    mc.R(4, 16, 8, 2, "stone", 0)

    # Tier 3: balanced cantilevered middle stone shifted slightly right (x=3..13, y=12..17, top_h=3, front_h=3)
    _stone_slab(
        mc, 3, 12, 11, 3, 3, cut_tl=1, cut_tr=2, cut_br=1, top_bias=4, seed=43,
        plates=((2, 1, 4, 2, 4),),
    )
    mc.R(4, 12, 7, 1, "stone", 0)

    # Tier 4: rounded upper stone shifted slightly left (x=3..11, y=8..13, top_h=3, front_h=3)
    _stone_slab(mc, 3, 8, 9, 3, 3, cut_tl=2, cut_tr=1, cut_br=1, top_bias=4, seed=61)
    mc.R(5, 8, 5, 1, "stone", 0)

    # Tier 5: perched 3/4 capstone peak (x=5..10, y=4..8, top_h=2, front_h=3 — sel-out sunlit crown!)
    _stone_slab(mc, 5, 4, 6, 2, 3, cut_tl=1, cut_tr=1, cut_br=1, top_bias=4, seed=79)

    # Stepped 2-4px Keyaki moss tufts tucked organically into stone ledges & trail base
    _moss_lobe(mc, 1, 19, 5, 4, mat="moss")
    _moss_lobe(mc, 9, 11, 5, 3, mat="moss")
    _moss_lobe(mc, 9, 25, 6, 4, mat="foliage")

    mc.foot_shadow(2, 29, 12, h=2, mat="moss", t=0)
    return mc


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "bd-eco-ruin-waystone-moss": build_ruin_waystone_moss,
        "bd-eco-ruin-wood-sign": build_ruin_wood_sign,
        "bd-eco-ruin-low-wall": build_ruin_low_wall,
        "bd-eco-ruin-trail-cairn": build_ruin_trail_cairn,
    }
    for sprite_id, fn in builders.items():
        out_path = OUT_DIR / f"{sprite_id}.png"
        fn(ramps).save(out_path)
        print(f"Generated {out_path}")


if __name__ == "__main__":
    main()
