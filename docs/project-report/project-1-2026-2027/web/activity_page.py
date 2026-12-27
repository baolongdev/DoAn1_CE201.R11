"""activity.json for the project site: how many commits and how many scored runs each day had.

    python3 activity_page.py --data ~/robotarm-vla --out ~/robotarm-vla/report_web

Commits: the current branch of the repos that anybody can open, by author date (the control repo is private: its activity is not published). Only counts leave the repos, no titles and no names.
Runs: the rows of runs.json. A result file holds no date, so a run gets the day its result file was last written, on the machine that ran it.
"""

from __future__ import annotations

import argparse
import json
import subprocess
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

from data_page import GRIDS, METHODS, ROUNDS, rows
from gallery import GROUPS

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
REPOS = {"Báo cáo và tài liệu": REPO}
VIETNAM = timezone(timedelta(hours=7))


def day(seconds: float) -> str:
    return datetime.fromtimestamp(seconds, VIETNAM).strftime("%Y-%m-%d")


def commits() -> Counter:
    found = Counter()
    for name, folder in REPOS.items():
        if not (folder / ".git").exists():
            raise SystemExit(f"{name}: no git repo in {folder}")   # git would silently count the parent repo instead
        times = subprocess.run(["git", "-C", str(folder), "log", "--format=%at"], capture_output=True, text=True, check=True).stdout.split()
        found.update((day(int(t)), name) for t in times)
    return found


def runs(data: Path) -> Counter:
    """The same files as data_page.rows, counted by the day each was written."""
    found = Counter()

    def add(path: Path, group: str, n: int) -> None:
        found[day(path.stat().st_mtime), group] += n

    lines = lambda path: path.read_text().splitlines()  # noqa: E731
    for name in METHODS:
        path = data / "method_study" / f"{name}.jsonl"
        add(path, "So sánh phương pháp", len(lines(path)))
    for folder in (data / "method_study/vla", data / "report_study/vla"):
        for path in folder.glob("*.json"):
            add(path, "SmolVLA", 1)
    for path in (data / "report_study/results").glob("*.jsonl"):
        for experiment, n in Counter(json.loads(line)["experiment"] for line in lines(path)).items():
            if experiment in GROUPS:
                add(path, GROUPS[experiment], n)
    for folder, (group, _) in ROUNDS.items():
        for path in (data / "round3" / folder / "results").glob("*.jsonl"):
            add(path, group, len(lines(path)))
    for folder in GRIDS:
        for path in (data / "round3" / folder / "results").glob("*.jsonl"):
            add(path, "Vùng làm việc, bản 3 và bản 3.1", len(lines(path)))
    return found


def by_day(found: Counter) -> list[dict]:
    days: dict[str, list] = {}
    for (date, name), n in sorted(found.items(), key=lambda item: (item[0][0], -item[1])):
        days.setdefault(date, []).append([name, n])
    return [{"date": date, "parts": parts} for date, parts in days.items()]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path.home() / "robotarm-vla")
    parser.add_argument("--out", type=Path, default=Path.home() / "robotarm-vla/report_web")
    args = parser.parse_args()
    tested = runs(args.data)
    by_group = Counter(row[0] for row in rows(args.data))
    counted = Counter()
    for (_, group), n in tested.items():
        counted[group] += n
    if counted != by_group:
        raise SystemExit(f"the days do not add up to the table of runs: {counted - by_group} {by_group - counted}")
    result = {"commits": by_day(commits()), "runs": by_day(tested)}
    (args.out / "activity.json").write_text(json.dumps(result, ensure_ascii=False))
    print(f"{args.out}/activity.json: {len(result['commits'])} ngày có commit, {len(result['runs'])} ngày có lượt chạy, {sum(counted.values())} lượt")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
