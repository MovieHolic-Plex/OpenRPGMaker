// 2차 확장 이벤트 커맨드 8종 우측 실시간 미리보기 무대.
import {
  ACTION_GAUGE_STYLE_LABELS,
  clampActionGaugeDurationMs,
  clampImpactDurationMs,
  clampImpactHitstopMs,
  clampImpactShakeIntensity,
  clampInputTextMaxLength,
  clampLocationBannerDurationMs,
  clampPushPullSteps,
  clampSpeechBubbleDurationMs,
  DOCUMENT_STYLE_LABELS,
  IMPACT_FRAME_FLASH_LABELS,
  IMPACT_FRAME_PRESET_LABELS,
  LOCATION_BANNER_THEME_LABELS,
  PUSH_PULL_DIRECTION_LABELS,
  PUSH_PULL_MODE_LABELS,
  SPEECH_BUBBLE_MOOD_LABELS,
  STRING_VARIABLE_OP_LABELS,
} from "@/project/expansionCommands";
import type { Command } from "@/project/types";
import { el } from "@/util/dom";

export function stringVariableStage(cmd: Extract<Command, { kind: "setStringVariable" }>): HTMLElement {
  const id = cmd.stringVariableId.trim() || "(변수 미지정)";
  const op = cmd.op ?? "=";
  const val = op === "clear" ? '"" (비움)' : `"${cmd.value ?? ""}"`;
  const stage = el("div", {
    class: "ecp-stage ecp-ui-command-stage",
    dataset: { testid: "ecp-string-variable-stage" },
  });
  const screen = el("div", { class: "ecp-fx-screen ecp-ui-command-screen" });
  const card = el("div", {
    class: "ecp-quest-card",
    children: [
      el("div", {
        class: "ecp-quest-head",
        children: [
          el("span", { class: "ecp-quest-badge", text: STRING_VARIABLE_OP_LABELS[op] }),
          el("span", { class: "ecp-quest-id", text: `\\T[${id}]` }),
        ],
      }),
      el("div", { class: "ecp-quest-body", text: val }),
    ],
  });
  screen.append(card);
  stage.append(screen, el("div", { class: "ecp-fx-caption", text: `문자열 변수 ${id} · ${STRING_VARIABLE_OP_LABELS[op]}` }));
  return stage;
}

export function inputTextStage(cmd: Extract<Command, { kind: "inputText" }>): HTMLElement {
  const maxLen = clampInputTextMaxLength(cmd.maxLength);
  const stage = el("div", {
    class: "ecp-stage ecp-ui-command-stage",
    dataset: { testid: "ecp-input-text-stage" },
  });
  const screen = el("div", { class: "ecp-fx-screen ecp-ui-command-screen" });
  const card = el("div", {
    class: "oprn-exp-input-card",
    children: [
      el("div", { class: "oprn-exp-input-prompt", text: cmd.prompt?.trim() || "내용을 입력하세요" }),
      el("div", {
        class: "oprn-exp-input-field",
        text: cmd.defaultValue || cmd.placeholder || "여기에 입력...",
      }),
      el("div", {
        class: "oprn-exp-input-foot",
        children: [
          el("span", { class: "oprn-exp-input-counter", text: `0 / ${maxLen}` }),
          el("span", { class: "ecp-ui-command-tag", text: cmd.allowCancel === false ? "확인" : "취소 · 확인" }),
        ],
      }),
    ],
  });
  screen.append(card);
  stage.append(
    screen,
    el("div", {
      class: "ecp-fx-caption",
      text: `→ \\T[${cmd.stringVariableId.trim() || "미지정"}] · 최대 ${maxLen}자`,
    })
  );
  return stage;
}

export function readDocumentStage(cmd: Extract<Command, { kind: "readDocument" }>): HTMLElement {
  const style = cmd.style ?? "parchment";
  const pages = cmd.pages?.length ? cmd.pages : [""];
  const stage = el("div", {
    class: "ecp-stage ecp-ui-command-stage",
    dataset: { testid: "ecp-read-document-stage", docStyle: style },
  });
  const screen = el("div", { class: "ecp-fx-screen ecp-ui-command-screen" });
  const sheet = el("div", {
    class: `oprn-exp-doc-sheet oprn-exp-doc-${style}`,
    children: [
      el("div", { class: "oprn-exp-doc-badge", text: DOCUMENT_STYLE_LABELS[style] }),
      el("div", { class: "oprn-exp-doc-title", text: cmd.title.trim() || "문서 제목" }),
      ...(cmd.subtitle?.trim() ? [el("div", { class: "oprn-exp-doc-subtitle", text: cmd.subtitle.trim() })] : []),
      el("div", { class: "oprn-exp-doc-body", text: pages[0]?.trim() || "문서 첫 페이지 본문..." }),
      el("div", {
        class: "oprn-exp-doc-foot",
        children: [
          el("span", { class: "oprn-exp-doc-page", text: `1 / ${pages.length}` }),
          el("span", { class: "oprn-exp-btn primary", text: pages.length > 1 ? "다음 ▶" : "닫기" }),
        ],
      }),
    ],
  });
  screen.append(sheet);
  stage.append(
    screen,
    el("div", { class: "ecp-fx-caption", text: `${DOCUMENT_STYLE_LABELS[style]} · 총 ${pages.length}쪽` })
  );
  return stage;
}

export function actionGaugeStage(cmd: Extract<Command, { kind: "actionGauge" }>): HTMLElement {
  const style = cmd.style ?? "gather";
  const ms = clampActionGaugeDurationMs(cmd.durationMs);
  const stage = el("div", {
    class: "ecp-stage ecp-ui-command-stage",
    dataset: { testid: "ecp-action-gauge-stage", gaugeStyle: style },
  });
  const screen = el("div", { class: "ecp-fx-screen ecp-ui-command-screen" });
  const fill = el("div", { class: "oprn-exp-gauge-fill" });
  fill.style.width = "68%";
  const card = el("div", {
    class: `oprn-exp-gauge-card oprn-exp-gauge-${style} ecp-inline-gauge-mock`,
    children: [
      el("div", {
        class: "oprn-exp-gauge-head",
        children: [
          el("span", { class: "oprn-exp-gauge-tag", text: ACTION_GAUGE_STYLE_LABELS[style] }),
          el("span", { class: "oprn-exp-gauge-label", text: cmd.label.trim() || `${ACTION_GAUGE_STYLE_LABELS[style]} 중...` }),
          el("span", { class: "oprn-exp-gauge-pct", text: "68%" }),
        ],
      }),
      el("div", { class: "oprn-exp-gauge-track", children: [fill] }),
    ],
  });
  screen.append(card);
  stage.append(
    screen,
    el("div", {
      class: "ecp-fx-caption",
      text: `${ACTION_GAUGE_STYLE_LABELS[style]} · ${ms}ms${cmd.allowCancel === false ? " · 취소 불가" : " · Esc 취소 가능"}`,
    })
  );
  return stage;
}

export function locationBannerStage(cmd: Extract<Command, { kind: "locationBanner" }>): HTMLElement {
  const theme = cmd.theme ?? "classic";
  const ms = clampLocationBannerDurationMs(cmd.durationMs);
  const stage = el("div", {
    class: "ecp-stage ecp-ui-command-stage",
    dataset: { testid: "ecp-location-banner-stage", bannerTheme: theme },
  });
  const screen = el("div", { class: "ecp-fx-screen ecp-ui-command-screen" });
  const banner = el("div", {
    class: `oprn-exp-banner oprn-exp-banner-${theme} ecp-inline-banner-mock`,
    children: [
      ...(cmd.eyebrow?.trim() ? [el("div", { class: "oprn-exp-banner-eyebrow", text: cmd.eyebrow.trim() })] : []),
      el("div", { class: "oprn-exp-banner-title", text: cmd.title.trim() || "장소 제목" }),
      el("div", { class: "oprn-exp-banner-rule" }),
      ...(cmd.subtitle?.trim() ? [el("div", { class: "oprn-exp-banner-sub", text: cmd.subtitle.trim() })] : []),
    ],
  });
  screen.append(banner);
  stage.append(
    screen,
    el("div", { class: "ecp-fx-caption", text: `${LOCATION_BANNER_THEME_LABELS[theme]} · ${ms}ms` })
  );
  return stage;
}

export function speechBubbleStage(cmd: Extract<Command, { kind: "speechBubble" }>): HTMLElement {
  const mood = cmd.mood ?? "normal";
  const ms = clampSpeechBubbleDurationMs(cmd.durationMs);
  const stage = el("div", {
    class: "ecp-stage ecp-floating-text-stage",
    dataset: { testid: "ecp-speech-bubble-stage", mood },
  });
  const screen = el("div", { class: "ecp-fx-screen ecp-floating-text-screen" });
  const bubble = el("div", {
    class: `ecp-speech-bubble-mock ecp-speech-mood-${mood}`,
    text: cmd.text.trim() || "말풍선 대사...",
  });
  const tail = el("div", {
    class: "ecp-floating-text-anchor",
    text: mood === "thought" ? "◦" : "▼",
  });
  screen.append(bubble, tail);
  stage.append(
    screen,
    el("div", { class: "ecp-fx-caption", text: `${SPEECH_BUBBLE_MOOD_LABELS[mood]} 말풍선 · ${ms}ms` })
  );
  return stage;
}

export function pushPullObjectStage(cmd: Extract<Command, { kind: "pushPullObject" }>): HTMLElement {
  const mode = cmd.mode ?? "push";
  const dir = cmd.direction ?? "fromPlayer";
  const steps = clampPushPullSteps(cmd.steps);
  const stage = el("div", {
    class: "ecp-stage ecp-ui-command-stage",
    dataset: { testid: "ecp-push-pull-stage", mode },
  });
  const screen = el("div", { class: "ecp-fx-screen ecp-ui-command-screen" });
  const card = el("div", {
    class: "ecp-quest-card",
    children: [
      el("div", {
        class: "ecp-quest-head",
        children: [
          el("span", { class: "ecp-quest-badge", text: PUSH_PULL_MODE_LABELS[mode] }),
          el("span", { class: "ecp-quest-id", text: cmd.targetEventId?.trim() || "이 이벤트" }),
        ],
      }),
      el("div", {
        class: "ecp-quest-body",
        text: `${PUSH_PULL_DIRECTION_LABELS[dir]} · ${steps}칸 이동${cmd.goalX !== undefined && cmd.goalY !== undefined ? ` → 목표 (${cmd.goalX}, ${cmd.goalY})` : ""}`,
      }),
    ],
  });
  screen.append(card);
  stage.append(
    screen,
    el("div", { class: "ecp-fx-caption", text: `${PUSH_PULL_MODE_LABELS[mode]} · ${steps}칸 · 충돌검사 ${cmd.passabilityCheck === false ? "끔" : "켜짐"}` })
  );
  return stage;
}

export function impactFrameStage(cmd: Extract<Command, { kind: "impactFrame" }>): HTMLElement {
  const preset = cmd.preset ?? "hit";
  const flash = cmd.flashColor ?? "white";
  const hitstop = clampImpactHitstopMs(cmd.hitstopMs, preset);
  const shake = clampImpactShakeIntensity(cmd.shakeIntensity, preset);
  const duration = clampImpactDurationMs(cmd.durationMs, preset);
  const stage = el("div", {
    class: "ecp-stage ecp-ui-command-stage",
    dataset: { testid: "ecp-impact-frame-stage", preset },
  });
  const screen = el("div", { class: "ecp-fx-screen ecp-ui-command-screen" });
  const card = el("div", {
    class: "ecp-quest-card",
    children: [
      el("div", {
        class: "ecp-quest-head",
        children: [
          el("span", { class: "ecp-quest-badge", text: IMPACT_FRAME_PRESET_LABELS[preset] }),
          el("span", { class: "ecp-quest-id", text: IMPACT_FRAME_FLASH_LABELS[flash] }),
        ],
      }),
      el("div", {
        class: "ecp-quest-body",
        text: `정지 ${hitstop}ms → 진동 강도 ${shake} (${duration}ms)`,
      }),
    ],
  });
  screen.append(card);
  stage.append(
    screen,
    el("div", { class: "ecp-fx-caption", text: `${IMPACT_FRAME_PRESET_LABELS[preset]} · 정지 ${hitstop}ms · 진동 ${shake}` })
  );
  return stage;
}
