// editor/panels/eventEditor/commandBodyPlugin.ts — Auto-generated parameter form for `{ kind: "pluginCommand" }`.
import { coercePluginParams } from "@/project/plugins/validate";
import type { PluginParamDef, PluginParamValues } from "@/project/plugins/types";
import { store } from "@/project/store";
import type { Command, Project } from "@/project/types";
import { el } from "@/util/dom";
import type { CommandEditContext } from "./types";

type PluginEventCommand = Extract<Command, { kind: "pluginCommand" }>;

function pickerOptionsForParam(project: Project, def: PluginParamDef): { value: string; label: string }[] | null {
  switch (def.type) {
    case "select":
      return (def.options ?? []).map((o) => ({ value: o.value, label: o.label }));
    case "switch":
      return [{ value: "", label: "(선택 안 함)" }, ...project.switches.map((s) => ({ value: s.id, label: `${s.name || s.id} (${s.id})` }))];
    case "variable":
      return [{ value: "", label: "(선택 안 함)" }, ...project.variables.map((v) => ({ value: v.id, label: `${v.name || v.id} (${v.id})` }))];
    case "item":
      return [{ value: "", label: "(선택 안 함)" }, ...project.database.items.map((i) => ({ value: i.id, label: `${i.name || i.id} (${i.id})` }))];
    case "actor":
      return [{ value: "", label: "(선택 안 함)" }, ...project.database.actors.map((a) => ({ value: a.id, label: `${a.name || a.id} (${a.id})` }))];
    case "skill":
      return [{ value: "", label: "(선택 안 함)" }, ...project.database.skills.map((s) => ({ value: s.id, label: `${s.name || s.id} (${s.id})` }))];
    case "map":
      return [{ value: "", label: "(선택 안 함)" }, ...Object.values(project.maps).map((m) => ({ value: m.id, label: `${m.name || m.id} (${m.id})` }))];
    case "resource":
      return [{ value: "", label: "(선택 안 함)" }, ...Object.keys(project.assets.uploaded).map((id) => ({ value: id, label: id }))];
    default:
      return null;
  }
}

export function renderPluginParamControl(
  project: Project,
  key: string,
  def: PluginParamDef,
  value: string | number | boolean | undefined,
  onChange: (next: string | number | boolean) => void,
): HTMLElement {
  const row = el("label", { class: "event-form-row" });
  row.style.display = "grid";
  row.style.gridTemplateColumns = "128px minmax(0, 1fr)";
  row.style.alignItems = "center";
  row.style.gap = "8px";
  const labelWrap = el("span", { text: def.label });
  if (def.description) labelWrap.title = def.description;
  row.append(labelWrap);

  const pickerOpts = pickerOptionsForParam(project, def);
  if (pickerOpts) {
    const select = el("select", { dataset: { testid: `plugin-param-${key}` } }) as HTMLSelectElement;
    for (const opt of pickerOpts) {
      const o = el("option", { text: opt.label, attrs: { value: opt.value } }) as HTMLOptionElement;
      if (String(value ?? "") === opt.value) o.selected = true;
      select.append(o);
    }
    select.addEventListener("change", () => onChange(select.value));
    row.append(select);
    return row;
  }

  if (def.type === "boolean") {
    const chk = el("input", { attrs: { type: "checkbox" }, dataset: { testid: `plugin-param-${key}` } }) as HTMLInputElement;
    chk.checked = Boolean(value ?? def.default ?? false);
    chk.addEventListener("change", () => onChange(chk.checked));
    row.append(chk);
    return row;
  }

  if (def.type === "number") {
    const input = el("input", {
      attrs: {
        type: "number",
        value: String(typeof value === "number" ? value : def.default ?? 0),
        ...(def.min !== undefined ? { min: String(def.min) } : {}),
        ...(def.max !== undefined ? { max: String(def.max) } : {}),
        ...(def.step !== undefined ? { step: String(def.step) } : {}),
      },
      dataset: { testid: `plugin-param-${key}` },
    }) as HTMLInputElement;
    input.addEventListener("change", () => {
      const parsed = Number(input.value);
      onChange(Number.isFinite(parsed) ? parsed : 0);
    });
    row.append(input);
    return row;
  }

  if (def.type === "color") {
    const input = el("input", {
      attrs: { type: "color", value: typeof value === "string" && /^#[0-9a-fA-F]{6}$/u.test(value) ? value : "#3b82f6" },
      dataset: { testid: `plugin-param-${key}` },
    }) as HTMLInputElement;
    input.addEventListener("change", () => onChange(input.value));
    row.append(input);
    return row;
  }

  const input = el("input", {
    attrs: { type: "text", value: String(value ?? def.default ?? "") },
    dataset: { testid: `plugin-param-${key}` },
  }) as HTMLInputElement;
  input.addEventListener("change", () => onChange(input.value));
  row.append(input);
  return row;
}

export function pluginCommandBody(context: CommandEditContext, cmd: PluginEventCommand): HTMLElement {
  const project = store.getCurrent();
  const plugins = project.plugins ?? [];
  const root = el("div", { dataset: { testid: "plugin-command-form" } });
  root.style.display = "flex";
  root.style.flexDirection = "column";
  root.style.gap = "10px";

  type PluginCommandRecord = typeof cmd;
  let latestCmd: PluginCommandRecord = cmd;
  const readLatest = (): PluginCommandRecord => {
    const cur = context.getCurrentCommand?.();
    return cur && cur.kind === "pluginCommand" ? cur : latestCmd;
  };
  const commit = (next: PluginCommandRecord): void => {
    latestCmd = next;
    context.actions.replaceCommand(context.path, next);
  };

  if (plugins.length === 0) {
    const note = el("p", {
      text: "설치된 플러그인이 없습니다. 데이터베이스 → 「플러그인」 탭에서 플러그인을 추가하거나 아래에 ID를 직접 입력하세요.",
    });
    note.style.opacity = "0.75";
    note.style.margin = "0";
    root.append(note);

    const idRow = el("label");
    idRow.style.display = "grid";
    idRow.style.gridTemplateColumns = "128px minmax(0, 1fr)";
    idRow.style.alignItems = "center";
    idRow.style.gap = "8px";
    idRow.append(el("span", { text: "플러그인 ID" }));
    const idInput = el("input", {
      attrs: { type: "text", value: cmd.pluginId, placeholder: "예: stamina-dash" },
      dataset: { testid: "plugin-cmd-plugin" },
    }) as HTMLInputElement;
    const commitId = (): void => {
      commit({ ...readLatest(), pluginId: idInput.value.trim() });
    };
    idInput.addEventListener("change", commitId);
    idRow.append(idInput);

    const cmdFallbackRow = el("label");
    cmdFallbackRow.style.display = "grid";
    cmdFallbackRow.style.gridTemplateColumns = "128px minmax(0, 1fr)";
    cmdFallbackRow.style.alignItems = "center";
    cmdFallbackRow.style.gap = "8px";
    cmdFallbackRow.append(el("span", { text: "명령 ID" }));
    const cmdInput = el("input", {
      attrs: { type: "text", value: cmd.command, placeholder: "예: refill" },
      dataset: { testid: "plugin-cmd-command" },
    }) as HTMLInputElement;
    const commitCmd = (): void => {
      commit({ ...readLatest(), command: cmdInput.value.trim() });
    };
    cmdInput.addEventListener("change", commitCmd);
    cmdFallbackRow.append(cmdInput);

    root.append(idRow, cmdFallbackRow);
    return root;
  }

  const pluginRow = el("label");
  pluginRow.style.display = "grid";
  pluginRow.style.gridTemplateColumns = "128px minmax(0, 1fr)";
  pluginRow.style.alignItems = "center";
  pluginRow.style.gap = "8px";
  pluginRow.append(el("span", { text: "플러그인" }));

  const pluginSelect = el("select", { dataset: { testid: "plugin-cmd-plugin" } }) as HTMLSelectElement;
  pluginSelect.append(el("option", { text: "(플러그인 선택)", attrs: { value: "" } }));
  for (const p of plugins) {
    const label = `${p.manifest.name}${p.enabled ? "" : " (꺼짐)"} [${p.id}]`;
    const opt = el("option", { text: label, attrs: { value: p.id } }) as HTMLOptionElement;
    if (cmd.pluginId === p.id) opt.selected = true;
    pluginSelect.append(opt);
  }
  pluginSelect.addEventListener("change", () => {
    const chosen = plugins.find((p) => p.id === pluginSelect.value);
    const firstCmd = chosen?.manifest.commands?.[0];
    const nextArgs = firstCmd?.args ? coercePluginParams(firstCmd.args, {}) : undefined;
    context.actions.replaceCommand(context.path, {
      ...cmd,
      pluginId: pluginSelect.value,
      command: firstCmd?.id ?? "",
      ...(nextArgs && Object.keys(nextArgs).length > 0 ? { args: nextArgs } : { args: undefined }),
    });
  });
  pluginRow.append(pluginSelect);
  root.append(pluginRow);

  const selectedPlugin = plugins.find((p) => p.id === cmd.pluginId);
  const commands = selectedPlugin?.manifest.commands ?? [];

  const cmdRow = el("label");
  cmdRow.style.display = "grid";
  cmdRow.style.gridTemplateColumns = "128px minmax(0, 1fr)";
  cmdRow.style.alignItems = "center";
  cmdRow.style.gap = "8px";
  cmdRow.append(el("span", { text: "명령" }));

  const cmdSelect = el("select", { dataset: { testid: "plugin-cmd-command" } }) as HTMLSelectElement;
  cmdSelect.append(el("option", { text: commands.length ? "(명령 선택)" : "(선언된 명령 없음)", attrs: { value: "" } }));
  for (const c of commands) {
    const opt = el("option", { text: `${c.label} (${c.id})`, attrs: { value: c.id } }) as HTMLOptionElement;
    if (cmd.command === c.id) opt.selected = true;
    cmdSelect.append(opt);
  }
  cmdSelect.addEventListener("change", () => {
    const chosen = commands.find((c) => c.id === cmdSelect.value);
    const nextArgs = chosen?.args ? coercePluginParams(chosen.args, {}) : undefined;
    context.actions.replaceCommand(context.path, {
      ...cmd,
      command: cmdSelect.value,
      ...(nextArgs && Object.keys(nextArgs).length > 0 ? { args: nextArgs } : { args: undefined }),
    });
  });
  cmdRow.append(cmdSelect);
  root.append(cmdRow);

  const selectedCmd = commands.find((c) => c.id === cmd.command);
  if (selectedCmd?.description) {
    const desc = el("p", { text: selectedCmd.description });
    desc.style.fontSize = "12px";
    desc.style.opacity = "0.75";
    root.append(desc);
  }

  if (selectedCmd?.args && Object.keys(selectedCmd.args).length > 0) {
    const currentArgs: PluginParamValues = coercePluginParams(selectedCmd.args, cmd.args);
    const argsBox = el("div");
    argsBox.style.display = "flex";
    argsBox.style.flexDirection = "column";
    argsBox.style.gap = "8px";
    argsBox.style.paddingTop = "6px";
    argsBox.style.borderTop = "1px solid var(--border, rgba(128,128,128,0.25))";

    for (const [key, def] of Object.entries(selectedCmd.args)) {
      argsBox.append(
        renderPluginParamControl(project, key, def, currentArgs[key], (nextVal) => {
          const cur = readLatest();
          const mergedArgs = coercePluginParams(selectedCmd.args, cur.args);
          commit({
            ...cur,
            args: { ...mergedArgs, [key]: nextVal },
          });
        }),
      );
    }
    root.append(argsBox);
  }

  return root;
}
