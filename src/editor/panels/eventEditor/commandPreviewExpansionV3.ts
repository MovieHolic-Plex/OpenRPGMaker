// 3차 확장 이벤트 커맨드 10종 우측 실시간 미리보기 무대.
import {
  BOSS_INTRO_THEME_LABELS,
  clampBossIntroDurationMs,
  clampCrisisDurationSec,
  clampLeapHeightPx,
  clampProjectileArcPx,
  clampScrollSpeed,
  clampToastDurationMs,
  clampVisionAngle,
  clampVisionRange,
  CRISIS_COUNTDOWN_STYLE_LABELS,
  LOCK_PUZZLE_MODE_LABELS,
  normalizeLockAnswer,
  PROJECTILE_STYLE_LABELS,
  SCROLL_BACKDROP_LABELS,
  TOAST_TONE_LABELS,
  VISION_CONE_COLOR_LABELS,
} from "@/project/expansionCommandsV3";
import type { Command } from "@/project/types";
import { el } from "@/util/dom";

function previewWrap(testid: string, screenChild: HTMLElement, caption: string): HTMLElement {
  const stage = el("div", {
    class: "ecp-stage ecp-ui-command-stage",
    dataset: { testid },
  });
  const screen = el("div", { class: "ecp-fx-screen ecp-ui-command-screen", children: [screenChild] });
  stage.append(screen, el("div", { class: "ecp-fx-caption", text: caption }));
  return stage;
}

export function inspectHotspotStage(cmd: Extract<Command, { kind: "inspectHotspot" }>): HTMLElement {
  const spots = cmd.hotspots?.length ? cmd.hotspots : [{ label: "조사 지점", x: 50, y: 50, clueText: "" }];
  const board = el("div", {
    class: "ecp-quest-card",
    children: [
      el("div", {
        class: "ecp-quest-head",
        children: [
          el("span", { class: "ecp-quest-badge", text: `핫스팟 ${spots.length}곳` }),
          el("span", { class: "ecp-quest-id", text: cmd.title.trim() || "현장 조사" }),
        ],
      }),
      el("div", {
        class: "ecp-quest-body",
        text: spots.map((s, i) => `${i + 1}. ${s.label} (${s.x}%, ${s.y}%)`).slice(0, 3).join("\n"),
      }),
    ],
  });
  return previewWrap("ecp-inspect-hotspot-stage", board, `${cmd.title.trim() || "현장 조사"} · 핀 ${spots.length}개`);
}

export function combinationLockStage(cmd: Extract<Command, { kind: "combinationLock" }>): HTMLElement {
  const mode = cmd.mode ?? "digits";
  const ans = normalizeLockAnswer(cmd.answer, mode);
  const drums = el("div", {
    class: "ecp-quest-head",
    children: [...ans].map((ch) => el("span", { class: "ecp-quest-badge", text: ch })),
  });
  const card = el("div", {
    class: "ecp-quest-card",
    children: [
      el("div", { class: "ecp-quest-id", text: cmd.prompt?.trim() || "다이얼 자물쇠" }),
      drums,
    ],
  });
  return previewWrap("ecp-combination-lock-stage", card, `${LOCK_PUZZLE_MODE_LABELS[mode]} · 정답 "${ans}"`);
}

export function characterLeapStage(cmd: Extract<Command, { kind: "characterLeap" }>): HTMLElement {
  const who = cmd.target === "player" ? "주인공" : cmd.target.eventId ? `이벤트(${cmd.target.eventId})` : "이 이벤트";
  const h = clampLeapHeightPx(cmd.heightPx);
  const card = el("div", {
    class: "ecp-quest-card",
    children: [
      el("div", {
        class: "ecp-quest-head",
        children: [
          el("span", { class: "ecp-quest-badge", text: "포물선 도약" }),
          el("span", { class: "ecp-quest-id", text: who }),
        ],
      }),
      el("div", {
        class: "ecp-quest-body",
        text: `이동 (${cmd.dx >= 0 ? "+" : ""}${cmd.dx}, ${cmd.dy >= 0 ? "+" : ""}${cmd.dy})칸 · 높이 ${h}px`,
      }),
    ],
  });
  return previewWrap("ecp-character-leap-stage", card, `${who} 도약 (${cmd.dx}, ${cmd.dy}) · ${h}px`);
}

export function throwProjectileStage(cmd: Extract<Command, { kind: "throwProjectile" }>): HTMLElement {
  const style = cmd.style ?? "arrow";
  const arc = clampProjectileArcPx(cmd.arcHeightPx);
  const card = el("div", {
    class: "ecp-quest-card",
    children: [
      el("div", {
        class: "ecp-quest-head",
        children: [
          el("span", { class: "ecp-quest-badge", text: PROJECTILE_STYLE_LABELS[style] }),
          el("span", { class: "ecp-quest-id", text: arc > 0 ? `곡사 ${arc}px` : "직사" }),
        ],
      }),
      el("div", {
        class: "ecp-quest-body",
        text: `${clampProjectileArcPx(cmd.arcHeightPx) > 0 ? "포물선 궤적" : "직선 궤적"} · ${cmd.durationMs ?? 420}ms`,
      }),
    ],
  });
  return previewWrap("ecp-throw-projectile-stage", card, `${PROJECTILE_STYLE_LABELS[style]} 투척`);
}

export function toastNotificationStage(cmd: Extract<Command, { kind: "toastNotification" }>): HTMLElement {
  const tone = cmd.tone ?? "item";
  const card = el("div", {
    class: "ecp-quest-card",
    children: [
      el("div", {
        class: "ecp-quest-head",
        children: [
          el("span", { class: "ecp-quest-badge", text: TOAST_TONE_LABELS[tone] }),
          ...(cmd.grantGold ? [el("span", { class: "ecp-quest-id", text: `+${cmd.grantGold}G` })] : []),
        ],
      }),
      el("div", { class: "ecp-quest-body", text: cmd.title.trim() || "(빈 알림)" }),
    ],
  });
  return previewWrap(
    "ecp-toast-notification-stage",
    card,
    `${TOAST_TONE_LABELS[tone]} · ${clampToastDurationMs(cmd.durationMs)}ms`
  );
}

export function bossIntroCardStage(cmd: Extract<Command, { kind: "bossIntroCard" }>): HTMLElement {
  const theme = cmd.theme ?? "boss";
  const subtitle = cmd.subtitle?.trim();
  const card = el("div", {
    class: "ecp-boss-intro-card",
    dataset: { theme },
    children: [
      el("div", { class: "ecp-boss-intro-badge", text: BOSS_INTRO_THEME_LABELS[theme] }),
      ...(cmd.epithet?.trim() ? [el("div", { class: "ecp-boss-intro-epithet", text: cmd.epithet.trim() })] : []),
      el("div", { class: "ecp-boss-intro-title", text: cmd.title.trim() || "(보스 이름)" }),
      ...(subtitle ? [el("div", { class: "ecp-boss-intro-subtitle", text: subtitle })] : []),
    ],
  });
  return previewWrap(
    "ecp-boss-intro-stage",
    card,
    `${cmd.title.trim() || "보스 컷인"} · ${BOSS_INTRO_THEME_LABELS[theme]} · ${clampBossIntroDurationMs(cmd.durationMs)}ms`
  );
}

export function radialChoiceWheelStage(cmd: Extract<Command, { kind: "radialChoiceWheel" }>): HTMLElement {
  const lines = [
    `▲ ${cmd.upLabel.trim() || "(위)"}`,
    `▶ ${cmd.rightLabel.trim() || "(오른쪽)"}`,
    ...(cmd.downLabel?.trim() ? [`▼ ${cmd.downLabel.trim()}`] : []),
    ...(cmd.leftLabel?.trim() ? [`◀ ${cmd.leftLabel.trim()}`] : []),
  ];
  const card = el("div", {
    class: "ecp-quest-card",
    children: [
      el("div", {
        class: "ecp-quest-head",
        children: [
          el("span", { class: "ecp-quest-badge", text: "4방향 휠" }),
          el("span", { class: "ecp-quest-id", text: cmd.variableId || "(변수 미지정)" }),
        ],
      }),
      el("div", { class: "ecp-quest-body", text: lines.join("  ·  ") }),
    ],
  });
  return previewWrap("ecp-radial-wheel-stage", card, `선택 결과 → ${cmd.variableId || "변수"}`);
}

export function scrollingTextStage(cmd: Extract<Command, { kind: "scrollingText" }>): HTMLElement {
  const bg = cmd.backdrop ?? "dim";
  const firstLine = cmd.body.trim().split("\n")[0] || "(본문 없음)";
  const card = el("div", {
    class: "ecp-quest-card",
    children: [
      el("div", {
        class: "ecp-quest-head",
        children: [
          el("span", { class: "ecp-quest-badge", text: SCROLL_BACKDROP_LABELS[bg] }),
          el("span", { class: "ecp-quest-id", text: `${clampScrollSpeed(cmd.speedPxPerSec)}px/s` }),
        ],
      }),
      el("div", {
        class: "ecp-quest-body",
        text: `${cmd.heading?.trim() ? `[${cmd.heading.trim()}] ` : ""}${firstLine}`,
      }),
    ],
  });
  return previewWrap("ecp-scrolling-text-stage", card, `스크롤 자막 · ${SCROLL_BACKDROP_LABELS[bg]}`);
}

export function visionConeStage(cmd: Extract<Command, { kind: "visionCone" }>): HTMLElement {
  const mode = cmd.mode ?? "enable";
  const color = cmd.color ?? "amber";
  const card = el("div", {
    class: "ecp-quest-card",
    children: [
      el("div", {
        class: "ecp-quest-head",
        children: [
          el("span", { class: "ecp-quest-badge", text: mode === "enable" ? "시야 ON" : "시야 OFF" }),
          el("span", { class: "ecp-quest-id", text: cmd.targetEventId?.trim() || "이 이벤트" }),
        ],
      }),
      el("div", {
        class: "ecp-quest-body",
        text:
          mode === "enable"
            ? `사거리 ${clampVisionRange(cmd.rangeTiles)}칸 · 시야각 ${clampVisionAngle(cmd.angleDeg)}° · ${VISION_CONE_COLOR_LABELS[color]}`
            : "해당 이벤트의 시야 부채꼴을 제거합니다.",
      }),
    ],
  });
  return previewWrap("ecp-vision-cone-stage", card, `경비 시야 콘 · ${mode === "enable" ? "켜기" : "끄기"}`);
}

export function crisisCountdownStage(cmd: Extract<Command, { kind: "crisisCountdown" }>): HTMLElement {
  const mode = cmd.mode ?? "start";
  const style = cmd.style ?? "danger";
  const sec = clampCrisisDurationSec(cmd.durationSec);
  const card = el("div", {
    class: "ecp-quest-card",
    children: [
      el("div", {
        class: "ecp-quest-head",
        children: [
          el("span", { class: "ecp-quest-badge", text: mode === "start" ? CRISIS_COUNTDOWN_STYLE_LABELS[style] : "카운트 중지" }),
          ...(mode === "start" ? [el("span", { class: "ecp-quest-id", text: `${sec}초` })] : []),
        ],
      }),
      el("div", {
        class: "ecp-quest-body",
        text: mode === "start" ? `${cmd.label?.trim() || "제한 시간"} — 00:${String(sec % 60).padStart(2, "0")}.0` : "진행 중인 위기 타이머를 종료합니다.",
      }),
    ],
  });
  return previewWrap("ecp-crisis-countdown-stage", card, mode === "start" ? `위기 카운트다운 · ${sec}초` : "위기 카운트다운 중지");
}
