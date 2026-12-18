#!/usr/bin/env python3
"""Generator for hunter_gate forest ecosystem micro-batch hg05_b16 (4 sprites).

OPRN v5 + Derek Yu v3.1 craft mode:
- Locked palette: harness/object-gen-v2/palettes/hunter-gate.json
- Sculpted 3/4 multi-lobed clay volumes lit from 45-deg top-left
- Selective outlining (open sunlit top-left crowns, tinted dark bottom-right overhangs)
- Chunky 2-4px branches/vines/reeds, 30-45% 3/4 stone top planes, contiguous clusters
- Zero #000000, zero 1px salt-and-pepper confetti, grounded 2px foot_shadow on non-decals
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = (
    REPO_ROOT
    / "tiledata/world-objects/hunter_gate/hg05_mana_rift_forest_ecosystem/hg05_b16/pieces"
)


def sculpt_lobe(
    c: MaterialCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    mat: str,
    *,
    tones: tuple[int, int, int, int] = (1, 2, 4, 5),
    sel_rim: int | None = 1,
    open_sunlit: bool = True,
    crevice_top: bool = False,
) -> None:
    """Sculpt one 3/4 elliptical clay lobe with 45-deg top-left lighting and sel-out."""
    t_deep, t_mid_lo, t_mid_hi, t_bright = tones
    pts: set[tuple[int, int]] = set()
    vals: dict[tuple[int, int], tuple[float, float, float]] = {}

    for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 2))):
        for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 2))):
            dx = (x + 0.5 - cx) / max(rx, 0.01)
            dy = (y + 0.5 - cy) / max(ry, 0.01)
            # Subtle organic asymmetry (chunky 3px lobes, never 1px noise)
            warp = 0.06 * math.sin(dx * 2.4 + dy * 1.7)
            d = dx * dx + dy * dy + warp
            if d <= 1.0:
                pts.add((x, y))
                vals[(x, y)] = (dx, dy, d)

    for (x, y), (dx, dy, d) in vals.items():
        nz = math.sqrt(max(0.0, 1.0 - min(1.0, d)))
        # 45-deg top-left light vector with broad 3/4 top plane bias
        lit = (-0.58 * dx - 0.72 * dy) * 0.78 + nz * 0.36
        if lit > 0.44:
            t = t_bright
        elif lit > 0.04:
            t = t_mid_hi
        elif lit > -0.34:
            t = t_mid_lo
        else:
            t = t_deep
        c.P(x, y, mat, t)

    if crevice_top:
        # Cast shadow crevice on existing pixels just above this overlapping lobe
        for (x, y), (dx, dy, _) in vals.items():
            if (x, y - 1) not in pts and dy < -0.15 and c.on(x, y - 1):
                g = c.get(x, y - 1)
                if g is not None:
                    c.P(x, y - 1, g[0], max(0, g[1] - 2))

    if sel_rim is not None:
        for (x, y), (dx, dy, _) in vals.items():
            is_edge = any(
                (x + ox, y + oy) not in pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if not is_edge:
                continue
            # Selective outlining: keep sunlit top-left rim open!
            if open_sunlit and (dx + dy * 1.15) < 0.10:
                continue
            cur = c.get(x, y)
            cur_t = cur[1] if cur else t_mid_lo
            c.P(x, y, mat, min(cur_t, sel_rim))


def sculpt_stone_34(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    mat: str = "kuro",
    *,
    top_t: int = 5,
    front_t: int = 2,
    rim_t: int = 1,
    seed: int = 1,
) -> None:
    """Chunky 3/4 slate stone with clear 35-45% horizontal top plane, bevel, and shaded front."""
    # Top plane (tapered 1px at back corners for natural boulder facet)
    for dy in range(top_h):
        inset = 1 if (dy == 0 and w >= 5) else 0
        for dx in range(inset, w - inset):
            _, tt = tex_cluster(x + dx, y + dy, mat, top_t, s=seed, scale=3, amt=0.25)
            c.P(x + dx, y + dy, mat, tt)
    # 1px sunlit front-top bevel
    if w >= 4:
        c.HL(x + 1, y + top_h - 1, w - 2, mat, top_t + 1)
    # Front face
    for dy in range(front_h):
        py = y + top_h + dy
        inset = 1 if (dy == front_h - 1 and w >= 6) else 0
        for dx in range(inset, w - inset):
            t = front_t + (1 if dx < w // 3 else 0 if dx < (2 * w) // 3 else -1)
            if dy == front_h - 1:
                t = rim_t
            c.P(x + dx, py, mat, max(0, t))
    # Shaded right & bottom-right sel-out edge
    for dy in range(1, top_h + front_h - 1):
        c.P(x + w - 1, y + dy, mat, rim_t)


def draw_thick_curve(
    c: MaterialCanvas,
    pts: list[tuple[float, float]],
    mat: str,
    *,
    width: int = 3,
    t_lit: int = 4,
    t_mid: int = 2,
    t_dark: int = 1,
) -> None:
    """Draw a chunky 2-4px thick branch, vine, or reed blade with lit top-left & shaded right."""
    samples: list[tuple[float, float]] = []
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 3), 2)
        for k in range(steps + 1):
            u = k / steps
            samples.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u))

    half_lo = -(width // 2)
    half_hi = width + half_lo
    for sx, sy in samples:
        ix, iy = int(round(sx)), int(round(sy))
        for dy in range(half_lo, half_hi):
            for dx in range(half_lo, half_hi):
                if width >= 3 and abs(dx) == abs(half_lo) and abs(dy) == abs(half_lo) and dx > 0 and dy > 0:
                    continue
                bias = dx + dy * 0.6
                t = t_lit if bias < -0.2 else (t_dark if bias > 0.45 else t_mid)
                c.P(ix + dx, iy + dy, mat, t)


def draw_mana_berry_2x2(c: MaterialCanvas, x: int, y: int, *, bright: bool = True) -> None:
    """2x2 glowing sapphire mana berry with top-left catchlight and deep sapphire base."""
    # Deep leaf pocket shadow under berry
    if c.on(x + 1, y + 2):
        c.P(x + 1, y + 2, "foliage", 0)
    if c.on(x + 2, y + 1):
        c.P(x + 2, y + 1, "foliage", 1)
    c.P(x, y, "glass", 6 if bright else 5)
    c.P(x + 1, y, "blue", 5 if bright else 4)
    c.P(x, y + 1, "blue", 4 if bright else 3)
    c.P(x + 1, y + 1, "blue", 2)


def build_bush_mana_berry(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-bush-mana-berry (32x32): 3/4 multi-lobe emerald shrub with 2x2 glowing sapphire berries."""
    c = MaterialCanvas(32, 32, ramps)

    # Small cool mossy slate stone tucked at right base + chunky woody root stems
    sculpt_stone_34(c, 20, 23, 7, 3, 3, "kuro", top_t=4, front_t=2, rim_t=1, seed=4)
    draw_thick_curve(c, [(11, 28), (13, 24), (12, 20)], "darkwood", width=3, t_lit=4, t_mid=2, t_dark=1)
    draw_thick_curve(c, [(18, 28), (17, 24), (19, 20)], "darkwood", width=3, t_lit=3, t_mid=2, t_dark=0)

    # Back/lower shaded emerald-teal lobes (anchor mass & deep overhang silhouette)
    sculpt_lobe(c, 9.0, 20.5, 6.2, 5.2, "foliage", tones=(0, 1, 3, 4), sel_rim=0, open_sunlit=True)
    sculpt_lobe(c, 22.0, 19.8, 6.5, 5.4, "foliage", tones=(0, 1, 2, 3), sel_rim=0, open_sunlit=False)
    sculpt_lobe(c, 15.5, 22.2, 7.8, 5.2, "foliage", tones=(0, 1, 3, 4), sel_rim=0, open_sunlit=True, crevice_top=True)

    # Mid-tier sculpted 3D lobes with deep inter-lobe crevices
    sculpt_lobe(c, 8.5, 14.5, 5.8, 4.8, "foliage", tones=(1, 3, 4, 5), sel_rim=1, open_sunlit=True, crevice_top=True)
    sculpt_lobe(c, 21.5, 14.2, 5.8, 4.8, "foliage", tones=(1, 2, 4, 5), sel_rim=1, open_sunlit=True, crevice_top=True)
    sculpt_lobe(c, 15.0, 16.5, 6.8, 5.2, "foliage", tones=(1, 3, 4, 5), sel_rim=1, open_sunlit=True, crevice_top=True)

    # Sunlit upper-left & top crown lobes (rim=None so top-left silhouette stays open & lush!)
    sculpt_lobe(c, 13.5, 9.8, 6.6, 5.0, "foliage", tones=(2, 4, 5, 6), sel_rim=None, open_sunlit=True)
    sculpt_lobe(c, 18.8, 10.8, 5.0, 4.2, "foliage", tones=(2, 3, 5, 5), sel_rim=1, open_sunlit=True, crevice_top=True)

    # Contiguous 3-5px sunlit emerald leaf clusters on upper-left crowns (zero 1px confetti)
    for lx, ly, lw, lh in ((9, 6, 4, 2), (8, 7, 3, 2), (5, 12, 3, 2), (12, 13, 4, 2), (18, 8, 3, 2)):
        c.R(lx, ly, lw, lh, "foliage", 6)
    # Contiguous teal mana-infused leaf sheen near berry pockets
    for tx, ty, tw, th in ((10, 10, 3, 2), (16, 14, 3, 2), (7, 17, 3, 2), (19, 17, 3, 2)):
        c.R(tx, ty, tw, th, "teal", 4)
    # Deep bottom-right overhang crevices (3-5px contiguous shadow pockets)
    c.R(13, 26, 6, 2, "foliage", 0)
    c.R(21, 23, 4, 2, "foliage", 0)

    # Clusters of 2x2 glowing sapphire mana berries nestled in inter-lobe pockets
    berry_coords = [
        (10, 9, True),
        (12, 11, False),
        (6, 15, True),
        (15, 14, True),
        (17, 16, False),
        (21, 13, True),
        (12, 20, True),
        (19, 20, False),
    ]
    for bx, by, br in berry_coords:
        draw_mana_berry_2x2(c, bx, by, bright=br)

    # Grounded 2px opaque contact shadow
    c.foot_shadow(5, 28, 22, h=2, mat="ink", t=0)
    return c


def build_reeds_azure_clump(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-reeds-azure-clump (32x32): Chunky 2-3px teal reed blades & glowing pale-blue cattails in mossy pebbles."""
    c = MaterialCanvas(32, 32, ramps)

    # Back shaded reed blades (2-3px wide, deep teal/foliage for layered depth)
    back_blades = [
        [(10, 25), (9, 17), (7, 10)],
        [(16, 25), (17, 16), (19, 8)],
        [(21, 25), (23, 18), (25, 12)],
        [(13, 25), (12, 16), (11, 7)],
    ]
    for pts in back_blades:
        draw_thick_curve(c, pts, "foliage", width=2, t_lit=3, t_mid=2, t_dark=1)

    # Sturdy 2px vertical stalks supporting the 3 glowing cattail plumes
    for sx, y_top, y_bot in ((11, 4, 25), (16, 7, 25), (21, 10, 25)):
        c.VL(sx, y_top, y_bot - y_top, "teal", 3)
        c.VL(sx + 1, y_top, y_bot - y_top, "foliage", 1)

    # Front sculpted chunky 2-3px teal reed blades with clear lit left & shaded right sides
    front_blades = [
        ([(8, 26), (6, 19), (4, 13)], 3, 5, 3, 1),
        ([(12, 26), (10, 19), (8, 12)], 2, 5, 4, 2),
        ([(15, 26), (14, 19), (14, 12)], 3, 5, 3, 1),
        ([(19, 26), (20, 19), (22, 13)], 2, 4, 3, 1),
        ([(22, 26), (25, 20), (27, 16)], 2, 4, 3, 1),
    ]
    for pts, w, tl, tm, td in front_blades:
        draw_thick_curve(c, pts, "teal", width=w, t_lit=tl, t_mid=tm, t_dark=td)
        # Clean 2px tapered bright tip on sunlit left/center blades
        tx, ty = int(round(pts[-1][0])), int(round(pts[-1][1]))
        c.R(tx, ty - 1, 2, 2, "teal", tl)

    # 3 glowing pale-blue mana cattail plumes (3-4px wide x 6-7px tall 3/4 cylindrical heads)
    plumes = [
        (10, 5, 4, 7),   # Tall left-center plume
        (15, 8, 4, 7),   # Mid center plume
        (20, 11, 3, 6),  # Lower right plume
    ]
    for px, py, pw, ph in plumes:
        # 2px spire tip above plume
        c.R(px + 1, py - 2, 2, 2, "teal", 4)
        for dy in range(ph):
            for dx in range(pw):
                if (dy in (0, ph - 1)) and (dx == pw - 1) and pw >= 4:
                    continue
                if dy <= 1 and dx <= 1:
                    c.P(px + dx, py + dy, "coolwhite", 5)
                elif dx == 0:
                    c.P(px + dx, py + dy, "glass", 6)
                elif dx == 1 and dy < ph - 1:
                    c.P(px + dx, py + dy, "glass", 5)
                elif dx == pw - 1 or dy == ph - 1:
                    c.P(px + dx, py + dy, "blue", 2)
                else:
                    c.P(px + dx, py + dy, "blue", 4)

    # Anchored base: overlapping 3/4 shoreline pebbles with 40% top planes + velvet moss caps
    sculpt_stone_34(c, 5, 24, 7, 3, 3, "stone", top_t=4, front_t=2, rim_t=0, seed=11)
    sculpt_stone_34(c, 19, 23, 8, 3, 4, "kuro", top_t=5, front_t=2, rim_t=1, seed=17)
    sculpt_stone_34(c, 11, 25, 9, 3, 3, "stone", top_t=5, front_t=2, rim_t=0, seed=23)
    # Velvet moss cushions draping top-left shoulders of pebbles
    sculpt_lobe(c, 8.5, 24.5, 3.2, 2.0, "moss", tones=(1, 3, 4, 5), sel_rim=None, open_sunlit=True)
    sculpt_lobe(c, 21.0, 23.8, 3.0, 1.8, "teal", tones=(1, 3, 4, 5), sel_rim=None, open_sunlit=True)
    c.R(12, 25, 4, 2, "moss", 4)

    # Grounded 2px contact shadow
    c.foot_shadow(5, 29, 22, h=2, mat="ink", t=0)
    return c


def build_bush_redgate_vine(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-bush-redgate-vine (32x32): Twisted 3/4 dark vine shrub with coral-red leaf clusters & dark slate stones."""
    c = MaterialCanvas(32, 32, ramps)

    # Dark slate base stones (35-45% 3/4 top planes) anchoring the rift vine roots
    sculpt_stone_34(c, 4, 23, 8, 3, 4, "kuro", top_t=4, front_t=2, rim_t=0, seed=31)
    sculpt_stone_34(c, 19, 22, 9, 4, 4, "ibushi", top_t=4, front_t=2, rim_t=0, seed=37)
    sculpt_stone_34(c, 11, 25, 9, 3, 3, "kuro", top_t=5, front_t=2, rim_t=0, seed=41)

    # Back crimson/maple foliage mass for silhouette depth
    sculpt_lobe(c, 15.5, 15.5, 8.0, 6.2, "maple", tones=(0, 1, 2, 3), sel_rim=0, open_sunlit=False)
    sculpt_lobe(c, 9.0, 18.0, 5.5, 4.5, "red", tones=(0, 1, 2, 3), sel_rim=0, open_sunlit=True)
    sculpt_lobe(c, 22.5, 17.5, 5.2, 4.5, "maple", tones=(0, 1, 2, 3), sel_rim=0, open_sunlit=False)

    # Gnarled 3-4px twisted dark ironwood vines weaving up from the slate stones
    draw_thick_curve(
        c, [(9, 26), (7, 21), (10, 16), (14, 12), (12, 7)], "darkwood", width=3, t_lit=5, t_mid=3, t_dark=1
    )
    draw_thick_curve(
        c, [(16, 26), (18, 21), (15, 16), (19, 11), (22, 8)], "wood", width=3, t_lit=5, t_mid=3, t_dark=1
    )
    draw_thick_curve(
        c, [(22, 24), (24, 19), (20, 15)], "darkwood", width=3, t_lit=4, t_mid=2, t_dark=0
    )

    # Sculpted coral-red leaf clusters wrapped over & around the twisted vines (leaving vine coils visible!)
    sculpt_lobe(c, 8.2, 13.5, 5.0, 4.0, "red", tones=(1, 2, 4, 5), sel_rim=1, open_sunlit=True, crevice_top=True)
    sculpt_lobe(c, 22.5, 12.8, 4.8, 3.8, "red", tones=(0, 2, 3, 4), sel_rim=0, open_sunlit=True, crevice_top=True)
    sculpt_lobe(c, 14.5, 19.2, 5.4, 3.8, "red", tones=(0, 2, 3, 4), sel_rim=0, open_sunlit=True, crevice_top=True)
    # Sunlit top-left & crown coral clusters (open rim=None!)
    sculpt_lobe(c, 13.0, 8.5, 5.6, 4.2, "red", tones=(2, 3, 4, 5), sel_rim=None, open_sunlit=True)
    sculpt_lobe(c, 19.2, 8.8, 4.4, 3.5, "red", tones=(1, 3, 4, 5), sel_rim=1, open_sunlit=True, crevice_top=True)

    # Foreground dark vine coil crossing between lower & upper coral lobes so twisted structure reads clearly
    draw_thick_curve(c, [(10, 17), (14, 15), (18, 16)], "wood", width=2, t_lit=5, t_mid=3, t_dark=1)

    # Contiguous 3-5px bright coral-salmon leaf highlights on sunlit upper-left faces
    for rx, ry, rw, rh in ((9, 6, 4, 2), (11, 5, 3, 2), (5, 11, 3, 2), (17, 7, 3, 2), (12, 17, 3, 2)):
        c.R(rx, ry, rw, rh, "red", 5)
    c.R(10, 6, 2, 2, "pink", 5)
    c.R(6, 12, 2, 2, "pink", 4)

    # Grounded 2px contact shadow beneath slate stones
    c.foot_shadow(4, 28, 24, h=2, mat="ink", t=0)
    return c


def draw_clover_patch(c: MaterialCanvas, cx: int, cy: int, *, large: bool = False) -> None:
    """Chunky 2x2 / 3x2 glowing pale-blue mana clover trefoil tucked onto moss cushions."""
    # Shaded seat pocket on moss
    c.R(cx, cy + 1, 4 if large else 3, 2, "teal", 1)
    # Top-left sunlit petal (2x2)
    c.P(cx, cy, "coolwhite", 5)
    c.P(cx + 1, cy, "glass", 6)
    c.P(cx, cy + 1, "glass", 5)
    c.P(cx + 1, cy + 1, "blue", 4)
    # Right / lower petals (chunky 2px blocks, zero isolated 1px speckles)
    c.P(cx + 2, cy, "glass", 5)
    c.P(cx + 2, cy + 1, "blue", 3)
    if large:
        c.P(cx + 3, cy + 1, "blue", 4)
        c.P(cx + 2, cy + 2, "blue", 2)
        c.P(cx + 1, cy + 2, "glass", 4)


def build_flora_moss_carpet(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-flora-moss-carpet (32x16, decal=True): Walkable 3/4 velvet teal moss & pale-blue mana clover patch."""
    c = MaterialCanvas(32, 16, ramps)

    # Low 3/4 foreshortened velvet moss cushions (broad rx > ry top planes, no foot_shadow for decal=True!)
    sculpt_lobe(c, 8.5, 9.5, 6.2, 3.6, "foliage", tones=(1, 2, 4, 5), sel_rim=1, open_sunlit=True)
    sculpt_lobe(c, 23.0, 9.2, 6.4, 3.6, "teal", tones=(1, 2, 3, 4), sel_rim=1, open_sunlit=True)
    sculpt_lobe(c, 16.0, 10.5, 7.6, 3.8, "foliage", tones=(1, 3, 4, 5), sel_rim=1, open_sunlit=True, crevice_top=True)

    # Upper-left & center overlapping velvet teal/moss pillows (rim=None on sunlit crowns for soft walkable blend)
    sculpt_lobe(c, 11.5, 6.2, 6.0, 3.4, "teal", tones=(2, 3, 4, 5), sel_rim=None, open_sunlit=True)
    sculpt_lobe(c, 20.2, 6.5, 5.6, 3.2, "foliage", tones=(2, 3, 4, 5), sel_rim=1, open_sunlit=True, crevice_top=True)
    sculpt_lobe(c, 15.5, 7.8, 5.4, 3.0, "teal", tones=(2, 3, 4, 5), sel_rim=None, open_sunlit=True)

    # Contiguous 3-6px velvet highlight pads across the 3/4 top cushion planes
    for mx, my, mw, mh, mat, t in (
        (7, 4, 5, 2, "teal", 5),
        (13, 5, 4, 2, "foliage", 6),
        (5, 8, 4, 2, "foliage", 5),
        (18, 5, 4, 2, "teal", 4),
        (14, 9, 5, 2, "teal", 4),
        (22, 8, 4, 2, "moss", 4),
    ):
        c.R(mx, my, mw, mh, mat, t)

    # Soft inter-cushion crevices (contiguous 3-4px strokes, zero dark ring on sunlit outer top)
    c.HL(11, 9, 4, "foliage", 1)
    c.HL(18, 8, 4, "teal", 1)

    # 3 asymmetric groupings of tiny pale-blue mana clovers
    draw_clover_patch(c, 8, 6, large=True)
    draw_clover_patch(c, 16, 7, large=False)
    draw_clover_patch(c, 22, 6, large=True)

    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)

    targets = {
        "hg-w05-bush-mana-berry": build_bush_mana_berry,
        "hg-w05-reeds-azure-clump": build_reeds_azure_clump,
        "hg-w05-bush-redgate-vine": build_bush_redgate_vine,
        "hg-w05-flora-moss-carpet": build_flora_moss_carpet,
    }
    for sprite_id, builder in targets.items():
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
