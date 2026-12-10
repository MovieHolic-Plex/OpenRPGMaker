// 맵 묶음 분할·병합. 다중 에이전트가 각자 맵 하나씩 맡아 병렬로 일한 뒤 결과를 한 프로젝트로 합친다.
//
// 「맵 묶음」= 맵 + mapTree 에서 그 맵 아래 달린 부분 트리(실내 맵 등 파생 맵 포함).
// 집 시공이 실내 맵을 새로 만들면 부모 맵의 자식으로 단다(houseKitDomain). 그래서 `maps.<id>`
// 한 키만 복사하면 실내 맵과 mapTree 항목이 떨어진다 — 2026-09-09 스파이크에서 실측한 구멍.
//
// 병합은 base 를 기준으로 각 결과의 묶음만 옮긴다. 묶음 밖 변경은 버리고 `spills` 로 보고한다.
// 최종 무결성은 호출자가 commitChangeset 게이트로 확인한다(이 모듈은 게이트를 대신하지 않는다).
//
// 다만 **묶음이 새로 만든 정의는 함께 옮긴다**(2026-09-14). 맵 이벤트는 다른 컬렉션을 가리키기
// 때문이다 — `place_battle_blocker` 가 만드는 「클리어 스위치」가 그 예다. 정의를 버리면 병합본은
// 자기 이벤트가 가리키는 스위치가 없는 프로젝트가 되고, 커밋 게이트가 serialize 왕복에서 그걸
// 잡아 **에이전트가 한 일 전부를 거부**한다(실측: `/pi` → "적용 실패(commit-rejected):
// 직렬화 왕복 실패: setSwitch: switchId가 존재하지 않습니다: sw_ev_battle_<uuid>_clear").
// 옮기는 것은 «만든 것»뿐이다 — 기존 항목의 수정·삭제는 여전히 범위 밖 편집이라 버리고 보고한다.

import type { GameMap, MapTreeNode, Project, TilesetDef } from "@/project/types";
import type { WorldRelation } from "@/project/world/types";
import { copyTilesetDictionaryPreservingLazy, pendingDefaultTilesetBuilder } from "@/project/defaults/lazyDefaultTilesets";
import { jsonEqual } from "@/util/structuralJson";

export interface MapBundleResult {
  readonly mapIds: readonly string[];
  readonly project: Project;
  /**
   * 이 결과의 묶음에서 빼는 맵(따로 맡은 맵) — 부분 트리에 달려 있어도 그 맵과 그 아래는 묶음이 아니다.
   * 팀 실행만 준다(`worldNodeMapIds`): 빈 프로젝트의 시작 맵은 트리 뿌리라 build_world 가 만든 숲·동굴이 그 자식이 되고,
   * 비우면 시작 맵 담당의 묶음이 곧 모든 맵이다. 비우면 예전 그대로(부분 트리 전부).
   */
  readonly independentMapIds?: readonly string[];
  /**
   * 이 결과를 만든 에이전트가 출발한 사본. 범위 밖 변경 감사에만 쓴다(병합은 언제나 `base` 위에
   * 얹는다). 비동기 배정에서는 에이전트가 도는 동안 다른 에이전트의 결과가 먼저 병합돼 병합
   * base 가 앞서 나간다 — 그때 병합 base 로 감사하면 남이 바꾼 맵이 이 에이전트의 spill 로
   * 잘못 잡힌다. 비우면 병합 base 를 쓴다.
   */
  readonly base?: Project;
}

export interface MapBundleSpill {
  readonly mapIds: readonly string[];
  /** 묶음 밖에서 바뀐 키. `maps.<id>` 또는 최상위 키. */
  readonly keys: readonly string[];
}

export interface MergeMapBundlesResult {
  readonly project: Project;
  readonly spills: readonly MapBundleSpill[];
  /**
   * 둘 이상의 결과가 같은 맵을 묶음에 넣었거나(맵 id), 같은 프로젝트 설정을 서로 다르게 새로
   * 켰다(`system.<key>`). 어느 쪽이든 뒤의 결과가 이겼으니 호출자가 알려야 한다.
   */
  readonly conflicts: readonly string[];
}

/**
 * 키 순서와 무관한 같음. 도구 후처리·정규화가 손대지 않은 맵의 키 순서만 바꾸는 일이 있어
 * (실측 2026-09-23: map_east 에 place_battle_blocker → map_west 키 순서만 바뀜) JSON.stringify
 * 비교는 아무도 안 건드린 맵을 「범위 밖 변경 버림」 으로 보고했다.
 */
function same(a: unknown, b: unknown): boolean {
  return jsonEqual(a, b);
}

function clone<T>(value: T): T {
  return structuredClone(value);
}

/**
 * 병합 기준 사본: 번들 지연 타일셋(49개·74MB)을 깨우지 않고 사전 참조를 보존하며,
 * 불변 공유 엔트리(tilesets·assets·기존 database 레코드)는 참조를 유지해 체크포인트마다 수백 MB 직렬화를 막는다.
 */
function cloneBase(base: Project): Project {
  const { tilesets, assets, database, ...rest } = base;
  const clonedDatabase = Object.fromEntries(
    Object.entries(database).map(([key, rows]) => [key, Array.isArray(rows) ? [...rows] : structuredClone(rows)]),
  ) as unknown as Project["database"];
  return {
    ...structuredClone(rest),
    database: clonedDatabase,
    tilesets: copyTilesetDictionaryPreservingLazy(tilesets),
    assets: {
      ...assets,
      sprites: { ...assets.sprites },
      uploaded: { ...assets.uploaded },
    },
  };
}

export function findMapTreeNode(root: MapTreeNode | undefined, mapId: string): MapTreeNode | null {
  if (!root) return null;
  if (root.mapId === mapId) return root;
  for (const child of root.children ?? []) {
    const found = findMapTreeNode(child, mapId);
    if (found) return found;
  }
  return null;
}

function findMapTreeParent(root: MapTreeNode | undefined, mapId: string): MapTreeNode | null {
  if (!root) return null;
  for (const child of root.children ?? []) {
    if (child.mapId === mapId) return root;
    const found = findMapTreeParent(child, mapId);
    if (found) return found;
  }
  return null;
}

function collectTreeIds(node: MapTreeNode, out: string[], independent: ReadonlySet<string>): void {
  out.push(node.mapId);
  for (const child of node.children ?? []) if (!independent.has(child.mapId)) collectTreeIds(child, out, independent);
}

/**
 * 맵 + mapTree 부분 트리의 맵 id 들. 트리에 없는 맵은 자기 자신만.
 * `independent` 에 든 맵(뿌리 자신은 빼고)은 그 아래까지 묶음에서 뺀다 — 따로 맡은 맵이다(MapBundleResult.independentMapIds).
 */
export function mapBundleIds(project: Project, mapId: string, independent: readonly string[] = []): string[] {
  const node = findMapTreeNode(project.mapTree, mapId);
  if (!node) return [mapId];
  const ids: string[] = [];
  collectTreeIds(node, ids, new Set(independent.filter((id) => id !== mapId)));
  return ids;
}

/**
 * 세계 그래프(build_world)의 장소 맵 — 팀 실행에서 맵마다 따로 맡는 단위다. 프로젝트에 실제로 있는 맵만.
 * 실내·파생 맵은 세계 노드가 아니라 부모 맵 묶음에 남는다.
 */
export function worldNodeMapIds(project: Pick<Project, "maps" | "worldGraph">): string[] {
  return [...new Set((project.worldGraph?.nodes ?? []).map((node) => node.mapId).filter((id) => Boolean(project.maps[id])))];
}

function pruneSubtrees(node: MapTreeNode, roots: ReadonlySet<string>): MapTreeNode {
  // 묶음 루트의 부분 트리는 통째로 비운다. 자식으로 만나는 묶음 루트는 아래 filter 가 걷어내지만,
  // **트리 루트 자신이 묶음 루트일 때**(빈 프로젝트의 시작 맵이 그렇다 — blankProject 의
  // `mapTree.mapId = startMapId`) filter 는 자기 자신을 걷어내지 못한다. 그래서 루트 밑에 새로
  // 달린 실내 맵 노드가 감사에 남아 base 와 달라 보였고, 실제로는 병합된 변경을 팀 보드가
  // 「범위 밖 변경 버림 (시공): mapTree」 로 보고했다(실측: 2026-09-17 조수 로그 [33][37][59][61]).
  if (roots.has(node.mapId)) return { ...node, children: [] };
  return {
    ...node,
    children: (node.children ?? []).filter((child) => !roots.has(child.mapId)).map((child) => pruneSubtrees(child, roots)),
  };
}

function bundleMapIdSet(base: Project, result: Project, mapIds: readonly string[], independent: readonly string[] = []): Set<string> {
  const bundle = new Set<string>();
  for (const id of mapIds) {
    for (const bid of mapBundleIds(result, id, independent)) bundle.add(bid);
    for (const bid of mapBundleIds(base, id, independent)) bundle.add(bid);
  }
  return bundle;
}

/** 묶음 밖에서 달라진 맵만(`maps.<id>`). 호출 시점 범위 가드(toolAdapter)와 `mapBundleSpill` 이 같은 판정을 쓴다. */
export function mapBundleMapSpill(base: Project, result: Project, mapIds: readonly string[], independent: readonly string[] = []): string[] {
  const bundle = bundleMapIdSet(base, result, mapIds, independent);
  const spill: string[] = [];
  const ids = new Set([...Object.keys(base.maps ?? {}), ...Object.keys(result.maps ?? {})]);
  for (const id of ids) {
    if (bundle.has(id)) continue;
    if (!same(base.maps?.[id], result.maps?.[id])) spill.push(`maps.${id}`);
  }
  return spill;
}

/** 묶음 밖에서 달라진 키. 범위를 벗어난 에이전트를 잡아내는 감사용. */
export function mapBundleSpill(base: Project, result: Project, mapIds: readonly string[], independent: readonly string[] = []): string[] {
  const roots = new Set(mapIds);
  const spill: string[] = [];
  const keys = new Set([...Object.keys(base), ...Object.keys(result)]);
  for (const key of keys) {
    // 조수 실행기 내부 장부(할 일·이어 하기·장소 기억·VQA 장부)는 사용자 게임 데이터 편집이 아니다 — 범위 밖 spill 로 보고하지 않는다.
    if (key === "assistantTodo") continue;
    if (key === "maps") {
      spill.push(...mapBundleMapSpill(base, result, mapIds, independent));
      continue;
    }
    if (key === "mapTree") {
      const a = base.mapTree ? pruneSubtrees(base.mapTree, roots) : undefined;
      const b = result.mapTree ? pruneSubtrees(result.mapTree, roots) : undefined;
      if (!same(a, b)) spill.push("mapTree");
      continue;
    }
    const a = (base as unknown as Record<string, unknown>)[key];
    const b = (result as unknown as Record<string, unknown>)[key];
    if (!same(a, b)) spill.push(key);
  }
  return spill.sort();
}

/**
 * 부분 트리 3방향 병합. 기준은 이 에이전트가 출발한 사본(started)이다.
 *
 * 예전에는 결과의 부분 트리로 통째로 갈아 끼웠다. 묶음 뿌리가 트리 루트(빈 프로젝트의 시작 맵)면
 * 부분 트리가 곧 전체 트리라서, 늦게 끝난 시작 맵 담당이 그 사이 다른 담당이 단 맵 노드를
 * 출발 사본의 옛 트리로 지웠다. 이제 «이 에이전트가 바꾼 것» 만 옮긴다: 결과에만 있는 자식은 더하고,
 * 출발 사본에 있었는데 결과에서 뺀 자식은 빼고, 출발 뒤 남이 더한 자식은 그대로 둔다.
 */
function mergeTreeNode(mergedRoot: MapTreeNode, target: MapTreeNode, started: MapTreeNode | null, result: MapTreeNode): void {
  if (result.kind !== (started ?? target).kind) target.kind = result.kind;
  if (result.name !== (started ?? target).name) target.name = result.name;
  const startedIds = new Set((started?.children ?? []).map((child) => child.mapId));
  const resultIds = new Set(result.children.map((child) => child.mapId));
  const next: MapTreeNode[] = [];
  for (const resultChild of result.children) {
    const existing = target.children.find((child) => child.mapId === resultChild.mapId);
    const startedChild = started?.children.find((child) => child.mapId === resultChild.mapId) ?? null;
    if (existing) {
      mergeTreeNode(mergedRoot, existing, startedChild, resultChild);
      next.push(existing);
      continue;
    }
    // 출발 사본엔 여기 있었는데 지금 병합본엔 없다 — 그 사이 남이 옮기거나 뺐다. 남의 결정을 따른다.
    if (startedChild) continue;
    // 이 에이전트가 새로 단 자식. 병합본 다른 자리에 있으면 이 에이전트가 이리로 옮긴 것이다.
    const elsewhere = findMapTreeParent(mergedRoot, resultChild.mapId);
    if (elsewhere) elsewhere.children = elsewhere.children.filter((child) => child.mapId !== resultChild.mapId);
    next.push(clone(resultChild));
  }
  for (const child of target.children) {
    if (resultIds.has(child.mapId)) continue;
    // 출발 사본에 있었는데 결과에서 빠졌다 — 이 에이전트가 뺐다. 출발 뒤 남이 더한 것은 남긴다.
    if (startedIds.has(child.mapId)) continue;
    next.push(child);
  }
  target.children = next;
}

function replaceOrAttachSubtree(
  mergedRoot: MapTreeNode,
  startedRoot: MapTreeNode | undefined,
  resultRoot: MapTreeNode | undefined,
  mapId: string,
): void {
  const resultNode = findMapTreeNode(resultRoot, mapId);
  const mergedParent = findMapTreeParent(mergedRoot, mapId);
  if (!resultNode) {
    // 에이전트가 트리에서 맵을 뺐다 — 묶음 소유자니 그대로 따른다.
    if (mergedParent) mergedParent.children = mergedParent.children.filter((child) => child.mapId !== mapId);
    return;
  }
  const mergedNode = findMapTreeNode(mergedRoot, mapId);
  if (mergedNode) {
    mergeTreeNode(mergedRoot, mergedNode, findMapTreeNode(startedRoot, mapId), resultNode);
    return;
  }
  // base 트리에 없던 맵: 결과 트리의 부모가 병합 트리에 있으면 그 밑에, 아니면 루트에 단다.
  const resultParent = findMapTreeParent(resultRoot, mapId);
  const target = (resultParent && findMapTreeNode(mergedRoot, resultParent.mapId)) ?? mergedRoot;
  target.children = [...(target.children ?? []), clone(resultNode)];
}

export interface MergeMapBundlesOptions {
  /**
   * 단일 사용자 드래그 영역 턴처럼 맵/타일셋 공간 경계만 잠그고,
   * 데이터베이스 레코드 수정·세션 시작 골드/소지품·타이틀/엔딩/퀘스트 갱신은 3방향으로 보존할 때 true.
   */
  readonly allowRegionGlobals?: boolean;
}

/** id 또는 key 로 식별되는 레코드(퀘스트 등). */
function recordKeyOf(entry: unknown): string | undefined {
  if (!entry || typeof entry !== "object") return undefined;
  const rec = entry as { id?: unknown; key?: unknown };
  if (typeof rec.id === "string" && rec.id) return rec.id;
  if (typeof rec.key === "string" && rec.key) return rec.key;
  return undefined;
}

function mergeArrayByKey<T>(
  started: readonly T[],
  result: readonly T[],
  target: readonly T[],
  allowUpdates: boolean,
): readonly T[] {
  const startedMap = new Map<string, T>();
  for (const item of started) {
    const k = recordKeyOf(item);
    if (k) startedMap.set(k, item);
  }
  const resultMap = new Map<string, T>();
  for (const item of result) {
    const k = recordKeyOf(item);
    if (k) resultMap.set(k, item);
  }
  let changed = false;
  const nextTarget = target.map((cur) => {
    if (!allowUpdates) return cur;
    const k = recordKeyOf(cur);
    if (!k) return cur;
    const resItem = resultMap.get(k);
    const startItem = startedMap.get(k);
    if (resItem && startItem && !same(resItem, startItem) && same(cur, startItem)) {
      changed = true;
      return clone(resItem);
    }
    return cur;
  });
  const known = new Set([...startedMap.keys(), ...target.map(recordKeyOf).filter((k): k is string => Boolean(k))]);
  const added = result.filter((entry) => {
    const k = recordKeyOf(entry);
    return k !== undefined && !known.has(k);
  });
  if (!changed && added.length === 0) return target;
  return [...nextTarget, ...clone(added)];
}
interface IdRecord {
  readonly id: string;
}

/**
 * `started` 에 없고 `target` 에도 없는(= 묶음이 새로 만든) `result` 항목만 `target` 뒤에 얹는다.
 * 셋을 다 받는 이유: 「만든 것」의 기준은 에이전트가 출발한 사본이고, 중복 방지의 기준은 지금까지
 * 병합된 결과다. 둘을 한 집합으로 뭉개면 이미 병합된 항목을 두 번째 결과가 덮어쓴다.
 */
function createdById<T extends IdRecord>(
  started: readonly T[],
  result: readonly T[],
  target: readonly T[],
): readonly T[] {
  const known = new Set([...started, ...target].map((entry) => entry.id));
  const added = result.filter((entry) => !known.has(entry.id));
  return added.length === 0 ? target : [...target, ...clone(added)];
}

/** id 키로 묶인 레코드(tilesets·assets.sprites 처럼 키가 곧 id 인 것)의 새 항목만 얹는다(기존 지연 타일셋 접근자를 깨우지 않게 Object.keys 사용). */
function createdByKey<T>(
  started: Record<string, T>,
  result: Record<string, T>,
  target: Record<string, T>,
): Record<string, T> {
  const addedKeys = Object.keys(result).filter((key) => !(key in started) && !(key in target));
  if (addedKeys.length === 0) return target;
  const out = copyTilesetDictionaryPreservingLazy(target as Record<string, unknown>) as Record<string, T>;
  for (const key of addedKeys) out[key] = clone(result[key]!);
  return out;
}

/**
 * 묶음이 **덧댄 타일 이식**만 기존 타일셋에 옮긴다.
 *
 * 타일셋은 `createdByKey` 가 «새 타일셋» 만 옮기므로, 집·여관 시공이 기존 타일셋에 미는 이식
 * (`village/builder.ts` 의 `ensureInnSignGraft` 가 그렇다 — combined_town 에 없는 여관 간판을
 * 슬롯 443 에 이식한다)은 통째로 버려졌다. 실측: 이식 1건이 병합본에서 0건이 되는데 **커밋
 * 게이트는 통과**한다 — 맵은 443 을 깔았지만 이식이 없어 엉뚱한 타일이 그려진 채 저장된다.
 *
 * 옮기는 것은 «없던 targetTile 을 덧댄 것» 뿐이다. 이식 교체·삭제와 타일셋의 다른 필드는 여전히
 * 범위 밖 편집이라 버리고 보고한다 — 저작 범위 규칙(`authorVillageScope.allowedTargetTilesetChange`)
 * 이 허용하는 것과 같은 모양이다.
 */
function remapTileArray(tiles: number[] | undefined, remap: ReadonlyMap<number, number>): void {
  if (!tiles) return;
  for (let i = 0; i < tiles.length; i += 1) {
    const next = remap.get(tiles[i]!);
    if (next !== undefined) tiles[i] = next;
  }
}

function remapTileStacks(stacks: Record<number, number[]> | undefined, remap: ReadonlyMap<number, number>): void {
  if (!stacks) return;
  for (const stack of Object.values(stacks)) remapTileArray(stack, remap);
}

function remapMapTileIds(map: GameMap, remap: ReadonlyMap<number, number>): void {
  if (remap.size === 0) return;
  remapTileArray(map.lowerTiles, remap);
  remapTileArray(map.lowerOverlayTiles, remap);
  remapTileArray(map.upperTiles, remap);
  remapTileArray(map.upperOverlayTiles, remap);
  remapTileStacks(map.lowerTileStacks, remap);
  remapTileStacks(map.upperTileStacks, remap);
}

function carryCreatedGrafts(merged: Project, started: Project, result: Project): Map<string, Map<number, number>> {
  const remaps = new Map<string, Map<number, number>>();
  for (const id of Object.keys(result.tilesets)) {
    if (pendingDefaultTilesetBuilder(result.tilesets, id) && pendingDefaultTilesetBuilder(started.tilesets, id)) continue;
    const resultTileset = result.tilesets[id]!;
    const target = merged.tilesets[id];
    const startedTileset = started.tilesets[id];
    // 새 타일셋은 createdByKey 가 통째로 옮긴다. 여기는 «양쪽에 있는» 타일셋만 본다.
    if (!target || !startedTileset) continue;
    // 이식과 함께 온 오토타일 그룹(굽이숲 `forest_harmony_grove_47` — ensureForestGroveTileset). 그룹이
    // 빠지면 이식 칸이 이어지지 않고, 다음 나무 시공이 그룹이 없다며 같은 수관을 끝에 또 이식한다
    // (2026-09-23 실측: 병합본에 이식 47칸·꼬리는 왔는데 그룹만 없었다). 새 id 만 옮긴다.
    const targetGroups = target.autotileGroups ?? [];
    const groups = createdById(startedTileset.autotileGroups ?? [], resultTileset.autotileGroups ?? [], targetGroups);
    const startedTargets = new Set((startedTileset.tileGrafts ?? []).map((graft) => graft.targetTile));
    const targetBySlot = new Map((target.tileGrafts ?? []).map((graft) => [graft.targetTile, graft] as const));
    const targetBySource = new Map<string, number>((target.tileGrafts ?? []).map((graft) => [`${graft.sourceChipset}#${graft.sourceTile}`, graft.targetTile] as const));
    const newlyCreated = (resultTileset.tileGrafts ?? []).filter((graft) => !startedTargets.has(graft.targetTile));
    // 게임 겉모습(tileset.look): 묶음이 그 칩셋의 첫 맵을 지으며 고른 값 — 시작 때도 병합본에도 없을 때만 옮긴다(project/tilesetLook.ts).
    const look = !startedTileset.look && !target.look ? resultTileset.look : undefined;
    const startedStrips = new Set((startedTileset.animationStrips ?? []).map((s) => s.baseTile));
    const existingStrips = new Set((target.animationStrips ?? []).map((s) => s.baseTile));
    const newlyCreatedStrips = (resultTileset.animationStrips ?? []).filter((s) => !startedStrips.has(s.baseTile));
    if (newlyCreated.length === 0 && groups === targetGroups && !look && newlyCreatedStrips.length === 0) continue;

    // 병렬 워커 둘이 같은 출발 스냅샷에서 서로 다른 이식(예: 물가 둑 vs 나무 그림자)을 추가하면
    // 동일한 targetTile 번호에서 충돌할 수 있다(실측 2026-12-01). 충돌 슬롯을 버리지 않고
    // 같은 원본이면 기존 슬롯으로 합치고, 다른 원본이면 새 꼬리 슬롯을 배정해 맵 타일 참조까지 리매핑한다.
    const remap = new Map<number, number>();
    const added: Array<{ graft: NonNullable<TilesetDef["tileGrafts"]>[number]; oldTile: number }> = [];
    let nextSlot = Math.max(target.count, ...[...targetBySlot.keys()].map((slot) => slot + 1));
    for (const graft of newlyCreated) {
      const srcKey = `${graft.sourceChipset}#${graft.sourceTile}`;
      const existingSlot = targetBySource.get(srcKey);
      if (existingSlot !== undefined) {
        if (existingSlot !== graft.targetTile) remap.set(graft.targetTile, existingSlot);
        continue;
      }
      if (!targetBySlot.has(graft.targetTile) && graft.targetTile >= target.count) {
        added.push({ graft: clone(graft), oldTile: graft.targetTile });
        targetBySlot.set(graft.targetTile, graft);
        targetBySource.set(srcKey, graft.targetTile);
        nextSlot = Math.max(nextSlot, graft.targetTile + 1);
      } else if (!targetBySlot.has(graft.targetTile)) {
        added.push({ graft: clone(graft), oldTile: graft.targetTile });
        targetBySlot.set(graft.targetTile, graft);
        targetBySource.set(srcKey, graft.targetTile);
      } else {
        const allocated = nextSlot++;
        const relocated = { ...clone(graft), targetTile: allocated };
        added.push({ graft: relocated, oldTile: graft.targetTile });
        targetBySlot.set(allocated, relocated);
        targetBySource.set(srcKey, allocated);
        remap.set(graft.targetTile, allocated);
      }
    }
    if (remap.size > 0) remaps.set(id, remap);
    const addedStrips = newlyCreatedStrips
      .map((s) => ({ ...clone(s), baseTile: remap.get(s.baseTile) ?? s.baseTile }))
      .filter((s) => !existingStrips.has(s.baseTile));
    if (added.length === 0 && groups === targetGroups && !look && addedStrips.length === 0) continue;

    const next = added.length === 0
      ? { ...target }
      : { ...target, tileGrafts: [...(target.tileGrafts ?? []), ...added.map((entry) => entry.graft)] };
    if (groups !== targetGroups) {
      const remapTile = (tile: number) => remap.get(tile) ?? tile;
      const remapRecord = (rec: Record<string, number>): Record<string, number> => {
        const out: Record<string, number> = {};
        for (const [k, v] of Object.entries(rec)) out[k] = remapTile(v);
        return out;
      };
      const targetGroupIds = new Set(targetGroups.map((g) => g.id));
      next.autotileGroups = groups.map((group) => {
        if (remap.size === 0 || targetGroupIds.has(group.id)) return group;
        const copy = clone(group);
        copy.memberTileIds = copy.memberTileIds.map(remapTile);
        if (copy.connectTileIds) copy.connectTileIds = copy.connectTileIds.map(remapTile);
        if (copy.triggerTileIds) copy.triggerTileIds = copy.triggerTileIds.map(remapTile);
        copy.variantMap = remapRecord(copy.variantMap);
        if (copy.interiorVariants) copy.interiorVariants = copy.interiorVariants.map((row) => row.map(remapTile));
        if (copy.phaseVariants) {
          copy.phaseVariants = { ...copy.phaseVariants, maps: copy.phaseVariants.maps.map(remapRecord) };
        }
        if (copy.composer) {
          copy.composer = {
            ...copy.composer,
            overhangOnTiles: copy.composer.overhangOnTiles.map(remapTile),
            sprites: copy.composer.sprites.map((sp) => ({ ...sp, tiles: sp.tiles.map((t) => (t >= 0 ? remapTile(t) : t)) })),
          };
        }
        return copy;
      });
    }
    if (look) next.look = clone(look);
    if (addedStrips.length > 0) {
      next.animationStrips = [...(target.animationStrips ?? []), ...addedStrips];
    }
    // 끝을 넘는 슬롯에 이식하면 addTileGraft 가 count 와 타일별 배열을 먼저 늘린다. 이식만 옮기면
    // 병합본이 `targetTile out of range (count 확장 누락)` 로 게이트에서 거부된다(2026-09-23 실측).
    // 재배치된 슬롯까지 포함해 타일별 배열(passability/priority/terrain/tileMeta)을 정확히 복사·확장한다.
    const needed = Math.max(target.count, ...added.map((entry) => entry.graft.targetTile + 1));
    if (needed > target.count) {
      const targetLen = target.count;
      const growCount = Math.max(needed, remap.size === 0 && resultTileset.count >= needed ? resultTileset.count : needed);
      next.count = growCount;
      const growArray = <T>(own: readonly T[] | undefined, src: readonly T[] | undefined, fallback: T): T[] => {
        const arr = own ? [...own] : [];
        while (arr.length < growCount) {
          const i = arr.length;
          arr.push(remap.size === 0 && src && i >= targetLen && i < src.length ? clone(src[i]!) : clone(fallback));
        }
        if (src) {
          for (const { graft, oldTile } of added) {
            if (oldTile >= 0 && oldTile < src.length && graft.targetTile >= targetLen && graft.targetTile < arr.length) {
              arr[graft.targetTile] = clone(src[oldTile]!);
            }
          }
        }
        return arr;
      };
      next.passability = growArray(target.passability, resultTileset.passability, { up: true, down: true, left: true, right: true });
      next.priority = growArray(target.priority, resultTileset.priority, "lower");
      next.terrain = growArray(target.terrain, resultTileset.terrain, 0);
      if (target.tileMeta || resultTileset.tileMeta) {
        next.tileMeta = growArray(target.tileMeta ?? [], resultTileset.tileMeta, undefined as unknown as NonNullable<TilesetDef["tileMeta"]>[number]);
      }
    }
    merged.tilesets[id] = next;
  }
  return remaps;
}

/**
 * 시작 위치는 프로젝트 최상위 키지만, 묶음 안 맵을 가리키게 옮긴 것은 그 맵의 저작이다
 * (set_start_position — 2026-09-23 실측: 마을을 지은 에이전트의 시작 위치가 spill 로 버려졌다).
 * 묶음 밖 맵을 가리키면 여전히 범위 밖이라 버린다.
 */
function carryStartPosition(merged: Project, started: Project, result: Project, bundle: ReadonlySet<string>): void {
  const moved = result.startMapId !== started.startMapId || !same(result.startPos, started.startPos);
  if (!moved || !bundle.has(result.startMapId)) return;
  merged.startMapId = result.startMapId;
  merged.startPos = clone(result.startPos);
}

/**
 * 묶음 저작이 기대는 system 기능. 키가 없으면 꺼진 것이라 «없던 키를 켠 것» 이 곧 만든 것이다.
 * `timeSystem` — 마을 룩 게이트가 시간표 주민을 요구해 author_village 로 마을을 짓는 에이전트는
 * configure_time_system 을 켠다. 병합이 그걸 버리면 맵 NPC 의 시간표가 죽은 데이터가 되는데 에이전트는
 * 켰다고 믿는다(2026-09-23 추리 도그푸딩 `--maps town` 실측). 이미 켜진 설정을 바꾸거나 끈 것은 기존
 * 설정의 수정·삭제라 옮기지 않는다. 제목·장르·해상도처럼 맵이 기대지 않는 게임 전체 설정은 여기에 넣지 않는다.
 */
// peopleChipLock: 처음 놓은 NPC 가 정하는 사람 칩 계열 잠금 — 영역 턴이 상점 주인을 놓으면 생긴다(regionPlaceTools).
// actionCombat · fieldCommand: 맵 워커가 해당 맵을 실시간 액션·현장 커맨드 전투로 켤 때 전역 엔진 스위치가 함께 켜져야 죽은 데이터가 되지 않는다.
const CARRIED_SYSTEM_FEATURES = ["timeSystem", "peopleChipLock", "actionCombat", "fieldCommand"] as const;

function carryEnabledSystemFeatures(merged: Project, started: Project, result: Project, conflicts: Set<string>): void {
  for (const key of CARRIED_SYSTEM_FEATURES) {
    const enabled = result.system[key];
    if (enabled === undefined) continue;
    const prev = started.system[key];
    if (key === "actionCombat" || key === "fieldCommand") {
      const wasOn = prev !== undefined && (prev as { readonly enabled?: boolean }).enabled === true;
      const nowOn = (enabled as { readonly enabled?: boolean }).enabled === true;
      if (wasOn || !nowOn) continue;
    } else if (prev !== undefined) {
      continue;
    }
    const current = merged.system[key];
    if (current !== undefined && same(current, enabled)) continue;
    // 앞선 결과가 다르게 켰다 — 같은 맵을 두 결과가 주장할 때처럼 뒤의 것이 이기고 알린다.
    if (current !== undefined && (key !== "actionCombat" && key !== "fieldCommand" || (current as { readonly enabled?: boolean }).enabled === true)) {
      conflicts.add(`system.${key}`);
    }
    merged.system = { ...merged.system, [key]: clone(enabled) };
  }
}

/** 맵 워커가 set_factions 로 새로 등록한 진영 정의·태도 관계를 함께 옮긴다(기존 진영·관계 수정은 범위 밖). */
function carryCreatedFactions(merged: Project, started: Project, result: Project): void {
  if (!result.factions) return;
  const relKey = (rel: { readonly a: string; readonly b: string }): string => `${rel.a}\u0000${rel.b}`;
  const target = merged.factions ?? { defs: [], relations: [] };
  const defs = createdById(started.factions?.defs ?? [], result.factions.defs ?? [], target.defs ?? []);
  const knownRel = new Set([...(started.factions?.relations ?? []), ...(target.relations ?? [])].map(relKey));
  const addedRel = (result.factions.relations ?? []).filter((rel) => !knownRel.has(relKey(rel)));
  if (defs === (target.defs ?? []) && addedRel.length === 0) return;
  merged.factions = {
    ...target,
    defs: [...defs],
    relations: [...(target.relations ?? []), ...clone(addedRel)],
  };
}

/** 묶음 맵의 fieldSpawns · actionEnemy 가 참조하는 기존 적 레코드에 새로 입힌 전투 프로필(actionProfile·fieldBoss·factionId)을 보존한다. */
function carryBundleEnemyProfiles(merged: Project, started: Project, result: Project, bundle: ReadonlySet<string>): void {
  const referencedEnemies = new Set<string>();
  const troopMap = new Map(result.database.troops.map((t) => [t.id, t]));
  for (const mapId of bundle) {
    const map = result.maps?.[mapId];
    if (!map) continue;
    for (const sp of map.fieldSpawns ?? []) {
      const troop = troopMap.get(sp.troopId);
      for (const m of troop?.members ?? []) referencedEnemies.add(m.enemyId);
      for (const eid of troop?.enemyIds ?? []) referencedEnemies.add(eid);
    }
    for (const ev of map.events ?? []) {
      for (const p of ev.pages ?? []) {
        if (p.actionEnemy?.enemyId) referencedEnemies.add(p.actionEnemy.enemyId);
      }
    }
  }
  if (referencedEnemies.size === 0) return;
  const startedById = new Map(started.database.enemies.map((e) => [e.id, e]));
  const resultById = new Map(result.database.enemies.map((e) => [e.id, e]));
  let updated = false;
  const nextEnemies = merged.database.enemies.map((cur) => {
    if (!referencedEnemies.has(cur.id)) return cur;
    const startItem = startedById.get(cur.id);
    const resItem = resultById.get(cur.id);
    if (!startItem || !resItem || same(resItem, startItem) || !same(cur, startItem)) return cur;
    updated = true;
    return clone(resItem);
  });
  if (updated) {
    merged.database = { ...merged.database, enemies: nextEnemies };
  }
}

/**
 * 세계관(world) 에 새로 등록한 개체·관계. author_npc_cast 가 맵 NPC 를 character 개체(refs 로 그 맵
 * 이벤트를 가리킨다)와 locatedIn 관계로 등록한다 — 병합이 world 를 버리면 캐스트가 반만 남는다
 * (2026-09-23 같은 실행 실측). 관계는 id 가 없어 (a, b, kind) 를 키로 쓴다.
 */
/** 이 결과가 새로 단 세계 그래프 노드·간선(던전 입구 잇기)을 옮긴다 — 맵은 묶음으로 넘어오는데 간선만 버려지지 않게. */
function carryCreatedWorldGraph(merged: Project, started: Project, result: Project): void {
  if (!result.worldGraph) return;
  const target = merged.worldGraph ?? { nodes: [], edges: [] };
  const nodeKey = (node: { readonly mapId: string }): string => node.mapId;
  const edgeKey = (edge: { readonly from: { readonly mapId: string }; readonly to: { readonly mapId: string }; readonly kind: string }): string =>
    JSON.stringify([edge.from, edge.to, edge.kind]);
  const knownNodes = new Set([...(started.worldGraph?.nodes ?? []), ...target.nodes].map(nodeKey));
  const knownEdges = new Set([...(started.worldGraph?.edges ?? []), ...target.edges].map(edgeKey));
  const nodes = result.worldGraph.nodes.filter((node) => !knownNodes.has(nodeKey(node)));
  const edges = result.worldGraph.edges.filter((edge) => !knownEdges.has(edgeKey(edge)));
  if (nodes.length === 0 && edges.length === 0) return;
  merged.worldGraph = { nodes: [...target.nodes, ...clone(nodes)], edges: [...target.edges, ...clone(edges)] };
}
function carryCreatedWorld(merged: Project, started: Project, result: Project): void {
  if (!result.world) return;
  const relationKey = (relation: WorldRelation): string => `${relation.a}\u0000${relation.b}\u0000${relation.kind}`;
  const target = merged.world ?? { entities: [], relations: [] };
  const entities = createdById(started.world?.entities ?? [], result.world.entities, target.entities);
  const known = new Set([...(started.world?.relations ?? []), ...target.relations].map(relationKey));
  const relations = result.world.relations.filter((relation) => !known.has(relationKey(relation)));
  if (entities === target.entities && relations.length === 0) return;
  merged.world = { ...target, entities, relations: [...target.relations, ...clone(relations)] };
}

/** database 의 컬렉션은 전부 id 가진 레코드 배열이다 — 종류를 나열하지 않고 그대로 훑는다. */
function createdDatabaseEntries(
  started: Project["database"],
  result: Project["database"],
  target: Project["database"],
  allowUpdates = false,
): Project["database"] {
  const merged = { ...target } as Record<string, unknown>;
  const startedRows = started as unknown as Record<string, unknown>;
  const resultRows = result as unknown as Record<string, unknown>;
  for (const [key, rows] of Object.entries(resultRows)) {
    const current = merged[key];
    if (!Array.isArray(rows) || !Array.isArray(current)) continue;
    const previous = startedRows[key];
    merged[key] = mergeArrayByKey(
      Array.isArray(previous) ? (previous as IdRecord[]) : [],
      rows as IdRecord[],
      current as IdRecord[],
      allowUpdates,
    );
  }
  return merged as unknown as Project["database"];
}

/**
 * 묶음이 **만든** 정의를 병합본에 얹는다. 맵이 가리키는 정의가 묶음과 함께 오게 하려는 것이고,
 * allowRegionGlobals 가 켜진 사용자 드래그 영역 턴에서는 충돌 없는 기존 DB·세션·시스템·퀘스트·엔딩 갱신도 3방향 병합한다.
 */
function carryCreatedEntries(
  merged: Project,
  started: Project,
  result: Project,
  conflicts: Set<string>,
  allowRegionGlobals = false,
): Map<string, Map<number, number>> {
  merged.switches = mergeArrayByKey(started.switches, result.switches, merged.switches, allowRegionGlobals) as Project["switches"];
  merged.variables = mergeArrayByKey(started.variables, result.variables, merged.variables, allowRegionGlobals) as Project["variables"];
  merged.commonEvents = mergeArrayByKey(started.commonEvents, result.commonEvents, merged.commonEvents, allowRegionGlobals) as Project["commonEvents"];
  // endings · quests 는 optional 이다 — 없는 프로젝트에 빈 배열을 심으면 저작하지 않은 키가 diff 에 생긴다.
  if (merged.endings !== undefined || result.endings !== undefined) {
    merged.endings = mergeArrayByKey(started.endings ?? [], result.endings ?? [], merged.endings ?? [], allowRegionGlobals) as Project["endings"];
  }
  if (merged.quests !== undefined || result.quests !== undefined) {
    merged.quests = mergeArrayByKey(started.quests ?? [], result.quests ?? [], merged.quests ?? [], allowRegionGlobals) as Project["quests"];
  }
  if (merged.storyFlags !== undefined || result.storyFlags !== undefined) {
    merged.storyFlags = mergeArrayByKey(started.storyFlags ?? [], result.storyFlags ?? [], merged.storyFlags ?? [], allowRegionGlobals) as Project["storyFlags"];
  }
  merged.tilesets = createdByKey(started.tilesets, result.tilesets, merged.tilesets);
  const graftRemaps = carryCreatedGrafts(merged, started, result);
  merged.assets = {
    sprites: createdByKey(started.assets.sprites, result.assets.sprites, merged.assets.sprites),
    uploaded: createdByKey(started.assets.uploaded, result.assets.uploaded, merged.assets.uploaded),
  };
  // 새 스위치/변수의 시작값. 없으면 로드 정규화가 채우지만, 그 전까지 spill 로 잡혀
  // 「범위 밖 N건 버림」 경고가 성공 캡션에 붙는다.
  merged.session = {
    ...merged.session,
    switches: allowRegionGlobals && !same(result.session.switches, started.session.switches) && same(merged.session.switches, started.session.switches)
      ? clone(result.session.switches)
      : createdByKey(started.session.switches, result.session.switches, merged.session.switches),
    variables: allowRegionGlobals && !same(result.session.variables, started.session.variables) && same(merged.session.variables, started.session.variables)
      ? clone(result.session.variables)
      : createdByKey(started.session.variables, result.session.variables, merged.session.variables),
  };
  if (allowRegionGlobals) {
    for (const sKey of ["gold", "inventory", "partyActorIds", "followers"] as const) {
      const sv = (started.session as unknown as Record<string, unknown>)[sKey];
      const rv = (result.session as unknown as Record<string, unknown>)[sKey];
      const tv = (merged.session as unknown as Record<string, unknown>)[sKey];
      if (!same(rv, sv) && same(tv, sv)) {
        (merged.session as unknown as Record<string, unknown>)[sKey] = clone(rv);
      }
    }
    for (const sysKey of [
      "titleScreen", "startActorIds", "startingGold", "currency", "bgm", "companions", "timeSystem", "peopleChipLock",
      "opening", "gameOver", "fieldHud", "fieldMenu", "seCues", "dialogue", "battle", "actionCombat", "fieldCommand",
    ] as const) {
      const sv = (started.system as unknown as Record<string, unknown>)[sysKey];
      const rv = (result.system as unknown as Record<string, unknown>)[sysKey];
      const tv = (merged.system as unknown as Record<string, unknown>)[sysKey];
      if (!same(rv, sv) && same(tv, sv)) {
        merged.system = { ...merged.system, [sysKey]: clone(rv) };
      }
    }
    for (const topKey of ["meta", "worldCanon", "characters", "dialogueDesk", "factions"] as const) {
      const sv = (started as unknown as Record<string, unknown>)[topKey];
      const rv = (result as unknown as Record<string, unknown>)[topKey];
      const tv = (merged as unknown as Record<string, unknown>)[topKey];
      if (!same(rv, sv) && same(tv, sv)) {
        (merged as unknown as Record<string, unknown>)[topKey] = clone(rv);
      }
    }
  }
  merged.database = createdDatabaseEntries(started.database, result.database, merged.database, allowRegionGlobals);
  carryEnabledSystemFeatures(merged, started, result, conflicts);
  carryCreatedFactions(merged, started, result);
  carryCreatedWorld(merged, started, result);
  carryCreatedWorldGraph(merged, started, result);
  return graftRemaps;
}

/**
 * 이 키가 병합본에 반영되지 **않았는가** — 「버렸다」고 말해도 되는 유일한 조건.
 *
 * 감사(`mapBundleSpill`)는 병합 **전** 에 «묶음 밖에서 달라진 키» 를 센다. 그 목록을 그대로
 * 보고하면 «달라졌지만 결국 잘 옮겨진» 변경까지 버렸다고 말하게 된다 — 실측(2026-09-17 조수
 * 로그 [33][37][59][61]): 시작 맵에 실내 맵을 새로 단 턴이 「범위 밖 변경 버림 (시공): mapTree」
 * 를 띄웠지만 실내 맵도 트리 노드도 병합본에 멀쩡히 들어 있었다.
 */
function droppedFromMerge(merged: Project, result: Project, key: string): boolean {
  if (key.startsWith("maps.")) {
    const id = key.slice("maps.".length);
    return !same(merged.maps?.[id], result.maps?.[id]);
  }
  const read = (project: Project): unknown => (project as unknown as Record<string, unknown>)[key];
  return !same(read(merged), read(result));
}

/** 묶음 안 맵에 선 탈것(system.vehicles)을 옮긴다 — 영역 턴의 「여기 배 하나」가 버려지지 않게. 다른 맵의 탈것은 건드리지 않는다. */
function carryBundleVehicles(merged: Project, started: Project, result: Project, bundle: ReadonlySet<string>): void {
  const after = result.system.vehicles ?? [];
  const before = new Map((started.system.vehicles ?? []).map((entry) => [entry.id, entry]));
  const moved = after.filter((entry) => entry.mapId !== undefined && bundle.has(entry.mapId) && !same(before.get(entry.id), entry));
  if (moved.length === 0) return;
  const ids = new Set(moved.map((entry) => entry.id));
  merged.system = { ...merged.system, vehicles: [...(merged.system.vehicles ?? []).filter((entry) => !ids.has(entry.id)), ...clone(moved)] };
}

/**
 * 묶음 밖 맵에 새로 생긴 「돌아오는 문」 이벤트를 옮긴다 — 영역에서 「옆 마을로 가는 문」을 만들면 그 맵에도 돌아오는
 * 문이 생긴다(create_transfer_pair·link_maps·create_time_gate). 예전엔 그 맵 행이 통째로 「범위 밖」이라 버려져 가는 문만 남았다.
 * 타일은 옮기지 않는다 — 그 맵에서 타일이 바뀐 결과는 이전처럼 버린다. 새 이벤트 가운데 묶음 맵으로 이동하는 것만 옮긴다.
 */
function carryReturnDoors(merged: Project, started: Project, result: Project, bundle: ReadonlySet<string>): void {
  const leadsIntoBundle = (value: unknown): boolean => {
    if (Array.isArray(value)) return value.some(leadsIntoBundle);
    if (!value || typeof value !== "object") return false;
    const record = value as Record<string, unknown>;
    if (typeof record.mapId === "string" && bundle.has(record.mapId) && (record.kind === "transfer" || record.kind === "timeGate" || "toX" in record || "x" in record)) return true;
    return Object.values(record).some(leadsIntoBundle);
  };
  for (const [id, row] of Object.entries(result.maps ?? {})) {
    if (bundle.has(id)) continue;
    const startedRow = started.maps?.[id];
    const target = merged.maps?.[id];
    if (!startedRow || !target || same(row, startedRow)) continue;
    if (!same(row.lowerTiles, startedRow.lowerTiles) || !same(row.upperTiles, startedRow.upperTiles)) continue;
    const known = new Set(startedRow.events.map((event) => event.id));
    const doors = row.events.filter((event) => !known.has(event.id) && leadsIntoBundle(event.pages ?? event.commands));
    const present = new Set(target.events.map((event) => event.id));
    const add = doors.filter((event) => !present.has(event.id));
    if (add.length > 0) merged.maps[id] = { ...target, events: [...target.events, ...clone(add)] };
  }
}

/**
 * base 에 각 결과의 맵 묶음만 얹는다. 같은 맵을 두 결과가 주장하면 뒤의 것이 이기고 conflicts 로 알린다.
 *
 * 묶음 안에서도 **이 결과가 출발 사본에서 바꾼 맵만** 옮긴다(3방향). 묶음은 부분 트리 전체라서
 * 뿌리가 트리 루트면(빈 프로젝트의 시작 맵) 묶음이 곧 모든 맵이다. 예전처럼 묶음의 모든 행을 옮기면
 * 시작 맵 담당이 끝날 때 그 사이 다른 담당이 병합한 맵을 출발 사본의 옛 행으로 덮었고 충돌 보고도 없었다
 * (2026-09-28 재현: 팀 모드에서 들판 담당의 결과가 시작 맵 담당 병합 뒤 사라짐). 바꾼 맵이 그 사이
 * 남에게도 바뀌었으면 뒤의 것이 이기고 conflicts 로 알린다.
 */
export function mergeMapBundles(
  base: Project,
  results: readonly MapBundleResult[],
  options?: MergeMapBundlesOptions,
): MergeMapBundlesResult {
  const merged = cloneBase(base);
  const spills: MapBundleSpill[] = [];
  const claimed = new Set<string>();
  const conflicts = new Set<string>();
  const allowRegionGlobals = options?.allowRegionGlobals === true;
  for (const result of results) {
    const started = result.base ?? base;
    const independent = result.independentMapIds ?? [];
    const rawKeys = mapBundleSpill(started, result.project, result.mapIds, independent);
    const graftRemaps = carryCreatedEntries(merged, started, result.project, conflicts, allowRegionGlobals);
    const bundle = new Set<string>();
    for (const id of result.mapIds) {
      for (const bid of mapBundleIds(result.project, id, independent)) bundle.add(bid);
      for (const bid of mapBundleIds(base, id, independent)) bundle.add(bid);
    }
    for (const id of bundle) {
      const row = result.project.maps?.[id];
      const startedRow = started.maps?.[id];
      // 이 결과가 손대지 않은 맵 — 출발 사본의 옛 행으로 병합본을 덮지 않는다.
      if (same(row, startedRow)) continue;
      if (claimed.has(id) || !same(merged.maps?.[id], startedRow)) conflicts.add(id);
      claimed.add(id);
      if (row) {
        const cloned = clone(row);
        const remap = graftRemaps.get(cloned.tilesetId);
        if (remap) remapMapTileIds(cloned, remap);
        merged.maps[id] = cloned;
      } else delete merged.maps[id];
    }
    carryStartPosition(merged, started, result.project, bundle);
    carryBundleVehicles(merged, started, result.project, bundle);
    carryBundleEnemyProfiles(merged, started, result.project, bundle);
    carryReturnDoors(merged, started, result.project, bundle);
    if (merged.mapTree) {
      for (const id of result.mapIds) replaceOrAttachSubtree(merged.mapTree, started.mapTree, result.project.mapTree, id);
    }
    // 보고는 병합이 끝난 **뒤** 에 한다. 이 결과까지 얹은 병합본과 대조해, 끝내 반영되지 않은
    // 키만 남긴다 — 그래야 「버렸다」가 사실이 된다. 앞으로 `carryCreatedEntries` 가 무엇을 더
    // 옮기더라도 보고가 저절로 따라온다(예외 목록을 손볼 필요가 없다).
    const keys = rawKeys.filter((key) => droppedFromMerge(merged, result.project, key));
    if (keys.length > 0) spills.push({ mapIds: result.mapIds, keys });
  }
  return { project: merged, spills, conflicts: [...conflicts].sort() };
}
