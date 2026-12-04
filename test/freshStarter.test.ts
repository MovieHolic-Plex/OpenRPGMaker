// 빈 새 프로젝트를 구운 «정규화한 새 번들 타일셋»에서 지연으로 만든다(src/project/defaults/freshStarter.ts).
import { describe, expect, it } from "vitest";
import { createStarterBlankProject } from "@/project/defaults";
import { createFreshStarterBlankProject } from "@/project/defaults/freshStarter";
import { ensureBundledResourceProfiles, ensureBundledTilesets, removeLegacySpriteReferences } from "@/project/defaults/defaultAssets";
import { reshapeJpCityMapBorders } from "@/project/defaults/jpCityEdgeMigration";
import { repairInteriorTransparentPropLayers } from "@/project/defaults/interiorTransparentPropLayerRepair";
import { ensureSharedTileReferences } from "@/project/sharedTileReferences";
import { externalizeBundledReferenceImages } from "@/project/bundledReferenceImages";
import { deserialize, serialize } from "@/project/io";
import { withLazyBundledTilesets } from "@/project/bundledTilesetDiff";
import { isFreshBundledTileset, isPendingLazyTileset } from "@/project/bundledTilesetLazy";
import { cloneProjectSharingReferenceDocuments } from "@/project/projectClone";
import { untouchedFreshBundledTilesetIds } from "@/project/defaults/freshBundledViewsHost";

describe("구운 새 번들 타일셋으로 짓는 빈 프로젝트", () => {
  it("모든 번들 타일셋이 지연으로 태어나고, 정규화기·복제·저장은 되돌리지 않으며, 저장본에는 차이만 싣는다", async () => {
    const project = await createFreshStarterBlankProject();
    const ids = Object.keys(project.tilesets);
    expect(ids).toEqual(Object.keys(createStarterBlankProject().tilesets));
    for (const id of ids) {
      expect(isFreshBundledTileset(project.tilesets[id])).toBe(true);
      expect(isPendingLazyTileset(project.tilesets[id])).toBe(true);
    }
    // store.normalizeCurrentProject 가 타일셋을 읽는 정규화기들.
    ensureBundledTilesets(project);
    reshapeJpCityMapBorders(project);
    ensureSharedTileReferences(project);
    externalizeBundledReferenceImages(project);
    repairInteriorTransparentPropLayers(project);
    removeLegacySpriteReferences(project);
    ensureBundledResourceProfiles(project);
    cloneProjectSharingReferenceDocuments(project);
    const wire = serialize(project);
    for (const id of ids) expect(isPendingLazyTileset(project.tilesets[id])).toBe(true);
    expect(wire.length).toBeLessThan(5_000_000);
    const tilesets = (JSON.parse(wire) as { tilesets: Record<string, object> }).tilesets;
    for (const id of ids) expect(Object.hasOwn(tilesets[id]!, "bundledTilesetDiff")).toBe(true);
  }, 300_000);

  it("되돌린 값은 정규화한 새 타일셋과 같고 정규화기가 더 바꿀 것이 없다(구운 표가 낡지 않았다)", async () => {
    const fresh = await createFreshStarterBlankProject();
    // 읽기는 지연 항목을 되돌린다 — 평범한 객체 사본은 «새 항목» 표지가 없어 정규화기가 끝까지 본다.
    const materialized = JSON.parse(JSON.stringify(fresh.tilesets)) as typeof fresh.tilesets;
    const plain = { tilesets: materialized, maps: fresh.maps };
    const before = JSON.stringify(materialized);
    ensureBundledTilesets(plain);
    removeLegacySpriteReferences(plain);
    expect(JSON.stringify(plain.tilesets)).toBe(before);

    const eager = createStarterBlankProject();
    ensureBundledTilesets(eager);
    expect(JSON.stringify(materialized)).toBe(JSON.stringify(eager.tilesets));
  }, 300_000);

  it("저장본을 다시 읽으면 같은 값이다", async () => {
    const fresh = await createFreshStarterBlankProject();
    const reloaded = deserialize(serialize(fresh));
    expect(JSON.stringify(reloaded.tilesets)).toBe(JSON.stringify(fresh.tilesets));
  }, 300_000);

  it("호스트 저장 검사는 구운 보기와 같은 항목만 건너뛴다 — 저자가 고친 항목은 되돌려 검사한다", async () => {
    const fresh = await createFreshStarterBlankProject();
    const ids = Object.keys(fresh.tilesets);
    expect([...untouchedFreshBundledTilesetIds(JSON.parse(serialize(fresh)))].sort()).toEqual([...ids].sort());
    const edited = fresh.tilesets.sf_station!;
    fresh.tilesets.sf_station = { ...edited, name: "고친 이름" };
    const untouched = untouchedFreshBundledTilesetIds(JSON.parse(serialize(fresh)));
    expect(untouched.has("sf_station")).toBe(false);
    expect(untouched.size).toBe(ids.length - 1);
  }, 300_000);
  it("지연 새 타일셋에 look 등 새 필드를 추가하거나 값을 바꾸면 새 항목 표지를 풀고 저장·기준본 비교에 반영한다", async () => {
    const fresh = await createFreshStarterBlankProject();
    const baseline = cloneProjectSharingReferenceDocuments(fresh);
    expect(Object.is(baseline.tilesets.beodeul_city, fresh.tilesets.beodeul_city)).toBe(false);
    expect(isPendingLazyTileset(fresh.tilesets.beodeul_city)).toBe(true);
    expect(isPendingLazyTileset(baseline.tilesets.beodeul_city)).toBe(true);

    const look = { textureKey: "tex_beodeul_looks", surface: "mosswood", water: "jade", waterKey: "tex_beodeul_water" };
    fresh.tilesets.beodeul_city!.look = look;
    fresh.tilesets.sf_station!.name = "고친 이름";

    expect(isFreshBundledTileset(fresh.tilesets.sf_station)).toBe(false);
    expect(baseline.tilesets.beodeul_city?.look).toBeUndefined();
    expect(baseline.tilesets.sf_station?.name).not.toBe("고친 이름");

    const reloaded = withLazyBundledTilesets(new Set(["beodeul_city", "sf_station"]), () => deserialize(serialize(fresh)));
    expect(isFreshBundledTileset(fresh.tilesets.beodeul_city)).toBe(false);
    expect(reloaded.tilesets.beodeul_city?.look).toEqual(look);
    expect(reloaded.tilesets.sf_station?.name).toBe("고친 이름");
  }, 60_000);
});
