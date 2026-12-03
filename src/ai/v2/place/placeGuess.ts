// 청사진 장소 이름 → 짓는 명세(PlaceSpec) 추정 — 끝맺음 단계가 모델이 짓지 않은 청사진 장소를 대신 지을 때 쓴다.
//
// 왜(2026-10-28 스위트): 싼 모델은 청사진에 장소 셋을 적고 하나만 짓고 끝냈다(blueprint-place-missing/unreachable).
// 종류는 모델이 그 장소에 대해 이미 말한 것에서만 온다(placeSpecFor) — 이름·장르 낱말로 추측하지 않는다(2026-12-01 하네스 걷기 §10 6번, AUDIT 6.14).
// 모르는 장소는 짓지 않고 모델에게 종류를 적어 지으라고 돌려준다.
// 화풍(style)은 이 게임에 이미 있는 같은 종류 맵의 칩셋에서 물려받는다 — 칩셋 계열을 섞지 않는다.
import type { Project } from "@/project/types";
import type { PlaceSpec, PlaceType } from "../shared/types";

/** 맵 칩셋 → 이 계열 실내·거리를 짓는 style. */
function styleOfTileset(tilesetId: string): string | undefined {
  if (tilesetId.includes("wizard")) return "wizarding";
  if (tilesetId.includes("sengoku") || tilesetId.includes("edo")) return "sengoku";
  if (tilesetId.includes("jp_city")) return "jp-modern";
  if (tilesetId.includes("modern_city") || tilesetId.includes("modern_campus") || tilesetId.includes("kr_modern")) return "modern";
  return undefined;
}

/**
 * 모델이 이 실행에서 그 장소에 대해 말한 것 — 끝맺음 자동 짓기는 이것만 읽는다(V2Session.placeFacts).
 * asked = make_place 로 보낸 마지막 명세(거절됐어도 남는다) · kind = 세계 없는 청사진의 places 나 할 일 목록에 적은 종류 · from = 청사진에 적은 앞 장소.
 */
export interface PlaceFacts { readonly asked?: PlaceSpec; readonly kind?: string; readonly from?: string; /** 청사진에 적힌 이름 그대로(열쇠는 공백을 뺀 이름). */ readonly name?: string }

/** 장소 사실의 열쇠 — 공백을 뺀 이름(청사진의 place 와 make_place 의 name 은 같은 이름을 쓴다). */
export const placeFactKey = (name: string): string => name.normalize("NFC").replace(/\s+/gu, "").toLowerCase();

const TYPES: readonly PlaceType[] = ["interior", "village", "dungeon", "cave", "street", "house"];
/** 모델이 적은 종류 낱말이 곧 짓는 종류의 이름일 때만 그 종류 — «field» 는 바깥 들판이다(들판 빌더가 없어 숲 던전이 가장 가깝다). 세계의 종류 id(lake·tomb…)는 여기서 읽지 않는다. */
function typeFromKind(kind: string | undefined): { type: PlaceType; theme?: string } | undefined {
  const k = (kind ?? "").trim().toLowerCase();
  if (k === "field") return { type: "dungeon", theme: "forest" };
  return (TYPES as readonly string[]).includes(k) ? { type: k as PlaceType } : undefined;
}

const INDOOR_TILESET_TOKENS = ["interior", "wizard", "sengoku", "modern_city", "campus", "gothic"] as const;

/** 실내 맵인가 — 실내 기후 또는 실내 칩셋. 이미 선 맵은 이름이 아니라 맵이 사실이다. */
export const isIndoorMap = (m: { readonly tilesetId: string }): boolean =>
  (m as unknown as { climate?: { mode?: string } }).climate?.mode === "indoor" || INDOOR_TILESET_TOKENS.some((tok) => m.tilesetId.includes(tok));

/**
 * 청사진 장소 하나를 짓는 명세 — 모델이 말한 사실만:
 * ① 모델이 그 장소로 make_place 를 부른 적이 있으면 그 명세(종류·화풍·방 목록 — 거절됐어도. 거절된 칸 배치는 쓰지 않는다) ② 청사진·할 일에 적은 종류.
 * 둘 다 없으면 undefined — 짓지 않고 모델에게 종류를 묻는다. 이름 낱말(서재·동굴·마을…)과 장르 낱말(모험·추리…)로 추측하지 않는다(AUDIT 6.14).
 * 왜(2026-11-15 확인 빌드 r6, r5a 재생): 모델이 실내로 청했다 칸 배치가 거절된 「방앗간 안」 을 끝맺음이 이름·장르로 추측해(모험 = 마을) 42×45 강마을 한 장으로 세웠다.
 */
export function placeSpecFor(name: string, project: Project, facts: PlaceFacts = {}): PlaceSpec | undefined {
  const asked = facts.asked;
  const fromKind = typeFromKind(facts.kind);
  const type: PlaceType | undefined = asked?.type ?? fromKind?.type;
  if (!type) return undefined;
  // 같은 종류(실내끼리·바깥끼리)의 기존 맵 칩셋 계열에서 style 을 물려받는다.
  const inside = type === "interior" || type === "house";
  // 같은 종류 맵이 하나라도 있으면 그 칩셋이 정답이다(기본 손 도트 실내면 style 없음 = fantasy) — 요청 낱말로 다른 계열을 고르지 않는다
  // (standin magic: 「마법학교」 낱말로 wizarding 을 골랐다가 atlas_biome_interior 맵과 계열이 달라 거부됐다).
  const sameKind = Object.values(project.maps).find((m) => isIndoorMap(m) === inside);
  // 화풍은 모델이 적은 것, 없으면 같은 종류 맵의 칩셋 — 요청 낱말(마법 학교·전국…)로 고르지 않는다(2026-11-30).
  const style = asked?.style ?? (sameKind ? styleOfTileset(sameKind.tilesetId) : undefined);
  const theme = asked?.theme ?? (!asked ? fromKind?.theme : undefined);
  // 모델이 보낸 명세의 종류·화풍·방 목록·던전 설계는 그대로 쓴다 — 맵 id·씨앗(짓는 쪽이 새로 정한다)과 실내 칸 배치는 뺀다.
  // 칸 배치는 거절된 것이다: 걸리는 기물을 빼고 깔면 방이 휑하다(r5a 재생 선술집: 기물 26개짜리 배치에 문제 15건) — 방은 종전대로 설계를 따로 받는다(designMissingRooms).
  const { mapId: _mapId, salt: _salt, variety: _variety, gate: _gate, layout: _layout, ...rest } = (asked ?? {}) as PlaceSpec;
  return { ...(asked ? rest : {}), type, name, ...(style ? { style } : {}), ...(theme ? { theme } : {}), size: asked?.size ?? "small" };
}
