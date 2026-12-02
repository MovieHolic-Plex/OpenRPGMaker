import { normalizeEasing, type EasingName } from "@/project/easing";
import { normalizeBlendMode, type BlendModeName } from "@/project/blendMode";
import {
  isParticlePreset,
  LETTERBOX_DEFAULT_PERCENT,
  normalizeLetterboxPercent,
  normalizeParticleDurationMs,
  normalizeParticleSizePercent,
  normalizeShakeDirection,
  PARTICLE_PRESETS,
  SHAKE_DIRECTIONS,
  SPRITE_POSES,
  SPRITE_TINT_NAMES,
  spriteTintHex,
  type ParticlePreset,
  type ShakeDirection,
  type SpritePose,
} from "@/project/eventCommands/cinematicStaging";
import { clampEmoteDurationMs, EMOTE_KINDS, type EmoteKind } from "@/project/emotes";
import { M2_COMMAND_CATALOG } from "@/project/eventCommands/m2Catalog";
import { MAP_BACKGROUND_FLOW_PERCENT_LIMIT } from "@/project/mapBackground";
import { PLAYER_MOVE_TARGET } from "@/project/moveRouteTarget";
import type { Command, Dir, FaceGraphic, M2CommandFields, M2CommandValue, MoveCommand, MoveRoute } from "@/project/types";
import { CUTSCENE_END_LABEL } from "@/player/cutsceneControl";

export type CutsceneBeat =
  | CutsceneSayBeat
  | CutsceneMoveActorBeat
  | CutsceneCameraBeat
  | CutscenePictureBeat
  | CutsceneMusicBeat
  | CutsceneFadeBeat
  | CutsceneTintBeat
  | CutsceneDistortBeat
  | CutsceneBackgroundBeat
  | CutsceneFlashBeat
  | CutsceneAnimationBeat
  | CutsceneShakeBeat
  | CutsceneChangeTileBeat
  | CutsceneWaitBeat
  | CutsceneParallelBeat
  | CutsceneLabelBeat
  | CutsceneJumpBeat
  | CutsceneSwitchBeat
  | CutsceneTransferBeat
  | CutsceneEndingBeat
  | CutsceneLetterboxBeat
  | CutsceneFreezeBeat
  | CutsceneParticlesBeat
  | CutsceneLookBeat
  | CutsceneEmoteBeat
  | CutsceneWeatherBeat
  | CutsceneApproachBeat
  | CutsceneFaceEachOtherBeat
  | CutsceneFaceTowardBeat
  | CutsceneDoorwayBeat
  | CutsceneClashBeat;

/**
 * 근접 공방·투닥투닥·진지한 결투 연출(clash) — 포즈 없는 일반 NPC도 걷기 칩셋 그대로
 * pace(slow/normal/fast) · mood(comic/serious/heavy/desperate) · style(duel/brawl/shove/cross) 조합으로
 * 가벼운 실랑이부터 느리고 묵직한 검극·일섬까지 연출한다. Actor1 기반 NPC는 자동으로 ActorPoses가 적용된다.
 */
export type CutsceneClashPair = {
  readonly a: string;
  readonly b: string;
  /** A가 B를 바라보는 방향(생략 시 상위 beat.dir 또는 "right"). */
  readonly dir?: Dir;
};

export type CutsceneClashBeat = {
  readonly kind: "clash";
  /** 첫 인물("player"·이벤트 id). */
  readonly a: string;
  /** 둘째 인물("player"·이벤트 id). */
  readonly b: string;
  /** 동시 다인 난투용 추가 페어(최대 3쌍 추가 = 총 4쌍·8명 동시 격돌). */
  readonly extraPairs?: readonly CutsceneClashPair[];
  /** 공방 합 수(1~4, 기본 2; cross 스타일은 1). */
  readonly rounds?: number;
  /** duel=교대 돌진 공방(기본), brawl=만화식 몸싸움 난투, shove=밀치기, cross=긴 대치 후 스쳐 지나는 일섬. */
  readonly style?: "duel" | "brawl" | "shove" | "cross";
  /** 속도·템포: slow(느리고 묵직·지친 호흡) · normal(기본) · fast(급박·난타). */
  readonly pace?: "slow" | "normal" | "fast";
  /** 분위기: comic(말풍선·경쾌) · serious(말풍선 없음·대치 정적·잔상·진지) · heavy(강한 일격·큰 반동) · desperate(느리고 비틀거리는 처절한 싸움). */
  readonly mood?: "comic" | "serious" | "heavy" | "desperate";
  /** 마무리: none(원복) · knockback(B 뒤로 튕김) · kneelA/kneelB(한쪽 무릎 꿇기, 진지용) · fallA/fallB(쓰러짐). */
  readonly finisher?: "none" | "knockback" | "kneelA" | "kneelB" | "fallA" | "fallB";
  /** A가 B를 바라보는 방향(생략 시 "right"). */
  readonly dir?: Dir;
  /** 타격 효과음 리소스 id(생략 시 기본 타격음). */
  readonly se?: string;
  /** 타격 순간 재생할 전투 애니메이션 id(선택). */
  readonly animationId?: string;
};

/**
 * 인물 연출 기본기(2026-10-22). 걸음을 손으로 늘어놓지 말고 «누구 곁으로»·«서로 본다»를 선언한다 —
 * 실행 순간의 실제 위치로 길을 찾고 방향을 계산한다(player/playSceneApproach.ts).
 */
export type CutsceneApproachBeat = {
  readonly kind: "approach";
  /** 걸어가는 인물: "player" 또는 이벤트 id. */
  readonly actor: string;
  /** 다가갈 대상: "player"·이벤트 id. 칸이면 x,y. */
  readonly target?: string;
  readonly x?: number;
  readonly y?: number;
  /** 말 거리(칸). 기본 1 = 바로 옆. */
  readonly distance?: number;
  readonly wait?: boolean;
};
/**
 * 문으로 나가기·들어오기(2026-10-22). 나가기는 문 칸 «위로» 걸어 들어가 문 소리와 함께 사라진다 — 한 칸 앞에서 지우지 않는다.
 * 들어오기는 문 칸에 나타나 한 걸음 들어선다. door: 문(이동) 이벤트 id·이름, 칸이면 x,y, 둘 다 없으면 가장 가까운 문.
 */
export type CutsceneDoorwayBeat = {
  readonly kind: "exitVia" | "enterVia";
  readonly actor: string;
  readonly door?: string;
  readonly x?: number;
  readonly y?: number;
  /** 들어오는 걸음 방향(enterVia). */
  readonly dir?: Dir;
  readonly se?: string;
  readonly closeSe?: string;
  readonly wait?: boolean;
};
export type CutsceneFaceEachOtherBeat = { readonly kind: "faceEachOther"; readonly a: string; readonly b: string };
export type CutsceneFaceTowardBeat = { readonly kind: "faceToward"; readonly actor: string; readonly target?: string; readonly x?: number; readonly y?: number };

export type CutsceneSayBeat = {
  readonly kind: "say";
  readonly speaker?: string;
  readonly face?: Partial<FaceGraphic>;
  readonly text?: string;
  readonly lines?: readonly string[];
  readonly emotion?: string;
  readonly autoAdvance?: boolean;
  /** 대사 종류(narration·thought·sign…) — src/project/dialogueStyles.ts DIALOGUE_CONTEXTS. */
  readonly context?: string;
  /** 이 대사만 다른 대화창 스타일. 보통은 비워 두고 화자 프로필·프로젝트 기본을 따른다. */
  readonly style?: string;
  /** 대사 그릇(box·balloon·bark·corner). 흘림·코너는 게임을 멈추지 않는다. */
  readonly container?: string;
  /** 대화창 위치 — auto(주인공을 가리지 않게 자동)·top·center·bottom. 인물이 화면 아래쪽에 있으면 top. 흉상·전신 초상이 있는 줄은 항상 아래. */
  readonly position?: "auto" | "top" | "center" | "bottom";
  /** 말하는 맵 위 인물("player"·이벤트 id). 비우면 speaker 이름으로 찾는다. */
  readonly actor?: string;
  /** 듣는 인물("player"·이벤트 id). 비우면 NPC 대사는 주인공, 주인공 대사는 방금 말한 NPC. */
  readonly to?: string;
  /** false 면 말하는 인물이 듣는 쪽으로 돌지 않는다(등 돌린 채 말하기). */
  readonly autoFace?: boolean;
  /** 멀리서 부르는 한마디(점원 인사·길 건너 부르기) — 거리 검사를 하지 않는다. */
  readonly calling?: boolean;
};

export type CutsceneMoveActorBeat = {
  readonly kind: "moveActor";
  readonly target?: string;
  readonly eventId?: string;
  readonly actor?: string;
  readonly route?: Partial<MoveRoute>;
  readonly moves?: readonly MoveCommand[];
  readonly wait?: boolean;
};

export type CutsceneCameraBeat = {
  readonly kind: "camera";
  readonly mode: "pan" | "follow" | "fixed" | "return";
  readonly target?: string | { readonly eventId?: string; readonly x?: number; readonly y?: number };
  readonly eventId?: string;
  readonly x?: number;
  readonly y?: number;
  readonly durationMs?: number;
  readonly wait?: boolean;
  readonly offsetX?: number;
  readonly offsetY?: number;
  readonly zoom?: number;
  /** 팬 곡선(생략 = 일정하게). */
  readonly easing?: EasingName;
};

export type CutscenePictureBeat = {
  readonly kind: "picture";
  readonly action: "show" | "move" | "erase";
  readonly pictureId?: string;
  readonly id?: string;
  readonly resourceId?: string;
  readonly x?: number;
  readonly y?: number;
  readonly scale?: number;
  readonly opacity?: number;
  readonly rotation?: number;
  readonly durationMs?: number;
  /** 이동 곡선(생략 = 일정하게). */
  readonly easing?: EasingName;
  /** 겹치기(생략 = 보통). 빛기둥·유령은 add, 그림자는 multiply. */
  readonly blendMode?: BlendModeName;
  readonly wait?: boolean;
  readonly waitForPicture?: boolean;
};

export type CutsceneMusicBeat = {
  readonly kind: "music";
  readonly action: "bgm" | "se" | "bgs" | "fade" | "stop";
  readonly resourceId?: string;
  readonly loop?: boolean;
  readonly durationMs?: number;
};

export type CutsceneFadeBeat = {
  readonly kind: "fade";
  readonly direction: "in" | "out";
  readonly durationMs?: number;
  readonly wait?: boolean;
};

export type CutsceneTintBeat = {
  readonly kind: "tint";
  readonly color?: string;
  readonly value?: string;
  readonly durationMs?: number;
  readonly wait?: boolean;
};

/**
 * 화면 왜곡 비트 — 이벤트 명령 「화면 효과」 의 물결·모자이크·기울기(지속형)로 컴파일된다.
 * 수중·꿈·시간 왜곡·회상 진입. 컷신이 끝나도(건너뛰어도) 마지막 상태가 남는다 — 끄려면 effect "clear".
 */
export type CutsceneDistortBeat = {
  readonly kind: "distort";
  readonly effect: "wave" | "mosaic" | "rotate" | "clear";
  /** 세기 — 물결 px(0~16)·모자이크 블록 px(0~32)·기울기 도(-180~180). 생략하면 기본 세기, 0 은 그 효과만 끄기. */
  readonly amount?: number;
  readonly durationMs?: number;
  readonly wait?: boolean;
};

/**
 * 먼 배경(파노라마) 비트 — 이벤트 명령 「먼 배경 변경」(m2-069)으로 컴파일된다.
 * 회상·꿈 장면에서 구름을 서서히 멈추거나(flowPercent 0) 빠르게(200) 하고, imageId 를 주면 그림도 바꾼다.
 * 비우면 그림은 그대로 두고 흐름만 바꾼다. 컷신이 끝나면(건너뛰어도) 마지막 흐름 상태가 즉시 다시 걸린다.
 */
export type CutsceneBackgroundBeat = {
  readonly kind: "background";
  readonly imageId?: string;
  /** 0~400, 100 = 맵에 저작한 흐름 속도. 생략하면 100. */
  readonly flowPercent?: number;
  readonly durationMs?: number;
  readonly wait?: boolean;
};

/** 게임에 등록된 전투 애니메이션(화염·폭발·할퀴기…)을 맵 위 인물·이벤트 위에서 재생한다. 그림을 새로 만들지 않고 게임 소재로 공격을 보여 줄 때. */
export type CutsceneAnimationBeat = {
  readonly kind: "animation";
  readonly animationId: string;
  /** "player"(기본) 또는 이벤트 id. */
  readonly target?: string;
  readonly wait?: boolean;
};

export type CutsceneFlashBeat = {
  readonly kind: "flash";
  readonly color?: string;
  readonly durationMs?: number;
  readonly wait?: boolean;
};

/** 맵 칸 바꾸기 — 지나가는 대형 유닛이 부순 담장·깃발·지붕처럼 «세계가 반응»하는 연출(지형 변경 명령). 세션 동안 남는다. */
export type CutsceneChangeTileBeat = {
  readonly kind: "changeTile";
  readonly mapId: string;
  /** 왼쪽 위 칸. */
  readonly x: number;
  readonly y: number;
  /** 가로·세로 칸 수(기본 1, 합 64칸 이하). */
  readonly w?: number;
  readonly h?: number;
  /** 바꿀 층(기본 upper — 장식·지붕을 걷어낸다). */
  readonly layer?: "lower" | "upper";
  /** 칩셋 타일 번호. 0 = 비움(upper 에서 장식 제거). */
  readonly tile?: number;
};

export type CutsceneShakeBeat = {
  readonly kind: "shake";
  readonly intensity?: number;
  readonly durationMs?: number;
  /** 흔들 축 — horizontal(부딪힘)·vertical(지진·쿵)·both(기본). */
  readonly axis?: ShakeDirection;
  readonly wait?: boolean;
};

/**
 * 레터박스 — 영화식 위아래 검은 띠(「화면 효과」 letterbox). 컷신이 끝나면(건너뛰어도) 자동으로 걷힌다.
 * 다음 장면까지 띠를 남기려면 keep:true.
 */
export type CutsceneLetterboxBeat = {
  readonly kind: "letterbox";
  /** false 면 띠를 걷는다. 기본 true. */
  readonly show?: boolean;
  /** 띠 하나의 두께(화면 높이 %, 0~25). 기본 12. */
  readonly size?: number;
  readonly durationMs?: number;
  readonly wait?: boolean;
  readonly keep?: boolean;
};

/**
 * 정지 화면(만화식 프리즈 프레임, 「화면 효과」 freeze) — 지금 화면을 한 장 찍어 멈춘 그림으로 세운다. 부딪힘·첫 만남·결정적 순간에.
 * 대사는 그 위에 뜬다. 컷신이 끝나면(건너뛰어도) 자동으로 풀린다. show:false 로 직접 풀거나, 남기려면 keep:true.
 */
export type CutsceneFreezeBeat = {
  readonly kind: "freeze";
  /** false 면 푼다. 기본 true. */
  readonly show?: boolean;
  /** 색감 — warm(기본)·mono·sepia·cool·none. */
  readonly style?: "warm" | "mono" | "sepia" | "cool" | "none";
  /** 들어올 때 번쩍임이 빠지는(풀 때 걷히는) 시간. 기본 500. */
  readonly durationMs?: number;
  readonly wait?: boolean;
  readonly keep?: boolean;
};

/** 파티클 — 한 인물이나 한 칸에서 터지는 반짝임·불티·연기·폭발(「파티클 효과」). 흐름을 막지 않는다(wait 면 끝까지 기다림). */
export type CutsceneParticlesBeat = {
  readonly kind: "particles";
  readonly preset: ParticlePreset;
  /** "player" · 이벤트 id · "this-event". 생략하면 x,y 칸, 그것도 없으면 이 이벤트. */
  readonly target?: string;
  readonly eventId?: string;
  readonly x?: number;
  readonly y?: number;
  readonly durationMs?: number;
  /** 크기(%, 25~400, 기본 100) — 입자 그림과 퍼지는 거리를 같이 키운다. 1배 화면에서 작게 보이는 부딪힘·폭발에 150~250. */
  readonly sizePercent?: number;
  readonly wait?: boolean;
};

/**
 * 캐릭터 모습 효과(「모습 효과」) — 포즈(쓰러짐·웅크림·둥실)·색·뒤집기·기울기·잔상·불투명도.
 * 준 칸만 바꾸고 나머지는 앞 모습을 잇는다. reset:true 면 원래 모습에서 시작한다. 컷신이 끝나도 남는다.
 */
export type CutsceneLookBeat = {
  readonly kind: "look";
  readonly target?: string;
  readonly eventId?: string;
  readonly reset?: boolean;
  readonly pose?: SpritePose;
  /** red·blue·green·yellow·purple·gray·black·white 또는 #rrggbb, "none" = 원래 색. */
  readonly tint?: string;
  readonly tintFill?: boolean;
  readonly flip?: boolean;
  readonly angle?: number;
  readonly afterimage?: boolean;
  /** 0~1. */
  readonly alpha?: number;
  /** 서브타일 가로 변위(px, -24~24). */
  readonly offsetX?: number;
  /** 서브타일 세로 변위(px, -24~24). */
  readonly offsetY?: number;
  /** 고속 좌우 진동(난투·떨림). */
  readonly shiver?: boolean;
  /** 세로 압축률(0.5~1.4). */
  readonly squash?: number;
};

/** 머리 위 감정 말풍선(! ? 하트 …) — 이벤트 명령 showEmote. */
export type CutsceneEmoteBeat = {
  readonly kind: "emote";
  readonly target?: string;
  readonly eventId?: string;
  readonly emote: EmoteKind;
  readonly durationMs?: number;
  readonly wait?: boolean;
};

/** 날씨 — 이벤트 명령 setWeather. 컷신이 끝나도 남는다. */
export type CutsceneWeatherBeat = {
  readonly kind: "weather";
  readonly weather: "none" | "rain" | "storm" | "snow" | "fog" | "meteor" | "petals";
  /** 0~1. 기본 0.5. */
  readonly intensity?: number;
  readonly durationMs?: number;
};

export type CutsceneWaitBeat = {
  readonly kind: "wait";
  readonly ms: number;
};

export type CutsceneParallelBeat = {
  readonly kind: "parallel";
  readonly beats: readonly CutsceneBeat[];
};

export type CutsceneLabelBeat = {
  readonly kind: "label";
  readonly name: string;
};

export type CutsceneJumpBeat = {
  readonly kind: "jump";
  readonly name: string;
};

/**
 * 진행 스위치를 켠다. `switchId` 면 전역 스위치, `key`(A~D) 면 이 이벤트의 셀프 스위치.
 * 컷신이 «다음 장면을 여는» 한 박자라서 비트로 둔다 — 없던 때는 기억 진입·문 열림 컷신을 script_cutscene 으로
 * 쓸 수 없어 조수가 upsert_event 에 대사만 늘어놓고 이동·카메라·페이드를 전부 버렸다(2026-09-24 회상 스토리 도그푸딩).
 */
export type CutsceneSwitchBeat = {
  readonly kind: "switch";
  readonly switchId?: string;
  readonly key?: string;
  readonly value?: boolean;
};

/** 다른 맵(다음 기억)으로 옮긴다. 컷신은 옮긴 맵에서 이어서 끝난다(잠금 해제·정리 포함). */
export type CutsceneTransferBeat = {
  readonly kind: "transfer";
  readonly mapId: string;
  readonly x: number;
  readonly y: number;
  readonly facing?: "up" | "down" | "left" | "right" | "retain";
  readonly fade?: "black" | "white" | "none";
};

/** 엔딩을 부른다. endingId 생략 시 조건이 맞는 최우선 엔딩. */
export type CutsceneEndingBeat = {
  readonly kind: "ending";
  readonly endingId?: string;
};

export type CutsceneValidationContext = {
  readonly eventIds?: ReadonlySet<string>;
  readonly resourceIds?: ReadonlySet<string>;
  readonly mapIds?: ReadonlySet<string>;
  readonly switchIds?: ReadonlySet<string>;
  readonly endingIds?: ReadonlySet<string>;
};

export type CutsceneCompileOptions = {
  readonly skippable?: boolean;
  /**
   * 컷신 앞에서 이미 떠 있던 얼굴(부른 이벤트의 changeFace·페이지 외형)을 지우고 시작한다.
   * 엔딩 에필로그처럼 «다른 장면»으로 이어지는 컷신에 쓴다 — 안 지우면 에필로그 전 줄이
   * 엔딩을 부른 NPC 얼굴로 나왔다(2026-09-23 도그푸딩: 내레이션·루미아·카일 모두 할아버지 얼굴).
   */
  readonly resetFace?: boolean;
  readonly context?: CutsceneValidationContext;
};

export class CutsceneValidationError extends Error {
  readonly reasons: readonly string[];

  constructor(reasons: readonly string[]) {
    super(reasons.join("\n"));
    this.name = "CutsceneValidationError";
    this.reasons = reasons;
  }
}

type FinalPictureState = {
  readonly pictureId: string;
  readonly erased?: boolean;
  readonly resourceId?: string;
  readonly x?: number;
  readonly y?: number;
  readonly scale?: number;
  readonly opacity?: number;
  readonly rotation?: number;
  readonly blendMode?: BlendModeName;
};

type FinalCameraState = {
  readonly fields: M2CommandFields;
};

type FinalTintState = {
  readonly color?: string;
  readonly value?: string;
};

type ShownFace = { readonly key: string; readonly speaker?: string };

type CompileState = {
  readonly pictures: Map<string, FinalPictureState>;
  /** 화자별로 이 컷신에서 지정된 얼굴. */
  readonly faces: Map<string, Partial<FaceGraphic>>;
  /** 이 컷신이 마지막으로 띄운 얼굴. undefined 면 컷신 밖에서 물려받은 상태(모름). */
  shownFace?: ShownFace;
  camera?: FinalCameraState;
  tint?: FinalTintState;
  background?: { readonly resourceId: string; readonly flowPercent: number };
  /** 왜곡 비트의 끝 상태. clear 뒤에 다시 건 축만 axes 에 남는다. */
  distort?: { readonly clear: boolean; readonly axes: Partial<Record<"wave" | "mosaic" | "rotate", number | undefined>> };
  /** 레터박스 끝 상태. keep 이 아니면 정리 단계가 걷는다. */
  letterbox?: { readonly percent: number; readonly keep: boolean };
  /** 정지 화면 끝 상태. keep 이 아니면 정리 단계가 푼다. */
  freeze?: { readonly on: boolean; readonly style: string; readonly keep: boolean };
  /** 모습 효과 명령들 — 정리 단계가 순서대로 다시 걸어 건너뛰어도 끝 모습이 같다. */
  readonly looks: M2CommandFields[];
  /** 마지막 날씨 — 정리 단계가 전환 없이 다시 건다. */
  weather?: { readonly weather: CutsceneWeatherBeat["weather"]; readonly intensity: number };
};

/**
 * 엔딩 에필로그 안의 `ending` beat 를 뺀다. 에필로그는 이미 엔딩 안이다 — 같은 엔딩을 다시 부르면
 * 에필로그가 처음부터 다시 돌아 검은 화면에서 끝없이 반복됐다(추리 도그푸딩 gen: 에필로그 끝에 {kind:"ending"}).
 * 빠진 개수를 함께 돌려준다.
 */
// Shake Screen 의 intensity 는 select(문자열 "1"/"3"/"6"/"10") 라 숫자를 그대로 넣으면 명령 형식 검사가
// 「문자열이 아닙니다」로 script_cutscene 전체를 거절한다(추리 도그푸딩 5회차). 가까운 선택지로 맞추고,
// 런타임이 읽는 value 도 같이 채운다.
const SHAKE_INTENSITY_STEPS = [1, 3, 6, 10] as const;
function shakeFields(beat: CutsceneShakeBeat): Record<string, string | number> {
  const raw = typeof beat.intensity === "number" && Number.isFinite(beat.intensity) ? beat.intensity : 3;
  const step = SHAKE_INTENSITY_STEPS.reduce((best, value) => (Math.abs(value - raw) < Math.abs(best - raw) ? value : best), 3);
  const axis = normalizeShakeDirection(beat.axis);
  return { value: step, intensity: String(step), durationMs: durationMs(beat.durationMs, 400), ...(axis !== "both" ? { direction: axis } : {}) };
}

/** 대상 문자열 → 「어디에/누구」 필드. player · this-event · 이벤트 id. */
function stagingTargetFields(target: string | undefined, eventId: string | undefined): M2CommandFields {
  const id = (eventId ?? target ?? "").trim();
  if (id === "player") return { target: "player" };
  if (!id || id === "this-event") return { target: "this-event" };
  return { target: "event", eventId: id };
}

function compileLetterboxBeat(beat: CutsceneLetterboxBeat, state: CompileState, forceNonBlocking: boolean): Command[] {
  const show = beat.show !== false;
  const percent = show ? normalizeLetterboxPercent(beat.size, LETTERBOX_DEFAULT_PERCENT) : 0;
  const ms = durationMs(beat.durationMs, 400);
  state.letterbox = { percent, keep: beat.keep === true };
  const commands: Command[] = [
    m2Command("Screen Effect", percent > 0
      ? { effect: "letterbox", value: String(percent), durationMs: ms }
      : { effect: "clearLetterbox", value: "", durationMs: ms }),
  ];
  if (!forceNonBlocking && beat.wait === true && ms > 0) commands.push({ kind: "wait", ms });
  return commands;
}

const FREEZE_BEAT_STYLES: ReadonlySet<string> = new Set(["warm", "mono", "sepia", "cool", "none"]);
function compileFreezeBeat(beat: CutsceneFreezeBeat, state: CompileState, forceNonBlocking: boolean): Command[] {
  const on = beat.show !== false;
  const style = typeof beat.style === "string" && FREEZE_BEAT_STYLES.has(beat.style) ? beat.style : "warm";
  const ms = durationMs(beat.durationMs, 500);
  state.freeze = { on, style, keep: beat.keep === true };
  const commands: Command[] = [m2Command("Screen Effect", on ? { effect: "freeze", value: style, durationMs: ms } : { effect: "unfreeze", value: "", durationMs: ms })];
  if (!forceNonBlocking && beat.wait === true && ms > 0) commands.push({ kind: "wait", ms });
  return commands;
}

function particleFields(beat: CutsceneParticlesBeat, forceNonBlocking: boolean): M2CommandFields {
  const onTile = beat.target === undefined && beat.eventId === undefined && beat.x !== undefined && beat.y !== undefined;
  return m2Fields({
    preset: isParticlePreset(beat.preset) ? beat.preset : "sparkle",
    ...(onTile ? { target: "tile", x: Math.round(beat.x ?? 0), y: Math.round(beat.y ?? 0) } : stagingTargetFields(beat.target, beat.eventId)),
    durationMs: normalizeParticleDurationMs(beat.durationMs),
    ...(beat.sizePercent !== undefined ? { sizePercent: normalizeParticleSizePercent(beat.sizePercent) } : {}),
    wait: forceNonBlocking ? false : beat.wait === true,
  });
}

function onOff(value: boolean | undefined): string | undefined {
  return value === undefined ? undefined : value ? "on" : "off";
}

function lookFields(beat: CutsceneLookBeat): M2CommandFields {
  return m2Fields({
    ...stagingTargetFields(beat.target, beat.eventId),
    reset: beat.reset === true ? true : undefined,
    pose: beat.pose,
    // 명령의 색 선택지는 이름 있는 색뿐이라 #rrggbb 는 직접 색 칸으로 보낸다.
    ...(beat.tint !== undefined && beat.tint.trim().startsWith("#") ? { tintHex: beat.tint.trim() } : { tint: beat.tint?.trim().toLowerCase() }),
    tintFill: onOff(beat.tintFill),
    flip: onOff(beat.flip),
    afterimage: onOff(beat.afterimage),
    angle: beat.angle !== undefined && Number.isFinite(beat.angle) ? String(beat.angle) : undefined,
    // 명령 폼은 불투명도를 % 로 받는다.
    opacity: beat.alpha !== undefined && Number.isFinite(beat.alpha) ? String(Math.round(Math.max(0, Math.min(1, beat.alpha)) * 100)) : undefined,
    offsetX: beat.offsetX !== undefined && Number.isFinite(beat.offsetX) ? String(Math.round(beat.offsetX)) : undefined,
    offsetY: beat.offsetY !== undefined && Number.isFinite(beat.offsetY) ? String(Math.round(beat.offsetY)) : undefined,
    shiver: onOff(beat.shiver),
    squash: beat.squash !== undefined && Number.isFinite(beat.squash) ? String(beat.squash) : undefined,
  });
}

function clashVector(dir: Dir): { readonly dx: number; readonly dy: number } {
  switch (dir) {
    case "left": return { dx: -1, dy: 0 };
    case "up": return { dx: 0, dy: -1 };
    case "down": return { dx: 0, dy: 1 };
    case "right":
    default: return { dx: 1, dy: 0 };
  }
}

function compileClashBeat(beat: CutsceneClashBeat, state: CompileState): Command[] {
  const extraInput = Array.isArray(beat.extraPairs) ? beat.extraPairs : [];
  const rawPairs: ReadonlyArray<{ readonly a: string; readonly b: string; readonly dir: Dir }> = [
    { a: beat.a.trim(), b: beat.b.trim(), dir: beat.dir ?? "right" },
    ...extraInput
      .filter((p) => p && typeof p.a === "string" && p.a.trim() && typeof p.b === "string" && p.b.trim())
      .slice(0, 3)
      .map((p) => ({ a: p.a.trim(), b: p.b.trim(), dir: p.dir ?? beat.dir ?? "right" })),
  ];
  const pairs = rawPairs.map((p) => ({
    a: p.a,
    b: p.b,
    aRef: stageRef(p.a),
    bRef: stageRef(p.b),
    vec: clashVector(p.dir),
  }));
  const primary = pairs[0]!;
  const aTarget = primary.a;
  const bTarget = primary.b;
  const vec = primary.vec;
  const multi = pairs.length > 1;
  const style = beat.style ?? "duel";
  const mood = beat.mood ?? (style === "brawl" ? "comic" : style === "cross" ? "serious" : "comic");
  const pace = beat.pace ?? (mood === "desperate" || mood === "heavy" ? "slow" : "normal");
  const paceMul = pace === "slow" ? 1.85 : pace === "fast" ? 0.65 : 1;
  const ms = (base: number): number => Math.max(45, Math.round(base * paceMul));
  const rounds = Math.max(1, Math.min(4, Math.round(beat.rounds ?? (style === "cross" ? 1 : 2))));
  const finisher = beat.finisher ?? "none";
  const seId = beat.se !== undefined ? beat.se.trim() : "cc0-se-osx-hit-03";
  const showComicEmotes = mood === "comic";
  const commands: Command[] = [];
  const lookCmd = (target: string, fields: Omit<CutsceneLookBeat, "kind" | "target">): Command => {
    const f = lookFields({ kind: "look", target, ...fields });
    state.looks.push(f);
    return m2Command("Sprite Look", f);
  };
  const pushLookUnique = (touched: Set<string>, target: string, fields: Omit<CutsceneLookBeat, "kind" | "target">): void => {
    if (touched.has(target)) return;
    touched.add(target);
    commands.push(lookCmd(target, fields));
  };
  const particlesCmd = (target: string, preset: ParticlePreset, durationMs: number, sizePercent = 80): Command =>
    m2Command("Particle Effect", particleFields({ kind: "particles", target, preset, durationMs, sizePercent }, true));
  const emoteCmd = (target: string, emote: EmoteKind, durationMs = 500): Command =>
    compileEmoteBeat({ kind: "emote", target, emote, durationMs }, true)[0]!;
  const shakeCmd = (intensity: number, durationMs: number): Command =>
    m2Command("Shake Screen", { intensity: String(intensity), durationMs, direction: vec.dx !== 0 ? "horizontal" : "vertical", wait: false });
  const seCmd = (): Command[] => (seId ? [{ kind: "playAudio", resourceId: seId, channel: "se", loop: false }] : []);
  const animCmd = (target: string): Command[] => {
    if (!beat.animationId) return [];
    const t = target === "player" || target === "@player" ? "player" : { eventId: target };
    return [{ kind: "showAnimation", target: t, animationId: beat.animationId, wait: false }];
  };

  // 먼저 모든 페어 마주 보기 (마지막 이동만 wait: true)
  const turned = new Set<string>();
  const turnSteps: Array<{ eventId: string; target: string }> = [];
  for (const p of pairs) {
    if (!turned.has(p.aRef)) { turned.add(p.aRef); turnSteps.push({ eventId: p.aRef, target: p.bRef }); }
    if (!turned.has(p.bRef)) { turned.add(p.bRef); turnSteps.push({ eventId: p.bRef, target: p.aRef }); }
  }
  turnSteps.forEach((step, idx) => {
    commands.push({
      kind: "moveEvent",
      eventId: step.eventId,
      route: { moves: [{ kind: "turnToward", target: step.target }], repeat: false, wait: idx === turnSteps.length - 1 },
    });
  });

  if (style === "cross") {
    // 진지한 일섬(엇갈림 결투): 말풍선 없음 → 긴 대치 정적 → 낮게 자세 잡기 → 잔상 긋고 엇갈림 → 정적 뒤 피격
    commands.push({ kind: "wait", ms: ms(420) });
    // 1) 자세 낮추고 기 모음
    let touched = new Set<string>();
    for (const p of pairs) {
      pushLookUnique(touched, p.a, { reset: true, pose: "crouch", offsetX: -p.vec.dx * 5, offsetY: -p.vec.dy * 5 });
      pushLookUnique(touched, p.b, { reset: true, pose: "crouch", offsetX: p.vec.dx * 5, offsetY: p.vec.dy * 5 });
    }
    commands.push({ kind: "wait", ms: ms(280) });
    // 2) 고속 교차 일섬(잔상 + 날카로운 작은 섬광 + 짧은 히트스톱)
    touched = new Set<string>();
    for (const p of pairs) {
      pushLookUnique(touched, p.a, { reset: true, pose: "slash", offsetX: p.vec.dx * 22, offsetY: p.vec.dy * 22, afterimage: true, squash: 1.08 });
      pushLookUnique(touched, p.b, { reset: true, pose: "slash", offsetX: -p.vec.dx * 22, offsetY: -p.vec.dy * 22, afterimage: true, squash: 1.08 });
      commands.push(particlesCmd(p.b, "sparkle", 260, multi ? 60 : 75));
    }
    commands.push(
      ...animCmd(bTarget),
      ...seCmd(),
      shakeCmd(mood === "heavy" ? 6 : 3, 130),
      { kind: "wait", ms: ms(120) },
    );
    // 3) 스쳐 지나간 뒤 정적 (반대편에 선 채 잠시 침묵)
    touched = new Set<string>();
    for (const p of pairs) {
      pushLookUnique(touched, p.a, { reset: true, offsetX: p.vec.dx * 22, offsetY: p.vec.dy * 22 });
      pushLookUnique(touched, p.b, { reset: true, offsetX: -p.vec.dx * 22, offsetY: -p.vec.dy * 22 });
    }
    commands.push({ kind: "wait", ms: ms(380) });
    // 4) 뒤늦게 승부가 갈리는 피격 충격
    const loser = finisher === "fallA" || finisher === "kneelA" ? aTarget : bTarget;
    const loserSign = loser === aTarget ? 1 : -1;
    touched = new Set<string>();
    pushLookUnique(touched, loser, { reset: true, pose: "hurt", tint: "white", tintFill: true, offsetX: vec.dx * 22 * loserSign, offsetY: vec.dy * 22 * loserSign, squash: 0.8 });
    for (let pi = 1; pi < pairs.length; pi += 1) {
      const p = pairs[pi]!;
      pushLookUnique(touched, p.b, { reset: true, pose: "hurt", tint: "white", tintFill: true, offsetX: -p.vec.dx * 22, offsetY: -p.vec.dy * 22, squash: 0.8 });
    }
    commands.push(
      particlesCmd(loser, "dust", 280, 70),
      ...seCmd(),
      shakeCmd(3, 140),
      { kind: "wait", ms: 90 },
    );
    touched = new Set<string>();
    pushLookUnique(touched, loser, { reset: true, pose: "hurt", offsetX: vec.dx * 22 * loserSign, offsetY: vec.dy * 22 * loserSign, shiver: true, squash: 0.82 });
    for (let pi = 1; pi < pairs.length; pi += 1) {
      const p = pairs[pi]!;
      pushLookUnique(touched, p.b, { reset: true, pose: "hurt", offsetX: -p.vec.dx * 22, offsetY: -p.vec.dy * 22, shiver: true, squash: 0.82 });
    }
    commands.push({ kind: "wait", ms: ms(220) });
  } else if (style === "brawl") {
    // 담백한 만화식 투닥투닥 난투 (다인 페어는 위상을 엇갈리게 배치해 동시 난투감 강조)
    if (showComicEmotes) {
      const emoted = new Set<string>();
      for (let pi = 0; pi < pairs.length; pi += 1) {
        const p = pairs[pi]!;
        if (!emoted.has(p.a)) { emoted.add(p.a); commands.push(emoteCmd(p.a, pi % 2 === 0 ? "anger" : "exclamation", 700)); }
        if (!emoted.has(p.b)) { emoted.add(p.b); commands.push(emoteCmd(p.b, pi % 2 === 0 ? "exclamation" : "anger", 700)); }
      }
    }
    for (let r = 0; r < rounds; r += 1) {
      // 겹치는 인물이 있는 페어(예: 3인 난투 (A,B)+(C,B))는 역할(push/hurt)이 충돌하지 않도록 위상을 정렬한다.
      const roles = new Map<string, "push" | "hurt">();
      const roundPlans: Array<{ p: (typeof pairs)[number]; aPushes: boolean; swap: number }> = [];
      for (let pi = 0; pi < pairs.length; pi += 1) {
        const p = pairs[pi]!;
        let aPushes = (r + pi) % 2 === 0;
        const knownA = roles.get(p.a);
        const knownB = roles.get(p.b);
        if (knownA !== undefined && knownB !== undefined && knownA === knownB) {
          // 두 인물이 이미 같은 역할이면 이 라운드에서 충돌하는 타격을 생략
          continue;
        }
        if (knownA !== undefined) aPushes = knownA === "push";
        else if (knownB !== undefined) aPushes = knownB === "hurt";
        roles.set(p.a, aPushes ? "push" : "hurt");
        roles.set(p.b, aPushes ? "hurt" : "push");
        roundPlans.push({ p, aPushes, swap: aPushes ? 1 : -1 });
      }
      let touched = new Set<string>();
      const dusted = new Set<string>();
      for (const { p, aPushes, swap } of roundPlans) {
        pushLookUnique(touched, p.a, { reset: true, pose: aPushes ? "push" : "hurt", offsetX: p.vec.dx * 13 * swap, offsetY: p.vec.dy * 13 * swap, shiver: true, squash: 0.9, ...(!aPushes ? { tint: "white", tintFill: true } : {}) });
        pushLookUnique(touched, p.b, { reset: true, pose: aPushes ? "hurt" : "push", offsetX: -p.vec.dx * 13 * swap, offsetY: -p.vec.dy * 13 * swap, shiver: true, squash: 0.86, ...(aPushes ? { tint: "white", tintFill: true } : {}) });
        const hitTarget = aPushes ? p.b : p.a;
        if (!dusted.has(hitTarget)) {
          dusted.add(hitTarget);
          commands.push(particlesCmd(hitTarget, "dust", 320, multi ? 65 : 85));
        }
      }
      commands.push(
        ...animCmd(r % 2 === 0 ? bTarget : aTarget),
        ...seCmd(),
        shakeCmd(3, 120),
        { kind: "wait", ms: ms(90) },
      );
      touched = new Set<string>();
      for (const { p, swap } of roundPlans) {
        pushLookUnique(touched, p.a, { tint: "none", offsetX: p.vec.dx * 8 * swap, offsetY: p.vec.dy * 8 * swap, shiver: true });
        pushLookUnique(touched, p.b, { tint: "none", offsetX: -p.vec.dx * 8 * swap, offsetY: -p.vec.dy * 8 * swap, shiver: true });
      }
      commands.push({ kind: "wait", ms: ms(170) });
    }
    const endTouched = new Set<string>();
    for (const p of pairs) {
      pushLookUnique(endTouched, p.a, { reset: true, offsetX: -p.vec.dx * 7, offsetY: -p.vec.dy * 7, squash: 0.9 });
      pushLookUnique(endTouched, p.b, { reset: true, offsetX: p.vec.dx * 10, offsetY: p.vec.dy * 10, pose: "hurt", squash: 0.82 });
    }
    commands.push(
      particlesCmd(bTarget, "dust", 300, 80),
      ...seCmd(),
      shakeCmd(3, 140),
      { kind: "wait", ms: ms(190) },
    );
  } else {
    // duel / shove: mood & pace에 따라 진지·묵직·지침·경쾌하게 리듬과 강도를 조절
    const attackPose: SpritePose = style === "shove" ? "push" : "slash";
    const serious = mood === "serious" || mood === "heavy" || mood === "desperate";
    const windupPx = mood === "heavy" ? 7 : mood === "desperate" ? 3 : 5;
    const lungePx = mood === "heavy" ? 18 : mood === "desperate" ? 12 : 16;
    const recoilPx = mood === "heavy" ? 13 : mood === "desperate" ? 8 : 10;
    const hitStopBase = mood === "heavy" ? 150 : mood === "serious" ? 120 : 90;
    const shakePower = mood === "heavy" ? 6 : style === "shove" || mood === "desperate" ? 1 : 3;

    // 진지·묵직·지침 분위기는 첫 합 전 대치 정적(눈싸움)을 둔다
    if (serious) {
      if (mood === "desperate") {
        let touched = new Set<string>();
        for (const p of pairs) {
          pushLookUnique(touched, p.a, { reset: true, pose: "crouch", shiver: true });
          pushLookUnique(touched, p.b, { reset: true, pose: "crouch" });
        }
        commands.push({ kind: "wait", ms: ms(300) });
        touched = new Set<string>();
        for (const p of pairs) {
          pushLookUnique(touched, p.a, { reset: true });
          pushLookUnique(touched, p.b, { reset: true });
        }
      } else {
        commands.push({ kind: "wait", ms: ms(280) });
      }
    }

    for (let r = 0; r < rounds; r += 1) {
      // 겹치는 인물이 있는 페어(예: 3인 duel/shove (A,B)+(C,B))는 공격자/방어자 역할이 충돌하지 않도록 위상을 정렬한다.
      const roles = new Map<string, "atk" | "def">();
      const roundPlans: Array<{ p: (typeof pairs)[number]; atk: string; def: string; adx: number; ady: number }> = [];
      for (let pi = 0; pi < pairs.length; pi += 1) {
        const p = pairs[pi]!;
        let aAttacks = (r + pi) % 2 === 0;
        const knownA = roles.get(p.a);
        const knownB = roles.get(p.b);
        if (knownA !== undefined && knownB !== undefined && knownA === knownB) continue;
        if (knownA !== undefined) aAttacks = knownA === "atk";
        else if (knownB !== undefined) aAttacks = knownB === "def";
        roles.set(p.a, aAttacks ? "atk" : "def");
        roles.set(p.b, aAttacks ? "def" : "atk");
        const dirSign = aAttacks ? 1 : -1;
        roundPlans.push({
          p,
          atk: aAttacks ? p.a : p.b,
          def: aAttacks ? p.b : p.a,
          adx: p.vec.dx * dirSign,
          ady: p.vec.dy * dirSign,
        });
      }

      // 1) 예비 동작
      let touched = new Set<string>();
      for (const { atk, def, adx, ady } of roundPlans) {
        if (r === 0 && showComicEmotes && !touched.has(atk)) commands.push(emoteCmd(atk, "anger", 520));
        pushLookUnique(touched, atk, { reset: true, ...(mood === "heavy" ? { pose: "crouch" } : {}), offsetX: -adx * windupPx, offsetY: -ady * windupPx, squash: mood === "heavy" ? 0.85 : 0.91, ...(mood === "desperate" ? { shiver: true } : {}) });
        pushLookUnique(touched, def, { reset: true, pose: style === "duel" && (r > 0 || mood === "serious") ? "guard" : "normal" });
      }
      commands.push({ kind: "wait", ms: ms(mood === "heavy" ? 190 : mood === "desperate" ? 180 : 120) });

      // 2) 돌진 & 충돌
      touched = new Set<string>();
      const sparked = new Set<string>();
      for (const { atk, def, adx, ady } of roundPlans) {
        pushLookUnique(touched, atk, { reset: true, pose: attackPose, offsetX: adx * lungePx, offsetY: ady * lungePx, squash: mood === "heavy" ? 1.1 : 1.05, ...(mood === "serious" ? { afterimage: true } : {}) });
        pushLookUnique(touched, def, { reset: true, pose: "hurt", tint: "white", tintFill: true, offsetX: adx * 4, offsetY: ady * 4, squash: mood === "heavy" ? 0.76 : 0.82 });
        if (!sparked.has(def)) {
          sparked.add(def);
          commands.push(particlesCmd(def, style === "shove" || mood === "desperate" ? "dust" : "sparkle", 240, multi ? 55 : mood === "heavy" ? 85 : 65));
        }
      }
      commands.push(
        ...animCmd(r % 2 === 0 ? bTarget : aTarget),
        ...seCmd(),
        shakeCmd(shakePower, mood === "heavy" ? 180 : 110),
        { kind: "wait", ms: ms(hitStopBase) },
      );

      // 3) 피격 반동 & 떨림
      touched = new Set<string>();
      const dusted = new Set<string>();
      for (const { atk, def, adx, ady } of roundPlans) {
        pushLookUnique(touched, atk, { reset: true, pose: attackPose, offsetX: adx * Math.round(lungePx * 0.5), offsetY: ady * Math.round(lungePx * 0.5) });
        pushLookUnique(touched, def, { reset: true, pose: "hurt", offsetX: adx * recoilPx, offsetY: ady * recoilPx, shiver: true, squash: mood === "heavy" ? 0.76 : 0.8 });
        if (!dusted.has(def)) {
          dusted.add(def);
          commands.push(particlesCmd(def, "dust", 240, multi ? 55 : mood === "heavy" ? 85 : 65));
        }
      }
      commands.push({ kind: "wait", ms: ms(mood === "heavy" ? 210 : 170) });

      // 4) 원위치 복귀 & 호흡 (지친/느린 싸움은 다음 합 전 숨 고르기)
      touched = new Set<string>();
      for (const { atk, def } of roundPlans) {
        pushLookUnique(touched, atk, { reset: true, ...(mood === "desperate" ? { pose: "crouch" } : {}) });
        pushLookUnique(touched, def, { reset: true, ...(mood === "desperate" ? { pose: "crouch", shiver: true } : {}) });
      }
      commands.push({ kind: "wait", ms: ms(mood === "desperate" ? 260 : serious ? 200 : 130) });
    }
  }

  // 마무리 처리 (진지한 분위기는 땀 말풍선 없이 무릎 꿇기/쓰러짐으로 여운 유지; 추가 페어는 깔끔히 원복)
  const crossShift = style === "cross" ? 22 : 0;
  const resetExtras = (skip: ReadonlySet<string>): Command[] => {
    const out: Command[] = [];
    const seen = new Set(skip);
    for (let pi = 1; pi < pairs.length; pi += 1) {
      const p = pairs[pi]!;
      for (const actor of [p.a, p.b]) {
        if (seen.has(actor)) continue;
        seen.add(actor);
        out.push(lookCmd(actor, { reset: true }));
      }
    }
    return out;
  };
  if (finisher === "kneelA") {
    commands.push(
      lookCmd(aTarget, { reset: true, pose: "crouch", offsetX: vec.dx * crossShift, offsetY: vec.dy * crossShift, shiver: true }),
      lookCmd(bTarget, { reset: true, offsetX: -vec.dx * crossShift, offsetY: -vec.dy * crossShift }),
      ...resetExtras(new Set([aTarget, bTarget])),
      { kind: "wait", ms: ms(300) },
      lookCmd(aTarget, { reset: true, pose: "crouch", offsetX: vec.dx * crossShift, offsetY: vec.dy * crossShift }),
    );
  } else if (finisher === "kneelB") {
    commands.push(
      lookCmd(aTarget, { reset: true, offsetX: vec.dx * crossShift, offsetY: vec.dy * crossShift }),
      lookCmd(bTarget, { reset: true, pose: "crouch", offsetX: -vec.dx * crossShift, offsetY: -vec.dy * crossShift, shiver: true }),
      ...resetExtras(new Set([aTarget, bTarget])),
      { kind: "wait", ms: ms(300) },
      lookCmd(bTarget, { reset: true, pose: "crouch", offsetX: -vec.dx * crossShift, offsetY: -vec.dy * crossShift }),
    );
  } else if (finisher === "fallA") {
    commands.push(
      lookCmd(aTarget, { reset: true, pose: vec.dx >= 0 ? "fallenLeft" : "fallen", offsetX: vec.dx * crossShift, offsetY: vec.dy * crossShift }),
      lookCmd(bTarget, { reset: true, offsetX: -vec.dx * crossShift, offsetY: -vec.dy * crossShift }),
      ...resetExtras(new Set([aTarget, bTarget])),
      ...(showComicEmotes ? [emoteCmd(aTarget, "sweat", 700)] : []),
      { kind: "wait", ms: ms(260) },
    );
  } else if (finisher === "fallB") {
    commands.push(
      lookCmd(aTarget, { reset: true, offsetX: vec.dx * crossShift, offsetY: vec.dy * crossShift }),
      lookCmd(bTarget, { reset: true, pose: vec.dx >= 0 ? "fallen" : "fallenLeft", offsetX: -vec.dx * crossShift, offsetY: -vec.dy * crossShift }),
      ...resetExtras(new Set([aTarget, bTarget])),
      ...(showComicEmotes ? [emoteCmd(bTarget, "sweat", 700)] : []),
      { kind: "wait", ms: ms(260) },
    );
  } else if (finisher === "knockback") {
    commands.push(
      lookCmd(aTarget, { reset: true }),
      lookCmd(bTarget, { reset: true, pose: "hurt", offsetX: vec.dx * 12, offsetY: vec.dy * 12, shiver: true, squash: 0.82 }),
      ...resetExtras(new Set([aTarget, bTarget])),
      particlesCmd(bTarget, "dust", 320, 75),
      { kind: "wait", ms: ms(220) },
      lookCmd(bTarget, { reset: true }),
    );
  } else {
    commands.push(lookCmd(aTarget, { reset: true }), lookCmd(bTarget, { reset: true }), ...resetExtras(new Set([aTarget, bTarget])));
  }
  return commands;
}

function compileEmoteBeat(beat: CutsceneEmoteBeat, forceNonBlocking: boolean): Command[] {
  const id = (beat.eventId ?? beat.target ?? "").trim();
  const ms = clampEmoteDurationMs(beat.durationMs);
  const command: Command = {
    kind: "showEmote",
    target: !id || id === "player" ? "player" : { eventId: id === "this-event" ? "" : id },
    emote: (EMOTE_KINDS as readonly string[]).includes(beat.emote) ? beat.emote : "exclamation",
    durationMs: ms,
  };
  return !forceNonBlocking && beat.wait === true ? [command, { kind: "wait", ms }] : [command];
}

/**
 * 이벤트 명령 모양으로 쓴 대사 비트를 say 로 옮긴다 — `{kind:"text",body:"…"}`(문장 표시 명령의 모양).
 * 2026-09-24 갤러리 호러 r5: define_ending 세 번이 에필로그 전부를 이 모양으로 보내 스키마 enum 에서 통째로 튕겼고,
 * 패배 엔딩이 없어 set_life_flower 까지 연쇄로 실패했다. 문장 비트는 say 하나라 뜻이 겹치지 않는다.
 */
const SAY_KIND_ALIASES: ReadonlySet<string> = new Set(["text", "narrate", "narration", "dialogue", "message"]);
const SAY_TEXT_ALIASES = ["body", "message", "content", "line"] as const;
/**
 * kind 를 빠뜨린 비트의 kind 를 그 비트만 쓰는 칸으로 짐작한다. 2026-10-02 연출 기획 gen: 조수가
 * 대사·이동·모습 비트 10개에서 kind 를 빼고 보내(`{speaker,text}`, `{target,moves}`, `{look:"ev_orvan",pose}`)
 * script_cutscene 한 번이 통째로 거절됐다. 짐작할 칸이 없으면 그대로 두어 검증이 거절하게 한다.
 */
function inferBeatKind(entry: Record<string, unknown>): Record<string, unknown> | undefined {
  if (Array.isArray(entry.moves) || isRecord(entry.route)) return { ...entry, kind: "moveActor" };
  if (typeof entry.preset === "string") return { ...entry, kind: "particles" };
  if (typeof entry.emote === "string") return { ...entry, kind: "emote" };
  if (typeof entry.weather === "string") return { ...entry, kind: "weather" };
  const lookKeys = ["pose", "tint", "tintFill", "flip", "afterimage", "alpha", "reset", "look"];
  if (lookKeys.some((key) => entry[key] !== undefined)) {
    // `look:"<대상>"` 을 대상 칸으로 쓴 모양도 받는다.
    const { look, ...rest } = entry;
    return { ...rest, kind: "look", ...(typeof look === "string" && rest.target === undefined ? { target: look } : {}) };
  }
  // {say:"대사"} · {narration:"…"} 처럼 종류 이름을 키로 쓴 줄임 모양(FF6 감사 역할극 2회차 script_cutscene 실패).
  for (const key of ["say", "narration", "dialogue", "line"] as const) {
    if (typeof entry[key] === "string" && entry.text === undefined) {
      const { [key]: text, ...rest } = entry;
      return { ...rest, kind: "say", text };
    }
  }
  if (typeof entry.text === "string" || Array.isArray(entry.lines) || typeof entry.speaker === "string") return { ...entry, kind: "say" };
  if (typeof entry.ms === "number") return { ...entry, kind: "wait" };
  return undefined;
}

export function canonicalizeSayBeatAliases(beats: unknown): { beats: unknown; moved: number; inferred: number } {
  let moved = 0;
  let inferred = 0;
  const visit = (list: unknown): unknown => {
    if (!Array.isArray(list)) return list;
    return list.map((raw) => {
      if (!isRecord(raw)) return raw;
      let entry = raw;
      if (entry.kind === undefined || entry.kind === "") {
        const guessed = inferBeatKind(entry);
        if (!guessed) return entry;
        inferred += 1;
        entry = guessed;
      }
      if (entry.kind === "parallel" && Array.isArray(entry.beats)) return { ...entry, beats: visit(entry.beats) };
      if (typeof entry.kind !== "string" || !SAY_KIND_ALIASES.has(entry.kind)) return entry;
      const next: Record<string, unknown> = { ...entry, kind: "say" };
      if (typeof next.text !== "string" && !Array.isArray(next.lines)) {
        const alias = SAY_TEXT_ALIASES.find((key) => typeof next[key] === "string");
        if (alias) { next.text = next[alias]; delete next[alias]; }
      }
      moved += 1;
      return next;
    });
  };
  const out = visit(beats);
  return { beats: out, moved, inferred };
}

export const BEAT_KIND_INFERRED_WARNING = (count: number): string =>
  `kind 가 빠진 비트 ${count}개의 종류를 칸으로 짐작해 채웠습니다 — 비트마다 kind 를 꼭 쓰세요(say·moveActor·look·particles·emote …).`;

export const SAY_BEAT_ALIAS_WARNING = (moved: number): string =>
  `대사 비트 ${moved}개를 say 로 옮겼습니다 — 컷신·에필로그의 대사는 {kind:"say",speaker?,text} 입니다({kind:"text",body} 는 이벤트 명령 모양).`;

export function withoutEndingBeats(beats: readonly CutsceneBeat[]): { beats: CutsceneBeat[]; removed: number } {
  let removed = 0;
  const strip = (list: readonly CutsceneBeat[]): CutsceneBeat[] => list.flatMap((beat): CutsceneBeat[] => {
    if (beat.kind === "ending") { removed += 1; return []; }
    if (beat.kind === "parallel") return [{ ...beat, beats: strip(beat.beats) }];
    return [beat];
  });
  const out = strip(beats);
  return { beats: out, removed };
}

export function compileCutscene(beats: readonly CutsceneBeat[], options: CutsceneCompileOptions = {}): Command[] {
  const validation = validateCutscene(beats, options.context);
  if (!validation.ok) throw new CutsceneValidationError(validation.errors);
  const state: CompileState = { pictures: new Map(), faces: new Map(), looks: [], ...(options.resetFace ? { shownFace: { key: "" } } : {}) };
  // 진행 비트(스위치·맵 이동·엔딩)는 건너뛰기(Esc)로도 빠지면 안 된다 — 건너뛴 플레이어가 다음 기억으로 못 가고
  // 문이 안 열린다. 그래서 마지막 맵 이동부터 끝까지와 엔딩은 건너뛰기 착지 라벨 **뒤**에 두고,
  // 그 앞에서 켠 스위치는 라벨 뒤에서 한 번 더 켠다(같은 값이라 정상 재생에서는 변화 없음).
  const lastTransfer = beats.map((beat) => beat.kind).lastIndexOf("transfer");
  const head = lastTransfer >= 0 ? beats.slice(0, lastTransfer) : beats;
  const tail = lastTransfer >= 0 ? beats.slice(lastTransfer) : [];
  const headBody = compileBeats(head.filter((beat) => beat.kind !== "ending"), state, { forceNonBlocking: false });
  // 같은 스위치를 켰다 끈 경우 착지 뒤에는 끝 값 하나만 다시 건다.
  const committedSwitches = [...new Map(head.filter((beat): beat is CutsceneSwitchBeat => beat.kind === "switch")
    .map((beat) => [beat.switchId ? `sw:${beat.switchId}` : `self:${(beat.key ?? "A").toUpperCase()}`, beat] as const)).values()].map(compileSwitchBeat);
  const cleanup = cleanupCommands(state);
  // 옮긴 맵에서는 앞 맵의 카메라·색조·그림을 되돌릴 것이 없다 — 꼬리는 제 상태로 따로 모은다(얼굴 흐름만 이어받는다).
  const tailState: CompileState = { pictures: new Map(), faces: state.faces, looks: [], ...(state.shownFace ? { shownFace: state.shownFace } : {}) };
  const tailBody = compileBeats(tail.filter((beat) => beat.kind !== "ending"), tailState, { forceNonBlocking: false });
  const endings = beats.filter((beat): beat is CutsceneEndingBeat => beat.kind === "ending").slice(-1).flatMap((beat) => compileBeat(beat, state, { forceNonBlocking: false }));
  return [
    { kind: "cutsceneControl", mode: "begin", skippable: options.skippable === true },
    ...(options.resetFace ? [clearFaceCommand()] : []),
    ...headBody,
    { kind: "label", name: CUTSCENE_END_LABEL },
    ...cleanup,
    ...committedSwitches,
    ...tailBody,
    // 맵을 옮긴 뒤 새로 잡힌 카메라·색조만 정리한다(옛 맵 좌표로 되돌리지 않는다).
    ...cleanupCommands(tailState),
    { kind: "cutsceneControl", mode: "end" },
    ...endings,
  ];
}

export function validateCutscene(
  beats: readonly CutsceneBeat[],
  context: CutsceneValidationContext = {}
): { readonly ok: true; readonly errors: readonly [] } | { readonly ok: false; readonly errors: readonly string[] } {
  const errors: string[] = [];
  const livePictures = new Set<string>();
  visitBeats(beats, "beats", (beat, path) => {
    validateKnownBeat(beat, path, errors);
    if (!isRecord(beat) || typeof beat.kind !== "string" || !KNOWN_BEAT_KINDS.has(beat.kind)) return;
    validateDurations(beat, path, errors);
    validateReservedLabels(beat, path, errors);
    validateEventReferences(beat, path, context, errors);
    validateResourceReferences(beat, path, context, errors);
    validatePictureLifecycle(beat, path, livePictures, errors);
    validateFlowBeat(beat, path, context, errors);
    validateStagingBeat(beat, path, errors);
  });
  // 암전(fade out)으로 끝나고 화면을 되돌리지 않으면 컷신이 끝난 뒤에도 검은 화면에 조작만 돌아온다(2026-10-02 조수 시험:
  // 불 몬스터 컷신이 어두워진 채 끝나 게임이 «멈춘 것처럼» 보였다). 맵 이동·엔딩이 뒤따르거나 fade in 이 있으면 통과.
  const topKinds = beats.map((beat) => (isRecord(beat) ? beat.kind : undefined));
  const lastFade = topKinds.lastIndexOf("fade");
  if (lastFade >= 0 && (beats[lastFade] as { direction?: unknown }).direction === "out"
    && !topKinds.slice(lastFade + 1).some((kind) => kind === "transfer" || kind === "ending")) {
    errors.push(`beats[${lastFade}]: 컷신이 암전(fade out)으로 끝나 화면이 검게 남습니다 — 끝에 {kind:'fade',direction:'in'} 를 넣어 되돌리거나, 맵 이동(transfer)·엔딩으로 이어 가세요.`);
  }
  return errors.length === 0 ? { ok: true, errors: [] } : { ok: false, errors };
}

function compileBeats(
  beats: readonly CutsceneBeat[],
  state: CompileState,
  options: { readonly forceNonBlocking: boolean }
): Command[] {
  return beats.flatMap((beat) => compileBeat(beat, state, options));
}

function compileBeat(
  beat: CutsceneBeat,
  state: CompileState,
  options: { readonly forceNonBlocking: boolean }
): Command[] {
  switch (beat.kind) {
    case "say":
      return compileSayBeat(beat, state);
    case "moveActor":
      return [compileMoveActorBeat(beat, options.forceNonBlocking)];
    case "approach":
      return [compileApproachBeat(beat, options.forceNonBlocking)];
    case "faceToward":
      return [compileFaceTowardBeat(beat, options.forceNonBlocking)];
    case "faceEachOther":
      return compileFaceEachOtherBeat(beat, options.forceNonBlocking);
    case "exitVia":
    case "enterVia":
      return [compileDoorwayBeat(beat, options.forceNonBlocking)];
    case "camera":
      return [compileCameraBeat(beat, state, options.forceNonBlocking)];
    case "picture":
      return compilePictureBeat(beat, state, options.forceNonBlocking);
    case "music":
      return compileMusicBeat(beat);
    case "fade":
      return compileFadeBeat(beat, options.forceNonBlocking, state);
    case "tint":
      return compileTintBeat(beat, state, options.forceNonBlocking);
    case "distort":
      return compileDistortBeat(beat, state, options.forceNonBlocking);
    case "background":
      return compileBackgroundBeat(beat, state, options.forceNonBlocking);
    case "animation":
      return [{ kind: "showAnimation", target: !beat.target || beat.target === "player" ? "player" : { eventId: beat.target }, animationId: beat.animationId, wait: options.forceNonBlocking ? false : beat.wait ?? true } as Command];
    case "flash":
      return [m2Command("Flash Screen", {
        color: beat.color ?? "white",
        durationMs: durationMs(beat.durationMs, 300),
        ...(options.forceNonBlocking || beat.wait === false ? { wait: false } : {}),
      })];
    case "shake":
      return [m2Command("Shake Screen", {
        ...shakeFields(beat),
        ...(options.forceNonBlocking || beat.wait === false ? { wait: false } : {}),
      })];
    case "changeTile": {
      const w = Math.max(1, Math.min(16, Math.trunc(beat.w ?? 1))), h = Math.max(1, Math.min(16, Math.trunc(beat.h ?? 1)));
      const cells: Command[] = [];
      for (let dy = 0; dy < h && cells.length < 64; dy += 1) for (let dx = 0; dx < w && cells.length < 64; dx += 1) {
        cells.push({ kind: "changeTile", mapId: beat.mapId, layer: beat.layer === "lower" ? "lower" : "upper", x: Math.trunc(beat.x) + dx, y: Math.trunc(beat.y) + dy, tile: Math.max(0, Math.trunc(beat.tile ?? 0)) } as Command);
      }
      return cells;
    }
    case "letterbox":
      return compileLetterboxBeat(beat, state, options.forceNonBlocking);
    case "freeze":
      return compileFreezeBeat(beat, state, options.forceNonBlocking);
    case "particles":
      return [m2Command("Particle Effect", particleFields(beat, options.forceNonBlocking))];
    case "look": {
      const fields = lookFields(beat);
      state.looks.push(fields);
      return [m2Command("Sprite Look", fields)];
    }
    case "clash":
      return compileClashBeat(beat, state);
    case "emote":
      return compileEmoteBeat(beat, options.forceNonBlocking);
    case "weather": {
      const intensity = beat.intensity !== undefined && Number.isFinite(beat.intensity) ? Math.max(0, Math.min(1, beat.intensity)) : 0.5;
      state.weather = { weather: beat.weather, intensity };
      return [{ kind: "setWeather", weather: beat.weather, intensity, transitionMs: durationMs(beat.durationMs, 1000) }];
    }
    case "wait":
      return [{ kind: "wait", ms: waitBeatMs(beat) }];
    case "parallel":
      return compileParallelBeat(beat, state);
    case "label":
      return [{ kind: "label", name: beat.name }];
    case "jump":
      return [{ kind: "gotoLabel", name: beat.name }];
    case "switch":
      return [compileSwitchBeat(beat)];
    case "transfer":
      return [stripUndefinedFields({
        kind: "transfer",
        mapId: beat.mapId,
        x: Math.round(beat.x),
        y: Math.round(beat.y),
        direction: beat.facing,
        fade: beat.fade ?? "black",
      }) as Command];
    case "ending":
      return [beat.endingId ? { kind: "triggerEnding", endingId: beat.endingId } : { kind: "triggerEnding" }];
  }
}

function compileSwitchBeat(beat: CutsceneSwitchBeat): Command {
  const value = beat.value !== false;
  if (beat.switchId) return { kind: "setSwitch", switchId: beat.switchId, value };
  return { kind: "setSelfSwitch", key: (beat.key ?? "A").toUpperCase() as "A" | "B" | "C" | "D", value };
}

function faceCommand(face: Partial<FaceGraphic> & { resourceId: string }): Command {
  return {
    kind: "changeFace",
    resourceId: face.resourceId,
    position: face.position ?? "left",
    flipHorizontally: face.flipHorizontally ?? false,
  };
}

function clearFaceCommand(): Command {
  return { kind: "changeFace", resourceId: "", position: "left", flipHorizontally: false };
}

function faceKey(face: Partial<FaceGraphic>): string {
  return `${face.resourceId ?? ""}:${face.position ?? "left"}:${face.flipHorizontally === true}`;
}

/**
 * 얼굴은 화자를 따라간다. 얼굴 없는 say 가 **다른 화자**면 앞 사람 얼굴을 지우고, 같은 컷신에서
 * 그 화자에게 준 얼굴이 있으면 다시 띄운다. 컷신이 스스로 띄운 적 없는 물려받은 얼굴은 건드리지 않는다
 * (페이지 외형 얼굴로 말하는 NPC 컷신) — 그건 resetFace 가 맡는다.
 */
function compileSayBeat(beat: CutsceneSayBeat, state: CompileState): Command[] {
  const commands: Command[] = [];
  const speaker = beat.speaker?.trim() || undefined;
  if (beat.face?.resourceId) {
    commands.push(faceCommand(beat.face as Partial<FaceGraphic> & { resourceId: string }));
    if (speaker) state.faces.set(speaker, beat.face);
    state.shownFace = { key: faceKey(beat.face), ...(speaker ? { speaker } : {}) };
  } else {
    const known = speaker ? state.faces.get(speaker) : undefined;
    if (known?.resourceId) {
      if (state.shownFace?.key !== faceKey(known)) {
        commands.push(faceCommand(known as Partial<FaceGraphic> & { resourceId: string }));
        state.shownFace = { key: faceKey(known), ...(speaker ? { speaker } : {}) };
      }
    } else if (state.shownFace && state.shownFace.key !== "" && state.shownFace.speaker !== speaker) {
      commands.push(clearFaceCommand());
      state.shownFace = { key: "" };
    }
  }
  const lines = beat.lines?.length ? beat.lines : beat.text ? [beat.text] : [];
  for (const body of lines) {
    commands.push({
      kind: "text",
      speaker: beat.speaker,
      body,
      ...(beat.emotion !== undefined ? { emotion: beat.emotion } : {}),
      ...(beat.autoAdvance !== undefined ? { autoAdvance: beat.autoAdvance } : {}),
      ...(beat.context ? { context: beat.context } : {}),
      ...(beat.style ? { style: beat.style } : {}),
      ...(beat.container ? { container: beat.container } : {}),
      ...(beat.position ? { position: beat.position } : {}),
      ...(beat.actor ? { speakerActor: stageRef(beat.actor) } : {}),
      ...(beat.to ? { addressee: stageRef(beat.to) } : {}),
      ...(beat.autoFace === false ? { autoFace: false } : {}),
      ...(beat.calling === true ? { calling: true } : {}),
    });
  }
  return commands;
}

/** 비트의 인물 지칭 → 이동 경로 대상: "player" → "@player", "this-event" → "@this". */
function stageRef(ref: string): string {
  const r = ref.trim();
  return r === "player" ? PLAYER_MOVE_TARGET : r === "this-event" ? "@this" : r;
}

function stageMoveEvent(actor: string, moves: MoveCommand[], wait: boolean): Command {
  const a = actor.trim();
  return { kind: "moveEvent", eventId: a === "player" || a === PLAYER_MOVE_TARGET ? PLAYER_MOVE_TARGET : a === "this-event" ? "" : a, route: { moves, repeat: false, wait, skippable: true } };
}

function compileApproachBeat(beat: CutsceneApproachBeat, forceNonBlocking: boolean): Command {
  const move: MoveCommand = {
    kind: "approach",
    ...(beat.target ? { target: stageRef(beat.target) } : { x: beat.x ?? 0, y: beat.y ?? 0 }),
    ...(beat.distance !== undefined && beat.distance !== 1 ? { distance: beat.distance } : {}),
  };
  return stageMoveEvent(beat.actor, [move], forceNonBlocking ? false : beat.wait ?? true);
}

function compileDoorwayBeat(beat: CutsceneDoorwayBeat, forceNonBlocking: boolean): Command {
  const where = beat.door?.trim() ? { target: beat.door.trim() } : typeof beat.x === "number" && typeof beat.y === "number" ? { x: beat.x, y: beat.y } : {};
  const sounds = { ...(beat.se !== undefined ? { se: beat.se } : {}), ...(beat.closeSe !== undefined ? { closeSe: beat.closeSe } : {}) };
  const move: MoveCommand = beat.kind === "exitVia"
    ? { kind: "exitVia", ...where, ...sounds }
    : { kind: "enterVia", ...where, ...sounds, ...(beat.dir ? { dir: beat.dir } : {}) };
  return stageMoveEvent(beat.actor, [move], forceNonBlocking ? false : beat.wait ?? true);
}

function compileFaceTowardBeat(beat: CutsceneFaceTowardBeat, forceNonBlocking: boolean): Command {
  const move: MoveCommand = { kind: "turnToward", ...(beat.target ? { target: stageRef(beat.target) } : { x: beat.x ?? 0, y: beat.y ?? 0 }) };
  return stageMoveEvent(beat.actor, [move], !forceNonBlocking);
}

function compileFaceEachOtherBeat(beat: CutsceneFaceEachOtherBeat, forceNonBlocking: boolean): Command[] {
  return [
    stageMoveEvent(beat.a, [{ kind: "turnToward", target: stageRef(beat.b) }], false),
    stageMoveEvent(beat.b, [{ kind: "turnToward", target: stageRef(beat.a) }], !forceNonBlocking),
  ];
}

function compileMoveActorBeat(beat: CutsceneMoveActorBeat, forceNonBlocking: boolean): Command {
  const target = beat.target ?? beat.eventId ?? beat.actor ?? "player";
  const moves = [...(beat.route?.moves ?? beat.moves ?? [])];
  return {
    kind: "moveEvent",
    eventId: target === "player" ? PLAYER_MOVE_TARGET : target === "this-event" ? "" : target,
    route: {
      moves,
      repeat: beat.route?.repeat ?? false,
      wait: forceNonBlocking ? false : beat.wait ?? beat.route?.wait ?? true,
      skippable: beat.route?.skippable,
    },
  };
}

function compileCameraBeat(beat: CutsceneCameraBeat, state: CompileState, forceNonBlocking: boolean): Command {
  const fields = cameraFields(beat, forceNonBlocking);
  state.camera = { fields };
  return m2Command("Camera Control", fields);
}

function cameraFields(beat: CutsceneCameraBeat, forceNonBlocking: boolean): M2CommandFields {
  const target = beat.target;
  const objectTarget = isCameraObjectTarget(target) ? target : undefined;
  const eventId = beat.eventId ?? objectTarget?.eventId;
  const x = beat.x ?? objectTarget?.x;
  const y = beat.y ?? objectTarget?.y;
  const targetText = typeof target === "string" ? target : eventId ? eventId : x !== undefined || y !== undefined ? "screen" : "player";
  // 카탈로그 선택지 값으로 옮긴다(panTo·follow·lock·return) — 「fixed」는 카탈로그에서 lock 이다.
  const mode = beat.mode === "return" ? "return" : beat.mode === "pan" ? "panTo" : beat.mode === "fixed" ? "lock" : beat.mode;
  return m2Fields({
    mode,
    target: targetText,
    eventId,
    x: x ?? 0,
    y: y ?? 0,
    durationMs: durationMs(beat.durationMs, 300),
    wait: forceNonBlocking ? false : beat.wait ?? true,
    offsetX: beat.offsetX,
    offsetY: beat.offsetY,
    zoom: beat.zoom,
    easing: normalizeEasing(beat.easing),
  });
}

function compilePictureBeat(beat: CutscenePictureBeat, state: CompileState, forceNonBlocking: boolean): Command[] {
  const pictureId = pictureIdOf(beat);
  if (beat.action === "erase") {
    state.pictures.set(pictureId, { pictureId, erased: true });
    return [{ kind: "erasePicture", pictureId }];
  }
  if (beat.action === "show") {
    const command: Command = stripUndefinedFields({
      kind: "showPicture",
      pictureId,
      resourceId: beat.resourceId ?? "",
      x: beat.x ?? 0,
      y: beat.y ?? 0,
      scale: beat.scale,
      opacity: beat.opacity,
      rotation: beat.rotation,
      durationMs: beat.durationMs,
      easing: normalizeEasing(beat.easing),
      blendMode: normalizeBlendMode(beat.blendMode),
      waitForPicture: forceNonBlocking ? false : beat.waitForPicture ?? beat.wait,
    }) as Command;
    updateFinalPicture(state, pictureId, beat);
    return [command];
  }
  const wait = forceNonBlocking ? false : beat.waitForPicture ?? beat.wait ?? false;
  const fields = m2Fields({
    pictureId,
    resourceId: beat.resourceId,
    x: beat.x,
    y: beat.y,
    scale: beat.scale,
    opacity: beat.opacity,
    rotation: beat.rotation,
    durationMs: beat.durationMs,
    easing: normalizeEasing(beat.easing),
    blendMode: beat.blendMode,
    wait,
    waitForPicture: wait,
  });
  updateFinalPicture(state, pictureId, beat);
  return [m2Command("Move Picture", fields)];
}

function updateFinalPicture(state: CompileState, pictureId: string, beat: CutscenePictureBeat): void {
  const previous = state.pictures.get(pictureId);
  state.pictures.set(pictureId, {
    pictureId,
    resourceId: beat.resourceId ?? previous?.resourceId,
    x: beat.x ?? previous?.x ?? 0,
    y: beat.y ?? previous?.y ?? 0,
    scale: beat.scale ?? previous?.scale,
    opacity: beat.opacity ?? previous?.opacity,
    rotation: beat.rotation ?? previous?.rotation,
    // 표시(show)는 그림을 새로 거는 것이라 생략 = 보통. 이동(move)은 생략하면 앞의 겹치기를 잇는다.
    blendMode: beat.action === "show" ? normalizeBlendMode(beat.blendMode) : beat.blendMode ?? previous?.blendMode,
  });
}

/**
 * action 을 빼고 resourceId 만 준 music beat 는 효과음 채널의 비반복 재생이 됐다 — 조수가 고른 BGM(cc0-bgm-…)이
 * 한 번 울리고 끝났다(2026-10-02 도그푸딩). 리소스 id 에 bgm/music 이 있으면 BGM 으로 본다.
 */
function musicActionOf(beat: CutsceneMusicBeat): CutsceneMusicBeat["action"] {
  if (beat.action) return beat.action;
  return /(^|[-_:])(bgm|music)([-_:]|$)/iu.test(beat.resourceId ?? "") ? "bgm" : "se";
}

function compileMusicBeat(beat: CutsceneMusicBeat): Command[] {
  const action = musicActionOf(beat);
  if (action === "stop" || action === "fade") return [{ kind: "stopAudio" }];
  // bgs = 음악 밑에 계속 깔리는 환경음(공포 웅웅거림·심장 고동) — 배경 음악을 바꾸지 않는다.
  if (action === "bgs") return [{ kind: "playAudio", resourceId: beat.resourceId ?? "", loop: true, channel: "bgs" }];
  return [{ kind: "playAudio", resourceId: beat.resourceId ?? "", loop: action === "bgm" ? true : beat.loop ?? false }];
}

function compileFadeBeat(beat: CutsceneFadeBeat, forceNonBlocking: boolean, state?: CompileState): Command[] {
  const ms = durationMs(beat.durationMs, 300);
  // 페이드인은 색조를 «없음»으로 걷어내므로, 앞서 깐 장면 색조(밤·세피아 등)가 있으면 페이드인 직후 다시 건다 — 안 그러면 밤 장면이 낮으로 바뀐다(실측).
  const keepTint: Command[] = beat.direction === "in" && state?.tint ? [m2Command("Tint Screen", { color: state.tint.color ?? "neutral", value: state.tint.value ?? "", durationMs: ms })] : [];
  return [
    m2Command("Screen Effect", {
      effect: beat.direction === "out" ? "fadeOut" : "fadeIn",
      value: "",
      durationMs: ms,
    }),
    ...keepTint,
    ...(!forceNonBlocking && beat.wait === true && ms > 0 ? [{ kind: "wait", ms } satisfies Command] : []),
  ];
}

/** 화면 색조 select 가 받는 이름. hex·rgb 는 value 칸으로 간다(카탈로그 계약). */
const SCREEN_TINT_COLOR_NAMES: ReadonlySet<string> = new Set(["neutral", "white", "red", "green", "blue", "yellow", "purple", "black", "sepia"]);

/**
 * `color:"#c4a070"` 처럼 색 값을 color 에 넣으면 카탈로그 검증이 「값이 카탈로그 옵션에 없습니다」로 컷신 전체를 거부했다 —
 * 회상 프리셋(memory_opening·bedside_monologue·ending_fade)이 전부 그렇게 써서 한 번도 배치되지 못했다(2026-09-24).
 */
function normalizeTint(beat: { readonly color?: string; readonly value?: string }): { readonly color: string; readonly value: string } {
  const color = beat.color?.trim();
  if (color && !SCREEN_TINT_COLOR_NAMES.has(color)) return { color: "neutral", value: beat.value ?? color };
  return { color: color || "neutral", value: beat.value ?? "" };
}

function compileTintBeat(beat: CutsceneTintBeat, state: CompileState, forceNonBlocking: boolean): Command[] {
  const tint = normalizeTint(beat);
  state.tint = tint;
  const commands: Command[] = [
    m2Command("Tint Screen", {
      color: tint.color,
      value: tint.value,
      durationMs: durationMs(beat.durationMs, 0),
    }),
  ];
  if (!forceNonBlocking && beat.wait === true && durationMs(beat.durationMs, 0) > 0) {
    commands.push({ kind: "wait", ms: durationMs(beat.durationMs, 0) });
  }
  return commands;
}

function distortFields(effect: CutsceneDistortBeat["effect"], amount: number | undefined, ms: number): M2CommandFields {
  return m2Fields({
    effect: effect === "clear" ? "clearDistortion" : effect,
    value: effect === "clear" || amount === undefined || !Number.isFinite(amount) ? "" : String(amount),
    durationMs: ms,
  });
}

function compileDistortBeat(beat: CutsceneDistortBeat, state: CompileState, forceNonBlocking: boolean): Command[] {
  const ms = durationMs(beat.durationMs, 0);
  const effect = beat.effect;
  // 정리 단계가 다시 걸 수 있게 축별 마지막 값을 적어 둔다(clear 는 전부 지운다).
  if (effect === "clear") state.distort = { clear: true, axes: {} };
  else state.distort = { clear: state.distort?.clear ?? false, axes: { ...state.distort?.axes, [effect]: beat.amount } };
  const commands: Command[] = [m2Command("Screen Effect", distortFields(effect, beat.amount, ms))];
  if (!forceNonBlocking && beat.wait === true && ms > 0) commands.push({ kind: "wait", ms });
  return commands;
}

function backgroundFlowPercent(beat: CutsceneBackgroundBeat): number {
  const value = Number(beat.flowPercent ?? 100);
  return Number.isFinite(value) ? Math.min(MAP_BACKGROUND_FLOW_PERCENT_LIMIT, Math.max(0, Math.round(value))) : 100;
}

function compileBackgroundBeat(beat: CutsceneBackgroundBeat, state: CompileState, forceNonBlocking: boolean): Command[] {
  const resourceId = (beat.imageId ?? "").trim();
  const flowPercent = backgroundFlowPercent(beat);
  const ms = durationMs(beat.durationMs, 0);
  // 그림을 비운 비트는 앞 비트가 바꾼 그림을 이어받는다(정리 단계가 그 그림을 다시 건다).
  state.background = { resourceId: resourceId || state.background?.resourceId || "", flowPercent };
  const commands: Command[] = [
    m2Command("Change Parallax Back", { resourceId, flowPercent, flowDurationMs: ms }),
  ];
  if (!forceNonBlocking && beat.wait === true && ms > 0) commands.push({ kind: "wait", ms });
  return commands;
}

function compileParallelBeat(beat: CutsceneParallelBeat, state: CompileState): Command[] {
  const commands = compileBeats(beat.beats, state, { forceNonBlocking: true });
  const waitAllMovement = beat.beats.some(needsWaitAllMovement);
  const waitMs = Math.max(0, ...beat.beats.map(parallelWaitMs));
  return [
    ...commands,
    ...(waitAllMovement ? [m2Command("Wait for All Movement")] : []),
    ...(waitMs > 0 ? [{ kind: "wait", ms: waitMs } satisfies Command] : []),
  ];
}

function needsWaitAllMovement(beat: CutsceneBeat): boolean {
  if (beat.kind === "moveActor") return beat.wait ?? beat.route?.wait ?? true;
  if (beat.kind === "approach" || beat.kind === "exitVia" || beat.kind === "enterVia") return beat.wait ?? true;
  if (beat.kind === "parallel") return beat.beats.some(needsWaitAllMovement);
  return false;
}

// wait 비트는 ms 가 정본이지만 다른 비트처럼 durationMs 로 쓰는 모델이 있다. 없으면 NaN 이 되어
// 기다리기가 사라졌다(2026-09-24 꿈 세계 도그푸딩).
function waitBeatMs(beat: Extract<CutsceneBeat, { kind: "wait" }>): number {
  const alias = (beat as { readonly durationMs?: unknown }).durationMs;
  const raw = Number.isFinite(beat.ms) ? beat.ms : typeof alias === "number" && Number.isFinite(alias) ? alias : 0;
  return Math.max(0, Math.round(raw));
}

function parallelWaitMs(beat: CutsceneBeat): number {
  if (beat.kind === "picture" && (beat.wait === true || beat.waitForPicture === true)) return durationMs(beat.durationMs, 0);
  if (beat.kind === "camera" && beat.wait === true) return durationMs(beat.durationMs, 300);
  if (beat.kind === "fade" && beat.wait === true) return durationMs(beat.durationMs, 300);
  if (beat.kind === "flash" && beat.wait !== false) return durationMs(beat.durationMs, 300);
  if (beat.kind === "shake" && beat.wait !== false) return durationMs(beat.durationMs, 400);
  if (beat.kind === "tint" && beat.wait === true) return durationMs(beat.durationMs, 0);
  if (beat.kind === "distort" && beat.wait === true) return durationMs(beat.durationMs, 0);
  if (beat.kind === "letterbox" && beat.wait === true) return durationMs(beat.durationMs, 400);
  if (beat.kind === "freeze" && beat.wait === true) return durationMs(beat.durationMs, 500);
  if (beat.kind === "particles" && beat.wait === true) return normalizeParticleDurationMs(beat.durationMs);
  if (beat.kind === "emote" && beat.wait === true) return clampEmoteDurationMs(beat.durationMs);
  if (beat.kind === "background" && beat.wait === true) return durationMs(beat.durationMs, 0);
  if (beat.kind === "wait") return waitBeatMs(beat);
  if (beat.kind === "parallel") return Math.max(0, ...beat.beats.map(parallelWaitMs));
  return 0;
}

function cleanupCommands(state: CompileState): Command[] {
  const commands: Command[] = [];
  if (state.camera) {
    // pan 으로 끝난 카메라는 화면 좌표에 고정된 채 남는다(런타임은 stopFollow). 컷신이 끝나 조작이 돌아왔는데
    // 카메라가 따라오지 않아 주인공이 화면 밖으로 걸어 나갔다(2026-09-24 회상 스토리: 기억 진입 컷신 넷이 전부
    // 마지막에 pan 만 하고 return 을 안 했다). pan 이면 주인공에게 되돌리고, 명시적 fixed·follow 는 그대로 둔다.
    commands.push(state.camera.fields.mode === "panTo"
      ? m2Command("Camera Control", { mode: "return", target: "player", durationMs: 300, wait: true })
      : m2Command("Camera Control", { ...state.camera.fields, durationMs: 0, wait: true }));
  }
  if (state.tint) {
    commands.push(m2Command("Tint Screen", { color: state.tint.color ?? "neutral", value: state.tint.value ?? "", durationMs: 0 }));
  }
  if (state.distort) {
    // 건너뛰어도 끝 상태가 같아야 한다 — 전환 없이 마지막 왜곡을 다시 건다.
    if (state.distort.clear) commands.push(m2Command("Screen Effect", distortFields("clear", undefined, 0)));
    for (const [axis, amount] of Object.entries(state.distort.axes)) {
      commands.push(m2Command("Screen Effect", distortFields(axis as "wave" | "mosaic" | "rotate", amount, 0)));
    }
  }
  if (state.letterbox) {
    // 컷신용 띠는 컷신과 함께 걷힌다. keep 이면 끝 두께를 전환 없이 다시 건다.
    const percent = state.letterbox.keep ? state.letterbox.percent : 0;
    commands.push(m2Command("Screen Effect", percent > 0
      ? { effect: "letterbox", value: String(percent), durationMs: state.letterbox.keep ? 0 : 400 }
      : { effect: "clearLetterbox", value: "", durationMs: 400 }));
  }
  if (state.freeze) {
    // 정지 화면은 컷신과 함께 풀린다(건너뛰어도). keep 이면 그대로 둔다.
    if (!state.freeze.keep && state.freeze.on) commands.push(m2Command("Screen Effect", { effect: "unfreeze", value: "", durationMs: 300 }));
  }
  // 건너뛰기 착지에서는 대상마다 끝 모습 하나만 다시 건다 — 거쳐 온 모습을 차례로 다 걸면 정상 재생 끝에서도
  // 불투명 0→100→검정→0 처럼 깜빡였다(2026-10-24 v2 밤 컷신 눈가림 지적).
  const finalLooks = new Map<string, M2CommandFields>();
  for (const fields of state.looks) {
    const key = `${String(fields.target ?? "")}:${String(fields.eventId ?? "")}`;
    const prev = fields.reset === true ? undefined : finalLooks.get(key);
    finalLooks.delete(key);
    finalLooks.set(key, { ...(prev ?? {}), ...fields });
  }
  for (const fields of finalLooks.values()) commands.push(m2Command("Sprite Look", fields));
  if (state.weather) {
    commands.push({ kind: "setWeather", weather: state.weather.weather, intensity: state.weather.intensity, transitionMs: 0 });
  }
  if (state.background) {
    // 건너뛰어도 끝 상태는 같아야 한다 — 전환 없이 마지막 흐름·그림을 다시 건다.
    commands.push(m2Command("Change Parallax Back", {
      resourceId: state.background.resourceId,
      flowPercent: state.background.flowPercent,
      flowDurationMs: 0,
    }));
  }
  for (const picture of state.pictures.values()) {
    if (picture.erased) {
      commands.push({ kind: "erasePicture", pictureId: picture.pictureId });
      continue;
    }
    commands.push(stripUndefinedFields({
      kind: "showPicture",
      pictureId: picture.pictureId,
      resourceId: picture.resourceId ?? "",
      x: picture.x ?? 0,
      y: picture.y ?? 0,
      scale: picture.scale,
      opacity: picture.opacity,
      rotation: picture.rotation,
      blendMode: normalizeBlendMode(picture.blendMode),
      durationMs: 0,
      waitForPicture: false,
    }) as Command);
  }
  return commands;
}

function validateDurations(beat: CutsceneBeat, path: string, errors: string[]): void {
  for (const key of ["durationMs", "ms"] as const) {
    const value = (beat as Record<string, unknown>)[key];
    if (typeof value === "number" && value < 0) errors.push(`${path}.${key}: duration은 음수일 수 없습니다.`);
  }
}

function validateKnownBeat(beat: CutsceneBeat, path: string, errors: string[]): void {
  if (!isRecord(beat) || typeof beat.kind !== "string") {
    errors.push(`${path}: beat.kind 문자열이 필요합니다. 비트는 {"kind":"say","text":"대사"} 처럼 kind 를 꼭 씁니다(kind 목록: ${[...KNOWN_BEAT_KINDS].join(", ")}).`);
    return;
  }
  if (!KNOWN_BEAT_KINDS.has(beat.kind)) {
    const near = [...KNOWN_BEAT_KINDS].filter((kind) => kind.toLowerCase().includes(beat.kind.toLowerCase()) || beat.kind.toLowerCase().includes(kind.toLowerCase()));
    errors.push(`${path}.kind: 알 수 없는 컷신 beat 종류 '${beat.kind}'입니다.${near.length > 0 ? ` 비슷한 종류: ${near.join(", ")}.` : ""} 쓸 수 있는 kind: ${[...KNOWN_BEAT_KINDS].join(", ")}.`);
  }
  // beats 없는 parallel 은 검증을 통과한 뒤 compileBeats 에서 TypeError 로 죽었다(2026-10-02 도그푸딩: 조수의 첫 script_cutscene 호출).
  if (beat.kind === "parallel" && (!Array.isArray(beat.beats) || beat.beats.length === 0)) {
    errors.push(`${path}.beats: parallel 비트에는 함께 실행할 beat 배열이 필요합니다(예: {kind:'parallel',beats:[{kind:'picture',action:'move',…},{kind:'shake'}]}). 함께 할 일이 없으면 parallel 을 빼세요.`);
  }
  if (beat.kind === "approach" || beat.kind === "faceToward") {
    if (typeof beat.actor !== "string" || !beat.actor.trim()) errors.push(`${path}.actor: 움직일 인물('player' 또는 이벤트 id)이 필요합니다.`);
    const hasTarget = typeof beat.target === "string" && beat.target.trim() !== "";
    if (!hasTarget && (typeof beat.x !== "number" || typeof beat.y !== "number")) errors.push(`${path}: ${beat.kind} 에는 target('player'·이벤트 id) 또는 칸 x,y 가 필요합니다.`);
  }
  if ((beat.kind === "exitVia" || beat.kind === "enterVia") && (typeof beat.actor !== "string" || !beat.actor.trim() || ["player", "@player"].includes(beat.actor.trim()))) {
    errors.push(`${path}.actor: ${beat.kind} 는 NPC(이벤트 id·이름)가 문으로 나가고 들어오는 비트입니다 — 주인공은 transfer 비트로 장소를 옮깁니다.`);
  }
  if ((beat.kind === "faceEachOther" || beat.kind === "clash") && (typeof beat.a !== "string" || !beat.a.trim() || typeof beat.b !== "string" || !beat.b.trim())) {
    errors.push(`${path}: ${beat.kind} 에는 두 인물 a·b('player' 또는 이벤트 id)가 필요합니다.`);
  }
  if (beat.kind === "clash" && beat.extraPairs !== undefined) {
    if (!Array.isArray(beat.extraPairs)) {
      errors.push(`${path}.extraPairs: 배열이어야 합니다(최대 3쌍).`);
    } else {
      if (beat.extraPairs.length > 3) {
        errors.push(`${path}.extraPairs: 최대 3쌍까지 지정할 수 있습니다(현재 ${beat.extraPairs.length}쌍).`);
      }
      beat.extraPairs.forEach((p, idx) => {
        if (!isRecord(p) || typeof p.a !== "string" || !p.a.trim() || typeof p.b !== "string" || !p.b.trim()) {
          errors.push(`${path}.extraPairs[${idx}]: 동시 난투 페어에는 두 인물 a·b가 필요합니다.`);
        }
      });
    }
  }
  // fade 는 색을 못 고른다(검정뿐). 모델이 tint/fade/color 로 흰색을 요청하면 조용히 검정이 됐다.
  if (beat.kind === "fade") {
    const stray = (["color", "tint", "fade"] as const).filter((key) => (beat as Record<string, unknown>)[key] !== undefined);
    if (stray.length > 0) {
      errors.push(`${path}: fade 비트는 색을 지정할 수 없습니다(${stray.join("/")} 무시됨 — 항상 검정으로 어두워집니다). 흰 화면은 flash 비트나 script_cutscene_impact 를 쓰세요.`);
    }
  }
}

function validateReservedLabels(beat: CutsceneBeat, path: string, errors: string[]): void {
  if ((beat.kind === "label" || beat.kind === "jump") && beat.name === CUTSCENE_END_LABEL) {
    errors.push(`${path}.name: '${CUTSCENE_END_LABEL}' 라벨은 컷신 컴파일러가 자동으로 사용합니다.`);
  }
}

function validateFlowBeat(beat: CutsceneBeat, path: string, context: CutsceneValidationContext, errors: string[]): void {
  if ((beat.kind === "transfer" || beat.kind === "ending" || beat.kind === "clash") && /\]\.beats\[/u.test(path)) {
    errors.push(`${path}: ${beat.kind} 비트는 parallel 안에 둘 수 없습니다 — 최상위 beats 에 두세요.`);
  }
  if (beat.kind === "switch") {
    if (beat.switchId !== undefined && beat.key !== undefined) errors.push(`${path}: switchId(전역 스위치)와 key(셀프 스위치) 중 하나만 쓰세요.`);
    if (beat.switchId === undefined && beat.key !== undefined && !/^[A-Da-d]$/u.test(beat.key)) errors.push(`${path}.key: 셀프 스위치는 A~D 입니다.`);
    if (beat.switchId !== undefined && context.switchIds && !context.switchIds.has(beat.switchId)) {
      errors.push(`${path}.switchId: 존재하지 않는 스위치 '${beat.switchId}' — get_database_records(collection:"switches") 로 조회하거나 rename_switch 로 먼저 만드세요.`);
    }
  }
  if (beat.kind === "transfer") {
    if (typeof beat.mapId !== "string" || !beat.mapId) errors.push(`${path}.mapId: 옮길 맵 id 가 필요합니다.`);
    else if (context.mapIds && !context.mapIds.has(beat.mapId)) errors.push(`${path}.mapId: 존재하지 않는 맵 '${beat.mapId}'.`);
    if (typeof beat.x !== "number" || typeof beat.y !== "number") errors.push(`${path}: transfer 에는 도착 칸 x,y 가 필요합니다.`);
  }
  if (beat.kind === "background" && beat.flowPercent !== undefined) {
    const value = Number(beat.flowPercent);
    if (!Number.isFinite(value) || value < 0 || value > MAP_BACKGROUND_FLOW_PERCENT_LIMIT) {
      errors.push(`${path}.flowPercent: 0~${MAP_BACKGROUND_FLOW_PERCENT_LIMIT} 사이여야 합니다(100 = 저작 속도, 0 = 멈춤).`);
    }
  }
  if (beat.kind === "ending" && beat.endingId && context.endingIds && !context.endingIds.has(beat.endingId)) {
    errors.push(`${path}.endingId: 정의되지 않은 엔딩 '${beat.endingId}' — define_ending 으로 먼저 정의하세요.`);
  }
}

function validateEventReferences(
  beat: CutsceneBeat,
  path: string,
  context: CutsceneValidationContext,
  errors: string[]
): void {
  if (!context.eventIds) return;
  const eventIds = referencedEventIds(beat);
  for (const eventId of eventIds) {
    if (eventId && eventId !== "player" && eventId !== "this-event" && !context.eventIds.has(eventId)) {
      errors.push(`${path}: 존재하지 않는 이벤트 '${eventId}'를 참조했습니다.`);
    }
  }
}

function referencedEventIds(beat: CutsceneBeat): readonly string[] {
  if (beat.kind === "moveActor") {
    const target = beat.target ?? beat.eventId ?? beat.actor;
    return target && target !== "player" && target !== "this-event" ? [target] : [];
  }
  if (beat.kind === "approach" || beat.kind === "faceToward" || beat.kind === "faceEachOther" || beat.kind === "clash" || beat.kind === "say" || beat.kind === "exitVia" || beat.kind === "enterVia") {
    const refs = beat.kind === "clash"
      ? [beat.a, beat.b, ...(Array.isArray(beat.extraPairs) ? beat.extraPairs : []).flatMap((p) => (isRecord(p) ? [p.a, p.b] : []))]
      : beat.kind === "faceEachOther" ? [beat.a, beat.b]
      : beat.kind === "say" ? [beat.actor, beat.to]
      : beat.kind === "approach" || beat.kind === "faceToward" ? [beat.actor, beat.target]
      : [beat.actor, beat.door];
    return refs.filter((r): r is string => typeof r === "string" && r.trim() !== "" && !["player", "@player", "this-event", "@this"].includes(r.trim())).map((r) => r.trim());
  }
  if (beat.kind === "camera") {
    if (beat.eventId) return [beat.eventId];
    if (typeof beat.target === "string" && beat.target !== "player" && beat.target !== "this-event" && beat.target !== "screen" && beat.target !== "position") return [beat.target];
    if (isCameraObjectTarget(beat.target) && typeof beat.target.eventId === "string") return [beat.target.eventId];
  }
  if (beat.kind === "particles" || beat.kind === "look" || beat.kind === "emote") {
    const target = beat.eventId ?? beat.target;
    return typeof target === "string" && target && target !== "player" && target !== "this-event" ? [target] : [];
  }
  return [];
}

const WEATHER_BEAT_KINDS: ReadonlySet<string> = new Set(["none", "rain", "storm", "snow", "fog", "meteor", "petals"]);

/** 연출 비트의 고정 어휘 — 틀린 이름을 컴파일러가 조용히 기본값으로 바꾸면 조수는 실패를 모른다. */
function validateStagingBeat(beat: CutsceneBeat, path: string, errors: string[]): void {
  if (beat.kind === "particles" && !isParticlePreset(beat.preset)) {
    errors.push(`${path}.preset: 파티클 종류는 ${PARTICLE_PRESETS.join("·")} 중 하나입니다(받은 값 '${String(beat.preset)}').`);
  }
  if (beat.kind === "look" && beat.pose !== undefined && !(SPRITE_POSES as readonly string[]).includes(beat.pose)) {
    errors.push(`${path}.pose: 자세는 ${SPRITE_POSES.join("·")} 중 하나입니다(받은 값 '${String(beat.pose)}').`);
  }
  if (beat.kind === "look" && typeof beat.angle === "number" && Number.isFinite(beat.angle)) {
    const a = ((Math.abs(beat.angle) % 360) + 360) % 360;
    if ((a >= 60 && a <= 120) || (a >= 240 && a <= 300)) {
      errors.push(`${path}.angle: 90° 가까이 돌려 쓰러진 척하지 마세요(몸통이 통째로 회전해 어색합니다). 눕기·쓰러짐은 pose "fallen"(오른쪽)·"fallenLeft"(왼쪽), 일어나기는 pose "normal" 로 되돌립니다.`);
    }
  }
  if (beat.kind === "look" && beat.tint !== undefined && beat.tint !== "none" && !spriteTintHex(beat.tint)) {
    errors.push(`${path}.tint: 색은 ${Object.keys(SPRITE_TINT_NAMES).join("·")}·none 또는 #rrggbb 입니다(받은 값 '${beat.tint}').`);
  }
  if (beat.kind === "emote" && !(EMOTE_KINDS as readonly string[]).includes(beat.emote)) {
    errors.push(`${path}.emote: 감정 말풍선은 ${EMOTE_KINDS.join("·")} 중 하나입니다(받은 값 '${String(beat.emote)}').`);
  }
  if (beat.kind === "weather" && !WEATHER_BEAT_KINDS.has(beat.weather)) {
    errors.push(`${path}.weather: 날씨는 none·rain·storm·snow·fog 중 하나입니다(받은 값 '${String(beat.weather)}').`);
  }
  if (beat.kind === "shake" && beat.axis !== undefined && !(SHAKE_DIRECTIONS as readonly string[]).includes(beat.axis)) {
    errors.push(`${path}.axis: 흔들 축은 both·horizontal·vertical 중 하나입니다(받은 값 '${String(beat.axis)}').`);
  }
}

function validateResourceReferences(
  beat: CutsceneBeat,
  path: string,
  context: CutsceneValidationContext,
  errors: string[]
): void {
  if (!context.resourceIds) return;
  const resources: string[] = [];
  if (beat.kind === "picture" && beat.resourceId) resources.push(beat.resourceId);
  if (beat.kind === "music" && beat.resourceId) resources.push(beat.resourceId);
  if (beat.kind === "say" && beat.face?.resourceId) resources.push(beat.face.resourceId);
  for (const resourceId of resources) {
    if (!context.resourceIds.has(resourceId)) {
      // 손으로 옮겨 적다 틀린 id(GUID 한 글자)가 흔하다 — 앞부분이 가장 길게 같은 실제 id 를 알려 준다.
      const common = (id: string): number => { let n = 0; while (n < id.length && n < resourceId.length && id[n] === resourceId[n]) n += 1; return n; };
      const near = [...context.resourceIds].map((id) => ({ id, n: common(id) })).filter((c) => c.n >= 12).sort((a, b) => b.n - a.n).slice(0, 3).map((c) => c.id);
      errors.push(`${path}: 존재하지 않는 리소스 '${resourceId}'를 참조했습니다.${near.length ? ` 비슷한 실제 id: ${near.join(", ")} — list_resources 로 확인해 정확히 복사하세요.` : ""}`);
    }
  }
}

function validatePictureLifecycle(
  beat: CutsceneBeat,
  path: string,
  livePictures: Set<string>,
  errors: string[]
): void {
  if (beat.kind !== "picture") return;
  const pictureId = pictureIdOf(beat);
  if (beat.action === "show") {
    if (livePictures.has(pictureId)) errors.push(`${path}: 픽처 id '${pictureId}'가 지워지기 전에 다시 표시되어 충돌합니다.`);
    livePictures.add(pictureId);
  }
  if (beat.action === "erase") livePictures.delete(pictureId);
}

function visitBeats(beats: readonly CutsceneBeat[], path: string, visit: (beat: CutsceneBeat, path: string) => void): void {
  beats.forEach((beat, index) => {
    const beatPath = `${path}[${index}]`;
    visit(beat, beatPath);
    if (isRecord(beat) && beat.kind === "parallel" && Array.isArray(beat.beats)) {
      visitBeats(beat.beats as CutsceneBeat[], `${beatPath}.beats`, visit);
    }
  });
}

function pictureIdOf(beat: CutscenePictureBeat): string {
  return beat.pictureId ?? beat.id ?? "pic1";
}

function m2Command(title: string, fields: M2CommandFields = {}): Command {
  const entry = M2_COMMAND_CATALOG.find((candidate) => candidate.title === title);
  if (!entry) throw new Error(`M2 command not found: ${title}`);
  return { kind: "m2Command", commandId: entry.id, fields };
}

function durationMs(value: number | undefined, fallback: number): number {
  if (value === undefined) return fallback;
  if (!Number.isFinite(value)) return fallback;
  return Math.max(0, Math.round(value));
}

function stripUndefinedFields<T extends Record<string, unknown>>(fields: T): T {
  const next: Record<string, unknown> = {};
  for (const [key, value] of Object.entries(fields)) {
    if (value !== undefined) next[key] = value;
  }
  return next as T;
}

function m2Fields(fields: Record<string, M2CommandValue | undefined>): M2CommandFields {
  const next: M2CommandFields = {};
  for (const [key, value] of Object.entries(fields)) {
    if (value !== undefined) next[key] = value;
  }
  return next;
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

const KNOWN_BEAT_KINDS: ReadonlySet<string> = new Set([
  "say",
  "moveActor",
  "camera",
  "picture",
  "music",
  "fade",
  "tint",
  "distort",
  "background",
  "flash",
  "animation",
  "shake",
  "changeTile",
  "wait",
  "parallel",
  "label",
  "jump",
  "switch",
  "transfer",
  "ending",
  "letterbox",
  "freeze",
  "particles",
  "look",
  "emote",
  "weather",
  "approach",
  "faceEachOther",
  "faceToward",
  "exitVia",
  "enterVia",
  "clash",
]);

function isCameraObjectTarget(value: unknown): value is { readonly eventId?: string; readonly x?: number; readonly y?: number } {
  if (!isRecord(value)) return false;
  return (
    (value.eventId === undefined || typeof value.eventId === "string") &&
    (value.x === undefined || typeof value.x === "number") &&
    (value.y === undefined || typeof value.y === "number")
  );
}
