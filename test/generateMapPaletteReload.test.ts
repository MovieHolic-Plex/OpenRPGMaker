import { afterEach, describe, expect, it, vi } from "vitest";
import { sha256HexText } from "@/util/sha256";
import type { ElectronBridgeSession, SharedWire } from "./support/electronBridgeSession";

// 저장소만 바꿔 끼운다. 와이어 직렬화·store 로드 정규화·변이 추적·영수증·generate_map 은 전부 실제 코드다.
let session: ElectronBridgeSession | null = null;
const wire: SharedWire = { current: null };

// 앱 모듈은 파일 머리에서 import 하지 않고 스토어를 새로 열 때 그 그래프에서 함께 가져온다. 머리에서 import 하면 그 그래프
// (번들 타일셋 정의 포함, 약 1.2GB)가 파일 내내 스토어 그래프 옆에 따로 살아, 스토어를 다시 열 때 워커 힙을 넘겼다
// (#5984 — GC 뒤 단계별 실측, ci-vitest-files 49314981281: 빈 프로젝트 1.9GB → 첫 load 4.1GB → 둘째 load 도중 FATAL).
async function freshGraph(serializedProject?: () => Promise<string>) {
  // 앞 세션을 먼저 내리고 레지스트리를 비운다 — 레지스트리가 앞 스토어(모듈 그래프 한 벌)를 붙잡고 있다.
  session?.dispose();
  session = null;
  vi.resetModules();
  if (serializedProject) wire.current = await serializedProject();
  // 편집기 모듈은 세션이 window 스텁(localStorage 없음)을 심기 전에 불러온다 — 모듈 초기화가 window 가 있으면
  // localStorage 를 읽는다(databaseRecordViewSession). 예전 머리 import 도 window 가 없을 때 읽혔다.
  const modules = {
    io: await import("@/project/io"),
    projectClone: await import("@/project/projectClone"),
    runTool: (await import("@/editor/tools/toolRunner")).runTool,
    tileMetadata: await import("@/editor/runtimeTileMetadata"),
    passage: await import("@/project/tilesetPassage"),
  };
  const { installElectronBridgeSession } = await import("./support/electronBridgeSession");
  // 인스턴스를 새로 만들되 저장 위치는 공유한다 — 실제 브리지도 폴더의 파일이 정본이다.
  session = await installElectronBridgeSession({ projectDir: "/tmp/oprn-palette-reload", projectId: "generator-contract", wire });
  return { ...modules, store: (await import("@/project/store")).store };
}

// 마지막 스토어 그래프를 케이스 끝에 놓아 준다 — 안 그러면 다음 케이스가 그 위에서 시작했다(GC 뒤 둘째 케이스 시작 4.1GB).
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
      // 저장까지를 한 함수에 둔다 — 첫 스토어·편집 사본이 그 함수의 지역 변수로만 살아 새 스토어를 열기 전에 풀려난다.
      // 기대값은 객체 대신 직렬화 문자열로 넘기고 새 그래프에서 푼다(값은 같은 deserialize(serialize(ctx.project))).
      const { identity, expectedText } = await editAndSave(mode);
      const { store: fresh, io } = await freshGraph();
      await fresh.load();
      const expected = io.deserialize(expectedText);
      expect(fresh.getCurrent().maps.map_cellar).toEqual(expected.maps.map_cellar);
      expect(fresh.getCurrent().tilesets).toEqual(expected.tilesets);
      expect(await sha256HexText(io.serializeForComparison(fresh.getCurrent()))).toBe(identity);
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

async function editAndSave(mode: string): Promise<{ identity: string; expectedText: string }> {
  const { store, io, projectClone, runTool, tileMetadata, passage } = await freshGraph(async () => {
    const { createSharedTilesetBlankProject } = await import("./support/sharedBlankProject");
    return (await import("@/project/io")).serialize(createSharedTilesetBlankProject());
  });
  await store.load();
  await store.flush();
  // 문서 전체를 structuredClone 하지 않는다 — 스토어 항목(번들 타일셋 정의)은 공유하는 복제를 쓰고, 이 시험이 제자리에서
  // 고치는 wilds 정의만 따로 깊은 복사한다.
  const ctx = { project: projectClone.cloneProjectSharingStoreOwnedEntries(store.getCurrent()) };
  ctx.project.tilesets = { ...ctx.project.tilesets, scarloxy_chipset_wilds: structuredClone(ctx.project.tilesets.scarloxy_chipset_wilds!) };
  // 2026-10-07 정리 뒤 generate_map 프로필은 Scarloxy 셋만 남았다(mapGenerationProfiles.ts). 옛 합본 마을 자리는
  // wilds(동굴=wilds 배치)가, native-upper 는 grassland(장애물 48 이 upper 고체)가 맡는다. 385 는 두 프로필 모두 쓰지 않는 칸이다.
  const ts = ctx.project.tilesets.scarloxy_chipset_wilds!;
  if (mode === "authored-lower" || mode === "authored-upper") {
    const lower = mode === "authored-lower";
    tileMetadata.setTileLayerOverride(ts, 385, lower ? "lower" : "upper");
    ts.passability[385] = lower ? passage.passableFlag() : passage.blockedFlag();
    tileMetadata.markUserTileRuntimeMetadata(ts, 385, { passage: lower ? "passable" : "solid" });
  }
  const rulesBefore = structuredClone(ctx.project.tilesets);
  const result = runTool(ctx, "generate_map", {
    name: "지하실", theme: "cave", id: "map_cellar", entrance: { y: 8, x: 1 },
    pois: [{ x: 9, y: 2 }], border: "wall", height: 10, width: 12,
    ...(mode === "native-upper" ? { tilesetId: "scarloxy_chipset_grassland" } : { tilesetId: "scarloxy_chipset_wilds" }),
  });
  expect(result.ok, result.summary).toBe(true);
  expect(ctx.project.tilesets).toEqual(rulesBefore);
  store.replace(ctx.project);
  const identity = await sha256HexText(io.serializeForComparison(store.getCurrent()));
  const saved = await store.flush();
  expect(saved.kind).toBe("saved");
  if (saved.kind !== "saved") throw new Error("save failed");
  // 영수증의 contentIdentity 는 요약 트리 해시(persistedContentIdentity = jsonContentDigest)라 큰 문서에서는
  // sha256(serializeForComparison) 과 다른 값이다 — 같은 함수로 대조하는 제품 증명 경로로 확인한다.
  // 위 identity 는 아래에서 새 스토어로 다시 연 문서와 비교해 «저장 전 문서 = 다시 읽은 문서» 를 잇는다.
  expect(saved.receipt).toBeDefined();
  expect((await store.verifyPersistedRevision(saved.receipt!)).kind).toBe("verified");
  return { identity, expectedText: io.serialize(ctx.project) };
}
