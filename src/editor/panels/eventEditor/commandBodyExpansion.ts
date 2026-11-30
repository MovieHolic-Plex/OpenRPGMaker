// 2차 확장 이벤트 커맨드 8종 전용 편집 폼.
import {
  ACTION_GAUGE_MAX_DURATION_MS,
  ACTION_GAUGE_MIN_DURATION_MS,
  ACTION_GAUGE_STYLE_LABELS,
  ACTION_GAUGE_STYLES,
  clampActionGaugeDurationMs,
  clampImpactDurationMs,
  clampImpactHitstopMs,
  clampImpactShakeIntensity,
  clampInputTextMaxLength,
  clampLocationBannerDurationMs,
  clampPushPullSpeed,
  clampPushPullSteps,
  clampSpeechBubbleDurationMs,
  DOCUMENT_STYLE_LABELS,
  DOCUMENT_STYLES,
  IMPACT_FRAME_FLASH_COLORS,
  IMPACT_FRAME_FLASH_LABELS,
  IMPACT_FRAME_PRESET_LABELS,
  IMPACT_FRAME_PRESETS,
  IMPACT_PRESET_DEFAULTS,
  INPUT_TEXT_MAX_LENGTH,
  INPUT_TEXT_MIN_LENGTH,
  isActionGaugeStyle,
  isDocumentStyle,
  isImpactFrameFlashColor,
  isImpactFramePreset,
  isLocationBannerTheme,
  isPushPullDirection,
  isPushPullMode,
  isSpeechBubbleMood,
  isStringVariableOp,
  LOCATION_BANNER_MAX_DURATION_MS,
  LOCATION_BANNER_MIN_DURATION_MS,
  LOCATION_BANNER_THEME_LABELS,
  LOCATION_BANNER_THEMES,
  PUSH_PULL_DIRECTION_LABELS,
  PUSH_PULL_DIRECTIONS,
  PUSH_PULL_MODE_LABELS,
  PUSH_PULL_MODES,
  SPEECH_BUBBLE_MAX_DURATION_MS,
  SPEECH_BUBBLE_MIN_DURATION_MS,
  SPEECH_BUBBLE_MOOD_LABELS,
  SPEECH_BUBBLE_MOODS,
  STRING_VARIABLE_OP_LABELS,
  STRING_VARIABLE_OPS,
  type ActionGaugeStyle,
  type DocumentStyle,
  type ImpactFrameFlashColor,
  type ImpactFramePreset,
  type LocationBannerTheme,
  type PushPullDirection,
  type PushPullMode,
  type SpeechBubbleMood,
  type StringVariableOp,
} from "@/project/expansionCommands";
import type { Command } from "@/project/types";
import { el } from "@/util/dom";
import { databasePicker } from "./conditionForm";
import { segmentedSelect, type SegmentOption } from "./recordPicker";
import type { CommandEditContext } from "./types";

const BOOL_SEGMENTS = [
  { value: "true", key: "true", label: "예" },
  { value: "false", key: "false", label: "아니오" },
] as const satisfies readonly SegmentOption<"true" | "false">[];

const TARGET_SEGMENTS = [
  { value: "self", key: "self", label: "이 이벤트" },
  { value: "player", key: "player", label: "주인공" },
  { value: "event", key: "event", label: "다른 이벤트" },
  { value: "position", key: "position", label: "좌표" },
] as const satisfies readonly SegmentOption<"self" | "player" | "event" | "position">[];

function shell(className: string, testid: string): HTMLElement {
  return el("div", {
    class: `${className} cream-command-form`,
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
    class: "actor-m2-text-input",
    attrs: { type: "text", "aria-label": ariaLabel, ...(placeholder ? { placeholder } : {}) },
    value,
    dataset: { testid },
  }) as HTMLInputElement;
}

function numberInput(value: number, ariaLabel: string, testid: string): HTMLInputElement {
  return el("input", {
    class: "actor-m2-number-input",
    attrs: { type: "number", "aria-label": ariaLabel },
    value: String(value),
    dataset: { testid },
  }) as HTMLInputElement;
}

function setHiddenRow(node: HTMLElement, hidden: boolean): void {
  node.hidden = hidden;
  node.style.display = hidden ? "none" : "";
}

function targetKindOf(
  target: Extract<Command, { kind: "speechBubble" }>["target"]
): "self" | "player" | "event" | "position" {
  if (target === "player") return "player";
  if ("eventId" in target) return target.eventId.trim() ? "event" : "self";
  return "position";
}

// 1. 문자열 변수 조작 (setStringVariable)
const STRING_OP_SEGMENTS = STRING_VARIABLE_OPS.map((op) => ({
  value: op,
  key: op === "=" ? "assign" : op === "+=" ? "append" : "clear",
  label: STRING_VARIABLE_OP_LABELS[op],
})) as readonly SegmentOption<StringVariableOp>[];

export function setStringVariableBody(
  context: CommandEditContext,
  cmd: Extract<Command, { kind: "setStringVariable" }>
): HTMLElement {
  const wrap = shell("page3-command-body actor-m2-command-body", "set-string-variable-command-body");
  const varId = textInput(cmd.stringVariableId ?? "", "문자열 변수 ID", "set-string-variable-id-input", "예: password_answer · hero_title");
  const op = segmentedSelect({
    options: STRING_OP_SEGMENTS,
    value: isStringVariableOp(cmd.op) ? cmd.op : "=",
    testid: "set-string-variable-op-select",
    ariaLabel: "연산",
  });
  const val = textInput(cmd.value ?? "", "문자열 값", "set-string-variable-value-input", "저장하거나 이어붙일 문구");
  const valueField = fieldBlock("문자열 값", val, "set-string-variable-value-field");

  const sync = (): void => {
    setHiddenRow(valueField, op.select.value === "clear");
  };
  const commit = (): void => {
    const nextOp = isStringVariableOp(op.select.value) ? op.select.value : "=";
    context.actions.replaceCommand(context.path, {
      kind: "setStringVariable",
      stringVariableId: varId.value.trim(),
      op: nextOp,
      ...(nextOp !== "clear" ? { value: val.value } : {}),
    });
  };

  varId.addEventListener("input", commit);
  op.select.addEventListener("change", () => {
    sync();
    commit();
  });
  val.addEventListener("input", commit);
  sync();

  wrap.append(
    fieldBlock("문자열 변수 ID", varId, "set-string-variable-id-field"),
    fieldBlock("동작", op.root, "set-string-variable-op-field"),
    valueField,
    el("p", {
      class: "actor-m2-preview-note",
      text: "대사에서 \\T[변수ID] 로 치환하거나 조건 분기(문자열 변수)에서 비교할 수 있습니다.",
      dataset: { testid: "set-string-variable-note" },
    })
  );
  return wrap;
}

// 2. 암호 · 문자열 입력 (inputText)
export function inputTextBody(
  context: CommandEditContext,
  cmd: Extract<Command, { kind: "inputText" }>
): HTMLElement {
  const wrap = shell("page3-command-body actor-m2-command-body", "input-text-command-body");
  const varId = textInput(cmd.stringVariableId ?? "", "저장할 문자열 변수 ID", "input-text-var-id-input", "예: door_code · riddle_answer");
  const prompt = textInput(cmd.prompt ?? "", "안내 질문", "input-text-prompt-input", "예: 석판에 새길 암호를 입력하세요");
  const placeholder = textInput(cmd.placeholder ?? "", "입력칸 힌트", "input-text-placeholder-input", "예: 4글자 암호");
  const defaultVal = textInput(cmd.defaultValue ?? "", "기본 입력값", "input-text-default-input", "비워 두면 현재 변수값");
  const maxLen = numberInput(clampInputTextMaxLength(cmd.maxLength), "최대 글자 수", "input-text-max-length-input");
  maxLen.min = String(INPUT_TEXT_MIN_LENGTH);
  maxLen.max = String(INPUT_TEXT_MAX_LENGTH);
  const allowCancel = segmentedSelect({
    options: BOOL_SEGMENTS,
    value: cmd.allowCancel === false ? "false" : "true",
    testid: "input-text-allow-cancel-select",
    ariaLabel: "취소 허용",
  });
  let currentCancelSwitchId = cmd.cancelSwitchId ?? "";
  const cancelSwitchPicker = databasePicker(
    "switch",
    currentCancelSwitchId,
    (nextId) => {
      currentCancelSwitchId = nextId;
      commit();
    },
    "input-text-cancel-switch"
  );
  const cancelSwitchField = fieldBlock("취소 여부 기록 스위치 (선택)", cancelSwitchPicker, "input-text-cancel-switch-field");

  const sync = (): void => {
    setHiddenRow(cancelSwitchField, allowCancel.select.value !== "true");
  };
  const commit = (): void => {
    const canCancel = allowCancel.select.value === "true";
    context.actions.replaceCommand(context.path, {
      kind: "inputText",
      stringVariableId: varId.value.trim(),
      ...(prompt.value.trim() ? { prompt: prompt.value } : {}),
      ...(placeholder.value.trim() ? { placeholder: placeholder.value } : {}),
      ...(defaultVal.value ? { defaultValue: defaultVal.value } : {}),
      maxLength: clampInputTextMaxLength(Number(maxLen.value)),
      allowCancel: canCancel,
      ...(canCancel && currentCancelSwitchId ? { cancelSwitchId: currentCancelSwitchId } : {}),
    });
  };

  varId.addEventListener("input", commit);
  prompt.addEventListener("input", commit);
  placeholder.addEventListener("input", commit);
  defaultVal.addEventListener("input", commit);
  maxLen.addEventListener("change", commit);
  allowCancel.select.addEventListener("change", () => {
    sync();
    commit();
  });
  sync();

  wrap.append(
    fieldBlock("저장할 문자열 변수 ID", varId, "input-text-var-id-field"),
    fieldBlock("안내 질문", prompt, "input-text-prompt-field"),
    fieldBlock("입력칸 힌트", placeholder, "input-text-placeholder-field"),
    fieldBlock("초기 입력값 (선택)", defaultVal, "input-text-default-field"),
    fieldBlock("최대 글자 수 (1~64)", maxLen, "input-text-max-length-field"),
    fieldBlock("취소 허용", allowCancel.root, "input-text-allow-cancel-field"),
    cancelSwitchField,
    el("p", {
      class: "actor-m2-preview-note",
      text: "주인공 이름을 덮어쓰지 않고 비밀번호·수수께끼 정답·키워드를 직접 입력받습니다.",
      dataset: { testid: "input-text-note" },
    })
  );
  return wrap;
}

// 3. 문서 · 쪽지 열람 (readDocument)
const DOC_STYLE_SEGMENTS = DOCUMENT_STYLES.map((style) => ({
  value: style,
  key: style,
  label: DOCUMENT_STYLE_LABELS[style],
})) as readonly SegmentOption<DocumentStyle>[];

const PAGE_DELIMITER = "\n---\n";

export function readDocumentBody(
  context: CommandEditContext,
  cmd: Extract<Command, { kind: "readDocument" }>
): HTMLElement {
  const wrap = shell("page3-command-body actor-m2-command-body", "read-document-command-body");
  const title = textInput(cmd.title ?? "", "문서 제목", "read-document-title-input", "예: 낡은 항해 일지 · 현상수배 벽보");
  const subtitle = textInput(cmd.subtitle ?? "", "부제 · 출처", "read-document-subtitle-input", "예: 선장실 책상 위 · 3월 14일");
  const style = segmentedSelect({
    options: DOC_STYLE_SEGMENTS,
    value: isDocumentStyle(cmd.style) ? cmd.style : "parchment",
    testid: "read-document-style-select",
    ariaLabel: "문서 양식",
  });
  const pagesTextarea = el("textarea", {
    class: "actor-m2-textarea",
    attrs: {
      rows: "6",
      "aria-label": "문서 본문 (--- 줄로 페이지 구분)",
      placeholder: "첫 페이지 내용...\n---\n둘째 페이지 내용...",
    },
    dataset: { testid: "read-document-pages-textarea" },
  }) as HTMLTextAreaElement;
  pagesTextarea.value = (cmd.pages?.length ? cmd.pages : [""]).join(PAGE_DELIMITER);

  const parsePages = (): string[] => {
    const raw = pagesTextarea.value.split(/\r?\n---\r?\n/u).map((p) => p.trim());
    return raw.length > 0 ? raw : [""];
  };

  const commit = (): void => {
    const nextStyle = isDocumentStyle(style.select.value) ? style.select.value : "parchment";
    context.actions.replaceCommand(context.path, {
      kind: "readDocument",
      title: title.value,
      ...(subtitle.value.trim() ? { subtitle: subtitle.value.trim() } : {}),
      style: nextStyle,
      pages: parsePages(),
    });
  };

  const addPageBtn = el("button", {
    class: "btn small actor-m2-chip",
    text: "+ 다음 페이지 구분선(---) 추가",
    attrs: { type: "button" },
    dataset: { testid: "read-document-add-page" },
    on: {
      click: () => {
        pagesTextarea.value = `${pagesTextarea.value.trimEnd()}${PAGE_DELIMITER}새 페이지 내용을 입력하세요.`;
        commit();
      },
    },
  });

  title.addEventListener("input", commit);
  subtitle.addEventListener("input", commit);
  style.select.addEventListener("change", commit);
  pagesTextarea.addEventListener("input", commit);

  wrap.append(
    fieldBlock("문서 제목", title, "read-document-title-field"),
    fieldBlock("부제 · 출처 (선택)", subtitle, "read-document-subtitle-field"),
    fieldBlock("문서 양식", style.root, "read-document-style-field"),
    fieldBlock("본문 (줄 단독 --- 로 페이지 나눔)", pagesTextarea, "read-document-pages-field"),
    el("div", { class: "actor-m2-presets", children: [addPageBtn] }),
    el("p", {
      class: "actor-m2-preview-note",
      text: "화면 중앙에 전용 문서 리더를 띄우고 ◀/▶ 키로 페이지를 넘긴 뒤 닫습니다.",
      dataset: { testid: "read-document-note" },
    })
  );
  return wrap;
}

// 4. 시전 · 채집 게이지 (actionGauge)
const GAUGE_STYLE_SEGMENTS = ACTION_GAUGE_STYLES.map((s) => ({
  value: s,
  key: s,
  label: ACTION_GAUGE_STYLE_LABELS[s],
})) as readonly SegmentOption<ActionGaugeStyle>[];

export function actionGaugeBody(
  context: CommandEditContext,
  cmd: Extract<Command, { kind: "actionGauge" }>
): HTMLElement {
  const wrap = shell("page3-command-body actor-m2-command-body", "action-gauge-command-body");
  const label = textInput(cmd.label ?? "", "행동 문구", "action-gauge-label-input", "예: 약초 채집 중... · 봉인 해제 중...");
  const style = segmentedSelect({
    options: GAUGE_STYLE_SEGMENTS,
    value: isActionGaugeStyle(cmd.style) ? cmd.style : "gather",
    testid: "action-gauge-style-select",
    ariaLabel: "게이지 분위기",
  });
  const duration = numberInput(
    clampActionGaugeDurationMs(cmd.durationMs),
    `소요 시간(ms, ${ACTION_GAUGE_MIN_DURATION_MS}~${ACTION_GAUGE_MAX_DURATION_MS})`,
    "action-gauge-duration-input"
  );
  duration.min = String(ACTION_GAUGE_MIN_DURATION_MS);
  duration.max = String(ACTION_GAUGE_MAX_DURATION_MS);
  const allowCancel = segmentedSelect({
    options: BOOL_SEGMENTS,
    value: cmd.allowCancel === false ? "false" : "true",
    testid: "action-gauge-allow-cancel-select",
    ariaLabel: "취소 허용",
  });
  let currentResultSwitchId = cmd.resultSwitchId ?? "";
  const resultSwitch = databasePicker(
    "switch",
    currentResultSwitchId,
    (nextId) => {
      currentResultSwitchId = nextId;
      commit();
    },
    "action-gauge-result-switch"
  );

  const commit = (): void => {
    const nextStyle = isActionGaugeStyle(style.select.value) ? style.select.value : "gather";
    context.actions.replaceCommand(context.path, {
      kind: "actionGauge",
      label: label.value,
      style: nextStyle,
      durationMs: clampActionGaugeDurationMs(Number(duration.value)),
      allowCancel: allowCancel.select.value === "true",
      ...(currentResultSwitchId ? { resultSwitchId: currentResultSwitchId } : {}),
    });
  };

  label.addEventListener("input", commit);
  style.select.addEventListener("change", commit);
  duration.addEventListener("change", commit);
  allowCancel.select.addEventListener("change", commit);

  wrap.append(
    fieldBlock("표시 문구", label, "action-gauge-label-field"),
    fieldBlock("종류 · 색상", style.root, "action-gauge-style-field"),
    fieldBlock("소요 시간 (ms)", duration, "action-gauge-duration-field"),
    fieldBlock("Esc 취소 허용", allowCancel.root, "action-gauge-allow-cancel-field"),
    fieldBlock("완료 결과 스위치 (완료=ON, 취소=OFF)", resultSwitch, "action-gauge-result-switch-field"),
    el("p", {
      class: "actor-m2-preview-note",
      text: "채집·자물쇠 따기·기도 등 시간이 걸리는 행동을 진행 바로 보여 주고 결과를 스위치에 기록합니다.",
      dataset: { testid: "action-gauge-note" },
    })
  );
  return wrap;
}

// 5. 장소 · 챕터 배너 (locationBanner)
const BANNER_THEME_SEGMENTS = LOCATION_BANNER_THEMES.map((t) => ({
  value: t,
  key: t,
  label: LOCATION_BANNER_THEME_LABELS[t],
})) as readonly SegmentOption<LocationBannerTheme>[];

export function locationBannerBody(
  context: CommandEditContext,
  cmd: Extract<Command, { kind: "locationBanner" }>
): HTMLElement {
  const wrap = shell("page3-command-body actor-m2-command-body", "location-banner-command-body");
  const eyebrow = textInput(cmd.eyebrow ?? "", "머리말 (장·구분)", "location-banner-eyebrow-input", "예: 제1장 · 위험 구역");
  const title = textInput(cmd.title ?? "", "장소 · 챕터 제목", "location-banner-title-input", "예: 안개 낀 버들항");
  const subtitle = textInput(cmd.subtitle ?? "", "부제", "location-banner-subtitle-input", "예: 잊힌 종소리가 울리는 포구");
  const theme = segmentedSelect({
    options: BANNER_THEME_SEGMENTS,
    value: isLocationBannerTheme(cmd.theme) ? cmd.theme : "classic",
    testid: "location-banner-theme-select",
    ariaLabel: "배너 테마",
  });
  const duration = numberInput(
    clampLocationBannerDurationMs(cmd.durationMs),
    `표시 시간(ms, ${LOCATION_BANNER_MIN_DURATION_MS}~${LOCATION_BANNER_MAX_DURATION_MS})`,
    "location-banner-duration-input"
  );
  duration.min = String(LOCATION_BANNER_MIN_DURATION_MS);
  duration.max = String(LOCATION_BANNER_MAX_DURATION_MS);
  const wait = segmentedSelect({
    options: BOOL_SEGMENTS,
    value: cmd.wait ? "true" : "false",
    testid: "location-banner-wait-select",
    ariaLabel: "사라질 때까지 대기",
  });

  const commit = (): void => {
    const nextTheme = isLocationBannerTheme(theme.select.value) ? theme.select.value : "classic";
    context.actions.replaceCommand(context.path, {
      kind: "locationBanner",
      title: title.value,
      ...(eyebrow.value.trim() ? { eyebrow: eyebrow.value.trim() } : {}),
      ...(subtitle.value.trim() ? { subtitle: subtitle.value.trim() } : {}),
      theme: nextTheme,
      durationMs: clampLocationBannerDurationMs(Number(duration.value)),
      ...(wait.select.value === "true" ? { wait: true } : {}),
    });
  };

  eyebrow.addEventListener("input", commit);
  title.addEventListener("input", commit);
  subtitle.addEventListener("input", commit);
  theme.select.addEventListener("change", commit);
  duration.addEventListener("change", commit);
  wait.select.addEventListener("change", commit);

  wrap.append(
    fieldBlock("머리말 · 장 번호 (선택)", eyebrow, "location-banner-eyebrow-field"),
    fieldBlock("본제목", title, "location-banner-title-field"),
    fieldBlock("부제 (선택)", subtitle, "location-banner-subtitle-field"),
    fieldBlock("연출 테마", theme.root, "location-banner-theme-field"),
    fieldBlock("표시 시간 (ms)", duration, "location-banner-duration-field"),
    fieldBlock("사라질 때까지 대기", wait.root, "location-banner-wait-field"),
    el("p", {
      class: "actor-m2-preview-note",
      text: "새 지역 진입이나 장 전환 때 화면 상단에 장식 타이틀 카드를 서서히 띄웠다 걷습니다.",
      dataset: { testid: "location-banner-note" },
    })
  );
  return wrap;
}

// 6. 필드 말풍선 대사 (speechBubble)
const BUBBLE_MOOD_SEGMENTS = SPEECH_BUBBLE_MOODS.map((m) => ({
  value: m,
  key: m,
  label: SPEECH_BUBBLE_MOOD_LABELS[m],
})) as readonly SegmentOption<SpeechBubbleMood>[];

export function speechBubbleBody(
  context: CommandEditContext,
  cmd: Extract<Command, { kind: "speechBubble" }>
): HTMLElement {
  const wrap = shell("page3-command-body actor-m2-command-body", "speech-bubble-command-body");
  const text = textInput(cmd.text ?? "", "말풍선 대사", "speech-bubble-text-input", "예: 거기 서라! · 오늘 장사 잘되네~");
  const mood = segmentedSelect({
    options: BUBBLE_MOOD_SEGMENTS,
    value: isSpeechBubbleMood(cmd.mood) ? cmd.mood : "normal",
    testid: "speech-bubble-mood-select",
    ariaLabel: "말풍선 말투",
  });
  const target = segmentedSelect({
    options: TARGET_SEGMENTS,
    value: targetKindOf(cmd.target),
    testid: "speech-bubble-target-select",
    ariaLabel: "누구 머리 위에",
  });
  const eventId = textInput(
    typeof cmd.target === "object" && "eventId" in cmd.target ? cmd.target.eventId : "",
    "대상 이벤트 ID",
    "speech-bubble-event-id-input"
  );
  const posX = numberInput(typeof cmd.target === "object" && "x" in cmd.target ? cmd.target.x : 0, "X 좌표", "speech-bubble-x-input");
  const posY = numberInput(typeof cmd.target === "object" && "y" in cmd.target ? cmd.target.y : 0, "Y 좌표", "speech-bubble-y-input");
  const duration = numberInput(
    clampSpeechBubbleDurationMs(cmd.durationMs),
    `표시 시간(ms, ${SPEECH_BUBBLE_MIN_DURATION_MS}~${SPEECH_BUBBLE_MAX_DURATION_MS})`,
    "speech-bubble-duration-input"
  );
  duration.min = String(SPEECH_BUBBLE_MIN_DURATION_MS);
  duration.max = String(SPEECH_BUBBLE_MAX_DURATION_MS);
  const wait = segmentedSelect({
    options: BOOL_SEGMENTS,
    value: cmd.wait ? "true" : "false",
    testid: "speech-bubble-wait-select",
    ariaLabel: "사라질 때까지 대기",
  });

  const eventField = fieldBlock("어느 이벤트", eventId, "speech-bubble-event-field");
  const coordRow = el("div", {
    class: "page3-inline-pair",
    dataset: { testid: "speech-bubble-position-fields" },
    children: [
      fieldBlock("X 좌표", posX, "speech-bubble-x-field"),
      fieldBlock("Y 좌표", posY, "speech-bubble-y-field"),
    ],
  });

  const sync = (): void => {
    const kind = target.select.value;
    setHiddenRow(eventField, kind !== "event");
    setHiddenRow(coordRow, kind !== "position");
  };

  const commit = (): void => {
    const kind = target.select.value;
    const nextTarget: Extract<Command, { kind: "speechBubble" }>["target"] =
      kind === "player"
        ? "player"
        : kind === "position"
          ? { x: Math.trunc(Number(posX.value) || 0), y: Math.trunc(Number(posY.value) || 0) }
          : { eventId: kind === "event" ? eventId.value.trim() : "" };
    const nextMood = isSpeechBubbleMood(mood.select.value) ? mood.select.value : "normal";
    context.actions.replaceCommand(context.path, {
      kind: "speechBubble",
      text: text.value,
      target: nextTarget,
      mood: nextMood,
      durationMs: clampSpeechBubbleDurationMs(Number(duration.value)),
      ...(wait.select.value === "true" ? { wait: true } : {}),
    });
  };

  text.addEventListener("input", commit);
  mood.select.addEventListener("change", commit);
  target.select.addEventListener("change", () => {
    sync();
    commit();
  });
  eventId.addEventListener("change", commit);
  posX.addEventListener("change", commit);
  posY.addEventListener("change", commit);
  duration.addEventListener("change", commit);
  wait.select.addEventListener("change", commit);
  sync();

  wrap.append(
    fieldBlock("말풍선 대사", text, "speech-bubble-text-field"),
    fieldBlock("말투 · 테두리", mood.root, "speech-bubble-mood-field"),
    fieldBlock("누구 머리 위에", target.root, "speech-bubble-target-field"),
    eventField,
    coordRow,
    fieldBlock("표시 시간 (ms)", duration, "speech-bubble-duration-field"),
    fieldBlock("사라질 때까지 대기", wait.root, "speech-bubble-wait-field"),
    el("p", {
      class: "actor-m2-preview-note",
      text: "하단 대사창으로 흐름을 끊지 않고 캐릭터 머리 위에 말풍선 꼬리가 달린 현장 대사를 띄웁니다.",
      dataset: { testid: "speech-bubble-note" },
    })
  );
  return wrap;
}

// 7. 오브젝트 밀기 · 당기기 (pushPullObject)
const PUSH_MODE_SEGMENTS = PUSH_PULL_MODES.map((m) => ({
  value: m,
  key: m,
  label: PUSH_PULL_MODE_LABELS[m],
})) as readonly SegmentOption<PushPullMode>[];

const PUSH_DIR_SEGMENTS = PUSH_PULL_DIRECTIONS.map((d) => ({
  value: d,
  key: d,
  label: PUSH_PULL_DIRECTION_LABELS[d],
})) as readonly SegmentOption<PushPullDirection>[];

export function pushPullObjectBody(
  context: CommandEditContext,
  cmd: Extract<Command, { kind: "pushPullObject" }>
): HTMLElement {
  const wrap = shell("page3-command-body actor-m2-command-body", "push-pull-object-command-body");
  const targetEventId = textInput(cmd.targetEventId ?? "", "대상 이벤트 ID (비우면 이 이벤트)", "push-pull-event-id-input", "비우면 이 이벤트");
  const mode = segmentedSelect({
    options: PUSH_MODE_SEGMENTS,
    value: isPushPullMode(cmd.mode) ? cmd.mode : "push",
    testid: "push-pull-mode-select",
    ariaLabel: "밀기 또는 당기기",
  });
  const dir = segmentedSelect({
    options: PUSH_DIR_SEGMENTS,
    value: isPushPullDirection(cmd.direction) ? cmd.direction : "fromPlayer",
    testid: "push-pull-direction-select",
    ariaLabel: "이동 방향",
  });
  const steps = numberInput(clampPushPullSteps(cmd.steps), "이동 칸 수 (1~8)", "push-pull-steps-input");
  steps.min = "1";
  steps.max = "8";
  const speed = numberInput(clampPushPullSpeed(cmd.speed), "속도 (1~6)", "push-pull-speed-input");
  speed.min = "1";
  speed.max = "6";
  const passCheck = segmentedSelect({
    options: BOOL_SEGMENTS,
    value: cmd.passabilityCheck === false ? "false" : "true",
    testid: "push-pull-passability-select",
    ariaLabel: "장애물 충돌 검사",
  });
  const wait = segmentedSelect({
    options: BOOL_SEGMENTS,
    value: cmd.wait === false ? "false" : "true",
    testid: "push-pull-wait-select",
    ariaLabel: "이동 완료까지 대기",
  });

  let currentSuccessSwitchId = cmd.successSwitchId ?? "";
  const successSwitch = databasePicker(
    "switch",
    currentSuccessSwitchId,
    (nextId) => {
      currentSuccessSwitchId = nextId;
      commit();
    },
    "push-pull-success-switch"
  );

  const hasGoalInitial = cmd.goalX !== undefined || cmd.goalY !== undefined || Boolean(cmd.goalSwitchId);
  const goalEnable = segmentedSelect({
    options: BOOL_SEGMENTS,
    value: hasGoalInitial ? "true" : "false",
    testid: "push-pull-goal-enable-select",
    ariaLabel: "목표 칸 도달 판정 사용",
  });
  const goalX = numberInput(cmd.goalX ?? 0, "목표 X 좌표", "push-pull-goal-x-input");
  const goalY = numberInput(cmd.goalY ?? 0, "목표 Y 좌표", "push-pull-goal-y-input");
  let currentGoalSwitchId = cmd.goalSwitchId ?? "";
  const goalSwitch = databasePicker(
    "switch",
    currentGoalSwitchId,
    (nextId) => {
      currentGoalSwitchId = nextId;
      commit();
    },
    "push-pull-goal-switch"
  );
  const goalGroup = el("div", {
    class: "page3-command-body",
    dataset: { testid: "push-pull-goal-group" },
    children: [
      fieldBlock("목표 X 좌표", goalX, "push-pull-goal-x-field"),
      fieldBlock("목표 Y 좌표", goalY, "push-pull-goal-y-field"),
      fieldBlock("목표 안착 시 켤 스위치", goalSwitch, "push-pull-goal-switch-field"),
    ],
  });

  const sync = (): void => {
    setHiddenRow(goalGroup, goalEnable.select.value !== "true");
  };

  const commit = (): void => {
    const useGoal = goalEnable.select.value === "true";
    context.actions.replaceCommand(context.path, {
      kind: "pushPullObject",
      ...(targetEventId.value.trim() ? { targetEventId: targetEventId.value.trim() } : {}),
      mode: isPushPullMode(mode.select.value) ? mode.select.value : "push",
      direction: isPushPullDirection(dir.select.value) ? dir.select.value : "fromPlayer",
      steps: clampPushPullSteps(Number(steps.value)),
      speed: clampPushPullSpeed(Number(speed.value)),
      passabilityCheck: passCheck.select.value === "true",
      ...(currentSuccessSwitchId ? { successSwitchId: currentSuccessSwitchId } : {}),
      ...(useGoal
        ? {
            goalX: Math.trunc(Number(goalX.value) || 0),
            goalY: Math.trunc(Number(goalY.value) || 0),
            ...(currentGoalSwitchId ? { goalSwitchId: currentGoalSwitchId } : {}),
          }
        : {}),
      wait: wait.select.value === "true",
    });
  };

  targetEventId.addEventListener("change", commit);
  mode.select.addEventListener("change", commit);
  dir.select.addEventListener("change", commit);
  steps.addEventListener("change", commit);
  speed.addEventListener("change", commit);
  passCheck.select.addEventListener("change", commit);
  wait.select.addEventListener("change", commit);
  goalEnable.select.addEventListener("change", () => {
    sync();
    commit();
  });
  goalX.addEventListener("change", commit);
  goalY.addEventListener("change", commit);
  sync();

  wrap.append(
    fieldBlock("동작", mode.root, "push-pull-mode-field"),
    fieldBlock("방향", dir.root, "push-pull-direction-field"),
    fieldBlock("대상 이벤트 ID (비우면 이 이벤트)", targetEventId, "push-pull-event-field"),
    fieldBlock("이동 칸 수 (1~8)", steps, "push-pull-steps-field"),
    fieldBlock("밀리는 속도 (1~6)", speed, "push-pull-speed-field"),
    fieldBlock("벽·이벤트 충돌 검사", passCheck.root, "push-pull-passability-field"),
    fieldBlock("이동 성공 여부 스위치 (선택)", successSwitch, "push-pull-success-switch-field"),
    fieldBlock("목표 발판 좌표 판정", goalEnable.root, "push-pull-goal-enable-field"),
    goalGroup,
    fieldBlock("끝날 때까지 대기", wait.root, "push-pull-wait-field")
  );
  return wrap;
}

// 8. 타격 정지 · 임팩트 연출 (impactFrame)
const IMPACT_PRESET_SEGMENTS = IMPACT_FRAME_PRESETS.map((p) => ({
  value: p,
  key: p,
  label: IMPACT_FRAME_PRESET_LABELS[p],
})) as readonly SegmentOption<ImpactFramePreset>[];

const IMPACT_FLASH_SEGMENTS = IMPACT_FRAME_FLASH_COLORS.map((c) => ({
  value: c,
  key: c,
  label: IMPACT_FRAME_FLASH_LABELS[c],
})) as readonly SegmentOption<ImpactFrameFlashColor>[];

export function impactFrameBody(
  context: CommandEditContext,
  cmd: Extract<Command, { kind: "impactFrame" }>
): HTMLElement {
  const wrap = shell("page3-command-body actor-m2-command-body", "impact-frame-command-body");
  const initialPreset: ImpactFramePreset = isImpactFramePreset(cmd.preset) ? cmd.preset : "hit";
  const preset = segmentedSelect({
    options: IMPACT_PRESET_SEGMENTS,
    value: initialPreset,
    testid: "impact-frame-preset-select",
    ariaLabel: "임팩트 프리셋",
  });
  const flash = segmentedSelect({
    options: IMPACT_FLASH_SEGMENTS,
    value: isImpactFrameFlashColor(cmd.flashColor) ? cmd.flashColor : IMPACT_PRESET_DEFAULTS[initialPreset].flashColor,
    testid: "impact-frame-flash-select",
    ariaLabel: "화면 섬광",
  });
  const hitstop = numberInput(clampImpactHitstopMs(cmd.hitstopMs, initialPreset), "히트스톱 정지(ms, 0~600)", "impact-frame-hitstop-input");
  hitstop.min = "0";
  hitstop.max = "600";
  const shake = numberInput(clampImpactShakeIntensity(cmd.shakeIntensity, initialPreset), "진동 세기(0~12)", "impact-frame-shake-input");
  shake.min = "0";
  shake.max = "12";
  const duration = numberInput(clampImpactDurationMs(cmd.durationMs, initialPreset), "지속 시간(ms, 100~3000)", "impact-frame-duration-input");
  duration.min = "100";
  duration.max = "3000";
  const wait = segmentedSelect({
    options: BOOL_SEGMENTS,
    value: cmd.wait === false ? "false" : "true",
    testid: "impact-frame-wait-select",
    ariaLabel: "끝날 때까지 대기",
  });

  const commit = (): void => {
    const p = isImpactFramePreset(preset.select.value) ? preset.select.value : "hit";
    const fc = isImpactFrameFlashColor(flash.select.value) ? flash.select.value : "white";
    context.actions.replaceCommand(context.path, {
      kind: "impactFrame",
      preset: p,
      flashColor: fc,
      hitstopMs: clampImpactHitstopMs(Number(hitstop.value), p),
      shakeIntensity: clampImpactShakeIntensity(Number(shake.value), p),
      durationMs: clampImpactDurationMs(Number(duration.value), p),
      wait: wait.select.value === "true",
    });
  };

  preset.select.addEventListener("change", () => {
    const p = isImpactFramePreset(preset.select.value) ? preset.select.value : "hit";
    const def = IMPACT_PRESET_DEFAULTS[p];
    hitstop.value = String(def.hitstopMs);
    shake.value = String(def.shakeIntensity);
    duration.value = String(def.durationMs);
    flash.select.value = def.flashColor;
    flash.select.dispatchEvent(new Event("change"));
    commit();
  });
  flash.select.addEventListener("change", commit);
  hitstop.addEventListener("change", commit);
  shake.addEventListener("change", commit);
  duration.addEventListener("change", commit);
  wait.select.addEventListener("change", commit);

  wrap.append(
    fieldBlock("프리셋", preset.root, "impact-frame-preset-field"),
    fieldBlock("화면 섬광", flash.root, "impact-frame-flash-field"),
    fieldBlock("히트스톱 정지 (ms)", hitstop, "impact-frame-hitstop-field"),
    fieldBlock("카메라 진동 세기 (0~12)", shake, "impact-frame-shake-field"),
    fieldBlock("진동 지속 시간 (ms)", duration, "impact-frame-duration-field"),
    fieldBlock("연출 완료까지 대기", wait.root, "impact-frame-wait-field"),
    el("p", {
      class: "actor-m2-preview-note",
      text: "순간 정지(히트스톱) + 화면 플래시 + 카메라 진동을 한 줄로 묶어 타격·폭발·포효의 쾌감을 만듭니다.",
      dataset: { testid: "impact-frame-note" },
    })
  );
  return wrap;
}
