// 헌터·현대 던전 게이트 (hunter_gate) 조수 연결 — 헌터물·각성자·레드게이트·길드·마정석·레이드 요청이 hunter_gate 칩셋으로 가게 한다.
import type { Project, TilesetDef } from "@/project/types";
import { HUNTER_GATE_DEFAULT_SIZE, HUNTER_GATE_STYLE_KO, type HunterGateStyle } from "@/project/hunterGateComposer";

export const HUNTER_GATE_TILESET_ID = "hunter_gate";
const HUNTER_GATE_TEXTURE = "tex_hunter_gate";

export function isHunterGateTilesetDef(tileset: Pick<TilesetDef, "image"> | undefined): boolean {
  return tileset?.image.type === "bundled" && tileset.image.id === HUNTER_GATE_TEXTURE;
}

export function namesHunterGateTileset(text: string | undefined): boolean {
  const low = (text ?? "").toLowerCase();
  return low.includes("hunter_gate") || low.includes("hunter-gate") || low.includes("oprn-hunter");
}

export function describesHunterGate(text: string | undefined): boolean {
  return namesHunterGateTileset(text);
}

export function hasHunterGateTileset(project: Pick<Project, "tilesets">): boolean {
  const def = project.tilesets[HUNTER_GATE_TILESET_ID];
  return !!def && isHunterGateTilesetDef(def);
}

const HUNTER_GATE_STYLES: ReadonlySet<string> = new Set<HunterGateStyle>([
  "red_gate_outbreak", "guild_awakening_hq", "abyss_boss_raid",
]);

export function hunterGateStyleFor(text: string | undefined): HunterGateStyle {
  const low = (text ?? "").trim().toLowerCase();
  if (HUNTER_GATE_STYLES.has(low)) return low as HunterGateStyle;
  return "red_gate_outbreak";
}

export const HUNTER_GATE_EXPOSED_TOOLS: readonly string[] = [
  "compose_hunter_gate_map", "link_hunter_gate_interior", "list_hand_interior_parts", "build_hand_interior_room",
  "list_tileset_objects", "stamp_tileset_object", "create_transfer_pair",
];

const STYLE_LIST = (Object.keys(HUNTER_GATE_STYLE_KO) as HunterGateStyle[])
  .map((k) => `${k}=${HUNTER_GATE_STYLE_KO[k]}(${HUNTER_GATE_DEFAULT_SIZE[k].w}×${HUNTER_GATE_DEFAULT_SIZE[k].h})`)
  .join(" · ");

export const HUNTER_GATE_POINTER_LINE =
  "현대 헌터물·차원 게이트·헌터협회·길드·마정석 레이드 풍경은 번들 칩셋 hunter_gate 로 짓는다: "
  + "create_map({tilesetId:\"hunter_gate\"}) → 야외·던전은 compose_hunter_gate_map({style, seed}) 한 번으로 깐다 — style: " + STYLE_LIST + ". "
  + "건물 안(각성센터·길드 로비·레이드 상황실·룬 무구점·유물 경매장·마력 치료원)은 build_hand_interior_room({tileset:\"hunter_gate\", name, layout:{program:\"hg-awakening-center\"|\"hg-guild-lobby\"|\"hg-raid-briefing\"|\"hg-rune-armory\"|\"hg-relic-exchange\"|\"hg-hunter-ward\"}}) 로 지어 link_hunter_gate_interior 로 문과 잇는다.";
