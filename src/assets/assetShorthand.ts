// Zero-dependency shorthand expanders for compact asset catalog notations
// (icon, monster, and audio IDs). Kept in src/assets/ so lower-layer editor
// tools (dbTools, musicAuthoringTools) never import from src/ai/v2/.

/** 모델이 카드의 묶음 표기(jetrel:sword-steel · oprn:healing-mugwort-1 등)를 그대로 넘겨도 정식 리소스 ID 로 풀어 준다. */
export function expandIconShorthand(raw: string): string {
  const s = raw.trim();
  if (!s) return s;
  if (s.startsWith("cc0-") || s.startsWith("oprn-item-")) return s;
  if (s.startsWith("jetrel:")) return `cc0-jetrel-${s.slice(7)}`;
  if (s.startsWith("jetrel-")) return `cc0-jetrel-${s.slice(7)}`;
  if (s.startsWith("oprn:")) {
    const rest = s.slice(5).replace(/^([^:]+):/u, "$1-");
    return `oprn-item-${rest}`;
  }
  return s;
}

/** 모델이 카드의 묶음 표기(generated-enemy:slime · scarloxy-monster:wolf 등)를 넘겨도 정식 monsterResourceId 로 풀어 준다. */
export function expandMonsterShorthand(raw: string): string {
  const s = raw.trim();
  if (!s) return s;
  if (s.startsWith("generated-enemy:")) return `generated-enemy-${s.slice("generated-enemy:".length)}`;
  if (s.startsWith("scarloxy-monster:")) return `scarloxy-monster-${s.slice("scarloxy-monster:".length)}`;
  if (s.startsWith("harness-monster:")) return `harness-monster-${s.slice("harness-monster:".length)}`;
  return s;
}

/** 모델이 카드의 묶음 표기(rtp:twn-001 · se:orp-interface-interface1 등)를 넘겨도 정식 오디오 resourceId 로 풀어 준다. */
export function expandAudioShorthand(raw: string, kind: "music" | "sound"): string {
  const s = raw.trim();
  if (!s) return s;
  if (kind === "music") {
    if (s.startsWith("rtp:")) return `cc0-bgm-rtp-${s.slice(4)}`;
    if (/^(?:twn|fld|btl|dng|bos|ttl|evt|vic|sad|tns|chs)-\d+$/iu.test(s)) return `cc0-bgm-rtp-${s.toLowerCase()}`;
  } else {
    if (s.startsWith("se:")) return `cc0-se-${s.slice(3)}`;
    if (s.startsWith("easyrpg:")) return `easyrpg-sound-${s.slice(8)}`;
  }
  return s;
}
