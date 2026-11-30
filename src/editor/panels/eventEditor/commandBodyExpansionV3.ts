// 3차 확장 이벤트 커맨드 10종 전용 편집 폼.
import {
  BOSS_INTRO_MAX_DURATION_MS,
  BOSS_INTRO_MIN_DURATION_MS,
  BOSS_INTRO_THEME_LABELS,
  BOSS_INTRO_THEMES,
  clampBossIntroDurationMs,
  clampCrisisDurationSec,
  clampHotspotCoord,
  clampLeapDurationMs,
  clampLeapHeightPx,
  clampLeapOffset,
  clampProjectileArcPx,
  clampProjectileDurationMs,
  clampScrollSpeed,
  clampToastDurationMs,
  clampVisionAngle,
  clampVisionRange,
  CRISIS_COUNTDOWN_MODE_LABELS,
  CRISIS_COUNTDOWN_MODES,
  CRISIS_COUNTDOWN_STYLE_LABELS,
  CRISIS_COUNTDOWN_STYLES,
  CRISIS_MAX_DURATION_SEC,
  CRISIS_MIN_DURATION_SEC,
  isBossIntroTheme,
  isCrisisCountdownMode,
  isCrisisCountdownStyle,
  isLockPuzzleMode,
  isProjectileStyle,
  isScrollBackdropStyle,
  isToastTone,
  isVisionConeColor,
  isVisionConeMode,
  LEAP_MAX_DURATION_MS,
  LEAP_MAX_HEIGHT_PX,
  LEAP_MAX_OFFSET,
  LEAP_MIN_DURATION_MS,
  LEAP_MIN_HEIGHT_PX,
  LEAP_MIN_OFFSET,
  LOCK_PUZZLE_MODE_LABELS,
  LOCK_PUZZLE_MODES,
  normalizeLockAnswer,
  PROJECTILE_MAX_ARC_PX,
  PROJECTILE_MAX_DURATION_MS,
  PROJECTILE_MIN_ARC_PX,
  PROJECTILE_MIN_DURATION_MS,
  PROJECTILE_STYLE_LABELS,
  PROJECTILE_STYLES,
  SCROLL_BACKDROP_LABELS,
  SCROLL_BACKDROP_STYLES,
  SCROLL_MAX_SPEED,
  SCROLL_MIN_SPEED,
  TOAST_MAX_DURATION_MS,
  TOAST_MIN_DURATION_MS,
  TOAST_TONE_LABELS,
  TOAST_TONES,
  VISION_CONE_COLOR_LABELS,
  VISION_CONE_COLORS,
  VISION_CONE_MAX_ANGLE,
  VISION_CONE_MAX_RANGE,
  VISION_CONE_MIN_ANGLE,
  VISION_CONE_MIN_RANGE,
  VISION_CONE_MODE_LABELS,
  VISION_CONE_MODES,
  type BossIntroTheme,
  type CrisisCountdownMode,
  type CrisisCountdownStyle,
  type InspectHotspotItem,
  type LockPuzzleMode,
  type ProjectileStyle,
  type ScrollBackdropStyle,
  type ToastTone,
  type VisionConeColor,
  type VisionConeMode,
} from "@/project/expansionCommandsV3";
import type { Command, EmoteTarget, ShowAnimationTarget } from "@/project/types";
import { el } from "@/util/dom";
import { databasePicker } from "./conditionForm";
import { segmentedSelect, type SegmentOption } from "./recordPicker";
import type { CommandEditContext } from "./types";

const BOOL_SEGMENTS = [
  { value: "true", key: "true", label: "예" },
  { value: "false", key: "false", label: "아니오" },
] as const satisfies readonly SegmentOption<"true" | "false">[];

const EMOTE_TARGET_SEGMENTS = [
  { value: "self", key: "self", label: "이 이벤트" },
  { value: "player", key: "player", label: "주인공" },
  { value: "event", key: "event", label: "다른 이벤트" },
] as const satisfies readonly SegmentOption<"self" | "player" | "event">[];

const FULL_TARGET_SEGMENTS = [
  { value: "self", key: "self", label: "이 이벤트" },
  { value: "player", key: "player", label: "주인공" },
  { value: "event", key: "event", label: "다른 이벤트" },
  { value: "position", key: "position", label: "좌표" },
] as const satisfies readonly SegmentOption<"self" | "player" | "event" | "position">[];

function shell(testid: string): HTMLElement {
  return el("div", {
    class: "page3-command-body actor-m2-command-body cream-command-form",
    dataset: { testid },
  });
}

function fieldBlock(label: string, control: HTMLElement, testid?: string): HTMLElement {
  return el("div", {
    class: "field",
    ...(testid ? { dataset: { testid } } : {}),
    children: [el("span", { text: label }), control],
  });
}

function textInput(value: string, ariaLabel: string, testid: string, placeholder = ""): HTMLInputElement {
  return el("input", {
    class: "actor-m2-number-input",
    attrs: { type: "text", "aria-label": ariaLabel, placeholder },
    value,
    dataset: { testid },
  }) as HTMLInputElement;
}

function numberInput(value: number, ariaLabel: string, testid: string, min?: number, max?: number): HTMLInputElement {
  const node = el("input", {
    class: "actor-m2-number-input",
    attrs: {
      type: "number",
      step: "1",
      "aria-label": ariaLabel,
      ...(min !== undefined ? { min: String(min) } : {}),
      ...(max !== undefined ? { max: String(max) } : {}),
    },
    value: String(value),
    dataset: { testid },
  }) as HTMLInputElement;
  return node;
}

function setHiddenRow(node: HTMLElement, hidden: boolean): void {
  node.hidden = hidden;
  node.style.display = hidden ? "none" : "";
}

function recordPickerField(
  kind: "switch" | "variable",
  initial: string,
  testId: string,
  onChange: () => void
): { readonly root: HTMLElement; readonly getValue: () => string } {
  let current = initial;
  const root = databasePicker(
    kind,
    current,
    (nextId) => {
      current = nextId;
      onChange();
    },
    testId
  );
  return { root, getValue: () => current };
}

function emoteTargetKind(target: EmoteTarget): "self" | "player" | "event" {
  if (target === "player") return "player";
  return target.eventId ? "event" : "self";
}

function fullTargetKind(target: ShowAnimationTarget): "self" | "player" | "event" | "position" {
  if (target === "player") return "player";
  if ("eventId" in target) return target.eventId ? "event" : "self";
  return "position";
}

// ============================================================================
// 1. 장면 포인트 조사 (inspectHotspot)
// ============================================================================
function serializeHotspots(items: readonly InspectHotspotItem[]): string {
  return items
    .map((h) => `${h.label} | ${h.x},${h.y} | ${h.clueText}${h.switchId ? ` | ${h.switchId}` : ""}`)
    .join("\n");
}

function parseHotspots(raw: string): InspectHotspotItem[] {
  const lines = raw
    .replace(/\r\n/g, "\n")
    .split("\n")
    .map((l) => l.trim())
    .filter(Boolean);
  const items: InspectHotspotItem[] = [];
  lines.forEach((line, idx) => {
    const parts = line.split("|").map((p) => p.trim());
    const label = parts[0] || `조사 지점 ${idx + 1}`;
    const coords = (parts[1] || "").split(",").map((n) => Number(n.trim()));
    const x = clampHotspotCoord(coords[0], 25 + ((idx * 24) % 60));
    const y = clampHotspotCoord(coords[1], 32 + ((idx * 22) % 45));
    const clueText = parts[2] || `${label}을(를) 살펴보았다.`;
    const switchId = parts[3]?.trim() || undefined;
    items.push({ label, x, y, clueText, ...(switchId ? { switchId } : {}) });
  });
  return items.length > 0
    ? items
    : [{ label: "책상 서랍", x: 32, y: 46, clueText: "낡은 열쇠 자국이 남아 있다." }];
}

export function inspectHotspotBody(
  context: CommandEditContext,
  cmd: Extract<Command, { kind: "inspectHotspot" }>
): HTMLElement {
  const wrap = shell("inspect-hotspot-command-body");
  const title = textInput(cmd.title ?? "", "조사 장면 제목", "inspect-hotspot-title-input", "예: 등대지기 책상 조사");
  const subtitle = textInput(cmd.subtitle ?? "", "초기 안내 문구", "inspect-hotspot-subtitle-input", "예: 수상한 흔적을 모두 클릭해 살펴보세요");
  const textarea = el("textarea", {
    class: "actor-m2-textarea",
    attrs: {
      rows: "4",
      "aria-label": "핫스팟 목록 (이름 | X,Y | 단서 대사 | 스위치ID)",
      placeholder: "책상 서랍 | 30,45 | 녹슨 열쇠가 들어 있다. | sw_clue_1",
    },
    dataset: { testid: "inspect-hotspot-items-textarea" },
  }) as HTMLTextAreaElement;
  textarea.value = serializeHotspots(cmd.hotspots ?? []);

  const allowCancel = segmentedSelect({
    options: BOOL_SEGMENTS,
    value: cmd.allowCancel === false ? "false" : "true",
    testid: "inspect-hotspot-allow-cancel-select",
    ariaLabel: "중도 닫기 허용",
  });
  const completedSw = recordPickerField("switch", cmd.completedSwitchId ?? "", "inspect-hotspot-completed-switch", () => commit());

  const commit = (): void => {
    const swId = completedSw.getValue();
    context.actions.replaceCommand(context.path, {
      kind: "inspectHotspot",
      title: title.value,
      ...(subtitle.value.trim() ? { subtitle: subtitle.value.trim() } : {}),
      hotspots: parseHotspots(textarea.value),
      allowCancel: allowCancel.select.value === "true",
      ...(swId ? { completedSwitchId: swId } : {}),
    });
  };

  title.addEventListener("input", commit);
  subtitle.addEventListener("input", commit);
  textarea.addEventListener("input", commit);
  allowCancel.select.addEventListener("change", commit);

  wrap.append(
    fieldBlock("조사 화면 제목", title, "inspect-hotspot-title-field"),
    fieldBlock("하단 안내 문구 (선택)", subtitle, "inspect-hotspot-subtitle-field"),
    fieldBlock("핫스팟 목록 (한 줄에 하나: 이름 | X%,Y% | 단서 문구 | 스위치ID)", textarea, "inspect-hotspot-items-field"),
    fieldBlock("중도 닫기 허용", allowCancel.root, "inspect-hotspot-cancel-field"),
    fieldBlock("전체 조사 완료 스위치 (선택)", completedSw.root, "inspect-hotspot-switch-field")
  );
  return wrap;
}

// ============================================================================
// 2. 다이얼 · 자물쇠 퍼즐 (combinationLock)
// ============================================================================
const LOCK_MODE_SEGMENTS = LOCK_PUZZLE_MODES.map((m) => ({
  value: m,
  key: m,
  label: LOCK_PUZZLE_MODE_LABELS[m],
})) as readonly SegmentOption<LockPuzzleMode>[];

export function combinationLockBody(
  context: CommandEditContext,
  cmd: Extract<Command, { kind: "combinationLock" }>
): HTMLElement {
  const wrap = shell("combination-lock-command-body");
  const initialMode = isLockPuzzleMode(cmd.mode) ? cmd.mode : "digits";
  const prompt = textInput(cmd.prompt ?? "", "자물쇠 안내 문구", "combination-lock-prompt-input", "예: 금고의 세 자리 다이얼을 맞추세요");
  const mode = segmentedSelect({
    options: LOCK_MODE_SEGMENTS,
    value: initialMode,
    testid: "combination-lock-mode-select",
    ariaLabel: "자물쇠 종류",
  });
  const answer = textInput(
    normalizeLockAnswer(cmd.answer, initialMode),
    "정답 조합 (2~6칸)",
    "combination-lock-answer-input",
    "숫자 예: 739 · 룬 예: ▲▶▼ · 보석 예: 적청녹"
  );
  const allowCancel = segmentedSelect({
    options: BOOL_SEGMENTS,
    value: cmd.allowCancel === false ? "false" : "true",
    testid: "combination-lock-cancel-select",
    ariaLabel: "취소 허용",
  });
  const successSw = recordPickerField("switch", cmd.successSwitchId ?? "", "combination-lock-success-switch", () => commit());

  const commit = (): void => {
    const nextMode = isLockPuzzleMode(mode.select.value) ? mode.select.value : "digits";
    const normalized = normalizeLockAnswer(answer.value, nextMode);
    const swId = successSw.getValue();
    context.actions.replaceCommand(context.path, {
      kind: "combinationLock",
      ...(prompt.value.trim() ? { prompt: prompt.value.trim() } : {}),
      mode: nextMode,
      answer: normalized,
      allowCancel: allowCancel.select.value === "true",
      ...(swId ? { successSwitchId: swId } : {}),
    });
  };

  prompt.addEventListener("input", commit);
  mode.select.addEventListener("change", () => {
    const nextMode = isLockPuzzleMode(mode.select.value) ? mode.select.value : "digits";
    answer.value = normalizeLockAnswer(answer.value, nextMode);
    commit();
  });
  answer.addEventListener("input", commit);
  allowCancel.select.addEventListener("change", commit);

  wrap.append(
    fieldBlock("안내 문구", prompt, "combination-lock-prompt-field"),
    fieldBlock("다이얼 방식", mode.root, "combination-lock-mode-field"),
    fieldBlock("정답 조합 (2~6자리)", answer, "combination-lock-answer-field"),
    fieldBlock("취소 허용 (Esc)", allowCancel.root, "combination-lock-cancel-field"),
    fieldBlock("해제 성공 스위치 (선택)", successSw.root, "combination-lock-switch-field")
  );
  return wrap;
}

// ============================================================================
// 3. 점프 · 포물선 도약 (characterLeap)
// ============================================================================
export function characterLeapBody(
  context: CommandEditContext,
  cmd: Extract<Command, { kind: "characterLeap" }>
): HTMLElement {
  const wrap = shell("character-leap-command-body");
  const target = segmentedSelect({
    options: EMOTE_TARGET_SEGMENTS,
    value: emoteTargetKind(cmd.target),
    testid: "character-leap-target-select",
    ariaLabel: "도약 대상",
  });
  const eventId = textInput(
    typeof cmd.target === "object" ? cmd.target.eventId : "",
    "대상 이벤트 ID",
    "character-leap-event-id-input",
    "예: ev_npc_1"
  );
  const dx = numberInput(clampLeapOffset(cmd.dx), "가로 이동 칸(dx)", "character-leap-dx-input", LEAP_MIN_OFFSET, LEAP_MAX_OFFSET);
  const dy = numberInput(clampLeapOffset(cmd.dy), "세로 이동 칸(dy)", "character-leap-dy-input", LEAP_MIN_OFFSET, LEAP_MAX_OFFSET);
  const heightPx = numberInput(clampLeapHeightPx(cmd.heightPx), "점프 높이(px)", "character-leap-height-input", LEAP_MIN_HEIGHT_PX, LEAP_MAX_HEIGHT_PX);
  const duration = numberInput(clampLeapDurationMs(cmd.durationMs), "도약 시간(ms)", "character-leap-duration-input", LEAP_MIN_DURATION_MS, LEAP_MAX_DURATION_MS);
  const dust = segmentedSelect({
    options: BOOL_SEGMENTS,
    value: cmd.dustEffect === false ? "false" : "true",
    testid: "character-leap-dust-select",
    ariaLabel: "착지 먼지 연출",
  });
  const wait = segmentedSelect({
    options: BOOL_SEGMENTS,
    value: cmd.wait === false ? "false" : "true",
    testid: "character-leap-wait-select",
    ariaLabel: "착지까지 대기",
  });

  const eventField = fieldBlock("대상 이벤트 ID", eventId, "character-leap-event-field");
  const sync = (): void => {
    setHiddenRow(eventField, target.select.value !== "event");
  };

  const commit = (): void => {
    const tKind = target.select.value;
    const nextTarget: EmoteTarget =
      tKind === "player"
        ? "player"
        : { eventId: tKind === "event" ? (eventId.value.trim() || "ev_target") : "" };
    context.actions.replaceCommand(context.path, {
      kind: "characterLeap",
      target: nextTarget,
      dx: clampLeapOffset(Number(dx.value)),
      dy: clampLeapOffset(Number(dy.value)),
      heightPx: clampLeapHeightPx(Number(heightPx.value)),
      durationMs: clampLeapDurationMs(Number(duration.value)),
      passabilityCheck: cmd.passabilityCheck !== false,
      dustEffect: dust.select.value === "true",
      wait: wait.select.value === "true",
    });
  };

  target.select.addEventListener("change", () => {
    sync();
    commit();
  });
  for (const inp of [eventId, dx, dy, heightPx, duration]) {
    inp.addEventListener("input", commit);
    inp.addEventListener("change", commit);
  }
  dust.select.addEventListener("change", commit);
  wait.select.addEventListener("change", commit);
  sync();

  const offsetRow = el("div", {
    class: "actor-m2-coord-row",
    children: [fieldBlock("가로 이동 (dx 칸)", dx), fieldBlock("세로 이동 (dy 칸)", dy)],
  });
  const timingRow = el("div", {
    class: "actor-m2-coord-row",
    children: [fieldBlock("도약 높이 (px)", heightPx), fieldBlock("도약 시간 (ms)", duration)],
  });

  wrap.append(
    fieldBlock("누가 뛰나요", target.root, "character-leap-target-field"),
    eventField,
    offsetRow,
    timingRow,
    fieldBlock("착지 먼지 효과", dust.root, "character-leap-dust-field"),
    fieldBlock("착지까지 대기", wait.root, "character-leap-wait-field")
  );
  return wrap;
}

// ============================================================================
// 4. 투사체 · 원거리 투척 (throwProjectile)
// ============================================================================
const PROJ_STYLE_SEGMENTS = PROJECTILE_STYLES.map((s) => ({
  value: s,
  key: s,
  label: PROJECTILE_STYLE_LABELS[s],
})) as readonly SegmentOption<ProjectileStyle>[];

export function throwProjectileBody(
  context: CommandEditContext,
  cmd: Extract<Command, { kind: "throwProjectile" }>
): HTMLElement {
  const wrap = shell("throw-projectile-command-body");
  const style = segmentedSelect({
    options: PROJ_STYLE_SEGMENTS,
    value: isProjectileStyle(cmd.style) ? cmd.style : "arrow",
    testid: "throw-projectile-style-select",
    ariaLabel: "투사체 외형",
  });
  const from = segmentedSelect({
    options: EMOTE_TARGET_SEGMENTS,
    value: emoteTargetKind(cmd.from),
    testid: "throw-projectile-from-select",
    ariaLabel: "발사 위치",
  });
  const fromEventId = textInput(typeof cmd.from === "object" ? cmd.from.eventId : "", "발사 이벤트 ID", "throw-projectile-from-event-input");

  const to = segmentedSelect({
    options: FULL_TARGET_SEGMENTS,
    value: fullTargetKind(cmd.to),
    testid: "throw-projectile-to-select",
    ariaLabel: "착탄 목표",
  });
  const toEventId = textInput(
    typeof cmd.to === "object" && "eventId" in cmd.to ? cmd.to.eventId : "",
    "착탄 이벤트 ID",
    "throw-projectile-to-event-input"
  );
  const toX = numberInput(typeof cmd.to === "object" && "x" in cmd.to ? cmd.to.x : 8, "목표 X", "throw-projectile-x-input");
  const toY = numberInput(typeof cmd.to === "object" && "y" in cmd.to ? cmd.to.y : 5, "목표 Y", "throw-projectile-y-input");
  const arc = numberInput(clampProjectileArcPx(cmd.arcHeightPx), "곡사 높이(px)", "throw-projectile-arc-input", PROJECTILE_MIN_ARC_PX, PROJECTILE_MAX_ARC_PX);
  const duration = numberInput(clampProjectileDurationMs(cmd.durationMs), "비행 시간(ms)", "throw-projectile-duration-input", PROJECTILE_MIN_DURATION_MS, PROJECTILE_MAX_DURATION_MS);
  const wait = segmentedSelect({
    options: BOOL_SEGMENTS,
    value: cmd.wait === false ? "false" : "true",
    testid: "throw-projectile-wait-select",
    ariaLabel: "착탄까지 대기",
  });
  const hitSw = recordPickerField("switch", cmd.hitSwitchId ?? "", "throw-projectile-hit-switch", () => commit());

  const fromEventRow = fieldBlock("발사 이벤트 ID", fromEventId);
  const toEventRow = fieldBlock("착탄 이벤트 ID", toEventId);
  const toCoordRow = el("div", {
    class: "actor-m2-coord-row",
    children: [fieldBlock("목표 X", toX), fieldBlock("목표 Y", toY)],
  });

  const sync = (): void => {
    setHiddenRow(fromEventRow, from.select.value !== "event");
    setHiddenRow(toEventRow, to.select.value !== "event");
    setHiddenRow(toCoordRow, to.select.value !== "position");
  };

  const commit = (): void => {
    const nextFrom: EmoteTarget =
      from.select.value === "player"
        ? "player"
        : { eventId: from.select.value === "event" ? (fromEventId.value.trim() || "ev_src") : "" };
    const nextTo: ShowAnimationTarget =
      to.select.value === "player"
        ? "player"
        : to.select.value === "position"
          ? { x: Math.trunc(Number(toX.value) || 0), y: Math.trunc(Number(toY.value) || 0) }
          : { eventId: to.select.value === "event" ? (toEventId.value.trim() || "ev_dst") : "" };
    const nextStyle = isProjectileStyle(style.select.value) ? style.select.value : "arrow";
    const swId = hitSw.getValue();
    context.actions.replaceCommand(context.path, {
      kind: "throwProjectile",
      from: nextFrom,
      to: nextTo,
      style: nextStyle,
      arcHeightPx: clampProjectileArcPx(Number(arc.value)),
      durationMs: clampProjectileDurationMs(Number(duration.value)),
      ...(swId ? { hitSwitchId: swId } : {}),
      wait: wait.select.value === "true",
    });
  };

  style.select.addEventListener("change", commit);
  from.select.addEventListener("change", () => {
    sync();
    commit();
  });
  to.select.addEventListener("change", () => {
    sync();
    commit();
  });
  for (const inp of [fromEventId, toEventId, toX, toY, arc, duration]) {
    inp.addEventListener("input", commit);
    inp.addEventListener("change", commit);
  }
  wait.select.addEventListener("change", commit);
  sync();

  wrap.append(
    fieldBlock("투사체 외형", style.root),
    fieldBlock("발사 주체", from.root),
    fromEventRow,
    fieldBlock("착탄 대상", to.root),
    toEventRow,
    toCoordRow,
    el("div", { class: "actor-m2-coord-row", children: [fieldBlock("곡사 높이 (px)", arc), fieldBlock("비행 시간 (ms)", duration)] }),
    fieldBlock("명중 판정 스위치 (선택)", hitSw.root),
    fieldBlock("착탄까지 대기", wait.root)
  );
  return wrap;
}

// ============================================================================
// 5. 획득 · 알림 토스트 (toastNotification)
// ============================================================================
const TOAST_TONE_SEGMENTS = TOAST_TONES.map((t) => ({
  value: t,
  key: t,
  label: TOAST_TONE_LABELS[t],
})) as readonly SegmentOption<ToastTone>[];

export function toastNotificationBody(
  context: CommandEditContext,
  cmd: Extract<Command, { kind: "toastNotification" }>
): HTMLElement {
  const wrap = shell("toast-notification-command-body");
  const title = textInput(cmd.title ?? "", "알림 제목", "toast-notification-title-input", "예: 달빛 약초 ×3 획득!");
  const subtitle = textInput(cmd.subtitle ?? "", "보조 문구", "toast-notification-subtitle-input", "예: 가방에 보관되었습니다");
  const tone = segmentedSelect({
    options: TOAST_TONE_SEGMENTS,
    value: isToastTone(cmd.tone) ? cmd.tone : "item",
    testid: "toast-notification-tone-select",
    ariaLabel: "토스트 성격",
  });
  const duration = numberInput(clampToastDurationMs(cmd.durationMs), "표시 시간(ms)", "toast-notification-duration-input", TOAST_MIN_DURATION_MS, TOAST_MAX_DURATION_MS);
  const grantGold = numberInput(cmd.grantGold ?? 0, "동시 지급 골드", "toast-notification-gold-input", 0, 999999);
  const wait = segmentedSelect({
    options: BOOL_SEGMENTS,
    value: cmd.wait ? "true" : "false",
    testid: "toast-notification-wait-select",
    ariaLabel: "사라질 때까지 대기",
  });

  const commit = (): void => {
    const nextTone = isToastTone(tone.select.value) ? tone.select.value : "item";
    const goldAmt = Math.max(0, Math.trunc(Number(grantGold.value) || 0));
    context.actions.replaceCommand(context.path, {
      kind: "toastNotification",
      title: title.value,
      ...(subtitle.value.trim() ? { subtitle: subtitle.value.trim() } : {}),
      tone: nextTone,
      durationMs: clampToastDurationMs(Number(duration.value)),
      ...(cmd.grantItemId ? { grantItemId: cmd.grantItemId, grantCount: cmd.grantCount ?? 1 } : {}),
      ...(goldAmt > 0 ? { grantGold: goldAmt } : {}),
      ...(wait.select.value === "true" ? { wait: true } : {}),
    });
  };

  title.addEventListener("input", commit);
  subtitle.addEventListener("input", commit);
  tone.select.addEventListener("change", commit);
  duration.addEventListener("input", commit);
  duration.addEventListener("change", commit);
  grantGold.addEventListener("input", commit);
  grantGold.addEventListener("change", commit);
  wait.select.addEventListener("change", commit);

  wrap.append(
    fieldBlock("알림 문구", title),
    fieldBlock("보조 설명 (선택)", subtitle),
    fieldBlock("배지 테마", tone.root),
    el("div", { class: "actor-m2-coord-row", children: [fieldBlock("표시 시간 (ms)", duration), fieldBlock("동시 골드 보상 (선택)", grantGold)] }),
    fieldBlock("사라질 때까지 대기", wait.root)
  );
  return wrap;
}

// ============================================================================
// 6. 보스 · 강적 등장 컷인 (bossIntroCard)
// ============================================================================
const BOSS_THEME_SEGMENTS = BOSS_INTRO_THEMES.map((t) => ({
  value: t,
  key: t,
  label: BOSS_INTRO_THEME_LABELS[t],
})) as readonly SegmentOption<BossIntroTheme>[];

export function bossIntroCardBody(
  context: CommandEditContext,
  cmd: Extract<Command, { kind: "bossIntroCard" }>
): HTMLElement {
  const wrap = shell("boss-intro-card-command-body");
  const epithet = textInput(cmd.epithet ?? "", "칭호 · 이명", "boss-intro-epithet-input", "예: 심연의 파수꾼");
  const title = textInput(cmd.title ?? "", "보스 · 강적 이름", "boss-intro-title-input", "예: 크라켄 로드");
  const subtitle = textInput(cmd.subtitle ?? "", "하단 부제", "boss-intro-subtitle-input", "예: 북쪽 등대 지하 해구");
  const theme = segmentedSelect({
    options: BOSS_THEME_SEGMENTS,
    value: isBossIntroTheme(cmd.theme) ? cmd.theme : "boss",
    testid: "boss-intro-theme-select",
    ariaLabel: "컷인 테마",
  });
  const duration = numberInput(clampBossIntroDurationMs(cmd.durationMs), "표시 시간(ms)", "boss-intro-duration-input", BOSS_INTRO_MIN_DURATION_MS, BOSS_INTRO_MAX_DURATION_MS);
  const wait = segmentedSelect({
    options: BOOL_SEGMENTS,
    value: cmd.wait === false ? "false" : "true",
    testid: "boss-intro-wait-select",
    ariaLabel: "연출 완료까지 대기",
  });

  const commit = (): void => {
    const nextTheme = isBossIntroTheme(theme.select.value) ? theme.select.value : "boss";
    context.actions.replaceCommand(context.path, {
      kind: "bossIntroCard",
      title: title.value,
      ...(epithet.value.trim() ? { epithet: epithet.value.trim() } : {}),
      ...(subtitle.value.trim() ? { subtitle: subtitle.value.trim() } : {}),
      theme: nextTheme,
      durationMs: clampBossIntroDurationMs(Number(duration.value)),
      wait: wait.select.value === "true",
    });
  };

  epithet.addEventListener("input", commit);
  title.addEventListener("input", commit);
  subtitle.addEventListener("input", commit);
  theme.select.addEventListener("change", commit);
  duration.addEventListener("input", commit);
  duration.addEventListener("change", commit);
  wait.select.addEventListener("change", commit);

  wrap.append(
    fieldBlock("칭호 · 이명 (선택)", epithet),
    fieldBlock("보스 · 강적 본명", title),
    fieldBlock("하단 부제 (선택)", subtitle),
    fieldBlock("연출 테마", theme.root),
    fieldBlock("표시 시간 (ms)", duration),
    fieldBlock("연출 완료까지 대기", wait.root)
  );
  return wrap;
}

// ============================================================================
// 7. 4방향 행동 선택 휠 (radialChoiceWheel)
// ============================================================================
export function radialChoiceWheelBody(
  context: CommandEditContext,
  cmd: Extract<Command, { kind: "radialChoiceWheel" }>
): HTMLElement {
  const wrap = shell("radial-choice-wheel-command-body");
  const prompt = textInput(cmd.prompt ?? "", "안내 문구", "radial-wheel-prompt-input", "예: 어떤 행동을 할까요?");
  const upLabel = textInput(cmd.upLabel ?? "", "위쪽(▲=1) 선택지", "radial-wheel-up-input", "예: 자세히 살피기");
  const rightLabel = textInput(cmd.rightLabel ?? "", "오른쪽(▶=2) 선택지", "radial-wheel-right-input", "예: 손으로 밀기");
  const downLabel = textInput(cmd.downLabel ?? "", "아래쪽(▼=3) 선택지", "radial-wheel-down-input", "예: 아이템 사용");
  const leftLabel = textInput(cmd.leftLabel ?? "", "왼쪽(◀=4) 선택지", "radial-wheel-left-input", "예: 물러서기");
  const varPicker = recordPickerField("variable", cmd.variableId ?? "", "radial-wheel-variable", () => commit());
  const allowCancel = segmentedSelect({
    options: BOOL_SEGMENTS,
    value: cmd.allowCancel === false ? "false" : "true",
    testid: "radial-wheel-cancel-select",
    ariaLabel: "취소 허용 (Esc=0)",
  });

  const commit = (): void => {
    context.actions.replaceCommand(context.path, {
      kind: "radialChoiceWheel",
      ...(prompt.value.trim() ? { prompt: prompt.value.trim() } : {}),
      upLabel: upLabel.value,
      rightLabel: rightLabel.value,
      ...(downLabel.value.trim() ? { downLabel: downLabel.value.trim() } : {}),
      ...(leftLabel.value.trim() ? { leftLabel: leftLabel.value.trim() } : {}),
      variableId: varPicker.getValue(),
      allowCancel: allowCancel.select.value === "true",
    });
  };

  for (const inp of [prompt, upLabel, rightLabel, downLabel, leftLabel]) {
    inp.addEventListener("input", commit);
  }
  allowCancel.select.addEventListener("change", commit);

  wrap.append(
    fieldBlock("상단 질문 (선택)", prompt),
    el("div", { class: "actor-m2-coord-row", children: [fieldBlock("▲ 위쪽 행동 (값 1)", upLabel), fieldBlock("▶ 오른쪽 행동 (값 2)", rightLabel)] }),
    el("div", { class: "actor-m2-coord-row", children: [fieldBlock("▼ 아래쪽 행동 (값 3, 선택)", downLabel), fieldBlock("◀ 왼쪽 행동 (값 4, 선택)", leftLabel)] }),
    fieldBlock("선택 결과 저장 변수", varPicker.root),
    fieldBlock("취소 허용 (Esc → 값 0)", allowCancel.root)
  );
  return wrap;
}

// ============================================================================
// 8. 서사 · 스태프롤 스크롤 (scrollingText)
// ============================================================================
const SCROLL_BG_SEGMENTS = SCROLL_BACKDROP_STYLES.map((b) => ({
  value: b,
  key: b,
  label: SCROLL_BACKDROP_LABELS[b],
})) as readonly SegmentOption<ScrollBackdropStyle>[];

export function scrollingTextBody(
  context: CommandEditContext,
  cmd: Extract<Command, { kind: "scrollingText" }>
): HTMLElement {
  const wrap = shell("scrolling-text-command-body");
  const heading = textInput(cmd.heading ?? "", "상단 제목", "scrolling-text-heading-input", "예: 제 1 부 완결 — 안개 너머로");
  const body = el("textarea", {
    class: "actor-m2-textarea",
    attrs: { rows: "5", "aria-label": "스크롤 본문", placeholder: "아래에서 위로 올라갈 서사나 크레딧을 적으세요." },
    dataset: { testid: "scrolling-text-body-textarea" },
  }) as HTMLTextAreaElement;
  body.value = cmd.body ?? "";
  const backdrop = segmentedSelect({
    options: SCROLL_BG_SEGMENTS,
    value: isScrollBackdropStyle(cmd.backdrop) ? cmd.backdrop : "dim",
    testid: "scrolling-text-backdrop-select",
    ariaLabel: "배경 어둡기",
  });
  const speed = numberInput(clampScrollSpeed(cmd.speedPxPerSec), "스크롤 속도(px/s)", "scrolling-text-speed-input", SCROLL_MIN_SPEED, SCROLL_MAX_SPEED);
  const skippable = segmentedSelect({
    options: BOOL_SEGMENTS,
    value: cmd.skippable === false ? "false" : "true",
    testid: "scrolling-text-skippable-select",
    ariaLabel: "건너뛰기 허용",
  });

  const commit = (): void => {
    const nextBg = isScrollBackdropStyle(backdrop.select.value) ? backdrop.select.value : "dim";
    context.actions.replaceCommand(context.path, {
      kind: "scrollingText",
      ...(heading.value.trim() ? { heading: heading.value.trim() } : {}),
      body: body.value,
      backdrop: nextBg,
      speedPxPerSec: clampScrollSpeed(Number(speed.value)),
      skippable: skippable.select.value === "true",
    });
  };

  heading.addEventListener("input", commit);
  body.addEventListener("input", commit);
  backdrop.select.addEventListener("change", commit);
  speed.addEventListener("input", commit);
  speed.addEventListener("change", commit);
  skippable.select.addEventListener("change", commit);

  wrap.append(
    fieldBlock("머리말 제목 (선택)", heading),
    fieldBlock("스크롤 자막 · 크레딧 본문", body),
    fieldBlock("배경 처리", backdrop.root),
    fieldBlock("올라가는 속도 (px/초)", speed),
    fieldBlock("건너뛰기 버튼 허용 (Esc)", skippable.root)
  );
  return wrap;
}

// ============================================================================
// 9. 경비 시야각 콘 표시 (visionCone)
// ============================================================================
const VISION_MODE_SEGMENTS = VISION_CONE_MODES.map((m) => ({
  value: m,
  key: m,
  label: VISION_CONE_MODE_LABELS[m],
})) as readonly SegmentOption<VisionConeMode>[];

const VISION_COLOR_SEGMENTS = VISION_CONE_COLORS.map((c) => ({
  value: c,
  key: c,
  label: VISION_CONE_COLOR_LABELS[c],
})) as readonly SegmentOption<VisionConeColor>[];

export function visionConeBody(
  context: CommandEditContext,
  cmd: Extract<Command, { kind: "visionCone" }>
): HTMLElement {
  const wrap = shell("vision-cone-command-body");
  const mode = segmentedSelect({
    options: VISION_MODE_SEGMENTS,
    value: isVisionConeMode(cmd.mode) ? cmd.mode : "enable",
    testid: "vision-cone-mode-select",
    ariaLabel: "시야 동작",
  });
  const targetEventId = textInput(cmd.targetEventId ?? "", "경비 이벤트 ID (비우면 이 이벤트)", "vision-cone-event-input", "비우면 이 이벤트");
  const range = numberInput(clampVisionRange(cmd.rangeTiles), "감지 거리(칸)", "vision-cone-range-input", VISION_CONE_MIN_RANGE, VISION_CONE_MAX_RANGE);
  const angle = numberInput(clampVisionAngle(cmd.angleDeg), "시야각(도)", "vision-cone-angle-input", VISION_CONE_MIN_ANGLE, VISION_CONE_MAX_ANGLE);
  const color = segmentedSelect({
    options: VISION_COLOR_SEGMENTS,
    value: isVisionConeColor(cmd.color) ? cmd.color : "amber",
    testid: "vision-cone-color-select",
    ariaLabel: "시야 색상",
  });
  const detectedSw = recordPickerField("switch", cmd.detectedSwitchId ?? "", "vision-cone-detected-switch", () => commit());

  const activeDetails = el("div", {
    class: "page3-command-body",
    children: [
      el("div", { class: "actor-m2-coord-row", children: [fieldBlock("사거리 (1~8칸)", range), fieldBlock("시야각 (25~150°)", angle)] }),
      fieldBlock("시야 색상", color.root),
      fieldBlock("발각 스위치 (선택)", detectedSw.root),
    ],
  });

  const sync = (): void => {
    setHiddenRow(activeDetails, mode.select.value !== "enable");
  };

  const commit = (): void => {
    const nextMode = isVisionConeMode(mode.select.value) ? mode.select.value : "enable";
    const nextColor = isVisionConeColor(color.select.value) ? color.select.value : "amber";
    const swId = detectedSw.getValue();
    context.actions.replaceCommand(context.path, {
      kind: "visionCone",
      ...(targetEventId.value.trim() ? { targetEventId: targetEventId.value.trim() } : {}),
      mode: nextMode,
      ...(nextMode === "enable"
        ? {
            rangeTiles: clampVisionRange(Number(range.value)),
            angleDeg: clampVisionAngle(Number(angle.value)),
            color: nextColor,
            ...(swId ? { detectedSwitchId: swId } : {}),
          }
        : {}),
    });
  };

  mode.select.addEventListener("change", () => {
    sync();
    commit();
  });
  for (const inp of [targetEventId, range, angle]) {
    inp.addEventListener("input", commit);
    inp.addEventListener("change", commit);
  }
  color.select.addEventListener("change", commit);
  sync();

  wrap.append(
    fieldBlock("동작", mode.root),
    fieldBlock("대상 경비 이벤트 ID (비우면 이 이벤트)", targetEventId),
    activeDetails
  );
  return wrap;
}

// ============================================================================
// 10. 위기 탈출 카운트다운 (crisisCountdown)
// ============================================================================
const CRISIS_MODE_SEGMENTS = CRISIS_COUNTDOWN_MODES.map((m) => ({
  value: m,
  key: m,
  label: CRISIS_COUNTDOWN_MODE_LABELS[m],
})) as readonly SegmentOption<CrisisCountdownMode>[];

const CRISIS_STYLE_SEGMENTS = CRISIS_COUNTDOWN_STYLES.map((s) => ({
  value: s,
  key: s,
  label: CRISIS_COUNTDOWN_STYLE_LABELS[s],
})) as readonly SegmentOption<CrisisCountdownStyle>[];

export function crisisCountdownBody(
  context: CommandEditContext,
  cmd: Extract<Command, { kind: "crisisCountdown" }>
): HTMLElement {
  const wrap = shell("crisis-countdown-command-body");
  const mode = segmentedSelect({
    options: CRISIS_MODE_SEGMENTS,
    value: isCrisisCountdownMode(cmd.mode) ? cmd.mode : "start",
    testid: "crisis-countdown-mode-select",
    ariaLabel: "카운트다운 동작",
  });
  const label = textInput(cmd.label ?? "", "경고 문구", "crisis-countdown-label-input", "예: 신전 붕괴까지");
  const durationSec = numberInput(clampCrisisDurationSec(cmd.durationSec), "제한 시간(초)", "crisis-countdown-duration-input", CRISIS_MIN_DURATION_SEC, CRISIS_MAX_DURATION_SEC);
  const style = segmentedSelect({
    options: CRISIS_STYLE_SEGMENTS,
    value: isCrisisCountdownStyle(cmd.style) ? cmd.style : "danger",
    testid: "crisis-countdown-style-select",
    ariaLabel: "위기 테마",
  });
  const expireSw = recordPickerField("switch", cmd.expireSwitchId ?? "", "crisis-countdown-expire-switch", () => commit());

  const startDetails = el("div", {
    class: "page3-command-body",
    children: [
      fieldBlock("상단 경고 문구", label),
      fieldBlock("제한 시간 (초)", durationSec),
      fieldBlock("위기 테마", style.root),
      fieldBlock("만료 시 켤 스위치 (선택)", expireSw.root),
    ],
  });

  const sync = (): void => {
    setHiddenRow(startDetails, mode.select.value !== "start");
  };

  const commit = (): void => {
    const nextMode = isCrisisCountdownMode(mode.select.value) ? mode.select.value : "start";
    const nextStyle = isCrisisCountdownStyle(style.select.value) ? style.select.value : "danger";
    const swId = expireSw.getValue();
    context.actions.replaceCommand(context.path, {
      kind: "crisisCountdown",
      mode: nextMode,
      ...(nextMode === "start"
        ? {
            label: label.value,
            durationSec: clampCrisisDurationSec(Number(durationSec.value)),
            style: nextStyle,
            ...(swId ? { expireSwitchId: swId } : {}),
          }
        : {}),
    });
  };

  mode.select.addEventListener("change", () => {
    sync();
    commit();
  });
  label.addEventListener("input", commit);
  durationSec.addEventListener("input", commit);
  durationSec.addEventListener("change", commit);
  style.select.addEventListener("change", commit);
  sync();

  wrap.append(fieldBlock("동작", mode.root), startDetails);
  return wrap;
}
