"""Compile Steampunk City packs s001–s025 from the indexed district parts."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from random import Random

from PIL import Image

from building_gen.assemble import _expand_macro
from building_gen.city_bgen_lib import CityPartLibrary, build_city_pack
from building_gen.modern2000_lib import REPO

CITY = "steampunk_city"
NARROW = "single_narrow"
WIDE = "wide_storefront"
LEFT = "stepped_L_left"
RIGHT = "stepped_L_right"
COURT = "twin_wing_courtyard"
TOWER = "asymmetric_tower"
SETBACK = "setback_penthouse"
ROW = "rowhouse_twin"


@dataclass(frozen=True)
class District:
    name: str
    prefix: str
    roof: str
    walls: tuple[str, str]
    # Each set follows the order used by the theme profiles below.
    doors: tuple[str, ...]
    windows: tuple[str, ...]
    accents: tuple[str, ...]
    equipment: tuple[str, ...]


TOWN = District(
    "victorian_town", "sp_vt_", "slate", ("brick", "stone"),
    ("townhouse_1x2", "tavern_2x2", "shop_2x1", "iron_1x1"),
    ("arch_brass", "arch_lit", "bay_2x1", "balcony", "rose"),
    ("awning_iron_2x1", "awning_cloth_2x1", "sign_brass_2x1",
     "sign_gaslamp_1x2", "sign_clockgear_1x1"),
    ("chimney_brick", "dormer_1x1", "skylight_2x1", "cupola_1x2"),
)
BOILER = District(
    "boiler_industrial", "sp_bi_", "iron", ("iron", "sootbrick"),
    ("furnace_1x2", "foundry_2x2", "shutter_2x1", "bulkhead_1x1"),
    ("factory", "furnace_lit", "clerestory_2x1", "louver", "sightglass"),
    ("awning_verdigris_2x1", "awning_ironhood_2x1", "sign_gears_2x1",
     "sign_gauges_1x1", "sign_cagelamp_1x1"),
    ("smokestack_1x2", "steampipes_2x1", "gauge_unit_1x1", "verdigris_monitor_2x1"),
)
DOCK = District(
    "airship_dock", "sp_ad_", "hangar", ("timber", "truss"),
    ("crew_1x2", "hangar_2x2", "cargo_2x1", "hatch_1x1"),
    ("porthole", "porthole_lit", "obs_2x1", "truss_arch", "loft"),
    ("awning_dock_2x1", "awning_gantry_2x1", "sign_berth_2x1",
     "sign_signal_1x2", "sign_lantern_1x1"),
    ("mooring_1x2", "windvane_1x2", "winch_2x1", "beacon_dome_1x1"),
)


@dataclass(frozen=True)
class Theme:
    slug: str
    names_en: tuple[str, str]
    names_ko: tuple[str, str]
    category: str
    interiors: tuple[str, str]
    focus: str
    wall: int
    # Main door, upstairs window, ground-floor window, facade accent, roof equipment.
    fittings: tuple[int, int, int, int, int]


THEMES = (
    (TOWN, (
        Theme("gaslamp_inns", ("Gaslamp Tavern", "Coaching Inn"), ("가스등 선술집", "역마차 여관"),
              "commercial", ("tavern", "inn"), COURT, 0, (1, 1, 2, 3, 0)),
        Theme("apothecaries_clockmakers", ("Apothecary", "Clockmaker Boutique"), ("약방", "시계 공방"),
              "commercial", ("shop", "workshop"), NARROW, 0, (2, 0, 2, 4, 2)),
        Theme("brick_terraced_rows", ("Brick Rowhouse", "Terraced Residence"), ("벽돌 연립주택", "테라스 주택"),
              "residential", ("house", "house"), ROW, 0, (0, 0, 1, 3, 0)),
        Theme("gear_shops_bakeries", ("Brass Gear Shop", "Street Bakery"), ("놋쇠 톱니 상점", "거리 빵집"),
              "commercial", ("shop", "bakery"), WIDE, 0, (2, 1, 2, 1, 0)),
        Theme("stone_townhalls_banks", ("Stone Town Hall", "Savings Bank"), ("석조 시청", "저축은행"),
              "civic", ("office", "office"), SETBACK, 1, (1, 4, 0, 2, 3)),
        Theme("tailor_book_arcades", ("Tailor Arcade", "Bookshop Arcade"), ("재단소 아케이드", "서점 아케이드"),
              "commercial", ("shop", "shop"), WIDE, 1, (2, 0, 2, 0, 2)),
        Theme("boarding_houses", ("Boarding House", "Lodging House"), ("하숙집", "숙박관"),
              "residential", ("house", "inn"), LEFT, 0, (0, 3, 1, 3, 1)),
        Theme("corner_tea_parlors", ("Corner Tea Parlor", "Tea Salon"), ("모퉁이 찻집", "다실"),
              "commercial", ("cafe", "cafe"), RIGHT, 1, (2, 4, 2, 1, 2)),
        Theme("twin_townhouse_blocks", ("Twin Townhouse", "Paired Terrace House"), ("쌍연립 저택", "맞벽 테라스 저택"),
              "residential", ("house", "house"), ROW, 1, (0, 3, 0, 3, 1)),
    )),
    (BOILER, (
        Theme("boiler_powerhouses", ("Steam Powerhouse", "District Boiler Hall"), ("증기 발전소", "구역 보일러실"),
              "industrial", ("boiler_room", "boiler_room"), WIDE, 1, (1, 1, 2, 2, 0)),
        Theme("riveted_engine_works", ("Riveted Engine Works", "Drive Trial Hall"), ("리벳 기관 공장", "구동 시험장"),
              "industrial", ("engine_room", "workshop"), RIGHT, 0, (1, 2, 0, 1, 1)),
        Theme("turbine_factories", ("Soot-Brick Turbine Works", "Rotor Mill"), ("검댕 벽돌 터빈 공장", "회전자 공장"),
              "industrial", ("engine_room", "engine_room"), COURT, 1, (2, 3, 1, 2, 3)),
        Theme("pressure_pump_stations", ("Pressure Valve Station", "Steam Pump House"), ("압력 밸브 기지", "증기 펌프장"),
              "industrial", ("engine_room", "engine_room"), TOWER, 0, (0, 4, 3, 3, 2)),
        Theme("automaton_assembly_halls", ("Automaton Assembly Hall", "Chassis Workshop"), ("자동인형 조립장", "골격 공방"),
              "industrial", ("workshop", "workshop"), SETBACK, 0, (1, 2, 0, 0, 3)),
        Theme("brass_foundry_annexes", ("Brass Foundry Annex", "Casting Shop"), ("놋쇠 주조 별관", "주물 공방"),
              "industrial", ("workshop", "workshop"), LEFT, 1, (1, 1, 4, 4, 1)),
        Theme("smokestack_furnaces", ("Smokestack Furnace Block", "Retort House"), ("굴뚝 용광로 동", "건류로 동"),
              "industrial", ("boiler_room", "boiler_room"), TOWER, 1, (0, 1, 3, 1, 0)),
        Theme("pipe_deck_workshops", ("Pipe-Deck Workshop", "Manifold Shop"), ("배관 갑판 공방", "분배관 공방"),
              "industrial", ("workshop", "workshop"), ROW, 0, (2, 4, 0, 3, 1)),
    )),
    (DOCK, (
        Theme("zeppelin_timber_hangars", ("Zeppelin Timber Hangar", "Envelope Hangar"), ("목조 비행선 격납고", "기낭 격납고"),
              "industrial", ("warehouse", "warehouse"), WIDE, 0, (1, 3, 4, 2, 0)),
        Theme("mooring_terminal_towers", ("Mooring Mast Terminal", "Mast Control Tower"), ("계류탑 터미널", "계류 관제탑"),
              "transport", ("office", "office"), TOWER, 1, (0, 2, 1, 3, 0)),
        Theme("passenger_ticket_halls", ("Skyport Ticket Hall", "Passenger Pavilion"), ("비행장 매표소", "여객 대합실"),
              "transport", ("office", "office"), COURT, 0, (1, 2, 3, 0, 3)),
        Theme("cargo_winch_warehouses", ("Cargo Winch Warehouse", "Freight Shed"), ("하역 윈치 창고", "화물 보관소"),
              "industrial", ("warehouse", "warehouse"), LEFT, 0, (2, 0, 4, 1, 2)),
        Theme("navigator_offices", ("Navigator Office", "Chart Room"), ("항법사 사무소", "항로 지도실"),
              "commercial", ("office", "office"), SETBACK, 0, (0, 2, 0, 4, 1)),
        Theme("truss_repair_bays", ("Truss-Wall Repair Bay", "Engine Service Shed"), ("골조벽 수리동", "기관 정비고"),
              "industrial", ("workshop", "workshop"), RIGHT, 1, (1, 3, 0, 1, 2)),
        Theme("dock_signal_stations", ("Dockside Signal Station", "Beacon House"), ("부두 신호소", "신호등 관측소"),
              "transport", ("office", "office"), TOWER, 1, (0, 1, 2, 3, 3)),
        Theme("double_berth_depots", ("Double-Berth Skyport Depot", "Twin Mooring Shed"), ("복식 선석 창고", "쌍계류 보관소"),
              "industrial", ("warehouse", "warehouse"), ROW, 1, (1, 4, 3, 2, 0)),
    )),
)

QUARTERS = (
    ("Lamplight", "등불길"), ("Coppergate", "구리문"), ("Brassbridge", "놋쇠교"),
    ("Cinder Lane", "잿골목"), ("Foundry Square", "주물 광장"), ("West Viaduct", "서쪽 고가교"),
    ("Fogbank", "안개 둑"), ("North Quay", "북부 선착장"), ("High Street", "큰길"),
    ("Iron Market", "무쇠 시장"),
)


@dataclass(frozen=True)
class Volume:
    x: int
    y: int
    width: int
    front: int  # Exclusive south edge.
    roof: int

    @property
    def eave(self) -> int:
        return self.y + self.roof


# Two sites per shape, then four additional sites for the featured shape.
SITES = {
    NARROW: ((4, 5), (5, 8), (4, 6), (5, 7), (6, 8), (5, 10)),
    WIDE: ((6, 5), (12, 7), (7, 6), (8, 7), (10, 8), (11, 6)),
    LEFT: ((7, 7), (9, 8), (8, 6), (10, 8), (11, 9), (12, 10)),
    RIGHT: ((8, 7), (11, 9), (7, 6), (9, 9), (10, 8), (12, 10)),
    COURT: ((10, 8), (12, 10), (9, 7), (10, 9), (11, 8), (12, 9)),
    TOWER: ((8, 9), (10, 10), (7, 8), (9, 9), (11, 10), (12, 9)),
    SETBACK: ((7, 7), (9, 9), (6, 7), (8, 8), (10, 9), (12, 10)),
    ROW: ((8, 6), (11, 7), (7, 5), (9, 8), (10, 7), (12, 9)),
}


def plan_volumes(shape: str, w: int, h: int, rng: Random) -> list[Volume]:
    """Draw from rear to front so foreground eaves occlude the rear walls."""
    depth = rng.randint(2, 3)
    if shape in (NARROW, WIDE):
        return [Volume(0, 0, w, h, depth)]
    if shape in (LEFT, RIGHT, TOWER):
        wing = rng.randint(3, min(5, w - 3))
        front_left = shape == LEFT or (shape == TOWER and rng.randrange(2) == 0)
        if shape == TOWER:
            # A full-height tower rises above an adjacent low hall.
            low_x, tower_x = (0, w - wing) if front_left else (wing - 1, 0)
            return [Volume(tower_x, 0, wing, h, depth),
                    Volume(low_x, rng.randint(2, h - 5), w - wing + 1, h, rng.randint(2, 3))]
        inset = rng.randint(1, min(2, h - depth - 2))
        main_width = w - wing + 1
        main_x, wing_x = (wing - 1, 0) if front_left else (0, w - wing)
        return [Volume(main_x, 0, main_width, h - inset, depth),
                Volume(wing_x, rng.randint(1, 2), wing, h, rng.randint(2, 3))]
    if shape == COURT:
        # Both wings project to street level around a visibly open court.
        left = rng.randint(3, min(4, w - 6))
        right = rng.randint(3, min(4, w - left - 2))
        recess = rng.randint(2, 3)
        return [Volume(1, 0, w - 2, h - recess, depth),
                Volume(0, rng.randint(1, 2), left, h, rng.randint(2, 3)),
                Volume(w - right, rng.randint(1, 3), right, h, rng.randint(2, 3))]
    if shape == SETBACK:
        upper_width = rng.randint(3, w - 2)
        upper_x = rng.randint(1, w - upper_width - 1)
        podium_y = h - rng.randint(4, min(5, h - 3))
        return [Volume(upper_x, 0, upper_width, podium_y + 1, min(depth, podium_y - 1)),
                Volume(0, podium_y, w, h, 2)]
    if shape == ROW:
        # The two adjoining houses keep separate party-wall edges and doors.
        split = rng.randint(3, w - 3)
        roof_step = rng.randint(0, 1)
        return [Volume(0, 0, split, h, depth),
                Volume(split, roof_step, w - split, h, 2 if not roof_step else depth)]
    raise ValueError(f"Unknown shape {shape}")


def span(macro: str, volume: Volume, y: int, stem: str, mids: tuple[str, ...]) -> dict:
    return {"macro": macro, "x": volume.x, "y": y, "w": volume.width, "leftW": 1, "rightW": 1,
            "left": stem + "_l", "right": stem + "_r", "mids": [stem + "_" + mid for mid in mids]}


def structure(district: District, volume: Volume, wall: str, base: str, phase: int) -> list[dict]:
    prefix = district.prefix
    if district == BOILER:
        deck = prefix + "deck_iron_"
        stamps = [{
            "macro": "deck_9slice", "x": volume.x, "y": volume.y, "w": volume.width, "h": volume.roof,
            **{edge: deck + edge for edge in ("nw", "n", "ne", "sw", "s", "se")},
            "w_edge": deck + "w", "e_edge": deck + "e", "center": [deck + "cA", deck + "cB"],
        }]
    else:
        stamps = []
        for i in range(volume.roof):
            row = "ridge" if i == 0 else "eave" if i == volume.roof - 1 else "slope"
            mids = ("mA", "mB") if row == "slope" else ("m",)
            stamps.append(span("ridge_span", volume, volume.y + i, prefix + "roof_" + district.roof + "_" + row, mids))
    for y in range(volume.eave, volume.front):
        if y == volume.front - 1:
            stamps.append(span("wall_span", volume, y, prefix + "wall_" + base + "_gf", ("m",)))
        else:
            mids = ("mA", "mB") if (y + phase) % 2 else ("mB", "mA")
            stamps.append(span("wall_span", volume, y, prefix + "wall_" + wall, mids))
    return stamps


def make_building(
    district: District, theme: Theme, library: CityPartLibrary, code: str, index: int,
    shape: str, w: int, h: int, volumes: list[Volume], rng: Random,
) -> dict:
    p = district.prefix
    door_type, upper_win, lower_win, accent_type, kit_type = theme.fittings
    variant = index % 2
    stamps: list[dict] = []
    visible: dict[tuple[int, int], tuple[int, str]] = {}
    occupied: set[tuple[int, int]] = set()
    doors = []
    materials = []
    floors = []

    for i, volume in enumerate(volumes):
        wall_idx = theme.wall if (i + index // 2) % 4 != 3 else 1 - theme.wall
        base_idx = (1 - wall_idx) if (index + i) % 3 != 0 else wall_idx
        wall, base = district.walls[wall_idx], district.walls[base_idx]
        materials.append({"upper": wall, "ground": base})
        floors.append((volume.front - volume.eave + 1) // 2)
        shell = structure(district, volume, wall, base, index + i)
        stamps.extend(shell)
        for macro in shell:
            for cell in _expand_macro(macro):
                pid = cell["part"]
                assert library.part_roles[pid] == "structural", pid
                visible[cell["x"], cell["y"]] = (i, pid)

    def size(pid: str) -> tuple[int, int]:
        image = library.part_images[pid]
        return image.width // 16, image.height // 16

    def interior_columns(volume: Volume, pid: str) -> range:
        pw, _ = size(pid)
        return range(volume.x + 1, volume.x + volume.width - pw)

    def footprint(pid: str, x: int, y: int) -> set[tuple[int, int]]:
        pw, ph = size(pid)
        return {(cx, cy) for cx in range(x, x + pw) for cy in range(y, y + ph)}

    def available(pid: str, x: int, y: int, owner: int, *, roof: bool = False) -> bool:
        for point in footprint(pid, x, y):
            if point in occupied or point not in visible:
                return False
            i, base = visible[point]
            if i != owner or (point[1] < volumes[i].eave) != roof:
                return False
            if roof and not library.part_cells[base][0][0][1]:
                return False
        return True

    def add(pid: str, x: int, y: int, role: str) -> None:
        assert library.part_roles[pid] == role, pid
        occupied.update(footprint(pid, x, y))
        stamps.append({"part": pid, "x": x, "y": y})

    def entrance(owner: int, preferred: int, target: float, *, avoid_x: int | None = None) -> int | None:
        volume = volumes[owner]
        for kind in dict.fromkeys((preferred, 0, 3)):
            pid = p + "door_" + district.doors[kind]
            pw, ph = size(pid)
            y = h - ph
            columns = sorted(interior_columns(volume, pid), key=lambda x: abs(x + (pw - 1) / 2 - target))
            for x in columns:
                if avoid_x is not None and abs(x - avoid_x) < 3:
                    continue
                if available(pid, x, y, owner):
                    add(pid, x, y, "door_cavity")
                    doors.append({"x": x, "y": y, "w": pw, "h": ph})
                    return x
        return None

    street_fronts = [i for i, volume in enumerate(volumes) if volume.front == h]
    main = street_fronts[-1] if variant or shape == TOWER else street_fronts[0]
    front = volumes[main]
    center = front.x + (front.width - 1) / 2
    preferred = door_type
    if variant and door_type == 1 and theme.slug != "double_berth_depots":
        preferred = 2
    entrance_x = entrance(main, preferred, center + rng.choice((-0.5, 0, 0.5)))
    assert entrance_x is not None, (code, index, "main entrance")
    main_door = doors[0]

    for other in street_fronts:
        if other == main:
            continue
        if shape == TOWER and index % 3 == 0:
            continue
        volume = volumes[other]
        annex_door = 1 if theme.slug == "double_berth_depots" and volume.width >= 4 else 0
        annex_x = entrance(other, annex_door, volume.x + (volume.width - 1) / 2)
        assert annex_x is not None, (code, index, "annex entrance")
    if len(street_fronts) == 1 and front.width >= 8 and index % 3 == 0:
        end = front.x if entrance_x > center else front.x + front.width - 1
        entrance(main, 3, end, avoid_x=entrance_x)

    # Keep lintels clear of doors and give blade signs a wall of their own.
    accent = p + district.accents[accent_type]
    aw, ah = size(accent)
    y = main_door["y"] - ah
    if ah == 2:
        y = max(y, front.eave)
        columns = (front.x, front.x + front.width - 1)
    else:
        columns = sorted(interior_columns(front, accent), key=lambda x: abs(x - entrance_x))
    for x in columns:
        if available(accent, x, y, main):
            add(accent, x, y, "prop_addon")
            break

    for i, volume in enumerate(volumes):
        # Alternate rows leave a continuous strip above each story of windows.
        rows = list(range(volume.front - 1, volume.eave - 1, -2))
        for floor, y in enumerate(rows):
            kind = lower_win if floor == 0 else upper_win
            if i != main and (floor + index) % 3 == 0:
                kind = (0, 3, 4)[index % 3]
            pid = p + "win_" + district.windows[kind]
            if not interior_columns(volume, pid):
                pid = p + "win_" + district.windows[kind % 2]
            pw, _ = size(pid)
            spacing = max(pw + 1, 2 + (volume.width >= 9 and index % 3 == 0))
            columns = interior_columns(volume, pid)
            count = 1 + (len(columns) - 1) // spacing
            margin = len(columns) - 1 - (count - 1) * spacing
            phase = (margin + variant) // 2
            for x in columns[phase::spacing]:
                if available(pid, x, y, i):
                    add(pid, x, y, "window")
    fitted = 0
    for i, volume in enumerate(volumes):
        if fitted and i != main and index % 3 == 1:
            continue
        preference = list(district.equipment)
        rng.shuffle(preference)
        signature = district.equipment[kit_type]
        preference.remove(signature)
        if (i == main or (shape == TOWER and i == 0)) and index % 4 != 3:
            preference.insert(0, signature)
        else:
            preference.append(signature)
        for equipment in preference:
            pid = p + "prop_" + equipment
            spots = [(x, y) for y in range(volume.y, volume.eave)
                     for x in interior_columns(volume, pid) if available(pid, x, y, i, roof=True)]
            if spots:
                x, y = rng.choice(spots)
                add(pid, x, y, "prop_addon")
                fitted += 1
                break
    assert fitted, (code, index, "no supported rooftop equipment")

    quarter_en, quarter_ko = QUARTERS[index // 2]
    name_en, name_ko = theme.names_en[variant], theme.names_ko[variant]
    return {
        "id": f"sp-bgen-{code}-{index + 1:02d}",
        "nameEn": f"{quarter_en} {name_en}", "nameKo": f"{quarter_ko} {name_ko}",
        "category": theme.category, "interior": theme.interiors[variant],
        "width": w, "height": h, "topology": shape, "floors": max(floors), "massFloors": floors,
        "roofDepths": [volume.roof for volume in volumes], "wallMixes": materials,
        "doorEvents": sorted(doors, key=lambda door: door["x"]), "stamps": stamps,
        "tags": [theme.slug, shape, name_en.lower(), name_ko, f"floors:{max(floors)}"],
    }


def pack_recipes(district: District, theme: Theme, library: CityPartLibrary, number: int) -> list[dict]:
    rng = Random(20261208 + number)
    sites = [(shape, w, h) for shape, sizes in SITES.items() for w, h in sizes[:2]]
    sites.extend((theme.focus, w, h) for w, h in SITES[theme.focus][2:])
    rng.shuffle(sites)
    recipes = []
    for index, (shape, w, h) in enumerate(sites):
        code = f"s{number:03d}"
        volumes = plan_volumes(shape, w, h, rng)
        recipes.append(make_building(district, theme, library, code, index, shape, w, h, volumes, rng))
    assert {entry["topology"] for entry in recipes} == set(SITES)
    assert {entry["width"] for entry in recipes} == set(range(4, 13))
    assert {entry["height"] for entry in recipes} == set(range(5, 11))
    assert {len(entry["doorEvents"]) for entry in recipes} == {1, 2}
    assert len({entry["floors"] for entry in recipes}) >= 3
    assert {depth for entry in recipes for depth in entry["roofDepths"]} == {2, 3}
    return recipes


def main() -> None:
    ids: set[str] = set()
    digests: dict[str, str] = {}
    counts: Counter[str] = Counter()
    number = 0
    for district, themes in THEMES:
        library = CityPartLibrary(CITY, [district.name])
        assert len(library.part_images) == 42
        for theme in themes:
            number += 1
            code = f"s{number:03d}"
            pack_id = f"{code}_{theme.slug}"
            manifest = build_city_pack(
                CITY, pack_id, code, district.name, " · ".join(theme.names_ko),
                pack_recipes(district, theme, library, number),
            )
            for entry in manifest["buildings"]:
                bid = entry["id"]
                assert bid not in ids and entry["pixelDiff"] == 0 and entry["dualCells"] > 0, bid
                with Image.open(REPO / entry["assembledPng"]) as image:
                    digest = sha256(image.width.to_bytes(2, "big") + image.tobytes()).hexdigest()
                assert digest not in digests, f"{bid} duplicates {digests.get(digest)}"
                ids.add(bid)
                digests[digest] = bid
            counts[district.name] += manifest["count"]
            print(f"{pack_id}: {manifest['count']} verified", flush=True)
    assert number == 25 and len(ids) == len(digests) == 500
    assert counts == {"victorian_town": 180, "boiler_industrial": 160, "airship_dock": 160}
    print(f"{number} packs, {len(ids)} distinct buildings: {dict(counts)}")


if __name__ == "__main__":
    main()
