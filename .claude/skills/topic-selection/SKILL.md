---
name: topic-selection
description: 사람 승인① 이후 finalize 를 돌리고 오늘 카드뉴스에 넣을 Top 3~5 레포와 카드 구성을 정할 때(W03) 사용한다. 카드 HTML 을 쓰거나 판정 기준을 바꾸는 일에는 쓰지 않는다.
---

# topic-selection

이 스킬은 `오픈소스 트렌딩 데일리 카드뉴스` 하네스의 일부다. 목표: 매일 GitHub 트렌딩(별 증가량) 레포 중 내 작업과 겹치고 안전 판정을 통과한 Top 3~5개를 골라 다크+오렌지 스타일 인스타그램 카드뉴스 1세트(HTML 6~8장 + PNG + 캡션)를 만든다

## 왜 이렇게 하나
이 하네스에서 완료는 결정적 검사와 독립 리뷰로만 판정된다. 아래 절차는 그 판정을 통과하는 가장 짧은 길이다.

## 절차
1. python3 scripts/work_gate.py start W03
2. python3 tools/radar_step.py finalize (inputs/my_stack.json 이 있으면 자동 사용)
3. python3 tools/recent_featured.py --cycle {cycle} — 최근 7일 안에 레포 카드로 소개한 레포 목록(지난 주기 plan.md '## 선정' 표 기준, 결정적). **이 목록의 레포는 오늘 레포 카드 후보에서 먼저 뺀다** (같은 레포를 숫자만 바꿔 연속 게시하지 않기 위해)
4. runs/{cycle}/radar/candidates.json 의 rows 에서 decision 이 편입 후보·관찰이고 3의 목록에 없는 레포를 별 증가량(+1일 우선, 없으면 +7일·stars_per_day) → 관련도 순으로 정렬해 3~5개 선택. 모자랄 때는 이 순서로 채운다
   - ① 3의 목록에 있는 편입 후보·관찰 레포를 +1일 순으로 다시 넣고, plan.md '## 선정' 표의 한 줄 이유 칸 맨 앞에 `다시 소개(마지막 YYMMDD)` 를 쓴다 (카드에도 '다시 소개' 표시)
   - ② 그래도 모자라고 편입 후보·관찰이 전체 3개 미만일 때만 보류를 '주의'로 보충 (check_stage plan 규칙)
   - ③ 그래도 3개 미만이면 멈추고 보고
5. runs/{cycle}/plan.md 에 '## 선정' 표 — 헤더는 정확히 `| 레포 | 판정 | +1일 | +7일 | 관련도 | 겹치는 내 작업 | 한 줄 이유 |`, 레포 칸은 owner/repo, 증가량은 candidates.json 값 그대로(null 이면 `쌓는 중`), 보류면 판정 칸에 `보류(주의)`와 '## 카드 구성'(01 표지 · 02 훅 · 레포 카드 · 정리 · CTA, 6~8장)을 쓴다
6. 같은 plan.md 에 '## 제외한 상위 레포' 절을 쓴다 — 편입 후보·관찰 중 +1일이 마지막 선정 레포보다 큰데 뽑지 않은 레포를 모두, 표 `| 레포 | +1일 | 제외 이유 |` 로 (최근 소개 `최근 소개(마지막 YYMMDD)`, 겹침 약함, 이슈 위험 등 근거 한 줄). 최근 소개로 뺀 레포 중 오늘 +1일이 마지막 선정 레포보다 큰 것은 '## 카드 구성'의 정리 카드 항목에 `다시 뜨는 레포: owner/repo (MM/DD 소개)` 한 줄로 적는다 — **이 줄에는 증가량 숫자를 쓰지 않는다** (카드 숫자 검사는 선정 레포 숫자만 허용한다. 숫자는 캡션에만)
7. python3 tools/trace.py W03 select '<요약>' 후 python3 scripts/check_deliverable.py W03

## 출력 형식
runs/{cycle}/plan.md

## 하지 않는 것
- 기준 파일 수정: inputs/, rubric.md, work_items.json, harness.json, rules/, docs/PRD.md, tools/oss_radar.py
- 여러 작업 항목을 한꺼번에 진행
- 검증 없이 완료 주장

(경로 메모: 이 파일은 `.claude/skills/topic-selection/SKILL.md`)
