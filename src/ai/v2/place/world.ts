// 조수 v2 게임 세계 — 「게임 하나 만들어 줘」가 게임마다 다른 세계(칩셋 한 벌)에서, 그 세계의 서로 다른 장소 종류로 지어지게 한다.
//
// 왜(2026-11-10 오너 「자꾸 '비슷한' 맵을 만들어내는 조수도 문제」, 같은 날 Terra high 두 판): 요청이 달라도 두 게임 모두
// 버들항 마을 + 버들항 동굴 + author_forest_route{count:4}(세는 맵 6장을 채우는 가장 싼 길)였고 숲길 4장은 서로도 닮았다.
// v2 의 장소 낱말이 village·dungeon·cave·interior 넷뿐이고, 테마 구성기 아홉 벌(compose_*_map)은 v2 에서 닿지 않았다.
// 마을 한 장만 다른 칩셋으로 고르는 풀(villageChipsetPool.ts)은 「마을」 요청에만 걸려 동굴·숲은 버들항에 남았다(사막 마을 옆 초록 숲).
//
// 하는 일(순수 데이터와 순수 함수 — 짓기는 builders/worldPlace.ts, 동사는 verbs.ts):
//   1) 세계 표: 세계마다 칩셋 하나와 장소 종류(kind) 목록. 종류 하나 = 이미 있는 결정론 구성기 호출 하나(새 그림·새 시공기 없음).
//   2) 고르기: 요청이 세계를 말하면 그 세계, 다른 테마 낱말이 있으면 고르지 않고(종전 길), 아무 낱말도 없으면 프로젝트 열쇠 해시로 풀에서 하나.
//   3) 청사진 장소 검사: places[{name, kind}] 가 그 세계의 종류이고 종류가 겹치지 않게 퍼졌는지.
import type { BuildingNeed } from "@/project/kitTier";
import type { GameBlueprint, GameBlueprintPlace } from "@/project/gameBlueprint";
import type { Project } from "@/project/types";
import { isLivedMap } from "@/editor/tools/livedMap";
import { DESERT_SETTLEMENT, desertProgramSize, type DesertKind } from "@/project/desertEastComposer";
import type { SettlementDecl, SettlementProgram } from "@/project/settlementProgram";
import { projectKeyHash } from "@/ai/villageChipsetPool";
import type { PlaceSpec } from "../shared/types";
import { declaredTurn } from "../request/declaration";
import { FANTASY_WORDS, fitsAnyWorld } from "../request/genre";
import { MVP_PLACES } from "../judge/blueprintScale";

const matchesExplicitWorldId = (text: string, id: string): boolean => {
  const low = text.trim().toLowerCase();
  return low === id || low.includes(id);
};

const worldNamed = (id: string) => (text: string): boolean =>
  declaredTurn(text)?.world === id || matchesExplicitWorldId(text, id);

export interface DoorMatcher {
  readonly kits: readonly string[];
  test(kit: string): boolean;
}

const doorKits = (...kits: readonly string[]): DoorMatcher => ({
  kits,
  test: (kit: string) => {
    const low = kit.trim().toLowerCase();
    return low.length > 0 && kits.some((k) => low === k || low.includes(k));
  },
});

/** 구성기 호출 하나로 짓는 종류 — 맵 크기는 구성기가 받는 크기(실내는 방 크기 그대로). */
interface ComposedKind {
  /** 구성기에 넘기는 값(style·kind 인자). */
  readonly value: string;
  readonly size: readonly [number, number];
  /** 세계의 기본 구성기와 다른 도구(사막 실내 compose_desert_east_room · 방 구성 도구 ROOM_PROGRAM_TOOL). */
  readonly tool?: string;
}

/**
 * 방 구성 도구 — 그 칩셋의 방 견본으로 «예제 방 구성»(value = layout.program) 하나를 짓는다. 맵은 도구가 스스로 만들고 크기도 방 구성이 정한다
 * (size 는 모델 카드와 «가장 작은 방» 고르기에 쓰는 그 구성의 실제 크기). 전국·에도처럼 방 구성기가 따로 없고 방 견본만 있는 칩셋의 실내 종류가 쓴다.
 */
export const ROOM_PROGRAM_TOOL = "build_hand_interior_room";

export interface WorldKind {
  readonly id: string;
  /** 함수가 장소 이름을 지어야 할 때 쓰는 한국어 이름. */
  readonly ko: string;
  /** 모델 카드에 싣는 영어 한 줄. */
  readonly about: string;
  readonly indoor?: true;
  /** 싸움·보스가 어울리는 곳. */
  readonly danger?: true;
  /** 실내 종류: 이름 없는 «누구의 집» 요청이 받는 살림집(make_place) — 없으면 가장 작은 방. 가게 앞채(마치야)가 농가보다 한 줄 작아 촌장 집이 가게가 되지 않게. */
  readonly home?: true;
  /** 실내 종류: 이 방으로 들어가는 문이 어느 집 문인가(구성기가 돌려주는 집 키트 id 에 맞춘다). */
  readonly door?: DoorMatcher;
  /**
   * 실내 종류: 땅 밑에 있는 방이다 — 바깥 맵에서는 내려가는 길(해치·바닥 계단: 땅에 얹는 …-down 계단 키트, place/stairLinks.stampWayDown)로 들어간다.
   * 그 칩셋에 그런 키트가 없으면 예전처럼 door 의 건물 문. 장소 이름의 «지하» 를 읽지 않으려고 종류에 적는다.
   */
  readonly below?: true;
  /** 구성기로 짓는다. 없으면 spec 으로 종전 빌더(버들항 마을·던전·실내)가 짓는다. */
  readonly compose?: ComposedKind;
  readonly spec?: Pick<PlaceSpec, "type"> & Partial<PlaceSpec>;
  /**
   * 실내 종류: 이 장소가 들어설 바깥 건물 — 안의 방 종류(kinds)·크기 단(tiers)·갈래(cat). 청사진에 이 종류의 장소가 있으면 마을 빌더가 그 쓰임·단의 킷을 세우고
   * (킷 태그 tier:·interior:·cat:, src/project/kitTier.ts) 그 장소는 그 건물의 문에 달린다. 장소 이름·요청 낱말이 아니라 장소 종류가 정한다.
   */
  readonly building?: BuildingNeed;
}

export interface WorldSetting {
  readonly id: string;
  readonly tilesetId: string;
  /** 모델 카드 제목(영어). */
  readonly name: string;
  readonly ko: string;
  /** 세계 한 줄(영어) — 분위기와 어울리는 이야기 재료. */
  readonly pitch: string;
  /** 요청이 이 세계를 말하나. */
  readonly named: (text: string) => boolean;
  /** 낱말 없는 요청의 풀: fantasy = 판타지 요청도, open = 장르 낱말이 전혀 없을 때만, named = 요청이 말했을 때만. */
  readonly pool: "fantasy" | "open" | "named";
  /** 이 세계의 구성기(종류마다 value 만 다르다). newMap = 구성기가 칩셋·크기를 맞춘 새 맵을 스스로 만든다. */
  /** exits: 그 구성 도구가 `exits`(다른 맵으로 나가는 변까지 길 내기)를 받는가. */
  readonly composer?: { readonly tool: string; readonly param: "style" | "kind" | "space" | "place" | "id"; readonly newMap?: true; readonly exits?: true };
  /**
   * 목적표로 짓는 세계(place/program.ts): 번들의 선언(역할·키트·방), 목적표가 정하는 맵 크기, 그리고 모델 카드에 없는 실내 종류의 방 크기
   * (가게 10×8 은 세는 맵이 못 되어 kinds 에 없지만 목적표가 짓는 가게 안은 이 크기로 짓는다). 없으면 그 세계는 예전처럼 고정 크기로 짓는다.
   */
  readonly program?: {
    readonly decl: SettlementDecl;
    readonly size: (kindValue: string, program: SettlementProgram) => { readonly w: number; readonly h: number };
    readonly roomTool?: string;
    readonly rooms?: Readonly<Record<string, readonly [number, number]>>;
  };
  readonly kinds: readonly WorldKind[];
  /** 이 세계 사람들의 옷을 가리키는 칩 꼬리표 — 그 꼬리표의 칩은 이 세계에서 그냥 주민으로 선다(place/people). */
  readonly dress?: string;
  /**
   * 이 세계의 야외 구성기가 정적 스냅샷 복붙(`import_region_reference`)뿐이라,
   * `build_places`가 야외 장소를 자동 복붙하지 않고 모델이 `make_place` + `spec.villageCanvas`로
   * 직접 설계하게 요구하는 세계(예: `joseon_baram`). 정적 스냅샷은 참고 패턴·명시적 `preset` 요청 전용이다.
   */
  readonly staticOutdoor?: true;
}

const out = (id: string, ko: string, about: string, size: readonly [number, number], flags: { danger?: true; value?: string } = {}): WorldKind =>
  ({ id, ko, about, ...(flags.danger ? { danger: true as const } : {}), compose: { value: flags.value ?? id, size } });
const room = (id: string, ko: string, about: string, size: readonly [number, number], door: readonly string[], flags: { danger?: true; home?: true; below?: true; value?: string; tool?: string } = {}): WorldKind =>
  ({ id, ko, about, indoor: true, door: doorKits(...door), ...(flags.danger ? { danger: true as const } : {}), ...(flags.home ? { home: true as const } : {}), ...(flags.below ? { below: true as const } : {}), compose: { value: flags.value ?? id, size, ...(flags.tool ? { tool: flags.tool } : {}) } });
const classic = (id: string, ko: string, about: string, spec: WorldKind["spec"], flags: { indoor?: true; danger?: true; building?: BuildingNeed } = {}): WorldKind => ({ id, ko, about, ...flags, spec });

/** 세계 표. 방 크기는 구성기가 짜는 크기 그대로(100칸 미만 방은 세는 맵이 못 되어 싣지 않는다: 사우나 11×9·사막 가게 10×8). 찻집은 13×9 에서만 짜진다(12×9 는 문에서 안 닿는 바닥이 남는다 — scripts/qa/assistant-v2/worldProbe.mts 로 잰다). */
export const WORLDS: readonly WorldSetting[] = [
  {
    id: "beodeul", tilesetId: "beodeul_city", name: "Beodeul — green medieval countryside", ko: "버들항", pool: "fantasy", named: worldNamed("beodeul"),
    pitch: "Rivers, farms and old stone under a mild sky; trouble comes up from below — mines, catacombs, forgotten temples.",
    kinds: [
      classic("village", "강가 마을", "farm village by a river (houses, plaza)", { type: "village", theme: "river", size: "small" }),
      classic("port", "포구 마을", "fishing port on the coast", { type: "village", theme: "coast", size: "small" }),
      classic("swamp-village", "늪지 마을", "stilt village in a swamp", { type: "village", theme: "swamp", size: "small" }),
      classic("cave", "동굴", "natural cave", { type: "cave", size: "small" }, { danger: true }),
      classic("mine", "폐광", "abandoned mine with rails", { type: "dungeon", theme: "mine", size: "small" }, { danger: true }),
      classic("catacomb", "지하 묘지", "catacombs under the land", { type: "dungeon", theme: "catacomb", size: "small" }, { danger: true }),
      classic("temple", "옛 신전", "ruined temple", { type: "dungeon", theme: "temple", size: "small" }, { danger: true }),
      classic("deep-forest", "깊은 숲", "forest maze of clearings", { type: "dungeon", theme: "forest", size: "small" }, { danger: true }),
      classic("tower", "마법사의 탑", "wizard tower going up", { type: "dungeon", theme: "tower", size: "small" }, { danger: true }),
      // 실내(손 도트 실내 — 방은 모델이 설계한다). 없으면 «촌장의 집»·«여관» 이 바깥 종류(포구·늪지 마을)로 메워졌다(2026-11-10 검토).
      classic("house", "집 안", "inside of a house (a named person's home)", { type: "interior", size: "small" }, { indoor: true }),
      classic("inn", "여관", "inn or tavern common room", { type: "interior", size: "small" }, { indoor: true, building: { kinds: ["tavern"], tiers: ["medium", "large"] } }),
      classic("shop", "가게", "shop, smithy or workshop", { type: "interior", size: "small" }, { indoor: true }),
      // 큰 건물(2026-11-16 크기 단): 이 종류의 장소가 청사진에 있으면 마을에 그 건물이 서고 안은 방 여럿으로 지어진다(interiorTier.ts).
      classic("hall", "회관", "guild hall or town hall (big public building)", { type: "interior", size: "large" }, { indoor: true, building: { kinds: ["great_hall", "waiting_room"], tiers: ["large", "xlarge"] } }),
      classic("church", "성당", "church or cathedral", { type: "interior", size: "large", zones: [{ kind: "chapel" }] }, { indoor: true, building: { kinds: ["chapel"], tiers: ["large", "xlarge"] } }),
      classic("castle", "성", "castle keep (throne hall, towers, cells)", { type: "interior", size: "large", zones: [{ kind: "great_hall" }] }, { indoor: true, building: { kinds: ["great_hall"], tiers: ["xlarge"], cat: "castle" } }),
    ],
  },
  {
    id: "snow_north", tilesetId: "snow_north", name: "Snowbound North", ko: "북방 설원", pool: "fantasy", named: worldNamed("snow_north"),
    pitch: "Log villages behind palisades, frozen lakes and ice caves; long winters, hearth stories, things sleeping under the ice.",
    composer: { tool: "compose_snow_north_map", param: "style", newMap: true, exits: true },
    kinds: [
      out("village", "눈 덮인 마을", "sprawling alpine log village & cathedral quarter inside a palisade (houses with doors)", [76, 56]),
      out("market", "겨울 장터", "long winter market avenue with stalls and warm hearths", [84, 44]),
      out("lake", "얼어붙은 호수", "expansive frozen lake shore with ice-fishing huts and pine ridges", [72, 54]),
      out("ice-cliff", "얼음 절벽", "tall snowy mountain ascent climbing to an ice cave mouth", [52, 78], { value: "cave", danger: true }),
      room("cabin", "통나무 오두막", "one-room log cabin", [12, 10], ["cabin"]),
      room("longhall", "회관", "chieftain's long hall with a hearth", [20, 12], ["meadhall", "citadel"]),
      room("tavern", "선술집", "mead tavern", [16, 12], ["meadhall", "smokehouse"]),
      room("ice-cave", "얼음 동굴", "inside of the ice cave", [18, 12], ["ice-cave"], { danger: true }),
    ],
  },
  {
    id: "desert_east", tilesetId: "desert_east", name: "Desert of the East", ko: "사막 동방", pool: "fantasy", named: worldNamed("desert_east"), dress: "이국적",
    pitch: "Oasis towns, bazaars and a sultan's palace on the sand, with pyramids and sealed tombs beyond; caravans, bargains, curses.",
    composer: { tool: "compose_desert_east_map", param: "kind", exits: true },
    program: { decl: DESERT_SETTLEMENT, size: (kind, program) => desertProgramSize(kind as DesertKind, program), roomTool: "compose_desert_east_room", rooms: { shop: [10, 8] } },
    kinds: [
      out("oasis", "오아시스 마을", "adobe village around an oasis pond", [44, 36]),
      out("bazaar", "바자르", "crowded market street of stalls", [46, 34]),
      out("caravanserai", "대상 숙소", "walled caravan inn yard", [40, 34]),
      out("palace", "궁전", "palace grounds with gardens", [48, 40]),
      out("pyramid", "피라미드 유적", "pyramid ruins in the dunes", [48, 38], { danger: true }),
      room("teahouse", "찻집", "tea house", [13, 9], ["shop"], { tool: "compose_desert_east_room" }),
      room("inn", "여관", "inn room", [12, 9], ["-2f", "adobe-5"], { tool: "compose_desert_east_room" }),
      room("hammam", "목욕탕", "bath house", [12, 10], ["dome"], { tool: "compose_desert_east_room" }),
      room("throne-hall", "알현실", "palace audience hall", [16, 13], ["palace"], { value: "palace_hall", tool: "compose_desert_east_room" }),
      room("tomb", "묘실", "burial chamber inside the pyramid", [13, 16], ["pyramid"], { tool: "compose_desert_east_room", danger: true }),
    ],
  },
  {
    id: "pirate_isles", tilesetId: "pirate_isles", name: "Pirate Isles", ko: "해적 군도", pool: "fantasy", named: worldNamed("pirate_isles"),
    pitch: "Tropical islands, a rowdy harbor, a fort and wrecks on the reef; maps, mutiny and buried things.",
    composer: { tool: "compose_pirate_isles_map", param: "kind", exits: true },
    kinds: [
      out("harbor", "해적 항구", "sprawling multi-pier pirate port town with market wharf and hilltop tavern", [82, 58]),
      out("deck", "해적선 갑판", "open main deck of a pirate galleon at sea with carved hull bulwarks, bowsprit prow, black-sail mainmast, brass helm wheel, cannons and stern quarterdeck cabin", [52, 32]),
      out("beach", "야자 해변", "long palm coastline highway with fishing huts and tide pools", [96, 44]),
      // 마을 밖 열린 땅 — 없으면 «들판» 요청이 항구로 지어졌다(2026-11-11 map-vqa 깔기 village-to-field).
      out("field", "들판", "expansive coastal headland road winding past cliffs, groves and a watch hut", [88, 46]),
      out("fort", "요새", "grand stone coastal citadel with bastions and cannon ramparts", [74, 58], { danger: true }),
      out("wreck", "난파선 암초", "shipwreck on a reef", [46, 36], { danger: true }),
      room("ship", "해적선 선실·선창", "below-deck interior of a pirate ship (captain's cabin, crew quarters, galley, hold, gundeck)", [36, 26], ["ship-stern-cabin", "cargo-hatch", "harbor-office", "warehouse"]),
      room("tavern", "해적 술집", "tavern interior", [26, 20], ["tavern"]),
      room("hut", "오두막", "beach hut interior", [14, 12], ["hut"]),
      room("cave", "보물 동굴", "sea cave with treasure", [30, 24], ["cave"], { danger: true }),
    ],
  },
  {
    id: "sky_island", tilesetId: "sky_island", name: "Sky Islands", ko: "하늘섬", pool: "fantasy", named: worldNamed("sky_island"),
    pitch: "Islands floating over a sea of clouds, joined by rope bridges and airships; old shrines, wind, things falling from above.",
    composer: { tool: "compose_sky_island_map", param: "style" },
    kinds: [
      out("village", "하늘 마을", "village on a floating island", [50, 34]),
      out("dock", "비공정 부두", "airship dock", [52, 30]),
      out("archipelago", "섬 사슬", "chain of small islands and bridges", [54, 42]),
      out("shrine", "신전 섬", "shrine island", [46, 40], { danger: true }),
      room("cottage", "오두막", "cottage interior", [19, 16], ["cottage"], { value: "room-cottage" }),
      room("cabin", "비공정 선실", "airship cabin", [20, 15], ["dockhouse", "lighthouse"], { value: "room-cabin" }),
      room("observatory", "천문대", "observatory room (non-rectangular bay/L/two-room/split-wing/stepped; pass spec.features or zones[].anchors to pick furniture)", [22, 18], ["observatory"], { value: "room-observatory" }),
      room("shrine-hall", "신전 안", "inner hall of the shrine", [21, 19], ["shrine"], { value: "room-shrine", danger: true }),
    ],
  },
  {
    id: "steampunk_city", tilesetId: "steampunk_city", name: "Steam City", ko: "증기 도시", pool: "open", named: worldNamed("steampunk_city"),
    pitch: "Brick streets under smoke, factories, canals and airship moorings; inventors, strikes, machines that should not run.",
    composer: { tool: "compose_steampunk_city_map", param: "style", newMap: true },
    kinds: [
      out("street", "증기 도시 거리", "grand multi-district Victorian steam city of modular buildings, shops, canals and clocktower", [84, 60]),
      out("industrial", "공장 지대", "sprawling foundry highway with boiler houses, steam trains and chimneys", [96, 48], { danger: true }),
      out("dock", "운하·비공정 부두", "long stone canal dock, mooring spire and brass airship moorings", [88, 46]),
      room("inn", "여관 안", "Victorian inn lobby and guest suite", [13, 16], ["inn", "hotel", "house"], { value: "sp-inn", tool: ROOM_PROGRAM_TOOL, home: true }),
      room("tavern", "선술집 안", "brass taproom and velvet snug lounge", [14, 16], ["tavern", "pub", "bakery"], { value: "sp-tavern", tool: ROOM_PROGRAM_TOOL }),
      room("workshop", "시계태엽 공방 안", "clockwork inventor workshop and blueprint study", [13, 15], ["workshop", "gears", "forge", "clock"], { value: "sp-workshop", tool: ROOM_PROGRAM_TOOL }),
      room("lab", "전류·연금 연구실 안", "voltaic tesla laboratory and alchemical chamber", [13, 15], ["apoth", "lab", "conservatory", "observatory"], { value: "sp-lab", tool: ROOM_PROGRAM_TOOL }),
      room("boiler-room", "지하 보일러실 안", "riveted boiler furnace room and coal bunker below the street", [13, 15], ["boiler", "pump", "warehouse"], { value: "sp-boiler-room", tool: ROOM_PROGRAM_TOOL, danger: true, below: true }),
      room("engine-room", "터빈 기관실 안", "steam turbine hall and pressure valve control room", [14, 15], ["factory", "station", "power"], { value: "sp-engine-room", tool: ROOM_PROGRAM_TOOL, danger: true }),
      room("airship-cabin", "비공정 함교·선실 안", "brass airship helm bridge and navigation chart cabin", [13, 16], ["airship", "mooring", "dock"], { value: "sp-airship-cabin", tool: ROOM_PROGRAM_TOOL }),
    ],
  },
  {
    id: "prehistoric", tilesetId: "prehistoric", name: "Primeval World", ko: "선사 시대", pool: "open", named: worldNamed("prehistoric"),
    pitch: "Tribal huts around a fire, swamps, a smoking volcano and a valley of giant bones; hunts, spirits and omens.",
    composer: { tool: "compose_prehistoric_map", param: "style", newMap: true, exits: true },
    kinds: [
      out("village", "부족 마을", "tribal village around a bonfire", [48, 36]),
      out("fossil", "화석 계곡", "valley of giant fossils", [46, 34]),
      out("swamp", "늪", "swamp of reeds and mud", [44, 34], { danger: true }),
      out("volcano", "화산 기슭", "foot of a volcano with lava", [44, 34], { danger: true }),
      room("chieftain-hut", "족장 움집", "chieftain's hut", [16, 13], ["chief"]),
      room("shaman-hut", "주술사 움집", "shaman's hut", [13, 11], ["tipi"]),
      room("cave-dwelling", "동굴 거처", "cave home with paintings", [18, 13], ["cave-mouth"]),
      room("cave-gallery", "벽화 동굴", "deep painted cave", [24, 12], ["cave-mouth"], { danger: true }),
    ],
  },
  {
    id: "sengoku_edo", tilesetId: "sengoku_edo", name: "Sengoku · Edo Japan", ko: "전국·에도", pool: "open", named: worldNamed("sengoku_edo"),
    pitch: "Castle towns, inn streets, samurai estates and temples; duty, rivalry and night visitors.",
    composer: { tool: "compose_sengoku_edo_map", param: "style" },
    kinds: [
      out("village", "농촌 마을", "farm village with paddies", [54, 42]),
      out("castle-town", "성하 마을", "town below the castle", [56, 48], { value: "castle_town" }),
      out("inn-street", "여관 거리", "post-town inn street", [56, 40], { value: "inn_street" }),
      out("samurai", "무가 저택", "samurai estate", [52, 36]),
      out("temple", "절", "temple grounds", [54, 38]),
      out("castle", "성", "castle keep and yard", [44, 38], { danger: true }),
      // 실내 — 방 구성기는 없고 손으로 짠 방 견본의 «방 구성» 여섯(src/assets/sengokuEdoRoomTemplates.json programs)을 방 구성 도구로 짓는다. 없을 때는
      // «촌장 집» 이 «실내 종류 없음» 으로 거절되고 턴이 질문으로 끝났다(2026-11-12 Haiku). 여관 2층(ryokan-2f)은 거리 문이 아니라 계단으로 가는 층이라 싣지 않는다.
      room("farmhouse", "농가 안", "farmhouse: hearth room and earthen kitchen", [11, 15], ["minka"], { value: "minka", tool: ROOM_PROGRAM_TOOL, home: true }),
      room("townhouse", "마치야 안", "merchant townhouse: shop front and kitchen", [11, 14], ["machiya", "shop", "smithy"], { value: "machiya", tool: ROOM_PROGRAM_TOOL }),
      room("inn", "여관 안", "inn ground floor: guest room, kitchen, bath", [10, 21], ["ryokan", "onsen"], { value: "ryokan-1f", tool: ROOM_PROGRAM_TOOL }),
      room("samurai-house", "무가 저택 안", "samurai residence: tatami rooms, tea room, study", [16, 14], ["samurai-house", "goten"], { tool: ROOM_PROGRAM_TOOL }),
      room("dojo", "도장 안", "sword school hall with a study", [13, 16], ["dojo"], { tool: ROOM_PROGRAM_TOOL }),
      room("castle-hall", "성 알현실", "castle audience hall with a waiting room", [21, 10], ["castle-keep"], { tool: ROOM_PROGRAM_TOOL }),
    ],
  },
  {
    id: "sf_station", tilesetId: "sf_station", name: "Orbital Station", ko: "우주 정거장", pool: "open", named: worldNamed("sf_station"),
    pitch: "A station lobby, orbital decks, a research lab and a moon base; malfunctions, quarantine, signals from outside.",
    composer: { tool: "compose_sf_station_map", param: "kind" },
    kinds: [
      out("station", "정거장", "space station decks (lobby, quarters)", [44, 32]),
      out("street", "콜로니 거리", "colony concourse street", [48, 30]),
      out("lab", "연구 기지", "research base", [40, 30], { danger: true }),
      out("moonbase", "달 기지", "moon base on the surface", [48, 32], { danger: true }),
    ],
  },
  {
    id: "cyberpunk_city", tilesetId: "cyberpunk_city", name: "Cyberpunk Neon Megacity", ko: "사이버펑크 시티", pool: "open", named: worldNamed("cyberpunk_city"),
    pitch: "Rain-slicked neon avenues, street-food night markets, tangled Kowloon alleys, megacorp towers, ripperdoc clinics and netrunner bunkers; chrome implants, data heists and corporate enforcers.",
    composer: { tool: "compose_cyberpunk_city_map", param: "style" },
    kinds: [
      out("neon-avenue", "네온 중심 대로", "rain-slicked neon avenue lined with 3/4 cyber storefronts, spinners and skybridges", [54, 40], { value: "neon_avenue" }),
      out("night-market", "사이버 야시장 거리", "bustling neon street-food market with ramen, yakitori, boba and cyberware stalls", [50, 38], { value: "night_market" }),
      out("kowloon-alley", "구룡 뒷골목 슬럼", "dense back-alley blocks with overhead cable gantries, capsule habs and black-market dens", [48, 38], { value: "kowloon_alley", danger: true }),
      out("megacorp-plaza", "메가코프 본사 광장", "sleek corporate tower plaza with holographic totems, synth-turf planters and checkpoints", [54, 42], { value: "megacorp_plaza", danger: true }),
      out("canal-docks", "네온 배수 운하 부두", "industrial neon coolant canal with steel catwalk bridges, cargo drones and warehouses", [52, 40], { value: "canal_docks" }),
      out("cyber-mall", "사이버 아케이드 상가", "neon commercial arcade of clubs, VR parlors, pawnshops and clinics", [50, 38], { value: "cyber_mall" }),
      room("capsule-hab", "캡슐 햅 숙소 안", "compact Kowloon capsule apartment and neon alley lounge", [12, 15], ["hab", "capsule", "apt", "kowloon"], { value: "cp-capsule-hab", tool: ROOM_PROGRAM_TOOL, home: true }),
      room("ripperdoc", "리퍼닥 클리닉 안", "underground cyberware operating clinic and recovery ward", [13, 15], ["ripperdoc", "clinic", "med"], { value: "cp-ripperdoc", tool: ROOM_PROGRAM_TOOL }),
      room("neon-club", "네온 나이트클럽 안", "pulsing synthwave dancehall and crimson VIP bar", [14, 17], ["club", "bar", "arcade"], { value: "cp-neon-club", tool: ROOM_PROGRAM_TOOL }),
      room("netrunner-den", "넷러너 해커 벙커 안", "ice-bath netrunner rig bunker and encrypted server vault", [13, 15], ["netrunner", "data", "server", "pawn"], { value: "cp-netrunner-den", tool: ROOM_PROGRAM_TOOL, danger: true }),
      room("megacorp-lobby", "메가코프 타워 로비 안", "corporate security atrium and executive hologram suite", [14, 16], ["megacorp", "corp", "tower", "bank", "hq"], { value: "cp-megacorp-lobby", tool: ROOM_PROGRAM_TOOL, danger: true }),
      room("ramen-bar", "심야 네온 라멘 바 안", "steaming cyber ramen counter hall and back kitchen", [12, 15], ["ramen", "noodle", "market", "diner"], { value: "cp-ramen-bar", tool: ROOM_PROGRAM_TOOL }),
    ],
  },
  {
    id: "wasteland", tilesetId: "wasteland_ruins", name: "Wasteland", ko: "황무지", pool: "named", named: worldNamed("wasteland"),
    pitch: "A survivors' settlement, a shanty town and a ruined city; scarcity, barricades, what is left of the old world.",
    composer: { tool: "compose_wasteland_map", param: "kind" },
    kinds: [
      out("settlement", "생존자 정착지", "walled survivors' settlement", [50, 38]),
      out("shanty", "판잣집 촌", "shanty town", [48, 36]),
      out("ruined-city", "폐허 도시", "ruined city blocks", [52, 38], { danger: true }),
    ],
  },
  {
    id: "wizarding_world", tilesetId: "wizarding_world", name: "School of Witchcraft & Wizardry", ko: "마법 학교", pool: "fantasy", named: worldNamed("wizarding_world"),
    pitch: "A gothic stone castle courtyard, snow-dusted Hogsmeade shops, an outdoor Quidditch pitch, Black Lake boathouse, house dormitories and potion dungeons; classes, rivalries and vanished professors.",
    composer: { tool: "compose_wizarding_world_map", param: "style" },
    kinds: [
      out("courtyard", "호그와트 성채 중정", "gothic castle courtyard with great hall, clocktower, astronomy tower, conservatory and fountain", [54, 44], { value: "castle_courtyard" }),
      out("hogsmeade", "호그스미드 상점가", "snow-dusted wizard shopping street with sweetshop, butterbeer pub, wandmaker and apothecary", [56, 42], { value: "hogsmeade_village" }),
      out("quidditch", "퀴디치 경기장", "outdoor quidditch pitch with four house spectator towers and triple goal hoops", [54, 42], { value: "quidditch_pitch" }),
      out("boathouse", "검은 호수 선착장", "black lake shore with viaduct stone bridge, gothic boathouse and lantern rowboats", [52, 42], { value: "black_lake" }),
      out("forest", "금지된 숲 가장자리", "forbidden forest edge with gamekeeper hut, giant pumpkin patch, whomping willow and horseless coaches", [52, 42], { value: "forbidden_forest", danger: true }),
      out("greenhouse-yard", "약초학 온실 정원", "herbology glass conservatory complex and apothecary courtyard", [50, 40], { value: "greenhouse_grounds" }),
      room("great-hall", "성채 대연회장 안", "candlelit great hall with four-house banners, sorting lectern, feast tables and portrait corridor", [16, 18], ["great-hall"], { value: "wz-great-hall", tool: ROOM_PROGRAM_TOOL }),
      room("dorm", "기숙사 침실 안", "house dormitory with crimson four-poster beds, trunks and fireplace lounge", [13, 16], ["clocktower", "astronomy-tower", "hagrid-hut"], { value: "wz-dorm", tool: ROOM_PROGRAM_TOOL, home: true }),
      room("common-room", "기숙사 휴게실 안", "house common room with green-flame hearth, velvet sofas, wizard chess and study", [13, 16], ["clocktower", "astronomy-tower", "great-hall"], { value: "wz-common-room", tool: ROOM_PROGRAM_TOOL }),
      room("potions", "지하 마법약 교실 안", "dungeon potions laboratory with emerald cauldrons, glowing vial cabinets and reagent store", [14, 16], ["apothecary-magic", "boathouse", "clocktower"], { value: "wz-potions", tool: ROOM_PROGRAM_TOOL, danger: true }),
      room("library", "마법 도서관·천문실 안", "chained grimoire library stacks with banker lamps and astronomy orrery study", [14, 16], ["astronomy-tower", "tome-scroll-shop", "great-hall"], { value: "wz-library", tool: ROOM_PROGRAM_TOOL, danger: true }),
      room("greenhouse", "약초학 온실 안", "glass conservatory with mandrake potting benches and glowing herb planters", [14, 16], ["greenhouse", "hagrid-hut"], { value: "wz-greenhouse", tool: ROOM_PROGRAM_TOOL }),
      room("infirmary", "성채 병동 안", "castle hospital wing with white iron ward beds, folding screen and healer office", [14, 16], ["clocktower", "great-hall"], { value: "wz-infirmary", tool: ROOM_PROGRAM_TOOL }),
      room("owlery", "부엉이 우편탑 안", "owlery tower roost and parchment post counter", [13, 16], ["owl-post-tower"], { value: "wz-owlery", tool: ROOM_PROGRAM_TOOL }),
      room("honeydukes", "허니듀크 과자점 안", "pastel sweetshop packed with candy jars, tasting tables and backroom", [13, 16], ["honeydukes", "joke-shop"], { value: "wz-honeydukes", tool: ROOM_PROGRAM_TOOL }),
      room("wandshop", "지팡이·마도서 상점 안", "wandmaker parlor stacked with ribboned wand boxes and tome archive", [13, 16], ["wand-shop", "tome-scroll-shop", "joke-shop"], { value: "wz-wandshop", tool: ROOM_PROGRAM_TOOL }),
      room("three-broomsticks", "스리브룸스틱스 주점 안", "warm butterbeer tavern with oak keg bar, hearth and booths", [14, 16], ["three-broomsticks", "boathouse", "hagrid-hut"], { value: "wz-three-broomsticks", tool: ROOM_PROGRAM_TOOL }),
    ],
  },
  {
    id: "gothic_manor", tilesetId: "gothic_manor", name: "Gothic Manor & Graveyard", ko: "고딕 저택", pool: "named", named: worldNamed("gothic_manor"),
    pitch: "An iron-fenced manor in the fog, a chapel graveyard and a cursed gallery; family secrets, candlelight and things stirring in the crypt.",
    composer: { tool: "build_gothic_place", param: "place", newMap: true },
    kinds: [
      out("manor-grounds", "흉가 저택과 정원", "iron-fenced manor grounds with carriage house and greenhouse", [42, 34]),
      out("graveyard", "공동묘지와 예배당", "foggy cemetery with chapel, mausoleum and crypt", [38, 32], { danger: true }),
      out("gallery-plaza", "미술관 앞마당", "gothic art gallery forecourt", [36, 28]),
      room("hall", "저택 현관 홀", "grand manor entrance hall with stairs", [16, 12], ["manor"]),
      room("dining", "저택 식당", "long banquet dining room", [16, 12], ["manor", "carriage"], { value: "hall:dining" }),
      room("bedroom", "저택 침실", "manor master bedroom with canopy bed", [16, 12], ["manor", "cottage"], { home: true }),
      room("library", "저택 서재", "candlelit manor study and bookshelves", [18, 13], ["manor", "belltower"]),
      room("kitchen", "저택 부엌", "manor kitchen and pantry", [16, 12], ["carriage", "cottage", "greenhouse"]),
      room("cellar", "지하실 창고", "wine cellar beneath the manor", [16, 12], ["carriage", "manor"], { danger: true }),
      room("chapel", "예배당 안", "stained-glass gothic chapel interior", [17, 16], ["chapel", "mausoleum"]),
      room("crypt", "지하 납골당", "stone burial crypt with sarcophagi", [16, 13], ["crypt", "mausoleum"], { danger: true }),
      room("gallery", "미술관 전시실", "cursed portrait and sculpture gallery hall", [20, 13], ["gallery"], { danger: true }),
    ],
  },
  {
    id: "joseon_baram", tilesetId: "joseon_baram", name: "Joseon Dynasty", ko: "조선 시대", pool: "open", named: worldNamed("joseon_baram"),
    pitch: "Thatched and tiled hanok villages, a walled capital, taverns, magistrates and mountain hunting grounds; secret royal inspectors, conspiracies and tiger passes.",
    composer: { tool: "import_region_reference", param: "id", newMap: true },
    staticOutdoor: true,
    kinds: [
      out("village", "조선 마을", "hanok village of twenty thatched and tiled households", [64, 56], { value: "joseon-v20-64x56" }),
      out("capital", "성곽 도성", "walled fortress capital with gates, shrines and magistrate", [96, 96], { value: "gungnae-96x96" }),
      out("field", "사냥터 들판", "mountain hunting ground and pine pass", [96, 96], { value: "joseon-field-96x96", danger: true }),
      out("cave", "산속 동굴", "rocky mountain cave hideout", [48, 48], { value: "joseon-cave-48x48", danger: true }),
      room("house", "민가 안", "commoner hanok room with ondol floor", [15, 15], ["thatch_hut", "thatch_house"], { value: "joseon-in-house-15x15", home: true }),
      room("inn", "주막 안", "roadside jumak tavern interior", [22, 16], ["jumak", "thatch_house_4", "gn_thatch"], { value: "joseon-in-inn-22x16" }),
      room("office", "관아 동헌", "magistrate court and government office hall", [17, 15], ["gwanah", "giwa_house_6"], { value: "joseon-in-office-17x15" }),
      room("school", "서당 안", "village confucian schoolroom", [16, 14], ["seodang", "seowon", "giwa_numa", "giwa_sadang"], { value: "joseon-in-school-16x14" }),
      room("pharmacy", "약방 안", "herbal apothecary clinic", [12, 10], ["giwa_house_4", "giwa_house_3"], { value: "joseon-in-pharmacy-12x10" }),
      room("smith", "대장간 안", "village blacksmith workshop", [12, 10], ["thatch_gotgan", "smith"], { value: "joseon-in-smith-12x10" }),
      room("throne", "궁궐 어좌전", "royal palace throne hall", [24, 24], ["gwanah", "giwa_house_6"], { value: "joseon-in-throne-24x24", danger: true }),
      room("library", "궁궐 서고", "royal archive and scroll library", [20, 12], ["giwa_sadang", "giwa_house"], { value: "joseon-in-library-20x12" }),
    ],
  },
  {
    id: "murim_wuxia", tilesetId: "murim_wuxia", name: "Jianghu · Wuxia Martial World", ko: "무림 강호", pool: "open", named: worldNamed("murim_wuxia"),
    pitch: "Mountain martial-arts sects, bustling jianghu inns, armed escort agencies, bamboo hermitages and a blood-cult fortress; secret manuals, duels on the leitai and sworn brotherhoods.",
    composer: { tool: "compose_murim_wuxia_map", param: "style" },
    kinds: [
      out("sect-mountain", "명문정파 본산", "mountain sect headquarters with shanmen arch, bluestone plaza, main hall and scripture tower", [54, 46], { value: "sect_mountain" }),
      out("jianghu-town", "강호 객잔 거리", "crossroads inn street with wine tower, escort agency, weapon shop and steamed-bun stalls", [56, 42], { value: "jianghu_town" }),
      out("bamboo-hermitage", "죽림 은거지", "bamboo and peach-blossom retreat with lotus pond, arch bridge and sword pavilion", [48, 38], { value: "bamboo_hermitage" }),
      out("martial-dojo", "무관 비무장", "walled martial training compound with leitai stage and wooden dummies", [50, 40], { value: "martial_dojo", danger: true }),
      out("scholar-quarter", "강남 사합원 거리", "white-walled Jiangnan canal street with silk shop, moneychanger and courtyard homes", [52, 40], { value: "scholar_quarter" }),
      out("demon-sanctum", "마교 혈마전 총단", "unorthodox blood-cult fortress amidst mountain crags", [52, 42], { value: "demon_sanctum", danger: true }),
      room("quarters", "사합원 거처 안", "courtyard residence bedroom and calligraphy study", [12, 14], ["scholar-home", "beggar-hut"], { value: "mu-quarters", tool: ROOM_PROGRAM_TOOL, home: true }),
      room("inn", "객잔 안", "jianghu inn tavern hall with wine shelves, banquet tables and wok kitchen", [13, 15], ["inn-keshe", "river-tavern", "teahouse"], { value: "mu-inn-1f", tool: ROOM_PROGRAM_TOOL }),
      room("sect-hall", "문파 대웅전 안", "sect master tiger-skin throne hall and secret manual archive", [15, 16], ["sect-main-hall", "zhangmen-hall", "scripture-tower", "demon-hall"], { value: "mu-sect-hall", tool: ROOM_PROGRAM_TOOL, danger: true }),
      room("dojo", "무관 연무관 안", "indoor martial training hall with weapon racks, sword shrine and wooden dummies", [13, 15], ["martial-dojo", "biaoju-gate"], { value: "mu-dojo", tool: ROOM_PROGRAM_TOOL }),
      room("elixir-hall", "의관 단약방 안", "herbal apothecary and pill-refining clinic", [12, 14], ["elixir-hall", "medicine-hall"], { value: "mu-elixir-hall", tool: ROOM_PROGRAM_TOOL }),
      room("shop", "신병각 전장 안", "jianghu weapon shop and silver exchange counter", [12, 14], ["weapon-shop", "qianzhuang", "silk-shop", "sword-forge"], { value: "mu-shop", tool: ROOM_PROGRAM_TOOL }),
    ],
  },
  {
    id: "farm_valley", tilesetId: "farm_valley", name: "Cozy Farm & Orchard Valley", ko: "농장·목장 계곡", pool: "open", named: worldNamed("farm_valley"),
    pitch: "Sunlit homestead pastures, red barns, apple orchards, a farmers' market and a riverside mill; seasonal harvests, livestock, artisan goods and village festivals.",
    composer: { tool: "compose_farm_valley_map", param: "style" },
    kinds: [
      out("homestead", "목초지 본가 농장", "homestead farm with cottage, red barn, silo, crops and pasture", [50, 40], { value: "homestead_farm" }),
      out("orchard-market", "과수원·양조장 장터", "orchard, winery brewery, windmill and farmers' market square", [48, 38], { value: "orchard_winery_market" }),
      room("farmhouse", "농가 살림집 안", "cozy farmhouse kitchen, hearth parlor and patchwork bedroom", [13, 15], ["farmhouse", "cottage"], { value: "fv-farmhouse", tool: ROOM_PROGRAM_TOOL, home: true }),
      room("general-store", "종자·농자재 잡화점 안", "country seed and farm-supply general store", [12, 14], ["market", "seed", "store"], { value: "fv-general-store", tool: ROOM_PROGRAM_TOOL }),
      room("winery-cellar", "양조장 숙성고 안", "artisan oak-cask winery cellar and tasting bar", [13, 15], ["winery", "brewery", "mill"], { value: "fv-winery-cellar", tool: ROOM_PROGRAM_TOOL }),
      room("cider-tavern", "사과주 여관·빵집 안", "warm country cider tavern and hearth bakery", [13, 15], ["tavern", "bakery", "inn"], { value: "fv-cider-tavern", tool: ROOM_PROGRAM_TOOL }),
      room("dairy-barn", "낙농·치즈 공방 안", "dairy creamery, cheese aging rack and tack barn", [12, 14], ["barn", "creamery", "stable"], { value: "fv-dairy-barn", tool: ROOM_PROGRAM_TOOL }),
      room("smithy", "시골 대장간 공방 안", "village plowshare forge and carpentry workshop", [12, 14], ["smithy", "silo", "windmill"], { value: "fv-country-smithy", tool: ROOM_PROGRAM_TOOL }),
    ],
  },
  {
    id: "hunter_gate", tilesetId: "hunter_gate", name: "Modern Hunter & Dimensional Gate", ko: "헌터·던전 게이트", pool: "open", named: worldNamed("hunter_gate"),
    pitch: "Cordoned S-Rank dimensional gates in modern city plazas, hunter guild towers, mana-crystal exchanges and abyssal boss raids; awakening evaluations, rune weapons and dungeon breaks.",
    composer: { tool: "compose_hunter_gate_map", param: "style" },
    kinds: [
      out("red-gate", "도심 레드게이트 통제구역", "cordoned urban S-Rank Red Gate breach with scanner trucks and raid outpost", [52, 42], { value: "red_gate_outbreak", danger: true }),
      out("guild-district", "헌터협회·길드 본부 지구", "Hunter Association HQ, top guild tower, mana exchange and awakening clinic plaza", [46, 36], { value: "guild_awakening_hq" }),
      out("abyss-raid", "심연 군주 레이드 던전", "abyssal mana-crystal cavern and boss throne raid hall", [48, 40], { value: "abyss_boss_raid", danger: true }),
      room("awakening-center", "마력 각성 심사센터 안", "mana orb evaluation chamber and hunter license desk", [13, 15], ["assoc", "awakening", "academy"], { value: "hg-awakening-center", tool: ROOM_PROGRAM_TOOL }),
      room("guild-lobby", "S급 길드 본부 로비 안", "executive hunter guild atrium, trophy hall and master office", [14, 16], ["guild-tower", "guild"], { value: "hg-guild-lobby", tool: ROOM_PROGRAM_TOOL, home: true }),
      room("raid-briefing", "게이트 상황실·브리핑룸 안", "holographic gate radar command center and squad locker room", [13, 15], ["outpost", "monitoring", "bunker"], { value: "hg-raid-briefing", tool: ROOM_PROGRAM_TOOL, danger: true }),
      room("rune-armory", "룬 무구·성유물 상점 안", "mana forge workshop and awakened weapon showcase", [13, 14], ["armory", "forge", "artifact"], { value: "hg-rune-armory", tool: ROOM_PROGRAM_TOOL }),
      room("relic-exchange", "마정석 경매·거래소 안", "mana crystal exchange teller hall and relic auction stage", [13, 15], ["exchange", "auction"], { value: "hg-relic-exchange", tool: ROOM_PROGRAM_TOOL }),
      room("hunter-ward", "이능력 치료·엘릭서 병동 안", "mana recovery pods, trauma ward and elixir alchemy lab", [12, 14], ["clinic", "med", "elixir"], { value: "hg-hunter-ward", tool: ROOM_PROGRAM_TOOL }),
    ],
  },
  {
    id: "occult_zombie", tilesetId: "occult_zombie", name: "K-Occult Exorcism & Quarantine", ko: "K-오컬트·도심 격리", pool: "named", named: worldNamed("occult_zombie"),
    pitch: "Barricaded Korean quarantine blocks, an abandoned hospital, looted marts, subway shelters and a mountain shaman village under talisman seals; curses, gut rituals and outbreak survivors.",
    composer: { tool: "compose_occult_zombie_map", param: "style" },
    kinds: [
      out("quarantine-block", "도심 감염 격리구역", "barricaded Korean city block with abandoned hospital, looted mart, military checkpoint and subway shelter", [50, 40], { value: "quarantine_district", danger: true }),
      out("shaman-village", "당산나무 무당 저주 마을", "mountain shaman shrine village with sacred dangsan tree, jangseung totems, gut ritual altar and sealed well", [48, 38], { value: "shaman_cursed_village", danger: true }),
      room("hospital-ward", "폐쇄 종합병원 병동 안", "abandoned operating room, ICU beds and morgue coolers", [13, 15], ["hospital", "tent", "pharmacy"], { value: "oz-hospital-ward", tool: ROOM_PROGRAM_TOOL, danger: true }),
      room("shaman-sanctum", "천지신당 내당 안", "candlelit Korean shaman spirit altar, talisman desk and cursed jar cabinet", [12, 14], ["shrine", "ancestral", "hermit", "bell"], { value: "oz-shaman-sanctum", tool: ROOM_PROGRAM_TOOL }),
      room("subway-shelter", "지하철 생존자 대피소 안", "underground metro concourse camp with pop-up tents, ration table and emergency radio", [14, 15], ["subway", "shelter", "villa", "rooftop"], { value: "oz-subway-shelter", tool: ROOM_PROGRAM_TOOL, home: true }),
      room("cursed-classroom", "봉쇄 고등학교 교실 안", "barricaded Korean classroom and eerie science infirmary", [13, 15], ["school", "bookshop"], { value: "oz-cursed-classroom", tool: ROOM_PROGRAM_TOOL, danger: true }),
      room("looted-mart", "약탈 마트·약국 안", "ransacked supermarket aisles, dairy coolers and shuttered checkout", [13, 14], ["mart", "convenience"], { value: "oz-looted-mart-in", tool: ROOM_PROGRAM_TOOL }),
      room("police-outpost", "파출소·방역 무기고 안", "barricaded police box dispatch room, gun locker and holding cell", [12, 14], ["checkpoint", "police", "fire"], { value: "oz-police-outpost", tool: ROOM_PROGRAM_TOOL }),
    ],
  },
  {
    id: "wild_frontier", tilesetId: "wild_frontier", name: "Wild Frontier · Open-World Highlands", ko: "야생의 대지", pool: "fantasy", named: worldNamed("wild_frontier"),
    pitch: "Complete 5-wave open-world fantasy kingdom: sunlit limestone plateaus, ancient Sheikah shrines and 4-biome caves, three villages (Kakariko, Hateno Ancient Lab, Lurelin coast), four tribal domains (Zora, Goron, Gerudo, Rito), and crowning finale landmarks (Hyrule Castle megastructure, Temple of Time, Great Deku Tree, Lost Woods & live environmental animations).",
    staticOutdoor: true,
    kinds: [
      classic("highland-frontier", "하이랄 고원·마구간", "open-world grassy plateau with 45-degree limestone cliffs, Sheikah tower/shrine, traveler stable and monster camp (author in spec.villageCanvas)", { type: "village", style: "wild_frontier" }),
      classic("kakariko-village", "카카리코 산골 마을", "mountain Sheikah village with Impa's manor, thatched inn/shop, red torii gate, plum blossoms and bamboo fences (author in spec.villageCanvas)", { type: "village", style: "wild_frontier" }),
      classic("hateno-village", "하테노·고대 연구소 마을", "alpine timber village with Hateno Ancient Tech Lab dome, dye shop, cobbled road, windmill and farm silo (author in spec.villageCanvas)", { type: "village", style: "wild_frontier" }),
      classic("lurelin-coast", "우오토리 해안 수상마을", "sunlit sandy beach fishing village with boat-roof tavern, coastal stilt houses, sailboats and hammocks (author in spec.villageCanvas)", { type: "village", style: "wild_frontier" }),
      classic("zora-domain", "조라의 도메인 수상왕궁", "luminous silver-blue coral-stone water domain with Zora palace sanctum, canal inn, waterfall chute, crystal balustrades and champion statue (author in spec.villageCanvas)", { type: "village", style: "wild_frontier" }),
      classic("goron-city", "고론 시티 화산 광산도시", "volcanic basalt and iron-dome mountain city with chief hall, magma forge smithy, mineral hot-spring inn, lava bridges and ore crates (author in spec.villageCanvas)", { type: "village", style: "wild_frontier" }),
      classic("gerudo-town", "겔드 타운 오아시스 성채", "sun-baked sandstone desert citadel with Gerudo palace hall, silk-canopy bazaar arcade, oasis canteen, palm groves and turquoise aqueducts (author in spec.villageCanvas)", { type: "village", style: "wild_frontier" }),
      classic("rito-village", "리토 마을 고산 절벽누각", "snowy alpine cedar cliff-deck village with Rito elder lodge, Swallow's Roost inn, fletching shop, wing totems, rope bridges and glider deck (author in spec.villageCanvas)", { type: "village", style: "wild_frontier" }),
      classic("hyrule-castle", "하이랄 성·왕도 성하마을", "grand cobalt-spired royal castle fortress with Sanctum megastructure, barbican gatehouse, bastion wing, observatory, moat bridges, battlements and Calamity Malice spires (author in spec.villageCanvas)", { type: "village", style: "wild_frontier" }, { danger: true }),
      classic("temple-of-time", "시작의 대지 시간의 신전", "weathered moss-draped Gothic Temple of Time cathedral, Goddess sanctuary, ruined abbey, bronze bell pavilion and sacred cloister walls (author in spec.villageCanvas)", { type: "village", style: "wild_frontier" }),
      classic("korok-forest", "코록의 숲·데쿠나무 성역", "sacred mossy forest clearing with colossal cherry-blossom Great Deku Tree, Master Sword pedestal, Lost Woods twisted arches, Korok stump shops and drifting fairy/petal animations (author in spec.villageCanvas)", { type: "village", style: "wild_frontier" }),
      classic("ancient-shrine", "고대 시커 사당 내부", "Sheikah trial shrine chamber with carved walls, abyss ledges, laser gates, hovering lifts and monk sanctuary (author in spec.villageCanvas)", { type: "village", style: "wild_frontier" }, { danger: true }),
      classic("frontier-cave", "동굴·폐광 지하 던전", "limestone, volcanic lava, glacial ice, or abandoned mine-cart cavern dungeon (author in spec.villageCanvas)", { type: "village", style: "wild_frontier" }, { danger: true }),
      classic("inn", "여관 안", "cozy village inn and hearth parlor interior", { type: "interior" }, { indoor: true }),
      classic("house", "민가 안", "village cottage or tatami home interior", { type: "interior" }, { indoor: true }),
      classic("lab", "고대 연구소 안", "Hateno ancient tech laboratory interior with blue-flame furnace and Sheikah slate desk", { type: "interior" }, { indoor: true }),
    ],
  },
];

const WORLD_STYLE_PREFIX = "world:";
/** 한 게임에서 같은 종류를 쓸 수 있는 횟수(씨앗이 달라 배치는 다르다). */
export const MAX_SAME_KIND = 2;
/** 세계 장소 수(끝맺음 관문의 세는 맵 수와 같다 — mapCount.MIN_COUNTED_MAPS). */
const MIN_WORLD_PLACES = 6;
/** 핵심 경로가 지나야 하는 서로 다른 장소 수. */
const MIN_STEP_PLACES = 4;

export function worldById(id: string | undefined): WorldSetting | undefined {
  return id ? WORLDS.find((w) => w.id === id) : undefined;
}
export function worldKind(world: WorldSetting, kind: string): WorldKind | undefined {
  const raw = kind.trim();
  const k = raw.toLowerCase().replace(/[\s_]+/gu, "-");
  const n = norm(raw);
  return world.kinds.find((x) => x.id === k)
    ?? world.kinds.find((x) => x.compose?.value === raw)
    ?? world.kinds.find((x) => norm(x.ko) === n);
}
/** 이 게임의 세계(청사진이 정한 것). */
export function worldOf(project: Pick<Project, "gameBlueprint">): WorldSetting | undefined {
  return worldById(project.gameBlueprint?.setting);
}
/** 구성기로 짓는 세계인가(버들항은 종전 빌더). */
export const isComposedWorld = (world: WorldSetting | undefined): world is WorldSetting => !!world?.composer;

/**
 * 게임 하나를 새로 만드는 요청의 세계 고르기. 요청은 사용자 글(의도 메모를 뗀 것)이다.
 *  - 요청이 세계를 말하면 그 세계.
 *  - 다른 테마·장르 낱말(조선·현대·학교·연애·추리·숲·항구…)이 있으면 undefined — 종전 길(장소 이름으로 추정)이 맡는다.
 *  - 손댄 맵이 이미 있으면 그 칩셋의 세계(없으면 undefined) — 게임 중간에 칩셋이 바뀌지 않게.
 *  - 무엇이든 좋다는 요청·모험/RPG 요청(fitsAnyWorld)이면 프로젝트 열쇠 해시로 풀에서 하나(같은 게임은 늘 같은 세계, 다른 게임은 다른 세계). 열쇠가 없으면 undefined.
 * 후보는 프로젝트에 칩셋이 실제로 있는 세계만.
 */
export function pickWorld(project: Pick<Project, "tilesets" | "maps">, projectKey: string | undefined, request: string, task: string = request): WorldSetting | undefined {
  const have = WORLDS.filter((w) => Object.prototype.hasOwnProperty.call(project.tilesets, w.tilesetId));
  const lived = Object.values(project.maps).filter((m) => isLivedMap(m));
  if (lived.length) return have.find((w) => w.composer && lived.some((m) => m.tilesetId === w.tilesetId));
  const declared = declaredTurn(task)?.world;
  if (declared === "none") return undefined;
  const named = (declared ? have.find((w) => w.id === declared) : undefined)
    ?? have.find((w) => w.named(request) || (task !== request && w.named(task)));
  if (named) return named;
  if (!projectKey?.trim() || !fitsAnyWorld(task)) return undefined;
  // 요청 원문에 현대·학교·연애·카페·추리·호러·조선·무림·SF·농장 등 고유 무대가 있으면 임의 판타지 월드(사막·해적 등)를 강제하지 않는다.
  if (/(학교|교실|옥상|동아리|밴드|강당|무대|편의점|도시|거리|카페|바리스타|커피|북카페|서점|미술관|전시실|저택|무도회|귀족|도서관|병원|사무실|오피스|야근|직장|회사|퇴근|법정|지하철|전철|버스|포장마차|축제|신사|서울|도쿄|일본|한국|폐가|현대|사이버|네온|우주|기지|관측소|조선|궁궐|무림|무협|객잔|농장|목장|연애|로맨스|고백|소개팅|썸|추리|공포)/u.test(request)) return undefined;
  // 기본 중세 판타지(마을·동굴·유적·용사·슬라임·마왕)인데 사막·해적·설원 언급이 없으면 beodeul 을 우선한다(사막 피라미드 강제 방지).
  // 일반 "판타지 RPG" 요청(adventure 풀)은 프로젝트 열쇠로 판타지 풀 전체에 고르게 배분한다.
  if (/(마을|동굴|유적|용사|슬라임|마왕)/u.test(request) && !/(사막|오아시스|피라미드|해적|보물섬|설원|눈밭|얼음|스팀펑크|황무지)/u.test(request)) {
    return have.find((w) => w.id === "beodeul");
  }
  const pool = have.filter((w) => w.pool === "fantasy" || (w.pool === "open" && !FANTASY_WORDS.test(task)));
  return pool.length >= 2 ? pool[projectKeyHash(`world|${projectKey}`) % pool.length] : undefined;
}

/** 종류 하나의 짓기 명세. 구성기 종류는 style "world:<세계>:<종류>" 로 worldPlace 빌더가 받는다. */
export function worldPlaceSpec(world: WorldSetting, kind: WorldKind, name: string): PlaceSpec {
  if (kind.spec) return { ...kind.spec, name };
  return { type: kind.indoor ? "interior" : "village", name, style: `${WORLD_STYLE_PREFIX}${world.id}:${kind.id}` };
}
export function parseWorldStyle(style: string | undefined): { world: WorldSetting; kind: WorldKind } | undefined {
  if (!style?.startsWith(WORLD_STYLE_PREFIX)) return undefined;
  const [worldId, kindId] = style.slice(WORLD_STYLE_PREFIX.length).split(":");
  const world = worldById(worldId);
  const kind = world && kindId ? world.kinds.find((k) => k.id === kindId) : undefined;
  return world && kind?.compose ? { world, kind } : undefined;
}

/**
 * 실내 종류가 들어갈 집 문 — 그 종류의 문(얼음 동굴 방 ↔ 얼음 동굴 입구)이 있으면 그것, 없으면 다른 종류가 찜하지 않은 문, 그래도 없으면 아무 문.
 * doors 는 아직 안 쓴 문만 준다.
 */
export function pickWorldDoor<T extends { readonly kit?: string }>(world: WorldSetting, kind: WorldKind, doors: readonly T[]): T | undefined {
  const own = kind.door ? doors.find((d) => kind.door!.test(d.kit ?? "")) : undefined;
  if (own) return own;
  const claimed = world.kinds.filter((k) => k.door && k !== kind).map((k) => k.door!);
  return doors.find((d) => !claimed.some((re) => re.test(d.kit ?? ""))) ?? doors[0];
}

const norm = (s: string) => s.normalize("NFC").replace(/[\s·・,.!?'"「」『』()[\]~\-_/]+/gu, "").toLowerCase();
const kindList = (world: WorldSetting) => world.kinds.map((k) => k.id).join(" · ");

/** 종류를 못 읽은 장소에 줄 종류 — 아직 덜 쓴 종류 중 실내/바깥·위험이 맞는 것 먼저. */
export function spareKind(world: WorldSetting, used: readonly string[], want: { indoor?: boolean; danger?: boolean } = {}): WorldKind {
  const count = (id: string) => used.filter((u) => u === id).length;
  // 큰 건물 종류(building — 회관·성당·성)는 종류를 못 읽은 장소에 함수가 주지 않는다(모델이 적었을 때만 선다). 여관은 전처럼 준다.
  const fits = (k: WorldKind) => (want.indoor === undefined || !!k.indoor === want.indoor) && (want.danger === undefined || !!k.danger === want.danger) && !(k.building && k.spec?.size === "large");
  const byUse = [...world.kinds].sort((a, b) => count(a.id) - count(b.id));
  return byUse.find((k) => fits(k) && count(k.id) < MAX_SAME_KIND) ?? byUse.find(fits) ?? byUse[0]!;
}

/**
 * 청사진 장소가 이 세계에서 지을 수 있고 고르게 퍼졌나 — 문제면 모델에게 돌려줄 영어 한 줄들, 없으면 [].
 * oneRoom(방탈출·「방 하나」)은 장소 수·퍼짐을 보지 않는다.
 */
export function worldPlaceProblems(bp: Pick<GameBlueprint, "places" | "steps">, world: WorldSetting, oneRoom = false, mvp = false): string[] {
  const places = bp.places ?? [];
  const problems: string[] = [];
  if (!places.length) return [`places is missing — list every place of the game as places:[{name, kind}] with kind from this world: ${kindList(world)}.`];
  const unknown = places.filter((p) => !worldKind(world, p.kind));
  if (unknown.length) problems.push(`unknown kind ${unknown.map((p) => `«${p.kind}» (place «${p.name}»)`).join(", ")} — kinds of this world: ${kindList(world)}.`);
  const names = new Set(places.map((p) => norm(p.name)));
  const strays = [...new Set(bp.steps.map((s) => s.place))].filter((p) => !names.has(norm(p)));
  if (strays.length) problems.push(`steps use place ${strays.map((p) => `«${p}»`).join(", ")} that is not in places — every steps[].place must be a places[].name.`);
  if (oneRoom) return problems;
  // 첫 판 MVP: 장소 3~5곳. 더 많이 적었으면 줄이라고 알린다(더 키우는 것은 사용자의 다음 요청에 build_places{add}).
  if (mvp) {
    if (places.length < MVP_PLACES.min) problems.push(`only ${places.length} places — a first playable version (mvp) lists ${MVP_PLACES.min} to ${MVP_PLACES.max}.`);
    if (places.length > MVP_PLACES.max) problems.push(`${places.length} places — a first playable version (mvp) lists ${MVP_PLACES.min} to ${MVP_PLACES.max}; keep the rest for when the user asks for the next region (build_places{add}), or send scale:"full" only if the user asked for a big game.`);
    return problems;
  }
  const need = Math.min(MIN_WORLD_PLACES, world.kinds.length * MAX_SAME_KIND);
  if (places.length < need) problems.push(`only ${places.length} places — list ${need} to 8 (the finish gate counts ${MIN_WORLD_PLACES} maps reached by doors).`);
  const kinds = places.map((p) => worldKind(world, p.kind)?.id).filter((k): k is string => !!k);
  const over = [...new Set(kinds)].filter((k) => kinds.filter((x) => x === k).length > MAX_SAME_KIND);
  if (over.length) problems.push(`kind ${over.join(", ")} is used more than ${MAX_SAME_KIND} times — use other kinds (${world.kinds.filter((k) => !kinds.includes(k.id)).map((k) => k.id).join(" · ") || kindList(world)}) so the maps differ.`);
  const distinct = new Set(kinds).size;
  const wantDistinct = Math.min(5, world.kinds.length, places.length);
  if (!unknown.length && distinct < wantDistinct) problems.push(`only ${distinct} different kinds — use at least ${wantDistinct} different kinds so the maps differ.`);
  const visited = new Set(bp.steps.map((s) => norm(s.place)).filter((p) => names.has(p))).size;
  const wantVisited = Math.min(MIN_STEP_PLACES, places.length);
  if (!strays.length && visited < wantVisited) problems.push(`the steps happen in only ${visited} place(s) — spread them over at least ${wantVisited} of the places (a game that stays in two maps does not use its world).`);
  return problems;
}

const indoorHint = (_name: string, kindWord = ""): { indoor?: boolean } => {
  const low = kindWord.trim().toLowerCase();
  return low === "interior" || low === "indoor" ? { indoor: true } : {};
};

/**
 * 돌려보낸 뒤에도 남은 문제를 함수가 메운다(막다른 길을 만들지 않는다): 모르는 종류는 남는 종류로, 단계가 가리키는 없는 장소는 장소로 더한다.
 * 고친 것 한 줄씩과 고친 장소 목록.
 */
export function repairWorldPlaces(bp: Pick<GameBlueprint, "places" | "steps">, world: WorldSetting, spread = true): { places: GameBlueprintPlace[]; notes: string[] } {
  const notes: string[] = [];
  const places: GameBlueprintPlace[] = [];
  const used = (): string[] => places.map((p) => p.kind);
  for (const p of bp.places ?? []) {
    const kind = worldKind(world, p.kind);
    // spread=false: 같은 종류를 여러 번 쓴 것은 모델이 고른 것이다 — 바꾸지 않는다(알림만, write_blueprint).
    const over = spread && kind && used().filter((k) => k === kind.id).length >= MAX_SAME_KIND;
    const fixed = kind && !over ? kind : spareKind(world, used(), kind ? { indoor: !!kind.indoor } : indoorHint(p.name, p.kind));
    if (fixed.id !== p.kind) notes.push(`place «${p.name}» kind ${p.kind} → ${fixed.id}`);
    places.push({ ...p, kind: fixed.id });
  }
  for (const name of [...new Set(bp.steps.map((s) => s.place))]) {
    if (places.some((p) => norm(p.name) === norm(name))) continue;
    const kind = spareKind(world, used(), indoorHint(name));
    places.push({ name, kind: kind.id });
    notes.push(`added place «${name}» as ${kind.id}`);
  }
  return { places, notes };
}

/** 모델 카드 — 이 게임의 세계와 장소 종류, 짓는 순서. */
export function worldCard(world: WorldSetting): string {
  const line = (k: WorldKind) => `${k.id}${k.danger ? "★" : ""} — ${k.about}`;
  const outdoor = world.kinds.filter((k) => !k.indoor), indoor = world.kinds.filter((k) => k.indoor);
  const minDistinct = Math.min(5, world.kinds.length);
  return [
    `[World of this game — ${world.name}] ${world.pitch} Every game gets its own world; all places of this game are built from this world's place kinds (one chipset), so its maps belong together and differ from other games. Write names, story and dialogue that fit this world.`,
    `Outdoor kinds: ${outdoor.map(line).join(" · ")}.`,
    ...(indoor.length ? [`Indoor kinds: ${indoor.map(line).join(" · ")}.`] : []),
    "(★ = fits fights and a boss — code puts visible enemies and a treasure chest in every ★ place; put the battle steps there.)",
    `- Size: a new game is a first playable version (scale:"mvp", the default) — ${MVP_PLACES.min} to ${MVP_PLACES.max} places, one core loop, 5-10 minutes to the last step and no ending event; the user grows it later («다음 지역 만들어 줘» → build_places{add}). Only when the user explicitly asks for a big, long or full game send scale:"full" and list ${Math.min(MIN_WORLD_PLACES, world.kinds.length * MAX_SAME_KIND)} to 8 places.`,
    `- In write_blueprint list places:[{name, kind, from?}] — ${MVP_PLACES.min} to ${MVP_PLACES.max} places (mvp) or ${Math.min(MIN_WORLD_PLACES, world.kinds.length * MAX_SAME_KIND)} to 8 (full), at least ${Math.min(MVP_PLACES.min, minDistinct)} (mvp) or ${minDistinct} (full) different kinds, no kind more than ${MAX_SAME_KIND} times. The first place is where the game starts; each later place is entered from «from» (default: the place listed before it); an indoor place hangs off a door of its «from» place. Spread the steps over at least ${MVP_PLACES.min} places (mvp) or ${MIN_STEP_PLACES} (full).`,
    ...(world.staticOutdoor
      ? world.id === "joseon_baram"
        ? [
          `- Outdoor maps in ${world.name} MUST be authored uniquely (static outdoor snapshots are disabled for build_places so every Joseon game gets a distinct map): for each outdoor place in places[], call make_place({spec:{type:"village"|"street", name, style:"joseon"}}) first to receive the 28-autotile / 580-kit catalog & reference layout patterns, then call make_place again with spec.villageCanvas to build your own curved roads, rivers, walls, hanok clusters, ports, temples, or hunting grounds.`,
          `- After your outdoor maps stand, call build_places once to create and auto-link the indoor rooms (${indoor.map((k) => k.id).join(" · ")}) onto the doors of your authored outdoor maps. Use a static spec.preset ONLY if the user explicitly asks to load that exact reference map (e.g. Gungnae-seong).`,
        ]
        : [
          `- Outdoor maps in ${world.name} MUST be authored uniquely with spec.villageCanvas: for each outdoor place in places[], call make_place({spec:{type:"village"|"street", name, style:"${world.id}"}}) first to receive the full autotile & modular kit catalog, then call make_place again with spec.villageCanvas to lay out roads, cliffs, rivers, plazas, villages, shrines, or caves directly.`,
          `- After your outdoor maps stand, call build_places once to create and auto-link the indoor rooms (${indoor.map((k) => k.id).join(" · ")}) onto the doors of your authored outdoor maps.`,
        ]
      : [
        `- For unique, prompt-tailored outdoor maps in this world (recommended — avoids repetitive fixed templates): call make_place({spec:{type:"village"|"street", name, style:"${world.id}"}}) to receive this chipset's exact terrain/kit catalog, then call make_place again with spec.villageCanvas to author your own curved roads, water, plazas, walls and buildings directly!`,
        `- Or call build_places once to scaffold remaining blueprint places and auto-link doors/roads${world.composer ? " (any outdoor place you already authored with make_place + spec.villageCanvas is kept as-is, and indoor rooms hang off its doors)" : " (to design a village, dungeon or interior yourself, call make_place with the same name first — build_places builds whatever is still missing)"}. To add a place later: build_places{add:[{name, kind, from}]} or make_place with style:"${world.id}" + spec.villageCanvas.`,
      ]),
    "- After build_places: build_blueprint_path with steps:[{id, lines…}] (the words of every talk, choice and battle step), then more people and events per place (add_people, add_event…).",
  ].join("\n");
}
