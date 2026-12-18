/**
 * Universal Romance Sim Engine Core — 순수 데이터 스키마 및 결정적 헬퍼.
 *
 * 특정 데모·캐스트에 묶이지 않는 범용 연애 시뮬레이션 프리미티브:
 *  1. 사회적 능력치(Social Stat) 정의·레벨·진행도 계산
 *  2. 스마트폰 메신저 스레드·미읽음 카운트·인터랙티브 답장 실행
 *  3. 데이트 약속(Date Promise) 관리·이중 예약 충돌 감지·놓친 약속 판정
 *  4. 시간대별 화면 색조 프리셋(PHASE_TINT_PRESETS)
 *  5. 호감도 변화량 기반 자동 표정 결정(resolveAutoExpression)
 *  6. 선택지 조건 배지 포매터(formatChoiceConditionBadge)
 */
import { SOCIAL_FRIENDSHIP_MAX } from "@/project/socialLoop";

// ── 1. 시간대 & 색조 프리셋 ─────────────────────────────────────────────────

export type RomanceTimePhase = "morning" | "day" | "evening" | "night";

export const ROMANCE_PHASE_ORDER: readonly RomanceTimePhase[] = [
  "morning",
  "day",
  "evening",
  "night",
] as const;

export const ROMANCE_PHASE_LABELS: Readonly<Record<RomanceTimePhase, string>> = {
  morning: "아침",
  day: "낮",
  evening: "방과후",
  night: "밤",
};

export interface PhaseTintPreset {
  readonly phase: RomanceTimePhase;
  readonly label: string;
  readonly rgb: readonly [number, number, number];
  readonly alpha: number;
  readonly cssColor: string;
  readonly mixBlendMode: "multiply" | "normal" | "soft-light";
  /** Engine `Tint Screen` m2 command compatible `r,g,b,a` string. */
  readonly tintValue: string;
}

export const PHASE_TINT_PRESETS: Readonly<Record<RomanceTimePhase, PhaseTintPreset>> = {
  morning: {
    phase: "morning",
    label: "아침",
    rgb: [158, 208, 255],
    alpha: 0.14,
    cssColor: "rgba(158, 208, 255, 0.14)",
    mixBlendMode: "soft-light",
    tintValue: "158,208,255,0.14",
  },
  day: {
    phase: "day",
    label: "낮",
    rgb: [255, 255, 255],
    alpha: 0,
    cssColor: "rgba(255, 255, 255, 0)",
    mixBlendMode: "normal",
    tintValue: "",
  },
  evening: {
    phase: "evening",
    label: "방과후",
    rgb: [255, 136, 68],
    alpha: 0.24,
    cssColor: "rgba(255, 136, 68, 0.24)",
    mixBlendMode: "multiply",
    tintValue: "255,136,68,0.24",
  },
  night: {
    phase: "night",
    label: "밤",
    rgb: [20, 30, 82],
    alpha: 0.42,
    cssColor: "rgba(20, 30, 82, 0.42)",
    mixBlendMode: "multiply",
    tintValue: "20,30,82,0.42",
  },
} as const;

export function phaseOrderIndex(phase: RomanceTimePhase): number {
  return ROMANCE_PHASE_ORDER.indexOf(phase);
}

// ── 2. 최소 세션 인터페이스 ─────────────────────────────────────────────────

export interface RomanceSimSession {
  variables: Record<string, number>;
  switches: Record<string, boolean>;
  friendships?: Record<string, number>;
}

// ── 3. 사회적 능력치 (Social Stats) ─────────────────────────────────────────

export interface SocialStatDef {
  readonly id: string;
  readonly label: string;
  readonly icon: string;
  readonly maxLevel: number;
  /**
   * Level-up point thresholds in ascending order.
   * Supports both 0-based level floors (e.g. `[0, 15, 35, 65, 100]` for Lv.1..5)
   * and promotion thresholds (e.g. `[15, 35, 65, 100]` where `<15` is Lv.1, `>=15` is Lv.2).
   */
  readonly thresholds: readonly number[];
  /** Optional explicit project variable id; defaults to `statId` (with `var_stat_${statId}` fallback). */
  readonly variableId?: string;
  readonly description?: string;
}

export const DEFAULT_ROMANCE_SOCIAL_STATS: readonly SocialStatDef[] = [
  { id: "courage", label: "용기", icon: "🔥", maxLevel: 5, thresholds: [0, 10, 25, 45, 70], description: "진심을 먼저 건네는 담력" },
  { id: "charm", label: "매력", icon: "✨", maxLevel: 5, thresholds: [0, 10, 25, 45, 70], description: "사람의 시선을 끄는 분위기" },
  { id: "knowledge", label: "지성", icon: "📘", maxLevel: 5, thresholds: [0, 10, 25, 45, 70], description: "대화를 깊게 이어가는 지식" },
  { id: "empathy", label: "공감", icon: "💗", maxLevel: 5, thresholds: [0, 10, 25, 45, 70], description: "상대의 마음을 헤아리는 섬세함" },
] as const;

export interface SocialStatProgress {
  readonly statId: string;
  readonly label: string;
  readonly icon: string;
  readonly level: number;
  readonly maxLevel: number;
  readonly points: number;
  readonly currentThreshold: number;
  readonly nextThreshold: number | null;
  readonly progressRatio: number;
}

function findStatDef(statId: string, defs: readonly SocialStatDef[]): SocialStatDef | undefined {
  return defs.find((d) => d.id === statId || d.variableId === statId);
}

export function getSocialStatPoints(
  session: Pick<RomanceSimSession, "variables">,
  statId: string,
  defs: readonly SocialStatDef[] = DEFAULT_ROMANCE_SOCIAL_STATS,
): number {
  const def = findStatDef(statId, defs);
  const vars = session.variables ?? {};
  if (def?.variableId && typeof vars[def.variableId] === "number") {
    return vars[def.variableId]!;
  }
  if (typeof vars[statId] === "number") {
    return vars[statId]!;
  }
  const prefixed = `var_stat_${statId}`;
  if (typeof vars[prefixed] === "number") {
    return vars[prefixed]!;
  }
  return 0;
}

function normalizeThresholds(thresholds: readonly number[]): readonly number[] {
  if (thresholds.length === 0) return [0];
  const sorted = [...thresholds].filter((n) => Number.isFinite(n)).sort((a, b) => a - b);
  if (sorted.length === 0) return [0];
  return sorted[0]! <= 0 ? sorted : [0, ...sorted];
}

export function getSocialStatLevel(
  session: Pick<RomanceSimSession, "variables">,
  statId: string,
  defs: readonly SocialStatDef[] = DEFAULT_ROMANCE_SOCIAL_STATS,
): number {
  const def = findStatDef(statId, defs);
  const points = getSocialStatPoints(session, statId, defs);
  if (!def) {
    return Math.max(1, Math.floor(points / 10) + 1);
  }
  const floors = normalizeThresholds(def.thresholds);
  let level = 1;
  for (let i = 1; i < floors.length; i += 1) {
    if (points >= floors[i]!) level = i + 1;
    else break;
  }
  return Math.max(1, Math.min(Math.max(1, Math.trunc(def.maxLevel)), level));
}

export function getSocialStatProgress(
  session: Pick<RomanceSimSession, "variables">,
  statId: string,
  defs: readonly SocialStatDef[] = DEFAULT_ROMANCE_SOCIAL_STATS,
): SocialStatProgress {
  const def = findStatDef(statId, defs);
  const points = getSocialStatPoints(session, statId, defs);
  const maxLevel = Math.max(1, Math.trunc(def?.maxLevel ?? 5));
  const floors = normalizeThresholds(def?.thresholds ?? [0, 10, 25, 45, 70]);
  const level = getSocialStatLevel(session, statId, defs);
  const currentThreshold = floors[Math.min(level - 1, floors.length - 1)] ?? 0;
  const nextThreshold = level < maxLevel && level < floors.length ? floors[level]! : null;
  const progressRatio =
    nextThreshold === null
      ? 1
      : Math.max(0, Math.min(1, (points - currentThreshold) / Math.max(1, nextThreshold - currentThreshold)));
  return {
    statId: def?.id ?? statId,
    label: def?.label ?? statId,
    icon: def?.icon ?? "★",
    level,
    maxLevel,
    points,
    currentThreshold,
    nextThreshold,
    progressRatio,
  };
}

// ── 4. 자동 표정 결정 (Auto Expression) ─────────────────────────────────────

export type AutoExpression = "blush" | "happy" | "sad" | "surprised" | "base";

/**
 * Maps an affection delta to a canonical portrait expression key:
 *  - `>= 15`  → `"blush"`
 *  - `> 0`    → `"happy"`
 *  - `<= -10` → `"sad"`
 *  - `< 0`    → `"surprised"`
 *  - `=== 0`  → `"base"`
 */
export function resolveAutoExpression(delta: number): AutoExpression {
  if (!Number.isFinite(delta) || delta === 0) return "base";
  if (delta >= 15) return "blush";
  if (delta > 0) return "happy";
  if (delta <= -10) return "sad";
  return "surprised";
}

// ── 5. 선택지 조건 배지 (Choice Condition Badge) ────────────────────────────

export type ChoiceConditionRequirement =
  | { readonly kind?: "stat"; readonly statId: string; readonly minLevel: number }
  | { readonly kind: "affection"; readonly npcId: string; readonly npcName?: string; readonly minValue: number }
  | { readonly kind: "switch"; readonly switchId: string; readonly label: string; readonly expected?: boolean }
  | { readonly kind: "variable"; readonly variableId: string; readonly label: string; readonly minValue: number };

export interface ChoiceConditionBadge {
  readonly label: string;
  readonly met: boolean;
  readonly current?: number;
  readonly required?: number;
}

export function formatChoiceConditionBadge(
  req: ChoiceConditionRequirement,
  session: Pick<RomanceSimSession, "variables" | "switches" | "friendships">,
  defs: readonly SocialStatDef[] = DEFAULT_ROMANCE_SOCIAL_STATS,
): ChoiceConditionBadge {
  if (req.kind === "affection") {
    const current = session.friendships?.[req.npcId] ?? 0;
    const met = current >= req.minValue;
    const who = req.npcName ?? req.npcId;
    return {
      label: `[${who} 호감 ${req.minValue} ${met ? "✓" : "✗"}]`,
      met,
      current,
      required: req.minValue,
    };
  }
  if (req.kind === "switch") {
    const expected = req.expected ?? true;
    const met = Boolean(session.switches?.[req.switchId]) === expected;
    return {
      label: `[${req.label} ${met ? "✓" : "✗"}]`,
      met,
    };
  }
  if (req.kind === "variable") {
    const current = session.variables?.[req.variableId] ?? 0;
    const met = current >= req.minValue;
    return {
      label: `[${req.label} ${req.minValue} ${met ? "✓" : "✗"}]`,
      met,
      current,
      required: req.minValue,
    };
  }
  const def = findStatDef(req.statId, defs);
  const current = getSocialStatLevel(session, req.statId, defs);
  const met = current >= req.minLevel;
  const statLabel = def?.label ?? req.statId;
  return {
    label: `[${statLabel} Lv.${req.minLevel} ${met ? "✓" : "✗"}]`,
    met,
    current,
    required: req.minLevel,
  };
}

// ── 6. 데이트 약속 & 이중 예약·놓침 판정 ───────────────────────────────────

export type DatePromiseStatus = "pending" | "kept" | "missed" | "conflict";

export interface DatePromise {
  readonly id: string;
  readonly npcId: string;
  readonly npcName?: string;
  readonly day: number;
  readonly phase: RomanceTimePhase;
  readonly mapId: string;
  readonly label: string;
  readonly status: DatePromiseStatus;
}

export interface DoubleBookingConflict {
  readonly day: number;
  readonly phase: RomanceTimePhase;
  readonly promiseIds: readonly string[];
  readonly npcIds: readonly string[];
}

export interface DoubleBookingReport {
  readonly hasConflict: boolean;
  readonly conflicts: readonly DoubleBookingConflict[];
  /** Copy of promises with conflicting `pending` entries flagged as `status: "conflict"`. */
  readonly updatedPromises: readonly DatePromise[];
}

export function detectDoubleBooking(promises: readonly DatePromise[]): DoubleBookingReport {
  const bySlot = new Map<string, DatePromise[]>();
  for (const promise of promises) {
    if (promise.status !== "pending" && promise.status !== "conflict") continue;
    const key = `${promise.day}:${promise.phase}`;
    const list = bySlot.get(key) ?? [];
    list.push(promise);
    bySlot.set(key, list);
  }

  const conflicts: DoubleBookingConflict[] = [];
  const conflictingIds = new Set<string>();
  for (const list of bySlot.values()) {
    if (list.length >= 2) {
      const first = list[0]!;
      conflicts.push({
        day: first.day,
        phase: first.phase,
        promiseIds: list.map((p) => p.id),
        npcIds: [...new Set(list.map((p) => p.npcId))],
      });
      for (const p of list) conflictingIds.add(p.id);
    }
  }

  const updatedPromises = promises.map((p): DatePromise => {
    if (p.status !== "pending" && p.status !== "conflict") return p;
    const nextStatus: DatePromiseStatus = conflictingIds.has(p.id) ? "conflict" : "pending";
    return p.status === nextStatus ? p : { ...p, status: nextStatus };
  });

  return {
    hasConflict: conflicts.length > 0,
    conflicts,
    updatedPromises,
  };
}

export interface MissedPromisesResult {
  readonly newlyMissed: readonly DatePromise[];
  readonly promises: readonly DatePromise[];
}

export function evaluateMissedPromises(
  promises: readonly DatePromise[],
  currentDay: number,
  currentPhase: RomanceTimePhase,
): MissedPromisesResult {
  const curPhaseIdx = phaseOrderIndex(currentPhase);
  const newlyMissed: DatePromise[] = [];
  const next = promises.map((p): DatePromise => {
    if (p.status !== "pending" && p.status !== "conflict") return p;
    const isPast =
      p.day < currentDay ||
      (p.day === currentDay && phaseOrderIndex(p.phase) < curPhaseIdx);
    if (!isPast) return p;
    const missed: DatePromise = { ...p, status: "missed" };
    newlyMissed.push(missed);
    return missed;
  });
  return {
    newlyMissed,
    promises: detectDoubleBooking(next).updatedPromises,
  };
}

export function markPromiseKept(promises: readonly DatePromise[], promiseId: string): readonly DatePromise[] {
  const next = promises.map((p): DatePromise => (p.id === promiseId ? { ...p, status: "kept" } : p));
  return detectDoubleBooking(next).updatedPromises;
}

// ── 7. 스마트폰 메신저 (Messenger) ──────────────────────────────────────────

export interface MessengerReplyDelta {
  readonly affection?: Readonly<Record<string, number>>;
  readonly variables?: Readonly<Record<string, number>>;
  readonly switches?: Readonly<Record<string, boolean>>;
}

export interface MessengerFollowUpDraft {
  readonly sender: "npc" | "system";
  readonly text: string;
  readonly timestamp?: string;
  readonly expression?: AutoExpression;
}

export interface MessengerReplyOption {
  readonly id: string;
  readonly text: string;
  readonly condition?: ChoiceConditionRequirement;
  readonly delta?: MessengerReplyDelta;
  readonly followUp?: readonly MessengerFollowUpDraft[];
  readonly schedulePromise?: Omit<DatePromise, "status">;
}

export interface MessengerMessage {
  readonly id: string;
  readonly sender: "npc" | "player" | "system";
  readonly text: string;
  readonly timestamp?: string;
  readonly day?: number;
  readonly phase?: RomanceTimePhase;
  readonly read: boolean;
  readonly expression?: AutoExpression;
  readonly replies?: readonly MessengerReplyOption[];
  readonly repliedOptionId?: string;
}

export interface MessengerThread {
  readonly id: string;
  readonly npcId: string;
  readonly npcName: string;
  readonly avatarUrl?: string;
  readonly avatarResourceId?: string;
  readonly subtitle?: string;
  readonly messages: readonly MessengerMessage[];
  readonly typing?: boolean;
}

export interface MessengerThreadSeed {
  readonly npcId: string;
  readonly npcName: string;
  readonly avatarUrl?: string;
  readonly avatarResourceId?: string;
  readonly subtitle?: string;
}

export function pushMessengerMessage(
  threads: readonly MessengerThread[],
  threadId: string,
  message: MessengerMessage,
  threadSeed?: MessengerThreadSeed,
): readonly MessengerThread[] {
  const idx = threads.findIndex((t) => t.id === threadId);
  if (idx >= 0) {
    const existing = threads[idx]!;
    if (existing.messages.some((m) => m.id === message.id)) return threads;
    const updated: MessengerThread = {
      ...existing,
      messages: [...existing.messages, message],
    };
    return [...threads.slice(0, idx), updated, ...threads.slice(idx + 1)];
  }
  const created: MessengerThread = {
    id: threadId,
    npcId: threadSeed?.npcId ?? threadId,
    npcName: threadSeed?.npcName ?? threadId,
    avatarUrl: threadSeed?.avatarUrl,
    avatarResourceId: threadSeed?.avatarResourceId,
    subtitle: threadSeed?.subtitle,
    messages: [message],
  };
  return [...threads, created];
}

export function getThreadUnreadCount(thread: MessengerThread): number {
  let count = 0;
  for (const msg of thread.messages) {
    if (!msg.read && msg.sender !== "player") count += 1;
  }
  return count;
}

export function getUnreadMessengerCount(threads: readonly MessengerThread[]): number {
  let total = 0;
  for (const thread of threads) {
    total += getThreadUnreadCount(thread);
  }
  return total;
}

export function markThreadRead(threads: readonly MessengerThread[], threadId: string): readonly MessengerThread[] {
  let changed = false;
  const next = threads.map((thread) => {
    if (thread.id !== threadId) return thread;
    const hasUnread = thread.messages.some((m) => !m.read);
    if (!hasUnread) return thread;
    changed = true;
    return {
      ...thread,
      messages: thread.messages.map((m) => (m.read ? m : { ...m, read: true })),
    };
  });
  return changed ? next : threads;
}

export interface ApplyMessengerReplyOptions {
  readonly statDefs?: readonly SocialStatDef[];
  readonly maxAffection?: number;
  readonly minAffection?: number;
  readonly timestamp?: string;
  readonly appendFollowUpImmediately?: boolean;
}

export interface ApplyMessengerReplyResult {
  readonly ok: boolean;
  readonly threads: readonly MessengerThread[];
  readonly option?: MessengerReplyOption;
  readonly appliedAffection: Readonly<Record<string, number>>;
  readonly appliedVariables: Readonly<Record<string, number>>;
  readonly appliedSwitches: Readonly<Record<string, boolean>>;
  readonly followUpMessages: readonly MessengerMessage[];
  readonly scheduledPromise?: DatePromise;
  readonly error?: string;
}

export function applyMessengerReply(
  threads: readonly MessengerThread[],
  threadId: string,
  messageId: string,
  optionId: string,
  session: RomanceSimSession,
  options: ApplyMessengerReplyOptions = {},
): ApplyMessengerReplyResult {
  const emptyResult = (error: string): ApplyMessengerReplyResult => ({
    ok: false,
    threads,
    appliedAffection: {},
    appliedVariables: {},
    appliedSwitches: {},
    followUpMessages: [],
    error,
  });

  const threadIndex = threads.findIndex((t) => t.id === threadId);
  if (threadIndex < 0) return emptyResult("thread-not-found");
  const thread = threads[threadIndex]!;
  const msgIndex = thread.messages.findIndex((m) => m.id === messageId);
  if (msgIndex < 0) return emptyResult("message-not-found");
  const targetMsg = thread.messages[msgIndex]!;
  if (targetMsg.repliedOptionId) return emptyResult("already-replied");
  const option = targetMsg.replies?.find((r) => r.id === optionId);
  if (!option) return emptyResult("option-not-found");

  if (option.condition) {
    const badge = formatChoiceConditionBadge(option.condition, session, options.statDefs);
    if (!badge.met) return emptyResult("condition-not-met");
  }

  const minAff = options.minAffection ?? -100;
  const maxAff = options.maxAffection ?? SOCIAL_FRIENDSHIP_MAX;
  const appliedAffection: Record<string, number> = {};
  const appliedVariables: Record<string, number> = {};
  const appliedSwitches: Record<string, boolean> = {};

  if (option.delta?.affection) {
    session.friendships ??= {};
    for (const [npcId, delta] of Object.entries(option.delta.affection)) {
      if (!Number.isFinite(delta)) continue;
      const prev = session.friendships[npcId] ?? 0;
      const next = Math.max(minAff, Math.min(maxAff, prev + delta));
      session.friendships[npcId] = next;
      appliedAffection[npcId] = delta;
    }
  }
  if (option.delta?.variables) {
    for (const [varId, delta] of Object.entries(option.delta.variables)) {
      if (!Number.isFinite(delta)) continue;
      session.variables[varId] = (session.variables[varId] ?? 0) + delta;
      appliedVariables[varId] = delta;
    }
  }
  if (option.delta?.switches) {
    for (const [swId, value] of Object.entries(option.delta.switches)) {
      session.switches[swId] = Boolean(value);
      appliedSwitches[swId] = Boolean(value);
    }
  }

  const playerReplyMsg: MessengerMessage = {
    id: `${messageId}__reply_${optionId}`,
    sender: "player",
    text: option.text,
    timestamp: options.timestamp ?? targetMsg.timestamp,
    day: targetMsg.day,
    phase: targetMsg.phase,
    read: true,
  };

  const primaryDelta = appliedAffection[thread.npcId] ?? 0;
  const followUpMessages: MessengerMessage[] = (option.followUp ?? []).map((draft, i) => ({
    id: `${messageId}__followup_${optionId}_${i}`,
    sender: draft.sender,
    text: draft.text,
    timestamp: draft.timestamp ?? options.timestamp ?? targetMsg.timestamp,
    day: targetMsg.day,
    phase: targetMsg.phase,
    read: true,
    expression: draft.expression ?? (draft.sender === "npc" ? resolveAutoExpression(primaryDelta) : undefined),
  }));

  const appendFollowUp = options.appendFollowUpImmediately ?? true;
  const updatedMessages: MessengerMessage[] = [
    ...thread.messages.slice(0, msgIndex),
    { ...targetMsg, read: true, repliedOptionId: optionId },
    ...thread.messages.slice(msgIndex + 1),
    playerReplyMsg,
    ...(appendFollowUp ? followUpMessages : []),
  ];

  const updatedThread: MessengerThread = { ...thread, messages: updatedMessages };
  const nextThreads = [
    ...threads.slice(0, threadIndex),
    updatedThread,
    ...threads.slice(threadIndex + 1),
  ];

  const scheduledPromise: DatePromise | undefined = option.schedulePromise
    ? { ...option.schedulePromise, status: "pending" }
    : undefined;

  return {
    ok: true,
    threads: nextThreads,
    option,
    appliedAffection,
    appliedVariables,
    appliedSwitches,
    followUpMessages,
    scheduledPromise,
  };
}

// ── 8. 호감도 단계 & 프로필 요약 ────────────────────────────────────────────

export interface AffectionTierInfo {
  readonly tier: number;
  readonly label: string;
  readonly hearts: number;
  readonly maxHearts: number;
  readonly ratio: number;
}

const AFFECTION_TIER_LABELS = ["낯섦", "아는 사이", "친근함", "설렘", "특별한 사이", "연인"] as const;

export function resolveAffectionTier(value: number, maxValue = SOCIAL_FRIENDSHIP_MAX): AffectionTierInfo {
  const safeMax = Math.max(1, maxValue);
  const clamped = Math.max(0, Math.min(safeMax, Number.isFinite(value) ? value : 0));
  const ratio = clamped / safeMax;
  const hearts = Math.min(5, Math.floor(ratio * 5 + 1e-9));
  const label = AFFECTION_TIER_LABELS[Math.min(AFFECTION_TIER_LABELS.length - 1, hearts)]!;
  return { tier: hearts, label, hearts, maxHearts: 5, ratio };
}

export interface RomanceCharacterProfile {
  readonly npcId: string;
  readonly name: string;
  readonly role?: string;
  readonly avatarUrl?: string;
  readonly affectionVarId?: string;
  readonly maxAffection?: number;
  readonly giftHints?: readonly string[];
  readonly birthdayLabel?: string;
  readonly routeHint?: string;
}
