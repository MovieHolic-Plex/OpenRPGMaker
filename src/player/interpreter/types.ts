import type { SchedulePlanView } from "@/player/interpreter/schedule";
import type { BlendModeName } from "@/project/blendMode";
import type { ParticlePreset, ShakeDirection } from "@/project/eventCommands/cinematicStaging";
import type { EasingName } from "@/project/easing";
import type { EmoteKind } from "@/project/emotes";
import type {
  ActionGaugeStyle,
  DocumentStyle,
  ImpactFrameFlashColor,
  ImpactFramePreset,
  LocationBannerTheme,
  PushPullDirection,
  PushPullMode,
  SpeechBubbleMood,
} from "@/project/expansionCommands";
import type {
  BossIntroTheme,
  CrisisCountdownMode,
  CrisisCountdownStyle,
  InspectHotspotItem,
  LockPuzzleMode,
  ProjectileStyle,
  ScrollBackdropStyle,
  ToastTone,
  VisionConeColor,
  VisionConeMode,
} from "@/project/expansionCommandsV3";
import type { FloatingTextTone } from "@/project/floatingText";
import type { AudioChannel, AudioTrackState } from "@/project/session";
import type {
  AudioCommandChannel,
  ChoiceCancelBehavior,
  Command,
  FaceGraphic,
  FieldSpawnDef,
  MapId,
  MessageWindowSettings,
  MoveCommand,
  Project,
  EmoteTarget,
  ShowAnimationTarget,
  TransferFade,
  TransferTransition,
  TransferDirection,
  WeatherKind,
  ShopMessageType,
  ShopType,
} from "@/project/types";
import type { PlaySessionLike } from "@/project/sessionRuntimeTypes"
import type { RuntimeCameraTarget } from "@/project/sessionRuntimeTypes"

/** 연출이 붙을 대상 — 주인공·이벤트·맵 칸. */
export type StagingTarget =
  | { readonly kind: "player" }
  | { readonly kind: "event"; readonly eventId: string }
  | { readonly kind: "tile"; readonly x: number; readonly y: number };

export type StepResult =
  | { kind: "done" }
  /** 테스트 플레이 「한 단계」 모드가 명령 실행 전에 멈췄다. 내보낸 게임에서는 생기지 않는다. */
  | { kind: "debugStep" }
  | import("./minigameCommands").TimedChoiceStep
  | import("./minigameCommands").QuickTimeStep
  | import("./minigameCommands").TeleportMenuStep
  | { kind: "text"; speaker?: string; body: string; face?: FaceGraphic; listenerFace?: FaceGraphic; settings?: MessageWindowSettings; autoAdvance?: boolean; emotion?: string; style?: string; context?: string; container?: string; position?: "auto" | "top" | "center" | "bottom"; voiceResourceId?: string; endingEpilogue?: boolean; beforeChoices?: boolean; speakerActor?: string; addressee?: string; autoFace?: boolean; calling?: boolean; bustSide?: "stage"; listenerBust?: string }
  | {
      kind: "choices";
      prompt?: string;
      /** 화면에 보일 줄(showWhen 이 거짓인 줄은 이미 빠졌다). disabled 줄은 흐리게 보이고 고를 수 없다. */
      options: { text: string; disabled?: true; disabledText?: string }[];
      settings: MessageWindowSettings;
      cancelBehavior?: ChoiceCancelBehavior;
    }
  | {
      kind: "presentItem";
      prompt?: string;
      /** 소지한 후보. 비어 있으면 UI 는 prompt 뒤 닫힘(취소)으로 재개한다. */
      items: readonly { readonly itemId: string; readonly count: number }[];
      settings: MessageWindowSettings;
    }
  | {
      kind: "craftShop";
      title?: string;
      speaker?: string;
      rows: readonly import("@/project/craftShop").CraftShopRow[];
      gold: number;
      /** 바로 앞 제작의 결과. 창을 처음 열 때는 없다. */
      notice?: CraftShopNotice;
    }
  | {
      kind: "planSchedule";
      /** 일정표를 풀어 둔 뷰(조건이 거짓인 활동은 이미 빠져 있다). */
      view: SchedulePlanView;
    }
  | { kind: "transfer"; mapId: MapId; x: number; y: number; direction?: TransferDirection; fade?: TransferFade; transition?: TransferTransition; door?: boolean }
  | { kind: "wait"; ms: number; allowParallelEvents?: boolean }
  | { kind: "eraseEvent"; eventId?: string }
  | { kind: "waitForAllMovement" }
  | { kind: "stopAllMovement" }
  | { kind: "inputWait"; variableId?: string }
  | {
      kind: "inputNumber";
      variableId: string;
      digits: number;
      prompt?: string;
      showPad?: boolean;
      settings: MessageWindowSettings;
    }
  | { kind: "enterHeroName"; actorId: string; maxLength: number; showInitialName: boolean; currentName: string; prompt?: string; presentation?: "window" | "showcase" }
  | { kind: "timer"; action: "set" | "start" | "stop"; seconds?: number; timerId?: "timer1" | "timer2" }
  | { kind: "advanceTime"; minutes?: number; days?: number }
  | { kind: "setTime"; hour: number; minute?: number }
  | { kind: "sleepUntilMorning" }
  | {
      kind: "changeTile";
      mapId: MapId;
      layer: import("@/project/types").ChangeTileLayer;
      x: number;
      y: number;
      tile: number;
    }
  | {
      kind: "moveEvent";
      eventId: string;
      moves: MoveCommand[];
      repeat: boolean;
      wait?: boolean;
      /**
       * Present only when the authored route set `skippable: false`.
       * Omitted means the historical default: a blocked step is consumed.
       */
      skippable?: false;
    }
  | { kind: "openChest"; chestId: string } & import("@/project/storageChest").OpenChestFields
  | { kind: "openSaveMenu" }
  | { kind: "openMenuScreen"; screen?: "monster-box" | "skills"; actorId?: string }
  | { kind: "openLoadMenu" }
  | {
      kind: "pathfindMove";
      target: string;
      x: number;
      y: number;
      speed: number;
      wait: boolean;
      /**
       * OPRN-OUT-013 결과 계약. 없으면 예전과 같이 `session.flags.pathfindSucceeded`
       * 만 남긴다. 있으면 **명령별** 변수/스위치에도 쓰므로 병렬 이벤트가
       * 공유 플래그를 두고 경쟁하지 않는다.
       */
      resultVariableId?: string;
      resultSwitchId?: string;
      /** 실패 시 명령열을 끝낼지(stop) 그대로 진행할지(continue, 기본). */
      onFailure?: "continue" | "stop";
      /** 저작자가 명시적으로 켜야 쓰는 대체 목적지. 기본은 없음. */
      fallback?: "none" | "nearest";
    }
  | { kind: "spawnFieldEnemy"; spawn: FieldSpawnDef }
  | { kind: "despawnFieldEnemy"; spawnId: string }
  | { kind: "tacticsBattle"; troopId: string; width?: number; height?: number; canLose: boolean }
  | { kind: "setEventGraphicPattern"; eventId: string; pattern: number }
  | {
      kind: "battleProcessing";
      troopId: string;
      canEscape: boolean;
      canLose: boolean;
      battleFlow?: "gauge" | "strict";
      troopSource?: "fixed" | "variable";
      troopVariableId?: string;
      branchOnResult?: boolean;
      /** 전투 개시 진형 강제(명령) 또는 접촉 방향(심볼 인카운트). 생략 = 시스템 설정. */
      formation?: import("@/battle/battleFormation").BattleStartFormation;
      // 이 전투를 기동한 맵 이벤트 id(트룹 배틀 이벤트 selfSwitch 의 소유 이벤트).
      // 랜덤 인카운터/필드 스폰 전투는 undefined.
      ownerEventId?: string;
      /** 랜덤 인카운터가 조우표 levelMin/levelMax 로 굴린 야생 레벨(그 외 경로는 없음). */
      enemyLevel?: number;
    }
  | {
      kind: "showPicture";
      pictureId: string;
      resourceId: string;
      x: number;
      y: number;
      scale?: number;
      opacity?: number;
      rotation?: number;
      durationMs?: number;
      easing?: EasingName;
      blendMode?: Exclude<BlendModeName, "normal">;
      waitForPicture?: boolean;
    }
  | { kind: "erasePicture"; pictureId: string }
  | ({ kind: "playAudio"; channel?: AudioChannel } & AudioTrackState)
  | { kind: "stopAudio"; channel?: AudioCommandChannel }
  | { kind: "setLighting"; ambient: number; color?: string; transitionMs: number }
  | { kind: "setWeather"; weather: WeatherKind; intensity: number; transitionMs: number }
  | { kind: "showAnimation"; target: ShowAnimationTarget; animationId: string; wait: boolean }
  | { kind: "showEmote"; target: EmoteTarget; emote: EmoteKind; durationMs: number }
  | {
      kind: "floatingText";
      text: string;
      target: ShowAnimationTarget;
      tone: FloatingTextTone;
      durationMs: number;
      wait: boolean;
    }
  | {
      kind: "inputText";
      stringVariableId: string;
      prompt: string;
      placeholder: string;
      defaultValue: string;
      maxLength: number;
      allowCancel: boolean;
    }
  | {
      kind: "readDocument";
      title: string;
      subtitle?: string;
      style: DocumentStyle;
      pages: readonly string[];
    }
  | {
      kind: "actionGauge";
      label: string;
      durationMs: number;
      style: ActionGaugeStyle;
      allowCancel: boolean;
    }
  | {
      kind: "locationBanner";
      title: string;
      eyebrow?: string;
      subtitle?: string;
      theme: LocationBannerTheme;
      durationMs: number;
      wait: boolean;
    }
  | {
      kind: "speechBubble";
      text: string;
      target: ShowAnimationTarget;
      mood: SpeechBubbleMood;
      durationMs: number;
      wait: boolean;
    }
  | {
      kind: "pushPullObject";
      targetEventId: string;
      mode: PushPullMode;
      direction: PushPullDirection;
      steps: number;
      speed: number;
      passabilityCheck: boolean;
      successSwitchId?: string;
      goalX?: number;
      goalY?: number;
      goalSwitchId?: string;
      wait: boolean;
    }
  | {
      kind: "impactFrame";
      preset: ImpactFramePreset;
      hitstopMs: number;
      flashColor: ImpactFrameFlashColor;
      shakeIntensity: number;
      durationMs: number;
      wait: boolean;
    }
  | {
      kind: "inspectHotspot";
      title: string;
      subtitle?: string;
      hotspots: readonly InspectHotspotItem[];
      allowCancel: boolean;
    }
  | {
      kind: "combinationLock";
      prompt: string;
      mode: LockPuzzleMode;
      answer: string;
      allowCancel: boolean;
    }
  | {
      kind: "characterLeap";
      target: EmoteTarget;
      dx: number;
      dy: number;
      heightPx: number;
      durationMs: number;
      passabilityCheck: boolean;
      dustEffect: boolean;
      wait: boolean;
    }
  | {
      kind: "throwProjectile";
      from: EmoteTarget;
      to: ShowAnimationTarget;
      style: ProjectileStyle;
      arcHeightPx: number;
      durationMs: number;
      hitSwitchId?: string;
      wait: boolean;
    }
  | {
      kind: "toastNotification";
      title: string;
      subtitle?: string;
      tone: ToastTone;
      durationMs: number;
      wait: boolean;
    }
  | {
      kind: "bossIntroCard";
      title: string;
      epithet?: string;
      subtitle?: string;
      theme: BossIntroTheme;
      durationMs: number;
      wait: boolean;
    }
  | {
      kind: "radialChoiceWheel";
      prompt?: string;
      upLabel: string;
      rightLabel: string;
      downLabel?: string;
      leftLabel?: string;
      allowCancel: boolean;
    }
  | {
      kind: "scrollingText";
      heading?: string;
      body: string;
      backdrop: ScrollBackdropStyle;
      speedPxPerSec: number;
      skippable: boolean;
    }
  | {
      kind: "visionCone";
      targetEventId: string;
      mode: VisionConeMode;
      rangeTiles: number;
      angleDeg: number;
      color: VisionConeColor;
      detectedSwitchId?: string;
    }
  | {
      kind: "crisisCountdown";
      mode: CrisisCountdownMode;
      label: string;
      durationSec: number;
      style: CrisisCountdownStyle;
      expireSwitchId?: string;
    }
  | { kind: "playMovie"; resourceId: string; wait: boolean; skippable: boolean }
  | { kind: "flashScreen"; red: number; green: number; blue: number; durationMs: number; wait?: boolean }
  | { kind: "shakeScreen"; intensity: number; durationMs: number; direction?: ShakeDirection; wait?: boolean }
  /** 한 자리·한 인물에 터지는 파티클. wait 가 아니면 흐름을 막지 않는다. */
  | { kind: "particleEffect"; preset: ParticlePreset; target: StagingTarget; durationMs: number; wait: boolean; sizePercent?: number }
  /** 캐릭터 모습 효과. 장면이 세션(m2Runtime.screen.spriteLooks)에 써서 매 프레임 그린다. */
  | { kind: "spriteLook"; target: Exclude<StagingTarget, { kind: "tile" }>; fields: Readonly<Record<string, unknown>> }
  /** 승강 장치 타기 — 발판·레일·사슬을 그리고 파티를 태워 위/아래로 옮긴다(playSceneLiftRide). */
  | ({ kind: "liftRide" } & import("@/project/eventCommands/liftRide").LiftRideSpec)
  | {
      kind: "scrollMap";
      direction: "down" | "left" | "right" | "up";
      distanceTiles: number;
      durationMs: number;
      wait: boolean;
      returnToPlayer: boolean;
      lock: boolean;
    }
  | {
      kind: "cameraControl";
      mode: "pan" | "follow" | "fixed" | "return";
      target: RuntimeCameraTarget;
      durationMs: number;
      wait: boolean;
      returnToPlayer: boolean;
      offsetX?: number;
      offsetY?: number;
      zoom?: number;
      easing?: EasingName;
    }
  | { kind: "relocateEvents"; eventIds: readonly string[] }
  /** Get On/Off Vehicle — 씬이 정면·발밑의 탈것에 타거나 내린다(안 되면 아무 일도 없다). */
  | { kind: "vehicle"; boarded: boolean }
  | { kind: "spawnEvent"; eventId: string }
  | { kind: "removeEvent"; eventId: string }
  | {
      kind: "shop";
      itemIds: string[];
      items?: readonly { readonly itemId: string; readonly price?: number }[];
      /** 헤더의 가게 이름(명령의 title). */
      title?: string;
      allowSell?: boolean;
      quantityMode?: "single" | "select";
      shopType?: ShopType;
      shopUiPreset?: import("@/project/types").ShopUiPreset;
      messageType?: ShopMessageType;
      /** 상인 소지금(플레이어 물품 매입 예산). 생략 시 기본 100G. */
      merchantGold?: number;
      branchOnTransaction?: boolean;
      branchOnFailedTransaction?: boolean;
      /** 추가 서비스. 예전에는 pause 페이로드에서 빠져 에디터 설정이 런타임에 도달하지 않았다. */
      shopServiceKind?: "repair" | "appraisal" | "pawn";
      /** 감정 대상 풀 — 비면 "해 드릴 일이 없습니다". */
      appraisalUnidentifiedPool?: readonly string[];
      /** 누적 지출 집계 키. 생략 시 "global". */
      loyaltyTierId?: string;
      /** 구매액 대비 마일리지 적립률(0..0.1). */
      mileageRate?: number;
      /** 가게 투자 레벨 0..5 — 상인 매입 예산 배수. */
      investmentLevel?: number;
      restockPolicy?: import("@/project/types").ShopRestockPolicy;
      economy?: import("@/project/types").ShopEconomyConfig;
      blackMarketFlag?: string;
      festivalFlag?: string;
    }
  | {
      kind: "inn";
      price: number;
      note?: string;
      question?: string;
      recoverMp?: boolean;
      advanceToMorning?: boolean;
      restDurationMs?: number;
      wakeDurationMs?: number;
      branchOnNotEnoughGold?: boolean;
    }
  | { kind: "gameOver"; message?: string; gameOverId?: string }
  | { kind: "returnToTitle"; title?: string; message?: string; presentation?: import("@/project/cinematicSettings").EndingPresentation; clear?: { readonly endingId: string }; continueTo?: import("@/project/types").EndingContinueTo; /** 에필로그 글을 대사창으로 이미 다 보였다 — 엔딩 카드가 같은 글을 다시 싣지 않는다. */ epiloguePlayed?: boolean };

/** 제작 공방 한 번의 결과 — ok 면 받은 물건, 아니면 못 만든 이유. */
export type CraftShopNotice = { readonly ok: boolean; readonly text: string };

export type ResumeValue = number | boolean | string | readonly string[] | undefined | void | "failed";
export type PendingStep = Exclude<StepResult["kind"], "done"> | "waitUntil";
export type ResumeAdvance = "continue" | "done";

export interface Frame {
  commands: Command[];
  pc: number;
  // 루프 본문 프레임인 경우, 이 프레임이 끝나면 부모 루프 명령으로 돌아가
  // body를 다시 실행한다. breakLoop 는 이 프레임을 제거하고 루프를 탈출한다.
  // undefined 이면 일반 프레임(끝나면 부모 pc += 1).
  //
  // `iterations` 는 **이 루프의** 완료 반복 수다. 반복마다 프레임을 새로 push 하므로
  // loopOwner 에 실어 넘긴다. 인터프리터 전역 카운터로 두면 안쪽 루프가 진입할 때마다
  // 바깥 루프의 수를 지워서 바깥 루프의 가드가 영원히 울리지 않는다.
  loopOwner?: { commands: Command[]; pc: number; iterations: number };
}

export interface InterpreterState {
  /** Host-owned proof hooks. Absent in ordinary game execution. */
  beforeCommand?: (command: Command) => void;
  onScreenFade?: () => void;
  onUnverified?: (reason: string) => never;
  onSafetyStop?: (stop: import("@/player/runtimeSafetyStop").RuntimeSafetyStop) => void;
  continueAfterTransfer?: boolean;
  stack: Frame[];
  waitUntil?: { elapsedMs: number; intervalMs: number };
  isEventIdle?: (target: string) => boolean;
  eventPositions?: import("@/project/runtimeEventState").RuntimeEventPositions;
  session: PlaySessionLike;
  maxStackDepth: number;
  project?: Project;
  currentFace?: FaceGraphic;
  /** 대사 없이 연달아 준 「얼굴 바꾸기」에서 화자와 다른 자리에 먼저 둔 얼굴 — 다음 대사의 듣는 사람 흉상이 된다. */
  listenerFace?: FaceGraphic;
  /** 마지막 대사 뒤에 「얼굴 바꾸기」가 이미 한 번 있었다. */
  faceSinceText?: boolean;
  /** 현재 currentFace 에 묶인 화자 이름 — changeFace 없이 다른 화자로 바뀌면 이전 흉상을 비운다(JRPG R6 P1). */
  faceSpeaker?: string;
  // 현재 실행 중인 이벤트 id. 셀프 스위치 조작/평가 기준.
  currentEventId?: string;
  /** 지금 떠 있는 조건 붙은 선택지의 화면 번호 표(choiceView.ts). 조건 없는 선택지면 없다. */
  choiceView?: import("@/project/choiceView").ChoiceView;
  /** 제작 공방에서 방금 끝난 제작의 결과 — 다시 열리는 같은 창이 한 번 보여 주고 지운다. */
  craftShopNotice?: CraftShopNotice;
  onFactionStanceChanged?: () => void;
  onFriendshipChanged?: (npcKey: string, delta: number) => void;
  // 루프 무한 반복 가드의 상한. 실제 카운트는 루프 프레임마다 따로 센다(Frame.loopOwner.iterations).
  maxLoopIterations: number;
  instructionsExecuted: number;
  maxInstructions: number;
  /** Live script sandboxes, one per frame that is inside a `script` command (scriptCommand.ts). Disposed on finish. */
  scriptRuns?: Map<Frame, import("@/player/script/scriptRun").ScriptRun>;
  /** 컷신 건너뛰기 빨리 감기 중이면 멈출 라벨 이름. 그 라벨 명령을 실행하면 지운다(commandCatalog «label»). */
  fastForwardLabel?: string;
  /** 빨리 감기가 라벨에 닿은 순간(그 라벨 뒤 명령보다 먼저) 부른다 — 건너뛰기가 미뤄 둔 카메라·레터박스 복원. */
  onFastForwardEnd?: () => void;
}

/** 테스트 플레이 계측(src/player/eventRunLog.ts)이 보는 프레임 위치. top 은 지금 맨 위 프레임의 명령 배열. */
export type InterpreterTraceFrame = { readonly depth: number; readonly pc: number; readonly top: readonly Command[] | undefined };

/**
 * 테스트 플레이 전용 실행 추적. 내보낸 게임은 넘기지 않는다(eventRunLog 는 qaInstrumentation 씬만 설치).
 * enter 는 명령 실행 직전에 불리고, 돌려준 함수는 그 명령이 끝난 직후(같은 동기 구간) 불린다.
 * shouldPause 가 true 면 인터프리터는 그 명령을 실행하지 않고 debugStep 단계를 낸다.
 */
export interface InterpreterTrace {
  readonly enter: (command: Command, frame: InterpreterTraceFrame) => ((after: InterpreterTraceFrame) => void) | void;
  readonly shouldPause?: (command: Command, frame: InterpreterTraceFrame) => boolean;
}

export interface InterpreterOptions {
  readonly trace?: InterpreterTrace;
  readonly beforeCommand?: (command: Command) => void;
  readonly onScreenFade?: () => void;
  readonly onUnverified?: (reason: string) => never;
  /** 명령·루프·스택 예산에 걸려 멈춘 순간. 화면 알림과 도구가 읽는 기록을 여기서 받는다(runtimeSafetyStop.ts). */
  readonly onSafetyStop?: (stop: import("@/player/runtimeSafetyStop").RuntimeSafetyStop) => void;
  /** An admitted detection command list may continue after its own transfer; legacy callers still terminate. */
  readonly continueAfterTransfer?: boolean;
  readonly getEventPositions?: () => import("@/project/runtimeEventState").RuntimeEventPositions;
  readonly isEventIdle?: (target: string) => boolean;
  readonly eventPositions?: import("@/project/runtimeEventState").RuntimeEventPositions;
  readonly maxLoopIterations?: number;
  readonly maxInstructions?: number;
  readonly currentEventId?: string;
  /** 진영 태도가 바뀐 프레임에 액션 전투의 타깃 캐시를 비우는 런타임 훅. */
  readonly onFactionStanceChanged?: () => void;
  /** 호감이 바뀐 직후 — 관계 중심 게임은 화면 구석에 짧은 알림을 띄운다(playSceneRelationshipPulse). */
  readonly onFriendshipChanged?: (npcKey: string, delta: number) => void;
  readonly onFastForwardEnd?: () => void;
}

export interface Interpreter {
  start(): StepResult;
  resume(value: ResumeValue): StepResult;
  // 병렬 이벤트 등에서 현재 pending(블로킹) 단계를 건너뛰고 다음 명령으로 진행한다.
  // 메인 이벤트 흐름에서는 사용하지 않는다.
  skip(): StepResult;
  // 컷신 스킵처럼 외부 입력이 현재 큐를 특정 라벨로 보낼 때 사용한다.
  jumpToLabel(name: string): StepResult;
  /**
   * 컷신 건너뛰기 — 라벨까지 **빨리 감는다**. jumpToLabel 은 사이 명령을 버려 그 장면이 주던 아이템·동료·스위치·
   * 레터박스 해제를 잃었다(폴른 스타 2026-11-04). 이 표식이 있는 동안 호출자는 기다리는 단계(대사·대기·연출)를
   * 즉시 넘기고 상태를 바꾸는 명령은 그대로 실행한다. 라벨을 지나면 스스로 풀린다. 라벨이 없으면 false.
   */
  beginFastForward(name: string): boolean;
  isFastForwarding(): boolean;
  /** 빨리 감기를 멈춘다(선택지·전투·맵 이동처럼 대신할 수 없는 걸음 앞에서). */
  endFastForward(): void;
  isDone(): boolean;
}

export type CommandExecution =
  | { kind: "continue" }
  | { kind: "done" }
  | { kind: "pause"; pending: PendingStep; step: Exclude<StepResult, { kind: "done" }> };
