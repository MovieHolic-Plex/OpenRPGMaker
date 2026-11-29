import type { BlendModeName } from "@/project/blendMode";
import type { EasingName } from "@/project/easing";
import { ownsMonsterSpecies } from "@/project/monsterOwnership";
import { initialDifficultyId } from "@/project/difficulty";
// project/session.ts
// PlaySession: 플레이 중 런타임 상태. Project는 읽기 전용, 가변 상태는 여기에.
// v2: switches/variables/timers/mapOverrides 포함.
// 스펙 docs/specs/2026-06-18-oprn-overhaul-design.md §8.2.

import type { ActorId, ActorInitialEquipment, ActorParameterKey, CharacterFootprint, Command, CropId, EventPageGraphic, FarmAnimalStartInstance, FarmBuildingPlacement, HomeDecorationPlacement, LightingState, MapId, MonsterInstanceId, MonsterSpeciesId, Project, ProjectStartState, SkillId, StateId, Condition, MessageWindowSettings, WeatherKind } from "./types";
import type { FactionStanceOverrides } from "@/project/factionRuntime";
import type { M2RuntimeState,
PlaySessionLike,
RuntimeCameraSessionState,
RuntimeEventLocation,
RuntimeNpcScheduleState,
RuntimeNpcTravelState,
RuntimeRemovedEventIds,
RuntimeSpawnedEventState, } from "@/project/sessionRuntimeTypes"
import { compareVariableValue } from "@/project/conditionEvaluation";
import { evalActorQueryCondition, type ActorQueryHost, type ActorQueryOptions } from "@/project/conditionActorQueries";
import { conditionMatchesSeason, conditionMatchesTimePhase, initialGameTime, type BattleResult, type GameTime, type Season } from "@/project/gameTime";
import {
  evalRelationshipCondition,
  type RelationshipState,
} from "./relationshipState";
import { resolveSocialKey, type SocialHost } from "@/project/socialKey";
import { initialActorVitals, syncActorVitals } from "@/project/sessionVitals";
import { actorExperienceFloor, floorActorExperience } from "@/project/actorModel";
import type { ActorVitals } from "@/project/sessionVitals";
import { createRngState, nextRngFloat, type RngState, type RngStreamName } from "@/util/rng";
import { initializeCollections, markDiscovered, validProgress, type CollectionProgress } from "@/project/collections";
import { normalizeLightingState } from "@/project/lightingRules";
import { transitionItemStates, type ItemTransitionAction } from "@/project/itemTransitions";
import { evalRoguelikeRunCondition, type RoguelikeRunState } from "@/project/roguelikeRun";
import { resolveItemQuantity, type ItemQuantityOperation } from "@/project/itemQuantities";
import { GOLD_MAX, type ShopHaggleVisitState } from "@/project/economyValues";
import { initialFarmAnimalStates } from "@/project/p1FoundationRecords";
import { reconcileLinkedAnimalHousing } from "./animalHousing";
import { applyDailyWeatherForDate } from "@/project/dailyWeather";
import { ensureM2Runtime } from "@/player/interpreter/m2RuntimeState";
import { weatherToRuntimeString } from "@/player/weather/weatherModel";

export type AudioChannel = "bgm" | "bgs" | "ambient" | "me" | "se";

export type AudioTrackState = {
  readonly resourceId: string;
  readonly loop: boolean;
  /** Authored loudness: percent 0..100, or a gain fraction in (0, 1). Independent of the user mixer. */
  readonly volume?: number;
  readonly fadeInMs?: number;
};

export type AudioCommandState = {
  bgm?: AudioTrackState;
  bgs?: AudioTrackState;
  ambient?: AudioTrackState;
  me?: AudioTrackState;
  se?: AudioTrackState;
};

export type PictureState = {
  readonly pictureId: string;
  readonly resourceId: string;
  readonly x: number;
  readonly y: number;
  // Move Picture 트윈용 선택 필드(RM2K3 호환). 미지정 시 기본값으로 렌더.
  // scale: %(기본 100), opacity: 0~255(기본 255), rotation: 도(기본 0),
  // durationMs: 이 상태로의 전환에 걸릴 시간(0=즉시).
  readonly scale?: number;
  readonly opacity?: number;
  readonly rotation?: number;
  readonly durationMs?: number;
  /** 전환 곡선(생략 = 일정하게). */
  readonly easing?: EasingName;
  /** 아래 화면과 섞는 방식(생략 = 보통). */
  readonly blendMode?: Exclude<BlendModeName, "normal">;
};

const pendingPictureTransitions = new WeakSet<PictureState>();

export type ActorRowPosition = "front" | "back";

export type RuntimeFollower = {
  /** Stable key for sprite map — survives renames. Missing on old saves (fallback to name). */
  readonly id?: string;
  readonly eventId?: string;
  readonly graphic: EventPageGraphic;
  readonly name: string;
  /** Omitted or "actor" = legacy actor/script follower. "monster" = overworld train from monsterParty. */
  readonly kind?: "actor" | "monster";
  readonly monsterInstanceId?: string;
  /** "party" = system.companions.fromParty 가 파티에서 파생한 동료. 파티가 바뀌면 다시 계산된다. */
  readonly source?: "party";
};

export type RuntimeFollowerTrailPoint = {
  readonly x: number;
  readonly y: number;
  readonly direction?: "down" | "left" | "right" | "up";
};

export type MonsterInstanceIvs = {
  readonly hp: number;
  readonly atk: number;
  readonly def: number;
  readonly spd: number;
};

/** 노력치(옵트인, system.monsterStatRules.evs). 한 종목 255·합계 510. 생략 = 0. */
export type MonsterInstanceEvs = {
  readonly hp: number;
  readonly atk: number;
  readonly def: number;
  readonly spd: number;
};

export type MonsterCaughtAt = {
  readonly mapId: MapId;
  readonly x: number;
  readonly y: number;
};

export type MonsterInstance = {
  readonly instanceId: MonsterInstanceId;
  readonly speciesId: MonsterSpeciesId;
  readonly nickname?: string;
  /** 성별(종에 genderRatio 가 있을 때만). 생략 = 무성. */
  readonly gender?: "male" | "female";
  /** 색이 다른 개체(system.shinyRate 가 있을 때만 나온다). */
  readonly shiny?: true;
  readonly level: number;
  readonly exp: number;
  readonly currentHp?: number;
  readonly skillIds?: readonly SkillId[];
  /** Persistent major/volatile state ids carried between battles. */
  readonly stateIds?: readonly StateId[];
  /** Per-state elapsed turn counters for persistent state semantics. */
  readonly stateTurns?: Readonly<Record<StateId, number>>;
  /** Remaining PP by learned skill id. */
  readonly skillPp?: Readonly<Record<SkillId, number>>;
  /** Learned moves awaiting a replace-or-reject choice when the active set is full. */
  readonly pendingSkillIds?: readonly SkillId[];
  readonly ivs?: MonsterInstanceIvs;
  /** 성격 id(monsterStatRules.MONSTER_NATURES). 옵트인(system.monsterStatRules.natures) 프로젝트에서만 정해진다. 생략 = 중립. */
  readonly nature?: string;
  /** 노력치. 옵트인(system.monsterStatRules.evs) 프로젝트에서만 쌓인다. 생략 = 0. */
  readonly evs?: MonsterInstanceEvs;
  /** 지니고 있는 도구(heldEffect 가 있는 아이템 id). 생략 = 없음. 열매는 전투에서 쓰면 비워진다. */
  readonly heldItemId?: string;
  readonly friendship: number;
  readonly caughtAt: MonsterCaughtAt;
  /** 이 몬스터를 잡은 볼(아이템 id). 생략 = 선물·시작 몬스터 등 포획이 아닌 입수. 메뉴가 볼 이름·아이콘을 보인다. */
  readonly caughtBallId?: string;
  /** 보관함(PC 상자)에서 앉은 절대 칸 번호(상자×30+칸). 생략 = 보관 순서대로 첫 빈 칸. project/monsterBox.ts 가 읽고 쓴다. */
  readonly boxSlot?: number;
};

export type FarmPlotState = {
  readonly tilled: boolean;
  readonly watered: boolean;
  readonly cropId?: CropId;
  readonly plantedDay?: { readonly day: number; readonly season: Season; readonly year: number };
  readonly stage?: number;
  readonly dead?: boolean;
  // 단계별 소요일을 결정적으로 누적하기 위한 런타임 진행도. 저장/로드 대상이다.
  readonly growthDays?: number;
  // Absent until a successful regrowing harvest; zero means ready to harvest again.
  readonly regrowDaysRemaining?: number;
};

export type FarmPlots = Record<MapId, Record<string, FarmPlotState>>;
export type DailyGiftLog = Record<string, string>;
export type DailyTalkLog = Record<string, string>;

export type ShippingSettlementEntry = {
  readonly itemId: string;
  readonly count: number;
  readonly unitPrice: number;
  readonly subtotal: number;
};

export type ShippingSettlement = {
  readonly dayKey: string;
  readonly entries: readonly ShippingSettlementEntry[];
  readonly total: number;
  readonly credited: number;
};

export type LifeRecoveryJson = null | boolean | number | string | readonly LifeRecoveryJson[] | { readonly [key: string]: LifeRecoveryJson };
export type LifeRecoveryClaim = {
  readonly id: string;
  readonly sourceKind: string;
  readonly sourceId: string;
  readonly reason: string;
  readonly items: readonly import("./types").ItemAmount[];
  readonly unresolved?: { readonly record: LifeRecoveryJson; readonly detail: string };
};
export type LifeRecoveryState = {
  readonly nextSequence: number;
  readonly claims: Record<string, LifeRecoveryClaim>;
};
export type MakerContract = {
  readonly inputs: readonly import("./types").ItemAmount[];
  readonly outputs: readonly import("./types").ItemAmount[];
  readonly durationMinutes: number;
  readonly timeBasis: { readonly dayStartHour: number; readonly dayEndHour: number; readonly daysPerSeason: number };
};
/** Runtime receipts only: authored/legacy placements must not invent past payment. */
export type SpatialPaymentReceipt = {
  readonly gold: number;
  readonly items: readonly import("./types").ItemAmount[];
};
export type FarmBuildingPlacementState = FarmBuildingPlacement & { readonly paymentReceipt?: SpatialPaymentReceipt };
export type HomeDecorationPlacementState = HomeDecorationPlacement & {
  readonly paymentReceipt?: SpatialPaymentReceipt;
  readonly recoveryItem?: import("./types").ItemAmount;
};

export type MakerInstanceState = {
  readonly instanceId: string;
  readonly makerId: string;
  readonly status: "idle" | "processing" | "ready";
  readonly startedAtMinute?: number;
  readonly readyAtMinute?: number;
  readonly contract?: MakerContract;
};

export type DailyWeatherState = {
  readonly dayKey: string;
  readonly kind: WeatherKind;
  readonly intensity: number;
};

export type FarmAnimalState = FarmAnimalStartInstance & {
  readonly friendship: number;
  readonly productionProgress: number;
  readonly readyProductCount: number;
  readonly lastFedDayKey?: string;
  readonly lastPettedDayKey?: string;
  readonly lastAdvancedDayKey?: string;
};

export const FRIENDSHIP_MIN = 0;
export const FRIENDSHIP_MAX = 1000;

export const DEFAULT_MESSAGE_WINDOW_SETTINGS: MessageWindowSettings = {
  format: "normal",
  position: "bottom",
  preventObscuringPlayer: true,
  allowEventMovementDuringWait: false,
};

export interface PlaySession {
  // 스위치 런타임 값(switchId → bool).
  switches: Record<string, boolean>;
  /** Sandboxed per-plugin save state (pluginId → JSON object, openwiki/plugins.md). Optional; no migration. */
  pluginState?: import("./plugins/types").PluginStateMap;
  // 셀프 스위치 런타임 값(eventId → (A/B/C/D → bool)).
  selfSwitches: Record<string, Partial<Record<string, boolean>>>;
  // 변수 런타임 값(variableId → number).
  variables: Record<string, number>;
  // 타이머(id → 남은 초).
  timers: Record<string, number>;
  gold: number;
  inventory: Record<string, number>;
  collections?: Record<string, CollectionProgress>;
  museumRewardAppliedIds?: string[];
  forageLastAdvancedDayKey?: string;
  /** Successful-use cursor for the current FIFO copy of each finite-use item. */
  itemUseCharges?: Record<string, number>;
  /** persistKill 필드 스폰의 영구 처치 수(mapId → spawnId → 처치 수). 세이브에 포함된다. */
  killedFieldSpawns?: Record<string, Record<string, number>>;
  partyActorIds: string[];
  shopLoyaltySpend?: Record<string, number>;
  shopTradeCounts?: Record<string, { sold: number; bought: number }>;
  shopMileagePoints?: number;
  shopPawnTickets?: Record<string, { itemId: string; pawnPrice: number; dueDayKey: string }>;
  shopLastRestockDayKey?: Record<string, string>;
  shopMerchantGold?: Record<string, number>;
  shopHaggleState?: Record<string, ShopHaggleVisitState>;
  shopReputation?: Record<string, number>;
  shopShelf?: Record<string, Record<string, number>>;
  energy?: number;
  shippingQueue?: Record<string, number>;
  shippingLastSettledDayKey?: string;
  /** Source calendar day consumed by the most recent atomic day transition. */
  dayTransitionLastDayKey?: string;
  shippingHistory?: ShippingSettlement[];
  bundleContributions?: Record<string, Record<string, number>>;
  completedBundleIds?: string[];
  bundleRewardAppliedIds?: string[];
  unlockedRegionIds?: string[];
  unlockedRecipeIds?: string[];
  makerInstances?: Record<string, MakerInstanceState>;
  lifeRecovery?: LifeRecoveryState;
  /** Current resolved day only. Forecasts are recomputed and never stored in saves. */
  dailyWeather?: DailyWeatherState;
  farmAnimals?: Record<string, FarmAnimalState>;
  farmBuildingPlacements?: Record<string, FarmBuildingPlacementState>;
  homeDecorationPlacements?: Record<string, HomeDecorationPlacementState>;
  monsterInstances: Record<MonsterInstanceId, MonsterInstance>;
  monsterParty: MonsterInstanceId[];
  monsterBox: MonsterInstanceId[];
  /** 놓아주기·교환·합성으로 지운 개체 번호 중 가장 큰 값. 새 개체 id 가 지운 id 를 다시 쓰지 않게 한다. 생략 = 지운 적 없음. */
  retiredMonsterInstanceSeq?: number;
  actorSkillIds: Record<ActorId, SkillId[]>;
  /** 「잊기」로 지운 스킬(배우별). 직업·배우 레벨 습득으로 생기는 스킬도 여기 있으면 모른다. 다시 배우면 빠진다. 생략 = 없음. */
  actorForgottenSkillIds?: Record<ActorId, SkillId[]>;
  /** Remaining Gen1 PP for the legacy actor-party fallback path. */
  actorSkillPp?: Record<ActorId, Record<SkillId, number>>;
  // 런타임 전투 메뉴 오버라이드(Change Battle Commands). actorId → battleCommand ids.
  actorBattleCommands?: Record<ActorId, string[]>;
  actorExperience: Record<string, number>;
  /** 배우별 누적 기술 포인트(TP). 승리 시 얻고 learnedSkills[].tp 문턱으로 기술을 배운다. 생략 = 없음. */
  actorTechPoints?: Record<string, number>;
  /** 마석 AP 진행: 배우 → 스킬 id → 누적 AP. EquipmentRecord.apGrants 가 채우고, 필요 AP 에 닿으면 영구 습득(actorSkillIds·learnedViaAp). 생략 = 없음. */
  actorApProgress?: Record<ActorId, Record<SkillId, number>>;
  /** 마석 AP 로 영구 습득한 스킬(배우별). 장비를 벗어도 남는다 — 같은 스킬이 actorSkillIds 에도 들어 있다. 생략 = 없음. */
  learnedViaAp?: Record<ActorId, SkillId[]>;
  /** 폭주(rage 기술) 배우가 승리 때마다 모은 몬스터 목록(몬스터 레코드 id, 배우당 최대 64). 생략 = 없음. */
  actorRageEnemyIds?: Record<ActorId, string[]>;
  /** 알아낸 적 약점·저항(적 레코드 id → `element:<id>`|`type:physical|magic` → 배율). 처음 맞힌 타격에서 적힌다(src/battle/weaknessDiscovery.ts). 생략 = 아직 없음. */
  knownWeaknesses?: Record<string, Record<string, number>>;
  actorLevels: Record<string, number>;
  actorVitals: Record<string, ActorVitals>;
  eventLocations: Record<string, RuntimeEventLocation>;
  horror?: import("./horrorState").HorrorState;
  detectionEncounterCompletions?: import("./npcBehavior").DetectionEncounterCompletions;
  // Erase Event 런타임 소거 목록. 맵을 다시 로드/진입하면 RM2003 관례대로 초기화된다.
  erasedEventIds: string[];
  // Persistent Modern Remove Event state. Erase Event remains map-entry scoped.
  removedEventIds?: RuntimeRemovedEventIds;
  spawnedEvents?: Record<string, RuntimeSpawnedEventState>;
  camera?: RuntimeCameraSessionState;
  lighting: LightingState;
  npcTravelStates: Record<string, RuntimeNpcTravelState>;
  npcActivities?: Record<string, string>;
  npcScheduleStates?: Record<string, RuntimeNpcScheduleState>;
  // 라이프스킬 XP/레벨 (skillId → { xp, level }).
  lifeSkills?: Record<string, { xp: number; level: number }>;
  followers: RuntimeFollower[];
  followerTrail: RuntimeFollowerTrailPoint[];
  actorEquipment: Record<string, ActorInitialEquipment>;
  actorRows: Record<string, ActorRowPosition>;
  battleReports?: import("@/project/battleReports").BattleReport[];
  // 런타임 액터 이름 오버라이드(enterHeroName 등). actorId → 이름. 미설정 시 DB 이름 사용.
  actorNames?: Record<string, string>;
  // 런타임 액터 별명 오버라이드(Change Actor Nickname). actorId → 별명.
  actorNicknames?: Record<string, string>;
  // 런타임 액터 얼굴 오버라이드(Change Actor Faceset). actorId → 낱장 얼굴 resourceId.
  actorFaceResourceIds?: Record<string, string>;
  // 런타임 주인공 그래픽 오버라이드(Change Actor Graphic). actorId → charset resourceId.
  actorCharacterResourceIds?: Record<string, string>;
  // 런타임 직업 오버라이드(Change Actor Class/승급). actorId → classId.
  growthProgress?: import("./growth/types").GrowthProgress;
  promotionLineage?: import("./growth/types").PromotionLineage;
  classOverrides: Record<string, string>;
  // 런타임 능력치 영구 보정(Change Parameters). actorId → parameterKey → delta.
  actorParamBonuses?: Record<string, Partial<Record<ActorParameterKey, number>>>;
  // 필드/전투로 이어지는 런타임 상태 이상(Change State).
  actorStateIds?: Record<string, string[]>;
  /** 저작 태도표와 다른 진영 쌍만 담는 런타임 평판 오버레이. */
  factionStanceOverrides?: FactionStanceOverrides;
  /**
   * 명명 로케이션 드나듦 트리거의 «직전 점유» 기록(mapId → locationId[]).
   * **ID 만** 담는다 — 사각형을 복사하면 저작자가 구역을 옮긴 뒤에도 세이브 안의 낡은
   * 사각형이 판정을 지배한다. 생략(기본)이면 첫 판정이 기준선만 심고 발동하지 않는다.
   * 계약은 `src/project/locationTransitions.ts`.
   */
  occupiedLocationIds?: Record<MapId, string[]>;
  /** 탈것 탑승·세운 자리. 생략 = 걷는 중이고 모든 탈것이 저작 위치에 있다. */
  vehicle?: import("@/project/vehicles").VehicleSessionState;
  // 현재 위치(맵 진입/transfer 시 갱신).
  currentMapId: MapId;
  x: number;
  y: number;
  /**
   * 주인공 몸 크기의 **런타임 오버라이드**. 생략(기본)이면 `system.playerFootprint` 를 쓰고,
   * 그것도 없으면 1x1 이다 — 액터 이름 오버라이드(actorNames)와 같은 관례다.
   *
   * 저작값을 세션에 복사해 두지 않는 이유: 복사하면 저작값을 고친 프로젝트를 옛 세이브로
   * 열었을 때 세션이 낡은 크기를 되살린다. 해소는 항상 {@link resolvePlayerBody} 한 곳에서 한다.
   */
  playerFootprint?: CharacterFootprint;
  /** 주인공 통행 차단 행의 런타임 오버라이드. 생략이면 `system.playerPassRows`, 그것도 없으면 몸 높이 전체. */
  playerPassRows?: number;
  // 런타임 맵 상태(changeTile 반영). mapId → { lower, upper } 오버라이드.
  mapOverrides: Record<MapId, MapTileOverrides>;
  /**
   * 카운트다운 타이머 중 지금 흐르는 것(timerId → 진행 중). 값(`timers`)만 저장하면 불러온 뒤 시계가 멈춘다 —
   * 장면의 runtimeTimers 가 이 표로 다시 짜인다(PlayScene.create · applySession). 없으면 모두 멈춘 상태.
   */
  timerActive?: Record<string, boolean>;
  farmPlots?: FarmPlots;
  // farmPlots 성장 틱이 적용된 마지막 달력 날짜. 시계가 날짜를 넘길 때마다 여기까지의 차이만큼만 성장시킨다.
  farmPlotsAdvancedThrough?: { readonly day: number; readonly season: Season; readonly year: number };
  friendship?: Record<string, number>;
  relationships?: Record<string, RelationshipState>;
  /** 갤러리에 남긴 그림. 본 순서. 시스템이 꺼져 있으면 메뉴만 숨기고 기록은 유지한다. */
  galleryUnlocks?: string[];
  /** 지난 대사 기록(백로그) — 최근 N건 링 버퍼. meta.oprnDialogueSystem.backlog 가 켜진 게임만 쌓인다. 세이브에 실린다. project/dialogueSystem.ts */
  dialogueBacklog?: import("@/project/dialogueSystem").BacklogEntry[];
  /** 읽은 글 표시(화자+본문 해시). 「읽은 글만 스킵」 판정에 쓴다. 상한 READ_FLAG_LIMIT. */
  dialogueRead?: string[];
  dailyGifts?: DailyGiftLog;
  dailyTalks?: DailyTalkLog;
  /** 소셜 루프(system.socialLoop)가 켜졌을 때만 생긴다: 오늘 쓴 시간대 칸과 사람별 오늘 얻은 호감. project/socialLoop.ts. */
  socialLoop?: import("@/project/socialLoop").SocialLoopDayState;
  /** Accumulated player steps toward the next monster walk-care tick. */
  monsterCareSteps?: number;
  /** Completed Gen1 monster-party field steps modulo the four-step poison tick. */
  monsterFieldPoisonSteps?: number;
  /** Friendship points granted by walk care ticks, keyed by giftDayKey. */
  monsterCareDaily?: Record<string, number>;
  /** Opt-in: currently equipped tool item id (hand). */
  equippedToolItemId?: string;
  /** 야생 조우 보호(도망 뒤 무적 걸음·벌레퇴치·던전 입구). 값이 없으면 필드째 생략. project/encounterGuard.ts. */
  encounterGuard?: import("@/project/encounterGuard").EncounterGuardState;
  /** Opt-in: chest storage by chest id. */
  chests?: Record<string, import("@/project/placeables").ChestState>;
  /** Opt-in: placed furniture/objects by map:x,y key. */
  placeables?: Record<string, import("@/project/placeables").PlaceableObjectState>;
  // 레거시 호환(flags → switches로 마이그레이션됐지만 보존).
  flags: Record<string, boolean>;
  battleResult?: BattleResult;
  commonEvents?: { id: string; commands: Command[] }[];
  audio: AudioCommandState;
  systemAudioOverrides?: import("./systemAudioOverrides").SystemAudioOverrides;
  pictures: Record<string, PictureState>;
  /**
   * «문장 표시 설정»이 남긴 대사창(형식·위치·가림 방지·대기 중 이벤트 이동).
   * 기본값과 다를 때만 세이브에 실린다. 없거나 깨진 옛 세이브는 기본 창으로 불러온다.
   */
  messageWindowSettings?: MessageWindowSettings;
  m2Runtime?: M2RuntimeState;
  // 누적 플레이 타임(초). 매 프레임 update 에서 증가.
  playTimeSeconds: number;
  /** 주인공이 보는 방향(필드 씬이 이동·회전 때 기록). 생략 = 아래. 방향 조건이 읽는다. */
  playerFacing?: import("./types").Dir;
  /** 문자열 변수(Input Text 가 쓴다). 생략 = 전부 빈 문자열. */
  stringVariables?: Record<string, string>;
  /** 누적 필드 걸음 수. Data Query `steps` 가 읽는다. */
  stepCount?: number;
  /** 방문 순간이동 지점(Set Teleportation Point 가 쌓고 Teleport Menu 가 읽는다). */
  teleportPoints?: import("./teleportPoints").TeleportPoint[];
  /** 미니게임 최고 점수(id → 점수). 세이브에 들어간다. */
  highScores?: Record<string, number>;
  /** 주간 일정표(G4): `planSchedule` 이 저장한 계획(scheduleId → 슬롯 순서의 활동 id). 세이브에 들어간다. project/schedule.ts */
  schedulePlans?: import("./schedule").SchedulePlans;
  /** 일정표 활동 사용 횟수(scheduleId → activityId → 횟수). `maxUses` 판정에 쓴다. 세이브에 들어간다. */
  scheduleUses?: import("./schedule").ScheduleUses;
  /** 진행 중인 `runSchedule`. 활동이 맵을 옮겨도 다음 슬롯을 이어 돌리는 대기열. 끝나면 지운다. 세이브에 들어간다. */
  scheduleRun?: import("./schedule").ScheduleRunState;
  /** 이야기 일지 줄(«Journal Line» 이 쌓고 ESC 메뉴 「일지」 가 읽는다). 세이브에 들어간다. project/storyJournal.ts */
  storyJournal?: import("./storyJournal").JournalLine[];
  /** 괴물 도감 기록(만난 적·쓰러뜨린 수·알린 칸). 세이브에 들어간다. project/bestiary.ts */
  bestiary?: import("./bestiary").BestiarySessionState;
  /** Key Poll 이 읽는 지금 눌린 키(필드 씬이 매 프레임 쓴다). 세이브에 넣지 않는다. */
  heldInput?: { readonly dir: number; readonly confirm: boolean; readonly cancel: boolean; readonly dash: boolean };
  /** 상태별 필드 걸음 카운터(actorId → stateId → 걸음). 걸음 상태 효과(#25)가 쓴다. */
  stateStepCounts?: Record<string, Record<string, number>>;
  /** 상태별 치른 전투 수(actorId → stateId → 전투). releaseAfterBattles(칼 기름 「싸움 N번」)가 쓴다. 세이브에 들어간다. */
  stateBattleCounts?: Record<string, Record<string, number>>;
  /**
   * 이 기기의 회차 기록 사본(부팅 때 clearRecord 에서 채운다, 세이브에 넣지 않는다).
   * 회차는 세이브 슬롯이 아니라 기기에 속한다 — 예전 세이브를 불러도 '이미 본 엔딩' 은 남는다.
   */
  clearHistory?: { count: number; endingIds: string[] };
  rng?: RngState;
  gameTime?: GameTime;
  /** Optional roguelike run lifecycle. Authored project data never lives here. */
  roguelikeRun?: RoguelikeRunState;
  /** 현재 난이도 id(system.difficulties). 생략 = 난이도 없음 또는 목록 첫 줄. */
  difficultyId?: string;
  /** 이름 붙은 파티 묶음(storeParty/recallParty). 생략 = 없음. */
  partySets?: Record<string, PartySetState>;
  /** 지금 조작 중인 파티 묶음 이름. recallParty 가 전환 전에 현재 파티를 이 이름으로 저장한다. */
  activePartySetId?: string;
  /** 메뉴 «바라보는 대상에 사용»이 발동 중인 아이템 id. 그 한 번의 페이지 판정·실행 동안만 있고 저장하지 않는다. */
  itemUsedId?: string;
  /** 배우별 장착 스킬(ActorRecord.loadoutSlots 가 있는 배우만). 생략 = 아직 장착 안 함. */
  actorSkillLoadouts?: Record<ActorId, SkillId[]>;
}

/** 파티 묶음 하나 — 구성원과 선 자리. */
export interface PartySetState {
  readonly actorIds: string[];
  readonly mapId: MapId;
  readonly x: number;
  readonly y: number;
}

// 프로젝트 "시작 상태"(에디터가 정의하는 초기 스위치/변수/골드/인벤토리/파티)를
// 명시적으로 읽는 헬퍼. 런타임 상태(PlaySession = scene.session)와 혼동하지 않도록,
// "이 값은 플레이 중 상태가 아니라 시작 상태다"라는 의도를 코드로 표시한다.
// 직렬화 키는 마이그레이션 없이 `session` 그대로 유지한다.
export { GOLD_MAX } from "@/project/economyValues";

export function startStateOf(project: Project): ProjectStartState {
  return project.session;
}

// Project로부터 새 세션 시작.
// 스위치/변수는 Database 정의에서 0/false 로 초기화(Project.flags는 레거시).
export function startSession(project: Project, seed?: number): PlaySession {
  const start = startStateOf(project);
  /**
   * 저작된 시작 상태를 **존중한다**. `ProjectStartState` 는 그 타입 주석부터
   * "에디터가 정의하는 초기 스위치/변수 … 새 세션의 시드로만 쓰인다" 라고 선언하는데,
   * 예전에는 여기서 전부 false/0 으로 덮어써 저작값이 조용히 버려졌다 — 농사 데모가
   * `var_stamina: 100` 을 저작했는데 런타임에서 0 으로 시작하는 것을 브라우저에서 실측했다.
   * 선언된 id 만 시드한다(시작 상태에만 있는 미선언 id 는 무시 — 옛 세이브 잔재를 되살리지 않는다).
   */
  const switches: Record<string, boolean> = {};
  for (const sw of project.switches) {
    switches[sw.id] = start.switches?.[sw.id] ?? false;
  }
  // 레거시 flags도 스위치로 보정(마이그레이션 잔여 대비).
  for (const [k, v] of Object.entries(project.flags)) {
    if (!(k in switches)) switches[k] = v;
  }
  const variables: Record<string, number> = {};
  for (const v of project.variables) {
    variables[v.id] = start.variables?.[v.id] ?? 0;
  }
  const gameTime = initialGameTime(project.system.timeSystem);
  const session: PlaySession = {
    switches,
    selfSwitches: {},
    variables,
    timers: { ...(start.timers ?? {}) },
    // 시작 소지금은 인벤토리/파티와 마찬가지로 프로젝트 시작 상태 설정을 따른다.
    gold: Math.min(GOLD_MAX, Math.max(0, start.gold ?? 0)),
    inventory: { ...start.inventory },
    collections: project.system.collections?.enabled === true
      || project.system.fishing?.enabled === true
      || project.system.seasonalForage?.enabled === true
      || project.system.museum?.enabled === true
      ? initializeCollections(start.inventory)
      : undefined,
    museumRewardAppliedIds: project.system.museum?.enabled === true ? [] : undefined,
    itemUseCharges: {},
    partyActorIds: [...start.partyActorIds],
    energy: project.system.energy
      ? Math.min(project.system.energy.max, Math.max(0, project.system.energy.initial ?? project.system.energy.max))
      : undefined,
    shippingQueue: {},
    shippingHistory: [],
    bundleContributions: {},
    completedBundleIds: [],
    bundleRewardAppliedIds: [],
    unlockedRegionIds: [],
    unlockedRecipeIds: [],
    makerInstances: {},
    farmAnimals: initialFarmAnimalStates(start.farmAnimals),
    farmBuildingPlacements: initialSpatialPlacementRecord(start.farmBuildingPlacements),
    homeDecorationPlacements: initialSpatialPlacementRecord(start.homeDecorationPlacements),
    monsterInstances: structuredClone(start.monsterInstances ?? {}),
    monsterParty: [...(start.monsterParty ?? [])],
    monsterBox: [...(start.monsterBox ?? [])],
    actorSkillIds: {},
    actorSkillPp: {},
    actorExperience: initialActorExperience(project),
    actorLevels: initialActorLevels(project),
    actorVitals: initialActorVitals(project),
    eventLocations: {},
    erasedEventIds: [],
    removedEventIds: {},
    spawnedEvents: {},
    camera: { mode: "follow", target: { kind: "player" } },
    lighting: normalizeLightingState(project.maps[project.startMapId]?.defaultLighting),
    npcTravelStates: {},
    npcActivities: {},
    npcScheduleStates: {},
    lifeSkills: {},
    followers: [],
    followerTrail: [],
    actorEquipment: initialActorEquipment(project),
    actorRows: initialActorRows(project),
    actorNames: {},
    actorCharacterResourceIds: {},
    classOverrides: {},
    actorParamBonuses: {},
    actorStateIds: {},
    factionStanceOverrides: {},
    currentMapId: project.startMapId,
    x: project.startPos.x,
    y: project.startPos.y,
    mapOverrides: {},
    farmPlots: {},
    // 저작된 설치물(광산의 돌 등)을 새 세션에 놓는다. 캐면 세션에서 사라지므로
    // 프로젝트 쪽 원본을 공유하면 두 번째 세션에서 이미 캐진 상태로 시작한다 — 반드시 복제한다.
    placeables: structuredClone(start.placeables ?? {}),
    farmPlotsAdvancedThrough: gameTime && { day: gameTime.day, season: gameTime.season, year: gameTime.year },
    friendship: {},
    relationships: {},
    dailyGifts: {},
    dailyTalks: {},
    flags: { ...project.flags },
    audio: {},
    pictures: {},
    messageWindowSettings: { ...DEFAULT_MESSAGE_WINDOW_SETTINGS },
    playTimeSeconds: 0,
    rng: createRngState(seed),
    gameTime,
    ...(() => {
      const difficultyId = initialDifficultyId(project.system);
      return difficultyId ? { difficultyId } : {};
    })(),
  };
  const weather = applyDailyWeatherForDate(project, session, gameTime);
  if (weather) {
    ensureM2Runtime(session).screen.weather = weatherToRuntimeString(weather);
  }
  session.farmAnimals = reconcileLinkedAnimalHousing(project, session, session.farmAnimals);
  return session;
}

function initialSpatialPlacementRecord<T extends FarmBuildingPlacement | HomeDecorationPlacement>(
  placements: readonly T[] | undefined,
): Record<string, T> | undefined {
  if (placements === undefined) return undefined;
  return Object.fromEntries(
    placements.map((placement) => [placement.instanceId, structuredClone(placement)]),
  );
}

export function reseedSessionRng(session: PlaySessionLike, seed?: number): void {
  session.rng = createRngState(seed);
}

export function nextSessionRandom(session: PlaySessionLike, stream: RngStreamName): number {
  session.rng ??= createRngState();
  return nextRngFloat(session.rng, stream);
}

function initialActorExperience(project: Project): Record<string, number> {
  const experience: Record<string, number> = {};
  for (const actorId of startStateOf(project).partyActorIds) {
    experience[actorId] = actorExperienceFloor(project, actorId, actorInitialLevel(project, actorId));
  }
  return experience;
}

function actorInitialLevel(project: Project, actorId: string): number {
  return project.database.actors.find((actor) => actor.id === actorId)?.initialLevel ?? 1;
}


function initialActorLevels(project: Project): Record<string, number> {
  const levels: Record<string, number> = {};
  for (const actor of project.database.actors) {
    levels[actor.id] = actor.initialLevel;
  }
  return levels;
}

function initialActorEquipment(project: Project): Record<string, ActorInitialEquipment> {
  const equipment: Record<string, ActorInitialEquipment> = {};
  for (const actor of project.database.actors) {
    equipment[actor.id] = { ...actor.initialEquipment };
  }
  return equipment;
}

function initialActorRows(project: Project): Record<string, ActorRowPosition> {
  const rows: Record<string, ActorRowPosition> = {};
  for (const actorId of startStateOf(project).partyActorIds) {
    rows[actorId] = "front";
  }
  return rows;
}

// 스위치 조회(없으면 false).
export function getSwitch(session: PlaySessionLike, switchId: string): boolean {
  return session.switches[switchId] ?? false;
}
export function setSwitch(session: PlaySessionLike, switchId: string, value: boolean): void {
  session.switches[switchId] = value;
}

// 변수 조회(없으면 0).
export function getVariable(session: PlaySessionLike, variableId: string): number {
  return session.variables[variableId] ?? 0;
}
export const VARIABLE_MIN = -9_999_999;
export const VARIABLE_MAX = 9_999_999;

export function clampVariableValue(value: number): number {
  if (!Number.isFinite(value)) return 0;
  const truncated = Math.trunc(value);
  return Math.max(VARIABLE_MIN, Math.min(VARIABLE_MAX, truncated));
}

export function setVariable(
  session: PlaySessionLike,
  variableId: string,
  op: "=" | "+=" | "-=" | "*=" | "/=",
  value: number
): void {
  const cur = session.variables[variableId] ?? 0;
  switch (op) {
    case "=": session.variables[variableId] = clampVariableValue(value); break;
    case "+=": session.variables[variableId] = clampVariableValue(cur + value); break;
    case "-=": session.variables[variableId] = clampVariableValue(cur - value); break;
    case "*=": session.variables[variableId] = clampVariableValue(cur * value); break;
    case "/=": {
      if (value === 0) {
        console.warn(`[session] 변수 '${variableId}' 0으로 나누기 무시됨`);
        break;
      }
      session.variables[variableId] = clampVariableValue(Math.trunc(cur / value));
      break;
    }
  }
}

// 타이머.
export function setTimer(session: PlaySessionLike, id: string, seconds: number): void {
  session.timers[id] = seconds;
}
export function getTimer(session: PlaySessionLike, id: string): number {
  return session.timers[id] ?? 0;
}

export function changeGold(session: PlaySessionLike, op: "=" | "+=" | "-=", amount: number): void {
  const next = applyAmount(session.gold, op, amount);
  session.gold = Math.min(GOLD_MAX, Math.max(0, next));
}

export function changeItem(
  session: PlaySessionLike,
  itemId: string,
  op: "=" | "+=" | "-=",
  amount: number
): boolean {
  return changeItemsAtomically(session, [{ itemId, op, amount }]);
}

/** Validates a batch against one evolving inventory and commits it once. */
export function changeItemsAtomically(
  session: PlaySessionLike,
  operations: readonly ItemQuantityOperation[],
): boolean {
  if (operations.length === 0) return true;
  const nextCounts = new Map<string, number>();
  const actions: ItemTransitionAction[] = [];
  for (const operation of operations) {
    const current = nextCounts.get(operation.itemId)
      ?? (Object.hasOwn(session.inventory, operation.itemId) ? session.inventory[operation.itemId] : 0);
    const next = resolveItemQuantity(current, operation.op, operation.amount);
    if (next === undefined) return false;
    nextCounts.set(operation.itemId, next);
    actions.push(operation.op === "+="
      ? { kind: "grant", itemId: operation.itemId, amount: operation.amount }
      : operation.op === "-="
        ? { kind: "remove", itemId: operation.itemId, amount: current - next }
        : { kind: "assign", itemId: operation.itemId, count: next });
  }
  const discoveredItemIds = session.collections
    ? [...nextCounts].filter(([itemId, next]) => next > (session.inventory[itemId] ?? 0)).map(([itemId]) => itemId)
    : [];
  if (session.collections && discoveredItemIds.some((itemId) => validProgress(session.collections?.[itemId]) === undefined)) return false;
  const transitioned = transitionItemStates(session, [], actions);
  session.inventory = transitioned.inventory;
  session.itemUseCharges = transitioned.itemUseCharges;
  if (session.collections) {
    for (const itemId of discoveredItemIds) markDiscovered(session as PlaySession, itemId);
  }
  return true;
}

export function changeParty(
  session: PlaySessionLike,
  actorId: string,
  action: "add" | "remove" | "lead",
  project?: Project
): void {
  if (action === "lead") {
    // 선두 교대(크로노 트리거식): 파티에 있는 배우를 맨 앞으로. 파티에 없으면 합류시키며 앞에 세운다.
    if (typeof actorId !== "string" || !actorId.trim()
      || (project && !project.database.actors.some((actor) => actor.id === actorId))) {
      console.warn(`[changeParty] 배우가 아닌 값이라 선두 교대를 건너뜁니다: ${JSON.stringify(actorId)}`);
      return;
    }
    session.partyActorIds = [actorId, ...session.partyActorIds.filter((id) => id !== actorId)];
    if (project) syncActorVitals(project, session.actorVitals, actorId);
    return;
  }
  if (action === "add") {
    // 배우가 아닌 값(빈 actorId·몬스터 speciesId)을 넣으면 파티에 null 이 남아 다음 전투가
    // 「Missing actor」로 멈춘다(2026-09-24 등대지기 3차). 합류를 건너뛰고 알린다.
    if (typeof actorId !== "string" || !actorId.trim()
      || (project && !project.database.actors.some((actor) => actor.id === actorId))) {
      console.warn(`[changeParty] 배우가 아닌 값이라 합류를 건너뜁니다: ${JSON.stringify(actorId)}`);
      return;
    }
    if (!session.partyActorIds.includes(actorId)) session.partyActorIds.push(actorId);
    if (project) {
      syncActorVitals(project, session.actorVitals, actorId);
      session.actorLevels ??= {};
      session.actorLevels[actorId] ??= actorInitialLevel(project, actorId);
      floorActorExperience(project, session, actorId);
    }
    return;
  }
  // 정본이 아닌 값(예: 옛 op:"+=")을 「제외」로 읽으면 합류하라는 명령이 동료를 빼 버린다.
  if (action !== "remove") return;
  session.partyActorIds = session.partyActorIds.filter((id) => id !== actorId);
}

export function learnSkill(session: PlaySessionLike, actorId: ActorId, skillId: SkillId): void {
  changeActorSkill(session, actorId, skillId, "learn");
}

export function changeActorSkill(
  session: PlaySessionLike,
  actorId: ActorId | undefined,
  skillId: SkillId,
  action: "learn" | "forget" = "learn",
): void {
  session.actorSkillIds ??= {};
  const targets = !actorId || actorId === "party" || actorId === "all"
    ? (session.partyActorIds ?? [])
    : [actorId];
  for (const id of targets) {
    const learned = session.actorSkillIds[id] ?? [];
    const forgotten = session.actorForgottenSkillIds?.[id] ?? [];
    if (action === "forget") {
      session.actorSkillIds[id] = learned.filter((entry) => entry !== skillId);
      // 직업·배우 레벨이 주는 스킬은 세션 목록에 없어도 계속 생긴다 — 잊은 목록에 남겨 그것까지 지운다.
      session.actorForgottenSkillIds ??= {};
      if (!forgotten.includes(skillId)) session.actorForgottenSkillIds[id] = [...forgotten, skillId];
      continue;
    }
    if (forgotten.includes(skillId) && session.actorForgottenSkillIds) session.actorForgottenSkillIds[id] = forgotten.filter((entry) => entry !== skillId);
    if (!learned.includes(skillId)) session.actorSkillIds[id] = [...learned, skillId];
  }
}

/**
 * Resolve friendship map key.
 * Prefer {@link resolveSocialKey} with a host event for self (empty npcKey) paths.
 * Bare `eventId` is no longer a social fallback.
 */
export function friendshipKey(
  npcKey: string | undefined,
  host?: SocialHost | string | null
): string | undefined {
  const explicit = npcKey?.trim();
  if (explicit) return explicit;
  if (!host) return undefined;
  if (typeof host === "string") {
    // String-only call sites cannot invent characterId — fail closed for self.
    return undefined;
  }
  return resolveSocialKey(host) ?? undefined;
}

/** 호감 조건·엔딩 문턱의 「가장 가까운 사람」 키 — 인물을 아직 모르는 뼈대 엔딩이 누적 호감으로 갈릴 때 쓴다. */
export const ANY_FRIENDSHIP_KEY = "*";

/** friendship 표에서 키의 값. 「*」 는 기록된 모든 사람 중 가장 높은 값(아무도 없으면 0). */
export function friendshipValueOf(friendship: Readonly<Record<string, number>> | undefined, key: string): number {
  if (key === ANY_FRIENDSHIP_KEY) {
    let best = 0;
    for (const value of Object.values(friendship ?? {})) if (Number.isFinite(value) && value > best) best = value;
    return clampFriendship(best);
  }
  return clampFriendship(friendship?.[key] ?? 0);
}

export function getFriendship(
  session: PlaySessionLike,
  npcKey: string | undefined,
  host?: SocialHost | string | null
): number {
  const key = friendshipKey(npcKey, host);
  if (!key) return 0;
  return friendshipValueOf(session.friendship, key);
}

export function changeFriendship(
  session: PlaySessionLike,
  npcKey: string | undefined,
  delta: number,
  host?: SocialHost | string | null
): number {
  const key = friendshipKey(npcKey, host);
  if (!key || key === ANY_FRIENDSHIP_KEY) return 0;
  session.friendship ??= {};
  const next = clampFriendship((session.friendship[key] ?? 0) + Math.trunc(Number.isFinite(delta) ? delta : 0));
  session.friendship[key] = next;
  return next;
}

export function clampFriendship(value: number): number {
  if (!Number.isFinite(value)) return FRIENDSHIP_MIN;
  return Math.max(FRIENDSHIP_MIN, Math.min(FRIENDSHIP_MAX, Math.trunc(value)));
}

export function giftDayKey(time: GameTime | undefined): string {
  if (!time) return "no-time";
  return `${time.year}:${time.season}:${time.day}`;
}

function applyAmount(current: number, op: "=" | "+=" | "-=", amount: number): number {
  switch (op) {
    case "=":
      return amount;
    case "+=":
      return current + amount;
    case "-=":
      return current - amount;
  }
}

// 맵 타일 오버라이드(changeTile 런타임 반영). lower=1층, upper=3층, lower2=2층, upper2=4층(2·4층은 쓰일 때만 생긴다).
export type MapOverrideLayer = "lower" | "upper" | "lower2" | "upper2";
export type MapTileOverrides = { lower: Record<number, number>; upper: Record<number, number>; lower2?: Record<number, number>; upper2?: Record<number, number> };

export function setMapTileOverride(
  session: PlaySession,
  mapId: MapId,
  layer: MapOverrideLayer,
  index: number,
  tile: number
): void {
  if (!session.mapOverrides[mapId]) {
    session.mapOverrides[mapId] = { lower: {}, upper: {} };
  }
  const overrides = session.mapOverrides[mapId];
  (overrides[layer] ??= {})[index] = tile;
}
export function getMapTile(
  session: PlaySession,
  mapId: MapId,
  layer: "lower" | "upper",
  map: { lowerTiles: number[]; upperTiles: number[] },
  index: number
): number {
  const ov = session.mapOverrides[mapId];
  if (ov && ov[layer] && index in ov[layer]) {
    return ov[layer][index];
  }
  return layer === "lower" ? map.lowerTiles[index] : map.upperTiles[index];
}

export function setAudioState(
  session: { audio: AudioCommandState },
  state: AudioTrackState & { readonly channel?: AudioChannel }
): void {
  const channel = state.channel ?? (state.loop ? "bgm" : "se");
  session.audio[channel] = {
    resourceId: state.resourceId,
    loop: state.loop,
    ...(state.volume === undefined ? {} : { volume: state.volume }),
    ...(state.fadeInMs === undefined ? {} : { fadeInMs: state.fadeInMs }),
  };
}

/** Omitted channel preserves the legacy stop-all behavior. */
export function clearAudioState(session: PlaySession, channel?: AudioChannel): void {
  if (channel === undefined) {
    session.audio = {};
    return;
  }
  session.audio[channel] = undefined;
}

export function showPictureState<T extends PictureState>(
  session: { pictures: Record<string, T> },
  picture: T,
): void {
  session.pictures[picture.pictureId] = picture;
  if ((picture.durationMs ?? 0) > 0) pendingPictureTransitions.add(picture);
}

export function takePendingPictureTransition(picture: PictureState): boolean {
  const pending = pendingPictureTransitions.has(picture);
  pendingPictureTransitions.delete(picture);
  return pending;
}

export function erasePictureState(session: PlaySession, pictureId: string): void {
  delete session.pictures[pictureId];
}

/**
 * 조건 평가에 세션만으로는 부족한 저작 데이터를 넣는 구멍.
 *
 * 왜 필요한가: `insideLocation` 은 `GameMap.locations` 의 기하를 읽어야 하는데 세션에는 그 사본이
 * 없다(사본을 만들면 저작 편집과 어긋난 stale 사각형이 세이브에 굳는다). 그래서 호출측이
 * **지금 프로젝트의 맵**을 넘긴다. 넘기지 않으면 그 조건은 해석 불가로 **거짓**이 되고
 * `projectLint` 가 별도로 고아/미배선 참조를 알린다 — 조용히 참으로 통과시키지 않는다.
 */
export type ConditionEvalContext = {
  /** 세션의 현재 맵. 로케이션 기하의 유일한 출처다. */
  readonly map?: { readonly locations?: readonly { readonly id: string; readonly x: number; readonly y: number; readonly w: number; readonly h: number }[] };
  /** 이 이벤트의 런타임 위치·방향(방향 조건용). 생략하면 session.eventLocations 에서 찾는다. */
  readonly host?: ActorQueryHost;
  /** 요일 계산용 달력(프로젝트 시스템에서). 생략 = 계절 28일·1년 1일 월요일. */
  readonly calendar?: ActorQueryOptions;
  /** 파티가 아는 스킬 집합(partyKnowsSkill). 프로젝트를 아는 호출측이 partyKnownSkillIds 로 만든다. */
  readonly partySkillIds?: () => ReadonlySet<string>;
  /** 캠페인 배지 스위치 id(badgeCount). 프로젝트를 아는 호출측이 badgeContext 로 만든다. */
  readonly badgeSwitchIds?: () => readonly string[];
  /** 걷는 NPC 의 실시간 칸(eventSeesPlayer). 호출측이 장면 eventPositions 로 만든다. 생략 = session.eventLocations. */
  readonly eventPosition?: ActorQueryOptions["eventPosition"];
  /** 시선을 막는 칸(eventSeesPlayer). 호출측이 sightBlockers.cachedSightBlocker 로 만든다. */
  readonly blocksSight?: ActorQueryOptions["blocksSight"];
  /** 현재 맵의 이벤트(eventSeesPlayer watchers·doorsBlock). */
  readonly mapEvents?: ActorQueryOptions["mapEvents"];
};

/** insideLocation 의 주체: eventId 가 있으면 그 이벤트(실시간 칸 → 같은 맵 eventLocations), 없으면 주인공. */
function insideLocationSubject(
  session: PlaySessionLike,
  eventId: string | undefined,
  live: ConditionEvalContext["eventPosition"],
): { x: number; y: number } | undefined {
  if (!eventId) return { x: session.x, y: session.y };
  const point = live?.(eventId);
  if (point) return point;
  const loc = session.eventLocations?.[eventId];
  return loc && loc.mapId === session.currentMapId ? loc : undefined;
}

// 조건(Condition) 평가. condition이 없으면 항상 참.
// host: 셀프 스위치/활동은 event id, 호감도 self 는 characterId 필요 (SocialHost 권장).
export function evalCondition(
  session: PlaySessionLike,
  condition: Condition | undefined,
  host?: SocialHost | string,
  context?: ConditionEvalContext
): boolean {
  if (!condition) return true;
  const eventId = hostEventId(host);
  switch (condition.kind) {
    case "switch":
      return getSwitch(session, condition.switchId) === condition.value;
    case "variable": {
      const v = getVariable(session, condition.variableId);
      return compareVariableValue(v, condition.op, condition.value);
    }
    case "selfSwitch": {
      // 이 이벤트의 셀프 스위치 상태. eventId 미전달 시 항상 false.
      const selfSwitches = session.selfSwitches ?? {};
      const own = eventId ? selfSwitches[eventId] : undefined;
      return (own?.[condition.key] ?? false) === condition.value;
    }
    case "monsterSpecies":
      return ownsMonsterSpecies(session, condition.speciesId) === condition.present;
    case "actor":
      return session.partyActorIds.includes(condition.actorId) === condition.present;
    case "item":
      return ((session.inventory[condition.itemId] ?? 0) > 0) === condition.present;
    case "gold":
      return compareVariableValue(session.gold, condition.op, condition.amount);
    case "timer": {
      const remaining = session.timers[condition.timerId] ?? 0;
      return compareVariableValue(remaining, condition.op ?? "<=", condition.seconds);
    }
    case "timePhase":
      return conditionMatchesTimePhase(session.gameTime, condition.phase);
    case "season":
      return conditionMatchesSeason(session.gameTime, condition.season);
    case "npcActivity":
      return eventId ? session.npcActivities?.[eventId] === condition.activity : false;
    case "insideLocation": {
      const location = context?.map?.locations?.find((entry) => entry.id === condition.locationId);
      // 해석 불가(맵 미전달·삭제된 로케이션)는 거짓이다. inside=false 라도 참이 되지 않는다 —
      // 없는 장소의 "밖"을 참으로 만들면 삭제 사고가 이벤트 폭주로 번진다.
      if (!location) return false;
      const subject = insideLocationSubject(session, condition.eventId, context?.eventPosition);
      if (!subject) return false;
      const inside =
        subject.x >= location.x &&
        subject.y >= location.y &&
        subject.x < location.x + Math.max(0, location.w) &&
        subject.y < location.y + Math.max(0, location.h);
      return inside === condition.inside;
    }
    case "friendshipAtLeast":
      return getFriendship(session, condition.npcKey, hostSocial(host)) >= clampFriendship(condition.value);
    case "relationshipAtLeast":
      return evalRelationshipCondition(session, condition, friendshipKey(condition.npcKey, hostSocial(host)) ?? null);
    case "battleResult":
      return session.battleResult === condition.result;
    case "actorStat":
    case "actorState":
    case "partyLeader":
    case "partyKnowsSkill":
    case "badgeCount":
    case "partySize":
    case "facing":
    case "relativeFacing":
    case "hiding":
    case "pursuitActive":
    case "eventSeesPlayer":
    case "clearCount":
    case "endingSeen":
    case "newGamePlus":
    case "weekday":
    case "stringVariable":
      return evalActorQueryCondition(session, condition, { eventId, ...context?.host }, { ...context?.calendar, ...(context?.partySkillIds ? { partySkillIds: context.partySkillIds } : {}), ...(context?.badgeSwitchIds ? { badgeSwitchIds: context.badgeSwitchIds } : {}), ...(context?.eventPosition ? { eventPosition: context.eventPosition } : {}), ...(context?.blocksSight ? { blocksSight: context.blocksSight } : {}), ...(context?.mapEvents ? { mapEvents: context.mapEvents } : {}), ambient: () => session.lighting?.ambient, locations: () => context?.map?.locations });
    case "run":
      return evalRoguelikeRunCondition(session, condition);
    case "difficulty":
      return session.difficultyId !== undefined && session.difficultyId === condition.difficultyId;
    case "itemUsed":
      return session.itemUsedId !== undefined && session.itemUsedId === condition.itemId;
    case "all":
      return condition.conditions.every((child) => evalCondition(session, child, host, context));
    case "any":
      return condition.conditions.some((child) => evalCondition(session, child, host, context));
    case "not":
      return !evalCondition(session, condition.condition, host, context);
  }
}

function hostEventId(host?: SocialHost | string): string | undefined {
  if (!host) return undefined;
  return typeof host === "string" ? host : host.id;
}

function hostSocial(host?: SocialHost | string): SocialHost | undefined {
  if (!host) return undefined;
  if (typeof host === "string") return { id: host };
  return host;
}
