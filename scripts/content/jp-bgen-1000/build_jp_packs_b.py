"""Compile Japanese City packs j026–j050 from the indexed Carbon district parts."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from random import Random

from PIL import Image

from building_gen.assemble import _expand_macro
from building_gen.city_bgen_lib import CityPartLibrary, build_city_pack, city_config
from building_gen.combinator import LayeredTileAtlas
from building_gen.modern2000_lib import REPO, TILE_SIZE


@dataclass(frozen=True)
class District:
    name: str
    prefix: str
    roof: str
    walls: tuple[str, str]
    compact_door: str
    service_door: str
    narrow_window: str
    prop_count: int
    part_count: int


STATION = District("station_commercial", "jpc_sc_", "", ("glass", "ceramic"),
                   "concourse_2x1", "office_1x2", "ribbon", 2, 42)
SHRINE = District("shrine_temple", "jpc_st_", "kawara", ("shikkui", "cedar"),
                  "karado_2x1", "kuri_1x2", "koushi", 1, 41)
HARBOR = District("harbor_factory", "jpc_hf_", "corrugated", ("brick", "corrugated"),
                  "shutter_2x1", "bulkhead_1x2", "steel_1x1", 2, 42)

NARROW = "single_narrow"
WIDE = "wide_storefront"
LEFT = "stepped_L_left"
RIGHT = "stepped_L_right"
COURT = "twin_wing_courtyard"
TOWER = "asymmetric_tower"
SETBACK = "setback_penthouse"
ROW = "rowhouse_twin"

# Each pack includes two examples of all eight forms, plus two each of its
# featured forms. The baseline covers every requested width and height.
SIZES = {
    NARROW: ((4, 5), (5, 7), (4, 8), (6, 9)),
    WIDE: ((12, 10), (8, 5), (10, 6), (11, 7)),
    LEFT: ((7, 6), (10, 8), (9, 7), (12, 9)),
    RIGHT: ((8, 7), (11, 9), (9, 8), (12, 10)),
    COURT: ((9, 7), (12, 10), (10, 8), (11, 9)),
    TOWER: ((7, 8), (10, 10), (8, 9), (11, 10)),
    SETBACK: ((6, 8), (10, 9), (8, 9), (12, 10)),
    ROW: ((7, 5), (11, 8), (9, 6), (12, 9)),
}


@dataclass(frozen=True)
class Theme:
    slug: str
    english: tuple[str, str]
    korean: tuple[str, str]
    category: str
    interior: tuple[str, str]
    focus: tuple[str, str]
    walls: tuple[str, str]
    doors: tuple[str, str]
    windows: tuple[str, str]
    trim: tuple[str, str]
    props: tuple[str, str]
    floor_rows: int = 1  # Tile rows per visible storey


THEMES = (
    (STATION, (
        Theme("rail_metro_concourses", ("JR Concourse", "Metro Terminal"), ("JR 대합실", "지하철 터미널"),
              "transit", ("station", "station"), (WIDE, COURT), ("glass", "ceramic"),
              ("concourse_2x2", "concourse_2x1"), ("concourse_2x1", "ribbon"),
              ("sign_station_2x1", "awning_canopy_3x1"), ("cooling_2x1", "penthouse_2x2")),
        Theme("hyakkaten_department_stores", ("Hyakkaten", "Department Store Annex"), ("백화점", "백화점 별관"),
              "commercial", ("shop", "shop"), (SETBACK, WIDE), ("ceramic", "glass"),
              ("dept_2x2", "dept_2x2"), ("curtain_lit", "showcase_2x1"),
              ("awning_canopy_3x1", "sign_led_2x1"), ("billboard_2x1", "penthouse_2x2")),
        Theme("electronics_malls", ("Electronics Mall", "Appliance Center"), ("전자상가", "가전 센터"),
              "commercial", ("shop", "shop"), (RIGHT, TOWER), ("glass", "ceramic"),
              ("dept_2x2", "concourse_2x1"), ("showcase_2x1", "curtain_lit"),
              ("sign_led_2x1", "sign_blade_1x2"), ("billboard_2x1", "cooling_2x1")),
        Theme("helipad_office_towers", ("Glass Office Tower", "Helipad Business Center"), ("유리 사무 타워", "헬리패드 업무 센터"),
              "commercial", ("office", "office"), (TOWER, SETBACK), ("glass", "glass"),
              ("office_1x2", "dept_2x2"), ("ribbon", "curtain"),
              ("sign_blade_1x2", "awning_canopy_2x1"), ("helipad_3x3", "penthouse_2x2")),
        Theme("ward_offices_hospitals", ("Ward Office", "Municipal Hospital"), ("구청", "시립 병원"),
              "civic", ("office", "clinic"), (LEFT, COURT), ("ceramic", "ceramic"),
              ("concourse_2x2", "dept_2x2"), ("curtain", "ribbon"),
              ("awning_canopy_2x1", "awning_canopy_3x1"), ("penthouse_2x2", "helipad_3x3")),
        Theme("commuter_shopping_arcades", ("Commuter Arcade", "Station Passage Shops"), ("통근 상점가", "역 연결 상점가"),
              "commercial", ("shop", "shop"), (ROW, WIDE), ("glass", "ceramic"),
              ("concourse_2x1", "dept_2x2"), ("showcase_2x1", "curtain_lit"),
              ("awning_canopy_3x1", "sign_blade_1x2"), ("billboard_2x1", "cooling_2x1")),
        Theme("express_bus_depots", ("Express Bus Depot", "Coach Terminal"), ("고속버스 차고", "고속버스 터미널"),
              "transit", ("station", "station"), (WIDE, LEFT), ("ceramic", "glass"),
              ("concourse_2x2", "concourse_2x1"), ("ribbon", "concourse_2x1"),
              ("sign_station_2x1", "awning_canopy_2x1"), ("cooling_2x1", "billboard_2x1"), 2),
        Theme("commercial_plaza_complexes", ("Commercial Plaza", "Courtyard Retail Center"), ("상업 광장", "중정 쇼핑 센터"),
              "commercial", ("shop", "shop"), (COURT, SETBACK), ("ceramic", "glass"),
              ("dept_2x2", "concourse_2x2"), ("showcase_2x1", "ribbon"),
              ("awning_canopy_3x1", "sign_led_2x1"), ("penthouse_2x2", "cooling_2x1")),
        Theme("corner_glass_landmarks", ("Corner Glass Landmark", "Glass Pavilion"), ("모퉁이 유리 랜드마크", "유리 파빌리온"),
              "commercial", ("office", "shop"), (RIGHT, TOWER), ("glass", "glass"),
              ("dept_2x2", "office_1x2"), ("curtain", "curtain_lit"),
              ("sign_blade_1x2", "sign_led_2x1"), ("penthouse_2x2", "billboard_2x1")),
    )),
    (SHRINE, (
        Theme("haiden_honden_shrines", ("Haiden Worship Hall", "Honden Sanctuary"), ("하이덴 배전", "혼덴 본전"),
              "religious", ("shrine", "shrine"), (WIDE, LEFT), ("shikkui", "cedar"),
              ("haiden_2x2", "haiden_2x2"), ("renji", "renji_2x1"),
              ("awning_karahafu_2x1", "sign_chochin_2x1"), ("chigi_2x1", "copper_gable_2x1"), 2),
        Theme("vermilion_gate_halls", ("Vermilion Gate Hall", "Shrine Gate Lodge"), ("주홍 문루", "신사 문지기채"),
              "religious", ("shrine", "gatehouse"), (NARROW, ROW), ("shikkui", "shikkui"),
              ("haiden_2x2", "karado_2x1"), ("renji", "koushi"),
              ("sign_chochin_2x1", "awning_karahafu_2x1"), ("chigi_2x1", "copper_gable_2x1"), 2),
        Theme("buddhist_hondo", ("Hondo Main Hall", "Cedar Buddhist Hall"), ("혼도 본당", "삼나무 법당"),
              "religious", ("temple", "temple"), (WIDE, RIGHT), ("cedar", "cedar"),
              ("karado_2x2", "karado_2x2"), ("katou", "koushi"),
              ("sign_plaque_1x1", "awning_copper_2x1"), ("shachihoko_2x1", "copper_gable_2x1"), 2),
        Theme("pagoda_spire_sanctuaries", ("Pagoda Sanctuary", "Sorin Spire Hall"), ("탑 사원", "소린 첨탑 전각"),
              "religious", ("temple", "temple"), (SETBACK, TOWER), ("shikkui", "cedar"),
              ("karado_2x2", "karado_2x1"), ("katou", "renji"),
              ("sign_chochin_2x1", "sign_plaque_1x1"), ("sorin_1x2", "sorin_1x2"), 2),
        Theme("shamusho_ema_pavilions", ("Shamusho Office", "Ema Pavilion"), ("샤무쇼 사무소", "에마 봉납정"),
              "religious", ("office", "shrine"), (NARROW, ROW), ("cedar", "shikkui"),
              ("kuri_1x2", "karado_2x1"), ("koushi", "renji_2x1"),
              ("sign_ema_2x1", "awning_copper_2x1"), ("copper_gable_2x1", "chigi_2x1"), 2),
        Theme("dojo_martial_halls", ("Dojo", "Martial Training Hall"), ("도장", "무술 수련관"),
              "civic", ("dojo", "dojo"), (WIDE, LEFT), ("cedar", "cedar"),
              ("karado_2x2", "karado_2x1"), ("koushi", "renji_2x1"),
              ("sign_plaque_1x1", "awning_copper_2x1"), ("copper_gable_2x1", "shachihoko_2x1"), 3),
        Theme("temple_treasury_storehouses", ("Temple Treasury", "Scripture Storehouse"), ("사찰 보물고", "경전 수장고"),
              "religious", ("storage", "library"), (NARROW, SETBACK), ("shikkui", "shikkui"),
              ("karado_2x2", "kuri_1x2"), ("katou", "koushi"),
              ("sign_plaque_1x1", "awning_copper_2x1"), ("shachihoko_2x1", "copper_gable_2x1"), 3),
        Theme("courtyard_shrine_complexes", ("Courtyard Shrine", "Twin-Wing Temple"), ("중정 신사", "쌍익 사찰"),
              "religious", ("shrine", "temple"), (COURT, ROW), ("shikkui", "cedar"),
              ("haiden_2x2", "karado_2x2"), ("renji_2x1", "katou"),
              ("awning_karahafu_2x1", "sign_chochin_2x1"), ("chigi_2x1", "sorin_1x2"), 2),
    )),
    (HARBOR, (
        Theme("meiji_akarenga_warehouses", ("Akarenga Warehouse", "Meiji Brick Store"), ("아카렌가 창고", "메이지 벽돌 저장고"),
              "industrial", ("warehouse", "warehouse"), (WIDE, COURT), ("brick", "brick"),
              ("shutter_2x2", "dock_2x2"), ("brick_arch_1x1", "clerestory_lit_2x1"),
              ("sign_soko_1x2", "sign_port_2x1"), ("flue_1x2", "flat_monitor_2x2"), 2),
        Theme("machikoba_steel_factories", ("Machikoba Factory", "Sheet Metal Workshop"), ("마치코바 공장", "판금 작업장"),
              "industrial", ("workshop", "workshop"), (NARROW, ROW), ("corrugated", "corrugated"),
              ("shutter_2x2", "shutter_2x1"), ("clerestory_2x1", "steel_1x1"),
              ("sign_safety_2x1", "awning_dock_2x1"), ("exhaust_2x1", "flue_1x2"), 3),
        Theme("harbor_logistics_depots", ("Loading Depot", "Harbor Logistics Center"), ("하역 창고", "항만 물류 센터"),
              "industrial", ("warehouse", "warehouse"), (WIDE, RIGHT), ("corrugated", "brick"),
              ("dock_2x2", "dock_2x2"), ("clerestory_2x1", "steel_1x1"),
              ("awning_dock_3x1", "sign_port_2x1"), ("flat_monitor_2x2", "exhaust_2x1"), 3),
        Theme("shipyard_machine_works", ("Shipyard Machine Works", "Marine Fitting Shop"), ("조선소 기계 공장", "선박 부품 작업장"),
              "industrial", ("workshop", "workshop"), (LEFT, TOWER), ("brick", "corrugated"),
              ("dock_2x2", "shutter_2x2"), ("clerestory_lit_2x1", "steel_1x1"),
              ("sign_safety_2x1", "awning_dock_2x1"), ("flat_monitor_2x2", "flue_1x2"), 2),
        Theme("port_customs_offices", ("Port Customs House", "Quay Inspection Office"), ("항만 세관", "부두 검역 사무소"),
              "civic", ("office", "office"), (SETBACK, RIGHT), ("brick", "brick"),
              ("bulkhead_1x2", "shutter_2x1"), ("brick_arch_1x1", "steel_1x1"),
              ("sign_soko_1x2", "sign_port_2x1"), ("flat_monitor_2x2", "tank_1x2")),
        Theme("fish_cold_storage", ("Fish Cold Store", "Refrigerated Wharf Warehouse"), ("수산물 냉동고", "부두 냉장 창고"),
              "industrial", ("warehouse", "warehouse"), (WIDE, ROW), ("corrugated", "corrugated"),
              ("shutter_2x2", "dock_2x2"), ("louver_1x1", "steel_1x1"),
              ("awning_dock_2x1", "sign_port_2x1"), ("tank_1x2", "exhaust_2x1"), 3),
        Theme("power_water_plants", ("Harbor Power Plant", "Water Pumping Station"), ("항만 발전소", "양수장"),
              "industrial", ("workshop", "utility"), (TOWER, SETBACK), ("corrugated", "brick"),
              ("bulkhead_1x2", "shutter_2x2"), ("louver_1x1", "clerestory_lit_2x1"),
              ("sign_safety_2x1", "sign_soko_1x2"), ("flue_1x2", "tank_1x2"), 2),
        Theme("dual_bay_freight_godowns", ("Twin Freight Godown", "Double Loading Hall"), ("쌍동 화물 창고", "이중 하역동"),
              "industrial", ("warehouse", "warehouse"), (ROW, COURT), ("brick", "corrugated"),
              ("dock_2x2", "shutter_2x2"), ("brick_arch_1x1", "clerestory_2x1"),
              ("awning_dock_3x1", "sign_port_2x1"), ("flat_monitor_2x2", "exhaust_2x1"), 3),
    )),
)

SITE_NAMES = (
    ("East Quay", "동부 부두"), ("Pine Grove", "솔숲"), ("Maple Hill", "단풍 언덕"),
    ("Silver Stream", "은빛 시내"), ("Wisteria Lane", "등나무길"), ("West Gate", "서문"),
    ("Morning Tide", "아침 물결"), ("North Crossing", "북쪽 교차로"),
    ("Willow Bank", "버드나무 둑"), ("Cedar Bridge", "삼나무 다리"),
)


@dataclass(frozen=True)
class Mass:
    x: int
    top: int
    width: int
    bottom: int
    depth: int

    @property
    def facade(self) -> int:
        return self.top + self.depth


def plan_masses(shape: str, w: int, h: int, district: District, theme: Theme, rng: Random) -> list[Mass]:
    """Plan back-to-front volumes, leaving walk-up space between courtyard wings."""
    def mass(x: int, top: int, width: int, bottom: int, max_depth: int = 4) -> Mass:
        maximum = min(max_depth, bottom - top - 2)
        minimum = 3 if maximum >= 3 and (district != STATION or width >= 4) else 2
        depth = rng.randint(minimum, maximum)
        if "helipad_3x3" in theme.props and width >= 5 and bottom - top >= 7:
            depth = 5
        return Mass(x, top, width, bottom, depth)

    if shape in (NARROW, WIDE):
        return [mass(0, 0, w, h, max_depth=5)]
    if shape in (LEFT, RIGHT, TOWER):
        front_width = rng.randint(3, min(w - 2, 6))
        back_width = w - front_width + rng.randint(1, min(2, front_width - 2))
        front_offset = rng.randint(2, min(h - 4, 5)) if shape == TOWER else rng.randint(1, min(h - 4, 3))
        rear_setback = rng.randint(1, min(h - 4, 3 if shape == TOWER else 2))
        left = shape == LEFT or (shape == TOWER and rng.choice((False, True)))
        rear_x, front_x = (w - back_width, 0) if left else (0, w - front_width)
        return [mass(rear_x, 0, back_width, h - rear_setback),
                mass(front_x, front_offset, front_width, h)]
    if shape == COURT:
        left_width = rng.randint(3, min(5, w - 6))
        right_width = rng.randint(3, min(5, w - left_width - 2))
        rear_x = rng.randint(0, 1)
        rear_right = w - rng.randint(0, 1)
        return [mass(rear_x, 0, rear_right - rear_x, h - rng.randint(2, 3)),
                mass(0, rng.randint(1, 3), left_width, h),
                mass(w - right_width, rng.randint(1, 3), right_width, h)]
    if shape == SETBACK:
        three_tiers = theme.slug == "pagoda_spire_sanctuaries" and h == 10
        upper_width = rng.randint(5 if three_tiers else 3, w - 2)
        upper_x = rng.randint(1, w - upper_width - 1)
        podium_top = h - rng.randint(4, 5)
        if three_tiers:
            # Leave a visible wall course between each pair of roof tiers.
            return [Mass(upper_x + 1, 0, upper_width - 2, 5, 3),
                    Mass(upper_x, 4, upper_width, 8, 2),
                    Mass(0, 7, w, h, 2)]
        return [mass(upper_x, 0, upper_width, podium_top + 2),
                mass(0, podium_top, w, h, max_depth=3)]
    if shape == ROW:
        split = rng.randint(3, w - 3)
        return [mass(0, 0, split, h), mass(split, rng.randint(0, min(2, h - 4)), w - split, h)]
    raise ValueError(f"Unknown silhouette: {shape}")


def span(macro: str, mass: Mass, y: int, stem: str, mids: tuple[str, ...]) -> dict:
    return {
        "macro": macro, "x": mass.x, "y": y, "w": mass.width, "leftW": 1, "rightW": 1,
        "left": stem + "_l", "right": stem + "_r", "mids": [stem + "_" + mid for mid in mids],
    }


def roof_stamps(district: District, mass: Mass, phase: int) -> list[dict]:
    if district == STATION:
        stem = district.prefix + "deck_parapet_"
        return [{
            "macro": "deck_9slice", "x": mass.x, "y": mass.top, "w": mass.width, "h": mass.depth,
            **{edge: stem + edge for edge in ("nw", "n", "ne", "sw", "s", "se")},
            "w_edge": stem + "w", "e_edge": stem + "e", "center": [stem + "cA", stem + "cB"],
        }]
    stem = district.prefix + "roof_" + district.roof
    result = []
    for row in range(mass.depth):
        if row == 0:
            band, mids = "ridge", ("m",)
        elif row == mass.depth - 1:
            band, mids = "eave", ("m",)
        else:
            band = "slope"
            mids = ("mA", "mB") if phase % 2 else ("mB", "mA")
        result.append(span("ridge_span", mass, mass.top + row, f"{stem}_{band}", mids))
    return result


class Layout:
    """Track the exposed structural cell and reserve each entire overlay footprint."""

    def __init__(self, district: District, library: CityPartLibrary, masses: list[Mass]) -> None:
        self.district = district
        self.library = library
        self.masses = masses
        self.stamps: list[dict] = []
        self.visible: dict[tuple[int, int], tuple[int, str]] = {}
        self.occupied: set[tuple[int, int]] = set()
        self.parts = {pid[len(district.prefix):]: (
            image.width // TILE_SIZE, image.height // TILE_SIZE,
        ) for pid, image in library.part_images.items()}

    def structure(self, owner: int, stamps: list[dict]) -> None:
        self.stamps.extend(stamps)
        for operation in stamps:
            for cell in _expand_macro(operation):
                part = cell["part"]
                assert self.library.part_roles[part] == "structural"
                self.visible[cell["x"], cell["y"]] = (owner, part)

    def footprint(self, part: str, x: int, y: int) -> set[tuple[int, int]]:
        width, height = self.parts[part]
        return {(rx, ry) for rx in range(x, x + width) for ry in range(y, y + height)}

    def columns(self, part: str, owner: int, inset: int = 1) -> range:
        mass = self.masses[owner]
        return range(mass.x + inset, mass.x + mass.width - self.parts[part][0] - inset + 1)

    def fits(self, part: str, x: int, y: int, owner: int, *, roof: bool = False) -> bool:
        footprint = self.footprint(part, x, y)
        if footprint & self.occupied:
            return False
        for point in footprint:
            visible = self.visible.get(point)
            if visible is None:
                return False
            cell_owner, cell_part = visible
            if cell_owner != owner or (point[1] < self.masses[owner].facade) != roof:
                return False
            if roof:
                cell = self.library.part_cells[cell_part][0][0]
                if cell is None or not cell[1]:
                    return False
        return True

    def add(self, part: str, x: int, y: int, role: str) -> None:
        pid = self.district.prefix + part
        assert self.library.part_roles[pid] == role
        self.stamps.append({"part": pid, "x": x, "y": y})
        self.occupied.update(self.footprint(part, x, y))

    def entrance(self, owner: int, choices: tuple[str, ...], near: float, *, away_from: int | None = None) -> dict | None:
        mass = self.masses[owner]
        for choice in choices:
            part = "door_" + choice
            width, height = self.parts[part]
            y = mass.bottom - height
            columns = sorted(self.columns(part, owner), key=lambda x: abs(x + (width - 1) / 2 - near))
            for x in columns:
                if away_from is not None and abs(x - away_from) < 3:
                    continue
                if self.fits(part, x, y, owner):
                    self.add(part, x, y, "door_cavity")
                    return {"x": x, "y": y, "w": width, "h": height}
        return None

    def roof_prop(self, owner: int, part: str, rng: Random, *, centered: bool) -> bool:
        mass = self.masses[owner]
        width, height = self.parts[part]
        start, stop = mass.top, mass.facade - height + 1
        if self.district == STATION:
            # Protect the back and front parapets using the sprite's opaque bounds.
            _, top, _, bottom = self.library.part_images[self.district.prefix + part].getchannel("A").getbbox()
            start += top < 3
            stop -= bottom > height * TILE_SIZE - 4
        candidates = [(x, y) for y in range(start, stop) for x in self.columns(part, owner)
                      if self.fits(part, x, y, owner, roof=True)]
        if not candidates:
            return False
        if centered:
            x, y = min(candidates, key=lambda pos: (abs(2 * (pos[0] - mass.x) + width - mass.width), pos[1]))
        else:
            x, y = rng.choice(candidates)
        self.add(part, x, y, "prop_addon")
        return True


def decorate_facade(
    layout: Layout, theme: Theme, variant: int, main: int, door: dict,
    floor_rows: list[list[int]], rng: Random,
) -> None:
    district = layout.district
    mass = layout.masses[main]
    center = door["x"] + (door["w"] - 1) / 2
    trims = dict.fromkeys((theme.trim[variant], theme.trim[1 - variant]))
    for part in trims:
        width, height = layout.parts[part]
        if height == 2:
            columns = (mass.x, mass.x + mass.width - 1)
            rows = range(door["y"] - height, mass.facade - 1, -1)
        else:
            columns = sorted(layout.columns(part, main), key=lambda x: abs(x + (width - 1) / 2 - center))
            rows = (door["y"] - 1,)
        placements = [(x, y) for y in rows for x in columns if layout.fits(part, x, y, main)]
        if placements:
            layout.add(part, *placements[0], "prop_addon")
            break

    for owner, mass in enumerate(layout.masses):
        upper = "win_" + theme.windows[(variant + (owner != main)) % 2]
        base = "win_" + theme.windows[1] if district == STATION and owner == main else upper
        narrow = "win_" + district.narrow_window
        width = layout.parts[upper][0]
        spacing = width + rng.choice((0, 1, 1, 2))
        if district != STATION:
            spacing = max(width + 1, spacing)
        for y in floor_rows[owner]:
            part = base if y == mass.bottom - 1 else upper
            part_width = layout.parts[part][0]
            columns = list(layout.columns(part, owner))
            if columns:
                count = (len(columns) - 1) // spacing + 1
                slack = len(columns) - 1 - (count - 1) * spacing
                start = slack // 2
                for x in columns[start:start + count * spacing:spacing]:
                    if layout.fits(part, x, y, owner):
                        layout.add(part, x, y, "window")
            if part_width > 1:
                # Small wings and gaps beside a wide portal take a single bay.
                x = mass.x + (mass.width - 1) // 2
                if not columns or y == mass.bottom - 1:
                    inner = sorted(layout.columns(narrow, owner), key=lambda col: abs(col - x))
                    for col in inner:
                        if layout.fits(narrow, col, y, owner):
                            layout.add(narrow, col, y, "window")
                            break


def make_building(
    district: District, theme: Theme, library: CityPartLibrary, code: str,
    index: int, shape: str, w: int, h: int, rng: Random,
) -> dict | None:
    variant = index % 2
    masses = plan_masses(shape, w, h, district, theme, rng)
    layout = Layout(district, library, masses)
    primary = theme.walls[variant]
    alternate = next(wall for wall in district.walls if wall != primary)
    frontage = [i for i, volume in enumerate(masses) if volume.bottom == h]
    desired_door_width = layout.parts["door_" + theme.doors[variant]][0]
    eligible = [owner for owner in frontage if masses[owner].width >= desired_door_width + 2] or frontage
    main = eligible[variant % len(eligible)]
    materials = []
    floor_rows = []

    for owner, mass in enumerate(masses):
        wall = alternate if owner != main and (owner + variant + index // 2) % 3 != 0 else primary
        mixed_slab = len(masses) == 1 and index % 4 in (1, 2)
        ground = alternate if mixed_slab else wall
        fascia = alternate if district == STATION and index % 4 == 2 else wall
        materials.append({"upper": wall, "ground": ground, "fascia": fascia})
        facade = []
        for y in range(mass.facade, mass.bottom):
            if y == mass.bottom - 1 and not (shape == SETBACK and owner != main):
                stem, mids = ground + "_gf", ("m",)
            else:
                stem = fascia if y == mass.facade else wall
                mids = ("mA", "mB") if (owner + index) % 2 else ("mB", "mA")
            facade.append(span("wall_span", mass, y, district.prefix + "wall_" + stem, mids))
        layout.structure(owner, roof_stamps(district, mass, index + owner) + facade)
        storey = theme.floor_rows
        if index % 5 == 0:
            storey = max(1, storey - 1)
        floor_rows.append(list(range(mass.bottom - 1, mass.facade - 1, -storey)))

    doors = []
    for owner in frontage:
        mass = masses[owner]
        major_twin = theme.slug in ("dual_bay_freight_godowns", "commuter_shopping_arcades")
        first = theme.doors[variant] if owner == main or major_twin else district.service_door
        choices = (first, district.compact_door, district.service_door)
        center = mass.x + (mass.width - 1) / 2
        door = layout.entrance(owner, choices, center + rng.choice((-1, 0, 1)))
        assert door is not None, (code, index, shape, owner, "no grounded entrance")
        doors.append(door)
        if owner == main:
            primary_door = door
    if len(doors) == 1 and w >= 8 and index % 3 != 0:
        mass = masses[main]
        far_end = max((mass.x, mass.x + mass.width - 1), key=lambda x: abs(x - primary_door["x"]))
        first = theme.doors[1 - variant] if theme.slug in ("rail_metro_concourses", "dual_bay_freight_godowns") else district.service_door
        secondary = layout.entrance(main, (first,), far_end, away_from=primary_door["x"])
        if secondary is not None:
            doors.append(secondary)

    decorate_facade(layout, theme, variant, main, primary_door, floor_rows, rng)

    prop_order = list(dict.fromkeys((theme.props[variant], theme.props[1 - variant])))
    if "helipad_3x3" in theme.props and (theme.slug == "helipad_office_towers" or variant == 1):
        prop_order.remove("helipad_3x3")
        prop_order.insert(0, "helipad_3x3")
    fallback = {
        STATION: ("cooling_2x1", "billboard_2x1"),
        SHRINE: ("copper_gable_2x1", "chigi_2x1"),
        HARBOR: ("exhaust_2x1", "tank_1x2"),
    }
    prop_order.extend(part for part in fallback[district] if part not in prop_order)
    equipped = set()
    limit = district.prop_count if w >= 8 and index % 3 != 0 else 1
    for part in prop_order:
        for owner in range(len(masses)):
            if owner not in equipped and layout.roof_prop(owner, "prop_" + part, rng, centered=district == SHRINE):
                equipped.add(owner)
                break
        if len(equipped) >= limit:
            break
    if not equipped:
        return None

    english, korean = theme.english[variant], theme.korean[variant]
    site, site_ko = SITE_NAMES[index // 2]
    floors = [len(rows) for rows in floor_rows]
    return {
        "id": f"jp-bgen-{code}-{index + 1:02d}",
        "nameEn": f"{site} {english}", "nameKo": f"{site_ko} {korean}",
        "category": theme.category, "interior": theme.interior[variant],
        "width": w, "height": h, "topology": shape, "floors": max(floors), "massFloors": floors,
        "roofDepths": [mass.depth for mass in masses], "wallMixes": materials,
        "doorEvents": sorted(doors, key=lambda entry: entry["x"]), "stamps": layout.stamps,
        "tags": [theme.slug, shape, english.lower(), korean, f"floors:{max(floors)}"],
    }


def pixel_digest(image: Image.Image) -> str:
    digest = sha256(image.width.to_bytes(2, "big") + image.height.to_bytes(2, "big"))
    digest.update(image.convert("RGBA").tobytes())
    return digest.hexdigest()


def pack_recipes(
    district: District, theme: Theme, library: CityPartLibrary, number: int, hashes: set[str],
) -> list[dict]:
    rng = Random(20261208 + number)
    code = f"j{number:03d}"
    slots = [(shape, *size) for shape, sizes in SIZES.items() for size in sizes[:2]]
    slots.extend((shape, *size) for shape in theme.focus for size in SIZES[shape][2:])
    rng.shuffle(slots)
    buildings = []
    atlas = LayeredTileAtlas()
    for index, (shape, w, h) in enumerate(slots):
        # Retry narrow roofs without a supported fixture and deduplicate actual
        # pictures across packs, including recipes with different metadata.
        for _ in range(64):
            spec = make_building(district, theme, library, code, index, shape, w, h, rng)
            if spec is None:
                continue
            preview = library.compile_building(spec, atlas, check_grounding=False)
            digest = pixel_digest(preview["image"])
            if digest not in hashes:
                hashes.add(digest)
                buildings.append(spec)
                break
        else:
            raise ValueError(f"{code}-{index + 1:02d}: no distinct, equipped {shape} in 64 layouts")
    return buildings


def main() -> None:
    packs = REPO / city_config("jp_city")["root"] / "packs"
    hashes: set[str] = set()
    for path in sorted(packs.glob("j0[01][0-9]_*/assembled/*.png")) + sorted(packs.glob("j02[0-5]_*/assembled/*.png")):
        with Image.open(path) as image:
            hashes.add(pixel_digest(image))

    saved_hashes = set()
    ids = set()
    counts: Counter[str] = Counter()
    number = 25
    for district, themes in THEMES:
        library = CityPartLibrary("jp_city", [district.name])
        assert len(library.part_images) == district.part_count, district.name
        for theme in themes:
            number += 1
            code = f"j{number:03d}"
            pack_id = f"{code}_{theme.slug}"
            buildings = pack_recipes(district, theme, library, number, hashes)
            manifest = build_city_pack("jp_city", pack_id, code, district.name, " · ".join(theme.korean), buildings)
            for entry in manifest["buildings"]:
                bid = entry["id"]
                assert bid not in ids and entry["pixelDiff"] == 0 and entry["dualCells"] > 0, bid
                with Image.open(REPO / entry["assembledPng"]) as image:
                    digest = pixel_digest(image)
                assert digest in hashes and digest not in saved_hashes, bid
                ids.add(bid)
                saved_hashes.add(digest)
            counts[district.name] += manifest["count"]
            print(f"{pack_id}: {manifest['count']} verified", flush=True)

    assert number == 50 and len(ids) == len(saved_hashes) == 500
    assert counts == {STATION.name: 180, SHRINE.name: 160, HARBOR.name: 160}
    print(f"25 packs, {len(ids)} unique buildings: {dict(counts)}")


if __name__ == "__main__":
    main()
