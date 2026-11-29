import { existsSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { createBlankProject } from "@/project/defaults/blankProject";
import { isPassable } from "@/project/collision";
import { resolveMapBgm } from "@/project/mapMusic";
import { exceedsMapDimensionLimit } from "@/project/mapSizeLimits";
import { isWorldPaceMap } from "@/project/worldMapPace";
import { runTool } from "@/editor/tools/toolRunner";
import { v2ToolPool } from "@/ai/v2/request/toolGroups";
import { classifyRequest } from "@/ai/v2/request/intent";
import { buildV2SystemPrompt } from "@/ai/v2/prompt/systemPrompt";
import { WORLDMAP_BGM_ASSETS } from "@/assets/worldmapBgmAssets";
import type { GameEvent } from "@/project/types";

function transfer(event: GameEvent): { mapId: string; x: number; y: number; direction?: string } {
  const command = event.pages?.[0]?.commands[0] as { kind?: string; mapId?: string; x?: number; y?: number; direction?: string };
  if (command?.kind !== "transfer" || !command.mapId) throw new Error("transfer missing");
  return { mapId: command.mapId, x: command.x ?? -1, y: command.y ?? -1, direction: command.direction };
}

describe("authorWorldMap", () => {
  it("조수 지시문에는 지역 이동 개념이 요청과 상관없이 있고, 키트 도구는 풀에 없다", () => {
    const blank = createBlankProject();
    const unrelated = buildV2SystemPrompt(blank, undefined, "상자를 하나 놓아 줘").join("\n");
    const asked = buildV2SystemPrompt(blank, undefined, "지역 이동 월드맵을 만들어라").join("\n");
    expect(unrelated).toContain("[World map]");
    expect(unrelated).toContain("two-way transfer");
    expect(asked).toContain("author_world_map");
    const intent = classifyRequest("월드맵을 만들어라", blank);
    expect(intent.scope).toBe("place");
    expect(v2ToolPool()).toContain("author_world_map");
    expect(v2ToolPool()).not.toContain("edit_world_terrain");
    expect(v2ToolPool()).not.toContain("link_world_entrance");
  });

  it("64×48 은 크기 가드에 안 걸리고, 준비 안 된 키트 도구만 거절된다", () => {
    expect(exceedsMapDimensionLimit(64, 48)).toBe(false);
    expect(isWorldPaceMap({ worldmapSource: { theme: "fantasy" } })).toBe(true);
    expect(isWorldPaceMap({ mapRole: "town" })).toBe(false);
    const refused = runTool({ project: createBlankProject(), assistantRun: true }, "edit_world_terrain", { ops: [] });
    expect(refused.ok).toBe(false);
    expect(refused.summary).toContain("월드맵 빌드가 실행되지 않았다");
  });

  it("조수 실행기로 월드맵을 지으면 마을·던전 왕복 이동이 통행 칸에 남는다", () => {
    const project = createBlankProject();
    const result = runTool({ project, assistantRun: true, currentMapId: project.startMapId }, "author_world_map", { name: "시험 세계", seed: 11 });
    expect(result.ok).toBe(true);
    const world = Object.values(project.maps).find((map) => map.mapRole === "world")!;
    const town = Object.values(project.maps).find((map) => map.name === "바람마을")!;
    const dungeon = Object.values(project.maps).find((map) => map.name === "바위굴")!;
    expect(world.width).toBe(64);
    expect(world.height).toBe(48);
    expect(resolveMapBgm(project, world.id)).toMatchObject({ resourceId: "oprn-bgm-world-field" });
    expect(resolveMapBgm(project, town.id)).toMatchObject({ resourceId: "oprn-bgm-world-home" });
    for (const event of [...world.events, ...town.events, ...dungeon.events]) {
      const to = transfer(event);
      const dest = project.maps[to.mapId]!;
      expect(isPassable(project, dest, to.x, to.y)).toBe(true);
      expect(to.direction === "up" || to.direction === "down").toBe(true);
    }
    const intoTown = transfer(world.events[0]!).mapId;
    expect(intoTown).toBe(town.id);
    expect(transfer(town.events[0]!).mapId).toBe(world.id);
    expect(transfer(world.events[1]!).mapId).toBe(dungeon.id);
    expect(transfer(dungeon.events[0]!).mapId).toBe(world.id);
  });

  it("월드맵 곡 파일이 레포에 있다", () => {
    expect(WORLDMAP_BGM_ASSETS.length).toBeGreaterThanOrEqual(12);
    for (const asset of WORLDMAP_BGM_ASSETS) expect(existsSync(`public/${asset.path}`)).toBe(true);
  });
});
