// 장소 짓기 지식 카드 — 종류별 카드 묶음, 가벼운 지시문의 색인 한 줄, 실내 칩셋 목록 카드. read_specs 와 첫 짓기 호출이 같은 글을 준다.
import type { Project } from "@/project/types";
import { INTERIOR_CARD } from "../place/builders/interior";
import { HAND_INTERIOR_TILESET_ID } from "@/editor/handInterior/builder";
import { chipsetCatalog, interiorTilesetFor } from "../place/interiorCatalog";
import { VILLAGE_CARD, villageCard } from "../place/builders/village";
import { DUNGEON_CARD } from "../place/builders/dungeon";
import { JP_CITY_CARD, JP_CITY_PRESETS_CARD } from "../place/builders/jpCity";
import { MODERN_KR_CARD, MODERN_KR_PRESETS_CARD } from "../place/builders/modernCity";
import { PEOPLE_CARD, peopleCardFor } from "../place/people";
import { EVENT_CARD } from "../story/events";
import { JOSEON_CARD, JOSEON_TILESET_ID } from "../place/builders/joseon";
import { villageCanvasCatalog } from "@/editor/tools/villageCanvas";
import { WIZARDING_CARD } from "../place/builders/wizarding";
import { STEAMPUNK_CARD } from "../place/builders/steampunk";
import { CYBERPUNK_CARD } from "../place/builders/cyberpunk";
import { MONSTER_TOWN_CARD } from "../place/builders/monsterTown";
import { SCENE_CARD } from "../story/scene";
import { WORLD_MAP_CONCEPT } from "./core";
import { placeStyleCard } from "../place/placeStyles";

/** 화풍 카드(모델이 style·preset 을 고른다) — 장소 카드 묶음 맨 앞. 조선·마법 학교·스팀펑크·사이버펑크·한국/일본 현대의 판 목록은 그 화풍을 처음 쓸 때 준다(STYLE_SPEC_KINDS). */
export const PLACE_STYLE_CARD = placeStyleCard();
export const V2_CARDS: readonly string[] = [PLACE_STYLE_CARD, INTERIOR_CARD, VILLAGE_CARD, DUNGEON_CARD, JP_CITY_CARD, MODERN_KR_CARD, PEOPLE_CARD, EVENT_CARD];
/** 이 게임의 장소 카드 — 마을 카드의 종류 예 넷과 (사람/영웅 작업일 때) 맵 화풍 캐릭세트 목록을 채운다. */
export function v2Cards(key = "", task = "", project?: Project, currentMapId?: string, includePeopleCatalog = false): readonly string[] {
  return V2_CARDS.map((card) => {
    if (card === VILLAGE_CARD) return villageCard(key, task);
    if (card === PEOPLE_CARD && includePeopleCatalog) return peopleCardFor(project, currentMapId);
    return card;
  });
}

/** 가벼운 지시문에서 처음부터 싣지 않는 장소 짓기 동사(toolExposure.ts 가 load_tools 로 돌린다). add_people·move_object 같은 작은 동사는 남긴다. */
export const PLACE_BUILD_VERBS: ReadonlySet<string> = new Set(["make_place", "edit_place", "review_layout", "dress_room", "room_parts", "dungeon_parts", "find_pieces"]);

export const PLACE_SPEC_KINDS = ["interior", "village", "dungeon", "street", "people", "scene", "world_map", "joseon", "wizarding", "steampunk", "cyberpunk", "kr-modern", "jp-modern", "monster"] as const;
/** 화풍의 판 목록 카드 — make_place 가 그 화풍의 첫 호출에 돌려준다(지시문에 없을 때). */
export const STYLE_SPEC_KINDS = ["joseon", "wizarding", "steampunk", "cyberpunk", "kr-modern", "jp-modern", "monster"] as const satisfies readonly PlaceSpecKind[];

export type PlaceSpecKind = (typeof PLACE_SPEC_KINDS)[number];
/** read_specs 가 받는 이름 — 화풍 판 목록은 make_place 화풍 관문이 준다(한국·일본 현대 판은 street 카드에도 든다). 도구 글을 늘리지 않는다. */
export const READABLE_SPEC_KINDS: readonly PlaceSpecKind[] = PLACE_SPEC_KINDS.filter((k) => !(STYLE_SPEC_KINDS as readonly string[]).includes(k));

export const PLACE_SPEC_INDEX = "[Place specs — not loaded] This request works on maps that already exist (events, logic, dialogue, database), so the place-building tools (make_place, edit_place, review_layout, dress_room, room_parts, dungeon_parts, find_pieces) and their specs are left out. If you really must build or rebuild a place, load the tool with load_tools and read its spec first with read_specs{names:[…]} — interior (inns, shops, studies, jails, houses inside; with the interior chipset catalog), village, dungeon (also caves), street (modern Japan/Korea streets and houses, with their preset ids), world (overworld: ocean, continents, town and dungeon entrances — or call author_world_map), people (NPCs, for add_people) (joseon / wizarding preset ids come back on the first make_place with that style). A build call whose spec you have not read returns the spec instead of building (not a failure) — then call it again following the spec.";

/** 장소 종류(make_place type) → 지식 카드 종류. */
export function placeSpecKindOf(type: string | undefined): PlaceSpecKind | undefined {
  if (type === "interior") return "interior";
  if (type === "village") return "village";
  if (type === "dungeon" || type === "cave") return "dungeon";
  if (type === "street" || type === "house") return "street";
  return undefined;
}

/** 한 종류의 카드 글(실내는 칩셋 목록까지). */
export function placeSpecCards(kind: PlaceSpecKind, project?: Project, currentMapId?: string, task = "", key = ""): string[] {
  switch (kind) {
    case "interior": return [PLACE_STYLE_CARD, INTERIOR_CARD, interiorCatalogCard(project, currentMapId, task, key)];
    case "village": return [PLACE_STYLE_CARD, villageCard(key, task)];
    case "dungeon": return [PLACE_STYLE_CARD, DUNGEON_CARD];
    case "street": return [PLACE_STYLE_CARD, JP_CITY_CARD, JP_CITY_PRESETS_CARD, MODERN_KR_CARD, MODERN_KR_PRESETS_CARD];
    case "kr-modern": {
      const ts = project?.tilesets.modern_city;
      return ts ? [MODERN_KR_PRESETS_CARD, villageCanvasCatalog(ts)] : [MODERN_KR_PRESETS_CARD];
    }
    case "jp-modern": {
      const ts = project?.tilesets.jp_city;
      return ts ? [JP_CITY_PRESETS_CARD, villageCanvasCatalog(ts)] : [JP_CITY_PRESETS_CARD];
    }
    case "joseon": {
      const ts = project?.tilesets[JOSEON_TILESET_ID];
      return ts ? [JOSEON_CARD, villageCanvasCatalog(ts)] : [JOSEON_CARD];
    }
    case "wizarding": {
      const ts = project?.tilesets.wizarding_world;
      return ts ? [WIZARDING_CARD, villageCanvasCatalog(ts)] : [WIZARDING_CARD];
    }
    case "steampunk": {
      const ts = project?.tilesets.steampunk_city;
      return ts ? [STEAMPUNK_CARD, villageCanvasCatalog(ts)] : [STEAMPUNK_CARD];
    }
    case "cyberpunk": {
      const ts = project?.tilesets.cyberpunk_city;
      return ts ? [CYBERPUNK_CARD, villageCanvasCatalog(ts)] : [CYBERPUNK_CARD];
    }
    case "people": return [peopleCardFor(project, currentMapId)];
    case "scene": return [SCENE_CARD];
    case "world_map": return [WORLD_MAP_CONCEPT];
    case "monster": return [MONSTER_TOWN_CARD];
  }
}

let catalogCard: string | undefined;

/** 칸 배치 목록 카드 — 칩셋 메타데이터에서 생성(interiorCatalog.ts). 지금 맵의 칩셋이 방 역할표를 가진 실내 칩셋이면 그것, 아니면 손 도트 실내 v5. */
export function interiorCatalogCard(project?: Project, currentMapId?: string, task = "", key = ""): string {
  // 어느 칩셋의 목록인가는 한 규칙(interiorTilesetFor) — 칸 배치를 까는 쪽·find_pieces 와 같다(잔디 한 장뿐인 빈 맵은 바깥 칩셋을 따르지 않는다).
  const cur = interiorTilesetFor(project, currentMapId);
  const v5 = project?.tilesets[HAND_INTERIOR_TILESET_ID];
  const fromCur = cur && cur.id !== HAND_INTERIOR_TILESET_ID && cur.roomKit ? chipsetCatalog(cur, task, key) : undefined;
  if (fromCur) return fromCur;
  if (v5) { const c = chipsetCatalog(v5, task, key); if (c) return c; }
  catalogCard ??= chipsetCatalog({ id: HAND_INTERIOR_TILESET_ID } as never, task, key) ?? `[Interior catalog — chipset ${HAND_INTERIOR_TILESET_ID}] (no spec)`;
  return catalogCard;
}
