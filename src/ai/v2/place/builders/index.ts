// 조수 v2 장소 빌더 목록 — 명세 종류(type·style)로 하나를 고른다. 앞에 있는 것이 먼저.
import type { PlaceBuilder, PlaceSpec } from "../../shared/types";
import { interiorBuilder } from "./interior";
import { VILLAGE_BUILDER } from "./village";
import { VILLAGE_POOL_BUILDER } from "./villagePool";
import { DUNGEON_BUILDER } from "./dungeon";
import { JP_CITY_BUILDER } from "./jpCity";
import { MONSTER_TOWN_BUILDER } from "./monsterTown";
import { MODERN_KR_BUILDER } from "./modernCity";
import { JOSEON_BUILDER } from "./joseon";
import { WIZARDING_BUILDER } from "./wizarding";
import { STEAMPUNK_BUILDER } from "./steampunk";
import { CYBERPUNK_BUILDER } from "./cyberpunk";
import { BBOX_DUNGEON_BUILDER, BBOX_VILLAGE_BUILDER } from "./placeLayout";
import { WORLD_PLACE_BUILDER } from "./worldPlace";
import { SHEER_TERRAIN_BUILDER } from "./sheerTerrain";
import { VILLAGE_CANVAS_BUILDER } from "./villageCanvas";

// 직접 설계 야외 캔버스(spec.villageCanvas, Track C)는 최우선 — 모델이 직접 좌표를 설계한 경우 고정 구성기가 덮지 않는다.
// 세계 장소(style "world:…", world.ts)는 그 다음 — 종류가 실내(interior)·바깥(village)이어도 그 세계의 구성기가 짓는다.
// 칩셋 풀 마을(style "pool:…")은 모델이 칸 배치(hints.layout)를 줘도 풀 빌더가 먼저 받는다 — 아니면 칸 배치 빌더가 버들항으로 짓는다.
// 깎아지른 지형(hints.kind 가 sheerTerrainKinds.json 의 종류, sheerTerrain.ts)은 마을 빌더 앞 — 같은 바깥 장소 명세라도 그 종류면 깎아지른 지형을 짓는다.
// 칸 배치(bbox) 빌더는 모델이 배치(spec.dungeonLayout·villageLayout)를 줄 때만 받는다 — 없으면 옛 빌더(같은 id)로.
export const PLACE_BUILDERS: PlaceBuilder[] = [VILLAGE_CANVAS_BUILDER, WORLD_PLACE_BUILDER, VILLAGE_POOL_BUILDER, BBOX_DUNGEON_BUILDER, BBOX_VILLAGE_BUILDER, JOSEON_BUILDER, WIZARDING_BUILDER, STEAMPUNK_BUILDER, CYBERPUNK_BUILDER, MODERN_KR_BUILDER, interiorBuilder, MONSTER_TOWN_BUILDER, JP_CITY_BUILDER, SHEER_TERRAIN_BUILDER, VILLAGE_BUILDER, DUNGEON_BUILDER];

export function builderFor(spec: PlaceSpec): PlaceBuilder | undefined {
  return PLACE_BUILDERS.find((builder) => builder.accepts(spec));
}
