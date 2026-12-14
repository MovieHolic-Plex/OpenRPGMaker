import { afterEach, describe, expect, it, vi } from "vitest";
import { createSharedTilesetBlankProject as createBlankProject } from "./support/sharedBlankProject";
import { deserialize, serialize, serializeForComparison } from "@/project/io";
import { runTool } from "@/editor/tools/toolRunner";
import { markUserTileRuntimeMetadata, setTileLayerOverride } from "@/editor/runtimeTileMetadata";
import { passableFlag, blockedFlag } from "@/project/tilesetPassage";
import { sha256HexText } from "@/util/sha256";
import { cloneProjectSharingStoreOwnedEntries } from "@/project/projectClone";
import type { Project } from "@/project/types";
import type { ElectronBridgeSession, SharedWire } from "./support/electronBridgeSession";

// 저장소만 바꿔 끼운다. 와이어 직렬화·store 로드 정규화·변이 추적·영수증·generate_map 은 전부 실제 코드다.
let session: ElectronBridgeSession | null = null;
const wire: SharedWire = { current: null };

async function freshStore() {
  // 앞 세션을 먼저 내린다 — 덮어쓰기만 하면 그 브리지가 들고 있던 저장소·직렬화 문서가 살아 남는다.
  session?.dispose();
  session = null;
  vi.resetModules();
  const { installElectronBridgeSession } = await import("./support/electronBridgeSession");
  // 인스턴스를 새로 만들되 저장 위치는 공유한다 — 실제 브리지도 폴더의 파일이 정본이다.
  session = await installElectronBridgeSession({ projectDir: "/tmp/oprn-palette-reload", projectId: "generator-contract", wire });
  return (await import("@/project/store")).store;
}

// 모듈 레지스트리가 마지막 스토어(모듈 그래프 한 벌, 약 2.2GB)를 다음 resetModules 까지 붙잡는다 — 케이스가 끝날 때 놓아 준다.
// 안 그러면 다음 케이스가 그 위에서 시작해 워커 힙을 넘겼다(GC 뒤 실측: 둘째 케이스 시작 4.1GB → FATAL, #5984, ci-vitest-files 49314981281).
afterEach(() => {
  vi.clearAllTimers();
  session?.dispose();
  session = null;
  vi.resetModules();
  vi.unstubAllEnvs();
  vi.unstubAllGlobals();
  vi.useRealTimers();
});

describe("generator real store palette identity", () => {
  it.each(["captured", "authored-lower", "authored-upper", "native-upper"])(
    "%s -> real save receipt -> fresh load has identical rules and no migration", async mode => {
      // Prevent unrelated debounce autosaves; every operation is explicitly awaited.
      vi.useFakeTimers();
      // 저장까지를 한 함수에 둔다. 첫 스토어(모듈 그래프 한 벌)·편집 사본이 이 함수의 지역 변수로만 살아,
      // 새 스토어를 열기 전에 풀려난다. 시험 함수에 그대로 두면 두 벌이 함께 살아 워커 힙을 넘겼다 — 단계별 실측:
      // 빈 프로젝트 2.1GB → 첫 load 4.4GB → 저장·검증 5.7GB → 둘째 load 에서 FATAL(#5984, ci-vitest-files 49310658837).
      const { identity, expected } = await editAndSave(mode);
      const fresh = await freshStore();
      await fresh.load();
      expect(fresh.getCurrent().maps.map_cellar).toEqual(expected.maps.map_cellar);
      expect(fresh.getCurrent().tilesets).toEqual(expected.tilesets);
      expect(await sha256HexText(serializeForComparison(fresh.getCurrent()))).toBe(identity);
      expect(fresh.hasUnsavedChanges()).toBe(false);
      expect(fresh.getAutoSaveState().kind).toBe("idle");
      const writes = session?.calls.save ?? 0;
      await fresh.flush();
      expect(session?.calls.save ?? 0).toBe(writes);
    },
    // 2026-10-07 정리 뒤 새 프로젝트는 번들 타일셋 40여 개(beodeul_city 23,936칸 등)를 들고 태어난다. 이 시험은 모듈을 두 번
    // 새로 읽고(vi.resetModules) 프로젝트 전체를 여러 번 직렬화·비교한다 — CI 1워커에서 저장 확인까지만 약 23s 였다(run 40203401869).
    120_000,
  );
});

async function editAndSave(mode: string): Promise<{ identity: string; expected: Project }> {
  wire.current = serialize(createBlankProject());
  const store = await freshStore();
  await store.load();
  await store.flush();
  // 문서 전체를 structuredClone 하지 않는다 — 스토어 항목(번들 타일셋 정의)은 공유하는 복제를 쓰고, 이 시험이 제자리에서
  // 고치는 wilds 정의만 따로 깊은 복사한다(#5984).
  const ctx = { project: cloneProjectSharingStoreOwnedEntries(store.getCurrent()) };
  ctx.project.tilesets = { ...ctx.project.tilesets, scarloxy_chipset_wilds: structuredClone(ctx.project.tilesets.scarloxy_chipset_wilds!) };
  // 2026-10-07 정리 뒤 generate_map 프로필은 Scarloxy 셋만 남았다(mapGenerationProfiles.ts). 옛 합본 마을 자리는
  // wilds(동굴=wilds 배치)가, native-upper 는 grassland(장애물 48 이 upper 고체)가 맡는다. 385 는 두 프로필 모두 쓰지 않는 칸이다.
  const ts = ctx.project.tilesets.scarloxy_chipset_wilds!;
  if (mode === "authored-lower" || mode === "authored-upper") {
    const lower = mode === "authored-lower";
    setTileLayerOverride(ts, 385, lower ? "lower" : "upper");
    ts.passability[385] = lower ? passableFlag() : blockedFlag();
    markUserTileRuntimeMetadata(ts, 385, { passage: lower ? "passable" : "solid" });
  }
  // 규칙 불변: generate_map 이 쓰는 타일셋은 깊게 비교하고, 나머지는 같은 정의 객체가 그대로 있는지(키·동일성) 본다.
  const usedTilesetId = mode === "native-upper" ? "scarloxy_chipset_grassland" : "scarloxy_chipset_wilds";
  const tilesetsBefore = { ...ctx.project.tilesets };
  const usedBefore = structuredClone(ctx.project.tilesets[usedTilesetId]!);
  const result = runTool(ctx, "generate_map", {
    name: "지하실", theme: "cave", id: "map_cellar", entrance: { y: 8, x: 1 },
    pois: [{ x: 9, y: 2 }], border: "wall", height: 10, width: 12, tilesetId: usedTilesetId,
  });
  expect(result.ok, result.summary).toBe(true);
  expect(ctx.project.tilesets[usedTilesetId]).toEqual(usedBefore);
  expect(Object.keys(ctx.project.tilesets)).toEqual(Object.keys(tilesetsBefore));
  for (const [id, before] of Object.entries(tilesetsBefore)) if (id !== usedTilesetId) expect(ctx.project.tilesets[id], id).toBe(before);
  store.replace(ctx.project);
  const identity = await sha256HexText(serializeForComparison(store.getCurrent()));
  const saved = await store.flush();
  expect(saved.kind).toBe("saved");
  if (saved.kind !== "saved") throw new Error("save failed");
  // 영수증의 contentIdentity 는 요약 트리 해시(persistedContentIdentity = jsonContentDigest)라 큰 문서에서는
  // sha256(serializeForComparison) 과 다른 값이다 — 같은 함수로 대조하는 제품 증명 경로로 확인한다.
  // 위 identity 는 아래에서 새 스토어로 다시 연 문서와 비교해 «저장 전 문서 = 다시 읽은 문서» 를 잇는다.
  expect(saved.receipt).toBeDefined();
  expect((await store.verifyPersistedRevision(saved.receipt!)).kind).toBe("verified");
  // 새 스토어가 다시 읽어야 할 값 — 예전엔 단언마다 deserialize(serialize(ctx.project)) 를 두 번 만들었다.
  return { identity, expected: deserialize(serialize(ctx.project)) };
}
