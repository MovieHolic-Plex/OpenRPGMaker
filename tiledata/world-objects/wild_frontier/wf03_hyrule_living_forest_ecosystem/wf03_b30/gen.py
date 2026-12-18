#!/usr/bin/env python3
"""Generator for wild_frontier wf03_b30 (4 forest rock, den & brook sprites).

OPRN v5 + Derek Yu v3.1 craft mode:
- Stepped multi-lobed 3D rock, moss & snow volumes (no smooth radial blob() balloons)
- Staggered Y-depth & visible inner wall/soffit thickness on burrow hollow
- Directional selective outlining (sunlit top-left crowns open, zero #000000)
- Contiguous 2-6px pixel clusters (zero 1px salt-and-pepper noise)
- Grounded 2px opaque foot_shadow on solid rocks; clean edge blend on walkable decal
"""
from __future__ import annotations

from pathlib import Path
import sys

sys.path.insert(0, "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2")
from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2/palettes/fable-city.json"
)
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def block_cluster(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a chunky >=2px rounded/chamfered pixel cluster block (zero 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and ((dx == 0 and dy == 0) or (dx == w - 1 and dy == h - 1)):
                continue
            c.P(x + dx, y + dy, mat, t)


def sculpt_rock_mass(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    mat: str,
    *,
    tt: int = 4,
    ft: int = 2,
    seed: int = 1,
) -> None:
    """Sculpt a stepped 3/4 faceted boulder lobe with clear 35-45% top plane, bevel, and strata."""
    n = c.ramp_len(mat)
    hi = min(n - 1, tt + 1)
    sh = max(0, ft - 1)
    dp = max(0, ft - 2)

    # Stepped octagonal 3/4 top plane
    for dy in range(top_h):
        inset = 2 if dy == 0 and w >= 8 else (1 if (dy in (0, top_h - 1) and w >= 5) else 0)
        rw = max(2, w - inset * 2)
        c.F(
            x + inset,
            y + dy,
            rw,
            1,
            lambda wx, wy, lx, ly: tex_cluster(wx, wy, mat, tt, s=seed + 13, scale=3, amt=0.28),
        )

    # Sunlit top-left bevel & front rim catchlight
    if w >= 5 and top_h >= 2:
        block_cluster(c, x + 1, y + 1, max(2, (w * 3) // 5), max(2, top_h // 2), mat, hi)
    c.HL(x + 1, y + top_h - 1, max(2, w - 3), mat, hi)

    # Shaded 3/4 vertical front rock face with stepped bottom contour
    for dy in range(front_h):
        inset_l = 1 if (dy == front_h - 1 and w >= 6) else 0
        inset_r = 1 if (dy >= front_h - 2 and w >= 7) else 0
        rw = max(2, w - inset_l - inset_r)
        base_t = sh if dy >= front_h - 2 else ft
        c.F(
            x + inset_l,
            y + top_h + dy,
            rw,
            1,
            lambda wx, wy, lx, ly, bt=base_t: tex_cluster(wx, wy, mat, bt, s=seed + 31, scale=3, amt=0.30),
        )

    # 1px overhang lip crease & right-side core shadow plane
    if front_h >= 2:
        c.HL(x + 1, y + top_h, max(2, w - 2), mat, sh)
        r_w = max(2, w // 4)
        c.R(x + w - r_w - 1, y + top_h + 1, r_w, max(2, front_h - 2), mat, dp)


def paint_moss_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, bright: bool = True) -> None:
    """Paint a stepped multi-lobed velvet 3/4 moss cushion with organic overhanging fringe."""
    lw = max(2, (w * 3) // 5)
    rw = max(2, w - lw // 2)
    block_cluster(c, x, y, lw, h, "moss", 2)
    block_cluster(c, x + w - rw, y + (1 if h >= 3 else 0), rw, max(2, h - (1 if h >= 4 else 0)), "moss", 2)
    if w >= 4 and h >= 2:
        block_cluster(c, x + 1, y, max(2, lw - 1), max(2, h - 1), "moss", 3)
        block_cluster(c, x + w - rw, y + (1 if h >= 3 else 0), max(2, rw - 1), max(2, h - 1), "moss", 3)
    if bright:
        block_cluster(c, x + 1, y, max(2, lw - 2), max(2, h // 2 + 1), "moss", 4)
        c.R(x + 1, y, max(2, w // 3), 2, "moss", 5)
    # Stepped overhanging moss lip shadow onto stone below
    c.HL(x + 1, y + h, max(2, lw - 1), "foliage", 1)
    if w >= 6:
        c.HL(x + lw, y + h - (0 if h < 3 else 0), max(2, w - lw - 1), "foliage", 1)


def directional_selout(
    c: MaterialCanvas,
    *,
    top_min_tone: int = 2,
    skip_mats: tuple[str, ...] = ("ink",),
    soft_decal: bool = False,
) -> None:
    """Apply selective outlining: keep top-left sunlit rims open, darken shaded bottom-right edges."""
    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    cx_mid, cy_mid = c.w * 0.50, c.h * 0.52
    for y in range(c.h):
        for x in range(c.w):
            cur = snap[y][x]
            if cur is None or cur[0] in skip_mats:
                continue
            mat, tone = cur
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            if soft_decal and mat in ("glass", "blue", "white", "coolwhite"):
                continue
            if dn_e or (rt_e and not up_e and y >= cy_mid - 2):
                floor_t = 1 if (soft_decal or y < c.h - 3) else 0
                c.P(x, y, mat, min(tone, floor_t))
            elif rt_e and not up_e:
                c.P(x, y, mat, min(tone, max(1, tone - 1)))
            elif up_e or lf_e:
                n = c.ramp_len(mat)
                if mat in ("white", "coolwhite") and tone >= n - 2:
                    c.P(x, y, "coolwhite", 3)
                elif tone >= n - 1 and (x > cx_mid + 2 or y > cy_mid):
                    c.P(x, y, mat, max(top_min_tone, tone - 1))


def build_rock_hollow_den(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-rock-hollow-den (48x32, formClass=B, decal=False): 3/4 mossy boulder fox burrow den."""
    c = MaterialCanvas(48, 32, ramps)

    # Back-right & upper rocky shelf masses (staggered Y-depth, asymmetric silhouette)
    sculpt_rock_mass(c, 25, 4, 17, 6, 8, "pavement", tt=4, ft=2, seed=11)
    sculpt_rock_mass(c, 9, 3, 21, 7, 7, "stone", tt=4, ft=2, seed=23)

    # Left forward boulder pier (steps down to y=28) vs right staggered boulder pier (y=26)
    sculpt_rock_mass(c, 3, 11, 15, 6, 11, "stone", tt=4, ft=2, seed=37)
    sculpt_rock_mass(c, 31, 10, 14, 5, 11, "pavement", tt=4, ft=2, seed=49)

    # Overhanging lintel rock slab bridging across the burrow mouth
    sculpt_rock_mass(c, 13, 8, 22, 5, 4, "stone", tt=5, ft=3, seed=61)

    # Cozy dark animal burrow hollow w/ asymmetric arch, 3px inner left jamb & ceiling soffit
    # Outer recessed stone surround
    block_cluster(c, 16, 15, 17, 12, "pavement", 1)
    # 3px thick lit/mid inner left wall jamb (shows 3/4 wall thickness!)
    c.R(16, 17, 3, 10, "stone", 2)
    c.VL(18, 17, 10, "stone", 3)
    # Angled ceiling soffit thickness under lintel
    c.R(18, 15, 13, 2, "pavement", 1)
    c.HL(17, 14, 15, "pavement", 0)

    # Deep dark burrow cavity receding back-right w/ organic arched stone corners (zero #000000)
    block_cluster(c, 19, 17, 12, 9, "ink", 0)
    c.R(19, 17, 3, 7, "darkwood", 1)
    c.R(29, 18, 2, 7, "ink", 1)
    # Natural arched boulder corners framing the upper burrow mouth
    c.R(18, 16, 3, 2, "stone", 2)
    c.R(28, 16, 3, 2, "pavement", 1)
    c.R(29, 17, 2, 2, "pavement", 1)

    # Warm dry straw, leaf & earth bedding tucked inside threshold & spilling asymmetrically forward
    block_cluster(c, 16, 25, 17, 4, "soil", 2)
    block_cluster(c, 18, 24, 12, 3, "soil", 3)
    block_cluster(c, 19, 23, 9, 3, "straw", 2)
    c.R(20, 23, 5, 2, "straw", 4)
    c.R(25, 24, 4, 2, "cedar", 3)
    # Fallen autumn leaf clusters by burrow entrance (>=2x2px blocks, zero 1px dots)
    c.R(14, 27, 3, 2, "orange", 3)
    c.R(29, 26, 3, 2, "orange", 2)
    c.R(28, 25, 2, 2, "orange", 4)

    # Flanking front base boulders (left forward at y=28, right tucked at y=27)
    sculpt_rock_mass(c, 5, 20, 11, 4, 5, "pavement", tt=3, ft=2, seed=73)
    sculpt_rock_mass(c, 33, 19, 11, 4, 4, "stone", tt=4, ft=2, seed=85)

    # Thick velvet green moss blankets crowning top shelf & shoulders
    paint_moss_pad(c, 11, 2, 16, 5, bright=True)
    paint_moss_pad(c, 26, 4, 13, 4, bright=True)
    paint_moss_pad(c, 4, 10, 11, 4, bright=True)
    paint_moss_pad(c, 15, 8, 14, 3, bright=True)
    paint_moss_pad(c, 33, 10, 9, 3, bright=False)
    # Hanging moss & root tendrils beside burrow opening (2-3px chunky)
    c.R(15, 14, 2, 4, "foliage", 2)
    c.P(15, 14, "moss", 4)
    c.R(31, 14, 2, 3, "wood", 3)
    c.R(32, 16, 2, 3, "wood", 2)

    directional_selout(c, top_min_tone=3, skip_mats=("ink",))
    c.foot_shadow(4, 28, 13, h=2, mat="ink", t=0)
    c.foot_shadow(16, 29, 17, h=2, mat="ink", t=0)
    c.foot_shadow(32, 27, 13, h=2, mat="ink", t=0)
    return c


def paint_brook_stone(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    mat: str = "stone",
    moss_side: str = "left",
    seed: int = 1,
) -> None:
    """Paint one rounded 3/4 river stepping stone w/ wet dark rim, white-blue foam wake & moss."""
    # Rounded upstream/around water ripple & foam skirt (2-4px chamfered arcs, no boxy corners)
    block_cluster(c, x - 2, y + 1, w + 4, top_h + front_h, "blue", 3)
    block_cluster(c, x - 1, y, w + 2, top_h + front_h + 1, "glass", 3)
    # Bright white-cyan upstream bow ripple (top-left) & curved wake
    block_cluster(c, x - 1, y, max(3, w // 2 + 1), 2, "glass", 5)
    c.HL(x, y, max(2, w // 2 - 1), "white", 6)
    c.R(x - 2, y + 2, 2, max(2, top_h - 1), "coolwhite", 5)
    c.R(x + w, y + top_h, 2, max(2, front_h - 1), "glass", 5)
    c.HL(x + 1, y + top_h + front_h, max(3, w - 2), "glass", 4)
    c.HL(x + 2, y + top_h + front_h, max(2, w // 2), "coolwhite", 5)

    # Rounded 3/4 river stone body
    sculpt_rock_mass(c, x, y + 1, w, top_h, front_h, mat, tt=5, ft=2, seed=seed)
    # Wet waterline dark stone band at submerged base
    c.HL(x + 1, y + top_h + front_h - 1, max(2, w - 2), "pavement", 1)

    # Velvet moss tuft clinging to stone shoulder
    if moss_side == "left" and w >= 7:
        paint_moss_pad(c, x + 1, y + 1, max(3, w // 2), max(2, top_h - 1), bright=True)
    elif moss_side == "right" and w >= 7:
        paint_moss_pad(c, x + w // 2 - 1, y + 2, max(3, w // 2), max(2, top_h - 1), bright=False)


def build_water_brook_stones(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-water-brook-stones (32x32, formClass=C, decal=True): walkable mossy river stones."""
    c = MaterialCanvas(32, 32, ramps)

    # Flowing S-curve brook water bed ribbons connecting the stepping stones (no detached islands)
    block_cluster(c, 4, 5, 16, 8, "blue", 3)
    block_cluster(c, 9, 11, 18, 9, "blue", 3)
    block_cluster(c, 5, 18, 21, 10, "blue", 3)
    # Connected water current highlight ribbons (>=2px wide)
    c.R(15, 7, 5, 2, "glass", 5)
    c.R(16, 7, 3, 2, "coolwhite", 5)
    c.R(10, 14, 6, 2, "glass", 4)
    c.R(11, 14, 4, 2, "coolwhite", 5)
    c.R(18, 21, 5, 2, "glass", 4)

    # 4 staggered 3/4 walkable river stepping stones + 1 small companion river pebble
    paint_brook_stone(c, 5, 4, 10, 4, 3, mat="stone", moss_side="left", seed=17)
    paint_brook_stone(c, 20, 6, 7, 3, 2, mat="pavement", moss_side="none", seed=29)
    paint_brook_stone(c, 16, 13, 11, 5, 3, mat="stone", moss_side="right", seed=43)
    paint_brook_stone(c, 6, 19, 11, 5, 3, mat="pavement", moss_side="left", seed=59)
    paint_brook_stone(c, 19, 23, 8, 3, 2, mat="stone", moss_side="left", seed=71)

    # Soft decal sel-out ONLY on stone undersides (skip water ripples, zero foot_shadow!)
    directional_selout(c, top_min_tone=3, skip_mats=("ink", "glass", "blue", "white", "coolwhite"), soft_decal=True)
    return c


def paint_thick_snow_drift(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    lobes: tuple[tuple[int, int, int], ...],
) -> None:
    """Sculpt a thick 3/4 alpine snow cap with sunlit white crest, coolwhite body, and overhang shadow."""
    # Main stepped 3/4 top snow blanket
    for dy in range(top_h):
        inset = 2 if (dy == 0 and w >= 10) else (1 if dy in (0, top_h - 1) else 0)
        c.R(x + inset, y + dy, max(2, w - inset * 2), 1, "coolwhite", 4)

    # Sunlit top-left pure snow pillow crest (3-5px chunky clusters)
    block_cluster(c, x + 2, y + 1, max(3, (w * 3) // 5), max(2, top_h - 2), "coolwhite", 5)
    block_cluster(c, x + 2, y + 1, max(2, (w * 2) // 5), max(2, top_h // 2), "white", 6)

    # Overlapping front snow overhang lobes (2-4px thick, never 1px icicle dots)
    for lx, lw, lh in lobes:
        block_cluster(c, x + lx, y + top_h - 1, lw, lh, "coolwhite", 4)
        c.HL(x + lx, y + top_h - 1, max(2, lw - 1), "coolwhite", 5)
        c.HL(x + lx, y + top_h + lh - 2, lw, "coolwhite", 2)
        # Cast shadow on dark alpine rock immediately beneath snow lobe
        for dx in range(lw):
            px, py = x + lx + dx, y + top_h + lh - 1
            if c.on(px, py):
                c.P(px, py, "kuro", 1)

    # Continuous cool-blue lip along main snow front rim
    for dx in range(1, w - 1):
        px, py = x + dx, y + top_h
        g = c.get(px, py)
        if g is not None and g[0] not in ("coolwhite", "white"):
            c.P(px, py - 1, "coolwhite", 2)
            c.P(px, py, "kuro", 1)


def build_rock_snow_boulder(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-rock-snow-boulder (32x32, formClass=B, decal=False): 3/4 dark alpine boulder w/ snow cap."""
    c = MaterialCanvas(32, 32, ramps)

    # 6 overlapping angular dark alpine slate/basalt boulder masses (kuro & ibushi)
    sculpt_rock_mass(c, 16, 6, 12, 5, 10, "kuro", tt=4, ft=2, seed=19)
    sculpt_rock_mass(c, 6, 5, 16, 6, 11, "kuro", tt=5, ft=3, seed=31)
    sculpt_rock_mass(c, 3, 13, 12, 5, 10, "ibushi", tt=4, ft=2, seed=47)
    sculpt_rock_mass(c, 18, 14, 11, 4, 10, "kuro", tt=4, ft=2, seed=63)
    sculpt_rock_mass(c, 9, 15, 14, 4, 10, "kuro", tt=4, ft=2, seed=79)
    sculpt_rock_mass(c, 21, 21, 8, 3, 5, "ibushi", tt=3, ft=1, seed=91)

    # Bold diagonal alpine rock strata crevices (2px chunky dark seams + sunlit facet edge)
    c.R(14, 16, 2, 7, "kuro", 0)
    c.R(15, 21, 2, 5, "kuro", 0)
    c.R(11, 17, 3, 5, "ibushi", 3)
    c.R(8, 21, 2, 5, "kuro", 1)

    # Thick multi-tiered 3/4 coolwhite snow caps blanketing upper crown & stepped rock shelves
    paint_thick_snow_drift(c, 6, 3, 19, 6, lobes=((1, 6, 3), (7, 6, 4), (13, 5, 3)))
    paint_thick_snow_drift(c, 3, 12, 10, 4, lobes=((1, 5, 3), (6, 3, 2)))
    paint_thick_snow_drift(c, 19, 13, 9, 3, lobes=((2, 5, 2),))

    # Sheltered hardy dark-pine moss tuft & nestled base snow drift
    block_cluster(c, 6, 24, 5, 3, "midori", 2)
    c.R(7, 24, 3, 2, "midori", 4)
    block_cluster(c, 10, 26, 7, 3, "coolwhite", 4)
    c.HL(11, 26, 4, "white", 6)
    c.HL(10, 28, 7, "coolwhite", 2)

    directional_selout(c, top_min_tone=3, skip_mats=("ink",))
    c.foot_shadow(4, 28, 24, h=2, mat="ink", t=0)
    return c


def paint_smooth_cobble(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    mat: str,
    *,
    tt: int = 5,
    ft: int = 3,
    seed: int = 1,
) -> None:
    """Paint a smooth rounded 3/4 woodland grey stone cobble."""
    sculpt_rock_mass(c, x, y, w, top_h, front_h, mat, tt=tt, ft=ft, seed=seed)
    # Extra rounded top-left specular polish block (>=2x2)
    if w >= 6 and top_h >= 3:
        c.R(x + 2, y + 1, max(2, w // 3), 2, mat, min(c.ramp_len(mat) - 1, tt + 1))


def build_rock_pebble_moss(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-rock-pebble-moss (32x16, formClass=B, decal=False): cluster of 3/4 mossy grey stones."""
    c = MaterialCanvas(32, 16, ramps)

    # 6 overlapping smooth 3/4 grey stones staggered back-to-front across 32x16
    paint_smooth_cobble(c, 15, 2, 11, 4, 4, "pavement", tt=4, ft=2, seed=13)
    paint_smooth_cobble(c, 5, 2, 12, 5, 5, "ibushi", tt=5, ft=3, seed=27)
    paint_smooth_cobble(c, 22, 6, 7, 3, 4, "concrete", tt=4, ft=2, seed=41)
    paint_smooth_cobble(c, 2, 7, 7, 3, 3, "pavement", tt=4, ft=2, seed=53)
    paint_smooth_cobble(c, 16, 7, 9, 3, 4, "ibushi", tt=5, ft=3, seed=67)
    paint_smooth_cobble(c, 9, 8, 8, 3, 3, "concrete", tt=5, ft=3, seed=83)

    # Deep inter-cobble contact crevices
    c.R(15, 6, 2, 4, "pavement", 0)
    c.R(8, 7, 2, 3, "pavement", 1)
    c.HL(10, 13, 14, "pavement", 1)

    # Lush velvet moss cushions bridging between the smooth grey pebbles
    paint_moss_pad(c, 7, 2, 7, 3, bright=True)
    paint_moss_pad(c, 16, 4, 6, 3, bright=True)
    paint_moss_pad(c, 4, 6, 5, 3, bright=True)
    paint_moss_pad(c, 21, 5, 5, 2, bright=False)
    block_cluster(c, 13, 10, 5, 3, "moss", 3)
    c.R(14, 10, 3, 2, "moss", 5)

    directional_selout(c, top_min_tone=3, skip_mats=("ink",))
    c.foot_shadow(3, 13, 26, h=2, mat="ink", t=0)
    return c


TARGETS = (
    ("wf-w03-rock-hollow-den", build_rock_hollow_den),
    ("wf-w03-water-brook-stones", build_water_brook_stones),
    ("wf-w03-rock-snow-boulder", build_rock_snow_boulder),
    ("wf-w03-rock-pebble-moss", build_rock_pebble_moss),
)


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for sprite_id, builder in TARGETS:
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Wrote {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
