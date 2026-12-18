// editor/tools/fieldEnemyTools.ts
// place_field_enemy — 필드에 보이는 적(심볼 인카운터). 닿으면 전투, 이기면 사라진다.
// 새 런타임 개념이 아니라 이미 있는 조각의 조립이다: eventTouch 트리거 + movement(fixed/custom 순찰/chase 시야 추격)
// + showEmote + battleProcessing + 승리 스위치 페이지 + 도망 뒤 기절(self switch B) 페이지.
// 랜덤 인카운터(set_encounter_table)·구역 스폰(make_hunting_ground)·지키는 한 마리(place_battle_blocker)와 구분한다.
import { CHASE_BRAINS, isChaseBrain, type ChaseBrain } from '@/project/chaseBrain';
import { FIELD_APPROACH_STYLES, defaultFieldApproachStyle, isFieldApproachStyle, type FieldApproachStyle } from '@/project/fieldApproachStyle';
import type { Command, Condition, Dir, EventFootsteps, EventPage, EventPageGraphic, EventPageMovement, GameEvent, GameMap, Project } from '@/project/types';
import { npcMoveDurationMs, npcPageMoveIntervalMs } from '@/project/characterMotion';
import { CHASE_ALERT_HOLD_MS, CHASE_STEP_MAX_MS, CHASE_STEP_MIN_MS } from '@/project/chaseTempo';
import { canMove, canMoveFootprint, isPassable } from '@/project/collision';
import { genId } from '@/util/id';
import { buildMapPlacementContext } from '@/ai/mapPlacementContext';
import { readOnlyProjectView } from './changeset';
import { normalizeLightingState } from '@/project/lightingRules';
import { activeToolLockRegion, ToolError, type ToolDefinition, type ToolExecResult, type JsonSchema } from './types';
import { readFootstepsArg, resolveFootstepsSe } from './horrorSoundAssets';
import { inMapBounds, requireMap } from './mapHelpers';
import { graphicSpecArg, resolveGraphic, usedCharsetGraphicKeysOnMap } from './eventCompile';
import { isGenericMonsterGraphicQuery } from '@/assets/charsetQuery';
import {
  FIELD_BIOME_SPECS,
  biomeEnemyCandidates,
  biomeEnemyRank,
  inferFieldBiome,
  isBossLikeTroop,
  isSlimeEnemy,
  leadEnemyOfTroop,
  rankFieldTroopsForBiome,
  type FieldBiome,
} from '@/project/fieldMonsterBiome';
import { fitTroopCopy } from './bossThreatScaling';
import { ensureNamedSwitch } from './flagHelpers';
import { assertEventShape, ensureMapCheckpointEvent, placementAdjustedWarning, resolveEventPlacement, upsertEventIntoMap } from './eventTools';
import { protectedCells } from './npcPatrolTools';
import { walkableFromAnchors } from './transferReachability';
import { GRAPHIC_SPEC_SCHEMA } from './schemaShapes';
import { battlersForFieldGraphic, fieldGraphicForBattler, fieldReadyBattlerIds } from './fieldEnemyGraphics';
import { charsetGraphic } from './eventCompile';
import { decodeCharsetFrameIndex } from '@/assets/easyrpgRtp';
import {
  GIANT_BOSS_BATTLE_SLUGS,
  findGiantBossCharsetAsset,
  giantBossMatchesEnemy,
  giantBossPageGraphic,
  matchGiantBossCharset,
} from '@/assets/giantBossCharsets';
import { isGeneratedMonsterSprite } from '@/assets/generatedMonsterSprites';
import { fitGiantBossPlacement } from '@/project/giantBossPlacement';
import type { CharacterFootprint } from '@/project/types';

const DIRS: Record<Dir, readonly [number, number]> = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] };
const OPPOSITE: Record<Dir, Dir> = { up: 'down', down: 'up', left: 'right', right: 'left' };
const BEHAVIORS = ['stationary', 'patrol', 'chase'] as const;
const PACES = ['slow', 'normal', 'fast'] as const;
type Behavior = (typeof BEHAVIORS)[number];
type Pace = (typeof PACES)[number];
const ALERTS = ['exclamation', 'anger', 'question', 'none'] as const;

/**
 * 추격 걸음 프리셋. 쫓는 동안 한 칸은 런타임이 chaseCellMs(@/project/chaseTempo)로 정한다 — 예전 한 칸(걸음 트윈 speed +
 * 결정 간격 frequency)을 CHASE_SPEEDUP(2.2)로 나눠 칸 사이에 서지 않고 이어 걷는다: slow 327 · normal 218 · fast 127ms/칸
 * (주인공 걷기 160). fast 는 주인공보다 빠르고 12칸마다 숨을 고른다. speed·frequency 는 시야 밖 순찰 걸음에도 쓰인다.
 */
const CHASE_PACE: Record<Pace, { speed: number; frequency: number }> = {
  slow: { speed: 3, frequency: 4 },
  normal: { speed: 4, frequency: 5 },
  fast: { speed: 5, frequency: 6 },
};
const PATROL_INTERVAL_MS: Record<Pace, number> = { slow: 1000, normal: 700, fast: 450 };
const STUN_MS = 3000;
/** 시야에 든 순간 머리 위 말풍선을 띄우고 이만큼 서 있다가 쫓는다(플레이어가 돌아설 틈). */
const ALERT_HOLD_MS = CHASE_ALERT_HOLD_MS;
/** 시야에서 놓친 뒤 마지막 목격 자리를 이만큼 뒤지다 원래 자리로 돌아간다. */
const SEARCH_BEFORE_RETURN_MS = 3500;
const DEFAULT_SIGHT = 4;

/** charset 그래픽의 시트·칸 키(textureKey#characterIndex). 필드 그림 비교용. */
function graphicCellKey(graphic: EventPageGraphic): string {
  const pattern = typeof graphic.pattern === 'number' ? graphic.pattern : 0;
  return `${graphic.sprite?.id ?? ''}#${decodeCharsetFrameIndex(pattern).characterIndex}`;
}

function isDir(value: unknown): value is Dir {
  return typeof value === 'string' && Object.hasOwn(DIRS, value);
}

function oneOf<T extends string>(value: unknown, list: readonly T[], fallback: T, label: string): T {
  if (value === undefined) return fallback;
  if (typeof value === 'string' && (list as readonly string[]).includes(value)) return value as T;
  throw new ToolError(`${label} 은(는) ${list.join('|')} 중 하나입니다.`, { code: 'invalid-args' });
}

/** 다른 이벤트가 차지한 칸(자리 + 닫힌 순찰 경유 칸). 그 위로 적이 걸어 들어가지 않게 한다. */
function occupiedByOthers(map: GameMap, ignoreId: string): Set<string> {
  const occupied = new Set<string>();
  for (const other of map.events) {
    if (other.id === ignoreId) continue;
    occupied.add(`${other.x},${other.y}`);
    for (const page of other.pages ?? []) {
      if (page.movement.type !== 'custom' || !page.movement.route) continue;
      let at = { x: other.x, y: other.y };
      for (const move of page.movement.route.moves) {
        if (move.kind !== 'move' || !isDir(move.dir)) continue;
        at = { x: at.x + DIRS[move.dir][0], y: at.y + DIRS[move.dir][1] };
        occupied.add(`${at.x},${at.y}`);
      }
    }
  }
  return occupied;
}

/** 시작 칸에서 dirs 를 따라 걸어 본다 — 매 걸음이 양방향으로 통행 가능해야 한다. 막히면 null. */
function walkRoute(project: Project, map: GameMap, from: { x: number; y: number }, dirs: readonly Dir[]): { x: number; y: number }[] | null {
  const cells = [{ ...from }];
  let at = { ...from };
  for (const dir of dirs) {
    const next = { x: at.x + DIRS[dir][0], y: at.y + DIRS[dir][1] };
    if (!inMapBounds(map, next.x, next.y) || !isPassable(project, map, next.x, next.y)) return null;
    if (!canMove(project, map, at.x, at.y, next.x, next.y) || !canMove(project, map, next.x, next.y, at.x, at.y)) return null;
    cells.push(next);
    at = next;
  }
  return cells;
}

/** 쓸 수 있는 patrol 인자만 남긴다: 빈 directions 는 뺀다. stationary 의 patrol, chase 의 내용 없는 patrol(directions 없음 + length ≤ 1)은 없는 것으로 본다. */
function usablePatrolArg(raw: unknown, behavior: string): unknown {
  if (raw === undefined || raw === null || typeof raw !== 'object') return raw ?? undefined;
  const patrol = { ...(raw as Record<string, unknown>) };
  if (Array.isArray(patrol.directions) && patrol.directions.length === 0) delete patrol.directions;
  if (behavior !== 'patrol' && behavior !== 'chase') return undefined;
  if (behavior === 'chase' && patrol.directions === undefined && !(Number(patrol.length) > 1)) return undefined;
  return patrol;
}

/** patrol.directions 가 있으면 그대로(닫힌 경로 확인), 없으면 length 칸 왕복 직선을 통행 가능한 방향으로 고른다. */
function resolvePatrol(project: Project, map: GameMap, from: { x: number; y: number }, raw: unknown, occupied: ReadonlySet<string>): { dirs: Dir[]; cells: { x: number; y: number }[] } {
  const spec = (raw && typeof raw === 'object' ? raw : {}) as { directions?: unknown; length?: unknown; axis?: unknown };
  const free = (cells: readonly { x: number; y: number }[]) => cells.every((cell) => !occupied.has(`${cell.x},${cell.y}`));
  if (Array.isArray(spec.directions)) {
    const dirs = spec.directions;
    if (dirs.length < 2 || dirs.length > 16 || !dirs.every(isDir)) throw new ToolError('patrol.directions 는 up|down|left|right 2..16개의 닫힌 경로입니다.', { code: 'invalid-args' });
    const cells = walkRoute(project, map, from, dirs);
    if (!cells) throw new ToolError('patrol.directions 가 벽·지형을 가로지릅니다 — get_map_region 으로 통행 가능한 칸을 확인하세요.', { code: 'unsafe-patrol' });
    const end = cells[cells.length - 1]!;
    if (end.x !== from.x || end.y !== from.y) throw new ToolError('patrol.directions 는 출발 칸으로 돌아오는 닫힌 경로여야 합니다(예: right,right,left,left).', { code: 'unsafe-patrol' });
    if (!free(cells)) throw new ToolError('순찰 경로가 다른 이벤트 칸과 겹칩니다.', { code: 'unsafe-patrol' });
    return { dirs, cells };
  }
  const length = spec.length === undefined ? 3 : Number(spec.length);
  if (!Number.isInteger(length) || length < 1 || length > 8) throw new ToolError('patrol.length 는 1..8 칸입니다(왕복 직선).', { code: 'invalid-args' });
  const axis = spec.axis === undefined ? 'any' : spec.axis;
  if (axis !== 'any' && axis !== 'horizontal' && axis !== 'vertical') throw new ToolError('patrol.axis 는 horizontal|vertical 입니다.', { code: 'invalid-args' });
  const candidates: Dir[] = axis === 'horizontal' ? ['right', 'left'] : axis === 'vertical' ? ['down', 'up'] : ['right', 'left', 'down', 'up'];
  for (const out of candidates) {
    const dirs: Dir[] = [...Array<Dir>(length).fill(out), ...Array<Dir>(length).fill(OPPOSITE[out])];
    const cells = walkRoute(project, map, from, dirs);
    if (cells && free(cells)) return { dirs, cells };
  }
  throw new ToolError(`(${from.x}, ${from.y}) 에서 ${length}칸 왕복할 직선 통로가 없습니다 — patrol.length 를 줄이거나 get_map_region 으로 넓은 바닥에 다시 놓으세요.`, { code: 'unsafe-patrol' });
}

function fieldEnemyPages(input: {
  id: string; troopId: string; graphic: EventPageGraphic;
  clearSwitchId: string; movement: EventPage['movement']; alert: (typeof ALERTS)[number]; canEscape: boolean; respawnSec: number;
  appearSwitchId?: string; vanishSwitchId?: string;
  footprint?: CharacterFootprint; passRows?: number;
}): EventPage[] {
  const { id } = input;
  const bodyShape = input.footprint ? { footprint: input.footprint, ...(input.passRows !== undefined ? { passRows: input.passRows } : {}) } : {};
  // 경보형: appearSwitchId 가 켜지기 전엔 없는 자리(빈 첫 페이지), vanishSwitchId 가 켜지면 다시 없다(마지막 페이지가 이긴다).
  const appear: Condition[] = input.appearSwitchId ? [{ kind: 'switch', switchId: input.appearSwitchId, value: true }] : [];
  const absent = (pageId: string, name: string, conditions: Condition[]): EventPage => ({
    id: pageId, name, conditions, graphic: { transparent: true }, trigger: { kind: 'parallel' }, priority: 'below', overlapForbidden: false,
    animationType: 'fixedGraphic', movement: { type: 'fixed', speed: 3, frequency: 3 }, commands: [],
  });
  // 추격 적은 시야에 든 순간(movement.sightAlert)에 이미 놀람을 냈다 — 닿을 때 또 띄우지 않는다.
  const alertedOnSight = input.movement.sightAlert !== undefined;
  const fight: Command[] = [
    ...(input.alert === 'none' || alertedOnSight ? [] : [
      { kind: 'showEmote', target: { eventId: id }, emote: input.alert, durationMs: 600 } as Command,
      { kind: 'wait', ms: 520 } as Command,
    ]),
    { kind: 'battleProcessing', troopId: input.troopId, canEscape: input.canEscape, canLose: false },
    { kind: 'fork', condition: { kind: 'battleResult', result: 'victory' }, then: [{ kind: 'setSwitch', switchId: input.clearSwitchId, value: true }] },
    // 도망쳐도 적이 바로 옆에 서 있다 — 기절 페이지(self switch B)가 몇 초 접촉을 끈다. 안 그러면 도망 직후 같은 전투가 다시 열린다.
    ...(input.canEscape ? [{ kind: 'fork', condition: { kind: 'battleResult', result: 'escape' }, then: [{ kind: 'setSelfSwitch', key: 'B', value: true }] } as Command] : []),
  ];
  return [
    ...(input.appearSwitchId ? [absent(`${id}_waiting`, '경보 전(없음)', [])] : []),
    {
      id: `${id}_fight`, name: '필드 적', conditions: [...appear], graphic: structuredClone(input.graphic),
      ...bodyShape,
      trigger: { kind: 'eventTouch' }, priority: 'same', overlapForbidden: true, animationType: input.movement.type === 'fixed' ? 'fixedGraphic' : 'normal',
      movement: input.movement, commands: fight,
    },
    // 도망 불가 전투(보스·수호자)에는 숨 고르기 페이지를 켤 곳이 없다 — 남기면 「셀프 스위치 B 를 켜는 곳이 없다」 경고가 된다.
    ...(input.canEscape ? [{
      id: `${id}_stun`, name: '도망 뒤 숨 고르기', conditions: [...appear, { kind: 'selfSwitch', key: 'B', value: true }], graphic: structuredClone(input.graphic),
      ...bodyShape,
      trigger: { kind: 'parallel' }, priority: 'same', overlapForbidden: true, animationType: 'fixedGraphic',
      movement: { type: 'fixed', speed: 3, frequency: 3 },
      commands: [{ kind: 'wait', ms: STUN_MS }, { kind: 'setSelfSwitch', key: 'B', value: false }],
    } satisfies EventPage] : []),
    {
      id: `${id}_cleared`, name: '쓰러진 자리', conditions: [{ kind: 'switch', switchId: input.clearSwitchId, value: true }], graphic: { transparent: true },
      // action 이면 쓰러진 자리 곁에 「Z 조사」 안내가 남는다(2026-10-14 런타임 QA) — 아무것도 안 하는 병렬 페이지로 둔다.
      trigger: { kind: 'parallel' }, priority: 'below', overlapForbidden: false, animationType: 'fixedGraphic',
      movement: { type: 'fixed', speed: 3, frequency: 3 },
      commands: input.respawnSec > 0 ? [{ kind: 'wait', ms: Math.round(input.respawnSec * 1000) }, { kind: 'setSwitch', switchId: input.clearSwitchId, value: false }] : [],
    },
    ...(input.vanishSwitchId ? [absent(`${id}_gone`, '물러남(없음)', [{ kind: 'switch', switchId: input.vanishSwitchId, value: true }])] : []),
  ];
}

/** 필드 적 이벤트의 종족 — 이벤트 이름·적 그룹 이름·선두 적 이름·그림으로 «다가오는 방식» 기본값을 고른다. */
export function inferFieldApproachStyle(project: Project, event: GameEvent): FieldApproachStyle {
  const troopIds = (event.pages ?? []).flatMap((page) => page.commands.flatMap((c) => c.kind === 'battleProcessing' ? [String((c as { troopId?: unknown }).troopId ?? '')] : []));
  const hints: string[] = [event.name ?? '', event.id];
  for (const troopId of troopIds) {
    const troop = project.database.troops.find((entry) => entry.id === troopId);
    if (!troop) continue;
    hints.push(troop.id, troop.name ?? '');
    for (const enemyId of troop.enemyIds) {
      const enemy = project.database.enemies.find((entry) => entry.id === enemyId);
      if (enemy) hints.push(enemy.id, enemy.name ?? '', String((enemy as { monsterResourceId?: string }).monsterResourceId ?? ''));
    }
  }
  return defaultFieldApproachStyle(...hints);
}

/** 'auto' 면 종족으로, 아니면 그 값. 모르는 값은 오류. */
function resolveApproachArg(project: Project, event: GameEvent, raw: unknown): FieldApproachStyle | undefined {
  if (raw === undefined) return undefined;
  if (raw === 'auto') return inferFieldApproachStyle(project, event);
  if (!isFieldApproachStyle(raw)) throw new ToolError(`approachStyle 은 auto|${FIELD_APPROACH_STYLES.join('|')} 입니다.`, { code: 'invalid-args' });
  return raw;
}

const APPROACH_STYLE_SCHEMA = {
  type: 'string', enum: ['auto', ...FIELD_APPROACH_STYLES],
  description: '추격할 때 다가오는 방식 — dash 질주(늑대·짐승: 쉬지 않고, 덮치기는 훨씬 빠르게) · pounce 웅크렸다 두 칸 아치 도약(거미) · hop 통통 튀기(슬라임) · swoop 좌우로 흔들리며 들쭉날쭉 날아듦(박쥐·새) · lumber 느릿하지만 쉬지 않고 멀리까지 쫓음(골렘·거인) · float 둥실 부유(유령) · slither S자로 기어 옴(뱀) · walk 기본 걷기. auto = 적 이름·그룹으로 종족을 읽어 고른다',
} as const;

export interface FieldEnemyChaseOptions {
  /** 시야 칸(2..12, 기본 5). 저작 값 그대로 쓴다 — 입구에서 들어서자마자 덮치지 않는 것은 런타임 도착 보호가 맡는다. */
  readonly sightRange?: number;
  /** cone = 앞쪽 90° 부채꼴(이벤트 시선 조건 eventSeesPlayer 와 같은 판정, 기본) · any = 사방. */
  readonly vision?: 'any' | 'cone';
  /** 추격 걸음(기본 fast). 순찰은 걸음마다 두 박자 쉬어 추격보다 눈에 띄게 느리다. */
  readonly pace?: Pace;
  readonly alert?: Exclude<(typeof ALERTS)[number], 'none'>;
  /** 시야에서 놓친 뒤 마지막 목격 자리를 뒤지는 시간(기본 2500ms) — 그 뒤 출발 칸으로 돌아가 다시 순찰한다. */
  readonly searchMs?: number;
  /** 발견 직후 덮치기 칸 수(0 = 없음, 기본 0). 그 칸들은 lungeSpeed 랭크로 쉬지 않고 달려든다. */
  readonly lungeSteps?: number;
  /** 덮치기 걸음 랭크(1~7, 기본 6 = 주인공 걷기와 같은 160ms/칸, 7 = 80ms/칸). */
  readonly lungeSpeed?: number;
  /** 다가오는 방식. 'auto' = 종족으로. 생략하면 이미 있던 방식을 그대로 둔다. */
  readonly approachStyle?: FieldApproachStyle | 'auto';
}

/**
 * 이미 놓인 보이는 적(place_field_enemy 의 「필드 적」 페이지)을 「보면 달려드는」 적으로 바꾼다 — 다시 쓸 수 있는 묶음.
 * 시야(부채꼴·벽 가림)에 들면 머리 위 느낌표 → 순찰보다 빠른 걸음으로 쫓아와 닿으면 전투, 놓치면 잠깐 뒤지다 돌아가 순찰을 잇는다.
 * 순찰 경로(custom route)는 그대로 살려 시야 밖 걸음으로 쓴다. 필드 적 페이지가 없으면 바꾸지 않는다.
 */
export function makeFieldEnemyChase(project: Project, _map: GameMap, event: GameEvent, options: FieldEnemyChaseOptions = {}): { ok: boolean; reason?: string; sightRange?: number } {
  const fight = (event.pages ?? []).find((page) => page.trigger.kind === 'eventTouch' && page.commands.some((c) => c.kind === 'battleProcessing'));
  if (!fight) return { ok: false, reason: 'not-field-enemy' };
  const dirs = (fight.movement.route?.moves ?? []).flatMap((move) => {
    const rec = move as { kind?: string; dir?: unknown };
    return rec.kind === 'move' && isDir(rec.dir) ? [rec.dir] : [];
  });
  // 입구 가까운 추격자의 시야를 여기서 깎지 않는다 — 들어서자마자 덮치는 것은 런타임 도착 보호(@/player/chaseSpawnGrace)가 막는다.
  // 예전에는 시야를 영구히 줄여, 입구 곁을 지키는 경비가 바로 곁을 지나는 주인공도 못 봤다(2026-10-31 폴른 스타 B2·B6).
  const range = Math.max(2, Math.min(12, Math.round(options.sightRange ?? 5)));
  const pace = CHASE_PACE[options.pace ?? 'fast'];
  const approachStyle = options.approachStyle === undefined ? fight.movement.approachStyle
    : options.approachStyle === 'auto' ? inferFieldApproachStyle(project, event) : options.approachStyle;
  fight.movement = {
    type: 'chase', speed: pace.speed, frequency: pace.frequency, sightRange: range, giveUpRange: range + 4, pathfind: true,
    sight: { range, lineOfSight: true, facing: options.vision ?? 'cone' },
    pursuit: { scope: 'map', doorDelayMs: 0, searchMs: options.searchMs ?? SEARCH_BEFORE_RETURN_MS, onLost: 'return' },
    ...(dirs.length ? { route: { repeat: true, skippable: false, moves: dirs.flatMap((dir) => [{ kind: 'move' as const, dir }, { kind: 'wait' as const }, { kind: 'wait' as const }]) } } : {}),
    sightAlert: { emote: options.alert ?? 'exclamation', holdMs: ALERT_HOLD_MS },
    ...(options.lungeSteps && options.lungeSteps > 0
      ? { chaseLunge: { steps: Math.max(1, Math.min(8, Math.round(options.lungeSteps))), speed: Math.max(1, Math.min(7, Math.round(options.lungeSpeed ?? 6))) } }
      : {}),
    ...(approachStyle && approachStyle !== 'walk' ? { approachStyle } : {}),
  };
  fight.animationType = 'normal';
  // 시야에 든 순간 이미 놀람을 냈다 — 닿을 때 또 띄우지 않는다(fieldEnemyPages 와 같은 규칙).
  if (fight.commands[0]?.kind === 'showEmote' && fight.commands[1]?.kind === 'wait') fight.commands.splice(0, 2);
  return { ok: true, sightRange: range };
}


/** 시야·추격 조율 — place_field_enemy·tune_field_enemies·set_field_detection 이 같이 쓰는 일반 인자. */
export interface FieldDetectionTuning {
  /** 시야(칸, 2..12). */
  readonly sightRange?: number;
  /** 부채꼴 각(30..180°, 기본 90). 주면 시야 모양이 cone 이 된다. */
  readonly coneDegrees?: number;
  /** 쫓는 동안 한 칸에 드는 시간(90..3000ms). 주인공 걷기 = 160 — 그보다 작으면 주인공보다 빠르고 12칸마다 숨을 고른다. */
  readonly chaseStepMs?: number;
  /** 알아챈 순간 말풍선을 띄우고 멈추는 시간(0..3000ms). 짧을수록 빨리 덤빈다. */
  readonly alertMs?: number;
  /** 놓친 뒤 마지막 목격 자리를 뒤지는 시간(0..20000ms) — 추격 기억. */
  readonly searchMs?: number;
  /** 이만큼(칸) 멀어지면 포기(시야+1..30). */
  readonly giveUpRange?: number;
  /** 발견하면 놀람 뒤 주인공보다 빠르게(rushStepMs, 기본 110ms/칸) 쉬지 않고 rushSteps 칸(기본 10) 달려와 덮친다. 그 뒤는 지쳐 chaseStepMs 로. */
  readonly rush?: boolean;
  readonly rushStepMs?: number;
  readonly rushSteps?: number;
  /** true 면 사방을 본다(부채꼴·앞만 보기 해제). 트인 들판의 매복꾼. */
  readonly allRound?: boolean;
  /** false 면 벽·기물이 시선을 가리지 않는다(시야 칸 수 안이면 본다). 트인 들판·유령. */
  readonly lineOfSight?: boolean;
  /** 추격 성격(@/project/chaseBrain). auto 는 저장하지 않는다(생략 = 다가오는 방식으로). */
  readonly brain?: ChaseBrain;
  /** none = 알아챔 「!」·숨 고르기 땀 말풍선을 끈다(멈춤은 남는다, 호러). default = 되돌린다. */
  readonly emotes?: 'none' | 'default';
  /** 걸을 때 발소리. se 가 빈 문자열이면 도구가 공포 기본 발소리를 만들어 채운다. false = 끈다. */
  readonly footsteps?: EventFootsteps | false;
}

export const FIELD_DETECTION_SCHEMA: Record<string, JsonSchema> = {
  sightRange: { type: 'integer', description: '시야(칸, 2..12). 넓을수록 멀리서 알아본다' },
  coneDegrees: { type: 'integer', description: '시야 부채꼴 각(30..180°, 기본 90). 주면 앞쪽 부채꼴 시야가 된다 — 120~150 이면 곁눈으로도 본다(경계병)' },
  chaseStepMs: { type: 'integer', description: '쫓는 동안 한 칸에 드는 시간(90..3000ms). 주인공 걷기 = 160, 보통 추격(pace normal) ≈ 218, fast ≈ 127. 작을수록 빨리 다가온다(다가오는 방식의 몸짓은 남는다). 160 보다 작으면 주인공보다 빨라 12칸 달릴 때마다 숨을 고른다 — 맵에 시야를 끊는 벽·엄폐·숨는 곳을 둘 것' },
  alertMs: { type: 'integer', description: '알아챈 순간 느낌표를 띄우고 멈추는 시간(0..3000ms, 기본 300). 짧을수록 빨리 덤빈다' },
  searchMs: { type: 'integer', description: '놓친 뒤 마지막으로 본 자리와 달아난 방향을 뒤지는 시간(0..20000ms, 기본 3500) — 추격 기억' },
  giveUpRange: { type: 'integer', description: '이만큼(칸) 멀어지면 포기하고 돌아간다(시야+1..30)' },
  rush: { type: 'boolean', description: 'true 면 알아챈 뒤 주인공(160ms/칸)보다 빠르게 쉬지 않고 달려와 바로 전투를 건다 — 경비병·사냥꾼 몬스터. 피하려면 시야에 들지 말아야 한다(엄폐·그늘 길을 맵에 둘 것). rushSteps 칸을 달린 뒤에는 지쳐 chaseStepMs 로 떨어진다' },
  rushStepMs: { type: 'integer', description: 'rush 돌진 한 칸 시간(30..150ms, 기본 110). 주인공 걷기 160. 30~60 은 「매복 — 보자마자 순식간에 덮친다」' },
  rushSteps: { type: 'integer', description: 'rush 로 달리는 칸 수(1..30, 기본 10). 그 뒤 지친다 — 놓쳤다 다시 보면 새로 센다' },
  allRound: { type: 'boolean', description: 'true 면 사방을 본다 — 부채꼴·앞만 보기를 끄고 뒤·옆도 알아챈다(트인 들판의 매복꾼·유령). false 면 앞쪽 부채꼴로 되돌린다' },
  lineOfSight: { type: 'boolean', description: 'false 면 벽·나무·바위가 시선을 가리지 않는다(시야 칸 안이면 무조건 본다 — 트인 들판·유령). 기본 true(가린다)' },
  emotes: { type: 'string', enum: ['none', 'default'], description: 'none = 알아챈 순간의 「!」 와 숨 고를 때 땀 말풍선을 띄우지 않는다(멈춤·숨 고르기 자체는 남는다). 호러에서 말풍선은 만화처럼 보여 첫 발각이 웃음이 된다. default = 다시 띄운다' },
  footsteps: { type: 'object', description: '걸을 때 발소리 — 주인공과 걸음 거리로 커지고(벽 너머는 돌아가는 길) 좌우로 갈린다. 소리로 거리를 재는 호러 순찰에. {se?(효과음 id, 생략 = 공포 기본 구두 발소리를 만든다), everySteps?(기본 2), radius?(칸, 기본 10), volume?(0..1)}. {off:true} 면 끈다(유령·발소리 없는 추격자)', properties: { se: { type: 'string' }, everySteps: { type: 'integer' }, radius: { type: 'integer' }, volume: { type: 'number' }, off: { type: 'boolean', description: 'true 면 발소리를 뗀다' } } },
  brain: { type: 'string', enum: [...CHASE_BRAINS], description: '추격 성격 — auto(기본: 다가오는 방식으로 고름)·smart 발소리(걷기 3칸·달리기 8칸)를 사방으로 듣고 앞질러 막고 여럿이면 감쌈·beast 시야 +3칸·앞쪽 반원으로 멀리서 알아채고 곧장 돌진(짐승)·knight 160° 경계로 넓게 보고 혼자서도 길목을 막고 여럿이면 포위(기사·경비)·ghost 벽을 통과하고 벽 너머도 봄(유령)·classic 예전 방식(시야로만, 느낌표에서 멈춤). 모든 성격은 닿으면(옆·대각) 바로 전투, 레버·스위치 소리를 들으면 와서 뒤진다' },
};

const intIn = (value: unknown, lo: number, hi: number, name: string): number | undefined => {
  if (value === undefined || value === null) return undefined;
  const n = Number(value);
  if (!Number.isFinite(n) || n < lo || n > hi) throw new ToolError(`${name} 는 ${lo}..${hi} 입니다.`, { code: 'invalid-args' });
  return Math.round(n);
};

/** 도구 인자에서 조율 값을 읽는다(범위 밖이면 거절). */
export function readFieldDetectionArgs(args: Record<string, unknown>): FieldDetectionTuning {
  const out: { -readonly [K in keyof FieldDetectionTuning]: FieldDetectionTuning[K] } = {};
  const sight = intIn(args.sightRange, 2, 12, 'sightRange'); if (sight !== undefined) out.sightRange = sight;
  const cone = intIn(args.coneDegrees, 30, 180, 'coneDegrees'); if (cone !== undefined) out.coneDegrees = cone;
  const step = intIn(args.chaseStepMs, CHASE_STEP_MIN_MS, CHASE_STEP_MAX_MS, 'chaseStepMs'); if (step !== undefined) out.chaseStepMs = step;
  const alert = intIn(args.alertMs, 0, 3000, 'alertMs'); if (alert !== undefined) out.alertMs = alert;
  const search = intIn(args.searchMs, 0, 20000, 'searchMs'); if (search !== undefined) out.searchMs = search;
  const give = intIn(args.giveUpRange, 3, 30, 'giveUpRange'); if (give !== undefined) out.giveUpRange = give;
  if (args.rush !== undefined && args.rush !== null) {
    if (typeof args.rush !== 'boolean') throw new ToolError('rush 는 true/false 입니다.', { code: 'invalid-args' });
    out.rush = args.rush;
  }
  const rushMs = intIn(args.rushStepMs, 30, 150, 'rushStepMs'); if (rushMs !== undefined) out.rushStepMs = rushMs;
  const rushN = intIn(args.rushSteps, 1, 30, 'rushSteps'); if (rushN !== undefined) out.rushSteps = rushN;
  if (args.brain !== undefined && args.brain !== null) {
    if (!isChaseBrain(args.brain)) throw new ToolError(`brain 은 ${CHASE_BRAINS.join('|')} 입니다.`, { code: 'invalid-args' });
    out.brain = args.brain;
  }
  if (args.emotes !== undefined && args.emotes !== null) {
    if (args.emotes !== 'none' && args.emotes !== 'default') throw new ToolError('emotes 는 none|default 입니다.', { code: 'invalid-args' });
    out.emotes = args.emotes;
  }
  if (args.footsteps !== undefined && args.footsteps !== null) out.footsteps = readFootstepsArg(args.footsteps);
  for (const key of ['allRound', 'lineOfSight'] as const) {
    if (args[key] === undefined || args[key] === null) continue;
    if (typeof args[key] !== 'boolean') throw new ToolError(`${key} 는 true/false 입니다.`, { code: 'invalid-args' });
    out[key] = args[key] as boolean;
  }
  return out;
}

/** 추격 박자(ms/칸) → 걸음 랭크(한 칸 미끄러지는 시간)와 칸 사이 쉼. 걸음은 박자에서 쉼 80ms 를 뺀 것 이하의 가장 느린 랭크. */
export function chaseStepTiming(stepMs: number): { speed: number; moveIntervalMs: number } {
  const ms = Math.max(CHASE_STEP_MIN_MS, Math.min(CHASE_STEP_MAX_MS, Math.round(stepMs)));
  let speed = 7;
  for (let rank = 1; rank <= 7; rank += 1) if (npcMoveDurationMs(rank) <= ms - 80) { speed = rank; break; }
  return { speed, moveIntervalMs: Math.max(80, ms - npcMoveDurationMs(speed)) };
}

/**
 * 순찰 한 칸 시간(ms)에 가장 가까운 걸음 빠르기(speed 1~7). 같은 거리면 느린 쪽 — 잠입에서 순찰이 몰래 빨라지지 않게.
 * 런타임은 이어지는 순찰 걸음을 칸 사이에 서지 않고 잇는다(playSceneAutonomous patrolStepChains) — 한 칸 = 걸음 그림 시간.
 */
export function patrolWalkSpeed(patrolMs: number): number {
  let best = 1;
  for (let rank = 1; rank <= 7; rank += 1) {
    // 같은 거리면 앞(느린 쪽)을 둔다.
    if (Math.abs(npcMoveDurationMs(rank) - patrolMs) < Math.abs(npcMoveDurationMs(best) - patrolMs)) best = rank;
  }
  return best;
}

/**
 * 추격 페이지의 시야·박자·놀람·기억을 바꾼다(나머지는 그대로). 순찰 경로가 있으면 칸 사이 쉼을 늘려 순찰 걸음은 예전 빠르기를 지킨다
 * — 추격만 빨라지고 시야 밖 순찰이 같이 빨라지지 않게.
 */
export function applyFieldDetection(movement: EventPageMovement, tuning: FieldDetectionTuning): EventPageMovement {
  const next: EventPageMovement = { ...movement };
  if (tuning.sightRange !== undefined) {
    next.sightRange = tuning.sightRange;
    next.sight = { ...(next.sight ?? { range: tuning.sightRange, lineOfSight: true, facing: 'cone' }), range: tuning.sightRange };
    if (tuning.giveUpRange === undefined) next.giveUpRange = Math.max(next.giveUpRange ?? 0, tuning.sightRange + 4);
  }
  if (tuning.coneDegrees !== undefined) {
    const range = next.sight?.range ?? next.sightRange ?? 5;
    next.sight = { ...(next.sight ?? { range, lineOfSight: true, facing: 'cone' }), facing: 'cone', coneDegrees: tuning.coneDegrees };
  }
  if (tuning.chaseStepMs !== undefined) {
    const before = { duration: npcMoveDurationMs(next.speed), interval: npcPageMoveIntervalMs(next) };
    const timing = chaseStepTiming(tuning.chaseStepMs);
    next.speed = timing.speed;
    next.moveIntervalMs = timing.moveIntervalMs;
    next.chaseStepMs = Math.max(CHASE_STEP_MIN_MS, Math.min(CHASE_STEP_MAX_MS, Math.round(tuning.chaseStepMs)));
    const moves = next.route?.moves ?? [];
    const steps = moves.filter((m) => (m as { kind?: string }).kind === 'move').length;
    // 걸음 박자 = 걸음 바로 뒤의 쉼. 그 밖의 쉼(들를 칸에서 멈춰 서기·고개 돌리기 사이, make_chase_scene patrol.pauseBeats)은
    // 멈춤이라 같은 시간만큼 새 박자로 옮긴다 — 예전엔 쉼을 다 지워 순찰이 끝에서 멈추지 않고 곧장 돌아섰다(2026-10-29 막사 잠입).
    const stepWaits = moves.filter((m, i) => (m as { kind?: string }).kind === 'wait' && (moves[i - 1] as { kind?: string } | undefined)?.kind === 'move').length;
    if (next.route && steps > 0) {
      // 순찰 한 칸은 예전 빠르기 그대로, 칸 사이에 서지 않고 그 시간 동안 걷는다. 예전엔 추격 박자에 맞춘 빠른 걸음(80ms) 뒤에
      // 쉼을 여럿 붙여 빠르기를 맞췄다 — 칸마다 휙 옮겨 가 0.3초씩 서는 「걸음마다 오래 쉬는 순찰」이었다(폴른 스타 B1 막사, 2026-11-04 실측
      // 걸음 80ms·섬 320ms). 이제 걸음 뒤 쉼을 빼고 걸음 그림 시간(speed)을 순찰 한 칸으로 둔다. 쫓는 빠르기는 chaseStepMs 가 따로 정한다
      // (런타임은 쫓을 때 chaseStepMs 로 미끄러진다). 예전 런타임 한 칸 = 걸음 그림 + 명령마다 결정 간격 한 번(걸음 자신 + 걸음 뒤 쉼들).
      const patrolMs = before.duration + (1 + stepWaits / steps) * before.interval;
      next.speed = patrolWalkSpeed(patrolMs);
      const perPause = Math.max(1, Math.round(before.interval / timing.moveIntervalMs));
      const rebuilt: typeof moves = [];
      let stepBeat = false;
      for (const m of moves) {
        const kind = (m as { kind?: string }).kind;
        if (kind === 'wait') {
          if (stepBeat) { stepBeat = false; continue; }
          for (let i = 0; i < perPause; i += 1) rebuilt.push({ kind: 'wait' } as (typeof moves)[number]);
          continue;
        }
        rebuilt.push(m);
        stepBeat = kind === 'move';
      }
      next.route = { ...next.route, moves: rebuilt };
    }
  }
  if (tuning.alertMs !== undefined) {
    if (tuning.alertMs === 0 && next.sightAlert) next.sightAlert = { ...next.sightAlert, holdMs: 0 };
    else if (tuning.alertMs > 0) next.sightAlert = { emote: next.sightAlert ? next.sightAlert.emote : 'exclamation', holdMs: tuning.alertMs };
  }
  if (tuning.searchMs !== undefined) {
    next.pursuit = { ...(next.pursuit ?? { scope: 'map', doorDelayMs: 0, onLost: 'return' }), searchMs: tuning.searchMs } as NonNullable<EventPageMovement['pursuit']>;
  }
  if (tuning.giveUpRange !== undefined) next.giveUpRange = Math.max((next.sightRange ?? next.sight?.range ?? 2) + 1, tuning.giveUpRange);
  if (tuning.allRound !== undefined || tuning.lineOfSight !== undefined) {
    const base = next.sight ?? { range: next.sightRange ?? 5, lineOfSight: true, facing: 'cone' as const };
    next.sight = {
      ...base,
      ...(tuning.lineOfSight !== undefined ? { lineOfSight: tuning.lineOfSight } : {}),
      ...(tuning.allRound === true ? { facing: 'any' as const } : tuning.allRound === false ? { facing: 'cone' as const } : {}),
    };
    if (tuning.allRound === true) delete (next.sight as { coneDegrees?: number }).coneDegrees;
  }
  if (tuning.emotes === 'none') {
    if (next.sightAlert) next.sightAlert = { ...next.sightAlert, emote: null };
    next.quietBreath = true;
  } else if (tuning.emotes === 'default') {
    if (next.sightAlert && next.sightAlert.emote === null) next.sightAlert = { ...next.sightAlert, emote: 'exclamation' };
    delete next.quietBreath;
  }
  if (tuning.footsteps === false) delete next.footsteps;
  else if (tuning.footsteps) next.footsteps = tuning.footsteps;
  if (tuning.brain === 'auto') delete next.chaseBrain;
  else if (tuning.brain !== undefined) next.chaseBrain = tuning.brain;
  if (tuning.rush === true) next.chaseLunge = { steps: tuning.rushSteps ?? RUSH_STEPS, speed: 7, stepMs: tuning.rushStepMs ?? RUSH_STEP_MS };
  else if (tuning.rush === false && next.chaseLunge?.stepMs !== undefined) delete next.chaseLunge;
  return next;
}

/** rush 기본 — 10칸을 110ms/칸(주인공 160 보다 빠르게)으로 달린 뒤 지친다. 놓쳤다 다시 보면 새로 센다. */
const RUSH_STEPS = 10;
const RUSH_STEP_MS = 110;

const schema = (properties: Record<string, JsonSchema>, required: string[]): JsonSchema => ({ type: 'object', additionalProperties: false, properties, required });

export const FIELD_ENEMY_TOOLS: readonly ToolDefinition[] = [
  {
    name: 'place_field_enemy',
    mode: 'write',
    // graphic 이 빈 칸뿐이거나 query 만 있으면 도구가 전투 그림에서 고른다(아래 run) — 모델이 고른 칩이 아니다.
    choosesOwnGraphic: (args) => { const spec = graphicSpecArg(args.graphic); return !spec || (Object.keys(spec).length === 1 && "query" in spec); },
    description:
      '필드 맵에 「보이는 적」(심볼 인카운터, 크로노 트리거·FF 심볼식) 한 마리를 놓는다. 걸어 다니는 적에게 닿으면 그 자리에서 전투가 열리고, 이기면 사라지며 맵을 나갔다 들어와도 그대로 사라져 있다(승리 스위치). 패배는 기존 게임 오버 경로, 도망치면 몇 초 기절해 같은 전투가 바로 다시 열리지 않는다. 느낌표(alert)는 chase 는 시야에 든 순간, stationary·patrol 은 닿기 직전에 뜬다. ' +
      'behavior: stationary=제자리 보초(주인공이 닿거나 부딪히면 전투) · patrol=닫힌 왕복 순찰(patrol.length 칸 직선 또는 patrol.directions 닫힌 경로) · chase=시야(sightRange 칸, 벽 가림) 안에 들면 머리 위 느낌표(alert)와 짧은 멈춤 뒤 쫓아오고, 놓치면 마지막 목격 자리를 잠깐 뒤진 뒤 원래 자리로 돌아간다. chase 에 patrol 을 같이 주면 시야 밖에서는 순찰하다 시야에 들면 쫓고 놓치면 돌아와 다시 순찰한다. 쫓는 동안은 쉬지 않고 길을 찾아 돌아오며, 주인공 진행 방향을 앞질러 막고 여럿이면 갈라져 감싼다. pace 기본 normal(≈218ms/칸, 주인공 걷기 160 보다 조금 느림), fast 는 주인공보다 빠르고 12칸마다 숨을 고른다 — 피하는 수단은 시야를 끊는 벽·엄폐·문·숨는 곳·숨 고를 때 달아나기다(rush:true 면 알아챈 뒤 더 빠르게 달려와 바로 덮친다 — 경비병·사냥꾼). ' +
      '던전 층·들판·길목에서 「몬스터가 돌아다닌다/눈에 보이는 적/피하거나 선제」 요청의 정본 — 한 마리씩 의도한 자리에 놓고 필요한 만큼 여러 번 호출한다(보통 한 맵 3~6마리, 서로 다른 troopId·behavior 로). ' +
      '필드 그림은 **전투 그림이 정본**: 적 그룹 선두 적의 monsterResourceId 와 같은 종류의 charset 을 자동으로 고른다(슬라임→슬라임 칩, 해골→해골 칩). 대응하는 걷기 칩이 없는 종(박쥐·늑대·거미 등)은 **전투에 서는 같은 도트 그림을 정지 심볼로 그대로** 쓴다(다른 그림으로 대체하지 않는다). 전투 그림(monsterResourceId)이 아예 없는 적만 거절한다. ' +
      '쓰지 말 것: 마을·실내 생활 공간(마을 맵은 거부됨), 보스방·이야기 전투(place_battle_blocker 로 조사 전투 + upsert_troop_battle_page), 걸을 때마다 무작위로 터지는 랜덤 인카운터(set_encounter_table), 구역 전체에 리스폰하는 사냥터(make_hunting_ground). 출입구·시작점·표지 2칸 안과 도달 불가 칸은 거부한다. chase 시야는 준 값 그대로다(입구 곁 경비도 깎지 않는다) — 주인공이 맵에 막 들어선 직후(3초, 또는 도착 칸에서 3칸 걸어 나갈 때까지)는 런타임이 추격자가 새로 알아채지 못하게 막으므로 입구를 지키는 경비를 시야 안에 둬도 들어서자마자 덮치지 않고, 그 뒤 곁을 지나면 본다. ' +
      '전투 방향 보정(적 등 뒤 접촉=선제, 등을 잡히면 기습)은 set_project_settings battle.formationRoll:true 를 켜야 적용된다. 그림은 생략하면 적 그룹 선두 몬스터 이름으로 기존 도트를 찾는다(새 그림·생성 인물 금지).',
    parameters: schema({
      mapId: { type: 'string' },
      x: { type: 'integer' },
      y: { type: 'integer' },
      troopId: { type: 'string', description: '데이터베이스 적 그룹 id(없으면 upsert_troop 으로 먼저 만든다). 생략하고 graphic 만 주면 그 그림과 같은 종류의 적 그룹을 고른다' },
      behavior: { type: 'string', enum: [...BEHAVIORS], description: '기본 stationary' },
      patrol: { type: 'object', description: 'behavior:patrol 또는 chase(순찰+추격) 일 때. {length?:1..8 칸 왕복(기본 3), axis?:horizontal|vertical} 또는 {directions:[up|down|left|right..]} 출발 칸으로 돌아오는 닫힌 경로', properties: { length: { type: 'integer' }, axis: { type: 'string', enum: ['horizontal', 'vertical'] }, directions: { type: 'array', items: { type: 'string', enum: ['up', 'down', 'left', 'right'] } } } },
      sightRange: { type: 'integer', description: 'behavior:chase 시야(칸, 2..12, 기본 4). 이 안에서 벽에 안 가리면 쫓는다' },
      coneDegrees: FIELD_DETECTION_SCHEMA.coneDegrees!, chaseStepMs: FIELD_DETECTION_SCHEMA.chaseStepMs!, alertMs: FIELD_DETECTION_SCHEMA.alertMs!, searchMs: FIELD_DETECTION_SCHEMA.searchMs!, rush: FIELD_DETECTION_SCHEMA.rush!, rushStepMs: FIELD_DETECTION_SCHEMA.rushStepMs!, rushSteps: FIELD_DETECTION_SCHEMA.rushSteps!, brain: FIELD_DETECTION_SCHEMA.brain!,
      vision: { type: 'string', enum: ['any', 'cone'], description: "behavior:chase 시야 모양. any(기본)=사방, cone=바라보는 방향 앞 부채꼴만(등 뒤로 몰래 지나가면 못 본다)" },
      giveUpRange: { type: 'integer', description: 'behavior:chase 이만큼(칸) 멀어지면 포기하고 출발 칸으로 돌아간다(기본 시야+4, 시야+1..20)' },
      pace: { type: 'string', enum: [...PACES], description: '쫓는 동안 한 칸: slow ≈327ms · normal(기본) ≈218ms · fast ≈127ms(주인공 걷기 160 보다 빠름, 12칸마다 숨 고름)' },
      approachStyle: { ...APPROACH_STYLE_SCHEMA, description: 'behavior:chase 일 때 ' + APPROACH_STYLE_SCHEMA.description + '. 생략 = auto' },
      graphic: { ...GRAPHIC_SPEC_SCHEMA, description: '생략 시 적 그룹 선두 몬스터 이름으로 검색한 기존 도트' },
      alert: { type: 'string', enum: [...ALERTS], description: '머리 위 말풍선(chase=시야에 든 순간, 그 외=닿기 직전). 기본 exclamation, none 이면 말풍선 없이 바로' },
      canEscape: { type: 'boolean', description: '도망 가능 여부(기본 true). false 는 도망 불가 전투' },
      respawnSec: { type: 'integer', description: '0(기본)=한 번 이기면 영구 소멸. 양수면 그 맵에 머문 채 N초 뒤 같은 자리에 다시 나타난다' },
      clearSwitchId: { type: 'string', description: '승리 시 켜지는 스위치(생략 시 자동 생성). 퀘스트·문 조건으로 쓸 수 있다' },
      appearSwitchId: { type: 'string', description: '경보형 — 이 스위치가 켜져야 나타난다(그 전엔 없는 칸). 「들켰다! 기사들이 몰려온다」 같은 추격 장면: 이벤트가 스위치를 켜는 순간 이미 그 맵에 있는 주인공을 쫓는다. 주면 입구 시야 검사는 경고로 바뀐다(경보를 켜는 쪽이 장면을 책임진다)' },
      vanishSwitchId: { type: 'string', description: '이 스위치가 켜지면 사라진다(추격을 끝내는 안전 지점·도망 성공). appearSwitchId 와 같이 쓴다' },
      checkpointOnEntry: { type: 'boolean', description: '이 맵에 처음 들어선 자리에 진입 체크포인트를 둔다(맵당 하나). 이 적에게 져서 게임 오버가 되면 「다시 시작」이 타이틀 대신 그 자리에서, 진행·HP 회복한 채로 이어진다. 세게 맞춘 순찰·추격 적이 있는 맵에 준다' },
      factionId: { type: 'string', description: '진영(set_factions 로 정의한 id). 적대(태도 -1 이하) 진영의 보이는 적과 2칸 안에서 마주치면 맵 위에서 짧게 부딪히고 전력이 약한 쪽이 사라진다(맵에 다시 들어오면 돌아온다). 플레이어는 두 진영 모두에게 덮쳐진다. 생략 = 선두 적 레코드의 factionId(있고 정의된 진영일 때), 그것도 없으면 진영 싸움 없음' },
      name: { type: 'string', description: '선택 필드 적 이벤트 표시 이름' },
      id: { type: 'string' },
    }, ['mapId', 'x', 'y']),
    invalidArgsExample: { mapId: 'map_dungeon_1', x: 12, y: 8, troopId: 'troop_bat', behavior: 'chase', sightRange: 4, pace: 'normal' },
    run(draft: Project, args): ToolExecResult {
      const map = requireMap(draft, args.mapId as string);
      const x = Number(args.x), y = Number(args.y);
      if (!Number.isInteger(x) || !Number.isInteger(y) || !inMapBounds(map, x, y)) throw new ToolError(`필드 적 위치가 맵 밖입니다: (${String(args.x)}, ${String(args.y)})`, { code: 'field-enemy-out-of-bounds', mapId: map.id });
      // 필드 그림 ↔ 전투 적 일치(fieldEnemyGraphics.ts): 그림만 주고 troopId 를 생략하면 그 그림에 맞는 적 그룹을 고른다.
      const explicitGraphic = graphicSpecArg(args.graphic);
      let troopId = typeof args.troopId === 'string' ? args.troopId.trim() : '';
      let troopFromGraphic = false;
      let biomeSelectionNote: string | undefined;
      if (!troopId) {
        if (!explicitGraphic) throw new ToolError('troopId 또는 graphic 이 필요합니다.', { code: 'invalid-args' });
        const usedTroopsOnMap = new Set<string>();
        for (const ev of map.events ?? []) {
          for (const matchId of JSON.stringify(ev.pages ?? []).matchAll(/"troopId":"([^"]+)"/gu)) usedTroopsOnMap.add(matchId[1]!);
        }
        const isGenericQuery = Object.keys(explicitGraphic).length === 1
          && 'query' in explicitGraphic
          && isGenericMonsterGraphicQuery(String((explicitGraphic as { query: string }).query));
        if (isGenericQuery) {
          // 범용 "몬스터"/"monster" 질의 — 맵의 필드 바이옴(들판·숲·동굴·묘지·사막·설원·화산 등)에 어울리는 잡몹을 고른다.
          const biome = inferFieldBiome(draft, map);
          const hasFieldArt = (enemyId: string | undefined): boolean => {
            const e = enemyId ? draft.database.enemies.find((enemy) => enemy.id === enemyId) : undefined;
            const art = e?.monsterResourceId;
            return Boolean(art && (draft.assets.uploaded[art]?.kind === 'monster' || fieldGraphicForBattler(art) || isGeneratedMonsterSprite(art)));
          };
          const usedArtsOnMap = new Set<string>();
          for (const tid of usedTroopsOnMap) {
            const lead = leadEnemyOfTroop(draft, tid);
            if (lead) usedArtsOnMap.add(lead.monsterResourceId || lead.id);
          }

          // 1) 기존 트룹 중 보스가 아니고, 필드 그림이 있으며, 이 맵 바이옴에 맞는 트룹
          const existingMatching = rankFieldTroopsForBiome(
            draft,
            draft.database.troops
              .filter((entry) => !isBossLikeTroop(draft, entry) && hasFieldArt(entry.enemyIds[0]))
              .filter((entry) => biomeEnemyRank(leadEnemyOfTroop(draft, entry), biome) >= 0)
              .map((entry) => entry.id),
            biome,
            { excludeBoss: true, uniqueArt: true },
          );
          const freshExisting = existingMatching.filter((tid) => {
            if (usedTroopsOnMap.has(tid)) return false;
            const lead = leadEnemyOfTroop(draft, tid);
            const art = lead?.monsterResourceId || lead?.id || tid;
            return !usedArtsOnMap.has(art);
          });
          const freshNonSlimeExisting = freshExisting.filter((tid) => !isSlimeEnemy(leadEnemyOfTroop(draft, tid)));

          // 2) 바이옴 적합 기존 미사용 트룹이 없으면, 프로젝트 DB 적(106종) 중 이 바이옴에 어울리는 미사용 종으로 트룹을 자동 생성(시작 파티 세기 맞춤)
          const backdropForBiome = (b: FieldBiome): string =>
            b === 'forest' ? 'battle-scenery-forest'
              : b === 'cave' || b === 'crypt' || b === 'volcano' ? 'battle-scenery-cave'
                : b === 'snow' ? 'battle-scenery-snow'
                  : b === 'desert' ? 'battle-scenery-desert'
                    : 'battle-scenery-plains';

          let pickedTroopId: string | undefined;
          const seedStr = `${map.id}:${x},${y}:${map.events.length}`;
          let hash = 2166136261;
          for (let i = 0; i < seedStr.length; i += 1) {
            hash ^= seedStr.charCodeAt(i);
            hash = Math.imul(hash, 16777619);
          }

          if (freshNonSlimeExisting.length > 0) {
            const rawId = freshNonSlimeExisting[(hash >>> 0) % freshNonSlimeExisting.length]!;
            pickedTroopId = fitTroopCopy(draft, rawId, 'field') ?? rawId;
          } else {
            const dbCandidates = biomeEnemyCandidates(draft, biome).filter((enemy) => {
              if (!hasFieldArt(enemy.id)) return false;
              const art = enemy.monsterResourceId || enemy.id;
              return !usedArtsOnMap.has(art);
            });
            const nonSlimeDb = dbCandidates.filter((enemy) => !isSlimeEnemy(enemy));
            const enemyPool = nonSlimeDb.length > 0 ? nonSlimeDb : dbCandidates;
            if (enemyPool.length > 0) {
              const chosenEnemy = enemyPool[(hash >>> 0) % enemyPool.length]!;
              const tail = chosenEnemy.id.replace(/^enemy_/u, '');
              const baseTroopId = `troop_biome_${biome.replace(/-/gu, '_')}_${tail}`;
              if (!draft.database.troops.some((entry) => entry.id === baseTroopId)) {
                draft.database.troops.push({
                  id: baseTroopId,
                  name: chosenEnemy.name,
                  enemyIds: [chosenEnemy.id],
                  members: [{ enemyId: chosenEnemy.id, x: 88, y: 96, hidden: false }],
                  autoAlign: true,
                  uncapturable: false,
                  previewBackgroundResourceId: backdropForBiome(biome),
                  battleEventPages: [],
                });
              }
              pickedTroopId = fitTroopCopy(draft, baseTroopId, 'field') ?? baseTroopId;
            }
          }

          // 3) 그래도 없으면 기존 바이옴 트룹 재사용 → 마지막으로 프로젝트 내 모든 비보스 필드 트룹(보스 제외 유지 + 시작 파티 기준 보정)
          if (!pickedTroopId) {
            const allUsable = rankFieldTroopsForBiome(
              draft,
              draft.database.troops.filter((entry) => hasFieldArt(entry.enemyIds[0])).map((entry) => entry.id),
              biome,
              { excludeBoss: true, uniqueArt: true },
            );
            const fallbackPool = existingMatching.length > 0 ? existingMatching : allUsable;
            if (fallbackPool.length === 0) {
              throw new ToolError('필드에 배치할 수 있는 비보스 몬스터 적 그룹이 없습니다 — upsert_enemy·upsert_troop 으로 적 그룹을 먼저 만들거나 troopId 를 직접 지정하세요.', { code: 'troop-not-found', mapId: map.id });
            }
            const fallbackId = fallbackPool[(hash >>> 0) % fallbackPool.length]!;
            pickedTroopId = fitTroopCopy(draft, fallbackId, 'field') ?? fallbackId;
          }

          troopId = pickedTroopId;
          troopFromGraphic = true;
          biomeSelectionNote = `${FIELD_BIOME_SPECS[biome].label} 환경에 맞춰 '${draft.database.troops.find((e) => e.id === troopId)?.name ?? troopId}'(${troopId}) 선택`;
        } else {
          const wanted = resolveGraphic(explicitGraphic, { overrides: draft.charsetLabels, avoidKeys: usedCharsetGraphicKeysOnMap(map), seed: `${map.id}:${x},${y}` });
          const wantedKey = graphicCellKey(wanted);
          const [wantedTex, wantedIdxRaw] = wantedKey.split('#') as [string, string];
          const wantedSlot = Number(wantedIdxRaw);
          const giantSlugs = findGiantBossCharsetAsset(wantedTex) ? GIANT_BOSS_BATTLE_SLUGS[wantedSlot] : undefined;
          const matches = draft.database.troops.filter((entry) => {
            const leadEnemy = draft.database.enemies.find((enemy) => enemy.id === entry.enemyIds[0]);
            if (giantSlugs && leadEnemy?.monsterResourceId) {
              return giantSlugs.some((slug) => leadEnemy.monsterResourceId === `generated-enemy-${slug}`);
            }
            const cell = fieldGraphicForBattler(leadEnemy?.monsterResourceId);
            return cell !== undefined && `${cell.textureKey}#${cell.characterIndex}` === wantedKey;
          });
          const match = matches.find((entry) => !usedTroopsOnMap.has(entry.id)) ?? matches[0];
          if (!match) {
            const battlers = giantSlugs
              ? giantSlugs.map((slug) => `generated-enemy-${slug}`)
              : battlersForFieldGraphic(wantedTex, wantedSlot);
            throw new ToolError(`graphic 「${wantedKey}」 과 같은 종류의 전투 적을 가진 적 그룹이 없습니다 — monsterResourceId 를 ${battlers.slice(0, 4).join(' | ') || '(이 그림에 대응하는 전투 시트 없음)'} 중 하나로 가진 적을 upsert_enemy·upsert_troop 한 뒤 다시 부르세요.`, { code: 'troop-not-found', mapId: map.id });
          }
          troopId = match.id;
          troopFromGraphic = true;
        }
      }
      const troop = draft.database.troops.find((entry) => entry.id === troopId);
      if (!troop) throw new ToolError(`존재하지 않는 troopId: ${troopId} — ${draft.database.troops.slice(0, 8).map((entry) => entry.id).join(', ') || '(적 그룹 없음 — upsert_troop 먼저)'}`, { code: 'troop-not-found', mapId: map.id });
      const behavior: Behavior = oneOf(args.behavior, BEHAVIORS, 'stationary', 'behavior');
      const pace: Pace = oneOf(args.pace, PACES, 'normal', 'pace');
      const alert = oneOf(args.alert, ALERTS, 'exclamation', 'alert');
      const canEscape = args.canEscape !== false;
      const respawnSec = args.respawnSec === undefined ? 0 : Number(args.respawnSec);
      if (!Number.isFinite(respawnSec) || respawnSec < 0 || respawnSec > 3600) throw new ToolError('respawnSec 은 0..3600 입니다.', { code: 'invalid-args' });
      const sightRaw = args.sightRange === undefined ? DEFAULT_SIGHT : Number(args.sightRange);
      if (!Number.isInteger(sightRaw) || sightRaw < 2 || sightRaw > 12) throw new ToolError('sightRange 는 2..12 칸입니다.', { code: 'invalid-args' });
      const detection = readFieldDetectionArgs({ coneDegrees: args.coneDegrees, chaseStepMs: args.chaseStepMs, alertMs: args.alertMs, searchMs: args.searchMs, rush: args.rush, rushStepMs: args.rushStepMs, rushSteps: args.rushSteps, brain: args.brain });

      // 마을·실내는 안전한 곳이다 — 거기서 적이 돌아다니면 시나리오가 깨진다.
      const role = buildMapPlacementContext(readOnlyProjectView(draft), map.id)?.role;
      if (role && (role.role === 'town' || role.role === 'interior')) {
        throw new ToolError(`${map.name} 은(는) ${role.role === 'town' ? '마을' : '실내'}(${role.reason}) — 필드 적을 두지 않습니다. 들판·길·던전 맵에 놓으세요. 이야기 속 적은 place_battle_blocker.`, { code: 'field-enemy-safe-area', mapId: map.id });
      }

      const id = typeof args.id === 'string' && args.id.trim() ? args.id.trim() : genId('ev_field_enemy');
      const placement = resolveEventPlacement(draft, map, x, y, { kind: 'character', ignoreEventId: id, label: `필드 적 '${troopId}'`, code: 'field-enemy-impassable' });
      const start = { x: placement.x, y: placement.y };
      const occupied = occupiedByOthers(map, id);

      let patrol: { dirs: Dir[]; cells: { x: number; y: number }[] } | undefined;
      // 스키마 칸을 기본값으로 다 채워 보내는 호출: 빈 directions 는 안 준 것이고, 서 있는 적(stationary)의 patrol 과
      // 추격 적의 «한 칸짜리 기본 patrol» 은 쓰지 않는다 — 거절하지 않고 그 칸만 무시한다.
      const patrolArg = usablePatrolArg(args.patrol, behavior);
      const patrolIgnored = args.patrol !== undefined && patrolArg === undefined && behavior !== 'patrol';
      if (behavior === 'patrol' || (behavior === 'chase' && patrolArg !== undefined)) patrol = resolvePatrol(draft, map, start, patrolArg, occupied);
      const cells = patrol?.cells ?? [start];

      // 출입구·시작점·표지 곁과 도달 불가 칸은 안 된다 — 들어서자마자 싸우거나, 못 가는 곳에 적이 갇힌다.
      const protectedAt = protectedCells(draft, map);
      for (const cell of cells) {
        const near = protectedAt.filter((entry) => Math.abs(entry.x - cell.x) + Math.abs(entry.y - cell.y) <= 2);
        if (near.length) throw new ToolError(`출입구·시작점·안내 표지 2칸 안에는 필드 적을 둘 수 없습니다: (${cell.x}, ${cell.y}) 곁 ${JSON.stringify(near.slice(0, 3))}. 더 안쪽 칸으로 옮기세요.`, { code: 'field-enemy-unsafe-spot', mapId: map.id, x: cell.x, y: cell.y });
        if (occupied.has(`${cell.x},${cell.y}`)) throw new ToolError(`(${cell.x}, ${cell.y}) 은 다른 이벤트 칸입니다.`, { code: 'field-enemy-unsafe-spot', mapId: map.id });
      }
      const appearSwitchId = typeof args.appearSwitchId === 'string' && args.appearSwitchId.trim() ? args.appearSwitchId.trim() : undefined;
      const vanishSwitchId = typeof args.vanishSwitchId === 'string' && args.vanishSwitchId.trim() ? args.vanishSwitchId.trim() : undefined;
      if (appearSwitchId) ensureNamedSwitch(draft, appearSwitchId, `필드 적 경보: ${appearSwitchId}`);
      if (vanishSwitchId) ensureNamedSwitch(draft, vanishSwitchId, `필드 적 물러남: ${vanishSwitchId}`);
      // 입구가 추격 적 시야 안이어도 거절하거나 시야를 깎지 않는다 — 맵에 막 들어선 주인공은 런타임 도착 보호(@/player/chaseSpawnGrace:
      // 몇 초 동안, 또는 도착 칸에서 몇 칸 걸어 나갈 때까지 새로 알아채지 않음)가 지킨다. 입구 곁을 지키는 경비는 저작한 시야 그대로 본다.
      const reach = walkableFromAnchors(draft, map);
      if (reach) {
        const cut = cells.find((cell) => !reach.has(cell.y * map.width + cell.x));
        if (cut) throw new ToolError(`(${cut.x}, ${cut.y}) 은 시작점·출입구에서 걸어 닿지 못하는 칸입니다 — 플레이어가 만날 수 없는 적입니다. 닿을 수 있는 바닥에 놓으세요.`, { code: 'field-enemy-unreachable', mapId: map.id, x: cut.x, y: cut.y });
      }

      // 필드 그림 = 전투 그림과 같은 종류. 정본은 선두 적의 monsterResourceId(전투에서 보이는 그림)이다.
      const lead = draft.database.enemies.find((entry) => entry.id === troop.enemyIds[0]);
      // 이 프로젝트가 그 전투 그림을 새로 넣었으면(업로드 monster — 현행 몬스터 그림·공방 시트) 같은 종류의 옛 걷기 칩은 다른 그림이다: 전투 그림 그대로 세운다.
      const ownArt = !!lead?.monsterResourceId && draft.assets.uploaded[lead.monsterResourceId]?.kind === 'monster';
      const expected = ownArt ? undefined : fieldGraphicForBattler(lead?.monsterResourceId);
      let graphic: EventPageGraphic | undefined;
      let graphicNote: string | undefined;
      // query 만 준 그림(「wolf」)은 전투 그림이 있으면 그 그림을 쓴다 — 걷기 칩 검색이 0개라 거절되거나 다른 칩으로 어긋나지 않게.
      // 단, 3×3 거대 보스 시트(UndeadBoss1)를 가리키는 질의·명시 칩·보스 이름은 1칸 칩으로 되돌리지 않고 3×3 보스로 세운다.
      const queryOnly = !!explicitGraphic && Object.keys(explicitGraphic).length === 1 && "query" in explicitGraphic;
      const queryGiant = queryOnly ? matchGiantBossCharset((explicitGraphic as { query: string }).query) : undefined;
      const explicitEventName = typeof args.name === 'string' ? args.name.trim() : '';
      const rawNamedGiant = !explicitGraphic && !ownArt
        ? (explicitEventName
            ? matchGiantBossCharset(explicitEventName)
            : (matchGiantBossCharset(troop.name) ?? matchGiantBossCharset(lead?.name)))
        : undefined;
      const namedGiant = rawNamedGiant && giantBossMatchesEnemy(rawNamedGiant.characterIndex, lead, rawNamedGiant.asset.textureKey)
        ? rawNamedGiant
        : undefined;
      const autoAvailable = !!expected || (!!lead?.monsterResourceId && isGeneratedMonsterSprite(lead.monsterResourceId));
      if (queryGiant) {
        graphic = giantBossPageGraphic(queryGiant.characterIndex, 'down', queryGiant.asset.textureKey);
        graphicNote = `3×3 거대 보스 칩 「${queryGiant.semantic.label}」(${queryGiant.asset.textureKey}:${queryGiant.characterIndex}) 선택`;
      } else if (explicitGraphic && !(queryOnly && autoAvailable)) {
        graphic = resolveGraphic(explicitGraphic, { overrides: draft.charsetLabels });
        const explicitGiant = findGiantBossCharsetAsset(graphic.sprite?.id);
        if (explicitGiant) {
          graphic = { ...graphic, scale: graphic.scale ?? 1, scaleMode: graphic.scaleMode ?? 'auto' };
          graphicNote = `3×3 거대 보스 칩(${explicitGiant.textureKey}) 지정`;
        } else if (expected && graphicCellKey(graphic) !== `${expected.textureKey}#${expected.characterIndex}`) {
          // 필드 그림은 전투 그림을 따른다 — 다른 그림을 줬다고 거절하지 않고 전투 그림으로 놓고 알린다(같은 거절 두 번으로 전투 항목이 막혔다).
          graphic = charsetGraphic(expected.textureKey, expected.characterIndex);
          graphicNote = `The graphic you gave differs from the battle picture of '${lead?.name ?? troop.enemyIds[0]}', so the field sprite uses the battle picture 「${expected.label}」 (${expected.textureKey}:${expected.characterIndex}). To change how this enemy looks, change the enemy's battle picture.`;
        } else if (!expected) {
          graphicNote = `graphic 지정 — 이 적(${lead?.monsterResourceId ?? lead?.name ?? '?'})의 전투 그림과 같은 종류인지 검사할 수 없습니다(대응표에 없는 종).`;
        }
      } else if (namedGiant) {
        graphic = giantBossPageGraphic(namedGiant.characterIndex, 'down', namedGiant.asset.textureKey);
        graphicNote = `보스 이름에 맞춰 3×3 거대 보스 칩 「${namedGiant.semantic.label}」(${namedGiant.asset.textureKey}:${namedGiant.characterIndex}) 자동 선택`;
      } else if (expected) {
        graphic = charsetGraphic(expected.textureKey, expected.characterIndex);
        graphicNote = `필드 그림 「${expected.label}」 — 전투 그림(${lead?.monsterResourceId})과 같은 종류로 자동 선택`;
      } else if (lead?.monsterResourceId && isGeneratedMonsterSprite(lead.monsterResourceId)) {
        // 같은 종류의 걷기 칩이 없는 종(박쥐·늑대·거미 …): 전투에 서는 **같은 도트 그림**을 필드 심볼로 쓴다.
        // 다른 그림으로 대체하는 것이 아니라 전투 그림 그대로이므로 필드의 모습과 전투가 어긋나지 않는다. 플레이어가 이 그림에서
        // 약 2칸 크기의 걷기 칩(좌우 방향·걸음 통통·그림자·외곽선)을 런타임에 뽑는다(src/player/fieldFoeSprite.ts).
        graphic = { sprite: { type: 'bundled', id: lead.monsterResourceId }, direction: 'down', pattern: 0 };
        graphicNote = `걷기 칩이 없는 종 — 전투 도트 그림(${lead.monsterResourceId})에서 필드 걷기 칩을 자동으로 뽑아 씀(약 2칸, 좌우 방향·걸음·그림자)`;
      } else if (!lead?.monsterResourceId) {
        // 전투 그림이 아직 없는 적 — 이름으로 찾되 못 찾으면 다른 그림으로 대체하지 않고 거절한다.
        for (const name of [lead?.name?.trim(), troop.name?.trim()].filter((entry): entry is string => !!entry)) {
          try { graphic = resolveGraphic({ query: name }, { overrides: draft.charsetLabels }); graphicNote = `monsterResourceId 가 없어 이름 「${name}」 로 찾은 도트`; break; } catch (error) { if (!(error instanceof ToolError)) throw error; }
        }
      }
      if (!graphic) {
        throw new ToolError(`적 그룹 '${troopId}' 선두 '${lead?.name ?? troop.enemyIds[0]}'(${lead?.monsterResourceId ?? '그림 없음'}) 은(는) 필드에 둘 같은 종류의 그림이 없습니다 — 다른 그림(예: 슬라임)으로 대체하면 필드에는 슬라임이 서 있는데 박쥐와 싸우게 되므로 거절합니다. 필드에 둘 수 있는 전투 시트: ${fieldReadyBattlerIds().slice(0, 14).join(', ')} … 이 중 하나를 monsterResourceId 로 가진 적 그룹을 쓰세요.`, { code: 'field-enemy-no-field-graphic', mapId: map.id });
      }
      // 보이지 않는 필드 적은 플레이어가 피할 수 없다 — 투명 그림은 저장하지 않는다(2026-10-31 terra 숲 추격).
      if ('transparent' in graphic && graphic.transparent) {
        throw new ToolError(`A visible field enemy cannot be transparent: graphic resolved to {transparent:true}, so the player would be chased by something they cannot see. Omit graphic (the tool then uses the battle sprite of '${lead?.name ?? troop.enemyIds[0]}') or pass a selectionId from list_npc_graphics.`, { code: 'field-enemy-invisible', mapId: map.id });
      }
      if (queryOnly && autoAvailable && !queryGiant) graphicNote = `${graphicNote ?? ""} (graphic.query 「${(explicitGraphic as { query: string }).query}」 대신 전투 그림을 따름)`.trim();
      if (troopFromGraphic) graphicNote = biomeSelectionNote ?? `troopId 생략 → graphic 과 같은 종류의 적 그룹 '${troopId}' 선택`;
      const clearSwitchId = typeof args.clearSwitchId === 'string' && args.clearSwitchId.trim() ? args.clearSwitchId.trim() : `sw_${id}_clear`;
      ensureNamedSwitch(draft, clearSwitchId, `필드 적 처치: ${id}`);

      const chase = CHASE_PACE[pace];
      // 순찰 경로: 걸음마다 한 박자 쉰다 — 추격(CHASE_PACE)과 같은 결정 간격을 쓰므로 안 쉬면 순찰이 추격만큼 빠르다.
      const patrolRoute = (chaseSpeed: boolean) => patrol ? {
        repeat: true, skippable: false,
        moves: chaseSpeed
          ? patrol.dirs.flatMap((dir) => [{ kind: 'move' as const, dir }, { kind: 'wait' as const }])
          : [...patrol.dirs.map((dir) => ({ kind: 'move' as const, dir })), { kind: 'wait' as const }],
      } : undefined;
      const baseMovement: EventPage['movement'] = behavior === 'chase'
        ? {
          type: 'chase', speed: chase.speed, frequency: chase.frequency, sightRange: sightRaw,
          giveUpRange: Number.isFinite(Number(args.giveUpRange)) ? Math.max(sightRaw + 1, Math.min(20, Math.round(Number(args.giveUpRange)))) : sightRaw + 4, pathfind: true,
          // 시야·수색·복귀는 기존 추격 정책(sight+pursuit)을 쓴다: 시야(벽 가림) 안이면 쫓고, 놓치면 마지막 목격 자리를 뒤지다
          // 출발 칸으로 돌아간다(onLost:'return'). 순찰 경로가 있으면 돌아온 뒤 처음부터 다시 순찰한다.
          sight: { range: sightRaw, lineOfSight: true, facing: args.vision === 'cone' ? 'cone' : 'any' },
          pursuit: { scope: 'map', doorDelayMs: 0, searchMs: SEARCH_BEFORE_RETURN_MS, onLost: 'return' },
          ...(patrol ? { route: patrolRoute(true) } : {}),
          ...(alert === 'none' ? {} : { sightAlert: { emote: alert, holdMs: ALERT_HOLD_MS } }),
        }
        : behavior === 'patrol' && patrol
          ? { type: 'custom', speed: 3, frequency: 3, moveIntervalMs: PATROL_INTERVAL_MS[pace], route: patrolRoute(false) }
          : { type: 'fixed', speed: 3, frequency: 3 };
      const movement: EventPage['movement'] = behavior === 'chase' && Object.keys(detection).length ? applyFieldDetection(baseMovement, detection) : baseMovement;

      // 진영 싸움(project/fieldEnemyClash.ts): 명시 factionId → 선두 적의 factionId. 정의되지 않은 진영은 거절한다.
      const declaredFactions = new Set((draft.factions?.defs ?? []).map((def) => def.id));
      const explicitFaction = typeof args.factionId === 'string' && args.factionId.trim() ? args.factionId.trim() : undefined;
      if (explicitFaction && !declaredFactions.has(explicitFaction)) {
        throw new ToolError(`정의되지 않은 진영입니다: ${explicitFaction} — set_factions 로 먼저 진영과 태도(서로 -1 이하 = 싸움)를 정하세요. 있는 진영: ${[...declaredFactions].join(', ') || '없음'}`, { code: 'unknown-faction', mapId: map.id });
      }
      const fieldFactionId = explicitFaction ?? (lead?.factionId && declaredFactions.has(lead.factionId) ? lead.factionId : undefined);
      const eventName = typeof args.name === 'string' && args.name.trim() ? args.name.trim() : undefined;
      const chosenGiant = findGiantBossCharsetAsset(graphic.sprite?.id);
      let finalPos = start;
      let bossFootprint: CharacterFootprint | undefined;
      let bossPassRows: number | undefined;
      let bossCutsPassage = false;
      if (chosenGiant) {
        const unsafeSet = new Set<string>();
        for (const p of protectedAt) {
          for (let dy = -2; dy <= 2; dy++) {
            for (let dx = -2; dx <= 2; dx++) {
              if (Math.abs(dx) + Math.abs(dy) <= 2) unsafeSet.add(`${p.x + dx},${p.y + dy}`);
            }
          }
        }
        const lock = activeToolLockRegion(draft);
        const allowedBounds = lock && lock.mapId === map.id
          ? { left: lock.x, top: lock.y, right: lock.x + lock.width - 1, bottom: lock.y + lock.height - 1 }
          : undefined;
        const giantFitOptions = {
          footprint: chosenGiant.footprint,
          passRows: chosenGiant.passRows,
          ignoreEventId: id,
          allowMove: behavior === 'stationary' && !patrol,
          maxMoveDist: 4,
          protectedCells: unsafeSet,
          allowedBounds,
        };
        let fit = fitGiantBossPlacement(draft, map, start, giantFitOptions);
        if (reach && !reach.has(fit.y * map.width + fit.x)) {
          fit = fitGiantBossPlacement(draft, map, start, { ...giantFitOptions, allowMove: false });
        }
        finalPos = { x: fit.x, y: fit.y };
        bossFootprint = fit.footprint;
        bossPassRows = fit.passRows;
        bossCutsPassage = Boolean(fit.cutsPassage);
        if (behavior === 'patrol' && patrol && (bossFootprint.width > 1 || bossFootprint.height > 1)) {
          const effRows = bossPassRows ?? bossFootprint.height;
          const forward = patrol.cells;
          const fullCycle = [...forward, ...forward.slice(0, -1).reverse()];
          for (let i = 0; i + 1 < fullCycle.length; i++) {
            const fromCell = fullCycle[i]!;
            const toCell = fullCycle[i + 1]!;
            if (!canMoveFootprint(draft, map, fromCell.x, fromCell.y, bossFootprint, toCell.x, toCell.y, effRows)) {
              throw new ToolError(
                `3×3 거대 보스 몸(${bossFootprint.width}×${bossFootprint.height})이 순찰 경로 칸 (${toCell.x}, ${toCell.y}) 에서 벽·지형에 막혀 멈춥니다 — 더 넓은 바닥의 순찰 경로를 주거나 behavior:"stationary" 또는 "chase" 를 쓰세요.`,
                { code: 'field-enemy-patrol-blocked', mapId: map.id, x: toCell.x, y: toCell.y },
              );
            }
          }
        }
      }
      const event: GameEvent = {
        id, ...(eventName ? { name: eventName } : {}), x: finalPos.x, y: finalPos.y, trigger: { kind: 'eventTouch' }, commands: [],
        pages: fieldEnemyPages({ id, troopId, graphic, clearSwitchId, movement, alert, canEscape, respawnSec, appearSwitchId, vanishSwitchId, footprint: bossFootprint, passRows: bossPassRows }),
        ...(fieldFactionId ? { fieldFactionId } : {}),
      };
      if (bossCutsPassage) {
        for (const page of event.pages ?? []) {
          if (page.id.endsWith('_fight')) page.overlapForbidden = false;
        }
      }
      if (behavior === 'chase') {
        // 종족마다 다른 몸짓으로 다가온다(질주·도약·통통·급강하·육중·부유·기기). 생략 = 종족으로.
        const style = resolveApproachArg(draft, event, args.approachStyle ?? 'auto');
        for (const page of event.pages ?? []) if (page.movement.type === 'chase' && style && style !== 'walk') page.movement.approachStyle = style;
      }
      const warnings: string[] = [];
      assertEventShape(event, warnings);
      upsertEventIntoMap(map, event);
      // 지면 게임 오버 → 「타이틀로」 하나뿐이면 저장 없는 판은 처음부터다(2026-10-27 폴른 독립 판정: 통금 순찰에 지고 1막부터 다시).
      const checkpointEventId = args.checkpointOnEntry === true ? ensureMapCheckpointEvent(draft, map) : undefined;

      const wasAdjusted = placement.adjusted || finalPos.x !== start.x || finalPos.y !== start.y;
      if (wasAdjusted) warnings.push(placementAdjustedWarning(`필드 적 '${troopId}'`, { x, y }, finalPos));
      if (graphicNote) warnings.push(graphicNote);
      if (patrolIgnored) warnings.push(`patrol was not used — behavior is ${behavior}. For a walking enemy give behavior:"patrol" (or "chase") with patrol.length 2..8 or patrol.directions.`);
      if (draft.system.battleFormationRoll !== true) warnings.push('선제·기습(등 뒤 접촉 보정)은 꺼져 있습니다 — 켜려면 set_project_settings battle.formationRoll:true.');
      const mapEnemies = map.events.filter((entry) => entry.pages?.some((page) => page.id.endsWith('_fight') && page.trigger.kind === 'eventTouch')).length;
      if (mapEnemies > 8) warnings.push(`이 맵의 필드 적이 ${mapEnemies}마리입니다 — 한 화면에 몰리면 피할 길이 없습니다. 보통 3~6마리.`);
      if (map.safeZones?.some((zone) => cells.some((cell) => cell.x >= zone.x && cell.x < zone.x + zone.w && cell.y >= zone.y && cell.y < zone.y + zone.h))) warnings.push('안전지대 안에 놓였습니다 — 추격은 안전지대 안의 주인공을 쫓지 않습니다.');
      if (appearSwitchId && behavior === 'chase') warnings.push(`경보형 — 스위치 ${appearSwitchId} 가 켜지면 나타나 바로 쫓는다(입구 시야 검사 생략). 켜는 이벤트와 ${vanishSwitchId ? `끝내는 스위치 ${vanishSwitchId}` : '끝내는 지점(vanishSwitchId)'}을 확인하라.`);
      if (respawnSec > 0) warnings.push(`처치 ${respawnSec}초 뒤 같은 자리에 다시 나타납니다(그 맵에 머무는 동안). 영구 소멸이 필요하면 respawnSec 를 빼세요.`);

      return {
        summary: `${map.name} (${finalPos.x}, ${finalPos.y}) 에 필드 적 '${troopId}' — ${behavior}${patrol ? ` ${patrol.dirs.length}걸음 왕복` : ''}${behavior === 'chase' ? ` 시야 ${sightRaw}칸${patrol ? '(시야 밖 순찰)' : ''}·놓치면 복귀` : ''}`,
        data: { eventId: id, clearSwitchId, behavior, x: finalPos.x, y: finalPos.y, cells: patrol ? cells : undefined, adjusted: wasAdjusted, ...(fieldFactionId ? { factionId: fieldFactionId } : {}), ...(checkpointEventId ? { checkpointEventId } : {}) },
        ...(warnings.length > 0 ? { warnings } : {}),
      };
    },
  },
  {
    name: 'tune_field_enemies',
    mode: 'write',
    domains: ['event'],
    description:
      '이미 놓인 「보이는 적」(place_field_enemy 의 필드 적 페이지)을 한꺼번에 「보면 달려드는」 적으로 맞춘다 — 시야(칸)·시야 모양·추격 걸음과 발견 직후 「덮치기」(lungeSteps 칸을 lungeSpeed 랭크로 쉬지 않고 달려듦). ' +
      '「적이 더 멀리서 알아보고 빠르게 덮치게」「추격을 세게」 요청의 정본. mapIds 를 주면 그 맵만, 생략하면 필드 적이 있는 모든 맵. 순찰 경로는 시야 밖 걸음으로 그대로 살리고, 입구에서 시야 안이면 그 맵의 시야를 줄인다(들어서자마자 덮치지 않게). ' +
      '덮치기는 주인공보다 빠를 수 있다(랭크 7) — 대신 덮치기가 끝나면 평소 걸음으로 떨어지고, 주인공보다 빠른 추격자는 12칸마다 숨을 고른다. 피할 길(시야를 끊는 벽·엄폐·숨는 곳)을 맵에 둘 것. 보스·이야기 전투(조사 전투)는 건드리지 않는다.',
    parameters: schema({
      mapIds: { type: 'array', items: { type: 'string' }, description: '고칠 맵(생략 = 필드 적이 있는 모든 맵)' },
      sightRange: { type: 'integer', description: '시야(칸, 2..12, 기본 5)' },
      coneDegrees: FIELD_DETECTION_SCHEMA.coneDegrees!, chaseStepMs: FIELD_DETECTION_SCHEMA.chaseStepMs!, alertMs: FIELD_DETECTION_SCHEMA.alertMs!, searchMs: FIELD_DETECTION_SCHEMA.searchMs!, rush: FIELD_DETECTION_SCHEMA.rush!, rushStepMs: FIELD_DETECTION_SCHEMA.rushStepMs!, rushSteps: FIELD_DETECTION_SCHEMA.rushSteps!, brain: FIELD_DETECTION_SCHEMA.brain!,
      vision: { type: 'string', enum: ['any', 'cone'], description: 'cone(기본) = 앞쪽 부채꼴, any = 사방' },
      pace: { type: 'string', enum: [...PACES], description: '덮치기 뒤 평소 추격 걸음(기본 fast)' },
      lungeSteps: { type: 'integer', description: '발견 직후 덮치는 칸 수(0..8, 0 = 없음)' },
      lungeSpeed: { type: 'integer', description: '덮치기 걸음 랭크(1..7, 기본 6 = 주인공 걷기와 같은 빠르기, 7 = 두 배)' },
      approachStyle: { ...APPROACH_STYLE_SCHEMA, description: APPROACH_STYLE_SCHEMA.description + '. 생략 = 지금 방식 그대로' },
    }, []),
    invalidArgsExample: { sightRange: 7, lungeSteps: 3, lungeSpeed: 6 },
    run(draft, args): ToolExecResult {
      const sight = args.sightRange === undefined ? undefined : Number(args.sightRange);
      if (sight !== undefined && (!Number.isInteger(sight) || sight < 2 || sight > 12)) throw new ToolError('sightRange 는 2..12 칸입니다.', { code: 'invalid-args' });
      const detection = readFieldDetectionArgs({ coneDegrees: args.coneDegrees, chaseStepMs: args.chaseStepMs, alertMs: args.alertMs, searchMs: args.searchMs, rush: args.rush, rushStepMs: args.rushStepMs, rushSteps: args.rushSteps, brain: args.brain });
      const steps = args.lungeSteps === undefined ? 0 : Number(args.lungeSteps);
      if (!Number.isInteger(steps) || steps < 0 || steps > 8) throw new ToolError('lungeSteps 는 0..8 입니다.', { code: 'invalid-args' });
      const speed = args.lungeSpeed === undefined ? 6 : Number(args.lungeSpeed);
      if (!Number.isInteger(speed) || speed < 1 || speed > 7) throw new ToolError('lungeSpeed 는 1..7 입니다.', { code: 'invalid-args' });
      if (args.pace !== undefined && !(PACES as readonly string[]).includes(String(args.pace))) throw new ToolError(`pace 는 ${PACES.join('|')} 입니다.`, { code: 'invalid-args' });
      const wanted = Array.isArray(args.mapIds) ? (args.mapIds as unknown[]).map(String) : undefined;
      for (const id of wanted ?? []) if (!draft.maps[id]) throw new ToolError(`맵을 찾을 수 없습니다: ${id}`, { code: 'map-not-found' });
      const maps = wanted ? wanted.map((id) => draft.maps[id]!) : Object.values(draft.maps);
      const tuned: string[] = []; const skipped: string[] = [];
      for (const map of maps) for (const event of map.events) {
        const result = makeFieldEnemyChase(draft, map, event, {
          ...(sight !== undefined ? { sightRange: sight } : {}),
          ...(args.vision === 'any' || args.vision === 'cone' ? { vision: args.vision } : {}),
          ...(args.pace !== undefined ? { pace: args.pace as Pace } : {}),
          ...(steps > 0 ? { lungeSteps: steps, lungeSpeed: speed } : {}),
          ...(args.approachStyle !== undefined ? { approachStyle: (args.approachStyle === 'auto' ? 'auto' : resolveApproachArg(draft, event, args.approachStyle)) as FieldApproachStyle | 'auto' } : {}),
        });
        if (result.ok && Object.keys(detection).length) for (const page of event.pages ?? []) if (page.movement.type === 'chase') page.movement = applyFieldDetection(page.movement, detection);
        if (result.ok) tuned.push(`${map.id}/${event.id}(시야 ${result.sightRange}${(event.pages ?? []).find((page) => page.movement.type === 'chase')?.movement.approachStyle ? `, ${(event.pages ?? []).find((page) => page.movement.type === 'chase')!.movement.approachStyle}` : ''})`);
        else if (result.reason !== 'not-field-enemy') skipped.push(`${map.id}/${event.id}: ${result.reason}`);
      }
      if (tuned.length === 0) throw new ToolError('고칠 필드 적이 없습니다 — place_field_enemy 로 먼저 놓으세요.', { code: 'field-enemy-none' });
      return {
        summary: `필드 적 ${tuned.length}마리를 추격형으로 맞췄다(시야 ${sight ?? 5}칸${steps > 0 ? `, 발견 뒤 ${steps}칸 덮치기 랭크 ${speed}` : ''}).`,
        data: { tuned, skipped },
        ...(skipped.length ? { warnings: skipped.slice(0, 12) } : {}),
      };
    },
  },
  {
    name: 'set_field_detection',
    mode: 'write',
    domains: ['event'],
    description:
      '추격하는 적(보면 쫓아오는 필드 적·순찰 경비병 — movement chase 페이지)의 「알아채기·다가오기」만 조율한다. 다른 것(그림·전투·순찰 길)은 그대로. ' +
      'sightRange 시야(칸) · coneDegrees 부채꼴 각(넓을수록 곁눈으로도 봄) · chaseStepMs 쫓는 동안 한 칸 시간(작을수록 빨리 다가옴, 주인공 걷기 160, 그보다 작으면 12칸마다 숨 고름) · alertMs 알아챈 뒤 멈춤(짧을수록 빨리 덤빔) · searchMs 놓친 뒤 뒤지는 시간(추격 기억) · giveUpRange 포기 거리 · rush 알아채면 두 배 빠르기로 달려와 덮침 · allRound 사방을 봄 · lineOfSight:false 벽·나무가 시선을 안 가림(트인 들판 매복) · brain 추격 성격(smart 발소리 듣고 앞질러 막기·beast 곧장 돌진·knight 포위·ghost 벽 통과·classic 예전). ' +
      '「몬스터가 보면 순식간에 달려와 전투를 걸게」「몬스터가 보면 훨씬 빨리 다가오게」「밤 순찰을 더 예민하게, 더 넓게 찾게」 요청의 정본. eventIds 를 주면 그 적만, 생략하면 mapIds(생략 = 모든 맵)의 추격 적 전부. ' +
      '순찰 경로가 있으면 칸 사이 쉼을 늘려 시야 밖 순찰 걸음은 예전 빠르기를 지킨다. 시야는 준 값 그대로 쓴다(입구 곁 경비도 깎지 않는다) — 주인공이 맵에 막 들어선 직후(3초, 또는 도착 칸에서 3칸 걸어 나갈 때까지)는 런타임이 추격자가 새로 알아채지 못하게 막아 들어서자마자 덮치지 않는다. ' +
      '잠입 미니게임(경비 시야 피하기)이면 visionLight:{} 로 적마다 바라보는 쪽 바닥에 부채꼴 등불 빛을 깔아 시야를 눈에 보이게 한다 — 그 맵 조명(set_scene_mood)을 정한 다음에 부른다(조명을 나중에 다시 깔면 빛이 지워진다).',
    parameters: schema({
      mapIds: { type: 'array', items: { type: 'string' }, description: '고칠 맵(생략 = 모든 맵)' },
      eventIds: { type: 'array', items: { type: 'string' }, description: '고칠 적 이벤트 id(생략 = 맵의 추격 적 전부)' },
      ...FIELD_DETECTION_SCHEMA,
      visionLight: {
        type: 'object',
        description: '잠입용 「보이는 시야」: 적마다 바라보는 쪽으로 부채꼴 등불 빛을 바닥에 깐다(반경 = 시야 칸, 각 = coneDegrees 또는 이미 정한 부채꼴, 기본 90°; allRound 면 둥근 빛). 돌아서면 빛도 같이 돈다 — 플레이어가 어디가 위험한지 눈으로 본다. 빛 가장자리는 또렷이 끊기고, 시야도 그 빛과 같은 원으로 잰다(빛 안에 발을 들이면 들킨다, 밖이면 안 들킨다). 적이 흐려지거나 숨으면 빛도 같이 꺼진다. 맵이 밝으면 빛이 안 보이므로 조명이 없는 맵은 어둡게(ambient 0.55) 깐다. {} 만 줘도 된다.',
        properties: { color: { type: 'string', description: '빛 색(기본 #ffcf7a 등불)' }, intensity: { type: 'number', description: '0..1(기본 0.85)' } },
      },
    }, []),
    invalidArgsExample: { mapIds: ['map_field_1'], sightRange: 7, coneDegrees: 140, alertMs: 300, searchMs: 6000, rush: true, visionLight: {} },
    run(draft, args): ToolExecResult {
      const read = readFieldDetectionArgs(args);
      const footsteps = resolveFootstepsSe(draft, read.footsteps);
      const tuning: FieldDetectionTuning = footsteps === undefined ? read : { ...read, footsteps };
      const vision = args.visionLight === undefined || args.visionLight === false ? undefined : (typeof args.visionLight === 'object' && args.visionLight !== null ? args.visionLight as Record<string, unknown> : {});
      if (Object.keys(tuning).length === 0 && !vision) throw new ToolError('바꿀 값(sightRange·coneDegrees·chaseStepMs·alertMs·searchMs·giveUpRange·rush·allRound·lineOfSight·brain·emotes·footsteps·visionLight)을 하나 이상 주세요.', { code: 'invalid-args' });
      const visionColor = typeof vision?.color === 'string' && /^#[0-9a-f]{6}$/iu.test(vision.color) ? vision.color : '#ffcf7a';
      const visionIntensity = vision?.intensity === undefined ? 0.85 : Number(vision.intensity);
      if (vision && (!Number.isFinite(visionIntensity) || visionIntensity < 0 || visionIntensity > 1)) throw new ToolError('visionLight.intensity 는 0..1 입니다.', { code: 'invalid-args' });
      const lit: string[] = [];
      const wantedMaps = Array.isArray(args.mapIds) ? (args.mapIds as unknown[]).map(String) : undefined;
      for (const id of wantedMaps ?? []) if (!draft.maps[id]) throw new ToolError(`맵을 찾을 수 없습니다: ${id}`, { code: 'map-not-found' });
      const wantedEvents = Array.isArray(args.eventIds) ? new Set((args.eventIds as unknown[]).map(String)) : undefined;
      const maps = wantedMaps ? wantedMaps.map((id) => draft.maps[id]!) : Object.values(draft.maps);
      const changed: string[] = [];
      for (const map of maps) {
        for (const event of map.events) {
          if (wantedEvents && !wantedEvents.has(event.id)) continue;
          let touched = false;
          for (const page of event.pages ?? []) {
            if (page.movement.type !== 'chase') continue;
            // 저작한 시야를 입구 거리로 깎지 않는다(도착 직후 매복은 런타임 도착 보호가 막는다, @/player/chaseSpawnGrace).
            page.movement = applyFieldDetection(page.movement, tuning);
            touched = true;
          }
          if (touched) changed.push(`${map.id}/${event.id}`);
          if (touched && vision) {
            // 보이는 빛 = 들키는 자리. 시야를 빛과 같은 원(반지름 range + 0.5)으로 재고, 빛 가장자리를 또렷이 끊는다.
            // 맨해튼 마름모 시야 + 번지는 둥근 빛은 대각선에서 어긋나 「빛 안인데 안전」「빛 끝 어스름에서 잡힘」이 섞였다(2026-11-01).
            for (const page of event.pages ?? []) {
              if (page.movement.type !== 'chase') continue;
              const sight = page.movement.sight ?? { range: page.movement.sightRange ?? 5, lineOfSight: true, facing: 'cone' as const };
              page.movement = { ...page.movement, sight: { ...sight, shape: 'circle' } };
            }
            const movement = (event.pages ?? []).find((page) => page.movement.type === 'chase')!.movement;
            const range = movement.sight?.range ?? movement.sightRange ?? 5;
            // 사방을 보는 적(allRound)은 둥근 빛, 앞을 보는 적은 그 부채꼴.
            const allRound = movement.sight?.facing === 'any';
            const degrees = movement.sight?.facing === 'cone' ? movement.sight.coneDegrees ?? 90 : tuning.coneDegrees ?? 90;
            const base = normalizeLightingState(map.defaultLighting ?? { ambient: 0.55, color: '#0b0f1e', sources: [] });
            const id = `vision_${event.id}`;
            map.defaultLighting = normalizeLightingState({
              ...base,
              sources: [...base.sources.filter((source) => source.id !== id), { id, at: { eventId: event.id }, radius: range + 0.5, intensity: visionIntensity, color: visionColor, edge: 'hard', ...(allRound ? {} : { cone: { degrees } }) }],
            });
            lit.push(`${event.id}(${range}칸·${allRound ? '사방' : `${degrees}°`})`);
          }
        }
      }
      if (changed.length === 0) throw new ToolError('추격하는 적이 없습니다 — place_field_enemy behavior:chase 나 tune_field_enemies 로 먼저 추격형으로 만드세요.', { code: 'field-enemy-none' });
      const parts = [tuning.sightRange !== undefined ? `시야 ${tuning.sightRange}칸` : '', tuning.coneDegrees !== undefined ? `부채꼴 ${tuning.coneDegrees}°` : '', tuning.chaseStepMs !== undefined ? `추격 ${tuning.chaseStepMs}ms/칸` : '', tuning.alertMs !== undefined ? `알아챔 ${tuning.alertMs}ms` : '', tuning.searchMs !== undefined ? `수색 ${tuning.searchMs}ms` : '', tuning.giveUpRange !== undefined ? `포기 ${tuning.giveUpRange}칸` : '', tuning.rush !== undefined ? (tuning.rush ? `돌진 ${tuning.rushSteps ?? RUSH_STEPS}칸 ${tuning.rushStepMs ?? RUSH_STEP_MS}ms/칸` : '돌진 끔') : '', tuning.emotes === 'none' ? '말풍선 끔' : tuning.emotes === 'default' ? '말풍선 켬' : '', tuning.footsteps === false ? '발소리 끔' : tuning.footsteps ? `발소리 ${tuning.footsteps.se}` : ''].filter(Boolean);
      if (lit.length) parts.push(`시야 등불 ${lit.join(', ')}`);
      return {
        summary: `추격 적 ${changed.length}마리 조율 — ${parts.join(' · ')}`,
        data: { changed, tuning },
      };
    },
  },
  {
    name: 'set_field_approach_style',
    mode: 'write',
    domains: ['event'],
    description:
      '추격하는 필드 적(보면 쫓아오는 적)의 「다가오는 방식」을 정한다 — 종족마다 몸짓이 다르게: 늑대는 질주(dash, 덮치기가 훨씬 빠름), 거미는 웅크렸다 아치로 뛰어듦(pounce), 슬라임은 통통(hop), ' +
      '박쥐는 좌우로 흔들리며 들쭉날쭉(swoop), 골렘은 느리지만 쉬지 않고 멀리까지 쫓음(lumber), 유령은 둥실(float), 뱀은 S자(slither). ' +
      'eventIds 를 주면 그 적만, 생략하면 mapIds(생략 = 모든 맵)의 추격 적 전부. style:auto 면 적마다 이름·적 그룹으로 종족을 읽어 고른다. 추격하지 않는 적(보초·순찰만)은 건너뛴다 — 먼저 tune_field_enemies 로 추격형으로.',
    parameters: schema({
      style: APPROACH_STYLE_SCHEMA as unknown as JsonSchema,
      eventIds: { type: 'array', items: { type: 'string' }, description: '고칠 적 이벤트 id(생략 = 맵의 추격 적 전부)' },
      mapIds: { type: 'array', items: { type: 'string' }, description: '찾을 맵(생략 = 모든 맵)' },
    }, ['style']),
    invalidArgsExample: { style: 'auto' },
    run(draft, args): ToolExecResult {
      const wantedMaps = Array.isArray(args.mapIds) ? (args.mapIds as unknown[]).map(String) : undefined;
      for (const id of wantedMaps ?? []) if (!draft.maps[id]) throw new ToolError(`맵을 찾을 수 없습니다: ${id}`, { code: 'map-not-found' });
      const wantedEvents = Array.isArray(args.eventIds) ? new Set((args.eventIds as unknown[]).map(String)) : undefined;
      const maps = wantedMaps ? wantedMaps.map((id) => draft.maps[id]!) : Object.values(draft.maps);
      const changed: string[] = [];
      const counts: Record<string, number> = {};
      for (const map of maps) for (const event of map.events) {
        if (wantedEvents && !wantedEvents.has(event.id)) continue;
        const pages = (event.pages ?? []).filter((page) => page.movement.type === 'chase' && page.trigger.kind === 'eventTouch');
        if (pages.length === 0) continue;
        const style = resolveApproachArg(draft, event, args.style)!;
        for (const page of pages) {
          if (style === 'walk') delete page.movement.approachStyle;
          else page.movement.approachStyle = style;
        }
        changed.push(`${map.id}/${event.id}=${style}`);
        counts[style] = (counts[style] ?? 0) + 1;
      }
      if (wantedEvents) for (const id of wantedEvents) if (!changed.some((entry) => entry.includes(`/${id}=`))) throw new ToolError(`추격 적 이벤트를 찾지 못했습니다: ${id}`, { code: 'field-enemy-none' });
      if (changed.length === 0) throw new ToolError('추격하는 필드 적이 없습니다 — place_field_enemy(behavior:chase) 나 tune_field_enemies 를 먼저.', { code: 'field-enemy-none' });
      return {
        summary: `필드 적 ${changed.length}마리의 다가오는 방식: ${Object.entries(counts).map(([k, v]) => `${k} ${v}`).join(' · ')}.`,
        data: { changed, counts },
      };
    },
  },
];
