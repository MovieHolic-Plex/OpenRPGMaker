// 자료집 개요의 「플레이어의 첫 10초」 스토리보드·시작 파티·점검 헬퍼 (읽기 전용).
//
// 숫자 카운터 대신 게임을 켰을 때 처음 10초 동안 플레이어가 마주하는 장면 순서대로
//   0초 타이틀 화면 → 3초 오프닝 → 6초 첫 맵(실제 타일 썸네일 + 시작 핀 + 자동 이벤트) → 10초 시작 파티
// 와 첫 대사 원문, 타이틀/첫 맵 BGM 1클릭 미리듣기를 보여 준다.
// 쓰기 경로는 전혀 없다. 저자가 쓴 글은 data-i18n-skip 에 담아 DOM 번역을 막는다.
import { resolveAssetResourceUrl } from "@/assets/generatedAssetResourceResolver";
import { editorState } from "@/editor/editorState";
import { focusEditorRegion } from "@/editor/editorReferenceNavigation";
import type { DatabaseTab } from "@/editor/panels/database";
import { audioPlayback, audioRowParts } from "@/editor/panels/audioResourcePresentation";
import { AudioPreviewSession } from "@/editor/panels/audioPreviewSession";
import { registerDatabasePreview } from "@/editor/panels/databasePreviewLifecycle";
import { recordListThumbnail } from "@/editor/panels/databaseRecordThumbnails";
import { audioName } from "@/editor/panels/eventEditor/commandSummary";
import { createMapThumbnail } from "@/editor/panels/mapThumbnail";
import { resolveGameOverSettings } from "@/project/cinematicSettings";
import { defaultTitleScreenSettings } from "@/project/defaults/defaultDatabase";
import { pageAtStart } from "@/project/eventPageNow";
import { resolveMapBgm } from "@/project/mapMusic";
import type { Command, GameEvent, GameMap, MapId, Project } from "@/project/types";
import { el } from "@/util/dom";

export type OverviewNavActions = {
  readonly jumpToTab: (tab: DatabaseTab) => void;
  readonly jumpToSystemSection: (slug: "title" | "party" | "display" | "sound") => void;
};

export type FirstSpokenLine = {
  readonly source: string;
  readonly speaker: string | null;
  readonly text: string;
  readonly mapId?: MapId;
  readonly eventId?: string;
};

const START_PARTY_MAX = 4;
const CONNECTED_MAPS_MAX = 3;
const RESIDENT_CHIPS_MAX = 6;
const LINE_CHAR_LIMIT = 110;

function authored(tag: "span" | "strong" | "p" | "blockquote", text: string, className?: string): HTMLElement {
  return el(tag, { ...(className ? { class: className } : {}), attrs: { "data-i18n-skip": "" }, text });
}

function closeModalAndFocusMap(mapId: MapId, x: number, y: number, eventId?: string): void {
  void import("./databaseModal").then(({ requestDatabaseModalClose }) => requestDatabaseModalClose("x"));
  focusEditorRegion({ mapId, x, y, w: 1, h: 1 }, { highlight: true });
  if (eventId) {
    const map = mapId;
    editorState.set({ tool: "event", layer: "event", selectedEventId: eventId });
    void map;
  }
}

/** 타이틀·첫 맵의 BGM 1클릭 미리듣기 알약. 클릭 전에는 `<audio>`를 만들지 않아 첫 렌더 비용이 0이다. */
function bgmPreviewPill(
  resourceId: string | undefined,
  project: Project,
  emptyLabel: string,
  testid: string,
): HTMLElement {
  if (!resourceId) {
    return el("span", {
      class: "db-overview-bgm-empty",
      dataset: { testid },
      text: emptyLabel,
    });
  }
  const rawName = audioName(resourceId);
  const { title } = audioRowParts(rawName);
  const label = title || rawName;
  const playback = audioPlayback(resourceId, project);
  if (!playback.playable || !playback.url) {
    return el("span", {
      class: "db-overview-bgm-static",
      dataset: { testid },
      attrs: { title: rawName },
      children: [el("span", { class: "db-overview-bgm-icon", attrs: { "aria-hidden": "true" }, text: "♪" }), authored("span", label)],
    });
  }

  const audioHost = el("div", { attrs: { hidden: "" } });
  let session: AudioPreviewSession | null = null;
  let unsubscribe: (() => void) | null = null;
  let isPlaying = false;

  const icon = el("span", { class: "db-overview-bgm-icon", attrs: { "aria-hidden": "true" }, text: "▶" });
  const button = el("button", {
    class: "db-overview-bgm-btn",
    attrs: { type: "button", title: `${rawName} 미리듣기`, "aria-pressed": "false" },
    dataset: { testid },
    children: [icon, authored("span", label, "db-overview-bgm-title"), audioHost],
  });

  const sync = (playing: boolean): void => {
    isPlaying = playing;
    button.classList.toggle("is-playing", playing);
    button.setAttribute("aria-pressed", String(playing));
    icon.textContent = playing ? "■" : "▶";
  };

  button.addEventListener("click", (event) => {
    event.stopPropagation();
    if (!session) {
      session = new AudioPreviewSession(audioHost);
      unsubscribe = session.subscribe((state) => {
        sync(state.phase === "playing" || (state.phase === "loading" && state.requested));
      });
      registerDatabasePreview(button, {
        suspend: () => { session?.stop(); sync(false); },
        resume: () => undefined,
        dispose: () => { unsubscribe?.(); session?.dispose(); session = null; },
      });
      session.select(playback.url, "", true, resourceId);
    }
    if (isPlaying) session.stop();
    else void session.play();
  });

  return button;
}

/** 오프닝 첫 자막 또는 시작 맵 자동/초기 이벤트에서 플레이어가 처음 읽는 대사 한 줄을 뽑는다. */
export function extractFirstSpokenLine(project: Project): FirstSpokenLine | null {
  const opening = project.system.opening;
  if (opening?.enabled) {
    for (const scene of opening.scenes) {
      const narration = scene.narration?.trim();
      if (narration) {
        return { source: "오프닝 첫 자막", speaker: null, text: trimLine(narration) };
      }
    }
  }
  const startMap = project.maps[project.startMapId];
  if (!startMap) return null;

  const autoEvents = startMap.events.filter((ev) => {
    const trigger = startPageTrigger(project, ev);
    return trigger === "auto" || trigger === "parallel";
  });
  const otherEvents = startMap.events.filter((ev) => !autoEvents.includes(ev));

  for (const group of [
    { events: autoEvents, source: "시작 맵 자동 실행" },
    { events: otherEvents, source: "시작 맵 인물 대사" },
  ]) {
    for (const ev of group.events) {
      const found = findFirstMessageInCommands(pageAtStart(project, ev)?.commands ?? []);
      if (found) {
        return {
          source: group.source,
          speaker: found.speaker || ev.name || null,
          text: trimLine(found.text),
          mapId: startMap.id,
          eventId: ev.id,
        };
      }
    }
  }
  return null;
}

function startPageTrigger(project: Project, ev: GameEvent): string | undefined {
  return pageAtStart(project, ev)?.trigger?.kind;
}

function findFirstMessageInCommands(commands: readonly Command[]): { readonly speaker?: string; readonly text: string } | null {
  for (const raw of commands) {
    const cmd = raw as Record<string, unknown>;
    if (cmd.kind === "showMessage") {
      const text = typeof cmd.text === "string"
        ? cmd.text.trim()
        : Array.isArray(cmd.lines)
          ? cmd.lines.filter((line): line is string => typeof line === "string").join(" ").trim()
          : "";
      if (text) {
        const speaker = typeof cmd.speaker === "string" && cmd.speaker.trim() ? cmd.speaker.trim() : undefined;
        return { speaker, text };
      }
    }
    for (const key of ["then", "else", "thenCommands", "elseCommands", "commands", "body"]) {
      const nested = cmd[key];
      if (Array.isArray(nested)) {
        const found = findFirstMessageInCommands(nested as Command[]);
        if (found) return found;
      }
    }
  }
  return null;
}

function trimLine(raw: string): string {
  const single = raw.replace(/\s+/g, " ").trim();
  return single.length > LINE_CHAR_LIMIT ? `${single.slice(0, LINE_CHAR_LIMIT - 1)}…` : single;
}

/** 시작 맵에서 직접 이어지는 인접 맵(최대 3개). */
function startMapNeighbors(project: Project, startMap: GameMap | undefined): readonly { readonly id: MapId; readonly name: string }[] {
  if (!startMap) return [];
  const seen = new Set<string>([startMap.id]);
  const out: { readonly id: MapId; readonly name: string }[] = [];
  const push = (mapId: MapId | undefined): void => {
    if (!mapId || seen.has(mapId) || out.length >= CONNECTED_MAPS_MAX) return;
    const target = project.maps[mapId];
    if (!target) return;
    seen.add(mapId);
    out.push({ id: target.id, name: target.name || target.id });
  };

  for (const conn of project.mapConnections ?? []) {
    if (conn.from.mapId === startMap.id) push(conn.to.mapId);
    else if (conn.to.mapId === startMap.id) push(conn.from.mapId);
  }
  const scanTransfers = (commands: readonly unknown[]): void => {
    for (const item of commands) {
      if (!item || typeof item !== "object") continue;
      const rec = item as Record<string, unknown>;
      if (rec.kind === "transfer" && typeof rec.mapId === "string") push(rec.mapId as MapId);
      for (const key of ["then", "else", "thenCommands", "elseCommands", "commands", "body"]) {
        if (Array.isArray(rec[key])) scanTransfers(rec[key] as unknown[]);
      }
    }
  };
  for (const ev of startMap.events) {
    for (const page of ev.pages ?? []) scanTransfers(page.commands ?? []);
  }
  return out;
}

function startMapAutoEvent(project: Project, startMap: GameMap | undefined): GameEvent | undefined {
  if (!startMap) return undefined;
  return startMap.events.find((ev) => startPageTrigger(project, ev) === "auto");
}

/** 0초 타이틀 · 3초 오프닝 · 6초 첫 맵 3단 스토리보드 + 첫 대사 원문 바. */
export function renderFirst10Storyboard(project: Project, nav: OverviewNavActions): HTMLElement {
  const section = el("section", {
    class: "db-overview-first10",
    dataset: { testid: "db-overview-first10" },
    attrs: { "aria-label": "플레이어의 첫 10초" },
  });

  section.append(
    el("div", {
      class: "db-overview-block-head",
      children: [
        el("h3", { class: "db-overview-block-title", text: "플레이어의 첫 10초" }),
        el("span", { class: "db-overview-block-hint", text: "게임을 켜면 차례대로 보이는 장면입니다. 카드를 누르면 바로 편집합니다." }),
      ],
    }),
  );

  const grid = el("div", {
    class: "db-overview-ten-grid",
    children: [
      renderTitleStageCard(project, nav),
      renderOpeningStageCard(project, nav),
      renderStartMapStageCard(project),
    ],
  });
  section.append(grid);

  const firstLine = extractFirstSpokenLine(project);
  section.append(renderFirstLineBar(firstLine, project, nav));
  return section;
}

function renderTitleStageCard(project: Project, nav: OverviewNavActions): HTMLElement {
  const titleScreen = project.system.titleScreen ?? defaultTitleScreenSettings();
  const bgResourceId = titleScreen.backgroundResourceId ?? project.system.titleResourceId;
  const bgUrl = resolveAssetResourceUrl(bgResourceId, { project });
  const titleText = titleScreen.title?.trim();
  const metaTitle = project.meta.title?.trim();
  const gameTitle = (titleText && titleText !== "새 프로젝트" ? titleText : metaTitle || titleText || "새 프로젝트").trim();
  const menuVisibility = titleScreen.menuVisibility;
  const visibleLabels: string[] = [];
  if (menuVisibility?.newGame !== false) visibleLabels.push(titleScreen.menuLabels?.newGame?.trim() || "새 게임");
  if (menuVisibility?.continueGame !== false) visibleLabels.push(titleScreen.menuLabels?.continueGame?.trim() || "불러오기");
  const menuChildren: HTMLElement[] = [];
  visibleLabels.forEach((label, index) => {
    if (index > 0) menuChildren.push(el("span", { text: " · " }));
    menuChildren.push(authored("span", label));
  });

  const thumb = el("div", {
    class: `db-overview-stage-thumb${bgUrl ? "" : " is-empty"}`,
    children: [
      ...(bgUrl
        ? [el("img", { class: "db-overview-stage-img", attrs: { src: bgUrl, alt: `${gameTitle} 타이틀 배경` } })]
        : [el("div", { class: "db-overview-stage-empty-art", text: "+ 타이틀 배경 고르기" })]),
      el("span", { class: "db-overview-stage-badge", text: "0초 · 타이틀" }),
      el("div", {
        class: "db-overview-title-overlay",
        children: [
          authored("strong", gameTitle, "db-overview-title-overlay-name"),
          ...(menuChildren.length > 0
            ? [el("span", { class: "db-overview-title-overlay-menu", children: menuChildren })]
            : []),
        ],
      }),
    ],
  });

  const action = el("button", {
    class: "db-overview-stage-trigger",
    attrs: { type: "button", title: "게임 설정의 타이틀 화면 편집 열기" },
    on: { click: () => nav.jumpToSystemSection("title") },
    children: [
      thumb,
      el("div", {
        class: "db-overview-stage-head",
        children: [
          el("strong", { text: "타이틀 화면" }),
          el("span", { class: "db-overview-stage-link", text: bgUrl ? "타이틀 편집 →" : "배경 설정 →" }),
        ],
      }),
    ],
  });

  const bgmBar = el("div", {
    class: "db-overview-stage-foot",
    children: [bgmPreviewPill(titleScreen.musicResourceId, project, "타이틀 BGM 미지정", "db-overview-title-bgm")],
  });

  return el("article", {
    class: `db-overview-stage-card${bgUrl ? "" : " is-slot"}`,
    dataset: { testid: "db-overview-stage-title" },
    children: [action, bgmBar],
  });
}

function renderOpeningStageCard(project: Project, nav: OverviewNavActions): HTMLElement {
  const opening = project.system.opening;
  const enabled = opening?.enabled === true;
  const firstImage = opening?.scenes.find((scene): scene is Extract<typeof scene, { kind: "image" }> => scene.kind === "image");
  const firstImageUrl = firstImage ? resolveAssetResourceUrl(firstImage.resourceId, { project }) : undefined;
  const firstNarration = opening?.scenes.find((scene) => scene.narration?.trim())?.narration?.trim();
  const stageMap = opening?.stage ? project.maps[opening.stage.mapId] : undefined;

  const thumbChildren: HTMLElement[] = [];
  if (enabled && firstImageUrl) {
    thumbChildren.push(el("img", { class: "db-overview-stage-img", attrs: { src: firstImageUrl, alt: "오프닝 첫 장면" } }));
  } else if (enabled && stageMap && typeof HTMLCanvasElement !== "undefined") {
    thumbChildren.push(createMapThumbnail(stageMap.id, {
      width: 240,
      height: 112,
      className: "db-overview-map-canvas",
      testId: "db-overview-opening-stage-canvas",
    }));
  } else if (enabled && firstNarration) {
    thumbChildren.push(el("div", {
      class: "db-overview-opening-text-preview",
      children: [authored("p", trimLine(firstNarration))],
    }));
  } else {
    thumbChildren.push(el("div", {
      class: "db-overview-stage-empty-art",
      text: enabled ? "+ 오프닝 장면 추가하기" : "오프닝 꺼짐 · 바로 첫 맵으로 시작",
    }));
  }
  thumbChildren.push(el("span", { class: "db-overview-stage-badge", text: "3초 · 오프닝" }));

  const thumb = el("div", {
    class: `db-overview-stage-thumb${enabled && (firstImageUrl || stageMap || firstNarration) ? "" : " is-empty"}`,
    children: thumbChildren,
  });

  const statusText = !enabled
    ? "켜면 새 게임 직후 짧은 연출이나 자막을 보여 줍니다"
    : firstNarration
      ? trimLine(firstNarration)
      : stageMap
        ? `엔진 무대 컷신 · ${stageMap.name}`
        : opening.skippable ? "켜짐 · 건너뛰기 허용" : "켜짐 · 건너뛰기 불가";

  const action = el("button", {
    class: "db-overview-stage-trigger",
    attrs: { type: "button", title: "자료집 「오프닝」 탭 열기" },
    on: { click: () => nav.jumpToTab("opening") },
    children: [
      thumb,
      el("div", {
        class: "db-overview-stage-head",
        children: [
          el("strong", { text: enabled ? "오프닝 연출" : "오프닝 (꺼짐)" }),
          el("span", { class: "db-overview-stage-link", text: enabled ? "오프닝 편집 →" : "프리셋 켜기 →" }),
        ],
      }),
    ],
  });

  const footChildren: HTMLElement[] = [];
  if (enabled && opening?.musicResourceId) {
    footChildren.push(bgmPreviewPill(opening.musicResourceId, project, "", "db-overview-opening-bgm"));
  } else {
    footChildren.push(el("p", {
      class: "db-overview-stage-desc",
      ...(enabled && firstNarration ? { attrs: { "data-i18n-skip": "" } } : {}),
      text: statusText,
    }));
  }

  return el("article", {
    class: `db-overview-stage-card${enabled ? "" : " is-slot"}`,
    dataset: { testid: "db-overview-stage-opening" },
    children: [action, el("div", { class: "db-overview-stage-foot", children: footChildren })],
  });
}

function renderStartMapStageCard(project: Project): HTMLElement {
  const startMap = project.maps[project.startMapId];
  const autoEvent = startMapAutoEvent(project, startMap);
  const neighbors = startMapNeighbors(project, startMap);
  const bgm = startMap ? resolveMapBgm(project, startMap.id) : { kind: "silence" as const };

  const thumbChildren: HTMLElement[] = [];
  if (startMap && typeof HTMLCanvasElement !== "undefined") {
    thumbChildren.push(createMapThumbnail(startMap.id, {
      width: 240,
      height: 112,
      className: "db-overview-map-canvas",
      testId: "db-overview-startmap-canvas",
    }));
    const pinX = Math.max(6, Math.min(94, ((project.startPos.x + 0.5) / Math.max(1, startMap.width)) * 100));
    const pinY = Math.max(10, Math.min(90, ((project.startPos.y + 0.5) / Math.max(1, startMap.height)) * 100));
    const pin = el("span", {
      class: "db-overview-start-pin",
      attrs: { title: `시작 위치 (${project.startPos.x}, ${project.startPos.y})`, "aria-hidden": "true" },
      text: "★",
    });
    pin.style.left = `${pinX.toFixed(1)}%`;
    pin.style.top = `${pinY.toFixed(1)}%`;
    thumbChildren.push(pin);
  } else if (startMap) {
    thumbChildren.push(el("div", {
      class: "db-overview-stage-empty-art",
      children: [authored("span", startMap.name)],
    }));
  } else {
    thumbChildren.push(el("div", { class: "db-overview-stage-empty-art", text: "시작 맵이 지정되지 않았습니다" }));
  }
  thumbChildren.push(el("span", { class: "db-overview-stage-badge", text: "6초 · 첫 맵" }));

  const action = el("button", {
    class: "db-overview-stage-trigger",
    attrs: {
      type: "button",
      title: startMap ? `${startMap.name} 시작 위치(${project.startPos.x}, ${project.startPos.y})로 이동` : "시작 맵 미설정",
      ...(startMap ? {} : { disabled: "" }),
    },
    on: {
      click: () => {
        if (!startMap) return;
        closeModalAndFocusMap(startMap.id, project.startPos.x, project.startPos.y);
      },
    },
    children: [
      el("div", {
        class: `db-overview-stage-thumb${startMap ? "" : " is-empty"}`,
        children: thumbChildren,
      }),
      el("div", {
        class: "db-overview-stage-head",
        children: [
          startMap ? authored("strong", startMap.name) : el("strong", { text: "시작 지점 미설정" }),
          el("span", { class: "db-overview-stage-link", text: startMap ? "맵으로 이동 →" : "" }),
        ],
      }),
    ],
  });

  const footChildren: HTMLElement[] = [
    bgmPreviewPill(bgm.kind === "play" ? bgm.resourceId : undefined, project, "첫 맵 무음", "db-overview-startmap-bgm"),
  ];
  if (autoEvent) {
    footChildren.push(
      el("button", {
        class: "db-overview-auto-pill",
        attrs: { type: "button", title: "시작 맵의 자동 실행 이벤트로 이동" },
        on: {
          click: () => {
            if (!startMap) return;
            closeModalAndFocusMap(startMap.id, autoEvent.x, autoEvent.y, autoEvent.id);
          },
        },
        children: [el("span", { text: "자동 실행" }), authored("strong", autoEvent.name || autoEvent.id)],
      }),
    );
  }
  if (neighbors.length > 0) {
    footChildren.push(
      el("div", {
        class: "db-overview-neighbors",
        children: [
          el("span", { class: "db-overview-neighbors-arrow", attrs: { "aria-hidden": "true" }, text: "이어지는 곳" }),
          ...neighbors.map((neighbor) =>
            el("button", {
              class: "db-overview-neighbor-chip",
              attrs: { type: "button", title: `${neighbor.name} 맵 열기` },
              on: { click: () => closeModalAndFocusMap(neighbor.id, 0, 0) },
              children: [authored("span", neighbor.name)],
            }),
          ),
        ],
      }),
    );
  }

  return el("article", {
    class: `db-overview-stage-card${startMap ? "" : " is-slot"}`,
    dataset: { testid: "db-overview-stage-startmap" },
    children: [action, el("div", { class: "db-overview-stage-foot", children: footChildren })],
  });
}

function renderFirstLineBar(line: FirstSpokenLine | null, project: Project, nav: OverviewNavActions): HTMLElement {
  if (!line) {
    return el("div", {
      class: "db-overview-first-line is-empty",
      dataset: { testid: "db-overview-first-line" },
      children: [
        el("span", { class: "db-overview-first-line-kicker", text: "첫 대사" }),
        el("span", { class: "db-overview-first-line-empty", text: "아직 오프닝 자막이나 시작 맵 첫 대사가 없습니다." }),
        el("button", {
          class: "db-overview-inline-link",
          attrs: { type: "button" },
          text: "오프닝 적기 →",
          on: { click: () => nav.jumpToTab("opening") },
        }),
      ],
    });
  }

  const jumpable = Boolean(line.mapId && line.eventId && project.maps[line.mapId]);
  const children: HTMLElement[] = [
    el("div", {
      class: "db-overview-first-line-meta",
      children: [
        el("span", { class: "db-overview-first-line-kicker", text: line.source }),
        ...(line.speaker ? [authored("strong", line.speaker, "db-overview-first-line-speaker")] : []),
      ],
    }),
    authored("blockquote", `“${line.text}”`, "db-overview-first-line-quote"),
  ];
  if (jumpable && line.mapId && line.eventId) {
    const mapId = line.mapId;
    const eventId = line.eventId;
    const ev = project.maps[mapId]?.events.find((entry) => entry.id === eventId);
    if (ev) {
      children.push(
        el("button", {
          class: "db-overview-inline-link",
          attrs: { type: "button", title: "이 대사가 들어 있는 이벤트로 이동" },
          text: "이벤트 열기 →",
          on: { click: () => closeModalAndFocusMap(mapId, ev.x, ev.y, eventId) },
        }),
      );
    }
  } else {
    children.push(
      el("button", {
        class: "db-overview-inline-link",
        attrs: { type: "button" },
        text: "오프닝 열기 →",
        on: { click: () => nav.jumpToTab("opening") },
      }),
    );
  }
  return el("div", {
    class: "db-overview-first-line",
    dataset: { testid: "db-overview-first-line" },
    children,
  });
}

/** 10초 · 내가 조종하는 시작 파티 + 주요 주민 & 이야기·끝 장면 요약 2열. */
export function renderCastAndEndingRow(project: Project, nav: OverviewNavActions): HTMLElement {
  return el("section", {
    class: "db-overview-cast-story-grid",
    children: [
      renderStartPartyPanel(project, nav),
      renderEndingAndFlowPanel(project, nav),
    ],
  });
}

function renderStartPartyPanel(project: Project, nav: OverviewNavActions): HTMLElement {
  const classNameById = new Map(project.database.classes.map((entry) => [entry.id, entry.name]));
  const startActors = project.system.startActorIds
    .slice(0, START_PARTY_MAX)
    .map((id) => project.database.actors.find((actor) => actor.id === id))
    .filter((actor): actor is NonNullable<typeof actor> => Boolean(actor));

  const residents = Object.entries(project.characters ?? {})
    .map(([key, profile]) => (profile.displayName?.trim() || key).trim())
    .filter((name): name is string => Boolean(name));

  const panel = el("article", {
    class: "db-overview-panel",
    dataset: { testid: "db-overview-cast" },
  });
  panel.append(
    el("div", {
      class: "db-overview-panel-head",
      children: [
        el("h3", { text: "10초 · 조종하는 시작 파티" }),
        el("button", {
          class: "db-overview-inline-link",
          attrs: { type: "button" },
          text: "주인공 편집 →",
          on: { click: () => nav.jumpToTab("actors") },
        }),
      ],
    }),
  );

  if (startActors.length === 0) {
    panel.append(
      el("button", {
        class: "db-overview-empty-slot",
        attrs: { type: "button" },
        on: { click: () => nav.jumpToSystemSection("party") },
        children: [
          el("strong", { text: "시작 파티가 비어 있습니다" }),
          el("span", { text: "눌러서 게임 시작 시 함께할 동료를 고르세요 →" }),
        ],
      }),
    );
  } else {
    const grid = el("div", { class: "db-overview-party-grid" });
    for (const actor of startActors) {
      const thumb = recordListThumbnail("actors", actor, project, 36);
      const classLabel = classNameById.get(actor.classId) ?? "";
      grid.append(
        el("button", {
          class: "db-overview-actor-card",
          attrs: { type: "button", title: `${actor.name} 편집` },
          on: { click: () => nav.jumpToTab("actors") },
          children: [
            ...(thumb ? [thumb] : []),
            el("div", {
              class: "db-overview-actor-meta",
              children: [
                authored("strong", actor.name),
                classLabel ? authored("span", classLabel) : el("span", { text: "직업 미지정" }),
              ],
            }),
          ],
        }),
      );
    }
    panel.append(grid);
  }

  if (residents.length > 0) {
    panel.append(
      el("div", {
        class: "db-overview-residents-row",
        children: [
          el("span", { class: "db-overview-residents-label", text: "주요 주민" }),
          ...residents.slice(0, RESIDENT_CHIPS_MAX).map((name) =>
            el("button", {
              class: "db-overview-pill-link",
              attrs: { type: "button" },
              on: { click: () => nav.jumpToTab("characters") },
              children: [authored("span", name)],
            }),
          ),
          ...(residents.length > RESIDENT_CHIPS_MAX
            ? [el("button", {
                class: "db-overview-inline-link",
                attrs: { type: "button" },
                text: "전체 보기 →",
                on: { click: () => nav.jumpToTab("characters") },
              })]
            : []),
        ],
      }),
    );
  }
  return panel;
}

function renderEndingAndFlowPanel(project: Project, nav: OverviewNavActions): HTMLElement {
  const endings = project.endings ?? [];
  const gameOver = resolveGameOverSettings(project.system);
  const gameOverLabel = gameOver?.presentation === "blackout"
    ? "귀환(블랙아웃)"
    : gameOver?.presentation === "horror"
      ? "호러 연출"
      : "기본 게임 오버";

  const panel = el("article", {
    class: "db-overview-panel",
    children: [
      el("div", {
        class: "db-overview-panel-head",
        children: [
          el("h3", { text: "끝 장면 · 엔딩 & 게임 오버" }),
          el("button", {
            class: "db-overview-inline-link",
            attrs: { type: "button", title: "자료집 「게임 오버」 탭 열기" },
            text: "게임 오버 편집 →",
            on: { click: () => nav.jumpToTab("gameOver") },
          }),
        ],
      }),
    ],
  });

  const body = el("div", { class: "db-overview-flow-body" });

  // 엔딩 갈래 미리보기
  const endingRow = el("div", { class: "db-overview-flow-row" });
  endingRow.append(el("span", { class: "db-overview-flow-label", text: "엔딩" }));
  if (endings.length > 0) {
    endingRow.append(
      el("div", {
        class: "db-overview-flow-chips",
        children: endings.slice(0, 6).map((ending) =>
          el("span", {
            class: "db-overview-ending-chip",
            children: [authored("span", ending.name)],
          }),
        ),
      }),
    );
  } else {
    endingRow.append(el("span", { class: "db-overview-flow-empty", text: "아직 등록된 엔딩이 없습니다" }));
  }
  body.append(endingRow);

  // 게임 오버 연결
  const goRow = el("div", { class: "db-overview-flow-row" });
  goRow.append(
    el("span", { class: "db-overview-flow-label", text: "게임 오버" }),
    el("button", {
      class: "db-overview-pill-link",
      attrs: { type: "button", title: "자료집 「게임 오버」 탭 열기" },
      on: { click: () => nav.jumpToTab("gameOver") },
      children: [el("span", { text: `${gameOverLabel} →` })],
    }),
  );
  body.append(goRow);

  panel.append(body);
  return panel;
}
