# 오픈소스 트렌딩 데일리 카드뉴스 — 하네스

매일 GitHub 트렌딩(별 증가량) 레포 중 내 작업과 겹치고 안전 판정을 통과한 Top 3~5개를 골라 다크+오렌지 스타일 인스타그램 카드뉴스 1세트(HTML 6~8장 + PNG + 캡션)를 만든다

## 빠른 시작
- `./init.sh` — 상태 확인 + 다음 작업 안내 (세션마다 먼저)
- `python3 scripts/work_gate.py status | next | start <ID> | precheck <ID> | verify <ID>`
- 매일 무인 루프: `./tools/run_daily.sh` (승인 대기에서 멈춤) · 실행 화면: `runs/<YYMMDD>/report.html` · 실시간: `runs/<YYMMDD>/live.html` · 설치: `docs/SETUP.md`

## 이 일은 이렇게 시작한다
- 작업 요청("다음 거 해줘", "이어서", "리뷰 반영해서 다시")은 항상 `oss-trending-cardnews-orchestrator` 스킬로 시작한다.

## HARD 규칙
1. 한 번에 한 항목(WIP=1): `start` 로 연 항목이 끝나기 전에 다른 항목을 건드리지 않는다.
2. 완료 = `python3 scripts/work_gate.py verify <ID>` 성공. 말로 완료를 주장하지 않는다.
3. 기준은 고치지 않는다: `inputs/`, `rubric.md`, `work_items.json`, `harness.json`, `rules/`, `docs/PRD.md`, `tools/oss_radar.py`. 기준이 틀려 보이면 멈추고 사람에게 보고한다.
4. 사람 승인 지점에서는 멈추고 묻는다: W02 드릴다운 판정(agent_review.json) 후 finalize 전; W05 PNG 렌더 후 인스타그램 게시 전. `work_gate.py approve` 는 사람만 실행한다.
5. 리뷰는 만든 역할이 아닌 읽기 전용 리뷰 역할이 한다. 작성자의 요약을 리뷰어에게 넘기지 않는다.
6. 끝내기 전에 PROGRESS.md 의 '다음 단계'를 갱신한다 (Stop 훅이 확인한다).

## 문서 지도 (언제 읽나)
- `docs/brief.md` — 목표·독자·입력·제약: 작업을 시작하기 전
- `docs/workflow.md` — 역할·작업별 담당·도구·산출물 계약: 다음 단계를 정할 때
- `docs/PRD.md` — 문제 정의·도구 계획·평가 기준: 범위가 애매할 때
- `rubric.md` — 판정 기준: 작성 전과 리뷰할 때
- `DECISIONS.md` — 왜 이렇게 했나: 구조를 바꾸기 전
- `artifacts/lessons.md` — 반복된 실수: 같은 종류의 작업을 시작할 때

## 변경 이력
| 날짜 | 변경 | 대상 | 이유 |
| --- | --- | --- | --- |
| 2026-12-14 | 하네스 팩토리 v1.0.0 로 생성 | 전체 | 청사진 승인 |
| 2026-12-14 | 작업별 담당 표·W02 병렬 드릴다운, tools/ 7종, document-drafting 제거 | 오케스트레이터·스킬·tools | 생성기 기본값이 모든 작성을 radar-analyst 에 맡김 |
| 2026-12-14 | 독립 검토(에이전트 8개)에서 확인된 결함 수정: 카드 숫자 검사 강화, finalize 우회 제거, 훅의 우회·오탐 수정, 리뷰 첫 줄 판정, precheck 리뷰 줄 INFO | tools/·scripts/·스킬 | 검사 우회·오탐 (`python3 tools/selftest.py` 37/37) |
