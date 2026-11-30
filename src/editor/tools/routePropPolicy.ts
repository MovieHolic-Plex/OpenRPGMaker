/**
 * @deprecated 2026-11-29 — 구형 약한 모델용 도로·필드 맵 정착지 소품 차단 가드 해제.
 * LLM이 이름과 맥락을 보고 길가 주막·짐수레·노점·항구 소품을 자유롭게 판단해 배치한다.
 */
import type { GameMap } from "@/project/types";

export function rejectSettlementPropOnRoute(_map: GameMap, _objectId: string): void {
  // no-op: legacy weak-LLM guard retired
}
