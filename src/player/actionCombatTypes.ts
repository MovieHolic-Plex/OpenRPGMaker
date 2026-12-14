import type Phaser from "phaser";
import type { AttackBufferState } from "@/battle/action/attackWindow";
import type { BossRuntimeState } from "@/battle/action/bossPhase";
import type { EstusFlaskState, SwingCommitmentState } from "@/battle/action/commitment";
import type { ComboTrackerState } from "@/battle/action/weaponArchetypes";
import type { ResolvedActionCombatConfig } from "@/project/actionCombat";
import type { ResolvedFactionTable } from "@/project/factions";
import type { FactionStanceOverrides } from "@/project/factionRuntime";
import type { CharacterFootprint, Dir, EnemyActionAttack, EventPageActionEnemy } from "@/project/types";
import type { FieldSpawnRuntimeState } from "@/player/fieldSpawns";

// "stagger" = 피겪 경직. 진행 중이던 선딜/돌진을 끊고 짧게 허점을 여는다(src/battle/action/stagger.ts).
export type ActionEnemyMode = "combat" | "windup" | "dash" | "recover" | "stagger";

export interface ActionEnemyDashState {
  readonly dirX: -1 | 0 | 1;
  readonly dirY: -1 | 0 | 1;
  tilesLeft: number;
  stepProgressMs: number;
  fromX: number;
  fromY: number;
  toX: number;
  toY: number;
}

export interface ActionProjectile {
  readonly fieldStatus?: import("@/project/types").ActionSkillProfile["fieldStatus"];
  readonly id: number;
  readonly faction: "enemy" | "player";
  /** 명중 판정에 쓰는 발사자 진영. 발사 시점에 스냅샷한다 — 비행 중 발사자가 죽거나 사라져도 귀속이 남는다. */
  readonly ownerFactionId: string;
  /** 보복 래치 귀속 대상. 플레이어 발사체는 PLAYER_COMBATANT_ID. */
  readonly ownerId: string;
  x: number;
  y: number;
  readonly dirX: number;
  readonly dirY: number;
  readonly flightHeight: number;
  readonly speedTilesPerMs: number;
  readonly damage: number;
  readonly color: number;
  readonly elementId: string | undefined;
  traveledTiles: number;
  readonly maxRangeTiles: number;
  readonly object: Phaser.GameObjects.Arc;
}

export interface ActionEnemyState {
  readonly eventId: string;
  readonly enemyId: string;
  readonly enemyName?: string;
  /** 스폰에서 나왔는가("spawn"), 일반 맵 이벤트 페이지에서 직접 바인딩됐는가("event"). */
  readonly sourceKind?: "spawn" | "event";
  readonly eventPageId?: string;
  readonly eventBinding?: EventPageActionEnemy;
  readonly bossState?: BossRuntimeState;
  /**
   * 적의 몸 크기. 전투 판정 전부(접촉·스윙·투사체·대시·점유)가 이 발자국의 **몸 사각**을 쓴다.
   * 발자국 없는 적은 1x1 이라 모든 판정이 앵커 한 칸으로 환원된다(항등).
   *
   * 사각을 캐시하지 않는 이유: 적은 매 프레임 움직이므로 저장된 사각은 곧 낡는다.
   * 크기는 정적이고, 사각은 쓰는 자리에서 현재 좌표와 합쳐 만든다.
   */
  readonly footprint: CharacterFootprint;
  /** 통행 차단 행. 이동 판정에만 쓰고 전투 판정에는 쓰지 않는다(사용자 결정: 전투는 몸 전체). */
  readonly passRows: number;
  readonly factionId: string;
  hp: number;
  readonly maxHp: number;
  readonly defense: number;
  readonly contactDamage: number | undefined;
  readonly attack: number;
  readonly exp: number;
  /** 지금 쓰는 공격. 묶음(extraAttacks)이 있으면 공격을 시작할 때마다 바뀐다. */
  actionAttack: EnemyActionAttack | undefined;
  /** 공격 묶음(기본 공격 + 추가 공격). 한 개면 묶음이 아니다. */
  readonly attackKit: readonly EnemyActionAttack[];
  /** 직전에 쓴 묶음 번호. */
  lastAttackIndex: number;
  readonly gold: number;
  readonly dropItemId: string | undefined;
  readonly dropRatePercent: number;
  readonly knockbackResist: number;
  flashMs: number;
  mode: ActionEnemyMode;
  modeTimerMs: number;
  attackCooldownMs: number;
  dash?: ActionEnemyDashState;
  telegraph?: Phaser.GameObjects.Graphics;
  windupTween?: Phaser.Tweens.Tween;
  /** 사망 연출(페이드)이 이미 시작됐는가 — 보상 이중 지급 방지. */
  dying?: boolean;
  /** 넉백 스프라이트 트윈. 연속 타격 때 이전 트윈을 먼저 멈춘다. */
  knockbackTween?: Phaser.Tweens.Tween;
  /** 현재 교전 대상 id. 플레이어면 PLAYER_COMBATANT_ID, NPC 면 그 이벤트 id. */
  targetId?: string;
  /** 대상 재탐색까지 남은 시간. 매 프레임 전체 후보를 다시 훑지 않게 하는 예산. */
  retargetMs: number;
  /** 보복 래치 대상과 남은 시간. 태도와 무관하게 이 대상을 우선한다. */
  forcedTargetId?: string;
  forcedTargetMs: number;
  /** 패링/강타 그로기 남은 시간(ms). 0보다 크면 받는 피해가 1.35배로 증폭된다. */
  groggyMs?: number;
  /** 소울라이크 분기형 보스 콤보 후속타 번호(attackKit 인덱스). */
  queuedComboIndex?: number;
  /** 이번 공격 선딜 전체 길이(ms). turnTrackingRatio 진행률 판정용. */
  initialWindupMs?: number;
  /** 화톳불 리스폰 시 보스/적을 제자리로 되돌릴 초기 배치 좌표. */
  homeTile?: { readonly x: number; readonly y: number; readonly direction: Dir };
}

export interface ActionCombatSceneState {
  config: ResolvedActionCombatConfig;
  readonly factions: ResolvedFactionTable;
  /** 세션 객체와 같은 참조를 유지해 이벤트 명령 변경이 진행 중 전투에 즉시 보인다. */
  readonly factionStanceOverrides: FactionStanceOverrides;
  readonly enemies: Map<string, ActionEnemyState>;
  readonly projectiles: ActionProjectile[];
  projectileSerial: number;
  playerIframesMs: number;
  /** 회피 성공으로 열린 단하한 무적 창의 남은 시간. */
  dodgeIframesMs: number;
  /** 무적 종료 뒤 다음 회피까지 열리는 피격 가능 구르기 후딜(롤캐치 취약 창, ms). */
  dodgeRecoveryMs: number;
  /** 버스트 회피 롤 이동 가속 남은 시간(ms). */
  dodgeRollMs: number;
  playerFlashMs: number;
  swingCooldownMs: number;
  /** 무기 아키타입별 연타 콤보 상태. */
  combo: ComboTrackerState;
  /** 소울라이크 3단 공격 커밋먼트(선딜 → 유효 판정 → 발묶임 후딜) 상태. */
  commitment: SwingCommitmentState;
  /** 쿨다운 중 눌린 공격을 기록하는 입력 버퍼 규칙 상태. */
  attackBuffer: AttackBufferState;
  stamina: number;
  /** 스태미나 소비 후 자연 회복이 재개될 때까지 남은 정지 시간(ms). */
  staminaRegenDelayMs: number;
  /** 방패 스태미나 0 도달로 터진 GUARD BREAK 무방비 경직 남은 시간(ms). */
  guardBreakMs: number;
  /** 실시간 에스트 플라스크(H 키) 충전 및 제자리 음용 타이머 상태. */
  estus: EstusFlaskState;
  /** 이번 프레임 홀드 가드가 서 있는가. */
  guarding: boolean;
  /** 가드 키를 새로 누른 뒤 경과한 시간(ms). 떼면 -1. 저스트 가드(패링) 판정용. */
  guardHeldMs: number;
  /** 패링·극한 회피 성공으로 열린 카운터 강화 남은 시간(ms). */
  counterEmpowerMs: number;
  /** 방패 패링 섬광 연출 남은 시간(ms). */
  parryFlashMs: number;
  /** 가드 중 피해 배수(1 = 감소 없음). */
  guardMultiplier: number;
  /** 배운 액션 스킬을 숬서대로 추린 슬롯. */
  skillSlotIds: string[];
  /** 현재 출려로 캐스트하는 슬롯 인덱스. */
  activeSkillSlot: number;
  /** 홀드 차지 중인 액션 스킬(chargeTiers 가 있는 슬롯). 떼는 순간 배율을 정해 발동한다. */
  skillCharge?: { skillId: string; actorId?: string; heldMs?: number };
  /** 처치 스위치 없이도 활성 페이지가 유지되는 동안 같은 이벤트 페이지가 무한 부활하지 않게 막는 집합. */
  defeatedEventPages?: Set<string>;
  hitstopMs: number;
  fieldSpawnRuntime?: FieldSpawnRuntimeState;
  barsGraphics?: Phaser.GameObjects.Graphics;
  projectileGraphics?: Phaser.GameObjects.Graphics;
  fogGateGraphics?: Phaser.GameObjects.Graphics;
  bloodstainGraphics?: Phaser.GameObjects.Graphics;
  fogGateActive?: boolean;
  bonfireRespawnTimerMs?: number;
  debugGraphics?: Phaser.GameObjects.Graphics;
  debugHitboxes?: boolean;
  feelTuner?: { destroy(): void };
  /** 아레나 전멸 판정용: 이번 맵에서 적대 액션 적이 최소 1마리 이상 존재했는가. */
  arenaHadHostiles?: boolean;
  arenaCleared?: boolean;
  arenaBannerMs?: number;
  arenaBannerText?: string;
  hud?: { update(model: ActionHudModel): void; destroy(): void; setHpVisible(visible: boolean): void };
  lastHudSignature: string;
  /** 동료(system.actionCombat.allies)마다 남은 공격 쿨다운. 동료가 처음 휘두를 때 만든다. */
  allyCooldowns?: Map<string, number>;
}

export interface ActionBossHudModel {
  readonly name: string;
  readonly title?: string;
  readonly phase: number;
  readonly hp: number;
  readonly maxHp: number;
  readonly poise: number;
  readonly maxPoise: number;
  readonly brokenMs: number;
  readonly thresholds: readonly number[];
}

export interface ActionHudModel {
  readonly weaponName?: string;
  readonly comboLabel?: string;
  readonly counterReady?: boolean;
  readonly statusTag?: string;
  readonly hp: number;
  readonly maxHp: number;
  readonly mp?: number;
  readonly maxMp?: number;
  readonly stamina: number;
  readonly staminaMax: number;
  readonly showStamina: boolean;
  readonly estusCharges?: number;
  readonly estusMaxCharges?: number;
  readonly estusDrinkRatio?: number;
  /** 슬롯에 올라은 액션 스킬 이름(표시용). */
  readonly skillSlotNames: readonly string[];
  readonly skillCooldownRatio?: number;
  readonly activeSkillSlot: number;
  readonly guarding: boolean;
  readonly boss?: ActionBossHudModel;
  readonly bannerText?: string;
}

export const ACTION_STAMINA_MAX = 100;
export const ACTION_SWING_STAMINA_COST = 10;
export const ACTION_STAMINA_REGEN_PER_SEC = 20;

/** 전투원 목록에서 플레이어 파티를 가리키는 예약 id. 이벤트 id 와 절대 충돌하지 않는다. */
export const PLAYER_COMBATANT_ID = "__player__";
/** 대상 재탐색 주기. */
export const TARGET_RETARGET_MS = 400;
/** 피격 보복 래치 유지 시간. */
export const RETALIATION_LATCH_MS = 4000;
