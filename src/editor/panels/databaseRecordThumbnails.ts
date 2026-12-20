import { applyCharsetFrameCrop } from "@/assets/charsetFrameCrop";
import { resolveAssetResourceUrl } from "@/assets/generatedAssetResourceResolver";
import { resolveEditorEnemyFieldChip } from "@/editor/panels/databaseEnemyFieldChipPreview";
import { isFieldBattleMode } from "@/project/battleMethod";
import { resolveActorAppearance } from "@/project/characterAppearances";
import type { DatabaseCollection } from "@/editor/databaseActions";
import type {
  ActorRecord,
  BattleAnimationRecord,
  BattleAnimationSheet,
  ClassRecord,
  DatabaseRecords,
  EnemyRecord,
  EquipmentRecord,
  ItemRecord,
  Project,
  SkillRecord,
  StateRecord,
  TroopRecord,
} from "@/project/types";
import { stateOntologyFor } from "@/project/ontology/databaseStateOntology";
import { el } from "@/util/dom";
import { applyMagentaChromaKey, applyAutoChromaKeyToBackground, isMagentaChromaKeyPixel } from "@/editor/panels/chromaKey";
import { retroSkillBadgeSheet } from "@/editor/panels/databaseSkillRetroStage";
import { buildSvgIcon, type SvgNodeSpec } from "@/editor/panels/tileToolbarIcons";
import { canvasPngDataUrl } from "@/util/canvasPngDataUrl";

const THUMB_SIZE = 32;
const DEFAULT_ANIMATION_SHEET: BattleAnimationSheet = { frameWidth: 96, frameHeight: 96, columns: 5 };
const BROKEN_IMAGE_ICON: readonly SvgNodeSpec[] = [
  { tag: "rect", attrs: { x: "3.5", y: "4.5", width: "15", height: "13", rx: "1.7" } },
  { tag: "circle", attrs: { cx: "8", cy: "8.5", r: "1.3" } },
  { tag: "path", attrs: { d: "M4.5 15l4-4 3 3 2-2 4 4" } },
  { tag: "path", attrs: { d: "M5 19 17 3" } },
];

export function recordListThumbnail(
  collection: DatabaseCollection,
  record: DatabaseRecords[DatabaseCollection][number],
  project: Project,
  size: number = THUMB_SIZE
): HTMLElement | null {
  // 손상된 size(0/음수/NaN)는 기존 32px 기본값으로 폴백한다.
  const thumbSize = Number.isFinite(size) && size > 0 ? size : THUMB_SIZE;
  switch (collection) {
    case "actors":
      return actorThumbnail(record as ActorRecord, project, thumbSize);
    case "enemies":
      return enemyThumbnail(record as EnemyRecord, project, thumbSize);
    case "items": {
      const item = record as ItemRecord;
      return imageThumbnail(item.iconResourceId ?? item.imageResourceId, project, `${item.name} 썸네일`, thumbSize);
    }
    case "equipment": {
      const equipment = record as EquipmentRecord;
      return imageThumbnail(equipment.iconResourceId ?? equipment.imageResourceId, project, `${equipment.name} 썸네일`, thumbSize);
    }
    case "skills":
      return skillAnimationThumbnail(record as SkillRecord, project, thumbSize);
    case "battleAnimations":
      return animationThumbnail(record as BattleAnimationRecord, project, thumbSize);
    case "classes":
      return classThumbnail(record as ClassRecord, project, thumbSize);
    case "troops":
      return troopThumbnail(record as TroopRecord, project, thumbSize);
    case "states":
      return stateThumbnail(record as StateRecord, project, thumbSize);
  }
}

function actorThumbnail(record: ActorRecord, project: Project, size: number): HTMLElement {
  const effective = resolveActorAppearance(project, record);
  const label = `${record.name} 얼굴`;
  const faceUrl = resolveAssetResourceUrl(effective.faceResourceId, { project });
  if (faceUrl) {
    // 얼굴 한 칸 = 파일 한 장이라 크롭이 없다 — 슬롯 크기에 맞춰 그림 한 장을 통째로 깐다.
    const slot = baseSlot("db-list-thumb-crop", label, size);
    slot.style.backgroundImage = `url("${faceUrl}")`;
    slot.style.backgroundPosition = "center";
    slot.style.backgroundSize = `${size}px ${size}px`;
    slot.append(loadProbe(faceUrl, slot, label));
    return slot;
  }
  if (effective.faceResourceId) return imageFailureSlot(label, size);

  // 초상화가 비어 있으면 깨진 이미지 아이콘 대신 해당 캐릭터의 걷기 1칸 크롭을 보여 준다.
  const charsetUrl = resolveAssetResourceUrl(effective.characterResourceId, { project });
  if (charsetUrl) {
    const slot = baseSlot("empty db-list-thumb-charset-fallback", `${record.name} 걷기 (초상화 미지정)`, size);
    const frame = el("span", { class: "db-list-thumb-charset-frame", attrs: { "aria-hidden": "true" } });
    const scale = Math.max(1, size / 36);
    applyCharsetFrameCrop(frame, charsetUrl, {
      characterIndex: effective.characterIndex ?? 0,
      direction: "down",
      pattern: 1,
    }, scale);
    slot.append(frame, loadProbe(charsetUrl, slot, `${record.name} 걷기`));
    return slot;
  }
  return emptySlot(size);
}

function enemyThumbnail(record: EnemyRecord, project: Project, size: number): HTMLElement {
  if (isFieldBattleMode(project)) {
    const resolved = resolveEditorEnemyFieldChip(project, record);
    if (resolved.sheetUrl && resolved.kind !== "derived-foe") {
      const slot = baseSlot("empty db-list-thumb-charset-fallback", `${record.name} 보행 칩셋`, size);
      const frame = el("span", { class: "db-list-thumb-charset-frame", attrs: { "aria-hidden": "true" } });
      const scale = Math.min(size / Math.max(1, resolved.cellWidth), size / Math.max(1, resolved.cellHeight));
      applyCharsetFrameCrop(
        frame,
        resolved.sheetUrl,
        { characterIndex: resolved.characterIndex, direction: "down", pattern: 1 },
        scale,
        {
          cellWidth: resolved.cellWidth,
          cellHeight: resolved.cellHeight,
          ...(resolved.sheetGrid ? { sheetGrid: resolved.sheetGrid } : {}),
        },
      );
      slot.append(frame, loadProbe(resolved.sheetUrl, slot, `${record.name} 보행 칩셋`));
      return slot;
    }
  }
  // 색조는 전투가 읽지 않으므로(2026-10-02) 미리보기도 원래 색으로 그린다.
  return imageThumbnail(record.monsterResourceId, project, `${record.name} 썸네일`, size, { trimContain: true });
}

function classThumbnail(record: ClassRecord, project: Project, size: number): HTMLElement {
  const actor = project.database.actors.find((entry) => entry.classId === record.id);
  if (actor?.faceResourceId) return actorThumbnail(actor, project, size);
  if (record.animationId) {
    const animation = project.database.battleAnimations.find((entry) => entry.id === record.animationId);
    if (animation) return animationThumbnail(animation, project, size);
  }
  return emptySlot(size);
}

function troopThumbnail(record: TroopRecord, project: Project, size: number): HTMLElement {
  const firstMemberId = record.members?.[0]?.enemyId ?? record.enemyIds?.[0];
  const enemy = firstMemberId ? project.database.enemies.find((entry) => entry.id === firstMemberId) : undefined;
  if (enemy && (enemy.monsterResourceId || isFieldBattleMode(project))) return enemyThumbnail(enemy, project, size);
  return imageThumbnail(record.previewBackgroundResourceId, project, `${record.name} 배경`, size);
}

function stateThumbnail(record: StateRecord, project: Project, size: number): HTMLElement {
  if (record.iconResourceId && resolveAssetResourceUrl(record.iconResourceId, { project })) {
    const image = imageThumbnail(record.iconResourceId, project, `${record.name} 아이콘`, size);
    image.classList.add("db-list-thumb-state");
    return image;
  }
  const ontology = stateOntologyFor(record.id, record.name);
  const slot = baseSlot("db-list-thumb-state", `${record.name} 상태 색`, size);
  slot.style.backgroundColor = ontology.colorHex;
  slot.title = ontology.color;
  const mark = record.name.trim().slice(0, 1);
  if (mark) slot.append(el("span", { class: "db-state-mark", attrs: { "aria-hidden": "true" }, text: mark }));
  return slot;
}

function skillAnimationThumbnail(record: SkillRecord, project: Project, size: number): HTMLElement {
  if (record.iconResourceId && resolveAssetResourceUrl(record.iconResourceId, { project })) {
    return imageThumbnail(record.iconResourceId, project, `${record.name} 아이콘`, size);
  }
  const retro = retroSkillBadgeSheet(record, project.database.skillChoreographies);
  if (retro) {
    const label = `${record.name} 도트 연출`;
    const slot = baseSlot("db-list-thumb-crop db-list-thumb-skill-retro", label, size);
    slot.style.backgroundImage = `url("${retro.url}")`;
    slot.style.backgroundSize = `${retro.frames * size}px ${size}px`;
    slot.style.backgroundPosition = `-${retro.cell * size}px 0px`;
    slot.append(loadProbe(retro.url, slot, label));
    return slot;
  }
  const animation = record.animationId
    ? project.database.battleAnimations.find((entry) => entry.id === record.animationId)
    : undefined;
  return animation ? animationThumbnail(animation, project, size) : emptySlot(size);
}

function representativeAnimationPattern(record: BattleAnimationRecord): number {
  const frames = record.frames;
  if (Array.isArray(frames) && frames.length > 0) {
    const mid = Math.floor(frames.length * 0.4);
    for (let offset = 0; offset < frames.length; offset += 1) {
      const idx = (mid + offset) % frames.length;
      const cell = frames[idx]?.cells?.find((entry) => Number.isFinite(entry.pattern) && entry.pattern >= 0);
      if (cell) return cell.pattern;
    }
  }
  return 0;
}

function animationThumbnail(record: BattleAnimationRecord, project: Project, size: number): HTMLElement {
  const label = `${record.name} 애니메이션`;
  const url = resolveAssetResourceUrl(record.resourceId, { project });
  if (!url) return record.resourceId ? imageFailureSlot(label, size) : emptySlot(size);
  const slot = baseSlot("db-list-thumb-crop db-list-thumb-animation", label, size);
  applyAnimationPatternCrop(slot, record.sheet ?? DEFAULT_ANIMATION_SHEET, representativeAnimationPattern(record), url, size);
  slot.append(loadProbe(url, slot, label));
  return slot;
}

const trimmedThumbCache = new Map<string, string>();
const trimmedThumbInflight = new Map<string, Promise<string>>();
const TRIMMED_THUMB_CACHE_MAX = 256;

function applyTrimmedContainThumbnail(image: HTMLImageElement, size: number): void {
  const sourceUrl = image.getAttribute("src") ?? "";
  if (!sourceUrl || typeof document === "undefined") return;
  const cacheKey = `${size}|${sourceUrl}`;
  const cached = trimmedThumbCache.get(cacheKey);
  if (cached !== undefined) {
    if (cached !== sourceUrl) image.src = cached;
    return;
  }
  const run = (): void => {
    if (image.dataset.trimContainDone === "true") return;
    const ready = trimmedThumbCache.get(cacheKey);
    if (ready !== undefined) {
      image.dataset.trimContainDone = "true";
      if (ready !== sourceUrl) image.src = ready;
      return;
    }
    const inflight = trimmedThumbInflight.get(cacheKey);
    if (inflight) {
      void inflight.then((url) => {
        image.dataset.trimContainDone = "true";
        if (url !== sourceUrl) image.src = url;
      });
      return;
    }
    const w = image.naturalWidth;
    const h = image.naturalHeight;
    if (w <= 0 || h <= 0) return;
    const srcCanvas = document.createElement("canvas");
    srcCanvas.width = w;
    srcCanvas.height = h;
    const srcCtx = srcCanvas.getContext("2d", { willReadFrequently: true });
    if (!srcCtx) return;
    srcCtx.drawImage(image, 0, 0);
    let data: ImageData;
    try {
      data = srcCtx.getImageData(0, 0, w, h);
    } catch {
      return;
    }
    const px = data.data;
    let minX = w;
    let minY = h;
    let maxX = -1;
    let maxY = -1;
    let keyed = false;
    for (let y = 0; y < h; y += 1) {
      for (let x = 0; x < w; x += 1) {
        const i = (y * w + x) * 4;
        const a = px[i + 3] ?? 0;
        if (a <= 8) continue;
        if (isMagentaChromaKeyPixel(px[i] ?? 0, px[i + 1] ?? 0, px[i + 2] ?? 0)) {
          px[i + 3] = 0;
          keyed = true;
          continue;
        }
        if (x < minX) minX = x;
        if (y < minY) minY = y;
        if (x > maxX) maxX = x;
        if (y > maxY) maxY = y;
      }
    }
    if (maxX < minX || maxY < minY) {
      image.dataset.trimContainDone = "true";
      return;
    }
    const bw = maxX - minX + 1;
    const bh = maxY - minY + 1;
    if (!keyed && bw >= w * 0.88 && bh >= h * 0.88) {
      trimmedThumbCache.set(cacheKey, sourceUrl);
      image.dataset.trimContainDone = "true";
      return;
    }
    if (keyed) srcCtx.putImageData(data, 0, 0);
    const outSide = Math.max(64, size * 2);
    const pad = Math.max(2, Math.round(outSide * 0.06));
    const inner = outSide - pad * 2;
    const scale = Math.min(inner / bw, inner / bh);
    const drawW = Math.max(1, Math.round(bw * scale));
    const drawH = Math.max(1, Math.round(bh * scale));
    const drawX = Math.floor((outSide - drawW) / 2);
    const drawY = Math.floor((outSide - drawH) / 2);
    const outCanvas = document.createElement("canvas");
    outCanvas.width = outSide;
    outCanvas.height = outSide;
    const outCtx = outCanvas.getContext("2d");
    if (!outCtx) return;
    outCtx.imageSmoothingEnabled = false;
    outCtx.drawImage(srcCanvas, minX, minY, bw, bh, drawX, drawY, drawW, drawH);
    let resolveEncoded: (url: string) => void = () => {};
    const encoded = new Promise<string>((resolve) => { resolveEncoded = resolve; });
    trimmedThumbInflight.set(cacheKey, encoded);
    void canvasPngDataUrl(outCanvas).then((dataUrl) => {
      if (trimmedThumbCache.size >= TRIMMED_THUMB_CACHE_MAX) {
        const oldest = trimmedThumbCache.keys().next();
        if (!oldest.done) trimmedThumbCache.delete(oldest.value);
      }
      trimmedThumbCache.set(cacheKey, dataUrl);
      trimmedThumbInflight.delete(cacheKey);
      resolveEncoded(dataUrl);
      image.dataset.trimContainDone = "true";
      image.src = dataUrl;
    }).catch(() => {
      trimmedThumbInflight.delete(cacheKey);
      resolveEncoded(sourceUrl);
    });
  };
  if (image.complete && image.naturalWidth > 0) run();
  else image.addEventListener("load", run, { once: true });
}

// 이미지 썸네일은 <img> 가 슬롯(32px/갤러리 48px)을 CSS 100% 로 채우므로 JS 크롭 계산이
// 필요 없다 — size 파라미터는 호출부 계약(recordListThumbnail 시그니처)을 위해 받는다.
export function imageThumbnail(
  resourceId: string | undefined,
  project: Project,
  alt: string,
  size: number,
  options?: { readonly trimContain?: boolean }
): HTMLElement {
  const url = resolveAssetResourceUrl(resourceId, { project });
  if (!url) return resourceId ? imageFailureSlot(alt, size) : emptySlot(size);
  const slot = baseSlot("db-list-thumb-image", alt, size);
  const image = el("img", { attrs: { alt, src: url, width: String(size), height: String(size) } });
  image.style.objectFit = "contain";
  image.style.objectPosition = "center";
  image.addEventListener("error", () => markDatabaseImageFailed(slot, alt), { once: true });
  // Equipment icons + enemy battlers are authored with #FF00FF chroma key.
  if (image instanceof HTMLImageElement) {
    if (options?.trimContain) applyTrimmedContainThumbnail(image, size);
    else applyMagentaChromaKey(image);
  }
  slot.append(image);
  return slot;
}

function baseSlot(extraClass: string, label: string, size: number): HTMLElement {
  const slot = el("span", {
    class: `db-list-thumb ${extraClass}`,
    attrs: { "aria-label": label, role: "img" },
  });
  declareMinimumImageSize(slot, size, size);
  return slot;
}

function emptySlot(size: number): HTMLElement {
  const slot = baseSlot("empty db-image-placeholder", "이미지 없음", size);
  slot.setAttribute("aria-hidden", "true");
  slot.removeAttribute("aria-label");
  slot.removeAttribute("role");
  slot.append(databaseBrokenImageIcon());
  return slot;
}

function imageFailureSlot(label: string, size: number): HTMLElement {
  const slot = baseSlot("", label, size);
  markDatabaseImageFailed(slot, label);
  return slot;
}

function loadProbe(url: string, slot: HTMLElement, label: string): HTMLElement {
  const probe = el("img", {
    class: "db-list-thumb-probe",
    attrs: { alt: "", "aria-hidden": "true", src: url, width: "1", height: "1" },
  });
  probe.addEventListener("error", () => markDatabaseImageFailed(slot, label), { once: true });
  return probe;
}

export function markDatabaseImageFailed(surface: HTMLElement, label: string): void {
  surface.classList.remove("empty");
  surface.classList.add("db-image-placeholder", "db-image-load-failed");
  surface.style.backgroundImage = "";
  surface.replaceChildren(databaseBrokenImageIcon(), el("span", { class: "db-image-placeholder-label", text: label }));
  surface.setAttribute("aria-label", `${label} 이미지 불러오기 실패`);
  surface.setAttribute("role", "img");
  surface.setAttribute("title", `${label} 이미지 불러오기 실패`);
}

export function databaseImageFailurePlaceholder(
  className: string,
  label: string,
  width: number,
  height: number,
): HTMLElement {
  const surface = el("span", { class: className });
  declareMinimumImageSize(surface, width, height);
  markDatabaseImageFailed(surface, label);
  return surface;
}

function databaseBrokenImageIcon(): SVGSVGElement {
  const icon = buildSvgIcon(BROKEN_IMAGE_ICON);
  icon.classList.add("db-image-placeholder-icon");
  return icon;
}

function declareMinimumImageSize(surface: HTMLElement, width: number, height: number): void {
  surface.style.minWidth = `${Math.max(1, width)}px`;
  surface.style.minHeight = `${Math.max(1, height)}px`;
}

function applyAnimationPatternCrop(
  element: HTMLElement,
  sheet: BattleAnimationSheet,
  pattern: number,
  url: string,
  size: number
): void {
  const columns = Math.max(1, sheet.columns);
  const column = pattern % columns;
  const row = Math.floor(pattern / columns);
  const scale = size / Math.max(1, sheet.frameWidth);
  element.style.backgroundImage = `url("${url}")`;
  element.style.backgroundPosition = `-${column * sheet.frameWidth * scale}px -${row * sheet.frameHeight * scale}px`;
  element.style.backgroundSize = `${columns * sheet.frameWidth * scale}px auto`;
  // 단색 배경 시트 자동 키아웃. 투명 PNG 면 no-op.
  applyAutoChromaKeyToBackground(element, url);
}
