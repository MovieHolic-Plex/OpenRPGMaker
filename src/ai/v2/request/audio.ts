// 소리 선언의 모양 — 음악·효과음을 바랐나, 소리 일만 바랐나. 값은 declare_turn 의 audio 에서 온다(declaration.ts).
export interface AudioAsk {
  /** 음악 도구를 싣는다. */ readonly music: boolean;
  /** 효과음 도구를 싣는다. */ readonly sound: boolean;
  /** 곡을 꼭 걸어야 하는 요청이다(끝맺음 검사). */ readonly musicAsked: boolean;
  readonly musicOnly: boolean;
  readonly soundOnly: boolean;
  /** 소리 일만 바란다 — 맵·이벤트 쓰기 도구를 싣지 않고, 소리 밖 지적은 참고로 낮춘다. */ readonly only: boolean;
}
