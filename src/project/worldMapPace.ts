// 월드맵 걸음. 맵 성격 「월드맵」이거나 세계 지도 생성본(worldmapSource)이면
// 주인공 한 칸이 보통 걸음의 두 배 걸린다(속도 50%). 배율은 지금 맵에서만 읽고,
// moveDurationMs(세이브에 없는 기본 걸음·이동 속도 변경)에는 굽지 않는다.
// 그래서 마을로 나가거나 세이브를 불러도 맵이 바뀌는 순간 원래 속도로 돌아온다.
// 대시·탈것 배율은 이 위에 곱한다.

export const WORLD_MAP_STEP_FRAMES = 2;

export function isWorldPaceMap(map: { readonly mapRole?: string; readonly worldmapSource?: unknown } | null | undefined): boolean {
  return map?.mapRole === "world" || map?.worldmapSource != null;
}
