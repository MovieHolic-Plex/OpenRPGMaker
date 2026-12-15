// 조수 «보내기» 순간 멈춤 회귀 방지(2026-11-30): 첫 전송이 타일셋·자산 전체를 한 덩어리로 요약·직렬화·해시하던 것을
// 조각으로 나눠 사이사이 양보한다. 결과(요약·해시)는 예전과 글자까지 같아야 한다.
import { createHash } from "node:crypto";
import { afterEach, describe, expect, it, vi } from "vitest";
import { sha256HexPiecesSliced } from "@/util/sha256";
import { assetsJsonPieces, sharedDictionaryJsonPieces, stringifyAssets, stringifySharedDictionary } from "@/project/io/sharedDictionaryJson";
import { forgetTrustedSharedEntries, jsonContentDigest, primeSharedEntryDigests, withTrustedSharedEntries } from "@/project/persistence/core/contentDigest";
import { planHeavyWire, resetHeavyWireForTests, tilesetsHeavyWireView } from "@/ai/piAgent/heavyWire";
import { createStarterBlankProject } from "@/project/defaults";

const sha = (text: string) => createHash("sha256").update(text).digest("hex");
/** 지연 번들 타일셋을 모두 깨운다 — 편집기에서 타일셋을 한 번씩 읽은 뒤의 상태(깨지 않은 자리는 구운 요약으로 O(1) 이라 미리 할 일이 없다). */
function materialized<T extends { tilesets: Record<string, unknown> }>(project: T): T {
  for (const id of Object.keys(project.tilesets)) void project.tilesets[id];
  return project;
}

afterEach(() => {
  vi.restoreAllMocks();
  forgetTrustedSharedEntries();
  resetHeavyWireForTests();
});

describe("sha256HexPiecesSliced", () => {
  it("조각을 이어 붙인 글의 sha256 과 같다 — 서로게이트 쌍이 조각 경계에서 갈려도", async () => {
    const cases: string[][] = [
      ["a😀b", "c"],
      ["x\ud83d", "\ude00y"],
      ["\ud83d"],
      ["", "é", "\ud83d", ""],
      ["z".repeat(200_000) + "\ud83d", "\ude00", "끝"],
    ];
    for (const pieces of cases) {
      const result = await sha256HexPiecesSliced(pieces, async () => {}, 0);
      expect(result.hex).toBe(sha(pieces.join("")));
      expect(result.length).toBe(pieces.join("").length);
    }
  });

  it("시간을 다 쓰면 조각 사이와 긴 조각 안에서 양보한다", async () => {
    let yields = 0;
    await sha256HexPiecesSliced(["a".repeat(300_000), "b", "c"], async () => { yields += 1; }, 0);
    expect(yields).toBeGreaterThanOrEqual(4);
  });
});

describe("공유 사전 JSON 조각", () => {
  it("이어 붙이면 stringifySharedDictionary·stringifyAssets 와 같다", () => {
    const project = createStarterBlankProject();
    expect([...sharedDictionaryJsonPieces(project.tilesets)].join("")).toBe(stringifySharedDictionary(project.tilesets));
    const assets = { ...project.assets, uploaded: { a: { id: "a", kind: "image", name: "그림", data: "q" } } };
    expect([...assetsJsonPieces(assets)].join("")).toBe(stringifyAssets(assets));
    for (const odd of [{ uploaded: null, extra: undefined }, { uploaded: [1, 2] }, {}]) {
      expect([...assetsJsonPieces(odd)].join("")).toBe(stringifyAssets(odd));
    }
    expect([...sharedDictionaryJsonPieces(null)].join("")).toBe(stringifySharedDictionary(null));
  });
});

describe("primeSharedEntryDigests", () => {
  it("미리 요약한 뒤의 문서 요약이 미리 하지 않은 같은 내용의 요약과 같다", async () => {
    const primed = materialized(createStarterBlankProject());
    const plain = materialized(createStarterBlankProject());
    await primeSharedEntryDigests(primed, async () => {});
    expect(withTrustedSharedEntries(() => jsonContentDigest(primed.tilesets))).toBe(jsonContentDigest(plain.tilesets));
    expect(withTrustedSharedEntries(() => jsonContentDigest(primed.assets))).toBe(jsonContentDigest(plain.assets));
  });

  it("항목 하나 안에서도(필드·배열 원소 사이) 양보한다 — 큰 타일셋 하나가 한 덩어리로 메인 스레드를 세우지 않게", async () => {
    const project = materialized(createStarterBlankProject());
    const entries = Object.keys(project.tilesets).length;
    // 부를 때마다 100ms 가 지난 것처럼 — 양보 지점마다 양보한다.
    let clock = 0;
    vi.spyOn(performance, "now").mockImplementation(() => (clock += 100));
    let yields = 0;
    await primeSharedEntryDigests(project, async () => { yields += 1; });
    expect(yields).toBeGreaterThan(entries * 3);
  });
});

describe("planHeavyWire", () => {
  it("첫 해시가 이벤트 루프에 양보한다(다른 작업이 끼어든다) — 해시는 글의 sha256 그대로", async () => {
    const project = createStarterBlankProject();
    let interleaved = false;
    const channel = new MessageChannel();
    channel.port1.onmessage = () => { interleaved = true; channel.port1.close(); };
    const planning = planHeavyWire({ project }).then((plan) => ({ plan, interleavedBeforeDone: interleaved }));
    channel.port2.postMessage(null);
    const { plan, interleavedBeforeDone } = await planning;
    expect(interleavedBeforeDone).toBe(true);
    expect(plan?.body.heavy?.tilesets).toBe(sha(JSON.stringify(tilesetsHeavyWireView(project.tilesets as unknown as Record<string, unknown>))));
  });
});
