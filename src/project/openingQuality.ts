/**
 * 오프닝 완성도 판정 — 형식(해상도·도트 격자 여부)이 아니라 「실제로 움직이는 그림 장면이 충분히 있는가」만 본다.
 *
 * 왜(2026-11-29 오너 「오프닝을 강제로 렌더링 다운그레이드」): 완료 검사가 pixelGrid(384×216) 샷만 세어서
 * compose_opening(480×270, 격자 없음)·폴른 스타 같은 고해상도 오프닝을 「미완」으로 떨어뜨리고, 모델을 64색 도트 격자로 밀었다.
 * 이제 도트 격자·고해상도 일러스트·시차 파노라마 무엇이든 움직이는 그림 샷이면 똑같이 센다.
 */
import type { CinematicScene, CinematicSequence } from "@/project/cinematicSettings";
import type { AnimaticKey, OpeningAnimatic } from "@/project/openingAnimatic";

/** 움직이는 그림 샷이 이만큼은 있어야 「도입」이다(compose_opening 중간 등급이 2–4샷). */
export const MIN_MOVING_OPENING_SHOTS = 2;
/** 움직이는 샷 길이의 합 하한(ms). 제목 카드 한 장(4초)으로 끝내지 못하게. */
export const MIN_MOVING_OPENING_MS = 8_000;
/** 엔진 무대(author_opening_stage)는 길이를 미리 모른다 — 움직이는 샷 하나, 이만큼으로 친다. */
const STAGE_NOMINAL_MS = 8_000;

type AnimaticScene = Extract<CinematicScene, { kind: "animatic" }>;

const changes = (keys: readonly AnimaticKey[] | undefined): boolean =>
  !!keys && keys.length > 1 && keys.some((k) => Math.abs(k.value - keys[0]!.value) > 1e-6);

/** 카메라가 움직이는가(이동·줌·회전 키가 실제로 바뀌거나 흔들림). */
export function animaticCameraMoves(a: OpeningAnimatic): boolean {
  const c = a.camera;
  if (!c) return false;
  if (c.shake && c.shake.amplitude > 0 && c.shake.durationMs > 0) return true;
  return changes(c.keys?.x) || changes(c.keys?.y) || changes(c.keys?.zoom) || changes(c.keys?.rotation);
}

/** 샷 안에서 무엇이든 움직이는가 — 카메라, 키프레임, 스프라이트 루프·걷기, 입자·빛기둥·맥동 빛, 영역 루프. */
export function animaticHasMotion(a: OpeningAnimatic): boolean {
  if (a.engine3d || animaticCameraMoves(a) || !!a.ground) return true;
  return a.layers.some((l) =>
    Object.values(l.keys ?? {}).some((track) => changes(track))
    || (l.sheet ? l.sheet.fps > 0 && l.sheet.count > 1 : false)
    || !!l.walk
    || !!l.region
    || !!l.boil
    || (l.kind === "path" && (l.path?.drawMs ?? 0) > 0)
    || l.kind === "particles"
    || l.kind === "shaft"
    || (l.kind === "glow" && !!l.glow?.pulse && (l.glow.pulse.amount ?? 0) > 0)
    || l.kind === "emote");
}

/** 그림이 있는 샷인가 — 검은 화면에 글자만 있는 카드는 아니다(순수 벡터·지평선·경로 연출은 포함). */
export function animaticHasPicture(a: OpeningAnimatic): boolean {
  if (a.engine3d || a.ground) return true;
  if (a.layers.some((l) => l.kind === "image" || l.kind === "path")) return true;
  const graphicLayers = a.layers.filter((l) => l.kind === "shape" || l.kind === "glow" || l.kind === "shaft" || l.kind === "particles");
  return graphicLayers.length >= 3;
}

/** 형식과 무관하게 「움직이는 그림 샷」으로 세는 장면. */
export function isMovingPictureShot(scene: CinematicScene): scene is AnimaticScene {
  return scene.kind === "animatic" && !!scene.composition && animaticHasPicture(scene.composition) && animaticHasMotion(scene.composition);
}

export type OpeningQuality = {
  readonly movingShots: readonly string[];
  readonly movingMs: number;
  readonly hasStage: boolean;
  readonly hasStoryText: boolean;
  /** 도트 격자 샷 수 — 판정에는 쓰지 않는다(참고용). */
  readonly gridShots: number;
  readonly ok: boolean;
  /** ok 가 아닐 때 무엇이 모자란지(한국어 한 줄씩). */
  readonly shortfalls: readonly string[];
};

export function assessOpeningQuality(opening: CinematicSequence | undefined): OpeningQuality {
  const scenes = opening?.scenes ?? [];
  const moving = scenes.filter(isMovingPictureShot);
  const hasStage = !!opening?.stage;
  const movingMs = moving.reduce((sum, s) => sum + Math.max(0, s.durationMs || 0), 0) + (hasStage ? STAGE_NOMINAL_MS : 0);
  const units = moving.reduce((sum, s) => sum + Math.max(1, s.composition.engine3d?.shots.length ?? 1), 0) + (hasStage ? MIN_MOVING_OPENING_SHOTS : 0);
  const hasStoryText = hasStage || scenes.some((s) => (s.narration ?? "").trim().length > 0
    || (s.kind === "animatic" && (
      Boolean(s.composition.engine3d?.shots.some((sh) => (sh.subtitle ?? "").trim().length > 0))
      || s.composition.layers.some((l) => (l.kind === "caption" && (l.caption?.cues.length ?? 0) > 0) || (l.kind === "text" && (l.text ?? "").trim().length > 0))
    )));
  const shortfalls: string[] = [];
  if (units < MIN_MOVING_OPENING_SHOTS) shortfalls.push(`움직이는 그림 샷이 ${units}개입니다(최소 ${MIN_MOVING_OPENING_SHOTS}개)`);
  if (movingMs < MIN_MOVING_OPENING_MS) shortfalls.push(`움직이는 샷 길이 합이 ${(movingMs / 1000).toFixed(1)}초입니다(최소 ${MIN_MOVING_OPENING_MS / 1000}초)`);
  if (!hasStoryText) shortfalls.push("자막·내레이션이 한 줄도 없습니다");
  return {
    movingShots: moving.map((s) => s.id),
    movingMs,
    hasStage,
    hasStoryText,
    gridShots: scenes.filter((s) => s.kind === "animatic" && !!s.composition?.pixelGrid).length,
    ok: shortfalls.length === 0,
    shortfalls,
  };
}

/** 모델에게 줄 공통 안내 — 한 가지 틀에 갇히지 않고 게임 시대·장르·호흡에 맞춰 오프닝 방식을 고른다. */
export const OPENING_STYLE_GUIDE =
  "오프닝 연출 방식은 한 가지 고정 공식이 아니라 게임 장르·시대·호흡에 맞춰 고르세요(형식은 강제하지 않으며, 움직이는 장면/무대가 충분한지만 봅니다): "
  + "① 3D / 2.5D 공간 시네마 — compose_3d_opening(hd2d-diorama 마을·일출 / depth-mesh-25d 2.5D 깊이 변위 CG / ps1-retro-3d 사이버펑크·호러 / pixelated-3d 해양·비공정·스팀펑크 / voxel-baked-ao 동화·부유섬·SRPG) "
  + "② 2D 60기법 · 백지 자유 합성 — compose_opening(sumi-ink-scroll 무림·조선 / stained-glass·tarot-spread·before-after 다크판타지·시간여행 / tactical-map·long-march 전쟁·원정 / clockwork-gears 스팀펑크 / split-panels·kinetic-beat 액션·추리, 또는 template:'custom' 자유 레이어) "
  + "③ 여백 에디토리얼 · 애니 리릭 OP — compose_opening(letterbox:0 + cameraFocus + editorialText + titleStyle:'airy-serif', 연애·청춘·감성 드라마) "
  + "④ 인게임 라이브 맵 무대 — author_opening_stage(실제 맵에서 인물이 걷고 감정 표현·대화한 뒤 즉시 조작 인계; 방탈출·주점·코미디·현장 도입, 또는 앞의 2D/3D 샷과 매치컷 하이브리드) "
  + "⑤ 넘김형 삽화 그림책 — make_opening_storybook(전설·우화·일기·사건 기록을 플레이어가 한 장씩 넘기며 읽는 도입) "
  + "⑥ 정통 레트로 도트 격자 — create_opening_animatic_shot 384×216 + set_opening_pixel_grid(8/16비트 콘솔 감성을 의도할 때).";
