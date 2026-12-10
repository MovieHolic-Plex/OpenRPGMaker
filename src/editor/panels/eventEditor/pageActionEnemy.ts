// editor/panels/eventEditor/pageActionEnemy.ts
// 이벤트 페이지 직접 실시간 액션 적·보스 바인딩(EventPage.actionEnemy) 인스펙터 폼.

import { updateEventPage } from "@/editor/eventPages";
import { store } from "@/project/store";
import type { EventPage, EventPageActionEnemy, MapId } from "@/project/types";
import { el } from "@/util/dom";

function fieldRow(label: string, control: HTMLElement): HTMLElement {
  return el("label", {
    class: "event-horror-field",
    children: [el("span", { text: label }), control],
  });
}

export function renderPageActionEnemy(mapId: MapId, eventId: string, page: EventPage): HTMLElement {
  const project = store.getCurrent();
  const enemies = project.database.enemies;
  const binding = page.actionEnemy;

  const enemySelect = el("select", { dataset: { testid: "event-page-action-enemy-select" } }) as HTMLSelectElement;
  enemySelect.append(el("option", { attrs: { value: "" }, text: "사용 안 함 (일반 이벤트/NPC)" }));
  for (const enemy of enemies) {
    enemySelect.append(el("option", { attrs: { value: enemy.id }, text: `${enemy.name} (${enemy.id})` }));
  }
  enemySelect.value = binding?.enemyId ?? "";
  enemySelect.addEventListener("change", () => {
    const nextEnemyId = enemySelect.value;
    if (!nextEnemyId) {
      updateEventPage(mapId, eventId, page.id, { actionEnemy: undefined }, "실시간 액션 적 바인딩 해제");
      return;
    }
    const next: EventPageActionEnemy = {
      ...(binding ?? { onDefeatSelfSwitch: "A" }),
      enemyId: nextEnemyId,
    };
    updateEventPage(mapId, eventId, page.id, { actionEnemy: next }, "실시간 액션 적 바인딩");
  });

  const wrap = el("div", {
    class: "event-page-movement-stack",
    dataset: { testid: "event-page-action-enemy-wrap" },
    children: [fieldRow("액션 몬스터", enemySelect)],
  });

  if (!binding) return wrap;

  const setBinding = (patch: Partial<EventPageActionEnemy>): void => {
    const next: EventPageActionEnemy = { ...binding, ...patch };
    if (!next.boss) delete next.boss;
    if (!next.onDefeatSelfSwitch) delete next.onDefeatSelfSwitch;
    if (!next.onDefeatSwitchId) delete next.onDefeatSwitchId;
    updateEventPage(mapId, eventId, page.id, { actionEnemy: next }, "실시간 액션 적 옵션 변경");
  };

  const bossCheck = el("input", {
    attrs: { type: "checkbox" },
    dataset: { testid: "event-page-action-enemy-boss" },
  }) as HTMLInputElement;
  bossCheck.checked = binding.boss === true;
  bossCheck.addEventListener("change", () => setBinding({ boss: bossCheck.checked ? true : undefined }));

  const selfSwSelect = el("select", {
    dataset: { testid: "event-page-action-enemy-self-switch" },
  }) as HTMLSelectElement;
  for (const [val, text] of [
    ["", "켜지 않음"],
    ["A", "셀프 스위치 A 켜기"],
    ["B", "셀프 스위치 B 켜기"],
    ["C", "셀프 스위치 C 켜기"],
    ["D", "셀프 스위치 D 켜기"],
  ] as const) {
    selfSwSelect.append(el("option", { attrs: { value: val }, text }));
  }
  selfSwSelect.value = binding.onDefeatSelfSwitch ?? "";
  selfSwSelect.addEventListener("change", () => {
    const v = selfSwSelect.value;
    setBinding({ onDefeatSelfSwitch: v === "A" || v === "B" || v === "C" || v === "D" ? v : undefined });
  });

  const globalSwInput = el("input", {
    attrs: { type: "text", placeholder: "처치 시 켤 글로벌 스위치 ID (선택)" },
    dataset: { testid: "event-page-action-enemy-switch" },
  }) as HTMLInputElement;
  globalSwInput.value = binding.onDefeatSwitchId ?? "";
  globalSwInput.addEventListener("change", () => {
    const trimmed = globalSwInput.value.trim();
    setBinding({ onDefeatSwitchId: trimmed || undefined });
  });

  wrap.append(
    fieldRow("보스 HUD·슈퍼아머", bossCheck),
    fieldRow("처치 셀프 스위치", selfSwSelect),
    fieldRow("처치 글로벌 스위치", globalSwInput),
  );
  return wrap;
}
