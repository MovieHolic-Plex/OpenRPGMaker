/**
 * 캐릭터 초상(얼굴·흉상) 생성의 그림체. 프로젝트에 이미 있는 얼굴·흉상·칩·장르를 보고
 * 픽셀 페이스셋 계열과 페인티드/수채·애니 초상 계열을 고른다. 고정 셀 애니+#D9D9D9 한 줄에 묶지 않는다.
 */
import { findSharedPortrait, sharedPortraitRendering } from "@/assets/sharedPortraitAssets";
import type { CharacterAppearanceRecord, Project } from "@/project/types";

export type AppearanceArtStyle = "pixel" | "painted";

const PIXEL_ID = /(?:^|[^a-z0-9])(?:easyrpg-|oprn-charset-|rtp-|charset-actor|faceset-actor|faceset-people)/i;
const PAINTED_ID = /(?:shared-modern-|modern-(?:uni|suit|casual)|watercolor|painted|portrait)/i;
const PIXEL_PRESET = /(?:adventure-jrpg|jrpg|retro)/i;
const PAINTED_PRESET = /(?:story-cutscene|romance|modern|campus|slice|visual[\s-]?novel)/i;
const PIXEL_TILE = /(?:easyrpg|interior-fantasy|world-fantasy|chipset-fantasy|rtp)/i;
const PAINTED_TILE = /(?:modern_campus|modern-|campus|city-night|jp-city|contemporary)/i;

function idSignal(id: string | undefined): number {
  if (!id) return 0;
  const shared = findSharedPortrait(id);
  if (shared) return sharedPortraitRendering(id) === "smooth" ? 2 : -2;
  if (PAINTED_ID.test(id)) return 2;
  if (PIXEL_ID.test(id)) return -2;
  return 0;
}

const BUNDLED_PIXEL_ID = /(?:^|[^a-z0-9])(?:easyrpg-|oprn-charset-|rtp-|charset-actor|faceset-actor|faceset-people|generated-face-)/i;

function collectPortraitIds(project: Project): string[] {
  const ids: string[] = [];
  for (const actor of project.database.actors ?? []) {
    if (actor.faceResourceId) ids.push(actor.faceResourceId);
    if (actor.characterResourceId) ids.push(actor.characterResourceId);
  }
  for (const record of project.database.characterAppearances ?? []) {
    if (record.face?.resourceId) ids.push(record.face.resourceId);
    if (record.bust?.resourceId) ids.push(record.bust.resourceId);
    if (record.full?.resourceId) ids.push(record.full.resourceId);
    if (record.charset?.resourceId) ids.push(record.charset.resourceId);
    for (const map of [record.portraitExpressions?.face, record.portraitExpressions?.bust, record.portraitExpressions?.full]) {
      if (!map) continue;
      ids.push(...Object.values(map).filter((value): value is string => typeof value === "string"));
    }
  }
  for (const uploaded of Object.values(project.assets?.uploaded ?? {})) {
    if (uploaded?.kind === "faceset" || uploaded?.kind === "picture") ids.push(uploaded.id);
  }
  return ids;
}

/** 외형 칸·업로드·페인티드 초상은 그대로 세고, 씨앗에 깔린 기본 RTP 페이스/칩은 한 표만 준다. */
function portraitStyleSignal(project: Project): number {
  let score = 0;
  let bundledPixel = false;
  const seen = new Set<string>();
  const consider = (id: string | undefined) => {
    if (!id || seen.has(id)) return;
    seen.add(id);
    const sig = idSignal(id);
    if (!sig) return;
    if (sig < 0 && BUNDLED_PIXEL_ID.test(id)) {
      bundledPixel = true;
      return;
    }
    score += sig;
  };
  for (const record of project.database.characterAppearances ?? []) {
    consider(record.face?.resourceId);
    consider(record.bust?.resourceId);
    consider(record.full?.resourceId);
    consider(record.charset?.resourceId);
    for (const map of [record.portraitExpressions?.face, record.portraitExpressions?.bust, record.portraitExpressions?.full]) {
      if (!map) continue;
      for (const id of Object.values(map)) consider(id);
    }
  }
  for (const uploaded of Object.values(project.assets?.uploaded ?? {})) {
    if (uploaded?.kind === "faceset" || uploaded?.kind === "picture") consider(uploaded.id);
  }
  for (const actor of project.database.actors ?? []) {
    consider(actor.faceResourceId);
    consider(actor.characterResourceId);
  }
  if (bundledPixel) score -= 1;
  return Math.max(-4, Math.min(4, score));
}

function tilesetSignal(project: Project): number {
  let score = 0;
  for (const tileset of Object.values(project.tilesets ?? {})) {
    const id = `${(tileset as { id?: string }).id ?? ""} ${(tileset as { name?: string }).name ?? ""}`;
    if (PAINTED_TILE.test(id)) score += 2;
    if (PIXEL_TILE.test(id)) score -= 2;
  }
  return Math.max(-2, Math.min(2, score));
}

function genreSignal(project: Project): number {
  const genre = `${project.system?.genre ?? ""} ${project.gameDesignBrief?.presetId ?? ""}`;
  let score = 0;
  if (PAINTED_PRESET.test(genre)) score += 3;
  if (PIXEL_PRESET.test(genre)) score -= 3;
  return score;
}

/** 프로젝트가 이미 쓰는 초상·칩·장르로 그림체를 고른다. 동점이면 픽셀(JRPG 기본 페이스셋). */
export function inferAppearanceArtStyle(project: Project): AppearanceArtStyle {
  const score = genreSignal(project) + tilesetSignal(project) + portraitStyleSignal(project);
  return score > 0 ? "painted" : "pixel";
}

/**
 * 이 인물이 아닌, 같은 칸(얼굴 또는 흉상)의 기존 그림을 스타일 참고로 최대 두 장 고른다.
 * 정체성 참고(이 외형의 칩·얼굴·흉상)와 섞지 않기 위해 호출 쪽이 순서를 구분한다.
 */
export function collectAppearanceStyleExemplarIds(
  project: Project,
  record: Pick<CharacterAppearanceRecord, "id" | "face" | "bust" | "charset">,
  slot: "face" | "bust",
  limit = 2,
): string[] {
  const skip = new Set<string>([
    record.id,
    record.face?.resourceId ?? "",
    record.bust?.resourceId ?? "",
    record.charset?.resourceId ?? "",
  ].filter(Boolean));
  const found: string[] = [];
  const consider = (id: string | undefined) => {
    if (!id || skip.has(id) || found.includes(id)) return;
    // 씨앗에 깔린 기본 RTP/generated-face 배우 얼굴은 스타일 표본으로 쓰지 않는다.
    // (테스트·헤드리스에서 번들 이미지를 읽어 멈추고, 생성 인물 정체성을 다른 기본 배우에 끌어가기도 한다.)
    if (BUNDLED_PIXEL_ID.test(id)) return;
    found.push(id);
  };
  for (const other of project.database.characterAppearances ?? []) {
    if (other.id === record.id) continue;
    if (slot === "bust") consider(other.bust?.resourceId);
    else consider(other.face?.resourceId);
    if (found.length >= limit) return found;
  }
  for (const actor of project.database.actors ?? []) {
    if (actor.appearanceId === record.id) continue;
    if (slot === "face") consider(actor.faceResourceId);
    if (found.length >= limit) return found;
  }
  for (const uploaded of Object.values(project.assets?.uploaded ?? {})) {
    if (!uploaded) continue;
    if (slot === "face" && uploaded.kind === "faceset") consider(uploaded.id);
    if (slot === "bust" && uploaded.kind === "picture") consider(uploaded.id);
    if (found.length >= limit) return found;
  }
  return found;
}

export function defaultDialogueExpressions(): readonly string[] {
  return ["neutral", "happy", "sad", "angry", "surprised"];
}

/** 프로젝트에 표정 세트가 이미 쓰이면, 요청이 표정을 안 적어도 세트를 그리는 편이 맞다. */
export function projectUsesExpressionSets(project: Project): boolean {
  for (const record of project.database.characterAppearances ?? []) {
    const sets = record.portraitExpressions;
    if (!sets) continue;
    const count = [sets.face, sets.bust, sets.full].reduce((sum, map) => sum + (map ? Object.keys(map).length : 0), 0);
    if (count >= 2) return true;
  }
  let shared = 0;
  for (const id of collectPortraitIds(project)) {
    if (/expressions|expression-/i.test(id) || findSharedPortrait(id)) shared += 1;
    if (shared >= 3) return true;
  }
  return inferAppearanceArtStyle(project) === "painted";
}
