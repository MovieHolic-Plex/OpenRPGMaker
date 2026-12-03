// start/combatModePicker.ts
// 새 프로젝트 시작 화면(컨셉 상세 · 빠른 인터뷰 · 5블레이드 조합 시트) 공용
// 『교전 방식 도트 시각 카드 선택기』 — 무대 전환(측면 파티 턴제) vs 맵 현장(심리스 현장 커맨드·합체기).
// 런처 번들에 들어가므로 무거운 편집기 모듈을 끌어오지 않는다.
import "./combatModePicker.css";
import { el } from "@/util/dom";

export type StartAdventureCombatMode = "side" | "fieldCommand";

export const START_COMBAT_FIELD_DIRECTIVE = "전투 방식: 심리스 현장 커맨드·공간 합체기 전투";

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
    thumb: "/assets/start/builtin/fallen-field.webp",
  },
  {
    id: "fieldCommand",
    label: "맵 현장 · 현장 커맨드 합체기",
    badge: "심리스 전술",
    desc: "화면 전환 없이 걷던 맵 위에서 기둥 엄폐·수면 감전·삼각 합체기로 싸웁니다.",
    thumb: "/assets/start/builtin/storm-moat.webp",
  },
];

export function createStartCombatModePicker(
  initial: StartAdventureCombatMode = "side",
  onChange?: (mode: StartAdventureCombatMode) => void,
): StartCombatModePicker {
  let current: StartAdventureCombatMode = initial;
  const cards: HTMLButtonElement[] = [];

  const sync = (): void => {
    cards.forEach((btn, idx) => {
      const opt = OPTIONS[idx]!;
      const active = opt.id === current;
      btn.classList.toggle("is-active", active);
      btn.setAttribute("aria-checked", String(active));
    });
  };

  for (const opt of OPTIONS) {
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
        text: "※ 심리스 실시간 액션 전투는 추후 지원 예정이며, 동일한 4방향 필드 보행 칩셋을 공용으로 씁니다.",
      }),
    ],
  });

  return {
    element,
    value: () => current,
    setValue: (next) => {
      current = next;
      sync();
    },
  };
}
