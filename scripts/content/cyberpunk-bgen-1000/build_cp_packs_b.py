"""Assemble Cyberpunk City packs c026–c050 from the indexed Carbon district parts.

Run with PYTHONPATH=harness/building-gen python3 scripts/content/cyberpunk-bgen-1000/build_cp_packs_b.py.
"""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from random import Random
from typing import Any

from PIL import Image

from building_gen.assemble import _expand_macro
from building_gen.city_bgen_lib import CityPartLibrary, build_city_pack, city_config
from building_gen.modern2000_lib import REPO

CITY = "cyberpunk_city"
ROOT = REPO / city_config(CITY)["root"]
Stamp = dict[str, Any]
Cell = tuple[int, int]


@dataclass(frozen=True)
class Theme:
    slug: str
    en: str
    ko: str
    interior: str
    wall: str
    door: str
    windows: str
    sign: str
    awning: str
    props: str
    favorite_forms: tuple[str, str]


NARROW = "single_narrow"
WIDE = "wide_storefront"
LEFT = "stepped_L_left"
RIGHT = "stepped_L_right"
COURT = "twin_wing_courtyard"
TOWER = "asymmetric_tower"
SETBACK = "setback_penthouse"
TWIN = "rowhouse_twin"

# The part fields are suffixes in each district index. Order expresses the theme's
# preferred feature first, with compatible alternatives for smaller facades.
PACKS = {
    "neojapan": ("cp_nj_", ("timber", "kawara"), (
        Theme("ramen_izakaya", "Neo-Tokyo Ramen & Izakaya", "네오 도쿄 라멘·이자카야", "restaurant", "timber",
              "noren_ramen_2x1", "izakaya_2x1 koushi_lit", "ramen_2x1", "kawara_2x1",
              "ac_stack_1x1 holo_shrine_2x1", (WIDE, TWIN)),
        Theme("cyber_shrine", "Rooftop Cyber-Shrine", "옥상 사이버 신사", "shrine", "kawara",
              "shrine_2x2", "shoji_cyan balc_neon", "chochin_2x1", "vermilion_2x1",
              "torii_mast_2x2 holo_shrine_2x1", (TOWER, SETBACK)),
        Theme("cyber_dojo", "Kendo & Cyber-Dojo", "검도·사이버 도장", "dojo", "timber",
              "shrine_2x2", "koushi_lit shoji_neon", "blade_red_1x2", "kawara_2x1",
              "holo_shrine_2x1 ac_stack_1x1", (WIDE, COURT)),
        Theme("lantern_alley", "Neon Lantern Alley", "네온 등롱 골목", "shop", "kawara",
              "izakaya_2x1", "shoji_neon shoji_cyan", "chochin_2x1", "vermilion_2x1",
              "ac_stack_1x1 holo_shrine_2x1", (NARROW, TWIN)),
        Theme("shoji_tea", "Shoji-Tech Tea Lounge", "쇼지테크 찻집", "restaurant", "timber",
              "hikido_1x1", "shoji_cyan shoji_neon", "blade_red_1x2", "kawara_2x1",
              "holo_shrine_2x1 ac_stack_1x1", (COURT, SETBACK)),
        Theme("yakitori_sushi", "Yakitori & Sushi Night House", "야키토리·초밥 야간 식당", "restaurant", "kawara",
              "izakaya_2x1", "izakaya_2x1 shoji_neon", "ramen_2x1", "vermilion_2x1",
              "ac_stack_1x1 holo_shrine_2x1", (LEFT, RIGHT)),
        Theme("vermilion_gates", "Vermilion Gate Compound", "주홍 대문 단지", "shrine", "timber",
              "shrine_2x2", "shoji_neon koushi_lit", "chochin_2x1", "vermilion_2x1",
              "torii_mast_2x2 pagoda_spire_1x2", (COURT, LEFT)),
        Theme("neo_machiya", "Multi-Storey Neo-Machiya", "다층 네오 마치야", "house", "timber",
              "hikido_1x1", "balc_neon koushi_lit", "chochin_2x1", "kawara_2x1",
              "ac_stack_1x1 pagoda_spire_1x2", (TWIN, NARROW)),
        Theme("pagoda_spires", "Pagoda-Spire Landmark", "파고다 첨탑 랜드마크", "shrine", "kawara",
              "shrine_2x2", "shoji_cyan shoji_neon", "blade_red_1x2", "kawara_2x1",
              "pagoda_spire_1x2 torii_mast_2x2", (TOWER, SETBACK)),
    )),
    "canal_industrial": ("cp_ci_", ("corrugated", "bunker"), (
        Theme("drone_hangars", "Armored Drone Hangar", "장갑 드론 격납고", "factory", "corrugated",
              "blast_2x2", "foundry_2x1 porthole", "hazard_2x1", "steel_2x1",
              "turbine_1x1 crane_2x2", (WIDE, SETBACK)),
        Theme("cargo_warehouses", "Canal Cargo Warehouse", "운하 화물 창고", "warehouse", "corrugated",
              "freight_2x2", "wireglass foundry_2x1", "stencil_1x2", "steel_2x1",
              "crane_2x2 turbine_1x1", (WIDE, TWIN)),
        Theme("cooling_substations", "Power & Cooling Substation", "전력·냉각 변전소", "factory", "bunker",
              "blast_1x1", "pipes_1x1 louver", "beacon_1x1", "pipe_2x1",
              "pipes_2x1 turbine_1x1", (SETBACK, RIGHT)),
        Theme("security_bunkers", "Blast-Door Security Bunker", "방폭 보안 벙커", "security", "bunker",
              "blast_2x2", "porthole wireglass", "beacon_1x1", "steel_2x1",
              "turbine_1x1 pipes_2x1", (NARROW, COURT)),
        Theme("heavy_garages", "Heavy Cyber-Garage", "대형 사이버 정비소", "workshop", "corrugated",
              "shutter_2x1", "wireglass louver", "hazard_2x1", "pipe_2x1",
              "pipes_2x1 turbine_1x1", (LEFT, TWIN)),
        Theme("crane_depots", "Dockside Crane Depot", "부두 크레인 집하장", "warehouse", "bunker",
              "freight_2x2", "foundry_2x1 porthole", "beacon_1x1", "steel_2x1",
              "crane_2x2 pipes_2x1", (TOWER, COURT)),
        Theme("chemical_refineries", "Chemical Scrubber & Refinery", "화학 세정탑·정제소", "factory", "bunker",
              "blast_1x1", "pipes_1x1 porthole", "stencil_1x2", "pipe_2x1",
              "scrubber_2x1 pipes_2x1", (TOWER, LEFT)),
        Theme("freight_terminals", "Hazard-Stripe Freight Terminal", "안전띠 화물 터미널", "warehouse", "corrugated",
              "freight_2x2", "foundry_2x1 louver", "hazard_2x1", "steel_2x1",
              "crane_2x2 scrubber_2x1", (WIDE, RIGHT)),
    )),
    "transit_hub": ("cp_th_", ("chrome", "concourse"), (
        Theme("maglev_concourse", "Maglev Concourse Station", "자기부상철도 대합실", "station", "concourse",
              "maglev_2x2", "concourse_2x1 ribbon_cyan", "depart_2x1", "express_3x1",
              "skylight_2x1 monorail_ant_1x2", (WIDE, COURT)),
        Theme("monorail_skybridge", "Monorail Skybridge Hub", "모노레일 스카이브리지 허브", "station", "chrome",
              "maglev_2x2", "concourse_2x1 ribbon_cyan", "pylon_1x2", "express_3x1",
              "monorail_ant_1x2 skylight_2x1", (COURT, TWIN)),
        Theme("ticket_transfer", "Chrome Ticket & Transfer Terminal", "크롬 매표·환승 터미널", "station", "chrome",
              "turnstile_2x1", "kiosk_2x1 kiosk_1x1", "wayfind_2x1", "canopy_2x1",
              "skylight_2x1 chiller_2x1", (LEFT, TWIN)),
        Theme("glass_atrium", "Glass Atrium Transit Mall", "유리 아트리움 역 상가", "mall", "concourse",
              "portal_2x1", "concourse_2x1 lounge_1x1", "wayfind_2x1", "canopy_2x1",
              "dome_2x2 skylight_2x1", (SETBACK, WIDE)),
        Theme("shuttle_depots", "Commuter Shuttle Depot", "통근 셔틀 차고지", "station", "chrome",
              "turnstile_2x1", "kiosk_1x1 kiosk_2x1", "depart_2x1", "canopy_2x1",
              "chiller_2x1 monorail_ant_1x2", (RIGHT, NARROW)),
        Theme("express_platforms", "Express Platform Block", "급행 승강장 동", "station", "concourse",
              "maglev_2x2", "ribbon_cyan concourse_2x1", "depart_2x1", "express_3x1",
              "monorail_ant_1x2 chiller_2x1", (WIDE, LEFT)),
        Theme("dome_interchanges", "Glass-Dome Interchange", "유리 돔 환승 센터", "station", "concourse",
              "portal_2x1", "lounge_1x1 concourse_2x1", "pylon_1x2", "express_3x1",
              "dome_2x2 skylight_2x1", (SETBACK, TOWER)),
        Theme("security_checkpoints", "Transit Security Checkpoint", "교통 보안 검문소", "security", "chrome",
              "service_1x1", "kiosk_1x1 ribbon_cyan", "wayfind_2x1", "canopy_2x1",
              "chiller_2x1 monorail_ant_1x2", (NARROW, COURT)),
    )),
}

FORM_NAMES = {
    NARROW: ("Narrow House", "협폭형"), WIDE: ("Broad Hall", "광폭형"),
    LEFT: ("Left Wing", "좌익형"), RIGHT: ("Right Wing", "우익형"),
    COURT: ("Open Court", "중정형"), TOWER: ("Offset Tower", "편심 탑형"),
    SETBACK: ("Roof Pavilion", "옥상 누각형"), TWIN: ("Twin Row", "연립형"),
}

COMPACT_ROOF_PROP = {
    "cp_nj_": "ac_stack_1x1",
    "cp_ci_": "turbine_1x1",
    "cp_th_": "monorail_ant_1x2",
}


@dataclass(frozen=True)
class Volume:
    x: int
    width: int
    top: int
    depth: int
    bottom: int

    @property
    def eave(self) -> int:
        return self.top + self.depth


def massing(form: str, w: int, h: int, rng: Random) -> list[Volume]:
    depth = rng.randint(2, min(4, h - 2))
    if form in (NARROW, WIDE):
        return [Volume(0, w, 0, depth, h)]
    if form in (LEFT, RIGHT):
        wing = rng.randint(4, min(6, w - 2))
        seam = rng.randint(1, 2)
        main_x, wing_x = (wing - seam, 0) if form == LEFT else (0, w - wing)
        return [
            Volume(main_x, w - wing + seam, 0, min(depth, h - 3), h - 1),
            Volume(wing_x, wing, rng.randint(2, min(4, h - 4)), 2, h),
        ]
    if form == COURT:
        left = rng.randint(3, min(5, w - 5))
        right = rng.randint(3, min(5, w - left - 2))
        top = rng.randint(2, min(4, h - 4))
        return [
            Volume(0, w, 0, min(depth, top), h - 2),
            Volume(0, left, top, 2, h),
            Volume(w - right, right, top + rng.randrange(2), 2, h),
        ]
    if form == TWIN:
        split = rng.randint(3, w - 3)
        step = rng.randint(1, min(3, h - 4))
        volumes = [
            Volume(0, split, 0, depth, h),
            Volume(split, w - split, step, 2 + (h - step >= 7), h),
        ]
        if rng.randrange(2):
            volumes = [Volume(w - v.x - v.width, v.width, v.top, v.depth, v.bottom) for v in volumes]
        return volumes

    # The upper volume terminates on the podium deck. Masking its footprint
    # from the podium's usable roof prevents behind-tower equipment placement.
    podium_top = rng.randint(3, min(5, h - 3))
    podium_depth = rng.randint(2, min(3, h - podium_top - 1))
    if form == TOWER:
        upper_width = rng.randint(3, min(5, w - 2))
        upper_x = rng.choice((0, 1, w - upper_width - 1, w - upper_width))
    else:
        inset = rng.randint(1, (w - 3) // 2)
        upper_width, upper_x = w - 2 * inset, inset
    return [
        Volume(0, w, podium_top, podium_depth, h),
        Volume(upper_x, upper_width, 0, rng.randint(2, min(3, podium_top - 1)), podium_top + 1),
    ]


def skybridge(w: int, h: int, rng: Random) -> list[Volume]:
    left = rng.randint(3, min(5, w - 5))
    right = rng.randint(3, min(5, w - left - 2))
    depth = min(4, h - 4)
    # The elevated concourse joins the two wings above a clear passage.
    return [
        Volume(0, w, 0, depth, depth + 1),
        Volume(0, left, depth - 1, 2, h),
        Volume(w - right, right, depth - 1, 2 + rng.randrange(2), h),
    ]


def footprints(theme: Theme, rng: Random) -> list[tuple[str, int, int]]:
    # Keep the full width/height range and two instances of each silhouette,
    # then add four footprints with massing suited to the pack's use.
    samples = [
        (NARROW, 4, 5), (NARROW, 5, rng.randint(6, 8)),
        (WIDE, 8, rng.randint(5, 6)), (WIDE, 12, 6),
        (LEFT, 7, 6), (LEFT, 10, rng.randint(7, 9)),
        (RIGHT, 8, 7), (RIGHT, 11, rng.randint(8, 10)),
        (COURT, 8, rng.randint(6, 8)), (COURT, 12, 9),
        (TOWER, 6, rng.randint(7, 9)), (TOWER, 9, 10),
        (SETBACK, 7, 7), (SETBACK, 11, rng.randint(8, 10)),
        (TWIN, 6, 6), (TWIN, 10, 8),
    ]
    bounds = {
        NARROW: (4, 6, 5), WIDE: (8, 12, 5), LEFT: (7, 12, 6), RIGHT: (7, 12, 6),
        COURT: (8, 12, 6), TOWER: (6, 12, 7), SETBACK: (7, 12, 7), TWIN: (6, 12, 5),
    }
    for form in theme.favorite_forms * 2:
        min_w, max_w, min_h = bounds[form]
        extra = (form, rng.randint(min_w, max_w), rng.randint(min_h, 10))
        while extra in samples:
            extra = (form, rng.randint(min_w, max_w), rng.randint(min_h, 10))
        samples.append(extra)
    return samples


class Blueprint:
    """Track visible surfaces and reserve complete part footprints on them."""

    def __init__(self, library: CityPartLibrary, prefix: str, width: int, height: int) -> None:
        self.library = library
        self.prefix = prefix
        self.width = width
        self.height = height
        self.structure: list[Stamp] = []
        self.details: list[Stamp] = []
        self.surfaces: dict[Cell, tuple[int, str, bool]] = {}
        self.reserved: set[Cell] = set()

    def part_size(self, part: str) -> tuple[int, int]:
        rows = self.library.part_cells[part]
        return len(rows[0]), len(rows)

    def structural(self, stamp: Stamp, volume: int, surface: str) -> None:
        self.structure.append(stamp)
        for tile in _expand_macro(stamp):
            part = tile["part"]
            role = self.library.part_roles[part]
            if not role.startswith(surface) or self.part_size(part) != (1, 1):
                raise ValueError(f"Unexpected {surface} part {part}: {role}")
            x, y = tile["x"], tile["y"]
            if not (0 <= x < self.width and 0 <= y < self.height):
                raise ValueError(f"{part}: structural cell ({x}, {y}) outside blueprint")
            cell = self.library.part_cells[part][0][0]
            if cell is None:
                raise ValueError(f"Empty structural part {part}")
            self.surfaces[x, y] = (volume, surface, cell[1])

    def shell(self, i: int, volume: Volume, walls: list[str], plinth: bool, phase: int) -> None:
        deck = self.prefix + "deck_"
        centers = [deck + "cA", deck + "cB"]
        self.structural({
            "macro": "deck_9slice", "x": volume.x, "y": volume.top,
            "w": volume.width, "h": volume.depth,
            "center": centers[::phase], "w_edge": deck + "w", "e_edge": deck + "e",
            **{key: deck + key for key in ("nw", "n", "ne", "sw", "s", "se")},
        }, i, "deck")
        for y, wall in zip(range(volume.eave, volume.bottom), walls, strict=True):
            family = self.prefix + f"wall_{wall}_"
            if plinth and y == volume.bottom - 1:
                left, right, mids = "gf_l", "gf_r", ["gf_m"]
            else:
                left, right, mids = "l", "r", ["mA", "mB"][::phase]
            self.structural({
                "macro": "wall_span", "x": volume.x, "y": y, "w": volume.width,
                "left": family + left, "right": family + right, "mids": [family + m for m in mids],
            }, i, "wall")

    def place(self, role: str, part: str, x: int, y: int, volume: int) -> bool:
        if self.library.part_roles[part] != role:
            raise ValueError(f"{part}: expected a {role} part")
        w, h = self.part_size(part)
        surface = "deck" if role == "prop" else "wall"
        cells = {(cx, cy) for cy in range(y, y + h) for cx in range(x, x + w)}
        if cells & self.reserved or any(self.surfaces.get(cell) != (volume, surface, True) for cell in cells):
            return False
        self.reserved.update(cells)
        self.details.append({"part": part, "x": x, "y": y})
        return True


def add_door(
    plan: Blueprint, volume: Volume, i: int, target: float, parts: list[str],
) -> Stamp | None:
    for part in parts:
        w, h = plan.part_size(part)
        # Keep the outside jamb/plinth and room for adjacent entrances.
        options = range(volume.x + 1, volume.x + volume.width - w)
        for x in sorted(options, key=lambda x: abs(x + w / 2 - target)):
            y = plan.height - h
            if plan.place("door", part, x, y, i):
                return {"x": x, "y": y, "w": w, "h": h}
    return None


def dress(
    plan: Blueprint, volumes: list[Volume], theme: Theme, variant: int, rng: Random,
) -> list[Stamp]:
    stem = plan.prefix
    preferred_door = stem + "door_" + theme.door
    small_door, = [
        part for part, role in plan.library.part_roles.items()
        if role == "door" and plan.part_size(part) == (1, 1)
    ]
    ground = [i for i, volume in enumerate(volumes) if volume.bottom == plan.height]
    primary = ground[variant % len(ground)]
    facade = volumes[primary]
    two_doors = len(ground) == 2 or (facade.width >= 8 and variant % 3 == 1)
    center = facade.x + facade.width * (0.34 if two_doors and len(ground) == 1 else 0.5)
    entrances = []
    door = add_door(plan, facade, primary, center, [preferred_door, small_door])
    if door is None:
        raise ValueError(f"No ground entrance fits {theme.slug} variant {variant}")
    entrances.append(door)
    if two_doors:
        secondary = next((i for i in ground if i != primary), primary)
        wing = volumes[secondary]
        second_center = wing.x + wing.width * (0.73 if secondary == primary else 0.5)
        other = add_door(plan, wing, secondary, second_center, [small_door])
        if other is None:
            raise ValueError(f"No second ground entrance fits {theme.slug} variant {variant}")
        entrances.append(other)

    sign = stem + "sign_" + theme.sign
    awning = stem + "awning_" + theme.awning
    door_center = door["x"] + door["w"] / 2
    sw, sh = plan.part_size(sign)
    aw, _ = plan.part_size(awning)
    sign_x = round(door_center - sw / 2)
    awning_x = round(door_center - aw / 2)
    awning_y = door["y"] - 1
    canopy = variant % 4 != 2 and plan.place("awning", awning, awning_x, awning_y, primary)
    # Prefer a fascia above the entrance, or a blade sign beside the door
    # when a tall portal/canopy leaves no spare rows above it.
    for x, y in (
        (sign_x, door["y"] - sh - canopy),
        (door["x"] + door["w"], plan.height - sh - 1),
        (door["x"] - sw, plan.height - sh - 1),
        (sign_x, facade.eave),
    ):
        if plan.place("sign", sign, x, y, primary):
            break

    windows = [stem + "win_" + name for name in theme.windows.split()]
    for i, volume in enumerate(volumes):
        levels = range(volume.eave, volume.bottom)
        for floor, y in enumerate(levels):
            if y == plan.height - 1 and len(levels) > 1:
                continue
            if len(levels) >= 4 and variant % 3 == 1 and floor == len(levels) - 2:
                continue  # Blank belt between the lower facade and upper windows.
            # Upper bays line up in columns. Accent windows alternate with
            # the main glazing; many workshop floors use a sparser rhythm.
            pitch = 3 if plan.part_size(windows[0])[0] == 2 or variant % 4 == 3 else 2
            offset = min(variant % 2, max(0, volume.width - 4))
            for bay, x in enumerate(range(volume.x + 1 + offset, volume.x + volume.width - 1, pitch)):
                for part in windows[::(-1 if (bay + i + variant) % 4 == 3 else 1)]:
                    w, _ = plan.part_size(part)
                    if x + w < volume.x + volume.width and plan.place("window", part, x, y, i):
                        break

    props = [stem + "prop_" + name for name in theme.props.split()]
    roof_order = sorted(range(len(volumes)), key=lambda i: volumes[i].top)
    for i in roof_order:
        volume = volumes[i]
        # The silhouette itself supplies visual relief on compact secondary
        # wings. Larger decks get an offset service unit or a roof landmark.
        if i != roof_order[0] and volume.width < 5:
            continue
        candidates_for_roof = props[::(-1 if rng.randrange(4) == 0 else 1)]
        fallback = stem + "prop_" + COMPACT_ROOF_PROP[stem]
        if i == roof_order[0] and fallback not in candidates_for_roof:
            candidates_for_roof.append(fallback)
        for part in candidates_for_roof:
            w, h = plan.part_size(part)
            target = volume.x + volume.width * rng.choice((0.28, 0.5, 0.72))
            candidates = sorted(
                ((x, y) for y in range(volume.top, volume.eave - h + 1)
                 for x in range(volume.x + 1, volume.x + volume.width - w)),
                key=lambda pos: (abs(pos[0] + w / 2 - target), abs(pos[1] + h / 2 - (volume.top + volume.depth / 2))),
            )
            if any(plan.place("prop", part, x, y, i) for x, y in candidates):
                break
    if not any(plan.library.part_roles[stamp["part"]] == "prop" for stamp in plan.details):
        raise ValueError(f"No grounded roof equipment fits {theme.slug} variant {variant}")
    return sorted(entrances, key=lambda event: event["x"])


def recipes(
    library: CityPartLibrary, prefix: str, materials: tuple[str, str], theme: Theme, code: int,
) -> list[Stamp]:
    rng = Random(code)
    alternate, = set(materials) - {theme.wall}
    results = []
    for index, (form, w, h) in enumerate(footprints(theme, rng), 1):
        bridge = theme.slug == "monorail_skybridge" and form == COURT
        volumes = skybridge(w, h, rng) if bridge else massing(form, w, h, rng)
        plan = Blueprint(library, prefix, w, h)
        for i, volume in enumerate(volumes):
            rows = volume.bottom - volume.eave
            body = alternate if (index + i) % 4 == 0 else theme.wall
            if bridge and i == 0:
                body = "concourse"
            walls = [body] * rows
            if rows > 1 and (index + code) % 3 != 0:
                walls[-1] = alternate if body == theme.wall else theme.wall
            plinth = volume.bottom >= h - 2 and not (bridge and i == 0)
            plan.shell(i, volume, walls, plinth, rng.choice((1, -1)))
        door_events = dress(plan, volumes, theme, index, rng)
        form_en, form_ko = FORM_NAMES[form]
        results.append({
            "id": f"c{code:03d}-{index:02d}",
            "nameEn": f"{theme.en} · {form_en} {index:02d}",
            "nameKo": f"{theme.ko} · {form_ko} {index:02d}",
            "category": "industrial" if theme.interior in ("factory", "warehouse", "workshop") else (
                "residential" if theme.interior == "house" else (
                    "civic" if theme.interior in ("shrine", "dojo", "station", "security") else "commercial"
                )
            ),
            "interior": theme.interior,
            "topology": form,
            "width": w,
            "height": h,
            "doorEvents": door_events,
            "stamps": plan.structure + plan.details,
            "tags": [theme.slug, form, *(["skybridge"] if bridge else [])],
        })
    return results


def main() -> None:
    code = 26
    ids: set[str] = set()
    image_hashes: set[bytes] = set()
    for district, (prefix, materials, themes) in PACKS.items():
        library = CityPartLibrary(CITY, [district])
        for theme in themes:
            pack_code = f"c{code:03d}"
            pack_id = f"{pack_code}_{theme.slug}"
            buildings = recipes(library, prefix, materials, theme, code)
            manifest = build_city_pack(CITY, pack_id, pack_code, district, theme.ko, buildings)
            for building in manifest["buildings"]:
                bid = building["id"]
                with Image.open(REPO / building["assembledPng"]) as image:
                    digest = sha256(image.tobytes()).digest()
                if bid in ids or digest in image_hashes:
                    raise ValueError(f"{pack_id}: duplicate building ID or rendered pixels for {bid}")
                if building["pixelDiff"] != 0 or building["dualCells"] == 0:
                    raise ValueError(f"{pack_id}: {bid} must use both layers with zero pixel difference")
                ids.add(bid)
                image_hashes.add(digest)
            forms = {building["topology"] for building in buildings}
            print(f"{pack_id}: {manifest['count']} buildings, {len(forms)} silhouettes", flush=True)
            code += 1
    if code != 51 or len(ids) != 500:
        raise ValueError(f"Expected packs c026–c050 with 500 buildings; built {len(ids)}")
    print(f"Verified {len(ids)} unique building IDs and rendered sprites across {code - 26} packs.")


if __name__ == "__main__":
    main()
