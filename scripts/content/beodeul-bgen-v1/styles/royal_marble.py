#!/usr/bin/env python3
"""Style Pack 4: `royal_marble` (백대리석 · 필라스터 귀족 저택/도서관).

Authors 18 modular 16px-grid architectural parts strictly locked to
`harness/building-gen/palettes/beodeul-city.json` (91 colors, pv=0, av=0,
#000000=0px, interior_dark0_ratio <= 0.28) and compiles 4 distinct 2-layer
RPG Maker noble/civic archetypes + 2x animated door GIF + QA contact sheets.

Owned outputs ONLY:
  - scripts/content/beodeul-bgen-v1/styles/royal_marble.py
  - tiledata/beodeul-city/bgen-v1/modular_styles/royal_marble/**
"""
from __future__ import annotations

import itertools
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[4]
BGEN_ROOT = REPO_ROOT / "harness" / "building-gen"
if str(BGEN_ROOT) not in sys.path:
    sys.path.insert(0, str(BGEN_ROOT))

from building_gen.combinator import (  # noqa: E402
    BuildingRecipe,
    CompiledLayeredBuilding,
    DoorEventSpec,
    LayeredBuildingCompiler,
    LayeredTileAtlas,
)
from building_gen.palette import TILE_SIZE, LoadedPalette, load_palette, verify_part_image  # noqa: E402

PALETTE_PATH = BGEN_ROOT / "palettes" / "beodeul-city.json"
KIT_PATH = REPO_ROOT / "tiledata" / "beodeul-city" / "bgen-v1" / "kit.json"
OUT_DIR = REPO_ROOT / "tiledata" / "beodeul-city" / "bgen-v1" / "modular_styles" / "royal_marble"
PARTS_OUT_DIR = OUT_DIR / "parts"

GRASS_TILE_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/"
    "scratch/pilot-modular/grass_tile.png"
)
HERO_SPRITE_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/"
    "scratch/pilot-v2/hero_24x32.png"
)

TR = (0, 0, 0, 0)


def _load_color_lookup(pal_path: Path) -> tuple[set[tuple[int, int, int]], dict[str, list[tuple[int, int, int, int]]]]:
    doc = json.loads(pal_path.read_text(encoding="utf-8"))
    allowed: set[tuple[int, int, int]] = set()
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for rname, hexes in doc["ramps"].items():
        lst: list[tuple[int, int, int, int]] = []
        for hx in hexes:
            s = hx.lstrip("#")
            rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
            allowed.add(rgb)
            lst.append((*rgb, 255))
        ramps[rname] = lst
    return allowed, ramps


ALLOWED_RGB, RAMPS = _load_color_lookup(PALETTE_PATH)

BL = RAMPS["blue"]        # 0:#071528, 1:#201e45, 2:#2b203f, 3:#212d42, 4:#2e2b66, 5:#524cb1, 6:#5650b5, 7:#cbc6e5, 8:#ccc7e6
GD = RAMPS["gold"]        # 0:#fbc10d, 1:#f0df97
GR = RAMPS["green"]       # 0:#3f723e .. 6:#8bb14e
GY = RAMPS["grey"]        # 0:#262729 .. 22:#d9d2be, 24:#dee0dd, 25:#f7fdff
PL = RAMPS["plaster"]     # 0:#867972, 1:#9a8c81, 3:#ad9d94, 4:#b1a094, 5:#bcaaa0, 6:#c8b5a8, 7:#e5d4c3 .. 12:#f4ddcc
RD = RAMPS["red"]         # 0:#341826 .. 14:#923b3a
TL = RAMPS["teal"]        # 0:#374243, 1:#3fa2ae
TC = RAMPS["terracotta"]  # 0:#130d06, 1:#1e150a, 2:#22150c, 3:#23160c .. 21:#ad793e, 23:#c69250


def _h2(x: int, y: int, seed: int = 17) -> int:
    v = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    return (v ^ (v >> 13)) & 0xFFFF


def new_arr(tw: int, th: int) -> np.ndarray:
    return np.zeros((th * TILE_SIZE, tw * TILE_SIZE, 4), dtype=np.uint8)


def px(a: np.ndarray, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]:
        a[y, x] = col


def rect(a: np.ndarray, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    xa = max(0, x0)
    ya = max(0, y0)
    xb = min(a.shape[1], x1)
    yb = min(a.shape[0], y1)
    if xb > xa and yb > ya:
        a[ya:yb, xa:xb] = col


def hline(a: np.ndarray, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    rect(a, x0, y, x1 + 1, y + 1, col)


def vline(a: np.ndarray, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    rect(a, x, y0, x + 1, y1 + 1, col)


def add_wall_shadow(
    a: np.ndarray,
    col: tuple[int, int, int, int] = GY[9],
    relief_col: tuple[int, int, int, int] = PL[3],
) -> None:
    """Crisp 1px right/bottom drop shadow + subtle 1px top/left stone relief seam against ivory walls."""
    h, w, _ = a.shape
    orig = a[:, :, 3] == 255
    for y in range(h):
        for x in range(w):
            if orig[y, x]:
                continue
            if (x > 0 and orig[y, x - 1]) or (y > 0 and orig[y - 1, x]):
                a[y, x] = col
            elif (x + 1 < w and orig[y, x + 1]) or (y + 1 < h and orig[y + 1, x]):
                a[y, x] = relief_col


# =============================================================================
# MATERIAL SHADERS: DRESSED IVORY MARBLE, RUSTICATION & MANSARD SLATE
# =============================================================================

# 6 horizontal ashlar courses in 32px height: [5, 6, 5, 5, 6, 5] = 32px, 16px seamless joints!
_MARBLE_COURSES: list[tuple[int, int, tuple[int, int]]] = [
    (0, 5, (0, 8)),
    (5, 11, (4, 12)),
    (11, 16, (2, 10)),
    (16, 21, (6, 14)),
    (21, 27, (1, 9)),
    (27, 32, (5, 13)),
]


def ivory_marble_px(x: int, y: int, *, shade: int = 0, seed: int = 23) -> tuple[int, int, int, int]:
    """Dressed classical ivory marble / limestone ashlar with crisp readable mortar joints & subtle veining."""
    ym = y % 32
    xm = x % 16
    c_idx = 0
    y0, y1, (j0, j1) = _MARBLE_COURSES[0]
    for idx, (cy0, cy1, cj) in enumerate(_MARBLE_COURSES):
        if cy0 <= ym < cy1:
            c_idx = idx
            y0, y1, (j0, j1) = cy0, cy1, cj
            break

    is_vjoint = (xm == j0) or (xm == j1)
    if j0 <= xm < j1:
        blk_id = 0
        bx = xm - j0
    else:
        blk_id = 1
        bx = (xm - j1) % 16

    hv = _h2(blk_id + (x // 16) * 5, c_idx + (y // 32) * 11, seed)

    # Readable classical stone course horizontal mortar line (1px crisp warm-taupe joint)
    if ym == y1 - 1:
        if shade < 0:
            return GY[14] if (xm + c_idx) % 4 == 0 else GY[17]
        return PL[3] if (xm + hv) % 4 == 0 else PL[4]

    # Vertical block seam
    if is_vjoint:
        if shade < 0:
            return GY[14] if ym > y0 else GY[17]
        return PL[4] if ym == y0 else PL[3]

    # 1px top-left dressed block bevel highlight (restrained so joints stay crisp, zero barcode!)
    if ym == y0 and 1 <= bx <= 6:
        if shade >= 0:
            return GY[25] if (bx <= 3 and hv % 3 == 0) else PL[12]
        return GY[24] if bx <= 3 else PL[10]

    # Subtle diagonal Carrara marble vein on select blocks (~20%)
    if (hv % 5 == 0) and ((bx + (ym - y0)) in (4, 5)):
        return GY[22] if shade >= 0 else GY[19]

    # Dressed ivory face tones
    if shade > 0:
        tones = (PL[12], PL[11], PL[12], PL[10], GY[24], PL[11])
    elif shade < 0:
        tones = (PL[8], GY[22], PL[7], GY[20], PL[6], GY[22])
    else:
        tones = (PL[11], PL[10], PL[12], GY[22], PL[8], PL[11])
    return tones[(hv + (bx // 3)) % len(tones)]


def _draw_fluted_pilaster_2f(a: np.ndarray, side: str) -> None:
    """Classical Corinthian/Ionic fluted marble corner pilaster (`l`: x=2..9, `r`: x=6..13)."""
    is_left = side == "l"
    # Keep 2px outer sky/overhang margin transparent (`x=0..1` on left, `x=14..15` on right)
    if is_left:
        for y in range(32):
            for x in range(10, 16):
                px(a, x, y, ivory_marble_px(x, y, shade=1, seed=23))
        px0, px1 = 2, 9  # 8px wide classical corner pilaster
    else:
        for y in range(32):
            for x in range(0, 6):
                px(a, x, y, ivory_marble_px(x, y, shade=-1, seed=29))
        px0, px1 = 6, 13

    # 1. Carved Capital with Gilded Volutes (`y=0..4`)
    hline(a, px0, px1, 0, GY[25] if is_left else GY[24])
    hline(a, px0, px1, 1, PL[12] if is_left else PL[10])
    # Gold Ionic volute scrolls at capital corners + carved echinus
    for x in range(px0, px1 + 1):
        dx = x - px0
        if dx in (1, 6):
            px(a, x, 2, GD[1] if is_left else GD[0])
            px(a, x, 3, TC[23] if is_left else TC[21])
        elif dx in (0, 7):
            px(a, x, 2, GY[25] if dx == 0 else GY[15])
            px(a, x, 3, PL[10] if dx == 0 else GY[12])
        else:
            px(a, x, 2, GY[24] if dx in (2, 4) else PL[5])
            px(a, x, 3, PL[11] if dx in (3, 4) else PL[3])
    hline(a, px0, px1, 4, PL[1] if is_left else GY[11])  # crisp astragal necking shadow

    # 2. Fluted Shaft (`y=5..27`): 3 crisp vertical flutes separated by sunlit arrises!
    # dx = 0..7 -> [outer arris, flute1, arris, flute2, arris, flute3, inner arris, right bevel]
    flute_cols_l = [GY[25], PL[3], GY[25], PL[3], PL[12], PL[1], PL[11], GY[15]]
    flute_cols_r = [GY[24], GY[15], PL[11], GY[14], PL[8], GY[11], GY[18], GY[9]]
    prof = flute_cols_l if is_left else flute_cols_r

    for y in range(5, 28):
        is_top_cove = y == 5
        is_bot_cove = y == 27
        for dx in range(8):
            xx = px0 + dx
            if (is_top_cove or is_bot_cove) and dx in (1, 3, 5):
                # Rounded arched flute terminations at top and bottom of shaft!
                c = PL[11] if is_left else PL[7]
            elif y in (12, 20) and dx not in (0, 7):
                # Subtle horizontal marble drum seam across pilaster shaft
                c = PL[4] if is_left else GY[15]
            else:
                c = prof[dx]
            px(a, xx, y, c)

    # 3. Moulded Attic Base (`y=28..31`)
    hline(a, px0, px1, 28, GY[25] if is_left else GY[24])
    hline(a, px0, px1, 29, PL[4] if is_left else GY[14])   # scotia hollow
    hline(a, px0, px1, 30, PL[12] if is_left else PL[8])   # lower torus
    hline(a, px0, px1, 31, PL[1] if is_left else GY[11])   # plinth shadow

    # 1px vertical relief shadow where pilaster projects in front of adjacent ivory wall!
    if is_left:
        vline(a, px1 + 1, 0, 31, PL[3])
    else:
        vline(a, px0 - 1, 0, 31, PL[4])


def _paint_granite_socle(a: np.ndarray, x0: int, x1: int) -> None:
    """Canonical 4px dark dressed-granite ground plinth (`y=28..31`, botLum <= 56, #000000=0)."""
    for x in range(x0, x1 + 1):
        joint = (x % 8 == 3) and (x0 < x < x1)
        px(a, x, 28, GY[19] if not joint else GY[10])
        px(a, x, 29, GY[11] if not joint else GY[6])
        px(a, x, 30, GY[6] if not joint else GY[3])
        px(a, x, 31, GY[2])


def rusticated_1f_px(x: int, y: int, *, variant: str = "A", shade: int = 0) -> tuple[int, int, int, int]:
    """Bold horizontal rusticated limestone/granite courses (`y=0..27`, 4 courses x 7px)."""
    course = y // 7
    cy = y % 7
    stag = (course % 2) * 8 + (4 if variant == "B" else 0)
    sx = (x + stag) % 16
    # In variant A: 16px wide bold rusticated blocks (`sx == 0` vertical V-joint -> 1 joint per tile, staggered!).
    # In variant B: alternating `10px + 6px` header-stretcher rustication (`sx in (0, 10)`).
    is_vgroove = (sx == 0) if variant == "A" else (sx in (0, 10))
    is_left_chamfer = (sx == 1) if variant == "A" else (sx in (1, 11))
    is_right_chamfer = (sx == 15) if variant == "A" else (sx in (9, 15))

    hv = _h2((x + stag) // 8, course, 41 if variant == "A" else 67)

    # Bold horizontal V-channel rustication groove (`cy == 0` deep channel, `cy == 6` under-bevel)
    if cy == 0:
        return GY[9] if shade < 0 else (GY[11] if (x + course) % 3 != 0 else PL[0])
    if cy == 6:
        return GY[11] if shade < 0 else PL[1]

    # Deep vertical rustication V-channel
    if is_vgroove:
        return GY[9] if shade < 0 else GY[11]

    # Crisp sunlit top & left 45-degree beveled chamfers of each rusticated stone boss
    if cy == 1:
        if is_right_chamfer:
            return PL[6] if shade >= 0 else GY[16]
        return (GY[25] if (hv % 3 == 0 and shade >= 0) else GY[24]) if shade >= 0 else PL[8]
    if is_left_chamfer:
        return GY[24] if shade >= 0 else PL[7]
    if is_right_chamfer or cy == 5:
        return PL[3] if shade >= 0 else GY[14]

    # Raised cushion boss interior (`cy in 2, 3, 4`)
    if variant == "B" and cy == 3 and 3 <= (sx % 10) <= 7:
        # Subtle chiseled vermiculated/panelled boss texture on B-variant!
        return PL[5] if (x + y) % 2 == 0 else GY[22]

    if shade > 0:
        boss_tones = (PL[10], GY[22], PL[8], PL[11])
    elif shade < 0:
        boss_tones = (GY[19], PL[6], GY[18], PL[5])
    else:
        boss_tones = (GY[22], PL[7], PL[6], GY[20])
    return boss_tones[(hv + cy) % len(boss_tones)]


def mansard_skirt_px(x: int, y_rel: int, *, tone: int = 0, seed: int = 73) -> tuple[int, int, int, int]:
    """Deep slate fish-scale shingle shader for the steep lower French Mansard slope (`BL[1..7]`)."""
    course = y_rel // 4
    cy = y_rel % 4
    stag = (course % 2) * 2
    sx = (x + stag) % 4
    hv = _h2((x + stag) // 4, course, seed)

    if tone >= 1:
        # Sunlit West mansard slope
        if sx == 3 or (cy == 3 and sx in (2, 3)):
            return BL[1] if cy == 3 else BL[4]
        if cy == 0 and sx in (0, 1):
            return BL[7] if hv % 8 == 0 else BL[6]
        return BL[6] if (cy == 1 and sx == 0) else BL[5]

    if tone <= -1:
        # Shaded East mansard slope
        if sx == 3 or cy == 3:
            return BL[1]
        if cy == 0 and sx in (0, 1):
            return BL[4] if hv % 3 != 0 else BL[5]
        return BL[3] if cy == 1 else BL[2]

    # Front mansard slope: rich deep slate (`BL[1..6]`) with rare subtle sky glint (`BL[7]`)
    if sx == 3:
        return BL[1]
    if cy == 3:
        return BL[1] if sx == 2 else BL[3]
    glint = hv % 23 == 0
    if cy == 0:
        if glint and sx in (0, 1):
            return BL[7]
        return BL[6] if (sx in (0, 1) and hv % 4 != 0) else BL[5]
    if cy == 1:
        return BL[5] if sx in (0, 1) else BL[4]
    return BL[4] if sx == 0 else BL[3]


def mansard_deck_px(x: int, y: int, *, tone: int = 0) -> tuple[int, int, int, int]:
    """3/4 foreshortened upper mansard roof deck (`y=6..16`): lead-slate & oxidized teal-patina standing seams."""
    # Standing seams spaced every 8px (`x % 8 == 0`) with horizontal batten step at `y == 11`
    xm = x % 8
    if xm == 0:
        # Raised oxidized copper-teal / slate standing seam rib!
        if tone < 0:
            return TL[0]
        return TL[1] if y in (7, 8, 12, 13) else GR[2]
    if xm == 1 and tone >= 0:
        return BL[4] if y != 11 else BL[1]
    if y == 6:
        return BL[5] if tone >= 0 else BL[3]
    if y == 11:
        return TL[0] if xm % 2 == 0 else BL[3]
    if y == 16:
        return BL[2]
    if tone > 0:
        return BL[5] if (y + xm) % 3 != 0 else BL[6]
    if tone < 0:
        return BL[3] if y < 11 else BL[2]
    return BL[4] if (y < 11 and xm in (2, 3, 4)) else BL[3]


def _paint_mansard_crest_and_brisis(a: np.ndarray, x0: int, x1: int) -> None:
    """Paint wrought-gold/teal roof cresting (`y=2..5`) and Mansard break-of-slope brisis molding (`y=17..19`)."""
    for x in range(x0, x1 + 1):
        xm = x % 4
        # Delicate wrought-gold & oxidized-teal roof cresting along `y=2..5`
        if xm == 1:
            px(a, x, 2, GD[1])
            px(a, x, 3, GD[0])
        elif xm == 3:
            px(a, x, 3, TL[1])  # oxidized verdigris patina bead between gold spikes!
        px(a, x, 4, GD[1] if xm in (0, 1) else TC[23])
        px(a, x, 5, TC[18] if xm != 3 else TC[13])

        # Mansard knuckle (`brisis` curb molding at `y=17..19`)
        joint = (x % 8 == 4)
        px(a, x, 17, TC[21] if joint else (GD[1] if x % 4 == 0 else TC[23]))
        px(a, x, 18, TC[13] if joint else TC[18])
        px(a, x, 19, BL[1])  # crisp 1px drip shadow under brisis roll


def _paint_marble_eave_cornice(a: np.ndarray, x0: int, x1: int, y0: int = 43, *, right_cap: bool = False) -> None:
    """5px classical white-marble dentil & gold-fillet eave cornice (`y0..y0+4`, bottom rows 100% opaque)."""
    for x in range(x0, x1 + 1):
        px(a, x, y0, GY[25] if x % 8 != 6 else GY[24])
        px(a, x, y0 + 1, GD[1] if x % 4 in (0, 1) else TC[23])  # regal gold fillet under corona!
        tooth = (x % 4) in (0, 1, 2)
        px(a, x, y0 + 2, GY[25] if tooth else GY[10])
        px(a, x, y0 + 3, PL[10] if tooth else GY[9])
        px(a, x, y0 + 4, PL[3] if x % 2 == 0 else GY[14])
    if right_cap:
        vline(a, x1, y0, y0 + 4, GY[11])


# =============================================================================
# BUILD ALL 18 ROYAL_MARBLE MODULAR PARTS
# =============================================================================

def author_royal_marble_parts(pal: LoadedPalette) -> list[dict[str, Any]]:
    PARTS_OUT_DIR.mkdir(parents=True, exist_ok=True)
    catalog: list[dict[str, Any]] = []

    def save_part(arr: np.ndarray, pid: str, role: str, desc: str) -> None:
        fname = f"{pid}.png"
        fpath = PARTS_OUT_DIR / fname
        Image.fromarray(arr, mode="RGBA").save(fpath)
        rep = verify_part_image(fpath, pal, max_interior_dark0_ratio=0.28)
        if not rep.ok:
            raise AssertionError(f"Part verification FAILED for {fname}: {rep.errors}")
        catalog.append({
            "id": pid,
            "file": fname,
            "role": role,
            "w": rep.width // TILE_SIZE,
            "h": rep.height // TILE_SIZE,
            "description": desc,
            "opaquePixels": rep.opaque_pixels,
            "uniqueColors": rep.unique_colors,
            "interiorDark0Ratio": round(rep.interior_dark0_ratio, 4),
        })

    # -------------------------------------------------------------------------
    # 1. Dressed Ivory Marble & Fluted Classical Pilaster Wall (2F): 4 parts
    # -------------------------------------------------------------------------
    w2_l = new_arr(1, 2)
    _draw_fluted_pilaster_2f(w2_l, "l")
    save_part(w2_l, "rm_wall_marble2f_l", "wall_left", "2F 백대리석 좌측 코린트식 플루팅 필라스터 마감벽")

    w2_mA = new_arr(1, 2)
    for y in range(32):
        for x in range(16):
            px(w2_mA, x, y, ivory_marble_px(x, y, shade=0, seed=23))
    assert (w2_mA[:, :, 3] == 255).all()
    save_part(w2_mA, "rm_wall_marble2f_mA", "wall_mid", "2F 정다듬 백대리석(Ivory Ashlar) 중앙 외벽 A")

    w2_mB = new_arr(1, 2)
    for y in range(32):
        for x in range(16):
            px(w2_mB, x, y, ivory_marble_px(x, y + 16, shade=0, seed=53))
    # Subtle classical sunken architectural coffer panel (`x=2..13, y=4..27`)
    hline(w2_mB, 2, 13, 4, PL[1])     # top inner recessed shadow
    vline(w2_mB, 2, 4, 27, PL[3])     # left inner recessed shadow
    hline(w2_mB, 2, 13, 27, GY[25])   # bottom sunlit catchlight lip
    vline(w2_mB, 13, 5, 27, GY[25])   # right sunlit catchlight lip
    for y in range(5, 27):
        for x in range(3, 13):
            px(w2_mB, x, y, GY[22] if (x + y) % 5 == 0 else PL[8])
    # Delicate inner bead-and-rosette medallion (`x=6..9, y=13..18`)
    rect(w2_mB, 5, 11, 11, 21, PL[10])
    hline(w2_mB, 5, 10, 11, GY[25])
    vline(w2_mB, 5, 11, 20, GY[24])
    hline(w2_mB, 5, 10, 20, PL[3])
    vline(w2_mB, 10, 11, 20, PL[3])
    rect(w2_mB, 7, 15, 9, 17, GD[1])
    px(w2_mB, 8, 16, TC[23])
    assert (w2_mB[:, :, 3] == 255).all()
    save_part(w2_mB, "rm_wall_marble2f_mB", "wall_mid", "2F 음각 고전 패널·금장 메달리온 백대리석 외벽 B")

    w2_r = new_arr(1, 2)
    _draw_fluted_pilaster_2f(w2_r, "r")
    save_part(w2_r, "rm_wall_marble2f_r", "wall_right", "2F 백대리석 우측 코린트식 플루팅 필라스터 마감벽")

    # -------------------------------------------------------------------------
    # 2. Rusticated Banded Limestone / Granite Wall (1F): 4 parts
    # -------------------------------------------------------------------------
    w1_l = new_arr(1, 2)
    for y in range(28):
        q_end = 8 if ((y // 7) % 2 == 0) else 6
        for x in range(2, 16):
            if x <= q_end:
                cy = y % 7
                if cy == 0:
                    c = GY[10]
                elif cy == 6 or x == q_end:
                    c = PL[1]
                elif x == 2 or cy == 1:
                    c = GY[25] if x == 2 else GY[24]
                else:
                    c = PL[11] if (y // 7) % 2 == 0 else GY[22]
                px(w1_l, x, y, c)
            else:
                px(w1_l, x, y, rusticated_1f_px(x, y, variant="A", shade=1))
    _paint_granite_socle(w1_l, 2, 15)
    save_part(w1_l, "rm_wall_rustic1f_l", "wall_left", "1F 러스티케이션 화강·석회암 좌측 귀돌(Quoin) 기단벽")

    w1_mA = new_arr(1, 2)
    for y in range(28):
        for x in range(16):
            px(w1_mA, x, y, rusticated_1f_px(x, y, variant="A", shade=0))
    _paint_granite_socle(w1_mA, 0, 15)
    assert (w1_mA[:, :, 3] == 255).all()
    save_part(w1_mA, "rm_wall_rustic1f_mA", "wall_mid", "1F 수평 줄눈 러스티케이션 석조 중앙 기단벽 A")

    w1_mB = new_arr(1, 2)
    for y in range(28):
        for x in range(16):
            px(w1_mB, x, y, rusticated_1f_px(x, y, variant="B", shade=0))
    _paint_granite_socle(w1_mB, 0, 15)
    assert (w1_mB[:, :, 3] == 255).all()
    save_part(w1_mB, "rm_wall_rustic1f_mB", "wall_mid", "1F 교차 보스 러스티케이션 석조 중앙 기단벽 B")

    w1_r = new_arr(1, 2)
    for y in range(28):
        q_start = 7 if ((y // 7) % 2 == 0) else 9
        for x in range(0, 14):
            if x >= q_start:
                cy = y % 7
                if cy in (0, 6) or x == 13:
                    c = GY[10]
                elif x == q_start or cy == 1:
                    c = GY[24] if cy == 1 else PL[10]
                else:
                    c = GY[19] if (y // 7) % 2 == 0 else PL[6]
                px(w1_r, x, y, c)
            else:
                px(w1_r, x, y, rusticated_1f_px(x, y, variant="A", shade=-1))
    _paint_granite_socle(w1_r, 0, 13)
    save_part(w1_r, "rm_wall_rustic1f_r", "wall_right", "1F 러스티케이션 화강·석회암 우측 귀돌(Quoin) 기단벽")

    # -------------------------------------------------------------------------
    # 3. Classical Dentil Cornice & Gold-Trimmed Frieze Band (`1x1`): 3 parts
    # -------------------------------------------------------------------------
    for kind, pid, role, desc in [
        ("l", "rm_band_l", "band_left", "고전 치형(Dentil) 코니스 & 금장 프리즈 층간띠 좌측"),
        ("m", "rm_band_m", "band_mid", "고전 치형(Dentil) 코니스 & 금장 프리즈 층간띠 중앙"),
        ("r", "rm_band_r", "band_right", "고전 치형(Dentil) 코니스 & 금장 프리즈 층간띠 우측"),
    ]:
        ba = new_arr(1, 1)
        cx0 = 1 if kind == "l" else 0
        cx1 = 14 if kind == "r" else 15
        wx0 = 2 if kind == "l" else 0
        wx1 = 13 if kind == "r" else 15

        # Upper projecting classical dentil cornice (`y=0..5`)
        for x in range(cx0, cx1 + 1):
            px(ba, x, 0, GY[25] if (kind != "r" or x < 12) else GY[24])
            px(ba, x, 1, PL[12] if (kind != "r" or x < 12) else PL[8])
            px(ba, x, 2, GD[1] if (x % 4 in (0, 1)) else TC[23])  # gold astragal trim!
            tooth = (x % 4) in (0, 1, 2)
            px(ba, x, 3, GY[25] if tooth else GY[10])
            px(ba, x, 4, PL[10] if tooth else GY[9])
            px(ba, x, 5, GY[11])
        if kind == "r":
            vline(ba, cx1, 0, 5, GY[10])

        # Inscribed ivory & gold classical triglyph/rosette frieze (`y=6..15`)
        for y in range(6, 16):
            for x in range(wx0, wx1 + 1):
                if y == 6:
                    c = PL[3] if x % 2 == 0 else GY[15]
                elif y == 14:
                    c = GY[25] if kind != "r" else GY[24]
                elif y == 15:
                    c = PL[1] if kind != "r" else GY[11]
                elif kind == "l" and x in (2, 3):
                    c = GY[25] if x == 2 else PL[12]
                elif kind == "r" and x in (12, 13):
                    c = GY[18] if x == 12 else GY[11]
                else:
                    # Triglyph channels at x%8 in (0, 2) & gilded rosette metope at x%8 in (5, 6), y in (9, 10)
                    xm = x % 8
                    if xm in (0, 2) and 8 <= y <= 12:
                        c = PL[4] if kind != "r" else GY[15]
                    elif xm == 1 and 8 <= y <= 12:
                        c = GY[24]
                    elif xm in (5, 6) and y in (9, 10):
                        c = GD[1] if (xm == 5 and y == 9) else (GD[0] if y == 9 else TC[23])
                    else:
                        c = PL[11] if (y < 10 and kind != "r") else (GY[22] if kind == "r" else PL[10])
                px(ba, x, y, c)
        if kind == "m":
            assert (ba[:, :, 3] == 255).all()
        save_part(ba, pid, role, desc)

    # -------------------------------------------------------------------------
    # 4. French Mansard Slate/Teal-Trimmed Roof + Ornate Oval Dormer: 4 parts
    # -------------------------------------------------------------------------
    # 4a. rm_roof_mA (1x3 = 16x48)
    rm_mA = new_arr(1, 3)
    _paint_mansard_crest_and_brisis(rm_mA, 0, 15)
    for y in range(6, 17):
        for x in range(16):
            px(rm_mA, x, y, mansard_deck_px(x, y, tone=0))
    for y in range(20, 41):
        for x in range(16):
            px(rm_mA, x, y, mansard_skirt_px(x, y - 20, tone=0, seed=73))
    # Oxidized teal-copper & slate eave gutter (`y=41..42`)
    for x in range(16):
        px(rm_mA, x, 41, TL[1] if x % 4 == 0 else (GR[3] if x % 2 == 0 else BL[5]))
        px(rm_mA, x, 42, BL[1])
    _paint_marble_eave_cornice(rm_mA, 0, 15, 43)
    save_part(rm_mA, "rm_roof_mA", "roof_mid", "프렌치 망사르드 청회색 슬레이트·청동록·금장 지붕 중앙 A")

    # 4b. rm_roof_mB (1x3 = 16x48, Ornate Oval Dormer / Oeil-de-Boeuf!)
    rm_mB = rm_mA.copy()
    # Sculpted Golden Finial (`x=7..8, y=15..17`) + Teal-Copper Curved Hood (`x=3..12, y=18..22`)
    px(rm_mB, 7, 15, GD[1]); px(rm_mB, 8, 15, GD[0])
    hline(rm_mB, 6, 9, 16, GD[1]); px(rm_mB, 9, 16, TC[21])
    px(rm_mB, 7, 17, TC[23]); px(rm_mB, 8, 17, TC[18])
    for y in range(18, 23):
        hw = 3 + (y - 18)
        xa, xb = max(3, 8 - hw), min(12, 7 + hw)
        for x in range(xa, xb + 1):
            if y == 18:
                c = GD[1] if x <= 7 else TC[23]
            elif x <= 6:
                c = TL[1] if y <= 20 else GR[4]
            elif x <= 9:
                c = GR[5] if y <= 19 else GR[3]
            else:
                c = GR[1]
            px(rm_mB, x, y, c)
    # Carved White-Marble Oval Frame + Cheek Scroll Volutes (`x=2..13, y=22..38`)
    dcx, dcy = 7.5, 29.5
    for y in range(21, 38):
        for x in range(2, 14):
            dx = (x - dcx) / 4.8
            dy = (y - dcy) / 6.8
            r = math.hypot(dx, dy)
            if r <= 0.62:
                # Deep navy oval dormer glass + cross ivory/gold muntin + sky glint
                if x in (7, 8) and y == 29:
                    px(rm_mB, x, y, GD[1])
                elif x == 7 or y == 29:
                    px(rm_mB, x, y, GY[24] if x <= 7 else PL[6])
                elif x in (5, 6) and y in (26, 27):
                    px(rm_mB, x, y, BL[7] if (x + y) % 2 == 0 else TL[1])
                else:
                    px(rm_mB, x, y, BL[3] if y < 29 else BL[1])
            elif r <= 0.80:
                px(rm_mB, x, y, TC[3])  # inner dark casement rim
            elif r <= 1.08:
                # Sculpted white-marble oval molding + top/bottom gold keystone accents
                if abs(x - dcx) <= 1.0 and y <= 23:
                    px(rm_mB, x, y, GD[1] if x <= 7 else GD[0])
                elif x < dcx:
                    px(rm_mB, x, y, GY[25] if y < 32 else PL[12])
                else:
                    px(rm_mB, x, y, PL[10] if y < 28 else GY[15])
            elif 32 <= y <= 36 and x in (2, 3, 12, 13):
                # Lower marble S-scroll console volutes flanking the oval dormer!
                px(rm_mB, x, y, GY[25] if x == 2 else (PL[11] if x == 3 else (PL[6] if x == 12 else GY[12])))
    # Projecting dormer stone sill (`y=37..39`) + cast shadow on slate skirt
    hline(rm_mB, 2, 13, 37, GY[25])
    hline(rm_mB, 2, 13, 38, PL[8])
    hline(rm_mB, 3, 13, 39, BL[1])
    vline(rm_mB, 14, 24, 38, BL[1])
    save_part(rm_mB, "rm_roof_mB", "roof_mid", "프렌치 망사르드 백대리석 타원형 도머(Oeil-de-Boeuf) 지붕 중앙 B")

    # 4c & 4d. rm_roof_l & rm_roof_r (2x3 = 32x48)
    for side, pid, role, desc in [
        ("l", "rm_roof_l", "roof_left", "프렌치 망사르드 3/4 슬레이트·금장 지붕 좌측 코너"),
        ("r", "rm_roof_r", "roof_right", "프렌치 망사르드 3/4 슬레이트·금장 지붕 우측 코너"),
    ]:
        ra = new_arr(2, 3)  # 32x48
        is_left = side == "l"
        for y in range(2, 43):
            if y < 20:
                outer_edge = int(round((1.0 - max(0, y - 4) / 16.0) * 24))
            else:
                outer_edge = 0  # 28px straight vertical side eave y=20..47!

            # Hip rib separating side mansard slope from front deck/skirt
            if y < 17:
                # Upper deck corner diagonal curb (`25` at y=4 -> `14` at y=17)
                t_up = max(0.0, (y - 4) / 13.0)
                hip_x = int(round(25 * (1.0 - t_up) + 14 * t_up))
            else:
                # Lower steep mansard hip roll (`14` at y=17 -> `1` at y=42)
                t_lo = (y - 17) / 25.0
                hip_x = int(round(14 * (1.0 - t_lo) + 1 * t_lo))

            if is_left:
                if y in (2, 3):
                    # Cresting only along front upper ridge (`x >= 25`)
                    for x in range(25, 32):
                        xm = x % 4
                        if y == 2 and xm == 1:
                            px(ra, x, y, GD[1])
                        elif y == 3 and xm == 1:
                            px(ra, x, y, GD[0])
                        elif y == 3 and xm == 3:
                            px(ra, x, y, TL[1])
                    continue

                for x in range(outer_edge, 32):
                    if y in (4, 5) and x >= hip_x:
                        xm = x % 4
                        c = (GD[1] if xm in (0, 1) else TC[23]) if y == 4 else (TC[18] if xm != 3 else TC[13])
                    elif x in (hip_x - 1, hip_x):
                        # Gleaming bronze-gold mansard hip roll (`／`)
                        c = GD[1] if (x == hip_x - 1 and y % 3 == 0) else (TC[23] if x == hip_x - 1 else TC[14])
                    elif x < hip_x - 1:
                        # Sunlit West 3/4 receding mansard slope
                        if x == outer_edge:
                            c = BL[1] if y >= 20 else BL[6]
                        elif x == outer_edge + 1 and y >= 20:
                            c = BL[6] if y % 4 != 3 else BL[4]
                        else:
                            c = mansard_skirt_px(x, max(0, y - 4), tone=1, seed=79)
                    else:
                        # Front upper deck (`y=6..16`), brisis (`y=17..19`), front skirt (`y=20..40`), gutter (`41..42`)
                        if 6 <= y <= 16:
                            c = mansard_deck_px(x, y, tone=0)
                        elif y == 17:
                            c = GD[1] if x % 4 == 0 else TC[23]
                        elif y == 18:
                            c = TC[18]
                        elif y == 19 or y == 42:
                            c = BL[1]
                        elif y == 41:
                            c = TL[1] if x % 4 == 0 else (GR[3] if x % 2 == 0 else BL[5])
                        else:
                            c = mansard_skirt_px(x, y - 20, tone=0, seed=73)
                    px(ra, x, y, c)
            else:
                x_end = 31 - outer_edge
                rib_r = 31 - hip_x
                if y in (2, 3):
                    for x in range(0, 7):
                        xm = x % 4
                        if y == 2 and xm == 1:
                            px(ra, x, y, GD[1])
                        elif y == 3 and xm == 1:
                            px(ra, x, y, GD[0])
                        elif y == 3 and xm == 3:
                            px(ra, x, y, TL[1])
                    continue

                for x in range(0, x_end + 1):
                    if y in (4, 5) and x <= rib_r:
                        xm = x % 4
                        c = (GD[1] if xm in (0, 1) else TC[23]) if y == 4 else (TC[18] if xm != 3 else TC[13])
                    elif x in (rib_r, rib_r + 1):
                        # Bronze-gold East mansard hip roll (`＼`)
                        c = TC[21] if x == rib_r else TC[11]
                    elif x > rib_r + 1:
                        # Shaded East 3/4 receding mansard slope
                        if x == x_end:
                            c = BL[1]
                        else:
                            c = mansard_skirt_px(x, max(0, y - 4), tone=-1, seed=83)
                    else:
                        if 6 <= y <= 16:
                            c = mansard_deck_px(x, y, tone=0)
                        elif y == 17:
                            c = GD[1] if x % 4 == 0 else TC[23]
                        elif y == 18:
                            c = TC[18]
                        elif y == 19 or y == 42:
                            c = BL[1]
                        elif y == 41:
                            c = TL[1] if x % 4 == 0 else (GR[3] if x % 2 == 0 else BL[5])
                        else:
                            c = mansard_skirt_px(x, y - 20, tone=0, seed=73)
                    px(ra, x, y, c)

        _paint_marble_eave_cornice(ra, 0, 31, 43, right_cap=(not is_left))
        save_part(ra, pid, role, desc)

    # -------------------------------------------------------------------------
    # 5. Classical Triangular Marble Pediment (`rm_pediment_4w.png`, 4x2 = 64x32)
    # -------------------------------------------------------------------------
    ped = new_arr(4, 2)  # 64x32
    for x in range(64):
        d = abs(x + 0.5 - 32.0) / 32.0  # 0.0 at center -> 1.0 at edges
        e_valley = int(round(max(0.0, d - 0.35) * 20.0))  # 0 at center, tapers to 13 at edges for clean 3/4 roof valley tie-in!
        e_rake = 4 + int(round(d * 19.0))                 # Apex at y=4 -> outer eaves at y=23

        # A. 3/4 Receding Slate & Oxidized-Teal Pediment Pitch Roof (`e_valley .. e_rake-1`)
        for y in range(e_valley, min(32, e_rake)):
            if x in (31, 32):
                c = GD[1] if (x == 31 and y % 3 == 0) else (TC[23] if x == 31 else TC[14])
            elif x == 33:
                c = BL[1]
            elif x < 31:
                c = BL[6] if ((x + y) % 4 in (0, 1)) else BL[5]
            else:
                c = BL[3] if ((x - y) % 4 == 0) else BL[2]
            if y == e_valley and e_valley > 0:
                c = TC[21] if x < 32 else TC[13]  # bronze valley flashing
            px(ped, x, y, c)

        # B. Sculpted White-Marble Raking Dentil Cornice (`e_rake .. e_rake+3`)
        if e_rake < 32:
            px(ped, x, e_rake, GY[25] if x < 36 else GY[24])
        if e_rake + 1 < 32:
            px(ped, x, e_rake + 1, GD[1] if (x % 4 in (0, 1)) else PL[12])
        if e_rake + 2 < 32:
            dent = (x % 3) != 0
            px(ped, x, e_rake + 2, GY[24] if dent else GY[10])
        if e_rake + 3 < 32:
            px(ped, x, e_rake + 3, PL[1] if x < 32 else GY[10])

        # C. Recessed Classical Tympanum + Horizontal Entablature Cornice (`y=27..31` matches roof `y=43..47`!)
        for y in range(e_rake + 4, 27):
            if 2 <= x <= 61:
                if x in (2, 3):
                    px(ped, x, y, GY[25] if x == 2 else PL[12])
                elif x in (60, 61):
                    px(ped, x, y, GY[16] if x == 60 else GY[11])
                else:
                    # Royal ivory-and-sapphire classical tympanum field
                    in_inner = (e_rake + 5 <= y <= 25) and (6 <= x <= 57)
                    if in_inner:
                        px(ped, x, y, BL[4] if (x < 32 and (x + y) % 3 != 0) else (BL[3] if x < 32 else BL[1]))
                    else:
                        px(ped, x, y, PL[10] if x < 32 else GY[20])

    # Horizontal marble & gold entablature across bottom `y=27..31` (`64px` wide -> locks seamlessly into `rm_roof_*`)
    _paint_marble_eave_cornice(ped, 0, 63, 27)

    # Golden Apex Crest Acroterion (`x=28..35, y=0..5`) + Corner Acroteria (`x=1..4` & `x=59..62`)
    for ax, ay, col in [
        (31, 0, GD[1]), (32, 0, GD[0]),
        (30, 1, GD[1]), (31, 1, GD[1]), (32, 1, GD[0]), (33, 1, TC[23]),
        (29, 2, GD[1]), (30, 2, GD[0]), (31, 2, TC[23]), (32, 2, GD[0]), (33, 2, TC[21]), (34, 2, TC[18]),
        (30, 3, TC[23]), (31, 3, GD[1]), (32, 3, GD[0]), (33, 3, TC[18]),
        (2, 19, GD[1]), (3, 19, GD[0]), (2, 20, GD[0]), (3, 20, TC[21]), (1, 21, TC[23]), (2, 21, GD[1]),
        (60, 19, GD[1]), (61, 19, GD[0]), (60, 20, TC[23]), (61, 20, TC[18]), (61, 21, TC[21]), (62, 21, TC[14]),
    ]:
        px(ped, ax, ay, col)

    # Gilded Sunburst, Open Codex & Laurel Wreath Civic Crest inside Tympanum (`cx=31.5, cy=18.5`)
    for y in range(11, 26):
        for x in range(16, 48):
            dx = x - 31.5
            dy = y - 18.5
            r = math.hypot(dx / 1.35, dy)
            if r <= 3.2:
                # Central golden civic medallion / open codex
                if abs(dx) < 0.7:
                    px(ped, x, y, TC[18])
                elif abs(dy) <= 1.8 and abs(dx) <= 2.6:
                    px(ped, x, y, GY[25] if dx < 0 else PL[12])  # open marble book pages!
                else:
                    px(ped, x, y, GD[1] if dx < 0 else GD[0])
            elif 4.4 <= r <= 6.2 and y >= 13:
                # Golden laurel wreath + radiating sunbeams
                if (int(abs(dx) + y) % 2 == 0):
                    px(ped, x, y, GD[1] if dx < 0 else (GD[0] if dy < 1 else TC[23]))
    # Extending gilded horizontal scroll flourishes on left/right tympanum wings (`x=12..19` & `x=44..51, y=21..24`)
    for sx_sign in (-1, 1):
        for step in range(1, 9):
            xx = int(31.5 + sx_sign * (7 + step))
            yy = 21 + (step // 3)
            if 8 <= xx <= 55 and yy <= 25:
                px(ped, xx, yy, GD[1] if sx_sign < 0 else GD[0])
                if yy + 1 <= 25:
                    px(ped, xx, yy + 1, TC[23] if sx_sign < 0 else TC[18])

    save_part(ped, "rm_pediment_4w", "gable_front", "백대리석 삼각 고전 페디먼트(황금 아크로테리온·월계관 부조, 4x2)")

    # -------------------------------------------------------------------------
    # 6. Warm Ivory Marble Classical Portico Doorway Cavity (`rm_cavity_marble_2x2.png`, 2x2)
    #    EXACT 18px aperture (`x=7..24`, `y=4..29`) matching `door_arch_iron_strip.png`!
    # -------------------------------------------------------------------------
    cav = new_arr(2, 2)  # 32x32
    # Projecting classical marble entablature hood (`x=2..29, y=0..3`)
    hline(cav, 2, 29, 0, GY[25])
    for x in range(2, 30):
        px(cav, x, 1, GD[1] if (x % 4 in (0, 1)) else TC[23])  # gold fillet
        px(cav, x, 2, GY[24] if (x % 3 != 0) else PL[3])       # mini dentils
    hline(cav, 3, 28, 3, PL[1])

    # Fluted Ivory Marble Jamb Pilasters (`x=3..6` left, `x=25..28` right, `y=3..28`) + 1px cast shadow (`x=29`)
    for y in range(3, 29):
        if y in (3, 4):
            # Capitals
            rect(cav, 3, y, 7, y + 1, GY[25] if y == 3 else GD[1])
            rect(cav, 25, y, 29, y + 1, GY[24] if y == 3 else TC[23])
        elif y in (27, 28):
            # Pilaster bases
            rect(cav, 3, y, 7, y + 1, GY[25] if y == 27 else PL[3])
            rect(cav, 25, y, 29, y + 1, PL[10] if y == 27 else GY[12])
        else:
            # Fluted shafts
            px(cav, 3, y, GY[25]); px(cav, 4, y, PL[3]); px(cav, 5, y, PL[12]); px(cav, 6, y, PL[1])
            px(cav, 25, y, GY[12]); px(cav, 26, y, PL[10]); px(cav, 27, y, GY[15]); px(cav, 28, y, GY[11])
        px(cav, 29, y, GY[9])  # 1px right wall cast shadow

    # Arched Marble Spandrels & Sculpted Keystone (`x=7..24, y=2..6`)
    rect(cav, 7, 3, 25, 7, PL[11])
    # Central scrolled marble & gold keystone (`x=14..17, y=1..4`)
    rect(cav, 14, 1, 18, 4, GY[25])
    rect(cav, 15, 2, 17, 4, GD[1])
    px(cav, 17, 1, PL[3]); px(cav, 17, 2, TC[23]); px(cav, 17, 3, PL[1])

    # EXACT 18px Arched Dark Interior Cavity (`x=7..24`, `y_top=4` at `10..21`, `5` at `8..23`, `6` at `7..24`, `y_bot=29`)
    # Smooth warm-dark depth gradient keeps `interior_dark0_ratio` ~0.14 (<= 0.28!) while reading pitch-dark behind open doors!
    for y in range(4, 29):
        for x in range(7, 25):
            y_arch = 4 if (10 <= x <= 21) else (5 if (8 <= x <= 23) else 6)
            if y < y_arch:
                # Arched marble spandrel bevel around top of door
                px(cav, x, y, GY[24] if x < 16 else PL[6])
            else:
                if y <= 10:
                    c = TC[0]  # deepest shadowed arch soffit (#130d06)
                elif y <= 19:
                    c = TC[1] if (x + y) % 4 != 0 else TC[2]  # deep interior shadow (#1e150a / #22150c)
                elif y <= 26:
                    c = TC[2] if x in (7, 8, 23, 24) else TC[3]  # #23160c
                else:
                    # Subtle dimly-lit interior marble vestibule threshold (`y=27..28`)
                    c = TC[4] if (11 <= x <= 20 and y == 28) else TC[2]
                px(cav, x, y, c)

    # 2-Step Classical White-Marble Portico Threshold (`x=2..29, y=29..31`)
    hline(cav, 2, 29, 29, GY[25])
    hline(cav, 3, 28, 30, PL[8])
    px(cav, 2, 30, PL[3]); px(cav, 29, 30, GY[10])
    hline(cav, 1, 30, 31, GY[2])
    save_part(cav, "rm_cavity_marble_2x2", "door_cavity", "백대리석 고전 포르티코 아치 현관 개구부(18px 내경, 4프레임 문 호환)")

    # -------------------------------------------------------------------------
    # 7. 3 Custom Style-Specific Modular Windows (2x2 = 32x32, 1px drop shadow)
    # -------------------------------------------------------------------------

    # 7a. rm_win_juliette_lit_2w.png (2x2 tall marble-framed lit French window + Juliette balustrade!)
    wj = new_arr(2, 2)
    # Moulded marble cornice hood + gold-accented console keystone (`x=5..26, y=2..5`)
    hline(wj, 5, 26, 2, GY[25])
    hline(wj, 5, 26, 3, PL[12])
    hline(wj, 6, 25, 4, PL[3])
    rect(wj, 14, 1, 18, 5, GY[25])
    rect(wj, 15, 2, 17, 4, GD[1])
    px(wj, 17, 1, PL[4]); px(wj, 17, 2, TC[23]); px(wj, 17, 4, PL[1])

    # Tall marble jamb pilasters (`x=6..25, y=5..24`)
    rect(wj, 6, 5, 26, 25, PL[10])
    rect(wj, 6, 5, 8, 25, GY[25]); vline(wj, 8, 5, 24, PL[11])
    rect(wj, 23, 5, 25, 25, PL[6]); vline(wj, 25, 5, 24, GY[12])
    rect(wj, 9, 5, 23, 25, TC[2])  # dark bronze French casement frame

    # Warm radial candlelit glass (`x=10..21, y=6..24`) + burgundy velvet curtains!
    cx_j, cy_j = 15.5, 14.5
    for y in range(6, 24):
        for x in range(10, 22):
            d = math.hypot((x - cx_j) / 6.0, (y - cy_j) / 9.0)
            # Gathered royal crimson silk drapes at top-left & top-right (`y=6..12`)
            drape_w = max(0, 3 - (y - 6) // 2)
            if x < 10 + drape_w or x >= 22 - drape_w:
                c = RD[13] if (x in (10, 20) and y <= 9) else (RD[9] if y <= 10 else RD[6])
            elif d < 0.38:
                c = GD[1]
            elif d < 0.72:
                c = GD[0] if (x + y) % 5 != 0 else GD[1]
            elif d < 0.98:
                c = TC[23]
            else:
                c = TC[19]
            px(wj, x, y, c)

    # Slender French double-door muntin bars (`x=15..16`, `y=11`, `y=16`)
    vline(wj, 15, 6, 23, GY[24]); vline(wj, 16, 6, 23, TC[13])
    hline(wj, 10, 21, 11, TC[18]); hline(wj, 10, 21, 16, TC[18])

    # Carved White-Marble Juliette Balustrade in front of lower French window (`x=4..27, y=18..25`)!
    hline(wj, 4, 27, 18, GY[25])  # sunlit marble top rail
    hline(wj, 4, 27, 19, PL[8])
    # Corner pedestal dies (`x=4..6` & `x=25..27`)
    rect(wj, 4, 18, 7, 25, GY[24]); vline(wj, 4, 18, 24, GY[25]); vline(wj, 6, 19, 24, PL[4])
    rect(wj, 25, 18, 28, 25, PL[7]); vline(wj, 25, 19, 24, GY[24]); vline(wj, 27, 18, 24, GY[12])
    # 5 sculpted vase balusters (letting warm golden candlelight shine through gaps `x=7, 10, 13..14, 17..18, 21, 24`!)
    for bx in (8, 11, 15, 19, 22):
        for by in range(20, 25):
            px(wj, bx, by, GY[25] if by in (20, 22, 23) else PL[11])
            px(wj, bx + 1, by, PL[6] if by in (21, 24) else PL[10])

    # Projecting marble balcony slab & twin console brackets (`x=4..27, y=25..29`)
    hline(wj, 4, 27, 25, GY[25])
    hline(wj, 4, 27, 26, PL[10])
    hline(wj, 5, 26, 27, PL[1])
    for kx in (6, 23):
        rect(wj, kx, 27, kx + 3, 30, PL[8])
        vline(wj, kx, 27, 29, GY[24])
        vline(wj, kx + 2, 27, 29, GY[11])
    add_wall_shadow(wj, col=GY[9])
    save_part(wj, "rm_win_juliette_lit_2w", "window", "백대리석 쥘리에트 발코니 난간 점등 프렌치 창문(2x2)")

    # 7b. rm_win_pediment_day_2w.png (2x2 classical triangular-pediment noble window, unlit deep navy glass!)
    wp = new_arr(2, 2)
    # Triangular Classical Marble Pediment Hood (`x=4..27, y=1..8`)
    for x in range(4, 28):
        d = abs(x - 15.5)
        y_rake = 1 + int(d * 0.52)  # apex y=1 -> eaves y=7
        px(wp, x, y_rake, GY[25] if x <= 16 else GY[24])
        px(wp, x, y_rake + 1, PL[12] if x <= 16 else PL[8])
        for yt in range(y_rake + 2, 7):
            px(wp, x, yt, PL[6] if x > 16 else PL[10])
    # Gold apex stud + horizontal pediment cornice base (`y=7..8`)
    px(wp, 15, 1, GD[1]); px(wp, 16, 1, GD[0])
    px(wp, 15, 4, GD[1]); px(wp, 16, 4, TC[23])  # tiny gold tympanum boss
    hline(wp, 4, 27, 7, GY[25])
    hline(wp, 5, 26, 8, PL[1])

    # Fluted Marble Jamb Columns (`x=6..8` & `x=23..25`, `y=9..24`)
    for y in range(9, 25):
        px(wp, 6, y, GY[25]); px(wp, 7, y, PL[4] if 10 < y < 23 else PL[12]); px(wp, 8, y, PL[11])
        px(wp, 23, y, PL[10]); px(wp, 24, y, GY[15] if 10 < y < 23 else PL[6]); px(wp, 25, y, GY[12])
    rect(wp, 9, 9, 23, 25, GY[2])  # crisp dark slate sash frame

    # Calm Unlit Deep Slate-Navy Glass (`x=10..21, y=10..23`) + Top-Left Diagonal Sky Specular Glint!
    for y in range(10, 24):
        for x in range(10, 22):
            rx, ry = x - 10, y - 10
            if ry == 0:
                c = BL[1]
            elif (rx + ry in (2, 3, 4)) and rx <= 4 and ry <= 4:
                c = BL[7] if (rx + ry == 3) else BL[6]
            elif (rx - 6 + ry in (2, 3)) and 6 <= rx <= 9 and ry <= 3:
                c = BL[6]  # subtle secondary glint on right pane
            elif ry < 7:
                c = BL[3] if rx < 6 else BL[4]
            else:
                c = BL[2] if rx < 6 else BL[1]
            px(wp, x, y, c)

    # 6-pane crisp ivory marble muntins (`x=15..16`, `y=14`, `y=19`)
    vline(wp, 15, 9, 24, GY[25]); vline(wp, 16, 9, 24, PL[4])
    hline(wp, 10, 21, 14, GY[24]); hline(wp, 10, 21, 19, GY[24])

    # Projecting classical sill + twin corbels (`x=4..27, y=24..28`)
    hline(wp, 4, 27, 24, GY[25])
    hline(wp, 4, 27, 25, PL[10])
    hline(wp, 5, 26, 26, PL[1])
    for kx in (6, 23):
        rect(wp, kx, 26, kx + 3, 29, PL[7])
        vline(wp, kx, 26, 28, GY[24])
        vline(wj if False else wp, kx + 2, 26, 28, GY[11])
    add_wall_shadow(wp, col=GY[9])
    save_part(wp, "rm_win_pediment_day_2w", "window", "백대리석 삼각 페디먼트 주간 남색유리 귀족 창문(2x2)")

    # 7c. rm_win_rose_oculus_2w.png (2x2 ornate gold-and-stained-glass civic rose window!)
    wr = new_arr(2, 2)
    rcx, rcy = 15.5, 15.5
    # Subtle carved square spandrel corner brackets (`r` up to 13.0 in diagonals) + circular rose (`r <= 12.2`)
    for y in range(2, 30):
        for x in range(2, 30):
            dx = x - rcx
            dy = y - rcy
            r = math.hypot(dx, dy)
            adx, ady = abs(dx), abs(dy)
            if r <= 2.1:
                # Radiant golden center boss
                px(wr, x, y, GD[1] if (dx + dy < 0) else GD[0])
            elif r <= 8.5:
                # 8 radial gold/ivory stone tracery spokes (`0, 45, 90, 135` deg) + stained-glass petals
                on_hv = adx < 0.75 or ady < 0.75
                on_diag = abs(adx - ady) < 0.80 and r >= 3.0
                if on_hv or on_diag:
                    px(wr, x, y, GD[1] if (dx + dy < 0) else TC[23])
                elif r >= 7.5:
                    px(wr, x, y, BL[1])  # leaded outer glass cusp rim
                else:
                    # Alternate royal sapphire, celestial teal, and ruby stained-glass petals!
                    ang_idx = int(((math.degrees(math.atan2(dy, dx)) + 360.0) % 360.0) // 45.0)
                    if ang_idx % 2 == 0:
                        px(wr, x, y, BL[7] if (r < 4.5 and dx < 0 and dy < 0) else (BL[6] if r < 5.8 else BL[5]))
                    elif ang_idx in (1, 5):
                        px(wr, x, y, TL[1] if r < 5.8 else BL[4])
                    else:
                        px(wr, x, y, RD[14] if r < 5.8 else RD[9])
            elif r <= 9.8:
                # Gilded bronze & gold inner bezel ring
                px(wr, x, y, GD[1] if (dx + dy < -2) else (GD[0] if (dx + dy < 4) else TC[21]))
            elif r <= 12.2:
                # Sculpted white-marble outer archivolt molding
                if dx + dy < -3:
                    c = GY[25]
                elif dx + dy < 4:
                    c = PL[12] if dx < 0 else PL[10]
                else:
                    c = PL[4] if r < 11.2 else GY[12]
                px(wr, x, y, c)
            elif adx <= 11.5 and ady <= 11.5 and (adx >= 7.5 and ady >= 7.5):
                # Classical carved marble corner spandrel trefoils anchoring the circle cleanly!
                is_edge = adx >= 10.5 or ady >= 10.5
                if is_edge:
                    px(wr, x, y, GY[25] if (dx < 0 and dy < 0) else (PL[10] if dx < 0 else GY[14]))
                else:
                    px(wr, x, y, GD[1] if (int(adx) == 9 and int(ady) == 9) else PL[8])

    # 4 Cardinal Sculpted Keystones (`N, S, W, E`) with gold studs
    for kx0, ky0 in [(14, 2), (14, 28), (2, 14), (28, 14)]:
        rect(wr, kx0, ky0, kx0 + 4 if ky0 in (2, 28) else kx0 + 2, ky0 + 2 if ky0 in (2, 28) else ky0 + 4, GY[25])
    px(wr, 15, 3, GD[1]); px(wr, 16, 28, GD[0]); px(wr, 3, 15, GD[1]); px(wr, 28, 16, TC[23])
    add_wall_shadow(wr, col=GY[9])
    save_part(wr, "rm_win_rose_oculus_2w", "window", "백대리석 금장 스테인드글라스 시민 장미창(Rose Oculus, 2x2)")

    return catalog


# =============================================================================
# 4 DISTINCT ROYAL_MARBLE HOUSE ARCHETYPES (2-LAYER RPG MAKER)
# =============================================================================

def register_royal_marble_parts(compiler: LayeredBuildingCompiler, catalog: list[dict[str, Any]]) -> None:
    for entry in catalog:
        pid = entry["id"]
        fp = PARTS_OUT_DIR / entry["file"]
        compiler._register_part(pid, entry, fp)


def build_4_showcase_recipes() -> list[tuple[str, BuildingRecipe]]:
    """Construct the 4 distinct noble/civic house archetypes."""
    out: list[tuple[str, BuildingRecipe]] = []

    # -------------------------------------------------------------------------
    # HOUSE 01: `house_01_town_manor.png`
    # 8w x 8h 2-story classical noble townhouse with mansard oval dormers +
    # Juliette balcony windows + recessed marble center panel + marble doorway!
    # -------------------------------------------------------------------------
    st1: list[dict[str, Any]] = [
        # Mansard roof (8w) with symmetric twin oval dormers at x=2 and x=5
        {"part": "rm_roof_l", "x": 0, "y": 0},
        {"part": "rm_roof_mB", "x": 2, "y": 0},
        {"part": "rm_roof_mA", "x": 3, "y": 0},
        {"part": "rm_roof_mA", "x": 4, "y": 0},
        {"part": "rm_roof_mB", "x": 5, "y": 0},
        {"part": "rm_roof_r", "x": 6, "y": 0},
        # 2F Dressed Ivory Marble + Fluted Pilasters + Recessed Center Panels (`mB` at x=3,4)
        {"part": "rm_wall_marble2f_l", "x": 0, "y": 3},
        {"part": "rm_wall_marble2f_mA", "x": 1, "y": 3},
        {"part": "rm_wall_marble2f_mA", "x": 2, "y": 3},
        {"part": "rm_wall_marble2f_mB", "x": 3, "y": 3},
        {"part": "rm_wall_marble2f_mB", "x": 4, "y": 3},
        {"part": "rm_wall_marble2f_mA", "x": 5, "y": 3},
        {"part": "rm_wall_marble2f_mA", "x": 6, "y": 3},
        {"part": "rm_wall_marble2f_r", "x": 7, "y": 3},
        # 2F Lit Juliette Balcony French Windows
        {"part": "rm_win_juliette_lit_2w", "x": 1, "y": 3},
        {"part": "rm_win_juliette_lit_2w", "x": 5, "y": 3},
        # Gold-trimmed Dentil Cornice & Frieze Band
        {"macro": "band_span", "x": 0, "y": 5, "w": 8, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
        # 1F Rusticated Limestone/Granite Plinth Wall
        {"macro": "wall_span", "x": 0, "y": 6, "w": 8, "left": "rm_wall_rustic1f_l", "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"], "right": "rm_wall_rustic1f_r"},
        # 1F Central Marble Portico Doorway + Symmetric Noble Ashlar Lit Windows
        {"part": "rm_cavity_marble_2x2", "x": 3, "y": 6},
        {"part": "sl_win_ashlar_lit_2w", "x": 1, "y": 6},
        {"part": "sl_win_ashlar_lit_2w", "x": 5, "y": 6},
    ]
    r1 = BuildingRecipe(
        id="rm-house-01-town-manor",
        name="백대리석 2층 귀족 타운하우스 (8×8)",
        style="royal_marble",
        archetype="town_manor",
        mood="cozy_juliette",
        width=8,
        height=8,
        stamps=tuple(st1),
        door_events=(
            DoorEventSpec(
                x=3, y=6, w=2, h=2,
                cavity_part="rm_cavity_marble_2x2",
                door_strip="door_arch_iron_strip",
                door_closed_part="door_arch_iron_f0",
            ),
        ),
        door={"dx": 3, "dy": 7, "w": 2, "h": 1},
        tags=("royal_marble", "layered-2l", "town_manor"),
        params={"w": 8, "h": 8, "stories": 2},
    )
    out.append(("house_01_town_manor.png", r1))

    # -------------------------------------------------------------------------
    # HOUSE 02: `house_02_civic_library.png`
    # 12w x 10h Municipal Library / Town Hall (`凸` +1-tile forward central
    # 4w marble portico + triangular marble pediment + civic rose window +
    # royal golden dome cupola + marble doorway)!
    # -------------------------------------------------------------------------
    st2: list[dict[str, Any]] = [
        # Main 12w Mansard Roof (`y=1..3`) with symmetric oval dormers on side wings (`x=2` & `x=9`)
        {"part": "rm_roof_l", "x": 0, "y": 1},
        {"part": "rm_roof_mB", "x": 2, "y": 1},
        {"part": "rm_roof_mA", "x": 3, "y": 1},
        {"part": "rm_roof_mA", "x": 4, "y": 1},
        {"part": "rm_roof_mA", "x": 5, "y": 1},
        {"part": "rm_roof_mA", "x": 6, "y": 1},
        {"part": "rm_roof_mA", "x": 7, "y": 1},
        {"part": "rm_roof_mA", "x": 8, "y": 1},
        {"part": "rm_roof_mB", "x": 9, "y": 1},
        {"part": "rm_roof_r", "x": 10, "y": 1},
        # Royal Golden Dome Cupola crowning the central axis (`x=4..7, y=0..2`)
        {"part": "sl_crown_royal_dome", "x": 4, "y": 0},
        # Main 12w Wing Backing (`y=4..8`, ground=row 8 on side wings `x=0..3` & `x=8..11`) — mirror-symmetric `mB` at x=3 & x=8!
        {"part": "rm_wall_marble2f_l", "x": 0, "y": 4},
        {"part": "rm_wall_marble2f_mA", "x": 1, "y": 4},
        {"part": "rm_wall_marble2f_mA", "x": 2, "y": 4},
        {"part": "rm_wall_marble2f_mB", "x": 3, "y": 4},
        {"part": "rm_wall_marble2f_mA", "x": 4, "y": 4},
        {"part": "rm_wall_marble2f_mA", "x": 5, "y": 4},
        {"part": "rm_wall_marble2f_mA", "x": 6, "y": 4},
        {"part": "rm_wall_marble2f_mA", "x": 7, "y": 4},
        {"part": "rm_wall_marble2f_mB", "x": 8, "y": 4},
        {"part": "rm_wall_marble2f_mA", "x": 9, "y": 4},
        {"part": "rm_wall_marble2f_mA", "x": 10, "y": 4},
        {"part": "rm_wall_marble2f_r", "x": 11, "y": 4},
        {"part": "rm_win_pediment_day_2w", "x": 1, "y": 4},
        {"part": "rm_win_pediment_day_2w", "x": 9, "y": 4},
        {"macro": "band_span", "x": 0, "y": 6, "w": 12, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
        {"part": "rm_wall_rustic1f_l", "x": 0, "y": 7},
        {"part": "rm_wall_rustic1f_mA", "x": 1, "y": 7},
        {"part": "rm_wall_rustic1f_mA", "x": 2, "y": 7},
        {"part": "rm_wall_rustic1f_mB", "x": 3, "y": 7},
        {"part": "rm_wall_rustic1f_mA", "x": 4, "y": 7},
        {"part": "rm_wall_rustic1f_mA", "x": 5, "y": 7},
        {"part": "rm_wall_rustic1f_mA", "x": 6, "y": 7},
        {"part": "rm_wall_rustic1f_mA", "x": 7, "y": 7},
        {"part": "rm_wall_rustic1f_mB", "x": 8, "y": 7},
        {"part": "rm_wall_rustic1f_mA", "x": 9, "y": 7},
        {"part": "rm_wall_rustic1f_mA", "x": 10, "y": 7},
        {"part": "rm_wall_rustic1f_r", "x": 11, "y": 7},
        {"part": "sl_win_ashlar_day_2w", "x": 1, "y": 7},
        {"part": "sl_win_ashlar_day_2w", "x": 9, "y": 7},
        # Forward-Stepped (+1 tile south!) 4w Central Classical Pediment Portico (`x=4..7, y=3..9`, ground=row 9!)
        {"part": "rm_pediment_4w", "x": 4, "y": 3},
        {"macro": "wall_span", "x": 4, "y": 5, "w": 4, "left": "rm_wall_marble2f_l", "mids": ["rm_wall_marble2f_mA"], "right": "rm_wall_marble2f_r"},
        {"part": "rm_win_rose_oculus_2w", "x": 5, "y": 5},
        {"macro": "band_span", "x": 4, "y": 7, "w": 4, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
        {"macro": "wall_span", "x": 4, "y": 8, "w": 4, "left": "rm_wall_rustic1f_l", "mids": ["rm_wall_rustic1f_mA"], "right": "rm_wall_rustic1f_r"},
        {"part": "rm_cavity_marble_2x2", "x": 5, "y": 8},
    ]
    r2 = BuildingRecipe(
        id="rm-house-02-civic-library",
        name="백대리석 시립 도서관·시청사 (12×10)",
        style="royal_marble",
        archetype="civic_library",
        mood="civic_rose_dome",
        width=12,
        height=10,
        stamps=tuple(st2),
        door_events=(
            DoorEventSpec(
                x=5, y=8, w=2, h=2,
                cavity_part="rm_cavity_marble_2x2",
                door_strip="door_arch_iron_strip",
                door_closed_part="door_arch_iron_f0",
            ),
        ),
        door={"dx": 5, "dy": 9, "w": 2, "h": 1},
        tags=("royal_marble", "layered-2l", "civic_library"),
        params={"w": 12, "h": 10, "avant_corps": True, "dome": True},
    )
    out.append(("house_02_civic_library.png", r2))

    # -------------------------------------------------------------------------
    # HOUSE 03: `house_03_observatory_manor.png`
    # 11w x 10h Noble Manor with LEFT forward +2-tile projecting 50px curved
    # limestone observatory tower (`sl_tower_base_cylinder_slit_4x3` +
    # `sl_wall_cylinder_lancet_4w` + `sl_tower_conical_spire`) + hugging AO seam!
    # -------------------------------------------------------------------------
    st3: list[dict[str, Any]] = [
        # 1) Main 8w Hall (`x=3..10, y=0..7`, ground=row 7) — framed end walls preserved!
        {"part": "rm_roof_l", "x": 3, "y": 0},
        {"part": "rm_roof_mB", "x": 5, "y": 0},
        {"part": "rm_roof_mA", "x": 6, "y": 0},
        {"part": "rm_roof_mA", "x": 7, "y": 0},
        {"part": "rm_roof_mB", "x": 8, "y": 0},
        {"part": "rm_roof_r", "x": 9, "y": 0},
        {"part": "rm_wall_marble2f_l", "x": 3, "y": 3},
        {"part": "rm_wall_marble2f_mA", "x": 4, "y": 3},
        {"part": "rm_wall_marble2f_mA", "x": 5, "y": 3},
        {"part": "rm_wall_marble2f_mB", "x": 6, "y": 3},
        {"part": "rm_wall_marble2f_mB", "x": 7, "y": 3},
        {"part": "rm_wall_marble2f_mA", "x": 8, "y": 3},
        {"part": "rm_wall_marble2f_mA", "x": 9, "y": 3},
        {"part": "rm_wall_marble2f_r", "x": 10, "y": 3},
        # Visible main facade is x=4..10 -> symmetric Juliette French windows flanking carved marble center panels!
        {"part": "rm_win_juliette_lit_2w", "x": 4, "y": 3},
        {"part": "rm_win_juliette_lit_2w", "x": 8, "y": 3},
        {"macro": "band_span", "x": 3, "y": 5, "w": 8, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
        {"part": "rm_wall_rustic1f_l", "x": 3, "y": 6},
        {"part": "rm_wall_rustic1f_mA", "x": 4, "y": 6},
        {"part": "rm_wall_rustic1f_mB", "x": 5, "y": 6},
        {"part": "rm_wall_rustic1f_mA", "x": 6, "y": 6},
        {"part": "rm_wall_rustic1f_mA", "x": 7, "y": 6},
        {"part": "rm_wall_rustic1f_mB", "x": 8, "y": 6},
        {"part": "rm_wall_rustic1f_mA", "x": 9, "y": 6},
        {"part": "rm_wall_rustic1f_r", "x": 10, "y": 6},
        {"part": "rm_cavity_marble_2x2", "x": 6, "y": 6},
        {"part": "sl_win_balustrade_1w", "x": 4, "y": 6},
        {"part": "sl_win_balustrade_1w", "x": 9, "y": 6},
        # 2) Continuous 2px AO cast shadow hugging exact x=56 cylinder contour from spire eave (`y=3`) to plinth (`y=7`)!
        {"part": "ao_seam_right_1x6", "x": 3, "y": 1},
        {"part": "ao_seam_right_1x6", "x": 3, "y": 2},
        # 3) Left Forward +2-Tile Projecting 50px Curved Limestone Observatory Tower (`x=0..3, y=1..9`, ground=row 9!)
        {"part": "sl_tower_base_cylinder_slit_4x3", "x": 0, "y": 7},
        {"part": "sl_wall_cylinder_lancet_4w", "x": 0, "y": 5},
        {"part": "sl_tower_conical_spire", "x": 0, "y": 1},
    ]
    r3 = BuildingRecipe(
        id="rm-house-03-observatory-manor",
        name="백대리석 원통 천문탑 귀족 저택 (11×10)",
        style="royal_marble",
        archetype="observatory_manor",
        mood="observatory_lit",
        width=11,
        height=10,
        stamps=tuple(st3),
        door_events=(
            DoorEventSpec(
                x=6, y=6, w=2, h=2,
                cavity_part="rm_cavity_marble_2x2",
                door_strip="door_arch_iron_strip",
                door_closed_part="door_arch_iron_f0",
            ),
        ),
        door={"dx": 6, "dy": 7, "w": 2, "h": 1},
        tags=("royal_marble", "layered-2l", "observatory_manor", "projecting_tower_keep"),
        params={"w": 11, "h": 10, "tower_side": "left", "project_south": 2},
    )
    out.append(("house_03_observatory_manor.png", r3))

    # -------------------------------------------------------------------------
    # HOUSE 04: `house_04_courtyard_villa.png`
    # 12w x 10h Grand Palladian Cour d'Honneur Villa (`凹` Twin-Pavilion Plan:
    # recessed domed Corps de Logis `x=4..7` + forward-projecting West `x=0..3`
    # & East `x=8..11` Mansard Wings with twin 2F pedimented windows + 1F
    # rusticated arches/balustrades + dome + marble doorway)!
    # -------------------------------------------------------------------------
    st4: list[dict[str, Any]] = [
        # 1) Recessed Central Corps de Logis (`x=2..9` backing so inner wing edges have 0px grass slit; mirror-symmetric `mB` at x=4 & x=7!)
        {"macro": "ridge_span", "x": 2, "y": 1, "w": 8, "left": "rm_roof_l", "mids": ["rm_roof_mA"], "right": "rm_roof_r"},
        {"part": "sl_crown_royal_dome", "x": 4, "y": 0},
        {"part": "rm_wall_marble2f_mA", "x": 3, "y": 4},
        {"part": "rm_wall_marble2f_mB", "x": 4, "y": 4},
        {"part": "rm_wall_marble2f_mA", "x": 5, "y": 4},
        {"part": "rm_wall_marble2f_mA", "x": 6, "y": 4},
        {"part": "rm_wall_marble2f_mB", "x": 7, "y": 4},
        {"part": "rm_wall_marble2f_mA", "x": 8, "y": 4},
        {"part": "rm_win_juliette_lit_2w", "x": 5, "y": 4},
        {"macro": "band_span", "x": 3, "y": 6, "w": 6, "left": "rm_band_m", "mids": ["rm_band_m"], "right": "rm_band_m"},
        {"part": "rm_wall_rustic1f_mA", "x": 3, "y": 7},
        {"part": "rm_wall_rustic1f_mB", "x": 4, "y": 7},
        {"part": "rm_wall_rustic1f_mA", "x": 5, "y": 7},
        {"part": "rm_wall_rustic1f_mA", "x": 6, "y": 7},
        {"part": "rm_wall_rustic1f_mB", "x": 7, "y": 7},
        {"part": "rm_wall_rustic1f_mA", "x": 8, "y": 7},
        {"part": "rm_cavity_marble_2x2", "x": 5, "y": 7},
        # 2) Forward-Projecting (+1 tile south!) West Pavilion (`x=0..3, y=2..9`, ground=row 9!)
        {"part": "rm_roof_l", "x": 0, "y": 2},
        {"part": "rm_roof_r", "x": 2, "y": 2},
        {"macro": "wall_span", "x": 0, "y": 5, "w": 4, "left": "rm_wall_marble2f_l", "mids": ["rm_wall_marble2f_mA"], "right": "rm_wall_marble2f_r"},
        {"part": "rm_win_pediment_day_2w", "x": 1, "y": 5},
        {"macro": "band_span", "x": 0, "y": 7, "w": 4, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
        {"macro": "wall_span", "x": 0, "y": 8, "w": 4, "left": "rm_wall_rustic1f_l", "mids": ["rm_wall_rustic1f_mB"], "right": "rm_wall_rustic1f_r"},
        {"part": "sl_win_balustrade_1w", "x": 1, "y": 8},
        {"part": "sl_win_balustrade_1w", "x": 2, "y": 8},
        # 3) Forward-Projecting (+1 tile south!) East Pavilion (`x=8..11, y=2..9`, ground=row 9!)
        {"part": "rm_roof_l", "x": 8, "y": 2},
        {"part": "rm_roof_r", "x": 10, "y": 2},
        {"macro": "wall_span", "x": 8, "y": 5, "w": 4, "left": "rm_wall_marble2f_l", "mids": ["rm_wall_marble2f_mA"], "right": "rm_wall_marble2f_r"},
        {"part": "rm_win_pediment_day_2w", "x": 9, "y": 5},
        {"macro": "band_span", "x": 8, "y": 7, "w": 4, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
        {"macro": "wall_span", "x": 8, "y": 8, "w": 4, "left": "rm_wall_rustic1f_l", "mids": ["rm_wall_rustic1f_mB"], "right": "rm_wall_rustic1f_r"},
        {"part": "sl_win_balustrade_1w", "x": 9, "y": 8},
        {"part": "sl_win_balustrade_1w", "x": 10, "y": 8},
    ]
    r4 = BuildingRecipe(
        id="rm-house-04-courtyard-villa",
        name="백대리석 중정(Cour d'Honneur) 대별장 (12×10)",
        style="royal_marble",
        archetype="courtyard_villa",
        mood="noble_courtyard",
        width=12,
        height=10,
        stamps=tuple(st4),
        door_events=(
            DoorEventSpec(
                x=5, y=7, w=2, h=2,
                cavity_part="rm_cavity_marble_2x2",
                door_strip="door_arch_iron_strip",
                door_closed_part="door_arch_iron_f0",
            ),
        ),
        door={"dx": 5, "dy": 8, "w": 2, "h": 1},
        tags=("royal_marble", "layered-2l", "courtyard_villa"),
        params={"w": 12, "h": 10, "courtyard": True, "dome": True},
    )
    out.append(("house_04_courtyard_villa.png", r4))

    return out


def count_royal_marble_combinatorial_space() -> int:
    """Count exact valid combinatorial building variations generated by the `royal_marble` kit."""
    moods = ["juliette_lit", "pediment_day", "rose_civic", "lancet_noble", "ashlar_lit"]
    doors = ["rm_marble_arch_2x2", "sl_arch_2x2", "single_oak_1x2"]
    total = 0

    # 1. Town Manors (widths 6, 8, 10, 12; stories 1..2; band; dormer patterns; crowns)
    for w, stories, band, door, _mood, _wpat, top in itertools.product(
        [6, 8, 10, 12], [1, 2], [False, True], doors, moods, ["sym_2w", "mixed", "flank"], ["none", "dormer_pair", "dome", "chimney_pair"]
    ):
        if stories == 1 and band:
            continue
        if top in ("dome", "chimney_pair") and w < 8:
            continue
        dw = 1 if door == "single_oak_1x2" else 2
        if (w - dw) % 2 != 0:
            continue
        total += 1

    # 2. Civic Pediment Libraries / Halls (widths 10, 12, 14; pediment left/center/right; flush/stepped; crown)
    for w, gpos, _stepped, door, _mood, _top in itertools.product(
        [10, 12, 14], ["left", "center", "right"], [0, 1], doors[:2], moods, ["none", "dome", "chimney"]
    ):
        if w >= 10:
            total += 1

    # 3. Observatory Cylinder Tower Manors (main_w 8, 10; left/right; +1/+2 south; slit/door; mood)
    for _mw, _side, _proj, _tg, _door, _mood in itertools.product(
        [8, 10], ["left", "right"], [1, 2], ["slit", "door"], doors[:2], moods
    ):
        total += 1

    # 4. Cour d'Honneur Twin-Pavilion Villas (widths 12, 14; dome/none; 1F balustrade/lancet; mood)
    for _w, _top, _win1f, _door, _mood in itertools.product(
        [12, 14], ["dome", "none"], ["balustrade_pair", "lancet_pair", "ashlar_day"], doors[:2], moods
    ):
        total += 1

    return total


# =============================================================================
# SHOWCASE RENDERS, ANIMATED GIF & QA CONTACT SHEETS
# =============================================================================

def verify_assembled_building_palette(im: Image.Image, label: str, pal: LoadedPalette) -> int:
    """Verify compiled building (before grass/hero backdrop) has 0 palette/alpha/#000000 violations."""
    arr = np.asarray(im.convert("RGBA"))
    alpha = arr[:, :, 3]
    av = int(((alpha != 0) & (alpha != 255)).sum())
    if av > 0:
        raise AssertionError(f"{label}: alpha violations={av}")
    mask = alpha == 255
    rgb = arr[:, :, :3][mask]
    pb = int(((rgb[:, 0] == 0) & (rgb[:, 1] == 0) & (rgb[:, 2] == 0)).sum())
    if pb > 0:
        raise AssertionError(f"{label}: pure #000000 pixels={pb}")
    pv = 0
    for col in set(map(tuple, rgb.tolist())):
        if col not in pal.allowed_rgb:
            pv += 1
    if pv > 0:
        raise AssertionError(f"{label}: palette violations={pv}")
    return 0


def render_house_on_grass(
    building_im: Image.Image,
    door_ev: DoorEventSpec,
    grass_tile: Image.Image,
    hero_im: Image.Image,
    *,
    pad_x: int = 1,
    pad_top: int = 1,
    pad_bot: int = 2,
    door_overlay: Image.Image | None = None,
) -> Image.Image:
    """Render compiled 2-layer building + door event + 24x32 hero onto tiled Beodeul grass."""
    bw_t = building_im.width // TILE_SIZE
    bh_t = building_im.height // TILE_SIZE
    sw_t = bw_t + pad_x * 2
    sh_t = bh_t + pad_top + pad_bot

    scene = Image.new("RGBA", (sw_t * TILE_SIZE, sh_t * TILE_SIZE), (0, 0, 0, 255))
    for gy in range(sh_t):
        for gx in range(sw_t):
            scene.paste(grass_tile, (gx * TILE_SIZE, gy * TILE_SIZE))

    bx_px = pad_x * TILE_SIZE
    by_px = pad_top * TILE_SIZE
    scene.alpha_composite(building_im, (bx_px, by_px))

    if door_overlay is not None:
        scene.alpha_composite(
            door_overlay,
            (bx_px + door_ev.x * TILE_SIZE, by_px + door_ev.y * TILE_SIZE),
        )

    # Place 24x32 hero centered right in front of the doorway threshold!
    door_px_x = bx_px + door_ev.x * TILE_SIZE
    door_px_bot = by_px + (door_ev.y + door_ev.h) * TILE_SIZE
    hero_x = door_px_x + (door_ev.w * TILE_SIZE - hero_im.width) // 2
    hero_y = door_px_bot + 1  # stands cleanly on grass 1px south of threshold (never hides door swing!)
    scene.alpha_composite(hero_im, (hero_x, hero_y))
    return scene


def build_anim_gif(
    comp: CompiledLayeredBuilding,
    compiler: LayeredBuildingCompiler,
    grass_tile: Image.Image,
    hero_im: Image.Image,
    out_path: Path,
) -> None:
    """Create 2x nearest-neighbor animated GIF of `house_02_civic_library` 4-frame door swing."""
    dev = comp.recipe.door_events[0]
    strip = compiler.load_door_strip(dev.door_strip)
    fw = dev.w * TILE_SIZE
    fh = dev.h * TILE_SIZE
    door_frames = [strip.crop((i * fw, 0, (i + 1) * fw, fh)) for i in range(dev.frames)]

    seq = [0, 1, 2, 3, 2, 1]
    durations = [560, 130, 130, 650, 130, 130]
    frames_2x: list[Image.Image] = []

    for fi in seq:
        sc = render_house_on_grass(
            comp.cavity_image,
            dev,
            grass_tile,
            hero_im,
            door_overlay=door_frames[fi],
        )
        sc_2x = sc.resize((sc.width * 2, sc.height * 2), Image.Resampling.NEAREST).convert("RGB")
        p_im = sc_2x.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        frames_2x.append(p_im)

    frames_2x[0].save(
        out_path,
        save_all=True,
        append_images=frames_2x[1:],
        duration=durations,
        loop=0,
        optimize=False,
    )


def _load_font(size: int = 13) -> ImageFont.ImageFont:
    for candidate in (
        "/home/main/.local/share/fonts/NanumBarunGothicBold.ttf",
        "/home/main/.local/share/fonts/NanumSquareRoundB.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ):
        if Path(candidate).is_file():
            return ImageFont.truetype(candidate, size=size)
    return ImageFont.load_default()


def build_walls_parts_qa_sheet(out_path: Path) -> None:
    """3x zoomed QA contact sheet of all 20 custom `royal_marble` parts + assembled wall/window preview."""
    zoom = 3
    bg_col = (26, 29, 38, 255)
    card_col = (38, 42, 54, 255)
    chk_a = (52, 57, 72, 255)
    chk_b = (64, 70, 88, 255)
    font_t = _load_font(15)
    font_s = _load_font(11)

    groups: list[tuple[str, list[str]]] = [
        ("2F Dressed Ivory Marble & Fluted Pilasters + Cornice Band", [
            "rm_wall_marble2f_l", "rm_wall_marble2f_mA", "rm_wall_marble2f_mB", "rm_wall_marble2f_r",
            "rm_band_l", "rm_band_m", "rm_band_r",
        ]),
        ("1F Rusticated Banded Limestone/Granite + Marble Portico Cavity", [
            "rm_wall_rustic1f_l", "rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB", "rm_wall_rustic1f_r",
            "rm_cavity_marble_2x2",
        ]),
        ("French Mansard Slate/Teal-Trimmed Roof + Oval Dormer + Classical Pediment", [
            "rm_roof_l", "rm_roof_mA", "rm_roof_mB", "rm_roof_r", "rm_pediment_4w",
        ]),
        ("3 Custom Modular Windows (Raw Transparent + Mounted on Ivory Marble 2F Swatch)", [
            "rm_win_juliette_lit_2w", "rm_win_pediment_day_2w", "rm_win_rose_oculus_2w",
        ]),
    ]

    sheet_w = 1280
    sheet_h = 890
    sheet = Image.new("RGBA", (sheet_w, sheet_h), bg_col)
    draw = ImageDraw.Draw(sheet)
    draw.text((24, 16), "ROYAL MARBLE (백대리석 · 귀족 저택/도서관) — 3x Modular Parts & Ivory Wall Contrast QA (pv=0, av=0, #000=0)", fill=(244, 221, 204, 255), font=font_t)

    # Pre-build a 2x2 ivory marble wall swatch for mounting the 3 custom windows!
    wall_mA = Image.open(PARTS_OUT_DIR / "rm_wall_marble2f_mA.png").convert("RGBA")
    wall_swatch_2x2 = Image.new("RGBA", (32, 32), TR)
    wall_swatch_2x2.paste(wall_mA, (0, 0))
    wall_swatch_2x2.paste(wall_mA, (16, 0))

    r_mA = Image.open(PARTS_OUT_DIR / "rm_roof_mA.png").convert("RGBA")
    r_mB = Image.open(PARTS_OUT_DIR / "rm_roof_mB.png").convert("RGBA")
    b_m = Image.open(PARTS_OUT_DIR / "rm_band_m.png").convert("RGBA")
    w2_B = Image.open(PARTS_OUT_DIR / "rm_wall_marble2f_mB.png").convert("RGBA")
    w1_A = Image.open(PARTS_OUT_DIR / "rm_wall_rustic1f_mA.png").convert("RGBA")
    w1_B = Image.open(PARTS_OUT_DIR / "rm_wall_rustic1f_mB.png").convert("RGBA")
    seam_swatch = Image.new("RGBA", (64, 128), TR)
    for ix in range(4):
        seam_swatch.alpha_composite(r_mB if ix == 1 else r_mA, (ix * 16, 0))
        seam_swatch.alpha_composite(w2_B if ix % 2 == 1 else wall_mA, (ix * 16, 48))
        seam_swatch.alpha_composite(b_m, (ix * 16, 80))
        seam_swatch.alpha_composite(w1_B if ix % 2 == 1 else w1_A, (ix * 16, 96))

    y_cur = 50
    for g_idx, (g_title, pids) in enumerate(groups):
        draw.text((24, y_cur), g_title, fill=(240, 223, 151, 255), font=font_t)
        y_cur += 24
        x_cur = 24
        row_max_h = 0

        items_to_draw: list[tuple[str, Image.Image]] = []
        for pid in pids:
            im = Image.open(PARTS_OUT_DIR / f"{pid}.png").convert("RGBA")
            items_to_draw.append((pid.replace("rm_", ""), im))
            if g_idx == 3:
                mounted = wall_swatch_2x2.copy()
                mounted.alpha_composite(im, (0, 0))
                items_to_draw.append((f"{pid.replace('rm_', '')} [on marble]", mounted))

        for label, im in items_to_draw:
            zw, zh = im.width * zoom, im.height * zoom
            card_w = max(zw + 16, len(label) * 7 + 16)
            card_h = zh + 34
            draw.rounded_rectangle((x_cur, y_cur, x_cur + card_w, y_cur + card_h), radius=6, fill=card_col, outline=(82, 90, 112, 255))

            px0 = x_cur + (card_w - zw) // 2
            py0 = y_cur + 8
            # Checkerboard behind part to verify binary alpha & 1px drop shadow
            for cy in range(0, zh, 6):
                for cx in range(0, zw, 6):
                    cc = chk_a if ((cx // 6 + cy // 6) % 2 == 0) else chk_b
                    draw.rectangle((px0 + cx, py0 + cy, min(px0 + zw, px0 + cx + 6), min(py0 + zh, py0 + cy + 6)), fill=cc)

            z_im = im.resize((zw, zh), Image.Resampling.NEAREST)
            sheet.alpha_composite(z_im, (px0, py0))
            draw.text((x_cur + 6, py0 + zh + 6), label, fill=(222, 224, 221, 255), font=font_s)

            x_cur += card_w + 12
            row_max_h = max(row_max_h, card_h)

        y_cur += row_max_h + 18

    # Paste 3x Seamless Vertical Facade Stack Swatch cleanly on top-right (`x=1016, y=56`)
    sw_z = seam_swatch.resize((seam_swatch.width * zoom, seam_swatch.height * zoom), Image.Resampling.NEAREST)
    sx0, sy0 = 1024, 56
    draw.rounded_rectangle((sx0 - 12, sy0 - 10, sx0 + sw_z.width + 12, sy0 + sw_z.height + 34), radius=8, fill=card_col, outline=(240, 223, 151, 255))
    sheet.alpha_composite(sw_z, (sx0, sy0))
    draw.text((sx0 + 6, sy0 + sw_z.height + 8), "Seamless 4w Stack (3x)", fill=(240, 223, 151, 255), font=font_s)

    sheet.save(out_path)


def build_houses_showcase_qa(
    house_scenes: list[tuple[str, str, Image.Image]],
    out_path: Path,
) -> None:
    """2x2 grid contact sheet (at crisp 2x nearest-neighbor zoom) of all 4 assembled houses."""
    zoom = 2
    bg_col = (24, 28, 36, 255)
    card_col = (35, 41, 52, 255)
    font_t = _load_font(16)
    font_s = _load_font(13)

    scaled = [
        (fname, title, sc.resize((sc.width * zoom, sc.height * zoom), Image.Resampling.NEAREST))
        for fname, title, sc in house_scenes
    ]
    cell_w = max(im.width for _, _, im in scaled) + 36
    cell_h = max(im.height for _, _, im in scaled) + 52

    sheet_w = cell_w * 2 + 48
    sheet_h = cell_h * 2 + 78
    sheet = Image.new("RGBA", (sheet_w, sheet_h), bg_col)
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (20, 16),
        "ROYAL MARBLE (백대리석 · 귀족 저택/도서관) — 4 Modular 2-Layer Archetypes Showcase (2x Zoom, 24x32 Hero)",
        fill=(244, 221, 204, 255),
        font=font_t,
    )

    for idx, (fname, title, z_im) in enumerate(scaled):
        col = idx % 2
        row = idx // 2
        cx = 18 + col * (cell_w + 12)
        cy = 52 + row * (cell_h + 12)
        draw.rounded_rectangle((cx, cy, cx + cell_w, cy + cell_h), radius=8, fill=card_col, outline=(88, 98, 120, 255))
        ix = cx + (cell_w - z_im.width) // 2
        iy = cy + 12
        sheet.alpha_composite(z_im, (ix, iy))
        draw.text((cx + 12, cy + cell_h - 28), f"{fname}  —  {title}", fill=(240, 223, 151, 255), font=font_s)

    sheet.save(out_path)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PARTS_OUT_DIR.mkdir(parents=True, exist_ok=True)

    pal = load_palette(PALETTE_PATH)
    part_catalog = author_royal_marble_parts(pal)
    assert len(part_catalog) == 20, f"Expected 20 custom parts, got {len(part_catalog)}"

    compiler = LayeredBuildingCompiler(KIT_PATH)
    register_royal_marble_parts(compiler, part_catalog)

    grass_tile = Image.open(GRASS_TILE_PATH).convert("RGBA")
    hero_im = Image.open(HERO_SPRITE_PATH).convert("RGBA")

    atlas = LayeredTileAtlas()
    recipes = build_4_showcase_recipes()

    houses_manifest: list[dict[str, Any]] = []
    house_scenes: list[tuple[str, str, Image.Image]] = []
    compiled_by_file: dict[str, CompiledLayeredBuilding] = {}
    overlap_errors_total = 0
    pv_errors_total = 0

    for fname, recipe in recipes:
        ov_errs = compiler.verify_no_opening_overlap(recipe)
        overlap_errors_total += len(ov_errs)
        if ov_errs:
            raise AssertionError(f"Opening overlap in {fname}: {ov_errs}")

        comp = compiler.compile_recipe(recipe, atlas, render_images=True, check_openings=True)
        if comp.pixel_diff_vs_flat != 0:
            raise AssertionError(f"{fname}: 2-layer vs flat pixel diff = {comp.pixel_diff_vs_flat} (must be 0)")

        pv_errors_total += verify_assembled_building_palette(comp.cavity_image, f"{fname}:cavity", pal)
        pv_errors_total += verify_assembled_building_palette(comp.closed_door_image, f"{fname}:closed", pal)

        scene_im = render_house_on_grass(
            comp.closed_door_image,
            recipe.door_events[0],
            grass_tile,
            hero_im,
        )
        out_house_path = OUT_DIR / fname
        scene_im.save(out_house_path)

        compiled_by_file[fname] = comp
        house_scenes.append((fname, recipe.name, scene_im))
        houses_manifest.append({
            "id": recipe.id,
            "file": fname,
            "name": recipe.name,
            "archetype": recipe.archetype,
            "gridWidth": recipe.width,
            "gridHeight": recipe.height,
            "sceneWidthPx": scene_im.width,
            "sceneHeightPx": scene_im.height,
            "lowerOnlyCells": comp.lower_only_cells,
            "upperOnlyCells": comp.upper_only_cells,
            "dualLayerCells": comp.dual_layer_cells,
            "fallbackCompositeCells": comp.fallback_composite_cells,
            "pixelDiffVsFlat": comp.pixel_diff_vs_flat,
            "doorEvent": {
                "x": recipe.door_events[0].x,
                "y": recipe.door_events[0].y,
                "w": recipe.door_events[0].w,
                "h": recipe.door_events[0].h,
                "cavityPart": recipe.door_events[0].cavity_part,
                "doorStrip": recipe.door_events[0].door_strip,
                "frames": recipe.door_events[0].frames,
            },
        })

    # Animated 2x GIF of house_02_civic_library
    build_anim_gif(
        compiled_by_file["house_02_civic_library.png"],
        compiler,
        grass_tile,
        hero_im,
        OUT_DIR / "anim_house_02.gif",
    )

    # QA Contact Sheets
    build_walls_parts_qa_sheet(OUT_DIR / "walls_parts_qa.png")
    build_houses_showcase_qa(house_scenes, OUT_DIR / "houses_showcase_qa.png")

    est_sets = count_royal_marble_combinatorial_space()
    manifest = {
        "style": "royal_marble",
        "title": "백대리석 · 귀족 저택/도서관",
        "palette": "harness/building-gen/palettes/beodeul-city.json",
        "partsCount": len(part_catalog),
        "unique2LayerTilesFor4Houses": atlas.total_tiles,
        "estimatedCombinatorialSets": est_sets,
        "pvErrors": pv_errors_total,
        "overlapErrors": overlap_errors_total,
        "parts": part_catalog,
        "houses": houses_manifest,
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(json.dumps({
        "status": "ok",
        "style": manifest["style"],
        "partsCount": manifest["partsCount"],
        "unique2LayerTilesFor4Houses": manifest["unique2LayerTilesFor4Houses"],
        "estimatedCombinatorialSets": manifest["estimatedCombinatorialSets"],
        "pvErrors": manifest["pvErrors"],
        "overlapErrors": manifest["overlapErrors"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
