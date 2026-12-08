#!/usr/bin/env python3
"""Compile Steampunk City packs s026–s050 from the three set B shared kits."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from random import Random
from typing import Any

from building_gen.city_bgen_lib import CityPartLibrary, build_city_pack
from building_gen.combinator import LayeredTileAtlas

CITY = "steampunk_city"


@dataclass(frozen=True)
class Kit:
    prefix: str
    roof: str
    walls: tuple[str, str]
    doors: tuple[str, str, str]  # 1×1, 2×1, 2×2


KITS = {
    "clockwork_guild": Kit(
        "sp_cg_", "verdigris", ("limestone", "bronze"),
        ("bronze_1x1", "guild_2x1", "guild_arch_2x2"),
    ),
    "greenhouse_estate": Kit(
        "sp_ge_", "conservatory", ("crystal", "manor"),
        ("manor_1x1", "conservatory_2x1", "conservatory_2x2"),
    ),
    "rail_foundry": Kit(
        "sp_rf_", "trainshed", ("sootbrick", "ironstone"),
        ("station_1x1", "rolling_bay_2x1", "roundhouse_2x2"),
    ),
}


@dataclass(frozen=True)
class Theme:
    slug: str
    title: str
    name_ko: str
    category: str
    interior: str
    windows: str  # Preferred bay, regular sash, and accent sash.
    trim: str
    rooftop: str
    wall: int = 0
    portal: int = 2


THEMES = {
    "clockwork_guild": (
        Theme("horology_guildhalls", "Horology Guildhalls", "시계공 조합회관", "civic", "hall",
              "oriel_2x1 lancet_arch rose_gear", "sign_frieze_2x1", "clock_spire_2x2"),
        Theme("royal_observatories", "Royal Observatories", "왕립 천문대", "civic", "observatory",
              "clockface lancet_arch rose_gear", "sign_astro_clock_1x1", "obs_dome_2x2"),
        Theme("automaton_workshops", "Automaton Workshops", "자동인형 공방", "industrial", "workshop",
              "oriel_2x1 lancet_lit rose_gear", "awning_bronze_glass_2x1", "steam_chimney_1x1", 1, 1),
        Theme("brass_exchanges", "Brass Banks and Exchanges", "황동 은행·거래소", "commercial", "bank",
              "oriel_2x1 lancet_arch clockface", "sign_frieze_2x1", "orrery_turret_1x2"),
        Theme("steam_telegraph_academies", "Steam Telegraph Academies", "증기 전신 학교", "civic", "academy",
              "rose_gear lancet_lit lancet_arch", "sign_guild_banner_1x2", "orrery_turret_1x2", 1),
        Theme("astronomical_clock_towers", "Astronomical Clock Towers", "천문 시계탑", "civic", "tower",
              "clockface lancet_lit rose_gear", "sign_astro_clock_1x1", "clock_spire_2x2", 1),
        Theme("chronometer_boutiques", "Chronometer Boutiques", "정밀시계 상점", "commercial", "shop",
              "oriel_2x1 lancet_lit clockface", "awning_verdigris_2x1", "steam_chimney_1x1", 0, 1),
        Theme("inventor_libraries", "Inventor Libraries", "발명가 도서관", "civic", "library",
              "oriel_2x1 lancet_arch lancet_lit", "sign_guild_banner_1x2", "obs_dome_2x2"),
        Theme("arched_guild_courtyards", "Grand Arched Guild Courtyards", "대아치 조합 중정", "civic", "hall",
              "rose_gear lancet_arch clockface", "sign_frieze_2x1", "orrery_turret_1x2", 1),
    ),
    "greenhouse_estate": (
        Theme("royal_conservatories", "Royal Botanical Conservatories", "왕립 식물 온실", "civic", "greenhouse",
              "oriel_bay_2x1 conservatory_arch botanical_box", "awning_crystal_fan_2x1", "lantern_cupola_2x2"),
        Theme("atrium_wintergardens", "Glass Atrium Wintergardens", "유리 아트리움 겨울정원", "civic", "greenhouse",
              "oriel_bay_2x1 conservatory_arch herbarium_lit", "sign_hanging_terrarium_1x1", "ridge_skylight_2x1"),
        Theme("crystal_manors", "Noble Crystal Manors", "귀족 수정 저택", "residential", "manor",
              "oriel_bay_2x1 manor_casement conservatory_arch", "sign_estate_crest_2x1", "oct_gazebo_1x2", 1),
        Theme("alchemical_herbariums", "Alchemical Herbariums", "연금 약초 표본관", "civic", "laboratory",
              "herbarium_lit conservatory_arch botanical_box", "sign_botanical_blade_1x2", "steam_humidifier_1x1"),
        Theme("tea_pavilions", "Victorian Tea Pavilions", "빅토리아 다과 정자", "commercial", "cafe",
              "oriel_bay_2x1 botanical_box manor_casement", "awning_trellis_vine_2x1", "oct_gazebo_1x2", 1, 1),
        Theme("iron_glass_exhibition_halls", "Iron and Glass Exhibition Halls", "철제 유리 전시관", "civic", "gallery",
              "oriel_bay_2x1 conservatory_arch manor_casement", "awning_crystal_fan_2x1", "lantern_cupola_2x2"),
        Theme("estate_carriage_houses", "Estate Carriage Houses", "저택 마차고", "industrial", "garage",
              "manor_casement botanical_box herbarium_lit", "sign_hanging_terrarium_1x1", "steam_humidifier_1x1", 1, 1),
        Theme("terraced_botanical_villas", "Terraced Botanical Villas", "계단식 식물 별장", "residential", "house",
              "oriel_bay_2x1 botanical_box conservatory_arch", "awning_trellis_vine_2x1", "ridge_skylight_2x1", 1),
    ),
    "rail_foundry": (
        Theme("locomotive_roundhouses", "Locomotive Roundhouses", "증기기관차 부채꼴 차고", "industrial", "garage",
              "tall_arch_1x2 foundry_arch iron_louver", "sign_foundry_plaque_2x1", "clerestory_vent_2x1"),
        Theme("glass_shed_terminals", "Grand Glass-Shed Rail Terminals", "대형 유리지붕 터미널", "transit", "station",
              "clerestory_2x1 foundry_arch tall_arch_1x2", "sign_station_clock_2x1", "clerestory_vent_2x1", 1),
        Theme("iron_forge_works", "Iron Foundries and Forge Works", "철 주조소·단조 공장", "industrial", "foundry",
              "tall_arch_1x2 furnace_glow iron_louver", "sign_foundry_plaque_2x1", "smokestack_1x2"),
        Theme("water_tower_freight_depots", "Water-Tower Freight Depots", "급수탑 화물 기지", "industrial", "warehouse",
              "clerestory_2x1 iron_louver foundry_arch", "awning_corrugated_2x1", "water_tower_2x2", 1, 1),
        Theme("signal_box_stations", "Signal-Box Control Stations", "철도 신호 제어소", "transit", "station",
              "clerestory_2x1 foundry_arch iron_louver", "sign_platform_clock_1x1", "turbine_vent_1x1", 1, 1),
        Theme("coal_and_engine_sheds", "Coal and Steam-Engine Sheds", "석탄·증기기관 차고", "industrial", "warehouse",
              "clerestory_2x1 iron_louver furnace_glow", "awning_corrugated_2x1", "smokestack_1x2", 0, 1),
        Theme("locomotive_assembly_bays", "Locomotive Assembly Bays", "기관차 조립동", "industrial", "workshop",
              "tall_arch_1x2 foundry_arch furnace_glow", "awning_platform_2x1", "water_tower_2x2", 1),
        Theme("brick_factories", "Industrial Brick Factories", "산업 벽돌 공장", "industrial", "factory",
              "tall_arch_1x2 furnace_glow foundry_arch", "sign_foundry_plaque_2x1", "turbine_vent_1x1"),
    ),
}


# Twenty positions per pack, with both compact street buildings and landmarks.
LOTS = (
    ("single_narrow", 4, 5, "Gate Lodge", "문지기 별관"),
    ("wide_storefront", 8, 5, "Street Hall", "가로 회관"),
    ("stepped_L_left", 7, 7, "West Annex", "서쪽 별관"),
    ("stepped_L_right", 8, 8, "East Annex", "동쪽 별관"),
    ("twin_wing_courtyard", 10, 9, "Open Court", "개방 중정"),
    ("asymmetric_tower", 9, 10, "West Tower", "서쪽 탑동"),
    ("setback_penthouse", 8, 9, "Upper Gallery", "상층 회랑"),
    ("rowhouse_twin", 6, 6, "Paired Lodges", "쌍둥이 별관"),
    ("single_narrow", 5, 7, "Tall Lodge", "고층 별관"),
    ("wide_storefront", 10, 6, "Market Front", "시장 정면동"),
    ("stepped_L_left", 9, 8, "West Arcade", "서쪽 회랑"),
    ("stepped_L_right", 7, 6, "East Exchange", "동쪽 별동"),
    ("twin_wing_courtyard", 12, 8, "Grand Court", "대중정"),
    ("asymmetric_tower", 10, 9, "East Tower", "동쪽 탑동"),
    ("setback_penthouse", 11, 10, "Upper Terrace", "상층 테라스"),
    ("rowhouse_twin", 8, 7, "Paired Chambers", "쌍둥이 회관"),
    ("wide_storefront", 12, 7, "Broad Hall", "대회관"),
    ("stepped_L_left", 10, 9, "West Pavilion", "서쪽 전각"),
    ("twin_wing_courtyard", 11, 10, "Deep Court", "깊은 중정"),
    ("asymmetric_tower", 12, 10, "Corner Tower", "모퉁이 탑동"),
)

# Reserve one lot at each target width and height; other lots can vary by pack.
FIXED_WIDTH_LOTS = {1, 3, 4, 6, 8, 9, 10, 13, 15}
FIXED_HEIGHT_LOTS = {1, 3, 4, 6, 7, 8}


@dataclass(frozen=True)
class Mass:
    x: int
    width: int
    top: int
    bottom: int
    roof_depth: int

    @property
    def eave(self) -> int:
        return self.top + self.roof_depth - 1

    @property
    def floors(self) -> int:
        return self.bottom - self.eave - 1


def massing(shape: str, w: int, h: int, rng: Random) -> tuple[list[Mass], list[int]]:
    """Return back-to-front building volumes and the south-facing entry volumes."""
    depth = rng.randint(2, min(4, h - 2))
    if shape in ("single_narrow", "wide_storefront"):
        return [Mass(0, w, 0, h, depth)], [0]
    if shape.startswith("stepped_L"):
        annex_w = rng.randint(2, w // 2 - 1)
        annex_top = rng.randint(1, h - 4)
        annex_bottom = h - rng.randint(0, min(2, h - annex_top - 3))
        annex_depth = rng.randint(2, min(3, annex_bottom - annex_top - 1))
        main_w = w - annex_w
        if shape.endswith("left"):
            return [Mass(0, main_w, 0, h, depth),
                    Mass(main_w, annex_w, annex_top, annex_bottom, annex_depth)], [0]
        return [Mass(annex_w, main_w, 0, h, depth),
                Mass(0, annex_w, annex_top, annex_bottom, annex_depth)], [0]
    if shape == "twin_wing_courtyard":
        gap = rng.randint(2, w - 6)
        left = rng.randint(3, w - gap - 3)
        recess_bottom = h - rng.randint(2, 3)
        recess_top = rng.randint(1, recess_bottom - 3)
        recess_depth = rng.randint(2, min(3, recess_bottom - recess_top - 1))
        wing_top = rng.randrange(2)
        return [
            Mass(left, gap, recess_top, recess_bottom, recess_depth),
            Mass(0, left, 0, h, depth),
            Mass(left + gap, w - left - gap, wing_top, h, rng.randint(2, 4)),
        ], [1, 2]
    if shape == "asymmetric_tower":
        tower_w = rng.randint(3, w - 5)
        left = rng.choice((2, w - tower_w - 2))
        left_top, right_top = rng.sample(range(2, h - 3), 2)
        return [
            Mass(0, left, left_top, h, rng.randint(2, min(4, h - left_top - 1))),
            Mass(left + tower_w, w - left - tower_w, right_top, h,
                 rng.randint(2, min(4, h - right_top - 1))),
            Mass(left, tower_w, 0, h, depth),
        ], [2]
    if shape == "setback_penthouse":
        upper_w = rng.randint(3, w - 3)
        x = rng.randint(1, w - upper_w - 1)
        front_top = rng.randint(3, min(5, h - 4))
        return [
            Mass(x, upper_w, 0, front_top + 1, rng.randint(2, front_top - 1)),
            Mass(0, w, front_top, h, rng.randint(2, min(4, h - front_top - 2))),
        ], [1]
    if shape == "rowhouse_twin":
        left = rng.randint(w // 2, w // 2 + 1)
        offset = rng.randint(1, 2)
        low_roof = rng.randint(2, min(3, h - offset - 1))
        return [Mass(0, left, 0, h, depth), Mass(left, w - left, offset, h, low_roof)], [0, 1]
    raise ValueError(f"Unknown silhouette {shape}")


def span(stem: str, mass: Mass, y: int, mids: tuple[str, ...]) -> dict[str, Any]:
    return {
        "macro": "wall_span", "x": mass.x, "y": y, "w": mass.width,
        "left": stem + "_l", "mids": [stem + mid for mid in mids], "right": stem + "_r",
    }


def box(x: int, y: int, w: int, h: int) -> set[tuple[int, int]]:
    return {(cx, cy) for cy in range(y, y + h) for cx in range(x, x + w)}


def dimensions(library: CityPartLibrary, pid: str, role: str) -> tuple[int, int]:
    assert library.part_roles[pid] == role, f"{pid}: expected {role}"
    image = library.part_images[pid]
    return image.width // 16, image.height // 16


def make_building(code: str, slot: int, theme: Theme, kit: Kit, library: CityPartLibrary,
                  lot: tuple[str, int, int, str, str], masses: list[Mass],
                  entries: list[int], rng: Random) -> dict[str, Any]:
    shape, w, h, name, name_ko = lot
    stamps: list[dict[str, Any]] = []
    roofs: dict[int, set[tuple[int, int]]] = {}
    facades: dict[int, set[tuple[int, int]]] = {}
    door_events: list[dict[str, int]] = []
    occupied: set[tuple[int, int]] = set()
    accent_base = rng.random() < 0.28
    staggered_sashes = rng.random() < 0.35

    for index, volume in enumerate(masses):
        # The front volume hides the lowest tile row of a setback penthouse.
        visible_bottom = masses[1].top if shape == "setback_penthouse" and index == 0 else volume.bottom
        faces = box(volume.x, volume.eave + 1, volume.width, visible_bottom - volume.eave - 1)
        facades[index] = faces
        roofs[index] = set()
        roof = kit.prefix + "roof_" + kit.roof
        stamps.append({
            **span(roof + "_ridge", volume, volume.top, ("_m",)),
            "macro": "ridge_span", "leftW": 1, "rightW": 1,
        })
        for y in range(volume.top + 1, volume.eave + 1):
            is_eave = y == volume.eave
            roof_row = span(roof + ("_eave" if is_eave else "_slope"),
                            volume, y, ("_m",) if is_eave else ("_mA", "_mB"))
            stamps.append(roof_row)
            for x in range(volume.x + 1, volume.x + volume.width - 1):
                pid = roof_row["mids"][(x - volume.x - 1) % len(roof_row["mids"])]
                if library.part_cells[pid][0][0][1]:
                    roofs[index].add((x, y))

        wall_index = (theme.wall + (index != entries[0]) + accent_base) % 2
        wall = kit.prefix + "wall_" + kit.walls[wall_index]
        base = kit.prefix + "wall_" + kit.walls[1 - wall_index]
        for y in range(volume.eave + 1, volume.bottom):
            if y == volume.bottom - 1:
                stamps.append(span(base + "_gf", volume, y, ("_m",)))
            else:
                band = base if volume.floors >= 4 and y == volume.bottom - 2 else wall
                stamps.append(span(band, volume, y, ("_mA", "_mB")))

    def place(pid: str, x: int, y: int, pw: int, ph: int,
              backing: set[tuple[int, int]]) -> bool:
        cells = box(x, y, pw, ph)
        if not cells <= backing or cells & occupied:
            return False
        stamps.append({"part": pid, "x": x, "y": y})
        occupied.update(cells)
        return True

    if len(entries) == 1 and w >= 8 and shape != "asymmetric_tower" and slot % 3 != 0:
        primary_index = entries[0]
        primary = masses[primary_index]
        if primary.width >= 6:
            entries = entries * 2
        else:
            others = [i for i, v in enumerate(masses)
                      if i != primary_index and v.bottom == h and v.width >= 3]
            entries = entries + others[:1]

    for seq, index in enumerate(entries):
        volume = masses[index]
        portal = theme.portal if seq == 0 or shape == "twin_wing_courtyard" else 0
        if shape == "single_narrow" and rng.random() < 0.42:
            portal = rng.choice((0, 1))
        if volume.floors == 1 or (volume.width < 4 and portal == 2):
            portal = min(portal, 1)
        if volume.width <= 2 or (volume.width <= 3 and portal == 1 and seq > 0):
            portal = 0
        pid = kit.prefix + "door_" + kit.doors[portal]
        pw, ph = dimensions(library, pid, "door_cavity")
        if entries.count(index) == 2:
            center = volume.x + (1 if seq == 0 else 3) * volume.width // 4
        else:
            center = volume.x + (volume.width - pw) // 2 + pw // 2
        x, y = center - pw // 2, h - ph
        assert place(pid, x, y, pw, ph, facades[index]), (code, slot, "door", pid, x, y)
        door_events.append({"x": x, "y": y, "w": pw, "h": ph})

    trim = kit.prefix + theme.trim
    tw, th = dimensions(library, trim, "prop_addon")
    primary_index = entries[0]
    primary = masses[primary_index]
    door_x = door_events[0]["x"]
    trim_x = min(primary.x + primary.width - tw, max(primary.x, door_x))
    trim_y = door_events[0]["y"] - th if theme.trim.startswith("awning_") else primary.eave + 1
    if th == 2:
        trim_x = primary.x + primary.width - tw
    if not (shape == "asymmetric_tower" and theme.slug == "astronomical_clock_towers"):
        place(trim, trim_x, trim_y, tw, th, facades[primary_index])

    bay, sash, accent = (kit.prefix + "win_" + token for token in theme.windows.split())
    for index, volume in enumerate(masses):
        first = volume.eave + 1
        shell = facades[index]
        if not shell:
            continue
        # Keep pilasters visible on the main bays. Narrow side bays take a single sash.
        inset = int(volume.width >= 4)
        inner_left = volume.x + inset
        inner_right = volume.x + volume.width - inset
        if volume.width >= 3:
            bw, bh = dimensions(library, bay, "window")
            bay_x = (inner_left + inner_right - bw) // 2
            # A pair of tall factory windows reads as a structural bay rather than a single slit.
            focal_xs = (inner_left, inner_right - 1) if bh == 2 and volume.width >= 5 else (bay_x,)
            for x in focal_xs:
                place(bay, x, first, bw, bh, shell)
        for y in range(first, volume.bottom):
            # Repeat the vertical window axes, then let a door or a large bay interrupt them.
            step = 3 if volume.width >= 8 and staggered_sashes else 2
            columns = list(range(inner_left, inner_right, step))
            if volume.width >= 5 and columns[-1] != inner_right - 1:
                columns.append(inner_right - 1)
            for x in columns:
                pid = accent if y == first and (staggered_sashes or (slot + index) % 3 == 0) else sash
                ww, wh = dimensions(library, pid, "window")
                place(pid, x, y, ww, wh, shell)

    bare_roof = kit.prefix + "prop_"
    preferred = bare_roof + theme.rooftop
    alternatives = sorted(pid for pid in library.part_roles if pid.startswith(bare_roof))
    candidates = [preferred, *[pid for pid in alternatives if pid != preferred]]
    targets = list(range(len(masses))) if shape == "setback_penthouse" else [primary_index]
    if len(masses) > 1 and slot % 3 == 0:
        targets.extend(index for index in entries[1:] if index not in targets)
    for index in targets:
        volume = masses[index]
        center = volume.x + (volume.width - 1) * rng.choice((0.35, 0.5, 0.65))
        for pid in candidates:
            pw, ph = dimensions(library, pid, "prop_addon")
            spots = sorted(roofs[index], key=lambda xy: (
                xy[1], abs(xy[0] + (pw - 1) / 2 - center), xy[0] if slot % 2 else -xy[0],
            ))
            if any(place(pid, x, y, pw, ph, roofs[index]) for x, y in spots):
                break

    return {
        "id": f"sp_{code}_{slot:02d}", "nameEn": f"{theme.title} · {name}",
        "nameKo": f"{theme.name_ko} · {name_ko}", "category": theme.category,
        "interior": theme.interior, "style": theme.slug, "width": w, "height": h,
        "silhouette": shape, "tags": [theme.slug, f"silhouette:{shape}"],
        "volumes": [
            {"x": v.x, "width": v.width, "top": v.top, "bottom": v.bottom,
             "roofDepth": v.roof_depth, "floors": v.floors} for v in masses
        ],
        "doorEvents": door_events, "stamps": stamps,
    }


def main() -> None:
    raster_hashes: set[bytes] = set()
    ids: set[str] = set()
    number = 26
    for district, themes in THEMES.items():
        kit = KITS[district]
        library = CityPartLibrary(CITY, [district])
        assert len(library.part_roles) == 41 and all(
            pid.startswith(kit.prefix) for pid in library.part_roles
        ), f"{district}: unexpected shared part catalog"
        for theme in themes:
            code = f"s{number:03d}"
            rng = Random(number)
            specs = []
            # Screen repeated compositions before the full, grounded pack compilation.
            preview_atlas = LayeredTileAtlas()
            used_massings = set()
            for slot, lot in enumerate(LOTS, 1):
                shape, w, h, *_ = lot
                for _ in range(50):
                    lw = w if slot in FIXED_WIDTH_LOTS else rng.randint(w, min(w + 1, 12))
                    lh = h if slot in FIXED_HEIGHT_LOTS else rng.randint(h, min(h + 1, 10))
                    masses, entries = massing(shape, lw, lh, rng)
                    signature = (lw, lh, tuple(sorted(
                        (v.x, v.width, v.top, v.bottom, v.roof_depth) for v in masses
                    )))
                    if signature in used_massings:
                        continue
                    spec = make_building(code, slot, theme, kit, library,
                                         (shape, lw, lh, lot[3], lot[4]), masses, entries, rng)
                    image = library.compile_building(spec, preview_atlas, check_grounding=False)["image"]
                    digest = sha256(image.tobytes()).digest()
                    if digest in raster_hashes:
                        continue
                    used_massings.add(signature)
                    raster_hashes.add(digest)
                    specs.append(spec)
                    break
                else:
                    raise ValueError(f"{code}: could not find a distinct building for lot {slot}")

            pack = build_city_pack(CITY, f"{code}_{theme.slug}", code, district, theme.title, specs)
            for building in pack["buildings"]:
                bid = building["id"]
                assert bid not in ids, f"Duplicate building ID {bid}"
                ids.add(bid)
            counts = Counter(building["silhouette"] for building in pack["buildings"])
            assert len(counts) == 8, (code, counts)
            assert {b["width"] for b in specs} == set(range(4, 13)), code
            assert {b["height"] for b in specs} == set(range(5, 11)), code
            print(f"{pack['packId']}: {pack['count']} buildings, {len(counts)} silhouettes", flush=True)
            number += 1
    assert number == 51 and len(ids) == len(raster_hashes) == 500


if __name__ == "__main__":
    main()
