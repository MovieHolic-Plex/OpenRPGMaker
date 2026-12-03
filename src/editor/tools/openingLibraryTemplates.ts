// 60종 2D 게임 오프닝 라이브러리 통합 엔트리 (15~60번 46종 + 1~14번 코어 = 총 60종)
import type { Project } from "@/project/types";
import type { ExtendedTemplateResult } from "./openingExtendedTemplates";
import { buildLibraryPart1, LIBRARY_PART1_TEMPLATES, type LibraryPart1Template, type LibraryShotInput } from "./openingLibraryPart1";
import { buildLibraryPart2, LIBRARY_PART2_TEMPLATES, type LibraryPart2Template } from "./openingLibraryPart2";

export const LIBRARY_DIRECTOR_TEMPLATES = [
  ...LIBRARY_PART1_TEMPLATES,
  ...LIBRARY_PART2_TEMPLATES,
] as const;
export type LibraryDirectorTemplate = LibraryPart1Template | LibraryPart2Template;

export function isLibraryDirectorTemplate(template: string): template is LibraryDirectorTemplate {
  return (LIBRARY_DIRECTOR_TEMPLATES as readonly string[]).includes(template);
}

export function buildLibraryDirectorTemplate(
  project: Project,
  input: LibraryShotInput,
  durationMs: number,
  beatMs: number,
): ExtendedTemplateResult {
  const result = buildLibraryPart1(project, input, durationMs, beatMs)
    ?? buildLibraryPart2(project, input, durationMs, beatMs);
  if (!result) {
    throw new Error(`알 수 없는 라이브러리 오프닝 템플릿: ${input.template}`);
  }
  return result;
}
