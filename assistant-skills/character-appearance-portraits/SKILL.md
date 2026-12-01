---
name: character-appearance-portraits
description: "When the in-editor assistant is asked to make or replace a character face, faceset, bust, or dialogue portrait and attach it to an actor: generate a 256px smooth bust or face portrait directly with generate_character_appearance (see also skill face-gen). Not for walk chips or map art."
---

# 캐릭터 얼굴·흉상 만들기 (`face-gen` 연계)

도구: `generate_character_appearance`, `upsert_character_appearance`, `upsert_actor`.
상세 프롬프트·판단 기준은 `read_assistant_skill({ id: "face-gen" })` 참고.

## 순서

1. **원스텝 생성** — 번들에 딱 맞는 인물이 없거나 사용자가 특정 외형·주연 캐릭터 초상을 원하면 어설픈 번들 대역 대신 `generate_character_appearance({ name, description, slot: "bust" | "face", expressions?, charset?, actorIds?, replace? })` 한 번으로 외형 생성·그림 생성·배우 연결까지 처리한다.
2. **규격** — 흉상(`bust`)은 기본 256px 매끈한 2D JRPG 일러스트(`smooth`), 얼굴(`face`)은 대화창 얼굴칸 규격을 따른다. 이미 채워진 칸을 새로 그리거나 교체할 때는 `replace: true`를 넘긴다. 여러 표정이 필요하면 `expressions` (`["neutral", "happy", "sad", "angry", "surprised"]`)를 준다.
3. **연결** — 배우는 `appearanceId`로 잇는다. 흉상은 외형 `bust` 칸에 있고 배우에 `bustResourceId` 칸은 없다. 이미 있는 걷기 칩은 `charset`으로 이어 참조로 쓴다.
4. **실패** — 그림이 안 나오면 실패로 보고한다. `upsert_resource`로 SVG나 임시 그림을 등록하지 않고, `generate_image_asset`을 얼굴·흉상 경로로 쓰지 않는다.
