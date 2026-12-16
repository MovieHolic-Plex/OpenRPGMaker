import { store } from "@/project/store";
import { resolveAssetResourceUrl } from "@/assets/generatedAssetResourceResolver";
import { system2GaugeCssVars } from "@/assets/system2Sheet";
import { transparentColorKeyDataUrl } from "@/assets/transparentColorKeyBackground";
import { DEFAULT_RUNTIME_WINDOW_SKIN_ID, normalizeSystemWindowSkinId } from "@/project/databaseRecordModel";
import { isEmeraldMonsterStyle } from "@/project/emeraldMonsterStyle";
import { effectiveDialogueStyleId } from "@/project/uiLook";
import type { Project, TitleBackgroundFit, TitleBackgroundRendering } from "@/project/types";
import { openingMapViewMapId } from "@/project/openingMapView";
import { titleMapFrame, TITLE_MAP_SHADE } from "./titleMapFraming";
import { renderMapViewCanvas } from "./mapBackgroundMapView";

function resourceUrl(resourceId: string | undefined, project?: Project): string | undefined {
  return resolveAssetResourceUrl(resourceId, { project: project ?? store.getCurrent() }) ?? undefined;
}

function resolveWindowSkinResourceId(resourceId: string | undefined): string {
  return normalizeSystemWindowSkinId(resourceId) ?? DEFAULT_RUNTIME_WINDOW_SKIN_ID;
}

export function applyTitleGraphic(node: HTMLElement, project?: Project): void {
  const source = project ?? store.getCurrent();
  const resourceId = source.system.titleResourceId;
  if (resourceId) {
    node.dataset.titleResource = resourceId;
  }
  const dataUrl = resourceUrl(resourceId, source);
  if (dataUrl) {
    node.style.backgroundImage = `url("${dataUrl}")`;
  }
}

/**
 * 타이틀 배경. `fit`/`rendering` 미지정은 레거시(늘려 채우기 + 픽셀 보간)를 그대로 따른다 —
 * 16:9 키아트를 4:3 무대에 늘리면 찌그러지므로 오프닝 연출은 cover + smooth 를 저작한다.
 */
export function applyTitleScreenBackground(
  node: HTMLElement,
  resourceId: string | undefined,
  project?: Project,
  options?: { fit?: TitleBackgroundFit; rendering?: TitleBackgroundRendering },
): void {
  if (resourceId) {
    node.dataset.titleResource = resourceId;
  }
  const mapId = openingMapViewMapId(resourceId);
  if (mapId && applyTitleMapView(node, resourceId!, mapId, project ?? store.getCurrent())) return;
  delete node.dataset.titleMapView;
  delete node.dataset.titleMapViewState;
  delete node.dataset.titleMapViewScale;
  const url = resourceUrl(resourceId, project);
  if (url) {
    const fit = options?.fit ?? "stretch";
    node.style.backgroundImage = `url("${url}")`;
    node.style.backgroundSize = fit === "stretch" ? "100% 100%" : fit;
    node.style.backgroundRepeat = "no-repeat";
    node.style.backgroundPosition = "center";
    node.style.imageRendering = options?.rendering === "smooth" ? "auto" : "pixelated";
    if (options?.fit) node.dataset.titleBackgroundFit = options.fit;
  } else {
    node.style.backgroundImage = "";
  }
}

/**
 * 타이틀 배경 「게임 속 맵 그대로」(map-view:<mapId>) — 그 맵의 타일 층을 원 크기로 그려 정수 1~2배로 깐다(2026-10-28).
 * 틀(배율·보일 쪽)은 titleMapFraming.ts, 제목·메뉴가 읽히게 어두운 판(비네트·왼쪽 그라데이션)을 위에 겹친다.
 * 맞는 번들 그림이 없는 게임(방탈출·조선·마법 학교…)의 타이틀이 그 게임의 첫 장소가 된다 — 화풍이 게임과 같고 게임마다 다르다.
 * 그리기는 비동기라 처음엔 검은 바탕이고, 다 그리면 그림을 깐다. 타이틀은 방향키마다 다시 그려지므로 맵 객체마다 결과를 담아 둔다.
 */
type TitleMapImage = { readonly url: string; readonly width: number; readonly height: number };
const titleMapViewUrls = new WeakMap<object, TitleMapImage | Promise<TitleMapImage | null>>();
function applyTitleMapView(node: HTMLElement, resourceId: string, mapId: string, project: Project): boolean {
  const map = project.maps[mapId];
  if (!map) return false;
  node.dataset.titleMapView = mapId;
  node.style.backgroundColor = "#000";
  node.style.backgroundRepeat = "no-repeat";
  node.style.imageRendering = "pixelated";
  const start = project.startMapId === mapId && project.startPos ? { mapId, x: project.startPos.x, y: project.startPos.y } : undefined;
  // 틀 잡기는 화면 크기가 있어야 한다 — 아직 붙지 않은 노드는 다음 그림 차례에 다시 잰다.
  const paint = (image: TitleMapImage, retry = true): void => {
    const vw = node.clientWidth, vh = node.clientHeight;
    if ((!vw || !vh) && retry && typeof requestAnimationFrame === "function") { requestAnimationFrame(() => { if (node.dataset.titleResource === resourceId) paint(image, false); }); }
    const frame = titleMapFrame(map, start, image.width, image.height, vw || 1024, vh || 768);
    node.style.backgroundImage = [...TITLE_MAP_SHADE, `url("${image.url}")`].join(", ");
    node.style.backgroundSize = [...TITLE_MAP_SHADE.map(() => "100% 100%"), `${frame.width}px ${frame.height}px`].join(", ");
    node.style.backgroundPosition = [...TITLE_MAP_SHADE.map(() => "0 0"), `${frame.x}px ${frame.y}px`].join(", ");
    node.dataset.titleMapViewScale = String(frame.scale);
    node.dataset.titleMapViewState = "ready";
  };
  const cached = titleMapViewUrls.get(map);
  if (cached && !(cached instanceof Promise)) { paint(cached); return true; }
  node.style.backgroundImage = "";
  node.dataset.titleMapViewState = "pending";
  const pending = cached ?? renderMapViewCanvas(project, { mapId, scale: 1, haze: 0, desaturate: 0, hazeColor: "#000000" })
    .then((canvas) => {
      const image = canvas ? { url: canvas.toDataURL("image/png"), width: canvas.width, height: canvas.height } : null;
      if (image) titleMapViewUrls.set(map, image); else titleMapViewUrls.delete(map);
      return image;
    })
    .catch(() => { titleMapViewUrls.delete(map); return null; });
  if (!cached) titleMapViewUrls.set(map, pending);
  void pending.then((image) => {
    if (node.dataset.titleResource !== resourceId) return;
    if (image) paint(image); else node.dataset.titleMapViewState = "failed";
  });
  return true;
}

/**
 * Sets `--runtime-window-skin` + `data-system-resource` **without** painting a 9-slice
 * fill on the node itself.
 *
 * Use this on full-bleed play roots whose children own the window chrome (battle scene,
 * title screen, dialogue overlay). Painting `border-image-slice: 24 fill` on such a root
 * tiles the windowskin center over the whole scene — the regression fixed by the battle
 * adversarial review §1.
 */
export function applySystemWindowSkinVariable(node: HTMLElement, project?: Project): string {
  const source = project ?? store.getCurrent();
  const skinId = resolveWindowSkinResourceId(source.system.systemResourceId);
  node.dataset.systemResource = skinId;
  return applyWindowSkinVariable(node, skinId, source);
}

export function applyWindowSkinGraphic(node: HTMLElement, resourceId?: string, project?: Project): void {
  const source = project ?? store.getCurrent();
  const skinId = resolveWindowSkinResourceId(resourceId ?? source.system.systemResourceId);
  node.dataset.systemResource = skinId;
  applyWindowSkinResource(node, skinId, source);
}

/**
 * 「고전 · 윈도스킨」 대화창(system.dialogueStyle = "classic")을 고른 게임은 필드 메뉴·상점·타이틀 메뉴 창도
 * 같은 윈도스킨 9칸 그림으로 그린다(src/styles/runtime/windowSkinSurfaces.css 가 `data-window-skin="classic"` 아래에서 칠한다).
 * 유리(기본)·다른 대화창 스타일·에메랄드 몬스터 화면은 표식을 붙이지 않는다 — 지금 화면 그대로다.
 */
export function usesClassicWindowSkin(
  project: Pick<Project, "system" | "meta"> & Partial<Pick<Project, "maps" | "tilesets" | "startMapId" | "gameBlueprint" | "worldCanon">>,
): boolean {
  if (isEmeraldMonsterStyle(project)) return false;
  if (project.system.dialogueStyle) return project.system.dialogueStyle === "classic";
  if (project.maps && project.tilesets) {
    return effectiveDialogueStyleId(project as Pick<Project, "maps" | "tilesets" | "system"> & Partial<Pick<Project, "startMapId" | "gameBlueprint" | "worldCanon" | "meta">>) === "classic";
  }
  return false;
}

export function markClassicWindowSkin(node: HTMLElement, project?: Project): boolean {
  const source = project ?? store.getCurrent();
  const enabled = usesClassicWindowSkin(source);
  if (enabled) node.dataset.windowSkin = "classic";
  else delete node.dataset.windowSkin;
  return enabled;
}

/** Applies system window skin so DB systemResourceId changes are visible on runtime chrome. */
export function applySystemGraphic(node: HTMLElement, project?: Project): void {
  applyWindowSkinGraphic(node, undefined, project);
}

/**
 * Applies battle chrome resources.
 *
 * RM2K3 split:
 * - System (systemResourceId): windowskin for command/status/message panels
 * - System2 (battleSystemResourceId): gauge/number/arrow chrome sheet — NOT a windowskin
 *   and NOT a battle field backdrop.
 *
 * Historically this applied System2 as border-image, which flooded panels with the
 * sheet's solid orange key color (System2C is mostly #ff9c00). Battle panels must
 * use a real 9-slice windowskin; System2 is chroma-keyed and exposed as
 * `--runtime-battle-system2` plus slice CSS vars for HP/SP/AT gauges.
 */
export function applyBattleSystemGraphic(node: HTMLElement, project?: Project): void {
  const source = project ?? store.getCurrent();
  const battleSystemId = source.system.battleSystemResourceId;
  const gaugeVars = system2GaugeCssVars();
  for (const [key, value] of Object.entries(gaugeVars)) {
    node.style.setProperty(key, value);
  }
  if (battleSystemId) {
    node.dataset.battleSystemResource = battleSystemId;
    const battleSystemUrl = resourceUrl(battleSystemId, source);
    if (battleSystemUrl) {
      // Interim raw URL so layout can size before chroma-key finishes.
      node.style.setProperty("--runtime-battle-system2", `url("${battleSystemUrl}")`);
      node.dataset.battleSystem2 = "pending";
      void transparentColorKeyDataUrl(battleSystemUrl)
        .then((dataUrl) => {
          if (node.dataset.battleSystemResource !== battleSystemId) return;
          node.style.setProperty("--runtime-battle-system2", `url("${dataUrl}")`);
          node.dataset.battleSystem2 = "applied";
        })
        .catch(() => {
          if (node.dataset.battleSystemResource !== battleSystemId) return;
          node.dataset.battleSystem2 = "fallback";
        });
    } else {
      node.style.removeProperty("--runtime-battle-system2");
      delete node.dataset.battleSystem2;
    }
  } else {
    delete node.dataset.battleSystemResource;
    delete node.dataset.battleSystem2;
    node.style.removeProperty("--runtime-battle-system2");
  }
  // 전투 루트에는 CSS 변수만 심는다 — 패널들이 var(--runtime-window-skin) 으로 소비한다.
  // 루트 자체에 border-image(slice "24 fill")를 걸면 fill 이 windowskin 의 중앙 타일을
  // **씬 전체**(자식 아래, 배경 위)에 칠해서, 커맨드 패널이 비는 순간(타깃 선택 등)
  // 파란 윈도스킨 타일이 화면을 채우던 결함(적대 리뷰 §1)의 원인이었다.
  applySystemWindowSkinVariable(node, source);
  node.style.removeProperty("border-image-source");
  node.style.removeProperty("border-image-slice");
}

function applyWindowSkinVariable(node: HTMLElement, resourceId: string | undefined, project?: Project): string {
  const skinId = resolveWindowSkinResourceId(resourceId);
  const dataUrl = resourceUrl(skinId, project) ?? "/assets/ui/windowskin-default.png";
  const cssUrl = `url("${dataUrl}")`;
  node.style.setProperty("--runtime-window-skin", cssUrl);
  return cssUrl;
}

function applyWindowSkinResource(node: HTMLElement, resourceId: string | undefined, project?: Project): void {
  const cssUrl = applyWindowSkinVariable(node, resourceId, project);
  node.style.borderImageSource = cssUrl;
  node.style.borderImageSlice = "24 fill";
}
