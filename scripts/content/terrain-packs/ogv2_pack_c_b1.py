#!/usr/bin/env python3
"""OGv2 Pack C Batch 1 — 4 Urban & Masonry 3/4 Elevation Cliff, Retaining Wall & Stair Sets.

Pure 1-Pass `object-gen-v2` Carbon Medium procedural pixel-art generator targeting
`harness/object-gen-v2/palettes/fable-city.json` (`pv=0, av=0, black=0`, 16x16 opaque RGBA).

Remakes Pack C Batch 1 (4 × 16 = 64 tiles):
1. `urban-retaining`: Modern poured-concrete terrace retaining wall — calm concrete top-rim
   with beveled precast parapet curb, 32px vertical architectural board-formed concrete wall
   with chamfered panel seams, recessed tie-rod bolt dimples, weep drain pipe holes + damp
   mineral/moss streaks, projecting base plinth, and crisp concrete steps with beveled cheek walls.
2. `overpass-embankment`: Subway / elevated-rail reinforced steel-and-concrete embankment —
   calm tarmac deck with riveted I-beam steel coping rim & bolted corner gussets, 32px vertical
   facade with reinforced concrete pilasters, riveted steel girder braces, expansion joints,
   seismic base shoes, and industrial diamond-plate metal-edged concrete stairs.
3. `castle-rampart`: Medieval dressed-stone castle bastion elevation — calm flagstone courtyard
   plateau with beveled limestone coping & corner quoins, 32px vertical staggered ashlar stone
   rampart with corbelled cornice, individually beveled stone blocks, recessed mortar shadows,
   crevice moss clusters, and carved medieval stone steps with chunky stone balustrades.
4. `seawall-quay`: Coastal harbor concrete & granite seawall — calm salt-weathered dock concrete
   top-rim with granite coping & corner mooring bollards, 32px vertical cyclopean fitted granite
   seawall with aged bronze mooring ring, realistic greenish tidal algae / high-tide damp stain
   band along the lower half, and wet algae-slicked stone pier steps.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Callable

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_ROOT = ROOT / "tiledata" / "modern-city" / "global2000" / "terrain_packs" / "pack_c_cliffs"
PREVIEW_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/"
    "scratch/terrain_packs_vqa/carbon_pack_bcd/pack_c"
)

T = 16
RGBA = tuple[int, int, int, int]

CLIFF_TILE_NAMES: tuple[str, ...] = (
    "rim_nw", "rim_n", "rim_ne", "rim_w", "rim_e", "rim_sw", "rim_s", "rim_se",
    "face_top_l", "face_top_m", "face_top_r",
    "face_bot_l", "face_bot_m", "face_bot_r",
    "stair_top", "stair_bot",
)

BATCH_1_SLUGS: tuple[str, ...] = (
    "urban-retaining",
    "overpass-embankment",
    "castle-rampart",
    "seawall-quay",
)


def _load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        out[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return out


R = _load_ramps()


def rc(name: str, idx: int) -> RGBA:
    ramp = R[name]
    return ramp[max(0, min(len(ramp) - 1, idx))]


def h2(x: int, y: int, seed: int = 0) -> int:
    """Deterministic 2D hash returning 0..255."""
    v = ((x * 374761393) + (y * 668265263) + (seed * 1442695041)) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


def ph2(x: int, y: int, seed: int = 0) -> int:
    """16x16-periodic deterministic 2D hash for seamless tile interiors."""
    return h2(x & 15, y & 15, seed)


class Tile16:
    """Opaque 16x16 palette-locked pixel canvas."""

    def __init__(self, fill: RGBA) -> None:
        self.px: list[list[RGBA]] = [[fill for _ in range(T)] for _ in range(T)]

    def p(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < T and 0 <= y < T:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> RGBA:
        return self.px[y][x]

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        xa = max(0, x0)
        xb = min(T, x1)
        ya = max(0, y0)
        yb = min(T, y1)
        for y in range(ya, yb):
            row = self.px[y]
            for x in range(xa, xb):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        self.rect(x0, y, x1, y + 1, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        self.rect(x, y0, x + 1, y1, c)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (T, T))
        flat: list[RGBA] = [c for row in self.px for c in row]
        im.putdata(flat)
        return im


# ---------------------------------------------------------------------------
# Shared Seamless Parapet Rim Helper
# ---------------------------------------------------------------------------

def _build_rim_tiles(
    floor_fn: Callable[[int, int], RGBA],
    floor_ao_fn: Callable[[int, int], RGBA],
    draw_n_curb: Callable[[Tile16, int, int], None],
    draw_s_curb: Callable[[Tile16, int, int], None],
    draw_w_curb: Callable[[Tile16, int, int], None],
    draw_e_curb: Callable[[Tile16, int, int], None],
    draw_corner: Callable[[Tile16, str], None],
) -> dict[str, Tile16]:
    """Construct all 8 top-rim tiles with seamless inner plateau & mitered corners."""
    out: dict[str, Tile16] = {}
    for suffix in ("nw", "n", "ne", "w", "e", "sw", "s", "se"):
        t = Tile16(rc("concrete", 4))
        has_n = "n" in suffix
        has_s = "s" in suffix
        has_w = "w" in suffix
        has_e = "e" in suffix

        # 1) Base walkable plateau texture (periodic 16x16)
        for y in range(T):
            for x in range(T):
                t.p(x, y, floor_fn(x, y))

        # 2) Subtle 1px top-left ambient shadow cast onto plateau floor by N and W curbs
        if has_n:
            x0 = 5 if has_w else 0
            x1 = 11 if has_e else T
            for x in range(x0, x1):
                t.p(x, 5, floor_ao_fn(x, 5))
        if has_w:
            y0 = 5 if has_n else 0
            y1 = 11 if has_s else T
            for y in range(y0, y1):
                t.p(5, y, floor_ao_fn(5, y))

        # 3) Straight curb arms (stopping cleanly outside 5x5 corner blocks)
        if has_n:
            draw_n_curb(t, 5 if has_w else 0, 11 if has_e else T)
        if has_s:
            draw_s_curb(t, 5 if has_w else 0, 11 if has_e else T)
        if has_w:
            draw_w_curb(t, 5 if has_n else 0, 11 if has_s else T)
        if has_e:
            draw_e_curb(t, 5 if has_n else 0, 11 if has_s else T)

        # 4) Sculpted 5x5 architectural corner piers / quoins / gussets / bollards
        if len(suffix) == 2:
            draw_corner(t, suffix)

        out[f"rim_{suffix}"] = t
    return out


# ===========================================================================
# 1. URBAN-RETAINING — Modern Poured-Concrete Terrace Retaining Wall
# ===========================================================================

def _urban_floor(x: int, y: int) -> RGBA:
    """Calm brushed concrete terrace floor with subtle 8x8 control-joint score lines."""
    lx, ly = x & 15, y & 15
    if lx == 7 or ly == 7:
        return rc("lane", 2) if ((lx + ly) & 1) == 0 else rc("lane", 3)
    if lx == 8 and ly != 7:
        return rc("lane", 5) if ph2(x, y, 11) < 150 else rc("lane", 4)
    if ly == 8 and lx != 7:
        return rc("lane", 5) if ph2(x, y, 13) < 150 else rc("lane", 4)
    n = ph2(x, y, 17)
    if n < 38:
        return rc("lane", 3)
    if n < 82:
        return rc("concrete", 4)
    if n > 224:
        return rc("lane", 5)
    return rc("lane", 4)


def _urban_floor_ao(x: int, y: int) -> RGBA:
    return rc("lane", 1) if ((x + y) & 1) == 0 else rc("lane", 2)


def build_urban_retaining() -> dict[str, Tile16]:
    c_out = rc("pavement", 1)
    c_deep = rc("pavement", 0)
    c_sh = rc("pavement", 2)
    c_mid = rc("pavement", 3)
    c_face = rc("concrete", 3)
    c_top = rc("concrete", 4)
    c_hi = rc("concrete", 5)
    c_spec = rc("concrete", 6)

    def n_curb(t: Tile16, x0: int, x1: int) -> None:
        for x in range(x0, x1):
            joint = (x in (7, 15))
            t.p(x, 0, c_out)
            t.p(x, 1, c_mid if joint else (c_spec if x % 8 == 0 else c_hi))
            t.p(x, 2, c_sh if joint else (c_hi if ph2(x, 2, 31) < 90 else c_top))
            t.p(x, 3, c_sh if joint else (c_top if ph2(x, 3, 37) < 170 else c_face))
            t.p(x, 4, c_sh)

    def s_curb(t: Tile16, x0: int, x1: int) -> None:
        for x in range(x0, x1):
            joint = (x in (7, 15))
            t.p(x, 11, rc("lane", 2))
            t.p(x, 12, c_mid if joint else (c_spec if x % 8 == 0 else c_hi))
            t.p(x, 13, c_sh if joint else (c_hi if ph2(x, 13, 41) < 110 else c_top))
            t.p(x, 14, c_sh if joint else c_top)
            t.p(x, 15, c_out if joint else c_mid)

    def w_curb(t: Tile16, y0: int, y1: int) -> None:
        for y in range(y0, y1):
            joint = (y in (7, 15))
            t.p(0, y, c_out)
            t.p(1, y, c_mid if joint else (c_spec if y % 8 == 0 else c_hi))
            t.p(2, y, c_sh if joint else (c_hi if ph2(2, y, 43) < 100 else c_top))
            t.p(3, y, c_sh if joint else c_top)
            t.p(4, y, c_sh)

    def e_curb(t: Tile16, y0: int, y1: int) -> None:
        for y in range(y0, y1):
            joint = (y in (7, 15))
            t.p(11, y, rc("lane", 2))
            t.p(12, y, c_mid if joint else c_hi)
            t.p(13, y, c_sh if joint else c_top)
            t.p(14, y, c_sh if joint else c_face)
            t.p(15, y, c_out)

    def corner(t: Tile16, kind: str) -> None:
        # 5x5 chamfered precast concrete corner pier cap
        bx = 0 if "w" in kind else 11
        by = 0 if "n" in kind else 11
        t.rect(bx, by, bx + 5, by + 5, c_top)
        if "w" in kind:
            t.vline(bx, by, by + 5, c_out)
            t.vline(bx + 1, by + 1, by + 4, c_spec)
        else:
            t.vline(bx, by, by + 5, c_mid)
            t.vline(bx + 4, by, by + 5, c_out)
        if "n" in kind:
            t.hline(bx, bx + 5, by, c_out)
            t.hline(bx + 1, bx + 4, by + 1, c_spec)
        else:
            t.hline(bx, bx + 5, by, c_mid)
            t.hline(bx + 1, bx + 4, by + 1, c_hi)
            t.hline(bx, bx + 5, by + 4, c_mid)
        # Inner pier bevel & tie bolt dot
        t.p(bx + 2, by + 2, c_hi)
        t.p(bx + 3, by + 3, c_face)
        if kind == "nw":
            t.p(4, 4, c_sh)
        elif kind == "ne":
            t.p(11, 4, c_sh)
            t.p(15, 0, c_out)
        elif kind == "sw":
            t.p(4, 11, c_sh)
            t.p(0, 15, c_out)
        elif kind == "se":
            t.p(11, 11, c_mid)
            t.p(15, 15, c_out)

    out = _build_rim_tiles(
        _urban_floor, _urban_floor_ao, n_curb, s_curb, w_curb, e_curb, corner
    )

    # 2) 32px Architectural Board-Formed Concrete Retaining Wall (face_top/bot_l/m/r)
    for row_idx, rname in enumerate(("top", "bot")):
        for side in ("l", "m", "r"):
            t = Tile16(c_face)
            for y in range(T):
                gy = row_idx * T + y
                for x in range(T):
                    # Overhanging precast concrete cornice & drip shadow (gy 0..2)
                    if gy == 0:
                        col = c_sh if x in (7, 15) else (c_hi if x % 8 == 1 else c_top)
                    elif gy == 1:
                        col = rc("concrete", 1)
                    elif gy == 2:
                        col = c_sh if (x % 4 != 0) else rc("concrete", 2)
                    # Projecting concrete toe-plinth & ground contact (gy 27..31)
                    elif gy == 27:
                        col = c_top if x not in (7, 15) else c_mid
                    elif gy == 28:
                        col = c_face if h2(x, gy, 51) < 140 else c_mid
                    elif gy == 29:
                        col = rc("moss", 1) if h2(x, gy, 53) < 48 else c_sh
                    elif gy == 30:
                        col = rc("moss", 0) if h2(x, gy, 59) < 62 else c_out
                    elif gy == 31:
                        col = c_deep
                    else:
                        # Board-formed architectural concrete bays (8px wide x 9px lifts)
                        v_seam = (x in (7, 15))
                        v_catch = (x in (0, 8))
                        h_seam = (gy in (11, 20))
                        h_catch = (gy in (12, 21))
                        if v_seam or h_seam:
                            col = c_out if (v_seam and h_seam) else c_sh
                        elif v_catch and not h_seam:
                            col = c_top if gy < 20 else c_face
                        elif h_catch:
                            col = c_top if gy == 12 else c_face
                        else:
                            # Subtle horizontal wood-formwork grain + vertical ambient falloff
                            grain = h2(x // 2, gy, 71)
                            if gy < 11:
                                col = c_top if grain < 55 else (c_face if grain < 195 else rc("lane", 2))
                            elif gy < 20:
                                col = c_face if grain < 145 else (c_mid if grain < 220 else rc("concrete", 2))
                            else:
                                col = c_mid if grain < 130 else (rc("concrete", 2) if grain < 210 else c_sh)
                    t.p(x, y, col)

            # Recessed snap-tie form cone dimples inside panels
            tie_ys = (6,) if row_idx == 0 else (0, 7)  # gy = 6, 16, 23
            tie_xs = (2, 5, 10, 13)
            for ty in tie_ys:
                for tx in tie_xs:
                    if (side == "l" and tx < 4) or (side == "r" and tx > 11):
                        continue
                    t.p(tx, ty, c_out)
                    if ty + 1 < T and (row_idx == 0 or ty + 1 < 11):
                        t.p(tx, ty + 1, c_hi if row_idx == 0 else c_top)
                    # Subtle mineral/rust streak under lower tie holes
                    if row_idx == 1 and ty == 0 and tx in (5, 10):
                        t.p(tx, 1, rc("stone", 2))
                        t.p(tx, 2, c_mid)

            # Weep drain pipe holes + realistic damp mineral/moss drip streaks on face_bot
            if row_idx == 1:
                weep_xs = [11] if side == "l" else ([3] if side == "r" else [3, 11])
                for wx in weep_xs:
                    # Circular PVC/steel drain collar at y=8..9 (gy=24..25)
                    t.p(wx, 8, rc("steel", 4))
                    t.p(wx + 1, 8, rc("steel", 3))
                    t.p(wx, 9, rc("kuro", 1))
                    t.p(wx + 1, 9, rc("kuro", 2))
                    # Damp mineral & moss stain fanning down onto plinth
                    t.p(wx, 10, rc("moss", 2))
                    t.p(wx + 1, 10, c_out)
                    t.p(wx, 11, rc("moss", 1))
                    t.p(wx + 1, 11, c_sh)
                    t.p(wx - 1, 12, c_sh)
                    t.p(wx, 12, rc("moss", 1))
                    t.p(wx + 1, 12, c_out)
                    t.p(wx, 13, rc("moss", 0))
                    t.p(wx + 1, 13, c_out)

            # Left / Right chamfered end buttress pilasters
            if side == "l":
                for y in range(T):
                    gy = row_idx * T + y
                    if gy == 31:
                        t.hline(0, 4, y, c_deep)
                        continue
                    t.p(0, y, c_out if gy > 0 else rc("concrete", 1))
                    t.p(1, y, c_spec if gy == 0 else (c_hi if gy < 24 else c_top))
                    t.p(2, y, c_top if gy < 20 else (c_face if gy < 28 else c_sh))
                    t.p(3, y, c_sh if gy not in (11, 20) else c_out)
            elif side == "r":
                for y in range(T):
                    gy = row_idx * T + y
                    if gy == 31:
                        t.hline(12, 16, y, c_deep)
                        continue
                    t.p(12, y, c_top if gy < 18 else c_mid)
                    t.p(13, y, c_mid if gy < 22 else c_sh)
                    t.p(14, y, c_sh if gy < 26 else c_out)
                    t.p(15, y, c_deep if gy > 1 else c_out)

            out[f"face_{rname}_{side}"] = t

    # 3) Walkable Concrete Steps with Beveled Cheek Walls (stair_top, stair_bot)
    for row_idx, sname in enumerate(("stair_top", "stair_bot")):
        t = Tile16(c_face)
        for y in range(T):
            gy = row_idx * T + y
            step_idx = gy // 4
            sy = gy % 4

            # Walkable concrete treads & shadowed risers (x = 3..12)
            for x in range(3, 13):
                in_cheek_shadow = (x == 3) or (x == 4 and sy in (0, 3))
                if gy == 31:
                    col = c_deep
                elif gy == 30:
                    col = c_sh if x < 5 else c_mid
                elif sy == 0:
                    # Deep riser crease right below upper nosing
                    col = c_deep if x == 3 else (c_out if x < 6 else c_sh)
                elif sy == 1:
                    # Crisp sunlit bullnose edge
                    if in_cheek_shadow:
                        col = c_face
                    elif x in (7, 8) and (step_idx % 2 == 1):
                        col = c_hi
                    else:
                        col = c_spec if x < 10 else c_hi
                elif sy == 2:
                    # Flat concrete tread surface with subtle aggregate
                    if in_cheek_shadow:
                        col = c_mid
                    else:
                        n = h2(x, gy, 97)
                        col = c_top if n < 150 else (rc("lane", 4) if n < 220 else c_face)
                else:
                    # Lower vertical riser face
                    col = c_out if in_cheek_shadow else c_sh
                t.p(x, y, col)

            # Left beveled concrete cheek wall (x = 0..2), stepping every 8px
            cap_step = (gy % 8) < 2
            t.p(0, y, c_deep if gy == 31 else c_out)
            t.p(1, y, c_deep if gy == 31 else (c_spec if cap_step else c_hi))
            t.p(2, y, c_deep if gy == 31 else (c_hi if cap_step else c_mid))

            # Right beveled concrete cheek wall (x = 13..15), west inner face catches sun
            t.p(13, y, c_deep if gy == 31 else (c_hi if cap_step else c_top))
            t.p(14, y, c_deep if gy == 31 else (c_top if cap_step else c_mid))
            t.p(15, y, c_deep if gy >= 28 else c_out)

        out[sname] = t

    return out


# ===========================================================================
# 2. OVERPASS-EMBANKMENT — Subway / Elevated-Rail Steel & Concrete Embankment
# ===========================================================================

def _overpass_floor(x: int, y: int) -> RGBA:
    """Calm rolled dark tarmac / viaduct deck top."""
    lx, ly = x & 15, y & 15
    if ly == 7:
        return rc("tarmac", 1) if (lx & 1) == 0 else rc("tarmac", 2)
    n = ph2(x, y, 29)
    if n < 45:
        return rc("tarmac", 2)
    if n < 185:
        return rc("tarmac", 3)
    if n < 238:
        return rc("tarmac", 4)
    return rc("asphalt", 4)


def _overpass_floor_ao(x: int, y: int) -> RGBA:
    return rc("tarmac", 0) if ((x + y) & 1) == 0 else rc("tarmac", 1)


def build_overpass_embankment() -> dict[str, Tile16]:
    s_dk = rc("kuro", 0)
    s_out = rc("steel", 0)
    s_sh = rc("steel", 1)
    s_web = rc("steel", 2)
    s_mid = rc("steel", 3)
    s_top = rc("steel", 4)
    s_hi = rc("steel", 5)
    s_spec = rc("steel", 6)

    c_dk = rc("asphalt", 1)
    c_sh = rc("tarmac", 1)
    c_mid = rc("pavement", 2)
    c_lt = rc("pavement", 3)
    c_hi = rc("ibushi", 4)

    def n_curb(t: Tile16, x0: int, x1: int) -> None:
        for x in range(x0, x1):
            rivet = (x % 4 == 2)
            joint = (x in (7, 15))
            t.p(x, 0, s_out)
            t.p(x, 1, s_web if joint else s_hi)
            t.p(x, 2, s_sh if joint else (s_spec if rivet else s_top))
            t.p(x, 3, s_sh if joint else (s_sh if rivet else s_mid))
            t.p(x, 4, s_out)

    def s_curb(t: Tile16, x0: int, x1: int) -> None:
        for x in range(x0, x1):
            rivet = (x % 4 == 2)
            joint = (x in (7, 15))
            t.p(x, 11, rc("tarmac", 1))
            t.p(x, 12, s_web if joint else s_hi)
            t.p(x, 13, s_sh if joint else (s_spec if rivet else s_top))
            t.p(x, 14, s_sh if joint else (s_web if rivet else s_mid))
            t.p(x, 15, s_out if joint else s_sh)

    def w_curb(t: Tile16, y0: int, y1: int) -> None:
        for y in range(y0, y1):
            rivet = (y % 4 == 2)
            joint = (y in (7, 15))
            t.p(0, y, s_out)
            t.p(1, y, s_web if joint else s_hi)
            t.p(2, y, s_sh if joint else (s_spec if rivet else s_top))
            t.p(3, y, s_sh if joint else (s_web if rivet else s_mid))
            t.p(4, y, s_out)

    def e_curb(t: Tile16, y0: int, y1: int) -> None:
        for y in range(y0, y1):
            rivet = (y % 4 == 2)
            joint = (y in (7, 15))
            t.p(11, y, rc("tarmac", 1))
            t.p(12, y, s_web if joint else s_top)
            t.p(13, y, s_sh if joint else (s_hi if rivet else s_mid))
            t.p(14, y, s_sh if joint else s_web)
            t.p(15, y, s_out)

    def corner(t: Tile16, kind: str) -> None:
        # Heavy bolted steel corner gusset plate with industrial safety bolt accent
        bx = 0 if "w" in kind else 11
        by = 0 if "n" in kind else 11
        t.rect(bx, by, bx + 5, by + 5, s_mid)
        t.hline(bx, bx + 5, by, s_out if "n" in kind else s_sh)
        t.hline(bx, bx + 5, by + 4, s_out)
        t.vline(bx, by, by + 5, s_out if "w" in kind else s_sh)
        t.vline(bx + 4, by, by + 5, s_out)
        t.rect(bx + 1, by + 1, bx + 4, by + 4, s_top)
        # 4 corner gusset rivets + central yellow/amber inspection marker
        t.p(bx + 1, by + 1, s_spec)
        t.p(bx + 3, by + 1, s_hi)
        t.p(bx + 1, by + 3, s_hi)
        t.p(bx + 3, by + 3, s_web)
        t.p(bx + 2, by + 2, rc("yellow", 3))

    out = _build_rim_tiles(
        _overpass_floor, _overpass_floor_ao, n_curb, s_curb, w_curb, e_curb, corner
    )

    # 2) 32px Reinforced Concrete Pilasters + Riveted Steel Girder Braces Facade
    for row_idx, rname in enumerate(("top", "bot")):
        for side in ("l", "m", "r"):
            t = Tile16(c_mid)
            for y in range(T):
                gy = row_idx * T + y
                for x in range(T):
                    # Top box-girder steel fascia (gy 0..3)
                    if gy == 0:
                        col = s_sh if x in (7, 15) else s_hi
                    elif gy == 1:
                        col = s_spec if (x % 3 == 1 and x not in (7, 15)) else s_mid
                    elif gy == 2:
                        col = s_out if (x % 3 == 1 and x not in (7, 15)) else s_web
                    elif gy == 3:
                        col = s_dk
                    # Heavy seismic baseplate & concrete footing (gy 27..31)
                    elif gy == 27:
                        col = s_top if x not in (7, 8) else s_out
                    elif gy == 28:
                        col = s_spec if (x % 4 == 2) else s_web
                    elif gy == 29:
                        col = c_mid if (x % 8 != 7) else c_dk
                    elif gy == 30:
                        col = c_dk if h2(x, gy, 61) < 160 else c_sh
                    elif gy == 31:
                        col = s_dk
                    else:
                        # Central expansion joint + vertical steel H-pilaster at x=7..8, x=0, x=15
                        if x == 7:
                            col = s_dk  # deep thermal expansion joint gap
                        elif x == 8:
                            col = s_top if (gy % 5 != 0) else s_hi  # sunlit steel joint flange
                        elif x in (0, 15):
                            col = s_web if x == 0 else s_sh
                        elif x == 1:
                            col = s_mid if (gy % 4 != 2) else s_hi
                        elif x == 14:
                            col = s_sh if (gy % 4 != 2) else s_mid
                        else:
                            # Recessed reinforced concrete bay (x in 2..6 or 9..13)
                            bx = (x - 2) if x < 7 else (x - 9)  # 0..4 inside 5px bay
                            by = gy - 4  # 0..22 vertical bay space
                            # Horizontal intermediate steel tie-beam at gy 15..16
                            if gy == 15:
                                col = s_top
                            elif gy == 16:
                                col = s_hi if bx in (1, 3) else s_sh
                            else:
                                # Diagonal steel girder brace inside each concrete bay!
                                local_y = by if gy < 15 else (by - 12)  # 0..10
                                diag_x = (bx * 2)  # 0..8
                                d = local_y - diag_x
                                if d == 0:
                                    col = s_top  # sunlit upper flange of diagonal brace
                                elif d == 1:
                                    col = s_web  # steel brace web
                                elif d == 2:
                                    col = s_out  # shadow under diagonal brace
                                # Top-left and bottom-right steel gusset plates in bay corners
                                elif (local_y <= 2 and bx <= 1) or (local_y >= 8 and bx >= 3):
                                    col = s_hi if (local_y in (1, 9) and bx in (0, 4)) else s_mid
                                else:
                                    # Ribbed precast concrete panel background
                                    if bx == 0 or local_y == 0:
                                        col = c_sh
                                    elif local_y % 3 == 1:
                                        col = c_hi if h2(x, gy, 83) < 90 else c_lt
                                    else:
                                        col = c_mid if h2(x, gy, 89) < 170 else rc("tarmac", 3)
                    t.p(x, y, col)

            # Subtle rust weathering below lower gusset bolts on face_bot
            if row_idx == 1:
                for rx in (3, 10):
                    if (side == "l" and rx < 4) or (side == "r" and rx > 11):
                        continue
                    t.p(rx, 8, rc("cha", 3))
                    t.p(rx, 9, rc("cha", 2))
                # Yellow/amber industrial safety marker tab on pilaster base
                t.p(8, 11, rc("yellow", 3))
                t.p(8, 12, rc("orange", 2))

            # Heavy reinforced outer corner pilasters on _l and _r
            if side == "l":
                for y in range(T):
                    gy = row_idx * T + y
                    if gy == 31:
                        t.hline(0, 4, y, s_dk)
                        continue
                    riv = (gy % 4 == 2 and 3 < gy < 28)
                    t.p(0, y, s_out)
                    t.p(1, y, s_spec if gy == 0 else (s_hi if not riv else s_spec))
                    t.p(2, y, s_top if gy < 27 else rc("yellow", 3) if gy == 27 else s_mid)
                    t.p(3, y, s_sh)
            elif side == "r":
                for y in range(T):
                    gy = row_idx * T + y
                    if gy == 31:
                        t.hline(12, 16, y, s_dk)
                        continue
                    riv = (gy % 4 == 2 and 3 < gy < 28)
                    t.p(12, y, s_mid)
                    t.p(13, y, s_top if riv else s_web)
                    t.p(14, y, rc("orange", 2) if gy == 27 else s_sh)
                    t.p(15, y, s_dk if gy > 2 else s_out)

            out[f"face_{rname}_{side}"] = t

    # 3) Industrial Metal-Edged Concrete Stairs (stair_top, stair_bot)
    for row_idx, sname in enumerate(("stair_top", "stair_bot")):
        t = Tile16(c_mid)
        for y in range(T):
            gy = row_idx * T + y
            step_idx = gy // 4
            sy = gy % 4
            is_safety_step = (gy in (1, 29))  # top & bottom threshold yellow safety nosing!

            for x in range(3, 13):
                shaded = (x == 3)
                if gy == 31:
                    col = s_dk
                elif gy == 30:
                    col = s_web if not shaded else s_out
                elif sy == 0:
                    col = s_dk if x <= 4 else c_dk
                elif sy == 1:
                    if is_safety_step and x in (4, 5, 7, 8, 10, 11):
                        col = rc("yellow", 4) if x < 9 else rc("yellow", 3)
                    elif is_safety_step:
                        col = rc("orange", 2) if not shaded else rc("yellow", 1)
                    else:
                        # Diamond-plate metallic nosing grip teeth
                        tooth = ((x + step_idx) & 1) == 0
                        col = s_mid if shaded else (s_spec if (tooth and x < 10) else s_hi)
                elif sy == 2:
                    col = c_sh if shaded else (c_lt if h2(x, gy, 101) < 130 else rc("tarmac", 3))
                else:
                    col = s_out if shaded else c_dk
                t.p(x, y, col)

            # Riveted steel I-beam cheek stringers (x=0..2, x=13..15)
            riv = (gy % 4 == 2 and gy < 30)
            t.p(0, y, s_dk if gy == 31 else s_out)
            t.p(1, y, s_dk if gy == 31 else (s_spec if riv else s_hi))
            t.p(2, y, s_dk if gy == 31 else (s_sh if riv else s_web))

            t.p(13, y, s_dk if gy == 31 else s_top)
            t.p(14, y, s_dk if gy == 31 else (s_hi if riv else s_mid))
            t.p(15, y, s_dk if gy >= 28 else s_out)

        out[sname] = t

    return out


# ===========================================================================
# 3. CASTLE-RAMPART — Medieval Dressed-Stone Castle Bastion Elevation
# ===========================================================================

def _castle_floor(x: int, y: int) -> RGBA:
    """Calm medieval dressed flagstone plateau floor (8px coursed pavers, low contrast)."""
    lx, ly = x & 15, y & 15
    course = ly // 8
    off = 4 if (course & 1) else 0
    bx = (lx + off) & 7
    by = ly & 7
    if by == 0 or bx == 0:
        return rc("flagstone", 2) if ((bx + by) & 1) == 0 else rc("stone", 3)
    if by == 1 and bx < 6:
        return rc("flagstone", 4)
    if bx == 1 and by < 6:
        return rc("stone", 4)
    n = ph2(x, y, 23)
    if n < 55:
        return rc("stone", 3)
    if n < 210:
        return rc("flagstone", 3)
    return rc("flagstone", 4)


def _castle_floor_ao(x: int, y: int) -> RGBA:
    return rc("flagstone", 1) if ((x + y) & 1) == 0 else rc("flagstone", 2)


def build_castle_rampart() -> dict[str, Tile16]:
    m_void = rc("ink", 0)
    m_dk = rc("stone", 0)
    m_mort = rc("stone", 1)
    m_sh = rc("flagstone", 2)
    m_body = rc("flagstone", 3)
    m_warm = rc("stone", 3)
    m_lt = rc("flagstone", 4)
    m_hi = rc("stone", 5)
    m_spec = rc("cream", 3)

    def n_curb(t: Tile16, x0: int, x1: int) -> None:
        for x in range(x0, x1):
            joint = (x in (7, 15))
            mossy = (x == 8)
            t.p(x, 0, m_dk)
            t.p(x, 1, m_mort if joint else (m_spec if x % 8 == 0 else m_hi))
            t.p(x, 2, m_mort if joint else (rc("moss", 3) if mossy else m_lt))
            t.p(x, 3, m_mort if joint else (rc("stone", 4) if (x & 1) == 0 else m_body))
            t.p(x, 4, rc("moss", 2) if mossy else m_mort)

    def s_curb(t: Tile16, x0: int, x1: int) -> None:
        for x in range(x0, x1):
            joint = (x in (7, 15))
            t.p(x, 11, rc("flagstone", 2))
            t.p(x, 12, m_mort if joint else (m_spec if x % 8 == 0 else m_hi))
            t.p(x, 13, m_mort if joint else (m_hi if ph2(x, 13, 67) < 95 else m_lt))
            t.p(x, 14, m_mort if joint else (rc("stone", 4) if ph2(x, 14, 73) < 130 else m_body))
            t.p(x, 15, m_dk if joint else m_sh)

    def w_curb(t: Tile16, y0: int, y1: int) -> None:
        for y in range(y0, y1):
            joint = (y in (7, 15))
            t.p(0, y, m_dk)
            t.p(1, y, m_mort if joint else (m_spec if y % 8 == 0 else m_hi))
            t.p(2, y, m_mort if joint else m_lt)
            t.p(3, y, m_mort if joint else m_body)
            t.p(4, y, rc("moss", 2) if y == 8 else m_mort)

    def e_curb(t: Tile16, y0: int, y1: int) -> None:
        for y in range(y0, y1):
            joint = (y in (7, 15))
            t.p(11, y, rc("flagstone", 2))
            t.p(12, y, m_mort if joint else m_hi)
            t.p(13, y, m_mort if joint else m_lt)
            t.p(14, y, m_mort if joint else m_sh)
            t.p(15, y, m_dk)

    def corner(t: Tile16, kind: str) -> None:
        # Massive carved medieval corner quoin stone with mortar border & moss tuft
        bx = 0 if "w" in kind else 11
        by = 0 if "n" in kind else 11
        t.rect(bx, by, bx + 5, by + 5, m_lt)
        t.hline(bx, bx + 5, by, m_dk if "n" in kind else m_mort)
        t.hline(bx, bx + 5, by + 4, m_dk if "s" in kind else m_mort)
        t.vline(bx, by, by + 5, m_dk if "w" in kind else m_mort)
        t.vline(bx + 4, by, by + 5, m_dk if "e" in kind else m_mort)
        t.p(bx + 1, by + 1, m_spec)
        t.p(bx + 2, by + 1, m_hi)
        t.p(bx + 1, by + 2, m_hi)
        t.p(bx + 3, by + 3, m_body)
        # Tiny moss tuft tucked into inner corner mortar
        ix = bx + 4 if "w" in kind else bx
        iy = by + 4 if "n" in kind else by
        t.p(ix, iy, rc("moss", 2))

    out = _build_rim_tiles(
        _castle_floor, _castle_floor_ao, n_curb, s_curb, w_curb, e_curb, corner
    )

    # 5 Irregular Ashlar Masonry Courses across gy = 4..26:
    # Course boundaries: [4..8], [9..14], [15..19], [20..25], plinth [26..31]
    course_starts = (4, 9, 15, 20, 26)

    def _course_info(gy: int) -> tuple[int, int, int]:
        for idx in range(len(course_starts) - 1):
            c0, c1 = course_starts[idx], course_starts[idx + 1]
            if c0 <= gy < c1:
                return idx, gy - c0, c1 - c0
        return 4, gy - 26, 6

    for row_idx, rname in enumerate(("top", "bot")):
        for side in ("l", "m", "r"):
            t = Tile16(m_body)
            for y in range(T):
                gy = row_idx * T + y
                for x in range(T):
                    # Medieval corbelled stone cornice (gy 0..3)
                    if gy == 0:
                        col = m_mort if x in (7, 15) else (m_spec if x % 8 == 0 else m_hi)
                    elif gy == 1:
                        col = m_sh if x in (7, 15) else m_lt
                    elif gy == 2:
                        # Carved projecting corbel brackets every 4px (x%4 in (1,2))
                        corbel = (x % 4) in (1, 2)
                        col = m_lt if (corbel and x % 4 == 1) else (m_warm if corbel else m_dk)
                    elif gy == 3:
                        corbel = (x % 4) in (1, 2)
                        col = m_mort if corbel else m_void
                    # Battered castle foundation plinth & mossy base (gy 26..31)
                    elif gy == 26:
                        col = rc("moss", 3) if x in (3, 4, 11) else (m_mort if x in (7, 15) else m_hi)
                    elif gy == 27:
                        col = rc("moss", 2) if x in (3, 10, 11) else m_lt
                    elif gy == 28:
                        col = m_mort if x in (3, 11) else (rc("moss", 2) if h2(x, gy, 109) < 68 else m_body)
                    elif gy == 29:
                        col = rc("moss", 1) if h2(x, gy, 113) < 95 else m_sh
                    elif gy == 30:
                        col = rc("foliage", 1) if h2(x, gy, 127) < 75 else m_mort
                    elif gy == 31:
                        col = m_void
                    else:
                        c_idx, ly, ch = _course_info(gy)
                        # Staggered ashlar block widths (8px modular so 16px tiles wrap seamlessly!)
                        off = (0, 4, 2, 6)[c_idx % 4]
                        bx = (x + off) & 7
                        block_id = ((x + off) // 8) + c_idx * 7
                        hue_var = h2(block_id, c_idx, 131)

                        if ly == 0:
                            # Horizontal recessed mortar bed
                            col = m_dk if bx == 0 else m_mort
                        elif bx == 0:
                            # Vertical recessed mortar joint
                            col = m_mort if ly < ch - 1 else m_dk
                        elif ly == 1 and bx == 1:
                            col = m_spec if c_idx < 2 else m_hi
                        elif ly == 1:
                            col = m_hi if hue_var < 155 else rc("flagstone", 5)
                        elif bx == 1 and ly < ch - 1:
                            col = m_lt if hue_var < 160 else rc("stone", 4)
                        elif ly == ch - 1 or bx == 7:
                            col = m_sh if hue_var < 170 else rc("stone", 2)
                        else:
                            # Chiseled interior stone grain with block-to-block warm/cool hue variety
                            n = h2(x, gy, 137)
                            if hue_var < 85:
                                col = m_warm if n < 165 else rc("stone", 4)
                            elif hue_var < 185:
                                col = m_body if n < 160 else m_lt
                            else:
                                col = rc("concrete", 3) if n < 140 else m_body
                    t.p(x, y, col)

            # Organic moss tufts tucked into ashlar mortar T-junctions
            if row_idx == 0:
                for mx, my, mc in ((4, 9, 3), (5, 9, 2), (4, 10, 1), (14, 15, 2), (13, 15, 3)):
                    if (side == "l" and mx < 5) or (side == "r" and mx > 11):
                        continue
                    t.p(mx, my, rc("moss", mc))
            else:
                for mx, my, mc in ((6, 4, 3), (7, 4, 2), (6, 5, 1), (10, 9, 3), (11, 9, 2), (2, 10, 2)):
                    if (side == "l" and mx < 5) or (side == "r" and mx > 11):
                        continue
                    t.p(mx, my, rc("moss", mc))

            # Alternating Long-and-Short Medieval Corner Quoin Stones on _l and _r
            if side == "l":
                for y in range(T):
                    gy = row_idx * T + y
                    if gy == 31:
                        t.hline(0, 5, y, m_void)
                        continue
                    if gy < 4:
                        t.p(0, y, m_dk)
                        t.p(1, y, m_spec if gy == 0 else m_hi)
                        continue
                    c_idx, ly, ch = _course_info(gy)
                    qw = 5 if (c_idx % 2 == 0) else 4
                    t.p(0, y, m_dk)
                    if ly == 0:
                        t.hline(1, qw, y, m_mort)
                    else:
                        t.p(1, y, m_spec if ly == 1 else m_hi)
                        for qx in range(2, qw - 1):
                            t.p(qx, y, m_hi if ly == 1 else (m_lt if ly < ch - 1 else m_sh))
                        t.p(qw - 1, y, m_mort)
            elif side == "r":
                for y in range(T):
                    gy = row_idx * T + y
                    if gy == 31:
                        t.hline(11, 16, y, m_void)
                        continue
                    if gy < 4:
                        t.p(15, y, m_dk)
                        t.p(14, y, m_sh)
                        continue
                    c_idx, ly, ch = _course_info(gy)
                    qw = 5 if (c_idx % 2 == 0) else 4
                    qx0 = T - qw
                    t.p(15, y, m_void if gy > 20 else m_dk)
                    if ly == 0:
                        t.hline(qx0, 15, y, m_mort)
                    else:
                        t.p(qx0, y, m_mort)
                        t.p(qx0 + 1, y, m_lt if ly == 1 else m_body)
                        for qx in range(qx0 + 2, 15):
                            t.p(qx, y, m_body if ly == 1 else m_sh)

            out[f"face_{rname}_{side}"] = t

    # 3) Carved Medieval Stone Steps with Chunky Stone Side Balustrades
    for row_idx, sname in enumerate(("stair_top", "stair_bot")):
        t = Tile16(m_body)
        for y in range(T):
            gy = row_idx * T + y
            step_idx = gy // 4
            sy = gy % 4

            # Carved limestone steps (x = 3..12)
            for x in range(3, 13):
                in_sh = (x == 3) or (x == 4 and sy in (0, 3))
                joint = (x == (7 if (step_idx & 1) == 0 else 9))
                if gy == 31:
                    col = m_void
                elif gy == 30:
                    col = rc("moss", 1) if x in (3, 12) else m_mort
                elif sy == 0:
                    col = m_dk if x <= 4 else m_mort
                elif sy == 1:
                    if in_sh:
                        col = m_body
                    elif joint:
                        col = m_sh
                    elif x in (5, 6):
                        col = m_spec
                    else:
                        col = m_hi if x != 8 else m_lt  # slight central foot-wear dip!
                elif sy == 2:
                    if in_sh:
                        col = m_sh
                    elif joint:
                        col = m_mort
                    elif (x in (4, 12)) and gy >= 22:
                        col = rc("moss", 2)
                    else:
                        col = m_lt if h2(x, gy, 149) < 120 else (m_body if h2(x, gy, 151) < 200 else m_warm)
                else:
                    col = m_dk if in_sh else m_mort
                t.p(x, y, col)

            # Chunky carved stone side balustrades (x = 0..2 left, x = 13..15 right)
            b_joint = (gy % 6 == 0 and gy > 0)
            b_cap = (gy % 6 == 1) or (gy == 0)
            moss_base = (gy >= 25)
            t.p(0, y, m_void if gy == 31 else m_dk)
            t.p(1, y, m_void if gy == 31 else (m_mort if b_joint else (rc("moss", 2) if moss_base and gy % 2 == 0 else (m_spec if b_cap else m_hi))))
            t.p(2, y, m_void if gy == 31 else (m_dk if b_joint else (rc("moss", 1) if moss_base else (m_lt if b_cap else m_sh))))

            t.p(13, y, m_void if gy == 31 else (m_mort if b_joint else (m_hi if b_cap else m_lt)))
            t.p(14, y, m_void if gy == 31 else (m_mort if b_joint else (rc("moss", 2) if moss_base and gy % 2 == 1 else (m_lt if b_cap else m_body))))
            t.p(15, y, m_void if gy >= 27 else m_dk)

        out[sname] = t

    return out


# ===========================================================================
# 4. SEAWALL-QUAY — Coastal Harbor Concrete & Granite Seawall
# ===========================================================================

def _seawall_floor(x: int, y: int) -> RGBA:
    """Calm salt-weathered dock concrete & granite quay slab."""
    lx, ly = x & 15, y & 15
    if lx == 8 or ly == 8:
        return rc("concrete", 2) if ((lx + ly) & 1) == 0 else rc("lane", 2)
    if lx == 9 or ly == 9:
        return rc("coolwhite", 2) if ph2(x, y, 31) < 120 else rc("concrete", 4)
    n = ph2(x, y, 47)
    if n < 50:
        return rc("lane", 3)
    if n < 165:
        return rc("concrete", 3)
    if n < 225:
        return rc("concrete", 4)
    return rc("coolwhite", 2)


def _seawall_floor_ao(x: int, y: int) -> RGBA:
    return rc("concrete", 2) if ((x + y) & 1) == 0 else rc("lane", 1)


def build_seawall_quay() -> dict[str, Tile16]:
    g_abyss = rc("navy", 0)
    g_dk = rc("tile", 0)
    g_joint = rc("tile", 1)
    g_sh = rc("tile", 2)
    g_mid = rc("tile", 3)
    g_body = rc("tile", 4)
    g_lt = rc("tile", 5)
    g_hi = rc("coolwhite", 3)
    g_spec = rc("coolwhite", 4)

    def n_curb(t: Tile16, x0: int, x1: int) -> None:
        for x in range(x0, x1):
            joint = (x in (7, 15))
            t.p(x, 0, g_dk)
            t.p(x, 1, g_joint if joint else (g_spec if x % 8 == 0 else g_hi))
            t.p(x, 2, g_sh if joint else (g_hi if ph2(x, 2, 53) < 110 else g_lt))
            t.p(x, 3, g_sh if joint else g_body)
            t.p(x, 4, g_sh)

    def s_curb(t: Tile16, x0: int, x1: int) -> None:
        for x in range(x0, x1):
            joint = (x in (7, 15))
            t.p(x, 11, rc("concrete", 2))
            t.p(x, 12, g_sh if joint else (g_spec if x % 8 == 0 else g_hi))
            t.p(x, 13, g_sh if joint else (g_hi if ph2(x, 13, 57) < 120 else g_lt))
            t.p(x, 14, g_joint if joint else g_body)
            t.p(x, 15, g_dk if joint else g_sh)

    def w_curb(t: Tile16, y0: int, y1: int) -> None:
        for y in range(y0, y1):
            joint = (y in (7, 15))
            t.p(0, y, g_dk)
            t.p(1, y, g_joint if joint else (g_spec if y % 8 == 0 else g_hi))
            t.p(2, y, g_sh if joint else g_lt)
            t.p(3, y, g_sh if joint else g_body)
            t.p(4, y, g_sh)

    def e_curb(t: Tile16, y0: int, y1: int) -> None:
        for y in range(y0, y1):
            joint = (y in (7, 15))
            t.p(11, y, rc("concrete", 2))
            t.p(12, y, g_sh if joint else g_hi)
            t.p(13, y, g_sh if joint else g_lt)
            t.p(14, y, g_joint if joint else g_mid)
            t.p(15, y, g_dk)

    def corner(t: Tile16, kind: str) -> None:
        # Granite quay corner pier topped with a cast-iron/stone mooring bollard!
        bx = 0 if "w" in kind else 11
        by = 0 if "n" in kind else 11
        t.rect(bx, by, bx + 5, by + 5, g_lt)
        t.hline(bx, bx + 5, by, g_dk if "n" in kind else g_sh)
        t.hline(bx, bx + 5, by + 4, g_dk if "s" in kind else g_sh)
        t.vline(bx, by, by + 5, g_dk if "w" in kind else g_sh)
        t.vline(bx + 4, by, by + 5, g_dk if "e" in kind else g_sh)
        # Mooring bollard head (3x3 centered at bx+1..bx+3, by+1..by+3)
        t.p(bx + 1, by + 1, rc("steel", 5))
        t.p(bx + 2, by + 1, g_spec)
        t.p(bx + 3, by + 1, rc("steel", 3))
        t.p(bx + 1, by + 2, rc("steel", 4))
        t.p(bx + 2, by + 2, rc("steel", 3))
        t.p(bx + 3, by + 2, rc("kuro", 2))
        t.p(bx + 1, by + 3, rc("kuro", 2))
        t.p(bx + 2, by + 3, rc("kuro", 1))
        t.p(bx + 3, by + 3, g_joint)  # bollard cast shadow on granite pier

    out = _build_rim_tiles(
        _seawall_floor, _seawall_floor_ao, n_curb, s_curb, w_curb, e_curb, corner
    )

    # 4 Cyclopean Granite Courses across gy = 3..30:
    # [3..9], [10..16], [17..23], [24..30], waterline contact [31]
    def _tide_line(x: int) -> int:
        # Organic high-tide watermark around gy = 17..19
        return 17 + ((x * 3 + (x // 2)) % 3)

    for row_idx, rname in enumerate(("top", "bot")):
        for side in ("l", "m", "r"):
            t = Tile16(g_body)
            for y in range(T):
                gy = row_idx * T + y
                for x in range(T):
                    # Salt-bleached granite cap cornice (gy 0..2)
                    if gy == 0:
                        col = g_sh if x in (7, 15) else (g_spec if x % 8 == 0 else g_hi)
                    elif gy == 1:
                        col = g_joint if x in (7, 15) else g_lt
                    elif gy == 2:
                        col = g_dk
                    elif gy == 31:
                        col = g_abyss if (x & 1) == 0 else rc("midori", 0)
                    else:
                        c_idx = (gy - 3) // 7  # 0..3
                        ly = (gy - 3) % 7      # 0..6
                        off = 4 if (c_idx & 1) else 0
                        bx = (x + off) & 7     # 8px massive cyclopean granite blocks
                        bid = ((x + off) // 8) + c_idx * 5
                        bvar = h2(bid, c_idx, 163)
                        tide_y = _tide_line(x)

                        is_joint = (ly == 0) or (bx == 0)
                        if gy < tide_y:
                            # Upper dry coastal granite blocks
                            if is_joint:
                                col = g_dk if (ly == 0 and bx == 0) else g_joint
                            elif ly == 1 and bx == 1:
                                col = g_spec
                            elif ly == 1 or bx == 1:
                                col = g_hi if bvar < 120 else g_lt
                            elif ly == 6 or bx == 7:
                                col = g_sh
                            else:
                                n = h2(x, gy, 167)
                                if bvar < 90:
                                    col = rc("concrete", 3) if n < 150 else rc("concrete", 4)
                                else:
                                    col = g_body if n < 155 else (g_mid if n < 215 else g_lt)
                        elif gy < tide_y + 3:
                            # High-tide damp darkening zone + early green algae in joints
                            if is_joint:
                                col = rc("midori", 1) if bx == 0 else rc("midori", 2)
                            elif ly == 1:
                                col = g_mid
                            else:
                                col = g_sh if h2(x, gy, 173) < 155 else rc("midori", 2)
                        elif gy < 27:
                            # Lush greenish tidal algae & barnacle band (gy 20..26)
                            n = h2(x // 2, gy, 179)
                            if is_joint:
                                col = rc("midori", 1)
                            elif h2(x, gy, 183) < 12 and ly > 3:
                                col = rc("concrete", 3)  # subtle muted barnacle fleck
                            elif n < 85:
                                col = rc("midori", 3)
                            elif n < 160:
                                col = rc("midori", 2)
                            elif n < 215:
                                col = rc("moss", 2)
                            else:
                                col = rc("midori", 4) if ly == 1 else rc("teal", 1)
                        else:
                            # Submerged / awash wet dark base (gy 27..30)
                            n = h2(x, gy, 181)
                            if gy == 30 and (x % 5 == 2):
                                col = rc("teal", 3)  # glistening water-line sheen!
                            elif is_joint:
                                col = rc("midori", 0)
                            elif n < 110:
                                col = rc("midori", 1)
                            elif n < 190:
                                col = rc("teal", 0)
                            else:
                                col = rc("midori", 2)
                    t.p(x, y, col)

            # Aged Bronze Mooring Ring on face_top_m (x = 6..10, y = 5..12)
            if row_idx == 0 and side == "m":
                # Dark iron/bronze mounting boss escutcheon (x=7..8, y=5..7)
                t.p(7, 5, rc("steel", 4))
                t.p(8, 5, rc("kuro", 2))
                t.p(7, 6, rc("cha", 3))
                t.p(8, 6, rc("kuro", 1))
                t.p(7, 7, rc("yellow", 3))
                t.p(8, 7, rc("cha", 2))
                # Cast shadow of ring onto granite block first
                for sx, sy in ((8, 8), (10, 9), (10, 10), (9, 11), (8, 12), (7, 12)):
                    t.p(sx, sy, g_joint)
                # Hanging circular bronze mooring ring (hollow center shows granite!)
                t.p(6, 8, rc("yellow", 4))
                t.p(9, 8, rc("orange", 2))
                t.p(6, 9, rc("yellow", 3))
                t.p(9, 9, rc("cha", 4))
                t.p(6, 10, rc("orange", 3))
                t.p(9, 10, rc("cha", 3))
                t.p(7, 11, rc("orange", 2))
                t.p(8, 11, rc("cha", 3))

            # Massive fitted granite corner quoins on _l and _r (respecting tidal algae band!)
            if side == "l":
                for y in range(T):
                    gy = row_idx * T + y
                    if gy == 31:
                        t.hline(0, 4, y, g_abyss)
                        continue
                    wet = gy >= _tide_line(1)
                    deep_wet = gy >= 25
                    t.p(0, y, rc("midori", 0) if deep_wet else g_dk)
                    t.p(1, y, rc("midori", 3) if deep_wet else (rc("midori", 4) if wet else (g_spec if gy == 0 else g_hi)))
                    t.p(2, y, rc("midori", 2) if deep_wet else (rc("midori", 2) if wet else g_lt))
                    t.p(3, y, rc("midori", 1) if wet else g_joint)
            elif side == "r":
                for y in range(T):
                    gy = row_idx * T + y
                    if gy == 31:
                        t.hline(12, 16, y, g_abyss)
                        continue
                    wet = gy >= _tide_line(14)
                    deep_wet = gy >= 25
                    t.p(12, y, rc("midori", 1) if wet else g_joint)
                    t.p(13, y, rc("midori", 2) if wet else g_mid)
                    t.p(14, y, rc("midori", 1) if deep_wet else (rc("midori", 2) if wet else g_sh))
                    t.p(15, y, rc("midori", 0) if deep_wet else g_dk)

            out[f"face_{rname}_{side}"] = t

    # 3) Wet Stone Pier Steps descending through the tidal algae band (stair_top, stair_bot)
    for row_idx, sname in enumerate(("stair_top", "stair_bot")):
        t = Tile16(g_body)
        for y in range(T):
            gy = row_idx * T + y
            sy = gy % 4
            wet = gy >= 18
            algae = gy >= 21
            awash = gy >= 28

            for x in range(3, 13):
                in_sh = (x == 3) or (x == 4 and sy in (0, 3))
                if gy == 31:
                    col = g_abyss if (x & 1) == 0 else rc("teal", 0)
                elif awash:
                    if sy == 1:
                        col = rc("glass", 5) if x in (5, 6, 9, 10) else rc("teal", 3)
                    elif sy == 2:
                        col = rc("teal", 1) if not in_sh else rc("midori", 0)
                    else:
                        col = rc("midori", 0)
                elif algae:
                    if sy == 0:
                        col = rc("midori", 0) if in_sh else rc("midori", 1)
                    elif sy == 1:
                        col = rc("midori", 2) if in_sh else (rc("teal", 3) if x in (5, 8) else rc("midori", 4))
                    elif sy == 2:
                        n = h2(x, gy, 191)
                        col = rc("midori", 1) if in_sh else (rc("midori", 3) if n < 115 else (rc("moss", 2) if n < 190 else rc("midori", 2)))
                    else:
                        col = rc("midori", 0) if in_sh else rc("midori", 1)
                elif wet:
                    if sy == 0:
                        col = g_dk
                    elif sy == 1:
                        col = g_mid if in_sh else g_body
                    elif sy == 2:
                        col = rc("midori", 2) if x in (4, 11, 12) else g_sh
                    else:
                        col = g_joint
                else:
                    # Upper dry salt-bleached granite steps
                    if sy == 0:
                        col = g_dk if in_sh else g_joint
                    elif sy == 1:
                        col = g_mid if in_sh else (g_spec if x < 9 else g_hi)
                    elif sy == 2:
                        n = h2(x, gy, 193)
                        col = g_sh if in_sh else (g_lt if n < 110 else (g_body if n < 210 else rc("concrete", 4)))
                    else:
                        col = g_dk if in_sh else g_sh
                t.p(x, y, col)

            # Massive granite pier cheek walls transitioning into tidal algae at same gy!
            cap = (gy % 8) < 2
            t.p(0, y, g_abyss if gy == 31 else (rc("midori", 0) if algae else g_dk))
            t.p(1, y, g_abyss if gy == 31 else (rc("midori", 4) if algae else (g_mid if wet else (g_spec if cap else g_hi))))
            t.p(2, y, g_abyss if gy == 31 else (rc("midori", 2) if algae else (g_sh if wet else (g_lt if cap else g_mid))))

            t.p(13, y, g_abyss if gy == 31 else (rc("midori", 3) if algae else (g_body if wet else (g_hi if cap else g_lt))))
            t.p(14, y, g_abyss if gy == 31 else (rc("midori", 2) if algae else (g_sh if wet else (g_lt if cap else g_body))))
            t.p(15, y, g_abyss if gy >= 28 else (rc("midori", 0) if algae else g_dk))

        out[sname] = t

    return out


BUILDERS: dict[str, Callable[[], dict[str, Tile16]]] = {
    "urban-retaining": build_urban_retaining,
    "overpass-embankment": build_overpass_embankment,
    "castle-rampart": build_castle_rampart,
    "seawall-quay": build_seawall_quay,
}

FLOOR_FNS: dict[str, Callable[[int, int], RGBA]] = {
    "urban-retaining": _urban_floor,
    "overpass-embankment": _overpass_floor,
    "castle-rampart": _castle_floor,
    "seawall-quay": _seawall_floor,
}


# ---------------------------------------------------------------------------
# 3x Assembled 7x5 Elevated 3/4 Terrace Preview Sheet Renderer
# ---------------------------------------------------------------------------

def _lower_ground_tile(slug: str, tx: int, ty: int) -> Image.Image:
    """Calm contextual lower ground around the 7x5 elevated plateau for the 3x preview."""
    t = Tile16(rc("lane", 2))
    for y in range(T):
        gy = ty * T + y
        for x in range(T):
            gx = tx * T + x
            n = h2(gx, gy, 211)
            if slug == "urban-retaining":
                # Lower concrete sidewalk / urban plaza apron
                if (gx & 15) == 0 or (gy & 15) == 0:
                    c = rc("pavement", 2)
                else:
                    c = rc("pavement", 3) if n < 140 else (rc("lane", 2) if n < 215 else rc("pavement", 4))
            elif slug == "overpass-embankment":
                # Lower asphalt roadway alongside railway embankment
                c = rc("asphalt", 2) if n < 150 else (rc("tarmac", 1) if n < 220 else rc("tarmac", 2))
            elif slug == "castle-rampart":
                # Outer grassy courtyard turf / mossy earth around castle bastion
                cl = h2(gx // 2, gy // 2, 223)
                c = rc("lawn", 2) if cl < 110 else (rc("lawn", 3) if cl < 200 else rc("moss", 3))
            else:
                # Harbor shallow tidal water below seawall-quay (horizontal 3px ripples)
                if ty == 6 and y == 0:
                    c = rc("teal", 3) if ((gx // 2) % 4 != 0) else rc("glass", 4)
                elif ty == 6 and y == 1:
                    c = rc("glass", 3)
                else:
                    band = ((gx // 3) + (gy // 4) * 3) % 7
                    c = rc("glass", 3) if (band == 0 and gy % 4 == 2) else (rc("glass", 2) if n < 165 else rc("teal", 1))
            t.p(x, y, c)
    return t.to_image()


def render_assembled_3x(slug: str, tiles: dict[str, Image.Image], out_path: Path) -> None:
    """Render a 3x pixel-crisp preview showing:
      - Left: 9x7 diorama containing the exact 7x5 elevated 3/4 terrace plateau
        (rows 0..2: rim_nw..rim_se + calm interior; rows 3..4: face_top/bot_l, m, m, stair_top/bot, m, m, r)
      - Right: 4x4 modular swatch matrix of all 16 tiles at 3x scale for tile-by-tile audit.
    """
    out_path.parent.mkdir(parents=True, exist_ok=True)

    # 1x Diorama: 9x7 tiles (144x112 px), 7x5 terrace centered at tx=1..7, ty=1..5
    dio_w, dio_h = 9 * T, 7 * T
    dio = Image.new("RGBA", (dio_w, dio_h), rc("kuro", 1))
    for ty in range(7):
        for tx in range(9):
            dio.paste(_lower_ground_tile(slug, tx, ty), (tx * T, ty * T))

    # Subtle east-side ground drop shadow to right of terrace (tx=8, ty=2..5)
    sh_col = rc("navy", 0) if slug == "seawall-quay" else rc("kuro", 1)
    for py in range(1 * T + 4, 6 * T):
        for px in range(8 * T, 8 * T + 4):
            dio.putpixel((px, py), sh_col)

    # Calm interior top tile for row 1 cols 1..5 of the 7x5 plateau
    top_fill = Tile16(rc("concrete", 4))
    fn = FLOOR_FNS[slug]
    for y in range(T):
        for x in range(T):
            top_fill.p(x, y, fn(x, y))
    top_fill_im = top_fill.to_image()

    # Stamp exact 7x5 elevated plateau (cols 0..6 -> tx 1..7, rows 0..4 -> ty 1..5)
    grid_7x5: list[list[Image.Image]] = [
        [tiles["rim_nw"], tiles["rim_n"], tiles["rim_n"], tiles["rim_n"], tiles["rim_n"], tiles["rim_n"], tiles["rim_ne"]],
        [tiles["rim_w"], top_fill_im, top_fill_im, top_fill_im, top_fill_im, top_fill_im, tiles["rim_e"]],
        [tiles["rim_sw"], tiles["rim_s"], tiles["rim_s"], tiles["rim_s"], tiles["rim_s"], tiles["rim_s"], tiles["rim_se"]],
        [tiles["face_top_l"], tiles["face_top_m"], tiles["face_top_m"], tiles["stair_top"], tiles["face_top_m"], tiles["face_top_m"], tiles["face_top_r"]],
        [tiles["face_bot_l"], tiles["face_bot_m"], tiles["face_bot_m"], tiles["stair_bot"], tiles["face_bot_m"], tiles["face_bot_m"], tiles["face_bot_r"]],
    ]
    for ry, row in enumerate(grid_7x5):
        for rx, tim in enumerate(row):
            dio.paste(tim, ((rx + 1) * T, (ry + 1) * T))

    # 1x Right-hand 4x4 modular tile swatch panel (all 16 tiles with 3px gap)
    sw_order = [
        ["rim_nw", "rim_n", "rim_ne", "stair_top"],
        ["rim_w", "rim_s", "rim_e", "stair_bot"],
        ["rim_sw", "face_top_l", "face_top_m", "face_top_r"],
        ["rim_se", "face_bot_l", "face_bot_m", "face_bot_r"],
    ]
    gap = 3
    pad = 6
    sw_w = 4 * T + 3 * gap
    sw_h = 4 * T + 3 * gap
    canvas_1x_w = pad + dio_w + pad + sw_w + pad
    canvas_1x_h = pad + max(dio_h, sw_h) + pad

    sheet_1x = Image.new("RGBA", (canvas_1x_w, canvas_1x_h), rc("kuro", 1))
    # Subtle 1px frame border around diorama
    frame_c = rc("steel", 2)
    for x in range(pad - 1, pad + dio_w + 1):
        sheet_1x.putpixel((x, pad - 1), frame_c)
        sheet_1x.putpixel((x, pad + dio_h), frame_c)
    for y in range(pad - 1, pad + dio_h + 1):
        sheet_1x.putpixel((pad - 1, y), frame_c)
        sheet_1x.putpixel((pad + dio_w, y), frame_c)
    sheet_1x.paste(dio, (pad, pad))

    sx0 = pad + dio_w + pad
    sy0 = pad + (dio_h - sw_h) // 2
    for r_i, srow in enumerate(sw_order):
        for c_i, tname in enumerate(srow):
            px = sx0 + c_i * (T + gap)
            py = sy0 + r_i * (T + gap)
            # 1px swatch backing outline
            for bx in range(px - 1, px + T + 1):
                sheet_1x.putpixel((bx, py - 1), rc("kuro", 2))
                sheet_1x.putpixel((bx, py + T), rc("kuro", 2))
            for by in range(py - 1, py + T + 1):
                sheet_1x.putpixel((px - 1, by), rc("kuro", 2))
                sheet_1x.putpixel((px + T, by), rc("kuro", 2))
            sheet_1x.paste(tiles[tname], (px, py))

    # Nearest-neighbor 3x upscale
    sheet_3x = sheet_1x.resize((canvas_1x_w * 3, canvas_1x_h * 3), Image.Resampling.NEAREST)
    sheet_3x.save(out_path)


# ---------------------------------------------------------------------------
# Main Generation & Verification Entrypoint
# ---------------------------------------------------------------------------

def main() -> int:
    allowed = load_palette(PALETTE_PATH)
    total = 0
    passed = 0
    failures: list[str] = []

    print(f"=== OGv2 Pack C Batch 1 Generator (palette={PALETTE_PATH.name}, {len(allowed)} locked colors) ===")
    for slug in BATCH_1_SLUGS:
        sdir = OUT_ROOT / slug
        sdir.mkdir(parents=True, exist_ok=True)
        tile_objs = BUILDERS[slug]()
        saved_imgs: dict[str, Image.Image] = {}
        set_colors: set[tuple[int, int, int]] = set()
        tile_counts: list[int] = []

        for name in CLIFF_TILE_NAMES:
            p = sdir / f"{name}.png"
            im = tile_objs[name].to_image()
            im.save(p)
            saved_imgs[name] = im

            px_iter = im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata()
            for r, g, b, a in px_iter:
                if a == 255:
                    set_colors.add((r, g, b))

            rep = verify_sprite(p, allowed, forbid_pure_black=True)
            total += 1
            tile_counts.append(rep.unique_colors)
            if (
                rep.ok
                and rep.width == 16
                and rep.height == 16
                and rep.opaque_pixels == 256
                and rep.palette_violations == 0
                and rep.alpha_violations == 0
                and rep.pure_black_pixels == 0
            ):
                passed += 1
            else:
                failures.append(
                    f"{slug}/{name}.png: size={rep.width}x{rep.height} opaque={rep.opaque_pixels} "
                    f"pv={rep.palette_violations} av={rep.alpha_violations} black={rep.pure_black_pixels} "
                    f"errors={rep.errors}"
                )

        preview_path = PREVIEW_DIR / f"{slug}_assembled_3x.png"
        render_assembled_3x(slug, saved_imgs, preview_path)
        print(
            f"  [{slug}] 16/16 tiles written | set_unique_colors={len(set_colors)} "
            f"(per-tile min={min(tile_counts)}, max={max(tile_counts)}, avg={sum(tile_counts)/len(tile_counts):.1f}) "
            f"| preview -> {preview_path}"
        )

    print(f"=== Verification Summary: {passed}/{total} PASS (pv=0 av=0 black=0 opaque=256) ===")
    if failures:
        for f in failures:
            print("  FAIL:", f)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
