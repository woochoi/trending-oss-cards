---
name: card-render
description: 완성된 카드 HTML 을 PNG 로 렌더하고 실행 리포트를 만들 때(W05) 사용한다. 카드 내용을 고치는 일에는 쓰지 않는다(고칠 게 있으면 W04 로 되돌린다).
---

# card-render

이 스킬은 `오픈소스 트렌딩 데일리 카드뉴스` 하네스의 일부다. 목표: 매일 GitHub 트렌딩(별 증가량) 레포 중 내 작업과 겹치고 안전 판정을 통과한 Top 3~5개를 골라 다크+오렌지 스타일 인스타그램 카드뉴스 1세트(HTML 6~8장 + PNG + 캡션)를 만든다

## 왜 이렇게 하나
이 하네스에서 완료는 결정적 검사와 독립 리뷰로만 판정된다. 아래 절차는 그 판정을 통과하는 가장 짧은 길이다.

## 절차
1. python3 scripts/work_gate.py start W05
2. .venv/bin/python tools/render_png.py (없으면 멈추고 docs/SETUP.md 의 Playwright 설치를 안내)
3. images/*.png 를 하나씩 Read 해서 잘림·오버플로·폰트 깨짐을 확인, 문제가 있으면 W04 로 돌려보낸다
4. python3 tools/report_run.py 로 runs/{cycle}/report.html 생성
5. python3 tools/trace.py W05 render '<요약>' 후 python3 scripts/check_deliverable.py W05

## 출력 형식
episodes/{cycle}_oss-trending/images/*.png + runs/{cycle}/report.html

## 하지 않는 것
- 기준 파일 수정: inputs/, rubric.md, work_items.json, harness.json, rules/, docs/PRD.md, tools/oss_radar.py
- 여러 작업 항목을 한꺼번에 진행
- 검증 없이 완료 주장

(경로 메모: 이 파일은 `.claude/skills/card-render/SKILL.md`)
