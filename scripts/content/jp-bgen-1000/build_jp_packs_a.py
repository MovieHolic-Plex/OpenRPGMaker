"""Compile the first 500 Japanese City buildings from indexed shared parts."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from random import Random

from PIL import Image

from building_gen.assemble import _expand_macro
from building_gen.city_bgen_lib import CityPartLibrary, build_city_pack
from building_gen.combinator import LayeredTileAtlas
from building_gen.modern2000_lib import REPO


@dataclass(frozen=True)
class District:
    name: str
    prefix: str
    roof: str
    walls: tuple[str, str]
    side_door: str
    props: tuple[str, ...]


SHOWA = District("shotengai_showa", "jpc_ss_", "tin", ("tin", "mortar"),
                 "door_wood_glass_1x1", ("prop_ac", "prop_antenna", "prop_vent", "prop_ac_rack_2x1"))
KYOTO = District("kyoto_machiya", "jpc_km_", "kawara", ("shikkui", "koushi"),
                 "door_koushido_1x1", ("prop_kemuridashi", "prop_tenmado_2x1",
                                       "prop_hibukuro_vent", "prop_lantern_turret"))
TOKYO = District("tokyo_zakkyo", "jpc_tz_", "conc", ("ceramic", "conc"),
                 "door_izakaya_1x1", ("prop_water_tank", "prop_penthouse_2x2",
                                       "prop_billboard_2x1", "prop_chiller_2x1"))


@dataclass(frozen=True)
class Theme:
    slug: str
    english: str
    korean: str
    category: str
    interiors: tuple[str, str]
    focus: str
    doors: tuple[str, str]
    displays: tuple[str, str]
    windows: tuple[str, str]
    accents: tuple[str, str]


NARROW = "single_narrow"
WIDE = "wide_storefront"
LEFT = "stepped_L_left"
RIGHT = "stepped_L_right"
COURT = "twin_wing_courtyard"
TOWER = "asymmetric_tower"
SETBACK = "setback_penthouse"
ROW = "rowhouse_twin"

THEMES = (
    (SHOWA, (
        Theme("noodle_alleys", "Ramen Shop|Soba House", "라멘집|소바집", "commercial",
              ("restaurant", "restaurant"), NARROW, ("ramen_noren_2x1", "wood_glass_1x1"),
              ("ramen_2x1", "ramen_2x1"), ("sash_lit", "sash"), ("sign_vert_red_1x2", "awning_red_2x1")),
        Theme("kissaten_bakeries", "Retro Bakery|Kissaten", "복고 빵집|깃사텐", "commercial",
              ("bakery", "cafe"), WIDE, ("shop_slide_2x1", "wood_glass_1x1"),
              ("bakery_2x1", "bakery_2x1"), ("sash", "sash_lit"), ("awning_green_2x1", "awning_red_2x1")),
        Theme("book_stationery", "Bookshop|Stationery Shop", "동네 서점|문구점", "commercial",
              ("shop", "shop"), NARROW, ("shop_slide_2x1", "wood_glass_1x1"),
              ("books_2x1", "books_2x1"), ("sash", "sash"), ("sign_vert_blue_1x2", "sign_fascia_2x1")),
        Theme("fresh_markets", "Fish Market|Produce Market", "생선 시장|청과 시장", "commercial",
              ("shop", "shop"), WIDE, ("shop_slide_2x1", "shop_slide_2x1"),
              ("ramen_2x1", "bakery_2x1"), ("sash", "sash"), ("awning_blue_2x1", "awning_green_2x1")),
        Theme("neighborhood_services", "Barbershop|Dry Cleaner", "이발소|세탁소", "commercial",
              ("shop", "shop"), LEFT, ("wood_glass_1x1", "shop_slide_2x1"),
              ("sash_lit", "sash"), ("sash_lit", "sash"), ("sign_vert_red_1x2", "awning_blue_2x1")),
        Theme("corner_arcades", "Corner Arcade Shop|Covered Arcade Shop", "모퉁이 아케이드 점포|지붕 상점가 점포", "commercial",
              ("shop", "shop"), RIGHT, ("shop_slide_2x1", "shop_slide_2x1"),
              ("bakery_2x1", "books_2x1"), ("sash", "sash_lit"), ("sign_vert_blue_1x2", "sign_fascia_2x1")),
        Theme("shophouse_apartments", "Shopkeeper's Flat|Second-Floor Shophouse", "상인 주택|이층 점포 주택", "residential",
              ("house", "house"), SETBACK, ("wood_glass_1x1", "shop_slide_2x1"),
              ("sash", "books_2x1"), ("sash_lit", "sash"), ("awning_green_2x1", "awning_blue_2x1")),
        Theme("twin_shop_rows", "Twin-Shop Rowhouse|Paired Merchant House", "쌍점포 연립|상인 맞벽 주택", "commercial",
              ("shop", "shop"), ROW, ("shop_slide_2x1", "wood_glass_1x1"),
              ("books_2x1", "bakery_2x1"), ("sash", "sash_lit"), ("sign_fascia_2x1", "awning_red_2x1")),
    )),
    (KYOTO, (
        Theme("tea_wagashi", "Tea House|Wagashi Shop", "찻집|화과자점", "commercial",
              ("cafe", "shop"), WIDE, ("machiya_2x1", "noren_aka_2x1"),
              ("koushi", "koushi_lit"), ("mushiko", "mushiko_2x1"), ("awning_hisashi_2x1", "sign_gaku_2x1")),
        Theme("indigo_izakayas", "Indigo Noren Izakaya|Red Noren Izakaya", "남색 노렌 이자카야|붉은 노렌 이자카야", "commercial",
              ("tavern", "tavern"), NARROW, ("noren_indigo_2x1", "noren_aka_2x1"),
              ("koushi_lit", "koushi_lit"), ("koushi_lit", "sudare"), ("sign_andon_1x1", "sign_kanban_v_1x2")),
        Theme("machiya_townhouses", "Cedar Machiya|Plaster Machiya", "삼나무 마치야|회벽 마치야", "residential",
              ("house", "house"), ROW, ("koushido_1x1", "machiya_2x1"),
              ("koushi", "sudare"), ("koushi", "mushiko"), ("awning_hisashi_2x1", "awning_yoshizu_2x1")),
        Theme("ryokan_inns", "Ryokan Inn|Guest Ryokan", "료칸|전통 숙소", "commercial",
              ("inn", "inn"), COURT, ("machiya_2x1", "noren_indigo_2x1"),
              ("koushi_lit", "koushi"), ("sudare", "mushiko_2x1"), ("sign_gaku_2x1", "sign_andon_1x1")),
        Theme("craft_studios", "Craft Workshop|Pottery Studio", "공예 공방|도예 공방", "commercial",
              ("workshop", "workshop"), LEFT, ("koushido_1x1", "machiya_2x1"),
              ("koushi", "koushi_lit"), ("koushi", "mushiko"), ("sign_gaku_2x1", "awning_yoshizu_2x1")),
        Theme("courtyard_estates", "Courtyard Machiya|Machiya Estate", "중정 마치야|마치야 저택", "residential",
              ("house", "house"), COURT, ("machiya_2x1", "koushido_1x1"),
              ("koushi", "sudare"), ("mushiko_2x1", "mushiko"), ("awning_hisashi_2x1", "sign_andon_1x1")),
        Theme("gion_lanterns", "Gion Lantern Shop|Lantern Teahouse", "기온 등롱점|등롱 찻집", "commercial",
              ("shop", "cafe"), NARROW, ("koushido_1x1", "noren_aka_2x1"),
              ("koushi_lit", "koushi_lit"), ("koushi_lit", "mushiko"), ("sign_andon_1x1", "sign_kanban_v_1x2")),
        Theme("antique_kimono", "Antique Merchant|Kimono Merchant", "골동품점|기모노점", "commercial",
              ("shop", "shop"), RIGHT, ("machiya_2x1", "noren_indigo_2x1"),
              ("koushi_lit", "koushi"), ("mushiko", "sudare"), ("sign_kanban_v_1x2", "sign_gaku_2x1")),
    )),
    (TOKYO, (
        Theme("konbini_drugstores", "24-Hour Konbini|Drugstore", "24시간 편의점|드러그스토어", "commercial",
              ("shop", "pharmacy"), WIDE, ("konbini_2x1", "clinic_2x1"),
              ("curtain_2x1", "curtain_2x1"), ("ribbon", "balc"), ("awning_konbini_2x1", "sign_fascia_2x1")),
        Theme("clinic_dental", "Neighborhood Clinic|Dental Office", "동네 의원|치과", "commercial",
              ("clinic", "clinic"), LEFT, ("clinic_2x1", "clinic_2x1"),
              ("curtain_2x1", "ribbon"), ("ribbon", "louver"), ("awning_steel_2x1", "sign_stack_b_1x2")),
        Theme("pencil_zakkyo", "Pencil Zakkyo Building|Narrow Tenant Tower", "연필형 잡거빌딩|협소 임대 타워", "commercial",
              ("shop", "office"), NARROW, ("izakaya_1x1", "izakaya_1x1"),
              ("lit", "ribbon"), ("balc", "ribbon"), ("sign_stack_1x2", "sign_stack_b_1x2")),
        Theme("corner_neon", "Corner Neon Izakaya|Lantern Tenant Tower", "모퉁이 네온 이자카야|등롱 임대 타워", "commercial",
              ("tavern", "tavern"), TOWER, ("izakaya_1x1", "izakaya_1x1"),
              ("lit", "lit"), ("lit", "balc"), ("sign_neon_1x2", "sign_stack_1x2")),
        Theme("karaoke_arcades", "Karaoke Building|Game Arcade", "가라오케 빌딩|게임센터", "commercial",
              ("karaoke", "arcade"), RIGHT, ("konbini_2x1", "izakaya_1x1"),
              ("lit", "curtain_2x1"), ("lit", "louver"), ("sign_neon_1x2", "sign_fascia_2x1")),
        Theme("office_coworking", "Office Midrise|Coworking Midrise", "중층 사무동|공유 오피스", "commercial",
              ("office", "office"), TOWER, ("clinic_2x1", "konbini_2x1"),
              ("ribbon", "curtain_2x1"), ("ribbon", "curtain_2x1"), ("awning_steel_2x1", "sign_stack_b_1x2")),
        Theme("mansion_slabs", "Apartment Mansion|Residential Slab", "맨션 아파트|판상형 아파트", "residential",
              ("apartment", "apartment"), WIDE, ("clinic_2x1", "izakaya_1x1"),
              ("balc", "louver"), ("balc", "balc"), ("awning_steel_2x1", "awning_steel_2x1")),
        Theme("penthouse_towers", "Stepped Penthouse Tower|Terraced Tenant Tower", "계단형 펜트하우스 타워|테라스 임대 타워", "commercial",
              ("office", "shop"), SETBACK, ("clinic_2x1", "konbini_2x1"),
              ("curtain_2x1", "lit"), ("curtain_2x1", "balc"), ("sign_stack_b_1x2", "sign_stack_1x2")),
        Theme("dual_wing_complexes", "Twin-Wing Commercial Complex|Courtyard Commercial Block", "쌍익 상업 단지|중정 상업동", "commercial",
              ("shop", "shop"), COURT, ("konbini_2x1", "clinic_2x1"),
              ("curtain_2x1", "ribbon"), ("balc", "ribbon"), ("sign_fascia_2x1", "sign_stack_1x2")),
    )),
)

STREET_NAMES = (
    ("Willow", "버드나무"), ("Wisteria", "등나무"), ("Maple", "단풍"), ("Pine", "소나무"),
    ("Plum", "매화"), ("Morning", "아침"), ("Moonrise", "달맞이"), ("Lantern", "등불"),
    ("Streamside", "시냇가"), ("East Gate", "동문"),
)


@dataclass(frozen=True)
class Mass:
    x: int
    top: int
    width: int
    bottom: int  # Exclusive front edge
    roof: int

    @property
    def facade(self) -> int:
        return self.top + self.roof


# Widths and heights vary within each shape. Slots at the ends guarantee both
# scale extremes in every pack, independent of the pack's four featured shapes.
SHAPE_SIZES = {
    NARROW: ((4, 5), (5, 8), (6, 7), (4, 7), (5, 6), (6, 9)),
    WIDE: ((6, 6), (12, 10), (7, 5), (8, 6), (10, 7), (11, 8)),
    LEFT: ((8, 7), (10, 9), (7, 6), (9, 8), (11, 7), (12, 9)),
    RIGHT: ((7, 8), (11, 7), (8, 6), (9, 7), (10, 8), (12, 9)),
    COURT: ((9, 8), (12, 9), (9, 7), (10, 9), (11, 8), (12, 10)),
    TOWER: ((8, 9), (11, 10), (7, 7), (9, 8), (10, 9), (12, 10)),
    SETBACK: ((7, 7), (10, 8), (6, 6), (8, 8), (9, 9), (12, 10)),
    ROW: ((8, 6), (12, 8), (7, 5), (9, 7), (10, 6), (11, 9)),
}


def plan_masses(shape: str, w: int, h: int, rng: Random) -> list[Mass]:
    """Return volumes in back-to-front paint order."""
    depth = rng.randint(3 if w >= 9 and h >= 8 else 2, min(4, h - 3))
    if shape in (NARROW, WIDE):
        return [Mass(0, 0, w, h, depth)]
    if shape in (LEFT, RIGHT, TOWER):
        # The front wing bites into the main roof and projects by one or two
        # cells. For the tower the height difference is deliberately greater.
        front_w = rng.randint(3, min(6, w - 2))
        if shape == TOWER:
            front_w = rng.randint(3, min(5, w - 2))
            offset = rng.randint(3, min(5, h - 3))
        else:
            offset = rng.randint(1, min(3, h - 3))
        overlap = rng.randint(1, min(2, front_w - 2))
        back_w = w - front_w + overlap
        back_setback = min(rng.randint(1, 2), h - depth - 2)
        front_left = shape == LEFT or (shape == TOWER and rng.choice((True, False)))
        back_x, front_x = (w - back_w, 0) if front_left else (0, w - front_w)
        return [Mass(back_x, 0, back_w, h - back_setback, depth),
                Mass(front_x, offset, front_w, h, rng.randint(2, min(3, h - offset - 1)))]
    if shape == COURT:
        # The front two rows stay open between distinct south-facing wings.
        left_w = rng.randint(3, min(4, w - 6))
        right_w = rng.randint(3, min(4, w - left_w - 2))
        inset = rng.randint(1, 2)
        back_bottom = h - rng.randint(2, min(3, h - depth - 1))
        wing_top = rng.randint(1, 2)
        return [Mass(inset, 0, w - 2 * inset, back_bottom, depth),
                Mass(0, wing_top, left_w, h, rng.randint(2, 3)),
                Mass(w - right_w, wing_top + rng.randint(0, 1), right_w, h, rng.randint(2, 3))]
    if shape == SETBACK:
        # A recessed upper volume has shoulders of primary roof on both sides.
        # Its lowest row meets the podium, so no second roof divides the tower.
        upper_w = rng.randint(3, w - 2)
        upper_x = rng.randint(1, w - upper_w - 1)
        front_top = h - rng.randint(3, min(4, h - 2))
        upper_depth = rng.randint(2, min(3, front_top))
        return [Mass(upper_x, 0, upper_w, front_top + 1, upper_depth),
                Mass(0, front_top, w, h, 2)]
    if shape == ROW:
        split = rng.randint(3, w - 3)
        # A shared party-wall line, with two roofs and two full-depth entries.
        first, second = (Mass(0, 0, split, h, depth),
                         Mass(split, rng.randint(0, 1), w - split, h, rng.randint(2, min(3, h - 2))))
        return [first, second]
    raise ValueError(f"Unknown silhouette {shape}")


def span(macro: str, mass: Mass, y: int, stem: str, mids: tuple[str, ...]) -> dict:
    return {"macro": macro, "x": mass.x, "y": y, "w": mass.width,
            "leftW": 1, "rightW": 1, "left": stem + "_l", "right": stem + "_r",
            "mids": [stem + "_" + mid for mid in mids]}


def roof_stamps(district: District, mass: Mass, phase: int) -> list[dict]:
    p = district.prefix
    if district == TOKYO:
        p += "deck_conc_"
        return [{"macro": "deck_9slice", "x": mass.x, "y": mass.top, "w": mass.width, "h": mass.roof,
                 **{edge: p + edge for edge in ("nw", "n", "ne", "sw", "s", "se")},
                 "w_edge": p + "w", "e_edge": p + "e", "center": [p + "cA", p + "cB"]}]
    stamps = []
    for i in range(mass.roof):
        row = "ridge" if i == 0 else "eave" if i == mass.roof - 1 else "slope"
        mids = (("mA", "mB") if (i + phase) % 2 else ("mB", "mA")) if row == "slope" else ("m",)
        stamps.append(span("ridge_span", mass, mass.top + i, p + "roof_" + district.roof + "_" + row, mids))
    return stamps


def make_building(
    district: District, theme: Theme, library: CityPartLibrary,
    code: str, pack_no: int, index: int, shape: str, w: int, h: int,
    rng: Random,
) -> dict:
    p = district.prefix
    masses = plan_masses(shape, w, h, rng)
    if theme.slug == "pencil_zakkyo" and shape == NARROW:
        # The two heights share a four-row deck, leaving four or five stories.
        masses = [Mass(0, 0, w, h, 4)]
    variant = index % 2
    english = theme.english.split("|")[variant]
    korean = theme.korean.split("|")[variant]
    street, street_ko = STREET_NAMES[index // 2]
    stamps = []
    visible: dict[tuple[int, int], tuple[int, str]] = {}
    floors = []
    materials = []
    for i, mass in enumerate(masses):
        wall = district.walls[(index // 2 + pack_no + i) % 2]
        base = district.walls[1 - district.walls.index(wall)]
        materials.append({"upper": wall, "ground": base})
        roof = roof_stamps(district, mass, index + i)
        facade = []
        for y in range(mass.facade, mass.bottom):
            on_ground = y == mass.bottom - 1 and (mass.bottom == h or shape != SETBACK)
            stem = p + "wall_" + (base + "_gf" if on_ground else wall)
            phase = (y - mass.facade + index) % 2
            mids = ("m",) if on_ground else (("mA", "mB") if phase else ("mB", "mA"))
            facade.append(span("wall_span", mass, y, stem, mids))
        stamps.extend(roof + facade)
        for operation in roof + facade:
            for cell in _expand_macro(operation):
                pid = cell["part"]
                assert library.part_roles[pid] == "structural"
                visible[cell["x"], cell["y"]] = (i, pid)
        rows = mass.bottom - mass.facade
        max_floors = 5 if district == TOKYO else 3
        count = min(max_floors, rows)
        if 3 <= rows <= 4 and district != TOKYO and index % 3 != 0:
            count = min(2, rows)
        floors.append(count)

    occupied: set[tuple[int, int]] = set()
    entrances = []

    def size(part: str) -> tuple[int, int]:
        image = library.part_images[p + part]
        return image.width // 16, image.height // 16

    def available(part: str, x: int, y: int, owner: int, *, roof: bool = False) -> bool:
        pw, ph = size(part)
        for ry in range(y, y + ph):
            for rx in range(x, x + pw):
                point = (rx, ry)
                if point in occupied or point not in visible:
                    return False
                i, pid = visible[point]
                if i != owner or (ry < masses[owner].facade) != roof:
                    return False
                if roof and not library.part_cells[pid][0][0][1]:
                    return False
        return True

    def stamp(part: str, x: int, y: int, role: str) -> tuple[int, int]:
        pid = p + part
        assert library.part_roles[pid] == role
        pw, ph = size(part)
        occupied.update((rx, ry) for ry in range(y, y + ph) for rx in range(x, x + pw))
        stamps.append({"part": pid, "x": x, "y": y})
        return pw, ph

    def interior_columns(mass: Mass, part: str) -> range:
        pw, _ = size(part)
        return range(mass.x + 1, mass.x + mass.width - pw)

    def add_entrance(part: str, owner: int, prefer: float) -> int:
        mass = masses[owner]
        if not interior_columns(mass, part):
            part = district.side_door
        y = h - 1
        columns = sorted(interior_columns(mass, part), key=lambda x: abs(x - prefer))
        x = next(x for x in columns if available(part, x, y, owner))
        pw, ph = stamp(part, x, y, "door_cavity")
        entrances.append({"x": x, "y": y, "w": pw, "h": ph})
        return x

    ground = [i for i, mass in enumerate(masses) if mass.bottom == h]
    main = ground[-1] if len(ground) == 1 or variant else ground[0]
    mass = masses[main]
    door = "door_" + theme.doors[variant]
    pw, _ = size(door)
    door_x = add_entrance(door, main, mass.x + (mass.width - pw) / 2 + rng.choice((-1, 0, 1)))
    if len(ground) > 1:
        other = next(i for i in ground if i != main)
        wing = masses[other]
        add_entrance(district.side_door, other, wing.x + (wing.width - 1) / 2)
    elif w >= 8 and index % 3 != 0:
        service = district.side_door
        columns = [x for x in interior_columns(mass, service)
                   if abs(x - door_x) >= 3 and available(service, x, h - 1, main)]
        if columns:
            add_entrance(service, main, max(columns, key=lambda x: abs(x - door_x)))

    accent = theme.accents[variant]
    _, ah = size(accent)
    # Awning/fascia at first-floor head height; blade signs flank the windows.
    if ah == 2:
        columns = (mass.x, mass.x + mass.width - 1)
        y = max(mass.facade, h - 4)
    else:
        columns = sorted(interior_columns(mass, accent), key=lambda x: abs(x - door_x))
        y = h - 2
    for x in columns:
        if available(accent, x, y, main):
            stamp(accent, x, y, "prop_addon")
            break
    else:
        if district == SHOWA:
            fallback = "sign_fascia_2x1"
        elif district == KYOTO:
            fallback = "sign_andon_1x1"
        else:
            fallback = "sign_fascia_2x1"
        x = min(door_x, mass.x + mass.width - size(fallback)[0] - 1)
        if available(fallback, x, h - 2, main):
            stamp(fallback, x, h - 2, "prop_addon")

    for i, mass in enumerate(masses):
        upper = "win_" + theme.windows[(variant + (i != main)) % 2]
        display = "win_" + theme.displays[variant] if i == main else upper
        upper_rows = mass.bottom - mass.facade - 1
        count = floors[i] - 1
        # Align fenestration vertically while leaving a wall band on taller floors.
        rows = [mass.facade + (2 * j + 1) * upper_rows // (2 * count) for j in range(count)]
        rows.append(mass.bottom - 1)
        for y in rows:
            part = display if y == mass.bottom - 1 else upper
            if not interior_columns(mass, part):
                part = upper
            if not interior_columns(mass, part):
                part = "win_" + {SHOWA: "sash", KYOTO: "koushi", TOKYO: "ribbon"}[district]
            pw, _ = size(part)
            columns = list(interior_columns(mass, part))
            if mass.width >= 6:
                spacing = pw + (1 if district != TOKYO or index % 3 == 1 else 0)
                columns = columns[(index // 2 + i) % min(spacing, len(columns))::spacing]
            for x in columns:
                if available(part, x, y, i):
                    stamp(part, x, y, "window")

    props = list(district.props)
    rng.shuffle(props)
    if theme.slug == "penthouse_towers":
        props.remove("prop_penthouse_2x2")
        props.insert(0, "prop_penthouse_2x2")
    prop_count = 0
    for i, mass in enumerate(masses):
        if i > 0 and index % 3 == 1 and prop_count:
            continue
        if i > 0:
            props.append(props.pop(0))
        for part in props:
            rows = range(mass.top, mass.facade)
            if district == TOKYO:
                # Keep prop pixels off the 3px back and 4px front parapets,
                # even on shallow decks that have no center tile row.
                _, top, _, bottom = library.part_images[p + part].getchannel("A").getbbox()
                rows = range(mass.top + (top < 3), mass.facade - (bottom + 3) // 16)
            spots = [(x, y) for y in rows
                     for x in interior_columns(mass, part) if available(part, x, y, i, roof=True)]
            if spots:
                x, y = rng.choice(spots)
                stamp(part, x, y, "prop_addon")
                prop_count += 1
                break
    assert prop_count, (code, index, "no solid roof equipment position")

    return {
        "id": f"jp-bgen-{code}-{index + 1:02d}",
        "nameEn": f"{street} {english}", "nameKo": f"{street_ko} {korean}",
        "category": theme.category, "interior": theme.interiors[variant],
        "width": w, "height": h, "topology": shape, "floors": max(floors), "massFloors": floors,
        "roofDepths": [mass.roof for mass in masses], "wallMixes": materials,
        "doorEvents": sorted(entrances, key=lambda entry: entry["x"]), "stamps": stamps,
        "tags": [theme.slug, shape, english.lower(), korean, f"floors:{max(floors)}"],
    }


def pixel_digest(image: Image.Image) -> str:
    return sha256(image.width.to_bytes(2, "big") + image.tobytes()).hexdigest()


def pack_recipes(
    district: District, theme: Theme, library: CityPartLibrary, number: int, images: dict[str, str],
) -> list[dict]:
    rng = Random(20261208 + number)
    code = f"j{number:03d}"
    slots = [(shape, *size) for shape, sizes in SHAPE_SIZES.items() for size in sizes[:2]]
    slots.extend((theme.focus, *size) for size in SHAPE_SIZES[theme.focus][2:])
    if theme.slug == "pencil_zakkyo":
        # The pencil towers are four or five stories; shorter structures are
        # neighboring blocks in the same pack.
        pencil_sizes = iter(((4, 8), (5, 8), (6, 8), (4, 9), (5, 9), (6, 9)))
        slots = [(s, *next(pencil_sizes)) if s == NARROW else (s, w, h) for s, w, h in slots]
        slots[slots.index((WIDE, 6, 6))] = (WIDE, 6, 5)
    rng.shuffle(slots)
    buildings = []
    atlas = LayeredTileAtlas()
    for index, (shape, w, h) in enumerate(slots):
        # Different recipes can render identically when an opening has no room
        # to appear. Vary the layout until the actual pixels are distinct.
        for _ in range(16):
            building = make_building(district, theme, library, code, number, index, shape, w, h, rng)
            compiled = library.compile_building(building, atlas, check_grounding=False)
            digest = pixel_digest(compiled["image"])
            if digest not in images:
                images[digest] = building["id"]
                buildings.append(building)
                break
        else:
            raise ValueError(f"{building['id']}: could not find a distinct layout")
    return buildings


def main() -> None:
    ids: set[str] = set()
    images: dict[str, str] = {}
    counts: Counter[str] = Counter()
    number = 0
    for district, themes in THEMES:
        library = CityPartLibrary("jp_city", [district.name])
        assert len(library.part_images) == 42
        for theme in themes:
            number += 1
            code = f"j{number:03d}"
            pack_id = f"{code}_{theme.slug}"
            title = " · ".join(theme.korean.split("|"))
            manifest = build_city_pack("jp_city", pack_id, code, district.name, title,
                                       pack_recipes(district, theme, library, number, images))
            for entry in manifest["buildings"]:
                bid = entry["id"]
                assert bid not in ids, f"Duplicate building ID {bid}"
                assert entry["pixelDiff"] == 0 and entry["dualCells"] > 0, bid
                with Image.open(REPO / entry["assembledPng"]) as image:
                    assert images[pixel_digest(image)] == bid, f"{bid}: saved image differs from preview"
                ids.add(bid)
            counts[district.name] += manifest["count"]
            print(f"{pack_id}: {manifest['count']} verified", flush=True)
    assert number == 25 and len(ids) == len(images) == 500
    print(f"{number} packs, {len(ids)} unique buildings: {dict(counts)}")


if __name__ == "__main__":
    main()
