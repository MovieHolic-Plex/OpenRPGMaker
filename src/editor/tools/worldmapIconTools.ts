import { WORLDMAP_SELECTED_ICONS, WORLDMAP_SELECTED_ID, WORLDMAP_SELECTED_TEXTURE } from "@/project/defaults/worldmapSelected";
import { topTileInStack } from "@/project/mapOverlayTiles";
import { stampSelectedWorldmapIcon, WorldmapIconStampError } from "@/project/worldmapIconStamp";
import { requireMap } from "./mapHelpers";
import { ToolError, type ToolDefinition } from "./types";

/** 번들의 사람 선택 사전만 노출한다. 검수 합격·미선택 후보는 이 목록에 없다. */
const list: ToolDefinition = {
  name: "list_worldmap_icons",
  mode: "read",
  description: "사람이 선택해 공용으로 구운 월드맵 아이콘 목록. theme·query로 거른다. 정확한 id·크기·용도·원본 SHA256·참고문서를 돌려준다. stamp_worldmap_icon으로 전체를 찍는다.",
  parameters: { type: "object", properties: { theme: { type: "string" }, query: { type: "string" } }, additionalProperties: false },
  run(_project, args) {
    const query = String(args.query ?? "").toLowerCase();
    const icons = WORLDMAP_SELECTED_ICONS.filter((i) => (!args.theme || i.theme === args.theme)
      && (!query || `${i.id} ${i.name} ${i.role}`.toLowerCase().includes(query)))
      .map((i) => ({ id: i.id, name: i.name, theme: i.theme, role: i.role, width: i.width, height: i.height, sha256: i.sha256, referenceCategoryId: "wmi-" + i.theme }));
    return { summary: `사람 선택 월드맵 아이콘 ${icons.length}개`, data: { sourceTilesetId: WORLDMAP_SELECTED_ID,
      references: "list_tileset_references / read_tileset_reference({tilesetId:worldmap_selected,categoryId:...})", icons } };
  },
};

const stamp: ToolDefinition = {
  name: "stamp_worldmap_icon",
  mode: "write",
  description: "사람 선택 월드맵 아이콘 전체를 at(왼쪽 위 16px 칸)에 찍는다. iconId=list_worldmap_icons의 id. 참고문서는 worldmap_selected에서 먼저 읽는다. 생성된 지도에도 타일 이식으로 찍으며 지형·타일셋 id를 보존한다. 맵 밖·기존 위층·막힌 육지 받침이면 전체 거부. 입구·접근 칸을 돌려주며 이동 이벤트는 별도로 연결한다.",
  parameters: { type: "object", properties: {
    mapId: { type: "string" }, iconId: { type: "string" },
    at: { type: "object", properties: { x: { type: "integer" }, y: { type: "integer" } }, required: ["x", "y"], additionalProperties: false },
  }, required: ["mapId", "iconId", "at"], additionalProperties: false },
  run(project, args) {
    requireMap(project, args.mapId as string);
    const at = args.at as { x: number; y: number };
    try {
      const placed = stampSelectedWorldmapIcon(project, args.mapId as string, args.iconId as string, at);
      return { summary: placed.summary, data: { iconId: placed.iconId, sha256: placed.sha256, entrance: placed.entrance, approach: placed.approach, tilesetId: placed.tilesetId, eventsCreated: placed.eventsCreated } };
    } catch (error) {
      if (error instanceof WorldmapIconStampError) throw new ToolError(error.message, { code: error.code, ...(error.x !== undefined ? { x: error.x, y: error.y } : {}) });
      throw error;
    }
  },
};

const inspect: ToolDefinition = {
  name: "inspect_worldmap_icon",
  mode: "read",
  description: "찍은 월드맵 아이콘을 공용 정답 배열과 대조한다. 누락·다른 칸·위층 덮개·범위 밖을 실제 맵 좌표와 코드로 돌려준다. 타일 이식도 소스 번호로 해석한다. 이벤트 실행·미적 품질 판정은 별도다.",
  parameters: stamp.parameters,
  run(project, args) {
    const map = requireMap(project, args.mapId as string);
    const icon = WORLDMAP_SELECTED_ICONS.find((i) => i.id === args.iconId);
    if (!icon) throw new ToolError("사람 선택 목록에 없는 아이콘입니다.", { code: "icon-not-selected" });
    const t = project.tilesets[map.tilesetId]!;
    const at = args.at as {x:number;y:number};
    if (!at || !Number.isInteger(at.x) || !Number.isInteger(at.y)) throw new ToolError("at는 정수 좌표입니다.");
    const issues = [];
    for (let dy = 0; dy < icon.height; dy++) for (let dx = 0; dx < icon.width; dx++) {
      const x = at.x + dx, y = at.y + dy, expected = icon.rows[dy]![dx]!;
      if (x < 0 || y < 0 || x >= map.width || y >= map.height) { issues.push({ code:"OUT_OF_BOUNDS",x,y }); continue; }
      const overlay = map.upperOverlayTiles?.[y * map.width + x] ?? -1;
      if (overlay >= 0 || topTileInStack(map,"upper",y * map.width + x) != null) issues.push({code:"OCCUPIED_OVERLAY",x,y,actual:overlay});
      const actual = map.upperTiles[y * map.width + x] ?? -1;
      const graft = t.tileGrafts?.find((g) => g.targetTile === actual);
      const resolved = graft ? (graft.sourceChipset === WORLDMAP_SELECTED_TEXTURE ? graft.sourceTile : -1)
        : t.image.type === "bundled" && t.image.id === WORLDMAP_SELECTED_TEXTURE ? actual : -1;
      if (resolved !== expected) issues.push({code:actual < 0 ? "MISSING_CELL" : "WRONG_CELL",x,y,expected,actual});
    }
    return {summary:`${icon.name}: ${issues.length ? `${issues.length}칸 불일치` : "전체 배열 일치"}`,data:{ok:issues.length===0,iconId:icon.id,sha256:icon.sha256,issues}};
  },
};

export const WORLDMAP_ICON_TOOLS: readonly ToolDefinition[] = [list, stamp, inspect];
