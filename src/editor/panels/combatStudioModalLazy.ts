// editor/panels/combatStudioModalLazy.ts
// 상단 툴바 · 명령 팔레트 · 자료집 브리지에서 전투 스튜디오를 지연 로드하는 가벼운 입구.

import type { CombatStudioOpenRequest } from "./combatStudio/combatStudioState";

export function openCombatStudioModalLazy(request?: CombatStudioOpenRequest): void {
  void import("./combatStudioModal").then(({ openCombatStudioModal }) => {
    openCombatStudioModal(request);
  });
}
