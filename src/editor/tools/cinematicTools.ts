import { animaticResourceIds, retimeOpeningAnimatic, validateOpeningAnimatic } from "@/project/openingAnimatic";
import { openingMapViewMapId } from "@/project/openingMapView";
import { parseCinematicPresentation, CINEMATIC_PRESENTATION_PRESETS, CINEMATIC_TEXT_ANIMATIONS, CINEMATIC_ENTRANCES, CINEMATIC_TEXT_SIZE_MIN, CINEMATIC_TEXT_SIZE_MAX } from '@/project/cinematicPresentation';
import { validateGameOverSettings } from "@/project/io/shapeDatabaseFields";
import { parseCinematicDirection } from '@/project/cinematicDirection';
// editor/tools/cinematicTools.ts
// 오프닝 시네마틱(system.opening)의 AI 저작면. DB 「오프닝」 탭과 같은 레코드를 쓰므로
// 런타임(새 게임 시작 전 재생)이 그대로 소비한다.
import {
  CINEMATIC_DURATION_MAX_MS,
  CINEMATIC_SCENE_LIMIT,
  normalizeCinematicSequence,
  normalizeGameOverSettings,
  gameOverOutcome,
  type CinematicMotion,
  type CinematicScene,
  type CinematicSequence,
  type GameOverSettings,
  keepOpeningStage,
} from "@/project/cinematicSettings";
import { listDatabaseResourceOptions, type DatabaseResourcePickerKind } from "@/editor/resourceOptions";
import { findOpeningStillMood, unsuitableOpeningStillMessage } from "@/assets/openingStillMoods";
import { findCharsetAsset } from "@/assets/charsetCatalog";
import type { Project } from "@/project/types";
import { openingAuthoringStatus } from "@/project/openingAuthoringStatus";
import { reviewOpeningAuthoring } from "@/project/openingAuthoringReview";
import { resolveAssetResourceUrl } from "@/assets/generatedAssetResourceResolver";
import { ToolError, type JsonSchema, type ToolDefinition, type ToolExecResult } from "./types";
import { imageGenerationHandoffRefusedError, imageGenerationUnavailableError } from "@/editor/imageGenerationNotice";

const OPENING_MEDIA_KINDS = ["image", "movie", "sound", "music", "charset"] as const;
type OpeningMediaKind = (typeof OPENING_MEDIA_KINDS)[number];

const MEDIA_KIND_LABEL: Record<OpeningMediaKind, string> = {
  image: "이미지",
  movie: "영상",
  sound: "내레이션 음성·효과음",
  music: "배경음악",
  charset: "캐릭터 칩(24×32 보행 스프라이트)",
};

/**
 * 모델이 보는 kind 와 피커 카탈로그의 대응. 그림은 시네마틱 스틸 카탈로그(배경화·타이틀 아트가 앞,
 * 아이템 아이콘은 호환용 꼬리)를 쓴다 — DB 「오프닝」 탭이 보는 목록과 같아야 한다.
 */
const PICKER_KIND: Record<OpeningMediaKind, DatabaseResourcePickerKind> = {
  image: "still",
  movie: "movie",
  sound: "sound",
  music: "music",
  charset: "charset",
};

const MOTIONS: readonly CinematicMotion[] = ["none", "fade", "pan", "zoom"];
const MEDIA_RESULT_LIMIT_MAX = 200;

const OPENING_FIELD_NAMES = [
  "id", "kind", "narration", "narrationAudioResourceId", "durationMs", "resourceId", "motion", "composition", "direction", "presentation",
] as const;

function requireRecord(value: unknown, label: string): Record<string, unknown> {
  if (!value || typeof value !== "object" || Array.isArray(value)) {
    throw new ToolError(`${label}은 객체여야 합니다.`, { code: "invalid-args" });
  }
  return value as Record<string, unknown>;
}

function catalogIds(project: Project, kind: OpeningMediaKind): string[] {
  return listDatabaseResourceOptions(PICKER_KIND[kind], project).map(entry => entry.id);
}

/** 스틸 후보의 성격 표시 — 모델이 전체화면 연출에 아이템 아이콘을 고르지 않게 한다. */
function stillGrouper(project: Project): (id: string) => string {
  const backdrops = new Set(listDatabaseResourceOptions("backdrop", project).map(entry => entry.id));
  const titles = new Set(listDatabaseResourceOptions("title", project).map(entry => entry.id));
  const icons = new Set(listDatabaseResourceOptions("image", project).map(entry => entry.id));
  return id => findOpeningStillMood(id)?.suitableForOpening === false ? "참고 이미지(오프닝 부적합)"
    : findOpeningStillMood(id) || backdrops.has(id) ? "배경화"
    : titles.has(id) ? "타이틀 아트"
      : icons.has(id) ? "아이콘(작음·전체화면 부적합)" : "그림";
}

/** kind별 피커 카탈로그 조회 — 한 호출 안에서 종류별로 한 번만 만든다(카탈로그 스캔이 수백 개 id를 돈다). */
export function catalogLookup(project: Project): (kind: OpeningMediaKind, id: string) => boolean {
  const cache = new Map<OpeningMediaKind, Set<string>>();
  return (kind, id) => {
    let ids = cache.get(kind);
    if (!ids) {
      ids = new Set(catalogIds(project, kind));
      cache.set(kind, ids);
    }
    return ids.has(id);
  };
}

function sceneKind(value: unknown, index: number): CinematicScene["kind"] {
  if (value === "text" || value === "image" || value === "video" || value === "animatic") return value;
  throw new ToolError(
    `scenes[${index}].kind는 text/image/video/animatic 중 하나여야 합니다: ${JSON.stringify(value)}`,
    { code: "invalid-args" },
  );
}

function sceneDuration(value: unknown, index: number): number {
  if (value === undefined) return 0;
  if (typeof value !== "number" || !Number.isSafeInteger(value) || value < 0 || value > CINEMATIC_DURATION_MAX_MS) {
    throw new ToolError(
      `scenes[${index}].durationMs는 0~${CINEMATIC_DURATION_MAX_MS} 사이의 정수여야 합니다(0은 확인 입력/영상 끝까지).`,
      { code: "invalid-args" },
    );
  }
  return value;
}

function sceneNarration(value: unknown, index: number): string {
  if (value === undefined) return "";
  if (typeof value !== "string") {
    throw new ToolError(`scenes[${index}].narration은 문자열이어야 합니다.`, { code: "invalid-args" });
  }
  // 모델이 줄바꿈을 한 번 더 이스케이프해 「\\n」 두 글자로 보냈다 — 오프닝에 「밤.\n불의의」 가 그대로 떴다
  // (추리 도그푸딩 gen). 오프닝 서술에 글자 그대로의 백슬래시-n 을 쓸 이유는 없다.
  return value.replace(/\\r\\n|\\n/gu, "\n");
}

function resolveResourceId(
  project: Project,
  kind: OpeningMediaKind,
  raw: unknown,
  index: number,
  field: "resourceId" | "narrationAudioResourceId" | "direction.soundResourceId" | "direction.sounds.resourceId" | "direction.layers.resourceId",
  isKnown: (kind: OpeningMediaKind, id: string) => boolean,
): string {
  // Optional voice pickers and several model transports serialize no selection as "".
  if (field === 'narrationAudioResourceId' && typeof raw === 'string' && !raw.trim()) return '';
  if (typeof raw !== "string" || raw.trim().length === 0) {
    throw new ToolError(
      `scenes[${index}].${field}는 비어 있지 않은 리소스 id여야 합니다.`,
      { code: "invalid-args" },
    );
  }
  const id = raw.trim();
  if (!isKnown(kind, id)) {
    const candidates = catalogIds(project, kind).slice(0, 20).join(", ");
    throw new ToolError(
      `scenes[${index}].${field} id를 프로젝트에서 찾을 수 없습니다: ${id}. `
      + `list_opening_media(kind:"${kind}")로 ${MEDIA_KIND_LABEL[kind]} 후보를 확인하세요.`
      + (candidates ? ` 현재 후보: ${candidates}` : ""),
      { code: "resource-not-found" },
    );
  }
  return id;
}

function normalizeScene(project: Project, raw: unknown, index: number, isKnown: (kind: OpeningMediaKind, id: string) => boolean): CinematicScene {
  const scene = requireRecord(raw, `scenes[${index}]`);
  for (const key of Object.keys(scene)) {
    if (!(OPENING_FIELD_NAMES as readonly string[]).includes(key)) {
      throw new ToolError(`scenes[${index}].${key}는 지원하지 않는 필드입니다.`, { code: "invalid-args" });
    }
  }

  const kind = sceneKind(scene.kind, index);
  // 장면 종류에 쓰이지 않는 칸이 「안 움직임」 값이면 거부하지 않고 뺀다. gpt-6.1-sol 은 선택 칸을 다 채워
  // text 장면에도 motion:"none"·direction:{layers:[]…} 을 보내고 같은 거부를 반복했다(2026-10-07 장르 시험, 9회).
  // 실제로 움직임을 담은 값은 지금처럼 거부한다 — 그림 장면을 텍스트로 잘못 고른 것일 수 있다.
  const inert = (key: "motion" | "direction" | "resourceId") => {
    const value = scene[key];
    if (value === undefined) return false;
    if (key === "motion") return value === "none";
    if (key === "resourceId") return value === "";
    const layers = (value as { layers?: unknown[] } | null)?.layers;
    return !Array.isArray(layers) || layers.length === 0;
  };
  const unused = kind === "text" ? ["resourceId", "motion", "direction"] as const
    : kind === "video" ? ["motion", "direction"] as const
    : kind === "animatic" ? ["resourceId", "motion"] as const : [] as const;
  for (const key of unused) if (inert(key)) delete (scene as Record<string, unknown>)[key];
  const id = scene.id === undefined ? `opening-scene-${index + 1}` : scene.id;
  if (typeof id !== "string" || id.trim().length === 0) {
    throw new ToolError(`scenes[${index}].id는 비어 있을 수 없습니다.`, { code: "invalid-args" });
  }

  const narration = sceneNarration(scene.narration, index);
  const durationMs = sceneDuration(scene.durationMs, index);
  const narrationAudioResourceId = scene.narrationAudioResourceId === undefined
    ? undefined
    : resolveResourceId(project, "sound", scene.narrationAudioResourceId, index, "narrationAudioResourceId", isKnown);
  let presentation;
  if (scene.presentation !== undefined) {
    try { presentation = parseCinematicPresentation(scene.presentation); }
    catch (error) { throw new ToolError(error instanceof Error ? error.message : String(error), { code: 'invalid-args' }); }
  }
  const common = {
    id: id.trim(),
    narration,
    durationMs,
    ...(narrationAudioResourceId ? { narrationAudioResourceId } : {}),
    ...(presentation ? { presentation } : {}),
  };

  if (kind === "animatic") {
    let composition = scene.composition;
    let effectiveDurationMs = durationMs;
    const isAliasObject = composition && typeof composition === 'object' && !Array.isArray(composition)
      && Object.keys(composition as Record<string, unknown>).length === 1
      && typeof (composition as Record<string, unknown>).shotId === 'string';
    const isEmptyComposition = composition === undefined || (composition && typeof composition === 'object' && !Array.isArray(composition) && Object.keys(composition as Record<string, unknown>).length === 0);
    if (isAliasObject || isEmptyComposition) {
      const sourceId = isAliasObject ? String((composition as Record<string, unknown>).shotId) : common.id;
      const source = project.system.opening?.scenes.find(candidate => candidate.kind === 'animatic' && candidate.id === sourceId);
      if (!source || source.kind !== 'animatic') throw new ToolError(`animatic shotId를 찾을 수 없습니다: ${sourceId}`, { code: 'scene-not-found' });
      if (scene.durationMs === undefined || effectiveDurationMs === 0) effectiveDurationMs = source.durationMs;
      composition = effectiveDurationMs !== source.durationMs && source.durationMs > 0 && effectiveDurationMs > 0
        ? retimeOpeningAnimatic(source.composition, source.durationMs, effectiveDurationMs)
        : structuredClone(source.composition);
    }
    try { validateOpeningAnimatic(composition, effectiveDurationMs); } catch (error) { throw new ToolError(String(error), { code: "invalid-args" }); }
    if (scene.resourceId !== undefined || scene.motion !== undefined) throw new ToolError("animatic은 composition을 사용합니다.", { code: "invalid-args" });
    for (const layer of composition.layers) {
      if (layer.kind !== 'image') continue;
      if (!hasOpeningImage(project, layer.resourceId!)) throw new ToolError("그림 리소스 없음: " + layer.resourceId, { code: "resource-not-found" });
      if (layer.role === 'background') rejectCharacterSheet(project, layer.resourceId, `레이어 ${layer.id}`);
      const banned = layer.role === 'background' ? unsuitableOpeningStillMessage(layer.resourceId!, `레이어 ${layer.id}`) : null;
      if (banned) throw new ToolError(banned, { code: "invalid-args" });
    }
    for (const cue of composition.audioCues ?? []) if (!isKnown('sound', cue.resourceId) && !isKnown('music', cue.resourceId)) throw new ToolError("오디오 큐 리소스 없음: " + cue.resourceId, { code: "resource-not-found" });
    return { ...common, durationMs: effectiveDurationMs, kind: "animatic", composition: structuredClone(composition) };
  }
  if (scene.composition !== undefined) throw new ToolError("composition은 animatic 전용입니다.", { code: "invalid-args" });
  if (kind === "text") {
    for (const forbidden of ["resourceId", "motion", "direction"] as const) {
      if (scene[forbidden] !== undefined) {
        throw new ToolError(
          `scenes[${index}]는 텍스트 장면이라 ${forbidden}를 가질 수 없습니다. 그림/영상은 kind를 image/video로 두세요.`,
          { code: "invalid-args" },
        );
      }
    }
    return { ...common, kind: "text" };
  }

  // 「게임 속 맵 그대로」(map-view:<mapId>)는 애니메틱 레이어 전용이다 — 그림 장면(kind:image)의 플레이어는 이 id 를 URL 로 못 바꿔
  // 오프닝이 빈 장면으로 멈췄다(2026-10-26 hf2-school-claude-j80: shot_classroom 이 map-view 그림 장면으로 저장됨).
  const directionLayers = (scene.direction as { layers?: unknown } | null | undefined)?.layers;
  const mapViewIds: unknown[] = [scene.resourceId, ...(Array.isArray(directionLayers) ? directionLayers.map((layer: { resourceId?: unknown } | null) => layer?.resourceId) : [])];
  const mapViewId = mapViewIds.find((id): id is string => typeof id === "string" && openingMapViewMapId(id) !== undefined);
  if (mapViewId !== undefined) {
    throw new ToolError(
      `scenes[${index}]의 '${mapViewId}' 는 게임 맵을 그대로 쓰는 배경이라 애니메틱 장면에서만 그려집니다. `
      + `create_opening_animatic_shot 으로 샷을 만들고 place_opening_background{shotId, layerId:'bg', mapId:'${openingMapViewMapId(mapViewId)}', focus:{x,y}} 로 깐 뒤 그 shotId 를 장면에 넣으세요.`,
      { code: "invalid-args" },
    );
  }
  if (kind === "image") rejectCharacterSheet(project, typeof scene.resourceId === "string" ? scene.resourceId.trim() : undefined, `scenes[${index}].resourceId`);
  const resourceId = resolveResourceId(project, kind === "video" ? "movie" : "image", scene.resourceId, index, "resourceId", isKnown);
  if (kind === "video") {
    if (scene.motion !== undefined || scene.direction !== undefined) {
      throw new ToolError(`scenes[${index}]는 영상 장면이라 motion을 가질 수 없습니다(움직임은 image 전용).`, { code: "invalid-args" });
    }
    return { ...common, kind: "video", resourceId };
  }

  const motion = scene.motion === undefined ? "none" : scene.motion;
  if (!MOTIONS.includes(motion as CinematicMotion)) {
    throw new ToolError(`scenes[${index}].motion은 ${MOTIONS.join("/")} 중 하나여야 합니다.`, { code: "invalid-args" });
  }
  try {
    const direction = scene.direction === undefined ? undefined : parseCinematicDirection(scene.direction);
    if (direction?.soundResourceId) resolveResourceId(project, 'sound', direction.soundResourceId, index, 'direction.soundResourceId', isKnown);
    for (const cue of direction?.sounds ?? []) resolveResourceId(project, 'sound', cue.resourceId, index, 'direction.sounds.resourceId', isKnown);
    for (const layer of direction?.layers ?? []) resolveResourceId(project, 'image', layer.resourceId, index, 'direction.layers.resourceId', isKnown);
    return { ...common, kind: "image", resourceId, motion: motion as CinematicMotion, ...(direction ? { direction } : {}) };
  } catch (error) {
    if (error instanceof ToolError) throw error;
    throw new ToolError(`scenes[${index}].direction: ${error instanceof Error ? error.message : String(error)}`, { code: 'invalid-args' });
  }
}

/** 「false」「true」 글자로 온 켜고 끄기를 참거짓으로(싼 모델이 자주 글자로 보낸다). */
function looseBoolean(value: unknown): unknown {
  if (typeof value !== "string") return value;
  const text = value.trim().toLowerCase();
  return text === "true" || text === "on" || text === "켜기" ? true : text === "false" || text === "off" || text === "끄기" ? false : value;
}

function buildSequence(project: Project, args: Record<string, unknown>): { sequence: CinematicSequence; warnings: string[] } {
  const existing = project.system.opening;
  // scenes 를 빼면 지금 장면을 그대로 두고 켜고 끄기·음악만 바꾼다 — {enabled:false} 한 줄로 오프닝을 끄는 것이 가장 흔한 호출인데
  // scenes 가 필수라 거절됐다(2026-10-28 argon 방탈출: 같은 인자 모양 오류 7번, 기본 왕국 오프닝이 그대로 출하). 장면 하나를 객체로 보내도 받는다.
  const scenesGiven = args.scenes !== undefined && args.scenes !== null;
  const rawScenes: unknown = !scenesGiven ? undefined : Array.isArray(args.scenes) ? args.scenes : typeof args.scenes === "object" ? [args.scenes] : args.scenes;
  if (scenesGiven && !Array.isArray(rawScenes)) {
    throw new ToolError("scenes는 장면 배열이어야 합니다 — 끄기만 하려면 {enabled:false}, 장면은 scenes:[{kind:\"text\", narration:\"…\"}].", { code: "invalid-args" });
  }
  if (!Array.isArray(rawScenes) && !existing && looseBoolean(args.enabled) !== false) {
    throw new ToolError("오프닝 장면이 아직 없습니다 — 끄려면 {enabled:false}, 만들려면 scenes:[{kind:\"text\", narration:\"…\", durationMs:4000}] 를 줍니다.", { code: "invalid-args" });
  }
  if (Array.isArray(rawScenes) && rawScenes.length > CINEMATIC_SCENE_LIMIT) {
    throw new ToolError(
      `장면은 최대 ${CINEMATIC_SCENE_LIMIT}개까지 저장할 수 있습니다(요청 ${rawScenes.length}개).`,
      { code: "too-many-scenes" },
    );
  }
  for (const key of Object.keys(args)) {
    if (key !== "enabled" && key !== "skippable" && key !== "scenes" && key !== "musicResourceId") {
      throw new ToolError(`set_opening의 ${key}는 지원하지 않는 인자입니다.`, { code: "invalid-args" });
    }
  }

  const warnings: string[] = [];
  const isKnown = catalogLookup(project);
  const musicResourceId = resolveMusicId(project, args.musicResourceId, isKnown);
  const parsedScenes = Array.isArray(rawScenes) ? rawScenes.map((raw, index) => normalizeScene(project, raw, index, isKnown)) : undefined;
  const hasAnimatic = parsedScenes?.some(scene => scene.kind === 'animatic') ?? false;
  const scenes = !parsedScenes ? [...(existing?.scenes ?? [])] : hasAnimatic ? parsedScenes.filter(scene => scene.kind === 'animatic') : parsedScenes;
  if (parsedScenes && hasAnimatic && scenes.length !== parsedScenes.length) {
    warnings.push(`애니메틱 오프닝을 저장하면서 이전 그림책/확인 입력 장면 ${parsedScenes.length - scenes.length}개를 제거했습니다.`);
  }
  const ids = new Set<string>();
  for (const [index, scene] of scenes.entries()) {
    if (ids.has(scene.id)) {
      throw new ToolError(`scenes[${index}].id가 중복입니다: ${scene.id}`, { code: "duplicate-scene-id" });
    }
    ids.add(scene.id);
  }

  // enabled 를 빼고 새 장면을 주면 켠다 — 앞서 끈(또는 장면이 없던) 오프닝에 장면을 새로 지었는데 꺼진 채 남지 않게.
  const rawEnabled = looseBoolean(args.enabled);
  const enabled = rawEnabled === undefined
    ? (parsedScenes && parsedScenes.length > 0 && !(existing?.scenes.length) ? true : existing?.enabled ?? true)
    : rawEnabled;
  if (typeof enabled !== "boolean") {
    throw new ToolError("enabled는 true/false여야 합니다.", { code: "invalid-args" });
  }
  const rawSkippable = looseBoolean(args.skippable);
  const skippable = rawSkippable === undefined ? existing?.skippable ?? true : rawSkippable;
  if (typeof skippable !== "boolean") {
    throw new ToolError("skippable은 true/false여야 합니다.", { code: "invalid-args" });
  }

  // 인자를 생략하면 기존 배경음악을 유지하고, 빈 문자열이면 지운다(enabled/skippable 과 같은 규칙).
  const music = musicResourceId === undefined ? existing?.musicResourceId : musicResourceId;
  const sequence = normalizeCinematicSequence({
    ...(existing?.entry ? { entry: existing.entry } : {}),
    enabled,
    skippable,
    ...(music ? { musicResourceId: music } : {}),
    scenes,
  });
  if (!sequence.enabled && sequence.scenes.length > 0) {
    warnings.push("오프닝 사용이 꺼져 있어 실제 게임에서는 재생되지 않습니다. 재생하려면 enabled:true로 다시 저장하세요.");
  }
  return { sequence, warnings };
}

/**
 * 배경음악 id 검사. undefined 는 "건드리지 않음", 빈 문자열은 "비우기" — 둘을 구분해야
 * edit_opening(settings) 로 음악만 지울 수 있다.
 */
function resolveMusicId(
  project: Project,
  raw: unknown,
  isKnown: (kind: OpeningMediaKind, id: string) => boolean,
): string | undefined {
  if (raw === undefined) return undefined;
  if (typeof raw !== "string") {
    throw new ToolError("musicResourceId는 문자열이어야 합니다(빈 문자열은 배경음악 제거).", { code: "invalid-args" });
  }
  const id = raw.trim();
  if (!id) return "";
  if (!isKnown("music", id)) {
    const candidates = catalogIds(project, "music").slice(0, 10).join(", ");
    throw new ToolError(
      `musicResourceId를 배경음악 목록에서 찾을 수 없습니다: ${id}. `
      + `list_opening_media(kind:"music")로 확인하세요(효과음·영상 id는 배경음악이 아닙니다).`
      + (candidates ? ` 현재 후보: ${candidates}` : ""),
      { code: "resource-not-found" },
    );
  }
  return id;
}

function countByKind(sequence: CinematicSequence): string {
  const counts = new Map<CinematicScene["kind"], number>();
  for (const scene of sequence.scenes) counts.set(scene.kind, (counts.get(scene.kind) ?? 0) + 1);
  const label: Record<CinematicScene["kind"], string> = { text: "텍스트", image: "이미지", video: "영상", animatic: "애니메틱" };
  return [...counts.entries()].map(([kind, count]) => `${label[kind]} ${count}`).join("·");
}

const OPENING_SCENE_SCHEMA: JsonSchema = {
  type: "object",
  additionalProperties: false,
  required: ["kind"],
  properties: {
    id: { type: "string" },
    kind: { type: "string", enum: ["text", "image", "video", "animatic"] },
    narration: { type: "string" },
    durationMs: { type: "integer", minimum: 0, maximum: CINEMATIC_DURATION_MAX_MS },
    resourceId: { type: "string" },
    motion: { type: "string", enum: MOTIONS },
    composition: { type: "object" },
    narrationAudioResourceId: { type: "string", description: "음성 없음:빈 값." },
    presentation: {
      type: 'object', additionalProperties: false,
      properties: {
        preset: { type: 'string', enum: CINEMATIC_PRESENTATION_PRESETS },
        backgroundColor: { type: 'string', pattern: '^#[0-9a-fA-F]{6}$' },
        letterbox: { type: 'integer', minimum: 0, maximum: 20 },
        text: { type: 'object', additionalProperties: false, properties: {
          layout: { type: 'string', enum: ['center', 'bottom', 'bar', 'left', 'credits'] },
          font: { type: 'string', enum: ['serif', 'sans', 'pixel'] },
          size: { type: 'integer', minimum: CINEMATIC_TEXT_SIZE_MIN, maximum: CINEMATIC_TEXT_SIZE_MAX },
          color: { type: 'string', pattern: '^#[0-9a-fA-F]{6}$' },
          animation: { type: 'string', enum: CINEMATIC_TEXT_ANIMATIONS },
          delayMs: { type: 'integer', minimum: 0, maximum: 10000 },
          revealMs: { type: 'integer', minimum: 0, maximum: 10000 },
          exitMs: { type: 'integer', minimum: 0, maximum: 10000 },
        } },
        transition: { type: 'object', additionalProperties: false, properties: {
          enter: { type: 'string', enum: CINEMATIC_ENTRANCES },
          enterMs: { type: 'integer', minimum: 0, maximum: 5000 },
          exitMs: { type: 'integer', minimum: 0, maximum: 5000 },
        } },
      },
    },
    direction: {
      type: 'object', additionalProperties: false, properties: {
        layers: { type: 'array', maxItems: 4, items: {
          type: 'object', additionalProperties: false, required: ['resourceId', 'width', 'depth', 'easing', 'frames'], properties: {
            resourceId: { type: 'string' }, width: { type: 'number', minimum: 0.05, maximum: 1.5 },
            depth: { type: 'string', enum: ['background', 'foreground'] }, easing: { type: 'string', enum: ['linear', 'ease-in-out', 'ease-out'] },
            frames: { type: 'array', minItems: 2, maxItems: 8, items: { type: 'object', additionalProperties: false, required: ['at', 'x', 'y', 'scale', 'opacity', 'rotation'], properties: {
              at: { type: 'number', minimum: 0, maximum: 1 },
              x: { type: 'number', minimum: -0.5, maximum: 1.5 }, y: { type: 'number', minimum: -0.5, maximum: 1.5 },
              scale: { type: 'number', minimum: 0.1, maximum: 3 }, opacity: { type: 'number', minimum: 0, maximum: 1 }, rotation: { type: 'number', minimum: -180, maximum: 180 },
            } } },
          },
        } },
        camera: { type: 'object', additionalProperties: false, required: ['from', 'to'], properties: {
          from: { type: 'array', items: { type: 'number' }, minItems: 3, maxItems: 3 },
          to: { type: 'array', items: { type: 'number' }, minItems: 3, maxItems: 3 },
        } },
        transition: { type: 'object', additionalProperties: false, required: ['kind', 'durationMs'], properties: {
          kind: { type: 'string', enum: ['cut', 'dissolve', 'fade', 'flash', 'dither'] }, durationMs: { type: 'number', minimum: 0, maximum: 1000 },
        } },
        effects: { type: 'array', maxItems: 4, items: { type: 'object', additionalProperties: false, required: ['kind'], properties: {
          kind: { type: 'string', enum: ['godRays', 'motes', 'mist', 'glow'] }, intensity: { type: 'number', minimum: 0, maximum: 1.5 }, color: { type: 'string' },
          source: { type: 'array', items: { type: 'number', minimum: 0, maximum: 1 }, minItems: 2, maxItems: 2 },
          toward: { type: 'array', items: { type: 'number', minimum: 0, maximum: 1 }, minItems: 2, maxItems: 2 },
          region: { type: 'array', minItems: 3, maxItems: 8, items: { type: 'array', minItems: 2, maxItems: 2, items: { type: 'number', minimum: 0, maximum: 1 } } },
          spread: { type: 'number', minimum: 0.01, maximum: 0.5 }, speed: { type: 'number', minimum: 0, maximum: 2 },
        } } },
        soundResourceId: { type: 'string' },
        sounds: { type: 'array', maxItems: 8, items: { type: 'object', additionalProperties: false, required: ['resourceId', 'atMs'], properties: { resourceId: { type: 'string' }, atMs: { type: 'number', minimum: 0 }, volume: { type: 'number', minimum: 0, maximum: 1 } } } },
        narrationDelayMs: { type: 'number', minimum: 0, maximum: 2000 },
      },
    },
  },
};

const getOpening: ToolDefinition = {
  name: "get_opening",
  description: "오프닝 조회.",
  mode: "read",
  parameters: { type: "object", properties: {}, additionalProperties: false },
  run(project): ToolExecResult {
    const generatedStills = Object.values(project.assets.uploaded).filter(a => (a.id.startsWith('opening_still_') || a.id.startsWith('opening_layer_'))).reverse().slice(0, 20)
      .map(a => ({ resourceId: a.id, name: a.name, usedInOpening: (project.system.opening?.scenes ?? []).some(s => s.kind === "animatic" ? animaticResourceIds(s.composition).includes(a.id) : (s.kind === "image" || s.kind === "video") && s.resourceId === a.id) }));
    const opening = project.system.opening;
    if (!opening) {
      return { summary: "오프닝 시네마틱이 아직 없습니다(새 게임 시작 시 재생되는 연출 없음).", data: { opening: null, sceneCount: 0, generatedStills } };
    }
    const warnings: string[] = [];
    if (!opening.enabled && (opening.scenes.length > 0 || Boolean(opening.stage))) {
      warnings.push("오프닝 사용이 꺼져 있어 실제 게임에서는 재생되지 않습니다.");
    }
    const isKnown = catalogLookup(project);
    const missing = opening.scenes
      .flatMap(scene => [
        ...((scene.kind === "image" || scene.kind === "video") ? [[scene.kind === "video" ? "movie" : "image", scene.resourceId] as const] : scene.kind === "animatic" ? animaticResourceIds(scene.composition).map(id => ["image", id] as const) : []),
        ...(scene.narrationAudioResourceId ? [["sound", scene.narrationAudioResourceId] as const] : []),
      ])
      .filter(([kind, id]) => kind === "image" ? !hasOpeningImage(project, id) : !isKnown(kind, id))
      .map(([, id]) => id);
    if (opening.musicResourceId && !isKnown("music", opening.musicResourceId)) missing.push(opening.musicResourceId);
    if (missing.length > 0) warnings.push(`프로젝트에서 찾을 수 없는 미디어 참조가 있습니다: ${[...new Set(missing)].join(", ")}`);
    const stageDesc = opening.stage ? `, 라이브 무대 ${opening.stage.mapId}:${opening.stage.eventId}` : "";
    const bookDesc = project.meta.oprnOpeningBook ? `, 넘김형 그림책(${project.meta.oprnOpeningBook.ink})` : "";
    const kindDesc = countByKind(opening);
    return {
      summary: `오프닝 장면 ${opening.scenes.length}개${kindDesc ? `(${kindDesc})` : ""}${stageDesc}${bookDesc}, 사용 ${opening.enabled ? "켜짐" : "꺼짐"}, 건너뛰기 ${opening.skippable ? "가능" : "불가"}`
        + `${opening.musicResourceId ? `, 배경음악 ${opening.musicResourceId}` : ", 배경음악 없음"}.`,
      data: {
        opening,
        // 타이틀 앞 인트로(track:"title-intro")는 따로 있다 — 여기선 요약만.
        titleIntro: project.system.titleIntro ? { enabled: project.system.titleIntro.enabled, shots: project.system.titleIntro.scenes.map(scene => scene.id), musicResourceId: project.system.titleIntro.musicResourceId ?? null } : null,
        generatedStills,
        sceneCount: opening.scenes.length,
        enabled: opening.enabled,
        skippable: opening.skippable,
        musicResourceId: opening.musicResourceId ?? null,
        review: reviewOpeningAuthoring(project),
      },
      ...(warnings.length > 0 ? { warnings } : {}),
    };
  },
};

const reviewOpening: ToolDefinition = {
  name: "review_opening",
  description: "반복·문구·시간·참조 구성 검토. 실제 그림·재생 검증은 별도.",
  mode: "read",
  parameters: { type: "object", properties: {}, additionalProperties: false },
  run(project): ToolExecResult {
    const review = reviewOpeningAuthoring(project);
    const isKnown = catalogLookup(project);
    const missingMedia = review.scenes.flatMap(scene => [
      ...(scene.resourceId && (scene.kind === "video" ? !isKnown("movie", scene.resourceId) : !hasOpeningImage(project, scene.resourceId)) ? [scene.resourceId] : []),
      ...scene.imageResourceIds.filter(id => !hasOpeningImage(project, id)),
      ...(scene.narrationAudioResourceId && !isKnown("sound", scene.narrationAudioResourceId) ? [scene.narrationAudioResourceId] : []),
    ]);
    for (const scene of project.system.opening?.scenes ?? []) if (scene.kind === 'animatic') {
      for (const cue of scene.composition.audioCues ?? []) if (!isKnown('sound', cue.resourceId) && !isKnown('music', cue.resourceId)) missingMedia.push(cue.resourceId);
    }
    if (review.musicResourceId && !isKnown("music", review.musicResourceId)) missingMedia.push(review.musicResourceId);
    const warnings = [...review.warnings];
    if (missingMedia.length) warnings.push(`찾을 수 없는 미디어 참조: ${[...new Set(missingMedia)].join(", ")}`);
    return {
      summary: `오프닝 구성 검토: ${review.sceneCount}장면, 서로 다른 그림 ${review.distinctImageCount}개, ${review.automaticDurationMs === null ? "총 재생 시간은 입력/영상에 따라 달라짐" : `자동 진행 ${review.automaticDurationMs / 1000}초`}. ${review.styleLock.summary}. 실제 그림·재생 검증은 별도입니다.`,
      data: { ...review, warnings, missingMedia: [...new Set(missingMedia)] },
      ...(warnings.length ? { warnings } : {}),
    };
  },
};

const setOpening: ToolDefinition = {
  name: "set_opening",
  description: "오프닝(system.opening) 장면 목록과 BGM을 저장한다. 끄기만 하려면 {enabled:false}(장면은 그대로). scenes 를 빼면 지금 장면을 둔다. 단일 수정은 edit_opening.",
  mode: "write",
  parameters: {
    type: "object",
    additionalProperties: false,
    properties: {
      enabled: { type: "boolean", description: "false = 오프닝을 끈다(게임이 바로 시작 맵에서 시작). 새 장면을 주면서 생략하면 켠다." },
      skippable: { type: "boolean" },
      musicResourceId: { type: "string", description: "전체 반복 음악. 빈 값: 제거." },
      scenes: { type: "array", items: OPENING_SCENE_SCHEMA, description: "전체 장면 목록(통째로 바꾼다). 생략 = 지금 장면 유지." },
    },
  },
  invalidArgsExample: {
    enabled: true,
    skippable: true,
    scenes: [
      { kind: "text", narration: "오래된 편지 한 장이 남았다.", durationMs: 0 },
      { kind: "image", resourceId: "picture_img_0001", narration: "그날의 사진", durationMs: 4000, motion: "zoom" },
      { kind: "video", resourceId: "movie_intro", narration: "영상", durationMs: 0, narrationAudioResourceId: "sound_voice" },
    ],
  },
  invalidArgsHint: "미디어 id는 list_opening_media(kind:\"image\"|\"movie\"|\"sound\"|\"music\") 결과에서 고르세요.",
  run(draft, args): ToolExecResult {
    const { sequence, warnings } = buildSequence(draft, args);
    draft.system.opening = keepOpeningStage(draft.system.opening, sequence);
    const review = reviewOpeningAuthoring(draft);
    warnings.push(...review.warnings);
    return {
      summary: `오프닝 장면 ${sequence.scenes.length}개를 저장했습니다(${countByKind(sequence) || "빈 시퀀스"}), 사용 ${sequence.enabled ? "켜짐" : "꺼짐"}, 건너뛰기 ${sequence.skippable ? "가능" : "불가"}.`,
      data: { opening: sequence, authoringStatus: openingAuthoringStatus(draft), review },
      ...(warnings.length > 0 ? { warnings } : {}),
    };
  },
};

const removeOpening: ToolDefinition = {
  name: "remove_opening",
  description: "장면 전부 제거. 잠시 끄기는 edit_opening settings enabled:false.",
  mode: "write",
  parameters: { type: "object", properties: {}, additionalProperties: false },
  run(draft): ToolExecResult {
    if (!draft.system.opening) {
      throw new ToolError("제거할 오프닝 시퀀스가 없습니다.", { code: "opening-missing" });
    }
    const scenes = draft.system.opening.scenes.length;
    delete draft.system.opening;
    delete draft.meta.oprnOpeningBook;
    return { summary: `오프닝 시퀀스(장면 ${scenes}개)를 제거했습니다.`, data: { removed: true, sceneCount: scenes } };
  },
};

const listOpeningMedia: ToolDefinition = {
  name: "list_opening_media",
  description: "미디어 ID·mood·useCases·series·cautions. query:AND. 그림:show_opening_image.",
  mode: "read",
  parameters: {
    type: "object",
    additionalProperties: false,
    required: ["kind"],
    properties: {
      kind: { type: "string", enum: OPENING_MEDIA_KINDS },
      query: { type: "string" },
      offset: { type: "integer", minimum: 0 },
      limit: { type: "integer", minimum: 1, maximum: MEDIA_RESULT_LIMIT_MAX },
    },
  },
  run(project, args): ToolExecResult {
    const kind = OPENING_MEDIA_KINDS.find(entry => entry === args.kind);
    if (!kind) {
      throw new ToolError(`알 수 없는 미디어 종류: ${String(args.kind)} — image/movie/sound 중 하나여야 합니다.`, { code: "invalid-kind" });
    }
    const rawQuery = args.query;
    if (rawQuery !== undefined && typeof rawQuery !== "string") {
      throw new ToolError("query는 문자열이어야 합니다.", { code: "invalid-args" });
    }
    const offset = args.offset === undefined ? 0 : args.offset;
    const limit = args.limit === undefined ? 20 : args.limit;
    if (typeof offset !== "number" || !Number.isSafeInteger(offset) || offset < 0) {
      throw new ToolError("offset은 0 이상의 정수여야 합니다.", { code: "invalid-args" });
    }
    if (typeof limit !== "number" || !Number.isInteger(limit) || limit < 1 || limit > MEDIA_RESULT_LIMIT_MAX) {
      throw new ToolError(`limit은 1~${MEDIA_RESULT_LIMIT_MAX}의 정수여야 합니다.`, { code: "invalid-args" });
    }

    const needles = (rawQuery ?? "").trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
    const projectOrder = new Map(Object.keys(project.assets.uploaded).map((id, index) => [id, index]));
    const all = listDatabaseResourceOptions(PICKER_KIND[kind], project)
      .filter(entry => {
        const text = [entry.id, entry.name, ...(entry.searchTerms ?? [])].join(" ").toLocaleLowerCase();
        return needles.every(needle => text.includes(needle));
      }).sort((a, b) => {
        const rank = (id: string) => projectOrder.has(id) ? (id.startsWith('opening_still_') ? 0 : 1) : 2;
        return rank(a.id) - rank(b.id) || (rank(a.id) < 2 ? (projectOrder.get(b.id) ?? 0) - (projectOrder.get(a.id) ?? 0) : 0);
      });
    const group = kind === "image" ? stillGrouper(project) : undefined;
    const matches = all.slice(offset, offset + limit).map(entry => {
      const still = kind === "image" ? findOpeningStillMood(entry.id) : undefined;
      return {
        id: entry.id,
        name: entry.name,
        origin: projectOrder.has(entry.id) ? 'project' : 'bundled',
        usedInOpening: (project.system.opening?.scenes ?? []).some(s => s.kind === "animatic" ? animaticResourceIds(s.composition).includes(entry.id) : (s.kind === "image" || s.kind === "video") && s.resourceId === entry.id),
        ...(group ? { group: group(entry.id) } : {}),
        ...(still ? { description: still.description, tags: still.tags, mood: still.mood,
          useCases: still.useCases, series: still.series, cautions: still.cautions,
          suitableForOpening: still.suitableForOpening } : {}),
      };
    });
    const nextOffset = offset + matches.length < all.length ? offset + matches.length : null;
    // 언어 불일치 구제: 한국어 낱말(「기사」「마을 사람」)로 영어 이름 카탈로그를 걸러 0건이 되면 모델은 «없다» 로 읽는다
    // (2026-10-16 run-2: list_opening_media(kind:"charset") 한국어 질의가 0건 → 캐릭터 칩을 못 찾아 막대인물로 갔다).
    // 거른 결과가 0건이고 카탈로그에 후보가 있으면 첫 페이지를 그대로 보여 주고 그 사실을 말한다.
    const catalog = needles.length && matches.length === 0 ? listDatabaseResourceOptions(PICKER_KIND[kind], project) : [];
    if (catalog.length) {
      const fallback = catalog.slice(offset, offset + limit).map(entry => ({
        id: entry.id,
        name: entry.name,
        origin: projectOrder.has(entry.id) ? 'project' : 'bundled',
        usedInOpening: (project.system.opening?.scenes ?? []).some(s => s.kind === "animatic" ? animaticResourceIds(s.composition).includes(entry.id) : (s.kind === "image" || s.kind === "video") && s.resourceId === entry.id),
        ...(group ? { group: group(entry.id) } : {}),
      }));
      return {
        summary: `질의 ${JSON.stringify(rawQuery)} 로는 ${MEDIA_KIND_LABEL[kind]} 후보가 하나도 걸리지 않아 첫 페이지 ${fallback.length}개를 그대로 보여 줍니다(카탈로그 ${catalog.length}개). query 를 비우거나 영어 낱말로 다시 조회하세요.`,
        data: { matches: fallback, total: catalog.length, nextOffset: null, kind, queryMatchedNothing: true },
      };
    }
    return {
      summary: `${MEDIA_KIND_LABEL[kind]} 후보 ${matches.length}개 조회(전체 ${all.length}개, kind=${kind}).`,
      data: { matches, total: all.length, nextOffset, kind },
    };
  },
};

const OPENING_EDIT_OPS = ["append", "insert", "update", "remove", "move", "settings"] as const;
type OpeningEditOp = (typeof OPENING_EDIT_OPS)[number];
const OPENING_EDIT_ARG_NAMES = ["op", "index", "sceneId", "scene", "enabled", "skippable", "musicResourceId"] as const;

function editOp(value: unknown): OpeningEditOp {
  const op = OPENING_EDIT_OPS.find(entry => entry === value);
  if (!op) {
    throw new ToolError(
      `op은 ${OPENING_EDIT_OPS.join("/")} 중 하나여야 합니다: ${JSON.stringify(value)}`,
      { code: "invalid-args" },
    );
  }
  return op;
}

function editIndex(value: unknown, max: number, label: string): number {
  if (typeof value !== "number" || !Number.isSafeInteger(value) || value < 0 || value > max) {
    throw new ToolError(`index는 0~${max} 사이의 정수여야 합니다(${label}). 받은 값: ${JSON.stringify(value)}`, { code: "invalid-args" });
  }
  return value;
}

function requireSceneId(value: unknown): string {
  if (typeof value !== "string" || value.trim().length === 0) {
    throw new ToolError("sceneId가 필요합니다. get_opening 으로 현재 장면 id 를 확인하세요.", { code: "invalid-args" });
  }
  return value.trim();
}

function sceneIndexById(scenes: readonly CinematicScene[], sceneId: string): number {
  const index = scenes.findIndex(scene => scene.id === sceneId);
  if (index < 0) {
    throw new ToolError(
      `오프닝 장면 ${sceneId}를 찾을 수 없습니다. 현재 장면: ${scenes.map(scene => scene.id).join(", ") || "없음"}`,
      { code: "scene-not-found" },
    );
  }
  return index;
}

const editOpening: ToolDefinition = {
  name: "edit_opening",
  description: "추가/삽입(index)/수정·삭제·이동(sceneId), 설정 변경.",
  mode: "write",
  parameters: {
    type: "object",
    additionalProperties: false,
    required: ["op"],
    properties: {
      op: { type: "string", enum: OPENING_EDIT_OPS },
      index: { type: "integer", minimum: 0 },
      sceneId: { type: "string" },
      scene: OPENING_SCENE_SCHEMA,
      enabled: { type: "boolean" },
      skippable: { type: "boolean" },
      musicResourceId: { type: "string" },
    },
  },
  invalidArgsExample: { op: "append", scene: { kind: "text", narration: "그날 밤의 일이었다.", durationMs: 0 } },
  run(draft, args): ToolExecResult {
    for (const key of Object.keys(args)) {
      if (!(OPENING_EDIT_ARG_NAMES as readonly string[]).includes(key)) {
        throw new ToolError(`edit_opening의 ${key}는 지원하지 않는 인자입니다.`, { code: "invalid-args" });
      }
    }
    const op = editOp(args.op);
    const isKnown = catalogLookup(draft);
    const existing = draft.system.opening;
    if (!existing && op !== "append" && op !== "insert") {
      throw new ToolError(
        "오프닝 시퀀스가 아직 없습니다. edit_opening(op:\"append\") 또는 set_opening 으로 먼저 장면을 만드세요.",
        { code: "opening-missing" },
      );
    }
    const scenes: CinematicScene[] = existing ? [...existing.scenes] : [];
    const rawEnabled = looseBoolean(args.enabled);
    const enabled = rawEnabled === undefined ? existing?.enabled ?? true : rawEnabled;
    if (typeof enabled !== "boolean") throw new ToolError("enabled는 true/false여야 합니다.", { code: "invalid-args" });
    const rawSkippable = looseBoolean(args.skippable);
    const skippable = rawSkippable === undefined ? existing?.skippable ?? true : rawSkippable;
    if (typeof skippable !== "boolean") throw new ToolError("skippable은 true/false여야 합니다.", { code: "invalid-args" });
    const requestedMusic = resolveMusicId(draft, args.musicResourceId, isKnown);
    const music = requestedMusic === undefined ? existing?.musicResourceId : requestedMusic;

    if (op !== "settings" && op !== "remove" && op !== "move" && args.scene === undefined) {
      throw new ToolError(`op:"${op}"에는 scene 이 필요합니다.`, { code: "invalid-args" });
    }
    // 지우기·옮기기에 딸려 온 scene 은 쓰지 않으므로 무시한다(선택 칸을 다 채우는 모델). settings 는 장면을 바꾸려던 뜻일 수 있어 거부한다.
    if (op === "settings" && args.scene !== undefined) {
      throw new ToolError(`op:"${op}"은 scene 을 받지 않습니다.`, { code: "invalid-args" });
    }

    let summary: string;
    switch (op) {
      case "settings": {
        summary = `오프닝 설정을 바꿨습니다(사용 ${enabled ? "켜짐" : "꺼짐"}, 건너뛰기 ${skippable ? "가능" : "불가"}, 배경음악 ${music || "없음"}).`;
        break;
      }
      case "append":
      case "insert": {
        if (scenes.length >= CINEMATIC_SCENE_LIMIT) {
          throw new ToolError(`장면은 최대 ${CINEMATIC_SCENE_LIMIT}개까지입니다. 먼저 뺄 장면을 지우세요.`, { code: "too-many-scenes" });
        }
        const at = op === "append" ? scenes.length : editIndex(args.index, scenes.length, "insert");
        const scene = normalizeScene(draft, args.scene, at, isKnown);
        if (scenes.some(entry => entry.id === scene.id)) {
          throw new ToolError(`이미 쓰고 있는 장면 id 입니다: ${scene.id}`, { code: "duplicate-scene-id" });
        }
        scenes.splice(at, 0, scene);
        summary = `장면 ${scene.id}를 ${at + 1}번째로 추가했습니다(총 ${scenes.length}개).`;
        break;
      }
      case "update": {
        const sceneId = requireSceneId(args.sceneId);
        const at = sceneIndexById(scenes, sceneId);
        const prev = scenes[at]!;
        const patch = args.scene as Record<string, unknown>;
        const patchKind = patch.kind === undefined ? prev.kind : patch.kind;
        const raw: Record<string, unknown> = patchKind === prev.kind
          ? { ...(prev as unknown as Record<string, unknown>), ...patch, kind: prev.kind }
          : { ...patch };
        if (raw.id === undefined) raw.id = sceneId;
        const scene = normalizeScene(draft, raw, at, isKnown);
        if (scenes.some((entry, entryIndex) => entryIndex !== at && entry.id === scene.id)) {
          throw new ToolError(`이미 쓰고 있는 장면 id 입니다: ${scene.id}`, { code: "duplicate-scene-id" });
        }
        scenes[at] = scene;
        summary = `장면 ${sceneId}를 ${scene.kind} 장면으로 수정했습니다.`;
        break;
      }
      case "remove": {
        const sceneId = requireSceneId(args.sceneId);
        const at = sceneIndexById(scenes, sceneId);
        scenes.splice(at, 1);
        summary = `장면 ${sceneId}를 지웠습니다(남은 ${scenes.length}개).`;
        break;
      }
      case "move": {
        const sceneId = requireSceneId(args.sceneId);
        const from = sceneIndexById(scenes, sceneId);
        const to = editIndex(args.index, Math.max(scenes.length - 1, 0), "move");
        const [scene] = scenes.splice(from, 1);
        scenes.splice(to, 0, scene);
        summary = `장면 ${sceneId}를 ${to + 1}번째로 옮겼습니다.`;
        break;
      }
    }

    const sequence = normalizeCinematicSequence({
      ...(existing?.entry ? { entry: existing.entry } : {}),
      enabled,
      skippable,
      ...(music ? { musicResourceId: music } : {}),
      scenes,
    });
    draft.system.opening = keepOpeningStage(draft.system.opening, sequence);
    const warnings = !sequence.enabled && sequence.scenes.length > 0
      ? ["오프닝 사용이 꺼져 있어 실제 게임에서는 재생되지 않습니다. edit_opening(op:\"settings\", enabled:true)로 켜세요."]
      : [];
    const review = reviewOpeningAuthoring(draft);
    warnings.push(...review.warnings);
    return {
      summary: `${summary} 새 게임 오프닝 재생 ${sequence.enabled ? "켜짐" : "꺼짐"}.`,
      data: { opening: draft.system.opening, sceneCount: sequence.scenes.length, sceneIds: sequence.scenes.map(scene => scene.id), authoringStatus: openingAuthoringStatus(draft), review },
      ...(warnings.length > 0 ? { warnings } : {}),
    };
  },
};

export const OPENING_IMAGE_TOOL = "generate_opening_image";
export const GAME_OVER_IMAGE_TOOL = "generate_game_over_image";

const OPENING_PROMPT_MIN_LENGTH = 4;

export type OpeningImageAesthetic = "pixel-jrpg" | "matte-anime-watercolor" | "ink-monochrome" | "cinematic";

/** 툴·편집기 핸드오프가 같은 검사를 쓰게 하는 순수 준비 함수. */
export type OpeningImageBrief = {
  readonly prompt: string; readonly name: string;
  readonly shot: "wide" | "medium" | "close-up";
  readonly aspectRatio: "16:9" | "4:3" | "1:1";
  readonly layerRole?: "background" | "actor" | "prop" | "foreground";
  readonly artStyle: string;
  readonly aesthetic?: OpeningImageAesthetic;
  readonly castBible?: string;
  readonly pixelArt?: boolean;
  readonly referenceResourceIds: readonly string[];
  /** 연출 의도. 모두 선택이며, 비면 범용 문구 대신 프롬프트에서 생략된다. */
  readonly focus?: string; readonly angle?: string; readonly light?: string; readonly palette?: string; readonly cast?: string; readonly captionSide?: "bottom" | "top" | "left" | "right";
};
const OPENING_DIRECTION_FIELDS = ["focus", "angle", "light", "palette", "cast"] as const;

/**
 * 캐릭터 칩·얼굴·전투 시트(여러 포즈를 칸으로 나눈 그림)는 오프닝 그림이 아니다 — 통째로 깔면 걷기 칸 열두 개가 화면을 덮는다
 * (2026-10-28 standin magic: 첫 장면 그림이 easyrpg-charset-actor1). 시트 종류 이름을 돌려준다, 아니면 undefined.
 */
export function characterSheetKind(project: Project, id: string): string | undefined {
  const kind = project.assets.uploaded[id]?.kind;
  if (kind === "charset" || kind === "battleCharset") return "캐릭터 칩 시트";
  if (kind === "faceset") return "얼굴 시트";
  if (kind === "battle" || kind === "battleWeapon") return "전투 포즈 시트";
  if (findCharsetAsset(id)) return "캐릭터 칩 시트";
  if (/(?:^|[-_])(?:charset|faceset|battlecharset)(?:[-_]|$)/iu.test(id)) return /faceset/iu.test(id) ? "얼굴 시트" : "캐릭터 칩 시트";
  return undefined;
}

function rejectCharacterSheet(project: Project, id: string | undefined, label: string): void {
  if (!id) return;
  const sheet = characterSheetKind(project, id);
  if (sheet) throw new ToolError(`${label} '${id}' 는 ${sheet}라 오프닝 그림으로 쓸 수 없다 — 배경은 list_opening_media{kind:'image'} 의 배경화나 place_opening_background{mapId} 로, 인물은 place_opening_charset_actor 로 얹는다.`, { code: "invalid-args" });
}

/** SQLite media references are valid even when the worker has no browser URL bridge. */
export function hasOpeningImage(project: Project, id: string): boolean {
  const mapViewId = openingMapViewMapId(id);
  if (mapViewId) return !!project.maps[mapViewId];
  const asset = project.assets.uploaded[id];
  if (asset?.ref) return asset.ref.mime.startsWith('image/');
  if (asset?.dataUrl) return /^data:image\//.test(asset.dataUrl) || (!!resolveAssetResourceUrl(id, { project }) && !['music', 'sound', 'movie'].includes(asset.kind));
  return !!resolveAssetResourceUrl(id, { project });
}

export function prepareOpeningImageRequest(args: Record<string, unknown>, project?: Project): OpeningImageBrief {
  const raw = args.prompt;
  if (typeof raw !== "string" || raw.trim().length < OPENING_PROMPT_MIN_LENGTH) {
    throw new ToolError(
      `prompt는 만들 그림을 설명하는 ${OPENING_PROMPT_MIN_LENGTH}자 이상의 문장이어야 합니다(예: "폭풍우 치는 밤의 성문 앞").`,
      { code: "invalid-args" },
    );
  }
  const rawName = args.name;
  if (rawName !== undefined && typeof rawName !== "string") {
    throw new ToolError("name은 문자열이어야 합니다.", { code: "invalid-args" });
  }
  if (args.referenceResourceId !== undefined && args.referenceResourceId !== null && (typeof args.referenceResourceId !== 'string')) throw new ToolError('referenceResourceId는 실제 그림 id 문자열이어야 합니다.', { code: 'invalid-args' });
  if (args.role !== undefined && args.role !== 'backdrop' && args.role !== 'foreground') throw new ToolError('role은 backdrop/foreground입니다.', { code: 'invalid-args' });
  const prompt = raw.trim();
  const name = rawName?.trim() || `오프닝 그림: ${prompt.slice(0, 24)}`;
  const shot = args.shot ?? "wide";
  const aspectRatio = args.aspectRatio ?? "16:9";
  const aestheticRaw = args.aesthetic;
  if (aestheticRaw !== undefined && aestheticRaw !== "pixel-jrpg" && aestheticRaw !== "matte-anime-watercolor" && aestheticRaw !== "ink-monochrome" && aestheticRaw !== "cinematic") {
    throw new ToolError("aesthetic은 pixel-jrpg/matte-anime-watercolor/ink-monochrome/cinematic입니다.", { code: "invalid-args" });
  }
  const aesthetic = aestheticRaw as OpeningImageAesthetic | undefined;
  const castBibleRaw = args.castBible;
  if (castBibleRaw !== undefined && (typeof castBibleRaw !== "string" || castBibleRaw.length > 600)) {
    throw new ToolError("castBible은 600자 이하 문자열입니다.", { code: "invalid-args" });
  }
  const castBible = typeof castBibleRaw === "string" && castBibleRaw.trim() ? castBibleRaw.trim() : undefined;
  const pixelArt = typeof args.pixelArt === "boolean" ? args.pixelArt : undefined;
  const defaultArtStyle = aesthetic === "matte-anime-watercolor"
    ? "restrained Japanese TV anime cel-animation with airy hand-painted watercolor and gouache backgrounds, muted low-saturation pastel palette, clean dark-sepia ink linework, flat 2-tone matte cel shading"
    : aesthetic === "ink-monochrome"
      ? "editorial black-and-white manga ink illustration with hand-drawn nib linework, delicate screentone wash, and generous paper white space"
      : aesthetic === "cinematic"
        ? "painterly editorial 2D animation film still with muted cinematic lighting and quiet negative space"
        : "hand-painted 2D game art";
  const artStyle = args.artStyle ?? defaultArtStyle;
  const direction: Partial<Record<typeof OPENING_DIRECTION_FIELDS[number], string>> = {};
  for (const key of OPENING_DIRECTION_FIELDS) {
    const value = args[key];
    if (value === undefined) continue;
    if (typeof value !== "string" || !value.trim() || value.length > 240) throw new ToolError(`${key}는 1~240자 문자열입니다.`, { code: "invalid-args" });
    direction[key] = value.trim();
  }
  const captionSide = args.captionSide ?? "bottom";
  if (captionSide !== "bottom" && captionSide !== "top" && captionSide !== "left" && captionSide !== "right") throw new ToolError("captionSide는 bottom/top/left/right입니다.", { code: "invalid-args" });
  if (shot !== "wide" && shot !== "medium" && shot !== "close-up") throw new ToolError("shot은 wide/medium/close-up입니다.", { code: "invalid-args" });
  if (aspectRatio !== "16:9" && aspectRatio !== "4:3" && aspectRatio !== "1:1") throw new ToolError("aspectRatio는16:9/4:3/1:1입니다.", { code: "invalid-args" });
  if (typeof artStyle !== "string" || !artStyle.trim() || artStyle.length > 400) throw new ToolError("artStyle은 1~400자 문자열입니다.", { code: "invalid-args" });
  const references = (Array.isArray(args.referenceResourceIds) ? args.referenceResourceIds : []).filter((id): id is string => typeof id === 'string' && Boolean(id.trim()));
  if (args.referenceResourceIds !== undefined && !Array.isArray(args.referenceResourceIds)) throw new ToolError("referenceResourceIds는 실제 그림 ID 최대 2개입니다.", { code: "invalid-args" });
  // referenceResourceId(단일)와 referenceResourceIds(최대 2개)는 같은 참고 목록으로 합친다.
  // 모델이 선택 칸을 빈 문자열로 채워 보내므로 ''·공백은 «지정 안 함» 으로 본다(2026-10-16 실측:
  // run-2 가 referenceResourceId:"" 로 generate_opening_image 를 5회 연속 거부당해 그림 생성이 멈췄다).
  const single = typeof args.referenceResourceId === "string" ? [args.referenceResourceId] : [];
  const referenceResourceIds = [...new Set([...references, ...single].map(id => id.trim()).filter(Boolean))];
  if (referenceResourceIds.length > 2) throw new ToolError("referenceResourceIds는 실제 그림 ID 최대 2개입니다.", { code: "invalid-args" });
  if (project) for (const id of referenceResourceIds) {
    if (!hasOpeningImage(project, id)) throw new ToolError(`참고 그림을 찾을 수 없습니다: ${id}`, { code: "resource-not-found" });
  }
  return {
    prompt, name, shot, aspectRatio, artStyle: artStyle.trim(), referenceResourceIds, ...direction, captionSide,
    ...(aesthetic ? { aesthetic } : {}),
    ...(castBible ? { castBible } : {}),
    ...(pixelArt !== undefined ? { pixelArt } : {}),
  };
}

export function prepareOpeningLayerRequest(args: Record<string, unknown>, project?: Project): OpeningImageBrief {
  const { role, ...clean } = args;
  if (role !== 'background' && role !== 'actor' && role !== 'prop' && role !== 'foreground') throw new ToolError('role은 background/actor/prop/foreground입니다.', { code: 'invalid-args' });
  return { ...prepareOpeningImageRequest(clean, project), layerRole: role };
}

/** 게임오버 배경 생성도 같은 프롬프트 계약을 쓰되 기본 리소스 이름을 구분한다. */
export function prepareGameOverImageRequest(args: Record<string, unknown>): { readonly prompt: string; readonly name: string } {
  const raw = args.prompt;
  if (typeof raw !== "string" || raw.trim().length < OPENING_PROMPT_MIN_LENGTH) {
    throw new ToolError(
      `prompt는 만들 그림을 설명하는 ${OPENING_PROMPT_MIN_LENGTH}자 이상의 문장이어야 합니다(예: "패배한 성문 앞의 폭풍우").`,
      { code: "invalid-args" },
    );
  }
  const rawName = args.name;
  if (rawName !== undefined && typeof rawName !== "string") {
    throw new ToolError("name은 문자열이어야 합니다.", { code: "invalid-args" });
  }
  const prompt = raw.trim();
  const name = rawName?.trim() || `게임오버 그림: ${prompt.slice(0, 24)}`;
  return { prompt, name };
}

const generateOpeningImage: ToolDefinition = {
  name: "generate_opening_image",
  description: "그림 생성·등록. 구도·비율·화풍·참고 그림 지정. ID와 그림 반환.",
  mode: "write",
  parameters: {
    type: "object",
    additionalProperties: false,
    required: ["prompt"],
    properties: {
      prompt: { type: "string", minLength: OPENING_PROMPT_MIN_LENGTH, description: "장면 설명. 글자 금지." },
      name: { type: "string" },
      shot: { type: "string", enum: ["wide", "medium", "close-up"] },
      aspectRatio: { type: "string", enum: ["16:9", "4:3"] },
      artStyle: { type: "string", maxLength: 400 },
      aesthetic: { type: "string", enum: ["pixel-jrpg", "matte-anime-watercolor", "ink-monochrome", "cinematic"], description: "화풍 프리셋. matte-anime-watercolor·ink-monochrome·cinematic 은 384×216 픽셀화를 건너뛰고 고해상도 화풍 + 안티-슬롭 가이드를 적용한다." },
      castBible: { type: "string", maxLength: 600, description: "여러 컷에 걸쳐 일관되게 유지할 인물 외형 불변 규칙(머리·안경·복장·체격·자연스러운 자세)." },
      pixelArt: { type: "boolean", description: "false 면 384×216 40색 픽셀화를 건너뛰고 원본 해상도를 유지한다." },
      focus: { type: "string", maxLength: 240 },
      angle: { type: "string", maxLength: 240 },
      light: { type: "string", maxLength: 240 },
      palette: { type: "string", maxLength: 240 },
      cast: { type: "string", maxLength: 240, description: "등장 인물·생물(없으면 nobody)." },
      captionSide: { type: "string", enum: ["bottom", "top", "left", "right"] },
      candidates: { type: "integer", minimum: 1, maximum: 3 },
      referenceResourceIds: { type: "array", items: { type: "string" } },
      referenceResourceId: { type: "string" },
      role: { type: 'string', enum: ['backdrop', 'foreground'], description: 'backdrop=배경, foreground=투명 단일 전경.' },
    },
  },
  run(project, args): ToolExecResult {
    prepareOpeningImageRequest(args, project);
    throw imageGenerationUnavailableError();
  },
};

const runFfmpeg: ToolDefinition = {
  name: "run_ffmpeg",
  description: "ffmpeg로 리소스를 가공해 새 리소스로 등록(컷 이어붙이기·페이드·색보정·소리 믹스·길이 자르기·PNG→mp4). 인자 자리표시자 {in0}..{in7}=inputs 순서, {out}=출력. 네트워크·외부 파일 불가.",
  mode: "write",
  parameters: {
    type: "object",
    additionalProperties: false,
    required: ["args", "output"],
    properties: {
      inputs: { type: "array", maxItems: 8, items: { type: "string" }, description: "입력 리소스 id(파일 데이터가 있는 것)." },
      args: { type: "array", minItems: 1, maxItems: 80, items: { type: "string", maxLength: 1200 }, description: "ffmpeg 인자 목록. 예 [\"-i\",\"{in0}\",\"-t\",\"3\",\"{out}\"]. -i는 {inN}만. 출력 {out} 1회." },
      output: { type: "object", additionalProperties: false, required: ["id", "name", "kind"], properties: { id: { type: "string" }, name: { type: "string" }, kind: { type: "string", enum: ["picture", "backdrop", "movie", "music", "sound"], description: "movie=mp4, music/sound=wav, picture/backdrop=png." } } },
    },
  },
  run(): ToolExecResult {
    throw new ToolError("ffmpeg 실행 경로가 연결되지 않았습니다(호스트 전용).", { code: "ffmpeg-unavailable" });
  },
};

const generateGameOverImage: ToolDefinition = {
  name: GAME_OVER_IMAGE_TOOL,
  description:
    "게임오버 화면용 전체화면 그림을 이미지 모델로 만들어 리소스로 등록하고 resourceId를 돌려준다. "
    + "생성 뒤 set_game_over({backgroundResourceId})로 게임오버 배경에 연결한다. 글자·버튼·UI는 그림에 넣지 않는다.",
  mode: "read",
  parameters: {
    type: "object",
    additionalProperties: false,
    required: ["prompt"],
    properties: {
      prompt: { type: "string", minLength: OPENING_PROMPT_MIN_LENGTH, description: "패배·절망·종료 분위기의 배경 설명. 글자는 넣지 않는다." },
      name: { type: "string" },
    },
  },
  run(_project, args): ToolExecResult {
    const { prompt, name } = prepareGameOverImageRequest(args);
    throw imageGenerationHandoffRefusedError(GAME_OVER_IMAGE_TOOL,
      `게임오버 배경은 지금 환경에서 생성할 수 없습니다. 대신 upsert_resource 로 그림을 등록해 set_game_over({backgroundResourceId}) 에 연결하거나, 사용자에게 그림 생성을 요청하세요. (요청: ${prompt}${name ? `, 이름 ${name}` : ""})`);
  },
};

const getGameOver: ToolDefinition = {
  name: "get_game_over",
  description: "현재 게임오버 화면 설정(system.gameOver)을 반환한다. 없으면 gameOver:null이며 기본값을 만들지 않는다.",
  mode: "read",
  parameters: { type: "object", properties: {}, additionalProperties: false },
  run(project): ToolExecResult {
    const gameOver = project.system.gameOver;
    if (!gameOver) return { summary: "게임오버 화면 설정이 아직 없습니다.", data: { gameOver: null } };
    const warnings: string[] = [];
    if (gameOver.backgroundResourceId && !listDatabaseResourceOptions("still", project).some(entry => entry.id === gameOver.backgroundResourceId)) {
      warnings.push(`게임오버 배경 리소스를 찾을 수 없습니다: ${gameOver.backgroundResourceId}`);
    }
    return {
      summary: `게임오버 화면 설정을 읽었습니다${gameOver.backgroundResourceId ? `(배경 ${gameOver.backgroundResourceId})` : "(배경 없음)"}.`,
      data: { gameOver },
      ...(warnings.length > 0 ? { warnings } : {}),
    };
  },
};

const setGameOver: ToolDefinition = {
  name: "set_game_over",
  description: "패배 흐름(classic/horror/blackout), 귀환 좌표, 제목·본문·버튼·배경을 설정한다. blackout은 진행을 유지하고 파티를 회복해 귀환한다. 배경 id는 list_opening_media(kind:\"image\") 또는 list_resources 결과에서 고르고, 빈 문자열은 해당 값을 지운다.",
  mode: "write",
  parameters: {
    type: "object",
    additionalProperties: false,
    properties: {
      presentation: { type: "string", enum: ["classic", "horror", "blackout"] },
      recovery: { type: "object", additionalProperties: false, required: ["mapId", "x", "y"], properties: { mapId: { type: "string" }, x: { type: "integer", minimum: 0 }, y: { type: "integer", minimum: 0 } } },
      title: { type: "string", description: "게임오버 제목. 빈 문자열은 지움" },
      message: { type: "string", description: "게임오버 본문. 빈 문자열은 지움" },
      goldLossPercent: { type: "integer", minimum: 0, maximum: 100, description: "귀환(blackout) 때 잃는 소지금 비율. 포켓몬식은 50(절반). 0 이면 잃지 않음. blackout 일 때만 의미가 있다." },
      retryLabel: { type: "string", description: "재시도 버튼 문구. 빈 문자열은 기본 문구 사용" },
      titleLabel: { type: "string", description: "타이틀 버튼 문구. 빈 문자열은 기본 문구 사용" },
      backgroundResourceId: { type: "string", description: "전체화면 배경 그림 id. 빈 문자열은 제거" },
    },
  },
  run(draft, args): ToolExecResult {
    const allowed = ["title", "message", "retryLabel", "titleLabel", "backgroundResourceId", "presentation", "recovery", "goldLossPercent"] as const;
    if (!allowed.some(key => Object.hasOwn(args, key))) {
      throw new ToolError("게임오버에서 바꿀 값을 하나 이상 지정하세요.", { code: "invalid-args" });
    }
    const current = draft.system.gameOver ?? {};
    const next: GameOverSettings = { ...current };
    for (const key of ["title", "message", "retryLabel", "titleLabel"] as const) {
      if (!Object.hasOwn(args, key)) continue;
      if (typeof args[key] !== "string") throw new ToolError(`${key}는 문자열이어야 합니다.`, { code: "invalid-args" });
      const value = args[key].trim();
      if (value) next[key] = value;
      else delete next[key];
    }
    if (Object.hasOwn(args, "backgroundResourceId")) {
      if (typeof args.backgroundResourceId !== "string") throw new ToolError("backgroundResourceId는 문자열이어야 합니다.", { code: "invalid-args" });
      const id = args.backgroundResourceId.trim();
      if (id && !listDatabaseResourceOptions("still", draft).some(entry => entry.id === id)) {
        throw new ToolError(`게임오버 배경 리소스를 찾을 수 없습니다: ${id}. list_opening_media(kind:"image")로 후보를 확인하세요.`, { code: "resource-not-found" });
      }
      if (id) next.backgroundResourceId = id;
      else delete next.backgroundResourceId;
    }
    if (Object.hasOwn(args, "presentation")) next.presentation = args.presentation as GameOverSettings["presentation"];
    if (Object.hasOwn(args, "recovery")) next.recovery = args.recovery as GameOverSettings["recovery"];
    if (Object.hasOwn(args, "goldLossPercent")) {
      const percent = args.goldLossPercent;
      if (typeof percent !== "number" || !Number.isInteger(percent) || percent < 0 || percent > 100) throw new ToolError("goldLossPercent는 0~100 정수여야 합니다(포켓몬식 블랙아웃은 50).", { code: "invalid-args" });
      if (percent > 0) next.goldLossPercent = percent; else delete next.goldLossPercent;
      if (percent > 0 && gameOverOutcome(next) !== "recover") throw new ToolError("goldLossPercent 는 귀환(blackout) 패배에서만 적용됩니다 — presentation:'blackout' 을 함께 주세요(귀환 좌표는 recovery 또는 마지막 회복 센터).", { code: "invalid-args" });
    }
    try { validateGameOverSettings(next); } catch (error) { throw new ToolError(String(error), { code: "invalid-args" }); }
    if (next.recovery) {
      const map = draft.maps[next.recovery.mapId];
      if (!map || next.recovery.x >= map.width || next.recovery.y >= map.height) throw new ToolError("귀환 좌표가 맵 범위 밖입니다.", { code: "invalid-args" });
    }
    const normalized = normalizeGameOverSettings(next);
    if (Object.keys(normalized).length === 0) delete draft.system.gameOver;
    else draft.system.gameOver = normalized;
    return { summary: "게임오버 화면 설정을 저장했습니다.", data: { gameOver: draft.system.gameOver ?? null } };
  },
};

const planOpening: ToolDefinition = {
  name: "plan_opening",
  description: "바이블+샷 사건·구도·연속성·첫 행동 설계. 적용은 별도.",
  mode: "read",
  parameters: {
    type: "object", additionalProperties: false, required: ["intent", "shots", "entry"],
    properties: {
      intent: { type: "string" },
      entry: { type: "string", description: "첫 플레이/선택으로 이어지는 끝 장면." },
      bible: { type: "object", additionalProperties: false, required: ["premise", "question", "motifs", "palette", "artStyle", "voice"], properties: {
        premise: { type: "string" }, question: { type: "string" }, motifs: { type: "array", minItems: 1, maxItems: 4, items: { type: "string" } },
        palette: { type: "string" }, artStyle: { type: "string" }, voice: { type: "string" }, emotionArc: { type: "array", items: { type: "string" } },
      } },
      shots: { type: "array", items: { type: "object", additionalProperties: false, required: ["event", "composition", "continuity"], properties: {
        event: { type: "string" },
        composition: { type: "string" },
        continuity: { type: "string" },
        angle: { type: "string" }, beat: { type: "string" },
      } } },
    },
  },
  run(_project, args): ToolExecResult {
    for (const key of ["intent", "entry"] as const) if (typeof args[key] !== "string" || args[key].trim().length < 2 || args[key].length > 1200) throw new ToolError(`${key}는 2~1200자 문장이어야 합니다.`, { code: "invalid-args" });
    if (!Array.isArray(args.shots) || !args.shots.length || args.shots.length > CINEMATIC_SCENE_LIMIT) throw new ToolError("샷은 1~100개여야 합니다.", { code: "invalid-args" });
    for (const shot of args.shots) for (const key of ["event", "composition", "continuity"]) if (!shot || typeof shot[key] !== "string" || shot[key].trim().length < 2 || shot[key].length > 1200) throw new ToolError(`각 샷의 ${key}는 2~1200자 문장이어야 합니다.`, { code: "invalid-args" });
    const bible = args.bible as Record<string, unknown> | undefined;
    if (bible !== undefined) {
      if (!bible || typeof bible !== "object" || Array.isArray(bible)) throw new ToolError("bible은 객체여야 합니다.", { code: "invalid-args" });
      for (const key of ["premise", "question", "palette", "artStyle", "voice"]) if (typeof bible[key] !== "string" || !(bible[key] as string).trim() || (bible[key] as string).length > 400) throw new ToolError(`bible.${key}는 1~400자 문장이어야 합니다.`, { code: "invalid-args" });
      if (!Array.isArray(bible.motifs) || !bible.motifs.length || bible.motifs.length > 4 || bible.motifs.some(m => typeof m !== "string" || !m.trim() || m.length > 200)) throw new ToolError("bible.motifs는 1~4개의 짧은 문장이어야 합니다.", { code: "invalid-args" });
    }
    return { summary: "샷 제작 계획을 확인했습니다. 이제 실제 그림과 장면을 제작하세요.", data: { plan: args, applied: false } };
  },
};

const showOpeningImage: ToolDefinition = {
  name: "show_opening_image",
  description: "장면/캐릭터의 실제 그림을 모델에게 전달한다.",
  mode: "read",
  parameters: { type: "object", additionalProperties: false, required: ["resourceId"], properties: { resourceId: { type: "string" } } },
  run(project, args): ToolExecResult {
    const resourceId = typeof args.resourceId === "string" ? args.resourceId.trim() : "";
    if (!resourceId || !hasOpeningImage(project, resourceId)) throw new ToolError("그림 리소스를 찾을 수 없습니다.", { code: "resource-not-found" });
    return { summary: `그림 ${resourceId}를 시각 전달 경로로 요청했습니다.`, data: { resourceId } };
  },
};

export const CINEMATIC_TOOLS: readonly ToolDefinition[] = [
  planOpening,
  showOpeningImage,
  getOpening,
  reviewOpening,
  setOpening,
  editOpening,
  removeOpening,
  listOpeningMedia,
  generateOpeningImage,
  runFfmpeg,
  getGameOver,
  setGameOver,
  generateGameOverImage,
];
