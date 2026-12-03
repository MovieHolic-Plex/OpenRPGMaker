// 조수가 월드맵을 짓는 도구. 요청 글의 낱말 목록으로 켜지 않는다 — 도구 목록에 항상 있고, 모델이 이름으로 부른다.
import { authorWorldMap } from "@/project/authorWorldMap";
import { ToolError, type ToolDefinition } from "./types";

export const AUTHOR_WORLD_MAP_TOOL: ToolDefinition = {
  name: "author_world_map",
  mode: "write",
  domains: ["world", "map"],
  description: "Build one overworld: ocean, continents, snow, desert, forests and mountains, plus a town entrance and a dungeon entrance (two-way transfers). Marks the map as a world map (half walk speed), plays a world-map BGM, and turns the minimap on. Does not need the external worldmap kit. Call this when the user wants a world map / overworld. name and seed are optional.",
  parameters: {
    type: "object",
    properties: {
      name: { type: "string", description: "World map name. Default 세계." },
      seed: { type: "integer", description: "Terrain seed. Omit to use the built-in seed." },
    },
    additionalProperties: false,
  },
  run(project, args) {
    const name = typeof args.name === "string" ? args.name : undefined;
    const seed = typeof args.seed === "number" && Number.isInteger(args.seed) ? args.seed : undefined;
    try {
      const made = authorWorldMap(project, { name, seed });
      return { summary: made.summary, data: made };
    } catch (error) {
      throw new ToolError(error instanceof Error ? error.message : String(error), { code: "world-map-failed" });
    }
  },
};
