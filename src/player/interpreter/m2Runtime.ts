import { isBlendModeName, normalizeBlendMode } from "@/project/blendMode";
import { normalizeEasing, type EasingName } from "@/project/easing";
import { recordTeleportPoint } from "@/project/teleportPoints";
import { formatActorGraphicOverride, parseActorGraphicOverride } from "@/project/actorGraphicOverride";
import type { M2CommandCatalogEntry } from "@/project/eventCommands/m2Catalog";
import { tintDurationMs } from "@/project/eventCommands/tintDuration";
import { encodeMapBackgroundFlow } from "@/project/mapBackground";
import { isNeutralScreenFilter, screenFilterFromFields } from "@/project/eventCommands/screenFilter";
import { showPictureState } from "@/project/session";
import { ACTOR_PARAMETER_KEYS } from "@/project/actorModel";
import { changeActorClass } from "@/project/sessionClass";
import { effectiveActorClassId } from "@/project/growth/lineage";
import { baseBattleCommandIds, findBattleCommandRecord } from "@/battle/battleCommands";
import type { ActorParameterKey, M2CommandFields, Project } from "@/project/types";
import type { M2RuntimeState, PlaySessionLike, RuntimeEventLocation, RuntimePictureState } from "@/project/sessionRuntimeTypes"
import { executeModernCommand } from "./m2ModernRuntime";
import { fieldBoolean, fieldNumber, fieldString, optionalFieldNumber, optionalFieldString } from "./m2RuntimeFields";
import { terrainTagAt } from "@/project/terrainAt";
import { boardedVehicleId, isVehicleId, setParkedVehicleLocation } from "@/project/vehicles";
import { runtimeEventViewById, runtimeEventViewsForMap, type RuntimeEventPositions } from "@/project/runtimeEventState";
import { normalizeWeatherParams, parseWeather, weatherToRuntimeString } from "@/player/weather/weatherModel";
import { HIDE_SHOW_SCREEN_FADE_MS } from "./screenEffectPlan";
import { ensureM2Runtime, pushM2History } from "./m2RuntimeState";
import { isSystemBgmCue, isSystemSeCue } from "@/project/systemAudioOverrides";
import { isSystemAudioSlot, systemAudioOverrideKey } from "@/player/systemAudioSlots";

type M2RuntimeCommand = {
  readonly commandId: string;
  readonly fields: M2CommandFields;
};

export function executeM2RuntimeCommand(
  session: PlaySessionLike,
  entry: M2CommandCatalogEntry,
  command: M2RuntimeCommand,
  context: { readonly currentEventId?: string; readonly project?: Project; readonly eventPositions?: RuntimeEventPositions } = {}
): boolean {
  // 배틀 전용 명령(index 98~108)은 맵 인터프리터에서 실행할 수 없다.
  // false를 반환하면 commandCatalog.ts의 support 등급 기반 경고/스킵이 담당한다.
  // 배틀 런타임은 별도 경로(executeM2BattleCommand)로 이 명령들을 실제로 처리한다.
  if (entry.index >= 98 && entry.index <= 108) return false;
  if (entry.title === "Comment") return true;

  executeByTitle(session, entry, command, context);
  return true;
}

function executeByTitle(
  session: PlaySessionLike,
  entry: M2CommandCatalogEntry,
  command: M2RuntimeCommand,
  context: { readonly currentEventId?: string; readonly project?: Project; readonly eventPositions?: RuntimeEventPositions }
): void {
  const runtime = ensureM2Runtime(session);
  const fields = command.fields;
  const title = entry.title;

  if (title === "Move Picture") {
    upsertPicture(session, fields);
    return;
  }
  if (executeModernCommand(session, runtime, title, fields, context)) return;
  if (title === "Hide Screen" || title === "Show Screen") {
    runtime.screen.hidden = title === "Hide Screen";
    // 한 프레임 컷이 아니라 편집기 미리보기와 같은 길이의 페이드. 세이브에는 남기지 않는다.
    runtime.screen.hideFadeMs = HIDE_SHOW_SCREEN_FADE_MS;
    return;
  }
  if (title === "End Event Processing") {
    runtime.session.endedEventProcessing = true;
    return;
  }
  if (title === "Erase Event") {
    runtime.session.eraseEventRequested = true;
    return;
  }
  if (title === "Wait for All Movement") {
    runtime.session.waitForAllMovementRequested = true;
    return;
  }
  if (title === "Stop All Movement") {
    runtime.session.stopAllMovementRequested = true;
    return;
  }
  if (title === "Tint Screen") {
    // color:"neutral"/"none"/"clear" 이 함께 오면 value:"#ffffff" 를 백색 덮개로 덮지 않고 중립 해제로 처리한다(r7-05 백색 워시아웃 방지).
    const color = fieldString(fields, "color", "neutral").trim();
    const explicit = optionalFieldString(fields, "value", "").trim();
    const neutralColor = /^(?:neutral|none|clear|reset)$/iu.test(color);
    const whiteReset = neutralColor && (!explicit || /^#(?:fff|ffffff)$/iu.test(explicit) || /^rgb\(\s*255\s*,\s*255\s*,\s*255\s*\)$/iu.test(explicit));
    runtime.screen.tint = whiteReset ? "neutral" : (explicit || color);
    // New commands use durationMs. Keep the old duration field readable for
    // imported projects, where small values were authored in seconds.
    runtime.screen.tintDurationMs = tintDurationMs(fields);
    // 채도·흑백·세피아. 필드가 없는 옛 명령은 중립이라 필터를 걷는다(색조와 같이 명령마다 화면 상태 전체를 정한다).
    const filter = screenFilterFromFields(fields);
    if (isNeutralScreenFilter(filter)) delete runtime.screen.filter;
    else runtime.screen.filter = { ...filter };
    return;
  }
  if (title === "Flash Screen") {
    runtime.screen.flash = optionalFieldString(fields, "value", "flash");
    return;
  }
  if (title === "Shake Screen") {
    runtime.screen.shake = optionalFieldNumber(fields, "value", 1);
    return;
  }
  if (title === "Set Weather Effects") {
    const value = optionalFieldString(fields, "value", "none");
    runtime.screen.weather = fields.intensity === undefined ? value : weatherToRuntimeString(normalizeWeatherParams({
      kind: parseWeather(value).kind,
      intensity: fieldNumber(fields, "intensity", 0.5),
    }));
    return;
  }
  if (title === "Memorize Current BGM") {
    memorizeCurrentBgm(session, runtime);
    return;
  }
  if (title === "Play Memorized BGM") {
    playMemorizedBgm(session, runtime);
    return;
  }
  if (title.endsWith("Access") || title === "Teleportation On/Off") {
    runtime.access[accessKey(title)] = fieldBoolean(fields, "enabled", true);
    return;
  }
  if (title === "Move to Variable Location") {
    const mapVar = fieldString(fields, "mapVariableId", fieldString(fields, "mapId", ""));
    const xVar = fieldString(fields, "xVariableId", fieldString(fields, "x", ""));
    const yVar = fieldString(fields, "yVariableId", fieldString(fields, "y", ""));
    const mapId = String(session.variables[mapVar] ?? session.currentMapId);
    const x = Math.trunc(session.variables[xVar] ?? 0);
    const y = Math.trunc(session.variables[yVar] ?? 0);
    runtime.map["move_to_variable_location"] = { mapId, x, y, value: "" };
    return;
  }
  if (title === "Get On/Off Vehicle") {
    runtime.system["vehicle_boarded"] = hasField(fields, "boarded")
      ? fieldBoolean(fields, "boarded", true)
      : fieldBoolean(fields, "enabled", true);
    return;
  }
  if (title === "Set Vehicle Location") {
    const vehicle = fieldString(fields, "vehicle", fieldString(fields, "target", "boat"));
    runtime.map[`vehicle_${vehicle}`] = {
      mapId: fieldString(fields, "mapId", ""),
      x: fieldNumber(fields, "x", 0),
      y: fieldNumber(fields, "y", 0),
      value: "",
    };
    // 세워 둔 자리를 옮긴다. 맵을 비우면 지금 맵이다. 타고 있는 탈것은 주인공과 한 몸이라 옮기지 않는다.
    if (isVehicleId(vehicle) && boardedVehicleId(session) !== vehicle) {
      setParkedVehicleLocation(session, vehicle, {
        mapId: fieldString(fields, "mapId", "") || session.currentMapId,
        x: Math.trunc(fieldNumber(fields, "x", 0)),
        y: Math.trunc(fieldNumber(fields, "y", 0)),
      });
    }
    return;
  }
  if (title === "Set Event Location" || title === "Swap Event Location") {
    relocateM2Events(session, title, fields, context);
    return;
  }
  if (title === "Get Terrain ID" || title === "Get Event ID") {
    const variableId = fieldString(fields, "variableId", "");
    if (!variableId) return;
    const mapId = fieldString(fields, "mapId", session.currentMapId) || session.currentMapId;
    const x = Math.trunc(fieldNumber(fields, "x", 0));
    const y = Math.trunc(fieldNumber(fields, "y", 0));
    const project = context.project;
    const map = project?.maps[mapId];
    let result = 0;
    if (project && map && x >= 0 && y >= 0 && x < map.width && y < map.height) {
      if (title === "Get Terrain ID") result = terrainTagAt(project, { mapId, x, y }, session.mapOverrides?.[mapId]?.lower[y * map.width + x]);
      else {
        const views = runtimeEventViewsForMap(project, map, session, context.eventPositions ?? {});
        const found = views.find(v => (!v.event.pages?.length || v.page) && v.x === x && v.y === y);
        if (found) {
          // Numeric variables use stable, one-based authored event slots. Removed events do not renumber them.
          const authored = Object.values(project.maps).flatMap(m => m.events);
          const localIndex = map.events.findIndex(e => e.id === found.event.id);
          result = localIndex >= 0 ? localIndex + 1 : map.events.length +
            [...authored.filter(e => !map.events.some(local => local.id === e.id)).map(e => e.id), ...Object.keys(session.spawnedEvents ?? {})].indexOf(found.event.id) + 1;
        }
      }
    }
    session.variables[variableId] = result;
    return;
  }
  if (title === "Change Tileset") {
    runtime.map["tileset_override"] = { mapId: "", x: 0, y: 0, value: fieldString(fields, "value", "") };
    return;
  }
  if (title === "Change Parallax Back") {
    // 이 명령은 **그때 서 있던 맵**의 먼 배경을 바꾼다(RM2K3). 어느 맵인지 적어 두지 않으면
    // 다른 맵으로 걸어간 뒤에도 이전 맵의 하늘이 따라온다 — 세션이 현재 맵을 알고 있다.
    const mapId = session.currentMapId ?? "";
    const resourceId = commandResourceId(fields);
    // 흐름 배율(회상 연출): 필드가 있는 명령만 속도를 건드린다 — 예전 명령은 그림만 바꾼다.
    // 흐름을 적은 명령에서 그림을 비워 두면 «지금 그림 유지» 다(속도만 바꾸는 명령).
    const hasFlow = fields.flowPercent !== undefined && fields.flowPercent !== "";
    if (hasFlow) {
      runtime.map["parallax_flow"] = {
        mapId,
        x: 0,
        y: 0,
        value: encodeMapBackgroundFlow(fieldNumber(fields, "flowPercent", 100), (fields.flowDurationMs === undefined ? 0 : fieldNumber(fields, "flowDurationMs", 0))),
      };
    }
    if (hasFlow && resourceId === "") return;
    runtime.map["parallax_override"] = { mapId, x: 0, y: 0, value: resourceId };
    return;
  }
  if (title === "Set Encounter Rate") {
    runtime.map["encounter_rate"] = { mapId: "", x: 0, y: 0, value: String(fieldNumber(fields, "value", 0)) };
    return;
  }
  if (title === "Set Teleportation Point") {
    const point = {
      mapId: fieldString(fields, "mapId", "") || session.currentMapId,
      x: fieldNumber(fields, "x", fieldString(fields, "mapId", "") ? 0 : session.x),
      y: fieldNumber(fields, "y", fieldString(fields, "mapId", "") ? 0 : session.y),
    };
    runtime.map["teleport_point"] = { ...point, value: "" };
    // 명작 공백 #24: 방문 지점 목록에 쌓는다(Teleport Menu 가 읽는다). label 이 있으면 메뉴 이름.
    recordTeleportPoint(session, { ...point, label: fieldString(fields, "label", "") || undefined });
    return;
  }
  if (title === "Set Escape Location") {
    runtime.map["escape_location"] = {
      mapId: fieldString(fields, "mapId", ""),
      x: fieldNumber(fields, "x", 0),
      y: fieldNumber(fields, "y", 0),
      value: "",
    };
    return;
  }
  if (title.startsWith("Change Actor ")) {
    mutateActorState(session, runtime, title, fields, context);
    return;
  }
  if (
    title === "Change Parameters"
    || title === "Change State"
    || title === "Damage Processing"
    || title === "Change Battle Commands"
  ) {
    mutateActorState(session, runtime, title, fields, context);
    return;
  }
  if (title.startsWith("Get ")) {
    recordGetter(session, runtime, title, fields);
    return;
  }
  if (title.includes("Location") || title.includes("Map") || title === "Scroll Map") {
    recordMapOrEventState(runtime, title, fields);
    return;
  }
  if (title === "Change Vehicle Graphic") {
    const vehicle = fieldString(fields, "vehicle", "boat");
    runtime.system[`vehicle_graphic_${vehicle}`] = fieldString(fields, "value", "");
    return;
  }
  if (title === "Change System BGM" || title === "Change System SE") {
    const bgm = title === "Change System BGM";
    if (fields.cue !== undefined) {
      const cue = fields.cue;
      if (typeof cue !== "string") return;
      const operation = fieldString(fields, "operation", "set");
      if (operation !== "set" && operation !== "reset") return;
      if (operation === "reset") {
        // Restoring a default also clears a legacy slot for the same cue.
        if (clearSystemAudioCue(session, bgm, cue) && isSystemAudioSlot(cue)) {
          delete runtime.system[systemAudioOverrideKey(cue)];
        }
        return;
      }
      const volume = Math.min(100, Math.max(0, fieldNumber(fields, "volume", 100)));
      const value = { resourceId: commandResourceId(fields), volume };
      if (bgm && isSystemBgmCue(cue)) {
        (session.systemAudioOverrides ??= {}).bgm = { ...session.systemAudioOverrides?.bgm, [cue]: value };
      } else if (!bgm && isSystemSeCue(cue)) {
        (session.systemAudioOverrides ??= {}).se = { ...session.systemAudioOverrides?.se, [cue]: value };
      }
      return;
    }
    recordSystemAudioChange(session, runtime, bgm, fields);
    return;
  }
  if (title === "Change System Graphic") {
    runtime.system["system_graphic"] = fieldString(fields, "value", "");
    return;
  }
  if (title === "Change Screen Transition") {
    runtime.screen.tint = fieldString(fields, "value", "fade");
    return;
  }
  if (title === "Show Animation" || title === "Flash Event") {
    pushM2History(runtime.screenEffects, {
      effect: title === "Show Animation" ? "animation" : "flash",
      value: fieldString(fields, "value", ""),
      durationMs: fieldNumber(fields, "durationMs", 300),
    });
    return;
  }
  if (title === "Play Movie") {
    runtime.system["movie"] = fieldString(fields, "value", "");
    return;
  }
  if (title.startsWith("Open ") || title === "Exit Game" || title.startsWith("Toggle ")) {
    runtime.session.shellAction = title;
    return;
  }
  recordFallback(runtime, command.commandId, entry.label, "No dedicated player surface exists yet; command was recorded safely.");
}

function upsertPicture(session: PlaySessionLike, fields: M2CommandFields): void {
  const pictureId = fieldString(fields, "pictureId", "pic1");
  const previous = session.pictures?.[pictureId];
  // resourceId 미지정 이동은 기존 픽처의 리소스를 유지(Move Picture 는 대개 이미지를 안 바꾼다).
  const resourceId = hasField(fields, "resourceId")
    ? fieldString(fields, "resourceId", "")
    : previous?.resourceId ?? fieldString(fields, "resourceId", "");
  const picture: RuntimePictureState = {
    pictureId,
    resourceId,
    x: fieldNumber(fields, "x", previous?.x ?? 0),
    y: fieldNumber(fields, "y", previous?.y ?? 0),
  };
  // 위치만 옮기는 그림 이동(컷신 비트·편집기 폼)은 배율·불투명·회전을 안 적는다.
  // 그 칸을 빼 버리면 렌더러가 기본값(100%·완전 불투명·0°)으로 읽어, 기울이거나
  // 흐리게 둔 그림이 이동하는 동안 펴지고 선명해진다. 적힌 값만 바꾸고 나머지는
  // 지금 그림을 잇는다. 아직 그림이 없으면 칸을 만들지 않는다(최소 기록).
  const scale = carriedPictureNumber(fields, ["scale", "zoom"], previous?.scale, 100);
  if (scale !== undefined) (picture as { scale?: number }).scale = scale;
  const opacity = carriedPictureNumber(fields, ["opacity"], previous?.opacity, 255);
  if (opacity !== undefined) (picture as { opacity?: number }).opacity = opacity;
  const rotation = carriedPictureNumber(fields, ["rotation", "angle"], previous?.rotation, 0);
  if (rotation !== undefined) (picture as { rotation?: number }).rotation = rotation;
  if (hasField(fields, "duration") || hasField(fields, "durationMs")) {
    (picture as { durationMs?: number }).durationMs = hasField(fields, "durationMs")
      ? Math.max(0, Math.round(fieldNumber(fields, "durationMs", 0)))
      : toDurationMs(fieldNumber(fields, "duration", 0));
  }
  const easing = normalizeEasing(fields.easing);
  if (easing) (picture as { easing?: EasingName }).easing = easing;
  // 그림 이동은 섞기 방식을 바꾸지 않으면 앞 그림의 방식을 이어받는다.
  // 겹치기 이름이 왔을 때만 바꾼다. 「그대로」(keep)·빈 값·생략은 앞 그림의 겹치기를 잇는다 —
  // 그림 이동마다 빛기둥이 보통으로 돌아가면 안 된다.
  const blendMode = isBlendModeName(fields.blendMode) ? normalizeBlendMode(fields.blendMode) : previous?.blendMode;
  if (blendMode) (picture as { blendMode?: string }).blendMode = blendMode;
  session.pictures ??= {};
  showPictureState(session as { pictures: Record<string, RuntimePictureState> }, picture);
}

// 필드 존재 여부(값이 undefined 가 아님).
function hasField(fields: M2CommandFields, key: string): boolean {
  return Object.prototype.hasOwnProperty.call(fields, key) && fields[key] !== undefined;
}

/** 명령에 적힌 첫 칸. 없으면 앞 그림의 값(그것도 없으면 undefined — 기본값 칸을 새로 만들지 않는다). */
function carriedPictureNumber(
  fields: M2CommandFields,
  keys: readonly string[],
  previous: number | undefined,
  fallback: number,
): number | undefined {
  const key = keys.find((candidate) => hasField(fields, candidate));
  return key ? fieldNumber(fields, key, fallback) : previous;
}

// Legacy picture commands used the duration field as seconds for small values.
function toDurationMs(value: number): number {
  if (!Number.isFinite(value) || value <= 0) return 0;
  return value <= 60 ? Math.round(value * 1000) : Math.round(value);
}

function clearSystemAudioCue(session: PlaySessionLike, bgm: boolean, cue: string): boolean {
  if (bgm && isSystemBgmCue(cue)) {
    delete session.systemAudioOverrides?.bgm?.[cue];
    return true;
  }
  if (!bgm && isSystemSeCue(cue)) {
    delete session.systemAudioOverrides?.se?.[cue];
    return true;
  }
  return false;
}

function recordSystemAudioChange(session: PlaySessionLike, runtime: M2RuntimeState, bgm: boolean, fields: M2CommandFields): void {
  const resourceId = commandResourceId(fields);
  const slot = fieldString(fields, "slot", bgm ? "battle" : "defeat");
  const key = bgm ? "system_bgm" : "system_se";
  runtime.system[key] = resourceId;
  if (fields.volume !== undefined) runtime.system[`${key}_volume`] = fieldNumber(fields, "volume", 100);
  if (isSystemAudioSlot(slot)) {
    runtime.system[systemAudioOverrideKey(slot)] = resourceId;
    if (!resourceId.trim()) clearSystemAudioCue(session, bgm, slot);
  }
}

const MEMORIZED_BGM_FADE_LIMIT_MS = 60_000;

function finiteInRange(value: unknown, min: number, max: number): number | undefined {
  if (typeof value !== "number" || !Number.isFinite(value) || value < min || value > max) return undefined;
  return value;
}

/** Volume and fade captured with the memorized resource. Omitted fields keep today's defaults. */
export type MemorizedBgmPlayback = {
  readonly resourceId: string;
  readonly volume?: number;
  readonly fadeInMs?: number;
};

export function memorizedBgmPlayback(runtime: M2RuntimeState | undefined): MemorizedBgmPlayback | undefined {
  const resourceId = typeof runtime?.audio.memorizedBgm === "string" ? runtime.audio.memorizedBgm.trim() : "";
  if (!resourceId) return undefined;
  const volume = finiteInRange(runtime?.audio.memorizedBgmVolume, 0, 100);
  const fadeInMs = finiteInRange(runtime?.audio.memorizedBgmFadeInMs, 0, MEMORIZED_BGM_FADE_LIMIT_MS);
  return {
    resourceId,
    ...(volume === undefined ? {} : { volume }),
    ...(fadeInMs === undefined ? {} : { fadeInMs }),
  };
}

function memorizeCurrentBgm(session: PlaySessionLike, runtime: M2RuntimeState): void {
  const track = session.audio?.bgm;
  const resourceId = track?.resourceId ?? "";
  runtime.audio.memorizedBgm = resourceId;
  const playback = resourceId.trim() ? track : undefined;
  const volume = finiteInRange(playback?.volume, 0, 100);
  const fadeInMs = finiteInRange(playback?.fadeInMs, 0, MEMORIZED_BGM_FADE_LIMIT_MS);
  if (volume === undefined) delete runtime.audio.memorizedBgmVolume;
  else runtime.audio.memorizedBgmVolume = volume;
  if (fadeInMs === undefined) delete runtime.audio.memorizedBgmFadeInMs;
  else runtime.audio.memorizedBgmFadeInMs = fadeInMs;
}

function playMemorizedBgm(session: PlaySessionLike, runtime: M2RuntimeState): void {
  const playback = memorizedBgmPlayback(runtime);
  runtime.audio.playedMemorizedBgm = playback?.resourceId ?? "";
  if (!playback) return;
  session.audio ??= {};
  session.audio.bgm = {
    resourceId: playback.resourceId,
    loop: true,
    ...(playback.volume === undefined ? {} : { volume: playback.volume }),
    ...(playback.fadeInMs === undefined ? {} : { fadeInMs: playback.fadeInMs }),
  };
}

function accessKey(title: string): keyof M2RuntimeState["access"] {
  if (title.includes("Save")) return "save";
  if (title.includes("Menu")) return "menu";
  if (title.includes("Escape")) return "escape";
  if (title.includes("Teleportation")) return "teleportation";
  return "menu";
}

function mutateActorState(
  session: PlaySessionLike,
  runtime: M2RuntimeState,
  title: string,
  fields: M2CommandFields,
  context: { readonly project?: Project } = {}
): void {
  const target = fieldString(fields, "target", "party");
  // The rich m2-092 form stores a selector plus actorId; older generic forms
  // store the actor ID directly. Both must address the same concrete actor.
  const actorId = title === "Change Battle Commands" && target === "actor"
    ? fieldString(fields, "actorId", "").trim()
    : target;
  if (title === "Change Battle Commands" && target === "actor" && !actorId) return;
  runtime.actors[actorId] ??= {};
  const actor = runtime.actors[actorId];
  if (title === "Change Actor Name") {
    actor.name = fieldString(fields, "value", "");
    for (const targetActorId of resolveActorTargets(session, actorId)) {
      session.actorNames ??= {};
      session.actorNames[targetActorId] = actor.name;
    }
    return;
  }
  if (title === "Change Actor Nickname") {
    actor.nickname = fieldString(fields, "value", "");
    for (const targetActorId of resolveActorTargets(session, actorId)) {
      session.actorNicknames ??= {};
      session.actorNicknames[targetActorId] = actor.nickname;
    }
    return;
  }
  if (title === "Change Actor Graphic") {
    const parsed = parseActorGraphicOverride(fieldString(fields, "value", ""));
    const index = typeof fields.characterIndex === "number" ? fields.characterIndex : Number(fields.characterIndex ?? parsed.characterIndex);
    const resourceId = formatActorGraphicOverride(parsed.resourceId, Number.isFinite(index) ? index : parsed.characterIndex);
    actor.characterGraphic = resourceId;
    for (const targetActorId of resolveActorTargets(session, actorId)) {
      session.actorCharacterResourceIds ??= {};
      session.actorCharacterResourceIds[targetActorId] = resourceId;
    }
    return;
  }
  if (title === "Change Actor Class") {
    const classId = fieldString(fields, "value", "");
    actor.classId = classId;
    if (context.project && classId) {
      for (const targetActorId of resolveActorTargets(session, actorId)) {
        changeActorClass(session, context.project, targetActorId, classId);
      }
    }
    return;
  }
  if (title === "Change Battle Commands") {
    const commandId = fieldString(fields, "value", "");
    const operation = fieldString(fields, "operation", "add");
    const slots = fieldString(fields, "slots", "")
      .split(",")
      .map((entry) => entry.trim())
      .filter(Boolean);
    const requested = operation === "set" && slots.length > 0 ? slots : commandId ? [commandId] : [];
    const project = context.project;
    actor.battleCommands = commandId;
    session.actorBattleCommands ??= {};
    for (const targetActorId of resolveActorTargets(session, actorId)) {
      const classId = project && effectiveActorClassId(project, session, targetActorId);
      const available = (id: string) => !project || findBattleCommandRecord(project, classId, id) !== undefined;
      const override = session.actorBattleCommands[targetActorId];
      const usableOverride = override?.filter(available);
      // 전직 뒤에도 유효한 명령은 유지한다. 전부 이전 직업 명령이면 현재 메뉴에서 시작한다.
      const current = usableOverride && (override?.length === 0 || usableOverride.length > 0)
        ? usableOverride
        : project ? baseBattleCommandIds(project, targetActorId, classId) : [];
      if (operation === "remove") {
        if (current.includes(commandId)) {
          session.actorBattleCommands[targetActorId] = current.filter(id => id !== commandId);
        }
      } else if (operation === "set") {
        const commands = requested.filter(available);
        if (commands.length > 0) session.actorBattleCommands[targetActorId] = commands;
        else if (requested.length === 0) delete session.actorBattleCommands[targetActorId];
      } else if (commandId && available(commandId)) {
        session.actorBattleCommands[targetActorId] = current.includes(commandId) ? current : [...current, commandId];
      }
    }
    return;
  }
  if (title === "Change Parameters") {
    const amount = resolveNumericField(session, fields, "value", 0);
    actor.parameters = applyRuntimeNumber(actor.parameters, { ...fields, value: amount });
    const parameter = actorParameterKey(fields);
    const op = fieldString(fields, "operation", "set");
    session.actorParamBonuses ??= {};
    for (const targetActorId of resolveActorTargets(session, actorId)) {
      const bonuses = session.actorParamBonuses[targetActorId] ?? {};
      const current = bonuses[parameter] ?? 0;
      const next = applySessionNumber(current, op, amount);
      bonuses[parameter] = next;
      session.actorParamBonuses[targetActorId] = bonuses;
      syncVitalMaximumBonus(session, targetActorId, parameter, next - current);
    }
    return;
  }
  if (title === "Damage Processing") {
    const amount = Math.max(0, resolveNumericField(session, fields, "value", 0));
    actor.damage = applyRuntimeNumber(actor.damage, { ...fields, value: amount });
    const op = fieldString(fields, "operation", "add");
    for (const targetActorId of resolveActorTargets(session, actorId)) {
      const vitals = session.actorVitals[targetActorId];
      if (!vitals) continue;
      const signed = op === "remove" ? amount : -amount;
      vitals.hp = clampNumber(vitals.hp + signed, 0, vitals.maxHp);
    }
    return;
  }
  if (title === "Change Actor Faceset") {
    // 얼굴은 낱장 파일 한 장 — 리소스 id 하나만 싣는다(셀 번호 없음).
    const resourceId = fieldString(fields, "value", "");
    actor.faceset = resourceId;
    for (const targetActorId of resolveActorTargets(session, actorId)) {
      session.actorFaceResourceIds ??= {};
      session.actorFaceResourceIds[targetActorId] = resourceId;
    }
    return;
  }
  if (title === "Change State") {
    actor.states = applyStringCollection(actor.states, fields);
    session.actorStateIds ??= {};
    for (const targetActorId of resolveActorTargets(session, actorId)) {
      session.actorStateIds[targetActorId] = [...applyStringCollection(session.actorStateIds[targetActorId], fields)];
    }
  }
}

function resolveNumericField(
  session: PlaySessionLike,
  fields: M2CommandFields,
  key: string,
  fallback: number
): number {
  const source = fieldString(fields, "valueSource", "number");
  const variableId = fieldString(fields, "valueVariableId", "").trim();
  if (source === "variable" && variableId) {
    const raw = session.variables?.[variableId];
    const parsed = typeof raw === "number" ? raw : Number(raw);
    return Number.isFinite(parsed) ? parsed : fallback;
  }
  return fieldNumber(fields, key, fallback);
}

function resolveActorTargets(session: PlaySessionLike, target: string): readonly string[] {
  if (!target || target === "party" || target === "all") return session.partyActorIds;
  return [target];
}

function actorParameterKey(fields: M2CommandFields): ActorParameterKey {
  const explicit = fieldString(fields, "parameter", fieldString(fields, "stat", fieldString(fields, "key", "")));
  // RM2003 "정신" legacy field name spirit maps to engine key mind.
  const normalized = explicit === "spirit" ? "mind" : explicit;
  return ACTOR_PARAMETER_KEYS.includes(normalized as ActorParameterKey) ? normalized as ActorParameterKey : "maxHp";
}

function applySessionNumber(current: number, operation: string, value: number): number {
  switch (operation) {
    case "add":
      return current + value;
    case "remove":
      return current - value;
    case "toggle":
      return current === value ? 0 : value;
    case "set":
      return value;
    default:
      return value;
  }
}

function syncVitalMaximumBonus(session: PlaySessionLike, actorId: string, parameter: ActorParameterKey, delta: number): void {
  const vitals = session.actorVitals[actorId] as ({ maxHp: number; maxMp: number; hp: number; mp: number } | undefined);
  if (!vitals) return;
  if (parameter === "maxHp") {
    vitals.maxHp = Math.max(1, vitals.maxHp + delta);
    vitals.hp = clampNumber(vitals.hp, 0, vitals.maxHp);
  }
  if (parameter === "maxMp") {
    vitals.maxMp = Math.max(0, vitals.maxMp + delta);
    vitals.mp = clampNumber(vitals.mp, 0, vitals.maxMp);
  }
}

function recordGetter(session: PlaySessionLike, runtime: M2RuntimeState, title: string, fields: M2CommandFields): void {
  const variableId = fieldString(fields, "variableId", slugKey(title));
  if (title === "Get Player Location") {
    session.variables[`${variableId}_map`] = numericMapId(session.currentMapId);
    session.variables[`${variableId}_x`] = session.x;
    session.variables[`${variableId}_y`] = session.y;
    return;
  }
  session.variables[variableId] = 0;
  runtime.map[slugKey(title)] = { target: fieldString(fields, "target", "") };
}

function commandResourceId(fields: M2CommandFields): string {
  return fieldString(fields, fields.resourceId === undefined ? "value" : "resourceId", "");
}

/** Commit positions before returning the affected IDs for host movement cancellation. */
export function relocateM2Events(
  session: PlaySessionLike,
  title: "Set Event Location" | "Swap Event Location",
  fields: M2CommandFields,
  context: { readonly currentEventId?: string; readonly project?: Project; readonly eventPositions?: RuntimeEventPositions }
): string[] {
  const runtime = ensureM2Runtime(session);
  const resolve = (id: string) => id === "this-event" ? context.currentEventId ?? "" : id;
  const eventA = resolve(fieldString(fields, title === "Set Event Location" || fields.eventA === undefined ? "target" : "eventA", ""));
  const eventB = title === "Swap Event Location"
    ? resolve(fieldString(fields, fields.eventB !== undefined ? "eventB" : fields.value !== undefined ? "value" : "mapId", "")) : "";
  if (title === "Set Event Location") {
    if (fields.target !== "this-event") recordMapOrEventState(runtime, title, fields);
    else if (eventA) recordMapOrEventState(runtime, title, { ...fields, target: eventA });
  } else runtime.events._swap = { mapId: "", x: 0, y: 0, value: `${eventA}<->${eventB}` };

  const project = context.project;
  if (!project) return [];
  const positions = context.eventPositions ?? {};
  const currentLocation = (eventId: string): RuntimeEventLocation | undefined => {
    for (const map of Object.values(project.maps)) {
      const view = runtimeEventViewById(project, map, session, map.id === session.currentMapId ? positions : {}, eventId);
      if (view) return { mapId: map.id, x: view.x, y: view.y, direction: view.direction };
    }
    return undefined;
  };
  const writeLocation = (eventId: string, location: RuntimeEventLocation): void => {
    session.eventLocations ??= {};
    session.eventLocations[eventId] = location;
    if (session.spawnedEvents?.[eventId]) {
      session.spawnedEvents[eventId] = { ...session.spawnedEvents[eventId], ...location };
    }
    if (location.mapId === session.currentMapId) {
      positions[eventId] = { x: location.x, y: location.y, direction: location.direction };
    } else delete positions[eventId];
  };
  const a = currentLocation(eventA);
  if (!a) return [];
  if (title === "Set Event Location") {
    const mapId = fieldString(fields, "mapId", session.currentMapId) || session.currentMapId;
    if (!project.maps[mapId]) return [];
    writeLocation(eventA, { mapId, x: fieldNumber(fields, "x", 0), y: fieldNumber(fields, "y", 0), direction: a.direction });
    return [eventA];
  }
  // Snapshot both sides before either write; swapping positions does not swap facing.
  const b = currentLocation(eventB);
  if (!b || eventA === eventB) return [];
  writeLocation(eventA, { ...b, direction: a.direction });
  writeLocation(eventB, { ...a, direction: b.direction });
  return [eventA, eventB];
}

function recordMapOrEventState(runtime: M2RuntimeState, title: string, fields: M2CommandFields): void {
  const target = fieldString(fields, "target", title.includes("Event") ? "event" : "map");
  const state = {
    mapId: fieldString(fields, "mapId", ""),
    x: fieldNumber(fields, "x", 0),
    y: fieldNumber(fields, "y", 0),
    // 위치 명령은 x·y 만 적는다. value 는 옛 기록용 칸이라 없어도 경고하지 않는다.
    value: optionalFieldString(fields, "value", ""),
  };
  if (title.includes("Event")) {
    runtime.events[target] = { ...runtime.events[target], ...state };
    return;
  }
  runtime.map[slugKey(title)] = state;
}

function recordFallback(runtime: M2RuntimeState, commandId: string, label: string, reason: string): void {
  pushM2History(runtime.fallbacks, { commandId, label, reason });
}

function applyRuntimeNumber(current: unknown, fields: M2CommandFields): number {
  const value = fieldNumber(fields, "value", 0);
  if (typeof current !== "number") return value;
  switch (fieldString(fields, "operation", "set")) {
    case "add":
      return current + value;
    case "remove":
      return current - value;
    case "toggle":
    case "set":
      return value;
    default:
      return value;
  }
}

function applyStringCollection(current: unknown, fields: M2CommandFields): readonly string[] {
  const value = fieldString(fields, "value", "");
  const collection = Array.isArray(current) ? current.filter((entry) => typeof entry === "string") : [];
  switch (fieldString(fields, "operation", "set")) {
    case "add":
      return value && !collection.includes(value) ? [...collection, value] : collection;
    case "remove":
      return collection.filter((entry) => entry !== value);
    case "toggle":
      return collection.includes(value) ? collection.filter((entry) => entry !== value) : [...collection, value];
    case "set":
      return value ? [value] : [];
    default:
      return collection;
  }
}

function numericMapId(mapId: string): number {
  const parsed = Number(mapId.replace(/\D+/g, ""));
  return Number.isFinite(parsed) ? parsed : 0;
}

function clampNumber(value: number, min: number, max: number): number {
  if (!Number.isFinite(value)) return min;
  return Math.max(min, Math.min(max, Math.trunc(value)));
}

function slugKey(value: string): string {
  return value.toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_|_$/g, "");
}
