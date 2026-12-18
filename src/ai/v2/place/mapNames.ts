// 레거시 영문 id → 한국어 명사 추론 휴리스틱 제거. 맵 이름은 생성/편집 시 명시적으로 지정한다.
import type { Project } from "@/project/types";

/** 호환용 엔트리포인트 — 맵 이름을 휴리스틱으로 임의 치환하지 않고 빈 목록을 반환한다. */
export function humanizeMapNames(_project: Project): string[] {
  return [];
}
