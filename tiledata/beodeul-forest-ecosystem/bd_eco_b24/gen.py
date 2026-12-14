#!/usr/bin/env python3
"""Generator for beodeul_city forest ecosystem micro-batch bd_eco_b24 (4 rock sprites)."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_oak_ecosystem_24.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def _slate_block(
    mc: MaterialCanvas, x: int, y: int, w: int, top_h: int, front_h: int, *,
    cut_tl: int = 2, cut_tr: int = 2, cut_br: int = 1, top_bias: int = 4, seed: int = 7,
    plates: tuple[tuple[int, int, int, int, int], ...] = (),
    cracks: tuple[tuple[int, int, int], ...] = (),
) -> None:
    """Sculpt a 3/4 faceted polygonal slate boulder mass (sel-out top-left, 35-58% top plane)."""
    for dy in range(top_h):
        in_l = max(0, cut_tl - dy)
        in_r = max(0, cut_tr - dy)
        if dy == top_h - 1 and w >= 8:
            in_l, in_r = max(in_l, 1), max(in_r, 1)
        for dx in range(in_l, max(in_l, w - in_r)):
            base_t = top_bias if (dx * 2 + dy < int(w * 1.35)) else max(2, top_bias - 1)
            if dx >= w - in_r - 2 and top_bias >= 3:
                base_t = max(2, top_bias - 1)
            _, ct = tex_cluster(x + dx, y + dy, "stone", base_t, s=seed, scale=4, amt=0.28)
            ct = max(3, ct) if (dy <= 1 and dx <= w // 2) else max(2, min(4, ct))
            mc.P(x + dx, y + dy, "stone", ct)

    for px, py, pw, ph, pt in plates:
        mc.R(x + px, y + py, pw, ph, "stone", pt)

    bev_l = 1 if w >= 8 else 0
    bev_w = max(2, w - bev_l - 2)
    split = (bev_w * 2) // 3
    mc.R(x + bev_l, y + top_h - 1, split, 1, "stone", min(4, top_bias))
    mc.R(x + bev_l + split, y + top_h - 1, bev_w - split, 1, "stone", max(3, top_bias - 1))

    for dy in range(front_h):
        py = y + top_h + dy
        in_l = 1 if (dy >= front_h - 2 and w >= 7) else 0
        in_r = max(0, cut_br - (front_h - 1 - dy))
        for dx in range(in_l, max(in_l, w - in_r)):
            if dy == 0:
                ft = 1 if dx < (w * 3) // 5 else 0
            elif dx >= w - in_r - 2 or dy == front_h - 1:
                ft = 0 if (dx > w // 3 or dy == front_h - 1) else 1
            elif dx < (w * 2) // 5:
                _, ft = tex_cluster(x + dx, py, "stone", 2, s=seed + 19, scale=3, amt=0.26)
                ft = max(1, min(3, ft))
            elif dx < (w * 3) // 4:
                _, ft = tex_cluster(x + dx, py, "stone", 1, s=seed + 31, scale=3, amt=0.25)
                ft = max(0, min(2, ft))
            else:
                ft = 0
            mc.P(x + dx, py, "stone", ft)

    for cx, cy0, ch in cracks:
        for k in range(ch):
            sx, sy = x + cx + (k // 3), y + top_h + cy0 + k
            if mc.on(sx, sy):
                mc.P(sx, sy, "stone", 0)
            if mc.on(sx + 1, sy):
                mc.P(sx + 1, sy, "stone", 2 if k < ch - 1 else 1)


def _moss_lobe(mc: MaterialCanvas, x: int, y: int, w: int, h: int) -> None:
    """Stepped Keyaki-style 2-5px tuft moss lobe (45-deg top-left lit, sel-out top-left)."""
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
            mc.P(x + dx, y + dy, "moss", t)
    if w >= 5 and h >= 4:
        mc.R(x + 1, y, 2, 2, "moss", 5)
        mc.R(x, y + 1, 2, 2, "moss", 5)
        mc.R(x + 2, y + 1, 2, 2, "moss", 4)
    for dx in range(2, w):
        cur = mc.get(x + dx, y + h)
        if cur and cur[0] in ("stone", "bark", "wood"):
            mc.P(x + dx, y + h, cur[0], 0)
        elif cur and cur[0] == "moss" and cur[1] >= 3:
            mc.P(x + dx, y + h, "moss", 1)


def _moss_cluster(mc: MaterialCanvas, lobes: list[tuple[int, int, int, int]]) -> None:
    """Overlapping multi-lobed 3D moss cushion with inter-lobe crevices."""
    for idx, (lx, ly, lw, lh) in enumerate(lobes):
        _moss_lobe(mc, lx, ly, lw, lh)
        if idx > 0:
            for dx in range(1, max(1, lw - 1)):
                below = mc.get(lx + dx, ly + lh)
                if below and below[0] == "moss":
                    mc.P(lx + dx, ly + lh, "moss", 1)


def _root_limb(mc: MaterialCanvas, rows: list[tuple[int, int, int]]) -> None:
    """Chunky 3-4px contiguous 3/4 oak root gripping rock (lit top-left, cast shadow right)."""
    for idx, (rx, ry, rw) in enumerate(rows):
        for dx in range(rw):
            t = 3 if (dx == 0 or (dx == 1 and rw >= 4 and idx < len(rows) - 2)) else (2 if dx < rw - 1 else (0 if idx > 1 else 1))
            mc.P(rx + dx, ry, "bark", t)
        sh = mc.get(rx + rw, ry + 1)
        if sh and sh[0] == "stone":
            mc.P(rx + rw, ry + 1, "stone", 0)


def _fern_rosette(mc: MaterialCanvas, cx: int, cy: int, scale: int = 1) -> None:
    """Chunky 2-4px multi-frond 3/4 woodland fern rosette (zero 1px stray confetti)."""
    mc.R(cx - 2, cy - 1, 5, 3, "foliage", 1)
    mc.R(cx - 5 - scale, cy - 5, 4, 2, "foliage", 5)
    mc.R(cx - 4 - scale, cy - 3, 4, 2, "foliage", 4)
    mc.R(cx + 2, cy - 5, 4 + scale, 2, "foliage", 4)
    mc.R(cx + 1, cy - 3, 4, 2, "foliage", 3)
    mc.R(cx - 7 - scale, cy - 1, 4, 2, "foliage", 5)
    mc.R(cx - 5 - scale, cy, 4, 2, "foliage", 4)
    mc.R(cx - 7 - scale, cy + 1, 3, 1, "foliage", 3)
    mc.R(cx + 3, cy - 1, 4 + scale, 2, "foliage", 4)
    mc.R(cx + 5, cy + 1, 3 + scale, 2, "foliage", 2)
    mc.R(cx - 4, cy + 2, 3, 2, "foliage", 5)
    mc.R(cx - 5, cy + 3, 3, 2, "foliage", 3)
    mc.R(cx + 1, cy + 2, 3, 2, "foliage", 3)
    mc.R(cx + 2, cy + 3, 3, 2, "foliage", 1)
    mc.R(cx - 1, cy - 2, 2, 2, "foliage", 5)


def _fungi_pair(mc: MaterialCanvas, x: int, y: int) -> None:
    """Chunky 3/4 warm woodland mushrooms (4px cap + 2px cream stalk)."""
    mc.R(x + 1, y + 2, 2, 2, "fungi", 3)
    mc.R(x, y, 4, 2, "fungi", 2)
    mc.R(x, y, 2, 1, "fungi", 3)
    mc.P(x + 3, y + 1, "fungi", 0)
    mc.R(x + 4, y + 2, 3, 2, "fungi", 1)
    mc.R(x + 4, y + 2, 2, 1, "fungi", 2)
    mc.R(x + 5, y + 4, 2, 1, "fungi", 3)


def build_rock_arch_moss(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-rock-arch-moss (64x48 px = 4x3 tiles): 3/4 mossy slate rock arch with roots & ferns."""
    mc = MaterialCanvas(64, 48, ramps)
    mc.R(36, 21, 6, 22, "stone", 0)
    mc.R(38, 22, 4, 20, "stone", 1)

    _slate_block(
        mc, 5, 15, 19, 9, 19, cut_tl=3, cut_tr=2, cut_br=2, top_bias=4, seed=11,
        plates=((2, 2, 6, 3, 4), (9, 3, 6, 3, 3)), cracks=((6, 3, 11), (13, 5, 10)),
    )
    _slate_block(
        mc, 40, 17, 19, 9, 19, cut_tl=2, cut_tr=3, cut_br=2, top_bias=3, seed=23,
        plates=((2, 2, 6, 3, 4), (9, 3, 7, 3, 2)), cracks=((5, 2, 12), (12, 4, 11)),
    )
    _slate_block(
        mc, 13, 5, 37, 11, 8, cut_tl=4, cut_tr=4, cut_br=2, top_bias=4, seed=37,
        plates=((4, 2, 10, 4, 4), (16, 2, 9, 3, 4), (24, 4, 9, 4, 3), (9, 6, 8, 3, 3)),
        cracks=((11, 1, 6), (23, 2, 6)),
    )

    # Vaulted 3/4 underside arch soffit & naturally curved open pass-through tunnel
    mc.R(24, 21, 15, 4, "stone", 0)
    mc.R(27, 20, 9, 2, "moss", 0)
    mc.R(25, 25, 11, 21, None)
    mc.R(24, 29, 1, 16, None)
    # Stepped natural arch vault corbels curving the upper tunnel corners
    mc.R(25, 25, 3, 2, "stone", 0)
    mc.R(25, 27, 2, 2, "stone", 0)
    mc.R(33, 25, 3, 2, "stone", 0)
    mc.R(34, 27, 2, 2, "stone", 0)
    mc.R(22, 23, 3, 5, "stone", 1)
    mc.R(23, 26, 2, 4, "stone", 0)
    mc.R(36, 24, 3, 19, "stone", 0)
    mc.R(38, 25, 2, 17, "stone", 1)

    _slate_block(mc, 3, 32, 13, 6, 6, cut_tl=2, cut_tr=2, top_bias=4, seed=51)
    _slate_block(mc, 47, 34, 13, 6, 6, cut_tl=2, cut_tr=2, top_bias=3, seed=67)

    _root_limb(mc, [
        (20, 8, 4), (19, 9, 4), (18, 10, 4), (18, 11, 4), (17, 12, 4), (17, 13, 4),
        (16, 14, 4), (16, 15, 4), (15, 16, 4), (15, 17, 4), (15, 18, 3), (14, 19, 3),
        (14, 20, 3), (14, 21, 3), (13, 22, 3), (13, 23, 3), (13, 24, 3),
    ])
    _root_limb(mc, [
        (33, 10, 4), (34, 11, 4), (35, 12, 4), (36, 13, 4), (37, 14, 4), (38, 15, 4),
        (39, 16, 4), (40, 17, 4), (41, 18, 4), (41, 19, 4), (42, 20, 3), (42, 21, 3),
        (43, 22, 3), (43, 23, 3), (43, 24, 3), (43, 25, 3), (44, 26, 3), (44, 27, 3),
    ])
    _root_limb(mc, [(27, 13, 3), (27, 14, 4), (26, 15, 4), (26, 16, 4), (25, 17, 3), (25, 18, 3), (24, 19, 3)])

    _moss_cluster(mc, [(21, 6, 9, 5), (14, 7, 9, 6), (9, 12, 9, 5), (17, 4, 8, 5)])
    _moss_cluster(mc, [(38, 11, 9, 5), (44, 15, 10, 5), (34, 7, 8, 5)])
    _moss_cluster(mc, [(5, 30, 8, 4), (49, 32, 7, 4)])

    _fern_rosette(mc, 44, 11, scale=1)
    _fern_rosette(mc, 11, 30, scale=0)
    _fungi_pair(mc, 41, 38)

    mc.foot_shadow(3, 44, 21, h=2, mat="moss", t=0)
    mc.foot_shadow(38, 45, 22, h=2, mat="moss", t=0)
    return mc


def build_rock_burrow_den(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-rock-burrow-den (48x32 px = 3x2 tiles): 3/4 mossy boulder overhang sheltering dark den."""
    mc = MaterialCanvas(48, 32, ramps)

    _slate_block(
        mc, 3, 12, 15, 7, 10, cut_tl=2, cut_tr=1, cut_br=1, top_bias=4, seed=13,
        plates=((2, 2, 6, 3, 4),), cracks=((5, 2, 6),),
    )
    _slate_block(
        mc, 30, 13, 15, 7, 10, cut_tl=1, cut_tr=3, cut_br=2, top_bias=3, seed=29,
        plates=((4, 2, 6, 3, 3),), cracks=((7, 2, 7),),
    )
    _slate_block(
        mc, 7, 3, 34, 11, 5, cut_tl=4, cut_tr=4, cut_br=2, top_bias=4, seed=41,
        plates=((4, 2, 11, 4, 4), (17, 2, 9, 4, 4), (23, 5, 8, 4, 3), (8, 6, 9, 3, 3)),
        cracks=((12, 1, 4), (24, 1, 4)),
    )

    # Dark woodland animal den hollow under cantilevered lintel (arched boulder cave mouth)
    mc.R(17, 17, 13, 11, "moss", 0)
    mc.R(15, 20, 17, 8, "moss", 0)
    mc.R(16, 18, 2, 2, "stone", 0)
    mc.R(29, 18, 3, 9, "stone", 0)
    mc.R(28, 18, 2, 2, "stone", 0)
    mc.R(30, 21, 2, 6, "stone", 1)
    mc.R(16, 17, 14, 1, "stone", 0)
    mc.R(14, 19, 2, 8, "stone", 1)

    mc.R(15, 26, 16, 3, "bark", 0)
    mc.R(16, 27, 6, 2, "bark", 1)
    mc.R(23, 27, 5, 2, "bark", 1)
    mc.R(17, 26, 3, 2, "bark", 2)
    mc.R(25, 26, 3, 2, "fungi", 2)
    mc.R(20, 28, 4, 1, "bark", 2)

    _root_limb(mc, [
        (28, 11, 3), (29, 12, 4), (30, 13, 4), (31, 14, 4), (31, 15, 4),
        (32, 16, 4), (32, 17, 3), (33, 18, 3), (33, 19, 3), (33, 20, 3),
    ])
    _moss_cluster(mc, [(18, 4, 10, 5), (10, 3, 10, 6), (6, 9, 9, 5), (16, 12, 8, 5)])
    _moss_cluster(mc, [(33, 8, 8, 5), (36, 13, 7, 4)])

    _fern_rosette(mc, 9, 20, scale=0)
    _fungi_pair(mc, 34, 24)
    mc.foot_shadow(3, 29, 42, h=2, mat="moss", t=0)
    return mc


def build_rock_split_cleft(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-rock-split-cleft (48x48 px = 3x3 tiles): 3/4 faceted boulder split by diagonal cleft."""
    mc = MaterialCanvas(48, 48, ramps)

    _slate_block(
        mc, 3, 5, 26, 14, 22, cut_tl=4, cut_tr=3, cut_br=2, top_bias=4, seed=17,
        plates=((4, 2, 9, 5, 4), (13, 3, 8, 4, 3), (5, 8, 10, 4, 4), (15, 8, 7, 4, 3)),
        cracks=((7, 3, 14), (15, 5, 13)),
    )

    _slate_block(
        mc, 23, 11, 22, 14, 19, cut_tl=2, cut_tr=4, cut_br=3, top_bias=4, seed=53,
        plates=((3, 2, 8, 4, 4), (11, 4, 8, 4, 3), (4, 8, 8, 4, 3)),
        cracks=((8, 3, 13), (15, 4, 12)),
    )
    # Carve continuous diagonal V-cleft from upper-right (y=5) down-left to base (y=43)
    for y in range(5, 44):
        lx = 27 - ((y - 5) * 11) // 38
        cw = 5 if y < 14 else (5 if y < 28 else 6)
        rx = lx + cw
        if mc.on(lx - 1, y):
            mc.P(lx - 1, y, "stone", 1 if y < 16 else 0)
        if mc.on(lx - 2, y) and y >= 15:
            mc.P(lx - 2, y, "stone", 1)
        for tx in range(lx, rx):
            mc.P(tx, y, None if y < 13 else "moss", 0)
        if 11 <= y <= 25 and mc.on(rx, y):
            mc.R(rx, y, 2, 1, "stone", 4)
            mc.P(rx + 2, y, "stone", 3)
        elif y > 25 and mc.on(rx, y):
            mc.R(rx, y, 2, 1, "stone", 2 if y < 39 else 1)
            mc.P(rx - 1, y, "stone", 0)

    _slate_block(mc, 13, 35, 9, 4, 5, cut_tl=1, cut_tr=1, top_bias=3, seed=71)
    _fern_rosette(mc, 25, 22, scale=2)

    _moss_cluster(mc, [(11, 4, 9, 5), (5, 7, 9, 6), (4, 14, 8, 5)])
    _moss_cluster(mc, [(33, 11, 9, 5), (36, 16, 8, 5), (27, 36, 9, 5)])

    mc.foot_shadow(4, 41, 18, h=2, mat="moss", t=0)
    mc.foot_shadow(13, 44, 31, h=2, mat="moss", t=0)
    return mc


def build_rock_flat_table(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-rock-flat-table (48x32 px = 3x2 tiles): Broad flat-topped 3/4 sunlit slate table rock."""
    mc = MaterialCanvas(48, 32, ramps)

    _slate_block(
        mc, 31, 8, 14, 11, 9, cut_tl=1, cut_tr=3, cut_br=2, top_bias=3, seed=19,
        plates=((3, 2, 7, 4, 3), (4, 6, 6, 3, 2)), cracks=((7, 2, 6),),
    )
    _slate_block(
        mc, 3, 4, 35, 14, 10, cut_tl=4, cut_tr=3, cut_br=2, top_bias=4, seed=61,
        plates=((5, 2, 11, 4, 4), (18, 3, 10, 4, 4), (11, 7, 12, 4, 4), (23, 8, 9, 4, 3), (4, 9, 7, 3, 3)),
        cracks=((9, 1, 8), (20, 2, 7), (28, 1, 8)),
    )
    mc.R(15, 7, 5, 1, "stone", 3)
    mc.R(18, 8, 6, 1, "stone", 2)
    mc.R(23, 9, 4, 1, "stone", 3)
    mc.R(9, 12, 6, 1, "stone", 3)
    mc.R(14, 13, 4, 1, "stone", 2)
    mc.R(5, 17, 23, 1, "stone", 4)
    mc.R(28, 17, 8, 1, "stone", 3)
    mc.R(6, 18, 29, 1, "stone", 0)
    mc.R(18, 25, 11, 3, "stone", 0)

    _slate_block(
        mc, 7, 22, 13, 4, 3, cut_tl=1, cut_tr=2, cut_br=1, top_bias=4, seed=83,
        plates=((2, 1, 6, 2, 4),),
    )

    _moss_cluster(mc, [(11, 3, 9, 5), (5, 5, 8, 5), (3, 9, 7, 4)])
    _moss_cluster(mc, [(31, 4, 9, 5), (36, 7, 8, 5)])
    _moss_cluster(mc, [(34, 22, 9, 5), (29, 24, 7, 4)])

    mc.R(35, 5, 2, 2, "bloom", 2)
    mc.P(35, 5, "bloom", 3)
    mc.R(38, 6, 2, 2, "bloom", 1)
    mc.P(38, 6, "bloom", 2)

    mc.foot_shadow(4, 28, 40, h=2, mat="moss", t=0)
    mc.foot_shadow(7, 29, 13, h=2, mat="moss", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = {
        "bd-eco-rock-arch-moss": build_rock_arch_moss,
        "bd-eco-rock-burrow-den": build_rock_burrow_den,
        "bd-eco-rock-split-cleft": build_rock_split_cleft,
        "bd-eco-rock-flat-table": build_rock_flat_table,
    }
    for sprite_id, builder in targets.items():
        out_path = OUT_DIR / f"{sprite_id}.png"
        mc = builder(ramps)
        mc.save(out_path)
        print(f"Generated {out_path.name} ({mc.w}x{mc.h})")


if __name__ == "__main__":
    main()
