#!/usr/bin/env python3
"""Deterministic Tile-Modular Cyberpunk Building Assembler & 42 VQA-Verified 3/4 Building Recipes.

Assembles cp-v1-bld-01 .. cp-v1-bld-42 from the 34 modular pieces in tiledata/cyberpunk-ogv2-v1/modular/,
verifies strict fable-city palette / binary alpha / zero pure-black + polygon geometry invariants on all 42,
and renders:
  - /tmp/cp_v1_42blds_preview.png (7x6 wide grid showcase)
  - /tmp/cp_audit_q1.png .. /tmp/cp_audit_q4.png (4x VQA quadrant sheets)
"""
from __future__ import annotations

from dataclasses import dataclass, field
import os
import sys
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from common import (  # noqa: E402
    ALLOWED_RGB,
    INV_RAMP,
    MODULAR_DIR,
    R,
    RAMPS,
    RGBA,
    Canvas,
    darken_px,
    smooth_radiosity_image,
    verify_sprite,
)
from gen_roofs import (  # noqa: E402
    ParapetTheme,
    _draw_north_parapet,
    _draw_south_cornice,
    _stamp_helipad_markings,
    _themes,
    deck_pixel,
)

T = 16
ROOF_THEME_MAP: dict[str, ParapetTheme] = {
    th.stem.replace("cp-v1-roof-", ""): th for th in _themes()
}
ROOF_THEME_MAP["tar-warm"] = ParapetTheme(
    stem="cp-v1-roof-tar-warm",
    kind="tar",
    seed=117,
    parapet=(R("kuro", 0), R("earth", 1), R("earth", 2), R("warm_sandstone", 3), R("warm_sandstone", 4), R("warm_sandstone", 5)),
    accent_hi=R("brass_gold", 5),
    accent_lo=R("earth", 3),
)
ROOF_THEME_MAP["tin-verdigris"] = ParapetTheme(
    stem="cp-v1-roof-tin-verdigris",
    kind="tin",
    seed=319,
    parapet=(R("darkwood", 0), R("rooftile", 1), R("copper_patina", 2), R("rooftile", 3), R("rooftile", 4), R("rooftile", 5)),
    accent_hi=R("copper_patina", 5),
    accent_lo=R("rooftile", 3),
)
ROOF_THEME_MAP["mansard-burgundy"] = ParapetTheme(
    stem="cp-v1-roof-mansard-burgundy",
    kind="mansard",
    seed=619,
    parapet=(R("kuro", 0), R("maple", 1), R("maple", 2), R("maple", 3), R("maple", 5), R("maple", 6)),
    accent_hi=R("brass_gold", 5),
    accent_lo=R("orange", 4),
)


def _load_crop_grid(stem: str) -> list[list[Image.Image]]:
    im = Image.open(MODULAR_DIR / f"{stem}.png").convert("RGBA")
    cols, rows = im.width // T, im.height // T
    return [
        [im.crop((cx * T, ry * T, (cx + 1) * T, (ry + 1) * T)) for cx in range(cols)]
        for ry in range(rows)
    ]


def _make_stair_bulkhead() -> Image.Image:
    """Compact 24x22 3/4 rooftop stair-access bulkhead box (inspired by mc-bld-kr-cafe & mc-bld-kr-cinema!)."""
    cv = Canvas(24, 22)
    # 3/4 overhanging concrete/steel mini-roof slab (x=1..20, y=1..6)
    cv.hline(2, 19, 1, R("kuro", 0))
    for y in range(2, 6):
        cv.set(1, y, R("kuro", 0))
        cv.set(20, y, R("kuro", 0))
        for x in range(2, 20):
            if y in (2, 3):
                cv.set(x, y, R("concrete", 5 if x < 13 else 4))
            elif y == 4:
                cv.set(x, y, R("steel", 4))
            else:
                cv.set(x, y, R("kuro", 0))

    # Front & right 3/4 bulkhead wall + steel access door + louver + cast deck shadow (y=6..20)
    for y in range(6, 20):
        cv.set(2, y, R("kuro", 0))
        cv.set(19, y, R("kuro", 0))
        for x in range(3, 19):
            if y == 19:
                cv.set(x, y, R("kuro", 0))
            elif x >= 16:
                # Shaded right 3/4 side wall of bulkhead
                cv.set(x, y, R("kawara", 2 if x == 16 else 1))
            elif x == 15:
                cv.set(x, y, R("concrete", 4))
            elif 9 <= x <= 13 and 8 <= y <= 18:
                # Steel rooftop access door with handle & amber status lamp
                if x in (9, 13) or y == 8:
                    cv.set(x, y, R("kuro", 1))
                elif x == 12 and y == 13:
                    cv.set(x, y, R("yellow", 5))
                else:
                    cv.set(x, y, R("steel", 3 if x < 12 else 2))
            elif 4 <= x <= 7 and y in (9, 11, 13):
                cv.set(x, y, R("kuro", 1))
            else:
                cv.set(x, y, R("pavement", 4 if y < 12 else 3))
        # 3px right cast shadow onto recessed rooftop deck
        if y >= 8:
            for sx in (20, 21, 22):
                cv.set(sx, y, R("kuro", 0 if sx == 20 else 1))
    cv.hline(3, 21, 20, R("kuro", 0))
    return cv.im


def _recolor_image(im: Image.Image, ramp_map: dict[str, str]) -> Image.Image:
    out = im.copy()
    px = out.load()
    assert px is not None
    w, h = out.size
    for y in range(h):
        for x in range(w):
            c = px[x, y]
            if c[3] == 0:
                continue
            hit = INV_RAMP.get(c[:3])
            if hit and hit[0] in ramp_map:
                tgt = ramp_map[hit[0]]
                px[x, y] = R(tgt, min(len(RAMPS[tgt]) - 1, hit[1]))
    return out


def _recolor_grid(grid: list[list[Image.Image]], ramp_map: dict[str, str]) -> list[list[Image.Image]]:
    return [[_recolor_image(cell, ramp_map) for cell in row] for row in grid]


class CPModularBank:
    def __init__(self) -> None:
        self.walls = {
            k: _load_crop_grid(f"cp-v1-wall-{k}")
            for k in (
                "brutalist-concrete",
                "megacorp-curtainwall",
                "kowloon-shanty",
                "dark-polymer",
                "neon-atrium",
            )
        }
        self.walls["brutalist-sandstone"] = _recolor_grid(
            self.walls["brutalist-concrete"],
            {"concrete": "warm_sandstone", "pavement": "earth", "sconcrete": "warm_sandstone"},
        )
        self.walls["brutalist-petrol"] = _recolor_grid(
            self.walls["brutalist-concrete"],
            {"concrete": "petrol_slate", "pavement": "stone", "sconcrete": "petrol_slate"},
        )
        self.walls["brutalist-olive"] = _recolor_grid(
            self.walls["brutalist-concrete"],
            {"concrete": "olive_hull", "pavement": "moss", "sconcrete": "olive_hull"},
        )
        self.walls["kowloon-terracotta"] = _recolor_grid(
            self.walls["kowloon-shanty"],
            {"ibushi": "brick", "stone": "warm_sandstone", "pavement": "earth"},
        )
        self.walls["kowloon-copper"] = _recolor_grid(
            self.walls["kowloon-shanty"],
            {"brick": "copper_patina", "ibushi": "rooftile", "cha": "brass_gold"},
        )
        self.walls["polymer-charcoal"] = _recolor_grid(
            self.walls["dark-polymer"],
            {"asphalt": "charcoal_brass", "tarmac": "charcoal_brass", "kawara": "brass_gold", "vsteel": "brass_gold"},
        )
        self.walls["curtain-cobalt"] = _recolor_grid(
            self.walls["megacorp-curtainwall"],
            {"vglass": "blue", "teal": "cyan", "vsteel": "coolwhite"},
        )
        self.cable_band = _load_crop_grid("cp-v1-band-cable-fascia")[0]
        self.parapet = _load_crop_grid("cp-v1-parapet-tech-rail")[0]
        self.roofs = {
            k: _load_crop_grid(f"cp-v1-roof-{k}")
            for k in (
                "tar-gravel",
                "solar-grid",
                "kowloon-tin",
                "corp-helideck",
                "copper-cooling",
                "cyber-mansard",
                "atrium-vault",
            )
        }
        self.roofs["tar-warm"] = _recolor_grid(
            self.roofs["tar-gravel"],
            {"asphalt": "charcoal_brass", "tarmac": "warm_sandstone", "concrete": "warm_sandstone", "pavement": "earth"},
        )
        self.roofs["tin-verdigris"] = _recolor_grid(
            self.roofs["kowloon-tin"],
            {"ibushi": "rooftile", "kawara": "petrol_slate", "stone": "warm_sandstone"},
        )
        self.roofs["mansard-burgundy"] = _recolor_grid(
            self.roofs["cyber-mansard"],
            {"kawara": "maple", "asphalt": "charcoal_brass", "teal": "yellow"},
        )
        self.stamps = {
            k: Image.open(MODULAR_DIR / f"cp-v1-{k}.png").convert("RGBA")
            for k in (
                "win-corp-ribbon",
                "win-kowloon-cage",
                "win-holo-roundel",
                "win-vent-casement",
                "bay-ripperdoc",
                "bay-ramen-bar",
                "bay-cyber-tech",
                "bay-konbini",
                "door-corp-sliding",
                "door-club-neon",
                "door-alley-shutter",
                "door-atrium-glass",
                "sign-fascia-cyan",
                "sign-fascia-pink",
                "sign-blade-vertical",
                "wall-ac-cluster",
                "roof-hvac-chiller",
                "roof-water-tank",
                "roof-holo-antenna",
                "roof-billboard-frame",
            )
        }
        self.fascia_variants: dict[str, tuple[Image.Image, str]] = {
            "pink":   (self.stamps["sign-fascia-pink"], "pink"),
            "cyan":   (self.stamps["sign-fascia-cyan"], "cyan"),
            "lime":   (_recolor_image(self.stamps["sign-fascia-cyan"], {"cyan": "cyberlime", "holoblue": "midori", "crimson": "moss"}), "lime"),
            "cobalt": (_recolor_image(self.stamps["sign-fascia-cyan"], {"cyan": "cream", "holoblue": "blue", "crimson": "navy"}), "cobalt"),
            "amber":  (_recolor_image(self.stamps["sign-fascia-pink"], {"magenta": "yellow", "crimson": "orange"}), "amber"),
            "red":    (_recolor_image(self.stamps["sign-fascia-pink"], {"magenta": "cream", "crimson": "red"}), "red"),
            "coral":  (_recolor_image(self.stamps["sign-fascia-pink"], {"magenta": "sakura_coral", "crimson": "ultraviolet"}), "coral"),
        }
        sbr = self.stamps["sign-blade-vertical"].transpose(Image.FLIP_LEFT_RIGHT)
        sbr_px = sbr.load()
        assert sbr_px is not None
        for yy in range(5, 27):
            for xx in range(3, 10):
                sbr_px[xx, yy] = R("crimson", 0)
        mini_neon_r = [
            ("..#..", "#####", "....#", "..##.", "#.#.#", "..#.."),
            ("...#.", "#####", "..##.", ".#.#.", "#..#.", "..##."),
            ("##...", "..#.#", "....#", "...#.", ".###.", "##..."),
        ]
        for idx_g, rows in enumerate(mini_neon_r):
            gy0 = 6 + idx_g * 7
            for ry, row in enumerate(rows):
                for rx, bit in enumerate(row):
                    if bit == "#":
                        sbr_px[4 + rx, gy0 + ry] = R("magenta", 7 if ry < 4 else 6)
        self.sign_blade_right = sbr
        self.blade_left_variants: dict[str, tuple[Image.Image, str]] = {
            "pink":   (self.stamps["sign-blade-vertical"], "pink"),
            "cyan":   (_recolor_image(self.stamps["sign-blade-vertical"], {"magenta": "cyan", "crimson": "navy"}), "cyan"),
            "lime":   (_recolor_image(self.stamps["sign-blade-vertical"], {"magenta": "cyberlime", "crimson": "moss"}), "lime"),
            "amber":  (_recolor_image(self.stamps["sign-blade-vertical"], {"magenta": "yellow", "crimson": "red"}), "amber"),
            "cobalt": (_recolor_image(self.stamps["sign-blade-vertical"], {"magenta": "blue", "crimson": "navy"}), "cobalt"),
            "violet": (_recolor_image(self.stamps["sign-blade-vertical"], {"magenta": "ultraviolet", "crimson": "ink"}), "violet"),
        }
        self.blade_right_variants: dict[str, tuple[Image.Image, str]] = {
            "pink":   (sbr, "pink"),
            "cyan":   (_recolor_image(sbr, {"magenta": "cyan", "crimson": "navy"}), "cyan"),
            "lime":   (_recolor_image(sbr, {"magenta": "cyberlime", "crimson": "moss"}), "lime"),
            "amber":  (_recolor_image(sbr, {"magenta": "yellow", "crimson": "red"}), "amber"),
            "cobalt": (_recolor_image(sbr, {"magenta": "blue", "crimson": "navy"}), "cobalt"),
            "violet": (_recolor_image(sbr, {"magenta": "ultraviolet", "crimson": "ink"}), "violet"),
        }
        self.stair_bulkhead = _make_stair_bulkhead()


@dataclass(frozen=True)
class AddonPlacement:
    stamp: str  # stamp key, "sign-blade-right", or "roof-stair-bulkhead"
    dx: int
    dy: int
    px_offset_x: int = 0
    px_offset_y: int = 0


@dataclass(frozen=True)
class BuildingRecipe:
    id: str
    ko: str
    desc: str
    tags: list[str]
    # Shapes:
    #   rect | crown | rowhouse_2 | rowhouse_3 | L_left | L_right | T_center | U_court
    #   | setback_tower | corner_penthouse | helideck_precinct | conservatory | conservatory_T
    shape: str
    w: int
    h: int
    wall: str
    roof: str
    roof_h: int = 3
    wing_w: int = 3
    setback_x: int = 1
    podium_wall_h: int = 3
    belt_y: int | None = None
    wall_top: str | None = None
    unit_walls: tuple[str, ...] = ()
    unit_roofs: tuple[str, ...] = ()
    unit_widths: tuple[int, ...] = ()
    unit_top_offsets: tuple[int, ...] = ()
    post_cols: tuple[int, ...] = ()
    left_penthouse: bool = False
    right_penthouse: bool = False
    door_stamp: str = "door-alley-shutter"
    door_dx: int = 1
    door_dy: int | None = None
    addons: list[AddonPlacement] = field(default_factory=list)


@dataclass
class AssembledBuilding:
    recipe: BuildingRecipe
    image: Image.Image
    door_dx: int
    door_dy: int
    door_w: int
    outside_cells: set[tuple[int, int]]
    overhead_rows: set[int]


def _paste(canvas: Image.Image, tile: Image.Image, gx: int, gy: int) -> None:
    if gx < 0 or gy < 0 or (gx + 1) * T > canvas.width or (gy + 1) * T > canvas.height:
        return
    reg = canvas.crop((gx * T, gy * T, (gx + 1) * T, (gy + 1) * T))
    reg.alpha_composite(tile)
    canvas.paste(reg, (gx * T, gy * T))


def _paste_stamp_px(canvas: Image.Image, stamp_im: Image.Image, px: int, py: int) -> None:
    sw, sh = stamp_im.size
    x0, y0 = max(0, px), max(0, py)
    x1, y1 = min(canvas.width, px + sw), min(canvas.height, py + sh)
    if x1 <= x0 or y1 <= y0:
        return
    sub = stamp_im.crop((x0 - px, y0 - py, x1 - px, y1 - py))
    reg = canvas.crop((x0, y0, x1, y1))
    reg.alpha_composite(sub)
    canvas.paste(reg, (x0, y0))


def _paint_wall_box(
    canvas: Image.Image,
    bank: CPModularBank,
    wall_key: str,
    x0: int,
    y0: int,
    bw: int,
    bh: int,
    *,
    belt_rel_y: int | None = None,
    top_wall_key: str | None = None,
    post_cols: tuple[int, ...] = (),
    left_outer_corner: bool = True,
    right_outer_corner: bool = True,
) -> None:
    for ry in range(bh):
        cur_key = top_wall_key if (top_wall_key and belt_rel_y is not None and ry < belt_rel_y) else wall_key
        wgrid = bank.walls[cur_key]
        if belt_rel_y is not None and ry == belt_rel_y:
            for rx in range(bw):
                bc = 0 if (rx == 0 and left_outer_corner) else (2 if (rx == bw - 1 and right_outer_corner) else 1)
                _paste(canvas, bank.cable_band[bc], x0 + rx, y0 + ry)
            continue
        if cur_key == "neon-atrium":
            wrow = 0 if ry < bh - 1 else 1
        else:
            wrow = 0 if ry == 0 else (2 if ry == bh - 1 else 1)
        for rx in range(bw):
            if rx == 0 and left_outer_corner:
                wcol = 0
            elif rx == bw - 1 and right_outer_corner:
                wcol = 3
            elif rx in post_cols:
                wcol = 2
            else:
                wcol = 1
            _paste(canvas, wgrid[wrow][wcol], x0 + rx, y0 + ry)


def _paint_rooftop_box(
    canvas: Image.Image,
    bank: CPModularBank,
    roof_key: str,
    x0: int,
    y0: int,
    rw: int,
    rh: int,
    *,
    front_crown: bool = False,
) -> None:
    """Paint a TRUE 3/4 recessed rooftop deck + parapet collar across [x0..x0+rw-1, y0..y0+rh-1]."""
    rgrid = bank.roofs[roof_key]
    if roof_key == "atrium-vault":
        for ry in range(rh):
            rrow = 0 if ry == 0 else (2 if ry == rh - 1 else 1)
            for rx in range(rw):
                rcol = 0 if rx == 0 else (2 if rx == rw - 1 else 1)
                _paste(canvas, rgrid[rrow][rcol], x0 + rx, y0 + ry)
        return

    # For corp-helideck on wider roofs (rw != 3), paint clean dark polymer deck + perimeter parapet,
    # then stamp ONE centered octagonal H-pad so 'H' never repeats across middle columns!
    th = ROOF_THEME_MAP[roof_key]
    cv = Canvas(rw * T, rh * T)
    for py in range(8, rh * T - 6):
        for px in range(0, rw * T):
            cv.set(px, py, deck_pixel(px, py, th))

    if roof_key == "corp-helideck":
        _stamp_helipad_markings(
            cv,
            (rw * T) // 2,
            (rh * T) // 2,
            rx=min(16, max(10, rw * T // 4)),
            ry=min(10, max(7, rh * T // 4)),
        )

    _draw_north_parapet(cv, 0, rw * T - 1, th, left_cap=True, right_cap=True)
    # West & East parapets
    p = th.parapet
    y_side_bot = (rh * T - 13) if th.kind == "mansard" else (rh * T - 7)
    for py in range(4, y_side_bot + 1):
        joint = (py % 8 == 0)
        cv.set(0, py, p[0])
        cv.set(1, py, p[4] if joint else p[5])
        cv.set(2, py, p[3] if joint else p[4])
        cv.set(3, py, p[2])
        if py >= 9:
            cv.set(4, py, p[0] if py % 2 == 0 else p[1])
            cv.set(rw * T - 5, py, p[1])
        cv.set(rw * T - 4, py, p[4] if not joint else p[3])
        cv.set(rw * T - 3, py, p[3] if not joint else p[2])
        cv.set(rw * T - 2, py, p[1])
        cv.set(rw * T - 1, py, p[0])

    # South overhanging cornice / mansard skirt shifted to rh * T
    south_strip = Canvas(rw * T, 48)
    for py in range(32, 48):
        for px in range(rw * T):
            south_strip.set(px, py, cv.get(px, rh * T - (48 - py)))
    _draw_south_cornice(south_strip, 0, rw * T - 1, th, left_end=True, right_end=True)
    y_start_s = 34 if th.kind == "mansard" else 40
    for py in range(y_start_s, 48):
        dst_y = rh * T - (48 - py)
        for px in range(rw * T):
            cv.set(px, dst_y, south_strip.get(px, py))

    if front_crown and rw >= 5 and rh >= 3:
        # Paint a seamless 3/4 raised stepped architectural parapet crown centered on the south parapet!
        cw_px = 34 if rw % 2 == 1 else 36
        cx0 = (rw * T - cw_px) // 2
        cx1 = cx0 + cw_px - 1
        cy0 = rh * T - 20
        cy1 = rh * T - 1
        for py_c in range(cy0, cy1 + 1):
            in_shoulder = (py_c < cy0 + 4) and (py_c >= cy0)
            xl = (cx0 + 4) if in_shoulder else cx0
            xr = (cx1 - 4) if in_shoulder else cx1
            for px_c in range(xl, xr + 1):
                on_top_step = (py_c == cy0) or (py_c == cy0 + 4 and (px_c < cx0 + 4 or px_c > cx1 - 4))
                if px_c in (xl, xr) or on_top_step or py_c == cy1:
                    cv.set(px_c, py_c, p[0])
                elif py_c in (cy0 + 1, cy0 + 2) or (py_c == cy0 + 5 and (px_c < cx0 + 4 or px_c > cx1 - 4)):
                    cv.set(px_c, py_c, p[5] if px_c < rw * T // 2 else p[4])
                elif py_c == cy1 - 1:
                    cv.set(px_c, py_c, p[2])
                elif cy0 + 8 <= py_c <= cy0 + 13 and cx0 + 5 <= px_c <= cx1 - 5:
                    if py_c in (cy0 + 8, cy0 + 13) or px_c in (cx0 + 5, cx1 - 5):
                        cv.set(px_c, py_c, p[0])
                    elif py_c in (cy0 + 10, cy0 + 11):
                        cv.set(px_c, py_c, th.accent_hi if px_c % 4 != 0 else th.accent_lo)
                    else:
                        cv.set(px_c, py_c, R("kuro", 1))
                else:
                    cv.set(px_c, py_c, p[4] if px_c < rw * T // 2 else p[3])

    _paste_stamp_px(canvas, cv.im, x0 * T, y0 * T)


def _paint_polygon_rooftop(
    canvas: Image.Image,
    roof_key: str,
    W: int,
    main_rh: int,
    wings: list[tuple[int, int, int]],  # list of (wx0, ww, wing_roof_bot_inclusive)
) -> None:
    """Paint a SINGLE continuous L / T / U recessed 3/4 rooftop slab with unbroken outer parapet collar!
    Zero inner parapet walls cut across the slab!
    """
    th = ROOF_THEME_MAP[roof_key]
    p = th.parapet
    max_ry = max([main_rh - 1] + [wb for _, _, wb in wings])
    cv = Canvas(W * T, (max_ry + 1) * T)

    def col_bot_tile(gx: int) -> int:
        for wx0, ww, wb in wings:
            if wx0 <= gx < wx0 + ww:
                return wb
        return main_rh - 1

    # 1) Fill continuous 3/4 recessed rooftop slab across the entire L/T/U polygon
    for gx in range(W):
        y_bot_px = (col_bot_tile(gx) + 1) * T - 1
        for py in range(8, y_bot_px - 5):
            for lx in range(T):
                cv.set(gx * T + lx, py, deck_pixel(gx * T + lx, py, th))

    if roof_key == "corp-helideck":
        # Stamp centered helipad on main roof deck or wide wing
        _stamp_helipad_markings(cv, (W * T) // 2, (main_rh * T) // 2 - 1, rx=12, ry=8)

    # 2) Continuous North Parapet across x = 0 .. W*T - 1
    _draw_north_parapet(cv, 0, W * T - 1, th, left_cap=True, right_cap=True)

    # 3) Outer West & East Parapets along x=0..4 and x=W*T-5..W*T-1
    left_bot_px = (col_bot_tile(0) + 1) * T - (13 if th.kind == "mansard" else 7)
    right_bot_px = (col_bot_tile(W - 1) + 1) * T - (13 if th.kind == "mansard" else 7)
    for py in range(4, left_bot_px + 1):
        joint = (py % 8 == 0)
        cv.set(0, py, p[0])
        cv.set(1, py, p[4] if joint else p[5])
        cv.set(2, py, p[3] if joint else p[4])
        cv.set(3, py, p[2])
        if py >= 9:
            cv.set(4, py, p[0] if py % 2 == 0 else p[1])

    for py in range(4, right_bot_px + 1):
        joint = (py % 8 == 0)
        if py >= 9:
            cv.set(W * T - 5, py, p[1])
        cv.set(W * T - 4, py, p[4] if not joint else p[3])
        cv.set(W * T - 3, py, p[3] if not joint else p[2])
        cv.set(W * T - 2, py, p[1])
        cv.set(W * T - 1, py, p[0])

    # 4) South Overhanging Cornice along every contiguous horizontal south-edge segment
    seg_start = 0
    while seg_start < W:
        b_tile = col_bot_tile(seg_start)
        seg_end = seg_start
        while seg_end + 1 < W and col_bot_tile(seg_end + 1) == b_tile:
            seg_end += 1
        x0_px = seg_start * T
        x1_px = (seg_end + 1) * T - 1
        seg_bot_py = (b_tile + 1) * T - 1

        tmp = Canvas(W * T, 48)
        y_s0 = 34 if th.kind == "mansard" else 40
        _draw_south_cornice(
            tmp,
            x0_px,
            x1_px,
            th,
            left_end=(seg_start == 0 or col_bot_tile(seg_start - 1) < b_tile),
            right_end=(seg_end == W - 1 or col_bot_tile(seg_end + 1) < b_tile),
        )
        for py_s in range(y_s0, 48):
            dst_y = seg_bot_py - (47 - py_s)
            for px in range(x0_px, x1_px + 1):
                cv.set(px, dst_y, tmp.get(px, py_s))
        seg_start = seg_end + 1

    # 5) Inner-corner 90-degree mitered side parapets on projecting wings ONLY below main south parapet!
    main_south_top_py = main_rh * T - 7
    for wx0, ww, wb in wings:
        wing_side_bot_py = (wb + 1) * T - (13 if th.kind == "mansard" else 7)
        if wx0 > 0:
            lx0 = wx0 * T
            for py in range(main_south_top_py, wing_side_bot_py + 1):
                joint = (py % 8 == 0)
                cv.set(lx0, py, p[0])
                cv.set(lx0 + 1, py, p[4] if joint else p[5])
                cv.set(lx0 + 2, py, p[3] if joint else p[4])
                cv.set(lx0 + 3, py, p[2])
                cv.set(lx0 + 4, py, p[0] if py % 2 == 0 else p[1])
        if wx0 + ww < W:
            rx1 = (wx0 + ww) * T - 1
            for py in range(main_south_top_py, wing_side_bot_py + 1):
                joint = (py % 8 == 0)
                cv.set(rx1 - 4, py, p[1])
                cv.set(rx1 - 3, py, p[4] if not joint else p[3])
                cv.set(rx1 - 2, py, p[3] if not joint else p[2])
                cv.set(rx1 - 1, py, p[1])
                cv.set(rx1, py, p[0])

    _paste_stamp_px(canvas, cv.im, 0, 0)


def _paint_cyber_fire_pier(
    canvas: Image.Image,
    seam_tile_x: int,
    top_py: int,
    roof_bot_py: int,
    bot_py: int,
) -> None:
    """Shared concrete-and-steel fire-pier & rooftop firewall coping straddling seam_tile_x * T."""
    cpx = canvas.load()
    assert cpx is not None
    sx = seam_tile_x * T
    # Rooftop concrete/steel firewall divider
    for py in range(max(2, top_py + 2), roof_bot_py):
        if py == max(2, top_py + 2):
            cols = (R("kuro", 0), R("kuro", 0), R("kuro", 0), R("kuro", 0))
        else:
            joint = (py % 6 == 0)
            cols = (
                R("kuro", 1),
                R("steel", 3 if joint else 5),
                R("steel", 2 if joint else 4),
                R("kuro", 0),
            )
        for dx, col in enumerate(cols):
            cpx[sx - 2 + dx, py] = col

    # Shared structural steel/concrete party-wall pier
    for py in range(roof_bot_py, bot_py):
        if py == bot_py - 1:
            cols = (R("kuro", 0), R("kuro", 0), R("kuro", 0), R("kuro", 0))
        elif py >= bot_py - 8:
            cols = (R("pavement", 4), R("steel", 3), R("steel", 2), R("kuro", 1))
        else:
            bolt = (py % 8 == 3)
            cols = (
                R("steel", 4 if bolt else 3),
                R("concrete", 4),
                R("pavement", 3),
                R("kuro", 1),
            )
        if py < roof_bot_py + 3:
            cols = tuple(darken_px(c, 2) for c in cols)  # type: ignore[assignment]
        for dx, col in enumerate(cols):
            cpx[sx - 2 + dx, py] = col


def _paint_cyber_corner_penthouse(
    canvas: Image.Image,
    bank: CPModularBank,
    recipe: BuildingRecipe,
    tx0: int,
    main_y0: int,
) -> None:
    """Orthogonal 3-tile-wide (48px) Stepped Cyberpunk Corner Penthouse Tower (NO cylindrical silos!).
    Rises 1 full tile (16px) above main_y0 with its own true 3/4 recessed rooftop deck (y=0..1),
    matching facade material (y=2..H-1), and 3px ambient-occlusion cast shadow onto adjacent roof & wall!
    """
    H = recipe.h
    is_left = (tx0 == 0)
    ox = tx0 * T
    p_wall = recipe.wall_top or recipe.wall

    # Clear main roof pixels inside the 3-wide corner penthouse column span
    cpx = canvas.load()
    assert cpx is not None
    for py in range(0, H * T):
        for lx in range(3 * T):
            cpx[ox + lx, py] = (0, 0, 0, 0)

    # 1) Orthogonal penthouse wall (y = 2 .. H - 1) + aligned cable fascia belt if main body has one!
    p_belt_rel = None
    if recipe.belt_y is not None:
        p_belt_rel = (main_y0 + recipe.roof_h + recipe.belt_y) - 2
    _paint_wall_box(
        canvas,
        bank,
        recipe.wall,
        tx0,
        2,
        3,
        H - 2,
        belt_rel_y=p_belt_rel,
        top_wall_key=p_wall if p_belt_rel is not None else None,
    )

    # 2) True 3/4 recessed penthouse rooftop deck (y = 0..1, 48x32)
    _paint_rooftop_box(canvas, bank, recipe.roof, tx0, 0, 3, 2)

    # 3) Compact rooftop mast / stair bulkhead seated cleanly ABOVE y=24 south coping of 2-row penthouse roof!
    if is_left:
        mast_crop = bank.stamps["roof-holo-antenna"].crop((0, 0, T, 23))
        _paste_stamp_px(canvas, mast_crop, ox + T, 0)
    else:
        _paste_stamp_px(canvas, bank.stair_bulkhead, ox + 12, 2)

    _paste_stamp_px(canvas, bank.stamps["win-vent-casement"], ox + T, 2 * T)
    if H >= 7:
        _paste_stamp_px(canvas, bank.stamps["win-corp-ribbon"], ox + T, (H - 3) * T)
    else:
        _paste_stamp_px(canvas, bank.stamps["win-corp-ribbon"], ox + T, (H - 2) * T)

    # 4) Crisp 3px vertical cast shadow onto adjacent recessed main roof & facade!
    cpx = canvas.load()
    assert cpx is not None
    inner_x = (ox + 3 * T) if is_left else (ox - 1)
    step_dir = 1 if is_left else -1
    for py in range(main_y0 * T + 2, H * T - 1):
        for s in (0, 1, 2):
            sx = inner_x + step_dir * s
            if 0 <= sx < canvas.width and cpx[sx, py][3] > 0:
                cpx[sx, py] = darken_px(cpx[sx, py], 2 if s == 0 else 1)


def _paint_atrium_t_wing(
    canvas: Image.Image,
    bank: CPModularBank,
    wx0: int,
    wing_w: int,
    rh: int,
    H: int,
) -> None:
    """N-S neon-lit steel & cyan glass barrel-vault pavilion for conservatory_T (8px rib phase!).
    CP-06: No stray vertical cyan line above apex_py=14; samples bank.roofs['atrium-vault'][1][1] & [2][1] directly!
    """
    vgrid = bank.roofs["atrium-vault"]
    v_mid_px = vgrid[1][1].load()
    v_eave_px = vgrid[2][1].load()
    cpx = canvas.load()
    assert cpx is not None and v_mid_px is not None and v_eave_px is not None

    wing_x0_px = wx0 * T
    wing_x1_px = (wx0 + wing_w) * T - 1
    mid_px = wing_x0_px + (wing_w * T) // 2
    half_w = (wing_w * T) // 2
    join_bot_py = rh * T - 1
    apex_py = 14
    wing_eave_bot_py = (H - 2) * T - 1

    for py in range(apex_py, wing_eave_bot_py + 1):
        if py <= join_bot_py:
            span = min(half_w, max(1, (py - apex_py) * half_w // max(1, join_bot_py - apex_py)))
            xl, xr = mid_px - span, mid_px + span - 1
        else:
            xl, xr = wing_x0_px, wing_x1_px

        for px in range(xl, xr + 1):
            on_outer = (px in (wing_x0_px, wing_x1_px)) and py > join_bot_py
            on_verge = (px - wing_x0_px in (1, 2) or wing_x1_px - px in (1, 2)) and py > join_bot_py
            on_val = py <= join_bot_py and (px - xl <= 1 or xr - px <= 1)
            on_eave = py >= wing_eave_bot_py - 4
            on_spine = (px in (mid_px - 1, mid_px)) and not on_eave

            if on_outer:
                cpx[px, py] = R("kuro", 0)
            elif on_verge:
                cpx[px, py] = R("steel", 4 if px < mid_px else 2)
            elif on_val:
                cpx[px, py] = R("steel", 4) if (px - xl == 1 or xr - px == 1) else R("kuro", 0)
            elif on_spine:
                cpx[px, py] = R("steel", 4 if py % 4 != 0 else 2) if px == mid_px - 1 else R("kuro", 1)
            elif on_eave:
                dy_e = wing_eave_bot_py - py
                e_rgba = v_eave_px[px % T, T - 1 - dy_e]
                cpx[px, py] = e_rgba if px < mid_px else darken_px(e_rgba, 1)
            else:
                base_rgba = v_mid_px[px % T, py % T]
                cpx[px, py] = base_rgba if px < mid_px else darken_px(base_rgba, 1)

    _paint_wall_box(canvas, bank, "neon-atrium", wx0, H - 2, wing_w, 2)

    # 3px ambient-occlusion cast shadow on recessed main atrium glass walls!
    for sy in range(rh * T, (rh + 2) * T):
        for sx in (wing_x0_px - 3, wing_x0_px - 2, wing_x0_px - 1, wing_x1_px + 1, wing_x1_px + 2, wing_x1_px + 3):
            if 0 <= sx < canvas.width and cpx[sx, sy][3] > 0:
                cpx[sx, sy] = darken_px(cpx[sx, sy], 2 if abs(sx - wing_x0_px) == 1 or abs(sx - wing_x1_px) == 1 else 1)


def _cast_vertical_shadow(canvas: Image.Image, sx_start: int, direction: int, y0_px: int, y1_px: int) -> None:
    """Apply crisp 3px vertical cast shadow onto recessed wall/roof pixels."""
    cpx = canvas.load()
    assert cpx is not None
    for py in range(y0_px, y1_px):
        for s, st in ((0, 2), (1, 2), (2, 1)):
            sx = sx_start + direction * s
            if 0 <= sx < canvas.width and 0 <= py < canvas.height and cpx[sx, py][3] > 0:
                cpx[sx, py] = darken_px(cpx[sx, py], st)


def _pick_wall_variant(base_wall: str, b_num: int, sub_idx: int = 0) -> str:
    variants = {
        "brutalist-concrete": ("brutalist-concrete", "brutalist-sandstone", "brutalist-petrol", "brutalist-olive"),
        "kowloon-shanty": ("kowloon-shanty", "kowloon-terracotta", "kowloon-copper"),
        "dark-polymer": ("dark-polymer", "polymer-charcoal", "brutalist-petrol"),
        "megacorp-curtainwall": ("megacorp-curtainwall", "curtain-cobalt"),
    }
    opts = variants.get(base_wall)
    if not opts:
        return base_wall
    return opts[(b_num * 3 + sub_idx * 2) % len(opts)]


def _pick_roof_variant(base_roof: str, b_num: int, sub_idx: int = 0) -> str:
    variants = {
        "tar-gravel": ("tar-gravel", "tar-warm"),
        "kowloon-tin": ("kowloon-tin", "tin-verdigris"),
        "cyber-mansard": ("cyber-mansard", "mansard-burgundy"),
    }
    opts = variants.get(base_roof)
    if not opts:
        return base_roof
    return opts[(b_num + sub_idx) % len(opts)]


def assemble_building_recipe(recipe: BuildingRecipe, bank: CPModularBank) -> AssembledBuilding:
    W, H = recipe.w, recipe.h
    b_num = int(recipe.id.split("-")[-1])
    eff_wall = _pick_wall_variant(recipe.wall, b_num, 0)
    eff_roof = _pick_roof_variant(recipe.roof, b_num, 0)
    canvas = Image.new("RGBA", (W * T, H * T), (0, 0, 0, 0))
    rh = recipe.roof_h
    wh = H - rh
    outside_cells: set[tuple[int, int]] = set()
    overhead_rows: set[int] = {0}

    if recipe.shape in ("rect", "crown", "conservatory"):
        _paint_wall_box(
            canvas,
            bank,
            eff_wall,
            0,
            rh,
            W,
            wh,
            belt_rel_y=recipe.belt_y,
            top_wall_key=recipe.wall_top,
            post_cols=recipe.post_cols,
        )
        _paint_rooftop_box(
            canvas,
            bank,
            eff_roof,
            0,
            0,
            W,
            rh,
            front_crown=(recipe.shape == "crown"),
        )

    elif recipe.shape == "helideck_precinct":
        # Heavy security precinct with tech-rail parapet + recessed corp-helideck rooftop!
        _paint_wall_box(
            canvas,
            bank,
            eff_wall,
            0,
            rh,
            W,
            wh,
            belt_rel_y=recipe.belt_y,
            post_cols=recipe.post_cols,
        )
        _paint_rooftop_box(canvas, bank, "corp-helideck", 0, 0, W, rh)
        # Overlay cp-v1-parapet-tech-rail along south roof edge (ry = rh - 1) & north coping (ry = 0, top 10px)
        for rx in range(W):
            pc = 0 if rx == 0 else (2 if rx == W - 1 else 1)
            north_rail = bank.parapet[pc].crop((0, 0, T, 9))
            _paste_stamp_px(canvas, north_rail, rx * T, 2)
            _paste(canvas, bank.parapet[pc], rx, rh - 1)

    elif recipe.shape in ("rowhouse_2", "rowhouse_3"):
        n_units = 2 if recipe.shape == "rowhouse_2" else 3
        if recipe.unit_widths:
            widths = list(recipe.unit_widths)
        elif n_units == 2:
            widths = [W // 2, W - W // 2]
        else:
            w1 = W // 3
            w2 = (W - w1) // 2
            widths = [w1, w2, W - w1 - w2]

        raw_uwalls = list(recipe.unit_walls) if recipe.unit_walls else [recipe.wall] * n_units
        raw_uroofs = list(recipe.unit_roofs) if recipe.unit_roofs else [recipe.roof] * n_units
        uwalls = [_pick_wall_variant(w_k, b_num, i + 1) for i, w_k in enumerate(raw_uwalls)]
        uroofs = [_pick_roof_variant(r_k, b_num, i + 1) for i, r_k in enumerate(raw_uroofs)]
        uoffs = list(recipe.unit_top_offsets) if recipe.unit_top_offsets else [0] * n_units

        # Paint units + record sky step cells above shorter stepped units
        ux = 0
        unit_spans: list[tuple[int, int, int]] = []
        for idx in range(n_units):
            uw = widths[idx]
            dy0 = uoffs[idx]
            u_rh = max(2, rh - (1 if dy0 > 0 and rh >= 3 else 0))
            u_wh = H - dy0 - u_rh
            for sy in range(dy0):
                for sx in range(ux, ux + uw):
                    outside_cells.add((sx, sy))
            _paint_wall_box(
                canvas,
                bank,
                uwalls[idx],
                ux,
                dy0 + u_rh,
                uw,
                u_wh,
                left_outer_corner=(idx == 0),
                right_outer_corner=(idx == n_units - 1),
            )
            _paint_rooftop_box(canvas, bank, uroofs[idx], ux, dy0, uw, u_rh)
            unit_spans.append((ux, uw, dy0))
            ux += uw

        # Shared fire-piers & vertical step shadows between taller and shorter adjacent units
        for idx in range(n_units - 1):
            ux_l, uw_l, dy_l = unit_spans[idx]
            ux_r, _uw_r, dy_r = unit_spans[idx + 1]
            seam_x = ux_r
            hi_dy = max(dy_l, dy_r)
            _paint_cyber_fire_pier(canvas, seam_x, hi_dy * T, (hi_dy + rh) * T, H * T)
            if dy_l < dy_r:
                _cast_vertical_shadow(canvas, seam_x * T, 1, dy_r * T + 2, H * T - 1)
            elif dy_r < dy_l:
                _cast_vertical_shadow(canvas, seam_x * T - 1, -1, dy_l * T + 2, H * T - 1)

    elif recipe.shape in ("L_left", "L_right", "T_center", "U_court"):
        main_wall_h = 3
        wing_wall_h = 3
        ww = recipe.wing_w
        wing_roof_bot = H - wing_wall_h - 1  # e.g. 4 when H=8, wing_wall_h=3

        if recipe.shape == "L_left":
            wings = [(0, ww, wing_roof_bot)]
        elif recipe.shape == "L_right":
            wings = [(W - ww, ww, wing_roof_bot)]
        elif recipe.shape == "T_center":
            wx = (W - ww) // 2
            wings = [(wx, ww, wing_roof_bot)]
        else:
            wings = [(0, ww, wing_roof_bot), (W - ww, ww, wing_roof_bot)]

        def in_wing_col(gx: int) -> bool:
            return any(wx0 <= gx < wx0 + wlen for wx0, wlen, _ in wings)

        # Record 100% transparent outside-polygon forecourt cells!
        for gy in range(rh + main_wall_h, H):
            for gx in range(W):
                if not in_wing_col(gx):
                    outside_cells.add((gx, gy))

        # 1) Paint main recessed north wall ONLY across non-outside rows (y = rh .. rh + main_wall_h - 1)
        _paint_wall_box(
            canvas,
            bank,
            eff_wall,
            0,
            rh,
            W,
            main_wall_h,
            belt_rel_y=recipe.belt_y,
            top_wall_key=recipe.wall_top,
            post_cols=recipe.post_cols,
        )

        # 2) Paint wing front walls (y = wing_roof_bot + 1 .. H - 1)
        for wx0, wlen, wb in wings:
            _paint_wall_box(canvas, bank, eff_wall, wx0, wb + 1, wlen, wing_wall_h)

        # 3) Paint continuous unbroken L/T/U 3/4 recessed rooftop deck + perimeter parapet collar!
        _paint_polygon_rooftop(canvas, recipe.roof, W, rh, wings)

        # 4) Cast 3px ambient-occlusion shadows from projecting wing(s) onto recessed north walls!
        recess_y0 = rh * T
        recess_y1 = (rh + main_wall_h) * T
        for wx0, wlen, _wb in wings:
            if wx0 > 0:
                _cast_vertical_shadow(canvas, wx0 * T - 1, -1, recess_y0, recess_y1)
            if wx0 + wlen < W:
                _cast_vertical_shadow(canvas, (wx0 + wlen) * T, 1, recess_y0, recess_y1)

    elif recipe.shape == "setback_tower":
        # Monumental Stepped Setback Megacorp Skyscraper:
        # Wide lower podium (0..W-1) with 3/4 shoulder rooftop terraces + tall central setback tower!
        sb = recipe.setback_x
        pod_wh = recipe.podium_wall_h
        pod_rh = 2
        pod_roof_y = H - pod_wh - pod_rh
        tw = W - 2 * sb

        # Sky cells flanking the upper tower shaft above podium roof!
        for gy in range(0, pod_roof_y):
            for gx in range(W):
                if gx < sb or gx >= W - sb:
                    outside_cells.add((gx, gy))

        # 1) Podium base wall + 3/4 podium terrace rooftop
        podium_wall = eff_wall
        tower_wall = _pick_wall_variant(recipe.wall_top or recipe.wall, b_num, 2)
        podium_roof = "tar-warm" if recipe.roof != "tar-gravel" else "solar-grid"
        _paint_wall_box(canvas, bank, podium_wall, 0, pod_roof_y + pod_rh, W, pod_wh, post_cols=recipe.post_cols)
        _paint_rooftop_box(canvas, bank, podium_roof, 0, pod_roof_y, W, pod_rh)

        # 2) Central setback upper tower shaft rising from pod_roof_y + 1 up to y = rh
        tower_wall_bot = pod_roof_y + pod_rh
        _paint_wall_box(
            canvas,
            bank,
            tower_wall,
            sb,
            rh,
            tw,
            tower_wall_bot - rh,
            belt_rel_y=recipe.belt_y,
        )
        # Crisp steel base flashing where tower shaft meets the podium rooftop slab!
        cpx = canvas.load()
        assert cpx is not None
        base_py = tower_wall_bot * T - 1
        for px in range(sb * T, (W - sb) * T):
            cpx[px, base_py - 1] = R("steel", 4)
            cpx[px, base_py] = R("kuro", 0)
        # Right cast shadow from tower shaft onto right podium rooftop shoulder!
        _cast_vertical_shadow(canvas, (W - sb) * T, 1, pod_roof_y * T + 3, tower_wall_bot * T)

        # 3) Upper tower 3/4 rooftop deck (y = 0 .. rh - 1)
        _paint_rooftop_box(canvas, bank, eff_roof, sb, 0, tw, rh)

    elif recipe.shape == "corner_penthouse":
        # Main body starts at main_y0 = 1 so orthogonal 3-wide corner penthouse(s) rise 16px higher at y = 0!
        main_y0 = 1
        overhead_rows = {0, 1}
        for gx in range(W):
            in_lp = recipe.left_penthouse and gx < 3
            in_rp = recipe.right_penthouse and gx >= W - 3
            if not (in_lp or in_rp):
                outside_cells.add((gx, 0))

        _paint_wall_box(
            canvas,
            bank,
            eff_wall,
            0,
            main_y0 + rh,
            W,
            H - (main_y0 + rh),
            belt_rel_y=recipe.belt_y,
            top_wall_key=recipe.wall_top,
            post_cols=recipe.post_cols,
        )
        body_x0 = 3 if recipe.left_penthouse else 0
        body_w = W - body_x0 - (3 if recipe.right_penthouse else 0)
        _paint_rooftop_box(canvas, bank, eff_roof, body_x0, main_y0, body_w, rh)

        if recipe.left_penthouse:
            _paint_cyber_corner_penthouse(canvas, bank, recipe, 0, main_y0)
        if recipe.right_penthouse:
            _paint_cyber_corner_penthouse(canvas, bank, recipe, W - 3, main_y0)

    elif recipe.shape == "conservatory_T":
        main_wall_h = 2
        ww = recipe.wing_w
        wx = (W - ww) // 2
        for gy in range(rh + main_wall_h, H):
            for gx in range(W):
                if not (wx <= gx < wx + ww):
                    outside_cells.add((gx, gy))
        _paint_wall_box(canvas, bank, "neon-atrium", 0, rh, W, main_wall_h)
        _paint_rooftop_box(canvas, bank, "atrium-vault", 0, 0, W, rh)
        _paint_atrium_t_wing(canvas, bank, wx, ww, rh, H)
    else:
        raise ValueError(f"Unknown recipe shape: {recipe.shape}")

    # Stamp swappable facade, multi-spectrum neon & 3/4 rooftop addons + true Oklab wall-wash radiosity!
    rad_modes = {
        "bay-ramen-bar": ("amber", 0.92),
        "bay-ripperdoc": ("lime", 0.85),
        "bay-cyber-tech": ("cobalt", 0.82),
        "bay-konbini": ("amber", 0.80),
        "roof-billboard-frame": ("violet", 0.80),
    }
    pink_fascia_cycle = ("pink", "amber", "red", "coral", "pink", "amber")
    cyan_fascia_cycle = ("cyan", "lime", "cobalt", "cyan", "lime", "cobalt")
    blade_cycle = ("pink", "cyan", "lime", "amber", "cobalt", "violet")

    for ad_idx, ad in enumerate(recipe.addons):
        px = ad.dx * T + ad.px_offset_x
        py = ad.dy * T + ad.px_offset_y
        override_rad: tuple[str, float] | None = None
        if ad.stamp == "sign-fascia-pink":
            vkey = pink_fascia_cycle[(b_num + ad_idx) % len(pink_fascia_cycle)]
            sim, rcol = bank.fascia_variants[vkey]
            override_rad = (rcol, 0.95)
        elif ad.stamp == "sign-fascia-cyan":
            vkey = cyan_fascia_cycle[(b_num + ad_idx) % len(cyan_fascia_cycle)]
            sim, rcol = bank.fascia_variants[vkey]
            override_rad = (rcol, 0.95)
        elif ad.stamp == "sign-blade-vertical":
            vkey = blade_cycle[(b_num + ad_idx) % len(blade_cycle)]
            sim, rcol = bank.blade_left_variants[vkey]
            override_rad = (rcol, 0.95)
        elif ad.stamp == "sign-blade-right":
            vkey = blade_cycle[(b_num + ad_idx + 2) % len(blade_cycle)]
            sim, rcol = bank.blade_right_variants[vkey]
            override_rad = (rcol, 0.95)
        elif ad.stamp == "roof-stair-bulkhead":
            sim = bank.stair_bulkhead
        else:
            sim = bank.stamps[ad.stamp]
        eff_rad = override_rad or rad_modes.get(ad.stamp)
        if eff_rad is not None:
            rmode, rpow = eff_rad
            smooth_radiosity_image(
                canvas,
                px + sim.width * 0.5,
                py + sim.height * 0.5,
                sim.width * 0.78,
                sim.height * 1.02,
                color_mode=rmode,
                power=rpow,
            )
        _paste_stamp_px(canvas, sim, px, py)

    # Hero Megabillboard Upgrade on cp-v1-bld-34 ("네온 빌보드 셋백 10칸 미디어 방송국 타워"):
    # Stamp our v7 Master 94x55 Curved Cyan-Louver Smoker-Girl CRT Megabillboard across the central tower shaft!
    if recipe.id == "cp-v1-bld-34":
        hero_tower_p = MODULAR_DIR.parent / "hero" / "cp-v1-hero-billboard-tower.png"
        if not hero_tower_p.exists():
            hero_tower_p = MODULAR_DIR.parents[1] / "cyberpunk-skyway-v6" / "pieces" / "carbon-cp-billboard-tower.png"
        if hero_tower_p.exists():
            ht = Image.open(hero_tower_p).convert("RGBA").crop((2, 0, 96, 55))
            smooth_radiosity_image(canvas, 80, 104, 44, 14, color_mode="violet", power=0.85)
            _paste_stamp_px(canvas, ht, 33, 50)

    # Stamp main entrance door last (+ doorway neon spill)
    door_im = bank.stamps[recipe.door_stamp]
    door_w = door_im.width // T
    door_h = door_im.height // T
    door_dy = recipe.door_dy if recipe.door_dy is not None else (H - 1)
    door_px = recipe.door_dx * T
    door_py = (door_dy - door_h + 1) * T
    if recipe.door_stamp in ("door-club-neon", "door-atrium-glass"):
        smooth_radiosity_image(canvas, door_px + door_im.width * 0.5, door_py + door_im.height * 0.5, 22, 22, color_mode="pink", power=0.80)
    _paste_stamp_px(canvas, door_im, door_px, door_py)

    return AssembledBuilding(
        recipe=recipe,
        image=canvas,
        door_dx=recipe.door_dx,
        door_dy=door_dy,
        door_w=door_w,
        outside_cells=outside_cells,
        overhead_rows=overhead_rows,
    )


A = AddonPlacement

# ─────────────────────────────────────────────────────────────────────────────
# 42 Assembled 3/4 Cyberpunk Buildings (cp-v1-bld-01 .. cp-v1-bld-42)
# ─────────────────────────────────────────────────────────────────────────────
BUILDING_RECIPES_42: list[BuildingRecipe] = [
    # 01..10: Narrow & Mid Kowloon Alley Shophouses, Ripperdoc, Ramen, Pawnshop, Netrunner Cafe, 24h Konbini
    BuildingRecipe(
        id="cp-v1-bld-01", ko="구룡 골목 협소 심야 라멘집",
        desc="양철 패치 옥상과 물탱크 아래 붉은 초롱·노렌 카운터와 마젠타 네온 간판이 빛나는 5×7 구룡 라멘집.",
        tags=["사이버펑크", "상점", "라멘집", "구룡", "소형"],
        shape="rect", w=5, h=7, wall="kowloon-shanty", roof="kowloon-tin", roof_h=3,
        door_stamp="door-alley-shutter", door_dx=3,
        addons=[
            A("bay-ramen-bar", 1, 5),
            A("sign-fascia-pink", 1, 4, px_offset_y=1),
            A("win-kowloon-cage", 1, 3), A("win-kowloon-cage", 2, 3),
            A("wall-ac-cluster", 3, 3),
            A("roof-water-tank", 3, 0, px_offset_y=6),
            A("roof-stair-bulkhead", 1, 0, px_offset_y=8),
        ],
    ),
    BuildingRecipe(
        id="cp-v1-bld-02", ko="청록 네온 뒷골목 리퍼닥 시술소",
        desc="타르 자갈 평옥상과 환기 칠러 아래 의수 진열 쇼윈도와 청록 네온 간판을 갖춘 5×7 리퍼닥 클리닉.",
        tags=["사이버펑크", "클리닉", "리퍼닥", "상점", "골목"],
        shape="rect", w=5, h=7, wall="brutalist-concrete", roof="tar-gravel", roof_h=3,
        door_stamp="door-alley-shutter", door_dx=1,
        addons=[
            A("bay-ripperdoc", 2, 5),
            A("sign-fascia-cyan", 2, 4, px_offset_y=1),
            A("win-corp-ribbon", 1, 3), A("win-corp-ribbon", 3, 3),
            A("wall-ac-cluster", 2, 3),
            A("roof-hvac-chiller", 2, 0, px_offset_y=6),
            A("roof-stair-bulkhead", 0, 0, px_offset_x=6, px_offset_y=8),
        ],
    ),
    BuildingRecipe(
        id="cp-v1-bld-03", ko="24시 네온 사이버 편의점 콘비니",
        desc="옥상 계단실과 실외기 아래 3색 네온 차양 음료 쇼윈도와 자동문이 밝게 켜진 6×7 24시 콘비니.",
        tags=["사이버펑크", "편의점", "콘비니", "상점", "24시"],
        shape="rect", w=6, h=7, wall="dark-polymer", roof="tar-gravel", roof_h=3,
        door_stamp="door-corp-sliding", door_dx=1,
        addons=[
            A("bay-konbini", 3, 5),
            A("sign-fascia-cyan", 1, 4, px_offset_y=1), A("sign-fascia-pink", 3, 4, px_offset_y=1),
            A("win-corp-ribbon", 1, 3), A("win-corp-ribbon", 4, 3),
            A("wall-ac-cluster", 2, 3),
            A("roof-stair-bulkhead", 1, 0, px_offset_y=8),
            A("roof-hvac-chiller", 3, 0, px_offset_y=6),
        ],
    ),
    BuildingRecipe(
        id="cp-v1-bld-04", ko="케이블 띠장 3층 사이버 전당포",
        desc="구룡 적벽돌·양철 외벽과 고압 케이블 띠장, 옥상 광고판과 쇠창살 창문이 어우러진 5×7 전당포.",
        tags=["사이버펑크", "전당포", "구룡", "상점", "골목"],
        shape="rect", w=5, h=7, wall="kowloon-shanty", roof="kowloon-tin", roof_h=3, belt_y=2,
        door_stamp="door-alley-shutter", door_dx=1,
        addons=[
            A("bay-cyber-tech", 2, 5),
            A("sign-fascia-pink", 2, 4, px_offset_y=1),
            A("win-kowloon-cage", 1, 3), A("win-kowloon-cage", 3, 3),
            A("wall-ac-cluster", 2, 3),
            A("sign-blade-vertical", 0, 3),
            A("roof-billboard-frame", 2, 0, px_offset_y=6),
            A("roof-water-tank", 1, 0, px_offset_y=6),
        ],
    ),
    BuildingRecipe(
        id="cp-v1-bld-05", ko="태양광 옥상 넷러너 서브컬처 카페",
        desc="3/4 태양광 집열판 옥상과 홀로그램 원형창, 사이버덱 진열창과 클럽문을 갖춘 6×7 넷러너 카페.",
        tags=["사이버펑크", "카페", "넷러너", "태양광", "상점"],
        shape="rect", w=6, h=7, wall="dark-polymer", roof="solar-grid", roof_h=3,
        door_stamp="door-club-neon", door_dx=1,
        addons=[
            A("bay-cyber-tech", 3, 5),
            A("sign-fascia-cyan", 1, 4, px_offset_y=2),
            A("win-holo-roundel", 1, 3),
            A("win-vent-casement", 4, 3), A("wall-ac-cluster", 4, 4),
            A("roof-holo-antenna", 1, 0, px_offset_y=6),
            A("roof-stair-bulkhead", 3, 0, px_offset_y=8),
        ],
    ),
    BuildingRecipe(
        id="cp-v1-bld-06", ko="구리 냉각관 드론·임플란트 수리공방",
        desc="동파이프 열교환 옥상과 쌍팬 칠러 아래 드론·의수 쌍쇼윈도가 대칭 배치된 7×7 테크 수리공방.",
        tags=["사이버펑크", "공방", "드론", "수리점", "상점"],
        shape="rect", w=7, h=7, wall="brutalist-concrete", roof="copper-cooling", roof_h=3, post_cols=(),
        door_stamp="door-alley-shutter", door_dx=3,
        addons=[
            A("bay-cyber-tech", 1, 5), A("bay-ripperdoc", 4, 5),
            A("sign-fascia-cyan", 1, 4, px_offset_y=1), A("sign-fascia-pink", 4, 4, px_offset_y=1),
            A("win-corp-ribbon", 1, 3), A("win-corp-ribbon", 3, 3), A("win-corp-ribbon", 5, 3),
            A("wall-ac-cluster", 2, 3), A("wall-ac-cluster", 4, 3),
            A("roof-hvac-chiller", 1, 0, px_offset_y=6),
            A("roof-holo-antenna", 5, 0, px_offset_y=6),
        ],
    ),
    BuildingRecipe(
        id="cp-v1-bld-07", ko="전면 크라운 네온 브루탈리즘 전당 상회",
        desc="계단식 전면 옥상 파라펫 크라운과 물탱크 아래 클럽문과 쇼윈도를 갖춘 6×7 상회.",
        tags=["사이버펑크", "상회", "브루탈리즘", "크라운", "상점"],
        shape="crown", w=6, h=7, wall="brutalist-concrete", roof="tar-gravel", roof_h=3, belt_y=2,
        door_stamp="door-club-neon", door_dx=1,
        addons=[
            A("bay-ramen-bar", 3, 5),
            A("sign-fascia-pink", 3, 4, px_offset_y=1),
            A("win-corp-ribbon", 1, 3), A("win-corp-ribbon", 4, 3),
            A("wall-ac-cluster", 2, 3),
            A("roof-water-tank", 1, 0, px_offset_y=4),
        ],
    ),
    BuildingRecipe(
        id="cp-v1-bld-08", ko="구룡 쇠창살 4층 벌집 하숙·국수 상가",
        desc="1층 심야 라멘바 위로 쇠창살 아파트 창문과 실외기·세로 네온 간판이 빽빽한 6×8 구룡 상가주택.",
        tags=["사이버펑크", "구룡", "하숙집", "상가주택", "고층"],
        shape="rect", w=6, h=8, wall="kowloon-shanty", roof="kowloon-tin", roof_h=3, belt_y=3,
        door_stamp="door-alley-shutter", door_dx=1,
        addons=[
            A("bay-ramen-bar", 3, 6),
            A("sign-fascia-pink", 3, 5, px_offset_y=1),
            A("win-kowloon-cage", 1, 3), A("win-kowloon-cage", 2, 3), A("win-kowloon-cage", 3, 3), A("win-kowloon-cage", 4, 3),
            A("wall-ac-cluster", 2, 5), A("wall-ac-cluster", 4, 4, px_offset_y=4),
            A("sign-blade-vertical", 0, 4),
            A("roof-water-tank", 1, 0, px_offset_y=6),
            A("roof-stair-bulkhead", 3, 0, px_offset_y=8),
        ],
    ),
    BuildingRecipe(
        id="cp-v1-bld-09", ko="장갑 맨사드 지붕 신스 브레인댄스 바",
        desc="청록 통풍 슬릿이 빛나는 다크 티타늄 맨사드 옥상과 홀로 라운델·네온 클럽문을 갖춘 6×7 바.",
        tags=["사이버펑크", "클럽", "브레인댄스", "맨사드", "유흥가"],
        shape="rect", w=6, h=7, wall="dark-polymer", roof="cyber-mansard", roof_h=3,
        door_stamp="door-club-neon", door_dx=2,
        addons=[
            A("win-holo-roundel", 2, 3),
            A("sign-fascia-pink", 2, 4, px_offset_y=2),
            A("win-corp-ribbon", 1, 5), A("win-corp-ribbon", 4, 5),
            A("sign-blade-vertical", 0, 3), A("sign-blade-right", 5, 3),
            A("roof-billboard-frame", 2, 0, px_offset_y=4),
        ],
    ),
    BuildingRecipe(
        id="cp-v1-bld-10", ko="쌍쇼윈도 8칸 메가코프 스트리트 메디마트",
        desc="커튼월 상층부와 1층 리퍼닥·콘비니 쌍쇼윈도, 중앙 자동문이 완벽한 대칭을 이루는 8×7 복합 상가.",
        tags=["사이버펑크", "복합상가", "커튼월", "메디마트", "상점"],
        shape="crown", w=8, h=7, wall="brutalist-concrete", wall_top="megacorp-curtainwall", roof="solar-grid", roof_h=3, belt_y=2,
        door_stamp="door-corp-sliding", door_dx=3,
        addons=[
            A("bay-ripperdoc", 1, 5), A("bay-konbini", 5, 5),
            A("sign-fascia-cyan", 1, 4, px_offset_y=1), A("sign-fascia-pink", 5, 4, px_offset_y=1),
            A("win-corp-ribbon", 1, 3), A("win-corp-ribbon", 3, 3), A("win-corp-ribbon", 4, 3), A("win-corp-ribbon", 6, 3),
            A("roof-stair-bulkhead", 1, 0, px_offset_y=6), A("roof-holo-antenna", 6, 0, px_offset_y=4),
        ],
    ),

    # 11..18: 2-Unit & 3-Unit Dense Cyberpunk Row-Blocks (rowhouse_2, rowhouse_3 — full pier clearance!)
    BuildingRecipe(
        id="cp-v1-bld-11", ko="단차 2연립 구룡 라멘·리퍼닥 골목 블록",
        desc="높이가 1칸 어긋난 구룡 국수집과 콘크리트 리퍼닥이 방화벽 기둥을 공유하는 10×7 단차 연립 블록.",
        tags=["사이버펑크", "연립상가", "구룡", "단차블록", "2연립"],
        shape="rowhouse_2", w=10, h=7, wall="kowloon-shanty", roof="kowloon-tin", roof_h=3,
        unit_widths=(5, 5), unit_walls=("kowloon-shanty", "brutalist-concrete"),
        unit_roofs=("kowloon-tin", "tar-gravel"), unit_top_offsets=(1, 0),
        door_stamp="door-alley-shutter", door_dx=3,
        addons=[
            A("bay-ramen-bar", 1, 5), A("sign-fascia-pink", 1, 4, px_offset_y=1),
            A("win-kowloon-cage", 1, 3), A("wall-ac-cluster", 3, 3),
            A("door-alley-shutter", 6, 5), A("bay-ripperdoc", 7, 5), A("sign-fascia-cyan", 7, 4, px_offset_y=1),
            A("win-corp-ribbon", 6, 3), A("win-corp-ribbon", 8, 3),
            A("sign-blade-right", 9, 3),
            A("roof-stair-bulkhead", 1, 1, px_offset_y=2), A("roof-hvac-chiller", 6, 0, px_offset_y=6),
        ],
    ),
    BuildingRecipe(
        id="cp-v1-bld-12", ko="2연립 넷러너 테크숍·24시 콘비니 블록",
        desc="다크 폴리머 테크숍과 브루탈리즘 편의점이 공유 내화 기둥으로 맞붙은 12×7 사이버 상점가.",
        tags=["사이버펑크", "연립상가", "콘비니", "테크숍", "2연립"],
        shape="rowhouse_2", w=12, h=7, wall="dark-polymer", roof="solar-grid", roof_h=3,
        unit_widths=(6, 6), unit_walls=("dark-polymer", "brutalist-concrete"),
        unit_roofs=("solar-grid", "tar-gravel"), unit_top_offsets=(0, 0),
        door_stamp="door-club-neon", door_dx=1,
        addons=[
            A("bay-cyber-tech", 3, 5), A("sign-fascia-cyan", 1, 4, px_offset_y=1),
            A("win-corp-ribbon", 1, 3), A("win-corp-ribbon", 3, 3), A("wall-ac-cluster", 4, 3),
            A("door-corp-sliding", 7, 5), A("bay-konbini", 9, 5), A("sign-fascia-pink", 7, 4, px_offset_y=1),
            A("win-corp-ribbon", 7, 3), A("win-corp-ribbon", 10, 3),
            A("sign-blade-vertical", 0, 3),
            A("roof-billboard-frame", 1, 0, px_offset_y=6), A("roof-stair-bulkhead", 8, 0, px_offset_y=8),
        ],
    ),
    BuildingRecipe(
        id="cp-v1-bld-13", ko="단차 2연립 커튼월 오피스·심야 클럽 블록",
        desc="높은 좌측 메가코프 커튼월 동과 낮은 우측 타르 옥상 클럽 동이 맞물린 11×8 단차 연립.",
        tags=["사이버펑크", "연립상가", "오피스", "클럽", "2연립"],
        shape="rowhouse_2", w=11, h=8, wall="megacorp-curtainwall", roof="copper-cooling", roof_h=3,
        unit_widths=(5, 6), unit_walls=("megacorp-curtainwall", "dark-polymer"),
        unit_roofs=("copper-cooling", "tar-gravel"), unit_top_offsets=(0, 1),
        door_stamp="door-corp-sliding", door_dx=2,
        addons=[
            A("win-corp-ribbon", 1, 3), A("win-corp-ribbon", 3, 3),
            A("win-vent-casement", 1, 5),
            A("door-club-neon", 6, 6), A("bay-cyber-tech", 8, 6), A("sign-fascia-pink", 6, 5, px_offset_y=2),
            A("win-holo-roundel", 7, 3),
            A("roof-hvac-chiller", 1, 0, px_offset_y=6), A("roof-stair-bulkhead", 7, 1, px_offset_y=2),
        ],
    ),
    BuildingRecipe(
        id="cp-v1-bld-14", ko="2연립 구룡 야시장 전당포·식당 밀집 블록",
        desc="실외기 클러스터와 양방향 돌출 네온 간판, 옥상 계단실·광고판이 밀집한 10×7 구룡 연립 상가.",
        tags=["사이버펑크", "구룡", "야시장", "연립상가", "2연립"],
        shape="rowhouse_2", w=10, h=7, wall="kowloon-shanty", roof="kowloon-tin", roof_h=3,
        unit_widths=(5, 5), unit_walls=("kowloon-shanty", "kowloon-shanty"),
        unit_roofs=("kowloon-tin", "tar-gravel"), unit_top_offsets=(0, 1),
        door_stamp="door-alley-shutter", door_dx=1,
        addons=[
            A("bay-cyber-tech", 2, 5), A("sign-fascia-cyan", 2, 4, px_offset_y=1),
            A("win-kowloon-cage", 1, 3), A("win-kowloon-cage", 3, 3), A("wall-ac-cluster", 2, 3),
            A("door-alley-shutter", 6, 5), A("bay-ramen-bar", 7, 5), A("sign-fascia-pink", 7, 4, px_offset_y=1),
            A("win-kowloon-cage", 6, 3), A("win-kowloon-cage", 8, 3),
            A("sign-blade-vertical", 0, 3), A("sign-blade-right", 9, 4),
            A("roof-billboard-frame", 1, 0, px_offset_y=6), A("roof-stair-bulkhead", 6, 1, px_offset_x=8, px_offset_y=2),
        ],
    ),
    BuildingRecipe(
        id="cp-v1-bld-15", ko="3연립 15칸 나이트마켓 종합 아케이드 블록",
        desc="라멘바·테크숍·리퍼닥 3개 동이 내화 기둥과 서로 다른 3/4 옥상으로 이어진 15×7 3연립 블록.",
        tags=["사이버펑크", "3연립", "아케이드", "야시장", "상점가"],
        shape="rowhouse_3", w=15, h=7, wall="kowloon-shanty", roof="kowloon-tin", roof_h=3,
        unit_widths=(5, 5, 5),
        unit_walls=("kowloon-shanty", "dark-polymer", "brutalist-concrete"),
        unit_roofs=("kowloon-tin", "solar-grid", "tar-gravel"),
        unit_top_offsets=(1, 0, 1),
        door_stamp="door-alley-shutter", door_dx=6,
        addons=[
            A("door-alley-shutter", 1, 5), A("bay-ramen-bar", 2, 5), A("sign-fascia-pink", 2, 4, px_offset_y=1),
            A("win-kowloon-cage", 1, 3), A("wall-ac-cluster", 3, 3),
            A("bay-cyber-tech", 7, 5), A("sign-fascia-cyan", 7, 4, px_offset_y=1),
            A("win-corp-ribbon", 6, 3), A("win-corp-ribbon", 8, 3),
            A("door-alley-shutter", 11, 5), A("bay-ripperdoc", 12, 5), A("sign-fascia-cyan", 12, 4, px_offset_y=1),
            A("win-corp-ribbon", 11, 3), A("wall-ac-cluster", 13, 3),
            A("roof-stair-bulkhead", 1, 1, px_offset_y=2), A("roof-billboard-frame", 6, 0, px_offset_y=6), A("roof-stair-bulkhead", 11, 1, px_offset_y=2),
        ],
    ),
    BuildingRecipe(
        id="cp-v1-bld-16", ko="3연립 14칸 네온 엔터테인먼트 스트리트",
        desc="콘비니·신스클럽·사이버카페 3개 상가가 일렬로 늘어선 14×7 네온 유흥 스트리트 블록.",
        tags=["사이버펑크", "3연립", "유흥가", "클럽", "상점가"],
        shape="rowhouse_3", w=14, h=7, wall="dark-polymer", roof="tar-gravel", roof_h=3,
        unit_widths=(5, 4, 5),
        unit_walls=("brutalist-concrete", "dark-polymer", "megacorp-curtainwall"),
        unit_roofs=("tar-gravel", "cyber-mansard", "solar-grid"),
        unit_top_offsets=(0, 0, 0),
        door_stamp="door-club-neon", door_dx=6,
        addons=[
            A("door-alley-shutter", 1, 5), A("bay-konbini", 2, 5), A("sign-fascia-cyan", 2, 4, px_offset_y=1),
            A("win-corp-ribbon", 1, 3), A("win-corp-ribbon", 3, 3),
            A("sign-fascia-pink", 6, 4, px_offset_y=2), A("win-holo-roundel", 6, 3),
            A("bay-cyber-tech", 10, 5), A("door-alley-shutter", 12, 5), A("sign-fascia-cyan", 10, 4, px_offset_y=1),
            A("win-corp-ribbon", 10, 3), A("win-corp-ribbon", 12, 3),
            A("sign-blade-vertical", 0, 3), A("sign-blade-right", 13, 3),
            A("roof-stair-bulkhead", 1, 0, px_offset_y=8), A("roof-hvac-chiller", 10, 0, px_offset_y=6),
        ],
    ),
    BuildingRecipe(
        id="cp-v1-bld-17", ko="3연립 16칸 메가코프 하층 상업 회랑",
        desc="가운데 6칸 커튼월 로비 동 양옆으로 5칸 콘크리트 상가 동이 대칭 배치된 16×8 연립 회랑.",
        tags=["사이버펑크", "3연립", "상업회랑", "메가코프", "대형"],
        shape="rowhouse_3", w=16, h=8, wall="megacorp-curtainwall", roof="copper-cooling", roof_h=3,
        unit_widths=(5, 6, 5),
        unit_walls=("brutalist-concrete", "megacorp-curtainwall", "brutalist-concrete"),
        unit_roofs=("tar-gravel", "copper-cooling", "tar-gravel"),
        unit_top_offsets=(1, 0, 1),
        door_stamp="door-corp-sliding", door_dx=6,
        addons=[
            A("door-alley-shutter", 1, 6), A("bay-ripperdoc", 2, 6), A("win-corp-ribbon", 1, 4), A("win-corp-ribbon", 3, 4),
            A("bay-konbini", 8, 6), A("sign-fascia-cyan", 6, 5, px_offset_y=1),
            A("win-corp-ribbon", 6, 3), A("win-corp-ribbon", 9, 3),
            A("bay-cyber-tech", 12, 6), A("door-alley-shutter", 14, 6), A("win-corp-ribbon", 12, 4), A("win-corp-ribbon", 14, 4),
            A("roof-stair-bulkhead", 1, 1, px_offset_y=2), A("roof-hvac-chiller", 7, 0, px_offset_y=6), A("roof-stair-bulkhead", 12, 1, px_offset_y=2),
        ],
    ),
    BuildingRecipe(
        id="cp-v1-bld-18", ko="2연립 11칸 중공업 냉각·바이오 클리닉 블록",
        desc="동파이프 열교환 옥상의 바이오 클리닉과 태양광 옥상의 테크 공방이 결합된 11×7 산업 연립.",
        tags=["사이버펑크", "2연립", "클리닉", "산업블록", "리퍼닥"],
        shape="rowhouse_2", w=11, h=7, wall="brutalist-concrete", roof="copper-cooling", roof_h=3,
        unit_widths=(6, 5), unit_walls=("brutalist-concrete", "dark-polymer"),
        unit_roofs=("copper-cooling", "solar-grid"), unit_top_offsets=(0, 0),
        door_stamp="door-corp-sliding", door_dx=1,
        addons=[
            A("bay-ripperdoc", 3, 5), A("sign-fascia-cyan", 3, 4, px_offset_y=1),
            A("win-corp-ribbon", 1, 3), A("win-corp-ribbon", 4, 3), A("wall-ac-cluster", 2, 3),
            A("door-alley-shutter", 7, 5), A("bay-cyber-tech", 8, 5), A("sign-fascia-pink", 8, 4, px_offset_y=1),
            A("win-corp-ribbon", 7, 3), A("win-corp-ribbon", 9, 3),
            A("roof-hvac-chiller", 1, 0, px_offset_y=6), A("roof-billboard-frame", 7, 0, px_offset_y=6),
        ],
    ),

    # 19..30: Multi-Wing (L_left, L_right, T_center, U_court) Plazas, Clubs, Trauma Centers & Syndicates
    BuildingRecipe(
        id="cp-v1-bld-19", ko="L자형 야시장 네온 아케이드 코너 상가",
        desc="연속된 L자형 3/4 타르 옥상 슬래브 아래 라멘바와 테크 쇼윈도·네온 간판이 마당을 감싸는 10×8 상가.",
        tags=["사이버펑크", "L자형", "야시장", "아케이드", "다중날개"],
        shape="L_left", w=10, h=8, wall="kowloon-shanty", roof="tar-gravel", roof_h=3, wing_w=4,
        door_stamp="door-club-neon", door_dx=1, door_dy=7,
        addons=[
            A("sign-fascia-pink", 1, 5, px_offset_y=2),
            A("bay-ramen-bar", 5, 4), A("bay-cyber-tech", 7, 4),
            A("win-vent-casement", 5, 3), A("wall-ac-cluster", 6, 3),
            A("sign-fascia-cyan", 7, 3, px_offset_y=2),
            A("roof-billboard-frame", 1, 2), A("roof-water-tank", 7, 0, px_offset_y=6),
        ],
    ),
    BuildingRecipe(
        id="cp-v1-bld-20", ko="ㄴ자형 트라우마 메디컬 응급 센터",
        desc="연속 ㄴ자형 태양광 옥상과 동쪽 응급동 정중앙 자동문, 본관 리퍼닥 진열창을 갖춘 10×8 메디컬 센터.",
        tags=["사이버펑크", "ㄴ자형", "트라우마센터", "병원", "다중날개"],
        shape="L_right", w=10, h=8, wall="brutalist-concrete", roof="solar-grid", roof_h=3, wing_w=4,
        door_stamp="door-corp-sliding", door_dx=7, door_dy=7,
        addons=[
            A("sign-fascia-cyan", 7, 5, px_offset_y=2),
            A("bay-ripperdoc", 1, 4), A("sign-fascia-cyan", 1, 3, px_offset_y=2),
            A("win-corp-ribbon", 4, 4), A("win-vent-casement", 4, 3),
            A("roof-hvac-chiller", 2, 0, px_offset_y=6), A("roof-holo-antenna", 7, 2),
        ],
    ),
    BuildingRecipe(
        id="cp-v1-bld-21", ko="L자형 크롬 신스웨이브 나이트클럽",
        desc="다크 폴리머 외벽과 L자형 장갑 맨사드 옥상, 마젠타·시안 클럽 포털과 홀로창이 빛나는 9×8 클럽.",
        tags=["사이버펑크", "L자형", "나이트클럽", "신스클럽", "다중날개"],
        shape="L_left", w=9, h=8, wall="dark-polymer", roof="cyber-mansard", roof_h=3, wing_w=4,
        door_stamp="door-club-neon", door_dx=5, door_dy=5,
        addons=[
            A("win-holo-roundel", 1, 5), A("sign-fascia-pink", 5, 3, px_offset_y=2),
            A("win-corp-ribbon", 7, 4), A("sign-blade-vertical", 0, 5),
            A("roof-billboard-frame", 1, 1, px_offset_y=8), A("roof-hvac-chiller", 5, 0, px_offset_y=4),
        ],
    ),
    BuildingRecipe(
        id="cp-v1-bld-22", ko="ㄴ자형 넷러너 데이터 신디케이트 지부",
        desc="커튼월과 동파이프 냉각 옥상이 ㄴ자로 이어지고 서버 냉각 칠러와 통신 안테나가 솟은 10×8 지부.",
        tags=["사이버펑크", "ㄴ자형", "신디케이트", "데이터센터", "다중날개"],
        shape="L_right", w=10, h=8, wall="megacorp-curtainwall", roof="copper-cooling", roof_h=3, wing_w=3,
        door_stamp="door-corp-sliding", door_dx=2, door_dy=5,
        addons=[
            A("bay-cyber-tech", 4, 4), A("sign-fascia-cyan", 2, 3, px_offset_y=2),
            A("win-corp-ribbon", 8, 6), A("win-vent-casement", 1, 4),
            A("roof-hvac-chiller", 1, 0, px_offset_y=6), A("roof-holo-antenna", 8, 2),
        ],
    ),
    BuildingRecipe(
        id="cp-v1-bld-23", ko="T자형 10칸 메가코프 리저널 플라자",
        desc="10칸 커튼월 본관 중앙으로 4칸 돌출 로비 날개와 연속 T자형 태양광 옥상이 뻗은 10×8 플라자.",
        tags=["사이버펑크", "T자형", "메가코프", "플라자", "다중날개"],
        shape="T_center", w=10, h=8, wall="megacorp-curtainwall", roof="solar-grid", roof_h=3, wing_w=4,
        door_stamp="door-corp-sliding", door_dx=4, door_dy=7,
        addons=[
            A("sign-fascia-cyan", 4, 5, px_offset_y=2),
            A("win-corp-ribbon", 1, 4), A("win-corp-ribbon", 8, 4),
            A("win-vent-casement", 1, 3), A("win-vent-casement", 8, 3),
            A("roof-hvac-chiller", 1, 0, px_offset_y=6), A("roof-hvac-chiller", 7, 0, px_offset_y=6),
            A("roof-holo-antenna", 4, 2),
        ],
    ),
    BuildingRecipe(
        id="cp-v1-bld-24", ko="T자형 10칸 사이버 바이오텍 연구 본부",
        desc="브루탈리즘 콘크리트와 연속 T자형 구리 냉각 옥상, 중앙 4칸 정문과 좌우 쇼윈도가 대칭인 10×8 본부.",
        tags=["사이버펑크", "T자형", "바이오텍", "연구소", "다중날개"],
        shape="T_center", w=10, h=8, wall="brutalist-concrete", roof="copper-cooling", roof_h=3, wing_w=4,
        door_stamp="door-corp-sliding", door_dx=4, door_dy=7,
        addons=[
            A("sign-fascia-cyan", 4, 5, px_offset_y=2),
            A("bay-ripperdoc", 0, 4, px_offset_x=8), A("bay-cyber-tech", 7, 4, px_offset_x=8),
            A("win-vent-casement", 1, 3), A("win-vent-casement", 8, 3),
            A("roof-hvac-chiller", 1, 0, px_offset_y=6), A("roof-water-tank", 8, 0, px_offset_y=6),
        ],
    ),
    BuildingRecipe(
        id="cp-v1-bld-25", ko="T자형 10칸 언더그라운드 아레나 클럽",
        desc="중앙 4칸 돌출 네온 클럽 입구 위로 대형 옥상 광고판이 솟고 좌우 날개가 대칭인 10×8 아레나.",
        tags=["사이버펑크", "T자형", "아레나", "클럽", "다중날개"],
        shape="T_center", w=10, h=8, wall="dark-polymer", roof="tar-gravel", roof_h=3, wing_w=4,
        door_stamp="door-club-neon", door_dx=4, door_dy=7,
        addons=[
            A("sign-fascia-pink", 4, 5, px_offset_y=2),
            A("win-corp-ribbon", 1, 4), A("win-corp-ribbon", 8, 4),
            A("sign-blade-vertical", 0, 3), A("sign-blade-right", 9, 3),
            A("roof-billboard-frame", 4, 2),
            A("roof-stair-bulkhead", 1, 0, px_offset_y=8), A("roof-holo-antenna", 8, 0, px_offset_y=6),
        ],
    ),
    BuildingRecipe(
        id="cp-v1-bld-26", ko="ㄷ자형 10칸 나이트마켓 중정 푸드코트",
        desc="좌우 3칸 날개와 중앙 4칸 안뜰을 연속 ㄷ자형 양철 옥상이 감싸고 라멘·콘비니가 마주 보는 10×8 상가.",
        tags=["사이버펑크", "ㄷ자형", "중정", "푸드코트", "다중날개"],
        shape="U_court", w=10, h=8, wall="kowloon-shanty", roof="kowloon-tin", roof_h=3, wing_w=3,
        door_stamp="door-club-neon", door_dx=4, door_dy=5,
        addons=[
            A("sign-fascia-pink", 4, 3, px_offset_y=2),
            A("bay-ramen-bar", 0, 6, px_offset_x=8), A("bay-konbini", 7, 6, px_offset_x=8),
            A("wall-ac-cluster", 1, 5), A("wall-ac-cluster", 8, 5),
            A("roof-water-tank", 1, 2), A("roof-billboard-frame", 4, 0, px_offset_y=6),
        ],
    ),
    BuildingRecipe(
        id="cp-v1-bld-27", ko="ㄷ자형 10칸 트라우마 메디컬 중앙 병원",
        desc="ㄷ자형 헬리데크 옥상과 4칸 응급 안뜰 정중앙 자동문, 좌우 병동 리본창이 대칭인 10×8 중앙 병원.",
        tags=["사이버펑크", "ㄷ자형", "병원", "헬리데크", "다중날개"],
        shape="U_court", w=10, h=8, wall="brutalist-concrete", roof="corp-helideck", roof_h=3, wing_w=3,
        door_stamp="door-corp-sliding", door_dx=4, door_dy=5,
        addons=[
            A("sign-fascia-cyan", 4, 3, px_offset_y=2),
            A("win-corp-ribbon", 1, 6), A("win-corp-ribbon", 8, 6),
            A("win-vent-casement", 1, 5), A("win-vent-casement", 8, 5),
            A("roof-holo-antenna", 1, 2), A("roof-holo-antenna", 8, 2),
        ],
    ),
    BuildingRecipe(
        id="cp-v1-bld-28", ko="ㄷ자형 12칸 대안뜰 테크 신디케이트 거래소",
        desc="6칸 개방 안뜰 정중앙 슬라이딩 정문과 좌우 사이버테크·리퍼닥 쇼윈도를 품은 12×8 대형 거래소.",
        tags=["사이버펑크", "ㄷ자형", "거래소", "신디케이트", "대형"],
        shape="U_court", w=12, h=8, wall="dark-polymer", roof="solar-grid", roof_h=3, wing_w=3,
        door_stamp="door-corp-sliding", door_dx=5, door_dy=5,
        addons=[
            A("bay-cyber-tech", 3, 4, px_offset_x=2), A("bay-ripperdoc", 7, 4, px_offset_x=-2),
            A("sign-fascia-cyan", 5, 3, px_offset_y=2),
            A("win-corp-ribbon", 1, 6), A("win-corp-ribbon", 10, 6),
            A("roof-hvac-chiller", 0, 1, px_offset_x=8), A("roof-billboard-frame", 9, 1, px_offset_x=6),
        ],
    ),
    BuildingRecipe(
        id="cp-v1-bld-29", ko="L자형 10칸 커튼월 금융 익스체인지 플라자",
        desc="서쪽 4칸 돌출 로비와 본관 커튼월이 연속 L자형 타르 옥상으로 결합된 10×8 금융 플라자.",
        tags=["사이버펑크", "L자형", "금융", "커튼월", "다중날개"],
        shape="L_left", w=10, h=8, wall="megacorp-curtainwall", roof="tar-gravel", roof_h=3, wing_w=4,
        door_stamp="door-corp-sliding", door_dx=1, door_dy=7,
        addons=[
            A("sign-fascia-cyan", 1, 5, px_offset_y=2),
            A("bay-konbini", 5, 4), A("win-corp-ribbon", 8, 4),
            A("roof-hvac-chiller", 1, 2), A("roof-stair-bulkhead", 6, 0, px_offset_y=8), A("roof-holo-antenna", 8, 0, px_offset_y=6),
        ],
    ),
    BuildingRecipe(
        id="cp-v1-bld-30", ko="ㄴ자형 10칸 사이버 보안 용병단 길드관",
        desc="장갑 다크 폴리머 외벽과 ㄴ자형 구리 냉각 옥상, 동쪽 4칸 날개 정문을 갖춘 10×8 용병단 본부.",
        tags=["사이버펑크", "ㄴ자형", "용병단", "보안", "다중날개"],
        shape="L_right", w=10, h=8, wall="dark-polymer", roof="copper-cooling", roof_h=3, wing_w=4,
        door_stamp="door-corp-sliding", door_dx=7, door_dy=7,
        addons=[
            A("sign-fascia-pink", 7, 5, px_offset_y=2),
            A("bay-cyber-tech", 1, 4), A("win-holo-roundel", 3, 3),
            A("roof-billboard-frame", 2, 0, px_offset_y=6), A("roof-hvac-chiller", 7, 2),
        ],
    ),

    # 31..34: Stepped Setback Megacorp Towers (setback_tower)
    BuildingRecipe(
        id="cp-v1-bld-31", ko="셋백 포디움 8칸 메가코프 지사 타워",
        desc="8칸 콘크리트 포디움 3/4 테라스 위로 6칸 커튼월 상층 타워와 태양광 옥상이 솟은 8×9 셋백 빌딩.",
        tags=["사이버펑크", "셋백타워", "메가코프", "고층", "커튼월"],
        shape="setback_tower", w=8, h=9, wall="brutalist-concrete", wall_top="megacorp-curtainwall",
        roof="solar-grid", roof_h=3, setback_x=1, podium_wall_h=2,
        door_stamp="door-corp-sliding", door_dx=3,
        addons=[
            A("bay-konbini", 1, 7), A("bay-cyber-tech", 5, 7),
            A("win-corp-ribbon", 2, 3), A("win-corp-ribbon", 5, 3),
            A("roof-hvac-chiller", 2, 0, px_offset_y=6), A("roof-holo-antenna", 5, 0, px_offset_y=6),
        ],
    ),
    BuildingRecipe(
        id="cp-v1-bld-32", ko="헬리데크 셋백 10칸 아라사카급 본사 타워",
        desc="10칸 장갑 포디움 위로 8칸 커튼월 상층부와 정중앙 H-패드 헬리데크가 대칭 정렬된 10×10 본사 타워.",
        tags=["사이버펑크", "셋백타워", "헬리데크", "본사", "메가코프"],
        shape="setback_tower", w=10, h=10, wall="dark-polymer", wall_top="megacorp-curtainwall",
        roof="corp-helideck", roof_h=3, setback_x=1, podium_wall_h=3, belt_y=1,
        door_stamp="door-corp-sliding", door_dx=4,
        addons=[
            A("bay-ripperdoc", 1, 8), A("bay-cyber-tech", 7, 8),
            A("sign-fascia-cyan", 4, 7, px_offset_y=2),
            A("win-holo-roundel", 4, 3),
            A("roof-holo-antenna", 2, 0, px_offset_y=4), A("roof-holo-antenna", 7, 0, px_offset_y=4),
        ],
    ),
    BuildingRecipe(
        id="cp-v1-bld-33", ko="구리 냉각 셋백 10칸 AI 메인프레임 타워",
        desc="양쪽 2칸 포디움 옥상 테라스 위로 6칸 메인프레임 냉각 코어 타워가 솟은 10×10 데이터 타워.",
        tags=["사이버펑크", "셋백타워", "데이터센터", "AI타워", "대형"],
        shape="setback_tower", w=10, h=10, wall="brutalist-concrete", wall_top="dark-polymer",
        roof="copper-cooling", roof_h=3, setback_x=2, podium_wall_h=3,
        door_stamp="door-corp-sliding", door_dx=4,
        addons=[
            A("sign-fascia-cyan", 4, 7, px_offset_y=2),
            A("win-corp-ribbon", 1, 8), A("win-corp-ribbon", 8, 8),
            A("wall-ac-cluster", 2, 7), A("wall-ac-cluster", 7, 7),
            A("win-holo-roundel", 4, 3),
            A("roof-hvac-chiller", 3, 0, px_offset_y=6), A("roof-holo-antenna", 6, 0, px_offset_y=4),
            A("roof-stair-bulkhead", 0, 5, px_offset_x=5, px_offset_y=2),
        ],
    ),
    BuildingRecipe(
        id="cp-v1-bld-34", ko="네온 빌보드 셋백 10칸 미디어 방송국 타워",
        desc="10칸 미디어 포디움과 6칸 장갑 맨사드 상층 타워, 대형 옥상 네온 스크린을 갖춘 10×9 방송국.",
        tags=["사이버펑크", "셋백타워", "방송국", "미디어", "빌보드"],
        shape="setback_tower", w=10, h=9, wall="dark-polymer", wall_top="megacorp-curtainwall",
        roof="cyber-mansard", roof_h=3, setback_x=2, podium_wall_h=2,
        door_stamp="door-club-neon", door_dx=4,
        addons=[
            A("bay-cyber-tech", 1, 7), A("bay-konbini", 7, 7),
            A("win-corp-ribbon", 3, 3), A("win-corp-ribbon", 6, 3),
            A("roof-hvac-chiller", 3, 0, px_offset_y=6), A("roof-holo-antenna", 6, 0, px_offset_y=4),
        ],
    ),

    # 35..38: Corner Penthouse Blocks (#35..#37) & Helideck Security Precinct (#38)
    BuildingRecipe(
        id="cp-v1-bld-35", ko="우측 직각 코너 펜트하우스 사이버 레지던스",
        desc="왼편 5칸 태양광 옥상 본관 옆으로 오른편 3칸 직각 코너 펜트하우스 탑이 1층 더 높이 솟은 8×7 레지던스.",
        tags=["사이버펑크", "펜트하우스", "레지던스", "코너타워", "아파트"],
        shape="corner_penthouse", w=8, h=7, wall="brutalist-concrete", roof="solar-grid", roof_h=3,
        right_penthouse=True,
        door_stamp="door-corp-sliding", door_dx=2,
        addons=[
            A("win-corp-ribbon", 1, 5), A("win-corp-ribbon", 4, 5, px_offset_x=-1),
            A("win-vent-casement", 1, 4), A("win-vent-casement", 4, 4, px_offset_x=-1),
            A("roof-stair-bulkhead", 1, 1, px_offset_y=6),
        ],
    ),
    BuildingRecipe(
        id="cp-v1-bld-36", ko="좌측 코너 펜트하우스 신디케이트 호텔",
        desc="왼편 3칸 다크 폴리머 펜트하우스 안테나 탑과 오른편 6칸 네온 클럽 호텔 본관이 맞물린 9×8 호텔.",
        tags=["사이버펑크", "펜트하우스", "호텔", "신디케이트", "코너타워"],
        shape="corner_penthouse", w=9, h=8, wall="dark-polymer", roof="cyber-mansard", roof_h=3, belt_y=1,
        left_penthouse=True,
        door_stamp="door-club-neon", door_dx=5,
        addons=[
            A("sign-fascia-pink", 5, 5, px_offset_y=2),
            A("win-corp-ribbon", 4, 4), A("win-corp-ribbon", 7, 4),
            A("win-corp-ribbon", 4, 6), A("win-corp-ribbon", 7, 6),
            A("roof-billboard-frame", 5, 1, px_offset_y=4),
        ],
    ),
    BuildingRecipe(
        id="cp-v1-bld-37", ko="양측 쌍펜트하우스 메가코프 커맨드 게이트",
        desc="양끝 직각 3칸 펜트하우스 타워와 중앙 4칸 커튼월·홀로그램 라운델·슬라이딩 정문이 대칭인 10×8 본관.",
        tags=["사이버펑크", "쌍펜트하우스", "메가코프", "사령부", "대형"],
        shape="corner_penthouse", w=10, h=8, wall="megacorp-curtainwall", roof="tar-gravel", roof_h=3,
        left_penthouse=True, right_penthouse=True,
        door_stamp="door-corp-sliding", door_dx=4,
        addons=[
            A("win-holo-roundel", 4, 4),
            A("sign-fascia-cyan", 4, 5, px_offset_y=2),
            A("roof-hvac-chiller", 4, 1, px_offset_y=6),
        ],
    ),
    BuildingRecipe(
        id="cp-v1-bld-38", ko="헬리데크 방호 흉벽 NCPD 치안 본부",
        desc="해저드·시안 안전 난간과 중앙 H-패드 헬리데크, 장갑 슬라이딩 정문을 갖춘 8×6 치안 기지.",
        tags=["사이버펑크", "치안본부", "경찰서", "헬리데크", "요새"],
        shape="helideck_precinct", w=8, h=6, wall="dark-polymer", roof="corp-helideck", roof_h=3, post_cols=(2, 5),
        door_stamp="door-corp-sliding", door_dx=3,
        addons=[
            A("sign-fascia-cyan", 3, 3, px_offset_y=2),
            A("win-corp-ribbon", 1, 4), A("win-corp-ribbon", 6, 4),
            A("win-vent-casement", 1, 3), A("win-vent-casement", 6, 3),
            A("roof-holo-antenna", 1, 0, px_offset_y=4), A("roof-holo-antenna", 6, 0, px_offset_y=4),
        ],
    ),

    # 39..42: Neon Glass Cyber-Mall Atriums (#39..#41, including conservatory_T) & Flagship Corner Penthouse (#42)
    BuildingRecipe(
        id="cp-v1-bld-39", ko="소형 6칸 대칭 네온 유리 아트리움 파빌리온",
        desc="8px 주기 강철 볼트 리브와 시안·마젠타 유리 외벽, 유리 아트리움 쌍문이 일치하는 6×5 사이버 파빌리온.",
        tags=["사이버펑크", "아트리움", "사이버몰", "유리온실", "소형"],
        shape="conservatory", w=6, h=5, wall="neon-atrium", roof="atrium-vault", roof_h=3,
        door_stamp="door-atrium-glass", door_dx=2,
    ),
    BuildingRecipe(
        id="cp-v1-bld-40", ko="장형 8칸 대칭 홀로그램 사이버몰 갤러리아",
        desc="네온 볼트 유리 지붕과 빛나는 아케이드 유리벽 정중앙에 아트리움 쌍문이 자리한 8×5 갤러리아.",
        tags=["사이버펑크", "아트리움", "갤러리아", "사이버몰", "장형"],
        shape="conservatory", w=8, h=5, wall="neon-atrium", roof="atrium-vault", roof_h=3,
        door_stamp="door-atrium-glass", door_dx=3,
    ),
    BuildingRecipe(
        id="cp-v1-bld-41", ko="T자형 10칸 대칭 중앙 볼트 네온 사이버몰 본관",
        desc="10칸 유리 볼트 본동과 4칸 중앙 돌출 아트리움 현관동이 45도 강철 골이음으로 맞물리는 10×7 사이버몰.",
        tags=["사이버펑크", "아트리움", "T자형", "사이버몰", "대형"],
        shape="conservatory_T", w=10, h=7, wall="neon-atrium", roof="atrium-vault", roof_h=3, wing_w=4,
        door_stamp="door-atrium-glass", door_dx=4, door_dy=6,
    ),
    BuildingRecipe(
        id="cp-v1-bld-42", ko="우측 커튼월 펜트하우스 총괄 신디케이트 타워",
        desc="왼편 6칸 콘크리트·커튼월 본관과 오른편 동재질 직각 코너 펜트하우스·케이블 띠장이 일체화된 9×8 총괄 관저.",
        tags=["사이버펑크", "펜트하우스", "신디케이트", "총괄본부", "플래그십"],
        shape="corner_penthouse", w=9, h=8, wall="brutalist-concrete", wall_top="megacorp-curtainwall",
        roof="copper-cooling", roof_h=3, belt_y=1, right_penthouse=True,
        door_stamp="door-corp-sliding", door_dx=2,
        addons=[
            A("sign-fascia-cyan", 2, 5, px_offset_y=2),
            A("win-corp-ribbon", 1, 6), A("win-corp-ribbon", 4, 6),
            A("win-corp-ribbon", 1, 4), A("win-corp-ribbon", 2, 4), A("win-corp-ribbon", 3, 4), A("win-corp-ribbon", 4, 4),
            A("roof-hvac-chiller", 1, 1, px_offset_y=6), A("roof-billboard-frame", 3, 1, px_offset_x=4, px_offset_y=4),
        ],
    ),
]


def _resolve_stamp_image(bank: CPModularBank, stamp_name: str) -> Image.Image:
    if stamp_name == "sign-blade-right":
        return bank.sign_blade_right
    if stamp_name == "roof-stair-bulkhead":
        return bank.stair_bulkhead
    return bank.stamps[stamp_name]


def _verify_pier_and_collision_rules(recipe: BuildingRecipe, bank: CPModularBank) -> None:
    """CP-01 / CP-02 / CP-03 programmatic gate:
    1) Zero opaque pixel overlap between ANY two addons or between ANY addon and the main door!
    2) Zero addon/door pixels overwriting outer 4px wall corner columns (x=0..3, x=W*16-4..W*16-1),
       except sign-blade-vertical/right's intentional 1px inner-cheek bolt at x=3 / x=W*16-4 (x=0..2 & W*16-3..W*16-1 untouched)!
    3) Zero addon/door pixels overwriting rowhouse shared 4px fire-piers (seam_x*16 - 2 .. seam_x*16 + 1)!
    4) Zero addon/door pixels overwriting corner_penthouse 3px cast shadows!
    """
    W_px, H_px = recipe.w * T, recipe.h * T
    occ: dict[tuple[int, int], str] = {}

    # Compute rowhouse fire-pier x columns & corner penthouse shadow x columns
    fire_pier_xs: set[int] = set()
    if recipe.shape in ("rowhouse_2", "rowhouse_3"):
        n_u = 2 if recipe.shape == "rowhouse_2" else 3
        widths = list(recipe.unit_widths)
        sx_tile = 0
        for u_i in range(n_u - 1):
            sx_tile += widths[u_i]
            for px_f in range(sx_tile * T - 2, sx_tile * T + 2):
                fire_pier_xs.add(px_f)

    penthouse_shadow_xs: set[int] = set()
    if recipe.shape == "corner_penthouse":
        if recipe.left_penthouse:
            penthouse_shadow_xs.update((48, 49, 50))
        if recipe.right_penthouse:
            rx0 = (recipe.w - 3) * T
            penthouse_shadow_xs.update((rx0 - 3, rx0 - 2, rx0 - 1))

    # Build list of (label, stamp_name, stamp_im, px0, py0)
    placements: list[tuple[str, str, Image.Image, int, int]] = []
    for i, ad in enumerate(recipe.addons):
        sim = _resolve_stamp_image(bank, ad.stamp)
        placements.append((f"addon[{i}]:{ad.stamp}@({ad.dx},{ad.dy})", ad.stamp, sim, ad.dx * T + ad.px_offset_x, ad.dy * T + ad.px_offset_y))

    door_im = bank.stamps[recipe.door_stamp]
    door_h = door_im.height // T
    door_dy = recipe.door_dy if recipe.door_dy is not None else (recipe.h - 1)
    placements.append((f"door:{recipe.door_stamp}@({recipe.door_dx},{door_dy})", recipe.door_stamp, door_im, recipe.door_dx * T, (door_dy - door_h + 1) * T))

    for label, sname, sim, px0, py0 in placements:
        spx = sim.load()
        assert spx is not None
        is_roof_item = sname.startswith("roof-")
        is_blade_l = (sname == "sign-blade-vertical")
        is_blade_r = (sname == "sign-blade-right")

        for ly in range(sim.height):
            for lx in range(sim.width):
                if spx[lx, ly][3] == 0:
                    continue
                gx_p, gy_p = px0 + lx, py0 + ly
                if not (0 <= gx_p < W_px and 0 <= gy_p < H_px):
                    raise RuntimeError(f"{recipe.id} {label}: opaque pixel out of bounds at ({gx_p},{gy_p})")

                prev = occ.get((gx_p, gy_p))
                if prev is not None:
                    raise RuntimeError(f"{recipe.id}: pixel collision at ({gx_p},{gy_p}) between {prev} and {label}")
                occ[(gx_p, gy_p)] = label

                if gx_p in fire_pier_xs:
                    raise RuntimeError(f"{recipe.id} {label}: overwrites shared 4px fire-pier at x={gx_p}")

                if gx_p in penthouse_shadow_xs:
                    raise RuntimeError(f"{recipe.id} {label}: overwrites 3px corner-penthouse cast shadow at x={gx_p}")

                if not is_roof_item:
                    l_lim = 3 if is_blade_l else 4
                    r_lim = 3 if is_blade_r else 4
                    if gx_p < l_lim or gx_p >= W_px - r_lim:
                        raise RuntimeError(f"{recipe.id} {label}: overwrites outer 4px corner column at x={gx_p} (W_px={W_px})")


def verify_all_assembled(assembled: list[AssembledBuilding], bank: CPModularBank | None = None) -> None:
    """Strict palette/alpha/pure-black + outside-polygon transparency + pier/collision verification on all 42!"""
    if len(assembled) != 42:
        raise RuntimeError(f"Expected 42 assembled buildings, got {len(assembled)}")
    if bank is None:
        bank = CPModularBank()
    seen_ids: set[str] = set()
    with tempfile.TemporaryDirectory(prefix="cp_v1_verify_") as td:
        tdir = Path(td)
        for idx, ab in enumerate(assembled, start=1):
            exp_id = f"cp-v1-bld-{idx:02d}"
            if ab.recipe.id != exp_id or exp_id in seen_ids:
                raise RuntimeError(f"Unexpected or duplicate id {ab.recipe.id} (expected {exp_id})")
            seen_ids.add(exp_id)

            _verify_pier_and_collision_rules(ab.recipe, bank)

            out_tmp = tdir / f"{ab.recipe.id}.png"
            ab.image.save(out_tmp, format="PNG")
            rep = verify_sprite(out_tmp, ALLOWED_RGB, forbid_pure_black=True)
            if not rep.ok:
                raise RuntimeError(
                    f"{ab.recipe.id} failed verify_sprite: pv={rep.palette_violations} "
                    f"av={rep.alpha_violations} black={rep.pure_black_pixels} errors={rep.errors}"
                )

            # Verify 100% transparent outside-polygon forecourt & sky-step cells!
            px = ab.image.load()
            assert px is not None
            for gx, gy in ab.outside_cells:
                for ly in range(T):
                    for lx in range(T):
                        if px[gx * T + lx, gy * T + ly][3] != 0:
                            raise RuntimeError(
                                f"{ab.recipe.id}: non-transparent pixel inside outside_cell ({gx},{gy}) at +({lx},{ly})"
                            )

            # Verify door stays within building width & valid polygon cell
            if not (0 <= ab.door_dx and ab.door_dx + ab.door_w <= ab.recipe.w):
                raise RuntimeError(f"{ab.recipe.id}: door out of horizontal bounds")
            for dx_k in range(ab.door_dx, ab.door_dx + ab.door_w):
                if (dx_k, ab.door_dy) in ab.outside_cells:
                    raise RuntimeError(f"{ab.recipe.id}: door overlaps transparent outside_cell ({dx_k},{ab.door_dy})")


def _load_font(size: int = 11) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for candidate in (
        "/usr/share/fonts/truetype/nanum/NanumSquareB.ttf",
        "/home/main/.local/share/fonts/NanumSquareB.ttf",
        "/home/main/.local/share/fonts/NanumGothicBold.ttf",
        "/home/main/.local/share/fonts/noto-kr/NotoSansKR-Bold.otf",
    ):
        if os.path.exists(candidate):
            try:
                return ImageFont.truetype(candidate, size)
            except Exception:
                pass
    return ImageFont.load_default()


def render_42_grid_preview(assembled: list[AssembledBuilding], out_path: Path) -> None:
    """Render 7x6 wide grid preview of all 42 buildings to /tmp/cp_v1_42blds_preview.png."""
    cols, rows = 7, 6
    scale = 2
    pad = 14
    font = _load_font(11)

    col_widths = [0] * cols
    row_heights = [0] * rows
    for idx, ab in enumerate(assembled):
        c, r = idx % cols, idx // cols
        cw = max(180, ab.image.width * scale + 16)
        ch = ab.image.height * scale + 30
        col_widths[c] = max(col_widths[c], cw)
        row_heights[r] = max(row_heights[r], ch)

    sheet_w = pad + sum(w + pad for w in col_widths)
    sheet_h = pad + sum(h + pad for h in row_heights)
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (20, 18, 31, 255))
    draw = ImageDraw.Draw(sheet)

    cy = pad
    for r in range(rows):
        cx = pad
        for c in range(cols):
            idx = r * cols + c
            ab = assembled[idx]
            cw, ch = col_widths[c], row_heights[r]
            draw.rectangle([cx, cy, cx + cw, cy + ch], fill=(31, 29, 46, 255), outline=(68, 74, 102, 255))
            num = ab.recipe.id.split("-")[-1]
            label = f"#{num} {ab.recipe.w}x{ab.recipe.h} {ab.recipe.ko[:12]}"
            draw.text((cx + 6, cy + 6), label, fill=(226, 236, 244, 255), font=font)
            iw, ih = ab.image.width * scale, ab.image.height * scale
            up = ab.image.resize((iw, ih), Image.Resampling.NEAREST)
            sx = cx + (cw - iw) // 2
            sy = cy + ch - ih - 6
            sheet.alpha_composite(up, (sx, sy))
            cx += cw + pad
        cy += row_heights[r] + pad

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")
    print(f"OK {out_path} ({sheet.width}x{sheet.height}, 7x6 grid)")


def render_4x_quadrant_sheet(subset: list[AssembledBuilding], out_path: Path, title: str) -> None:
    """Render crisp 4x nearest-neighbor VQA audit quadrant sheet with checkerboard transparency!"""
    scale = 4
    pad = 18
    max_row_w = 2640
    font = _load_font(11)

    x = pad
    y = 40
    row_h = 0
    placed: list[tuple[int, int, int, int, AssembledBuilding]] = []
    for ab in subset:
        iw, ih = ab.image.width * scale, ab.image.height * scale
        cw, ch = max(240, iw + 24), ih + 38
        if x > pad and x + cw + pad > max_row_w:
            x = pad
            y += row_h + pad
            row_h = 0
        placed.append((x, y, cw, ch, ab))
        x += cw + pad
        row_h = max(row_h, ch)

    sheet_w = max(x + pad, max(px + cw + pad for px, _, cw, _, _ in placed))
    sheet_h = y + row_h + pad
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (18, 17, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((pad, 12), title, fill=(164, 220, 192, 255), font=font)

    for cx, cy, cw, ch, ab in placed:
        draw.rectangle([cx, cy, cx + cw, cy + ch], fill=(28, 27, 41, 255), outline=(84, 92, 124, 255))
        iw, ih = ab.image.width * scale, ab.image.height * scale
        sx = cx + (cw - iw) // 2
        sy = cy + 28
        for by in range(sy, sy + ih, 16):
            for bx in range(sx, sx + iw, 16):
                if ((bx - sx) // 16 + (by - sy) // 16) % 2 == 1:
                    draw.rectangle(
                        [bx, by, min(sx + iw - 1, bx + 15), min(sy + ih - 1, by + 15)],
                        fill=(36, 35, 52, 255),
                    )
        num = ab.recipe.id.split("-")[-1]
        hdr = f"#{num} [{ab.recipe.shape}] {ab.recipe.w}x{ab.recipe.h} — {ab.recipe.ko}"
        draw.text((cx + 8, cy + 8), hdr, fill=(238, 242, 246, 255), font=font)
        up = ab.image.resize((iw, ih), Image.Resampling.NEAREST)
        sheet.alpha_composite(up, (sx, sy))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")
    print(f"OK {out_path} ({sheet.width}x{sheet.height}, {len(subset)} blds @ 4x)")


def main() -> None:
    bank = CPModularBank()
    assembled = [assemble_building_recipe(r, bank) for r in BUILDING_RECIPES_42]
    verify_all_assembled(assembled, bank)
    print("VERIFIED 42/42 Cyberpunk Buildings: pv=0, av=0, black=0, piers/corners/collisions=0, outside-polygon=100% transparent!")

    render_42_grid_preview(assembled, Path("/tmp/cp_v1_42blds_preview.png"))
    quadrants = [
        (assembled[0:11], Path("/tmp/cp_audit_q1.png"), "Q1 (#01..#11): 구룡 골목 상가·리퍼닥·콘비니·단차 연립"),
        (assembled[11:22], Path("/tmp/cp_audit_q2.png"), "Q2 (#12..#22): 2·3연립 사이버 블록 & L자·ㄴ자 아케이드/센터"),
        (assembled[22:32], Path("/tmp/cp_audit_q3.png"), "Q3 (#23..#32): T자·ㄷ자 중정 플라자 & 셋백 메가코프 타워"),
        (assembled[32:42], Path("/tmp/cp_audit_q4.png"), "Q4 (#33..#42): 셋백 타워·코너 펜트하우스·헬리데크·사이버몰 아트리움"),
    ]
    for sub, qpath, qtitle in quadrants:
        render_4x_quadrant_sheet(sub, qpath, qtitle)


if __name__ == "__main__":
    main()
