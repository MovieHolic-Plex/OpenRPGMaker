import type { ChanceBranch, Command, M2CommandFields } from "@/project/types";

export type ChanceCommand = Extract<Command, { kind: "chance" }>;

export function defaultChanceBranches(): ChanceBranch[] {
  return [
    { label: "결과 1", weight: 1, then: [] },
    { label: "결과 2", weight: 1, then: [] },
  ];
}

export function emptyChanceCommand(): ChanceCommand {
  return { kind: "chance", branches: defaultChanceBranches() };
}

/** Parse `label=weight` lines, keeping zero-weight rows for editing. */
export function parseChanceTable(table: string): { label: string; weight: number }[] {
  const rows: { label: string; weight: number }[] = [];
  for (const rawLine of table.split(/\r?\n/)) {
    const line = rawLine.trim();
    if (!line) continue;
    const [name, value] = line.split("=");
    if (value === undefined) continue;
    const weight = Number(value);
    if (!Number.isFinite(weight) || weight < 0) continue;
    rows.push({ label: name?.trim() || `결과${rows.length + 1}`, weight });
  }
  return rows;
}

/**
 * Pick one branch index with a [0, 1) roll. Only rows with weight > 0 participate.
 * Returns undefined when nothing can be picked. Algorithm matches the legacy
 * Weighted Branch runtime (`selectWeightedIndex`).
 */
export function pickChanceIndex(branches: readonly { readonly weight: number }[], random: number): number | undefined {
  const positive: { index: number; weight: number }[] = [];
  for (let index = 0; index < branches.length; index += 1) {
    const weight = branches[index]?.weight ?? 0;
    if (Number.isFinite(weight) && weight > 0) positive.push({ index, weight });
  }
  if (positive.length === 0) return undefined;
  const total = positive.reduce((sum, row) => sum + row.weight, 0);
  let cursor = random * total;
  for (const row of positive) {
    cursor -= row.weight;
    if (cursor <= 0) return row.index;
  }
  return positive[positive.length - 1]?.index;
}

/** Number stored in resultVariableId: 1-based among positive-weight rows, or 0-based when resultIndexBase is 0. */
export function chanceResultValue(
  branches: readonly { readonly weight: number }[],
  pickedIndex: number,
  resultIndexBase: 0 | 1 = 1,
): number {
  let value = resultIndexBase;
  for (let index = 0; index < branches.length; index += 1) {
    const weight = branches[index]?.weight ?? 0;
    if (!(Number.isFinite(weight) && weight > 0)) continue;
    if (index === pickedIndex) return value;
    value += 1;
  }
  return value;
}

export function isWeightedBranchM2(command: Command): command is Extract<Command, { kind: "m2Command" }> {
  return command.kind === "m2Command" && command.commandId === "m2-211-weighted-branch";
}

export function chanceFromWeightedBranchFields(
  fields: M2CommandFields | undefined,
  resultIndexBase: 0 | 1 | undefined = 0,
): ChanceCommand {
  const table = fields && typeof fields.table === "string" ? fields.table : String(fields?.table ?? "");
  const rows = parseChanceTable(table);
  const resultVariableId = String(fields?.resultVariableId ?? "").trim();
  return {
    kind: "chance",
    branches: (rows.length ? rows : defaultChanceBranches().map(({ label, weight }) => ({ label, weight }))).map((row) => ({
      label: row.label,
      weight: row.weight,
      then: [],
    })),
    ...(resultVariableId ? { resultVariableId } : {}),
    ...(resultIndexBase === 0 || resultIndexBase === 1 ? { resultIndexBase } : {}),
  };
}

export function chanceBranchLabel(branch: ChanceBranch, index: number): string {
  const name = branch.label?.trim() || `결과 ${index + 1}`;
  return `「${name}」이 뽑혔을 때`;
}

/** Unrounded percentages for positive-weight rows, same scale as the weighted-branch editor. */
export function chancePercents(branches: readonly { readonly weight: number }[]): number[] {
  const positive = branches.filter((row) => Number.isFinite(row.weight) && row.weight > 0);
  if (positive.length === 0) return [];
  const maximum = positive.reduce((max, row) => Math.max(max, row.weight), 0);
  const total = positive.reduce((sum, row) => sum + row.weight / maximum, 0);
  return positive.map((row) => (row.weight / maximum / total) * 100);
}

export function formatChancePercent(value: number): string {
  if (value > 0 && value < 0.01) return String(Number(value.toPrecision(3)));
  const remainder = 100 - value;
  if (remainder > Number.EPSILON * 100 && remainder < 0.01) {
    const decimals = Math.min(14, Math.max(2, 2 - Math.floor(Math.log10(remainder))));
    return String(Number(value.toFixed(decimals)));
  }
  return String(Number(value.toFixed(2)));
}

export function formatChanceSummary(
  branches: readonly ChanceBranch[],
  resultVariableId?: string,
  variableName?: string,
): string {
  const percents = chancePercents(branches);
  let cursor = 0;
  const labels = branches.map((branch, index) => {
    const name = branch.label?.trim() || `결과 ${index + 1}`;
    if (!(Number.isFinite(branch.weight) && branch.weight > 0)) return `${name} 0%`;
    const percent = percents[cursor++];
    return percent === undefined ? name : `${name} ${formatChancePercent(percent)}%`;
  });
  const shown = labels.slice(0, 3);
  if (labels.length > 3) shown.push(`외 ${labels.length - 3}`);
  const outcomes = shown.length ? shown.join(" · ") : "결과 없음";
  const id = resultVariableId?.trim();
  return id ? `${outcomes} → 변수 ${variableName?.trim() || id}` : outcomes;
}
