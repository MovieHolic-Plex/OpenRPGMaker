#!/usr/bin/env python3
"""Deterministic Tile-Modular Steampunk Building Assembler & 40 VQA-Verified Recipes
for steampunk-ogv2-v2 (`sp-v2-house-01` .. `sp-v2-house-40`).

Mirrors all Round-5 VQA invariants from wizarding-ogv2-v5:
  1. 8px Grounded Plinth Protection (all 2-tile windows clear y=0..3 eave shadow & end sill at y=23).
  2. NO Floating Gables (every gable seats flush on wall_top_tile_y * 16 - 1 & samples real wall texture).
  3. NO Cylindrical Grain-Silo Towers (stepped orthogonal 3-tile-wide 48px clocktower/belfry pavilions).
  4. Multi-Wing (L_left, L_right, T_center, U_court) converged 45-deg valleys & 100% transparent forecourts.
  5. Zero Pilaster / Corner Quoin Collisions (programmatically audited across all 40 recipes).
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
    darken_px,
    verify_sprite,
)

T = 16

ROOF_RAMP_MAP: dict[str, str] = {
    "soot-slate": "kawara",
    "verdigris-copper": "verdigris_mint",
    "rusted-iron": "steel",
    "mansard-lead": "ibushi",
    "crimson-tile": "brick",
    "sawtooth-glass": "kawara",
    "welsh-plum-slate": "plum_slate",
    "burnished-copper-seam": "burnished_copper",
    "prussian-mansard": "prussian_iron",
    "emerald-glazed-tile": "british_racing_green",
}


def _load_crop_grid(stem: str) -> list[list[Image.Image]]:
    im = Image.open(MODULAR_DIR / f"{stem}.png").convert("RGBA")
    cols, rows = im.width // T, im.height // T
    return [
        [im.crop((cx * T, ry * T, (cx + 1) * T, (ry + 1) * T)) for cx in range(cols)]
        for ry in range(rows)
    ]


def _make_victorian_small_sash() -> Image.Image:
    """16x16 Portland-framed upper Victorian sash window with cool reflective sapphire glass (0% yellow!)."""
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = im.load()
    assert px is not None
    for x in range(3, 13):
        px[x, 5] = R("prussian_iron", 0) if x in (3, 12) else R("portland_ivory", 10 if x < 9 else 7)
        px[x, 6] = R("prussian_iron", 0) if x in (3, 12) else R("portland_ivory", 8 if x < 9 else 6)
    for y in range(7, 14):
        px[3, y] = R("prussian_iron", 0)
        px[4, y] = R("portland_ivory", 9)
        px[11, y] = R("portland_ivory", 6)
        px[12, y] = R("prussian_iron", 0)
        for x in range(5, 11):
            if y == 10:
                px[x, y] = R("portland_ivory", 8)
            elif x == 7 and y < 10:
                px[x, y] = R("portland_ivory", 7)
            else:
                c = R("coolwhite", 5) if (x == 6 and y == 8) else (R("stained_sapphire", 8) if y in (8, 9) else R("stained_sapphire", 6))
                px[x, y] = c
    for x in range(2, 14):
        px[x, 14] = R("prussian_iron", 0) if x in (2, 13) else R("portland_ivory", 10 if x < 9 else 7)
    for x in range(3, 13):
        px[x, 15] = R("stone", 2 if x < 9 else 0)
    return im


ALL_WALL_KEYS = (
    "victorian-brick",
    "brass-iron",
    "soot-ashlar",
    "timber-industrial",
    "copper-arcade",
    "bath-honey-stone",
    "oxblood-glazed",
    "prussian-enamel-iron",
    "racing-green-arcade",
    "burnished-copper-plate",
    "sage-half-timber",
    "portland-imperial",
)

ALL_ROOF_KEYS = (
    "soot-slate",
    "verdigris-copper",
    "rusted-iron",
    "mansard-lead",
    "crimson-tile",
    "sawtooth-glass",
    "welsh-plum-slate",
    "burnished-copper-seam",
    "prussian-mansard",
    "emerald-glazed-tile",
    "copper-vault",
)


class SPModularBank:
    def __init__(self) -> None:
        self.walls = {k: _load_crop_grid(f"sp-v2-wall-{k}") for k in ALL_WALL_KEYS}
        self.wall_sheets = {
            k: Image.open(MODULAR_DIR / f"sp-v2-wall-{k}.png").convert("RGBA")
            for k in ALL_WALL_KEYS
            if k != "copper-arcade"
        }
        self.jetty = _load_crop_grid("sp-v2-band-brass-girder")[0]
        self.girder = self.jetty
        self.parapet = _load_crop_grid("sp-v2-parapet-iron-rail")[0]
        self.roofs = {k: _load_crop_grid(f"sp-v2-roof-{k}") for k in ALL_ROOF_KEYS}
        self.stamps = {
            k: Image.open(MODULAR_DIR / f"sp-v2-{k}.png").convert("RGBA")
            for k in (
                "win-factory-arch",
                "win-victorian-sash",
                "win-brass-clock",
                "win-brass-porthole",
                "bay-clockmaker",
                "bay-automaton",
                "bay-apothecary",
                "bay-bakery",
                "bay-bookshop",
                "bay-haberdasher",
                "door-iron-double",
                "door-victorian-pub",
                "door-shop-brass",
                "door-arcade-glass",
                "roof-dormer",
                "roof-smokestack-brick",
                "roof-exhaust-brass",
                "wall-steam-pipe",
                "turret-belfry-copper",
                "sign-gear-hanging",
            )
        }
        self.small_sash_win = _make_victorian_small_sash()
        self.sign_right_mount = self.stamps["sign-gear-hanging"].transpose(Image.Transpose.FLIP_LEFT_RIGHT)


V2ModularBank = SPModularBank


@dataclass(frozen=True)
class AddonPlacement:
    stamp: str  # stamp key, or "win-small-sash", or "sign-right"
    dx: int
    dy: int
    px_offset_x: int = 0


@dataclass(frozen=True)
class HouseRecipe:
    id: str
    ko: str
    desc: str
    tags: list[str]
    shape: str  # rect | gable | rowhouse_2 | rowhouse_3 | L_left | L_right | T_center | U_court | parapet_keep | conservatory | conservatory_T
    w: int
    h: int
    wall: str
    roof: str
    roof_h: int = 3
    wing_w: int = 3
    jetty_y: int | None = None
    wall_top: str | None = None
    mid_unit_wall: str | None = None
    right_unit_wall: str | None = None
    secondary_roof: str | None = None
    tertiary_roof: str | None = None
    unit_gable: bool = True
    post_cols: tuple[int, ...] = ()
    stud_seams: tuple[int, ...] = ()
    h_beam_rows: tuple[int, ...] = ()
    left_turret: bool = False
    right_turret: bool = False
    turret_clock: bool = True
    door_stamp: str = "door-shop-brass"
    door_dx: int = 1
    door_dy: int | None = None
    fascia_ramp: str | None = None
    addons: list[AddonPlacement] = field(default_factory=list)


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
    bank: SPModularBank,
    wall_key: str,
    x0: int,
    y0: int,
    bw: int,
    bh: int,
    *,
    jetty_rel_y: int | None = None,
    top_wall_key: str | None = None,
    post_cols: tuple[int, ...] = (),
    left_outer_corner: bool = True,
    right_outer_corner: bool = True,
) -> None:
    for ry in range(bh):
        cur_key = top_wall_key if (top_wall_key and jetty_rel_y is not None and ry < jetty_rel_y) else wall_key
        wgrid = bank.walls[cur_key]
        if jetty_rel_y is not None and ry == jetty_rel_y:
            for rx in range(bw):
                jc = 0 if (rx == 0 and left_outer_corner) else (2 if (rx == bw - 1 and right_outer_corner) else 1)
                _paste(canvas, bank.jetty[jc], x0 + rx, y0 + ry)
            continue
        if cur_key == "copper-arcade":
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


def _paint_industrial_studs_and_beams(
    canvas: Image.Image,
    stud_seams: tuple[int, ...],
    h_beam_rows: tuple[int, ...],
    wall_y0_tile: int,
    y_bot_px: int,
    W: int,
) -> None:
    """Add crisp 2px iron-bolted timber studs at empty tile seams & lintel beams on timber-industrial walls."""
    cpx = canvas.load()
    assert cpx is not None
    y_top = wall_y0_tile * T + 3
    for sx_tile in stud_seams:
        px_l = sx_tile * T - 1
        px_r = sx_tile * T
        for py in range(y_top, y_bot_px):
            bolt = (py % 10 == 4)
            if 0 <= px_l < canvas.width:
                cpx[px_l, py] = R("tarnished_silver", 9) if bolt else R("wood", 3)
            if 0 <= px_r < canvas.width:
                cpx[px_r, py] = R("kuro", 1) if bolt else R("darkwood", 2)
    for hy_tile in h_beam_rows:
        py0 = hy_tile * T
        for px in range(3, W * T - 3):
            cpx[px, py0] = R("wood", 4) if (px % 8 != 4) else R("tarnished_silver", 9)
            cpx[px, py0 + 1] = R("darkwood", 2)


def _paint_party_wall_pier_and_firewall(
    canvas: Image.Image,
    wall_key: str,
    seam_tile_x: int,
    rh_tiles: int,
    H_tiles: int,
) -> None:
    """Draw a 4px shared party-wall pier AND continuous stepped stone/brass roof firewall coping across seam."""
    cpx = canvas.load()
    assert cpx is not None
    seam_px = seam_tile_x * T

    # 1) Stepped stone & copper-capped roof party-wall firewall coping (py = 2 .. rh*T - 1)
    for py in range(2, rh_tiles * T):
        if py == 2:
            cols = (R("prussian_iron", 0), R("prussian_iron", 0), R("prussian_iron", 0), R("prussian_iron", 0))
        elif py == 3:
            cols = (R("prussian_iron", 1), R("portland_ivory", 10), R("portland_ivory", 7), R("prussian_iron", 1))
        else:
            step = (py % 4 == 0)
            cols = (
                R("ibushi", 2),
                R("stone", 4 if step else 6),
                R("stone", 3 if step else 4),
                R("prussian_iron", 1),
            )
        for dx, col in enumerate(cols):
            cpx[seam_px - 2 + dx, py] = col

    # 2) Shared wall pier (py = rh*T .. H*T - 1)
    y0_px, y1_px = rh_tiles * T, H_tiles * T
    for y in range(y0_px, y1_px):
        if y == y1_px - 1:
            cols = (R("prussian_iron", 0), R("prussian_iron", 0), R("prussian_iron", 0), R("prussian_iron", 0))
        elif y >= y1_px - 8:
            cols = (R("stone", 4), R("pavement", 3), R("pavement", 2), R("prussian_iron", 1))
        elif wall_key == "timber-industrial":
            cols = (R("walnut_burl", 6), R("darkwood", 3), R("darkwood", 2), R("prussian_iron", 1))
        elif wall_key == "brass-iron":
            riv = (y % 6 == 2)
            cols = (R("tarnished_silver", 10) if riv else R("burnished_copper", 7), R("burnished_copper", 5), R("steel", 2), R("prussian_iron", 1))
        else:
            cols = (R("stone", 5), R("stone", 4), R("ibushi", 3), R("ibushi", 1))
        if y < y0_px + 3:
            cols = tuple(darken_px(c, 2) for c in cols)  # type: ignore[assignment]
        for dx, col in enumerate(cols):
            cpx[seam_px - 2 + dx, y] = col


def _roof_trim_pair(roof_key: str) -> tuple[RGBA, RGBA]:
    if roof_key in ("verdigris-copper", "burnished-copper-seam", "emerald-glazed-tile"):
        return R("burnished_copper", 8), R("burnished_copper", 5)
    if roof_key == "welsh-plum-slate":
        return R("lavender_ashlar", 9), R("lavender_ashlar", 6)
    if roof_key in ("mansard-lead", "prussian-mansard"):
        return R("portland_ivory", 9), R("portland_ivory", 6)
    if roof_key in ("rusted-iron", "sawtooth-glass"):
        return R("steel", 5), R("steel", 3)
    return R("stone", 6), R("stone", 4)


def _paint_wall_matched_gable(
    canvas: Image.Image,
    bank: SPModularBank,
    wall_key: str,
    roof_key: str,
    x0_tile: int,
    rw_tiles: int,
    wall_top_tile_y: int,
) -> tuple[int, int]:
    """Seat a symmetric pointed steampunk gable FLUSH on top of `wall_top_tile_y` (gy_bot = wall_top_tile_y * 16 - 1).
    Leaves >= 5px clear margin inside 3-wide wings and samples real wall texture!
    """
    wsheet = bank.wall_sheets.get(wall_key, bank.wall_sheets["soot-ashlar"])
    wpx = wsheet.load()
    cpx = canvas.load()
    assert wpx is not None and cpx is not None

    is_timber = wall_key == "timber-industrial"
    is_brass_wall = wall_key == "brass-iron"
    hi_trim, sh_trim = _roof_trim_pair(roof_key)

    gw = min(40, rw_tiles * T - 10)
    if gw % 2 == 1:
        gw -= 1
    gx0 = x0_tile * T + (rw_tiles * T - gw) // 2
    gy_bot = wall_top_tile_y * T - 1
    gh = min(24, max(19, gw * 3 // 5))
    gy_top = gy_bot - gh + 1
    cx_mid = gx0 + gw // 2

    for dy in range(gh):
        py = gy_top + dy
        if py < 2 or py >= canvas.height:
            continue
        hw = 1 + (dy * (gw // 2 - 1)) // (gh - 1)
        xl = cx_mid - hw
        xr = cx_mid + hw - 1

        for px in range(xl, xr + 1):
            if not (0 <= px < canvas.width):
                continue
            d_edge = min(px - xl, xr - px)
            if dy >= gh - 3:
                if px in (xl, xr):
                    cpx[px, py] = R("darkwood", 0) if is_timber else R("kuro", 0)
                elif dy == gh - 3:
                    cpx[px, py] = R("burnished_copper", 7) if is_brass_wall else (R("walnut_burl", 6) if is_timber else hi_trim)
                elif dy == gh - 2:
                    riv = (px % 5 == 0)
                    cpx[px, py] = R("tarnished_silver", 10) if riv else (R("darkwood", 2) if is_timber else sh_trim)
                else:
                    cpx[px, py] = R("darkwood", 0) if is_timber else R("prussian_iron", 0)
            elif d_edge == 0:
                cpx[px, py] = R("darkwood", 0) if is_timber else R("prussian_iron", 0)
            elif d_edge in (1, 2):
                if is_timber:
                    cpx[px, py] = R("walnut_burl", 6 if px < cx_mid else 4) if d_edge == 1 else R("darkwood", 2)
                elif is_brass_wall:
                    cpx[px, py] = R("burnished_copper", 8 if px < cx_mid else 6) if d_edge == 1 else R("burnished_copper", 4)
                else:
                    cpx[px, py] = (hi_trim if px < cx_mid else sh_trim) if d_edge == 1 else R("ibushi", 2)
            elif d_edge == 3:
                base_c = wpx[16 + (px % 16), 16 + (py % 16)]
                cpx[px, py] = darken_px(base_c, 2)
            else:
                base_c = wpx[16 + (px % 16), 16 + (py % 16)]
                if is_timber and (px in (cx_mid - 1, cx_mid)):
                    base_c = R("darkwood", 3 if px == cx_mid - 1 else 2)
                cpx[px, py] = base_c

    # Silver/copper-rimmed cool sapphire attic oculus (wy0 = gy_bot - 13, 0% yellow!)
    wy0 = gy_bot - 13
    for wy in range(wy0, wy0 + 7):
        whw = 2 if wy in (wy0, wy0 + 6) else 3
        for wx in range(cx_mid - whw, cx_mid + whw):
            if wy == wy0 + 6:
                cpx[wx, wy] = R("portland_ivory", 8)
            elif wx in (cx_mid - whw, cx_mid + whw - 1) or wy == wy0:
                cpx[wx, wy] = R("tarnished_silver", 10 if wx < cx_mid else 7)
            elif wx == cx_mid - 1 or wy == wy0 + 3:
                cpx[wx, wy] = R("prussian_iron", 1)
            else:
                cpx[wx, wy] = R("coolwhite", 5) if (wy == wy0 + 2 and wx < cx_mid) else R("stained_sapphire", 8)

    if gy_top - 1 >= 1:
        cpx[cx_mid - 1, gy_top - 1] = R("tarnished_silver", 11)
        cpx[cx_mid, gy_top - 1] = R("burnished_copper", 7)
    return cx_mid, gy_top


def _paint_pitched_roof_box(
    canvas: Image.Image,
    bank: SPModularBank,
    roof_key: str,
    x0: int,
    y0: int,
    rw: int,
    rh: int,
) -> None:
    rgrid = bank.roofs[roof_key]
    for ry in range(rh):
        rrow = 0 if ry == 0 else (2 if ry == rh - 1 else 1)
        for rx in range(rw):
            rcol = 0 if rx == 0 else (2 if rx == rw - 1 else 1)
            _paste(canvas, rgrid[rrow][rcol], x0 + rx, y0 + ry)


def _paint_parapet_flat_roof(
    canvas: Image.Image,
    bank: SPModularBank,
    wall_key: str,
    W: int,
    rh: int,
) -> None:
    """True 3/4 flat steel/stone boiler roof deck with wrought-iron parapet railing."""
    cpx = canvas.load()
    assert cpx is not None
    is_iron = wall_key == "brass-iron"
    deck_ramp = "steel" if is_iron else "pavement"
    ptiles = bank.parapet

    # Paved steel/stone roof terrace across y = 7 .. rh*T - 1, x = 0 .. W*T - 1
    for y in range(7, rh * T):
        for x in range(W * T):
            if x in (0, W * T - 1):
                cpx[x, y] = R("kuro", 0)
            elif x in (1, 2, 3) or x in (W * T - 4, W * T - 3, W * T - 2):
                cpx[x, y] = R(deck_ramp, 4 if x < W * T // 2 else 3)
            elif (y % 6 == 0) or ((x + (y // 6) * 4) % 8 == 0):
                cpx[x, y] = R("kuro", 2) if is_iron else R("pavement", 2)
            elif is_iron and (y % 6 == 1) and (x % 4 == 2):
                cpx[x, y] = R("steel", 5)  # deck plate rivets
            else:
                cpx[x, y] = R(deck_ramp, 3 if y < 14 else 4)

    # North wrought-iron railing & stone coping ONLY (y=0..9 of parapet tile + 1px dark interior curb at y=10!)
    for rx in range(W):
        pc = 0 if rx == 0 else (2 if rx == W - 1 else 1)
        north_rail = ptiles[pc].crop((0, 0, T, 10))
        _paste_stamp_px(canvas, north_rail, rx * T, 0)
    for x in range(1, W * T - 1):
        cpx[x, 10] = R("kuro", 1)

    # South front overhanging cast-iron parapet railing + corbel cornice (`ry = rh - 1`)
    for rx in range(W):
        pc = 0 if rx == 0 else (2 if rx == W - 1 else 1)
        _paste(canvas, ptiles[pc], rx, rh - 1)


def _paint_south_wing(
    canvas: Image.Image,
    bank: SPModularBank,
    wall_key: str,
    roof_key: str,
    wx0: int,
    wing_w: int,
    main_w: int,
    main_roof_h: int,
    total_h: int,
    *,
    wing_wall_h: int = 3,
) -> None:
    """Paint a 3-wide OR 4-wide south-projecting wing with converged 45-deg valleys,
    real sampled shingles/plates, flush wall-matched gable, and 3px cast AO shadow.
    """
    rgrid = bank.roofs[roof_key]
    # For sawtooth-glass, sample pure slate courses from rgrid[0][1] (y=8..15) so N-S wing slopes don't chop horizontal skylights!
    r_top_px = rgrid[0][1].load()
    r_mid_px = rgrid[1][1].load()
    r_lverge_px = rgrid[1][0].load()
    r_rverge_px = rgrid[1][2].load()
    r_eave_px = rgrid[2][1].load()
    cpx = canvas.load()
    assert (
        cpx is not None
        and r_top_px is not None
        and r_mid_px is not None
        and r_lverge_px is not None
        and r_rverge_px is not None
        and r_eave_px is not None
    )

    join_y = main_roof_h - 1
    wing_eave_y = total_h - wing_wall_h - 1
    has_l_val = wx0 > 0
    has_r_val = (wx0 + wing_w) < main_w
    hi_trim, sh_trim = _roof_trim_pair(roof_key)

    wing_x0_px = wx0 * T
    wing_x1_px = (wx0 + wing_w) * T - 1
    mid_px = wing_x0_px + (wing_w * T) // 2
    half_w = (wing_w * T) // 2
    join_bot_py = (join_y + 1) * T - 1
    apex_py = max(14, join_bot_py - half_w + 2)
    wing_eave_bot_py = (wing_eave_y + 1) * T - 1

    # 1) Symmetrical `/\` 45-deg valley & outer hip slopes sampled from real roof tiles
    for py in range(apex_py, wing_eave_bot_py + 1):
        if py <= join_bot_py:
            span = min(half_w, max(1, (py - apex_py) * half_w // max(1, join_bot_py - apex_py)))
            xl = mid_px - span
            xr = mid_px + span - 1
            # SP-06: Close cut industrial skylight panes with a 1px dark iron mullion along the /\ valley!
            if roof_key == "sawtooth-glass" and 18 <= py <= 26:
                if has_l_val and xl - 1 >= 0:
                    cpx[xl - 1, py] = R("kuro", 0)
                if has_r_val and xr + 1 < canvas.width:
                    cpx[xr + 1, py] = R("kuro", 0)
        else:
            xl, xr = wing_x0_px, wing_x1_px

        is_eave_band = py >= wing_eave_bot_py - 5
        for px in range(xl, xr + 1):
            on_left_verge = (px - wing_x0_px < 4) and (py > join_bot_py)
            on_right_verge = (wing_x1_px - px < 4) and (py > join_bot_py)
            on_l_diag = (py <= join_bot_py) and (px - xl <= 1)
            on_r_diag = (py <= join_bot_py) and (xr - px <= 1)

            if on_left_verge:
                cpx[px, py] = r_lverge_px[px - wing_x0_px, py % T]
            elif on_right_verge:
                cpx[px, py] = r_rverge_px[T - 1 - (wing_x1_px - px), py % T]
            elif on_l_diag:
                cpx[px, py] = R("kuro", 1) if px == xl else (R("ibushi", 5) if has_l_val else hi_trim)
            elif on_r_diag:
                cpx[px, py] = R("kuro", 1) if px == xr else (R("ibushi", 3) if has_r_val else sh_trim)
            elif is_eave_band:
                dy_e = wing_eave_bot_py - py
                e_rgba = r_eave_px[px % T, T - 1 - dy_e]
                cpx[px, py] = e_rgba if px < mid_px else darken_px(e_rgba, 1)
            else:
                if roof_key == "sawtooth-glass":
                    base_rgba = r_top_px[px % T, 8 + (py % 8)]
                else:
                    base_rgba = r_mid_px[px % T, py % T]
                cpx[px, py] = base_rgba if px < mid_px else darken_px(base_rgba, 1)

    # 2) Wing south wall + flush wall-matched front gable!
    _paint_wall_box(canvas, bank, wall_key, wx0, wing_eave_y + 1, wing_w, wing_wall_h)
    _cx_g, gable_top_py = _paint_wall_matched_gable(canvas, bank, wall_key, roof_key, wx0, wing_w, wing_eave_y + 1)

    # 3) Outlined 3D N-S central ridge cap from `apex_py + 1` down to `gable_top_py - 1`
    for py in range(apex_py + 1, gable_top_py):
        seg = (py % 5 == 0)
        cpx[mid_px - 2, py] = R("kuro", 1)
        cpx[mid_px - 1, py] = sh_trim if seg else hi_trim
        cpx[mid_px, py] = darken_px(sh_trim, 1) if seg else sh_trim
        cpx[mid_px + 1, py] = R("kuro", 1)

    # 4) 3px vertical ambient-occlusion shadow cast onto recessed north walls
    main_wall_y0 = main_roof_h * T
    main_wall_y1 = (main_roof_h + 3) * T
    if has_l_val:
        for sy in range(main_wall_y0, main_wall_y1):
            for sdx, st in ((1, 2), (2, 1), (3, 1)):
                sx = wx0 * T - sdx
                if 0 <= sx < canvas.width and cpx[sx, sy][3] > 0:
                    cpx[sx, sy] = darken_px(cpx[sx, sy], st)
    if has_r_val:
        for sy in range(main_wall_y0, main_wall_y1):
            for sdx, st in ((0, 2), (1, 2), (2, 1)):
                sx = (wx0 + wing_w) * T + sdx
                if 0 <= sx < canvas.width and cpx[sx, sy][3] > 0:
                    cpx[sx, sy] = darken_px(cpx[sx, sy], st)


def _paint_copper_vault_t_wing(canvas: Image.Image, bank: SPModularBank, wx0: int, wing_w: int, W: int, rh: int, H: int) -> None:
    """Dedicated N-S wrought-copper & glass barrel-vault pavilion for `conservatory_T` (`SP-05`:
    directly samples `copper-vault` slope panes/ribs & bossed gutter eave with NO stray spine above apex!)."""
    vgrid = bank.roofs["copper-vault"]
    v_mid_px = vgrid[1][1].load()
    v_lverge_px = vgrid[1][0].load()
    v_rverge_px = vgrid[1][2].load()
    v_eave_px = vgrid[2][1].load()
    cpx = canvas.load()
    assert (
        cpx is not None
        and v_mid_px is not None
        and v_lverge_px is not None
        and v_rverge_px is not None
        and v_eave_px is not None
    )
    wing_x0_px = wx0 * T
    wing_x1_px = (wx0 + wing_w) * T - 1
    mid_px = wing_x0_px + (wing_w * T) // 2
    half_w = (wing_w * T) // 2
    join_bot_py = rh * T - 1
    apex_py = 16
    wing_eave_bot_py = (H - 2) * T - 1

    for py in range(apex_py, wing_eave_bot_py + 1):
        if py <= join_bot_py:
            span = min(half_w, max(1, (py - apex_py) * half_w // max(1, join_bot_py - apex_py)))
            xl, xr = mid_px - span, mid_px + span - 1
        else:
            xl, xr = wing_x0_px, wing_x1_px

        is_eave_gutter = py >= wing_eave_bot_py - 4  # py = 75..79 -> 5px bossed copper gutter!
        for px in range(xl, xr + 1):
            on_l_verge = (px - wing_x0_px < 4) and (py > join_bot_py) and not is_eave_gutter
            on_r_verge = (wing_x1_px - px < 4) and (py > join_bot_py) and not is_eave_gutter
            on_val = py <= join_bot_py and (px - xl <= 1 or xr - px <= 1)
            on_spine = (not is_eave_gutter) and (px in (mid_px - 1, mid_px))

            if is_eave_gutter and px in (wing_x0_px, wing_x1_px):
                cpx[px, py] = R("kuro", 0)
            elif on_l_verge:
                cpx[px, py] = v_lverge_px[px - wing_x0_px, py % T]
            elif on_r_verge:
                cpx[px, py] = v_rverge_px[T - 1 - (wing_x1_px - px), py % T]
            elif on_val:
                cpx[px, py] = R("verdigris_mint", 8 if px < mid_px else 5) if (px - xl == 1 or xr - px == 1) else R("prussian_iron", 0)
            elif on_spine:
                cpx[px, py] = R("verdigris_mint", 8 if px == mid_px - 1 else 6) if py % 4 != 0 else R("burnished_copper", 4)
            elif is_eave_gutter:
                dy_e = wing_eave_bot_py - py
                e_rgba = v_eave_px[px % T, T - 1 - dy_e]
                cpx[px, py] = e_rgba if px < mid_px else darken_px(e_rgba, 1)
            else:
                base_rgba = v_mid_px[px % T, py % T]
                cpx[px, py] = base_rgba if px < mid_px else darken_px(base_rgba, 1)

    _paint_wall_box(canvas, bank, "copper-arcade", wx0, H - 2, wing_w, 2)

    # 3px AO cast shadow on recessed main copper-arcade glass walls
    for sy in range(rh * T, (rh + 2) * T):
        for sx in (wing_x0_px - 3, wing_x0_px - 2, wing_x0_px - 1, wing_x1_px + 1, wing_x1_px + 2, wing_x1_px + 3):
            if 0 <= sx < canvas.width and cpx[sx, sy][3] > 0:
                cpx[sx, sy] = darken_px(cpx[sx, sy], 2 if abs(sx - wing_x0_px) == 1 or abs(sx - wing_x1_px) == 1 else 1)


def _paint_steampunk_corner_pavilion(
    canvas: Image.Image,
    bank: SPModularBank,
    recipe: HouseRecipe,
    tx0: int,
) -> None:
    """Stepped orthogonal 3-tile-wide (`48px`) Steampunk Clocktower / Belfry Pavilion!
    NO smooth cylindrical grain-silo drums — uses authentic coursed masonry / riveted boiler-iron
    with matching corner quoins/angle-irons, corbelled cornice or aligned brass-girder band,
    illuminated astronomical brass clockface, 4-hipped copper/slate pavilion spire, and 3px inner cast shadow!
    """
    cpx = canvas.load()
    assert cpx is not None
    H = recipe.h
    ox = tx0 * T
    bot_py = H * T
    is_left = tx0 == 0
    wall_key = recipe.wall
    roof_key = "soot-slate" if recipe.roof == "sawtooth-glass" else recipe.roof
    hi_trim, sh_trim = _roof_trim_pair(roof_key)

    # Clear ONLY the outer half above py=32 so main hall ridge & roof tuck cleanly behind inner hip!
    for py in range(0, 32):
        for lx in range(3 * T):
            on_outer = (lx < 24) if is_left else (lx >= 24)
            if on_outer:
                cpx[ox + lx, py] = (0, 0, 0, 0)

    # 1) Orthogonal 3-wide tower masonry/boiler-iron (`y = 2 .. H - 1`, 1 full storey above rh=3 main hall!)
    if recipe.jetty_y is not None:
        tower_jetty_rel = (recipe.roof_h + recipe.jetty_y) - 2
        _paint_wall_box(
            canvas,
            bank,
            wall_key,
            tx0,
            2,
            3,
            H - 2,
            jetty_rel_y=tower_jetty_rel,
            top_wall_key=recipe.wall_top,
        )
    else:
        _paint_wall_box(canvas, bank, wall_key, tx0, 2, 3, H - 2)
        # Crown upper belfry/clock stage with riveted iron/stone corbels (py=32..37)
        for rx in range(3):
            pc = 0 if rx == 0 else (2 if rx == 2 else 1)
            corbel = bank.parapet[pc].crop((0, 10, T, T))
            _paste_stamp_px(canvas, corbel, ox + rx * T, 32)
        # Brass/stone stringcourse molding separating upper clock stage from lower hall stage
        belt_py = 62 if H >= 7 else 56
        for lx in range(2, 3 * T - 2):
            cpx[ox + lx, belt_py] = R("tarnished_silver", 9) if wall_key == "brass-iron" else R("stone", 5 if lx < 24 else 4)
            cpx[ox + lx, belt_py + 1] = R("kuro", 1)

    # 2) Steep 4-hipped copper/slate pavilion spire (py = 4 .. 31) sampled from `bank.roofs[roof_key]`
    rgrid = bank.roofs[roof_key]
    r_mid_px = rgrid[1][1].load()
    r_eave_px = rgrid[2][1].load()
    assert r_mid_px is not None and r_eave_px is not None

    # Brass lightning-rod & cog finial (py = 1..4)
    cpx[ox + 23, 0] = R("coolwhite", 5)
    cpx[ox + 23, 1] = R("tarnished_silver", 11)
    cpx[ox + 24, 1] = R("orange", 4)
    for py in (2, 3):
        cpx[ox + 23, py] = R("yellow", 5 if py == 2 else 4)
        cpx[ox + 24, py] = R("orange", 3)
    for lx in range(21, 27):
        cpx[ox + lx, 4] = R("kuro", 0) if lx in (21, 26) else (hi_trim if lx < 24 else sh_trim)

    for py in range(5, 32):
        hw = 24 if py >= 29 else min(24, 3 + (py - 5) * 21 // 24)
        xl, xr = 24 - hw, 23 + hw
        is_eave_band = py >= 27
        for lx in range(xl, xr + 1):
            px = ox + lx
            on_l_hip = (py < 29) and (lx - xl <= 1)
            on_r_hip = (py < 29) and (xr - lx <= 1)
            on_spine = (py < 28) and (lx in (23, 24))
            if py == 31 and lx in (0, 47):
                cpx[px, py] = R("kuro", 0)
            elif on_l_hip:
                cpx[px, py] = R("kuro", 0) if lx == xl else hi_trim
            elif on_r_hip:
                cpx[px, py] = R("kuro", 0) if lx == xr else sh_trim
            elif on_spine:
                seg = (py % 5 == 0)
                cpx[px, py] = (sh_trim if seg else hi_trim) if lx == 23 else (darken_px(sh_trim, 1) if seg else sh_trim)
            elif is_eave_band:
                dy_e = 31 - py
                e_rgba = r_eave_px[lx % T, T - 1 - dy_e]
                cpx[px, py] = e_rgba if lx < 24 else darken_px(e_rgba, 1)
            else:
                base_rgba = r_mid_px[lx % T, py % T]
                cpx[px, py] = base_rgba if lx < 24 else darken_px(base_rgba, 1)

    # Compact pointed steampunk spire lucarne centered at lx=18..29, py=15..26
    for dy in range(12):
        py = 15 + dy
        ghw = min(6, 1 + dy // 2)
        gxl, gxr = 24 - ghw, 23 + ghw
        for lx in range(gxl, gxr + 1):
            px = ox + lx
            if lx in (gxl, gxr) or dy == 11:
                cpx[px, py] = R("kuro", 0)
            elif lx in (gxl + 1, gxr - 1):
                cpx[px, py] = R("tarnished_silver", 11 if lx < 24 else 7)
            elif 5 <= dy <= 10 and 22 <= lx <= 25:
                if dy == 10:
                    cpx[px, py] = R("stone", 5)
                elif lx == 23 or dy == 7:
                    cpx[px, py] = R("kuro", 1)
                else:
                    cpx[px, py] = R("coolwhite", 5) if (dy <= 6 and lx == 22) else R("stained_sapphire", 8)
            else:
                cpx[px, py] = R("ibushi", 5 if lx < 24 else 3)

    # 3) Cast 3px ambient-occlusion drop shadow onto adjacent recessed main roof & hall wall!
    for py in range(18, 32):
        hw = 24 if py >= 29 else min(24, 3 + (py - 5) * 21 // 24)
        cx_in = (ox + 23 + hw + 1) if is_left else (ox + 24 - hw - 1)
        for s in (0, 1):
            sx = cx_in + (s if is_left else -s)
            if 0 <= sx < canvas.width and cpx[sx, py][3] > 0:
                cpx[sx, py] = darken_px(cpx[sx, py], 2 if s == 0 else 1)
    inner_wall_x = (ox + 3 * T) if is_left else (ox - 1)
    step_dir = 1 if is_left else -1
    for py in range(32, bot_py - 1):
        for s in (0, 1, 2):
            sx = inner_wall_x + step_dir * s
            if 0 <= sx < canvas.width and cpx[sx, py][3] > 0:
                cpx[sx, py] = darken_px(cpx[sx, py], 2 if s == 0 else 1)

    # 4) Upper Astronomical Brass Clockface (or Arched Belfry Window) + Lower Ground Window!
    lower_win_key = "win-factory-arch" if wall_key in ("brass-iron", "victorian-brick") else "win-victorian-sash"
    if recipe.turret_clock:
        # Center 32x32 brass clockface at ox + 8 (clears corner quoins by 13px on both sides!)
        clock_py = 36 if (recipe.jetty_y is None or recipe.jetty_y >= 2) else 32
        _paste_stamp_px(canvas, bank.stamps["win-brass-clock"], ox + 8, clock_py)
    else:
        _paste_stamp_px(canvas, bank.stamps[lower_win_key], ox + T, 36)
    _paste_stamp_px(canvas, bank.stamps[lower_win_key], ox + T, (H - 2) * T)


def _tinted_dormer(bank: SPModularBank, roof_key: str, wall_key: str) -> Image.Image:
    """Recolor `sp-v2-roof-dormer` mini-roof & cheeks to match `roof_key` & `wall_key`."""
    im = bank.stamps["roof-dormer"].copy()
    px = im.load()
    assert px is not None
    rramp = ROOF_RAMP_MAP.get(roof_key, "kawara")
    cheek_ramp = (
        "steel" if wall_key == "brass-iron"
        else "brick" if wall_key == "victorian-brick"
        else "ibushi" if wall_key == "soot-ashlar"
        else "cream"
    )
    for y in range(im.height):
        for x in range(im.width):
            rgba = px[x, y]
            if rgba[3] == 0:
                continue
            hit = INV_RAMP.get(rgba[:3])
            if not hit:
                continue
            rname, idx = hit
            if rname == "kawara" and y < 16:
                px[x, y] = R(rramp, min(len(RAMPS[rramp]) - 1, idx))
            elif cheek_ramp != "cream" and rname == "cream" and y < 15:
                px[x, y] = R(cheek_ramp, 4 if x < 8 else 3)
            elif y >= 27:
                px[x, y] = R(rramp, 3 if x < 8 else 2)
    return im


def _trimmed_roof_stack(im_src: Image.Image) -> Image.Image:
    """SP-01b: Compact shaft by 3px (copy y=27..30 up to y=24..27, clear y=28..31)
    so the full bolted steel flange + kuro-0 grounded bottom outline remain intact!"""
    im = im_src.copy()
    src_px = im_src.load()
    px = im.load()
    assert px is not None and src_px is not None
    for y in range(24, 28):
        for x in range(16):
            px[x, y] = src_px[x, y + 3]
    for y in range(28, 32):
        for x in range(16):
            px[x, y] = (0, 0, 0, 0)
    return im


@dataclass
class AssembledHouse:
    recipe: HouseRecipe
    image: Image.Image
    door_dx: int
    door_dy: int
    door_w: int
    forecourt_cells: set[tuple[int, int]]
    overhead_rows: set[int]


def assemble_house_recipe(recipe: HouseRecipe, bank: SPModularBank) -> AssembledHouse:
    W, H = recipe.w, recipe.h
    canvas = Image.new("RGBA", (W * T, H * T), (0, 0, 0, 0))
    rh = recipe.roof_h
    wh = H - rh

    if recipe.shape in ("rect", "gable", "conservatory"):
        _paint_wall_box(
            canvas, bank, recipe.wall, 0, rh, W, wh,
            jetty_rel_y=recipe.jetty_y, top_wall_key=recipe.wall_top, post_cols=recipe.post_cols,
        )
        if recipe.stud_seams or recipe.h_beam_rows:
            stud_y_bot = (
                (rh + recipe.jetty_y) * T
                if (recipe.jetty_y is not None and recipe.wall_top == "timber-industrial" and recipe.wall != "timber-industrial")
                else (H * T - 9)
            )
            _paint_industrial_studs_and_beams(canvas, recipe.stud_seams, recipe.h_beam_rows, rh, stud_y_bot, W)
        _paint_pitched_roof_box(canvas, bank, recipe.roof, 0, 0, W, rh)
        if recipe.shape == "gable":
            body_x0 = 3 if recipe.left_turret else 0
            body_w = W - body_x0 - (3 if recipe.right_turret else 0)
            _paint_wall_matched_gable(canvas, bank, recipe.wall_top or recipe.wall, recipe.roof, body_x0, body_w, rh)

    elif recipe.shape == "parapet_keep":
        _paint_wall_box(
            canvas, bank, recipe.wall, 0, rh, W, wh,
            jetty_rel_y=recipe.jetty_y, top_wall_key=recipe.wall_top, post_cols=recipe.post_cols,
        )
        _paint_parapet_flat_roof(canvas, bank, recipe.wall, W, rh)

    elif recipe.shape in ("rowhouse_2", "twin_gable"):
        w1 = W // 2
        w2 = W - w1
        right_wall = recipe.right_unit_wall or recipe.wall
        sec_roof = recipe.secondary_roof or recipe.roof
        _paint_wall_box(canvas, bank, recipe.wall, 0, rh, w1, wh, jetty_rel_y=recipe.jetty_y, right_outer_corner=False)
        _paint_wall_box(canvas, bank, right_wall, w1, rh, w2, wh, jetty_rel_y=recipe.jetty_y, left_outer_corner=False)
        _paint_pitched_roof_box(canvas, bank, recipe.roof, 0, 0, w1, rh)
        _paint_pitched_roof_box(canvas, bank, sec_roof, w1, 0, w2, rh)
        _paint_party_wall_pier_and_firewall(canvas, recipe.wall, w1, rh, H)
        if recipe.unit_gable:
            _paint_wall_matched_gable(canvas, bank, recipe.wall, recipe.roof, 0, w1, rh)
            _paint_wall_matched_gable(canvas, bank, right_wall, sec_roof, w1, w2, rh)

    elif recipe.shape in ("rowhouse_3", "triple_gable"):
        w1 = W // 3
        w2 = (W - w1) // 2
        w3 = W - w1 - w2
        mid_wall = recipe.mid_unit_wall or recipe.right_unit_wall or recipe.wall
        right_wall = recipe.right_unit_wall or recipe.wall
        sec_roof = recipe.secondary_roof or recipe.roof
        ter_roof = recipe.tertiary_roof or recipe.roof
        _paint_wall_box(canvas, bank, recipe.wall, 0, rh, w1, wh, jetty_rel_y=recipe.jetty_y, right_outer_corner=False)
        _paint_wall_box(
            canvas, bank, mid_wall, w1, rh, w2, wh,
            jetty_rel_y=recipe.jetty_y, left_outer_corner=False, right_outer_corner=False,
        )
        _paint_wall_box(canvas, bank, right_wall, w1 + w2, rh, w3, wh, jetty_rel_y=recipe.jetty_y, left_outer_corner=False)
        _paint_pitched_roof_box(canvas, bank, recipe.roof, 0, 0, w1, rh)
        _paint_pitched_roof_box(canvas, bank, sec_roof, w1, 0, w2, rh)
        _paint_pitched_roof_box(canvas, bank, ter_roof, w1 + w2, 0, w3, rh)
        _paint_party_wall_pier_and_firewall(canvas, recipe.wall, w1, rh, H)
        _paint_party_wall_pier_and_firewall(canvas, mid_wall, w1 + w2, rh, H)
        if recipe.unit_gable:
            _paint_wall_matched_gable(canvas, bank, recipe.wall, recipe.roof, 0, w1, rh)
            _paint_wall_matched_gable(canvas, bank, mid_wall, sec_roof, w1, w2, rh)
            _paint_wall_matched_gable(canvas, bank, right_wall, ter_roof, w1 + w2, w3, rh)

    elif recipe.shape in ("L_left", "L_right", "T_center", "U_court"):
        main_wall_h = 3
        _paint_wall_box(canvas, bank, recipe.wall, 0, rh, W, main_wall_h, jetty_rel_y=recipe.jetty_y, post_cols=recipe.post_cols)
        if recipe.stud_seams or recipe.h_beam_rows:
            _paint_industrial_studs_and_beams(canvas, recipe.stud_seams, recipe.h_beam_rows, rh, (rh + main_wall_h) * T - 9, W)
        _paint_pitched_roof_box(canvas, bank, recipe.roof, 0, 0, W, rh)
        ww = recipe.wing_w
        if recipe.shape == "U_court" and W - 2 * ww >= 4:
            _paint_wall_matched_gable(canvas, bank, recipe.wall, recipe.roof, ww, W - 2 * ww, rh)

        if recipe.shape == "L_left":
            _paint_south_wing(canvas, bank, recipe.wall, recipe.roof, 0, ww, W, rh, H, wing_wall_h=3)
        elif recipe.shape == "L_right":
            _paint_south_wing(canvas, bank, recipe.wall, recipe.roof, W - ww, ww, W, rh, H, wing_wall_h=3)
        elif recipe.shape == "T_center":
            wx = (W - ww) // 2
            _paint_south_wing(canvas, bank, recipe.wall, recipe.roof, wx, ww, W, rh, H, wing_wall_h=3)
        elif recipe.shape == "U_court":
            _paint_south_wing(canvas, bank, recipe.wall, recipe.roof, 0, ww, W, rh, H, wing_wall_h=3)
            _paint_south_wing(canvas, bank, recipe.wall, recipe.roof, W - ww, ww, W, rh, H, wing_wall_h=3)

    elif recipe.shape == "conservatory_T":
        main_wall_h = 2
        _paint_wall_box(canvas, bank, "copper-arcade", 0, rh, W, main_wall_h)
        _paint_pitched_roof_box(canvas, bank, "copper-vault", 0, 0, W, rh)
        ww = recipe.wing_w
        wx = (W - ww) // 2
        _paint_copper_vault_t_wing(canvas, bank, wx, ww, W, rh, H)
    else:
        raise ValueError(f"Unknown shape {recipe.shape}")

    if recipe.left_turret:
        _paint_steampunk_corner_pavilion(canvas, bank, recipe, 0)
    if recipe.right_turret:
        _paint_steampunk_corner_pavilion(canvas, bank, recipe, W - 3)

    # Stamp swappable facade & roof addons
    for ad in recipe.addons:
        px = ad.dx * T + ad.px_offset_x
        py = ad.dy * T
        if ad.stamp == "win-small-sash":
            sim = bank.small_sash_win
        elif ad.stamp == "sign-right":
            sim = bank.sign_right_mount
        elif ad.stamp == "roof-dormer":
            sim = _tinted_dormer(bank, recipe.roof, recipe.wall_top or recipe.wall)
            py -= 6  # Seats cleanly at py=10..39 on rh=3, well above py=41..47 south eave!
        elif ad.stamp in ("roof-smokestack-brick", "roof-exhaust-brass"):
            sim = _trimmed_roof_stack(bank.stamps[ad.stamp])
            if recipe.shape == "parapet_keep":
                py -= 6  # Seats base flange cleanly on the flat boiler roof deck!
        else:
            sim = bank.stamps[ad.stamp]
        _paste_stamp_px(canvas, sim, px, py)

    # SP-01a: On parapet_keep, re-paste the south front iron parapet AFTER roof stacks
    # so the foreground railing & coping properly occlude stack bases standing behind it!
    if recipe.shape == "parapet_keep":
        for rx in range(W):
            pc = 0 if rx == 0 else (2 if rx == W - 1 else 1)
            _paste(canvas, bank.parapet[pc], rx, rh - 1)

    # Optional Victorian painted enamel & gilded-brass storefront fascia board above ground floor!
    if recipe.fascia_ramp and H >= rh + 2 and recipe.shape in ("rect", "gable", "rowhouse_2", "rowhouse_3"):
        cpx_f = canvas.load()
        assert cpx_f is not None
        fy0 = (H - 2) * T - 5
        fx0 = 1 * T - 4
        fx1 = (W - 1) * T + 3
        fr = recipe.fascia_ramp
        for x in range(fx0, fx1 + 1):
            is_edge = x in (fx0, fx1)
            cpx_f[x, fy0] = R("prussian_iron", 1) if is_edge else R("portland_ivory", 9)
            cpx_f[x, fy0 + 1] = R("prussian_iron", 1) if is_edge else R(fr, 7)
            dot = (not is_edge) and (fx0 + 5 <= x <= fx1 - 5) and (x % 5 in (1, 2))
            cpx_f[x, fy0 + 2] = R("prussian_iron", 1) if is_edge else (R("portland_ivory", 11) if dot else R(fr, 5))
            cpx_f[x, fy0 + 3] = R("prussian_iron", 1) if is_edge else R(fr, 3)
            cpx_f[x, fy0 + 4] = R("prussian_iron", 0)

    # Stamp main entrance door last
    door_im = bank.stamps[recipe.door_stamp]
    door_w = door_im.width // T
    door_h = door_im.height // T
    door_dy = recipe.door_dy if recipe.door_dy is not None else (H - 1)
    _paste_stamp_px(canvas, door_im, recipe.door_dx * T, (door_dy - door_h + 1) * T)

    return AssembledHouse(
        recipe=recipe,
        image=canvas,
        door_dx=recipe.door_dx,
        door_dy=door_dy,
        door_w=door_w,
        forecourt_cells=set(),
        overhead_rows={0},
    )


A = AddonPlacement

# ─────────────────────────────────────────────────────────────────────────────
# 40 Round-5 VQA-Architected Steampunk Modular Buildings (sp-v2-house-01 .. 40)
# ─────────────────────────────────────────────────────────────────────────────
HOUSE_RECIPES_40: list[HouseRecipe] = [
    # ── Group 1 (01..10): Narrow & Mid Victorian Shops, Clockmaker, Automaton, Apothecary, Pub, Steam-Laundry ──
    HouseRecipe(
        id="sp-v2-house-01", ko="진홍 기와 세이지 반목조 협소 고서·태엽 공방",
        desc="세이지 그린 반목조 박공 아래 호두나무 고서 쇼윈도와 원형 현창이 단정히 놓인 4칸 고서·태엽 공방.",
        tags=["모듈집", "상점", "고서점", "박공", "소형"],
        shape="gable", w=4, h=5, wall="sage-half-timber", roof="crimson-tile", roof_h=2,
        fascia_ramp="burgundy_velvet",
        door_stamp="door-shop-brass", door_dx=1,
        addons=[A("win-victorian-sash", 2, 3), A("win-brass-porthole", 1, 2), A("win-brass-porthole", 2, 2)],
    ),
    HouseRecipe(
        id="sp-v2-house-02", ko="청록 동판 옥스블러드 유약벽돌 시계장인 공방",
        desc="산화 청록 동판 박공과 옥스블러드 유약 벽돌 외벽 아래 정밀 톱니·회중시계 쇼윈도와 증기 배기관을 갖춘 5칸 시계점.",
        tags=["모듈집", "상점", "시계공방", "청록동판", "박공"],
        shape="gable", w=5, h=7, wall="oxblood-glazed", roof="verdigris-copper", roof_h=3,
        fascia_ramp="british_racing_green",
        door_stamp="door-shop-brass", door_dx=1,
        addons=[
            A("bay-clockmaker", 2, 5),
            A("win-victorian-sash", 1, 3), A("win-victorian-sash", 3, 3),
            A("roof-exhaust-brass", 1, 0),
        ],
    ),
    HouseRecipe(
        id="sp-v2-house-03", ko="광택 동판 프러시안 법랑철골 오토마톤 제작소",
        desc="프러시안 블루 법랑 철판과 황동 모서리 안쪽으로 오토마톤 흉상 쇼윈도와 벽돌 연통이 솟은 5칸 기공소.",
        tags=["모듈집", "상점", "오토마톤", "철골", "박공"],
        shape="gable", w=5, h=7, wall="prussian-enamel-iron", roof="burnished-copper-seam", roof_h=3,
        fascia_ramp="cobalt_enamel",
        door_stamp="door-shop-brass", door_dx=1,
        addons=[
            A("bay-automaton", 2, 5),
            A("win-factory-arch", 1, 3), A("win-factory-arch", 3, 3),
            A("roof-smokestack-brick", 3, 0),
        ],
    ),
    HouseRecipe(
        id="sp-v2-house-04", ko="에메랄드 유약기와 레이싱그린 테슬라 연금 약국",
        desc="브리티시 레이싱 그린 아케이드 외벽과 방전 테슬라 코일·발광 시약병 쇼윈도를 갖춘 5칸 전기연금 약방.",
        tags=["모듈집", "상점", "연금약국", "테슬라", "박공"],
        shape="gable", w=5, h=7, wall="racing-green-arcade", roof="emerald-glazed-tile", roof_h=3,
        fascia_ramp="british_racing_green",
        door_stamp="door-shop-brass", door_dx=3,
        addons=[
            A("bay-apothecary", 1, 5),
            A("win-victorian-sash", 1, 3), A("win-victorian-sash", 3, 3),
            A("roof-exhaust-brass", 1, 0),
        ],
    ),
    HouseRecipe(
        id="sp-v2-house-05", ko="웨일스 자색슬레이트 바스스톤 스팀 커피·베이커리",
        desc="따뜻한 꿀빛 바스 석회암 외벽에 동제 증기 커피 추출기와 구운 파이 쇼윈도, 도머창이 어우러진 5칸 베이커리.",
        tags=["모듈집", "상점", "베이커리", "커피하우스"],
        shape="rect", w=5, h=5, wall="bath-honey-stone", roof="welsh-plum-slate", roof_h=3,
        fascia_ramp="crimson_enamel",
        door_stamp="door-shop-brass", door_dx=1,
        addons=[
            A("bay-bakery", 2, 3),
            A("roof-smokestack-brick", 1, 0), A("roof-dormer", 3, 1),
        ],
    ),
    HouseRecipe(
        id="sp-v2-house-06", ko="황동 거더 돌출보 2층 증기 세탁·프레스소",
        desc="1층 적벽돌 외벽의 동제 압력계 증기 배관 위로 황동 I-거더 띠장과 상층 반목조가 올라간 6칸 증기 세탁소.",
        tags=["모듈집", "상점", "증기세탁소", "황동거더"],
        shape="rect", w=6, h=7, wall="victorian-brick", wall_top="timber-industrial", roof="soot-slate", roof_h=3, jetty_y=1,
        stud_seams=(3,),
        door_stamp="door-shop-brass", door_dx=1,
        addons=[
            A("wall-steam-pipe", 2, 5), A("win-factory-arch", 3, 5), A("win-factory-arch", 4, 5),
            A("win-brass-porthole", 1, 3), A("win-brass-porthole", 2, 3),
            A("win-brass-porthole", 3, 3), A("win-brass-porthole", 4, 3),
            A("roof-dormer", 1, 1), A("roof-exhaust-brass", 3, 0), A("roof-exhaust-brass", 4, 0),
        ],
    ),
    HouseRecipe(
        id="sp-v2-house-07", ko="빅토리안 마호가니 쌍문 코그앤피스톤 주점",
        desc="에칭 유리 마호가니 쌍문 옆으로 밀착 장착된 황동 톱니 간판과 파이 쇼윈도가 반기는 7칸 빅토리안 펍.",
        tags=["모듈집", "주점", "펍", "빅토리안", "박공"],
        shape="gable", w=7, h=7, wall="victorian-brick", roof="mansard-lead", roof_h=3, jetty_y=1,
        door_stamp="door-victorian-pub", door_dx=1,
        addons=[
            A("sign-gear-hanging", 3, 5, px_offset_x=-2), A("bay-bakery", 4, 5),
            A("win-small-sash", 1, 3), A("win-small-sash", 3, 3), A("win-small-sash", 5, 3),
            A("roof-smokestack-brick", 1, 0), A("roof-smokestack-brick", 5, 0),
        ],
    ),
    HouseRecipe(
        id="sp-v2-house-08", ko="천문 황동 시계판 런던 표준시 관측소",
        desc="그을음 석회암 박공 정중앙에 발광 천문 기어 시계판이 빛나고 좌우 새시창이 대칭인 5칸 표준시 관측소.",
        tags=["모듈집", "관측소", "황동시계", "청록동판", "박공"],
        shape="gable", w=5, h=7, wall="soot-ashlar", roof="verdigris-copper", roof_h=3,
        door_stamp="door-shop-brass", door_dx=2,
        addons=[
            A("win-brass-clock", 1, 3, px_offset_x=8),
            A("win-victorian-sash", 1, 5), A("win-victorian-sash", 3, 5),
            A("roof-exhaust-brass", 1, 0),
        ],
    ),
    HouseRecipe(
        id="sp-v2-house-09", ko="톱니 채광창 보일러철골 정밀 밸브 기공소",
        desc="공장형 채광창 슬레이트 지붕과 황동 거더 아래 리벳 철제 쌍문과 오토마톤 쇼윈도를 갖춘 6칸 기공소.",
        tags=["모듈집", "기공소", "채광창", "철골"],
        shape="rect", w=6, h=7, wall="brass-iron", roof="sawtooth-glass", roof_h=3, jetty_y=1,
        door_stamp="door-iron-double", door_dx=1,
        addons=[
            A("bay-automaton", 3, 5),
            A("win-brass-porthole", 1, 3), A("win-brass-porthole", 2, 3),
            A("win-brass-porthole", 3, 3), A("win-brass-porthole", 4, 3),
            A("roof-smokestack-brick", 1, 0), A("roof-exhaust-brass", 4, 0),
        ],
    ),
    HouseRecipe(
        id="sp-v2-house-10", ko="쌍쇼윈도 7칸 프러시안망사르드 왕립 양장·서점 백화점",
        desc="포틀랜드 석회암과 옥스블러드 벽돌 아래 고서점·양장점 쌍쇼윈도와 중앙 출입문이 대칭을 이루는 7칸 백화점.",
        tags=["모듈집", "상점", "백화점", "쌍쇼윈도", "박공"],
        shape="gable", w=7, h=8, wall="oxblood-glazed", wall_top="portland-imperial", roof="prussian-mansard", roof_h=3, jetty_y=2,
        fascia_ramp="cobalt_enamel",
        door_stamp="door-shop-brass", door_dx=3,
        addons=[
            A("bay-bookshop", 1, 6), A("bay-haberdasher", 4, 6),
            A("win-victorian-sash", 1, 3), A("win-victorian-sash", 3, 3), A("win-victorian-sash", 5, 3),
            A("roof-smokestack-brick", 1, 0), A("roof-smokestack-brick", 5, 0),
        ],
    ),

    # ── Group 2 (11..18): 2-Unit & 3-Unit London Brick/Ashlar/Bathstone Rowhouses & Terraced Workshops ──
    HouseRecipe(
        id="sp-v2-house-11", ko="2연동 블룸즈버리 적벽돌·바스스톤 방화벽 연립주택",
        desc="런던 적벽돌과 꿀빛 바스 석회암 타운하우스가 공유 맞벽 기둥과 지붕 방화벽으로 연결된 8칸 연립주택.",
        tags=["모듈집", "연립주택", "로우하우스", "벽돌", "2연동"],
        shape="rowhouse_2", w=8, h=6, wall="victorian-brick", right_unit_wall="bath-honey-stone",
        roof="soot-slate", secondary_roof="welsh-plum-slate", roof_h=3,
        door_stamp="door-shop-brass", door_dx=1,
        addons=[
            A("win-victorian-sash", 2, 4), A("win-small-sash", 1, 3), A("win-small-sash", 2, 3),
            A("door-shop-brass", 5, 4), A("win-victorian-sash", 6, 4), A("win-small-sash", 5, 3), A("win-small-sash", 6, 3),
            A("roof-smokestack-brick", 2, 0), A("roof-smokestack-brick", 6, 0),
        ],
    ),
    HouseRecipe(
        id="sp-v2-house-12", ko="2연동 하이스트리트 서점·양장점 연립상가",
        desc="포틀랜드 석회암 고서점과 레이싱그린 양장점이 중앙 방화벽을 사이에 두고 나란히 이어진 10칸 테라스 상가.",
        tags=["모듈집", "연립상가", "테라스", "서점", "양장점"],
        shape="rowhouse_2", w=10, h=6, wall="portland-imperial", right_unit_wall="racing-green-arcade",
        roof="prussian-mansard", secondary_roof="emerald-glazed-tile", roof_h=3,
        fascia_ramp="burgundy_velvet",
        door_stamp="door-shop-brass", door_dx=1,
        addons=[
            A("bay-bookshop", 2, 4), A("win-small-sash", 1, 3), A("win-small-sash", 3, 3),
            A("door-shop-brass", 6, 4), A("bay-haberdasher", 7, 4), A("win-small-sash", 6, 3), A("win-small-sash", 8, 3),
            A("roof-exhaust-brass", 3, 0), A("roof-smokestack-brick", 8, 0),
        ],
    ),
    HouseRecipe(
        id="sp-v2-house-13", ko="2연동 황동거더 오토마톤·연금약국 공방 테라스",
        desc="세이지 반목조 연금약국과 동판 리벳 오토마톤 공방이 황동 거더와 방화벽으로 결속된 10칸 산업 테라스.",
        tags=["모듈집", "연립공방", "테라스", "오토마톤", "연금술"],
        shape="rowhouse_2", w=10, h=7, wall="sage-half-timber", right_unit_wall="burnished-copper-plate",
        roof="crimson-tile", secondary_roof="burnished-copper-seam", roof_h=3, jetty_y=1,
        door_stamp="door-shop-brass", door_dx=3,
        addons=[
            A("bay-apothecary", 1, 5), A("win-brass-porthole", 1, 3), A("win-brass-porthole", 3, 3),
            A("door-shop-brass", 6, 5), A("bay-automaton", 7, 5), A("win-brass-porthole", 6, 3), A("win-brass-porthole", 8, 3),
            A("roof-exhaust-brass", 1, 0), A("roof-smokestack-brick", 8, 0),
        ],
    ),
    HouseRecipe(
        id="sp-v2-house-14", ko="2연동 켄싱턴 프러시안망사르드 도머 포틀랜드 타운하우스",
        desc="박공 없이 단정한 프러시안 망사르드·자색 슬레이트 처마와 도머 다락창을 방화벽으로 구획한 8칸 귀족 타운하우스.",
        tags=["모듈집", "타운하우스", "망사르드", "석회암", "2연동"],
        shape="rowhouse_2", w=8, h=7, wall="portland-imperial", right_unit_wall="bath-honey-stone",
        roof="prussian-mansard", secondary_roof="welsh-plum-slate",
        roof_h=3, unit_gable=False, jetty_y=1,
        door_stamp="door-shop-brass", door_dx=1,
        addons=[
            A("win-victorian-sash", 2, 5), A("win-small-sash", 1, 3), A("win-small-sash", 2, 3),
            A("door-shop-brass", 5, 5), A("win-victorian-sash", 6, 5), A("win-small-sash", 5, 3), A("win-small-sash", 6, 3),
            A("roof-dormer", 2, 1), A("roof-dormer", 6, 1),
            A("roof-smokestack-brick", 1, 0), A("roof-smokestack-brick", 5, 0),
        ],
    ),
    HouseRecipe(
        id="sp-v2-house-15", ko="3연동 화이트채플 삼색 조적 장인 연립주택",
        desc="옥스블러드·바스스톤·적벽돌 3개 호실이 두 줄의 석조 방화벽과 공유 기둥으로 이어진 12칸 장인 연립주택.",
        tags=["모듈집", "연립주택", "3연동", "화이트채플", "테라스"],
        shape="rowhouse_3", w=12, h=6,
        wall="oxblood-glazed", mid_unit_wall="bath-honey-stone", right_unit_wall="victorian-brick",
        roof="soot-slate", secondary_roof="verdigris-copper", tertiary_roof="welsh-plum-slate", roof_h=3,
        door_stamp="door-shop-brass", door_dx=5,
        addons=[
            A("door-shop-brass", 1, 4), A("win-factory-arch", 2, 4), A("win-small-sash", 1, 3), A("win-small-sash", 2, 3),
            A("win-victorian-sash", 6, 4), A("win-small-sash", 5, 3), A("win-small-sash", 6, 3),
            A("door-shop-brass", 9, 4), A("win-factory-arch", 10, 4), A("win-small-sash", 9, 3), A("win-small-sash", 10, 3),
            A("roof-smokestack-brick", 2, 0), A("roof-exhaust-brass", 6, 0), A("roof-smokestack-brick", 10, 0),
        ],
    ),
    HouseRecipe(
        id="sp-v2-house-16", ko="3연동 코그휠 앨리 삼색 박공 기공사 아케이드",
        desc="세이지 반목조·레이싱그린·프러시안 법랑철골 3개 공방이 나란히 맞물려 증기 배관과 아치창을 뽐내는 12칸 아케이드.",
        tags=["모듈집", "연립상가", "3연동", "아케이드", "기공사"],
        shape="rowhouse_3", w=12, h=6,
        wall="sage-half-timber", mid_unit_wall="racing-green-arcade", right_unit_wall="prussian-enamel-iron",
        roof="crimson-tile", secondary_roof="emerald-glazed-tile", tertiary_roof="burnished-copper-seam", roof_h=3,
        door_stamp="door-shop-brass", door_dx=1,
        addons=[
            A("win-victorian-sash", 2, 4), A("win-brass-porthole", 1, 3), A("win-brass-porthole", 2, 3),
            A("door-shop-brass", 5, 4), A("win-factory-arch", 6, 4), A("win-brass-porthole", 5, 3), A("win-brass-porthole", 6, 3),
            A("door-shop-brass", 9, 4), A("wall-steam-pipe", 10, 4), A("win-brass-porthole", 9, 3), A("win-brass-porthole", 10, 3),
            A("roof-exhaust-brass", 10, 0),
        ],
    ),
    HouseRecipe(
        id="sp-v2-house-17", ko="3연동 벨그레이비아 포틀랜드 망사르드 귀족 테라스",
        desc="연속된 프러시안·납 망사르드 지붕과 도머창·포틀랜드 백석 외벽이 품격 있게 이어진 12칸 상류층 연립 테라스.",
        tags=["모듈집", "연립주택", "3연동", "벨그레이비아", "망사르드"],
        shape="rowhouse_3", w=12, h=7,
        wall="portland-imperial", mid_unit_wall="bath-honey-stone", right_unit_wall="portland-imperial",
        roof="prussian-mansard", secondary_roof="mansard-lead", tertiary_roof="prussian-mansard",
        roof_h=3, unit_gable=False, jetty_y=1,
        door_stamp="door-shop-brass", door_dx=5,
        addons=[
            A("door-shop-brass", 1, 5), A("win-victorian-sash", 2, 5), A("win-small-sash", 1, 3), A("win-small-sash", 2, 3),
            A("win-victorian-sash", 6, 5), A("win-small-sash", 5, 3), A("win-small-sash", 6, 3),
            A("door-shop-brass", 9, 5), A("win-victorian-sash", 10, 5), A("win-small-sash", 9, 3), A("win-small-sash", 10, 3),
            A("roof-dormer", 2, 1), A("roof-dormer", 6, 1), A("roof-dormer", 10, 1),
        ],
    ),
    HouseRecipe(
        id="sp-v2-house-18", ko="2연동 증기 인쇄소·빅토리안 펍 복합 상가",
        desc="채광창 지붕의 적벽돌 펍과 진홍 박공의 반목조 시계·인쇄 공방이 황동 거더로 결합된 10칸 복합 테라스.",
        tags=["모듈집", "연립상가", "펍", "인쇄소", "2연동"],
        shape="rowhouse_2", w=10, h=7, wall="victorian-brick", right_unit_wall="timber-industrial",
        roof="sawtooth-glass", secondary_roof="crimson-tile", roof_h=3, jetty_y=1,
        door_stamp="door-victorian-pub", door_dx=1,
        addons=[
            A("sign-gear-hanging", 3, 5, px_offset_x=-2), A("wall-steam-pipe", 4, 5),
            A("win-brass-porthole", 1, 3), A("win-brass-porthole", 3, 3),
            A("door-shop-brass", 6, 5), A("bay-clockmaker", 7, 5),
            A("win-small-sash", 6, 3), A("win-small-sash", 8, 3),
            A("roof-smokestack-brick", 1, 0), A("roof-exhaust-brass", 8, 0),
        ],
    ),

    # ── Group 3 (19..30): Multi-Wing (L_left, L_right, T_center, U_court) Manufactories, Foundries, Hotels & Guilds ──
    HouseRecipe(
        id="sp-v2-house-19", ko="L자형 톱니채광창 적벽돌 증기 방직 공장",
        desc="본동 산업 채광창과 서쪽 박공 날개채가 45도 골이음으로 맞물리고 철제 쌍문과 연통이 솟은 9×8 방직 공장.",
        tags=["모듈집", "L자형", "공장", "채광창", "다중날개"],
        shape="L_left", w=9, h=8, wall="victorian-brick", roof="sawtooth-glass", roof_h=3, wing_w=3,
        door_stamp="door-iron-double", door_dx=5, door_dy=5,
        addons=[
            A("win-factory-arch", 1, 6), A("wall-steam-pipe", 4, 4), A("win-factory-arch", 7, 4),
            A("win-brass-porthole", 4, 3), A("win-brass-porthole", 7, 3),
            A("roof-smokestack-brick", 4, 0), A("roof-smokestack-brick", 7, 0),
        ],
    ),
    HouseRecipe(
        id="sp-v2-house-20", ko="ㄴ자형 녹슨철판 보일러철골 피스톤 주조소",
        desc="리벳 보일러 철판 외벽과 동쪽 주조 날개동, 압력계 증기 배관과 쌍배기관을 갖춘 9×8 중공업 주조소.",
        tags=["모듈집", "ㄴ자형", "주조소", "보일러", "다중날개"],
        shape="L_right", w=9, h=8, wall="brass-iron", roof="rusted-iron", roof_h=3, wing_w=3,
        door_stamp="door-iron-double", door_dx=2, door_dy=5,
        addons=[
            A("win-factory-arch", 1, 4), A("wall-steam-pipe", 4, 4), A("win-factory-arch", 7, 6),
            A("win-brass-porthole", 1, 3), A("win-brass-porthole", 4, 3),
            A("roof-exhaust-brass", 2, 0), A("roof-smokestack-brick", 5, 0),
        ],
    ),
    HouseRecipe(
        id="sp-v2-house-21", ko="L자형 진홍 골이음 황금기어 비행선 승무원 여관",
        desc="서쪽 날개동과 본동 에칭유리 쌍문·밀착 톱니 간판·도머창이 정겹게 맞물린 9×8 승무원 여관.",
        tags=["모듈집", "L자형", "여관", "주점", "다중날개"],
        shape="L_left", w=9, h=8, wall="timber-industrial", roof="crimson-tile", roof_h=3, wing_w=3,
        stud_seams=(4, 7),
        door_stamp="door-victorian-pub", door_dx=5, door_dy=5,
        addons=[
            A("win-victorian-sash", 1, 6), A("win-victorian-sash", 7, 4),
            A("sign-right", 4, 4, px_offset_x=2),
            A("win-small-sash", 4, 3), A("win-small-sash", 7, 3),
            A("roof-dormer", 5, 1), A("roof-smokestack-brick", 7, 0),
        ],
    ),
    HouseRecipe(
        id="sp-v2-house-22", ko="ㄴ자형 프러시안망사르드 왕립 특허·전신국 청사",
        desc="포틀랜드 석회암 동쪽 날개채와 본동 시계공방 쇼윈도·밀착 간판·새시창이 조화를 이루는 9×8 특허·전신국.",
        tags=["모듈집", "ㄴ자형", "전신국", "청사", "다중날개"],
        shape="L_right", w=9, h=8, wall="portland-imperial", roof="prussian-mansard", roof_h=3, wing_w=3,
        door_stamp="door-shop-brass", door_dx=4, door_dy=5,
        addons=[
            A("bay-clockmaker", 1, 4), A("sign-right", 3, 4, px_offset_x=2),
            A("win-small-sash", 1, 3), A("win-small-sash", 4, 3),
            A("win-victorian-sash", 7, 6), A("roof-dormer", 2, 1), A("roof-exhaust-brass", 4, 0),
        ],
    ),
    HouseRecipe(
        id="sp-v2-house-23", ko="T자형 10칸 청록동판 바스스톤 왕립 발명가 길드 회관",
        desc="10칸 꿀빛 바스 석회암 본관 정중앙에 4칸 청록동판 박공 현관동이 돌출된 길드 회관.",
        tags=["모듈집", "T자형", "길드회관", "청록동판", "다중날개"],
        shape="T_center", w=10, h=8, wall="bath-honey-stone", roof="verdigris-copper", roof_h=3, wing_w=4,
        door_stamp="door-iron-double", door_dx=4, door_dy=7,
        addons=[
            A("win-brass-porthole", 4, 5), A("win-brass-porthole", 5, 5),
            A("win-victorian-sash", 1, 4), A("win-victorian-sash", 8, 4),
            A("win-small-sash", 1, 3), A("win-small-sash", 8, 3),
            A("roof-exhaust-brass", 1, 0), A("roof-exhaust-brass", 8, 0),
        ],
    ),
    HouseRecipe(
        id="sp-v2-house-24", ko="T자형 10칸 채광창 증기 기관차 조립창",
        desc="밝게 빛나는 공장 채광창 본동과 4칸 중앙 출입동, 쌍연통·증기배기관이 위용을 자랑하는 10×8 기관차 조립창.",
        tags=["모듈집", "T자형", "기관차창", "채광창", "다중날개"],
        shape="T_center", w=10, h=8, wall="victorian-brick", roof="sawtooth-glass", roof_h=3, wing_w=4,
        door_stamp="door-iron-double", door_dx=4, door_dy=7,
        addons=[
            A("win-brass-porthole", 4, 5), A("win-brass-porthole", 5, 5),
            A("win-factory-arch", 1, 4), A("win-factory-arch", 8, 4),
            A("wall-steam-pipe", 2, 4), A("wall-steam-pipe", 7, 4),
            A("roof-smokestack-brick", 1, 0), A("roof-smokestack-brick", 8, 0),
        ],
    ),
    HouseRecipe(
        id="sp-v2-house-25", ko="T자형 10칸 망사르드 그랜드 터미널 철도 호텔",
        desc="망사르드 도머창과 중앙 4칸 현관동의 에칭유리 마호가니 쌍문이 격조 높은 10×8 철도 호텔.",
        tags=["모듈집", "T자형", "철도호텔", "망사르드", "다중날개"],
        shape="T_center", w=10, h=8, wall="victorian-brick", roof="mansard-lead", roof_h=3, wing_w=4,
        door_stamp="door-victorian-pub", door_dx=4, door_dy=7,
        addons=[
            A("win-small-sash", 4, 5), A("win-small-sash", 5, 5),
            A("win-victorian-sash", 1, 4), A("win-victorian-sash", 8, 4),
            A("roof-dormer", 1, 1), A("roof-dormer", 8, 1),
            A("roof-smokestack-brick", 2, 0), A("roof-smokestack-brick", 7, 0),
        ],
    ),
    HouseRecipe(
        id="sp-v2-house-26", ko="ㄷ자형 10칸 중정 보일러철골 제련·주물 공장",
        desc="좌우 보일러철골 날개동 사이 4칸 투명 중정 정중앙에 리벳 철제 쌍문과 박공이 자리한 10×8 제련소.",
        tags=["모듈집", "ㄷ자형", "제련소", "중정", "다중날개"],
        shape="U_court", w=10, h=8, wall="brass-iron", roof="rusted-iron", roof_h=3, wing_w=3,
        door_stamp="door-iron-double", door_dx=4, door_dy=5,
        addons=[
            A("win-factory-arch", 1, 6), A("win-factory-arch", 8, 6),
            A("wall-steam-pipe", 3, 4), A("wall-steam-pipe", 6, 4),
            A("roof-smokestack-brick", 3, 0), A("roof-exhaust-brass", 6, 0),
        ],
    ),
    HouseRecipe(
        id="sp-v2-house-27", ko="ㄷ자형 10칸 청록동판 제국 증기 상품 거래소",
        desc="그을음 석회암 양 날개동과 4칸 중앙 안뜰의 마호가니 정문·청록 박공이 권위 있는 10×8 상품 거래소.",
        tags=["모듈집", "ㄷ자형", "거래소", "청록동판", "다중날개"],
        shape="U_court", w=10, h=8, wall="soot-ashlar", roof="verdigris-copper", roof_h=3, wing_w=3,
        door_stamp="door-victorian-pub", door_dx=4, door_dy=5,
        addons=[
            A("win-victorian-sash", 1, 6), A("win-victorian-sash", 8, 6),
            A("win-brass-porthole", 3, 3), A("win-brass-porthole", 6, 3),
            A("roof-smokestack-brick", 3, 0), A("roof-smokestack-brick", 6, 0),
        ],
    ),
    HouseRecipe(
        id="sp-v2-house-28", ko="ㄷ자형 12칸 대안뜰 왕립 공학 폴리테크닉 본관",
        desc="6칸 중정 정중앙 리벳 쌍문과 좌우 공장 아치창, 수렴 골이음 날개동이 웅장한 12×8 공학 아카데미 본관.",
        tags=["모듈집", "ㄷ자형", "공학아카데미", "본관", "대형"],
        shape="U_court", w=12, h=8, wall="victorian-brick", roof="soot-slate", roof_h=3, wing_w=3,
        door_stamp="door-iron-double", door_dx=5, door_dy=5,
        addons=[
            A("win-factory-arch", 3, 4), A("win-factory-arch", 8, 4),
            A("win-factory-arch", 1, 6), A("win-factory-arch", 10, 6),
            A("win-brass-porthole", 3, 3), A("win-brass-porthole", 8, 3),
            A("roof-smokestack-brick", 4, 0), A("roof-smokestack-brick", 7, 0),
        ],
    ),
    HouseRecipe(
        id="sp-v2-house-29", ko="ㄴ자형 청록동판 에테르 증류·전해 연구원",
        desc="본동 테슬라 약국 쇼윈도와 증기 배관, 동쪽 적벽돌 날개동이 치밀하게 맞물린 9×8 전해 연구원.",
        tags=["모듈집", "ㄴ자형", "연구원", "테슬라", "다중날개"],
        shape="L_right", w=9, h=8, wall="victorian-brick", roof="verdigris-copper", roof_h=3, wing_w=3,
        door_stamp="door-shop-brass", door_dx=4, door_dy=5,
        addons=[
            A("bay-apothecary", 1, 4), A("wall-steam-pipe", 3, 4),
            A("win-brass-porthole", 1, 3), A("win-brass-porthole", 4, 3),
            A("win-factory-arch", 7, 6), A("roof-dormer", 2, 1), A("roof-exhaust-brass", 5, 0),
        ],
    ),
    HouseRecipe(
        id="sp-v2-house-30", ko="ㄷ자형 10칸 진홍지붕 브래스그리핀 역참 여관",
        desc="산업반목조 좌우 날개채와 4칸 중정 마호가니 쌍문·밀착 톱니 간판이 여행자를 맞는 10×8 역참 여관.",
        tags=["모듈집", "ㄷ자형", "여관", "중정", "다중날개"],
        shape="U_court", w=10, h=8, wall="timber-industrial", roof="crimson-tile", roof_h=3, wing_w=3,
        stud_seams=(4, 6),
        door_stamp="door-victorian-pub", door_dx=4, door_dy=5,
        addons=[
            A("win-victorian-sash", 1, 6), A("win-victorian-sash", 8, 6),
            A("win-small-sash", 3, 3), A("win-small-sash", 6, 3),
            A("sign-gear-hanging", 6, 4, px_offset_x=1),
            A("roof-smokestack-brick", 3, 0), A("roof-smokestack-brick", 6, 0),
        ],
    ),

    # ── Group 4 (31..40): Stepped Corner Clocktower Pavilions, Iron-Rail Boiler Keeps & Copper-Glass Conservatories ──
    HouseRecipe(
        id="sp-v2-house-31", ko="우측 사각 시계탑 파빌리온 포틀랜드 중앙 시보국",
        desc="포틀랜드 석회암 본관과 직교 조적으로 일체화된 우측 3칸 청록동판 시계탑 파빌리온의 9×7 시보국.",
        tags=["모듈집", "시계탑", "파빌리온", "전신국", "청록동판"],
        shape="rect", w=9, h=7, wall="portland-imperial", roof="verdigris-copper", roof_h=3,
        right_turret=True, turret_clock=True,
        door_stamp="door-victorian-pub", door_dx=2,
        addons=[
            A("win-victorian-sash", 1, 5), A("win-victorian-sash", 4, 5),
            A("win-victorian-sash", 1, 3), A("win-victorian-sash", 2, 3),
            A("win-victorian-sash", 3, 3), A("win-victorian-sash", 4, 3),
            A("roof-exhaust-brass", 1, 0),
        ],
    ),
    HouseRecipe(
        id="sp-v2-house-32", ko="좌측 사각 시계탑 옥스블러드 증기 중앙역사",
        desc="왼편 3칸 옥스블러드 유약벽돌 사각 시계탑과 오른편 6칸 박공 대합실의 4연속 아치 채광창이 결합된 9×7 중앙역사.",
        tags=["모듈집", "시계탑", "중앙역", "기차역", "벽돌"],
        shape="gable", w=9, h=7, wall="oxblood-glazed", roof="welsh-plum-slate", roof_h=3,
        left_turret=True, turret_clock=True,
        door_stamp="door-iron-double", door_dx=5,
        addons=[
            A("win-factory-arch", 4, 3), A("win-factory-arch", 5, 3),
            A("win-factory-arch", 6, 3), A("win-factory-arch", 7, 3),
            A("win-factory-arch", 4, 5), A("win-factory-arch", 7, 5),
            A("roof-smokestack-brick", 7, 0),
        ],
    ),
    HouseRecipe(
        id="sp-v2-house-33", ko="쌍첨탑 종루 파빌리온 바스스톤 제국 의사당",
        desc="양끝 4면 프러시안 망사르드 사각 종루 파빌리온과 정중앙 바스 석회암 박공·천문 시계가 대칭인 10×7 의사당.",
        tags=["모듈집", "쌍시계탑", "의사당", "대형", "망사르드"],
        shape="gable", w=10, h=7, wall="bath-honey-stone", roof="prussian-mansard", roof_h=3,
        left_turret=True, right_turret=True, turret_clock=False,
        door_stamp="door-iron-double", door_dx=4,
        addons=[
            A("win-brass-clock", 4, 3),
            A("win-victorian-sash", 3, 5), A("win-victorian-sash", 6, 5),
        ],
    ),
    HouseRecipe(
        id="sp-v2-house-34", ko="우측 시계탑 황동거더 장갑함 기관 본부",
        desc="보일러철골 6칸 본동과 우측 사각 시계탑의 황동 I-거더 띠장이 한 줄로 관통하는 9×8 장갑함 기관 본부.",
        tags=["모듈집", "시계탑", "보일러철골", "황동거더", "본부"],
        shape="gable", w=9, h=8, wall="brass-iron", roof="rusted-iron", roof_h=3, jetty_y=2,
        right_turret=True, turret_clock=True,
        door_stamp="door-iron-double", door_dx=2,
        addons=[
            A("win-factory-arch", 1, 6), A("win-factory-arch", 4, 6),
            A("win-factory-arch", 1, 3), A("win-factory-arch", 4, 3),
            A("wall-steam-pipe", 5, 6),
            A("roof-smokestack-brick", 1, 0), A("roof-exhaust-brass", 4, 0),
        ],
    ),
    HouseRecipe(
        id="sp-v2-house-35", ko="평옥상 주철난간 고압 보일러 기관 요새",
        desc="3/4 리벳 강판 평옥상과 주철 난간 위로 쌍배기관과 벽돌 연통이 솟아오른 6×6 고압 보일러 요새.",
        tags=["모듈집", "평옥상", "철제난간", "보일러요새"],
        shape="parapet_keep", w=6, h=6, wall="brass-iron", roof="rusted-iron", roof_h=2, jetty_y=1,
        door_stamp="door-iron-double", door_dx=2,
        addons=[
            A("win-factory-arch", 1, 4), A("win-factory-arch", 4, 4),
            A("win-brass-porthole", 1, 2), A("win-brass-porthole", 2, 2),
            A("win-brass-porthole", 3, 2), A("win-brass-porthole", 4, 2),
            A("roof-smokestack-brick", 1, 0), A("roof-exhaust-brass", 4, 0),
        ],
    ),
    HouseRecipe(
        id="sp-v2-house-36", ko="평옥상 주철난간 시립 증기 펌프·발전소",
        desc="주철 파라펫 난간 옥상과 황동 거더 아래 증기 압력계 배관·아치창·철제 쌍문이 정렬된 8×6 발전소.",
        tags=["모듈집", "평옥상", "발전소", "펌프장", "철제난간"],
        shape="parapet_keep", w=8, h=6, wall="victorian-brick", roof="soot-slate", roof_h=2, jetty_y=1,
        door_stamp="door-iron-double", door_dx=3,
        addons=[
            A("win-factory-arch", 1, 4), A("wall-steam-pipe", 2, 4),
            A("wall-steam-pipe", 5, 4), A("win-factory-arch", 6, 4),
            A("win-brass-porthole", 1, 2), A("win-brass-porthole", 3, 2),
            A("win-brass-porthole", 4, 2), A("win-brass-porthole", 6, 2),
            A("roof-smokestack-brick", 1, 0), A("roof-exhaust-brass", 3, 0), A("roof-smokestack-brick", 6, 0),
        ],
    ),
    HouseRecipe(
        id="sp-v2-house-37", ko="소형 6칸 수정궁 동제 아치 유리 박람관",
        desc="동제 볼트 지붕 리브와 아케이드 창살이 8px 주기로 일치하고 스팬드럴 유리 쌍문이 대칭인 6×5 박람관.",
        tags=["모듈집", "유리온실", "박람관", "수정궁", "동제아치"],
        shape="conservatory", w=6, h=5, wall="copper-arcade", roof="copper-vault", roof_h=3,
        door_stamp="door-arcade-glass", door_dx=2,
    ),
    HouseRecipe(
        id="sp-v2-house-38", ko="장형 8칸 수정궁 만국 증기기관 전람관",
        desc="8칸 동제 배럴 볼트 지붕과 플라이휠 실루엣이 비치는 유리벽 정중앙에 아치 쌍문이 놓인 8×5 전람관.",
        tags=["모듈집", "유리온실", "만국박람회", "수정궁", "장형"],
        shape="conservatory", w=8, h=5, wall="copper-arcade", roof="copper-vault", roof_h=3,
        door_stamp="door-arcade-glass", door_dx=3,
    ),
    HouseRecipe(
        id="sp-v2-house-39", ko="T자형 10칸 중앙 볼트 제국 수정궁 대온실",
        desc="10칸 동제 볼트 본동과 4칸 중앙 볼트 현관동이 45도 황동·동제 골이음 리브로 맞물리는 10×7 대온실.",
        tags=["모듈집", "유리온실", "T자형", "수정궁", "대형"],
        shape="conservatory_T", w=10, h=7, wall="copper-arcade", roof="copper-vault", roof_h=3, wing_w=4,
        door_stamp="door-arcade-glass", door_dx=4, door_dy=6,
    ),
    HouseRecipe(
        id="sp-v2-house-40", ko="좌측 시계탑 황동거더 런던 시장 길드 관저",
        desc="왼편 석회암·청록동판 사각 시계탑 파빌리온과 오른편 반목조·황동거더 박공 본관이 일체화된 9×8 시장 관저.",
        tags=["모듈집", "시계탑", "관저", "황동거더", "청록동판"],
        shape="gable", w=9, h=8, wall="soot-ashlar", wall_top="timber-industrial", roof="verdigris-copper",
        roof_h=3, jetty_y=2, stud_seams=(4, 5, 6, 7, 8),
        left_turret=True, turret_clock=True,
        door_stamp="door-victorian-pub", door_dx=5,
        addons=[
            A("win-victorian-sash", 4, 6), A("win-victorian-sash", 7, 6),
            A("win-victorian-sash", 4, 3), A("win-victorian-sash", 5, 3),
            A("win-victorian-sash", 6, 3), A("win-victorian-sash", 7, 3),
            A("roof-smokestack-brick", 7, 0),
        ],
    ),
]


def audit_all_recipes(recipes: list[HouseRecipe], bank: SPModularBank) -> list[AssembledHouse]:
    """Assemble all 40 houses and enforce strict geometric + palette/alpha/pure-black invariants."""
    if len(recipes) != 40:
        raise RuntimeError(f"Expected 40 recipes, got {len(recipes)}")

    assembled: list[AssembledHouse] = []
    seen_ids: set[str] = set()

    with tempfile.TemporaryDirectory(prefix="sp_v2_houses_") as tmpd:
        tmp_dir = Path(tmpd)
        for idx, r in enumerate(recipes, start=1):
            expected_id = f"sp-v2-house-{idx:02d}"
            if r.id != expected_id or r.id in seen_ids:
                raise RuntimeError(f"Recipe ID mismatch at #{idx}: got {r.id}, expected {expected_id}")
            seen_ids.add(r.id)

            # Check outer corner quoin safety on main door
            dw = bank.stamps[r.door_stamp].width // T
            if r.door_dx <= 0 or (r.door_dx + dw) >= r.w:
                raise RuntimeError(f"{r.id}: main door [{r.door_dx}..{r.door_dx + dw - 1}] hits outer corner quoin!")

            # Check multi-wing 2-wide door centering on T_center
            if r.shape in ("T_center", "conservatory_T") and dw == 2 and r.wing_w < 4:
                raise RuntimeError(f"{r.id}: 2-wide door on T-wing requires wing_w >= 4!")

            # Check addons against outer corner columns and post_cols / stud_seams
            for ad in r.addons:
                if ad.stamp in ("win-small-sash", "sign-right"):
                    sw = 1
                else:
                    sw = bank.stamps[ad.stamp].width // T
                if ad.dx <= 0 or (ad.dx + sw) >= r.w:
                    raise RuntimeError(f"{r.id}: addon {ad.stamp} at dx={ad.dx} hits outer corner column!")
                if not ad.stamp.startswith("roof-") and ad.stamp not in ("sign-gear-hanging", "sign-right"):
                    for pcol in r.post_cols:
                        if ad.dx <= pcol < ad.dx + sw:
                            raise RuntimeError(f"{r.id}: pilaster col {pcol} collides with {ad.stamp} at dx={ad.dx}!")

            ah = assemble_house_recipe(r, bank)
            out_png = tmp_dir / f"{r.id}.png"
            ah.image.save(out_png, format="PNG")
            rep = verify_sprite(out_png, ALLOWED_RGB, forbid_pure_black=True)
            if not rep.ok:
                raise RuntimeError(
                    f"{r.id} FAILED verify_sprite: pv={rep.palette_violations} "
                    f"av={rep.alpha_violations} black={rep.pure_black_pixels} errors={rep.errors}"
                )
            assembled.append(ah)

    return assembled


def _load_font(size: int) -> ImageFont.ImageFont | ImageFont.FreeTypeFont:
    for p in (
        "/home/main/.local/share/fonts/NanumGothic.ttf",
        "/usr/share/fonts/truetype/nanum/NanumSquareB.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ):
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def render_40_preview_7x6(assembled: list[AssembledHouse], out_path: Path) -> None:
    """Render `/tmp/sp_v2_40houses_preview.png` arranged in a crisp 7 cols x 6 rows wide grid."""
    cols, rows = 7, 6
    scale = 2
    pad = 12
    font = _load_font(12)

    col_widths = [0] * cols
    row_heights = [0] * rows
    for i, ah in enumerate(assembled):
        r_i, c_i = divmod(i, cols)
        cw = max(ah.image.width * scale + 16, 176)
        ch = ah.image.height * scale + 32
        col_widths[c_i] = max(col_widths[c_i], cw)
        row_heights[r_i] = max(row_heights[r_i], ch)

    sheet_w = pad + sum(w + pad for w in col_widths)
    sheet_h = pad + sum(h + pad for h in row_heights)
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (22, 21, 32, 255))
    draw = ImageDraw.Draw(sheet)

    y_cur = pad
    for r_i in range(rows):
        x_cur = pad
        rh_px = row_heights[r_i]
        for c_i in range(cols):
            idx = r_i * cols + c_i
            cw_px = col_widths[c_i]
            if idx < len(assembled):
                ah = assembled[idx]
                iw, ih = ah.image.width * scale, ah.image.height * scale
                draw.rectangle([x_cur, y_cur, x_cur + cw_px, y_cur + rh_px], fill=(34, 32, 48, 255), outline=(76, 72, 98, 255))
                num = ah.recipe.id.split("-")[-1]
                label = f"#{num} {ah.recipe.w}x{ah.recipe.h} {ah.recipe.ko[:11]}"
                draw.text((x_cur + 6, y_cur + 6), label, fill=(242, 234, 210, 255), font=font)
                up = ah.image.resize((iw, ih), Image.Resampling.NEAREST)
                sx = x_cur + (cw_px - iw) // 2
                sy = y_cur + 24 + (rh_px - 28 - ih)
                sheet.alpha_composite(up, (sx, sy))
            x_cur += cw_px + pad
        y_cur += rh_px + pad

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")
    print(f"OK 7x6 preview -> {out_path} ({sheet.width}x{sheet.height})")


def render_4x_quadrant_sheets(assembled: list[AssembledHouse]) -> list[Path]:
    """Render 4x nearest-neighbor VQA audit sheets `/tmp/sp_audit_q1.png` .. `/tmp/sp_audit_q4.png` (10 houses each)."""
    scale = 4
    cols = 4
    pad = 16
    font = _load_font(15)
    out_paths: list[Path] = []

    for q in range(4):
        subset = assembled[q * 10 : (q + 1) * 10]
        rows = (len(subset) + cols - 1) // cols  # 3 rows (4, 4, 2)
        col_widths = [0] * cols
        row_heights = [0] * rows
        for i, ah in enumerate(subset):
            r_i, c_i = divmod(i, cols)
            cw = max(ah.image.width * scale + 24, 280)
            ch = ah.image.height * scale + 42
            col_widths[c_i] = max(col_widths[c_i], cw)
            row_heights[r_i] = max(row_heights[r_i], ch)

        sheet_w = pad + sum(w + pad for w in col_widths)
        sheet_h = pad + sum(h + pad for h in row_heights)
        sheet = Image.new("RGBA", (sheet_w, sheet_h), (20, 19, 30, 255))
        draw = ImageDraw.Draw(sheet)

        y_cur = pad
        for r_i in range(rows):
            x_cur = pad
            rh_px = row_heights[r_i]
            for c_i in range(cols):
                idx = r_i * cols + c_i
                cw_px = col_widths[c_i]
                if idx < len(subset):
                    ah = subset[idx]
                    iw, ih = ah.image.width * scale, ah.image.height * scale
                    draw.rectangle(
                        [x_cur, y_cur, x_cur + cw_px, y_cur + rh_px],
                        fill=(33, 31, 46, 255),
                        outline=(86, 80, 110, 255),
                        width=2,
                    )
                    num = ah.recipe.id.split("-")[-1]
                    hdr = f"#{num} [{ah.recipe.shape}] {ah.recipe.w}x{ah.recipe.h} — {ah.recipe.ko}"
                    draw.text((x_cur + 8, y_cur + 8), hdr[:36], fill=(246, 236, 205, 255), font=font)
                    up = ah.image.resize((iw, ih), Image.Resampling.NEAREST)
                    sx = x_cur + (cw_px - iw) // 2
                    sy = y_cur + 32 + (rh_px - 38 - ih)
                    sheet.alpha_composite(up, (sx, sy))
                x_cur += cw_px + pad
            y_cur += rh_px + pad

        q_path = Path(f"/tmp/sp_audit_q{q + 1}.png")
        sheet.save(q_path, format="PNG")
        out_paths.append(q_path)
        print(f"OK 4x VQA Q{q + 1} -> {q_path} ({sheet.width}x{sheet.height})")

    return out_paths


def main() -> None:
    bank = SPModularBank()
    assembled = audit_all_recipes(HOUSE_RECIPES_40, bank)
    print(f"VERIFIED {len(assembled)}/40 assembled Steampunk houses (pv=0, av=0, black=0, geometry PASS)")
    render_40_preview_7x6(assembled, Path("/tmp/sp_v2_40houses_preview.png"))
    render_4x_quadrant_sheets(assembled)


if __name__ == "__main__":
    main()
