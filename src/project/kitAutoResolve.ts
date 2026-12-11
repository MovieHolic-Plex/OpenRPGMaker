// 신규 에셋 자동 반영 계층 — 칩셋에 새로 구워진 structureKits / RoomSpec 기물을
// (1) 대체(ogv2/supersededBy) 자동 승격, (2) 태그·역할 기반 동적 발견(야외/실내 구성기),
// (3) LLM 실내 추천(suggestedPieces) 노출로 연결해 하드코딩 배선 없이 바로 반영한다.
import type { StructureKitDef } from "./types";

type KitsLike = { readonly id?: string; readonly structureKits?: readonly StructureKitDef[] };

interface UpgradeIndex {
  readonly byId: ReadonlyMap<string, StructureKitDef>;
  /** oldId -> 최신 활성 대체 킷(크기·입구 호환 검증 완료, 체인 끝까지 추적). */
  readonly upgrades: ReadonlyMap<string, StructureKitDef>;
  /** RoomSpec 등 structureKits 밖의 구 id -> 최신 활성 대체 킷(크기 검증은 호출 측이 수행). */
  readonly rawReplaces: ReadonlyMap<string, StructureKitDef>;
  /** 대체되어 구형이 된 킷 id 집합. */
  readonly replacedIds: ReadonlySet<string>;
}

const REPLACE_DESC_RE = /대체\s*:\s*([a-z0-9_-]+)/giu;
const cache = new WeakMap<readonly StructureKitDef[], UpgradeIndex>();

function entrancesMatch(a: StructureKitDef, b: StructureKitDef): boolean {
  const ea = (a.parts ?? []).filter((p) => p.kind === "entrance");
  const eb = (b.parts ?? []).filter((p) => p.kind === "entrance");
  if (ea.length !== eb.length) return false;
  for (let i = 0; i < ea.length; i++) {
    const pa = ea[i]!;
    const pb = eb[i]!;
    if (pa.dx !== pb.dx || pa.dy !== pb.dy || (pa.w ?? 1) !== (pb.w ?? 1) || (pa.h ?? 1) !== (pb.h ?? 1)) {
      return false;
    }
  }
  return true;
}

function isCompatibleUpgrade(oldKit: StructureKitDef, newKit: StructureKitDef): boolean {
  if (oldKit.id === newKit.id) return false;
  if (oldKit.width !== newKit.width || oldKit.height !== newKit.height) return false;
  return entrancesMatch(oldKit, newKit);
}

function buildIndex(kits: readonly StructureKitDef[]): UpgradeIndex {
  const cached = cache.get(kits);
  if (cached) return cached;

  const byId = new Map<string, StructureKitDef>();
  for (const k of kits) byId.set(k.id, k);

  // 1) 직접 대체 간선 수집: (a) old.ai.supersededBy, (b) new.ai.description 의 "대체: <oldId>"
  const direct = new Map<string, string>();
  for (const k of kits) {
    const sup = k.ai?.supersededBy;
    if (typeof sup === "string" && sup && sup !== k.id && byId.has(sup)) {
      direct.set(k.id, sup);
    }
  }
  for (const k of kits) {
    if (k.ai?.supersededBy) continue;
    const desc = k.ai?.description;
    if (!desc) continue;
    REPLACE_DESC_RE.lastIndex = 0;
    let m: RegExpExecArray | null;
    while ((m = REPLACE_DESC_RE.exec(desc)) !== null) {
      const oldId = m[1]!;
      if (oldId && oldId !== k.id) {
        // 목록 뒤쪽(최신 굽기)이 이긴다.
        direct.set(oldId, k.id);
      }
    }
  }

  const follow = (startId: string): StructureKitDef | undefined => {
    let cur = startId;
    const seen = new Set<string>([cur]);
    for (let hop = 0; hop < 8; hop++) {
      const nxt = direct.get(cur);
      if (!nxt || seen.has(nxt)) break;
      seen.add(nxt);
      cur = nxt;
    }
    if (cur === startId) return undefined;
    const target = byId.get(cur);
    return target && !target.ai?.supersededBy ? target : undefined;
  };

  const upgrades = new Map<string, StructureKitDef>();
  const rawReplaces = new Map<string, StructureKitDef>();
  const replacedIds = new Set<string>();

  for (const oldId of direct.keys()) {
    const target = follow(oldId);
    if (!target) continue;
    rawReplaces.set(oldId, target);
    const oldKit = byId.get(oldId);
    if (oldKit) {
      if (isCompatibleUpgrade(oldKit, target)) {
        upgrades.set(oldId, target);
        replacedIds.add(oldId);
      }
    } else {
      replacedIds.add(oldId);
    }
  }

  const index: UpgradeIndex = { byId, upgrades, rawReplaces, replacedIds };
  cache.set(kits, index);
  return index;
}

/** 칩셋에서 kitId 의 최신 활성 킷을 돌려준다 — 크기·입구가 호환되는 ogv2 / supersededBy 대체가 있으면 자동 승격한다. */
export function resolveLatestKit(tileset: KitsLike | undefined, kitId: string): StructureKitDef | undefined {
  const kits = tileset?.structureKits;
  if (!kits?.length) return undefined;
  const idx = buildIndex(kits);
  return idx.upgrades.get(kitId) ?? idx.byId.get(kitId);
}

/** 칩셋에서 kitId 의 최신 활성 킷 id 를 돌려준다(승격 대상이 없으면 원래 id). */
export function resolveLatestKitId(tileset: KitsLike | undefined, kitId: string): string {
  return resolveLatestKit(tileset, kitId)?.id ?? kitId;
}

/** RoomSpec 등 structureKits 밖의 구 id 에 대해 대체 킷이 구워져 있으면 돌려준다(호출 측에서 w×h 호환 확인). */
export function resolveKitUpgradeTarget(tileset: KitsLike | undefined, oldId: string): StructureKitDef | undefined {
  const kits = tileset?.structureKits;
  if (!kits?.length) return undefined;
  return buildIndex(kits).rawReplaces.get(oldId);
}

/** 이 킷이 더 최신 대체 킷으로 교체되어 구형이 되었는가. */
export function isReplacedKit(tileset: KitsLike | undefined, kitId: string): boolean {
  const kits = tileset?.structureKits;
  if (!kits?.length) return false;
  const idx = buildIndex(kits);
  const k = idx.byId.get(kitId);
  return Boolean(k?.ai?.supersededBy || idx.replacedIds.has(kitId));
}

export interface DiscoverKitsFilter {
  readonly role?: "building" | "prop";
  readonly requireEntrance?: boolean;
  readonly forbidEntrance?: boolean;
  readonly include?: RegExp;
  readonly exclude?: RegExp;
  readonly minWidth?: number;
  readonly maxWidth?: number;
  readonly minHeight?: number;
  readonly maxHeight?: number;
  readonly excludeIds?: ReadonlySet<string>;
}

const DEFAULT_STRUCTURAL_SKIP_RE = /-(?:iwall|flr|win|door|sidedoor|bay|roof|wall|decal|ter|at)-/iu;

/**
 * 칩셋에 새로 구워진 활성 킷을 역할·크기·태그로 동적 발견한다.
 * 구형(supersededBy / 대체됨) 킷과 이미 목록에 포함된 excludeIds 는 자동으로 건너뛴다.
 */
export function discoverComposerKits(
  tileset: KitsLike | undefined,
  filter: DiscoverKitsFilter,
): StructureKitDef[] {
  const kits = tileset?.structureKits;
  if (!kits?.length) return [];
  const idx = buildIndex(kits);
  const out: StructureKitDef[] = [];
  for (const k of kits) {
    if (k.ai?.supersededBy || idx.replacedIds.has(k.id)) continue;
    if (filter.excludeIds?.has(k.id)) continue;
    if (DEFAULT_STRUCTURAL_SKIP_RE.test(k.id)) continue;
    if (filter.role && k.ai?.role && k.ai.role !== filter.role) continue;
    const hasEnt = (k.parts ?? []).some((p) => p.kind === "entrance");
    if (filter.requireEntrance && !hasEnt) continue;
    if (filter.forbidEntrance && hasEnt) continue;
    if (filter.minWidth !== undefined && k.width < filter.minWidth) continue;
    if (filter.maxWidth !== undefined && k.width > filter.maxWidth) continue;
    if (filter.minHeight !== undefined && k.height < filter.minHeight) continue;
    if (filter.maxHeight !== undefined && k.height > filter.maxHeight) continue;
    const hay = `${k.id} ${k.name ?? ""} ${(k.ai?.tags ?? []).join(" ")} ${k.ai?.description ?? ""}`;
    if (filter.exclude && filter.exclude.test(hay)) continue;
    if (filter.include && !filter.include.test(hay)) continue;
    out.push(k);
  }
  return out;
}

function cellSpanY(cells: readonly (readonly [number, number, number, number])[], fallbackH: number): number {
  if (!cells.length) return Math.max(1, fallbackH);
  let minY = Infinity, maxY = -Infinity;
  for (const c of cells) {
    if (c[1] < minY) minY = c[1];
    if (c[1] > maxY) maxY = c[1];
  }
  return maxY - minY + 1;
}

function cellsFromKit(kit: StructureKitDef, baseLayer = 3): (readonly [number, number, number, number])[] {
  const out: (readonly [number, number, number, number])[] = [];
  for (let dy = 0; dy < kit.height; dy++) {
    const row = kit.rows[dy];
    if (!row) continue;
    for (let dx = 0; dx < kit.width; dx++) {
      const up = row.upperTiles?.[dx] ?? -1;
      const lo = row.tiles?.[dx] ?? -1;
      if (lo >= 0) out.push([dx, dy, lo, 2] as const);
      if (up >= 0) out.push([dx, dy, up, baseLayer] as const);
    }
  }
  return out;
}

/**
 * 실내 SpecObject 의 타일 셀을 같은 크기의 최신 대체 킷(ogv2 등)으로 자동 승격한다.
 * 기존 템플릿·저장본이 구 id(예: cp-v1-in-dj-turntable-booth)를 참조해도 새 그림(cp-ogv2-in-dj-turntable-booth)이
 * 자동으로 그려지며, 새 id 역시 그대로 유효하다.
 */
export function upgradeIndoorSpecObjects<
  T extends {
    readonly ko?: string;
    readonly w: number;
    readonly h: number;
    readonly up?: number;
    readonly kind?: string;
    readonly cells: readonly (readonly [number, number, number, number])[];
    readonly desc?: string;
    readonly tags?: readonly string[];
  },
>(
  tileset: KitsLike | undefined,
  baseObjects: Readonly<Record<string, T>>,
  kitObjects: Readonly<Record<string, T>>,
): Record<string, T> {
  if (!tileset?.structureKits?.length) {
    return { ...kitObjects, ...baseObjects };
  }
  const idx = buildIndex(tileset.structureKits);
  const out: Record<string, T> = {};

  // 1) kitObjects 가운데 명시적 ai.supersededBy 로 퇴역한 킷만 숨긴다.
  //    (다른 킷의 description 에 "대체: <id>" 만 적힌 경우 기존 id 계약(예: mc-in-opus-dept-luxury-island)을 깨지 않게 보존한다.)
  for (const [id, obj] of Object.entries(kitObjects)) {
    const rawKit = idx.byId.get(id);
    if (rawKit?.ai?.supersededBy) continue;
    out[id] = obj;
  }

  // 2) baseObjects 를 싣되, 같은 시각 크기(w × spanY)의 최신 대체 킷이 있으면 그 셀로 자동 승격한다.
  for (const [oldId, baseObj] of Object.entries(baseObjects)) {
    const target = idx.rawReplaces.get(oldId);
    const upObj = target ? kitObjects[target.id] : undefined;
    const baseSpanY = cellSpanY(baseObj.cells, baseObj.h);
    const rawCells = upObj?.cells.length
      ? upObj.cells
      : target && target.width === baseObj.w && target.height === baseSpanY
        ? cellsFromKit(target)
        : undefined;
    const upSpanY = rawCells ? cellSpanY(rawCells, target?.height ?? baseSpanY) : 0;
    const upW = upObj?.w ?? target?.width ?? 0;

    if (target && rawCells?.length && upW === baseObj.w && upSpanY === baseSpanY) {
      // up(위로 솟는 칸) 차이를 보정해 기존 템플릿 발밑 기준(dy)을 100% 보존한다.
      const baseMinDy = baseObj.cells.reduce((m, c) => Math.min(m, c[1]), Infinity);
      const upMinDy = rawCells.reduce((m, c) => Math.min(m, c[1]), Infinity);
      const shiftDy = Number.isFinite(baseMinDy) && Number.isFinite(upMinDy) ? baseMinDy - upMinDy : 0;
      const upgradedCells = shiftDy === 0
        ? rawCells
        : rawCells.map(([dx, dy, tile, layer]) => [dx, dy + shiftDy, tile, layer] as const);
      const upTags = upObj?.tags ?? target.ai?.tags;
      out[oldId] = {
        ...baseObj,
        cells: upgradedCells,
        ...(upObj?.ko || target.name ? { ko: upObj?.ko ?? target.name } : {}),
        ...(upObj?.desc || target.ai?.description ? { desc: upObj?.desc ?? target.ai?.description } : {}),
        ...(upTags?.length ? { tags: [...new Set([...(baseObj.tags ?? []), ...upTags])] } : {}),
      };
    } else {
      out[oldId] = baseObj;
    }
  }

  // 3) roomKit 어간 중복 제거로 kitObjects 에서 빠진 구형 실내 킷 ID 도 같은 크기 대체 킷(ogv2 등)으로
  //    빌드 사양 별칭을 유지한다 — 기존 템플릿(예: mc_bank_hall 의 mc-in-r11-pub-atm)이 신형 그림으로
  //    그대로 지어지고, 탐색 카탈로그는 withoutRetiredInteriorObjects 가 구형 ID 를 걸러낸다.
  for (const [oldId, target] of idx.upgrades) {
    if (oldId in out) continue;
    const upObj = out[target.id];
    if (upObj) out[oldId] = upObj;
  }

  return out;
}
