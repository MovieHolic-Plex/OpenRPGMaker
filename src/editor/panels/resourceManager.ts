import { openDialog } from "./databaseEnemyRecordSupport";
import { el, clearChildren } from "@/util/dom";
import { normalizeRgbHexColor } from "@/assets/transparentColorKey";
import { setMapTileset } from "@/editor/actions";
import { editorState } from "@/editor/editorState";
import { resourceReferenceMessage } from "@/editor/databaseReferences";
import { store } from "@/project/store";
import { genId } from "@/util/id";
import { toast } from "@/util/toast";
import { projectRepository } from "@/project/persistence/repository";
import { uploadedAssetForImport } from "@/editor/uploadedAssetStorage";
import { importMvPackFiles, isKnownMvPackSheetName } from "@/editor/mvPackImport";
import {
  getResourceProfileSpec,
  RESOURCE_PROFILE_SPECS,
  validateResourceDimensions,
} from "@/project/resourceProfiles";
import type { PassFlag, ResourceKind, TilesetDef, UploadedAsset } from "@/project/types";
import { disposeResourceWorkbench, refreshResourceWorkbenchCategories, resetResourceGalleryPages, resourceManagerUploadDependency, renderResourceWorkbench, type ResourceCategory } from "./resourceManagerViews";
import { faceCellSuffix, planFacesetSheetSplit, sliceFacesetSheetDataUrls, type FacesetSheetSplitPlan } from "@/assets/facesetSheetSlicing";
import { FACE_IMAGE_SIZE } from "@/assets/resourceSlicing";
import {
  IMAGE_IMPORT_ACCEPT,
  decideImageDataUrl,
  decideImageImport,
  formatImageImportDimensionError,
  prepareImportedImageDataUrl,
} from "./resourceManagerImageImport";
import { resourceKindFromUpload } from "./resourceManagerUtils";
import { importMediaResource, mediaImportRuleFor } from "./resourceManagerMediaImport";
import { AudioDescriptionEditor } from "./audioDescriptionEditor";
import { deleteManagedAudioAsset } from "./resourceManagerAudioDelete";
import { openAssetSourceBrowser } from "./assetSourceBrowser";

type TilesetEnsureResult = {
  readonly id: TilesetDef["id"];
  readonly created: boolean;
};

export const RESOURCE_MANAGER_CATEGORIES = [
  { kind: "backdrop", label: "전투 배경" },
  { kind: "battle", label: "전투 애니메이션" },
  { kind: "battleCharset", label: "전투 캐릭터셋" },
  { kind: "battleWeapon", label: "전투 무기" },
  { kind: "charset", label: "캐릭터셋" },
  { kind: "chipset", label: "칩셋" },
  { kind: "faceset", label: "얼굴 그래픽" },
  { kind: "gameOver", label: "게임 오버" },
  { kind: "monster", label: "몬스터" },
  { kind: "music", label: "음악 (BGM)" },
  { kind: "picture", label: "그림" },
  { kind: "movie", label: "동영상" },
  { kind: "sound", label: "효과음 (SE)" },
  { kind: "system", label: "시스템" },
  { kind: "system2", label: "시스템 2" },
  { kind: "title", label: "타이틀" },
] as const satisfies readonly ResourceCategory[];

const expressionViews = new WeakSet<HTMLElement>();

/** 폴더를 놓았을 때 지금 분류가 받는 확장자. 파일 하나를 놓는 검사는 각 가져오기 경로가 따로 한다. */
function folderImportExtensions(kind: ResourceKind): readonly string[] {
  const rule = mediaImportRuleFor(kind);
  if (rule?.kind === "movie") return ["webm", "mp4", "m4v", "ogv"];
  if (rule !== null) return ["wav", "mp3", "ogg"];
  return ["png", "jpg", "jpeg", "webp", "gif"];
}

type AudioActions = { readonly import: () => void; readonly delete: (asset: UploadedAsset) => void };
const managerMounts = new WeakMap<HTMLElement, { kind: ResourceKind; profiles: readonly unknown[];
  uploads: object; audioActions?: AudioActions }>();

const audioEditors = new WeakMap<HTMLElement, AudioDescriptionEditor>();

function audioEditorFor(container: HTMLElement): AudioDescriptionEditor {
  const existing = audioEditors.get(container);
  if (existing) return existing;
  const editor = new AudioDescriptionEditor(() => renderResourceManager(container));
  audioEditors.set(container, editor);
  return editor;
}

export function requestResourceManagerClose(container: HTMLElement, close: () => void): void {
  const editor = audioEditors.get(container);
  if (editor) editor.request(close);
  else close();
}

export function disposeResourceManager(container: HTMLElement): void {
  disposeResourceWorkbench(container);
  managerMounts.delete(container);
  audioEditors.get(container)?.dispose();
  audioEditors.delete(container);
}

function makeTilesetFromUpload(asset: UploadedAsset): TilesetDef {
  const kind = resourceKindFromUpload(asset.kind);
  const spec = getResourceProfileSpec(kind ?? "chipset");
  const tileSize = asset.meta.tileSize ?? spec.tileWidth ?? 16;
  const width = asset.meta.width ?? asset.meta.frameWidth ?? tileSize;
  const height = asset.meta.height ?? asset.meta.frameHeight ?? tileSize;
  const tilesPerRow = Math.max(1, Math.floor(width / tileSize));
  const count = Math.max(1, tilesPerRow * Math.floor(height / tileSize));
  const passability: PassFlag[] = [];
  const priority: ("lower" | "upper")[] = [];
  const terrain: number[] = [];
  for (let index = 0; index < count; index++) {
    passability.push({ up: true, down: true, left: true, right: true });
    priority.push("lower");
    terrain.push(0);
  }
  const transparentColor = asset.meta.transparentColor ? normalizeRgbHexColor(asset.meta.transparentColor) : null;
  return {
    id: genId("ts"),
    name: asset.name,
    kind: "custom",
    image: { type: "uploaded", id: asset.id },
    tileSize,
    tilesPerRow,
    count,
    passability,
    priority,
    terrain,
    ...(transparentColor ? { transparentColor } : {}),
  };
}

export function renderResourceManager(
  container: HTMLElement,
  initialKind?: ResourceKind,
  recentAssetId?: string
): void {
  const focused = document.activeElement;
  const editor = audioEditorFor(container);
  const mounted = managerMounts.get(container);
  // resourceModal passes its original initialKind on every store refresh.
  // It is an opening hint, never an instruction to reset the user's current tab.
  if (!mounted && initialKind) editor.kind = initialKind;
  const selectedResourceKind = editor.kind;
  const project = store.getCurrent();
  const uploadDependency = resourceManagerUploadDependency(project);
  // 분류를 누르거나 저장 갱신으로 셸을 다시 그리기 전에 스크롤을 읽는다.
  // 새 분류의 갤러리는 맨 위가 맞고, 같은 분류를 다시 그릴 때와 왼쪽 분류 목록은 자리를 유지한다.
  const previousKind = mounted?.kind;
  const categoryScroll = container.querySelector<HTMLElement>(".rm-category-list")?.scrollTop ?? 0;
  const entryList = container.querySelector<HTMLElement>('[data-testid="resource-entry-list"]');
  const entryScroll = entryList?.scrollTop ?? 0;
  const entryView = entryList?.dataset.galleryView;
  // 새 분류(또는 새로 연 소재 관리)는 첫 쪽부터. 같은 분류를 다시 그릴 때만 보던 쪽을 이어 간다.
  if (previousKind !== selectedResourceKind) resetResourceGalleryPages();
  const audioScroll = container.querySelector<HTMLElement>(".rm-audio-rows")?.scrollTop ?? 0;
  if (mounted?.kind === selectedResourceKind && mounted.audioActions
    && (selectedResourceKind === "music" || selectedResourceKind === "sound")) {
    const shell = container.querySelector<HTMLElement>(".rm-classic-shell");
    if (shell) {
      const panes = editor.render(selectedResourceKind, mounted.audioActions);
      if (shell.lastElementChild !== panes.commands) shell.lastElementChild?.replaceWith(panes.commands);
      if (mounted.profiles !== project.resourceProfiles || mounted.uploads !== uploadDependency) {
        refreshResourceWorkbenchCategories(container);
        mounted.profiles = project.resourceProfiles; mounted.uploads = uploadDependency;
      }
      return;
    }
  }
  disposeResourceWorkbench(container);
  clearChildren(container);
  const uploaded = Object.values(project.assets.uploaded);
  const kindSel = el("select", { dataset: { testid: "resource-kind-select" } }) as HTMLSelectElement;
  kindSel.className = "rm-hidden-kind-select";
  kindSel.tabIndex = -1;
  kindSel.setAttribute("aria-hidden", "true");
  for (const spec of RESOURCE_PROFILE_SPECS.filter((profile) => profile.media === "image")) {
    kindSel.append(el("option", { text: spec.label, attrs: { value: spec.kind } }));
  }
  kindSel.value = selectedResourceKind;
  kindSel.addEventListener("change", () => {
    const profile = RESOURCE_PROFILE_SPECS.find(spec => spec.kind === kindSel.value);
    if (profile) editor.selectKind(profile.kind);
  });

  const fileInput = document.createElement("input");
  const mediaRule = mediaImportRuleFor(selectedResourceKind);
  fileInput.type = "file";
  fileInput.accept = mediaRule?.accept ?? IMAGE_IMPORT_ACCEPT;
  fileInput.style.display = "none";
  fileInput.dataset.testid = "resource-file-input";
  // 칩셋은 여러 장을 한꺼번에 받는다 — RPG Maker MV/MZ 팩 시트 묶음이면 프리셋 타일셋 하나로 굽는다(mvPackImport).
  if (mediaRule === null && selectedResourceKind === "chipset") fileInput.multiple = true;
  const importOne = (file: File): void => {
    if (mediaRule !== null) {
      editor.request(() => importMediaResource(file, mediaRule, asset => editor.imported(asset)));
    } else {
      importImageResource(file, selectedResourceKind, container);
    }
  };
  // 한 번에 들어온 파일(선택·끌어놓기)을 모아 팩 시트와 나머지로 가른다.
  let pendingFiles: File[] = [];
  const onDropFile = (file: File): void => {
    pendingFiles.push(file);
    if (pendingFiles.length > 1) return;
    queueMicrotask(() => {
      const batch = pendingFiles;
      pendingFiles = [];
      const packSheets = mediaRule === null ? batch.filter((entry) => isKnownMvPackSheetName(entry.name)) : [];
      const rest = packSheets.length >= 3 ? batch.filter((entry) => !packSheets.includes(entry)) : batch;
      if (packSheets.length >= 3) {
        void importMvPackFiles(packSheets)
          .then(() => renderResourceManager(container))
          .catch((error: unknown) => toast(error instanceof Error ? error.message : "팩 가져오기 실패", "error"));
      }
      for (const entry of rest) importOne(entry);
    });
  };
  fileInput.addEventListener("change", () => {
    for (const file of Array.from(fileInput.files ?? [])) onDropFile(file);
    fileInput.value = "";
  });
  const onImport = (): void => editor.request(() => fileInput.click());

  const onImportUrl = async (url: string): Promise<void> => {
    try {
      const trimmed = url.trim();
      if (!trimmed) return;
      let parsed: URL | null = null;
      try { parsed = new URL(trimmed); } catch { parsed = null; }
      if (!parsed || (parsed.protocol !== "http:" && parsed.protocol !== "https:")) {
        toast("http 또는 https 주소만 가져올 수 있습니다", "error");
        return;
      }
      toast("URL에서 리소스를 다운로드하는 중...", "ok");
      const res = await fetch(trimmed);
      if (!res.ok) {
        toast(`다운로드 실패: HTTP ${res.status}`, "error");
        return;
      }
      const blob = await res.blob();
      const fileName = trimmed.split("/").pop()?.split("?")[0] || `imported_${Date.now()}`;
      const file = new File([blob], fileName, { type: blob.type });
      onDropFile(file);
    } catch {
      // 브라우저 예외 원문('Failed to fetch')은 영어라 그대로 보이지 않는다.
      toast("URL 가져오기 실패: 주소에 접근할 수 없습니다", "error");
    }
  };
  const audioActions: AudioActions = { import: onImport, delete: deleteUploadedAsset };
  renderResourceWorkbench(container, {
    categories: RESOURCE_MANAGER_CATEGORIES,
    selectedKind: selectedResourceKind,
    expressionView: expressionViews.has(container) && selectedResourceKind === "faceset",
    onSelectExpressions: () => {
      expressionViews.add(container);
      if (editor.kind === "faceset") renderResourceManager(container);
      else editor.selectKind("faceset");
    },
    profiles: project.resourceProfiles,
    uploaded,
    kindSelect: kindSel,
    fileInput,
    actions: {
      addTileset: addTilesetFromUpload,
      applyTileset: applyTilesetToCurrentMap,
      deleteAsset: deleteUploadedAsset,
    },
    ...(selectedResourceKind === "music" || selectedResourceKind === "sound"
      ? { audioPanes: editor.render(selectedResourceKind, audioActions) }
      : {}),
    onSelectKind: kind => {
      const wasExpressions = expressionViews.delete(container);
      if (kind === editor.kind && wasExpressions) renderResourceManager(container);
      else editor.selectKind(kind);
    },
    onImport,
    ...(recentAssetId === undefined ? {} : { recentAssetId }),
    onDropFile,
    folderExtensions: folderImportExtensions(selectedResourceKind),
    onImportUrl,
    onBrowseCreatorPage: () => openAssetSourceBrowser({
      onImportFile: (request) => importImageResource(request.file, "chipset", container, request),
      onImportPack: (files) => importMvPackFiles(files)
        .then(() => renderResourceManager(container))
        .catch((error: unknown) => toast(error instanceof Error ? error.message : "팩 가져오기 실패", "error")),
    }),
  });
  managerMounts.set(container, { kind: selectedResourceKind, profiles: project.resourceProfiles, uploads: uploadDependency,
    ...((selectedResourceKind === "music" || selectedResourceKind === "sound") ? { audioActions } : {}) });
  restoreResourceScroll(container.querySelector(".rm-category-list"), categoryScroll);
  if (previousKind === selectedResourceKind) {
    // 다시 만든 갤러리가 다른 쪽·거르기·검색 결과를 보이면(새로 가져온 그림 쪽으로 넘어간 경우 등) 예전 offset 은 다른 항목을 가리킨다.
    const rebuilt = container.querySelector<HTMLElement>('[data-testid="resource-entry-list"]');
    if (rebuilt && rebuilt.dataset.galleryView === entryView) restoreResourceScroll(rebuilt, entryScroll, entryView);
    restoreResourceScroll(container.querySelector(".rm-audio-rows"), audioScroll);
  }
  if (focused instanceof HTMLElement && container.contains(focused)) {
    focused.focus({ preventScroll: true });
  }
}

function restoreResourceScroll(node: Element | null, top: number, galleryView?: string): void {
  if (!(node instanceof HTMLElement) || top <= 0) return;
  const apply = (): void => {
    // 다음 프레임 전에 쪽을 넘기거나 검색하면 같은 상자가 다른 항목을 보인다 — 그때는 예전 offset 을 넣지 않는다.
    if (galleryView !== undefined && node.dataset.galleryView !== galleryView) return;
    if (node.isConnected && node.scrollTop < top - 1) node.scrollTop = top;
  };
  apply();
  if (typeof requestAnimationFrame === "function") requestAnimationFrame(apply);
}

function importImageResource(
  file: File,
  kind: ResourceKind,
  container: HTMLElement,
  choice?: { readonly tileSize: number | null; readonly rememberTileSize: (tileSize: 16 | 32 | 48) => void },
): void {
  const decision = decideImageImport({ fileName: file.name, mimeType: file.type, sizeBytes: file.size });
  if (!decision.ok) {
    toast(decision.message, "error");
    return;
  }
  const normalizeToPng = decision.normalizeToPng;

  const reader = new FileReader();
  reader.onload = () => {
    const rawDataUrl = String(reader.result);
    const urlDecision = decideImageDataUrl(rawDataUrl, { format: decision.format, normalizeToPng });
    if (!urlDecision.ok) {
      toast(urlDecision.message, "error");
      return;
    }
    void prepareImportedImageDataUrl(rawDataUrl, normalizeToPng || urlDecision.normalizeToPng).then(
      async ({ dataUrl, width, height }) => {
        const facesetPlan = kind === "faceset" ? planFacesetSheetSplit(width, height) : null;
        if (facesetPlan !== null) {
          void importFacesetSheetAsFaces(dataUrl, file.name, facesetPlan, container);
          return;
        }
        const preset = kind === "chipset" && choice?.tileSize != null && width % choice.tileSize === 0 && height % choice.tileSize === 0
          ? choice.tileSize
          : null;
        const selectedTileSize = kind === "chipset" ? (preset ?? await chooseChipsetTileSize(width, height)) : undefined;
        if (selectedTileSize === null) return;
        if (kind === "chipset" && (selectedTileSize === 16 || selectedTileSize === 32 || selectedTileSize === 48)) {
          choice?.rememberTileSize(selectedTileSize);
        }
        const result = selectedTileSize
          ? { ok: true as const, tileCount: (width / selectedTileSize) * (height / selectedTileSize) }
          : validateResourceDimensions(kind, width, height);
        if (!result.ok) {
          toast(formatImageImportDimensionError(result.message, width, height), "error");
          return;
        }
        const baseSpec = getResourceProfileSpec(kind);
        const spec = selectedTileSize ? { ...baseSpec, tileWidth: selectedTileSize, tileHeight: selectedTileSize } : baseSpec;
        const id = genId(`${kind}_img`);
        const asset = await uploadedAssetForImport({
          repository: projectRepository(),
          id,
          name: file.name.replace(/\.[^.]+$/, ""),
          kind,
          dataUrl,
          meta: {
            tileSize: spec.tileWidth,
            frames: result.tileCount,
            frameWidth: spec.tileWidth,
            frameHeight: spec.tileHeight,
            width,
            height,
          },
        });
        store.update((project) => {
          project.assets.uploaded[id] = asset;
          project.resourceProfiles.push({
            kind,
            name: asset.name,
            tileWidth: spec.tileWidth,
            tileHeight: spec.tileHeight,
            imageWidth: width,
            imageHeight: height,
            assetId: id,
          });
        });
        const animated = decision.format === "webp" || decision.format === "gif";
        const convertedNote =
          dataUrl !== rawDataUrl
            ? animated
              ? " (WebP·GIF→PNG 변환, 첫 프레임만)"
              : " (PNG로 변환)"
            : "";
        toast(`${spec.label} 가져오기 완료: ${width}x${height}${convertedNote}`, "ok");
        if (kind === "chipset") {
          const tileset = ensureTilesetFromUpload(asset);
          if (tileset.created) toast(`타일셋 추가됨: ${asset.name}`, "ok");
        }
        renderResourceManager(container, undefined, id);
      },
      (error: unknown) => {
        toast(error instanceof Error ? error.message : "이미지를 읽을 수 없습니다.", "error");
      }
    );
  };
  reader.onerror = () => toast("파일 읽기 실패", "error");
  reader.readAsDataURL(file);
}


async function importFacesetSheetAsFaces(
  dataUrl: string,
  fileName: string,
  plan: FacesetSheetSplitPlan,
  container: HTMLElement
): Promise<void> {
  const baseName = fileName.replace(/\.[^.]+$/, "");
  let slices: readonly string[];
  try {
    slices = await sliceFacesetSheetDataUrls(dataUrl, plan);
  } catch {
    toast("얼굴 시트를 나누지 못했습니다.", "error");
    return;
  }
  const baseId = genId("faceset_img");
  store.update((project) => {
    slices.forEach((slice, index) => {
      const id = `${baseId}-${faceCellSuffix(index)}`;
      project.assets.uploaded[id] = {
        id,
        name: `${baseName} 얼굴 ${index + 1}`,
        kind: "faceset",
        dataUrl: slice,
        meta: {
          tileSize: FACE_IMAGE_SIZE,
          frames: 1,
          frameWidth: FACE_IMAGE_SIZE,
          frameHeight: FACE_IMAGE_SIZE,
          width: FACE_IMAGE_SIZE,
          height: FACE_IMAGE_SIZE,
        },
      };
      project.resourceProfiles.push({
        kind: "faceset",
        name: `${baseName} 얼굴 ${index + 1}`,
        imageWidth: FACE_IMAGE_SIZE,
        imageHeight: FACE_IMAGE_SIZE,
        assetId: id,
      });
    });
  });
  toast(`얼굴 시트를 낱장 ${slices.length}장으로 나눠 등록했습니다.`, "ok");
  renderResourceManager(container, undefined, `${baseId}-${faceCellSuffix(0)}`);
}

function addTilesetFromUpload(asset: UploadedAsset): void {
  const result = ensureTilesetFromUpload(asset);
  toast(result.created ? `타일셋 추가됨: ${asset.name}` : `이미 추가된 타일셋: ${asset.name}`, "ok");
}

function applyTilesetToCurrentMap(asset: UploadedAsset): void {
  const result = ensureTilesetFromUpload(asset);
  setMapTileset(currentMapId(), result.id);
  toast(`현재 맵 타일 그림판 적용: ${asset.name}`, "ok");
}

function deleteUploadedAsset(asset: UploadedAsset): void {
  if (asset.kind === "music" || asset.kind === "sound") {
    deleteManagedAudioAsset(asset);
    return;
  }
  const blocker = uploadedResourceDeleteBlocker(asset.id);
  if (blocker) {
    toast(blocker, "error");
    return;
  }
  store.update((project) => {
    delete project.assets.uploaded[asset.id];
    project.resourceProfiles = project.resourceProfiles.filter((profile) => profile.assetId !== asset.id);
    // System2 칸은 삭제를 막지 않으므로 여기서 비운다 — 남기면 참조 검증이 프로젝트를 못 연다.
    if (project.system.battleSystemResourceId === asset.id) delete project.system.battleSystemResourceId;
  });
  toast(`업로드 리소스 삭제됨: ${asset.name}`, "ok");
}

function uploadedResourceDeleteBlocker(assetId: UploadedAsset["id"]): string | null {
  const project = store.getCurrent();
  const databaseBlocker = resourceReferenceMessage(assetId);
  if (databaseBlocker) return databaseBlocker;
  const tileset = Object.values(project.tilesets).find((candidate) => candidate.image.type === "uploaded" && candidate.image.id === assetId);
  if (!tileset) return null;
  if (Object.values(project.maps).some((map) => map.tilesetId === tileset.id)) {
    return "현재 맵 또는 다른 맵이 이 타일셋 리소스를 사용 중입니다.";
  }
  return "타일셋 목록이 이 업로드 리소스를 사용 중입니다.";
}

function ensureTilesetFromUpload(asset: UploadedAsset): TilesetEnsureResult {
  const existingId = uploadedTilesetIdForAsset(asset.id);
  if (existingId) return { id: existingId, created: false };
  const tileset = makeTilesetFromUpload(asset);
  store.update((project) => {
    project.tilesets[tileset.id] = tileset;
  });
  return { id: tileset.id, created: true };
}

function uploadedTilesetIdForAsset(assetId: UploadedAsset["id"]): TilesetDef["id"] | null {
  const project = store.getCurrent();
  const tileset = Object.values(project.tilesets).find((candidate) => {
    return candidate.image.type === "uploaded" && candidate.image.id === assetId;
  });
  return tileset?.id ?? null;
}

function currentMapId(): string {
  const project = store.getCurrent();
  return editorState.get().currentMapId ?? project.startMapId;
}

/** Both dimensions must contain whole tiles; the author chooses the source grid. */
function chooseChipsetTileSize(width: number, height: number): Promise<number | null> {
  const sizes = [16, 32, 48].filter(size => width >= size && height >= size && width % size === 0 && height % size === 0);
  if (!sizes.length) {
    toast("칩셋 이미지의 가로·세로는 선택할 타일 크기(16·32·48)의 배수여야 합니다.", "error");
    return Promise.resolve(null);
  }
  return new Promise(resolve => {
    let selected: number | null = null;
    openDialog("chipset-import-size", "타일 크기 선택", [
      el("p", { text: `${width}×${height}px 이미지에서 타일 한 칸의 크기를 선택하세요.` }),
    ], sizes.map(size => ({
      label: `${size}×${size}px (${width / size}열 × ${height / size}행)`,
      testid: `chipset-import-${size}`,
      action: () => { selected = size; },
    })), undefined, () => resolve(selected));
  });
}
