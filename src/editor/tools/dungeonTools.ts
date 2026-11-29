// author_dungeon — 던전 한 층을 시공한다(2026-10-14 버들항 author_beodeul_dungeon 으로 시작, 2026-10-15 칩셋 어댑터·장르 프리셋으로 일반화).
// 사용자 스크린샷(field-enemy fe1): 조수가 던전 층을 stamp_object 112번 + paint_tiles 67번(절대 좌표)으로 깔다 25분 시간 초과,
// 횃불·화로·통·상자·기둥이 허공에 뜨고 벽 조각이 바닥에 서고 이벤트가 천장 칸에 놓였다. 좌표를 모델이 고르지 않게 한다.
// 계산은 src/editor/dungeonKit/ — 중립 마스크(mask.ts) + 칩셋 어댑터(beodeul/·monster/) + 장르 프리셋(genres.ts) + 라우팅(route.ts).
import { DUNGEON_DESIGN_SCHEMA } from "@/editor/dungeonKit/designLayout";
import { isPassable } from "@/project/collision";
import { readTileset } from "@/project/lazyTilesetRead";
import { repairWorldTransfers } from "@/project/world/transferRepair";
import { kitDoorOpenCommands } from "@/project/kitDoors";
import { groundSupportIssues } from "@/project/groundSupport";
import { MAX_TOOL_MAP_DIMENSION } from "@/project/mapSizeLimits";
import { addMapLocation, COMPOSED_LAYOUT_TAG } from "@/project/mapNamedLocations";
import type { Command, EncounterTableEntry, GameEvent, GameMap, Project } from "@/project/types";
import { DUNGEON_DIRS, DUNGEON_LAYOUTS, DUNGEON_ROOM_KINDS, DUNGEON_SIZES, DUNGEON_STYLES, DUNGEON_TYPES, type DungeonRoomInput, type DungeonRoomKind, type DungeonSpec, type DungeonType } from "../dungeonKit/types";
import { DungeonComposeError } from "../dungeonKit/errors";
import { capabilityTableText } from "../dungeonKit/capabilities";
import { DUNGEON_GENRES, GENRE_PRESETS, genreOfProject, planPopulation } from "../dungeonKit/genres";
import { DUNGEON_REFERENCES, GRAMMAR, inferDungeonRequest, inferDungeonType } from "../dungeonKit/grammar";
import { auditLeverGates, dropGateBreakers, floodFrom, keepsReach, solidFlood } from "./dungeonGateAudit";
import { DUNGEON_GIMMICKS, GIMMICK_LABEL, THEME_GIMMICKS, LEVER_GATE_STYLES, leverGateStyle, placeLever, placeLeverBlock, placeThemeGimmick, placeTowerWarp, wallFirst, type DungeonGimmick } from "./dungeonGimmicks";
import { composeRouted, routeDungeon } from "../dungeonKit/route";
import { assertMapIdAvailable } from "./mapHelpers";
import { MAP_TOOLS } from "./mapTools";
import { upsertEventIntoMap } from "./eventTools";
import { ensureNamedSwitch } from "./flagHelpers";
import { asCell, asRoom, chestLoot, field, list, nested, pickTroops, placeRoamer, text, type Room } from "./jrpgVolumeTools";
import { ToolError, type JsonSchema, type ToolDefinition, type ToolExecResult } from "./types";
import { DUNGEON_ENTRANCE_TAG, pickDungeonGateSpot, ENTRANCE_OPTION_SCHEMA, linkEntranceInDraft, parseEntranceOption } from "./dungeonLinkTools";
import { dungeonTheme, ensureThemeTroop } from "./dungeonThemeTroops";
import { beodeulNatureTileset, planBeodeulCanopy, raiseBeodeulCrowns, writeBeodeulCanopy } from "./beodeulForest";
import { layBeodeulGroundCover } from "./beodeulGroundCover";
import { relayBeodeulWaterSurface } from "./beodeulWater";
import { activeTilesetLook } from "@/project/kitLook";
import { supportSurfaceOf } from "@/project/groundSupport";
import { dungeonGlow } from "@/assets/dungeonSkins";
import { tilesetLookReliefStyle } from "@/assets/tilesetLooks";
import { invalidateReliefSlopes } from "@/project/relief/walk";
import { BEODEUL_NATURE } from "@/project/defaults/beodeulNature";
import { translateTiles } from "@/project/objectStamp";
import { setLayerTileAt } from "@/project/mapLayers";
import type { TilesetDef } from "@/project/types";
import { mapBackgroundFromPanoramaSet } from "@/assets/oprnPanoramas";

const createMapTool = MAP_TOOLS.find((tool) => tool.name === "create_map")!;
const resizeMapTool = MAP_TOOLS.find((tool) => tool.name === "resize_map")!;

const ROOM_LABEL: Record<string, string> = {
  entrance: "입구 홀", hall: "큰 홀", crypt: "묘실", cell: "감방", shrine: "제단 방", boss: "보스방", storage: "창고", vault: "보물 방",
  channel: "수로 방", cistern: "저수조", pump: "펌프실", cavern: "동굴 방", lake: "호수 동굴", grotto: "이끼 동굴", forge: "옛 대장간", nave: "신랑", junction: "갈림 갱도", stope: "채굴장", depot: "광산 창고",
};
const TYPE_LIST = DUNGEON_TYPES.map((t) => `${t} ${GRAMMAR[t].label}`).join(" · ");

/** 이 이벤트가 게임을 끝내는가 — 엔딩 명령(triggerEnding·ending)을 직접 또는 부르는 공통 이벤트 안에서. */
function endsGame(draft: Project, ev: GameEvent): boolean {
  const text = JSON.stringify(ev);
  if (/"kind":"(?:triggerEnding|ending)"/u.test(text)) return true;
  const called = [...text.matchAll(/"commonEventId":"([^"]+)"/gu)].map((m) => m[1]);
  return (draft.commonEvents ?? []).some((ce) => called.includes(ce.id) && /"kind":"(?:triggerEnding|ending)"/u.test(JSON.stringify(ce)));
}

function isBlankMap(map: GameMap): boolean {
  if (map.events.length > 0 || (map.structurePlacements?.length ?? 0) > 0) return false;
  const first = map.lowerTiles[0];
  if (!map.lowerTiles.every((tile) => tile === first)) return false;
  return [map.upperTiles, map.lowerOverlayTiles, map.upperOverlayTiles].every((layer) => !layer || layer.every((tile) => tile < 0));
}

interface FloorOpts {
  readonly seed: number;
  readonly entry: "up" | "down" | "door" | "none";
  readonly exit: "up" | "down" | "none";
  readonly sideDoor?: boolean;
  /** 채우기·장치가 끝난 뒤 돌릴 마무리(게임 겉모습의 나무 머리·숲 바닥) — 주면 buildFloor 는 여기에 쌓기만 하고 authorDungeon 이 맨 끝에 돌린다. */
  readonly finish?: (() => void)[];
}

/** 던전 한 층을 짓는다(옛 author_dungeon 본체). 계단 종류·시드는 floor 가 정한다 — 여러 층 잇기·채우기는 authorDungeon. */
function buildFloor(draft: Project, args: Record<string, unknown>, floor: FloorOpts): ToolExecResult {
  const rooms = Array.isArray(args.rooms) ? (args.rooms as DungeonRoomInput[]) : [];
  const int = (v: unknown) => (Number.isInteger(v) && (v as number) > 0 ? (v as number) : undefined);
  const typeArg = (DUNGEON_TYPES as readonly string[]).includes(String(args.type)) ? (args.type as DungeonSpec["type"]) : undefined;
  const spec: DungeonSpec = {
    ...(rooms.length ? { rooms } : {}),
    ...(rooms.length && Array.isArray(args.links) ? { links: args.links as DungeonSpec["links"] } : {}),
    ...(typeArg ? { type: typeArg } : {}),
    style: (DUNGEON_STYLES as readonly string[]).includes(String(args.style)) ? (args.style as DungeonSpec["style"]) : undefined,
    seed: floor.seed,
    size: (DUNGEON_SIZES as readonly string[]).includes(String(args.size)) ? (args.size as DungeonSpec["size"]) : undefined,
    width: int(args.width), height: int(args.height),
    ...((DUNGEON_LAYOUTS as readonly string[]).includes(String(args.layout)) ? { layout: args.layout as DungeonSpec["layout"] } : {}),
    ...(args.design && typeof args.design === "object" && !Array.isArray(args.design) ? { design: args.design as DungeonSpec["design"] } : {}),
    entryStair: floor.entry, exitStair: floor.exit, ...(floor.sideDoor ? { sideDoor: true } : {}), ...(args.flooded === true ? { flooded: true } : {}), ...(args.lair === true ? { lair: true } : {}), ...(args.rockLine === "A" || args.rockLine === "B" || args.rockLine === "C" || args.rockLine === "none" ? { rockLine: args.rockLine } : {}),
  };
  const entranceOpt = args.entrance === undefined ? undefined : parseEntranceOption(args.entrance);
  if (entranceOpt) {
    if (!draft.maps[entranceOpt.fromMapId]) throw new ToolError(`entrance.fromMapId 맵이 없다: ${entranceOpt.fromMapId} — 야외·월드맵 id 를 확인하라(list_maps).`, { code: "map-not-found", mapId: entranceOpt.fromMapId });
  }
  const requestedMapId = typeof args.mapId === "string" && args.mapId.trim() ? args.mapId.trim() : "";
  if (requestedMapId && !draft.maps[requestedMapId]) throw new ToolError(`맵이 없습니다: ${requestedMapId}`, { code: "map-not-found", mapId: requestedMapId });
  let composed, route;
  try {
    route = routeDungeon(draft, {
      type: typeof args.type === "string" ? args.type : undefined, variant: typeof args.variant === "string" ? args.variant : undefined,
      adapter: typeof args.adapter === "string" ? args.adapter : undefined, genre: typeof args.genre === "string" ? args.genre : undefined,
      // type 을 안 줬으면 이름·참고 말(「덩굴 덮인 고대 유적」「독 늪」)에서 종류를 읽는다
      text: `${typeof args.name === "string" ? args.name : ""} ${typeof args.inspiration === "string" ? args.inspiration : ""}`.trim() || undefined,
      ...(requestedMapId ? { mapId: requestedMapId } : {}),
    });
    const tileset = route.addTileset ?? readTileset(draft.tilesets, route.tilesetId)!;
    composed = composeRouted(route, tileset, spec);
    if (route.addTileset) draft.tilesets[route.addTileset.id] = route.addTileset;
  } catch (error) {
    if (error instanceof DungeonComposeError) throw new ToolError(error.message, { code: error.code, ...(requestedMapId ? { mapId: requestedMapId } : {}) });
    throw error;
  }
  const tilesetId = route.tilesetId;
  const tileset = readTileset(draft.tilesets, tilesetId)!;
  if (composed.width > MAX_TOOL_MAP_DIMENSION || composed.height > MAX_TOOL_MAP_DIMENSION) {
    throw new ToolError(`방 배치가 ${composed.width}×${composed.height} 라 한 맵 한도(${MAX_TOOL_MAP_DIMENSION})를 넘는다 — 방 수나 크기를 줄여라.`, { code: "invalid-args" });
  }
  const notes: string[] = [...route.notes];
  let mapId = requestedMapId;
  if (mapId) {
    const existing = draft.maps[mapId]!;
    if (typeof args.name === "string" && args.name.trim()) existing.name = args.name.trim();
    if (existing.tilesetId !== tilesetId) throw new ToolError(`맵 ${mapId} 은 ${route.adapter === "monster" ? "이 종류가 쓰는 몬스터 시트" : "버들항"} 맵이 아니다(${existing.tilesetId}) — mapId 를 빼고 새 맵으로 짓는다.`, { code: "tileset-family-mismatch", mapId });
    // 다시 짓기: 이 도구가 지은 던전 맵(mapRole dungeon)만 rebuild:true 로 그 자리에서 다시 짓는다 — 거절되자 조수가 새 맵을 또 만들어
    // 같은 이름 던전 두 장이 남았다(2026-10-23 dg-r2 puzzle). 이벤트·스택을 비우고 아래에서 타일을 통째로 덮는다.
    if (!isBlankMap(existing) && args.rebuild === true && existing.mapRole === "dungeon") {
      // 엔딩을 부르는 이벤트(출구·마지막 사건)가 있으면 다시 짓지 않는다 — 이벤트를 비우면 게임을 끝낼 길이 사라진다.
      // 실측(2026-11-05 gpt-only-game, Terra 혼자 좀비 생존 4차): 엔딩·열쇠 상자·보스까지 잇고 장면 시험 11/11 을 통과한 뒤,
      // 1배 확인표 고치기에서 rebuild:true 로 다시 지어 이벤트 8개가 사라졌고(revert_last_edit 도 빈 기록), 끝낼 수 없는 게임으로 남았다.
      const ending = existing.events.find((ev) => endsGame(draft, ev));
      if (ending) throw new ToolError(`던전 맵 ${mapId} 의 이벤트 「${ending.name ?? ending.id}」(${ending.x},${ending.y})가 엔딩을 부른다 — 다시 짓기는 맵의 이벤트 ${existing.events.length}개를 모두 지워 게임을 끝낼 길이 사라진다. 다시 짓지 말고 장식·길을 타일 도구로 고치거나, 정말 다시 지어야 하면 그 이벤트들을 새 맵에 다시 놓는다(다른 mapId).`, { code: "rebuild-would-erase-ending", mapId });
      existing.events = [];
      delete existing.lowerTileStacks; delete existing.upperTileStacks;
      notes.push(`던전 맵 ${mapId} 을 그 자리에서 다시 지었다(rebuild).`);
    } else if (!isBlankMap(existing)) throw new ToolError(`맵 ${mapId} 에는 이미 내용이 있어 덮어쓰지 않는다 — ${existing.mapRole === "dungeon" ? "이 도구가 지은 던전이면 같은 mapId 에 rebuild:true 를 주어 그 자리에서 다시 짓는다(새 맵을 또 만들지 않는다)" : "mapId 를 빼고 새 맵으로 짓는다"}.`, { code: "map-not-blank", mapId });
    if (existing.width !== composed.width || existing.height !== composed.height) {
      resizeMapTool.run(draft, { mapId, width: composed.width, height: composed.height });
      notes.push(`빈 맵 ${mapId} 을 ${composed.width}×${composed.height} 로 넓혀 그 자리에 지었다.`);
    }
  } else {
    mapId = typeof args.id === "string" && args.id.trim() ? args.id.trim() : "";
    if (mapId) assertMapIdAvailable(draft, mapId);
    const created = createMapTool.run(draft, {
      ...(mapId ? { id: mapId } : {}), name: typeof args.name === "string" && args.name.trim() ? args.name.trim() : "지하 던전",
      width: composed.width, height: composed.height, tilesetId, border: "none",
    });
    mapId = (created.data as { mapId?: string; id?: string } | undefined)?.mapId ?? (created.data as { id?: string } | undefined)?.id ?? mapId;
    if (!mapId || !draft.maps[mapId]) throw new ToolError("던전 맵 생성에 실패했다.", { code: "create-map-failed" });
  }
  const map = draft.maps[mapId]!;
  if (map.lowerTiles.length !== composed.lower.length) throw new ToolError(`맵 크기 불일치(${map.width}×${map.height} ≠ ${composed.width}×${composed.height}).`, { code: "resize-failed" });
  map.lowerTiles = composed.lower.slice();
  map.upperTiles = composed.upper.slice();
  for (const layer of ["lowerOverlayTiles", "upperOverlayTiles"] as const) if (map[layer]) map[layer] = new Array<number>(map.width * map.height).fill(-1);
  map.mapRole = "dungeon";
  // 설계한 높이 단(rooms[].level): 마을 지형과 같은 map.relief + 버들항 돌계단(*-steps). 다시 짓기는 옛 높이를 지운다.
  if (composed.relief) {
    map.relief = { width: map.width, height: map.height, levels: composed.relief.levels.slice(), ramps: composed.relief.ramps.slice(), style: tilesetLookReliefStyle(tileset.id, activeTilesetLook(tileset), composed.relief.style) };
    invalidateReliefSlopes(map.relief);
    const painted = paintReliefStairTiles(map, tileset);
    if (painted.ew) notes.push(`고침: 동서로 오르는 계단 ${painted.ew}칸은 칩셋에 옆 계단 조각이 없어 바닥 비탈로 그렸다(걷기는 계단과 같다).`);
  } else delete map.relief;
  // 자연 물가(2026-10-23 dungeon-themes): 물·용암 칸 위 2층에 beodeul_nature 둑(풀·이끼 늪·흑요석)을 얹는다 — 가장자리 없는 네모 물·용암이 「물감 칸」으로 읽혔다.
  // 2층은 ★(통행 + 위) — 통행은 아래 물·용암 칸이 정한다(막힘). 이웃 = 같은 액체 또는 다리(다리 밑도 물이 이어진다) 또는 맵 밖.
  if (composed.banks) {
    const W = map.width, H = map.height;
    const wet = new Set(composed.banks.cells);
    const bridge = new Set<number>();
    composed.picture.forEach((row, y) => { for (let x = 0; x < row.length; x += 1) if (row[x] === "=") bridge.add(y * W + x); });
    // 늪: 진흙 둑(bankMud) — 이끼 둑(bankBog)의 외톨이·가장자리 칸이 진흙 바닥 위 밝은 초록 16px 네모로 읽혔다(2026-10-25 floor VQA r0·r1).
    const table = composed.banks.style === "grass" ? BEODEUL_NATURE.bankGrass : composed.banks.style === "bog" ? BEODEUL_NATURE.bankMud : BEODEUL_NATURE.bankLava;
    const N8 = [[-1, -1], [0, -1], [1, -1], [-1, 0], [1, 0], [-1, 1], [0, 1], [1, 1]] as const;
    const want = new Map<number, number>();
    for (const c of wet) {
      const x = c % W, y = (c - x) / W; let m = 0;
      N8.forEach(([dx, dy], b) => { const nx = x + dx, ny = y + dy; if (nx < 0 || ny < 0 || nx >= W || ny >= H || wet.has(ny * W + nx) || bridge.has(ny * W + nx)) m |= 1 << b; });
      const t = table[m]; if (t !== undefined && t >= 0) want.set(c, t);
    }
    if (want.size) {
      const tr = translateTiles(beodeulNatureTileset(draft), tileset, new Set(want.values()));
      for (const to of tr.map.values()) { tileset.priority[to] = "upper"; tileset.passability[to] = { up: true, down: true, left: true, right: true }; }
      for (const [c, t] of want) setLayerTileAt(map, 2, c, tr.map.get(t)!);
    }
    // 풀 둑 물(숲 던전의 못·개울)은 마을 물과 같은 둑·깊이 띠로 다시 깐다(beodeulWater.ts) — 늪·용암 둑은 그대로
    if (composed.banks.style === "grass") relayBeodeulWaterSurface(map, tileset, wet.size * 31 + W);
  }
  // 겉가죽을 입은 층(assets/dungeonSkins.ts): 벽 윗변 입술·물가 덧칸을 2층에 얹는다(걷지 않는 칸 위라 자리 고르기와 부딪치지 않는다).
  // 빛 띠(횃불·화로·수정 둘레의 반투명 두 띠)는 걷는 바닥에도 깔리므로 채우기·장치가 자리를 다 고른 뒤에 깐다(floor.finish — 숲 바닥 덧그림과 같은 까닭).
  if (composed.skin) {
    for (const [c, t] of composed.skin.overlay) setLayerTileAt(map, 2, c, t);
    const glows = composed.skin.glows;
    const layGlows = (): void => {
      for (const g of glows) {
        const glow = dungeonGlow(g.name);
        if (!glow) continue;
        glow.rows.forEach((row, dy) => row.forEach((t, dx) => {
          const X = g.x + glow.dx + dx, Y = g.y + glow.dy + dy;
          if (t < 0 || X < 0 || Y < 0 || X >= map.width || Y >= map.height) return;
          const c = Y * map.width + X;
          if ((map.lowerOverlayTiles?.[c] ?? -1) >= 0 || supportSurfaceOf(tileset, map.lowerTiles[c] ?? -1) === "ceiling") return;
          setLayerTileAt(map, 2, c, t);
        }));
      }
    };
    if (glows.length) { if (floor.finish) floor.finish.push(layGlows); else layGlows(); }
  }
  // 야외 던전(숲·늪, 2026-10-23 dungeon-themes): 벽 칸을 버들항 수관 숲 오토타일로 덮는다(2·3층, 막힘). 숲 남쪽 끝 줄엔 줄기·뿌리, 그 아래 빈터엔 숲 그늘.
  if (composed.canopy) {
    const forest = new Set(composed.canopy.cells);
    // 수관 오토타일이 모양을 못 받는 숲 칸(한 칸 폭 틈·외톨이 칸)은 그림 없이 걸을 수 있는 잔디로 남아 숲을 뚫는 길이 된다.
    // 그런 칸은 숲에서 빼 빈터(잔디)로 둔다 — 이웃 모양이 바뀌니 고정점까지 몇 번 되풀이한다.
    // 숲 그늘은 물·용암 칸에 얹지 않는다 — 같은 2층의 둑 그림을 덮어 물이 숲가에서 곧은 16px 네모로 끊겼다(2026-10-25 floor VQA r4 swamp).
    const wetCells = new Set(composed.banks?.cells ?? []);
    const shadeOk = (c: number) => !forest.has(c) && !wetCells.has(c);
    let plan = planBeodeulCanopy(map.width, map.height, composed.canopy.style, forest, shadeOk);
    let opened = 0;
    for (let pass = 0; pass < 6; pass += 1) {
      const leak = [...forest].filter((c) => !plan.canopy.has(c));
      if (!leak.length) break;
      for (const c of leak) forest.delete(c);
      opened += leak.length;
      plan = planBeodeulCanopy(map.width, map.height, composed.canopy.style, forest, shadeOk);
    }
    writeBeodeulCanopy(draft, map, tileset, plan);
    // 숲 구성을 고른 게임(게임 겉모습 stand·meadow): 수관 위로 솟은 나무 머리(4층)가 수관 오토타일의 여섯 칸 주기를 자리 해시로 깨고,
    // 빈터에는 그 숲의 바닥·풀밭 얼룩(2층 투명 덧그림)이 깔린다. 머리는 이미 막힌 숲 칸 위에만 서고 덧그림은 걷는 칸을 바꾸지 않는다.
    // 겉모습이 없는 게임·눈 숲(snow)에서는 아무것도 하지 않는다.
    // **채우기·장치가 끝난 뒤에** 깐다(floor.finish) — 장치 키트·적·상자 자리 고르기는 «2층이 빈 칸» 을 찾는데, 먼저 깔면 겉모습을 고른 게임만
    // 장치를 못 놓아 씨앗 고르기가 다른 배치를 골랐다(명세 은행 lay-base-ruins: 같은 명세가 다른 크기의 숲이 됐다). 장치가 1층에 찍은 그림 위에는 깔리지 않는다.
    if (composed.canopy.style === "leaf") {
      const lookSeed = (floor.seed * 131 + map.width * 17 + map.height) | 0;
      const canopyCells = new Set(plan.canopy.keys());
      // 숲 던전의 바닥은 공용 잔디가 아니라 잔잔한 3×3 잔디다 — 빈터 칸의 1층에서 흔한 칸(빈터의 3% 넘게)을 풀밭으로 넘긴다. 늪(진흙 바닥)은 넘기지 않는다.
      const lawn = new Set<number>();
      if (composed.type === "forest") {
        const tally = new Map<number, number>(); let open = 0;
        for (let c = 0; c < map.lowerTiles.length; c += 1) { if (forest.has(c) || wetCells.has(c)) continue; open += 1; const t = map.lowerTiles[c]!; tally.set(t, (tally.get(t) ?? 0) + 1); }
        for (const [t, k] of tally) if (t >= 0 && k > open * 0.03) lawn.add(t);
      }
      const finishLook = (): void => {
        raiseBeodeulCrowns(map, tileset, canopyCells, lookSeed);
        layBeodeulGroundCover(draft, map, activeTilesetLook(tileset), { seed: lookSeed, water: (c) => wetCells.has(c), underEvents: true, ...(lawn.size ? { ground: lawn } : {}) });
      };
      if (floor.finish) floor.finish.push(finishLook); else finishLook();
    }
    if (opened) notes.push(`수관 모양이 안 맞는 한 칸 폭 숲 틈 ${opened}칸은 빈터로 열었다.`);
  }
  // 방마다 이름표 + composed-layout 표식: 큰 홀·통로의 빈 바닥은 필드 적이 돌아다닐 용도로 비운 칸이다.
  // 표식이 없으면 조수 실행기의 배치 품질 권고(빈 바닥 ≤30%)가 던전을 「빈 방」으로 보고 clear_map 으로 지우려 했다(2026-10-14 재시험 실측).
  map.locations = (map.locations ?? []).filter((l) => !(l.tags ?? []).includes("dungeon-room"));
  const population = planPopulation(route.genre, composed, spec.seed ?? 7);
  const wildRooms = new Set(population.wildZones.map((z) => z.room));
  const wildLocationIds: Record<string, string> = {};
  for (const room of composed.rooms) {
    const wild = wildRooms.has(room.id);
    const res = addMapLocation(map, { name: `${wild ? "야생 조우 " : ""}${ROOM_LABEL[room.kind]} ${room.id}`, x: room.x, y: room.y, w: room.w, h: room.h,
      note: `바닥 ${room.w}×${room.h} · 이벤트 자리 ${(composed.spots[room.id] ?? []).map((p) => `(${p.x},${p.y})`).join(" ")}`,
      tags: ["dungeon-room", COMPOSED_LAYOUT_TAG, room.kind, ...(wild ? ["야생 조우"] : [])] });
    if (wild && res.ok) wildLocationIds[room.id] = res.location.id;
  }
  // 야생 조우(pokemon): 구역마다 locationId 조건 항목. 기존 같은 구역 항목은 갈아 끼운다.
  const encounters = Array.isArray(args.encounters) ? (args.encounters as { troopId?: unknown; weight?: unknown }[]).filter((e) => typeof e.troopId === "string" && e.troopId) : [];
  if (route.genre === "pokemon" && population.wildZones.length) {
    if (encounters.length && Object.keys(wildLocationIds).length) {
      const missing = encounters.filter((e) => !draft.database.troops.some((t) => t.id === e.troopId)).map((e) => String(e.troopId));
      if (missing.length) throw new ToolError(`encounters 의 troopId 가 데이터베이스에 없다: ${missing.join(", ")} — upsert_troop 먼저.`, { code: "troop-not-found", mapId });
      const table: EncounterTableEntry[] = Object.values(wildLocationIds).flatMap((locationId) => encounters.map((e) => ({ troopId: String(e.troopId), weight: Math.max(1, Number(e.weight) || 5), conditions: { locationId } })));
      map.encounterTable = table;
      map.encounterRate = Number.isInteger(args.encounterRate) ? Math.max(0, args.encounterRate as number) : (map.encounterRate && map.encounterRate > 0 ? map.encounterRate : 12);
      notes.push(`야생 조우 ${encounters.length}종 × 구역 ${table.length / encounters.length}곳을 encounterTable 에 깔았다(확률 ${map.encounterRate}%).`);
    } else {
      notes.push("야생 조우 구역 이름표만 만들었다 — set_encounter_table 의 conditions.locationId 로 이 구역(이름 「야생 조우 …」)에 야생을 잇는다.");
    }
  }
  // 입구 표식: 야외 맵과 잇는 문 칸(stairsUp 이 있으면 그 칸, 없으면 입구 칸)과 도착 칸. link_world_entrance 가 이 표식을 읽는다.
  {
    const entry = composed.entryStair ?? (composed.stairsUp ? { ...composed.stairsUp, kind: "up" as const } : null);
    const gate = entry ? { x: entry.x, y: entry.y } : composed.entrance;
    const land = entry ? entry.front : undefined;
    map.locations = (map.locations ?? []).filter((l) => !(l.tags ?? []).includes(DUNGEON_ENTRANCE_TAG));
    // 야외 던전(숲·늪)의 출구는 맵 남쪽 끝 길 칸이다 — 1×1 이면 「맵 축소로 눌린 표식」으로 보이니 길 폭(3칸)으로 잡는다(문 칸은 gate: 태그가 정한다).
    const edge = gate.y >= map.height - 1;
    addMapLocation(map, { name: "던전 입구", x: edge ? Math.max(0, gate.x - 1) : gate.x, y: edge ? gate.y - 1 : gate.y, w: edge ? 3 : 1, h: edge ? 2 : 1, note: `야외로 나가는 문 칸 (${gate.x},${gate.y})${land ? ` · 도착 칸 (${land.x},${land.y})` : ""}`,
      tags: [DUNGEON_ENTRANCE_TAG, COMPOSED_LAYOUT_TAG, `gate:${gate.x},${gate.y}`, ...(land ? [`land:${land.x},${land.y}`] : [])] });
  }
  let entranceLink: ReturnType<typeof linkEntranceInDraft> | undefined;
  if (entranceOpt) {
    try {
      entranceLink = linkEntranceInDraft(draft, { ...entranceOpt, toMapId: mapId });
    } catch (error) {
      if (error instanceof ToolError) throw new ToolError(`던전은 지었지만 야외 입구 연결에 실패했다: ${error.message} — 연결만 link_world_entrance({worldMapId:"${entranceOpt.fromMapId}", links:[{${entranceOpt.place ? `place:"${entranceOpt.place}"` : `x:${entranceOpt.x},y:${entranceOpt.y}`}, toMapId:"${mapId}"}]}) 로 다시 하라.`, { code: error.code ?? "entrance-link-failed", mapId });
      throw error;
    }
    notes.push(`야외 ${entranceOpt.fromMapId}(${entranceLink.fromGate.x},${entranceLink.fromGate.y}) ↔ 이 던전을 양방향으로 이었다.`);
  }
  // 만든 결과를 한 번 더, 실제 맵으로 검사한다(조립기 내부 검사와 같은 규칙).
  const bad = groundSupportIssues(map, tileset, { events: false }).filter((issue) => issue.severity === "error");
  if (bad.length) throw new ToolError(`시공 결과에 받침 없는 물체 ${bad.length}건: ${bad[0]!.message}`, { code: "support-violation", mapId });
  if (draft.startMapId === mapId) {
    // 입구 계단 앞 칸에서 시작한다(계단을 등지고 들어온 자리) — 없으면 입구 방 칸.
    const front = composed.entryStair?.front;
    const start = front && isPassable(draft, map, front.x, front.y) ? { x: front.x, y: front.y } : { x: composed.entrance.x, y: composed.entrance.y };
    if (isPassable(draft, map, start.x, start.y)) {
      draft.startPos = { ...draft.startPos, ...start };
      notes.push(`시작 위치를 입구 (${start.x},${start.y}) 로 옮겼다.`);
    }
  }
  const data = {
    mapId, adapter: route.adapter, genre: route.genre, type: composed.type, ...(route.variant ? { variant: route.variant } : {}), tilesetId,
    liquid: composed.liquid, width: composed.width, height: composed.height,
    entrance: composed.entrance, stairsUp: composed.stairsUp, stairsDown: composed.stairsDown, anchors: composed.anchors,
    entryStair: composed.entryStair ?? null, exitStair: composed.exitStair ?? null, sideDoor: composed.sideDoor ?? null,
    rooms: composed.rooms.map((room) => ({ id: room.id, kind: room.kind, x: room.x, y: room.y, w: room.w, h: room.h, from: room.from, spots: composed.spots[room.id] ?? [], ...(composed.chestSpots?.[room.id]?.length ? { chestSpots: composed.chestSpots[room.id] } : {}) })),
    corridors: composed.corridors.map((c) => ({ from: c.a, to: c.b, dir: c.dir, ...(c.loop ? { loop: true } : {}), ...c.rect })),
    bridges: composed.picture.flatMap((row, y) => [...row].flatMap((ch, x) => (ch === "=" ? [{ x, y }] : []))),
    population, counts: composed.counts, warnings: composed.warnings,
    ...(entranceLink ? { entranceLink: { fromMapId: entranceOpt!.fromMapId, fromGate: entranceLink.fromGate, toGate: entranceLink.toGate, outEvent: entranceLink.link.eventIdA, backEvent: entranceLink.link.eventIdB, landing: entranceLink.link.landingB } } : {}),
  };
  const dressed = Object.values(composed.counts).reduce((a, b) => a + b, 0);
  return {
    summary: `${notes.join(" ")} ${GRAMMAR[composed.type].label}(${route.adapter === "monster" ? "몬스터 키트" : "버들항"}·${GENRE_PRESETS[route.genre].label}) 던전 ${mapId} ${composed.width}×${composed.height}: 방 ${composed.rooms.length}개를 통로 ${composed.corridors.length}개로 이었다(장식 ${dressed}점, 받침 없는 물체 0${composed.liquid.kind ? `, ${composed.liquid.kind === "lava" ? "용암" : "물"} ${composed.liquid.cells}칸은 걸을 수 없고 다리 ${composed.liquid.bridges}칸` : ""}, 입구에서 모든 방 도달${composed.anchors.boss ? `, 보스방 ${composed.anchors.boss}` : ""}${composed.anchors.treasure ? `, 보물 방 ${composed.anchors.treasure}` : ""}${composed.anchors.gate ? `, 잠긴 문을 둘 수 있는 통로 칸 (${composed.anchors.gate.x},${composed.anchors.gate.y}) — 문은 아직 없다` : ""}). 이벤트·적·상자는 data.rooms[].spots 좌표에만 두고, data.population 의 계획을 따른다.`.trim(),
    data,
    warnings: composed.warnings.length ? composed.warnings : undefined,
  };
}

/**
 * 높이 단 계단 칸 그림(마을 12c 와 같은 규칙, beodeulVillage.ts): 남북으로 오르는 계단 칸의 1층을 버들항 칩셋 돌계단 조각 화소 그대로 —
 * 폭 1·2 = bd-capital-quay-steps-w/-e 0줄, 폭 3 이상 = bd-mpart-stairs 가운데 세 열(아래부터 아랫줄·윗줄 번갈아). *-steps 양식은 그 칸 1층을 비탈 높이로 그린다.
 * 동서로 오르는 계단 조각은 칩셋에 없다 — 그 칸은 바닥 그대로(비탈)이고 수만 센다.
 */
function paintReliefStairTiles(map: GameMap, tileset: TilesetDef): { ns: number; ew: number } {
  const r = map.relief; if (!r?.ramps) return { ns: 0, ew: 0 };
  const W = map.width, H = map.height;
  const kit = (id: string) => (tileset.structureKits ?? []).find((k) => k.id === id);
  const quay = kit("bd-capital-quay-steps-w"), quayE = kit("bd-capital-quay-steps-e") ?? quay, mp = kit("bd-mpart-stairs");
  const tileAt = (k: typeof mp, col: number, row: number) => k?.rows[row]?.tiles?.[col] ?? -1;
  const ns = (c: number) => { const v = r.ramps![c] ?? 0; return v >= 5 && v <= 6; };
  let nsN = 0, ew = 0;
  for (let c = 0; c < W * H; c += 1) { const v = r.ramps[c] ?? 0; if (v === 7 || v === 8) ew += 1; }
  const seen = new Uint8Array(W * H);
  for (let c0 = 0; c0 < W * H; c0 += 1) {
    if (seen[c0] || !ns(c0)) continue;
    const fl = [c0]; seen[c0] = 1;
    for (let h = 0; h < fl.length; h += 1) { const c = fl[h]!, x = c % W, y = (c - x) / W;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) { const X = x + dx, Y = y + dy; if (X < 0 || Y < 0 || X >= W || Y >= H) continue; const n = Y * W + X; if (!seen[n] && ns(n)) { seen[n] = 1; fl.push(n); } } }
    const xs = fl.map((c) => c % W), ys = fl.map((c) => Math.floor(c / W));
    const x0 = Math.min(...xs), x1 = Math.max(...xs), y1 = Math.max(...ys);
    for (const c of fl) {
      const x = c % W, y = Math.floor(c / W), row = (y1 - y) % 2 === 0 ? 1 : 0;
      const t = x1 - x0 <= 1 ? tileAt(x === x0 ? quay : quayE, 0, 0) : tileAt(mp, x === x0 ? 1 : x === x1 ? 3 : 2, row);
      if (t < 0) continue;
      map.lowerTiles[c] = t; for (const L of [2, 3, 4] as const) setLayerTileAt(map, L, c, -1);
      nsN += 1;
    }
  }
  return { ns: nsN, ew };
}

type Pt = { x: number; y: number };
type Stair = Pt & { front: Pt; kind: string };
const DIR_OF = (from: Pt, to: Pt): "up" | "down" | "left" | "right" => {
  const dx = to.x - from.x, dy = to.y - from.y;
  return Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? "right" : "left") : dy < 0 ? "up" : "down";
};

/** 기본 시드: 7 고정이면 시드를 안 준 던전이 전부 같은 배치였다(2026-10-22 기준 시험). 맵 id·이름·맵 수로 정한다(같은 프로젝트 상태 = 같은 결과). */
function defaultSeed(draft: Project, args: Record<string, unknown>): number {
  if (Number.isInteger(args.seed)) return args.seed as number;
  const key = `${String(args.id ?? "")}|${String(args.name ?? "")}|${String(args.type ?? "")}|${Object.keys(draft.maps).length}`;
  let h = 2166136261;
  for (let i = 0; i < key.length; i += 1) h = Math.imul(h ^ key.charCodeAt(i), 16777619) >>> 0;
  return 1 + (h % 9973);
}

/** 계단 칸 이동 이벤트(계단 계약: 이벤트는 계단 그림 칸, 도착은 상대 계단 앞 칸에서 계단을 등지고). */
function stairEvent(draft: Project, map: GameMap, id: string, at: Stair, name: string, to: { mapId: string; land: Pt; facing: "up" | "down" | "left" | "right" }): void {
  const bump = at.kind === "door";
  const event: GameEvent = {
    id, x: at.x, y: at.y, trigger: { kind: "playerTouch" }, commands: [],
    pages: [{
      id: `${id}_page`, name, conditions: [], graphic: { transparent: true }, trigger: { kind: "playerTouch" },
      priority: bump ? "same" : "below", overlapForbidden: false, movement: { type: "fixed", speed: 3, frequency: 3 },
      commands: [...doorOpenCommands(draft, map, at), { kind: "transfer", mapId: to.mapId, x: to.land.x, y: to.land.y, direction: to.facing, fade: "black" } as Command],
    }],
  } as GameEvent;
  upsertEventIntoMap(map, event);
}

/**
 * gap 문(bd-dg-door-closed/open, #3283): 문 칸에 상태 짝 그림이 실려 있으면 들어가기 전에 문을 연다.
 * 타일셋의 닫힘/열림 키트 짝으로 찾으면(project/kitDoors) 그 문 그림으로 1×2 전체를 여는 연출(fx:door-open) + changeTile —
 * 런타임 이동은 이미 열린 키트 문에 연출을 겹치지 않는다. changeTile 은 세션에 남으니 한 번 연 문은 열린 채로 있다.
 * 키트를 못 찾고 조립기가 doorTiles 만 남긴 경우는 옛 명령(소리 + 위층 두 칸 changeTile). 그림 짝이 없는 옛 나무 문은 빈 목록.
 */
function doorOpenCommands(draft: Project, map: GameMap, at: Stair): Command[] {
  const kit = kitDoorOpenCommands(draft, map, at);
  if (kit.length) return kit;
  const dt = (at as Stair & { doorTiles?: { open: [number, number] } }).doorTiles;
  if (!dt) return [];
  return [
    { kind: "playAudio", resourceId: "cc0-se-osx-door-open", loop: false, channel: "se" } as Command,
    { kind: "changeTile", mapId: map.id, layer: "upper", x: at.x, y: at.y - 1, tile: dt.open[0] } as Command,
    { kind: "changeTile", mapId: map.id, layer: "upper", x: at.x, y: at.y, tile: dt.open[1] } as Command,
    { kind: "wait", ms: 250 } as Command,
  ];
}

/** 레버 퍼즐(같은 칩셋 안): 보물 방(없으면 보스방)으로 들어가는 통로 칸에 닫힌 쇠창살 문, 먼 곁방에 레버. 레버를 당기면 스위치가 켜지고 문이 사라진다. */
/** 쇠창살 이벤트가 문으로 읽히는 단면: 가로 한 줄(세로 단면은 옆으로 늘어선 창살 기둥이 된다)이고 양 끝 바깥이 벽. 2026-10-25 gate Sonnet: 트인 바닥에 선 세로 창살 기둥 = 「떠 있는 쇠창살」. */
function barsFitDoorway(draft: Project, map: GameMap, cells: readonly Pt[]): boolean {
  if (!cells.length || cells.some((p) => p.y !== cells[0]!.y)) return false;
  const y = cells[0]!.y, xs = cells.map((p) => p.x);
  return !isPassable(draft, map, Math.min(...xs) - 1, y) && !isPassable(draft, map, Math.max(...xs) + 1, y);
}
/**
 * 이 칸들을 막으면 길이 끊기나 — 막은 칸의 걸을 수 있는 이웃들이 (막은 칸을 지나지 않고는) 서로 닿지 않는가.
 * 왜(2026-11-15 확인 빌드 r5): 통로 상자가 없는 자연 굴에서 계획 자리 한 칸에만 바위가 서, 레버 없이 옆으로 돌아 상자·쉼터·보스에 닿았다.
 */
export function blockCutsPath(draft: Project, map: GameMap, cells: readonly Pt[]): boolean {
  const W = map.width, H = map.height, blocked = new Set(cells.map((p) => p.y * W + p.x));
  const open = (x: number, y: number): boolean => x >= 0 && y >= 0 && x < W && y < H && !blocked.has(y * W + x) && isPassable(draft, map, x, y);
  const STEPS = [[1, 0], [-1, 0], [0, 1], [0, -1]] as const;
  const around = [...new Set(cells.flatMap((p) => STEPS.filter(([dx, dy]) => open(p.x + dx, p.y + dy)).map(([dx, dy]) => (p.y + dy) * W + p.x + dx)))];
  if (around.length < 2) return false;
  const seen = new Uint8Array(W * H), queue = [around[0]!];
  seen[queue[0]!] = 1;
  while (queue.length) {
    const i = queue.pop()!, x = i % W, y = (i - x) / W;
    for (const [dx, dy] of STEPS) { const ni = (y + dy) * W + x + dx; if (open(x + dx, y + dy) && !seen[ni]) { seen[ni] = 1; queue.push(ni); } }
  }
  return around.some((i) => !seen[i]);
}
function placeLeverGate(draft: Project, map: GameMap, data: Record<string, unknown>, warnings: string[]): string {
  const lock = field(field(data, "population"), "lockedGate");
  const gate = asCell(lock);
  const planKey = asCell(field(lock, "keySpot"));
  if (!gate || !planKey) { warnings.push(`${map.name}: 레버 퍼즐 자리(잠긴 통로·열쇠 방)가 없는 배치라 레버를 두지 않았다 — 방을 늘리거나 vault 방을 넣는다.`); return ""; }
  // 쇠창살은 통로 폭 전체를 막는다 — 3칸 통로 가운데 한 칸에만 두면 레버 없이 옆으로 지나갔다(2026-10-23 dg-r2 VQA).
  const corr = list(data, "corridors").find((v) => { const x = Number(field(v, "x")), y = Number(field(v, "y")), w = Number(field(v, "w")), h = Number(field(v, "h")); return gate.x >= x && gate.x < x + w && gate.y >= y && gate.y < y + h; });
  const across: Pt[] = !corr ? [gate] : (text(corr, "dir") === "N" || text(corr, "dir") === "S")
    ? Array.from({ length: Number(field(corr, "w")) }, (_, k) => ({ x: Number(field(corr, "x")) + k, y: gate.y }))
    : Array.from({ length: Number(field(corr, "h")) }, (_, k) => ({ x: gate.x, y: Number(field(corr, "y")) + k }));
  const barCells = across.filter((c) => (c.x === gate.x && c.y === gate.y) || (isPassable(draft, map, c.x, c.y) && !map.events.some((e) => e.x === c.x && e.y === c.y)));
  // 막이가 길을 끊지 못하는 자리(넓은 바닥)는 이 경로를 접는다 — placeChokeLever 가 실제로 끊기는 좁은 목을 찾는다.
  if (!blockCutsPath(draft, map, barCells)) { warnings.push(`${map.name}: 잠긴 통로 자리의 막이가 길을 끊지 못한다(옆으로 돌아간다) — 다른 좁은 목을 찾는다.`); return ""; }
  // 관문이 말한 대로 갈라놓는가(2026-11-15): 계획 자리(population.lockedGate)를 그대로 믿으면 고리 통로로 돌아가는 관문, 관문 너머 방에 선 레버가 나왔다.
  // 입구에서 관문을 닫은 채 물을 채워, 닫으면 못 가는 방이 하나는 있어야 하고(없으면 이 목은 관문이 아니다) 레버는 닫힌 쪽에서 닿는 칸에만 선다.
  const start = asCell(field(field(data, "entryStair"), "front")) ?? asCell(field(data, "entrance"));
  const W = map.width;
  const closed = start ? floodFrom(draft, map, start, new Set(barCells.map((c) => c.y * W + c.x))) : null;
  const near = (c: Pt): boolean => !closed || closed[c.y * W + c.x] === 1;
  const rooms = list(data, "rooms");
  const roomBox = (v: unknown) => ({ x: Number(field(v, "x")), y: Number(field(v, "y")), w: Number(field(v, "w")), h: Number(field(v, "h")) });
  if (closed && start) {
    const full = floodFrom(draft, map, start, new Set());
    const cut = rooms.some((v) => { const spots = asRoom(v)?.spots ?? []; return spots.some((c) => full[c.y * W + c.x]) && !spots.some((c) => closed[c.y * W + c.x]); });
    if (!cut) { warnings.push(`${map.name}: 잠긴 통로를 막아도 그 너머 방에 다른 길로 닿는다 — 다른 좁은 목을 찾는다.`); return ""; }
  }
  // 레버는 그 방 북쪽 벽 바로 앞 칸으로 옮긴다 — 방 한가운데 바닥에 선 작은 레버가 소품 사이에 묻혀 조수가 「레버가 안 보인다」며 던전을 세 번 다시 지었다(2026-10-23 dg-r2 puzzle).
  const inBox = (v: unknown, c: Pt) => { const b = roomBox(v); return c.x >= b.x && c.x < b.x + b.w && c.y >= b.y && c.y < b.y + b.h; };
  const freeSpot = (c: Pt) => near(c) && isPassable(draft, map, c.x, c.y) && !map.events.some((e) => Math.abs(e.x - c.x) + Math.abs(e.y - c.y) <= 1);
  // 계획한 열쇠 방이 관문 너머면 닫힌 쪽에서 닿는 가장 깊은 방(입구 방은 마지막)으로 옮긴다.
  const plannedRoom = rooms.find((v) => inBox(v, planKey));
  const keyRoom = plannedRoom && (near(planKey) || (asRoom(plannedRoom)?.spots ?? []).some(freeSpot)) ? plannedRoom
    : [...rooms].reverse().filter((v) => (asRoom(v)?.spots ?? []).some(freeSpot)).sort((a, b) => Number(text(a, "kind") === "entrance") - Number(text(b, "kind") === "entrance"))[0];
  const keySpots = keyRoom ? (asRoom(keyRoom)?.spots ?? []).filter(freeSpot) : [];
  const anchor = keyRoom === plannedRoom && near(planKey) ? planKey : keySpots[0];
  if (!keyRoom || !anchor) { warnings.push(`${map.name}: 관문을 닫은 채 닿는 레버 자리가 없다 — 다른 좁은 목을 찾는다.`); return ""; }
  const wallFront = keySpots.filter((c) => c.y === Number(field(keyRoom, "y")));
  const key = wallFront.sort((a, b) => Math.abs(a.x - anchor.x) - Math.abs(b.x - anchor.x))[0] ?? anchor;
  if (map.events.some((e) => (e.x === gate.x && e.y === gate.y) || (e.x === key.x && e.y === key.y))) { warnings.push(`${map.name}: 레버·창살 자리에 이미 이벤트가 있다`); return ""; }
  const sw = `sw_${map.id}_lever`;
  ensureNamedSwitch(draft, sw, `${map.name}: 레버 당김(쇠창살 열림)`);
  const rock = leverGateStyle(String(field(data, "type")), field(data, "gateStyle")) === "rock";
  // 그림·막기는 공용 도우미가 한다(지은 던전 = 쇠창살문 타일 키트 + 보이지 않는 문 이벤트, 자연 굴 = 바위 이벤트).
  // 키트가 안 들어가는 단면(동서 통로의 세로 단면 등)이면 이 경로를 접고 placeChokeLever 가 다른 목을 찾는다.
  // 쇠창살문 키트가 안 들어가는 단면이면 옛 쇠창살 이벤트로 물러선다 — 접으면 탑 레버가 6/10 → 3/10 으로 줄었다(2026-10-25).
  const block = placeLeverBlock(draft, map, String(field(data, "type")), barCells, sw, null, field(data, "gateStyle"))
    ?? (field(data, "gateStyle") === undefined && leverGateStyle(String(field(data, "type"))) === "portcullis" && barsFitDoorway(draft, map, barCells) ? placeLeverBlock(draft, map, String(field(data, "type")), barCells, sw, null, "bars") : null);
  if (!block) { warnings.push(`${map.name}: 잠긴 통로 단면에 쇠창살문 키트가 들어가지 않는다 — 다른 좁은 목을 찾는다.`); return ""; }
  // gap 벽걸이 레버(#3283): 레버 칸 바로 북쪽 벽 앞면에 걸고 벽을 보고 조사한다. 그림·벽이 없으면 바닥에 옛 캐릭터 레버.
  // 벽 레버 후보: 열쇠 방 상자 안 모든 바닥 칸(북쪽이 벽인 칸 먼저, 계획 자리에 가까운 순)
  const roomCells: Pt[] = [];
  if (keyRoom) { const rx = Number(field(keyRoom, "x")), ry = Number(field(keyRoom, "y")), rw = Number(field(keyRoom, "w")), rh = Number(field(keyRoom, "h"));
    for (let y = ry; y < ry + rh; y += 1) for (let x = rx; x < rx + rw; x += 1) if (near({ x, y }) && isPassable(draft, map, x, y) && !map.events.some((e) => Math.abs(e.x - x) + Math.abs(e.y - y) <= 1)) roomCells.push({ x, y }); }
  roomCells.sort((a, b) => Math.hypot(a.x - key.x, a.y - key.y) - Math.hypot(b.x - key.x, b.y - key.y));
  const placedLever = placeLever(draft, map, [...wallFirst(draft, map, roomCells), key], `ev_${map.id}_lever`, "레버", sw,
    [...block.openCommands, { kind: "text", body: rock ? "쿠르릉. 어디선가 바위가 굴러가는 소리가 울린다." : "어디선가 쇠창살이 올라가는 소리가 울린다." } as Command], "녹슨 레버다. 힘껏 당긴다.", "레버는 이미 당겨져 있다.");
  if (!placedLever) { warnings.push(`${map.name}: 레버 자리를 못 찾았다`); return ""; }
  const at = placedLever.at;
  return `레버 퍼즐: ${placedLever.wall ? "벽 " : ""}레버 (${at.x},${at.y}${placedLever.wall ? " — 그 아래 칸에서 벽을 보고 조사" : ""}) → ${block.tiles ? "쇠창살문(타일 키트 — 문간 이벤트 " : "쇠창살 "}${block.cells.map((c) => `(${c.x},${c.y})`).join(" ")}${block.tiles ? ")" : "(통로 폭 전체)"} 스위치 ${sw}. 레버는 한 칸짜리 벽 레버 그림이 정상이다 — 다시 짓거나 다른 칩셋의 레버 기물을 찍지 않는다`;
}

/** 층 하나를 채운다(rpg): 계획된 자리의 보이는 적·상자, 보스방 수호자/층 수문장, 보스 앞 방의 회복 세이브 포인트. 실패한 자리는 경고로 넘긴다. */
function populateFloor(draft: Project, mapId: string, data: Record<string, unknown>, troops: ReturnType<typeof pickTroops>, role: { boss: boolean; guardian: boolean; rest: boolean }, salt: number, warnings: string[]): { line: string; placed: { enemies: number; chests: number; boss: number; guardian: number; save: number } } {
  const map = draft.maps[mapId]!;
  const rooms = list(data, "rooms").map(asRoom).filter((r): r is Room => !!r);
  const anchors = field(data, "anchors");
  const bossId = text(anchors, "boss"), vaultId = text(anchors, "treasure");
  const population = field(data, "population");
  const planned = (k: string): Array<Pt & { room?: string }> => list(population, k).flatMap((v) => { const c = asCell(v); if (!c) return []; const room = text(v, "room"); return [room ? { ...c, room } : c]; });
  const bossRoom = rooms.find((r) => r.id === bossId) ?? (role.guardian || role.boss ? rooms[rooms.length - 1] : undefined);
  // 쉼터는 방이 많은 층(5+)·여러 층의 마지막 층에만 — 작은 동굴에 세이브 결정이 서면 어색하다.
  const restRoom = role.rest && bossRoom ? rooms.find((r) => r.id === bossRoom.from && r.id !== vaultId) : undefined;
  const free = (c: Pt): boolean => isPassable(draft, map, c.x, c.y) && !map.events.some((e) => Math.abs(e.x - c.x) + Math.abs(e.y - c.y) <= 1);
  const attempt = (label: string, fn: () => void): boolean => {
    try { fn(); return true; } catch (error) { if (error instanceof ToolError) { warnings.push(`${map.name}: ${label} — ${error.message}`); return false; } throw error; }
  };
  // 길을 막는 것(상자 = 늘 막는 이벤트, 쉼터 결정 = 막힌 타일 키트)은 놓은 뒤에도 입구에서 전에 닿던 곳에 다 닿아야 한다 — 아니면 되돌리고 다음 자리.
  const startCell = asCell(field(field(data, "entryStair"), "front")) ?? asCell(field(data, "entrance"));
  const guarded = (label: string, fn: () => void): boolean => {
    const before = startCell ? solidFlood(draft, map, startCell) : null;
    const snap = { events: [...map.events], lower: map.lowerTiles.slice(), upper: map.upperTiles.slice(), lo2: map.lowerOverlayTiles?.slice(), up2: map.upperOverlayTiles?.slice() };
    if (!attempt(label, fn)) return false;
    if (!before || !startCell || keepsReach(draft, map, startCell, before)) return true;
    map.events = snap.events;
    for (let i = 0; i < snap.lower.length; i += 1) { map.lowerTiles[i] = snap.lower[i]!; map.upperTiles[i] = snap.upper[i]!; }
    if (snap.lo2 && map.lowerOverlayTiles) for (let i = 0; i < snap.lo2.length; i += 1) map.lowerOverlayTiles[i] = snap.lo2[i]!;
    if (snap.up2 && map.upperOverlayTiles) for (let i = 0; i < snap.up2.length; i += 1) map.upperOverlayTiles[i] = snap.up2[i]!;
    return false;
  };
  const out: string[] = [];
  const foes: string[] = [];
  if (troops.field.length) {
    // 보이는 적은 다른 이벤트(이동·순간이동·함정·표지) 2칸 안에 못 선다(place_field_enemy 규칙) — 미리 걸러 경고·빈자리를 줄인다.
    const foeFree = (c: Pt): boolean => free(c) && !map.events.some((e) => Math.max(Math.abs(e.x - c.x), Math.abs(e.y - c.y)) <= 2);
    planned("enemies").filter((e) => e.room !== bossRoom?.id && e.room !== restRoom?.id && foeFree(e)).slice(0, 4).forEach((e, i) => {
      if (!foeFree(e)) return;
      const troopId = troops.field[(i + salt) % troops.field.length]!;
      // 적 이름을 좌표에 붙인다 — 이름이 없으면 조수가 「박쥐는 없다」고 답했다(dt r2 cave-a, 실제로는 박쥐 둘).
      const names = (draft.database.troops.find((t) => t.id === troopId)?.members ?? []).map((m) => draft.database.enemies.find((x) => x.id === m.enemyId)?.name).filter(Boolean);
      if (attempt(`보이는 적 (${e.x},${e.y})`, () => placeRoamer(draft, { mapId, x: e.x, y: e.y, troopId, behavior: "patrol", id: `ev_${mapId}_foe${i + 1}` }, i % 2 === 1))) foes.push(`(${e.x},${e.y})${names.length ? ` ${[...new Set(names)].join("·")}` : ""}`);
    });
  } else warnings.push(`${map.name}: 데이터베이스에 적 그룹이 없어 보이는 적을 두지 않았다 — upsert_troop 뒤 troops 로 다시 짓거나 place_field_enemy.`);
  if (foes.length) out.push(`보이는 적 ${foes.join(" ")}`);
  // 상자: 보물 방이 먼저(보물 방이 빈 방으로 읽히지 않게), 그다음 곁방 하나.
  // 둘째 상자는 보스로 가는 길 위 방(입구→보스방 조상 방)에 둔다 — 두 상자가 모두 보스방 뒤 보물 방에 있으면 「가는 길 중간 보물」 요청이
  // 안 읽혔다(2026-10-23 dg2-r1 boss-run VQA). 계획 자리가 길 위에 없으면 보스 앞 방(쉼터 아님)의 자리를 하나 더 후보로 넣는다.
  const byId = new Map(rooms.map((r) => [r.id, r] as const));
  const onRoute = new Set<string>();
  for (let r = bossRoom ? byId.get(bossRoom.from ?? "") : undefined, guard = 0; r && guard < 40; r = byId.get(r.from ?? ""), guard += 1) onRoute.add(r.id);
  const behindBoss = (id: string | undefined): boolean => { for (let r = byId.get(id ?? ""), guard = 0; r && guard < 40; r = byId.get(r.from ?? ""), guard += 1) if (r.id === bossRoom?.id) return true; return false; };
  const routeExtra: Array<Pt & { room?: string }> = [...onRoute].map((id) => byId.get(id)!).filter((r) => r.kind !== "entrance" && r.id !== restRoom?.id)
    .flatMap((r) => [...(r.chestSpots ?? []), ...r.spots.slice(-2)].slice(0, 2).map((c) => ({ ...c, room: r.id })));
  const chestRank = (c: { room?: string }): number => (c.room === vaultId ? 0 : onRoute.has(c.room ?? "") ? 1 : behindBoss(c.room) ? 3 : 2);
  const chestPlan = [...planned("chests"), ...routeExtra].sort((a, b) => chestRank(a) - chestRank(b));
  let routeChest = false;
  const chests: string[] = [];
  for (const c of chestPlan) {
    if (chests.length >= 2) break;   // 같은 그림 조사물 3개부터 린트가 「임시 표식」으로 본다
    if (!free(c)) continue;
    // 보물 방 상자 하나 다음엔 길 위 상자를 먼저 기다린다(길 위 후보가 있으면 다른 곁방은 건너뛴다).
    if (chests.length === 1 && !routeChest && chestRank(c) !== 1 && chestPlan.some((q) => chestRank(q) === 1 && free(q))) continue;
    if (chestRank(c) === 1) routeChest = true;
    if (guarded(`상자 (${c.x},${c.y})`, () => nested(draft, "place_chest", { mapId, x: c.x, y: c.y, id: `ev_${mapId}_chest${chests.length + 1}`, name: c.room === vaultId ? "보물상자" : "던전 상자", contents: chestLoot(draft, salt * 5 + chests.length) }))) chests.push(`(${c.x},${c.y})`);
  }
  if (chests.length) out.push(`상자 ${chests.join(" ")}`);
  const guard = (troopId: string | undefined, id: string, label: string): boolean => {
    if (!bossRoom || !troopId) { warnings.push(`${map.name}: ${label} 자리를 찾지 못했다(${!troopId ? "적 그룹 없음" : "보스방 없음"})`); return false; }
    for (const at of bossRoom.spots.filter(free).slice(0, 4)) {
      if (attempt(`${label} (${at.x},${at.y})`, () => nested(draft, "place_field_enemy", { mapId, x: at.x, y: at.y, troopId, behavior: "stationary", canEscape: false, alert: "anger", id }))) { out.push(`${label} 「${draft.database.troops.find((t) => t.id === troopId)?.name ?? troopId}」(${troopId}) (${at.x},${at.y})`); return true; }
    }
    return false;
  };
  let bosses = 0;
  if (role.boss) bosses = guard(troops.boss, `ev_${mapId}_boss`, "보스") ? 1 : 0;
  else if (role.guardian) bosses = guard(troops.midBoss, `ev_${mapId}_guardian`, "층 수문장") ? 1 : 0;
  let saves = 0;
  if (restRoom) {
    // 맵 칩셋에 받침 위 수정(세이브 받침) 키트가 있으면 그 그림으로 세운다 — 없으면 옛 크리스탈 걷기 칩.
    // 옛 칩(보라 바위 같은 수정이 맥동)은 버들항 던전에서 층마다 「움직이는 바위」로 읽혔다(2026-10-30 사용자).
    const pedestal = saveCrystalKit(draft, map);
    const fitsPedestal = (c: Pt): boolean => !!pedestal && c.y - (pedestal.height - 1) >= 0
      && Array.from({ length: pedestal.height - 1 }, (_, k) => ({ x: c.x, y: c.y - 1 - k })).every((p) => isPassable(draft, map, p.x, p.y) && (map.upperTiles[p.y * map.width + p.x] ?? -1) < 0 && !map.events.some((e) => e.x === p.x && e.y === p.y));
    // 자리 후보: 받침 키트가 들어가는 자리들 먼저, 그다음 옛 결정 자리 — 길을 끊는 자리(한 칸 목)는 guarded 가 되돌리고 다음 후보로 간다.
    const kitSpots = pedestal && pedestal.width === 1 ? restRoom.spots.filter((c) => free(c) && fitsPedestal(c)) : [];
    const tries: { at: Pt; args: Record<string, unknown> }[] = [
      ...kitSpots.map((c) => ({ at: c, args: { mapId, x: c.x, y: c.y - (pedestal!.height - 1), objectId: `kit:${map.tilesetId}/${pedestal!.id}`, heal: true, name: "쉼터 결정", id: `ev_${mapId}_rest` } })),
      ...restRoom.spots.filter(free).map((c) => ({ at: c, args: { mapId, x: c.x, y: c.y, heal: true, name: "쉼터 결정", id: `ev_${mapId}_rest` } })),
    ];
    for (const { at, args } of tries) {
      if (!free(at)) continue;
      if (guarded(`세이브 포인트 (${at.x},${at.y})`, () => nested(draft, "place_savepoint", args))) { out.push(`쉼터(회복 세이브) ${restRoom.id} (${at.x},${at.y})`); saves = 1; break; }
    }
  }
  return { line: out.join(" · "), placed: { enemies: foes.length, chests: chests.length, boss: role.boss ? bosses : 0, guardian: role.boss ? 0 : bosses, save: saves } };
}

/** 맵 칩셋의 세이브 받침 키트(받침 위 수정·세이브 수정). 버들항 = bd-pick-dungeon-theme-crystal-pedestal. 없으면 undefined. */
function saveCrystalKit(draft: Project, map: GameMap): { id: string; width: number; height: number } | undefined {
  const kits = (readTileset(draft.tilesets, map.tilesetId) as { structureKits?: readonly { id?: unknown; width?: unknown; height?: unknown }[] } | undefined)?.structureKits ?? [];
  const hit = kits.find((k) => typeof k.id === "string" && /crystal-pedestal|save-(?:point|crystal|pedestal)/i.test(k.id));
  return hit && Number.isInteger(hit.width) && Number.isInteger(hit.height) ? { id: hit.id as string, width: hit.width as number, height: hit.height as number } : undefined;
}

const FLOOR_NAME = (base: string, dir: "down" | "up", k: number, n: number): string => (n === 1 ? base : `${base} ${dir === "down" ? `지하 ${k}층` : `${k}층`}`);
/**
 * 탑 한 층(성 문법, 좁은 둥근 층): 아래 둥근 층계참 → 위 둥근 큰 방(북쪽 벽에 다음 층 계단). 꼭대기 층은 둥근 보스방 + 곁의 작은 보물 방.
 * 2026-10-23(assistant-dungeons-2): 옛 층은 홀 양옆으로 곁방을 단 43×32 판이라 「탑이 아니라 넓은 지하 감옥」으로 읽혔다(VQA). 층마다 크기·계단 쪽을 바꾼다.
 */
export const TOWER_FLOOR_SHAPES = ["ring", "gallery", "cross", "spiral", "twin"] as const;
export const TOWER_TOP_SHAPES = ["ring", "hall", "observatory"] as const;
export type TowerFloorShape = (typeof TOWER_FLOOR_SHAPES)[number] | (typeof TOWER_TOP_SHAPES)[number];
const towerHash = (seed: number, n: number): number => {
  let x = (Math.imul(seed, 1000003) + Math.imul(n, 7919)) | 0;
  x ^= x >>> 15; x = Math.imul(x, 0x2c1b3c6d); x ^= x >>> 12; x = Math.imul(x, 0x297a2d39); x ^= x >>> 15;
  return (x >>> 0) / 4294967296;
};
/** 층마다 꼴: 준 것은 그대로, 안 준 층은 씨앗으로 고르되 바로 아래층과 같은 꼴은 피한다(2026-10-24 「3층 탑이 늘 같은 판」). */
export function towerFloorShapes(floors: number, seed: number, asked: readonly unknown[] = []): TowerFloorShape[] {
  const out: TowerFloorShape[] = [];
  for (let k = 1; k <= floors; k++) {
    const top = k === floors;
    const pool: readonly TowerFloorShape[] = top ? TOWER_TOP_SHAPES : TOWER_FLOOR_SHAPES;
    const want = asked[k - 1];
    if (typeof want === "string" && (pool as readonly string[]).includes(want)) { out.push(want as TowerFloorShape); continue; }
    const choices = pool.filter((sh) => sh !== out[k - 2]);
    // 이웃 시드끼리 같은 층이 같은 꼴이 되지 않게: 시드 순서로 돌아가며 고르고(층마다 출발점을 해시로 어긋냄), 아래층과 같으면 다음 것(2026-10-27 themes audit tower 「두 시드 2층이 같은 판」).
    const start = Math.floor(towerHash(0, 31 + k) * pool.length);
    let pickI = (((seed + start) % pool.length) + pool.length) % pool.length;
    if (pool[pickI] === out[k - 2]) pickI = (pickI + 1) % pool.length;
    out.push(choices.includes(pool[pickI]!) ? pool[pickI]! : choices[0]!);
  }
  return out;
}
/**
 * 탑 한 층(성 문법, 좁은 둥근 층). 다음 층 계단은 가장 깊은 방(링이면 12칸 계단 링)이다.
 * 2026-10-23(assistant-dungeons-2): 옛 층은 홀 양옆으로 곁방을 단 43×32 판이라 「탑이 아니라 넓은 지하 감옥」으로 읽혔다(VQA).
 * 2026-10-24: 층 꼴을 고른다 — ring 둥근 큰 방 · gallery 긴 회랑 끝 링 · cross 가운데 홀 사방 곁방 · spiral 돌아 오르는 작은 방 사슬 · twin 양 날개 방.
 * 꼭대기: ring 둥근 보스방 · hall 긴 알현 회랑 끝 보스방 · observatory 링 보스방 양옆 보물 방.
 */
/**
 * 층마다 계단방 표지(2026-10-31 fs2 B10 「하늘탑 1~4층이 같은 둥근 계단방」): 중간 층 계단방의 쓰임을 층마다 돌린다 —
 * library 서고 · shrine 마법진 방 · storage 연금 공방 · hall 별 관측실. 이웃 층은 늘 다르다(시드로 출발점만 어긋남). 꼭대기 층은 보스방이라 표지를 쓰지 않는다.
 */
export const TOWER_LANDMARKS = ["library", "shrine", "storage", "hall"] as const satisfies readonly DungeonRoomKind[];
export type TowerLandmark = (typeof TOWER_LANDMARKS)[number];
export interface TowerFloorPlan { shape: TowerFloorShape; landmark: TowerLandmark; ringStair: boolean }
/**
 * 탑 층 계획: 꼴 + 계단방 표지 + 계단방 윤곽. 계단방이 늘 같은 12칸 링(계단 링 키트)이라 꼴(cross·twin·spiral)을 바꿔도
 * 층마다 같은 둥근 방이 위에 찍혔다. 링 계단방은 한 층 걸러 쓰고(꼭대기가 링이면 그 아래층은 팔각 홀), 나머지 층은 넓은 팔각·반원 홀에서 북벽 계단으로 오른다.
 */
export function towerFloorPlans(floors: number, seed: number, asked: readonly unknown[] = []): TowerFloorPlan[] {
  const shapes = towerFloorShapes(floors, seed, asked);
  const start = Math.floor(towerHash(seed, 61) * TOWER_LANDMARKS.length);
  const ring: boolean[] = new Array(floors).fill(false);
  ring[floors - 1] = shapes[floors - 1] === "ring";
  for (let k = floors - 2; k >= 0; k -= 1) ring[k] = !ring[k + 1];
  // 링 계단방은 바닥 대부분이 링 그림이라 큰 기물(마법진·연금로)이 앉지 못한다 — 링 층은 서고·관측실, 팔각 홀 층은 마법진 방·연금 공방을 번갈아 준다.
  // 링 여부가 층마다 번갈으므로 이웃 층의 표지는 늘 다르다.
  const ringPool: TowerLandmark[] = start % 2 ? ["hall", "library"] : ["library", "hall"];
  const hallPool: TowerLandmark[] = start >= 2 ? ["storage", "shrine"] : ["shrine", "storage"];
  let nr = 0, nh = 0;
  return shapes.map((shape, i) => ({ shape, landmark: ring[i] ? ringPool[nr++ % 2]! : hallPool[nh++ % 2]!, ringStair: ring[i]! }));
}
function towerRooms(top: boolean, k: number, seed = 0, shape: TowerFloorShape = "ring", plan?: Pick<TowerFloorPlan, "landmark" | "ringStair">): DungeonRoomInput[] {
  const h = (n: number) => towerHash(seed, n);
  const landW = 9 + (h(k) < 0.5 ? 0 : 2);
  const landing: DungeonRoomInput = k === 1 && !top ? { id: "gate", kind: "entrance", w: 13, h: 6, shape: "apse" } : { id: "landing", kind: "entrance", w: landW, h: 6, shape: "round" };
  const from = landing.id!;
  const side = h(k + 11) < 0.5 ? "W" : "E";
  const other = side === "W" ? "E" : "W";
  if (top) {
    const big = h(99) < 0.6;
    if (shape === "hall") return [landing, { id: "gallery", kind: "hall", w: 12, h: 5, from, dir: "N", shift: 0, len: 3 }, { id: "throne", kind: "boss", w: 10, h: 7, from: "gallery", dir: "N", shift: 0, len: 3, shape: "round" }];
    // 링(gap 탑 링 키트)은 남·북 문만 있어 동·서 곁방이 닿지 않았다(시드 1·10·18·19 「닿지 않는 방 vault_w, vault_e」) — 관측실 보스방은 둥근 방으로.
    if (shape === "observatory") return [landing, { id: "throne", kind: "boss", w: 10, h: 8, from, dir: "N", shift: 0, len: 4, shape: "round" },
      { id: "vault_w", kind: "vault", w: 6, h: 5, from: "throne", dir: "W", shape: "round" }, { id: "vault_e", kind: "storage", w: 6, h: 5, from: "throne", dir: "E", shape: "round" }];
    const study: DungeonRoomInput[] = h(k + 7) < 0.55 ? [{ id: "study", kind: h(k + 3) < 0.5 ? "library" : "storage", w: 7, h: 6, from, dir: side, shape: "round" }] : [];
    return [landing, { id: "throne", kind: "boss", w: big ? 10 : 8, h: big ? 8 : 6, from, dir: "N", shift: 0, len: 4, shape: "ring" }, ...study];
  }
  // 계단방: 링(12칸 계단 링 키트) 또는 넓은 팔각·반원 홀(북벽 계단). 쓰임(kind)은 층 표지 — 꾸미기(dressTower)가 서고·마법진·공방·관측실로 다르게 채운다.
  const landmark: DungeonRoomKind = plan?.landmark ?? "hall";
  const ringStair = plan?.ringStair ?? true;
  const ring = (id: string, parent: string): DungeonRoomInput => ringStair
    ? { id, kind: landmark, w: 10, h: 8, from: parent, dir: "N", shift: 0, len: 4, shape: "ring" }
    : { id, kind: landmark, w: h(k + 23) < 0.5 ? 13 : 11, h: h(k + 29) < 0.5 ? 7 : 8, from: parent, dir: "N", shift: [0, -3, 3][Math.floor(h(k + 37) * 3)]!, len: 3, shape: h(k + 41) < 0.5 ? "round" : "apse" };
  switch (shape) {
    case "gallery":
      return [landing, { id: "gallery", kind: "hall", w: 14, h: 5, from, dir: "N", shift: 0, len: 3 }, ring("hall", "gallery")];
    case "cross":
      return [landing, { id: "hub", kind: "hall", w: 9, h: 7, from, dir: "N", shift: 0, len: 3, shape: "round" }, ring("hall", "hub"),
        { id: "study", kind: "library", w: 7, h: 6, from: "hub", dir: side, shape: "round" }, { id: "store", kind: "storage", w: 7, h: 6, from: "hub", dir: other, shape: "round" }];
    case "spiral":
      return [landing, { id: "turn1", kind: "storage", w: 7, h: 6, from, dir: side, shape: "round" }, { id: "turn2", kind: "library", w: 7, h: 6, from: "turn1", dir: "N", shape: "round" }, ring("hall", "turn2")];
    case "twin":
      return [landing, ring("hall", from), { id: "wing_a", kind: "library", w: 7, h: 6, from, dir: side, shape: "round" }, { id: "wing_b", kind: h(k + 5) < 0.5 ? "storage" : "library", w: 7, h: 6, from, dir: other, shape: "round" }];
    default: {
      const study: DungeonRoomInput[] = h(k + 7) < 0.55 ? [{ id: "study", kind: h(k + 3) < 0.5 ? "library" : "storage", w: 7, h: 6, from, dir: side, shape: "round" }] : [];
      return [landing, ring("hall", from), ...study];
    }
  }
}

/** 채우기 적 그룹: 준 것은 그대로, 안 준 역할은 던전 주제(dungeonThemeTroops.ts)의 그림으로 만든다 — 세기는 원래 고르던 그룹에 맞춘다. */
export function themedTroops(draft: Project, args: Record<string, unknown>, inferFromTitle?: boolean): ReturnType<typeof pickTroops> & { theme: string } {
  const base = pickTroops(draft, args.troops);
  const given = (args.troops && typeof args.troops === "object" ? args.troops : {}) as Record<string, unknown>;
  const known = (id: unknown) => typeof id === "string" && draft.database.troops.some((t) => t.id === id);
  const theme = dungeonTheme(args, inferFromTitle);
  const givenField = Array.isArray(given.field) && given.field.some(known);
  const field = givenField ? base.field : [0, 1].map((i) => ensureThemeTroop(draft, theme, "field", base.field[i % base.field.length], i)).filter((v): v is string => !!v);
  return {
    field: field.length ? [...new Set(field)] : base.field,
    midBoss: known(given.midBoss) ? base.midBoss : ensureThemeTroop(draft, theme, "midBoss", base.midBoss) ?? base.midBoss,
    boss: known(given.boss) ? base.boss : ensureThemeTroop(draft, theme, "boss", base.boss) ?? base.boss,
    theme: theme.label,
  };
}

/** 바깥 출구를 단다: 요청이 온 맵이 있으면 그 맵과 양방향으로 잇고, 없으면 1층 입구 계단에 자리표시 출구 이벤트를 둔다(link_world_entrance 가 나중에 덮는다). */
function attachDefaultExit(draft: Project, mapId: string, data: Record<string, unknown>, sourceId: string | undefined, warnings: string[]): string {
  const map = draft.maps[mapId]!;
  const stair = data.entryStair as Stair | null;
  if (!stair) { warnings.push(`${map.name}: 입구 계단 자리가 없어 바깥 출구를 달지 못했다 — link_world_entrance 로 잇는다.`); return ""; }
  if (sourceId) {
    const src = draft.maps[sourceId]!;
    const origin = draft.startMapId === sourceId ? draft.startPos : { x: Math.floor(src.width / 2), y: Math.floor(src.height / 2) };
    // 문 자리는 정본 pickDungeonGateSpot(갱구가 맞는 칸 → 가장자리 길 끝)에서 시작점(또는 가운데)과 가까운 순으로.
    // 못 찾으면 옛 규칙: 시작점에서 가장 가까운, 이벤트 없고 아래 칸도 걸을 수 있는 칸.
    const near = (c: Pt) => { const d = Math.abs(c.x - origin.x) + Math.abs(c.y - origin.y); return d < 2 ? 999 : d; };
    let best: Pt | null = pickDungeonGateSpot(draft, src, near) ?? null;
    if (!best) {
      let bd = Infinity;
      for (let y = 1; y < src.height - 1; y += 1) for (let x = 1; x < src.width - 1; x += 1) {
        if (!isPassable(draft, src, x, y) || !isPassable(draft, src, x, y + 1) || src.events.some((e) => Math.abs(e.x - x) + Math.abs(e.y - y) <= 1)) continue;
        const d = Math.abs(x - origin.x) + Math.abs(y - origin.y);
        if (d >= 2 && d < bd) { bd = d; best = { x, y }; }
      }
    }
    if (best) {
      try {
        const link = linkEntranceInDraft(draft, { fromMapId: sourceId, x: best.x, y: best.y, toMapId: mapId });
        return `바깥 출구: 요청이 온 맵 ${src.name}(${link.fromGate.x},${link.fromGate.y}) ↔ 이 던전 입구 계단을 양방향으로 이었다(entrance 를 안 줘서 기본으로 이었다 — 다른 곳과 이으려면 link_world_entrance).`;
      } catch (error) {
        if (!(error instanceof ToolError)) throw error;
        warnings.push(`${map.name}: 요청이 온 맵 ${src.name} 과 출구를 잇지 못했다(${error.message}) — 자리표시 출구를 두었다.`);
      }
    }
  }
  const id = `ev_${mapId}_exit_placeholder`;
  const bump = stair.kind === "door";
  upsertEventIntoMap(map, {
    id, name: "던전 출구", x: stair.x, y: stair.y, trigger: { kind: bump ? "action" : "playerTouch" }, commands: [],
    pages: [{
      id: `${id}_page`, name: "바깥 출구(연결 대기)", conditions: [], graphic: { transparent: true }, trigger: { kind: bump ? "action" : "playerTouch" },
      priority: bump ? "same" : "below", overlapForbidden: false, movement: { type: "fixed", speed: 3, frequency: 3 },
      commands: [{ kind: "text", body: bump ? "바깥으로 나가는 문이다. 아직은 열리지 않는다." : "바깥으로 이어지는 계단이다. 아직은 나갈 수 없다." } as Command],
    }],
  } as GameEvent);
  return `바깥 출구: 1층 입구 ${bump ? "문" : "계단"} (${stair.x},${stair.y}) 에 자리표시 출구(${id})를 두었다 — 이어질 바깥 맵이 없다(요청이 온 맵이 비었거나 이 던전 자신). 마을·필드가 생기면 link_world_entrance({worldMapId:<바깥 맵>, links:[{x,y, toMapId:"${mapId}"}]}) 로 잇는다(자리표시는 자동으로 바뀐다).`;
}

/**
 * 세계 뼈대 맵: build_world 가 만든 빈 장소 맵이라 세계 문(ev_world_gate*)만 있고 다른 내용이 없다.
 * 그 문 때문에 «이미 내용이 있다»로 거절하면 팀 첫 MVP 의 숲·동굴 담당이 생성기 없이 손으로 깔았다
 * (2026-11-24 team-mvp-revive 실측: 숲 담당 22분·오류 17). 문을 잠시 떼고 지은 뒤 다시 놓는다.
 */
function takeWorldSkeletonGates(draft: Project, mapId: unknown): GameEvent[] {
  const map = typeof mapId === "string" ? draft.maps[mapId] : undefined;
  if (!map || map.events.length === 0 || (map.structurePlacements?.length ?? 0) > 0) return [];
  const gate = (event: GameEvent) => event.id.startsWith("ev_world_gate") && (event.pages ?? []).some((page) => page.commands.some((command) => command.kind === "transfer"));
  if (!map.events.every(gate) || !isBlankMap({ ...map, events: [] })) return [];
  const gates = map.events;
  map.events = [];
  return gates;
}

/** 뗀 세계 문을 새 던전에 다시 놓는다: 첫 문은 입구 계단·문, 나머지는 입구에서 가장 먼 바닥(서로 떨어지게). 목적지는 그대로다 — 이 맵으로 들어오는 문의 도착 칸은 경고로 알리고 팀 끝맺음(transferRepair)이 맞춘다. */
function replaceWorldGates(draft: Project, mapId: string, data: Record<string, unknown>, gates: readonly GameEvent[], warnings: string[]): string {
  const map = draft.maps[mapId]!;
  const stair = data.entryStair as Stair | null;
  const entrance = (stair ?? data.entrance) as Pt | undefined;
  if (!entrance) { map.events.push(...gates); warnings.push(`${map.name}: 입구 자리가 없어 세계 문을 원래 자리에 두었다.`); return ""; }
  const start = stair?.front ?? entrance;
  const dist = new Map<number, number>();
  const queue: Pt[] = [];
  if (isPassable(draft, map, start.x, start.y)) { dist.set(start.y * map.width + start.x, 0); queue.push(start); }
  for (let i = 0; i < queue.length; i += 1) {
    const p = queue[i]!, d = dist.get(p.y * map.width + p.x)!;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
      const x = p.x + dx, y = p.y + dy, k = y * map.width + x;
      if (x < 0 || y < 0 || x >= map.width || y >= map.height || dist.has(k) || !isPassable(draft, map, x, y)) continue;
      dist.set(k, d + 1); queue.push({ x, y });
    }
  }
  const taken: Pt[] = [entrance];
  // 다음 층 계단과 그 앞 칸은 비운다 — 층 계단 이벤트는 이 뒤에 놓여 아래 «이벤트 옆 칸 피하기» 가 못 본다(밟는 문이 계단 앞에 서면 계단으로 못 간다).
  const exit = data.exitStair as Stair | null;
  const reserved: Pt[] = exit ? [exit, exit.front] : [];
  const placed: string[] = [];
  gates.forEach((gate, index) => {
    let at: Pt = entrance;
    let bump = stair?.kind === "door";
    if (index > 0) {
      let best: Pt | null = null, bestScore = -1;
      for (const [k, d] of dist) {
        const x = k % map.width, y = (k - x) / map.width;
        if (map.events.some((e) => Math.abs(e.x - x) + Math.abs(e.y - y) <= 1) || reserved.some((r) => Math.abs(r.x - x) + Math.abs(r.y - y) <= 1)) continue;
        const sep = Math.min(...taken.map((t) => Math.abs(t.x - x) + Math.abs(t.y - y)));
        if (sep < 4) continue;
        const score = Math.min(d, sep);
        if (score > bestScore) { bestScore = score; best = { x, y }; }
      }
      if (!best) { warnings.push(`${map.name}: 세계 문 ${gate.id} 를 둘 바닥이 없어 입구 옆에 두었다.`); best = start; }
      at = best; bump = false;
    }
    taken.push(at);
    const trigger = { kind: bump ? "action" : "playerTouch" } as GameEvent["trigger"];
    map.events.push({ ...gate, x: at.x, y: at.y, trigger,
      pages: (gate.pages ?? []).map((page) => ({ ...page, trigger, priority: bump ? "same" : "below" })) } as GameEvent);
    placed.push(`${gate.id}(${at.x},${at.y})`);
  });
  // 다른 장소 맵에서 이 맵으로 들어오는 문의 도착 칸은 맵이 바뀌어 벽·맵 밖일 수 있다. 그 문은 다른 맵의 것이라 여기서 고치지 않는다 —
  // 팀 실행에서는 그 맵이 다른 담당 몫이라 범위 가드가 이 호출 전체를 되돌린다. 사본으로 셈만 해 경고로 알리고, 팀 끝맺음(transferRepair)이 맞춘다.
  const landings = repairWorldTransfers({ ...draft, maps: structuredClone(draft.maps) }, { toMapId: mapId });
  if (landings.length) warnings.push(`다른 맵에서 들어오는 문 ${landings.length}곳의 도착 칸이 새 던전과 안 맞는다(${landings.join(" / ")}). 그 맵에서 transfer 도착 칸을 고치거나, 팀 실행이면 끝맺음이 맞춘다.`);
  return `세계 문 ${gates.length}개를 새 던전에 다시 놓았다: ${placed.join(", ")} — 목적지는 그대로.`;
}

/** author_dungeon 본체: 층 수만큼 짓고(계단 잇기), rpg 장르면 적·상자·보스·쉼터까지 채운다. */
function authorDungeon(draft: Project, argsIn: Record<string, unknown>): ToolExecResult {
  // 게임 참고·요청 문장(inspiration, 2026-10-23 dungeon-themes): 「엘든링 같은 지하묘지」 → 종류·배치·장치 기본값. 명시한 인자가 늘 이긴다.
  const args: Record<string, unknown> = { ...argsIn };
  const insp = typeof args.inspiration === "string" ? args.inspiration.trim() : "";
  const refNote: string[] = [];
  if (insp) {
    const req = inferDungeonRequest(`${insp} ${typeof args.name === "string" ? args.name : ""}`);
    if (args.type === undefined && req.type) args.type = req.type;
    // 게임 참고의 배치는 기본값일 뿐 고정이 아니다 — 고정하면 「FF6 광산」 두 번이 같은 뼈대(한 줄 갱도)였다(2026-10-27 themes audit mine).
    // 시드로 셋 중 하나를 고른다: 참고 배치를 맨 앞에 두고 나머지 두 가족을 잇는 순서(참고 · 다음 · 그다음) — 이웃 시드끼리 늘 다른 뼈대.
    // 「vertical」(층 쌓기)은 층 구조라 늘 지킨다.
    if (args.layout === undefined && req.layout) {
      const s = Number.isInteger(args.seed) ? (args.seed as number) : defaultSeed(draft, args);
      const fams = ["linear", "hub", "loop"] as const;
      const order = req.layout === "vertical" ? [] : [req.layout, ...fams.filter((f) => f !== req.layout)];
      args.layout = req.layout === "vertical" ? req.layout : order[((s % 3) + 3) % 3];
    }
    if (args.gimmick === undefined && args.puzzle === undefined && req.gimmick && (DUNGEON_GIMMICKS as readonly string[]).includes(req.gimmick)) args.gimmick = req.gimmick;
    if (req.reference) refNote.push(`참고 「${req.reference.label}」: ${req.reference.note}.`);
  }
  // 「마계 성」「지옥의 신전」: 마계 낱말은 장소(성·신전·동굴)보다 구체적인 주제다 — 모델이 성으로 골라도 마계로 짓는다(2026-10-23 dt-p1 「크로노트리거 같은 마계 성」이 회색 성이 됐다).
  {
    const realm = inferDungeonType(`${insp} ${typeof args.name === "string" ? args.name : ""}`);
    if (realm.type === "otherworld" && (args.type === "castle" || args.type === "temple" || args.type === "cave" || args.type === "catacomb")) {
      refNote.push(`「마계」 낱말 — ${String(args.type)} 대신 마계(otherworld)로 지었다(허공에 뜬 땅·타락한 수정).`);
      args.type = "otherworld";
    }
  }
  // 층을 쌓는 배치(vertical): 층 수를 안 주면 2층(탑·마법탑은 3층 위로).
  // 탑(type tower)은 층·방 목록·배치를 안 줘도 층을 쌓는다 — 「마법사의 탑」이 한 층 넓은 던전으로 지어졌다(dt r2 tower-a).
  if (args.type === "tower" && args.floors === undefined && args.rooms === undefined && args.layout === undefined) args.layout = "vertical";
  if (args.layout === "vertical" && args.floors === undefined && args.rooms === undefined) {
    args.floors = args.type === "tower" ? 3 : 2;
    if (args.direction === undefined && args.type === "tower") args.direction = "up";
  }
  if (args.layout === "vertical") delete args.layout;   // 층 안 배치는 시드 가족(고리·갈래·사슬)로
  const floors = Number.isInteger(args.floors) ? Math.max(1, Math.min(5, args.floors as number)) : 1;
  const direction: "down" | "up" = args.direction === "up" ? "up" : "down";
  const baseSeed = defaultSeed(draft, args);
  // 출구(2026-10-23 assistant-dungeons-2): 한 층짜리 던전도 바깥으로 나가는 계단이 늘 있다 — 「출구 없는 맵」은 VQA blocker/major 였다(9건 중 7건).
  // entrance 를 안 주면 요청이 온 맵(sourceMapId = 실행기가 채운 지금 보는 맵)과 잇고, 그 맵이 비었거나 던전 자신이면 연결 자리표시 출구를 둔다.
  const sourceId = typeof args.sourceMapId === "string" && draft.maps[args.sourceMapId] ? args.sourceMapId : undefined;
  const autoSource = args.entrance === undefined && sourceId && sourceId !== args.mapId && !isBlankMap(draft.maps[sourceId]!) && !draft.maps[sourceId]!.worldmapSource && draft.maps[sourceId]!.mapRole !== "dungeon" ? sourceId : undefined;
  const linked = args.entrance !== undefined;
  const genreHint = args.genre === "pokemon" || args.genre === "rpg" ? args.genre : genreOfProject(draft);
  if (floors > 1 && args.adapter === "monster") throw new ToolError("여러 층 던전은 버들항 어댑터만 잇는다 — 몬스터 키트는 floors 를 빼고 층마다 따로 지은 뒤 link 도구로 잇는다.", { code: "invalid-args" });
  const results: ToolExecResult[] = [];
  const warnings: string[] = [];
  const baseName = typeof args.name === "string" && args.name.trim() ? (floors > 1 ? args.name.trim().replace(/\s*(지하\s*)?\d+\s*층$/u, "") || "탑" : args.name.trim()) : direction === "up" && floors > 1 ? "탑" : "지하 던전";
  const baseId = typeof args.id === "string" && args.id.trim() ? args.id.trim() : "";
  // 층마다 다른 방 목록(floorRooms[k] = k+1 층 rooms). 주면 탑 꼴(floorShapes)·rooms 대신 그 층은 이 목록으로 짓는다.
  const floorRooms = Array.isArray(args.floorRooms) ? (args.floorRooms as unknown[]) : [];
  delete args.floorRooms;
  if (floorRooms.length && floors < 2) throw new ToolError("floorRooms 는 floors 가 2 이상일 때만 씁니다 — 한 층이면 rooms 를 주세요.", { code: "invalid-args" });
  if (floorRooms.some((r) => r !== undefined && r !== null && (!Array.isArray(r) || r.length === 0))) throw new ToolError("floorRooms 는 층마다 방 목록(배열, 1개 이상)의 배열입니다 — 예: [[{kind:'entrance'},{kind:'hall'}],[{kind:'boss'}]].", { code: "invalid-args" });
  const towerPlans = floors > 1 && direction === "up" && !args.rooms && !floorRooms.length ? towerFloorPlans(floors, baseSeed, Array.isArray(args.floorShapes) ? args.floorShapes : []) : [];
  delete args.floorShapes;
  const floorGimmicks = Array.isArray(args.floorGimmicks) ? args.floorGimmicks : [];
  delete args.floorGimmicks;
  // 조수가 설계한 층(design·floorDesigns, designLayout.ts). 여러 층에 design 하나만 오면 그 설계는 마지막(보스) 층에 쓴다.
  const floorDesigns = Array.isArray(args.floorDesigns) ? (args.floorDesigns as unknown[]) : [];
  delete args.floorDesigns;
  const oneDesign = args.design && typeof args.design === "object" ? args.design : undefined;
  if (oneDesign && floors > 1 && !floorDesigns.length) warnings.push(`고침: 설계(design)가 하나라 마지막 층에만 썼다 — 나머지 ${floors - 1}층은 함수 배치다. 층마다 설계하려면 floorDesigns(아래층부터).`);
  const lookFinish: (() => void)[] = [];
  const skeletonGates = args.entrance === undefined ? takeWorldSkeletonGates(draft, args.mapId) : [];
  for (let k = 1; k <= floors; k += 1) {
    const first = k === 1, last = k === floors;
    // 들어오는 계단: 1층은 바깥과 이을 때만(안 이으면 죽은 계단이 된다). 다음 층부터는 아래층(지하)·위층(탑)에서 오는 계단.
    // 1층 바깥 입구 모양은 씨앗으로 계단·문(성문) 중 하나(2026-10-23 v2 다양성 — 늘 북벽 올라가는 계단이었다). 숲·늪은 compose 가 남쪽 길 끝으로 바꾼다.
    const entry: FloorOpts["entry"] = first ? (direction === "up" && floors > 1 ? "door" : (baseSeed >>> 3) % 2 === 1 ? "door" : "up") : direction === "down" ? "up" : "down";
    const exit: FloorOpts["exit"] = last ? (genreHint === "pokemon" && floors === 1 ? "down" : "none") : direction === "down" ? "down" : "up";
    const floorArgs: Record<string, unknown> = { ...args, name: FLOOR_NAME(baseName, direction, k, floors) };
    delete floorArgs.floors; delete floorArgs.direction; delete floorArgs.populate; delete floorArgs.troops; delete floorArgs.seed; delete floorArgs.sourceMapId;
    if (!first) { delete floorArgs.entrance; delete floorArgs.mapId; floorArgs.id = baseId ? `${baseId}_f${k}` : undefined; }
    delete floorArgs.design;
    const floorDesign = floorDesigns[k - 1] ?? (floors === 1 || last ? oneDesign : undefined);
    if (floorDesign && typeof floorDesign === "object") floorArgs.design = floorDesign;
    if (Array.isArray(floorRooms[k - 1])) floorArgs.rooms = floorRooms[k - 1];
    else if (floorArgs.design) { /* 설계한 층: 방은 설계에서 */ }
    else if (floors > 1 && direction === "up" && !args.rooms && !floorRooms.length) { floorArgs.rooms = towerRooms(last, k, baseSeed, towerPlans[k - 1]?.shape, towerPlans[k - 1]); floorArgs.type = args.type ?? "castle"; }
    else if (floors > 1 && !args.rooms && !args.size && !floorArgs.rooms) floorArgs.size = last ? "medium" : "small";
    results.push(buildFloor(draft, floorArgs, { seed: baseSeed + (k - 1) * 101, entry, exit, finish: lookFinish }));
  }
  const datas = results.map((r) => r.data as Record<string, unknown>);
  const mapIds = datas.map((d) => String(d.mapId));
  const exitLine = skeletonGates.length ? replaceWorldGates(draft, mapIds[0]!, datas[0]!, skeletonGates, warnings)
    : linked ? "" : attachDefaultExit(draft, mapIds[0]!, datas[0]!, autoSource, warnings);
  // 층 잇기: k 층 나가는 계단 ↔ k+1 층 들어오는 계단. 도착은 상대 계단 앞 칸, 계단을 등진다.
  const links: string[] = [];
  for (let k = 0; k + 1 < datas.length; k += 1) {
    const a = datas[k]!.exitStair as Stair | null, b = datas[k + 1]!.entryStair as Stair | null;
    const ma = draft.maps[mapIds[k]!]!, mb = draft.maps[mapIds[k + 1]!]!;
    if (!a || !b) { warnings.push(`${ma.name} ↔ ${mb.name}: 계단 자리가 없어 잇지 못했다 — create_transfer_pair 로 잇는다.`); continue; }
    stairEvent(draft, ma, `ev_${ma.id}_stair_next`, a, `${mb.name}(으)로`, { mapId: mb.id, land: b.front, facing: DIR_OF(b, b.front) });
    stairEvent(draft, mb, `ev_${mb.id}_stair_back`, b, `${ma.name}(으)로`, { mapId: ma.id, land: a.front, facing: DIR_OF(a, a.front) });
    links.push(`${ma.id}(${a.x},${a.y}) ↔ ${mb.id}(${b.x},${b.y})`);
  }
  // 주제 장치(2026-10-23 dungeon-themes): 버들항 rpg 던전은 마지막 층에 그 주제다운 장치 하나를 둔다(gimmick 생략 = 주제 기본, "none" = 끔).
  const filled: string[] = [];
  let gimmickPlaced: DungeonGimmick | null = null;
  let gimmickAfter: (() => void) | null = null;
  // 레버 관문 그림 방식(gateStyle): 생략하면 종류 기본(지은 던전 = 쇠창살문 타일, 자연 굴 = 바위). 레버 경로 둘이 층 자료에서 읽는다.
  if (typeof args.gateStyle === "string" && (LEVER_GATE_STYLES as readonly string[]).includes(args.gateStyle)) for (const d of datas) (d as Record<string, unknown>).gateStyle = args.gateStyle;
  const gimmickArg = args.gimmick === "none" ? "none" : (DUNGEON_GIMMICKS as readonly string[]).includes(String(args.gimmick)) ? (args.gimmick as DungeonGimmick) : args.puzzle === "lever" ? "lever" : undefined;   // 장치는 인자(닫힌 값)로만 — 없으면 종류·씨앗이 고른다(이름·참고 낱말을 읽지 않는다, 2026-11-15)
  if (gimmickArg !== "none" && datas.every((d) => d.adapter === "beodeul") && (gimmickArg || (args.populate !== false && datas.every((d) => d.genre === "rpg")))) {
    const i = datas.length - 1;
    const m = draft.maps[mapIds[i]!]!;
    // 탑(여러 층)의 순간이동: 꼭대기 층은 방이 둘뿐이라 층 안 마법진 쌍 자리가 없다 — 1층 ↔ 꼭대기 층 건너 마법진을 먼저 해 본다.
    const towerWarp = datas.length > 1 && datas[i]!.type === "tower" && (gimmickArg === "teleporter" || (!gimmickArg && THEME_GIMMICKS.tower?.[baseSeed % 2] === "teleporter"))
      ? placeTowerWarp(draft, draft.maps[mapIds[0]!]!, datas[0]!, m, datas[i]!, "tower") : "";
    if (towerWarp) { gimmickPlaced = "teleporter"; filled.push(towerWarp); }
    else {
      const { gimmick, line, after } = placeThemeGimmick(draft, m, datas[i]!, datas[i]!.type as DungeonType, gimmickArg, baseSeed, warnings, () => placeLeverGate(draft, m, datas[i]!, []));
      gimmickAfter = after;
      gimmickPlaced = gimmick;
      if (line) filled.push(`${m.name}: ${line}`);
    }
  }
  // 탑 중간 층 장치(2026-10-24): 층마다 다른 장치를 고를 수 있다 — floorGimmicks[i](아래층부터, "none" = 끔). 안 주면 1층·꼭대기를 뺀 층에 씨앗으로 마법진.
  // 1층은 꼭대기와 잇는 건너 마법진 자리라 기본으로는 비운다. 레버 대체는 하지 않는다(좁은 탑 통로에 쇠창살이 떠 보였다).
  const floorAfter: (() => void)[] = [];
  if (towerPlans.length && datas.every((d) => d.adapter === "beodeul")) {
    for (let i = 0; i + 1 < datas.length; i += 1) {
      const asked = floorGimmicks[i];
      const want = typeof asked === "string" && (DUNGEON_GIMMICKS as readonly string[]).includes(asked) ? (asked as DungeonGimmick)
        : asked === undefined && i > 0 && towerHash(baseSeed, 70 + i) < 0.6 ? "teleporter" : undefined;
      if (!want) continue;
      const m = draft.maps[mapIds[i]!]!;
      const { gimmick, line, after } = placeThemeGimmick(draft, m, datas[i]!, datas[i]!.type as DungeonType, want, baseSeed + 13 * (i + 1), warnings, () => "");
      floorAfter.push(after);
      if (gimmick && line) filled.push(`${m.name}: ${line}`);
      else warnings.push(`${m.name}: 층 장치 ${want} 를 놓을 자리가 없었다.`);
    }
  }
  // 채우기(rpg): 생략하면 켠다. 몬스터 수집(pokemon)은 야생 조우 구역이 정본이라 건너뛴다.
  const populate = args.populate !== false && datas.every((d) => d.genre === "rpg");
  const placedTotal = { enemies: 0, chests: 0, boss: 0, guardian: 0, save: 0 };
  if (populate) {
    const troops = themedTroops(draft, { ...args, type: args.type ?? datas[0]?.type }, typeof argsIn.type !== "string");
    datas.forEach((d, i) => {
      const last = i === datas.length - 1;
      const { line, placed } = populateFloor(draft, mapIds[i]!, d, troops, { boss: last, guardian: !last && i === datas.length - 2, rest: last && (datas.length > 1 || list(d, "rooms").length >= 5) }, baseSeed + i, warnings);
      if (line) filled.push(`${draft.maps[mapIds[i]!]!.name}: ${line}`);
      // 계획 자리(enemies 7·chests 7 같은 후보 목록)를 그대로 두면 조수가 그 수를 「상자 7개」로 답했다(2026-10-23 VQA). 채운 뒤에는 실제로 놓인 수만 남긴다.
      const plan = field(d, "population");
      d.population = { ...(field(plan, "lockedGate") ? { lockedGate: field(plan, "lockedGate") } : {}), note: "채움 완료 — 놓인 이벤트 수는 placed 에 있다. 계획 후보 자리는 지웠다." };
      d.placed = placed;
      placedTotal.enemies += placed.enemies; placedTotal.chests += placed.chests; placedTotal.boss += placed.boss; placedTotal.guardian += placed.guardian; placedTotal.save += placed.save;
    });
  }
  // 주제 장치가 채우기 뒤로 미룬 맵 변경(다리 걷기)
  (gimmickAfter as (() => void) | null)?.();
  for (const f of floorAfter) f();
  // 채우기가 놓은 상자·쉼터 결정(늘 막는 이벤트)이 레버로 가는 길을 끊었으면 걷는다 — 관문은 닫힌 채로 레버에 닿아야 한다(dungeonGateAudit).
  mapIds.forEach((id, i) => {
    const m = draft.maps[id]!;
    const start = asCell(field(field(datas[i], "entryStair"), "front")) ?? asCell(field(datas[i], "entrance")) ?? undefined;
    const dropped = dropGateBreakers(draft, m, m.events.filter((e) => /_(?:chest\d+|rest)$/u.test(e.id)).map((e) => e.id).reverse(), start);
    if (dropped.length) warnings.push(`${m.name}: 레버로 가는 길을 막은 ${dropped.join("·")} 을 걷었다.`);
    for (const issue of auditLeverGates(draft, m, start)) warnings.push(`${issue.message}`);
  });
  // 게임 겉모습의 나무 머리·숲 바닥(숲·늪 층) — 장치·채우기가 자리를 다 고른 뒤에 깐다(buildFloor 의 floor.finish).
  for (const f of lookFinish) f();
  // 탑(위로 쌓은 여러 층): 둥근 방 바깥 깊은 천장(8 이웃도 천장)을 비우고 구름 바다 배경을 빈 칸에 비친다 — 검은 허공이 화면 반을 넘었다(dt r2 tower-b 55%).
  // 벽에 닿는 천장 띠는 남아 탑 외벽 두께로 읽힌다. 「하늘 위의 탑」(크로노 트리거 지일 왕국·FF 의 탑).
  // 구름 하늘은 탑(type tower·종류 생략)이나 하늘을 청했을 때만 — 2층 성(vagueWiden 성 레시피)이 구름 위에 떠 그림 도안과 달랐다(2026-11-05 imageplan-honest p4·p10).
  const skyAsked = args.sky === true || (args.sky !== false && /하늘|구름|천공|공중|sky|cloud/iu.test(`${typeof args.name === "string" ? args.name : ""} ${insp}`));
  // 탑인지는 종류가 아니라 낱말로 본다(ultrabrain AMEND): 이름 없는 성채도 종류가 비어 있고, 「탑」 이름의 castle·temple 은 탑이다. inferDungeonType 은 서고를 탑 낱말로 읽어 쓰지 않는다.
  const towerWords = args.type === "tower" || /탑|tower/iu.test(`${typeof args.name === "string" ? args.name : ""} ${insp}`) || (!(typeof args.name === "string" && args.name.trim()) && !insp);
  if (floors > 1 && direction === "up" && (skyAsked || (args.sky !== false && towerWords))) for (const id of mapIds) skyAroundTower(draft, draft.maps[id]!);
  // 레버 쇠창살을 안 놓았으면 잠긴 문 계획을 지운다 — 남겨 두면 조수가 「열쇠로 여는 잠긴 문이 있다」로 답했다(2026-10-23 VQA boss-run).
  if (gimmickPlaced !== "lever") for (const d of datas) { const pop = field(d, "population"); if (pop && typeof pop === "object") delete (pop as Record<string, unknown>).lockedGate; }
  const floorWarnings = results.flatMap((r) => r.warnings ?? []);
  // 이미 채웠으면 「계획대로 직접 놓아라」는 문장을 빼고 채운 결과만 알린다(조수가 같은 자리에 적·상자를 또 놓았다).
  // 채웠으면 「잠긴 문을 둘 수 있는 칸」도 뺀다 — 조수가 그 문장을 「열쇠로 여는 잠긴 문이 있다」로 답했다(2026-10-23 VQA boss-run).
  const sums = results.map((r) => (populate ? r.summary.replace(" 이벤트·적·상자는 data.rooms[].spots 좌표에만 두고, data.population 의 계획을 따른다.", "").replace(/, 잠긴 문을 둘 수 있는 통로 칸 \(\d+,\d+\) — 문은 아직 없다/u, "") : r.summary));
  const head = results.length === 1 ? sums[0]! : `${results.length}층 ${direction === "up" ? "탑" : "지하"} 던전: ${sums.map((t, i) => `[${i + 1}] ${t}`).join(" ")}`;
  const tail = [
    links.length ? `층 계단을 이었다: ${links.join(" / ")}(도착은 계단 앞 칸, 계단을 등진다).` : "",
    filled.length ? `채움 — ${filled.join(" / ")}. 실제로 놓인 수: 보이는 적 ${placedTotal.enemies} · 상자 ${placedTotal.chests}${placedTotal.boss ? ` · 보스 ${placedTotal.boss}` : ""}${placedTotal.guardian ? ` · 층 수문장 ${placedTotal.guardian}` : ""}${placedTotal.save ? ` · 회복 세이브 ${placedTotal.save}` : ""} — 사용자에게는 이 수와 위 좌표만 말한다(열쇠·잠긴 문·함정은 따로 놓기 전에는 없다).` : populate ? "" : "채우기는 끔(populate:false) — data.population 계획대로 직접 놓는다.",
    exitLine,
  ].filter(Boolean).join(" ");
  const all = [...floorWarnings, ...warnings];
  return {
    summary: `${refNote.join(" ")} ${head} ${tail}`.trim(),
    data: results.length === 1 ? { ...datas[0], floors: [mapIds[0]], populated: populate, gimmick: gimmickPlaced } : { ...datas[0], floors: mapIds, floorData: datas, links, populated: populate, gimmick: gimmickPlaced },
    ...(all.length ? { warnings: all } : {}),
  };
}

/** 탑 층 바깥: 깊은 천장 칸을 비우고 구름 바다 배경(빈 칸에 보이기)을 건다. 비운 칸 수를 돌려준다. */
function skyAroundTower(draft: Project, map: GameMap): number {
  const ts = readTileset(draft.tilesets, map.tilesetId);
  const bg = mapBackgroundFromPanoramaSet("oprn-clouds");
  if (!ts || !bg) return 0;
  const ceil = new Set<number>();
  for (const g of ts.autotileGroups ?? []) if (/ceiling/.test(g.id)) {
    for (const v of Object.values(g.variantMap ?? {})) ceil.add(Number(v));
    for (const row of g.interiorVariants ?? []) for (const v of row) ceil.add(Number(v));
  }
  const W = map.width, H = map.height;
  const ev = new Set(map.events.map((e) => e.y * W + e.x));
  const isCeil = (x: number, y: number) => x < 0 || y < 0 || x >= W || y >= H || (ceil.has(map.lowerTiles[y * W + x]!) && (map.upperTiles[y * W + x] ?? -1) < 0);
  const clear: number[] = [];
  for (let y = 0; y < H; y += 1) for (let x = 0; x < W; x += 1) {
    if (ev.has(y * W + x) || !isCeil(x, y) || !ceil.has(map.lowerTiles[y * W + x]!)) continue;
    let deep = true;
    for (let dy = -1; dy <= 1 && deep; dy += 1) for (let dx = -1; dx <= 1; dx += 1) if (!isCeil(x + dx, y + dy)) { deep = false; break; }
    if (deep) clear.push(y * W + x);
  }
  if (clear.length === 0) return 0;
  for (const i of clear) map.lowerTiles[i] = -1;
  map.background = bg;
  return clear.length;
}

const DUNGEON_ROOM_ITEM_SCHEMA: JsonSchema = {
  type: "object",
  properties: {
    id: { type: "string", description: "방 이름표(from 에서 가리킨다). 생략하면 kind+순번" },
    kind: { type: "string", enum: [...DUNGEON_ROOM_KINDS] },
    w: { type: "integer", description: "바닥 가로 6~40(생략하면 종류별 기본)" },
    h: { type: "integer", description: "바닥 세로 5~22(벽 앞면 3줄은 위에 따로 붙는다)" },
    len: { type: "integer", description: "앞 방과 잇는 통로 길이(칸, 선택 — 긴 갱도·곧은 신전 축에)" },
    shift: { type: "integer", description: "앞 방 가운데에서 옆으로 어긋나는 칸 수(선택 — 0 이면 정중앙 대칭)" },
    x: { type: "integer", description: "(선택, 그림 도안의 방 자리) 방 바닥 왼쪽 위 칸 x. 방 하나라도 x·y 를 주면 모든 방을 그 자리에 놓는다(겹치면 가까운 빈자리로 밀고 알린다). 통로는 links 로." },
    y: { type: "integer", description: "(선택) 방 바닥 왼쪽 위 칸 y" },
    from: { type: "string", description: "이어지는 앞 방 id 또는 kind(생략하면 바로 앞 방)" },
    dir: { type: "string", enum: [...DUNGEON_DIRS], description: "앞 방의 어느 쪽 문에서 뻗나 N 북·S 남·W 서·E 동(생략하면 자동)" },
  },
};

export const AUTHOR_DUNGEON_TOOL: ToolDefinition = {
  name: "author_dungeon",
  description:
    "던전 한 층을 한 번에 시공한다. 칩셋 계열이 어댑터를, 장르가 배치·채우기 계획을 정한다 — 같은 「던전 만들어 줘」가 포켓몬풍(몬스터 수집) 프로젝트에서는 짧은 동굴(방 2~4, 야생 조우 구역·시선 트레이너·지름길)이고 버들항 프로젝트에서는 긴 던전(방 6~9, 보스·보물·잠긴 문)이다. " +
    "종류(type): " + TYPE_LIST + ". 사용자 말 → type: 지하묘지·카타콤·감옥·납골당=catacomb · 성·요새·성채·성 지하=castle · 미궁·미로=labyrinth · 하수도·수로=sewer · 동굴·지하 호수=cave · 신전·사원·고대 유적=temple · 광산·갱도=mine · 화산·용암=volcano · 얼음 동굴·빙굴·설산=ice · 숲·정글·세계수=forest · 늪·습지·맹그로브=swamp · 피라미드·사막 왕묘·모래 무덤=pyramid · 마법탑·마도사의 탑=tower · 마계·이세계·지옥·심연=otherworld. 「던전」은 동굴만이 아니다 — 숲·늪(나무 벽 야외 던전, 맵 남쪽 끝 길이 출구)·유적·피라미드·마법탑·마계도 이 도구 한 번이다. 게임 이름(「엘든링 같은」「FF6 광산」「크로노 트리거」)은 inspiration 에 그대로 넣는다 — 종류·배치(layout)·주제 장치(gimmick)를 정한다. 같은 종류를 두 번 지어도 배치 가족(사슬·갈래·고리)·장치가 시드로 달라진다. " +
    "어댑터별 지을 수 있는 종류(여기 없는 종류는 거절 — 다른 칩셋 조각으로 바꿔 칠하지 않는다):\n" + capabilityTableText() + "\n" +
    "거절 응답(code type-unsupported-by-tileset)에는 가장 가까운 지원 종류가 들어 있다 — 사용자에게 알리고 그 종류로 다시 부르거나, 다른 칩셋은 사용자 승인(ask_tileset_change) 뒤에만. 칩셋은 mapId 의 칩셋 → 장르 순으로 고른다(몬스터 수집 프로젝트 = 몬스터 키트, 그 밖 = 버들항). " +
    "genre 로 장르를 바꿀 수 있다: pokemon(" + GENRE_PRESETS.pokemon.blurb + ") · rpg(" + GENRE_PRESETS.rpg.blurb + "). 생략하면 프로젝트 장르(monster-collect → pokemon, 그 밖 → rpg). variant: 몬스터 키트 cave 는 기본 마른 갈색 동굴, variant:'wet' 이면 물웅덩이 있는 바다 동굴. " +
    "좌표를 계산하지 않는다 — 방 목록(종류·크기·어느 방에서 이어지는지, 버들항 방+통로 문법만)을 주거나 rooms 를 생략하고 size 만 줘도 된다. 코드가 방 배치·통로·벽·바닥·장식을 깔고, 물건은 받침이 있는 칸에만 놓되 문과 문 사이 길은 막지 않는다. " +
    "모든 방이 입구에서 걸어 닿고 허공에 뜬 물체가 0 인지 스스로 검사한 뒤에만 맵을 만든다(어기면 맵을 만들지 않고 거부). " +
    "rooms(버들항 방+통로 문법: catacomb·castle·sewer·temple·mine·pyramid·tower)는 순서대로 이어진다(첫 방 = 입구, from 생략 = 바로 앞 방 근처, dir 은 문 방향 N·S·W·E, 생략하면 층 모양에 맞게 자동). kind: entrance 입구 홀 · hall 큰 홀 · crypt 묘실 · cell 감방 · shrine 제단 방 · boss 보스방 · storage 창고 · vault 보물 방. cave·volcano·ice·labyrinth·forest·swamp·otherworld 는 rooms 를 주지 않고 size(또는 genre)만(pyramid·tower 는 방 문법 — tower kind library 서고). 버들항 rpg 던전은 마지막 층에 주제 장치 하나(gimmick)를 스스로 둔다. " +
    "맵 크기는 방 배치로 정해진다(결과 data.width/height). 원하는 크기가 있으면 width·height 를 준다. 던전 층은 이 도구 한 번이면 된다 — stamp_object·paint_tiles 로 벽·천장·소품을 따로 깔지 말 것(받침 규칙이 거절한다). " +
    "결과 data.rooms[].spots 는 적·상자·NPC 이벤트를 둘 수 있는 빈 바닥 칸이다 — 이벤트는 그 좌표에만 둔다. data.stairsUp.front 는 입구 앞 칸(위층으로 가는 이동 지점), data.stairsDown 은 내려가는 구멍·계단 칸. " +
    "data.anchors: boss(보스방 id), treasure(보물 방 id), gate(그 방으로 들어가는 통로 칸 — 잠긴 문·열쇠 이벤트 자리). " +
    "data.population 은 장르별 채우기 계획이다: pokemon = wildZones(야생 조우 구역 — 이 도구가 방마다 「야생 조우」 이름표 구역을 만들고, encounters:[{troopId,weight}] 를 주면 구역별 encounterTable 도 깐다) · enemies(시선 있는 트레이너 자리: 같은 좌표·sightRange·face 로 place_field_enemy 를 부른다) · shortcut(깊은 방 구멍 → 입구 앞 칸 이동 이벤트) · boss(선택) / rpg = enemies(필드 적) · chests · boss · lockedGate(문 칸+열쇠 방). 계획의 이벤트는 기존 도구로 직접 놓는다. " +
    "entrance:{fromMapId, place|x,y} 를 주면 야외·월드맵 입구와 이 던전을 자동으로 양방향 잇는다(고아 맵이 안 남는다) — 월드맵 「광산 입구」 장소에 place 로 바로 붙여라. 나중에 잇거나 여러 곳을 한 번에 이으려면 link_world_entrance. "
    + "층 수(floors)·방향(direction)을 주면 여러 층을 한 번에 짓고 계단을 잇는다. rpg 장르는 기본으로 적·상자·보스·쉼터까지 채운다(populate) — 채운 뒤 따로 place_field_enemy·place_chest 를 또 부르지 말고 결과 요약을 확인만 한다. 1층 입구 계단은 늘 바깥 출구다(entrance 를 안 주면 요청이 온 맵과 잇고, 그 맵이 비었으면 연결 자리표시 출구), 마지막 층에는 내려가는 계단을 그리지 않는다(어디로도 안 가는 장식 계단 금지). "
    + "mapId 없으면 새 맵을 만든다. mapId 가 있으면 비어 있는 같은 계열 맵을 방 배치 크기로 넓혀 그 자리에 짓는다(내용이 있는 맵이면 거부 — 새 맵으로). 시작 맵이면 시작 위치를 입구로 옮긴다.",
  mode: "write",
  domains: ["map", "tile"],
  preservesAuthoredRaster: true,
  // 채우기(populate)·레버 퍼즐이 상자·세이브 결정·전투 그림의 필드 적·레버·쇠창살 그림을 스스로 고른다 — 모델이 칩을 고르지 않는다.
  // 실측(2026-10-22 dg-r1): 이 표시가 없어 charsetSelectionGate 가 「캐릭터 그림 선택을 되돌렸습니다」로 세 번 거부했다.
  choosesOwnGraphic: (args) => args.populate !== false || args.puzzle === "lever" || (typeof args.gimmick === "string" && args.gimmick !== "none"),
  fillsCurrentMapIdAs: "sourceMapId",
  parameters: {
    type: "object",
    additionalProperties: false,
    properties: {
      entrance: ENTRANCE_OPTION_SCHEMA,
      mapId: { type: "string", description: "비어 있는 기존 버들항 맵 id(시작 빈 맵 등). 생략하면 새 맵." },
      id: { type: "string", description: "새 맵 id(생략 시 자동)" },
      name: { type: "string", description: "새 맵 이름(기본: 지하 던전)" },
      type: { type: "string", enum: [...DUNGEON_TYPES], description: "던전 종류(생략하면 장르 기본: pokemon·monster → cave, rpg·버들항 → catacomb): " + TYPE_LIST + ". 칩셋 어댑터가 못 짓는 종류는 거절된다. 종류마다 방 종류(kind)가 다르다 — sewer: channel·cistern·pump / temple: nave / mine: junction·stope·depot / cave·volcano·ice: rooms 를 주지 않고 size 만 / labyrinth: size 만." },
      genre: { type: "string", enum: [...DUNGEON_GENRES], description: "장르 프리셋(생략 = 프로젝트 장르): pokemon 짧은 던전(방 2~4, 야생 조우·시선 트레이너·지름길) · rpg 긴 던전(방 여럿, 보스·보물·잠긴 문·필드 적)." },
      variant: { type: "string", description: "종류의 변형. 몬스터 키트 cave: 기본=마른 갈색 동굴, 'wet'=물웅덩이 있는 바다 동굴. 그 밖에는 없다." },
      adapter: { type: "string", enum: ["beodeul", "monster"], description: "칩셋 어댑터를 직접 지정(보통 생략 — mapId 의 칩셋·프로젝트 장르가 정한다). 다른 계열 칩셋으로 가려면 사용자 승인이 먼저다." },
      encounters: { type: "array", description: "야생 조우(pokemon): [{troopId, weight}] — 야생 조우 구역(방)마다 locationId 조건으로 encounterTable 에 깐다. 생략하면 구역 이름표만 만들고 set_encounter_table 로 잇는다.", items: { type: "object", properties: { troopId: { type: "string" }, weight: { type: "integer" } }, required: ["troopId"] } },
      encounterRate: { type: "integer", description: "야생 조우 확률(걸음당 %, 기본 12). encounters 를 줄 때만." },
      style: { type: "string", enum: [...DUNGEON_STYLES], description: "catacomb·castle 방 문법의 벽 양식(선택)" },
      seed: { type: "integer", description: "배치·장식 변주 시드(같은 값 = 같은 층). 생략하면 맵 id·이름으로 정한다(던전마다 다르다)" },
      sourceMapId: { type: "string", description: "요청이 온 맵 id(생략하면 실행기가 지금 보는 맵으로 채운다). entrance 를 안 주면 이 맵과 던전 입구 계단을 잇는다 — 이 맵이 비었거나 던전 자신이면 연결 자리표시 출구를 둔다." },
      rebuild: { type: "boolean", description: "true 면 mapId 의 기존 던전 맵(이 도구가 지은 것)을 그 자리에서 다시 짓는다. 결과가 마음에 안 들 때 새 맵을 또 만들지 말고 이것을 쓴다(한 층만)." },
      sky: { type: "boolean", description: "위로 쌓은 층(direction up) 바깥 깊은 천장을 구름 바다 하늘로 비울지. 생략하면 탑(type tower, 또는 이름·inspiration 에 탑)만 하늘, 성·신전 등은 어두운 천장 그대로. 사용자가 하늘·구름 위를 말했을 때만 true." },
      floors: { type: "integer", description: "층 수 1~5(기본 1). 2 이상이면 층마다 맵을 하나씩 짓고 계단으로 잇는다(이동 이벤트는 계단 그림 칸, 도착은 상대 계단 앞 칸에서 계단을 등진다). 「3층 탑」「지하 2층까지」는 이 인자 하나로 — 층마다 author_dungeon 을 따로 부르고 create_transfer_pair 로 잇지 말 것. 버들항만." },
      direction: { type: "string", enum: ["down", "up"], description: "floors 가 2 이상일 때 층 방향: down(기본) 지하로 내려가는 던전(이름 「지하 N층」, 입구 방 북벽 오르는 계단 ↔ 깊은 방 바닥 내려가는 계단) · up 탑(이름 「N층」, 깊은 방 북벽 오르는 계단 ↔ 위층 입구 방 바닥 내려가는 계단, 꼭대기 층에 보스방·보물 방)." },
      populate: { type: "boolean", description: "rpg 장르 채우기(기본 true): 계획된 자리에 보이는 적(순찰)·상자(보물 방 먼저)·마지막 층 보스방 보스(도망 불가)·보스 앞 방 회복 세이브 포인트·그 아래층 층 수문장. 적 그룹은 troops 또는 데이터베이스에서 세기 순으로 고른다. false 면 data.population 계획만 돌려준다." },
      troops: { type: "object", additionalProperties: false, description: "채우기에 쓸 적 그룹 id(선택). 비우면 종류·소굴·잠김·탑에 맞게 적과 보스를 고른다. 종류 생략 시 이름도 참고한다. 사용자가 적을 직접 말했을 때만 upsert_troop 으로 만들어 여기 준다. 요청에 없는 용·드래곤 그룹을 보스로 고르지 말 것", properties: { field: { type: "array", items: { type: "string" }, description: "돌아다니는 잡몹 무리" }, midBoss: { type: "string", description: "층 수문장" }, boss: { type: "string", description: "마지막 방 보스" } } },
      gimmick: { type: "string", enum: [...DUNGEON_GIMMICKS, "none"], description: "주제 장치(마지막 층에 하나, 버들항). 생략하면 종류에 맞는 장치를 스스로 고른다(" + Object.entries(THEME_GIMMICKS).map(([t, g]) => `${t}=${g.join("/")}`).join(" · ") + "). " + DUNGEON_GIMMICKS.map((g) => `${g} ${GIMMICK_LABEL[g]}`).join(" · ") + " · none 장치 없음. 자리가 없으면 그 종류의 다음 장치로 바꾸고 경고한다 — 장치 이벤트를 따로 손으로 놓지 말 것." },
      inspiration: { type: "string", description: "사용자가 말한 게임·분위기 그대로(「엘든링 같은」「FF6 광산」「크로노 트리거 마법 왕국」). 종류(type)·배치(layout)·장치(gimmick)를 안 줬을 때 기본값을 정한다: " + DUNGEON_REFERENCES.map((r) => `${r.label} → ${r.type}${r.layout ? `·${r.layout}` : ""}${r.gimmick ? `·${r.gimmick}` : ""}`).join(" / ") + ". 종류 낱말(지하묘지·마계…)이 함께 오면 그 낱말이 이긴다." },
      floorShapes: { type: "array", maxItems: 5, items: { type: "string", enum: [...new Set([...TOWER_FLOOR_SHAPES, ...TOWER_TOP_SHAPES])] }, description: "위로 쌓는 탑의 층마다 꼴(아래층부터). 중간 층 ring 둥근 큰 방·gallery 긴 회랑 끝 링·cross 가운데 홀 사방 곁방·spiral 돌아 오르는 방 사슬·twin 양 날개 방, 꼭대기 ring·hall 알현 회랑·observatory 링 보스방+양옆 보물 방. 생략한 층은 시드(바로 아래층과 다른 꼴)." },
      floorRooms: { type: "array", maxItems: 5, items: { type: "array", items: DUNGEON_ROOM_ITEM_SCHEMA }, description: "층마다 다른 방 목록(아래층부터, floors 2 이상). 각 원소는 rooms 와 같은 형식의 배열 — 예: 2층 요새 [[입구·안뜰·감방·창고·계단 홀],[막사·성벽 위 보스방]]. 생략한 층은 rooms·탑 꼴·size 규칙을 따른다." },
      floorGimmicks: { type: "array", maxItems: 5, items: { type: "string", enum: [...DUNGEON_GIMMICKS, "none"] }, description: "탑 중간 층마다 장치(아래층부터, 꼭대기는 gimmick). none = 그 층 장치 없음. 생략하면 씨앗으로 마법진." },
      layout: { type: "string", enum: [...DUNGEON_LAYOUTS], description: "층 배치 가족: linear 한 줄 사슬(곁방 하나) · hub 가운데 홀에서 갈래 · loop 고리로 돌아오는 지름길 · vertical 층을 쌓는다(floors 생략 시 2층, tower 는 3층 위로). 생략하면 시드로 고른다 — 같은 종류 두 번 요청도 배치가 달라진다." },
      gateStyle: { type: "string", enum: [...LEVER_GATE_STYLES], description: "레버 관문 그림(lever 장치·puzzle lever): portcullis = 문틀째 그린 내리닫이 쇠창살문 3×2 타일(당기면 올라간다, 지은 던전 기본) · bars = 옛 캐릭터 쇠창살 · rock = 바위(자연 굴 기본). 생략하면 종류 기본." },
      puzzle: { type: "string", enum: ["lever"], description: "같은 칩셋 안의 퍼즐(마지막 층): lever = 보물 방(없으면 보스방)으로 들어가는 통로를 닫힌 쇠창살로 막고, 먼 곁방에 레버를 둔다(당기면 열림). 「레버로 문을 여는 퍼즐 던전」은 이것 하나 — 다른 칩셋(손 도트 실내) 퍼즐 방을 따로 만들어 잇지 말 것(화풍이 갈린다)." },
      lair: { type: "boolean", description: "무리가 사는 소굴(고블린·도적·오크·짐승 굴): 버들항 cave 방마다 모닥불·가죽 걸이·궤짝·통·자루·뼈 무더기를 깔아 「누가 사는 굴」로 읽히게 한다. 보스방은 우두머리 자리로 더 쌓는다. 「고블린 굴」은 type cave + lair:true + troops." },
      rockLine: { type: "string", enum: ["A", "B", "C", "none"], description: "버들항 동굴 바위 덩이 줄(가로 2줄 바위 앞면 + 바위 윗면). 비우면 cave→A(동굴 바위)·mine→B(광산 바위)·volcano→C(화산암). none 이면 옛 3줄 돌벽. 보통은 비워 둔다." },
      flooded: { type: "boolean", description: "물에 잠긴 던전(신전·묘지·성 등 방 문법 종류): 큰 방(본당·예배실) 가운데가 둥글고 들쭉날쭉한 못으로 잠기고 벽 둘레 두 칸은 마른 회랑으로 남는다(모든 문이 이어진다). 「물에 잠긴 신전」은 type temple + flooded:true — fill_region 으로 물을 직접 칠하지 말 것." },
      size: { type: "string", enum: [...DUNGEON_SIZES], description: "rooms 를 생략했을 때 층 크기: small 방 4 · medium 6(기본) · large 9" },
      width: { type: "integer", description: "바라는 맵 가로(칸, 선택). rooms 생략 시 방 수를 이 넓이에 맞추고, 배치가 이 비율로 자란다." },
      height: { type: "integer", description: "바라는 맵 세로(칸, 선택)." },
      design: DUNGEON_DESIGN_SCHEMA,
      floorDesigns: { type: "array", maxItems: 5, items: DUNGEON_DESIGN_SCHEMA, description: "층마다 설계(아래층부터, floors 2 이상) — 각 원소는 design 과 같은 형식." },
      links: { type: "array", items: { type: "object", properties: { from: { type: "string", description: "방 id" }, to: { type: "string", description: "방 id" }, rects: { type: "array", items: { type: "object", properties: { x: { type: "integer" }, y: { type: "integer" }, w: { type: "integer" }, h: { type: "integer" } } }, description: "(그림 도안) 이 통로가 차지하는 바닥 칸 사각형들 — 주면 그 칸 그대로(곧은·휘는 길) 깔고, 두 방을 잇지 못하면 빌더 통로로 바꾸고 알린다" } } }, description: "(rooms 에 x·y 자리를 줬을 때) 잇는 통로 [{from:방 id, to:방 id, rects?}, …] — 고리는 닫히는 통로를 하나 더. 생략하면 방 순서대로 잇는다." },
      rooms: {
        type: "array",
        minItems: 1,
        maxItems: 12,
        description: "방 목록(첫 방 = 입구). 보통 4~8개. 생략하면 size 로 입구 → 큰 홀 → 갈래 방들 → 보스방(+보물 방)을 정한다.",
        items: DUNGEON_ROOM_ITEM_SCHEMA,
      },
    },
  },
  invalidArgsExample: { size: "medium" },
  run(draft: Project, args) {
    return authorDungeon(draft, args);
  },
};

/** 옛 이름(2026-10-14 ~ 15): 버들항 전용으로 불리던 도구. 같은 시공기로 가되 어댑터를 버들항으로 고정한다. */
export const AUTHOR_BEODEUL_DUNGEON_ALIAS: ToolDefinition = {
  ...AUTHOR_DUNGEON_TOOL,
  name: "author_beodeul_dungeon",
  description: "author_dungeon 의 옛 이름 — 버들항 어댑터로 고정된 던전 시공(몬스터 키트·장르 프리셋 없이 rpg 장르). 새 요청은 author_dungeon 을 쓴다. 인자·결과는 같다.",
  run(draft, args) { return AUTHOR_DUNGEON_TOOL.run(draft, { ...args, adapter: "beodeul", genre: "rpg" }); },
};
