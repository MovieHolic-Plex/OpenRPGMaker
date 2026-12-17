import { isUntouchedDefaultOpening } from "@/project/defaults/defaultOpeningSequence";
import type { Command, Project } from "@/project/types";
import { STORAGE_PREFIX } from "@/util/appStorage";

export type EssentialItemId = "opening" | "title" | "start" | "bgm" | "ending";

export type EssentialItemStatus = "done" | "missing" | "skipped";

export interface ProjectEssentialItem {
  readonly id: EssentialItemId;
  readonly label: string;
  readonly shortMessage: string;
  readonly detail: string;
  readonly status: EssentialItemStatus;
  readonly rawMissing: boolean;
  readonly ctaLabel: string;
  readonly assistantPrompt: string;
}

export interface ProjectEssentialsReport {
  readonly meaningful: boolean;
  readonly items: readonly ProjectEssentialItem[];
  readonly doneCount: number;
  readonly totalCount: number;
  readonly activeMissing: readonly ProjectEssentialItem[];
  readonly skippedItems: readonly ProjectEssentialItem[];
  readonly primaryAlert: ProjectEssentialItem | null;
}

export interface EssentialsAlertPrefs {
  readonly skippedIds: readonly EssentialItemId[];
  readonly collapsed: boolean;
  readonly dismissedForSession: boolean;
}

const STORAGE_KEY_PREFIX = `${STORAGE_PREFIX}essentials-alert:v1:`;
const VALID_IDS: readonly EssentialItemId[] = ["opening", "title", "start", "bgm", "ending"];
const sessionDismissedScopes = new Set<string>();

function commandsContainEnding(commands: readonly Command[] | undefined): boolean {
  if (!commands?.length) return false;
  for (const cmd of commands) {
    if (!cmd || typeof cmd !== "object") continue;
    if (cmd.kind === "ending" || cmd.kind === "triggerEnding") return true;
    const anyCmd = cmd as Record<string, unknown>;
    if (Array.isArray(anyCmd.then) && commandsContainEnding(anyCmd.then as Command[])) return true;
    if (Array.isArray(anyCmd.else) && commandsContainEnding(anyCmd.else as Command[])) return true;
    if (Array.isArray(anyCmd.body) && commandsContainEnding(anyCmd.body as Command[])) return true;
    if (Array.isArray(anyCmd.options)) {
      for (const ch of anyCmd.options as Array<{ branch?: Command[] }>) {
        if (commandsContainEnding(ch?.branch)) return true;
      }
    }
    if (Array.isArray(anyCmd.choices)) {
      for (const ch of anyCmd.choices as Array<{ commands?: Command[] }>) {
        if (commandsContainEnding(ch?.commands)) return true;
      }
    }
  }
  return false;
}

function projectHasEnding(project: Project): boolean {
  if ((project.endings?.length ?? 0) > 0) return true;
  for (const map of Object.values(project.maps)) {
    for (const ev of map.events ?? []) {
      for (const page of ev.pages ?? []) {
        if (commandsContainEnding(page.commands)) return true;
      }
    }
  }
  for (const ce of project.commonEvents ?? []) {
    if (commandsContainEnding(ce.commands)) return true;
  }
  return false;
}

const OPENING_CUTSCENE_KINDS = new Set([
  "text",
  "showText",
  "showChoice",
  "moveRoute",
  "fadeOut",
  "fadeIn",
  "transfer",
  "battleProcessing",
  "controlSwitch",
  "setSwitch",
  "playBgm",
]);

function projectHasInMapOpening(project: Project): boolean {
  const startMap = project.startMapId ? project.maps[project.startMapId] : undefined;
  if (!startMap) return false;
  for (const ev of startMap.events ?? []) {
    for (const page of ev.pages ?? []) {
      if (page.trigger?.kind !== "auto") continue;
      if ((page.commands ?? []).some((cmd) => OPENING_CUTSCENE_KINDS.has(cmd.kind))) {
        return true;
      }
    }
  }
  return false;
}

function projectHasOpening(project: Project): boolean {
  const op = project.system?.opening;
  const isDefaultOpening = Boolean(op && isUntouchedDefaultOpening(op, project.meta?.title?.trim() || "새 프로젝트"));
  if (!isDefaultOpening) {
    if ((op?.scenes?.length ?? 0) > 0) return true;
    if (op?.stage?.mapId) return true;
  }
  if ((project.system?.titleIntro?.scenes?.length ?? 0) > 0) return true;
  if (projectHasInMapOpening(project)) return true;
  return false;
}

function projectHasTitleArt(project: Project): boolean {
  const ts = project.system?.titleScreen;
  if (ts?.backgroundResourceId || ts?.titleGraphic?.resourceId) return true;
  if (project.system?.titleResourceId) return true;
  return false;
}

function projectHasValidStart(project: Project): boolean {
  const map = project.startMapId ? project.maps[project.startMapId] : undefined;
  if (!map) return false;
  const pos = project.startPos;
  if (!pos) return false;
  return pos.x >= 0 && pos.y >= 0 && pos.x < map.width && pos.y < map.height;
}

function projectHasBgm(project: Project): boolean {
  if (project.system?.titleScreen?.musicResourceId) return true;
  const op = project.system?.opening;
  if (op?.musicResourceId && !isUntouchedDefaultOpening(op, project.meta?.title?.trim() || "새 프로젝트")) return true;
  for (const map of Object.values(project.maps)) {
    if (map.bgm?.resourceId) return true;
    if (map.bgmWhileSwitch?.some((s) => Boolean(s.resourceId))) return true;
  }
  return false;
}

function isMeaningfulProject(project: Project): boolean {
  const maps = Object.values(project.maps);
  if (maps.length > 1) return true;
  let totalEvents = 0;
  for (const map of maps) totalEvents += map.events?.length ?? 0;
  if (totalEvents > 0) return true;
  if (projectHasOpening(project) && project.system?.opening?.enabled !== false) return true;
  return false;
}

export function essentialsAlertScopeForProject(project: Project): string {
  const legacyId = (project.meta as { id?: unknown } | undefined)?.id;
  if (typeof legacyId === "string" && legacyId.trim()) return legacyId.trim();
  return project.meta?.title?.trim() || "default";
}

export function loadEssentialsAlertPrefs(scope: string): EssentialsAlertPrefs {
  const dismissedForSession = sessionDismissedScopes.has(scope);
  if (typeof localStorage === "undefined") {
    return { skippedIds: [], collapsed: false, dismissedForSession };
  }
  try {
    const raw = localStorage.getItem(STORAGE_KEY_PREFIX + scope);
    if (!raw) return { skippedIds: [], collapsed: false, dismissedForSession };
    const parsed = JSON.parse(raw) as { skippedIds?: unknown; collapsed?: unknown };
    const skippedIds = Array.isArray(parsed.skippedIds)
      ? parsed.skippedIds.filter((id): id is EssentialItemId => typeof id === "string" && (VALID_IDS as readonly string[]).includes(id))
      : [];
    return {
      skippedIds,
      collapsed: parsed.collapsed === true,
      dismissedForSession,
    };
  } catch {
    return { skippedIds: [], collapsed: false, dismissedForSession };
  }
}

export function saveEssentialsAlertPrefs(scope: string, prefs: EssentialsAlertPrefs): void {
  if (prefs.dismissedForSession) sessionDismissedScopes.add(scope);
  else sessionDismissedScopes.delete(scope);
  if (typeof localStorage === "undefined") return;
  try {
    localStorage.setItem(
      STORAGE_KEY_PREFIX + scope,
      JSON.stringify({ skippedIds: prefs.skippedIds, collapsed: prefs.collapsed }),
    );
  } catch {
    // Ignore storage quota errors in private browsing / sandboxed frames.
  }
}

export function toggleEssentialSkip(scope: string, itemId: EssentialItemId): EssentialsAlertPrefs {
  const cur = loadEssentialsAlertPrefs(scope);
  const exists = cur.skippedIds.includes(itemId);
  const next: EssentialsAlertPrefs = {
    ...cur,
    skippedIds: exists ? cur.skippedIds.filter((id) => id !== itemId) : [...cur.skippedIds, itemId],
  };
  saveEssentialsAlertPrefs(scope, next);
  return next;
}

export function setEssentialsDismissedForSession(scope: string, dismissed: boolean): EssentialsAlertPrefs {
  const cur = loadEssentialsAlertPrefs(scope);
  const next: EssentialsAlertPrefs = { ...cur, dismissedForSession: dismissed };
  saveEssentialsAlertPrefs(scope, next);
  return next;
}

export function evaluateProjectEssentials(
  project: Project,
  skippedIds: readonly EssentialItemId[] = [],
): ProjectEssentialsReport {
  const skipped = new Set<EssentialItemId>(skippedIds);
  const title = project.meta?.title?.trim() || "이 게임";
  const meaningful = isMeaningfulProject(project);

  const specs: Array<{
    id: EssentialItemId;
    label: string;
    shortMessage: string;
    detail: string;
    ok: boolean;
    ctaLabel: string;
    assistantPrompt: string;
  }> = [
    {
      id: "opening",
      label: "오프닝",
      shortMessage: "오프닝이 아직 없어요",
      detail: "새 게임 시작 시 몰입감을 주는 오프닝 시퀀스(또는 인게임 무대)가 비어 있습니다.",
      ok: projectHasOpening(project),
      ctaLabel: "오프닝 만들기",
      assistantPrompt: `opening-sequence-directing 스킬을 참고해서 「${title}」 분위기에 어울리는 오프닝 시퀀스를 설계하고 만들어 줘.`,
    },
    {
      id: "title",
      label: "타이틀 화면",
      shortMessage: "타이틀 배경 아트가 없어요",
      detail: "타이틀 화면 키아트나 로고가 아직 설정되지 않았습니다.",
      ok: projectHasTitleArt(project),
      ctaLabel: "타이틀 꾸미기",
      assistantPrompt: `「${title}」에 어울리는 타이틀 화면 배경 아트를 생성하고 set_title_screen으로 적용해 줘.`,
    },
    {
      id: "start",
      label: "시작 위치",
      shortMessage: "시작 맵·좌표를 확인해 주세요",
      detail: "플레이어가 처음 스폰될 시작 맵이나 좌표가 범위를 벗어났습니다.",
      ok: projectHasValidStart(project),
      ctaLabel: "시작 위치 잡기",
      assistantPrompt: `「${title}」의 시작 맵과 통행 가능한 시작 좌표를 올바르게 설정해 줘.`,
    },
    {
      id: "bgm",
      label: "배경음악",
      shortMessage: "배경음악(BGM)이 비어 있어요",
      detail: "타이틀·오프닝·맵 어디에도 BGM이 지정되지 않아 무음으로 실행됩니다.",
      ok: projectHasBgm(project),
      ctaLabel: "BGM 고르기",
      assistantPrompt: `「${title}」 분위기에 맞는 BGM을 recommend_bgm으로 골라 타이틀과 시작 맵에 적용해 줘.`,
    },
    {
      id: "ending",
      label: "엔딩",
      shortMessage: "엔딩 경로가 아직 없어요",
      detail: "플레이어가 도달할 엔딩 정의나 엔딩 연출 이벤트가 아직 없습니다.",
      ok: projectHasEnding(project),
      ctaLabel: "엔딩 추가",
      assistantPrompt: `「${title}」의 현재 흐름에 맞는 클리어 엔딩 연출과 도달 이벤트를 추가해 줘.`,
    },
  ];

  const items: ProjectEssentialItem[] = specs.map((spec) => {
    const rawMissing = !spec.ok;
    const status: EssentialItemStatus = spec.ok
      ? "done"
      : skipped.has(spec.id)
        ? "skipped"
        : "missing";
    return {
      id: spec.id,
      label: spec.label,
      shortMessage: spec.shortMessage,
      detail: spec.detail,
      status,
      rawMissing,
      ctaLabel: spec.ctaLabel,
      assistantPrompt: spec.assistantPrompt,
    };
  });

  const doneCount = items.filter((item) => item.status === "done").length;
  const activeMissing = items.filter((item) => item.status === "missing");
  const skippedItems = items.filter((item) => item.status === "skipped");

  return {
    meaningful,
    items,
    doneCount,
    totalCount: items.length,
    activeMissing,
    skippedItems,
    primaryAlert: activeMissing[0] ?? null,
  };
}
