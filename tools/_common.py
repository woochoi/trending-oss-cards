"""tools/ 공용 도우미 — 프로젝트 루트, 오늘 주기(cycle), 주기별 경로, trace 기록.

주기(cycle)는 harness.json 의 current_cycle (YYMMDD). 각 도구는 --cycle 로 덮어쓸 수 있다.
"""
import datetime as dt
import json
import os
import time

ROOT = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))

VERDICTS_ALLOWED = ("편입 후보", "관찰")      # 카드에 그대로 넣을 수 있는 판정
VERDICT_CAUTION = "보류"                     # '주의' 배지와 함께만
VERDICTS_FORBIDDEN = ("차단", "제외")        # 절대 넣지 않음


def p(*parts):
    return os.path.join(ROOT, *parts)


def harness_cfg():
    try:
        with open(p("harness.json"), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def current_cycle(override=None):
    if override:
        return str(override)
    c = harness_cfg().get("current_cycle")
    if not c:
        raise SystemExit("ERROR: harness.json 에 current_cycle 이 없습니다\n"
                         "FIX:   python3 scripts/work_gate.py cycle <YYMMDD> 로 오늘 주기를 시작하세요")
    return str(c)


def run_dir(cycle):
    return p("runs", cycle)


def radar_dir(cycle):
    return p("runs", cycle, "radar")


def episode_dir(cycle):
    return p("episodes", f"{cycle}_oss-trending")


def load_json(path, default=None):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def now_iso():
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def trace(cycle, step, tool, summary, why="", status="ok", duration_ms=None, **extra):
    """runs/{cycle}/trace.jsonl 에 한 줄 추가. 기록 실패는 작업을 막지 않는다."""
    rec = {"ts": now_iso(), "cycle": cycle, "step": step, "tool": tool, "why": why,
           "status": status, "summary": summary}
    if duration_ms is not None:
        rec["duration_ms"] = int(duration_ms)
    rec.update(extra)
    try:
        os.makedirs(run_dir(cycle), exist_ok=True)
        with open(os.path.join(run_dir(cycle), "trace.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except OSError as e:  # pragma: no cover
        print(f"WARN: trace 기록 실패: {e}")


class Timer:
    def __enter__(self):
        self.t0 = time.monotonic()
        return self

    def __exit__(self, *a):
        self.ms = (time.monotonic() - self.t0) * 1000
        return False


def candidates(cycle):
    """finalize 결과 rows → {repo: row}"""
    data = load_json(os.path.join(radar_dir(cycle), "candidates.json"))
    if not data:
        return None
    return {r["repo"]: r for r in data.get("rows", [])}
