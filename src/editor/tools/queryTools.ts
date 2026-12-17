// editor/tools/queryTools.ts
// 읽기 툴: get_project_summary / get_map_region / find_events / find_switch_usage
//         / list_resources / run_lint / check_reachability.
// 읽기 툴은 project를 변형하지 않는다(runner가 read 모드로 처리).

import { eventCommandBranches } from "@/editor/eventCommandBranches";
import { resolveCommandListAtPath } from "@/editor/eventCommandPaths";
import { eventCommandHash, eventCommandListHash } from "@/project/eventCommands/singleCommandOps";
import { openedLoadRepairReport } from "@/project/loadRepairReport";
import { faceLookText } from "@/assets/faceLooks";
import { oprnPanoramaSetOfImage } from "@/assets/oprnPanoramas";
import { mapBackgroundVisibility } from "@/project/mapBackgroundVisibility";
import { lintScenePolish } from "@/project/lint/scenePolishLint";
import { lintExamineEvents } from "@/ai/v2/judge/examineLint";
import { lintAudioVariety, lintBattleSeSlots } from "@/ai/v2/judge/audioVarietyLint";
import { lintOriginalIpNames } from "@/project/lint/originalIpLint";
import { SHARED_PORTRAIT_ASSETS, findSharedPortrait, sharedExpressionSetIdOf, sharedPortraitExpressionsOfSet, sharedPortraitReferenceNote } from "@/assets/sharedPortraitAssets";
import { facePresentationForResource } from "@/project/facePresentation";
import {
  appearancePortraitOptions,
  appearancePresentationForResource,
  appearancePrimaryPortrait,
  findAppearanceForCharset,
} from "@/project/characterAppearances";
import { storeAutoSearchActive } from "@/assetStore/storeAccess";
import { expandCharsetQuerySynonyms, GHOST_WORDS, jrpgHeroesCharsetHint, PERSON_WORDS, queryNpcGraphics, unmatchedNpcGraphicTerms } from "@/assets/charsetQuery";
import { findCharsetSemantic } from "@/assets/charsetSemantics";
import { sharedCharsetRow, sharedCharacterGraphicsCatalog } from "@/project/sharedCharacterFaceResolver";
import { faceReferenceMetadata, isAuthorableFaceReference, withFaceProfileIndex } from "@/project/faceReferenceMetadata";
import { charsetFrameIndex } from "@/assets/easyrpgRtp";
import { listDatabaseResourceOptions } from "@/editor/resourceOptions";
import { searchResources, type ResourceSearchKind, type ResourceSearchResult } from "@/assets/resourceSearch";
import { isPassable } from "@/project/collision";
import { resolveFontSelection } from "@/project/fontRegistry";
import { DEFAULT_DIALOGUE_STYLE_ID } from "@/project/dialogueStyles";
import { resolveVnLook } from "@/project/vnLook";
import { cellLayerTiles } from "@/project/mapLayers";
import { isCombinedTownCompatibleTileset } from "@/project/tilesetHarness/combinedTown";
import { isWaterChipsetTile } from "@/project/defaults/chipsetMapping";
import { COMBINED_TOWN_TILESET_ID, TILE } from "@/project/defaults/constants";
import { defaultToolTilesetId } from "@/project/defaults/outdoorTileset";
import { isLakeAutotileTile } from "@/project/defaults/lakeAutotile";
import { projectLint, type LintIssue } from "@/project/lint/projectLint";
import { checkReachability, type Point as ReachPoint } from "@/project/lint/reachability";
import { questDefId } from "@/project/quest/questDef";
import { projectRepository } from "@/project/persistence/repository";
import {
  confidenceScore,
  normalizePalettePresetId,
  paletteRolesForTile,
  tileCategoriesForTile,
  tileMetaLocked,
  tileMetaOrigin,
} from "@/project/tilesetPalette";
import type { Command, Condition, EventPage, GameEvent, GameMap, Project, TilesetDef } from "@/project/types";
import { findLayoutRegions, rankRegionsByCenter } from "@/project/mapLayoutPlan";
import { lintTilesetPalettes } from "@/editor/lint/tilesetPaletteLint";
import { verifyPlacedTiles } from "@/project/lint/postTileVerify";
import { passageMarkForTile } from "@/project/tilesetPassage";
import { requireMap } from "./mapHelpers";
import { analyzeCityForm, cityFormAdvice } from "./cityForm";
import { ToolError, type ToolDefinition, type ToolExecResult } from "./types";
import { COORD_SCHEMA } from "./schemaShapes";
import { validateArgs } from "./jsonSchema";
import { flatGroundIssues } from "./mapEmptiness";
import { areaUseIssues } from "./mapAreaUse";
import { deadEndExitIssues } from "./interiorExitLint";
import { presentItemBranchLists } from "@/project/eventCommands/presentItemBranches";

/** 호수/강 등 물 지형(레거시 WATER 상수 + 타일 그림판/오토타일). */
export function isMapWaterTile(tile: number): boolean {
  return tile === TILE.WATER || isWaterChipsetTile(tile) || isLakeAutotileTile(tile);
}

/** Numeric chipset constants only describe the compatible bundled atlas. */
function isWaterInTileset(map: GameMap, tileset: TilesetDef | undefined, tile: number): boolean {
  if (tile < 0) return false;
  if (!tileset) return (map.tilesetId ?? COMBINED_TOWN_TILESET_ID) === COMBINED_TOWN_TILESET_ID && isMapWaterTile(tile);
  return tileCategoriesForTile(tileset, tile).includes("water")
    || tileset.tileMeta?.[tile]?.tags?.includes("water") === true
    || (isCombinedTownCompatibleTileset(tileset) && isMapWaterTile(tile));
}

// 커맨드 트리를 재귀 순회(fork/choices/loop 분기 포함).
function walkCommands(commands: readonly Command[], visit: (command: Command) => void): void {
  for (const command of commands) {
    visit(command);
    if (command.kind === "choices") {
      for (const option of command.options) walkCommands(option.branch, visit);
      if (command.cancelBranch) walkCommands(command.cancelBranch, visit);
    } else if (command.kind === "presentItem") {
      for (const branch of presentItemBranchLists(command)) walkCommands(branch, visit);
    } else if (command.kind === "fork") {
      walkCommands(command.then, visit);
      if (command.else) walkCommands(command.else, visit);
    } else if (command.kind === "loop") {
      walkCommands(command.body, visit);
    }
  }
}

function eventPages(event: GameEvent): EventPage[] {
  return event.pages ?? [];
}

function conditionReferencesSwitch(condition: Condition | undefined, switchId: string): boolean {
  return condition?.kind === "switch" && condition.switchId === switchId;
}

function summarizeMapBackground(project: Project, map: GameMap): Record<string, unknown> {
  const background = map.background!;
  const set = oprnPanoramaSetOfImage(background.imageId);
  const visibility = mapBackgroundVisibility(map, project.tilesets[map.tilesetId]);
  return {
    ...(set ? { preset: set.id } : {}),
    imageId: background.imageId,
    layers: (background.layers ?? []).map((layer) => layer.imageId),
    showInEmptyCells: background.showInEmptyCells === true,
    /** 플레이에서 배경이 비치는 칸 수(0 이면 맵 바깥이 화면에 들어올 때만 보인다). */
    visibleCells: visibility.visible,
  };
}

const getProjectSummary: ToolDefinition = {
  name: "get_project_summary",
  description: "제목/맵 목록(크기·이벤트 수·맵 배경)/DB 카운트/스위치·변수/시작점/공통 글꼴·대화창·전투창 설정 요약을 반환한다.",
  mode: "read",
  parameters: { type: "object", properties: {} },
  run(project): ToolExecResult {
    const maps = Object.values(project.maps).map((map) => ({
      id: map.id,
      name: map.name,
      width: map.width,
      height: map.height,
      events: map.events.length,
      // 맵 배경(먼 배경) — 조수가 set_map_properties 뒤에 결과를 다시 읽을 길이 이것뿐이었다(2026-10-21 감사).
      ...(map.background ? { background: summarizeMapBackground(project, map) } : {}),
    }));
    const namedSwitches = project.switches.filter((entry) => entry.name !== "");
    const namedVariables = project.variables.filter((entry) => entry.name !== "");
    const data = {
      title: project.meta.title,
      appearance: {
        fonts: resolveFontSelection(project.system.fonts),
        dialogueStyle: project.system.dialogueStyle ?? DEFAULT_DIALOGUE_STYLE_ID,
        dialogueContainer: project.system.dialogueContainer ?? "box",
        dialogueFont: project.system.dialogueFont ?? null,
        vnLook: (() => {
          const eff = resolveVnLook(project);
          return eff ? { preset: eff.preset, source: project.meta.oprnVnLook ? "authored" : "relationship-default" } : null;
        })(),
        battleLook: project.system.battleLook ?? null,
      },
      startMapId: project.startMapId,
      startPos: project.startPos,
      maps,
      db: {
        items: project.database.items.length,
        enemies: project.database.enemies.length,
        troops: project.database.troops.length,
        actors: project.database.actors.length,
        equipment: project.database.equipment.length,
        skills: project.database.skills.length,
      },
      switches: namedSwitches.map((entry) => ({ id: entry.id, name: entry.name })),
      variables: namedVariables.map((entry) => ({ id: entry.id, name: entry.name })),
    };
    return { summary: `프로젝트 '${project.meta.title}' — 맵 ${maps.length}개, 아이템 ${data.db.items}, 트룹 ${data.db.troops}`, data };
  },
};

// 타일을 시맨틱 문자로 변환.
export function semanticChar(project: Project, map: GameMap, x: number, y: number, hasEvent: boolean): string {
  if (hasEvent) return "E";
  const i = y * map.width + x;
  const layers = cellLayerTiles(map, i);
  // 호수 오토타일·타일 그림판 물 — TILE.WATER(120)만 보면 호수를 못 찾는다.
  const tileset = project.tilesets[map.tilesetId ?? COMBINED_TOWN_TILESET_ID];
  if (layers.some((tile) => isWaterInTileset(map, tileset, tile))) return "~";
  const compatible = tileset ? isCombinedTownCompatibleTileset(tileset) : (map.tilesetId ?? COMBINED_TOWN_TILESET_ID) === COMBINED_TOWN_TILESET_ID;
  if ((compatible && layers.some((tile) => tile === TILE.TREE))
    || (tileset && layers.some((tile) => tile >= 0 && tileCategoriesForTile(tileset, tile).includes("tree")))) return "T";
  if (compatible && layers[0] === TILE.WALL) return "#";
  return isPassable(project, map, x, y) ? "." : "#";
}

/** 영역 안 물 타일(~) 바운딩 박스. 없으면 null. */
export function waterBoundsInMap(
  map: GameMap,
  x0: number,
  y0: number,
  x1: number,
  y1: number,
  tileset?: TilesetDef,
): { readonly cellCount: number; readonly x: number; readonly y: number; readonly w: number; readonly h: number } | null {
  let minX = Infinity;
  let minY = Infinity;
  let maxX = -1;
  let maxY = -1;
  let cellCount = 0;
  for (let y = y0; y < y1; y += 1) {
    for (let x = x0; x < x1; x += 1) {
      const layers = cellLayerTiles(map, y * map.width + x);
      if (!layers.some((tile) => isWaterInTileset(map, tileset, tile))) continue;
      cellCount += 1;
      if (x < minX) minX = x;
      if (y < minY) minY = y;
      if (x > maxX) maxX = x;
      if (y > maxY) maxY = y;
    }
  }
  if (cellCount === 0) return null;
  return { cellCount, x: minX, y: minY, w: maxX - minX + 1, h: maxY - minY + 1 };
}

const getMapRegion: ToolDefinition = {
  name: "get_map_region",
  description:
    "맵 영역을 시맨틱 문자 그리드(#=벽/통행불가, .=통행가능, ~=물/호수, T=나무, E=이벤트)로 반환한다. " +
    "data.water에 물 칸 수·바운딩 박스가 포함된다(호수 찾기용). 전체 맵(52×52)을 한 번에 부르지 말고 뷰포트/관심 영역(권장 ≤24×24)부터 조회하라.",
  mode: "read",
  invalidArgsExample: { mapId: "map_1", x: 0, y: 0, w: 10, h: 8 },
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string" },
      x: { type: "integer" },
      y: { type: "integer" },
      w: { type: "integer" },
      h: { type: "integer" },
    },
    required: ["mapId", "x", "y", "w", "h"],
  },
  run(project, args): ToolExecResult {
    const map = requireMap(project, args.mapId as string);
    const x0 = Math.max(0, args.x as number);
    const y0 = Math.max(0, args.y as number);
    const x1 = Math.min(map.width, x0 + (args.w as number));
    const y1 = Math.min(map.height, y0 + (args.h as number));
    const eventAt = new Map<string, GameEvent>();
    for (const event of map.events) eventAt.set(`${event.x},${event.y}`, event);
    const rows: string[] = [];
    for (let y = y0; y < y1; y += 1) {
      let row = "";
      for (let x = x0; x < x1; x += 1) {
        row += semanticChar(project, map, x, y, eventAt.has(`${x},${y}`));
      }
      rows.push(row);
    }
    const events = map.events
      .filter((event) => event.x >= x0 && event.x < x1 && event.y >= y0 && event.y < y1)
      .map((event) => {
        const catalog = eventCatalogFields(event);
        return {
          id: event.id,
          x: event.x,
          y: event.y,
          name: catalog.name,
          pages: catalog.pageCount,
          conditionKinds: catalog.conditionKinds,
          ...(catalog.characterId ? { characterId: catalog.characterId } : {}),
        };
      });
    const water = waterBoundsInMap(map, x0, y0, x1, y1, project.tilesets[map.tilesetId ?? COMBINED_TOWN_TILESET_ID]);
    const area = Math.max(1, (x1 - x0) * (y1 - y0));
    const large = area > 24 * 24;
    const warnings: string[] = [];
    if (large) {
      warnings.push(
        `영역 ${x1 - x0}×${y1 - y0}이 큼 — 다음엔 뷰포트 근처(≤24×24)로 좁혀 조회하세요. 호수는 data.water.bounds를 쓰세요.`,
      );
    }
    // 모델이 격자를 손으로 세면 틀린다(실측 2026-10-13: 7칸을 나열하며 «총 6칸»). 세어서 준다.
    const blockedCells: Array<{ x: number; y: number }> = [];
    rows.forEach((row, dy) => [...row].forEach((glyph, dx) => { if (glyph === "#" && blockedCells.length < 400) blockedCells.push({ x: x0 + dx, y: y0 + dy }); }));
    const waterSummary = water
      ? `물 ${water.cellCount}칸 bounds=(${water.x},${water.y}) ${water.w}×${water.h}`
      : "물 0칸";
    return {
      summary: `${map.name}(${map.id}) 영역 (${x0},${y0})~(${x1},${y1}) — 이벤트 ${events.length}개, 통행 불가(#) ${blockedCells.length}칸, ${waterSummary}`,
      data: {
        // 읽은 맵 id 를 결과에 되돌려준다 — 수정 요청에서 모델이 "무엇을 읽었는지"와 "무엇에 쓸지"를
        // 다른 맵으로 잘못 잇는 사고를 줄인다(2026-08-29 modify 진단 근본원인 15).
        mapId: map.id,
        mapName: map.name,
        grid: rows,
        blockedCells,
        legend: { "#": "통행 불가/벽", ".": "통행 가능", "~": "물/호수", T: "나무", E: "이벤트" },
        events,
        water: water
          ? { cellCount: water.cellCount, bounds: { x: water.x, y: water.y, w: water.w, h: water.h } }
          : { cellCount: 0, bounds: null },
      },
      ...(warnings.length > 0 ? { warnings } : {}),
    };
  },
};

const findEvents: ToolDefinition = {
  name: "find_events",
  description:
    "이벤트를 이름/id/대사/커맨드 종류/스위치 참조로 검색한다. 각 매치는 페이지 수·조건 kind·characterId 를 포함하므로, 새 NPC를 놓을 때 풍부한 예를 고른 뒤 get_event 로 템플릿을 읽어라.",
  mode: "read",
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string" },
      nameContains: { type: "string" },
      commandKind: { type: "string" },
      referencesSwitch: { type: "string" },
    },
  },
  run(project, args): ToolExecResult {
    const mapId = args.mapId as string | undefined;
    const nameContains = args.nameContains as string | undefined;
    const commandKind = args.commandKind as string | undefined;
    const referencesSwitch = args.referencesSwitch as string | undefined;
    const maps = mapId ? [requireMap(project, mapId)] : Object.values(project.maps);
    const matches: Array<{
      mapId: string;
      eventId: string;
      x: number;
      y: number;
      name: string;
      pageCount: number;
      conditionKinds: string[];
      characterId?: string;
    }> = [];
    for (const map of maps) {
      for (const event of map.events) {
        const pages = eventPages(event);
        const nameHit = !nameContains || eventSearchText(event).includes(nameContains);
        let commandHit = !commandKind;
        let switchHit = !referencesSwitch;
        for (const page of pages) {
          walkCommands(page.commands, (command) => {
            if (commandKind && command.kind === commandKind) commandHit = true;
            if (referencesSwitch) {
              if (command.kind === "setSwitch" && command.switchId === referencesSwitch) switchHit = true;
              if (command.kind === "fork" && conditionReferencesSwitch(command.condition, referencesSwitch)) switchHit = true;
            }
          });
          if (referencesSwitch && page.conditions.some((c) => conditionReferencesSwitch(c, referencesSwitch))) switchHit = true;
        }
        if (nameHit && commandHit && switchHit) {
          matches.push({
            mapId: map.id,
            eventId: event.id,
            x: event.x,
            y: event.y,
            ...eventCatalogFields(event),
          });
        }
      }
    }
    return { summary: `이벤트 ${matches.length}개 검색됨`, data: { matches } };
  },
};

function eventSearchText(event: GameEvent): string {
  const parts = [event.id, event.characterId ?? ""];
  for (const page of eventPages(event)) {
    parts.push(page.name);
    walkCommands(page.commands, (command) => {
      if (command.kind === "text") {
        if (command.body) parts.push(command.body);
        if (command.speaker) parts.push(command.speaker);
      }
    });
  }
  return parts.join("\n");
}

function eventCatalogFields(event: GameEvent): {
  name: string;
  pageCount: number;
  conditionKinds: string[];
  characterId?: string;
} {
  const pages = eventPages(event);
  const conditionKinds = [...new Set(pages.flatMap((page) => page.conditions.map((condition) => condition.kind)))];
  return {
    name: pages[0]?.name || event.id,
    pageCount: pages.length,
    conditionKinds,
    ...(event.characterId ? { characterId: event.characterId } : {}),
  };
}

// 이벤트 전체 내용 조회 — 수정(upsert_event) 전에 현재 페이지/커맨드를 읽는 용도.
// find_events는 위치만 주므로, 내용을 모른 채 덮어써 대사가 사라지는 사고를 막는다.
const getEvent: ToolDefinition = {
  name: "get_event",
  description: "이벤트의 전체 정의(위치/그래픽/페이지/커맨드)를 반환한다. upsert_event로 수정하기 전에 반드시 현재 내용을 이걸로 읽어라. 새 NPC를 놓을 때도 find_events 가 고른 풍부한 예를 템플릿으로 읽을 때 사용한다. 명령 한 줄을 수정·삭제하려면 includeCommandHashes를 켜거나, commandHashTarget으로 한 페이지와 필요한 줄의 해시만 읽는다.",
  mode: "read",
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string" },
      eventId: { type: "string" },
      includeCommandHashes: { type: "boolean", description: "명령 한 줄을 수정·삭제할 때 필요한 위치와 내용 해시를 포함한다." },
      commandHashTarget: {
        type: "object", description: "이벤트 본문을 생략하고 해당 페이지와 지정한 줄의 해시만 반환한다.",
        properties: {
          pageId: { type: "string", minLength: 1 },
          index: { type: "integer", minimum: 0, description: "확인할 줄 번호. 페이지 해시만 필요하면 생략한다." },
          branchPath: { type: "array", items: { type: "integer" }, description: "분기 안의 줄이면 명령과 분기 번호를 순서대로 넣는다." },
        },
        required: ["pageId"], additionalProperties: false,
      },
    },
    required: ["mapId", "eventId"],
  },
  run(project, args): ToolExecResult {
    const map = requireMap(project, args.mapId as string);
    const eventId = args.eventId as string;
    const event = map.events.find((entry) => entry.id === eventId);
    if (!event) {
      const known = map.events.slice(0, 10).map((entry) => entry.id).join(", ") || "(없음)";
      throw new ToolError(`이벤트를 찾을 수 없습니다: ${eventId} (이 맵의 이벤트: ${known})`, { code: "event-not-found", mapId: map.id });
    }
    const pages = event.pages ?? [];
    if (args.commandHashTarget !== undefined) {
      const { pageId, index, branchPath = [] } = args.commandHashTarget as { pageId: string; index?: number; branchPath?: number[] };
      const page = pages.find(entry => entry.id === pageId);
      if (!page) throw new ToolError("지정한 이벤트 페이지를 찾을 수 없습니다.", { code: "event-page-not-found", mapId: map.id });
      const command = index === undefined ? undefined : resolveCommandListAtPath(page.commands, [...branchPath, index])?.[index];
      if (index !== undefined && (branchPath.length % 2 !== 0 || !command)) {
        throw new ToolError("지정한 페이지의 명령 줄을 찾을 수 없습니다.", { code: "event-command-not-found", mapId: map.id });
      }
      return {
        summary: "선택한 이벤트 페이지의 명령 해시를 읽었습니다.",
        data: { pageId, expectedPageHash: eventCommandListHash(page.commands), ...(command && { expectedHash: eventCommandHash(command) }) },
      };
    }
    return {
      summary: `이벤트 '${event.id}' (${event.x},${event.y}) — 페이지 ${pages.length}개`,
      data: {
        ...(args.includeCommandHashes === true ? {
          pageHashes: pages.map(page => ({ pageId: page.id, pageHash: eventCommandListHash(page.commands) })),
        } : {}),
        event,
        ...(args.includeCommandHashes === true ? {
          commandHashes: pages.map(page => ({ pageId: page.id, commands: commandHashes(page.commands) })),
        } : {}),
      },
    };
  },
};

type CommandHashEntry = { index: number; branchPath: readonly number[]; hash: string };

function commandHashes(commands: readonly Command[], branchPath: readonly number[] = []): CommandHashEntry[] {
  return commands.flatMap((command, index) => [
    { index, branchPath, hash: eventCommandHash(command) },
    ...eventCommandBranches(command).flatMap(branch => commandHashes(branch.commands, [...branchPath, index, branch.branchIndex])),
  ]);
}

const findSwitchUsage: ToolDefinition = {
  name: "find_switch_usage",
  description: "스위치의 전 맵 이벤트/커먼이벤트/트룹 전투이벤트 역참조를 찾는다.",
  mode: "read",
  parameters: { type: "object", properties: { switchId: { type: "string" } }, required: ["switchId"] },
  run(project, args): ToolExecResult {
    const switchId = args.switchId as string;
    const usages: Array<{ scope: string; id: string; kind: string }> = [];
    const scan = (scope: string, id: string, commands: readonly Command[], conditions: readonly Condition[] = []): void => {
      for (const condition of conditions) {
        if (conditionReferencesSwitch(condition, switchId)) usages.push({ scope, id, kind: "condition" });
      }
      walkCommands(commands, (command) => {
        if (command.kind === "setSwitch" && command.switchId === switchId) usages.push({ scope, id, kind: "setSwitch" });
        if (command.kind === "fork" && conditionReferencesSwitch(command.condition, switchId)) usages.push({ scope, id, kind: "fork" });
      });
    };
    for (const map of Object.values(project.maps)) {
      for (const event of map.events) {
        for (const page of eventPages(event)) scan(`map:${map.id}`, `${event.id}/${page.id}`, page.commands, page.conditions);
        scan(`map:${map.id}`, event.id, event.commands);
      }
    }
    for (const common of project.commonEvents) scan("commonEvent", common.id, common.commands);
    for (const troop of project.database.troops) {
      for (const page of troop.battleEventPages ?? []) scan(`troop:${troop.id}`, page.id ?? "page", page.commands ?? []);
    }
    return { summary: `스위치 '${switchId}' 사용처 ${usages.length}건`, data: { usages } };
  },
};

const RESOURCE_KINDS: readonly (ResourceSearchKind | "picture" | "faceset" | "battler" | "windowskin")[] = ["tile", "charset", "monster", "backdrop", "bgm", "se", "picture", "faceset", "battler", "windowskin"];

/**
 * 창 그림(윈도스킨·시스템 그림) 검색 — 스토어로 넣은 창 테두리 팩이 먼저 보인다. 예전엔 이 종류가 list_resources 에 없어서,
 * 「한지·옻칠 동양풍 창 테두리」를 넣어 두고도 「창 테두리를 한지풍으로」에 조수가 picture 만 뒤져 0건 → 대사창 프리셋(joseon)만
 * 바꾸고 「한지 창 그림 없음」이라 보고했다(2026-10-31 스토어 검증).
 */
function searchWindowSkins(project: Project, query: string): Pick<ResourceSearchResult, "id" | "label" | "description">[] {
  const needle = query.trim().toLocaleLowerCase();
  const browse = needle.length === 0 || needle === "*" || needle === "all" || needle === "전체";
  const terms = needle.split(/\s+/u).filter(Boolean);
  const rows = listDatabaseResourceOptions("system", project)
    .map((option) => {
      const store = option.id.startsWith("store_");
      return {
        id: option.id, label: option.name, store,
        description: `${store ? "스토어로 넣은 " : ""}창 그림 — set_project_settings{resources:{systemResourceId:"${option.id}"}, dialogue:{style:"classic"}} 한 번으로 대사·선택지·메뉴·상점·타이틀 창에 건다.`,
        haystack: [option.id, option.name, ...(option.searchTerms ?? [])].join(" ").toLocaleLowerCase(),
      };
    })
    .sort((a, b) => Number(b.store) - Number(a.store));
  // 창 그림은 몇 장뿐이다 — 「한지풍」처럼 이름에 없는 낱말이면 0건 대신 전부 보여 이름을 읽고 고르게 한다.
  const hits = browse ? rows : rows.filter((row) => terms.some((term) => row.haystack.includes(term)));
  return (hits.length ? hits : rows).map(({ id, label, description }) => ({ id, label, description }));
}

/**
 * 아군 측면 전투 도트 시트(battleCharset) 검색 — 공용 시트와 스토어로 넣은 시트(무기별 전사 팩 등)를 함께 본다.
 * 예전엔 이 종류가 list_resources 에 없어서, 스토어로 「전사 - 전투 도끼」 시트를 넣어 두고도 조수가 charset 만 뒤지다
 * 「전투용 도끼 그림 없음」이라 보고했다(2026-10-31 스토어 검증). 낱말마다 이름·id·시트 태그 중 하나에 맞아야 한다.
 */
function searchPartyBattlers(project: Project, query: string): Pick<ResourceSearchResult, "id" | "label" | "description">[] {
  const needle = query.trim().toLocaleLowerCase();
  const browse = needle.length === 0 || needle === "*" || needle === "all" || needle === "전체";
  const terms = needle.split(/\s+/u).filter(Boolean);
  const rows = listDatabaseResourceOptions("battleCharset", project).map((option) => {
    const meta = project.assets.uploaded?.[option.id]?.meta as unknown as { oprnBattler?: { role?: string; tags?: readonly string[]; nameEn?: string } } | undefined;
    const battler = meta?.oprnBattler;
    const store = option.id.startsWith("store_");
    const words = [option.id, option.name, ...(option.searchTerms ?? []), battler?.role ?? "", battler?.nameEn ?? "", ...(battler?.tags ?? [])];
    return {
      id: option.id,
      label: option.name,
      description: `${store ? "스토어로 넣은 " : ""}아군 측면 전투 시트 — upsert_actor 의 battleCharacterResourceId 에 이 id 를 그대로 쓴다.${battler?.tags?.length ? ` 태그: ${battler.tags.join(", ")}` : ""}`,
      store,
      haystack: words.join(" ").toLocaleLowerCase(),
    };
  });
  return rows
    .filter((row) => browse || terms.every((term) => row.haystack.includes(term)))
    // 사용자가 받아 둔 스토어 시트가 먼저 보이게 한다.
    .sort((a, b) => Number(b.store) - Number(a.store))
    .map(({ id, label, description }) => ({ id, label, description }));
}

/**
 * 얼굴 검색. 번들 얼굴은 공용 대응표의 사람 말 라벨("금발 여성")과 **짝 걷기 그림**을 함께 준다.
 * 예전엔 조수가 본 얼굴 목록이 "Actor2 얼굴 4 · EasyRPG" 같은 이름뿐이라 번호로 찍었다(2026-09-28 전수 조사).
 * 업로드·생성 얼굴은 DB 피커와 같은 목록에서 이름·id 로 찾는다.
 */
type StaticPortraitSearchRow = {
  readonly id: string;
  readonly setId: string;
  readonly name: string;
  readonly description: string;
  readonly haystack: string;
  readonly isBase: boolean;
};

const EXPRESSION_QUERY_RE = /smile|happy|content|surprised|embarrassed|doubtful|serious|annoyed|angry|sad|crying|worried|determined|shy|wink|눈웃음|기쁨|웃음|흐뭇|놀람|당황|의심|진지|짜증|분노|화남|슬픔|울음|걱정|결의|수줍|윙크/iu;

let cachedStaticPortraitRows: StaticPortraitSearchRow[] | null = null;
function staticSharedPortraitSearchRows(): readonly StaticPortraitSearchRow[] {
  if (!cachedStaticPortraitRows) {
    cachedStaticPortraitRows = SHARED_PORTRAIT_ASSETS.map((asset) => {
      const look = faceLookText(asset.id);
      const otherExprs = sharedPortraitExpressionsOfSet(asset.setId).filter((expression) => expression !== "base").join("·");
      const exprGuide = otherExprs
        ? `얼굴 바꾸기에 이 id 를 쓰면 이어지는 대사의 emotion(happy·sad·angry·surprised)이 같은 인물의 표정 그림으로 바꾼다. 다른 표정은 끝의 -base 를 ${otherExprs} 로 바꾼다.`
        : "이 인물의 기본 표정(base) 초상.";
      const description = `${look ? `${look} ` : ""}${sharedPortraitReferenceNote(asset.setId)} ${asset.mode === "full" ? "전신 — 대사 창 뒤에 크게 선다" : "흉상 — 대사 창 옆 초상"}. ${exprGuide}`;
      return {
        id: asset.id,
        setId: asset.setId,
        name: asset.name,
        description,
        haystack: `${asset.id} ${asset.name} ${look ?? ""} ${asset.mode === "full" ? "전신 full body 초상 portrait" : "흉상 bust 초상 portrait"}`.toLowerCase(),
        isBase: asset.id.endsWith("-base"),
      };
    });
  }
  return cachedStaticPortraitRows;
}

/** 브라우징(query:"*") 시 구 EasyRPG 목록이나 특정 팩 하나만 상위 20칸을 채우지 않도록 팩별로 라운드 로빈 교차 배치한다. */
function interleaveByPack<T extends { readonly id: string }>(items: readonly T[]): T[] {
  const bucketOf = (id: string): string => {
    if (id.includes("fantasy-people") || id.startsWith("shared-fp-")) return "fantasy-people";
    if (id.includes("heroes") || id.startsWith("shared-hr-")) return "heroes";
    if (id.includes("wizarding") || id.startsWith("shared-wz-")) return "wizarding";
    if (id.includes("scarloxy-people") || id.startsWith("shared-sc-")) return "scarloxy";
    if (id.startsWith("shared-modern-")) return "modern";
    return "classic";
  };
  const order = ["fantasy-people", "classic", "heroes", "wizarding", "scarloxy", "modern"] as const;
  const buckets = new Map<string, T[]>(order.map((k) => [k, []]));
  for (const item of items) buckets.get(bucketOf(item.id))!.push(item);
  const lists = order.map((k) => buckets.get(k)!).filter((list) => list.length > 0);
  const out: T[] = [];
  const max = Math.max(0, ...lists.map((list) => list.length));
  for (let i = 0; i < max; i += 1) {
    for (const list of lists) {
      if (i < list.length) out.push(list[i]!);
    }
  }
  return out;
}

function searchFacesets(project: Project, query: string): Pick<ResourceSearchResult, "id" | "label" | "description">[] {
  return withFaceProfileIndex(project.resourceProfiles, () => {
    const needle = query.trim().toLowerCase();
    const browse = needle.length === 0 || needle === "*" || needle === "all" || needle === "전체";
    const terms = browse ? [] : needle.split(/\s+/).filter(Boolean);
    // 리소스 id 형태(하이픈/밑줄 포함, 예: shared-people1-boy-expressions-full-wink)는 동의어 확장을 하지 않는다 —
    // id 안의 "boy" 가 "소년" 으로 확장되어 다른 인물 350건이 섞이는 것을 막는다.
    const expandedTerms = terms.map((term) => (/[-_]/u.test(term) ? [term] : expandCharsetQuerySynonyms(term)));
    const matchesTerms = (haystack: string) => browse || expandedTerms.every((alts) => alts.some((alt) => haystack.includes(alt)));
    const wantsExpression = !browse && EXPRESSION_QUERY_RE.test(needle);
    const reviewedCharacterGraphics = sharedCharacterGraphicsCatalog();
    const pairedSprites = new Map<string, string[]>();
    const pairedTagsByFaceId = new Map<string, string[]>();
    const pairedSpritesBySetId = new Map<string, string[]>();
    const pairedTagsBySetId = new Map<string, string[]>();
    const pairedNotes = new Map<string, string[]>();
    for (const row of reviewedCharacterGraphics.mappings) {
      if (row.status !== "mapped" || !row.faceResourceId) continue;
      const override = project.charsetLabels?.find(label => label.textureKey === row.textureKey && label.characterIndex === row.characterIndex && label.label.trim());
      const semantic = findCharsetSemantic(row.textureKey, row.characterIndex);
      const label = override?.label.trim() ?? semantic?.label ?? row.label;
      const pairText = `${row.textureKey}#${row.characterIndex} ${label} (${row.quality})`;
      pairedSprites.set(row.faceResourceId, [...(pairedSprites.get(row.faceResourceId) ?? []), pairText]);
      const extraTags = semantic ? [semantic.label, ...semantic.tags].join(" ") : label;
      pairedTagsByFaceId.set(row.faceResourceId, [...(pairedTagsByFaceId.get(row.faceResourceId) ?? []), extraTags]);
      const setId = sharedExpressionSetIdOf(row.faceResourceId);
      if (setId) {
        pairedSpritesBySetId.set(setId, [...(pairedSpritesBySetId.get(setId) ?? []), pairText]);
        pairedTagsBySetId.set(setId, [...(pairedTagsBySetId.get(setId) ?? []), extraTags]);
      }
      if (row.quality !== "exact") pairedNotes.set(row.faceResourceId, [...(pairedNotes.get(row.faceResourceId) ?? []), row.note]);
    }
    const uploaded = project.assets.uploaded;
    // 프로젝트 외형 레코드(스토어 캐릭터 팩·char-gen-v2·공방)에 묶인 초상도 짝 걷기 그림의 라벨·태그·설명으로 검색되게 색인한다.
    const appearanceInfoByPortraitId = new Map<string, { label: string; pairText: string; extraTags: string; isExpression: boolean }>();
    for (const record of project.database.characterAppearances ?? []) {
      const cs = record.charset;
      const override = cs
        ? project.charsetLabels?.find((label) => label.textureKey === cs.resourceId && label.characterIndex === cs.characterIndex)
        : undefined;
      const label = override?.label?.trim() || record.name;
      const pairText = cs ? `${cs.resourceId}#${cs.characterIndex} ${label} (프로젝트 외형 ${record.id})` : `프로젝트 외형 ${record.id}`;
      const extraTags = [record.name, record.description, override?.label ?? "", ...(override?.tags ?? []), override?.appearance ?? ""].filter(Boolean).join(" ");
      const baseIds = new Set<string>([
        record.face?.resourceId,
        record.bust?.resourceId,
        record.full?.resourceId,
        record.portraitExpressions?.face?.base,
        record.portraitExpressions?.bust?.base,
        record.portraitExpressions?.full?.base,
      ].filter((id): id is string => Boolean(id)));
      const register = (id: string | undefined, isExpression: boolean) => {
        if (!id || appearanceInfoByPortraitId.has(id)) return;
        appearanceInfoByPortraitId.set(id, { label, pairText, extraTags, isExpression });
      };
      for (const id of baseIds) register(id, false);
      for (const exprMap of [record.portraitExpressions?.face, record.portraitExpressions?.bust, record.portraitExpressions?.full]) {
        for (const [exprKey, id] of Object.entries(exprMap ?? {})) {
          if (id) register(id, exprKey !== "base" && exprKey !== "neutral" && !baseIds.has(id));
        }
      }
    }
    const bundledRaw = reviewedCharacterGraphics.faces.filter(face => !uploaded?.[face.resourceId] && isAuthorableFaceReference(face.resourceId, project)).map((face) => {
      const paired = pairedSprites.get(face.resourceId) ?? [];
      const pairedTags = (pairedTagsByFaceId.get(face.resourceId) ?? []).join(" ");
      const metadata = faceReferenceMetadata(face.resourceId, face.label, project);
      const traits = metadata.searchTerms.join(" ");
      return {
        id: face.resourceId,
        label: metadata.name,
        // 그림 설명(나이·종류·외형)을 맨 앞에 — 설명은 240자에서 잘린다(2026-10-25 J35: 이름표만 보고 노인 얼굴을 「젊은 제페토」에게 줬다).
        description: `${metadata.description} ${paired.length > 0
          ? `짝 걷기 그림: ${paired.join(", ")}. ${(pairedNotes.get(face.resourceId) ?? []).join(" ")}`
          : "짝 걷기 그림 없음 — 걷기 그림과 같은 인물인지 직접 확인하고 쓴다."}`.trim(),
        haystack: `${face.resourceId} ${metadata.name} ${traits} ${metadata.description} ${paired.join(" ")} ${pairedTags}`.toLowerCase(),
      };
    });
    const bundled = browse ? interleaveByPack(bundledRaw) : bundledRaw;
    const bundledIds = new Set(bundled.map((face) => face.id));
    type FaceRow = { id: string; label: string; description: string; haystack: string };
    const uploadedBase: FaceRow[] = [];
    const uploadedExpr: FaceRow[] = [];
    const otherBundledBase: FaceRow[] = [];
    const otherBundledExpr: FaceRow[] = [];
    const othersSeen = new Set<string>();
    const isBundledExpressionVariant = (id: string): boolean => /-expressions-(?:0[1-9]|1\d)$/u.test(id);
    const pushOther = (id: string, name: string, searchTerms: readonly string[] | undefined) => {
      if (bundledIds.has(id) || othersSeen.has(id)) return;
      if (findSharedPortrait(id) && !uploaded?.[id]) return;
      othersSeen.add(id);
      const isUploaded = Boolean(uploaded?.[id]);
      const appInfo = appearanceInfoByPortraitId.get(id);
      const baseDesc = faceReferenceMetadata(id, name, project).description || "업로드·생성 얼굴";
      const description = appInfo ? `${baseDesc} 짝 걷기 그림: ${appInfo.pairText}.`.trim() : baseDesc;
      const haystack = `${id} ${name} ${(searchTerms ?? []).join(" ")} ${appInfo?.extraTags ?? ""} ${appInfo?.pairText ?? ""}`.toLowerCase();
      if (!matchesTerms(haystack)) return;
      const item: FaceRow = { id, label: appInfo ? `${appInfo.label} (${name})` : name, description, haystack };
      if (isUploaded) {
        if (appInfo?.isExpression) uploadedExpr.push(item);
        else uploadedBase.push(item);
      } else if (appInfo?.isExpression || isBundledExpressionVariant(id)) {
        otherBundledExpr.push(item);
      } else {
        otherBundledBase.push(item);
      }
    };
    for (const option of listDatabaseResourceOptions("faceset", project)) {
      pushOther(option.id, option.name, option.searchTerms);
    }
    // 스토어 캐릭터 팩·외형 레코드의 흉상·전신 초상은 kind:"picture" 로 저장된다 — faceset 검색·portraitMode:'bust'|'full' 에서도 찾히게 포함한다.
    for (const [portraitId, appInfo] of appearanceInfoByPortraitId.entries()) {
      const asset = uploaded?.[portraitId];
      if (!asset) continue;
      pushOther(portraitId, asset.name || appInfo.label, undefined);
    }
    const uploadedOthers = wantsExpression ? [...uploadedBase, ...uploadedExpr] : uploadedBase;
    const otherBundled = wantsExpression ? [...otherBundledBase, ...otherBundledExpr] : [...otherBundledBase, ...otherBundledExpr];
    // 공용 흉상·전신도 짝 걷기 그림의 태그·라벨을 함께 검색한다.
    // 표정 파생(16종)이 한 인물당 16칸을 차지해 다른 인물(FantasyPeople·Wizarding·Scarloxy 등)을 밀어내지 않도록
    // 표정을 명시한 질의가 아니면 -base 초상을 먼저 보여 준다.
    const portraits: { id: string; label: string; description: string; haystack: string; isBase: boolean }[] = [];
    for (const row of staticSharedPortraitSearchRows()) {
      if (uploaded?.[row.id]) continue;
      const pairedTags = (pairedTagsBySetId.get(row.setId) ?? []).join(" ");
      const pairedList = pairedSpritesBySetId.get(row.setId) ?? [];
      const fullHaystack = pairedTags ? `${row.haystack} ${pairedList.join(" ")} ${pairedTags}`.toLowerCase() : row.haystack;
      if (!browse && !matchesTerms(fullHaystack)) continue;
      portraits.push({
        id: row.id,
        label: faceReferenceMetadata(row.id, row.name, project).name,
        description: pairedList.length > 0 ? `${row.description} 짝 걷기 그림: ${pairedList.join(", ")}.` : row.description,
        haystack: fullHaystack,
        isBase: row.isBase,
      });
    }
    const basePortraitsRaw = portraits.filter(asset => asset.isBase);
    const exprPortraits = portraits.filter(asset => !asset.isBase);
    const basePortraits = browse ? interleaveByPack(basePortraitsRaw) : basePortraitsRaw;
    const orderedPortraits = wantsExpression ? portraits : [...basePortraits, ...exprPortraits];
    // 프로젝트에 직접 넣은 업로드/스토어/char-gen-v2 초상(uploadedBase)만 번들보다 맨 앞에 두고,
    // 번들 표정 시트(shared-*-expressions-00..15)가 기본 짝 얼굴(easyrpg/FantasyPeople)을 가리지 않게 뒤에 둔다.
    const candidates = browse
      ? [
          ...uploadedBase,
          ...Array.from({ length: Math.max(bundled.length, basePortraits.length) }, (_, i) => [bundled[i], basePortraits[i]])
            .flat().filter((face): face is (typeof bundled)[number] => face !== undefined),
          ...otherBundledBase,
          ...uploadedExpr,
          ...exprPortraits,
          ...otherBundledExpr,
        ]
      : [...uploadedOthers, ...bundled, ...orderedPortraits, ...otherBundled, ...(wantsExpression ? [] : uploadedExpr)];
    const seen = new Set<string>();
    return candidates
      .filter((face) => matchesTerms(face.haystack))
      .filter((face) => {
        if (seen.has(face.id)) return false;
        seen.add(face.id);
        return true;
      })
      .map(({ haystack: _haystack, ...face }) => ({ id: face.id, label: face.label, description: face.description }));
  });
}

function faceForNpcGraphic(project: Project, textureKey: string, characterIndex: number): { readonly resourceId: string; readonly quality: string } | null {
  const appearance = findAppearanceForCharset(project, textureKey, characterIndex);
  const fromAppearance = appearancePrimaryPortrait(appearance, "face");
  if (fromAppearance) return { resourceId: fromAppearance.resourceId, quality: "exact" };
  const row = sharedCharsetRow(textureKey, characterIndex);
  return row?.status === "mapped" && row.faceResourceId ? { resourceId: row.faceResourceId, quality: row.quality } : null;
}

/** 일반 질의(주인공·영웅·기본 목록)에서만 JRPG 영웅 칩 안내를 붙인다 — 특정 인물을 찾는 질의에는 군더더기다. */
function jrpgHeroesHintForNpcList(project: Project, query: string | undefined): { hint?: string } {
  const hint = jrpgHeroesCharsetHint(project.charsetLabels, query);
  return hint ? { hint } : {};
}

const listNpcGraphics: ToolDefinition = {
  name: "list_npc_graphics",
  description: "NPC/캐릭터셋 후보의 실제 칩 이미지를 번호 순서로 보여주고 이름·외형·selectionId·nativeGraphic과 1:1 검토된 짝 얼굴(face)·흉상/전신 초상(portraitOptions)을 함께 조회한다. 프로젝트에 넣은 char-gen-v3·스토어·업로드 캐릭터가 있으면 최우선으로 표시되고, 번들 FantasyPeople 200종 + Astra Master 4,112종(판타지 840·현대/학원 800·무림/조선 520·SF 352·리빙/신화 280·메카/안드로이드/외계 320·바람의나라 몬스터 200·동물 대백과 240·판타지 몬스터 320·SF 크리처/파트너 240)·ScarloxyPeople 126종·Wizarding 35종·Heroes1 8종·Modern 24종·Undead 16종·EasyRPG RTP 등 방대한 직업·역할·동물·몬스터·메카 캐릭터가 들어 있으므로, 구체적 역할·외형·종(예: 대장장이, 시바견, 도토리 다람쥐, 안드로이드, 슬라임, 청룡, 구미호, 넷러너, 조선 양반, 할머니)으로 검색해 실제 그림을 보고 selectionId 또는 nativeGraphic을 그대로 쓴다. 상위 20개를 반환한다. "
    + "이름 있는 새 인물인데 보여준 칸 중 요청한 생김새(머리 색·길이, 수염, 머리쓰개, 옷 색)와 맞는 것이 없으면 가장 가까운 칸으로 놓고 find_tools 로 generate_walk_chip 을 찾아 불러 그 인물의 걷기 칩을 만든다(수 분, 기다리지 않는다).",
  mode: "read",
  parameters: {
    type: "object",
    properties: {
      query: { type: "string", description: "선택 검색어. 생략하면 기본 NPC 후보를 반환한다." },
    },
  },
  run(project, args): ToolExecResult {
    const rawQuery = typeof args.query === "string" ? args.query : undefined;
    // 유령인 사람(「하얀 드레스의 여자 유령」): 사람 칩을 찾고 반투명 빛으로 그리게 한다 — 시트 유령 몬스터 칩은 만화풍 이불 유령이라
    // 사람 유령 자리에 놓으면 고무 오리처럼 읽혔다(2026-10-25 심사 J66).
    const personGhost = !!rawQuery && GHOST_WORDS.test(rawQuery) && PERSON_WORDS.test(rawQuery);
    const query = personGhost ? rawQuery!.replace(new RegExp(GHOST_WORDS.source, "giu"), " ").replace(/\s+/gu, " ").trim() : rawQuery;
    const found = queryNpcGraphics(query, 20, project.charsetLabels);
    const partial = !!query && found.some((match) => unmatchedNpcGraphicTerms(query, match.entry).length > 0);
    const matches = found.map((match) => {
      const appearance = findAppearanceForCharset(project, match.entry.textureKey, match.entry.characterIndex);
      const face = faceForNpcGraphic(project, match.entry.textureKey, match.entry.characterIndex);
      return {
        selectionId: `charset:${match.entry.textureKey}:${match.entry.characterIndex}`,
        textureKey: match.entry.textureKey,
        characterIndex: match.entry.characterIndex,
        label: match.entry.label,
        gender: match.entry.gender,
        age: match.entry.age,
        tags: match.entry.tags,
        ...(match.entry.appearance ? { appearance: match.entry.appearance } : {}),
        ...(appearance ? { appearanceId: appearance.id } : {}),
        // 이 그림의 검토된 짝 얼굴. null 이면 맞는 얼굴이 없다 — 다른 얼굴을 붙이지 말 것.
        face,
        portraitOptions: (() => {
          if (appearance) {
            const opts = appearancePortraitOptions(appearance);
            if (opts.length > 0) return opts;
          }
          if (!face) return [];
          if (project.assets.uploaded?.[face.resourceId]) return [{ mode: "face", resourceId: face.resourceId, note: "사용자 업로드 그림" }];
          const setId = sharedExpressionSetIdOf(face.resourceId);
          // 현대 연애 칩의 짝은 48px 얼굴이 아니라 흉상 base 다 — 같은 그림을 「face」로 한 번 더 싣지 않는다.
          return [...(findSharedPortrait(face.resourceId) ? [] : [{ mode: "face", resourceId: face.resourceId }]), ...SHARED_PORTRAIT_ASSETS
            .filter((asset) => asset.setId === setId && asset.expression === "base")
            .map((asset) => ({ mode: asset.mode, resourceId: asset.id, note: sharedPortraitReferenceNote(asset.setId) }))];
        })(),
        nativeGraphic: {
          sprite: { type: match.entry.spriteType ?? "bundled", id: match.entry.textureKey },
          direction: "down",
          pattern: charsetFrameIndex({ characterIndex: match.entry.characterIndex, direction: "down", pattern: 1 }),
          ...(appearance ? { appearanceId: appearance.id } : {}),
        },
      };
    });
    const label = query && query.trim().length > 0 ? `"${query}"` : "기본";
    return {
      summary: `NPC 그래픽 ${matches.length}개 조회(${label})`,
      data: {
        matches,
        ...(personGhost ? { ghostHint: "유령인 사람이다: 위 사람 칩(외형이 맞는 것)을 고르고 그 이벤트 페이지 graphic 에 blendMode:'add' 를 더해 반투명 빛으로 그린다. 흰 시트 유령 몬스터 칩(easyrpg monster1 「유령」)은 만화풍 이불 유령이라 사람 유령에 쓰지 않는다." } : {}),
        ...(partial
          ? { partial: `모든 낱말이 맞는 칸이 없어 가장 많이 맞는 칸을 보였다 — 각 칸의 appearance 를 읽고 가장 가까운 것을 놓는다.${storeAutoSearchActive() ? " 스토어 자동 검색이 켜져 있으므로 store_search{query, kind:\"character\"} 로 어울리는 캐릭터 팩을 먼저 찾아볼 수 있다." : ""} 이름 있는 인물이면 그다음 find_tools 로 generate_walk_chip 을 찾아 그 생김새 설명으로 부른다(외형을 만들어 잇고 수 분 뒤 새 걷기 칩으로 바꾼다 — 기다리지 않는다). 보고에 «맞는 그림 없음 — 걷기 칩 만드는 중»을 적는다.` } : {}),
        ...(matches.length === 0 && query && query.trim().length > 0
          ? { hint: `0건이다. 검색어는 낱말 하나로(예: 여학생, 남학생, 카페 점원, 교수, 정장) 줄이거나 query 를 생략해 기본 후보를 본다. 여러 낱말을 공백으로 이으면 모두 맞아야 한다.${storeAutoSearchActive() ? " 스토어 자동 검색이 켜져 있으므로 store_search{query, kind:\"character\"} 로 에셋 스토어에서 찾아볼 수도 있다." : ""}` }
          : jrpgHeroesHintForNpcList(project, query)),
      },
    };
  },
};

const listResources: ToolDefinition = {
  name: "list_resources",
  description: "리소스를 검색한다. kind: tile/charset/monster/backdrop/bgm/se(시맨틱 검색), picture(업로드·생성·공용 사물 그림 name/id 부분 일치, 사물은 영어도 검색: clock/book), battler(아군 측면 전투 도트 시트 — 스토어로 넣은 무기별 전사·직업 시트 포함, 결과 id 를 upsert_actor 의 battleCharacterResourceId 로. 「도끼 든 전사」처럼 전투 모습을 바꿀 때 먼저 찾는다), windowskin(창 그림·창 테두리 — 스토어로 넣은 윈도스킨 포함, 「창 테두리를 ○○풍으로」는 먼저 이것을 찾는다) 또는 faceset(얼굴·흉상·전신: 라벨·특징·짝 걷기 그림으로 검색). portraitMode로 얼굴/흉상/전신을 고를 수 있다. 일반 NPC는 검토된 짝 얼굴이 자동으로 붙으며, 큰 초상은 같은 인물의 후보를 확인해 face.resourceId로 명시한다. kind:\"tile\" 은 mapId(또는 tilesetId)의 타일셋에서 찾는다 — 생략하면 시작 맵의 타일셋.",
  mode: "read",
  parameters: {
    type: "object",
    properties: {
      kind: { type: "string", enum: RESOURCE_KINDS, description: "리소스 종류(생략 시 query 내용으로 자동 추정)" },
      query: { type: "string", description: "검색어(생략 또는 '*' 시 전체 둘러보기)" },
      portraitMode: { type: "string", enum: ["face", "bust", "full"], description: "kind:faceset 전용. 얼굴 낱장/흉상/전신을 구분해 검색. 생략하면 모두 포함한다. query:'*'로 해당 모양 전체를 페이지별로 둘러본다." },
      mapId: { type: "string", description: "kind:tile 일 때 이 맵의 타일셋에서 찾는다" },
      tilesetId: { type: "string", description: "kind:tile 일 때 이 타일셋에서 찾는다(mapId 보다 우선)" },
      offset: { type: "integer", minimum: 0, description: "시작 위치(기본 0)" },
      limit: { type: "integer", minimum: 1, maximum: 50, description: "반환 개수(기본 20, 최대 50; 초과 시 자동 50으로 보정)" },
    },
    required: [],
  },
  run(project, args): ToolExecResult {
    const rawQuery = typeof args.query === "string" ? args.query : "*";
    const inferKind = (q: string): typeof RESOURCE_KINDS[number] => {
      const low = q.toLowerCase();
      if (/face|portrait|bust|초상|얼굴/.test(low)) return "faceset";
      if (/window|skin|창|테두리/.test(low)) return "windowskin";
      if (/bgm|music|theme|음악/.test(low)) return "bgm";
      if (/sfx|se|sound|효과음/.test(low)) return "se";
      if (/monster|enemy|boss|몬스터|적/.test(low)) return "monster";
      if (/char|npc|actor|hero|걷기|캐릭터/.test(low)) return "charset";
      if (/battler|전투/.test(low)) return "battler";
      if (/tile|타일/.test(low)) return "tile";
      return "backdrop";
    };
    const kind = typeof args.kind === "string" && args.kind.trim()
      ? RESOURCE_KINDS.find(entry => entry === args.kind)
      : inferKind(rawQuery);
    if (!kind) throw new ToolError(`알 수 없는 리소스 종류: ${String(args.kind)}`, { code: "invalid-kind" });
    args.query = rawQuery;
    // 모델이 선택 인자를 빈 값(null·"")으로 채워 보내는 일이 잦다 — 얼굴 전용 인자는 빈 값이면 없는 것으로 본다.
    if (args.portraitMode === null || args.portraitMode === "" || kind !== "faceset") delete args.portraitMode;
    if (args.portraitMode !== undefined && (kind !== "faceset" || !["face", "bust", "full"].includes(String(args.portraitMode)))) {
      throw new ToolError("portraitMode는 kind:faceset에서 face/bust/full 중 하나여야 합니다.", { code: "invalid-args" });
    }
    const offset = args.offset === undefined ? 0 : args.offset;
    const rawLimit = args.limit === undefined ? 20 : args.limit;
    // The shared schema runner checks integer types, but not numeric bounds.
    if (typeof offset !== "number" || !Number.isSafeInteger(offset) || offset < 0) {
      throw new ToolError("offset은 0 이상의 정수여야 합니다.", { code: "invalid-args" });
    }
    if (typeof rawLimit !== "number" || !Number.isFinite(rawLimit) || rawLimit < 1) {
      throw new ToolError("limit은 1 이상의 정수여야 합니다.", { code: "invalid-args" });
    }
    const limit = Math.min(50, Math.max(1, Math.trunc(rawLimit)));
    const query = rawQuery;
    let all: Pick<ResourceSearchResult, "id" | "label" | "description">[];
    if (kind === "faceset") {
      all = searchFacesets(project, query);
      if (args.portraitMode !== undefined) {
        all = all.filter((face) => (appearancePresentationForResource(project, face.id) ?? facePresentationForResource(face.id)) === args.portraitMode);
        const qNorm = query.trim().toLowerCase();
        if (qNorm === "" || qNorm === "*" || qNorm === "all" || qNorm === "전체") {
          const uploadedFaces = all.filter((face) => Boolean(project.assets.uploaded?.[face.id]));
          const bundledFaces = all.filter((face) => !project.assets.uploaded?.[face.id]);
          all = [...uploadedFaces, ...interleaveByPack(bundledFaces)];
        }
      }
    } else if (kind === "battler") {
      all = searchPartyBattlers(project, query);
    } else if (kind === "windowskin") {
      all = searchWindowSkins(project, query);
    } else if (kind === "picture") {
      // 그림(picture)은 시맨틱 카탈로그가 아니라 DB 피커와 같은 단일 정본 목록에서
      // name/id 부분 일치로 찾는다. query='*' 는 전체 훑어보기 관례를 따른다.
      const needle = query.trim().toLocaleLowerCase();
      const browse = needle.length === 0 || needle === "*" || needle === "all" || needle === "전체";
      all = listDatabaseResourceOptions("picture", project)
        .filter(option => browse
          || option.name.toLocaleLowerCase().includes(needle)
          || option.id.toLocaleLowerCase().includes(needle)
          || (option.searchTerms ?? []).some(term => term.toLocaleLowerCase().includes(needle)))
        .map(option => ({ id: option.id, label: option.name }));
    } else {
      // 타일 검색은 프로젝트에 기록된 사용자 메타데이터(맵 인터뷰 결과)를 겹쳐 검색한다.
      // 빈 query 는 그림과 같이 전체 훑어보기다. 예전엔 0건을 돌려줘 모델이 「actor」「people」로 다시 검색했다
      // (2026-09-24 헤드리스 「등대지기의 겨울」: charset·monster 빈 검색 2회가 헛돌았다).
      // 타일은 지금 칠하는 맵의 타일셋에서 찾는다. 예전엔 항상 합본 마을에서 찾아 숲마을·실내·던전 맵에
      // 다른 시트의 칸 번호를 알려줬다(2026-09-27 전수 조사).
      const tilesetId = typeof args.tilesetId === "string" && project.tilesets[args.tilesetId]
        ? args.tilesetId
        : typeof args.mapId === "string" && project.maps[args.mapId]?.tilesetId && project.tilesets[project.maps[args.mapId]!.tilesetId!]
          ? project.maps[args.mapId]!.tilesetId!
          : defaultToolTilesetId(project);
      all = searchResources(kind, query.trim() || "*", {
        tileset: project.tilesets[tilesetId],
        charsetLabels: project.charsetLabels,
        audioProject: project,
        monsterProject: project,
      });
      if (kind === 'charset') {
        // Uploaded sheets have no authored semantic labels. Let the assistant
        // browse their real eight slots by file name/id and use nativeGraphic.
        // Slots described in charsetLabels (store pack characters) are already
        // searchable by appearance, so only their undescribed slots are listed here.
        const needle = query.trim().toLocaleLowerCase();
        const browse = ['', '*', 'all', '전체'].includes(needle);
        const knownSheets = new Set(searchResources('charset', '*').map(row => row.nativeGraphic?.sprite?.id));
        const describedSlots = new Set(searchResources('charset', '*', { charsetLabels: project.charsetLabels }).map(row => row.id));
        const uploaded = Object.values(project.assets.uploaded);
        const exactSheets = new Set(uploaded.filter(asset => asset.kind === 'charset' && !knownSheets.has(asset.id)
          && (asset.id.toLocaleLowerCase() === needle || asset.name.toLocaleLowerCase() === needle)).map(asset => asset.id));
        const raw = uploaded
          .filter(asset => asset.kind === 'charset' && !knownSheets.has(asset.id)
            && (browse || asset.name.toLocaleLowerCase().includes(needle) || asset.id.toLocaleLowerCase().includes(needle)))
          .flatMap(asset => Array.from({ length: 8 }, (_, characterIndex) => ({
            id: `charset:${asset.id}:${characterIndex}`, label: `${asset.name} / 칸 ${characterIndex}`,
            nativeGraphic: { sprite: { type: 'uploaded' as const, id: asset.id }, direction: 'down' as const,
              pattern: charsetFrameIndex({ characterIndex, direction: 'down', pattern: 1 }) },
          })))
          .filter(row => !describedSlots.has(row.id));
        // An exact uploaded sheet id is a resource lookup. Its words must not
        // also inject unrelated semantic candidates (e.g. custom_golem).
        if (exactSheets.size) all = raw.filter(row => exactSheets.has(row.nativeGraphic.sprite.id));
        else all.push(...raw);
      }
    }
    const matches = all.slice(offset, offset + limit).map(match =>
      match.description === undefined
        ? match
        : {
          ...match,
          description: match.description.slice(0, 240),
          descriptionTruncated: match.description.length > 240,
        },
    );
    const nextOffset = offset + matches.length < all.length ? offset + matches.length : null;
    const charsetHint = kind === "charset" ? jrpgHeroesCharsetHint(project.charsetLabels, query) : null;
    return {
      summary: `리소스 ${matches.length}개 검색됨("${query}", ${kind})`,
      data: { matches, total: all.length, nextOffset, ...(charsetHint ? { hint: charsetHint } : {}) },
    };
  },
};

const queryTiles: ToolDefinition = {
  name: "query_tiles",
  description: "타일셋의 타일 상세를 role/category/presetId로 조회한다. 쪽 넘김은 offset(응답 nextOffset), 칸 범위는 fromTile. 프리셋이 있으면 배치 전에 개별 tile id 대신 presetId+paletteRole 후보를 확인하라.",
  mode: "read",
  parameters: {
    type: "object",
    properties: {
      tilesetId: { type: "string", description: "생략 시 시작 맵의 타일셋(없으면 숲마을)" },
      role: { type: "string", description: "palette role 또는 tileMeta.role" },
      category: { type: "string", description: "tileMeta category/role 또는 tileGroup role" },
      presetId: { type: "string", description: "pp_ 프리셋 id(prefix 생략 가능)" },
      limit: { type: "integer", description: "반환 개수 제한(기본 50, 최대 200)" },
      offset: { type: "integer", minimum: 0, description: "조건에 맞는 칸 중 앞에서 건너뛸 개수. 다음 쪽은 응답의 nextOffset" },
      fromTile: { type: "integer", minimum: 0, description: "이 칸 번호부터 조회(예: 2550 — 숲마을 이식 칸, 2880 — 잎 없는 고목)" },
    },
  },
  run(project, args): ToolExecResult {
    const tilesetId = typeof args.tilesetId === "string" ? args.tilesetId : defaultToolTilesetId(project);
    const tileset = project.tilesets[tilesetId];
    if (!tileset) throw new ToolError(`타일셋을 찾을 수 없습니다: ${tilesetId}`, { code: "tileset-not-found" });
    const presetId = typeof args.presetId === "string" && args.presetId.trim().length > 0 ? normalizePalettePresetId(args.presetId) : undefined;
    const preset = presetId ? (tileset.palettePresets ?? []).find((entry) => entry.id === presetId) : undefined;
    if (presetId && !preset) throw new ToolError(`프리셋을 찾을 수 없습니다: ${presetId}`, { code: "palette-preset-not-found" });
    const role = typeof args.role === "string" && args.role.trim().length > 0 ? args.role.trim() : undefined;
    const category = typeof args.category === "string" && args.category.trim().length > 0 ? args.category.trim() : undefined;
    const limit = typeof args.limit === "number" ? Math.max(1, Math.min(200, Math.floor(args.limit))) : 50;
    const presetTileIds = preset ? new Set(preset.slots.flatMap((slot) => slot.tileIds)) : null;
    const offset = typeof args.offset === "number" ? Math.max(0, Math.floor(args.offset)) : 0;
    const fromTile = typeof args.fromTile === "number" ? Math.max(0, Math.floor(args.fromTile)) : 0;
    const tiles = [];
    let matched = 0;
    let more = false;
    for (let tile = fromTile; tile < tileset.count; tile += 1) {
      if (presetTileIds && !presetTileIds.has(tile)) continue;
      const meta = tileset.tileMeta?.[tile];
      const paletteRoles = paletteRolesForTile(tileset, tile, presetId);
      const categories = tileCategoriesForTile(tileset, tile);
      if (role && meta?.role !== role && !(paletteRoles as readonly string[]).includes(role)) continue;
      if (category && !categories.includes(category)) continue;
      if (!meta && paletteRoles.length === 0 && categories.length === 0 && !presetTileIds) continue;
      matched += 1;
      if (matched <= offset) continue;
      if (tiles.length >= limit) { more = true; break; }
      tiles.push({
        tile,
        label: meta?.label ?? "",
        description: meta?.description ?? "",
        role: meta?.role,
        paletteRoles,
        categories,
        passage: tile >= 0 && tile < tileset.count ? passageMarkForTile(tileset, tile) : "x",
        passable: tile >= 0 && tile < tileset.count ? passageMarkForTile(tileset, tile) !== "x" : false,
        confidence: meta?.confidence,
        confidenceScore: confidenceScore(meta?.confidence),
        origin: tileMetaOrigin(meta),
        locked: tileMetaLocked(meta),
      });
    }
    const nextOffset = more ? offset + tiles.length : null;
    return {
      summary: `타일 ${tiles.length}개 조회(${tilesetId}${presetId ? `, ${presetId}` : ""})${nextOffset !== null ? ` — 더 있음: offset:${nextOffset}` : ""}`,
      data: { tilesetId, presetId, tiles, total: tileset.count, offset, fromTile, nextOffset },
    };
  },
};

function toReachSpecs(value: unknown): Array<{ mapId: string; from: ReachPoint; targets: ReachPoint[] }> {
  if (!Array.isArray(value)) return [];
  return value as Array<{ mapId: string; from: ReachPoint; targets: ReachPoint[] }>;
}

/** Shared read-only producer for the registered check and host pre-write provenance. */
export function runProjectLint(project: Project, args: Record<string, unknown>): ToolExecResult {
  const issues: LintIssue[] = [
    ...projectLint(project, { reachability: toReachSpecs(args.reachability) }),
    ...lintTilesetPalettes(project),
    ...verifyPlacedTiles(project),
    ...flatGroundIssues(project),
    ...areaUseIssues(project),
    ...deadEndExitIssues(project),
    ...lintScenePolish(project),
    ...lintExamineEvents(project),
    ...lintAudioVariety(project),
    ...lintBattleSeSlots(project),
    ...lintOriginalIpNames(project),
  ];
  const errors = issues.filter((issue) => issue.severity === "error").length;
  const warnings = issues.filter((issue) => issue.severity === "warning").length;
  const infos = issues.filter((issue) => issue.severity === "info").length;
  // `error 0건` 을 「결함 없이 통과」로 옮겨 적는 일이 실제로 있었다(2026-09-17 실측): 겹친 상자
  // 이벤트가 duplicate-event warning 으로 이미 나와 있었는데도 클린으로 보고됐다. 설명문은
  // 요약만 읽는 모델에 닿지 않으므로 검사 범위를 결과 줄에 같이 실어 보낸다.
  const scope = errors === 0
    ? " — 구조 무결성만 검사한다. 보상 중복·경제 균형·진행 순서는 범위 밖이고, warning 도 결함이다."
      + " 이 결과를 '결함 없이 통과'로 옮겨 적지 말 것."
    : "";
  // 마지막 로드가 조용히 고친 것도 같은 결과에 싣는다 — 조수가 만든 참조가 불러오면서 사라졌는지 여기서 안다.
  const loadRepair = openedLoadRepairReport();
  const repaired = loadRepair && loadRepair.total > 0 ? ` / 로드 복구 ${loadRepair.total}건(data.loadRepair)` : "";
  return { summary: `lint: error ${errors}건 / warning ${warnings}건 / info ${infos}건${repaired}${scope}`,
    issues: issues.filter(issue => issue.relocation !== undefined),
    data: { counts: { errors, infos, warnings }, issues, ...(loadRepair ? { loadRepair } : {}) } };
}

const runLint: ToolDefinition = {
  name: "run_lint",
  description:
    "projectLint, 타일셋 팔레트 lint, 타일 후검증을 실행해 무결성 issue 목록(error/warning/info)을 반환한다. "
    + "검사 범위는 구조 무결성(참조·도달성·전이·이벤트 겹침·맵 크기·플래그 사용)과 장면 다듬기 경고 scene-*(문 아닌 칸의 이동·짝 안 맞는 착지·제자리 사라짐·대화창 위치 섞임·BGM 없는 맵·움직이는 교통·겹쳐 선 인물 — read_assistant_skill game-scene-polish)다. "
    + "warning map-area-unused flags maps where much of the area is blank void or lies far from every event — shrink with shift_map + resize_map or give the band a purpose. "
    + "warning map-exit-leads-nowhere flags a south exit gap with no transfer on it — connect it with create_transfer_pair or close it. "
    + "원작 IP 고유명(해리포터풍 학교·기숙사 이름 등)이 플레이어에게 보이는 글에 있으면 warning original-ip-name 으로 알린다 — 공개·판매용이면 일반 낱말로 바꾼다. "
    + "보상 중복, 경제 균형, 퀘스트 진행 순서 같은 게임플레이 설계 결함은 검사하지 않는다 — error 0 은 '설계가 옳다'는 뜻이 아니다.",
  mode: "read",
  parameters: {
    type: "object",
    properties: {
      reachability: {
        type: "array",
        description: "[{mapId,from,targets}]",
        items: {
          type: "object",
          properties: {
            mapId: { type: "string" },
            from: COORD_SCHEMA,
            targets: { type: "array", items: COORD_SCHEMA },
          },
          required: ["mapId", "from", "targets"],
        },
      },
    },
  },
  run: runProjectLint,
};

const checkReachabilityTool: ToolDefinition = {
  name: "check_reachability",
  description: "지정 맵에서 from 지점으로부터 targets 각각에 인접 도달 가능한지 검사한다.",
  mode: "read",
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string" },
      from: COORD_SCHEMA,
      targets: { type: "array", description: "[{x,y}...]", items: COORD_SCHEMA },
      // 모델이 길찾기처럼 from/to 로 부르는 일이 잦다(2026-10-06 실편집기 두 판 모두 to 로 불러 인자 실패) — 한 점이면 to 도 받는다.
      to: { ...COORD_SCHEMA, description: "목표가 한 점이면 targets 대신 써도 된다." },
    },
    required: ["mapId", "from"],
  },
  run(project, args): ToolExecResult {
    const mapId = args.mapId as string;
    if (!project.maps[mapId]) throw new ToolError(`맵을 찾을 수 없습니다: ${mapId}`, { code: "map-not-found", mapId });
    // The runner checks only the outer shape; malformed points are argument
    // failures, never negative artifact evidence from the reachability BFS.
    const targets = (Array.isArray(args.targets) ? args.targets : args.to !== undefined ? [args.to] : null) as ReachPoint[] | null;
    if (!targets || targets.length === 0) throw new ToolError("targets([{x,y}...]) 또는 to({x,y})가 필요합니다.", { code: "invalid-args", mapId });
    const points = [["from", args.from], ...targets.map((point, index) => [`targets[${index}]`, point])] as const;
    for (const [path, point] of points) {
      const errors = validateArgs(COORD_SCHEMA, point);
      if (errors.length > 0) throw new ToolError(`${path}: ${errors.join("; ")}`, { code: "invalid-args", mapId });
    }
    const result = checkReachability(project, mapId, args.from as ReachPoint, targets);
    return {
      summary: `도달성: ${result.reachable ? "전부 도달 가능" : `${result.unreachable.length}개 도달 불가`}`,
      data: { reachable: result.reachable, unreachable: result.unreachable },
    };
  },
};

const checkCityFormTool: ToolDefinition = {
  name: "check_city_form",
  description:
    "도시 맵 마감 전 자기 점검. 막다른 길(좌표), 45칸 넘는 곧은 길, 곧은 운하, 같은 블록 이웃·3회 이상 반복(좌표), 길망에서 떨어진 길, 광장(결절점)·랜드마크 수를 한 번에 돌려준다. " +
    "advice 의 좌표를 고친 뒤 다시 부르고, 비면 끝낸다. 마을·도시 맵에서 완료를 말하기 전에 반드시 한 번 부른다.",
  mode: "read",
  parameters: { type: "object", properties: { mapId: { type: "string" } }, required: ["mapId"] },
  run(project, args): ToolExecResult {
    const map = requireMap(project, args.mapId as string);
    const r = analyzeCityForm(project, map);
    const advice = cityFormAdvice(r);
    const short = {
      deadEnds: r.deadEnds.length, longStraight: r.lines.longStraight.length, canalStraight: r.canal.orient ? r.canal.straight : null,
      neighbourRepeats: r.blocks.neighbourRepeats.length, overused: r.blocks.overused.length, isolatedLines: r.graph.isolated.length,
      nodes: r.nodes.length, landmarks: r.landmarks.length, meanDepth: r.graph.meanDepth, bentStreetCells: r.bentStreetCells, spacingCv: r.spacing.cv,
    };
    return { summary: advice.length ? `도시 형태 고칠 곳 ${advice.length}건` : "도시 형태 이상 없음", data: { ok: advice.length === 0, counts: short, advice } };
  },
};

const findLayoutRegionsTool: ToolDefinition = {
  name: "find_layout_regions",
  description:
    "맵의 설계 bbox 영역(layoutPlan.regions)을 질의로 검색한다. 한국어/영문 부분일치(상점·시장·장터→market, 집→house, 파란→blue, 가운데/중앙→중심 영역).  상점/가게/집 철거·수정 전에 이 툴로 영역 rect 를 얻는다 — 비전으로 좌표를 추측하지 말 것." +
    "query에 '가운데'/'중앙'이 있으면 맵 중앙에 가까운 순으로 정렬한다. 영역 bbox를 특정하거나 시공 좌표를 추론할 때 쓴다. " +
    "주의: 이 도구는 마을 빌더의 설계 기록(layoutPlan.regions)만 본다 — 팔레트로 찍은 구조물 배치(map.structurePlacements)는 보이지 않는다.",
  mode: "read",
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string" },
      query: { type: "string", description: "검색어 (예: 가운데 상점, 파란 집)" },
    },
    required: ["mapId", "query"],
  },
  run(project, args): ToolExecResult {
    const map = requireMap(project, args.mapId as string);
    const query = typeof args.query === "string" ? args.query : "";
    if (!map.layoutPlan) {
      return { summary: `${map.name} 맵에 layoutPlan이 없어 검색 영역이 없습니다.`, data: { regions: [] } };
    }
    let regions = findLayoutRegions(map, query);
    // 중앙 쿼리(가운데/중앙)는 맵 중앙에 가까운 영역부터 정렬해 bbox 특정을 돕는다.
    if (query.includes("가운데") || query.includes("중앙")) {
      regions = rankRegionsByCenter(map, regions);
    }
    const regionData = regions.map((r) => ({
      id: r.id,
      role: r.role,
      label: r.label,
      x: r.x,
      y: r.y,
      w: r.w,
      h: r.h,
      kitId: r.kitId,
      tags: r.tags,
    }));
    const first = regions[0];
    const firstDesc = first
      ? `${first.role} '${first.label}' @(${first.x},${first.y}) ${first.w}×${first.h}`
      : "일치 없음";
    return {
      summary: `영역 ${regions.length}개 검색됨(${map.name}) — ${firstDesc}`,
      data: { regions: regionData },
    };
  },
};

const listProjectCommits: ToolDefinition = {
  name: "list_project_commits",
  description: "현재 저장소의 최근 변경 이력을 반환한다. 동기 조회를 제공하는 저장소(데스크톱 폴더·메모리)에서만 지원된다.",
  mode: "read",
  parameters: {
    type: "object",
    properties: {
      limit: { type: "integer", description: "가져올 최근 커밋 수(기본 20, 최대 100)" },
    },
  },
  run(_project, args): ToolExecResult {
    const repository = projectRepository();
    if (!repository.commits.listSync) {
      throw new ToolError("list_project_commits는 이 저장소에서 지원되지 않습니다.", { code: "storage-unsupported" });
    }
    const requestedLimit = typeof args.limit === "number" ? args.limit : 20;
    const limit = Math.max(1, Math.min(100, Math.floor(requestedLimit)));
    const commits = repository.commits.listSync(limit);
    return { summary: `최근 커밋 ${commits.length}건`, data: { commits } };
  },
};

// DB/프로젝트 컬렉션별 {id, name} 목록. LLM이 기존 id를 확인하지 않고 추측해
// 참조 오류를 내는 문제(evals 실패 패턴)를 막는 조회 툴이다.
// 2026-08-23 실측: `elements`/`monsterSpecies` 가 목록에 없어서 모델이 `speciesId:"element_fire"`,
// `elementRates:{element_fire:...}` 처럼 id 를 발명했고 무결성 검증에서 거부된 뒤
// "속성 id 를 조회할 기능이 없다"며 작업 3건을 건너뛰었다. 참조 대상은 반드시 조회 가능해야 한다.
export const DB_COLLECTIONS = [
  "actors", "classes", "skills", "items", "equipment", "enemies", "troops", "states",
  "battleAnimations", "skillChoreographies", "switches", "variables", "commonEvents", "quests", "maps",
  "elements", "monsterSpecies", "lifeSkills", "farmAnimalSpecies", "crops",
  "characterAppearances", "terrains", "battleCommands", "equipmentSlots", "fishSpecies", "schedules",
  "farmBuildingTypes", "homeDecorationTypes",
] as const;
export type DbCollection = (typeof DB_COLLECTIONS)[number];

export function collectionRecords(project: Project, collection: DbCollection): readonly Record<string, unknown>[] {
  const named = (list: readonly Record<string, unknown>[]): readonly Record<string, unknown>[] => list;
  switch (collection) {
    case "switches": return named(project.switches as unknown as Record<string, unknown>[]);
    case "variables": return named(project.variables as unknown as Record<string, unknown>[]);
    case "commonEvents": return named(project.commonEvents as unknown as Record<string, unknown>[]);
    case "quests": return (project.quests ?? []).map((quest) => ({ id: questDefId(quest), name: quest.title }));
    case "maps": return Object.values(project.maps).map((map) => ({ id: map.id, name: map.name }));
    default: return named((project.database[collection] ?? []) as unknown as Record<string, unknown>[]);
  }
}

function collectionEntries(project: Project, collection: DbCollection): { id: string; name: string }[] {
  return collectionRecords(project, collection).map((entry) => ({
    id: String(entry.id ?? ""),
    name: String(entry.name ?? ""),
  }));
}

/** 한 쪽의 글자 예산 — 조수 결과 상한(toolAdapter DEFAULT_MAX_DATA_CHARS 12,000)에서 감싸개·요약 몫을 뺐다. limit 을 안 주면 이 안에 드는 만큼만 싣는다. */
const RECORD_PAGE_CHARS = 10_500;
/** 자료집 묶음이 아닌 «읽을 수 있는 칸» — 프로젝트 설정·용어(2026-11-16 db-review A F6: 바꾸기 전에 지금 값을 볼 수 없었다). */
const SETTING_COLLECTIONS = ["system", "terms"] as const;

const getDatabaseRecords: ToolDefinition = {
  name: "get_database_records",
  description: "컬렉션 레코드를 반환한다. 기본은 {position, id, name}. include=full 이면 전체 필드(적 stats 등). ids로 특정 레코드만, query 로 이름·id 조각을(«#3» = 목록 3번 — 편집기의 0003) 고른다. limit 을 안 주면 결과 한도에 드는 만큼 한 쪽을 주고 nextOffset 으로 다음 쪽을 읽는다. 수정 전에는 ids:[실제 id],include:full로 원본을 확인한다. collection: actors/classes/skills/items/equipment/enemies/troops/states/battleAnimations/skillChoreographies/switches/variables/commonEvents/quests/maps/elements/terrains/battleCommands/equipmentSlots/monsterSpecies/lifeSkills/farmAnimalSpecies/crops/fishSpecies/schedules/characterAppearances, system(게임 설정), terms(용어).",
  mode: "read",
  parameters: {
    type: "object",
    properties: {
      // 열거를 싣지 않는다 — 스물아홉 이름이 작은 일의 처음 싣는 도구 글자를 먹었다. 모르는 이름은 실행이 전체 목록과 함께 거절한다.
      collection: { type: "string", description: "actors|classes|skills|items|equipment|enemies|troops|states|commonEvents|elements|… · system · terms" },
      include: { type: "string", enum: ["ids", "full"] },
      ids: { type: "array", items: { type: "string" }, description: "조회할 실제 ID 목록. 생략 또는 빈 배열이면 모든 레코드." },
      query: { type: "string", description: "이름·id 조각, 또는 «#3» = 목록 3번" },
      limit: { type: "integer", minimum: 1, maximum: 500 },
      offset: { type: "integer", minimum: 0 },
    },
    required: ["collection"],
    additionalProperties: false,
  },
  run(project, args): ToolExecResult {
    const collection = args.collection as DbCollection | (typeof SETTING_COLLECTIONS)[number];
    if (collection === "system") return { summary: "system settings (project.system)", data: { collection, settings: project.system } };
    if (collection === "terms") return { summary: "terms (project.meta.terms) — change them with set_project_settings{terms:{…}}", data: { collection, terms: project.meta.terms, title: project.meta.title } };
    if (!DB_COLLECTIONS.includes(collection)) {
      throw new ToolError(`Unknown collection: ${String(args.collection)}. Use one of: ${[...DB_COLLECTIONS, ...SETTING_COLLECTIONS].join(", ")}.`, { code: "invalid-collection" });
    }
    const full = collectionRecords(project, collection);
    const entries = collectionEntries(project, collection);
    // 목록 번호는 거르기 전 자리다(편집기와 같다).
    const numbered = (args.include === "full" ? full : entries).map((record, index) => ({ record, position: index + 1 }));
    const ids = Array.isArray(args.ids) && args.ids.length > 0 ? new Set(args.ids) : null;
    // «#3»·«#0003» = 목록 3번(편집기가 보이는 번호). 여럿은 «#3,#7».
    const rawQuery = typeof args.query === "string" ? args.query.trim() : "";
    const positionList = /^#\d+(\s*,\s*#\d+)*$/u.test(rawQuery) ? rawQuery.split(",").map((part) => Number(part.trim().slice(1))) : [];
    const positions = positionList.length ? new Set(positionList) : Array.isArray(args.positions) && args.positions.length > 0 ? new Set(args.positions as number[]) : null;
    const query = rawQuery && !positionList.length ? rawQuery.toLowerCase() : null;
    const matching = numbered.filter(({ record, position }) => (!ids || ids.has(record.id))
      && (!positions || positions.has(position))
      && (!query || String(record.id).toLowerCase().includes(query) || String(record.name ?? "").toLowerCase().includes(query)));
    const offset = typeof args.offset === "number" ? args.offset : 0;
    const readRecord = ({ record, position }: (typeof matching)[number]) => {
      if (collection !== "commonEvents" || args.include !== "full" || !("commands" in record) || !Array.isArray(record.commands)) {
        return { position, ...record };
      }
      const { commands, ...fields } = record;
      return { position, ...fields, commandListHash: eventCommandListHash(commands), commands };
    };
    let records: Record<string, unknown>[];
    if (typeof args.limit === "number") records = matching.slice(offset, offset + args.limit).map(readRecord);
    else {
      // 한도에 드는 만큼만 — 잘린 결과는 커서(nextOffset)를 잃는다(2026-11-16 db-review A F7 · B #4: 기본 프로젝트 스킬 id 목록만 59k 자).
      records = [];
      let used = 0;
      for (const match of matching.slice(offset)) {
        const row = readRecord(match);
        const size = JSON.stringify(row).length + 1;
        if (records.length > 0 && used + size > RECORD_PAGE_CHARS) break;
        records.push(row); used += size;
      }
    }
    const nextOffset = offset + records.length < matching.length ? offset + records.length : null;
    const empty = matching.length === 0 && entries.length > 0;
    // 커서(total·nextOffset)를 records 앞에 둔다 — 결과가 잘려도 다음 쪽을 읽을 수 있게.
    return {
      summary: `${collection} ${records.length} of ${matching.length}${nextOffset !== null ? ` — more: call again with offset:${nextOffset}` : ""}`,
      data: {
        collection, total: matching.length, offset, nextOffset,
        ...(empty ? { availableIds: entries.slice(0, 12).map((record) => ({ id: record.id, name: record.name })), totalAvailable: entries.length, hint: `No record matched. Use an id above, query:"<part of a name>", or omit ids to list. Do not guess ids.${nearestHint(entries, [...(ids ?? []), ...(query ? [query] : [])])}` } : {}),
        records,
      },
    };
  },
};

/** 못 찾은 id·글에 가까운 레코드(낱말 조각) — 오타 알림. */
function nearestHint(entries: readonly { id: string; name: string }[], wanted: readonly string[]): string {
  const hits = new Map<string, string>();
  for (const w of wanted) for (const part of String(w).toLowerCase().split(/[_\s-]+/u).filter((p) => p.length >= 3)) {
    for (const e of entries) if (e.id.toLowerCase().includes(part) || e.name.toLowerCase().includes(part)) hits.set(e.id, e.name);
    if (hits.size >= 6) break;
  }
  return hits.size ? ` Near: ${[...hits].slice(0, 6).map(([id, name]) => `${id} «${name}»`).join(", ")}.` : "";
}

export const QUERY_TOOLS: readonly ToolDefinition[] = [
  getProjectSummary,
  getMapRegion,
  findEvents,
  getEvent,
  findSwitchUsage,
  listNpcGraphics,
  listResources,
  queryTiles,
  getDatabaseRecords,
  runLint,
  checkReachabilityTool,
  checkCityFormTool,
  listProjectCommits,
  findLayoutRegionsTool,
];
