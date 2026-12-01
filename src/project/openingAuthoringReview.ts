import type { Project } from "./types";
import { openingAuthoringStatus } from "./openingAuthoringStatus";
import { animaticCaptionText } from "./openingAnimatic";
import { measureOpeningAnimatic, openingMeasurementSummary } from "./openingAnimaticMeasure";

/** 갈아끼우는 수치가 다르면 움직인다. */
const moves = (keys: readonly { value: number }[] | undefined): boolean => !!keys && keys.length > 1 && keys.some(k => k.value !== keys[0]!.value);

/**
 * 캐릭터를 그림 레이어로 걷게 한 오프닝 장면 — 맵 위 엔진 무대(author_opening_stage)로 할 일이다.
 * 대상: 코마 시트(sheet)나 걸음(walk)을 가진 그림 레이어가 x/y 키로 움직이는 것(캐릭터셋 보행). 큰 흉상이 미끄러져 들어오는 것은
 * 엔진이 못 보여 주므로 대상이 아니다(시트·걸음 없음). 무대가 이미 있으면 나머지 그림 장면도 같은 기준으로 본다.
 */
export function openingPictureWalkers(project: Pick<Project, 'system'>): { sceneId: string; layerIds: string[] }[] {
  const found: { sceneId: string; layerIds: string[] }[] = [];
  for (const scene of project.system.opening?.scenes ?? []) {
    if (scene.kind !== 'animatic') continue;
    const layerIds = scene.composition.layers
      .filter(l => l.kind === 'image' && (l.sheet || l.walk) && (moves(l.keys?.x) || moves(l.keys?.y)))
      .map(l => l.id);
    if (layerIds.length) found.push({ sceneId: scene.id, layerIds });
  }
  return found;
}

export const OPENING_PICTURE_WALKERS_CODE = 'opening-picture-walkers';

/** Structural clues for an author, never a score or proof of visual/playback quality. */
export function reviewOpeningAuthoring(project: Project) {
  const opening = project.system.opening;
  const warnings: string[] = [];
  const walkers = openingPictureWalkers(project);
  if (walkers.length) warnings.push(`${OPENING_PICTURE_WALKERS_CODE}: ${walkers.map(w => `${w.sceneId}(${w.layerIds.join(',')})`).join(' · ')} — 캐릭터를 그림 레이어로 걷게 했습니다. 실제 맵 위에서 엔진으로 연출하세요(author_opening_stage: 맵 NPC 가 이동 경로로 걷고 카메라·날씨·조명이 맵 그대로). 그림은 큰 흉상·CG 처럼 엔진이 못 보여 주는 것만 남깁니다.`);
  const scenes = (opening?.scenes ?? []).map((scene, index) => {
    const visibleText = [scene.narration, ...(scene.kind === 'animatic' ? [...scene.composition.layers.filter(l => l.kind === 'text').map(l => l.text ?? ''), ...animaticCaptionText(scene.composition)] : [])].filter(Boolean).join('\n');
    const narrationCharacters = [...visibleText.trim()].length;
    // A conservative heuristic for short Korean narration, not a reading-speed requirement.
    const estimatedReadingMs = narrationCharacters ? Math.ceil(1000 + narrationCharacters / 6 * 1000) : 0;
    if (narrationCharacters >= 100) warnings.push(`${scene.id}: 내레이션 ${narrationCharacters}자. 그림으로 전달할 내용을 줄일 수 있는지 검토하세요.`);
    if (scene.durationMs > 0 && estimatedReadingMs > scene.durationMs) {
      warnings.push(`${scene.id}: ${scene.durationMs}ms 안에 ${narrationCharacters}자를 읽어야 합니다. 실제 화면에서 읽을 시간을 확인하세요(추정 ${estimatedReadingMs}ms).`);
    }
    return {
      index, id: scene.id, kind: scene.kind,
      resourceId: scene.kind === "image" || scene.kind === "video" ? scene.resourceId : null,
      narrationPreview: [...visibleText].slice(0, 80).join(""), narrationCharacters, estimatedReadingMs,
      imageResourceIds: scene.kind === 'image' ? [scene.resourceId] : scene.kind === 'animatic' ? [...new Set(scene.composition.layers.filter(l => l.kind === 'image' && l.resourceId).map(l => l.resourceId!))] : [],
      durationMs: scene.durationMs,
      advance: scene.kind === "video" ? (scene.durationMs > 0 ? "timer-or-video-end" : "video-end")
        : scene.durationMs > 0 ? "timer-or-confirm" : "confirm",
      ...(scene.kind === "video" ? { confirmAvailableWhilePlaying: false, confirmWhenMediaBlocked: true } : {}),
      motion: scene.kind === "image" ? scene.motion : null,
      ...(scene.kind === "animatic" ? { engine3d: scene.composition.engine3d?.engine ?? null, layers: scene.composition.layers.map(l => ({ id: l.id, kind: l.kind, role: l.role, resourceId: l.resourceId, tracks: Object.keys(l.keys ?? {}), spriteLoop: !!l.sheet?.fps, region: l.region?.mode, walk: !!l.walk, captionCues: l.caption?.cues.length })), pixelGrid: scene.composition.pixelGrid ?? null, camera: scene.composition.camera, audioCueCount: scene.composition.audioCues?.length ?? 0 } : {}),
      narrationAudioResourceId: scene.narrationAudioResourceId ?? null,
    };
  });
  const imageUses = new Map<string, string[]>();
  for (const scene of scenes) for (const id of scene.imageResourceIds) {
    const uses = imageUses.get(id) ?? [];
    uses.push(scene.id); imageUses.set(id, uses);
  }
  const repeatedImages = [...imageUses].filter(([, ids]) => ids.length > 1)
    .map(([resourceId, sceneIds]) => ({ resourceId, sceneIds }));
  for (const repeat of repeatedImages) if (repeat.sceneIds.length >= 3) {
    warnings.push(`같은 그림 ${repeat.resourceId}를 ${repeat.sceneIds.length}장면에서 반복합니다. 의도된 반복인지, 사건·인물·구도가 실제로 달라지는지 그림을 직접 확인하세요.`);
  }
  const status = openingAuthoringStatus(project);
  if (!status.configuredToPlay) warnings.push("현재 설정으로는 새 게임에서 오프닝이 재생되지 않습니다.");
  if (status.defaultPlaceholder) warnings.push("기본 오프닝이 남아 있습니다. 작품의 사건과 첫 행동에 맞게 저작하세요.");
  const styleLock = measureOpeningAnimatic(project);
  warnings.push(...styleLock.issues);
  return {
    verificationScope: "configuration-review" as const,
    playbackVerified: false, visualInspectionVerified: false,
    authoringStatus: status,
    styleLock: { summary: styleLock.shots.length ? openingMeasurementSummary(styleLock) : "애니메틱 샷 없음", issueCount: styleLock.issues.length, grids: styleLock.distinctGrids, spriteScales: styleLock.distinctSpriteScales, captionSwitches: styleLock.captionSwitches, lowestCaptionContrast: styleLock.lowestCaptionContrast, emoteShotIds: styleLock.emoteShotIds, transitionCounts: styleLock.transitionCounts, shotMetrics: styleLock.shots.map(s => ({ id: s.id, durationMs: s.durationMs, movingCount: s.movingCount, moving: s.moving.map(m => `${m.id}:${m.what}`), planes: s.planes, hasCamera: s.hasCamera })) },
    sceneCount: scenes.length, distinctImageCount: imageUses.size,
    // Videos may end early and duration 0 may await input/video end: never claim an exact runtime.
    scheduledDurationMs: scenes.reduce((sum, scene) => sum + scene.durationMs, 0),
    automaticDurationMs: scenes.length > 0 && scenes.every(scene => scene.kind !== "video" && scene.durationMs > 0)
      ? scenes.reduce((sum, scene) => sum + scene.durationMs, 0) : null,
    confirmationSceneIds: scenes.filter(scene => scene.advance === "confirm").map(scene => scene.id),
    musicResourceId: opening?.musicResourceId ?? null,
    repeatedImages, scenes, warnings,
    remainingReview: [
      "그림을 직접 보고 장면별 사건·인물·구도와 기존 캐릭터 외형을 확인한다.",
      "정지 그림의 pan/zoom을 인물 행동 애니메이션으로 보고하지 않는다.",
      "영역 루프·빛줄기·말풍선·자막·걷기는 실제 시간 표본으로 확인한다 — 구조 목록은 그림을 본 증거가 아니다.",
      "출하 플레이어 New Game에서 정상 완료·건너뛰기·그림 로드·문구 가독성·음악 유지/종료·첫 맵 진입을 확인한다.",
    ],
  };
}
