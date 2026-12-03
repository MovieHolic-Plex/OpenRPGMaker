#!/usr/bin/env python3
"""Wave-6 Wasteland Ruins Modular Building Kit (`wasteland-ruins-bgen-v1`).

Authors 28 gritty 16px-grid 3/4 post-apocalyptic architectural parts strictly locked to
`harness/building-gen/palettes/wasteland-ruins.json` (`pv=0, av=0, pb=0`) and assembles
5 multi-topology L/XL wasteland stronghold compounds in `tiledata/wasteland-ruins/bgen-v1/`:
  1. `wl-bgen-scrap-warlord-citadel` (`courtyard_u`, XL 16x11)
  2. `wl-bgen-overpass-skybridge-shanty` (`skybridge_twin`, L 14x10)
  3. `wl-bgen-rustdome-bazaar-arcade` (`arcade_hall`, L 12x9)
  4. `wl-bgen-water-purifier-watchkeep` (`asymmetric_tower_l`, L 12x10)
  5. `wl-bgen-convoy-garage-depot` (`canopy_annex`, L 14x10)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
BGEN_ROOT = REPO_ROOT / "harness" / "building-gen"
if str(BGEN_ROOT) not in sys.path:
    sys.path.insert(0, str(BGEN_ROOT))

from building_gen.palette import TILE_SIZE, LoadedPalette, load_palette, verify_part_image

PALETTE_REL = "../../../harness/building-gen/palettes/wasteland-ruins.json"
PALETTE_PATH = BGEN_ROOT / "palettes" / "wasteland-ruins.json"
OUT_ROOT = REPO_ROOT / "tiledata" / "wasteland-ruins" / "bgen-v1"
PARTS_DIR = OUT_ROOT / "parts"

RGB = tuple[int, int, int]


def _hash2(x: int, y: int, seed: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


class Canvas:
    """Deterministic RGBA pixel buffer locked to `wasteland-ruins.json` ramps."""

    def __init__(self, w_tiles: int, h_tiles: int, pal: LoadedPalette) -> None:
        self.tw = w_tiles
        self.th = h_tiles
        self.w = w_tiles * TILE_SIZE
        self.h = h_tiles * TILE_SIZE
        self.pal = pal
        self.ramps = pal.ramps
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, rgb: RGB | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if rgb is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = (rgb[0], rgb[1], rgb[2], 255)

    def rect(self, x0: int, y0: int, x1: int, y1: int, rgb: RGB | None) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        if xa > xb or ya > yb:
            return
        if rgb is None:
            self.buf[ya : yb + 1, xa : xb + 1] = (0, 0, 0, 0)
        else:
            self.buf[ya : yb + 1, xa : xb + 1] = (rgb[0], rgb[1], rgb[2], 255)

    def hline(self, x0: int, x1: int, y: int, rgb: RGB | None) -> None:
        self.rect(x0, y, x1, y, rgb)

    def vline(self, x: int, y0: int, y1: int, rgb: RGB | None) -> None:
        self.rect(x, y0, x, y1, rgb)

    def line(self, x0: int, y0: int, x1: int, y1: int, rgb: RGB) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            xx = int(round(x0 + (x1 - x0) * i / steps))
            yy = int(round(y0 + (y1 - y0) * i / steps))
            self.px(xx, yy, rgb)

    def to_image(self) -> Image.Image:
        return Image.fromarray(self.buf, mode="RGBA")


# ---------------------------------------------------------------------------
# Corrugated Salvage Iron, Shipping Container & Bunker Concrete Surface Helpers
# ---------------------------------------------------------------------------


def paint_corrugated_roof_field(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    seed: int = 1,
) -> None:
    """Paint overlapping corrugated scrap-iron & rusted galvanized sheets (16px horizontal seamless)."""
    sl = cv.ramps["steel"]
    ib = cv.ramps["ibushi"]
    ch = cv.ramps["cha"]
    ak = cv.ramps["aka"]

    for y in range(y0, y1 + 1):
        ry = y - y0
        sheet_row = ry // 9  # 9px overlapping corrugated metal sheets
        sy = ry % 9
        stag = (sheet_row % 2) * 8
        for x in range(x0, x1 + 1):
            gx = (x + stag) % 16
            sheet_id = gx // 8
            rib = x % 4  # 4px vertical corrugation ribs!
            h = _hash2(sheet_id, sheet_row, seed)
            rusty = (h % 3) == 0

            if sy == 0:
                # Lap-seam overlap shadow & rivets
                col = sl[1] if (x % 4 != 2) else sl[4]
            elif sy == 1:
                col = ak[5] if rusty else sl[5]
            elif rusty:
                col = ch[5] if rib == 1 else (ak[4] if rib == 2 else (ch[3] if rib == 3 else ch[2]))
            else:
                col = sl[5] if rib == 1 else (ib[5] if rib == 2 else (sl[3] if rib == 3 else sl[2]))
            cv.px(x, y, col)


def paint_scrap_ridge_and_eaves(cv: Canvas, x0: int, x1: int, ridge_y: int = 5, eave_y: int = 43) -> None:
    """Paint bolted gunmetal I-beam ridge cap & rusted angle-iron fascia eaves."""
    sl = cv.ramps["steel"]
    ch = cv.ramps["cha"]
    ak = cv.ramps["aka"]
    pv = cv.ramps["pavement"]

    for x in range(x0, x1 + 1):
        bolt = (x % 4) == 1
        cv.px(x, ridge_y, sl[2])
        cv.px(x, ridge_y + 1, ch[6] if bolt else sl[5])
        cv.px(x, ridge_y + 2, ch[4] if (x % 8 < 3) else sl[3])

    for x in range(x0, x1 + 1):
        haz = ((x + 1) // 3) % 2 == 0
        cv.px(x, eave_y, ak[4] if (x % 4 == 0) else ch[4])
        cv.px(x, eave_y + 1, ch[6] if haz else sl[2])
        cv.px(x, eave_y + 2, sl[4] if (x % 4 in (1, 2)) else sl[1])
        cv.px(x, eave_y + 3, pv[1])
        if eave_y + 4 < cv.h:
            cv.px(x, eave_y + 4, sl[2] if (x % 4 == 0) else pv[2])


def paint_container_bunker_wall(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    seed: int = 11,
    corner_left: bool = False,
    corner_right: bool = False,
    grounded_plinth: bool = True,
    girder_bottom: bool = False,
    style: str = "rust_container",  # "rust_container" | "blue_container" | "bunker_concrete"
) -> None:
    """Paint salvaged corrugated shipping-container wall or reinforced concrete bunker with dark plinth."""
    sl = cv.ramps["steel"]
    cn = cv.ramps["concrete"]
    pv = cv.ramps["pavement"]
    st = cv.ramps["stone"]
    ch = cv.ramps["cha"]
    ak = cv.ramps["aka"]
    tl = cv.ramps["tile"]
    asph = cv.ramps["asphalt"]

    bot_h = 5 if grounded_plinth else (4 if girder_bottom else 0)
    by1 = y1 - bot_h

    for y in range(y0, by1 + 1):
        ry = y - y0
        for x in range(x0, x1 + 1):
            rib = x % 4
            if y == y0:
                col = sl[2]
            elif y == y0 + 1:
                col = ch[5] if (x % 4 == 1) else sl[4]
            elif style == "rust_container":
                if ry in (12, 13):
                    col = ch[4] if ry == 12 else ch[2]
                else:
                    col = ak[5] if rib == 1 else (ak[4] if rib == 2 else (ch[3] if rib == 3 else ak[2]))
            elif style == "blue_container":
                if ry in (12, 13):
                    col = sl[4] if ry == 12 else sl[2]
                else:
                    col = tl[5] if rib == 1 else (tl[4] if rib == 2 else (tl[2] if rib == 3 else tl[1]))
            else:
                # Cracked bunker concrete ashlar slabs + steel tie-rod holes
                c_row = ry // 7
                cy_r = ry % 7
                stag = (c_row % 2) * 8
                vj = ((x + stag) % 16) == 0
                h = _hash2((x + stag) // 16, c_row, seed)
                if cy_r == 6 or vj:
                    col = cn[1]
                elif cy_r == 0:
                    col = cn[4]
                elif cy_r == 3 and ((x + stag) % 8 == 4):
                    col = sl[1]  # formwork tie-rod hole
                else:
                    col = cn[3] if (h % 2 == 0) else cn[2]
            cv.px(x, y, col)

    if corner_left:
        for y in range(y0, by1 + 1):
            cv.px(x0, y, sl[1])
            cv.px(x0 + 1, y, sl[5] if (y % 4 != 0) else ch[6])
            cv.px(x0 + 2, y, sl[3])
            cv.px(x0 + 3, y, sl[2])

    if corner_right:
        for y in range(y0, by1 + 1):
            cv.px(x1 - 3, y, sl[4])
            cv.px(x1 - 2, y, sl[2] if (y % 4 != 0) else ch[4])
            cv.px(x1 - 1, y, sl[1])
            cv.px(x1, y, asph[1])

    if grounded_plinth:
        py0 = y1 - 4
        for x in range(x0, x1 + 1):
            haz = ((x + y0) // 3) % 2 == 0
            cv.px(x, py0, ch[6] if haz else sl[1])      # Hazard warning stripe above plinth!
            cv.px(x, py0 + 1, cn[3] if (x % 8 != 0) else cn[1])
            cv.px(x, py0 + 2, pv[1] if (x % 8 != 0) else asph[1])
            cv.px(x, py0 + 3, st[0] if (x % 4 != 0) else pv[0])
            cv.px(x, py0 + 4, asph[1] if ((x + seed) % 2 == 0) else st[0])
    elif girder_bottom:
        py0 = y1 - 3
        for x in range(x0, x1 + 1):
            riv = (x % 4) == 2
            cv.px(x, py0, sl[5] if riv else sl[4])
            cv.px(x, py0 + 1, ch[5] if riv else sl[2])
            cv.px(x, py0 + 2, sl[3])
            cv.px(x, py0 + 3, sl[1])


def _gable_diag_scrap_px(cv: Canvas, x: int, y: int) -> RGB:
    """Seamless 8px-Y-periodic `╱ ╲` diagonal corrugated steel courses for 4w (`64px`) gable."""
    sl = cv.ramps["steel"]
    ib = cv.ramps["ibushi"]
    ch = cv.ramps["cha"]
    ak = cv.ramps["aka"]

    if x in (0, 1):
        return ch[5] if x == 1 else sl[2]
    if x in (62, 63):
        return ch[3] if x == 62 else sl[1]
    if 30 <= x <= 33:
        rj = (y % 4) == 0
        if x == 30:
            return ch[6] if rj else sl[6]
        if x == 31:
            return sl[5]
        if x == 32:
            return sl[3]
        return sl[1]

    dx = int(round(abs(x - 31.5)))
    d = y - int(round(dx * 0.72))
    course = (d // 4) % 2
    c_mod = d % 4
    sx = (x + course * 2) % 4

    if x < 30:
        # Sunlit West `╱` slope (high luminance galvanized steel + warm rust highlights)
        if c_mod == 0:
            return sl[3] if sx != 0 else sl[2]
        if c_mod == 3:
            return sl[6] if sx in (1, 2) else ch[6]
        return ib[6] if (course == 0 and sx in (1, 2)) else sl[5]
    else:
        # Shaded East `╲` slope (dark gunmetal & oxidized rust so L_left > L_right + 35)
        if c_mod == 0:
            return sl[0]
        if c_mod == 3:
            return ak[2] if (course == 1 and sx == 1) else sl[2]
        return sl[1] if sx == 0 else ib[2]


# ---------------------------------------------------------------------------
# 28 Modular Part Builders
# ---------------------------------------------------------------------------


def build_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    sl = pal.ramps["steel"]
    cn = pal.ramps["concrete"]
    pv = pal.ramps["pavement"]
    st = pal.ramps["stone"]
    asph = pal.ramps["asphalt"]
    ch = pal.ramps["cha"]
    ak = pal.ramps["aka"]
    yl = pal.ramps["yellow"]
    sw = pal.ramps["straw"]
    te = pal.ramps["teal"]
    gl = pal.ramps["glass"]

    # 1. wl_roof_iron_l (2x3 = 32x48, hip_34, minSideEavePx=22)
    cv = Canvas(2, 3, pal)
    paint_corrugated_roof_field(cv, 0, 8, 31, 42, seed=101)
    paint_scrap_ridge_and_eaves(cv, 0, 31, ridge_y=5, eave_y=43)
    for y in range(5, 43):
        xa = max(0, int(round(22 - (y - 5) * (22.0 / 14.0)))) if y < 19 else 0
        hip_x = int(round(22 - (y - 5) * (20.0 / 38.0)))
        cy = (y - 5) % 4
        for x in range(xa, min(32, hip_x + 2)):
            if x < hip_x:
                if x == xa:
                    col = sl[2]
                elif x == xa + 1:
                    col = ch[6] if cy < 2 else sl[5]
                else:
                    col = sl[6] if cy == 0 else (sl[5] if cy in (1, 2) else sl[3])
                cv.px(x, y, col)
            elif abs(x - hip_x) <= 1 and y >= 7:
                cv.px(x, y, sl[6] if x == hip_x else ch[4])
    for y in range(4, 19):
        xa = max(0, int(round(22 - (y - 5) * (22.0 / 14.0))))
        for x in range(0, xa):
            cv.px(x, y, None)
    out.append((
        {"id": "wl_roof_iron_l", "name": "황무지 골함석 3/4 우진각지붕 좌측", "role": "roof_left", "w": 2, "h": 3, "projection": "hip_34", "minSideEavePx": 22},
        cv.to_image(),
    ))

    # 2. wl_roof_iron_mA (1x3 = 16x48, roof_mid)
    cv = Canvas(1, 3, pal)
    paint_corrugated_roof_field(cv, 0, 8, 15, 42, seed=103)
    paint_scrap_ridge_and_eaves(cv, 0, 15, ridge_y=5, eave_y=43)
    out.append(({"id": "wl_roof_iron_mA", "name": "황무지 골함석 지붕 중앙 A", "role": "roof_mid", "w": 1, "h": 3}, cv.to_image()))

    # 3. wl_roof_iron_mB (1x3 = 16x48, roof_mid with salvaged solar panel & patched plate)
    cv = Canvas(1, 3, pal)
    paint_corrugated_roof_field(cv, 0, 8, 15, 42, seed=109)
    paint_scrap_ridge_and_eaves(cv, 0, 15, ridge_y=5, eave_y=43)
    # Salvaged tilted solar cell / armoured hatch (x=2..13, y=16..31)
    cv.rect(2, 16, 13, 31, sl[2])
    cv.hline(2, 13, 16, sl[5])
    cv.rect(3, 17, 12, 30, gl[2])
    cv.vline(7, 17, 30, sl[4])
    cv.hline(3, 12, 23, sl[4])
    cv.px(4, 18, gl[5])
    cv.px(9, 18, gl[5])
    out.append(({"id": "wl_roof_iron_mB", "name": "황무지 폐태양광 패치 골함석 지붕 B", "role": "roof_mid", "w": 1, "h": 3}, cv.to_image()))

    # 4. wl_roof_iron_r (2x3 = 32x48, hip_34, minSideEavePx=22)
    cv = Canvas(2, 3, pal)
    paint_corrugated_roof_field(cv, 0, 8, 31, 42, seed=113)
    paint_scrap_ridge_and_eaves(cv, 0, 31, ridge_y=5, eave_y=43)
    for y in range(5, 43):
        xb = min(31, int(round(9 + (y - 5) * (22.0 / 14.0)))) if y < 19 else 31
        hip_x = int(round(9 + (y - 5) * (20.0 / 38.0)))
        cy = (y - 5) % 4
        for x in range(max(0, hip_x - 1), xb + 1):
            if x > hip_x:
                if x == xb:
                    col = sl[1]
                elif x == xb - 1:
                    col = ch[3]
                else:
                    col = sl[3] if cy == 0 else (sl[2] if cy in (1, 2) else sl[1])
                cv.px(x, y, col)
            elif abs(x - hip_x) <= 1 and y >= 7:
                cv.px(x, y, sl[4] if x == hip_x else sl[1])
    for y in range(4, 19):
        xb = min(31, int(round(9 + (y - 5) * (22.0 / 14.0))))
        for x in range(xb + 1, 32):
            cv.px(x, y, None)
    out.append((
        {"id": "wl_roof_iron_r", "name": "황무지 골함석 3/4 우진각지붕 우측", "role": "roof_right", "w": 2, "h": 3, "projection": "hip_34", "minSideEavePx": 22},
        cv.to_image(),
    ))

    # 5. wl_gable_valley_4w (4x2 = 64x32, gable_valley)
    cv = Canvas(4, 2, pal)
    for y in range(32):
        half_span = int(round(4 + (y / 31.0) * 30.0))
        xl, xr = max(0, 31 - half_span), min(63, 32 + half_span)
        for x in range(xl, xr + 1):
            if x in (xl, xl + 1) and y < 28:
                cv.px(x, y, ch[5] if x == xl + 1 else sl[2])
            elif x in (xr - 1, xr) and y < 28:
                cv.px(x, y, ch[3] if x == xr - 1 else sl[1])
            else:
                cv.px(x, y, _gable_diag_scrap_px(cv, x, y))
    out.append(({"id": "wl_gable_valley_4w", "name": "황무지 4칸 철골 박공 골지붕 연결", "role": "gable_valley", "w": 4, "h": 2}, cv.to_image()))

    # 6. wl_gable_front_4w (4x2 = 64x32, gable_front: Steel-Truss Hoist Pediment + Hazard Girder Beam)
    cv = Canvas(4, 2, pal)
    for y in range(25):
        for x in range(64):
            cv.px(x, y, _gable_diag_scrap_px(cv, x, y))
    for y in range(3, 25):
        hw = int(round(((y - 3) / 21.0) * 29.0))
        xl, xr = 31 - hw, 32 + hw
        for x in range(xl, xr + 1):
            d_e = min(x - xl, xr - x)
            if d_e <= 1:
                col = ch[6] if x < 32 else ch[4]
            elif ((x - 31) == (y - 8)) or ((32 - x) == (y - 8)):
                col = sl[5]  # X-braced steel truss struts
            else:
                col = sl[2] if (y % 4 != 0) else sl[1]
            cv.px(x, y, col)
    # Central chain-hoist winch & glowing amber floodlight
    cv.rect(28, 12, 35, 22, ch[4])
    cv.rect(29, 13, 34, 18, ak[7])
    cv.hline(30, 33, 15, yl[5])
    # Full-width horizontal steel box-girder with diagonal hazard stripes (y=25..31, 100% opaque for C5!)
    for x in range(64):
        haz = ((x + 2) // 4) % 2 == 0
        cv.px(x, 25, sl[5])
        cv.px(x, 26, sl[3])
        cv.px(x, 27, ch[6] if haz else sl[1])
        cv.px(x, 28, ch[5] if haz else sl[1])
        cv.px(x, 29, ch[6] if haz else sl[2])
        cv.px(x, 30, sl[4])
        cv.px(x, 31, sl[2])
    out.append(({"id": "wl_gable_front_4w", "name": "황무지 철골 트러스 호이스트 박공 정면", "role": "gable_front", "w": 4, "h": 2}, cv.to_image()))

    # 7-10. 1F Grounded Container & Bunker Walls (1x2 = 16x32, grounded=True)
    cv = Canvas(1, 2, pal)
    paint_container_bunker_wall(cv, 0, 0, 15, 31, seed=121, corner_left=True, grounded_plinth=True, style="rust_container")
    out.append(({"id": "wl_wall_scrap1f_l", "name": "황무지 1층 고철 컨테이너 방벽 좌측", "role": "wall_left", "w": 1, "h": 2, "grounded": True}, cv.to_image()))

    cv = Canvas(1, 2, pal)
    paint_container_bunker_wall(cv, 0, 0, 15, 31, seed=127, grounded_plinth=True, style="rust_container")
    out.append(({"id": "wl_wall_scrap1f_mA", "name": "황무지 1층 적녹 컨테이너 방벽 중앙 A", "role": "wall_mid", "w": 1, "h": 2, "grounded": True}, cv.to_image()))

    cv = Canvas(1, 2, pal)
    paint_container_bunker_wall(cv, 0, 0, 15, 31, seed=131, grounded_plinth=True, style="blue_container")
    # Welded steel armor patch & stencil stripe
    cv.rect(3, 7, 12, 18, sl[3])
    cv.hline(3, 12, 7, sl[5])
    cv.px(4, 8, ch[6])
    cv.px(11, 8, ch[6])
    out.append(({"id": "wl_wall_scrap1f_mB", "name": "황무지 1층 청색 컨테이너 장갑판 중앙 B", "role": "wall_mid", "w": 1, "h": 2, "grounded": True}, cv.to_image()))

    cv = Canvas(1, 2, pal)
    paint_container_bunker_wall(cv, 0, 0, 15, 31, seed=137, corner_right=True, grounded_plinth=True, style="rust_container")
    out.append(({"id": "wl_wall_scrap1f_r", "name": "황무지 1층 고철 컨테이너 방벽 우측", "role": "wall_right", "w": 1, "h": 2, "grounded": True}, cv.to_image()))

    # 11-13. 2F Bunker Concrete & Steel Girder Upper Walls (1x2 = 16x32)
    cv = Canvas(1, 2, pal)
    paint_container_bunker_wall(cv, 0, 0, 15, 31, seed=141, corner_left=True, grounded_plinth=False, girder_bottom=True, style="bunker_concrete")
    out.append(({"id": "wl_wall_bunker2f_l", "name": "황무지 2층 벙커 콘크리트 외벽 좌측", "role": "wall_left", "w": 1, "h": 2}, cv.to_image()))

    cv = Canvas(1, 2, pal)
    paint_container_bunker_wall(cv, 0, 0, 15, 31, seed=149, grounded_plinth=False, girder_bottom=True, style="bunker_concrete")
    # Exposed rusted conduit pipe across 2F bunker wall
    cv.hline(0, 15, 21, ch[5])
    cv.hline(0, 15, 22, ch[2])
    out.append(({"id": "wl_wall_bunker2f_mA", "name": "황무지 2층 벙커 배관 콘크리트 중앙", "role": "wall_mid", "w": 1, "h": 2}, cv.to_image()))

    cv = Canvas(1, 2, pal)
    paint_container_bunker_wall(cv, 0, 0, 15, 31, seed=151, corner_right=True, grounded_plinth=False, girder_bottom=True, style="bunker_concrete")
    out.append(({"id": "wl_wall_bunker2f_r", "name": "황무지 2층 벙커 콘크리트 외벽 우측", "role": "wall_right", "w": 1, "h": 2}, cv.to_image()))

    # 14. wl_win_slit_grille (1x2 = 16x32, window: Armored Gun-Slit & Barred Amber Salvage Window)
    cv = Canvas(1, 2, pal)
    cv.rect(2, 5, 13, 23, sl[2])
    cv.hline(2, 13, 5, sl[5])
    cv.rect(4, 7, 11, 20, ak[4])
    cv.rect(5, 8, 9, 18, ak[7])
    for bx in (5, 8, 10):
        cv.vline(bx, 7, 20, sl[1])
    cv.hline(3, 12, 13, ch[4])
    cv.rect(2, 22, 13, 24, ch[5])
    out.append(({"id": "wl_win_slit_grille", "name": "황무지 철창 장갑 총안구 창문", "role": "window", "w": 1, "h": 2}, cv.to_image()))

    # 15. wl_portal_blast_gate_4w (4x3 = 64x48, grand_portal, grounded=True: Barbed-Wire & Blast Gate)
    cv = Canvas(4, 3, pal)
    paint_container_bunker_wall(cv, 0, 0, 63, 47, seed=157, corner_left=True, corner_right=True, grounded_plinth=True, style="bunker_concrete")
    # Coiled razor barbed-wire crest along top parapet (y=1..6)
    for x in range(4, 60, 4):
        cv.line(x, 2, x + 3, 5, sl[5])
        cv.line(x, 5, x + 3, 2, sl[3])
        cv.px(x + 1, 2, sl[6])
    # Salvaged rusted highway-sign signboard plaque (x=16..47, y=7..14 -> signSlot)
    cv.rect(16, 7, 47, 14, ch[4])
    cv.rect(17, 8, 46, 13, sl[1])
    cv.hline(24, 39, 10, ch[6])
    # Heavy armored bunker blast-door frame with diagonal yellow-rust hazard chevrons (x=12..51, y=16..44)
    for y in range(16, 45):
        for x in range(12, 52):
            in_frame = (x < 17) or (x > 46) or (y < 20)
            if in_frame:
                haz = ((x + y) // 3) % 2 == 0
                cv.px(x, y, ch[6] if haz else sl[1])
            elif x in (31, 32):
                cv.px(x, y, sl[0] if x == 32 else ch[5])
            else:
                # Heavy interlocked blast gear teeth & bolted steel doors
                rib = (y % 6) == 0
                cv.px(x, y, sl[4] if rib else (sl[3] if x < 31 else sl[2]))
    # Central locking wheel
    for y in range(28, 35):
        for x in range(28, 36):
            if 1.8 <= math.hypot(x - 31.5, y - 31.0) <= 3.3:
                cv.px(x, y, ak[6])
    # C6-safe steel threshold plate in center (x=17..46, L~115) + dark grounded outer bunkers (x=0..16, 47..63 -> botLum <= 72!)
    for x in range(0, 17):
        cv.px(x, 46, pv[0])
        cv.px(x, 47, asph[1])
    for x in range(47, 64):
        cv.px(x, 46, pv[0])
        cv.px(x, 47, asph[1])
    for x in range(17, 47):
        cv.px(x, 45, ch[6] if (x % 4 < 2) else sl[3])
        cv.px(x, 46, sl[4])
        cv.px(x, 47, sl[3])
    out.append(({"id": "wl_portal_blast_gate_4w", "name": "황무지 철조망 방폭 벙커 정문", "role": "grand_portal", "w": 4, "h": 3, "grounded": True}, cv.to_image()))

    # 16. wl_portal_garage_canopy_4w (4x3 = 64x48, canopy_portal, grounded=True: Convoy Depot Roll-Up Bay)
    cv = Canvas(4, 3, pal)
    paint_container_bunker_wall(cv, 0, 0, 63, 47, seed=163, corner_left=True, corner_right=True, grounded_plinth=True, style="rust_container")
    # Rusted signboard header (x=16..47, y=3..10)
    cv.rect(16, 3, 47, 10, sl[2])
    cv.rect(17, 4, 46, 9, ak[2])
    cv.hline(23, 40, 6, yl[4])
    # Projecting corrugated steel & hazard-striped canopy awning (x=4..59, y=12..20)
    for y in range(12, 21):
        for x in range(4, 60):
            if y < 18:
                cv.px(x, y, sl[5] if (x % 4 == 1) else (ch[4] if (x % 8 == 0) else sl[3]))
            else:
                cv.px(x, y, ch[6] if ((x // 3) % 2 == 0) else sl[1])
    # Wide corrugated roll-up vehicle bay shutter + warm interior repair glow at bottom!
    for y in range(21, 45):
        for x in range(14, 50):
            if x in (14, 15, 48, 49):
                cv.px(x, y, sl[4] if x < 32 else sl[2])
            elif y < 37:
                cv.px(x, y, sl[4] if (y % 3 == 0) else (sl[3] if (y % 3 == 1) else sl[1]))
            else:
                # Half-raised shutter revealing glowing workshop interior & oil drum!
                cv.px(x, y, ak[6] if (22 <= x <= 28 and y >= 39) else (ch[5] if y < 40 else sl[2]))
    for x in range(0, 16):
        cv.px(x, 46, pv[0])
        cv.px(x, 47, asph[1])
    for x in range(48, 64):
        cv.px(x, 46, pv[0])
        cv.px(x, 47, asph[1])
    for x in range(16, 48):
        cv.px(x, 45, sl[5])
        cv.px(x, 46, sl[4])
        cv.px(x, 47, sl[3])
    out.append(({"id": "wl_portal_garage_canopy_4w", "name": "황무지 수송단 정비창 셔터·캐노피 대문", "role": "canopy_portal", "w": 4, "h": 3, "grounded": True}, cv.to_image()))

    # 17. wl_arcade_bazaar_4w (4x3 = 64x48, arcade_bay, grounded=True: Sun-Bleached Canvas Awning & Open Bazaar Stalls)
    cv = Canvas(4, 3, pal)
    paint_container_bunker_wall(cv, 0, 0, 63, 13, seed=167, grounded_plinth=False, girder_bottom=True, style="bunker_concrete")
    # Sloped sun-bleached military canvas & patched rust awning (y=10..22)
    for y in range(10, 23):
        for x in range(2, 62):
            stripe = (x // 6) % 2 == 0
            patch = (26 <= x <= 38) and (13 <= y <= 19)
            if y >= 21:
                cv.px(x, y, yl[4] if (x % 4 != 0) else ch[2])  # scalloped canvas valance
            elif patch:
                cv.px(x, y, ak[4] if y < 17 else ak[3])
            else:
                cv.px(x, y, yl[4] if stripe else sw[3])
    # Recessed dark bazaar interior + 3/4 counter tops, teal water jerrycans & salvage crates (y=23..47)
    cv.rect(4, 23, 59, 45, asph[1])
    # Steel posts at x=2..5, x=30..33, x=58..61
    for px0 in (2, 30, 58):
        cv.rect(px0, 22, px0 + 3, 47, sl[3])
        cv.vline(px0 + 1, 22, 46, sl[5])
    # Left stall 3/4 counter top (y=34..37 = bright horizontal top face!) + front apron (y=38..45)
    cv.rect(7, 34, 28, 37, ch[6])
    cv.hline(7, 28, 34, yl[4])
    cv.rect(7, 38, 28, 45, ch[3])
    # Teal water jerrycans & ammo box on counter top
    cv.rect(10, 29, 14, 34, te[4])
    cv.hline(10, 14, 29, te[5])
    cv.rect(18, 30, 24, 34, ak[5])
    cv.hline(18, 24, 30, ak[6])
    # Right stall 3/4 counter top + crates
    cv.rect(35, 34, 56, 37, sw[4])
    cv.hline(35, 56, 34, yl[5])
    cv.rect(35, 38, 56, 45, ch[2])
    cv.rect(40, 29, 46, 34, ch[5])
    cv.hline(40, 46, 29, ch[7])
    # Grounded dark tarmac base (y=46..47, botLum <= 55!)
    cv.rect(0, 46, 63, 46, pv[1])
    cv.rect(0, 47, 63, 47, asph[1])
    out.append(({"id": "wl_arcade_bazaar_4w", "name": "황무지 천막·철기둥 장터 개방 아케이드", "role": "arcade_bay", "w": 4, "h": 3, "grounded": True}, cv.to_image()))

    # 18. wl_skybridge_truss_4w (4x3 = 64x48, skybridge: Collapsed-Overpass Steel-Truss & Container Skybridge)
    cv = Canvas(4, 3, pal)
    # Upper corrugated walkway roof & salvaged red shipping-container bridge body (y=2..28)
    paint_corrugated_roof_field(cv, 0, 2, 63, 9, seed=173)
    cv.hline(0, 63, 2, sl[5])
    cv.hline(0, 63, 10, ch[5])
    for y in range(11, 26):
        for x in range(64):
            rib = x % 4
            cv.px(x, y, ak[5] if rib == 1 else (ak[4] if rib == 2 else ak[2]))
    # Porthole windows punched into container bridge
    for wx in (10, 28, 46):
        cv.rect(wx, 14, wx + 7, 21, sl[2])
        cv.rect(wx + 1, 15, wx + 6, 20, ak[7])
    # Heavy Warren X-truss steel girder underside (y=26..33) + side overpass concrete piers leaving 44px clear road at y=47!
    cv.rect(0, 26, 63, 27, sl[4])
    cv.rect(0, 32, 63, 33, sl[2])
    for tx in range(0, 56, 8):
        cv.line(tx, 27, tx + 4, 32, ch[5])
        cv.line(tx + 4, 32, tx + 8, 27, sl[5])
    for bx0, bx1 in ((0, 8), (55, 63)):
        cv.rect(bx0, 34, bx1, 47, cn[2])
        cv.vline(bx0 + 1, 34, 47, cn[4])
        # Diagonal steel knee-struts supporting bridge deck
        if bx0 == 0:
            cv.line(8, 41, 16, 33, sl[4])
            cv.line(8, 42, 16, 34, sl[2])
        else:
            cv.line(55, 41, 47, 33, sl[4])
            cv.line(55, 42, 47, 34, sl[2])
    out.append(({"id": "wl_skybridge_truss_4w", "name": "황무지 폐고가 철골 트러스 컨테이너 다리", "role": "skybridge", "w": 4, "h": 3}, cv.to_image()))

    # 19. wl_porch_col_hbeam_3h (1x3 = 16x48, porch_column, minShaftPx=48)
    cv = Canvas(1, 3, pal)
    # Full-height unbroken rusted steel H-beam column spanning y=0..47 along x=4..11!
    cv.rect(3, 0, 12, 3, sl[4])
    cv.hline(3, 12, 0, sl[6])
    for y in range(4, 43):
        riv = (y % 6) == 2
        cv.px(4, y, sl[5])
        cv.px(5, y, ch[5] if riv else sl[4])
        cv.px(6, y, sl[1])   # recessed H-beam web channel
        cv.px(7, y, ch[3])
        cv.px(8, y, ch[2])
        cv.px(9, y, sl[1])
        cv.px(10, y, ch[5] if riv else sl[3])
        cv.px(11, y, sl[2])
    # Bolted hazard gusset footplate (y=43..47)
    cv.rect(3, 43, 12, 45, ch[6])
    cv.rect(2, 46, 13, 47, sl[3])
    out.append(({"id": "wl_porch_col_hbeam_3h", "name": "황무지 전고 H빔 철골 통기둥", "role": "porch_column", "w": 1, "h": 3, "minShaftPx": 48}, cv.to_image()))

    # 20. wl_terrace_ramp_6w (6x2 = 96x32, terrace_stair, grounded=True: Diamond-Tread Steel Ramp + Sandbag Cheek Bunkers)
    cv = Canvas(6, 2, pal)
    # Flanking concrete & sandbag cheek bunkers (x=0..15 and x=80..95)
    for bx0, bx1 in ((0, 15), (80, 95)):
        # Stacked sandbags on top (y=0..11)
        for sy_b in (0, 4, 8):
            stag = 3 if sy_b == 4 else 0
            for sx_b in range(bx0, bx1 + 1):
                j = ((sx_b + stag) % 7) == 0
                cv.rect(sx_b, sy_b, sx_b, sy_b + 3, sw[2] if j else (yl[4] if sy_b == 0 else yl[3]))
            cv.hline(bx0, bx1, sy_b + 3, yl[1])
        # Bunker concrete retaining wall + dark grounded tarmac foot (y=12..31)
        for y in range(12, 32):
            for x in range(bx0, bx1 + 1):
                if y >= 29:
                    col = asph[1] if y == 31 else pv[0]
                elif y == 12:
                    col = ch[6] if ((x // 3) % 2 == 0) else sl[1]
                else:
                    col = cn[3] if ((x + y) % 5 != 0) else cn[2]
                cv.px(x, y, col)
    # Central 4-tile wide (`x=16..79`) heavy steel diamond-plate ramp & tread steps (C6-safe: L >= 75 on upper treads!)
    for y in range(32):
        sy = y % 4
        for x in range(16, 80):
            if x in (16, 17, 78, 79):
                col = ch[6] if ((y // 3) % 2 == 0) else sl[2]
            elif y >= 30:
                col = pv[1] if y == 30 else asph[1]
            elif sy == 0:
                col = sl[5]
            elif sy in (1, 2):
                col = sl[4] if ((x + y) % 3 != 0) else sl[3]
            else:
                col = sl[2]  # L ~ 74 >> 24 so zero C6 shadow trench!
            cv.px(x, y, col)
    out.append(({"id": "wl_terrace_ramp_6w", "name": "황무지 모래주머니 진지·철판 경사로 계단", "role": "terrace_stair", "w": 6, "h": 2, "grounded": True}, cv.to_image()))

    # 21. wl_chimney_exhaust_2w (2x2 = 32x32, chimney_topdown — P9 Gate: bright rim maxL>=95 + dark flue minL<=50!)
    cv = Canvas(2, 2, pal)
    for x0, y_top, y_bot in ((4, 1, 28), (18, 3, 30)):
        # 3/4 Top-down steel flange rim `□` (`sl[6]` L=208 >= 95!) enclosing dark soot exhaust hole `■` (`asph[0]` L=28 <= 50!)
        cv.hline(x0, x0 + 9, y_top, sl[5])
        for fy in (y_top + 1, y_top + 2):
            cv.px(x0 - 1, fy, sl[5])
            cv.px(x0, fy, sl[6])
            cv.hline(x0 + 1, x0 + 7, fy, asph[0])
            cv.px(x0 + 8, fy, sl[4])
            cv.px(x0 + 9, fy, sl[2])
        cv.hline(x0 - 1, x0 + 9, y_top + 3, sl[6])
        cv.hline(x0, x0 + 8, y_top + 4, ch[5])
        # Riveted rusted cylindrical exhaust pipe shaft
        for sy in range(y_top + 5, y_bot):
            band = (sy % 6) == 0
            for sx in range(x0, x0 + 9):
                u = sx - x0
                if band:
                    col = sl[5] if u < 5 else sl[2]
                else:
                    col = ch[5] if u in (1, 2) else (ch[4] if u in (0, 3, 4) else (ch[2] if u in (5, 6) else sl[1]))
                cv.px(sx, sy, col)
        cv.rect(x0 - 1, y_bot, x0 + 9, min(31, y_bot + 1), sl[3])
    out.append(({"id": "wl_chimney_exhaust_2w", "name": "황무지 쌍열 디젤 배기 연통", "role": "chimney_topdown", "w": 2, "h": 2}, cv.to_image()))

    # 22. wl_tower_watertank_4w (4x4 = 64x64, tower_top, projection="radial_34")
    #     62px Riveted Steel Cylindrical Oasis Water Tank + Catwalk overhanging 50px Steel-Braced Drum!
    cv = Canvas(4, 4, pal)
    cx = 31.5
    # A. Lower cylindrical steel & pipe manifold shaft (`R_shaft=24.5` -> `x=7..56` = 50px wide at y=62!)
    for y in range(34, 64):
        for x in range(7, 57):
            dx = x - cx
            u = (dx / 24.5 + 1.0) * 0.5
            sag = int(round(10.0 * math.sqrt(max(0.0, 1.0 - (dx / 24.5) ** 2))))
            if (y - sag) % 7 == 0:
                col = ch[5] if u < 0.6 else ch[2]
            else:
                col = sl[4] if u < 0.35 else (sl[3] if u < 0.7 else sl[1])
            cv.px(x, y, col)
    # Glowing purified cyan-teal water sight-gauge tube on lower drum
    cv.rect(29, 44, 34, 60, sl[2])
    cv.rect(30, 45, 33, 59, te[4])
    cv.vline(31, 46, 58, te[5])

    # B. Overhanging 62px (`R_cone=30.8`, `R_tank=29.5`) Riveted Cylindrical Water Tank + True 3/4 Elliptical Conical Roof!
    R_tank = 29.5
    R_cone = 30.8
    # First paint cylindrical riveted tank body (`y=13..43`) with curved 3/4 bottom catwalk
    for y in range(13, 44):
        for x in range(2, 62):
            dx = x - cx
            if abs(dx) > R_tank:
                continue
            y_bot_tank = 28.0 + 14.5 * math.sqrt(max(0.0, 1.0 - (dx / R_tank) ** 2))
            if y > y_bot_tank:
                continue
            u = (dx / R_tank + 1.0) * 0.5
            sag_t = int(round(10.5 * math.sqrt(max(0.0, 1.0 - (dx / R_tank) ** 2))))
            if abs(y - y_bot_tank) <= 1.8:
                col = ch[6] if ((x // 3) % 2 == 0 and u < 0.72) else sl[2]
            elif (y - sag_t) % 6 == 0:
                col = sl[5] if u < 0.55 else sl[2]
            elif int(round(dx)) in (-20, -10, 0, 10, 20):
                col = sl[2] if u >= 0.55 else ch[4]
            else:
                col = sl[5] if u < 0.26 else (sl[4] if u < 0.58 else (sl[2] if u < 0.84 else sl[1]))
            cv.px(x, y, col)

    # Next paint overhanging 3/4 conical rusted-steel roof (`apex=(31.5, 2)` -> curved elliptical eave `y=14..21.5`!)
    for x in range(1, 63):
        dx = x - cx
        if abs(dx) > R_cone:
            continue
        nx_c = dx / R_cone
        y_eave = 14.0 + 7.5 * math.sqrt(max(0.0, 1.0 - nx_c * nx_c))
        y_top_line = 2.0 + abs(nx_c) * 12.0
        y_start = int(math.ceil(y_top_line))
        y_end = int(math.floor(y_eave))
        for y in range(max(2, y_start), y_end + 1):
            t_cone = max(0.08, (y - 2.0) / max(1.0, y_eave - 2.0))
            local_nx = nx_c / max(0.18, t_cone)
            u_c = max(0.0, min(1.0, (local_nx + 1.0) * 0.5))
            # Radial standing-seam ribs converging smoothly toward apex!
            ang = math.atan2(y - 1.5, dx)
            seam = abs(((ang * 180.0 / math.pi) % 22.5) - 11.25) < (1.9 / max(0.35, t_cone))
            if y >= y_end - 1:
                # Bolted curved elliptical eave rim
                col = sl[5] if (u_c < 0.45 and x % 3 != 0) else (ch[5] if x % 4 == 1 and u_c < 0.7 else sl[2])
            elif seam and y >= 5:
                col = sl[5] if u_c < 0.42 else (ch[3] if u_c < 0.72 else sl[1])
            else:
                if u_c < 0.22:
                    col = ch[6] if (x + y) % 3 != 0 else sl[5]
                elif u_c < 0.44:
                    col = ch[5] if (y % 5 != 0) else ak[5]
                elif u_c < 0.68:
                    col = ak[4] if (x + y) % 4 != 0 else ch[4]
                elif u_c < 0.86:
                    col = ch[2]
                else:
                    col = ak[1] if (y % 2 == 0) else sl[1]
            cv.px(x, y, col)
        # Cast 2px curved soffit shadow onto tank cylinder directly beneath conical overhang!
        if abs(dx) <= R_tank:
            for sy_sh in (y_end + 1, y_end + 2):
                if sy_sh < 40:
                    cv.px(x, sy_sh, asph[1] if sy_sh == y_end + 1 else sl[1])
    # Riveted top pressure-relief cap finial at cone apex (`x=29..34, y=1..3`)
    cv.hline(30, 33, 1, sl[5])
    cv.hline(29, 34, 2, ch[6])
    cv.hline(29, 34, 3, sl[2])
    out.append((
        {"id": "wl_tower_watertank_4w", "name": "황무지 리벳 철제 오아시스 급수탑 상부", "role": "tower_top", "w": 4, "h": 4, "projection": "radial_34"},
        cv.to_image(),
    ))

    # 23. wl_tower_shaft_4w (4x2 = 64x32, tower_shaft)
    cv = Canvas(4, 2, pal)
    for y in range(32):
        for x in range(7, 57):
            dx = x - 31.5
            u = (dx / 24.5 + 1.0) * 0.5
            sag = int(round(8.0 * math.sqrt(max(0.0, 1.0 - (dx / 24.5) ** 2))))
            if (y - sag) % 8 == 0:
                col = ch[5] if u < 0.6 else ch[2]
            else:
                col = cn[4] if u < 0.3 else (cn[3] if u < 0.68 else cn[1])
            cv.px(x, y, col)
    # Twin vertical high-pressure water pipes + teal valve wheel
    for px_p in (18, 44):
        cv.vline(px_p, 0, 31, te[4])
        cv.vline(px_p + 1, 0, 31, sl[2])
    cv.rect(29, 10, 34, 22, sl[2])
    cv.rect(30, 11, 33, 21, te[5])
    out.append(({"id": "wl_tower_shaft_4w", "name": "황무지 정수 배관 원통형 탑신", "role": "tower_shaft", "w": 4, "h": 2}, cv.to_image()))

    # 24. wl_tower_base_4w (4x2 = 64x32, tower_base, radial_34, grounded=True)
    cv = Canvas(4, 2, pal)
    for x in range(5, 59):
        dx = x - 31.5
        nx = dx / 26.5
        if abs(nx) > 1.0:
            continue
        u = (nx + 1.0) * 0.5
        sag_b = int(round(8.0 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        y_bot = int(round(22.0 + 9.0 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        for y in range(0, min(32, y_bot + 1)):
            if abs(dx) > 24.5 and y < 12:
                continue
            if y >= y_bot - 2:
                col = asph[1] if y == y_bot else pv[0]
            elif y == y_bot - 5:
                col = ch[6] if ((x // 3) % 2 == 0 and u < 0.78) else sl[1]
            elif (y - sag_b) % 7 == 0:
                col = cn[2] if u < 0.55 else cn[1]
            else:
                col = cn[4] if u < 0.28 else (cn[3] if u < 0.58 else (cn[2] if u < 0.82 else cn[1]))
            cv.px(x, y, col)
    out.append((
        {
            "id": "wl_tower_base_4w",
            "name": "황무지 원통형 방호 콘크리트 탑 기단",
            "role": "tower_base",
            "w": 4,
            "h": 2,
            "projection": "radial_34",
            "minEllipseSagPx": 7,
            "minEllipseRatio": 0.25,
            "grounded": True,
        },
        cv.to_image(),
    ))

    # 25-27. 9-Slice Dark Tarred-Steel Watch-Deck (`deck_9slice` — strong dark contrast vs grey bunker-slab ground!)
    # 25. wl_deck_north (1x1 = 16x16, deck_edge)
    cv = Canvas(1, 1, pal)
    cv.rect(0, 0, 15, 15, asph[2])
    cv.hline(0, 15, 0, sl[5])
    cv.hline(0, 15, 1, ch[5])
    cv.hline(0, 15, 2, asph[0])
    for y in range(3, 16):
        for x in range(16):
            cv.px(x, y, asph[1] if (y == 9 or x == 0) else (sl[2] if (x + y) % 5 == 0 else asph[2]))
    out.append(({"id": "wl_deck_north", "name": "황무지 상층 감시 데크 북측 난간", "role": "deck_edge", "w": 1, "h": 1}, cv.to_image()))

    # 26. wl_deck_south (1x1 = 16x16, mansard_mid: Riveted Gunmetal Parapet + Rusted Steel Fascia)
    cv = Canvas(1, 1, pal)
    for x in range(16):
        cv.px(x, 0, asph[2])
        cv.px(x, 1, sl[5] if (x % 4 != 0) else ch[6])
        cv.px(x, 2, sl[2])
        cv.px(x, 3, ch[6] if ((x // 3) % 2 == 0) else asph[1])
        for y in range(4, 15):
            rib = x % 4
            patch = (x >= 8 and 6 <= y <= 12)
            if patch:
                cv.px(x, y, sl[4] if rib == 1 else (sl[3] if rib == 2 else sl[1]))
            else:
                cv.px(x, y, ch[5] if rib == 1 else (ak[4] if rib == 2 else sl[1]))
        cv.px(x, 15, asph[0])
    out.append(({"id": "wl_deck_south", "name": "황무지 상층 감시 데크 남측 파라펫·처마", "role": "mansard_mid", "w": 1, "h": 1}, cv.to_image()))

    # 27. wl_deck_fill (1x1 = 16x16, deck_fill: Dark Tarred & Riveted Gunmetal Deck Plates)
    cv = Canvas(1, 1, pal)
    for y in range(16):
        for x in range(16):
            joint = (y in (0, 8)) or (x == 0 and y < 8) or (x == 8 and y >= 8)
            rivet = (y in (1, 9)) and (x in (2, 10))
            cv.px(x, y, asph[1] if joint else (sl[4] if rivet else (asph[2] if (x + y) % 6 != 0 else sl[1])))
    out.append(({"id": "wl_deck_fill", "name": "황무지 상층 철판 그레이팅 데크 상판", "role": "deck_fill", "w": 1, "h": 1}, cv.to_image()))

    # 28. wl_crown_rustdome_6w (6x3 = 96x48, crown, projection="radial_34", minEllipseSagPx=10, minEllipseRatio=0.32)
    #     Monumental 3/4 Triangulated Geodesic Salvage Dome + Lit Clerestory Tension Drum + Elliptical Oculus Vent!
    cv = Canvas(6, 3, pal)
    cx_d = 47.5
    rx_drum = 42.5
    rx_dome = 40.5

    # A. 3/4 Cylindrical Riveted Steel Clerestory Drum (`y=24..46`, deep +11px 3/4 elliptical base sag!)
    for x in range(4, 92):
        dx = x - cx_d
        if abs(dx) > rx_drum:
            continue
        nx = dx / rx_drum
        sq = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_drum_top = int(round(23.5 + 8.5 * sq))
        y_drum_bot = int(round(34.0 + 11.5 * sq))
        u = (nx + 1.0) * 0.5
        # Clerestory amber market windows spaced evenly in cylindrical angle, with mullion bars & dark steel bezel!
        phi_deg = math.degrees(math.asin(max(-1.0, min(1.0, nx))))
        w_mod = (phi_deg + 90.0) % 24.0
        in_win = (abs(nx) < 0.80) and (abs(w_mod - 12.0) < 4.2)
        in_win_frame = (abs(nx) < 0.82) and (abs(w_mod - 12.0) < 5.2) and not in_win
        is_mullion = abs(w_mod - 12.0) < 0.75
        for y in range(y_drum_top, min(48, y_drum_bot + 1)):
            if y == y_drum_bot:
                col = asph[0]  # deep roof-seating contact shadow
            elif y >= y_drum_bot - 2:
                # Flared bolted base flange ring
                col = ch[6] if (x % 4 == 1 and u < 0.68) else (sl[4] if u < 0.4 else sl[1])
            elif y <= y_drum_top + 1:
                col = sl[5] if u < 0.5 else sl[2]
            elif (y_drum_top + 3 <= y <= y_drum_bot - 4) and (in_win or in_win_frame):
                if in_win_frame or y in (y_drum_top + 3, y_drum_bot - 4) or is_mullion or y == (y_drum_top + y_drum_bot) // 2:
                    col = sl[1]
                else:
                    col = yl[4] if (u < 0.55 and y == y_drum_top + 4) else (ch[6] if u < 0.68 else ak[4])
            else:
                col = sl[4] if u < 0.26 else (sl[3] if u < 0.56 else (sl[2] if u < 0.80 else sl[1]))
            cv.px(x, y, col)

    # B. True 3D Spherical Triangulated Geodesic Dome (`y=5..33`, crisp 1-2px gunmetal I-beam ribs + rich rust/steel facets!)
    for x in range(6, 90):
        dx = x - cx_d
        if abs(dx) > rx_dome:
            continue
        nx = dx / rx_dome
        sq_x = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_top_d = 5.0 + 19.0 * (1.0 - sq_x)
        y_eq_d = 24.0 + 8.8 * sq_x
        y0_d = max(5, int(math.ceil(y_top_d)))
        y1_d = int(math.floor(y_eq_d))
        for y in range(y0_d, y1_d + 1):
            t_v = max(0.0, min(1.0, (y - y_top_d) / max(1.0, y_eq_d - y_top_d)))
            theta = t_v * (math.pi * 0.5)
            phi = math.asin(max(-1.0, min(1.0, nx)))

            sx_n = math.sin(theta) * math.sin(phi)
            sy_n = -math.cos(theta) * 0.78 + math.sin(theta) * math.cos(phi) * 0.35
            sz_n = math.sin(theta) * math.cos(phi) * 0.85 + math.cos(theta) * 0.48
            ndotl = max(0.0, min(1.0, (-0.56 * sx_n - 0.50 * sy_n + 0.66 * sz_n + 0.22) / 1.18))

            # Crisp 1-2px geodesic triangulated lattice (`f_lat < 0.09`, `d_diag > 0.46`)!
            u_lat = t_v * 3.0
            lat_i = int(math.floor(u_lat))
            f_lat = u_lat - lat_i
            u_lon = (phi / math.pi + 0.5) * 7.0
            f1 = (u_lon + u_lat * 0.65) % 1.0
            f2 = (u_lon - u_lat * 0.65) % 1.0
            is_ring_dark = (lat_i > 0 and f_lat < 0.08) or (t_v > 0.94)
            is_ring_hi = (lat_i > 0 and 0.08 <= f_lat < 0.14 and ndotl > 0.45)
            is_strut_dark = (f1 < 0.06 or f1 > 0.94) or (f2 < 0.06 or f2 > 0.94)
            is_strut_hi = ((0.06 <= f1 < 0.11) or (0.06 <= f2 < 0.11)) and ndotl > 0.48

            tri_a = int(math.floor(u_lon + u_lat * 0.65))
            tri_b = int(math.floor(u_lon - u_lat * 0.65))
            f_hash = _hash2(tri_a + 17, tri_b + lat_i * 7, 91)

            if y == y0_d or abs(dx) >= rx_dome - 1.0:
                col = sl[4] if dx < -8 else (sl[2] if dx < 10 else asph[0])
            elif is_ring_dark or is_strut_dark:
                col = sl[2] if ndotl > 0.68 else sl[1]
            elif is_ring_hi or is_strut_hi:
                col = sl[5] if ndotl > 0.68 else sl[4]
            elif lat_i == 1 and (-0.46 <= nx <= 0.26) and (f_hash % 3 == 0):
                # Curved armored teal-glass skylight facets
                col = gl[4] if ndotl > 0.72 else (te[4] if ndotl > 0.50 else gl[2])
            elif (f_hash % 5) in (0, 1, 2):
                # Rich oxidized copper-rust salvage triangular plates
                col = ch[6] if ndotl > 0.78 else (ch[5] if ndotl > 0.60 else (ak[4] if ndotl > 0.42 else (ch[3] if ndotl > 0.25 else ch[2])))
            else:
                # Weathered gunmetal steel triangular plates
                col = sl[5] if ndotl > 0.76 else (sl[4] if ndotl > 0.56 else (sl[3] if ndotl > 0.38 else (sl[2] if ndotl > 0.22 else sl[1])))
            cv.px(x, y, col)

    # C. 3/4 Elliptical Apex Compression Ring & Recessed Exhaust Louvre (`cx=47.5, y=3..9`) + Off-center Comm Mast
    for y in range(3, 10):
        for x in range(35, 61):
            ex = (x - cx_d) / 11.5
            ey = (y - 6.0) / 3.2
            r2 = ex * ex + ey * ey
            if r2 <= 1.0:
                if r2 >= 0.52:
                    col = sl[6] if (x < 48 and y <= 6) else (ch[5] if y == 8 else sl[3])
                else:
                    col = asph[0] if y in (5, 6) else sl[1]
                cv.px(x, y, col)
    # Rugged off-center anemometer / salvage comm whip (NOT a centered church cross!)
    cv.vline(56, 0, 5, sl[4])
    cv.px(55, 1, ch[6])
    cv.px(57, 1, sl[5])
    out.append((
        {
            "id": "wl_crown_rustdome_6w",
            "name": "황무지 녹슨 지오데식 채광 돔·클레어스토리 크라운 6x3",
            "role": "crown",
            "w": 6,
            "h": 3,
            "projection": "radial_34",
            "minEllipseSagPx": 9,
            "minEllipseRatio": 0.28,
        },
        cv.to_image(),
    ))

    return out


# ---------------------------------------------------------------------------
# 5 Multi-Topology Wasteland Ruins Compounds
# ---------------------------------------------------------------------------


def build_compounds() -> list[dict[str, Any]]:
    return [
        # 1. wl-bgen-scrap-warlord-citadel (courtyard_u, XL 16x11 = 176 cells)
        {
            "id": "wl-bgen-scrap-warlord-citadel",
            "name": "황무지 고철 워로드 요새",
            "topology": "courtyard_u",
            "tier": "xlarge",
            "w": 16,
            "h": 11,
            "door": {"dx": 7, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 7, "dy": 5, "w": 2, "h": 1},
            "labels": {
                "ko": "워로드 고철요새",
                "en": "WARLORD CITADEL",
                "ja": "鉄屑ウォーロード砦",
                "zh": "废铁军阀要塞",
            },
            "passableCells": [
                [4, 8], [11, 8],
                [4, 9], [11, 9],
                [4, 10], [5, 10], [6, 10], [7, 10], [8, 10], [9, 10], [10, 10], [11, 10],
            ],
            "tags": ["wasteland-ruins", "citadel", "fortress", "warlord", "courtyard"],
            "description": "적녹·청색 폐컨테이너와 골함석 장갑 방벽이 ㄷ자 중정을 이루고 철조망 방폭 정문과 쌍열 디젤 배기 연통이 솟은 워로드 요새",
            "stamps": [
                # North Command Block (x=0..15, y=1..7) + P9 Twin Diesel Smokestacks (y=0..1)
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 16, "left": "wl_roof_iron_l", "mids": ["wl_roof_iron_mA", "wl_roof_iron_mB"], "right": "wl_roof_iron_r"},
                {"part": "wl_chimney_exhaust_2w", "x": 3, "y": 0},
                {"part": "wl_chimney_exhaust_2w", "x": 11, "y": 0},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 16, "left": "wl_wall_bunker2f_l", "mids": ["wl_wall_bunker2f_mA"], "right": "wl_wall_bunker2f_r"},
                {"part": "wl_win_slit_grille", "x": 4, "y": 4},
                {"part": "wl_win_slit_grille", "x": 11, "y": 4},
                {"macro": "wall_span", "x": 0, "y": 6, "w": 16, "left": "wl_wall_scrap1f_l", "mids": ["wl_wall_scrap1f_mA", "wl_wall_scrap1f_mB"], "right": "wl_wall_scrap1f_r"},
                {"part": "wl_portal_blast_gate_4w", "x": 6, "y": 5},
                {"part": "wl_terrace_ramp_6w", "x": 5, "y": 8},
                # Projecting West & East Shipping-Container Bastion Wings (x=0..3 and x=12..15, y=4..10 -> ㄷ Courtyard!)
                {"macro": "ridge_span", "x": 0, "y": 4, "w": 4, "left": "wl_roof_iron_l", "mids": ["wl_roof_iron_mA"], "right": "wl_roof_iron_r"},
                {"macro": "wall_span", "x": 0, "y": 7, "w": 4, "left": "wl_wall_bunker2f_l", "mids": ["wl_wall_bunker2f_mA"], "right": "wl_wall_bunker2f_mA"},
                {"part": "wl_win_slit_grille", "x": 1, "y": 7},
                {"macro": "wall_span", "x": 0, "y": 9, "w": 4, "left": "wl_wall_scrap1f_l", "mids": ["wl_wall_scrap1f_mB", "wl_wall_scrap1f_mA"], "right": "wl_wall_scrap1f_r"},
                {"macro": "ridge_span", "x": 12, "y": 4, "w": 4, "left": "wl_roof_iron_l", "mids": ["wl_roof_iron_mA"], "right": "wl_roof_iron_r"},
                {"macro": "wall_span", "x": 12, "y": 7, "w": 4, "left": "wl_wall_bunker2f_mA", "mids": ["wl_wall_bunker2f_mA"], "right": "wl_wall_bunker2f_r"},
                {"part": "wl_win_slit_grille", "x": 14, "y": 7},
                {"macro": "wall_span", "x": 12, "y": 9, "w": 4, "left": "wl_wall_scrap1f_l", "mids": ["wl_wall_scrap1f_mA", "wl_wall_scrap1f_mB"], "right": "wl_wall_scrap1f_r"},
            ],
        },
        # 2. wl-bgen-overpass-skybridge-shanty (skybridge_twin, L 14x10 = 140 cells)
        {
            "id": "wl-bgen-overpass-skybridge-shanty",
            "name": "붕괴 고가도로 스카이브리지 정착촌",
            "topology": "skybridge_twin",
            "tier": "large",
            "w": 14,
            "h": 10,
            "door": {"dx": 10, "dy": 9, "w": 2, "h": 1},
            "signSlot": {"dx": 10, "dy": 7, "w": 2, "h": 1},
            "labels": {
                "ko": "폐고가 정착촌",
                "en": "OVERPASS SHANTY",
                "ja": "崩落高架集落",
                "zh": "断桥天桥聚落",
            },
            "passableCells": [
                [5, 7], [6, 7], [7, 7], [8, 7],
                [5, 8], [6, 8], [7, 8], [8, 8],
                [5, 9], [6, 9], [7, 9], [8, 9],
            ],
            "tags": ["wasteland-ruins", "overpass", "skybridge", "shanty", "settlement"],
            "description": "1층 폐고속도로 통로가 중앙을 관통하고 2층 철골 트러스 컨테이너 브리지가 양측 콘크리트 교각 타워를 잇는 정착촌",
            "stamps": [
                # West Overpass Shanty Tower (x=0..4)
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 5, "left": "wl_roof_iron_l", "mids": ["wl_roof_iron_mB"], "right": "wl_roof_iron_r"},
                {"part": "wl_chimney_exhaust_2w", "x": 1, "y": 0},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 5, "left": "wl_wall_bunker2f_l", "mids": ["wl_wall_bunker2f_mA"], "right": "wl_wall_bunker2f_r"},
                {"part": "wl_win_slit_grille", "x": 2, "y": 4},
                {"macro": "wall_span", "x": 0, "y": 6, "w": 5, "left": "wl_wall_bunker2f_l", "mids": ["wl_wall_bunker2f_mA"], "right": "wl_wall_bunker2f_r"},
                {"part": "wl_win_slit_grille", "x": 1, "y": 6},
                {"part": "wl_win_slit_grille", "x": 3, "y": 6},
                {"macro": "wall_span", "x": 0, "y": 8, "w": 5, "left": "wl_wall_scrap1f_l", "mids": ["wl_wall_scrap1f_mB", "wl_wall_scrap1f_mA", "wl_wall_scrap1f_mB"], "right": "wl_wall_scrap1f_r"},
                # East Overpass Shanty Tower (x=9..13)
                {"macro": "ridge_span", "x": 9, "y": 1, "w": 5, "left": "wl_roof_iron_l", "mids": ["wl_roof_iron_mA"], "right": "wl_roof_iron_r"},
                {"macro": "wall_span", "x": 9, "y": 4, "w": 5, "left": "wl_wall_bunker2f_l", "mids": ["wl_wall_bunker2f_mA"], "right": "wl_wall_bunker2f_r"},
                {"part": "wl_win_slit_grille", "x": 11, "y": 4},
                {"macro": "wall_span", "x": 9, "y": 6, "w": 5, "left": "wl_wall_bunker2f_l", "mids": ["wl_wall_bunker2f_mA"], "right": "wl_wall_bunker2f_r"},
                {"part": "wl_wall_scrap1f_r", "x": 13, "y": 8},
                {"part": "wl_portal_blast_gate_4w", "x": 9, "y": 7},
                # 2F Steel-Truss Shipping-Container Skybridge (x=5..8, y=4..6)
                {"part": "wl_skybridge_truss_4w", "x": 5, "y": 4},
            ],
        },
        # 3. wl-bgen-rustdome-bazaar-arcade (arcade_hall, L 12x9 = 108 cells — 3/4 Iron Hip Roof + 6x3 Geodesic Rustdome!)
        {
            "id": "wl-bgen-rustdome-bazaar-arcade",
            "name": "녹슨 돔 교역소 장터 아케이드",
            "topology": "arcade_hall",
            "tier": "large",
            "w": 12,
            "h": 9,
            "door": {"dx": 5, "dy": 8, "w": 2, "h": 1},
            "signSlot": {"dx": 5, "dy": 6, "w": 2, "h": 1},
            "labels": {
                "ko": "녹슨돔 교역장터",
                "en": "RUSTDOME BAZAAR",
                "ja": "錆ドーム交易市場",
                "zh": "锈穹顶集市",
            },
            "passableCells": [
                [0, 0], [1, 0], [2, 0], [9, 0], [10, 0], [11, 0],
                [1, 8], [2, 8], [9, 8], [10, 8],
            ],
            "tags": ["wasteland-ruins", "bazaar", "market", "arcade", "rustdome"],
            "description": "1층 군용 캔버스 천막과 철기둥 개방 장터 아케이드 위로 3/4 골함석 우진각 지붕과 채광창 클레어스토리 지오데식 대형 돔이 얹힌 교역소",
            "stamps": [
                # Contrasting 3/4 Corrugated Gunmetal & Rust Hip Roof (`x=0..11, y=1..3`) with skylights cleanly flanking the central `x=3..8` dome!
                {
                    "macro": "ridge_span",
                    "x": 0,
                    "y": 1,
                    "w": 12,
                    "left": "wl_roof_iron_l",
                    "mids": [
                        "wl_roof_iron_mB",
                        "wl_roof_iron_mA",
                        "wl_roof_iron_mA",
                        "wl_roof_iron_mA",
                        "wl_roof_iron_mA",
                        "wl_roof_iron_mA",
                        "wl_roof_iron_mA",
                        "wl_roof_iron_mB",
                    ],
                    "right": "wl_roof_iron_r",
                },
                {"part": "wl_crown_rustdome_6w", "x": 3, "y": 0},
                # 2F Bunker Gallery Wall (x=0..11, y=4..5)
                {"macro": "wall_span", "x": 0, "y": 4, "w": 12, "left": "wl_wall_bunker2f_l", "mids": ["wl_wall_bunker2f_mA"], "right": "wl_wall_bunker2f_r"},
                {"part": "wl_win_slit_grille", "x": 2, "y": 4},
                {"part": "wl_win_slit_grille", "x": 9, "y": 4},
                # 1F Open Canvas Bazaar Arcades flanking Central Gate (y=6..8)
                {"part": "wl_arcade_bazaar_4w", "x": 0, "y": 6},
                {"part": "wl_portal_garage_canopy_4w", "x": 4, "y": 6},
                {"part": "wl_arcade_bazaar_4w", "x": 8, "y": 6},
            ],
        },
        # 4. wl-bgen-water-purifier-watchkeep (asymmetric_tower_l, L 12x10 = 120 cells)
        {
            "id": "wl-bgen-water-purifier-watchkeep",
            "name": "오아시스 정수탑 요새",
            "topology": "asymmetric_tower_l",
            "tier": "large",
            "w": 12,
            "h": 10,
            "door": {"dx": 3, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 5, "w": 2, "h": 1},
            "labels": {
                "ko": "오아시스 정수탑",
                "en": "WATER PURIFIER KEEP",
                "ja": "浄水塔砦",
                "zh": "绿洲净水塔堡",
            },
            "passableCells": [
                [0, 8], [0, 9], [7, 8], [7, 9],
                [2, 8], [3, 8], [4, 8], [5, 8],
                [2, 9], [3, 9], [4, 9], [5, 9],
            ],
            "tags": ["wasteland-ruins", "water-tower", "purifier", "oasis", "keep"],
            "description": "3/4 리벳 철제 급수탑과 고압 정수 배관 탑신이 우측 전면에 우뚝 서고 좌측 펌프 기관동과 철판 경사로가 결합된 정수탑 요새",
            "stamps": [
                # West Pump-Engine Hall (x=0..8, y=1..7)
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 9, "left": "wl_roof_iron_l", "mids": ["wl_roof_iron_mA", "wl_roof_iron_mB"], "right": "wl_roof_iron_r"},
                {"part": "wl_chimney_exhaust_2w", "x": 1, "y": 0},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 9, "left": "wl_wall_bunker2f_l", "mids": ["wl_wall_bunker2f_mA"], "right": "wl_wall_bunker2f_mA"},
                {"part": "wl_win_slit_grille", "x": 1, "y": 4},
                {"part": "wl_win_slit_grille", "x": 6, "y": 4},
                {"macro": "wall_span", "x": 0, "y": 6, "w": 9, "left": "wl_wall_scrap1f_l", "mids": ["wl_wall_scrap1f_mB", "wl_wall_scrap1f_mA"], "right": "wl_wall_scrap1f_mB"},
                {"part": "wl_portal_blast_gate_4w", "x": 2, "y": 5},
                {"part": "wl_terrace_ramp_6w", "x": 1, "y": 8},
                # Forward-Projecting Cylindrical Riveted Water-Purifier Tower (x=8..11, y=0..9)
                {"part": "wl_tower_base_4w", "x": 8, "y": 8},
                {"part": "wl_tower_shaft_4w", "x": 8, "y": 6},
                {"part": "wl_tower_shaft_4w", "x": 8, "y": 4},
                {"part": "wl_tower_watertank_4w", "x": 8, "y": 0},
            ],
        },
        # 5. wl-bgen-convoy-garage-depot (canopy_annex, L 14x10 = 140 cells)
        {
            "id": "wl-bgen-convoy-garage-depot",
            "name": "장갑 수송단 정비창 본부",
            "topology": "canopy_annex",
            "tier": "large",
            "w": 14,
            "h": 10,
            "door": {"dx": 6, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 6, "dy": 5, "w": 2, "h": 1},
            "labels": {
                "ko": "수송단 정비창",
                "en": "CONVOY GARAGE DEPOT",
                "ja": "装甲輸送団整備廠",
                "zh": "装甲车队维修厂",
            },
            "passableCells": [
                [0, 8], [1, 8], [2, 8], [3, 8], [10, 8], [11, 8], [12, 8], [13, 8],
                [0, 9], [1, 9], [2, 9], [3, 9], [10, 9], [11, 9], [12, 9], [13, 9],
                [5, 8], [6, 8], [7, 8], [8, 8], [5, 9], [6, 9], [7, 9], [8, 9],
            ],
            "tags": ["wasteland-ruins", "garage", "depot", "convoy", "canopy"],
            "description": "호이스트 철골 트러스 정비 캐노피와 전고 H빔 통기둥, 다이아몬드 철판 경사로가 남향으로 돌출된 장갑 수송단 정비창 본부",
            "stamps": [
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 14, "left": "wl_roof_iron_l", "mids": ["wl_roof_iron_mA", "wl_roof_iron_mB"], "right": "wl_roof_iron_r"},
                {"part": "wl_chimney_exhaust_2w", "x": 2, "y": 0},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 14, "left": "wl_wall_bunker2f_l", "mids": ["wl_wall_bunker2f_mA"], "right": "wl_wall_bunker2f_r"},
                {"part": "wl_win_slit_grille", "x": 2, "y": 4},
                {"part": "wl_win_slit_grille", "x": 11, "y": 4},
                {"macro": "wall_span", "x": 0, "y": 6, "w": 14, "left": "wl_wall_scrap1f_l", "mids": ["wl_wall_scrap1f_mB", "wl_wall_scrap1f_mA"], "right": "wl_wall_scrap1f_r"},
                # Projecting Steel-Truss Maintenance Canopy + H-Beam Columns + Steel Ramp
                {"macro": "gable_wing", "x": 5, "y": 1, "valley": "wl_gable_valley_4w", "slopeRows": 0, "front": "wl_gable_front_4w"},
                {"part": "wl_portal_garage_canopy_4w", "x": 5, "y": 5},
                {"part": "wl_terrace_ramp_6w", "x": 4, "y": 8},
                {"part": "wl_porch_col_hbeam_3h", "x": 5, "y": 5},
                {"part": "wl_porch_col_hbeam_3h", "x": 8, "y": 5},
            ],
        },
    ]


def main() -> None:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)
    built = build_parts(pal)
    parts_manifest: list[dict[str, Any]] = []
    for pdef, im in built:
        pid = str(pdef["id"])
        png_path = PARTS_DIR / f"{pid}.png"
        im.save(png_path, format="PNG", optimize=True)
        rep = verify_part_image(png_path, pal)
        if not rep.ok:
            raise RuntimeError(f"Part {pid} failed palette/contour verification: {rep.errors}")
        entry = dict(pdef)
        entry["file"] = f"{pid}.png"
        parts_manifest.append(entry)

    kit_doc = {
        "kitId": "wasteland-ruins-bgen-v1",
        "title": "황무지 폐허(wasteland_ruins) 조립형 중·대형(L·XL) 건축 키트 v1",
        "summary": "폐컨테이너·골함석·철골 트러스·리벳 급수탑 모듈 28종 + 5대 황무지 생존 요새 랜드마크",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": PALETTE_REL,
        "partsDir": "parts",
        "assembledDir": "assembled",
        "tags": ["wasteland-ruins", "post-apoc", "scrap", "bunker", "buildings", "modular", "3/4", "building-gen"],
        "parts": parts_manifest,
        "compounds": build_compounds(),
    }
    kit_path = OUT_ROOT / "kit.json"
    kit_path.write_text(json.dumps(kit_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[w6_wasteland_bgen] generated {len(parts_manifest)} parts & {len(kit_doc['compounds'])} compounds -> {kit_path}")


if __name__ == "__main__":
    main()
