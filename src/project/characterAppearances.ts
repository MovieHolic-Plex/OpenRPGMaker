import { charsetFrameIndex, decodeCharsetFrameIndex } from "@/assets/easyrpgRtp";
import { reconcileFaceWithCharset, reviewedFaceIdForCharset } from "@/assets/reviewedCharsetFaces";
import { dialogueFaceForEmotion, findSharedPortrait, sharedPortraitId } from "@/assets/sharedPortraitAssets";
import { nestedCommandLists } from "./authoredCommandIndex";
import type { ActorRecord, CharacterAppearanceRecord, Command, EventPageGraphic, FaceGraphic, Project } from "./types";

export function getCharacterAppearance(project: Pick<Project, "database">, appearanceId: string | undefined): CharacterAppearanceRecord | undefined {
  return appearanceId === undefined ? undefined : project.database.characterAppearances?.find((record) => record.id === appearanceId);
}

/** 텍스처 키/리소스 id + 슬롯 번호에 1:1 묶인 프로젝트 외형 레코드(스토어 캐릭터 팩·char-gen-v2·공방 캐릭터). */
export function findAppearanceForCharset(
  project: Pick<Project, "database"> | undefined,
  textureKeyOrId: string | undefined,
  characterIndex = 0,
): CharacterAppearanceRecord | undefined {
  if (!project || !textureKeyOrId) return undefined;
  const list = project.database.characterAppearances;
  if (!list?.length) return undefined;
  const trimmed = textureKeyOrId.trim();
  const normalized = trimmed.toLowerCase().replace(/^tex[-_]/u, "").replace(/_/gu, "-");
  return list.find((record) => {
    const cs = record.charset;
    if (!cs || (cs.characterIndex ?? 0) !== characterIndex) return false;
    if (cs.resourceId === trimmed) return true;
    return cs.resourceId.toLowerCase().replace(/^tex[-_]/u, "").replace(/_/gu, "-") === normalized;
  });
}

/** 외형 레코드에서 대표 초상(face/bust/full) 하나를 고른다. prefer:'bust'는 대화창 흉상 우선, 'face'는 얼굴 우선. */
export function appearancePrimaryPortrait(
  appearance: CharacterAppearanceRecord | undefined,
  prefer: "face" | "bust" | "full" = "face",
): { readonly resourceId: string; readonly mode: "face" | "bust" | "full" } | undefined {
  if (!appearance) return undefined;
  const faceId = appearance.face?.resourceId ?? appearance.portraitExpressions?.face?.base ?? appearance.portraitExpressions?.face?.neutral;
  const bustId = appearance.bust?.resourceId ?? appearance.portraitExpressions?.bust?.base ?? appearance.portraitExpressions?.bust?.neutral;
  const fullId = appearance.full?.resourceId ?? appearance.portraitExpressions?.full?.base ?? appearance.portraitExpressions?.full?.neutral;
  const order: readonly (readonly ["face" | "bust" | "full", string | undefined])[] =
    prefer === "bust"
      ? [["bust", bustId], ["face", faceId], ["full", fullId]]
      : prefer === "full"
        ? [["full", fullId], ["bust", bustId], ["face", faceId]]
        : [["face", faceId], ["bust", bustId], ["full", fullId]];
  for (const [mode, resourceId] of order) {
    if (resourceId) return { resourceId, mode };
  }
  return undefined;
}

/** 프로젝트 외형 레코드의 얼굴/초상 id → 같은 인물의 흉상 기본 그림(없으면 undefined). */
export function appearanceBustForFace(
  project: Pick<Project, "database"> | undefined,
  faceResourceId: string | undefined,
): string | undefined {
  if (!project || !faceResourceId) return undefined;
  for (const record of project.database.characterAppearances ?? []) {
    const bustId = record.bust?.resourceId ?? record.portraitExpressions?.bust?.base ?? record.portraitExpressions?.bust?.neutral;
    if (!bustId) continue;
    if (record.face?.resourceId === faceResourceId || record.bust?.resourceId === faceResourceId || record.full?.resourceId === faceResourceId) {
      return bustId;
    }
    const sets = record.portraitExpressions;
    if (sets) {
      for (const map of [sets.face, sets.bust, sets.full]) {
        if (map && Object.values(map).includes(faceResourceId)) return bustId;
      }
    }
  }
  return undefined;
}

/** 프로젝트 외형 레코드에 등록된 초상 리소스의 표시 모드(face/bust/full). 파일명에 -bust/-full 이 없어도 정확히 판정한다. */
export function appearancePresentationForResource(
  project: Pick<Project, "database"> | undefined,
  resourceId: string | undefined,
): "face" | "bust" | "full" | undefined {
  if (!project || !resourceId) return undefined;
  for (const record of project.database.characterAppearances ?? []) {
    if (record.full?.resourceId === resourceId || (record.portraitExpressions?.full && Object.values(record.portraitExpressions.full).includes(resourceId))) {
      return "full";
    }
    if (record.bust?.resourceId === resourceId || (record.portraitExpressions?.bust && Object.values(record.portraitExpressions.bust).includes(resourceId))) {
      return "bust";
    }
    if (record.face?.resourceId === resourceId || (record.portraitExpressions?.face && Object.values(record.portraitExpressions.face).includes(resourceId))) {
      return "face";
    }
  }
  return undefined;
}

/** 프로젝트 외형 레코드에서 AI 도구(list_npc_graphics)에 보여 줄 초상 후보 목록. */
export function appearancePortraitOptions(
  appearance: CharacterAppearanceRecord,
): { readonly mode: "face" | "bust" | "full"; readonly resourceId: string; readonly note?: string }[] {
  const out: { readonly mode: "face" | "bust" | "full"; readonly resourceId: string; readonly note?: string }[] = [];
  const seen = new Set<string>();
  const add = (mode: "face" | "bust" | "full", resourceId: string | undefined, exprCount: number) => {
    if (!resourceId || seen.has(resourceId)) return;
    seen.add(resourceId);
    const note = exprCount > 1 ? `프로젝트 외형(${mode} 표정 ${exprCount}종)` : "프로젝트 외형";
    out.push({ mode, resourceId, note });
  };
  const faceExprs = Object.keys(appearance.portraitExpressions?.face ?? {}).length;
  const bustExprs = Object.keys(appearance.portraitExpressions?.bust ?? {}).length;
  const fullExprs = Object.keys(appearance.portraitExpressions?.full ?? {}).length;
  add("face", appearance.face?.resourceId ?? appearance.portraitExpressions?.face?.base, faceExprs);
  add("bust", appearance.bust?.resourceId ?? appearance.portraitExpressions?.bust?.base, bustExprs);
  add("full", appearance.full?.resourceId ?? appearance.portraitExpressions?.full?.base, fullExprs);
  return out;
}

/**
 * 외형에 흉상·전신·얼굴 칸이 비어 있어도 걷기 칩의 검토된 짝이 공용 흉상·전신이면 그 인물의 그림을 돌려준다.
 * 현대 연애 인물 칩 12종이 이 경우다(48px 얼굴이 없고 대응표가 흉상 base 를 짝으로 잇는다, 2026-10-16) —
 * 칩만 고른 외형 레코드에도 같은 인물의 흉상·전신이 따라온다. 얼굴이 낱장인 판타지 칩에는 영향이 없다.
 */
function pairedPortraitSlot(appearance: CharacterAppearanceRecord | undefined, mode: "bust" | "full"): { readonly resourceId: string } | undefined {
  const charset = appearance?.charset;
  if (!charset) return undefined;
  const paired = findSharedPortrait(reviewedFaceIdForCharset(charset.resourceId, charset.characterIndex));
  if (!paired) return undefined;
  const id = sharedPortraitId(paired.setId, mode, "base");
  return findSharedPortrait(id) ? { resourceId: id } : undefined;
}

/**
 * 외형의 표정별 초상(portraitExpressions, 스토어 캐릭터 팩·업로드 그림). resourceId 가 어느 외형의 어느 모양(흉상·전신)
 * 표정인지 찾아 같은 모양(또는 mode)의 emotion 그림을 돌려준다. 그 표정이 없으면 base, 짝이 없으면 undefined.
 */
export function appearancePortraitForEmotion(
  project: Pick<Project, "database">,
  resourceId: string | undefined,
  emotion: string | undefined,
  mode?: "bust" | "full",
): string | undefined {
  if (!resourceId) return undefined;
  for (const record of project.database.characterAppearances ?? []) {
    const sets = record.portraitExpressions;
    if (!sets) continue;
    for (const from of ["face", "bust", "full"] as const) {
      const map = sets[from];
      if (!map || !Object.values(map).includes(resourceId)) continue;
      const preferred = mode === "bust" || mode === "full" ? (sets[mode] ?? map) : (from === "face" ? map : sets[mode ?? from] ?? map);
      const target = preferred ?? map;
      return (emotion ? target[emotion] : undefined) ?? target.base ?? target.neutral ?? resourceId;
    }
  }
  return undefined;
}

/** 줄 표정 → 그림. 공용 초상은 세트 규칙(dialogueFaceForEmotion), 업로드 초상은 외형의 표정 짝을 따른다. */
export function faceForDialogueEmotion(
  project: Pick<Project, "database">,
  baseResourceId: string | undefined,
  emotion: string | undefined,
  profileFace: string | undefined,
): string | undefined {
  if (!profileFace && !findSharedPortrait(baseResourceId)) {
    const paired = appearancePortraitForEmotion(project, baseResourceId, emotion);
    if (paired) return paired;
  }
  return dialogueFaceForEmotion(baseResourceId, emotion, profileFace);
}

export function isAppearanceExpressionResource(
  project: Pick<Project, "database"> | undefined,
  appearanceId: string | undefined,
  resourceId: string | undefined,
): boolean {
  const id = resourceId?.trim();
  if (!project || !appearanceId || !id) return false;
  const appearance = getCharacterAppearance(project, appearanceId);
  const sets = appearance?.portraitExpressions;
  if (!sets) return false;
  for (const mode of ["face", "bust", "full"] as const) {
    const map = sets[mode];
    if (map && Object.values(map).includes(id)) return true;
  }
  return false;
}

export function resolveAppearancePortrait(
  project: Project,
  appearanceId: string | undefined,
  presentation: "face" | "bust" | "full",
  expression?: string,
): FaceGraphic | undefined {
  const appearance = getCharacterAppearance(project, appearanceId);
  const exprKey = expression?.trim();
  if (exprKey && appearance?.portraitExpressions) {
    const order: readonly ("full" | "bust" | "face")[] =
      presentation === "full" ? ["full", "bust", "face"]
      : presentation === "bust" ? ["bust", "face", "full"]
      : ["face", "bust", "full"];
    for (const mode of order) {
      const resourceId = appearance.portraitExpressions[mode]?.[exprKey];
      if (resourceId) {
        return {
          resourceId,
          presentation: mode,
          position: "left",
          flipHorizontally: false,
        };
      }
    }
  }
  // 전신 → 흉상 → 얼굴 순으로 내려간다. 표시 방식은 실제로 고른 칸을 따른다.
  // 칸이 비었으면 걷기 칩의 짝 초상(pairedPortraitSlot)이 그 자리를 채운다 — 얼굴 요청에도 흉상이 대신 선다(짝에 얼굴 낱장이 없으므로).
  const full = presentation === "full" ? appearance?.full ?? pairedPortraitSlot(appearance, "full") : undefined;
  const bust = presentation !== "face" ? appearance?.bust : undefined;
  const slot = full ?? bust ?? appearance?.face;
  const paired = slot ? undefined : pairedPortraitSlot(appearance, "bust");
  const chosen = slot ?? paired;
  if (!chosen) return undefined;
  const portraitMode = full ? "full" : bust || paired ? "bust" : "face";
  return {
    resourceId: chosen.resourceId,
    presentation: portraitMode,
    position: "left",
    flipHorizontally: false,
  };
}

/** Effective runtime projection; the authored legacy fields are never changed. */
export function resolveActorAppearance(project: Project, actor: ActorRecord): ActorRecord {
  const appearance = getCharacterAppearance(project, actor.appearanceId);
  if (!appearance) return actor;
  const resolved: ActorRecord = {
    ...actor,
    ...(appearance.charset ? {
      characterResourceId: appearance.charset.resourceId,
      characterIndex: appearance.charset.characterIndex,
    } : {}),
  };
  if (appearance.face) {
    resolved.faceResourceId = appearance.face.resourceId;
  } else if (appearance.charset) {
    if (actor.faceResourceId) {
      const checked = reconcileFaceWithCharset(actor.faceResourceId, appearance.charset.resourceId, appearance.charset.characterIndex);
      if (checked.faceResourceId) resolved.faceResourceId = checked.faceResourceId;
      else delete resolved.faceResourceId;
    } else {
      const paired = reviewedFaceIdForCharset(appearance.charset.resourceId, appearance.charset.characterIndex);
      if (paired) resolved.faceResourceId = paired;
      else delete resolved.faceResourceId;
    }
  }
  return resolved;
}

export function resolveEventAppearanceGraphic(project: Pick<Project, "database" | "assets">, graphic: EventPageGraphic): EventPageGraphic {
  const charset = getCharacterAppearance(project, graphic.appearanceId)?.charset;
  if (!charset) return graphic;
  return {
    ...graphic,
    sprite: { type: project.assets.uploaded[charset.resourceId] ? "uploaded" : "bundled", id: charset.resourceId },
    pattern: charsetFrameIndex({
      characterIndex: charset.characterIndex,
      direction: graphic.direction ?? "down",
      pattern: graphic.pattern === undefined ? 1 : decodeCharsetFrameIndex(graphic.pattern).pattern,
    }),
  };
}

export interface AppearanceUsage {
  readonly kind: "actor" | "event" | "command";
  readonly label: string;
}

export function listAppearanceUsages(project: Project, appearanceId: string): readonly AppearanceUsage[] {
  const usages: AppearanceUsage[] = [];
  const visit = (commands: readonly Command[], label: string): void => {
    for (const command of commands) {
      if (command.kind === "changeFace" && command.appearanceId === appearanceId) usages.push({ kind: "command", label });
      for (const branch of nestedCommandLists(command)) visit(branch, label);
    }
  };
  for (const actor of project.database.actors) {
    if (actor.appearanceId === appearanceId) usages.push({ kind: "actor", label: actor.name });
  }
  for (const map of Object.values(project.maps)) {
    for (const event of map.events) {
      visit(event.commands, `${map.name} / ${event.id}`);
      for (const page of event.pages ?? []) {
        const label = `${map.name} / ${event.id} / ${page.name || page.id}`;
        if (page.graphic.appearanceId === appearanceId) usages.push({ kind: "event", label });
        visit(page.commands, label);
      }
    }
  }
  for (const event of project.commonEvents) visit(event.commands, event.name);
  for (const troop of project.database.troops) {
    for (const page of troop.battleEventPages) visit(page.commands, `${troop.name} / ${page.id}`);
  }
  return usages;
}
