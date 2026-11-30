// 요청이 이름 댄 것 — 날씨·흔들림·번쩍임·숨긴 것·엔딩·장면·대화. 끝맺음 검사가 «바란 것이 들어갔나» 를 볼 때 읽는다.

export const HIDDEN_WORDS = /숨겨|숨은|몰래|보이지\s*않|투명|비밀|hidden|secret|invisible/iu;

/** 요청이 장면(컷신·연출)을 시켰나. */
export const SCENE_WORDS = /장면|컷신|컷씬|연출|오프닝|프롤로그|엔딩|에필로그|등장|나타나|회상|배신|본색|합류|축하|경고|첫\s*만남|만나는|이별|고백|scene|cutscene|opening|ending|flashback/iu;

/** 요청이 주고받는 대화를 시켰나. */
export const TALK_WORDS = /대화|흥정|심문|설득|협상|말다툼|수다|만나|합류|고백|배신|대사|banter|haggle|interrogat|conversation|dialogue/iu;
