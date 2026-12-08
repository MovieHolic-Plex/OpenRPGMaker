// editor/panels/databasePluginsView.ts — Plugin Manager & Phase 4 Editor Extension Hub (Database → 「플러그인」 tab).
// Zero new CSS files needed: uses theme tokens & existing form primitives so CSS ratchets remain untouched.
import { buildProjectPluginRecord, compilePluginAsync } from "@/editor/plugins/compilePlugin";
import {
  dispatchPluginEditorTabAction,
  renderPluginEditorTab,
  runPluginEditorAction,
  runPluginEditorLintSync,
} from "@/editor/plugins/editorPluginHost";
import { recordProjectSnapshot } from "@/editor/mapEditHistory";
import { renderPluginParamControl } from "@/editor/panels/eventEditor/commandBodyPlugin";
import { renderPluginUiNode } from "@/player/plugins/uiRenderer";
import { preloadScriptEngine } from "@/player/script/engine";
import {
  PLUGIN_LIMITS,
  PLUGIN_PERMISSION_META,
  PLUGIN_STARTER_TEMPLATES,
  coercePluginParams,
  diffPluginPermissions,
  type ProjectPlugin,
} from "@/project/plugins";
import { store } from "@/project/store";
import { clearChildren, el } from "@/util/dom";

type DetailView = "params" | "editor" | "code";
type GalleryCategory = "all" | "field" | "battle" | "meta" | "editor";

const CATEGORY_LABELS: Record<GalleryCategory, string> = {
  all: "전체",
  field: "필드·생존",
  battle: "전투",
  meta: "메타·UI",
  editor: "에디터 확장",
};

function formatPluginCapabilityBadge(phases: string): string {
  const normalized = phases.toLowerCase();
  const hasEditor = normalized.includes("4");
  const hasRuntime = normalized.includes("1") || normalized.includes("2");
  if (hasEditor && hasRuntime) return "런타임 · 에디터";
  if (hasEditor) return "에디터 도구";
  return "런타임 · HUD";
}

function cleanMilestoneCopy(text: string): string {
  return text
    .replace(/\bPhase\s*\d+(?:\s*\+\s*\d+)*\s*/gi, "")
    .replace(/\s*\(P\d+\)/gi, "")
    .replace(/\s{2,}/g, " ")
    .trim();
}

let selectedPluginId: string | null = null;
let activeDetailView: DetailView = "params";
let statusBanner: { tone: "ok" | "error" | "info"; text: string } | null = null;
let galleryOpen = true;
let galleryCategory: GalleryCategory = "all";
let projectEpoch = 0;
let epochSubscribed = false;
const draftSourceByPluginId = new Map<string, string>();
const draftRevisionByPluginId = new Map<string, number>();
let runningEditorAction = false;
let pendingFocusTestId: string | null = null;

function bumpDraftRevision(pluginId: string): number {
  const next = (draftRevisionByPluginId.get(pluginId) ?? 0) + 1;
  draftRevisionByPluginId.set(pluginId, next);
  return next;
}

function ensureProjectEpochSubscription(): void {
  if (epochSubscribed) return;
  epochSubscribed = true;
  store.subscribe((_project, change) => {
    if (change?.projectSwitch) {
      projectEpoch += 1;
      draftSourceByPluginId.clear();
      draftRevisionByPluginId.clear();
      statusBanner = null;
      selectedPluginId = null;
    }
  });
}

function styled<T extends HTMLElement>(node: T, rules: Partial<CSSStyleDeclaration>): T {
  Object.assign(node.style, rules);
  return node;
}

function publishSavedTextFiles(
  savedFiles: readonly { readonly name: string; readonly text: string; readonly mime: string }[],
): string | null {
  if (savedFiles.length === 0) return null;
  if (typeof document === "undefined" || typeof Blob === "undefined") return null;
  try {
    for (const file of savedFiles) {
      const blob = new Blob([file.text], { type: file.mime ?? "text/plain;charset=utf-8" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = file.name;
      document.body.append(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    }
    return null;
  } catch (error) {
    return error instanceof Error ? error.message : String(error);
  }
}

function setStatus(tone: "ok" | "error" | "info", text: string, rerender: () => void): void {
  statusBanner = { tone, text };
  rerender();
}

async function installSourceToProject(
  source: string,
  originSource: "local" | "template",
  rerender: () => void,
  draftPluginId?: string,
  expectedEpoch?: number,
  expectedDraftRevision?: number,
): Promise<boolean> {
  ensureProjectEpochSubscription();
  const targetEpoch = expectedEpoch ?? projectEpoch;
  const initialProject = store.getCurrent();
  const res = await compilePluginAsync(source, { project: initialProject });
  if (projectEpoch !== targetEpoch) {
    setStatus("error", "다른 프로젝트로 전환되어 플러그인 설치를 취소했습니다.", rerender);
    return false;
  }
  if (!res.ok || !res.manifest) {
    if (draftPluginId) {
      const currentRevision = draftRevisionByPluginId.get(draftPluginId) ?? 0;
      if (expectedDraftRevision === undefined || currentRevision === expectedDraftRevision) {
        draftSourceByPluginId.set(draftPluginId, source);
      }
    }
    const first = res.diagnostics.find((d) => d.severity === "error");
    setStatus("error", `컴파일 실패: ${first ? `L${first.line}: ${first.message}` : "알 수 없는 오류"}`, rerender);
    return false;
  }
  const currentProject = store.getCurrent();
  if (expectedEpoch === undefined && currentProject !== initialProject) {
    setStatus("error", "다른 프로젝트로 전환되었거나 프로젝트가 변경되어 플러그인 설치를 취소했습니다.", rerender);
    return false;
  }
  const existing = currentProject.plugins ?? [];
  const prev = existing.find((p) => p.id === res.manifest!.id);
  if (!prev && existing.length >= PLUGIN_LIMITS.maxPluginsPerProject) {
    setStatus("error", `프로젝트 플러그인 상한(${PLUGIN_LIMITS.maxPluginsPerProject}개)에 도달했습니다.`, rerender);
    return false;
  }
  if (prev) {
    const diff = diffPluginPermissions(prev.manifest.permissions, res.manifest.permissions);
    if (diff.escalated) {
      const ok = typeof window !== "undefined"
        ? window.confirm(`플러그인 "${res.manifest.name}" 에 새 권한이 추가되었습니다:\n${diff.added.join(", ")}\n\n계속 업데이트할까요?`)
        : true;
      if (!ok) {
        setStatus("info", "권한 상승이 취소되어 업데이트하지 않았습니다.", rerender);
        return false;
      }
    }
  }
  const record = buildProjectPluginRecord(source, res, {
    existing: prev,
    order: prev?.order ?? existing.length,
    origin: { source: originSource, installedAt: new Date().toISOString() },
  });
  store.update(
    (doc) => {
      const list = doc.plugins ?? (doc.plugins = []);
      const idx = list.findIndex((p) => p.id === record.id);
      if (idx >= 0) list[idx] = record;
      else list.push(record);
    },
    { scope: "project", label: `플러그인 설치: ${record.manifest.name}`, origin: "human" },
  );
  if (draftPluginId) {
    const currentRevision = draftRevisionByPluginId.get(draftPluginId) ?? 0;
    if (expectedDraftRevision === undefined || currentRevision === expectedDraftRevision) {
      draftSourceByPluginId.delete(draftPluginId);
    }
  }
  if (record.id !== draftPluginId) {
    if (!draftPluginId || draftSourceByPluginId.get(record.id) === source) {
      draftSourceByPluginId.delete(record.id);
    }
  }
  selectedPluginId = record.id;
  setStatus("ok", `플러그인 "${record.manifest.name}" v${record.manifest.version} 설치 완료`, rerender);
  return true;
}

export function renderPluginsTab(container: HTMLElement, rerender: () => void): void {
  ensureProjectEpochSubscription();
  clearChildren(container);
  const project = store.getCurrent();
  const plugins = [...(project.plugins ?? [])].sort((a, b) => a.order - b.order);

  if (!selectedPluginId || !plugins.some((p) => p.id === selectedPluginId)) {
    selectedPluginId = plugins[0]?.id ?? null;
  }
  const selected = plugins.find((p) => p.id === selectedPluginId) ?? null;

  const root = styled(el("div", { dataset: { testid: "db-plugins-view" } }), {
    display: "flex",
    flexDirection: "column",
    gap: "12px",
    padding: "12px 14px",
  });

  // ── Header toolbar ──────────────────────────────────────────────────────────
  const topBar = styled(el("div"), {
    display: "flex",
    flexWrap: "wrap",
    alignItems: "center",
    justifyContent: "space-between",
    gap: "8px",
  });
  const titleBox = el("div");
  titleBox.append(
    styled(el("h3", { text: "플러그인 매니저 (QuickJS 샌드박스)" }), { margin: "0", fontSize: "15px" }),
    styled(el("div", { text: "런타임 훅 · 이벤트 명령 · 선언형 HUD/메뉴 · 에디터 확장을 안전하게 관리합니다." }), {
      fontSize: "11.5px",
      opacity: "0.75",
    }),
  );

  const actions = styled(el("div"), { display: "flex", flexWrap: "wrap", gap: "6px", alignItems: "center" });

  // 1. Starter templates selector
  const tplSelect = el("select", { dataset: { testid: "plugin-template-select" } }) as HTMLSelectElement;
  tplSelect.append(el("option", { text: "+ 스타터 플러그인 선택…", attrs: { value: "" } }));
  for (const tpl of PLUGIN_STARTER_TEMPLATES) {
    tplSelect.append(el("option", { text: `[${CATEGORY_LABELS[tpl.category]}] ${tpl.title}`, attrs: { value: tpl.id } }));
  }
  tplSelect.addEventListener("change", () => {
    const picked = PLUGIN_STARTER_TEMPLATES.find((t) => t.id === tplSelect.value);
    tplSelect.value = "";
    if (picked) void installSourceToProject(picked.source, "template", rerender);
  });

  // 2. Local .ts file drop/picker
  const fileInput = el("input", { attrs: { type: "file", accept: ".ts,.oprn-plugin.ts,.txt" }, dataset: { testid: "plugin-file-input" } }) as HTMLInputElement;
  fileInput.style.display = "none";
  fileInput.addEventListener("change", async () => {
    const file = fileInput.files?.[0];
    fileInput.value = "";
    if (!file) return;
    const importEpoch = projectEpoch;
    const text = await file.text();
    if (projectEpoch !== importEpoch) {
      setStatus("error", "파일을 읽는 중 다른 프로젝트로 전환되어 가져오기를 취소했습니다.", rerender);
      return;
    }
    await installSourceToProject(text, "local", rerender, undefined, importEpoch);
  });
  const importBtn = styled(el("button", { text: "로컬 .ts 가져오기", attrs: { type: "button" }, dataset: { testid: "plugin-import-btn" } }), {
    padding: "5px 10px",
    borderRadius: "6px",
    cursor: "pointer",
  });
  importBtn.addEventListener("click", () => fileInput.click());

  // 3. Toggle starter template gallery
  const galleryBtn = styled(
    el("button", {
      text: galleryOpen ? `스타터 갤러리 접기 (${PLUGIN_STARTER_TEMPLATES.length})` : `스타터 갤러리 열기 (${PLUGIN_STARTER_TEMPLATES.length})`,
      attrs: { type: "button" },
      dataset: { testid: "plugin-gallery-toggle" },
    }),
    {
      padding: "5px 10px",
      borderRadius: "6px",
      cursor: "pointer",
    },
  );
  galleryBtn.addEventListener("click", () => {
    galleryOpen = !galleryOpen;
    rerender();
  });

  // 4. Open Asset Store (plugin filter)
  const storeBtn = styled(el("button", { text: "스토어에서 찾기", attrs: { type: "button" }, dataset: { testid: "plugin-store-btn" } }), {
    padding: "5px 10px",
    borderRadius: "6px",
    cursor: "pointer",
  });
  storeBtn.addEventListener("click", () => {
    void import("@/editor/assetStore/storeWorkspace").then(({ openAssetStore }) => openAssetStore("browse"));
  });

  actions.append(tplSelect, galleryBtn, fileInput, importBtn, storeBtn);
  topBar.append(titleBox, actions);
  root.append(topBar);

  if (statusBanner) {
    const banner = styled(el("div", { text: statusBanner.text, dataset: { testid: "plugin-status-banner" } }), {
      padding: "7px 10px",
      borderRadius: "6px",
      fontSize: "12px",
      border: `1px solid ${statusBanner.tone === "error" ? "#f87171" : statusBanner.tone === "ok" ? "#34d399" : "#60a5fa"}`,
      background: statusBanner.tone === "error" ? "rgba(239,68,68,0.12)" : statusBanner.tone === "ok" ? "rgba(16,185,129,0.12)" : "rgba(59,130,246,0.12)",
    });
    root.append(banner);
  }

  // ── Starter Template Gallery (10 built-in showcase templates) ──────────────
  if (galleryOpen) {
    const installedIds = new Set(plugins.map((p) => p.id));
    const galleryBox = styled(el("div", { dataset: { testid: "plugin-starter-gallery" } }), {
      border: "1px solid rgba(148,163,184,0.3)",
      borderRadius: "8px",
      padding: "10px 12px",
      display: "flex",
      flexDirection: "column",
      gap: "8px",
      background: "rgba(148,163,184,0.04)",
    });

    const galHeader = styled(el("div"), {
      display: "flex",
      flexWrap: "wrap",
      alignItems: "center",
      justifyContent: "space-between",
      gap: "8px",
    });

    const filterRow = styled(el("div"), { display: "flex", flexWrap: "wrap", alignItems: "center", gap: "4px" });
    filterRow.append(styled(el("span", { text: `스타터 템플릿 (${PLUGIN_STARTER_TEMPLATES.length}종)` }), { fontWeight: "700", fontSize: "12px", marginRight: "6px" }));
    for (const cat of ["all", "field", "battle", "meta", "editor"] as const) {
      const active = galleryCategory === cat;
      const chip = styled(
        el("button", {
          text: CATEGORY_LABELS[cat],
          attrs: { type: "button" },
          dataset: { testid: `plugin-gallery-cat-${cat}` },
        }),
        {
          padding: "2px 8px",
          fontSize: "11px",
          borderRadius: "999px",
          border: `1px solid ${active ? "var(--primary, #60a5fa)" : "rgba(148,163,184,0.35)"}`,
          background: active ? "rgba(59,130,246,0.18)" : "transparent",
          cursor: "pointer",
        },
      );
      chip.addEventListener("click", () => {
        galleryCategory = cat;
        rerender();
      });
      filterRow.append(chip);
    }

    const bundleBtn = styled(
      el("button", {
        text: "추천 5종 한 번에 설치",
        attrs: { type: "button" },
        dataset: { testid: "plugin-install-bundle-btn" },
      }),
      {
        padding: "3px 9px",
        fontSize: "11px",
        borderRadius: "6px",
        cursor: "pointer",
      },
    );
    bundleBtn.addEventListener("click", async () => {
      const packIds = ["stamina-dash", "survival-hunger-torch", "roguelike-relics", "speedrun-timer", "balance-auditor"];
      const bundleEpoch = projectEpoch;
      let added = 0;
      let failed = 0;
      let switched = false;
      for (const id of packIds) {
        if (projectEpoch !== bundleEpoch) {
          switched = true;
          break;
        }
        if ((store.getCurrent().plugins ?? []).some((p) => p.id === id)) continue;
        const tpl = PLUGIN_STARTER_TEMPLATES.find((t) => t.id === id);
        if (tpl) {
          const ok = await installSourceToProject(tpl.source, "template", () => {}, undefined, bundleEpoch);
          if (projectEpoch !== bundleEpoch) {
            switched = true;
            break;
          }
          if (ok) added += 1;
          else failed += 1;
        }
      }
      if (switched) {
        setStatus("error", "프로젝트가 전환되어 추천 플러그인 일괄 설치를 중단했습니다.", rerender);
      } else if (failed > 0) {
        setStatus("error", `추천 플러그인 ${added}종 설치, ${failed}종 실패했습니다.`, rerender);
      } else {
        setStatus("ok", added > 0 ? `추천 스타터 플러그인 ${added}종을 설치했습니다.` : "추천 5종이 이미 모두 설치되어 있습니다.", rerender);
      }
    });

    galHeader.append(filterRow, bundleBtn);
    galleryBox.append(galHeader);

    const grid = styled(el("div"), {
      display: "grid",
      gridTemplateColumns: "repeat(auto-fill, minmax(215px, 1fr))",
      gap: "8px",
    });

    const filtered = galleryCategory === "all"
      ? PLUGIN_STARTER_TEMPLATES
      : PLUGIN_STARTER_TEMPLATES.filter((t) => t.category === galleryCategory);

    for (const tpl of filtered) {
      const isInstalled = installedIds.has(tpl.id);
      const card = styled(el("div", { dataset: { testid: `plugin-starter-card-${tpl.id}` } }), {
        border: `1px solid ${isInstalled ? "rgba(52,211,153,0.45)" : "rgba(148,163,184,0.28)"}`,
        borderRadius: "7px",
        padding: "8px 10px",
        display: "flex",
        flexDirection: "column",
        justifyContent: "space-between",
        gap: "6px",
        background: isInstalled ? "rgba(16,185,129,0.06)" : "transparent",
      });

      const cardTop = el("div");
      const metaRow = styled(el("div"), { display: "flex", justifyContent: "space-between", alignItems: "center", gap: "4px", marginBottom: "3px" });
      metaRow.append(
        styled(el("span", { text: CATEGORY_LABELS[tpl.category] }), {
          fontSize: "11px",
          padding: "1px 6px",
          borderRadius: "999px",
          border: "1px solid rgba(148,163,184,0.35)",
          opacity: "0.85",
        }),
        styled(el("span", { text: formatPluginCapabilityBadge(tpl.phases) }), { fontSize: "11px", opacity: "0.7" }),
      );
      cardTop.append(
        metaRow,
        styled(el("div", { text: tpl.title }), { fontWeight: "700", fontSize: "12px" }),
        styled(el("div", { text: cleanMilestoneCopy(tpl.summary) }), { fontSize: "11px", opacity: "0.78", marginTop: "2px", lineHeight: "1.35" }),
      );

      const installBtn = styled(
        el("button", {
          text: isInstalled ? "설치됨 · 선택" : "+ 1클릭 설치",
          attrs: { type: "button" },
          dataset: { testid: `plugin-starter-install-${tpl.id}` },
        }),
        {
          alignSelf: "flex-start",
          padding: "3px 8px",
          fontSize: "11px",
          borderRadius: "5px",
          cursor: "pointer",
        },
      );
      installBtn.addEventListener("click", () => {
        if (isInstalled) {
          selectedPluginId = tpl.id;
          rerender();
        } else {
          void installSourceToProject(tpl.source, "template", rerender);
        }
      });

      card.append(cardTop, installBtn);
      grid.append(card);
    }

    galleryBox.append(grid);
    root.append(galleryBox);
  }

  // ── Main split: list + detail ───────────────────────────────────────────────
  const split = styled(el("div"), {
    display: "grid",
    gridTemplateColumns: "280px minmax(0, 1fr)",
    gap: "12px",
    alignItems: "start",
  });

  // Left: Plugin list
  const listCol = styled(el("div", { dataset: { testid: "plugin-list" } }), {
    display: "flex",
    flexDirection: "column",
    gap: "6px",
  });

  if (plugins.length === 0) {
    const empty = styled(el("div"), {
      padding: "16px",
      borderRadius: "8px",
      border: "1px dashed rgba(148,163,184,0.4)",
      fontSize: "12px",
      opacity: "0.8",
    });
    empty.textContent = "설치된 플러그인이 없습니다. 상단에서 스타터 템플릿을 추가하거나 .ts 파일을 가져와 보세요.";
    listCol.append(empty);
  } else {
    for (let i = 0; i < plugins.length; i += 1) {
      const p = plugins[i]!;
      const isSelected = p.id === selected?.id;
      const row = styled(el("div", { dataset: { testid: `plugin-row-${p.id}` } }), {
        padding: "9px 10px",
        borderRadius: "8px",
        border: `1px solid ${isSelected ? "var(--primary, #60a5fa)" : "rgba(148,163,184,0.3)"}`,
        background: isSelected ? "rgba(59,130,246,0.10)" : "rgba(148,163,184,0.06)",
        cursor: "pointer",
        display: "flex",
        flexDirection: "column",
        gap: "5px",
      });
      row.addEventListener("click", () => {
        selectedPluginId = p.id;
        rerender();
      });

      const head = styled(el("div"), { display: "flex", alignItems: "center", justifyContent: "space-between", gap: "6px" });
      const left = styled(el("div"), { display: "flex", alignItems: "center", gap: "6px", minWidth: "0" });
      const toggle = el("input", { attrs: { type: "checkbox" }, dataset: { testid: `plugin-toggle-${p.id}` } }) as HTMLInputElement;
      toggle.checked = p.enabled;
      toggle.addEventListener("click", (e) => e.stopPropagation());
      toggle.addEventListener("change", () => {
        store.update(
          (doc) => {
            const target = doc.plugins?.find((item) => item.id === p.id);
            if (target) target.enabled = toggle.checked;
          },
          { scope: "project", label: `플러그인 ${toggle.checked ? "켬" : "끔"}: ${p.manifest.name}`, origin: "human" },
        );
        rerender();
      });
      const selectBtn = styled(
        el("button", {
          text: p.manifest.name,
          attrs: {
            type: "button",
            "aria-pressed": isSelected ? "true" : "false",
          },
          dataset: { testid: `plugin-select-${p.id}` },
        }),
        {
          fontWeight: "700",
          fontSize: "12.5px",
          overflow: "hidden",
          textOverflow: "ellipsis",
          whiteSpace: "nowrap",
          background: "transparent",
          border: "none",
          padding: "2px 4px",
          borderRadius: "4px",
          color: "inherit",
          cursor: "pointer",
          textAlign: "left",
        },
      );
      selectBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        selectedPluginId = p.id;
        pendingFocusTestId = `plugin-select-${p.id}`;
        rerender();
      });
      left.append(toggle, selectBtn);

      const moveBtns = styled(el("div"), { display: "flex", gap: "3px" });
      const makeOrderBtn = (label: string, delta: number, disabled: boolean) => {
        const b = styled(el("button", { text: label, attrs: { type: "button" } }), { padding: "1px 5px", fontSize: "11px", cursor: disabled ? "default" : "pointer" }) as HTMLButtonElement;
        b.disabled = disabled;
        b.addEventListener("click", (e) => {
          e.stopPropagation();
          store.update(
            (doc) => {
              const sorted = [...(doc.plugins ?? [])].sort((a, c) => a.order - c.order);
              const idx = sorted.findIndex((item) => item.id === p.id);
              const swap = idx + delta;
              if (idx < 0 || swap < 0 || swap >= sorted.length) return;
              const tmp = sorted[idx]!;
              sorted[idx] = sorted[swap]!;
              sorted[swap] = tmp;
              sorted.forEach((item, order) => { item.order = order; });
              doc.plugins = sorted;
            },
            { scope: "project", label: `플러그인 순서 변경: ${p.manifest.name}`, origin: "human" },
          );
          rerender();
        });
        return b;
      };
      moveBtns.append(makeOrderBtn("↑", -1, i === 0), makeOrderBtn("↓", 1, i === plugins.length - 1));
      head.append(left, moveBtns);

      const metaLine = styled(el("div", { text: `${p.id} · v${p.manifest.version} · 권한 ${p.manifest.permissions.length}개` }), {
        fontSize: "11px",
        opacity: "0.7",
      });

      row.append(head, metaLine);
      listCol.append(row);
    }
  }

  // Right: Selected plugin inspector
  const detailCol = styled(el("div"), {
    border: "1px solid rgba(148,163,184,0.3)",
    borderRadius: "8px",
    padding: "12px 14px",
    display: "flex",
    flexDirection: "column",
    gap: "10px",
  });

  if (!selected) {
    detailCol.textContent = "왼쪽 목록에서 플러그인을 선택하면 파라미터 설정·에디터 도구·코드를 확인할 수 있습니다.";
  } else {
    renderSelectedPluginDetail(detailCol, selected, rerender);
  }

  split.append(listCol, detailCol);
  root.append(split);
  container.append(root);
  if (pendingFocusTestId) {
    const focusId = pendingFocusTestId;
    pendingFocusTestId = null;
    const focusEl = container.querySelector<HTMLElement>(`[data-testid="${CSS.escape(focusId)}"]`);
    focusEl?.focus({ preventScroll: true });
  }
}

function renderSelectedPluginDetail(host: HTMLElement, plugin: ProjectPlugin, rerender: () => void): void {
  const project = store.getCurrent();

  // Header + Uninstall
  const head = styled(el("div"), { display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: "8px" });
  const titleWrap = el("div");
  titleWrap.append(
    styled(el("div", { text: `${plugin.manifest.name} (v${plugin.manifest.version})` }), { fontWeight: "700", fontSize: "14px" }),
    styled(el("div", { text: plugin.manifest.description ?? "설명 없음" }), { fontSize: "12px", opacity: "0.78", marginTop: "2px" }),
  );
  const removeBtn = styled(el("button", { text: "제거", attrs: { type: "button" }, dataset: { testid: "plugin-remove-btn" } }), {
    padding: "4px 9px",
    borderRadius: "6px",
    border: "1px solid #f87171",
    color: "#f87171",
    background: "transparent",
    cursor: "pointer",
  });
  removeBtn.addEventListener("click", () => {
    store.update(
      (doc) => {
        const rest = (doc.plugins ?? []).filter((p) => p.id !== plugin.id);
        doc.plugins = rest.length > 0 ? rest : undefined;
      },
      { scope: "project", label: `플러그인 제거: ${plugin.manifest.name}`, origin: "human" },
    );
    selectedPluginId = null;
    setStatus("info", `플러그인 "${plugin.manifest.name}" 을(를) 제거했습니다.`, rerender);
  });
  head.append(titleWrap, removeBtn);
  host.append(head);

  // Permission badges
  const permRow = styled(el("div"), { display: "flex", flexWrap: "wrap", gap: "5px" });
  for (const perm of plugin.manifest.permissions) {
    const info = PLUGIN_PERMISSION_META[perm];
    const chip = styled(el("span", { text: `${info.labelKo} (${perm})` }), {
      fontSize: "11px",
      padding: "2px 7px",
      borderRadius: "999px",
      border: `1px solid ${info.risk === "high" ? "#f87171" : info.risk === "medium" ? "#fbbf24" : "rgba(148,163,184,0.45)"}`,
    });
    permRow.append(chip);
  }
  host.append(permRow);

  // Sub-tab bar
  const subBar = styled(el("div"), { display: "flex", gap: "6px", borderBottom: "1px solid rgba(148,163,184,0.28)", paddingBottom: "8px" });
  const subTabs: Array<{ id: DetailView; label: string }> = [
    { id: "params", label: "파라미터 · 정보" },
    { id: "editor", label: "에디터 도구" },
    { id: "code", label: "TypeScript 코드" },
  ];
  for (const tab of subTabs) {
    const btn = styled(el("button", { text: tab.label, attrs: { type: "button" }, dataset: { testid: `plugin-subtab-${tab.id}` } }), {
      padding: "4px 10px",
      borderRadius: "6px",
      fontSize: "12px",
      fontWeight: activeDetailView === tab.id ? "700" : "400",
      border: `1px solid ${activeDetailView === tab.id ? "var(--primary, #60a5fa)" : "rgba(148,163,184,0.3)"}`,
      background: activeDetailView === tab.id ? "rgba(59,130,246,0.16)" : "transparent",
      cursor: "pointer",
    });
    btn.addEventListener("click", () => {
      activeDetailView = tab.id;
      rerender();
    });
    subBar.append(btn);
  }
  host.append(subBar);

  if (activeDetailView === "params") {
    const schema = plugin.manifest.params;
    if (!schema || Object.keys(schema).length === 0) {
      host.append(styled(el("p", { text: "선언된 파라미터가 없습니다." }), { fontSize: "12px", opacity: "0.75" }));
    } else {
      const current = coercePluginParams(schema, plugin.params);
      const form = styled(el("div"), { display: "flex", flexDirection: "column", gap: "8px" });
      for (const [key, def] of Object.entries(schema)) {
        form.append(
          renderPluginParamControl(project, key, def, current[key], (nextVal) => {
            store.update(
              (doc) => {
                const target = doc.plugins?.find((p) => p.id === plugin.id);
                if (target) target.params = { ...current, [key]: nextVal };
              },
              { scope: "project", label: `플러그인 설정: ${plugin.manifest.name}.${key}`, origin: "human" },
            );
            rerender();
          }),
        );
      }
      host.append(form);
    }

    const caps = styled(el("div"), {
      display: "flex",
      flexWrap: "wrap",
      gap: "8px",
      fontSize: "11px",
      opacity: "0.8",
      paddingTop: "8px",
      borderTop: "1px solid rgba(148,163,184,0.22)",
    });
    caps.append(
      el("span", { text: `훅: ${(plugin.manifest.hooks ?? []).join(", ") || "없음"}` }),
      el("span", { text: `· 명령: ${(plugin.manifest.commands ?? []).map((c) => c.label).join(", ") || "없음"}` }),
    );
    host.append(caps);
    return;
  }

  if (activeDetailView === "editor") {
    const ed = plugin.manifest.editor;
    if (!ed) {
      host.append(styled(el("p", { text: "이 플러그인은 에디터 확장(액션·커스텀 탭·린트)을 선언하지 않았습니다." }), { fontSize: "12px", opacity: "0.75" }));
      return;
    }
    if (!plugin.enabled) {
      host.append(styled(el("p", { text: "이 플러그인이 비활성화되어 있어 에디터 확장을 실행할 수 없습니다. 왼쪽 목록에서 체크해 활성화해 주세요." }), { fontSize: "12px", opacity: "0.8" }));
      return;
    }

    // Actions
    if (ed.actions?.length) {
      const actBox = styled(el("div"), { display: "flex", flexDirection: "column", gap: "6px" });
      actBox.append(styled(el("div", { text: "에디터 액션 (단일 Ctrl+Z 트랜잭션)" }), { fontWeight: "700", fontSize: "12px" }));
      const btnRow = styled(el("div"), { display: "flex", flexWrap: "wrap", gap: "6px" });
      for (const action of ed.actions) {
        const btn = styled(el("button", { text: `▶ ${action.label}`, attrs: { type: "button", title: action.description ?? "" }, dataset: { testid: `plugin-editor-action-${action.id}` } }), {
          padding: "5px 10px",
          borderRadius: "6px",
          cursor: "pointer",
        });
        btn.addEventListener("click", async () => {
          if (runningEditorAction) return;
          runningEditorAction = true;
          try {
            const snapshotBefore = store.getCurrent();
            const res = await runPluginEditorAction(snapshotBefore, plugin, action.id, {});
            if (!res.ok) {
              setStatus("error", `액션 실패: ${res.error}`, rerender);
              return;
            }
            if (store.getCurrent() !== snapshotBefore) {
              setStatus("error", "실행 중 프로젝트가 변경되어 액션 결과를 반영하지 않았습니다. 다시 실행해 주세요.", rerender);
              return;
            }
            if (res.changed && res.nextProject) {
              const label = `플러그인 액션: ${plugin.manifest.name} · ${action.label}`;
              recordProjectSnapshot(label);
              store.update(
                (doc) => {
                  Object.assign(doc, res.nextProject);
                },
                { scope: "project", label, origin: "human" },
              );
            }
            const downloadErr = publishSavedTextFiles(res.savedFiles);
            if (downloadErr) {
              setStatus("error", `${res.summary ?? `${action.label} 반영 완료`} (파일 저장 실패: ${downloadErr})`, rerender);
              return;
            }
            setStatus("ok", res.summary ?? `${action.label} 실행 완료`, rerender);
          } finally {
            runningEditorAction = false;
          }
        });
        btnRow.append(btn);
      }
      actBox.append(btnRow);
      host.append(actBox);
    }

    // Custom Tabs (Declarative UI DSL)
    if (ed.tabs?.length) {
      for (const tab of ed.tabs) {
        const tabCard = styled(el("div", { dataset: { testid: `plugin-editor-tab-${tab.id}` } }), {
          padding: "10px 12px",
          borderRadius: "8px",
          border: "1px solid rgba(148,163,184,0.28)",
          display: "flex",
          flexDirection: "column",
          gap: "8px",
        });
        tabCard.append(styled(el("div", { text: `커스텀 DB 탭 · ${tab.label}` }), { fontWeight: "700", fontSize: "12px" }));
        const tabBody = el("div", { text: "불러오는 중…" });
        tabCard.append(tabBody);
        host.append(tabCard);

        const refreshTab = async (): Promise<void> => {
          const res = await renderPluginEditorTab(store.getCurrent(), plugin, tab.id);
          clearChildren(tabBody);
          if (!res.ok) {
            tabBody.textContent = `렌더 오류: ${res.error}`;
            return;
          }
          if (!res.node) {
            tabBody.textContent = "표시할 내용이 없습니다.";
            return;
          }
          tabBody.append(
            renderPluginUiNode(res.node, {
              provenanceLabel: plugin.manifest.name,
              surface: "editor",
              resolveResourceUrl: (id) => store.getCurrent().assets.uploaded[id]?.dataUrl,
              onAction: async (actionId, payload) => {
                const snapshotBefore = store.getCurrent();
                const actRes = await dispatchPluginEditorTabAction(snapshotBefore, plugin, tab.id, actionId, payload);
                if (!actRes.ok) {
                  setStatus("error", `탭 액션 실패: ${actRes.error}`, rerender);
                  return;
                }
                if (store.getCurrent() !== snapshotBefore) {
                  setStatus("error", "실행 중 프로젝트가 변경되어 탭 액션을 반영하지 않았습니다.", rerender);
                  return;
                }
                if (actRes.changed && actRes.nextProject) {
                  const label = `플러그인 탭: ${plugin.manifest.name}`;
                  recordProjectSnapshot(label);
                  store.update(
                    (doc) => {
                      Object.assign(doc, actRes.nextProject);
                    },
                    { scope: "project", label, origin: "human" },
                  );
                }
                const downloadErr = publishSavedTextFiles(actRes.savedFiles);
                if (downloadErr) {
                  setStatus("error", `탭 액션 반영 후 파일 저장 실패: ${downloadErr}`, rerender);
                }
                await refreshTab();
              },
            }),
          );
        };
        void refreshTab();
      }
    }

    // Lint runner
    if (ed.hasLint) {
      const lintWrap = styled(el("div"), { display: "flex", flexDirection: "column", gap: "6px" });
      const lintBtn = styled(el("button", { text: "플러그인 프로젝트 린트 실행", attrs: { type: "button" }, dataset: { testid: "plugin-lint-btn" } }), {
        alignSelf: "flex-start",
        padding: "5px 10px",
        borderRadius: "6px",
        cursor: "pointer",
      });
      const lintOut = styled(el("div"), { fontSize: "11.5px" });
      lintBtn.addEventListener("click", async () => {
        clearChildren(lintOut);
        try {
          await preloadScriptEngine();
        } catch (error) {
          lintOut.textContent = `린트 엔진 로드 실패: ${error instanceof Error ? error.message : String(error)}`;
          return;
        }
        const issues = runPluginEditorLintSync(store.getCurrent()).filter((item) => item.pluginId === plugin.id);
        if (issues.length === 0) {
          lintOut.textContent = "경고 0건 — 이상 없음";
        } else {
          for (const issue of issues) {
            lintOut.append(el("div", { text: `[${issue.severity}] ${issue.message}` }));
          }
        }
      });
      lintWrap.append(lintBtn, lintOut);
      host.append(lintWrap);
    }
    return;
  }

  // Code editor sub-tab
  const textarea = styled(el("textarea", { dataset: { testid: "plugin-source-editor" } }) as HTMLTextAreaElement, {
    width: "100%",
    minHeight: "280px",
    fontFamily: "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace",
    fontSize: "11.5px",
    padding: "8px 10px",
    borderRadius: "6px",
    border: "1px solid rgba(148,163,184,0.35)",
    background: "#0f172a",
    color: "#e2e8f0",
  });
  textarea.value = draftSourceByPluginId.get(plugin.id) ?? plugin.source;
  textarea.addEventListener("input", () => {
    bumpDraftRevision(plugin.id);
    if (textarea.value === plugin.source) draftSourceByPluginId.delete(plugin.id);
    else draftSourceByPluginId.set(plugin.id, textarea.value);
  });

  const codeBtnRow = styled(el("div"), { display: "flex", gap: "8px", alignItems: "center" });
  const saveCodeBtn = styled(el("button", { text: "TypeScript 컴파일 & 저장", attrs: { type: "button" }, dataset: { testid: "plugin-compile-save-btn" } }), {
    padding: "5px 12px",
    borderRadius: "6px",
    cursor: "pointer",
  });
  saveCodeBtn.addEventListener("click", () => {
    const capturedRevision = draftRevisionByPluginId.get(plugin.id) ?? 0;
    void installSourceToProject(
      textarea.value,
      plugin.origin?.source === "template" ? "template" : "local",
      rerender,
      plugin.id,
      undefined,
      capturedRevision,
    );
  });

  const discardBtn = styled(el("button", { text: "변경 취소", attrs: { type: "button" }, dataset: { testid: "plugin-discard-draft-btn" } }), {
    padding: "5px 10px",
    borderRadius: "6px",
    cursor: "pointer",
  });
  discardBtn.addEventListener("click", () => {
    bumpDraftRevision(plugin.id);
    draftSourceByPluginId.delete(plugin.id);
    textarea.value = plugin.source;
    setStatus("info", "저장되지 않은 소스 초안을 되돌렸습니다.", rerender);
  });

  codeBtnRow.append(saveCodeBtn, discardBtn);
  host.append(textarea, codeBtnRow);
}
