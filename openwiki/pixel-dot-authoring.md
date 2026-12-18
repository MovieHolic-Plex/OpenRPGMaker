# 직접 픽셀 저작 스킬과 도트 모델 설정

도형·수식·보간으로 본체를 합성하지 않고 픽셀 행 문자열·좌표 패치로 직접 저작하는 스킬과, AI 설정의 도트 저작 모델 분리를 정리한다.
캐릭터·몬스터 전투 모션/대기 시트 규격은 [캐릭터 전투 모션](character-battle-motion.md)과 [배틀러 대기 플레이북](battler-idle-playbook.md)을 따른다.

## 스킬 원본과 핵심 계약

- `assistant-skills/pixel-dot-authoring/SKILL.md`: 실루엣·색 덩어리·명암을 직접 쓴 행 문자열과 좌표 패치로 저작한다.
- `assistant-skills/pixel-fx-animation/SKILL.md`: 마법·타격·소환의 핵심/중간 프레임을 각각 찍고 실제 속도/접촉 앵커를 검토한다.
- `assistant-skills/pixel-dot-authoring/scripts/pixelgrid.py`: 빈 격자 초기화·읽기·좌표 패치·PNG/GIF 출력(본체나 동작 자동 생성 없음).
- `assistant-skills/pixel-dot-authoring/references/pixel-source.md`: 전용 하네스가 없는 경우의 JSON 원본과 출력 형식.

계약 요약:
- 색은 잠긴 팔레트, 투명은 `.` 하나, 프레임은 생략 없는 문자 행 배열이다. 원·다각형·보간·노이즈로 본체나 중간 프레임을 만들어 직접 저작이라고 보고하지 않는다.
- 형식 검증(크기·팔레트·이진 알파)과 시각 검토(원본 크기 가독성, 연결된 명암 면, 접촉 위치)를 구분한다.
- 캐릭터·타일·오브젝트 등 전용 하네스가 있는 자산은 해당 하네스(`char-gen-v3` · 기본 권장 `gpt-6.3-astra medium`, `object-gen-v2`, `object-gate` 등)와 사람 선택/게시 계약을 우선한다.

## 설정의 도트 저작 모델 (`AiConfig.pixelModel`, 2026-10-16)

AI 설정 「모델 → 이미지」의 «도트 저작» 칸(`AiConfig.pixelModel`)이 텍스트 모델(기본 Argon 보통, Claude 선택 가능)을 정한다. 도트는 이미지 모델로 만들지 않는다 — `src/ai/imageRoute.ts`가 도트 용도의 `generateAiImage` 호출을 요청 전에 거절한다.
이 설정을 읽는 경로는 공방 그리기(`workshop-draw`)와 낱장 도트 찍기(`pixel-draw` — 컷신 `style:game` 소품·아이템 아이콘·`generate_image_asset pixel:true`)다.
용도 분류표·옛 설정 호환·모호 항목은 [에디터 AI 패널](editor-ai-panel.md) 「이미지 용도 분리」를 본다.
