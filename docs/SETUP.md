# 설치·실행 방법 (macOS, 로컬 실행)

모든 명령은 프로젝트 폴더(이 `docs/` 의 상위 폴더)에서 실행합니다.

## 0. 한 번만 하는 준비

```bash
cd trending-oss-cards   # git clone 으로 받은 프로젝트 폴더
```

1) 기준 파일 — 수집기(`tools/oss_radar.py`)·판정 규칙(`rules/`)·카드 디자인(`inputs/design/`)·PRD(`docs/PRD.md`)는 프로젝트에 들어 있어 따로 설치하지 않습니다.
   보호 경로라 에이전트는 고치지 못하고, 바꿀 때는 사람이 직접 고칩니다.

2) 수집·스캔 도구

```bash
brew install skillspector gh && gh auth login
```

3) PNG 렌더용 Playwright (가상환경, 약 150MB 다운로드)

```bash
python3 -m venv .venv && .venv/bin/pip install playwright && .venv/bin/playwright install chromium
```

4) (선택) 내가 쓰는 Skill·MCP 목록 — 교체 후보 판단용

```bash
cp inputs/my_stack.example.json inputs/my_stack.json
```

5) 폴더 신뢰: `claude` 를 이 폴더에서 처음 실행하면 신뢰를 묻습니다 → 신뢰. 그 뒤 `.claude/settings.json` 의 권한·훅이 켜집니다. `/hooks`, `/agents` 로 확인.

## 1. 매일 돌리기

### 무인 루프 (권장)

```bash
./tools/run_daily.sh
```

- W01 수집(약 30분)은 에이전트 없이 바로 돌고, W02~W05 는 `claude -p` 로 한 항목씩 오케스트레이터에 맡깁니다.
- 승인 대기에서 멈추고 승인 명령을 알려 줍니다. 확인 화면: `runs/<YYMMDD>/report.html`
- 실행 중 지금 무엇을 하는지는 `runs/<YYMMDD>/live.html` (도구 호출마다 갱신, 10초마다 자동 새로 고침, 멈추면 새로 고침도 멈춤)
- report.html 은 에이전트 호출이 끝날 때마다 다시 만들어지고 진행 중에는 30초마다 새로 고침합니다. W05 가 시작된 뒤에는 리뷰 대상이라 run_daily 가 건드리지 않습니다

```bash
open runs/$(TZ=Asia/Seoul date +%y%m%d)/live.html     # 실행 중
open runs/$(TZ=Asia/Seoul date +%y%m%d)/report.html   # 승인할 때
```

- 승인① (드릴다운 판정 확인 후):

```bash
python3 scripts/work_gate.py approve W02 --by your-name
```

- 승인 뒤 같은 날 다시 실행하면 이어서 갑니다:

```bash
./tools/run_daily.sh
```

- 승인② (PNG·캡션 확인 후, 게시는 직접): `python3 scripts/work_gate.py approve W05 --by your-name`

- 반려 (고칠 점이 있을 때, 승인 대신): 사유를 기록하고 그 항목을 다시 연 뒤 다시 실행하면, 에이전트가 반려 사유부터 반영해 다시 만들고 다시 승인 대기에서 멈춥니다.

```bash
python3 scripts/work_gate.py block W02 --reason "고칠 점 — 어느 레포·어느 판정을 어떻게"
python3 scripts/work_gate.py start W02
./tools/run_daily.sh
```

  - W05 를 반려할 때는 `W02` 자리에 `W05` 를 씁니다. `reason` 은 에이전트가 그대로 읽는 수정 지시라 구체적으로 적습니다.
  - `start` 를 빼먹으면 항목이 막힘(blocked)으로 남아 `run_daily` 가 "[막힘]" 을 출력하고 멈춥니다.
  - GitHub Actions 에서는 **Actions → approve** 에서 `decision=block`, `reason=고칠 점` 으로 같은 일을 합니다 (README 3-D).

종료 조건(기본값): 에이전트 호출 12회, 항목당 진전 없는 호출 3회, 호출당 20분·3 USD, 수집 제외 전체 90분.
바꾸려면 `python3 tools/run_daily.py --help`.

### 대화형

```bash
claude
```

세션에서 "오늘 카드뉴스 만들어줘" 또는 "다음 작업 해줘". 대화형 실행은 trace 는 남지만 토큰·비용(cost.jsonl)은 남지 않습니다.

## 2. 결정적 도구만 직접 실행

| 하고 싶은 것 | 명령 |
| --- | --- |
| 환경 점검 | `python3 tools/check_env.py` |
| 오늘 주기 시작 | `python3 scripts/work_gate.py cycle <YYMMDD>` |
| 수집만 | `python3 tools/radar_step.py collect` |
| 단계 검사 | `python3 tools/check_stage.py collect\|drilldown\|plan\|cards\|render` |
| PNG 렌더 | `.venv/bin/python tools/render_png.py` |
| 실행 리포트 | `python3 tools/report_run.py` |

## 3. 폴더 구조 (실행 결과)

```
runs/<YYMMDD>/
  radar/            수집·판정 (candidates.json, packets/, history.json, dashboard.html, status.json)
  plan.md           오늘의 선정·카드 구성 (W03)
  trace.jsonl       도구 호출 기록   cost.jsonl  단계별 시간·토큰·비용   render.json  렌더 결과
  report.html       실행 리포트 (최종 결과물 확인 화면)
  live.html         실시간 상태 (실행 중 관찰용, live_run.json 과 함께 git·사이트 제외)
episodes/<YYMMDD>_oss-trending/
  NN-slug.html · images/NN-slug.png · content.md (원고·캡션·출처)
```
