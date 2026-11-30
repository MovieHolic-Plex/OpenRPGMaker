#!/usr/bin/env python3
"""Deterministic Tile-Modular Building Assembler & 42 VQA-Verified House/Shop/Castle/Conservatory Recipes for wizarding-ogv2-v5."""
from __future__ import annotations

from dataclasses import dataclass, field
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[3]
V5_PIECES = ROOT / "tiledata" / "wizarding-ogv2-v5" / "pieces"
V3_AT_DIR = ROOT / "tiledata" / "wizarding-ogv2-v3" / "autotile"
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
T = 16

RGBA = tuple[int, int, int, int]

ROOF_RAMP_MAP: dict[str, str] = {
    "slate": "kawara",
    "snow-slate": "kawara",
    "amethyst": "pavement",
    "verdigris": "teal",
    "crimson": "brick",
    "snow-timber": "cedar",
    "mint": "midori",
}


def _load_ramps() -> tuple[dict[str, list[RGBA]], dict[tuple[int, int, int], tuple[str, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    inv: dict[tuple[int, int, int], tuple[str, int]] = {}
    for k, hexes in raw.items():
        cols = [(int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16), 255) for c in hexes]
        ramps[k] = cols
        for idx, rgba in enumerate(cols):
            inv.setdefault(rgba[:3], (k, idx))
    return ramps, inv


RAMPS, INV_RAMP = _load_ramps()


def R(ramp: str, idx: int) -> RGBA:
    cols = RAMPS[ramp]
    return cols[max(0, min(len(cols) - 1, idx))]


def _darken_px(rgba: RGBA, steps: int = 1) -> RGBA:
    if rgba[3] == 0:
        return rgba
    hit = INV_RAMP.get(rgba[:3])
    if not hit:
        return rgba
    rname, idx = hit
    return R(rname, max(0, idx - steps))


def _load_crop_grid(stem: str) -> list[list[Image.Image]]:
    im = Image.open(V5_PIECES / f"{stem}.png").convert("RGBA")
    cols, rows = im.width // T, im.height // T
    return [
        [im.crop((cx * T, ry * T, (cx + 1) * T, (ry + 1) * T)) for cx in range(cols)]
        for ry in range(rows)
    ]


def _make_tudor_small_casement() -> Image.Image:
    """16x16 dark-oak framed upper casement window (y=5..15, preserves y=0..4 wall-plate/eave shadow!)."""
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = im.load()
    assert px is not None
    for x in range(3, 13):
        px[x, 5] = R("darkwood", 0) if x in (3, 12) else R("wood", 4 if x < 9 else 3)
        px[x, 6] = R("darkwood", 0) if x in (3, 12) else R("darkwood", 2)
    for y in range(7, 14):
        px[3, y] = R("darkwood", 0)
        px[4, y] = R("darkwood", 3)
        px[11, y] = R("darkwood", 2)
        px[12, y] = R("darkwood", 0)
        for x in range(5, 11):
            if x == 7:
                px[x, y] = R("darkwood", 2)
            elif y == 10:
                px[x, y] = R("darkwood", 2)
            else:
                c = R("cream", 6) if (x == 6 and y == 8) else (R("yellow", 5) if y in (8, 9, 11, 12) else R("orange", 4))
                if (x + y) % 3 == 0:
                    c = R("orange", 3)
                px[x, y] = c
    for x in range(2, 14):
        px[x, 14] = R("darkwood", 0) if x in (2, 13) else R("wood", 5 if x < 9 else 4)
    for x in range(3, 13):
        px[x, 15] = R("darkwood", 1 if x < 9 else 0)
    return im


class V5ModularBank:
    def __init__(self) -> None:
        self.walls = {
            k: _load_crop_grid(f"wz-v5-wall-{k}")
            for k in ("gothic-ashlar", "tudor-cream", "dark-brick", "slate-tower", "glass-conservatory")
        }
        self.wall_sheets = {
            k: Image.open(V5_PIECES / f"wz-v5-wall-{k}.png").convert("RGBA")
            for k in ("gothic-ashlar", "tudor-cream", "dark-brick", "slate-tower")
        }
        self.jetty = _load_crop_grid("wz-v5-band-jetty-beams")[0]
        self.parapet = _load_crop_grid("wz-v5-parapet-crenel")[0]
        self.roofs = {
            k: _load_crop_grid(f"wz-v5-roof-{k}")
            for k in (
                "slate",
                "amethyst",
                "verdigris",
                "crimson",
                "mint",
                "snow-slate",
                "snow-timber",
                "glass-arch",
            )
        }
        self.stamps = {
            k: Image.open(V5_PIECES / f"wz-v5-{k}.png").convert("RGBA")
            for k in (
                "win-gothic-lancet",
                "win-gothic-rose",
                "win-tudor-lattice",
                "win-arched-stone",
                "bay-tomes",
                "bay-potions",
                "bay-sweets",
                "bay-artifacts",
                "door-gothic-double",
                "door-castle-single",
                "door-shop-wood",
                "door-conservatory",
                "roof-dormer",
                "roof-chimney-stone",
                "roof-chimney-brick",
                "turret-cone-slate",
                "parapet-crenel",
                "sign-hanging-iron",
            )
        }
        self.tudor_small_win = _make_tudor_small_casement()
        self.sign_right_mount = self.stamps["sign-hanging-iron"].transpose(Image.FLIP_LEFT_RIGHT)
        self.forecourt_stone = Image.open(V3_AT_DIR / "flagstone-road" / "b00.png").convert("RGBA")
        self.forecourt_snow = Image.open(V3_AT_DIR / "snow-cobble" / "b00.png").convert("RGBA")


@dataclass(frozen=True)
class AddonPlacement:
    stamp: str  # stamp id, or "win-tudor-small", or "sign-right"
    dx: int
    dy: int
    px_offset_x: int = 0  # exact pixel nudge (e.g. centering rose on odd width or flush-mounting sign!)


@dataclass(frozen=True)
class HouseRecipe:
    id: str
    ko: str
    desc: str
    tags: list[str]
    shape: str  # rect | gable | twin_gable | triple_gable | L_left | L_right | T_center | U_court | parapet_keep | conservatory | conservatory_T
    w: int
    h: int
    wall: str
    roof: str
    roof_h: int = 3
    wing_w: int = 3
    jetty_y: int | None = None
    wall_top: str | None = None
    right_unit_wall: str | None = None
    secondary_roof: str | None = None
    tertiary_roof: str | None = None
    post_cols: tuple[int, ...] = ()
    stud_seams: tuple[int, ...] = ()  # tile seam x indices for subtle 2px Tudor half-timber studs!
    h_beam_rows: tuple[int, ...] = ()  # tile row y indices for horizontal Tudor timber lintel beam!
    left_turret: bool = False
    right_turret: bool = False
    door_stamp: str = "door-shop-wood"
    door_dx: int = 1
    door_dy: int | None = None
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
    bank: V5ModularBank,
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
        if cur_key == "glass-conservatory":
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


def _paint_tudor_studs_and_beams(
    canvas: Image.Image,
    stud_seams: tuple[int, ...],
    h_beam_rows: tuple[int, ...],
    wall_y0_tile: int,
    H: int,
    W: int,
) -> None:
    """Add crisp 2px vertical oak studs at empty tile seams & horizontal lintel beams on Tudor walls (`R2-08`)."""
    cpx = canvas.load()
    assert cpx is not None
    y_top = wall_y0_tile * T + 3
    y_bot = H * T - 9
    for sx_tile in stud_seams:
        px_l = sx_tile * T - 1
        px_r = sx_tile * T
        for py in range(y_top, y_bot):
            if 0 <= px_l < canvas.width:
                cpx[px_l, py] = R("wood", 3)
            if 0 <= px_r < canvas.width:
                cpx[px_r, py] = R("darkwood", 2)
    for hy_tile in h_beam_rows:
        py0 = hy_tile * T
        for px in range(3, W * T - 3):
            cpx[px, py0] = R("wood", 4)
            cpx[px, py0 + 1] = R("darkwood", 2)


def _paint_party_wall_pier_and_firewall(
    canvas: Image.Image,
    wall_key: str,
    seam_tile_x: int,
    rh_tiles: int,
    H_tiles: int,
    is_snow: bool,
) -> None:
    """Draw a clean 4px shared party-wall pier AND a continuous roof firewall coping across the ridge (`R2-08` fix!)."""
    cpx = canvas.load()
    assert cpx is not None
    seam_px = seam_tile_x * T
    # 1) Roof party-wall stone firewall coping (py = 2 .. rh*T - 1, 4px wide straddling seam_px - 2 .. seam_px + 1)
    for py in range(2, rh_tiles * T):
        if py == 2:
            cols = (R("kuro", 0), R("kuro", 0), R("kuro", 0), R("kuro", 0))
        elif is_snow and (py <= 9 or py >= rh_tiles * T - 8):
            cols = (R("white", 6), R("white", 5), R("coolwhite", 4), R("coolwhite", 3))
        else:
            step = (py % 4 == 0)
            cols = (
                R("stone", 2),
                R("stone", 4 if step else 6),
                R("stone", 3 if step else 4),
                R("kuro", 1),
            )
        for dx, col in enumerate(cols):
            cpx[seam_px - 2 + dx, py] = col

    # 2) Shared wall pier (py = rh*T .. H*T - 1)
    is_wood = wall_key == "tudor-cream"
    y0_px, y1_px = rh_tiles * T, H_tiles * T
    for y in range(y0_px, y1_px):
        if y == y1_px - 1:
            cols = (R("kuro", 0), R("kuro", 0), R("kuro", 0), R("kuro", 0))
        elif y >= y1_px - 8:
            cols = (R("stone", 4), R("stone", 3), R("stone", 2), R("stone", 1))
        elif is_wood:
            cols = (R("wood", 4), R("darkwood", 3), R("darkwood", 2), R("darkwood", 1))
        else:
            cols = (R("stone", 5), R("stone", 4), R("stone", 3), R("stone", 2))
        if y < y0_px + 3:
            cols = tuple(_darken_px(c, 2) for c in cols)  # type: ignore[assignment]
        for dx, col in enumerate(cols):
            cpx[seam_px - 2 + dx, y] = col


def _paint_wall_matched_gable(
    canvas: Image.Image,
    bank: V5ModularBank,
    wall_key: str,
    roof_key: str,
    x0_tile: int,
    rw_tiles: int,
    wall_top_tile_y: int,
) -> tuple[int, int]:
    """Seat a symmetric pointed gable FLUSH on top of `wall_top_tile_y`.
    Returns `(cx_mid, gy_top)` so N-S wing ridges know the exact gable apex!
    """
    wsheet = bank.wall_sheets.get(wall_key, bank.wall_sheets["gothic-ashlar"])
    wpx = wsheet.load()
    cpx = canvas.load()
    assert wpx is not None and cpx is not None

    is_tudor = wall_key == "tudor-cream"
    is_snow = roof_key.startswith("snow-")
    # Keep >= 5px clear margin on 3-wide wings (38px in 48px!) and >= 20px on 5-wide houses (38..40px in 80px!)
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

        if is_snow and dy >= 1:
            for sx in (xl - 1, xl, xr, xr + 1):
                if 0 <= sx < canvas.width and py - 2 >= 2:
                    cpx[sx, py - 2] = R("white", 6) if sx < cx_mid else R("coolwhite", 5)
                    cpx[sx, py - 1] = R("coolwhite", 4) if sx < cx_mid else R("coolwhite", 3)

        for px in range(xl, xr + 1):
            if not (0 <= px < canvas.width):
                continue
            d_edge = min(px - xl, xr - px)
            if dy >= gh - 3:
                if px in (xl, xr):
                    cpx[px, py] = R("darkwood", 0) if is_tudor else R("kuro", 0)
                elif dy == gh - 3:
                    cpx[px, py] = R("wood", 4) if is_tudor else R("stone", 5 if px < cx_mid else 4)
                elif dy == gh - 2:
                    cpx[px, py] = R("darkwood", 2) if is_tudor else R("stone", 3 if px < cx_mid else 2)
                else:
                    cpx[px, py] = R("darkwood", 0) if is_tudor else R("kuro", 0)
            elif d_edge == 0:
                cpx[px, py] = R("darkwood", 0) if is_tudor else R("kuro", 0)
            elif d_edge in (1, 2):
                if is_tudor:
                    cpx[px, py] = R("wood", 4 if px < cx_mid else 3) if d_edge == 1 else R("darkwood", 2)
                else:
                    cpx[px, py] = R("stone", 6 if px < cx_mid else 4) if d_edge == 1 else R("stone", 3 if px < cx_mid else 2)
            elif d_edge == 3:
                base_c = wpx[16 + (px % 16), 16 + (py % 16)]
                cpx[px, py] = _darken_px(base_c, 2)
            else:
                base_c = wpx[16 + (px % 16), 16 + (py % 16)]
                if is_tudor and (px in (cx_mid - 1, cx_mid)):
                    base_c = R("darkwood", 3 if px == cx_mid - 1 else 2)
                cpx[px, py] = base_c

    # Recessed mullioned round/pointed attic oculus (`R2-08` polish — dark mullion cross + carved sill!)
    wy0 = gy_bot - 13
    for wy in range(wy0, wy0 + 7):
        whw = 2 if wy in (wy0, wy0 + 6) else 3
        for wx in range(cx_mid - whw, cx_mid + whw):
            if wy == wy0 + 6:
                cpx[wx, wy] = R("wood", 4) if is_tudor else R("stone", 5)
            elif wx in (cx_mid - whw, cx_mid + whw - 1) or wy == wy0:
                cpx[wx, wy] = R("darkwood", 0) if is_tudor else R("kuro", 0)
            elif wx == cx_mid - 1 or wy == wy0 + 3:
                cpx[wx, wy] = R("kuro", 1)
            else:
                cpx[wx, wy] = R("yellow", 4) if (wy == wy0 + 2 and wx < cx_mid) else R("orange", 2)

    if gy_top - 1 >= 1:
        cpx[cx_mid - 1, gy_top - 1] = R("yellow", 5) if is_tudor else R("stone", 6)
        cpx[cx_mid, gy_top - 1] = R("orange", 4) if is_tudor else R("stone", 4)
    return cx_mid, gy_top


def _paint_pitched_roof_box(
    canvas: Image.Image,
    bank: V5ModularBank,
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


def _tinted_parapet_tiles(bank: V5ModularBank, wall_key: str) -> list[Image.Image]:
    if wall_key != "slate-tower":
        return bank.parapet
    out: list[Image.Image] = []
    for src in bank.parapet:
        im = src.copy()
        px = im.load()
        assert px is not None
        for y in range(im.height):
            for x in range(im.width):
                rgba = px[x, y]
                if rgba[3] == 0:
                    continue
                hit = INV_RAMP.get(rgba[:3])
                if hit and hit[0] == "stone":
                    px[x, y] = R("kawara", min(6, hit[1]))
        out.append(im)
    return out


def _paint_parapet_flat_roof(
    canvas: Image.Image,
    bank: V5ModularBank,
    wall_key: str,
    W: int,
    rh: int,
) -> None:
    """True 3/4 flat stone castle battlement roof terrace (`R2-07` fix:
    slate-tinted parapet on `slate-tower`, and NO inward-facing exterior machicolation corbels on `ry=0`!).
    """
    cpx = canvas.load()
    assert cpx is not None
    is_slate = wall_key == "slate-tower"
    deck_ramp = "kawara" if is_slate else "stone"
    ptiles = _tinted_parapet_tiles(bank, wall_key)

    # Paved stone roof terrace across y = 5 .. rh*T - 1, x = 0 .. W*T - 1
    for y in range(5, rh * T):
        for x in range(W * T):
            if x in (0, W * T - 1):
                cpx[x, y] = R("kuro", 0)
            elif x in (1, 2, 3) or x in (W * T - 4, W * T - 3, W * T - 2):
                cpx[x, y] = R(deck_ramp, 5 if x < W * T // 2 else 3)
            elif (y % 5 == 0) or ((x + (y // 5) * 4) % 8 == 0):
                cpx[x, y] = R(deck_ramp, 2)
            else:
                cpx[x, y] = R(deck_ramp, 3 if y < 12 else 4)

    # North battlement merlons ONLY (y = 0..9 of parapet tile + 1px dark interior coping base at y = 10!)
    for rx in range(W):
        pc = 0 if rx == 0 else (2 if rx == W - 1 else 1)
        north_merlon = ptiles[pc].crop((0, 0, T, 10))
        _paste_stamp_px(canvas, north_merlon, rx * T, 0)
    for x in range(1, W * T - 1):
        cpx[x, 10] = R("kuro", 1)

    # South front overhanging battlement + machicolations (`ry = rh - 1`)
    for rx in range(W):
        pc = 0 if rx == 0 else (2 if rx == W - 1 else 1)
        _paste(canvas, ptiles[pc], rx, rh - 1)


def _paint_south_wing(
    canvas: Image.Image,
    bank: V5ModularBank,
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
    """Paint a 3-wide OR 4-wide south-projecting wing with FULLY CONVERGED 45° valleys,
    perpendicular left-sunlit/right-shaded wing shingles, organic snow ridges, and 5px-margined gables (`R2-02` fix!).
    """
    rgrid = bank.roofs[roof_key]
    r_mid_px = rgrid[1][1].load()
    r_lverge_px = rgrid[1][0].load()
    r_rverge_px = rgrid[1][2].load()
    r_eave_px = rgrid[2][1].load()
    cpx = canvas.load()
    assert cpx is not None and r_mid_px is not None and r_lverge_px is not None and r_rverge_px is not None and r_eave_px is not None
    join_y = main_roof_h - 1
    wing_eave_y = total_h - wing_wall_h - 1
    has_l_val = wx0 > 0
    has_r_val = (wx0 + wing_w) < main_w
    is_snow = roof_key.startswith("snow-")

    wing_x0_px = wx0 * T
    wing_x1_px = (wx0 + wing_w) * T - 1
    mid_px = wing_x0_px + (wing_w * T) // 2
    half_w = (wing_w * T) // 2
    join_bot_py = (join_y + 1) * T - 1
    apex_py = max(14, join_bot_py - half_w + 2)
    wing_eave_bot_py = (wing_eave_y + 1) * T - 1

    # 1) Sample ACTUAL roof shingle & verge pixels from `rgrid` bounded by symmetrical `/\` 45° valleys & outer hip ridges (`R3-01A` + `R3-01B` fix!)
    for py in range(apex_py, wing_eave_bot_py + 1):
        if py <= join_bot_py:
            span = min(half_w, max(1, (py - apex_py) * half_w // max(1, join_bot_py - apex_py)))
            xl = mid_px - span
            xr = mid_px + span - 1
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
                if is_snow:
                    cpx[px, py] = R("white", 6 if px == xl + 1 else 4)
                elif has_l_val:
                    cpx[px, py] = R("kuro", 1) if px == xl else R("ibushi", 5)
                else:
                    # 3D sunlit outer hip ridge!
                    cpx[px, py] = R("kuro", 1) if px == xl else R("stone", 6)
            elif on_r_diag:
                if is_snow:
                    cpx[px, py] = R("coolwhite", 5 if px == xr - 1 else 3)
                elif has_r_val:
                    cpx[px, py] = R("kuro", 1) if px == xr else R("ibushi", 3)
                else:
                    # 3D shaded outer hip ridge!
                    cpx[px, py] = R("kuro", 1) if px == xr else R("stone", 4)
            elif is_eave_band:
                dy_e = wing_eave_bot_py - py
                e_rgba = r_eave_px[px % T, T - 1 - dy_e]
                cpx[px, py] = e_rgba if px < mid_px else _darken_px(e_rgba, 1)
            else:
                base_rgba = r_mid_px[px % T, py % T]
                cpx[px, py] = base_rgba if px < mid_px else _darken_px(base_rgba, 1)

    # 2) Wing south wall + flush wall-matched front gable!
    _paint_wall_box(canvas, bank, wall_key, wx0, wing_eave_y + 1, wing_w, wing_wall_h)
    _cx_g, gable_top_py = _paint_wall_matched_gable(canvas, bank, wall_key, roof_key, wx0, wing_w, wing_eave_y + 1)

    # 3) Outlined 3D N-S central ridge cap ONLY from `apex_py` down to `gable_top_py - 1`!
    for py in range(apex_py + 1, gable_top_py):
        seg = (py % 5 == 0)
        if is_snow:
            # Organic 3D snow-draped ridge with coolwhite shadow outline (NOT a flat white stick!)
            wob = 1 if (py % 4 in (1, 2)) else 0
            cpx[mid_px - 3 - wob, py] = R("coolwhite", 3)
            cpx[mid_px - 2 - wob, py] = R("white", 6)
            cpx[mid_px - 1, py] = R("white", 6)
            cpx[mid_px, py] = R("coolwhite", 5)
            cpx[mid_px + 1 + wob, py] = R("coolwhite", 3)
            cpx[mid_px + 2 + wob, py] = R("kuro", 2)
        else:
            cpx[mid_px - 2, py] = R("kuro", 1)
            cpx[mid_px - 1, py] = R("stone", 4 if seg else 6)
            cpx[mid_px, py] = R("stone", 3 if seg else 4)
            cpx[mid_px + 1, py] = R("kuro", 1)

    # 4) Realistic 3px vertical ambient-occlusion shadow cast by the projecting wing onto recessed north walls!
    main_wall_y0 = main_roof_h * T
    main_wall_y1 = (main_roof_h + 3) * T
    if has_l_val:
        for sy in range(main_wall_y0, main_wall_y1):
            for sdx, st in ((1, 2), (2, 1), (3, 1)):
                sx = wx0 * T - sdx
                if 0 <= sx < canvas.width and cpx[sx, sy][3] > 0:
                    cpx[sx, sy] = _darken_px(cpx[sx, sy], st)
    if has_r_val:
        for sy in range(main_wall_y0, main_wall_y1):
            for sdx, st in ((0, 2), (1, 2), (2, 1)):
                sx = (wx0 + wing_w) * T + sdx
                if 0 <= sx < canvas.width and cpx[sx, sy][3] > 0:
                    cpx[sx, sy] = _darken_px(cpx[sx, sy], st)


def _paint_conservatory_t_wing(canvas: Image.Image, bank: V5ModularBank, wx0: int, wing_w: int, W: int, rh: int, H: int) -> None:
    """Dedicated N-S wrought-iron & glass barrel-vault pavilion for `conservatory_T` (`R2-04` fix:
    converging diagonal iron valley ribs, central N-S iron spine, 8px phase-matched glass panes, zero black end-girders!).
    """
    cpx = canvas.load()
    assert cpx is not None
    wing_x0_px = wx0 * T
    wing_x1_px = (wx0 + wing_w) * T - 1
    mid_px = wing_x0_px + (wing_w * T) // 2
    half_w = (wing_w * T) // 2  # 32px for 4-wide
    join_bot_py = rh * T - 1    # py = 47
    apex_py = 16
    wing_eave_bot_py = (H - 2) * T - 1  # py = 79

    # Connect N-S iron spine all the way up to main conservatory ridge cresting (py = 5..16)!
    for py in range(5, apex_py):
        cpx[mid_px - 1, py] = R("steel", 4) if py % 3 != 0 else R("kuro", 1)
        cpx[mid_px, py] = R("kuro", 1)

    for py in range(apex_py, wing_eave_bot_py + 1):
        if py <= join_bot_py:
            span = min(half_w, max(1, (py - apex_py) * half_w // max(1, join_bot_py - apex_py)))
            xl, xr = mid_px - span, mid_px + span - 1
        else:
            xl, xr = wing_x0_px, wing_x1_px

        for px in range(xl, xr + 1):
            tx = px % 16
            sub_x = tx % 8
            on_outer = (px == wing_x0_px or px == wing_x1_px) and py > join_bot_py
            on_verge = (px - wing_x0_px in (1, 2) or wing_x1_px - px in (1, 2)) and py > join_bot_py
            on_val = py <= join_bot_py and (px - xl <= 1 or xr - px <= 1)
            on_spine = px in (mid_px - 1, mid_px)
            on_eave = py >= wing_eave_bot_py - 3

            if on_outer:
                cpx[px, py] = R("kuro", 0)
            elif on_verge:
                cpx[px, py] = R("steel", 4 if px < mid_px else 2)
            elif on_val:
                cpx[px, py] = R("steel", 4) if (px - xl == 1 or xr - px == 1) else R("kuro", 0)
            elif on_spine:
                cpx[px, py] = R("steel", 5 if px == mid_px - 1 else 3) if py % 4 != 0 else R("kuro", 1)
            elif on_eave:
                cpx[px, py] = R("kuro", 0) if py == wing_eave_bot_py else R("steel", 3 if (sub_x in (2, 3)) else 1)
            elif sub_x in (0, 7) or (py % 8 == 0):
                # 8px phase-matched wrought-iron ribs & purlins!
                cpx[px, py] = R("steel", 3) if sub_x == 0 else R("kuro", 1)
            else:
                left_side = px < mid_px
                streak = ((px + py) % 13) in (0, 1)
                if streak:
                    cpx[px, py] = R("coolwhite", 5 if left_side else 4)
                else:
                    cpx[px, py] = R("glass", 5 if left_side else 3) if (py % 3 != 0) else R("teal", 4 if left_side else 3)

    _paint_wall_box(canvas, bank, "glass-conservatory", wx0, H - 2, wing_w, 2)

    # 3px ambient-occlusion cast shadow on recessed main glass walls!
    for sy in range(rh * T, (rh + 2) * T):
        for sx in (wing_x0_px - 3, wing_x0_px - 2, wing_x0_px - 1, wing_x1_px + 1, wing_x1_px + 2, wing_x1_px + 3):
            if 0 <= sx < canvas.width and cpx[sx, sy][3] > 0:
                cpx[sx, sy] = _darken_px(cpx[sx, sy], 2 if abs(sx - wing_x0_px) == 1 or abs(sx - wing_x1_px) == 1 else 1)


def _paint_gothic_corner_pavilion(
    canvas: Image.Image,
    bank: V5ModularBank,
    recipe: HouseRecipe,
    tx0: int,
) -> None:
    """Orthogonal 3-tile-wide (`48px`) Gothic / Tudor Stepped Corner Spire Pavilion
    (replaces smooth cylindrical silo drums with authentic coursed masonry, corner quoins,
    corbelled cornice/jetty, 4-hipped shingled pavilion spire, spire lucarne, and leaded windows).
    """
    cpx = canvas.load()
    assert cpx is not None
    H = recipe.h
    ox = tx0 * T
    bot_py = H * T
    is_left = tx0 == 0
    wall_key = recipe.wall
    roof_key = recipe.roof
    is_tudor_top = recipe.wall_top == "tudor-cream"
    is_snow = roof_key.startswith("snow-")

    # Clear ONLY the outer half above `py = 32` so the main hall's ridge & shingles tuck cleanly
    # behind the inner hip of the spire with ZERO sky gap and ZERO protruding outer roof ears!
    for py in range(0, 32):
        for lx in range(3 * T):
            on_outer = (lx < 24) if is_left else (lx >= 24)
            if on_outer:
                cpx[ox + lx, py] = (0, 0, 0, 0)

    # 1) Orthogonal tower masonry (`y = 2 .. H - 1`, 1 full belfry storey taller than `rh = 3` main hall!)
    if is_tudor_top and recipe.jetty_y is not None:
        # Align pavilion oak jetty row (`y = recipe.roof_h + recipe.jetty_y`) with the main manor's jetty!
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
            top_wall_key="tudor-cream",
        )
        # Full-storey vertical oak timber studs (`lx = 15..16` & `lx = 31..32`) + horizontal bressummer beam (`py = 47..48`)!
        jetty_top_py = (2 + tower_jetty_rel) * T
        for py in range(35, jetty_top_py):
            for lx_l in (15, 31):
                cpx[ox + lx_l, py] = R("wood", 3)
                cpx[ox + lx_l + 1, py] = R("darkwood", 2)
        for lx in range(4, 3 * T - 4):
            cpx[ox + lx, 47] = R("wood", 4)
            cpx[ox + lx, 48] = R("darkwood", 2)
    else:
        _paint_wall_box(canvas, bank, wall_key, tx0, 2, 3, H - 2)
        # Crown stone/slate castle belfries with carved stone machicolation corbels (`py = 32..36`)
        ptiles = _tinted_parapet_tiles(bank, wall_key)
        for rx in range(3):
            pc = 0 if rx == 0 else (2 if rx == 2 else 1)
            corbel = ptiles[pc].crop((0, 11, T, T))
            _paste_stamp_px(canvas, corbel, ox + rx * T, 32)
        # Bevelled stone stringcourse molding separating upper belfry from lower hall storey
        belt_py = 57 if H <= 6 else 64
        belt_ramp = "kawara" if wall_key == "slate-tower" else "stone"
        for lx in range(2, 3 * T - 2):
            cpx[ox + lx, belt_py] = R(belt_ramp, 5 if lx < 24 else 4)
            cpx[ox + lx, belt_py + 1] = R("kuro", 1)

    # 2) Steep 4-hipped shingled Gothic pavilion spire (`py = 4 .. 31`) sampled from `bank.roofs[roof_key]`!
    rgrid = bank.roofs[roof_key]
    r_mid_px = rgrid[1][1].load()
    r_eave_px = rgrid[2][1].load()
    assert r_mid_px is not None and r_eave_px is not None

    # Wrought-iron / brass weathervane finial (`py = 1..4`)
    cpx[ox + 23, 1] = R("yellow", 5)
    cpx[ox + 24, 1] = R("orange", 4)
    for py in (2, 3):
        cpx[ox + 23, py] = R("yellow", 5 if py == 2 else 4)
        cpx[ox + 24, py] = R("orange", 3)
    for lx in range(21, 27):
        cpx[ox + lx, 4] = R("kuro", 0) if lx in (21, 26) else R("stone", 5 if lx < 24 else 3)

    for py in range(5, 32):
        if py >= 29:
            hw = 24  # Full 48px overhanging pavilion eaves (`lx = 0..47`)
        else:
            hw = min(24, 3 + (py - 5) * 21 // 24)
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
                if lx == xl:
                    cpx[px, py] = R("kuro", 0)
                elif is_snow:
                    cpx[px, py] = R("white", 6)
                elif is_tudor_top:
                    cpx[px, py] = R("wood", 4)
                else:
                    cpx[px, py] = R("stone", 6)
            elif on_r_hip:
                if lx == xr:
                    cpx[px, py] = R("kuro", 0)
                elif is_snow:
                    cpx[px, py] = R("coolwhite", 4)
                elif is_tudor_top:
                    cpx[px, py] = R("darkwood", 2)
                else:
                    cpx[px, py] = R("stone", 3)
            elif on_spine:
                seg = (py % 5 == 0)
                if is_snow:
                    cpx[px, py] = R("white", 6) if lx == 23 else R("coolwhite", 4)
                else:
                    cpx[px, py] = R("stone", 4 if seg else 6) if lx == 23 else R("stone", 2 if seg else 4)
            elif is_eave_band:
                dy_e = 31 - py
                e_rgba = r_eave_px[lx % T, T - 1 - dy_e]
                cpx[px, py] = e_rgba if lx < 24 else _darken_px(e_rgba, 1)
            else:
                base_rgba = r_mid_px[lx % T, py % T]
                cpx[px, py] = base_rgba if lx < 24 else _darken_px(base_rgba, 1)

    # Compact pointed Gothic spire lucarne (gablet) centered at `lx = 18..29, py = 15..26`
    cheek_r = "cream" if is_tudor_top else ("kawara" if wall_key == "slate-tower" else "stone")
    for dy in range(12):
        py = 15 + dy
        ghw = min(6, 1 + dy // 2)
        gxl, gxr = 24 - ghw, 23 + ghw
        for lx in range(gxl, gxr + 1):
            px = ox + lx
            if lx in (gxl, gxr) or dy == 11:
                cpx[px, py] = R("darkwood", 0) if is_tudor_top else R("kuro", 0)
            elif lx in (gxl + 1, gxr - 1):
                cpx[px, py] = R("wood", 4 if lx < 24 else 2) if is_tudor_top else R("stone", 6 if lx < 24 else 3)
            elif 5 <= dy <= 10 and 22 <= lx <= 25:
                if dy == 10:
                    cpx[px, py] = R("wood", 4) if is_tudor_top else R("stone", 5)
                elif lx == 23 or dy == 7:
                    cpx[px, py] = R("kuro", 1)
                else:
                    cpx[px, py] = R("yellow", 4) if (dy <= 6 and lx == 22) else R("orange", 2)
            else:
                cpx[px, py] = R(cheek_r, 5 if lx < 24 else 3)

    # 3) Cast 3px ambient-occlusion drop shadow onto the adjacent recessed main roof & hall wall!
    for py in range(18, 32):
        hw = 24 if py >= 29 else min(24, 3 + (py - 5) * 21 // 24)
        cx_in = (ox + 23 + hw + 1) if is_left else (ox + 24 - hw - 1)
        for s in (0, 1):
            sx = cx_in + (s if is_left else -s)
            if 0 <= sx < canvas.width and cpx[sx, py][3] > 0:
                cpx[sx, py] = _darken_px(cpx[sx, py], 2 if s == 0 else 1)
    inner_wall_x = (ox + 3 * T) if is_left else (ox - 1)
    step_dir = 1 if is_left else -1
    for py in range(32, bot_py - 1):
        for s in (0, 1, 2):
            sx = inner_wall_x + step_dir * s
            if 0 <= sx < canvas.width and cpx[sx, py][3] > 0:
                cpx[sx, py] = _darken_px(cpx[sx, py], 2 if s == 0 else 1)

    # 4) Authentic leaded Gothic / Tudor windows centered on the 3-wide pavilion (`dx = tx0 + 1`)!
    if is_tudor_top:
        _paste_stamp_px(canvas, _snow_dusted_window(bank.tudor_small_win, is_snow), ox + T, 2 * T)
        _paste_stamp_px(canvas, _snow_dusted_window(bank.tudor_small_win, is_snow), ox + T, 3 * T)
        _paste_stamp_px(canvas, _snow_dusted_window(bank.stamps["win-gothic-lancet"], is_snow), ox + T, (H - 2) * T)
    else:
        belfry_win_py = 37 if H <= 6 else 41
        _paste_stamp_px(canvas, _snow_dusted_window(bank.stamps["win-arched-stone"], is_snow), ox + T, belfry_win_py)
        _paste_stamp_px(canvas, _snow_dusted_window(bank.stamps["win-gothic-lancet"], is_snow), ox + T, (H - 2) * T)


def _tinted_dormer(bank: V5ModularBank, roof_key: str, wall_key: str) -> Image.Image:
    """Recolor `wz-v5-roof-dormer` mini-roof, ridge, cheeks, AND flashing to match `roof_key` & `wall_key` (`R2-05` fix!)."""
    im = bank.stamps["roof-dormer"].copy()
    px = im.load()
    assert px is not None
    rramp = ROOF_RAMP_MAP.get(roof_key, "kawara")
    is_snow = roof_key.startswith("snow-")
    cheek_ramp = (
        "kawara" if wall_key == "slate-tower"
        else "brick" if wall_key == "dark-brick"
        else "stone" if wall_key == "gothic-ashlar"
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
            if rname in ("kawara", "ibushi") and y < 16:
                if is_snow and y <= 10:
                    px[x, y] = R("white", 6) if x < 8 else R("coolwhite", 4)
                else:
                    px[x, y] = R(rramp, min(len(RAMPS[rramp]) - 1, idx))
            elif cheek_ramp != "cream" and rname == "cream" and y < 15:
                px[x, y] = R(cheek_ramp, 4 if x < 8 else 3)
            elif y >= 27:
                # Harmonize bottom flashing apron with the roof ramp (or white snow drift on snow roofs!)
                if is_snow:
                    px[x, y] = R("white", 5) if x < 8 else R("coolwhite", 3)
                else:
                    px[x, y] = R(rramp, 3 if x < 8 else 2)
    return im


def _snow_capped_chimney(im_src: Image.Image, is_snow: bool) -> Image.Image:
    """Sculpted non-blocky snow collar ONLY on the masonry crown ledge y=8..9 (preserving clay pots!) & base (`R2-03` fix)."""
    im = im_src.copy()
    px = im.load()
    assert px is not None
    # Trim bottom 3px (y=28..30) slightly so chimneys seated high on row 0 never clip gables below!
    for y in range(28, 32):
        for x in range(16):
            px[x, y] = (0, 0, 0, 0)
    if not is_snow:
        return im
    for x in range(3, 13):
        for y in (8, 9):
            if px[x, y][3] > 0 and (y == 9 or x in (3, 4, 11, 12)):
                px[x, y] = R("white", 6) if x < 9 else R("coolwhite", 4)
    for x in range(3, 13):
        by = 26 if x in (3, 12) else 27
        if px[x, by][3] > 0:
            px[x, by - 1] = R("white", 6) if x < 9 else R("coolwhite", 4)
            px[x, by] = R("coolwhite", 4 if x < 9 else 3)
    return im


def _snow_dusted_window(im_src: Image.Image, is_snow: bool) -> Image.Image:
    if not is_snow:
        return im_src
    im = im_src.copy()
    px = im.load()
    assert px is not None
    # Find bottom-most opaque sill row per column and add a delicate 1px snow cap on the sill!
    for x in range(2, im.width - 2):
        bot_y = -1
        for y in range(im.height - 1, -1, -1):
            if px[x, y][3] > 0:
                bot_y = y
                break
        if bot_y >= 12:
            px[x, bot_y - 1] = R("white", 6 if x < im.width // 2 else 5)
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


def assemble_house_recipe(recipe: HouseRecipe, bank: V5ModularBank) -> AssembledHouse:
    W, H = recipe.w, recipe.h
    canvas = Image.new("RGBA", (W * T, H * T), (0, 0, 0, 0))
    rh = recipe.roof_h
    wh = H - rh
    is_snow = recipe.roof.startswith("snow-")

    if recipe.shape in ("rect", "gable", "conservatory"):
        _paint_wall_box(
            canvas, bank, recipe.wall, 0, rh, W, wh,
            jetty_rel_y=recipe.jetty_y, top_wall_key=recipe.wall_top, post_cols=recipe.post_cols,
        )
        if recipe.stud_seams or recipe.h_beam_rows:
            _paint_tudor_studs_and_beams(canvas, recipe.stud_seams, recipe.h_beam_rows, rh, H, W)
        _paint_pitched_roof_box(canvas, bank, recipe.roof, 0, 0, W, rh)
        if recipe.shape == "gable":
            # Center gable on the NON-TOWER body (`R2-01` fix!)
            body_x0 = 3 if recipe.left_turret else 0
            body_w = W - body_x0 - (3 if recipe.right_turret else 0)
            _paint_wall_matched_gable(canvas, bank, recipe.wall_top or recipe.wall, recipe.roof, body_x0, body_w, rh)

    elif recipe.shape == "parapet_keep":
        _paint_wall_box(canvas, bank, recipe.wall, 0, rh, W, wh, post_cols=recipe.post_cols)
        _paint_parapet_flat_roof(canvas, bank, recipe.wall, W, rh)

    elif recipe.shape == "twin_gable":
        w1 = W // 2
        w2 = W - w1
        right_wall = recipe.right_unit_wall or recipe.wall
        _paint_wall_box(canvas, bank, recipe.wall, 0, rh, w1, wh, jetty_rel_y=recipe.jetty_y, right_outer_corner=False)
        _paint_wall_box(canvas, bank, right_wall, w1, rh, w2, wh, jetty_rel_y=recipe.jetty_y, left_outer_corner=False)
        _paint_pitched_roof_box(canvas, bank, recipe.roof, 0, 0, w1, rh)
        _paint_pitched_roof_box(canvas, bank, recipe.secondary_roof or recipe.roof, w1, 0, w2, rh)
        _paint_party_wall_pier_and_firewall(canvas, recipe.wall, w1, rh, H, is_snow)
        _paint_wall_matched_gable(canvas, bank, recipe.wall, recipe.roof, 0, w1, rh)
        _paint_wall_matched_gable(canvas, bank, right_wall, recipe.secondary_roof or recipe.roof, w1, w2, rh)

    elif recipe.shape == "triple_gable":
        w1 = W // 3
        w2 = (W - w1) // 2
        w3 = W - w1 - w2
        _paint_wall_box(canvas, bank, recipe.wall, 0, rh, w1, wh, jetty_rel_y=recipe.jetty_y, right_outer_corner=False)
        _paint_wall_box(
            canvas, bank, recipe.right_unit_wall or recipe.wall, w1, rh, w2, wh,
            jetty_rel_y=recipe.jetty_y, left_outer_corner=False, right_outer_corner=False,
        )
        _paint_wall_box(canvas, bank, recipe.wall, w1 + w2, rh, w3, wh, jetty_rel_y=recipe.jetty_y, left_outer_corner=False)
        _paint_pitched_roof_box(canvas, bank, recipe.roof, 0, 0, w1, rh)
        _paint_pitched_roof_box(canvas, bank, recipe.secondary_roof or recipe.roof, w1, 0, w2, rh)
        _paint_pitched_roof_box(canvas, bank, recipe.tertiary_roof or recipe.roof, w1 + w2, 0, w3, rh)
        _paint_party_wall_pier_and_firewall(canvas, recipe.wall, w1, rh, H, is_snow)
        _paint_party_wall_pier_and_firewall(canvas, recipe.wall, w1 + w2, rh, H, is_snow)
        _paint_wall_matched_gable(canvas, bank, recipe.wall, recipe.roof, 0, w1, rh)
        _paint_wall_matched_gable(canvas, bank, recipe.right_unit_wall or recipe.wall, recipe.secondary_roof or recipe.roof, w1, w2, rh)
        _paint_wall_matched_gable(canvas, bank, recipe.wall, recipe.tertiary_roof or recipe.roof, w1 + w2, w3, rh)

    elif recipe.shape in ("L_left", "L_right", "T_center", "U_court"):
        main_wall_h = 3
        _paint_wall_box(canvas, bank, recipe.wall, 0, rh, W, main_wall_h, jetty_rel_y=recipe.jetty_y, post_cols=recipe.post_cols)
        if recipe.stud_seams or recipe.h_beam_rows:
            _paint_tudor_studs_and_beams(canvas, recipe.stud_seams, recipe.h_beam_rows, rh, rh + main_wall_h, W)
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
        _paint_wall_box(canvas, bank, "glass-conservatory", 0, rh, W, main_wall_h)
        _paint_pitched_roof_box(canvas, bank, "glass-arch", 0, 0, W, rh)
        ww = recipe.wing_w
        wx = (W - ww) // 2
        _paint_conservatory_t_wing(canvas, bank, wx, ww, W, rh, H)
    else:
        raise ValueError(f"Unknown shape {recipe.shape}")

    if recipe.left_turret:
        _paint_gothic_corner_pavilion(canvas, bank, recipe, 0)
    if recipe.right_turret:
        _paint_gothic_corner_pavilion(canvas, bank, recipe, W - 3)

    # Stamp swappable facade & roof addons with exact pixel offsets & snow/material adaptation!
    for ad in recipe.addons:
        px = ad.dx * T + ad.px_offset_x
        py = ad.dy * T
        if ad.stamp == "win-tudor-small":
            sim = _snow_dusted_window(bank.tudor_small_win, is_snow)
        elif ad.stamp == "sign-right":
            sim = bank.sign_right_mount
        elif ad.stamp == "roof-dormer":
            sim = _tinted_dormer(bank, recipe.roof, recipe.wall_top or recipe.wall)
            py -= 6  # `R2-05` fix: sits cleanly at py=10..39 on rh=3, well above py=42..47 south eave/snow!
        elif ad.stamp.startswith("roof-chimney-"):
            sim = _snow_capped_chimney(bank.stamps[ad.stamp], is_snow)
        elif ad.stamp.startswith("win-"):
            sim = _snow_dusted_window(bank.stamps[ad.stamp], is_snow)
        else:
            sim = bank.stamps[ad.stamp]
        _paste_stamp_px(canvas, sim, px, py)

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
# 42 Round-3 VQA-Perfected Modular House, Shop, Rowhouse, Multi-Wing, Castle & Glasshouse Templates
# ─────────────────────────────────────────────────────────────────────────────
HOUSE_RECIPES_42: list[HouseRecipe] = [
    # Group A (01..10): Narrow & Mid-Sized Wizard-Alley Gable & Jetty Shops
    HouseRecipe(
        id="wz-v5-house-01", ko="진홍 박공 반목조 협소 마도서방",
        desc="크림 반목조 가로 인방보와 모서리 기둥 안쪽으로 목조 출입문과 격자창이 단정히 놓인 4칸 골목 서방.",
        tags=["모듈집", "상점", "마도서점", "박공", "소형"],
        shape="gable", w=4, h=5, wall="tudor-cream", roof="crimson", roof_h=2,
        stud_seams=(2,), h_beam_rows=(3,),
        door_stamp="door-shop-wood", door_dx=1,
        addons=[A("win-tudor-lattice", 2, 3), A("win-tudor-small", 1, 2), A("win-tudor-small", 2, 2)],
    ),
    HouseRecipe(
        id="wz-v5-house-02", ko="자수정 박공 적벽돌 2층 연금술 약방",
        desc="적벽돌 박공과 석재 코인 모서리 안쪽에 발광 물약 쇼윈도와 상층 격자창을 갖춘 5칸 2층 약방.",
        tags=["모듈집", "상점", "약방", "연금술", "박공"],
        shape="gable", w=5, h=7, wall="dark-brick", roof="amethyst", roof_h=3,
        door_stamp="door-shop-wood", door_dx=1,
        addons=[
            A("bay-potions", 2, 5),
            A("win-tudor-lattice", 1, 3), A("win-tudor-lattice", 3, 3),
            A("roof-chimney-brick", 1, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-03", ko="세이지 민트 박공 마법 과자·찻집",
        desc="민트 기와와 반목조 박공 아래 파스텔 사탕 쇼윈도와 참나무 상층 소형창이 어우러진 5칸 과자점.",
        tags=["모듈집", "상점", "과자점", "찻집", "박공"],
        shape="gable", w=5, h=6, wall="tudor-cream", roof="mint", roof_h=3, stud_seams=(2,),
        door_stamp="door-shop-wood", door_dx=1,
        addons=[
            A("bay-sweets", 2, 4),
            A("win-tudor-small", 1, 3), A("win-tudor-small", 3, 3),
            A("roof-chimney-stone", 3, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-04", ko="슬레이트 박공 돌출보 3층 마도구·혼천의 공방",
        desc="1층 적벽돌 상점 위에 코벨 돌출보로 확장된 2·3층 크림 반목조 박공이 솟은 5칸 3층 마도구점.",
        tags=["모듈집", "상점", "마도구점", "3층", "박공"],
        shape="gable", w=5, h=8, wall="dark-brick", wall_top="tudor-cream", roof="slate", roof_h=3, jetty_y=2,
        door_stamp="door-shop-wood", door_dx=1,
        addons=[
            A("bay-artifacts", 2, 6),
            A("win-tudor-lattice", 1, 3), A("win-tudor-lattice", 3, 3),
            A("roof-chimney-brick", 3, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-05", ko="청록 동판 석회암 약초·다실 오두막",
        desc="청록 동판 지붕과 도머 다락창, 석회암 모서리 코인 안쪽 물약 쇼윈도를 갖춘 5칸 약초 오두막.",
        tags=["모듈집", "상점", "약초점", "오두막", "청록지붕"],
        shape="rect", w=5, h=5, wall="gothic-ashlar", roof="verdigris", roof_h=3,
        door_stamp="door-shop-wood", door_dx=1,
        addons=[A("bay-potions", 2, 3), A("roof-chimney-stone", 1, 0), A("roof-dormer", 3, 1)],
    ),
    HouseRecipe(
        id="wz-v5-house-06", ko="튜더 돌출보 2층 부엉이 우편·서적점",
        desc="대칭 진홍 도머창과 참나무 돌출보, 문틀에 밀착된 걸이 간판이 정겨운 6칸 2층 우편·서적점.",
        tags=["모듈집", "상점", "우편국", "마도서점", "튜더"],
        shape="rect", w=6, h=7, wall="tudor-cream", roof="crimson", roof_h=3, jetty_y=1, stud_seams=(3,),
        door_stamp="door-shop-wood", door_dx=1,
        addons=[
            A("bay-tomes", 3, 5), A("sign-hanging-iron", 2, 5, px_offset_x=-1),
            A("win-tudor-small", 1, 3), A("win-tudor-small", 4, 3),
            A("roof-dormer", 1, 1), A("roof-dormer", 4, 1), A("roof-chimney-brick", 2, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-07", ko="고딕 장미창 석회암 박공 점술 예배당",
        desc="석회암 박공 아래 정중앙 스테인드글라스 장미창과 좌우 첨두창이 대칭을 이루는 5칸 점술 예배당.",
        tags=["모듈집", "연구관", "고딕", "장미창"],
        shape="gable", w=5, h=7, wall="gothic-ashlar", roof="amethyst", roof_h=3,
        door_stamp="door-castle-single", door_dx=2,
        addons=[
            A("win-gothic-rose", 1, 3, px_offset_x=8),
            A("win-gothic-lancet", 1, 5), A("win-gothic-lancet", 3, 5),
            A("roof-chimney-stone", 1, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-08", ko="적벽돌 박공 2층 마법사 재봉소·상가주택",
        desc="적벽돌 박공과 대칭 쌍굴뚝, 상·하층 격자창과 마도구 쇼윈도가 질서 있게 놓인 5칸 2층 상가.",
        tags=["모듈집", "주택", "상가", "2층", "벽돌"],
        shape="gable", w=5, h=7, wall="dark-brick", roof="crimson", roof_h=3,
        door_stamp="door-shop-wood", door_dx=1,
        addons=[
            A("bay-artifacts", 2, 5),
            A("win-tudor-lattice", 1, 3), A("win-tudor-lattice", 3, 3),
            A("roof-chimney-brick", 1, 0), A("roof-chimney-brick", 3, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-09", ko="점판암 평지붕 총안 흉벽 성문 초소",
        desc="점판암으로 통일된 3/4 석조 옥상 테라스와 총안 흉벽, 아치문과 첨두창을 갖춘 5칸 성문 초소.",
        tags=["모듈집", "성채", "초소", "흉벽"],
        shape="parapet_keep", w=5, h=5, wall="slate-tower", roof="slate", roof_h=2,
        door_stamp="door-castle-single", door_dx=2,
        addons=[A("win-gothic-lancet", 1, 3), A("win-gothic-lancet", 3, 3)],
    ),
    HouseRecipe(
        id="wz-v5-house-10", ko="쌍쇼윈도 7칸 청록박공 종합 마도 백화점",
        desc="양쪽 석재 모서리 기둥 안쪽으로 마도서·마도구 쌍쇼윈도와 중앙 출입문이 대칭 배치된 7칸 백화점.",
        tags=["모듈집", "상점", "백화점", "쇼윈도"],
        shape="gable", w=7, h=7, wall="dark-brick", roof="verdigris", roof_h=3,
        door_stamp="door-shop-wood", door_dx=3,
        addons=[
            A("bay-tomes", 1, 5), A("bay-artifacts", 4, 5),
            A("win-tudor-lattice", 1, 3), A("win-tudor-lattice", 3, 3), A("win-tudor-lattice", 5, 3),
            A("roof-chimney-brick", 1, 0), A("roof-chimney-brick", 5, 0),
        ],
    ),

    # Group B (11..18): Winter Snow-Draped Village Houses, Inns & Multi-Wing Lodges
    HouseRecipe(
        id="wz-v5-house-11", ko="설원 눈 덮인 목재박공 마법 과자점",
        desc="처마를 가르며 반목조 외벽과 직결된 눈 덮인 박공과 사탕 쇼윈도가 반기는 5칸 겨울 과자점.",
        tags=["모듈집", "설원", "겨울", "과자점", "상점"],
        shape="gable", w=5, h=6, wall="tudor-cream", roof="snow-timber", roof_h=3, stud_seams=(2,),
        door_stamp="door-shop-wood", door_dx=1,
        addons=[
            A("bay-sweets", 2, 4),
            A("win-tudor-small", 1, 3), A("win-tudor-small", 3, 3),
            A("roof-chimney-stone", 3, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-12", ko="설원 눈 슬레이트 석회암 대칭 민가",
        desc="눈 쌓인 굴뚝·도머창과 눈 얹힌 창턱 격자창이 대칭 정렬된 7칸 고원 석조 민가.",
        tags=["모듈집", "설원", "겨울", "민가", "주택"],
        shape="rect", w=7, h=6, wall="gothic-ashlar", roof="snow-slate", roof_h=3, post_cols=(2, 4),
        door_stamp="door-castle-single", door_dx=3,
        addons=[
            A("win-tudor-lattice", 1, 4), A("win-tudor-lattice", 5, 4),
            A("win-arched-stone", 1, 3), A("win-arched-stone", 3, 3), A("win-arched-stone", 5, 3),
            A("roof-chimney-stone", 1, 0), A("roof-dormer", 5, 1),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-13", ko="설원 눈 박공 돌출보 8칸 대칭 여행자 여관",
        desc="중앙 쌍아치 정문 양옆으로 물약·과자 쇼윈도와 반목조 스터드·쌍굴뚝을 대칭 배치한 8칸 겨울 여관.",
        tags=["모듈집", "설원", "여관", "주점", "박공"],
        shape="gable", w=8, h=7, wall="tudor-cream", roof="snow-timber", roof_h=3, jetty_y=1, stud_seams=(3, 5),
        door_stamp="door-gothic-double", door_dx=3,
        addons=[
            A("bay-potions", 1, 5), A("bay-sweets", 5, 5),
            A("win-tudor-small", 1, 3), A("win-tudor-small", 3, 3), A("win-tudor-small", 4, 3), A("win-tudor-small", 6, 3),
            A("roof-chimney-stone", 1, 0), A("roof-chimney-stone", 6, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-14", ko="설원 눈 슬레이트 적벽돌 고서점",
        desc="적벽돌 박공과 눈 쌓인 굴뚝, 마도서 쇼윈도와 상층 소형창이 조화를 이루는 5칸 겨울 고서점.",
        tags=["모듈집", "설원", "마도서점", "벽돌", "상점"],
        shape="gable", w=5, h=6, wall="dark-brick", roof="snow-slate", roof_h=3,
        door_stamp="door-shop-wood", door_dx=3,
        addons=[
            A("bay-tomes", 1, 4),
            A("win-tudor-small", 1, 3), A("win-tudor-small", 3, 3),
            A("roof-chimney-brick", 3, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-15", ko="설원 3층 산장형 대칭 마법 길드 회관",
        desc="눈 덮인 박공과 반목조 기둥·돌출보 아래 쌍문과 격자창이 정연하게 놓인 6칸 겨울 길드 회관.",
        tags=["모듈집", "설원", "길드", "3층", "회관"],
        shape="gable", w=6, h=7, wall="tudor-cream", roof="snow-timber", roof_h=3, jetty_y=1, stud_seams=(2, 4),
        door_stamp="door-gothic-double", door_dx=2,
        addons=[
            A("win-tudor-lattice", 1, 5), A("win-tudor-lattice", 4, 5),
            A("win-tudor-small", 1, 3), A("win-tudor-small", 2, 3), A("win-tudor-small", 3, 3), A("win-tudor-small", 4, 3),
            A("roof-chimney-stone", 1, 0), A("roof-chimney-stone", 4, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-16", ko="설원 L자형 슬레이트 골이음 역참 여관",
        desc="서쪽 박공 날개채와 본채가 45도 수렴 눈 골이음과 벽면 그림자로 이어진 9×8 L자형 여관.",
        tags=["모듈집", "설원", "L자형", "여관", "다중날개"],
        shape="L_left", w=9, h=8, wall="gothic-ashlar", roof="snow-slate", roof_h=3, wing_w=3,
        door_stamp="door-gothic-double", door_dx=5, door_dy=5,
        addons=[
            A("win-gothic-lancet", 1, 6), A("win-gothic-lancet", 4, 4), A("win-gothic-lancet", 7, 4),
            A("win-arched-stone", 5, 3), A("win-arched-stone", 6, 3),
            A("roof-chimney-stone", 4, 0), A("roof-chimney-stone", 7, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-17", ko="설원 ㄴ자형 모퉁이 겨울 제과·다실",
        desc="동쪽 박공 날개채와 본채 과자 쇼윈도·밀착 간판·반목조 스터드가 조화로운 9×8 ㄴ자형 상점.",
        tags=["모듈집", "설원", "ㄴ자형", "과자점", "다중날개"],
        shape="L_right", w=9, h=8, wall="tudor-cream", roof="snow-timber", roof_h=3, wing_w=3, stud_seams=(3,),
        door_stamp="door-shop-wood", door_dx=4, door_dy=5,
        addons=[
            A("bay-sweets", 1, 4), A("sign-hanging-iron", 3, 4, px_offset_x=-1),
            A("win-tudor-small", 1, 3), A("win-tudor-small", 4, 3),
            A("win-tudor-lattice", 7, 6), A("roof-chimney-stone", 2, 0), A("roof-chimney-stone", 4, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-18", ko="설원 숲지기 점판암 돌굴뚝 산장",
        desc="점판암 석벽과 눈 덮인 슬레이트 지붕, 아치창과 눈 쌓인 돌굴뚝을 갖춘 5×5 고원 산장.",
        tags=["모듈집", "설원", "산장", "오두막"],
        shape="rect", w=5, h=5, wall="slate-tower", roof="snow-slate", roof_h=3,
        door_stamp="door-castle-single", door_dx=2,
        addons=[A("win-arched-stone", 1, 3), A("win-arched-stone", 3, 3), A("roof-chimney-stone", 1, 0)],
    ),

    # Group C (19..24): Rowhouse Terraces & Wide Multi-Storefront Streets
    HouseRecipe(
        id="wz-v5-house-19", ko="쌍박공 진홍·자수정 마법 연립 상가",
        desc="반목조 서점과 적벽돌 약방이 석조 방화벽과 공유 맞벽 기둥으로 연결된 10칸 쌍박공 테라스 상가.",
        tags=["모듈집", "연립상가", "테라스", "쌍박공", "상점가"],
        shape="twin_gable", w=10, h=6, wall="tudor-cream", right_unit_wall="dark-brick", roof="crimson", secondary_roof="amethyst", roof_h=3,
        door_stamp="door-shop-wood", door_dx=1,
        addons=[
            A("bay-tomes", 2, 4), A("win-tudor-small", 1, 3), A("win-tudor-small", 3, 3),
            A("door-shop-wood", 6, 4), A("bay-potions", 7, 4), A("win-tudor-small", 6, 3), A("win-tudor-small", 8, 3),
            A("roof-chimney-brick", 8, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-20", ko="삼연속 박공 12칸 하이스트리트 아케이드",
        desc="세 채의 4칸 반목조 박공 상점이 석조 방화벽으로 이어지며 각기 출입문과 창문을 갖춘 12칸 아케이드.",
        tags=["모듈집", "연립상가", "아케이드", "삼박공", "상점가"],
        shape="triple_gable", w=12, h=6, wall="tudor-cream", roof="mint", secondary_roof="crimson", tertiary_roof="amethyst", roof_h=3,
        door_stamp="door-shop-wood", door_dx=5,
        addons=[
            A("door-shop-wood", 1, 4), A("win-tudor-lattice", 2, 4), A("win-tudor-small", 1, 3), A("win-tudor-small", 2, 3),
            A("win-tudor-lattice", 6, 4), A("win-tudor-small", 5, 3), A("win-tudor-small", 6, 3),
            A("door-shop-wood", 9, 4), A("win-tudor-lattice", 10, 4), A("win-tudor-small", 9, 3), A("win-tudor-small", 10, 3),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-21", ko="적벽돌 슬레이트 3층 타운하우스 연립",
        desc="처마 위에 안착한 대칭 도머창과 쌍굴뚝, 두 개의 현관문과 격자창이 정돈된 9칸 적벽돌 타운하우스.",
        tags=["모듈집", "연립주택", "타운하우스", "벽돌", "3층"],
        shape="rect", w=9, h=7, wall="dark-brick", roof="slate", roof_h=3, post_cols=(4,),
        door_stamp="door-castle-single", door_dx=2,
        addons=[
            A("door-castle-single", 6, 5),
            A("win-tudor-lattice", 1, 5), A("win-tudor-lattice", 3, 5), A("win-tudor-lattice", 5, 5), A("win-tudor-lattice", 7, 5),
            A("win-tudor-small", 1, 3), A("win-tudor-small", 3, 3), A("win-tudor-small", 5, 3), A("win-tudor-small", 7, 3),
            A("roof-dormer", 2, 1), A("roof-dormer", 6, 1),
            A("roof-chimney-brick", 1, 0), A("roof-chimney-brick", 7, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-22", ko="청록 동판 장미창 대칭 상인 조합 회관",
        desc="중앙 쌍아치 정문 위로 원형 장미창이 솟고 좌우 첨두창과 쌍굴뚝이 완벽한 대칭을 이루는 8칸 회관.",
        tags=["모듈집", "회관", "조합", "청록지붕", "장미창"],
        shape="gable", w=8, h=7, wall="gothic-ashlar", roof="verdigris", roof_h=3, post_cols=(2, 5),
        door_stamp="door-gothic-double", door_dx=3,
        addons=[
            A("win-gothic-rose", 3, 3),
            A("win-gothic-lancet", 1, 5), A("win-gothic-lancet", 6, 5),
            A("win-arched-stone", 1, 3), A("win-arched-stone", 6, 3),
            A("roof-chimney-stone", 1, 0), A("roof-chimney-stone", 6, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-23", ko="설원 쌍박공 10칸 겨울 상점가 테라스",
        desc="석회암 서점과 반목조 마도구점이 방화벽으로 연결되고 상·하층 창문이 균형 잡힌 10칸 겨울 상가.",
        tags=["모듈집", "설원", "연립상가", "쌍박공", "겨울"],
        shape="twin_gable", w=10, h=6, wall="gothic-ashlar", right_unit_wall="tudor-cream", roof="snow-slate", secondary_roof="snow-timber", roof_h=3,
        door_stamp="door-shop-wood", door_dx=3,
        addons=[
            A("bay-tomes", 1, 4), A("win-arched-stone", 1, 3), A("win-arched-stone", 3, 3),
            A("bay-artifacts", 6, 4), A("door-shop-wood", 8, 4), A("win-tudor-small", 6, 3), A("win-tudor-small", 8, 3),
            A("roof-chimney-stone", 3, 0), A("roof-chimney-brick", 8, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-24", ko="반목조 청록 박공 약초·마도서 연합 상회",
        desc="반목조 박공과 돌출보 아래 물약·마도서 쌍쇼윈도와 중앙 목조 출입문이 대칭을 이루는 7칸 상회.",
        tags=["모듈집", "상회", "약방", "마도서점", "튜더"],
        shape="gable", w=7, h=7, wall="tudor-cream", roof="verdigris", roof_h=3, jetty_y=1, stud_seams=(3, 4),
        door_stamp="door-shop-wood", door_dx=3,
        addons=[
            A("bay-potions", 1, 5), A("bay-tomes", 4, 5),
            A("win-tudor-small", 1, 3), A("win-tudor-small", 3, 3), A("win-tudor-small", 5, 3),
            A("roof-chimney-stone", 1, 0), A("roof-chimney-stone", 5, 0),
        ],
    ),

    # Group D (25..34): Multi-Wing L, ㄴ, T, and ㄷ (U-Courtyard) Mansions, Inns & Academy Wings
    HouseRecipe(
        id="wz-v5-house-25", ko="L자형 진홍 골이음 튜더 영주 저택·주점",
        desc="서쪽 날개채 수렴 골이음과 진홍 도머창, 기둥에 밀착된 걸이 간판이 어우러진 9×8 L자형 저택.",
        tags=["모듈집", "L자형", "저택", "튜더", "다중날개"],
        shape="L_left", w=9, h=8, wall="tudor-cream", roof="crimson", roof_h=3, wing_w=3, stud_seams=(5, 7),
        door_stamp="door-gothic-double", door_dx=5, door_dy=5,
        addons=[
            A("win-tudor-lattice", 1, 6), A("win-tudor-lattice", 7, 4),
            A("sign-right", 4, 4, px_offset_x=1), A("win-tudor-small", 4, 3), A("win-tudor-small", 7, 3),
            A("roof-dormer", 5, 1), A("roof-chimney-brick", 7, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-26", ko="ㄴ자형 자수정 골이음 적벽돌 연금술사 저택",
        desc="동쪽 연구동 수렴 골이음과 본채 물약 쇼윈도·밀착 간판·도머창이 조화를 이루는 9×8 연금술 저택.",
        tags=["모듈집", "ㄴ자형", "저택", "연금술", "다중날개"],
        shape="L_right", w=9, h=8, wall="dark-brick", roof="amethyst", roof_h=3, wing_w=3,
        door_stamp="door-shop-wood", door_dx=4, door_dy=5,
        addons=[
            A("bay-potions", 1, 4), A("sign-hanging-iron", 3, 4, px_offset_x=-1),
            A("win-tudor-small", 1, 3), A("win-tudor-small", 4, 3),
            A("win-gothic-lancet", 7, 6), A("roof-dormer", 2, 1), A("roof-chimney-brick", 4, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-27", ko="T자형 10칸 대칭 중앙 돌출관 마법학 강의동",
        desc="10칸 석회암 본관 중앙에 4칸 수렴 골이음 박공 현관동이 돌출되어 쌍문이 정중앙인 강의동.",
        tags=["모듈집", "T자형", "마법학교", "강의동", "다중날개"],
        shape="T_center", w=10, h=8, wall="gothic-ashlar", roof="slate", roof_h=3, wing_w=4,
        door_stamp="door-gothic-double", door_dx=4, door_dy=7,
        addons=[
            A("win-gothic-lancet", 1, 4), A("win-gothic-lancet", 8, 4),
            A("win-arched-stone", 1, 3), A("win-arched-stone", 8, 3),
            A("roof-chimney-stone", 1, 0), A("roof-chimney-stone", 8, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-28", ko="T자형 10칸 청록 동판 고서 도서관 별관",
        desc="점판암 성벽과 청록 동판 4칸 수렴 골이음 현관동, 좌우 대칭 도머창·첨두창을 갖춘 도서관 별관.",
        tags=["모듈집", "T자형", "도서관", "청록지붕", "다중날개"],
        shape="T_center", w=10, h=8, wall="slate-tower", roof="verdigris", roof_h=3, wing_w=4,
        door_stamp="door-gothic-double", door_dx=4, door_dy=7,
        addons=[
            A("win-gothic-lancet", 1, 4), A("win-gothic-lancet", 8, 4),
            A("roof-dormer", 1, 1), A("roof-dormer", 8, 1),
            A("roof-chimney-stone", 2, 0), A("roof-chimney-stone", 7, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-29", ko="ㄷ자형 10칸 대칭 중정 고딕 아카데미 회랑관",
        desc="좌우 수렴 골이음 날개채 사이 4칸 중정 정중앙에 쌍아치 정문과 박공이 자리한 10×8 회랑관.",
        tags=["모듈집", "ㄷ자형", "안뜰", "마법학교", "다중날개"],
        shape="U_court", w=10, h=8, wall="gothic-ashlar", roof="slate", roof_h=3, wing_w=3,
        door_stamp="door-gothic-double", door_dx=4, door_dy=5,
        addons=[
            A("win-gothic-lancet", 1, 6), A("win-gothic-lancet", 8, 6),
            A("win-arched-stone", 3, 3), A("win-arched-stone", 6, 3),
            A("roof-chimney-stone", 3, 0), A("roof-chimney-stone", 6, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-30", ko="ㄷ자형 10칸 대칭 안뜰 진홍지붕 역참 여관",
        desc="반목조 좌우 날개채와 4칸 중정 정중앙 쌍문·밀착 간판·진홍 박공이 손님을 맞는 10×8 여관.",
        tags=["모듈집", "ㄷ자형", "안뜰", "여관", "다중날개"],
        shape="U_court", w=10, h=8, wall="tudor-cream", roof="crimson", roof_h=3, wing_w=3, stud_seams=(4, 6),
        door_stamp="door-gothic-double", door_dx=4, door_dy=5,
        addons=[
            A("win-tudor-lattice", 1, 6), A("win-tudor-lattice", 8, 6),
            A("win-tudor-small", 3, 3), A("win-tudor-small", 6, 3),
            A("sign-hanging-iron", 6, 4, px_offset_x=-1),
            A("roof-chimney-brick", 3, 0), A("roof-chimney-brick", 6, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-31", ko="ㄷ자형 12칸 대안뜰 마법 아카데미 본관동",
        desc="6칸 중정 정중앙 쌍문과 좌우 첨두창, 수렴 골이음 날개채가 웅장한 비례를 이루는 12×8 본관.",
        tags=["모듈집", "ㄷ자형", "본관", "마법학교", "대형"],
        shape="U_court", w=12, h=8, wall="gothic-ashlar", roof="slate", roof_h=3, wing_w=3,
        door_stamp="door-gothic-double", door_dx=5, door_dy=5,
        addons=[
            A("win-gothic-lancet", 3, 4), A("win-gothic-lancet", 8, 4),
            A("win-gothic-lancet", 1, 6), A("win-gothic-lancet", 10, 6),
            A("roof-chimney-stone", 4, 0), A("roof-chimney-stone", 7, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-32", ko="설원 ㄷ자형 10칸 대칭 겨울 성채 영주관",
        desc="눈 덮인 수렴 골이음 날개채와 대칭 중정 정문을 갖춘 10×8 겨울 고원 영주관.",
        tags=["모듈집", "설원", "ㄷ자형", "영주관", "다중날개"],
        shape="U_court", w=10, h=8, wall="gothic-ashlar", roof="snow-slate", roof_h=3, wing_w=3,
        door_stamp="door-gothic-double", door_dx=4, door_dy=5,
        addons=[
            A("win-gothic-lancet", 1, 6), A("win-gothic-lancet", 8, 6),
            A("win-arched-stone", 3, 3), A("win-arched-stone", 6, 3),
            A("roof-chimney-stone", 3, 0), A("roof-chimney-stone", 6, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-33", ko="L자형 점판암 성채 사감 관사",
        desc="청회색 점판암 수렴 골이음 날개채와 본채 점판암 도머창·아치문이 조화로운 8×8 사감 관사.",
        tags=["모듈집", "L자형", "성채", "관사", "다중날개"],
        shape="L_left", w=8, h=8, wall="slate-tower", roof="slate", roof_h=3, wing_w=3,
        door_stamp="door-castle-single", door_dx=5, door_dy=5,
        addons=[
            A("win-gothic-lancet", 1, 6), A("win-gothic-lancet", 4, 4), A("win-gothic-lancet", 6, 4),
            A("roof-dormer", 5, 1), A("roof-chimney-stone", 3, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-34", ko="ㄴ자형 청록동판 적벽돌 마도 장인 길드관",
        desc="적벽돌 외벽과 청록 동판 도머창·수렴 날개 골이음, 마도구 쇼윈도와 쌍문이 어우러진 9×8 길드관.",
        tags=["모듈집", "ㄴ자형", "길드", "청록지붕", "다중날개"],
        shape="L_right", w=9, h=8, wall="dark-brick", roof="verdigris", roof_h=3, wing_w=3,
        door_stamp="door-gothic-double", door_dx=3, door_dy=5,
        addons=[
            A("bay-artifacts", 1, 4), A("win-tudor-small", 1, 3), A("win-tudor-small", 4, 3),
            A("win-tudor-lattice", 7, 6), A("roof-dormer", 3, 1), A("roof-chimney-brick", 5, 0),
        ],
    ),

    # Group E (35..42): Stepped Gothic Spire-Pavilion Castle Halls, Battlement Keeps & Symmetric Conservatories
    HouseRecipe(
        id="wz-v5-house-35", ko="우측 사각 첨탑각 고딕 기숙사관",
        desc="석회암 본관과 동일한 조적·모서리 코인을 갖춘 오른편 4면 슬레이트 첨탑 파빌리온이 맞물리는 8×6 기숙사관.",
        tags=["모듈집", "첨탑각", "기숙사", "성채", "고딕"],
        shape="rect", w=8, h=6, wall="gothic-ashlar", roof="slate", roof_h=3, right_turret=True,
        door_stamp="door-gothic-double", door_dx=2,
        addons=[
            A("win-gothic-lancet", 1, 4), A("win-gothic-lancet", 4, 4),
            A("win-arched-stone", 2, 3), A("win-arched-stone", 3, 3),
            A("roof-chimney-stone", 1, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-36", ko="좌측 자수정 첨탑각 점판암 마법 탑관",
        desc="왼편 점판암 사각 첨탑 종루와 오른편 6칸 본관의 박공·장미창·첨두창이 수평·중심 정렬된 9×7 탑관.",
        tags=["모듈집", "첨탑각", "탑관", "성채", "자수정지붕"],
        shape="gable", w=9, h=7, wall="slate-tower", roof="amethyst", roof_h=3, left_turret=True,
        door_stamp="door-gothic-double", door_dx=5,
        addons=[
            A("win-gothic-rose", 5, 3),
            A("win-gothic-lancet", 4, 5), A("win-gothic-lancet", 7, 5),
            A("roof-chimney-stone", 7, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-37", ko="쌍첨탑 파빌리온 고딕 성채 정문관",
        desc="양끝 4면 슬레이트 첨탑 종루 파빌리온과 중앙 석회암 박공·장미창·쌍문이 대칭 결합된 10×7 정문관.",
        tags=["모듈집", "쌍첨탑", "성채", "정문관", "대형"],
        shape="gable", w=10, h=7, wall="gothic-ashlar", roof="slate", roof_h=3, left_turret=True, right_turret=True,
        door_stamp="door-gothic-double", door_dx=4,
        addons=[
            A("win-gothic-rose", 4, 3),
            A("win-gothic-lancet", 3, 5), A("win-gothic-lancet", 6, 5),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-38", ko="평옥상 총안 흉벽 점판암 성채 보루",
        desc="점판암 톤으로 통일된 3/4 평옥상 테라스와 총안 흉벽, 대칭 첨두창과 쌍문을 갖춘 6×6 성채 보루.",
        tags=["모듈집", "흉벽", "성채", "요새", "보루"],
        shape="parapet_keep", w=6, h=6, wall="slate-tower", roof="slate", roof_h=2,
        door_stamp="door-gothic-double", door_dx=2,
        addons=[
            A("win-gothic-lancet", 1, 4), A("win-gothic-lancet", 4, 4),
            A("win-arched-stone", 1, 2), A("win-arched-stone", 4, 2),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-39", ko="소형 6칸 대칭 연철 유리 아치 약초 온실",
        desc="지붕 리브와 외벽 창살이 8px 주기로 일치하고 연철 스팬드럴 쌍문이 대칭인 6×5 약초학 온실.",
        tags=["모듈집", "온실", "약초학", "유리온실", "소형"],
        shape="conservatory", w=6, h=5, wall="glass-conservatory", roof="glass-arch", roof_h=3,
        door_stamp="door-conservatory", door_dx=2,
    ),
    HouseRecipe(
        id="wz-v5-house-40", ko="장형 8칸 대칭 연철 유리 아치 식물원 온실",
        desc="연철 볼트 지붕과 빛나는 식물원 유리벽 정중앙에 아치 쌍문이 자리한 8×5 장형 온실 파빌리온.",
        tags=["모듈집", "온실", "식물원", "유리온실", "장형"],
        shape="conservatory", w=8, h=5, wall="glass-conservatory", roof="glass-arch", roof_h=3,
        door_stamp="door-conservatory", door_dx=3,
    ),
    HouseRecipe(
        id="wz-v5-house-41", ko="T자형 10칸 대칭 중앙 현관 황실 마법 식물원",
        desc="10칸 유리 아치 본동과 4칸 중앙 볼트 현관동이 45도 연철 골이음 리브로 맞물리는 10×7 식물원.",
        tags=["모듈집", "온실", "T자형", "식물원", "대형"],
        shape="conservatory_T", w=10, h=7, wall="glass-conservatory", roof="glass-arch", roof_h=3, wing_w=4,
        door_stamp="door-conservatory", door_dx=4, door_dy=6,
    ),
    HouseRecipe(
        id="wz-v5-house-42", ko="우측 반목조 첨탑각 돌출보 수석 마법사 관저",
        desc="왼편 6칸 석회암·반목조 본관과 오른편 동재질 반목조·진홍 첨탑 파빌리온의 돌출보가 일체화된 9×7 수석 관저.",
        tags=["모듈집", "첨탑각", "관저", "튜더", "고딕"],
        shape="gable", w=9, h=7, wall="gothic-ashlar", wall_top="tudor-cream", roof="crimson", roof_h=3, jetty_y=1,
        stud_seams=(2, 3, 4), right_turret=True,
        door_stamp="door-gothic-double", door_dx=2,
        addons=[
            A("win-gothic-lancet", 1, 5), A("win-gothic-lancet", 4, 5),
            A("win-tudor-small", 1, 3), A("win-tudor-small", 2, 3), A("win-tudor-small", 3, 3), A("win-tudor-small", 4, 3),
            A("roof-chimney-stone", 1, 0),
        ],
    ),
]


def render_42_showcase(out_path: Path) -> None:
    bank = V5ModularBank()
    assembled = [assemble_house_recipe(r, bank) for r in HOUSE_RECIPES_42]

    scale = 2
    pad = 12
    sheet_w = 1560
    x = pad
    y = pad
    row_h = 0
    placed: list[tuple[int, int, AssembledHouse]] = []
    for ah in assembled:
        iw, ih = ah.image.width * scale, ah.image.height * scale
        cw, ch = max(iw + 12, 132), ih + 28
        if x + cw + pad > sheet_w:
            x = pad
            y += row_h + pad
            row_h = 0
        placed.append((x, y, ah))
        x += cw + pad
        row_h = max(row_h, ch)

    sheet_h = y + row_h + pad
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 22, 34, 255))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/nanum/NanumSquareB.ttf", 11)
    except Exception:
        font = ImageFont.load_default()

    for x0, y0, ah in placed:
        iw, ih = ah.image.width * scale, ah.image.height * scale
        cw, ch = max(iw + 12, 132), ih + 28
        draw.rectangle([x0, y0, x0 + cw, y0 + ch], fill=(35, 33, 49, 255), outline=(74, 72, 96, 255))
        num = ah.recipe.id.split("-")[-1]
        label = f"#{num} {ah.recipe.w}x{ah.recipe.h} {ah.recipe.ko[:11]}"
        draw.text((x0 + 5, y0 + 5), label, fill=(238, 232, 214, 255), font=font)
        scaled = ah.image.resize((iw, ih), Image.NEAREST)
        sx = x0 + (cw - iw) // 2
        sy = y0 + 22
        sheet.alpha_composite(scaled, (sx, sy))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")
    print(f"Rendered {len(assembled)} houses -> {out_path} ({sheet.width}x{sheet.height})")


if __name__ == "__main__":
    render_42_showcase(Path("/tmp/wz_v5_42houses_preview.png"))
