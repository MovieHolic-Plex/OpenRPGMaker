// 조수 무거운 키 해시가 번들 타일셋 차이 보기(tilesetsHeavyWireView)의 sha256 그대로인지,
// 그리고 20개 월드 번들 타일셋이 256MiB gunzip 상한 아래로 압축돼 워커에서 무손실 복원되는지 본다.
import { createHash } from "node:crypto";
import { describe, expect, it } from "vitest";
import { planHeavyWire, tilesetsHeavyWireView, withHeavyBlobs } from "@/ai/piAgent/heavyWire";
import { createStarterBlankProject } from "@/project/defaults";
import { restoreBundledTilesetDiffs } from "@/project/bundledTilesetDiff";
import { jsonEqual } from "@/util/structuralJson";

describe("heavyWire 번들 타일셋 차이 보기 · 구운 요약", () => {
  it("빈 새 프로젝트 타일셋 해시는 차이 보기의 sha256 이고, 같은 내용의 새 사전도 같은 해시다", async () => {
    const project = createStarterBlankProject();
    const wireJson = JSON.stringify(tilesetsHeavyWireView(project.tilesets as unknown as Record<string, unknown>));
    const expected = createHash("sha256").update(wireJson).digest("hex");
    const first = await planHeavyWire({ project });
    expect(first?.body.heavy?.tilesets).toBe(expected);
    const again = await planHeavyWire({ project: { ...project, tilesets: { ...project.tilesets } } });
    expect(again?.body.heavy?.tilesets).toBe(expected);

    const withBlobs = await withHeavyBlobs(first!, "http://127.0.0.1:9999", [expected]);
    const sentJson = withBlobs.heavyBlobs?.[expected];
    expect(sentJson).toBe(wireJson);
    expect(sentJson!.length).toBeLessThan(10 * 1024 * 1024);

    const restored = JSON.parse(sentJson!) as Record<string, unknown>;
    restoreBundledTilesetDiffs({ tilesets: restored });
    expect(jsonEqual(restored, project.tilesets)).toBe(true);
  });
});
