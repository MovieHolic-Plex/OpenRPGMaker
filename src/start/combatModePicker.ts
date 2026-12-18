// start/combatModePicker.ts
// 새 프로젝트 시작 화면(컨셉 상세 · 빠른 인터뷰 · 5블레이드 조합 시트) 공용
// 『교전 방식 도트 시각 카드 선택기』 — 무대 전환(측면 파티 턴제) vs 맵 현장(심리스 현장 커맨드·합체기).
// 런처 번들에 들어가므로 무거운 편집기 모듈을 끌어오지 않는다.
import "./combatModePicker.css";
import { el } from "@/util/dom";
import { REALTIME_ACTION_STUDIO_ENABLED } from "../../electron/shared/realtimeAction";

export type StartAdventureCombatMode = "side" | "fieldCommand" | "action";

export const START_COMBAT_FIELD_DIRECTIVE = "전투 방식: 심리스 현장 커맨드·공간 합체기 전투";
export const START_COMBAT_ACTION_DIRECTIVE = "전투 방식: 실시간 2D 액션 RPG (무기 스윙·회피·패링·보스 체간 BREAK)";

export function startCombatDirectiveFor(mode: StartAdventureCombatMode | undefined): string {
  if (mode === "fieldCommand") return START_COMBAT_FIELD_DIRECTIVE;
  if (mode === "action") return REALTIME_ACTION_STUDIO_ENABLED ? START_COMBAT_ACTION_DIRECTIVE : START_COMBAT_FIELD_DIRECTIVE;
  return "";
}

export interface StartCombatModePicker {
  readonly element: HTMLElement;
  value(): StartAdventureCombatMode;
  setValue(next: StartAdventureCombatMode): void;
}

const OPTIONS: readonly {
  readonly id: StartAdventureCombatMode;
  readonly label: string;
  readonly badge: string;
  readonly desc: string;
  readonly thumb: string;
}[] = [
  {
    id: "side",
    label: "무대 전환 · 측면 파티 턴제",
    badge: "정통 JRPG",
    desc: "적과 마주치면 전용 전투 배경으로 전환해 좌우 대열로 싸웁니다.",
    thumb: "/assets/battle-look/pixel.jpg",
  },
  {
    id: "fieldCommand",
    label: "맵 현장 · 현장 커맨드 합체기",
    badge: "심리스 전술",
    desc: "화면 전환 없이 걷던 맵 위에서 기둥 엄폐·수면 감전·삼각 합체기로 싸웁니다.",
    thumb: "/assets/start/builtin/storm-moat.webp",
  },
  {
    id: "action",
    label: "실시간 2D · 스윙·패링 액션",
    badge: "액션 RPG",
    desc: "필드에서 곧바로 무기 스윙 호·회피 무적·패링 카운터·보스 체간 BREAK로 교전합니다.",
    thumb: "/assets/start/builtin/storm-boss.webp",
  },
];

export function createStartCombatModePicker(
  initial: StartAdventureCombatMode = "side",
  onChange?: (mode: StartAdventureCombatMode) => void,
): StartCombatModePicker {
  const visibleOptions = REALTIME_ACTION_STUDIO_ENABLED
    ? OPTIONS
    : OPTIONS.filter((opt) => opt.id !== "action");
  const normalizeMode = (m: StartAdventureCombatMode): StartAdventureCombatMode =>
    !REALTIME_ACTION_STUDIO_ENABLED && m === "action" ? "fieldCommand" : m;
  let current: StartAdventureCombatMode = normalizeMode(initial);
  const cards: HTMLButtonElement[] = [];

  const sync = (): void => {
    cards.forEach((btn, idx) => {
      const opt = visibleOptions[idx]!;
      const active = opt.id === current;
      btn.classList.toggle("is-active", active);
      btn.setAttribute("aria-checked", String(active));
    });
  };

  for (const opt of visibleOptions) {
    const btn = el("button", {
      class: "scmp-card",
      attrs: { type: "button", role: "radio", "aria-checked": String(opt.id === current) },
      dataset: { testid: `start-combat-mode-${opt.id}`, mode: opt.id },
      on: {
        click: () => {
          if (current === opt.id) return;
          current = opt.id;
          sync();
          onChange?.(current);
        },
      },
      children: [
        el("img", {
          class: "scmp-thumb",
          attrs: { src: opt.thumb, alt: opt.label, decoding: "async", draggable: "false" },
        }),
        el("span", {
          class: "scmp-row",
          children: [
            el("strong", { class: "scmp-label", text: opt.label }),
            el("span", { class: "scmp-badge", text: opt.badge }),
          ],
        }),
        el("span", { class: "scmp-desc", text: opt.desc }),
      ],
    });
    cards.push(btn);
  }

  sync();

  const element = el("div", {
    class: "scmp-box",
    dataset: { testid: "start-combat-mode-picker" },
    children: [
      el("div", {
        class: "scmp-head",
        children: [
          el("span", { class: "scmp-title", text: "전투 공간 · 어떻게 싸울까요?" }),
          el("span", { class: "scmp-sub", text: "자료집에서 언제든 변경 가능" }),
        ],
      }),
      el("div", {
        class: "scmp-grid",
        attrs: { role: "radiogroup", "aria-label": "전투 공간 선택" },
        children: cards,
      }),
      el("p", {
        class: "scmp-upcoming",
        text: REALTIME_ACTION_STUDIO_ENABLED
          ? "※ 실시간 2D 액션 RPG · RTS 다진영 자율 교전 · 8×6 격자 SRPG는 에디터 상단 [⚔ 전투 스튜디오]에서 언제든 전환·조합할 수 있습니다."
          : "※ 몬스터 포획 턴제 · 8×6 전술 격자 SRPG · 다진영 자율 교전 보조 모듈은 에디터 상단 [⚔ 전투 스튜디오]에서 언제든 전환·조합할 수 있습니다.",
      }),
    ],
  });

  return {
    element,
    value: () => current,
    setValue: (next) => {
      current = normalizeMode(next);
      sync();
    },
  };
}
