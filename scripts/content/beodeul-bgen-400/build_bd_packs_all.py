"""Assemble the 400-building Beodeul City catalog from the four district part indexes."""

from __future__ import annotations

import json
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from random import Random

from PIL import Image

from building_gen.assemble import _expand_macro
from building_gen.city_bgen_lib import CityPartLibrary, build_city_pack, city_config
from building_gen.modern2000_lib import REPO
from building_gen.palette import TILE_SIZE

CITY = "beodeul_city"
ROOT = REPO / city_config(CITY)["root"]

NARROW = "single_narrow"
WIDE = "wide_storefront"
LEFT = "stepped_L_left"
RIGHT = "stepped_L_right"
COURT = "twin_wing_courtyard"
TOWER = "asymmetric_tower"
SETBACK = "setback_penthouse"
ROW = "rowhouse_twin"

# Two lots for every silhouette and four more for the pack's signature silhouette.
LOTS = {
    NARROW: ((4, 5), (5, 8), (4, 7), (5, 6), (4, 8), (5, 10)),
    WIDE: ((6, 5), (12, 7), (8, 5), (9, 6), (10, 7), (11, 6)),
    LEFT: ((7, 7), (9, 8), (8, 7), (10, 9), (11, 9), (12, 10)),
    RIGHT: ((8, 7), (11, 9), (7, 8), (9, 9), (10, 8), (12, 9)),
    COURT: ((10, 8), (12, 10), (9, 8), (10, 9), (11, 8), (12, 9)),
    TOWER: ((8, 9), (10, 10), (7, 8), (9, 9), (11, 10), (12, 9)),
    SETBACK: ((7, 7), (9, 9), (6, 7), (8, 8), (10, 9), (12, 10)),
    ROW: ((8, 6), (11, 7), (7, 5), (9, 7), (10, 8), (12, 8)),
}

NEIGHBORHOODS = (
    ("North Gate", "북문"), ("River Gate", "강문"), ("Old Market", "옛 장터"),
    ("Bell Square", "종 광장"), ("West Bank", "서안"), ("East Bank", "동안"),
    ("Stone Bridge", "돌다리"), ("Fountain Lane", "분수 거리"),
    ("South Gate", "남문"), ("Willow Steps", "버들 계단"),
    ("Moon Lane", "달 골목"), ("Sun Court", "해마당"), ("Hilltop", "언덕마루"),
    ("Mill Lane", "방앗길"), ("Crescent Square", "초승달 광장"),
    ("Garden Gate", "정원문"), ("Arch Lane", "아치 골목"),
    ("Upper Terrace", "윗단"), ("Lower Terrace", "아랫단"), ("Crossroad", "네거리"),
)


@dataclass(frozen=True)
class Theme:
    slug: str
    en: str
    ko: str
    focus: str
    category: str
    interior: str
    wall: int
    door: str
    windows: tuple[str, str]
    accent: str
    rooftop: str


# The named fittings identify the use of each pack at sprite scale.
THEMES = {
    "arcane_academy": (
        Theme("arcane_observatories", "Arcane Observatory", "비전 관측소", TOWER, "civic", "observatory", 0,
              "portal_2x2", ("rose", "lancet"), "sign_frieze_2x1", "cupola_2x2"),
        Theme("mage_lecture_halls", "Mage Lecture Hall", "마법 대학 강당", WIDE, "civic", "school", 0,
              "portal_2x2", ("stained", "lancet"), "sign_banner_1x2", "spire_1x2"),
        Theme("ivy_scriptoriums", "Ivy Scriptorium Library", "담쟁이 필사 도서관", LEFT, "civic", "library", 1,
              "scholar_1x2", ("triptych_2x1", "lancet"), "sign_tome_1x1", "gable_1x1"),
        Theme("alchemy_sanctums", "Alchemy Sanctum", "연금술 성소", SETBACK, "civic", "laboratory", 1,
              "sanctum_2x1", ("lancet", "stained"), "awning_indigo_2x1", "orrery_1x1"),
        Theme("grand_arcane_courts", "Grand Arcane Court", "대마법 중정관", COURT, "civic", "school", 0,
              "portal_2x2", ("triptych_2x1", "stained"), "awning_stone_2x1", "spire_1x2"),
    ),
    "harbor_shipyard": (
        Theme("boatyard_timber_hangars", "Timber Boatyard Hangar", "목조 조선 격납고", WIDE, "industrial", "warehouse", 0,
              "boatyard_2x2", ("shutter", "porthole"), "sign_anchor_1x1", "pulley_2x1"),
        Theme("quayside_sailor_taverns", "Quayside Sailor Tavern", "부두 선원 선술집", LEFT, "commercial", "tavern", 0,
              "tavern_1x2", ("tavern_lit", "tavern_lit"), "sign_fish_1x1", "vent_1x1"),
        Theme("ship_chandlers", "Ship Chandler and Rigging Shop", "선구·삭구 상점", ROW, "commercial", "shop", 1,
              "hatch_2x1", ("chandler_2x1", "porthole"), "awning_canvas_2x1", "pulley_2x1"),
        Theme("harbor_customs_houses", "Harbor Customs House", "항만 세관", COURT, "civic", "office", 1,
              "boatyard_2x2", ("shutter", "tavern_lit"), "sign_board_2x1", "bell_1x1"),
        Theme("lighthouse_watchhouses", "Lighthouse Watchhouse", "등대 망루", TOWER, "civic", "guardhouse", 1,
              "tavern_1x2", ("porthole", "shutter"), "sign_anchor_1x1", "crowsnest_1x2"),
    ),
    "noble_manor": (
        Theme("noble_courtyard_manors", "Noble Courtyard Manor", "귀족 중정 저택", COURT, "residential", "manor", 0,
              "manor_2x2", ("balcony", "flowerbox"), "sign_banner_1x2", "dormer_1x1"),
        Theme("cream_plaster_villas", "Cream Plaster Villa", "크림 회벽 별장", RIGHT, "residential", "house", 0,
              "garden_2x1", ("flowerbox", "mullion_lit"), "awning_balustrade_2x1", "chimney_1x2"),
        Theme("royal_timber_townhouses", "Royal Half-Timber Townhouse", "왕실 목골조 연립주택", ROW, "residential", "house", 1,
              "townhouse_1x2", ("mullion_lit", "flowerbox"), "sign_crest_1x1", "dormer_1x1"),
        Theme("guild_merchant_mansions", "Merchant Guild Mansion", "상인 길드 저택", SETBACK, "commercial", "office", 1,
              "manor_2x2", ("balcony", "bow_2x1"), "sign_plaque_2x1", "weathervane_1x1"),
        Theme("garden_conservatories", "Garden Conservatory Pavilion", "정원 온실 누각", WIDE, "civic", "conservatory", 0,
              "garden_2x1", ("bow_2x1", "bow_2x1"), "awning_burgundy_2x1", "skylight_2x1"),
    ),
    "mountain_forge": (
        Theme("great_mountain_smithies", "Great Mountain Smithy", "산악 드워프 대장간", LEFT, "industrial", "smithy", 0,
              "smithy_2x2", ("forge_glow", "furnace_2x1"), "sign_anvil_1x1", "chimney_1x2"),
        Theme("sootbrick_weapon_armories", "Soot-Brick Weapon Armory", "검댕벽돌 무기고", TOWER, "industrial", "armory", 1,
              "armory_1x2", ("slit", "iron_grille"), "sign_hammer_1x2", "smokestack_1x1"),
        Theme("ashlar_foundry_halls", "Ashlar Foundry Hall", "다듬돌 주물 회당", WIDE, "industrial", "workshop", 0,
              "foundry_2x1", ("iron_grille", "furnace_2x1"), "sign_guild_2x1", "bellows_2x1"),
        Theme("kiln_smelter_works", "Kiln and Smelter Works", "가마·제련소", RIGHT, "industrial", "workshop", 1,
              "foundry_2x1", ("forge_glow", "furnace_2x1"), "awning_iron_2x1", "coalhopper_1x1"),
        Theme("fortified_forge_guildhouses", "Fortified Forge Guildhouse", "요새형 대장장이 길드관", COURT, "civic", "office", 0,
              "smithy_2x2", ("slit", "iron_grille"), "awning_slate_2x1", "chimney_1x2"),
    ),
}


@dataclass(frozen=True)
class Volume:
    x: int
    y: int
    wide: int
    front: int  # Exclusive south edge.
    roof: int

    @property
    def eave(self) -> int:
        return self.y + self.roof


def plan(shape: str, w: int, h: int, rng: Random) -> list[Volume]:
    """Place rear masses first so the foreground roofs occlude the walls behind."""
    roof = rng.randint(2, min(4, h - 2))
    if shape in (NARROW, WIDE):
        return [Volume(0, 0, w, h, roof)]

    if shape == COURT:
        west, east = rng.randint(3, 4), rng.randint(3, 4)
        if w - west - east < 2:
            east = 3
        rear_front = h - rng.randint(2, 3)
        return [
            Volume(1, 0, w - 2, rear_front, min(roof, rear_front - 2)),
            Volume(0, 2, west, h, rng.randint(2, 3)),
            Volume(w - east, rng.randint(2, 3), east, h, 2),
        ]

    if shape == SETBACK:
        upper = rng.randint(3, w - 2)
        x = rng.randint(1, w - upper - 1)
        podium = h - rng.randint(4, min(6, h - 3))
        return [Volume(x, 0, upper, podium + 1, min(roof, podium - 1)),
                Volume(0, podium, w, h, rng.randint(2, min(3, h - podium - 2)))]

    wing = rng.randint(3, min(5, w - 3))
    if shape == ROW:
        return [Volume(0, 0, wing, h, roof),
                Volume(wing, rng.randint(1, min(2, h - 4)), w - wing, h, 2)]

    if shape == TOWER:
        tower_left = rng.choice((True, False))
        tower_x, hall_x = (0, wing) if tower_left else (w - wing, 0)
        return [Volume(tower_x, 0, wing, h, min(3, roof)),
                Volume(hall_x, rng.randint(3, h - 4), w - wing, h, 2)]

    assert shape in (LEFT, RIGHT), shape
    main_x, wing_x = (wing, 0) if shape == LEFT else (0, w - wing)
    rear_front = h - rng.randint(1, 2)
    wing_y = rng.randint(1, 2)
    # Join the two walls across a full row below the stepped rooflines.
    wing_roof = rng.randint(2, min(3, rear_front - wing_y - 1))
    return [Volume(main_x, 0, w - wing, rear_front, min(roof, rear_front - 2)),
            Volume(wing_x, wing_y, wing, h, wing_roof)]


class DistrictParts:
    def __init__(self, district: str) -> None:
        index = json.loads((ROOT / "shared_parts" / district / "parts_index.json").read_text(encoding="utf-8"))
        self.prefix = index["prefix"]
        self.library = CityPartLibrary(CITY, [district])
        self.families = index["families"]
        self.roof = self.families["roofs"][0].removesuffix("_ridge_l")
        self.walls = tuple(pid.removesuffix("_l") for pid in self.families["walls"] if pid.endswith("_l")
                           and not pid.endswith("_gf_l"))
        assert len(self.walls) == 2
        assert index["district"] == district and index["count"] == len(index["parts"]) == 40
        assert set(self.library.part_images) == {part["id"] for part in index["parts"]}
        for part in index["parts"]:
            pid = part["id"]
            assert pid.startswith(self.prefix) and self.library.part_roles[pid] == part["role"], pid
            assert self.size(pid) == (part["w"], part["h"]), pid

    def size(self, pid: str) -> tuple[int, int]:
        image = self.library.part_images[pid]
        return image.width // TILE_SIZE, image.height // TILE_SIZE

    def stamp(self, family: str, pid: str, x: int, y: int) -> dict:
        assert pid in self.families[family], pid
        return {"part": pid, "x": x, "y": y}


def span(volume: Volume, y: int, stem: str, mids: tuple[str, ...], *, roof: bool = False) -> dict:
    return {
        "macro": "ridge_span" if roof else "wall_span",
        "x": volume.x, "y": y, "w": volume.wide, "leftW": 1, "rightW": 1,
        "left": f"{stem}_l", "right": f"{stem}_r", "mids": [f"{stem}_{mid}" for mid in mids],
    }


def make_recipe(parts: DistrictParts, theme: Theme, code: str, number: int,
                shape: str, w: int, h: int, rng: Random) -> dict:
    volumes = plan(shape, w, h, rng)
    stamps = []
    wall_mixes = []
    floors = []
    visible = {}
    occupied = set()
    doors = []
    prefix = parts.prefix

    for owner, volume in enumerate(volumes):
        if shape == COURT:
            # Distinguish the recessed court wall from the two forward wings.
            material = 1 - theme.wall if owner == 0 else theme.wall
        else:
            material = theme.wall if (number + owner * 2) % 5 else 1 - theme.wall
        footing = 1 - material if (number + owner) % 3 == 0 else material
        wall, base = parts.walls[material], parts.walls[footing]
        wall_mixes.append({"upper": wall.removeprefix(prefix + "wall_"),
                           "ground": base.removeprefix(prefix + "wall_")})
        floors.append((volume.front - volume.eave) // 2)
        for y in range(volume.y, volume.front):
            roof = y < volume.eave
            mids = ("mA", "mB") if (number + y) % 2 else ("mB", "mA")
            if roof:
                section = "ridge" if y == volume.y else "eave" if y == volume.eave - 1 else "slope"
                stem = f"{parts.roof}_{section}"
                if section != "slope":
                    mids = ("m",)
            elif y == volume.front - 1:
                stem, mids = f"{base}_gf", ("m",)
            else:
                stem = wall
            stamp = span(volume, y, stem, mids, roof=roof)
            stamps.append(stamp)
            family = "roofs" if roof else "walls"
            for cell in _expand_macro(stamp):
                pid = cell["part"]
                assert pid in parts.families[family] and parts.library.part_roles[pid] == "structural", pid
                visible[cell["x"], y] = (owner, pid, roof)

    def cells(pid: str, x: int, y: int) -> set[tuple[int, int]]:
        pw, ph = parts.size(pid)
        return {(cx, cy) for cx in range(x, x + pw) for cy in range(y, y + ph)}

    def available(pid: str, x: int, y: int, owner: int, *, roof: bool = False) -> bool:
        for cell in cells(pid, x, y):
            if cell in occupied or cell not in visible:
                return False
            current_owner, backing, is_roof = visible[cell]
            if current_owner != owner or is_roof != roof:
                return False
            if not parts.library.part_cells[backing][0][0][1]:
                return False
        return True

    def add(family: str, pid: str, x: int, y: int) -> None:
        stamps.append(parts.stamp(family, pid, x, y))
        occupied.update(cells(pid, x, y))

    def columns(owner: int, pid: str) -> range:
        volume = volumes[owner]
        pw, _ = parts.size(pid)
        return range(volume.x + 1, volume.x + volume.wide - pw)

    door_parts = parts.families["doors"]

    def add_entrance(owner: int, preferred: str, target: float) -> dict:
        for pid in dict.fromkeys((preferred, *sorted(door_parts, key=parts.size))):
            pw, ph = parts.size(pid)
            y = h - ph
            by_center = sorted(columns(owner, pid), key=lambda x: abs(x + (pw - 1) / 2 - target))
            for x in by_center:
                if available(pid, x, y, owner):
                    add("doors", pid, x, y)
                    event = {"x": x, "y": y, "w": pw, "h": ph}
                    doors.append(event)
                    return event
        raise ValueError(f"{code}-{number:02d}: volume {owner} has no room for an entrance")

    street = [i for i, volume in enumerate(volumes) if volume.front == h]
    main = street[0]
    if len(street) == 2 and shape != TOWER and number % 2:
        main = street[1]
    facade = volumes[main]
    center = facade.x + (facade.wide - 1) / 2
    entry = add_entrance(main, prefix + "door_" + theme.door, center)
    for owner in street:
        if owner != main and (shape != TOWER or number % 3 != 0):
            front = volumes[owner]
            add_entrance(owner, min(door_parts, key=parts.size), front.x + (front.wide - 1) / 2)

    accent = prefix + theme.accent
    family = "awnings" if theme.accent.startswith("awning_") else "signs"
    aw, ah = parts.size(accent)
    y = entry["y"] - ah
    if ah == 2:
        # Tall banners hang beside the entrance on a pier at either end.
        slots = [(x, entry["y"]) for x in (facade.x, facade.x + facade.wide - aw)]
    else:
        slots = [(x, y) for x in sorted(columns(main, accent), key=lambda x: abs(x - entry["x"]))]
    for x, y in slots:
        if available(accent, x, y, main):
            add(family, accent, x, y)
            break

    for owner, volume in enumerate(volumes):
        # Two tile rows per story, with façade openings in repeated bays.
        for floor, y in enumerate(range(volume.front - 2, volume.eave - 1, -2)):
            window = theme.windows[1] if floor == 0 else theme.windows[0]
            pid = prefix + "win_" + window
            if not columns(owner, pid):
                pid = next(window for window in parts.families["windows"] if parts.size(window) == (1, 1))
            pw, _ = parts.size(pid)
            room = columns(owner, pid)
            stride = pw + (2 if floor != 0 and volume.wide >= 8 else 1)
            offset = ((len(room) - 1) % stride + number % 2) // 2
            for x in room[offset::stride]:
                if available(pid, x, y, owner):
                    add("windows", pid, x, y)

    signature = prefix + "prop_" + theme.rooftop
    assert signature in parts.families["props"], signature
    roof_fittings = 0
    for owner, volume in enumerate(volumes):
        alternatives = [pid for pid in parts.families["props"] if pid != signature]
        rng.shuffle(alternatives)
        equipment = [signature, *alternatives] if owner == 0 or shape == COURT else [*alternatives, signature]
        for pid in equipment:
            slots = [(x, y) for y in range(volume.y, volume.eave) for x in columns(owner, pid)
                     if available(pid, x, y, owner, roof=True)]
            if slots:
                x, y = min(slots, key=lambda point: (
                    point[1], abs(point[0] + (parts.size(pid)[0] - 1) / 2
                                  - (volume.x + (volume.wide - 1) / 2))))
                add("props", pid, x, y)
                roof_fittings += 1
                break

    assert 1 <= len(doors) <= 2 and roof_fittings, (code, number)
    place_en, place_ko = NEIGHBORHOODS[number - 1]
    return {
        "id": f"{code}-{number:02d}", "nameEn": f"{place_en} {theme.en}", "nameKo": f"{place_ko} {theme.ko}",
        "category": theme.category, "interior": theme.interior, "width": w, "height": h,
        "topology": shape, "floors": max(floors), "massFloors": floors,
        "roofDepths": [volume.roof for volume in volumes], "wallMixes": wall_mixes,
        "stamps": stamps, "doorEvents": sorted(doors, key=lambda door: door["x"]),
        "tags": [theme.slug, theme.en.lower(), theme.ko, shape, f"floors:{max(floors)}"],
    }


def recipes(parts: DistrictParts, theme: Theme, pack_number: int, code: str) -> list[dict]:
    rng = Random(20261208 + pack_number)
    sites = [(shape, *size) for shape, sizes in LOTS.items() for size in sizes[:2]]
    sites.extend((theme.focus, *size) for size in LOTS[theme.focus][2:])
    rng.shuffle(sites)
    entries = [make_recipe(parts, theme, code, number, shape, w, h, rng)
               for number, (shape, w, h) in enumerate(sites, 1)]
    assert {entry["topology"] for entry in entries} == set(LOTS), code
    assert {entry["width"] for entry in entries} == set(range(4, 13)), code
    assert {entry["height"] for entry in entries} == set(range(5, 11)), code
    assert {len(entry["doorEvents"]) for entry in entries} == {1, 2}, code
    assert {entry["floors"] for entry in entries} >= {1, 2, 3}, code
    depths = {depth for entry in entries for depth in entry["roofDepths"]}
    assert min(depths) == 2 and len(depths) > 1, code
    return entries


def main() -> None:
    counts: Counter[str] = Counter()
    ids = set()
    pixels = {}
    pack_number = 0
    for district, themes in THEMES.items():
        parts = DistrictParts(district)
        for theme in themes:
            pack_number += 1
            code = f"b{pack_number:03d}"
            pack_id = f"{code}_{theme.slug}"
            manifest = build_city_pack(CITY, pack_id, code, district, theme.ko,
                                       recipes(parts, theme, pack_number, code))
            outlines = set()
            for entry in manifest["buildings"]:
                bid = entry["id"]
                assert bid not in ids and entry["pixelDiff"] == 0 and entry["dualCells"] > 0, bid
                with Image.open(REPO / entry["assembledPng"]) as image:
                    header = f"{image.width}x{image.height}:".encode("ascii")
                    digest = sha256(header + image.convert("RGBA").tobytes()).hexdigest()
                    outline = sha256(header + image.getchannel("A").tobytes()).hexdigest()
                assert digest not in pixels, f"{bid} duplicates the pixels of {pixels.get(digest)}"
                assert outline not in outlines, f"{bid} repeats a silhouette in {pack_id}"
                ids.add(bid)
                pixels[digest] = bid
                outlines.add(outline)
            counts[district] += manifest["count"]
            print(f"{pack_id}: {manifest['count']} verified", flush=True)

    assert pack_number == 20 and len(ids) == len(pixels) == 400
    assert counts == {district: 100 for district in THEMES}
    print(f"{pack_number} packs, {len(ids)} distinct buildings: {dict(counts)}")


if __name__ == "__main__":
    main()
