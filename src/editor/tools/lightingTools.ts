import { genId } from "@/util/id";
import { isPassable } from "@/project/collision";
import { normalizeLightingState, normalizeLightSource } from "@/project/lightingRules";
import { patchSunlight, type MapSunlight } from "@/project/sunlight";
import { normalizeAtmosphereEffects } from "@/project/atmosphere";
import {
  CINEMATIC_COMBO_IDS,
  CINEMATIC_COMBO_PRESETS,
  POST_FX_PRESET_IDS,
  POST_FX_PRESETS,
  isCinematicComboId,
  patchPostFx,
  type MapPostFx,
} from "@/project/postFx";
import type { Command, EventPage, GameEvent, LightingBlend, LightingState, LightSource, LightSourceAnchor, Rect, WeatherKind } from "@/project/types";
import { requireMap } from "./mapHelpers";
import { activeToolLockRegion, ToolError, type JsonSchema, type ToolDefinition, type ToolExecResult } from "./types";
import { LIGHT_SOURCE_SCHEMA, RECT_SCHEMA } from "./schemaShapes";

const PASSIVE: EventPage["movement"] = { type: "fixed", speed: 3, frequency: 3 };

/** 광원 하나 + 켜질 조건(스위치). when 이 있는 광원은 맵 기본 조명이 아니라 그 스위치가 켜진 동안 도는 병렬 이벤트가 붙인다. */
const CONDITIONAL_LIGHT_SOURCE_SCHEMA: JsonSchema = {
  ...LIGHT_SOURCE_SCHEMA,
  properties: {
    ...LIGHT_SOURCE_SCHEMA.properties,
    when: {
      type: "object",
      description: "켜질 조건(선택). {switchId} = 그 스위치가 켜지면 이 빛이 켜진다(맵에 있는 동안 켜져도 바로 켜짐, 맵에 다시 들어와도 유지). 예: 등을 건 집 창불.",
      properties: { switchId: { type: "string" } },
      required: ["switchId"],
    },
  },
};

const setLightingVolume: ToolDefinition = {
  name: "set_lighting_volume",
  description:
    "맵 또는 지정 영역에 암전/광원 설정을 한 번에 적용한다. applyMode='map'은 map.defaultLighting을 설정하고, applyMode='event'는 area 내부의 통행 불가 칸을 건너뛰고 나머지 칸마다 투명 playerTouch 이벤트를 생성한다. 영역 조명·암전은 이 툴, 맵 전체 분위기 프리셋은 set_scene_mood.",
  mode: "write",
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string" },
      ambient: { type: "number", description: "0=밝음, 1=암전" },
      color: { type: "string", description: "마스크 색상. 기본 #000000" },
      blend: {
        type: "string", enum: ["over", "multiply"],
        description: "어둠 막 섞기. 기본 over(color 를 ambient 만큼 덮는다). multiply 는 화면 색에 color 를 곱한다 — 흰 눈·얼음·밝은 바닥의 밤·해 질 녘에 쓴다(덮기 막은 밝은 바닥을 회색 판으로 뭉갠다). 예: 달밤 {ambient:0.9, color:'#263a70', blend:'multiply'}.",
      },
      vignette: { type: "number", description: "화면 가장자리 어둠 0~1(기본 0). 밤·동굴 0.4~0.7. 광원 둘레는 가장자리여도 걷힌다." },
      sources: {
        type: "array",
        description: "LightSource[]. at 은 객체: 플레이어를 따라가는 빛 {kind:'player'}, 칸 {x,y}, 이벤트 {eventId}. when:{switchId} 를 단 광원은 그 스위치가 켜졌을 때만 켜진다(applyMode map).",
        items: CONDITIONAL_LIGHT_SOURCE_SCHEMA,
      },
      applyMode: { type: "string", enum: ["map", "event"], description: "기본 map" },
      area: { ...RECT_SCHEMA, description: "event 모드 필수 {x,y,w,h}" },
      inherit: {
        type: "boolean",
        description: "true 면 이 맵의 기본 조명(defaultLighting)을 지운다 — 들어올 때 지금 조명(앞 맵·이벤트 setLighting 밤)을 그대로 잇는다. 「밤이 되면」을 이벤트 setLighting 으로 연출하는 맵에 쓴다: 기본 조명이 박힌 맵은 문을 드나들 때마다 그 값으로 돌아가 밤이 풀린다. ambient·sources 는 무시.",
      },
    },
    required: ["mapId"],
  },
  invalidArgsExample: {
    mapId: "map1",
    ambient: 0.85,
    sources: [{ id: "flashlight", at: { kind: "player" }, radius: 4, intensity: 1 }],
    applyMode: "map",
  },
  run(draft, args): ToolExecResult {
    const map = requireMap(draft, args.mapId as string);
    if (args.inherit === true) {
      if (args.applyMode === "event") throw new ToolError("inherit 는 applyMode 'map' 에만 쓴다 — 영역 조명 트리거는 지울 기본 조명이 없다.", { code: "invalid-args" });
      const had = map.defaultLighting;
      delete map.defaultLighting;
      return {
        summary: had
          ? `${map.name} 기본 조명 지움(ambient ${had.ambient.toFixed(2)} → 이어 받기) — 들어올 때 지금 조명을 잇는다`
          : `${map.name} 은 이미 기본 조명이 없다 — 들어올 때 지금 조명을 잇는다`,
        data: { mapId: map.id, applyMode: "map", inherit: true, removed: Boolean(had) },
      };
    }
    if (args.ambient === undefined) throw new ToolError("ambient(0~1)가 필요하다 — 기본 조명을 지우려면 inherit:true.", { code: "invalid-args" });
    const applyMode = args.applyMode === "event" ? "event" : "map";
    const split = splitConditionalSources(draft, args.sources, applyMode);
    const lighting = normalizeLightingState({
      ambient: numberArg(args.ambient, "ambient"),
      ...(typeof args.color === "string" && args.color.trim() ? { color: args.color.trim() } : {}),
      sources: sourceArgs(split.always),
      ...lightingLookArgs(args),
    });
    const lock = activeToolLockRegion(draft);
    const lockPos = lock && lock.mapId === map.id ? { x: lock.x, y: lock.y } : { x: 0, y: 0 };
    if (applyMode === "map") {
      map.defaultLighting = lighting;
      const conditionalEventIds = upsertConditionalLightEvents(map, split.bySwitch, lockPos);
      const conditionalCount = [...split.bySwitch.values()].reduce((n, list) => n + list.length, 0);
      return {
        summary: `${map.name} 기본 조명 설정 — ambient ${lighting.ambient.toFixed(2)}, 광원 ${lighting.sources.length}개` +
          (conditionalCount > 0 ? `, 스위치 조건 광원 ${conditionalCount}개(스위치 ${split.bySwitch.size}개)` : ""),
        data: { mapId: map.id, applyMode, lightCount: lighting.sources.length, conditionalLightCount: conditionalCount, conditionalEventIds },
      };
    }

    let area = rectArg(args.area, "area");
    if (lock && lock.mapId === map.id) {
      const x0 = Math.max(area.x, lock.x), y0 = Math.max(area.y, lock.y);
      const x1 = Math.min(area.x + area.w, lock.x + lock.width), y1 = Math.min(area.y + area.h, lock.y + lock.height);
      if (x1 <= x0 || y1 <= y0) throw new ToolError(`area 가 선택 잠금 영역 (${lock.x},${lock.y}) ${lock.width}×${lock.height} 밖입니다.`, { code: "out-of-lock-region", mapId: map.id });
      area = { x: x0, y: y0, w: x1 - x0, h: y1 - y0 };
    }
    assertAreaInMap(map, area);
    const eventIds: string[] = [];
    const skipped: Array<{ x: number; y: number }> = [];
    let skippedCount = 0;
    const commands = lightingCommands(lighting.ambient, lighting.color, lighting.sources);
    const perimeterOnly = area.w * area.h > 16;
    for (let y = area.y; y < area.y + area.h; y += 1) {
      for (let x = area.x; x < area.x + area.w; x += 1) {
        if (perimeterOnly && x > area.x && x < area.x + area.w - 1 && y > area.y && y < area.y + area.h - 1) continue;
        if (!isPassable(draft, map, x, y)) {
          skippedCount += 1;
          if (skipped.length < 5) skipped.push({ x, y });
          continue;
        }
        const id = genId("ev_light_volume");
        map.events.push(lightingTriggerEvent(id, x, y, commands));
        eventIds.push(id);
      }
    }
    return {
      summary: `${map.name} 영역 조명 트리거 ${eventIds.length}개 생성${perimeterOnly ? "(경계선 최적화)" : ""} — ambient ${lighting.ambient.toFixed(2)}, 광원 ${lighting.sources.length}개`,
      ...(skippedCount > 0 ? { warnings: [impassableCellsWarning(skippedCount, skipped)] } : {}),
      data: { mapId: map.id, applyMode, area, eventIds, lightCount: lighting.sources.length, perimeterOnly },
    };
  },
};

const setSceneMood: ToolDefinition = {
  name: "set_scene_mood",
  description:
    "맵 분위기 프리셋처럼 날씨와 Phase 6a 조명 인자를 한 번에 적용한다. applyMode='map'은 map.defaultLighting과 맵 진입 날씨 이벤트를 설정하고, applyMode='event'는 lighting.area 내부의 통행 불가 칸을 건너뛰고 playerTouch 분위기 이벤트를 만든다. 「어둡게」「축제」「음산하게」 같은 분위기 요청의 정본. 해 질 녘·아침 「집·나무가 길게 그림자를 드리운다」는 sunlight(고정 태양 그림자: 서쪽 낮은 해 = azimuth 262·altitude 20~25)를 같이 준다 — 마을·숲 도구로 지은 집·나무가 그림자를 던진다. 등불·장식 소품은 place_props, 호러 슬라이스는 make_horror_loop/make_gallery_room 과 함께.",
  mode: "write",
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string" },
      weather: {
        type: "object",
        description: "{kind:'none'|'rain'|'storm'|'snow'|'fog'|'meteor'|'petals', intensity?:0~1, transitionMs?:number}",
        additionalProperties: true,
      },
      lighting: {
        type: "object",
        description: "set_lighting_volume 와 같은 꼴: {ambient:0~1, color, blend?:'over'|'multiply', vignette?:0~1, sources:[{at:{kind:'player'}|{x,y}|{eventId}, radius, intensity?, color?, flicker?}], area?(applyMode event)} — 광원 자리는 at 안에 둔다. An object, never a bare word: night = {ambient:0.8, color:'#0a1030', sources:[{at:{x,y}, radius:3, color:'#ffb060', flicker:true}]} (one source per torch).",
        additionalProperties: true,
      },
      applyMode: { type: "string", enum: ["map", "event"], description: "기본 map" },
      sunlight: {
        type: "object",
        description: "applyMode map 만. 고정 태양의 집·나무 그림자(set_map_properties.sunlight 와 같다). {enabled:true, azimuth: 해가 있는 쪽 0북·90동·180남·270서, altitude:12~85(낮을수록 길다), opacity:0~0.65, softness:0~4}",
        properties: {
          enabled: { type: "boolean" }, azimuth: { type: "number", minimum: 0, maximum: 359 },
          altitude: { type: "number", minimum: 12, maximum: 85 }, opacity: { type: "number", minimum: 0, maximum: 0.65 },
          softness: { type: "number", minimum: 0, maximum: 4 }, heightScale: { type: "number", minimum: 0.25, maximum: 2 },
        },
        additionalProperties: false,
      },
      postFx: {
        type: "object",
        description: "applyMode map 만. HD-2D 화면 전체 필름 후처리(Emissive 발광색 보존). preset: none|hd2d-warm|ghibli-day|dawn-mist|gothic-horror|dungeon-torch|cyber-neon|eastern-ink|arctic-blizzard|cataclysm-fire, intensity/bloom/dof/godRays/vignette(0~1), preserveEmissive/adaptWeather(기본 true).",
        properties: {
          preset: { type: "string", enum: [...POST_FX_PRESET_IDS] },
          intensity: { type: "number", minimum: 0, maximum: 1 },
          bloom: { type: "number", minimum: 0, maximum: 1 },
          dof: { type: "number", minimum: 0, maximum: 1 },
          godRays: { type: "number", minimum: 0, maximum: 1 },
          vignette: { type: "number", minimum: 0, maximum: 1 },
          grain: { type: "number", minimum: 0, maximum: 1 },
          chromaticAberration: { type: "number", minimum: 0, maximum: 1 },
          bayerDither: { type: "number", minimum: 0, maximum: 1 },
          preserveEmissive: { type: "boolean" },
          adaptWeather: { type: "boolean" },
          horrorReactive: { type: "boolean" },
          spriteRimLight: { type: "boolean" },
          wallOcclusion: { type: "boolean" },
          waterReflections: { type: "boolean" },
        },
        additionalProperties: false,
      },
      combo: {
        type: "string",
        enum: [...CINEMATIC_COMBO_IDS],
        description: "applyMode map 만. 원클릭 시네마틱 콤보(후처리+조명+태양+환경효과+날씨 일괄). classic-clean=아무것도 안 넣기(원본 초기화), octopath-dusk=황혼 HD-2D, flashlight-horror=칠흑 손전등 호러, rainy-noir=비 오는 사이버 네오누아르, blossom-dawn=벚꽃 여명, arctic-camp=눈보라 설원 야영, cataclysm-boss=불타는 마을 보스전.",
      },
    },
    required: ["mapId"],
  },
  invalidArgsExample: {
    mapId: "map1",
    weather: { kind: "storm", intensity: 0.7, transitionMs: 300 },
    lighting: { ambient: 0.85, color: "#000000", sources: [{ id: "flashlight", at: { kind: "player" }, radius: 4, intensity: 1 }] },
    applyMode: "map",
  },
  run(draft, args): ToolExecResult {
    const map = requireMap(draft, args.mapId as string);
    const weather = weatherCommandArg(args.weather);
    const lighting = lightingStateArg(args.lighting);
    const sun = args.sunlight && typeof args.sunlight === "object" && !Array.isArray(args.sunlight) ? args.sunlight as Partial<MapSunlight> : undefined;
    const postFxArg = args.postFx && typeof args.postFx === "object" && !Array.isArray(args.postFx) ? args.postFx as Partial<MapPostFx> : undefined;
    const comboId = isCinematicComboId(args.combo) ? args.combo : undefined;
    if (!weather && !lighting && !sun && !postFxArg && !comboId) {
      throw new ToolError("weather·lighting·sunlight·postFx·combo 중 하나는 필요합니다.", { code: "scene-mood-empty", mapId: map.id });
    }
    const applyMode = args.applyMode === "event" ? "event" : "map";
    if ((sun || postFxArg || comboId) && applyMode !== "map") throw new ToolError("sunlight/postFx/combo 는 applyMode 'map' 에서만 씁니다.", { code: "invalid-args", mapId: map.id });
    if (applyMode === "map") {
      let effectiveWeather = weather;
      if (comboId) {
        const combo = CINEMATIC_COMBO_PRESETS[comboId];
        if (combo.postFx === null) delete map.postFx;
        else map.postFx = patchPostFx(undefined, combo.postFx);
        if (combo.sunlight === null) delete map.sunlight;
        else if (combo.sunlight) map.sunlight = patchSunlight(map.sunlight, combo.sunlight);
        const atmo = normalizeAtmosphereEffects(combo.atmosphereEffects);
        if (atmo.length === 0) delete map.atmosphereEffects;
        else map.atmosphereEffects = atmo;
        if (combo.lighting === null) delete map.defaultLighting;
        else if (combo.lighting) {
          map.defaultLighting = normalizeLightingState({
            ambient: combo.lighting.ambient,
            color: combo.lighting.color,
            sources: combo.lighting.playerFlashlightRadius
              ? [{ id: "combo-flashlight", at: "player", radius: combo.lighting.playerFlashlightRadius, intensity: 1 }]
              : [],
          });
        }
        if (!effectiveWeather && combo.weather) {
          effectiveWeather = {
            kind: "setWeather",
            weather: combo.weather.kind,
            intensity: combo.weather.intensity,
            transitionMs: 300,
          };
        }
      }
      if (lighting) map.defaultLighting = lighting;
      if (sun) map.sunlight = patchSunlight(map.sunlight, { enabled: true, ...sun });
      if (postFxArg) {
        const nextFx = patchPostFx(map.postFx, postFxArg);
        if (nextFx.preset === "none") delete map.postFx;
        else map.postFx = nextFx;
      }
      let indoorWeatherNote: string | undefined;
      if (effectiveWeather && (effectiveWeather.weather === "rain" || effectiveWeather.weather === "snow" || effectiveWeather.weather === "storm")) {
        const isIndoorRoom = map.climate?.mode === "indoor"
          || /(?:실내|내부|객잔|카페|찻집|연습실|사무실|편의점|도서관|선장실|킷사텐|연회장|재즈\s*바|라운지|관측실|포장마차\s*내부)/iu.test(map.name ?? "");
        if (isIndoorRoom) {
          indoorWeatherNote = `실내 맵(「${map.name || map.id}」)에는 야외 강수(${effectiveWeather.weather})가 바닥 위로 새지 않도록 weather:"none" 으로 보정했습니다(빗소리는 BGS·창문 연출로 표현).`;
          effectiveWeather = { kind: "setWeather", weather: "none", intensity: 0, transitionMs: effectiveWeather.transitionMs ?? 300 };
        }
      }
      const casters = (map.structurePlacements?.length ?? 0) + (map.doodadGroups?.length ?? 0);
      const lock = activeToolLockRegion(draft);
      const lockPos = lock && lock.mapId === map.id ? { x: lock.x, y: lock.y } : { x: 0, y: 0 };
      const moodEventId = effectiveWeather ? upsertSceneMoodAutoEvent(map, [effectiveWeather], lockPos) : undefined;
      return {
        summary: `${map.name} 분위기 설정${comboId ? ` [콤보: ${CINEMATIC_COMBO_PRESETS[comboId].label}]` : ""} — ${effectiveWeather ? `날씨 ${effectiveWeather.weather}` : "날씨 유지"}, ${lighting || map.defaultLighting ? `ambient ${(lighting ?? map.defaultLighting)!.ambient.toFixed(2)}` : "조명 유지"}${map.sunlight && (sun || comboId) ? `, 태양 그림자 방향 ${map.sunlight.azimuth}°·고도 ${map.sunlight.altitude}°${casters ? "" : " (이 맵엔 그림자를 던질 집·나무 기록이 없다 — 마을·숲 도구로 지은 맵에서 보인다)"}` : ""}${postFxArg || comboId ? `, 후처리 ${map.postFx ? POST_FX_PRESETS[map.postFx.preset].label : "없음(원본)"}` : ""}`,
        ...(indoorWeatherNote ? { warnings: [indoorWeatherNote] } : {}),
        data: { mapId: map.id, applyMode, combo: comboId, weatherKind: effectiveWeather?.weather, lightCount: (lighting ?? map.defaultLighting)?.sources.length ?? 0, postFxPreset: map.postFx?.preset ?? "none", eventIds: moodEventId ? [moodEventId] : [] },
      };
    }

    let area = sceneMoodAreaArg(args.lighting);
    const lock = activeToolLockRegion(draft);
    if (lock && lock.mapId === map.id) {
      const x0 = Math.max(area.x, lock.x), y0 = Math.max(area.y, lock.y);
      const x1 = Math.min(area.x + area.w, lock.x + lock.width), y1 = Math.min(area.y + area.h, lock.y + lock.height);
      if (x1 <= x0 || y1 <= y0) throw new ToolError(`lighting.area 가 선택 잠금 영역 (${lock.x},${lock.y}) ${lock.width}×${lock.height} 밖입니다.`, { code: "out-of-lock-region", mapId: map.id });
      area = { x: x0, y: y0, w: x1 - x0, h: y1 - y0 };
    }
    assertAreaInMap(map, area);
    const commands = [
      ...(weather ? [weather] : []),
      ...(lighting ? lightingCommands(lighting.ambient, lighting.color, lighting.sources) : []),
    ];
    const eventIds: string[] = [];
    const skipped: Array<{ x: number; y: number }> = [];
    let skippedCount = 0;
    const perimeterOnly = area.w * area.h > 16;
    for (let y = area.y; y < area.y + area.h; y += 1) {
      for (let x = area.x; x < area.x + area.w; x += 1) {
        if (perimeterOnly && x > area.x && x < area.x + area.w - 1 && y > area.y && y < area.y + area.h - 1) continue;
        if (!isPassable(draft, map, x, y)) {
          skippedCount += 1;
          if (skipped.length < 5) skipped.push({ x, y });
          continue;
        }
        const id = genId("ev_scene_mood");
        map.events.push(sceneMoodTriggerEvent(id, x, y, commands));
        eventIds.push(id);
      }
    }
    return {
      summary: `${map.name} 분위기 트리거 ${eventIds.length}개 생성${perimeterOnly ? "(경계선 최적화)" : ""} — ${weather ? `날씨 ${weather.weather}` : "날씨 유지"}, ${lighting ? `ambient ${lighting.ambient.toFixed(2)}` : "조명 유지"}`,
      ...(skippedCount > 0 ? { warnings: [impassableCellsWarning(skippedCount, skipped)] } : {}),
      data: { mapId: map.id, applyMode, area, weatherKind: weather?.weather, lightCount: lighting?.sources.length ?? 0, eventIds, perimeterOnly },
    };
  },
};

/** when:{switchId} 가 달린 광원을 떼어 스위치별로 묶는다. 없는 스위치는 거절(오타로 영영 안 켜지는 빛을 막는다). */
function splitConditionalSources(
  draft: { readonly switches: ReadonlyArray<{ readonly id: string }> },
  value: unknown,
  applyMode: "map" | "event",
): { always: unknown; bySwitch: Map<string, LightSource[]> } {
  const bySwitch = new Map<string, LightSource[]>();
  if (!Array.isArray(value)) return { always: value, bySwitch };
  const always: unknown[] = [];
  value.forEach((entry, index) => {
    const when = entry && typeof entry === "object" ? (entry as Record<string, unknown>).when : undefined;
    if (when === undefined) { always.push(entry); return; }
    const switchId = when && typeof when === "object" ? (when as Record<string, unknown>).switchId : undefined;
    if (typeof switchId !== "string" || !switchId.trim()) {
      throw new ToolError(`sources[${index}].when 은 {switchId} 입니다.`, { code: "lighting-source" });
    }
    if (applyMode !== "map") throw new ToolError(`sources[${index}].when 은 applyMode 'map' 에서만 씁니다.`, { code: "lighting-source" });
    if (!draft.switches.some((sw) => sw.id === switchId)) {
      throw new ToolError(`sources[${index}].when.switchId 스위치가 없습니다: ${switchId}. 먼저 스위치를 만드세요.`, { code: "lighting-source" });
    }
    const { when: _when, ...rest } = entry as Record<string, unknown>;
    const list = bySwitch.get(switchId) ?? [];
    list.push(normalizeLightSource(sourceArg(rest, `sources[${index}]`)));
    bySwitch.set(switchId, list);
  });
  return { always, bySwitch };
}

/**
 * 스위치 조건 광원 — 맵 조명은 맵에 들 때마다 기본값으로 돌아가므로, 그 스위치가 켜진 동안 도는 투명 병렬 이벤트가
 * 들 때마다 광원을 다시 붙인다(한 번 붙이고 오래 기다려 같은 빛을 거듭 붙이지 않는다). 같은 맵·스위치로 다시 부르면 덮어쓴다.
 */
function upsertConditionalLightEvents(map: GameMapLike, bySwitch: ReadonlyMap<string, readonly LightSource[]>, pos: { readonly x: number; readonly y: number } = { x: 0, y: 0 }): string[] {
  const ids: string[] = [];
  for (const [switchId, sources] of bySwitch) {
    const id = `ev_light_when_${sanitizeId(switchId)}`;
    const base = { graphic: { transparent: true }, priority: "below" as const, overlapForbidden: false, animationType: "fixedGraphic" as const, movement: PASSIVE };
    const event: GameEvent = {
      id, name: `조건 광원 · ${switchId}`, x: pos.x, y: pos.y, trigger: { kind: "parallel" }, commands: [],
      pages: [
        { ...base, id: `${id}_off`, name: "꺼짐", conditions: [], trigger: { kind: "action" }, commands: [] },
        {
          ...base, id: `${id}_on`, name: "켜짐", conditions: [{ kind: "switch", switchId, value: true }], trigger: { kind: "parallel" },
          commands: [...sources.map((source): Command => ({ kind: "addLight", source })), { kind: "wait", ms: 600000 } as unknown as Command],
        },
      ],
    } as GameEvent;
    const index = map.events.findIndex((entry) => entry.id === id);
    if (index >= 0) map.events[index] = event;
    else map.events.push(event);
    ids.push(id);
  }
  return ids;
}

function impassableCellsWarning(count: number, cells: readonly { x: number; y: number }[]): string {
  return `통행 불가 칸 ${count}개를 건너뛰었습니다: ${cells.map(({ x, y }) => `(${x}, ${y})`).join(", ")}`;
}

function lightingCommands(ambient: number, color: string | undefined, sources: readonly LightSource[]): Command[] {
  return [
    { kind: "setLighting", ambient, ...(color ? { color } : {}) },
    ...sources.map((source): Command => ({ kind: "addLight", source })),
  ];
}

function sceneMoodTriggerEvent(id: string, x: number, y: number, commands: readonly Command[]): GameEvent {
  return {
    id,
    x,
    y,
    trigger: { kind: "playerTouch" },
    commands: [],
    pages: [
      {
        id: `${id}_page`,
        name: "분위기 영역",
        conditions: [],
        graphic: { transparent: true },
        trigger: { kind: "playerTouch" },
        priority: "below",
        overlapForbidden: false,
        animationType: "fixedGraphic",
        movement: PASSIVE,
        commands: [...commands],
      },
    ],
  };
}

function upsertSceneMoodAutoEvent(map: GameMapLike, commands: readonly Command[], pos: { readonly x: number; readonly y: number } = { x: 0, y: 0 }): string {
  const id = `ev_scene_mood_${sanitizeId(map.id)}`;
  const event = sceneMoodAutoEvent(id, commands, pos);
  const index = map.events.findIndex((entry) => entry.id === id);
  if (index >= 0) map.events[index] = event;
  else map.events.push(event);
  return id;
}

type GameMapLike = {
  readonly id: string;
  readonly width: number;
  readonly height: number;
  events: GameEvent[];
};

function sceneMoodAutoEvent(id: string, commands: readonly Command[], pos: { readonly x: number; readonly y: number } = { x: 0, y: 0 }): GameEvent {
  return {
    id,
    x: pos.x,
    y: pos.y,
    trigger: { kind: "auto" },
    commands: [],
    pages: [
      {
        id: `${id}_page`,
        name: "맵 분위기",
        conditions: [],
        graphic: { transparent: true },
        trigger: { kind: "auto" },
        priority: "below",
        overlapForbidden: false,
        animationType: "fixedGraphic",
        movement: PASSIVE,
        commands: [...commands],
      },
    ],
  };
}

function lightingTriggerEvent(id: string, x: number, y: number, commands: readonly Command[]): GameEvent {
  return {
    id,
    x,
    y,
    trigger: { kind: "playerTouch" },
    commands: [],
    pages: [
      {
        id: `${id}_page`,
        name: "조명 영역",
        conditions: [],
        graphic: { transparent: true },
        trigger: { kind: "playerTouch" },
        priority: "below",
        overlapForbidden: false,
        animationType: "fixedGraphic",
        movement: PASSIVE,
        commands: [...commands],
      },
    ],
  };
}

function sourceArgs(value: unknown): LightSource[] {
  if (value === undefined) return [];
  if (!Array.isArray(value)) throw new ToolError("sources는 배열이어야 합니다.", { code: "lighting-sources" });
  return value.map((entry, index) => normalizeLightSource(sourceArg(entry, `sources[${index}]`)));
}

function lightingStateArg(value: unknown): ReturnType<typeof normalizeLightingState> | undefined {
  if (value === undefined) return undefined;
  if (typeof value !== "object" || value === null || Array.isArray(value)) {
    throw new ToolError("lighting은 객체여야 합니다.", { code: "scene-mood-lighting" });
  }
  const record = value as Record<string, unknown>;
  return normalizeLightingState({
    ambient: numberArg(record.ambient, "lighting.ambient"),
    ...(typeof record.color === "string" && record.color.trim() ? { color: record.color.trim() } : {}),
    sources: sourceArgs(record.sources),
    ...lightingLookArgs(record, "lighting."),
  });
}

/** blend·vignette 인자 — 모르는 섞기 이름은 조용히 넘기지 않는다. */
function lightingLookArgs(record: Record<string, unknown>, prefix = ""): Pick<LightingState, "blend" | "vignette"> {
  const out: { blend?: LightingBlend; vignette?: number } = {};
  if (record.blend !== undefined) {
    if (record.blend !== "over" && record.blend !== "multiply") {
      throw new ToolError(`${prefix}blend 는 'over' 또는 'multiply' 입니다.`, { code: "invalid-args" });
    }
    if (record.blend === "multiply") out.blend = "multiply";
  }
  if (record.vignette !== undefined) out.vignette = numberArg(record.vignette, `${prefix}vignette`);
  return out;
}

function weatherCommandArg(value: unknown): Extract<Command, { kind: "setWeather" }> | undefined {
  if (value === undefined) return undefined;
  if (typeof value !== "object" || value === null || Array.isArray(value)) {
    throw new ToolError("weather는 객체여야 합니다.", { code: "scene-mood-weather" });
  }
  const record = value as Record<string, unknown>;
  const kind = weatherKindArg(record.kind);
  const intensity = record.intensity === undefined ? undefined : clamp01(numberArg(record.intensity, "weather.intensity"));
  const transitionMs = record.transitionMs === undefined ? undefined : Math.max(0, Math.round(numberArg(record.transitionMs, "weather.transitionMs")));
  return {
    kind: "setWeather",
    weather: kind,
    ...(intensity !== undefined ? { intensity } : {}),
    ...(transitionMs !== undefined ? { transitionMs } : {}),
  };
}

function weatherKindArg(value: unknown): WeatherKind {
  const raw = typeof value === "string" ? value.trim().toLowerCase() : "";
  if (raw === "none" || raw === "rain" || raw === "storm" || raw === "snow" || raw === "fog" || raw === "meteor" || raw === "petals") return raw;
  if (raw === "mist" || raw === "haze" || raw === "cloud") return "fog";
  if (raw === "ash" || raw === "embers" || raw === "leaves" || raw === "blossom" || raw === "dust") return "petals";
  if (raw === "drizzle" || raw === "shower") return "rain";
  if (raw === "blizzard") return "snow";
  throw new ToolError("weather.kind는 none/rain/storm/snow/fog/meteor/petals 중 하나여야 합니다.", { code: "scene-mood-weather-kind" });
}

function sceneMoodAreaArg(lighting: unknown): Rect {
  if (typeof lighting !== "object" || lighting === null || Array.isArray(lighting)) {
    throw new ToolError("applyMode='event'에는 lighting.area:{x,y,w,h}가 필요합니다.", { code: "scene-mood-area" });
  }
  return rectArg((lighting as Record<string, unknown>).area, "lighting.area");
}

function sourceArg(value: unknown, label: string): LightSource {
  if (typeof value !== "object" || value === null || Array.isArray(value)) {
    throw new ToolError(`${label}는 객체여야 합니다.`, { code: "lighting-source" });
  }
  const record = value as Record<string, unknown>;
  const id = typeof record.id === "string" && record.id.trim() ? record.id.trim() : genId("light");
  return {
    id,
    // at 을 빼고 x·y(또는 eventId)를 광원에 바로 쓴 꼴도 받는다 — 조수가 8번 연달아 이 꼴로 거절당했다(2026-10-25 G21).
    at: lightAnchorArg(record.at === undefined && (typeof record.eventId === "string" || (record.x !== undefined && record.y !== undefined)) ? (typeof record.eventId === "string" ? { eventId: record.eventId } : { x: record.x, y: record.y }) : record.at, `${label}.at`),
    radius: numberArg(record.radius, `${label}.radius`),
    ...(record.intensity !== undefined ? { intensity: numberArg(record.intensity, `${label}.intensity`) } : {}),
    ...(typeof record.color === "string" && record.color.trim() ? { color: record.color.trim() } : {}),
    ...(record.flicker === true ? { flicker: true } : {}),
    ...(record.cone !== undefined ? { cone: coneArg(record.cone, `${label}.cone`) } : {}),
    ...(record.edge === "hard" ? { edge: "hard" as const } : {}),
  };
}

/** 부채꼴 빛 {degrees, facing?} — 이벤트 앵커면 그 이벤트가 보는 쪽으로 돈다(경비 등불 시야). */
function coneArg(value: unknown, label: string): NonNullable<LightSource["cone"]> {
  const record = typeof value === "number" ? { degrees: value } : value;
  if (typeof record !== "object" || record === null || Array.isArray(record)) throw new ToolError(`${label}는 {degrees:20~180, facing?} 입니다.`, { code: "lighting-source" });
  const r = record as Record<string, unknown>;
  const degrees = Number(r.degrees);
  if (!Number.isFinite(degrees) || degrees < 20 || degrees > 180) throw new ToolError(`${label}.degrees 는 20~180 입니다.`, { code: "lighting-source" });
  const facing = r.facing;
  if (facing !== undefined && facing !== "up" && facing !== "down" && facing !== "left" && facing !== "right") throw new ToolError(`${label}.facing 은 up/down/left/right 입니다.`, { code: "lighting-source" });
  return { degrees, ...(facing ? { facing } : {}) };
}

function lightAnchorArg(value: unknown, label: string): LightSourceAnchor {
  if (value === "player") return "player";
  if (typeof value !== "object" || value === null || Array.isArray(value)) {
    throw new ToolError(`${label}는 {kind:'player'}, {x,y}, {eventId} 중 하나여야 합니다(받은 값 ${JSON.stringify(value) ?? "없음"}). 예: sources:[{at:{kind:'player'},radius:4}, {at:{x:7,y:8},radius:3,color:'#ff9944'}, {at:{eventId:'ev_candle'},radius:2}].`, { code: "lighting-anchor" });
  }
  const record = value as Record<string, unknown>;
  if (record.kind === "player" || record.target === "player") return "player";
  if (typeof record.eventId === "string") return { eventId: record.eventId };
  return { x: Math.trunc(numberArg(record.x, `${label}.x`)), y: Math.trunc(numberArg(record.y, `${label}.y`)) };
}

function rectArg(value: unknown, label: string): Rect {
  if (typeof value !== "object" || value === null || Array.isArray(value)) {
    throw new ToolError("applyMode='event'에는 area:{x,y,w,h}가 필요합니다.", { code: "lighting-area" });
  }
  const record = value as Record<string, unknown>;
  return {
    x: Math.trunc(numberArg(record.x, `${label}.x`)),
    y: Math.trunc(numberArg(record.y, `${label}.y`)),
    w: Math.max(1, Math.trunc(numberArg(record.w ?? record.width, `${label}.w`))),
    h: Math.max(1, Math.trunc(numberArg(record.h ?? record.height, `${label}.h`))),
  };
}

function assertAreaInMap(map: { readonly id: string; readonly width: number; readonly height: number }, area: Rect): void {
  for (let y = area.y; y < area.y + area.h; y += 1) {
    for (let x = area.x; x < area.x + area.w; x += 1) {
      if (x < 0 || y < 0 || x >= map.width || y >= map.height) {
        throw new ToolError(`area가 맵 밖입니다: (${x}, ${y})`, { code: "lighting-area-out-of-bounds", mapId: map.id, x, y });
      }
    }
  }
}

function numberArg(value: unknown, label: string): number {
  if (typeof value !== "number" || !Number.isFinite(value)) {
    throw new ToolError(`${label} 숫자가 필요합니다.`, { code: "lighting-number" });
  }
  return value;
}

function clamp01(value: number): number {
  if (!Number.isFinite(value)) return 0;
  return Math.max(0, Math.min(1, value));
}

function sanitizeId(value: string): string {
  return value.replace(/[^a-z0-9_-]/gi, "_");
}

export const LIGHTING_TOOLS: readonly ToolDefinition[] = [setLightingVolume, setSceneMood];
