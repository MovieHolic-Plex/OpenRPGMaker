// editor/panels/canvasPortalBadges.ts
// Phase 4: 맵 캔버스 위의 이동(transfer) 이벤트에 떠 있는 원클릭 「⇢ 목적지 맵」 워프 배지.
// 클릭 한 번으로 문 너머 목적지 맵 + 착지 타일 좌표로 카메라가 즉시 점프한다.
//
// 2026-11-30 동기화·토글 개선:
// - 팬·줌마다 DOM 노드를 부수고 다음 rAF 에 다시 그리던 지연(WebGL 보다 1~2프레임 밀림)을 없애고,
//   기존 버튼 노드의 GPU transform(translate3d)만 뷰포트 통지·카메라 이동과 같은 프레임에 동기 갱신한다.
// - 사용자가 포털 배지를 켜고 끌 수 있도록 editorState.showPortalBadges + localStorage 를 단일 원천으로 둔다.

import { editorState } from "@/editor/editorState";
import { requestEditorCameraFocus } from "@/editor/editorCameraFocus";
import {
  getEditorCameraViewport,
  subscribeEditorCameraViewport,
  type EditorCameraViewport,
} from "@/editor/editorCameraViewport";
import { resolveCurrentMapId, selectEditorMap } from "@/editor/mapSelection";
import { presentItemBranchLists } from "@/project/eventCommands/presentItemBranches";
import { isTileCellChange, store } from "@/project/store";
import type { Command, GameEvent, GameMap, MapId, Project } from "@/project/types";
import { el } from "@/util/dom";

export const CANVAS_PORTAL_BADGES_SHOWN_KEY = "oprn:canvas-portal-badges-shown";

function readStoredPortalBadgesShown(): boolean | null {
  try {
    if (typeof localStorage === "undefined") return null;
    const raw = localStorage.getItem(CANVAS_PORTAL_BADGES_SHOWN_KEY);
    if (raw === "0") return false;
    if (raw === "1") return true;
    return null;
  } catch {
    return null;
  }
}

function writeStoredPortalBadgesShown(shown: boolean): void {
  try {
    if (typeof localStorage !== "undefined") {
      localStorage.setItem(CANVAS_PORTAL_BADGES_SHOWN_KEY, shown ? "1" : "0");
    }
  } catch {
    // Storage may be unavailable in private/restricted browser contexts.
  }
}

export function isCanvasPortalBadgesShown(): boolean {
  return editorState.get().showPortalBadges;
}

export function setCanvasPortalBadgesShown(shown: boolean): void {
  writeStoredPortalBadgesShown(shown);
  editorState.set({ showPortalBadges: shown });
}

export function toggleCanvasPortalBadges(): boolean {
  const next = !isCanvasPortalBadgesShown();
  setCanvasPortalBadgesShown(next);
  return next;
}

type PortalTarget = {
  readonly eventId: string;
  readonly eventX: number;
  readonly eventY: number;
  readonly destMapId: MapId;
  readonly destMapName: string;
  readonly destX: number;
  readonly destY: number;
};

type BadgeItem = {
  portal: PortalTarget;
  readonly btn: HTMLButtonElement;
  readonly nameNode: HTMLSpanElement;
  lastTransform: string;
};

let activeReposition: ((vp?: EditorCameraViewport | null) => void) | null = null;

/** 카메라가 움직인 같은 프레임에 배지 좌표만 즉시 맞춘다(DOM 재생성·강제 레이아웃 없음). */
export function repositionCanvasPortalBadges(vp?: EditorCameraViewport | null): void {
  activeReposition?.(vp);
}

function firstTransferCommand(commands: readonly Command[] | undefined): Extract<Command, { kind: "transfer" }> | null {
  if (!commands) return null;
  for (const cmd of commands) {
    if (cmd.kind === "transfer") return cmd;
    if (cmd.kind === "fork") {
      const hit = firstTransferCommand(cmd.then) ?? firstTransferCommand(cmd.else);
      if (hit) return hit;
    }
    if (cmd.kind === "choices") {
      for (const opt of cmd.options) {
        const hit = firstTransferCommand(opt.branch);
        if (hit) return hit;
      }
      const cancel = firstTransferCommand(cmd.cancelBranch);
      if (cancel) return cancel;
    }
    if (cmd.kind === "presentItem") {
      for (const branch of presentItemBranchLists(cmd)) {
        const hit = firstTransferCommand(branch);
        if (hit) return hit;
      }
    }
    if (cmd.kind === "loop") {
      const hit = firstTransferCommand(cmd.body);
      if (hit) return hit;
    }
  }
  return null;
}

function eventTransfer(ev: GameEvent): Extract<Command, { kind: "transfer" }> | null {
  if (ev.pages?.length) {
    for (const page of ev.pages) {
      const hit = firstTransferCommand(page.commands);
      if (hit) return hit;
    }
    return null;
  }
  return firstTransferCommand(ev.commands);
}

function collectPortals(project: Project, map: GameMap): readonly PortalTarget[] {
  const out: PortalTarget[] = [];
  for (const ev of map.events) {
    const tr = eventTransfer(ev);
    if (!tr || tr.mapId === map.id) continue;
    const dest = project.maps[tr.mapId];
    if (!dest) continue;
    out.push({
      eventId: ev.id,
      eventX: ev.x,
      eventY: ev.y,
      destMapId: dest.id,
      destMapName: dest.name || dest.id,
      destX: tr.x,
      destY: tr.y,
    });
  }
  return out;
}

function badgeTitle(portal: PortalTarget): string {
  return `클릭: ${portal.destMapName} (${portal.destX}, ${portal.destY})로 바로 이동`;
}

export function mountCanvasPortalBadges(
  canvasArea: HTMLElement,
  phaserHost: HTMLElement,
): () => void {
  // 저장된 표시 설정을 마운트 시점에 동기화한다(테스트나 초기 부팅에서 저장값이 먼저 들어온 경우 포함).
  const storedShown = readStoredPortalBadgesShown();
  if (storedShown !== null && storedShown !== editorState.get().showPortalBadges) {
    editorState.set({ showPortalBadges: storedShown });
  }

  const layer = el("div", {
    class: "canvas-portal-overlay",
    dataset: { testid: "canvas-portal-overlay" },
    attrs: { "aria-label": "맵 이동 포털 바로가기" },
  });
  canvasArea.append(layer);
  // 방향 C(2026-11-30): 칠하는 레이어(바닥·상위·…)에서는 배지를 그리지 않는다 — 시안 mock-C 의 조용한 지도.
  // 이벤트 레이어에서만 보인다(CSS 가 data-edit-layer 를 읽는다). 맵 이동은 맵 이름 메뉴 「맵 바꾸기」 에도 있다.
  const initialState = editorState.get();
  layer.dataset.editLayer = initialState.layer;
  layer.dataset.portalBadgesShown = initialState.showPortalBadges ? "1" : "0";
  layer.hidden = !initialState.showPortalBadges;

  const badges = new Map<string, BadgeItem>();
  let activeMapId: MapId | null = null;
  let activeMapWidth = 0;
  let activeMapHeight = 0;
  let cachedAreaRect: DOMRect | null = null;
  let cachedHostRect: DOMRect | null = null;
  let lastVpCanvasX: number | undefined;
  let lastVpCanvasY: number | undefined;

  const invalidateRects = (): void => {
    cachedAreaRect = null;
    cachedHostRect = null;
  };

  const readLayoutRects = (vp: EditorCameraViewport): { readonly area: DOMRect; readonly host: DOMRect } | null => {
    if (vp.canvasX !== lastVpCanvasX || vp.canvasY !== lastVpCanvasY) {
      lastVpCanvasX = vp.canvasX;
      lastVpCanvasY = vp.canvasY;
      invalidateRects();
    }
    if (!cachedAreaRect || cachedAreaRect.width <= 0 || cachedAreaRect.height <= 0) {
      cachedAreaRect = canvasArea.getBoundingClientRect();
    }
    if (!cachedHostRect || cachedHostRect.width <= 0 || cachedHostRect.height <= 0) {
      cachedHostRect = phaserHost.getBoundingClientRect();
    }
    if (cachedAreaRect.width <= 0 || cachedAreaRect.height <= 0) return null;
    return { area: cachedAreaRect, host: cachedHostRect };
  };

  const hideAllBadges = (): void => {
    for (const item of badges.values()) {
      if (!item.btn.hidden) item.btn.hidden = true;
    }
  };

  const reposition = (viewport?: EditorCameraViewport | null): void => {
    if (!editorState.get().showPortalBadges) return;
    if (badges.size === 0) return;
    const vp = viewport ?? getEditorCameraViewport();
    if (!vp || !activeMapId || activeMapWidth <= 0 || activeMapHeight <= 0 || vp.zoom <= 0) {
      hideAllBadges();
      return;
    }
    if (vp.mapId && vp.mapId !== activeMapId) {
      hideAllBadges();
      return;
    }
    const rects = readLayoutRects(vp);
    if (!rects) {
      hideAllBadges();
      return;
    }
    const { area, host } = rects;
    const tileW = vp.mapWidthPx / activeMapWidth;
    const tileH = vp.mapHeightPx / activeMapHeight;
    const originX = (vp.canvasX ?? host.left) - area.left;
    const originY = (vp.canvasY ?? host.top) - area.top;
    const worldX0 = vp.worldViewX ?? vp.viewX;
    const worldY0 = vp.worldViewY ?? vp.viewY;

    for (const item of badges.values()) {
      const worldCenterX = item.portal.eventX * tileW + tileW * 0.5;
      const worldTopY = item.portal.eventY * tileH;
      const sx = originX + (worldCenterX - worldX0) * vp.zoom;
      const sy = originY + (worldTopY - worldY0) * vp.zoom - 6;

      // .canvas-portal-overlay 에 overflow: hidden 이 걸려 있으므로 화면 밖으로 완전히 벗어난 배지만 숨긴다.
      // 안쪽 여백으로 조기 제거하면 문이 아직 화면에 있는데 배지만 뚝 사라져 맵과 따로 노는 느낌이 난다.
      const offscreen = sx < -180 || sx > area.width + 180 || sy < -40 || sy > area.height + 60;
      if (item.btn.hidden !== offscreen) item.btn.hidden = offscreen;
      if (offscreen) continue;

      const transform = `translate3d(${sx}px, ${sy}px, 0) translate(-50%, -100%)`;
      if (item.lastTransform !== transform) {
        item.btn.style.transform = transform;
        item.lastTransform = transform;
      }
    }
  };

  const createBadge = (portal: PortalTarget): BadgeItem => {
    const nameNode = el("span", { class: "cpb-name", text: portal.destMapName }) as HTMLSpanElement;
    const item: BadgeItem = {
      portal,
      nameNode,
      lastTransform: "",
      btn: el("button", {
        class: "cpb-badge",
        attrs: {
          type: "button",
          title: badgeTitle(portal),
        },
        dataset: {
          testid: `canvas-portal-badge-${portal.eventId}`,
          destMapId: portal.destMapId,
        },
        children: [
          el("span", { class: "cpb-arrow", text: "⇢", attrs: { "aria-hidden": "true" } }),
          nameNode,
        ],
        on: {
          click: (ev) => {
            ev.stopPropagation();
            const current = item.portal;
            selectEditorMap(current.destMapId);
            requestEditorCameraFocus({
              mapId: current.destMapId,
              tileX: current.destX,
              tileY: current.destY,
              immediate: true,
            });
          },
        },
      }) as HTMLButtonElement,
    };
    return item;
  };

  const syncPortalNodes = (): void => {
    const shown = editorState.get().showPortalBadges;
    layer.dataset.portalBadgesShown = shown ? "1" : "0";
    layer.hidden = !shown;

    const project = store.getCurrent();
    const mapId = resolveCurrentMapId();
    const map = mapId ? project.maps[mapId] : undefined;
    activeMapId = map?.id ?? null;
    activeMapWidth = map?.width ?? 0;
    activeMapHeight = map?.height ?? 0;

    if (!shown || !map || map.width <= 0 || map.height <= 0) {
      if (badges.size > 0) {
        for (const item of badges.values()) item.btn.remove();
        badges.clear();
      }
      return;
    }

    const portals = collectPortals(project, map);
    const nextIds = new Set<string>();
    for (const portal of portals) {
      nextIds.add(portal.eventId);
      const existing = badges.get(portal.eventId);
      if (existing) {
        const title = badgeTitle(portal);
        if (existing.btn.title !== title) existing.btn.title = title;
        if (existing.btn.dataset.destMapId !== portal.destMapId) existing.btn.dataset.destMapId = portal.destMapId;
        if (existing.nameNode.textContent !== portal.destMapName) existing.nameNode.textContent = portal.destMapName;
        existing.portal = portal;
      } else {
        const created = createBadge(portal);
        badges.set(portal.eventId, created);
        layer.append(created.btn);
      }
    }
    for (const [id, item] of badges) {
      if (!nextIds.has(id)) {
        item.btn.remove();
        badges.delete(id);
      }
    }
    reposition();
  };

  activeReposition = reposition;

  const resizeObserver = typeof ResizeObserver === "function"
    ? new ResizeObserver(() => {
        invalidateRects();
        reposition();
      })
    : null;
  resizeObserver?.observe(canvasArea);
  resizeObserver?.observe(phaserHost);

  const handleWindowResize = (): void => {
    invalidateRects();
    reposition();
  };

  // 뷰포트 변경은 같은 프레임 안에 즉시 반영해 WebGL 캔버스와 1:1 로 맞물리게 한다(별도 rAF 지연 금지).
  const unsubVp = subscribeEditorCameraViewport((vp) => reposition(vp));
  let lastPortalMapId = initialState.currentMapId;
  let lastShown = initialState.showPortalBadges;
  const unsubEditor = editorState.subscribe((state) => {
    if (layer.dataset.editLayer !== state.layer) {
      layer.dataset.editLayer = state.layer;
      if (state.layer === "event") {
        invalidateRects();
        reposition();
      }
    }
    if (state.currentMapId !== lastPortalMapId || state.showPortalBadges !== lastShown) {
      lastPortalMapId = state.currentMapId;
      lastShown = state.showPortalBadges;
      syncPortalNodes();
    }
  });
  const unsubStore = store.subscribe((_project, change) => {
    if (!isTileCellChange(change)) syncPortalNodes();
  });
  window.addEventListener("resize", handleWindowResize);
  syncPortalNodes();

  return () => {
    if (activeReposition === reposition) activeReposition = null;
    resizeObserver?.disconnect();
    unsubVp();
    unsubEditor();
    unsubStore();
    window.removeEventListener("resize", handleWindowResize);
    badges.clear();
    layer.remove();
  };
}
