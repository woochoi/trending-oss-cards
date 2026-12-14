---
name: deliverable-review
description: 완성된 산출물을 만든 사람의 맥락 없이 독립 검증할 때 사용한다. 결정적 검사 결과와 루브릭으로 APPROVE/REQUEST_CHANGES 를 판정한다. 산출물을 고치는 일에는 쓰지 않는다.
---

# deliverable-review

이 스킬은 `오픈소스 트렌딩 데일리 카드뉴스` 하네스의 일부다. 목표: 매일 GitHub 트렌딩(별 증가량) 레포 중 내 작업과 겹치고 안전 판정을 통과한 Top 3~5개를 골라 다크+오렌지 스타일 인스타그램 카드뉴스 1세트(HTML 6~8장 + PNG + 캡션)를 만든다

## 왜 이렇게 하나
이 하네스에서 완료는 결정적 검사와 독립 리뷰로만 판정된다. 아래 절차는 그 판정을 통과하는 가장 짧은 길이다.

## 절차
1. 기본 태도는 반려 우선이다. 통과시킬 이유가 아니라 막을 이유를 찾는다.
2. artifacts/checks/{ID}.txt (결정적 검사 결과)를 먼저 읽는다. FAIL 이 하나라도 있으면 REQUEST_CHANGES.
3. docs/brief.md 의 목표·독자·제약과 산출물을 대조한다.
4. rubric.md 의 각 기준을 하나씩 채점한다 (충족/미충족 + 근거 위치).
5. inputs/ 원본과 산출물의 사실·숫자를 표본 대조한다 (최소 3곳).
6. 파일을 고치지 않는다. 판정은 최종 답변으로만 낸다.

## 출력 형식
첫 줄은 정확히 '판정: APPROVE' 또는 '판정: REQUEST_CHANGES'. 이어서 기준별 채점표, 발견 목록(위치·근거·심각도), 발견 0건이면 확인한 항목 목록.

## 하지 않는 것
- 기준 파일 수정: inputs/, rubric.md, work_items.json, harness.json, rules/, docs/PRD.md, tools/oss_radar.py
- 여러 작업 항목을 한꺼번에 진행
- 검증 없이 완료 주장

(경로 메모: 이 파일은 `.claude/skills/deliverable-review/SKILL.md`)
