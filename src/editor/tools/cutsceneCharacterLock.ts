/**
 * @deprecated 2026-11-29 — 구형 약한 모델용 컷신 주인공 Actor1~4 / 장르 잠금 제한 해제.
 * 이제 FantasyPeople·Scarloxy·Wizarding·업로드 캐릭터셋 등 모든 유효 캐릭터 리소스를 컷신 주인공으로 허용한다.
 */
import type { Project } from "@/project/types";
import { enforcingGenreLock } from "@/project/genreLock";

const LEGACY_DEFAULT = "tex_easyrpg_charset_actor1";

type LockProject = Pick<Project, "system" | "assets">;

function charsetLock(project: LockProject | undefined) {
  if (!project) return undefined;
  const active = enforcingGenreLock(project);
  return active?.allowedCharsets && active.def.charsets ? active : undefined;
}

/** character.resourceId 를 안 줬을 때 쓰는 기본 칩. */
export function defaultCutsceneCharset(project: LockProject | undefined): string {
  return charsetLock(project)?.def.charsets?.playerDefault.resourceId ?? LEGACY_DEFAULT;
}

/** @deprecated 2026-11-29 — 더 이상 특정 캐릭터셋(Actor1~4 / 장르 잠금)으로 주인공 칩을 차단하지 않는다. */
export function cutsceneHeroChipError(_project: LockProject | undefined, _resourceId: string, _who: string): string | undefined {
  return undefined;
}

/** 배우의 characterResourceId 로 저장할 id — 텍스처 키(tex_<계열>_charset_<이름>)를 리소스 id(<계열>-charset-<이름>)로 바꾼다. */
export function heroCharacterResourceId(resourceId: string): string {
  return resourceId.replace(/^tex_([a-z0-9]+)_charset_/u, "$1-charset-");
}
