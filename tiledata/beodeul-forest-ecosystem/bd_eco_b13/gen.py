"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b13 (2 sprites)."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_oak_ecosystem_24.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
RAMPS = PaletteRamps.from_json(PALETTE_PATH)


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Draw a chunky 2-6px stepped pixel tuft pad with optional corner notches (zero radial rings)."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            c.P(x + dx, y + dy, mat, t)


def oak_lobe(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    mat: str = "foliage",
    bright_crown: bool = True,
    deep_base: bool = True,
    variant: int = 0,
) -> None:
    """Sculpt one 3D clay broadleaf lobe from overlapping stepped 2-5px keyaki leaf tufts."""
    v = variant % 3
    if deep_base:
        pad(c, x + 3, y + h - 3, max(4, w - 5), 3, mat, 0, notch=12)
        pad(c, x + w - 4, y + 3, 4, max(3, h - 5), mat, 0, notch=10)
        pad(c, x + w // 2, y + h - 2, max(3, w // 3), 2, mat, 0, notch=0)
    pad(c, x + 2, y + h - 4, max(4, w - 4), 3, mat, 1, notch=12)
    pad(c, x + w - 5, y + 2, 4, max(3, h - 4), mat, 1, notch=10)
    pad(c, x + 1, y + h // 2 - 1, max(4, w - 3), max(3, h - h // 2), mat, 2, notch=15)
    pad(c, x + w // 2 - 1, y + 2, max(3, w - w // 2), max(3, h - 4), mat, 2, notch=11)

    mw, mh = max(4, w - 4), max(3, h - 4)
    for dy in range(mh):
        for dx in range(mw):
            if dx in (0, mw - 1) and dy in (0, mh - 1):
                continue
            _, tt = tex_cluster(x + 1 + dx, y + 1 + dy, mat, 3, s=23 + variant * 11, scale=3, amt=0.25)
            c.P(x + 1 + dx, y + 1 + dy, mat, max(2, min(4, tt)))

    pad(c, x, y + 3 + (v % 2), 4, max(2, h // 2 - 1), mat, 3, notch=5)
    pad(c, x + w - 3, y + 3, 3, max(2, h // 3), mat, 2, notch=2)
    if w >= 11 and h >= 9:
        pad(c, x + w // 2 + 1, y + h // 2 + 1, 4, 2, mat, 1, notch=0)
        pad(c, x + w // 3 - 1, y + h // 2 + 2, 4, 2, mat, 2, notch=0)

    tw, th = max(4, (w * 3) // 5), max(3, (h * 3) // 5)
    pad(c, x + 2, y, max(3, tw - 1), max(2, th - 2), mat, 4, notch=3)
    pad(c, x, y + 1 + (v == 2), max(3, tw - 2), max(2, th - 2), mat, 4, notch=5)
    pad(c, x + 3, y + th - 2, max(3, tw // 2 + 1), 2, mat, 4, notch=0)
    if w >= 11:
        pad(c, x + tw, y + 2 + (v % 2), 3, 2, mat, 4, notch=0)

    if bright_crown:
        cw = max(2, min(5, w // 3))
        pad(c, x + 2 + (v == 1), y, cw, 2, mat, 5, notch=1)
        if w >= 10 and h >= 8:
            pad(c, x + 1, y + 2, max(2, cw - 1), 2, mat, 5, notch=0)
        if w >= 13:
            pad(c, x + 3 + cw, y + 1, 3, 2, mat, 5, notch=0)


def willow_curtain_lobe(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    crown_h: int,
    drops: list[tuple[int, int, int, int]],
    *,
    bright_crown: bool = True,
    sweep_dx: int = 2,
    variant: int = 0,
) -> None:
    """Sculpt a 3D sweeping willow crown lobe + stepped organic 3-5px cascading leaf-tress curtains."""
    max_drop = max((ln for _, _, ln, _ in drops), default=6)
    pad(c, x + 2, y + crown_h - 4, max(4, w - 4), max(4, max_drop - 2), "foliage", 0, notch=15)
    pad(c, x + 1, y + crown_h - 4, max(4, w - 3), max(3, max_drop // 2 + 2), "foliage", 1, notch=15)
    oak_lobe(c, x, y, w, crown_h, bright_crown=bright_crown, deep_base=True, variant=variant)

    # Organic stepped 3-5px leaf-tuft tresses (arched curve + serrated leaf nodes every 3px)
    for idx, (rx, tw, tlen, lit) in enumerate(drops):
        tw = max(3, tw)
        for dy in range(tlen):
            curve = (sweep_dx * dy * dy) // max(1, tlen * tlen)
            jog = -1 if (dy % 5 in (2, 3) and idx % 2 == 0 and dy < tlen - 2) else 0
            sx = x + rx + curve + jog
            py = y + crown_h - 3 + dy
            cur_w = max(2, tw - 1) if dy >= tlen - 2 else (tw + 1 if dy % 4 == 1 and dy < tlen - 3 else tw)
            for dx in range(cur_w):
                if dx == 0:
                    tone = min(5, lit + (1 if dy < (tlen * 2) // 5 and (dy // 2 + idx) % 2 == 0 else 0))
                elif dx >= cur_w - 1:
                    tone = 0 if dy >= tlen - 2 else max(1, lit - 2)
                else:
                    _, ct = tex_cluster(sx + dx, py, "foliage", max(2, lit - (1 if dy > tlen // 2 else 0)), s=31 + idx * 5, scale=2, amt=0.28)
                    tone = max(1, min(4, ct))
                c.P(sx + dx, py, "foliage", tone)


def bark_stem(c: MaterialCanvas, pts: list[tuple[int, int, int]], *, lit_left: bool = True) -> None:
    """Draw a chunky >=3px 3/4 trunk/branch/root from `(x_left, y, width)` slices."""
    for idx, (x, y, w) in enumerate(pts):
        for dx in range(w):
            if dx == 0:
                t = 3 if (lit_left and idx % 4 != 3) else 2
            elif dx == w - 1:
                t = 0
            elif dx == 1 and w >= 4:
                t = 2 if (idx % 3 != 0) else 3
            else:
                t = 1 if (dx >= w // 2) else 2
            c.P(x + dx, y, "bark", t)


def young_broadleaf_tree(
    c: MaterialCanvas,
    tx: int,
    ty_root: int,
    ty_join: int,
    trunk_w: int,
    lobes: list[tuple[int, int, int, int, bool, bool, int]],
) -> None:
    """Render a vigorous young 3/4 broadleaf tree with forked 3px boughs & splayed root toes."""
    trunk_h = max(6, ty_root - ty_join)
    bark_stem(c, [(tx - max(0, dy - (trunk_h - 4)) // 2, ty_join + dy, trunk_w + max(0, dy - (trunk_h - 4))) for dy in range(trunk_h)])
    pad(c, tx - 3, ty_root - 2, 3, 2, "bark", 3, notch=1)
    pad(c, tx + trunk_w // 2 - 1, ty_root - 2, 3, 3, "bark", 2, notch=0)
    c.VL(tx + trunk_w // 2 - 2, ty_root - 2, 2, "bark", 0)
    pad(c, tx + trunk_w, ty_root - 2, 3, 2, "bark", 0, notch=2)

    fy = ty_join + 3
    bark_stem(c, [(tx - 4, fy - 2, 3), (tx - 3, fy - 1, 3), (tx - 2, fy, 3)])
    bark_stem(c, [(tx + trunk_w + 1, fy - 2, 3), (tx + trunk_w, fy - 1, 3), (tx + trunk_w - 1, fy, 3)], lit_left=False)

    for lx, ly, lw, lh, bc, db, var in lobes:
        oak_lobe(c, lx, ly, lw, lh, bright_crown=bc, deep_base=db, variant=var)

    for y in range(ty_join, ty_root - 3):
        for x in range(tx - 2, tx + trunk_w + 2):
            g, up = c.get(x, y), c.get(x, y - 1)
            if g and g[0] == "bark" and up and up[0] == "foliage":
                c.P(x, y, "bark", 0)
                if c.get(x, y + 1) and c.get(x, y + 1)[0] == "bark":
                    c.P(x, y + 1, "bark", 0 if x >= tx + trunk_w // 2 else 1)


def slate_boulder(c: MaterialCanvas, x: int, y: int, w: int, top_h: int, front_h: int, *, bright_top: bool = True) -> None:
    """Sculpt a 3/4 mossy slate boulder with ~42% lit top plane, 1px bevel, and faceted front face."""
    pad(c, x + 1, y + top_h, max(3, w - 2), front_h, "stone", 1, notch=12)
    pad(c, x + w // 2, y + top_h, max(2, w - w // 2 - 1), front_h, "stone", 0, notch=8)
    pad(c, x + 1, y + top_h + max(1, front_h - 2), max(3, w - 2), min(2, front_h), "stone", 0, notch=12)
    pad(c, x, y + top_h - 1, max(3, w // 2), max(2, front_h - 1), "stone", 2, notch=4)
    pad(c, x + 1, y, max(3, w - 2), top_h, "stone", 3, notch=3)
    if bright_top:
        pad(c, x + 1, y, max(2, (w * 3) // 5), max(2, top_h - 1), "stone", 4, notch=1)
    c.HL(x + 2, y + top_h - 1, max(2, w // 2), "stone", 4 if bright_top else 3)
    if front_h >= 3:
        c.HL(x + w // 3, y + top_h, max(2, w // 2), "stone", 0)
    if w >= 7:
        mw = max(3, w // 2)
        pad(c, x, y + 1, mw, max(2, top_h // 2 + 1), "moss", 3, notch=1)
        pad(c, x + 1, y, max(2, mw - 1), 2, "moss", 4, notch=1)
        c.HL(x + 1, y, 2, "moss", 5)


def toadstool(c: MaterialCanvas, cx: int, y_base: int, *, large: bool = True) -> None:
    """Sculpt a chunky 3/4 forest mushroom with 2-3px lit/shaded stalk & 3/4 domed ochre/rust cap."""
    sw, sh, cw, ch = (3, 3, 6, 4) if large else (2, 2, 5, 3)
    c.R(cx - sw // 2, y_base - sh, sw, sh, "fungi", 3)
    c.VL(cx - sw // 2 + sw - 1, y_base - sh, sh, "fungi", 2)
    kx, ky = cx - cw // 2, y_base - sh - ch + 1
    pad(c, kx, ky + 1, cw, ch - 1, "fungi", 0, notch=12)
    pad(c, kx, ky, cw, ch - 1, "fungi", 1, notch=3)
    pad(c, kx + 1, ky, max(3, cw - 2), max(2, ch - 2), "fungi", 2, notch=1)
    c.R(kx + 1, ky, 2, 2 if large else 1, "fungi", 3)


def reed_clump(c: MaterialCanvas, cx: int, y_base: int, *, cattails: tuple[int, ...] = (-3, 2)) -> None:
    """Sculpt a chunky waterside reed & cattail clump (2-3px arched blades + 3x4 cattail spikes)."""
    pad(c, cx - 5, y_base - 3, 11, 4, "moss", 0, notch=12)
    pad(c, cx - 4, y_base - 4, 9, 3, "moss", 1, notch=3)
    for ox, lean, bh, bw, top_t in [(-5, -2, 10, 2, 4), (-3, -1, 14, 3, 5), (0, 0, 15, 3, 4), (3, 1, 13, 3, 3), (5, 2, 9, 2, 3)]:
        for dy in range(bh):
            bx, by = cx + ox + (lean * dy) // max(1, bh), y_base - 2 - dy
            w = 2 if dy >= bh - 2 else bw
            c.P(bx, by, "foliage", top_t if dy > 2 else max(2, top_t - 1))
            c.P(bx + 1, by, "foliage", max(1, top_t - 1) if w >= 3 else max(1, top_t - 2))
            if w >= 3:
                c.P(bx + 2, by, "foliage", 1 if dy < bh // 2 else 2)
    for cox in cattails:
        hx, hy = cx + cox, y_base - 15
        c.R(hx, hy + 1, 3, 4, "bark", 1)
        c.VL(hx, hy + 1, 4, "bark", 2)
        c.VL(hx + 2, hy + 1, 4, "bark", 0)
        c.R(hx, hy, 2, 2, "fungi", 2)
        c.P(hx, hy, "fungi", 3)


def draw_grove_dead_and_live() -> None:
    """bd-eco-grove-dead-and-live (80x64, 5x4): Mossy fallen snag surrounded by 3 vigorous young broadleaf trees & mushrooms."""
    c = MaterialCanvas(80, 64, RAMPS)

    # 1. Irregular Stepped Woodland Moss Mounds & Understory Shrubs
    oak_lobe(c, 22, 37, 13, 9, mat="moss", bright_crown=False, deep_base=True, variant=1)
    oak_lobe(c, 42, 34, 14, 10, mat="moss", bright_crown=True, deep_base=True, variant=2)
    oak_lobe(c, 53, 39, 13, 9, mat="moss", bright_crown=False, deep_base=True, variant=0)

    # 2. Tree 1 (Back-Center-Left Tallest Vigorous Young Broadleaf, rooted y=45)
    young_broadleaf_tree(
        c, tx=31, ty_root=45, ty_join=26, trunk_w=5,
        lobes=[
            (32, 11, 16, 15, False, True, 2),
            (18, 11, 16, 14, True, True, 1),
            (25, 16, 17, 12, True, True, 0),
            (30, 5, 16, 12, True, False, 2),
            (22, 2, 16, 12, True, False, 0),
        ],
    )

    # 3. Tree 2 (Back-Right Vigorous Young Broadleaf, staggered right/forward at y=47)
    young_broadleaf_tree(
        c, tx=58, ty_root=47, ty_join=30, trunk_w=5,
        lobes=[
            (60, 17, 17, 14, False, True, 1),
            (47, 16, 16, 14, True, True, 0),
            (53, 22, 17, 12, True, True, 2),
            (58, 10, 16, 12, True, False, 1),
            (50, 8, 15, 12, True, False, 0),
        ],
    )

    # 4. Diagonal 3/4 Mossy Fallen Nurse Snag / Log (x=18..73, y=35..56)
    for lx in range(20, 68):
        ly = 42 + (lx - 20) // 7
        for dy, t in enumerate([2, 3 if (lx // 4) % 3 != 2 else 2, 3, 2, 1 if (lx // 3) % 4 != 0 else 0, 1, 0 if (lx // 5) % 2 == 0 else 1, 0, 0]):
            c.P(lx, ly + dy, "bark", t)

    # 3/4 Heartwood Cross-Section Break Face on Left Snag End
    pad(c, 18, 42, 6, 9, "bark", 0, notch=15)
    pad(c, 18, 43, 5, 7, "wood", 2, notch=15)
    pad(c, 19, 44, 4, 5, "wood", 3, notch=5)
    c.R(20, 45, 2, 3, "fungi", 2)
    c.P(20, 45, "fungi", 3)
    c.P(21, 46, "bark", 1)

    # Stubby Broken Dead Snag Branch & 3/4 Hollow Knot Cavity (inner wall thickness)
    bark_stem(c, [(43, 35, 3), (43, 36, 4), (43, 37, 4), (42, 38, 5), (42, 39, 5), (42, 40, 6), (42, 41, 6), (42, 42, 6)])
    c.R(44, 35, 2, 2, "fungi", 2)
    c.R(44, 43, 4, 3, "bark", 0)
    c.VL(43, 43, 3, "bark", 2)
    c.HL(44, 46, 4, "bark", 2)

    # Shattered Upright Root-Plate Buttress on Right End + Straddling Nurse Root from Tree 1
    bark_stem(c, [(67, 41, 3), (66, 42, 4), (65, 43, 6), (65, 44, 7), (65, 45, 8), (66, 46, 8), (66, 47, 8)])
    bark_stem(c, [(70, 48, 4), (71, 49, 4), (71, 50, 4), (72, 51, 3), (72, 52, 3)], lit_left=False)
    pad(c, 65, 48, 7, 7, "bark", 1, notch=12)
    pad(c, 67, 50, 6, 5, "bark", 0, notch=8)
    bark_stem(c, [(31, 43, 4), (30, 44, 4), (30, 45, 3), (29, 46, 3), (29, 47, 3), (29, 48, 3), (28, 49, 3), (28, 50, 3)])

    # Lush 3D Stepped Moss Blankets Draped Over the Fallen Snag Top Plane
    for mx, my, mw, mh in [(24, 41, 8, 5), (34, 42, 9, 5), (50, 45, 13, 6)]:
        pad(c, mx, my + 1, mw, mh - 1, "moss", 2, notch=12)
        pad(c, mx, my, mw - 1, mh - 1, "moss", 3, notch=3)
        pad(c, mx + 1, my, max(3, mw - 3), max(2, mh - 2), "moss", 4, notch=1)
        c.R(mx + 2, my, max(2, mw // 3), 2, "moss", 5)
        c.HL(mx + 2, my + mh - 1, max(3, mw - 3), "moss", 1)

    # 5. Tree 3 (Front-Left Vigorous Young Sapling, stepped forward to y=53)
    young_broadleaf_tree(
        c, tx=13, ty_root=53, ty_join=37, trunk_w=4,
        lobes=[
            (14, 25, 14, 13, False, True, 0),
            (3, 24, 13, 13, True, True, 2),
            (8, 29, 15, 11, True, True, 1),
            (6, 18, 15, 11, True, False, 0),
        ],
    )

    # 6. Bracket Shelf Fungi, Mossy Stone, Toadstool Mushrooms & Front Moss Cushion
    for bx, by, bw in [(35, 47, 5), (39, 49, 5)]:
        c.HL(bx, by + 2, bw, "fungi", 0)
        c.HL(bx, by + 1, bw, "fungi", 2)
        c.HL(bx + 1, by, bw - 2, "fungi", 3)
    slate_boulder(c, 47, 51, 10, 3, 4, bright_top=True)
    for mx, my, lg in [(25, 57, True), (31, 58, False), (60, 58, True), (65, 59, False)]:
        toadstool(c, mx, my, large=lg)
    oak_lobe(c, 33, 51, 12, 8, mat="moss", bright_crown=True, deep_base=True, variant=1)

    # 7. Grounded 2px Opaque Contact Shadow
    for sx, sy, sw, sm in [(8, 53, 12, "bark"), (20, 51, 14, "bark"), (22, 57, 12, "foliage"), (34, 58, 25, "foliage"), (57, 58, 16, "bark")]:
        c.foot_shadow(sx, sy, sw, h=2, mat=sm, t=0)

    c.save(OUT_DIR / "bd-eco-grove-dead-and-live.png")


def draw_grove_willow_bank() -> None:
    """bd-eco-grove-willow-bank (96x64, 6x4): Pair of 3/4 sweeping waterside willows with reed clumps and mossy stones."""
    c = MaterialCanvas(96, 64, RAMPS)

    # 1. Irregular Stepped Waterside Moss Cushions & 3/4 Shoreline Water Pocket
    oak_lobe(c, 16, 40, 16, 10, mat="moss", bright_crown=False, deep_base=True, variant=1)
    oak_lobe(c, 33, 41, 17, 10, mat="moss", bright_crown=True, deep_base=True, variant=2)
    oak_lobe(c, 48, 42, 16, 10, mat="moss", bright_crown=False, deep_base=True, variant=0)
    oak_lobe(c, 63, 41, 16, 10, mat="moss", bright_crown=False, deep_base=True, variant=1)

    pad(c, 30, 49, 37, 10, "water", 0, notch=15)
    pad(c, 32, 50, 33, 8, "water", 1, notch=15)
    pad(c, 34, 50, 22, 3, "water", 2, notch=3)
    pad(c, 37, 53, 21, 4, "water", 0, notch=15)
    c.HL(36, 51, 6, "water", 3)
    c.HL(47, 55, 5, "water", 2)
    c.HL(48, 55, 3, "water", 3)

    # 2. Willow A: Patriarch Sweeping Waterside Willow (Left-Center, leaning toward water)
    bark_stem(c, [
        (30, 24, 6), (30, 25, 6), (29, 27, 6), (29, 28, 6), (28, 29, 6), (28, 30, 7),
        (27, 31, 7), (27, 32, 7), (27, 33, 7), (26, 34, 7), (26, 35, 7), (26, 36, 8),
        (25, 37, 8), (25, 38, 8), (25, 39, 9), (24, 40, 10), (23, 41, 11), (22, 42, 13), (20, 43, 15), (20, 44, 15),
    ])
    c.P(30, 26, "bark", 2)
    c.R(31, 26, 5, 1, "bark", 1)
    bark_stem(c, [(21, 22, 4), (22, 23, 4), (24, 24, 4), (26, 25, 4)])
    bark_stem(c, [(38, 21, 4), (37, 22, 4), (35, 23, 4), (34, 24, 4), (33, 25, 4)], lit_left=False)
    pad(c, 19, 43, 4, 3, "bark", 3, notch=1)
    pad(c, 26, 43, 4, 4, "bark", 2, notch=0)
    c.VL(25, 43, 3, "bark", 0)
    c.VL(30, 42, 4, "bark", 0)

    willow_curtain_lobe(c, 34, 12, 21, 11, [(1, 4, 15, 3), (6, 4, 18, 3), (11, 4, 16, 2), (16, 3, 13, 2)], bright_crown=False, sweep_dx=3, variant=2)
    willow_curtain_lobe(c, 4, 13, 19, 11, [(1, 3, 13, 4), (5, 4, 16, 4), (10, 4, 15, 3), (14, 3, 12, 3)], bright_crown=True, sweep_dx=2, variant=1)
    willow_curtain_lobe(c, 19, 15, 20, 11, [(2, 4, 13, 4), (7, 4, 11, 3), (13, 4, 15, 3)], bright_crown=False, sweep_dx=3, variant=0)
    willow_curtain_lobe(c, 27, 5, 20, 11, [(2, 4, 11, 4), (7, 4, 13, 4), (12, 4, 12, 3), (16, 3, 10, 2)], bright_crown=True, sweep_dx=2, variant=1)
    willow_curtain_lobe(c, 12, 2, 21, 12, [(1, 4, 12, 5), (6, 4, 14, 4), (11, 4, 13, 4), (16, 3, 11, 3)], bright_crown=True, sweep_dx=2, variant=0)

    for py in range(28, 34):
        for px in range(25, 35):
            if c.get(px, py) and c.get(px, py)[0] == "bark":
                c.P(px, py, "bark", 0 if py < 31 or px >= 30 else 1)

    # 3. Willow B: Companion Sweeping Waterside Willow (Mid-Right, staggered forward y=47)
    bark_stem(c, [
        (68, 28, 5), (68, 29, 5), (68, 30, 5), (68, 31, 5), (68, 32, 5), (69, 33, 5), (69, 34, 6),
        (69, 35, 6), (69, 36, 6), (69, 37, 6), (70, 38, 6), (70, 39, 7), (70, 40, 7), (69, 41, 8),
        (69, 42, 9), (68, 43, 10), (67, 44, 11), (66, 45, 12), (66, 46, 12),
    ])
    bark_stem(c, [(63, 27, 4), (64, 28, 4), (66, 29, 4)])
    bark_stem(c, [(75, 27, 4), (74, 28, 4), (72, 29, 4)], lit_left=False)
    c.VL(70, 44, 3, "bark", 0)
    c.VL(74, 44, 3, "bark", 0)

    pad(c, 52, 17, 4, 16, "foliage", 0, notch=15)
    willow_curtain_lobe(c, 71, 16, 20, 11, [(2, 4, 15, 3), (7, 4, 17, 3), (12, 4, 15, 2), (16, 3, 12, 2)], bright_crown=False, sweep_dx=2, variant=2)
    willow_curtain_lobe(c, 53, 15, 19, 11, [(1, 3, 14, 4), (5, 4, 16, 4), (10, 4, 14, 3), (14, 4, 12, 3)], bright_crown=True, sweep_dx=2, variant=1)
    willow_curtain_lobe(c, 60, 8, 21, 12, [(2, 4, 12, 5), (7, 4, 14, 4), (12, 4, 13, 3), (16, 3, 11, 3)], bright_crown=True, sweep_dx=2, variant=0)

    for py in range(32, 38):
        for px in range(67, 76):
            if c.get(px, py) and c.get(px, py)[0] == "bark":
                c.P(px, py, "bark", 0 if py < 35 or px >= 72 else 1)

    # 4. 3/4 Mossy Bank Stones & Chunky Waterside Reed/Cattail Clumps
    slate_boulder(c, 15, 46, 13, 4, 6, bright_top=True)
    slate_boulder(c, 26, 49, 9, 3, 4, bright_top=True)
    slate_boulder(c, 55, 47, 13, 4, 6, bright_top=True)
    slate_boulder(c, 66, 50, 10, 3, 5, bright_top=False)

    reed_clump(c, 9, 56, cattails=(-3, 2))
    reed_clump(c, 43, 58, cattails=(-2, 3))
    reed_clump(c, 85, 57, cattails=(-3, 1))

    # 5. Grounded 2px Opaque Contact Shadow
    for sx, sy, sw, sm in [(4, 56, 13, "foliage"), (16, 56, 19, "stone"), (38, 58, 13, "foliage"), (56, 57, 20, "stone"), (79, 57, 13, "foliage")]:
        c.foot_shadow(sx, sy, sw, h=2, mat=sm, t=0)

    c.save(OUT_DIR / "bd-eco-grove-willow-bank.png")


if __name__ == "__main__":
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    draw_grove_dead_and_live()
    draw_grove_willow_bank()
