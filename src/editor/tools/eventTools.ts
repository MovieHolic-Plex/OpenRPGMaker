import { buildingEntrances, isEntranceArt } from "@/ai/v2/place/entrances";
import { handInteriorMapExits } from "@/editor/handInterior/exits";
import { isDoorArtCell } from "@/project/staging/doorCells";
import { isRoadCell } from "@/ai/v2/place/surface";
import { jsonEqual } from "@/util/structuralJson";
import { readMap, readTileset } from "@/project/lazyTilesetRead";
import { readMapsValues, readOnlyProjectView, readOnlyTilesetsView } from "./changeset";
import { fixActorPartyConditions } from "@/project/eventCommands/commandFieldAliases";
import { fitStairTransfers, stairPairMismatch } from "@/project/stairs/fit";
import { findPlacedStairs } from "@/project/stairs/detect";
import { npcMoveIntervalMs, PLAYER_WALK_STEP_MS } from "@/project/characterMotion";
import { chaseCellMs } from "@/project/chaseTempo";
import { passageBlockWarning } from "../../project/eventPassageBlock";
import { CONFIGURE_OBJECT_BEHAVIOR, PURSUIT_SCHEMA, parsePursuit } from "./horrorBehaviorTools";
// editor/tools/eventTools.ts
// 이벤트 쓰기 툴: upsert_event / place_npc / create_transfer_pair / place_battle_blocker
//              / duplicate_event / remove_event / move_event.

import { findShadowedPages, shadowedPageWarnings } from "@/project/eventPageShadow";
import { EVENT_ANIMATION_TYPES } from "@/project/types";
import { projectSetterShadowedPages } from "@/project/eventPageSetterShadow";
import { nestedCommandLists } from "@/project/authoredCommandIndex";
import { resolveEventAppearanceGraphic } from "@/project/characterAppearances";
import { characterRoleText, charsetEntryOf, chipFitsRole, eventRoleText, setCharacterRole } from "@/ai/characterFit";
import { buildStoryFlagUsageIndex, usageBucketFor } from "@/project/storyFlagUsage";
import { ACTION_CONTROLS_GUIDE } from "@/player/keyBindings";
import { EventPlacementAnalysis, eventRequiresPassableTile } from "@/project/eventPlacementRecovery";
import { canMove, isPassable, tileAt } from "@/project/collision";
import { unsafeSpawnLines } from "@/project/chaserSpawnSafety";
import { ensureChaserHidingSpots, HIDING_SPARKLE } from "@/project/chaserHiding";
import { findKitDoor, kitDoorOpenCommands } from "@/project/kitDoors";
import { DOOR_OPEN_FX_ID } from "@/project/containerFx";
import { detectContiguousOpeningSpan, doorLine, recordDoorForGate } from "./mapDoorTools";
import { describeEraDriftWarning } from "@/project/mapSettingIntent";
import { strandedByRemoval, strandedRefusal } from "./strandedSwitches";
import { droppedNeededWrites, droppedWritesNote, keptWritesNote, restoreKeptWrites } from "./keptWrites";
import { normalizeLightingState } from "@/project/lightingRules";
import { isWaterChipsetTile } from "@/project/defaults/chipsetMapping";
import { COMBINED_TOWN_TILESET_ID } from "@/project/defaults/constants";
import { passageMarkForTile } from "@/project/tilesetPassage";
import { roleCapabilities } from "@/project/tileRoles";
import { isSeason, isTimePhase, resolveTimeSystem, type Season } from "@/project/gameTime";
import { isWeatherKind } from "@/project/p1FoundationRecords";
import { validateConditionShape, validateShopStock } from "@/project/io/shapeCommandFields";
import { collectResourceIds } from "@/project/io/resourceReferenceValidation";
import { countLimitedRuntimeSupportCommandsForEvent } from "@/project/lint/projectLint";
import { genId } from "@/util/id";
import { resolveCc0IconAssetUrl } from "@/assets/cc0IconAssets";
import { chestOpenCommands, chestOpenedGraphic, lootGrantCommands, parseLootOutcomes } from "@/editor/lootFeedback";
import { formatChanceSummary } from "@/project/eventCommands/chanceCommand";
import { buildMapPlacementContext } from "@/ai/mapPlacementContext";
import { laneCells } from "@/ai/v2/place/placementRules";
import { resolveWhere } from "@/ai/v2/place/where";
import { noteToolChosenGraphic } from "./toolChosenGraphics";
import { ensureHorrorSound, readFootstepsArg, resolveFootstepsSe } from "./horrorSoundAssets";
import type { Command, Condition, Dir, EventPage, EventPageCondition, EventPageGraphic, FaceGraphic, GameEvent, GameMap, GiftPrefs, GiftResponses, MapNamedLocation, MoveCommand, MoveRoute, NpcScheduleEntry, NpcScheduleWhen, Project, SelfSwitchKey, ShopStockEntry, TransferFade, Trigger } from "@/project/types";
import { addMapLocation, findLocationById, mapLocations, pointInLocation, renameMapLocation, resizeMapLocation, resolveLocation } from "@/project/mapNamedLocations";
import { collectMapLocationReferences } from "@/project/mapLocationReferences";
import {
  canonicalizeSayBeatAliases,
  BEAT_KIND_INFERRED_WARNING,
  compileCutscene,
  CutsceneValidationError,
  SAY_BEAT_ALIAS_WARNING,
  type CutsceneBeat,
} from "@/editor/cutscene";
import { sharedFaceForCharset, sharedFaceFromEventGraphic } from "@/project/sharedCharacterFaceResolver";
import { findGiantBossCharsetAsset } from "@/assets/giantBossCharsets";
import { fitGiantBossPlacement } from "@/project/giantBossPlacement";
import { appearancePrimaryPortrait, findAppearanceForCharset } from "@/project/characterAppearances";
import { reconcileSharedFaceWithCharset as reconcileFaceWithCharset } from "@/project/sharedCharacterFaceResolver";
import { defaultActorFaceResourceId } from "@/project/actorFaceDefaults";
import { reviewedFaceIdForCharset } from "@/assets/reviewedCharsetFaces";
import { decodeCharsetFrameIndex } from "@/assets/easyrpgRtp";
import { searchResources } from "@/assets/resourceSearch";
import { pickNpcGraphic } from "@/assets/charsetQuery";
import {
  charsetGraphic,
  compileSimplePages,
  crystalGraphic,
  graphicSpecArg,
  placeSpeakerFace,
  resolveGraphic,
  resolveGraphicQuery,
  usedCharsetGraphicKeysOnMap,
  usedCharsetGraphicKeysOnMapCount,
  type GraphicSpec,
} from "./eventCompile";
import { normalizeLowLevelCommandArray, validateLowLevelCommandArray } from "./commandArgs";
import {
  compileScript,
  formatScriptDiagnostics,
  prepareScriptCompiler,
  scriptCommandFields,
  scriptCompilerReady,
} from "@/editor/script/compile";
import { assertEventPartyActorReferences } from "./partyActorReferences";
import { declareReferencedFlags, declaredFlagsWarning, ensureNamedSwitch, ensureNamedVariable } from "./flagHelpers";
import { buildFieldMonsterEvent } from "@/project/fieldMonsterTemplate";
import { inMapBounds, requireMap, type Point } from "./mapHelpers";
import { SHARED_OBJECT_TOOLS, prepareSharedObject } from "./sharedObjectTools";
import { activeToolLockRegion, isToolAdvisoryEnabled, ToolError, type SimplePage, type ToolDefinition, type ToolExecResult } from "./types";
import { isFlushPassable, snapFlushToWall } from "./wallFlush";
import { movementKeyProblems, movementKeyRejectMessage, pageKeyFindings, pageKeyRejectMessage, pageKeyWarning } from "./eventPageKeys";
import { CHANGE_TILE_USAGE, changeTileProblems, collectChangeTileCommands } from "@/project/changeTileValidation";
import { josa } from "@/util/josa";
import { npcStandReach } from "./npcStandReach";
import { assertDoorExitWidths, largestWalkGroup, playerAnchors, reachableGateCandidates, touchBlockedCells, transferGatesStayApproachable, transferTileSeversWalk, walkableFromAnchors } from "./transferReachability";
import {
  COMMAND_SCHEMA_COMPACT,
  COORD_SCHEMA,
  CUTSCENE_BEAT_SCHEMA,
  FACE_SCHEMA,
  GRAPHIC_SPEC_SCHEMA,
  ITEM_AMOUNT_SCHEMA,
  NATIVE_EVENT_PAGE_SCHEMA,
  RECT_SCHEMA,
  SIMPLE_PAGE_SCHEMA,
} from "./schemaShapes";

const PASSIVE: EventPage["movement"] = { type: "fixed", speed: 3, frequency: 3 };
const WANDER: EventPage["movement"] = { type: "random", speed: 2, frequency: 3 };
const STALK: EventPage["movement"] = { type: "approach", speed: 3, frequency: 3 };

/** NPC 이름 기반 이동 아키타입. 명시 movement가 없을 때만 추론한다(명시 우선). */
type NpcMovementArchetype = "anchored" | "roaming" | "stalking" | "default";

/**
 * 이름에서 이동 아키타입을 고른다. **정지는 기본값이 아니다.**
 *
 * 2026-10-05 사용자 실측: AI 조수가 흔한 이름("농부"·"촌장 보좌"·"나그네")으로 NPC 를 깔면
 * 경고도 없이 전부 제자리에 얼어붙었다(place_npc 9개 중 7개 fixed). 원인은 이 함수가 매치
 * 실패를 "ambiguous" 로 보고 `resolveNpcMovement` 가 그것을 fixed 로 되돌린 것이다.
 * 확실히 고정인 역할(상점·문지기·간판·동상·접수)만 anchored 로 남기고, 표지가 없는 이름은
 * 배회로 둔다 — 제자리에 세우려면 호출자가 movement:"fixed" 를 명시해야 한다.
 */
function inferNpcMovementArchetype(name: string): NpcMovementArchetype {
  const spaced = name.trim().toLowerCase();
  const needle = spaced.replace(/\s+/g, "");
  if (!needle) return "default";
  // 스토커가 최우선: "경비 추격자"는 다가와야지 문지기가 아니다.
  if (/추격|습격|매복|스토커|stalker|ambush|chaser/u.test(needle)) return "stalking";
  if (isShopRoleNpcName(name)
    || /문지기|경비|간판|안내판|안내인|접수|점주|주인|여관|주막|동상|석상|표지판|기념비|현수막|gatekeeper|guard|signboard|signpost|statue|receptionist|innkeeper|shopkeeper/u.test(needle)) return "anchored";
  // 한 글자 토큰(개·새)은 독립 단어일 때만 친다 — "소개"가 배회하는 오탐 방지.
  if (spaced.split(/\s+/).includes("개") || spaced.split(/\s+/).includes("새")) return "roaming";
  if (/아이|꼬마|어린이|행상|떠돌이|배회|유랑|방랑|동물|강아지|고양이|닭|돼지|kid|child|peddler|wanderer|stray|dog|cat|chicken/u.test(needle)) return "roaming";
  return "default";
}

/**
 * 생략된 movement를 아키타입으로 추론한다. 명시값은 그대로 쓰고, 추론 결과는
 * warnings에 남겨 모델이 다음 호출에서 명시하도록 유도한다.
 */
function resolveNpcMovement(
  name: string,
  explicit: unknown,
  warnings: string[],
): EventPage["movement"] {
  if (typeof explicit === "string" && explicit.trim()) {
    const trimmed = explicit.trim();
    if (trimmed === "random") return WANDER;
    if (trimmed === "approach") return STALK;
    return PASSIVE;
  }
  switch (inferNpcMovementArchetype(name)) {
    case "roaming":
      warnings.push(`이동 추론 → random(배회): '${name}' 아키타입. 고정하려면 movement:"fixed" 명시.`);
      return WANDER;
    case "stalking":
      warnings.push(`이동 추론 → approach(접근): '${name}' 아키타입. 고정하려면 movement:"fixed" 명시.`);
      return STALK;
    case "anchored":
      warnings.push(`이동 추론 → fixed(제자리): '${name}' 대화 거점 아키타입. 배회시키려면 movement:"random" 명시.`);
      return PASSIVE;
    case "default":
      warnings.push(`이동 추론 → random(배회): '${name}' 에 고정·추격 표지가 없어 기본 배회로 두었습니다. 제자리면 movement:"fixed", 추격이면 movement:"approach" 명시.`);
      return WANDER;
  }
}
/**
 * 말 걸어 호감을 쌓는 인물(talkFriendship)은 기본이 제자리다 — 이름 추론이 배회(random)로 두면 시간표 자리에 서 있어야 할 사람이
 * 칸을 벗어나 돌아다니고(연애 시험 2026-10-16: 한 칸 폭 길의 인물이 걸어 나가 만나러 가는 길이 막혔다), 좁은 길에서는 길도 막는다.
 * 배회시키려면 movement:"random" 을 명시한다. 시간표가 위치를 정하는 사회 루프 인물이 기본 대상이다.
 */
function resolveSocialNpcMovement(name: string, args: Record<string, unknown>, warnings: string[]): EventPage["movement"] {
  if (args.talkFriendship === true && !(typeof args.movement === "string" && args.movement.trim())) {
    warnings.push(`이동 추론 → fixed(제자리): '${name}' 은(는) 호감 대화 인물(talkFriendship)이라 시간표 자리에 서 있게 했습니다. 배회시키려면 movement:"random" 명시.`);
    return PASSIVE;
  }
  return resolveNpcMovement(name, args.movement, warnings);
}
const DIALOGUE_COMMAND_KINDS: ReadonlySet<string> = new Set(["text", "choices"]);

/** place_npc/make_villager face 인자 → FaceGraphic. 실제 배치된 charset 기준으로 맞춘다. */
function resolvePlaceNpcFaceArg(
  faceArg: unknown,
): FaceGraphic | null | undefined {
  if (faceArg && typeof faceArg === "object" && !Array.isArray(faceArg)) {
    const rec = faceArg as Record<string, unknown>;
    if (typeof rec.resourceId === "string" && rec.resourceId.trim()) {
      return {
        resourceId: rec.resourceId.trim(),
        position: rec.position === "right" ? "right" : "left",
        flipHorizontally: rec.flipHorizontally === true,
      };
    }
    if (typeof rec.textureKey === "string") {
      return sharedFaceForCharset(
        rec.textureKey,
        typeof rec.characterIndex === "number" ? rec.characterIndex : 0,
      );
    }
  }
  // Let the compiler resolve each page’s actual graphic against the shared catalog.
  return undefined;
}
const LOW_LEVEL_TOOL_DESCRIPTION_PREFIX = "먼저 위 고수준 툴이 목적에 맞는지 확인하라(트랩=place_trap, 퍼즐=compile_puzzle, 컷신=script_cutscene 등). 이 툴은 커스텀 로직 전용.";

function collectPageFollowingSpeakers(
  commands: readonly Command[],
  startIndex: number,
  out: { speakers: Set<string>; hasUnnamed: boolean; crossedBranch: boolean },
): void {
  for (let i = startIndex; i < commands.length; i += 1) {
    const command = commands[i]!;
    if (command.kind === "changeFace") return;
    if (command.kind === "text") {
      const speaker = command.speaker?.trim();
      if (speaker) out.speakers.add(speaker);
      else out.hasUnnamed = true;
      return;
    }
    const branches = nestedCommandLists(command);
    if (branches.length > 0) {
      out.crossedBranch = true;
      for (const branch of branches) collectPageFollowingSpeakers(branch, 0, out);
      return;
    }
  }
}

function pagePortraitBelongsToOwner(commands: readonly Command[], index: number, owner: string): boolean {
  const seen = { speakers: new Set<string>(), hasUnnamed: false, crossedBranch: false };
  collectPageFollowingSpeakers(commands, index + 1, seen);
  for (const speaker of seen.speakers) {
    if (speaker !== owner) return false;
  }
  if (seen.speakers.has(owner)) return true;
  if (seen.crossedBranch) return false;
  return true;
}

function commandsHaveKind(commands: readonly Command[], kind: Command["kind"]): boolean {
  return commands.some((command) => command.kind === kind || nestedCommandLists(command).some((branch) => commandsHaveKind(branch, kind)));
}

function commandsHaveSpeakerText(commands: readonly Command[], speaker: string): boolean {
  return commands.some((command) => (command.kind === "text" && command.speaker?.trim() === speaker)
    || nestedCommandLists(command).some((branch) => commandsHaveSpeakerText(branch, speaker)));
}

/** Change this NPC's portrait commands while retaining authored dialogue, narration resets, other speakers, conditions, and quest branches. */
function updateNpcPagePortrait(
  project: Project,
  page: EventPage,
  template: Extract<Command, { kind: "changeFace" }> | undefined,
  warnings: string[],
  speakerName?: string,
  preserveMatchingExisting = false,
): void {
  const hasDialogue = (commands: readonly Command[]): boolean => commands.some(command =>
    DIALOGUE_COMMAND_KINDS.has(command.kind) || nestedCommandLists(command).some(hasDialogue));
  if (!hasDialogue(page.commands)) return;
  let face = template ? { ...template } : undefined;
  const graphic = page.graphic ? resolveEventAppearanceGraphic(project, page.graphic) : undefined;
  const bundledCharset = graphic && !graphic.transparent && graphic.sprite?.type === "bundled" && graphic.sprite.id
    ? { id: graphic.sprite.id, characterIndex: decodeCharsetFrameIndex(graphic.pattern ?? 0).characterIndex }
    : undefined;
  if (face?.resourceId && bundledCharset) {
    const checked = reconcileFaceWithCharset(face.resourceId, bundledCharset.id, bundledCharset.characterIndex);
    if (checked.warning) warnings.push(checked.warning);
    face = checked.faceResourceId ? { ...face, resourceId: checked.faceResourceId } : undefined;
  }
  const owner = speakerName?.trim();
  let matched = 0;
  const reconcileAll = (commands: Command[]): void => {
    for (let i = 0; i < commands.length; i += 1) {
      const command = commands[i]!;
      if (command.kind === "changeFace") {
        // 빈 내레이션 초기화(resourceId "" & appearanceId 없음)와 다른 화자·미확정 분기 초상은 보존한다.
        if (!command.resourceId && !command.appearanceId) continue;
        if (owner && !pagePortraitBelongsToOwner(commands, i, owner)) continue;
        matched += 1;
        // 그래픽만 바꾼 경우, 새 칩과 여전히 일치하는 기존 초상(공용 흉상·표정 파생·표시 옵션 등)은 유지한다.
        if (preserveMatchingExisting && command.resourceId && !command.appearanceId && !face?.appearanceId && bundledCharset) {
          const existingCheck = reconcileFaceWithCharset(command.resourceId, bundledCharset.id, bundledCharset.characterIndex);
          if (existingCheck.faceResourceId === command.resourceId) continue;
        }
        if (face) {
          commands[i] = { ...face };
        } else {
          commands.splice(i, 1);
          i -= 1;
        }
        continue;
      }
      for (const branch of nestedCommandLists(command)) reconcileAll(branch as Command[]);
    }
  };
  reconcileAll(page.commands);
  if (matched === 0 && face) {
    if (owner && !commandsHaveKind(page.commands, "changeFace") && commandsHaveSpeakerText(page.commands, owner)) {
      page.commands = placeSpeakerFace(page.commands, owner, face);
    } else {
      page.commands.unshift(face);
    }
  }
}
const UPSERT_EVENT_NPC_HINT = "NPC 배치가 목적이면 place_npc {mapId,x,y,name,pages}를 사용하세요.";
const PLACE_NPC_OBJECT_GIMMICK_HINT = "보물상자·보관 상자·세이브포인트 등 오브젝트 기믹은 place_chest/place_storage_chest/place_savepoint를 사용하세요 — place_npc로 흉내내지 마세요.";
const DIRS: readonly Dir[] = ["down", "left", "right", "up"];

const npcScheduleSchema = {
  type: "array" as const,
  description: "NpcScheduleEntry[]",
  items: {
    type: "object" as const,
    properties: {
      when: {
        type: "object" as const,
        properties: {
          timePhase: { type: "string" as const, enum: ["morning", "day", "evening", "night"] },
          hourRange: { type: "array" as const, items: { type: "number" as const } },
          season: { type: "string" as const, enum: ["spring", "summer", "fall", "winter"] },
          dayRange: { type: "array" as const, items: { type: "number" as const } },
          weather: { type: "string" as const, enum: ["none", "rain", "storm", "snow", "fog", "meteor", "petals"], description: "이 날씨일 때만 이 칸이 맞는다(예: 비가 오면 가게 문을 닫고 집으로). 지도 기후가 아니라 현재 전역 날씨 기준." },
        },
      },
      at: {
        type: "object" as const,
        properties: { mapId: { type: "string" as const }, x: { type: "integer" as const }, y: { type: "integer" as const } },
      },
      facing: { type: "string" as const, enum: ["down", "left", "right", "up"] },
      activity: { type: "string" as const },
    },
  },
};

const shopStockSchema = {
  type: "array" as const,
  description: "ShopStockEntry[]: {itemId,seasons?,priceOverride?,priceBySeason?}",
  items: {
    type: "object" as const,
    properties: {
      itemId: { type: "string" as const },
      seasons: { type: "array" as const, items: { type: "string" as const, enum: ["spring", "summer", "fall", "winter"] } },
      priceOverride: { type: "integer" as const },
      priceBySeason: {
        type: "object" as const,
        description: "{spring?:number,summer?:number,fall?:number,winter?:number}",
        additionalProperties: true,
      },
    },
    required: ["itemId"],
  },
};

const giftPrefsSchema = {
  type: "object" as const,
  description: "{loved?:itemId[], liked?:itemId[], disliked?:itemId[]}",
  properties: {
    loved: { type: "array" as const, items: { type: "string" as const } },
    liked: { type: "array" as const, items: { type: "string" as const } },
    disliked: { type: "array" as const, items: { type: "string" as const } },
  },
};

const giftResponsesSchema = {
  type: "object" as const,
  description: "{loved?, liked?, neutral?, disliked?, alreadyGifted?, noItems?}",
  additionalProperties: true,
};

function knownIds(records: readonly { readonly id: string }[], limit = 8): string {
  return records.slice(0, limit).map((record) => record.id).join(", ") || "(없음)";
}

function describeValue(value: unknown): string {
  if (value === undefined) return "undefined";
  if (value === null) return "null";
  if (Array.isArray(value)) return `array(length:${value.length})`;
  if (typeof value === "object") return `object(keys:${Object.keys(value as Record<string, unknown>).slice(0, 4).join(",")})`;
  return typeof value;
}

/** 실내 시공기가 가구마다 자동으로 단 「조사」 이벤트(ev_inspect_*) — 맛 대사 하나뿐인 자리표시다. */
function isAutoInspectEvent(event: GameEvent): boolean {
  return event.id.startsWith("ev_inspect_");
}

/**
 * 저작한 이벤트가 자동 조사 이벤트와 같은 칸에 놓이면 조사 이벤트를 걷어낸다. 둘이 겹치면 런타임이
 * 아래(below) 조사 이벤트를 먼저 집어 상자·NPC 가 영영 반응하지 않았다(2026-09-23 도그푸딩:
 * 동굴 (3,6) chest_cave_potion 과 술통 조사 ev_inspect_…_9_5). 걷어낸 id 를 돌려준다.
 */

/** 명령 비교용 — 자동 부여되는 commandId 는 모델이 다시 쓴 명령에 없어도 같은 명령이다(patch_event_page 「빠짐」 경고 오탐 방지). 중첩 then/else 도 같이 벗긴다. */
function stripCommandIds(value: unknown): unknown {
  if (Array.isArray(value)) return value.map(stripCommandIds);
  if (value && typeof value === "object") {
    const out: Record<string, unknown> = {};
    for (const [key, entry] of Object.entries(value as Record<string, unknown>)) {
      if (key === "commandId") continue;
      out[key] = stripCommandIds(entry);
    }
    return out;
  }
  return value;
}

export function displaceAutoInspectEvents(map: GameMap, event: GameEvent): string[] {
  if (isAutoInspectEvent(event)) return [];
  const displaced = map.events.filter(entry => entry.id !== event.id && isAutoInspectEvent(entry) && entry.x === event.x && entry.y === event.y);
  if (displaced.length === 0) return [];
  const ids = new Set(displaced.map(entry => entry.id));
  map.events = map.events.filter(entry => !ids.has(entry.id));
  return [...ids];
}

// 맵의 이벤트를 id로 upsert(있으면 교체, 없으면 push).
export function upsertEventIntoMap(map: GameMap, event: GameEvent): "added" | "modified" {
  displaceAutoInspectEvents(map, event);
  const index = map.events.findIndex((entry) => entry.id === event.id);
  if (index >= 0) {
    map.events[index] = event;
    return "modified";
  }
  map.events.push(event);
  return "added";
}

function commandArrayOrEmpty(value: unknown, label: string, warnings?: string[]): Command[] {
  return normalizeLowLevelCommandArray(value, label, warnings);
}

function normalizeEventCommandArrays(event: GameEvent, warnings?: string[], supplied: Partial<GameEvent> = event): void {
  if (supplied === event || Object.prototype.hasOwnProperty.call(supplied, "commands")) {
    event.commands = commandArrayOrEmpty(event.commands, `${event.id}.commands`, warnings);
  }
  if (!Object.prototype.hasOwnProperty.call(supplied, "pages") || event.pages === undefined || event.pages === null) return;
  if (!Array.isArray(event.pages)) {
    throw new ToolError(`이벤트 형식이 올바르지 않습니다: ${event.id}.pages는 배열이어야 합니다. 실제 타입: ${describeValue(event.pages)}`, {
      code: "invalid-args",
    });
  }
  for (const [index, page] of event.pages.entries()) {
    if (typeof page !== "object" || page === null || Array.isArray(page)) continue;
    const pageId = typeof page.id === "string" ? page.id : `pages[${index}]`;
    (page as EventPage).commands = commandArrayOrEmpty((page as { commands?: unknown }).commands, `${event.id}.${pageId}.commands`, warnings);
    fillRequiredPageFields(event, page as Partial<EventPage>, pageId, warnings);
  }
}

/**
 * 말을 걸어야 실행되는데 그래픽이 비어 있는 페이지는 "보이지 않는 NPC" 다 — 플레이어가 찾을
 * 방법이 없으므로 의도된 저작이 아니다. 투명 이벤트를 원할 때는 `graphic:{transparent:true}` 가
 * 명시적 경로이므로, 그 표시가 없는 대화형 action 페이지에만 주민 기본 그래픽을 채운다.
 */
/**
 * 타일로 그려진 가구·문 위의 조사 지점(place_concept 가구, 벽·문 칸). 그림은 타일이 맡으므로 이벤트는
 * 투명한 게 의도다 — 여기에 주민 그림을 세우면 금고·현관문·옷장이 사람으로 보인다(2026-09-24 추격 호러).
 */
const TILE_HOTSPOT_EVENTS = new WeakSet<GameEvent>();

/**
 * upsert_event 가 기존 이벤트의 pages 를 통째로 바꿀 때, 바뀌기 전 그 이벤트의 그림.
 * 새 페이지에 graphic 이 없으면 기본 주민이 아니라 이 그림을 이어 쓴다 — 2026-09-24 연애 도그푸딩:
 * place_npc 로 「girl」「woman」「boy」 를 따로 입힌 공략 인물 셋이 대사를 고치는 upsert_event 한 번씩에
 * 전부 같은 기본 주민(people1 #25)이 됐다.
 */
const PREVIOUS_EVENT_LOOK = new WeakMap<GameEvent, EventPageGraphic>();

const GENERIC_NPC_NAME = /주민|마을 ?사람|행인|손님|병사|경비|상인|점원|아이|villager|guard|merchant|citizen/iu;

/**
 * 다른 맵에 같은 이름으로 이미 선 인물의 외형. 한 인물이 맵마다 다른 사람처럼 보이면 안 된다 —
 * 2026-09-24 연애 도그푸딩: 축제 광장에 다시 세운 공략 인물 셋이 query 가 달라 평소와 다른 얼굴이 됐다.
 * 일반 역할 이름(주민·상인·경비 …)은 여러 사람이므로 건너뛴다.
 */
function recurringCharacterLook(project: Project, mapId: string, name: string): { mapId: string; graphic: EventPageGraphic } | undefined {
  const trimmed = name.trim();
  if (trimmed.length < 2 || GENERIC_NPC_NAME.test(trimmed)) return undefined;
  for (const id of Object.keys(project.maps)) {
    if (id === mapId) continue;
    const map = readMap(project.maps, id);
    if (!map) continue;
    for (const event of map.events) {
      if (event.name?.trim() !== trimmed) continue;
      const graphic = eventLook(event);
      if (graphic) return { mapId: map.id, graphic };
    }
  }
  return undefined;
}

function eventLook(event: GameEvent | undefined): EventPageGraphic | undefined {
  const graphic = event?.pages?.find((page) => page.graphic?.sprite !== undefined && page.graphic.transparent !== true)?.graphic;
  return graphic ? structuredClone(graphic) : undefined;
}

/**
 * 이름의 머리 명사(괄호 앞 마지막 낱말)가 이것이면 사물·표지·장치·구역이다. 인물 쪽 낱말 목록은 두지 않는다 —
 * 촌장·장로·대장장이처럼 역할 이름은 끝이 없어 목록이 늘 빠뜨린다(2026-10-30: 「촌장」이 투명 이벤트로 저장됐다).
 * 사물은 머리 명사가 정해져 있으므로 이쪽을 적는다.
 */
const OBJECT_HEAD_NOUNS = new Set([
  "문", "대문", "정문", "후문", "철문", "철창", "창살", "창문", "창", "커튼",
  "표지판", "팻말", "푯말", "간판", "게시판", "안내판", "이정표", "비석", "묘비", "비문", "석판", "명판", "현판", "포스터", "벽보", "지도",
  "상자", "보물상자", "궤", "금고", "항아리", "단지", "통", "나무통", "술통", "자루", "바구니", "서랍", "옷장", "찬장", "선반", "책장", "장롱", "사물함",
  "스위치", "레버", "단추", "버튼", "발판", "장치", "기계", "함정", "열쇠구멍", "자물쇠", "손잡이",
  "영역", "구역", "지점", "트리거", "입구", "출구", "계단", "사다리", "구멍", "통로",
  "거울", "촛대", "양초", "등불", "램프", "등", "화로", "난로", "벽난로", "우산", "석상", "동상", "조각상", "액자", "사진", "그림", "초상화",
  "책", "일기", "일기장", "편지", "쪽지", "메모", "수첩", "서류", "노트",
  // 추리 단서 물건 — 2026-10-31 mef1 terra 추리: 단서 단계 「여관 장부」가 주민 칩(people1 #73)으로 서서 판정자가 「장부에게 말을 걸라」는 목표를 읽었다.
  "장부", "기록", "기록부", "명부", "출입부", "숙박부", "발자국", "흔적", "자국", "얼룩", "핏자국", "조각", "천", "손수건", "장갑", "단추", "깃털", "보관함", "현장",
  "책상", "탁자", "식탁", "의자", "침대", "시계", "괘종시계", "우물", "무덤", "제단", "꽃병", "화분", "기둥", "수정", "분수", "기념비", "오르간", "피아노",
]);
/** 숨은 장치·투명 구역 — 그림을 세우면 안 된다(이름이 숨겼다고 말한다). */
const HIDDEN_WORDS = /숨은|숨겨진|감춰진|보이지 ?않는|투명|hidden|invisible|secret/iu;
/** 대사가 아니라 서술(「잠겨 있다」「~라고 적혀 있다」)인 본문 — 사물을 조사한 결과다. */
const NARRATION = /(적혀|쓰여|새겨져|새겨진|잠겨|놓여|걸려|붙어|꽂혀|들어|묻어|찍혀|남아|흩어져) ?있|열리지 않|꿈쩍도 않|비어 있|아무것도 없|아무 반응이 없|조사했다|살펴보았다/u;
/** 1인칭·말 건네기 — 누군가 말하고 있다. */
const FIRST_PERSON = /(^|[\s「"'“])(나|내|난|날|저|제|전|우리|이몸|본인|자네|너|네가|당신|그대|젊은이|여행자|손님)(는|가|도|를|의|에게|한테|요|야|,|\s|!|\?|$)|어서 ?오|안녕|반갑|고맙|부탁|[요죠네게지나]\s*[.!?~…]*\s*$|[까냐니][?？]\s*$|구먼|일세|하게|하오|습니다|ㅂ니다/u;

function pageTextBodies(page: Partial<EventPage>): string[] {
  return allPageCommands(page.commands).flatMap((command) => command.kind === "text" && typeof command.body === "string" ? [command.body] : []);
}

/**
 * 그림 없는 대화(action) 페이지가 말하는 인물이 아니라 조사할 사물인가 — 그렇다면 주민 그림 대신 쓸 그래픽.
 *
 * 기본은 인물이다. 사물로 보는 것은 이름이나 내용이 분명히 사물·표지·장치·구역이라고 말할 때뿐이다:
 *   1. 화자가 이벤트 이름 자신이면(speaker === name, 「이름:」으로 시작하는 본문) 인물 — 말하는 거울도 인물로 세운다.
 *   2. 이름이 숨은 장치(「숨은 스위치」)면 투명.
 *   3. 이름의 머리 명사가 사물(문·표지판·상자·스위치·구역 …)이면 사물 — 이름과 맞는 칩(문·상자)이 있으면 그 칩, 없으면 투명.
 *   4. 이름이 없거나 사물 낱말이 아니어도, 본문이 전부 서술(「잠겨 있다」)이고 1인칭·말 건네기가 하나도 없으면 사물(id 로 문 칩만 찾는다).
 *   5. 나머지는 인물(주민 기본 칩) — 촌장·장로·대장장이처럼 목록에 없는 역할 이름도 인물이다.
 * 이력: 2026-09-24 꿈 세계(거울·촛대가 주민으로 섬) → 인물 낱말 목록, 2026-10-30 「촌장」 투명 → 사물 쪽 판정으로 뒤집음.
 */
function objectEventGraphic(event: GameEvent, page: Partial<EventPage>): { graphic: EventPage["graphic"]; label: string } | null {
  if (event.characterId) return null;
  const name = (event.name ?? "").trim();
  const bare = name.replace(/[(（].*$/u, "").trim();
  const texts = allPageCommands(page.commands).filter((command) => command.kind === "text");
  const speaksAsSelf = Boolean(name) && texts.some((command) => (typeof command.speaker === "string" && command.speaker.trim() === name) || bodyNamesSpeaker(command.body, name));
  const firstPerson = pageTextBodies(page).some((body) => FIRST_PERSON.test(body));
  if (bare && HIDDEN_WORDS.test(bare)) return { graphic: { transparent: true }, label: "" };
  const head = bare.split(/[\s·,/]+/u).filter(Boolean).at(-1);
  const objectNamed = Boolean(head && OBJECT_HEAD_NOUNS.has(head));
  // 사물 이름에 화자 표시만 붙은 표지판(「표지판: 북쪽 마을」)은 사물이다 — 이름이 사물이면 1인칭으로 말할 때만 인물로 본다.
  if (speaksAsSelf && (!objectNamed || firstPerson)) return null;
  if (objectNamed && head) {
    // 이름 전체가 라벨과 같으면 그 칸이 먼저다 — 「감옥 문」이 머리 명사 「문」만 보고 나무 문이 되던 경로(2026-09-27).
    const exact = searchResources("charset", bare).find((hit) => hit.label.replace(/[(（].*$/u, "").trim() === bare);
    const exactParsed = exact ? /^charset:(.+):(\d+)$/u.exec(exact.id) : null;
    if (exactParsed) return { graphic: charsetGraphic(exactParsed[1]!, Number(exactParsed[2])), label: exact!.label };
    for (const hit of searchResources("charset", head).slice(0, 6)) {
      // 라벨의 머리 명사끼리 맞아야 한다. 라벨 낱말 어디든 맞으면 「큰 나무」가 「나무 문(패널)」 그림을 받았다(2026-09-27).
      const labelHead = hit.label.replace(/[(（].*$/u, "").trim().split(/[\s·,/]+/u).filter(Boolean).at(-1);
      if (labelHead !== head) continue;
      const parsed = /^charset:(.+):(\d+)$/u.exec(hit.id);
      if (parsed) return { graphic: charsetGraphic(parsed[1]!, Number(parsed[2])), label: hit.label };
    }
    return { graphic: { transparent: true }, label: "" };
  }
  const bodies = pageTextBodies(page);
  const anySpeaker = texts.some((command) => typeof command.speaker === "string" && command.speaker.trim());
  const narrationOnly = !anySpeaker && !BEING_ID_WORDS.test(event.id) && bodies.length > 0 && bodies.every((body) => NARRATION.test(body.trim()) && !FIRST_PERSON.test(body));
  if (narrationOnly) return objectGraphicFromId(event.id) ?? { graphic: { transparent: true }, label: "" };
  if (!name) return objectGraphicFromId(event.id);
  return null;
}

/** 영문 id 가 가리키는 사물 — 문은 문 그림, 나머지 사물은 투명. id 에 인물 낱말이 있거나 뜻을 모르면 null(주민 그림). */
const OBJECT_ID_WORDS = /(?:^|_)(door|gate|portal|mirror|candle|altar|diary|book|drawer|desk|bed|window|statue|clock|eye|photo|picture|frame|umbrella|chest|box|sign|shelf|lamp|stair|stairs|well|grave|painting|vase|table|chair|closet|wardrobe|safe|note|letter|item|prop|object|obj|hotspot|examine)(?:_|$|\d)/iu;
const BEING_ID_WORDS = /(?:^|_)(npc|person|people|man|woman|girl|boy|kid|child|villager|guard|shadow|ghost|dancer|resident|merchant|keeper|old|lady|spirit|fairy|monster|cat|dog|bird|character|chara)(?:_|$|\d)/iu;

function objectGraphicFromId(id: string): { graphic: EventPage["graphic"]; label: string } | null {
  if (BEING_ID_WORDS.test(id) || !OBJECT_ID_WORDS.test(id)) return null;
  if (/(?:^|_)(door|gate|portal)(?:_|$|\d)/iu.test(id)) {
    const hit = searchResources("charset", "문").find((entry) => /문/u.test(entry.label));
    const parsed = hit ? /^charset:(.+):(\d+)$/u.exec(hit.id) : null;
    if (parsed) return { graphic: charsetGraphic(parsed[1]!, Number(parsed[2])), label: hit!.label };
  }
  return { graphic: { transparent: true }, label: "" };
}

/**
 * 이벤트 최상위 `graphic`(GameEvent 에 없는 필드)을 그림 없는 페이지의 기본값으로 쓴다.
 *
 * 2026-09-24 연애 도그푸딩: 조수가 공략 인물 셋에 `event.graphic:{sprite:actor1, pattern:25/28/31}` 을 정확히 줬는데
 * 도구는 조용히 버렸다 — 페이지는 그림 없이 발밑·투명이 돼 세 인물이 전부 보이지 않았다. 최상위 trigger·commands 를
 * 페이지로 옮기는 것과 같은 규칙이다.
 */
function applyEventLevelGraphic(draft: Project, map: GameMap, event: GameEvent, patch: Partial<GameEvent>, warnings: string[]): void {
  const raw = (patch as { graphic?: unknown }).graphic;
  delete (event as { graphic?: unknown }).graphic;
  if (!raw || typeof raw !== "object" || Array.isArray(raw)) return;
  let graphic: EventPageGraphic;
  try {
    graphic = "query" in raw || "textureKey" in raw || 'selectionId' in raw
      ? resolveGraphic(raw as GraphicSpec, { avoidKeys: usedCharsetGraphicKeysOnMap(map), seed: `${map.id}:${event.id}`, overrides: draft.charsetLabels })
      : structuredClone(raw) as EventPageGraphic;
  } catch (error) {
    if (!(error instanceof ToolError)) throw error;
    if ('selectionId' in raw) throw error;
    warnings.push(`event.graphic 을 해석하지 못해 버렸습니다: ${error.message}`);
    return;
  }
  if (graphic.sprite === undefined && graphic.transparent !== true) return;
  // 모델이 지어낸 sprite id(`easyrpg_charset_actor1` — 실제는 `tex_…`)를 그대로 쓰면 커밋 참조 검증이 이벤트 전체를 반려한다
  // (2026-09-24 연애 4회차 재생). 등록된 id 로 맞추고, 못 맞추면 이 그림은 버리고 페이지 기본 규칙(주민 그림)에 맡긴다.
  if (graphic.sprite?.id) {
    const known = collectResourceIds(draft);
    if (!known.has(graphic.sprite.id)) {
      const fixed = [`tex_${graphic.sprite.id}`, graphic.sprite.id.replace(/^tex_/u, "")].find((id) => known.has(id));
      if (!fixed) { warnings.push(`event.graphic.sprite '${graphic.sprite.id}' 은 없는 리소스라 쓰지 않았습니다 — list_npc_graphics 로 고르세요.`); return; }
      warnings.push(`event.graphic.sprite '${graphic.sprite.id}' → '${fixed}' 로 맞췄습니다.`);
      graphic = { ...graphic, sprite: { ...graphic.sprite, id: fixed } };
    }
  }
  // pages 를 안 보낸 부분 수정이면 「외형만 바꿔」 다 — 기존 페이지 전부에 입힌다. pages 를 보냈으면 그림 없는 페이지만.
  const reskin = !Object.prototype.hasOwnProperty.call(patch, "pages");
  const pages = (event.pages ?? []).filter((page) => page && typeof page === "object"
    && (reskin ? (page as Partial<EventPage>).graphic?.transparent !== true : (page as Partial<EventPage>).graphic === undefined));
  for (const page of pages) (page as EventPage).graphic = structuredClone(graphic);
  if (pages.length > 0) warnings.push(`이벤트 최상위 graphic 을 ${reskin ? "" : "그림 없는 "}페이지 ${pages.length}개에 적용했습니다(그림은 pages[].graphic 에 두는 것이 정본).`);
}

/** 분기 안까지 포함한 페이지의 모든 명령 — 「오늘 이미 만났나」 fork 로 시작하는 대화도 대화다. */
function allPageCommands(commands: readonly Command[] | undefined): Command[] {
  const out: Command[] = [];
  const walk = (list: readonly Command[] | undefined, depth: number): void => {
    if (depth > 8) return;
    for (const command of list ?? []) {
      if (!command || typeof command !== "object") continue;
      out.push(command);
      let nested: readonly (readonly Command[])[] = [];
      try { nested = nestedCommandLists(command); } catch { nested = []; }
      for (const child of nested) walk(child, depth + 1);
    }
  };
  walk(commands, 0);
  return out;
}

function isInvisibleTalkablePage(page: Partial<EventPage>): boolean {
  if (page.trigger?.kind !== "action" || page.priority === "below") return false;
  if (page.graphic?.transparent === true || page.graphic?.sprite !== undefined) return false;
  // 2026-09-24 연애 도그푸딩: 공략 인물 셋의 대사가 전부 「오늘 이미 만났나」 fork 안에 있어 최상위만 보는 검사를
  // 비껴갔다 — 그림 없이 발밑(below) 투명 이벤트가 돼 인물이 보이지도 않고 밟고 지나갔다.
  return allPageCommands(page.commands).some((command) => DIALOGUE_COMMAND_KINDS.has(command.kind));
}

/** 「한여름:\n…」 처럼 대사 본문이 화자 이름으로 시작하는가. */
function bodyNamesSpeaker(body: unknown, name: string): boolean {
  if (typeof body !== "string" || !name) return false;
  const text = body.trimStart();
  return text.startsWith(`${name}:`) || text.startsWith(`${name} :`) || text.startsWith(`[${name}]`) || text.startsWith(`${name}「`);
}

/**
 * `EventPage` 필수 필드를 채운다.
 *
 * 모델은 이벤트 레벨에만 trigger 를 주고 페이지에는 conditions/commands 만 담아 보내는 일이 흔하다.
 * 필수 필드가 비면 프로젝트 린트가 `page.trigger.kind` / `movement.route` 를 읽다 TypeError 로 죽고,
 * 사용자에게는 "후처리 실패: Cannot read properties of undefined" 라는 고칠 수 없는 메시지만 남는다
 * (2026-08-23 실측: upsert_event 3회 연속 같은 실패). 값을 채워 통과시키고 무엇을 채웠는지 경고한다.
 */
function fillRequiredPageFields(event: GameEvent, page: Partial<EventPage>, pageId: string, warnings?: string[]): void {
  const filled: string[] = [];
  if (page.id === undefined) { page.id = pageId; filled.push("id"); }
  if (page.name === undefined) { page.name = event.id; filled.push("name"); }
  if (page.conditions === undefined) { page.conditions = []; filled.push("conditions"); }
  if (page.trigger === undefined) {
    page.trigger = event.trigger ?? { kind: "action" };
    filled.push(`trigger(${page.trigger.kind})`);
  }
  const priorityOmitted = page.priority === undefined;
  if (page.priority === undefined) { page.priority = "same"; filled.push("priority"); }
  if (page.movement === undefined) { page.movement = PASSIVE; filled.push("movement"); }
  else if (typeof page.movement === "object" && page.movement !== null) {
    // `movement:{type:"fixed"}` 처럼 속도·빈도를 뺀 부분 객체는 도구 검사를 통과하고 적용 단계의
    // 직렬화 왕복에서야 `movement.speed가 숫자가 아닙니다` 로 죽었다 — 조수 실행 전체가 중단됐다
    // (2026-09-24 추격 호러 도그푸딩, 38번째 호출). 빠진 숫자만 기본값으로 채운다.
    const movement = page.movement as Partial<EventPage["movement"]>;
    const missing: string[] = [];
    if (typeof movement.type !== "string") { movement.type = PASSIVE.type; missing.push("type"); }
    if (typeof movement.speed !== "number" || !Number.isFinite(movement.speed)) { movement.speed = PASSIVE.speed; missing.push("speed"); }
    if (typeof movement.frequency !== "number" || !Number.isFinite(movement.frequency)) { movement.frequency = PASSIVE.frequency; missing.push("frequency"); }
    if (missing.length > 0) filled.push(`movement.${missing.join("/")}`);
    // 이동 경로 꼴 바로잡기: route 가 배열이거나 moves 대신 steps·commands 로 오면 후처리가 `route.moves.entries` 에서 죽었다(2026-10-24 g3-patrol).
    const route = (movement as { route?: unknown }).route;
    if (Array.isArray(route)) { (movement as { route?: unknown }).route = { moves: route, repeat: true, skippable: true }; filled.push("movement.route.moves"); }
    else if (route && typeof route === "object" && !Array.isArray((route as { moves?: unknown }).moves)) {
      const r = route as Record<string, unknown>;
      const list = [r.steps, r.commands, r.list, r.route].find(Array.isArray);
      r.moves = list ?? [];
      delete r.steps; delete r.commands; delete r.list;
      if (typeof r.repeat !== "boolean") r.repeat = true;
      filled.push("movement.route.moves");
    }
  }
  if (isInvisibleTalkablePage(page) && !TILE_HOTSPOT_EVENTS.has(event)) {
    const siblingGraphic = event.pages?.find(
      (sibling) => sibling !== page && sibling.graphic?.sprite !== undefined,
    )?.graphic;
    const previousLook = siblingGraphic ? undefined : PREVIOUS_EVENT_LOOK.get(event);
    const object = siblingGraphic || previousLook ? null : objectEventGraphic(event, page);
    if (object) {
      // 이름에 맞는 그림이 없으면 투명으로 두고 알린다. 이름과 무관한 대체 그림(예전 보석 표식)은 붙이지 않는다 —
      // 「고대 진실의 제단」이 보석으로 저장돼 제단 자리에 보석이 놓였다(2026-09-27 사용자 지적).
      page.graphic = object.graphic;
      noteToolChosenGraphic(object.graphic);
      // 칩 그림 사물(문·철창·상자)은 조사하면 플레이어 쪽으로 돌아 다른 줄(열린 문짝)을 보였다 — 잠긴 문이 열린 문으로 보였다(2026-10-28 interior 장부 38).
      if (!object.graphic.transparent && page.animationType === undefined) page.animationType = "fixedGraphic";
      warnings?.push(object.graphic.transparent
        ? `${event.id}.${pageId}: '${event.name ?? event.id}' 은(는) 말하는 인물이 아니라 조사할 사물로 보여 주민 그림을 세우지 않고 투명으로 두었습니다 — ` +
          `이대로는 바닥에서 보이지 않습니다. 그 칸에 사물 타일을 칠하거나(paint_tiles·place_props) graphic 을 지정하세요.`
        : `${event.id}.${pageId}: 조사할 사물 '${event.name ?? event.id}' 에 이름으로 찾은 그림 「${object.label}」 을 붙였습니다.`);
    } else {
      page.graphic = siblingGraphic ? structuredClone(siblingGraphic) : previousLook ? structuredClone(previousLook) : resolveGraphicQuery("villager");
      // 주민 기본 칩은 도구가 고른 것이다 — 모델 선택 관문이 거절하지 않게 적는다(형제·이전 외형은 이미 그 이벤트의 칩이라 관문이 통과시킨다).
      if (!siblingGraphic && !previousLook) noteToolChosenGraphic(page.graphic);
      warnings?.push(
        siblingGraphic
          ? `${event.id}.${pageId}: 대화가 있는 action 페이지인데 그래픽이 비어 있어 보이지 않습니다 — 다른 페이지의 charset 을 재사용했습니다.`
          : previousLook
          ? `${event.id}.${pageId}: 새 페이지에 graphic 이 없어 이 이벤트가 쓰던 charset 을 그대로 이어 썼습니다(외형 유지).`
          : `${event.id}.${pageId}: 대화가 있는 action 페이지인데 그래픽이 비어 있어 보이지 않습니다 — ` +
            `주민 기본 charset 을 붙였습니다. 투명 이벤트가 의도라면 graphic:{transparent:true} 를 명시하고, ` +
            `다른 외형이 필요하면 place_npc {graphic:{query:"…"}} 를 쓰세요.`,
      );
    }
  } else if (page.graphic === undefined) {
    page.graphic = {};
    filled.push("graphic");
  }
  // 그림 없는 페이지(진입 컷신·문 열림 검사·조건 대기 자리표시)에 기본 「same」을 주면 보이지 않는 벽이 된다 —
  // 회상 스토리 도그푸딩에서 투명 논리 이벤트 넷이 레코드 가게 가운데 줄에 서서 메멘토 둘을 막았다(2026-09-24).
  // priority 를 생략한 투명 페이지는 발밑(below)·겹침 허용으로 둔다. 조사(action)는 발밑 이벤트도 바라보고 된다.
  if (priorityOmitted && page.graphic?.sprite === undefined && page.graphic?.appearanceId === undefined && !TILE_HOTSPOT_EVENTS.has(event)) {
    page.priority = "below";
    if (page.overlapForbidden === undefined) page.overlapForbidden = false;
    filled[filled.indexOf("priority")] = "priority(below — 그림 없는 페이지)";
  }
  if (filled.length > 0) {
    warnings?.push(`${event.id}.${pageId}: 필수 페이지 필드 자동 보완 — ${filled.join(", ")}`);
  }
}

/** 조건이 이 아이템을 「가지고 있다」로 보장하는가(all 안의 한 갈래까지). */
function conditionHoldsItem(condition: Condition | undefined, itemId: string): boolean {
  if (!condition) return false;
  if (condition.kind === "item") return condition.itemId === itemId && condition.present !== false;
  if (condition.kind === "all") return condition.conditions.some((child) => conditionHoldsItem(child, itemId));
  return false;
}

/**
 * 선택지 분기 안에서 아이템을 1개 이상 빼는데, 그 아이템을 가졌는지 보는 조건이 없다 — 없는 선물을 건네도
 * 뒤따르는 호감·보상이 그대로 붙는다(changeItem 은 0개에서 조용히 멈춘다).
 * 2026-09-24 연애 도그푸딩: 공략 인물 셋의 「선물을 건넨다」 9갈래가 전부 이 모양이라 잡화점에 가지 않고도 +3 을 받았다.
 * 거부하지 않는다(분위기용 선택지도 있다) — 소지 조건 fork 나 presentItem 을 알려 준다.
 */
function unguardedItemSpendWarnings(event: GameEvent): string[] {
  const unguarded = new Set<string>();
  const walk = (commands: readonly Command[] | undefined, held: readonly Condition[], inChoice: boolean): void => {
    for (const command of commands ?? []) {
      if (!command || typeof command !== "object") continue;
      if (command.kind === "changeItem" && inChoice && (command.op === "-=" || (typeof command.amount === "number" && command.amount < 0))
        && typeof command.itemId === "string" && !held.some((condition) => conditionHoldsItem(condition, command.itemId))) {
        unguarded.add(command.itemId);
      }
      if (command.kind === "choices") {
        for (const option of command.options ?? []) walk(option?.branch, held, true);
        walk(command.cancelBranch, held, true);
      } else if (command.kind === "fork") {
        walk(command.then, [...held, command.condition], inChoice);
        walk(command.else, held, inChoice);
      } else if (command.kind !== "presentItem") {
        let nested: readonly (readonly Command[])[] = [];
        try { nested = nestedCommandLists(command); } catch { nested = []; }
        for (const list of nested) walk(list, held, inChoice);
      }
    }
  };
  walk(event.commands, [], false);
  for (const page of event.pages ?? []) {
    walk(page.commands, page.conditions ?? [], false);
  }
  if (unguarded.size === 0) return [];
  return [
    `이벤트 '${event.id}': 선택지가 아이템 ${[...unguarded].join(", ")} 을(를) 빼는데 소지 여부를 보지 않습니다 — 가진 게 없어도 그 분기의 호감·보상이 그대로 붙습니다. `
    + `선물·제출은 presentItem({kind:"presentItem",itemIds:[…],options:[{itemId,branch}],otherwiseBranch,cancelBranch,consume:true} — 가진 것만 목록에 뜬다)으로 쓰거나, `
    + `분기를 fork{condition:{kind:"item",itemId,present:true},then:[…],else:[…]} 로 감싸세요.`,
  ];
}

/**
 * 전투 승리 분기에서 골드를 또 준다 — 적 그룹의 전투 보상 골드(enemy.rewards.gold)는 승리 때 이미 지급된다.
 * 2026-10-05 스트레스 실측: 「이기면 500G」를 적 보상 500 과 victoryBranch changeGold +500 으로 둘 다 넣어
 * 실제로는 1000G 가 들어왔다. 일부러 추가 보상을 주는 경우도 있으니 거부하지 않고 합계를 알린다.
 */
function doubleBattleGoldWarnings(project: Project, event: GameEvent): string[] {
  const warnings: string[] = [];
  const troopGold = (troopId: unknown): number => {
    const troop = project.database.troops.find((entry) => entry.id === troopId);
    if (!troop) return 0;
    const enemyIds = troop.members?.length ? troop.members.map((member) => member.enemyId) : troop.enemyIds ?? [];
    return enemyIds.reduce((sum, enemyId) => sum + (project.database.enemies.find((enemy) => enemy.id === enemyId)?.rewards?.gold ?? 0), 0);
  };
  const branchGold = (commands: readonly Command[] | undefined): number => {
    let total = 0;
    for (const command of commands ?? []) {
      if (!command || typeof command !== "object" || command.kind !== "changeGold") continue;
      const amount = (command as { amount?: unknown }).amount;
      const op = (command as { op?: unknown }).op;
      if (typeof amount === "number" && amount > 0 && op !== "-=") total += amount;
    }
    return total;
  };
  const walk = (commands: readonly Command[] | undefined): void => {
    for (const command of commands ?? []) {
      if (!command || typeof command !== "object") continue;
      if (command.kind === "battleProcessing") {
        const rewarded = troopGold((command as { troopId?: unknown }).troopId);
        const extra = branchGold((command as { victoryBranch?: readonly Command[] }).victoryBranch);
        if (rewarded > 0 && extra > 0) {
          warnings.push(`이벤트 '${event.id}': 적 그룹 ${(command as { troopId?: string }).troopId} 의 전투 보상 골드 ${rewarded} 가 승리 때 이미 지급되는데 `
            + `victoryBranch 에서 changeGold +${extra} 를 또 줍니다 — 실제 합계 ${rewarded + extra}G. 요청한 보상이 한 번이면 적의 rewards.gold 나 이 changeGold 중 하나를 빼세요.`);
        }
      }
      let nested: readonly (readonly Command[])[] = [];
      try { nested = nestedCommandLists(command); } catch { nested = []; }
      for (const list of nested) walk(list);
    }
  };
  walk(event.commands);
  for (const page of event.pages ?? []) walk(page.commands);
  return warnings;
}

/**
 * 모든 선택지의 분기가 비어 있는 choices 명령 — 무엇을 골라도 아무 일도 없다.
 *
 * 2026-09-23 등대지기 재시험: 동료 카일의 「동행을 제안한다」와 보스의 「정령과 맞선다!」가 둘 다
 * `branch:[]` 로 저장돼 합류·전투·점화 스위치가 전부 빠졌는데 도구는 ok 만 돌려줬다. 선택지만 있는
 * 분위기용 질문도 있으니 거부하지 않고 경고로 알린다.
 */
function emptyChoiceWarnings(event: GameEvent): string[] {
  const warnings: string[] = [];
  const walk = (commands: readonly Command[] | undefined, owner: string): void => {
    for (const command of commands ?? []) {
      if (!command || typeof command !== "object") continue;
      if (command.kind === "choices" && Array.isArray(command.options) && command.options.length > 0
        && command.options.every(option => !Array.isArray(option?.branch) || option.branch.length === 0)
        && !(command.cancelBranch?.length)) {
        const labels = command.options.map(option => `「${String(option?.text ?? "")}」`).join("/");
        warnings.push(
          `이벤트 '${event.id}' ${owner}: 선택지 ${labels}의 분기가 모두 비어 있어 무엇을 골라도 아무 일도 일어나지 않습니다. `
          + "place_npc 는 choices[].commands, 네이티브 choices 명령은 options[].branch 에 합류(changeParty)·전투(battleProcessing)·스위치(setSwitch) 등을 넣고, "
          + "run_scene_test 의 {kind:'choose',index} 스텝으로 결과를 확인하세요.",
        );
      }
      let nested: readonly (readonly Command[])[] = [];
      try { nested = nestedCommandLists(command); } catch { nested = []; }
      for (const list of nested) walk(list, owner);
    }
  };
  walk(event.commands, "commands");
  for (const [index, page] of (event.pages ?? []).entries()) walk(page.commands, `페이지 ${index + 1}`);
  return warnings;
}

/**
 * 페이지를 여는 전역 스위치를 프로젝트 어디에서도 켜지 않으면 그 페이지는 영원히 닫혀 있다.
 *
 * 셀프 스위치는 `findUnwrittenSelfSwitchGates` 가 보지만 전역 스위치는 선언된 서사 플래그일 때만
 * 린트가 봤다(story-flag:read-without-write). 등대지기 재시험에서 하몬 할아버지의 구출 후 페이지
 * (조건 sw_catalog_lighthouse_lit)는 켜는 명령이 없어 도달 불가였다. 쓰는 쪽을 나중에 만들 수도
 * 있으니 거부하지 않고, 지금 시점에 없다는 사실만 경고한다.
 */
function unwrittenSwitchGateWarnings(project: Project, event: GameEvent): string[] {
  if (!isToolAdvisoryEnabled(project)) return [];
  const gated = new Map<string, number>();
  for (const [index, page] of (event.pages ?? []).entries()) {
    for (const condition of page.conditions ?? []) {
      if (condition.kind === "switch" && condition.value !== false && !gated.has(condition.switchId)) gated.set(condition.switchId, index + 1);
    }
  }
  if (gated.size === 0) return [];
  const roProject = readOnlyProjectView(project);
  const usage = buildStoryFlagUsageIndex(roProject);
  const startSwitches = roProject.session?.switches ?? {};
  const warnings: string[] = [];
  for (const [switchId, pageNumber] of gated) {
    if (startSwitches[switchId] === true) continue;
    if (usageBucketFor(usage, "switch", switchId).writes.length > 0) continue;
    const name = roProject.switches.find(entry => entry.id === switchId)?.name;
    warnings.push(
      `이벤트 '${event.id}' 페이지 ${pageNumber}는 스위치 ${switchId}${name ? `(${name})` : ""} 가 켜져야 열리는데 프로젝트에 그것을 켜는 setSwitch 가 아직 없습니다 — `
      + "보스 승리 분기(battleProcessing victoryBranch)나 선택지 분기에서 setSwitch 로 켜지 않으면 이 페이지는 열리지 않습니다.",
    );
  }
  return warnings;
}

function hasPlayerTouchEventAt(map: GameMap, x: number, y: number): boolean {
  for (const event of map.events) {
    if (event.x !== x || event.y !== y) continue;
    if (event.trigger?.kind === "playerTouch") return true;
    if ((event.pages ?? []).some((page) => page.trigger?.kind === "playerTouch")) return true;
  }
  return false;
}

/** 통행 불가(또는 맵 바로 밖) 착지를 반경 3 안의 통행 칸으로 옮긴다. playerTouch 칸은 즉시 재전이되므로 피한다. */
function nearestTransferLanding(project: Project, map: GameMap, x: number, y: number, maxRadius: number): Point | null {
  let any: Point | null = null;
  for (let radius = 0; radius <= maxRadius; radius += 1) {
    for (let dy = -radius; dy <= radius; dy += 1) {
      for (let dx = -radius; dx <= radius; dx += 1) {
        if (Math.max(Math.abs(dx), Math.abs(dy)) !== radius) continue;
        const cx = x + dx;
        const cy = y + dy;
        if (!inMapBounds(map, cx, cy) || !isPassable(project, map, cx, cy)) continue;
        const point = { x: cx, y: cy };
        if (!any) any = point;
        if (!hasPlayerTouchEventAt(map, cx, cy)) return point;
      }
    }
  }
  return any;
}

/**
 * 전이 한 칸이 벽이면 커밋 게이트가 이벤트 전체를 거부한다.
 * 2026-09-24 JRPG 도그푸딩: 귀환 포탈의 transfer 가 마을 문에서 한 칸 어긋나
 * place_npc 가 「transfer 목적지가 통행 불가」로 통째로 버려졌다.
 */
function relocateImpassableTransfers(project: Project, event: GameEvent, warnings?: string[]): void {
  const seen = new Set<Command>();
  const walk = (commands: readonly Command[] | undefined): void => {
    for (const command of commands ?? []) {
      if (!command || seen.has(command)) continue;
      seen.add(command);
      if (command.kind === "transfer") {
        const target = project.maps[command.mapId];
        if (target && !isPassable(project, target, command.x, command.y)) {
          const landing = nearestTransferLanding(project, target, command.x, command.y, 3);
          if (landing && (landing.x !== command.x || landing.y !== command.y)) {
            warnings?.push(
              `transfer 목적지가 통행 불가 타일이라 옮겼습니다: ${command.mapId} (${command.x}, ${command.y}) → (${landing.x}, ${landing.y}). 착지 칸은 get_map_region 으로 확인하세요.`,
            );
            command.x = landing.x;
            command.y = landing.y;
          }
        }
      }
      for (const list of nestedCommandLists(command)) walk(list);
    }
  };
  walk(event.commands);
  for (const page of event.pages ?? []) walk(page.commands);
}

// 페이지 커맨드 shape를 사전 검증(기존 io 검증기 위임).
export function assertEventShape(event: GameEvent, warnings?: string[], supplied: Partial<GameEvent> = event, project?: Project, mapId?: string): void {
  try {
    // 조건 모양을 먼저 본다 — `{kind:"all"}`(conditions 배열 없음)이 뒤쪽 검사기에서 「conditions is not iterable」
    // 같은 JS 예외로 새어 나가 모델이 무엇을 고칠지 몰랐다(2026-09-24 회상 스토리 도그푸딩, 같은 호출 재시도).
    for (const page of event.pages ?? []) {
      if (page.conditions === undefined) continue;
      if (!Array.isArray(page.conditions)) {
        throw new ToolError(`이벤트 형식이 올바르지 않습니다: ${event.id}.${page.id ?? "page"}.conditions 는 배열이어야 합니다(조건 없음은 []).`, { code: "invalid-args" });
      }
      const partyFixed = fixActorPartyConditions(page.conditions);
      if (partyFixed) warnings?.push(`${event.id}.${page.id} 조건의 「파티에 있다」(${partyFixed}곳)를 {kind:"actor",actorId,present} 로 고쳤습니다.`);
      page.conditions.forEach((condition, index) => validateConditionShape(`${event.id}.${page.id}.conditions[${index}]`, condition));
    }
    normalizeEventCommandArrays(event, warnings, supplied);
    if (project && mapId) compileUncompiledScriptsInEvent(project, mapId, event);
    validateLowLevelCommandArray(`${event.id}.commands`, event.commands);
    for (const page of event.pages ?? []) {
      validateLowLevelCommandArray(`${event.id}.${page.id}.commands`, page.commands);
    }
    for (const warning of shadowedPageWarnings(`이벤트 '${event.id}'`, event.pages, event.commands)) warnings?.push(warning);
    for (const warning of emptyChoiceWarnings(event)) warnings?.push(warning);
    for (const warning of unguardedItemSpendWarnings(event)) warnings?.push(warning);
    if (project) for (const warning of doubleBattleGoldWarnings(project, event)) warnings?.push(warning);
    if (project && (supplied === event || Object.prototype.hasOwnProperty.call(supplied, "pages") || Object.prototype.hasOwnProperty.call(supplied, "commands"))) {
      relocateImpassableTransfers(project, event, warnings);
    }
  } catch (cause) {
    if (cause instanceof ToolError) throw cause;
    throw new ToolError(`이벤트 형식이 올바르지 않습니다: ${cause instanceof Error ? cause.message : String(cause)}`, {
      code: "invalid-args",
    });
  }
}

// 이 두 함수는 형식 검사(assertEventShape) **앞에서** 돈다 — 플래그를 먼저 만들어야 참조 검사가 통과하기 때문이다.
// 그래서 모양이 틀린 명령(then 없는 fork, options 없는 choices)을 만나도 던지지 말고 건너뛴다. 던지면 모델은
// 「undefined is not an object (evaluating 'command of commands')」만 받고, 뒤의 형식 검사가 주는 고칠 방법을 못 본다
// (2026-10-05 스트레스 실측: place_npc 의 victoryBranch/otherwiseBranch fork).
function ensureConditionStoryFlags(project: Project, condition: Condition, eventId: string, warnings: string[]): void {
  if (!condition || typeof condition !== "object") return;
  if (condition.kind === "switch") {
    if (!project.switches.some((entry) => entry.id === condition.switchId)) {
      ensureNamedSwitch(project, condition.switchId, `이벤트 ${eventId}: ${condition.switchId}`);
      warnings.push(`미등록 switchId 자동 생성: ${condition.switchId}`);
    }
  } else if (condition.kind === "variable") {
    if (!project.variables.some((entry) => entry.id === condition.variableId)) {
      ensureNamedVariable(project, condition.variableId, `이벤트 ${eventId}: ${condition.variableId}`);
      warnings.push(`미등록 variableId 자동 생성: ${condition.variableId}`);
    }
  } else if (condition.kind === "all" || condition.kind === "any") {
    for (const child of Array.isArray(condition.conditions) ? condition.conditions : []) ensureConditionStoryFlags(project, child, eventId, warnings);
  } else if (condition.kind === "not") {
    ensureConditionStoryFlags(project, condition.condition, eventId, warnings);
  }
}

function ensureCommandStoryFlags(project: Project, commands: readonly Command[] | undefined, eventId: string, warnings: string[]): void {
  if (!Array.isArray(commands)) return;
  for (const command of commands) {
    if (!command || typeof command !== "object") continue;
    if (command.kind === "setSwitch") {
      if (!project.switches.some((entry) => entry.id === command.switchId)) {
        ensureNamedSwitch(project, command.switchId, `이벤트 ${eventId}: ${command.switchId}`);
        warnings.push(`미등록 switchId 자동 생성: ${command.switchId}`);
      }
    } else if (command.kind === "setVariable") {
      if (!project.variables.some((entry) => entry.id === command.variableId)) {
        ensureNamedVariable(project, command.variableId, `이벤트 ${eventId}: ${command.variableId}`);
        warnings.push(`미등록 variableId 자동 생성: ${command.variableId}`);
      }
    } else if (command.kind === "choices") {
      for (const option of Array.isArray(command.options) ? command.options : []) ensureCommandStoryFlags(project, option?.branch, eventId, warnings);
      if (command.cancelBranch) ensureCommandStoryFlags(project, command.cancelBranch, eventId, warnings);
    } else if (command.kind === "runSchedule") {
      if (command.slotVariableId && !project.variables.some((entry) => entry.id === command.slotVariableId)) {
        ensureNamedVariable(project, command.slotVariableId, `이벤트 ${eventId}: ${command.slotVariableId}`);
        warnings.push(`미등록 slotVariableId 자동 생성: ${command.slotVariableId}`);
      }
    } else if (command.kind === "presentItem") {
      for (const option of Array.isArray(command.options) ? command.options : []) ensureCommandStoryFlags(project, option?.branch, eventId, warnings);
      if (command.otherwiseBranch) ensureCommandStoryFlags(project, command.otherwiseBranch, eventId, warnings);
      if (command.cancelBranch) ensureCommandStoryFlags(project, command.cancelBranch, eventId, warnings);
    } else if (command.kind === "fork") {
      ensureConditionStoryFlags(project, command.condition, eventId, warnings);
      ensureCommandStoryFlags(project, command.then, eventId, warnings);
      if (command.else) ensureCommandStoryFlags(project, command.else, eventId, warnings);
    } else if (command.kind === "loop") {
      ensureCommandStoryFlags(project, command.body, eventId, warnings);
    }
  }
}

function ensureEventStoryFlags(project: Project, event: GameEvent, warnings: string[]): void {
  ensureCommandStoryFlags(project, event.commands, event.id, warnings);
  for (const page of Array.isArray(event.pages) ? event.pages : []) {
    for (const condition of Array.isArray(page?.conditions) ? page.conditions : []) ensureConditionStoryFlags(project, condition, event.id, warnings);
    ensureCommandStoryFlags(project, page?.commands, event.id, warnings);
  }
}

// (x,y) 주변(또는 자신)에서 통행 가능한 첫 칸을 착지 좌표로 고른다.
export function passableLanding(project: Project, map: GameMap, x: number, y: number): Point | null {
  const candidates: Point[] = [
    { x, y: y + 1 },
    { x, y: y - 1 },
    { x: x + 1, y },
    { x: x - 1, y },
    { x, y },
  ];
  for (const cell of candidates) {
    if (inMapBounds(map, cell.x, cell.y) && isPassable(project, map, cell.x, cell.y)) return cell;
  }
  return null;
}

/**
 * AI 배치 툴 공용 통행 가능 착지 판정.
 *
 * 왜: place_battle_blocker 등 다수 툴이 inMapBounds 만 보고 몬스터를 벽 위에 세웠다.
 * RM2K3 의미상 action 트리거 이벤트(문·간판)는 통행 불가 타일 위에 있어도 되지만,
 * 캐릭터형 이벤트(몬스터·추격자·NPC)와 밟아야 발동하는 트리거는 반드시 통행 가능 칸에 서야 한다.
 *
 * - kind "character" 또는 steppable 트리거: 최종 칸이 isPassable 이어야 한다(반경 3 자동 착지).
 * - kind "interaction": 벽 위 허용, 단 4방향 이웃(또는 자신) 중 하나는 통행 가능해야 한다.
 *   완전히 갇힌 경우에만 반경 3 자동 착지, 그것도 실패하면 ToolError.
 */
export function resolveEventPlacement(
  project: Project,
  map: GameMap,
  x: number,
  y: number,
  options: {
    readonly kind: "character" | "interaction";
    readonly event?: GameEvent;
    readonly from?: Point;
    readonly steppable?: boolean;
    readonly ignoreEventId?: string;
    readonly reserved?: ReadonlySet<string>;
    /**
     * 호출자가 같은 칸의 자동 조사 이벤트(ev_inspect_*)를 displaceAutoInspectEvents 로 걷어낸다.
     * 점유 칸 회피(2026-09-24)가 그 자리표시도 점유로 봐서, 가구 위 상자가 옆 칸으로 밀리고
     * 조사 이벤트는 남았다. 걷어내지 않는 호출자는 켜면 안 된다 — 같은 칸에 겹친다.
     */
    readonly replacesAutoInspect?: boolean;
    readonly label: string;
    readonly code: string;
  },
): { x: number; y: number; adjusted: boolean } {
  const lock = activeToolLockRegion(project);
  const inLock = (cx: number, cy: number): boolean =>
    !lock || lock.mapId !== map.id || (cx >= lock.x && cy >= lock.y && cx < lock.x + lock.width && cy < lock.y + lock.height);
  const mustStandOnPassable = options.kind === "character" || options.steppable === true;
  // Existing-event moves must validate the whole body against the CURRENT draft.
  // A preceding move in the same assistant batch may have consumed this advice.
  if (options.event) {
    const analysis = new EventPlacementAnalysis(project, map);
    for (let radius = 0; radius <= 3; radius++) {
      for (let dy = -radius; dy <= radius; dy++) for (let dx = -radius; dx <= radius; dx++) {
        if (Math.max(Math.abs(dx), Math.abs(dy)) !== radius) continue;
        if (!inLock(x + dx, y + dy)) continue;
        const moved = { ...options.event, x: x + dx, y: y + dy };
        if (!analysis.validDestination(moved, mustStandOnPassable, options.from)) continue;
        return { x: moved.x, y: moved.y, adjusted: radius !== 0 };
      }
    }
    throw new ToolError(
      `${options.label}의 몸·통행·이동·접근 조건을 만족하는 빈 자리가 (${x}, ${y}) 반경 3칸에 없습니다. run_lint 또는 get_map_region으로 현재 점유와 지형을 확인하고 다른 위치를 선택하세요.`,
      { code: options.code, mapId: map.id, x, y },
    );
  }
  const requestedReserved = options.reserved?.has(`${x},${y}`) === true;
  // 같은 칸의 기존 이벤트도 "점유"다 — 조기 반환에서 통행만 보고 넘어가면 새 이벤트가 그 위에
  // 겹쳐 생겨 앞 이벤트가 그림자진다(2026-09-24 몬스터 수집 r2: NPC 위에 ev_starters 가 겹쳐
  // autoplay 의 「첫 파트너 받기」 조사가 NPC 를 집고 실패했다). 조정 경로의 nearestPassableCell 은
  // 이미 점유를 피하므로, 점유 칸 요청은 조정 경로로 보낸다.
  const occupiedRequested = map.events.some((event) => event.id !== options.ignoreEventId && event.x === x && event.y === y
    && !(options.replacesAutoInspect === true && isAutoInspectEvent(event)));
  // 사람(character)은 걸어 와 말을 걸 수 있어야 한다 — 통행 칸이어도 입구에서 닿지 않는 덤불 주머니면 근처 닿는 칸으로 옮긴다
  // (2026-10-31 이세계 고딩 왕도 근위병). 입구가 없는 새 맵은 판단 보류(npcStandReach 가 null).
  const unreachablePerson = options.kind === "character" && !options.steppable && !(npcStandReach(project, map)?.talkable(x, y) ?? true);
  const keepRequested = !requestedReserved && !occupiedRequested && !unreachablePerson && inLock(x, y);
  if (keepRequested && isPassable(project, map, x, y)) return { x, y, adjusted: false };
  if (keepRequested && !mustStandOnPassable && passableLanding(project, map, x, y)) return { x, y, adjusted: false };
  const landing = nearestPassableCell(project, map, x, y, 3, options.ignoreEventId, options.reserved);
  if (!landing) {
    throw new ToolError(
      `${options.label}을 놓을 통행 가능 칸이 없습니다: (${x}, ${y}) 주변 반경 3칸까지 전부 통행 불가입니다. get_map_region으로 지형을 확인하세요.`,
      { code: options.code, mapId: map.id, x, y },
    );
  }
  return { x: landing.x, y: landing.y, adjusted: landing.x !== x || landing.y !== y };
}

/** place_npc 와 같은 문구의 자동 조정 경고. */
export function placementAdjustedWarning(label: string, from: Point, to: Point): string {
  return `${label} 위치 자동 조정: (${from.x}, ${from.y}) → (${to.x}, ${to.y})`;
}

/** 밟아서 발동하는 트리거인가(touch/playerTouch + priority !== "same"). */
function isSteppableTrigger(trigger: Trigger | undefined, priority: EventPage["priority"] | undefined): boolean {
  if (trigger?.kind !== "touch" && trigger?.kind !== "playerTouch") return false;
  return priority !== "same";
}

/** 이벤트 본체/페이지 중 하나라도 밟아서 발동하면 steppable 로 본다. */
function eventIsSteppable(event: GameEvent): boolean {
  if ((event.pages ?? []).some((page) => isSteppableTrigger(page.trigger, page.priority))) return true;
  if ((event.pages ?? []).length > 0) return false;
  return isSteppableTrigger(event.trigger, undefined);
}

const PLACEMENT_AUTOLAND_HINT = "통행 불가 칸이면 근처(반경 3) 통행 가능 칸으로 자동 착지한다.";

const NATIVE_PAGE_REPAIR_EXAMPLE = {
  mapId: "existing_map_id",
  event: {
    id: "existing_event_id",
    pages: [{
      conditions: [],
      graphic: { transparent: true },
      commands: [{ kind: "choices", options: [
        { text: "Continue", branch: [
          { kind: "changeItem", itemId: "existing_item_id", op: "-=", amount: 1 },
          { kind: "triggerEnding", endingId: "defined_ending_id" },
        ] },
        { text: "Cancel", branch: [] },
      ] }],
    }],
  },
};

/**
 * 페이지가 있는 이벤트는 런타임이 page.commands/page.trigger 만 실행한다(playSceneInterpreter `page?.commands ?? event.commands`).
 * pages 없이 최상위 commands/trigger 만 보낸 패치를 그대로 저장하면 OK 를 돌려주고 아무것도 실행되지 않는다
 * (2026-09-23 추리 도그푸딩: 증거 3개가 전부 이렇게 사라졌다). 페이지가 하나면 그 페이지로 옮기고,
 * 여럿이면 어느 페이지인지 추측하지 않고 거부한다.
 */
function routeRootCommandsIntoPage(
  event: GameEvent,
  patch: Partial<GameEvent>,
  existing: GameEvent | undefined,
  warnings: string[],
): void {
  const has = (key: keyof GameEvent) => Object.prototype.hasOwnProperty.call(patch, key);
  const pages = event.pages ?? [];
  if (has("pages") && pages.length > 0 && Array.isArray(patch.commands) && patch.commands.length > 0) {
    // pages 와 최상위 commands 를 같이 보내고 페이지에는 명령을 안 넣은 경우 — 회상 스토리 도그푸딩에서 「메멘토 3개를
    // 모으면 열리는 문」이 이렇게 저장돼 조건 페이지는 비고 다음 기억으로 가는 transfer 는 최상위에 묻혔다(도달 불가).
    const empty = pages.filter((page) => !Array.isArray(page.commands) || page.commands.length === 0);
    if (empty.length === 1) {
      const index = pages.indexOf(empty[0]!);
      event.pages = pages.map((page, i) => i === index ? { ...page, commands: structuredClone(patch.commands!) } : page);
      event.commands = structuredClone(existing?.commands ?? []);
      warnings.push(`최상위 commands → 명령이 비어 있던 pages[${index}] 로 옮김 (페이지가 있는 이벤트는 페이지 명령만 실행된다)`);
      return;
    }
    throw new ToolError(
      `이벤트 '${event.id}'에 pages 와 최상위 commands 를 함께 보냈습니다 — 페이지가 있으면 최상위 commands 는 실행되지 않습니다. ` +
      (empty.length === 0 ? "모든 페이지에 이미 명령이 있어 어디에 둘지 모릅니다. " : `명령이 빈 페이지가 ${empty.length}개라 어디에 둘지 모릅니다. `) +
      "명령을 해당 pages[].commands 에 넣으세요.",
      { code: "invalid-args" },
    );
  }
  if (pages.length === 0) {
    // 2026-09-24 회상 스토리: 기억의 문을 {commands, conditions} 만으로 만들어 페이지가 0장이었다.
    // 런타임은 페이지 조건을 안 보고, 페이지가 없으면 priority 기본값 same 이라 그 칸을 처음부터 막는다.
    const movesCommands = has("commands") && Array.isArray(patch.commands) && patch.commands.length > 0;
    const rawConditions = (patch as { conditions?: unknown }).conditions;
    const pageConditions = Array.isArray(rawConditions)
      ? rawConditions.filter((entry): entry is EventPageCondition => Boolean(entry) && typeof entry === "object" && !Array.isArray(entry))
      : [];
    if (movesCommands || pageConditions.length > 0) {
      const page: Partial<EventPage> = {
        id: `${event.id}_page`,
        commands: movesCommands ? structuredClone(patch.commands!) : [],
        ...(pageConditions.length > 0 ? { conditions: structuredClone(pageConditions) } : {}),
        ...(has("trigger") && patch.trigger ? { trigger: structuredClone(patch.trigger) } : {}),
      };
      event.pages = [page as EventPage];
      event.commands = structuredClone(existing?.commands ?? []);
      delete (event as { conditions?: unknown }).conditions;
      fillRequiredPageFields(event, page, `${event.id}_page`, warnings);
      const moved = [movesCommands ? "commands" : "", pageConditions.length > 0 ? "conditions" : ""].filter(Boolean).join("·");
      warnings.push(
        `pages 없이 보낸 최상위 ${moved} 를 pages[0] 으로 만들었습니다 — 페이지가 없으면 스위치 조건은 무시되고 이벤트가 그 칸을 막습니다.`,
      );
    }
    return;
  }
  if (has("pages")) return;
  // 빈 배열은 옮기지 않는다 — 이름만 바꾸려는 패치가 흔히 commands:[] 를 같이 보내는데, 그걸 옮기면 페이지 대사가 지워진다.
  const movesCommands = has("commands") && Array.isArray(patch.commands) && patch.commands.length > 0;
  const movesTrigger = has("trigger") && patch.trigger !== undefined;
  if (!movesCommands && !movesTrigger) return;
  if (pages.length > 1) {
    if (!movesCommands) {
      warnings.push(`최상위 trigger 는 페이지가 있는 이벤트에서 실행되지 않습니다 — 페이지별 trigger 는 pages 로 보내세요 (페이지 ${pages.length}개)`);
      return;
    }
    throw new ToolError(
      `이벤트 '${event.id}'에는 페이지가 ${pages.length}개(${pages.map((page) => page.id).join(", ")}) 있어 최상위 commands 는 실행되지 않습니다. ` +
      "바꿀 페이지의 commands 를 event.pages 에 담아 보내세요 — pages 는 배열 전체 교체이므로 유지할 페이지도 모두 포함하세요. get_event 로 현재 페이지를 먼저 읽으세요.",
      { code: "invalid-args" },
    );
  }
  const page = { ...pages[0]! };
  if (movesCommands) page.commands = structuredClone(patch.commands!);
  if (movesTrigger) page.trigger = structuredClone(patch.trigger!);
  event.pages = [page];
  event.commands = structuredClone(existing?.commands ?? []);
  if (existing?.trigger) event.trigger = structuredClone(existing.trigger);
  const moved = [movesCommands ? "commands" : "", movesTrigger ? "trigger" : ""].filter(Boolean).join("·");
  warnings.push(`최상위 ${moved} → pages[0] 로 옮김 (페이지가 있는 이벤트는 페이지 명령만 실행된다)`);
}

function hasUncompiledScript(value: unknown, depth = 0): boolean {
  if (depth > 128 || !value || typeof value !== "object") return false;
  if (Array.isArray(value)) return value.some((item) => hasUncompiledScript(item, depth + 1));
  const record = value as Record<string, unknown>;
  if (record.kind === "script" && typeof record.source === "string" && record.source.trim() && (typeof record.compiled !== "string" || !record.compiled.trim())) {
    return true;
  }
  return Object.values(record).some((child) => hasUncompiledScript(child, depth + 1));
}

function prepareScriptCompilerIfNeeded(args: Record<string, unknown>): Promise<void> {
  return hasUncompiledScript(args) ? prepareScriptCompiler() : Promise.resolve();
}

function compileUncompiledScriptsInList(project: Project, mapId: string, value: unknown, label: string, depth = 0): void {
  if (depth > 24 || !Array.isArray(value)) return;
  for (let i = 0; i < value.length; i += 1) {
    const raw = value[i];
    if (!raw || typeof raw !== "object" || Array.isArray(raw)) continue;
    const record = raw as Record<string, unknown>;
    const here = `${label}[${i}]`;
    if (record.kind === "script" && typeof record.source === "string" && record.source.trim() && (typeof record.compiled !== "string" || !record.compiled.trim())) {
      const result = compileScript(record.source, { project, mapId });
      if (!result.ok || !result.compiled) {
        const errors = result.diagnostics.filter((diagnostic) => diagnostic.severity === "error");
        throw new ToolError(
          `${here}: script did not compile:\n${formatScriptDiagnostics(errors.length ? errors : result.diagnostics)}`,
          { code: "script-compile-error" },
        );
      }
      const fields = scriptCommandFields(
        record.source,
        result,
        typeof record.name === "string" ? record.name : undefined,
        record.explanation as import("@/project/script/types").ScriptExplanation | undefined,
      );
      value[i] = { ...(typeof record.id === "string" ? { id: record.id } : {}), ...fields };
      continue;
    }
    for (const [key, child] of Object.entries(record)) {
      if (!Array.isArray(child) || child.length === 0) continue;
      if (key === "options" || key === "choices" || key === "items" || key === "answers") {
        child.forEach((option, optionIndex) => {
          if (option && typeof option === "object" && !Array.isArray(option)) {
            const optRecord = option as Record<string, unknown>;
            for (const branchKey of ["branch", "commands", "then", "actions"] as const) {
              if (Array.isArray(optRecord[branchKey])) {
                compileUncompiledScriptsInList(project, mapId, optRecord[branchKey], `${here}.${key}[${optionIndex}].${branchKey}`, depth + 1);
              }
            }
          }
        });
      } else if (child[0] && typeof child[0] === "object" && typeof (child[0] as Record<string, unknown>).kind === "string") {
        compileUncompiledScriptsInList(project, mapId, child, `${here}.${key}`, depth + 1);
      }
    }
  }
}

function compileUncompiledScriptsInEvent(project: Project, mapId: string, event: GameEvent): void {
  if (!scriptCompilerReady()) return;
  if (event.commands && !Array.isArray(event.commands) && typeof event.commands === "object") {
    event.commands = [event.commands as unknown as Command];
  }
  if (event.commands) compileUncompiledScriptsInList(project, mapId, event.commands, `${event.id}.commands`);
  for (const page of event.pages ?? []) {
    if (page.commands && !Array.isArray(page.commands) && typeof page.commands === "object") {
      page.commands = [page.commands as unknown as Command];
    }
    if (page.commands) compileUncompiledScriptsInList(project, mapId, page.commands, `${event.id}.${page.id}.commands`);
  }
}

const upsertEvent: ToolDefinition = {
  name: "upsert_event",
  description: `${LOW_LEVEL_TOOL_DESCRIPTION_PREFIX} GameEvent를 추가하거나 기존 이벤트를 부분 수정한다. 기존 id이면 입력에 포함한 최상위 필드만 바꾸고, 생략한 pages/commands/graphic/characterId/좌표 등은 보존한다. 기존 이벤트의 페이지 하나에서 그림·대사·조건 같은 칸만 바꿀 때는 patch_event_page 를 쓴다 — pages 는 배열 전체 교체라, 기존 이벤트에 pages 를 보내려면 replacePages:true(페이지 추가·삭제·순서 변경)를 함께 보내야 한다. 빈 배열처럼 명시한 값은 그대로 반영한다. NPC/주민/대화 이벤트 배치는 place_npc, 스케줄만 바꿀 때는 set_npc_schedule을 우선 사용하라. 증거 제시·아이템 보여주기·선물 건네기는 choices+아이템 조건이 아니라 presentItem 명령({kind:'presentItem',prompt,options:[{itemId,branch}],otherwiseBranch,cancelBranch,consume})으로 만든다. 보스전 결과 분기(이기면 스위치 켜기 등)는 선택지 모양 options 가 아니라 battleProcessing{troopId,branchOnResult:true,victoryBranch:[…],defeatBranch,escapeBranch}로 쓴다.`,
  mode: "write",
  prepare: prepareScriptCompilerIfNeeded,
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string" },
      replacePages: { type: "boolean", description: "기존 이벤트의 pages 배열 전체를 교체한다는 표시. 페이지를 추가·삭제·순서 변경할 때만 true. 한 페이지의 칸만 바꿀 때는 patch_event_page." },
      dropWrites: { type: "boolean" },
      event: {
        type: "object",
        description: "GameEvent 추가 또는 부분 수정. id는 항상 필요하고 x/y는 새 이벤트일 때만 필요. 기존 이벤트에서 생략한 최상위 필드는 보존된다. 새 이벤트 좌표가 통행 불가 칸이면 근처(반경 3) 통행 가능 칸으로 자동 착지하고, 기존 이벤트 부분 수정은 좌표를 건드리지 않는다.",
        properties: {
          id: { type: "string" },
          x: { type: "integer" },
          y: { type: "integer" },
          trigger: { type: "object", properties: { kind: { type: "string" } }, additionalProperties: true },
          commands: { type: "array", items: COMMAND_SCHEMA_COMPACT },
          pages: { type: "array", items: NATIVE_EVENT_PAGE_SCHEMA },
        },
        // 나머지 GameEvent 필드는 이벤트 shape 검증기가 본다.
        additionalProperties: true,
        required: ["id"],
      },
    },
    required: ["mapId", "event"],
  },
  invalidArgsHint: UPSERT_EVENT_NPC_HINT,
  run(draft, args): ToolExecResult {
    const map = requireMap(draft, args.mapId as string);
    // replacePages 는 인자 표시이지 이벤트 필드가 아니다 — 모델이 event 안에 넣어 보내면(2026-10-07 gemini reward-once)
    // additionalProperties 로 그대로 저장돼 저장본에 남았다. 저장 전에 떼어 낸다.
    const rawPatch = args.event as (Partial<GameEvent> & { replacePages?: unknown }) | undefined;
    let patch: Partial<GameEvent> | undefined = rawPatch && typeof rawPatch === "object" && ("replacePages" in rawPatch || "dropWrites" in rawPatch)
      ? (({ replacePages: _replacePages, dropWrites: _dropWrites, ...rest }) => rest)(rawPatch as Partial<GameEvent> & { replacePages?: unknown; dropWrites?: unknown })
      : rawPatch;
    const dropWrites = args.dropWrites === true || (rawPatch as { dropWrites?: unknown } | undefined)?.dropWrites === true;
    const warnings: string[] = [];
    if (!patch || typeof patch.id !== "string" || !patch.id.trim()) throw new ToolError("event.id(문자열)가 필요합니다.");
    if (patch.commands && !Array.isArray(patch.commands) && typeof patch.commands === "object") {
      patch = { ...patch, commands: [patch.commands as unknown as Command] };
    }
    if (Array.isArray(patch.pages) && patch.pages.some((p) => p && typeof p === "object" && p.commands && !Array.isArray(p.commands) && typeof p.commands === "object")) {
      patch = {
        ...patch,
        pages: patch.pages.map((p) =>
          p && typeof p === "object" && p.commands && !Array.isArray(p.commands) && typeof p.commands === "object"
            ? { ...p, commands: [p.commands as unknown as Command] }
            : p,
        ),
      };
    }
    // transfer 는 m2Command 가 아니다 — direction·fade 는 명령 바로 아래에 둔다. `fields` 에 넣으면 조용히 무시돼 변경이 사라진다
    // (실측 2026-10-13: 「출입구 방향을 맞춰줘」가 fields:{direction} 로 저장돼 방향이 그대로였다).
    const misplaced = (node: unknown): boolean => Array.isArray(node)
      ? node.some(misplaced)
      : !!node && typeof node === "object" && (((node as { kind?: unknown }).kind === "transfer" && "fields" in (node as object)) || Object.values(node as object).some(misplaced));
    if (misplaced(patch)) throw new ToolError("transfer 명령에는 fields 가 없습니다. direction(up/down/left/right/retain)·fade·mapId·x·y 를 명령 바로 아래에 직접 적으세요.", { code: "invalid-args" });
    // changeTile 은 모르는 키(tileId·map 등)를 조용히 버리면 변경이 사라진다 — 입력 단계에서 거절하고 맞는 이름을 알려 준다.
    const changeTileIssues = collectChangeTileCommands(patch).flatMap((command, index) => changeTileProblems(command, readOnlyTilesetsView(draft)).map((problem) => `changeTile #${index + 1}: ${problem}`));
    if (changeTileIssues.length > 0) {
      throw new ToolError(`${changeTileIssues.join(" / ")} — ${CHANGE_TILE_USAGE}`, { code: "invalid-args" });
    }
    // A trigger describes when to run; commands belong beside it. Do this on the
    // incoming patch before normalization can turn an omitted command list into [].
    const commandOwners = [
      { path: "event", value: patch },
      ...(Array.isArray(patch.pages) ? patch.pages.map((page, index) => ({ path: `event.pages[${index}]`, value: page })) : []),
    ];
    for (const { path, value } of commandOwners) {
      const trigger = value?.trigger;
      if (trigger && typeof trigger === "object" && Object.prototype.hasOwnProperty.call(trigger, "commands")) {
        throw new ToolError(
          `${path}.trigger.commands는 지원하지 않습니다. 명령을 ${path}.commands로 옮기세요. ` +
          '예: {"trigger":{"kind":"playerTouch"},"commands":[{"kind":"transfer","mapId":"조회한 맵 ID","x":1,"y":1}]}',
          { code: "invalid-args" },
        );
      }
    }
    // Only inspect submitted pages: unrelated partial updates must neither compile
    // nor rewrite old content, including legacy SimplePage-shaped properties.
    for (const [index, page] of (Array.isArray(patch.pages) ? patch.pages : []).entries()) {
      if (!page || typeof page !== "object" || Array.isArray(page)) continue;
      const unsupported = ["choices", "lines", "showText", "messages", "text", "face"]
        .filter(key => Object.prototype.hasOwnProperty.call(page, key));
      for (const key of ["query", "textureKey", "characterIndex"]) {
        if (page.graphic && Object.prototype.hasOwnProperty.call(page.graphic, key)) unsupported.push(`graphic.${key}`);
      }
      if (unsupported.length > 0) {
        throw new ToolError(
          `event.pages[${index}]: ${unsupported.join(", ")}는 SimplePage 전용이며 upsert_event에서 실행되지 않습니다. ` +
          "기존 페이지/명령을 보존하면서 대사는 commands의 text, 선택은 choices.options[].branch, 얼굴은 changeFace, 그림은 graphic.sprite로 바꾸세요. " +
          "pages는 배열 전체 교체이므로 유지할 페이지도 모두 포함하세요. 고수준 페이지는 place_npc/make_villager를 사용하세요. 네이티브 부분 수정 예시: " + JSON.stringify(NATIVE_PAGE_REPAIR_EXAMPLE),
          { code: "invalid-args" },
        );
      }
      // movement 의 모르는 키(movement.patrol·pursuit.patrol)는 저장돼도 실행기가 읽지 않는다 — 바뀐 movement 만 거절한다
      // (그대로 돌려보낸 옛 페이지의 옛 키는 건드리지 않는다, J54).
      const priorMovement = map.events.find((entry) => entry.id === patch.id)?.pages?.[index]?.movement;
      const movementProblems = jsonEqual((page as { movement?: unknown }).movement, priorMovement) ? [] : movementKeyProblems((page as { movement?: unknown }).movement, `event.pages[${index}].movement`);
      if (movementProblems.length) throw new ToolError(movementKeyRejectMessage(movementProblems), { code: "invalid-args" });
      const keyFindings = pageKeyFindings(page, `event.pages[${index}]`);
      if (keyFindings.reject.length > 0) throw new ToolError(pageKeyRejectMessage(keyFindings.reject), { code: "invalid-args" });
      if (keyFindings.warn.length > 0) warnings.push(pageKeyWarning(keyFindings.warn));
      // 유니온 밖 값은 저장됐다가 플레이어가 처음 조사하는 순간 런타임 exhaustiveness trips 를
      // 때려 씬이 죽는다(2026-09-24 갤러리 도그푸딩: 모델이 32페이지에 "none" 을 넣어 브라우저 완주가 막힘).
      // args 는 위에서 Partial<GameEvent> 로 캐스팅된 입력이라 런타임 값이 유니온을 어길 수 있다 — includes 로 실제 값을 본다.
      const animationType = page.animationType;
      if (animationType !== undefined && !EVENT_ANIMATION_TYPES.includes(animationType)) {
        throw new ToolError(
          `event.pages[${index}].animationType ${JSON.stringify(animationType)} 는 알 수 없는 값이다 — 유효값: ${EVENT_ANIMATION_TYPES.join(", ")}. ` +
          "멈춰 있는 대상은 fixedGraphic, 걸어 다니는 기본은 normal.",
          { code: "invalid-args" },
        );
      }
    }
    const existing = map.events.find((entry) => entry.id === patch.id);
    let event: GameEvent;
    let adjusted = false;
    if (existing) {
      event = {
        ...structuredClone(existing),
        ...structuredClone(patch),
        id: existing.id,
      } as GameEvent;
      const preserved = ["x", "y", "trigger", "commands", "pages", "characterId"]
        .filter((key) => !Object.prototype.hasOwnProperty.call(patch, key));
      if (preserved.length > 0) {
        warnings.push(`기존 이벤트 부분 병합: 생략 필드 보존 (${preserved.join(", ")})`);
      }
    } else {
      if (typeof patch.x !== "number" || typeof patch.y !== "number") {
        throw new ToolError("새 이벤트에는 event.x/y(숫자)가 필요합니다.");
      }
      event = structuredClone(patch) as GameEvent;
      if (!event.trigger) event.trigger = { kind: "action" };
      // 최상위 commands·conditions·trigger 를 먼저 한 번만 페이지로 승격해 중복 라우팅·조건 손실을 막는다.
      routeRootCommandsIntoPage(event, patch, undefined, warnings);
      // 막힌 문·계단·입구 그림 칸 위에 접촉 이동(transfer) 이벤트를 직접 깔면(priority 미지정 또는 "below"),
      // steppable 판정으로 옆 맨바닥으로 튕기지 않게 부딪힘 문(priority:"same" + overlapForbidden:true)으로 자동 승격한다.
      const requested: Point = { x: event.x, y: event.y };
      const roDoorView = readOnlyTilesetsView(draft);
      if (inMapBounds(map, requested.x, requested.y)
        && !isPassable(draft, map, requested.x, requested.y)
        && (isEntranceArt(roDoorView, map, requested.x, requested.y) || isDoorArtCell(roDoorView, map, requested.x, requested.y))) {
        if (Array.isArray(event.pages) && event.pages.length > 0) {
          let promoted = false;
          for (const pg of event.pages) {
            const tk = pg.trigger?.kind;
            const pageHasTransfer = JSON.stringify(pg.commands ?? []).includes('"kind":"transfer"');
            if (pageHasTransfer && (tk === "playerTouch" || tk === "touch") && (pg.priority !== "same" || pg.overlapForbidden !== true)) {
              pg.priority = "same";
              pg.overlapForbidden = true;
              promoted = true;
            }
          }
          if (promoted) {
            warnings.push(`막힌 입구 그림 칸 (${requested.x},${requested.y}) 위의 접촉 이동 이벤트를 부딪힘 문(priority:'same', overlapForbidden:true)으로 자동 보정했습니다.`);
          }
        }
      }
      // 새 이벤트만 착지 보정한다 — 부분 병합에서 기존 이벤트를 옮기면 저작 의도가 조용히 깨진다.
      if (inMapBounds(map, requested.x, requested.y)) {
        const placement = resolveEventPlacement(draft, map, requested.x, requested.y, {
          kind: "interaction",
          steppable: eventIsSteppable(event),
          ignoreEventId: event.id,
          label: `이벤트 '${event.id}'`,
          code: "upsert-event-impassable",
        });
        event.x = placement.x;
        event.y = placement.y;
        adjusted = placement.adjusted;
        if (adjusted) warnings.push(placementAdjustedWarning(`이벤트 '${event.id}'`, requested, placement));
      }
    }
    if (existing) routeRootCommandsIntoPage(event, patch, existing, warnings);
    // 페이지·명령을 통째로 다시 쓰며 빠진 상태 쓰기 가운데 다른 어디서도 쓰지 않는데 무엇이 읽는 것은 지킨다(keptWrites.ts).
    const keptWrites = existing && ("pages" in patch || "commands" in patch) ? droppedNeededWrites(draft, map.id, existing, event) : [];
    if (keptWrites.length && !dropWrites) { restoreKeptWrites(event, keptWrites); warnings.push(keptWritesNote(keptWrites)); }
    else if (keptWrites.length) warnings.push(droppedWritesNote(keptWrites));
    applyEventLevelGraphic(draft, map, event, patch, warnings);
    if ((event.placementRole === "npc" || Boolean(event.characterId?.trim()))
      && (event.pages ?? []).some((page) => !page.graphic?.transparent && page.graphic?.sprite !== undefined)
      && inMapBounds(map, event.x, event.y)) {
      const snapped = nearestPassableCell(draft, map, event.x, event.y, 3, event.id);
      if (snapped && (snapped.x !== event.x || snapped.y !== event.y)) {
        event.x = snapped.x;
        event.y = snapped.y;
        adjusted = true;
      }
    }
    // 새로 만든 action 조사 이벤트가 그림 없이(투명/빈 graphic) 맨바닥에 놓이면 플레이어가 찾을 수 없다 — nearSparkle(+빈 바닥이면 상시 glow)을 자동 부여하고 안내한다.
    if (!existing && Array.isArray(event.pages) && event.pages.length > 0) {
      let sparkled = false;
      const onWalkableFloor = inMapBounds(map, event.x, event.y) && isPassable(draft, map, event.x, event.y);
      for (const pg of event.pages) {
        const tk = pg.trigger?.kind;
        if (tk !== "action") continue;
        const cmds = pg.commands ?? [];
        if (cmds.length === 0) continue;
        const body = JSON.stringify(cmds);
        if (body.includes('"kind":"transfer"')) continue;
        const g = (pg.graphic ?? {}) as { transparent?: boolean; sprite?: unknown; appearanceId?: unknown; tileId?: number };
        // runtimeEventState.ts 는 graphic.sprite / appearanceId 만 그린다(graphic.tileId 는 런타임에서 그려지지 않는다).
        const hasVisibleGraphic = g.transparent !== true && Boolean(g.sprite || g.appearanceId);
        // 통행 불가 칸(가구·벽·문 타일) 위의 이벤트는 타일 자체가 그림이므로 반짝임을 억지로 달지 않는다(맨바닥만).
        if (onWalkableFloor && !hasVisibleGraphic && !pg.nearSparkle && !pg.glow) {
          pg.nearSparkle = { radius: 2 };
          pg.glow = { color: "#ffd875", radius: 1 };
          sparkled = true;
        }
      }
      if (sparkled) {
        warnings.push(`이벤트 '${event.name || event.id}'에 런타임에 그려지는 sprite/appearanceId가 없어(참고: graphic.tileId는 런타임에서 표시되지 않음) ${onWalkableFloor ? "상시 빛무리(glow)와 " : ""}nearSparkle(radius:2)을 자동 부여했습니다. 표지판·소품은 맵에 타일/소품을 직접 찍거나 graphic.sprite를 지정하세요.`);
      }
    }
    // 기존 투명 조사 지점(그림 없는 action 페이지뿐)이나 통행 불가 칸(가구·벽·문 타일) 위의 새 이벤트는 타일이 그림이다.
    const tileHotspot = existing
      ? (existing.pages ?? []).some((page) => page.trigger?.kind === "action") && !(existing.pages ?? []).some((page) => page.graphic?.sprite !== undefined)
      : inMapBounds(map, event.x, event.y) && !isPassable(draft, map, event.x, event.y);
    if (tileHotspot) TILE_HOTSPOT_EVENTS.add(event);
    const previousLook = existing && "pages" in patch ? eventLook(existing) : undefined;
    if (previousLook) PREVIOUS_EVENT_LOOK.set(event, previousLook);
    assertEventShape(event, warnings, existing ? patch : event, draft, map.id);
    // place_npc 와 같은 규칙: 새로 쓴 페이지가 켜거나 기다리는 스위치·변수를 등록한다. 없으면 도구는 ok 를
    // 돌려준 뒤 커밋 참조 검증이 `switchId가 존재하지 않습니다` 로 쓰기 전체를 반려했다(2026-09-24 오프닝 컷신).
    if (!existing || "pages" in patch || "commands" in patch) ensureEventStoryFlags(draft, event, warnings);
    if (!existing || "pages" in patch || "commands" in patch) assertEventPartyActorReferences(draft, event);
    const declaredFlags = declaredFlagsWarning(declareReferencedFlags(draft, event));
    if (declaredFlags) warnings.push(declaredFlags);
    const advisory = isToolAdvisoryEnabled(draft);
    const shadowedBefore = advisory ? projectSetterShadowedPages(readOnlyProjectView(draft)) : undefined;
    const outcome = upsertEventIntoMap(map, event);
    warnings.push(...unwrittenSwitchGateWarnings(draft, event));
    if (shadowedBefore) {
      for (const [key, hit] of projectSetterShadowedPages(readOnlyProjectView(draft))) if (!shadowedBefore.has(key)) warnings.push(hit.message);
    }
    const stored = map.events.find((candidate) => candidate.id === event.id) ?? event;
    const beforeReliefX = stored.x;
    const beforeReliefY = stored.y;
    const passage = passageBlockWarning(readOnlyProjectView(draft), map, stored);
    if (passage) warnings.push(passage);
    if (stored.x !== beforeReliefX || stored.y !== beforeReliefY) adjusted = true;
    if (map.disableSave && JSON.stringify(event.pages ?? []).includes('"kind":"openSaveMenu"')) {
      warnings.push(`${map.name} 은(는) 저장 금지 맵이라 이 이벤트의 저장 메뉴(openSaveMenu)에서도 저장할 수 없습니다 — 저장 장소라면 set_map_properties 로 이 맵의 저장 금지를 끄세요(메뉴 저장만 막는 기능이 아닙니다).`);
    }
    const unsupportedCommands = countLimitedRuntimeSupportCommandsForEvent(event);
    return {
      summary: `${map.name}에 이벤트 '${event.id}' ${outcome === "added" ? "추가" : "수정"} — 런타임 제한 커맨드 ${unsupportedCommands}건${adjusted ? ` — 위치 자동 조정 (${event.x}, ${event.y})` : ""}`,
      data: { eventId: event.id, unsupportedCommands, x: event.x, y: event.y, adjusted, ...(keptWrites.length ? { [dropWrites ? "droppedWrites" : "carriedWrites"]: keptWrites.map((k) => k.key) } : {}) },
      ...(warnings.length > 0 ? { warnings } : {}),
    };
  },
};


// 같은 맵·근접 칸에 비슷한 이름의 NPC가 있으면 새로 만들지 않고 기존 id 재사용(중복 상인 thrash 방지).
function isShopRoleNpcName(name: string): boolean {
  return /상점\s*주인|잡화\s*상|잡화점|가게\s*주인|상인|merchant|shopkeeper|shop\s*owner/u.test(name.trim());
}

/**
 * 문·문 앞 발판·이동 칸은 NPC 가 아니다. 2026-09-24 JRPG 도그푸딩: 집 문 발판(`<문>_step`, 페이지 이름
 * 「무기 상인의 집 문」)이 이름의 「상인」 때문에 상인 NPC 로 재사용돼 덮어써졌다 — 문은 돌아다니는 상인이 되고
 * 집에 들어갈 수 없게 됐다. 모든 페이지가 접촉 발동이거나 이동·연결 명령을 담은 이벤트는 합치지 않는다.
 */
function isNpcMergeCandidate(event: GameEvent): boolean {
  const pages = event.pages ?? [];
  if (event.id.endsWith("_step") || /문$|door$/iu.test(event.name?.trim() ?? pages[0]?.name?.trim() ?? "")) return false;
  if (pages.length === 0) return event.trigger?.kind !== "playerTouch";
  if (pages.every((page) => page.trigger?.kind === "playerTouch" || page.trigger?.kind === "eventTouch")) return false;
  const relay = (commands: readonly Command[]) => commands.some((command) => command.kind === "transfer" || command.kind === "callMapEvent");
  return !pages.every((page) => relay(page.commands ?? []));
}

function findNearbySimilarNpc(
  map: { events: GameEvent[] },
  x: number,
  y: number,
  name: string,
  maxDist = 2,
): GameEvent | undefined {
  const needle = name.trim().toLowerCase().replace(/\s+/g, "");
  if (!needle) return undefined;
  let best: GameEvent | undefined;
  let bestDist = Infinity;
  for (const event of map.events) {
    if (!isNpcMergeCandidate(event)) continue;
    const pageName = event.pages?.[0]?.name?.trim() ?? "";
    const eventName = event.name?.trim() || pageName || event.id;
    const hay = eventName.toLowerCase().replace(/\s+/g, "");
    // 상점/상인/주인 등 역할 유사 또는 부분 일치
    const roleSimilar =
      (isShopRoleNpcName(needle) && isShopRoleNpcName(hay))
      || hay === needle;
    if (!roleSimilar) continue;
    const dist = Math.abs(event.x - x) + Math.abs(event.y - y);
    if (dist > maxDist) continue;
    if (dist < bestDist) {
      best = event;
      bestDist = dist;
    }
  }
  return best;
}

function fitGiantNpcPages(
  draft: Project,
  map: GameMap,
  eventId: string,
  pos: { readonly x: number; readonly y: number },
  pages: EventPage[],
  opts: { readonly allowMove: boolean; readonly schedule?: NpcScheduleEntry[] },
): { x: number; y: number } {
  const giantPageAsset = pages
    .map((pg) => (!pg.graphic.transparent ? findGiantBossCharsetAsset(pg.graphic.sprite?.id) : undefined))
    .find(Boolean);
  if (!giantPageAsset) return { x: pos.x, y: pos.y };
  const lock = activeToolLockRegion(draft);
  const boundsForMap = (targetMapId: string) =>
    lock && lock.mapId === targetMapId
      ? { left: lock.x, top: lock.y, right: lock.x + lock.width - 1, bottom: lock.y + lock.height - 1 }
      : undefined;
  const fit = fitGiantBossPlacement(draft, map, pos, {
    footprint: giantPageAsset.footprint,
    passRows: giantPageAsset.passRows,
    ignoreEventId: eventId,
    allowMove: opts.allowMove,
    maxMoveDist: 4,
    allowedBounds: boundsForMap(map.id),
  });
  let finalPos = { x: fit.x, y: fit.y };
  let effFp = fit.footprint;
  let effRows = fit.passRows;
  let cutsPassage = Boolean(fit.cutsPassage);
  if (opts.schedule?.length) {
    const multiSchedule: NpcScheduleEntry[] = [];
    let allMultiTile = effFp.width > 1 || effFp.height > 1;
    let minMultiRows = effRows;
    if (allMultiTile) {
      for (const entry of opts.schedule) {
        const destMap = draft.maps[entry.at.mapId];
        const sFit = destMap
          ? fitGiantBossPlacement(draft, destMap, { x: entry.at.x, y: entry.at.y }, {
              footprint: effFp,
              passRows: minMultiRows,
              ignoreEventId: eventId,
              allowMove: true,
              maxMoveDist: 3,
              allowedBounds: boundsForMap(entry.at.mapId),
            })
          : undefined;
        if (!sFit || (sFit.footprint.width === 1 && sFit.footprint.height === 1)) {
          allMultiTile = false;
          break;
        }
        multiSchedule.push({ ...entry, at: { ...entry.at, x: sFit.x, y: sFit.y } });
        minMultiRows = Math.min(minMultiRows, sFit.passRows);
      }
    }
    if (allMultiTile && multiSchedule.length === opts.schedule.length) {
      effRows = minMultiRows;
      opts.schedule.splice(0, opts.schedule.length, ...multiSchedule);
    } else {
      effFp = { width: 1, height: 1 };
      effRows = 1;
      const unitPosFit = fitGiantBossPlacement(draft, map, pos, {
        footprint: effFp,
        passRows: 1,
        ignoreEventId: eventId,
        allowMove: opts.allowMove,
        maxMoveDist: 4,
        allowedBounds: boundsForMap(map.id),
      });
      finalPos = { x: unitPosFit.x, y: unitPosFit.y };
      cutsPassage = Boolean(unitPosFit.cutsPassage);
      const unitSchedule: NpcScheduleEntry[] = opts.schedule.map((entry) => {
        const destMap = draft.maps[entry.at.mapId];
        if (!destMap) return entry;
        const uFit = fitGiantBossPlacement(draft, destMap, { x: entry.at.x, y: entry.at.y }, {
          footprint: effFp,
          passRows: 1,
          ignoreEventId: eventId,
          allowMove: true,
          maxMoveDist: 3,
          allowedBounds: boundsForMap(entry.at.mapId),
        });
        if (uFit.cutsPassage) cutsPassage = true;
        return { ...entry, at: { ...entry.at, x: uFit.x, y: uFit.y } };
      });
      opts.schedule.splice(0, opts.schedule.length, ...unitSchedule);
    }
  }
  for (const pg of pages) {
    if (!pg.graphic.transparent && findGiantBossCharsetAsset(pg.graphic.sprite?.id)) {
      pg.graphic = { ...pg.graphic, scale: pg.graphic.scale ?? 1, scaleMode: pg.graphic.scaleMode ?? "auto" };
      const curW = pg.footprint?.width ?? effFp.width;
      const curH = pg.footprint?.height ?? effFp.height;
      const nextFp = { width: Math.min(curW, effFp.width), height: Math.min(curH, effFp.height) };
      const curRows = pg.passRows ?? curH;
      pg.footprint = nextFp;
      pg.passRows = Math.min(curRows, effRows, nextFp.height);
      if (cutsPassage) pg.overlapForbidden = false;
    }
  }
  return finalPos;
}

const placeNpc: ToolDefinition = {
  name: "place_npc",
  description:
    `${PLACE_NPC_OBJECT_GIMMICK_HINT} NPC 이벤트를 배치한다. 쓰기 전 find_events/get_event/get_story_state 로 기존 NPC·플래그를 읽고, 상태별 페이지(기본 + 조건이 다른 뒤 페이지)로 구성하라.  페이지는 조건이 서로 다른 상태 변형이어야 한다 — 한 줄 인사 한 페이지만 놓고 끝내지 말 것. graphic 은 query 로 외형을 고르고 생략하면 villager 기본. 물 위·통행 불가 칸 금지. 상점 NPC 는 make_villager({shop}) 1회 또는 이 툴 1회 — 같은 역할을 중복 배치하지 말 것. 순찰·시간표는 set_npc_schedule, 재고는 set_shop_stock.`
    + "한 줄 인사만 놓고 끝내지 마라. graphic은 {query} 또는 {textureKey,characterIndex}. query는 기존 별칭(villager|people|npc|human|사람|주민|actor|hero|animal|monster)과 자유 질의를 허용한다: 예 '할머니', 'old woman', '노인 남성'. "
    + "pages는 SimplePage로 EventPage로 컴파일된다. 페이지마다 name/graphic/conditions 를 줄 수 있다. 호감/선물은 characterId 를 명시. "
    + "**대사가 있으면 charset에 대응하는 faceset changeFace를 자동 삽입**한다(page.face로 덮어쓰기 가능). page.conditions 단수 객체/null, page.commands 단수 객체, command→kind alias는 warning과 함께 정규화한다. 통행 불가/점유 칸이면 근처 통행 가능 칸으로 자동 착지한다. 사람은 차도·횡단보도·선로 한가운데 세우지 않는다 — 보도·가게 안·벤치 옆·카운터 뒤·문 앞에 세우고, 하나뿐인 출구 길목에는 세우거나 배회시키지 않는다(끝맺음 검사가 짚는다). "
    + "상점·여관 주인은 카운터 뒤 칸(카운터 윗면 칸)에 세워라: 카운터·탁자 칸은 카운터 속성(set_tile_rules counter, 손 도트 실내·버들항의 카운터/탁자/책상 칸은 기본으로 켜짐)이라 주인공이 카운터 앞에서 마주 보고 조사하면 너머 사람에게 말이 걸린다(연속 카운터 2칸까지). 카운터 앞 칸이 주인공이 설 수 있는 바닥인지 확인하라. "
    + "guide:'action-controls'는 예외: pages 없이 실제 키 계약의 조작 안내 한 페이지만 만든다. 맵마다 같은 안내를 재사용하며 재시도 시 기존 위치를 유지한다. 명시 id가 우선한다.",
  mode: "write",
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string" },
      x: { type: "integer", description: "배치 칸 x. x,y 대신 home:{x,y} 도 받는다." },
      y: { type: "integer", description: "배치 칸 y." },
      home: {
        type: "object", description: "make_villager 와 같은 모양의 배치 칸 {x,y} — x,y 를 줬으면 생략.",
        properties: { x: { type: "integer" }, y: { type: "integer" } },
      },
      name: { type: "string" },
      graphic: GRAPHIC_SPEC_SCHEMA,
      role: { type: "string", maxLength: 80, description: "이 사람이 누구인지(역할·생김새, 예: 은퇴한 기사, 꽃집 소녀, 무기점 주인). 이름이 고유 이름(게오르크)이면 꼭 준다 — 그림이 역할과 맞는지 판정해 맞지 않으면 실행 끝에 걷기 칩과 얼굴을 새로 만든다." },
      face: FACE_SCHEMA,
      movement: { type: "string", enum: ["fixed", "random", "approach"], description: "자율 이동. 생략 시 이름 아키타입 추론: 배회형(아이·행상·동물)→random, 추격형(추격자·매복)→approach, 고정 거점(상점 주인·문지기·간판·안내판·동상)→fixed, 표지가 없으면 random(배회). 명시가 추론보다 우선." },
      pages: {
        type: "array",
        description:
          "상태별 SimplePage[]. 페이지 1=조건 없는 기본, 뒤 페이지는 서로 다른 conditions(switch/selfSwitch/timePhase/friendshipAtLeast 등). 조건 없는 페이지를 여러 장 만들지 마라.",
        items: SIMPLE_PAGE_SCHEMA,
      },
      id: { type: "string" },
      guide: { type: "string", enum: ["action-controls"], description: "키 바인딩 정본의 조작 안내 한 페이지. pages 대신 사용하며 맵별 고정 ID로 재사용한다." },
      characterId: { type: "string", description: "공유 호감/선물 키. 호감 페이지를 쓰면 필수. 생략 시 호감 조건/커맨드가 있으면 이름에서 할당" },
      talkFriendship: { type: "boolean", description: "true 면 이 NPC 와 action 대화를 끝낼 때마다 하루 한 번 호감이 오른다(characterId 가 없으면 이름에서 할당). 연애·관계 게임의 기본 호감 통로. 선언 밖 인물 옵션은 거부되니 make_villager 를 써라." },
    },
    // x,y 또는 home 중 하나 — 스키마 required 로 두면 make_villager 모양(home)으로 부른 호출이 Pi 검증에서
    // 통째로 거부됐다(2026-09-24 JRPG ember-4: 상점 NPC 넷이 전부 「x,y is required」). run 에서 둘 중 하나를 요구한다.
    required: ["mapId", "name"],
  },
  invalidArgsHint: "대화 NPC는 pages:[{lines:[원래 대사]}]가 필수입니다. dialogue.text는 pages의 lines로 옮기세요. 오브젝트 기믹을 만들려는 경우에만 place_chest/place_storage_chest/place_savepoint를 사용하세요.",
  invalidArgsRepair(args) {
    const dialogue = args.dialogue;
    if (args.pages !== undefined || typeof dialogue !== "object" || dialogue === null || Array.isArray(dialogue)) return undefined;
    if (Object.keys(args).some(key => key !== "dialogue" && !(key in (placeNpc.parameters.properties ?? {})))) return undefined;
    if (Object.keys(dialogue).length !== 1 || !("text" in dialogue) || typeof dialogue.text !== "string" || !dialogue.text.trim()) return undefined;
    return { path: "pages", example: [{ lines: [dialogue.text] }] };
  },
  run(draft, args): ToolExecResult {
    const map = requireMap(draft, args.mapId as string);
    const home = args.home && typeof args.home === "object" && !Array.isArray(args.home) ? args.home as { x?: unknown; y?: unknown } : undefined;
    const rawX = args.x ?? home?.x;
    const rawY = args.y ?? home?.y;
    if (!Number.isInteger(rawX) || !Number.isInteger(rawY)) {
      throw new ToolError(`place_npc 에는 배치 칸 x,y(정수) 또는 home:{x,y} 가 필요합니다 — 받은 x=${JSON.stringify(args.x)}, y=${JSON.stringify(args.y)}, home=${JSON.stringify(args.home)}.`, { code: "invalid-args" });
    }
    const requestedX = rawX as number;
    const requestedY = rawY as number;
    const name = args.name as string;
    const actionGuide = args.guide === "action-controls";
    // 2026-09-18 거부 대신 기본값. pages 없는 NPC 를 invalid-args 로 막던 규칙이 한 런에서 4번 나왔다 —
    // 모델은 dialogue.text 를 보내거나 아무 말도 안 붙였고, 그때마다 배치가 통째로 무효였다.
    // dialogue.text 가 있으면 그걸 첫 페이지로 옮기고, 없으면 인사 한 줄을 기본으로 깐다. 경고로 알린다.
    // 단, dialogue 가 애매한 모양(null·빈 문자열·choices/when 같은 추가 키)이면 추측하지 않고 예전처럼 repair 힌트와 함께 거부한다.
    let pagesArg = args.pages as SimplePage[] | undefined;
    let pagesDefaulted: string | null = null;
    if (!actionGuide && pagesArg === undefined) {
      const dialogue = args.dialogue;
      const plainText = typeof dialogue === "string" ? dialogue.trim()
        : typeof dialogue === "object" && dialogue !== null && !Array.isArray(dialogue)
          && Object.keys(dialogue).every((key) => key === "text") && typeof (dialogue as { text?: unknown }).text === "string"
          ? (dialogue as { text: string }).text.trim() : null;
      // 최상위 commands 는 스키마 밖이지만 모델이 upsert_event 처럼 자주 보낸다. 버리고 인사 한 줄을 깔면
      // 저작한 대사가 조용히 사라진다(2026-09-24 꿈 세계: 「말없이 춤춘다」가 「그림자 사람 1입니다. 안녕하세요.」로).
      if (Array.isArray(args.commands) && args.commands.length > 0 && dialogue === undefined) {
        pagesArg = [{ commands: args.commands }];
        pagesDefaulted = "최상위 commands → pages[0].commands 로 옮김";
      } else if (dialogue === undefined) {
        pagesArg = [{ lines: [`${name}입니다. 안녕하세요.`] }];
        pagesDefaulted = "pages 생략 → 인사 한 줄 기본 적용";
      } else if (plainText) {
        pagesArg = [{ lines: [plainText] }];
        pagesDefaulted = "dialogue.text → pages[0].lines 로 옮김";
      } else {
        const repair = placeNpc.invalidArgsRepair?.(args);
        throw new ToolError(`일반 NPC에는 pages가 필요합니다.${repair ? `\nrepair: ${JSON.stringify(repair)}` : ""}`, { code: "invalid-args" });
      }
    }
    const explicitId = typeof args.id === "string" && args.id.trim()
      ? args.id.trim()
      : actionGuide ? `ev_action_controls_${map.id}` : undefined;
    if (!inMapBounds(map, requestedX, requestedY)) {
      throw new ToolError(`NPC 위치가 맵 밖입니다: (${requestedX}, ${requestedY})`, { code: "npc-out-of-bounds", mapId: map.id, x: requestedX, y: requestedY });
    }
    // 에이전틱 편의: 통행 불가 칸을 지정하면 실패 대신 근처(반경 3) 통행 가능 칸으로 자동 착지.
    const existingNpc = explicitId ? map.events.find(e => e.id === explicitId) : findNearbySimilarNpc(map, requestedX, requestedY, name, 2);
    const baseTarget = existingNpc ? { x: existingNpc.x, y: existingNpc.y } : { x: requestedX, y: requestedY };
    const landing = nearestPassableCell(draft, map, baseTarget.x, baseTarget.y, 3, existingNpc?.id ?? explicitId);
    if (!landing) {
      throw new ToolError(
        `NPC를 놓을 통행 가능 칸이 없습니다: (${requestedX}, ${requestedY}) 주변 반경 3칸까지 전부 통행 불가입니다. get_map_region으로 지형을 확인하세요.`,
        { code: "npc-impassable", mapId: map.id, x: requestedX, y: requestedY }
      );
    }
    const { x, y } = landing;
    // graphic 생략 시 투명 고스트가 되지 않도록 주민 기본 캐릭터를 쓴다(함정/컷신은 별도 툴).
    // 일반 query + 시드 샘플 + 맵 내 중복 회피로 동일 타일 그림판 몰림을 줄인다.
    const normalizationWarnings: string[] = [];
    const graphicSpec = (args.graphic as GraphicSpec | undefined) ?? { query: "villager" };
    const specQuery = "query" in graphicSpec ? graphicSpec.query : undefined;
    const recurring = specQuery !== undefined && !('selectionId' in graphicSpec) ? recurringCharacterLook(draft, map.id, name) : undefined;
    if (recurring) normalizationWarnings.push(`같은 인물 '${name}' 이 ${recurring.mapId} 에 이미 있어 그 외형을 그대로 썼습니다(graphic.query "${specQuery}" 대신). 다른 모습이 의도라면 graphic 을 sprite 로 명시하세요.`);
    const avoidKeys = usedCharsetGraphicKeysOnMap(map);
    const graphic = recurring?.graphic ?? resolveGraphic(graphicSpec, {
      avoidKeys,
      seed: `${map.id}:${name}:${x},${y}`,
      overrides: draft.charsetLabels,
      project: draft,
    });
    // 같은 칩이 한 맵에 3번째로 나오면 알린다(poke-adv-lock-1 #8). 막지 않고, 다른 인물 칩을 고르게 한다.
    if (!graphic.transparent && graphic.sprite?.id) {
      const sameChip = usedCharsetGraphicKeysOnMapCount(map, graphic);
      if (sameChip >= 2) normalizationWarnings.push(`같은 걷기 칩(${graphic.sprite.id}#${decodeCharsetFrameIndex(typeof graphic.pattern === "number" ? graphic.pattern : 0).characterIndex})이 이 맵에 이미 ${sameChip}명 있어 ${sameChip + 1}번째가 됩니다 — 한 화면에 같은 얼굴이 셋 이상이면 어색합니다. list_npc_graphics 로 다른 인물 칩을 골라 graphic 으로 주세요(query 를 생략하거나 "villager" 로 두면 쓰이지 않은 칩이 먼저 골라집니다).`);
    }
    // 근접 유사 NPC: 상점 역할이면 id가 달라도 기존 이벤트로 합친다(상점 주인+상인 thrash).
    // 일반 NPC는 id 생략일 때만 병합 — 명시 id 2개는 의도적 복수 배치.
    const similar = existingNpc ?? (actionGuide ? undefined : findNearbySimilarNpc(map, x, y, name, 2));
    const shopRole = isShopRoleNpcName(name);
    const mergeSimilar = Boolean(similar) && (similar?.id === explicitId || shopRole || !explicitId);
    const id = mergeSimilar ? similar!.id : (explicitId ?? genId("ev_npc"));
    const reused = mergeSimilar;
    if (args.graphic === undefined) normalizationWarnings.push("graphic 생략 → query:\"villager\" 기본 적용");
    if (pagesDefaulted) normalizationWarnings.push(pagesDefaulted);
    if (reused) normalizationWarnings.push(`근접 유사 NPC 재사용 → id:${id} (새 이벤트 대신 갱신)`);
    // 명시 movement 우선, 생략 시 이름 아키타입 추론(guide 예외는 제자리).
    const movement = actionGuide ? PASSIVE : resolveSocialNpcMovement(name, args, normalizationWarnings);
    const faceArg = resolvePlaceNpcFaceArg(args.face);
    const pages = compileSimplePages(id, name, actionGuide ? [{ text: ACTION_CONTROLS_GUIDE }] : pagesArg as SimplePage[], graphic, {
      movement,
      warnings: normalizationWarnings,
      face: faceArg,
      injectFace: !actionGuide || args.face !== undefined,
      project: draft,
    });
    let event: GameEvent;
    let finalX = x;
    let finalY = y;
    if (reused && similar) {
      event = structuredClone(similar);
      fitGiantNpcPages(draft, map, id, { x, y }, pages, { allowMove: false, schedule: event.schedule });
      event.pages = pages;
      event.x = x;
      event.y = y;
      finalX = x;
      finalY = y;
      normalizationWarnings.push(`병합 → 기존 위치 (${finalX}, ${finalY}) 유지, schedule ${similar.schedule?.length ?? 0}개 보존`);
    } else {
      const fittedPos = fitGiantNpcPages(draft, map, id, { x, y }, pages, { allowMove: true });
      finalX = fittedPos.x;
      finalY = fittedPos.y;
      event = { id, x: finalX, y: finalY, trigger: { kind: "action" }, commands: [], pages };
    }
    event.name = name;
    // 뒤 페이지가 「호감 >= 4」만으로 앞 페이지의 +2/+3을 덮으면, 엔딩 문턱 6에는 영영 못 닿는다.
    // (2026-09-24 연애 도그푸딩: 데이트 페이지가 대화를 지워 나래호감이 4에서 멈춤)
    keepGainPageBelowHigherEnding(draft, event, normalizationWarnings);
    event.placementRole = "npc";
    const requestedCharacterId = typeof args.characterId === "string" && args.characterId.trim()
      ? args.characterId.trim()
      : undefined;
    if (requestedCharacterId) {
      event.characterId = allocateCharacterId(draft, requestedCharacterId, name, normalizationWarnings);
    } else if (eventUsesFriendship(event)) {
      event.characterId = event.characterId
        ?? allocateCharacterId(draft, undefined, name, normalizationWarnings);
      normalizationWarnings.push(`호감 페이지/커맨드 → characterId '${event.characterId}' 자동 할당`);
    }
    if (args.talkFriendship === true) {
      event.characterId = event.characterId ?? allocateCharacterId(draft, undefined, name, normalizationWarnings);
      event.talkFriendship = true;
    } else if (args.talkFriendship === false) {
      delete event.talkFriendship;
    }
    ensureEventStoryFlags(draft, event, normalizationWarnings);
    assertEventShape(event, normalizationWarnings, event, draft);
    assertEventPartyActorReferences(draft, event);
    upsertEventIntoMap(map, event);
    normalizationWarnings.push(...unwrittenSwitchGateWarnings(draft, event));
    const npcPassage = passageBlockWarning(readOnlyProjectView(draft), map, event);
    if (npcPassage) normalizationWarnings.push(npcPassage);
    const npcUnreachable = unreachableNpcWarning(draft, map, event, `NPC '${name}'`);
    if (npcUnreachable) normalizationWarnings.push(npcUnreachable);
    finalX = event.x;
    finalY = event.y;
    const adjusted = finalX !== requestedX || finalY !== requestedY;
    const warnings = [
      ...(adjusted ? [`NPC '${name}' 위치 자동 조정: (${requestedX}, ${requestedY}) → (${finalX}, ${finalY})`] : []),
      ...normalizationWarnings,
      ...roleChipWarning(draft, map.id, event, args.role),
    ];
    const pageCount = event.pages?.length ?? 0;
    const normalizationSummary = normalizationWarnings.length > 0 ? ` — SimplePage 정규화 경고 ${normalizationWarnings.length}건` : "";
    const reuseSummary = reused ? ` — 기존 NPC 병합 갱신` : "";
    const pageSummary = ` — 페이지 ${pageCount}개`;
    return {
      summary: `${map.name}에 NPC '${name}' 배치 (${finalX}, ${finalY})${pageSummary}${adjusted ? ` — 요청 좌표 (${requestedX}, ${requestedY})에서 자동 조정` : ""}${reuseSummary}${normalizationSummary}`,
      data: { eventId: id, x: finalX, y: finalY, adjusted, reused, pageCount, characterId: event.characterId },
      ...(warnings.length > 0 ? { warnings } : {}),
    };
  },
};

/**
 * 시간표를 저장했지만 시간 시스템이 꺼져 있으면 경고한다.
 *
 * 왜(2026-07-26 실측): updateNpcSchedules 는 `resolveTimeSystem(project)` 가 없으면 즉시 return 한다
 * (npcSchedules.ts:31). 즉 timeSystem 이 꺼진 프로젝트에서는 시간표를 아무리 넣어도 NPC 가
 * 영원히 제자리에 얼어 있고, **아무 경고도 없었다**. 저작한 데이터가 조용히 죽는 부류의 결함이다.
 */
function timeSystemOffWarnings(project: Project, scheduleCount: number): string[] {
  if (scheduleCount === 0) return [];
  if (resolveTimeSystem(project)) return [];
  return [
    "시간 시스템이 꺼져 있어 이 시간표는 실행되지 않습니다 — NPC 가 제자리에 머무릅니다. " +
      "system.timeSystem.enabled 를 켜면 시간표대로 이동합니다.",
  ];
}

const setNpcSchedule: ToolDefinition = {
  name: "set_npc_schedule",
  description:
    "기존 NPC 이벤트에 시간표를 설정한다. timeSystem이 켜진 플레이에서 when이 현재 시간과 맞으면 at으로 이동한다. 시간표 when 에는 요일이 없다(dayRange 는 날짜 번호). 요일마다 다른 대사·반응은 시간표가 아니라 NPC 이벤트 페이지의 weekday 조건(0=일..6=토)으로 나눈다. 순찰·출근·귀가 같은 이동 시간표는 이 툴(NPC 를 여러 개 복제하지 말 것).",
  mode: "write",
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string" },
      eventId: { type: "string" },
      schedule: npcScheduleSchema,
    },
    required: ["mapId", "eventId", "schedule"],
  },
  invalidArgsExample: {
    mapId: "map_town",
    eventId: "ev_farmer",
    schedule: [
      { when: { hourRange: [6, 18], season: "spring" }, at: { mapId: "map_town", x: 8, y: 10 }, facing: "down", activity: "field" },
    ],
  },
  run(draft, args): ToolExecResult {
    const map = requireMap(draft, args.mapId as string);
    const event = map.events.find((entry) => entry.id === args.eventId);
    if (!event) throw new ToolError(`스케줄을 설정할 이벤트를 찾을 수 없습니다: ${args.eventId}`, { code: "event-not-found", mapId: map.id });
    const schedule = parseNpcSchedule(draft, args.schedule, "schedule");
    event.schedule = schedule.length > 0 ? schedule : undefined;
    if (event.pages?.length) {
      fitGiantNpcPages(draft, map, event.id, { x: event.x, y: event.y }, event.pages, {
        allowMove: false,
        schedule: event.schedule,
      });
    }
    return {
      summary: `${map.name} 이벤트 '${event.id}' 스케줄 ${schedule.length}개 설정`,
      warnings: timeSystemOffWarnings(draft, schedule.length),
      data: { eventId: event.id, scheduleCount: schedule.length },
    };
  },
};

/** 이름이 말하는 역할(무기점·꽃집·어부…)이 고른 번들 칩에 보이지 않으면 알린다 — 실행 끝에 엔진이 새로 그리지만 모델이 먼저 고칠 수 있게. */
function roleChipWarning(draft: Project, mapId: string, event: GameEvent, role: unknown): string[] {
  if (typeof role === "string" && role.trim()) setCharacterRole(draft, mapId, event.id, role);
  const g = event.pages?.find((page) => page.graphic?.sprite?.id && !page.graphic.transparent && !page.graphic.appearanceId)?.graphic;
  if (!g?.sprite || !event.name) return [];
  const told = characterRoleText(draft, mapId, event.id);
  const fit = chipFitsRole(charsetEntryOf(g.sprite.id, decodeCharsetFrameIndex(typeof g.pattern === "number" ? g.pattern : 0).characterIndex), `${told} ${eventRoleText(event)}`, event.name ?? "", told);
  return fit.fits ? [] : [`그림이 역할과 맞지 않는다: ${fit.why}. 맞는 칸이 없으면 이대로 두거나 generate_walk_chip 을 부른다 — 부르지 않아도 실행 끝에 걷기 칩과 얼굴을 새로 만든다.`];
}

const makeVillager: ToolDefinition = {
  name: "make_villager",
  description:
    "home 좌표에 주민 NPC를 만들고 선택적으로 schedule/dailyRoutine/dialogue/pages를 함께 설정한다. 복잡한 상태별 페이지(선택지·selfSwitch·퀘스트 스위치)는 pages 를 쓰고, 간단한 조건 대사는 dialogue.when 을 쓴다. 같은 맵에 동일 event id 또는 characterId가 이미 있으면 새 주민을 복제하지 않고 기존 위치·생략한 대사 페이지를 보존하며 갱신한다. dailyRoutine은 {workAt,workHours:[start,end]}로 집→일터→귀가 스케줄을 생성한다. 상점 주민은 shop 을 넣어 1회만 만든다(place_npc 와 중복 금지). 한 줄 인사만 두지 말고 조건이 다른 페이지를 둘 것.",
  mode: "write",
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string" },
      name: { type: "string" },
      graphic: GRAPHIC_SPEC_SCHEMA,
      role: { type: "string", maxLength: 80, description: "이 사람이 누구인지(역할·생김새, 예: 은퇴한 기사, 꽃집 소녀, 무기점 주인). 이름이 고유 이름(게오르크)이면 꼭 준다 — 그림이 역할과 맞는지 판정해 맞지 않으면 실행 끝에 걷기 칩과 얼굴을 새로 만든다." },
      home: COORD_SCHEMA,
      face: FACE_SCHEMA,
      movement: { type: "string", enum: ["fixed", "random", "approach"], description: "자율 이동. 생략 시 이름 아키타입 추론: 배회형(아이·행상·동물)→random, 추격형→approach, 상점 주인·고정 거점→fixed, 표지가 없으면 random(배회). 명시가 추론보다 우선." },
      schedule: npcScheduleSchema,
      dailyRoutine: {
        type: "object",
        description: "{workAt:{mapId?,x,y}, workHours:[start,end]}",
        properties: {
          workAt: {
            type: "object",
            properties: { mapId: { type: "string" }, x: { type: "integer" }, y: { type: "integer" } },
            required: ["x", "y"],
          },
          workHours: { type: "array", description: "[시작시각, 종료시각]", items: { type: "integer" } },
        },
      },
      pages: {
        type: "array",
        description:
          "상태별 SimplePage[]. 주면 dialogue 대신 이 페이지를 쓴다. 선택지·setSelfSwitch·상점 외 커맨드가 필요하면 이쪽.",
        items: SIMPLE_PAGE_SCHEMA,
      },
      dialogue: {
        type: "array",
        description: "{when?,text}[] — when 조건에 맞는 대사 페이지. 복잡한 분기는 pages 를 써라.",
        items: {
          type: "object",
          properties: {
            text: { type: "string" },
            when: {
              type: "object",
              properties: {
                npcActivity: { type: "string" },
                activity: { type: "string" },
                timePhase: { type: "string", enum: ["morning", "day", "evening", "night"] },
                season: { type: "string", enum: ["spring", "summer", "fall", "winter"] },
                switchId: { type: "string", description: "켜진 스위치(기본 value=true). switchValue 로 극성" },
                switchValue: { type: "boolean" },
                selfSwitch: { type: "string", enum: ["A", "B", "C", "D"] },
                variableId: { type: "string" },
                op: { type: "string", enum: ["==", ">=", "<=", ">", "<", "!="] },
                value: { type: "integer", description: "variable 비교값" },
                itemId: { type: "string" },
                present: { type: "boolean" },
                friendshipAtLeast: { type: "integer" },
              },
            },
          },
          required: ["text"],
        },
      },
      giftPrefs: giftPrefsSchema,
      giftResponses: giftResponsesSchema,
      shop: {
        type: "object",
        description: "{stock: ShopStockEntry[]} 상점 주민 옵션",
        properties: { stock: shopStockSchema },
      },
      id: { type: "string" },
      characterId: { type: "string", description: "공유 호감/선물 키. 생략 시 name slug 또는 생성 id" },
      talkFriendship: { type: "boolean", description: "일일 대화 호감 opt-in" },
      friendshipUnlock: { type: "integer", description: "호감 임계 페이지 추가 (D0 패턴)" },
      friendshipLines: {
        type: "object",
        description: "friendshipUnlock 페이지의 대사 {unlock, after}. 생략하면 그 페이지는 대사 없이 만들어지고 캐스트 라이터가 채운다 — 코드는 대사를 지어내지 않는다.",
        properties: { unlock: { type: "string" }, after: { type: "string" } },
      },
    },
    required: ["mapId", "name", "home"],
  },
  invalidArgsExample: {
    mapId: "map_town",
    name: "농부",
    home: { x: 4, y: 8 },
    dailyRoutine: { workAt: { x: 12, y: 8 }, workHours: [6, 18] },
    dialogue: [{ when: { npcActivity: "work" }, text: "밭을 돌보는 중이야." }],
  },
  run(draft, args): ToolExecResult {
    const map = requireMap(draft, args.mapId as string);
    const name = stringArg(args.name, "name");
    const homeRaw = pointFromRecord(args.home, "home");
    // place_npc와 동일: 통행 불가 칸이면 근처 통행 가능 칸으로 자동 착지.
    const homeLanding = nearestPassableCell(draft, map, homeRaw.x, homeRaw.y, 3);
    if (!homeLanding) {
      throw new ToolError(
        `주민을 놓을 통행 가능 칸이 없습니다: (${homeRaw.x}, ${homeRaw.y}) 주변 반경 3칸까지 전부 통행 불가입니다.`,
        { code: "npc-impassable", mapId: map.id, x: homeRaw.x, y: homeRaw.y }
      );
    }
    const home = { x: homeLanding.x, y: homeLanding.y };
    const homeAdjusted = home.x !== homeRaw.x || home.y !== homeRaw.y;
    const warnings: string[] = [];
    if (args.graphic === undefined) warnings.push("graphic 생략 → query:\"villager\" 기본 적용");
    const villagerMovement = resolveSocialNpcMovement(name, args, warnings);
    const schedule = args.schedule !== undefined
      ? parseNpcSchedule(draft, args.schedule, "schedule")
      : routineSchedule(draft, map.id, home, args.dailyRoutine);
    const graphicSpec = (args.graphic as GraphicSpec | undefined) ?? { query: "villager" };
    const graphic = resolveGraphic(graphicSpec, {
      avoidKeys: usedCharsetGraphicKeysOnMap(map),
      seed: `${map.id}:${name}:${home.x},${home.y}`,
      overrides: draft.charsetLabels,
    });
    const explicitId = typeof args.id === "string" && args.id.trim() ? args.id.trim() : undefined;
    const requestedCharacterId = typeof args.characterId === "string" && args.characterId.trim()
      ? args.characterId.trim()
      : undefined;
    const exactIdMatch = explicitId ? map.events.find((event) => event.id === explicitId) : undefined;
    const characterIdMatch = requestedCharacterId
      ? map.events.find((event) => event.characterId?.trim() === requestedCharacterId)
      : undefined;
    const similar = findNearbySimilarNpc(map, home.x, home.y, name, 2);
    const shopRole = isShopRoleNpcName(name);
    const nearbyMatch = Boolean(similar) && (shopRole || !explicitId) ? similar : undefined;
    const reusedEvent = exactIdMatch ?? characterIdMatch ?? nearbyMatch;
    const id = reusedEvent?.id ?? explicitId ?? genId("ev_villager");
    const reused = reusedEvent !== undefined;
    if (args.graphic === undefined && reused) { /* 비재사용 경고는 위에서 이미 기록 */ }
    if (homeAdjusted) warnings.push(`주민 위치 자동 조정: (${homeRaw.x}, ${homeRaw.y}) → (${home.x}, ${home.y})`);
    if (exactIdMatch) warnings.push(`동일 event id NPC 재사용 → id:${id} (새 이벤트 대신 갱신)`);
    else if (characterIdMatch) warnings.push(`동일 characterId NPC 재사용 → id:${id} (중복 이벤트 대신 갱신)`);
    else if (nearbyMatch) warnings.push(`근접 유사 NPC 재사용 → id:${id} (새 이벤트 대신 갱신)`);
    const authoredPages = Array.isArray(args.pages) ? args.pages as SimplePage[] : undefined;
    if (authoredPages && args.dialogue !== undefined) {
      warnings.push("pages 와 dialogue 가 함께 오면 pages 가 이기고 dialogue 는 무시됩니다.");
    }
    const pages = compileSimplePages(
      id,
      name,
      authoredPages ?? villagerPages(args.dialogue, schedule, warnings),
      graphic,
      {
        movement: villagerMovement,
        warnings,
        face: resolvePlaceNpcFaceArg(args.face),
        project: draft,
      },
    );
    const giftPrefs = parseGiftPrefs(draft, args.giftPrefs, "giftPrefs");
    const giftResponses = parseGiftResponses(args.giftResponses, "giftResponses");
    const shopStock = parseOptionalShopStock(draft, (args.shop as Record<string, unknown> | undefined)?.stock, "shop.stock");
    if (shopStock) appendShopCommandToPages(pages, shopStock);
    const characterId = reusedEvent
      ? (requestedCharacterId ?? reusedEvent.characterId ?? allocateCharacterId(draft, undefined, name, warnings))
      : allocateCharacterId(draft, args.characterId, name, warnings);
    const unlockAt = typeof args.friendshipUnlock === "number" && Number.isFinite(args.friendshipUnlock)
      ? Math.max(1, Math.trunc(args.friendshipUnlock))
      : undefined;
    const friendshipLines = parseFriendshipLines(args.friendshipLines);
    if (unlockAt !== undefined) {
      pages.push({
        id: genId("page_friend"),
        name: "호감 해금",
        conditions: [{ kind: "friendshipAtLeast", value: unlockAt }],
        graphic: pages[0]?.graphic ?? {},
        trigger: { kind: "action" },
        priority: "same",
        overlapForbidden: true,
        movement: villagerMovement,
        commands: [
          ...(friendshipLines?.unlock ? [{ kind: "text", speaker: name, body: friendshipLines.unlock } as Command] : []),
          { kind: "setSelfSwitch", key: "A", value: true },
        ],
      });
      pages.push({
        id: genId("page_friend_done"),
        name: "호감 이후",
        conditions: [
          { kind: "selfSwitch", key: "A", value: true },
          { kind: "friendshipAtLeast", value: unlockAt },
        ],
        graphic: pages[0]?.graphic ?? {},
        trigger: { kind: "action" },
        priority: "same",
        overlapForbidden: true,
        movement: villagerMovement,
        commands: friendshipLines?.after ? [{ kind: "text", speaker: name, body: friendshipLines.after }] : [],
      });
    }
    const talkFriendship = args.talkFriendship === true ? true : undefined;
    let event: GameEvent;
    if (reusedEvent) {
      event = structuredClone(reusedEvent);
      const replacesDialoguePages = args.dialogue !== undefined || authoredPages !== undefined || unlockAt !== undefined;
      if (replacesDialoguePages) {
        event.pages = pages;
      } else if (args.graphic !== undefined) {
        for (const page of event.pages ?? []) {
          page.graphic = structuredClone(graphic);
          if (args.face === undefined) {
            const paired = graphic.appearanceId
              ? { kind: "changeFace" as const, appearanceId: graphic.appearanceId, resourceId: "", position: "left" as const, flipHorizontally: false }
              : (() => {
                const matchedAppearance = !graphic.transparent && graphic.sprite?.id
                  ? findAppearanceForCharset(draft, graphic.sprite.id, decodeCharsetFrameIndex(typeof graphic.pattern === "number" ? graphic.pattern : 0).characterIndex)
                  : undefined;
                if (matchedAppearance && appearancePrimaryPortrait(matchedAppearance)) {
                  return { kind: "changeFace" as const, appearanceId: matchedAppearance.id, resourceId: "", position: "left" as const, flipHorizontally: false };
                }
                const face = sharedFaceFromEventGraphic(graphic);
                return face ? { kind: "changeFace" as const, ...face } : undefined;
              })();
            updateNpcPagePortrait(draft, page, paired, warnings, event.name || name, true);
          }
        }
      }
      if (!replacesDialoguePages && args.face !== undefined) {
        const requestedFace = resolvePlaceNpcFaceArg(args.face);
        if (requestedFace === undefined) throw new ToolError("face에는 resourceId 또는 검토된 textureKey/characterIndex가 필요합니다.", { code: "invalid-args" });
        const template = requestedFace ? { kind: "changeFace" as const, ...requestedFace } : undefined;
        for (const page of event.pages ?? []) updateNpcPagePortrait(draft, page, template, warnings, event.name || name);
        warnings.push("초상 갱신 → 기존 대사·조건·퀘스트 분기 유지");
      }
      if (shopStock) setShopStockOnEvent(event, shopStock);
      event.characterId = characterId;
      if (!event.name?.trim()) event.name = name;
      if (args.schedule !== undefined || args.dailyRoutine !== undefined) {
        event.schedule = schedule.length > 0 ? schedule : undefined;
      }
      if (giftPrefs) event.giftPrefs = giftPrefs;
      if (giftResponses) event.giftResponses = giftResponses;
      if (talkFriendship) event.talkFriendship = talkFriendship;
      if (args.movement !== undefined && !replacesDialoguePages) {
        for (const page of event.pages ?? []) page.movement = structuredClone(villagerMovement);
        warnings.push(`이동 갱신 → ${args.movement === "random" ? "random(배회)" : "fixed(제자리)"}`);
      }
      if (event.pages?.length) {
        fitGiantNpcPages(draft, map, id, { x: reusedEvent.x, y: reusedEvent.y }, event.pages, {
          allowMove: false,
          schedule: event.schedule,
        });
      }
      warnings.push(replacesDialoguePages
        ? `병합 → 기존 위치 (${reusedEvent.x}, ${reusedEvent.y}) 유지, 대사 페이지 갱신`
        : `병합 → 기존 위치 (${reusedEvent.x}, ${reusedEvent.y}) 및 생략한 대사 페이지 유지`);
    } else {
      const fittedHome = fitGiantNpcPages(draft, map, id, home, pages, { allowMove: true, schedule });
      home.x = fittedHome.x;
      home.y = fittedHome.y;
      event = {
        id,
        // 이름이 없으면 HUD 호감 목록·ESC 관계 탭이 사람 이름 대신 characterId 를 보인다(place_npc 는 처음부터 이름을 단다).
        name,
        characterId,
        x: home.x,
        y: home.y,
        trigger: { kind: "action" },
        commands: [],
        pages,
        ...(schedule.length > 0 ? { schedule } : {}),
        ...(giftPrefs ? { giftPrefs } : {}),
        ...(giftResponses ? { giftResponses } : {}),
        ...(talkFriendship ? { talkFriendship } : {}),
      };
    }
    ensureEventStoryFlags(draft, event, warnings);
    assertEventShape(event, warnings);
    assertEventPartyActorReferences(draft, event);
    upsertEventIntoMap(map, event);
    const finalX = reusedEvent?.x ?? home.x;
    const finalY = reusedEvent?.y ?? home.y;
    const pageCount = event.pages?.length ?? 0;
    const reuseSummary = reused ? " — 기존 NPC 병합 갱신" : "";
    // 시간표를 붙였는데 시간 시스템이 꺼져 있으면 그 시간표는 실행되지 않는다(set_npc_schedule 과 동일).
    warnings.push(...timeSystemOffWarnings(draft, schedule.length), ...roleChipWarning(draft, map.id, event, args.role));
    return {
      summary: `${map.name}에 주민 '${name}' 생성 (${finalX}, ${finalY}) — characterId=${characterId}, 스케줄 ${schedule.length}개, 대사 페이지 ${pageCount}개${shopStock ? ", 상점 재고 " + shopStock.length + "개" : ""}${reuseSummary}`,
      data: { eventId: id, characterId, x: finalX, y: finalY, scheduleCount: schedule.length, pageCount, shopStockCount: shopStock?.length ?? 0, reused },
      ...(warnings.length > 0 ? { warnings } : {}),
    };
  },
};

const setShopStock: ToolDefinition = {
  name: "set_shop_stock",
  description:
    "기존 이벤트의 shop 커맨드에 재고를 설정한다. stock 은 통째로 바꾸고, add 는 지금 파는 것에 더하고, remove 는 그 물건만 뺀다(나머지는 그대로). 이미 상점인 이벤트는 상점이 있던 페이지만 고친다 — 상점이 없던 페이지(의뢰 페이지 등)에는 넣지 않는다. 상점이 하나도 없으면 그 사람의 페이지마다 상점 커맨드를 추가한다. 상인 NPC 에 판매 재고를 연결하는 정본이며, 「이 NPC 와 대화하면 상점이 열리게」 같은 요청은 이 도구 하나로 끝난다(기존 대사·이름·이동·그림은 그대로 두고 상점 명령만 붙는다 — patch_event_page 로 대사·이동을 새로 쓰지 마라). itemId 에는 아이템 id 와 착용 장비(database.equipment) id 를 모두 쓸 수 있다(무기점·방어구점). id 는 get_database_records 로 먼저 확인.",
  mode: "write",
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string" },
      eventId: { type: "string" },
      stock: { ...shopStockSchema, description: "Whole replacement: the shop sells exactly these. ShopStockEntry[]: {itemId,seasons?,priceOverride?,priceBySeason?}. Leave out (or []) when you only add/remove." },
      add: { ...shopStockSchema, description: "Entries to add to what the shop already sells (same shape as stock). Everything else stays." },
      remove: { type: "array", items: { type: "string" }, description: "Item/equipment ids to stop selling. Everything else stays." },
    },
    required: ["mapId", "eventId"],
  },
  invalidArgsExample: {
    mapId: "map_town",
    eventId: "ev_merchant",
    add: [{ itemId: "item_firewood", priceOverride: 30 }],
    remove: ["item_spring_seed"],
  },
  run(draft, args): ToolExecResult {
    const map = requireMap(draft, args.mapId as string);
    const event = map.events.find((entry) => entry.id === args.eventId);
    if (!event) throw new ToolError(`상점 재고를 설정할 이벤트를 찾을 수 없습니다: ${args.eventId}`, { code: "event-not-found", mapId: map.id });
    // 모든 칸을 채우는 모델은 안 쓰는 칸에 빈 배열을 넣는다 — 빈 배열은 「안 줬다」다(stock:[] + add:[…] 가 재고를 비우지 않게).
    const given = (value: unknown): boolean => Array.isArray(value) && value.length > 0;
    const add = given(args.add) ? parseShopStock(draft, args.add, "add") : [];
    const remove = given(args.remove) ? (args.remove as unknown[]).map((value, index) => stringArg(value, `remove[${index}]`)) : [];
    const edits = add.length + remove.length > 0;
    if (!edits && !Array.isArray(args.stock)) throw new ToolError("Give one of: stock (whole replacement), add (entries to add) or remove (item ids to stop selling).", { code: "shop-stock" });
    const pageNumbers = (): string => (event.pages ?? []).flatMap((page, index) => (findFirstShopCommand(page.commands) ? [index + 1] : [])).join(", ");
    const replaced = given(args.stock) || !edits ? setShopStockOnEvent(event, parseShopStock(draft, args.stock, "stock")) : undefined;
    const edited = edits ? editShopStockOnEvent(event, add, remove) : undefined;
    const outcome = replaced ?? edited ?? "modified";
    assertEventShape(event);
    const sold = shopCommandsOf(event)[0];
    const ids = sold ? (sold.stock?.map((entry) => entry.itemId) ?? sold.itemIds) : [];
    const shopPages = shopCommandsOf(event).length;
    const where = event.pages?.length ? `page ${pageNumbers()} of ${event.pages.length}${shopPages < event.pages.length ? "; pages without a shop were left alone" : ""}` : "event commands";
    return {
      summary: `${map.name} '${event.id}': shop ${outcome === "added" ? "added" : "updated"} — now sells ${ids.length} (${ids.join(", ")})${add.length ? `, added ${add.map((entry) => entry.itemId).join(", ")}` : ""}${remove.length ? `, removed ${remove.join(", ")}` : ""} [${where}]`,
      data: { eventId: event.id, stockCount: ids.length, itemIds: ids, outcome },
    };
  },
};

function allocateCharacterId(
  project: Project,
  raw: unknown,
  name: string,
  warnings: string[]
): string {
  const rawTrimmed = typeof raw === "string" && raw.trim() ? raw.trim() : "";
  const preferredBase = rawTrimmed
    ? (rawTrimmed.replace(/(?:_\d+)+$/u, "") || rawTrimmed)
    : (slugCharacterId(name) || genId("char_"));
  const trimmedName = name.trim();
  const used = new Set<string>();
  const ownerNameById = new Map<string, string>();
  for (const map of readMapsValues(project)) {
    for (const event of map.events) {
      const id = event.characterId?.trim();
      if (!id) continue;
      const evName = event.name?.trim() ?? "";
      const baseId = id.replace(/(?:_\d+)+$/u, "") || id;
      if (trimmedName && evName === trimmedName) {
        return baseId;
      }
      used.add(id);
      if (!ownerNameById.has(baseId)) ownerNameById.set(baseId, evName);
    }
  }
  if (!used.has(preferredBase)) return preferredBase;
  if (rawTrimmed && (!ownerNameById.get(preferredBase) || ownerNameById.get(preferredBase) === trimmedName)) {
    return preferredBase;
  }
  let n = 2;
  let candidate = `${preferredBase}_${n}`;
  while (used.has(candidate)) {
    n += 1;
    candidate = `${preferredBase}_${n}`;
  }
  warnings.push(`characterId '${preferredBase}' 충돌 → '${candidate}' 사용`);
  return candidate;
}

function slugCharacterId(name: string): string {
  const base = name
    .trim()
    .toLowerCase()
    .replace(/[^a-z0-9가-힣]+/gu, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, 48);
  return base ? `char_${base}` : "";
}

function parseGiftPrefs(project: Project, raw: unknown, label: string): GiftPrefs | undefined {
  if (raw === undefined) return undefined;
  if (typeof raw !== "object" || raw === null || Array.isArray(raw)) {
    throw new ToolError(`${label}는 객체여야 합니다.`, { code: "gift-prefs" });
  }
  const record = raw as Record<string, unknown>;
  return {
    ...(record.loved !== undefined ? { loved: parseItemIdArray(project, record.loved, `${label}.loved`) } : {}),
    ...(record.liked !== undefined ? { liked: parseItemIdArray(project, record.liked, `${label}.liked`) } : {}),
    ...(record.disliked !== undefined ? { disliked: parseItemIdArray(project, record.disliked, `${label}.disliked`) } : {}),
  };
}

function parseGiftResponses(raw: unknown, label: string): GiftResponses | undefined {
  if (raw === undefined) return undefined;
  if (typeof raw !== "object" || raw === null || Array.isArray(raw)) {
    throw new ToolError(`${label}는 객체여야 합니다.`, { code: "gift-responses" });
  }
  const record = raw as Record<string, unknown>;
  const responses: Record<string, string> = {};
  for (const key of ["loved", "liked", "neutral", "disliked", "alreadyGifted", "noItems"]) {
    const value = cleanOptionalString(record[key]);
    if (value) responses[key] = value;
  }
  return responses as GiftResponses;
}

function parseOptionalShopStock(project: Project, raw: unknown, label: string): ShopStockEntry[] | undefined {
  return raw === undefined ? undefined : parseShopStock(project, raw, label);
}

function parseShopStock(project: Project, raw: unknown, label: string): ShopStockEntry[] {
  if (!Array.isArray(raw)) throw new ToolError(`${label}는 배열이어야 합니다.`, { code: "shop-stock" });
  const stock = raw.map((value, index): ShopStockEntry => {
    if (typeof value !== "object" || value === null || Array.isArray(value)) {
      throw new ToolError(`${label}[${index}]는 객체여야 합니다.`, { code: "shop-stock" });
    }
    const record = value as Record<string, unknown>;
    const itemId = sellableIdArg(project, record.itemId, `${label}[${index}].itemId`);
    const seasons = record.seasons === undefined ? undefined : parseSeasonArray(record.seasons, `${label}[${index}].seasons`);
    const priceOverride = record.priceOverride === undefined ? undefined : priceArg(record.priceOverride, `${label}[${index}].priceOverride`);
    const priceBySeason = record.priceBySeason === undefined ? undefined : parsePriceBySeason(record.priceBySeason, `${label}[${index}].priceBySeason`);
    return {
      itemId,
      ...(seasons ? { seasons } : {}),
      ...(priceOverride !== undefined ? { priceOverride } : {}),
      ...(priceBySeason ? { priceBySeason } : {}),
    };
  });
  validateShopStock(label, stock);
  return stock;
}

function parseItemIdArray(project: Project, raw: unknown, label: string): string[] {
  if (!Array.isArray(raw)) throw new ToolError(`${label}는 itemId 배열이어야 합니다.`, { code: "item-id-array" });
  return raw.map((value, index) => itemIdArg(project, value, `${label}[${index}]`));
}

function itemIdArg(project: Project, raw: unknown, label: string): string {
  const itemId = stringArg(raw, label);
  if (!project.database.items.some((item) => item.id === itemId)) {
    throw new ToolError(`${label} 존재하지 않는 itemId: ${itemId} — 허용 예시: ${knownIds(project.database.items)}`, { code: "item-not-found" });
  }
  return itemId;
}

/** 상점 재고 id — 런타임 상점(goodsIndex)·참조 검증과 같이 아이템과 착용 장비를 모두 받는다. */
function sellableIdArg(project: Project, raw: unknown, label: string): string {
  const itemId = stringArg(raw, label);
  if (project.database.items.some((item) => item.id === itemId) || project.database.equipment.some((record) => record.id === itemId)) return itemId;
  throw new ToolError(`${label} 존재하지 않는 itemId: ${itemId} — 아이템(${knownIds(project.database.items)}) 또는 장비(${knownIds(project.database.equipment)}) id 를 쓰세요`, { code: "item-not-found" });
}

function parseSeasonArray(raw: unknown, label: string): Season[] {
  if (!Array.isArray(raw)) throw new ToolError(`${label}는 계절 배열이어야 합니다.`, { code: "season-array" });
  return raw.map((value, index) => parseSeasonArg(value, `${label}[${index}]`));
}

function parsePriceBySeason(raw: unknown, label: string): Partial<Record<Season, number>> {
  if (typeof raw !== "object" || raw === null || Array.isArray(raw)) {
    throw new ToolError(`${label}는 객체여야 합니다.`, { code: "price-by-season" });
  }
  const result: Partial<Record<Season, number>> = {};
  for (const [season, value] of Object.entries(raw)) {
    if (!isSeason(season)) throw new ToolError(`${label}.${season} 계절이 잘못되었습니다.`, { code: "season" });
    result[season] = priceArg(value, `${label}.${season}`);
  }
  return result;
}

function priceArg(raw: unknown, label: string): number {
  if (typeof raw !== "number" || !Number.isFinite(raw)) throw new ToolError(`${label} 숫자가 필요합니다.`, { code: "price" });
  return Math.max(0, Math.trunc(raw));
}

function shopCommandFromStock(stock: readonly ShopStockEntry[]): Extract<Command, { kind: "shop" }> {
  return {
    kind: "shop",
    itemIds: uniqueStockItemIds(stock),
    stock: [...stock],
    allowSell: true,
    quantityMode: "select",
    shopType: "normal",
    messageType: "welcome",
  };
}

function appendShopCommandToPages(pages: EventPage[], stock: readonly ShopStockEntry[]): void {
  for (const page of pages) page.commands.push(shopCommandFromStock(stock));
}

/**
 * 상점이 죽은 페이지(뒤 페이지에 늘 가려지는 페이지)에 있으면 실제로 도는 그 뒤 페이지에도 같은 상점을 둔다 —
 * 2026-08-24: 첫 페이지에만 상점이 있고 뒤에 조건 없는 대사 페이지가 있어, 저장 문서에는 상점이 있는데 플레이에서는 안 열렸다.
 */
function mirrorShadowedShops(event: GameEvent): void {
  const pages = event.pages ?? [];
  for (const dead of findShadowedPages(pages)) {
    const shop = findFirstShopCommand(pages[dead.index]!.commands), over = pages[dead.byIndex]!;
    if (shop && !findFirstShopCommand(over.commands)) over.commands.push(structuredClone(shop));
  }
}

/** 이벤트의 상점 커맨드(페이지마다 첫 것). */
function shopCommandsOf(event: GameEvent): Extract<Command, { kind: "shop" }>[] {
  const lists = event.pages?.length ? event.pages.map((page) => page.commands) : [event.commands];
  return lists.flatMap((commands) => { const found = findFirstShopCommand(commands); return found ? [found] : []; });
}

/** 지금 파는 것에 더하고(add) 빼기만 한다(remove) — 나머지 재고·가격은 그대로. 상점이 없던 이벤트에 add 하면 상점이 생긴다. */
function editShopStockOnEvent(event: GameEvent, add: readonly ShopStockEntry[], remove: readonly string[]): "added" | "modified" {
  const shops = shopCommandsOf(event);
  if (shops.length === 0) {
    if (add.length === 0) throw new ToolError(`'${event.id}' has no shop command to remove items from. Use add or stock to make it a shop.`, { code: "shop-stock" });
    return setShopStockOnEvent(event, add);
  }
  for (const shop of shops) {
    const gone = new Set(remove);
    const fresh = add.filter((entry) => !gone.has(entry.itemId));
    // 가격·계절이 붙은 물건을 더하면 stock 표가 필요하다 — 없던 상점은 지금 itemIds 를 그대로 stock 으로 옮긴다.
    const table = shop.stock ?? (fresh.some((entry) => Object.keys(entry).length > 1) ? shop.itemIds.map((itemId) => ({ itemId })) : undefined);
    if (table) {
      const kept = table.filter((entry) => !gone.has(entry.itemId) && !fresh.some((added) => added.itemId === entry.itemId));
      shop.stock = [...kept, ...fresh];
      shop.itemIds = uniqueStockItemIds(shop.stock);
    } else {
      shop.itemIds = [...new Set([...shop.itemIds.filter((itemId) => !gone.has(itemId)), ...fresh.map((entry) => entry.itemId)])];
    }
  }
  mirrorShadowedShops(event);
  return "modified";
}

/**
 * 재고를 통째로 바꾼다. 이미 상점인 이벤트는 상점이 있던 페이지만 고친다 — 상점이 없던 페이지에는 넣지 않는다
 * (2026-11-11: 떠돌이 상인의 의뢰 페이지 둘에 새 상점 커맨드가 생겼다). 상점이 하나도 없을 때만 페이지마다 넣는다(합류 뒤 빈 페이지 제외).
 */
function setShopStockOnEvent(event: GameEvent, stock: readonly ShopStockEntry[]): "added" | "modified" {
  if ((event.pages?.length ?? 0) > 0) {
    const shops = shopCommandsOf(event);
    for (const existing of shops) {
      existing.itemIds = uniqueStockItemIds(stock);
      existing.stock = [...stock];
    }
    if (shops.length > 0) {
      mirrorShadowedShops(event);
      return "modified";
    }
    const vacant = (page: EventPage): boolean => page.graphic?.transparent === true && page.commands.length === 0;
    const talkable = event.pages!.filter((page) => !vacant(page));
    for (const page of talkable.length ? talkable : event.pages!) page.commands.push(shopCommandFromStock(stock));
    return "added";
  }
  const existing = findFirstShopCommand(event.commands);
  if (existing) {
    existing.itemIds = uniqueStockItemIds(stock);
    existing.stock = [...stock];
    return "modified";
  }
  event.commands.push(shopCommandFromStock(stock));
  return "added";
}

function findFirstShopCommand(commands: readonly Command[]): Extract<Command, { kind: "shop" }> | undefined {
  for (const command of commands) {
    if (command.kind === "shop") return command;
    if (command.kind === "choices") {
      for (const option of command.options) {
        const found = findFirstShopCommand(option.branch);
        if (found) return found;
      }
      const cancelFound = findFirstShopCommand(command.cancelBranch ?? []);
      if (cancelFound) return cancelFound;
    } else if (command.kind === "fork") {
      const found = findFirstShopCommand(command.then) ?? findFirstShopCommand(command.else ?? []);
      if (found) return found;
    } else if (command.kind === "loop") {
      const found = findFirstShopCommand(command.body);
      if (found) return found;
    } else if (command.kind === "promoteActor") {
      const found = findFirstShopCommand(command.successBranch ?? []) ?? findFirstShopCommand(command.failureBranch ?? []);
      if (found) return found;
    } else if (command.kind === "evolveMonster") {
      const found = findFirstShopCommand(command.successBranch ?? []) ?? findFirstShopCommand(command.failureBranch ?? []);
      if (found) return found;
    }
  }
  return undefined;
}

function uniqueStockItemIds(stock: readonly ShopStockEntry[]): string[] {
  return [...new Set(stock.map((entry) => entry.itemId))];
}

// (x,y)에서 가까운 순(링 확장)으로 통행 가능 + 이벤트 없는 칸을 찾는다.
//
// 후보가 여러 통행 컴포넌트에 갈라지면 **가장 큰 컴포넌트**의 첫 칸(링 순서)을 고른다.
// 봉인된 주머니가 방보다 링에서 먼저 나오면 자동 조정이 그 안에 놓이고 플레이어는 끝까지
// 걸어가지 못한다(2026-09-24 몬스터 수집 r2: NPC 뒤 주머니 (3,4)에 ev_starters 가 앉아
// 「첫 파트너 받기」 조사가 도달 불가로 막혔다). 단일 컴포넌트 맵에서는 기존과 같은 칸을 고른다.
function nearestPassableCell(
  project: Project,
  map: GameMap,
  x: number,
  y: number,
  maxRadius: number,
  ignoreEventId?: string,
  reserved?: ReadonlySet<string>,
): Point | null {
  // 입구(시작 위치·착지 칸)에서 걸어 와 말을 걸 수 있는 칸만 먼저 — 큰 고립 덩이(덤불 주머니)나 착지 칸 위에 세우지 않는다
  // (2026-10-31 이세계 고딩 왕도: 근위병이 덤불 주머니에 서서 말을 걸 수 없었다). 입구가 없는 새 맵은 판단 보류.
  // 근처(반경 10)에 그런 칸이 하나도 없으면 예전 규칙으로 고른다 — 호출자가 unreachableNpcWarning 으로 알린다.
  const stand = npcStandReach(project, map);
  if (stand) {
    const talkable = nearestPassableCellWhere(project, map, x, y, Math.max(maxRadius, 10), ignoreEventId, reserved, stand.talkable);
    if (talkable) return talkable;
  }
  return nearestPassableCellWhere(project, map, x, y, maxRadius, ignoreEventId, reserved, () => true);
}

/** 사람이 선 칸에 입구에서 걸어 와 말을 걸 수 없으면 영어 경고(모델이 읽는다). 입구가 없는 맵은 판단 보류. */
export function unreachableNpcWarning(project: Project, map: GameMap, event: Pick<GameEvent, "x" | "y">, label: string): string | null {
  const stand = npcStandReach(project, map);
  if (!stand || stand.talkable(event.x, event.y)) return null;
  return `${label} at (${event.x},${event.y}) cannot be reached on foot from this map's start or entrance cells, so the player can never talk to it. `
    + "Move it next to a road or open floor the player walks through (show_map_region shows the walkable cells), or open a path to it.";
}

function nearestPassableCellWhere(
  project: Project,
  map: GameMap,
  x: number,
  y: number,
  maxRadius: number,
  ignoreEventId: string | undefined,
  reserved: ReadonlySet<string> | undefined,
  talkable: (x: number, y: number) => boolean,
): Point | null {
  const occupied = new Set([
    ...map.events
      .filter((event) => event.id !== ignoreEventId)
      .map((event) => `${event.x},${event.y}`),
    ...(reserved ?? []),
  ]);
  // 컴포넌트 경계: 통행 불가 타일 + 같은 칸을 몸으로 막는 이벤트(EventPlacementAnalysis 와 같은 blocker 정의).
  const blockerCells = new Set(
    map.events
      .filter((event) => {
        if (event.id === ignoreEventId) return false;
        const page = event.pages?.[0];
        return (page?.priority ?? "same") === "same" && page?.overlapForbidden !== false;
      })
      .map((event) => `${event.x},${event.y}`),
  );
  const componentCache = new Map<string, number>(); // 셀 키 → 같은 컴포넌트의 칸 수
  const componentSize = (sx: number, sy: number): number => {
    const cached = componentCache.get(`${sx},${sy}`);
    if (cached !== undefined) return cached;
    const cells: string[] = [];
    const seen = new Set<string>([`${sx},${sy}`]);
    const queue: Array<[number, number]> = [[sx, sy]];
    for (let head = 0; head < queue.length; head += 1) {
      const [cx, cy] = queue[head]!;
      cells.push(`${cx},${cy}`);
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
        const nx = cx + dx;
        const ny = cy + dy;
        const key = `${nx},${ny}`;
        if (seen.has(key) || !inMapBounds(map, nx, ny)) continue;
        if (!isPassable(project, map, nx, ny) || blockerCells.has(key)) continue;
        seen.add(key);
        queue.push([nx, ny]);
      }
    }
    for (const key of cells) componentCache.set(key, cells.length);
    return cells.length;
  };
  const tileset = project.tilesets ? readTileset(project.tilesets, map.tilesetId) : undefined;
  const tileLabelAt = (layer: readonly number[] | undefined, idx: number): { label: string; star: boolean } => {
    const tileId = layer && idx >= 0 && idx < layer.length ? (layer[idx] ?? 0) : 0;
    if (!(tileId > 0)) return { label: "", star: false };
    const meta = tileset?.tileMeta?.[tileId];
    const passage = meta && "passage" in meta ? String(meta.passage ?? "") : "";
    return {
      label: meta?.label ?? "",
      star: passage === "star" || passage === "above" || passage === "over",
    };
  };
  const isFurnitureOrRoadwayCell = (cx: number, cy: number): { bad: boolean; curb: boolean } => {
    const idx = cy * map.width + cx;
    for (const layer of [map.upperOverlayTiles, map.upperTiles, map.lowerOverlayTiles] as const) {
      const { label, star } = tileLabelAt(layer, idx);
      if (label && !(star && /나무|인방/u.test(label)) && /책상|의자|소파|테이블|탁자|선반|책장|캐비닛|서랍|화분|나무|가로등|벤치|기둥|벽|엘리베이터|승강기|계단|프린터|복합기|정수기|자판기|모니터|컴퓨터|카운터|데스크|파티션|칸막이|울타리|생울타리|난간|게시판|간판|조각|분수|차량|자동차|버스|쓰레기|우체통|소화전/u.test(label)) {
        return { bad: true, curb: false };
      }
    }
    const lowerOverlay = tileLabelAt(map.lowerOverlayTiles, idx).label;
    const lower = tileLabelAt(map.lowerTiles, idx).label;
    const groundLabel = lowerOverlay || lower;
    if (/^(?:아스팔트|도로\s*구간|교차로|차선|연석|횡단보도)/u.test(groundLabel)) {
      return { bad: true, curb: /^연석/u.test(groundLabel) };
    }
    return { bad: false, curb: false };
  };
  const totalWalkableEstimate = map.width * map.height > 25 ? 5 : 1;
  // 차도·선로 칸(칩셋 이름표·태그) — 사람은 그 한가운데 서서 말하지 않는다(2026-10-25 사용자 규칙, 시타마치 판정).
  const lanes = laneCells(readOnlyTilesetsView(project), map);
  const lock = activeToolLockRegion(project);
  const inLock = (cx: number, cy: number): boolean =>
    !lock || lock.mapId !== map.id || (cx >= lock.x && cy >= lock.y && cx < lock.x + lock.width && cy < lock.y + lock.height);
  const searchRadius = Math.max(maxRadius, 5);
  const candidates: Point[] = [];
  for (let radius = 0; radius <= searchRadius; radius += 1) {
    candidates.length = 0;
    for (let dy = -radius; dy <= radius; dy += 1) {
      for (let dx = -radius; dx <= radius; dx += 1) {
        if (Math.max(Math.abs(dx), Math.abs(dy)) !== radius) continue;
        const cx = x + dx;
        const cy = y + dy;
        if (!inMapBounds(map, cx, cy) || !inLock(cx, cy)) continue;
        if (occupied.has(`${cx},${cy}`)) continue;
        if (!isPassable(project, map, cx, cy)) continue;
        if (componentSize(cx, cy) < totalWalkableEstimate) continue;
        if (isFurnitureOrRoadwayCell(cx, cy).bad) continue;
        if (lanes.has(cy * map.width + cx)) continue;
        if (!talkable(cx, cy)) continue;
        candidates.push({ x: cx, y: cy });
      }
    }
    if (candidates.length > 0) {
      candidates.sort((a, b) =>
        componentSize(b.x, b.y) - componentSize(a.x, a.y)
        || Number(isFurnitureOrRoadwayCell(a.x, a.y).curb) - Number(isFurnitureOrRoadwayCell(b.x, b.y).curb)
      );
      return candidates[0] ?? null;
    }
  }
  for (let radius = 0; radius <= maxRadius; radius += 1) {
    candidates.length = 0;
    for (let dy = -radius; dy <= radius; dy += 1) {
      for (let dx = -radius; dx <= radius; dx += 1) {
        if (Math.max(Math.abs(dx), Math.abs(dy)) !== radius) continue;
        const cx = x + dx;
        const cy = y + dy;
        if (!inMapBounds(map, cx, cy) || !inLock(cx, cy)) continue;
        if (occupied.has(`${cx},${cy}`)) continue;
        if (!isPassable(project, map, cx, cy)) continue;
        if (!talkable(cx, cy)) continue;
        candidates.push({ x: cx, y: cy });
      }
    }
    if (candidates.length > 0) {
      const sizes = candidates.map((cell) => componentSize(cell.x, cell.y));
      const maxSize = Math.max(...sizes);
      return candidates[sizes.indexOf(maxSize)] ?? null;
    }
  }
  return null;
}

function transferEndpoint(
  project: Project,
  map: GameMap,
  requestedX: number,
  requestedY: number,
  maxRadius = 3,
  notes?: string[],
  fixed = false,
  allowSelfLanding = false,
): { gate: Point; landing: Point } | null {
  const occupied = new Set(map.events.map((event) => `${event.x},${event.y}`));
  // 벽에서 1칸 안쪽·벽 칸 위 요청은 벽과 맞닿은 통행 칸으로 먼저 당긴다.
  // playerTouch+below 는 벽 위에서 발동하지 않는다.
  const origin = fixed ? { x: requestedX, y: requestedY } : snapFlushToWall(project, map, requestedX, requestedY, occupied);
  const cleanSnap = fixed ? origin : snapFlushToWall(project, map, requestedX, requestedY);
  // 스냅이 점유 때문에 밀려난 자리(origin != cleanSnap)는 gate 후보에서 제외한다.
  // 그렇지 않으면 문 자리(8,1)가 막혔을 때 1칸 안쪽(8,2)이 radius=0에서
  // 그대로 gate로 확정돼 "벽에서 1칸 띄운 출구"가 된다. 옆 flush 칸을 먼저 찾는다.
  const snapBlocked = cleanSnap.x !== origin.x || cleanSnap.y !== origin.y;
  const isFlushGate = (x: number, y: number): boolean => isFlushPassable(project, map, x, y);
  const landingFree = (gate: Point): Point | null => {
    // 맵 가장자리의 출입구는 맵 안쪽 칸이 먼저다 — 가장자리 줄의 옆 칸은 들어온 사람이 맵 끝에 서고, 길 폭만큼 넓힌 출구와 겹친다.
    const inward = gate.x === 0 ? [{ x: 1, y: gate.y }] : gate.x === map.width - 1 ? [{ x: gate.x - 1, y: gate.y }]
      : gate.y === 0 ? [{ x: gate.x, y: 1 }] : gate.y === map.height - 1 ? [{ x: gate.x, y: gate.y - 1 }] : [];
    const around = [
      { x: gate.x, y: gate.y + 1 }, { x: gate.x, y: gate.y - 1 },
      { x: gate.x + 1, y: gate.y }, { x: gate.x - 1, y: gate.y },
    ];
    // 길 위의 출입구로 들어온 사람은 길 위에 선다(길 끝 출구 곁 풀밭이 아니라 걸어 들어갈 길 칸).
    const roadFirst = isRoadCell(project, map, gate.x, gate.y)
      ? [...around.filter((c) => isRoadCell(project, map, c.x, c.y)), ...around.filter((c) => !isRoadCell(project, map, c.x, c.y))] : around;
    return [...inward, ...roadFirst].find((landing) => inMapBounds(map, landing.x, landing.y)
      && !occupied.has(`${landing.x},${landing.y}`)
      && canMove(project, map, landing.x, landing.y, gate.x, gate.y)
      && canMove(project, map, gate.x, gate.y, landing.x, landing.y)) ?? null;
  };
  // 문·계단·길 그림이 아닌 물건(수정·이끼·버섯 덩이…) 위 출입구는 «물건을 밟으면 순간 이동»으로 읽힌다(2026-10-25 J25: 동굴 1층 입구가 발광 이끼 위).
  const onProp = (x: number, y: number): boolean => {
    const idx = y * map.width + x;
    const tileset = readTileset(project.tilesets, map.tilesetId);
    return [map.upperTiles?.[idx], map.upperOverlayTiles?.[idx]].some((tile) => {
      if (typeof tile !== "number" || tile < 0) return false;
      const label = tileset?.tileMeta?.[tile]?.label ?? "";
      return !!label && !/계단|사다리|문|입구|출구|통로|길|다리|발판|매트|깔개|그림자|stair|ladder|door|gate|exit|path|road|bridge|mat|rug|shadow/iu.test(label);
    });
  };
  const choices: Array<{ gate: Point; landing: Point; radius: number; flush: boolean; severs: boolean; prop: boolean }> = [];
  for (let radius = snapBlocked ? 1 : 0; radius <= maxRadius; radius += 1) {
    const flushGates: Point[] = [];
    const innerGates: Point[] = [];
    for (let dy = -radius; dy <= radius; dy += 1) {
      for (let dx = -radius; dx <= radius; dx += 1) {
        if (Math.max(Math.abs(dx), Math.abs(dy)) !== radius) continue;
        const gate = { x: origin.x + dx, y: origin.y + dy };
        if (!inMapBounds(map, gate.x, gate.y) || occupied.has(`${gate.x},${gate.y}`)) continue;
        if (!isPassable(project, map, gate.x, gate.y)) continue;
        (isFlushGate(gate.x, gate.y) ? flushGates : innerGates).push(gate);
      }
    }
    for (const gate of [...flushGates, ...innerGates]) {
      const landing = landingFree(gate) ?? (allowSelfLanding ? gate : null);
      if (!landing) continue;
      choices.push({
        gate,
        landing,
        radius,
        flush: isFlushGate(gate.x, gate.y),
        severs: transferTileSeversWalk(project, map, gate.x, gate.y),
        prop: !fixed && onProp(gate.x, gate.y),
      });
    }
  }
  if (choices.length === 0) return null;
  // 유일한 통로(문간 한 칸)보다, 같은 반경 안의 막지 않는 칸을 먼저 고른다.
  // 유일한 통로보다 막지 않는 칸을 먼저. 그 안에서는 예전처럼 가까운 칸, 그다음 벽에 붙은 칸.
  choices.sort((a, b) =>
    Number(a.severs) - Number(b.severs)
    || Number(a.prop) - Number(b.prop)
    || a.radius - b.radius
    || Number(b.flush) - Number(a.flush)
    || a.gate.y - b.gate.y
    || a.gate.x - b.gate.x);
  const picked = choices[0]!;
  if (notes && !picked.prop && (picked.gate.x !== origin.x || picked.gate.y !== origin.y) && onProp(origin.x, origin.y)) {
    notes.push(`출입구 (${origin.x},${origin.y}) 는 물건 그림 위라 옆 빈 바닥 (${picked.gate.x},${picked.gate.y}) 에 두었습니다.`);
  }
  if (notes && !picked.severs) {
    const blocked = choices.find((choice) => choice.severs && (
      choice.radius < picked.radius || (choice.radius === picked.radius && choice.flush && !picked.flush)
    ));
    if (blocked) {
      notes.push(
        `출입구 (${blocked.gate.x},${blocked.gate.y}) 는 같은 맵의 두 구역을 잇는 유일한 통로라 문을 놓으면 한쪽이 막힙니다. (${picked.gate.x},${picked.gate.y}) 에 두었습니다.`,
      );
    }
  }
  return { gate: picked.gate, landing: picked.landing };
}

/**
 * 출입구 자리를 못 찾은 **실제 원인**을 짚는다.
 *
 * 종전 문구는 원인과 무관하게 "get_map_region으로 주변 구조물과 통행 지형을 확인하세요" 였다.
 * 2026-08-28 실측에서 대상이 구조물 0인 잔디 단색 맵이었는데도 같은 안내가 나갔고, 모델은
 * 지형을 확인해 봐야 소용없는 상태에서 3연속 같은 실패를 반복했다. 실패 경로는 셋뿐이므로
 * (범위 밖 / 이벤트 점유 / 통행 불가) 어느 쪽인지 세어서 알려준다.
 */
/**
 * transferEndpoint + 도달성 보정. 맵에 이미 플레이어가 서는 칸(시작 위치·들어오는 착지점)이 있는데
 * 요청 자리가 거기서 걸어 닿지 않으면, 같은 가장자리의 가장 가까운 닿는 칸으로 옮긴다.
 * 닿는 후보가 없으면 실패한다. doorAt으로 연결한 문앞은 다른 칸으로 옮기지 않는다.
 * 후보마다 「이 배치로 기존 출입구가 봉쇄되지 않는가」도 잰다(2026-09-24 추격 호러 r8: 앵커 검사만으로는 못 잡은 문 봉쇄).
 */
export function resolveTransferEndpoint(
  project: Project,
  map: GameMap,
  requested: { x: number; y: number; doorAt?: Point; /** 트리거를 문 그림 칸(doorAt)에 올린다 — 문앞 칸은 반대쪽에서 온 착지가 된다. */ triggerOnDoor?: boolean; /** x,y 를 그대로 출입구 칸으로 쓴다(벽 쪽으로 당기거나 옆 칸으로 옮기지 않는다 — 길 끝 출구). */ exact?: boolean },
  label: "A" | "B",
  notes: string[],
): { gate: Point; landing: Point } | null {
  const fixed = requested.doorAt !== undefined || requested.exact === true;
  // 4방향 외벽 문(남/북/동/서)을 모두 지원한다: doorAt 은 문 칸이며 출입구(x,y)는 doorAt 과 상하좌우 1칸 인접한 문앞 칸이어야 한다.
  if (requested.doorAt && (!inMapBounds(map, requested.doorAt.x, requested.doorAt.y)
    || Math.abs(requested.x - requested.doorAt.x) + Math.abs(requested.y - requested.doorAt.y) !== 1)) {
    // 실측(2026-10-22 여관·상점 문): 조수가 x,y 와 doorAt 에 같은 칸을 넣어 두 번 거부됐다 — 받은 값과 고친 두 가지 모양을 그대로 보여 준다.
    const door = requested.doorAt;
    throw new ToolError(`${label}: doorAt은 문 칸이며 출입구(x,y)는 문과 상하좌우 1칸 인접한 문앞 칸(남쪽 문이면 x=doorAt.x, y=doorAt.y+1)이어야 합니다 — 받은 값 x,y=(${requested.x},${requested.y}), doorAt=(${door.x},${door.y}). `
      + `문이 (${door.x},${door.y}) 이면 {x:${door.x},y:${door.y + 1},doorAt:{x:${door.x},y:${door.y}}}, 문앞이 (${requested.x},${requested.y}) 이면 {x:${requested.x},y:${requested.y},doorAt:{x:${requested.x},y:${requested.y - 1}}}. 문 그림이 없으면 doorAt 을 빼세요.`, { code: 'transfer-door-mismatch', mapId: map.id });
  }
  const localNotes: string[] = [];
  const onDoorSelf = Boolean(requested.triggerOnDoor && requested.doorAt
    && !map.events.some((event) => event.x === requested.doorAt!.x && event.y === requested.doorAt!.y));
  const endpoint = transferEndpoint(project, map, requested.x, requested.y, fixed ? 0 : 3, localNotes, fixed, onDoorSelf);
  const reach = walkableFromAnchors(project, map);
  // 앵커도 후보 시작점(원자리)도 없으면 후보를 지어내지 않는다 — 실패 원인 안내(A:/B:)를 유지.
  // 맵 밖 좌표(근처 반경에서도 자리를 못 찾은 경우)는 다른 칸으로 지어 옮기지 않는다 — 맵 크기 안내(A:/B:)로 실패시킨다.
  if (!endpoint && (!reach || !inMapBounds(map, requested.x, requested.y))) {
    notes.push(...localNotes);
    return endpoint;
  }
  const reached = (point: Point): boolean => reach !== null && reach.has(point.y * map.width + point.x);
  // 봉쇄 판정은 트리거가 실제로 서는 칸으로 한다. 문 그림 칸에 올릴 끝은 문앞 칸(candidate.gate)이 아니라 문 칸이 트리거다 —
  // 전에는 문앞 칸을 트리거로 보고 쟀고, 집 앞 한 칸 길(유일한 통로)에서는 「한쪽이 막힌다」며 출입구를 옆 맨바닥으로 옮겼다
  // (2026-11-11 마을 문 앞 칸 탐침: 50번 가운데 5번, 문 28개 가운데 5개).
  const door = requested.triggerOnDoor ? requested.doorAt : undefined;
  const rejectReason = (candidate: { gate: Point; landing: Point }): string | null => {
    if (reach && (!reached(candidate.gate) || (!door && !reached(candidate.landing)))) return "reach";
    if (door) {
      const front = candidate.gate.y * map.width + candidate.gate.x;
      // 막힌 문 그림 칸의 트리거는 부딪혀 열린다 — 걷는 칸을 하나도 차지하지 않으니 문앞이 방 바닥에 붙어 있기만 하면 된다.
      if (!isPassable(project, map, door.x, door.y)) return transferGatesStayApproachable(project, map).group.has(front) ? null : '문앞 칸이 방 바닥과 갈라진 주머니 칸이다';
      const check = transferGatesStayApproachable(project, map, door);
      if (!check.ok) return `기존 출입구 ${check.sealed.join(', ')} 이(가) 봉쇄된다`;
      return check.group.has(front) ? null : '문앞 칸이 방 바닥과 갈라진 주머니 칸이다';
    }
    const check = transferGatesStayApproachable(project, map, candidate.gate);
    if (!check.ok) return `기존 출입구 ${check.sealed.join(', ')} 이(가) 봉쇄된다`;
    if (!check.group.has(candidate.landing.y * map.width + candidate.landing.x)) return '착지점이 방 바닥과 갈라진 주머니 칸이다';
    return null;
  };
  let firstReject: string | null = null;
  if (endpoint) {
    firstReject = rejectReason(endpoint);
    if (!firstReject) {
      notes.push(...localNotes);
      return endpoint;
    }
  } else {
    firstReject = "reach";
  }
  if (fixed) {
    throw new ToolError(`문앞 (${requested.x},${requested.y})에 안전한 출입구를 만들 수 없습니다: ${firstReject === 'reach' ? '시작 위치·기존 입구에서 닿는 문앞과 인접 착지 칸이 필요합니다' : firstReject}. 문을 옆 칸으로 대신 연결하지 않습니다. 문앞의 장애물을 치우거나 길을 먼저 내세요.`, { code: 'transfer-door-blocked', mapId: map.id, x: requested.x, y: requested.y });
  }
  // 후보: 앵커에서 닿는 칸(anchors 없으면 통행 칸 전부)을 가까운 순으로.
  const fallbackCells: Point[] | null = reach ? null : (() => {
    const out: Point[] = [];
    for (let y = 0; y < map.height; y += 1) {
      for (let x = 0; x < map.width; x += 1) {
        if (isPassable(project, map, x, y)) out.push({ x, y });
      }
    }
    out.sort((a, b) => (Math.abs(a.x - requested.x) + Math.abs(a.y - requested.y)) - (Math.abs(b.x - requested.x) + Math.abs(b.y - requested.y)) || a.y - b.y || a.x - b.x);
    return out.slice(0, 60);
  })();
  const candidates = reach ? reachableGateCandidates(map, reach, requested).slice(0, 60) : fallbackCells ?? [];
  for (const candidate of candidates) {
    const alt = transferEndpoint(project, map, candidate.x, candidate.y, 0);
    if (!alt) continue;
    const reason = rejectReason(alt);
    if (reason) {
      if (firstReject === "reach" && reason !== "reach") firstReject = reason;
      continue;
    }
    if (firstReject === "reach") {
      notes.push(`출입구 ${label} (${requested.x},${requested.y}) 는 ${map.name} 의 시작 위치·다른 입구에서 걸어 닿지 않아 가장 가까운 닿는 칸 (${alt.gate.x},${alt.gate.y}) 로 옮겼습니다.`);
    } else {
      notes.push(`출입구 ${label} (${requested.x},${requested.y}) 는 ${firstReject} — 가장 가까운 다른 자리 (${alt.gate.x},${alt.gate.y}) 로 옮겼습니다.`);
    }
    return alt;
  }
  if (endpoint) {
    notes.push(...localNotes);
    if (firstReject === "reach") {
      notes.push(`출입구 ${label} (${endpoint.gate.x},${endpoint.gate.y}) 는 ${map.name} 의 시작 위치·다른 입구에서 걸어 닿지 않습니다 — 길을 먼저 내거나 show_map_region 으로 닿는 칸을 확인하세요.`);
    } else {
      notes.push(`출입구 ${label} (${endpoint.gate.x},${endpoint.gate.y}) 는 ${firstReject} — 봉쇄를 피한 자리를 찾지 못했습니다. 기존 문(move_event)을 옮기거나 빈 자리로 좌표를 바꿔 다시 create_transfer_pair 하세요.`);
    }
  }
  if (endpoint) throw new ToolError(notes[notes.length - 1]!, { code: firstReject === 'reach' ? 'transfer-unreachable' : 'transfer-sealed', mapId: map.id, x: requested.x, y: requested.y });
  return null;
}

function transferEndpointFailure(
  project: Project,
  map: GameMap,
  requestedX: number,
  requestedY: number,
  maxRadius = 3,
): string {
  const occupied = new Set(map.events.map((event) => `${event.x},${event.y}`));
  let inBounds = 0;
  let blockedByEvent = 0;
  let noLanding = 0;
  let usable = 0;
  for (let dy = -maxRadius; dy <= maxRadius; dy += 1) {
    for (let dx = -maxRadius; dx <= maxRadius; dx += 1) {
      const x = requestedX + dx;
      const y = requestedY + dy;
      if (!inMapBounds(map, x, y)) continue;
      inBounds += 1;
      if (occupied.has(`${x},${y}`)) {
        blockedByEvent += 1;
        continue;
      }
      // transferEndpoint 와 같은 판정: 착지 칸이 있고 출입구 칸과 달라야 쓸 수 있다.
      // 착지가 이벤트에 점유돼 있으면 재전이 루프이므로 쓸 수 없다.
      const landing = passableLanding(project, map, x, y);
      if (landing && !(landing.x === x && landing.y === y) && !occupied.has(`${landing.x},${landing.y}`)) usable += 1;
      else noLanding += 1;
    }
  }
  const where = `'${map.name}'(${map.id}, ${map.width}×${map.height})의 (${requestedX},${requestedY})`;
  if (inBounds === 0) {
    return `${where} 는 반경 ${maxRadius}칸까지 전부 맵 밖입니다. 좌표를 맵 크기(0..${map.width - 1}, 0..${map.height - 1}) 안으로 잡으세요.`;
  }
  if (blockedByEvent === inBounds) {
    return `${where} 주변 ${inBounds}칸이 전부 기존 이벤트로 점유돼 있습니다. 빈 자리를 골라 좌표를 옮기세요.`;
  }
  // usable > 0 인데 여기까지 왔다면 transferEndpoint 의 반경(3) 밖 후보를 센 것이다 — 좌표만 당기면 된다.
  if (usable > 0) {
    return `${where} 기준 반경 ${maxRadius}칸 안에서는 자리를 못 찾았습니다(조금 더 바깥에 쓸 만한 칸 ${usable}개). 출입구 좌표를 그쪽으로 옮기세요.`;
  }
  return (
    `${where} 주변에 통행 가능한 착지 칸이 붙은 자리가 없습니다 — 후보 ${noLanding}칸 모두 이웃 4방향이 통행 불가입니다. ` +
    `맵이 아직 비어 있다면 먼저 fill_region/place_terrain_house 등으로 바닥과 구조를 만든 뒤 연결하세요.`
  );
}

function parseNpcSchedule(project: Project, raw: unknown, label: string): NpcScheduleEntry[] {
  if (!Array.isArray(raw)) throw new ToolError(`${label}는 배열이어야 합니다.`, { code: "npc-schedule" });
  return raw.map((entryRaw, index): NpcScheduleEntry => {
    if (typeof entryRaw !== "object" || entryRaw === null || Array.isArray(entryRaw)) {
      throw new ToolError(`${label}[${index}]는 객체여야 합니다.`, { code: "npc-schedule" });
    }
    const entry = entryRaw as Record<string, unknown>;
    const at = scheduleAt(project, entry.at, `${label}[${index}].at`);
    const facing = entry.facing === undefined ? undefined : dirArg(entry.facing, `${label}[${index}].facing`);
    const activity = cleanOptionalString(entry.activity);
    return {
      when: parseScheduleWhen(entry.when, `${label}[${index}].when`),
      at,
      ...(facing ? { facing } : {}),
      ...(activity ? { activity } : {}),
    };
  });
}

function parseScheduleWhen(raw: unknown, label: string): NpcScheduleWhen {
  if (typeof raw !== "object" || raw === null || Array.isArray(raw)) {
    throw new ToolError(`${label}은 객체여야 합니다.`, { code: "npc-schedule-when" });
  }
  const record = raw as Record<string, unknown>;
  const timePhase = record.timePhase;
  const season = record.season;
  return {
    ...(timePhase !== undefined ? { timePhase: parseTimePhaseArg(timePhase, `${label}.timePhase`) } : {}),
    ...(record.hourRange !== undefined ? { hourRange: numberPair(record.hourRange, `${label}.hourRange`) } : {}),
    ...(season !== undefined ? { season: parseSeasonArg(season, `${label}.season`) } : {}),
    ...(record.dayRange !== undefined ? { dayRange: numberPair(record.dayRange, `${label}.dayRange`) } : {}),
    ...(record.weather !== undefined ? { weather: parseWeatherArg(record.weather, `${label}.weather`) } : {}),
  };
}

function scheduleAt(project: Project, raw: unknown, label: string): NpcScheduleEntry["at"] {
  if (typeof raw !== "object" || raw === null || Array.isArray(raw)) {
    throw new ToolError(`${label}은 {mapId,x,y} 객체여야 합니다.`, { code: "npc-schedule-at" });
  }
  const record = raw as Record<string, unknown>;
  const mapId = stringArg(record.mapId, `${label}.mapId`);
  if (typeof record.x !== "number" || typeof record.y !== "number") {
    throw new ToolError(`${label}.x/y 숫자가 필요합니다.`, { code: "npc-schedule-at" });
  }
  const x = Math.trunc(record.x);
  const y = Math.trunc(record.y);
  assertPassableSchedulePoint(project, mapId, x, y, label);
  return { mapId, x, y };
}

function routineSchedule(project: Project, mapId: string, home: Point, rawRoutine: unknown): NpcScheduleEntry[] {
  if (rawRoutine === undefined) return [];
  if (typeof rawRoutine !== "object" || rawRoutine === null || Array.isArray(rawRoutine)) {
    throw new ToolError("dailyRoutine은 {workAt,workHours} 객체여야 합니다.", { code: "daily-routine" });
  }
  const routine = rawRoutine as Record<string, unknown>;
  const workAt = workPoint(project, mapId, routine.workAt, "dailyRoutine.workAt");
  const [start, end] = numberPair(routine.workHours, "dailyRoutine.workHours");
  if (start < 0 || end > 48 || start >= end) {
    throw new ToolError("dailyRoutine.workHours는 0~48 사이의 [start,end] 오름차순 범위여야 합니다.", { code: "daily-routine-hours" });
  }
  const homeEntry = (when: NpcScheduleWhen): NpcScheduleEntry => ({
    when,
    at: { mapId, x: home.x, y: home.y },
    facing: "down",
    activity: "home",
  });
  return [
    ...(start > 0 ? [homeEntry({ hourRange: [0, start] })] : []),
    { when: { hourRange: [start, end] }, at: workAt, facing: "down", activity: "work" },
    ...(end < 48 ? [homeEntry({ hourRange: [end, 48] })] : []),
  ];
}

function workPoint(project: Project, defaultMapId: string, raw: unknown, label: string): NpcScheduleEntry["at"] {
  if (typeof raw !== "object" || raw === null || Array.isArray(raw)) {
    throw new ToolError(`${label}은 {mapId?,x,y} 객체여야 합니다.`, { code: "daily-routine-work" });
  }
  const record = raw as Record<string, unknown>;
  const mapId = typeof record.mapId === "string" && record.mapId.trim() ? record.mapId.trim() : defaultMapId;
  if (typeof record.x !== "number" || typeof record.y !== "number") {
    throw new ToolError(`${label}.x/y 숫자가 필요합니다.`, { code: "daily-routine-work" });
  }
  const x = Math.trunc(record.x);
  const y = Math.trunc(record.y);
  assertPassableSchedulePoint(project, mapId, x, y, label);
  return { mapId, x, y };
}

/**
 * 주민 대사 페이지 조립. **조건 없는 대사는 페이지를 나누지 않는다.**
 *
 * 실측 결함(이 변경에서 발견): 기본 인사 페이지를 항상 먼저 넣고 dialogue 항목마다 페이지를
 * 하나씩 밀어넣었다. dialogue 에 when 이 없는 항목이 둘이면 조건 없는 페이지가 셋이 되고,
 * 런타임은 조건이 맞는 **마지막** 페이지 하나만 실행하므로 앞의 둘은 영원히 안 나온다
 * (`make_villager` 가 dialogue 2줄로 "대사 페이지 3개" 를 보고하면서 실제로는 마지막 1줄만
 * 나왔다). 조건 없는 대사는 한 페이지의 여러 줄로 합쳐야 저작 의도대로 전부 나온다.
 */
function villagerPages(rawDialogue: unknown, schedule: readonly NpcScheduleEntry[], warnings: string[]): SimplePage[] {
  const conditional: SimplePage[] = [];
  const defaultLines: string[] = [];
  if (rawDialogue !== undefined) {
    if (!Array.isArray(rawDialogue)) throw new ToolError("dialogue는 {when?,text}[] 배열이어야 합니다.", { code: "villager-dialogue" });
    rawDialogue.forEach((entry, index) => {
      const page = dialoguePageFromRecord(entry, index, warnings);
      if (!page) return;
      if ((page.conditions ?? []).length === 0) defaultLines.push(...(page.lines ?? []));
      else conditional.push(page);
    });
  }
  // 조건 없는 대사가 없으면 기본 페이지는 **대사 없이** 만든다 — 인사말을 대신 넣지 않는다. 대사 없는
  // 페이지는 세션의 캐스트 라이터(ai/npcCast)가 테마·이웃·세계관에 맞춰 채우고, 그마저 실패하면 모델에게
  // 되돌아간다. 고정 인사·"일하는 중이야" 류가 모든 마을을 같게 만들었다(2026-09-03).
  const basePage: SimplePage = { lines: defaultLines };
  const pages: SimplePage[] = [basePage, ...conditional];
  if (pages.length === 1) {
    for (const activity of activityLabels(schedule)) {
      pages.push({ conditions: [{ kind: "npcActivity", activity }], lines: [] });
    }
  }
  return pages;
}

function dialoguePageFromRecord(raw: unknown, index: number, warnings: string[]): SimplePage | null {
  if (typeof raw !== "object" || raw === null || Array.isArray(raw)) {
    throw new ToolError(`dialogue[${index}]는 {when?,text} 객체여야 합니다.`, { code: "villager-dialogue" });
  }
  const record = raw as Record<string, unknown>;
  const text = cleanOptionalString(record.text);
  if (!text) {
    warnings.push(`dialogue[${index}] text가 비어 있어 건너뜁니다.`);
    return null;
  }
  return {
    lines: [text],
    conditions: dialogueConditionsFromWhen(record.when, `dialogue[${index}].when`, warnings),
  };
}

function dialogueConditionsFromWhen(raw: unknown, label: string, warnings: string[]): EventPageCondition[] {
  if (raw === undefined || raw === null) return [];
  if (typeof raw !== "object" || Array.isArray(raw)) {
    throw new ToolError(`${label}은 객체여야 합니다.`, { code: "villager-dialogue-when" });
  }
  const record = raw as Record<string, unknown>;
  const conditions: EventPageCondition[] = [];
  const activity = cleanOptionalString(record.npcActivity ?? record.activity);
  if (activity) conditions.push({ kind: "npcActivity", activity });
  if (record.timePhase !== undefined) conditions.push({ kind: "timePhase", phase: parseTimePhaseArg(record.timePhase, `${label}.timePhase`) });
  if (record.season !== undefined) conditions.push({ kind: "season", season: parseSeasonArg(record.season, `${label}.season`) });
  const switchId = cleanOptionalString(record.switchId);
  if (switchId) {
    const value = record.switchValue === false || record.value === false ? false : true;
    conditions.push({ kind: "switch", switchId, value });
  }
  const selfSwitchRaw = record.selfSwitch ?? record.selfSwitchKey;
  if (selfSwitchRaw !== undefined) {
    conditions.push({
      kind: "selfSwitch",
      key: parseSelfSwitchKey(selfSwitchRaw, `${label}.selfSwitch`),
      value: record.value === false ? false : true,
    });
  }
  const variableId = cleanOptionalString(record.variableId);
  if (variableId) {
    conditions.push({
      kind: "variable",
      variableId,
      op: parseVariableOp(record.op, `${label}.op`),
      value: numberArg(record.value, `${label}.value`),
    });
  }
  const itemId = cleanOptionalString(record.itemId);
  if (itemId) {
    conditions.push({ kind: "item", itemId, present: record.present === false ? false : true });
  }
  if (record.friendshipAtLeast !== undefined) {
    conditions.push({ kind: "friendshipAtLeast", value: numberArg(record.friendshipAtLeast, `${label}.friendshipAtLeast`) });
  }
  if (record.hourRange !== undefined) warnings.push(`${label}.hourRange는 이벤트 페이지 조건으로 직접 표현되지 않아 무시됩니다.`);
  if (record.dayRange !== undefined) warnings.push(`${label}.dayRange는 이벤트 페이지 조건으로 직접 표현되지 않아 무시됩니다.`);
  return conditions;
}

const SELF_SWITCH_KEYS: readonly SelfSwitchKey[] = ["A", "B", "C", "D"];
const VARIABLE_OPS = ["==", ">=", "<=", ">", "<", "!="] as const;

function parseSelfSwitchKey(raw: unknown, label: string): SelfSwitchKey {
  if (typeof raw === "string" && (SELF_SWITCH_KEYS as readonly string[]).includes(raw)) return raw as SelfSwitchKey;
  throw new ToolError(`${label}은 A/B/C/D 중 하나여야 합니다.`, { code: "self-switch-key" });
}

function parseVariableOp(raw: unknown, label: string): (typeof VARIABLE_OPS)[number] {
  if (typeof raw === "string" && (VARIABLE_OPS as readonly string[]).includes(raw)) {
    return raw as (typeof VARIABLE_OPS)[number];
  }
  if (raw === undefined) return ">=";
  throw new ToolError(`${label}은 ==/>=/<=/>/</!= 중 하나여야 합니다.`, { code: "variable-op" });
}

function numberArg(raw: unknown, label: string): number {
  if (typeof raw === "number" && Number.isFinite(raw)) return Math.trunc(raw);
  throw new ToolError(`${label} 숫자가 필요합니다.`, { code: "number-arg" });
}

function commandsRaiseVariable(commands: readonly Command[] | undefined, variableId: string): boolean {
  for (const command of commands ?? []) {
    if (command.kind === "setVariable" && command.variableId === variableId && command.op === "+=" && typeof command.value === "number" && command.value > 0) return true;
    if (command.kind === "choices") {
      if (command.options.some((option) => commandsRaiseVariable(option.branch, variableId))) return true;
      if (commandsRaiseVariable(command.cancelBranch, variableId)) return true;
    } else if (command.kind === "presentItem") {
      if (command.options.some((option) => commandsRaiseVariable(option.branch, variableId))) return true;
      if (commandsRaiseVariable(command.otherwiseBranch, variableId) || commandsRaiseVariable(command.cancelBranch, variableId)) return true;
    } else if (command.kind === "fork") {
      if (commandsRaiseVariable(command.then, variableId) || commandsRaiseVariable(command.else, variableId)) return true;
    }
  }
  return false;
}

/** 더 높은 엔딩 문턱이 있는 변수를 올리는 페이지를, 그보다 낮은 조건 페이지가 덮지 않게 분기로 접는다. */
function keepGainPageBelowHigherEnding(project: Project, event: GameEvent, warnings: string[]): void {
  const pages = event.pages;
  if (!pages || pages.length < 2) return;
  for (let index = pages.length - 1; index >= 1; index -= 1) {
    const page = pages[index];
    if (!page || page.conditions.length !== 1) continue;
    const condition = page.conditions[0];
    if (!condition || condition.kind !== "variable" || (condition.op !== ">=" && condition.op !== ">")) continue;
    const capped = (project.endings ?? []).some((ending) => ending.conditions.some((entry) =>
      entry.kind === "variable" && entry.variableId === condition.variableId
      && (entry.op === ">=" || entry.op === ">") && entry.value > condition.value));
    if (!capped) continue;
    const host = pages.slice(0, index).find((earlier) => commandsRaiseVariable(earlier.commands, condition.variableId));
    if (!host) continue;
    // 분기를 앞세우면 문턱에 닿는 날 호감 상승보다 데이트 선택지가 먼저 떠서 상승이 멈춘다.
    host.commands = [...host.commands, { kind: "fork", condition, then: page.commands }];
    pages.splice(index, 1);
    warnings.push(
      `변수 ${condition.variableId} ${condition.op} ${condition.value} 페이지가 그 변수를 올리는 앞 페이지를 덮어, 더 높은 엔딩 문턱에 닿지 못합니다. 그 페이지 명령을 앞 페이지의 조건 분기로 옮겼습니다.`,
    );
  }
}

function eventUsesFriendship(event: GameEvent): boolean {
  const blob = JSON.stringify(event.pages ?? []);
  return blob.includes("friendshipAtLeast") || blob.includes("changeFriendship") || blob.includes("getFriendship");
}

function activityLabels(schedule: readonly NpcScheduleEntry[]): string[] {
  return [...new Set(schedule.map((entry) => entry.activity).filter((activity): activity is string => typeof activity === "string" && activity.trim().length > 0))];
}

function parseFriendshipLines(raw: unknown): { unlock?: string; after?: string } | undefined {
  if (raw === undefined) return undefined;
  if (typeof raw !== "object" || raw === null || Array.isArray(raw)) {
    throw new ToolError("friendshipLines는 {unlock?, after?} 객체여야 합니다.", { code: "friendship-lines" });
  }
  const record = raw as Record<string, unknown>;
  const unlock = cleanOptionalString(record.unlock);
  const after = cleanOptionalString(record.after);
  return { ...(unlock ? { unlock } : {}), ...(after ? { after } : {}) };
}

function assertPassableSchedulePoint(project: Project, mapId: string, x: number, y: number, label: string): void {
  const map = requireMap(project, mapId);
  if (!inMapBounds(map, x, y)) throw new ToolError(`${label} 좌표가 맵 밖입니다: (${x}, ${y})`, { code: "npc-schedule-bounds", mapId, x, y });
  if (!isPassable(project, map, x, y)) throw new ToolError(`${label} 좌표가 통행 불가입니다: (${x}, ${y})`, { code: "npc-schedule-passable", mapId, x, y });
}

function numberPair(raw: unknown, label: string): readonly [number, number] {
  if (!Array.isArray(raw) || raw.length !== 2 || typeof raw[0] !== "number" || typeof raw[1] !== "number") {
    throw new ToolError(`${label}는 숫자 2개 배열이어야 합니다.`, { code: "number-pair" });
  }
  return [raw[0], raw[1]];
}

function dirArg(raw: unknown, label: string): Dir {
  if (typeof raw === "string" && DIRS.includes(raw as Dir)) return raw as Dir;
  throw new ToolError(`${label}은 down/left/right/up 중 하나여야 합니다.`, { code: "direction" });
}

function parseTimePhaseArg(raw: unknown, label: string): NonNullable<NpcScheduleWhen["timePhase"]> {
  if (typeof raw === "string" && isTimePhase(raw)) return raw;
  throw new ToolError(`${label}은 morning/day/evening/night 중 하나여야 합니다.`, { code: "time-phase" });
}

function parseSeasonArg(raw: unknown, label: string): NonNullable<NpcScheduleWhen["season"]> {
  if (typeof raw === "string" && isSeason(raw)) return raw;
  throw new ToolError(`${label}은 spring/summer/fall/winter 중 하나여야 합니다.`, { code: "season" });
}

function parseWeatherArg(raw: unknown, label: string): NonNullable<NpcScheduleWhen["weather"]> {
  if (isWeatherKind(raw)) return raw;
  throw new ToolError(`${label}은 none/rain/storm/snow/fog 중 하나여야 합니다.`, { code: "weather" });
}

function stringArg(raw: unknown, label: string): string {
  if (typeof raw === "string" && raw.trim()) return raw.trim();
  throw new ToolError(`${label} 문자열이 필요합니다.`, { code: "string-arg" });
}

function cleanOptionalString(raw: unknown): string | undefined {
  return typeof raw === "string" && raw.trim() ? raw.trim() : undefined;
}

const TRANSFER_END_SCHEMA = {
  type: "object" as const,
  properties: {
    mapId: { type: "string" as const },
    x: { type: "integer" as const },
    y: { type: "integer" as const },
    width: { type: "integer" as const, minimum: 1, maximum: 16, description: "가로 칸 수(기본 1). 넓은 문·북/남쪽 통로면 실제 폭을 지정." },
    height: { type: "integer" as const, minimum: 1, maximum: 16, description: "세로 칸 수(기본 1). 동/서쪽 다차선 도로·세로 출구면 실제 높이를 지정." },
    cells: { type: "array" as const, items: COORD_SCHEMA, maxItems: 16, description: "비정형·임의 다중 칸 출입구 좌표 목록(지정 시 x/y/width/height 대신 사용)." },
    doorAt: COORD_SCHEMA,
  },
  required: ["mapId"],
};

type TransferEndInput = {
  mapId: string;
  x?: number;
  y?: number;
  width?: number;
  height?: number;
  cells?: readonly Point[];
  doorAt?: Point;
};

function expandTransferEndCells(end: TransferEndInput, label: "A" | "B"): { cells: Point[]; explicitMulti: boolean } {
  if (Array.isArray(end.cells) && end.cells.length > 0) {
    const seen = new Set<string>();
    const list: Point[] = [];
    for (const c of end.cells) {
      if (!c || typeof c.x !== "number" || typeof c.y !== "number") {
        throw new ToolError(`출입구 ${label}의 cells 항목은 {x,y} 숫자 좌표여야 합니다.`, { code: "transfer-invalid-cells" });
      }
      const x = Math.trunc(c.x), y = Math.trunc(c.y);
      const k = `${x},${y}`;
      if (!seen.has(k)) { seen.add(k); list.push({ x, y }); }
    }
    if (list.length > 16) throw new ToolError(`출입구 ${label}는 한 번에 최대 16칸까지 지정할 수 있습니다(요청 ${list.length}칸).`, { code: "transfer-too-wide" });
    return { cells: list, explicitMulti: list.length > 1 };
  }
  if (typeof end.x !== "number" || typeof end.y !== "number") {
    throw new ToolError(`출입구 ${label}에 x, y 좌표(또는 cells 목록)가 필요합니다.`, { code: "transfer-missing-coord" });
  }
  const x = Math.trunc(end.x), y = Math.trunc(end.y);
  const w = typeof end.width === "number" && Number.isFinite(end.width) ? Math.max(1, Math.trunc(end.width)) : 1;
  const h = typeof end.height === "number" && Number.isFinite(end.height) ? Math.max(1, Math.trunc(end.height)) : 1;
  if (w * h > 16) throw new ToolError(`출입구 ${label} 크기(${w}×${h}=${w * h}칸)가 너무 큽니다(최대 16칸).`, { code: "transfer-too-wide" });
  const list: Point[] = [];
  for (let dy = 0; dy < h; dy++) for (let dx = 0; dx < w; dx++) list.push({ x: x + dx, y: y + dy });
  return { cells: list, explicitMulti: list.length > 1 };
}

function eventTransfersToMap(ev: GameEvent, targetMapId: string): boolean {
  let hit = false;
  const walk = (n: unknown): void => {
    if (hit) return;
    if (Array.isArray(n)) { for (const x of n) walk(x); return; }
    if (!n || typeof n !== "object") return;
    const r = n as Record<string, unknown>;
    if (r.kind === "transfer" && r.mapId === targetMapId) { hit = true; return; }
    for (const v of Object.values(r)) if (v && typeof v === "object") walk(v);
  };
  walk(ev.pages?.length ? ev.pages : ev.commands);
  return hit;
}

function eventHasAnyTransfer(ev: GameEvent): boolean {
  let hit = false;
  const walk = (n: unknown): void => {
    if (hit) return;
    if (Array.isArray(n)) { for (const x of n) walk(x); return; }
    if (!n || typeof n !== "object") return;
    const r = n as Record<string, unknown>;
    if (r.kind === "transfer" && typeof r.mapId === "string") { hit = true; return; }
    for (const v of Object.values(r)) if (v && typeof v === "object") walk(v);
  };
  walk(ev.pages?.length ? ev.pages : ev.commands);
  return hit;
}

function eventHasTouchTrigger(ev: GameEvent): boolean {
  if (ev.pages && ev.pages.length > 0) {
    return ev.pages.some((p) => p.trigger?.kind === "playerTouch" || p.trigger?.kind === "touch" || p.trigger?.kind === "eventTouch");
  }
  const tk = ev.trigger?.kind;
  return tk === "playerTouch" || tk === "touch" || tk === "eventTouch";
}

const PLAIN_GATE_CMD_KINDS = new Set(["transfer", "playAudio", "wait", "setMoveRoute", "changeGraphic", "changeEventGraphic"]);

/** buildGateEvent + kitDoorOpenCommands 가 앞쪽에 붙인 자동 문 열기 시퀀스(showAnimation(DOOR_OPEN_FX_ID) + 해당 키트 문 changeTile들)를 벗긴 나머지 명령을 돌려준다. */
function stripGeneratedKitDoorPrefix(commands: readonly Command[], project: Project, map: GameMap, at: Point): readonly Command[] {
  const first = commands[0] as { kind?: unknown; animationId?: unknown; target?: { x?: unknown; y?: unknown } } | undefined;
  if (!first || first.kind !== "showAnimation" || first.animationId !== DOOR_OPEN_FX_ID) return commands;
  if (first.target?.x !== at.x || first.target?.y !== at.y) return commands;
  const door = findKitDoor(project, map, at);
  if (!door) return commands;
  let idx = 1;
  const remaining = new Set(door.changes.map((c) => `${c.layer}:${c.x},${c.y}:${c.open}`));
  while (idx < commands.length && remaining.size > 0) {
    const cmd = commands[idx] as { kind?: unknown; mapId?: unknown; layer?: unknown; x?: unknown; y?: unknown; tile?: unknown };
    if (cmd.kind !== "changeTile" || cmd.mapId !== map.id) break;
    const key = `${String(cmd.layer)}:${String(cmd.x)},${String(cmd.y)}:${String(cmd.tile)}`;
    if (!remaining.has(key)) break;
    remaining.delete(key);
    idx += 1;
  }
  return remaining.size === 0 ? commands.slice(idx) : commands;
}

/** 잠금 조건·복수 페이지·action/autorun 저작 트리거·대사/스위치·루트 분기 등 사용자 저작 로직이 있는 이동 이벤트인가(무조건 덮어쓰지 않고 보존한다). */
function isCustomOrLockedTransfer(ev: GameEvent, project: Project, map: GameMap): boolean {
  const isTouchKind = (tk: unknown): boolean => tk === "playerTouch" || tk === "touch";
  const hasNonPlainCommands = (cmds: readonly Command[] | undefined): boolean => {
    const rest = stripGeneratedKitDoorPrefix(cmds ?? [], project, map, { x: ev.x, y: ev.y });
    for (const cmd of rest) {
      const kind = (cmd as { kind?: unknown })?.kind;
      if (typeof kind === "string" && !PLAIN_GATE_CMD_KINDS.has(kind)) return true;
    }
    return false;
  };
  const pages = ev.pages ?? [];
  if (pages.length > 1) return true;
  if (pages.length > 0) {
    for (const p of pages) {
      if ((p.conditions?.length ?? 0) > 0) return true;
      if (!isTouchKind(p.trigger?.kind)) return true;
      if (hasNonPlainCommands(p.commands)) return true;
    }
    return false;
  }
  if (ev.condition) return true;
  if (!isTouchKind(ev.trigger?.kind)) return true;
  return hasNonPlainCommands(ev.commands);
}

/** 기존 잠금/커스텀 이동 이벤트의 페이지·조건을 보존하면서 대상 맵으로 가는 transfer 목적지만 갱신한다. */
function updateTransferCommandsToMap(ev: GameEvent, targetMapId: string, x: number, y: number, direction: Dir, fade: TransferFade): void {
  const walk = (node: unknown): void => {
    if (Array.isArray(node)) { for (const item of node) walk(item); return; }
    if (!node || typeof node !== "object") return;
    const r = node as Record<string, unknown>;
    if (r.kind === "transfer" && r.mapId === targetMapId) {
      r.x = x; r.y = y; r.direction = direction; r.fade = fade;
      return;
    }
    for (const v of Object.values(r)) if (v && typeof v === "object") walk(v);
  };
  walk(ev.pages?.length ? ev.pages : ev.commands);
}

const createTransferPair: ToolDefinition = {
  name: "create_transfer_pair",
  description:
    "두 맵 사이 양방향 출입구를 한 번에 원자적으로 생성한다(단일 칸 · 가로/세로 다중 칸 · 비정형 cells 모두 지원). "
    + "인자 {a:{mapId,x,y,width?,height?,cells?,doorAt?}, b:{mapId,x,y,width?,height?,cells?,doorAt?}}. "
    + "넓은 도로(세로 2~4칸), 숲길 개방 통로, 대형 문(3칸 성문·두 짝 문), 넓은 실내 출구는 inspect 로 실제 폭을 확인해 width/height 또는 cells 로 직접 지정한다 — 차선별 1:1 착지와 안전한 바라봄 방향이 자동 연결된다. "
    + "같은 목적지 맵을 가리키는 기존 출입구 칸에 다시 호출하면 충돌 없이 다중 칸으로 깔끔히 업그레이드된다. "
    + "문 그림을 연결할 때 막힌 문 칸(또는 바로 앞 칸 + doorAt)을 넘기면 부딪힘(priority same) 트리거 + 문앞 착지로 묶인다. 옛 동작(문앞 칸 트리거)은 trigger:\"front\".",
  mode: "write",
  parameters: {
    type: "object",
    properties: {
      a: { ...TRANSFER_END_SCHEMA, description: "{mapId,x,y,width?,height?,cells?,doorAt?} 출입구 A" },
      b: { ...TRANSFER_END_SCHEMA, description: "{mapId,x,y,width?,height?,cells?,doorAt?} 출입구 B" },
      fade: { type: "string", enum: ["black", "white", "none"] },
      trigger: { type: "string", enum: ["door", "front"], description: "기본 door: 문이 있으면 트리거를 문 그림 칸에. front: 옛 동작(문앞 칸) — 특수한 경우에만." },
    },
    required: ["a", "b"],
  },
  run(draft, args): ToolExecResult {
    const rawA = args.a as TransferEndInput;
    const rawB = args.b as TransferEndInput;
    const expandedA = expandTransferEndCells(rawA, "A");
    const expandedB = expandTransferEndCells(rawB, "B");
    const fade = (args.fade as TransferFade | undefined) ?? "black";
    const onDoor = args.trigger !== "front";
    const mapA = requireMap(draft, rawA.mapId);
    const mapB = requireMap(draft, rawB.mapId);
    const roTilesets = readOnlyTilesetsView(draft);

    const awayFrom = (gate: Point, landing: Point): Dir => {
      const dx = landing.x - gate.x, dy = landing.y - gate.y;
      if (Math.abs(dy) >= Math.abs(dx) && dy !== 0) return dy > 0 ? "down" : "up";
      if (dx !== 0) return dx > 0 ? "right" : "left";
      return "down";
    };
    const transferTo = (mapId: string, x: number, y: number, direction: Dir): Command => ({ kind: "transfer", mapId, x, y, direction, fade });
    const buildGateEvent = (id: string, x: number, y: number, target: Command, bump = false, opens: readonly Command[] = []): GameEvent => ({
      id,
      x,
      y,
      trigger: { kind: "playerTouch" },
      commands: [],
      pages: [
        {
          id: `${id}_page`,
          name: "출입구",
          conditions: [],
          graphic: { transparent: true },
          trigger: { kind: "playerTouch" },
          priority: bump ? "same" : "below",
          overlapForbidden: bump,
          movement: PASSIVE,
          commands: [...opens, target],
        },
      ],
    });

    // ── 다중 칸 출입구(LLM이 width/height/cells로 직접 범위를 판단해 지정한 경우) ──
    if (expandedA.explicitMulti || expandedB.explicitMulti) {
      type ResolvedLane = { gate: Point; landing: Point; bump: boolean };
      const orderCells = (pts: readonly Point[]): Point[] => {
        const xs = new Set(pts.map((p) => p.x)), ys = new Set(pts.map((p) => p.y));
        if (ys.size === 1) return [...pts].sort((u, v) => u.x - v.x);
        if (xs.size === 1) return [...pts].sort((u, v) => u.y - v.y);
        return [...pts];
      };
      const isLandingBlockedByEvent = (map: GameMap, lx: number, ly: number, gateSet: ReadonlySet<string>): boolean => {
        for (const ev of map.events ?? []) {
          if (ev.x !== lx || ev.y !== ly) continue;
          if (ev.pages?.some((p) => p.priority === "same" || p.overlapForbidden)) return true;
          if (eventHasAnyTransfer(ev) && !gateSet.has(`${lx},${ly}`)) return true;
          if (eventHasTouchTrigger(ev) && !gateSet.has(`${lx},${ly}`)) return true;
        }
        return false;
      };
      const preliminaryGates = (map: GameMap, rawEnd: TransferEndInput, rawPts: readonly Point[]): Point[] => {
        const pts = orderCells(rawPts);
        if (rawEnd.doorAt) {
          const dx = Math.trunc(rawEnd.doorAt.x) - pts[0]!.x;
          const dy = Math.trunc(rawEnd.doorAt.y) - pts[0]!.y;
          if (onDoor && Math.abs(dx) + Math.abs(dy) === 1) return pts.map((p) => ({ x: p.x + dx, y: p.y + dy }));
          return pts;
        }
        const lift = onDoor
          && pts.every((p) => inMapBounds(map, p.x, p.y) && isPassable(draft, map, p.x, p.y) && !isEntranceArt(roTilesets, map, p.x, p.y)
            && p.y > 0 && !isPassable(draft, map, p.x, p.y - 1) && isEntranceArt(roTilesets, map, p.x, p.y - 1));
        return lift ? pts.map((p) => ({ x: p.x, y: p.y - 1 })) : pts;
      };
      const resolveMultiSide = (
        map: GameMap,
        otherMapId: string,
        rawEnd: TransferEndInput,
        rawPts: readonly Point[],
        label: "A" | "B",
        avoidLandingCells?: ReadonlySet<string>,
      ): ResolvedLane[] => {
        const pts = orderCells(rawPts);
        for (const p of pts) {
          if (!inMapBounds(map, p.x, p.y)) {
            throw new ToolError(`출입구 ${label} 좌표 (${p.x},${p.y})가 맵 ${map.name}(${map.width}×${map.height}) 범위 밖입니다.`, { code: "transfer-oob" });
          }
        }
        let explicitDoor = false;
        let explicitShift: { dx: number; dy: number } | null = null;
        if (rawEnd.doorAt) {
          const dPt = { x: Math.trunc(rawEnd.doorAt.x), y: Math.trunc(rawEnd.doorAt.y) };
          if (!inMapBounds(map, dPt.x, dPt.y)) {
            throw new ToolError(`출입구 ${label}의 doorAt (${dPt.x},${dPt.y})가 맵 ${map.name}(${map.width}×${map.height}) 범위 밖입니다.`, { code: "transfer-oob" });
          }
          const dx = dPt.x - pts[0]!.x;
          const dy = dPt.y - pts[0]!.y;
          if (dx === 0 && dy === 0) {
            explicitDoor = true;
          } else if (Math.abs(dx) + Math.abs(dy) === 1) {
            explicitDoor = true;
            if (onDoor) explicitShift = { dx, dy };
          } else {
            throw new ToolError(`출입구 ${label}의 doorAt (${dPt.x},${dPt.y})가 기준 칸 (${pts[0]!.x},${pts[0]!.y})과 4방향으로 인접하지 않습니다.`, { code: "transfer-invalid-door-at" });
          }
        }

        // 모든 칸이 통행 가능하고 바로 위 칸이 막힌 선언 문 그림(isEntranceArt)이면 문 그림 줄로 올려 bump 트리거+문앞 착지로 묶는다.
        const liftToDoorArt = !explicitShift && onDoor
          && pts.every((p) => isPassable(draft, map, p.x, p.y) && !isEntranceArt(roTilesets, map, p.x, p.y)
            && p.y > 0 && !isPassable(draft, map, p.x, p.y - 1) && isEntranceArt(roTilesets, map, p.x, p.y - 1));
        const gates = explicitShift
          ? pts.map((p) => ({ x: p.x + explicitShift.dx, y: p.y + explicitShift.dy }))
          : liftToDoorArt ? pts.map((p) => ({ x: p.x, y: p.y - 1 })) : pts;
        for (const g of gates) {
          if (!inMapBounds(map, g.x, g.y)) {
            throw new ToolError(`출입구 ${label}의 문 칸 (${g.x},${g.y})가 맵 ${map.name}(${map.width}×${map.height}) 범위 밖입니다.`, { code: "transfer-oob" });
          }
        }
        const gateSet = new Set(gates.map((g) => `${g.x},${g.y}`));
        if (explicitShift && pts.some((p) => gateSet.has(`${p.x},${p.y}`))) {
          throw new ToolError(`출입구 ${label}의 doorAt 방향이 다중 칸 진행 방향과 평행해 문앞 칸이 다른 문 칸과 겹칩니다.`, { code: "transfer-invalid-door-at" });
        }

        // 같은 목적지 맵을 가리키는 기존 전이 이벤트 중 이 구간을 덮는 것은 교체/보존 대상으로 본다.
        const blockingEventAt = (x: number, y: number): GameEvent | undefined =>
          (map.events ?? []).find((ev) => ev.x === x && ev.y === y && !eventTransfersToMap(ev, otherMapId));

        const existingBlocked = touchBlockedCells(map);
        for (const key of gateSet) existingBlocked.add(key);
        const floorGroup = map.worldmapSource
          ? transferGatesStayApproachable(draft, map).group
          : largestWalkGroup(draft, map, existingBlocked);

        const horizontal = new Set(gates.map((g) => g.y)).size === 1;
        const vertical = new Set(gates.map((g) => g.x)).size === 1;
        const bumps: boolean[] = [];
        const candidatesPerLane: Point[][] = [];
        for (let i = 0; i < gates.length; i++) {
          const g = gates[i]!;
          const conflict = blockingEventAt(g.x, g.y);
          if (conflict) {
            throw new ToolError(`출입구 ${label} 칸 (${g.x},${g.y})에 다른 이벤트 '${conflict.name || conflict.id}'가 이미 있습니다.`, { code: "transfer-occupied" });
          }
          const bump = !isPassable(draft, map, g.x, g.y);
          bumps.push(bump);
          if (explicitShift || liftToDoorArt) {
            // anchor(i=0)는 명시 doorAt 을 존중하고, 이동된 형제 칸(i>0)이 막힌 벽이면 문·입구 그림을 요구한다.
            if (bump && i > 0 && !isEntranceArt(roTilesets, map, g.x, g.y) && !isDoorArtCell(roTilesets, map, g.x, g.y)) {
              throw new ToolError(`출입구 ${label}의 이동된 형제 문 칸 (${g.x},${g.y})은 통행 불가 벽이며 문·출입구 그림이 아닙니다.`, { code: "transfer-blocked-non-door" });
            }
            const lp = pts[i]!;
            if (gateSet.has(`${lp.x},${lp.y}`)) {
              throw new ToolError(`출입구 ${label}의 doorAt 방향이 다중 칸 진행 방향과 평행해 문앞 칸 (${lp.x},${lp.y})이 다른 문 칸과 겹칩니다.`, { code: "transfer-invalid-door-at" });
            }
            const dirOk = bump || (canMove(draft, map, lp.x, lp.y, g.x, g.y) && canMove(draft, map, g.x, g.y, lp.x, lp.y));
            const reachableFloor = floorGroup.size === 0 || floorGroup.has(lp.y * map.width + lp.x);
            if (!isPassable(draft, map, lp.x, lp.y) || !dirOk || !reachableFloor || isLandingBlockedByEvent(map, lp.x, lp.y, gateSet) || avoidLandingCells?.has(`${lp.x},${lp.y}`)) {
              throw new ToolError(`출입구 ${label} 문앞 칸 (${lp.x},${lp.y})에 안전하게 착지할 수 없습니다(통행 불가·고립 주머니·방향 차단 또는 기존 트리거/이벤트 점유).`, { code: "transfer-no-landing" });
            }
            candidatesPerLane.push([lp]);
            continue;
          }
          if (bump && !explicitDoor && !isEntranceArt(roTilesets, map, g.x, g.y) && !isDoorArtCell(roTilesets, map, g.x, g.y)) {
            throw new ToolError(`출입구 ${label} 칸 (${g.x},${g.y})은 통행 불가 벽/장애물이며 문·출입구 그림이 아닙니다. 통행 가능한 바닥 칸이나 실제 문 칸(또는 doorAt)을 지정하세요.`, { code: "transfer-blocked-non-door" });
          }
          // 착지 후보 방향 우선순위: 맵 가장자리면 안쪽 1칸 최우선, 가로 문/통로면 남→북→동→서, 세로면 동/서→남/북.
          const dirs: readonly [number, number][] = g.y === 0 ? [[0, 1], [1, 0], [-1, 0], [0, -1]]
            : g.y === map.height - 1 ? [[0, -1], [1, 0], [-1, 0], [0, 1]]
            : g.x === 0 ? [[1, 0], [0, 1], [0, -1], [-1, 0]]
            : g.x === map.width - 1 ? [[-1, 0], [0, 1], [0, -1], [1, 0]]
            : horizontal ? [[0, 1], [0, -1], [1, 0], [-1, 0]]
            : vertical ? [[1, 0], [-1, 0], [0, 1], [0, -1]]
            : [[0, 1], [0, -1], [1, 0], [-1, 0]];
          const cands: Point[] = [];
          for (const [dx, dy] of dirs) {
            const lx = g.x + dx, ly = g.y + dy;
            const lKey = `${lx},${ly}`;
            if (!inMapBounds(map, lx, ly) || gateSet.has(lKey) || avoidLandingCells?.has(lKey)) continue;
            if (!isPassable(draft, map, lx, ly)) continue;
            if (!bump && (!canMove(draft, map, lx, ly, g.x, g.y) || !canMove(draft, map, g.x, g.y, lx, ly))) continue;
            if (floorGroup.size > 0 && !floorGroup.has(ly * map.width + lx)) continue;
            // 다른 맵으로 즉시 재전이되거나 접촉 트리거·통행 차단 이벤트가 있는 칸 위 착지 회피
            if (isLandingBlockedByEvent(map, lx, ly, gateSet)) continue;
            cands.push({ x: lx, y: ly });
          }
          if (cands.length === 0) {
            throw new ToolError(`출입구 ${label} 칸 (${g.x},${g.y}) 주변에 걸어서 접근·착지할 통행 가능 칸이 없습니다(벽·나무·고립 주머니 또는 다른 트리거로 막혀 있는지 확인하세요).`, { code: "transfer-no-landing" });
          }
          candidatesPerLane.push(cands);
        }
        // 차선별 1:1 고유 착지 칸 배정(이분 매칭, 최대 16차선) — 서로 다른 문 칸이 같은 착지 칸을 중복 점유하지 않는다.
        const ownerOfLanding = new Map<string, number>();
        const assignedLandings = new Array<Point | null>(gates.length).fill(null);
        const tryAssign = (laneIdx: number, visited: Set<string>): boolean => {
          for (const cand of candidatesPerLane[laneIdx]!) {
            const key = `${cand.x},${cand.y}`;
            if (visited.has(key)) continue;
            visited.add(key);
            const prev = ownerOfLanding.get(key);
            if (prev === undefined || tryAssign(prev, visited)) {
              ownerOfLanding.set(key, laneIdx);
              assignedLandings[laneIdx] = cand;
              return true;
            }
          }
          return false;
        };
        for (let i = 0; i < gates.length; i++) {
          if (!tryAssign(i, new Set<string>())) {
            throw new ToolError(`출입구 ${label}의 모든 칸에 서로 겹치지 않는 안전한 착지 칸을 배정할 수 없습니다.`, { code: "transfer-no-landing" });
          }
        }
        return gates.map((gate, i) => ({ gate, landing: assignedLandings[i]!, bump: bumps[i]! }));
      };

      const sameMap = rawA.mapId === rawB.mapId;
      const avoidForA = sameMap ? new Set(preliminaryGates(mapB, rawB, expandedB.cells).map((g) => `${g.x},${g.y}`)) : undefined;
      const lanesA = resolveMultiSide(mapA, mapB.id, rawA, expandedA.cells, "A", avoidForA);
      const avoidForB = sameMap ? new Set(lanesA.map((l) => `${l.gate.x},${l.gate.y}`)) : undefined;
      const lanesB = resolveMultiSide(mapB, mapA.id, rawB, expandedB.cells, "B", avoidForB);
      if (sameMap) {
        const gatesASet = new Set(lanesA.map((l) => `${l.gate.x},${l.gate.y}`));
        const gatesBSet = new Set(lanesB.map((l) => `${l.gate.x},${l.gate.y}`));
        const landingsASet = new Set(lanesA.map((l) => `${l.landing.x},${l.landing.y}`));
        for (const lb of lanesB) {
          const gk = `${lb.gate.x},${lb.gate.y}`, lk = `${lb.landing.x},${lb.landing.y}`;
          if (gatesASet.has(gk) || landingsASet.has(gk)) {
            throw new ToolError(`같은 맵 내 출입구 A와 B가 칸 (${lb.gate.x},${lb.gate.y})에서 겹칩니다.`, { code: "transfer-overlap" });
          }
          if (gatesASet.has(lk)) {
            throw new ToolError(`같은 맵 내 출입구 B의 착지 칸 (${lb.landing.x},${lb.landing.y})이 출입구 A의 문 칸과 겹칩니다.`, { code: "transfer-overlap" });
          }
        }
        for (const la of lanesA) {
          if (gatesBSet.has(`${la.landing.x},${la.landing.y}`)) {
            throw new ToolError(`같은 맵 내 출입구 A의 착지 칸 (${la.landing.x},${la.landing.y})이 출입구 B의 문 칸과 겹칩니다.`, { code: "transfer-overlap" });
          }
        }
      }

      const sealedBefore = new Set<string>();
      for (const map of sameMap ? [mapA] : [mapA, mapB]) {
        for (const entry of transferGatesStayApproachable(draft, map).sealed) sealedBefore.add(`${map.id}:${entry.replace(/\(.*$/u, "")}`);
      }

      // 같은 목적지 맵을 가리키는 기존 평범한 이동 이벤트는 교체(업그레이드)하고, 잠금·조건부·저작 페이지가 있는 이벤트는 페이지·조건을 보존한다.
      const gateSetA = new Set(lanesA.map((l) => `${l.gate.x},${l.gate.y}`));
      const gateSetB = new Set(lanesB.map((l) => `${l.gate.x},${l.gate.y}`));
      const preservedA = new Map<string, GameEvent>();
      const preservedB = new Map<string, GameEvent>();
      for (const ev of mapA.events ?? []) {
        const key = `${ev.x},${ev.y}`;
        if (gateSetA.has(key) && eventTransfersToMap(ev, mapB.id) && isCustomOrLockedTransfer(ev, draft, mapA)) preservedA.set(key, ev);
      }
      for (const ev of mapB.events ?? []) {
        const key = `${ev.x},${ev.y}`;
        if (gateSetB.has(key) && eventTransfersToMap(ev, mapA.id) && isCustomOrLockedTransfer(ev, draft, mapB)) preservedB.set(key, ev);
      }
      if ((preservedA.size > 0 && preservedA.size < lanesA.length) || (preservedB.size > 0 && preservedB.size < lanesB.length)) {
        throw new ToolError(
          "기존 출입구 칸에 잠금·조건부 또는 커스텀 페이지가 있어 다중 칸으로 부분 덮어쓰기할 수 없습니다(잠금 우회 방지). 기존 이벤트를 유지하거나 잠금을 해제·직접 수정하세요.",
          { code: "transfer-locked-conflict" },
        );
      }
      mapA.events = (mapA.events ?? []).filter((ev) => {
        const key = `${ev.x},${ev.y}`;
        if (!gateSetA.has(key) || !eventTransfersToMap(ev, mapB.id)) return true;
        return preservedA.has(key);
      });
      mapB.events = (mapB.events ?? []).filter((ev) => {
        const key = `${ev.x},${ev.y}`;
        if (!gateSetB.has(key) || !eventTransfersToMap(ev, mapA.id)) return true;
        return preservedB.has(key);
      });

      const mapIndex = (i: number, n: number, m: number): number => (n <= 1 ? Math.floor(m / 2) : Math.round((i / (n - 1)) * (m - 1)));
      const idA = genId("ev_gate");
      const idB = genId("ev_gate");
      const idsA: string[] = [];
      const idsB: string[] = [];
      const usedIds = new Set(readMapsValues(draft).flatMap((m) => (m.events ?? []).map((e) => e.id)));
      const laneId = (base: string, idx: number, origin: Point, pt: Point): string => {
        if (idx === 0) { usedIds.add(base); return base; }
        const dx = pt.x - origin.x, dy = pt.y - origin.y;
        const suffix = dy === 0 ? `${dx > 0 ? "r" : "l"}${Math.abs(dx)}` : dx === 0 ? `${dy > 0 ? "d" : "u"}${Math.abs(dy)}` : `w${idx + 1}`;
        let cand = `${base}_${suffix}`;
        for (let n = 2; usedIds.has(cand); n++) cand = `${base}_w${n}`;
        usedIds.add(cand);
        return cand;
      };

      for (let i = 0; i < lanesA.length; i++) {
        const la = lanesA[i]!;
        const lb = lanesB[mapIndex(i, lanesA.length, lanesB.length)]!;
        const key = `${la.gate.x},${la.gate.y}`;
        const kept = preservedA.get(key);
        if (kept) {
          updateTransferCommandsToMap(kept, mapB.id, lb.landing.x, lb.landing.y, awayFrom(lb.gate, lb.landing), fade);
          idsA.push(kept.id);
        } else {
          const evId = laneId(idA, i, lanesA[0]!.gate, la.gate);
          idsA.push(evId);
          upsertEventIntoMap(mapA, buildGateEvent(evId, la.gate.x, la.gate.y, transferTo(mapB.id, lb.landing.x, lb.landing.y, awayFrom(lb.gate, lb.landing)), la.bump, kitDoorOpenCommands(draft, mapA, la.gate)));
        }
      }
      for (let j = 0; j < lanesB.length; j++) {
        const lb = lanesB[j]!;
        const la = lanesA[mapIndex(j, lanesB.length, lanesA.length)]!;
        const key = `${lb.gate.x},${lb.gate.y}`;
        const kept = preservedB.get(key);
        if (kept) {
          updateTransferCommandsToMap(kept, mapA.id, la.landing.x, la.landing.y, awayFrom(la.gate, la.landing), fade);
          idsB.push(kept.id);
        } else {
          const evId = laneId(idB, j, lanesB[0]!.gate, lb.gate);
          idsB.push(evId);
          upsertEventIntoMap(mapB, buildGateEvent(evId, lb.gate.x, lb.gate.y, transferTo(mapA.id, la.landing.x, la.landing.y, awayFrom(la.gate, la.landing)), lb.bump, kitDoorOpenCommands(draft, mapB, lb.gate)));
        }
      }

      // 문 열림 애니메이션 메타만 기록(explicitSpan=true 이므로 코드 사후 복제는 수행하지 않음)
      recordDoorForGate(draft, mapA, lanesA[0]!.gate, { explicitSpan: true });
      recordDoorForGate(draft, mapB, lanesB[0]!.gate, { explicitSpan: true });

      const sealedAfter: string[] = [];
      for (const [map, lanes] of rawA.mapId === rawB.mapId ? [[mapA, [...lanesA, ...lanesB]] as const] : [[mapA, lanesA] as const, [mapB, lanesB] as const]) {
        const check = transferGatesStayApproachable(draft, map);
        const fresh = check.sealed.filter((entry) => !sealedBefore.has(`${map.id}:${entry.replace(/\(.*$/u, "")}`));
        if (fresh.length) sealedAfter.push(`${map.name}: ${fresh.join(", ")}`);
        if (check.group.size > 0) {
          for (const lane of lanes) {
            if (!check.group.has(lane.landing.y * map.width + lane.landing.x)) {
              throw new ToolError(`출입구 착지 칸 (${lane.landing.x},${lane.landing.y})이 맵 ${map.name}의 주 통행 바닥에서 고립되어 있습니다.`, { code: "transfer-no-landing" });
            }
          }
        }
      }
      if (sealedAfter.length) throw new ToolError(`출입구 설치로 기존 문이 봉쇄됩니다: ${sealedAfter.join(" / ")}`, { code: "transfer-sealed" });

      return {
        summary: `다중 칸 출입구 쌍 생성: ${mapA.name} ${lanesA.length}칸(${lanesA.map((l) => `(${l.gate.x},${l.gate.y})`).join(",")}) ↔ ${mapB.name} ${lanesB.length}칸(${lanesB.map((l) => `(${l.gate.x},${l.gate.y})`).join(",")}) · 차선 1:1 착지`,
        data: {
          eventIdA: idsA[0],
          eventIdB: idsB[0],
          eventIdsA: idsA,
          eventIdsB: idsB,
          gateA: lanesA[0]!.gate,
          gateB: lanesB[0]!.gate,
          landingA: lanesA[0]!.landing,
          landingB: lanesB[0]!.landing,
          gatesA: lanesA.map((l) => l.gate),
          gatesB: lanesB.map((l) => l.gate),
          landingsA: lanesA.map((l) => l.landing),
          landingsB: lanesB.map((l) => l.landing),
          adjustedA: false,
          adjustedB: false,
        },
      };
    }

    // ── 단일 칸 출입구(1×1) ──
    const a = { mapId: rawA.mapId, x: expandedA.cells[0]!.x, y: expandedA.cells[0]!.y, ...(rawA.doorAt ? { doorAt: rawA.doorAt } : {}) };
    const b = { mapId: rawB.mapId, x: expandedB.cells[0]!.x, y: expandedB.cells[0]!.y, ...(rawB.doorAt ? { doorAt: rawB.doorAt } : {}) };
    const reachNotes: string[] = [];
    // 문 그림 바로 아래의 걷는 칸을 주면 그 칸이 문앞이고 트리거는 문 그림 칸에 선다 — 문 칸(doorAt)을 따로 주지 않아도 같다.
    // 문 그림 = 칩셋이 적어 둔 입구(place/entrances.ts isEntranceArt). 이름표 낱말로 읽던 때는 「가문비」 밑 칸에 이은 출구의 트리거가 나무 위로 올라가
    // 길 끝에서 걸어 나갈 수 없었다(설원 마을·호수 — 나무에 부딪혀야 넘어간다).
    const doorAbove = (map: GameMap, end: typeof a): Point | null => {
      if (!onDoor || !isPassable(draft, map, end.x, end.y) || isEntranceArt(roTilesets, map, end.x, end.y) || !isEntranceArt(roTilesets, map, end.x, end.y - 1)) return null;
      return map.events.some((event) => event.x === end.x && event.y === end.y - 1) ? null : { x: end.x, y: end.y - 1 };
    };
    // 문 칸(doorAt)을 단 끝: doorAt 이 x,y 와 같은 칸이면 문앞만 준 것으로 읽고, 문앞이 막혀 그 자리에 못 잇으면 doorAt 없이
    // 가장 가까운 닿는 칸으로 옮겨 잇고 알린다 — 거절하면 모델이 같은 문앞으로 되풀이하다 이음이 막혔다.
    const relocated: string[] = [];
    const isIndoorMapLike = (map: GameMap): boolean => {
      const m = map as unknown as { mapRole?: string; climate?: { mode?: string } };
      return m.mapRole === "interior" || m.climate?.mode === "indoor";
    };
    const resolveEnd = (projectView: Project, map: GameMap, end: typeof a, label: "A" | "B", otherMap: GameMap) => {
      if (end.doorAt && end.doorAt.x === end.x && end.doorAt.y === end.y) delete end.doorAt;
      // AI가 막힌 문 그림 칸 자체(1×2 세로 문의 윗칸 포함)를 doorAt 없이 x,y 로 넘긴 경우:
      // 세로로 이어진 문 그림 맨 아랫칸 + 바로 남쪽 문앞 칸으로 먼저 풀어, 1칸 길목에서 옆 맨바닥으로 튕기지 않게 한다.
      if (!end.doorAt && onDoor && inMapBounds(map, end.x, end.y) && !isPassable(projectView, map, end.x, end.y)
        && isEntranceArt(roTilesets, map, end.x, end.y)) {
        let bottomY = end.y;
        while (bottomY + 1 < map.height && !isPassable(projectView, map, end.x, bottomY + 1) && isEntranceArt(roTilesets, map, end.x, bottomY + 1)) {
          bottomY += 1;
        }
        if (inMapBounds(map, end.x, bottomY + 1)
          && isPassable(projectView, map, end.x, bottomY + 1)
          && !map.events.some((ev) => (ev.x === end.x && ev.y === bottomY) || (ev.x === end.x && ev.y === bottomY + 1))) {
          const doorCell = { x: end.x, y: bottomY };
          try {
            const direct = resolveTransferEndpoint(projectView, map, { x: end.x, y: bottomY + 1, doorAt: doorCell, triggerOnDoor: onDoor }, label, reachNotes);
            if (direct) {
              end.doorAt = doorCell;
              end.y = bottomY + 1;
              return direct;
            }
          } catch (error) {
            if (!(error instanceof ToolError)) throw error;
          }
        }
      }
      const door = end.doorAt ?? doorAbove(map, end);
      // AI가 실내 맵의 외벽 출구(남/북/동/서 틈)에서 1~4칸 어긋난 벽·바닥 좌표를 넘긴 경우:
      // 가장 가까운 미연결 실내 외벽 출구 틈으로 자동 스냅해 벽 앞 맨바닥에 엉뚱한 출입구가 박히지 않게 한다.
      if (!door && onDoor && inMapBounds(map, end.x, end.y)
        && (isIndoorMapLike(map) || map.tilesetId === "atlas_biome_interior")
        && !isEntranceArt(roTilesets, map, end.x, end.y)) {
        const edgeExits: Point[] = [];
        for (const sp of handInteriorMapExits(roTilesets, map)) {
          edgeExits.push({ x: sp.x + Math.floor((sp.width - 1) / 2), y: sp.y });
        }
        // 북·서·동 외벽 통행 틈(폭 ≤ 4)
        for (let x = 1; x < map.width - 1;) {
          if (!isPassable(projectView, map, x, 0) || !isPassable(projectView, map, x, 1)) { x += 1; continue; }
          const start = x++;
          while (x < map.width - 1 && isPassable(projectView, map, x, 0) && isPassable(projectView, map, x, 1)) x += 1;
          if (x - start <= 4) edgeExits.push({ x: start + Math.floor((x - start - 1) / 2), y: 0 });
        }
        for (const edgeX of [0, map.width - 1]) {
          const inX = edgeX === 0 ? 1 : map.width - 2;
          for (let y = 1; y < map.height - 1;) {
            if (!isPassable(projectView, map, edgeX, y) || !isPassable(projectView, map, inX, y)) { y += 1; continue; }
            const start = y++;
            while (y < map.height - 1 && isPassable(projectView, map, edgeX, y) && isPassable(projectView, map, inX, y)) y += 1;
            if (y - start <= 4) edgeExits.push({ x: edgeX, y: start + Math.floor((y - start - 1) / 2) });
          }
        }
        const alreadyOnExit = isPassable(projectView, map, end.x, end.y)
          && (edgeExits.some((ex) => Math.abs(ex.x - end.x) <= 1 && ex.y === end.y && (ex.y === 0 || ex.y === map.height - 1))
            || edgeExits.some((ex) => ex.x === end.x && Math.abs(ex.y - end.y) <= 1 && (ex.x === 0 || ex.x === map.width - 1)));
        if (!alreadyOnExit && edgeExits.length > 0) {
          const freeExits = edgeExits
            .filter((ex) => !map.events.some((ev) => ev.x === ex.x && ev.y === ex.y))
            .map((ex) => ({ ex, dist: Math.abs(ex.x - end.x) + Math.abs(ex.y - end.y) }))
            .filter((c) => c.dist > 0 && c.dist <= 4)
            .sort((u, v) => u.dist - v.dist);
          const bestExit = freeExits[0];
          const secondExit = freeExits[1];
          if (bestExit && (!secondExit || secondExit.dist > bestExit.dist)) {
            const origX = end.x, origY = end.y;
            try {
              const snappedExit = resolveTransferEndpoint(projectView, map, { x: bestExit.ex.x, y: bestExit.ex.y, exact: true }, label, reachNotes);
              if (snappedExit) {
                end.x = bestExit.ex.x;
                end.y = bestExit.ex.y;
                reachNotes.push(`${label}: 요청 좌표 (${origX},${origY}) 대신 바로 옆 실내 출구 틈 (${bestExit.ex.x},${bestExit.ex.y}) 에 출입구를 맞췄습니다.`);
                return snappedExit;
              }
            } catch (error) {
              if (!(error instanceof ToolError)) throw error;
            }
          }
        }
      }
      // AI가 집의 벽·지붕 칸(막힘)이나 실내로 연결하는 집 앞·중정 맨바닥을 실제 문에서 어긋나게 넘긴 경우:
      // 1) 요청 좌표가 덮고 있는 structurePlacements 건물 안의 미연결 문, 또는 2) 반경 내 유일한 선언 입구 문(buildingEntrances)에 맞춘다.
      if (!door && onDoor && inMapBounds(map, end.x, end.y)
        && end.x > 0 && end.y > 0 && end.x < map.width - 1 && end.y < map.height - 1
        && !isEntranceArt(roTilesets, map, end.x, end.y)
        && (!isPassable(projectView, map, end.x, end.y) || isIndoorMapLike(otherMap))) {
        const allFreeEntrances = buildingEntrances(roTilesets, map)
          .filter((e) => !map.events.some((ev) => (ev.x === e.x && ev.y === e.y) || (ev.x === e.front.x && ev.y === e.front.y)));
        // 요청 좌표가 특정 건물 풋프린트 안(또는 건물 바로 앞 2칸)에 떨어졌으면 그 건물의 문들을 우선 후보로 삼는다(중정/테라스 대형 건물 포함).
        const coveringPlacement = [...(map.structurePlacements ?? [])].reverse().find(
          (pl) => end.x >= pl.x && end.x < pl.x + pl.w && end.y >= pl.y && end.y <= pl.y + pl.h + 1,
        );
        const insideBuilding = coveringPlacement
          ? allFreeEntrances.filter((e) => e.x >= coveringPlacement.x && e.x < coveringPlacement.x + coveringPlacement.w && e.y >= coveringPlacement.y && e.y < coveringPlacement.y + coveringPlacement.h)
          : [];
        const pool = insideBuilding.length > 0 ? insideBuilding : allFreeEntrances;
        const candidates = pool
          .map((e) => {
            const dDoor = Math.abs(e.x - end.x) + Math.abs(e.y - end.y);
            const dFront = Math.abs(e.front.x - end.x) + Math.abs(e.front.y - end.y);
            const dx = Math.abs(e.x - end.x);
            const dyMin = Math.min(Math.abs(e.y - end.y), Math.abs(e.front.y - end.y));
            return { e, dist: Math.min(dDoor, dFront), dDoor, dx, dyMin };
          })
          .filter((c) => insideBuilding.length > 0 || (c.dx <= 3 && c.dyMin <= 2 && c.dist <= 4))
          .sort((u, v) => u.dist - v.dist || u.dDoor - v.dDoor || u.e.y - v.e.y || u.e.x - v.e.x);
        const best = candidates[0];
        const second = candidates[1];
        const sameWideDoor = Boolean(best && second && best.e.y === second.e.y && Math.abs(best.e.x - second.e.x) === 1 && best.e.kit === second.e.kit);
        if (best && (!second || second.dist > best.dist || sameWideDoor)) {
          const origX = end.x, origY = end.y;
          try {
            const snapped = resolveTransferEndpoint(projectView, map, { x: best.e.front.x, y: best.e.front.y, doorAt: { x: best.e.x, y: best.e.y }, triggerOnDoor: onDoor }, label, reachNotes);
            if (snapped) {
              end.x = best.e.front.x;
              end.y = best.e.front.y;
              end.doorAt = { x: best.e.x, y: best.e.y };
              reachNotes.push(`${label}: 요청 좌표 (${origX},${origY}) 대신 바로 옆 건물 문 (${best.e.x},${best.e.y}) [문앞 (${best.e.front.x},${best.e.front.y})] 에 출입구를 맞췄습니다.`);
              return snapped;
            }
          } catch (error) {
            if (!(error instanceof ToolError)) throw error;
          }
        }
      }
      const loose = () => resolveTransferEndpoint(projectView, map, { x: end.x, y: end.y }, label, reachNotes);
      if (!door) return loose();
      try { return resolveTransferEndpoint(projectView, map, { x: end.x, y: end.y, doorAt: door, triggerOnDoor: onDoor }, label, reachNotes); }
      catch (error) {
        if (!(error instanceof ToolError)) throw error;
        const moved = loose();
        // 문 칸을 모델이 준 것이 아니면(문 그림 아래 칸이라 읽은 것) 옮긴 까닭은 위 알림이 이미 말한다.
        if (!end.doorAt) return moved;
        if (!moved) throw error;
        delete end.doorAt;
        relocated.push(`${label}: the door front (${end.x},${end.y}) could not take an entrance, so this end was linked at the nearest walkable cell (${moved.gate.x},${moved.gate.y}) and doorAt (${door.x},${door.y}) was not used. If a door picture belongs there, stamp one at the new cell.`);
        return moved;
      }
    };
    // 문 그림 칸이 트리거 칸이다(장면 다듬기 교훈: 문앞 보도에서 발동하면 «문에 닿기 전에 들어간다»).
    // 문앞 칸(원래 출입구 자리)은 반대쪽에서 오는 착지가 된다 — 문을 등지고 선다.
    // 3×3 지하철 계단처럼 큰 입구 그림의 가운데를 주면 착지점(가장 가까운 통행 칸)이 그림에서 두 칸 떨어져 문 칸 판정이 빠졌다 —
    // 문이 보도의 맨 바닥 칸에 서고, 조수가 그 문을 계단 위 보도로 옮겼다(2026-10-27 romance-j91 J103: 계단 그림은 안 열림).
    // 같은 그림 덩어리(4방 이웃 문 그림 칸)에서 착지점 바로 옆 칸을 문 칸으로 쓴다.
    const doorClusterCellBeside = (map: GameMap, req: Point, landing: Point): Point | null => {
      if (!isEntranceArt(roTilesets, map, req.x, req.y)) return null;
      const seen = new Set<string>([`${req.x},${req.y}`]);
      const queue: Point[] = [{ x: req.x, y: req.y }];
      for (let i = 0; i < queue.length && queue.length <= 36; i += 1) {
        const cell = queue[i]!;
        if (Math.abs(cell.x - landing.x) + Math.abs(cell.y - landing.y) === 1) return cell;
        for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
          const next = { x: cell.x + dx, y: cell.y + dy };
          const key = `${next.x},${next.y}`;
          if (seen.has(key) || !isEntranceArt(roTilesets, map, next.x, next.y)) continue;
          seen.add(key);
          queue.push(next);
        }
      }
      return null;
    };
    const onDoorCell = (map: GameMap, req: { x: number; y: number; doorAt?: Point }, endpoint: { gate: Point; landing: Point }): { gate: Point; landing: Point; bump: boolean } => {
      if (!onDoor) return { ...endpoint, bump: false };
      // 실내 벽에 박힌 엘리베이터·계단은 그림 칸 바로 아래가 「탈 자리」(build_hand_interior_room 이 알려 주는 칸)다 —
      // 조수가 그 탈 자리를 x,y 로 주면 트리거가 그림 아래 바닥에 남았다(2026-10-22 r3 office-elevator 2층 쪽).
      const above = !isEntranceArt(roTilesets, map, req.x, req.y) && endpoint.gate.x === req.x && endpoint.gate.y === req.y
        && isEntranceArt(roTilesets, map, req.x, req.y - 1) ? { x: req.x, y: req.y - 1 } : null;
      const door = req.doorAt
        ?? (isEntranceArt(roTilesets, map, req.x, req.y) && Math.abs(req.x - endpoint.gate.x) + Math.abs(req.y - endpoint.gate.y) === 1 ? { x: req.x, y: req.y } : null)
        ?? above
        ?? (req.x === endpoint.gate.x && req.y === endpoint.gate.y ? null : doorClusterCellBeside(map, req, endpoint.gate));
      if (!door || (door.x === endpoint.gate.x && door.y === endpoint.gate.y)) return { ...endpoint, bump: false };
      if (map.events.some((event) => event.x === door.x && event.y === door.y)) return { ...endpoint, bump: false };
      return { gate: door, landing: endpoint.gate, bump: !isPassable(draft, map, door.x, door.y) };
    };
    const endpointA = resolveEnd(draft, mapA, a, "A", mapB);
    const boundA = endpointA ? onDoorCell(mapA, a, endpointA) : null;
    // 같은 맵 안 양방향 출입구: A의 최종 gate/landing 칸만 임시 점유 처리해 B가 같은 칸이나 A 착지점에 겹치지 않게 한다(버려질 예비 착지 칸은 막지 않음).
    const sameMapView = (): { project: Project; map: GameMap } => {
      if (a.mapId !== b.mapId || !boundA) return { project: draft, map: mapB };
      const pts = boundA.gate.x === boundA.landing.x && boundA.gate.y === boundA.landing.y
        ? [boundA.gate]
        : [boundA.gate, boundA.landing];
      const reserve = pts.map((pt, idx) => ({
        id: `__tmp_gate_a_${idx}`, x: pt.x, y: pt.y, trigger: { kind: "action" as const }, commands: [], pages: [],
      } as unknown as GameEvent));
      const reservedMap: GameMap = { ...mapB, events: [...mapB.events, ...reserve] };
      return { project: { ...draft, maps: { ...draft.maps, [mapB.id]: reservedMap } }, map: reservedMap };
    };
    const bView = sameMapView();
    const endpointB = resolveEnd(bView.project, bView.map, b, "B", mapA);
    if (!endpointA || !boundA || !endpointB) {
      // 어느 쪽 출입구가 왜 실패했는지 짚는다 — 종전에는 두 쪽을 뭉뚱그려 같은 안내만 냈다.
      const failures = [
        endpointA ? null : `A: ${transferEndpointFailure(draft, mapA, a.x, a.y)}`,
        endpointB ? null : `B: ${transferEndpointFailure(draft, mapB, b.x, b.y)}`,
      ].filter((entry): entry is string => entry !== null);
      throw new ToolError(`출입구 자리를 찾지 못했습니다. ${failures.join(" / ")}`, { code: "transfer-no-landing" });
    }
    assertDoorExitWidths(draft, mapA, endpointA.gate, mapB, endpointB.gate, a.doorAt, b.doorAt);
    const { gate: gateA, landing: landingA, bump: bumpA } = boundA;
    const { gate: gateB, landing: landingB, bump: bumpB } = onDoorCell(bView.map, b, endpointB);
    const idA = genId("ev_gate");
    const idB = genId("ev_gate");
    // 새 문 때문이 아니라 원래부터 막혀 있던 문은 이 요청의 책임이 아니다 — 그걸 풀려고 무관한 타일을 지우게 하지 않는다(실측 2026-10-14: 덤불 칸이 지워졌다).
    const sealedBefore = new Set<string>();
    for (const map of a.mapId === b.mapId ? [mapA] : [mapA, mapB]) {
      for (const entry of transferGatesStayApproachable(draft, map).sealed) sealedBefore.add(`${map.id}:${entry.replace(/\(.*$/u, "")}`);
    }
    upsertEventIntoMap(mapA, buildGateEvent(idA, gateA.x, gateA.y, transferTo(b.mapId, landingB.x, landingB.y, awayFrom(gateB, landingB)), bumpA, kitDoorOpenCommands(draft, mapA, gateA)));
    upsertEventIntoMap(mapB, buildGateEvent(idB, gateB.x, gateB.y, transferTo(a.mapId, landingA.x, landingA.y, awayFrom(gateA, landingA)), bumpB, kitDoorOpenCommands(draft, mapB, gateB)));
    // 문 종류(자동문·미닫이·셔터·두 짝 문)를 그림에서 추론해 적고, 넓은 문이면 발판을 문 폭만큼 넓힌다(mapDoorTools) — 외짝 여닫이·키트 문은 그대로.
    const doorNotes: string[] = [];
    const recA = recordDoorForGate(draft, mapA, gateA);
    if (recA.door) doorNotes.push(`${mapA.name} 문 종류 ${doorLine(recA.door)}${recA.widened.length ? ` · 발판 ${recA.widened.length}칸 더` : ""}`);
    else if (recA.widened.length) doorNotes.push(`${mapA.name} 넓은 출입구 발판 ${recA.widened.length}칸 더`);
    const recB = recordDoorForGate(draft, mapB, gateB);
    if (recB.door) doorNotes.push(`${mapB.name} 문 종류 ${doorLine(recB.door)}${recB.widened.length ? ` · 발판 ${recB.widened.length}칸 더` : ""}`);
    else if (recB.widened.length) doorNotes.push(`${mapB.name} 넓은 출입구 발판 ${recB.widened.length}칸 더`);
    // 배치가 끝난 뒤 두 맵의 모든 transfer 문이 방 바닥으로 열리는지 최종 점검(같은 맵 쌍·후보가
    // 없어 원자리를 쓴 경우 포함). 실패하면 toolRunner가 초안을 버려 두 맵 모두 보존한다.
    const sealedAfter: string[] = [];
    for (const map of a.mapId === b.mapId ? [mapA] : [mapA, mapB]) {
      const check = transferGatesStayApproachable(draft, map);
      const fresh = check.sealed.filter((entry) => !sealedBefore.has(`${map.id}:${entry.replace(/\(.*$/u, "")}`));
      if (fresh.length) sealedAfter.push(`${map.name}: ${fresh.join(", ")}`);
    }
    if (sealedAfter.length) throw new ToolError(`출입구 설치로 기존 문이 봉쇄됩니다: ${sealedAfter.join(' / ')}`, { code: 'transfer-sealed' });
    // 계단 입구 계약(project/stairs/fit.ts): 계단에 건 출입구는 계단 그림 칸에서 발동하고, 도착은 앞 칸에서 계단을 등진다.
    const stairMaps = a.mapId === b.mapId ? [mapA] : [mapA, mapB];
    const hasStairs = stairMaps.some((m) => findPlacedStairs(roTilesets, m).some((s) => s.contract.leads !== "same"));
    const stairNotes = hasStairs ? fitStairTransfers(roTilesets, a.mapId === b.mapId ? [a.mapId] : [a.mapId, b.mapId]) : [];
    const finalEvA = mapA.events.find((e) => e.id === idA);
    const finalEvB = mapB.events.find((e) => e.id === idB);
    const finalGateA = finalEvA ? { x: finalEvA.x, y: finalEvA.y } : gateA;
    const finalGateB = finalEvB ? { x: finalEvB.x, y: finalEvB.y } : gateB;
    const finalTransferA = finalEvA?.pages?.[0]?.commands.find((c): c is Extract<Command, { kind: "transfer" }> => c.kind === "transfer");
    const finalTransferB = finalEvB?.pages?.[0]?.commands.find((c): c is Extract<Command, { kind: "transfer" }> => c.kind === "transfer");
    const finalLandingB = finalTransferA ? { x: finalTransferA.x, y: finalTransferA.y } : landingB;
    const finalLandingA = finalTransferB ? { x: finalTransferB.x, y: finalTransferB.y } : landingA;
    const stairPair = hasStairs ? stairPairMismatch(roTilesets, { mapId: a.mapId, ...finalGateA }, { mapId: b.mapId, ...finalGateB }) : undefined;
    const adjustedA = finalGateA.x !== a.x || finalGateA.y !== a.y;
    const adjustedB = finalGateB.x !== b.x || finalGateB.y !== b.y;
    // 비차단 시대 참고: 서로 다른 두 맵을 문으로 이을 때 바깥 건물/맵과 실내 시대가 어긋나면 경고 메모만 남긴다(차단 안 함).
    let eraTransferNote: string | null = null;
    if (mapA.id !== mapB.id) {
      const findHouseAtGate = (m: GameMap, pt: Point): string | undefined =>
        (m.structurePlacements ?? []).find(
          (p) => pt.x >= p.x && pt.x < p.x + p.w && pt.y >= p.y && pt.y <= p.y + p.h,
        )?.kitId;
      const houseOnA = findHouseAtGate(mapA, finalGateA);
      const houseOnB = findHouseAtGate(mapB, finalGateB);
      if (houseOnA) {
        eraTransferNote = describeEraDriftWarning(draft, mapA.tilesetId, mapB.tilesetId, houseOnA);
      } else if (houseOnB) {
        eraTransferNote = describeEraDriftWarning(draft, mapB.tilesetId, mapA.tilesetId, houseOnB);
      } else {
        eraTransferNote = describeEraDriftWarning(draft, mapA.tilesetId, mapB.tilesetId);
      }
    }
    // LLM이 1칸만 지정한 자리 주변에 연속 다중 칸 개구부(2~12칸)가 있으면 코드가 몰래 덮어쓰지 않고 spanHint로 알려 LLM이 직접 판단하게 한다.
    const spanHints: string[] = [];
    if (recA.widened.length === 0) {
      const spA = detectContiguousOpeningSpan(draft, mapA, finalGateA);
      if (spA) {
        const dim = spA.width > 1 ? `width:${spA.width}` : `height:${spA.height}`;
        spanHints.push(`spanHint(A): ${mapA.name} (${finalGateA.x},${finalGateA.y}) sits inside a ${spA.width * spA.height}-cell ${spA.kind} spanning (${spA.x},${spA.y}) ${dim}. Only 1 cell was linked; if the full passage/gate should transition, re-call create_transfer_pair with a:{mapId:"${mapA.id}",x:${spA.x},y:${spA.y},${dim}} (overlapping cells to ${mapB.name} will be upgraded cleanly).`);
      }
    }
    if (recB.widened.length === 0) {
      const spB = detectContiguousOpeningSpan(draft, mapB, finalGateB);
      if (spB) {
        const dim = spB.width > 1 ? `width:${spB.width}` : `height:${spB.height}`;
        spanHints.push(`spanHint(B): ${mapB.name} (${finalGateB.x},${finalGateB.y}) sits inside a ${spB.width * spB.height}-cell ${spB.kind} spanning (${spB.x},${spB.y}) ${dim}. Only 1 cell was linked; if the full passage/gate should transition, re-call create_transfer_pair with b:{mapId:"${mapB.id}",x:${spB.x},y:${spB.y},${dim}}.`);
      }
    }
    const warnings = [
      ...(adjustedA ? [`출입구 A 위치 자동 조정: (${a.x},${a.y}) → (${finalGateA.x},${finalGateA.y})`] : []),
      ...(adjustedB ? [`출입구 B 위치 자동 조정: (${b.x},${b.y}) → (${finalGateB.x},${finalGateB.y})`] : []),
      ...reachNotes,
      ...relocated,
      ...stairNotes,
      ...(stairPair ? [stairPair] : []),
      ...(eraTransferNote ? [eraTransferNote] : []),
      ...spanHints,
    ];
    return {
      summary: `출입구 쌍 생성: ${mapA.name}(${finalGateA.x},${finalGateA.y}) ↔ ${mapB.name}(${finalGateB.x},${finalGateB.y})${doorNotes.length ? ` · ${doorNotes.join(" · ")}(틀리면 set_map_door)` : ""}${eraTransferNote ? ` · ${eraTransferNote}` : ""}`,
      data: {
        eventIdA: idA,
        eventIdB: idB,
        ...(recA.widened.length ? { widenedEventIdsA: recA.widened } : {}),
        ...(recB.widened.length ? { widenedEventIdsB: recB.widened } : {}),
        ...(spanHints.length ? { spanHints } : {}),
        gateA: finalGateA,
        gateB: finalGateB,
        landingA: finalLandingA,
        landingB: finalLandingB,
        adjustedA,
        adjustedB,
        ...(bumpA || bumpB ? { bumpDoor: { a: bumpA, b: bumpB } } : {}),
      },
      ...(warnings.length > 0 ? { warnings } : {}),
    };
  },
};

/** 이름에 맞는 걷기 칩이 없는 적을 세울 때 쓰는 칩 라벨 — 어느 종으로도 읽히지 않는 검은 두건 괴물(슬라임·주민으로 세우지 않는다). */
const GENERIC_BLOCKER_CHIP = "검은 두건 괴물";

const placeBattleBlocker: ToolDefinition = {
  name: "place_battle_blocker",
  description: `필드 몬스터/전투 블로커를 배치한다(전투→승리 시 스위치+이벤트 소거→투명 페이지). clearSwitchId로 재전투를 막는다. 몬스터는 캐릭터형이므로 반드시 통행 가능 칸에 서야 한다 — ${PLACEMENT_AUTOLAND_HINT} 길을 지키는 몬스터 요청의 정본. graphic 을 생략하면 부대 선두 적 이름으로 걷기 칩을 찾고, 맞는 칩이 없으면 「검은 두건 괴물」 칩으로 세우고 답에 적는다. 무리 인카운터는 set_encounter_table.`,
  mode: "write",
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string" },
      x: { type: "integer" },
      y: { type: "integer" },
      troopId: { type: "string" },
      clearSwitchId: { type: "string", description: "생략 시 자동 생성" },
      intro: { type: "array", description: "전투 전 대사", items: { type: "string" } },
      victory: { type: "array", description: "승리 후 대사", items: { type: "string" } },
      victoryItems: { type: "array", description: "[{itemId,amount}] 승리 보상", items: ITEM_AMOUNT_SCHEMA },
      graphic: GRAPHIC_SPEC_SCHEMA,
      fightMovement: { type: "string", enum: ["fixed", "random"], description: "전투 페이지 이동. 생략 시 fixed(제자리 보초). 순찰형 몬스터는 random(배회)." },
      id: { type: "string" },
    },
    required: ["mapId", "x", "y", "troopId"],
  },
  run(draft, args): ToolExecResult {
    const map = requireMap(draft, args.mapId as string);
    const requestedX = args.x as number;
    const requestedY = args.y as number;
    const troopId = args.troopId as string;
    if (!inMapBounds(map, requestedX, requestedY)) throw new ToolError(`블로커 위치가 맵 밖입니다: (${requestedX}, ${requestedY})`, { mapId: map.id, x: requestedX, y: requestedY });
    if (!draft.database.troops.some((troop) => troop.id === troopId)) {
      throw new ToolError(`존재하지 않는 troopId: ${troopId} — 허용 예시: ${knownIds(draft.database.troops)}`, { code: "troop-not-found", mapId: map.id, x: requestedX, y: requestedY });
    }
    const id = (args.id as string | undefined) ?? genId("ev_battle");
    // 몬스터는 캐릭터형 — 벽 위에 세우면 플레이어가 전투를 시작할 수 없다.
    const placement = resolveEventPlacement(draft, map, requestedX, requestedY, {
      kind: "character",
      ignoreEventId: id,
      label: `전투 블로커 '${troopId}'`,
      code: "battle-blocker-impassable",
    });
    const { x, y, adjusted } = placement;
    const clearSwitchId = (args.clearSwitchId as string | undefined) ?? `sw_${id}_clear`;
    ensureNamedSwitch(draft, clearSwitchId, `전투 완료: ${id}`);
    const intro = (args.intro as string[] | undefined) ?? ["적이 앞을 가로막았다!"];
    const victory = (args.victory as string[] | undefined) ?? ["길이 열렸다."];
    const victoryItems = (args.victoryItems as Array<{ itemId: string; amount: number }> | undefined) ?? [];
    // graphic 생략 시 부대와 무관한 「monster」 첫 칸(슬라임)을 쓰지 않고 부대 선두 적의 이름으로 찾는다
    // (2026-09-27 전수 조사: 용 부대가 슬라임으로 서 있었다). 이름에 맞는 칩이 없으면 거절하지 않고 어느 종으로도 안 읽히는
    // 「검은 두건 괴물」 칩으로 세우고 그 사실을 답에 적는다(2026-11-11: 「동굴 박쥐」 부대는 graphic 없이는 놓을 수 없었다).
    // 빈 칸만 채운 graphic 은 안 준 것이다(resolveGraphic 은 그것을 투명으로 읽는다).
    const troop = draft.database.troops.find((entry) => entry.id === troopId)!;
    const leadEnemy = draft.database.enemies.find((entry) => entry.id === troop.enemyIds[0]);
    const givenGraphic = graphicSpecArg(args.graphic);
    const nameQuery = leadEnemy?.name?.trim() || troop.name?.trim() || "monster";
    const pick = { overrides: draft.charsetLabels };
    const named = givenGraphic ? undefined : pickNpcGraphic(nameQuery, { ...pick, sampleTopK: 1 });
    // 칩 잠금(장르·사람 칩 계열)에 걸려 그 칩이 없으면 비슷한 다른 칩으로 넘어가지 않는다 — 전처럼 거절한다.
    const found = givenGraphic || named ? undefined : pickNpcGraphic(GENERIC_BLOCKER_CHIP, { ...pick, sampleTopK: 1 });
    const generic = found?.label === GENERIC_BLOCKER_CHIP ? found : undefined;
    const blockerSpec: GraphicSpec = givenGraphic ?? (generic ? { textureKey: generic.textureKey, characterIndex: generic.characterIndex } : { query: nameQuery });
    const graphic = resolveGraphic(blockerSpec, pick);
    const event = buildFieldMonsterEvent({
      eventId: id,
      x,
      y,
      troopId,
      clearSwitchId,
      intro,
      victory,
      victoryItems,
      graphic,
      fightMovement: args.fightMovement === "random"
        ? { type: "random", speed: 2, frequency: 3 }
        : { type: "fixed", speed: 3, frequency: 3 },
    });
    assertEventShape(event);
    upsertEventIntoMap(map, event);
    const warnings = [
      ...(givenGraphic ? [] : generic
        ? [`No walking chip is named like "${nameQuery}", so the blocker stands as the generic hooded-monster chip (${generic.textureKey} #${generic.characterIndex} '${generic.label}'). For another look call again with the same id and graphic:{textureKey, characterIndex} (list_resources kind:"charset").`]
        : [`graphic 생략 → 부대 선두 적 이름 query:"${nameQuery}" 로 찾음`]),
      ...(args.fightMovement === "random" ? ["전투 페이지 이동 → random(배회): 순찰형 몬스터"] : []),
      ...(adjusted ? [placementAdjustedWarning(`전투 블로커 '${troopId}'`, { x: requestedX, y: requestedY }, { x, y })] : []),
    ];
    return {
      summary: `${map.name}에 전투 블로커 '${troopId}' 배치 (${x}, ${y})${adjusted ? ` — 요청 좌표 (${requestedX}, ${requestedY})에서 자동 조정` : ""}`,
      data: { eventId: id, clearSwitchId, x, y, adjusted },
      ...(warnings.length > 0 ? { warnings } : {}),
    };
  },
};

const placeTrap: ToolDefinition = {
  name: "place_trap",
  description:
    "즉사 트랩 이벤트를 배치한다. at:{x,y} 또는 cells:[{x,y}]를 받으며 trigger는 touch/action. respawnCheckpoint=true면 맵 진입 auto 체크포인트 이벤트를 추가한다(죽으면 그 자리에서 다시 — 얻은 물건·스위치·조명 같은 진행은 그대로, 추격자는 제자리로).  함정·즉사 트랩 요청의 정본. 트랩+체크포인트+추격을 한 번에 원하면 make_horror_loop."
    + "touch 트랩은 밟을 수 있어야 하므로 통행 불가 칸이면 근처(반경 3) 통행 가능 칸으로 자동 착지한다.",
  mode: "write",
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string" },
      at: { ...COORD_SCHEMA, description: "{x,y} 단일 좌표" },
      cells: { type: "array", description: "{x,y}[] 여러 좌표", items: COORD_SCHEMA },
      trigger: { type: "string", enum: ["touch", "action"] },
      message: { type: "string" },
      respawnCheckpoint: { type: "boolean" },
      graphic: { ...GRAPHIC_SPEC_SCHEMA, description: "선택 그래픽. 생략 시 투명." },
      idPrefix: { type: "string" },
    },
    required: ["mapId", "trigger"],
  },
  invalidArgsExample: {
    mapId: "map1",
    cells: [{ x: 4, y: 5 }],
    trigger: "touch",
    message: "바닥이 꺼졌다.",
    respawnCheckpoint: true,
  },
  run(draft, args): ToolExecResult {
    const map = requireMap(draft, args.mapId as string);
    const cells = trapCells(map, args);
    const trigger = trapTrigger(args.trigger);
    const graphic = resolveGraphic(args.graphic as GraphicSpec | undefined, { overrides: draft.charsetLabels });
    const idPrefix = typeof args.idPrefix === "string" && args.idPrefix.trim() ? args.idPrefix.trim() : "ev_trap";
    const eventIds: string[] = [];
    const warnings: string[] = [];
    // touch 트랩은 밟혀야 발동한다 — 벽 위의 트랩은 죽은 장치다.
    const steppable = trigger.kind === "touch";
    for (const [index, cell] of cells.entries()) {
      const id = cells.length === 1 ? genId(idPrefix) : genId(`${idPrefix}_${index + 1}`);
      const placement = resolveEventPlacement(draft, map, cell.x, cell.y, {
        kind: "interaction",
        steppable,
        ignoreEventId: id,
        label: "트랩",
        code: "trap-impassable",
      });
      if (placement.adjusted) warnings.push(placementAdjustedWarning("트랩", cell, placement));
      if (steppable && graphic.transparent) {
        const idx = placement.y * map.width + placement.x;
        const hasMark = (map.upperTiles?.[idx] ?? -1) >= 0 || (map.lowerOverlayTiles?.[idx] ?? -1) >= 0;
        if (!hasMark) warnings.push(`트랩 (${placement.x},${placement.y})이 투명 그래픽으로 빈 바닥에 놓여 화면에서 보이지 않습니다 — graphic 을 지정하거나 바닥 표식 타일을 깔아 주세요.`);
      }
      const event = trapEvent(id, placement.x, placement.y, trigger, graphic, typeof args.message === "string" ? args.message : undefined);
      assertEventShape(event);
      upsertEventIntoMap(map, event);
      eventIds.push(id);
    }
    const checkpointEventId = args.respawnCheckpoint === true ? ensureMapCheckpointEvent(draft, map) : undefined;
    return {
      summary: `${map.name}에 즉사 트랩 ${eventIds.length}개 배치${checkpointEventId ? ` — 진입 체크포인트 ${checkpointEventId}` : ""}${warnings.length > 0 ? ` — 위치 자동 조정 ${warnings.length}건` : ""}`,
      data: { eventIds, checkpointEventId, adjusted: warnings.length > 0 },
      ...(warnings.length > 0 ? { warnings } : {}),
    };
  },
};

const CHASER_FREQUENCY = 8;

/** 런타임 추격 한 칸 — 정본은 chaseCellMs(@/project/chaseTempo): 예전 한 칸(걸음 + 결정 대기)을 2.2로 나눠 쉬지 않고 이어 걷는다. */
function chaseStepMs(speed: number, frequency: number): number {
  return chaseCellMs({ speed, frequency });
}

/**
 * 은신처 칸들을 실제 은신 이벤트로 만든다(configure_object_behavior 의 hiding 과 같은 페이지 모양).
 * 칸에 조사 이벤트가 있으면 그 페이지들을 은신처로 바꾸고, 없으면 투명 이벤트를 새로 둔다.
 */
function placeHidingSpots(draft: Project, chaserMap: GameMap, raw: unknown, chaserId: string, marked = true): { eventIds: string[]; warnings: string[] } {
  const eventIds: string[] = [];
  const warnings: string[] = [];
  if (!Array.isArray(raw)) return { eventIds, warnings };
  for (const entry of raw) {
    if (entry === null || typeof entry !== "object" || typeof (entry as { x?: unknown }).x !== "number" || typeof (entry as { y?: unknown }).y !== "number") { warnings.push("hidingSpots 항목 무시: {x,y} 필요"); continue; }
    const x = Math.trunc((entry as { x: number }).x), y = Math.trunc((entry as { y: number }).y);
    // 옷장은 흔히 추격자와 다른 방(맵)에 있다 — 2026-09-24 r3 에서 침실 옷장 좌표를 복도 맵에 넣어
    // 복도 맨바닥에 보이지 않는 은신처가 생겼다. mapId 를 받는다.
    const spotMapId = (entry as { mapId?: unknown }).mapId;
    const map = typeof spotMapId === "string" && spotMapId.trim() ? draft.maps[spotMapId.trim()] : chaserMap;
    if (!map) { warnings.push(`은신처 맵 '${String(spotMapId)}' 이 없어 건너뛰었습니다.`); continue; }
    if (!inMapBounds(map, x, y)) { warnings.push(`은신처 (${x}, ${y}) 가 맵 밖이라 건너뛰었습니다.`); continue; }
    const hideIn = (page: EventPage): void => {
      page.interaction = { kind: "hiding" };
      if (marked) page.nearSparkle ??= { ...HIDING_SPARKLE };
      else delete page.nearSparkle;
      page.movement = { ...page.movement, type: "fixed" };
      page.trigger = { kind: "action" };
      page.priority = "same";
      page.overlapForbidden = true;
    };
    const existing = map.events.find((event) => event.id !== chaserId && event.x === x && event.y === y && (event.pages ?? []).length > 0);
    if (existing) {
      for (const page of existing.pages ?? []) hideIn(page);
      if ((existing.pages ?? []).some((page) => page.commands.length > 0)) warnings.push(`은신처 '${existing.id}' 의 조사 명령은 숨기 동작에 가려 실행되지 않습니다.`);
      eventIds.push(existing.id);
      continue;
    }
    // 조사 이벤트가 없는 걸어 다니는 칸이면 플레이어가 찾을 수 없는 투명 은신처다.
    // 2026-09-24 추격 호러 r7: 러그(바닥 타일 있음) 위 은신처는 upper<0 조건에 걸리지 않아 경고 없이
    // 통과했다 — 걸어 다닐 수 있는 칸은 옷장·침대(통행 불가 가구)가 아니므로 어느 쪽이든 경고한다.
    if (isPassable(draft, map, x, y)) {
      const near = map.events
        .filter((event) => event.id !== chaserId && Math.abs(event.x - x) + Math.abs(event.y - y) === 1)
        .map((event) => `${event.id}(${event.x},${event.y})`);
      const hint = near.length > 0
        ? ` — 바로 옆 ${near.join(", ")} 가 옷장이면 hidingSpots 를 그 칸으로 다시 주세요.`
        : " — 옷장·침대 칸 좌표인지, 다른 방이면 hidingSpots[].mapId 를 확인하세요.";
      warnings.push(tileAt(map, x, y).upper < 0
        ? `은신처 ${map.name}(${x}, ${y}) 에 가구·조사 이벤트가 없어 맨바닥의 보이지 않는 은신처가 됐습니다${hint}`
        : `은신처 ${map.name}(${x}, ${y}) 에 조사 이벤트가 없어 (바닥·러그 위) 보이지 않는 은신처가 됐습니다${hint}`);
    }
    const id = genId("ev_hiding");
    const page: EventPage = {
      id: `${id}_hide`, name: "은신처", conditions: [], graphic: { transparent: true }, trigger: { kind: "action" },
      priority: "same", overlapForbidden: true, animationType: "fixedGraphic", movement: PASSIVE, commands: [],
    };
    hideIn(page);
    const event: GameEvent = { id, x, y, trigger: { kind: "action" }, commands: [], pages: [page] };
    assertEventShape(event);
    upsertEventIntoMap(map, event);
    eventIds.push(id);
  }
  return { eventIds, warnings };
}

const PATROL_STEP: Record<Dir, readonly [number, number]> = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] };

/** 순찰 한 걸음이 양방향으로 다닐 수 있는가(벽·지형). */
function patrolStepOk(project: Project, map: GameMap, from: Point, to: Point): boolean {
  return inMapBounds(map, to.x, to.y) && isPassable(project, map, to.x, to.y)
    && canMove(project, map, from.x, from.y, to.x, to.y) && canMove(project, map, to.x, to.y, from.x, from.y);
}

/** 순찰 칸 위에 서 있는 다른 막는 이벤트(문·가구·NPC). */
function patrolBlockers(map: GameMap, cells: readonly Point[], selfId: string): string[] {
  const keys = new Set(cells.map((cell) => `${cell.x},${cell.y}`));
  return map.events.filter((event) => event.id !== selfId && keys.has(`${event.x},${event.y}`)
    && (event.pages ?? []).some((page) => page.priority === "same" && !page.graphic?.transparent)).map((event) => event.id);
}

/** 방향 목록으로 걸어 본 칸들. 막히면 null. */
function walkPatrol(project: Project, map: GameMap, from: Point, dirs: readonly Dir[]): Point[] | null {
  const cells = [{ ...from }];
  let at = { ...from };
  for (const dir of dirs) {
    const next = { x: at.x + PATROL_STEP[dir][0], y: at.y + PATROL_STEP[dir][1] };
    if (!patrolStepOk(project, map, at, next)) return null;
    cells.push(next);
    at = next;
  }
  return cells;
}

/** 'auto': 추격자 자리를 한 꼭짓점으로 하는 가장 큰 직사각 고리(가로·세로 2~6칸) — 둘레 칸이 모두 다닐 수 있어야 한다. 없으면 가장 긴 직선 왕복. */
function autoPatrolDirs(project: Project, map: GameMap, from: Point, selfId: string): Dir[] | null {
  let best: Dir[] | null = null;
  for (let w = 6; w >= 2; w--) for (let h = 6; h >= 1; h--) {
    for (const [hx, vy] of [["right", "down"], ["left", "down"], ["right", "up"], ["left", "up"]] as const) {
      const back = { right: "left", left: "right", up: "down", down: "up" } as const;
      const dirs: Dir[] = [...Array<Dir>(w).fill(hx), ...Array<Dir>(h).fill(vy), ...Array<Dir>(w).fill(back[hx]), ...Array<Dir>(h).fill(back[vy])];
      const cells = walkPatrol(project, map, from, dirs);
      if (cells && patrolBlockers(map, cells, selfId).length === 0 && (!best || dirs.length > best.length)) best = dirs;
    }
    if (best && best.length >= 2 * (w + h)) return best;
  }
  if (best) return best;
  for (let length = 5; length >= 2; length--) for (const out of ["right", "left", "down", "up"] as const) {
    const back = { right: "left", left: "right", up: "down", down: "up" } as const;
    const dirs: Dir[] = [...Array<Dir>(length).fill(out), ...Array<Dir>(length).fill(back[out])];
    const cells = walkPatrol(project, map, from, dirs);
    if (cells && patrolBlockers(map, cells, selfId).length === 0) return dirs;
  }
  return null;
}

/** 들를 칸 목록을 사방 걸음으로 잇는다(칸 사이는 통행 칸 최단 길). 마지막에 출발 칸으로 돌아온다. */
function waypointPatrolDirs(project: Project, map: GameMap, from: Point, waypoints: readonly Point[]): Dir[] {
  const dirs: Dir[] = [];
  let at = from;
  for (const target of [...waypoints, from]) {
    const path = shortestWalk(project, map, at, target);
    if (!path) throw new ToolError(`순찰 칸 (${target.x}, ${target.y}) 로 걸어갈 길이 없습니다(${at.x}, ${at.y} 에서) — get_map_region 으로 통행 칸을 확인하세요.`, { code: "unsafe-patrol" });
    dirs.push(...path);
    at = target;
  }
  return dirs;
}

function shortestWalk(project: Project, map: GameMap, from: Point, to: Point): Dir[] | null {
  if (from.x === to.x && from.y === to.y) return [];
  const prev = new Map<string, { key: string; dir: Dir }>();
  const startKey = `${from.x},${from.y}`;
  const seen = new Set([startKey]);
  let frontier = [from];
  for (let depth = 0; depth < 200 && frontier.length; depth++) {
    const next: Point[] = [];
    for (const cell of frontier) for (const dir of ["up", "down", "left", "right"] as const) {
      const step = { x: cell.x + PATROL_STEP[dir][0], y: cell.y + PATROL_STEP[dir][1] };
      const key = `${step.x},${step.y}`;
      if (seen.has(key) || !patrolStepOk(project, map, cell, step)) continue;
      seen.add(key);
      prev.set(key, { key: `${cell.x},${cell.y}`, dir });
      if (step.x === to.x && step.y === to.y) {
        const out: Dir[] = [];
        for (let k = key; k !== startKey;) { const p = prev.get(k)!; out.unshift(p.dir); k = p.key; }
        return out;
      }
      next.push(step);
    }
    frontier = next;
  }
  return null;
}

/**
 * make_chase_scene 의 patrol → movement.route. 런타임 추격 무버(strategy chase)는 route 가 있으면 시야 밖에서 그 경로를 돌고,
 * 시야에 들면 쫓고, 놓치면 집 칸으로 돌아와 경로 처음부터 다시 돈다 — 이동 하나로(J54: 추격자가 제자리에 서 있었고,
 * 조수가 moveEvent 를 따로 돌려 두 이동이 서로 덮으며 덜덜 떨었다).
 */
function chaserPatrolRoute(project: Project, map: GameMap, from: Point, raw: unknown, selfId: string, stepMs = 0): { route: MoveRoute; cells: Point[]; pauses: number } | undefined {
  let dirs: Dir[] | null;
  let waypoints: Point[] = [];
  if (raw === "auto" || raw === true || (raw && typeof raw === "object" && (raw as { mode?: unknown }).mode === "auto" && !(raw as { waypoints?: unknown }).waypoints && !(raw as { directions?: unknown }).directions)) {
    dirs = autoPatrolDirs(project, map, from, selfId);
    // 둘레가 막혔으면 추격자는 그대로 짓고 순찰만 뺀다 — 호출하는 쪽이 경고로 알린다.
    if (!dirs) return undefined;
  } else if (raw && typeof raw === "object" && !Array.isArray(raw)) {
    const spec = raw as { waypoints?: unknown; directions?: unknown };
    if (Array.isArray(spec.waypoints) && spec.waypoints.length > 0) {
      waypoints = spec.waypoints.map((point, index) => pointFromRecord(point, `patrol.waypoints[${index}]`));
      dirs = waypointPatrolDirs(project, map, from, waypoints);
    } else if (Array.isArray(spec.directions) && spec.directions.length >= 2) {
      if (!spec.directions.every((dir) => typeof dir === "string" && dir in PATROL_STEP)) throw new ToolError("patrol.directions 는 up|down|left|right 목록입니다.", { code: "invalid-args" });
      dirs = spec.directions as Dir[];
    } else throw new ToolError("patrol 은 {mode:'auto'}, {waypoints:[{x,y}...]}, {directions:[...]} 중 하나입니다.", { code: "invalid-args" });
  } else throw new ToolError("patrol 은 {mode:'auto'}, {waypoints:[{x,y}...]}, {directions:[...]} 중 하나입니다.", { code: "invalid-args" });
  if (dirs.length > 120) throw new ToolError(`순찰 경로가 너무 깁니다(${dirs.length}걸음) — 들를 칸을 줄이세요(120걸음까지).`, { code: "unsafe-patrol" });
  const cells = walkPatrol(project, map, from, dirs);
  if (!cells) throw new ToolError("순찰 경로가 벽·지형을 가로지릅니다 — get_map_region 으로 통행 칸을 확인하세요.", { code: "unsafe-patrol" });
  const end = cells[cells.length - 1]!;
  if (end.x !== from.x || end.y !== from.y) throw new ToolError("순찰은 출발 칸(추격자 자리)으로 돌아오는 닫힌 경로여야 합니다.", { code: "unsafe-patrol" });
  const blockers = patrolBlockers(map, cells, selfId);
  if (blockers.length) throw new ToolError(`순찰 경로가 다른 이벤트 칸을 지나갑니다: ${blockers.slice(0, 4).join(", ")} — 다른 칸으로 돌게 하세요.`, { code: "unsafe-patrol" });
  // 걸음마다 한 박자 쉰다 — 추격과 같은 결정 간격이라 안 쉬면 순찰이 추격만큼 빠르다(place_field_enemy 와 같은 모양).
  // 잠입 순찰(pauseBeats): 들를 칸(waypoints·출발 칸)에 닿으면 그만큼 박자를 서서 쉬고, lookAround 면 쉬는 동안 고개를 양옆으로 돌린다
  // — 플레이어가 「끝에서 멈췄다 돌아선다」를 보고 건널 틈을 잴 수 있다.
  const spec = raw && typeof raw === "object" && !Array.isArray(raw) ? raw as { pauseBeats?: unknown; lookAround?: unknown } : {};
  const pauseBeats = spec.pauseBeats === undefined ? 0 : Number(spec.pauseBeats);
  if (!Number.isInteger(pauseBeats) || pauseBeats < 0 || pauseBeats > 16) throw new ToolError("patrol.pauseBeats 는 0..16 박자입니다(한 박자 = 순찰 한 걸음 시간).", { code: "invalid-args" });
  const stops = new Set<number>();
  if (pauseBeats > 0) {
    const marks = waypoints.length ? [...waypoints, from] : [from];
    let next = 0;
    cells.forEach((cell, index) => {
      if (index === 0 || next >= marks.length) return;
      if (cell.x === marks[next]!.x && cell.y === marks[next]!.y) { stops.add(index - 1); next += 1; }
    });
  }
  // 한 박자 = 순찰 한 걸음 시간. 쉼(wait) 하나는 걸음 사이 짧은 틈이라, 한 박자를 채우도록 여러 개로 늘린다.
  const perBeat = Math.max(1, Math.round(stepMs / Math.max(1, npcMoveIntervalMs(CHASER_FREQUENCY))));
  const beats = pauseBeats * perBeat;
  const pause = (dir: Dir): MoveCommand[] => {
    if (spec.lookAround !== true) return Array.from({ length: beats }, () => ({ kind: "wait" as const }));
    const third = Math.max(1, Math.floor(beats / 3));
    const side: [Dir, Dir] = dir === "left" || dir === "right" ? ["up", "down"] : ["left", "right"];
    return [
      ...Array.from({ length: third }, () => ({ kind: "wait" as const })),
      { kind: "turn" as const, dir: side[0] }, ...Array.from({ length: third }, () => ({ kind: "wait" as const })),
      { kind: "turn" as const, dir: side[1] }, ...Array.from({ length: Math.max(1, beats - 2 * third) }, () => ({ kind: "wait" as const })),
    ];
  };
  const moves: MoveCommand[] = dirs.flatMap((dir, index) => [{ kind: "move" as const, dir }, { kind: "wait" as const }, ...(stops.has(index) ? pause(dir) : [])]);
  return { route: { repeat: true, skippable: false, moves }, cells, pauses: stops.size };
}

/** 이 맵의 시작 위치·체크포인트가 추격자 시야 안이면 경고한다(J61). 스위치로 깨우는 추격자는 시작에 없으니 시작 위치는 빼고 본다. */
function chaserSpawnWarnings(project: Project, mapId: string, chaserId: string, activateSwitch: string | undefined): string[] {
  void activateSwitch; // 스위치로 깨우는 추격자는 unsafeSpawnLines 가 시작 칸에서 뺀다.
  return unsafeSpawnLines(project, mapId)
    .filter((entry) => entry.eventId === chaserId)
    .map((entry) => `${entry.line}. 추격자를 시야 밖(벽 너머·다른 방)에 두거나 set_start_position 으로 시작을 옮기거나, 체크포인트를 추격 구역 앞(문 밖)으로 옮기세요.`);
}

/** make_chase_scene caughtPenalty — 없는 적 그룹·맵·맵 밖 좌표는 거절. */
type CaughtPenalty = { troopId?: string; text?: string; sendText?: string; sendTo?: { mapId: string; x: number; y: number }; checkpoint?: { switchId: string; sendTo: { mapId: string; x: number; y: number }; text?: string } };
function readSendTo(draft: Project, raw: unknown, label: string): { mapId: string; x: number; y: number } {
  const t = (raw ?? {}) as Record<string, unknown>;
  const mapId = String(t.mapId ?? ""), x = Number(t.x), y = Number(t.y);
  const target = draft.maps[mapId];
  if (!target) throw new ToolError(`${label} 맵이 없습니다: ${mapId}`, { code: "map-not-found" });
  if (!Number.isInteger(x) || !Number.isInteger(y) || x < 0 || y < 0 || x >= target.width || y >= target.height) throw new ToolError(`${label} 좌표가 맵 밖입니다.`, { code: "invalid-args" });
  return { mapId, x, y };
}
function readCaughtPenalty(draft: Project, raw: unknown): CaughtPenalty | undefined {
  if (raw === undefined || raw === null) return undefined;
  if (typeof raw !== "object") throw new ToolError("caughtPenalty 는 {troopId?, sendTo?:{mapId,x,y}, text?} 입니다.", { code: "invalid-args" });
  const r = raw as Record<string, unknown>;
  const troopId = typeof r.troopId === "string" && r.troopId.trim() ? r.troopId.trim() : undefined;
  if (troopId && !draft.database.troops.some((t) => t.id === troopId)) throw new ToolError(`caughtPenalty.troopId 적 그룹이 없습니다: ${troopId}`, { code: "troop-not-found" });
  let sendTo: { mapId: string; x: number; y: number } | undefined;
  if (r.sendTo && typeof r.sendTo === "object") {
    const t = r.sendTo as Record<string, unknown>;
    const mapId = String(t.mapId ?? ""), x = Number(t.x), y = Number(t.y);
    const target = draft.maps[mapId];
    if (!target) throw new ToolError(`caughtPenalty.sendTo 맵이 없습니다: ${mapId}`, { code: "map-not-found" });
    if (!Number.isInteger(x) || !Number.isInteger(y) || x < 0 || y < 0 || x >= target.width || y >= target.height) throw new ToolError("caughtPenalty.sendTo 좌표가 맵 밖입니다.", { code: "invalid-args" });
    sendTo = { mapId, x, y };
  }
  const text = typeof r.text === "string" && r.text.trim() ? r.text.trim() : undefined;
  let checkpoint: CaughtPenalty["checkpoint"];
  if (r.checkpoint !== undefined && r.checkpoint !== null) {
    const c = r.checkpoint as Record<string, unknown>;
    const switchId = typeof c.switchId === "string" ? c.switchId.trim() : "";
    if (!switchId) throw new ToolError("caughtPenalty.checkpoint.switchId 가 필요합니다 — 중간 지점에 닿으면 켜는 스위치.", { code: "invalid-args" });
    if (!sendTo) throw new ToolError("caughtPenalty.checkpoint 는 sendTo(처음 끌려가는 곳)와 같이 씁니다.", { code: "invalid-args" });
    checkpoint = { switchId, sendTo: readSendTo(draft, c.sendTo, "caughtPenalty.checkpoint.sendTo"), ...(typeof c.text === "string" && c.text.trim() ? { text: c.text.trim() } : {}) };
  }
  const sendText = typeof r.sendText === "string" && r.sendText.trim() ? r.sendText.trim() : undefined;
  if (!troopId && !sendTo && !text) return undefined;
  return { ...(troopId ? { troopId } : {}), ...(sendTo ? { sendTo } : {}), ...(text ? { text } : {}), ...(sendText && sendTo ? { sendText } : {}), ...(checkpoint ? { checkpoint } : {}) };
}

const makeChaseScene: ToolDefinition = {
  name: "make_chase_scene",
  description:
    "장애물을 우회하는 실시간 추격자 이벤트를 만든다. chaser.at/graphic/speed/sightRange를 받고, killOnTouch면 eventTouch에서 killPlayer를 실행한다. safeZone은 map.safeZones에 추가하며, activateSwitch가 있으면 해당 스위치 ON 페이지에서만 추격한다. 추격자는 캐릭터형이므로 통행 불가 칸이면 근처(반경 3) 통행 가능 칸으로 자동 착지한다. pursuit.scope=connected면 문으로 연결된 방까지 추격한다. doorDelayMs/searchMs/onLost로 문 대기·수색·복귀를 설정한다. activateSwitch 로 깨운 추격자는 기본으로 벽 너머의 주인공도 쫓는다(persistent) — patrol 이 있으면 스위치는 순찰 시작이고 보아야 쫓는다. 추격전·「쫓아오는」 요청의 정본. " +
    "speed 는 쫓는 동안 한 칸 시간이다(쉬지 않고 이어 걷는다, 주인공 걷기 160ms): 1≈327 · 2≈255 · 3≈182ms(주인공보다 조금 느림) · 4≈145 · 5≈127 · 6(기본)·7·8≈115ms(주인공보다 빠름). 주인공보다 빠른 추격자는 12칸마다 숨을 고르고, 시야가 끊기면 잠깐 뒤 마지막 목격 자리와 달아난 방향을 뒤진다 — 은신처·시야를 끊는 벽·문을 꼭 둘 것. " +
    "hidingSpots 에 옷장·침대 밑·사물함 칸 {x,y,mapId?} 를 주면(다른 방이면 mapId) 그 칸의 조사 이벤트(없으면 새 투명 이벤트)를 진짜 은신처로 만든다 — 조사하면 숨고(주인공이 사라지고 못 움직임) 다시 조사하면 나온다. 숨는 걸 본 추격자가 아니면 놓치고 수색하다 돌아간다. 은신을 대사·선택지+스위치 끄기로 흉내 내지 말 것. " +
    "activateSwitch 를 setSwitch value:false 로 끄면 추격자가 사라질 뿐 은신이 아니다. 숫자 암호·금고·열쇠는 compile_puzzle kind:password — answer 가 1~6자리 숫자면 inputNumber. 선택지 보기에 정답 숫자를 적지 말 것.",
  mode: "write",
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string" },
      id: { type: "string", description: "추격자 이벤트 id(생략 시 자동) — 다른 이벤트·시험에서 이 추격자를 가리킬 때" },
      chaser: {
        type: "object",
        description: "{at:{x,y},graphic,speed?,sightRange?,blendMode?}",
        properties: {
          at: COORD_SCHEMA,
          graphic: GRAPHIC_SPEC_SCHEMA,
          speed: { type: "integer" },
          sightRange: { type: "integer" },
          blendMode: { type: "string", enum: ["add", "screen", "multiply"], description: "칩을 아래 화면과 섞는 방식. 유령·빛나는 것은 add(사람 걷기 칩을 그대로 쓰고 희미하게 빛나게), 그림자는 multiply. 생략 = 보통" },
        },
        required: ["at"],
      },
      pursuit: PURSUIT_SCHEMA,
      patrol: {
        description: "시야 밖에서 걷는 순찰. {mode:'auto'} = 추격자 자리 둘레를 도는 닫힌 고리(방 크기에 맞춰), 또는 {waypoints:[{x,y}...]} 들를 칸 목록(출발 칸으로 돌아온다), 또는 {directions:[up|down|left|right...]} 출발 칸으로 돌아오는 닫힌 경로. 시야에 들면 쫓고, 놓치면 수색 뒤 순찰 자리로 돌아와 다시 순찰한다(추격자 하나, 이동 하나). 생략하면 제자리에서 기다린다.",
        type: "object",
        properties: {
          mode: { type: "string", enum: ["auto"], description: "'auto' 면 둘레 고리를 스스로 찾는다" },
          waypoints: { type: "array", items: COORD_SCHEMA },
          directions: { type: "array", items: { type: "string", enum: ["up", "down", "left", "right"] } },
          pauseBeats: { type: "integer", description: "잠입 순찰: 들를 칸(waypoints·출발 칸)에 닿을 때마다 이만큼 박자(한 박자 = 순찰 한 걸음 시간, 0..16) 서서 쉰다 — 끝에서 멈췄다 돌아서는 규칙적인 순찰이라 플레이어가 건널 틈을 잰다" },
          lookAround: { type: "boolean", description: "쉬는 동안 고개를 양옆으로 돌린다(그쪽 숨을 자리도 살핀다)" },
        },
      },
      killOnTouch: { type: "boolean" },
      onTouch: { type: "array", items: CUTSCENE_BEAT_SCHEMA, description: "닿았을 때 게임 오버 대신 도는 장면(CutsceneBeat[]) — 죽이지 않는 추격자(유령의 차가운 손 → 화면이 하얘지고 계단 앞으로 transfer, 스위치로 추격 끄기). killOnTouch·caughtPenalty 와 같이 쓸 수 없다" },
      caughtText: { type: "string", maxLength: 80, description: "killOnTouch 로 붙잡힌 순간 게임 오버 앞에 뜨는 한 줄(기본 「붙잡혔다.」). 추격자의 말로 — 예 숙직 선생 「찾았다.」, 짐승은 비우거나 「…」" },
      characterId: { type: "string", description: "추격자의 인물 프로필 id(upsert_character_profile). 주면 그 프로필 이름이 이벤트 이름이 되고, 그 이름을 화자로 쓴 bark(text container:\"bark\") 혼잣말이 이 추격자 머리 위에 붙는다 — 층마다 다른 추격자 이벤트여도 같은 인물로 묶인다" },
      caughtPenalty: {
        type: "object",
        description: "붙잡히면 게임 오버 대신 값을 치른다(잠입·통금 순찰): text 한 줄 → troopId 가 있으면 그 무리와 도망 불가 전투(져도 게임 오버 아님, 끝나면 파티 회복) → sendTo 칸으로 끌려간다(생략 = 이 맵 출발 칸 대신 제자리). killOnTouch 와 같이 쓸 수 없다.",
        properties: {
          troopId: { type: "string" }, text: { type: "string", description: "붙잡힌 순간 한 줄(외침)" },
          sendText: { type: "string", description: "sendTo 로 끌려가기 직전 한 줄(checkpoint 를 쓸 때 처음부터 다시인 쪽)" },
          sendTo: { type: "object", properties: { mapId: { type: "string" }, x: { type: "integer" }, y: { type: "integer" } }, required: ["mapId", "x", "y"] },
          checkpoint: {
            type: "object",
            description: "잠입 중간 지점: switchId 가 켜진 뒤(중간 지점 밟기 이벤트가 켠다) 붙잡히면 sendTo 대신 이 칸으로 끌려간다 — 처음부터 다시 하지 않게. text = 그때 한 줄(생략 가능).",
            properties: { switchId: { type: "string" }, text: { type: "string" }, sendTo: { type: "object", properties: { mapId: { type: "string" }, x: { type: "integer" }, y: { type: "integer" } }, required: ["mapId", "x", "y"] } },
            required: ["switchId", "sendTo"],
          },
        },
      },
      safeZone: { ...RECT_SCHEMA, description: "{x,y,w,h} 안전 지대 — 이 안의 주인공은 절대 잡히지 않는다. 세이브 방·계단참 같은 몇 칸짜리 구역만. 추격 통로를 덮지 말 것" },
      activateSwitch: { type: "string" },
      checkpointOnEntry: { type: "boolean" },
      mood: { type: "boolean", description: "공포 장르에서 조명이 없는 추격 맵을 어둡게(ambient 0.5). 기본 true, false 면 그대로" },
      footsteps: { type: "object", description: "추격자 발소리 — 주인공과 걸음 거리로 커지고 좌우로 갈린다(소리로 거리를 재는 호러). {se?(생략 = 공포 기본 구두 발소리를 만든다), everySteps?(기본 2), radius?(칸, 기본 10), volume?}. 공포 장르(horror-chase)는 생략해도 기본 발소리를 단다 — {off:true} 면 끈다(유령·발소리 없는 추격자)", properties: { se: { type: "string" }, everySteps: { type: "integer" }, radius: { type: "integer" }, volume: { type: "number" }, off: { type: "boolean", description: "true 면 발소리를 뗀다" } } },
      emotes: { type: "string", enum: ["none", "default"], description: "none = 알아챈 「!」·숨 고르기 땀 말풍선을 띄우지 않는다(호러 기본). default = 띄운다" },
      hidingSound: { type: "object", description: "은신처 소리 — {enterSe?(숨을 때, 생략 = 사물함 문 소리), exitSe?, heartbeat?(true 면 숨어 있는 동안 심장 고동 고리, 공포 장르 기본 true)}. false 면 무음", properties: { enterSe: { type: "string" }, exitSe: { type: "string" }, heartbeat: { type: "boolean" } } },
      hidingSpots: { type: "array", items: { type: "object", properties: { x: { type: "integer" }, y: { type: "integer" }, mapId: { type: "string", description: "옷장이 다른 방(맵)에 있으면 그 mapId. 생략하면 추격자 맵" } }, required: ["x", "y"] }, description: "{x,y,mapId?}[] 은신처(옷장 등) 칸. 그 칸의 조사 이벤트를 은신처로 바꾸고, 없으면 투명 은신 이벤트를 만든다. 생략하면 맵에 있는 옷장·사물함·침대·커튼 1~2곳(순찰 길에서 걸어서 2~14걸음)을 스스로 고른다. [] 면 은신처 없음." },
      hidingMarkers: { type: "boolean", description: "false = 은신처 위에 가까이 가면 뜨는 ▼ 표식(nearSparkle)을 달지 않는다. 장면(가구 모양·대사)이 숨을 곳을 보여 주는 잠입에서 손잡이를 줄일 때. 바로 곁에 서면 「숨기」 안내는 한 번 뜬다. 기본 true" },
    },
    required: ["mapId", "chaser"],
  },
  invalidArgsExample: {
    mapId: "map1",
    chaser: { at: { x: 8, y: 4 }, graphic: { query: "monster" }, speed: 6, sightRange: 8 },
    hidingSpots: [{ x: 2, y: 3 }],
    killOnTouch: true,
    safeZone: { x: 1, y: 1, w: 3, h: 2 },
    activateSwitch: "sw_chase_on",
    checkpointOnEntry: true,
  },
  run(draft, args): ToolExecResult {
    const map = requireMap(draft, args.mapId as string);
    const chaser = chaseSpec(args.chaser);
    if (!inMapBounds(map, chaser.at.x, chaser.at.y)) {
      throw new ToolError(`추격자 위치가 맵 밖입니다: (${chaser.at.x}, ${chaser.at.y})`, { code: "chaser-out-of-bounds", mapId: map.id, x: chaser.at.x, y: chaser.at.y });
    }
    const graphic = resolveGraphic((chaser.graphic as GraphicSpec | undefined) ?? { query: "monster" }, { overrides: draft.charsetLabels });
    const wantedId = typeof args.id === "string" && args.id.trim() ? args.id.trim() : undefined;
    // 같은 id 의 추격자를 다시 부르면(속도·순찰·시야 고치기) 그 추격자를 새 인자로 다시 만든다 — 2026-11-04 조수 대조 B1 Opus:
    // 게임 검사 「추격자가 주인공보다 느리다」를 고치려 같은 id 로 두 번 다시 불렀다가 「이미 있습니다」로 두 번 거절됐다.
    // 추격자가 아닌 이벤트와 id 가 겹치면 그 이벤트를 덮지 않고 무엇이 있는지 알려 준다.
    const existing = wantedId ? map.events.find((event) => event.id === wantedId) : undefined;
    const replacing = !!existing && (existing.pages ?? []).some((page) => page.movement?.type === "chase");
    if (existing && !replacing) {
      throw new ToolError(`Event id '${wantedId}' is already used on this map by an event that is not a chaser (${existing.name ?? existing.id} at ${existing.x},${existing.y}) — pick another id. To change an existing chaser, call make_chase_scene again with that chaser's id: it is rebuilt with the new arguments.`, { code: "invalid-args" });
    }
    const id = wantedId ?? genId("ev_chaser");
    // 추격자는 캐릭터형 — 벽 위에서 시작하면 첫 프레임부터 갇힌다.
    const placement = resolveEventPlacement(draft, map, chaser.at.x, chaser.at.y, {
      kind: "character",
      ignoreEventId: id,
      label: "추격자",
      code: "chaser-impassable",
    });
    const activateSwitch = typeof args.activateSwitch === "string" && args.activateSwitch.trim()
      ? args.activateSwitch.trim()
      : undefined;
    if (activateSwitch) ensureNamedSwitch(draft, activateSwitch, `추격 활성: ${id}`);
    const safeZone = args.safeZone === undefined ? undefined : rectFromRecord(args.safeZone, "safeZone");
    if (safeZone) {
      map.safeZones = [...(map.safeZones ?? []), safeZone];
    }
    const speed = Number.isFinite(chaser.speed) ? Math.max(1, Math.min(8, Math.trunc(chaser.speed ?? 6))) : 6;
    // 추격자의 한 칸 = 걸음 트윈(speed) + 다음 걸음까지 대기(frequency). 예전엔 frequency=speed 라
    // speed 3 이 400+560ms/칸 — 주인공 걷기(160ms)의 1/6 속도로 걸어와 추격이 되지 않았다(2026-09-24).
    // 추격자는 쉬지 않고 쫓으므로 대기는 최소(8)로 두고 보폭은 speed 로만 정한다.
    const paceMs = chaseStepMs(speed, CHASER_FREQUENCY);
    // 스위치로 깨우는 추격(「금고를 열자 달려온다」)은 주인공이 벽 너머에 있어도 와야 한다. 추적 정책을 안 정했으면
    // persistent 로 둔다 — lastSeen 은 직접 봐야 움직여서, 깨운 추격자가 복도에 가만히 서 있었다(2026-09-24).
    const parsedPursuit = args.pursuit === undefined ? undefined : parsePursuit(args.pursuit);
    // 포기 스위치는 다시 발견하는 순간 꺼진다 — 깨우는 스위치와 같으면 추격자가 주인공을 보자마자 자기 페이지를 끈다
    // (2026-10-05 스트레스 g-ashen-chase: lostSwitchId=activateSwitch=switch_chase 라 추격자가 복도에서 한 칸도 안 움직였다).
    for (const key of ["lostSwitchId", "followSwitchId"] as const) {
      if (activateSwitch && parsedPursuit?.[key] === activateSwitch) {
        throw new ToolError(`pursuit.${key} 에 activateSwitch(${activateSwitch})를 쓸 수 없습니다 — ${key === "lostSwitchId" ? "다시 발견하면 꺼지므로 추격자가 주인공을 보는 순간 사라집니다" : "넘어오기 연출 스위치이지 추격을 켜는 스위치가 아닙니다"}. 연출용 스위치를 따로 쓰거나 빼세요.`);
      }
    }
    // 단, 순찰(patrol)이 있으면 스위치는 «순찰 시작»이다 — persistent 면 켜지는 순간 이미 쫓는 상태로 깨어나
    // 순찰도 숨기도 건너뛰고 곧장 주인공에게 온다(2026-10-31 「이상 없음」: 계단참에 손전등이 서자마자 숙직 선생이
    // 도구함 앞까지 직행해 첫 숨기가 성립하지 않았다). 순찰 경비는 보아야 쫓는다.
    const pursuit = parsedPursuit && activateSwitch && parsedPursuit.tracking === undefined && args.patrol === undefined
      ? { ...parsedPursuit, tracking: "persistent" as const } : parsedPursuit;
    const penalty = readCaughtPenalty(draft, args.caughtPenalty);
    if (penalty && args.killOnTouch === true) throw new ToolError("caughtPenalty 와 killOnTouch 는 같이 쓸 수 없습니다 — 붙잡히면 게임 오버인지, 끌려가는지 하나만 고르세요.", { code: "invalid-args" });
    if (args.onTouch !== undefined && (args.killOnTouch === true || penalty)) throw new ToolError("onTouch 는 killOnTouch·caughtPenalty 와 같이 쓸 수 없습니다 — 닿았을 때 하나만 고르세요.", { code: "invalid-args" });
    const touchCommands = args.onTouch === undefined ? undefined : compileChaserTouch(draft, map, id, args.onTouch);
    const caughtText = typeof args.caughtText === "string" && args.caughtText.trim() ? args.caughtText.trim() : "붙잡혔다.";
    const characterId = typeof args.characterId === "string" && args.characterId.trim() ? args.characterId.trim() : undefined;
    const commands: Command[] = touchCommands ? touchCommands
      : args.killOnTouch === true ? [{ kind: "killPlayer", message: caughtText }]
      : penalty ? [
        { kind: "showEmote", target: { eventId: id }, emote: "exclamation", durationMs: 600 } as Command,
        { kind: "text", body: penalty.text ?? "붙잡혔다!" } as Command,
        ...(penalty.troopId ? [
          { kind: "battleProcessing", troopId: penalty.troopId, canEscape: false, canLose: true } as unknown as Command,
          // 져도 게임 오버가 아니므로, 쓰러진 파티(HP 0)가 그대로 걸어 다니다 다음 싸움에서 곧장 끝나지 않게 되살린다(독립 플레이 판정 실측).
          { kind: "recoverAll" } as unknown as Command,
        ] : []),
        ...(penalty.sendTo && penalty.checkpoint ? [{
          kind: "fork", condition: { kind: "switch", switchId: penalty.checkpoint.switchId, value: true },
          then: [
            ...(penalty.checkpoint.text ? [{ kind: "text", body: penalty.checkpoint.text } as Command] : []),
            { kind: "transfer", mapId: penalty.checkpoint.sendTo.mapId, x: penalty.checkpoint.sendTo.x, y: penalty.checkpoint.sendTo.y, direction: "up", fade: "black" } as Command,
          ],
          else: [
            ...(penalty.sendText ? [{ kind: "text", body: penalty.sendText } as Command] : []),
            { kind: "transfer", mapId: penalty.sendTo.mapId, x: penalty.sendTo.x, y: penalty.sendTo.y, direction: "down", fade: "black" } as Command,
          ],
        } as Command]
          : penalty.sendTo ? [
            ...(penalty.sendText ? [{ kind: "text", body: penalty.sendText } as Command] : []),
            { kind: "transfer", mapId: penalty.sendTo.mapId, x: penalty.sendTo.x, y: penalty.sendTo.y, direction: "down", fade: "black" } as Command,
          ] : []),
      ] : [];
    if (penalty?.checkpoint) ensureNamedSwitch(draft, penalty.checkpoint.switchId, `추격 중간 지점: ${id}`);
    const patrolRoute = args.patrol === undefined ? undefined : chaserPatrolRoute(draft, map, { x: placement.x, y: placement.y }, args.patrol, id, paceMs);
    const event: GameEvent = {
      id,
      ...(characterId ? { characterId, ...(draft.characters?.[characterId]?.displayName ? { name: draft.characters[characterId]!.displayName } : {}) } : {}),
      x: placement.x,
      y: placement.y,
      trigger: { kind: "eventTouch" },
      commands: [],
      pages: [
        {
          id: `${id}_chase`,
          name: "추격자",
          conditions: activateSwitch ? [{ kind: "switch", switchId: activateSwitch, value: true }] : [],
          graphic: chaser.blendMode && !graphic.transparent ? { ...graphic, blendMode: chaser.blendMode } : graphic,
          trigger: { kind: "eventTouch" },
          priority: "same",
          overlapForbidden: true,
          animationType: "normal",
          movement: {
            type: "chase",
            speed,
            frequency: CHASER_FREQUENCY,
            ...(chaser.sightRange !== undefined ? { sightRange: Math.max(0, Math.trunc(chaser.sightRange)) } : {}),
            pathfind: true,
            // 순찰이 있으면 놓친 뒤 집 칸(순찰 출발 칸)으로 돌아와 다시 돈다 — 정책을 안 정했으면 return 으로 둔다.
            ...(pursuit ? { pursuit: patrolRoute && pursuit.onLost !== "return" && parsedPursuit?.onLost === undefined ? { ...pursuit, onLost: "return" as const } : pursuit }
              : patrolRoute ? { pursuit: { scope: "map" as const, doorDelayMs: 0, searchMs: 3000, onLost: "return" as const } } : {}),
            ...(patrolRoute ? { route: patrolRoute.route } : {}),
          },
          commands,
        },
      ],
    };
    const horrorGenre = draft.system?.genre === "horror-chase";
    const chasePage = event.pages![0]!;
    const footstepsArg = args.footsteps === undefined ? (horrorGenre ? { se: "" } : undefined) : readFootstepsArg(args.footsteps);
    const footsteps = resolveFootstepsSe(draft, footstepsArg);
    if (footsteps) chasePage.movement = { ...chasePage.movement, footsteps };
    const quiet = args.emotes === "none" || (args.emotes === undefined && horrorGenre);
    if (args.emotes !== undefined && args.emotes !== "none" && args.emotes !== "default") throw new ToolError("emotes 는 none|default 입니다.", { code: "invalid-args" });
    if (quiet) chasePage.movement = { ...chasePage.movement, quietBreath: true, ...(chasePage.movement.sightAlert ? { sightAlert: { ...chasePage.movement.sightAlert, emote: null } } : {}) };
    assertEventShape(event);
    upsertEventIntoMap(map, event);
    // 붙잡히면 게임 오버인 추격은 기본으로 진입 체크포인트를 둔다 — 없으면 「다시 시작」 이 타이틀뿐이다
    // (2026-09-24 r3: 첫 추격에 잡히자 버튼이 「타이틀로 돌아가기」 하나). false 를 명시하면 끈다.
    const wantsCheckpoint = args.checkpointOnEntry === true || (args.checkpointOnEntry === undefined && args.killOnTouch === true);
    const checkpointEventId = wantsCheckpoint ? ensureMapCheckpointEvent(draft, map) : undefined;
    // 공포 장르의 추격 맵이 기본 밝기면 어둡게 한다 — r2~r5 네 번 모두 「어둡고 긴장감 있게」 기획에서 조명을
    // 한 번도 만지지 않았다. 이미 조명을 정했거나 mood:false 면 두고, 무엇을 했는지 요약에 싣는다.
    const darkened = args.mood !== false && draft.system?.genre === "horror-chase" && !map.defaultLighting;
    if (darkened) map.defaultLighting = normalizeLightingState({ ambient: 0.5, color: "#1a1020", sources: [] });
    if (args.hidingMarkers !== undefined && typeof args.hidingMarkers !== "boolean") throw new ToolError("hidingMarkers 는 true|false 입니다.", { code: "invalid-args" });
    const hidingMarked = args.hidingMarkers !== false;
    const hiding = placeHidingSpots(draft, map, args.hidingSpots, id, hidingMarked);
    // hidingSpots 를 안 주면 맵에 이미 있는 숨을 만한 가구(옷장·사물함·침대·커튼) 1~2곳을 순찰 길 가까이에서 고른다 —
    // 2026-10-29 standin horror: 순찰·즉사 추격자가 있는데 숨을 곳이 0곳이었다. hidingSpots:[] 를 명시하면 두지 않는다.
    if (args.hidingSpots === undefined) {
      const auto = ensureChaserHidingSpots(draft, map, id);
      hiding.eventIds.push(...auto.placed.map((pick) => pick.eventId));
      if (!hidingMarked) for (const pick of auto.placed) for (const page of map.events.find((e) => e.id === pick.eventId)?.pages ?? []) delete page.nearSparkle;
      if (auto.placed.length) hiding.warnings.push(`은신처 자동: ${auto.placed.map((p) => `${p.label}(${p.x},${p.y})`).join(" · ")} — 다른 칸을 원하면 hidingSpots 로 준다.`);
      else if (auto.note) hiding.warnings.push(`${auto.note} — 숨을 곳이 0곳이다. 옷장·사물함을 놓고(place_object) hidingSpots 로 그 칸을 준다.`);
    }
    const hidingSound = readHidingSound(draft, args.hidingSound, horrorGenre);
    if (hidingSound) {
      for (const hideId of hiding.eventIds) {
        const hideEvent = draft.maps[map.id]?.events.find((e) => e.id === hideId)
          ?? Object.values(draft.maps).flatMap((m) => m.events).find((e) => e.id === hideId);
        for (const page of hideEvent?.pages ?? []) {
          if (page.interaction?.kind === "hiding") page.interaction = { ...page.interaction, ...hidingSound };
        }
      }
    }
    const ratio = PLAYER_WALK_STEP_MS / paceMs;
    // 안전지대 안에서는 절대 잡히지 않는다. 2026-09-24 r4 에서 11×22 복도에 12×17 안전지대를 깔아
    // 추격 맵 전체가 무적 구역이 됐다 — 안전지대는 세이브 방·계단참 같은 작은 구역이다.
    const safeCover = safeZone ? Math.round(100 * Math.max(0, Math.min(map.width, safeZone.x + safeZone.w) - Math.max(0, safeZone.x))
      * Math.max(0, Math.min(map.height, safeZone.y + safeZone.h) - Math.max(0, safeZone.y)) / (map.width * map.height)) : 0;
    const warnings = [
      ...(safeCover >= 30 ? [`안전지대가 맵의 ${safeCover}% 를 덮어 그 안에서는 절대 붙잡히지 않습니다 — 추격이 성립하지 않습니다. 안전지대는 세이브 방처럼 작은 구역(몇 칸)으로 두세요.`] : []),
      ...unwrittenSwitchGateWarnings(draft, event),
      ...(chaser.graphic === undefined ? ['graphic 생략 → query:"monster" 기본 적용'] : []),
      ...(placement.adjusted ? [placementAdjustedWarning("추격자", chaser.at, placement)] : []),
      ...(ratio < 0.5 ? [`추격자 속도 ${speed} 은 한 칸 ${paceMs}ms — 주인공 걷기(${PLAYER_WALK_STEP_MS}ms/칸)의 ${Math.round(ratio * 100)}% 라 걸어서도 쉽게 따돌립니다. 긴장감 있는 추격은 speed 3~4(주인공과 엇비슷), 주인공보다 빠르게는 5~6.`] : []),
      ...hiding.warnings,
      ...(args.patrol !== undefined && !patrolRoute ? [`추격자 자리 (${placement.x}, ${placement.y}) 둘레에 돌 수 있는 통로가 없어 순찰 없이 제자리에서 기다립니다 — patrol.waypoints 로 들를 칸을 주거나, 넓은 복도에 두거나, configure_npc_patrol{directions} 로 길을 직접 주세요.`] : []),
      ...chaserSpawnWarnings(draft, map.id, id, activateSwitch),
    ];
    return {
      summary: `${map.name}에 추격자 '${id}' ${replacing ? "다시 만듦(same id — the previous chaser was replaced with these arguments)" : "생성"} (${placement.x}, ${placement.y}) — 한 칸 ${paceMs}ms(걷기의 ${Math.round(ratio * 100)}%)${patrolRoute ? ` — 순찰 ${patrolRoute.cells.length - 1}걸음 고리${patrolRoute.pauses ? `(멈춤 ${patrolRoute.pauses}곳)` : ""}(시야 밖에서 돌고, 보면 쫓고, 놓치면 돌아와 다시 순찰)` : " — 순찰 없음(시야에 들 때까지 제자리, patrol:{mode:'auto'} 로 순찰)"}${placement.adjusted ? ` — 요청 좌표 (${chaser.at.x}, ${chaser.at.y})에서 자동 조정` : ""}${safeZone ? " — 안전지대 추가" : ""}${hiding.eventIds.length ? ` — 은신처 ${hiding.eventIds.length}곳` : ""}${darkened ? " — 맵을 어둡게(ambient 0.5, 밝기는 set_lighting·set_scene_mood 로 조절)" : ""}${checkpointEventId ? ` — 진입 체크포인트 ${checkpointEventId}` : ""}`,
      data: { eventId: id, safeZone, activateSwitch, checkpointEventId, hidingEventIds: hiding.eventIds, stepMs: paceMs, x: placement.x, y: placement.y, adjusted: placement.adjusted, ...(patrolRoute ? { patrolCells: patrolRoute.cells } : {}) },
      ...(warnings.length > 0 ? { warnings } : {}),
    };
  },
};

/** 사물함 문 소리(숨기 기본). */
const HIDING_ENTER_SE = "cc0-se-osx-door-close-03";

/** make_chase_scene hidingSound → interaction 소리 필드. 공포 장르는 생략해도 사물함 소리 + 심장 고동. false = 무음. */
function readHidingSound(draft: Project, raw: unknown, horrorGenre: boolean): { enterSe?: string; exitSe?: string; heldSe?: string } | undefined {
  if (raw === false) return undefined;
  if (raw === undefined && !horrorGenre) return undefined;
  if (raw !== undefined && (typeof raw !== "object" || raw === null || Array.isArray(raw))) throw new ToolError("hidingSound 는 {enterSe?,exitSe?,heartbeat?} 또는 false 입니다.", { code: "invalid-args" });
  const r = (raw ?? {}) as { enterSe?: unknown; exitSe?: unknown; heartbeat?: unknown };
  const str = (v: unknown) => (typeof v === "string" && v.trim() ? v.trim() : undefined);
  const heartbeat = r.heartbeat === undefined ? true : r.heartbeat === true;
  return {
    enterSe: str(r.enterSe) ?? HIDING_ENTER_SE,
    ...(str(r.exitSe) ? { exitSe: str(r.exitSe) } : {}),
    ...(heartbeat ? { heldSe: ensureHorrorSound(draft, "heartbeat") } : {}),
  };
}

/** 벽감의 action 접근 예외는 기본 보물상자를 수면에 띄우는 허가가 아니다. */
function assertChestDrySurface(project: Project, map: GameMap, x: number, y: number): void {
  const tileset = readTileset(project.tilesets, map.tilesetId); // 읽기만 한다 — 초안의 지연 타일셋을 복제하지 않는다
  if (!tileset) return; // 통행 가능성/누락 타일셋은 resolveEventPlacement가 검사한다.
  const waterTile = (tile: number): boolean => {
    if (tile < 0) return false;
    const role = tileset.tileMeta?.[tile]?.role;
    if (role) return roleCapabilities(tileset, role).terrainTag === "water";
    if (tileset.tileGroups?.some((group) => roleCapabilities(tileset, group.role).terrainTag === "water" && group.tileIds.includes(tile))) return true;
    // 원시 칩 번호는 다른 타일셋에서 다른 그림이다. 메타 없는 기본 칩셋에만 폴백한다.
    return tileset.id === COMBINED_TOWN_TILESET_ID && isWaterChipsetTile(tile);
  };
  const { lower, upper } = tileAt(map, x, y);
  // O 상층(다리/발판)은 수면 위의 지지면이다. ★ 장식은 하층 물을 가리지 않는다.
  const supported = upper >= 0 && !waterTile(upper) && passageMarkForTile(tileset, upper) === "o";
  if (!waterTile(upper) && (!waterTile(lower) || supported)) return;
  throw new ToolError(
    `보물상자는 물 위에 놓을 수 없습니다: (${x}, ${y}). 지면이나 통행 가능한 다리 위 좌표를 선택하세요.`,
    { code: "chest-on-water", mapId: map.id, x, y },
  );
}

/** 줍는 물건에 아이콘이 없을 때·돈만 놓을 때의 그림. */
const LYING_FALLBACK_ICON = "cc0-jetrel-coin-pouch";
/** 칸에 그대로 보일 수 있는 아이템 아이콘(번들 한 장 그림) — 없으면 undefined. */
function lyingItemIcon(record: { iconResourceId?: string; imageResourceId?: string } | undefined): string | undefined {
  return [record?.iconResourceId, record?.imageResourceId].find((id): id is string => typeof id === "string" && !!resolveCc0IconAssetUrl(id));
}

// 보물상자: "상자를 열면 X 지급"을 셀프스위치 2페이지로 완결하는 프리셋.
// (코퍼스 hidden-treasure-chest / chest-potion-reward가 "부분 가능"이던 갭 해소)
export const placeChest: ToolDefinition = {
  name: "place_chest",
  description:
    "보물상자 이벤트를 배치한다. 조사하면 contents의 아이템(contents.count 개, 기본 1)/골드를 지급하고 셀프스위치 A로 개봉 상태를 기억한다(2페이지). contents.outcomes 가 있으면 확률 명령으로 결과 하나를 뽑는다.  보물상자(열면 아이템/골드 지급, 개봉 기억)는 반드시 이 툴 — place_npc/upsert_event 로 흉내내지 말 것. 장식용 박스·나무상자는 이 툴이 아니라 place_props(material:\"나무 상자\"). 넣고 빼는 보관 상자는 place_storage_chest." +
    "'보물상자'·'상자를 열면 ~을 주는' 요청, 그리고 바닥에 떨어진·놓인 물건을 줍는 요청(look:\"item\")이 이 툴. " +
    "look:\"item\" 은 상자 없이 그 아이템의 아이콘이 칸에 보이고, 조사하면 줍고 그림이 사라진다 — 물건 그림을 따로 그리거나(draw_object) 투명 이벤트로 흉내내지 말 것. " +
    "장식용 박스·나무상자·나무박스·과일박스는 place_props(harness-combined-town-wood-box / fruit-box) — place_chest 금지. " +
    "벽 위(문·벽감)여도 인접 칸에서 조사할 수 있으면 그대로 두고, 사방이 막힌 칸이면 근처(반경 3) 통행 가능 칸으로 자동 착지한다. 물 위는 거부한다 — 지면이나 통행 가능한 다리 위 좌표를 선택하라.",
  mode: "write",
  choosesOwnGraphic: true,
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string" },
      x: { type: "integer" },
      y: { type: "integer" },
      contents: {
        type: "object",
        description: "{itemId?, count?, gold?} 고정 보상(itemId 또는 gold 최소 1개). 또는 outcomes:[{weight, itemId?, count?, gold?, label?}] 이면 확률 명령으로 하나 뽑는다(아이템·골드 없는 행은 빈 결과).",
        properties: {
          itemId: { type: "string" },
          count: { type: "integer", description: "How many of itemId the chest gives (default 1)." },
          gold: { type: "integer" },
          outcomes: {
            type: "array",
            description: "있으면 고정 보상 대신 확률로 하나 뽑는다. weight>0 인 행이 하나 이상 필요.",
            items: {
              type: "object",
              properties: {
                weight: { type: "number" },
                itemId: { type: "string" },
                count: { type: "integer" },
                gold: { type: "integer" },
                label: { type: "string" },
              },
              required: ["weight"],
            },
          },
        },
      },
      look: { type: "string", enum: ["chest", "item"], description: "chest(기본) = 보물상자. item = 물건이 바닥에 놓여 있다 — 아이템 아이콘이 보이고, 조사하면 줍고 사라진다." },
      name: { type: "string" },
      id: { type: "string" },
    },
    required: ["mapId", "x", "y", "contents"],
  },
  invalidArgsExample: { mapId: "map_1", x: 5, y: 5, contents: { itemId: "item_potion", count: 3, gold: 50 } },
  run(draft, args): ToolExecResult {
    const map = requireMap(draft, args.mapId as string);
    const requestedX = args.x as number;
    const requestedY = args.y as number;
    const lying = args.look === "item";
    const label = lying ? "바닥의 물건" : "보물상자";
    if (!inMapBounds(map, requestedX, requestedY)) {
      throw new ToolError(`상자 위치가 맵 밖입니다: (${requestedX}, ${requestedY})`, { code: "chest-out-of-bounds", mapId: map.id, x: requestedX, y: requestedY });
    }
    assertChestDrySurface(draft, map, requestedX, requestedY);
    // action 트리거 상자는 RM2K3 문 의미대로 벽 위도 허용 — 단 인접 칸에서 조사할 수 있어야 한다.
    const placement = resolveEventPlacement(draft, map, requestedX, requestedY, {
      kind: "interaction",
      label,
      code: "chest-impassable",
      replacesAutoInspect: true,
    });
    const { x, y, adjusted } = placement;
    assertChestDrySurface(draft, map, x, y);
    const contents = (args.contents ?? {}) as { itemId?: unknown; count?: unknown; gold?: unknown; outcomes?: unknown };
    const itemId = typeof contents.itemId === "string" && contents.itemId.length > 0 ? contents.itemId : undefined;
    // 수량: 0·음수·빈 칸은 안 준 것(1개). 한 상자에 99개까지.
    const itemAmount = typeof contents.count === "number" && Number.isFinite(contents.count) && contents.count >= 1 ? Math.min(99, Math.floor(contents.count)) : 1;
    const gold = typeof contents.gold === "number" && Number.isFinite(contents.gold) && contents.gold > 0
      ? Math.floor(contents.gold)
      : undefined;
    const outcomes = parseLootOutcomes(contents.outcomes);
    if (outcomes.length === 0 && !itemId && !gold) {
      throw new ToolError("contents.itemId 또는 contents.gold(양수) 중 최소 하나가 필요하거나, contents.outcomes 로 확률 결과를 지정하세요.", { code: "chest-empty-contents" });
    }
    if (outcomes.length > 0 && !outcomes.some((row) => row.weight > 0)) {
      throw new ToolError("contents.outcomes 에 0보다 큰 weight 가 하나 이상 필요합니다.", { code: "chest-zero-outcomes" });
    }
    const warnings: string[] = [];
    if (adjusted) warnings.push(placementAdjustedWarning(label, { x: requestedX, y: requestedY }, placement));
    const lookupRecord = (id: string | undefined) => id
      ? draft.database.items.find((item) => item.id === id) ?? draft.database.equipment.find((record) => record.id === id)
      : undefined;
    const warnMissing = (id: string | undefined): void => {
      if (id && !lookupRecord(id)) {
        warnings.push(`아이템 '${id}'가 데이터베이스(아이템·장비)에 없습니다 — upsert_item/upsert_equipment 로 먼저 만들거나 기존 id를 쓰세요`);
      }
    };
    const obtainPhrase = (rowItemId: string | undefined, rowAmount: number, rowGold: number | undefined, verb: "얻었다" | "주웠다"): string => {
      const rowRecord = lookupRecord(rowItemId);
      const rowLabel = rowRecord?.name.trim() || rowItemId;
      if (!rowLabel && !rowGold) return verb === "얻었다" ? "상자 안은 비어 있다." : "아무것도 주울 수 없었다.";
      const lootWord = rowAmount > 1 ? "개" : rowLabel ?? "";
      const lootItem = rowLabel ? `「${rowLabel}」${rowAmount > 1 ? ` ${rowAmount}개` : ""}` : "";
      const lootPhrase = lootItem ? (rowGold ? `${lootItem}${josa(lootWord, "와/과")} ${rowGold}G를` : `${lootItem}${josa(lootWord, "을/를")}`) : `${rowGold}G를`;
      return `${lootPhrase} ${verb}.`;
    };
    const grantAndSay = (rowItemId: string | undefined, rowAmount: number, rowGold: number | undefined, verb: "얻었다" | "주웠다"): Command[] => [
      ...lootGrantCommands({ itemId: rowItemId, gold: rowGold, ...(rowItemId && rowAmount > 1 ? { itemAmount: rowAmount } : {}) }),
      { kind: "text", body: obtainPhrase(rowItemId, rowAmount, rowGold, verb) },
    ];
    const itemRecord = lookupRecord(itemId);
    warnMissing(itemId);
    for (const row of outcomes) warnMissing(row.itemId);
    const itemLabel = itemRecord?.name.trim() || itemId;
    const rewardText = outcomes.length > 0
      ? `확률 ${formatChanceSummary(outcomes.map((row) => ({
        label: row.label || lookupRecord(row.itemId)?.name.trim() || row.itemId || (row.gold ? `${row.gold}G` : "없음"),
        weight: row.weight,
        then: [],
      })))}`
      : [itemLabel ? (itemAmount > 1 ? `${itemLabel} ${itemAmount}개` : itemLabel) : null, gold ? `${gold}G` : null].filter(Boolean).join(" · ");
    // 금액은 이 맵의 진행도(전투 보상·기존 상자·상점)와 견준다. 막지는 않는다 — 일부러 적은 상자도 있다.
    const goldAmounts = outcomes.length > 0 ? outcomes.map((row) => row.gold).filter((value): value is number => typeof value === "number") : (gold ? [gold] : []);
    const basis = goldAmounts.length ? buildMapPlacementContext(readOnlyProjectView(draft), map.id)?.chestGold : undefined;
    if (basis) {
      for (const amount of goldAmounts) {
        if (amount < basis.min || amount > basis.max) {
          warnings.push(`보상 ${amount}G 는 이 맵 기준 ${basis.min}~${basis.max}G(${basis.reason}) 밖입니다 — 의도가 아니면 그 범위로 다시 놓으세요`);
        }
      }
    }
    const verb = lying ? "주웠다" as const : "얻었다" as const;
    const rewardCommands: Command[] = outcomes.length > 0
      ? [{
        kind: "chance",
        branches: outcomes.map((row) => {
          const rowLabel = row.label || lookupRecord(row.itemId)?.name.trim() || row.itemId || (row.gold ? `${row.gold}G` : "없음");
          return {
            label: rowLabel,
            weight: row.weight,
            then: grantAndSay(row.itemId, row.itemAmount ?? 1, row.gold, verb),
          };
        }),
      }]
      : grantAndSay(itemId, itemAmount, gold, verb);
    const trigger: Trigger = { kind: "action" };
    if (lying) {
      // 바닥에 놓인 물건: 그 아이템의 아이콘이 칸에 보인다(한 장 그림 — 런타임이 16px 로 맞춘다). 주우면 그림도 막음도 사라진다.
      const icon = lyingItemIcon(itemRecord);
      if (itemId && !icon) warnings.push(`'${itemLabel}' 에는 칸에 보일 아이콘이 없어 주머니 그림으로 놓았습니다 — 아이템에 iconResourceId 를 주고 다시 부르면 그 그림으로 바뀝니다`);
      const id = (args.id as string | undefined) ?? genId("ev_pickup");
      const name = (args.name as string | undefined) ?? itemLabel ?? "떨어진 돈";
      const event: GameEvent = {
        id, x, y, trigger, commands: [],
        pages: [
          {
            id: `${id}_lying`, name, conditions: [{ kind: "selfSwitch", key: "A", value: false }],
            graphic: { sprite: { type: "bundled", id: icon ?? LYING_FALLBACK_ICON } },
            trigger, priority: "same", overlapForbidden: true, animationType: "fixedGraphic", movement: PASSIVE,
            commands: [
              ...rewardCommands,
              { kind: "setSelfSwitch", key: "A", value: true } as Command,
            ],
          },
          {
            id: `${id}_taken`, name: `${name}(주움)`, conditions: [{ kind: "selfSwitch", key: "A", value: true }],
            graphic: { transparent: true }, trigger, priority: "below", animationType: "fixedGraphic", movement: PASSIVE, commands: [],
          },
        ],
      };
      assertEventShape(event, warnings);
      const displaced = displaceAutoInspectEvents(map, event);
      if (displaced.length) warnings.push(`같은 칸의 가구 조사 이벤트 ${displaced.join(", ")} 를 바닥의 물건으로 대체했습니다.`);
      upsertEventIntoMap(map, event);
      return {
        summary: `${map.name} 바닥에 '${name}' 놓음 (${x}, ${y})${adjusted ? ` — 요청 좌표 (${requestedX}, ${requestedY})에서 자동 조정` : ""} — 조사하면 ${rewardText} 줍고 사라진다`,
        data: { eventId: id, x, y, adjusted },
        ...(warnings.length > 0 ? { warnings } : {}),
      };
    }
    const graphic = resolveGraphic({ query: "보물상자" }, { overrides: draft.charsetLabels });
    const id = (args.id as string | undefined) ?? genId("ev_chest");
    const name = (args.name as string | undefined) ?? "보물상자";
    const openCommands: Command[] = [
      ...chestOpenCommands(id, graphic),
      ...rewardCommands,
      { kind: "setSelfSwitch", key: "A", value: true } as Command,
    ];
    const event: GameEvent = {
      id,
      x,
      y,
      trigger,
      commands: [],
      pages: [
        {
          id: `${id}_closed`,
          name: `${name}(닫힘)`,
          conditions: [{ kind: "selfSwitch", key: "A", value: false }],
          graphic,
          trigger,
          priority: "same",
          overlapForbidden: true,
          animationType: "fixedGraphic",
          movement: PASSIVE,
          commands: openCommands,
        },
        {
          id: `${id}_opened`,
          name: `${name}(열림)`,
          conditions: [{ kind: "selfSwitch", key: "A", value: true }],
          graphic: chestOpenedGraphic(graphic),
          trigger,
          priority: "same",
          overlapForbidden: true,
          animationType: "fixedGraphic",
          movement: PASSIVE,
          commands: [{ kind: "text", body: "상자는 비어 있다." }],
        },
      ],
    };
    assertEventShape(event, warnings);
    const displaced = displaceAutoInspectEvents(map, event);
    if (displaced.length) warnings.push(`같은 칸의 가구 조사 이벤트 ${displaced.join(", ")} 를 보물상자로 대체했습니다.`);
    upsertEventIntoMap(map, event);
    return {
      summary: `${map.name}에 보물상자 '${name}' 배치 (${x}, ${y})${adjusted ? ` — 요청 좌표 (${requestedX}, ${requestedY})에서 자동 조정` : ""} — 보상 ${rewardText}`,
      data: { eventId: id, x, y, adjusted },
      ...(warnings.length > 0 ? { warnings } : {}),
    };
  },
};

// 세이브 포인트: 조사 → checkpointSave. (코퍼스 auto-save-point가 "불가"이던 갭 해소)
const placeStorageChest: ToolDefinition = {
  name: "place_storage_chest",
  description:
    "보관 상자 이벤트를 배치한다. 조사하면 openChest로 소지품↔상자 입출고 UI를 연다(session.chests).  보관·창고 상자(소지품 입출고)는 이 툴, 보상 상자는 place_chest, 장식 박스는 place_props." +
    "농장 창고·인벤 확장용. 보물상자(1회 보상)는 place_chest. 장식 박스는 place_props. " +
    "벽 위여도 인접 칸에서 조사할 수 있으면 그대로 두고, 사방이 막힌 칸이면 근처(반경 3) 통행 가능 칸으로 자동 착지한다.",
  mode: "write",
  // 그림 인자가 없다 — 금고·서랍장 칩은 도구가 고른다(place_chest · place_savepoint 와 같다). 안 적으면 칩 관문이 첫 호출을 되돌린다(2026-11-12 셋째 묶음).
  choosesOwnGraphic: true,
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string" },
      x: { type: "integer" },
      y: { type: "integer" },
      name: { type: "string" },
      id: { type: "string" },
      chestId: { type: "string", description: "session.chests 키. 생략 시 storage_<eventId>" },
      template: { type: "string", description: "farm | warehouse | vault. 기본 farm" },
      displayName: { type: "string", description: "플레이 창에 보이는 이름" },
    },
    required: ["mapId", "x", "y"],
  },
  invalidArgsExample: { mapId: "map_1", x: 4, y: 6, name: "창고 상자" },
  run(draft, args): ToolExecResult {
    const map = requireMap(draft, args.mapId as string);
    const requestedX = args.x as number;
    const requestedY = args.y as number;
    if (!inMapBounds(map, requestedX, requestedY)) {
      throw new ToolError(`보관 상자 위치가 맵 밖입니다: (${requestedX}, ${requestedY})`, { code: "storage-chest-out-of-bounds", mapId: map.id, x: requestedX, y: requestedY });
    }
    const placement = resolveEventPlacement(draft, map, requestedX, requestedY, {
      kind: "interaction",
      label: "보관 상자",
      code: "storage-chest-impassable",
      replacesAutoInspect: true,
    });
    const { x, y, adjusted } = placement;
    const id = (args.id as string | undefined) ?? genId("ev_storage_chest");
    const name = (args.name as string | undefined) ?? "보관 상자";
    // 이름·템플릿이 금고를 가리키면 금고 그림, 아니면 서랍장. 「철제 금고」가 서랍장으로 서던 경로(2026-09-27).
    // object2#2 는 원본 대조로 「원형 바닥 판」으로 정정됐다(characterReferenceCorrections) — 금고 칩이 없으면
    // 모든 금고 보관 상자가 graphic-not-found 로 실패했다. 금고 라벨 칩(프로젝트 덮어쓰기 포함)이 없을 때만 서랍장으로 선다.
    const vault = args.template === "vault" || /금고|vault|safe/iu.test(name);
    const pick = { overrides: draft.charsetLabels };
    // object2#7 은 원본 화소 재대조(2026-11-07)로 「광산 수레」다 — 번들에 서랍장 칩은 없다. 프로젝트가 서랍장 라벨을 붙이지 않았으면
    // 보물상자(place_chest, object1#7 나무 상자)와 구분되는 빨간 상자(object1#6)로 선다.
    const graphic = vault && pickNpcGraphic("금고", pick) ? resolveGraphic({ query: "금고" }, pick)
      : pickNpcGraphic("서랍장", pick) ? resolveGraphic({ query: "서랍장" }, pick)
      : charsetGraphic("tex_easyrpg_charset_object1", 6);
    const chestIdRaw = typeof args.chestId === "string" ? args.chestId.trim() : "";
    const chestId = chestIdRaw || `storage_${id}`;
    const templateRaw = typeof args.template === "string" ? args.template.trim() : "farm";
    const template = templateRaw === "warehouse" || templateRaw === "vault" || templateRaw === "farm" ? templateRaw : "farm";
    const displayNameRaw = typeof args.displayName === "string" ? args.displayName.trim() : "";
    const displayName = displayNameRaw || (typeof args.name === "string" ? args.name.trim() : "") || undefined;
    const trigger: Trigger = { kind: "action" };
    const openChest: Command = {
      kind: "openChest",
      chestId,
      template,
      ...(displayName ? { displayName } : {}),
    };
    const event: GameEvent = {
      id,
      x,
      y,
      trigger,
      commands: [],
      pages: [
        {
          id: `${id}_page`,
          name,
          conditions: [],
          graphic,
          trigger,
          priority: "same",
          overlapForbidden: true,
          animationType: "fixedGraphic",
          movement: PASSIVE,
          commands: [openChest],
        },
      ],
    };
    assertEventShape(event);
    upsertEventIntoMap(map, event);
    return {
      summary: `${map.name}에 보관 상자 '${name}' 배치 (${x}, ${y})${adjusted ? ` — 요청 좌표 (${requestedX}, ${requestedY})에서 자동 조정` : ""} — chestId=${chestId}`,
      data: { eventId: id, x, y, chestId, adjusted },
      ...(adjusted ? { warnings: [placementAdjustedWarning("보관 상자", { x: requestedX, y: requestedY }, placement)] } : {}),
    };
  },
};

const placeSavepoint: ToolDefinition = {
  name: "place_savepoint",
  description: "세이브 포인트 이벤트를 배치한다(크리스탈 외형, 기본으로 늘 빛남 — glow). 조사하면 mode 에 따라 동작한다 — both(기본): 사망 재시도용 체크포인트를 기록하고 **저장 칸 메뉴(openSaveMenu)** 도 연다(크로노 트리거식: 크리스탈에서 3칸 중 골라 저장) · slot: 저장 칸 메뉴만 · checkpoint: 체크포인트만(저장 칸 안 염, 새로고침하면 사라진다 — 호러·사망 재시도용) · heal: 저장 없이 파티 전원 회복만 하는 자리(회복의 샘). 플레이어가 새로고침 뒤에도 이어 하려면 slot 이나 both 다. 맵이 저장 금지(set_map_properties disableSave)면 경고한다. 벽 위여도 인접 칸에서 조사할 수 있으면 그대로 두고, 사방이 막힌 칸이면 근처(반경 3) 통행 가능 칸으로 자동 착지한다. 세이브 포인트는 반드시 이 툴 — place_npc/upsert_event 흉내 금지.",
  mode: "write",
  choosesOwnGraphic: true,
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string" },
      x: { type: "integer" },
      y: { type: "integer" },
      name: { type: "string" },
      id: { type: "string" },
      heal: { type: "boolean", description: "true 면 저장 전에 파티 전원 회복(recoverAll). 기본 false — 크로노 트리거의 세이브 포인트는 회복하지 않는다." },
      mode: { type: "string", enum: ["both", "slot", "checkpoint", "heal"], description: "both (default): retry checkpoint + save-slot menu · slot: save-slot menu only · checkpoint: retry checkpoint only · heal: a healing spot — examining it fully heals the party and does NOT save (a «healing spring»)." },
      prompt: { type: "string", description: "조사하면 먼저 묻는 말(예: 「기록하시겠습니까?」). 주면 예/아니오 선택지가 뜨고 「예」일 때만 저장 칸을 연다." },
      glow: { type: "boolean", description: "true(기본) 면 세이브 포인트가 늘 빛난다 — 숨 쉬듯 커졌다 작아지는 빛무리·둘레 반짝임·위로 오르는 빛 알갱이·퍼지는 고리(page.glow). 화면 끝에서도 보인다. false 면 끔" },
      glowColor: { type: "string", description: "빛 색 #rrggbb(기본 푸른 별빛 #8fd8ff)" },
      sparkleRadius: { type: "integer", minimum: 0, maximum: 6, description: "플레이어가 이 칸 수 안으로 다가오면 세이브 포인트에 반짝임이 한 번 터진다(page.nearSparkle). 0 이면 끔. objectId 를 주면 기본 2." },
      objectId: { type: "string", description: "세이브 포인트를 눈에 띄는 공용 오브젝트 그림(stamp_object 와 같은 id, 예: 받침 위 수정 덩이)으로 세운다. x,y 를 그림의 왼쪽 위로 찍고, 이벤트는 그림 맨 아래 줄 가운데 칸에 투명하게 둔다. 생략하면 한 칸 크기 수정 그림(cc0-jetrel-crystal)." },
    },
    required: ["mapId", "x", "y"],
    additionalProperties: false,
  },
  prepare: (args) => (typeof args.objectId === "string" ? prepareSharedObject(args.objectId) : Promise.resolve()),
  run(draft, args): ToolExecResult {
    let map = requireMap(draft, args.mapId as string);
    let requestedX = args.x as number;
    let requestedY = args.y as number;
    let objectFootprint: { x: number; y: number; w: number; h: number } | undefined;
    if (typeof args.objectId === "string" && args.objectId) {
      // 오브젝트를 찍고, 바뀐 칸의 테두리에서 맨 아래 줄 가운데를 조사 칸으로 쓴다(그림은 칸이 맡고 이벤트는 투명).
      const stamp = SHARED_OBJECT_TOOLS.find((tool) => tool.name === "stamp_object");
      if (!stamp) throw new ToolError("stamp_object 도구가 없습니다.", { code: "savepoint-no-stamp", mapId: map.id });
      const bodyLayers = ["lowerTiles", "upperTiles", "upperOverlayTiles"] as const;
      const overlayLayer = "lowerOverlayTiles" as const;
      const allLayers = [...bodyLayers, overlayLayer] as const;
      const before = allLayers.map((key) => [...((map as unknown as Record<string, number[] | undefined>)[key] ?? [])]);
      stamp.run(draft, { objectId: args.objectId, mapId: map.id, x: requestedX, y: requestedY });
      map = requireMap(draft, args.mapId as string);
      const scanBounds = (keys: readonly (typeof allLayers)[number][]) => {
        let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
        for (const key of keys) {
          const li = allLayers.indexOf(key);
          const after = (map as unknown as Record<string, number[] | undefined>)[key] ?? [];
          for (let i = 0; i < after.length; i += 1) {
            if (after[i] === (before[li]![i] ?? -1)) continue;
            const cx = i % map.width, cy = Math.floor(i / map.width);
            minX = Math.min(minX, cx); maxX = Math.max(maxX, cx); minY = Math.min(minY, cy); maxY = Math.max(maxY, cy);
          }
        }
        return Number.isFinite(minX) ? { minX, minY, maxX, maxY } : undefined;
      };
      const bounds = scanBounds(bodyLayers) ?? scanBounds([overlayLayer]);
      if (bounds) {
        objectFootprint = { x: bounds.minX, y: bounds.minY, w: bounds.maxX - bounds.minX + 1, h: bounds.maxY - bounds.minY + 1 };
        requestedX = Math.floor((bounds.minX + bounds.maxX) / 2);
        requestedY = bounds.maxY;
      }
    }
    // heal = 회복만 하는 자리 — 저장·체크포인트 없음.
    const saveMode = args.mode === undefined ? "both" : args.mode;
    if (saveMode !== "both" && saveMode !== "slot" && saveMode !== "checkpoint" && saveMode !== "heal") {
      throw new ToolError(`mode must be one of both | slot | checkpoint | heal (got ${JSON.stringify(args.mode)}).`, { code: "invalid-args", mapId: map.id });
    }
    const healOnly = saveMode === "heal";
    const heal = args.heal === true || healOnly;
    if (!inMapBounds(map, requestedX, requestedY)) {
      throw new ToolError(`세이브 포인트 위치가 맵 밖입니다: (${requestedX}, ${requestedY})`, { code: "savepoint-out-of-bounds", mapId: map.id, x: requestedX, y: requestedY });
    }
    // priority "below" 이지만 트리거는 action — 밟는 이벤트가 아니므로 interaction 규칙을 쓴다.
    const placement = resolveEventPlacement(draft, map, requestedX, requestedY, {
      kind: "interaction",
      label: healOnly ? "회복 지점" : "세이브 포인트",
      code: "savepoint-impassable",
      replacesAutoInspect: true,
    });
    const { x, y, adjusted } = placement;
    const prompt = typeof args.prompt === "string" && args.prompt.trim() ? args.prompt.trim() : undefined;
    const sparkleRadius = Math.max(0, Math.min(6, Math.round(Number(args.sparkleRadius ?? (objectFootprint ? 2 : 0)) || 0)));
    const graphic = objectFootprint
      ? ({ transparent: true } as EventPageGraphic)
      // 걷기 칩에는 수정이 없다 — 「크리스탈」 검색이 물건 2 의 회색 바위(6번)를 골랐다(2026-11-07). 번들 수정 그림을 쓴다.
      : crystalGraphic();
    const id = (args.id as string | undefined) ?? genId("ev_save");
    const name = (typeof args.name === "string" && args.name.trim() ? args.name.trim() : undefined) ?? (healOnly ? "회복 지점" : "세이브 포인트");
    const trigger: Trigger = { kind: "action" };
    const event: GameEvent = {
      id,
      x,
      y,
      // 이벤트 이름 — 회복 지점은 맵 읽기·할 일 확인이 이름으로 알아본다.
      ...(healOnly ? { name } : {}),
      trigger,
      commands: [],
      pages: [
        {
          id: `${id}_page`,
          name,
          conditions: [],
          graphic,
          trigger,
          priority: "below",
          overlapForbidden: false,
          animationType: "fixedGraphic",
          movement: PASSIVE,
          ...(sparkleRadius > 0 ? { nearSparkle: { radius: sparkleRadius } } : {}),
          ...(args.glow !== false ? { glow: {
            radius: 2,
            ...(typeof args.glowColor === "string" && /^#[0-9a-f]{6}$/i.test(args.glowColor) ? { color: args.glowColor.toLowerCase() } : {}),
            // 오브젝트 그림이면 빛은 그림 가운데 — 이벤트는 맨 아래 줄 가운데에 있다.
            ...(objectFootprint ? { offsetX: objectFootprint.x + (objectFootprint.w - 1) / 2 - x, offsetY: objectFootprint.y + (objectFootprint.h - 1) / 2 - y } : {}),
          } } : {}),
          commands: healOnly ? [{ kind: "recoverAll" } as Command, { kind: "text", body: "기운이 돌아온다." } as Command] : [
            ...(heal ? [{ kind: "recoverAll" } as Command] : []),
            ...(saveMode !== "slot" ? [{ kind: "checkpointSave", label: "savepoint" } as Command] : []),
            ...(prompt && saveMode !== "checkpoint"
              ? [...(heal ? [{ kind: "text", body: "기운이 돌아온다." } as Command] : []),
                { kind: "choices", prompt, cancelBehavior: "branch", options: [
                  { text: "예", branch: [{ kind: "openSaveMenu" }] },
                  { text: "아니오", branch: [] },
                ], cancelBranch: [] } as unknown as Command]
              : [
                { kind: "text", body: heal ? "기운이 돌아온다. 이곳에 모험을 기록한다." : saveMode === "checkpoint" ? "이곳에 모험을 기록한다." : "이곳에 모험을 기록할 수 있다." } as Command,
                ...(saveMode !== "checkpoint" ? [{ kind: "openSaveMenu" } as Command] : []),
              ]),
          ],
        },
      ],
    };
    assertEventShape(event);
    upsertEventIntoMap(map, event);
    const saveWarnings = [
      ...(adjusted ? [placementAdjustedWarning("세이브 포인트", { x: requestedX, y: requestedY }, placement)] : []),
      ...(map.disableSave && saveMode !== "checkpoint" && !healOnly ? [`${map.name} 은(는) 저장 금지 맵이라 저장 칸 메뉴에서 저장할 수 없습니다 — 저장 장소라면 set_map_properties 로 이 맵의 저장 금지를 끄세요.`] : []),
    ];
    if (healOnly) {
      return {
        summary: `${map.name}: healing spot '${name}' placed at (${x}, ${y})${objectFootprint ? ` · picture ${String(args.objectId)}` : ""} — examining it fully heals the party; it does not save${adjusted ? ` — moved from the requested (${requestedX}, ${requestedY})` : ""}`,
        data: { eventId: id, x, y, adjusted, heal, mode: saveMode, ...(objectFootprint ? { object: { id: args.objectId, ...objectFootprint } } : {}) },
        ...(saveWarnings.length > 0 ? { warnings: saveWarnings } : {}),
      };
    }
    return {
      summary: `${map.name}에 세이브 포인트 '${name}' 배치 (${x}, ${y})${objectFootprint ? ` · 그림 ${String(args.objectId)}` : ""} — ${saveMode === "slot" ? "저장 칸 메뉴" : saveMode === "checkpoint" ? "체크포인트(저장 칸 안 염)" : "체크포인트 + 저장 칸 메뉴"}${heal ? " · 전원 회복 포함" : ""}${adjusted ? ` — 요청 좌표 (${requestedX}, ${requestedY})에서 자동 조정` : ""}`,
      data: { eventId: id, x, y, adjusted, heal, mode: saveMode, ...(objectFootprint ? { object: { id: args.objectId, ...objectFootprint } } : {}) },
      ...(saveWarnings.length > 0 ? { warnings: saveWarnings } : {}),
    };
  },
};

function chaseSpec(value: unknown): {
  readonly at: Point;
  readonly graphic?: unknown;
  readonly speed?: number;
  readonly sightRange?: number;
  readonly blendMode?: "add" | "screen" | "multiply";
} {
  if (typeof value !== "object" || value === null || Array.isArray(value)) {
    throw new ToolError("chaser는 {at,graphic?,speed?,sightRange?,blendMode?} 객체여야 합니다.", { code: "chaser-spec" });
  }
  const record = value as { at?: unknown; graphic?: unknown; speed?: unknown; sightRange?: unknown; blendMode?: unknown };
  if (record.blendMode !== undefined && record.blendMode !== "add" && record.blendMode !== "screen" && record.blendMode !== "multiply") {
    throw new ToolError("chaser.blendMode 는 add|screen|multiply 입니다.", { code: "chaser-spec" });
  }
  return {
    at: pointFromRecord(record.at, "chaser.at"),
    graphic: record.graphic,
    speed: typeof record.speed === "number" ? record.speed : undefined,
    sightRange: typeof record.sightRange === "number" ? record.sightRange : undefined,
    ...(record.blendMode ? { blendMode: record.blendMode as "add" | "screen" | "multiply" } : {}),
  };
}

/** 죽이지 않는 추격자의 «닿음» 장면 — script_cutscene 과 같은 비트 검증을 거친다. */
function compileChaserTouch(draft: Project, map: GameMap, chaserId: string, beats: unknown): Command[] {
  if (!Array.isArray(beats) || beats.length === 0) throw new ToolError("onTouch 는 비어 있지 않은 CutsceneBeat 배열이어야 합니다.", { code: "invalid-args" });
  try {
    return compileCutscene(beats as CutsceneBeat[], {
      context: {
        eventIds: new Set([...map.events.map((event) => event.id), chaserId]),
        resourceIds: collectResourceIds(draft),
        mapIds: new Set(Object.keys(draft.maps)),
        switchIds: new Set((draft.switches ?? []).map((sw) => sw.id)),
        endingIds: new Set((draft.endings ?? []).map((ending) => ending.id)),
      },
    });
  } catch (cause) {
    if (cause instanceof CutsceneValidationError) throw new ToolError(`onTouch 검증 실패: ${cause.reasons.join(" / ")}`, { code: "cutscene-validation", mapId: map.id });
    throw cause;
  }
}

function rectFromRecord(value: unknown, label: string): { x: number; y: number; w: number; h: number } {
  if (typeof value !== "object" || value === null || Array.isArray(value)) {
    throw new ToolError(`${label}는 {x,y,w,h} 객체여야 합니다.`, { code: "rect" });
  }
  const record = value as { x?: unknown; y?: unknown; w?: unknown; h?: unknown; width?: unknown; height?: unknown };
  const w = typeof record.w === "number" ? record.w : record.width;
  const h = typeof record.h === "number" ? record.h : record.height;
  if (typeof record.x !== "number" || typeof record.y !== "number" || typeof w !== "number" || typeof h !== "number") {
    throw new ToolError(`${label}.x/y/w/h 숫자가 필요합니다.`, { code: "rect" });
  }
  return { x: Math.trunc(record.x), y: Math.trunc(record.y), w: Math.max(0, Math.trunc(w)), h: Math.max(0, Math.trunc(h)) };
}

function trapCells(map: GameMap, args: Record<string, unknown>): Point[] {
  const cells: Point[] = [];
  if (args.at !== undefined) cells.push(pointFromRecord(args.at, "at"));
  if (Array.isArray(args.cells)) {
    args.cells.forEach((entry, index) => cells.push(pointFromRecord(entry, `cells[${index}]`)));
  }
  if (cells.length === 0) throw new ToolError("at 또는 cells 중 하나가 필요합니다.", { code: "trap-cells", mapId: map.id });
  for (const cell of cells) {
    if (!inMapBounds(map, cell.x, cell.y)) {
      throw new ToolError(`트랩 위치가 맵 밖입니다: (${cell.x}, ${cell.y})`, { code: "trap-out-of-bounds", mapId: map.id, x: cell.x, y: cell.y });
    }
  }
  return cells;
}

function pointFromRecord(value: unknown, label: string): Point {
  if (typeof value !== "object" || value === null || Array.isArray(value)) {
    throw new ToolError(`${label}는 {x,y} 객체여야 합니다.`, { code: "trap-point" });
  }
  const record = value as { x?: unknown; y?: unknown };
  if (typeof record.x !== "number" || typeof record.y !== "number") {
    throw new ToolError(`${label}.x/y 숫자가 필요합니다.`, { code: "trap-point" });
  }
  return { x: Math.trunc(record.x), y: Math.trunc(record.y) };
}

function trapTrigger(value: unknown): Trigger {
  if (value === "touch") return { kind: "touch" };
  if (value === "action") return { kind: "action" };
  throw new ToolError("trigger는 touch 또는 action이어야 합니다.", { code: "trap-trigger" });
}

function trapEvent(
  id: string,
  x: number,
  y: number,
  trigger: Trigger,
  graphic: EventPage["graphic"],
  message: string | undefined
): GameEvent {
  return {
    id,
    x,
    y,
    trigger,
    commands: [],
    pages: [
      {
        id: `${id}_page`,
        name: "즉사 트랩",
        conditions: [],
        graphic,
        trigger,
        priority: "below",
        overlapForbidden: false,
        animationType: "fixedGraphic",
        movement: PASSIVE,
        commands: [{ kind: "killPlayer", ...(message ? { message } : {}) }],
      },
    ],
  };
}

export function ensureMapCheckpointEvent(project: Project, map: GameMap): string {
  const existing = map.events.find((event) => event.id === `${map.id}_checkpoint_auto`);
  if (existing) return existing.id;
  const id = `${map.id}_checkpoint_auto`;
  const spot = checkpointSpot(project, map, id);
  map.events.push({
    id,
    x: spot.x,
    y: spot.y,
    trigger: { kind: "auto" },
    commands: [],
    pages: [
      {
        id: `${id}_page`,
        name: "진입 체크포인트",
        conditions: [{ kind: "selfSwitch", key: "A", value: false }],
        graphic: { transparent: true },
        trigger: { kind: "auto" },
        priority: "below",
        overlapForbidden: false,
        animationType: "fixedGraphic",
        movement: PASSIVE,
        commands: [
          { kind: "setSelfSwitch", key: "A", value: true },
          { kind: "checkpointSave", label: "map-entry" },
        ],
      },
    ],
  });
  return id;
}

const duplicateEvent: ToolDefinition = {
  name: "duplicate_event",
  description: "이벤트를 다른 맵/좌표로 복제한다. 원본 트리거/우선순위 기준으로 통행 가능 칸에 착지한다(밟는 이벤트·캐릭터형은 통행 가능 칸 강제, 그 외는 인접 통행 가능 칸 필요). 같은 NPC/이벤트를 다른 자리에 하나 더 두라는 요청의 정본.",
  mode: "write",
  parameters: {
    type: "object",
    properties: {
      fromMapId: { type: "string" },
      eventId: { type: "string" },
      toMapId: { type: "string" },
      x: { type: "integer" },
      y: { type: "integer" },
      newId: { type: "string" },
    },
    required: ["fromMapId", "eventId", "toMapId", "x", "y"],
  },
  run(draft, args): ToolExecResult {
    const fromMap = requireMap(draft, args.fromMapId as string);
    const toMap = requireMap(draft, args.toMapId as string);
    const source = fromMap.events.find((event) => event.id === args.eventId);
    if (!source) throw new ToolError(`복제할 이벤트를 찾을 수 없습니다: ${args.eventId}`, { code: "event-not-found" });
    const newId = (args.newId as string | undefined) ?? genId("ev_copy");
    const requestedX = args.x as number;
    const requestedY = args.y as number;
    if (!inMapBounds(toMap, requestedX, requestedY)) {
      throw new ToolError(`복제 위치가 맵 밖입니다: (${requestedX}, ${requestedY})`, { code: "duplicate-out-of-bounds", mapId: toMap.id, x: requestedX, y: requestedY });
    }
    const placement = resolveEventPlacement(draft, toMap, requestedX, requestedY, {
      kind: "interaction",
      steppable: eventIsSteppable(source),
      ignoreEventId: newId,
      label: `이벤트 '${newId}'`,
      code: "duplicate-event-impassable",
    });
    const clone: GameEvent = { ...structuredClone(source), id: newId, x: placement.x, y: placement.y };
    upsertEventIntoMap(toMap, clone);
    return {
      summary: `이벤트 '${args.eventId}' → '${newId}' (${toMap.name} ${placement.x}, ${placement.y})${placement.adjusted ? ` — 요청 좌표 (${requestedX}, ${requestedY})에서 자동 조정` : ""}`,
      data: { eventId: newId, x: placement.x, y: placement.y, adjusted: placement.adjusted },
      ...(placement.adjusted ? { warnings: [placementAdjustedWarning(`이벤트 '${newId}'`, { x: requestedX, y: requestedY }, placement)] } : {}),
    };
  },
};

const removeEvent: ToolDefinition = {
  name: "remove_event",
  description: "Remove an event from a map (destructive). Refused when the event is the only thing that turns on a switch other events' pages wait for (removing it would block the story).",
  mode: "write",
  parameters: {
    type: "object",
    properties: { mapId: { type: "string" }, eventId: { type: "string" } },
    required: ["mapId", "eventId"],
  },
  run(draft, args): ToolExecResult {
    const map = requireMap(draft, args.mapId as string);
    const index = map.events.findIndex((event) => event.id === args.eventId);
    if (index < 0) throw new ToolError(`제거할 이벤트를 찾을 수 없습니다: ${args.eventId}`, { code: "event-not-found" });
    // 남는 페이지가 기다리는 스위치를 이 이벤트만 켜면 지우지 않는다(진행이 영영 안 열린다 — strandedSwitches.ts).
    const stranded = strandedByRemoval(draft, map.id, args.eventId as string);
    if (stranded.length) throw new ToolError(strandedRefusal(args.eventId as string, stranded), { code: "remove-strands-progress" });
    map.events.splice(index, 1);
    return { summary: `${map.name}에서 이벤트 '${args.eventId}' 제거`, warnings: [`파괴적 작업: 이벤트 '${args.eventId}'를 삭제했습니다.`] };
  },
};

/**
 * 시간 시스템이 켜지면 시간표 칸이 NPC 좌표를 덮는다(npcSchedules.updateNpcSchedules).
 * 옮긴 NPC 의 옛 자리 칸은 새 자리로 따라가게 하고, 다른 곳을 가리키는 칸은 경고로 남긴다 —
 * 옮기라는 요청은 이 NPC 를 여기 두라는 뜻인데, 옛 칸이 남으면 조용히 옛 자리로 돌아간다.
 */
function followScheduleSlots(mapId: string, event: GameEvent, previous: Point): string[] {
  if (!event.schedule?.length || (previous.x === event.x && previous.y === event.y)) return [];
  let followed = 0;
  event.schedule = event.schedule.map((entry) => {
    if (entry.at.mapId !== mapId || entry.at.x !== previous.x || entry.at.y !== previous.y) return entry;
    followed += 1;
    return { ...entry, at: { ...entry.at, x: event.x, y: event.y } };
  });
  const elsewhere = event.schedule
    .filter((entry) => entry.at.mapId !== mapId || entry.at.x !== event.x || entry.at.y !== event.y)
    .map((entry) => `${JSON.stringify(entry.when)} → ${entry.at.mapId} (${entry.at.x}, ${entry.at.y})${entry.activity ? ` ${entry.activity}` : ""}`);
  const notes = followed > 0 ? [`시간표 ${followed}칸을 새 자리 (${event.x}, ${event.y})로 옮겼다.`] : [];
  if (elsewhere.length > 0) {
    notes.push(`'${event.name ?? event.id}' 의 시간표가 시간 시스템에서 이 NPC 를 다른 곳으로 옮긴다: ${elsewhere.join("; ")} — 고정하려면 set_npc_schedule 로 비우거나 고쳐라.`);
  }
  return notes;
}

/** move_event 의 목적지: x,y(절대) · dx,dy(지금 칸 기준) · where(자리 낱말 — 자리 규칙 resolveWhere 가 칸을 고른다) 가운데 하나. */
function moveTarget(project: Project, map: GameMap, event: GameEvent, args: Readonly<Record<string, unknown>>): { x: number; y: number; how?: string } {
  const int = (v: unknown): v is number => typeof v === "number" && Number.isInteger(v);
  if (int(args.x) && int(args.y)) return { x: args.x, y: args.y };
  if (int(args.dx) || int(args.dy)) return { x: event.x + (int(args.dx) ? args.dx : 0), y: event.y + (int(args.dy) ? args.dy : 0) };
  const where = typeof args.where === "string" ? args.where.trim() : "";
  if (!where) {
    throw new ToolError(`move_event needs a target for '${event.id}' (now at (${event.x}, ${event.y})): x and y (a cell), dx and dy (cells from where it stands: dx -2 = two cells left), or where (a place word such as "문 앞" or "카운터 옆" — the tool picks a free walkable cell and returns it).`, { code: "move-event-no-target", mapId: map.id });
  }
  const found = resolveWhere(project, map, where, { exceptId: event.id, role: event.name ?? "" });
  if (found.fallback) {
    throw new ToolError(`No free cell on ${map.name ?? map.id} matches where "${where}". Nothing was moved. Use a word this map has — 입구 (entrance) · 광장 (square) · 문 앞 (door) · «X 옆/앞/뒤» with X = an object label or an event name on this map · 구석 (corner) · 창가 (window) · 북쪽 벽 (north wall) — or give dx,dy from its current cell (${event.x}, ${event.y}).`, { code: "move-event-where-unknown", mapId: map.id });
  }
  return { ...found.cell, ...(found.how ? { how: found.how } : {}) };
}

const moveEvent: ToolDefinition = {
  name: "move_event",
  description: "Move an event to another cell of the same map and return the cell it landed on. Give ONE target: x,y (a cell) · dx,dy (cells from where it stands now — dx -2 = two cells left, dy 1 = one cell down) · where (a place word; the tool picks a free walkable cell that blocks no path — no coordinates needed). "
    + "The event lands on a cell that fits its trigger and body: people and step-on events need a walkable cell, others need a walkable neighbour; an unfit cell moves to the nearest fit one within 3 cells (the result says so). To relocate something, move it with this tool — do not delete the event and create a new one.",
  mode: "write",
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string" }, eventId: { type: "string" },
      x: { type: "integer", description: "Target cell x (with y)." }, y: { type: "integer", description: "Target cell y (with x)." },
      dx: { type: "integer", description: "Cells to the right of its current cell (negative = left). Use instead of x,y for «two cells left»." },
      dy: { type: "integer", description: "Cells below its current cell (negative = up)." },
      where: { type: "string", description: "Place word instead of coordinates: 입구 (entrance) · 광장 (square) · 문 앞 (in front of the door) · «X 옆/앞/뒤» (beside / in front of / behind X — X is an object label like 카운터·우물·침대 or the name of another event) · 구석 (corner) · 창가 (by the window) · 북쪽 벽 (north wall; also 남·동·서) — add a room word (홀·부엌·침실) to stay inside that room." },
      from: { ...COORD_SCHEMA, description: "접근성을 검사할 같은 맵의 진입 좌표. 린트 후보의 from을 그대로 전달한다. 생략하면 시작 맵의 시작 위치, 그 외 맵은 로컬 접근성을 사용한다." },
    },
    required: ["mapId", "eventId"],
  },
  run(draft, args): ToolExecResult {
    const map = requireMap(draft, args.mapId as string);
    const event = map.events.find((entry) => entry.id === args.eventId);
    if (!event) throw new ToolError(`옮길 이벤트를 찾을 수 없습니다: ${args.eventId}`, { code: "event-not-found" });
    const target = moveTarget(draft, map, event, args);
    const requestedX = target.x;
    const requestedY = target.y;
    if (!inMapBounds(map, requestedX, requestedY)) throw new ToolError(`이동 위치가 맵 밖입니다: (${requestedX}, ${requestedY})`, { mapId: map.id, x: requestedX, y: requestedY });
    const from = args.from as Point | undefined;
    if (from !== undefined && (!Number.isInteger(from.x) || !Number.isInteger(from.y)
      || !inMapBounds(map, from.x, from.y) || !isPassable(draft, map, from.x, from.y))) {
      throw new ToolError("from은 같은 맵의 통행 가능한 정수 좌표여야 합니다. get_map_region으로 진입 위치를 확인하세요.", {
        code: "move-event-origin-invalid", mapId: map.id, x: from.x, y: from.y,
      });
    }
    const placement = resolveEventPlacement(draft, map, requestedX, requestedY, {
      kind: eventRequiresPassableTile(event) ? "character" : "interaction",
      event,
      from,
      steppable: eventIsSteppable(event),
      ignoreEventId: event.id,
      label: `이벤트 '${event.id}'`,
      code: "move-event-impassable",
    });
    const previous = { x: event.x, y: event.y };
    const reachBefore = walkAroundSolidEvents(draft, map);
    event.x = placement.x;
    event.y = placement.y;
    // 길을 막는 자리로 옮기면 다른 사람·물건이 못 닿게 된다(2026-10-25 G33: 장난감을 옮긴 뒤 장면 시험이 (2,6)→(11,5) 못 감으로 실패).
    const reachAfter = reachBefore ? walkAroundSolidEvents(draft, map) : null;
    const cutOff: string[] = [];
    if (reachBefore && reachAfter && reachAfter.size < reachBefore.size) {
      const touches = (set: Set<number>, ev: { x: number; y: number }) => [[1, 0], [-1, 0], [0, 1], [0, -1], [0, 0]].some(([dx, dy]) => { const x = ev.x + dx!, y = ev.y + dy!; return inMapBounds(map, x, y) && set.has(y * map.width + x); });
      for (const other of map.events) if (other.id !== event.id && (other.pages ?? []).some((pg) => { const k = typeof pg.trigger === "string" ? pg.trigger : (pg.trigger as { kind?: string } | undefined)?.kind ?? "action"; return !/^(auto|autorun|parallel)/u.test(k); }) && touches(reachBefore, other) && !touches(reachAfter, other)) cutOff.push(`${other.name || other.id}(${other.x},${other.y})`);
    }
    const warnings = [
      ...(cutOff.length ? [`이 자리가 길을 막아 ${cutOff.slice(0, 5).join(", ")}${cutOff.length > 5 ? ` 외 ${cutOff.length - 5}개` : ""} 에 더는 걸어 닿지 못한다 — 통로가 아닌 벽 쪽 칸으로 옮긴다`] : []),
      ...(placement.adjusted ? [placementAdjustedWarning(`이벤트 '${event.id}'`, { x: requestedX, y: requestedY }, placement)] : []),
      ...followScheduleSlots(map.id, event, previous),
    ];
    return {
      summary: `이벤트 '${args.eventId}' → (${placement.x}, ${placement.y})${target.how ? ` — ${target.how}` : ""}${placement.adjusted ? ` — 요청 좌표 (${requestedX}, ${requestedY})에서 자동 조정` : ""}`,
      data: { eventId: event.id, x: placement.x, y: placement.y, from: previous, adjusted: placement.adjusted, ...(target.how ? { how: target.how } : {}) },
      ...(warnings.length > 0 ? { warnings } : {}),
    };
  },
};

/**
 * 진입 체크포인트(auto 트리거)의 자리.
 *
 * auto 는 좌표와 무관하게 발동하므로 지형 안에 있어도 기능은 살아 있다 — 문제는
 * `event-unreachable` 린트뿐이다. 그래서 통행 가능 칸을 **선호**하되, 좌상단 반경 3이 전부
 * 막혔다고 ToolError 를 올려 place_trap/make_chase_scene 전체를 죽이지는 않는다
 * (동굴·두꺼운 벽 맵에서 그렇게 되면 고치려던 버그보다 나쁘다). 맵 전체를 훑어 첫 통행 칸을
 * 쓰고, 통행 칸이 하나도 없으면 종전대로 (0,0).
 */
function checkpointSpot(project: Project, map: GameMap, id: string): Point {
  const lock = activeToolLockRegion(project);
  const lockRect = lock && lock.mapId === map.id ? lock : undefined;
  const originX = lockRect ? lockRect.x : 0;
  const originY = lockRect ? lockRect.y : 0;
  try {
    const placement = resolveEventPlacement(project, map, originX, originY, {
      kind: "character",
      ignoreEventId: id,
      label: "진입 체크포인트",
      code: "checkpoint-impassable",
    });
    return { x: placement.x, y: placement.y };
  } catch (cause) {
    if (!(cause instanceof ToolError)) throw cause;
  }
  const y0 = lockRect ? lockRect.y : 0;
  const y1 = lockRect ? Math.min(map.height, lockRect.y + lockRect.height) : map.height;
  const x0 = lockRect ? lockRect.x : 0;
  const x1 = lockRect ? Math.min(map.width, lockRect.x + lockRect.width) : map.width;
  for (let y = y0; y < y1; y += 1) {
    for (let x = x0; x < x1; x += 1) {
      if (isPassable(project, map, x, y)) return { x, y };
    }
  }
  return { x: originX, y: originY };
}

const CUTSCENE_TRIGGER_TAG = "cutscene-trigger";

interface CutsceneAreaInput {
  readonly x: number;
  readonly y: number;
  readonly w: number;
  readonly h: number;
  readonly name?: string;
}

function parseCutsceneArea(raw: unknown, map: GameMap): CutsceneAreaInput | undefined {
  if (!raw || typeof raw !== "object" || Array.isArray(raw)) return undefined;
  const obj = raw as Record<string, unknown>;
  const rx = Number(obj.x);
  const ry = Number(obj.y);
  const rw = Number(obj.w);
  const rh = Number(obj.h);
  if (!Number.isFinite(rx) || !Number.isFinite(ry) || !Number.isFinite(rw) || !Number.isFinite(rh)) {
    throw new ToolError("area 에는 정수 x, y, w, h 가 모두 필요합니다.", { code: "cutscene-area", mapId: map.id });
  }
  const ix = Math.trunc(rx);
  const iy = Math.trunc(ry);
  const iw = Math.trunc(rw);
  const ih = Math.trunc(rh);
  if (iw < 1 || ih < 1) {
    throw new ToolError(`area 의 w, h 는 1 이상이어야 합니다: w=${iw}, h=${ih}`, { code: "cutscene-area", mapId: map.id });
  }
  if (ix >= map.width || iy >= map.height || ix + iw <= 0 || iy + ih <= 0) {
    throw new ToolError(`컷신 구역이 맵(${map.width}×${map.height}) 범위 밖입니다: (${ix},${iy} ${iw}×${ih})`, { code: "cutscene-out-of-bounds", mapId: map.id });
  }
  const x1 = Math.max(0, ix);
  const y1 = Math.max(0, iy);
  const x2 = Math.min(map.width - 1, ix + iw - 1);
  const y2 = Math.min(map.height - 1, iy + ih - 1);
  const name = typeof obj.name === "string" && obj.name.trim() ? obj.name.trim() : undefined;
  return { x: x1, y: y1, w: x2 - x1 + 1, h: y2 - y1 + 1, ...(name ? { name } : {}) };
}

function locationHasPassableCell(project: Project, map: GameMap, loc: { readonly x: number; readonly y: number; readonly w: number; readonly h: number }): boolean {
  for (let y = Math.max(0, loc.y); y < Math.min(map.height, loc.y + loc.h); y += 1) {
    for (let x = Math.max(0, loc.x); x < Math.min(map.width, loc.x + loc.w); x += 1) {
      if (isPassable(project, map, x, y)) return true;
    }
  }
  return false;
}

function locationReferencedOutsideEventTrigger(project: Project, map: GameMap, locationId: string, exceptEventId: string): boolean {
  for (const ref of collectMapLocationReferences(project)) {
    if (ref.locationId !== locationId) continue;
    const site = ref.site;
    if (site.mapId !== map.id) continue;
    if (site.kind === "trigger" && site.eventId === exceptEventId) continue;
    return true;
  }
  return false;
}

function resolveCutsceneTrigger(
  project: Project,
  map: GameMap,
  args: Record<string, unknown>,
  existing: GameEvent | undefined,
  mode: "replace" | "append",
  eventId: string,
): { readonly trigger: Trigger; readonly location?: MapNamedLocation; readonly locationCreated?: boolean } {
  const rawTrigger = args.trigger;
  const rawLocId = typeof args.locationId === "string" && args.locationId.trim() ? args.locationId.trim() : undefined;
  const area = parseCutsceneArea(args.area, map);

  const ensurePassableLocation = (loc: MapNamedLocation): void => {
    if (!locationHasPassableCell(project, map, loc)) {
      throw new ToolError(
        `컷신 구역 '${loc.name}'(${loc.x},${loc.y} ${loc.w}×${loc.h})에 통행 가능한 칸이 하나도 없어 발동할 수 없습니다 — 길·바닥이 포함된 영역으로 지정하세요.`,
        { code: "cutscene-impassable", mapId: map.id },
      );
    }
  };

  // 객체 형태 { kind: "locationTransition", locationId, transition } 도 수용한다.
  if (rawTrigger && typeof rawTrigger === "object" && !Array.isArray(rawTrigger)) {
    const tObj = rawTrigger as Record<string, unknown>;
    if (tObj.kind === "locationTransition") {
      const id = typeof tObj.locationId === "string" && tObj.locationId.trim() ? tObj.locationId.trim() : rawLocId;
      const transition = tObj.transition === "leave" ? "leave" : "enter";
      if (!id) throw new ToolError("locationTransition 트리거에는 locationId 가 필요합니다.", { code: "cutscene-trigger", mapId: map.id });
      const loc = resolveLocation(map, id);
      if (!loc) {
        const known = mapLocations(map).map((l) => `${l.name}(${l.id})`).join(", ") || "(없음)";
        throw new ToolError(`컷신 구역 '${id}' 을(를) 찾을 수 없습니다. 이 맵의 로케이션: ${known}`, { code: "location-not-found", mapId: map.id });
      }
      ensurePassableLocation(loc);
      return { trigger: { kind: "locationTransition", locationId: loc.id, transition }, location: loc };
    }
  }

  const wantsLocation =
    rawTrigger === "locationEnter"
    || rawTrigger === "locationLeave"
    || (rawTrigger === undefined && (rawLocId !== undefined || area !== undefined));

  if (!wantsLocation) {
    return { trigger: triggerFromArg(rawTrigger) };
  }

  const transition: "enter" | "leave" = rawTrigger === "locationLeave" ? "leave" : "enter";
  if (rawLocId) {
    const loc = resolveLocation(map, rawLocId);
    if (!loc) {
      const known = mapLocations(map).map((l) => `${l.name}(${l.id})`).join(", ") || "(없음)";
      throw new ToolError(`컷신 구역 '${rawLocId}' 을(를) 찾을 수 없습니다. 이 맵의 로케이션: ${known}`, { code: "location-not-found", mapId: map.id });
    }
    ensurePassableLocation(loc);
    return { trigger: { kind: "locationTransition", locationId: loc.id, transition }, location: loc };
  }
  if (!area) {
    throw new ToolError("trigger가 locationEnter/locationLeave일 때는 locationId 또는 area({x,y,w,h})가 필요합니다.", { code: "cutscene-trigger", mapId: map.id });
  }
  if (!locationHasPassableCell(project, map, area)) {
    throw new ToolError(
      `컷신 구역 (${area.x},${area.y} ${area.w}×${area.h})에 통행 가능한 칸이 하나도 없어 발동할 수 없습니다 — 길·바닥이 포함된 영역으로 지정하세요.`,
      { code: "cutscene-impassable", mapId: map.id },
    );
  }

  // 기존 컷신 이벤트를 교체할 때 이전 자동 생성 트리거 구역을 이 이벤트만 단독 참조 중이면 제자리 갱신한다.
  if (existing && mode !== "append") {
    const prevPage = (existing.pages ?? []).find((p) => p.name === "컷신");
    if (prevPage?.trigger?.kind === "locationTransition") {
      const prevLoc = findLocationById(map, prevPage.trigger.locationId);
      if (prevLoc && (prevLoc.tags ?? []).includes(CUTSCENE_TRIGGER_TAG) && !locationReferencedOutsideEventTrigger(project, map, prevLoc.id, eventId)) {
        const resized = resizeMapLocation(map, prevLoc.id, { x: area.x, y: area.y, w: area.w, h: area.h });
        if (resized.ok) {
          if (area.name && area.name !== prevLoc.name) renameMapLocation(map, prevLoc.id, area.name);
          const updated = findLocationById(map, prevLoc.id) ?? resized.location;
          return { trigger: { kind: "locationTransition", locationId: updated.id, transition }, location: updated };
        }
      }
    }
  }

  // 같은 사각형의 기존 컷신 트리거 구역이 있고 다른 참조(타 이벤트 트리거·조건·인카운터)가 없는 경우에만 재사용한다(공유 변조 방지).
  const sameRect = mapLocations(map).find(
    (l) => (l.tags ?? []).includes(CUTSCENE_TRIGGER_TAG)
      && l.x === area.x && l.y === area.y && l.w === area.w && l.h === area.h
      && !locationReferencedOutsideEventTrigger(project, map, l.id, eventId),
  );
  if (sameRect) {
    return { trigger: { kind: "locationTransition", locationId: sameRect.id, transition }, location: sameRect };
  }

  const created = addMapLocation(map, {
    name: area.name ?? `컷신 구역 (${eventId})`,
    x: area.x,
    y: area.y,
    w: area.w,
    h: area.h,
    tags: [CUTSCENE_TRIGGER_TAG],
  });
  if (!created.ok) throw new ToolError(`컷신 구역 생성 실패: ${created.error}`, { code: "cutscene-area", mapId: map.id });
  return { trigger: { kind: "locationTransition", locationId: created.location.id, transition }, location: created.location, locationCreated: true };
}

function locationAnchorPoint(project: Project, map: GameMap, location: MapNamedLocation, ignoreEventId?: string): Point {
  const cx = location.x + Math.floor(location.w / 2);
  const cy = location.y + Math.floor(location.h / 2);
  const occupied = new Set(map.events.filter((e) => e.id !== ignoreEventId).map((e) => `${e.x},${e.y}`));
  const isFree = (x: number, y: number) => inMapBounds(map, x, y) && isPassable(project, map, x, y) && !occupied.has(`${x},${y}`);
  if (isFree(cx, cy)) return { x: cx, y: cy };
  let bestFree: Point | undefined;
  let bestFreeDist = Infinity;
  let bestPassable: Point | undefined;
  let bestPassableDist = Infinity;
  for (let y = location.y; y < location.y + location.h; y += 1) {
    for (let x = location.x; x < location.x + location.w; x += 1) {
      if (!inMapBounds(map, x, y) || !isPassable(project, map, x, y)) continue;
      const d = Math.abs(x - cx) + Math.abs(y - cy);
      if (!occupied.has(`${x},${y}`) && d < bestFreeDist) { bestFreeDist = d; bestFree = { x, y }; }
      if (d < bestPassableDist) { bestPassableDist = d; bestPassable = { x, y }; }
    }
  }
  return bestFree ?? bestPassable ?? { x: cx, y: cy };
}

function triggerFromArg(value: unknown): Trigger {
  switch (value) {
    case "auto":
      return { kind: "auto" };
    case "parallel":
      return { kind: "parallel" };
    case "playerTouch":
      return { kind: "playerTouch" };
    case "touch":
      return { kind: "touch" };
    case "action":
    case undefined:
    case null:
      return { kind: "action" };
    default:
      throw new ToolError("trigger는 action, auto, parallel, playerTouch, touch, locationEnter, locationLeave 중 하나여야 합니다.", { code: "cutscene-trigger" });
  }
}

function cutsceneEventPosition(project: Project, map: GameMap, args: Record<string, unknown>, location?: MapNamedLocation, ignoreEventId?: string): Point {
  const areaObj = args.area && typeof args.area === "object" && !Array.isArray(args.area) ? (args.area as Record<string, unknown>) : undefined;
  // jsonSchema.flattenCoordinateWrapper 가 선언된 area.{x,y} 를 비어 있는 최상위 args.{x,y} 로 자동 복사한다.
  // 그 경우 호출자가 호스트 칸을 따로 찍은 것이 아니므로 구역 안의 빈 통행 가능 칸(locationAnchorPoint)을 고른다.
  const liftedFromArea = Boolean(
    location
    && areaObj
    && typeof args.x === "number"
    && typeof args.y === "number"
    && args.x === Number(areaObj.x)
    && args.y === Number(areaObj.y),
  );
  if (location && (liftedFromArea || (typeof args.x !== "number" && typeof args.y !== "number"))) {
    return locationAnchorPoint(project, map, location, ignoreEventId);
  }
  const x = typeof args.x === "number" ? args.x : map.id === project.startMapId ? project.startPos.x : 0;
  const y = typeof args.y === "number" ? args.y : map.id === project.startMapId ? project.startPos.y : 0;
  if (!inMapBounds(map, x, y)) throw new ToolError(`컷신 이벤트 위치가 맵 밖입니다: (${x}, ${y})`, { code: "cutscene-out-of-bounds", mapId: map.id, x, y });
  return { x, y };
}

function cutscenePage(
  pageId: string,
  name: string,
  trigger: Trigger,
  commands: Command[],
  conditions: EventPage["conditions"] = []
): EventPage {
  return {
    id: pageId,
    name,
    conditions,
    graphic: { transparent: true },
    trigger,
    priority: "below",
    overlapForbidden: false,
    animationType: "fixedGraphic",
    movement: PASSIVE,
    commands,
  };
}

function resolveCutsceneMusicResources(project: Project, beats: readonly CutsceneBeat[], warnings: string[]): CutsceneBeat[] {
  const resourceIds = collectResourceIds(project);
  const visit = (items: readonly CutsceneBeat[], path: string): CutsceneBeat[] => items.map((beat, index) => {
    const beatPath = `${path}[${index}]`;
    if (beat.kind === "parallel") return { ...beat, beats: visit(beat.beats, `${beatPath}.beats`) };
    if (beat.kind !== "music" || beat.action === "fade" || beat.action === "stop" || !beat.resourceId) return beat;
    if (resourceIds.has(beat.resourceId)) return beat;
    const kind = beat.action === "bgm" ? "bgm" : "se";
    const match = searchResources(kind, beat.resourceId)
      .map((result) => ({ result, resourceId: [result.id, result.id.replace(/^(?:bgm|se):/, "")].find((id) => resourceIds.has(id)) }))
      .find((candidate) => candidate.resourceId !== undefined);
    if (!match?.resourceId) return beat;
    warnings.push(`컷신 리소스 자동 해석: ${beatPath}.resourceId "${beat.resourceId}" → "${match.resourceId}" (${match.result.label})`);
    return { ...beat, resourceId: match.resourceId };
  });
  return visit(beats, "beats");
}

const DIR_DELTA: Readonly<Record<string, { readonly dx: number; readonly dy: number }>> = {
  up: { dx: 0, dy: -1 }, down: { dx: 0, dy: 1 }, left: { dx: -1, dy: 0 }, right: { dx: 1, dy: 0 },
};

/**
 * moveActor 경로를 맵 위에서 따라가 막히는 칸을 짚는다. 런타임은 막힌 이동에서 최대 30초를 기다린 뒤 넘어가므로
 * 벽으로 걷는 컷신은 「멈춘 것처럼」 보인다. 이벤트 대상만 본다(주인공의 컷신 시작 칸은 진입 경로마다 달라 모른다).
 */
/**
 * moveActor 대상은 이벤트 id 여야 하는데, NPC id 는 `ev_npc_<uuid>` 처럼 불투명하고 say 비트는 이름을 쓴다.
 * 모델이 이름(노을)으로 적으면 검증이 거절하고, 모델은 이동 비트를 빼 버렸다 — 컷신 속 두 사람이 걷지 않았다
 * (2026-09-24 회상 스토리 도그푸딩). 같은 맵에서 이름·characterId 가 하나로 맞으면 id 로 바꾼다.
 */
function resolveCutsceneActorTargets(map: GameMap, beats: readonly CutsceneBeat[], warnings: string[]): CutsceneBeat[] {
  const ids = new Set(map.events.map((event) => event.id));
  const resolve = (items: readonly CutsceneBeat[]): CutsceneBeat[] => items.map((beat): CutsceneBeat => {
    if (beat.kind === "parallel") return { ...beat, beats: resolve(beat.beats) };
    // 연출 비트(파티클·모습·감정)도 인물 이름을 받는다 — 같은 규칙으로 이벤트 id 로 옮긴다.
    if (beat.kind === "particles" || beat.kind === "look" || beat.kind === "emote") {
      const named = (beat.eventId ?? beat.target ?? "").trim();
      if (!named || named === "player" || named === "this-event" || ids.has(named)) return beat;
      const found = map.events.filter((event) => event.name?.trim() === named || event.characterId === named);
      if (found.length !== 1) return beat;
      warnings.push(`컷신 ${beat.kind} 대상 '${named}' 를 같은 맵의 이벤트 id '${found[0]!.id}' 로 바꿨습니다.`);
      return { ...beat, target: found[0]!.id, eventId: undefined };
    }
    // 인물 연출 비트(다가가기·서로 보기·쪽으로 돌기·대사의 actor/to)도 이름을 받는다.
    const byName = (ref: string | undefined, field: string): string | undefined => {
      const named = (ref ?? "").trim();
      if (!named || ["player", "@player", "this-event", "@this"].includes(named) || ids.has(named)) return ref;
      const found = map.events.filter((event) => event.name?.trim() === named || event.characterId === named);
      if (found.length !== 1) return ref;
      warnings.push(`컷신 ${beat.kind}.${field} '${named}' 를 같은 맵의 이벤트 id '${found[0]!.id}' 로 바꿨습니다.`);
      return found[0]!.id;
    };
    if (beat.kind === "approach" || beat.kind === "faceToward") return { ...beat, actor: byName(beat.actor, "actor") ?? beat.actor, target: byName(beat.target, "target") };
    if (beat.kind === "faceEachOther") return { ...beat, a: byName(beat.a, "a") ?? beat.a, b: byName(beat.b, "b") ?? beat.b };
    if (beat.kind === "exitVia" || beat.kind === "enterVia") return { ...beat, actor: byName(beat.actor, "actor") ?? beat.actor, door: byName(beat.door, "door") };
    if (beat.kind === "say" && (beat.actor || beat.to)) return { ...beat, actor: byName(beat.actor, "actor"), to: byName(beat.to, "to") };
    if (beat.kind !== "moveActor") return beat;
    const raw = (beat.target ?? beat.eventId ?? beat.actor ?? "player").trim();
    if (raw === "player" || raw === "this-event" || ids.has(raw)) return beat;
    const matches = map.events.filter((event) => event.name?.trim() === raw || event.characterId === raw);
    if (matches.length !== 1) return beat;
    const id = matches[0]!.id;
    warnings.push(`컷신 moveActor 대상 '${raw}' 를 같은 맵의 이벤트 id '${id}' 로 바꿨습니다(대상 칸은 이벤트 id).`);
    return { ...beat, target: id, eventId: undefined, actor: undefined };
  });
  const resolved = resolve(beats);
  const speakers = new Set<string>();
  let moves = 0;
  const scan = (items: readonly CutsceneBeat[]): void => items.forEach((beat) => {
    if (beat.kind === "parallel") scan(beat.beats);
    else if (beat.kind === "moveActor" || beat.kind === "approach" || beat.kind === "faceToward" || beat.kind === "faceEachOther" || beat.kind === "exitVia" || beat.kind === "enterVia") moves += 1;
    else if (beat.kind === "say" && typeof beat.speaker === "string") speakers.add(beat.speaker.trim());
  });
  scan(resolved);
  const onMap = [...speakers].filter((name) => name && map.events.some((event) => event.name?.trim() === name));
  if (moves === 0 && onMap.length >= 2) {
    warnings.push(`컷신에 맵 위 인물 ${onMap.join("·")} 이 말하지만 moveActor 비트가 하나도 없어 아무도 움직이지 않습니다 — 말 걸기 전에 approach{actor,target}(곁으로 걸어가 바라봄)·faceEachOther{a,b} 를 넣으세요(걸음을 손으로 늘어놓지 말 것).`);
  }
  return resolved;
}

/**
 * 컷신 say.face 를 화자의 걷기 그림과 대조한다. 화자가 이 맵 이벤트 이름이거나 배우 이름과 **정확히 하나** 맞을 때만
 * 판단한다 — 화자를 못 찾으면(나레이션·맵 밖 인물) 얼굴을 건드리지 않는다. 규칙은 reconcileFaceWithCharset.
 */
function reconcileCutsceneSayFaces(project: Project, map: GameMap, beats: readonly CutsceneBeat[], warnings: string[]): CutsceneBeat[] {
  const partySet = new Set(project.session?.partyActorIds ?? []);
  const lookOf = (speaker: string): { readonly id: string; readonly index: number } | undefined => {
    const events = map.events.filter((event) => event.name?.trim() === speaker || event.pages?.[0]?.name?.trim() === speaker);
    const actors = project.database.actors.filter((actor) => actor.name.trim() === speaker);
    if (events.length + actors.length !== 1) return undefined;
    const actor = actors[0];
    if (actor) return actor.characterResourceId ? { id: actor.characterResourceId, index: actor.characterIndex ?? 0 } : undefined;
    const graphic = events[0]!.pages?.find((page) => page.graphic && !page.graphic.transparent)?.graphic;
    if (!graphic?.sprite?.id || graphic.sprite.type !== "bundled") return undefined;
    return { id: graphic.sprite.id, index: decodeCharsetFrameIndex(graphic.pattern ?? 0).characterIndex };
  };
  const autoFaceFor = (speaker: string): { readonly resourceId: string } | undefined => {
    const actors = project.database.actors.filter((actor) => actor.name.trim() === speaker);
    const partyMatch = actors.find((actor) => partySet.has(actor.id));
    const actor = partyMatch ?? (actors.length === 1 ? actors[0] : undefined);
    if (actor) {
      const candidate = actor.faceResourceId ?? defaultActorFaceResourceId(actor);
      if (candidate) {
        const checked = actor.characterResourceId
          ? reconcileFaceWithCharset(candidate, actor.characterResourceId, actor.characterIndex ?? 0).faceResourceId
          : candidate;
        if (checked) return { resourceId: checked };
      }
    }
    const events = map.events.filter((event) => event.name?.trim() === speaker || event.pages?.[0]?.name?.trim() === speaker);
    if (events.length === 1) {
      const graphic = events[0]!.pages?.find((page) => page.graphic && !page.graphic.transparent)?.graphic;
      if (graphic?.sprite?.id && graphic.sprite.type === "bundled") {
        const mapped = reviewedFaceIdForCharset(graphic.sprite.id, decodeCharsetFrameIndex(graphic.pattern ?? 0).characterIndex);
        if (mapped) return { resourceId: mapped };
      }
    }
    return undefined;
  };
  const fix = (items: readonly CutsceneBeat[]): CutsceneBeat[] => items.map((beat): CutsceneBeat => {
    if (beat.kind === "parallel") return { ...beat, beats: fix(beat.beats) };
    if (beat.kind !== "say" || !beat.speaker?.trim()) return beat;
    const speaker = beat.speaker.trim();
    if (beat.face === undefined) {
      const resolved = autoFaceFor(speaker);
      return resolved ? { ...beat, face: resolved } : beat;
    }
    if (typeof beat.face?.resourceId !== "string") return beat;
    const look = lookOf(speaker);
    if (!look) return beat;
    const reconciled = reconcileFaceWithCharset(beat.face.resourceId, look.id, look.index);
    if (reconciled.warning) warnings.push(`컷신 화자 '${speaker}': ${reconciled.warning}`);
    if (reconciled.faceResourceId === beat.face.resourceId) return beat;
    const { face: _face, ...rest } = beat;
    return reconciled.faceResourceId === null ? rest : { ...beat, face: { ...beat.face, resourceId: reconciled.faceResourceId } };
  });
  return fix(beats);
}

function cutsceneMoveWarnings(project: Project, map: GameMap, beats: readonly CutsceneBeat[]): string[] {
  const warnings: string[] = [];
  const positions = new Map<string, { x: number; y: number }>();
  const walk = (items: readonly CutsceneBeat[], path: string): void => items.forEach((beat, index) => {
    const beatPath = `${path}[${index}]`;
    if (beat.kind === "parallel") { walk(beat.beats, `${beatPath}.beats`); return; }
    if (beat.kind !== "moveActor") return;
    const target = beat.target ?? beat.eventId ?? beat.actor ?? "player";
    if (target === "player" || target === "this-event") return;
    const event = map.events.find((entry) => entry.id === target);
    if (!event) return;
    const at = positions.get(target) ?? { x: event.x, y: event.y };
    let through = false;
    for (const move of beat.route?.moves ?? beat.moves ?? []) {
      if (move.kind === "setThrough") through = move.enabled;
      if (move.kind !== "move") continue;
      const delta = DIR_DELTA[move.dir];
      if (!delta) continue;
      const next = { x: at.x + delta.dx, y: at.y + delta.dy };
      if (!through && !canMove(project, map, at.x, at.y, next.x, next.y)) {
        warnings.push(`컷신 이동 막힘: ${beatPath} '${target}' 이 (${at.x},${at.y})→(${next.x},${next.y}) 로 못 간다(벽·물·맵 밖) — 런타임은 최대 30초 멈춘다. 경로를 통행 가능한 칸으로 고치세요.`);
        break;
      }
      at.x = next.x;
      at.y = next.y;
    }
    positions.set(target, at);
  });
  walk(beats, "beats");
  return warnings;
}

/**
 * 생성한 소품·캐릭터셋 조각·몬스터 도트 그림을 picture move 로 손수 움직이는 컷신은 거부한다 — 좌표를 모델이 어림하면
 * 닿지 않거나 어긋난다(2026-10-02 트럭 시험). 같은 일을 script_cutscene_staged 가 그림 크기로 계산해 준다.
 * 배경·정지 컷·페이드 같은 일반 picture 사용은 막지 않는다. staged/impact 도구는 내부 호출이라 _composedByStageTool 로 통과한다.
 */
const HAND_MOVED_ACTOR_PICTURE = /^(cutscene_sprite_|cutscene_char_|scarloxy-monster-|.*-monster-)/u;
function rejectHandMovedActorPictures(rawBeats: unknown): void {
  const resourceOf = new Map<string, string>();
  const offenders = new Set<string>();
  const visit = (beats: unknown): void => {
    if (!Array.isArray(beats)) return;
    for (const beat of beats) {
      if (!beat || typeof beat !== "object") continue;
      const b = beat as Record<string, unknown>;
      if (b.kind === "parallel") { visit(b.beats); continue; }
      if (b.kind !== "picture") continue;
      const id = String(b.pictureId ?? b.id ?? "");
      if (typeof b.resourceId === "string") resourceOf.set(id, b.resourceId);
      const resource = resourceOf.get(id);
      if ((b.action === "move" || b.action === "show" || (b.action === undefined && typeof b.resourceId === "string")) && resource && HAND_MOVED_ACTOR_PICTURE.test(resource)) offenders.add(resource);
    }
  };
  visit(rawBeats);
  if (offenders.size > 0) {
    throw new ToolError(
      `그림 ${[...offenders].join(", ")} 를 picture show·move 로 손수 세우고 움직이는 컷신은 만들지 않습니다 — 좌표·크기를 어림하면 화면을 덮거나 닿지 않고, 지우는 것도 빠뜨립니다. `
      + "script_cutscene_staged 로 다시 만드세요: actors 에 이 그림을 배우(resourceId)로 넣고, steps 에 enter/move/exit/fling/expect touching 으로 관계를 선언하면 도구가 좌표를 계산합니다(find_tools 로 script_cutscene_staged 를 찾으세요).",
      { code: "use-staged-cutscene" },
    );
  }
}

/**
 * 맵 NPC(차셋) 몬스터가 다가와 공격 애니메이션을 쏘는 컷신 — 차셋 시트에는 몬스터 그림이 없어 사람·동물 그림이 몬스터 행세를 한다
 * (2026-10-02 조수 시험: 엠버킷이 사람 그림으로 나옴). 몬스터는 staged 의 그림 배우(list_monster_resources 소재)로 세운다.
 * 단, 사람 NPC 2명이 서로 다투는 연출(인간 이름·clash 비트)은 오탐 차단하지 않는다.
 */
const MONSTER_MOVER_HINT = /(?:(?<![a-z])(?:monster|beast|dragon|slime|goblin|orc|demon|boss|wolf|emberkit|atrox)(?![a-z])|괴수|몬스터|마물|마수|드래곤|슬라임|고블린|오크|마왕|보스|엠버킷|늑대|괴물)/iu;
function rejectCharsetMonsterAttack(rawBeats: unknown): void {
  let movesMonsterActor = false;
  let animates = false;
  const visit = (beats: unknown): void => {
    if (!Array.isArray(beats)) return;
    for (const beat of beats) {
      if (!beat || typeof beat !== "object") continue;
      const b = beat as Record<string, unknown>;
      if (b.kind === "parallel") { visit(b.beats); continue; }
      if (b.kind === "animation") animates = true;
      const mover = b.target ?? b.eventId ?? b.actorId ?? b.actor;
      if (b.kind === "moveActor" && typeof mover === "string" && MONSTER_MOVER_HINT.test(mover)) {
        movesMonsterActor = true;
      }
    }
  };
  visit(rawBeats);
  if (movesMonsterActor && animates) {
    throw new ToolError(
      "몬스터를 차셋 NPC 로 움직여 공격 애니메이션을 쏘는 컷신은 script_cutscene 으로 만들지 않습니다 — 차셋 시트에는 몬스터 그림이 없어 사람 그림이 몬스터 행세를 합니다. "
      + "script_cutscene_staged 로 만드세요: actors 에 {name:'몬스터', resourceId:<list_monster_resources 의 scarloxy-monster-… 소재>}, 주인공은 {ghost:true, tile:{x,y}}, "
      + "steps 에 enter/move → turn(주인공 방향 확인) → animate(animationId:'anim_…', actor:'주인공')·se·shake 를 선언하세요.",
      { code: "use-staged-cutscene" },
    );
  }
}

const scriptCutscene: ToolDefinition = {
  name: "script_cutscene",
  description:
    "한 장면 컷신을 beat 타임라인으로 작성해 이벤트 페이지로 추가한다. 대사·카메라·진행(스위치·맵 이동·엔딩) 중심 컷신의 정본. 그림이나 주인공·NPC·몬스터가 화면을 걷고 달리고 부딪히고 공격하는 «움직임 연출»(트럭에 치임, 몬스터 등장·공격, 둘러보기)은 좌표를 손으로 짜지 말고 script_cutscene_staged 로 만든다. 투더문식 회상/엔딩 프리셋은 script_cutscene_preset." +
    "**플레이어 조작(이동·조사·공격·메뉴)을 잠그고 시청만 하게 만드는 장면 전용 도구다** — " +
    "회상/플래시백, 오프닝, 엔딩, 시네마틱, '플레이어가 아무것도 못 하는 장면' 요청은 모두 이 툴이다. " +
    "잠금/해제와 스킵 라벨은 컴파일러가 자동으로 감싸므로 upsert_event 로 수동 조립하지 말 것. beat 종류: " +
    "say{speaker,face,text|lines,actor?,to?,calling?,autoFace?}(말하는 인물은 듣는 인물 쪽으로 저절로 돈다 — to 생략 시 주인공, 멀리서 부르면 calling:true, 끄려면 autoFace:false), approach{actor:'player'|eventId|이름,target:'player'|eventId|이름 또는 x,y,distance?(기본 1),wait}(대상 곁 빈 칸까지 길을 찾아 걸어가 대상을 본다 — 말 걸기 전에 이것을 쓴다. 걸음을 손으로 늘어놓지 말 것), faceEachOther{a,b}(둘이 마주 본다), faceToward{actor,target|x,y}, exitVia{actor,door?|x,y,wait}(NPC 가 문·출구 칸 위로 걸어 들어가 문 소리와 함께 사라진다 — 떠나는 인물은 이것으로 내보내고 그 뒤에 지우거나 «떠남» 스위치. 문 한 칸 앞에서 지우지 말 것. door 생략 = 가장 가까운 문), enterVia{actor,door?|x,y,dir?,wait}(문 칸에 나타나 한 걸음 들어선다), moveActor{target:'player'|eventId,moves:[{kind:'move',dir:'up'},{kind:'turn',dir:'left'}],wait}(정해진 칸 수만큼 걷기·퇴장 같은 자유 이동만), " +
    "camera{mode:'pan|follow|fixed|return',target|x,y,durationMs,wait,zoom}, " +
    "picture{action:'show|move|erase',pictureId,resourceId,x,y,scale,opacity,durationMs,easing,blendMode,wait}(easing:'easeOut' 이면 멈출 때 부드럽다, blendMode:'add' 면 빛기둥·유령처럼 밝게 겹친다), music{action:'bgm|se|bgs|fade|stop',resourceId}(bgs=음악 밑에 깔리는 반복 환경음), fade{direction:'in|out',durationMs,wait}, tint{color|value(sepia·#rrggbb·'r,g,b,알파'),durationMs,wait}, background{flowPercent,imageId?,durationMs,wait}(먼 배경 흐름 — 회상 진입에 flowPercent:0 으로 구름이 서서히 멈춘다. 배경 자체는 set_map_properties.background.preset), distort{effect:'wave|mosaic|rotate|clear',amount?,durationMs,wait}(화면 그림 자체를 비튼다 — 수중·꿈은 wave, 장면 전환은 mosaic(전환에만 — 켠 채 대사를 잇지 말고 곧 clear), 시간 왜곡은 rotate. 컷신 뒤에도 남으니 끝낼 때 clear), flash{color,durationMs}, shake{intensity:1|3|6|10,durationMs,axis:'both|horizontal|vertical'}(지진·쿵은 vertical, 부딪힘은 horizontal), " +
    "letterbox{show,size?,durationMs}(영화식 위아래 검은 띠 — 중요한 장면 시작에 넣는다. 컷신 끝에 자동으로 걷힘, 남기려면 keep:true), " +
    "freeze{show?,style?:'warm|mono|sepia|cool|none',durationMs?}(만화식 정지 화면 — 부딪힘·첫 만남·결정적 순간에 지금 화면을 하얗게 번쩍 멈춘 한 장으로 세운다. 대사는 그 위에. 컷신 끝에 자동으로 풀림, show:false 로 직접 풀기), " +
    "particles{preset:'sparkle|magic|heal|fire|smoke|dust|explosion|splash|paper|petals',target:'player'|이벤트 id|생략+x,y,durationMs,sizePercent?(25~400, 1배 화면에서 작게 보이는 부딪힘·폭발은 200 안팎),wait}(한 인물·한 칸에서 터지는 효과 — 보물=sparkle, 주문=magic, 회복=heal, 사라짐=smoke, 착지=dust, 폭발=explosion, 부딪혀 서류가 흩날림=paper, 벚꽃 꽃잎=petals), " +
    "look{target,pose:'normal|fallen|fallenLeft|crouch|float|slash|guard|hurt|push',tint:'red|blue|green|yellow|purple|gray|black|white|none|#rrggbb',tintFill,flip,angle,afterimage,alpha,offsetX,offsetY,shiver,squash,reset}(인물 모습 — 기절·잠=fallen, 숨기·무릎=crouch, 유령=float+alpha 0.6, 공격·가드·피격·밀침=slash/guard/hurt/push(Actor1은 실제 포즈 시트 자동 적용), 독=tint green, 실루엣=tint black+tintFill, 빠른 이동 잔상=afterimage. 컷신 뒤에도 남으니 되돌릴 땐 {reset:true}), " +
    "clash{a,b,rounds?:1~4,style?:'duel|brawl|shove|cross',pace?:'slow|normal|fast',mood?:'comic|serious|heavy|desperate',finisher?:'none|knockback|kneelA|kneelB|fallA|fallB',dir?,se?,animationId?}(두 인물이 맵 위에서 직접 다투거나 결투하는 연출 — 포즈 없는 일반 NPC도 서브타일 돌진·반동·스쿼시로, Actor1은 자동 전투 포즈로 연출), " +
    "emote{target,emote:'exclamation|question|heart|heartBroken|smile|music|sweat|anger|ellipsis|sleep|sparkle|idea',durationMs,wait}(머리 위 감정 말풍선 — 놀람=exclamation), weather{weather:'none|rain|storm|snow|fog',intensity:0~1,durationMs}, " +
    "wait{ms}, parallel{beats}(동시에 — 예: 폭발 particles 와 shake 와 flash 를 한 번에), label, jump. 연출 조합 레시피는 read_directing_guide. " +
    "진행 비트 switch{switchId|key,value} · transfer{mapId,x,y,facing,fade} · ending{endingId} — 기억/장면 진입·다음 장면으로 넘어가는 문·엔딩 컷신도 이 툴 하나로 쓴다(Esc 건너뛰기로도 스위치·이동·엔딩은 빠지지 않는다). " +
    "맵에 들어오면 한 번 재생: trigger:'auto', once:true. 조건이 모이면 재생(메멘토 3개 등): trigger:'auto', requiresSwitches:[…], once:true. " +
    "특정 영역에 접근 시 재생(가장 보편적): trigger:'locationEnter' + locationId(기존 로케이션 ID·이름) 또는 area:{x,y,w,h,name?}(구역 자동 생성, 기본 once:true). 넓은 길목·광장·방 입구는 단일 1칸 playerTouch 대신 영역 트리거를 쓴다. " +
    "예: {mapId:'map1',eventId:'ev_memory',trigger:'locationEnter',area:{x:6,y:5,w:4,h:3,name:'광장 진입'},skippable:true,beats:[{kind:'camera',mode:'pan',x:8,y:6,durationMs:600},{kind:'say',speaker:'나',text:'그날을 기억한다.'},{kind:'camera',mode:'return'}]}",
  mode: "write",
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string" },
      eventId: { type: "string", description: "기존 이벤트 id. 없으면 새 투명 이벤트를 생성합니다." },
      x: { type: "integer", description: "새 이벤트 생성 시 X. 생략 시 locationEnter/locationLeave는 구역 안 통행 가능 칸, 시작 맵은 시작 위치, 그 외는 0." },
      y: { type: "integer", description: "새 이벤트 생성 시 Y. 생략 시 locationEnter/locationLeave는 구역 안 통행 가능 칸, 시작 맵은 시작 위치, 그 외는 0." },
      trigger: { type: "string", enum: ["action", "auto", "parallel", "playerTouch", "touch", "locationEnter", "locationLeave"], description: "기본 action(locationId/area를 주면 locationEnter). 특정 영역 접근 시 재생은 locationEnter + locationId 또는 area. playerTouch/touch 는 단일 1칸 밟기 전용." },
      locationId: { type: "string", description: "trigger:'locationEnter'|'locationLeave'일 때 대상 명명 로케이션 ID 또는 이름(list_map_locations)." },
      area: {
        type: "object",
        description: "trigger:'locationEnter'|'locationLeave'일 때 새 구역을 한 번에 만든다({x,y,w,h,name?}). 맵 경계로 자동 보정.",
        properties: {
          x: { type: "integer" },
          y: { type: "integer" },
          w: { type: "integer", minimum: 1 },
          h: { type: "integer", minimum: 1 },
          name: { type: "string" },
        },
        required: ["x", "y", "w", "h"],
        additionalProperties: false,
      },
      beats: { type: "array", description: "CutsceneBeat[]", items: CUTSCENE_BEAT_SCHEMA },
      skippable: { type: "boolean", description: "true면 컷신 잠금 중 Esc 두 번으로 cutscene_end 라벨로 점프" },
      mode: { type: "string", enum: ["replace", "append"], description: "기본 replace. 같은 이벤트에서 이름 컷신 페이지를 교체한다. append는 페이지를 쌓는다." },
      once: { type: "boolean", description: "true면 셀프스위치 A가 꺼져 있을 때만 재생하고 끝나면 A를 켠다. locationEnter/locationLeave는 기본 true(반복하려면 false)." },
      requiresSwitches: {
        type: "array",
        items: { type: "string" },
        description: "이 전역 스위치가 모두 켜졌을 때만 페이지가 선다(예: 메멘토 3개를 다 모으면 자동 재생되는 문 열림 컷신). 없는 스위치 id 는 거부.",
      },
    },
    required: ["mapId", "beats"],
  },
  invalidArgsExample: {
    mapId: "map1",
    eventId: "ev_memory",
    trigger: "locationEnter",
    area: { x: 6, y: 5, w: 4, h: 3, name: "광장 진입" },
    skippable: true,
    beats: [
      { kind: "camera", mode: "pan", x: 8, y: 6, durationMs: 600, wait: true },
      { kind: "say", speaker: "나", text: "그날을 기억한다." },
      { kind: "camera", mode: "return", durationMs: 300 },
    ],
  },
  run(draft, args): ToolExecResult {
    const map = requireMap(draft, args.mapId as string);
    const eventId = typeof args.eventId === "string" && args.eventId.trim() ? args.eventId.trim() : genId("ev_cutscene");
    const existing = map.events.find((event) => event.id === eventId);
    const mode = args.mode === "append" ? "append" : "replace";
    const resolvedTrigger = resolveCutsceneTrigger(draft, map, args, existing, mode, eventId);
    const trigger = resolvedTrigger.trigger;
    const warnings: string[] = [];
    if (
      trigger.kind !== "locationTransition"
      && ((typeof args.locationId === "string" && args.locationId.trim().length > 0) || (args.area !== undefined && args.area !== null))
    ) {
      warnings.push(
        `trigger:'${String(args.trigger)}' 와 함께 전달된 area/locationId 는 적용되지 않습니다 — 구역 진입·이탈 발동을 원하면 trigger:'locationEnter' 또는 'locationLeave' 를 지정하세요.`,
      );
    }
    if (
      resolvedTrigger.location
      && trigger.kind === "locationTransition"
      && trigger.transition === "enter"
      && map.id === draft.startMapId
      && pointInLocation(resolvedTrigger.location, draft.startPos)
    ) {
      warnings.push(
        `컷신 진입 구역 '${resolvedTrigger.location.name}' 이(가) 플레이어 시작 위치 (${draft.startPos.x},${draft.startPos.y}) 를 포함합니다 — 새 게임 시작 시 즉시 발동하지 않고 구역 밖으로 나갔다 다시 들어와야 재생됩니다. 시작 즉시 재생하려면 trigger:'auto', 다가가서 재생하려면 구역을 시작 위치 밖으로 두세요.`,
      );
    }
    if (args._composedByStageTool !== true) { rejectHandMovedActorPictures(args.beats); rejectCharsetMonsterAttack(args.beats); }
    const aliased = canonicalizeSayBeatAliases(args.beats);
    if (aliased.moved > 0) warnings.push(SAY_BEAT_ALIAS_WARNING(aliased.moved));
    if (aliased.inferred > 0) warnings.push(BEAT_KIND_INFERRED_WARNING(aliased.inferred));
    const beats = reconcileCutsceneSayFaces(draft, map,
      resolveCutsceneActorTargets(map, resolveCutsceneMusicResources(draft, aliased.beats as CutsceneBeat[], warnings), warnings), warnings);
    const eventIds = new Set(map.events.map((event) => event.id));
    eventIds.add(eventId);
    const switchIds = new Set(draft.switches.map((entry) => entry.id));
    const requiresSwitches = Array.isArray(args.requiresSwitches)
      ? [...new Set(args.requiresSwitches.filter((id): id is string => typeof id === "string" && id.trim().length > 0).map((id) => id.trim()))]
      : [];
    const missingRequired = requiresSwitches.filter((id) => !switchIds.has(id));
    if (missingRequired.length > 0) {
      throw new ToolError(
        `requiresSwitches 에 없는 스위치: ${missingRequired.join(", ")} — get_database_records(collection:"switches") 로 실제 id 를 조회하세요.`,
        { code: "cutscene-validation", mapId: map.id },
      );
    }
    let commands: Command[];
    try {
      commands = compileCutscene(beats, {
        skippable: args.skippable === true,
        context: {
          eventIds,
          resourceIds: collectResourceIds(draft),
          mapIds: new Set(Object.keys(draft.maps)),
          switchIds,
          endingIds: new Set((draft.endings ?? []).map((ending) => ending.id)),
        },
      });
    } catch (cause) {
      if (cause instanceof CutsceneValidationError) {
        throw new ToolError(`컷신 검증 실패: ${cause.reasons.join(" / ")}`, { code: "cutscene-validation", mapId: map.id });
      }
      throw cause;
    }
    warnings.push(...cutsceneMoveWarnings(draft, map, beats));
    const once = args.once === true || (args.once !== false && trigger.kind === "locationTransition");
    if (once) {
      // 끝이 아니라 잠금 직후에 켠다 — 컷신이 다른 맵으로 옮기거나 엔딩으로 끝나면 끝줄까지 오지 않아 자동 재생이 되풀이된다.
      const beginIndex = commands.findIndex((command) => command.kind === "cutsceneControl");
      commands = [...commands.slice(0, beginIndex + 1), { kind: "setSelfSwitch", key: "A", value: true }, ...commands.slice(beginIndex + 1)];
    }
    const conditions: EventPageCondition[] = [
      ...requiresSwitches.map((switchId): EventPageCondition => ({ kind: "switch", switchId, value: true })),
      ...(once ? [{ kind: "selfSwitch", key: "A", value: false } satisfies EventPageCondition] : []),
    ];
    const page = cutscenePage(
      `${eventId}_cutscene_${(existing?.pages?.length ?? 0) + 1}`,
      "컷신",
      trigger,
      commands,
      conditions
    );
    const outcome = existing ? "modified" : "added";
    let event: GameEvent;
    if (existing) {
      if (isSteppableTrigger(trigger, page.priority)) {
        // 새 페이지가 밟혀야 하는데 기존 좌표가 물이면 페이지만 붙여 죽은 컷신을 만들므로, 이벤트 전체를 먼저 옮긴다.
        const placement = resolveEventPlacement(draft, map, existing.x, existing.y, {
          kind: "interaction",
          steppable: true,
          ignoreEventId: eventId,
          label: "컷신",
          code: "cutscene-impassable",
        });
        if (placement.adjusted) {
          warnings.push(placementAdjustedWarning("컷신", { x: existing.x, y: existing.y }, placement));
          existing.x = placement.x;
          existing.y = placement.y;
        }
      }
      const pages = existing.pages ?? [];
      existing.pages = mode === "append"
        ? [...pages, page]
        : [...pages.filter((entry) => entry.name !== "컷신"), page];
      // 최상위 event.trigger 에 이전 locationTransition 유령 참조가 남지 않게 첫 페이지 트리거와 동기화한다.
      existing.trigger = structuredClone(existing.pages[0]?.trigger ?? trigger);
      event = existing;
    } else {
      const pos = cutsceneEventPosition(draft, map, args, resolvedTrigger.location, eventId);
      const placement = resolveEventPlacement(draft, map, pos.x, pos.y, {
        kind: "interaction",
        steppable: isSteppableTrigger(trigger, page.priority),
        ignoreEventId: eventId,
        label: "컷신",
        code: "cutscene-impassable",
      });
      if (placement.adjusted) warnings.push(placementAdjustedWarning("컷신", pos, placement));
      event = { id: eventId, x: placement.x, y: placement.y, trigger, commands: [], pages: [page] };
      map.events.push(event);
    }
    assertEventShape(event);
    assertEventPartyActorReferences(draft, event);
    const unsupportedCommands = countLimitedRuntimeSupportCommandsForEvent(event);
    const locNote = resolvedTrigger.location
      ? ` · 구역 '${resolvedTrigger.location.name}'(${resolvedTrigger.location.x},${resolvedTrigger.location.y} ${resolvedTrigger.location.w}×${resolvedTrigger.location.h} ${trigger.kind === "locationTransition" && trigger.transition === "leave" ? "이탈" : "진입"})`
      : "";
    return {
      summary: `${map.name}에 컷신 '${eventId}' ${outcome === "added" ? "생성" : "페이지 추가"}${locNote} — beat ${beats.length}개, 명령 ${commands.length}개, 런타임 제한 커맨드 ${unsupportedCommands}건`,
      data: {
        eventId,
        pageId: page.id,
        commandCount: commands.length,
        unsupportedCommands,
        ...(resolvedTrigger.location ? { locationId: resolvedTrigger.location.id } : {}),
        ...(resolvedTrigger.locationCreated ? { locationCreated: true } : {}),
      },
      ...(warnings.length > 0 ? { warnings } : {}),
    };
  },
};

export { charsetGraphic };
// 스위치 등록 헬퍼는 중립 모듈(flagHelpers)로 이전. 호환을 위해 재수출.
export { ensureNamedSwitch };
/**
 * 기존 이벤트의 페이지 하나에서 지정한 칸만 바꾼다. upsert_event 의 pages 는 배열 전체 교체라, 그림 하나를 바꾸려 해도
 * 모델이 모든 페이지를 다시 써야 했고 그 사이 다른 페이지의 조건·애니메이션이 바뀌었다(2026-10-07 조수 기능 시험).
 * 검증·정규화는 upsert_event 를 그대로 거친다 — 바꾼 페이지만 다르고 나머지 페이지는 읽은 값 그대로 넘긴다.
 */
const patchEventPage: ToolDefinition = {
  name: "patch_event_page",
  description: "기존 이벤트의 페이지 하나에서 set 에 넣은 페이지 필드만 바꾼다(graphic·commands·conditions·trigger·movement·animationType·priority·name 등). 그 페이지의 나머지 칸, 다른 페이지, 이벤트 좌표는 그대로 둔다. commands 를 바꾸면 그 페이지의 명령 배열 전체가 바뀌므로 유지할 명령도 포함한다. 요청하지 않은 필드(대사의 speaker·얼굴, 명령의 다른 인자)는 원래 값 그대로 다시 적는다. 페이지를 추가·삭제·순서 변경할 때는 upsert_event 에 replacePages:true.",
  mode: "write",
  prepare: prepareScriptCompilerIfNeeded,
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string" },
      eventId: { type: "string" },
      pageIndex: { type: "integer", minimum: 0, description: "0부터. pageId 가 있으면 무시한다. 둘 다 없으면 0." },
      pageId: { type: "string" },
      set: { type: "object", description: "바꿀 페이지 필드만. 예: {graphic:{sprite:{type:'bundled',id:'…'},pattern:73,direction:'down'}}", additionalProperties: true },
      dropWrites: { type: "boolean" },
    },
    required: ["mapId", "eventId", "set"],
  },
  run(draft, args): ToolExecResult {
    const map = requireMap(draft, args.mapId as string);
    const eventId = String(args.eventId ?? "");
    const event = map.events.find((entry) => entry.id === eventId);
    if (!event) throw new ToolError(`${map.name}에 이벤트 '${eventId}' 가 없습니다. find_events 로 id 를 확인하세요.`, { code: "event-not-found" });
    const pages = event.pages ?? [];
    if (pages.length === 0) throw new ToolError(`이벤트 '${eventId}' 에 페이지가 없습니다. upsert_event 로 pages 를 만드세요.`, { code: "invalid-args" });
    const index = typeof args.pageId === "string" && args.pageId
      ? pages.findIndex((page) => page.id === args.pageId)
      : typeof args.pageIndex === "number" ? args.pageIndex : 0;
    if (index < 0 || index >= pages.length) {
      throw new ToolError(`페이지 ${typeof args.pageId === "string" && args.pageId ? `'${args.pageId}'` : index} 가 없습니다(페이지 ${pages.length}개: ${pages.map((page, i) => `${i}:${page.id ?? "-"}`).join(", ")}).`, { code: "invalid-args" });
    }
    const set = args.set;
    if (!set || typeof set !== "object" || Array.isArray(set) || Object.keys(set).length === 0) {
      throw new ToolError("set 에 바꿀 페이지 필드를 하나 이상 넣으세요.", { code: "invalid-args" });
    }
    const { id: _ignoredId, ...fields } = set as Record<string, unknown>;
    const setMovementProblems = movementKeyProblems(fields.movement, "set.movement");
    if (setMovementProblems.length) throw new ToolError(movementKeyRejectMessage(setMovementProblems), { code: "invalid-args" });
    const setKeyFindings = pageKeyFindings(fields, "set");
    if (setKeyFindings.reject.length > 0) throw new ToolError(pageKeyRejectMessage(setKeyFindings.reject), { code: "invalid-args" });
    if (setKeyFindings.warn.length > 0) throw new ToolError(`set 에 알 수 없는 페이지 키가 있다: ${setKeyFindings.warn.join(", ")}. ${pageKeyWarning(setKeyFindings.warn.map((key) => key.replace(/^set\./u, "")))}`, { code: "invalid-args" });
    const nextPages = pages.map((page, i) => i === index ? { ...structuredClone(page), ...structuredClone(fields), id: page.id } : structuredClone(page));
    const result = upsertEvent.run(draft, { mapId: args.mapId, event: { id: event.id, pages: nextPages }, ...(args.dropWrites === true ? { dropWrites: true } : {}) });
    const carried = ((result.data as { carriedWrites?: string[] } | undefined)?.carriedWrites ?? []);
    const carriedNote = (result.warnings ?? []).find((w) => w.startsWith("Carried over ") || w.startsWith("Removed as asked"));
    // commands 는 배열 통째 교체라 유지할 명령을 빠뜨리기 쉽다. 사라진 원래 명령을 결과에 적어 모델이 바로 되살리게 한다
    // (실측 2026-10-13: 「화면 흔들림 추가」가 기존 화면 숨기기·대기·표시 명령을 지웠다).
    const dropped: string[] = [];
    if (Array.isArray(fields.commands)) {
      const kept = fields.commands as unknown[];
      for (const old of pages[index]!.commands ?? []) {
        // 지킨 쓰기(keptWrites)는 빠진 것이 아니다 — 되붙인 자리를 결과 글이 따로 알린다.
        const write = old as { kind?: string; switchId?: string; itemId?: string; variableId?: string };
        const writeKey = write.kind === "setSwitch" ? `sw:${write.switchId}` : write.kind === "changeItem" ? `item:${write.itemId}` : write.kind === "setVariable" ? `var:${write.variableId}` : "";
        if (writeKey && carried.includes(writeKey)) continue;
        if (!kept.some((next) => jsonEqual(stripCommandIds(next), stripCommandIds(old)))) dropped.push(String((old as { kind?: string }).kind ?? "?") + ((old as { commandId?: string }).commandId ? `(${(old as { commandId?: string }).commandId})` : ""));
      }
    }
    const warnings = dropped.length ? [...(result.warnings ?? []), `${dropped.length} original command(s) were dropped: ${dropped.join(", ")}. If removing them was not asked for, read the original with get_event and call patch_event_page once more with them included.`] : result.warnings;
    return { ...result, ...(warnings ? { warnings } : {}), summary: `페이지 ${index}의 ${Object.keys(fields).join(", ")} 수정 — ${result.summary}${dropped.length ? ` ⚠ ${dropped.length} original command(s) dropped (${dropped.join(", ")}) — put them back unless removing them was asked` : ""}${carriedNote ? ` ${carriedNote}` : ""}`,
      data: { ...(result.data as Record<string, unknown> | undefined), pageIndex: index } };
  },
};

/**
 * 이미 있는 이벤트에 조건 페이지 하나를 덧붙인다(퀘스트 진행에 따라 같은 문·사람이 다르게 반응). upsert_event 는 pages 배열을 통째로 받아
 * 기존 페이지를 다시 써야 했고, 문 이벤트처럼 다른 도구가 만든 이벤트는 원래 페이지를 그대로 옮겨 적기 어려웠다(2026-10-29 폴른 스타 등불 퀘스트).
 * 새 페이지는 copyFrom 페이지(기본 0)의 그림·발동·층·움직임을 물려받고, 준 칸만 바꾼다. 검증은 upsert_event 를 그대로 거친다.
 */
const addEventPage: ToolDefinition = {
  name: "add_event_page",
  description: "기존 이벤트에 페이지 하나를 덧붙인다 — 다른 페이지는 그대로 둔다. 새 페이지는 copyFrom 페이지(기본 첫 페이지)의 graphic·trigger·priority·movement 를 물려받고 page 에 준 칸(name·conditions·commands·graphic·trigger 등)만 바꾼다. " +
    "런타임은 조건이 맞는 페이지 중 뒤쪽 것을 쓰므로, 퀘스트가 진행된 뒤의 반응(예: 스위치 sw_lamp 가 켜지면 「등이 걸린 문」)은 뒤에 붙인다(position 기본 end). 이벤트를 새로 만들 때는 upsert_event.",
  mode: "write",
  prepare: prepareScriptCompilerIfNeeded,
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string" },
      eventId: { type: "string" },
      page: {
        type: "object",
        description: "새 페이지 칸. 예: {name:'등 걸기', conditions:[{kind:'switch',switchId:'sw_q4_taken',value:true}], commands:[{kind:'text',body:'문고리에 등을 건다.'}]}. id 를 생략하면 <eventId>_p<번호>.",
        additionalProperties: true,
      },
      copyFrom: { type: "integer", minimum: 0, description: "그림·발동·층·움직임을 물려받을 페이지 번호(0부터). 기본 0" },
      position: { type: "integer", minimum: 0, description: "넣을 자리(0부터). 생략하면 맨 뒤" },
    },
    required: ["mapId", "eventId", "page"],
  },
  run(draft, args): ToolExecResult {
    const map = requireMap(draft, args.mapId as string);
    const eventId = String(args.eventId ?? "");
    const event = map.events.find((entry) => entry.id === eventId);
    if (!event) throw new ToolError(`${map.name}에 이벤트 '${eventId}' 가 없습니다. find_events 로 id 를 확인하세요.`, { code: "event-not-found" });
    const pages = event.pages ?? [];
    if (pages.length === 0) throw new ToolError(`이벤트 '${eventId}' 에 페이지가 없습니다. upsert_event 로 pages 를 만드세요.`, { code: "invalid-args" });
    const raw = args.page;
    if (!raw || typeof raw !== "object" || Array.isArray(raw)) throw new ToolError("page 는 페이지 칸 객체입니다.", { code: "invalid-args" });
    const fields = raw as Record<string, unknown>;
    const setMovementProblems = movementKeyProblems(fields.movement, "page.movement");
    if (setMovementProblems.length) throw new ToolError(movementKeyRejectMessage(setMovementProblems), { code: "invalid-args" });
    const keyFindings = pageKeyFindings(fields, "page");
    if (keyFindings.reject.length > 0) throw new ToolError(pageKeyRejectMessage(keyFindings.reject), { code: "invalid-args" });
    if (keyFindings.warn.length > 0) throw new ToolError(`page 에 알 수 없는 페이지 키가 있다: ${keyFindings.warn.join(", ")}. ${pageKeyWarning(keyFindings.warn.map((key) => key.replace(/^page\./u, "")))}`, { code: "invalid-args" });
    const copyFrom = typeof args.copyFrom === "number" ? args.copyFrom : 0;
    const base = pages[copyFrom];
    if (!base) throw new ToolError(`copyFrom 페이지 ${copyFrom} 가 없습니다(페이지 ${pages.length}개).`, { code: "invalid-args" });
    const usedIds = new Set(pages.map((page) => page.id));
    let id = typeof fields.id === "string" && fields.id.trim() ? fields.id.trim() : "";
    if (id && usedIds.has(id)) throw new ToolError(`페이지 id '${id}' 가 이미 있습니다. 바꾸려면 patch_event_page.`, { code: "invalid-args" });
    for (let n = pages.length; !id; n += 1) if (!usedIds.has(`${eventId}_p${n}`)) id = `${eventId}_p${n}`;
    const added = {
      ...structuredClone(base),
      name: "",
      conditions: [],
      commands: [],
      ...structuredClone(fields),
      id,
    } as EventPage;
    const position = typeof args.position === "number" ? Math.max(0, Math.min(pages.length, Math.trunc(args.position))) : pages.length;
    const nextPages = [...pages.slice(0, position).map((page) => structuredClone(page)), added, ...pages.slice(position).map((page) => structuredClone(page))];
    const result = upsertEvent.run(draft, { mapId: args.mapId, event: { id: event.id, pages: nextPages } });
    return {
      ...result,
      summary: `이벤트 '${eventId}' 에 페이지 '${id}' 추가(${position}번째, 페이지 ${nextPages.length}개) — ${result.summary}`,
      data: { ...(result.data as Record<string, unknown> | undefined), pageId: id, pageIndex: position },
    };
  },
};

/**
 * 한쪽 문의 착지 방향만 바꾸면 반대쪽 문과 어긋난다 — 「두 맵 사이 출입구 방향을 맞춰줘」에서 모델이 가는 문만 고치고
 * 끝냈다(실측 2026-10-13, 5회 중 4회). 방향이 바뀐 transfer 가 있으면, 그 목적지 맵에서 이 맵으로 돌아오는 문을 결과에 적는다.
 */
function withReturnDoorNote(base: ToolDefinition): ToolDefinition {
  return {
    ...base,
    run(draft, args) {
      const mapId = String(args.mapId ?? "");
      const eventId = String((args.event as { id?: unknown } | undefined)?.id ?? args.eventId ?? "");
      const transfersOf = (event: GameEvent | undefined): Array<{ mapId?: string; direction?: string }> =>
        (event?.pages ?? []).flatMap((page) => (page.commands ?? []).filter((command) => command.kind === "transfer") as Array<{ mapId?: string; direction?: string }>);
      const before = transfersOf(draft.maps[mapId]?.events.find((event) => event.id === eventId)).map((entry) => ({ ...entry }));
      const eventBefore = draft.maps[mapId]?.events.find((event) => event.id === eventId);
      const nameBefore = eventBefore?.name;
      const fadeBalance = (event: GameEvent | undefined): number => (event?.pages ?? []).flatMap((page) => page.commands ?? []).reduce((sum, command) => {
        const id = String((command as { commandId?: unknown }).commandId ?? "");
        return sum + (command.kind === "m2Command" && /m2-044/u.test(id) ? 1 : command.kind === "m2Command" && /m2-045/u.test(id) ? -1 : 0);
      }, 0);
      const balanceBefore = fadeBalance(eventBefore);
      const result = base.run(draft, args);
      const eventAfter = draft.maps[mapId]?.events.find((event) => event.id === eventId);
      const editNotes: string[] = [];
      // 이벤트 이름만 바꾸면 대화창에 뜨는 화자명은 옛 이름 그대로다(실측 2026-10-14: 이름 변경 후에도 대사 화자가 「마을 주민」).
      if (nameBefore && eventAfter?.name && eventAfter.name !== nameBefore) {
        const stale = (eventAfter.pages ?? []).flatMap((page) => page.commands ?? []).filter((command) => command.kind === "text" && (command as { speaker?: string }).speaker === nameBefore).length;
        if (stale) editNotes.push(`대사 ${stale}개의 speaker 가 옛 이름 '${nameBefore}' 그대로입니다 — 이름 변경 요청이면 speaker 도 '${eventAfter.name}' 으로 바꾸세요.`);
      }
      // 화면 숨기기(m2-044)만 남고 보이기(m2-045)가 지워지면 장면이 끝나도 화면이 어두운 채 남는다.
      if (fadeBalance(eventAfter) > balanceBefore) editNotes.push("화면 숨기기만 남고 화면 보이기가 없어 화면이 어두운 채 남습니다 — 페이드는 숨기기·보이기를 짝으로 다루세요.");
      const changed = transfersOf(draft.maps[mapId]?.events.find((event) => event.id === eventId))
        .filter((entry) => entry.mapId && entry.direction && !before.some((old) => old.mapId === entry.mapId && old.direction === entry.direction));
      const notes: string[] = [];
      for (const entry of changed) {
        for (const door of draft.maps[entry.mapId!]?.events ?? []) {
          const back = transfersOf(door).find((candidate) => candidate.mapId === mapId);
          if (back) {
          const opposite = ({ up: "down", down: "up", left: "right", right: "left" } as Record<string, string>)[entry.direction!];
          if (opposite && back.direction !== opposite) notes.push(`돌아오는 문 '${door.id}'(${draft.maps[entry.mapId!]!.name})의 착지 방향은 ${back.direction ?? "(없음)"} 입니다. 「출입구 방향을 맞춰줘」 요청이면 가는 쪽을 ${entry.direction} 으로 둔 채 그 문의 transfer.direction 을 ${opposite} 로 바꾸세요(가는 쪽을 다시 바꾸지 말 것). 다른 요청이면 무시하세요.`);
        }
        }
      }
      const all = [...editNotes, ...notes];
      return all.length ? { ...result, summary: `${result.summary} ⚠ ${all.join(" ⚠ ")}` } : result;
    },
  };
}

export const EVENT_TOOLS: readonly ToolDefinition[] = [
  withReturnDoorNote(upsertEvent),
  withReturnDoorNote(patchEventPage),
  addEventPage,
  placeNpc,
  setNpcSchedule,
  makeVillager,
  setShopStock,
  createTransferPair,
  placeBattleBlocker,
  placeTrap,
  placeChest,
  placeStorageChest,
  placeSavepoint,
  makeChaseScene,
  CONFIGURE_OBJECT_BEHAVIOR,
  duplicateEvent,
  removeEvent,
  moveEvent,
  scriptCutscene,
];

/** 시작·착지점에서 걸어 닿는 칸 — 지나갈 수 없는 이벤트(첫 페이지가 «같은 층»이고 통과가 아닌 것)가 선 칸은 막힌 것으로 본다. */
function walkAroundSolidEvents(project: Project, map: GameMap): Set<number> | null {
  const solid = new Set<number>();
  for (const ev of map.events) {
    const page = ev.pages?.[0] as { priority?: string; through?: boolean } | undefined;
    if (page && (page.priority ?? "same") === "same" && !page.through) solid.add(ev.y * map.width + ev.x);
  }
  const anchors = playerAnchors(project, map);
  if (!anchors.length) return null;
  const seen = new Set<number>(anchors.map((a) => a.y * map.width + a.x));
  const queue = [...anchors];
  for (let i = 0; i < queue.length; i += 1) {
    const c = queue[i]!;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
      const x = c.x + dx, y = c.y + dy, key = y * map.width + x;
      if (!inMapBounds(map, x, y) || seen.has(key) || solid.has(key) || !canMove(project, map, c.x, c.y, x, y)) continue;
      seen.add(key);
      queue.push({ x, y });
    }
  }
  return seen;
}
