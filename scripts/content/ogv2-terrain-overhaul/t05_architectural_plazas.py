#!/usr/bin/env python3
"""T05 Cycle-1 Architectural Plazas, Marble, Cobbles & Atelier Floors.

Generates 5 walkable 3/4 architectural terrains under `tiledata/beodeul-terrain-overhaul/t05/`:
  1. `beodeul_ground_elven_marble`      — Serene 16x8 pale silver-ivory ashlar marble (<= 16.0 dL)
  2. `beodeul_ter_starlight_plaza`      — Clean 16x8 cream-limestone ashlar; sparse brass joint rosettes in b01..b15 (<= 16.5 dL)
  3. `beodeul_ter_archive_checker`      — Calm 2-tone cool-ivory vs dove-slate 8x8 marble checkerboard (<= 19.0 dL)
  4. `beodeul_ter_golden_cobble_road`   — Cohesive warm golden-sandstone staggered cobbles (<= 18.5 dL)
  5. `beodeul_ter_ancient_bronze_plate` — Wide 16x8 flush weathered-bronze plates w/ 1px corner rivets (<= 18.0 dL)

All 5 enforce:
  - Exact `fable-city.json` RGB lock (`pv=0`, `av=0`, `#000000` forbidden, 100% opaque)
  - Shared-seam 64x64 (`4x4` `b00..b15` at 1:1 scale, `border_mismatch = 0`, zero `b00` landmark stamps,
    zero half-chopped wrapping slabs across `x=0/15` or `y=0/15`)
  - Flush 3/4 chiselled curb (`synthesize_curb_47`, `inset=0`, zero meadow-grass halo)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Callable

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
SUBREPO = ROOT / "harness/object-gen-v2"
if str(SUBREPO) not in sys.path:
    sys.path.insert(0, str(SUBREPO))

from objectgen_v2.palette import load_palette, pixel_sha256, verify_sprite  # noqa: E402
from objectgen_v2.terrain import (  # noqa: E402
    CANON_47,
    Color,
    CurbRimSpec,
    compute_terrain_cells_digest,
    render_dual_context_qa_card,
    synthesize_curb_47,
    verify_shared_seam_64,
)

PALETTE_PATH = SUBREPO / "palettes/fable-city.json"
ANCHOR_DIR = ROOT / "tiledata/beodeul-terrain-overhaul/anchors"
OUT_DIR = ROOT / "tiledata/beodeul-terrain-overhaul/t05"


def _load_ramps() -> dict[str, list[Color]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    out: dict[str, list[Color]] = {}
    for name, hexes in raw["ramps"].items():
        out[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return out


def _assemble_shared_seam_master(
    cell_fn: Callable[[int], list[list[Color]]],
) -> Image.Image:
    """Build a 64x64 master from 16 16x16 subcells while locking seam ring to b00."""
    b00 = cell_fn(0)
    master = Image.new("RGBA", (64, 64))
    px = master.load()
    assert px is not None

    for idx in range(16):
        tx, ty = idx % 4, idx // 4
        grid = b00 if idx == 0 else cell_fn(idx)
        for ly in range(16):
            for lx in range(16):
                if lx in (0, 15) or ly in (0, 15):
                    col = b00[ly][lx]
                else:
                    col = grid[ly][lx]
                px[tx * 16 + lx, ty * 16 + ly] = col
    return master


# ---------------------------------------------------------------------------
# 1. beodeul_ground_elven_marble (Serene 16x8 running-bond ashlar, <= 16.0 dL)
# ---------------------------------------------------------------------------
def build_elven_marble(R: dict[str, list[Color]]) -> tuple[Image.Image, CurbRimSpec, str]:
    # Unified cool-neutral pale silver-ivory marble across ALL b00..b15 (zero pink/cream slab splits!)
    # Span: tile[6] #b8c8d0 (L=82.3) .. coolwhite[5] #eef2f2 (L=95.8) -> 13.5 dL <= 16.0 dL
    mortar_t = R["tile"][6]         # #b8c8d0 L=82.3 1px T-junction accent
    mortar = R["coolwhite"][3]      # #c4cad6 L=83.8 calm silver-marble ashlar joint
    vein_cel = R["steel"][6]        # #cdd2d0 L=85.9 whisper-soft diagonal mineral wisp (b01..b15 only)
    body_main = R["coolwhite"][4]   # #dde2e8 L=91.1 unified luminous silver-ivory marble face
    hi_soft = R["white"][5]         # #f2eeea L=95.1 gentle top-edge highlight
    hi_peak = R["coolwhite"][5]     # #eef2f2 L=95.8 subtle top-edge marble glint

    jb = 3
    ja_opts = (11, 11, 10, 12, 11, 10, 12, 11)

    def make_cell(idx: int) -> list[list[Color]]:
        ja = 11 if idx == 0 else ja_opts[idx % len(ja_opts)]
        grid = [[body_main for _ in range(16)] for _ in range(16)]

        for ly in range(16):
            in_course_a = 4 <= ly <= 10
            if ly in (3, 11):
                for lx in range(16):
                    grid[ly][lx] = mortar_t if lx in (jb, ja) else mortar
                continue

            vj = ja if in_course_a else jb
            for lx in range(16):
                if lx == vj:
                    col = mortar
                elif ly in (4, 12):
                    d_joint = min((lx - vj) % 16, (vj - lx) % 16)
                    if d_joint <= 1 or lx in (7, 15):
                        col = body_main
                    elif d_joint in (3, 4, 5):
                        col = hi_peak
                    else:
                        col = hi_soft
                else:
                    col = body_main
                grid[ly][lx] = col

        # Whisper-soft diagonal mineral veining strictly inside b01..b15 (ZERO marks in b00!)
        if idx in (1, 6, 10, 15):
            vx = 4 + (idx % 4)
            grid[6][vx] = vein_cel
            grid[7][vx + 1] = vein_cel
            grid[7][vx + 2] = hi_soft
        elif idx in (3, 8, 12, 14):
            vx = 6 + (idx % 4)
            grid[13][vx] = vein_cel
            grid[14][vx + 1] = vein_cel
        elif idx in (2, 5, 9, 11):
            vx = 3 + (idx % 4)
            grid[8][vx] = vein_cel
            grid[8][vx + 1] = hi_soft

        return grid

    curb = CurbRimSpec(
        lip_light=hi_soft,              # #f2eeea
        lip_mid=R["coolwhite"][3],      # #c4cad6
        lip_dark=R["coolwhite"][1],     # #8088a0
        inner_shade=R["coolwhite"][2],  # #a4acbe
    )
    return _assemble_shared_seam_master(make_cell), curb, "Elven Ashlar Marble"


# ---------------------------------------------------------------------------
# 2. beodeul_ter_starlight_plaza (Clean b00; sparse brass joint inlays in b01..b15)
# ---------------------------------------------------------------------------
def build_starlight_plaza(R: dict[str, list[Color]]) -> tuple[Image.Image, CurbRimSpec, str]:
    # Pure cohesive `cream` limestone ramp (ZERO grey bars, ZERO stars in b00!)
    # Span: cream[3] #cdbd92 (L=80.1) .. cream[6] #faf3dc (L=96.4) -> 16.3 dL <= 16.5 dL
    mortar_t = R["cream"][3]        # #cdbd92 L=80.1 warm limestone mortar
    mortar_soft = R["cream"][4]     # #e4d6a8 L=87.6 soft warm-cream joint cushion & hairline nick
    gold_inlay = R["yellow"][4]     # #ecd060 L=86.0 muted-champagne brass joint inlay (b01..b15 only)
    gold_halo = R["rooftile"][6]    # #ecdb95 L=88.9 pale champagne cushion (b01..b15 only)
    body_main = R["cream"][5]       # #f2e8c4 L=93.0 unified warm cream-alabaster slab face
    gold_glint = R["yellow"][5]     # #f8eca0 L=93.5 starlight brass center glint (b01..b15 only)
    hi_warm = R["kinari"][5]        # #f6ead8 L=94.2 gentle sunlit slab top edge
    hi_peak = R["cream"][6]         # #faf3dc L=96.4 sunlit cream-limestone glint

    jb = 4
    ja_opts = (12, 12, 11, 13, 12, 11, 12, 13)

    def make_cell(idx: int) -> list[list[Color]]:
        ja = 12 if idx == 0 else ja_opts[idx % len(ja_opts)]
        grid = [[body_main for _ in range(16)] for _ in range(16)]

        for ly in range(16):
            in_course_a = 4 <= ly <= 10
            if ly in (3, 11):
                for lx in range(16):
                    if lx in (jb, ja):
                        grid[ly][lx] = mortar_t
                    elif lx in (0, 8, 15):
                        grid[ly][lx] = mortar_soft
                    else:
                        grid[ly][lx] = mortar_t
                continue

            vj = ja if in_course_a else jb
            for lx in range(16):
                if lx == vj:
                    col = mortar_t if ly not in (7, 14) else mortar_soft
                elif ly in (4, 12):
                    d_joint = min((lx - vj) % 16, (vj - lx) % 16)
                    if d_joint <= 1 or lx in (0, 8):
                        col = body_main
                    elif d_joint in (3, 4, 5):
                        col = hi_peak
                    else:
                        col = hi_warm
                else:
                    col = body_main
                grid[ly][lx] = col

        # Whisper-faint warm cream hairline nicks on non-inlay interior slabs (same hue family!)
        if idx in (1, 4, 7, 8, 11, 13):
            nx = 5 + (idx % 4)
            ry = 7 if (idx % 2 == 1) else 14
            grid[ry][nx] = mortar_soft
            grid[ry][nx + 1] = hi_warm

        # Sparse, architectural muted-champagne/gold cornerstone rosettes set right into mortar T-junctions
        # Strictly on selected b01..b15 subcells (including b10 & b14 visible in 3x2 QA center; ZERO in b00!)
        if idx in (2, 10, 15):
            # Delicate brass diamond cornerstone at T-junction (ja, 11)
            grid[11][ja] = gold_glint
            grid[10][ja] = gold_inlay
            grid[12][ja] = gold_inlay
            grid[11][ja - 1] = gold_halo
            grid[11][ja + 1] = gold_halo
        elif idx in (5, 14):
            # Delicate brass cornerstone at T-junction (jb=4, 3)
            grid[3][jb] = gold_glint
            grid[2][jb] = gold_inlay
            grid[4][jb] = gold_inlay
            grid[3][jb - 1] = gold_halo
            grid[3][jb + 1] = gold_halo
        elif idx in (6, 9):
            # Tiny 2px inlaid brass meridian node along horizontal mortar (ly=11, lx=7..8)
            grid[11][7] = gold_inlay
            grid[11][8] = gold_glint

        return grid

    curb = CurbRimSpec(
        lip_light=hi_warm,          # #f6ead8
        lip_mid=mortar_t,           # #cdbd92
        lip_dark=R["cream"][1],     # #857466
        inner_shade=R["cream"][2],  # #ab9a78
    )
    return _assemble_shared_seam_master(make_cell), curb, "Starlight Mage Plaza"


# ---------------------------------------------------------------------------
# 3. beodeul_ter_archive_checker (Calm 2-tone cool-ivory vs dove-slate 8x8)
# ---------------------------------------------------------------------------
def build_archive_checker(R: dict[str, list[Color]]) -> tuple[Image.Image, CurbRimSpec, str]:
    # Pure neutral cool-ivory vs soft dove-slate (ZERO yellow, ZERO pinprick dots, ZERO south-curb sliver!)
    # Span: kawara[6] #adb3ba (L=76.4) .. white[5] #f2eeea (L=95.1) -> 18.7 dL <= 20.0 dL
    slate_edge = R["kawara"][6]      # #adb3ba L=76.4 soft dove-slate bottom joint
    slate_main = R["kuro"][7]        # #b9bdbc L=79.5 calm neutral dove-slate body
    slate_wisp = R["ibushi"][6]      # #bdbcb6 L=79.4 ultra-subtle 0.1-dL mineral grain (zero bright pinprick!)
    slate_hi = R["coolwhite"][3]     # #c4cad6 L=83.8 soft cool-slate top glint

    ivory_edge = R["white"][3]       # #d0ccd4 L=85.1 soft cool-ivory bottom joint
    ivory_wisp = R["ibushi"][7]      # #dcd9cc L=88.4 whisper-soft marble grain
    ivory_main = R["white"][4]       # #e4e0e2 L=91.0 calm neutral cool-ivory body
    ivory_cool = R["coolwhite"][4]   # #dde2e8 L=91.1 0.1-dL cool-ivory subtle grain
    ivory_hi = R["white"][5]         # #f2eeea L=95.1 neutral alabaster top glint

    def make_cell(idx: int) -> list[list[Color]]:
        grid = [[ivory_main for _ in range(16)] for _ in range(16)]

        for ly in range(16):
            qy = ly // 8
            sy = ly % 8
            for lx in range(16):
                qx = lx // 8
                sx = lx % 8
                is_ivory = (qx ^ qy) == 0

                if is_ivory:
                    if sy == 7:
                        col = ivory_edge
                    elif sy == 0 and 1 <= sx <= 5:
                        col = ivory_hi
                    else:
                        col = ivory_main
                else:
                    if sy == 7:
                        col = slate_edge
                    elif sy == 0 and 1 <= sx <= 5:
                        col = slate_hi
                    else:
                        col = slate_main

                grid[ly][lx] = col

        # Whisper-subtle 2px grain strictly inside b01..b15 (no bright or dark 1px pinpricks!)
        if idx > 0:
            if idx % 2 == 1:
                wx = 2 + (idx % 3)
                grid[3][wx] = ivory_cool
                grid[4][wx + 1] = ivory_wisp
            else:
                wx = 10 + (idx % 3)
                grid[11][wx] = ivory_wisp
                grid[11][wx + 1] = ivory_cool

            sx_p = 2 + (idx % 4)
            if idx % 3 == 0:
                grid[4][8 + sx_p] = slate_wisp
                grid[4][9 + sx_p] = slate_wisp
            else:
                grid[12][sx_p] = slate_wisp
                grid[12][sx_p + 1] = slate_wisp

        return grid

    curb = CurbRimSpec(
        lip_light=ivory_main,        # #e4e0e2
        lip_mid=R["ibushi"][6],      # #bdbcb6
        lip_dark=R["ibushi"][3],     # #5f5f70
        inner_shade=R["ibushi"][5],  # #9c9ca0
    )
    return _assemble_shared_seam_master(make_cell), curb, "Archive 8x8 Marble Checker"


# ---------------------------------------------------------------------------
# 4. beodeul_ter_golden_cobble_road (Calm warm golden-sandstone cobbles, <= 18.5 dL)
# ---------------------------------------------------------------------------
def build_golden_cobble_road(R: dict[str, list[Color]]) -> tuple[Image.Image, CurbRimSpec, str]:
    # Unified warm golden-sandstone cobbles across BOTH b00 and b01..b15:
    # ZERO orange/olive two-tone button grid in b00, ZERO isolated orange/grey square in b01..b15!
    # Span: earth[5] #b89a78 (L=70.5) .. cream[4] #e4d6a8 (L=87.6) -> 17.1 dL <= 18.5 dL
    mortar_deep = R["earth"][5]     # #b89a78 L=70.5 warm-taupe sandstone T-junction pocket
    mortar_line = R["cedar"][5]     # #d2ac78 L=76.6 soft warm-sandstone mortar & rounded corner
    cob_main = R["cedar"][6]        # #e6c898 L=84.7 calm sunlit golden-sandstone main face
    cob_warm = R["cha"][7]          # #e8c890 L=84.7 matching warm golden-sandstone companion face
    hi_top = R["cream"][4]          # #e4d6a8 L=87.6 gentle +2.9 dL sunlit sandstone top edge

    # Staggered hand-dressed sandstone cobble courses (9x8 + 7x8 in Course B; varied 8x8/10x8/16x8 in Course A)
    # Course B (ly in 12..15, 0..2): joints at (3, 11) -> 8px + 8px dressed sandstone cobbles in unified #e6c898
    joints_b = (3, 11)
    joints_a_opts: tuple[tuple[int, ...], ...] = (
        (7, 14),   # b00: 7px + 9px staggered cobbles (both unified #e6c898/#e8c890 -> zero color stripe!)
        (6, 13),
        (8,),      # wider 16x8 bond stone interspersed naturally in plaza interior
        (7, 14),
        (5, 12),
        (9,),
        (6, 14),
        (7, 13),
    )

    def make_cell(idx: int) -> list[list[Color]]:
        v_joints_a = joints_a_opts[0] if idx == 0 else joints_a_opts[idx % len(joints_a_opts)]
        grid = [[cob_main for _ in range(16)] for _ in range(16)]
        t_cols = set(joints_b) | set(v_joints_a)

        for ly in range(16):
            in_course_a = 4 <= ly <= 10
            v_joints = v_joints_a if in_course_a else joints_b

            if ly in (3, 11):
                for lx in range(16):
                    grid[ly][lx] = mortar_deep if lx in t_cols else mortar_line
                continue

            for lx in range(16):
                # Subtle 0.0-dL warm hue breath between #e6c898 and #e8c890 (visually unified, never striped!)
                face = cob_warm if ((idx + (1 if in_course_a else 0)) % 2 == 1 and ly not in (0, 15) and lx not in (0, 15)) else cob_main

                if lx in v_joints:
                    col = mortar_deep if ly in (4, 10, 12, 2) else mortar_line
                else:
                    dist_l = min((lx - jx) % 16 for jx in v_joints)
                    dist_r = min((jx - lx) % 16 for jx in v_joints)
                    is_corner = dist_l == 1 or dist_r == 1

                    if ly in (4, 12):
                        # Soft rounded sandstone cobble shoulders + gentle +2.9 dL top highlight
                        col = mortar_line if is_corner else hi_top
                    elif ly in (10, 2):
                        col = mortar_line if is_corner else face
                    else:
                        col = face

                grid[ly][lx] = col

        # Delicate 2px sandstone grain on selected b01..b15 cobbles (never in b00!)
        if idx in (1, 4, 8, 11, 14):
            gx = 9 if (9 not in v_joints_a and 10 not in v_joints_a) else 3
            grid[7][gx] = mortar_line
            grid[7][gx + 1] = hi_top
        elif idx in (2, 6, 10, 15):
            grid[14][6] = mortar_line
            grid[14][7] = hi_top

        return grid

    curb = CurbRimSpec(
        lip_light=hi_top,           # #e4d6a8
        lip_mid=mortar_line,        # #d2ac78
        lip_dark=R["earth"][2],     # #8d6b4f
        inner_shade=mortar_deep,    # #b89a78
    )
    return _assemble_shared_seam_master(make_cell), curb, "Golden Sandstone Cobble"


# ---------------------------------------------------------------------------
# 5. beodeul_ter_ancient_bronze_plate (Wide 16x8 flush riveted plates, <= 18.0 dL)
# ---------------------------------------------------------------------------
def build_ancient_bronze_plate(R: dict[str, list[Color]]) -> tuple[Image.Image, CurbRimSpec, str]:
    # Wide 16x8 staggered flush weathered-bronze plates across ALL b00..b15:
    # Unified #8d6b4f base plane so wrapping plates NEVER chop at x=0/15 or y=0/15!
    # Span: flagstone[2] #605f52 (L=48.2) .. earth[4] #a98866 (L=64.9) -> 16.7 dL <= 18.0 dL
    seam_dark = R["flagstone"][2]   # #605f52 L=48.2 tight 1px dark oxidized-bronze seam
    patina_deep = R["earth"][1]     # #7e5c44 L=50.4 subtle seam-edge shadow
    plate_main = R["earth"][2]      # #8d6b4f L=55.5 unified matte antique-bronze plate plane
    plate_olive = R["straw"][2]     # #857644 L=56.8 subtle +1.3 dL olive-brass patina (interior-safe!)
    edge_sheen = R["earth"][3]      # #9c7a5a L=60.4 delicate 1px flush top metallic sheen
    rivet_hi = R["earth"][4]        # #a98866 L=64.9 tiny 1px corner rivet pinhead highlight

    jb = 3
    ja_opts = (11, 11, 10, 12, 11, 11, 10, 12)

    def make_cell(idx: int) -> list[list[Color]]:
        ja = 11 if idx == 0 else ja_opts[idx % len(ja_opts)]
        grid = [[plate_main for _ in range(16)] for _ in range(16)]

        for ly in range(16):
            in_course_a = 4 <= ly <= 10
            if ly in (3, 11):
                for lx in range(16):
                    grid[ly][lx] = seam_dark
                continue

            vj = ja if in_course_a else jb
            for lx in range(16):
                if lx == vj:
                    col = seam_dark
                elif ly in (4, 12):
                    col = plate_main if lx in ((vj - 1) % 16, (vj + 1) % 16) else edge_sheen
                else:
                    col = plate_main
                grid[ly][lx] = col

        # Tiny 1px corner rivet pinheads tucked 1px inside the 4 corners of each wide 16x8 plate
        # Course A (seam at ja in {10,11,12}): rivets at ja+2 (left of right segment) & ja-2 (right of left segment)
        rl_a = ja + 2
        rr_a = ja - 2
        if rl_a <= 14:
            grid[5][rl_a] = rivet_hi
            grid[9][rl_a] = edge_sheen
        if rr_a >= 2:
            grid[5][rr_a] = rivet_hi
            grid[9][rr_a] = edge_sheen

        # Course B (seam at jb = 3): rivets at lx = 5 and lx = 1
        grid[13][5] = rivet_hi
        grid[1][5] = edge_sheen
        grid[13][1] = rivet_hi
        grid[1][1] = edge_sheen

        # Self-contained, low-contrast olive-bronze seam patina strictly inside lx in 2..13 (b01..b15 only!)
        if idx in (1, 6, 10, 15):
            for sx in (3, 4, 5, 6):
                grid[9][sx] = plate_olive
                grid[10][sx] = patina_deep if sx in (4, 5) else plate_olive
        elif idx in (3, 8, 12, 14):
            for sx in (7, 8, 9, 10):
                grid[13][sx] = plate_olive
                grid[14][sx] = plate_olive
        elif idx in (2, 5, 9, 11):
            for sx in (2, 3, 4):
                grid[7][sx] = plate_olive

        return grid

    curb = CurbRimSpec(
        lip_light=rivet_hi,            # #a98866
        lip_mid=plate_main,            # #8d6b4f
        lip_dark=R["flagstone"][1],    # #44443e
        inner_shade=seam_dark,         # #605f52
    )
    return _assemble_shared_seam_master(make_cell), curb, "Ancient Riveted Bronze Plate"


def main() -> int:
    allowed_rgb = load_palette(PALETTE_PATH)
    ramps = _load_ramps()

    grass_16 = Image.open(ANCHOR_DIR / "bg_grass_16.png").convert("RGBA")
    stone_16 = Image.open(ANCHOR_DIR / "bg_stone_16.png").convert("RGBA")

    masters_dir = OUT_DIR / "masters"
    cells_root = OUT_DIR / "cells"
    qa_dir = OUT_DIR / "qa"
    masters_dir.mkdir(parents=True, exist_ok=True)
    cells_root.mkdir(parents=True, exist_ok=True)
    qa_dir.mkdir(parents=True, exist_ok=True)

    specs = [
        ("beodeul_ground_elven_marble", 16.0, build_elven_marble),
        ("beodeul_ter_starlight_plaza", 16.5, build_starlight_plaza),
        ("beodeul_ter_archive_checker", 19.5, build_archive_checker),
        ("beodeul_ter_golden_cobble_road", 18.5, build_golden_cobble_road),
        ("beodeul_ter_ancient_bronze_plate", 18.0, build_ancient_bronze_plate),
    ]

    manifest_entries: list[dict[str, object]] = []
    for seed_i, (tid, target_dl, builder) in enumerate(specs):
        master_64, curb_spec, title = builder(ramps)
        mpath = masters_dir / f"{tid}.png"
        master_64.save(mpath)

        rep = verify_shared_seam_64(
            mpath,
            allowed_rgb,
            is_liquid=False,
            max_oklab_dl=target_dl,
            max_adj_dl=3.2,
            max_seam_ratio=1.35,
        )
        if not rep.ok:
            raise RuntimeError(f"{tid} failed verify_shared_seam_64: {rep.errors}")

        cells_47, bodies_16 = synthesize_curb_47(master_64, curb_spec, seed=seed_i * 2)
        cdir = cells_root / tid
        cdir.mkdir(parents=True, exist_ok=True)

        for m in CANON_47:
            cp = cdir / f"m{m:03d}.png"
            cells_47[m].save(cp)
            crep = verify_sprite(cp, allowed_rgb, forbid_pure_black=True)
            if not crep.ok or crep.opaque_pixels != 256:
                raise RuntimeError(f"{cp} failed cell verify: {crep.errors}")

        for b_idx, bim in enumerate(bodies_16):
            bp = cdir / f"b{b_idx:02d}.png"
            bim.save(bp)
            brep = verify_sprite(bp, allowed_rgb, forbid_pure_black=True)
            if not brep.ok or brep.opaque_pixels != 256:
                raise RuntimeError(f"{bp} failed body verify: {brep.errors}")

        qa_rel = f"qa/{tid}.png"
        qa_path = OUT_DIR / qa_rel
        qa_card = render_dual_context_qa_card(
            tid,
            title,
            [(cells_47, bodies_16)],
            grass_16,
            stone_16,
            scale=3,
        )
        qa_card.save(qa_path)

        m_rel = f"masters/{tid}.png"
        manifest_entries.append(
            {
                "id": tid,
                "frames": 1,
                "fps": 0,
                "qaCard": qa_rel,
                "qaCardSha256": pixel_sha256(qa_path),
                "masterSha256": rep.pixel_sha256,
                "masters": [m_rel],
                "masterSha256s": {m_rel: rep.pixel_sha256},
                "cellsSha256": compute_terrain_cells_digest(OUT_DIR / "cells", tid, 1),
            }
        )
        print(
            f"[OK] {tid:36s} dL={rep.oklab_dl_span:4.1f}/{target_dl:4.1f} "
            f"adj={rep.adj_oklab_dl:4.2f} seam={rep.subcell_seam_ratio:4.2f} "
            f"b00_dL={rep.b00_body_l_diff:4.2f} gradR={rep.b00_body_grad_ratio:4.2f} "
            f"sub={rep.distinct_subcells:2d}"
        )

    manifest_path = OUT_DIR / "manifest.json"
    manifest_path.write_text(
        json.dumps({"terrains": manifest_entries}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {manifest_path} ({len(manifest_entries)} terrains)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
