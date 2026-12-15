import type { Project } from "../types";
import { deserialize, deserializeParsed, projectWireView } from "./serialize";
import { isBundledTilesetDiffView, materializeLazyBundledTileset } from "../bundledTilesetDiff";
import { isFreshBundledTileset, isPendingLazyTileset } from "../bundledTilesetLazy";
import { pendingDefaultTilesetBuilder } from "../defaults/lazyDefaultTilesets";
import { isStoreOwnedEntry } from "../projectClone";
import { REFERENCE_OWNER_MARKER } from "../referenceOwnership";
import { jsonEqual } from "../../util/structuralJson";

/**
 * 타일셋·업로드 자산 사전의 JSON 을 항목별로 기억해 조립한다. 결과는 `JSON.stringify` 와 글자까지 같다.
 *
 * 전제(projectClone 계약): 스토어의 타일셋 항목과 업로드 자산 항목은 **제자리에서 고치지 않는다** — 바꿀 때는 사전 자리에
 * 새 객체를 대입한다. 그래서 항목 객체 → 글 기억은 객체가 살아 있는 동안 유효하다. 같은 전제를 저장 diff
 * (`projectPatch.sameTilesetValue` 의 `base === local` 단축)·레거시 스프라이트 청소(`cleanSharedEntries`)가 이미 쓴다.
 * 다른 사전(데이터베이스 등)은 제자리 수정이 있어 여기에 넣지 않는다.
 *
 * 왜(2026-09-28 실측, 새 프로젝트 기본 자료 149MB · 타일셋 82MB · 업로드 66MB): AI 체크포인트 적용 한 번의 저장 왕복 검사가
 * 문서 전체를 직렬화해 약 1.4s, 턴마다 무거운 키 해시가 또 한 번 타일셋 전체를 직렬화했다. 체크포인트 사이에 바뀌는 타일셋은 거의 없다.
 */
/**
 * 항목 객체 → 필드별 `"키":글` 조각. 항목 글은 쓸 때마다 조각을 이어 만든다(버려지는 글).
 * 필드 단위로 쥐는 까닭: 저장 왕복 검사의 투영본(참고문서를 뺀 같은 항목, 아래 roundtripTilesetPiece)이 같은 조각을 함께 쓴다.
 * 항목 글과 투영본 글을 따로 쥐면 같은 타일셋 내용이 두 벌 남았다(2026-10-05 실측: 조수 턴 시작 뒤 렌더러 힙에서 약 205MB + 280MB).
 */
const fieldPieces = new WeakMap<object, readonly string[]>();
/** fieldPieces 와 같은 순서·같은 길이의 키 목록(값이 undefined 인 키는 둘 다 건너뛴다). */
const fieldKeys = new WeakMap<object, readonly string[]>();
/** 배열 항목처럼 필드로 나누지 않는 항목의 글. */
const wholePieces = new WeakMap<object, string | null>();

function hasToJson(value: object): boolean {
  return typeof (value as { toJSON?: unknown }).toJSON === "function";
}

function fieldsOf(entry: Record<string, unknown>): readonly string[] {
  const hit = fieldPieces.get(entry);
  if (hit) return hit;
  // 지연 번들 타일셋은 키를 훑기 전에 되돌린다 — 다른 판의 번들이 더한 필드는 되돌린 뒤에야 키로 보인다.
  materializeLazyBundledTileset(entry);
  const fields: string[] = [];
  const keys: string[] = [];
  for (const key of Object.keys(entry)) {
    const text = JSON.stringify(entry[key]) as string | undefined;
    if (text !== undefined) { fields.push(`${JSON.stringify(key)}:${text}`); keys.push(key); }
  }
  fieldPieces.set(entry, fields);
  fieldKeys.set(entry, keys);
  return fields;
}

function pieceOf(entry: unknown): string | undefined {
  if (entry === null || typeof entry !== "object" || hasToJson(entry)) return JSON.stringify(entry);
  if (isPlainRecord(entry)) return `{${fieldsOf(entry).join(",")}}`;
  const hit = wholePieces.get(entry);
  if (hit !== undefined) return hit ?? undefined;
  const text = JSON.stringify(entry) as string | undefined;
  wholePieces.set(entry, text ?? null);
  return text;
}

function isPlainRecord(value: unknown): value is Record<string, unknown> {
  return value !== null && typeof value === "object" && !Array.isArray(value) && !hasToJson(value);
}

/** `JSON.stringify(dictionary)` 와 같은 글. 항목 객체의 글을 기억한다(위 전제). */
export function stringifySharedDictionary(dictionary: unknown): string | undefined {
  if (!isPlainRecord(dictionary)) return JSON.stringify(dictionary);
  const parts: string[] = [];
  for (const key of Object.keys(dictionary)) {
    const piece = pieceOf(dictionary[key]);
    if (piece !== undefined) parts.push(`${JSON.stringify(key)}:${piece}`);
  }
  return `{${parts.join(",")}}`;
}

const LARGE_ARRAY_JSON_SLICE = 4096;

/** Yield `JSON.stringify(entry)` field-by-field (and slice large arrays) so streaming hashers can yield without 300ms stalls. */
export function* entryJsonPieces(entry: unknown): Generator<string, void, undefined> {
  if (entry === null || typeof entry !== "object" || hasToJson(entry)) {
    const text = JSON.stringify(entry) as string | undefined;
    if (text !== undefined) yield text;
    return;
  }
  if (!isPlainRecord(entry)) {
    const text = pieceOf(entry);
    if (text !== undefined) yield text;
    return;
  }
  const cached = fieldPieces.get(entry);
  if (cached) {
    yield "{";
    for (let i = 0; i < cached.length; i += 1) {
      if (i > 0) yield ",";
      yield cached[i]!;
    }
    yield "}";
    return;
  }
  materializeLazyBundledTileset(entry);
  const fields: string[] = [];
  const keys: string[] = [];
  yield "{";
  let first = true;
  for (const key of Object.keys(entry)) {
    const val = entry[key];
    if (val === undefined || typeof val === "function" || typeof val === "symbol") continue;
    const keyPrefix = `${JSON.stringify(key)}:`;
    if (Array.isArray(val) && val.length > LARGE_ARRAY_JSON_SLICE && !hasToJson(val)) {
      let hasElementToJson = false;
      for (let i = 0; i < val.length; i += 1) {
        const item = val[i];
        if (item !== null && typeof item === "object" && hasToJson(item)) {
          hasElementToJson = true;
          break;
        }
      }
      if (!hasElementToJson) {
        const head = `${first ? "" : ","}${keyPrefix}[`;
        yield head;
        first = false;
        const arrParts: string[] = [`${keyPrefix}[`];
        for (let start = 0; start < val.length; start += LARGE_ARRAY_JSON_SLICE) {
          const chunk = JSON.stringify(val.slice(start, start + LARGE_ARRAY_JSON_SLICE));
          const inner = chunk.slice(1, -1);
          const piece = start > 0 ? `,${inner}` : inner;
          arrParts.push(piece);
          yield piece;
        }
        arrParts.push("]");
        yield "]";
        fields.push(arrParts.join(""));
        keys.push(key);
        continue;
      }
    }
    const text = JSON.stringify(val) as string | undefined;
    if (text === undefined) continue;
    const field = `${keyPrefix}${text}`;
    fields.push(field);
    keys.push(key);
    yield `${first ? "" : ","}${field}`;
    first = false;
  }
  fieldPieces.set(entry, fields);
  fieldKeys.set(entry, keys);
  yield "}";
}

/**
 * `stringifySharedDictionary(dictionary)` 를 이어 붙이면 되는 조각을 항목·필드 하나씩 낸다 — 글 하나로 잇지 않는다.
 * 부르는 쪽이 조각 사이에서 양보할 수 있게 한다(heavyWire 해시).
 */
export function* sharedDictionaryJsonPieces(dictionary: unknown): Generator<string, void, undefined> {
  if (!isPlainRecord(dictionary)) {
    const text = JSON.stringify(dictionary) as string | undefined;
    if (text !== undefined) yield text;
    return;
  }
  let first = true;
  yield "{";
  for (const key of Object.keys(dictionary)) {
    const val = dictionary[key];
    if (val === undefined || typeof val === "function" || typeof val === "symbol") continue;
    let yielded = false;
    for (const part of entryJsonPieces(val)) {
      if (!yielded) {
        yield `${first ? "" : ","}${JSON.stringify(key)}:`;
        yielded = true;
        first = false;
      }
      yield part;
    }
  }
  yield "}";
}

/** `stringifyAssets(assets)` 를 이어 붙이면 되는 조각. 업로드 사전은 항목 하나씩 낸다. */
export function* assetsJsonPieces(assets: unknown): Generator<string, void, undefined> {
  if (!isPlainRecord(assets)) {
    const text = JSON.stringify(assets) as string | undefined;
    if (text !== undefined) yield text;
    return;
  }
  let first = true;
  yield "{";
  for (const key of Object.keys(assets)) {
    if (key === "uploaded" && isPlainRecord(assets[key])) {
      yield `${first ? "" : ","}${JSON.stringify(key)}:`;
      yield* sharedDictionaryJsonPieces(assets[key]);
    } else {
      const piece = JSON.stringify(assets[key]) as string | undefined;
      if (piece === undefined) continue;
      yield `${first ? "" : ","}${JSON.stringify(key)}:${piece}`;
    }
    first = false;
  }
  yield "}";
}

/** `JSON.stringify(project.assets)` 와 같은 글. 업로드 사전만 항목별로 기억한다. */
export function stringifyAssets(assets: unknown): string | undefined {
  if (!isPlainRecord(assets)) return JSON.stringify(assets);
  const parts: string[] = [];
  for (const key of Object.keys(assets)) {
    const piece = key === "uploaded" ? stringifySharedDictionary(assets[key]) : JSON.stringify(assets[key]);
    if (piece !== undefined) parts.push(`${JSON.stringify(key)}:${piece}`);
  }
  return `{${parts.join(",")}}`;
}

/**
 * `JSON.stringify(project)` 를 이어 붙이면 되는 조각 목록(저장 보기가 아니라 프로젝트 객체 그대로) — `chunks.join("")` 이 그 글과 글자까지 같다.
 * 스토어가 들고 있던 타일셋·업로드 자산 항목(`isStoreOwnedEntry`)은 기억한 필드 조각을 그대로 가리킨다 — 그 항목은 제자리에서 바뀌지
 * 않는다(projectClone 계약). 표지가 없는 항목(스토어 밖 프로젝트, 도구가 막 새로 만든 타일셋)은 예전처럼 그 자리에서 직렬화한다.
 * 글 하나로 잇지 않는 까닭: 이어 붙이는 것만으로 7천만 자를 다시 복사하고(실측 한 번 약 0.4s) 비교가 그 글을 또 훑는다.
 * 비교는 `sameJsonChunks` 로 한다(이어 붙인 글끼리의 `===` 와 같은 판정).
 *
 * 왜(2026-11-16 실측, 빈 새 프로젝트 7,090만 자 · 그중 번들 타일셋 6,750만 자): 조수 세션이 «검수한 초안과 글자까지 같은가» 를
 * `JSON.stringify(project)` 끼리 비교한다. 턴 하나에 15번 · 10.0s 가 같은 타일셋 글을 다시 만들었다.
 */
export function projectJsonChunks(project: Project): string[] {
  const record = project as unknown as Record<string, unknown>;
  if (!isPlainRecord(record)) {
    const text = JSON.stringify(project) as string | undefined;
    return text === undefined ? [] : [text];
  }
  const chunks: string[] = [];
  /** 값의 글을 `"키":글` 로 싣는다. 값에 JSON 글이 없으면(undefined·함수) 키째 건너뛴다 — JSON.stringify 와 같다. */
  const member = (first: boolean, key: string, text: string | undefined): boolean => {
    if (text === undefined) return first;
    chunks.push(`${first ? "" : ","}${JSON.stringify(key)}:${text}`);
    return false;
  };
  const dictionary = (first: boolean, key: string, value: unknown): boolean => {
    if (!isPlainRecord(value)) return member(first, key, JSON.stringify(value));
    chunks.push(`${first ? "" : ","}${JSON.stringify(key)}:{`);
    let firstEntry = true;
    for (const id of Object.keys(value)) {
      const entry = value[id];
      if (!isStoreOwnedEntry(entry) || !isPlainRecord(entry)) {
        firstEntry = member(firstEntry, id, JSON.stringify(entry));
        continue;
      }
      chunks.push(`${firstEntry ? "" : ","}${JSON.stringify(id)}:{`);
      firstEntry = false;
      const fields = fieldsOf(entry);
      for (let index = 0; index < fields.length; index += 1) {
        if (index > 0) chunks.push(",");
        chunks.push(fields[index]!);
      }
      chunks.push("}");
    }
    chunks.push("}");
    return false;
  };
  chunks.push("{");
  let first = true;
  for (const key of Object.keys(record)) {
    const value = record[key];
    if (key === "tilesets") first = dictionary(first, key, value);
    else if (key === "assets" && isPlainRecord(value)) {
      chunks.push(`${first ? "" : ","}${JSON.stringify(key)}:{`);
      first = false;
      let firstAsset = true;
      for (const assetKey of Object.keys(value)) {
        firstAsset = assetKey === "uploaded" ? dictionary(firstAsset, assetKey, value[assetKey]) : member(firstAsset, assetKey, JSON.stringify(value[assetKey]));
      }
      chunks.push("}");
    } else first = member(first, key, JSON.stringify(value));
  }
  chunks.push("}");
  return chunks;
}

/** 두 조각 목록을 이어 붙인 글이 글자까지 같은가 — `a.join("") === b.join("")` 와 같은 판정. 조각 경계가 달라도 된다. */
export function sameJsonChunks(a: readonly string[], b: readonly string[]): boolean {
  if (a === b) return true;
  let total = 0;
  for (const chunk of a) total += chunk.length;
  for (const chunk of b) total -= chunk.length;
  if (total !== 0) return false;
  let i = 0;
  let j = 0;
  let x = 0;
  let y = 0;
  for (;;) {
    while (i < a.length && x === a[i]!.length) { i += 1; x = 0; }
    while (j < b.length && y === b[j]!.length) { j += 1; y = 0; }
    if (i === a.length || j === b.length) return i === a.length && j === b.length;
    const left = a[i]!;
    const right = b[j]!;
    if (x === 0 && y === 0 && left.length === right.length) {
      // 같은 경계의 조각 — 기억한 조각이면 같은 문자열 객체라 바로 지난다.
      if (left !== right) return false;
      i += 1;
      j += 1;
      continue;
    }
    const length = Math.min(left.length - x, right.length - y);
    if (!left.startsWith(right.slice(y, y + length), x)) return false;
    x += length;
    y += length;
  }
}

/** `serialize(project)` 와 글자까지 같은 직렬화. 타일셋·업로드 자산 항목의 글을 재사용한다. */
export function serializeReusingSharedDictionaries(project: Project): string {
  const view = projectWireView(project) as Record<string, unknown>;
  if (hasToJson(view)) return JSON.stringify(view);
  const parts: string[] = [];
  for (const key of Object.keys(view)) {
    const value = view[key];
    const piece = key === "tilesets" ? stringifySharedDictionary(value)
      : key === "assets" ? stringifyAssets(value)
        : JSON.stringify(value);
    if (piece !== undefined) parts.push(`${JSON.stringify(key)}:${piece}`);
  }
  return `{${parts.join(",")}}`;
}

/**
 * 저장 왕복을 이미 통과한 공유 항목(같은 객체). 독립 자료의 검사는 같은 immutable 항목에 한해 재사용한다.
 * 공간·graft 등 교차 참조 검사가 읽는 필드는 아래 투영본에도 그대로 남겨 매번 현재 문맥에서 검사한다.
 */
const roundtripPassed = new WeakSet<object>();

/** 왕복을 통과한 문서의 타일셋·업로드 자산 항목을 기억한다. 검사가 통과한 **뒤에만** 부른다. */
export function markRoundtripPassed(project: Project, excludeTilesetIds?: ReadonlySet<string>): void {
  const tilesets = project.tilesets ?? {};
  for (const id of Object.keys(tilesets)) {
    if (excludeTilesetIds?.has(id)) continue;
    if (pendingDefaultTilesetBuilder(tilesets, id)) continue;
    const entry = tilesets[id];
    if (isPlainRecord(entry)) roundtripPassed.add(entry);
  }
  // Owned-reference wire views have their own immutable identity. They passed
  // the same boundary and must not disable reuse solely because of that wrapper.
  for (const [id, entry] of Object.entries(roundtripWireView(project).tilesets)) {
    if (excludeTilesetIds?.has(id)) continue;
    if (isPlainRecord(entry)) roundtripPassed.add(entry);
  }
  for (const entry of Object.values(project.assets?.uploaded ?? {})) if (isPlainRecord(entry)) roundtripPassed.add(entry);
  if (isPlainRecord(project.database)) roundtripPassed.add(project.database);
  if (isPlainRecord(project.assets)) roundtripPassed.add(project.assets);
  for (const map of Object.values(project.maps ?? {})) if (isPlainRecord(map)) roundtripPassed.add(map);
}

/** Passed immutable entries omit only independently validated reference documents.
 * Keep ALL other fields (including kind, structure-kit geometry/interior metadata,
 * tileGrafts, count, rules and group knowledge): spatial validation and reference
 * repair read these across entries. A replacement entry takes the full path once.
 */
/** 참고문서를 뺀 structureKits 조각 — 키트에 참고문서가 있을 때만 따로 쥔다(없으면 항목 조각을 그대로 쓴다). */
const strippedKitPieces = new WeakMap<object, string | null>();
const STRUCTURE_KITS_FIELD = `${JSON.stringify("structureKits")}:`;
function strippedKitsField(entry: Record<string, unknown>, field: string): string {
  let hit = strippedKitPieces.get(entry);
  if (hit === undefined) {
    const kits = entry.structureKits;
    const withDocs = Array.isArray(kits) && kits.some(kit => isPlainRecord(kit) && Object.hasOwn(kit, "referenceDocuments"));
    hit = withDocs ? `${STRUCTURE_KITS_FIELD}${JSON.stringify((kits as unknown[]).map(kit => {
      if (!isPlainRecord(kit)) return kit;
      const { referenceDocuments: _kitDocuments, ...fields } = kit;
      return fields;
    }))}` : null;
    strippedKitPieces.set(entry, hit);
  }
  return hit ?? field;
}
/**
 * 칸 수(`count`)와 길이만 대조되는 칸별 배열. 통과한 항목에서는 같은 길이의 `null` 배열로 갈아 끼운다.
 *
 * 왜(2026-10-15 실측, 새 프로젝트 기본 자료 · 타일셋 46개 · 왕복 글 49.7MB 의 대부분이 tileMeta·passability·priority·terrain):
 * 되읽기(`validateTileset`)는 이 넷을 «길이 == count» 로만 본다(tileMeta 는 null 칸을 건너뛴다). 같은 불변 객체는 이미 실제 내용으로
 * 그 검사를 통과했고(roundtripPassed), 되읽은 프로젝트는 던지는지만 보고 버려진다. 되읽기 경로에서 이 넷을 읽는 곳은 validateTileset 뿐이다 —
 * 실측(2026-10-15): `deserializeParsed` 가 도는 동안 타일셋 항목의 속성 읽기를 Proxy 로 가로채 호출 모듈을 집계하니 passability·priority·terrain·tileMeta 는
 * `io/shapeResourceFields.ts`(validateTileset)만 읽었다. spatial 쪽은 `structureKits`·`count` 같은 다른 필드를 읽고 그 필드들은 그대로 둔다.
 * 새 되읽기 단계가 이 넷을 읽게 되면 이 투영을 함께 고쳐야 한다. 새 항목·바뀐 항목(통과 기록 없음)은 전부 실제 글이다.
 */
const PER_TILE_ARRAY_FIELDS = new Set(["tileMeta", "passability", "priority", "terrain"]);
/** 통과한 항목의 왕복 글 투영본. 항목이 불변이라 객체 하나에 글 하나다(항목 글 조각 `fieldPieces` 와 달리 큰 배열을 쥐지 않는다). */
const roundtripPieces = new WeakMap<object, string>();
function roundtripTilesetPiece(entry: unknown): string | undefined {
  if (!isPlainRecord(entry) || !roundtripPassed.has(entry)) return pieceOf(entry);
  const hit = roundtripPieces.get(entry);
  if (hit !== undefined) return hit;
  const parts: string[] = [];
  const fields = fieldsOf(entry);
  const keys = fieldKeys.get(entry)!; // fieldsOf 가 채웠다 — 키와 조각이 한 쌍이다.
  for (let index = 0; index < fields.length; index += 1) {
    const key = keys[index]!;
    const field = fields[index]!;
    if (key === "referenceDocuments" || key === REFERENCE_OWNER_MARKER) continue;
    const value = entry[key];
    if (PER_TILE_ARRAY_FIELDS.has(key) && Array.isArray(value)) {
      parts.push(`${JSON.stringify(key)}:[${new Array<string>(value.length).fill("null").join(",")}]`);
      continue;
    }
    parts.push(key === "structureKits" ? strippedKitsField(entry, field) : field);
  }
  const piece = `{${parts.join(",")}}`;
  roundtripPieces.set(entry, piece);
  return piece;
}

/**
 * 왕복 검사가 되읽을 저장 보기. 번들 타일셋은 차이 보기를 만들지 않는다(`inlineBundledTilesets`) — 아래에서 차이 보기는 어차피 온전한
 * 항목으로 바꿔 넣으므로, 차이를 만드느라 번들 정의를 다시 짓는 일(타일셋 49개 약 1.4s, 2026-11-16 실측 — 정의 기억은 15초 뒤 버려진다)이
 * 버려졌다. 참고문서 소유 표지로 뺀 보기·버려진 필드 정리는 저장 보기와 같다.
 */
function roundtripWireView(project: Project): Record<string, unknown> & { tilesets: Record<string, unknown> } {
  return projectWireView(project, { inlineBundledTilesets: true }) as Record<string, unknown> & { tilesets: Record<string, unknown> };
}

/**
 * 저장 왕복 검사(`projectLint.checkRoundtrip`)의 입력 글. 이미 통과한 타일셋·업로드 자산 항목만 그 자리에 투영본을 넣는다 —
 * 공유 사전 밖(맵·DB·시스템·세션…)은 글자까지 `serialize` 와 같아 그 부분의 되읽기 검사는 그대로 돈다. 새 항목은 `serialize` 와 같은 글이다. 공간 저작 유무와 무관하게 교차 참조 필드는 보존한다.
 *
 * 왜(2026-09-28 실측, 새 프로젝트 기본 자료 149MB): 글 재사용 뒤에도 되읽기(`JSON.parse` + 검사)가 AI 체크포인트마다 약 0.8s,
 * 버려지는 수십 MB 트리의 GC 가 그만큼 더 들었다. 체크포인트 사이에 바뀌는 타일셋·업로드 자산은 거의 없다.
 */
export function serializeForRoundtripCheck(project: Project): string {
  const view = roundtripWireView(project);
  if (hasToJson(view)) return JSON.stringify(view);
  const parts: string[] = [];
  for (const key of Object.keys(view)) {
    const value = view[key];
    let piece: string | undefined;
    if (key === "tilesets" && isPlainRecord(value)) {
      // 번들 차이 보기(bundledTilesetDiff.ts)는 되읽으면 번들 정의를 다시 만든다(체크포인트마다 수십 MB). 같은 내용인 온전한 항목의
      // 투영본을 대신 넣는다 — 차이 되돌리기 자체의 왕복은 bundledTilesetDiff 가 같은 판에서 값 동치로 보장한다.
      const tilesetEntry = (id: string): unknown => {
        const entry = value[id];
        if (!isBundledTilesetDiffView(entry)) return entry;
        const full = (project.tilesets as Record<string, unknown>)[id];
        return isPlainRecord(full) && !Object.hasOwn(full, "terrainTemplates") ? full : entry;
      };
      piece = `{${Object.keys(value).flatMap((id) => { const text = roundtripTilesetPiece(tilesetEntry(id)); return text === undefined ? [] : [`${JSON.stringify(id)}:${text}`]; }).join(",")}}`;
    } else if (key === "assets" && isPlainRecord(value)) {
      const inner: string[] = [];
      for (const assetKey of Object.keys(value)) {
        const uploaded = value[assetKey];
        // 업로드 자산 항목은 되읽기에서 모양 검사를 받지 않는다. 참조 검사가 보는 필드(id·kind·name·meta)만 남긴다.
        const assetPiece = assetKey === "uploaded" && isPlainRecord(uploaded)
          ? `{${Object.keys(uploaded).flatMap((id) => {
            const entry = uploaded[id] as Record<string, unknown>;
            const text = isPlainRecord(entry) && roundtripPassed.has(entry)
              ? JSON.stringify({ id: entry.id, kind: entry.kind, name: entry.name, meta: entry.meta, ref: entry.ref })
              : pieceOf(entry);
            return text === undefined ? [] : [`${JSON.stringify(id)}:${text}`];
          }).join(",")}}`
          : JSON.stringify(uploaded);
        if (assetPiece !== undefined) inner.push(`${JSON.stringify(assetKey)}:${assetPiece}`);
      }
      piece = `{${inner.join(",")}}`;
    } else piece = JSON.stringify(value);
    if (piece !== undefined) parts.push(`${JSON.stringify(key)}:${piece}`);
  }
  return `{${parts.join(",")}}`;
}

/**
 * Fast roundtrip check for `projectLint.checkRoundtrip`.
 * Already-validated immutable tilesets (or untouched fresh bundled tilesets) skip redundant multi-MB
 * JSON stringify/parse/validateTileset churn, then get shallow-copied back into the parsed tree so
 * every cross-reference, spatial authoring, and referenceOwner check still runs on real tileset data.
 * Any new, modified, or unverified tileset — and all maps, DB, system, session, assets — go through
 * the full JSON.stringify -> JSON.parse -> validateProjectV4 roundtrip.
 */
export function runFastRoundtripCheck(project: Project, unchangedBaseline?: Project): ReadonlySet<string> {
  const baselineSkipped = new Set<string>();
  const view = roundtripWireView(project);
  if (hasToJson(view) || !isPlainRecord(view.tilesets)) {
    deserialize(serializeForRoundtripCheck(project));
    return baselineSkipped;
  }
  const reusable = new Map<string, Record<string, unknown>>();
  const skipValidatedTilesetIds = new Set<string>();
  const reusedMaps = new Map<string, Record<string, unknown>>();
  const skipValidatedMapIds = new Set<string>();
  const baselineTilesets = unchangedBaseline?.tilesets as Record<string, unknown> | undefined;
  const baselineMaps = unchangedBaseline?.maps as Record<string, unknown> | undefined;
  const noRemovedBaselineMaps = Boolean(
    unchangedBaseline
    && baselineMaps
    && Object.keys(baselineMaps).every((id) => {
      const baseMap = baselineMaps[id] as { width?: unknown; height?: unknown } | undefined;
      const curMap = project.maps[id];
      return Boolean(curMap && (!baseMap || (curMap.width === baseMap.width && curMap.height === baseMap.height)));
    })
    && (project.commonEvents === unchangedBaseline.commonEvents
      || jsonEqual(project.commonEvents, unchangedBaseline.commonEvents)),
  );
  let reusedDatabase: Record<string, unknown> | null = null;
  let reusedAssets: Record<string, unknown> | null = null;
  let reusedBattleAnimations: unknown[] | null = null;
  let reusedResourceProfiles: unknown[] | null = null;
  const parts: string[] = [];
  for (const key of Object.keys(view)) {
    const value = view[key];
    let piece: string | undefined;
    if (key === "resourceProfiles" && Array.isArray(value) && unchangedBaseline && value === (unchangedBaseline.resourceProfiles as unknown) && value.length > 0) {
      // resourceProfiles is read-only during deserialize/validateResourceProfiles/collectResourceIds.
      reusedResourceProfiles = value;
      piece = "[]";
    } else if (key === "database" && isPlainRecord(value) && unchangedBaseline) {
      const curTypeChart = project.system?.typeChart?.types;
      const baseTypeChart = unchangedBaseline.system?.typeChart?.types;
      const sameTypeChart = curTypeChart === baseTypeChart || jsonEqual(curTypeChart, baseTypeChart);
      if (noRemovedBaselineMaps && sameTypeChart && value === (unchangedBaseline.database as unknown)) {
        reusedDatabase = { ...value };
        piece = "{}";
      } else {
        const animations = value.battleAnimations;
        const baselineAnimations = (unchangedBaseline.database as unknown as Record<string, unknown> | undefined)?.battleAnimations;
        if (Array.isArray(animations) && animations === baselineAnimations && animations.length > 0) {
          // battleAnimations is read-only during deserialize/validateProjectReferences and accounts for
          // ~90% of database JSON size. Keep all other database tables on the full roundtrip path.
          reusedBattleAnimations = animations;
          piece = JSON.stringify({ ...value, battleAnimations: [] });
        } else {
          piece = JSON.stringify(value);
        }
      }
    } else if (key === "maps" && isPlainRecord(value) && noRemovedBaselineMaps && baselineMaps) {
      const mapParts: string[] = [];
      for (const mapId of Object.keys(value)) {
        const mapEntry = value[mapId];
        if (isPlainRecord(mapEntry) && mapEntry === baselineMaps[mapId]) {
          reusedMaps.set(mapId, { ...mapEntry });
          skipValidatedMapIds.add(mapId);
          mapParts.push(`${JSON.stringify(mapId)}:null`);
          continue;
        }
        const text = JSON.stringify(mapEntry);
        if (text !== undefined) mapParts.push(`${JSON.stringify(mapId)}:${text}`);
      }
      piece = `{${mapParts.join(",")}}`;
    } else if (key === "tilesets" && isPlainRecord(value)) {
      const referencedTilesetIds = new Set<string>();
      for (const map of Object.values(project.maps)) {
        if (map?.tilesetId) referencedTilesetIds.add(map.tilesetId);
      }
      const tilesetParts: string[] = [];
      for (const id of Object.keys(value)) {
        if (pendingDefaultTilesetBuilder(project.tilesets, id) && !referencedTilesetIds.has(id)) continue;
        const entry = value[id];
        const full = (project.tilesets as Record<string, unknown>)[id];
        const candidate = isBundledTilesetDiffView(entry) && isPlainRecord(full) && !Object.hasOwn(full, "terrainTemplates")
          ? full
          : entry;
        const eligible = isPlainRecord(candidate)
          && !Object.hasOwn(candidate, "terrainTemplates")
          && !isPendingLazyTileset(candidate)
          && !isBundledTilesetDiffView(candidate);
        const alreadyVerified = eligible
          && (roundtripPassed.has(candidate) || (isPlainRecord(full) && roundtripPassed.has(full)) || isFreshBundledTileset(full));
        const unchangedFromBaseline = !alreadyVerified && eligible
          && baselineTilesets !== undefined
          && isPlainRecord(full)
          && baselineTilesets[id] === full
          && isStoreOwnedEntry(full);
        if (alreadyVerified || unchangedFromBaseline) {
          if (unchangedFromBaseline) baselineSkipped.add(id);
          const source = isPlainRecord(full) ? full : candidate;
          const shallow: Record<string, unknown> = { ...source };
          delete shallow[REFERENCE_OWNER_MARKER];
          if (Array.isArray(shallow.palettePresets)) {
            shallow.palettePresets = (shallow.palettePresets as unknown[]).map((p) => (isPlainRecord(p) ? { ...p } : p));
          }
          reusable.set(id, shallow);
          skipValidatedTilesetIds.add(id);
          tilesetParts.push(`${JSON.stringify(id)}:null`);
          continue;
        }
        const text = roundtripTilesetPiece(candidate);
        if (text !== undefined) tilesetParts.push(`${JSON.stringify(id)}:${text}`);
      }
      piece = `{${tilesetParts.join(",")}}`;
    } else if (key === "assets" && isPlainRecord(value)) {
      if (unchangedBaseline && value === (unchangedBaseline.assets as unknown)) {
        reusedAssets = { ...value };
        piece = "{}";
      } else {
        const inner: string[] = [];
        for (const assetKey of Object.keys(value)) {
          const uploaded = value[assetKey];
          const assetPiece = assetKey === "uploaded" && isPlainRecord(uploaded)
            ? `{${Object.keys(uploaded).flatMap((id) => {
              const entry = uploaded[id] as Record<string, unknown>;
              const text = isPlainRecord(entry) && roundtripPassed.has(entry)
                ? JSON.stringify({ id: entry.id, kind: entry.kind, name: entry.name, meta: entry.meta, ref: entry.ref })
                : pieceOf(entry);
              return text === undefined ? [] : [`${JSON.stringify(id)}:${text}`];
            }).join(",")}}`
            : JSON.stringify(uploaded);
          if (assetPiece !== undefined) inner.push(`${JSON.stringify(assetKey)}:${assetPiece}`);
        }
        piece = `{${inner.join(",")}}`;
      }
    } else piece = JSON.stringify(value);
    if (piece !== undefined) parts.push(`${JSON.stringify(key)}:${piece}`);
  }
  const raw = `{${parts.join(",")}}`;
  const parsed = JSON.parse(raw) as Record<string, unknown>;
  if (reusedResourceProfiles) {
    parsed.resourceProfiles = reusedResourceProfiles;
  }
  if (reusedDatabase) {
    parsed.database = reusedDatabase;
  } else if (reusedBattleAnimations && isPlainRecord(parsed.database)) {
    (parsed.database as Record<string, unknown>).battleAnimations = reusedBattleAnimations;
  }
  if (reusedAssets) {
    parsed.assets = reusedAssets;
  }
  if (reusedMaps.size > 0 && isPlainRecord(parsed.maps)) {
    const parsedMaps = parsed.maps as Record<string, unknown>;
    for (const [mapId, shallow] of reusedMaps) parsedMaps[mapId] = shallow;
  }
  if (reusable.size > 0 && isPlainRecord(parsed.tilesets)) {
    const parsedTilesets = parsed.tilesets as Record<string, unknown>;
    for (const [id, shallow] of reusable) parsedTilesets[id] = shallow;
  }
  deserializeParsed(parsed, {
    skipValidatedTilesetIds,
    ...(reusedDatabase ? { skipValidatedDatabase: true } : {}),
    ...(reusedAssets ? { skipValidatedAssets: true } : {}),
    ...(skipValidatedMapIds.size > 0 ? { skipValidatedMapIds } : {}),
  });
  return baselineSkipped;
}
