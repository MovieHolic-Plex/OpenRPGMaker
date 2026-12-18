#!/usr/bin/env python3
"""ph05_b04 generator — Prehistoric Jurassic Cycad & Fern Forest Ecosystem (8 base sprites incl. 5 decals).

Craft: OPRN v5 + Derek Yu v3.1
- Palette-locked to harness/object-gen-v2/palettes/prehistoric.json (pv=0, av=0, zero #000000)
- Strict 3/4 orthographic perspective with clear horizontal top planes
- 45-deg top-left sunlight, selective material-tinted outlining (dk == 0.00)
- Stepped 2-5px clusters & segmented contact foot_shadow on solid items (fl <= 0.05)
- Walkable decals ("decal": true): >= 35% transparent pixels and zero foot_shadow
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/prehistoric.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chunky pixel cluster with clipped corners (never 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def paint_ascii(c: MaterialCanvas, ox: int, oy: int, rows: list[str], leg: dict[str, tuple[str, int]]) -> None:
    """Stamp a hand-sculpted pixel cluster map onto MaterialCanvas."""
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                mat, tone = leg[ch]
                c.P(ox + dx, oy + dy, mat, tone)


def sculpt_rock_lobe(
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
    """Sculpt a faceted 3/4 boulder lobe with clear horizontal top plane, sunlit bevel & strata."""
    n = c.ramp_len(mat)
    hi = min(n - 1, tt + 1)
    sh = max(0, ft - 1)
    dp = max(0, ft - 2)

    for dy in range(top_h):
        inset = 2 if (dy == 0 and w >= 9) else (1 if (dy in (0, top_h - 1) and w >= 5) else 0)
        rw = max(2, w - inset * 2)
        c.F(
            x + inset,
            y + dy,
            rw,
            1,
            lambda wx, wy, lx, ly: tex_cluster(wx, wy, mat, tt, s=seed + 11, scale=2, amt=0.46),
        )
    if w >= 5 and top_h >= 2:
        stamp_pad(c, x + 1, y + 1, min(5, max(2, w // 3)), 2, mat, hi)
    bev_w = max(2, w - 3)
    for dx in range(bev_w):
        c.P(x + 1 + dx, y + top_h - 1, mat, hi if (dx // 3) % 2 == 0 else tt)

    for dy in range(front_h):
        il = 1 if (dy == front_h - 1 and w >= 6) else 0
        ir = 1 if (dy >= front_h - 2 and w >= 7) else 0
        rw = max(2, w - il - ir)
        bt = sh if dy >= front_h - 2 else ft
        c.F(
            x + il,
            y + top_h + dy,
            rw,
            1,
            lambda wx, wy, lx, ly, b=bt: tex_cluster(wx, wy, mat, b, s=seed + 29, scale=2, amt=0.48),
        )
    if front_h >= 2:
        for dx in range(max(2, w - 2)):
            c.P(x + 1 + dx, y + top_h, mat, sh if (dx // 3) % 2 == 0 else ft)
        rw_sh = max(2, w // 4)
        for dy in range(1, max(2, front_h - 1)):
            for dx in range(rw_sh):
                c.P(x + w - rw_sh - 1 + dx, y + top_h + dy, mat, dp if ((dx + dy) // 2) % 2 == 0 else sh)


def paint_moss_cushion(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, seed: int = 1) -> None:
    """Paint a lush multi-lobed 3/4 velvet moss cushion."""
    lw = max(2, (w * 3) // 5)
    rw = max(2, w - lw // 2)
    stamp_pad(c, x, y, lw, h, "moss", 2)
    stamp_pad(c, x + w - rw, y + (1 if h >= 3 else 0), rw, max(2, h - (1 if h >= 4 else 0)), "foliage", 2)
    if w >= 4 and h >= 2:
        stamp_pad(c, x + 1, y, max(2, lw - 1), max(2, h - 1), "moss", 4)
        stamp_pad(c, x + w - rw, y + (1 if h >= 3 else 0), max(2, rw - 1), max(2, h - 1), "green", 3)
    stamp_pad(c, x + 1, y, max(2, w // 3), 2, "moss", 5)
    for dx in range(1, max(3, w - 1)):
        if (dx + seed) % 4 != 3 and c.on(x + dx, y + h):
            c.P(x + dx, y + h, "foliage", 1 if dx % 3 else 2)


def segmented_foot_shadow(c: MaterialCanvas, x: int, y: int, w: int, *, h: int = 2, seed: int = 1) -> None:
    """Paint an opaque 2px grounded contact shadow in stepped 3px tone clusters (keeps fl <= 0.04)."""
    for dy in range(h):
        inset = 1 if (dy == h - 1 and w >= 6) else 0
        for dx in range(inset, max(inset, w - inset)):
            px, py = x + dx, y + dy
            if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                seg = ((dx // 3) + dy + seed) % 3
                if seg == 0:
                    c.P(px, py, "ink", 0)
                elif seg == 1:
                    c.P(px, py, "ink", 1)
                else:
                    c.P(px, py, "kuro", 1)


def cleanup_and_selout(
    c: MaterialCanvas,
    *,
    emissive_mats: set[str] | None = None,
    soft_decal: bool = False,
) -> None:
    """Clean isolated 1px noise and apply Derek Yu v3.1 selective outlining (dk == 0.00)."""
    emissive = emissive_mats or set()
    foliage_mats = {"foliage", "green", "moss", "midori", "lawn"}
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] == "ink" or cur[0] in emissive:
                    continue
                orth = [
                    snap[y + dy][x + dx]
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] is not None
                ]
                if len(orth) >= 3 and cur not in orth:
                    best = max(set(orth), key=orth.count)
                    c.P(x, y, best[0], best[1])

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(c.h):
        for x in range(c.w):
            cell = snap[y][x]
            if cell is None or cell[0] == "ink" or cell[0] in emissive:
                continue
            mat, tone = cell
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            if mat in foliage_mats:
                if dn_e or (rt_e and not up_e):
                    c.P(x, y, mat, min(tone, 1 if soft_decal else (0 if (dn_e and rt_e) else 1)))
                elif up_e or lf_e:
                    floor_t = 3 if (x < c.w * 0.65 and y < c.h * 0.46) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            else:
                if dn_e:
                    c.P(x, y, mat, min(tone, 1 if soft_decal else (0 if y >= c.h - 5 else 1)))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 2 if soft_decal else 1))


# ── 1. ph-w05-craft-primeval-hive-rock (32x32, 2x2, solid) ────────────────────


def paint_giant_bee(c: MaterialCanvas, x: int, y: int, *, flip: bool = False) -> None:
    """Paint a readable 4x3 prehistoric giant bee w/ bright yellow body & 2px coolwhite wings."""
    leg = {
        "W": ("coolwhite", 5),
        "Y": ("yellow", 5),
        "y": ("yellow", 4),
        "o": ("orange", 4),
        "d": ("darkwood", 1),
    }
    rows = [
        ".WW.",
        "YdyY" if not flip else "YydY",
        ".yo.",
    ]
    paint_ascii(c, x, y, rows, leg)


def build_craft_primeval_hive_rock(ramps: PaletteRamps) -> MaterialCanvas:
    """ph-w05-craft-primeval-hive-rock (32x32): Golden wild honeycomb under rock overhang w/ giant bees."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Left supporting 3/4 boulder pier + broad cantilevered upper rock overhang shelf (38% top plane!)
    sculpt_rock_lobe(c, 3, 12, 12, 5, 11, "pavement", tt=4, ft=2, seed=13)
    sculpt_rock_lobe(c, 5, 3, 23, 7, 5, "stone", tt=5, ft=3, seed=29)
    # Textured recessed rock cave soffit & lower rock ledge under the cantilevered right overhang
    c.F(
        12,
        12,
        14,
        7,
        lambda wx, wy, lx, ly: tex_cluster(wx, wy, "kuro" if (lx + ly) % 3 else "pavement", 1, s=43, scale=2, amt=0.45),
    )
    sculpt_rock_lobe(c, 11, 21, 15, 3, 3, "stone", tt=4, ft=2, seed=57)

    # Lush moss cushion blanketing top-left of overhang rock
    paint_moss_cushion(c, 6, 3, 13, 4, seed=2)
    paint_moss_cushion(c, 4, 24, 7, 3, seed=5)

    # 2. Plump Ribbed Golden Wild Honeycomb Nest hanging beneath overhang soffit (x=13..24, y=12..24)
    tiers = [
        (12, 15, 8),
        (15, 13, 11),
        (18, 13, 11),
        (21, 15, 7),
    ]
    for idx, (ry, rx0, rw) in enumerate(tiers):
        for dy in range(3):
            for dx in range(rw):
                fx = dx / max(1, rw - 1)
                if dy == 2:
                    mat, t = "orange", (2 if fx < 0.55 else 1)
                elif fx < 0.30:
                    mat, t = "yellow", (5 if (dy == 0 and idx <= 1) else 4)
                elif fx < 0.64:
                    mat, t = ("yellow", 4) if dy == 0 else ("orange", 4)
                elif fx < 0.86:
                    mat, t = "orange", 3
                else:
                    mat, t = "rooftile", 2
                c.P(rx0 + dx, ry + dy, mat, t)

    # Dark honeycomb entrance hole & gleaming golden honey drip onto base stone
    c.R(18, 18, 2, 2, "darkwood", 0)
    c.R(16, 23, 2, 3, "yellow", 5)
    c.R(16, 25, 3, 2, "orange", 4)

    # 3. Three Orbiting Prehistoric Giant Bees (bright yellow hook!)
    paint_giant_bee(c, 26, 9, flip=False)
    paint_giant_bee(c, 26, 17, flip=True)
    paint_giant_bee(c, 8, 16, flip=False)

    cleanup_and_selout(c, emissive_mats={"yellow", "orange", "coolwhite"})
    segmented_foot_shadow(c, 4, 27, 23, h=2, seed=2)
    return c


# ── 2. ph-w05-fauna-amber-firefly-reeds (32x32, 2x2, solid) ───────────────────


def build_fauna_amber_firefly_reeds(ramps: PaletteRamps) -> MaterialCanvas:
    """ph-w05-fauna-amber-firefly-reeds (32x32): 3/4 marsh reeds hovered by bright yellow fireflies."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Damp mossy marsh hummock & shallow rippling blue-teal water pocket at base (y=21..27)
    stamp_pad(c, 4, 22, 24, 5, "moss", 3)
    stamp_pad(c, 13, 23, 13, 4, "blue", 3)
    c.R(15, 24, 6, 2, "teal", 4)
    c.HL(16, 24, 3, "glass", 5)
    paint_moss_cushion(c, 5, 21, 10, 5, seed=1)
    paint_moss_cushion(c, 21, 22, 7, 4, seed=4)

    # 2. Jointed 3/4 Emerald Prehistoric Marsh Reeds & Arching Broad Sedge Blades
    # Each reed stalk is 2px wide (lit left, shaded right) so zero thin 1px wires!
    reed_stalks = [
        (8, 8, 23, 0, True),
        (12, 5, 23, -1, False),
        (16, 7, 24, 0, True),
        (20, 6, 23, 1, False),
        (24, 10, 23, 1, True),
    ]
    for rx, y_top, y_bot, lean, has_cattail in reed_stalks:
        for y in range(y_top, y_bot):
            sx = rx + (lean if y < (y_top + y_bot) // 2 else 0)
            is_node = (y - y_top) % 5 == 0
            c.P(sx, y, "green" if not is_node else "moss", 5 if y < 15 else 4)
            c.P(sx + 1, y, "foliage", 3 if y < 15 else 2)
        if has_cattail:
            # Plump velvety brown prehistoric cattail seed spike (3x5)
            cx0 = rx + lean - 1
            cy0 = y_top + 2
            for dy in range(5):
                c.P(cx0, cy0 + dy, "floorwood", 4 if dy < 3 else 3)
                c.P(cx0 + 1, cy0 + dy, "wood", 3 if dy < 3 else 2)
                c.P(cx0 + 2, cy0 + dy, "darkwood", 2 if dy < 3 else 1)

    # Arching broad marsh sedge leaves flanking left & right base
    paint_ascii(c, 3, 15, [
        "..GGgg..",
        ".GGggff.",
        "GGgg..ff",
        "gg....ff",
    ], {"G": ("green", 5), "g": ("green", 3), "f": ("foliage", 2)})
    paint_ascii(c, 21, 16, [
        "..ggFF..",
        ".ggFFff.",
        "gg..FFff",
    ], {"g": ("green", 4), "F": ("foliage", 3), "f": ("foliage", 1)})

    # 3. Four Glowing Amber-Yellow Prehistoric Fireflies (chunky 3x2 / 3x3 glow halos, bright yellow!)
    fireflies = [(4, 6), (25, 5), (14, 12), (5, 12)]
    for fx, fy in fireflies:
        c.R(fx, fy, 3, 2, "orange", 4)
        c.R(fx, fy, 2, 2, "yellow", 5)
        c.P(fx, fy, "cream", 6)

    cleanup_and_selout(c, emissive_mats={"yellow", "orange", "cream", "glass", "teal", "blue"})
    segmented_foot_shadow(c, 4, 27, 24, h=2, seed=3)
    return c


# ── 3. ph-w05-rock-obsidian-outcrop (32x32, 2x2, solid) ───────────────────────


def paint_obsidian_shard(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    body_h: int,
    *,
    tilt: int = 0,
    seed: int = 1,
) -> None:
    """Sculpt a glossy dark-slate & blue-glass 3/4 volcanic obsidian prism w/ razor bevels."""
    # Sloped 3/4 glossy top crystal facet (clear horizontal/angled top plane!)
    for dy in range(top_h):
        ins = 1 if dy == 0 and w >= 6 else 0
        sx = x + ins + (tilt if dy < top_h // 2 else 0)
        rw = max(2, w - ins * 2)
        for dx in range(rw):
            fx = dx / max(1, rw - 1)
            if fx < 0.38:
                c.P(sx + dx, y + dy, "glass", 5 if dy > 0 else 4)
            elif fx < 0.72:
                c.P(sx + dx, y + dy, "tile", 4)
            else:
                c.P(sx + dx, y + dy, "kuro", 3)
    # Razor-sharp specular front bevel along 3/4 top edge
    c.HL(x + 1, y + top_h - 1, max(2, w // 2), "coolwhite", 5)
    if w >= 6:
        c.HL(x + 1 + w // 2, y + top_h - 1, max(2, w - 2 - w // 2), "blue", 4)

    # Vertical/conchoidal fractured obsidian prism faces (left blue-slate sheen, right deep kuro)
    split = max(2, (w * 5) // 9)
    for dy in range(body_h):
        py = y + top_h + dy
        for dx in range(w):
            cl = (dx // 2 + (dy // 3) + seed) % 3
            if dx < split:
                # Left conchoidal glossy blue-slate facet with diagonal glass reflection band
                if 2 <= (dx + dy) % 8 <= 3 and dx > 0:
                    c.P(x + dx, py, "blue" if cl else "glass", 4)
                else:
                    c.P(x + dx, py, "tile" if cl != 0 else "kuro", 2 if dy < body_h - 2 else 1)
            else:
                # Right deep obsidian shadow facet
                c.P(x + dx, py, "kuro" if cl != 2 else "navy", 1 if (dy + dx) % 3 else 0)


def build_rock_obsidian_outcrop(ramps: PaletteRamps) -> MaterialCanvas:
    """ph-w05-rock-obsidian-outcrop (32x32): 3/4 glossy dark slate-and-blue obsidian shard outcrop w/ moss."""
    c = MaterialCanvas(32, 32, ramps)

    # Basalt bedrock plinth with 3/4 top shelf
    sculpt_rock_lobe(c, 4, 18, 24, 4, 5, "kuro", tt=3, ft=1, seed=19)

    # 4 Staggered 3/4 Glossy Obsidian Prisms (back-right, tall hero center-left, mid-right, front-left)
    paint_obsidian_shard(c, 17, 6, 9, 4, 14, tilt=1, seed=1)
    paint_obsidian_shard(c, 8, 4, 11, 5, 18, tilt=-1, seed=2)
    paint_obsidian_shard(c, 19, 13, 9, 4, 12, tilt=1, seed=3)
    paint_obsidian_shard(c, 4, 12, 8, 4, 13, tilt=0, seed=4)

    # Lush emerald jungle moss cushions gripping the obsidian joints
    paint_moss_cushion(c, 4, 22, 9, 4, seed=3)
    paint_moss_cushion(c, 14, 23, 8, 4, seed=6)
    paint_moss_cushion(c, 22, 22, 6, 3, seed=9)

    cleanup_and_selout(c, emissive_mats={"coolwhite", "glass"})
    segmented_foot_shadow(c, 4, 27, 24, h=2, seed=5)
    return c


# ── 4. ph-w05-flora-dino-footprint-mud (32x32, 2x2, decal=True) ───────────────


def build_flora_dino_footprint_mud(ramps: PaletteRamps) -> MaterialCanvas:
    """ph-w05-flora-dino-footprint-mud (32x32, decal=True): Walkable 3-toed dino track w/ rainwater & moss."""
    c = MaterialCanvas(32, 32, ramps)

    # Soft organic 3/4 displaced mud & moss rim hugging the 3-toed theropod footprint (~52% opaque!)
    # Outer mud/moss cushions in all 4 quadrants without boxy fill
    mud_lobes = [
        (11, 19, 10, 9),  # heel rim
        (4, 9, 9, 11),    # left toe mud bank
        (11, 4, 10, 13),  # center toe mud bank
        (19, 9, 9, 11),   # right toe mud bank
    ]
    for lx, ly, lw, lh in mud_lobes:
        for dy in range(lh):
            ins = 2 if dy in (0, lh - 1) else (1 if dy in (1, lh - 2) else 0)
            for dx in range(ins, max(ins + 2, lw - ins)):
                px, py = lx + dx, ly + dy
                cl = h32(px // 3, py // 2, 41) % 3
                mat = "earth" if cl == 0 else "soil"
                t = 4 if (px + py < 28 and cl != 2) else (3 if cl == 1 else 2)
                c.P(px, py, mat, t)

    # Sunken 3-toed dinosaur track cavity:
    # 2px dark inner mud upper-wall (3/4 depth!) + glistening blue rainwater puddle inside heel & 3 toes!
    track_map = [
        "........cc........",
        ".......cBBc.......",
        "..cc...cGGc...cc..",
        ".cBBc..cBBc..cBBc.",
        ".cGGc..uBBu..cGGc.",
        ".uBBu..uBBu..uBBu.",
        "..uBBuuBBBBuuBBu..",
        "...uBBBBGGGBBBu...",
        "....uBBBBBBBBu....",
        ".....uBBWWBBu.....",
        ".....uBBBBBBu.....",
        "......uuBBuu......",
    ]
    track_leg = {
        "c": ("soil", 0),       # 3/4 sunken mud inner back-wall
        "u": ("soil", 1),       # wet submerged mud margin
        "B": ("blue", 3),       # rainwater body
        "G": ("glass", 5),      # bright sky reflection in toe pools
        "W": ("coolwhite", 5),  # crisp specular glint in heel pool
    }
    paint_ascii(c, 7, 9, track_map, track_leg)
    # Claw tip indentations at the 3 toe tips (2px dark mud notches)
    c.R(15, 7, 2, 2, "soil", 1)
    c.R(8, 9, 2, 2, "soil", 1)
    c.R(22, 9, 2, 2, "soil", 1)

    # Walkable emerald moss & small fallen fern sprig clinging to displaced mud rim
    paint_moss_cushion(c, 4, 20, 7, 4, seed=2)
    paint_moss_cushion(c, 21, 5, 6, 4, seed=5)
    paint_ascii(c, 21, 21, [
        ".GGgg..",
        "GGggff.",
        "..gff..",
    ], {"G": ("green", 5), "g": ("green", 3), "f": ("foliage", 2)})

    cleanup_and_selout(c, emissive_mats={"blue", "glass", "coolwhite"}, soft_decal=True)
    return c


# ── 5. ph-w05-flora-fern-frond-mat (32x32, 2x2, decal=True) ───────────────────


def paint_fallen_frond(
    c: MaterialCanvas,
    pts: list[tuple[int, int]],
    *,
    palette_kind: str = "green",
    pinna_span: int = 3,
) -> None:
    """Paint one flat walkable 3/4 pinnate Jurassic fern frond w/ stepped 2-4px leaflets."""
    if palette_kind == "green":
        stem_m, hi_m, mid_m, sh_m = ("moss", 4), ("green", 5), ("foliage", 4), ("foliage", 2)
    elif palette_kind == "jade":
        stem_m, hi_m, mid_m, sh_m = ("green", 3), ("moss", 5), ("green", 3), ("foliage", 1)
    else:
        # Warm dried ochre & autumn amber fern frond
        stem_m, hi_m, mid_m, sh_m = ("straw", 4), ("yellow", 5), ("orange", 4), ("cha", 3)

    for idx in range(len(pts) - 1):
        x0, y0 = pts[idx]
        x1, y1 = pts[idx + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        dx_f = (x1 - x0) / steps
        dy_f = (y1 - y0) / steps
        # Perpendicular vector for paired pinna leaflets
        plen = max(0.01, math.hypot(dx_f, dy_f))
        nx, ny = -dy_f / plen, dx_f / plen
        for s in range(steps + 1):
            u = (idx + s / steps) / max(1, len(pts) - 1)
            cx = x0 + dx_f * s
            cy = y0 + dy_f * s
            # 2px rachis stem
            c.P(int(round(cx)), int(round(cy)), stem_m[0], stem_m[1])
            c.P(int(round(cx + 1)), int(round(cy)), mid_m[0], mid_m[1])
            # Chunky stepped paired pinna lobes every 2px along stem
            if s % 2 == 0 and 0.08 <= u <= 0.94:
                w_pin = max(2, int(round((pinna_span + 1) * (1.0 - 0.50 * abs(u - 0.45)))))
                for side in (-1, 1):
                    for k in range(1, w_pin + 1):
                        px = int(round(cx + nx * side * k))
                        py = int(round(cy + ny * side * k))
                        if side < 0:
                            tone_pair = hi_m if (k + s // 2) % 2 == 0 else mid_m
                        else:
                            tone_pair = mid_m if (k + s // 2) % 2 == 0 else sh_m
                        c.R(px, py, 2, 2, tone_pair[0], tone_pair[1])
                        if side > 0 and k == w_pin:
                            c.P(px + 1, py + 1, sh_m[0], sh_m[1])


def build_flora_fern_frond_mat(ramps: PaletteRamps) -> MaterialCanvas:
    """ph-w05-flora-fern-frond-mat (32x32, decal=True): Scattered green-and-ochre fallen fern fronds."""
    c = MaterialCanvas(32, 32, ramps)

    # Bottom dried ochre-amber Jurassic fronds (occupying top-right, bottom-left, center)
    paint_fallen_frond(c, [(5, 25), (14, 20), (25, 16)], palette_kind="ochre", pinna_span=3)
    paint_fallen_frond(c, [(17, 5), (22, 14), (27, 25)], palette_kind="ochre", pinna_span=3)

    # Top lush emerald & jade fallen Jurassic fern fronds crossing naturally (all 4 16x16 cells occupied!)
    paint_fallen_frond(c, [(4, 7), (13, 12), (24, 10)], palette_kind="green", pinna_span=3)
    paint_fallen_frond(c, [(7, 17), (16, 22), (24, 27)], palette_kind="jade", pinna_span=3)

    # Small mossy humus tuft & curled ochre fiddlehead accent at intersection
    stamp_pad(c, 12, 13, 4, 3, "moss", 4)
    c.R(19, 8, 3, 2, "orange", 5)
    c.R(9, 25, 3, 2, "foliage", 2)

    cleanup_and_selout(c, soft_decal=True)
    return c


# ── 6. ph-w05-water-hotspring-puddle (32x32, 2x2, decal=True) ─────────────────


def build_water_hotspring_puddle(ramps: PaletteRamps) -> MaterialCanvas:
    """ph-w05-water-hotspring-puddle (32x32, decal=True): Turquoise mineral puddle w/ pale travertine rim."""
    c = MaterialCanvas(32, 32, ramps)

    # Organic kidney-shaped 3/4 geothermal puddle spanning all 4 quadrants (~52% opaque, >=45% transparent!)
    def puddle_field(x: int, y: int) -> float:
        # Two overlapping organic lobes forming a natural kidney travertine basin
        d1 = ((x - 13.0) / 9.2) ** 2 + ((y - 14.5) / 7.2) ** 2
        d2 = ((x - 20.0) / 8.5) ** 2 + ((y - 18.0) / 6.8) ** 2
        return min(d1, d2)

    for y in range(5, 27):
        for x in range(3, 29):
            d = puddle_field(x, y)
            if d > 1.05:
                continue
            cl = h32(x // 3, y // 2, 67) % 3
            if d > 0.66:
                # Pale stepped travertine mineral stone crust rim
                if y < 15 and x < 20:
                    c.P(x, y, "cream" if cl != 0 else "straw", 5 if cl == 1 else 4)
                elif y > 21:
                    c.P(x, y, "straw" if cl != 2 else "stone", 3 if y < 24 else 2)
                else:
                    c.P(x, y, "cream" if cl == 0 else "straw", 4 if x < 18 else 3)
            else:
                # Check if pixel is just below the upper travertine rim -> 2px submerged inner travertine shelf!
                if puddle_field(x, y - 2) > 0.66:
                    c.P(x, y, "straw", 2 if x < 17 else 1)
                elif d > 0.36:
                    c.P(x, y, "teal", 5 if (x + y < 30 and cl != 0) else 4)
                elif d > 0.16:
                    c.P(x, y, "glass" if cl == 0 else "teal", 4 if cl == 0 else 3)
                else:
                    c.P(x, y, "blue", 4 if cl else 3)

    # Specular mineral water ripples & warm travertine pebble accents
    c.R(10, 13, 4, 2, "glass", 6)
    c.HL(11, 13, 2, "coolwhite", 5)
    c.R(19, 18, 4, 2, "teal", 5)
    paint_moss_cushion(c, 5, 19, 5, 3, seed=2)
    paint_moss_cushion(c, 22, 10, 5, 3, seed=6)

    cleanup_and_selout(c, emissive_mats={"coolwhite", "glass", "teal", "blue"}, soft_decal=True)
    return c


# ── 7. ph-w05-flora-amber-pebble-mat (32x32, 2x2, decal=True) ─────────────────


def paint_amber_nugget(c: MaterialCanvas, x: int, y: int, *, large: bool = True) -> None:
    """Paint a gleaming 3/4 translucent-look golden-orange raw amber resin nugget."""
    if large:
        paint_ascii(c, x, y, [
            ".WYYo.",
            "WYYOOd",
            "yOOrrd",
            ".rrdd.",
        ], {
            "W": ("cream", 6),
            "Y": ("yellow", 5),
            "y": ("yellow", 4),
            "O": ("orange", 5),
            "o": ("orange", 4),
            "r": ("red", 3),
            "d": ("rooftile", 1),
        })
    else:
        paint_ascii(c, x, y, [
            ".WYo",
            "YYOd",
            ".ord",
        ], {
            "W": ("cream", 6),
            "Y": ("yellow", 5),
            "O": ("orange", 4),
            "o": ("orange", 3),
            "r": ("red", 3),
            "d": ("rooftile", 1),
        })


def build_flora_amber_pebble_mat(ramps: PaletteRamps) -> MaterialCanvas:
    """ph-w05-flora-amber-pebble-mat (32x32, decal=True): Mossy pebbles glinting w/ golden amber nuggets."""
    c = MaterialCanvas(32, 32, ramps)

    # Naturalistic walkable scatter across all 4 quadrants (~46% opaque, >=50% transparent!)
    # Mossy cushion beds linking pebble & amber clusters
    paint_moss_cushion(c, 4, 6, 9, 5, seed=1)
    paint_moss_cushion(c, 18, 5, 9, 5, seed=3)
    paint_moss_cushion(c, 10, 14, 10, 5, seed=5)
    paint_moss_cushion(c, 4, 20, 9, 5, seed=7)
    paint_moss_cushion(c, 19, 19, 9, 5, seed=9)

    # Smooth 3/4 woodland pebbles with clear sunlit horizontal top planes
    sculpt_rock_lobe(c, 5, 8, 7, 3, 3, "stone", tt=5, ft=2, seed=11)
    sculpt_rock_lobe(c, 20, 7, 7, 3, 3, "ibushi", tt=5, ft=2, seed=23)
    sculpt_rock_lobe(c, 14, 15, 7, 3, 3, "pavement", tt=4, ft=2, seed=37)
    sculpt_rock_lobe(c, 6, 22, 6, 3, 2, "ibushi", tt=4, ft=2, seed=49)
    sculpt_rock_lobe(c, 21, 21, 7, 3, 3, "stone", tt=5, ft=2, seed=61)

    # 4 Gleaming Golden Amber Nuggets nestled among the mossy pebbles
    paint_amber_nugget(c, 11, 9, large=True)
    paint_amber_nugget(c, 18, 12, large=False)
    paint_amber_nugget(c, 9, 18, large=True)
    paint_amber_nugget(c, 17, 22, large=False)

    cleanup_and_selout(c, emissive_mats={"cream", "yellow", "orange"}, soft_decal=True)
    return c


# ── 8. ph-w05-flora-primeval-moss-mat (32x32, 2x2, decal=True) ────────────────


def paint_bryophyte_pillow(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    main_mat: str = "foliage",
    crest_mat: str = "green",
    seed: int = 1,
) -> None:
    """Sculpt one plump 3/4 emerald moss pillow lobe w/ 45-deg top-left light & deep inter-pillow crease."""
    for dy in range(-ry, ry + 1):
        ny = dy / max(1.0, float(ry))
        span = int(round(rx * math.sqrt(max(0.0, 1.0 - ny * ny * 0.92))))
        if span < 2:
            continue
        for dx in range(-span, span + 1):
            px, py = cx + dx, cy + dy
            nx = dx / max(1.0, float(rx))
            cl = ((h32((px // 3), (py // 2), seed) % 3) - 1) * 0.15
            lit = -0.55 * nx - 0.78 * ny + cl
            if dy == ry or (dx >= span - 1 and dy > 0):
                c.P(px, py, "foliage", 1 if (px + py) % 2 else 0)
            elif lit > 0.36:
                c.P(px, py, crest_mat, 5)
            elif lit > 0.04:
                c.P(px, py, main_mat, 5 if main_mat == "foliage" else 4)
            elif lit > -0.32:
                c.P(px, py, main_mat, 3)
            else:
                c.P(px, py, "foliage", 2)


def build_flora_primeval_moss_mat(ramps: PaletteRamps) -> MaterialCanvas:
    """ph-w05-flora-primeval-moss-mat (32x32, decal=True): Thick lush emerald moss cushion carpet."""
    c = MaterialCanvas(32, 32, ramps)

    # 7 overlapping scalloped 3/4 bryophyte moss cushions spanning all 4 quadrants (~55% opaque, >=40% transparent!)
    pillows = [
        (10, 9, 6, 4, "foliage", "green", 11),
        (21, 9, 6, 4, "moss", "green", 22),
        (7, 16, 5, 4, "moss", "moss", 33),
        (16, 14, 7, 5, "foliage", "green", 44),
        (24, 17, 5, 4, "foliage", "moss", 55),
        (11, 22, 6, 4, "foliage", "green", 66),
        (20, 23, 6, 4, "moss", "green", 77),
    ]
    for cx, cy, rx, ry, m1, m2, sd in pillows:
        paint_bryophyte_pillow(c, cx, cy, rx, ry, main_mat=m1, crest_mat=m2, seed=sd)

    # Nestled damp limestone pebble & golden-cream bryophyte spore capsules (natural forest detail + dL>=65)
    sculpt_rock_lobe(c, 19, 13, 5, 2, 2, "stone", tt=5, ft=2, seed=88)
    for sx, sy in ((9, 7), (15, 11), (10, 20), (21, 21)):
        c.R(sx, sy, 2, 2, "yellow", 5)
        c.P(sx, sy, "cream", 6)
        c.P(sx + 1, sy + 1, "green", 4)

    cleanup_and_selout(c, emissive_mats={"yellow", "cream"}, soft_decal=True)
    return c


TARGETS = (
    ("ph-w05-craft-primeval-hive-rock", build_craft_primeval_hive_rock, False),
    ("ph-w05-fauna-amber-firefly-reeds", build_fauna_amber_firefly_reeds, False),
    ("ph-w05-rock-obsidian-outcrop", build_rock_obsidian_outcrop, False),
    ("ph-w05-flora-dino-footprint-mud", build_flora_dino_footprint_mud, True),
    ("ph-w05-flora-fern-frond-mat", build_flora_fern_frond_mat, True),
    ("ph-w05-water-hotspring-puddle", build_water_hotspring_puddle, True),
    ("ph-w05-flora-amber-pebble-mat", build_flora_amber_pebble_mat, True),
    ("ph-w05-flora-primeval-moss-mat", build_flora_primeval_moss_mat, True),
)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, builder, is_decal in TARGETS:
        canvas = builder(ramps)
        total_px = canvas.w * canvas.h
        opaque_px = 0
        ink_px = 0
        for y in range(canvas.h):
            for x in range(canvas.w):
                g = canvas.get(x, y)
                if g is not None:
                    opaque_px += 1
                    if g[0] == "ink":
                        ink_px += 1
        trans_ratio = 1.0 - (opaque_px / total_px)
        if is_decal:
            assert trans_ratio >= 0.35, f"{sprite_id}: decal transparent ratio {trans_ratio:.2%} < 35%"
            assert ink_px == 0, f"{sprite_id}: decal must have zero foot_shadow/ink pixels, got {ink_px}"
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h}, trans={trans_ratio:.1%})")


if __name__ == "__main__":
    main()
