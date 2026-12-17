// editor/tools/composerSeed.ts
// 맵 구성기(compose_*_map)가 seed 생략 시 매번 0으로 고정되어 똑같은 맵이 반복되는 문제를 막는다.
// - 명시적 정수 seed(>= 0)가 들어오면 100% 그대로 보존한다(기존 테스트·재현성 유지).
// - seed 가 생략되면 프로젝트명·맵 id·맵 이름·맵 수·기존 구성기 맵 수를 조합해 FNV-1a 결정론적 해시 시드를 뽑는다.
import type { GameMap, Project } from "@/project/types";

export function fnv1a32(input: string): number {
  let h = 2166136261;
  for (let i = 0; i < input.length; i += 1) {
    h = Math.imul(h ^ input.charCodeAt(i), 16777619) >>> 0;
  }
  return h >>> 0;
}

/**
 * 구성기 도구에서 쓸 최종 시드를 결정한다.
 * - `rawSeed` 가 0 이상 정수면 그대로 반환.
 * - 생략되면 프로젝트·맵 메타와 같은 타일셋 맵 개수를 섞어 매번 다른 양의 정수(1..99991)를 반환한다.
 */
export function resolveComposerSeed(
  draft: Project,
  map: Pick<GameMap, "id" | "name" | "tilesetId">,
  rawSeed: unknown,
  salt = "",
): number {
  if (typeof rawSeed === "number" && Number.isInteger(rawSeed) && rawSeed >= 0) {
    return rawSeed;
  }
  const sameTilesetCount = Object.values(draft.maps).filter((m) => m.tilesetId === map.tilesetId).length;
  const key = `${draft.meta?.title ?? ""}|${map.id}|${map.name}|${map.tilesetId}|${salt}|${Object.keys(draft.maps).length}|${sameTilesetCount}`;
  return 1 + (fnv1a32(key) % 99991);
}

/**
 * 같은 프로젝트 안에서 이미 사용된 스타일 태그(예: `ship-style:pirate`)를 피해
 * 아직 안 쓴 스타일을 우선 골라 준다.
 */
export function pickNonRepeatingTagStyle<T extends string>(
  draft: Project,
  currentMapId: string,
  candidates: readonly T[],
  seed: number,
  tagPrefix: string,
): T {
  const used = new Set<string>();
  for (const m of Object.values(draft.maps)) {
    if (m.id === currentMapId) continue;
    for (const loc of m.locations ?? []) {
      for (const tag of loc.tags ?? []) {
        if (tag.startsWith(tagPrefix)) {
          used.add(tag.slice(tagPrefix.length));
        }
      }
    }
  }
  const fresh = candidates.filter((c) => !used.has(c));
  const pool = fresh.length > 0 ? fresh : candidates;
  return pool[Math.abs(seed) % pool.length]!;
}
