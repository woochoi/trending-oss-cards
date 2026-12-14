---
name: radar-collect
description: 오늘 주기의 GitHub 트렌딩 수집·별 증가량 계산·SkillSpector 스캔(W01)을 돌릴 때 사용한다. 이미 수집된 결과를 읽기만 하거나 판정·카드를 만드는 일에는 쓰지 않는다.
---

# radar-collect

이 스킬은 `오픈소스 트렌딩 데일리 카드뉴스` 하네스의 일부다. 목표: 매일 GitHub 트렌딩(별 증가량) 레포 중 내 작업과 겹치고 안전 판정을 통과한 Top 3~5개를 골라 다크+오렌지 스타일 인스타그램 카드뉴스 1세트(HTML 6~8장 + PNG + 캡션)를 만든다

## 왜 이렇게 하나
이 하네스에서 완료는 결정적 검사와 독립 리뷰로만 판정된다. 아래 절차는 그 판정을 통과하는 가장 짧은 길이다.

## 절차
1. python3 scripts/work_gate.py start W01
2. rules/dashboard.md 를 읽는다
3. 수집 실행은 오케스트레이터(메인 세션)나 run_daily 가 한다: `python3 tools/radar_step.py collect` (토큰 자동, 전날 기록 자동, 약 30분). 이 스킬을 쓰는 서브에이전트는 수집이 끝난 뒤 runs/{cycle}/radar/status.json (collect_exit, pool, evaluated, review_queue, history_*)을 읽어 결과를 요약한다. collect_running 이 남아 있으면 아직 수집 중이니 멈추고 보고한다
4. 실패 시: radar_step 이 60초 뒤 1회 자동 재시도한다. 그래도 종료 코드 1 이면 다시 돌리지 말고 출력의 ERROR/FIX 를 그대로 보고하고 멈춘다 (SkillSpector 없음 → 'brew install skillspector')
5. 기록은 radar_step 이 trace.jsonl 에 남긴다. rules/dashboard.md 의 3줄 보고 중 첫 줄 형식으로 결과를 요약한다
6. python3 scripts/check_deliverable.py W01

## 출력 형식
runs/{cycle}/radar/ 의 collected.json · review_queue.json · history.partial.json · packets/*.md · status.json (candidates.json·history.json 은 W03 finalize 가 만든다)

## 하지 않는 것
- 기준 파일 수정: inputs/, rubric.md, work_items.json, harness.json, rules/, docs/PRD.md, tools/oss_radar.py
- 여러 작업 항목을 한꺼번에 진행
- 검증 없이 완료 주장

(경로 메모: 이 파일은 `.claude/skills/radar-collect/SKILL.md`)
