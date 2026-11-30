// 실행별 변경 장부 — 이 실행이 «자기가 한 일» 을 잴 기준선(runBase)을 남의 변경과 함께 굴린다.
//
// 왜 필요한가 (2026-11-30 t87u 두 실행 로그): 실시간 적용 체크포인트의 ACK 는 편집기가 3-way 로 지금 스토어 위에 얹은
// 결과(aiPiPublication.ts → applyProposedProject rebase)라, 그 사이 사람이 고친 기물·타일이나 다른 실행이 놓은 사람이
// 섞여 워커의 ctx.project 로 돌아온다. ctx.project 가 그 병합본을 받는 것 자체는 맞다 — 다음 체크포인트의 계보(lineage)가
// 그 병합본이라, 워커가 제 사본만 들고 있으면 다음 체크포인트가 남의 변경을 «되돌림» 으로 보내게 된다. 틀린 것은 그 뒤
// «이번 실행이 바꾼 것» 을 실행 시작 사본(request.project)과 비교해 잰 쪽이다. 그래서
//   - 시공 표시(map_delta)가 사람 편집을 AI 시공으로 다시 흘렸고,
//   - 사람 만들기(misfitCharacters)가 남의 NPC 를 «이번 실행이 새로 놓은 사람» 으로 보고 칩·얼굴을 만들었고,
//   - 끝맺음 관문 판정이 경주 타이밍(남의 편집이 언제 들어왔나)에 좌우됐다.
//
// 장부의 규칙은 하나다: ACK 가 «보낸 사본» 과 다른 자리는 이 실행이 쓴 것이 아니다 — 그 자리를 기준선에도 똑같이 옮겨
// 기준선↔ctx.project 비교에서 사라지게 한다. 맵은 칸·이벤트 단위(diffMapsForDelta)라, 같은 맵에서 이 실행이 놓은
// 이벤트와 사람이 고친 칸이 섞여도 이 실행의 몫은 그대로 남는다. 맵 밖 키(DB·퀘스트…)는 옮기지 않는다 — 키 통째로 옮기면
// 같은 키 안의 이 실행 몫까지 기준선에 묻히고, 관측된 오염은 맵(이벤트·칸)이었다.

import { applyMapDeltas, diffMapsForDelta, type PiMapDelta } from "./mapDelta";
import type { GameMap, Project } from "@/project/types";

type MapsRecord = Readonly<Record<string, GameMap>>;

/** ACK 가 보낸 사본과 다른 맵 자리(칸·이벤트·크기·맵 추가/삭제) — 이 실행이 쓰지 않은 변경. */
export function foreignMapDeltas(sent: MapsRecord | undefined, ack: MapsRecord | undefined): PiMapDelta[] {
  if (sent === ack) return [];
  return diffMapsForDelta(sent ?? {}, ack ?? {});
}

/**
 * 남의 맵 변경을 기준선 맵에 옮긴다. 기준선에 없던 맵이 남의 손으로 새로 생겼으면 ACK 의 맵을 통째로(복제해) 둔다 —
 * 증분 뼈대(emptyMap)는 맵 칸(조우표 등)을 몰라 그 맵이 «이 실행이 바꾼 맵» 으로 보이게 된다.
 * 증분·맵은 복제한다: ctx.project 는 ACK 객체를 그대로 쓰고 v2 단계는 ctx.project 를 제자리에서 고친다.
 */
export function absorbForeignMapChanges(maps: MapsRecord, deltas: readonly PiMapDelta[], ack: MapsRecord | undefined): Record<string, GameMap> {
  if (deltas.length === 0) return maps as Record<string, GameMap>;
  const fresh = deltas.filter((delta) => !delta.removed && !maps[delta.mapId] && ack?.[delta.mapId]);
  const next = applyMapDeltas(maps, structuredClone(deltas.filter((delta) => !fresh.includes(delta))));
  for (const delta of fresh) next[delta.mapId] = structuredClone(ack![delta.mapId]!);
  return next;
}

/** 실행 기준선을 굴린다: `sent` 를 보냈더니 `ack` 가 돌아왔다. 남의 맵 변경이 없으면 같은 객체를 돌려준다. */
export function absorbForeignChanges(runBase: Project, sent: Project, ack: Project, deltas = foreignMapDeltas(sent.maps, ack.maps)): Project {
  if (deltas.length === 0) return runBase;
  return { ...runBase, maps: absorbForeignMapChanges(runBase.maps ?? {}, deltas, ack.maps) };
}
