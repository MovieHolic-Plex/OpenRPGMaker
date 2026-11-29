import type { ChanceBranch, Command } from "@/project/types";
import { el } from "@/util/dom";
import { databasePicker } from "./conditionForm";
import { renderEditorIcon } from "./editorIcons";
import type { CommandEditContext } from "./types";
import { formatWeightedBranchPercent, weightedBranchPercents } from "./weightedBranchTable";
import { showConfirm } from "@/editor/ui/modal";

type ChanceCommand = Extract<Command, { kind: "chance" }>;
type DraftRow = { label: string; weight: number; then: Command[] };

export function chanceBody(context: CommandEditContext, cmd: ChanceCommand): HTMLElement {
  const latest = (): ChanceCommand => {
    const current = context.getCurrentCommand?.();
    return current?.kind === "chance" ? current : cmd;
  };

  const wrap = el("div", {
    class: "weighted-branch-command-body cream-command-form",
    dataset: { testid: "event-command-chance-form" },
  });
  const rows: DraftRow[] = latest().branches.map((branch) => ({
    label: branch.label ?? "",
    weight: branch.weight,
    then: branch.then,
  }));
  let resultVariableId = latest().resultVariableId ?? "";
  const rowsHost = el("div", { class: "weighted-branch-rows", dataset: { testid: "chance-branch-rows" } });
  const allZeroError = el("span", {
    class: "weighted-branch-error",
    text: "뽑을 결과의 확률을 0%보다 크게 설정하세요.",
    attrs: { role: "status" },
    dataset: { testid: "chance-all-zero" },
  });
  const destination = el("div", { class: "weighted-branch-destination", dataset: { testid: "chance-destination" } });

  const commit = (): void => {
    const branches: ChanceBranch[] = rows.map((row) => ({
      ...(row.label.trim() ? { label: row.label } : {}),
      weight: row.weight,
      then: row.then,
    }));
    const trimmed = resultVariableId.trim();
    context.actions.replaceCommand(context.path, {
      kind: "chance",
      branches,
      ...(trimmed ? { resultVariableId: trimmed } : {}),
    });
  };

  const picker = databasePicker("variable", resultVariableId, (id) => {
    resultVariableId = id;
    commit();
    refreshDestination();
  }, "chance-result-variable");
  const pickerButton = picker.querySelector("button");
  function refreshDestination(): void {
    destination.dataset.variableId = resultVariableId;
    if (pickerButton) {
      pickerButton.textContent = resultVariableId.trim() ? pickerButton.textContent : "결과를 저장할 변수 선택(선택)";
      pickerButton.setAttribute("aria-label", `결과 저장 변수: ${pickerButton.textContent}`);
    }
  }

  let controls: ReturnType<typeof createRow>[] = [];
  const refresh = (editing?: HTMLInputElement): void => {
    const percentages = weightedBranchPercents(rows);
    const positiveCount = rows.filter((row) => row.weight > 0).length;
    allZeroError.hidden = positiveCount > 0;
    wrap.dataset.allZero = String(positiveCount === 0);
    let positiveIndex = 0;
    for (const [index, row] of rows.entries()) {
      const control = controls[index];
      if (!control) continue;
      const active = row.weight > 0;
      const percent = active ? percentages[positiveIndex] ?? 0 : 0;
      const value = active ? String(positiveIndex++) : "";
      if (control.chance !== editing && control.chance.getAttribute("aria-invalid") !== "true") {
        control.chance.value = formatWeightedBranchPercent(percent);
      }
      control.chance.disabled = rows.length === 1 && active;
      control.remove.disabled = rows.length === 1 || (active && positiveCount === 1);
      control.remove.title = control.remove.disabled ? "뽑을 결과가 하나 이상 필요합니다" : "결과 삭제";
      control.badge.textContent = active ? value : "뽑지 않음";
      control.badge.dataset.resultValue = value;
      control.badge.setAttribute("aria-label", active ? `저장값 ${value}` : "뽑지 않음");
      control.meter.setAttribute("aria-valuenow", String(percent));
      control.meter.setAttribute("aria-label", `${row.label || `결과 ${index + 1}`} 확률`);
      control.fill.style.width = `${percent}%`;
    }
  };

  const renderRows = (focusIndex?: number): void => {
    controls = rows.map(createRow);
    rowsHost.replaceChildren(...controls.map((control) => control.root));
    refresh();
    if (focusIndex !== undefined) controls[focusIndex]?.name.focus();
  };

  function createRow(row: DraftRow, index: number) {
    const name = el("input", {
      class: "weighted-branch-label-input",
      value: row.label,
      attrs: { type: "text", autocomplete: "off", "aria-label": `결과 ${index + 1} 이름` },
      dataset: { testid: `chance-label-${index}` },
    });
    const chance = el("input", {
      class: "weighted-branch-chance-input",
      attrs: { type: "number", min: "0", max: "100", step: "any", "aria-label": `결과 ${index + 1} 확률 (%)` },
      dataset: { testid: `chance-weight-${index}` },
    });
    const error = el("span", { class: "weighted-branch-error", text: "0–100% 입력", attrs: { role: "status" } });
    error.hidden = true;
    const badge = el("output", { class: "weighted-branch-index", dataset: { testid: `chance-index-${index}` } });
    const fill = el("span", { class: "weighted-branch-meter-fill" });
    const meter = el("div", {
      class: "weighted-branch-meter",
      children: [fill],
      attrs: { role: "meter", "aria-valuemin": "0", "aria-valuemax": "100" },
      dataset: { testid: `chance-meter-${index}` },
    });
    const remove = el("button", {
      class: "btn small weighted-branch-remove",
      children: [renderEditorIcon("trash")],
      attrs: { type: "button", "aria-label": `결과 ${index + 1} 삭제`, title: "결과 삭제" },
      dataset: { testid: `chance-remove-${index}` },
      on: {
        click: () => {
          if (rows.length === 1 || (row.weight > 0 && rows.filter((candidate) => candidate.weight > 0).length === 1)) return;
          const drop = (): void => {
            rows.splice(index, 1);
            commit();
            renderRows(Math.min(index, rows.length - 1));
          };
          if (row.then.length === 0) {
            drop();
            return;
          }
          void showConfirm({
            title: "결과 삭제",
            message: "이 결과에 들어있는 명령이 함께 삭제됩니다. 진행할까요?",
            confirmLabel: "삭제",
            cancelLabel: "유지",
            danger: true,
          }).then((confirmed) => {
            if (confirmed) drop();
          });
        },
      },
    });
    let composing = false;
    const syncName = (): void => {
      if (composing || row.label === name.value) return;
      row.label = name.value;
      commit();
      refresh();
    };
    name.addEventListener("compositionstart", () => { composing = true; });
    name.addEventListener("compositionend", () => { composing = false; syncName(); });
    name.addEventListener("input", syncName);
    name.addEventListener("change", syncName);
    const syncChance = (): void => {
      const percent = Number(chance.value);
      const valid = chance.value.trim() !== "" && Number.isFinite(percent) && percent >= 0 && percent <= 100
        && (rows.length > 1 || percent === 100);
      chance.setAttribute("aria-invalid", String(!valid));
      error.hidden = valid;
      if (!valid) return;
      const others = rows.filter((candidate) => candidate !== row);
      const maximum = others.reduce((max, candidate) => Math.max(max, candidate.weight), 0);
      const total = maximum > 0 ? others.reduce((sum, candidate) => sum + candidate.weight / maximum, 0) : 0;
      for (const other of others) {
        other.weight = total > 0 ? (100 - percent) * (other.weight / maximum / total) : (100 - percent) / others.length;
      }
      row.weight = percent;
      commit();
      refresh(chance);
    };
    chance.addEventListener("input", syncChance);
    chance.addEventListener("change", syncChance);
    const root = el("div", {
      class: "weighted-branch-row",
      dataset: { testid: `chance-row-${index}` },
      children: [
        el("label", { class: "weighted-branch-name-field", children: [el("span", { class: "weighted-branch-label", text: `결과 ${index + 1}` }), name] }),
        el("label", { class: "weighted-branch-chance-field", children: [
          el("span", { class: "weighted-branch-label", text: "확률" }),
          el("span", { class: "weighted-branch-percent-control", children: [chance, el("span", { text: "%", attrs: { "aria-hidden": "true" } })] }),
        ] }),
        remove, meter,
        el("div", { class: "weighted-branch-mapping", children: [renderEditorIcon("arrowRight"), el("span", { text: "저장값" }), badge] }),
        error,
      ],
    });
    return { root, name, chance, badge, meter, fill, remove };
  }

  const add = el("button", {
    class: "btn small weighted-branch-add",
    children: [renderEditorIcon("plus"), "결과 추가"],
    attrs: { type: "button" },
    dataset: { testid: "chance-add-row" },
    on: {
      click: () => {
        const percentages = weightedBranchPercents(rows);
        let cursor = 0;
        rows.forEach((row) => { if (row.weight > 0) row.weight = percentages[cursor++] ?? 0; });
        rows.push({ label: `결과 ${rows.length + 1}`, weight: 100 / (rows.filter((row) => row.weight > 0).length + 1), then: [] });
        commit();
        renderRows(rows.length - 1);
      },
    },
  });
  destination.append(
    renderEditorIcon("arrowDown"),
    el("span", { class: "weighted-branch-label", text: "뽑힌 결과의 저장값(선택)" }),
    picker,
  );
  wrap.append(
    el("div", { class: "weighted-branch-toolbar", children: [el("span", { class: "weighted-branch-label", text: "하나 뽑기 · 나머지 확률 자동 조정 · 각 결과의 명령은 목록에서 편집" }), add] }),
    rowsHost,
    allZeroError,
    destination,
  );
  renderRows();
  refreshDestination();
  return wrap;
}

export function validateChanceForm(formHost: HTMLElement): boolean {
  const form = formHost.querySelector<HTMLElement>("[data-testid='event-command-chance-form']");
  if (!form) return true;
  const invalid = Array.from(form.querySelectorAll<HTMLInputElement>("input"))
    .find((input) => input.getAttribute("aria-invalid") === "true");
  if (invalid) {
    invalid.focus();
    return false;
  }
  if (form.dataset.allZero === "true") {
    form.querySelector<HTMLInputElement>(".weighted-branch-chance-input")?.focus();
    return false;
  }
  return true;
}
