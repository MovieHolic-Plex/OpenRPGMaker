// 청사진 단계 이벤트 이름이 사람인가 — 「엘라 교수」「사서」「주모」「포졸」이 그림 없는 반짝이 칸으로 지어졌다(2026-10-28 standin
// joseon·magic). 사람이면 공용 캐릭터 칩에서 결정적으로 하나 골라 붙인다(pickPersonGraphic — place_npc 와 같은 고르기).
// 직함·호칭 낱말로만 판정한다(이름 낱말만으로는 사물과 구별이 안 된다). 석상·초상화처럼 사람 모양 사물은 사람이 아니다.
// 「여관」은 장소 낱말이다 — 「여관 장부」가 사람 칩(보라 옷 손님)으로 지어져 시작 문 바로 위에 섰다(2026-10-29 vm4 terra mystery major). 여관 주인·여관지기만 사람.
import { charsetFrameIndex } from "@/assets/easyrpgRtp";
import type { GameMap, Project } from "@/project/types";
import { personKey, pickPersonGraphic } from "../place/people";

export const isPersonName = (_name: string | undefined): boolean => false;

/** 사람 이름 이벤트에 붙일 칩 그림(아래를 본 서 있는 자세). 못 고르면 undefined. */
export function personGraphicFor(project: Project, map: GameMap, name: string, looks?: string): { graphic: Record<string, unknown>; label: string } | undefined {
  // 같은 이름의 사람이 게임 어디엔가 이미 서 있으면 그 모습 그대로(한 사람이 장소마다 다른 얼굴이 되지 않게).
  const wanted = name.trim();
  for (const other of Object.values(project.maps)) for (const ev of other.events ?? []) {
    if (personKey(ev.name) !== personKey(wanted)) continue;
    const graphic = (ev.pages ?? []).map((pg) => pg.graphic as Record<string, unknown> | undefined).find((g) => g?.sprite && g.transparent !== true);
    if (graphic) return { graphic: structuredClone(graphic), label: `${wanted} 의 앞선 모습` };
  }
  const pick = pickPersonGraphic(project, map, name, looks, true);
  if (!pick) return undefined;
  return {
    graphic: { sprite: { type: "bundled", id: pick.textureKey }, direction: "down", pattern: charsetFrameIndex({ characterIndex: pick.characterIndex, direction: "down", pattern: 1 }) },
    label: pick.label,
  };
}
