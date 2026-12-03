// 번들 타일셋 정의의 내용 요약을 빌드 때 구워 두고, 프로젝트 항목이 그 정의와 JSON 값이 같으면 요약 기억에 심는다.
//
// 왜(2026-11-26 실측, #5188): 빈 새 프로젝트 77MiB 중 74MiB 가 번들 타일셋 정의 49개다. 조수 세션을 열면 적용 권위 요약
// (AuthoredProjectBaseline)이 이 항목들을 처음부터 훑어 첫 세션이 6.0s(그중 요약 5.0s) 걸렸다. 값 비교(jsonEqual)는 0.4s 다.
//
// 계약:
//  - 구운 값(bundledTilesetDigests.json)은 `jsonContentDigest(bundledTilesetById(id))` 와 같아야 한다 — test/bundledTilesetDigests.test.ts 가 지키고,
//    번들 정의가 바뀌면 `node_modules/.bin/vite-node --script scripts/content/bake-bundled-tileset-digests.mts` 로 다시 굽는다.
//  - 심는 것은 항목이 지금 번들 정의와 JSON 값이 같을 때뿐이다. 저자가 고친 항목, 구운 값이 없는 id, 칸 수가 다른 판, 정의를 아직 읽지 않은 경우는
//    심지 않고 예전처럼 계산한다. 심은 기억은 믿음(withTrustedSharedEntries) 안에서만 쓰인다(seedTrustedEntryDigest).
import BAKED from "@/assets/bundledTilesetDigests.json" with { type: "json" };
import { bundledTilesetDefinitionReady } from "@/project/defaults/defaultAssets";
import { cachedBundledTilesetComparisonBase } from "@/project/bundledTilesetDiff";
import { isFreshBundledTileset, isPendingLazyTileset } from "@/project/bundledTilesetLazy";
import { hasPendingDefaultTilesets, pendingDefaultTilesetBuilder } from "@/project/defaults/lazyDefaultTilesets";
import { isTrustedSharedEntry, seedTrustedEntryDigest } from "@/project/persistence/core/contentDigest";
import { jsonEqual } from "@/util/structuralJson";
import type { Project } from "@/project/types";

type Baked = { readonly digest: string; readonly count: number };
const baked = BAKED as unknown as Readonly<Record<string, Baked>>;
const checked = new WeakSet<object>();

/** 프로젝트의 번들 타일셋 항목 중 정의와 값이 같은 것에 구운 요약을 심는다. 한 항목은 한 번만 비교한다. */
export function seedBundledTilesetDigests(project: Pick<Project, "tilesets">): void {
  const tilesets = project.tilesets as Readonly<Record<string, unknown>> | undefined;
  if (!tilesets) return;
  const hasPending = hasPendingDefaultTilesets(tilesets);
  for (const id of Object.keys(tilesets)) {
    if (hasPending && pendingDefaultTilesetBuilder(tilesets, id)) continue;
    const entry = tilesets[id];
    const bake = baked[id];
    if (!bake || entry === null || typeof entry !== "object" || isPendingLazyTileset(entry) || checked.has(entry)) continue;
    // 이미 신뢰된 요약이 있는 항목(한가할 때 미리 요약한 것 등)은 심을 일이 없다 — 정의를 만들고 값을 비교하는 비용(항목당 수~수십 ms)을 치르지 않는다.
    if (isTrustedSharedEntry(entry)) continue;
    checked.add(entry);
    if ((entry as { count?: unknown }).count !== bake.count) continue;
    if (isFreshBundledTileset(entry)) {
      seedTrustedEntryDigest(entry, bake.digest);
      continue;
    }
    if (bundledTilesetDefinitionReady(id) === false) continue;
    const definition = cachedBundledTilesetComparisonBase(id);
    if (definition && (entry === definition || jsonEqual(entry, definition))) seedTrustedEntryDigest(entry, bake.digest);
  }
}

/** 프로젝트의 번들 타일셋 항목에 구운 요약을 시간 조각(12ms)으로 양보하며 심는다. 이미 신뢰된 항목·지연 항목은 건너뛴다. */
export async function seedBundledTilesetDigestsSliced(
  tilesets: Readonly<Record<string, unknown>> | undefined,
  yieldNow: () => Promise<void>,
  isStale: () => boolean = () => false,
): Promise<void> {
  if (!tilesets || isStale()) return;
  const hasPending = hasPendingDefaultTilesets(tilesets);
  const now = () => (typeof performance !== "undefined" ? performance.now() : Date.now());
  let sliceStart = now();
  for (const id of Object.keys(tilesets)) {
    if (isStale()) return;
    if (hasPending && pendingDefaultTilesetBuilder(tilesets, id)) continue;
    const entry = tilesets[id];
    if (!entry || typeof entry !== "object" || isPendingLazyTileset(entry)) continue;
    if (isTrustedSharedEntry(entry) || checked.has(entry) || !baked[id]) continue;
    seedBundledTilesetDigests({ tilesets: { [id]: entry } as Project["tilesets"] });
    if (now() - sliceStart >= 12) {
      await yieldNow();
      if (isStale()) return;
      sliceStart = now();
    }
  }
}

/** 시험·굽기용: 구운 표. */
export const bakedBundledTilesetDigests = baked;
