// editor/panels/aiQuotaChip.ts
// 조수 레일의 한도 칩 — 지금 쓰는 AI 연결과 남은 한도(읽을 수 있을 때) 또는 「알 수 없음」.
//
// 왜 (2026-11-10 ai-quota-aware): 톱바 연결 칩은 #4206 개편 뒤 화면에서 빠져, 조수가 한도로 멈춰도 연결 상태를
// 볼 자리가 없었다. 연결 상태 계산(aiConnectionStatus)은 그대로 쓰고, 조수 레일에 짧은 칩 하나로 다시 보인다.
// 남은 한도는 동반 서비스 `GET /auth/usage` 가 제공자 공식 사용량 조회로 읽은 값이며, 못 읽으면 숫자를 지어내지 않는다.
import { companionAuthUrl } from "@/ai/chatgptOAuthClient";
import { fetchCompanion } from "@/ai/companionConnection";
import { AI_CONFIG_CHANGED_EVENT, AI_TRANSPORT_HEALTH_EVENT, loadAiConfig } from "@/ai/llmClient";
import { modelDisplayName } from "@/ai/modelDisplayName";
import { activeModelId } from "@/ai/quickModelSwitch";
import { modelForRole } from "@/ai/modelRoles";
import { autoPickNote } from "@/ai/autoProviderPick";
import { getOhMyPiProvider } from "@/ai/ohMyPiProviders";
import { AI_AUTO_PICK_EVENT, lastAutoPick } from "@/editor/panels/aiAutoProvider";

const providerLabel = (id: string): string => getOhMyPiProvider(id)?.label ?? id;
const clockTime = (ms: number): string => {
  const at = new Date(ms);
  return `${String(at.getHours()).padStart(2, "0")}:${String(at.getMinutes()).padStart(2, "0")}`;
};

const EFFORT_LABELS: Readonly<Record<string, string>> = { low: "낮음", medium: "보통", high: "높음", xhigh: "매우 높음", max: "최대" };
import { parseOhMyPiProvider } from "@/ai/ohMyPiProviders";
import { usageChipSuffix, usageDetail, type ProviderUsageSnapshot } from "@/ai/providerQuota";
import { AI_CONNECTION_STATUS_CHANGED_EVENT, getAiConnectionStatus } from "@/editor/panels/aiConnectionStatus";
import { el } from "@/util/dom";

const USAGE_REFRESH_MS = 60_000;

export async function fetchProviderUsage(providerId: string): Promise<ProviderUsageSnapshot | null> {
  try {
    const response = await fetchCompanion(companionAuthUrl("/auth/usage", providerId));
    if (!response.ok) return null;
    const body = await response.json() as ProviderUsageSnapshot;
    return body && typeof body.readable === "boolean" ? body : null;
  } catch {
    return null;
  }
}

export function renderAiQuotaChip(openSettings: () => void): { readonly element: HTMLElement; readonly dispose: () => void } {
  const name = el("span", { class: "ai-quota-chip-name", dataset: { part: "provider" } });
  const modelName = el("span", { class: "ai-quota-chip-name", dataset: { part: "model" } });
  const value = el("span", { class: "ai-quota-chip-value" });
  const label = el("span", { class: "ai-quota-chip-label", dataset: { testid: "ai-quota-chip-label" }, children: [name, modelName, value] });
  const button = el("button", {
    class: "ai-quota-chip",
    attrs: { type: "button" },
    dataset: { testid: "ai-quota-chip" },
    children: [el("span", { class: "ai-quota-chip-dot", attrs: { "aria-hidden": "true" } }), label],
    on: { click: () => openSettings() },
  }) as HTMLButtonElement;
  let usage: ProviderUsageSnapshot | null = null;
  let usageFor = "";
  let fetchedAt = 0;
  let inflight = false;
  let lastModelKey = "\u0000";

  const paint = (): void => {
    const status = getAiConnectionStatus();
    const kind = status.limited ? "limited" : status.kind;
    if (button.dataset.kind !== kind) button.dataset.kind = kind;
    const current = usage && usageFor === status.providerId ? usage : null;
    // 자동 선택이 한도 때문에 다른 길을 골랐거나(「Claude 한도 · 자동 전환」) 지금 길이 한도면(「한도 초과 · 15:02 풀림」) 그 말이 먼저다.
    const pick = lastAutoPick();
    const note = pick?.providerId === status.providerId ? autoPickNote(pick, providerLabel, clockTime) : undefined;
    const tail = note ?? (status.limited ? "사용 한도 초과" : status.kind === "ready" ? usageChipSuffix(current) : status.label.replace(status.providerLabel, "").trim());
    // 지금 쓰는 모델도 머리줄에서 바로 보인다. 연결이 안 됐을 땐 모델이 뜻이 없으니 제공자만 둔다.
    const config = loadAiConfig();
    const model = status.kind === "ready" || status.limited ? activeModelId(config).trim() : "";
    // 강도도 붙인다 — 같은 모델이라도 강도에 따라 속도·품질이 다르고, 조수 기본은 「Sonnet 5.5 · 높음」이다.
    const effort = model ? EFFORT_LABELS[modelForRole(config, "deep").thinkingLevel ?? ""] : undefined;
    const modelLabel = model ? `${modelDisplayName(model)}${effort ? ` · ${effort}` : ""}` : "";
    // 화면 글자는 이름과 강도를 다른 노드에 둔다 — 번역 계층이 강도(「높음」)를 따로 옮길 수 있게.
    if (name.textContent !== status.providerLabel) name.textContent = status.providerLabel;
    name.classList.toggle("has-model-name", Boolean(model));
    const modelKey = `${model}\u0000${effort ?? ""}`;
    if (modelKey !== lastModelKey) {
      lastModelKey = modelKey;
      modelName.replaceChildren(...(model ? [el("span", { text: modelDisplayName(model) }), ...(effort ? [el("span", { text: " · " }), el("span", { text: effort })] : [])] : []));
    }
    if (value.textContent !== tail) value.textContent = tail;
    const detail = status.kind === "ready" || status.limited ? usageDetail(current) : status.title;
    const nextTitle = `${status.limited ? status.title : status.providerLabel}${modelLabel ? ` · ${modelLabel}` : ""} — ${detail} — 누르면 AI 설정에서 다른 연결을 고를 수 있어요.`;
    if (button.title !== nextTitle) button.title = nextTitle;
    const nextAria = `${status.providerLabel}${modelLabel ? ` · ${modelLabel}` : ""} · ${tail} — AI 설정 열기`;
    if (button.getAttribute("aria-label") !== nextAria) button.setAttribute("aria-label", nextAria);
  };

  const refreshUsage = (force: boolean): void => {
    const providerId = parseOhMyPiProvider(loadAiConfig().providerId);
    const status = getAiConnectionStatus();
    const hidden = typeof document !== "undefined" && document.visibilityState === "hidden";
    if (status.kind !== "ready" || inflight || (!force && hidden)) { paint(); return; }
    if (!force && usageFor === providerId && Date.now() - fetchedAt < USAGE_REFRESH_MS) { paint(); return; }
    inflight = true;
    void fetchProviderUsage(providerId).then((snapshot) => {
      usage = snapshot;
      usageFor = providerId;
      fetchedAt = Date.now();
    }).finally(() => { inflight = false; paint(); });
  };

  const win = typeof window === "undefined" ? undefined : window;
  const onStatus = (): void => refreshUsage(false);
  const onConfig = (): void => refreshUsage(true);
  win?.addEventListener?.(AI_CONNECTION_STATUS_CHANGED_EVENT, onStatus);
  win?.addEventListener?.(AI_TRANSPORT_HEALTH_EVENT, onConfig);
  win?.addEventListener?.(AI_CONFIG_CHANGED_EVENT, onConfig);
  win?.addEventListener?.(AI_AUTO_PICK_EVENT, paint);
  const timer = win ? win.setInterval(() => refreshUsage(false), USAGE_REFRESH_MS) : undefined;
  paint();
  refreshUsage(true);
  return {
    element: button,
    dispose: () => {
      win?.removeEventListener?.(AI_CONNECTION_STATUS_CHANGED_EVENT, onStatus);
      win?.removeEventListener?.(AI_TRANSPORT_HEALTH_EVENT, onConfig);
      win?.removeEventListener?.(AI_CONFIG_CHANGED_EVENT, onConfig);
      win?.removeEventListener?.(AI_AUTO_PICK_EVENT, paint);
      if (timer !== undefined) win?.clearInterval(timer);
    },
  };
}
