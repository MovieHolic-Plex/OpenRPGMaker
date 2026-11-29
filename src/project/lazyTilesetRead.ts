import type { Project, TilesetDef } from "./types";

/**
 * `projectClone.cloneProjectForMutation` 의 지연 타일셋 사전 → 원본 사전. 사전이 확정(`finishProjectMutation`)되면 빠진다.
 * 이 모듈은 런타임(collision)도 읽으므로 편집기 코드를 끌어들이지 않는다.
 */
const lazyOriginals = new WeakMap<object, Project["tilesets"]>();
const lazyMapOriginals = new WeakMap<object, Project["maps"]>();

export function registerLazyMaps(dictionary: Project["maps"], originals: Project["maps"]): void {
  lazyMapOriginals.set(dictionary, originals);
}

export function unregisterLazyMaps(dictionary: Project["maps"]): void {
  lazyMapOriginals.delete(dictionary);
}

/**
 * 읽기 전용 맵 조회. 도구 초안의 지연 맵 사전에서 아직 아무도 읽지 않은 자리면 복제하지 않고 원본을 돌려준다.
 * 반환값을 고치지 않는 곳에서만 쓴다.
 */
export function readMap<T extends object>(maps: Readonly<Record<string, T>>, id: string): T | undefined {
  const originals = lazyMapOriginals.get(maps);
  if (originals && Object.getOwnPropertyDescriptor(maps, id)?.get) return originals[id] as unknown as T | undefined;
  return maps[id];
}

export function registerLazyTilesets(dictionary: Project["tilesets"], originals: Project["tilesets"]): void {
  lazyOriginals.set(dictionary, originals);
}

export function unregisterLazyTilesets(dictionary: Project["tilesets"]): void {
  lazyOriginals.delete(dictionary);
}

/**
 * 읽기 전용 타일셋 조회. 도구 초안의 지연 사전에서 아직 아무도 읽지 않은 자리면 복제하지 않고 원본을 돌려준다
 * (그 자리의 값은 원본과 같다). 그 밖에는 `tilesets[id]` 그대로다. **반환값을 고치지 않는 곳에서만 쓴다** —
 * 원본은 스토어·되돌리기 기록이 함께 가리킨다.
 *
 * 왜(2026-11-23 실측, 폴른 스타 데모 빌드 1,290s): 도구 호출마다 집 보호·통행 검사가 초안 타일셋을 읽기만 했는데,
 * 읽는 순간 그 타일셋 전체가 깊게 복제되고(397s) 커밋 전에 원본과 값 비교됐다(jsonEqual 72s).
 */
export function readTileset(tilesets: Project["tilesets"], id: string): TilesetDef | undefined {
  const originals = lazyOriginals.get(tilesets);
  if (originals && Object.getOwnPropertyDescriptor(tilesets, id)?.get) return originals[id];
  return tilesets[id];
}

/**
 * 이 사전 자리의 타일셋이 지연 복제 전 불변 원본을 가리키는가.
 * true 면 `readTileset` 이 돌려준 객체는 이 초안에서 수정되지 않은 원본이므로 객체 정체성 기반 캐시를 안전하게 쓸 수 있다.
 */
export function isLazyOriginalTileset(tilesets: Project["tilesets"], id: string): boolean {
  const originals = lazyOriginals.get(tilesets);
  return Boolean(originals && Object.getOwnPropertyDescriptor(tilesets, id)?.get);
}
