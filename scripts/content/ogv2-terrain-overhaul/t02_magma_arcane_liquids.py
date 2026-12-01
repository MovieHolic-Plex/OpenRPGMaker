#!/usr/bin/env python3
"""T02 (Cycle-1 VQA Overhaul) — 7 Volcanic Magma, Abyssal & Arcane Liquids.

Generates:
  - tiledata/beodeul-terrain-overhaul/t02/masters/<autotileId>-f<0..F-1>.png (60 frames total)
  - tiledata/beodeul-terrain-overhaul/t02/cells/<autotileId>/f<0..F-1>/m<000..255>.png + b<00..15>.png
  - tiledata/beodeul-terrain-overhaul/t02/qa/<autotileId>.png
  - tiledata/beodeul-terrain-overhaul/t02/manifest.json (with updated qaCardSha256)

Cycle-1 Adversarial VQA Guarantees:
  1. ZERO non-wrapping horizontal trenches (y=10..15 shutter stripes): all 4 vertical
     4-row courses (0..3, 4..7, 8..11, 12..15) carry identical tone & ripple density
     at staggered horizontal offsets wrapping seamlessly across x=0..15 and y=0..15.
  2. ZERO b00 landmarks / synchronized perimeter blinking: b00 is a 100% landmark-free,
     smoothly flowing fluid weave across all frames f0..F-1; discrete stars, scarlet
     glints, and asynchronous rising/popping bubbles live strictly inside b01..b15 (m == 255).
  3. Authentic gold_dungeon_lava-caliber molten lava (~70% warm incandescent red-orange-gold
     magma river + irregular diagonal/curved warm charred-maroon/basalt slag crust ridges
     that drift & pulse across f0..f7, zero orthogonal purple waffle grid).
  4. Upgraded 3/4 basin rims via synthesize_basin_47(style="natural" | "ashlar"):
     true 6px 2-course staggered ashlar masonry walls & scalloped craggy 3/4 natural banks
     with zero E/W/S comb-teeth or green grass halos.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Callable

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
OGV2_PKG = ROOT / "harness" / "object-gen-v2"
if str(OGV2_PKG) not in sys.path:
    sys.path.insert(0, str(OGV2_PKG))

from objectgen_v2.palette import pixel_sha256  # noqa: E402
from objectgen_v2.terrain import (  # noqa: E402
    CANON_47,
    BasinRimSpec,
    Color,
    compute_terrain_cells_digest,
    render_dual_context_qa_card,
    synthesize_basin_47,
)

PALETTE_PATH = OGV2_PKG / "palettes" / "fable-city.json"
ANCHORS_DIR = ROOT / "tiledata" / "beodeul-terrain-overhaul" / "anchors"
OUT_DIR = ROOT / "tiledata" / "beodeul-terrain-overhaul" / "t02"

Grid = list[list[Color]]


def load_ramps() -> dict[str, list[Color]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramp: list[Color] = []
        for h in hexes:
            s = h.lstrip("#")
            r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
            if (r, g, b) == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
            ramp.append((r, g, b, 255))
        out[name] = ramp
    return out


def make_grid(w: int, h: int, fill: Color) -> Grid:
    return [[fill for _ in range(w)] for _ in range(h)]


def clone_grid(g: Grid) -> Grid:
    return [row[:] for row in g]


def grid_to_image(g: Grid) -> Image.Image:
    h = len(g)
    w = len(g[0])
    im = Image.new("RGBA", (w, h))
    im.putdata([col for row in g for col in row])
    return im


def put_wrap(g16: Grid, x: int, y: int, col: Color) -> None:
    g16[y % 16][x % 16] = col


def hrun_wrap(g16: Grid, x0: int, y: int, cols: list[Color] | tuple[Color, ...]) -> None:
    ym = y % 16
    for i, c in enumerate(cols):
        g16[ym][(x0 + i) % 16] = c


def put_safe_inner(sub: Grid, x: int, y: int, col: Color) -> None:
    """Write strictly inside (2..13, 2..13) so the 2px shared seam ring stays 100% locked."""
    if 2 <= x <= 13 and 2 <= y <= 13:
        sub[y][x] = col


def hrun_inner(sub: Grid, x0: int, y: int, cols: list[Color] | tuple[Color, ...]) -> None:
    if 2 <= y <= 13:
        for i, c in enumerate(cols):
            x = x0 + i
            if 2 <= x <= 13:
                sub[y][x] = c


def assemble_master_64(subcells: list[Grid]) -> Image.Image:
    assert len(subcells) == 16
    b00 = subcells[0]
    # Lock exact 1px outer ring to b00 -> border_mismatch == 0.00 guaranteed
    for j in range(1, 16):
        sj = subcells[j]
        for k in range(16):
            sj[0][k] = b00[0][k]
            sj[15][k] = b00[15][k]
            sj[k][0] = b00[k][0]
            sj[k][15] = b00[k][15]

    g64 = make_grid(64, 64, b00[0][0])
    for ty in range(4):
        for tx in range(4):
            sub = subcells[ty * 4 + tx]
            for ly in range(16):
                row_dst = g64[ty * 16 + ly]
                row_src = sub[ly]
                ox = tx * 16
                for lx in range(16):
                    row_dst[ox + lx] = row_src[lx]
    return grid_to_image(g64)


def make_seamless_fluid_weave_16(
    c_mid: Color,
    c_deep: Color,
    c_sub1: Color,
    c_sub2: Color,
    c_rip1: Color,
    c_rip2: Color,
    *,
    flow_x: int,
    seed_shift: int = 0,
) -> Grid:
    """Build a 100% landmark-free, trench-free 16x16 periodic fluid weave.

    Divides y=0..15 into four equal-density 4-row courses at brick/knight offsets
    (0, 9, 4, 12) so every 4px vertical slice has identical luminance & gradient
    (eliminating y=10..15 Venetian-blind shutter stripes) while wrapping seamlessly
    across x=15->0 and y=15->0.
    """
    g = make_grid(16, 16, c_mid)
    course_offsets = (0, 9, 4, 12)
    sub_drift = flow_x // 2

    for c_idx, xo in enumerate(course_offsets):
        yb = c_idx * 4
        b = xo + seed_shift
        # Row +0: balanced subsurface currents
        hrun_wrap(g, b + sub_drift, yb + 0, (c_sub1, c_sub1, c_sub2, c_sub1, c_mid))
        hrun_wrap(g, b + 8 + sub_drift, yb + 0, (c_deep, c_deep, c_sub1, c_deep))
        # Row +1: gentle primary horizontal wavelet + counter subsurface current
        hrun_wrap(g, b + 2 + flow_x, yb + 1, (c_sub2, c_rip1, c_rip2, c_rip1))
        hrun_wrap(g, b + 10 + sub_drift, yb + 1, (c_sub1, c_deep, c_deep, c_sub1))
        # Row +2: crisp 1px dark wavelet trough under row +1 + soft mid ribbon
        hrun_wrap(g, b + 3 + flow_x, yb + 2, (c_deep, c_deep, c_deep))
        hrun_wrap(g, b + 9 + flow_x, yb + 2, (c_sub1, c_sub2, c_rip1, c_sub2))
        # Row +3: staggered secondary wavelet + trough
        hrun_wrap(g, b + 10 + flow_x, yb + 3, (c_deep, c_deep))
        hrun_wrap(g, b + 5 + sub_drift, yb + 3, (c_sub2, c_rip1, c_sub2))
        hrun_wrap(g, b + 13 + sub_drift, yb + 3, (c_deep, c_sub1, c_mid))

    return g


def add_interior_weave_variation(
    sub: Grid,
    b_idx: int,
    flow_x: int,
    c_deep: Color,
    c_sub2: Color,
    c_rip1: Color,
    c_rip2: Color,
) -> None:
    """Break up any subtle 16px background repeat inside (3..12, 3..12) of b01..b15."""
    vx1 = 3 + ((b_idx * 5 + flow_x) % 6)
    vy1 = 3 + ((b_idx * 3) % 4)
    hrun_inner(sub, vx1, vy1, (c_sub2, c_rip1, c_rip2, c_sub2))
    hrun_inner(sub, vx1 + 1, vy1 + 1, (c_deep, c_deep))

    vx2 = 4 + ((b_idx * 7 + 16 - flow_x) % 5)
    vy2 = 8 + ((b_idx * 5) % 4)
    hrun_inner(sub, vx2, vy2, (c_rip1, c_rip2, c_rip1))
    hrun_inner(sub, vx2, vy2 + 1, (c_deep, c_deep))


# ---------------------------------------------------------------------------
# 1. beodeul_liquid_molten_lava (8 frames @ 8 fps, style="natural")
# ---------------------------------------------------------------------------
# Modeled directly after gold_dungeon_lava.png:
# ~70% glowing incandescent red-orange-gold molten magma river + ~30% irregular,
# varied-size diagonal/curved warm charred-maroon/basalt crust ridges & plates.
def _stamp_lava_billow_wrap(
    g16: Grid,
    x0: int,
    y0: int,
    variant: int,
    pulse: int,
    R: dict[str, list[Color]],
) -> None:
    """Stamp an asymmetric gold_dungeon_lava-style magma upwelling + warm charred crust ridge."""
    c_crust0 = R["brick"][0]     # #2e1830 warm charred crust core
    c_crust1 = R["maple"][0]     # #2c1024 dark maroon slag
    c_crust2 = R["brick"][1]     # #4a2236 scorched basalt rim
    c_scorch = R["brick"][2]     # #6b2c2b glowing ember edge
    c_red2 = R["red"][2]         # #8e2a30 deep crimson magma
    c_red3 = R["red"][3]         # #b84434 scarlet magma
    c_red4 = R["red"][4]         # #d86a44 bright vermilion
    c_org3 = R["orange"][3]      # #d07a2c molten orange
    c_org4 = R["orange"][4]      # #e8a448 bright amber-gold
    c_org5 = R["orange"][5]      # #f6cc7c pale molten gold
    c_yel4 = R["yellow"][4]      # #ecd060 incandescent gold

    hot_peak = c_org5 if pulse else c_yel4
    hot_mid = c_yel4 if pulse else c_org4

    if variant == 0:
        # Broad 6px billowing gold-orange magma crest over a 5px diagonal charred crust plate
        hrun_wrap(g16, x0 + 1, y0 + 0, (c_red3, c_org3, c_org4, c_org3, c_red3))
        hrun_wrap(g16, x0 + 0, y0 + 1, (c_org3, c_org4, hot_mid, hot_peak, c_org4, c_red4))
        hrun_wrap(g16, x0 + 0, y0 + 2, (c_red4, c_scorch, c_crust1, c_crust0, c_crust2, c_org3))
        hrun_wrap(g16, x0 + 2, y0 + 3, (c_red2, c_crust2, c_crust0, c_scorch, c_red3))
    elif variant == 1:
        # Compact angled 4px magma tongue + diagonal slag splinter
        hrun_wrap(g16, x0 + 1, y0 + 0, (c_org3, hot_mid, c_org4, c_red4))
        hrun_wrap(g16, x0 + 0, y0 + 1, (c_red4, c_org4, hot_mid, c_scorch, c_crust1))
        hrun_wrap(g16, x0 + 1, y0 + 2, (c_scorch, c_crust0, c_crust1, c_red2))
    else:
        # Sweeping sinuous fissure crest + low scorched ridge
        hrun_wrap(g16, x0 + 0, y0 + 0, (c_red4, c_org4, hot_mid, c_org3))
        hrun_wrap(g16, x0 + 1, y0 + 1, (c_org3, hot_mid, c_org4, c_red4, c_scorch))
        hrun_wrap(g16, x0 + 0, y0 + 2, (c_crust2, c_crust0, c_crust1, c_scorch, c_red2))


def build_molten_lava_frame(R: dict[str, list[Color]], f: int) -> Image.Image:
    c_crust0 = R["brick"][0]     # #2e1830
    c_crust1 = R["maple"][0]     # #2c1024
    c_crust2 = R["brick"][1]     # #4a2236
    c_basalt = R["asphalt"][1]   # #2a2838
    c_scorch = R["brick"][2]     # #6b2c2b
    c_red2 = R["red"][2]         # #8e2a30
    c_red3 = R["red"][3]         # #b84434
    c_red4 = R["red"][4]         # #d86a44
    c_org2 = R["orange"][2]      # #a85420
    c_org3 = R["orange"][3]      # #d07a2c
    c_org4 = R["orange"][4]      # #e8a448
    c_org5 = R["orange"][5]      # #f6cc7c
    c_yel4 = R["yellow"][4]      # #ecd060
    c_yel5 = R["yellow"][5]      # #f8eca0
    c_core = R["cream"][5]       # #f2e8c4

    flow_x = (f * 2) % 16
    heave_y = (0, 0, 1, 1, 1, 1, 0, 0)[f]

    # 1. Start from a rich, evenly distributed 16x16 molten scarlet-orange river weave
    base = make_seamless_fluid_weave_16(
        c_mid=c_red3,
        c_deep=c_red2,
        c_sub1=c_org2,
        c_sub2=c_org3,
        c_rip1=c_red4,
        c_rip2=c_org4,
        flow_x=flow_x,
        seed_shift=1,
    )

    # 2. Layer 4 staggered, equal-density magma billows + charred crust ridges across all 4 vertical quadrants
    #    (zero orthogonal grid, zero single-tile landmark, seamless wrap across x=0..15 & y=0..15!)
    p_a = 1 if f in (1, 2, 3) else 0
    p_b = 1 if f in (5, 6, 7) else 0
    _stamp_lava_billow_wrap(base, (1 + flow_x) % 16, (0 + heave_y) % 16, 0, p_a, R)
    _stamp_lava_billow_wrap(base, (9 + flow_x) % 16, (4 + heave_y) % 16, 1, p_b, R)
    _stamp_lava_billow_wrap(base, (4 + flow_x) % 16, (8 + heave_y) % 16, 2, p_a, R)
    _stamp_lava_billow_wrap(base, (11 + flow_x) % 16, (12 + heave_y) % 16, 1, p_b, R)
    # Secondary small diagonal embers to connect the diagonal flow seamlessly
    hrun_wrap(base, (8 + flow_x) % 16, (2 + heave_y) % 16, (c_org3, c_org4, c_red4))
    hrun_wrap(base, (2 + flow_x) % 16, (6 + heave_y) % 16, (c_red4, c_org4, c_yel4, c_org3))
    hrun_wrap(base, (12 + flow_x) % 16, (10 + heave_y) % 16, (c_org3, c_yel4, c_org4))
    hrun_wrap(base, (5 + flow_x) % 16, (14 + heave_y) % 16, (c_red4, c_org3, c_org4, c_red3))

    # 3. Build b00 (landmark-free organic lava river) and b01..b15 (churning diagonal crust shards + hot cores)
    subcells: list[Grid] = [clone_grid(base)]

    # Varied diagonal crust & upwelling fissure specs for b01..b15 (matching gold_dungeon_lava center!)
    for b_idx in range(1, 16):
        sub = clone_grid(base)
        drift = ((f + b_idx * 2) % 6) - 2
        phase = (f + b_idx * 3) % 8
        hot = c_core if phase in (2, 3) else (c_yel5 if phase in (1, 4) else c_yel4)

        mode = b_idx % 3
        cx = max(4, min(9, 5 + ((b_idx * 3) % 4) + (drift // 2)))
        cy = 4 + ((b_idx * 5) % 4)

        if mode == 0:
            # Diagonal (\) fractured dark basalt-maroon crust slab riding a blazing gold magma surge
            hrun_inner(sub, cx - 1, cy - 1, (c_org4, hot, c_org5, c_org3))
            hrun_inner(sub, cx, cy, (c_org3, c_crust2, c_crust0, c_basalt, c_scorch))
            hrun_inner(sub, cx + 1, cy + 1, (c_red4, c_scorch, c_crust1, c_crust0, c_red2))
            hrun_inner(sub, cx + 2, cy + 2, (c_red3, c_org4, c_yel4, c_org3))
        elif mode == 1:
            # Diagonal (/) split crust shard + incandescent upwelling magma pocket
            hrun_inner(sub, cx + 1, cy - 1, (c_red4, c_org4, c_yel4, c_org3))
            hrun_inner(sub, cx, cy, (c_org4, hot, c_org5, c_crust1, c_crust0))
            hrun_inner(sub, cx - 1, cy + 1, (c_org3, c_yel4, c_crust0, c_basalt, c_scorch))
            hrun_inner(sub, cx - 1, cy + 2, (c_crust1, c_scorch, c_red3, c_org3))
        else:
            # Churning golden-white molten vortex between two small drifting slag plates
            hrun_inner(sub, cx - 1, cy - 1, (c_crust1, c_crust0, c_scorch, c_org3))
            hrun_inner(sub, cx - 1, cy, (c_org3, c_org4, hot, c_yel5, c_org4))
            hrun_inner(sub, cx, cy + 1, (c_red4, c_yel4, c_org5, c_org4, c_red4))
            hrun_inner(sub, cx + 1, cy + 2, (c_org3, c_scorch, c_crust0, c_crust1))

        # Asynchronous bubbling magma spark in a second quadrant of the subcell
        bx = 4 if cx >= 7 else 10
        by = 10 if cy <= 6 else 5
        if phase == 3:
            put_safe_inner(sub, bx, by, c_yel5)
            put_safe_inner(sub, bx + 1, by, c_org4)
        elif phase == 4:
            put_safe_inner(sub, bx, by, c_core)
            put_safe_inner(sub, bx - 1, by, c_yel5)
            put_safe_inner(sub, bx + 1, by, c_org5)
            put_safe_inner(sub, bx, by + 1, c_org4)
        elif phase == 5:
            hrun_inner(sub, bx - 1, by, (c_org4, c_red4, c_org4))

        subcells.append(sub)

    return assemble_master_64(subcells)


# ---------------------------------------------------------------------------
# 2. beodeul_liquid_crimson_eclipse (8 frames @ 8 fps, style="ashlar")
# ---------------------------------------------------------------------------
# Sleek deep-crimson/abyssal-wine mirror weave across y=0..15.
# ZERO orange Cheerios/O-rings anywhere; b00 is 100% landmark-free; sparse sleek
# scarlet & golden-eclipse horizontal specular glints strictly in b01..b15.
def build_crimson_eclipse_frame(R: dict[str, list[Color]], f: int) -> Image.Image:
    abyss0 = R["ink"][0]       # #1a1226
    abyss1 = R["ink"][1]       # #2b203f
    wine0 = R["maple"][0]      # #2c1024
    wine1 = R["maple"][1]      # #4c1428
    wine2 = R["maple"][2]      # #701c2c
    ruby3 = R["maple"][3]      # #942c30
    ruby4 = R["maple"][4]      # #b44c3c
    crimson3 = R["red"][3]     # #b84434
    crimson4 = R["red"][4]     # #d86a44
    gold4 = R["yellow"][4]     # #ecd060

    flow_x = (f * 2) % 16
    base = make_seamless_fluid_weave_16(
        c_mid=wine0,
        c_deep=abyss0,
        c_sub1=abyss1,
        c_sub2=wine1,
        c_rip1=wine2,
        c_rip2=ruby3,
        flow_x=flow_x,
        seed_shift=2,
    )

    subcells: list[Grid] = [clone_grid(base)]

    glint_coords = (
        (0, 0),    # unused b00
        (4, 5),    # b01
        (7, 10),   # b02
        (3, 8),    # b03
        (6, 4),    # b04
        (5, 11),   # b05
        (8, 6),    # b06
        (3, 9),    # b07
        (5, 5),    # b08 (5x4 pool interior)
        (7, 10),   # b09
        (4, 9),    # b10 (5x4 pool interior)
        (7, 4),    # b11 (5x4 pool interior)
        (4, 10),   # b12 (5x4 pool interior)
        (6, 6),    # b13
        (6, 5),    # b14 (5x4 pool interior)
        (5, 11),   # b15 (5x4 pool interior)
    )

    for b_idx in range(1, 16):
        sub = clone_grid(base)
        add_interior_weave_variation(sub, b_idx, flow_x, abyss0, wine1, wine2, ruby3)

        gx, gy = glint_coords[b_idx]
        phase = (f + b_idx * 3) % 8
        dx = (0, 0, 1, 1, 2, 1, 1, 0)[phase]

        # Sleek 1px-tall scarlet-ruby horizontal specular wave glint (zero O-ring Cheerios!)
        if phase in (2, 3):
            # Subtle golden-crimson eclipse corona pinpoint on a sleek horizontal wave crest
            hrun_inner(sub, gx + dx, gy, (ruby3, crimson3, crimson4, gold4, crimson3))
            hrun_inner(sub, gx + dx + 1, gy + 1, (abyss0, abyss0, abyss0))
        elif phase in (1, 4, 5):
            hrun_inner(sub, gx + dx, gy, (wine2, ruby3, crimson4, ruby4, wine2))
            hrun_inner(sub, gx + dx + 1, gy + 1, (abyss0, abyss0, abyss0))
        else:
            hrun_inner(sub, gx + dx, gy, (wine2, ruby3, crimson3, wine2))
            hrun_inner(sub, gx + dx + 1, gy + 1, (abyss0, abyss0))

        subcells.append(sub)

    return assemble_master_64(subcells)


# ---------------------------------------------------------------------------
# 3. beodeul_liquid_moonlit_mirror (8 frames @ 8 fps, style="ashlar")
# ---------------------------------------------------------------------------
# Seamless midnight-indigo mirror lake across all y=0..15.
# b00 is 100% free of '+' stars and white glint bars; sparse delicate horizontal
# silver-moonlight glints live strictly in b01..b15.
def build_moonlit_mirror_frame(R: dict[str, list[Color]], f: int) -> Image.Image:
    n0 = R["navy"][0]         # #0e1030
    n1 = R["navy"][1]         # #181c4c
    n2 = R["navy"][2]         # #262e6c
    t0 = R["tile"][0]         # #1e2440
    t1 = R["tile"][1]         # #2c3858
    t2 = R["tile"][2]         # #3e5070
    t3 = R["tile"][3]         # #546a88
    t4 = R["tile"][4]         # #7088a0
    t5 = R["tile"][5]         # #92a8b8
    cw4 = R["coolwhite"][4]   # #dde2e8
    cw5 = R["coolwhite"][5]   # #eef2f2

    flow_x = (f * 2) % 16
    base = make_seamless_fluid_weave_16(
        c_mid=n1,
        c_deep=n0,
        c_sub1=t0,
        c_sub2=t1,
        c_rip1=n2,
        c_rip2=t2,
        flow_x=flow_x,
        seed_shift=5,
    )

    subcells: list[Grid] = [clone_grid(base)]

    glint_coords = (
        (0, 0),
        (4, 5),    # b01
        (7, 10),   # b02
        (3, 7),    # b03
        (6, 4),    # b04
        (5, 11),   # b05
        (8, 6),    # b06
        (4, 9),    # b07
        (6, 5),    # b08
        (4, 10),   # b09
        (4, 8),    # b10
        (7, 4),    # b11
        (5, 10),   # b12
        (6, 6),    # b13
        (3, 5),    # b14
        (7, 9),    # b15
    )

    for b_idx in range(1, 16):
        sub = clone_grid(base)
        add_interior_weave_variation(sub, b_idx, flow_x, n0, t1, n2, t2)

        gx, gy = glint_coords[b_idx]
        phase = (f + b_idx * 3) % 8
        dx = (0, 0, 1, 1, 2, 1, 1, 0)[phase]

        # Delicate sparse 1px-tall silver-moonlight horizontal glint in m == 255 only
        if phase in (2, 3):
            hrun_inner(sub, gx + dx, gy, (t3, t5, cw5, cw4, t4))
            hrun_inner(sub, gx + dx + 1, gy + 1, (n0, n0, n0))
        elif phase in (1, 4):
            hrun_inner(sub, gx + dx, gy, (t3, t4, cw4, t5))
            hrun_inner(sub, gx + dx + 1, gy + 1, (n0, n0))
        elif phase in (0, 5):
            hrun_inner(sub, gx + dx, gy, (t2, t4, t5, t3))
            hrun_inner(sub, gx + dx + 1, gy + 1, (n0, n0))
        else:
            hrun_inner(sub, gx + dx, gy, (t2, t3, t4))

        # Subtle secondary pinpoint star reflection on selected interior tiles
        if b_idx in (2, 5, 10, 13, 15):
            sx = 10 if gx <= 5 else 4
            sy = 10 if gy <= 6 else 4
            s_phase = (f + b_idx * 5) % 8
            if s_phase in (3, 4):
                put_safe_inner(sub, sx, sy, cw4)
                put_safe_inner(sub, sx - 1, sy, t4)
                put_safe_inner(sub, sx + 1, sy, t4)
            elif s_phase in (2, 5):
                put_safe_inner(sub, sx, sy, t5)
                put_safe_inner(sub, sx + 1, sy, t3)

        subcells.append(sub)

    return assemble_master_64(subcells)


# ---------------------------------------------------------------------------
# 4. beodeul_water_starlight_mana (12 frames @ 8 fps, style="ashlar")
# ---------------------------------------------------------------------------
# Smooth deep-cerulean/arcane-teal mana weave across all y=0..15.
# b00 is 100% free of '+' star crosses across all 12 frames; asynchronous twinkling
# gold & cyan starlight motes live strictly inside b01..b15.
FLOW_12: tuple[int, ...] = (0, 1, 3, 4, 5, 7, 8, 9, 11, 12, 13, 15)


def _stamp_mana_mote(
    sub: Grid,
    mx: int,
    my: int,
    phase12: int,
    is_gold: bool,
    R: dict[str, list[Color]],
) -> None:
    g3 = R["glass"][3]
    g4 = R["glass"][4]
    g5 = R["glass"][5]
    y4 = R["yellow"][4]
    y5 = R["yellow"][5]
    w5 = R["white"][5]

    hi = y5 if is_gold else g5
    mid = y4 if is_gold else g4

    if phase12 in (0, 1, 11):
        put_safe_inner(sub, mx, my, g3)
    elif phase12 in (2, 9, 10):
        put_safe_inner(sub, mx, my, g4)
        put_safe_inner(sub, mx + 1, my, g3)
    elif phase12 in (3, 8):
        hrun_inner(sub, mx - 1, my, (mid, hi, mid))
    elif phase12 in (4, 7):
        put_safe_inner(sub, mx, my, w5 if phase12 == 4 else hi)
        put_safe_inner(sub, mx - 1, my, hi)
        put_safe_inner(sub, mx + 1, my, mid)
    else:
        # phase12 in (5, 6): delicate 5-px twinkling starlight mote (strictly inside m == 255!)
        put_safe_inner(sub, mx, my, w5)
        put_safe_inner(sub, mx - 1, my, hi)
        put_safe_inner(sub, mx + 1, my, hi)
        put_safe_inner(sub, mx, my - 1, mid)
        put_safe_inner(sub, mx, my + 1, mid)


def build_starlight_mana_frame(R: dict[str, list[Color]], f: int) -> Image.Image:
    n1 = R["navy"][1]    # #181c4c
    n2 = R["navy"][2]    # #262e6c
    n3 = R["navy"][3]    # #3a468c
    g2 = R["glass"][2]   # #224868
    g3 = R["glass"][3]   # #346a86
    g4 = R["glass"][4]   # #5490a8
    g5 = R["glass"][5]   # #86b8c8

    flow_x = FLOW_12[f]
    base = make_seamless_fluid_weave_16(
        c_mid=n2,
        c_deep=n1,
        c_sub1=g2,
        c_sub2=n3,
        c_rip1=g3,
        c_rip2=g4,
        flow_x=flow_x,
        seed_shift=7,
    )

    subcells: list[Grid] = [clone_grid(base)]

    mote_coords = (
        ((0, 0), (0, 0)),
        ((5, 5), (10, 10)),   # b01
        ((7, 9), (4, 4)),     # b02
        ((4, 6), (10, 11)),   # b03
        ((6, 5), (10, 9)),    # b04
        ((5, 10), (9, 4)),    # b05
        ((8, 6), (4, 10)),    # b06
        ((4, 9), (10, 5)),    # b07
        ((6, 5), (10, 10)),   # b08
        ((4, 10), (9, 5)),    # b09
        ((5, 6), (10, 10)),   # b10
        ((8, 4), (4, 9)),     # b11
        ((5, 10), (10, 6)),   # b12
        ((4, 5), (9, 11)),    # b13
        ((6, 9), (10, 5)),    # b14
        ((5, 5), (9, 10)),    # b15
    )

    for b_idx in range(1, 16):
        sub = clone_grid(base)
        add_interior_weave_variation(sub, b_idx, flow_x, n1, n3, g3, g4)

        # Subtle luminous cyan ripple glint
        rx = 3 + ((b_idx * 3 + flow_x) % 6)
        ry = 7 if (b_idx % 2 == 0) else 8
        hrun_inner(sub, rx, ry, (g3, g4, g5, g3))

        (m1x, m1y), (m2x, m2y) = mote_coords[b_idx]
        p1 = (f + b_idx * 5) % 12
        p2 = (p1 + 6) % 12
        _stamp_mana_mote(sub, m1x, m1y, p1, (b_idx % 2 == 1), R)
        _stamp_mana_mote(sub, m2x, m2y, p2, (b_idx % 2 == 0), R)

        subcells.append(sub)

    return assemble_master_64(subcells)


# ---------------------------------------------------------------------------
# 5. beodeul_liquid_dungeon_canal (8 frames @ 8 fps, style="ashlar")
# ---------------------------------------------------------------------------
# Modeled directly on gold_canal_water.png & gold_dungeon_water.png:
# cohesive dark slate-teal canal weave evenly across y=0..15; zero b00 cyan specks,
# zero oversized 3x2 sky-blue rectangles; delicate 2-3px turquoise wave glints in b01..b15.
def build_dungeon_canal_frame(R: dict[str, list[Color]], f: int) -> Image.Image:
    g0 = R["glass"][0]   # #0e1630
    g1 = R["glass"][1]   # #162a4a
    g2 = R["glass"][2]   # #224868
    g3 = R["glass"][3]   # #346a86
    g4 = R["glass"][4]   # #5490a8
    g5 = R["glass"][5]   # #86b8c8
    t1 = R["tile"][1]    # #2c3858
    t2 = R["tile"][2]    # #3e5070
    t3 = R["tile"][3]    # #546a88

    flow_x = (f * 2) % 16
    base = make_seamless_fluid_weave_16(
        c_mid=g1,
        c_deep=g0,
        c_sub1=t1,
        c_sub2=g2,
        c_rip1=t2,
        c_rip2=g3,
        flow_x=flow_x,
        seed_shift=3,
    )

    subcells: list[Grid] = [clone_grid(base)]

    glint_coords = (
        (0, 0),
        (4, 5),    # b01
        (8, 10),   # b02
        (3, 8),    # b03
        (6, 4),    # b04
        (5, 11),   # b05
        (8, 6),    # b06
        (4, 9),    # b07
        (6, 5),    # b08
        (4, 10),   # b09
        (4, 9),    # b10
        (7, 5),    # b11
        (5, 10),   # b12
        (6, 6),    # b13
        (3, 6),    # b14
        (7, 9),    # b15
    )

    for b_idx in range(1, 16):
        sub = clone_grid(base)
        add_interior_weave_variation(sub, b_idx, flow_x, g0, g2, t2, g3)

        gx, gy = glint_coords[b_idx]
        phase = (f + b_idx * 3) % 8
        dx = (0, 0, 1, 1, 2, 1, 1, 0)[phase]

        # Crisp 1px-tall x 2-3px turquoise canal glint (never blocky 3x2 rectangles!)
        if phase in (2, 3):
            hrun_inner(sub, gx + dx, gy, (g3, g4, g5, g3))
            hrun_inner(sub, gx + dx + 1, gy + 1, (g0, g0))
        elif phase in (1, 4, 5):
            hrun_inner(sub, gx + dx, gy, (t3, g4, g4))
            hrun_inner(sub, gx + dx, gy + 1, (g0, g0))
        else:
            hrun_inner(sub, gx + dx, gy, (g2, g3, g4))
            hrun_inner(sub, gx + dx, gy + 1, (g0, g0))

        subcells.append(sub)

    return assemble_master_64(subcells)


# ---------------------------------------------------------------------------
# 6. beodeul_liquid_acid_slime (8 frames @ 8 fps, style="ashlar")
# ---------------------------------------------------------------------------
# Viscous deep-emerald/viridian slime weave across all y=0..15.
# b00 is 100% bubble-free across all frames; asynchronous rising/popping acid
# bubbles live strictly inside b01..b15.
def _stamp_acid_bubble(sub: Grid, bx: int, by: int, age: int, R: dict[str, list[Color]]) -> None:
    f0 = R["foliage"][0]   # #0e2024
    l1 = R["lawn"][1]      # #2f6a36
    l2 = R["lawn"][2]      # #3d7b39
    l3 = R["lawn"][3]      # #4b8c3c
    f5 = R["foliage"][5]   # #73b83e
    f6 = R["foliage"][6]   # #a4d468

    if age == 0:
        put_safe_inner(sub, bx, by + 1, l2)
    elif age == 1:
        put_safe_inner(sub, bx, by + 1, l3)
        put_safe_inner(sub, bx + 1, by + 1, l2)
    elif age == 2:
        put_safe_inner(sub, bx, by, f5)
        put_safe_inner(sub, bx + 1, by, l3)
        put_safe_inner(sub, bx, by + 1, l2)
        put_safe_inner(sub, bx + 1, by + 1, f0)
    elif age in (3, 4):
        # Crisp 3x3 round bubble dome with top-left lime highlight (strictly in m == 255!)
        hi = f6 if age == 4 else f5
        put_safe_inner(sub, bx - 1, by - 1, hi)
        put_safe_inner(sub, bx, by - 1, f5)
        put_safe_inner(sub, bx + 1, by - 1, l3)
        put_safe_inner(sub, bx - 1, by, f5 if age == 4 else l3)
        put_safe_inner(sub, bx, by, l2)
        put_safe_inner(sub, bx + 1, by, l1)
        put_safe_inner(sub, bx - 1, by + 1, l1)
        put_safe_inner(sub, bx, by + 1, f0)
        put_safe_inner(sub, bx + 1, by + 1, f0)
    elif age == 5:
        # Compact foreshortened 5x3 broken pop ring
        put_safe_inner(sub, bx - 1, by - 1, f5)
        put_safe_inner(sub, bx + 1, by - 1, f5)
        put_safe_inner(sub, bx - 2, by, f6)
        put_safe_inner(sub, bx - 1, by, f0)
        put_safe_inner(sub, bx, by, f0)
        put_safe_inner(sub, bx + 1, by, f0)
        put_safe_inner(sub, bx + 2, by, f5)
        put_safe_inner(sub, bx - 1, by + 1, l3)
        put_safe_inner(sub, bx, by + 1, l2)
        put_safe_inner(sub, bx + 1, by + 1, l3)
    elif age == 6:
        put_safe_inner(sub, bx - 2, by, l3)
        put_safe_inner(sub, bx + 2, by, l2)
        put_safe_inner(sub, bx, by - 1, l2)
    else:
        hrun_inner(sub, bx - 1, by, (l2, l3, l2))


def build_acid_slime_frame(R: dict[str, list[Color]], f: int) -> Image.Image:
    f0 = R["foliage"][0]   # #0e2024
    f2 = R["foliage"][2]   # #204c2c
    f5 = R["foliage"][5]   # #73b83e
    l0 = R["lawn"][0]      # #163428
    l1 = R["lawn"][1]      # #2f6a36
    l2 = R["lawn"][2]      # #3d7b39
    l3 = R["lawn"][3]      # #4b8c3c

    flow_x = (f * 2) % 16
    base = make_seamless_fluid_weave_16(
        c_mid=l0,
        c_deep=f0,
        c_sub1=f2,
        c_sub2=l1,
        c_rip1=l2,
        c_rip2=l3,
        flow_x=flow_x,
        seed_shift=4,
    )

    subcells: list[Grid] = [clone_grid(base)]

    bubble_coords = (
        (0, 0),
        (5, 6),    # b01
        (9, 9),    # b02
        (6, 5),    # b03
        (8, 10),   # b04
        (5, 8),    # b05
        (9, 5),    # b06
        (6, 10),   # b07
        (7, 6),    # b08
        (5, 9),    # b09
        (5, 6),    # b10
        (9, 8),    # b11
        (6, 10),   # b12
        (8, 5),    # b13
        (5, 8),    # b14
        (9, 6),    # b15
    )

    for b_idx in range(1, 16):
        sub = clone_grid(base)
        add_interior_weave_variation(sub, b_idx, flow_x, f0, l1, l2, l3)

        bx, by = bubble_coords[b_idx]
        # Subtle secondary chartreuse streak away from the bubble
        sx = 9 if bx <= 6 else 3
        sy = 10 if by <= 6 else 4
        hrun_inner(sub, sx, sy, (l2, l3, f5 if ((f + b_idx) % 4 == 0) else l3, l2))

        age = (f + b_idx * 3) % 8
        _stamp_acid_bubble(sub, bx, by, age, R)

        subcells.append(sub)

    return assemble_master_64(subcells)


# ---------------------------------------------------------------------------
# 7. beodeul_liquid_poison_mire (8 frames @ 8 fps, style="natural")
# ---------------------------------------------------------------------------
# Murky deep-plum/nightshade & dark-olive miasma weave across all y=0..15.
# b00 is 100% dome-free across all frames; asynchronous swamp gas bubbles
# live strictly inside b01..b15; natural scalloped earthy-mud bog bank.
def _stamp_mire_bubble(sub: Grid, bx: int, by: int, age: int, R: dict[str, list[Color]]) -> None:
    i0 = R["ink"][0]       # #1a1226
    i1 = R["ink"][1]       # #2b203f
    i2 = R["ink"][2]       # #3d2f52
    m0 = R["moss"][0]      # #232a1c
    m1 = R["moss"][1]      # #3a4526
    m2 = R["moss"][2]      # #566432
    m3 = R["moss"][3]      # #768644
    m4 = R["moss"][4]      # #98a85e

    if age in (0, 7):
        hrun_inner(sub, bx - 1, by, (i2, m1, i2))
    elif age == 1:
        put_safe_inner(sub, bx, by, m2)
        put_safe_inner(sub, bx + 1, by, i2)
        put_safe_inner(sub, bx, by + 1, i0)
    elif age == 2:
        put_safe_inner(sub, bx, by, m3)
        put_safe_inner(sub, bx + 1, by, m2)
        put_safe_inner(sub, bx, by + 1, m1)
        put_safe_inner(sub, bx + 1, by + 1, i0)
    elif age in (3, 4):
        # Heavy 3x3 swamp gas dome (strictly inside m == 255!)
        hi = m4 if age == 4 else m3
        put_safe_inner(sub, bx - 1, by - 1, hi)
        put_safe_inner(sub, bx, by - 1, m3)
        put_safe_inner(sub, bx + 1, by - 1, m2)
        put_safe_inner(sub, bx - 1, by, m3 if age == 4 else m2)
        put_safe_inner(sub, bx, by, m1)
        put_safe_inner(sub, bx + 1, by, i2)
        put_safe_inner(sub, bx - 1, by + 1, m0)
        put_safe_inner(sub, bx, by + 1, i0)
        put_safe_inner(sub, bx + 1, by + 1, i1)
    elif age == 5:
        # Broken 5x3 toxic-olive & violet gas pop ring
        put_safe_inner(sub, bx - 1, by - 1, m3)
        put_safe_inner(sub, bx + 1, by - 1, m2)
        put_safe_inner(sub, bx - 2, by, m3)
        put_safe_inner(sub, bx - 1, by, i0)
        put_safe_inner(sub, bx, by, i0)
        put_safe_inner(sub, bx + 1, by, i1)
        put_safe_inner(sub, bx + 2, by, i2)
        put_safe_inner(sub, bx - 1, by + 1, i2)
        put_safe_inner(sub, bx, by + 1, m2)
        put_safe_inner(sub, bx + 1, by + 1, i2)
    else:
        put_safe_inner(sub, bx - 2, by, m2)
        put_safe_inner(sub, bx + 2, by, i2)
        put_safe_inner(sub, bx, by - 1, m1)


def build_poison_mire_frame(R: dict[str, list[Color]], f: int) -> Image.Image:
    i0 = R["ink"][0]       # #1a1226
    i1 = R["ink"][1]       # #2b203f
    i2 = R["ink"][2]       # #3d2f52
    tm0 = R["tarmac"][0]   # #2a2838
    m0 = R["moss"][0]      # #232a1c
    m1 = R["moss"][1]      # #3a4526
    m2 = R["moss"][2]      # #566432
    m3 = R["moss"][3]      # #768644

    flow_x = (f * 2) % 16
    base = make_seamless_fluid_weave_16(
        c_mid=i1,
        c_deep=i0,
        c_sub1=tm0,
        c_sub2=m0,
        c_rip1=i2,
        c_rip2=m1,
        flow_x=flow_x,
        seed_shift=6,
    )

    subcells: list[Grid] = [clone_grid(base)]

    mire_coords = (
        (0, 0),
        (5, 6),    # b01
        (9, 9),    # b02
        (6, 5),    # b03
        (8, 10),   # b04
        (5, 8),    # b05
        (9, 5),    # b06
        (6, 10),   # b07
        (7, 6),    # b08
        (5, 9),    # b09
        (5, 6),    # b10
        (9, 8),    # b11
        (6, 10),   # b12
        (8, 5),    # b13
        (5, 8),    # b14
        (9, 6),    # b15
    )

    for b_idx in range(1, 16):
        sub = clone_grid(base)
        add_interior_weave_variation(sub, b_idx, flow_x, i0, m0, i2, m1)

        bx, by = mire_coords[b_idx]
        sx = 9 if bx <= 6 else 3
        sy = 10 if by <= 6 else 4
        hrun_inner(sub, sx, sy, (i2, m2, m3 if ((f + b_idx) % 5 == 0) else m1))

        age = (f + b_idx * 3) % 8
        _stamp_mire_bubble(sub, bx, by, age, R)

        subcells.append(sub)

    return assemble_master_64(subcells)


def main() -> None:
    R = load_ramps()
    grass_16 = Image.open(ANCHORS_DIR / "bg_grass_16.png").convert("RGBA")
    stone_16 = Image.open(ANCHORS_DIR / "bg_stone_16.png").convert("RGBA")

    masters_dir = OUT_DIR / "masters"
    cells_root = OUT_DIR / "cells"
    qa_dir = OUT_DIR / "qa"
    masters_dir.mkdir(parents=True, exist_ok=True)
    cells_root.mkdir(parents=True, exist_ok=True)
    qa_dir.mkdir(parents=True, exist_ok=True)

    targets: list[
        tuple[
            str,
            str,
            int,
            int,
            int,
            str,
            Callable[[dict[str, list[Color]], int], Image.Image],
            BasinRimSpec,
        ]
    ] = [
        (
            "beodeul_liquid_molten_lava",
            "Molten Volcanic Lava",
            8,
            8,
            101,
            "natural",
            build_molten_lava_frame,
            BasinRimSpec(
                lip_light=R["stone"][2],
                lip_mid=R["darkwood"][4],
                lip_dark=R["soil"][0],
                face_top=R["darkwood"][4],
                face_mid=R["soil"][1],
                face_dark=R["soil"][0],
                waterline=R["brick"][2],
                foam=R["orange"][4],
                joint_period=8,
            ),
        ),
        (
            "beodeul_liquid_crimson_eclipse",
            "Crimson Eclipse Ritual Abyss",
            8,
            8,
            202,
            "ashlar",
            build_crimson_eclipse_frame,
            BasinRimSpec(
                lip_light=R["pavement"][2],
                lip_mid=R["asphalt"][2],
                lip_dark=R["asphalt"][0],
                face_top=R["ink"][2],
                face_mid=R["ink"][1],
                face_dark=R["asphalt"][0],
                waterline=R["maple"][1],
                foam=R["maple"][3],
                joint_period=8,
            ),
        ),
        (
            "beodeul_liquid_moonlit_mirror",
            "Moonlit Sanctuary Mirror",
            8,
            8,
            303,
            "ashlar",
            build_moonlit_mirror_frame,
            BasinRimSpec(
                lip_light=R["pavement"][5],
                lip_mid=R["pavement"][4],
                lip_dark=R["pavement"][2],
                face_top=R["pavement"][3],
                face_mid=R["pavement"][2],
                face_dark=R["pavement"][1],
                waterline=R["tile"][1],
                foam=R["tile"][4],
                joint_period=8,
            ),
        ),
        (
            "beodeul_water_starlight_mana",
            "Starlight Arcane Mana Spring",
            12,
            8,
            404,
            "ashlar",
            build_starlight_mana_frame,
            BasinRimSpec(
                lip_light=R["coolwhite"][4],
                lip_mid=R["coolwhite"][3],
                lip_dark=R["coolwhite"][1],
                face_top=R["concrete"][4],
                face_mid=R["concrete"][3],
                face_dark=R["concrete"][2],
                waterline=R["glass"][2],
                foam=R["glass"][5],
                joint_period=8,
            ),
        ),
        (
            "beodeul_liquid_dungeon_canal",
            "Cut-Stone Dungeon Canal",
            8,
            8,
            505,
            "ashlar",
            build_dungeon_canal_frame,
            BasinRimSpec(
                lip_light=R["steel"][5],
                lip_mid=R["steel"][4],
                lip_dark=R["steel"][2],
                face_top=R["steel"][3],
                face_mid=R["pavement"][2],
                face_dark=R["steel"][1],
                waterline=R["glass"][1],
                foam=R["glass"][4],
                joint_period=8,
            ),
        ),
        (
            "beodeul_liquid_acid_slime",
            "Alchemical Toxic Acid Vat",
            8,
            8,
            606,
            "ashlar",
            build_acid_slime_frame,
            BasinRimSpec(
                lip_light=R["tarmac"][5],
                lip_mid=R["tarmac"][3],
                lip_dark=R["asphalt"][1],
                face_top=R["tarmac"][3],
                face_mid=R["asphalt"][2],
                face_dark=R["asphalt"][0],
                waterline=R["foliage"][2],
                foam=R["lawn"][4],
                joint_period=8,
            ),
        ),
        (
            "beodeul_liquid_poison_mire",
            "Stagnant Poison Bog Mire",
            8,
            8,
            707,
            "natural",
            build_poison_mire_frame,
            BasinRimSpec(
                lip_light=R["earth"][1],
                lip_mid=R["earth"][0],
                lip_dark=R["soil"][0],
                face_top=R["earth"][0],
                face_mid=R["soil"][1],
                face_dark=R["soil"][0],
                waterline=R["moss"][0],
                foam=R["moss"][2],
                joint_period=6,
            ),
        ),
    ]

    manifest_entries: list[dict[str, object]] = []
    total_masters = 0

    for tid, title, n_frames, fps, seed, rim_style, builder, rim in targets:
        frames_cells: list[tuple[dict[int, Image.Image], list[Image.Image]]] = []
        for f in range(n_frames):
            master_im = builder(R, f)
            master_path = masters_dir / f"{tid}-f{f}.png"
            master_im.save(master_path)
            total_masters += 1

            cells_47, bodies_16 = synthesize_basin_47(
                master_im,
                rim=rim,
                frame_idx=f,
                seed=seed,
                foam_Animated=True,
                style=rim_style,
            )
            frames_cells.append((cells_47, bodies_16))

            f_dir = cells_root / tid / f"f{f}"
            f_dir.mkdir(parents=True, exist_ok=True)
            for m in CANON_47:
                cells_47[m].save(f_dir / f"m{m:03d}.png")
            for b_i, b_im in enumerate(bodies_16):
                b_im.save(f_dir / f"b{b_i:02d}.png")

        qa_card = render_dual_context_qa_card(
            tid,
            title,
            frames_cells,
            grass_16,
            stone_16,
            scale=3,
        )
        qa_rel = f"qa/{tid}.png"
        qa_abs = OUT_DIR / qa_rel
        qa_card.save(qa_abs)
        qa_sha = pixel_sha256(qa_abs)
        master_rels = [f"masters/{tid}-f{f}.png" for f in range(n_frames)]
        manifest_entries.append(
            {
                "id": tid,
                "frames": n_frames,
                "fps": fps,
                "style": rim_style,
                "qaCard": qa_rel,
                "qaCardSha256": qa_sha,
                "masters": master_rels,
                "masterSha256s": {rel: pixel_sha256(OUT_DIR / rel) for rel in master_rels},
                "cellsSha256": compute_terrain_cells_digest(OUT_DIR / "cells", tid, n_frames),
            }
        )
        print(f"[OK] {tid} ({n_frames}f @ {fps}fps, {rim_style}) -> sha={qa_sha[:12]} {qa_rel}")

    manifest_path = OUT_DIR / "manifest.json"
    manifest_path.write_text(
        json.dumps({"terrains": manifest_entries}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Done: {len(manifest_entries)} liquids, {total_masters} master frames -> {OUT_DIR}")


if __name__ == "__main__":
    main()
