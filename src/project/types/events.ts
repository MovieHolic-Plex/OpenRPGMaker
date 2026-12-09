import type { BlendModeName } from "@/project/blendMode";
import type { EasingName } from "@/project/easing";
import type {
  ActorId,
  AssetRef,
  BattleAnimationId,
  CharacterFootprint,
  Dir,
  EquipmentId,
  FlagName,
  ItemId,
  MapId,
  MonsterInstanceId,
  MonsterSpeciesId,
  SkillId,
  TroopId,
} from "./base";
import type { Season, TimePhase } from "../gameTime";
import type { FieldSpawnDef } from "./project";
import type { RoguelikeRunCondition } from "../roguelikeRun";
import type { RelationshipCondition, RelationshipState } from "../relationshipState";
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
  StringVariableOp,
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
import type { PixelFxSpec } from "./database";


/**
 * 오디오 명령이 겨누는 채널. `project/session` 의 `AudioChannel` 과 같은 집합이며
 * 그쪽이 이 타입을 재수출한다(선언은 여기 하나뿐).
 */
export type AudioCommandChannel = "bgm" | "bgs" | "me" | "se";

export type Trigger =
  | { kind: "action" }
  | { kind: "touch" }
  | { kind: "playerTouch" }
  | { kind: "eventTouch" }
  | { kind: "auto" }
  | { kind: "parallel" }
  /**
   * 주인공이 같은 맵의 명명 로케이션에 **들어오거나 나갈 때** 한 번 실행한다.
   * 사각형을 여기 복사하지 않는다 — `GameMap.locations` 의 기하를 가리키므로 구역을 옮기면
   * 발동 범위도 따라온다(`insideLocation` 조건과 같은 규칙, 같은 해석자).
   * 판정은 `project/locationTransitions.ts` 하나가 갖고, 세션의 점유 기록
   * (`PlaySession.occupiedLocationIds`) 이 «직전에 안에 있었나» 를 세이브 너머로 기억한다.
   */
  | { kind: "locationTransition"; locationId: string; transition: "enter" | "leave" };

/**
 * 매개변수가 없는 트리거 종류. `{ kind }` 만으로 트리거를 지을 수 있는 곳
 * (콘텐자 마만로 생산기, 허스트 콜러서, 트리거 마묵이 보)은 이 집합을 쓴다 —
 * `locationTransition` 은 로케이션 ID 와 방향이 있어야 성립하므로 그 생산기로 만들 수 없다.
 */
export type SimpleTriggerKind = Exclude<Trigger, { kind: "locationTransition" }>["kind"];

export type StorageChestTemplate = "farm" | "warehouse" | "vault";
export type StorageChestLayout = "center" | "bottom" | "wide";

export type SelfSwitchKey = "A" | "B" | "C" | "D";

// 조건 분기(fork)에서 사용하는 조건. 페이지 출현 조건(EventPageCondition)의 상위 집합.
// all/any/not 은 복합 조건 그룹(모던 확장). 리프 조건은 RM 계열 + 호감/시간 등.
export type Condition =
  | { kind: "switch"; switchId: string; value: boolean }
  | {
      kind: "variable";
      variableId: string;
      op: "==" | ">=" | "<=" | ">" | "<" | "!=";
      value: number;
    }
  | { kind: "selfSwitch"; key: SelfSwitchKey; value: boolean }
  | { kind: "actor"; actorId: ActorId; present: boolean }
  | { kind: "monsterSpecies"; speciesId: MonsterSpeciesId; present: boolean }
  | { kind: "item"; itemId: ItemId; present: boolean }
  | { kind: "gold"; op: ">=" | "<=" | ">" | "<" | "==" | "!="; amount: number }
  /** 남은 시간 비교 — op 를 빼면 «남은 시간 ≤ seconds»(예전 동작). */
  | { kind: "timer"; timerId: "timer1" | "timer2"; seconds: number; op?: ">=" | "<=" | ">" | "<" | "==" | "!=" }
  | { kind: "timePhase"; phase: TimePhase }
  | { kind: "season"; season: Season }
  | { kind: "npcActivity"; activity: string }
  /**
   * 주인공이 같은 맵의 명명 로케이션 안(또는 밖)에 있는가.
   * `inside: true` = 안에 있을 때 참, `false` = 밖에 있을 때 참.
   * 로케이션 기하는 `GameMap.locations` 가 소유하므로 좌표를 여기에 복사하지 않는다 —
   * 로케이션을 옮기거나 넓히면 이 조건도 함께 따라온다.
   * 평가에는 로케이션 해석자가 필요하다(`evalCondition` 의 `context.locations`).
   * eventId 를 주면 주인공 대신 그 이벤트(걷는 NPC 는 실시간 칸)가 로케이션 안에 있는지 본다 —
   * 「집주인이 지금 어느 방에 있나」로 기척 대사를 고를 때. 위치를 모르는 이벤트는 거짓.
   */
  | { kind: "insideLocation"; locationId: string; inside: boolean; eventId?: string }
  | { kind: "friendshipAtLeast"; npcKey?: string; value: number }
  | RelationshipCondition
  | { kind: "battleResult"; result: "victory" | "defeat" | "escape" }
  | ActorQueryCondition
  | RoguelikeRunCondition
  /** 현재 난이도(system.difficulties 의 id)가 이것일 때 참. 난이도 목록이 없는 프로젝트에서는 항상 거짓. */
  | { kind: "difficulty"; difficultyId: string }
  /**
   * 메뉴에서 아이템을 «바라보는 이벤트에 사용»해 이 페이지가 발동됐고 그 아이템이 itemId 일 때 참.
   * 평소 조사·접촉 발동에서는 거짓이다 — 아이템 사용 전용 페이지를 만든다.
   */
  | { kind: "itemUsed"; itemId: ItemId }
  | { kind: "all"; conditions: Condition[] }
  | { kind: "any"; conditions: Condition[] }
  | { kind: "not"; condition: Condition };

export type EventPageCondition = Condition;

/** 비교 연산자(조건 공통). */
export type ConditionCompareOp = "==" | ">=" | "<=" | ">" | "<" | "!=";

/**
 * 명작 공백 G1(2026-09-27): 이벤트가 액터·파티·시점·회차·요일·문자열을 직접 읽는 조건.
 * `actorId: "leader"` 는 파티 선두다. 해석할 수 없는 대상(파티에 없는 배우·빈 파티)은 거짓.
 */
export type ActorQueryCondition =
  | { kind: "actorStat"; actorId: ActorId | "leader"; stat: "level" | "hp" | "mp" | "hpPercent" | "mpPercent"; op: ConditionCompareOp; value: number }
  | { kind: "actorState"; actorId: ActorId | "leader" | "anyone"; stateId: string; present: boolean }
  | { kind: "partyLeader"; actorId: ActorId }
  /**
   * 파티(배우 + 몬스터 파티)의 누군가가 이 스킬을 아는가(필드 스킬 게이트 — 바위깨기·나무베기·서핑·플래시).
   * present 생략 = true. 아는 기술은 배우의 배운/직업/성장/장비 부여 스킬과 몬스터 파티 인스턴스의 기술이다.
   * 해석 못 하면(스킬 id 가 비었음) 거짓.
   */
  | { kind: "partyKnowsSkill"; skillId: string; present?: boolean }
  | { kind: "partySize"; op: ConditionCompareOp; value: number }
  /**
   * 획득한 배지 수 비교(몬스터 캠페인 「배지 N개 이상」 게이트). 캠페인 정의 badges[].switchId 가 켜진 개수를 센다
   * (정의가 없으면 mx_badge_N 규약 스위치). 해석할 배지가 없으면 0 으로 본다. 선택 조건이라 기존 프로젝트는 불변.
   */
  | { kind: "badgeCount"; op: ConditionCompareOp; value: number }
  /** subject=player: 주인공이 dir 을 본다. subject=event: 이 이벤트가 dir 을 본다. */
  | { kind: "facing"; subject: "player" | "event"; dir: Dir }
  /**
   * 주인공과 이 이벤트의 상대 자세.
   * playerBehindEvent = 주인공이 이벤트 등 뒤에 있다(몰래 다가가기),
   * eventBehindPlayer = 이벤트가 주인공 등 뒤에 있다,
   * playerFacingEvent = 주인공이 이 이벤트 쪽을 보고 있다(안 볼 때만 움직이는 조각상은 not 으로 감싼다).
   */
  | { kind: "relativeFacing"; relation: "playerBehindEvent" | "eventBehindPlayer" | "playerFacingEvent" }
  | { kind: "hiding"; value: boolean }
  /** 추격자 추격 중 여부. eventId 생략 = 누구든. */
  | { kind: "pursuitActive"; eventId?: string; value: boolean }
  /**
   * 이 이벤트(eventId)가 지금 주인공을 볼 수 있는가(집주인이 도둑을 본다·경비가 침입자를 본다).
   * range = 칸 수(체비셰프, 기본 5), sameRoom = 이 맵의 명명 로케이션 중 같은 방일 때만(기본 켜짐 — 방 경계가 벽),
   * requireFacing = 이벤트가 바라보는 정면 90° 안일 때만(기본 켜짐; 끄면 「가까이 있다」 소리 판정에 쓴다).
   * value=false 면 「못 본다」. 위치를 모르는 이벤트는 못 본다. 벽(시선 광선)은 늘 막는다 — 다른 방·벽 너머는 못 본다.
   * hearRange = 소리로 알아차리는 거리(칸; 벽 하나당 +3). 상자 부수기처럼 시끄러운 행동에만. 생략·0 = 듣지 않는다.
   * 아래 세 칸은 모두 선택이고, 생략하면 위 동작 그대로다.
   * watchers = eventId 대신 «이 맵에서 조건에 맞는 누구든»(eventId 가 비었을 때만 쓴다). characterId = 이벤트 characterId,
   *   name = 이벤트 이름에 이 낱말이 들어 있음(예: «경비»), locationId = 그 명명 로케이션 안에 선 이벤트. 주어진 것을 모두 만족해야 한다.
   *   보는 쪽(value 생략·true) = 하나라도 보면 참, 못 보는 쪽(value:false) = 아무도 못 볼 때 참.
   * doorsBlock = 켜면 문 이벤트(장소 이동·맵 이벤트 호출을 가진 이벤트)가 선 칸도 시선을 막는다(닫힌 문). 생략 = 문은 막지 않는다.
   * darkness = 밤(night)·어두운 조명(dark, 조명 어둠이 darkAmbient 기본 0.6 이상)일 때 시야 거리. 듣기는 줄지 않는다.
   */
  | {
      kind: "eventSeesPlayer"; eventId: string; range?: number; sameRoom?: boolean; requireFacing?: boolean; hearRange?: number; value?: boolean;
      watchers?: EventSightWatchers; doorsBlock?: boolean; darkness?: { night?: number; dark?: number; darkAmbient?: number };
    }
  /** 이 기기에서 엔딩을 본 횟수(서로 다른 엔딩 수가 아니라 클리어 횟수). */
  | { kind: "clearCount"; op: ConditionCompareOp; value: number }
  | { kind: "endingSeen"; endingId: string; value: boolean }
  | { kind: "newGamePlus"; value: boolean }
  /** 게임 달력 요일. 0=일 … 6=토. 시계가 없으면 거짓. */
  | { kind: "weekday"; weekdays: number[] }
  | { kind: "stringVariable"; stringVariableId: string; op: "==" | "!=" | "contains" | "empty"; value: string };

/** 시선 조건의 «누가 보나» 고르기 — 주어진 칸을 모두 만족하는 이 맵의 이벤트. */
export interface EventSightWatchers {
  characterId?: string;
  name?: string;
  locationId?: string;
}

export interface ConditionV1 {
  kind: "flag";
  flag: FlagName;
  value: boolean;
}

export interface MoveRoute {
  moves: MoveCommand[];
  repeat: boolean;
  // 완료까지 인터프리터를 블로킹할지(기본 false: fire-and-forget).
  wait?: boolean;
  // 이동 불가 시 경로를 건너뛸지.
  skippable?: boolean;
}

export type MoveCommand =
  | { kind: "move"; dir: Dir }
  | { kind: "moveDiagonal"; horizontal: "left" | "right"; vertical: "up" | "down" }
  | { kind: "moveRandom" }
  | { kind: "moveTowardPlayer" }
  | { kind: "moveAwayFromPlayer" }
  | { kind: "stepForward" }
  /** 포물선 점프. dx/dy 가 0 이면 바라보는 방향으로 2 칸. heightPx 는 최고점(기본 12px). */
  | { kind: "jump"; dx: number; dy: number; heightPx?: number; durationMs?: number; se?: string }
  /** 화면 위에서 떨어지는 등장(보스 강림). 타일 이동 없이 heightPx 에서 접지까지 낙하한다. */
  | { kind: "dropIn"; heightPx?: number; durationMs?: number; se?: string; impact?: boolean }
  | { kind: "land" }
  | { kind: "turn"; dir: Dir }
  | { kind: "turnRelative"; turn: "right90" | "left90" | "turn180" | "leftOrRight90" }
  | { kind: "turnRandom" }
  | { kind: "turnTowardPlayer" }
  | { kind: "turnAwayFromPlayer" }
  /**
   * 대상 곁의 빈 칸까지 길을 찾아 걸어간 뒤 대상을 본다(인물 연출 기본기 — 걸음을 손으로 늘어놓지 않는다).
   * target: "@player"(주인공)·이벤트 id·"" 또는 생략이면 x,y 칸. distance: 말 거리(칸, 기본 1 = 바로 옆).
   * 다른 인물·지형을 피하고, 대상과 같은 줄(위·아래·왼쪽·오른쪽)에 서는 칸을 먼저 고른다. 걷는 속도는 그 인물의 보통 속도다.
   */
  | { kind: "approach"; target?: string; x?: number; y?: number; distance?: number }
  /** 대상(주인공 "@player"·이벤트 id·x,y 칸) 쪽으로 돈다. */
  | { kind: "turnToward"; target?: string; x?: number; y?: number }
  /**
   * 문·출구로 나간다: 문 칸까지 길을 찾아 걸어가 문 여는 소리(문 이벤트에 그림이 있으면 여는 프레임) → 문 칸 «위로» 한 걸음
   * → 사라짐 → 문 닫는 소리. 한 칸 앞에서 사라지지 않는다(2026-10-22 짐꾼). target: 문(이동) 이벤트 id, 또는 x,y 칸,
   * 둘 다 없으면 가장 가까운 문·이동 이벤트. 사라진 뒤 인물은 투명·통과 상태로 문 칸에 남는다 — 이어서 지우기(Erase)나 «떠남» 스위치.
   * se/closeSe: 소리 리소스 id(""= 소리 없음). 문 이벤트·문 그림 칸이면 기본 문 소리, 맵 가장자리면 소리 없음.
   */
  | { kind: "exitVia"; target?: string; x?: number; y?: number; se?: string; closeSe?: string }
  /**
   * 문·출구로 들어온다: 문 칸으로 옮겨(보이지 않게) 문 여는 소리 → 나타남 → 문 밖(방 안)으로 한 걸음 → 문 닫는 소리.
   * dir: 들어오는 걸음 방향(생략 시 문 칸에서 걸을 수 있는 쪽, 아래 우선). target·x,y·se·closeSe 는 exitVia 와 같다.
   */
  | { kind: "enterVia"; target?: string; x?: number; y?: number; dir?: Dir; se?: string; closeSe?: string }
  /** exitVia·enterVia 가 펼치는 단계: 문 소리와 문 이벤트 프레임(direction 0~3 = 아래·왼쪽·오른쪽·위 = 닫힘→열림). ms 만큼 쉰다. */
  | { kind: "doorCue"; target?: string; frame?: number; se?: string; ms?: number }
  /** exitVia·enterVia 가 펼치는 단계: 이 칸으로 순간 이동(enterVia 의 등장 칸). */
  | { kind: "placeAt"; x: number; y: number }
  | { kind: "setDirectionFix"; enabled: boolean }
  | { kind: "setThrough"; enabled: boolean }
  | { kind: "setAnimation"; enabled: boolean }
  | { kind: "changeOpacity"; delta: number }
  | { kind: "setSwitch"; switchId: string; value: boolean }
  | { kind: "changeSpeed"; delta: number }
  | { kind: "changeFrequency"; delta: number }
  | { kind: "changeGraphic"; spriteId: string }
  | { kind: "npcTransfer"; mapId: MapId; x: number; y: number; direction?: Dir }
  | { kind: "playSe"; resourceId: string }
  | { kind: "wait" };

export type VariableOperand = number | { kind: "var"; id: string };
/** 스위치 조작 값. true/false 고정, toggle, 또는 변수(0=OFF / 비0=ON). */
export type SwitchValue =
  | boolean
  | "toggle"
  | { kind: "var"; id: string };
export type M2CommandValue = string | number | boolean;
export type M2CommandFields = Record<string, M2CommandValue>;
export type ShopType = "normal" | "buyOnly" | "sellOnly" | "repair" | "appraisal" | "pawn" | "blackMarket" | "consignment";
/** Runtime shop surface selected by the author in the event/database editor. */
export type ShopUiPreset = "collector" | "pixel" | "classic" | "tabs" | "grid" | "compare" | "split" | "cart" | "stock" | "story" | "baram";
export type ShopMessageType = "welcome" | "business" | "direct" | "festival" | "closingSale" | "vip";
export type ShopServiceKind = "repair" | "appraisal" | "pawn";
export type ShopRestockPolicy = "daily" | "weekly" | "onDemand";
export interface ShopLoyaltyTier { readonly id: string; readonly name: string; readonly minSpend: number; readonly discountRate: number; readonly perks?: readonly string[]; }
export interface ShopHaggleConfig {
  readonly patience?: number;
  readonly insultRatio?: number;
  readonly maxDiscount?: number;
  readonly skillId?: string;
}
export interface ShopEconomyConfig {
  readonly dynamicPricing?: boolean;
  readonly haggleEnabled?: boolean;
  readonly closingSaleEnabled?: boolean;
  readonly inflationFactor?: number;
  readonly tradeRouteMarkup?: Record<string, number>;
  readonly haggle?: ShopHaggleConfig;
  readonly shopkeeperEnabled?: boolean;
}
export interface ShopBuybackEntry { readonly itemId: string; readonly price: number; readonly expiresAtDayKey?: string; }
export interface ShopCartLine { readonly itemId: string; readonly qty: number; readonly unitPrice: number; }
export interface ShopConsignment { readonly id: string; readonly itemId: string; readonly askPrice: number; readonly consignorSwitchId?: string; readonly listedDayKey: string; }
export interface ShopDonationLedger { readonly totalDonated: number; readonly lastDonorSwitchId?: string; }
export type GiftPreferenceRank = "loved" | "liked" | "neutral" | "disliked";
export interface GiftPrefs {
  readonly loved?: readonly ItemId[];
  readonly liked?: readonly ItemId[];
  readonly disliked?: readonly ItemId[];
}
export interface GiftResponses {
  readonly loved?: string;
  readonly liked?: string;
  readonly neutral?: string;
  readonly disliked?: string;
  readonly alreadyGifted?: string;
  readonly noItems?: string;
}
export interface ShopStockEntry {
  readonly itemId: ItemId;
  readonly seasons?: readonly Season[];
  readonly priceOverride?: number;
  readonly displayTileId?: number;
  readonly priceBySeason?: Partial<Record<Season, number>>;
}
export interface SocialCalendar {
  /** Gift friendship Δ multiplies on this season+day when session.gameTime is set. */
  readonly birthday?: { readonly season: Season; readonly day: number };
}
export interface CharacterProfile {
  /** Optional UI label (status menu / future pickers). Not a social key. */
  readonly displayName?: string;
  /** 관계 메뉴의 한 줄 소개(연애 게임 ESC 「호감도」 행 아래). */
  readonly note?: string;
  /** Profile birthday used when event.socialCalendar.birthday is absent. */
  readonly birthday?: { readonly season: Season; readonly day: number };
  /** Default gift prefs; event.giftPrefs fully overrides when present. */
  readonly giftPrefs?: GiftPrefs;
  /** Default gift responses; event.giftResponses fully overrides when present. */
  readonly giftResponses?: GiftResponses;
  /** 이 인물이 말할 때의 대화창 스타일·이름색·목소리·빠르기·글꼴 (project/dialogueStyles.ts). */
  readonly dialogue?: import("@/project/dialogueStyles").SpeakerDialogueProfile;
}

/** Merchant-event shop price bridge. Applied via resolveSocialKey when bond >= minFriendship. */
export interface SocialShop {
  readonly minFriendship: number;
  /** Buy-price scale (e.g. 0.8 = 20% off). Sell prices are unchanged. */
  readonly priceMultiplier: number;
}

export type TransferDirection = "retain" | Dir;
export type TransferFade = "black" | "white" | "none";
// 전환 연출 종류. 기본 페이드 외에 모자이크(픽셀화)/블라인드 지원.
export type TransferTransition = "fade" | "mosaic" | "blinds";
export type ActorAmountOp = "=" | "+=" | "-=";
export type ActorEquipmentSlot = string;
export type MessageWindowFormat = "normal" | "transparent";
export type MessageWindowPosition = "top" | "center" | "bottom";
/**
 * 선택지 한 줄. `showWhen` 이 거짓이면 목록에서 빠지고, `enableWhen` 이 거짓이면 흐리게 보이며 고를 수 없다
 * (`disabledText` 가 그 이유 한 줄). 둘 다 없으면 예전과 같이 늘 보이고 고를 수 있다. project/choiceView.ts.
 */
export type ChanceBranch = {
  /** 편집기 이름. 실행에는 쓰이지 않는다. */
  label?: string;
  /** 상대 가중치. 0 이하는 뽑히지 않는다. */
  weight: number;
  then: Command[];
};

export type ChoiceOption = {
  text: string;
  branch: Command[];
  showWhen?: Condition;
  enableWhen?: Condition;
  disabledText?: string;
};
export type ChoiceCancelBehavior = "disallow" | "choice1" | "choice2" | "choice3" | "choice4" | "choice5" | "branch";
export type MessageWindowSettings = {
  readonly format: MessageWindowFormat;
  readonly position: MessageWindowPosition;
  readonly preventObscuringPlayer: boolean;
  readonly allowEventMovementDuringWait: boolean;
};
export type FaceGraphic = {
  /** 낱장 얼굴 리소스 id. 얼굴 한 칸 = 파일 한 장이라 칸 번호가 없다. */
  readonly resourceId: string;
  readonly presentation?: "face" | "bust" | "full";
  /** 전신 초상 장면 배율(%). 프로젝트 기본 크기에 곱한다. 생략 = 100. */
  readonly fullScale?: number;
  readonly position: "left" | "right";
  readonly flipHorizontally: boolean;
};

export type LightSourceAnchor =
  | { readonly x: number; readonly y: number }
  | { readonly eventId: string }
  | "player";

export type LightSource = {
  readonly id: string;
  readonly at: LightSourceAnchor;
  readonly radius: number;
  readonly intensity?: number;
  readonly color?: string;
  readonly flicker?: boolean;
  /**
   * 부채꼴 빛 — 이벤트(at.eventId)가 바라보는 쪽으로만 degrees 만큼 퍼진다(경비 등불 시야). 이벤트가 돌아서면 같이 돈다.
   * 이벤트가 아닌 자리·주인공에 주면 facing 으로 정한 쪽(기본 아래)을 비춘다.
   */
  readonly cone?: { readonly degrees: number; readonly facing?: "up" | "down" | "left" | "right" };
  /**
   * 빛 가장자리. soft(기본) = 가운데서 바깥으로 꾸준히 사위는 등불. hard = 반지름 끝까지 거의 같은 밝기로 버티다 끝에서 끊긴다 —
   * 「이 원 안이 보이는 자리」가 규칙인 시야 등불(set_field_detection visionLight)에 쓴다. 번지는 가장자리는 들킴 경계를 못 읽게 했다
   * (폴른 스타 2막 숲 어귀, 독립 검수 2026-11-01: 비슷한 거리에서 한 번은 통과, 한 번은 잡힘).
   */
  readonly edge?: "soft" | "hard";
};

/**
 * 어둠 막을 화면에 얹는 방식. 생략 = "over"(예전과 같다: color 를 ambient 만큼 덮는다).
 * "multiply" 는 화면 색에 color 를 곱한다 — 흰 눈·얼음과 어두운 나무가 같은 회청색 막으로 뭉개지지 않고
 * 밝기 차이를 지킨 채 달빛 색으로 가라앉는다(폴른 스타 서리나루 밤, 2026-11-03). 밝은 color 도 색조로 묶지 않는다.
 */
export type LightingBlend = "over" | "multiply";

export type LightingState = {
  readonly ambient: number;
  readonly color?: string;
  readonly sources: readonly LightSource[];
  /** 생략 = "over". */
  readonly blend?: LightingBlend;
  /** 화면 가장자리를 더 어둡게(0~1, 생략 = 0). 광원은 비네트도 걷어 낸다. */
  readonly vignette?: number;
};

export type WeatherKind = "none" | "rain" | "storm" | "snow" | "fog" | "meteor" | "petals";

export type EmoteTarget = "player" | { readonly eventId: string };

export type ShowAnimationTarget =
  | "player"
  | { readonly eventId: string }
  | { readonly x: number; readonly y: number };

/** changeTile 이 쓸 수 있는 맵 층. 이름은 mapLayers.ts 의 층 번호와 같다: 1층 lower · 2층 lower2 · 3층 upper · 4층 upper2. */
export type ChangeTileLayer = "lower" | "upper" | "lower2" | "upper2";

export type Command =
  | {
      kind: "text";
      speaker?: string;
      body: string;
      /** 고급 대화에서 흡수한 감정 태그 (표시/로그용, 기본 neutral). */
      emotion?: string;
      /** true 면 키 입력 없이 다음 단계로 진행. */
      autoAdvance?: boolean;
      /** 이 한 줄만 쓰는 대화창 스타일(DialogueStyleId). 비우면 화자 프로필 → 프로젝트 기본. */
      style?: string;
      /** 이 줄을 말할 때 재생하는 음성 파일(sound/music 리소스). 합성 삑 소리는 내지 않는다. */
      voiceResourceId?: string;
      /** 대사 종류(DialogueContextId): narration·thought·whisper·shout·radio·sign·letter·system. 비우면 일반 대사. */
      context?: string;
      /** 대사 그릇(DialogueContainerId): box·balloon·bark·corner. 비우면 화자 프로필 → 상자. */
      container?: string;
      /**
       * 이 한 줄의 대화창 위치. 비우면 프로젝트의 「문장 표시 설정」(displayTextSettings)을 따른다.
       * auto = 화면 속 주인공을 가리지 않는 쪽으로 자동, top·center·bottom = 고정(주인공이 가려져도 그대로).
       */
      position?: "auto" | "top" | "center" | "bottom";
      /**
       * 이 줄을 말하는 인물(맵 위). "@player" 또는 이벤트 id. 비우면 speaker 이름으로 맵의 보이는 인물을 찾는다
       * (주인공 이름 → 주인공, 이벤트 이름·인물 프로필 이름 → 그 이벤트). project/staging/dialogueActors.ts.
       */
      speakerActor?: string;
      /** 듣는 인물. 비우면 NPC 가 말할 때는 주인공, 주인공이 말할 때는 방금 말한 NPC(없으면 이 이벤트). */
      addressee?: string;
      /** false 면 말하는 인물이 듣는 인물 쪽으로 돌지 않는다(등 돌린 채 말하기 같은 의도된 연출). 기본 켬. */
      autoFace?: boolean;
      /** 멀리서 부르는 한마디(가게 점원의 인사, 길 건너 이름 부르기). 거리 검사(scene-talk-far)를 하지 않고, 멀어도 듣는 쪽을 돌아본다. */
      calling?: boolean;
      /**
       * "stage" 면 흉상 좌우를 맵 위 자리로 정한다 — 말하는 인물이 듣는 인물보다 왼쪽에 서 있으면 흉상도 왼쪽, 오른쪽이면 오른쪽.
       * 듣는 흉상(흐리게)도 «듣는 인물이 화면에 있고 그 인물의 흉상을 이미 봤으면 늘» 반대편에 세운다(앞 화자 대신 듣는 사람 기준).
       * 같은 열(위아래로 선 둘)이면 저작한 자리를 지킨다. player/playSceneDialogueFacing.ts.
       */
      bustSide?: "stage";
      /** bustSide "stage" 에서 듣는 인물의 흉상을 아직 못 봤을 때 쓸 흉상 리소스(그 인물이 한 번 말하면 그 흉상을 기억해 쓴다). */
      listenerBust?: string;
    }
  | ({ kind: "changeFace"; appearanceId?: string; expression?: string } & FaceGraphic)
  | {
      kind: "choices";
      prompt?: string;
      options: ChoiceOption[];
      cancelBehavior?: ChoiceCancelBehavior;
      cancelBranch?: Command[];
    }
  | {
      /**
       * 아이템 제시(증거 들이밀기·물건 보여주기). 소지품에서 하나를 고르게 하고,
       * 고른 아이템이 options 의 itemId 와 맞으면 그 branch, 아니면 otherwiseBranch,
       * 닫거나 보여줄 것이 없으면 cancelBranch 를 실행한다.
       */
      kind: "presentItem";
      prompt?: string;
      /** 목록에 올릴 후보. 생략하면 소지품 전체. 소지하지 않은 후보는 목록에 뜨지 않는다. */
      itemIds?: ItemId[];
      options: { itemId: ItemId; branch: Command[] }[];
      /** 후보이지만 options 에 없는 아이템을 냈을 때. */
      otherwiseBranch?: Command[];
      /** 아무것도 내지 않고 닫았거나 보여줄 후보가 하나도 없을 때. */
      cancelBranch?: Command[];
      /** true 면 맞는 아이템을 냈을 때 1개 소모한다. */
      consume?: boolean;
    }
  | { kind: "fork"; condition: Condition; then: Command[]; else?: Command[] }
  /**
   * 확률: 가중치가 있는 분기 중 하나를 뽑아 실행한다. 빈 분기는 아무 일도 없다.
   * resultVariableId 가 있으면 뽑힌 번호(양수 가중치 행만, 기본 1부터)를 그 변수에 넣는다.
   * resultIndexBase 가 0 이면 옛 가중 분기 호환으로 0부터 센다.
   */
  | { kind: "chance"; branches: ChanceBranch[]; resultVariableId?: string; resultIndexBase?: 0 | 1 }
  | { kind: "wait"; ms: number; /** 설정 시 이 변수 값(ms)만큼 대기. */ variableId?: string }
  | { kind: "inputWait"; variableId?: string }
  | {
      kind: "inputNumber";
      variableId: string;
      /** 입력 자릿수 상한 (1~6). */
      digits: number;
      /** 창 상단 안내 문구. 비우면 "숫자 입력". */
      prompt?: string;
      /** true 면 0~9 키패드 UI 를 함께 표시. */
      showPad?: boolean;
    }
  | { kind: "label"; name: string }
  | { kind: "gotoLabel"; name: string }
  | { kind: "loop"; body: Command[] }
  | { kind: "breakLoop" }
  | { kind: "setSwitch"; switchId: string; value: SwitchValue }
  | {
      kind: "setVariable";
      variableId: string;
      op: "=" | "+=" | "-=" | "*=" | "/=";
      value: VariableOperand;
    }
  | { kind: "timer"; action: "set" | "start" | "stop"; seconds?: number; timerId?: "timer1" | "timer2" }
  | { kind: "advanceTime"; minutes?: number; hours?: number; days?: number }
  | { kind: "advanceCropGrowth"; days: number }
  | { kind: "setTime"; hour: number; minute?: number }
  | { kind: "sleepUntilMorning" }
  /** 문 열림 연출: 생략 = 자동(문 캐릭터 시트이거나 이벤트 칸·바로 윗칸에 여닫는 문 타일일 때만 — 성문·통로·맵 가장자리·계단은 없음), true = 켜기, false = 끄기. */
  | { kind: "transfer"; mapId: MapId; x: number; y: number; direction?: TransferDirection; fade?: TransferFade; transition?: TransferTransition; door?: boolean }
  | { kind: "moveEvent"; eventId: string; route: MoveRoute }
  | { kind: "setEventGraphicPattern"; eventId: string; pattern: number }
  | {
      kind: "changeTile";
      mapId: MapId;
      /** lower=1층, upper=3층, lower2=2층(바닥 장식), upper2=4층(물체 하나 더). 그림자는 못 바꾼다. */
      layer: ChangeTileLayer;
      x: number;
      y: number;
      tile: number;
    }
  | { kind: "callCommonEvent"; commonEventId: string }
  | { kind: "callMapEvent"; eventId: string }
  | {
      kind: "battleProcessing";
      troopId: TroopId;
      canEscape: boolean;
      canLose: boolean;
      battleFlow?: "gauge" | "strict";
      /** fixed(기본)=troopId 사용, variable=세션 변수에서 troop id 문자열 조회 */
      troopSource?: "fixed" | "variable";
      troopVariableId?: string;
      /** true면 전투 결과에 따라 victory/defeat/escape 분기 실행 */
      branchOnResult?: boolean;
      /** 전투 개시 진형을 강제한다. 생략 = 시스템 설정(굴림 또는 보통). */
      formation?: import("@/battle/battleFormation").BattleStartFormation;
      victoryBranch?: Command[];
      defeatBranch?: Command[];
      escapeBranch?: Command[];
    }
  | { kind: "learnSkill"; actorId: ActorId; skillId: SkillId; action?: "learn" | "forget" }
  | { kind: "changeExp"; actorId: ActorId; op: ActorAmountOp; amount: VariableOperand }
  | { kind: "changeLevel"; actorId: ActorId; op: ActorAmountOp; amount: number }
  | { kind: "changeLifeSkillExp"; skillId: string; op: "=" | "+=" | "-="; amount: VariableOperand }
  | { kind: "promoteActor"; actorId: ActorId; toClassId?: string; successBranch?: Command[]; failureBranch?: Command[] }
  | { kind: "changeEquipment"; actorId: ActorId; slot: ActorEquipmentSlot; equipmentId: EquipmentId }
  | { kind: "changeActorHp"; actorId: ActorId; op: ActorAmountOp; amount: number; amountMode?: "flat" | "percent" }
  | { kind: "changeActorMp"; actorId: ActorId; op: ActorAmountOp; amount: number; amountMode?: "flat" | "percent" }
  | { kind: "recoverAll"; actorId?: ActorId }
  | {
      kind: "enterHeroName";
      actorId: ActorId;
      maxLength: number;
      showInitialName: boolean;
      /** 지정하면 배우 이름 대신 이 문자열 변수에 입력을 저장한다(자유 텍스트 입력·암호·기도문). */
      stringVariableId?: string;
      /** 문자열 변수 입력일 때 창 위 안내 문구. */
      prompt?: string;
      /**
       * 입력 화면 연출. 생략·"window" = 기본 문자표 창. "showcase" = 별빛 배경 위에서 주인공 걷기 그림이 사방으로 돌고,
       * 확정하면 반짝이 폭발과 함께 이름이 박힌다(포켓몬 오프닝의 이름 짓기처럼). 입력 방식은 같다.
       */
      presentation?: "window" | "showcase";
    }
  | { kind: "changeGold"; op: "=" | "+=" | "-="; amount: VariableOperand }
  | { kind: "changeItem"; itemId: ItemId; op: "=" | "+=" | "-="; amount: VariableOperand }
  | { kind: "craftRecipe"; recipeId: string; resultVariableId?: string }
  /**
   * 제작 공방 창을 연다. 제작법마다 재료·골드를 보여 주고, 못 만드는 줄은 이유와 함께 흐리게 둔다.
   * 고르면 craftRecipe 와 같은 규칙으로 만들고 같은 창으로 돌아온다. 닫으면 다음 명령으로 간다.
   * recipeIds 를 생략하면 system.craftRecipes 전부.
   */
  | { kind: "openCraftShop"; recipeIds?: string[]; title?: string; speaker?: string }
  | { kind: "applyItemUpgrade"; upgradeId: string; resultVariableId?: string }
  | { kind: "equipTool"; itemId?: ItemId }
  | {
      kind: "openChest";
      chestId?: string;
      displayName?: string;
      template?: StorageChestTemplate;
      layout?: StorageChestLayout;
      showIcons?: boolean;
      capacity?: number;
      allowBulk?: boolean;
      allowSort?: boolean;
      showCategories?: boolean;
      goldVault?: boolean;
      lockSwitchId?: string;
      lockItemId?: string;
      allowedItemTypes?: readonly string[];
    }
  | { kind: "changeFriendship"; npcKey?: string; delta: number }
  | { kind: "setRelationship"; npcKey?: string; state: RelationshipState }
  | { kind: "changeFactionStance"; a: string; b: string; op: "=" | "+=" | "-="; value: number }
  | { kind: "getFriendship"; npcKey?: string; variableId: string }
  | { kind: "changeParty"; actorId: ActorId; action: "add" | "remove" | "lead" }
  | { kind: "giveMonster"; speciesId: MonsterSpeciesId; level: number; nickname?: string }
  | { kind: "moveMonster"; instanceId: MonsterInstanceId; to: "party" | "box" }
  | { kind: "evolveMonster"; instanceId: MonsterInstanceId; toSpeciesId?: MonsterSpeciesId; successBranch?: Command[]; failureBranch?: Command[] }
  | { kind: "addFollower"; actorId?: ActorId; graphic?: EventPageGraphic; name?: string }
  | { kind: "removeFollower"; name?: string; all?: boolean }
  | { kind: "setLighting"; ambient: number; color?: string; transitionMs?: number }
  | { kind: "addLight"; source: LightSource }
  | { kind: "removeLight"; id?: string; all?: boolean }
  | { kind: "setWeather"; weather: WeatherKind; intensity?: number; transitionMs?: number }
  | { kind: "showAnimation"; target: ShowAnimationTarget; animationId: BattleAnimationId; wait?: boolean }
  // 정수리 이모트: 대사창을 열지 않고 감정만 보여준다. emote 어휘는 @/project/emotes 가 소유한다.
  | { kind: "showEmote"; target: EmoteTarget; emote: EmoteKind; durationMs?: number }
  // 머리 위 문구 표시: 대사창을 열지 않고 인물·칸 위에 짧은 팝업 문구(+1 약초, 열쇠 필요 등)를 띄운다.
  | {
      kind: "floatingText";
      text: string;
      target: ShowAnimationTarget;
      tone?: FloatingTextTone;
      durationMs?: number;
      wait?: boolean;
    }
  // 2차 확장 이벤트 커맨드 8종
  | {
      kind: "setStringVariable";
      stringVariableId: string;
      op: StringVariableOp;
      value?: string;
    }
  | {
      kind: "inputText";
      stringVariableId: string;
      prompt?: string;
      placeholder?: string;
      defaultValue?: string;
      maxLength?: number;
      allowCancel?: boolean;
      cancelSwitchId?: string;
    }
  | {
      kind: "readDocument";
      title: string;
      subtitle?: string;
      style?: DocumentStyle;
      pages: string[];
    }
  | {
      kind: "actionGauge";
      label: string;
      durationMs?: number;
      style?: ActionGaugeStyle;
      allowCancel?: boolean;
      resultSwitchId?: string;
    }
  | {
      kind: "locationBanner";
      title: string;
      eyebrow?: string;
      subtitle?: string;
      theme?: LocationBannerTheme;
      durationMs?: number;
      wait?: boolean;
    }
  | {
      kind: "speechBubble";
      text: string;
      target: ShowAnimationTarget;
      mood?: SpeechBubbleMood;
      durationMs?: number;
      wait?: boolean;
    }
  | {
      kind: "pushPullObject";
      targetEventId?: string;
      mode?: PushPullMode;
      direction?: PushPullDirection;
      steps?: number;
      speed?: number;
      passabilityCheck?: boolean;
      successSwitchId?: string;
      goalX?: number;
      goalY?: number;
      goalSwitchId?: string;
      wait?: boolean;
    }
  | {
      kind: "impactFrame";
      preset?: ImpactFramePreset;
      hitstopMs?: number;
      flashColor?: ImpactFrameFlashColor;
      shakeIntensity?: number;
      durationMs?: number;
      wait?: boolean;
    }
  | {
      kind: "inspectHotspot";
      title: string;
      subtitle?: string;
      hotspots: InspectHotspotItem[];
      allowCancel?: boolean;
      completedSwitchId?: string;
    }
  | {
      kind: "combinationLock";
      prompt?: string;
      mode?: LockPuzzleMode;
      answer: string;
      allowCancel?: boolean;
      successSwitchId?: string;
    }
  | {
      kind: "characterLeap";
      target: EmoteTarget;
      dx: number;
      dy: number;
      heightPx?: number;
      durationMs?: number;
      passabilityCheck?: boolean;
      dustEffect?: boolean;
      wait?: boolean;
    }
  | {
      kind: "throwProjectile";
      from: EmoteTarget;
      to: ShowAnimationTarget;
      style?: ProjectileStyle;
      arcHeightPx?: number;
      durationMs?: number;
      hitSwitchId?: string;
      wait?: boolean;
    }
  | {
      kind: "toastNotification";
      title: string;
      subtitle?: string;
      tone?: ToastTone;
      durationMs?: number;
      grantItemId?: string;
      grantCount?: number;
      grantGold?: number;
      wait?: boolean;
    }
  | {
      kind: "bossIntroCard";
      title: string;
      epithet?: string;
      subtitle?: string;
      theme?: BossIntroTheme;
      durationMs?: number;
      wait?: boolean;
    }
  | {
      kind: "radialChoiceWheel";
      prompt?: string;
      upLabel: string;
      rightLabel: string;
      downLabel?: string;
      leftLabel?: string;
      variableId: string;
      allowCancel?: boolean;
    }
  | {
      kind: "scrollingText";
      heading?: string;
      body: string;
      backdrop?: ScrollBackdropStyle;
      speedPxPerSec?: number;
      skippable?: boolean;
    }
  | {
      kind: "visionCone";
      targetEventId?: string;
      mode?: VisionConeMode;
      rangeTiles?: number;
      angleDeg?: number;
      color?: VisionConeColor;
      detectedSwitchId?: string;
    }
  | {
      kind: "crisisCountdown";
      mode?: CrisisCountdownMode;
      label?: string;
      durationSec?: number;
      style?: CrisisCountdownStyle;
      expireSwitchId?: string;
    }
  // 동영상 리소스는 아직 ResourceKind 에 없다(다른 레인이 확장 중) — 지금은 리소스 id 문자열만 받는다.
  | { kind: "playMovie"; resourceId: string; wait?: boolean; skippable?: boolean }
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
      /** 이동 곡선(생략 = 일정하게). 그림이 가감속하며 들어오고 멈춘다. */
      easing?: EasingName;
      /** 아래 화면과 섞는 방식(생략 = 보통). */
      blendMode?: Exclude<BlendModeName, "normal">;
      waitForPicture?: boolean;
      /** 시스템이 갤러리를 켜 둔 동안, 이 그림을 한 번 보면 메뉴 목록에 남긴다. */
      recordInGallery?: boolean;
    }
  | { kind: "erasePicture"; pictureId: string }
  | {
      kind: "playAudio";
      resourceId: string;
      loop: boolean;
      /** 재생 채널. 생략하면 loop 로 유도한다(true=bgm, false=se) — 기존 저작물 계약. */
      channel?: AudioCommandChannel;
      /** 이 요청의 페이드인 길이(ms). 생략하면 엔진 기본값. */
      fadeInMs?: number;
      /**
       * Loudness for this command, multiplied by the player's group volume.
       * A fraction in (0, 1) is a gain (0.6 = 60%). 0 and 1..100 are percents
       * (63 = 63%). Omitted means full volume.
       */
      volume?: number;
    }
  | {
      kind: "stopAudio";
      /**
       * 정지 대상 채널. 생략하면 **모든 채널**을 정지한다(기존 「소리 정지」 계약).
       * `"bgm"` 은 RM2K3 「BGM 페이드아웃」 — 효과음·환경음은 계속 흐른다.
       */
      channel?: AudioCommandChannel;
    }
  | { kind: "cutsceneControl"; mode: "begin" | "end"; skippable?: boolean }
  | ({ kind: "displayTextSettings" } & MessageWindowSettings)
  | {
      kind: "shop";
      itemIds: ItemId[];
      allowSell?: boolean;
      quantityMode?: "single" | "select";
      shopType?: ShopType;
      /** 헤더의 가게 이름. 생략하면 서비스 종류 이름(수리점·감정소·전당포) 또는 「상점」. openCraftShop.title 과 같은 이름. */
      title?: string;
      /** Visual arrangement for the runtime shop window. */
      shopUiPreset?: ShopUiPreset;
      messageType?: ShopMessageType;
      /** 상인이 플레이어 물품을 살 때 쓸 소지금. 생략 시 런타임 기본 100G. */
      merchantGold?: number;
      stock?: ShopStockEntry[];
      shopServiceKind?: ShopServiceKind;
      restockPolicy?: ShopRestockPolicy;
      loyaltyTierId?: string;
      economy?: ShopEconomyConfig;
      buyback?: readonly ShopBuybackEntry[];
      cartLines?: readonly ShopCartLine[];
      consignments?: readonly ShopConsignment[];
      donation?: ShopDonationLedger;
      pawnTickets?: readonly { readonly id: string; readonly itemId: string; readonly pawnPrice: number; readonly dueDayKey: string }[];
      blackMarketFlag?: string;
      festivalFlag?: string;
      investmentLevel?: number;
      travelingRouteId?: string;
      appraisalUnidentifiedPool?: readonly string[];
      mileageRate?: number;
      branchOnTransaction?: boolean;
      transactionBranch?: Command[];
      branchOnFailedTransaction?: boolean;
      failedTransactionBranch?: Command[];
    }
  | {
      kind: "inn";
      price: VariableOperand;
      /** 여관 인사말. 생략 시 기본 문구. */
      note?: string;
      /** 숙박 여부 질문. 생략 시 요금 기반 기본 문구. */
      question?: string;
      /** false면 HP만 회복(MP 유지). 기본 true. */
      recoverMp?: boolean;
      /** true면 숙박 후 아침으로 시간 이동(시간 시스템 있을 때). */
      advanceToMorning?: boolean;
      /** 휴식 암전 연출 ms. 기본 500. */
      restDurationMs?: number;
      /** 기상 메시지 표시 ms. 기본 750. */
      wakeDurationMs?: number;
      /** true면 숙박 완료 시 stayedBranch 실행. */
      branchOnStay?: boolean;
      stayedBranch?: Command[];
      /** true면 숙박 거절/취소 시 cancelledBranch 실행. */
      branchOnCancel?: boolean;
      cancelledBranch?: Command[];
      /** true면 골드 부족 시 notEnoughBranch 실행. */
      branchOnNotEnoughGold?: boolean;
      notEnoughBranch?: Command[];
    }
  | { kind: "checkpointSave"; label?: string }
  | { kind: "openSaveMenu" }
  | {
      /**
       * 주간 일정표 화면(G4). project.database.schedules 의 일정표를 열어 슬롯 순서대로 활동을 고르게 하고,
       * 확정하면 고른 활동 id 배열을 session.schedulePlans[scheduleId] 에 저장한다. 취소 불가(모두 채워야 확정).
       */
      kind: "planSchedule";
      scheduleId: string;
      /** 일정표의 앞쪽 N 슬롯만 쓴다. 생략하면 전부. */
      slotCount?: number;
    }
  | {
      /**
       * 저장된 계획(session.schedulePlans[scheduleId])을 슬롯 순서대로 실행한다.
       * 슬롯마다 slotVariableId 변수에 1부터 시작하는 슬롯 번호를 넣고 활동의 공통 이벤트를 부르고 사용 횟수를 올린다.
       * 공통 이벤트가 맵을 옮겨도 다음 슬롯은 이어서 실행된다(session.scheduleRun).
       */
      kind: "runSchedule";
      scheduleId: string;
      slotVariableId?: string;
    }
  | {
      /**
       * Sandboxed TypeScript logic (openwiki/script-sandbox.md). The game runs only `compiled` inside QuickJS;
       * the script talks to the engine through the typed `game` API (src/project/script/apiSpec.ts).
       * Awaitable calls (dialogue, waits, battles, any `game.cmd(command)`) run through this interpreter as
       * ordinary commands. A save taken mid-script does not resume the script on load — same rule as events.
       */
      kind: "script";
      /** TypeScript as authored. */
      source: string;
      /** JavaScript compiled from `source` at save time (CommonJS-style body; `@lib/*` imports become `require`). */
      compiled: string;
      /** Optional label shown instead of the generated summary. */
      name?: string;
      /** One-line plain-language summary for non-coders (generated at save). */
      summary?: string;
      /** Ids the script reads/writes, extracted at save — validators read these. */
      effects?: import("../script/types").ScriptEffects;
      /** Hash of `source` when `compiled` was produced (stale-compile detection). */
      sourceHash?: string;
      /** `game` API version the script was compiled against. */
      apiVersion?: number;
      /** Model-written plain-language card text + example setups, bound to a source hash (stale when it differs). */
      explanation?: import("../script/types").ScriptExplanation;
    }
  | {
      /**
       * Invokes a command declared by an installed sandboxed plugin (openwiki/plugins.md).
       * Runs inside the plugin's isolated QuickJS-wasm runtime; awaitable game.* calls execute as child commands.
       */
      kind: "pluginCommand";
      pluginId: string;
      command: string;
      args?: Record<string, string | number | boolean>;
    }
  | {
      /**
       * 전술(격자) 전투. 파티와 적 그룹을 작은 격자 양 끝에 세우고 이동력(칸) 안 이동 + 인접 공격을
       * 번갈아 하다 한쪽이 전멸하면 끝난다. 결과는 세션 battleResult 와 victoryBranch/defeatBranch 로 이어진다.
       * canLose=false 인데 지면 게임 오버. player/tacticsBattle.ts.
       */
      kind: "tacticsBattle";
      troopId: TroopId;
      /** 격자 가로 칸 수. 없으면 8. */
      width?: number;
      /** 격자 세로 칸 수. 없으면 6. */
      height?: number;
      canLose?: boolean;
      victoryBranch?: Command[];
      defeatBranch?: Command[];
    }
  | { kind: "spawnFieldEnemy"; spawn: FieldSpawnDef }
  | { kind: "despawnFieldEnemy"; spawnId: string }
  | {
      kind: "runControl";
      action: "start";
      seed?: number;
      runId?: string;
      startFloor?: number;
    }
  | { kind: "runControl"; action: "advance"; amount?: number }
  | { kind: "runControl"; action: "end"; result: "completed" | "failed" | "abandoned" }
  | { kind: "runControl"; action: "setFlag"; flag: string; value: boolean }
  | { kind: "runControl"; action: "resetRoom"; roomId?: string }
  | { kind: "killPlayer"; message?: string; gameOverId?: string }
  | { kind: "triggerEnding"; endingId?: string }
  | { kind: "gameOver"; gameOverId?: string }
  | { kind: "ending"; title: string; message: string; presentation?: import("../cinematicSettings").EndingPresentation }
  | { kind: "returnToTitle" }
  | { kind: "setFlag"; flag: FlagName; value: boolean }
  | { kind: "setSelfSwitch"; key: SelfSwitchKey; value: boolean; skipDuringFastForward?: boolean }
  | { kind: "m2Command"; commandId: string; fields: M2CommandFields }
  /** 난이도 변경(system.difficulties 의 id). 없는 id 는 무시한다. */
  | { kind: "setDifficulty"; difficultyId: string }
  /**
   * 현재 파티(구성원·위치)를 이름 붙은 파티 묶음으로 저장한다. 같은 이름은 덮어쓴다.
   * actorIds·mapId·x·y 를 주면 지금 파티 대신 그 구성원·자리로 묶음을 미리 만든다(파티 나누기 준비 —
   * 지금 조작 중인 파티는 바뀌지 않는다). 빠진 칸은 지금 파티·자리로 채운다.
   * 저장 결과를 flags.storePartySuccess에 기록하고, 실패하면 현재 이벤트 실행을 끝낸다.
   */
  | { kind: "storeParty"; partySetId: string; actorIds?: ActorId[]; mapId?: MapId; x?: number; y?: number }
  /**
   * 저장한 파티 묶음으로 조작을 바꾼다. 지금 파티는 activePartySetId 로 자동 저장되고,
   * 불러온 묶음의 위치로 이동한다(맵이 같으면 제자리 교체). 없는 묶음이면 flags.recallPartySuccess=false.
   */
  | { kind: "recallParty"; partySetId: string }
  /** 몬스터 놓아주기. instanceId 를 비우면 보관함의 첫 개체. 결과는 flags.removeMonsterSuccess. */
  | { kind: "removeMonster"; instanceId: string }
  /** NPC 교환: 파티·보관함에서 fromSpeciesId 종 한 마리를 내주고 toSpeciesId 종을 받는다. 결과는 flags.tradeMonsterSuccess. */
  | { kind: "tradeMonster"; fromSpeciesId: MonsterSpeciesId; toSpeciesId: MonsterSpeciesId; level?: number; nickname?: string }
  /**
   * 두 개체를 합성해 system.monsterFusions 표의 결과 종 하나로 만든다. 표에 없는 조합이면 실패.
   * 결과는 flags.fuseMonstersSuccess.
   */
  | { kind: "fuseMonsters"; instanceIdA: string; instanceIdB: string };

export type EventPriority = "below" | "same" | "above";
/**
 * fly: 하늘을 자유롭게 나는 장식(새·나비·박쥐). 칸에 묶이지 않고 픽셀 좌표로 곡선을 그리며 맵 위를 날고,
 * 가끔 지붕·땅에 내려앉았다 다시 난다(@/player/playSceneAmbientFlyers). 길을 막지 않고 저장하지 않는다.
 */
export type AutonomousMovement = "fixed" | "random" | "approach" | "custom" | "living" | "chase" | "fly";
/** 페이지 애니메이션 유형의 단일 진실 소스 — 툴 스키마 enum 과 로더 정규화도 여기서 가져간다.
 * 2026-09-24 갤러리 도그푸딩: 유니온에 없는 "none" 이 32페이지에 저장돼 런타임 canActionTurn 의
 * exhaustiveness 트립와이어가 첫 조작에서 씬을 통째로 죽였다(브라우저 완주 막힘). */
export const EVENT_ANIMATION_TYPES = [
  "normal",
  "step",
  "fixedDirection",
  "fixedDirectionStep",
  "fixedGraphic",
  "fourFrame",
] as const;
export type EventAnimationType = (typeof EVENT_ANIMATION_TYPES)[number];

export interface EventPageGraphic {
  appearanceId?: string;
  sprite?: AssetRef;
  direction?: Dir;
  pattern?: number;
  transparent?: boolean;
  /**
   * 스프라이트 렌더 배율. 충돌 발자국과 **독립**이다 —
   * "그림은 3배인데 발자국은 2x2" 같은 연출을 허용한다.
   * 기존 명시 값은 절대 배율. scaleMode:auto에서는 자동 맞춤에 곱할 몸 배율이다.
   */
  scale?: number;
  /** 생략 시 scale이 없으면 자동, 기존 scale이 있으면 수동(호환). */
  scaleMode?: "auto" | "manual";
  /** 아래 화면과 섞는 방식(생략 = 보통). 빛·유령은 add, 그림자는 multiply. `@/project/blendMode`. */
  blendMode?: Exclude<BlendModeName, "normal">;
  /**
   * 자세(생략 = 선 자세). `seated` = 의자에 앉은 사람 — 서 있는 정지 프레임을 조금 내려 그리고 아랫단을 잘라
   * 의자가 사람 아래로 보인다. 걸음 흉내를 내지 않는다. 의자 칸(타일 태그 「의자」)에 놓는 그림에만 쓴다. `@/project/seatedPose`.
   */
  pose?: "seated";
}

export interface NpcLivingDestination {
  mapId: MapId;
  x: number;
  y: number;
  direction?: Dir;
  switchId?: string;
}

export interface NpcLivingMovement {
  destinations: NpcLivingDestination[];
  repeat: boolean;
}

export interface NpcScheduleWhen {
  readonly timePhase?: TimePhase;
  readonly hourRange?: readonly [number, number];
  readonly season?: Season;
  readonly dayRange?: readonly [number, number];
  /** 이 날씨일 때만 맞는다(전역 날씨, 지도 기후와 무관). 날씨를 알 수 없는 곳(시작 미리보기)에서는 맞지 않는다. */
  readonly weather?: WeatherKind;
}

export interface NpcScheduleAt {
  readonly mapId: MapId;
  readonly x: number;
  readonly y: number;
}

export interface NpcScheduleEntry {
  // GameTime에는 요일 개념이 없으므로 요일 조건은 도입하지 않고 dayRange로 대체한다.
  readonly when: NpcScheduleWhen;
  readonly at: NpcScheduleAt;
  readonly facing?: Dir;
  readonly activity?: string;
}

export interface NpcSight {
  range: number;
  lineOfSight: boolean;
  /**
   * Forward is a same-row/column ray, not a cone. Cone is the 90° view cone of eventSeesPlayer
   * (conditionEventSight.inViewCone) — a field monster sees what is in front of it, not behind.
   */
  facing: "any" | "forward" | "cone";
  /** cone 의 벌어진 각(도, 30~180). 생략 = 90°(옆 폭 ≤ 앞 거리). 넓을수록 곁눈으로도 본다 — 순찰 기사·경계병. */
  coneDegrees?: number;
  /**
   * 거리 재는 꼴. diamond(생략) = 맨해튼 range 칸. circle = 칸 가운데가 반지름 range + 0.5 원 안 — 시야 등불(반지름 range + 0.5)과
   * 같은 원이라 「빛 안 = 보인다」가 화면 그대로다. 맨해튼 마름모는 둥근 빛과 대각선에서 어긋나, 빛 한가운데 대각선 칸은 안전하고
   * 빛 끝 곧은 칸에서는 잡혔다.
   */
  shape?: "diamond" | "circle";
}
export interface DetectionEncounter {
  sight: NpcSight;
  emote: EmoteKind | null;
  emoteMs: number;
  approachSpeed: number;
}

export interface ChaseAcrossMaps {
  /** Omitted preserves finite last-seen search; persistent still respects hiding and safe zones. */
  tracking?: "lastSeen" | "persistent";
  scope: "map" | "connected";
  doorDelayMs: number;
  searchMs: number;
  onLost: "wait" | "return";
  /** 명작 공백 #28(2026-09-27): 추격자가 수색 끝에 포기하면 켜는 스위치(따돌림 연출·BGM 복귀 이벤트용). 다시 발견하면 끈다. */
  lostSwitchId?: string;
  /** 추격자가 문을 따라 다른 맵으로 넘어오기 시작하면 켜는 스위치(「문이 열린다」 연출용). */
  followSwitchId?: string;
}

export interface EventObjectInteraction {
  /** container = 뒤질 수 있는 수납(상자·통·자루·서랍). 연출·흔적은 project/containerFx.ts. */
  kind: "pushable" | "hiding" | "container";
  /** A push always moves one tile. Omitted directions allow all four directions. */
  directions?: Dir[];
  /** pushable 전용: 밀기가 시작될 때 한 번 울리는 효과음 리소스 id(예: 바위 긁는 소리). 생략하면 무음. */
  sound?: string;
  /** hiding 전용: 숨는 순간 한 번 울리는 효과음(사물함 문 닫히는 소리). 생략하면 무음. */
  enterSe?: string;
  /** hiding 전용: 나오는 순간 한 번 울리는 효과음. 생략하면 enterSe 를 한 번 더(없으면 무음). */
  exitSe?: string;
  /**
   * hiding 전용: 숨어 있는 동안 반복해 깔리는 소리(심장 고동·숨소리). 맵 BGM·BGS 채널을 쓰지 않는 별도 고리라 그 둘을 끊지 않고,
   * 나오거나 붙잡히거나 맵을 떠나면 멈춘다. 저장 뒤 불러와도 숨어 있으면 다시 깔린다.
   */
  heldSe?: string;
  /** container 전용: 수납 종류(ContainerStyle — chest·crate·barrel·sack·straw·drawer·jar·wardrobe). 생략 = 이름표로 추정. */
  style?: string;
  /** container 전용: 멀티프레임 PNG 스트립 카탈로그 id(project/interactiveProps.ts). 지정하면 코드 화소 자르기 대신 해당 스트립을 재생·유지한다. */
  propId?: string;
  /** container 전용: 이미 뒤진 페이지. 켜져 있는 동안 칸에 뒤진 흔적을 그린다. */
  searched?: boolean;
}

/**
 * 시야에 처음 들어온 순간의 놀람 — 머리 위 말풍선을 띄우고 holdMs 동안 멈췄다가 쫓는다(chase 전용).
 * emote null = 말풍선 없이 멈춤만(호러: 「!」 가 만화처럼 보여 첫 발각이 웃음이 된다).
 */
export interface ChaseSightAlert {
  emote: EmoteKind | null;
  holdMs: number;
}

/**
 * 걷는 이벤트의 발소리 — 주인공과의 걸음 거리로 커지고 작아지며, 좌우로 갈라 들린다(호러 추격자·순찰 경비).
 * 소리로 거리를 잰다: 멀리서 다가오는 발소리, 문 앞에서 멈춘 발소리.
 */
export interface EventFootsteps {
  /** 효과음 리소스 id. */
  se: string;
  /** 몇 칸마다 한 번 울리나(1..8, 기본 2). */
  everySteps?: number;
  /** 들리는 거리(걸음 칸, 2..30, 기본 10). 벽 너머는 돌아가는 길 거리로 잰다. */
  radius?: number;
  /** 가장 가까울 때 음량(0..1, 기본 1). */
  volume?: number;
}

export interface EventPageMovement {
  type: AutonomousMovement;
  speed: number;
  frequency: number;
  route?: MoveRoute;
  living?: NpcLivingMovement;
  pursuit?: ChaseAcrossMaps;
  sight?: NpcSight;
  sightRange?: number;
  giveUpRange?: number;
  pathfind?: boolean;
  /** 추적 결정 간격(ms) 명시 오버라이드. 생략 시 frequency 랭크로 결정. */
  moveIntervalMs?: number;
  /**
   * chase 전용 «추격 박자»(ms/칸): 쫓는 동안 한 칸에 드는 시간. 저작 도구가 speed·moveIntervalMs 를 이 값에 맞춰 쓰고,
   * 이 값이 있으면 다가오는 방식(approachStyle)이 칸 사이 쉼을 지우지 않는다 — 몸짓은 남고 빠르기는 이 값이 정한다.
   */
  chaseStepMs?: number;
  /** chase 전용. 시야에 처음 들어온 순간 말풍선+짧은 멈춤 뒤 추격을 시작한다. */
  sightAlert?: ChaseSightAlert;
  /** chase 전용: 빠른 추격자가 숨을 고를 때 머리 위 땀 말풍선을 띄우지 않는다(멈춤은 남는다). */
  quietBreath?: boolean;
  /** 걸을 때 발소리(거리·방향에 따라). 추격자·순찰·생활 NPC 모두. */
  footsteps?: EventFootsteps;
  /**
   * chase 전용 「덮치기」: 발견(sightAlert 멈춤이 끝난 순간) 뒤 첫 steps 칸을 speed 랭크 걸음으로 쉬지 않고 달려든다.
   * 그 뒤는 평소 추격 걸음. 주인공 걷기(랭크 6 = 160ms/칸)보다 빠르게 두면 피할 수 없으니 6 이하로 둔다.
   */
  chaseLunge?: ChaseLunge;
  /**
   * chase 전용 «다가오는 방식» — 종족마다 다른 몸짓(질주·도약·통통·급강하·육중·부유·기기). 생략·walk = 기존 걷기.
   * 표는 project/fieldApproachStyle.ts. 조수: place_field_enemy·tune_field_enemies(approachStyle, auto = 종족으로)·set_field_approach_style.
   */
  approachStyle?: import("@/project/fieldApproachStyle").FieldApproachStyle;
  /**
   * chase 전용 «성격» — 어떻게 알아채고(발소리·소리·넓은 시야) 어디로 가는가(곧장·앞질러 막기·포위·벽 통과).
   * 생략·auto = 다가오는 방식으로 고른다(질주·도약·급강하·기기 = beast, 육중 = knight, 나머지 = smart).
   * classic = 2026-10-29 이전 추격(시야로만, 느낌표에서 저작한 만큼 멈춤). 표는 project/chaseBrain.ts.
   */
  chaseBrain?: import("@/project/chaseBrain").ChaseBrain;
}

export interface ChaseLunge {
  steps: number;
  speed: number;
  /** 덮치기 한 칸 시간(ms, 60..400). 있으면 랭크(speed) 대신 이 값 — 랭크는 160 다음이 80 이라 그 사이(돌진 100~120)를 못 고른다. */
  stepMs?: number;
}

export interface EventPage {
  id: string;
  name: string;
  conditions: EventPageCondition[];
  graphic: EventPageGraphic;
  trigger: Trigger;
  priority: EventPriority;
  overlapForbidden?: boolean;
  animationType?: EventAnimationType;
  /**
   * **몸 사각**(타일). (x,y) 는 사각 **하단 행**의 칸이고 짝수 폭은 왼쪽 치우침.
   * 생략 시 1x1 — 기존 이벤트는 좌표가 그대로다.
   * 조사·접촉 발동, 전투 히트, 점유, 렌더 중앙, 편집 클릭을 지배한다.
   * 페이지 단위인 이유: 알 → 드래곤처럼 페이지 전환으로 크기가 바뀌는 연출을 허용한다.
   */
  footprint?: CharacterFootprint;
  /**
   * 통행을 차단하는 행 수 — 몸 사각의 **하단 N행**만 막는다.
   * 3x3 몸에 1 이면 발밑 한 줄만 막히고 상체 두 줄은 뒤로 지나갈 수 있다.
   * 그래도 조사·전투는 몸 전체가 받는다(상체를 보고 말을 걸 수 있다).
   *
   * 생략 시 `footprint.height` = 몸 전체 = **1차와 동일한 동작**. 비정규 값도 전체로
   * 올린다(fail-closed — 적은 행 수가 벽을 여는 것보다 다 막는 쪽이 안전하다).
   */
  passRows?: number;
  interaction?: EventObjectInteraction;
  detectionEncounter?: DetectionEncounter;
  /**
   * 플레이어가 이 이벤트에서 radius 칸(체비셰프) 안으로 들어오는 순간 그 자리에 짧은 반짝임 — 세이브 포인트·
   * 조사할 것을 멀리서도 알아보게 한다. 안에 머무는 동안은 다시 터지지 않고, 나갔다 들어오면 또 터진다.
   */
  nearSparkle?: NearSparkle;
  /**
   * 늘 빛나는 표지(세이브 포인트·성물) — 거리와 무관하게 끝없이 돈다: 숨 쉬듯 커졌다 작아지는 빛무리, 둘레 반짝임, 위로 오르는
   * 빛 알갱이. 화면 끝에서도 눈에 띄게 하려고 칸보다 크게 번진다. 그리기는 player/playSceneFieldStaging(syncEventGlows).
   */
  glow?: EventGlow;
  /**
   * 이 페이지가 켜져 있는 동안 이벤트 자리에서 계속 도는 코드 픽셀 효과(pixelfx — 횃불·모닥불·반딧불·폭포·날씨, 2026-10-31).
   * 반복 효과는 끝없이 돌고, 한 번 효과는 끝나면 다시 튼다. 원점은 이벤트 칸 바닥 가운데. 뒤 층은 캐릭터 뒤, 앞 층은 앞에 y 정렬된다.
   * 그리기는 player/playScenePixelFx.
   */
  pixelFx?: EventPixelFx;
  /**
   * 액션 전투 맵에서 이 이벤트 페이지를 현장 액션 적/보스로 직접 바인딩한다(Enemy→Troop→FieldSpawn 3단 우회 제거).
   * 페이지 조건(예: 대화 종료 셀프스위치 A)이 충족되어 활성화되는 순간 실시간 전투원으로 진입하고,
   * 처치되면 onDefeatSelfSwitch / onDefeatSwitchId 를 켜서 다음 페이지(보상·개방·쓰러진 연출)로 자연스럽게 넘긴다.
   */
  actionEnemy?: EventPageActionEnemy;
  movement: EventPageMovement;
  commands: Command[];
}

export interface EventPageActionEnemy {
  enemyId: string;
  boss?: boolean;
  factionId?: string;
  onDefeatSwitchId?: string;
  onDefeatSelfSwitch?: "A" | "B" | "C" | "D";
}

export interface EventPixelFx extends PixelFxSpec {
  /** "auto"(효과의 뒤·앞 층을 캐릭터와 y 정렬, 기본) · "back"(통째로 캐릭터 뒤 — 바닥 무늬) · "front"(통째로 위 — 날씨·안개). */
  layer?: "auto" | "back" | "front" | "screen";
}

export interface EventGlow {
  /** 빛 색(#rrggbb). 기본 푸른 별빛 #8fd8ff. */
  color?: string;
  /** 빛무리 반지름(칸, 1~3). 기본 2. */
  radius?: number;
  /** 빛을 놓을 칸이 이벤트 칸에서 얼마나 떨어졌나(오브젝트 그림 가운데로 옮길 때). 기본 0,0. */
  offsetX?: number;
  offsetY?: number;
}

export interface NearSparkle {
  /** 1..6 칸 */
  radius: number;
  /** 입자 묶음. 기본 sparkle */
  preset?: "sparkle" | "magic";
}

/** Serializable field-level writes owned by an event editor transaction. null means absent. */
export interface EventDraftAuthoredWrite {
  readonly kind: "characterName" | "switch";
  readonly id: string;
  readonly before: string | null;
  readonly after: string | null;
}

export interface EventDraftMeta {
  kind: "new" | "edit";
  /** edit: 열기 전 원본(취소 시 복원). new: 생성 직후 스냅샷(사용자 편집 여부 판정 기준). */
  original?: PersistedGameEvent;
  authoredWrites?: EventDraftAuthoredWrite[];
  /** Local recovery kept its work after a different project snapshot changed this event. */
  conflict?: {
    kind: "remote-change" | "remote-delete";
    detectedAt: number;
  };
}

export interface GameEvent {
  id: string;
  /** Stable authored display identity, independent of state page titles. */
  name?: string;
  /** Opt-in relationship identity for friendship/gifts (shared across multi-map copies). Empty/omit = no social self-key. */
  characterId?: string;
  /** Authored placement semantics, independent of graphics and opt-in social identity. */
  placementRole?: "npc";
  x: number;
  y: number;
  sprite?: AssetRef;
  trigger: Trigger;
  condition?: Condition;
  moveRoute?: MoveRoute;
  commands: Command[];
  pages?: EventPage[];
  schedule?: NpcScheduleEntry[];
  giftPrefs?: GiftPrefs;
  giftResponses?: GiftResponses;
  /** Opt-in: action talk grants friendship once per day per social key. true = +10, or { delta }. */
  talkFriendship?: boolean | { delta?: number };
  /** Opt-in calendar tags (birthday gift multiplier). Event-local; no character profile package required. */
  socialCalendar?: SocialCalendar;
  /** Opt-in shop buy-price discount when buyer friendship with this merchant meets minFriendship. */
  socialShop?: SocialShop;
  /**
   * 보이는 필드 적(place_field_enemy)의 진영(project.factions 의 id). 적대(태도 -1 이하)인 진영의 보이는 적과
   * 2칸 안에서 마주치면 맵 위에서 짧게 부딪히고 전력이 약한 쪽이 사라진다(맵에 다시 들어오면 돌아온다).
   * 생략 = 진영 싸움 없음(옛 맵 그대로). 판정 project/fieldEnemyClash.ts, 연출 player/playSceneFieldEnemyClash.ts.
   */
  fieldFactionId?: string;
  draft?: EventDraftMeta;
}

export type PersistedGameEvent = Omit<GameEvent, "draft">;

export interface CommonEvent {
  id: string;
  name: string;
  trigger: "none" | "auto" | "parallel";
  conditionSwitchId?: string;
  commands: Command[];
}

export type CommandV1 =
  | { kind: "text"; speaker?: string; body: string }
  | {
      kind: "choices";
      prompt?: string;
      options: { text: string; branch: CommandV1[] }[];
    }
  | { kind: "setFlag"; flag: FlagName; value: boolean }
  | { kind: "transfer"; mapId: MapId; x: number; y: number }
  | { kind: "wait"; ms: number };
