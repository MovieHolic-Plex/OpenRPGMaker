// 저장본의 번들 타일셋을 «번들 정의 + 저자가 바꾼 것»으로 줄여 싣고, 읽을 때 번들 정의에 그 차이를 얹어 되돌린다.
//
// 왜(2026-10-27 실측): 빈 새 프로젝트의 serialize 가 6,420만 자(78MB)였고 그중 6,090만 자가 모든 프로젝트에 복사된 번들 타일셋 정의였다
// (beodeul_city 13.1M · jp_city 11.0M · modern_city 6.3M …, 필드로는 tileMeta 30.7M · referenceDocuments 11.3M · passability 8.1M).
// 같은 바이트를 저장·전송·해시·파싱마다 다시 만졌다. 앱은 같은 정의를 이미 들고 있다(src/assets/*Tileset.json).
//
// 계약(openwiki/runtime-project-schema.md 「번들 타일셋 차이 저장」):
//  - 저장 보기(projectWireView)에서 번들 id 이고 그림이 번들과 같은 타일셋은 머리(id·name·image·count …) + `bundledTilesetDiff` 로 싣는다.
//    차이는 필드 단위다: 번들에 없거나 다른 필드는 통째로(set), 배열은 칸 단위(at: [번호, 값] · tail: 번들 길이 뒤 칸), 없어진 필드는 del.
//  - 같은 앱(같은 번들)으로 되돌리면 저장 전 타일셋과 JSON 값이 같다(키 순서 포함). 저자 편집은 한 칸도 빠지지 않는다.
//  - 다른 판의 번들로 되돌리면(앱 갱신) 저자가 바꾸지 않은 칸은 지금 번들 값이 되고, 저자가 바꾼 칸·필드·덧붙인 칸은 그대로다.
//    칸 표 배열은 저장 때 길이(n)를 지킨다 — 옛 사본과 같은 모양이라 ensureBundledTilesets 의 「옛 사본 맞추기」가 예전처럼 돈다.
//    목록(킷·오토타일·참고문서)은 id 로 맞춘다. 번들에서 사라진 칸을 저자가 안 바꿨으면 채울 값이 없어 마지막 칸을 복제한다(드묾, 세어 보고).
//  - 번들 시트가 끝(번들 자신의 이식 칸 앞)에 칸을 끼워 자랐으면 그 칸을 뺀 «저장 때 번들»을 다시 만들어 얹는다(아래 「시트 끝에 칸을 끼운 번들」).
//    번들 칸을 굽는 변경은 scripts/content/check-bundle-save-compat.mts 로 실제 저장본 사본을 열어 본다.
//  - 이 앱에 그 번들 정의가 없으면 되돌릴 수 없다 — 조용히 빈 타일셋을 만들지 않고 ProjectFormatError 로 막는다.
//  - 편집기는 번들 정의 JSON 을 지연으로 읽는다(bundledJson.ts). 읽지 않은 정의로는 차이를 만들지 않고 예전처럼 통째로 싣는다 —
//    저장 보기가 동기 XHR 을 부르지 않는다. 로드는 되돌리기 전에 그 정의를 미리 읽는다(electronRepository).
//  - 내보내기(webExport·.oprn)는 자기완결이어야 하므로 통째로 싣는다(serialize 의 inlineBundledTilesets).
//  - 되돌리기(롤백): WRITE_BUNDLED_TILESET_DIFFS 를 끄면 다음 저장부터 통째로 싣는다. 읽기는 항상 켜 둔다.
import { bundledTilesetById, bundledTilesetDefinitionReady, preloadBundledTilesetDefinitions } from "./defaults/defaultAssets";
import { hasPendingDefaultTilesets, pendingDefaultTilesetBuilder } from "./defaults/lazyDefaultTilesets";
import { BEODEUL_CITY_ID, createBeodeulCityTileset } from "./defaults/beodeulCity";
import { BUNDLED_TILESET_REF } from "./bundledTilesetRefs";
import { jsonEqual } from "@/util/structuralJson";
import { isFreshBundledTileset, isPendingLazyTileset, markFreshBundledTileset, markLazyTilesetMaterialized, markPendingLazyTileset, unmarkFreshBundledTileset } from "./bundledTilesetLazy";
import type { TilesetDef } from "./types";

import { BUNDLED_TILESET_DIFF } from "./bundledTilesetDiffKey";

// 키 이름은 가벼운 모듈에 둔다(Electron 메인이 타일셋 정의 없이 쓰도록). 기존 import 는 여기서 그대로 받는다.
export { BUNDLED_TILESET_DIFF };
const FORMAT = 1;

/** 롤백 스위치. false 면 저장 보기가 차이를 만들지 않는다(읽기는 그대로). */
let writeDiffs = true;
export function setBundledTilesetDiffWriting(enabled: boolean): void {
  writeDiffs = enabled;
}

/**
 * 차이 보기에 그대로 싣는 가벼운 머리. 되돌릴 때 이 값이 정본이다(차이에는 다시 싣지 않는다).
 * 시작 화면 표지(electron/local-store/summary.ts → startCover.ts)는 문서를 되돌리지 않고 이 머리만으로 그린다.
 */
const HEADER_KEYS = ["id", "name", "image", "kind", "family", "tileSize", "tilesPerRow", "count", "transparentColor", "tileGrafts", "look"] as const;
const HEADER = new Set<string>(HEADER_KEYS);

type ArrayPatch = {
  /** 저장 때 번들 배열 길이. */
  readonly b: number;
  /** 저장 때 이 배열의 길이. */
  readonly n: number;
  /** 칸 표(번들 길이 == 번들 count). 다른 판에서도 번호로 맞춘다. 없으면 id 목록으로 본다. */
  readonly t?: 1;
  /** ID 목록의 저장 당시 순서. 같은 길이로 번들이 재배열된 경우도 구분한다. */
  readonly ids?: readonly string[];
  /** 번들 길이 안에서 다른 칸: [번호, 값]. */
  readonly at?: readonly (readonly [number, unknown])[];
  /** 번들 길이 뒤의 칸(공방 칸·덧붙인 킷 등). */
  readonly tail?: readonly unknown[];
};

type TilesetDiff = {
  readonly v: number;
  /** 저장 전 타일셋의 키 순서(값이 JSON 인 것만). */
  readonly keys: readonly string[];
  readonly set?: Readonly<Record<string, unknown>>;
  readonly arrays?: Readonly<Record<string, ArrayPatch>>;
  /** 번들에는 있는데 이 타일셋에는 없는 키. */
  readonly del?: readonly string[];
};

function present(value: unknown): boolean {
  return value !== undefined && typeof value !== "function" && typeof value !== "symbol";
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return value !== null && typeof value === "object" && !Array.isArray(value);
}

function jsonValue(value: unknown): unknown {
  return value === undefined ? null : value;
}

/** 배열 차이. 절반 넘게 다르면 null(통째로 싣는 편이 작다). */
function arrayPatch(value: readonly unknown[], base: readonly unknown[], baseCount: unknown): ArrayPatch | null {
  const n = value.length;
  const b = base.length;
  const limit = Math.min(n, b);
  const budget = Math.max(8, Math.floor(n / 2));
  const at: [number, unknown][] = [];
  for (let index = 0; index < limit; index += 1) {
    const item = jsonValue(value[index]);
    if (item === base[index] || jsonEqual(item, jsonValue(base[index]))) continue;
    at.push([index, item]);
    if (at.length > budget) return null;
  }
  const patch: { b: number; n: number; t?: 1; ids?: string[]; at?: [number, unknown][]; tail?: unknown[] } = { b, n };
  if (b === baseCount) patch.t = 1;
  else if (base.length && base.every(item => idOf(item) !== undefined)) patch.ids = base.map(item => idOf(item)!);
  if (at.length > 0) patch.at = at;
  if (n > b) patch.tail = value.slice(b).map(jsonValue);
  return patch;
}

/** 번들 판본 대비 차이. 번들과 같은 모양이 아니면(이미 참조·차이 보기) null. */
function diffAgainst(tileset: Record<string, unknown>, base: Record<string, unknown>): TilesetDiff | null {
  const keys: string[] = [];
  const set: Record<string, unknown> = {};
  const arrays: Record<string, ArrayPatch> = {};
  const del: string[] = [];
  for (const key of Object.keys(tileset)) {
    const value = tileset[key];
    if (!present(value)) continue;
    if (key === BUNDLED_TILESET_DIFF || key === BUNDLED_TILESET_REF) return null;
    keys.push(key);
    if (HEADER.has(key)) continue;
    const baseValue = base[key];
    if (!present(baseValue)) { set[key] = value; continue; }
    if (value === baseValue || jsonEqual(value, baseValue)) continue;
    if (Array.isArray(value) && Array.isArray(baseValue)) {
      const patch = arrayPatch(value, baseValue, base.count);
      if (patch) arrays[key] = patch;
      else set[key] = value;
      continue;
    }
    set[key] = value;
  }
  for (const key of Object.keys(base)) if (present(base[key]) && !present(tileset[key])) del.push(key);
  const diff: { v: number; keys: string[]; set?: Record<string, unknown>; arrays?: Record<string, ArrayPatch>; del?: string[] } = { v: FORMAT, keys };
  if (Object.keys(set).length > 0) diff.set = set;
  if (Object.keys(arrays).length > 0) diff.arrays = arrays;
  if (del.length > 0) diff.del = del;
  return diff;
}

function viewOf(tileset: Record<string, unknown>, diff: TilesetDiff): Record<string, unknown> {
  const view: Record<string, unknown> = {};
  for (const key of HEADER_KEYS) if (present(tileset[key])) view[key] = tileset[key];
  view[BUNDLED_TILESET_DIFF] = diff;
  return view;
}

// ── 보기 기억 ──────────────────────────────────────────────────────────────
// 스토어의 타일셋 항목은 제자리에서 고치지 않는다(projectClone 계약). 그래도 로드 정규화(ensure*)는 되돌린 객체를 제자리에서 고치므로,
// 기억한 보기는 필드 정체 + 배열 필드의 길이·원소 정체가 모두 같을 때만 쓴다(원소 정체 대조는 타일셋 전부 합쳐 수십만 번의 === 다).
// 같은 원소 객체 안의 속성을 제자리에서 바꾸는 것은 잡지 못한다 — 그 경우는 sharedDictionaryJson 의 글 기억도 똑같이 못 잡는다(같은 전제).
type Fingerprint = { readonly fields: readonly (readonly [string, unknown])[]; readonly elements: ReadonlyMap<string, readonly unknown[]> };
type ViewEntry = { readonly fingerprint: Fingerprint; readonly view: Record<string, unknown> | null };
const views = new WeakMap<object, ViewEntry>();

function fingerprintOf(record: Record<string, unknown>): Fingerprint {
  const fields: [string, unknown][] = [];
  const elements = new Map<string, readonly unknown[]>();
  for (const key of Object.keys(record)) {
    const value = record[key];
    fields.push([key, value]);
    if (Array.isArray(value)) elements.set(key, value.slice());
  }
  return { fields, elements };
}

function sameFingerprint(record: Record<string, unknown>, fingerprint: Fingerprint): boolean {
  let count = 0;
  for (const key of Object.keys(record)) {
    const entry = fingerprint.fields[count];
    if (!entry || entry[0] !== key || entry[1] !== record[key]) return false;
    count += 1;
  }
  if (count !== fingerprint.fields.length) return false;
  for (const [key, snapshot] of fingerprint.elements) {
    const value = record[key] as unknown[];
    if (value.length !== snapshot.length) return false;
    for (let index = 0; index < snapshot.length; index += 1) if (value[index] !== snapshot[index]) return false;
  }
  return true;
}

// 비교용 번들 판본. 읽기만 하므로(되돌리기는 새로 만든다) 잠깐 기억해 기준본·현재본 두 벌의 비교가 정의를 두 번 만들지 않게 한다.
// 정의 전부는 수십 MB 객체라 오래 쥐지 않는다 — 마지막 사용 뒤 15초에 놓는다.
const comparisonBases = new Map<string, Record<string, unknown> | undefined>();
let releaseTimer: ReturnType<typeof setTimeout> | null = null;
function comparisonBase(id: string): Record<string, unknown> | undefined {
  if (!comparisonBases.has(id)) comparisonBases.set(id, bundledTilesetById(id) as unknown as Record<string, unknown> | undefined);
  if (releaseTimer) clearTimeout(releaseTimer);
  releaseTimer = setTimeout(() => { comparisonBases.clear(); releaseTimer = null; }, 15_000);
  (releaseTimer as { unref?: () => void }).unref?.();
  return comparisonBases.get(id);
}

/** 읽기 전용 비교용 번들 타일셋 정의(15초 동안 기억). `bundledTilesetDigests` 등 비교 전용 경로가 정의를 중복 생성하지 않게 공유한다. */
export function cachedBundledTilesetComparisonBase(id: string): Record<string, unknown> | undefined {
  return comparisonBase(id);
}

/**
 * 저장 보기의 타일셋 한 칸. 번들 차이로 줄일 수 있으면 차이 보기, 아니면 undefined(호출자가 예전 보기를 쓴다).
 * `tileset` 은 스토어 항목, `wire` 는 버려진 필드를 뺀 같은 항목(omitRetiredTerrainTemplates 결과)이다.
 */
export function bundledTilesetDiffView(id: string, tileset: TilesetDef, wire: object): Record<string, unknown> | undefined {
  const lazy = lazyStates.get(tileset);
  if (lazy && isPendingLazyTileset(tileset)) {
    // 아직 되돌리지 않은 지연 타일셋은 받은 차이 그대로가 저장 모양이다(되돌려도 같은 값). 키가 지워지는 등 손을 탔으면 되돌린 뒤 다시 비교한다.
    if (writeDiffs && lazyUntouched(tileset, lazy)) return lazy.view;
    lazy.materialize();
  }
  if (!writeDiffs) return undefined;
  const record = tileset as unknown as Record<string, unknown>;
  const cached = views.get(tileset);
  if (cached && sameFingerprint(record, cached.fingerprint)) return cached.view ?? undefined;
  const ready = bundledTilesetDefinitionReady(id);
  if (ready === undefined) return undefined; // 번들 id 가 아니다.
  if (!ready) {
    // 정의를 아직 읽지 않았다(편집기의 지연 정의). 이 객체는 이번 세션 동안 통째로 싣는다 — 정의가 중간에 읽혀도 같은 객체의
    // 저장 모양이 바뀌지 않게 기억한다. 바뀐 항목(새 객체)은 그때 다시 판단한다.
    views.set(tileset, { fingerprint: fingerprintOf(record), view: null });
    return undefined;
  }
  const base = comparisonBase(id);
  let view: Record<string, unknown> | null = null;
  if (base && jsonEqual(record.image, base.image)) {
    const source = wire as Record<string, unknown>;
    const diff = diffAgainst(source, base);
    if (diff) view = viewOf(source, diff);
  }
  views.set(tileset, { fingerprint: fingerprintOf(record), view });
  return view ?? undefined;
}

/**
 * 아직 깨어나지 않은 순정 번들 기본 타일셋(lazyDefaultTilesets.ts)의 저장 차이 보기.
 * 한 프로세스에서 id 당 한 번만 번들 기본값을 만들어 작은 머리+키 목록(수백 바이트)만 기억하고
 * 본체(수 MB)는 곧바로 버린다 — 이후 serialize() 는 49개 타일셋을 깨우지 않고 O(1) 로 통과한다.
 */
const pendingDefaultDiffViews = new Map<string, Record<string, unknown> | null>();
export function bundledTilesetDiffViewForPendingDefault(id: string): Record<string, unknown> | undefined {
  if (!writeDiffs) return undefined;
  const cached = pendingDefaultDiffViews.get(id);
  if (cached !== undefined) return cached ?? undefined;
  const ready = bundledTilesetDefinitionReady(id);
  if (ready !== true) return undefined;
  const base = bundledTilesetById(id) as unknown as Record<string, unknown> | undefined;
  let view: Record<string, unknown> | null = null;
  if (base) {
    const wire = Object.prototype.hasOwnProperty.call(base, "terrainTemplates")
      ? Object.fromEntries(Object.entries(base).filter(([key]) => key !== "terrainTemplates"))
      : base;
    const diff = diffAgainst(wire, base);
    if (diff) view = viewOf(wire, diff);
  }
  pendingDefaultDiffViews.set(id, view);
  return view ?? undefined;
}

/**
 * 저장 보기의 차이를 타일셋 하나씩 양보하며 미리 만든다. 로드 뒤 첫 저장 보기가 번들 정의 수십 개를 한 번에 비교해
 * 메인 스레드를 약 1s 멈추지 않게 한다(store.baselineFrom 의 한가한 예열). 결과는 저장 보기와 같은 기억에 들어간다.
 */
export async function primeBundledTilesetDiffViews(
  project: { readonly tilesets: Readonly<Record<string, TilesetDef>> },
  yieldToTask: () => Promise<void>,
  stale: () => boolean,
): Promise<void> {
  if (!writeDiffs) return;
  for (const id of Object.keys(project.tilesets)) {
    if (stale()) return;
    if (pendingDefaultTilesetBuilder(project.tilesets, id)) continue;
    const tileset = project.tilesets[id];
    if (!tileset || Object.hasOwn(tileset, "terrainTemplates") || isPendingLazyTileset(tileset)) continue;
    const cached = views.get(tileset);
    if (cached && sameFingerprint(tileset as unknown as Record<string, unknown>, cached.fingerprint)) continue;
    bundledTilesetDiffView(id, tileset, tileset);
    await yieldToTask();
  }
}

/**
 * 이 프로젝트 타일셋들의 기억한 차이 보기를 버린다. 로드 정규화(ensure*)처럼 타일셋 원소 객체 안을 제자리에서 고칠 수 있는
 * 일 뒤에 부른다 — 기억 대조(필드·원소 정체)는 원소 객체 안의 속성 변경을 못 본다.
 */
export function forgetBundledTilesetDiffViews(project: { readonly tilesets: Readonly<Record<string, TilesetDef>> }): void {
  // «새 항목»(isFreshBundledTileset)은 정규화기가 건너뛰므로 제자리에서 바뀌지 않는다 — 받은 보기를 그대로 둔다.
  for (const id of Object.keys(project.tilesets)) {
    if (pendingDefaultTilesetBuilder(project.tilesets, id)) continue;
    const tileset = project.tilesets[id];
    if (tileset && !Object.isFrozen(tileset) && !isFreshBundledTileset(tileset)) views.delete(tileset);
  }
}

// ── 되돌리기 ──────────────────────────────────────────────────────────────

export class BundledTilesetDiffError extends Error {}

export type BundledTilesetDiffRestore = {
  readonly restored: number;
  /** 다른 판의 번들에 얹은 칸 표·목록 수(앱 갱신). */
  readonly rebased: number;
  /** 다른 판의 번들에서 사라져 채울 값이 없던 칸 수. */
  readonly missing: number;
};

function idOf(value: unknown): string | undefined {
  return isRecord(value) && typeof value.id === "string" ? value.id : undefined;
}

function rebuildArray(patch: ArrayPatch, current: unknown, counters: { rebased: number; missing: number }): unknown[] {
  const base = Array.isArray(current) ? current : [];
  const sameLayout = base.length === patch.b && (patch.ids === undefined || patch.ids.every((id, i) => idOf(base[i]) === id));
  if (patch.t === 1 || sameLayout) {
    if (!sameLayout) counters.rebased += 1;
    const out = new Array<unknown>(patch.n);
    for (let index = 0; index < patch.n; index += 1) {
      if (index < patch.b) {
        if (index < base.length) out[index] = base[index];
        else {
          counters.missing += 1;
          out[index] = base.length > 0 ? structuredClone(base[base.length - 1]) : null;
        }
      } else {
        out[index] = jsonValue(patch.tail?.[index - patch.b]);
      }
    }
    for (const [index, value] of patch.at ?? []) {
      if (index < 0 || index >= patch.n) continue;
      // at은 저장할 때 비교한 위치다. 꼬리까지 채운 out에서 ID를 찾으면 이동한 항목이 두 번 남는다.
      out[index] = value;
    }
    return out;
  }
  // 다른 판의 목록: 지금 번들 목록에 저자 항목을 id 로 얹는다(같은 id 는 바꾸고, 없으면 덧붙인다).
  counters.rebased += 1;
  const removed = new Set(patch.ids);
  if (patch.ids) {
    const changed = new Map(patch.at);
    for (let index = 0; index < Math.min(patch.b, patch.n); index += 1) {
      const id = changed.has(index) ? idOf(changed.get(index)) : patch.ids[index];
      if (id !== undefined) removed.delete(id);
    }
    for (const value of patch.tail ?? []) {
      const id = idOf(value);
      if (id !== undefined) removed.delete(id);
    }
  }
  const out = base.filter(item => {
    const id = idOf(item);
    return id === undefined || !removed.has(id);
  });
  const place = (value: unknown, index: number): void => {
    const id = idOf(value);
    if (id !== undefined) {
      const found = out.findIndex((item) => idOf(item) === id);
      if (found >= 0) out[found] = value;
      else out.push(value);
      return;
    }
    if (index < out.length) out[index] = value;
    else out.push(value);
  };
  for (const [index, value] of patch.at ?? []) place(value, index);
  (patch.tail ?? []).forEach((value, offset) => place(jsonValue(value), patch.b + offset));
  return out;
}

function readDiff(id: string, value: unknown): TilesetDiff {
  if (!isRecord(value) || value.v !== FORMAT || !Array.isArray(value.keys) || !value.keys.every((key) => typeof key === "string")) {
    throw new BundledTilesetDiffError(`번들 타일셋 ${id} 의 차이 형식을 읽을 수 없습니다(v=${isRecord(value) ? String(value.v) : "?"}) — 더 새 앱으로 저장한 프로젝트일 수 있습니다.`);
  }
  if (value.set !== undefined && !isRecord(value.set)) throw new BundledTilesetDiffError(`번들 타일셋 ${id} 차이의 set 이 객체가 아닙니다.`);
  if (value.arrays !== undefined && !isRecord(value.arrays)) throw new BundledTilesetDiffError(`번들 타일셋 ${id} 차이의 arrays 가 객체가 아닙니다.`);
  if (value.del !== undefined && !Array.isArray(value.del)) throw new BundledTilesetDiffError(`번들 타일셋 ${id} 차이의 del 이 배열이 아닙니다.`);
  for (const [key, patch] of Object.entries((value.arrays ?? {}) as Record<string, unknown>)) {
    if (!isRecord(patch) || typeof patch.b !== "number" || typeof patch.n !== "number" || !Number.isInteger(patch.n) || patch.n < 0
      || (patch.ids !== undefined && (!Array.isArray(patch.ids) || patch.ids.length !== patch.b || !patch.ids.every(id => typeof id === "string")))
      || (patch.at !== undefined && !Array.isArray(patch.at)) || (patch.tail !== undefined && !Array.isArray(patch.tail))) {
      throw new BundledTilesetDiffError(`번들 타일셋 ${id} 차이의 배열 ${key} 를 읽을 수 없습니다.`);
    }
  }
  return value as unknown as TilesetDiff;
}

// ── 시트 끝에 칸을 끼운 번들 ────────────────────────────────────────────────
// 번들 시트는 끝에 칸을 덧붙이며 자란다. 그런데 번들 정의 자신의 이식 칸(tileGrafts — 버들항은 2,515칸)이 시트 끝 바로 뒤에 붙어 있어서,
// 시트가 S 칸 자라면 그 이식 칸과 그 칸을 겨누는 킷·묶음 번호가 모두 S 만큼 뒤로 밀린다.
// 차이는 «저장 때 번들» 대비이므로, 지금 번들에 그대로 얹으면 안 바꾼 칸 표는 지금 번들 길이로 돌아와 머리의 count 와 어긋나고
// (실측 2026-10-29: 기둥 128칸을 굽자 옛 저장본 전부가 「passability 길이 불일치」로 열리지 않았다), 바꾼 칸 표의 꼬리는 밀린 번들 값을 받는다.
// 그래서 저장 때 번들과 지금 번들이 «시트 끝(첫 번들 이식 칸 앞)에 S 칸 끼움»만 다르다는 것을 이식 목록으로 확인되면, 지금 번들에서 그
// S 칸을 빼고 뒤 번호를 S 만큼 당긴 «저장 때 번들»을 다시 만들어 그 위에 차이를 얹는다 — 저장 때와 같은 칸 번호의 사본이 된다.
// 사본을 새 번들 번호로 옮기는 일(이식 꼬리·맵·킷 번호 밀기, 끼운 칸 채우기)은 로드 정규화(ensureBundledTilesets → 칩셋별 ensure,
// 버들항은 localTailRelocation.ts)가 프로젝트 전체를 보고 한다. 확인되지 않으면 예전처럼 지금 번들에 얹는다.

type Insertion = { readonly at: number; readonly size: number };

function finiteNumber(value: unknown): number | undefined {
  return typeof value === "number" && Number.isInteger(value) ? value : undefined;
}

function graftTarget(value: unknown): number | undefined {
  return isRecord(value) ? finiteNumber(value.targetTile) : undefined;
}

function restoreBase(id: string, view: Record<string, unknown>): Record<string, unknown> | undefined {
  if (id === BEODEUL_CITY_ID && Array.isArray(view.tileGrafts)) {
    const crateFrames = new Set(view.tileGrafts.filter(graft => isRecord(graft) && graft.sourceChipset === "tex_beodeul_object_crate_stack")
      .map(graft => graft.sourceTile));
    // The pre-ingest base had four crate frames and no catalog entries after the first 129.
    if (crateFrames.size === 4 && [0, 1, 2, 3].every(frame => crateFrames.has(frame))) {
      return createBeodeulCityTileset("pre-ingest") as unknown as Record<string, unknown>;
    }
  }
  return bundledTilesetById(id) as unknown as Record<string, unknown> | undefined;
}

/** 저장 때 번들의 칸 수: 칸 표 패치의 b, 없으면 머리의 count(칸 표를 하나도 안 바꾼 사본). */
function savedBundleCount(view: Record<string, unknown>, diff: TilesetDiff): number | undefined {
  for (const patch of Object.values(diff.arrays ?? {})) if (patch.t === 1) return patch.b;
  for (const key of Object.keys(diff.set ?? {})) if (key === "passability" || key === "priority" || key === "terrain" || key === "tileMeta") return undefined;
  return finiteNumber(view.count);
}

/** 저장 때 번들과 지금 번들이 «첫 번들 이식 칸 앞에 size 칸 끼움»만 다른가. 이식 목록이 같은 칸을 size 만큼 앞에서 가리켜야 한다. */
function bundleInsertion(view: Record<string, unknown>, diff: TilesetDiff, base: Record<string, unknown>): Insertion | null {
  const count = finiteNumber(base.count);
  const saved = savedBundleCount(view, diff);
  if (count === undefined || saved === undefined || saved >= count) return null;
  const size = count - saved;
  const baseGrafts = Array.isArray(base.tileGrafts) ? base.tileGrafts : [];
  let first = count;
  for (const graft of baseGrafts) {
    const target = graftTarget(graft);
    if (target === undefined) return null;
    first = Math.min(first, target);
  }
  const at = first - size;
  if (at < 0) return null;
  const savedGrafts = new Map<number, unknown>();
  for (const graft of Array.isArray(view.tileGrafts) ? view.tileGrafts : []) {
    const target = graftTarget(graft);
    if (target !== undefined) savedGrafts.set(target, graft);
  }
  for (const graft of baseGrafts) {
    const target = graftTarget(graft)!;
    const before = savedGrafts.get(target - size);
    if (!isRecord(before) || !jsonEqual({ ...before, targetTile: target }, graft)) return null;
  }
  return { at, size };
}

/** 지금 번들에서 끼운 칸 [at, at+size) 를 빼고 뒤 번호를 당긴 «저장 때 번들». 빠진 칸을 가리키던 킷·묶음·띠는 뺀다(칩셋 ensure 가 다시 넣는다). */
function bundleBeforeInsertion(base: Record<string, unknown>, { at, size }: Insertion): Record<string, unknown> {
  const count = base.count as number;
  const end = at + size;
  let dropped = false;
  const re = (tile: number): number => {
    if (!Number.isInteger(tile) || tile < at || tile >= count) return tile;
    if (tile < end) { dropped = true; return tile; }
    return tile - size;
  };
  // localTailRelocation.ts 와 같은 범위: 설명 글·참고문서는 숫자를 칸 번호로 쓰지 않는다.
  const deep = (value: unknown): unknown => {
    if (typeof value === "number") return re(value);
    if (Array.isArray(value)) return value.map(deep);
    if (isRecord(value)) {
      const out: Record<string, unknown> = {};
      for (const [key, inner] of Object.entries(value)) out[key] = key === "ai" || key === "spec" || key === "referenceDocuments" || key === "parts" ? inner : deep(inner);
      return out;
    }
    return value;
  };
  const kept = (list: unknown, map: (item: unknown) => unknown): unknown => {
    if (!Array.isArray(list)) { const whole = isRecord(list) ? deep(list) : list; dropped = false; return whole; }
    const out: unknown[] = [];
    for (const item of list) {
      dropped = false;
      const next = map(item);
      if (!dropped) out.push(next);
    }
    dropped = false;
    return out;
  };
  const out: Record<string, unknown> = {};
  for (const [key, value] of Object.entries(base)) {
    if (Array.isArray(value) && value.length === count && key !== "tileGrafts") { out[key] = [...value.slice(0, at), ...value.slice(end)]; continue; }
    switch (key) {
      case "count": out[key] = count - size; break;
      case "tileGrafts": out[key] = (value as unknown[]).map((graft) => (isRecord(graft) ? { ...graft, targetTile: re(graft.targetTile as number) } : graft)); break;
      case "animationStrips": out[key] = kept(value, (strip) => (isRecord(strip) ? {
        ...strip,
        baseTile: re(strip.baseTile as number),
        ...(typeof strip.tailTile === "number" ? { tailTile: re(strip.tailTile) } : {}),
      } : strip)); break;
      case "structureKits": out[key] = kept(value, (kit) => (isRecord(kit) ? { ...kit, rows: deep(kit.rows) } : kit)); break;
      case "autotileGroups": case "tileGroups": case "palettePresets": case "materialSlots": out[key] = kept(value, deep); break;
      case "counterTiles": out[key] = kept(value, (tile) => (typeof tile === "number" ? re(tile) : tile)); break;
      case "ledgeDirections": case "slideTiles": case "collisionShapes": {
        if (!isRecord(value)) { out[key] = value; break; }
        const record: Record<string, unknown> = {};
        for (const [tile, inner] of Object.entries(value)) {
          dropped = false;
          const next = re(Number(tile));
          if (!dropped) record[String(next)] = inner;
        }
        dropped = false;
        out[key] = record;
        break;
      }
      default: out[key] = value;
    }
  }
  return out;
}

/** 차이 보기 하나 → 타일셋. `current` 는 이 앱의 새 번들 정의(되돌린 결과가 그 객체를 그대로 쓴다). */
function restoreOne(id: string, view: Record<string, unknown>, current: Record<string, unknown>, counters: { rebased: number; missing: number }): Record<string, unknown> {
  const diff = readDiff(id, view[BUNDLED_TILESET_DIFF]);
  const insertion = bundleInsertion(view, diff, current);
  if (insertion) counters.rebased += 1;
  const base = insertion ? bundleBeforeInsertion(current, insertion) : current;
  const set = (diff.set ?? {}) as Record<string, unknown>;
  const arrays = (diff.arrays ?? {}) as Record<string, ArrayPatch>;
  const deleted = new Set(diff.del ?? []);
  const order = [...diff.keys];
  const listed = new Set(order);
  // 다른 판의 번들이 새로 가진 필드(저장 때 번들에 없었고 저자가 지우지도 않은 것)는 뒤에 붙인다.
  for (const key of Object.keys(base)) if (!listed.has(key) && !deleted.has(key) && present(base[key])) order.push(key);
  const out: Record<string, unknown> = {};
  for (const key of order) {
    if (HEADER.has(key) && present(view[key])) out[key] = view[key];
    else if (Object.hasOwn(set, key)) out[key] = set[key];
    else if (Object.hasOwn(arrays, key)) out[key] = rebuildArray(arrays[key]!, base[key], counters);
    else if (present(base[key])) out[key] = base[key];
  }
  return out;
}

function deepFreeze<T>(value: T): T {
  if (value !== null && typeof value === "object" && !Object.isFrozen(value)) {
    for (const child of Object.values(value)) deepFreeze(child);
    Object.freeze(value);
  }
  return value;
}

// ── 지연 되돌리기 ──────────────────────────────────────────────────────────
// 편집기 로드는 맵이 쓰는 번들 타일셋만 곧바로 되돌린다. 나머지는 머리(id·name·image·count …)만 든 객체로 두고,
// 무거운 필드(칸 표·킷·참고문서 …)를 처음 읽거나 어떤 필드든 쓰면 그때 번들 정의를 읽어 되돌린다(같은 객체가 제자리에서 온전해진다).
// 왜(2026-10-27): 로드마다 번들 정의 JSON 약 47MB 를 모두 읽고 타일셋 수십 개를 되돌렸다 — 맵이 쓰는 것은 대개 서너 개다.
//  - 열거·복제·직렬화(Object.keys·structuredClone·JSON.stringify·펼침)는 모든 키를 읽으므로 되돌린다 — 값은 언제나 온전한 타일셋과 같다.
//  - 저장 보기는 되돌리지 않고 받은 차이를 그대로 싣는다. 검사(validateTileset)는 되돌릴 때까지 미룬다(번들 + 저장된 차이라 이미 통과한 모양).
//  - 되돌리기 전에 지운 키는 되돌린 뒤에도 없다. 다른 판의 번들이 새로 가진 필드는 되돌린 뒤에야 보인다.
type LazyState = {
  readonly view: Record<string, unknown>;
  readonly keys: readonly string[];
  readonly getters: ReadonlyMap<string, () => unknown>;
  readonly detachedHeaders: ReadonlyMap<string, unknown>;
  readonly materialize: () => void;
};
const lazyStates = new WeakMap<object, LazyState>();
let lazyPolicy: ((id: string) => boolean) | null = null;

/** `run` 동안의 되돌리기에서 `eager` 에 없는 번들 타일셋은 지연으로 둔다(편집기 로드 전용). */
export function withLazyBundledTilesets<T>(eager: ReadonlySet<string>, run: () => T): T {
  const previous = lazyPolicy;
  lazyPolicy = (id) => !eager.has(id);
  try { return run(); } finally { lazyPolicy = previous; }
}

function lazyUntouched(tileset: object, state: LazyState): boolean {
  const keys = Object.keys(tileset);
  if (keys.length !== state.keys.length) return false;
  for (let index = 0; index < keys.length; index += 1) {
    const key = keys[index]!;
    if (key !== state.keys[index] || Object.getOwnPropertyDescriptor(tileset, key)?.get !== state.getters.get(key)) return false;
  }
  for (const [key, detached] of state.detachedHeaders) {
    if (!jsonEqual(detached, state.view[key])) return false;
  }
  return true;
}

function lazyTileset(id: string, view: Record<string, unknown>): Record<string, unknown> {
  const diff = readDiff(id, view[BUNDLED_TILESET_DIFF]);
  const out: Record<string, unknown> = {};
  const getters = new Map<string, () => unknown>();
  const detachedHeaders = new Map<string, unknown>();
  const listed = new Set(diff.keys);
  let done = false;
  let state!: LazyState;
  const materialize = (): void => {
    if (done) return;
    // 되돌리기 전에 새 키 추가(look·tileGrafts 등)·키 삭제·속성 재정의·머리 객체 제자리 수정이 있었는지 먼저 확인한다.
    const untouched = lazyUntouched(out, state);
    done = true;
    const base = restoreBase(id, view);
    if (!base) throw new BundledTilesetDiffError(`번들 타일셋 ${id} 의 정의가 이 앱에 없습니다 — 이 프로젝트를 저장한 앱(같은 판 이상)으로 열어 주세요.`);
    const own = { rebased: 0, missing: 0 };
    const full = restoreOne(id, view, base, own);
    for (const key of Object.keys(full)) {
      const descriptor = Object.getOwnPropertyDescriptor(out, key);
      const ours = descriptor ? descriptor.get !== undefined && descriptor.get === getters.get(key) : !listed.has(key);
      if (ours) {
        // clonePendingLazyTileset 이 만든 다른 지연 껍질과 view 를 공유할 수 있으므로, 되돌린 뒤 제자리 수정이
        // 공유 view 의 머리 객체/배열(image·tileGrafts·look)을 오염시키지 않게 분리된 사본을 쓴다.
        const raw = full[key];
        const value = detachedHeaders.has(key)
          ? detachedHeaders.get(key)
          : HEADER.has(key) && raw === view[key] && (isRecord(raw) || Array.isArray(raw))
            ? structuredClone(raw)
            : raw;
        Object.defineProperty(out, key, { value, writable: true, enumerable: true, configurable: true });
      }
    }
    detachedHeaders.clear();
    markLazyTilesetMaterialized(out, id);
    const sameKeyCount = Object.keys(full).length === diff.keys.length;
    if (untouched && own.rebased === 0 && own.missing === 0 && sameKeyCount) {
      // 손대지 않았고 같은 판의 번들에 얹혔을 때만 받은 차이를 저장 보기로 기억한다(첫 저장·맵 패치가 정의와 다시 비교하지 않게).
      // 되돌리기 전에 키를 더하거나 지웠는데 받은 view 를 새 지문에 묶어 두면, 다음 저장이 추가·삭제를 조용히 버린다.
      views.set(out, { fingerprint: fingerprintOf(out), view });
    } else {
      unmarkFreshBundledTileset(out);
    }
  };
  for (const key of diff.keys) {
    const header = HEADER.has(key) && present(view[key]);
    const mutableHeader = header && (isRecord(view[key]) || Array.isArray(view[key]));
    const get = header
      ? mutableHeader
        ? (): unknown => {
          if (done) return out[key];
          if (!detachedHeaders.has(key)) detachedHeaders.set(key, structuredClone(view[key]));
          return detachedHeaders.get(key);
        }
        : (): unknown => (done ? out[key] : view[key])
      : (): unknown => { materialize(); return out[key]; };
    Object.defineProperty(out, key, {
      get,
      set(value: unknown) {
        materialize();
        unmarkFreshBundledTileset(out);
        out[key] = value;
      },
      enumerable: true,
      configurable: true,
    });
    getters.set(key, get);
  }
  state = { view, keys: diff.keys, getters, detachedHeaders, materialize };
  markPendingLazyTileset(out, () => {
    if (!lazyUntouched(out, state)) return null;
    const cloned = lazyTileset(id, view);
    if (isFreshBundledTileset(out)) markFreshBundledTileset(cloned);
    return cloned;
  });
  lazyStates.set(out, state);
  return out;
}

/** 지연 타일셋이면 지금 되돌린다(그렇지 않으면 아무 일도 하지 않는다). */
export function materializeLazyBundledTileset(tileset: unknown): void {
  if (tileset && typeof tileset === "object" && isPendingLazyTileset(tileset)) lazyStates.get(tileset)?.materialize();
}

/** 아직 되돌리지 않은 지연 번들 타일셋의 id. 미접근 기본 지연 자리(lazyDefaultTilesets)는 getter 를 깨우지 않도록 건너뛴다. */
export function pendingLazyBundledTilesetIds(tilesets: Readonly<Record<string, unknown>>): string[] {
  const hasPending = hasPendingDefaultTilesets(tilesets);
  return Object.keys(tilesets).filter((id) => !(hasPending && pendingDefaultTilesetBuilder(tilesets, id)) && isPendingLazyTileset(tilesets[id]));
}

/**
 * 모든 타일셋을 읽을 화면(자료집·조수 턴)이 열리기 전에 지연 타일셋의 번들 정의를 비동기로 읽어 둔다 — 읽지 않으면 되돌리기가
 * 메인 스레드의 동기 요청(bundledJson.ts 대비책)으로 정의를 읽는다. 읽을 것이 없으면 null.
 */
export function preloadPendingLazyBundledTilesets(tilesets: Readonly<Record<string, unknown>>): Promise<void> | null {
  const ids = pendingLazyBundledTilesetIds(tilesets);
  return ids.length > 0 ? preloadBundledTilesetDefinitions(ids) : null;
}

/** 얼린 차이 보기(호스트 문서 트리의 공유 본문) → 얼린 되돌린 타일셋. 같은 본문이면 같은 객체를 돌려준다. */
const frozenRestores = new WeakMap<object, Record<string, unknown>>();

/** 차이 보기인가. */
export function isBundledTilesetDiffView(value: unknown): boolean {
  return isRecord(value) && Object.hasOwn(value, BUNDLED_TILESET_DIFF);
}

/**
 * 읽은 JSON(검사 전)의 차이 보기 타일셋을 되돌린다(제자리, `data.tilesets` 의 칸을 바꾼다). 이미 온전한 타일셋은 건드리지 않는다.
 * 얼린 보기(호스트 문서 트리)는 얼린 결과를 기억해 같은 객체로 돌려준다 — 호스트의 패치 저장이 매번 번들 정의를 다시 만들지 않는다.
 */
export function restoreBundledTilesetDiffs(data: { tilesets?: unknown }): BundledTilesetDiffRestore {
  const tilesets = data.tilesets;
  const counters = { rebased: 0, missing: 0 };
  let restored = 0;
  if (!isRecord(tilesets)) return { restored, ...counters };
  for (const [id, value] of Object.entries(tilesets)) {
    if (!isRecord(value) || !Object.hasOwn(value, BUNDLED_TILESET_DIFF)) continue;
    const frozen = Object.isFrozen(value);
    let tileset = frozen ? frozenRestores.get(value) : undefined;
    if (!tileset && !frozen && lazyPolicy?.(id)) tileset = lazyTileset(id, value);
    if (!tileset) {
      const base = restoreBase(id, value);
      if (!base) throw new BundledTilesetDiffError(`번들 타일셋 ${id} 의 정의가 이 앱에 없습니다 — 이 프로젝트를 저장한 앱(같은 판 이상)으로 열어 주세요.`);
      const own = { rebased: 0, missing: 0 };
      tileset = restoreOne(id, value, base, own);
      counters.rebased += own.rebased;
      counters.missing += own.missing;
      // 같은 판의 번들에 얹었으면 되돌린 값의 차이가 곧 받은 보기다(바이트 동일 계약) — 첫 저장 보기·한가한 예열이 정의와 다시
      // 비교하지 않게 기억한다(버들항 약 0.5s 멈춤, 2026-11-27 다시 열기 프로파일). 정규화가 제자리에서 고치면 forgetBundledTilesetDiffViews 가 버린다.
      if (!frozen && own.rebased === 0 && own.missing === 0) views.set(tileset, { fingerprint: fingerprintOf(tileset), view: value });
      if (frozen) {
        // 번들 정의 생성자가 정의 JSON 기억과 원소를 공유할 수 있다 — 그 기억까지 얼리지 않게 떼어 낸 사본을 얼린다.
        tileset = deepFreeze(structuredClone(tileset));
        frozenRestores.set(value, tileset);
        // 얼린 결과는 바뀌지 않으므로 저장 보기는 받은 본문 그대로다(호스트가 같은 본문 글을 다시 쓴다).
        views.set(tileset, { fingerprint: fingerprintOf(tileset), view: value });
      }
    }
    tilesets[id] = tileset;
    restored += 1;
  }
  return { restored, ...counters };
}

/**
 * 새 프로젝트의 번들 타일셋을 구운 «정규화한 새 타일셋» 차이 보기에서 만든다(freshStarter.ts). `eager` 에 있는 id(맵이 쓰는 것)만 곧바로 되돌리고
 * 나머지는 지연 객체로 둔다 — 저장본을 열 때와 같은 경로다. 만든 항목은 «새 항목» 표지를 달고, 곧바로 되돌린 항목은 받은 보기를
 * 저장 보기로 기억한다(되돌린 값의 차이가 곧 그 보기다). `freshViews` 는 호출자 소유 사본이어야 한다(지연 객체가 머리 값을 공유한다).
 */
export function restoreFreshBundledTilesets(freshViews: Record<string, unknown>, eager: ReadonlySet<string>): Record<string, TilesetDef> {
  const data = { tilesets: freshViews };
  const received = { ...freshViews };
  withLazyBundledTilesets(eager, () => restoreBundledTilesetDiffs(data));
  for (const [id, tileset] of Object.entries(data.tilesets)) {
    if (!isRecord(tileset)) continue;
    markFreshBundledTileset(tileset);
    const view = received[id];
    if (!isPendingLazyTileset(tileset) && isRecord(view) && view !== tileset) views.set(tileset, { fingerprint: fingerprintOf(tileset), view });
  }
  return data.tilesets as unknown as Record<string, TilesetDef>;
}

/** 차이 보기의 번들 id 들(로드 전에 정의 JSON 을 미리 읽을 때 쓴다). */
export function bundledTilesetDiffIds(data: { tilesets?: unknown }): string[] {
  const tilesets = data.tilesets;
  if (!isRecord(tilesets)) return [];
  return Object.entries(tilesets).filter(([, value]) => isBundledTilesetDiffView(value)).map(([id]) => id);
}

/** 계약 시험 전용 — 임의의 번들 판본(옛 판 흉내)에 대한 차이를 만들고 되돌린다. */
export const bundledTilesetDiffForTest = {
  diff(tileset: object, base: object): Record<string, unknown> | null {
    const diff = diffAgainst(tileset as Record<string, unknown>, base as Record<string, unknown>);
    return diff ? viewOf(tileset as Record<string, unknown>, diff) : null;
  },
  restore(id: string, view: object, base: object): { tileset: Record<string, unknown>; rebased: number; missing: number } {
    const counters = { rebased: 0, missing: 0 };
    const tileset = restoreOne(id, view as Record<string, unknown>, base as Record<string, unknown>, counters);
    return { tileset, ...counters };
  },
};
