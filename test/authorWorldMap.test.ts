import { placeSpecCards } from "@/ai/v2/prompt/placeSpecs";
import { existsSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { createBlankProject } from "@/project/defaults/blankProject";
import { canMove, isPassable } from "@/project/collision";
import { isDoorArtCell } from "@/project/staging/doorCells";
import { newScenePolishIssues } from "@/project/lint/scenePolishLint";
import { resolveMapBgm } from "@/project/mapMusic";
import { exceedsMapDimensionLimit } from "@/project/mapSizeLimits";
import { isWorldPaceMap } from "@/project/worldMapPace";
import { runTool } from "@/editor/tools/toolRunner";
import { v2ToolPool } from "@/ai/v2/request/toolGroups";
import { classifyRequest } from "@/ai/v2/request/intent";
import { buildV2SystemPrompt } from "@/ai/v2/prompt/systemPrompt";
import { WORLDMAP_BGM_ASSETS } from "@/assets/worldmapBgmAssets";
import type { GameEvent } from "@/project/types";
import { declared } from "./support/declare";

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
    expect(unrelated).toContain("[World map] author_world_map");
    // 개념 전체는 요청 낱말로 싣지 않는다 — 월드맵이 있는 프로젝트이거나 모델이 read_specs world_map 으로 읽을 때만(게임 하나 지시문 상한 aiPfx10).
    expect(unrelated).not.toContain("Map hierarchy");
    expect(asked).not.toContain("Map hierarchy");
    expect(asked).toContain("read_specs");
    expect(placeSpecCards("world_map").join("\n")).toContain("two-way transfer");
    expect(asked).toContain("author_world_map");
    // 2026-11-30 §10 1번: 범위는 낱말이 아니라 선언으로 정한다 — 빈 프로젝트의 선언 전 차림은 첫 장소 짓기(§11), 선언하면 그 범위다.
    expect(classifyRequest("월드맵을 만들어라", blank)).toMatchObject({ scope: "edit", declared: false, editOnly: false });
    const intent = classifyRequest(declared("월드맵을 만들어라", { scope: "place" }), blank);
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

  it("조수 실행기로 월드맵을 지으면 마을·던전 왕복 이동이 입구 칸에 남는다", () => {
    const before = createBlankProject();
    const ctx = { project: before, assistantRun: true as const, currentMapId: before.startMapId };
    const result = runTool(ctx, "author_world_map", { name: "시험 세계", seed: 11 });
    expect(result.ok).toBe(true);
    const project = ctx.project;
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
    expect(isDoorArtCell(project, world, world.events[0]!.x, world.events[0]!.y)).toBe(true);
    expect(isDoorArtCell(project, world, world.events[1]!.x, world.events[1]!.y)).toBe(true);
    const sea = world.lowerTiles[0]!;
    const landShare = world.lowerTiles.filter((tile) => tile !== sea).length / world.lowerTiles.length;
    expect(landShare).toBeGreaterThan(0.28);
    expect(landShare).toBeLessThan(0.55);
    expect(Math.hypot(world.events[0]!.x - world.events[1]!.x, world.events[0]!.y - world.events[1]!.y)).toBeGreaterThan(8);
    const kindOf = (tile: number) => project.tilesets[world.tilesetId]?.tileMeta?.[tile]?.tags?.[1];
    const landCount = world.lowerTiles.filter((tile) => kindOf(tile) !== "sea").length;
    const forestCount = world.upperTiles.filter((tile) => kindOf(tile ?? -1) === "forest" || kindOf(tile ?? -1) === "snowforest").length;
    // 숲은 큰 덩이로 땅의 15~20%, 산은 몇 줄기 산맥으로 12~18% 남짓. 산이 미로처럼 지도를 덮지 않는다.
    expect(forestCount / landCount).toBeGreaterThan(0.12);
    expect(forestCount / landCount).toBeLessThan(0.23);
    const mountainCount = world.upperTiles.filter((tile) => kindOf(tile ?? -1) === "mountain" || kindOf(tile ?? -1) === "snowmountain").length;
    expect(mountainCount / landCount).toBeGreaterThan(0.08);
    expect(mountainCount / landCount).toBeLessThan(0.22);
    const reachable = (from: { x: number; y: number }, to: { x: number; y: number }) => {
      const pending = [from];
      const seen = new Set([`${from.x},${from.y}`]);
      while (pending.length) {
        const cell = pending.shift()!;
        if (cell.x === to.x && cell.y === to.y) return true;
        for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
          const next = { x: cell.x + dx, y: cell.y + dy };
          const key = `${next.x},${next.y}`;
          if (seen.has(key) || !canMove(project, world, cell.x, cell.y, next.x, next.y)) continue;
          seen.add(key);
          pending.push(next);
        }
      }
      return false;
    };
    const townApproach = { x: world.events[0]!.x, y: world.events[0]!.y + 1 };
    const caveApproach = { x: world.events[1]!.x, y: world.events[1]!.y + 1 };
    expect(reachable(townApproach, caveApproach)).toBe(true);
    expect(newScenePolishIssues(before, project).some((issue) => issue.code === "scene-transfer-off-door")).toBe(false);
    const coastCenter = project.tilesets[world.tilesetId]?.autotileGroups?.find((group) => group.id === "worldmap-brush-grass-sea")?.variantMap?.["15"];
    const landTiles = world.lowerTiles.filter((tile) => tile !== world.lowerTiles[0]);
    const dotted = landTiles.filter((tile) => tile === coastCenter).length;
    expect(dotted).toBeLessThan(landTiles.length * 0.05);
    // 강은 산기슭에서 물까지 이어지고, 눈·모래는 한 칸짜리 점이나 줄로 남지 않는다.
    const riverCells = world.lowerTiles.flatMap((tile, i) => kindOf(tile) === "river" ? [i] : []);
    expect(riverCells.length).toBeGreaterThanOrEqual(32);
    const groundOf = (i: number) => kindOf(world.lowerTiles[i]!);
    const lone = world.lowerTiles.some((tile, i) => {
      const kind = kindOf(tile);
      if (kind !== "snow" && kind !== "sand") return false;
      const x = i % world.width, y = Math.floor(i / world.width);
      return ([[1, 0], [-1, 0], [0, 1], [0, -1]] as const).every(([dx, dy]) => groundOf((y + dy) * world.width + x + dx) !== kind);
    });
    expect(lone).toBe(false);
  });

  it("월드맵 곡 파일이 레포에 있다", () => {
    expect(WORLDMAP_BGM_ASSETS.length).toBeGreaterThanOrEqual(12);
    for (const asset of WORLDMAP_BGM_ASSETS) expect(existsSync(`public/${asset.path}`)).toBe(true);
  });
});
