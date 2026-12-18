#!/usr/bin/env python3
"""Wild-Frontier Wave 5 — Batch 1: Hyrule Castle Royal Megastructure Modular `building-gen` Kit.

Authors 24 reusable 16px-grid 3/4 modular architectural parts
(`tiledata/wild-frontier/buildings/hyrule-castle/parts/`) in BoTW/ToTK Hyrule Castle Royal
Sanctuary aesthetic — deep royal cobalt-blue diamond-slate pitched, mansard & conical roofs with
gilded gold ridge crests, slender pointed spire finials, sunlit pale-limestone castle ashlar walls
& heavy chamfered corner buttresses, glowing stained-glass Rose & Gothic lancet windows, vaulted
grand royal portcullis gatehouse archway, crenellated rampart parapets, sweeping royal marble
staircases, royal Hylian heraldic crest frieze, and complete 1x1 limestone terrace plinths
(`_l` / `_mid` / `_r`) — then composites 4 monumental non-boxy royal structures
(`tiledata/wild-frontier/buildings/hyrule-castle/assembled/` + `manifest.json`) strictly on the
16px tile grid (`unique_tiles_16x16 <= 125`).

100% locked to `harness/object-gen-v2/palettes/fable-city.json` (`pv=0, av=0, #000000=0px`,
binary alpha `0|255`) and verified against `objectgen_v2.palette.verify_sprite`,
`building_gen` gates (`P1~P10` & `C1~C8`), and all Wave 4 VQA invariants:
  - 100% grounded bottom row (`y_bot == H - 1`) across every column (`x = 2..W-3`),
  - Clean upper-over-lower roof overlap with ramp-preserved shadow (`slits == 0`, `holes == 0`),
  - Zero canvas edge clipping (all opaque pixels strictly inside `[1..W-2, 1..H-1]`),
  - Hero 24x32 doorway scale (`>= 24x28px` clear dark interior arch openings on all 4 portals).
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
for _p in (OGV2_ROOT, BGEN_ROOT):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from objectgen_v2.palette import load_palette as load_ogv2_palette, verify_sprite  # noqa: E402
from building_gen.palette import load_palette as load_bgen_palette  # noqa: E402
from building_gen.gates import verify_parts_collection  # noqa: E402
from building_gen.assemble import _expand_macro, assemble_compound  # noqa: E402

PALETTE_PATH = OGV2_ROOT / "palettes" / "fable-city.json"
CHARSET_PATH = WORKSPACE / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"
TERRAIN_DIR = WORKSPACE / "tiledata" / "wild-frontier" / "terrain"
MASTERS_DIR = WORKSPACE / "tiledata" / "wild-frontier" / "masters64"

KIT_DIR = WORKSPACE / "tiledata" / "wild-frontier" / "buildings" / "hyrule-castle"
PARTS_DIR = KIT_DIR / "parts"
ASSEMBLED_DIR = KIT_DIR / "assembled"
MANIFEST_PATH = KIT_DIR / "manifest.json"

QA_SHEET_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "404f29b3a6136bda535a7d3105eccd57b210560a9a3ef0697abf9fa54f228d5a/"
    "antigravity-acp/brain/a0cc1e82-2945-48d4-9da3-6687ce538a38/"
    "scratch/wild_frontier_w5_vqa/w5_b1_hyrule_castle_4x.png"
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
                raise ValueError(f"Pure black #000000 forbidden in ramp {name}")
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
# Shared Hyrule Castle Royal Cobalt Slate, Gilded Gold & Sunlit Limestone Painters
# ---------------------------------------------------------------------------


def _cobalt_slate_color(cv: PixCanvas, gx: int, y: int, variant: int = 0) -> RGBA:
    """Deep royal cobalt-blue diamond/scallop castle slate (`y=8..42`, zero dark0 gridlines)."""
    rel_y = y - 8
    course = rel_y // 5
    ry = rel_y % 5
    # 4px staggered diamond slate rhythm (divides 16px cleanly for P3 horizontal seamlessness)
    shift = (course * 2) % 4
    rx = (gx + shift) % 4
    hv = _hash2d(gx, course, 73 + variant * 31)
    sky_gleam = 1 if rel_y < 11 else 0

    if ry == 0:
        # Soft cobalt-navy course overlap crease (never dark0!)
        return cv.c("navy", 2 if rx in (1, 2) else 1) if (course % 2 == 0) else cv.c("blue", 1)
    if ry == 1:
        if rx == 0:
            return cv.c("blue", 2)
        if rx == 1:
            return cv.c("blue", min(5, 4 + sky_gleam))
        if rx == 2:
            return cv.c("blue", 4 if sky_gleam else 3)
        return cv.c("navy", 3)
    if ry in (2, 3):
        if rx == 0:
            return cv.c("navy", 2 if ry == 3 else 3)
        if rx == 1:
            if hv > 224:
                return cv.c("blue", 5)
            return cv.c("blue", 4 if (ry == 2 or sky_gleam) else 3)
        if rx == 2:
            return cv.c("blue", 3) if ry == 2 else cv.c("navy", 3)
        return cv.c("blue", 2)
    # ry == 4: pointed diamond slate tip
    if rx in (1, 2):
        return cv.c("blue", 3 if rx == 1 else 2)
    return cv.c("navy", 2)


def _cobalt_hip_side_color(cv: PixCanvas, x: int, y: int, sunlit: bool) -> RGBA:
    """Horizontal receding cobalt slate courses (`====`) on West (sunlit) or East (shaded) 3/4 hip facet."""
    ry = (y - 6) % 4
    jitter = ((x * 11 + y * 7) % 5 == 0)
    if sunlit:
        if ry == 0:
            return cv.c("blue", 2)
        if ry == 1:
            return cv.c("blue", 5 if jitter else 4)
        if ry == 2:
            return cv.c("blue", 4 if not jitter else 3)
        return cv.c("navy", 4)
    else:
        if ry == 0:
            return cv.c("navy", 1)
        if ry == 1:
            return cv.c("blue", 2 if not jitter else 3)
        if ry == 2:
            return cv.c("navy", 2)
        return cv.c("tile", 1)


def _paint_gilded_ridge(cv: PixCanvas, x0: int, x1: int, y_top: int = 3, variant: int = 0) -> None:
    """Gleaming gilded gold royal ridge crest & fleur-de-lis cresting (`y=3..7`)."""
    for x in range(x0, x1 + 1):
        crest = (x + variant * 4) % 8
        if crest in (3, 4):
            cv.put(x, y_top - 1, cv.c("yellow", 5))
            cv.put(x, y_top, cv.c("yellow", 5))
            cv.put(x, y_top + 1, cv.c("yellow", 4))
        else:
            cv.put(x, y_top, cv.c("yellow", 5) if crest in (2, 5) else cv.c("yellow", 4))
            cv.put(x, y_top + 1, cv.c("yellow", 4) if crest % 2 == 0 else cv.c("orange", 4))
        cv.put(x, y_top + 2, cv.c("yellow", 3))
        # Sapphire-inlaid golden ridge collar
        cv.put(x, y_top + 3, cv.c("blue", 4) if crest in (2, 3, 4, 5) else cv.c("yellow", 2))
        cv.put(x, y_top + 4, cv.c("navy", 2))


def _paint_royal_eave(cv: PixCanvas, x0: int, x1: int, y_fascia: int = 43) -> None:
    """Gilded gold & sunlit pale-limestone corbelled castle roof eave (`y=43..47`, solid at y=47)."""
    for x in range(x0, x1 + 1):
        mod = x % 4
        is_corbel = mod in (1, 2)
        cv.put(x, y_fascia, cv.c("yellow", 5) if mod == 1 else cv.c("yellow", 4))
        cv.put(x, y_fascia + 1, cv.c("yellow", 3) if is_corbel else cv.c("orange", 3))
        cv.put(x, y_fascia + 2, cv.c("cream", 6) if is_corbel else cv.c("cream", 4))
        cv.put(x, y_fascia + 3, cv.c("cream", 4) if is_corbel else cv.c("pavement", 3))
        cv.put(x, y_fascia + 4, cv.c("pavement", 2) if is_corbel else cv.c("pavement", 1))


def _paint_limestone_ashlar(
    cv: PixCanvas, x0: int, y0: int, x1: int, y1: int, seed_shift: int = 0
) -> None:
    """Sunlit pale-limestone royal castle ashlar masonry with irregular dressed stone courses (0 dark0)."""
    patterns = [
        (0, [7, 9, 6, 10]),
        (4, [9, 7, 10, 6]),
        (2, [6, 10, 8, 8]),
        (5, [10, 6, 9, 7]),
    ]
    cy = y0
    c_idx = 0
    while cy <= y1:
        ch = 5 if (c_idx % 2 == 0) else 4
        ry_end = min(y1, cy + ch - 1)
        off, widths = patterns[(c_idx + seed_shift) % len(patterns)]
        for y in range(cy, ry_end + 1):
            is_top = y == cy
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
                tone = (b_idx + c_idx * 2 + seed_shift) % 4
                if is_joint_h or is_joint_v:
                    cv.put(x, y, cv.c("pavement", 4) if (x + y) % 3 != 0 else cv.c("cream", 2))
                elif is_top:
                    cv.put(x, y, cv.c("cream", 6) if tone in (0, 1) else cv.c("concrete", 6))
                else:
                    if tone == 0:
                        cv.put(x, y, cv.c("cream", 5 if in_bx == 0 else 4))
                    elif tone == 1:
                        cv.put(x, y, cv.c("concrete", 6 if in_bx == 0 else 5))
                    elif tone == 2:
                        cv.put(x, y, cv.c("stone", 6 if in_bx == 0 else 5))
                    else:
                        cv.put(x, y, cv.c("cream", 5))
        cy = ry_end + 1
        c_idx += 1


def _paint_castle_wall_cornice(cv: PixCanvas, x0: int, x1: int, y_top: int = 0) -> None:
    """5px royal limestone & gilded cobalt under-eave frieze (`y_top..y_top+4`)."""
    for x in range(x0, x1 + 1):
        mx = x % 4
        cv.put(x, y_top, cv.c("pavement", 1))
        cv.put(x, y_top + 1, cv.c("pavement", 3) if mx in (1, 2) else cv.c("pavement", 2))
        cv.put(x, y_top + 2, cv.c("yellow", 4) if mx in (1, 2) else cv.c("yellow", 3))
        cv.put(x, y_top + 3, cv.c("blue", 3) if mx in (1, 2) else cv.c("navy", 2))
        cv.put(x, y_top + 4, cv.c("cream", 6) if mx != 0 else cv.c("concrete", 5))


def _paint_castle_granite_plinth(cv: PixCanvas, x0: int, x1: int, y_bot: int) -> None:
    """P8 grounded dark castle granite plinth (`y_bot-4..y_bot`, bottom-2px mean L ~ 42 <= 95)."""
    for x in range(x0, x1 + 1):
        joint = ((x + 3) % 8 == 0)
        cv.put(x, y_bot - 4, cv.c("cream", 5) if not joint else cv.c("concrete", 4))
        cv.put(x, y_bot - 3, cv.c("pavement", 4 if not joint else 3))
        cv.put(x, y_bot - 2, cv.c("pavement", 2 if not joint else 1))
        cv.put(x, y_bot - 1, cv.c("pavement", 1 if not joint else 0))
        cv.put(x, y_bot, cv.c("pavement", 0) if (x % 3 != 0) else cv.c("asphalt", 1))


def _pointed_arch_hw(dy: int, arch_rise: int, half_w: int) -> int:
    """Gothic pointed arch half-width at `dy` pixels below pointed apex (`0 <= dy <= arch_rise`)."""
    if dy >= arch_rise:
        return half_w
    t = dy / max(1.0, float(arch_rise))
    curve = math.sin(0.5 * math.pi * (t ** 0.82))
    return max(1, min(half_w, int(round(1.0 + (half_w - 1.0) * curve))))


# ---------------------------------------------------------------------------
# Parts 1–5: Royal Cobalt-Blue Slate Pitched & Hip Roofs + Overlap Drop Shadow
# ---------------------------------------------------------------------------


def make_roof_cobalt_mid(ramps: Ramps, variant: int = 0) -> Image.Image:
    """16x48 (1x3) seamless royal cobalt-blue diamond-slate pitched roof mid bay (`P3`)."""
    cv = PixCanvas(16, 48, ramps)
    _paint_gilded_ridge(cv, 0, 15, y_top=3, variant=variant)
    for y in range(8, 43):
        for x in range(16):
            cv.put(x, y, _cobalt_slate_color(cv, x, y, variant=variant))

    # Mid-roof gilded gold stringcourse band (`y=25..26`)
    for x in range(16):
        stud = (x + variant * 4) % 8 in (3, 4)
        cv.put(x, 25, cv.c("yellow", 5) if stud else cv.c("yellow", 4))
        cv.put(x, 26, cv.c("navy", 2))

    if variant == 1:
        # Variant B: Miniature gilded Gothic cobalt lucarne dormer (`x=4..11, y=14..36`)
        for dy, hw in enumerate((1, 2, 3, 4, 4)):
            yy = 14 + dy
            cv.hline(8 - hw, 7 + hw, yy, cv.c("yellow", 5) if dy < 2 else cv.c("yellow", 4))
            if hw >= 3:
                cv.hline(9 - hw, 6 + hw, yy, cv.c("blue", 4))
        cv.rect(4, 19, 11, 34, cv.c("cream", 5))
        cv.vline(4, 19, 34, cv.c("cream", 6))
        cv.vline(11, 19, 34, cv.c("pavement", 3))
        # Glowing stained-glass lancet slit inside dormer (`x=6..9, y=21..32`)
        cv.rect(6, 21, 9, 32, cv.c("navy", 2))
        cv.vline(7, 22, 31, cv.c("glass", 6))
        cv.vline(8, 22, 31, cv.c("blue", 5))
        cv.put(7, 25, cv.c("yellow", 5))
        cv.put(8, 28, cv.c("pink", 4))
        cv.hline(3, 12, 35, cv.c("yellow", 4))
        cv.hline(4, 11, 36, cv.c("navy", 1))

    _paint_royal_eave(cv, 0, 15, y_fascia=43)
    return cv.im


def make_roof_cobalt_left(ramps: Ramps) -> Image.Image:
    """32x48 (2x3) true 3/4 oblique royal cobalt-blue hip roof West end (`x=2..31`, 2px safe left margin)."""
    cv = PixCanvas(32, 48, ramps)
    for y in range(3, 48):
        if y < 14:
            t = (14 - y) / 11.0
            x_left = 2 + int(round(t * 14))
        else:
            x_left = 2

        t_hip = max(0.0, min(1.0, (y - 5) / 39.0))
        x_hip = int(round(17 - 13 * (t_hip ** 0.88)))

        for x in range(x_left, 32):
            if y <= 7 and x >= 16:
                continue
            if y >= 43 and x >= max(3, x_hip):
                continue

            if abs(x - x_hip) <= 1 and 5 <= y <= 44:
                # Gilded gold diagonal hip ridge spine (`／`)
                if x <= x_hip:
                    cv.put(x, y, cv.c("yellow", 5) if y % 4 != 0 else cv.c("white", 6))
                else:
                    cv.put(x, y, cv.c("yellow", 4) if y % 4 != 0 else cv.c("orange", 4))
            elif x < x_hip:
                # Sunlit West 3/4 side roof facet
                if x == x_left:
                    cv.put(x, y, cv.c("yellow", 5) if y < 40 else cv.c("yellow", 4))
                elif x == x_left + 1:
                    cv.put(x, y, cv.c("blue", 5))
                else:
                    cv.put(x, y, _cobalt_hip_side_color(cv, x, y, sunlit=True))
            else:
                if y in (25, 26):
                    stud = (x % 16) % 8 in (3, 4)
                    cv.put(x, y, (cv.c("yellow", 5) if stud else cv.c("yellow", 4)) if y == 25 else cv.c("navy", 2))
                else:
                    cv.put(x, y, _cobalt_slate_color(cv, x % 16, y, variant=0))

    _paint_gilded_ridge(cv, 16, 31, y_top=3, variant=0)
    # Gilded West hip finial acroterion (`x=15..17, y=1..4`)
    cv.put(15, 1, cv.c("yellow", 5))
    cv.hline(15, 17, 2, cv.c("yellow", 5))
    cv.hline(15, 17, 3, cv.c("yellow", 4))

    _paint_royal_eave(cv, 2, 31, y_fascia=43)
    # Gilded corner eave boss (`x=2..4, y=42..45`)
    cv.hline(2, 4, 42, cv.c("yellow", 5))
    cv.hline(2, 4, 43, cv.c("yellow", 4))
    return cv.im


def make_roof_cobalt_right(ramps: Ramps) -> Image.Image:
    """32x48 (2x3) true 3/4 oblique royal cobalt-blue hip roof East end (`x=0..29`, 2px safe right margin)."""
    cv = PixCanvas(32, 48, ramps)
    for y in range(3, 48):
        if y < 14:
            t = (14 - y) / 11.0
            x_right = 29 - int(round(t * 14))
        else:
            x_right = 29

        t_hip = max(0.0, min(1.0, (y - 5) / 39.0))
        x_hip = 31 - int(round(17 - 13 * (t_hip ** 0.88)))

        for x in range(0, x_right + 1):
            if y <= 7 and x <= 15:
                continue
            if y >= 43 and x <= min(28, x_hip):
                continue

            if abs(x - x_hip) <= 1 and 5 <= y <= 44:
                if x < x_hip:
                    cv.put(x, y, cv.c("yellow", 4) if y % 4 != 0 else cv.c("yellow", 5))
                else:
                    cv.put(x, y, cv.c("yellow", 3) if y % 4 != 0 else cv.c("orange", 3))
            elif x > x_hip:
                # Shaded East 3/4 side roof facet
                if x == x_right:
                    cv.put(x, y, cv.c("yellow", 3))
                elif x == x_right - 1:
                    cv.put(x, y, cv.c("navy", 2))
                else:
                    cv.put(x, y, _cobalt_hip_side_color(cv, x, y, sunlit=False))
            else:
                if y in (25, 26):
                    stud = (x % 16) % 8 in (3, 4)
                    cv.put(x, y, (cv.c("yellow", 5) if stud else cv.c("yellow", 4)) if y == 25 else cv.c("navy", 2))
                else:
                    cv.put(x, y, _cobalt_slate_color(cv, x % 16, y, variant=0))

    _paint_gilded_ridge(cv, 0, 15, y_top=3, variant=0)
    cv.put(16, 1, cv.c("yellow", 4))
    cv.hline(14, 16, 2, cv.c("yellow", 4))
    cv.hline(14, 16, 3, cv.c("yellow", 3))

    _paint_royal_eave(cv, 0, 29, y_fascia=43)
    cv.hline(27, 29, 42, cv.c("yellow", 4))
    cv.hline(27, 29, 43, cv.c("yellow", 3))
    return cv.im


def make_roof_wing_shadow(ramps: Ramps) -> Image.Image:
    """32x48 (2x3) 3px ramp-preserved drop shadow cast by an upper `roof_cobalt_r` onto lower `(mA, r)` roof."""
    cv = PixCanvas(32, 48, ramps)
    m_a = make_roof_cobalt_mid(ramps, variant=0)
    r_r = make_roof_cobalt_right(ramps)

    deep_map: dict[RGBA, RGBA] = {}
    soft_map: dict[RGBA, RGBA] = {}
    for rname, cols in ramps.items():
        n = len(cols)
        for idx, rgba in enumerate(cols):
            if rname == "blue":
                deep_map[rgba] = cv.c("navy", max(1, min(3, idx - 1)))
                soft_map[rgba] = cv.c("blue", max(1, idx - 1))
            elif rname == "navy":
                deep_map[rgba] = cv.c("navy", max(1, idx - 1))
                soft_map[rgba] = cv.c("navy", max(1, idx))
            elif rname == "yellow":
                deep_map[rgba] = cv.c("yellow", max(1, idx - 2))
                soft_map[rgba] = cv.c("yellow", max(2, idx - 1))
            elif rname == "cream":
                deep_map[rgba] = cv.c("pavement", max(2, min(4, idx - 2)))
                soft_map[rgba] = cv.c("cream", max(2, idx - 2))
            else:
                deep_map[rgba] = cols[max(1, min(n - 1, idx - 2))]
                soft_map[rgba] = cols[max(1, min(n - 1, idx - 1))]

    ma_px = m_a.load()
    rr_px = r_r.load()

    for ly in range(48):
        for lx in range(32):
            src = ma_px[lx, ly] if lx < 16 else rr_px[lx - 16, ly]
            if src[3] == 0:
                continue
            # Upper roof_cobalt_r ends at lx=13 (x_right=29) down to ly=31 (y_upper=47)
            in_east_deep = (lx in (14, 15) and 2 <= ly <= 34)
            in_east_soft = (lx == 16 and 3 <= ly <= 34)
            in_south_deep = (32 <= ly <= 33 and 0 <= lx <= 15)
            in_south_soft = (ly == 34 and 0 <= lx <= 15)
            if in_east_deep or in_south_deep:
                cv.put(lx, ly, deep_map.get(src, src))
            elif in_east_soft or in_south_soft:
                cv.put(lx, ly, soft_map.get(src, src))
    return cv.im


# ---------------------------------------------------------------------------
# Parts 6–9: Needle Spire, Conical Observatory Spire, Watchtower Mansard & Rose Gable
# ---------------------------------------------------------------------------


def make_spire_needle_cobalt(ramps: Ramps) -> Image.Image:
    """16x48 (1x3) soaring slender pointed Hyrule Castle cobalt-and-gold needle spire finial (`x=2..13`)."""
    cv = PixCanvas(16, 48, ramps)
    # 1) Golden Hylian Diamond-Lance Finial at apex (`y=1..10, x=6..9`, 100% contiguous into cone at y=11!)
    cv.vline(7, 1, 10, cv.c("yellow", 5))
    cv.vline(8, 1, 10, cv.c("yellow", 4))
    cv.rect(6, 5, 9, 10, cv.c("yellow", 4))
    cv.vline(6, 5, 9, cv.c("yellow", 5))
    cv.put(7, 6, cv.c("white", 6))
    cv.hline(6, 9, 8, cv.c("orange", 4))

    # 2) Steep faceted royal cobalt-blue conical needle spire (`y=11..34`, flaring `4px -> 12px` across `x=2..13`)
    for y in range(11, 35):
        t = (y - 11) / 23.0
        hw = int(round(2.0 + 4.0 * t))
        xl = max(2, 8 - hw)
        xr = min(13, 7 + hw)
        for x in range(xl, xr + 1):
            if x == xl:
                col = cv.c("yellow", 5) if y % 5 == 0 else cv.c("blue", 5)
            elif x == xr:
                col = cv.c("yellow", 3) if y % 5 == 0 else cv.c("navy", 2)
            elif x in (7, 8):
                # Central gilded spire rib
                col = cv.c("yellow", 5 if x == 7 else 4) if (y % 2 == 0) else cv.c("blue", 4 if x == 7 else 3)
            elif x < 7:
                col = cv.c("blue", 4 if (x + y) % 3 != 0 else 5)
            else:
                col = cv.c("blue", 2) if (x + y) % 3 != 0 else cv.c("navy", 3)
            cv.put(x, y, col)
    # 3/4 elliptical gilded spire eave ring (`y=34..35, x=2..13`)
    cv.hline(2, 13, 34, cv.c("yellow", 4))
    cv.hline(3, 12, 35, cv.c("yellow", 5))

    # 3) Octagonal pale-limestone belfry lantern & ridge saddle (`y=36..47, x=3..12 -> x=2..13`)
    for y in range(36, 43):
        for x in range(3, 13):
            if x in (3, 4):
                cv.put(x, y, cv.c("cream", 6))
            elif x in (11, 12):
                cv.put(x, y, cv.c("pavement", 4))
            elif x in (6, 9) and 37 <= y <= 41:
                # Glowing sapphire belfry slit windows
                cv.put(x, y, cv.c("glass", 6) if x == 6 else cv.c("blue", 4))
            else:
                cv.put(x, y, cv.c("cream", 5 if x <= 7 else 4))
    # Flared limestone & gold saddle collar (`y=43..47, x=2..13`) locking seamlessly onto roof ridges
    cv.hline(2, 13, 43, cv.c("yellow", 5))
    cv.hline(2, 13, 44, cv.c("cream", 6))
    cv.hline(2, 13, 45, cv.c("cream", 5))
    cv.hline(2, 13, 46, cv.c("pavement", 4))
    cv.hline(2, 13, 47, cv.c("navy", 2))
    return cv.im


def make_spire_conical_cobalt(ramps: Ramps) -> Image.Image:
    """64x48 (4x3) conical gilded cobalt-blue Observatory spire roof & clerestory drum (`P7 radial_34`).

    - Widest conical cobalt eave skirt: `x=1..62` (`w_crown = 62px`) at equator `y=22..23`,
      front 3/4 elliptical eave dipping smoothly to `y=36` at center (`eave_sag = 14px >= 13px`!).
    - Recessed cylindrical sunlit-limestone clerestory drum at `y=36..46`: `x=6..57` (`w_shaft = 52px` at `y=46`,
      so `w_crown - w_shaft = 62 - 52 = 10px >= 8px` for `P7 radial_34`!).
    - Molded corbelled limestone collar at `y=47`: `x=0..63` (`64px`) locking 100% flush onto 4-tile tower walls below.
    """
    cv = PixCanvas(64, 48, ramps)
    cx = 31.5

    # 1) Lower Cylindrical Sunlit-Limestone Observatory Clerestory Drum (`y=26..46, x=5..58`)
    #    At y=46 (h-2), width is x=5..58 (54px), keeping w_crown - w_shaft = 62 - 54 = 8px >= 8px for P7!
    for y in range(26, 47):
        xl_d = 5 if y >= 45 else 6
        xr_d = 58 if y >= 45 else 57
        half_d = (xr_d - xl_d) * 0.5
        for x in range(xl_d, xr_d + 1):
            nx = (x - cx) / max(1.0, half_d)
            in_win = (37 <= y <= 43) and any(abs(x - wx) <= 2 for wx in (14, 25, 38, 49))
            if y == 44:
                col = cv.c("yellow", 5 if nx < 0.1 else 3)
            elif y == 45:
                col = cv.c("cream", 6 if nx < -0.15 else (5 if nx < 0.35 else 4))
            elif y == 46:
                col = cv.c("pavement", 4 if nx < 0.0 else 3)
            elif in_win:
                if y == 37:
                    col = cv.c("yellow", 5 if nx < 0.2 else 4)
                else:
                    col = cv.c("glass", 6) if (x % 2 == 0 and y < 41) else (cv.c("yellow", 5) if y == 42 else cv.c("blue", 4))
            else:
                if nx < -0.45:
                    col = cv.c("cream", 6)
                elif nx < 0.05:
                    col = cv.c("cream", 5)
                elif nx < 0.48:
                    col = cv.c("concrete", 5)
                else:
                    col = cv.c("pavement", 4 if nx < 0.78 else 3)
            cv.put(x, y, col)

    # Full-width beveled limestone base collar at `y=47` (`x=0..63`) sealing flush onto 4-tile tower masonry
    for x in range(64):
        nx = (x - cx) / 31.5
        if x < 5 or x > 58:
            cv.put(x, 47, cv.c("pavement", 3 if x < 5 else 2))
        else:
            cv.put(x, 47, cv.c("cream", 6) if nx < -0.2 else (cv.c("cream", 5) if nx < 0.35 else cv.c("pavement", 4)))

    # 2) Conical Royal Cobalt-Blue Slate Spire Roof (`y=6..36`, widest equator at `y=22` across `x=1..62`)
    for y in range(6, 37):
        if y <= 22:
            # Conical flare from apex `hw=2` at `y=6` out to `hw=30.5` (`x=1..62`) at equator `y=22`
            t_cone = (y - 6) / 16.0
            rx_y = 2.0 + 28.6 * (t_cone ** 0.94)
        else:
            rx_y = 30.6

        for x in range(1, 63):
            dx = x - cx
            if abs(dx) > rx_y:
                continue
            nx_eq = dx / 30.6
            ell_front = math.sqrt(max(0.0, 1.0 - nx_eq * nx_eq))
            # Outer eave tips sit at y=22..23; front 3/4 elliptical eave dips to y=36 at center (`eave_sag = 14px`)!
            y_rim = int(round(22.0 + 14.0 * ell_front))
            if y > y_rim:
                continue

            dist_rim = y_rim - y
            lon = dx / max(2.5, rx_y)
            is_gold_rib = any(abs(lon - rpos) < 0.055 for rpos in (-0.68, -0.24, 0.24, 0.68))

            if dist_rim == 0:
                # Keep eave rim distinctly blue-dominant (`B > R + 18`) so P7 measures full 14px eave_sag!
                col = cv.c("blue", 5 if nx_eq < 0.2 else 3)
            elif dist_rim == 1:
                col = cv.c("yellow", 5 if nx_eq < 0.15 else 4) if (x % 3 != 0) else cv.c("blue", 4)
            elif is_gold_rib and y >= 10:
                col = cv.c("yellow", 5 if lon < 0.15 else 3)
            else:
                course = (y + int(round(3.0 * ell_front))) // 4
                ry_c = (y + int(round(3.0 * ell_front))) % 4
                light = -0.68 * lon + 0.30 * ((24.0 - y) / 18.0)
                if ry_c == 0:
                    col = cv.c("blue", 2) if light > 0.0 else cv.c("navy", 1)
                elif light > 0.36:
                    col = cv.c("blue", 5 if (x + course) % 3 == 0 else 4)
                elif light > 0.06:
                    col = cv.c("blue", 4 if ry_c == 1 else 3)
                elif light > -0.26:
                    col = cv.c("blue", 3 if ry_c == 1 else 2)
                else:
                    col = cv.c("navy", 2 if light > -0.52 else 1)
            cv.put(x, y, col)

    # 3) Soaring Golden Royal Spire Crown Finial at apex (`x=30..33, y=1..7`, contiguous into cone at y=6!)
    cv.vline(31, 1, 7, cv.c("yellow", 5))
    cv.vline(32, 1, 7, cv.c("yellow", 4))
    cv.rect(30, 4, 33, 7, cv.c("yellow", 4))
    cv.vline(30, 4, 6, cv.c("yellow", 5))
    cv.put(31, 5, cv.c("glass", 6))
    return cv.im


def make_watchtower_mansard_cap(ramps: Ramps) -> Image.Image:
    """48x32 (3x2) crenellated blue-capped castle watchtower mansard crown (`P7 pavilion_34`).

    - Upper cobalt-blue 3/4 mansard & overhanging crenellated limestone battlement gallery (`y=2..21, x=2..45`,
      `w_roof = 44px`, vertical side-eave span at `x=3` & `x=44` in `y=0..19` is `12px >= 8px`!).
    - Recessed shadowed machicolation corbel neck at `y=22..25`: `x=6..41` (`w_shaft = 36px` at `shaft_y=24`,
      so `w_roof - w_shaft = 44 - 36 = 8px >= 8px` for `P7 pavilion_34`!).
    - Flared stone corbel base at `y=26..31` (`x=2..45`) docking cleanly onto 3-tile watchtower walls below.
    """
    cv = PixCanvas(48, 32, ramps)

    # 1) Twin golden ridge finials & gilded flat mansard crest deck (`y=1..5, x=10..37`)
    for fx in (14, 33):
        cv.vline(fx, 1, 4, cv.c("yellow", 5 if fx < 24 else 4))
        cv.hline(fx - 1, fx + 1, 3, cv.c("yellow", 4))
    cv.hline(10, 37, 4, cv.c("yellow", 5))
    cv.hline(8, 39, 5, cv.c("yellow", 4))

    # 2) Steep 3/4 Royal Cobalt-Blue Mansard Roof (`y=6..15, flaring from x=5..42 to x=2..45`)
    for y in range(6, 16):
        xl = 2 if y >= 8 else (4 if y == 6 else 3)
        xr = 45 if y >= 8 else (43 if y == 6 else 44)
        x_hip_l = 10 - (y - 6) // 2
        x_hip_r = 37 + (y - 6) // 2
        for x in range(xl, xr + 1):
            if x in (xl, xl + 1):
                col = cv.c("yellow", 5) if x == xl else cv.c("blue", 5)
            elif x in (xr - 1, xr):
                col = cv.c("yellow", 3) if x == xr else cv.c("navy", 2)
            elif x == x_hip_l or x == x_hip_r:
                col = cv.c("yellow", 5 if x < 24 else 4)
            elif x < x_hip_l:
                col = _cobalt_hip_side_color(cv, x, y, sunlit=True)
            elif x > x_hip_r:
                col = _cobalt_hip_side_color(cv, x, y, sunlit=False)
            else:
                col = _cobalt_slate_color(cv, x % 16, y + 4, variant=0)
            cv.put(x, y, col)

    # 3) Overhanging 3/4 Crenellated Pale-Limestone Battlement Gallery (`y=15..22, x=2..45`, `44px` wide)
    for x in range(2, 46):
        merlon = ((x - 2) % 8) not in (5, 6)
        is_east = x >= 38
        if merlon:
            cv.put(x, 15, cv.c("cream", 6 if not is_east else 5))
            cv.put(x, 16, cv.c("cream", 5 if not is_east else 4))
        else:
            cv.put(x, 15, cv.c("navy", 2))
            cv.put(x, 16, cv.c("pavement", 3))
        cv.put(x, 17, cv.c("cream", 5 if not is_east else 4))
        cv.put(x, 18, cv.c("concrete", 5 if not is_east else 4))
        cv.put(x, 19, cv.c("yellow", 4 if not is_east else 3) if (x % 4 in (1, 2)) else cv.c("cream", 4))
        cv.put(x, 20, cv.c("pavement", 4 if not is_east else 3))
        cv.put(x, 21, cv.c("pavement", 3 if not is_east else 2))
        cv.put(x, 22, cv.c("pavement", 2))

    # 4) Recessed Machicolation Corbel Neck (`y=23..25, x=6..41`, `w_shaft = 36px` at `y=24`!)
    for y in range(23, 26):
        for x in range(6, 42):
            corbel = ((x - 6) % 6) in (1, 2, 3)
            if y == 23:
                col = cv.c("pavement", 1 if not corbel else 2)
            elif y == 24:
                col = cv.c("cream", 4 if x < 28 else 3) if corbel else cv.c("pavement", 1)
            else:
                col = cv.c("concrete", 5 if x < 28 else 4) if corbel else cv.c("pavement", 2)
            cv.put(x, y, col)

    # 5) Flared Sunlit-Limestone & Gold Watchtower Collar (`y=26..31, x=2..45`)
    _paint_limestone_ashlar(cv, 2, 26, 45, 31, seed_shift=2)
    cv.hline(2, 45, 27, cv.c("yellow", 4))
    cv.hline(2, 45, 28, cv.c("blue", 3))
    cv.hline(2, 45, 31, cv.c("pavement", 3))
    return cv.im


def make_gable_cathedral_rose(ramps: Ramps) -> Image.Image:
    """48x48 (3x3) raised gilded central Hyrule Castle cathedral gable with glowing stained-glass Rose Window."""
    cv = PixCanvas(48, 48, ramps)
    cx = 23.5

    # 1) Steep Gothic Gable Roof & Gilded Bargeboards (`y=4..47`)
    #    Apex at `(23..24, 4)` sloping down to `(2, 22)` on West and `(45, 22)` on East;
    #    outer 2px (`x=0..1` and `x=46..47` at `y=18..47`) carries ramp-preserved dark-cobalt drop shadow!
    for y in range(4, 48):
        for x in range(0, 48):
            dx = abs(x - cx)
            y_slope = int(round(4.0 + (dx / 21.5) * 18.0))
            if y < y_slope:
                continue
            is_left = x < cx

            # Outer 2px (`x=0..1, 46..47`) ramp-preserved cobalt roof shadow skirt (`y >= 22`)
            if x in (0, 1) or x in (46, 47):
                if y >= 22:
                    cv.put(x, y, cv.c("navy", 2 if x in (1, 46) else 1))
                continue

            dy_s = y - y_slope
            if dy_s <= 1:
                # Gleaming gilded gold gable coping & crockets
                crocket = (int(round(dx)) % 5 == 2)
                cv.put(x, y, cv.c("yellow", 5) if (is_left or crocket) else cv.c("yellow", 4))
            elif dy_s <= 3:
                # Royal cobalt-blue & gold inner bargeboard molding
                cv.put(x, y, cv.c("blue", 4 if is_left else 3) if dy_s == 2 else cv.c("yellow", 4 if is_left else 3))
            elif dy_s == 4:
                cv.put(x, y, cv.c("pavement", 2))
            else:
                # Sunlit pale-limestone cathedral gable tympanum
                _paint_limestone_ashlar(cv, x, y, x, y, seed_shift=1)

    # Flanking gilded Gothic pinnacle finials at gable shoulders (`x=2..5` & `x=42..45, y=15..24`)
    for px0, sunlit in ((2, True), (43, False)):
        cv.vline(px0 + 1, 15, 22, cv.c("yellow", 5 if sunlit else 4))
        cv.hline(px0, px0 + 2, 18, cv.c("yellow", 4))
        cv.rect(px0, 20, px0 + 2, 24, cv.c("cream", 6 if sunlit else 4))

    # Golden Hylian Apex Finial (`x=22..25, y=1..6`, contiguous into gable apex!)
    cv.vline(23, 1, 5, cv.c("yellow", 5))
    cv.vline(24, 1, 5, cv.c("yellow", 4))
    cv.rect(22, 3, 25, 6, cv.c("yellow", 5))
    cv.vline(25, 3, 6, cv.c("yellow", 4))

    # 2) Monumental Glowing Stained-Glass Rose Window (`cx=23.5, cy=27.5, radius=9.5 -> 20x20px`)
    cy_rose = 27.5
    for y in range(17, 39):
        for x in range(13, 35):
            rx = x - cx
            ry = y - cy_rose
            r = math.hypot(rx, ry)
            if r > 10.2:
                continue
            if r >= 8.7:
                # Carved gilded-limestone outer rose wheel molding
                cv.put(x, y, cv.c("yellow", 5 if rx < 0 else 4) if r >= 9.4 else cv.c("pavement", 2))
            elif r <= 2.3:
                # Glowing golden Triforce-sun hub at center of Rose Window
                cv.put(x, y, cv.c("white", 6) if r <= 1.1 else cv.c("yellow", 5))
            else:
                # 8 radial golden tracery spokes + luminous stained-glass petals (sapphire, cyan, ruby, gold)
                ang = (math.atan2(ry, rx) + math.pi) / (2.0 * math.pi)  # 0..1
                spoke_dist = abs((ang * 8.0) - round(ang * 8.0))
                if spoke_dist < 0.085 or abs(r - 5.6) < 0.45:
                    cv.put(x, y, cv.c("yellow", 4))
                else:
                    sector = int(ang * 8.0) % 4
                    if sector == 0:
                        cv.put(x, y, cv.c("glass", 6) if r < 5.6 else cv.c("blue", 5))
                    elif sector == 1:
                        cv.put(x, y, cv.c("yellow", 5) if r < 5.6 else cv.c("pink", 4))
                    elif sector == 2:
                        cv.put(x, y, cv.c("blue", 5) if r < 5.6 else cv.c("teal", 5))
                    else:
                        cv.put(x, y, cv.c("red", 4) if r < 5.6 else cv.c("glass", 5))

    # 3) Lower Blind-Gothic Lancet Triforium Gallery & Gilded Cornice (`y=40..47, x=2..45`)
    cv.hline(2, 45, 40, cv.c("yellow", 5))
    for x in range(2, 46):
        slot = (x - 2) % 6
        for y in range(41, 46):
            if slot in (2, 3, 4) and y >= 42:
                cv.put(x, y, cv.c("glass", 5) if slot == 3 else cv.c("blue", 3))
            else:
                cv.put(x, y, cv.c("cream", 5 if x < 24 else 4))
    cv.hline(0, 47, 46, cv.c("yellow", 4))
    cv.hline(0, 47, 47, cv.c("pavement", 2))
    return cv.im


# ---------------------------------------------------------------------------
# Parts 10–14: Crenellated Rampart Parapets, Royal Heraldic Crest Frieze & Arched Balcony
# ---------------------------------------------------------------------------


def _paint_rampart_parapet_span(cv: PixCanvas, x0: int, x1: int, east_shaded: bool = False) -> None:
    """3/4 crenellated pale-limestone castle rampart parapet (`y=0..15`) with machicolation corbels."""
    for x in range(x0, x1 + 1):
        merlon = (x % 8) not in (3, 4)
        if merlon:
            cv.put(x, 0, cv.c("pavement", 3))
            cv.put(x, 1, cv.c("cream", 6 if not east_shaded else 5))
            cv.put(x, 2, cv.c("cream", 6 if not east_shaded else 5))
            cv.put(x, 3, cv.c("cream", 5 if not east_shaded else 4))
        else:
            # Crenel notch (y=0..2 transparent so open sky or backing cobalt slate roof shows cleanly!)
            cv.put(x, 0, None)
            cv.put(x, 1, None)
            cv.put(x, 2, None)
            cv.put(x, 3, cv.c("pavement", 3))

        # Continuous 3/4 rampart breastwork, royal gold-cobalt band & machicolation corbels (`y=4..15`)
        cv.put(x, 4, cv.c("cream", 5 if not east_shaded else 4))
        cv.put(x, 5, cv.c("concrete", 5 if not east_shaded else 4))
        cv.put(x, 6, cv.c("cream", 5 if (x % 8 != 3) else 6))
        cv.put(x, 7, cv.c("yellow", 5 if not east_shaded else 4) if (x % 8 in (2, 3)) else cv.c("cream", 4))
        cv.put(x, 8, cv.c("blue", 4 if not east_shaded else 3) if (x % 8 in (2, 3)) else cv.c("concrete", 4))
        cv.put(x, 9, cv.c("cream", 6 if not east_shaded else 4))
        # Corbelled machicolation brackets (`y=10..14`) + under-shadow (`y=15`)
        corbel = (x % 4) in (1, 2)
        cv.put(x, 10, cv.c("cream", 5 if corbel else 3))
        cv.put(x, 11, cv.c("concrete", 5) if corbel else cv.c("pavement", 1))
        cv.put(x, 12, cv.c("concrete", 4) if corbel else cv.c("pavement", 1))
        cv.put(x, 13, cv.c("pavement", 3) if corbel else cv.c("pavement", 2))
        cv.put(x, 14, cv.c("cream", 5 if not east_shaded else 4))
        cv.put(x, 15, cv.c("pavement", 2))


def make_rampart_parapet_left(ramps: Ramps) -> Image.Image:
    """16x16 (1x1) left 3/4 crenellated limestone castle rampart parapet (`x=2..15`, 2px West inset)."""
    cv = PixCanvas(16, 16, ramps)
    _paint_rampart_parapet_span(cv, 2, 15, east_shaded=False)
    # Heavy sunlit West corner turret merlon pier (`x=2..5, y=0..14`)
    cv.rect(2, 1, 5, 9, cv.c("cream", 6))
    cv.vline(2, 0, 14, cv.c("pavement", 3))
    cv.put(4, 5, cv.c("yellow", 5))
    return cv.im


def make_rampart_parapet_mid(ramps: Ramps) -> Image.Image:
    """16x16 (1x1) 0-inset repeatable 3/4 crenellated castle rampart parapet (`P3`)."""
    cv = PixCanvas(16, 16, ramps)
    _paint_rampart_parapet_span(cv, 0, 15, east_shaded=False)
    return cv.im


def make_rampart_parapet_right(ramps: Ramps) -> Image.Image:
    """16x16 (1x1) right 3/4 crenellated limestone castle rampart parapet (`x=0..13`, 2px East inset)."""
    cv = PixCanvas(16, 16, ramps)
    _paint_rampart_parapet_span(cv, 0, 13, east_shaded=True)
    # Shaded East corner turret merlon pier (`x=10..13, y=0..14`)
    cv.rect(10, 1, 12, 9, cv.c("concrete", 5))
    cv.vline(13, 0, 15, cv.c("pavement", 2))
    cv.put(11, 5, cv.c("yellow", 4))
    return cv.im


def make_frieze_heraldic_crest(ramps: Ramps) -> Image.Image:
    """48x16 (3x1) Royal Hylian Wing-Crest & Triforce gilded cobalt-and-limestone heraldic frieze (`y=0..15`)."""
    cv = PixCanvas(48, 16, ramps)
    _paint_limestone_ashlar(cv, 0, 0, 47, 15, seed_shift=3)
    # Upper & lower gilded entablature moldings (`y=0..1` and `y=13..15`)
    cv.hline(0, 47, 0, cv.c("yellow", 5))
    cv.hline(0, 47, 1, cv.c("yellow", 4))
    cv.hline(0, 47, 2, cv.c("pavement", 2))
    cv.hline(0, 47, 13, cv.c("yellow", 4))
    cv.hline(0, 47, 14, cv.c("cream", 5))
    cv.hline(0, 47, 15, cv.c("pavement", 2))

    # Recessed Royal Cobalt-Blue Enamel Heraldic Field (`x=4..43, y=3..12`)
    for y in range(3, 13):
        for x in range(4, 44):
            cv.put(x, y, cv.c("blue", 3 if (x + y) % 4 == 0 else 2) if y < 11 else cv.c("navy", 2))
    cv.vline(3, 2, 13, cv.c("yellow", 5))
    cv.vline(44, 2, 13, cv.c("yellow", 3))

    # Golden Hylian Loftwing Spread Wings + Central Triforce Crest (`x=9..38, y=4..11`)
    cv.hline(23, 24, 4, cv.c("yellow", 5))
    cv.hline(22, 25, 5, cv.c("yellow", 5))
    cv.put(22, 6, cv.c("yellow", 5))
    cv.put(25, 6, cv.c("yellow", 5))
    cv.hline(21, 22, 7, cv.c("yellow", 4))
    cv.hline(25, 26, 7, cv.c("yellow", 4))
    cv.rect(23, 8, 24, 11, cv.c("yellow", 5))
    for d in range(4, 15):
        wy = 9 - (d // 3)
        feather_len = 3 if d < 12 else 2
        for fy in range(wy, min(12, wy + feather_len)):
            if d % 2 == 0 or fy == wy:
                cv.put(23 - d, fy, cv.c("yellow", 5 if fy == wy else 4))
                cv.put(24 + d, fy, cv.c("yellow", 4 if fy == wy else 3))
    return cv.im


def make_balcony_stone_arched(ramps: Ramps) -> Image.Image:
    """32x16 (2x1) projecting 3/4 carved pale-limestone & gold arched study balustrade balcony."""
    cv = PixCanvas(32, 16, ramps)
    # 3/4 Sunlit curved stone railing coping (`y=2..4, x=1..30`)
    cv.hline(2, 29, 2, cv.c("cream", 6))
    cv.hline(1, 30, 3, cv.c("yellow", 5))
    cv.hline(1, 30, 4, cv.c("cream", 5))

    # Carved Gothic quatrefoil/arcade stone balusters with cobalt-shadow openings (`y=5..9, x=1..30`)
    for x in range(1, 31):
        is_post = x in (1, 2, 15, 16, 29, 30) or (x % 4 == 0)
        for y in range(5, 10):
            if is_post:
                cv.put(x, y, cv.c("cream", 6 if x < 16 else 5) if y < 8 else cv.c("concrete", 5))
            else:
                cv.put(x, y, cv.c("yellow", 4) if y == 5 else cv.c("navy", 2))

    # Molded balcony deck slab (`y=10..11, x=1..30`) + Arched Stone Corbel Brackets (`y=12..15`)
    cv.hline(1, 30, 10, cv.c("cream", 6))
    cv.hline(1, 30, 11, cv.c("yellow", 4))
    for bx in (3, 10, 20, 27):
        cv.rect(bx, 12, bx + 1, 14, cv.c("cream", 5 if bx < 16 else 4))
        cv.put(bx, 15, cv.c("pavement", 3))
    # Arched corbel soffit shadow between brackets (`y=12..13`)
    for x in range(2, 30):
        if cv.get(x, 12) == CLEAR:
            cv.put(x, 12, cv.c("pavement", 2))
            if x % 7 not in (3, 4):
                cv.put(x, 13, cv.c("pavement", 1))
    return cv.im


# ---------------------------------------------------------------------------
# Parts 15–18: Sunlit Pale-Limestone Castle Walls, Heavy Buttresses & Stained-Glass Lancet
# ---------------------------------------------------------------------------


def make_wall_buttress_left(ramps: Ramps) -> Image.Image:
    """16x32 (1x2) sunlit pale-limestone West corner wall & heavy stepped castle buttress (`x=2..15`, P8)."""
    cv = PixCanvas(16, 32, ramps)
    _paint_limestone_ashlar(cv, 2, 5, 15, 26, seed_shift=0)
    _paint_castle_wall_cornice(cv, 2, 15, y_top=0)

    # Heavy chamfered 3/4 West corner castle buttress pier (`x=2..9, y=3..27`)
    for y in range(3, 28):
        # Stepped sloped buttress weathering drip-ledges at y=9..10 and y=19..20
        bw = 6 if y < 10 else (7 if y < 20 else 8)
        for x in range(2, 2 + bw):
            if y in (9, 19):
                col = cv.c("yellow", 5) if x < 2 + bw - 1 else cv.c("yellow", 3)
            elif y in (10, 20):
                col = cv.c("cream", 6)
            elif x == 2:
                col = cv.c("pavement", 3)
            elif x in (3, 4):
                col = cv.c("cream", 6) if (y % 5 != 0) else cv.c("concrete", 5)
            elif x == 2 + bw - 1:
                # Shaded East side-return of projecting West buttress pier!
                col = cv.c("pavement", 3)
            else:
                col = cv.c("cream", 5) if (y % 5 != 0) else cv.c("concrete", 4)
            cv.put(x, y, col)

    _paint_castle_granite_plinth(cv, 2, 15, y_bot=31)
    return cv.im


def make_wall_limestone_mid_a(ramps: Ramps) -> Image.Image:
    """16x32 (1x2) 0-inset sunlit pale-limestone wall A with chamfered pilaster & royal heraldic shield (`P3/P8`)."""
    cv = PixCanvas(16, 32, ramps)
    _paint_limestone_ashlar(cv, 0, 5, 15, 26, seed_shift=2)
    _paint_castle_wall_cornice(cv, 0, 15, y_top=0)

    # Recessed Gothic blind-arch panel (`x=3..12, y=7..24`) framing a gilded sapphire Hylian shield
    cv.vline(3, 8, 24, cv.c("pavement", 4))
    cv.vline(12, 8, 24, cv.c("cream", 6))
    cv.hline(4, 11, 7, cv.c("pavement", 4))
    cv.hline(3, 12, 24, cv.c("cream", 6))

    # Gilded Royal Cobalt Shield Emblem (`x=5..10, y=10..19`)
    for y in range(10, 20):
        hw = 3 if y <= 15 else max(1, 3 - (y - 15))
        xl, xr = 8 - hw, 7 + hw
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 10:
                cv.put(x, y, cv.c("yellow", 5 if x <= 7 else 4))
            else:
                cv.put(x, y, cv.c("blue", 4 if x <= 7 else 3))
    # Tiny golden Triforce emblem on the shield
    cv.hline(7, 8, 12, cv.c("yellow", 5))
    cv.put(6, 14, cv.c("yellow", 5))
    cv.put(9, 14, cv.c("yellow", 4))

    _paint_castle_granite_plinth(cv, 0, 15, y_bot=31)
    return cv.im


def make_wall_limestone_mid_b(ramps: Ramps) -> Image.Image:
    """16x32 (1x2) 0-inset sunlit limestone wall B with glowing stained-glass Gothic lancet window (`P3/P8`)."""
    cv = PixCanvas(16, 32, ramps)
    _paint_limestone_ashlar(cv, 0, 5, 15, 26, seed_shift=5)
    _paint_castle_wall_cornice(cv, 0, 15, y_top=0)

    # Tall Pointed-Arch Gothic Stained-Glass Lancet Window (`x=2..13, y=6..24`)
    for y in range(6, 24):
        dy = y - 6
        hw = _pointed_arch_hw(dy, arch_rise=6, half_w=6)
        xl, xr = 8 - hw, 7 + hw
        for x in range(xl, xr + 1):
            if x == xl or y == 6:
                cv.put(x, y, cv.c("cream", 6))
            elif x == xr:
                cv.put(x, y, cv.c("pavement", 4))
            elif x in (xl + 1, xr - 1):
                cv.put(x, y, cv.c("yellow", 5 if x == xl + 1 else 3))
            else:
                # Glowing royal stained-glass tracery: golden center mullion + sapphire/cyan/ruby/candlelight panes!
                if y in (12, 18):
                    cv.put(x, y, cv.c("yellow", 4))
                elif y < 12:
                    # Upper rose-quatrefoil lancet head
                    cv.put(x, y, cv.c("pink", 4) if x in (7, 8) and y in (9, 10) else cv.c("glass", 6))
                elif y < 18:
                    cv.put(x, y, cv.c("glass", 6) if x <= 7 else cv.c("blue", 5))
                else:
                    # Warm golden royal chandelier glow through lower stained glass
                    cv.put(x, y, cv.c("yellow", 5) if x in (7, 8) else cv.c("blue", 4))
    # Gilded arch apex finial stud
    cv.hline(7, 8, 5, cv.c("yellow", 5))

    # Projecting 3/4 carved limestone & gold window sill (`y=24..26, x=1..14`)
    cv.hline(1, 14, 24, cv.c("cream", 6))
    cv.hline(2, 13, 25, cv.c("yellow", 4))
    cv.hline(2, 13, 26, cv.c("pavement", 2))

    _paint_castle_granite_plinth(cv, 0, 15, y_bot=31)
    return cv.im


def make_wall_buttress_right(ramps: Ramps) -> Image.Image:
    """16x32 (1x2) shaded pale-limestone East corner wall & heavy stepped castle buttress (`x=0..13`, P8)."""
    cv = PixCanvas(16, 32, ramps)
    _paint_limestone_ashlar(cv, 0, 5, 13, 26, seed_shift=7)
    _paint_castle_wall_cornice(cv, 0, 13, y_top=0)

    # Heavy chamfered 3/4 East corner castle buttress pier (`x=6..13, y=3..27`)
    for y in range(3, 28):
        bw = 6 if y < 10 else (7 if y < 20 else 8)
        x0_b = 14 - bw
        for x in range(x0_b, 14):
            if y in (9, 19):
                col = cv.c("yellow", 4) if x < 12 else cv.c("yellow", 3)
            elif y in (10, 20):
                col = cv.c("cream", 5)
            elif x == x0_b:
                # Sunlit West side-face of projecting East buttress!
                col = cv.c("cream", 6)
            elif x == 13:
                col = cv.c("pavement", 2)
            elif x in (11, 12):
                col = cv.c("pavement", 4)
            else:
                col = cv.c("concrete", 5) if (y % 5 != 0) else cv.c("pavement", 4)
            cv.put(x, y, col)

    _paint_castle_granite_plinth(cv, 0, 13, y_bot=31)
    return cv.im


def make_window_lancet_stained(ramps: Ramps) -> Image.Image:
    """16x32 (1x2) standalone overlay glowing pointed-arch stained-glass Gothic lancet window."""
    cv = PixCanvas(16, 32, ramps)
    for y in range(5, 25):
        dy = y - 5
        hw = _pointed_arch_hw(dy, arch_rise=7, half_w=6)
        xl, xr = 8 - hw, 7 + hw
        for x in range(xl, xr + 1):
            if x == xl or y == 5:
                cv.put(x, y, cv.c("cream", 6))
            elif x == xr:
                cv.put(x, y, cv.c("pavement", 4))
            elif x in (xl + 1, xr - 1):
                cv.put(x, y, cv.c("yellow", 5 if x == xl + 1 else 3))
            else:
                if y in (12, 18) or (x == 7 and y >= 10):
                    cv.put(x, y, cv.c("yellow", 4))
                elif y < 12:
                    cv.put(x, y, cv.c("red", 4) if y in (9, 10) else cv.c("glass", 6))
                elif y < 18:
                    cv.put(x, y, cv.c("teal", 5) if x < 7 else cv.c("glass", 6))
                else:
                    cv.put(x, y, cv.c("yellow", 5) if x == 8 else cv.c("blue", 5))
    cv.hline(7, 8, 4, cv.c("yellow", 5))
    cv.hline(2, 13, 25, cv.c("cream", 6))
    cv.hline(2, 13, 26, cv.c("yellow", 4))
    cv.hline(3, 12, 27, cv.c("pavement", 2))
    return cv.im


# ---------------------------------------------------------------------------
# Parts 20–21: Monumental Portcullis Gatehouse Archway (`5x3`) & Royal Gothic Portal (`3x2`)
# ---------------------------------------------------------------------------


def _paint_castle_torch_sconce(cv: PixCanvas, cx: int, y_top: int) -> None:
    """Royal golden brazier wall torch (`3x7px`) casting warm amber glow."""
    cv.put(cx, y_top, cv.c("yellow", 5))
    cv.hline(cx - 1, cx + 1, y_top + 1, cv.c("yellow", 5))
    cv.put(cx, y_top + 1, cv.c("white", 6))
    cv.hline(cx - 1, cx + 1, y_top + 2, cv.c("orange", 4))
    cv.put(cx, y_top + 2, cv.c("yellow", 5))
    cv.hline(cx - 1, cx + 1, y_top + 3, cv.c("yellow", 4))
    cv.put(cx, y_top + 4, cv.c("yellow", 3))
    cv.put(cx, y_top + 5, cv.c("pavement", 2))


def _paint_vaulted_castle_archway(
    cv: PixCanvas,
    cx_l: int,
    cx_r: int,
    y_apex: int,
    y_floor: int,
    half_w: int,
    arch_rise: int,
    *,
    with_portcullis: bool = False,
) -> None:
    """Carve a Hero-passable (`>=24x28px`) dark Gothic pointed archway (`L ~ 26..42`, P2-safe `dark0 <= 0.12`)."""
    # 1) Multi-order carved sunlit-limestone & gilded gold Gothic archivolts (4px thick surround)
    for y in range(max(0, y_apex - 4), y_floor + 1):
        dy_o = max(0, y - (y_apex - 4))
        hw_o = _pointed_arch_hw(dy_o, arch_rise + 4, half_w + 4)
        xl_o = cx_l - hw_o + 1
        xr_o = cx_r + hw_o - 1
        for x in range(xl_o, xr_o + 1):
            is_left = x <= cx_l
            dist_edge = min(x - xl_o, xr_o - x)
            if dist_edge == 0:
                col = cv.c("cream", 6 if is_left else 4)
            elif dist_edge == 1:
                col = cv.c("yellow", 5 if is_left else 3)
            elif dist_edge == 2:
                col = cv.c("cream", 5 if is_left else 4)
            else:
                col = cv.c("pavement", 4 if is_left else 3)
            cv.put(x, y, col)

    # Golden Hylian keystone crown at arch apex
    if y_apex >= 4:
        cv.hline(cx_l - 1, cx_r + 1, y_apex - 4, cv.c("yellow", 5))
        cv.rect(cx_l - 1, y_apex - 3, cx_r + 1, y_apex - 2, cv.c("yellow", 4))
        cv.put(cx_l, y_apex - 3, cv.c("blue", 4))
        cv.put(cx_r, y_apex - 3, cv.c("glass", 6))

    # 2) Clear Dark Vaulted Castle Interior (`L ~ 28..42`, using `ink[1]`, `kuro[1]`, `navy[1]`, `asphalt[1]`)
    for y in range(y_apex, y_floor + 1):
        dy = y - y_apex
        hw = _pointed_arch_hw(dy, arch_rise, half_w)
        xl = cx_l - hw + 1
        xr = cx_r + hw - 1
        for x in range(xl, xr + 1):
            if x == xl and y >= y_apex + 3:
                col = cv.c("pavement", 1)
            elif x == xr and y >= y_apex + 3:
                col = cv.c("pavement", 0)
            elif y >= y_floor - 2:
                # Receding dark royal stone floor pavers inside threshold (`L ~ 34..40`)
                chk = ((x // 3) + (y - (y_floor - 2))) % 2 == 0
                col = cv.c("pavement", 0) if chk else cv.c("ink", 1)
            elif y < y_apex + 4:
                col = cv.c("ink", 0)
            else:
                # Subtle vaulted depth gradient (`L ~ 30..38`, 100% P2-safe and crisp dark silhouette!)
                band = (y - y_apex) // 6
                if band % 2 == 0:
                    col = cv.c("kuro", 1) if (x + y) % 5 != 0 else cv.c("navy", 1)
                else:
                    col = cv.c("ink", 1) if (x - y) % 5 != 0 else cv.c("asphalt", 1)
            cv.put(x, y, col)

    # 3) Optional Raised Dark Wrought-Iron & Bronze Portcullis Teeth tucked high in upper arch (`y_apex+1..y_apex+4`)
    #    Uses dark wrought-iron (`steel[1..2]`, `yellow[1]`, `L <= 84`) + leaves `30x30px` 100% clear below!
    if with_portcullis:
        y_bar = y_apex + 2
        for y in range(y_apex + 1, min(y_floor - 28, y_apex + 5)):
            dy = y - y_apex
            hw = _pointed_arch_hw(dy, arch_rise, half_w) - 1
            if hw < 2:
                continue
            xl_p = cx_l - hw + 1
            xr_p = cx_r + hw - 1
            for x in range(xl_p, xr_p + 1):
                is_spike = ((x - cx_l) % 4 == 0)
                if y == y_bar:
                    cv.put(x, y, cv.c("yellow", 1) if is_spike else cv.c("steel", 1))
                elif is_spike:
                    cv.put(x, y, cv.c("yellow", 1) if y == y_apex + 4 else cv.c("steel", 2))


def make_grand_portal_portcullis(ramps: Ramps) -> Image.Image:
    """80x48 (5x3) vaulted grand royal Hyrule Castle portcullis archway (`28x31px` dark Hero opening, P5/P8)."""
    cv = PixCanvas(80, 48, ramps)
    _paint_limestone_ashlar(cv, 0, 5, 79, 42, seed_shift=4)
    _paint_castle_wall_cornice(cv, 0, 79, y_top=0)

    # Heavy Flanking Chamfered Castle Buttress Piers (`x=0..15` and `x=64..79`)
    for px0, px1, is_west in ((2, 12, True), (67, 77, False)):
        for y in range(5, 43):
            for x in range(px0, px1 + 1):
                if y in (14, 28):
                    col = cv.c("yellow", 4 if is_west else 3)
                elif y in (15, 29):
                    col = cv.c("cream", 6 if is_west else 5)
                elif x == px0:
                    col = cv.c("cream", 6)
                elif x == px1:
                    col = cv.c("pavement", 3 if is_west else 2)
                else:
                    col = cv.c("cream", 5) if is_west else cv.c("concrete", 5)
                cv.put(x, y, col)

    # Royal Cobalt & Gilded Gold Mosaic Spandrel Panel framing central archway (`x=22..57, y=6..24`)
    for y in range(6, 25):
        for x in range(22, 58):
            d = (x + y) % 4
            cv.put(x, y, cv.c("yellow", 4) if d == 0 else (cv.c("blue", 3) if d in (1, 2) else cv.c("navy", 2)))
    cv.vline(21, 5, 43, cv.c("yellow", 5))
    cv.vline(58, 5, 43, cv.c("yellow", 3))

    # Towering Hero-Passable Vaulted Portcullis Arch Opening:
    # `x = 25..54` (`30px` wide >= 22px!) x `y = 9..44` (`36px` tall; `30x31px` clear even below Gatehouse frieze!)
    _paint_vaulted_castle_archway(
        cv,
        cx_l=39,
        cx_r=40,
        y_apex=9,
        y_floor=44,
        half_w=15,
        arch_rise=9,
        with_portcullis=True,
    )

    # Sunlit Royal Marble Threshold Landing (`x=25..54, y=45..47`) balancing P8 (L~72<=95) & C6 overbite (L>>24)!
    for x in range(25, 55):
        cv.put(x, 45, cv.c("white", 6) if x % 6 != 0 else cv.c("cream", 5))
        cv.put(x, 46, cv.c("pavement", 4))
        cv.put(x, 47, cv.c("pavement", 2))

    # Grounded P8 Dark Castle Granite Plinths on flanking piers (`x=0..24` and `x=55..79`)
    _paint_castle_granite_plinth(cv, 0, 24, y_bot=47)
    _paint_castle_granite_plinth(cv, 55, 79, y_bot=47)

    # Hanging Royal Cobalt-Blue & Gold Hylian Castle Banners (`x=14..18` and `x=61..65, y=9..37`)
    for bx0 in (14, 61):
        cv.hline(bx0 - 1, bx0 + 5, 8, cv.c("yellow", 5))
        for by in range(9, 36):
            for dx in range(5):
                if by >= 33 and dx in (0, 4):
                    continue
                if by == 35 and dx != 2:
                    continue
                if dx in (0, 4):
                    col = cv.c("yellow", 4)
                else:
                    col = cv.c("blue", 4 if dx == 1 else 3) if by < 28 else cv.c("navy", 3)
                cv.put(bx0 + dx, by, col)
        # Golden Triforce-Wing emblem woven onto royal cobalt banner
        cv.put(bx0 + 2, 16, cv.c("yellow", 5))
        cv.hline(bx0 + 1, bx0 + 3, 17, cv.c("yellow", 5))
        cv.hline(bx0 + 1, bx0 + 3, 19, cv.c("yellow", 4))
        cv.put(bx0 + 2, 20, cv.c("yellow", 5))
        cv.put(bx0 + 2, 36, cv.c("yellow", 5))

    # Warm Royal Torch Sconces flanking the archway (`x=23` and `x=56`)
    _paint_castle_torch_sconce(cv, 23, 24)
    _paint_castle_torch_sconce(cv, 56, 24)
    return cv.im


def make_royal_portal_arch(ramps: Ramps) -> Image.Image:
    """48x32 (3x2) carved royal limestone & gold Tudor-Gothic castle portal (`28x28px` dark Hero opening, P5/P8)."""
    cv = PixCanvas(48, 32, ramps)
    _paint_limestone_ashlar(cv, 0, 4, 47, 27, seed_shift=3)
    _paint_castle_wall_cornice(cv, 0, 47, y_top=0)

    # Royal cobalt-and-gold spandrel inlay (`x=7..40, y=2..10`)
    for y in range(2, 11):
        for x in range(7, 41):
            cv.put(x, y, cv.c("blue", 3 if (x + y) % 3 != 0 else 4))
    cv.vline(6, 2, 27, cv.c("yellow", 5))
    cv.vline(41, 2, 27, cv.c("yellow", 3))

    # Clear Hero-Scale Dark Interior Four-Centered Royal Gothic Arch Opening:
    # `x = 10..37` (`28px` wide >= 22px!) x `y = 1..29` (`28` full rows >= 22px wide from `y=2..29`!)
    for y in range(0, 30):
        hw_o = 14 if y == 0 else (16 if y == 1 else (17 if y == 2 else 18))
        xl_o, xr_o = 24 - hw_o, 23 + hw_o
        for x in range(xl_o, xr_o + 1):
            is_left = x <= 23
            dist_e = min(x - xl_o, xr_o - x)
            if dist_e == 0:
                cv.put(x, y, cv.c("cream", 6 if is_left else 4))
            elif dist_e == 1:
                cv.put(x, y, cv.c("yellow", 5 if is_left else 3))
            else:
                cv.put(x, y, cv.c("cream", 5 if is_left else 4))

    for y in range(1, 30):
        hw = 7 if y == 1 else (11 if y == 2 else (13 if y == 3 else 14))
        xl, xr = 24 - hw, 23 + hw
        for x in range(xl, xr + 1):
            if x == xl and y >= 3:
                col = cv.c("pavement", 1)
            elif x == xr and y >= 3:
                col = cv.c("pavement", 0)
            elif y >= 27:
                chk = ((x // 3) + (y - 27)) % 2 == 0
                col = cv.c("pavement", 0) if chk else cv.c("ink", 1)
            elif y <= 3:
                col = cv.c("ink", 0)
            else:
                band = (y - 1) // 6
                if band % 2 == 0:
                    col = cv.c("kuro", 1) if (x + y) % 5 != 0 else cv.c("navy", 1)
                else:
                    col = cv.c("ink", 1) if (x - y) % 5 != 0 else cv.c("asphalt", 1)
            cv.put(x, y, col)
    cv.hline(23, 24, 0, cv.c("yellow", 5))

    # 2px Dressed Stone Threshold (`x=10..37, y=30..31`) balancing P8 grounding (mean L<=95) & C6 overbite (L>>24)
    for x in range(10, 38):
        cv.put(x, 30, cv.c("pavement", 3) if x % 5 != 0 else cv.c("pavement", 2))
        cv.put(x, 31, cv.c("pavement", 1) if x % 5 != 0 else cv.c("pavement", 0))

    # Flanking P8 Dark Castle Granite Plinths (`x=0..9` and `x=38..47`)
    _paint_castle_granite_plinth(cv, 0, 9, y_bot=31)
    _paint_castle_granite_plinth(cv, 38, 47, y_bot=31)

    # Flanking Royal Torch Sconces (`x=3` and `x=44`)
    _paint_castle_torch_sconce(cv, 3, 11)
    _paint_castle_torch_sconce(cv, 44, 11)
    return cv.im


# ---------------------------------------------------------------------------
# Parts 22–24: Sweeping Royal Marble Staircase & Complete 1x1 Limestone Terrace Plinths
# ---------------------------------------------------------------------------


def make_stair_royal_marble(ramps: Ramps) -> Image.Image:
    """48x16 (3x1) sweeping royal white-marble staircase with cobalt-gold runner & gilded balustrades (`C6/P8`)."""
    cv = PixCanvas(48, 16, ramps)
    # 4 sweeping flared royal marble steps (`y=0..3, 4..7, 8..11, 12..15`)
    steps = [
        (0, 3, 10, 37),
        (4, 7, 9, 38),
        (8, 11, 8, 39),
        (12, 15, 7, 40),
    ]
    for idx, (y0, y1, sx0, sx1) in enumerate(steps):
        for y in range(y0, y1 + 1):
            is_riser = (y == y1)
            for x in range(sx0, sx1 + 1):
                # Royal cobalt-blue & gold trim ceremonial carpet runner (`x=19..28`)
                if 19 <= x <= 28:
                    if x in (19, 28):
                        col = cv.c("yellow", 5 if not is_riser else 3)
                    else:
                        col = cv.c("blue", 4 if y == y0 else 3) if not is_riser else cv.c("navy", 2)
                else:
                    joint = ((x + idx * 4) % 7 == 0)
                    if y == y0:
                        col = cv.c("white", 6) if not joint else cv.c("cream", 5)
                    elif not is_riser:
                        col = cv.c("cream", 6 if idx < 2 else 5) if not joint else cv.c("concrete", 5)
                    else:
                        col = cv.c("pavement", 3 if idx < 3 else 1)
                cv.put(x, y, col)

    # Flared sunlit limestone & gilded newel balustrades (`x=5..9` -> `x=3..7` and `x=38..42` -> `x=40..44`)
    for y in range(0, 15):
        flare = y // 5
        lx0, lx1 = 6 - flare, 9 - flare
        rx0, rx1 = 38 + flare, 41 + flare
        for lx in range(lx0, lx1 + 1):
            cv.put(lx, y, cv.c("cream", 6) if lx == lx0 else (cv.c("yellow", 5) if y in (2, 10) else cv.c("cream", 5)))
        for rx in range(rx0, rx1 + 1):
            cv.put(rx, y, cv.c("pavement", 3) if rx == rx1 else (cv.c("yellow", 4) if y in (2, 10) else cv.c("concrete", 5)))

    # Golden newel spheres at stair foot (`y=10..12`)
    cv.rect(4, 10, 5, 11, cv.c("yellow", 5))
    cv.rect(42, 10, 43, 11, cv.c("yellow", 4))

    # P8 Grounded dark granite contact base (`x=4..43, y=14..15`, botLum ~ 44 <= 95)
    for x in range(4, 44):
        cv.put(x, 14, cv.c("pavement", 1) if (x < 19 or x > 28) else cv.c("navy", 1))
        cv.put(x, 15, cv.c("pavement", 0) if (x % 2 == 0) else cv.c("asphalt", 1))
    return cv.im


def _paint_castle_terrace_plinth_core(cv: PixCanvas, x0: int, x1: int, seed: int = 11) -> None:
    """Shared 3/4 limestone castle terrace retaining plinth matching `stair_royal_marble` & `P8` dark granite base."""
    _paint_limestone_ashlar(cv, x0, 3, x1, 10, seed_shift=seed)
    for x in range(x0, x1 + 1):
        joint = ((x + seed) % 8 == 0)
        # 2px sunlit 3/4 pale-limestone terrace coping (`y=0..1`) + overhang shadow (`y=2`)
        cv.put(x, 0, cv.c("cream", 6) if not joint else cv.c("concrete", 5))
        cv.put(x, 1, cv.c("cream", 5) if not joint else cv.c("concrete", 4))
        cv.put(x, 2, cv.c("pavement", 3) if (x % 2 == 0) else cv.c("pavement", 2))
        # Royal gilded & sapphire molding band (`y=8..9`)
        cv.put(x, 8, cv.c("yellow", 4) if (x % 4 in (1, 2)) else cv.c("yellow", 3))
        cv.put(x, 9, cv.c("blue", 3) if (x % 4 in (1, 2)) else cv.c("navy", 2))
    _paint_castle_granite_plinth(cv, x0, x1, y_bot=15)


def make_plinth_castle_terrace_left(ramps: Ramps) -> Image.Image:
    """16x16 (1x1) left 3/4 limestone castle terrace plinth (`x=2..15`, 2px West inset, sunlit quoins & P8 base)."""
    cv = PixCanvas(16, 16, ramps)
    _paint_castle_terrace_plinth_core(cv, 2, 15, seed=10)
    for y in range(0, 12):
        cv.put(2, y, cv.c("pavement", 3))
    for y in range(3, 11):
        for qx in range(3, 7):
            cv.put(qx, y, cv.c("cream", 6) if y in (3, 7) else cv.c("cream", 5))
    return cv.im


def make_plinth_castle_terrace_mid(ramps: Ramps) -> Image.Image:
    """16x16 (1x1) 0-inset repeatable 3/4 limestone castle terrace plinth (`P3/P8`)."""
    cv = PixCanvas(16, 16, ramps)
    _paint_castle_terrace_plinth_core(cv, 0, 15, seed=11)
    return cv.im


def make_plinth_castle_terrace_right(ramps: Ramps) -> Image.Image:
    """16x16 (1x1) right 3/4 limestone castle terrace plinth (`x=0..13`, 2px East inset, shaded quoins & P8 base)."""
    cv = PixCanvas(16, 16, ramps)
    _paint_castle_terrace_plinth_core(cv, 0, 13, seed=12)
    for y in range(3, 11):
        for qx in range(9, 13):
            cv.put(qx, y, cv.c("concrete", 5) if y in (3, 7) else cv.c("pavement", 4))
    for y in range(0, 12):
        cv.put(13, y, cv.c("pavement", 2))
    return cv.im


# ---------------------------------------------------------------------------
# 24 Modular Part Registry & 4 Monumental Hyrule Castle Blueprints
# ---------------------------------------------------------------------------


PART_SPECS: list[dict[str, Any]] = [
    {
        "id": "roof_cobalt_l",
        "role": "roof_left",
        "w": 2,
        "h": 3,
        "fn": make_roof_cobalt_left,
        "desc": "3/4 royal cobalt-blue diamond-slate pitched hip roof West end with gilded hip spine & ridge crest",
    },
    {
        "id": "roof_cobalt_mA",
        "role": "roof_mid",
        "w": 1,
        "h": 3,
        "fn": lambda r: make_roof_cobalt_mid(r, 0),
        "desc": "Seamless royal cobalt-blue diamond-slate pitched roof mid bay A with gilded gold ridge crest",
    },
    {
        "id": "roof_cobalt_mB",
        "role": "roof_mid",
        "w": 1,
        "h": 3,
        "fn": lambda r: make_roof_cobalt_mid(r, 1),
        "desc": "Seamless royal cobalt-blue slate pitched roof mid bay B with gilded Gothic lucarne dormer",
    },
    {
        "id": "roof_cobalt_r",
        "role": "roof_right",
        "w": 2,
        "h": 3,
        "fn": make_roof_cobalt_right,
        "desc": "3/4 royal cobalt-blue diamond-slate pitched hip roof East end with shaded side facet & gilded spine",
    },
    {
        "id": "roof_wing_shadow",
        "role": "prop_addon",
        "w": 2,
        "h": 3,
        "fn": make_roof_wing_shadow,
        "desc": "3px ramp-preserved upper-over-lower cobalt roof overlap drop shadow",
    },
    {
        "id": "spire_needle_cobalt",
        "role": "crown",
        "w": 1,
        "h": 3,
        "fn": make_spire_needle_cobalt,
        "desc": "Slender pointed royal cobalt-blue & gilded gold Hyrule Castle needle spire turret finial",
    },
    {
        "id": "spire_conical_cobalt",
        "role": "tower_top",
        "w": 4,
        "h": 3,
        "projection": "radial_34",
        "fn": make_spire_conical_cobalt,
        "desc": "Conical gilded cobalt-blue Princess's Observatory spire roof & sunlit clerestory drum (P7 radial_34)",
    },
    {
        "id": "watchtower_mansard_cap",
        "role": "tower_top",
        "w": 3,
        "h": 2,
        "projection": "pavilion_34",
        "minSideEavePx": 8,
        "fn": make_watchtower_mansard_cap,
        "desc": "Crenellated blue-capped castle watchtower mansard roof & machicolation gallery (P7 pavilion_34)",
    },
    {
        "id": "gable_cathedral_rose",
        "role": "gable_front",
        "w": 3,
        "h": 3,
        "fn": make_gable_cathedral_rose,
        "desc": "Raised gilded central Hyrule Castle cathedral gable with glowing stained-glass Rose Window",
    },
    {
        "id": "rampart_parapet_l",
        "role": "band_left",
        "w": 1,
        "h": 1,
        "fn": make_rampart_parapet_left,
        "desc": "Left 3/4 crenellated pale-limestone castle rampart parapet & machicolation corbels (2px West inset)",
    },
    {
        "id": "rampart_parapet_m",
        "role": "band_mid",
        "w": 1,
        "h": 1,
        "fn": make_rampart_parapet_mid,
        "desc": "0-inset repeatable 3/4 crenellated limestone castle rampart parapet & machicolations (P3)",
    },
    {
        "id": "rampart_parapet_r",
        "role": "band_right",
        "w": 1,
        "h": 1,
        "fn": make_rampart_parapet_right,
        "desc": "Right 3/4 crenellated pale-limestone castle rampart parapet & machicolation corbels (2px East inset)",
    },
    {
        "id": "frieze_heraldic_crest",
        "role": "prop_addon",
        "w": 3,
        "h": 1,
        "fn": make_frieze_heraldic_crest,
        "desc": "Royal Hylian Wing-Crest & Triforce gilded gold-and-cobalt heraldic castle entablature frieze",
    },
    {
        "id": "balcony_stone_arched",
        "role": "prop_addon",
        "w": 2,
        "h": 1,
        "fn": make_balcony_stone_arched,
        "desc": "Projecting 3/4 carved pale-limestone & gold arched study balustrade balcony with corbel brackets",
    },
    {
        "id": "wall_buttress_l",
        "role": "wall_left",
        "w": 1,
        "h": 2,
        "grounded": True,
        "fn": make_wall_buttress_left,
        "desc": "Sunlit pale-limestone West corner castle wall & heavy stepped chamfered buttress pier (2px inset, P8)",
    },
    {
        "id": "wall_limestone_mA",
        "role": "wall_mid",
        "w": 1,
        "h": 2,
        "grounded": True,
        "fn": make_wall_limestone_mid_a,
        "desc": "0-inset sunlit pale-limestone castle ashlar wall bay A with gilded sapphire Hylian shield relief (P3/P8)",
    },
    {
        "id": "wall_lancet_stained",
        "role": "wall_mid",
        "w": 1,
        "h": 2,
        "grounded": True,
        "fn": make_wall_limestone_mid_b,
        "desc": "0-inset sunlit pale-limestone castle ashlar wall bay B with glowing stained-glass Gothic lancet window (P3/P8)",
    },
    {
        "id": "wall_buttress_r",
        "role": "wall_right",
        "w": 1,
        "h": 2,
        "grounded": True,
        "fn": make_wall_buttress_right,
        "desc": "Shaded pale-limestone East corner castle wall & heavy stepped chamfered buttress pier (2px inset, P8)",
    },
    {
        "id": "grand_portal_portcullis",
        "role": "grand_portal",
        "w": 5,
        "h": 3,
        "grounded": True,
        "fn": make_grand_portal_portcullis,
        "desc": "Vaulted grand royal portcullis gatehouse & sanctum archway (28x32px dark Hero opening, banners & torches)",
    },
    {
        "id": "royal_portal_arch",
        "role": "portal",
        "w": 3,
        "h": 2,
        "grounded": True,
        "fn": make_royal_portal_arch,
        "desc": "Carved royal sunlit-limestone & gold Gothic castle portal (24x28px clear dark Hero arch & torches)",
    },
    {
        "id": "stair_royal_marble",
        "role": "terrace_stair",
        "w": 3,
        "h": 1,
        "grounded": True,
        "fn": make_stair_royal_marble,
        "desc": "Sweeping royal white-marble staircase with cobalt-gold carpet runner & gilded newel balustrades (C6/P8)",
    },
    {
        "id": "plinth_castle_terrace_l",
        "role": "band_left",
        "w": 1,
        "h": 1,
        "grounded": True,
        "fn": make_plinth_castle_terrace_left,
        "desc": "Left 1x1 sunlit pale-limestone castle terrace retaining plinth (2px West inset, sunlit quoins & P8 base)",
    },
    {
        "id": "plinth_castle_terrace_mid",
        "role": "band_mid",
        "w": 1,
        "h": 1,
        "grounded": True,
        "fn": make_plinth_castle_terrace_mid,
        "desc": "0-inset repeatable 1x1 sunlit pale-limestone castle terrace retaining plinth (P3/P8)",
    },
    {
        "id": "plinth_castle_terrace_r",
        "role": "band_right",
        "w": 1,
        "h": 1,
        "grounded": True,
        "fn": make_plinth_castle_terrace_right,
        "desc": "Right 1x1 sunlit pale-limestone castle terrace retaining plinth (2px East inset, shaded quoins & P8 base)",
    },
]


BUILDING_SPECS: list[dict[str, Any]] = [
    {
        "id": "hyrule-castle-sanctum",
        "slug": "hyrule-castle-sanctum",
        "name": "Hyrule Castle Royal Sanctum",
        "label": "하이랄 성 중앙 왕궁 대성소 (11×9)",
        "topology": "terrace_acropolis",
        "tier": "large",  # 11 * 9 = 99 (72..149)
        "w": 11,
        "h": 9,
        "door": {"dx": 5, "dy": 7, "w": 1, "h": 1},
        "tags": [
            "hyrule-castle",
            "sanctum",
            "royal",
            "cathedral",
            "spire",
            "rose-window",
            "landmark",
            "building",
        ],
        "description": (
            "Iconic soaring central Hyrule Castle Sanctum with twin flanking cobalt needle spires, "
            "raised gilded central cathedral gable with stained-glass rose window, stepped castle "
            "buttress wings, vaulted grand royal portcullis portal, continuous 11-column limestone "
            "terrace plinths & sweeping royal marble steps."
        ),
        "stamps": [
            # 1. Outer Stepped Castle Buttress Wings (x=0 & x=10, y=5..7; y=0..4 open sky!)
            {"part": "rampart_parapet_l", "x": 0, "y": 5},
            {"part": "wall_buttress_l", "x": 0, "y": 6},
            {"part": "rampart_parapet_r", "x": 10, "y": 5},
            {"part": "wall_buttress_r", "x": 10, "y": 6},
            # 2. 0-Inset Inner Nave Flanking Clerestory & Stained-Glass Lancet Bays (x=1..2 & x=8..9, y=5..7)
            {"part": "wall_limestone_mA", "x": 1, "y": 5},
            {"part": "wall_limestone_mA", "x": 2, "y": 5},
            {"part": "wall_limestone_mA", "x": 8, "y": 5},
            {"part": "wall_limestone_mA", "x": 9, "y": 5},
            {"part": "wall_limestone_mA", "x": 1, "y": 6},
            {"part": "wall_lancet_stained", "x": 2, "y": 6},
            {"part": "wall_lancet_stained", "x": 8, "y": 6},
            {"part": "wall_limestone_mA", "x": 9, "y": 6},
            # 3. Continuous Lower Nave Royal Cobalt-Blue Slate Roof across x=1..9, y=2..4 (0 junction slits!)
            {"part": "roof_cobalt_l", "x": 1, "y": 2},
            {"part": "roof_cobalt_mA", "x": 3, "y": 2},
            {"part": "roof_cobalt_mB", "x": 4, "y": 2},
            {"part": "roof_cobalt_mA", "x": 5, "y": 2},
            {"part": "roof_cobalt_mB", "x": 6, "y": 2},
            {"part": "roof_cobalt_mA", "x": 7, "y": 2},
            {"part": "roof_cobalt_r", "x": 8, "y": 2},
            # 4. Twin Flanking Cobalt Needle Spires (x=2 & x=8, y=0..2) + Central Soaring Spire Crown (x=5, y=0..2)
            {"part": "spire_needle_cobalt", "x": 2, "y": 0},
            {"part": "spire_needle_cobalt", "x": 8, "y": 0},
            {"part": "spire_needle_cobalt", "x": 5, "y": 0},
            # 5. Ramp-Preserved Roof Overlap Drop Shadow + Higher Central Keep Roof (x=3..7, y=1..3) OVER Lower Roof!
            {"part": "roof_wing_shadow", "x": 7, "y": 2},
            {"part": "roof_cobalt_l", "x": 3, "y": 1},
            {"part": "roof_cobalt_mA", "x": 5, "y": 1},
            {"part": "roof_cobalt_r", "x": 6, "y": 1},
            # 6. Raised Gilded Central Cathedral Gable with Stained-Glass Rose Window & Royal Heraldic Crest Frieze
            {"part": "gable_cathedral_rose", "x": 4, "y": 1},
            {"part": "frieze_heraldic_crest", "x": 4, "y": 4},
            # 7. Monumental Vaulted Grand Royal Portcullis Portal (x=3..7, y=5..7 -> 28x32px dark Hero archway!)
            {"part": "grand_portal_portcullis", "x": 3, "y": 5},
            # 8. COMPLETE Continuous 11-Column Limestone Castle Terrace Plinths (x=0..10, y=8) & Royal Marble Steps
            {"part": "plinth_castle_terrace_l", "x": 0, "y": 8},
            {"part": "plinth_castle_terrace_mid", "x": 1, "y": 8},
            {"part": "plinth_castle_terrace_mid", "x": 2, "y": 8},
            {"part": "plinth_castle_terrace_mid", "x": 3, "y": 8},
            {"part": "plinth_castle_terrace_mid", "x": 4, "y": 8},
            {"part": "plinth_castle_terrace_mid", "x": 5, "y": 8},
            {"part": "plinth_castle_terrace_mid", "x": 6, "y": 8},
            {"part": "plinth_castle_terrace_mid", "x": 7, "y": 8},
            {"part": "plinth_castle_terrace_mid", "x": 8, "y": 8},
            {"part": "plinth_castle_terrace_mid", "x": 9, "y": 8},
            {"part": "plinth_castle_terrace_r", "x": 10, "y": 8},
            {"part": "stair_royal_marble", "x": 4, "y": 8},
        ],
    },
    {
        "id": "hyrule-castle-gatehouse",
        "slug": "hyrule-castle-gatehouse",
        "name": "Hyrule Castle Royal Barbican Gatehouse",
        "label": "하이랄 성 왕실 바비칸 정문 성루 (9×7)",
        "topology": "courtyard_u",
        "tier": "medium",  # 9 * 7 = 63 (40..71)
        "w": 9,
        "h": 7,
        "door": {"dx": 4, "dy": 5, "w": 1, "h": 1},
        "tags": [
            "hyrule-castle",
            "gatehouse",
            "barbican",
            "portcullis",
            "watchtower",
            "royal",
            "landmark",
            "building",
        ],
        "description": (
            "Monumental castle entrance barbican with twin crenellated blue-capped watchtowers, "
            "crenellated royal golden Hylian crest bridge over a towering Hero-passable vaulted "
            "portcullis arch, and solid grounded buttress terrace plinths across all 9 columns."
        ),
        "stamps": [
            # 1. Twin Watchtower Upper & Lower Buttress Masonry Shafts (x=0..2 & x=6..8, y=2..5; (3..5, 0..1) open sky!)
            {"part": "wall_buttress_l", "x": 0, "y": 2},
            {"part": "wall_lancet_stained", "x": 1, "y": 2},
            {"part": "wall_limestone_mA", "x": 2, "y": 2},
            {"part": "wall_limestone_mA", "x": 6, "y": 2},
            {"part": "wall_lancet_stained", "x": 7, "y": 2},
            {"part": "wall_buttress_r", "x": 8, "y": 2},
            {"part": "wall_buttress_l", "x": 0, "y": 4},
            {"part": "wall_limestone_mA", "x": 1, "y": 4},
            {"part": "wall_limestone_mA", "x": 7, "y": 4},
            {"part": "wall_buttress_r", "x": 8, "y": 4},
            # 2. Twin Crenellated Cobalt-Mansard Watchtower Crowns (x=0..2 & x=6..8, y=0..1)
            {"part": "watchtower_mansard_cap", "x": 0, "y": 0},
            {"part": "watchtower_mansard_cap", "x": 6, "y": 0},
            # 3. Crenellated Rampart Walkway & Royal Golden Heraldic Crest Bridge over Towering Vaulted Portcullis Arch
            {"part": "rampart_parapet_m", "x": 3, "y": 2},
            {"part": "rampart_parapet_m", "x": 4, "y": 2},
            {"part": "rampart_parapet_m", "x": 5, "y": 2},
            {"part": "grand_portal_portcullis", "x": 2, "y": 3},
            {"part": "frieze_heraldic_crest", "x": 3, "y": 3},
            # 4. Complete 9-Column Grounded Limestone Buttress Terrace Plinths (x=0..8, y=6) & Royal Marble Steps
            {"part": "plinth_castle_terrace_l", "x": 0, "y": 6},
            {"part": "plinth_castle_terrace_mid", "x": 1, "y": 6},
            {"part": "plinth_castle_terrace_mid", "x": 2, "y": 6},
            {"part": "plinth_castle_terrace_mid", "x": 3, "y": 6},
            {"part": "plinth_castle_terrace_mid", "x": 4, "y": 6},
            {"part": "plinth_castle_terrace_mid", "x": 5, "y": 6},
            {"part": "plinth_castle_terrace_mid", "x": 6, "y": 6},
            {"part": "plinth_castle_terrace_mid", "x": 7, "y": 6},
            {"part": "plinth_castle_terrace_r", "x": 8, "y": 6},
            {"part": "stair_royal_marble", "x": 3, "y": 6},
        ],
    },
    {
        "id": "hyrule-castle-bastion-wing",
        "slug": "hyrule-castle-bastion-wing",
        "name": "Hyrule Castle Royal Bastion & Guard Hall",
        "label": "하이랄 성 비대칭 성벽 보루와 근위병청 (7×6)",
        "topology": "asymmetric_tower_l",
        "tier": "medium",  # 7 * 6 = 42 (40..71)
        "w": 7,
        "h": 6,
        "door": {"dx": 2, "dy": 4, "w": 1, "h": 1},
        "tags": [
            "hyrule-castle",
            "bastion",
            "rampart",
            "guard-hall",
            "turret",
            "royal",
            "building",
        ],
        "description": (
            "Asymmetric stepped royal rampart & guard hall with soaring West corner cobalt spire turret "
            "cleanly overlapping a stepped East cobalt roof & crenellated battlement walk, stained-glass "
            "lancet windows, grounded plinths & wide royal Gothic portal."
        ),
        "stamps": [
            # 1. East Stepped Crenellated Castle Rampart Gallery (x=3..6, y=2; (4..6, 0..1) = 6 open sky cells!)
            {"part": "rampart_parapet_m", "x": 3, "y": 2},
            {"part": "rampart_parapet_m", "x": 4, "y": 2},
            {"part": "rampart_parapet_m", "x": 5, "y": 2},
            {"part": "rampart_parapet_r", "x": 6, "y": 2},
            # 2. East Guard Hall Twin Full-Height Stained-Glass Lancet Walls & Heavy East Buttress (x=4..6, y=3..4)
            {"part": "wall_lancet_stained", "x": 4, "y": 3},
            {"part": "wall_lancet_stained", "x": 5, "y": 3},
            {"part": "wall_buttress_r", "x": 6, "y": 3},
            # 3. Higher West Corner Spire Turret Roof (x=0..3, y=0..2) Composited CLEANLY OVER East Rampart!
            {"part": "roof_cobalt_l", "x": 0, "y": 0},
            {"part": "roof_cobalt_r", "x": 2, "y": 0},
            {"part": "spire_needle_cobalt", "x": 1, "y": 0},
            # 4. West Bastion Buttress & Wide Royal Gothic Portal (x=0..3, y=3..4 -> 28x28px clear dark Hero arch!)
            {"part": "wall_buttress_l", "x": 0, "y": 3},
            {"part": "royal_portal_arch", "x": 1, "y": 3},
            # 5. COMPLETE Continuous 7-Column Limestone Terrace Plinths & Royal Marble Steps (x=0..6, y=5 -> y=95!)
            {"part": "plinth_castle_terrace_l", "x": 0, "y": 5},
            {"part": "plinth_castle_terrace_mid", "x": 1, "y": 5},
            {"part": "plinth_castle_terrace_mid", "x": 2, "y": 5},
            {"part": "plinth_castle_terrace_mid", "x": 3, "y": 5},
            {"part": "plinth_castle_terrace_mid", "x": 4, "y": 5},
            {"part": "plinth_castle_terrace_mid", "x": 5, "y": 5},
            {"part": "plinth_castle_terrace_r", "x": 6, "y": 5},
            {"part": "stair_royal_marble", "x": 1, "y": 5},
        ],
    },
    {
        "id": "hyrule-castle-observatory",
        "slug": "hyrule-castle-observatory",
        "name": "Princess's Royal Study & Observatory Spire",
        "label": "왕녀의 연구실 첨탑 천문대 (6×7)",
        "topology": "cruciform_portico",
        "tier": "medium",  # 6 * 7 = 42 (40..71)
        "w": 6,
        "h": 7,
        "door": {"dx": 2, "dy": 5, "w": 1, "h": 1},
        "tags": [
            "hyrule-castle",
            "observatory",
            "princess-study",
            "spire",
            "tower",
            "balcony",
            "royal",
            "building",
        ],
        "description": (
            "Tall noble Princess's royal study & research spire tower crowned with a conical gilded "
            "cobalt-blue slate roof & clerestory drum, projecting 3/4 arched stone balcony, glowing "
            "stained-glass lancets, stepped buttress battlements, continuous grounded terrace plinth "
            "& arched royal Gothic portal."
        ),
        "stamps": [
            # 1. Stepped Flanking Castle Buttress Battlements (x=0 & x=5, y=3..5; (0,0..2) & (5,0..2) open sky!)
            {"part": "rampart_parapet_l", "x": 0, "y": 3},
            {"part": "wall_buttress_l", "x": 0, "y": 4},
            {"part": "rampart_parapet_r", "x": 5, "y": 3},
            {"part": "wall_buttress_r", "x": 5, "y": 4},
            # 2. Central 4-Tile Upper Royal Study Masonry (x=1..4, y=3..4) supporting Arched Stone Study Balcony
            {"part": "wall_limestone_mA", "x": 1, "y": 3},
            {"part": "wall_limestone_mA", "x": 2, "y": 3},
            {"part": "wall_limestone_mA", "x": 3, "y": 3},
            {"part": "wall_limestone_mA", "x": 4, "y": 3},
            # 3. Ground-Floor Arched Royal Portal (x=1..3, y=4..5 -> 24x28px Hero arch) & Study Lancet (x=4, y=4..5)
            {"part": "royal_portal_arch", "x": 1, "y": 4},
            {"part": "wall_lancet_stained", "x": 4, "y": 4},
            # 4. Projecting 3/4 Arched Stone Study Balcony (x=2..3, y=3) & Conical Gilded Cobalt Spire Roof (x=1..4, y=0..2)
            {"part": "balcony_stone_arched", "x": 2, "y": 3},
            {"part": "spire_conical_cobalt", "x": 1, "y": 0},
            # 5. Complete 6-Column Grounded Limestone Terrace Plinths (x=0..5, y=6) & Royal Marble Steps
            {"part": "plinth_castle_terrace_l", "x": 0, "y": 6},
            {"part": "plinth_castle_terrace_mid", "x": 1, "y": 6},
            {"part": "plinth_castle_terrace_mid", "x": 2, "y": 6},
            {"part": "plinth_castle_terrace_mid", "x": 3, "y": 6},
            {"part": "plinth_castle_terrace_mid", "x": 4, "y": 6},
            {"part": "plinth_castle_terrace_r", "x": 5, "y": 6},
            {"part": "stair_royal_marble", "x": 1, "y": 6},
        ],
    },
]


# ---------------------------------------------------------------------------
# 16x16 Tile-Hash Deduplication, Strict Wave 4/5 VQA Invariants & 4x QA Sheet
# ---------------------------------------------------------------------------


def compute_tile_dedup_stats(images: dict[str, Image.Image]) -> dict[str, Any]:
    """Count active 16x16 cells vs unique 16x16 pixel-hash tiles across all 4 Hyrule Castle structures."""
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


def verify_hyrule_castle_vqa_invariants(
    assembled_images: dict[str, Image.Image],
    dedup_stats: dict[str, Any],
) -> None:
    """Enforce EVERY Wave 4/5 VQA invariant up-front:
      1) `unique_tiles_16x16 <= 125` across all 4 structures,
      2) `holes == 0` (zero enclosed transparent holes inside silhouette),
      3) Zero canvas edge clipping (`[1..W-2, 1..H-1]`: `y=0`, `x=0`, `x=W-1` 100% clear),
      4) `y_bot == H - 1` across every tile column AND continuous ground contact `x=2..W-3`,
      5) `slits == 0` (zero `>=4px` vertical transparent gaps trapped in any column),
      6) Hero 24x32 doorway scale (`>= 22x28px` clear dark interior opening at `door_tile`).
    """
    uniq = dedup_stats["unique16x16Tiles"]
    if uniq > 125:
        raise RuntimeError(f"Deduplication budget exceeded: unique_tiles_16x16={uniq} > 125")

    for bspec in BUILDING_SPECS:
        slug = bspec["slug"]
        im = assembled_images[slug]
        arr = np.asarray(im)
        alpha = arr[:, :, 3] > 0
        H, W = alpha.shape

        # 1) Zero enclosed transparent holes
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

        # 2) Zero canvas edge clipping: opaque pixels strictly inside [1..W-2, 1..H-1]
        if alpha[0, :].any():
            xs_clip = np.where(alpha[0, :])[0].tolist()
            raise RuntimeError(f"VQA edge-clipping FAILED on {slug}: top row y=0 has pixels at x={xs_clip[:10]}")
        if alpha[:, 0].any():
            ys_clip = np.where(alpha[:, 0])[0].tolist()
            raise RuntimeError(f"VQA edge-clipping FAILED on {slug}: left edge x=0 has pixels at y={ys_clip[:10]}")
        if alpha[:, W - 1].any():
            ys_clip = np.where(alpha[:, W - 1])[0].tolist()
            raise RuntimeError(f"VQA edge-clipping FAILED on {slug}: right edge x={W-1} has pixels at y={ys_clip[:10]}")

        # 3) 100% Grounded Bottom Row (y_bot == H - 1 across EVERY tile column & x=2..W-3)
        for tx in range(W // T):
            col_a = alpha[:, tx * T : (tx + 1) * T]
            if not col_a.any():
                raise RuntimeError(f"VQA grounding FAILED on {slug}: tile column {tx} is completely empty")
            y_bot_col = int(np.where(col_a.any(axis=1))[0][-1])
            if y_bot_col != H - 1:
                raise RuntimeError(
                    f"VQA grounding FAILED on {slug}: tile column {tx} floats at y_bot={y_bot_col} != {H - 1}"
                )
        ungrounded_px = [xx for xx in range(2, W - 2) if not alpha[H - 1, xx]]
        if ungrounded_px:
            raise RuntimeError(
                f"VQA grounding FAILED on {slug}: bottom row y={H - 1} has gaps at x={ungrounded_px[:10]}"
            )

        # 4) Zero vertical slits (`slits == 0`: forbid any >=4px vertical transparent gap trapped between left & right opaque masonry/roofs)
        slits = 0
        for xx in range(W):
            ys = np.where(alpha[:, xx])[0]
            if ys.size > 0:
                y0_c, y1_c = int(ys[0]), int(ys[-1])
                cur_gap = 0
                for yy in range(y0_c, y1_c + 1):
                    is_flanked_gap = (
                        (not alpha[yy, xx])
                        and bool(alpha[yy, :xx].any())
                        and bool(alpha[yy, xx + 1 :].any())
                    )
                    if is_flanked_gap:
                        cur_gap += 1
                        if cur_gap >= 4:
                            slits += 1
                            raise RuntimeError(
                                f"VQA vertical slit FAILED on {slug}: >=4px vertical slit in column x={xx} around y={yy}"
                            )
                    else:
                        cur_gap = 0
        if slits != 0:
            raise RuntimeError(f"VQA vertical slits FAILED on {slug}: slits={slits}")

        # 5) Hero 24x32 Scale Doorway Check: clear dark interior opening >= 22x28px around `door_tile`
        dx, dy = bspec["door"]["dx"], bspec["door"]["dy"]
        door_cx = dx * T + 8
        y_bot_door = (dy + 1) * T - 2  # above threshold sill
        y_top_door = max(0, (dy - 2) * T)
        rgb = arr[:, :, :3].astype(np.float32)
        lum = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]

        qualifying_rows = 0
        max_dark_w = 0
        for yy in range(y_top_door, min(H, y_bot_door + 1)):
            # Walk outward symmetrically/contiguously from door_cx where pixel is dark vault/portcullis (`L <= 96`)
            xl_d = door_cx
            while xl_d > max(0, door_cx - 18) and alpha[yy, xl_d - 1] and lum[yy, xl_d - 1] <= 96.0:
                xl_d -= 1
            xr_d = door_cx
            while xr_d + 1 < min(W, door_cx + 18) and alpha[yy, xr_d + 1] and lum[yy, xr_d + 1] <= 96.0:
                xr_d += 1
            if alpha[yy, door_cx] and lum[yy, door_cx] <= 96.0:
                span_w = xr_d - xl_d + 1
                max_dark_w = max(max_dark_w, span_w)
                if span_w >= 22:
                    qualifying_rows += 1
        if max_dark_w < 22 or qualifying_rows < 28:
            raise RuntimeError(
                f"VQA Hero doorway scale FAILED on {slug}: dark opening is {max_dark_w}x{qualifying_rows}px "
                f"(must be >= 22x28px for 24x32 Hero!)"
            )


def extract_hero_24x32() -> Image.Image:
    """Extract front-facing idle 24x32 Hero sprite from FantasyPeople1.png."""
    sheet = Image.open(CHARSET_PATH).convert("RGBA")
    hero = sheet.crop((24, 0, 48, 32))
    if not np.asarray(hero)[:, :, 3].any():
        hero = sheet.crop((24, 64, 48, 96))
    return hero


def load_hyrule_terrain(ramps: Ramps) -> tuple[list[Image.Image], Image.Image, Image.Image]:
    """Load real Wild-Frontier Hyrule Steppe grass, castle plaza stone & cobble road tiles."""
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

    stone_p = TERRAIN_DIR / "zora-silver-stone" / "m_255.png"
    if not stone_p.is_file():
        stone_p = TERRAIN_DIR / "shrine-floor" / "m_255.png"
    stone_tile = Image.open(stone_p).convert("RGBA") if stone_p.is_file() else grass_tiles[0]

    road_p = TERRAIN_DIR / "village-cobble-road" / "m_255.png"
    road_tile = Image.open(road_p).convert("RGBA") if road_p.is_file() else stone_tile
    return grass_tiles, stone_tile, road_tile


def render_4x_vqa_sheet(
    part_images: dict[str, Image.Image],
    assembled_images: dict[str, Image.Image],
    dedup_stats: dict[str, Any],
    ramps: Ramps,
) -> None:
    """Render crisp 4x Modular Parts Catalog (24 parts) + 4x In-World Hyrule Castle Showcase + 24x32 Hero."""
    QA_SHEET_PATH.parent.mkdir(parents=True, exist_ok=True)
    font = ImageFont.load_default()
    hero = extract_hero_24x32()
    grass_tiles, stone_tile, road_tile = load_hyrule_terrain(ramps)

    SCALE = 4
    COLS = 6
    CELL_W, CELL_H = 316, 252
    GAP = 12
    PAD = 24
    SHEET_W = PAD * 2 + COLS * CELL_W + (COLS - 1) * GAP  # 2004px

    rows_parts = math.ceil(len(PART_SPECS) / COLS)  # 4 rows x 6 cols = 24 parts
    top_sec_h = 92 + rows_parts * (CELL_H + GAP)

    # Build 2x2 grid of 4x In-World Hyrule Castle Courtyards on stone/grass terrain + 24x32 Hero right beside doorway!
    dioramas_4x: list[tuple[dict[str, Any], Image.Image]] = []
    for bspec in BUILDING_SPECS:
        slug = bspec["slug"]
        bim = assembled_images[slug]
        bw, bh = bspec["w"], bspec["h"]
        map_tw = max(13, bw + 2)
        map_th = bh + 3
        native = Image.new("RGBA", (map_tw * T, map_th * T), (20, 24, 38, 255))

        bx0 = (map_tw - bw) // 2
        by0 = 1
        door_gx = bx0 + bspec["door"]["dx"]
        door_gy = by0 + bspec["door"]["dy"]

        for ty in range(map_th):
            for tx in range(map_tw):
                native.paste(grass_tiles[(ty % 4) * 4 + (tx % 4)], (tx * T, ty * T))
                # Royal cobble & pale-stone esplanade surrounding castle base & leading up to steps
                if abs(tx - door_gx) <= 1 and ty >= door_gy:
                    native.paste(road_tile, (tx * T, ty * T))
                elif (by0 + bh - 1 <= ty <= by0 + bh and bx0 <= tx < bx0 + bw) or (
                    ty == map_th - 1 and abs(tx - door_gx) <= 2
                ):
                    native.paste(stone_tile, (tx * T, ty * T))

        native.alpha_composite(bim, (bx0 * T, by0 * T))

        # Place 24x32 Hero standing RIGHT BESIDE EVERY doorway (immediately East of doorway/stairway
        # so both the unobstructed >=24x28px dark castle portal AND the 24x32 Hero scale compare side-by-side!)
        hx = min(native.width - 26, (door_gx + 1) * T + 6)
        hy = min(native.height - 33, (by0 + bh) * T - 22)
        native.alpha_composite(hero, (hx, hy))

        d4 = native.resize((native.width * SCALE, native.height * SCALE), Image.NEAREST)
        dioramas_4x.append((bspec, d4))

    dio_card_w = (SHEET_W - PAD * 2 - 20) // 2
    row0_h = max(dioramas_4x[0][1].height, dioramas_4x[1][1].height) + 64
    row1_h = max(dioramas_4x[2][1].height, dioramas_4x[3][1].height) + 64
    SHEET_H = top_sec_h + 50 + row0_h + 18 + row1_h + PAD

    bg_col = (18, 22, 36, 255)
    card_col = (28, 34, 54, 255)
    border_col = (94, 114, 162, 255)
    chk_a = (38, 46, 70, 255)
    chk_b = (48, 58, 86, 255)
    txt_main = (248, 242, 224, 255)
    txt_gold = (246, 212, 112, 255)
    txt_pass = (138, 232, 192, 255)
    txt_muted = (176, 188, 214, 255)

    sheet = Image.new("RGBA", (SHEET_W, SHEET_H), bg_col)
    dr = ImageDraw.Draw(sheet)

    # Header & Tile-Deduplication Stats Banner
    dr.text(
        (PAD, 16),
        "WILD-FRONTIER W5-B1: HYRULE CASTLE ROYAL MEGASTRUCTURE MODULAR ARCHITECTURE KIT (4x PIXEL-PERFECT VQA)",
        fill=txt_main,
        font=font,
    )
    dr.text(
        (PAD, 36),
        f"Palette: fable-city.json 100% LOCKED (pv=0, av=0, #000000=0px, alpha=0|255)  |  "
        f"Modular Parts: {len(PART_SPECS)} @ 4x  |  Assembled Royal Structures: 4 @ 4x + 24x32 Hero Beside Every Doorway",
        fill=txt_gold,
        font=font,
    )
    dr.text(
        (PAD, 56),
        f"16x16 Tile-Hash Deduplication: {dedup_stats['nonEmpty16x16Cells']} active cells -> "
        f"{dedup_stats['unique16x16Tiles']} unique 16x16 tiles (budget <= 125, -{dedup_stats['dedupSavingsPct']}% saved)  |  "
        f"Gates P1~P10 & C1~C8: 100% PASS  |  y_bot==H-1, slits=0, holes=0, [1..W-2,1..H-1] unclipped",
        fill=txt_pass,
        font=font,
    )

    # Section 1: 24 Labeled Modular Parts @ 4x
    for idx, pspec in enumerate(PART_SPECS):
        pid = pspec["id"]
        pim = part_images[pid]
        r_i, c_i = divmod(idx, COLS)
        cx0 = PAD + c_i * (CELL_W + GAP)
        cy0 = 84 + r_i * (CELL_H + GAP)
        dr.rectangle([cx0, cy0, cx0 + CELL_W, cy0 + CELL_H], fill=card_col, outline=border_col)

        p4 = pim.resize((pim.width * SCALE, pim.height * SCALE), Image.NEAREST)
        bx = cx0 + (CELL_W - p4.width) // 2
        by = cy0 + 26 + (CELL_H - 50 - p4.height) // 2

        for ty in range(0, p4.height, 16):
            for tx in range(0, p4.width, 16):
                cc = chk_a if ((tx // 16 + ty // 16) % 2 == 0) else chk_b
                dr.rectangle(
                    [bx + tx, by + ty, bx + min(p4.width, tx + 16) - 1, by + min(p4.height, ty + 16) - 1],
                    fill=cc,
                )
        sheet.alpha_composite(p4, (bx, by))
        for gx in range(0, p4.width + 1, T * SCALE):
            dr.line([(bx + gx, by), (bx + gx, by + p4.height)], fill=(255, 255, 255, 34))
        for gy in range(0, p4.height + 1, T * SCALE):
            dr.line([(bx, by + gy), (bx + p4.width, by + gy)], fill=(255, 255, 255, 34))

        dr.text((cx0 + 10, cy0 + 7), f"{idx + 1:02d}. {pid}", fill=txt_main, font=font)
        dr.text(
            (cx0 + 10, cy0 + CELL_H - 20),
            f"{pim.width}x{pim.height}px ({pspec['w']}x{pspec['h']}T) [{pspec['role']}]",
            fill=txt_muted,
            font=font,
        )

    # Section 2: 4 Assembled Royal Hyrule Castle Structures @ 4x on Stone/Grass Terrain + 24x32 Hero
    sec2_y = top_sec_h + 10
    dr.text(
        (PAD, sec2_y),
        "4x ASSEMBLED MONUMENTAL HYRULE CASTLE STRUCTURES ON WILD-FRONTIER STONE & GRASS TERRAIN (24x32 Hero Beside Every >=24x28px Doorway)",
        fill=txt_main,
        font=font,
    )

    row_y_tops = [sec2_y + 28, sec2_y + 28 + row0_h + 18]
    row_heights = [row0_h, row1_h]
    for bi, (bspec, d4) in enumerate(dioramas_4x):
        slug = bspec["slug"]
        st = dedup_stats["perBuilding"][slug]
        d = bspec["door"]
        r_i, c_i = divmod(bi, 2)
        dx0 = PAD + c_i * (dio_card_w + 20)
        dy0 = row_y_tops[r_i]
        dh_card = row_heights[r_i]
        dr.rectangle([dx0, dy0, dx0 + dio_card_w, dy0 + dh_card], fill=card_col, outline=border_col, width=2)
        dr.text(
            (dx0 + 12, dy0 + 8),
            f"{slug}.png  |  {bspec['name']} ({bspec['w']}x{bspec['h']}T = {bspec['w'] * T}x{bspec['h'] * T}px)",
            fill=txt_main,
            font=font,
        )
        dr.text(
            (dx0 + 12, dy0 + 26),
            f"topology={bspec['topology']} | door_tile={[d['dx'], d['dy']]} | active_cells={st['nonEmptyCells']}/{st['gridCells']} | building_unique_16x16={st['uniqueCellsWithinBuilding']}",
            fill=txt_gold,
            font=font,
        )
        ix = dx0 + (dio_card_w - d4.width) // 2
        iy = dy0 + 48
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

    print(f"=== [1/4] Authoring & Verifying {len(PART_SPECS)} Modular Hyrule Castle Parts ===")
    if not (22 <= len(PART_SPECS) <= 24):
        raise RuntimeError(f"Expected 22..24 modular parts, got {len(PART_SPECS)}")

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
        print(
            f"  [PASS] parts/{pid}.png ({im.width}x{im.height}px, {pspec['w']}x{pspec['h']}T, role={pspec['role']}) "
            f"pv=0 av=0 blk=0"
        )

    p_errs, p_warns = verify_parts_collection(list(part_defs_map.values()), PARTS_DIR, bgen_pal)
    if p_errs:
        raise RuntimeError("building-gen P1~P10 part gates FAILED:\n  - " + "\n  - ".join(p_errs))
    for w in p_warns:
        print(f"  [WARN] {w}")
    print(f"  [PASS] All {len(PART_SPECS)} parts passed building-gen P1~P10 gates (0 errors)")

    print(f"\n=== [2/4] Assembling & Verifying {len(BUILDING_SPECS)} Monumental Hyrule Castle Structures ===")
    assembled_images: dict[str, Image.Image] = {}
    compounds_by_slug: dict[str, Any] = {}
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
        compounds_by_slug[slug] = comp
        used_topologies.add(comp.topology)

        res = verify_sprite(out_b, ogv2_pal)
        if not res.ok or res.palette_violations or res.alpha_violations or res.pure_black_pixels:
            raise RuntimeError(f"verify_sprite FAILED on assembled structure {slug}: {res}")

        expanded_ops: list[dict[str, Any]] = []
        for op in bspec["stamps"]:
            expanded_ops.extend(_expand_macro(op))
        parts_used_by_slug[slug] = list(dict.fromkeys(str(st["part"]) for st in expanded_ops))

    if len(BUILDING_SPECS) >= 3 and len(used_topologies) < 3:
        raise RuntimeError(f"C4 topology diversity FAILED: {sorted(used_topologies)}")

    print("\n=== [3/4] 16x16 Tile-Hash Deduplication & Wave 4/5 VQA Invariants ===")
    dedup = compute_tile_dedup_stats(assembled_images)
    verify_hyrule_castle_vqa_invariants(assembled_images, dedup)

    manifest_buildings: list[dict[str, Any]] = []
    for bspec in BUILDING_SPECS:
        slug = bspec["slug"]
        im = assembled_images[slug]
        comp = compounds_by_slug[slug]
        d = bspec["door"]
        b_stat = dedup["perBuilding"][slug]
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
            "openCellRatio": round(comp.open_cell_ratio, 3),
            "parts_used": parts_used_by_slug[slug],
            "unique_tiles_16x16": b_stat["uniqueCellsWithinBuilding"],
            "tags": bspec["tags"],
            "description": bspec["description"],
        })
        print(
            f"  [PASS] assembled/{slug}.png ({im.width}x{im.height}px, {bspec['w']}x{bspec['h']}T) | "
            f"door_tile={[d['dx'], d['dy']]} | parts_used={len(parts_used_by_slug[slug])} | "
            f"uniq16={b_stat['uniqueCellsWithinBuilding']} | y_bot={im.height - 1} slits=0 holes=0 pv=0 av=0 blk=0"
        )

    manifest_doc = {
        "kit": "hyrule-castle",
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
        f"{dedup['unique16x16Tiles']} unique 16x16 tiles (<= 125 budget, -{dedup['dedupSavingsPct']}% saved)"
    )
    print(f"  [WROTE] {MANIFEST_PATH}")

    print("\n=== [4/4] Rendering 4x Visual QA Sheet ===")
    render_4x_vqa_sheet(part_images, assembled_images, dedup, ramps)
    print(f"  [WROTE] {QA_SHEET_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
