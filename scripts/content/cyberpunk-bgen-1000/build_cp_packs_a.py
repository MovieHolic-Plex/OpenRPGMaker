"""Compile Cyberpunk City packs c001–c025 from the indexed Carbon district art."""

from __future__ import annotations

import json
from dataclasses import dataclass
from random import Random

from building_gen.city_bgen_lib import REPO, CityPartLibrary, build_city_pack, city_config

CITY = "cyberpunk_city"
ROOT = REPO / city_config(CITY)["root"]


@dataclass(frozen=True)
class District:
    materials: tuple[str, str]
    service_door: str
    awnings: tuple[str, str]


DISTRICTS = {
    "megacorp": District(("gunmetal", "curtain"), "door_sec_1x1", ("awning_chrome_2x1", "awning_chrome_3x1")),
    "kowloon": District(("ferro", "brick"), "door_tenement_1x1", ("awning_tin_2x1", "awning_tarp_3x1")),
    "neon_arcade": District(("indigo", "marquee"), "door_vip_1x1", ("awning_neon_2x1", "awning_marquee_3x1")),
}


@dataclass(frozen=True)
class Theme:
    district: str
    slug: str
    title: str
    title_ko: str
    category: str
    material: int
    door: str
    windows: tuple[str, str]
    sign: str
    equipment: str
    frontage: str


PACKS = (
    Theme("megacorp", "finance_towers", "Megacorp Finance", "메가코프 금융관", "commercial", 1,
          "door_portal_2x2", ("win_exec_fin_1x1", "win_lobby_2x1"), "sign_fascia_3x1", "prop_holo_spire_1x2", "formal"),
    Theme("megacorp", "cyber_med", "Cyber-Med and Trauma", "사이버메드 외상센터", "medical", 0,
          "door_sliding_2x1", ("win_cyan_lit_1x1", "win_lobby_2x1"), "sign_fascia_2x1", "prop_cryo_hvac_2x1", "public"),
    Theme("megacorp", "data_vaults", "Data Vaults and Server Monoliths", "데이터 금고", "industrial", 0,
          "door_sec_1x1", ("win_ribbon_1x1", "win_holo_bay_2x1"), "sign_fascia_2x1", "prop_cryo_hvac_2x1", "secure"),
    Theme("megacorp", "executive_glass", "Executive Glass Offices", "유리 임원청사", "commercial", 1,
          "door_sliding_2x1", ("win_ribbon_1x1", "win_holo_bay_2x1"), "sign_blade_1x2", "prop_hvac_pod_1x1", "formal"),
    Theme("megacorp", "security_drone_hubs", "Security HQ and Drone Hubs", "보안본부 드론기지", "industrial", 0,
          "door_shutter_2x1", ("win_exec_fin_1x1", "win_holo_bay_2x1"), "sign_blade_1x2", "prop_helipad_2x2", "secure"),
    Theme("megacorp", "biotech_labs", "Biotech Labs", "바이오테크 연구소", "industrial", 1,
          "door_sliding_2x1", ("win_cyan_lit_1x1", "win_holo_bay_2x1"), "sign_fascia_2x1", "prop_cryo_hvac_2x1", "public"),
    Theme("megacorp", "helipad_arcologies", "Helipad Arcology Annexes", "헬리패드 아콜로지", "residential", 1,
          "door_portal_2x2", ("win_exec_fin_1x1", "win_holo_bay_2x1"), "sign_blade_1x2", "prop_helipad_2x2", "formal"),
    Theme("megacorp", "retail_plazas", "Corporate Retail Plazas", "기업 상업광장", "commercial", 0,
          "door_sliding_2x1", ("win_cyan_lit_1x1", "win_lobby_2x1"), "sign_fascia_3x1", "prop_holo_spire_1x2", "street"),
    Theme("kowloon", "capsule_tenements", "Capsule-Hab Tenements", "캡슐 합숙동", "residential", 0,
          "door_tenement_1x1", ("win_cage_1x1", "win_cage_ac_2x1"), "sign_fascia_2x1", "prop_water_tank_1x2", "housing"),
    Theme("kowloon", "ripperdoc_clinics", "Back-Alley Ripperdocs", "뒷골목 리퍼닥", "medical", 1,
          "door_tenement_1x1", ("win_conduit_1x1", "win_shop_2x1"), "sign_blade_teal_1x2", "prop_conduit_rack_2x1", "public"),
    Theme("kowloon", "pawn_and_scrap", "Cyber Pawn and Scrap Dealers", "사이버 전당포와 고철상", "commercial", 0,
          "door_shutter_2x2", ("win_cage_1x1", "win_shop_2x1"), "sign_blade_teal_1x2", "prop_conduit_rack_2x1", "street"),
    Theme("kowloon", "noodle_food_blocks", "Noodle and Street Food Blocks", "국수 골목 식당가", "commercial", 1,
          "door_shop_2x1", ("win_amber_1x1", "win_shop_2x1"), "sign_blade_amber_1x2", "prop_ac_tangle_2x1", "street"),
    Theme("kowloon", "hacker_dens", "Underground Hacker Dens", "지하 해커 소굴", "industrial", 1,
          "door_shutter_2x1", ("win_conduit_1x1", "win_cage_ac_2x1"), "sign_blade_teal_1x2", "prop_dish_mast_1x1", "secure"),
    Theme("kowloon", "laundromats_bodegas", "Tenement Laundromats and Bodegas", "합숙동 세탁소와 잡화점", "commercial", 0,
          "door_shop_2x1", ("win_cage_1x1", "win_shop_2x1"), "sign_fascia_2x1", "prop_ac_tangle_2x1", "street"),
    Theme("kowloon", "stacked_shophouses", "Brick-Base Stacked Shophouses", "벽돌 적층 상가주택", "residential", 0,
          "door_shop_2x1", ("win_amber_1x1", "win_cage_ac_2x1"), "sign_fascia_2x1", "prop_water_tank_1x2", "housing"),
    Theme("kowloon", "rooftop_shacks", "Rooftop-Shack Slums", "옥상 판잣집 지대", "residential", 1,
          "door_tenement_1x1", ("win_amber_1x1", "win_cage_ac_2x1"), "sign_blade_amber_1x2", "prop_dish_mast_1x1", "housing"),
    Theme("kowloon", "alley_twin_blocks", "Narrow Alley Twin Blocks", "좁은 골목 쌍둥이 동", "residential", 0,
          "door_shutter_2x1", ("win_cage_1x1", "win_cage_ac_2x1"), "sign_blade_teal_1x2", "prop_water_tank_1x2", "housing"),
    Theme("neon_arcade", "braindance_clubs", "Synthwave Braindance Clubs", "신스웨이브 브레인댄스 클럽", "commercial", 0,
          "door_club_2x2", ("win_bd_pod_1x1", "win_lounge_2x1"), "sign_blade_stack_1x3", "prop_holo_billboard_2x2", "street"),
    Theme("neon_arcade", "pachinko_vr", "Pachinko and VR Arcades", "파친코와 VR 오락실", "commercial", 1,
          "door_pachinko_2x1", ("win_matrix_1x1", "win_pachinko_2x1"), "sign_marquee_3x1", "prop_holo_projector_1x1", "street"),
    Theme("neon_arcade", "cyber_casinos", "Neon Cyber-Casinos", "네온 사이버 카지노", "commercial", 1,
          "door_club_2x2", ("win_matrix_1x1", "win_lounge_2x1"), "sign_marquee_3x1", "prop_holo_billboard_3x2", "formal"),
    Theme("neon_arcade", "holo_livehouses", "Holographic Livehouses and Lounges", "홀로그램 라이브홀과 라운지", "commercial", 0,
          "door_club_2x1", ("win_equalizer_1x1", "win_lounge_2x1"), "sign_blade_stack_1x2", "prop_holo_billboard_2x2", "street"),
    Theme("neon_arcade", "konbini_strips", "24h Konbini and Entertainment", "24시간 콘비니와 유흥가", "commercial", 1,
          "door_pachinko_2x1", ("win_equalizer_1x1", "win_pachinko_2x1"), "sign_marquee_3x1", "prop_club_chiller_2x1", "public"),
    Theme("neon_arcade", "hotels_and_motels", "Cyber Hotels and Love Motels", "사이버 호텔과 러브모텔", "residential", 0,
          "door_club_2x1", ("win_bd_pod_1x1", "win_lounge_2x1"), "sign_blade_stack_1x3", "prop_club_chiller_2x1", "housing"),
    Theme("neon_arcade", "arcade_strip_malls", "Arcade Strip Malls", "아케이드 스트립 몰", "commercial", 1,
          "door_pachinko_2x1", ("win_matrix_1x1", "win_pachinko_2x1"), "sign_marquee_3x1", "prop_holo_billboard_3x2", "public"),
    Theme("neon_arcade", "corner_club_towers", "Glowing Corner Club Towers", "빛나는 모퉁이 클럽 타워", "commercial", 0,
          "door_club_2x2", ("win_equalizer_1x1", "win_lounge_2x1"), "sign_blade_stack_1x2", "prop_holo_billboard_3x2", "formal"),
)


@dataclass(frozen=True)
class Site:
    name: str
    name_ko: str
    topology: str
    w: int
    h: int
    entrances: int = 1


SITES = (
    Site("Lantern Lane", "등불길", "single_narrow", 4, 5),
    Site("Circuit Avenue", "회로대로", "wide_storefront", 12, 6, 2),
    Site("Relay Steps", "중계계단", "stepped_L_left", 6, 7),
    Site("North Exchange", "북쪽 교차로", "twin_wing_courtyard", 9, 8, 2),
    Site("Prism Yard", "프리즘 마당", "setback_penthouse", 11, 9, 2),
    Site("Glass Alley", "유리골목", "rowhouse_twin", 8, 7, 2),
    Site("Night Market", "야시장", "stepped_L_right", 7, 8),
    Site("Skyline Gate", "스카이라인 관문", "asymmetric_tower", 10, 10),
    Site("Threadneedle", "바늘길", "single_narrow", 5, 10),
    Site("Echo Cross", "메아리 사거리", "stepped_L_right", 11, 7, 2),
    Site("Transit Row", "환승로", "wide_storefront", 8, 5),
    Site("Rain Court", "빗물 중정", "twin_wing_courtyard", 12, 10, 2),
    Site("Copper Spur", "구리 지선", "setback_penthouse", 6, 8),
    Site("Signal Walk", "신호 보행로", "stepped_L_left", 9, 9, 2),
    Site("South Concourse", "남쪽 광장", "rowhouse_twin", 10, 8, 2),
    Site("Meridian Rise", "자오선 언덕", "asymmetric_tower", 7, 9),
    Site("Tungsten Row", "텅스텐 거리", "single_narrow", 4, 7),
    Site("Lumen Square", "루멘광장", "stepped_L_left", 10, 8),
    Site("Switchback", "굽잇길", "setback_penthouse", 9, 7, 2),
    Site("Canal Corner", "운하 모퉁이", "stepped_L_right", 8, 9),
)


@dataclass(frozen=True)
class Part:
    id: str
    role: str
    w: int
    h: int
    opaque: bool


def load_parts(district: str) -> dict[str, Part]:
    library = CityPartLibrary(CITY, [district])
    index = json.loads((ROOT / "shared_parts" / district / "parts_index.json").read_text(encoding="utf-8"))
    prefix = index["prefix"]
    parts = {}
    for item in index["parts"]:
        pid, role = item["id"], item["role"]
        w, h = item["w"], item["h"]
        if not pid.startswith(prefix) or library.part_roles[pid] != role:
            raise ValueError(f"{district}: unexpected identity or compiler role for {pid}")
        image = library.part_images[pid]
        if image.size != (w * 16, h * 16):
            raise ValueError(f"{pid}: indexed dimensions do not match the PNG")
        parts[pid.removeprefix(prefix)] = Part(pid, role, w, h, image.getchannel("A").getextrema() == (255, 255))
    if len(parts) != index["count"] or len(parts) != 42:
        raise ValueError(f"{district}: expected 42 distinct indexed parts")
    return parts


@dataclass(frozen=True)
class Volume:
    x: int
    w: int
    y: int
    bottom: int
    depth: int
    accent: bool

    @property
    def eave(self) -> int:
        return self.y + self.depth


def plan_volumes(site: Site, rng: Random) -> list[Volume]:
    """Order the projected masses from the rear toward the street."""
    w, h = site.w, site.h

    def volume(
        x: int, span: int, y: int, bottom: int, accent: bool = False,
        *, min_depth: int = 2, min_floors: int = 1,
    ) -> Volume:
        maximum = min(4, bottom - y - min_floors)
        return Volume(x, span, y, bottom, rng.randint(min_depth, maximum), accent)

    match site.topology:
        case "single_narrow" | "wide_storefront":
            return [volume(0, w, 0, h, min_floors=2)]
        case "stepped_L_left" | "stepped_L_right":
            wing = rng.randint(3, min(4, w - 3))
            left = site.topology == "stepped_L_left"
            offset = rng.choice((1, 2)) if h >= 7 else 1
            wing_bottom = h if site.entrances == 2 else h - rng.choice((0, 1))
            return [
                volume(0 if left else wing, w - wing, 0, h),
                volume(w - wing if left else 0, wing, offset, wing_bottom, True),
            ]
        case "twin_wing_courtyard":
            court = rng.choice((2, 3)) if w == 9 else rng.choice((3, 4))
            left = (w - court) // 2
            return [
                volume(0, w, 0, h - 3),
                volume(0, left, rng.choice((1, 2)), h, True),
                volume(left + court, w - left - court, rng.choice((1, 2)), h, True),
            ]
        case "asymmetric_tower":
            span = w - rng.choice((2, 3))
            podium = w - rng.choice((2, 3))
            left = rng.choice((True, False))
            return [
                volume(0 if left else w - span, span, 0, h - rng.choice((1, 2))),
                volume(w - podium if left else 0, podium, rng.choice((2, 3)), h, True),
            ]
        case "setback_penthouse":
            podium_y = rng.randint(2, min(3, h - 5))
            podium = volume(0, w, podium_y, h, min_depth=3, min_floors=2)
            span = rng.randint(3, w - 2)
            x = rng.randint(1, w - span - 1)
            penthouse_end = podium.eave - 1
            penthouse = volume(x, span, 0, penthouse_end, True)
            return [podium, penthouse]
        case "rowhouse_twin":
            left = w // 2 + rng.choice((-1, 0, 1))
            left_y, right_y = rng.choice(((0, 1), (1, 0), (0, 2), (2, 0)))
            return [volume(0, left, left_y, h), volume(left, w - left, right_y, h, True)]
    raise ValueError(f"Unknown topology {site.topology}")


Point = tuple[int, int]
Stamp = dict[str, str | int]
Door = dict[str, int]


class Building:
    def __init__(self, theme: Theme, site: Site, parts: dict[str, Part], rng: Random):
        self.theme = theme
        self.site = site
        self.parts = parts
        self.rng = rng
        self.masses = plan_volumes(site, rng)
        self.stamps: list[Stamp] = []
        self.doors: list[Door] = []
        self.surface: dict[Point, tuple[int, Part]] = {}
        self.occupied: set[Point] = set()
        self.openings: set[Point] = set()
        self.district = DISTRICTS[theme.district]

    def stamp(self, part: Part, x: int, y: int) -> None:
        self.stamps.append({"part": part.id, "x": x, "y": y})

    def structure(self) -> None:
        for index, mass in enumerate(self.masses):
            primary = self.theme.material ^ mass.accent
            material = self.district.materials[primary]
            plinth = self.district.materials[1 - primary]
            for y in range(mass.y, mass.bottom):
                for column in range(mass.w):
                    x = mass.x + column
                    left, right = column == 0, column == mass.w - 1
                    middle = "mA" if (column + y) % 2 == 0 else "mB"
                    if y < mass.eave:
                        edge = "w" if left else "e" if right else ""
                        rim = "n" if y == mass.y else "s" if y == mass.eave - 1 else ""
                        fill = "cA" if (column + y) % 2 == 0 else "cB"
                        part = self.parts[f"deck_{rim + edge or fill}"]
                    elif y == mass.bottom - 1:
                        side = "l" if left else "r" if right else "m"
                        part = self.parts[f"wall_{plinth}_gf_{side}"]
                    else:
                        side = "l" if left else "r" if right else middle
                        band = plinth if y == mass.bottom - 2 and mass.bottom - mass.eave >= 4 else material
                        part = self.parts[f"wall_{band}_{side}"]
                    self.stamp(part, x, y)
                    self.surface[x, y] = (index, part)

    def fits(self, part: Part, mass: int, x: int, y: int, *, roof: bool = False) -> bool:
        for point in self.cells(part, x, y):
            surface = self.surface.get(point)
            if point in self.occupied or surface is None:
                return False
            owner, tile = surface
            if owner != mass or not tile.opaque or tile.role.startswith("deck_") != roof:
                return False
        return True

    @staticmethod
    def cells(part: Part, x: int, y: int) -> set[Point]:
        return {(xx, yy) for xx in range(x, x + part.w) for yy in range(y, y + part.h)}

    def overlay(self, part: Part, x: int, y: int) -> None:
        cells = self.cells(part, x, y)
        if part.role in {"door", "window"}:
            # ModernPartLibrary recognizes door_cavity, while the Carbon indexes declare door.
            if self.openings & cells:
                raise ValueError(f"{self.site.name}: overlapping opening at {(x, y)}")
            self.openings.update(cells)
        self.occupied.update(cells)
        self.stamp(part, x, y)

    def entrances(self) -> list[tuple[int, Door]]:
        frontage = [i for i, mass in enumerate(self.masses) if mass.bottom == self.site.h]
        front = frontage[0] if self.site.topology.startswith("stepped_L") else frontage[-1]
        if len(frontage) == 2 and self.site.entrances == 2:
            order = sorted(frontage, key=lambda i: self.masses[i].w, reverse=True)
        else:
            order = [front] * self.site.entrances

        entries = []
        for slot, index in enumerate(order):
            mass = self.masses[index]
            keys = self.theme.door, self.district.service_door
            if slot:
                keys = keys[::-1]
            for key in keys:
                part = self.parts[key]
                y = self.site.h - part.h
                positions = list(range(mass.x + 1, mass.x + mass.w - part.w))
                center = mass.x + (mass.w - part.w) / 2
                if order.count(index) == 2:
                    center += (-1 if slot == 0 else 1) * (mass.w / 4)
                self.rng.shuffle(positions)
                positions.sort(key=lambda x: abs(x - center))
                x = next((x for x in positions if self.fits(part, index, x, y)), None)
                if x is not None:
                    self.overlay(part, x, y)
                    door = {"x": x, "y": y, "w": part.w, "h": part.h}
                    self.doors.append(door)
                    entries.append((index, door))
                    break
            else:
                raise ValueError(f"{self.site.name}: no supported position for entrance {slot + 1}")
        return entries

    def facade_sign(self, index: int, door: Door) -> None:
        frontage = self.theme.frontage
        mass = self.masses[index]
        entry_center = door["x"] + door["w"] / 2
        above_entry = door["y"] - 1

        if frontage in {"street", "public"}:
            for awning_key in reversed(self.district.awnings):
                awning = self.parts[awning_key]
                x = int(entry_center - awning.w / 2)
                if self.fits(awning, index, x, above_entry):
                    self.overlay(awning, x, above_entry)
                    above_entry -= 1
                    break

        sign = self.parts[self.theme.sign]
        if sign.h == 1:
            xs = sorted(range(mass.x, mass.x + mass.w - sign.w + 1),
                        key=lambda x: abs(x + sign.w / 2 - entry_center))
            candidates = ((x, y) for y in range(above_entry, mass.eave - 1, -1) for x in xs)
        else:
            # Anchor blade signs to an outer column of the facade.
            edges = [mass.x, mass.x + mass.w - 1]
            self.rng.shuffle(edges)
            candidates = ((x, y) for x in edges for y in range(max(mass.eave, above_entry - sign.h + 1),
                                                              mass.eave - 1, -1))
        for x, y in candidates:
            if self.fits(sign, index, x, y):
                self.overlay(sign, x, y)
                return

    def facade_windows(self, index: int, mass: Volume) -> None:
        small, wide = (self.parts[p] for p in self.theme.windows)
        frontage = self.theme.frontage
        usable = mass.w - 2
        if usable < 1:
            return
        # Keep each floor on the same mullion grid. Recessed or narrow wings use single bays.
        bay = wide if usable >= 2 and (frontage in {"street", "public", "formal"} or usable >= 4) else small
        stride = (4 if frontage == "secure" else 3) if bay.w == 2 else 2
        columns = list(range(0, usable - bay.w + 1, stride))
        margin = (usable - columns[-1] - bay.w) // 2
        xs = [mass.x + 1 + margin + x for x in columns]

        for y in range(mass.eave, mass.bottom):
            if frontage == "secure" and (y - mass.eave) % 2 and y < mass.bottom - 1:
                continue
            if y == mass.bottom - 1 and frontage in {"housing", "secure"}:
                continue
            for x in xs:
                if self.fits(bay, index, x, y):
                    self.overlay(bay, x, y)
                elif bay != small:
                    for xx in range(x, x + bay.w):
                        if self.fits(small, index, xx, y):
                            self.overlay(small, xx, y)
                            break

    def rooftop_equipment(self) -> None:
        preferred = self.parts[self.theme.equipment]
        equipment = [part for part in self.parts.values() if part.role == "prop"]
        compact = next(part for part in equipment if part.w == part.h == 1)
        alternatives = [part for part in equipment if part not in (preferred, compact)]
        self.rng.shuffle(alternatives)
        choices = [preferred, compact]
        if self.rng.randrange(3) == 0:
            choices = [*alternatives, *choices]
        for part in choices:
            locations = []
            for index, mass in enumerate(self.masses):
                for y in range(mass.y, mass.eave - part.h + 1):
                    for x in range(mass.x + 1, mass.x + mass.w - part.w):
                        if self.fits(part, index, x, y, roof=True):
                            # Favor a clear front lip and keep equipment inside the rear rim when possible.
                            rim_contacts = 2 * (y + part.h == mass.eave) + (y == mass.y)
                            locations.append((rim_contacts, index, x, y))
            if locations:
                self.rng.shuffle(locations)
                _, index, x, y = min(locations, key=lambda location: location[0])
                self.overlay(part, x, y)
                if self.site.w >= 10 and len(self.masses) > 1 and self.rng.choice((False, True)):
                    self.add_secondary_equipment(compact, index)
                return
        raise ValueError(f"{self.site.name}: no solid deck for rooftop equipment")

    def add_secondary_equipment(self, part: Part, primary: int) -> None:
        candidates = [
            (x, y)
            for (x, y), (index, _) in self.surface.items()
            if index != primary
            and self.masses[index].x < x < self.masses[index].x + self.masses[index].w - 1
            and y < self.masses[index].eave - 1
            and self.fits(part, index, x, y, roof=True)
        ]
        if candidates:
            self.overlay(part, *self.rng.choice(candidates))

    def spec(self, code: str, number: int) -> dict:
        self.structure()
        entries = self.entrances()
        self.facade_sign(*entries[0])
        for index, mass in enumerate(self.masses):
            self.facade_windows(index, mass)
        self.rooftop_equipment()
        return {
            "id": f"cp-bgen-1k-{code}-{number:02d}",
            "nameEn": f"{self.theme.title} – {self.site.name}",
            "nameKo": f"{self.theme.title_ko} · {self.site.name_ko}",
            "category": self.theme.category,
            "interior": {"commercial": "shop", "medical": "clinic", "industrial": "workshop",
                         "residential": "house"}[self.theme.category],
            "width": self.site.w,
            "height": self.site.h,
            "topology": self.site.topology,
            "tags": [self.theme.slug.replace("_", "-"), self.site.topology],
            "stamps": self.stamps,
            "doorEvents": self.doors,
        }


def main() -> None:
    libraries = {district: load_parts(district) for district in DISTRICTS}
    for number, theme in enumerate(PACKS, 1):
        code = f"c{number:03d}"
        buildings = [
            Building(theme, site, libraries[theme.district], Random(f"cyberpunk:{code}:{slot}")).spec(code, slot)
            for slot, site in enumerate(SITES, 1)
        ]
        pack = build_city_pack(CITY, f"{code}_{theme.slug}", code, theme.district, theme.title, buildings)
        print(f"{pack['packId']}: {pack['count']} buildings, {pack['uniqueTilesInPack']} unique tiles", flush=True)


if __name__ == "__main__":
    main()
