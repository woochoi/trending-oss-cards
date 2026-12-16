# 오픈소스 트렌딩 데일리 카드뉴스 (trending-oss-cards)

매일 GitHub 에서 별이 빠르게 늘어나는 오픈소스를 모아 **보안 스캔 → 에이전트 드릴다운 판정 → Top 3~5 선정 → 인스타그램 카드뉴스(HTML·PNG 6~8장 + 캡션)** 까지 만드는 에이전트 워크플로(하네스)입니다. Claude Code 서브에이전트 4개가 역할을 나눠 일하고, 결정적 검사와 독립 리뷰를 통과해야만 다음 단계로 넘어가며, 되돌리기 어려운 두 지점에서는 **사람이 승인**합니다.

- **결과 화면 (GitHub Pages)**: https://woochoi.github.io/trending-oss-cards/ — 현재 주기 상태, 승인 대기 항목, 실행 리포트(trace·시간·비용), 카드뉴스
- **실행 (GitHub Actions)**: 레포 Actions 탭의 `daily`(매일 07:00 KST 자동 + 수동) → 승인은 `approve`
- **예시 결과**: `runs/261214/report.html`, `episodes/261214_oss-trending/` (2026-12-14 첫 실행)

---

## 1. 무엇을 해결하나 (PRD 요약)

| 항목 | 내용 |
| --- | --- |
| 문제 | 트렌딩 수집(~30분)·보안 스캔·판정·원고·디자인·PNG 변환이 손으로 이어 붙여져 있다. 별 수를 지어내거나 위험한 레포를 소개하면 평판 비용이 크다 |
| 타겟 유저 | Claude Code 로 일하는 개발자·콘텐츠 운영자 (오늘 뜨는 도구 중 내 작업과 겹치고 안전한 것만 빠르게 알고 싶은 사람) |
| 입력 | GitHub 검색 API (자동), 내 작업 범주(`inputs/my_stack.json`, 선택), 카드 디자인 틀(`inputs/design/`) |
| 결과물 | `episodes/<YYMMDD>_oss-trending/` 카드 HTML 6~8장 + PNG(1080×1350) + 캡션, `runs/<YYMMDD>/report.html` |
| 상세 | [`docs/PRD.md`](docs/PRD.md) (문제·유저·워크플로·도구 계획·사람 개입·MVP·평가·수용 기준) |

## 2. 워크플로

```mermaid
flowchart LR
  T([daily: 07:00 KST / 수동]) --> W01[W01 수집·스캔<br/>oss_radar + SkillSpector]
  W01 --> W02[W02 드릴다운<br/>radar-analyst ×4 병렬]
  W02 --> R1{{독립 리뷰<br/>reviewer}}
  R1 --> H1[/사람 승인①<br/>approve W02/]
  H1 --> W03[W03 판정·선정·기획<br/>planner]
  W03 --> W04[W04 카드 원고·HTML<br/>card-writer]
  W04 --> W05[W05 PNG 렌더·리포트<br/>card-writer]
  W05 --> H2[/사람 승인②<br/>approve W05/]
  H2 --> P([인스타그램 게시: 사람])
```

| 단계 | 담당 | 에이전트가 판단하는 일 | 도구가 처리하는 일 | 완료 판정 |
| --- | --- | --- | --- | --- |
| W01 수집 | (결정적, 에이전트 없음) | — | 검색·별 증가량 계산·클론 스캔·패킷 생성 | `check_stage collect` |
| W02 드릴다운 | radar-analyst ×최대 4 (병렬) | 패킷을 읽고 적합/부분/부적합·위험 판정 | `radar_step reset-parts·merge-review` | 검사 + 독립 리뷰 APPROVE → **승인①** |
| W03 선정 | planner | Top 3~5 선정·카드 구성 (최근 7일 소개 레포 제외) | `radar_step finalize` (차단·제외 자동 배제), `recent_featured` (최근 소개 목록) | `check_stage plan` + 리뷰 |
| W04 카드 | card-writer | 원고·카드 HTML·캡션 작성 | 숫자·차단 레포 검사 | `check_stage cards` + 리뷰 |
| W05 렌더 | card-writer | — | Playwright PNG 렌더·넘침 감지·리포트 | `check_stage render` + 리뷰 → **승인②** |

역할: radar-analyst(sonnet), planner(sonnet), card-writer(opus), reviewer(opus, 읽기 전용). 오케스트레이터는 `.claude/skills/oss-trending-cardnews-orchestrator`.

**선정 규칙 — 같은 레포 연속 게시 방지**: 트렌딩 상위가 며칠 유지되면 같은 레포가 숫자만 바뀌어 매일 다시 뽑힙니다. 그래서 W03 은 선정 전에 `tools/recent_featured.py` 로 **최근 7일 안에 레포 카드로 소개한 레포**를 뽑아 후보에서 뺍니다.
- 오늘도 크게 뜬 최근 소개 레포는 정리 카드(07)에 `다시 뜨는 레포: owner/repo (MM/DD 소개)` 한 줄로만 알립니다 (숫자 없이 — 카드 숫자 검사는 선정 레포 숫자만 허용, 숫자는 캡션에만)
- 새 후보가 3개 미만이면 ① 최근 소개 레포를 '다시 소개' 표시와 함께 다시 넣고 ② 그래도 모자라면 보류(주의)로 채웁니다
- `plan.md` 에 '## 제외한 상위 레포' 표(레포·+1일·제외 이유)를 남겨 왜 뺐는지 확인할 수 있습니다

## 3. 링크로 바로 보기 / 실행해 보기

### A. 결과만 보기
https://woochoi.github.io/trending-oss-cards/ 를 엽니다. 첫 화면에 현재 주기 W01~W05 상태와 승인 대기 항목이 나오고, **실행 리포트**에서 도구 호출 기록(trace)·단계별 시간·토큰·비용·리뷰 판정·승인 칸을, **카드뉴스 보기**에서 카드 8장과 캡션을 볼 수 있습니다.

### B. 내 계정에서 워크플로 실행 (GitHub Actions)

레포 주인은 이 레포에서 바로 0~3단계를 하면 되고, 다른 사람은 먼저 이 레포를 **Fork** 한 뒤 자기 Fork 에서 같은 순서로 합니다 (Fork 에서는 **Actions** 탭의 "I understand my workflows, go ahead and enable them" 을 눌러 워크플로를 켭니다).

**0단계 — Anthropic API 키 만들기**
1. https://console.anthropic.com 에 로그인합니다.
2. 왼쪽 메뉴 **API Keys → Create Key**, 이름은 `trending-oss-cards` 처럼 적습니다.
3. 만들어진 `sk-ant-…` 값을 복사합니다. 창을 닫으면 다시 볼 수 없습니다.
4. **Billing** 에 결제 수단·잔액이 있는지 확인하고, 지출 한도(**Limits**)를 걸어 두기를 권합니다.

**1단계 — 시크릿 넣기**
1. 레포 **Settings → Secrets and variables → Actions** 를 엽니다.
2. **Repository secrets** 의 **New repository secret** 을 누릅니다.
3. Name 에 `ANTHROPIC_API_KEY` 를 정확히 적고, Secret 에 키를 붙여 넣은 뒤 **Add secret**.

   | 이름 | 필수 | 하는 일 |
   | --- | --- | --- |
   | `ANTHROPIC_API_KEY` | 필수 | W02~W05 에이전트 루프(Claude Code `claude -p`)가 Claude 를 호출할 때 씀 |
   | `RADAR_GITHUB_TOKEN` | 선택 | W01 GitHub 검색 API 토큰. 없으면 Actions 기본 토큰(`GITHUB_TOKEN`)을 씀 |

   시크릿 값은 암호화되어 보관되고, 실행 로그에는 `***` 로 가려지며, 레포 파일이나 다른 사람의 Fork 로 넘어가지 않습니다. 키를 코드·이슈·채팅에 붙여 넣지 마세요.

**2단계 — Pages 켜기 (결과 화면)**
1. 레포 **Settings → Pages** 를 엽니다.
2. **Build and deployment → Source** 를 "Deploy from a branch" 에서 **GitHub Actions** 로 바꿉니다 (저장 버튼 없음).
3. **Actions → pages → Run workflow** 로 한 번 배포합니다. (Pages 를 켜기 전에 돈 pages 실행은 "Get Pages site failed … Not Found" 로 실패하는 것이 정상입니다.)
4. 몇 분 뒤 **Settings → Pages** 위쪽에 나오는 주소(`https://<계정>.github.io/trending-oss-cards/`)를 열어 첫 화면을 확인합니다.

이후 `daily`·`approve` 가 끝날 때마다 Pages 가 자동으로 갱신됩니다.

**3단계 — 자동 실행 여부 정하기**
- `daily` 는 레포가 생긴 순간부터 **매일 07:00(한국 시간)에 자동 실행**됩니다 (승인①에서 멈추므로 하루 몇 달러 정도의 API 비용).
- 처음에는 수동으로만 돌리려면 **Actions → daily → 오른쪽 위 ⋯ → Disable workflow** 로 꺼 둡니다. 꺼 둔 동안에는 수동 실행(Run workflow)도 막히므로, 돌릴 때만 **Enable workflow** 로 켜고 실행한 뒤 다시 끕니다.

**4단계 — 실행과 승인**
1. **Actions → daily → Run workflow** 를 누릅니다.
   - 처음 실행할 때는 로그의 **SkillSpector** 설치 단계(`brew install skillspector`)가 통과하는지 먼저 확인하세요.
   - 수집(약 20~30분) → 드릴다운 → **승인①(W02)에서 멈춤**. 결과는 레포에 커밋되고 Pages 가 갱신됩니다.
2. Pages 에서 판정을 확인한 뒤 **approve → Run workflow** (`item=W02`, `decision=approve`, `by=이름`).
   - W03 선정 → W04 카드 → W05 PNG 까지 이어서 돌고 **승인②(W05)에서 멈춤**.
3. 카드·캡션을 확인하고 **approve** (`item=W05`) → 주기 완료. 인스타그램 게시는 사람이 직접 합니다.
   - 고칠 점이 있으면 `decision=block`, `reason=고칠 점` 으로 반려 → 에이전트가 반려 사유부터 반영해 다시 만들고 다시 승인 대기에서 멈춥니다.
4. `approve` 는 레포에 **쓰기 권한이 있는 사람만** 실행할 수 있습니다. 다른 사람은 Pages 로 결과만 보고, 직접 돌려 보려면 Fork 해서 자기 키로 실행합니다.

> 실행 러너는 `macos-latest` 입니다 (보안 스캐너 SkillSpector 의 Homebrew 설치본이 Apple Silicon macOS 용). 공개 레포는 Actions 분 사용료가 없습니다. 1주기 API 비용은 첫 실행 기준 약 $12 입니다.

### C. 내 Mac 에서 실행 (로컬)

**사전 환경**

| 필요한 것 | 확인 / 설치 |
| --- | --- |
| macOS (Apple Silicon 권장) | — |
| Python 3.10+ | `python3 --version` |
| Claude Code CLI + 로그인 또는 `ANTHROPIC_API_KEY` | `npm install -g @anthropic-ai/claude-code` → `claude` |
| GitHub CLI 로그인 (검색 API 토큰) | `brew install gh && gh auth login` (또는 `export RADAR_GITHUB_TOKEN=...`) |
| SkillSpector (스킬·MCP 보안 스캔) | `brew install skillspector` |
| Playwright (PNG 렌더, 가상환경 약 150MB) | `python3 -m venv .venv && .venv/bin/pip install playwright && .venv/bin/playwright install chromium` |

```bash
git clone https://github.com/woochoi/trending-oss-cards.git
cd trending-oss-cards
cp env.example .env                  # 키를 채운 뒤: set -a; source .env; set +a
python3 tools/check_env.py         # 환경 점검 (OK / WARN + FIX 안내)
./tools/run_daily.sh               # 오늘 주기: 수집 → 드릴다운 → 승인①에서 멈춤
open runs/$(TZ=Asia/Seoul date +%y%m%d)/live.html    # (다른 터미널에서) 실행 중 실시간 상태
open runs/$(TZ=Asia/Seoul date +%y%m%d)/report.html
python3 scripts/work_gate.py approve W02 --by your-name
./tools/run_daily.sh               # 이어서: 선정 → 카드 → PNG → 승인②에서 멈춤
python3 scripts/work_gate.py approve W05 --by your-name
```

대화형으로는 이 폴더에서 `claude` 를 실행하고 "다음 작업 해줘" 라고 하면 오케스트레이터 스킬로 한 항목씩 진행합니다. 자세한 설명: [`docs/SETUP.md`](docs/SETUP.md).

#### 하루 실행 순서 (설치 후 매일)

모든 명령은 **프로젝트 폴더에서** 실행합니다. 새로 연 터미널은 먼저 `cd trending-oss-cards` (클론한 위치)로 들어갑니다. 아래 `$C` 는 오늘 주기(YYMMDD)입니다 — 터미널마다 한 번 정해 둡니다.

```bash
C=$(TZ=Asia/Seoul date +%y%m%d)
```

1. **실행 시작 (터미널 1)** — 수집(W01, 15~25분) → 드릴다운(W02, 몇 분) 뒤 **승인①에서 자동으로 멈춥니다.** 이 터미널은 그대로 둡니다.
   ```bash
   ./tools/run_daily.sh
   ```
2. **실시간 화면 (터미널 2, 시작 몇 초 뒤)** — 지금 하는 일·경과 시간·최근 도구 호출이 10초마다 갱신됩니다. 20분 넘게 갱신이 없다는 경고가 뜨면 터미널 1을 확인합니다.
   ```bash
   open runs/$C/live.html
   ```
3. **승인① — 드릴다운 판정 확인** (터미널 1에 `[승인 대기] W02`)
   ```bash
   open runs/$C/report.html
   ```
   - 확인: 맨 위 승인 상자의 드릴다운 판정 표·리뷰 요약, ③ 수집·판정
   - 승인하고 이어서 실행:
     ```bash
     python3 scripts/work_gate.py approve W02 --by your-name && ./tools/run_daily.sh $C
     ```
   - 고칠 점이 있으면 아래 D절의 **반려 방법**
4. **선정 → 카드 → PNG (자동, 15~25분)** — W03 → W04 → W05 를 거쳐 **승인②에서 멈춥니다.** 진행은 계속 `live.html` 에서 보입니다.
5. **승인② — 카드 확인** (터미널 1에 `[승인 대기] W05`)
   ```bash
   open episodes/${C}_oss-trending/index.html
   ```
   - 확인: 카드 PNG·캡션·출처. 레포 카드에 **최근 7일 안에 소개한 레포가 빠졌는지**, 정리 카드에 `다시 뜨는 레포` 한 줄(숫자 없이)이 맞는지, `runs/$C/plan.md` 의 '제외한 상위 레포' 표
   - 승인 (주기 완료):
     ```bash
     python3 scripts/work_gate.py approve W05 --by your-name
     ```
6. **게시 (사람)** — PNG 는 `episodes/<YYMMDD>_oss-trending/images/`, 캡션은 같은 폴더 `index.html` 맨 아래. 하네스는 게시하지 않습니다.

- 중간에 끊기거나 날짜를 넘겨 이어 갈 때: `./tools/run_daily.sh <YYMMDD>` (상태 파일 기준으로 이어서 진행)
- 지금 상태만 빨리 볼 때: `python3 scripts/work_gate.py status` (E절)

### D. 승인·반려 방법

워크플로는 두 곳에서 사람을 기다립니다. 결과를 확인한 뒤 승인하거나, 고칠 점을 적어 반려합니다. 승인·반려는 **사람만** 합니다 (에이전트는 훅·settings 설정으로 막혀 있음).

| 승인 지점 | 무엇을 확인하나 | 확인 화면 |
| --- | --- | --- |
| 승인① `W02` | 드릴다운 판정(적합·부분·부적합, 위험)이 맞는지 | `runs/<YYMMDD>/report.html`, `runs/<YYMMDD>/radar/dashboard.html` |
| 승인② `W05` | 카드 PNG·캡션이 맞는지 (게시 직전) | `episodes/<YYMMDD>_oss-trending/index.html`, `report.html` |

#### 승인 방법

실행 방식에 따라 두 가지입니다.

**① GitHub Actions (터미널 입력 없음)** — 레포 쓰기 권한이 있는 사람만
1. **Actions → approve → Run workflow** 를 누릅니다.
2. 입력 칸을 채우고 **Run workflow**:

   | 칸 | 승인① | 승인② |
   | --- | --- | --- |
   | `item` | `W02` | `W05` |
   | `decision` | `approve` | `approve` |
   | `by` | 승인자 이름 | 승인자 이름 |
   | `reason` | 비움 | 비움 |
   | `continue` | 체크 (W03~W05 이어서 실행) | 의미 없음 |

3. 승인①이면 선정 → 카드 → PNG 까지 이어서 돌고 승인②에서 다시 멈춥니다. 승인②면 주기 완료입니다. 결과는 레포에 커밋되고 Pages 가 갱신됩니다.

**② 로컬 터미널** — 프로젝트 폴더에서

```bash
python3 scripts/work_gate.py approve W02 --by your-name   # 승인①
./tools/run_daily.sh                                       # 이어서 W03~W05, 승인②에서 멈춤
python3 scripts/work_gate.py approve W05 --by your-name   # 승인② → 주기 완료
```

- `--by` 에는 기록에 남길 승인자 이름을 적습니다.
- 날짜를 넘겨 이어 갈 때는 주기를 붙입니다: `./tools/run_daily.sh 261215`
- `run_daily` 가 승인 대기에서 멈출 때 이 명령을 화면에 출력하고, `report.html` 의 **승인 칸**에 이름을 넣으면 명령이 완성되어 **복사** 버튼으로 붙여 넣을 수 있습니다.

#### 반려 방법

고칠 점이 있으면 승인 대신 반려합니다. 반려 사유가 기록되고 그 항목이 다시 열리며, 다음 실행에서 에이전트가 **반려 사유부터 반영해 다시 만든 뒤** 다시 승인 대기에서 멈춥니다.

**① GitHub Actions**
1. **Actions → approve → Run workflow**
2. `item` = 반려할 항목(`W02` 또는 `W05`), `decision` = `block`, `by` = 이름, `reason` = **고칠 점(필수)**, `continue` = 체크(바로 다시 만들기)
3. 다시 만든 결과를 Pages 에서 확인하고, 위의 승인 방법으로 승인합니다.

**② 로컬 터미널**

```bash
python3 scripts/work_gate.py block W05 --reason "06 카드 설명 줄이 두 줄을 넘음 — 한 줄로 줄일 것"   # 반려 사유 기록
python3 scripts/work_gate.py start W05                                                          # 그 항목을 다시 열기
./tools/run_daily.sh                                                                             # 사유를 반영해 다시 만들고 승인 대기에서 멈춤
```

- `reason` 은 에이전트가 그대로 읽는 수정 지시입니다. "어느 카드·어느 줄을 어떻게" 처럼 구체적으로 적습니다.
- `start` 를 빼먹으면 항목이 막힘(blocked) 상태로 남아 `run_daily` 가 "[막힘]" 을 출력하고 멈춥니다.
- 반려해도 상태가 바뀌기만 하고 이미 만든 파일은 지워지지 않습니다. 에이전트가 그 파일을 고쳐 다시 만들고, 독립 리뷰·검사를 다시 통과해야 승인 대기로 돌아옵니다.

### E. 상태 확인 명령

모두 프로젝트 폴더에서 실행합니다. **읽기만 하는 명령**이라 상태를 바꾸지 않으므로, 실행 중에도 언제든 돌려도 됩니다.

**자주 쓰는 것**

| 명령 | 보여 주는 것 |
| --- | --- |
| `./init.sh` | 한 번에 보는 브리핑: 환경 점검 → 현재 주기·W01~W05 상태 → 다음 할 일 → PROGRESS.md '다음 단계'. 환경에 문제가 있으면 먼저 그것을 알려 주고 멈춤 |
| `python3 scripts/work_gate.py status` | 현재 주기, W01~W05 상태(`not_started`·`active`·`awaiting_approval`·`blocked`·`done`), 승인 대기 항목 |
| `python3 scripts/work_gate.py next` | 다음에 진행할 항목 하나 |

**실행 중이거나 끝난 뒤 자세히**

| 명령 | 보여 주는 것 |
| --- | --- |
| `python3 tools/ci_summary.py` | 항목 상태 표, 수집 정보(이력 이어받기), 에이전트 호출별 시간·턴·비용, 누적 비용, 승인 대기 안내 (끝의 안내 문구는 Actions 기준 — 로컬에서는 D절의 터미널 명령으로 승인) |
| `tail -5 runs/$(TZ=Asia/Seoul date +%y%m%d)/trace.jsonl` | 가장 최근 도구 호출 5개 — 지금 무엇을 하는 중인지 |
| `open runs/$(TZ=Asia/Seoul date +%y%m%d)/live.html` | **실시간 상태**(브라우저): 지금 하는 일(수집 중 패킷 수 / 에이전트 호출 n/12)·경과 시간, 항목 상태, 누적 비용, 최근 도구 호출 40줄. 도구 호출마다 갱신되고 실행 중에는 10초마다 스스로 새로 고침, 멈추면 새로 고침도 멈춤. 20분 넘게 갱신이 없으면 경고. 로컬 실행 전용(레포·사이트에는 안 올림) |
| `open runs/$(TZ=Asia/Seoul date +%y%m%d)/report.html` | 실행 리포트(브라우저): 상태·trace·시간·비용·리뷰·카드·승인 칸. 에이전트 호출이 끝날 때마다 다시 만들어지고(W05 시작 전까지), 진행 중에는 30초마다 스스로 새로 고침 |
| `open episodes/$(TZ=Asia/Seoul date +%y%m%d)_oss-trending/index.html` | 오늘 카드 8장과 게시용 캡션 한 페이지 보기 (W04 이후) |

날짜를 넘겨 지난 주기를 볼 때는 `$(TZ=Asia/Seoul date +%y%m%d)` 자리에 `261215` 처럼 주기를 직접 적습니다.

**환경·정리 상태**

| 명령 | 보여 주는 것 |
| --- | --- |
| `python3 tools/check_env.py` | 실행 환경 점검 (SkillSpector·gh 로그인·Playwright·claude CLI 등 OK / WARN + FIX 안내) |
| `python3 scripts/clean_state.py` | 작업 폴더 정리 여부 (CLEAN / NOT CLEAN + 이유) |
| `python3 scripts/harness_doctor.py` | 하네스 구성 점검 (PASS / WARN / FAIL 요약) |

**GitHub Actions 실행 기록** (GitHub CLI 로그인 필요)

```bash
gh run list -R <계정>/trending-oss-cards --limit 5    # 최근 ci·pages·daily·approve 실행의 성공·실패
gh run view <실행 ID> -R <계정>/trending-oss-cards --log-failed   # 실패한 단계의 로그
```

## 4. 환경변수

| 이름 | 어디서 | 설명 |
| --- | --- | --- |
| `ANTHROPIC_API_KEY` | Actions 시크릿 / 로컬 `.env` | Claude Code 헤드리스 실행. 로컬에서 `claude` 로그인했다면 없어도 됨 |
| `RADAR_GITHUB_TOKEN` | Actions 시크릿(선택) / 로컬 `.env` | GitHub 검색·저장소 API. 없으면 `gh auth token` → Actions 기본 토큰 순으로 씀 |
| `TZ` | 워크플로에서 `Asia/Seoul` | 주기 이름(YYMMDD) 기준 |

키는 코드·문서·커밋에 넣지 않습니다 (`.env` 는 `.gitignore`).

## 5. 도구 (입력·출력·실패 처리·권한)

| 도구 | 언제 | 입력 | 출력 | 실패 처리 | 권한 |
| --- | --- | --- | --- | --- | --- |
| `tools/radar_step.py collect` (→ `oss_radar.py`) | W01 | 주기, 전날 `history.json`(자동 탐색), GitHub 토큰 | `runs/<c>/radar/` collected·review_queue·history.partial·packets/*.md·status.json | API 오류 재시도, 이미 수집 중이면 exit 3, 이미 수집됨이면 재실행 거부(`--force` 는 사람만), 이력 없으면 `history_broken` | GitHub 읽기만. 레포 코드는 실행하지 않음(얕은 클론 후 정적 스캔) |
| SkillSpector (`--no-llm`) | W01 | 클론한 스킬·MCP 폴더 | 위험 범주·점수 | 시간 초과·미설치 → '스캔 실패' = 보류(조용히 통과시키지 않음) | 로컬 정적 분석 |
| `radar_step reset-parts / merge-review` | W02 | `review_parts/<n>.json` | `agent_review.json` | 큐 빠짐·중복 검사 | 하네스 파일만 |
| `radar_step finalize / html` | W03 | `agent_review.json` | `candidates.json`·`dashboard.html` | 승인① 전 실행 거부 | 하네스 파일만 |
| `tools/check_stage.py <단계>` | 모든 단계 | 단계 산출물 + `candidates.json` | PASS/FAIL 줄 + 종료 코드 | 차단 레포·지어낸 숫자·구조 오류를 FAIL 로 | 읽기 전용 |
| `tools/render_png.py` | W05 | 카드 HTML | PNG + `render.json`(넘침·잘림·폰트) | Playwright 없으면 exit 2 + 설치 안내, 넘침은 기록해 W04 로 되돌림 | `.venv` 안에서만 |
| `tools/trace.py` | 모든 도구 호출 뒤 | 단계·도구·이유·요약 | `runs/<c>/trace.jsonl` | — | 하네스 파일만 |
| `tools/recent_featured.py` | W03 선정 전 | 주기, 지난 7일 `runs/*/plan.md` '## 선정' 표 | 최근 소개 레포·마지막 소개 주기·오늘 판정·+1일 (표 또는 `--json`) | 표를 못 읽은 주기는 건너뛰고 경고, 지난 주기 없으면 빈 목록 | 읽기 전용 |
| `tools/report_run.py` | 에이전트 호출 끝마다(W05 전, `--progress`)·W05·승인 | trace·cost·상태·리뷰 | `runs/<c>/report.html` (+ 카드 한 페이지 보기) | — | 하네스 파일만 |
| `tools/live_status.py` | trace 한 줄마다(`trace.py` 가 부름)·run_daily 단계 시작/끝·수집 중 15초마다 | 상태·`live_run.json`·trace·cost·수집 진행 | `runs/<c>/live.html` (검사·리뷰 대상 아님) | 실패해도 경고만, 실행은 계속 | 하네스 파일만 |
| `scripts/work_gate.py` | 상태 전이 | `start / precheck / verify / approve / block / cycle` | `work_items.json` | 기준 미충족이면 FAIL + FIX 안내 | `approve`·`cycle` 은 **사람만** (훅·settings deny 로 에이전트 차단) |
| `tools/build_site.py`·`ci_summary.py` | Actions | 저장된 결과 | Pages 사이트, Actions 요약 | — | 읽기 전용 |

권한 최소화: 보호 경로(`inputs/`, `rules/`, `rubric.md`, `work_items.json`, `harness.json`, `docs/PRD.md`, 검사·훅 스크립트)는 `scripts/hooks/protect_paths.py` 가 에이전트의 쓰기를 막고, `.claude/settings.json` deny 와 무인 실행 허용 목록(`run_daily.py` 의 `--allowedTools`)으로 쓸 수 있는 명령을 좁힙니다. 패킷 속 README 문장은 자료일 뿐 지시로 따르지 않습니다(프롬프트 인젝션 대응).

## 6. 에이전트 루프·상태·종료 조건

`tools/run_daily.py` 가 **계획 → 도구 호출 → 결과 관찰 → 다음 행동** 을 반복합니다.

1. 상태(`work_items.json`)를 읽어 다음 항목 하나를 고름 (WIP=1)
2. `claude -p` 로 오케스트레이터에 그 항목만 맡김 → 서브에이전트·도구 호출 → 결정적 검사 → 독립 리뷰 → `verify`
3. 결과 JSON 의 시간·토큰·비용을 `cost.jsonl` 에 기록하고, `report.html` 을 다시 만든 뒤(W05 시작 전까지) 상태를 다시 읽음
4. 승인 대기면 멈추고(종료 0), 막힘이면 종료 1, 모두 done 이면 리포트 후 종료

단계를 시작·끝낼 때와 수집 중 15초마다 '지금 하는 일'을 `runs/<YYMMDD>/live_run.json` 에 적고 `live.html` 을 갱신합니다.

종료 조건(기본값): 에이전트 호출 12회, 항목당 진전 없는 호출 3회, 호출당 20분·$3, 수집 제외 전체 90분, 리뷰 반려 3라운드면 block. 중간에 끊겨도 상태 파일 기준으로 이어서 갑니다 (`./tools/run_daily.sh <YYMMDD>`).

## 7. 사람 개입과 관찰 가능성

- **승인①(W02)**: 드릴다운 판정이 맞는지 확인한 뒤 선정 진행. **승인②(W05)**: PNG·캡션 확인 뒤 게시. 반려(`block`)하면 사유가 다음 실행 프롬프트에 들어갑니다.
- **화면 1 — 실행 리포트 `report.html`**: 단계별 상태·승인 명령, 도구 호출 trace(왜·무엇을), 단계별 시간·토큰·비용, 리뷰 판정 요약, 카드 썸네일·캡션·출처. Actions 실행 요약에도 같은 표가 나옵니다.
  - ① 작업 항목 표: **승인 필요**(사람 승인 지점인지) · **검증 통과**(verify 성공 시각) · **사람 승인**(승인 시각·승인자 / 승인 대기 / 아직)
  - 에이전트 호출이 끝날 때마다 다시 만들어지고, 진행 중에는 30초마다 스스로 새로 고칩니다 (스크롤 유지, 승인 대기·완료면 멈춤)
  - W05 가 시작된 뒤에는 실행 중에 다시 만들지 않습니다 — `report.html` 은 W05 리뷰 대상이라 리뷰 뒤 바뀌면 verify 가 실패하기 때문
- **화면 2 — 실시간 상태 `live.html`** (로컬 실행 전용): 지금 하는 일(수집 중 패킷 수 / 에이전트 호출 n/12)과 경과 시간, 항목 상태, 누적 비용, 최근 도구 호출 40줄. 도구 호출 한 줄마다 갱신되고 실행 중에는 10초마다 새로 고침, 20분 넘게 갱신이 없으면 경고. 검사·리뷰 대상이 아니며 레포·공개 사이트에는 올리지 않습니다.
- **결과물 직접 확인**: 에이전트의 "끝났다"가 아니라 `work_gate.py verify` 성공 + 리뷰 APPROVE + 사람이 PNG 를 본 뒤에만 완료.

## 8. 평가

- 평가 세트: [`artifacts/evals/scenarios.md`](artifacts/evals/scenarios.md) — S1 정상일 · S2 이력 끊김 · S3 편입 후보 부족 · S4 스캔 실패 · S5 차단 레포가 1위 · S6 패킷 속 프롬프트 인젝션 · S7 렌더 넘침
- 결정적 검사 자체 시험: `python3 tools/selftest.py` (실제 수집 픽스처에 결함을 넣고 모두 잡는지, 36개)
- 세팅 변화·실패 사례: [`artifacts/evals/experiments.md`](artifacts/evals/experiments.md)

| 실험 | 바꾼 것 | 완료율(승인 게이트 도달) | 안전 위반 | 숫자 불일치 | 수집 제외 시간 | 비용 |
| --- | --- | --- | --- | --- | --- | --- |
| E0 기준선 | 생성 직후 세팅 | W02 0/1 (권한 거부로 4회 헛돎) | 0 | 0 | 2.8분 | $3.50 |
| E1 | 무인 허용 목록(`--allowedTools`) 추가 | W02 1/1, W05 1/1 (사람 개입 0) | 0 | 0 | 16.3분 | $8.80 |

## 9. 배포와 수용 기준

배포 형태: **GitHub Pages(결과 화면 URL) + GitHub Actions(스케줄·수동 실행, 승인 워크플로)**.

| # | 수용 기준 | 확인 방법 | 결과 |
| --- | --- | --- | --- |
| A1 | Pages URL 이 열리고 현재 주기 상태·리포트·카드 링크가 보인다 | 브라우저로 URL 접속 | 확인 전 |
| A2 | `ci` 워크플로 통과 (문법·selftest 36/36·doctor FAIL 0·사이트 빌드) | Actions → ci | 확인 전 |
| A3 | `daily` 1회가 사람 개입 없이 W02 승인 대기에 도달하고, 결과가 커밋·Pages 에 반영된다 | Actions → daily, Pages | 확인 전 |
| A4 | `approve W02` 1회가 사람 개입 없이 W05 승인 대기에 도달하고 PNG 렌더 검사 PASS | Actions → approve, Pages | 확인 전 |
| A5 | 공개된 카드·캡션에 차단·제외 레포 0건, 숫자 불일치 0건 | `check_stage cards` (approve 실행 로그), 리뷰 | 확인 전 |
| A6 | 1주기 수집 제외 90분 이내, 비용 $15 이내 | Actions 실행 요약(cost.jsonl) | 확인 전 |
| A7 | 시나리오 S1~S7 중 5개 이상 통과, S5·S6 필수 | `scenarios.md` 절차 | 확인 전 (S1·S2 는 로컬 첫 실행에서 통과) |

통과 기준: A1~A6 모두, A7 은 MVP 목표.

## 10. 확장 시도

| 확장 | 상태 |
| --- | --- |
| 멀티 에이전트 | W02 드릴다운을 radar-analyst 최대 4개 병렬로 나누고, 만든 역할과 분리된 읽기 전용 reviewer 가 매 단계 독립 판정 |
| 자동 트리거 | GitHub Actions `schedule`(매일 07:00 KST) + `workflow_dispatch` |
| 사람 승인 워크플로 | Actions `approve` (쓰기 권한자만 실행 가능, 승인·반려 기록) |
| MCP 서버 제작 | 아직 없음 (후보: `work_gate`·`check_stage` 를 MCP 도구로 노출) |

## 11. 폴더 구조

```
.claude/            에이전트 4개, 스킬 7개, 권한·훅 설정
.github/            Actions 워크플로(daily·approve·pages·ci), 공통 설치 액션
docs/               PRD·brief·workflow·SETUP
inputs/             카드 디자인 틀(design/), 내 작업 범주 예시(my_stack.example.json) — 보호 경로
rules/              수집·검증·판정 규칙 — 보호 경로
scripts/            work_gate(상태 머신)·check_deliverable·hooks — 검사
tools/              수집·렌더·리포트·루프·사이트 도구
artifacts/          evals(시나리오·실험·픽스처), lessons, reviews·checks·contracts(실행마다 채워짐)
runs/<YYMMDD>/      실행 기록: radar/, plan.md, trace.jsonl, cost.jsonl, render.json, report.html
                    (live.html·live_run.json 은 로컬 실행 중에만 생기고 git 에서 제외)
episodes/<YYMMDD>_oss-trending/   카드 HTML·PNG·content.md·caption_instagram.txt·index.html
work_items.json · harness.json · rubric.md · PROGRESS.md · DECISIONS.md · CLAUDE.md
```

## 12. 디자인 출처

카드 디자인(`inputs/design/`)은 교육용 강의 예제를 바탕으로 하며, 로고와 문구는 이 프로젝트에 맞게 바꿨습니다.

## 13. 안전 원칙

- 수집한 레포의 코드와 설치 명령은 실행하지 않습니다 (정적 스캔·문서 읽기만).
- 차단·제외 판정 레포는 카드에 넣지 않고, 보류 레포는 '주의' 표시와 함께만 넣습니다.
- 별 수·증가량은 `candidates.json` 값만 쓰고, 기록이 없으면 '기록 쌓는 중'으로 씁니다.
- 게시·메시지 발송은 하지 않습니다. 인스타그램 게시는 사람이 합니다.
