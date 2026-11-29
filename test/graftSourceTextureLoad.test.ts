// 편집·플레이 씬은 맵이 쓰지 않는 이식 소스 칩셋을 싣지 않고(bundled.ts unusedGraftSourceTextureKeys),
// 이식 칸이 맵에 생기면 그 이식이 가리키는 소스만 선택적으로 싣는지 본다.
import { describe, expect, it, vi } from "vitest";
import { BUNDLED_EASYRPG_CHIPSET_ASSETS, BUNDLED_REFERENCE_CHIPSET_ASSETS, loadBundledAssets, mapNeedsUnloadedGraftSources, unloadedGraftSourcesForMap } from "@/assets/bundled";
import { mapSceneUrls } from "@/player/scenePreload";
import { activeTileGrafts } from "@/assets/tileGrafts";
import { chipsetLoadTextureKey } from "@/assets/chipsetTransparency";
import { createBlankProject } from "@/project/defaults";

function queuedKeys(project: ReturnType<typeof createBlankProject>): string[] {
  const keys: string[] = [];
  loadBundledAssets({ load: { image: (key: string) => { keys.push(key); }, on: vi.fn() } as never }, project);
  return keys;
}

describe("이식 소스 칩셋 지연 싣기", () => {
  const project = createBlankProject();
  const map = project.maps[project.startMapId]!;
  const tileset = project.tilesets[map.tilesetId]!;
  const grafts = activeTileGrafts(tileset);
  const bundledKeys = new Set([...BUNDLED_EASYRPG_CHIPSET_ASSETS, ...BUNDLED_REFERENCE_CHIPSET_ASSETS].map((asset) => asset.textureKey));
  const sources = [...new Set(grafts.map((graft) => graft.sourceChipset))]
    .filter((key) => key !== (tileset.image as { id?: string }).id && bundledKeys.has(key));

  it("시작 맵에 이식 칸이 없으면 이식 소스는 싣지 않고 바탕 시트는 싣는다", () => {
    expect(sources.length).toBeGreaterThan(0);
    const keys = queuedKeys(project);
    expect(keys).toContain(chipsetLoadTextureKey((tileset.image as { id: string }).id));
    expect(sources.filter((source) => keys.includes(chipsetLoadTextureKey(source)))).toEqual([]);
    expect(mapNeedsUnloadedGraftSources(map, tileset, () => false)).toBe(false);
  });

  it("맵에 이식 칸을 하나 두면 그 이식이 쓰는 소스만 싣고 쓰지 않는 나머지 소스는 건너뛴다", () => {
    const withGraft = structuredClone(project);
    const graftedMap = withGraft.maps[withGraft.startMapId]!;
    const usedGraft = grafts.find((graft) => sources.includes(graft.sourceChipset))!;
    graftedMap.lowerTiles[0] = usedGraft.targetTile;
    const keys = queuedKeys(withGraft);
    expect(keys).toContain(chipsetLoadTextureKey(usedGraft.sourceChipset));
    const loadedSources = sources.filter((source) => keys.includes(chipsetLoadTextureKey(source)));
    // 같은 타일셋에 1,000개 넘는 다른 이식 소스가 있어도 전부 끌고 오지 않는다(429 차단 방지).
    expect(loadedSources.length).toBeLessThan(sources.length);
    const graftedTileset = withGraft.tilesets[graftedMap.tilesetId]!;
    expect(mapNeedsUnloadedGraftSources(graftedMap, graftedTileset, () => false)).toBe(true);
    expect(mapNeedsUnloadedGraftSources(graftedMap, graftedTileset, (key) => key === usedGraft.sourceChipset)).toBe(false);
    // 편집 씬은 소스 키 단위로 싣기를 부탁한다 — 같은 타일셋에서 나중에 새 소스가 필요해져도 다시 부탁할 수 있게.
    expect(unloadedGraftSourcesForMap(graftedMap, graftedTileset, () => false)).toContain(usedGraft.sourceChipset);
    expect(unloadedGraftSourcesForMap(graftedMap, graftedTileset, (key) => key === usedGraft.sourceChipset)).not.toContain(usedGraft.sourceChipset);
    // scenePreload(mapSceneUrls) 도 쓰지 않는 버들항 기물 1,700+ PNG 를 프리로드 목록에 넣지 않아야 한다.
    const preloadUrls = [...mapSceneUrls(withGraft, withGraft.startMapId)];
    const objUrls = preloadUrls.filter((u) => u.includes("beodeul-objects/"));
    expect(objUrls.length).toBeLessThan(20);
  });
});
