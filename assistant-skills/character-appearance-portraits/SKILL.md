---
name: character-appearance-portraits
description: "When the in-editor assistant is asked to make a character face, faceset, bust, or dialogue portrait and attach it to an actor: create the appearance if missing, generate the face or bust, then link the actor via appearanceId. Not for walk chips or map art."
---

# 캐릭터 얼굴·흉상 만들기

도구: `upsert_character_appearance`, `generate_character_appearance`, `upsert_actor`.

## 순서

1. **외형** — 없으면 `upsert_character_appearance({ name, description, actorIds?, charset? })`. 이미 있는 걷기 칩은 `charset`으로 잇고 초상 참조로 쓴다. 새 걷기 칩이 필요할 때만 `generate_walk_chip`.
2. **그린다** — `generate_character_appearance({ appearanceId, slot: "face" 또는 "bust", expressions? })`. 그림체는 이 프로젝트의 기존 얼굴·흉상(픽셀 페이스 또는 페인티드 초상)과, 있으면 걷기 칩 한 칸을 따른다. 여러 표정이 필요하면 `expressions`(예: `neutral`, `happy`, `sad`, `angry`, `surprised`)를 준다. 한 장을 페이스셋 격자라고 부르지 않는다.
3. **잇는다** — 배우는 `upsert_actor`의 `appearanceId`로만 잇는다. 흉상은 외형 `bust` 칸에 있다. 배우에 `bustResourceId` 칸은 없다.
4. **실패** — 그림이 안 나오면 실패로 보고한다. `upsert_resource`로 SVG나 임시 그림을 등록해 성공처럼 보이지 않는다. `generate_image_asset`은 얼굴·흉상 경로가 아니다.

짧게 끝내고, 이 네 단계를 찾기 위해 `find_tools`를 반복하지 않는다.
