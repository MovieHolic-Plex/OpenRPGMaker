#!/usr/bin/env python3
"""Deterministic Tile-Modular Building Assembler & 42 House/Shop/Castle/Conservatory Recipes for wizarding-ogv2-v5."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[3]
V5_PIECES = ROOT / "tiledata" / "wizarding-ogv2-v5" / "pieces"
V3_AT_DIR = ROOT / "tiledata" / "wizarding-ogv2-v3" / "autotile"
T = 16


def _load_crop_grid(stem: str) -> list[list[Image.Image]]:
    im = Image.open(V5_PIECES / f"{stem}.png").convert("RGBA")
    cols, rows = im.width // T, im.height // T
    return [
        [im.crop((cx * T, ry * T, (cx + 1) * T, (ry + 1) * T)) for cx in range(cols)]
        for ry in range(rows)
    ]


class V5ModularBank:
    def __init__(self) -> None:
        self.walls = {
            k: _load_crop_grid(f"wz-v5-wall-{k}")
            for k in ("gothic-ashlar", "tudor-cream", "dark-brick", "slate-tower", "glass-conservatory")
        }
        self.jetty = _load_crop_grid("wz-v5-band-jetty-beams")[0]  # [L, M, R]
        self.parapet = _load_crop_grid("wz-v5-parapet-crenel")[0]  # [L, M, R]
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
        self.forecourt_stone = Image.open(V3_AT_DIR / "flagstone-road" / "b00.png").convert("RGBA")
        self.forecourt_snow = Image.open(V3_AT_DIR / "snow-cobble" / "b00.png").convert("RGBA")


@dataclass(frozen=True)
class AddonPlacement:
    stamp: str
    dx: int
    dy: int


@dataclass(frozen=True)
class HouseRecipe:
    id: str
    ko: str
    desc: str
    tags: list[str]
    shape: str  # rect | flush_gable | dutch_gable | twin_gable | triple_gable | L_left | L_right | T_center | U_court | parapet_keep | conservatory | conservatory_T
    w: int
    h: int
    wall: str
    roof: str
    roof_h: int = 3
    jetty_y: int | None = None
    wall_top: str | None = None  # optional different upper-storey wall above jetty_y!
    secondary_roof: str | None = None  # for twin/triple rowhouse terraces
    tertiary_roof: str | None = None
    snow_court: bool = False
    door_stamp: str = "door-shop-wood"
    door_dx: int = 1
    door_dy: int | None = None  # bottom tile row of door (defaults to h - 1)
    addons: list[AddonPlacement] = field(default_factory=list)


def _paste(canvas: Image.Image, tile: Image.Image, gx: int, gy: int) -> None:
    if gx < 0 or gy < 0 or (gx + 1) * T > canvas.width or (gy + 1) * T > canvas.height:
        return
    reg = canvas.crop((gx * T, gy * T, (gx + 1) * T, (gy + 1) * T))
    reg.alpha_composite(tile)
    canvas.paste(reg, (gx * T, gy * T))


def _paste_stamp(canvas: Image.Image, stamp_im: Image.Image, gx: int, gy: int) -> None:
    px, py = gx * T, gy * T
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
) -> None:
    for ry in range(bh):
        cur_key = top_wall_key if (top_wall_key and jetty_rel_y is not None and ry < jetty_rel_y) else wall_key
        wgrid = bank.walls[cur_key]
        if jetty_rel_y is not None and ry == jetty_rel_y:
            for rx in range(bw):
                jc = 0 if rx == 0 else (2 if rx == bw - 1 else 1)
                _paste(canvas, bank.jetty[jc], x0 + rx, y0 + ry)
            continue
        if cur_key == "glass-conservatory":
            wrow = 0 if ry < bh - 1 else 1
        else:
            wrow = 0 if ry == 0 else (2 if ry == bh - 1 else 1)
        for rx in range(bw):
            if rx == 0:
                wcol = 0
            elif rx == bw - 1:
                wcol = 3
            else:
                # Place structural pilaster/post rhythm on wider facades
                wcol = 2 if (bw >= 6 and rx % 3 == 2 and rx < bw - 1) else 1
            _paste(canvas, wgrid[wrow][wcol], x0 + rx, y0 + ry)


def _paint_pitched_roof_box(
    canvas: Image.Image,
    bank: V5ModularBank,
    roof_key: str,
    x0: int,
    y0: int,
    rw: int,
    rh: int,
    *,
    gable_mode: str = "none",  # none | flush | dutch
) -> None:
    rgrid = bank.roofs[roof_key]
    for ry in range(rh):
        if ry == 0:
            rrow = 0
        elif ry == rh - 1:
            rrow = 2
        else:
            rrow = 1
        for rx in range(rw):
            rcol = 0 if rx == 0 else (2 if rx == rw - 1 else 1)
            _paste(canvas, rgrid[rrow][rcol], x0 + rx, y0 + ry)

    if gable_mode in ("flush", "dutch") and roof_key != "glass-arch" and rw >= 3:
        # Pixel-center the 48x32 gable pediment so BOTH odd (3,5,7,9) and even (4,6,8) widths are 100% symmetric!
        px0 = x0 * T + (rw * T - 3 * T) // 2
        py0 = (y0 + (rh - 2)) * T if gable_mode == "flush" else y0 * T
        gable_im = Image.new("RGBA", (3 * T, 2 * T), (0, 0, 0, 0))
        for dy in range(2):
            for dx in range(3):
                gable_im.paste(rgrid[dy][3 + dx], (dx * T, dy * T))
        # On 4-wide roofs where px0 = x0*T + 8, preserve y=0..1 sky transparency while keeping outer 8px verges intact
        reg = canvas.crop((px0, py0, px0 + 3 * T, py0 + 2 * T))
        # Replace inner region cleanly from y=2 downward, alpha-compositing y=0..3 finial peak
        top_strip = reg.crop((0, 0, 3 * T, 4))
        top_strip.alpha_composite(gable_im.crop((0, 0, 3 * T, 4)))
        reg.paste(top_strip, (0, 0))
        reg.paste(gable_im.crop((0, 4, 3 * T, 2 * T)), (0, 4))
        canvas.paste(reg, (px0, py0))


def _paint_wing_apex_cap(
    canvas: Image.Image,
    rgrid: list[list[Image.Image]],
    wx0: int,
    apex_y: int,
    *,
    has_left_valley: bool,
    has_right_valley: bool,
) -> None:
    """Miter the N-S central wing ridge & diagonal valleys cleanly to a Λ point on row `apex_y`."""
    ns_ridge_px = rgrid[2][4].load()
    l_val_px = rgrid[2][3].load()
    r_val_px = rgrid[2][5].load()
    cpx = canvas.load()
    if ns_ridge_px is None or l_val_px is None or r_val_px is None or cpx is None:
        return
    ox = (wx0 + 1) * T
    oy = apex_y * T
    for py in range(8, T):
        half_span = py - 8  # 0 at py=8 (apex point), 7 at py=15 (meets valley corners at x=0 and x=15!)
        x_lo = 7 - half_span if has_left_valley else 0
        x_hi = 8 + half_span if has_right_valley else (T - 1)
        for px in range(x_lo, x_hi + 1):
            if has_left_valley and px == x_lo and px < 6:
                # Lead valley flashing seam pixel
                cpx[ox + px, oy + py] = l_val_px[T - 1, 0]
            elif has_right_valley and px == x_hi and px > 9:
                cpx[ox + px, oy + py] = r_val_px[0, 0]
            else:
                cpx[ox + px, oy + py] = ns_ridge_px[px, py]


def _paint_south_wing(
    canvas: Image.Image,
    bank: V5ModularBank,
    wall_key: str,
    roof_key: str,
    wx0: int,
    main_w: int,
    main_roof_h: int,
    total_h: int,
    *,
    wing_wall_h: int = 3,
    south_gable: bool = False,
) -> None:
    """Paint a 3-tile-wide south-projecting wing joined cleanly to a main east-west roof."""
    rgrid = bank.roofs[roof_key]
    join_y = main_roof_h - 1  # South eave row of the main roof
    wing_eave_y = total_h - wing_wall_h - 1

    # 1) Valley join row at join_y + Λ apex miter into join_y - 1
    has_l_val = wx0 > 0
    has_r_val = (wx0 + 3) < main_w
    left_tile = rgrid[1][0] if not has_l_val else rgrid[2][3]
    right_tile = rgrid[1][2] if not has_r_val else rgrid[2][5]
    _paste(canvas, left_tile, wx0, join_y)
    _paste(canvas, rgrid[2][4], wx0 + 1, join_y)  # N-S wing central ridge
    _paste(canvas, right_tile, wx0 + 2, join_y)
    if join_y >= 1:
        _paint_wing_apex_cap(
            canvas, rgrid, wx0, join_y - 1,
            has_left_valley=has_l_val, has_right_valley=has_r_val,
        )

    # 2) Intermediate N-S wing roof slope rows
    for ry in range(join_y + 1, wing_eave_y):
        _paste(canvas, rgrid[1][0], wx0, ry)
        _paste(canvas, rgrid[2][4], wx0 + 1, ry)
        _paste(canvas, rgrid[1][2], wx0 + 2, ry)

    # 3) Wing south eave (or south gable!)
    if south_gable and roof_key != "glass-arch" and wing_eave_y >= join_y + 1:
        for dy in range(2):
            for dx in range(3):
                _paste(canvas, rgrid[dy][3 + dx], wx0 + dx, wing_eave_y - 1 + dy)
    else:
        _paste(canvas, rgrid[2][0], wx0, wing_eave_y)
        _paste(canvas, rgrid[2][1], wx0 + 1, wing_eave_y)
        _paste(canvas, rgrid[2][2], wx0 + 2, wing_eave_y)

    # 4) Wing south wall
    _paint_wall_box(canvas, bank, wall_key, wx0, wing_eave_y + 1, 3, wing_wall_h)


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
    forecourt_cells: set[tuple[int, int]] = set()
    fc_tile = bank.forecourt_snow if recipe.snow_court else bank.forecourt_stone

    y_start = 0
    # Check if any chimney/turret protrudes above y=0 — recipes already reserve y=0..H-1 cleanly
    rh = recipe.roof_h
    wh = H - rh

    if recipe.shape in ("rect", "flush_gable", "dutch_gable", "conservatory"):
        gmode = "flush" if recipe.shape == "flush_gable" else ("dutch" if recipe.shape == "dutch_gable" else "none")
        _paint_wall_box(
            canvas, bank, recipe.wall, 0, rh, W, wh,
            jetty_rel_y=recipe.jetty_y, top_wall_key=recipe.wall_top,
        )
        _paint_pitched_roof_box(canvas, bank, recipe.roof, 0, y_start, W, rh, gable_mode=gmode)

    elif recipe.shape == "parapet_keep":
        _paint_wall_box(canvas, bank, recipe.wall, 0, rh, W, wh)
        _paint_pitched_roof_box(canvas, bank, recipe.roof, 0, 0, W, rh, gable_mode="none")
        # Crown roof eave with 3/4 crenellated stone parapet!
        for rx in range(W):
            pc = 0 if rx == 0 else (2 if rx == W - 1 else 1)
            _paste(canvas, bank.parapet[pc], rx, rh - 1)

    elif recipe.shape == "twin_gable":
        w_left = W // 2
        w_right = W - w_left
        _paint_wall_box(canvas, bank, recipe.wall, 0, rh, w_left, wh, jetty_rel_y=recipe.jetty_y)
        _paint_wall_box(
            canvas, bank, recipe.wall_top or recipe.wall, w_left, rh, w_right, wh,
            jetty_rel_y=recipe.jetty_y,
        )
        _paint_pitched_roof_box(canvas, bank, recipe.roof, 0, 0, w_left, rh, gable_mode="dutch")
        _paint_pitched_roof_box(
            canvas, bank, recipe.secondary_roof or recipe.roof, w_left, 0, w_right, rh, gable_mode="dutch",
        )

    elif recipe.shape == "triple_gable":
        w1 = W // 3
        w2 = (W - w1) // 2
        w3 = W - w1 - w2
        _paint_wall_box(canvas, bank, recipe.wall, 0, rh, W, wh, jetty_rel_y=recipe.jetty_y)
        _paint_pitched_roof_box(canvas, bank, recipe.roof, 0, 0, w1, rh, gable_mode="dutch")
        _paint_pitched_roof_box(canvas, bank, recipe.secondary_roof or recipe.roof, w1, 0, w2, rh, gable_mode="dutch")
        _paint_pitched_roof_box(canvas, bank, recipe.tertiary_roof or recipe.roof, w1 + w2, 0, w3, rh, gable_mode="dutch")

    elif recipe.shape in ("L_left", "L_right", "T_center", "U_court", "conservatory_T"):
        main_wall_h = 3 if recipe.shape != "conservatory_T" else 2
        main_total_h = rh + main_wall_h
        _paint_wall_box(canvas, bank, recipe.wall, 0, rh, W, main_wall_h, jetty_rel_y=recipe.jetty_y)
        _paint_pitched_roof_box(
            canvas, bank, recipe.roof, 0, 0, W, rh,
            gable_mode="dutch" if (W >= 9 and recipe.shape == "U_court") else "none",
        )

        if recipe.shape == "L_left":
            _paint_south_wing(canvas, bank, recipe.wall, recipe.roof, 0, W, rh, H, wing_wall_h=3)
            for fy in range(main_total_h, H):
                for fx in range(3, W):
                    _paste(canvas, fc_tile, fx, fy)
                    forecourt_cells.add((fx, fy))
        elif recipe.shape == "L_right":
            _paint_south_wing(canvas, bank, recipe.wall, recipe.roof, W - 3, W, rh, H, wing_wall_h=3)
            for fy in range(main_total_h, H):
                for fx in range(0, W - 3):
                    _paste(canvas, fc_tile, fx, fy)
                    forecourt_cells.add((fx, fy))
        elif recipe.shape == "T_center":
            wx = (W - 3) // 2
            _paint_south_wing(canvas, bank, recipe.wall, recipe.roof, wx, W, rh, H, wing_wall_h=3)
        elif recipe.shape == "conservatory_T":
            wx = (W - 3) // 2
            # Projecting 3-wide glass entrance pavilion
            rgrid = bank.roofs["glass-arch"]
            for dx in range(3):
                _paste(canvas, rgrid[1][dx], wx + dx, rh - 1)
                _paste(canvas, rgrid[2][dx], wx + dx, H - 3)
            _paint_wall_box(canvas, bank, "glass-conservatory", wx, H - 2, 3, 2)
        elif recipe.shape == "U_court":
            _paint_south_wing(canvas, bank, recipe.wall, recipe.roof, 0, W, rh, H, wing_wall_h=3)
            _paint_south_wing(canvas, bank, recipe.wall, recipe.roof, W - 3, W, rh, H, wing_wall_h=3)
            for fy in range(main_total_h, H):
                for fx in range(3, W - 3):
                    _paste(canvas, fc_tile, fx, fy)
                    forecourt_cells.add((fx, fy))
    else:
        raise ValueError(f"Unknown shape {recipe.shape}")

    # Stamp swappable facade addons (windows, bays, dormers, chimneys, turrets, hanging signs)
    for ad in recipe.addons:
        _paste_stamp(canvas, bank.stamps[ad.stamp], ad.dx, ad.dy)

    # Stamp main entrance door last so doorstep & arch are always clean and unobstructed
    door_im = bank.stamps[recipe.door_stamp]
    door_w = door_im.width // T
    door_h = door_im.height // T
    door_dy = recipe.door_dy if recipe.door_dy is not None else (H - 1)
    _paste_stamp(canvas, door_im, recipe.door_dx, door_dy - door_h + 1)

    return AssembledHouse(
        recipe=recipe,
        image=canvas,
        door_dx=recipe.door_dx,
        door_dy=door_dy,
        door_w=door_w,
        forecourt_cells=forecourt_cells,
        overhead_rows={0},
    )


A = AddonPlacement

# ─────────────────────────────────────────────────────────────────────────────
# 42 Distinct Modular House, Shop, Rowhouse, Multi-Wing Manor, Castle & Glasshouse Templates
# ─────────────────────────────────────────────────────────────────────────────
HOUSE_RECIPES_42: list[HouseRecipe] = [
    # Group A (01..10): Narrow Wizard-Alley Gable & Jetty Shops (4..5 wide, 1F..3F)
    HouseRecipe(
        id="wz-v5-house-01", ko="진홍 박공 반목조 마도서 상점",
        desc="크림 반목조 외벽과 진홍 삼각 박공 아래 고서적 돌출 쇼윈도와 걸이 간판을 단 아담한 마도서점.",
        tags=["모듈집", "상점", "마도서점", "박공", "소형"],
        shape="flush_gable", w=4, h=5, wall="tudor-cream", roof="crimson", roof_h=2,
        door_stamp="door-shop-wood", door_dx=0,
        addons=[A("bay-tomes", 2, 3), A("sign-hanging-iron", 1, 2)],
    ),
    HouseRecipe(
        id="wz-v5-house-02", ko="자수정 박공 적벽돌 2층 연금술 약방",
        desc="어두운 적벽돌과 코벨 돌출보 위로 격자창이 빛나고 1층에 발광 물약 쇼윈도가 놓인 2층 약방.",
        tags=["모듈집", "상점", "약방", "연금술", "박공"],
        shape="dutch_gable", w=4, h=7, wall="dark-brick", roof="amethyst", roof_h=3, jetty_y=1,
        door_stamp="door-shop-wood", door_dx=3,
        addons=[A("bay-potions", 0, 5), A("win-arched-stone", 1, 3), A("win-arched-stone", 2, 3), A("roof-chimney-brick", 0, 0)],
    ),
    HouseRecipe(
        id="wz-v5-house-03", ko="세이지 민트 박공 마법 과자·찻집",
        desc="세이지 민트 기와 박공과 크림 회벽 아래 사탕 유리병 쇼윈도와 꽃창턱 격자창이 어우러진 2층 과자점.",
        tags=["모듈집", "상점", "과자점", "찻집", "박공"],
        shape="dutch_gable", w=5, h=6, wall="tudor-cream", roof="mint", roof_h=3,
        door_stamp="door-shop-wood", door_dx=1,
        addons=[A("bay-sweets", 2, 4), A("win-arched-stone", 1, 3), A("win-arched-stone", 3, 3), A("roof-chimney-stone", 4, 0)],
    ),
    HouseRecipe(
        id="wz-v5-house-04", ko="슬레이트 박공 3층 마도구·지팡이 공방",
        desc="석재 기단 적벽돌 1층과 반목조 돌출 상층이 솟아오른 3층 협소 골목 마도구·혼천의 상점.",
        tags=["모듈집", "상점", "마도구점", "3층", "박공"],
        shape="dutch_gable", w=4, h=8, wall="dark-brick", wall_top="tudor-cream", roof="slate", roof_h=3, jetty_y=2,
        door_stamp="door-shop-wood", door_dx=0,
        addons=[
            A("bay-artifacts", 2, 6), A("win-tudor-lattice", 1, 3), A("win-tudor-lattice", 2, 3),
            A("sign-hanging-iron", 1, 5), A("roof-chimney-brick", 3, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-05", ko="청록 동판 석회암 약초·다실 오두막",
        desc="산화된 청록 동판 지붕과 석회암 외벽에 물약 쇼윈도와 쌍연통 돌굴뚝을 얹은 1층 약초 상점.",
        tags=["모듈집", "상점", "약초점", "오두막", "청록지붕"],
        shape="rect", w=5, h=5, wall="gothic-ashlar", roof="verdigris", roof_h=3,
        door_stamp="door-shop-wood", door_dx=1,
        addons=[A("bay-potions", 2, 3), A("roof-chimney-stone", 0, 0), A("roof-dormer", 3, 0)],
    ),
    HouseRecipe(
        id="wz-v5-house-06", ko="튜더 돌출보 2층 부엉이 우편·문구점",
        desc="참나무 코벨 돌출보와 크림 회벽에 양피지·서적 쇼윈도와 도머 다락창을 갖춘 2층 우편 상점.",
        tags=["모듈집", "상점", "우편국", "문구점", "튜더"],
        shape="rect", w=5, h=7, wall="tudor-cream", roof="crimson", roof_h=3, jetty_y=1,
        door_stamp="door-shop-wood", door_dx=1,
        addons=[
            A("bay-tomes", 2, 5), A("win-arched-stone", 1, 3), A("win-arched-stone", 3, 3),
            A("roof-dormer", 2, 0), A("sign-hanging-iron", 0, 5),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-07", ko="고딕 장미창 자수정 지붕 점술관",
        desc="석회암 성벽에 보석빛 원형 장미창과 아치 출입문을 배치한 신비로운 2층 점술·천문 연구관.",
        tags=["모듈집", "연구관", "고딕", "장미창"],
        shape="dutch_gable", w=4, h=7, wall="gothic-ashlar", roof="amethyst", roof_h=3,
        door_stamp="door-castle-single", door_dx=1,
        addons=[A("win-gothic-rose", 1, 3), A("win-gothic-lancet", 2, 5), A("roof-chimney-stone", 0, 0)],
    ),
    HouseRecipe(
        id="wz-v5-house-08", ko="적벽돌 3층 마법사 재봉소·연립 상가",
        desc="깊은 적갈색 벽돌과 진홍 박공 지붕 위로 굴뚝과 격자창이 촘촘히 배열된 3층 골목 상가 주택.",
        tags=["모듈집", "주택", "상가", "3층", "벽돌"],
        shape="dutch_gable", w=5, h=8, wall="dark-brick", roof="crimson", roof_h=3, jetty_y=2,
        door_stamp="door-shop-wood", door_dx=1,
        addons=[
            A("bay-artifacts", 2, 6), A("win-tudor-lattice", 1, 3), A("win-tudor-lattice", 3, 3),
            A("roof-chimney-brick", 0, 0), A("roof-chimney-brick", 4, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-09", ko="점판암 총안 흉벽 성문 초소",
        desc="청회색 점판암 외벽과 3/4 석조 총안 흉벽 난간을 두른 단단한 소형 성채 경비 초소.",
        tags=["모듈집", "성채", "초소", "흉벽"],
        shape="parapet_keep", w=4, h=5, wall="slate-tower", roof="slate", roof_h=2,
        door_stamp="door-castle-single", door_dx=1,
        addons=[A("win-gothic-lancet", 2, 3), A("win-arched-stone", 0, 2)],
    ),
    HouseRecipe(
        id="wz-v5-house-10", ko="쌍쇼윈도 5칸 청록지붕 종합 마도 백화점",
        desc="중앙 목조 출입문 양옆으로 마도서와 혼천의 돌출 쇼윈도를 대칭 배치한 2층 상점가 명소.",
        tags=["모듈집", "상점", "백화점", "쇼윈도"],
        shape="dutch_gable", w=5, h=7, wall="dark-brick", roof="verdigris", roof_h=3,
        door_stamp="door-shop-wood", door_dx=2,
        addons=[
            A("bay-tomes", 0, 5), A("bay-artifacts", 3, 5),
            A("win-arched-stone", 1, 3), A("win-arched-stone", 3, 3), A("roof-chimney-brick", 0, 0),
        ],
    ),

    # Group B (11..18): Winter Snow-Draped Village Houses, Inns & Multi-Wing Lodges
    HouseRecipe(
        id="wz-v5-house-11", ko="설원 눈 덮인 목재박공 마법 과자점",
        desc="두툼한 흰 눈이 쌓인 삼나무 기와 박공 아래 파스텔 사탕 쇼윈도가 반기는 겨울 마을 과자점.",
        tags=["모듈집", "설원", "겨울", "과자점", "상점"],
        shape="dutch_gable", w=5, h=6, wall="tudor-cream", roof="snow-timber", roof_h=3, snow_court=True,
        door_stamp="door-shop-wood", door_dx=1,
        addons=[A("bay-sweets", 2, 4), A("win-arched-stone", 1, 3), A("win-arched-stone", 3, 3), A("roof-chimney-stone", 0, 0)],
    ),
    HouseRecipe(
        id="wz-v5-house-12", ko="설원 눈 슬레이트 석회암 마을 민가",
        desc="눈 덮인 청석 슬레이트 지붕과 따뜻한 촛불 격자창이 정겨운 스코틀랜드 고원 석조 민가.",
        tags=["모듈집", "설원", "겨울", "민가", "주택"],
        shape="rect", w=6, h=6, wall="gothic-ashlar", roof="snow-slate", roof_h=3, snow_court=True,
        door_stamp="door-castle-single", door_dx=2,
        addons=[
            A("win-tudor-lattice", 0, 4), A("win-tudor-lattice", 4, 4),
            A("win-arched-stone", 1, 3), A("win-arched-stone", 3, 3),
            A("roof-chimney-stone", 1, 0), A("roof-dormer", 4, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-13", ko="설원 눈 박공 돌출보 2층 여행자 여관 주점",
        desc="소복이 눈 쌓인 박공과 참나무 돌출보, 쌍아치 정문과 걸이 간판을 갖춘 겨울 마을 대표 여관.",
        tags=["모듈집", "설원", "여관", "주점", "박공"],
        shape="dutch_gable", w=7, h=7, wall="tudor-cream", roof="snow-timber", roof_h=3, jetty_y=1, snow_court=True,
        door_stamp="door-gothic-double", door_dx=2,
        addons=[
            A("bay-potions", 0, 5), A("bay-sweets", 5, 5),
            A("win-arched-stone", 1, 3), A("win-arched-stone", 3, 3), A("win-arched-stone", 5, 3),
            A("sign-hanging-iron", 4, 5), A("roof-chimney-stone", 0, 0), A("roof-chimney-stone", 6, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-14", ko="설원 눈 슬레이트 적벽돌 협소 고서점",
        desc="눈 내린 슬레이트 박공과 적벽돌 외벽 아래 따뜻한 등불 마도서 쇼윈도가 빛나는 겨울 골목 서점.",
        tags=["모듈집", "설원", "마도서점", "벽돌", "상점"],
        shape="dutch_gable", w=4, h=6, wall="dark-brick", roof="snow-slate", roof_h=3, snow_court=True,
        door_stamp="door-shop-wood", door_dx=3,
        addons=[A("bay-tomes", 0, 4), A("win-arched-stone", 2, 3), A("roof-chimney-brick", 0, 0)],
    ),
    HouseRecipe(
        id="wz-v5-house-15", ko="설원 3층 산장형 마법 길드 회관",
        desc="눈 쌓인 목재 기와와 2층 코벨 돌출보, 도머 다락창을 올린 웅장한 3층 겨울 길드 회관.",
        tags=["모듈집", "설원", "길드", "3층", "회관"],
        shape="dutch_gable", w=6, h=8, wall="tudor-cream", roof="snow-timber", roof_h=3, jetty_y=2, snow_court=True,
        door_stamp="door-gothic-double", door_dx=2,
        addons=[
            A("win-tudor-lattice", 0, 6), A("win-tudor-lattice", 5, 6),
            A("win-tudor-lattice", 1, 3), A("win-tudor-lattice", 4, 3),
            A("roof-chimney-stone", 0, 0), A("roof-chimney-stone", 5, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-16", ko="설원 L자형 슬레이트 골이음 역참 여관",
        desc="왼쪽 돌출 날개채와 본채 지붕이 대각선 골이음으로 이어지고 눈길 앞마당을 품은 L자형 여관.",
        tags=["모듈집", "설원", "L자형", "여관", "다중날개"],
        shape="L_left", w=8, h=8, wall="gothic-ashlar", roof="snow-slate", roof_h=3, snow_court=True,
        door_stamp="door-gothic-double", door_dx=4, door_dy=5,
        addons=[
            A("win-tudor-lattice", 1, 6), A("win-tudor-lattice", 6, 4),
            A("win-arched-stone", 4, 3), A("win-arched-stone", 5, 3),
            A("roof-chimney-stone", 1, 0), A("roof-chimney-stone", 6, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-17", ko="설원 ㄴ자형 모퉁이 겨울 제과·다실",
        desc="오른쪽 남향 날개채와 본채 과자 쇼윈도가 눈길 테라스를 감싸는 ㄴ자형 겨울 상점 건물.",
        tags=["모듈집", "설원", "ㄴ자형", "과자점", "다중날개"],
        shape="L_right", w=8, h=8, wall="tudor-cream", roof="snow-timber", roof_h=3, snow_court=True,
        door_stamp="door-shop-wood", door_dx=3, door_dy=5,
        addons=[
            A("bay-sweets", 1, 4), A("win-tudor-lattice", 6, 6),
            A("sign-hanging-iron", 4, 4), A("roof-chimney-brick", 2, 0), A("roof-chimney-stone", 6, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-18", ko="설원 숲지기 점판암 돌굴뚝 산장",
        desc="두꺼운 점판암 석벽과 눈 덮인 슬레이트 지붕, 큼직한 돌굴뚝을 갖춘 아늑한 고원 산장.",
        tags=["모듈집", "설원", "산장", "오두막"],
        shape="rect", w=5, h=5, wall="slate-tower", roof="snow-slate", roof_h=3, snow_court=True,
        door_stamp="door-castle-single", door_dx=2,
        addons=[A("win-arched-stone", 1, 3), A("win-arched-stone", 3, 3), A("roof-chimney-stone", 0, 0)],
    ),

    # Group C (19..24): Rowhouse Terraces & Wide Multi-Storefront Streets (7..10 wide)
    HouseRecipe(
        id="wz-v5-house-19", ko="쌍박공 진홍·자수정 마법 연립 상가",
        desc="진홍 지붕 마도서점과 자수정 지붕 약방이 맞벽으로 나란히 붙은 8칸 폭 연립 테라스 상가.",
        tags=["모듈집", "연립상가", "테라스", "쌍박공", "상점가"],
        shape="twin_gable", w=8, h=6, wall="tudor-cream", wall_top="dark-brick", roof="crimson", secondary_roof="amethyst", roof_h=3,
        door_stamp="door-shop-wood", door_dx=3,
        addons=[
            A("bay-tomes", 1, 4), A("bay-potions", 5, 4), A("door-shop-wood", 7, 4),
            A("sign-hanging-iron", 0, 4), A("roof-chimney-brick", 4, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-20", ko="삼연속 박공 9칸 하이스트리트 아케이드",
        desc="민트·진홍·자수정 세 개의 박공 지붕과 돌출보 아래 세 가지 쇼윈도가 펼쳐지는 9칸 상점 아케이드.",
        tags=["모듈집", "연립상가", "아케이드", "삼박공", "상점가"],
        shape="triple_gable", w=9, h=7, wall="tudor-cream", roof="mint", secondary_roof="crimson", tertiary_roof="amethyst", roof_h=3, jetty_y=1,
        door_stamp="door-gothic-double", door_dx=4,
        addons=[
            A("bay-sweets", 1, 5), A("bay-artifacts", 6, 5),
            A("win-arched-stone", 1, 3), A("win-arched-stone", 4, 3), A("win-arched-stone", 7, 3),
            A("roof-chimney-stone", 0, 0), A("roof-chimney-brick", 8, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-21", ko="적벽돌 슬레이트 3층 마법사 타운하우스 연립",
        desc="대칭 도머 다락창과 벽돌 쌍굴뚝, 고딕 창문이 질서 있게 배열된 8칸 폭 도시형 마법사 연립주택.",
        tags=["모듈집", "연립주택", "타운하우스", "벽돌", "3층"],
        shape="rect", w=8, h=7, wall="dark-brick", roof="slate", roof_h=3, jetty_y=1,
        door_stamp="door-castle-single", door_dx=2,
        addons=[
            A("door-castle-single", 5, 5),
            A("win-tudor-lattice", 0, 5), A("win-tudor-lattice", 3, 5), A("win-tudor-lattice", 6, 5),
            A("win-arched-stone", 1, 3), A("win-arched-stone", 4, 3), A("win-arched-stone", 7, 3),
            A("roof-dormer", 2, 0), A("roof-dormer", 5, 0),
            A("roof-chimney-brick", 0, 0), A("roof-chimney-brick", 7, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-22", ko="청록 동판 장미창 상인 조합 회관",
        desc="석회암 외벽과 청록 동판 박공, 원형 장미창과 쌍아치 정문이 위엄을 드러내는 7칸 조합 회관.",
        tags=["모듈집", "회관", "조합", "청록지붕", "장미창"],
        shape="dutch_gable", w=7, h=7, wall="gothic-ashlar", roof="verdigris", roof_h=3,
        door_stamp="door-gothic-double", door_dx=3,
        addons=[
            A("win-gothic-rose", 1, 4), A("win-gothic-lancet", 5, 4), A("win-gothic-lancet", 6, 4),
            A("roof-chimney-stone", 0, 0), A("roof-chimney-stone", 6, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-23", ko="설원 쌍박공 10칸 겨울 상점가 테라스",
        desc="눈 덮인 슬레이트와 삼나무 기와 쌍박공 아래 서점과 마도구점이 이어진 10칸 대형 겨울 상가.",
        tags=["모듈집", "설원", "연립상가", "쌍박공", "겨울"],
        shape="twin_gable", w=10, h=6, wall="gothic-ashlar", wall_top="tudor-cream", roof="snow-slate", secondary_roof="snow-timber", roof_h=3, snow_court=True,
        door_stamp="door-shop-wood", door_dx=3,
        addons=[
            A("bay-tomes", 1, 4), A("bay-artifacts", 6, 4), A("door-shop-wood", 8, 4),
            A("win-arched-stone", 4, 3), A("roof-chimney-stone", 0, 0), A("roof-chimney-brick", 5, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-24", ko="반목조 청록 박공 약초·연금술 연합 상회",
        desc="크림 반목조 돌출보 아래 물약 쇼윈도와 마도서 쇼윈도를 함께 갖춘 7칸 규모 연합 상회.",
        tags=["모듈집", "상회", "약방", "마도서점", "튜더"],
        shape="dutch_gable", w=7, h=7, wall="tudor-cream", roof="verdigris", roof_h=3, jetty_y=1,
        door_stamp="door-shop-wood", door_dx=3,
        addons=[
            A("bay-potions", 1, 5), A("bay-tomes", 4, 5),
            A("win-arched-stone", 1, 3), A("win-arched-stone", 3, 3), A("win-arched-stone", 5, 3),
            A("roof-chimney-stone", 0, 0), A("sign-hanging-iron", 6, 5),
        ],
    ),

    # Group D (25..34): Multi-Wing L, ㄴ, T, and ㄷ (U-Courtyard) Mansions, Inns & Academy Wings
    HouseRecipe(
        id="wz-v5-house-25", ko="L자형 진홍 골이음 튜더 영주 저택·주점",
        desc="서쪽 날개채와 북쪽 본채가 납 후레싱 골이음으로 맞물리고 판석 앞마당을 거느린 L자형 튜더 저택.",
        tags=["모듈집", "L자형", "저택", "튜더", "다중날개"],
        shape="L_left", w=8, h=8, wall="tudor-cream", roof="crimson", roof_h=3,
        door_stamp="door-gothic-double", door_dx=4, door_dy=5,
        addons=[
            A("win-tudor-lattice", 1, 6), A("win-tudor-lattice", 6, 4), A("win-tudor-lattice", 7, 4),
            A("roof-dormer", 5, 0), A("roof-chimney-brick", 1, 0), A("sign-hanging-iron", 3, 4),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-26", ko="ㄴ자형 자수정 골이음 적벽돌 연금술사 저택",
        desc="동쪽 돌출 연구동과 북쪽 약방 본채가 자수정 지붕 골이음으로 결합된 ㄴ자형 연금술사 저택.",
        tags=["모듈집", "ㄴ자형", "저택", "연금술", "다중날개"],
        shape="L_right", w=8, h=8, wall="dark-brick", roof="amethyst", roof_h=3,
        door_stamp="door-shop-wood", door_dx=3, door_dy=5,
        addons=[
            A("bay-potions", 1, 4), A("win-gothic-lancet", 6, 6),
            A("roof-dormer", 2, 0), A("roof-chimney-brick", 6, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-27", ko="T자형 슬레이트 중앙 돌출관 마법학 강의동",
        desc="9칸 석회암 본관 중앙으로 3칸 현관 파빌리온이 돌출되어 좌우 지붕 골이음을 이루는 T자형 강의동.",
        tags=["모듈집", "T자형", "마법학교", "강의동", "다중날개"],
        shape="T_center", w=9, h=8, wall="gothic-ashlar", roof="slate", roof_h=3,
        door_stamp="door-gothic-double", door_dx=4, door_dy=7,
        addons=[
            A("win-gothic-lancet", 1, 4), A("win-gothic-lancet", 2, 4),
            A("win-gothic-lancet", 6, 4), A("win-gothic-lancet", 7, 4),
            A("win-arched-stone", 3, 5), A("roof-chimney-stone", 0, 0), A("roof-chimney-stone", 8, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-28", ko="T자형 청록 동판 고서 도서관 별관",
        desc="점판암 성벽과 청록 동판 지붕, 중앙 돌출 출입동과 장미창이 조화를 이루는 T자형 도서관 별관.",
        tags=["모듈집", "T자형", "도서관", "청록지붕", "다중날개"],
        shape="T_center", w=9, h=8, wall="slate-tower", roof="verdigris", roof_h=3,
        door_stamp="door-gothic-double", door_dx=4, door_dy=7,
        addons=[
            A("win-gothic-rose", 1, 4), A("win-gothic-rose", 6, 4),
            A("roof-dormer", 4, 0), A("roof-chimney-stone", 1, 0), A("roof-chimney-stone", 7, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-29", ko="ㄷ자형 판석 안뜰 고딕 아카데미 회랑관",
        desc="양쪽 돌출 날개채 사이로 걸어 들어갈 수 있는 판석 중정 안뜰과 쌍아치 정문을 품은 ㄷ자형 회랑관.",
        tags=["모듈집", "ㄷ자형", "안뜰", "마법학교", "다중날개"],
        shape="U_court", w=9, h=8, wall="gothic-ashlar", roof="slate", roof_h=3,
        door_stamp="door-gothic-double", door_dx=4, door_dy=5,
        addons=[
            A("win-gothic-lancet", 1, 6), A("win-gothic-lancet", 7, 6),
            A("win-arched-stone", 3, 3), A("win-arched-stone", 5, 3),
            A("roof-chimney-stone", 1, 0), A("roof-chimney-stone", 7, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-30", ko="ㄷ자형 안뜰 진홍지붕 대형 역참 여관",
        desc="좌우 날개채가 4×2 판석 마당을 감싸고 본관 쌍문과 걸이 간판이 손님을 맞이하는 ㄷ자형 대형 여관.",
        tags=["모듈집", "ㄷ자형", "안뜰", "여관", "다중날개"],
        shape="U_court", w=10, h=8, wall="tudor-cream", roof="crimson", roof_h=3,
        door_stamp="door-gothic-double", door_dx=4, door_dy=5,
        addons=[
            A("win-tudor-lattice", 1, 6), A("win-tudor-lattice", 8, 6),
            A("sign-hanging-iron", 6, 4), A("roof-chimney-brick", 1, 0), A("roof-chimney-brick", 8, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-31", ko="ㄷ자형 대안뜰 11칸 마법 아카데미 본관동",
        desc="중앙 박공과 첨두창, 좌우 슬레이트 날개채가 넓은 5×2 판석 중정을 감싸는 11×8 아카데미 핵심 본관.",
        tags=["모듈집", "ㄷ자형", "본관", "마법학교", "대형"],
        shape="U_court", w=11, h=8, wall="gothic-ashlar", roof="slate", roof_h=3,
        door_stamp="door-gothic-double", door_dx=5, door_dy=5,
        addons=[
            A("win-gothic-lancet", 3, 4), A("win-gothic-lancet", 7, 4),
            A("win-gothic-lancet", 1, 6), A("win-gothic-lancet", 9, 6),
            A("roof-chimney-stone", 1, 0), A("roof-chimney-stone", 9, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-32", ko="설원 ㄷ자형 눈길 안뜰 겨울 영주관",
        desc="눈 덮인 슬레이트 골이음 지붕과 눈길 조약돌 중정 마당을 갖춘 10×8 겨울 성채 영주관.",
        tags=["모듈집", "설원", "ㄷ자형", "영주관", "다중날개"],
        shape="U_court", w=10, h=8, wall="gothic-ashlar", roof="snow-slate", roof_h=3, snow_court=True,
        door_stamp="door-gothic-double", door_dx=4, door_dy=5,
        addons=[
            A("win-gothic-lancet", 1, 6), A("win-gothic-lancet", 8, 6),
            A("win-arched-stone", 3, 3), A("win-arched-stone", 6, 3),
            A("roof-chimney-stone", 1, 0), A("roof-chimney-stone", 8, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-33", ko="L자형 점판암 성채 사감 관사",
        desc="청회색 점판암 석벽과 슬레이트 골이음 지붕, 도머 다락창을 갖춘 L자형 성채 사감 관사.",
        tags=["모듈집", "L자형", "성채", "관사", "다중날개"],
        shape="L_left", w=8, h=8, wall="slate-tower", roof="slate", roof_h=3,
        door_stamp="door-castle-single", door_dx=5, door_dy=5,
        addons=[
            A("win-gothic-lancet", 1, 6), A("win-gothic-lancet", 3, 4), A("win-gothic-lancet", 6, 4),
            A("roof-dormer", 5, 0), A("roof-chimney-stone", 1, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-34", ko="ㄴ자형 청록동판 적벽돌 마도 장인 길드관",
        desc="적벽돌 외벽과 청록 동판 날개 골이음 아래 마도구 쇼윈도와 쌍아치 정문이 놓인 9×8 길드 본부.",
        tags=["모듈집", "ㄴ자형", "길드", "청록지붕", "다중날개"],
        shape="L_right", w=9, h=8, wall="dark-brick", roof="verdigris", roof_h=3,
        door_stamp="door-gothic-double", door_dx=3, door_dy=5,
        addons=[
            A("bay-artifacts", 1, 4), A("win-tudor-lattice", 7, 6),
            A("roof-dormer", 3, 0), A("roof-chimney-brick", 7, 0),
        ],
    ),

    # Group E (35..42): Conical-Turret Castle Halls, Battlement Bastions & Iron-Glass Conservatories
    HouseRecipe(
        id="wz-v5-house-35", ko="우측 고깔 포탑 고딕 기숙사관",
        desc="석회암 성채 본관 오른편 모서리에 황동 풍향계 슬레이트 고깔 포탑을 결합한 7×6 기숙사관.",
        tags=["모듈집", "포탑", "기숙사", "성채", "고딕"],
        shape="rect", w=7, h=6, wall="gothic-ashlar", roof="slate", roof_h=3,
        door_stamp="door-gothic-double", door_dx=1,
        addons=[
            A("turret-cone-slate", 4, 1),
            A("win-gothic-lancet", 3, 4), A("win-arched-stone", 1, 3),
            A("roof-chimney-stone", 0, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-36", ko="좌측 고깔 포탑 자수정 지붕 마법 탑관",
        desc="왼쪽 모서리 슬레이트 원형 포탑과 자수정 경사 지붕, 원형 장미창이 어우러진 7×6 마법 탑관.",
        tags=["모듈집", "포탑", "탑관", "성채", "자수정지붕"],
        shape="rect", w=7, h=6, wall="slate-tower", roof="amethyst", roof_h=3,
        door_stamp="door-castle-single", door_dx=3,
        addons=[
            A("turret-cone-slate", 0, 1),
            A("win-gothic-rose", 5, 4), A("roof-chimney-stone", 6, 0),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-37", ko="쌍포탑 장미창 고딕 성채 정문관",
        desc="양쪽 모서리에 한 쌍의 슬레이트 고깔 포탑을 세우고 중앙 박공과 쌍문을 대칭 배치한 10×6 성채 정문관.",
        tags=["모듈집", "쌍포탑", "성채", "정문관", "대형"],
        shape="dutch_gable", w=10, h=6, wall="gothic-ashlar", roof="slate", roof_h=3,
        door_stamp="door-gothic-double", door_dx=4,
        addons=[
            A("turret-cone-slate", 0, 1), A("turret-cone-slate", 7, 1),
            A("win-gothic-lancet", 3, 4), A("win-gothic-lancet", 6, 4),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-38", ko="총안 흉벽 점판암 성채 망루 요새",
        desc="3/4 상단 두께가 살아 있는 총안 흉벽과 첨두 스테인드글라스 창, 쌍여닫이 성문을 갖춘 6×6 성채 보루.",
        tags=["모듈집", "흉벽", "성채", "요새", "보루"],
        shape="parapet_keep", w=6, h=6, wall="slate-tower", roof="slate", roof_h=3,
        door_stamp="door-gothic-double", door_dx=2,
        addons=[
            A("win-gothic-lancet", 0, 4), A("win-gothic-lancet", 5, 4),
            A("win-arched-stone", 1, 3), A("win-arched-stone", 4, 3),
        ],
    ),
    HouseRecipe(
        id="wz-v5-house-39", ko="소형 연철 유리 아치 약초 온실",
        desc="연철 아치 지붕과 유리 격자벽 너머 푸른 식물이 비치는 5×5 아담한 약초학 온실동.",
        tags=["모듈집", "온실", "약초학", "유리온실", "소형"],
        shape="conservatory", w=5, h=5, wall="glass-conservatory", roof="glass-arch", roof_h=3,
        door_stamp="door-conservatory", door_dx=2,
    ),
    HouseRecipe(
        id="wz-v5-house-40", ko="장형 8칸 연철 유리 아치 식물원 온실",
        desc="연철 기둥 리듬과 곡선 유리 볼트 지붕이 길게 뻗은 8×5 대형 약초·식물원 온실 파빌리온.",
        tags=["모듈집", "온실", "식물원", "유리온실", "장형"],
        shape="conservatory", w=8, h=5, wall="glass-conservatory", roof="glass-arch", roof_h=3,
        door_stamp="door-conservatory", door_dx=3,
    ),
    HouseRecipe(
        id="wz-v5-house-41", ko="T자형 9칸 중앙 현관 황실 마법 식물원",
        desc="9칸 유리 아치 본동 앞으로 3칸 유리 현관 파빌리온이 돌출된 9×7 대형 T자형 마법 식물원.",
        tags=["모듈집", "온실", "T자형", "식물원", "대형"],
        shape="conservatory_T", w=9, h=7, wall="glass-conservatory", roof="glass-arch", roof_h=3,
        door_stamp="door-conservatory", door_dx=4, door_dy=6,
    ),
    HouseRecipe(
        id="wz-v5-house-42", ko="고깔 포탑 반목조 돌출보 수석 마법사 관저",
        desc="1층 석회암 성벽 위에 2층 튜더 반목조 돌출보와 진홍 박공, 모서리 고깔 포탑을 결합한 8×8 관저.",
        tags=["모듈집", "포탑", "관저", "튜더", "고딕"],
        shape="dutch_gable", w=8, h=8, wall="gothic-ashlar", wall_top="tudor-cream", roof="crimson", roof_h=3, jetty_y=2,
        door_stamp="door-gothic-double", door_dx=2,
        addons=[
            A("turret-cone-slate", 5, 2),
            A("win-tudor-lattice", 1, 3), A("win-tudor-lattice", 4, 3),
            A("win-gothic-lancet", 0, 6), A("roof-chimney-stone", 0, 0),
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
