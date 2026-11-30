import { paintForestRegion } from "@/editor/wfc/forestPaint";
import { paintWfcRegion } from "@/editor/wfc/paintRegion";
import type { WfcDensity } from "@/editor/wfc/props";
import type { WfcThemeId } from "@/editor/wfc/types";
import { ToolError, type ToolDefinition, type ToolExecResult } from "./types";

/**
 * One call fills a rectangle. place_props only scatters a counted handful of single tiles,
 * so a prompt like "숲" used to stop after a few trees.
 */
export const FILL_REGION_WFC_TOOL: ToolDefinition = {
  name: "fill_region_wfc",
  description:
    "선택 사각형 전체를 한 번에 채운다. 숲·마을·밭·연못 있는 숲은 이 도구 한 번이다. place_props 는 나무 몇 그루만 흩뿌리므로 그 요청에 쓰지 않는다. "
    + "theme: forest(숲·나무·수풀) | village(마을·골목·마당) | field(밭·논). "
    + "density: sparse | normal | dense(숲의 기본). pond:true 는 숲 한가운데 작은 연못. "
    + "x,y,width,height 는 맵 칸. 사용자가 드래그한 선택 영역이 있으면 그 사각형을 쓴다.",
  mode: "write",
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string" },
      x: { type: "integer" },
      y: { type: "integer" },
      width: { type: "integer" },
      height: { type: "integer" },
      theme: { type: "string", enum: ["forest", "village", "field"] },
      density: { type: "string", enum: ["sparse", "normal", "dense"] },
      pond: { type: "boolean" },
      seed: { type: "integer" },
    },
    required: ["mapId", "x", "y", "width", "height", "theme"],
  },
  run(draft, args): ToolExecResult {
    const mapId = typeof args.mapId === "string" ? args.mapId : "";
    const map = draft.maps[mapId];
    if (!map) throw new ToolError(`맵을 찾을 수 없습니다: ${mapId}`);
    const theme = args.theme;
    if (theme !== "forest" && theme !== "village" && theme !== "field") throw new ToolError("theme 은 forest, village, field 중 하나여야 합니다.");
    const x = intArg(args.x, "x");
    const y = intArg(args.y, "y");
    const width = intArg(args.width, "width");
    const height = intArg(args.height, "height");
    if (width < 1 || height < 1) throw new ToolError("width 와 height 는 1 이상이어야 합니다.");
    const density = args.density === "sparse" || args.density === "normal" || args.density === "dense" ? args.density : theme === "forest" ? "dense" : undefined;
    const tileset = draft.tilesets[map.tilesetId];
    if (!tileset) throw new ToolError("타일셋이 없습니다.");
    if (theme === "forest") {
      const forest = paintForestRegion(draft, map, tileset, {
        x, y, width, height, seed: typeof args.seed === "number" ? args.seed : 1,
        density: density ?? "dense", pond: args.pond === true,
      });
      return { summary: `${map.name} (${x},${y}) ${width}×${height} 숲 수관 ${forest.canopy}칸 — 가장자리 기물 ${forest.props}칸.` };
    }
    const painted = paintWfcRegion(map, tileset.autotileGroups ?? [], {
      x, y, width, height, theme: theme as WfcThemeId, seed: typeof args.seed === "number" ? args.seed : 1,
      pond: args.pond === true, density: density as WfcDensity | undefined,
    });
    if (!painted) throw new ToolError("이 사각형은 그 주제로 채울 수 없습니다.");
    return { summary: `${map.name} (${x},${y}) ${width}×${height} ${theme} 채움 — 기물 ${painted.props}칸.` };
  },
};

function intArg(value: unknown, name: string): number {
  if (typeof value !== "number" || !Number.isInteger(value)) throw new ToolError(`${name} 은 정수여야 합니다.`);
  return value;
}
