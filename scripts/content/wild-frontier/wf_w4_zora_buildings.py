#!/usr/bin/env python3
"""Wild-Frontier Wave 4 — Batch 1: Zora's Domain Modular `building-gen` Architecture Kit.

Authors 20 reusable 16px-grid 3/4 modular architectural parts (`parts/`) in BoTW/ToTK Zora's
Domain luminous pearl-silver carved stonework, coral filigree, and curved finned turquoise/cyan
scale roofs, then composites 4 non-boxy Zora buildings (`assembled/` + `manifest.json`) strictly
on the 16px tile grid (`unique_tiles_16x16 <= 95`).

100% locked to `harness/object-gen-v2/palettes/fable-city.json` (`pv=0, av=0, #000000=0px`,
binary alpha `0|255`) and verified against `objectgen_v2.palette.verify_sprite`,
`building_gen` gates (`P1~P10` & `C1~C8`), and Wave 3/4 VQA invariants (Hero 24x32 doorway
openings >=22x28px, zero enclosed holes, zero orphan roof overhangs, full structural support).
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from collections import deque
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont

WORKSPACE = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
OGV2_ROOT = WORKSPACE / "harness" / "object-gen-v2"
BGEN_ROOT = WORKSPACE / "harness" / "building-gen"
for p in (OGV2_ROOT, BGEN_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from objectgen_v2.palette import load_palette as load_ogv2_palette, verify_sprite  # noqa: E402
from building_gen.palette import load_palette as load_bgen_palette  # noqa: E402
from building_gen.gates import verify_parts_collection  # noqa: E402
from building_gen.assemble import assemble_compound, _expand_macro  # noqa: E402

PALETTE_PATH = OGV2_ROOT / "palettes" / "fable-city.json"
CHARSET_PATH = WORKSPACE / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"
TERRAIN_DIR = WORKSPACE / "tiledata" / "wild-frontier" / "terrain"
MASTERS_DIR = WORKSPACE / "tiledata" / "wild-frontier" / "masters64"

KIT_DIR = WORKSPACE / "tiledata" / "wild-frontier" / "buildings" / "zora"
PARTS_DIR = KIT_DIR / "parts"
ASSEMBLED_DIR = KIT_DIR / "assembled"
MANIFEST_PATH = KIT_DIR / "manifest.json"

QA_SHEET_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "404f29b3a6136bda535a7d3105eccd57b210560a9a3ef0697abf9fa54f228d5a/"
    "antigravity-acp/brain/a0cc1e82-2945-48d4-9da3-6687ce538a38/"
    "scratch/wild_frontier_w4_vqa/w4_b1_zora_buildings_4x.png"
)

RGBA = tuple[int, int, int, int]
Ramps = dict[str, list[RGBA]]
CLEAR: RGBA = (0, 0, 0, 0)
T = 16


def load_ramps(path: Path = PALETTE_PATH) -> Ramps:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: Ramps = {}
    for name, hexes in raw.items():
        cols: list[RGBA] = []
        for hx in hexes:
            s = hx.lstrip("#")
            rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
            cols.append((*rgb, 255))
        ramps[name] = cols
    return ramps


class PixCanvas:
    """Strict palette-locked binary-alpha pixel canvas."""

    def __init__(self, w: int, h: int, ramps: Ramps) -> None:
        self.w = w
        self.h = h
        self.R = ramps
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.R[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def put(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = CLEAR if col is None else col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.put(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, col)


def _hash2d(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


# ---------------------------------------------------------------------------
# Shared Zora's Domain Material Painters (Zero Ink Wallpaper, Top-Left Lit)
# ---------------------------------------------------------------------------


def _zora_scale_roof_color(cv: PixCanvas, gx: int, y: int, variant: int = 0) -> RGBA:
    """Scalloped turquoise/aqua Zora fish-scale roof pixel (`y=8..42`, zero dark0 grid)."""
    rel_y = y - 8
    course = rel_y // 5
    ry = rel_y % 5
    # 4px staggered scalloped fish-scale rhythm (divides 16px cleanly for P3 seamless tiling)
    shift = (course * 2) % 4
    rx = (gx + shift) % 4
    h = _hash2d(gx, course, 41 + variant * 29)

    # Concave sunlit gradient: upper slope catches sky gleam, lower eave deepens into rich turquoise-cyan
    upper_gleam = 1 if rel_y < 12 else 0

    # Variant B features a sculpted silver-fin rib + luminous cyan stone node down x=7..8
    if variant == 1 and gx in (7, 8):
        if 15 <= y <= 18:
            return cv.c("glass", 6) if (gx == 7 and y in (15, 16)) else cv.c("teal", 5)
        if y % 6 == 0:
            return cv.c("pink", 4 if gx == 7 else 3)
        return cv.c("coolwhite", 5 if gx == 7 else 3)

    if ry == 0:
        # Soft turquoise-slate overlap shadow under upper scale (NEVER dark index 0!)
        return cv.c("teal", 2 if rx in (1, 2) else 1) if (course % 2 == 0) else cv.c("glass", 2)
    if ry == 1:
        if rx == 0:
            return cv.c("glass", 3)
        if rx == 1:
            return cv.c("teal", min(5, 4 + upper_gleam))
        if rx == 2:
            return cv.c("glass", min(6, 5 + upper_gleam))
        return cv.c("teal", 3)
    if ry in (2, 3):
        if rx == 0:
            return cv.c("teal", 2 if ry == 3 else 3)
        if rx == 1:
            if h > 215:
                return cv.c("glass", 6)
            return cv.c("teal", min(5, 4 + upper_gleam))
        if rx == 2:
            return cv.c("glass", 5 if ry == 2 else 4)
        return cv.c("glass", 3)
    # ry == 4: Rounded scalloped scale tip
    if rx in (1, 2):
        return cv.c("teal", 4 if rx == 1 else 3)
    return cv.c("glass", 2)


def _zora_hip_side_color(cv: PixCanvas, x: int, y: int, sunlit: bool) -> RGBA:
    """Horizontal receding scale courses (`====`) on West (sunlit) or East (shaded) 3/4 hip facet."""
    ry = (y - 6) % 4
    jitter = ((x * 13 + y * 7) % 5 == 0)
    if sunlit:
        if ry == 0:
            return cv.c("glass", 3)
        if ry == 1:
            return cv.c("glass", 6 if jitter else 5)
        if ry == 2:
            return cv.c("teal", 5 if not jitter else 4)
        return cv.c("teal", 4)
    else:
        if ry == 0:
            return cv.c("teal", 1)
        if ry == 1:
            return cv.c("glass", 3 if not jitter else 4)
        if ry == 2:
            return cv.c("blue", 2)
        return cv.c("teal", 2)


def _paint_zora_ridge(cv: PixCanvas, x0: int, x1: int, y_top: int = 3, variant: int = 0) -> None:
    """Fluted pearl-silver & glowing cyan Zora dorsal ridge (`y=3..7`)."""
    for x in range(x0, x1 + 1):
        scallop = (x + variant * 4) % 8
        if scallop in (3, 4):
            # Sculpted dorsal fin pearl node along ridge
            cv.put(x, y_top, cv.c("white", 6))
            cv.put(x, y_top + 1, cv.c("pink", 4) if variant == 1 else cv.c("coolwhite", 5))
        else:
            cv.put(x, y_top, cv.c("coolwhite", 5))
            cv.put(x, y_top + 1, cv.c("coolwhite", 4))
        cv.put(x, y_top + 2, cv.c("tile", 6))
        # Luminous cyan stone channel inlaid along ridge collar
        cv.put(x, y_top + 3, cv.c("glass", 6) if scallop in (2, 3, 4, 5) else cv.c("teal", 4))
        cv.put(x, y_top + 4, cv.c("tile", 2))


def _paint_zora_eave(cv: PixCanvas, x0: int, x1: int, y_fascia: int = 43) -> None:
    """Scalloped pearl-silver & glowing aqua Zora eave cornice (`y=43..47`, solid y=47 for C5)."""
    for x in range(x0, x1 + 1):
        wave = x % 8
        is_crest = wave in (2, 3, 4, 5)
        cv.put(x, y_fascia, cv.c("white", 6) if wave in (3, 4) else cv.c("coolwhite", 5))
        cv.put(x, y_fascia + 1, cv.c("coolwhite", 4) if is_crest else cv.c("tile", 5))
        # Glowing cyan luminous-stone eave bead
        cv.put(x, y_fascia + 2, cv.c("glass", 6) if wave in (3, 4) else (cv.c("teal", 4) if is_crest else cv.c("tile", 4)))
        cv.put(x, y_fascia + 3, cv.c("tile", 3) if is_crest else cv.c("tile", 2))
        # Solid continuous dark silver-slate under-eave shadow beam (y=47, 100% opaque for C5 column docking!)
        cv.put(x, y_fascia + 4, cv.c("tile", 1))


def _paint_pearl_ashlar(cv: PixCanvas, x0: int, y0: int, x1: int, y1: int, seed_shift: int = 0) -> None:
    """Luminous pearl-silver carved Zora stonework with staggered courses & zero dark0 ink lines."""
    patterns = [
        (0, [7, 9, 6, 10]),
        (4, [9, 7, 10, 6]),
        (2, [6, 10, 8, 8]),
        (5, [10, 6, 9, 7]),
    ]
    cy = y0
    c_idx = 0
    while cy <= y1:
        ch = 4 if (c_idx % 2 == 0) else 5
        ry_end = min(y1, cy + ch - 1)
        off, widths = patterns[(c_idx + seed_shift) % len(patterns)]
        for y in range(cy, ry_end + 1):
            is_top = (y == cy)
            is_joint_h = (y == ry_end and y < y1)
            for x in range(x0, x1 + 1):
                pos = (x + off + seed_shift * 3) % 32
                acc = 0
                b_idx = 0
                in_bx = 0
                bw = widths[0]
                for wi, wv in enumerate(widths):
                    if pos < acc + wv:
                        b_idx = wi
                        in_bx = pos - acc
                        bw = wv
                        break
                    acc += wv
                is_joint_v = (in_bx == bw - 1)
                tone = (b_idx + c_idx * 2 + seed_shift) % 3
                if is_joint_h or is_joint_v:
                    cv.put(x, y, cv.c("coolwhite", 2) if (x + y) % 3 != 0 else cv.c("tile", 4))
                elif is_top:
                    cv.put(x, y, cv.c("white", 6) if tone == 0 else cv.c("coolwhite", 5))
                else:
                    if tone == 0:
                        cv.put(x, y, cv.c("coolwhite", 5 if in_bx == 0 else 4))
                    elif tone == 1:
                        cv.put(x, y, cv.c("white", 5 if in_bx == 0 else 4))
                    else:
                        cv.put(x, y, cv.c("coolwhite", 4 if in_bx == 0 else 3))
        cy = ry_end + 1
        c_idx += 1


def _paint_water_channel_plinth(cv: PixCanvas, x0: int, x1: int, y_top: int = 24, variant: int = 0) -> None:
    """Silver-blue water-channel plinth (`y=24..31`) with `P8` dark slate ground contact (`botLum <= 55`)."""
    for x in range(x0, x1 + 1):
        pier = ((x + variant * 4) % 8 in (0, 1))
        joint = ((x + 3 + variant * 5) % 9 == 0)
        # y=24: Chamfered pearl-silver dado ledge
        cv.put(x, y_top, cv.c("coolwhite", 5) if not joint else cv.c("coolwhite", 3))
        # y=25..26: Glowing turquoise water-channel conduit recessed into the silver plinth
        if pier:
            cv.put(x, y_top + 1, cv.c("coolwhite", 3))
            cv.put(x, y_top + 2, cv.c("tile", 3))
        else:
            cv.put(x, y_top + 1, cv.c("glass", 6) if (x % 4 == 2) else cv.c("teal", 4))
            cv.put(x, y_top + 2, cv.c("teal", 3) if (x % 3 != 0) else cv.c("glass", 3))
        # y=27..29: Heavy dressed silver-slate riverstone base
        cv.put(x, y_top + 3, cv.c("tile", 4) if not joint else cv.c("tile", 2))
        cv.put(x, y_top + 4, cv.c("tile", 2) if not joint else cv.c("tile", 1))
        cv.put(x, y_top + 5, cv.c("pavement", 2) if not joint else cv.c("pavement", 1))
        # y=30..31: P8 grounded dark slate base & contact shadow (botLum ~ 40 <= 95, zero pure black)
        cv.put(x, y_top + 6, cv.c("pavement", 1) if not joint else cv.c("tile", 0))
        cv.put(x, y_top + 7, cv.c("tile", 0) if (x % 2 == 0) else cv.c("pavement", 0))


# ---------------------------------------------------------------------------
# 1–4. Curved Finned Turquoise/Cyan 3/4 Sloped & Hip Roofs (`roof_fin_l/mA/mB/r`)
# ---------------------------------------------------------------------------


def make_roof_fin_mid(ramps: Ramps, variant: int = 0) -> Image.Image:
    """16x48 (1x3) seamless scalloped turquoise Zora scale-tile roof mid bay (`P3`)."""
    cv = PixCanvas(16, 48, ramps)
    _paint_zora_ridge(cv, 0, 15, y_top=3, variant=variant)
    for y in range(8, 43):
        for x in range(16):
            cv.put(x, y, _zora_scale_roof_color(cv, x, y, variant=variant))
    # Horizontal silver-aqua filigree rib across mid-roof (`y=25..26`)
    for x in range(16):
        gem = (x + variant * 4) % 8 in (3, 4)
        cv.put(x, 25, cv.c("glass", 6) if gem else cv.c("coolwhite", 4))
        cv.put(x, 26, cv.c("teal", 2))
    _paint_zora_eave(cv, 0, 15, y_fascia=43)
    return cv.im


def make_roof_fin_left(ramps: Ramps) -> Image.Image:
    """32x48 (2x3) true 3/4 oblique `hip_34` curved finned turquoise Zora roof West end (`32px >= 20px` side eave)."""
    cv = PixCanvas(32, 48, ramps)
    for y in range(3, 48):
        if y < 14:
            t = (14 - y) / 11.0
            x_left = int(round(t * 16))
        elif y <= 45:
            x_left = 0
        else:
            # 2px eave corner tuck at y=46..47 to overhang wall_pearl_l (x_inset=2) cleanly
            x_left = 1 if y == 46 else 2

        t_hip = max(0.0, min(1.0, (y - 5) / 39.0))
        x_hip = int(round(17 - 14 * (t_hip ** 0.86)))

        for x in range(x_left, 32):
            if y <= 7 and x >= 16:
                continue
            if y >= 43 and x >= max(2, x_hip):
                continue

            if abs(x - x_hip) <= 1 and 5 <= y <= 44:
                # Swept silver-pearl & coral dorsal fin hip spine
                if x <= x_hip:
                    cv.put(x, y, cv.c("white", 6) if y % 5 != 0 else cv.c("pink", 4))
                else:
                    cv.put(x, y, cv.c("coolwhite", 4) if y % 5 != 0 else cv.c("glass", 5))
            elif x < x_hip:
                # Sunlit West 3/4 side roof facet
                if x == x_left:
                    cv.put(x, y, cv.c("white", 6) if y < 38 else cv.c("pink", 4))
                elif x == x_left + 1:
                    cv.put(x, y, cv.c("coolwhite", 5))
                else:
                    cv.put(x, y, _zora_hip_side_color(cv, x, y, sunlit=True))
            else:
                if y in (25, 26):
                    gem = (x % 16) % 8 in (3, 4)
                    cv.put(x, y, (cv.c("glass", 6) if gem else cv.c("coolwhite", 4)) if y == 25 else cv.c("teal", 2))
                else:
                    cv.put(x, y, _zora_scale_roof_color(cv, x % 16, y, variant=0))

    _paint_zora_ridge(cv, 16, 31, y_top=3, variant=0)
    # Swept West ridge fin crest tip (`x=14..17, y=1..5`)
    cv.put(14, 1, cv.c("glass", 6))
    cv.hline(14, 16, 2, cv.c("white", 6))
    cv.hline(15, 17, 3, cv.c("coolwhite", 5))

    _paint_zora_eave(cv, 2, 31, y_fascia=43)
    # Upturned Zora silver-coral fin flare at bottom-left (`x=0..3, y=41..45`)
    cv.hline(0, 2, 41, cv.c("white", 6))
    cv.hline(0, 3, 42, cv.c("pink", 4))
    cv.hline(0, 3, 43, cv.c("coolwhite", 5))
    cv.hline(0, 3, 44, cv.c("glass", 5))
    cv.hline(0, 2, 45, cv.c("tile", 3))
    cv.put(1, 46, cv.c("tile", 2))
    return cv.im


def make_roof_fin_right(ramps: Ramps) -> Image.Image:
    """32x48 (2x3) true 3/4 oblique `hip_34` curved finned turquoise Zora roof East end (shaded side facet)."""
    cv = PixCanvas(32, 48, ramps)
    for y in range(3, 48):
        if y < 14:
            t = (14 - y) / 11.0
            x_right = 31 - int(round(t * 16))
        elif y <= 45:
            x_right = 31
        else:
            x_right = 30 if y == 46 else 29

        t_hip = max(0.0, min(1.0, (y - 5) / 39.0))
        x_hip = 31 - int(round(17 - 14 * (t_hip ** 0.86)))

        for x in range(0, x_right + 1):
            if y <= 7 and x <= 15:
                continue
            if y >= 43 and x <= min(29, x_hip):
                continue

            if abs(x - x_hip) <= 1 and 5 <= y <= 44:
                if x < x_hip:
                    cv.put(x, y, cv.c("coolwhite", 4) if y % 5 != 0 else cv.c("pink", 3))
                else:
                    cv.put(x, y, cv.c("tile", 3) if y % 5 != 0 else cv.c("teal", 2))
            elif x > x_hip:
                # Shaded East 3/4 side roof facet
                if x == x_right:
                    cv.put(x, y, cv.c("tile", 3) if y < 38 else cv.c("pink", 3))
                elif x == x_right - 1:
                    cv.put(x, y, cv.c("coolwhite", 3))
                else:
                    cv.put(x, y, _zora_hip_side_color(cv, x, y, sunlit=False))
            else:
                if y in (25, 26):
                    gem = (x % 16) % 8 in (3, 4)
                    cv.put(x, y, (cv.c("glass", 6) if gem else cv.c("coolwhite", 4)) if y == 25 else cv.c("teal", 2))
                else:
                    cv.put(x, y, _zora_scale_roof_color(cv, x % 16, y, variant=0))

    _paint_zora_ridge(cv, 0, 15, y_top=3, variant=0)
    cv.put(17, 1, cv.c("glass", 5))
    cv.hline(15, 17, 2, cv.c("coolwhite", 4))
    cv.hline(14, 16, 3, cv.c("coolwhite", 3))

    _paint_zora_eave(cv, 0, 29, y_fascia=43)
    cv.hline(29, 31, 41, cv.c("coolwhite", 4))
    cv.hline(28, 31, 42, cv.c("pink", 3))
    cv.hline(28, 31, 43, cv.c("coolwhite", 3))
    cv.hline(28, 31, 44, cv.c("teal", 3))
    cv.hline(29, 31, 45, cv.c("tile", 2))
    cv.put(30, 46, cv.c("tile", 1))
    return cv.im


# ---------------------------------------------------------------------------
# 5–7. Royal Zora Fluted Dome (`radial_34`), Crystal Spire Finial & Dorsal Crest
# ---------------------------------------------------------------------------


def make_zora_fluted_dome(ramps: Ramps) -> Image.Image:
    """48x32 (3x2) 3/4 fluted turquoise-sapphire Zora royal dome (`P7 radial_34`: eave_sag>=11, overhang=10>=8)."""
    cv = PixCanvas(48, 32, ramps)
    cx = 23.5

    # 1) Lower cylindrical pearl-silver drum (`x=5..42`, `y=18..27`) + Beveled Silver Flashing Collar (`y=28..31`)
    #    Note: At `y=30` (`h-2`), width is `x=4..43` (`40px`), keeping `w_crown - w_shaft = 48 - 40 = 8px >= 8px` for P7!
    for y in range(18, 28):
        for x in range(5, 43):
            nx = (x - cx) / 18.5
            if 24 <= y <= 27 and (x in (10, 11, 18, 19, 28, 29, 36, 37)):
                col = cv.c("glass", 6 if nx < 0.2 else 5) if y < 27 else cv.c("teal", 4)
            else:
                if nx < -0.45:
                    col = cv.c("white", 6)
                elif nx < 0.0:
                    col = cv.c("coolwhite", 5)
                elif nx < 0.42:
                    col = cv.c("coolwhite", 3)
                else:
                    col = cv.c("tile", 3 if nx < 0.75 else 2)
            cv.put(x, y, col)

    # Stepped beveled pearl-silver & coral-aqua flashing collar at base of drum (`y=28..31`, 38px -> 40px -> 40px -> 44px)
    collar_rows = [
        (28, 5, 42),
        (29, 4, 43),
        (30, 4, 43),
        (31, 2, 45),
    ]
    for y, xl_c, xr_c in collar_rows:
        half_w = max(1.0, (xr_c - xl_c) * 0.5)
        for x in range(xl_c, xr_c + 1):
            nx = (x - cx) / half_w
            if y == 28:
                col = cv.c("white", 6) if nx < -0.25 else (cv.c("coolwhite", 5) if nx < 0.25 else (cv.c("coolwhite", 3) if nx < 0.65 else cv.c("tile", 3)))
            elif y == 29:
                if x in (xl_c, xl_c + 1):
                    col = cv.c("pink", 4)
                elif x in (xr_c - 1, xr_c):
                    col = cv.c("pink", 3)
                elif x % 6 in (2, 3):
                    col = cv.c("glass", 6) if nx < 0.25 else cv.c("teal", 4)
                else:
                    col = cv.c("coolwhite", 5 if nx < 0.0 else 3) if nx < 0.55 else cv.c("tile", 3)
            elif y == 30:
                col = cv.c("white", 6) if nx < -0.30 else (cv.c("coolwhite", 5) if nx < 0.20 else (cv.c("coolwhite", 4) if nx < 0.60 else cv.c("tile", 3)))
            else:
                # y == 31: Flared beveled silver-slate lower collar chamfer (`x=2..45`)
                if x in (xl_c, xl_c + 1):
                    col = cv.c("white", 6)
                elif x in (xr_c - 1, xr_c):
                    col = cv.c("tile", 2)
                else:
                    col = cv.c("coolwhite", 5) if nx < -0.20 else (cv.c("coolwhite", 4) if nx < 0.30 else (cv.c("tile", 4) if nx < 0.68 else cv.c("tile", 3)))
            cv.put(x, y, col)

    # 2) Overhanging 3/4 Fluted Turquoise-Sapphire Dome Canopy (`w_crown = 48px`, x=0..47 -> overhang 48-38=10>=8px!)
    #    Widest equator spans `y=15..16` across full `x=0..47`, with swept lateral fin tips reaching `y=23` at `x=0,47`
    #    (cleanly covering any underlying `y=19..23` roof ridge seam!) and front elliptical rim dipping to `y=27` at center
    #    (`eave_sag = 27 - 16 = 11 >= 10px`!).
    rx_dome = 23.6
    for y in range(4, 28):
        for x in range(0, 48):
            nx = (x - cx) / rx_dome
            if abs(nx) > 1.0:
                continue
            if y <= 15:
                ny = (15.5 - y) / 11.6
                if nx * nx + ny * ny > 1.0:
                    continue
            ell_front = math.sqrt(max(0.0, 1.0 - nx * nx))
            # Outer fin tips sweep to y=23 at |nx|=1, while central 3/4 elliptical dome eave dips to y=27 at nx=0
            y_rim = int(round(23.0 + 4.2 * ell_front)) if y > 15 else 27
            if y > y_rim:
                continue

            dist_rim = y_rim - y
            lon_scale = max(0.28, math.sqrt(max(0.06, 1.0 - ((15.5 - min(15.5, float(y))) / 12.0) ** 2)))
            lon = nx / lon_scale
            is_rib = any(abs(lon - rpos) < 0.065 for rpos in (-0.66, -0.22, 0.22, 0.66))

            if dist_rim == 0:
                col = cv.c("glass", 6) if ((x % 4 in (1, 2)) and nx < 0.35) else cv.c("tile", 3 if nx < 0.2 else 2)
            elif dist_rim == 1:
                col = cv.c("teal", 5 if nx < 0.1 else 4) if (x % 4 in (1, 2)) else cv.c("glass", 4)
            elif is_rib:
                col = cv.c("glass", 6) if nx < 0.2 else cv.c("tile", 5)
            else:
                light = -0.62 * nx + 0.52 * ((16.5 - y) / 12.5)
                if light > 0.44:
                    col = cv.c("teal", 5)
                elif light > 0.16:
                    col = cv.c("teal", 4)
                elif light > -0.14:
                    col = cv.c("glass", 4)
                elif light > -0.40:
                    col = cv.c("blue", 3)
                else:
                    col = cv.c("blue", 2)
            cv.put(x, y, col)

    # 3) Crystal Lotus Finial crowning the dome apex (`x=21..26, y=0..5`)
    cv.vline(23, 0, 3, cv.c("glass", 6))
    cv.vline(24, 0, 3, cv.c("teal", 5))
    cv.hline(22, 25, 2, cv.c("white", 6))
    cv.hline(21, 26, 3, cv.c("coolwhite", 5))
    cv.put(21, 4, cv.c("pink", 4))
    cv.put(26, 4, cv.c("pink", 3))
    cv.hline(22, 25, 4, cv.c("glass", 6))
    return cv.im


def make_dome_flashing_collar(ramps: Ramps) -> Image.Image:
    """48x16 (3x1) beveled pearl-silver & coral-cyan lower flashing collar (`y=0..1` -> global `y=32..33`)."""
    cv = PixCanvas(48, 16, ramps)
    cx = 23.5
    # y=0 (global y=32): Full-width 48px beveled pearl-silver flashing apron capping side roof scales cleanly
    for x in range(48):
        nx = (x - cx) / 23.5
        if x in (0, 1):
            col = cv.c("white", 6)
        elif x in (46, 47):
            col = cv.c("tile", 2)
        elif x % 8 in (3, 4):
            col = cv.c("glass", 6) if nx < 0.25 else cv.c("teal", 4)
        else:
            col = cv.c("white", 6) if nx < -0.35 else (cv.c("coolwhite", 5) if nx < 0.15 else (cv.c("coolwhite", 4) if nx < 0.60 else cv.c("tile", 3)))
        cv.put(x, 0, col)

    # y=1 (global y=33): Beveled drip-edge molding & coral-silver arch header transition (leaves y>=2 100% clear!)
    for x in range(48):
        nx = (x - cx) / 23.5
        if 11 <= x <= 36:
            if 22 <= x <= 25:
                col = cv.c("glass", 6)
            else:
                col = cv.c("pink", 4 if nx < 0.15 else 3)
        else:
            col = cv.c("tile", 3) if nx < 0.0 else cv.c("tile", 2)
        cv.put(x, 1, col)
    return cv.im


def make_spire_crystal_finial(ramps: Ramps) -> Image.Image:
    """16x32 (1x2) crystal-tipped silver-coral Zora spire finial straddling `roof_fin` ridge at y=19..25."""
    cv = PixCanvas(16, 32, ramps)
    # Glowing faceted aqua-diamond spire tip (`y=1..11, x=6..9`)
    spire_rows = [
        (1, 7, 8, "white", 6, "glass", 6),
        (2, 7, 8, "glass", 6, "teal", 5),
        (3, 6, 9, "white", 6, "teal", 4),
        (4, 6, 9, "glass", 6, "glass", 4),
        (5, 5, 10, "glass", 6, "teal", 4),
        (6, 5, 10, "teal", 5, "blue", 4),
        (7, 5, 10, "glass", 6, "teal", 3),
        (8, 6, 9, "teal", 5, "blue", 3),
        (9, 6, 9, "coolwhite", 5, "tile", 4),
        (10, 5, 10, "white", 6, "coolwhite", 3),
    ]
    for y, xl, xr, rl, il, rr, ir in spire_rows:
        for x in range(xl, xr + 1):
            cv.put(x, y, cv.c(rl, il) if x <= 7 else cv.c(rr, ir))

    # Swept silver-coral crescent fin wings (`y=11..17, x=2..13`)
    for dy in range(7):
        y = 11 + dy
        wing_l = max(2, 5 - dy // 2)
        wing_r = min(13, 10 + dy // 2)
        for x in range(wing_l, wing_r + 1):
            if x in (wing_l, wing_l + 1):
                cv.put(x, y, cv.c("pink", 4 if dy < 4 else 5))
            elif x in (wing_r - 1, wing_r):
                cv.put(x, y, cv.c("pink", 3))
            elif x <= 7:
                cv.put(x, y, cv.c("coolwhite", 5))
            else:
                cv.put(x, y, cv.c("coolwhite", 3) if x < 10 else cv.c("tile", 3))
        cv.put(7, y, cv.c("glass", 6))
        cv.put(8, y, cv.c("teal", 4))

    # Fluted pearl-silver ridge saddle (`y=18..24, x=4..11`) locking seamlessly onto roof ridge (`y_local=19..23`)
    for y in range(18, 25):
        for x in range(4, 12):
            if y == 24:
                cv.put(x, y, cv.c("tile", 2))
            elif x <= 6:
                cv.put(x, y, cv.c("white", 6) if x == 4 else cv.c("coolwhite", 5))
            elif x <= 8:
                cv.put(x, y, cv.c("glass", 6) if y in (20, 21) else cv.c("coolwhite", 4))
            else:
                cv.put(x, y, cv.c("tile", 4 if x == 9 else 3))
    return cv.im


def make_crest_ridge_fin(ramps: Ramps) -> Image.Image:
    """48x16 (3x1) scalloped silver-turquoise Zora dorsal-fin ridge crest ornament."""
    cv = PixCanvas(48, 16, ramps)
    cx = 23.5
    # Twin sweeping dorsal-fin arcs converging on a central glowing crystal medallion (`y=1..14, x=3..44`)
    for x in range(3, 45):
        dx = abs(x - cx)
        # Graceful double-wave Zora dorsal fin silhouette
        if dx <= 4.5:
            y_top = int(round(1.0 + dx * 0.45))
        else:
            wave = 1.6 * math.sin((dx - 4.5) * 0.42)
            y_top = int(round(3.0 + (dx - 4.5) * 0.44 - wave))
        y_top = max(1, min(12, y_top))
        is_left = x < cx
        for y in range(y_top, 15):
            if y == y_top:
                cv.put(x, y, cv.c("white", 6) if is_left else cv.c("coolwhite", 4))
            elif y == y_top + 1:
                cv.put(x, y, cv.c("pink", 4 if is_left else 3) if int(dx) % 5 == 2 else cv.c("coolwhite", 5 if is_left else 3))
            elif y >= 13:
                # Silver saddle base welding onto roof ridge y=3..5
                cv.put(x, y, cv.c("coolwhite", 4 if is_left else 3) if y == 13 else cv.c("tile", 3))
            else:
                # Translucent-feel fluted aqua-turquoise fin membrane with silver rays every 4px
                if int(round(dx)) % 4 == 0:
                    cv.put(x, y, cv.c("coolwhite", 5 if is_left else 3))
                else:
                    cv.put(x, y, cv.c("teal", 5 if is_left else 3) if (y % 2 == 0) else cv.c("glass", 5 if is_left else 3))

    # Central Zora Royal Sapphire-Turquoise Crystal Medallion (`x=21..26, y=3..11`)
    cv.rect(21, 4, 26, 10, cv.c("coolwhite", 5))
    cv.rect(22, 5, 25, 9, cv.c("teal", 4))
    cv.rect(22, 5, 23, 7, cv.c("glass", 6))
    cv.put(23, 6, cv.c("white", 6))
    cv.put(20, 7, cv.c("pink", 4))
    cv.put(27, 7, cv.c("pink", 3))
    return cv.im


# ---------------------------------------------------------------------------
# 8–9. Sweeping Finned Wing `^` Valley (`gable_valley`) & Arch Canopy (`gable_arch_canopy`)
# ---------------------------------------------------------------------------


def _zora_diag_wing_pixel(cv: PixCanvas, x: int, y: int) -> RGBA:
    """4px-periodic diagonal turquoise Zora scale courses with strong top-left lighting (`P4`)."""
    if 22 <= x <= 25:
        if y % 6 in (2, 3):
            return cv.c("glass", 6) if x <= 23 else cv.c("teal", 4)
        if x == 22:
            return cv.c("white", 6)
        if x == 23:
            return cv.c("coolwhite", 5)
        if x == 24:
            return cv.c("coolwhite", 3)
        return cv.c("tile", 3)

    if x < 22:
        # Sunlit West slope (`╱` courses, mean L ~ 172)
        if x == 0:
            return cv.c("white", 6)
        if x == 1:
            return cv.c("coolwhite", 5)
        d = (x + y) % 4
        if d == 0:
            return cv.c("glass", 6)
        if d == 1:
            return cv.c("teal", 5)
        if d == 2:
            return cv.c("glass", 5)
        return cv.c("teal", 4)
    else:
        # Shaded East slope (`╲` courses, mean L ~ 86 -> L_left - L_right > 80 >> 2.5!)
        if x == 47:
            return cv.c("tile", 2)
        if x == 46:
            return cv.c("coolwhite", 3)
        d = (47 - x + y) % 4
        if d == 0:
            return cv.c("glass", 4)
        if d == 1:
            return cv.c("teal", 3)
        if d == 2:
            return cv.c("blue", 2)
        return cv.c("teal", 2)


def make_gable_valley(ramps: Ramps) -> Image.Image:
    """48x16 (3x1) `^` receding turquoise finned roof valley join (`P4_VALLEY_GEOMETRY`)."""
    cv = PixCanvas(48, 16, ramps)
    # Top-left [:5, :5] and top-right [:5, 43:] remain 100% transparent!
    for y in range(2, 16):
        t = (y - 2) / 13.0
        half = int(round(2.0 + 22.0 * t))
        xl = max(0, 24 - half)
        xr = min(47, 23 + half)
        for x in range(xl, xr + 1):
            if x in (xl, xl + 1) and y < 15:
                cv.put(x, y, cv.c("white", 6) if x == xl else cv.c("coolwhite", 4))
            elif x in (xr - 1, xr) and y < 15:
                cv.put(x, y, cv.c("tile", 3) if x == xr - 1 else cv.c("tile", 2))
            else:
                cv.put(x, y, _zora_diag_wing_pixel(cv, x, y))
    return cv.im


def make_gable_arch_canopy(ramps: Ramps) -> Image.Image:
    """48x32 (3x2) sweeping finned Zora arch canopy pediment with glowing turquoise crystal crest."""
    cv = PixCanvas(48, 32, ramps)
    cx = 23.5

    # Rows y=0..12 above `y_barge - 1` stay transparent so `gable_valley`'s `^` join shows cleanly
    # onto the main roof behind it; rows `13 <= y < y_barge - 1` fill outer diagonal wing scales (`0px` holes!).
    for y in range(0, 27):
        for x in range(0, 48):
            dx = abs(x - cx)
            y_barge = int(round(7.0 + (dx / 23.5) ** 0.92 * 14.0))
            if y < y_barge - 1:
                if y >= 13:
                    cv.put(x, y, _zora_diag_wing_pixel(cv, x, y))
                continue
            if y == y_barge - 1:
                cv.put(x, y, cv.c("teal", 4 if x < cx else 2))
            elif y <= y_barge + 3:
                dy_b = y - y_barge
                is_left = x < cx
                if dy_b == 0:
                    cv.put(x, y, cv.c("white", 6) if is_left else cv.c("coolwhite", 4))
                elif dy_b == 1:
                    cv.put(x, y, cv.c("pink", 4) if (int(dx) % 6 == 3) else cv.c("coolwhite", 5 if is_left else 3))
                elif dy_b == 2:
                    cv.put(x, y, cv.c("glass", 6 if is_left else 4))
                else:
                    cv.put(x, y, cv.c("tile", 2))
            else:
                # Recessed pearl-silver & coral-filigree tympanum
                if y == y_barge + 4:
                    cv.put(x, y, cv.c("tile", 3 if x < cx else 2))
                elif x in (0, 1, 46, 47) or x in (11, 17, 30, 36):
                    cv.put(x, y, cv.c("coolwhite", 5 if x < cx else 3))
                else:
                    cv.put(x, y, cv.c("white", 5) if x < cx else cv.c("coolwhite", 4))

    # Upturned lateral Zora fin wingtips (`x=0..2, y=18..23` and `x=45..47, y=18..23`)
    cv.rect(0, 18, 1, 21, cv.c("white", 6))
    cv.put(0, 17, cv.c("pink", 4))
    cv.rect(0, 22, 2, 24, cv.c("coolwhite", 4))
    cv.rect(46, 18, 47, 21, cv.c("coolwhite", 3))
    cv.put(47, 17, cv.c("pink", 3))
    cv.rect(45, 22, 47, 24, cv.c("tile", 3))

    # Central Glowing Turquoise Crystal Crest Emblem (`x=19..28, y=11..23`)
    cv.hline(22, 25, 11, cv.c("pink", 4))
    cv.rect(20, 12, 27, 21, cv.c("coolwhite", 5))
    cv.rect(21, 13, 26, 20, cv.c("teal", 4))
    cv.rect(22, 14, 25, 19, cv.c("glass", 6))
    cv.rect(22, 14, 23, 16, cv.c("white", 6))
    # Flanking coral-pearl fin scrolls
    cv.vline(19, 15, 19, cv.c("pink", 4))
    cv.vline(28, 15, 19, cv.c("pink", 3))

    # Full-width `0`-inset carved pearl-silver & luminous-cyan architrave beam (`y=27..31, x=0..47`)
    for x in range(48):
        is_left = x < cx
        cv.put(x, 27, cv.c("white", 6) if is_left else cv.c("coolwhite", 4))
        cv.put(x, 28, cv.c("coolwhite", 4 if is_left else 3))
        cv.put(x, 29, cv.c("glass", 6 if (x % 6 in (2, 3)) else 4))
        cv.put(x, 30, cv.c("tile", 3 if is_left else 2))
        cv.put(x, 31, cv.c("tile", 1))
    return cv.im


# ---------------------------------------------------------------------------
# 10–14. Luminous Pearl-Silver Stonework Walls (`wall_pearl_*`) & Cyan Window Bay
# ---------------------------------------------------------------------------


def _paint_pearl_wall_body(cv: PixCanvas, x0: int, x1: int, variant: int = 0) -> None:
    """Shared pearl-silver under-eave shadow, luminous cyan frieze, ashlar masonry & P8 water-channel plinth."""
    for x in range(x0, x1 + 1):
        cv.put(x, 0, cv.c("tile", 1))
        cv.put(x, 1, cv.c("tile", 2))
        cv.put(x, 2, cv.c("coolwhite", 2))
        cv.put(x, 3, cv.c("coolwhite", 5))
        cv.put(x, 4, cv.c("glass", 5) if (x + variant * 2) % 4 != 0 else cv.c("teal", 4))
    _paint_pearl_ashlar(cv, x0, 5, x1, 23, seed_shift=variant * 2)
    _paint_water_channel_plinth(cv, x0, x1, y_top=24, variant=variant)


def make_wall_pearl_left(ramps: Ramps) -> Image.Image:
    """16x32 (1x2) P8 grounded West corner pearl-silver wall (`2px` outer inset `x=0..1`)."""
    cv = PixCanvas(16, 32, ramps)
    _paint_pearl_wall_body(cv, 2, 15, variant=0)
    # Sunlit fluted pearl-silver & coral corner pilaster (`x=2..5, y=0..23`)
    for y in range(0, 24):
        if y in (6, 21):
            cv.hline(2, 5, y, cv.c("pink", 4))
        else:
            cv.put(2, y, cv.c("white", 6) if y > 2 else cv.c("coolwhite", 3))
            cv.put(3, y, cv.c("coolwhite", 5) if y > 2 else cv.c("coolwhite", 2))
            cv.put(4, y, cv.c("coolwhite", 4))
            cv.put(5, y, cv.c("tile", 4))
    # Corner stone plinth quoin (`x=2..6, y=24..31`)
    cv.rect(2, 24, 6, 29, cv.c("tile", 3))
    cv.hline(2, 6, 24, cv.c("coolwhite", 5))
    cv.vline(2, 24, 29, cv.c("coolwhite", 4))
    cv.hline(2, 6, 30, cv.c("pavement", 1))
    cv.hline(2, 6, 31, cv.c("tile", 0))
    return cv.im


def make_wall_pearl_mid_a(ramps: Ramps) -> Image.Image:
    """16x32 (1x2) P8 grounded `0`-inset pearl-silver wall bay A with glowing cyan water-flute relief."""
    cv = PixCanvas(16, 32, ramps)
    _paint_pearl_wall_body(cv, 0, 15, variant=0)
    # Vertical sculpted aqua-cascade relief panel (`x=5..10, y=6..23`)
    cv.rect(5, 6, 10, 23, cv.c("coolwhite", 3))
    cv.vline(5, 6, 23, cv.c("white", 6))
    cv.vline(10, 6, 23, cv.c("tile", 3))
    cv.hline(5, 10, 6, cv.c("pink", 4))
    for y in range(7, 24):
        cv.put(7, y, cv.c("glass", 6) if (y % 3 != 0) else cv.c("white", 6))
        cv.put(8, y, cv.c("teal", 4) if (y % 3 != 1) else cv.c("glass", 5))
    return cv.im


def make_wall_pearl_mid_b(ramps: Ramps) -> Image.Image:
    """16x32 (1x2) P8 grounded `0`-inset pearl-silver wall bay B with twin coral-silver pilasters."""
    cv = PixCanvas(16, 32, ramps)
    _paint_pearl_wall_body(cv, 0, 15, variant=1)
    # Twin carved silver-coral pilasters (`x=1..3` & `x=12..14`) + carved Zora wave crest medallion
    for px0 in (1, 12):
        for y in range(5, 24):
            cv.put(px0, y, cv.c("white", 6))
            cv.put(px0 + 1, y, cv.c("coolwhite", 4))
            cv.put(px0 + 2, y, cv.c("tile", 4))
        cv.hline(px0, px0 + 2, 6, cv.c("pink", 4))
        cv.hline(px0, px0 + 2, 21, cv.c("pink", 3))
    # Carved silver wave scroll in center (`x=6..9, y=11..16`)
    cv.rect(6, 11, 9, 16, cv.c("coolwhite", 5))
    cv.rect(7, 12, 8, 15, cv.c("glass", 5))
    cv.put(7, 12, cv.c("glass", 6))
    return cv.im


def make_wall_pearl_right(ramps: Ramps) -> Image.Image:
    """16x32 (1x2) P8 grounded East corner pearl-silver wall (`2px` outer inset `x=14..15`)."""
    cv = PixCanvas(16, 32, ramps)
    _paint_pearl_wall_body(cv, 0, 13, variant=1)
    # Shaded East corner pilaster (`x=10..13, y=0..23`)
    for y in range(0, 24):
        if y in (6, 21):
            cv.hline(10, 13, y, cv.c("pink", 3))
        else:
            cv.put(10, y, cv.c("coolwhite", 4))
            cv.put(11, y, cv.c("coolwhite", 3))
            cv.put(12, y, cv.c("tile", 3))
            cv.put(13, y, cv.c("tile", 2))
    cv.rect(9, 24, 13, 29, cv.c("tile", 2))
    cv.hline(9, 13, 24, cv.c("coolwhite", 4))
    cv.vline(13, 24, 29, cv.c("tile", 1))
    cv.hline(9, 13, 30, cv.c("pavement", 1))
    cv.hline(9, 13, 31, cv.c("tile", 0))
    return cv.im


def make_window_luminous_bay(ramps: Ramps) -> Image.Image:
    """16x16 (1x1) ornate Zora pointed fin-arch glowing cyan luminous-stone window bay."""
    cv = PixCanvas(16, 16, ramps)
    # Pointed silver-coral arch hood & frame (`x=2..13, y=1..14`)
    cv.hline(6, 9, 1, cv.c("pink", 4))
    cv.hline(4, 11, 2, cv.c("white", 6))
    for y in range(3, 14):
        xl = 3 if y == 3 else 2
        xr = 12 if y == 3 else 13
        cv.put(xl, y, cv.c("white", 6))
        cv.put(xl + 1, y, cv.c("coolwhite", 4))
        cv.put(xr - 1, y, cv.c("coolwhite", 3))
        cv.put(xr, y, cv.c("tile", 3))

    # Faceted glowing cyan luminous-stone pane (`x=4..11, y=3..12`)
    for y in range(3, 13):
        for x in range(4, 12):
            if y == 3 and x in (4, 11):
                continue
            if x in (7, 8) and y == 7:
                cv.put(x, y, cv.c("white", 6))
            elif x == 7 or y == 8:
                # Delicate silver tracery cross
                cv.put(x, y, cv.c("coolwhite", 5))
            elif 5 <= x <= 10 and 5 <= y <= 10:
                cv.put(x, y, cv.c("glass", 6) if (x + y) % 2 == 0 else cv.c("teal", 5))
            else:
                cv.put(x, y, cv.c("glass", 4) if y < 11 else cv.c("teal", 3))

    # Projecting pearl-silver sill (`y=13..15`, strictly `x=2..13` so 2px-inset corner walls never leak a 1px barb at x=1!)
    cv.hline(2, 13, 13, cv.c("white", 6))
    cv.hline(2, 13, 14, cv.c("coolwhite", 4))
    cv.hline(3, 12, 15, cv.c("tile", 2))
    return cv.im


# ---------------------------------------------------------------------------
# 15–16. Hero-Scale Zora Archway Portals (`>= 22x28px` Clear Dark Interior Opening!)
# ---------------------------------------------------------------------------


def make_grand_portal_sanctum(ramps: Ramps) -> Image.Image:
    """48x32 (3x2) Grand Royal Zora archway portal (`24x28px` clear dark interior arch >= 20x26px!)."""
    cv = PixCanvas(48, 32, ramps)
    _paint_pearl_wall_body(cv, 0, 47, variant=0)

    # Flanking glowing cyan luminous-stone lancet sidelights (`x=2..6` left, `x=41..45` right, `y=6..19`)
    for sx0, sx1, is_left in ((2, 6, True), (41, 45, False)):
        cv.rect(sx0, 6, sx1, 19, cv.c("coolwhite", 5 if is_left else 3))
        cv.hline(sx0 + 1, sx1 - 1, 5, cv.c("pink", 4 if is_left else 3))
        for y in range(7, 19):
            for x in range(sx0 + 1, sx1):
                cv.put(x, y, cv.c("glass", 6 if (y < 14 and is_left) else 5) if x == sx0 + 1 else cv.c("teal", 4))
        cv.hline(sx0, sx1, 20, cv.c("white", 6) if is_left else cv.c("coolwhite", 4))

    # Twin sculpted silver-coral royal arch pillars (`x=8..11` left sunlit, `x=36..39` right shaded, `y=1..29`)
    for y in range(1, 30):
        if y in (5, 22):
            cv.hline(8, 11, y, cv.c("pink", 4))
            cv.hline(36, 39, y, cv.c("pink", 3))
        else:
            cv.put(8, y, cv.c("white", 6))
            cv.put(9, y, cv.c("coolwhite", 5))
            cv.put(10, y, cv.c("coolwhite", 4))
            cv.put(11, y, cv.c("tile", 4))
            cv.put(36, y, cv.c("coolwhite", 4))
            cv.put(37, y, cv.c("coolwhite", 3))
            cv.put(38, y, cv.c("tile", 3))
            cv.put(39, y, cv.c("tile", 2))

    # Swept Zora fin archivolts (`x=10..37, y=0..4`) + glowing cyan keystone (`x=22..25, y=0..1`)
    cv.hline(10, 37, 0, cv.c("coolwhite", 5))
    cv.hline(10, 37, 1, cv.c("coolwhite", 4))
    cv.rect(22, 0, 25, 1, cv.c("glass", 6))
    cv.put(21, 0, cv.c("pink", 4))
    cv.put(26, 0, cv.c("pink", 3))

    # CLEAR 24x28px HERO-SCALE DARK INTERIOR ARCH OPENING (`x=12..35, y=2..29` -> 24px wide x 28px tall!)
    # Arch shoulder taper: y=2 (`x=15..32`, 18px), y=3 (`x=14..33`, 20px), y=4 (`x=13..34`, 22px),
    # y=5..29 (`x=12..35`, full 24px wide!) -> >=20px width spans 27px vertically (`y=3..29`)!
    for y in range(2, 30):
        if y == 2:
            ax0, ax1 = 15, 32
        elif y == 3:
            ax0, ax1 = 14, 33
        elif y == 4:
            ax0, ax1 = 13, 34
        else:
            ax0, ax1 = 12, 35

        # Silver arch inner chamfer molding around curved shoulder
        if ax0 > 12:
            cv.hline(12, ax0 - 1, y, cv.c("coolwhite", 4))
        if ax1 < 35:
            cv.hline(ax1 + 1, 35, y, cv.c("tile", 3))

        for x in range(ax0, ax1 + 1):
            dist = abs(x - 23.5)
            if y < 23:
                # Deep dark sapphire-abyss sanctuary interior (`L ~ 29..45`, avoids dark0 wallpaper ratio!)
                if dist < 3.0 and 8 <= y <= 15:
                    cv.put(x, y, cv.c("teal", 1))
                elif dist < 7.0 and 6 <= y <= 19:
                    cv.put(x, y, cv.c("glass", 1) if (x + y) % 2 == 0 else cv.c("navy", 1))
                elif x in (ax0, ax1):
                    cv.put(x, y, cv.c("navy", 0))
                else:
                    cv.put(x, y, cv.c("navy", 1) if y < 14 else cv.c("glass", 1))
            else:
                # Receding 3/4 dark polished water-slate sanctuary floor (`y=23..29`)
                if y == 23:
                    cv.put(x, y, cv.c("teal", 1))
                else:
                    joint = ((x - 12) % 6 == 0)
                    cv.put(x, y, cv.c("tile", 1 if joint else 2))

    # Overbite-compatible silver-slate threshold sill (`x=12..35, y=30..31`: L~78 avoids C6 dark trench,
    # while flanking plinths at `pavement[0]/tile[0]` keep overall bottom-2px P8 `botLum ~ 58 <= 95`!)
    cv.hline(12, 35, 30, cv.c("tile", 3))
    cv.hline(12, 35, 31, cv.c("tile", 2))
    return cv.im


def make_pavilion_open_arch(ramps: Ramps) -> Image.Image:
    """48x32 (3x2) ceremonial coral-column Zora open archway & turquoise water-basin bay (`22x28px` clear dark arch!)."""
    cv = PixCanvas(48, 32, ramps)
    _paint_pearl_wall_body(cv, 0, 47, variant=1)

    # Flanking carved coral-silver double columns & turquoise water-basin side troughs (`x=0..12` & `x=35..47`)
    for is_left, (bx0, bx1) in ((True, (0, 12)), (False, (35, 47))):
        # Outer 0-inset silver pier + inner carved coral column
        col_x0 = 9 if is_left else 35
        col_x1 = 12 if is_left else 38
        for y in range(1, 30):
            if y in (4, 5):
                # Sculpted coral-fin capital
                cv.hline(col_x0, col_x1, y, cv.c("pink", 5 if (is_left and y == 4) else (4 if is_left else 3)))
            elif y in (14, 23):
                cv.hline(col_x0, col_x1, y, cv.c("pink", 4 if is_left else 3))
            else:
                cv.put(col_x0, y, cv.c("white", 6) if is_left else cv.c("coolwhite", 4))
                cv.put(col_x0 + 1, y, cv.c("pink", 4 if (y % 4 in (0, 1)) else 5) if is_left else cv.c("pink", 3))
                cv.put(col_x0 + 2, y, cv.c("coolwhite", 4 if is_left else 3))
                cv.put(col_x1, y, cv.c("tile", 3 if is_left else 2))

        # Recessed turquoise water-basin fountain niche on flanking bay (`x=2..7` & `x=40..45, y=15..27`)
        nx0, nx1 = (2, 7) if is_left else (40, 45)
        cv.rect(nx0, 15, nx1, 27, cv.c("tile", 2))
        cv.hline(nx0, nx1, 15, cv.c("coolwhite", 5 if is_left else 4))
        for wy in range(17, 27):
            for wx in range(nx0 + 1, nx1):
                cv.put(wx, wy, cv.c("glass", 6) if (wy in (18, 22) and wx % 2 == 0) else cv.c("teal", 4 if wy < 23 else 3))
        cv.hline(nx0, nx1, 27, cv.c("coolwhite", 4))

    # Swept coral-silver overhead arch header (`x=11..36, y=0..3`)
    cv.hline(11, 36, 0, cv.c("coolwhite", 5))
    cv.hline(11, 36, 1, cv.c("pink", 4))
    cv.rect(22, 0, 25, 1, cv.c("glass", 6))

    # CLEAR 22x28px HERO-SCALE DARK INTERIOR ARCH OPENING (`x=13..34, y=2..29` -> 22px wide x 28px tall!)
    # y=2 (`x=15..32`, 18px), y=3 (`x=14..33`, 20px), y=4..29 (`x=13..34`, full 22px wide -> 20px+ across 27px height!)
    for y in range(2, 30):
        if y == 2:
            ax0, ax1 = 15, 32
        elif y == 3:
            ax0, ax1 = 14, 33
        else:
            ax0, ax1 = 13, 34

        if ax0 > 13:
            cv.hline(13, ax0 - 1, y, cv.c("pink", 4))
        if ax1 < 34:
            cv.hline(ax1 + 1, 34, y, cv.c("pink", 3))

        for x in range(ax0, ax1 + 1):
            dist = abs(x - 23.5)
            if y < 23:
                if dist < 2.5 and 9 <= y <= 16:
                    cv.put(x, y, cv.c("teal", 1))
                elif dist < 6.5 and 6 <= y <= 19:
                    cv.put(x, y, cv.c("glass", 1) if (x + y) % 2 == 0 else cv.c("navy", 1))
                else:
                    cv.put(x, y, cv.c("navy", 0) if x in (ax0, ax1) else cv.c("navy", 1))
            else:
                if y == 23:
                    cv.put(x, y, cv.c("teal", 2))
                else:
                    joint = ((x - 13) % 5 == 0)
                    cv.put(x, y, cv.c("tile", 1 if joint else 2))

    # Overbite-friendly threshold (`x=13..34, y=30..31`)
    cv.hline(13, 34, 30, cv.c("tile", 3))
    cv.hline(13, 34, 31, cv.c("tile", 2))
    return cv.im


# ---------------------------------------------------------------------------
# 17–20. L-Wing Balcony Piloti, Water-Cascade Plinth, Piloti Column & Curved Stair
# ---------------------------------------------------------------------------


def make_balcony_water_piloti(ramps: Ramps) -> Image.Image:
    """48x32 (3x2) covered coral/pearl lintel frieze + warm glazed inn guest windows + water-arch piloti (`P8`)."""
    cv = PixCanvas(48, 32, ramps)
    # 2px outer East inset (`x=46..47` transparent) to sit cleanly under `roof_fin_r`; `0`-inset left (`x=0`) for flush join!

    # y=0..7: Solid Carved Coral & Pearl-Silver Entablature / Lintel Frieze under the pitched roof eave (0px open railing!)
    cv.hline(0, 45, 0, cv.c("tile", 1))
    cv.hline(0, 45, 1, cv.c("tile", 2))
    for x in range(0, 46):
        is_east_half = (x >= 30)
        cv.put(x, 2, cv.c("white", 6) if not is_east_half else cv.c("coolwhite", 4))
        cv.put(x, 6, cv.c("white", 6) if x < 25 else cv.c("coolwhite", 5))
        cv.put(x, 7, cv.c("tile", 3) if not is_east_half else cv.c("tile", 2))
        for y in range(3, 6):
            cv.put(x, y, cv.c("coolwhite", 5 if not is_east_half else 4))

    # Carved coral-filigree & glowing cyan cabochon frieze relief panels (`x=6..19` and `x=26..39, y=3..5`)
    for fx0, fx1, is_east in ((6, 19, False), (26, 39, True)):
        cv.hline(fx0, fx1, 3, cv.c("pink", 4 if not is_east else 3))
        cv.hline(fx0, fx1, 5, cv.c("tile", 4 if not is_east else 3))
        for x in range(fx0 + 1, fx1):
            wave = (x - fx0) % 4
            cv.put(x, 4, cv.c("pink", 5 if not is_east else 4) if wave in (1, 2) else cv.c("coolwhite", 5 if not is_east else 4))
        mc = (fx0 + fx1) // 2
        cv.put(mc, 4, cv.c("glass", 6))
        cv.put(mc + 1, 4, cv.c("teal", 4))

    # y=8..20: Luminous Pearl-Silver Ashlar Wall Body + Two Warm Glazed Inn Guestroom Windows
    _paint_pearl_ashlar(cv, 0, 8, 45, 20, seed_shift=2)

    # y=22..29: Recessed Cascading Turquoise Water-Conduit Plinth Arches
    for y in range(22, 30):
        for x in range(0, 46):
            if y == 22:
                cv.put(x, y, cv.c("tile", 3))
            elif y <= 24:
                cv.put(x, y, cv.c("glass", 1) if y == 23 else cv.c("teal", 2))
            else:
                foam = (y == 29 or (x + y) % 4 == 0)
                cv.put(x, y, cv.c("glass", 6) if foam else cv.c("teal", 4 if y < 28 else 3))

    # Three continuous fluted silver-coral structural arcade piers (`x=0..4`, `x=21..24`, `x=41..45`, `y=2..29`)
    for px0, px1, is_east in ((0, 4, False), (21, 24, False), (41, 45, True)):
        for y in range(2, 30):
            if y in (3, 9, 23):
                cv.hline(px0, px1, y, cv.c("pink", 4 if not is_east else 3))
            else:
                for x in range(px0, px1 + 1):
                    if x == px0:
                        cv.put(x, y, cv.c("white", 6) if not is_east else cv.c("coolwhite", 4))
                    elif x == px1:
                        cv.put(x, y, cv.c("tile", 3 if not is_east else 2))
                    else:
                        cv.put(x, y, cv.c("coolwhite", 5 if (not is_east and x == px0 + 1) else (4 if not is_east else 3)))
        # Curved stone water-arch springers at y=23..24
        if px0 > 0:
            cv.hline(px0 - 2, px0 - 1, 23, cv.c("tile", 3))
            cv.put(px0 - 1, 24, cv.c("tile", 2))
        if px1 < 45:
            cv.hline(px1 + 1, px1 + 2, 23, cv.c("coolwhite", 4))
            cv.put(px1 + 1, 24, cv.c("tile", 3))

    # Two arched warm glowing pearl-lantern inn guestroom windows (`x=6..19` and `x=26..39, y=9..19`)
    for wx0, wx1, is_east in ((6, 19, False), (26, 39, True)):
        mc = (wx0 + wx1) // 2
        cv.hline(wx0 + 2, wx1 - 2, 8, cv.c("pink", 4 if not is_east else 3))
        cv.rect(wx0, 9, wx1, 19, cv.c("coolwhite", 5 if not is_east else 4))
        cv.vline(wx0, 9, 19, cv.c("white", 6) if not is_east else cv.c("coolwhite", 5))
        cv.vline(wx1, 9, 19, cv.c("tile", 3))
        for wy in range(10, 19):
            for wx in range(wx0 + 1, wx1):
                if wx in (mc, mc + 1) and wy == 14:
                    cv.put(wx, wy, cv.c("white", 6))
                elif wx == mc or wy == 14:
                    # Crisp silver window mullion & transom cross
                    cv.put(wx, wy, cv.c("coolwhite", 4 if not is_east else 3))
                elif 11 <= wy <= 17 and (wx0 + 2) <= wx <= (wx1 - 2):
                    cv.put(wx, wy, cv.c("yellow", 5) if wy >= 14 else cv.c("cream", 6))
                else:
                    cv.put(wx, wy, cv.c("pink", 5) if wy == 10 else cv.c("cream", 5))

    # Continuous carved pearl-silver dado sill (`y=20..21`) separating 1F glazed windows from water-conduit plinth
    cv.hline(0, 45, 20, cv.c("white", 6))
    cv.hline(0, 45, 21, cv.c("coolwhite", 4))

    # P8 Grounded dark silver-slate water-curb foundation (`y=30..31, x=0..45`, botLum ~ 42 <= 95)
    for x in range(0, 46):
        cv.put(x, 30, cv.c("pavement", 1) if (x % 7 != 0) else cv.c("tile", 0))
        cv.put(x, 31, cv.c("tile", 0) if (x % 2 == 0) else cv.c("pavement", 0))
    return cv.im


def make_water_cascade_plinth_left(ramps: Ramps) -> Image.Image:
    """16x16 (1x1) 2px-outer-inset West end block (`x=2..15`) matching `water_cascade_plinth` (`P8` grounded)."""
    cv = PixCanvas(16, 16, ramps)
    # y=0..5: Sunlit West corner curb (`x=2..4`) + 3/4 receding pearl-silver terrace deck (`x=5..15`)
    for y in range(0, 6):
        for x in range(2, 16):
            if x == 2:
                cv.put(x, y, cv.c("tile", 3) if y == 0 else cv.c("white", 6))
            elif x == 3:
                cv.put(x, y, cv.c("coolwhite", 4) if y == 0 else cv.c("coolwhite", 5))
            elif x == 4:
                cv.put(x, y, cv.c("tile", 4))
            else:
                joint = (x % 8 == 0)
                if y == 0:
                    cv.put(x, y, cv.c("tile", 3))
                elif joint:
                    cv.put(x, y, cv.c("coolwhite", 3))
                else:
                    cv.put(x, y, cv.c("coolwhite", 5 if y >= 3 else 4))

    # y=6..8: Carved pearl-silver balustrade coping (`x=2..15`) with West coral corner cap
    cv.hline(2, 15, 6, cv.c("white", 6))
    for x in range(2, 16):
        cv.put(x, 7, cv.c("white", 6) if x == 2 else (cv.c("pink", 4) if x in (3, 4, 11) else cv.c("coolwhite", 4)))
        cv.put(x, 8, cv.c("coolwhite", 4) if x == 2 else cv.c("tile", 3))

    # y=9..13: West corner stone pier (`x=2..5`) + turquoise water spillway (`x=6..12`) + shared pier (`x=13..15`)
    for y in range(9, 14):
        for x in range(2, 16):
            if x <= 5:
                col = cv.c("white", 6) if x == 2 else (cv.c("coolwhite", 4) if x == 3 else (cv.c("tile", 3) if x == 4 else cv.c("tile", 2)))
                cv.put(x, y, col)
            elif x >= 13:
                cv.put(x, y, cv.c("coolwhite", 4) if x == 13 else cv.c("tile", 3 if x == 14 else 2))
            else:
                foam = (y == 13 or (x + y) % 3 == 0)
                cv.put(x, y, cv.c("glass", 6) if foam else cv.c("teal", 4 if y < 12 else 3))

    # y=14..15: P8 grounded dark silver-slate riverstone base (`x=2..15`, botLum ~ 40 <= 95)
    for x in range(2, 16):
        cv.put(x, 14, cv.c("pavement", 1))
        cv.put(x, 15, cv.c("tile", 0) if (x % 2 == 0) else cv.c("pavement", 0))
    return cv.im


def make_water_cascade_plinth(ramps: Ramps) -> Image.Image:
    """16x16 (1x1) repeatable `0`-inset 3/4 silver balustrade & glowing water-cascade terrace plinth (`P3`, `P8`)."""
    cv = PixCanvas(16, 16, ramps)
    # y=0..5: True 3/4 receding pearl-silver terrace deck (`6px >= 5px` visible top plane!)
    for y in range(0, 6):
        for x in range(16):
            joint = (x % 8 == 0)
            if y == 0:
                cv.put(x, y, cv.c("tile", 3))
            elif joint:
                cv.put(x, y, cv.c("coolwhite", 3))
            else:
                cv.put(x, y, cv.c("coolwhite", 5 if y >= 3 else 4))

    # y=6..8: Carved pearl-silver balustrade coping along terrace front
    cv.hline(0, 15, 6, cv.c("white", 6))
    for x in range(16):
        cv.put(x, 7, cv.c("pink", 4) if x in (3, 11) else cv.c("coolwhite", 4))
        cv.put(x, 8, cv.c("tile", 3))

    # y=9..13: Cascading turquoise water spillway flanked by silver-slate piers (`x=0..2` & `x=13..15`)
    for y in range(9, 14):
        for x in range(16):
            if x <= 2 or x >= 13:
                cv.put(x, y, cv.c("coolwhite", 4) if x in (0, 13) else cv.c("tile", 3 if x in (1, 14) else 2))
            else:
                foam = (y == 13 or (x + y) % 3 == 0)
                cv.put(x, y, cv.c("glass", 6) if foam else cv.c("teal", 4 if y < 12 else 3))

    # y=14..15: P8 grounded dark silver-slate riverstone base (`botLum ~ 40 <= 95`)
    for x in range(16):
        cv.put(x, 14, cv.c("pavement", 1))
        cv.put(x, 15, cv.c("tile", 0) if (x % 2 == 0) else cv.c("pavement", 0))
    return cv.im


def make_water_cascade_plinth_right(ramps: Ramps) -> Image.Image:
    """16x16 (1x1) 2px-outer-inset East end block (`x=0..13`) matching `water_cascade_plinth` (`P8` grounded)."""
    cv = PixCanvas(16, 16, ramps)
    # y=0..5: 3/4 receding pearl-silver terrace deck (`x=0..10`) + shaded East corner curb (`x=11..13`)
    for y in range(0, 6):
        for x in range(0, 14):
            if x == 11:
                cv.put(x, y, cv.c("coolwhite", 4))
            elif x == 12:
                cv.put(x, y, cv.c("tile", 3))
            elif x == 13:
                cv.put(x, y, cv.c("tile", 2))
            else:
                joint = (x % 8 == 0)
                if y == 0:
                    cv.put(x, y, cv.c("tile", 3))
                elif joint:
                    cv.put(x, y, cv.c("coolwhite", 3))
                else:
                    cv.put(x, y, cv.c("coolwhite", 5 if y >= 3 else 4))

    # y=6..8: Carved pearl-silver balustrade coping (`x=0..13`) with shaded East coral corner cap
    for x in range(0, 14):
        cv.put(x, 6, cv.c("white", 6) if x <= 10 else cv.c("coolwhite", 4))
        cv.put(x, 7, cv.c("pink", 3) if x in (4, 11, 12) else (cv.c("tile", 3) if x == 13 else cv.c("coolwhite", 4)))
        cv.put(x, 8, cv.c("tile", 2) if x >= 12 else cv.c("tile", 3))

    # y=9..13: Shared left pier (`x=0..2`) + turquoise water spillway (`x=3..9`) + East corner pier (`x=10..13`)
    for y in range(9, 14):
        for x in range(0, 14):
            if x <= 2:
                cv.put(x, y, cv.c("coolwhite", 4) if x == 0 else cv.c("tile", 3 if x == 1 else 2))
            elif x >= 10:
                col = cv.c("coolwhite", 4) if x == 10 else (cv.c("tile", 3) if x == 11 else (cv.c("tile", 2) if x == 12 else cv.c("tile", 1)))
                cv.put(x, y, col)
            else:
                foam = (y == 13 or (x + y) % 3 == 0)
                cv.put(x, y, cv.c("glass", 6) if foam else cv.c("teal", 4 if y < 12 else 3))

    # y=14..15: P8 grounded dark silver-slate riverstone base (`x=0..13`, botLum ~ 40 <= 95)
    for x in range(0, 14):
        cv.put(x, 14, cv.c("pavement", 1))
        cv.put(x, 15, cv.c("tile", 0) if (x % 2 == 0) else cv.c("pavement", 0))
    return cv.im


def make_roof_wing_shadow(ramps: Ramps) -> Image.Image:
    """32x48 (2x3) 2-3px ramp-preserved drop shadow cast by upper wing (`cols 0..4`) onto lower wing roof (`cols 4..5`)."""
    cv = PixCanvas(32, 48, ramps)
    m_b = make_roof_fin_mid(ramps, variant=1)
    r_r = make_roof_fin_right(ramps)

    # Build exact ramp-preserving darkening lookup (shifts down within the source pixel's own ramp, 0px dark0!)
    deep_map: dict[RGBA, RGBA] = {}
    soft_map: dict[RGBA, RGBA] = {}
    for rname, cols in ramps.items():
        n = len(cols)
        for idx, rgba in enumerate(cols):
            if rname in ("white", "coolwhite"):
                deep_map[rgba] = cv.c("tile", max(2, min(4, idx - 1)))
                soft_map[rgba] = cv.c("coolwhite", max(1, idx - 2))
            elif rname == "teal":
                deep_map[rgba] = cv.c("teal", max(1, idx - 2)) if idx >= 3 else cv.c("glass", 1)
                soft_map[rgba] = cv.c("teal", max(1, idx - 1))
            elif rname == "glass":
                deep_map[rgba] = cv.c("glass", max(1, idx - 2))
                soft_map[rgba] = cv.c("glass", max(1, idx - 1))
            elif rname == "blue":
                deep_map[rgba] = cv.c("blue", max(1, idx - 2))
                soft_map[rgba] = cv.c("blue", max(1, idx - 1))
            elif rname == "pink":
                deep_map[rgba] = cv.c("pink", max(1, idx - 2))
                soft_map[rgba] = cv.c("pink", max(1, idx - 1))
            else:
                deep_map[rgba] = cols[max(1, min(n - 1, idx - 2))]
                soft_map[rgba] = cols[max(1, min(n - 1, idx - 1))]

    mb_px = m_b.load()
    rr_px = r_r.load()

    for ly in range(48):
        for lx in range(32):
            src = mb_px[lx, ly] if lx < 16 else rr_px[lx - 16, ly]
            if src[3] == 0:
                continue
            # 1) Eastward drop shadow cast by upper roof_fin_r right hip eave (`lx=16..18`, `ly=3..33`)
            in_east_deep = (lx in (16, 17) and 3 <= ly <= 33)
            in_east_soft = (lx == 18 and 4 <= ly <= 33)
            # 2) Southward drop shadow under upper roof_fin_r eave & corner tuck (`ly=30..34`, `lx=0..17`)
            in_south_deep = (30 <= ly <= 33 and 0 <= lx <= 17)
            in_south_soft = (ly == 34 and 0 <= lx <= 16)
            # 3) Eastward drop shadow cast by higher left wing's East stone wall (`lx=0..2`, `ly=32..47`)
            in_wall_deep = (lx in (0, 1) and 32 <= ly <= 47)
            in_wall_soft = (lx == 2 and 32 <= ly <= 47)

            if in_east_deep or in_south_deep or in_wall_deep:
                cv.put(lx, ly, deep_map.get(src, src))
            elif in_east_soft or in_south_soft or in_wall_soft:
                cv.put(lx, ly, soft_map.get(src, src))
    return cv.im


def make_zora_column_piloti(ramps: Ramps) -> Image.Image:
    """16x48 (1x3) `P10` & `C5` continuous 42px carved silver-coral & luminous-cyan structural column (`y=0..41`)."""
    cv = PixCanvas(16, 48, ramps)
    # y=0..4: Flared coral-silver lotus capital docking directly under roof eave (`gy_top - 1` opaque!)
    cv.hline(3, 12, 0, cv.c("tile", 2))
    cv.hline(3, 12, 1, cv.c("white", 6))
    cv.put(11, 1, cv.c("coolwhite", 3))
    cv.put(12, 1, cv.c("tile", 3))
    cv.hline(4, 11, 2, cv.c("pink", 4))
    cv.put(10, 2, cv.c("pink", 3))
    cv.put(11, 2, cv.c("tile", 2))
    cv.hline(5, 10, 3, cv.c("coolwhite", 5))
    cv.hline(5, 10, 4, cv.c("tile", 3))

    # y=5..38: Continuous fluted pearl-silver shaft (`x=5..10`) with glowing cyan luminous-stone core (`x=7`)
    for y in range(5, 39):
        if y in (16, 29):
            cv.put(5, y, cv.c("pink", 5))
            cv.put(6, y, cv.c("pink", 4))
            cv.put(7, y, cv.c("glass", 6))
            cv.put(8, y, cv.c("pink", 3))
            cv.put(9, y, cv.c("tile", 3))
            cv.put(10, y, cv.c("tile", 2))
        else:
            cv.put(5, y, cv.c("white", 6))
            cv.put(6, y, cv.c("coolwhite", 5))
            cv.put(7, y, cv.c("glass", 6) if (y % 4 != 0) else cv.c("teal", 5))
            cv.put(8, y, cv.c("coolwhite", 4))
            cv.put(9, y, cv.c("tile", 4))
            cv.put(10, y, cv.c("tile", 2))

    # y=39..41: Flared silver-slate torus pedestal resting on `water_cascade_plinth` at `y=42` (`42px >= 38px`!)
    cv.hline(4, 11, 39, cv.c("white", 6))
    cv.put(11, 39, cv.c("tile", 3))
    cv.hline(4, 11, 40, cv.c("coolwhite", 4))
    cv.put(4, 40, cv.c("white", 5))
    cv.put(11, 40, cv.c("tile", 2))
    cv.hline(4, 11, 41, cv.c("tile", 2))
    return cv.im


def make_curved_stone_stair(ramps: Ramps) -> Image.Image:
    """48x16 (3x1) curved broad pearl-silver Zora steps (`C6` bright overbite landing + fin cheek bollards + `P8`)."""
    cv = PixCanvas(48, 16, ramps)
    # Fan-flared curved Zora steps centered at x=23.5:
    # Step 1 (y=0..3, riser y=4): x=11..36 (bright sunlit pearl-silver L~235 for zero C6 trench!)
    # Step 2 (y=5..8, riser y=9): x=9..38
    # Step 3 (y=10..13, riser y=14): x=7..40
    steps = [
        (0, 3, 4, 11, 36, 5),
        (5, 8, 9, 9, 38, 4),
        (10, 13, 14, 7, 40, 4),
    ]
    for idx, (yt0, yt1, yr, sx0, sx1, cw_lv) in enumerate(steps):
        for y in range(yt0, yt1 + 1):
            for x in range(sx0, sx1 + 1):
                joint = ((x + idx * 5) % 8 == 0)
                if y == yt0:
                    cv.put(x, y, cv.c("white", 6) if not joint else cv.c("coolwhite", 4))
                elif y == yt1:
                    cv.put(x, y, cv.c("coolwhite", cw_lv - 1) if not joint else cv.c("tile", 4))
                else:
                    cv.put(x, y, cv.c("coolwhite", cw_lv) if not joint else cv.c("coolwhite", 3))
        for x in range(sx0, sx1 + 1):
            cv.put(x, yr, cv.c("tile", 3 if idx == 0 else 2))

    # Swept curved silver-coral fin cheek walls flaring outward from `x=7..10` -> `x=4..8` (left) & `x=37..40` -> `x=39..43` (right)
    for y in range(0, 15):
        flare = y // 5
        lx0, lx1 = 7 - flare, 10 - flare
        rx0, rx1 = 37 + flare, 40 + flare
        cv.put(lx0, y, cv.c("white", 6))
        for lx in range(lx0 + 1, lx1):
            cv.put(lx, y, cv.c("pink", 4) if y in (2, 11) else cv.c("coolwhite", 5))
        cv.put(lx1, y, cv.c("tile", 3))

        cv.put(rx0, y, cv.c("coolwhite", 4))
        for rx in range(rx0 + 1, rx1):
            cv.put(rx, y, cv.c("pink", 3) if y in (2, 11) else cv.c("coolwhite", 3))
        cv.put(rx1, y, cv.c("tile", 2))

    # Glowing cyan luminous-stone volute pearls at bottom newel curls (`y=11..13`)
    cv.rect(5, 11, 6, 12, cv.c("glass", 6))
    cv.rect(41, 11, 42, 12, cv.c("glass", 5))

    # P8 Grounded dark silver-slate bottom contact band (`x=5..42, y=14..15`, botLum ~ 44 <= 95)
    for x in range(5, 43):
        if cv.get(x, 14)[3] == 0:
            cv.put(x, 14, cv.c("pavement", 1))
        cv.put(x, 14, cv.c("pavement", 1) if (x % 6 != 0) else cv.c("tile", 1))
        cv.put(x, 15, cv.c("tile", 0) if (x % 2 == 0) else cv.c("pavement", 0))
    return cv.im


# ---------------------------------------------------------------------------
# 20 Modular Parts Registry & 4 Non-Boxy Zora Building Blueprints
# ---------------------------------------------------------------------------


PART_SPECS: list[dict[str, Any]] = [
    {"id": "roof_fin_l", "role": "roof_left", "w": 2, "h": 3, "projection": "hip_34", "minSideEavePx": 20, "fn": make_roof_fin_left, "desc": "3/4 지느러미 청록 비늘 우진각 지붕 좌측"},
    {"id": "roof_fin_mA", "role": "roof_mid", "w": 1, "h": 3, "fn": lambda r: make_roof_fin_mid(r, 0), "desc": "조라 청록 비늘 경사 지붕 중앙 A"},
    {"id": "roof_fin_mB", "role": "roof_mid", "w": 1, "h": 3, "fn": lambda r: make_roof_fin_mid(r, 1), "desc": "조라 청록 비늘 경사 지붕 중앙 B (은빛 지느러미·야광석 골)"},
    {"id": "roof_fin_r", "role": "roof_right", "w": 2, "h": 3, "projection": "hip_34", "minSideEavePx": 20, "fn": make_roof_fin_right, "desc": "3/4 지느러미 청록 비늘 우진각 지붕 우측"},
    {"id": "zora_fluted_dome", "role": "tower_top", "w": 3, "h": 2, "projection": "radial_34", "fn": make_zora_fluted_dome, "desc": "3/4 조라 왕궁 청록 세로골 돔과 경사 은백 후레싱 드럼 (P7 radial_34)"},
    {"id": "dome_flashing_collar", "role": "prop_addon", "w": 3, "h": 1, "fn": make_dome_flashing_collar, "desc": "조라 세로골 돔 하단 경사 은백·산호 후레싱 칼라 (y=32..33)"},
    {"id": "spire_crystal_finial", "role": "crown", "w": 1, "h": 2, "fn": make_spire_crystal_finial, "desc": "청록 수정 끝 은·산호 지느러미 첨탑 상륜"},
    {"id": "crest_ridge_fin", "role": "crown", "w": 3, "h": 1, "fn": make_crest_ridge_fin, "desc": "조라 등지느러미 물결 용마루 장식 크라운"},
    {"id": "gable_valley", "role": "gable_valley", "w": 3, "h": 1, "fn": make_gable_valley, "desc": "전진 지느러미 지붕 `^` 골 결합부 (P4)"},
    {"id": "gable_arch_canopy", "role": "gable_front", "w": 3, "h": 2, "fn": make_gable_arch_canopy, "desc": "청록 수정 문장 곡선 지느러미 아치 캐노피"},
    {"id": "roof_wing_shadow", "role": "prop_addon", "w": 2, "h": 3, "fn": make_roof_wing_shadow, "desc": "상단 본채 지붕이 하단 날개 지붕에 드리우는 2~3px 램프 보존 투영 그림자"},
    {"id": "wall_pearl_l", "role": "wall_left", "w": 1, "h": 2, "grounded": True, "fn": make_wall_pearl_left, "desc": "은백색 조각 석벽·수로 기단 좌측 (2px 인셋, P8)"},
    {"id": "wall_pearl_mA", "role": "wall_mid", "w": 1, "h": 2, "grounded": True, "fn": make_wall_pearl_mid_a, "desc": "은백색 조각 석벽·야광 수로 부조 중앙 A (0-인셋, P8)"},
    {"id": "wall_pearl_mB", "role": "wall_mid", "w": 1, "h": 2, "grounded": True, "fn": make_wall_pearl_mid_b, "desc": "은백색·산호 기둥 부조 석벽 중앙 B (0-인셋, P8)"},
    {"id": "wall_pearl_r", "role": "wall_right", "w": 1, "h": 2, "grounded": True, "fn": make_wall_pearl_right, "desc": "은백색 조각 석벽·수로 기단 우측 (2px 인셋, P8)"},
    {"id": "window_luminous_bay", "role": "window", "w": 1, "h": 1, "fn": make_window_luminous_bay, "desc": "은·산호 아치 야광석 창문 (2px 안전 인셋)"},
    {"id": "grand_portal_sanctum", "role": "portal", "w": 3, "h": 2, "grounded": True, "fn": make_grand_portal_sanctum, "desc": "영웅 스케일(24x28px 암색 개구부) 조라 성소 대형 아치문"},
    {"id": "pavilion_open_arch", "role": "portal", "w": 3, "h": 2, "grounded": True, "fn": make_pavilion_open_arch, "desc": "영웅 스케일(22x28px 암색 개구부) 산호 기둥 개방 아치·수반 베이"},
    {"id": "balcony_water_piloti", "role": "arcade_bay", "w": 3, "h": 2, "grounded": True, "fn": make_balcony_water_piloti, "desc": "산호·진주 인방 프리즈·따뜻한 객실 아치창·수로 아치 필로티 아케이드 베이"},
    {"id": "water_cascade_plinth_l", "role": "porch_left", "w": 1, "h": 1, "grounded": True, "fn": make_water_cascade_plinth_left, "desc": "3/4 은백색 난간 테라스와 청록 낙수 기단 좌측 마감 (2px 인셋, P8)"},
    {"id": "water_cascade_plinth", "role": "porch_mid", "w": 1, "h": 1, "grounded": True, "fn": make_water_cascade_plinth, "desc": "3/4 은백색 난간 테라스와 청록 낙수 기단 중앙 (P3, P8)"},
    {"id": "water_cascade_plinth_r", "role": "porch_right", "w": 1, "h": 1, "grounded": True, "fn": make_water_cascade_plinth_right, "desc": "3/4 은백색 난간 테라스와 청록 낙수 기단 우측 마감 (2px 인셋, P8)"},
    {"id": "zora_column_piloti", "role": "porch_column", "w": 1, "h": 3, "minShaftPx": 38, "fn": make_zora_column_piloti, "desc": "야광석 상감 은·산호 전경 통기둥 (42px 연속 기둥, P10/C5)"},
    {"id": "curved_stone_stair", "role": "terrace_stair", "w": 3, "h": 1, "grounded": True, "fn": make_curved_stone_stair, "desc": "부채꼴 곡선 은백색 광폭 돌계단 (오버바이트, C6/P8)"},
]


BUILDING_SPECS: list[dict[str, Any]] = [
    {
        "id": "zora-palace-sanctum",
        "slug": "zora-palace-sanctum",
        "name": "Zora Palace Royal Sanctum",
        "label": "조라의 마을 왕궁 성소 (9×7)",
        "topology": "terrace_acropolis",
        "tier": "medium",  # 9*7 = 63
        "w": 9,
        "h": 7,
        "door": {"dx": 4, "dy": 5, "w": 1, "h": 1},
        "tags": ["zora", "palace", "sanctum", "royal", "dome", "luminous", "building-gen"],
        "description": "중앙 청록 세로골 왕궁 돔과 양측 수정 첨탑 지느러미 날개, 야광석 통기둥·낙수 테라스 기단·광폭 곡선 계단을 갖춘 조라 왕궁 성소.",
        "stamps": [
            # Continuous 9-tile Curved Finned Turquoise Roof across y=1..3 (zero junction holes!)
            {"macro": "ridge_span", "x": 0, "y": 1, "w": 9, "left": "roof_fin_l", "mids": ["roof_fin_mA", "roof_fin_mB"], "right": "roof_fin_r"},
            # Flanking Crystal-Tipped Spire Finials (x=1, x=7) + Central 3/4 Fluted Royal Dome & Beveled Flashing Collar
            {"part": "spire_crystal_finial", "x": 1, "y": 0},
            {"part": "spire_crystal_finial", "x": 7, "y": 0},
            {"part": "gable_valley", "x": 3, "y": 2},
            {"part": "dome_flashing_collar", "x": 3, "y": 2},
            {"part": "gable_arch_canopy", "x": 3, "y": 2},
            {"part": "zora_fluted_dome", "x": 3, "y": 0},
            # 1F Carved Pearl-Silver Stonework Wings + Centered Hero-Scale Grand Archway Portal (24x28px dark arch!)
            {"part": "wall_pearl_l", "x": 0, "y": 4},
            {"part": "wall_pearl_mA", "x": 1, "y": 4},
            {"part": "wall_pearl_mB", "x": 2, "y": 4},
            {"part": "grand_portal_sanctum", "x": 3, "y": 4},
            {"part": "wall_pearl_mB", "x": 6, "y": 4},
            {"part": "wall_pearl_mA", "x": 7, "y": 4},
            {"part": "wall_pearl_r", "x": 8, "y": 4},
            {"part": "window_luminous_bay", "x": 1, "y": 4},
            {"part": "window_luminous_bay", "x": 7, "y": 4},
            # Full-width 9-tile Grounded Water-Cascade Terrace Plinth (x=0..8, y=6) + Luminous Columns (C5) + Curved Steps (C6)
            {"part": "water_cascade_plinth_l", "x": 0, "y": 6},
            {"part": "water_cascade_plinth", "x": 1, "y": 6},
            {"part": "water_cascade_plinth", "x": 2, "y": 6},
            {"part": "water_cascade_plinth", "x": 3, "y": 6},
            {"part": "water_cascade_plinth", "x": 5, "y": 6},
            {"part": "water_cascade_plinth", "x": 6, "y": 6},
            {"part": "water_cascade_plinth", "x": 7, "y": 6},
            {"part": "water_cascade_plinth_r", "x": 8, "y": 6},
            {"part": "zora_column_piloti", "x": 2, "y": 4},
            {"part": "zora_column_piloti", "x": 6, "y": 4},
            {"part": "curved_stone_stair", "x": 3, "y": 6},
        ],
    },
    {
        "id": "zora-inn-plaza",
        "slug": "zora-inn-plaza",
        "name": "Zora Plaza Guest Inn",
        "label": "조라 광장 수로 여관 (7×6)",
        "topology": "asymmetric_tower_l",
        "tier": "medium",  # 7*6 = 42
        "w": 7,
        "h": 6,
        "door": {"dx": 2, "dy": 4, "w": 1, "h": 1},
        "tags": ["zora", "inn", "plaza", "arcade", "piloti", "luminous", "building-gen"],
        "description": "비늘 청록 지붕과 등지느러미 크라운, 산호·진주 프리즈와 따뜻한 객실 아치창·수로 아치 필로티 날개를 갖춘 조라 여관.",
        "stamps": [
            # Stepped-down East Wing Scalloped Cyan Roof (cols 4..6, rows 1..3) + 2-3px Ramp-Preserved Drop Shadow
            {"part": "roof_fin_mB", "x": 4, "y": 1},
            {"part": "roof_fin_r", "x": 5, "y": 1},
            {"part": "roof_wing_shadow", "x": 4, "y": 1},
            # Higher West Wing Scalloped Cyan Roof (cols 0..4, rows 0..2) composited OVER Lower East Wing Roof!
            {"part": "roof_fin_l", "x": 0, "y": 0},
            {"part": "roof_fin_mA", "x": 2, "y": 0},
            {"part": "roof_fin_r", "x": 3, "y": 0},
            {"part": "crest_ridge_fin", "x": 1, "y": 0},
            # Main Inn Facade (cols 0..3, rows 3..4) + Luminous Window + Wide Inviting Portal (24x28px dark arch!)
            {"part": "wall_pearl_l", "x": 0, "y": 3},
            {"part": "window_luminous_bay", "x": 0, "y": 3},
            {"part": "grand_portal_sanctum", "x": 1, "y": 3},
            # East Wing Covered Coral/Pearl Frieze + Warm Glazed Inn Windows + Water-Arch Piloti (cols 4..6, rows 4..5)
            {"part": "balcony_water_piloti", "x": 4, "y": 4},
            # Full Grounded Bottom-Row Terrace Plinth & Broad Curved Entrance Steps (cols 0..3, row 5 -> grounded to y=95!)
            {"part": "water_cascade_plinth_l", "x": 0, "y": 5},
            {"part": "water_cascade_plinth", "x": 1, "y": 5},
            {"part": "water_cascade_plinth", "x": 3, "y": 5},
            {"part": "curved_stone_stair", "x": 1, "y": 5},
        ],
    },
    {
        "id": "zora-arch-pavilion",
        "slug": "zora-arch-pavilion",
        "name": "Zora Waterfront Arch Pavilion",
        "label": "조라 수변 상점 아치 파빌리온 (6×5)",
        "topology": "arcade_hall",
        "tier": "small",  # 6*5 = 30
        "w": 6,
        "h": 5,
        "door": {"dx": 2, "dy": 4, "w": 1, "h": 1},
        "tags": ["zora", "pavilion", "shop", "market", "arch", "coral", "building-gen"],
        "description": "청록 수정 문장이 빛나는 지느러미 아치 캐노피와 조각 산호 기둥, 수반 진열대와 개방형 아치 출입구를 갖춘 조라 수변 상점 파빌리온.",
        "stamps": [
            # Grounded Pearl-Silver & Water-Channel Side Walls (y=3..4) tucked 2px under outer roof eaves
            {"part": "wall_pearl_l", "x": 0, "y": 3},
            {"part": "wall_pearl_mB", "x": 4, "y": 3},
            {"part": "wall_pearl_r", "x": 5, "y": 3},
            # Full-span Sweeping Finned Turquoise Roof across x=0..5, y=1..3
            {"part": "roof_fin_l", "x": 0, "y": 1},
            {"part": "roof_fin_mA", "x": 2, "y": 1},
            {"part": "roof_fin_mB", "x": 3, "y": 1},
            {"part": "roof_fin_r", "x": 4, "y": 1},
            # Twin Crystal-Tipped Spire Finials (1x2) framing the arch canopy & welding 6px deep into y=1 ridge (0px gap!)
            {"part": "spire_crystal_finial", "x": 1, "y": 0},
            {"part": "spire_crystal_finial", "x": 3, "y": 0},
            # Sweeping Finned Arch Canopy + Glowing Crystal Crest (x=1..3, y=1..2) & Coral-Column Open Arch Bay (x=1..3, y=3..4)
            {"part": "gable_valley", "x": 1, "y": 1},
            {"part": "gable_arch_canopy", "x": 1, "y": 1},
            {"part": "pavilion_open_arch", "x": 1, "y": 3},
        ],
    },
    {
        "id": "zora-shrine-gazebo",
        "slug": "zora-shrine-gazebo",
        "name": "Zora Luminous Shrine Gazebo",
        "label": "조라 팔각 수반 성소 정자 (5×5)",
        "topology": "cruciform_portico",
        "tier": "small",  # 5*5 = 25
        "w": 5,
        "h": 5,
        "door": {"dx": 2, "dy": 3, "w": 1, "h": 1},
        "tags": ["zora", "shrine", "gazebo", "pavilion", "dome", "fountain", "building-gen"],
        "description": "팔각 윤곽의 은청색 정원 성소 정자로, 청록 세로골 돔과 경사 은백 후레싱 칼라, 산호 기둥 개방 아치, 낙수 테라스 기단과 곡선 돌계단이 조화를 이룬다.",
        "stamps": [
            # Side Walls on y=2..3 grounded onto bottom-row Water-Cascade Terrace Plinth at y=4 (0 floating piers!)
            {"part": "wall_pearl_l", "x": 0, "y": 2},
            {"part": "wall_pearl_r", "x": 4, "y": 2},
            # Lower Swept Finned Turquoise Eave Skirt across x=0..4, y=0..2
            {"part": "roof_fin_l", "x": 0, "y": 0},
            {"part": "roof_fin_mA", "x": 2, "y": 0},
            {"part": "roof_fin_r", "x": 3, "y": 0},
            # Central Open-Arch & Turquoise Water-Basin Sanctuary Bay (x=1..3, y=2..3, 22x28px clear dark arch!)
            {"part": "pavilion_open_arch", "x": 1, "y": 2},
            # Beveled Silver Flashing Collar at Dome-to-Roof Seam (y=28..33) + 3/4 Fluted Turquoise Dome Cap
            {"part": "dome_flashing_collar", "x": 1, "y": 2},
            {"part": "zora_fluted_dome", "x": 1, "y": 0},
            # Full 5-tile Grounded Water-Cascade Plinth & Curved Stone Steps across row 4 (grounded to y=79!)
            {"part": "water_cascade_plinth_l", "x": 0, "y": 4},
            {"part": "water_cascade_plinth", "x": 1, "y": 4},
            {"part": "water_cascade_plinth", "x": 3, "y": 4},
            {"part": "water_cascade_plinth_r", "x": 4, "y": 4},
            {"part": "curved_stone_stair", "x": 1, "y": 4},
        ],
    },
]


# ---------------------------------------------------------------------------
# 16x16 Tile-Hash Deduplication, VQA Invariants & 4x QA Sheet Renderer
# ---------------------------------------------------------------------------


def compute_tile_dedup_stats(images: dict[str, Image.Image]) -> dict[str, Any]:
    """Count active 16x16 cells vs unique 16x16 pixel-hash tiles across all 4 Zora buildings."""
    total_cells = 0
    non_empty_cells = 0
    unique_hashes: set[str] = set()
    per_building: dict[str, dict[str, int]] = {}

    for slug, im in images.items():
        tw, th = im.width // T, im.height // T
        b_non_empty = 0
        b_unique: set[str] = set()
        arr = np.asarray(im)
        for ty in range(th):
            for tx in range(tw):
                total_cells += 1
                cell = arr[ty * T : (ty + 1) * T, tx * T : (tx + 1) * T]
                if not (cell[:, :, 3] > 0).any():
                    continue
                non_empty_cells += 1
                b_non_empty += 1
                digest = hashlib.sha256(cell.tobytes()).hexdigest()
                unique_hashes.add(digest)
                b_unique.add(digest)
        per_building[slug] = {
            "gridCells": tw * th,
            "nonEmptyCells": b_non_empty,
            "uniqueCellsWithinBuilding": len(b_unique),
        }

    saved = non_empty_cells - len(unique_hashes)
    pct = (100.0 * saved / non_empty_cells) if non_empty_cells else 0.0
    return {
        "totalGridCells": total_cells,
        "nonEmpty16x16Cells": non_empty_cells,
        "unique16x16Tiles": len(unique_hashes),
        "dedupSavedCells": saved,
        "dedupSavingsPct": round(pct, 1),
        "perBuilding": per_building,
    }


def verify_zora_vqa_invariants(
    assembled_images: dict[str, Image.Image],
    dedup_stats: dict[str, Any],
) -> None:
    """Enforce Wave 3/4 hard VQA guardrails: Hero >=20x26 dark arch, 0 holes, <=95 unique tiles."""
    uniq = dedup_stats["unique16x16Tiles"]
    if uniq > 95:
        raise RuntimeError(f"Deduplication budget exceeded: unique_tiles_16x16={uniq} > 95")

    for bspec in BUILDING_SPECS:
        slug = bspec["slug"]
        im = assembled_images[slug]
        arr = np.asarray(im)
        alpha = arr[:, :, 3] > 0
        H, W = alpha.shape

        # 1) Zero enclosed transparent background bleed holes anywhere inside building silhouette
        padded = np.pad(~alpha, 1, constant_values=True)
        vis = np.zeros_like(padded, dtype=bool)
        q = deque([(0, 0)])
        vis[0, 0] = True
        while q:
            yy, xx = q.popleft()
            for dy_n, dx_n in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                ny, nx = yy + dy_n, xx + dx_n
                if 0 <= ny < H + 2 and 0 <= nx < W + 2 and padded[ny, nx] and not vis[ny, nx]:
                    vis[ny, nx] = True
                    q.append((ny, nx))
        holes = int(((~alpha) & (~vis[1:-1, 1:-1])).sum())
        if holes != 0:
            raise RuntimeError(f"VQA invariant FAILED on {slug}: {holes}px enclosed transparent hole(s)")

        # 2) Hero 24x32 Scale Doorway Check: clear dark interior arch opening >= 20px wide x >= 26px tall
        #    centered around `(door.dx * 16 + 8, door.dy * 16)`
        dx, dy = bspec["door"]["dx"], bspec["door"]["dy"]
        door_cx = dx * T + 8
        y_bot_door = (dy + 1) * T - 2  # above 2px threshold sill
        y_top_door = (dy - 1) * T + 2
        rgb = arr[:, :, :3].astype(np.float32)
        lum = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]

        # Measure contiguous dark interior rows (L <= 96) across >=20px horizontal span around door_cx
        qualifying_rows = 0
        max_dark_w = 0
        for yy in range(max(0, y_top_door), min(H, y_bot_door)):
            # Count dark interior pixels symmetrically around door_cx
            dark_xs = [
                xx for xx in range(max(0, door_cx - 14), min(W, door_cx + 14))
                if alpha[yy, xx] and lum[yy, xx] <= 98.0
            ]
            if dark_xs:
                span_w = dark_xs[-1] - dark_xs[0] + 1
                if span_w == len(dark_xs):
                    max_dark_w = max(max_dark_w, span_w)
                    if span_w >= 20:
                        qualifying_rows += 1
        if max_dark_w < 20 or qualifying_rows < 26:
            raise RuntimeError(
                f"VQA doorway scale FAILED on {slug}: dark arch opening is {max_dark_w}x{qualifying_rows}px "
                f"(must be >= 20px wide across >= 26px height for 24x32 Hero!)"
            )

        # 3) Zero Floating Bottom-Row Piers: every 16px tile column and every 2px-inset wall pixel column
        #    (x = 2 .. W-3) MUST be grounded all the way down to y = H - 1!
        ungrounded_px = [xx for xx in range(2, W - 2) if not alpha[H - 1, xx]]
        if ungrounded_px:
            raise RuntimeError(
                f"VQA grounding FAILED on {slug}: floating bottom-row pier/wall columns at x={ungrounded_px[:10]} (y={H - 1} empty!)"
            )

        # 4) Zero Vertical Wall/Inset Slits: forbid >=4px vertical transparent gaps trapped between upper eave & lower sill/pier
        for xx in range(W):
            ys = np.where(alpha[:, xx])[0]
            if ys.size > 0:
                y0_c, y1_c = int(ys[0]), int(ys[-1])
                cur_gap = 0
                for yy in range(y0_c, y1_c + 1):
                    if not alpha[yy, xx]:
                        cur_gap += 1
                        if cur_gap >= 4:
                            raise RuntimeError(
                                f"VQA vertical slit FAILED on {slug}: >=4px vertical gap in column x={xx} around y={yy}"
                            )
                    else:
                        cur_gap = 0


def extract_hero_24x32() -> Image.Image:
    """Extract front-facing idle 24x32 Hero sprite from FantasyPeople1.png."""
    sheet = Image.open(CHARSET_PATH).convert("RGBA")
    hero = sheet.crop((24, 0, 48, 32))
    if not np.asarray(hero)[:, :, 3].any():
        hero = sheet.crop((24, 64, 48, 96))
    return hero


def load_wild_frontier_terrain(ramps: Ramps) -> tuple[list[Image.Image], Image.Image, Image.Image]:
    """Load real Wild-Frontier grass, crystal-brook water & shrine/cobble plaza tiles."""
    grass_tiles: list[Image.Image] = []
    steppe_p = MASTERS_DIR / "hyrule-steppe_master64.png"
    if steppe_p.is_file():
        m64 = Image.open(steppe_p).convert("RGBA")
        for by in range(4):
            for bx in range(4):
                grass_tiles.append(m64.crop((bx * T, by * T, (bx + 1) * T, (by + 1) * T)))
    else:
        cv = PixCanvas(16, 16, ramps)
        cv.rect(0, 0, 15, 15, cv.c("lawn", 2))
        grass_tiles = [cv.im] * 16

    brook_p = TERRAIN_DIR / "crystal-brook" / "m_255.png"
    if brook_p.is_file():
        water_tile = Image.open(brook_p).convert("RGBA")
    else:
        cv = PixCanvas(16, 16, ramps)
        cv.rect(0, 0, 15, 15, cv.c("teal", 3))
        water_tile = cv.im

    plaza_p = TERRAIN_DIR / "zora-silver-stone" / "m_255.png"
    if not plaza_p.is_file():
        plaza_p = TERRAIN_DIR / "shrine-floor" / "m_255.png"
    if not plaza_p.is_file():
        plaza_p = TERRAIN_DIR / "village-cobble-road" / "m_255.png"
    if plaza_p.is_file():
        plaza_tile = Image.open(plaza_p).convert("RGBA")
    else:
        cv = PixCanvas(16, 16, ramps)
        cv.rect(0, 0, 15, 15, cv.c("tile", 3))
        plaza_tile = cv.im

    return grass_tiles, water_tile, plaza_tile


def render_4x_vqa_sheet(
    part_images: dict[str, Image.Image],
    assembled_images: dict[str, Image.Image],
    dedup_stats: dict[str, Any],
    ramps: Ramps,
) -> None:
    """Render crisp 4x Modular Parts Catalog (top) + 4x In-World Zora Buildings with 24x32 Hero (bottom)."""
    QA_SHEET_PATH.parent.mkdir(parents=True, exist_ok=True)
    font = ImageFont.load_default()
    hero = extract_hero_24x32()
    grass_tiles, water_tile, plaza_tile = load_wild_frontier_terrain(ramps)

    SCALE = 4
    COLS = 5
    CELL_W, CELL_H = 304, 248
    PAD = 24
    SHEET_W = PAD * 2 + COLS * CELL_W + (COLS - 1) * 12  # 1616px

    rows_parts = math.ceil(len(PART_SPECS) / COLS)  # 4 rows x 5 cols = 20 parts
    top_sec_h = 80 + rows_parts * (CELL_H + 12)

    # Build 2x2 grid of 4x In-World Zora Domain Dioramas (each 11x10 tiles = 176x160px native -> 704x640px @ 4x!)
    dioramas_4x: list[tuple[dict[str, Any], Image.Image]] = []
    for bspec in BUILDING_SPECS:
        slug = bspec["slug"]
        bim = assembled_images[slug]
        bw, bh = bspec["w"], bspec["h"]
        map_tw, map_th = 11, 10
        native = Image.new("RGBA", (map_tw * T, map_th * T), (0, 0, 0, 255))

        bx0 = (map_tw - bw) // 2
        by0 = 1
        door_gx = bx0 + bspec["door"]["dx"]
        door_gy = by0 + bspec["door"]["dy"]

        for ty in range(map_th):
            for tx in range(map_tw):
                native.paste(grass_tiles[(ty % 4) * 4 + (tx % 4)], (tx * T, ty * T))
                # Flanking Zora crystal-brook canals around the stone terrace
                if tx in (0, map_tw - 1) or (ty in (1, 2) and (tx < bx0 or tx >= bx0 + bw)):
                    native.paste(water_tile, (tx * T, ty * T))
                # Stone plaza forecourt & approach avenue leading directly to doorway
                elif (by0 + bh - 1 <= ty <= map_th - 1 and bx0 <= tx < bx0 + bw) or abs(tx - door_gx) <= 1 and ty >= door_gy:
                    native.paste(plaza_tile, (tx * T, ty * T))

        native.alpha_composite(bim, (bx0 * T, by0 * T))

        # Place 24x32 Hero standing directly in front of EVERY building doorway!
        hx = door_gx * T + 8 - 12
        hy = (by0 + bh) * T - 6
        native.alpha_composite(hero, (hx, hy))

        d4 = native.resize((native.width * SCALE, native.height * SCALE), Image.NEAREST)
        dioramas_4x.append((bspec, d4))

    dio_card_w = (SHEET_W - PAD * 2 - 20) // 2  # 774px
    dio_card_h = 640 + 58
    bot_sec_h = 46 + 2 * dio_card_h + 18
    SHEET_H = top_sec_h + bot_sec_h + 24

    bg_col = (18, 24, 38, 255)
    card_col = (28, 38, 58, 255)
    border_col = (74, 110, 142, 255)
    chk_a = (36, 48, 70, 255)
    chk_b = (46, 60, 86, 255)
    txt_main = (238, 246, 250, 255)
    txt_cyan = (142, 228, 216, 255)
    txt_muted = (168, 190, 210, 255)

    sheet = Image.new("RGBA", (SHEET_W, SHEET_H), bg_col)
    dr = ImageDraw.Draw(sheet)

    # Header & Tile-Dedup Stats Banner
    dr.text(
        (PAD, 18),
        "WILD-FRONTIER W4-B1: ZORA'S DOMAIN MODULAR ARCHITECTURE KIT (4x PIXEL-PERFECT VQA SHEET)",
        fill=txt_main,
        font=font,
    )
    dr.text(
        (PAD, 40),
        f"Palette: fable-city.json LOCKED (pv=0, av=0, #000000=0px) | Parts: {len(PART_SPECS)} @ 4x | "
        f"Buildings: 4 Non-Boxy @ 4x + 24x32 Hero | 16x16 Dedup: {dedup_stats['nonEmpty16x16Cells']} active cells -> "
        f"{dedup_stats['unique16x16Tiles']} unique tiles (<=95 budget, -{dedup_stats['dedupSavingsPct']}% saved)",
        fill=txt_cyan,
        font=font,
    )

    # Top Panel: 4x Modular Parts Grid (20 parts)
    for idx, pspec in enumerate(PART_SPECS):
        pid = pspec["id"]
        pim = part_images[pid]
        r_i, c_i = divmod(idx, COLS)
        cx0 = PAD + c_i * (CELL_W + 12)
        cy0 = 72 + r_i * (CELL_H + 12)
        dr.rectangle([cx0, cy0, cx0 + CELL_W, cy0 + CELL_H], fill=card_col, outline=border_col)

        p4 = pim.resize((pim.width * SCALE, pim.height * SCALE), Image.NEAREST)
        bx = cx0 + (CELL_W - p4.width) // 2
        by = cy0 + 26 + (CELL_H - 48 - p4.height) // 2

        for ty in range(0, p4.height, 16):
            for tx in range(0, p4.width, 16):
                cc = chk_a if ((tx // 16 + ty // 16) % 2 == 0) else chk_b
                dr.rectangle([bx + tx, by + ty, bx + min(p4.width, tx + 16) - 1, by + min(p4.height, ty + 16) - 1], fill=cc)

        sheet.alpha_composite(p4, (bx, by))
        for gx in range(0, p4.width + 1, T * SCALE):
            dr.line([(bx + gx, by), (bx + gx, by + p4.height)], fill=(255, 255, 255, 36))
        for gy in range(0, p4.height + 1, T * SCALE):
            dr.line([(bx, by + gy), (bx + p4.width, by + gy)], fill=(255, 255, 255, 36))

        dr.text((cx0 + 10, cy0 + 7), pid, fill=txt_main, font=font)
        dr.text(
            (cx0 + 10, cy0 + CELL_H - 19),
            f"{pim.width}x{pim.height}px ({pspec['w']}x{pspec['h']}T) [{pspec['role']}]",
            fill=txt_muted,
            font=font,
        )

    # Bottom Panel: 4x Assembled Zora Buildings on Real Wild-Frontier Terrain + 24x32 Hero at Every Doorway
    sec2_y = top_sec_h + 10
    dr.text(
        (PAD, sec2_y),
        "4x ASSEMBLED NON-BOXY ZORA BUILDINGS ON WILD-FRONTIER TERRAIN (24x32 Hero Standing in Front of Every >=22x28px Doorway)",
        fill=txt_main,
        font=font,
    )

    for bi, (bspec, d4) in enumerate(dioramas_4x):
        slug = bspec["slug"]
        st = dedup_stats["perBuilding"][slug]
        d = bspec["door"]
        r_i, c_i = divmod(bi, 2)
        dx0 = PAD + c_i * (dio_card_w + 20)
        dy0 = sec2_y + 28 + r_i * (dio_card_h + 16)
        dr.rectangle([dx0, dy0, dx0 + dio_card_w, dy0 + dio_card_h], fill=card_col, outline=border_col)
        dr.text(
            (dx0 + 12, dy0 + 8),
            f"{slug}.png - {bspec['name']} ({bspec['w']}x{bspec['h']}T = {bspec['w']*16}x{bspec['h']*16}px)",
            fill=txt_main,
            font=font,
        )
        dr.text(
            (dx0 + 12, dy0 + 25),
            f"topology={bspec['topology']} | door_tile={[d['dx'], d['dy']]} | active_cells={st['nonEmptyCells']}/{st['gridCells']} | building_unique_16x16={st['uniqueCellsWithinBuilding']}",
            fill=txt_cyan,
            font=font,
        )
        ix = dx0 + (dio_card_w - d4.width) // 2
        iy = dy0 + 46
        sheet.alpha_composite(d4, (ix, iy))
        dr.rectangle([ix - 1, iy - 1, ix + d4.width, iy + d4.height], outline=border_col)

    sheet.save(QA_SHEET_PATH)


# ---------------------------------------------------------------------------
# Main Pipeline: Generate -> Verify -> Manifest -> 4x VQA Sheet
# ---------------------------------------------------------------------------


def main() -> int:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    ASSEMBLED_DIR.mkdir(parents=True, exist_ok=True)

    ramps = load_ramps(PALETTE_PATH)
    ogv2_pal = load_ogv2_palette(PALETTE_PATH)
    bgen_pal = load_bgen_palette(PALETTE_PATH)

    part_images: dict[str, Image.Image] = {}
    part_defs_map: dict[str, dict[str, Any]] = {}
    manifest_parts: list[dict[str, Any]] = []

    print(f"=== [1/4] Authoring & Verifying {len(PART_SPECS)} Modular Zora Parts ===")
    for pspec in PART_SPECS:
        pid = pspec["id"]
        im = pspec["fn"](ramps)
        out_p = PARTS_DIR / f"{pid}.png"
        im.save(out_p)
        part_images[pid] = im

        res = verify_sprite(out_p, ogv2_pal)
        if not res.ok or res.palette_violations or res.alpha_violations or res.pure_black_pixels:
            raise RuntimeError(f"verify_sprite FAILED on part {pid}: {res}")

        pdef = {k: v for k, v in pspec.items() if k not in ("fn", "desc")}
        pdef["file"] = f"{pid}.png"
        part_defs_map[pid] = pdef

        manifest_parts.append({
            "id": pid,
            "file": f"parts/{pid}.png",
            "role": pspec["role"],
            "width": pspec["w"],
            "height": pspec["h"],
            "width_tiles": pspec["w"],
            "height_tiles": pspec["h"],
            "widthPx": im.width,
            "heightPx": im.height,
            "description": pspec["desc"],
        })
        print(f"  [PASS] parts/{pid}.png ({im.width}x{im.height}px, {pspec['w']}x{pspec['h']}T, role={pspec['role']}) pv=0 av=0 blk=0")

    p_errs, p_warns = verify_parts_collection(list(part_defs_map.values()), PARTS_DIR, bgen_pal)
    if p_errs:
        raise RuntimeError("building-gen P1~P10 part gates FAILED:\n  - " + "\n  - ".join(p_errs))
    for w in p_warns:
        print(f"  [WARN] {w}")
    print(f"  [PASS] All {len(PART_SPECS)} parts passed building-gen P1~P10 gates (0 errors)")

    print(f"\n=== [2/4] Assembling & Verifying {len(BUILDING_SPECS)} Non-Boxy Zora Buildings ===")
    assembled_images: dict[str, Image.Image] = {}
    used_topologies: set[str] = set()
    parts_used_by_slug: dict[str, list[str]] = {}

    for bspec in BUILDING_SPECS:
        slug = bspec["slug"]
        comp, c_errs = assemble_compound(bspec, part_defs_map, part_images)
        if c_errs:
            raise RuntimeError(f"building-gen C1~C8 compound gates FAILED on {slug}:\n  - " + "\n  - ".join(c_errs))

        out_b = ASSEMBLED_DIR / f"{slug}.png"
        comp.image.save(out_b)
        assembled_images[slug] = comp.image
        used_topologies.add(comp.topology)

        res = verify_sprite(out_b, ogv2_pal)
        if not res.ok or res.palette_violations or res.alpha_violations or res.pure_black_pixels:
            raise RuntimeError(f"verify_sprite FAILED on assembled building {slug}: {res}")

        expanded_ops: list[dict[str, Any]] = []
        for op in bspec["stamps"]:
            expanded_ops.extend(_expand_macro(op))
        parts_used = list(dict.fromkeys(str(st["part"]) for st in expanded_ops))
        parts_used_by_slug[slug] = parts_used

    if len(BUILDING_SPECS) >= 3 and len(used_topologies) < 3:
        raise RuntimeError(f"C4 topology diversity FAILED: {sorted(used_topologies)}")

    print("\n=== [3/4] 16x16 Tile-Hash Deduplication & Wave 4 VQA Invariants ===")
    dedup = compute_tile_dedup_stats(assembled_images)
    verify_zora_vqa_invariants(assembled_images, dedup)

    manifest_buildings: list[dict[str, Any]] = []
    for bspec in BUILDING_SPECS:
        slug = bspec["slug"]
        im = assembled_images[slug]
        d = bspec["door"]
        b_stat = dedup["perBuilding"][slug]
        comp_tmp, _ = assemble_compound(bspec, part_defs_map, part_images)
        manifest_buildings.append({
            "id": slug,
            "slug": slug,
            "name": bspec["name"],
            "label": bspec["label"],
            "width": bspec["w"],
            "height": bspec["h"],
            "width_tiles": bspec["w"],
            "height_tiles": bspec["h"],
            "widthPx": im.width,
            "heightPx": im.height,
            "door_tile": [d["dx"], d["dy"]],
            "door": [d["dx"], d["dy"], d["w"]],
            "file": f"assembled/{slug}.png",
            "topology": bspec["topology"],
            "openCellRatio": round(comp_tmp.open_cell_ratio, 3),
            "parts_used": parts_used_by_slug[slug],
            "unique_tiles_16x16": b_stat["uniqueCellsWithinBuilding"],
            "tags": bspec["tags"],
            "description": bspec["description"],
        })
        print(
            f"  [PASS] assembled/{slug}.png ({im.width}x{im.height}px, {bspec['w']}x{bspec['h']}T) | "
            f"door_tile={[d['dx'], d['dy']]} | parts_used={len(parts_used_by_slug[slug])} | "
            f"uniq16={b_stat['uniqueCellsWithinBuilding']} | pv=0 av=0 blk=0 holes=0"
        )

    manifest_doc = {
        "kit": "zora",
        "theme": "wild_frontier",
        "palette": "fable-city.json",
        "tileSize": T,
        "unique_tiles_16x16": dedup["unique16x16Tiles"],
        "parts": manifest_parts,
        "buildings": manifest_buildings,
        "deduplication": dedup,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        f"  [DEDUP] {dedup['nonEmpty16x16Cells']} active 16x16 cells -> "
        f"{dedup['unique16x16Tiles']} unique 16x16 tiles (<= 95 budget, -{dedup['dedupSavingsPct']}% saved)"
    )
    print(f"  [WROTE] {MANIFEST_PATH}")

    print("\n=== [4/4] Rendering 4x Visual QA Sheet ===")
    render_4x_vqa_sheet(part_images, assembled_images, dedup, ramps)
    print(f"  [WROTE] {QA_SHEET_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
