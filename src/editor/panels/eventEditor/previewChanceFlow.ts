import { el } from "@/util/dom";
import { chancePercents, formatChancePercent, formatChanceSummary } from "@/project/eventCommands/chanceCommand";
import type { Command } from "@/project/types";
import type { CommandPreviewContext } from "./commandPreview";

export function previewChanceFlow(cmd: Extract<Command, { kind: "chance" }>, context?: CommandPreviewContext): HTMLElement {
  const root = el("div", { class: "ecp-fork ecp-chance", dataset: { testid: "ecp-chance-preview" } });
  if (context?.skipped) root.classList.add("ecp-skipped");
  root.append(
    el("div", {
      class: "ecp-fork-cond",
      children: [
        el("span", { class: "ecp-fork-cond-icon", text: "◇" }),
        el("span", { class: "ecp-fork-cond-text", text: formatChanceSummary(cmd.branches, cmd.resultVariableId) }),
      ],
    }),
    el("div", {
      class: "ecp-fork-eval is-undetermined",
      dataset: { testid: "ecp-chance-eval" },
      text: "플레이에서 하나 뽑힘 — 미리보기는 어느 쪽도 단정하지 않음",
    }),
  );
  const percents = chancePercents(cmd.branches);
  let cursor = 0;
  root.append(
    el("div", {
      class: "ecp-fork-branches",
      children: cmd.branches.map((branch, index) => {
        const active = Number.isFinite(branch.weight) && branch.weight > 0;
        const percent = active ? percents[cursor++] ?? 0 : 0;
        const name = branch.label?.trim() || `결과 ${index + 1}`;
        return el("div", {
          class: `ecp-fork-branch ${active ? "is-possible" : "is-zero"}`,
          children: [
            el("span", { class: "ecp-fork-branch-label", text: `${name} ${formatChancePercent(percent)}%` }),
            el("span", { class: "ecp-fork-branch-count", text: `${branch.then.length}개 명령` }),
            el("span", { class: "ecp-fork-branch-hint", text: active ? "가능한 결과" : "뽑지 않음" }),
          ],
        });
      }),
    }),
  );
  return root;
}
