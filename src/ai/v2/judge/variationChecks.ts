// 변주 카드의 구조·사건이 게임에 실제로 들어갔나 — 카드가 이름 댄 장치(decks.ts AxisOption.tools)를 저장 문서의 구조(AST)에서 직접 센다.
import type { Project } from "@/project/types";
import { gameVariation } from "../request/world";
import { tagged, type Finding } from "./finding";

/** 자연어 장소명 층수 파싱 휴리스틱을 제거했다(명시적 floorLevel 메타데이터를 사용). */
export function floorOf(_place: string): number | undefined {
  return undefined;
}

/** 자연어 날짜 표현 파싱 휴리스틱을 제거했다(명시적 day 메타데이터를 사용). */
export function dayOf(_text: string): number | undefined {
  return undefined;
}

function hasObjectMatch(node: unknown, predicate: (obj: Record<string, unknown>) => boolean): boolean {
  if (Array.isArray(node)) return node.some((item) => hasObjectMatch(item, predicate));
  if (!node || typeof node !== "object") return false;
  const obj = node as Record<string, unknown>;
  if (predicate(obj)) return true;
  for (const val of Object.values(obj)) {
    if (val && typeof val === "object" && hasObjectMatch(val, predicate)) return true;
  }
  return false;
}

function hasStringValue(node: unknown, target: string): boolean {
  if (node === target) return true;
  if (Array.isArray(node)) return node.some((item) => hasStringValue(item, target));
  if (!node || typeof node !== "object") return false;
  for (const val of Object.values(node as Record<string, unknown>)) {
    if (hasStringValue(val, target)) return true;
  }
  return false;
}

/** 카드가 이름 댄 장치가 저장 문서에 있나(도구별). 표식을 모르는 도구는 undefined — 세지 않는다. */
function deviceBuilt(tool: string, after: Project): boolean | undefined {
  const events = Object.values(after.maps).flatMap((m) => m.events ?? []);
  const commonEvents = after.commonEvents ?? [];
  const hasKind = (kind: string) =>
    hasObjectMatch(events, (o) => o.kind === kind) || hasObjectMatch(commonEvents, (o) => o.kind === kind);
  switch (tool) {
    case "configure_time_system": return !!after.system?.timeSystem && hasKind("timePhase");
    case "make_chase_scene": return hasStringValue(events, "chase");
    case "author_party_split": return hasKind("storeParty");
    case "stage_map_reveal": return hasKind("changeTile");
    default: return undefined;
  }
}

/** 끝맺음 관문 문제 — 게임 하나를 짓는 턴에서, 청사진이 생긴 뒤에만. key = 프로젝트 열쇠(카드 씨앗). */
export function variationStructureProblems(before: Project, after: Project, task: string, key: string | undefined): Finding[] {
  const bp = after.gameBlueprint;
  const route = bp?.steps.length ? bp.steps.map((step) => step.place) : (after.worldGraph?.nodes ?? []).map((node) => after.maps[node.mapId]?.name).filter((name): name is string => !!name);
  if (!route.length || !key) return [];
  const v = gameVariation(before, key, task).variation;
  if (!v) return [];
  const problems: Finding[] = [];
  const structure = v.structure;
  if (structure?.tools?.length) {
    const counted = structure.tools.map((tool) => deviceBuilt(tool, after)).filter((built): built is boolean => built !== undefined);
    if (counted.length && !counted.some(Boolean)) {
      problems.push(tagged("game", "변주 구조", `카드 구조 «${structure.ko}» 를 짓는 장치가 게임에 없다 — ${structure.tools.join(", ")} 로 짓는다.`));
    }
  }
  return problems;
}
