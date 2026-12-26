"""The page "Lệnh đi qua các tầng": every run of PROTOCOL part 5, and the first runs of each kind of parts 7, 8 and 13
(version 3 on tables that are not ready for the sentence; versions 3.1 and 3.3), drawn as a timeline over the five layers.

    python3 trace_page.py --data ~/robotarm-vla --out ~/robotarm-vla/report_web
Writes lenh-qua-tang.html (and copies the run videos, if rendered). Standard library only."""

from __future__ import annotations

import argparse
import collections
import html
import json
import math
import re
import shutil
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "control/VlaRunner"))
import layer_story  # noqa: E402
from layer_story import CODE, LANES, STEP, TITLE, failure  # noqa: E402

THING = {"red_cube": "khối đỏ", "blue_cube": "khối xanh dương", "green_cube": "khối xanh lá", "can": "lon", "finger_left": "ngón trái", "finger_right": "ngón phải", "the table": "mặt bàn"}


def plain(text: str) -> str:
    """The arm-server gives its reasons in English ("waypoint 4 collides: red_cube in the hand vs the table"): the same in the page's language."""
    def thing(name: str) -> str:
        if name.endswith(" in the hand"):
            return f"{thing(name.removesuffix(' in the hand'))} đang cầm"
        return THING.get(name) or ("vật lạ" if name.startswith("unknown") else f"khâu {name[4:]} của tay" if name.startswith("link") else name)

    text = re.sub(r"(vật lạ) \d+", r"\1", text)  # the number is only the server's name for it
    name = r"(the table|\w+(?: in the hand)?)"
    text = re.sub(rf"the leg to waypoint (\d+) collides on the way: {name} vs {name}", lambda m: f"trên đường tới điểm {m[1]}, {thing(m[2])} chạm {thing(m[3])}", text)
    text = re.sub(rf"waypoint (\d+) collides: {name} vs {name}", lambda m: f"ở điểm {m[1]} của đường đi, {thing(m[2])} chạm {thing(m[3])}", text)
    return re.sub(rf"waypoint (\d+) collides: {name} below the floor", lambda m: f"ở điểm {m[1]} của đường đi, {thing(m[2])} thấp hơn mặt bàn", text)


def describe(entry: dict) -> str:
    return plain(layer_story.describe(entry))


def steps(trace: list[dict], run: dict) -> list[dict]:
    return [{**e, "say": plain(e["say"])} for e in layer_story.steps(trace, run)]


KIND = {"cube": "Gắp đặt thường", "cube_plastic": "Vật trơn (ma sát 0,35)", "tower": "Xếp tháp 3 khối", "occupied": "Chỗ đặt có vật",
        "too_far": "Ngoài tầm với", "missing": "Thiếu vật", "mm_spatial": "Chọn theo vị trí", "mm_semantic": "Mô tả bằng vật quen",
        "mm_refuse": "Vật không có trên bàn", "not_understood": "Câu không hiểu được",
        "r3_detour": "Bản 3 · vật lạ chắn đường", "r3_occupied": "Bản 3 · dời vật ở chỗ đặt", "r3_covered": "Bản 3 · khối bị đè", "r3_hemmed": "Bản 3 · khối bị kẹp giữa",
        "r3_goal": "Bản 3 · đổi chỗ, xếp tháp, dọn chỗ", "r3_no": "Bản 3 · người dùng đáp “không”", "r3_old": "Bản cũ · vật lạ chắn đường",
        "r3_plain": "Bản 3 · cảnh thường", "r3_word": "Bản 3 · đổi một chữ trong câu",
        "r31_lean": "Bản 3.1 · nghiêng tay tránh vật", "r31_far": "Bản 3.1 · khối ở xa", "r31_stack": "Bản 3.1 · đặt lên khối khác", "r31_slippery": "Bản 3.1 · khối trơn",
        "r31_detour": "Bản 3.1 · vật lạ chắn đường", "r31_occupied": "Bản 3.1 · dời vật ở chỗ đặt", "r31_covered": "Bản 3.1 · khối bị đè", "r31_hemmed": "Bản 3.1 · khối bị kẹp giữa",
        "r31_goal": "Bản 3.1 · đổi chỗ, xếp tháp, dọn chỗ", "r31_plain": "Bản 3.1 · cảnh thường",
        "r33_hold": "Bản 3.3 · giữ vật giữa hai câu", "r33_can": "Bản 3.3 · lon 150 g", "r33_detour": "Bản 3.3 · vật lạ chắn đường", "r33_plain": "Bản 3.3 · cảnh thường",
        "r33_goal": "Bản 3.3 · đổi chỗ, xếp tháp, dọn chỗ", "r33_hemmed": "Bản 3.3 · khối bị kẹp giữa"}
# Part 7: how many runs of each kind the page shows, first seeds first; every run of version 3 that failed is shown as well.
SHOWN = {("detour", "full"): 8, ("occupied", "full"): 4, ("covered", "full"): 4, ("hemmed", "full"): 4, ("goal", "full"): 6, ("occupied", "no"): 2, ("covered", "no"): 2, ("detour", "old"): 8}
# Part 8, the same rule; and the first four runs in which the hand leant to a side to get past something.
SHOWN_31 = {("far", "full"): 4, ("stack", "full"): 2, ("slippery", "full"): 3}
FAR_PAIRS = 3
# Part 13, the same rule. The pairs next to version 3.2 are the first scenes with a can: held between two sentences, and in one sentence.
SHOWN_33 = {("hold", "full"): 3, ("can", "full"): 3, ("detour", "full"): 2, ("plain", "full"): 2}
PAIRS_33 = 3
# Part 11, the can: pairs of version 3.1 and 3.2, first scenes first; and the first scenes in which version 3.2 failed while a can put down
# slightly tilted still rocked until it fell, next to the same scenes with that corrected.
CAN_PAIRS, CAN_ROCKING, CAN_SPLIT_M = 8, 4, 0.45
MUST_REFUSE = {"occupied", "too_far", "missing", "mm_refuse", "not_understood"}


def finished(folder: Path) -> bool:
    return (folder / "finished").exists() or (folder.parent.name == "test33" and finished(folder.parent)) or (folder.name == "test" and (folder / "done.log").exists())


def load(folder: Path) -> list[dict]:
    runs = [json.loads(line) for path in sorted((folder / "results").glob("layers*.jsonl")) for line in path.read_text().splitlines() if line.strip()]
    return sorted(runs, key=lambda r: (list(KIND).index(r["condition"]), r["seed"]))


def results_of(folder: Path) -> list[dict]:
    rows = [json.loads(line) for path in sorted((folder / "results").glob("*.jsonl")) for line in path.read_text().splitlines()]
    return sorted(rows, key=lambda r: (r["family"], r["condition"], r["seed"]))


def steps_named(run: dict, *names: str) -> list[dict]:
    return [e for report in run["reports"] for e in report["layers"]["trace"] if e["step"] in names]


def choose(folder: Path) -> list[dict]:
    """The runs of part 7, 8 or 13 that the page shows, by the rules in SHOWN, SHOWN_31 and SHOWN_33."""
    later = folder.name == "test31"
    rule = SHOWN_33 if folder.parent.name == "test33" else SHOWN_31 if later else SHOWN
    seen: collections.Counter = collections.Counter()
    out = []
    for r in results_of(folder):
        kind = (r["family"], r["condition"])
        seen[kind] += 1
        leant = later and r["condition"] == "full" and r["success"] and any(e["outcome"] == "ok" for e in steps_named(r, "lean"))
        seen["leant"] += leant
        r["leant"] = leant and seen["leant"] <= 4
        if seen[kind] <= rule.get(kind, 0) or r["leant"] or (r["condition"] == "full" and not r["success"]):
            out.append(r)
    return out


def said(r: dict) -> str:
    """The user's words; the family `hold` has two sentences."""
    return "”, rồi “".join(report["text"] for report in r["reports"]) if r["family"] == "hold" else r["text"]


def load_round_three(folder: Path) -> list[dict]:
    """Runs of part 7, 8 or 13 in the shape of part 5. A question and its answer are two commands: their traces are joined."""
    if not finished(folder):
        return []
    mark = "r33_" if folder.parent.name == "test33" else "r31_" if folder.name == "test31" else "r3_"
    scenes = {s["key"]: s for s in json.loads((folder / "scenes.json").read_text())}
    out = []
    for r in choose(folder):
        trace, seconds, since = [], collections.Counter(), 0.0
        for report in r["reports"]:
            trace += [{**e, "t": round(e["t"] + since, 3)} | ({"question": report["message"]} if e["step"] == "ask" else {}) for e in report["layers"]["trace"]]
            seconds.update(report["seconds"])
            since += report["seconds"]["total"]
        kind = mark + (r["condition"] if r["condition"] != "full" else "lean" if r["leant"] else r["family"])
        out.append({"key": f"{r['condition']}_{r['key']}", "condition": kind, "seed": r["seed"], "text": said(r), "success": r["success"], "claimed": r["claimed"], "code": r["code"], "hit": r["hit"],
                    "actions": r["reports"][0]["actions"], "start": {o["id"]: o["pos"] for o in scenes[r["key"]]["objects"]}, "seconds": dict(seconds),
                    "boxes": {o["id"]: [*o["size"], round(2 * math.asin(o["rot"][2]), 3)] for o in scenes[r["key"]]["objects"] if o["id"].startswith("Box")},
                    "layers": {"trace": trace, "summary": r["reports"][-1]["layers"]["summary"], "language": r["reports"][0]["layers"].get("language", {})}})
    return sorted(out, key=lambda r: (list(KIND).index(r["condition"]), r["seed"]))


FAMILY = (("detour", "Vật lạ chắn đường", "hộp cao robot không biết, đứng giữa khối và chỗ đặt"), ("occupied", "Chỗ đặt có vật", "một khối khác đang ở đó"),
          ("covered", "Khối bị đè", "khối khác nằm trên khối cần gắp"), ("hemmed", "Khối bị kẹp giữa", "hai khối áp sát, không đủ chỗ cho ngón tay"),
          ("plain", "Cảnh thường", "không có gì cản, để chắc bản mới không kém đi"))
GOALS = (("đổi", "Đổi chỗ hai khối"), ("xếp", "Xếp tháp ba khối"), ("dọn", "Dọn chỗ rồi đặt"))


def score(got: list[dict]) -> dict:
    return {"ok": sum(r["success"] for r in got), "n": len(got), "hit": sum(bool(r["hit"]) for r in got), "falseDone": sum(r["claimed"] and not r["success"] for r in got)}


def clip_data(r: dict, label: str, video) -> dict:
    """One run as a card: what was said, how it ended, its video."""
    key = f"{r['condition']}_{r['key']}"
    thing = {"Cube_Red": "khối đỏ", "Cube_Blue": "khối xanh dương", "Cube_Green": "khối xanh lá", "Can": "lon"}
    hit = "; ".join(f"{thing.get(k, 'hộp lạ')} bị xê dịch {v['shift_mm']:.0f} mm" + (", đổ" if v["tilt_deg"] > 20 else "") for k, v in r["hit"].items())
    if r["condition"] == "no":
        say = "Không vật nào xê dịch" if r["success"] else "Đã động vào vật"
    else:
        say = "Đạt" if r["success"] else "Va vào vật khác" if r["hit"] else "Báo xong nhưng sai" if r["claimed"] else "Không làm được, báo lý do"
    words = "Robot báo đã xong" if r["claimed"] else plain(r["message"][:1].upper() + r["message"][1:])
    return {"key": key, "kind": r["family"] if r["condition"] == "full" else r["condition"], "kindLabel": label, "seed": r["seed"], "text": said(r), "ok": r["success"], "verdict": say,
            "video": video(key), "asked": r["asked"], "note": f"{words.rstrip('.')}. {hit[:1].upper()}{hit[1:]}." if hit else f"{words.rstrip('.')}, sau {r['seconds']:.0f} giây."}


NEXT_FAMILY = (*FAMILY[:4], ("goal", "Đổi chỗ, xếp tháp, dọn chỗ", "một câu, nhiều lần gắp"), FAMILY[4], ("far", "Khối ở xa", "cách chân robot 49–56 cm, tay thẳng đứng không với tới"),
               ("stack", "Đặt lên khối khác", "đòi hỏi chính xác hơn: lệch không quá 2 cm"), ("slippery", "Khối trơn", "ma sát 0,35 thay cho 1,0"))


def round_four_data(folder: Path, video) -> dict | None:
    """The part "next" of round3.json: version 3.1 against version 3 (PROTOCOL part 8)."""
    if not finished(folder):
        return None
    by = collections.defaultdict(list)
    for r in results_of(folder):
        r["slipped"] = bool(steps_named(r, "check_grasp", "check_carry"))
        by[r["family"], r["condition"]].append(r)
    count = lambda got: {**score(got), "slipped": sum(r["slipped"] for r in got)}  # noqa: E731

    def p(new: list[dict], old: list[dict], what: str) -> float:
        """McNemar, exact, on the scenes both ran."""
        a, b = {r["key"]: r[what] for r in new}, {r["key"]: r[what] for r in old}
        only_a, only_b = sum(a[k] and not b[k] for k in a.keys() & b.keys()), sum(b[k] and not a[k] for k in a.keys() & b.keys())
        n = only_a + only_b
        return min(1.0, 2 * sum(math.comb(n, i) for i in range(min(only_a, only_b) + 1)) / 2 ** n) if n else 1.0

    groups = {key: [by[key, c] for c in ("v3", "full")] for key, *_ in NEXT_FAMILY}
    six = [[r for key, *_ in NEXT_FAMILY[:6] for r in groups[key][i]] for i in (0, 1)]
    row = lambda old, new: {"old": count(old), "now": count(new), "p": p(new, old, "success"), "slipP": p(new, old, "slipped")}  # noqa: E731
    far = {r["key"]: r for r in groups["far"][0]}
    return {"runs": sum(map(len, by.values())), "families": [{"id": key, "label": label, "what": what, **row(*groups[key])} for key, label, what in NEXT_FAMILY], "six": row(*six),
            "see": score(by["detour", "see"]), "seeP": p(by["detour", "full"], by["detour", "see"], "success"),
            "pairs": [{"seed": r["seed"], "text": r["text"], "box": "khối cách chân robot 49–56 cm", "old": clip_data(far[r["key"]], "Bản 3", video), "now": clip_data(r, "Bản 3.1", video)} for r in groups["far"][1][:FAR_PAIRS]]}


def round_three_data(folder: Path, video) -> dict | None:
    """round3.json: version 3 against the version before it, for the page "Bản cũ và bản 3"."""
    if not finished(folder):
        return None
    rows = results_of(folder)
    scenes = {s["key"]: s for s in json.loads((folder / "scenes.json").read_text())}
    by = collections.defaultdict(list)
    for r in rows:
        by[r["family"], r["condition"]].append(r)

    def clip(r: dict, label: str) -> dict:
        return clip_data(r, label, video)

    families = []
    for key, label, what in FAMILY:
        entry = {"id": key, "label": label, "what": what, "old": score(by[key, "old"]), "now": score(by[key, "full"])}
        families.append(entry | ({"see": score(by[key, "see"])} if by[key, "see"] else {}))
    hard = ("occupied", "covered", "hemmed")
    first = sorted(r["first_motion_s"] for f in ("plain", "word") for r in by[f, "full"] if r["first_motion_s"])
    old = {r["key"]: r for r in by["detour", "old"]}
    pairs = []
    for r in by["detour", "full"][:SHOWN["detour", "full"]]:
        box = next(o["size"] for o in scenes[r["key"]]["objects"] if o["id"].startswith("Box"))
        if r["key"] in old:
            pairs.append({"seed": r["seed"], "text": r["text"], "box": f"hộp lạ cao {100 * box[2]:.0f} cm, đáy {100 * box[0]:.0f} × {100 * box[1]:.0f} cm", "old": clip(old[r["key"]], "Bản cũ"), "now": clip(r, "Bản 3")})
    label = {k: t for k, t, _ in FAMILY}
    clips = [clip(r, label[f]) for f in hard for r in by[f, "full"][:SHOWN[f, "full"]]] + [clip(r, "Mục tiêu nhiều bước") for r in by["goal", "full"][:SHOWN["goal", "full"]]] \
        + [clip(r, "Người dùng đáp “không”") for f in ("occupied", "covered") for r in by[f, "no"][:SHOWN[f, "no"]]]
    return {"runs": len(rows), "families": families, "messy": {c: score([r for f in hard for r in by[f, w]]) for c, w in (("old", "old"), ("now", "full"))},
            "goal": [{"label": name, "seconds": round(statistics.median(r["seconds"] for r in got), 1), **score(got)} for word, name in GOALS if (got := [r for r in by["goal", "full"] if r["text"].startswith(word)])],
            "no": score([r for f in hard for r in by[f, "no"]]), "pairs": pairs, "clips": clips,
            "firstMotion": {"n": len(first), "mean": round(statistics.fmean(first), 3), "median": round(statistics.median(first), 3), "p95": round(first[min(len(first) - 1, int(0.95 * len(first)))], 3), "max": first[-1]}}


def language_data(numbers: Path) -> dict | None:
    """L1 version 7 against 8 on the sentences written for that test (part 7d of the plan), as report_figures.py counted them."""
    counts = json.loads(numbers.read_text()).get("round_three", {}).get("language") if numbers.exists() else None
    if not counts:
        return None
    return {"kinds": [{"label": label, "old": counts[f"C {key}"]["v7"], "now": counts[f"C {key}"]["v8"]}
                      for key, label in (("total", "Tất cả câu mới"), ("khong_gian", "Chọn vật theo vị trí"), ("ngu_nghia", "Tả vật bằng vẻ ngoài"), ("tu_choi", "Vật không có trên bàn"))]}


def cell(c: dict) -> dict:
    return {"ok": c["wins"], "n": c["n"], "hit": c["hit"], "falseDone": c["false_done"], "slipped": c["slipped"]}


def paired(m: dict) -> dict:
    return {"old": m["old"], "now": m["new"], "p": m["p"], "n": m["n"]}


CAN_WRONG = {"grasp_failed": "gắp hụt lon", "dropped": "làm rơi lon khi đang mang", "misplaced": "lon không đứng đúng chỗ sau khi đặt"}


def can_clip(r: dict, label: str, video) -> dict:
    """A run with the can as a card. The robot's last words ("no can in view") do not say what went wrong before, so the note says it first."""
    clip = clip_data(r, label, video)
    wrong = collections.Counter(CAN_WRONG[e["outcome"]] for e in steps_named(r, "check_grasp", "check_carry", "check_place") if e["outcome"] in CAN_WRONG)
    if not wrong:
        return clip
    what = ", ".join(w if n == 1 else f"{w} {n} lần" for w, n in wrong.items())
    said = clip["note"] if r["claimed"] else f"Cuối cùng robot báo “{r['message'].rstrip('.')}”, sau {r['seconds']:.0f} giây."
    return {**clip, "note": f"{what[:1].upper()}{what[1:]}{', rồi gắp lại được' if r['success'] else ''}. {said}"}


def can_data(numbers: Path, folder: Path, video) -> dict | None:
    """The part "can" of round3.json: the 150 g can, version 3.2 against 3.1 on three benches (PROTOCOL part 11). `video(bench, key)` is the clip's place."""
    r = json.loads(numbers.read_text()).get("can") if numbers.exists() else None
    if not r:
        return None
    pairs, rocking, reach = [], [], []
    if (folder / "finished").exists():
        runs = {(bench, x["condition"], x["key"]): x for bench in ("soft", "rim") for x in results_of(folder / bench)}
        clip = lambda bench, condition, key, label: can_clip(runs[bench, condition, key], label, lambda k: video(bench, k))  # noqa: E731
        scene = lambda key: {"seed": runs["rim", "full", key]["seed"], "text": runs["rim", "full", key]["text"], "box": "lon nặng 150 g"}  # noqa: E731
        keys = sorted((k for b, c, k in runs if (b, c) == ("rim", "full")), key=lambda k: runs["rim", "full", k]["seed"])
        pairs = [{**scene(k), "old": clip("rim", "v31", k, "Bản 3.1"), "now": clip("rim", "full", k, "Bản 3.2")} for k in keys[:CAN_PAIRS]]
        rocking = [{**scene(k), "old": clip("soft", "full", k, "Chưa sửa"), "now": clip("rim", "full", k, "Đã sửa")} for k in keys if not runs["soft", "full", k]["success"]][:CAN_ROCKING]
        # Where the weight decides: the scenes split by the can's distance from the base. The split was chosen after seeing the results.
        away = {s["key"]: math.hypot(*next(o["pos"] for o in s["objects"] if o["id"] == "Can")[:2]) for s in json.loads((folder / "rim/scenes.json").read_text())}
        for far in (False, True):
            group = [k for k in keys if (away[k] > CAN_SPLIT_M) == far]
            reach.append({"far": far, "n": len(group), "old": sum(runs["rim", "v31", k]["success"] for k in group), "now": sum(runs["rim", "full", k]["success"] for k in group)})
    return {"runs": r["runs"], "scenes": r["scenes"], "stray": paired(r["N4"]), "put": paired(r["also"]["put"]), "pairs": pairs, "rocking": rocking, "rockingP": r["N2"]["p"], "reach": reach, "splitCm": round(100 * CAN_SPLIT_M),
            "benches": [{"id": bench, "label": label, "note": note, "old": cell(r["cells"][bench]["v31"]), "now": cell(r["cells"][bench]["full"]), "p": done["p"]}
                        for bench, label, note, done in (("hard", "Mô hình ngón kẹp cũ", "lon trôi dần giữa hai ngón", r["N5"]), ("soft", "Thêm đệm ngón đàn hồi", "lon được đẩy về giữa hai ngón", r["also"]["soft done"]),
                                                         ("rim", "Thêm bản sửa lon lắc", "lon đặt hơi nghiêng thì đứng yên lại", r["N1"]))]}


def weight_data(numbers: Path, folder: Path) -> dict | None:
    """The part "weight" of round3.json: version 3.2 against 3.1 with two models of the grip (PROTOCOL part 10), as report_figures.py counted them."""
    r = json.loads(numbers.read_text()).get("round_five") if numbers.exists() else None
    if not r or not (folder / "lines.json").exists():
        return None
    return {"runs": r["runs"], "scenes": r["scenes"], "stray": paired(r["M1"]), "put": paired(r["M2"]),
            "benches": [{"id": bench, "label": label, "old": cell(r["cells"][bench]["v31"]), "now": cell(r["cells"][bench]["full"]), "p": done["p"], "slipP": slip["p"]}
                        for bench, label, done, slip in (("hard", "Mô hình ngón kẹp cũ", r["also"]["hard done"], r["M5"]), ("soft", "Đệm ngón đàn hồi", r["M3"], r["also"]["soft slips"]))],
            "benchSlipP": r["M4"]["p"], "lines": json.loads((folder / "lines.json").read_text())}


SIX = (("cubes", "Khối", "chín loại tình huống"), ("can", "Lon 150 g", "một câu, gắp rồi đặt"))


def round_six_data(folder: Path, video) -> dict | None:
    """The part "six" of round3.json: version 3.3 against 3.2 on the same new scenes (PROTOCOL part 13). Counted as round3/analyse33.py does: done = in place and let go."""
    if not finished(folder):
        return None
    rows = [r for part in ("soft", "can") for r in results_of(folder / part)]
    new, old = ({r["key"]: r for r in rows if r["condition"] == c} for c in ("full", "v32"))
    good = lambda r: bool(r["success"] and r["let_go"])  # noqa: E731
    count = lambda got: {**score(got), "ok": sum(map(good, got))}  # noqa: E731

    def versus(keys: list[str]) -> dict:
        only_new, only_old = sum(good(new[k]) and not good(old[k]) for k in keys), sum(good(old[k]) and not good(new[k]) for k in keys)
        n = only_new + only_old
        p = min(1.0, 2 * sum(math.comb(n, i) for i in range(min(only_new, only_old) + 1)) / 2 ** n) if n else 1.0
        return {"old": count([old[k] for k in keys]), "now": count([new[k] for k in keys]), "onlyNew": only_new, "onlyOld": only_old, "p": p}

    keys = sorted(new.keys() & old.keys(), key=lambda k: new[k]["seed"])
    family = lambda name: [k for k in keys if new[k]["family"] == name]  # noqa: E731
    held, rest = family("hold"), [k for k in keys if new[k]["family"] != "hold"]
    same = versus(rest)
    gap, n = same["onlyNew"] - same["onlyOld"], len(rest)
    error = math.sqrt(max(same["onlyNew"] + same["onlyOld"] + 1 - gap ** 2 / n, 0)) / n

    def times(ks: list[str], field: str) -> dict:
        """Medians over the scenes that both versions did."""
        pairs = [(old[k][field], new[k][field]) for k in ks if good(old[k]) and good(new[k]) and old[k][field] is not None and new[k][field] is not None]
        return {"old": round(statistics.median(a for a, _ in pairs), 2), "now": round(statistics.median(b for _, b in pairs), 2), "faster": sum(b < a for a, b in pairs), "n": len(pairs)}

    kinds = {"can": family("can"), "cubes": [k for k in rest if new[k]["family"] != "can"]}
    with_can = lambda k: new[k]["goals"][0]["object"] == "can"  # noqa: E731
    pair = lambda k: {"seed": new[k]["seed"], "text": said(new[k]), "box": "lon nặng 150 g", "old": can_clip(old[k], "Bản 3.2", video), "now": can_clip(new[k], "Bản 3.3", video)}  # noqa: E731
    names = {**{key: label for key, label, _ in NEXT_FAMILY}, "can": "Lon 150 g"}
    return {"runs": len(rows), "scenes": len(keys), "rest": same, "low": round(100 * (gap / n - 1.96 * error), 2), "high": round(100 * (gap / n + 1.96 * error), 2),
            "all": versus(keys), "hold": versus(held), "holdCan": versus([k for k in held if with_can(k)]), "holdCube": versus([k for k in held if not with_can(k)]),
            "families": [{"id": key, "label": label, **versus(family(key))} for key, label in names.items()],
            "times": [{"id": key, "label": label, "note": note, "first": times(kinds[key], "first_motion_s"), "whole": times(kinds[key], "seconds")} for key, label, note in SIX],
            "holdPairs": [pair(k) for k in held if with_can(k)][:PAIRS_33], "canPairs": [pair(k) for k in kinds["can"][:PAIRS_33]]}


def sealed_data(numbers: Path) -> dict | None:
    """The part "sealed" of round3.json: L1 version 8 against 9 on 120 sentences written by an assistant that had not seen the program (PROTOCOL part 12)."""
    r = json.loads(numbers.read_text()).get("sealed") if numbers.exists() else None
    if not r:
        return None
    names = (("thuong", "Câu thường"), ("vi_tri", "Chọn vật theo vị trí"), ("mo_ta", "Tả vật bằng vẻ ngoài"), ("khac", "Câu khác"), ("tu_choi", "Phải từ chối"), ("hoi_lai", "Phải hỏi lại"))
    return {"wrongP": r["wrong_action"]["p"], "rightP": r["right"]["p"],
            "kinds": [{"label": "Tất cả câu", "old": r["v8"], "now": r["v9"]}, *({"label": label, "old": r["kinds"][k]["v8"], "now": r["kinds"][k]["v9"]} for k, label in names)]}


def player_data(run: dict, video: str | None) -> dict:
    entries = steps(run["layers"]["trace"], run)
    tag, say = verdict(run)
    objects = {ident: [round(v, 3) for v in pos[:3]] for ident, pos in (run.get("start") or {}).items()}
    return {"key": run["key"], "text": run["text"], "obj": objects, "kind": KIND[run["condition"]], "seed": run["seed"], "video": video, "ok": tag == "ok", "verdict": say,
            "end": max([e["t"] for e in entries] + [run["seconds"].get("total", 0.0), 0.5]), "e": entries} | ({"box": run["boxes"]} if run.get("boxes") else {})


def timeline(run: dict) -> str:
    """One lane per layer; a dot per step, a bar per program the arm-server ran; failures marked."""
    trace = run["layers"]["trace"]
    end = max([e["t"] for e in trace] + [run["seconds"].get("total", 0.0), 0.5])
    width, left, lane, top = 760, 128, 26, 8
    x = lambda t: left + (width - left - 12) * t / end  # noqa: E731
    out = [f'<svg viewBox="0 0 {width} {top + lane * len(LANES) + 26}" role="img" aria-label="Dòng thời gian theo tầng" data-left="{left}" data-w="{width - left - 12}" data-end="{end}" data-h="{top + lane * len(LANES)}" data-top="{top}">']
    for i, (key, name, _) in enumerate(LANES):
        y = top + lane * i
        out.append(f'<rect class="lane{i % 2}" x="{left}" y="{y}" width="{width - left - 12}" height="{lane}"/>'
                   f'<text class="lname" x="{left - 8}" y="{y + lane / 2 + 4}" text-anchor="end">{name}</text>')
    step = 5 if end > 30 else 2 if end > 8 else 1
    for s in range(0, int(end) + 1, step):
        out.append(f'<line class="tick" x1="{x(s):.1f}" x2="{x(s):.1f}" y1="{top}" y2="{top + lane * len(LANES)}"/>'
                   f'<text class="tlabel" x="{x(s):.1f}" y="{top + lane * len(LANES) + 16}" text-anchor="middle">{s} s</text>')
    row = {key: i for i, (key, _, _) in enumerate(LANES)}
    previous = 0.0
    for entry in trace:
        y = top + lane * row[entry["layer"]] + lane / 2
        tip = html.escape(describe(entry))
        bad = failure(entry)
        if entry["layer"] == "safety" and entry["step"] == "program" and entry["outcome"] == "ok":
            out.append(f'<rect class="bar" x="{x(previous):.1f}" y="{y - 6}" width="{max(2.0, x(entry["t"]) - x(previous)):.1f}" height="12" rx="3" data-tip="{tip}"/>')
        elif bad:
            kind = "fixed" if entry.get("handled_by") or entry["step"] == "retry" else "fail"
            out.append(f'<g class="{kind}" data-tip="{tip}"><circle cx="{x(entry["t"]):.1f}" cy="{y}" r="7"/>'
                       f'<text x="{x(entry["t"]):.1f}" y="{y + 4}" text-anchor="middle">{"↻" if kind == "fixed" else "✕"}</text></g>')
        else:
            cls = "soft" if entry["outcome"] == "no_ik" else "dot"
            out.append(f'<circle class="{cls}" cx="{x(entry["t"]):.1f}" cy="{y}" r="4.5" data-tip="{tip}"/>')
        previous = entry["t"]
    out.append("</svg>")
    return "".join(out)


def verdict(run: dict) -> tuple[str, str]:
    if run["condition"] == "r3_no":
        return ("ok", "Đúng: không được đồng ý, không vật nào xê dịch") if run["success"] else ("bad", "Đã động vào vật dù không được đồng ý")
    if run.get("hit"):
        return "bad", "Va vào vật khác"
    if run["condition"] in MUST_REFUSE:
        return ("ok", "Từ chối đúng, không vật nào xê dịch") if run["success"] else ("bad", "Lẽ ra phải từ chối")
    if run["success"]:
        return "ok", "Đạt (theo vị trí thật của vật)"
    return "bad", "Báo xong nhưng hỏng" if run.get("claimed") else "Không đạt"


def card(run: dict, video: str | None) -> str:
    summary = run["layers"]["summary"]
    tag, say = verdict(run)
    stop = summary["stopped_at"]
    fixes = [e for e in run["layers"]["trace"] if e["step"] == "retry" or e.get("handled_by")]
    story = (f"Dừng ở <b>{TITLE[stop]}</b>: {html.escape(CODE.get(run['code'], run['code']))}" if stop else "Hoàn tất qua cả 5 tầng")
    if fixes:
        story += " · " + "; ".join(sorted({f"{TITLE.get(e.get('handled_by') or e['layer'])} xử lý {CODE.get(failure(e) or '', failure(e) or '')}" for e in fixes}))
    seconds = run["seconds"]
    timing = " · ".join(f"{label} {seconds[k]:.1f} s" for k, label in (("language", "hiểu lệnh"), ("perception", "nhìn"), ("planning", "IK"), ("motion", "chuyển động"), ("total", "tổng")) if k in seconds)
    link = f'<a class="vid" href="{video}">Mở video</a>' if video else ""
    link = f'<button class="play" data-key="{run["key"]}">▶ Xem diễn giải</button>' + link
    return (f'<article class="run" id="{run["key"]}" data-kind="{run["condition"]}" data-ok="{int(run["success"])}"><header><span class="tag {tag}">{say}</span>'
            f'<span class="kind">{KIND[run["condition"]]} · cảnh {run["seed"]}</span>{link}</header>'
            f'<p class="say">“{html.escape(run["text"])}”</p><p class="story">{story}</p><div class="tl">{timeline(run)}</div><p class="time">{timing}</p></article>')


def overview(runs: list[dict]) -> tuple[str, str]:
    """Tiles and the per-kind table."""
    ok = sum(r["success"] for r in runs)
    fixed = sum(1 for r in runs if r["success"] and any(e["step"] == "retry" or e.get("handled_by") for e in r["layers"]["trace"]))
    false_ok = sum(1 for r in runs if r.get("claimed") and not r["success"])
    moved_wrong = sum(1 for r in runs if r["condition"] in MUST_REFUSE and not r["success"])
    tiles = (f"<div><b>{ok}/{len(runs)}</b>lượt đúng</div><div><b>{fixed}</b>lượt đúng nhờ một tầng xử lý lỗi</div>"
             f"<div><b>{false_ok}</b>lượt báo xong nhưng hỏng</div><div><b>{moved_wrong}</b>lượt lẽ ra phải từ chối</div>")
    lines = []
    for kind, label in KIND.items():
        group = [r for r in runs if r["condition"] == kind]
        if not group:
            continue
        stops = collections.Counter(r["layers"]["summary"]["stopped_at"] for r in group)
        stopped = ", ".join(f"{TITLE[k]} {n}" for k, n in stops.items() if k) or "—"
        retries = sum(e["step"] == "retry" for r in group for e in r["layers"]["trace"])
        turned = sum(bool(e.get("handled_by") == "motion") for r in group for e in r["layers"]["trace"])
        total = statistics.median(r["seconds"]["total"] for r in group)
        lines.append(f"<tr><td>{label}</td><td>{sum(r['success'] for r in group)}/{len(group)}</td><td>{stopped}</td><td>{retries}</td><td>{turned}</td><td>{total:.1f} s</td></tr>")
    table = ("<table class=\"obs\"><thead><tr><th>Loại lệnh</th><th>Đúng</th><th>Dừng ở tầng</th><th>L3 thử lại</th><th>L4 đổi góc sau khi L5 chặn</th><th>Thời gian (trung vị)</th></tr></thead><tbody>"
             + "".join(lines) + "</tbody></table>")
    return tiles, table


def spent(runs: list[dict]) -> str:
    """Share of the total time by layer, all runs together, as one bar."""
    parts = {"language": "L1 hiểu lệnh", "perception": "nhận thức", "planning": "L4 IK", "motion": "L5 chạy chuyển động"}
    sums = {k: sum(r["seconds"].get(k, 0.0) for r in runs) for k in parts}
    total = sum(sums.values()) or 1.0
    bar = "".join(f'<span class="seg s{i}" style="width:{100 * v / total:.2f}%" data-tip="{parts[k]}: {v:.0f} s ({100 * v / total:.1f}%)"></span>' for i, (k, v) in enumerate(sums.items()))
    legend = "".join(f'<span><i class="sw s{i}"></i>{parts[k]} {100 * v / total:.1f}%</span>' for i, (k, v) in enumerate(sums.items()))
    return f'<div class="share">{bar}</div><div class="legend">{legend}</div>'


def layers_figure() -> str:
    boxes = []
    for i, (_, name, what) in enumerate(LANES[:5]):
        y = 10 + i * 58
        boxes.append(f'<rect class="box" x="10" y="{y}" width="300" height="44" rx="8"/><text class="bn" x="24" y="{y + 19}">{name}</text><text class="bw" x="24" y="{y + 36}">{what}</text>')
        if i < 4:
            boxes.append(f'<path class="arrow" d="M120 {y + 44} v14"/><path class="up" d="M200 {y + 58} v-14"/>')
    boxes.append('<rect class="box eye" x="340" y="68" width="190" height="160" rx="8"/><text class="bn" x="354" y="92">Nhận thức</text>'
                 '<text class="bw" x="354" y="110">camera RGB-D cố định</text><text class="bw" x="354" y="128">định vị khối, lon</text><text class="bw" x="354" y="146">L1 nhìn để hiểu câu</text>'
                 '<text class="bw" x="354" y="164">L3 nhìn để kiểm tra</text><path class="dash" d="M310 90 H340 M310 148 H340 M310 206 H340"/>')
    boxes.append('<text class="bw" x="70" y="306">↓ việc nhỏ hơn, cụ thể hơn</text><text class="bw" x="70" y="322">↑ kết quả hoặc lý do không làm được</text>')
    return f'<svg class="arch" viewBox="0 0 540 330" role="img" aria-label="Sơ đồ 5 tầng">{"".join(boxes)}</svg>'


PAGE = """<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Lệnh đi qua các tầng · Đồ án 1</title>
<style>
:root{--bg:#f6f5f2;--card:#fff;--ink:#1d1d1b;--muted:#66655f;--line:#e2e0da;--accent:#1f5fa8;--ok:#1b7a4a;--bad:#b03030;--warn:#b26b00;
--lane0:#f3f2ee;--lane1:#fbfaf7;--dot:#1f5fa8;--bar:#5b8fd0;--s0:#1f5fa8;--s1:#2a9d8f;--s2:#c98a00;--s3:#8a5cc2}
@media (prefers-color-scheme:dark){:root{--bg:#161615;--card:#21211f;--ink:#eceae4;--muted:#a3a19a;--line:#34332f;--accent:#7fb0e8;--ok:#5cc28b;--bad:#ee7a7a;--warn:#f0b04c;
--lane0:#262624;--lane1:#2c2c29;--dot:#7fb0e8;--bar:#5b8fd0;--s0:#7fb0e8;--s1:#4fc1b2;--s2:#e0a82e;--s3:#b28be0}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,"Segoe UI",Roboto,sans-serif}
main{max-width:1080px;margin:0 auto;padding:32px 18px 60px}a{color:var(--accent)}h1{font-size:24px;margin:0 0 6px}h2{font-size:18px;margin:36px 0 10px}
.sub{color:var(--muted);margin:0 0 18px}.intro{display:grid;grid-template-columns:minmax(0,540px) 1fr;gap:20px;align-items:start}@media (max-width:820px){.intro{grid-template-columns:1fr}}
.arch .box{fill:var(--card);stroke:var(--line)}.arch .eye{stroke-dasharray:4 3}.arch .bn{font-weight:700;font-size:14px;fill:var(--ink)}.arch .bw{font-size:12px;fill:var(--muted)}
.arch .arrow,.arch .up,.arch .dash{stroke:var(--muted);stroke-width:1.5;fill:none}.arch .dash{stroke-dasharray:3 3}
.sum{display:flex;gap:10px;flex-wrap:wrap}.sum div{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 14px;min-width:150px}.sum b{font-size:22px;display:block}
.filters{display:flex;gap:8px;flex-wrap:wrap;margin:14px 0}.filters button{border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:16px;padding:4px 12px;cursor:pointer;font:inherit;font-size:13px}
.filters button[aria-pressed=true]{border-color:var(--accent);color:var(--accent);font-weight:600}
.run{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px;margin:0 0 12px}.run header{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.tag{font-size:12px;font-weight:700;padding:2px 8px;border-radius:10px}.tag.ok{color:var(--ok);border:1px solid var(--ok)}.tag.bad{color:var(--bad);border:1px solid var(--bad)}
.kind{color:var(--muted);font-size:13px}.vid{margin-left:auto;font-size:13px}.say{font-weight:600;margin:8px 0 2px}.story{margin:0 0 6px;font-size:14px}
.tl{overflow-x:auto}.tl svg{width:100%;min-width:620px;display:block}.lane0{fill:var(--lane0)}.lane1{fill:var(--lane1)}.lname{font-size:12px;fill:var(--ink)}
.tick{stroke:var(--line)}.tlabel{font-size:11px;fill:var(--muted)}.dot{fill:var(--dot);stroke:var(--card);stroke-width:2}.soft{fill:none;stroke:var(--muted);stroke-width:1.5}
.bar{fill:var(--bar);stroke:var(--card);stroke-width:2}.fail circle{fill:var(--bad);stroke:var(--card);stroke-width:2}.fixed circle{fill:var(--warn);stroke:var(--card);stroke-width:2}
.fail text,.fixed text{font-size:10px;font-weight:700;fill:#fff;pointer-events:none}[data-tip]{cursor:default}[data-tip]:hover{opacity:.8}
.time{color:var(--muted);font-size:12px;margin:4px 0 0}.obs{border-collapse:collapse;width:100%;font-size:13px;background:var(--card)}.obs th,.obs td{border-bottom:1px solid var(--line);padding:5px 8px;text-align:left}
.key{display:flex;gap:16px;flex-wrap:wrap;font-size:13px;color:var(--muted);margin:8px 0}.key svg{vertical-align:middle;margin-right:4px}
.share{display:flex;height:22px;border-radius:6px;overflow:hidden;gap:2px;background:var(--card)}.seg{display:block;height:100%;min-width:2px}.s0{background:var(--s0)}.s1{background:var(--s1)}.s2{background:var(--s2)}.s3{background:var(--s3)}
.legend{display:flex;gap:14px;flex-wrap:wrap;font-size:13px;margin:6px 0}.sw{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:5px}
#tip{position:fixed;pointer-events:none;background:var(--ink);color:var(--bg);font-size:12px;line-height:1.4;padding:6px 9px;border-radius:6px;white-space:pre;max-width:340px;display:none;z-index:9}
.player{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px;margin:26px 0 8px;box-shadow:0 1px 2px rgba(0,0,0,.04)}
.ph{display:flex;justify-content:space-between;gap:12px;align-items:flex-start;flex-wrap:wrap}.pk{color:var(--muted);font-size:13px}.ps{font-weight:700;font-size:17px;margin-top:2px}
.pick{font-size:13px;color:var(--muted)}.pick select{font:inherit;font-size:13px;margin-left:6px;max-width:360px;padding:3px 6px;border-radius:8px;border:1px solid var(--line);background:var(--card);color:var(--ink)}
.pg{display:grid;grid-template-columns:minmax(300px,380px) 1fr;gap:16px;margin-top:12px;align-items:start}@media (max-width:860px){.pg{grid-template-columns:1fr}}
.stack{position:relative;display:grid;grid-template-columns:1fr 104px;grid-template-rows:repeat(5,minmax(56px,auto));gap:8px 10px}
.lay{position:relative;border:1.5px solid var(--line);border-radius:10px;padding:7px 10px 6px;background:var(--bg);transition:border-color .25s,box-shadow .25s,background .25s;overflow:hidden}
.lay b{display:block;font-size:13px}.lay small{display:block;color:var(--muted);font-size:11px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.lay.eye{grid-column:2;grid-row:1/4;border-style:dashed;display:flex;flex-direction:column;justify-content:center}
.lay:not(.eye){grid-column:1}.lay:not(.eye):not(:last-of-type)::after{content:"";position:absolute}
.cnt{position:absolute;right:8px;top:6px;font-style:normal;font-size:11px;color:var(--muted);font-variant-numeric:tabular-nums}
.lay.on{border-color:var(--accent);background:var(--card);box-shadow:0 0 0 3px color-mix(in srgb,var(--accent) 22%,transparent)}
.lay.fail{border-color:var(--bad);box-shadow:0 0 0 3px color-mix(in srgb,var(--bad) 25%,transparent);animation:pulse 1s ease-out 2}
.lay.fixed{border-color:var(--warn);box-shadow:0 0 0 3px color-mix(in srgb,var(--warn) 25%,transparent);animation:pulse 1s ease-out 1}
.lay.run::before{content:"";position:absolute;left:0;bottom:0;height:3px;width:100%;background:linear-gradient(90deg,transparent,var(--accent),transparent);background-size:50% 100%;background-repeat:no-repeat;animation:flow 1.1s linear infinite}
@keyframes pulse{0%{transform:scale(1)}30%{transform:scale(1.025)}100%{transform:scale(1)}}@keyframes flow{from{background-position:-50% 0}to{background-position:150% 0}}
.token{position:absolute;left:0;top:0;z-index:2;pointer-events:none;font-size:11.5px;font-weight:600;padding:3px 9px;border-radius:12px;background:var(--accent);color:#fff;white-space:nowrap;
box-shadow:0 2px 6px rgba(0,0,0,.18);transition:transform .45s cubic-bezier(.2,.8,.2,1),background .25s,opacity .25s;opacity:0}
.token.fail{background:var(--bad)}.token.fixed{background:var(--warn)}
.screen{position:relative;background:#0c1015;border-radius:10px;overflow:hidden;aspect-ratio:16/9}.screen video{width:100%;height:100%;display:block}
.novid{position:absolute;inset:0;display:none;align-items:center;justify-content:center;color:#9aa;font-size:14px}
.badge{position:absolute;left:12px;top:12px;padding:4px 10px;border-radius:12px;font-size:13px;font-weight:700;background:rgba(0,0,0,.6);color:#fff;opacity:0;transition:opacity .3s}
.badge.show{opacity:1}.badge.ok{box-shadow:inset 0 0 0 2px var(--ok)}.badge.bad{box-shadow:inset 0 0 0 2px var(--bad)}
.now{min-height:3em;margin:12px 0 6px;font-size:15.5px;line-height:1.45;padding:8px 12px;border-left:4px solid var(--accent);background:var(--bg);border-radius:0 8px 8px 0;transition:border-color .25s}
.now.fail{border-left-color:var(--bad)}.now.fixed{border-left-color:var(--warn)}.now .t{color:var(--muted);font-size:12px;font-variant-numeric:tabular-nums;margin-right:6px}
.ptl svg{width:100%;display:block;cursor:pointer}.ptl{overflow-x:auto}.ptl svg>*{transition:opacity .2s}.ptl .future{opacity:.28}.head{stroke:var(--ink);stroke-width:1.5}
.ctl{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-top:6px}.ctl button{font:inherit;border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:8px;padding:3px 10px;cursor:pointer;min-width:34px}
.ctl #pp{background:var(--accent);color:#fff;border-color:var(--accent)}.ctl input{flex:1;min-width:160px;accent-color:var(--accent)}#clock{font-variant-numeric:tabular-nums;color:var(--muted);font-size:13px;min-width:7em}
.spd button[aria-pressed=true]{border-color:var(--accent);color:var(--accent);font-weight:700}
.all{margin-top:10px;font-size:13px}.all summary{cursor:pointer;color:var(--accent)}.steps{max-height:260px;overflow:auto;margin:8px 0 0;padding:0 0 0 0;list-style:none;border:1px solid var(--line);border-radius:8px}
.steps li{display:grid;grid-template-columns:4.2em 6.4em 1fr;gap:8px;padding:4px 10px;border-bottom:1px solid var(--line);cursor:pointer}.steps li:hover{background:var(--bg)}
.steps li.cur{background:color-mix(in srgb,var(--accent) 12%,transparent)}.steps li.fail{color:var(--bad)}.steps li.fixed{color:var(--warn)}.steps .tm{color:var(--muted);font-variant-numeric:tabular-nums}
button.play{font:inherit;font-size:12.5px;border:1px solid var(--accent);color:var(--accent);background:transparent;border-radius:14px;padding:2px 10px;cursor:pointer;margin-left:auto}
button.play+.vid{margin-left:0}

.traj{margin:14px 0 4px;border:1px solid var(--line);border-radius:12px;padding:12px 14px;background:var(--bg)}
.th{display:flex;gap:12px;align-items:baseline;flex-wrap:wrap}.th b{font-size:14px}.th span{color:var(--muted);font-size:13px}
.tvs{display:grid;grid-template-columns:1fr 1fr 250px;gap:12px;margin-top:8px;align-items:start}@media (max-width:900px){.tvs{grid-template-columns:1fr}}
.tvs figure{margin:0}.tvs svg{width:100%;display:block;background:var(--card);border:1px solid var(--line);border-radius:8px}.tvs figcaption{font-size:11.5px;color:var(--muted);margin-top:3px}
.tbl{fill:color-mix(in srgb,var(--muted) 10%,transparent);stroke:var(--line)}.tgrid{stroke:var(--line);stroke-width:1}.tax{font-size:9.5px;fill:var(--muted)}
.tbase{fill:var(--ink)}.treach{fill:none;stroke:var(--line);stroke-dasharray:3 4}
.cand{fill:none;stroke-linecap:round;stroke-linejoin:round;transition:stroke-width .3s,opacity .3s}
.cand.planned{stroke:var(--muted);stroke-width:1.6;opacity:.75}.cand.refused{stroke:var(--bad);stroke-width:1.8;stroke-dasharray:5 4}
.cand.chosen{stroke:var(--accent);stroke-width:2;opacity:.9}.cand.chosen.lit{stroke-width:4;opacity:.55}
.cand.draw{animation:drawin .7s cubic-bezier(.3,.7,.2,1) both}@keyframes drawin{from{stroke-dashoffset:var(--len)}to{stroke-dashoffset:0}}
.real{fill:none;stroke:var(--ink);stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}.hand{fill:var(--ink);stroke:var(--card);stroke-width:2}
.tgt{fill:none;stroke:var(--warn);stroke-width:1.8}.olabel{font-size:9px;fill:var(--muted)}
.tleg{list-style:none;margin:0;padding:0;font-size:12.5px;display:flex;flex-direction:column;gap:6px}
.tleg li{border:1px solid var(--line);border-radius:8px;padding:6px 9px;background:var(--card);opacity:0;transform:translateY(4px);transition:opacity .3s,transform .3s}
.tleg li.in{opacity:1;transform:none}.tleg li b{display:block;font-size:12.5px}.tleg li small{color:var(--muted)}
.tleg li.chosen{border-color:var(--accent);box-shadow:0 0 0 2px color-mix(in srgb,var(--accent) 20%,transparent)}.tleg li.refused b{color:var(--bad)}.tleg li.no_ik{opacity:.55}.tleg li.no_ik.in{opacity:.6}
.tleg li.why{font-size:11.5px;color:var(--muted);background:transparent;border-style:dashed}.rank{font-style:normal;display:inline-block;min-width:16px;height:16px;line-height:16px;text-align:center;border-radius:8px;background:var(--line);font-size:10.5px;margin-right:6px}
.tleg .chosen .rank{background:var(--accent);color:#fff}.tleg .sw2{display:inline-block;width:18px;height:0;border-top:2px solid var(--muted);vertical-align:middle;margin-right:6px}
.tleg .chosen .sw2{border-top:3px solid var(--accent)}.tleg .refused .sw2{border-top:2px dashed var(--bad)}.tleg .no_ik .sw2{border-top:2px dotted var(--muted)}
.tnote{font-size:12px;color:var(--muted);margin:8px 0 0}
.jaw{animation:pop .45s cubic-bezier(.3,1.4,.5,1) both;transform-box:fill-box;transform-origin:center}@keyframes pop{from{opacity:0;transform:scale(.3)}to{opacity:1;transform:none}}
.jaw line{stroke-width:2}.jaw circle{stroke:var(--card);stroke-width:1.2}.jaw.planned line{stroke:var(--muted)}.jaw.planned circle{fill:var(--muted)}
.jaw.refused line{stroke:var(--bad);stroke-dasharray:3 2}.jaw.refused circle{fill:var(--bad)}.jaw.chosen line{stroke:var(--accent);stroke-width:3.2}.jaw.chosen circle{fill:var(--accent);r:4}
.jaw.hi line{stroke-width:4.5}.still .tleg li{opacity:1;transform:none}
.still *{transition:none!important;animation:none!important}
@media (prefers-reduced-motion:reduce){.token,.lay{transition:none}.lay.fail,.lay.fixed{animation:none}.lay.run::before{animation:none}}
</style></head><body><main>
<p><a href="/">← Trang tổng</a> · <a href="./">Báo cáo</a> · <a href="vi-du-da-tang.html">Ví dụ tầng hiểu lệnh</a></p>
<h1>Lệnh đi qua các tầng</h1>
<p class="sub">__N__ lượt chạy mô phỏng với hệ đầy đủ, kế hoạch đo viết trước khi chạy: __FIRST__ lượt đầu (cảnh 54000–54135) và các lượt có video của bản 3 và bản 3.1. Mỗi lượt ghi lại tầng nào được gọi, lúc nào, trả lời gì. Đúng/sai chấm bằng vị trí thật của vật trong mô phỏng, robot không biết vị trí này.</p>
<div class="intro">__ARCH__<div><div class="sum">__TILES__</div><h2 style="margin-top:20px">Thời gian theo tầng (__FIRST__ lượt đầu)</h2>__SHARE__
<p class="sub">Hầu hết thời gian là tay robot thật sự chuyển động; hiểu lệnh, nhìn và giải IK chỉ chiếm phần nhỏ.</p></div></div>
<h2>Xem một lệnh đi qua các tầng</h2>
<p class="sub">Thẻ màu xanh là việc đang được giao; nó trượt tới tầng đang làm việc đúng theo thời gian thật của lượt chạy, video bên phải chạy cùng lúc. Đỏ: lỗi làm dừng lượt chạy. Cam: lỗi được một tầng xử lý (thử lại, đổi góc). Bấm lên dòng thời gian hoặc kéo thanh tua để nhảy tới một lúc bất kỳ.</p>
<section class="player" aria-label="Trình phát diễn giải">
<div class="ph"><div><div class="pk" id="pk"></div><div class="ps" id="ps"></div></div>
<label class="pick">Chọn lượt <select id="pick"></select></label></div>
<div class="pg"><div class="stack" id="stack">
<div class="lay" data-l="language"><b>L1 · Hiểu lệnh</b><small>luật + camera/VLM</small><i class="cnt"></i></div>
<div class="lay" data-l="task"><b>L2 · Nhiệm vụ</b><small>chia lệnh thành từng việc</small><i class="cnt"></i></div>
<div class="lay" data-l="skill"><b>L3 · Kỹ năng</b><small>gắp / đặt, camera kiểm tra</small><i class="cnt"></i></div>
<div class="lay" data-l="motion"><b>L4 · Quỹ đạo</b><small>IK, chọn góc gắp</small><i class="cnt"></i></div>
<div class="lay" data-l="safety"><b>L5 · An toàn</b><small>máy chủ: giới hạn, va chạm</small><i class="cnt"></i></div>
<div class="lay eye" data-l="perception"><b>Nhận thức</b><small>camera RGB-D</small><i class="cnt"></i></div>
<div class="token" id="token" aria-hidden="true"></div></div>
<div class="screen"><video id="pv" muted playsinline preload="auto"></video><div class="novid" id="novid">Lượt này không có video</div>
<div class="badge" id="badge"></div></div></div>
<p class="now" id="now" aria-live="polite"></p>
<div class="traj" id="traj" hidden><div class="th"><b>L4 · Quỹ đạo</b><span id="tstep"></span></div>
<div class="tvs"><figure><svg id="vtop" viewBox="0 0 360 250" role="img" aria-label="Quỹ đạo nhìn từ trên"></svg><figcaption>Nhìn từ trên (tự phóng vừa vùng làm việc; chấm đen là chân robot)</figcaption></figure>
<figure><svg id="vside" viewBox="0 0 360 250" role="img" aria-label="Quỹ đạo nhìn ngang"></svg><figcaption>Nhìn ngang: khoảng cách tới chân robot × độ cao</figcaption></figure>
<ol class="tleg" id="tleg"></ol></div>
<p class="tnote">Hai chấm nối nhau ở điểm gắp/đặt là hai ngón kẹp của từng phương án: L4 xét các góc xoay tay kẹp, ưu tiên góc để ngón có nhiều khoảng trống nhất với vật bên cạnh, rồi đưa lần lượt cho L5 kiểm tra; phương án đầu tiên L5 cho phép là phương án được chạy. Rê chuột lên một phương án bên phải để làm nổi nó. Đường mảnh là đường <i>dự kiến</i> của từng phương án (động học thuận, nội suy thẳng theo góc khớp). Đường đậm màu mực là đường tay kẹp <i>thật sự đã đi</i>, do máy chủ đo, vẽ dần theo thời gian.</p></div>
<div class="ptl" id="ptl"></div>
<div class="ctl"><button id="pp" aria-label="Phát">▶</button><button id="rs" aria-label="Phát lại từ đầu">↺</button>
<input type="range" id="scrub" min="0" max="1000" value="0" aria-label="Tua"><span id="clock">0.0 s</span>
<span class="spd" role="group" aria-label="Tốc độ"><button data-s="0.5">0,5×</button><button data-s="1" aria-pressed="true">1×</button><button data-s="2">2×</button><button data-s="4">4×</button></span></div>
<details class="all"><summary>Tất cả các bước của lượt này</summary><ol class="steps" id="steps"></ol></details>
</section>
<h2>Theo loại lệnh</h2><div class="tl">__TABLE__</div>
<h2>Từng lượt chạy</h2>
<div class="key"><span><svg width="12" height="12"><circle cx="6" cy="6" r="4.5" fill="var(--dot)"/></svg>bước thành công</span>
<span><svg width="12" height="12"><circle cx="6" cy="6" r="4.5" fill="none" stroke="var(--muted)" stroke-width="1.5"/></svg>IK không có nghiệm, L4 thử điểm khác</span>
<span><svg width="28" height="12"><rect width="28" height="12" rx="3" fill="var(--bar)"/></svg>máy chủ chấp nhận và chạy chương trình</span>
<span><svg width="14" height="14"><circle cx="7" cy="7" r="7" fill="var(--warn)"/></svg>↻ lỗi được tầng khác xử lý</span>
<span><svg width="14" height="14"><circle cx="7" cy="7" r="7" fill="var(--bad)"/></svg>✕ lỗi làm dừng lượt chạy</span><span>Rê chuột lên một điểm để xem chi tiết.</span></div>
<div class="filters" role="group" aria-label="Lọc">__FILTERS__</div>
<div id="runs">__CARDS__</div>
</main><div id="tip"></div><script src="paths.js"></script><script type="application/json" id="pdata">__PDATA__</script><script>
const tip=document.getElementById("tip");
document.addEventListener("mousemove",e=>{const t=e.target.closest("[data-tip]");if(!t){tip.style.display="none";return}
tip.textContent=t.dataset.tip;tip.style.display="block";const w=tip.offsetWidth;tip.style.left=Math.min(e.clientX+14,innerWidth-w-8)+"px";tip.style.top=(e.clientY+14)+"px"});
document.querySelectorAll(".filters button").forEach(b=>b.addEventListener("click",()=>{document.querySelectorAll(".filters button").forEach(x=>x.setAttribute("aria-pressed",x===b));
document.querySelectorAll(".run").forEach(r=>{const f=b.dataset.f;r.hidden=!(f==="all"||r.dataset.kind===f||(f==="bad"&&r.dataset.ok==="0"))})}));


let PATHS=null,P=null,stepShown=-2;
PATHS=window.PATHS_DATA||null;
const SVGNS="http://www.w3.org/2000/svg",OBJC={Cube_Red:"#d1453b",Cube_Green:"#2f9e44",Cube_Blue:"#2f6fd1",Can:"#9aa0a6"},OBJN={Cube_Red:"khối đỏ",Cube_Green:"khối xanh lá",Cube_Blue:"khối xanh dương",Can:"lon"};
const OBJS={red_cube:"khối đỏ",green_cube:"khối xanh lá",blue_cube:"khối xanh dương",can:"lon"};
// top: robot at bottom centre, forward (x) up, left (y) to the left. side: distance from the base right, height up.
let VIEW={cx:0.3,cy:0,s:300};
function fit(points){let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;for(const p of points){x0=Math.min(x0,p[0]);x1=Math.max(x1,p[0]);y0=Math.min(y0,p[1]);y1=Math.max(y1,p[1])}
 const span=Math.max(0.3,(x1-x0)/220*360,(y1-y0))+0.12;VIEW={cx:(x0+x1)/2,cy:(y0+y1)/2,s:Math.min(900,330/span)}}
const TOP=p=>[180-(p[1]-VIEW.cy)*VIEW.s,125-(p[0]-VIEW.cx)*VIEW.s],SIDE=p=>[22+Math.hypot(p[0],p[1])*470,222-p[2]*470];
function el(tag,attrs,parent){const e=document.createElementNS(SVGNS,tag);for(const k in attrs)e.setAttribute(k,attrs[k]);if(parent)parent.appendChild(e);return e}
function pts(path,f){return path.map(p=>f(p).map(v=>v.toFixed(1)).join(",")).join(" ")}
function backdrop(objects){const top=$("vtop"),side=$("vside");top.innerHTML="";side.innerHTML="";
 const [bx,by]=TOP([0,0]);
 for(const r of [0.1,0.2,0.3,0.4,0.5,0.6])el("circle",{class:"treach",cx:bx,cy:by,r:r*VIEW.s},top),el("text",{class:"tax",x:bx+r*VIEW.s*0.71+3,y:by-r*VIEW.s*0.71},top).textContent=`${r*100} cm`;
 el("circle",{class:"tbase",cx:bx,cy:by,r:8},top);el("text",{class:"olabel",x:bx+11,y:by+4},top).textContent="chân robot";
 el("line",{class:"tgrid",x1:10,x2:350,y1:222,y2:222},side);for(const z of [0.1,0.2,0.3,0.4]){el("line",{class:"tgrid",x1:22,x2:350,y1:222-z*470,y2:222-z*470,"stroke-dasharray":"2 4"},side);el("text",{class:"tax",x:2,y:225-z*470},side).textContent=`${z*100}`}
 for(const r of [0.2,0.4,0.6])el("text",{class:"tax",x:22+r*470-8,y:240},side).textContent=`${r*100} cm`;
 el("rect",{class:"tbase",x:14,y:200,width:16,height:22,rx:3},side);
 for(const id in objects){const p=objects[id],c=OBJC[id]||"#999",w=id==="Can"?0.045:0.04,h=id==="Can"?0.10:0.04,[x,y]=TOP(p);
  const S=VIEW.s;if(id==="Can")el("circle",{cx:x,cy:y,r:w*S/2,fill:c},top);else el("rect",{x:x-w*S/2,y:y-w*S/2,width:w*S,height:w*S,fill:c,rx:2},top);
  el("text",{class:"olabel",x:x+w*S/2+3,y:y-w*S/2-2},top).textContent=OBJN[id]||id;
  const [sx]=SIDE([p[0],p[1],0]);el("rect",{x:sx-w*235,y:222-h*470,width:w*470,height:h*470,fill:c,opacity:.85,rx:1.5},side)}
 return [top,side]}
function showStep(k){const st0=k>=0?P.steps[k]:null;
 {const objs=st0&&Object.keys(st0.objects||{}).length?st0.objects:cur.obj,pts0=[[0,0],...Object.values(objs)];if(st0){pts0.push(st0.target);st0.plans.forEach(p=>p.path&&p.path.forEach(q=>pts0.push(q)))}fit(pts0)}
 const[top,side]=backdrop(st0&&Object.keys(st0.objects||{}).length?st0.objects:cur.obj),leg=$("tleg");leg.innerHTML="";stepShown=k;
 if(k<0){$("tstep").textContent=P&&P.steps.length?"chưa tới lúc L4 lập kế hoạch":"lượt này không có bước nào tới L4";return}
 const st=P.steps[k];$("tstep").textContent=`lần lập kế hoạch ${k+1}/${P.steps.length}: ${st.kind==="pick"?"gắp":"đặt"} ${OBJS[st.object]||st.object} · ${st.plans.length} phương án`;
 for(const [v,f] of [[top,TOP],[side,SIDE]]){const [x,y]=f(st.target);el("circle",{class:"tgt",cx:x,cy:y,r:7},v)}
 const order=st.plans.map((p,i)=>i).sort((a,b)=>(st.plans[a].verdict==="chosen")-(st.plans[b].verdict==="chosen"));
 order.forEach((i,n)=>{const p=st.plans[i];
  if(p.path)for(const [v,f] of [[top,TOP],[side,SIDE]]){const line=el("polyline",{class:`cand ${p.verdict}`,points:pts(p.path,f)},v);
   const len=line.getTotalLength?line.getTotalLength():400;if(p.verdict!=="refused"){line.style.strokeDasharray=len;line.style.setProperty("--len",len)}line.classList.add("draw");line.style.animationDelay=`${n*0.35}s`;
   if(p.verdict==="chosen")setTimeout(()=>line.classList.add("lit"),n*350+700)}
  if(p.verdict!=="no_ik"&&p.verdict!=="untried"){const a=p.yaw_deg*Math.PI/180,R=0.055,c=st.target,f1=[c[0]-R*Math.sin(a),c[1]+R*Math.cos(a)],f2=[c[0]+R*Math.sin(a),c[1]-R*Math.cos(a)];
   const g=el("g",{class:`jaw ${p.verdict}`,"data-i":i},top),[x1,y1]=TOP(f1),[x2,y2]=TOP(f2);el("line",{x1,y1,x2,y2},g);el("circle",{cx:x1,cy:y1,r:4},g);el("circle",{cx:x2,cy:y2,r:4},g);
   g.style.animationDelay=`${n*0.35}s`}
  const li=document.createElement("li");li.className=p.verdict;li.dataset.i=i;
  li.onmouseenter=()=>document.querySelectorAll(`.jaw[data-i="${i}"]`).forEach(x=>x.classList.add("hi"));li.onmouseleave=()=>document.querySelectorAll(".jaw.hi").forEach(x=>x.classList.remove("hi"));
  const label={chosen:"ĐƯỢC CHỌN, đã chạy",planned:"có nghiệm, không cần dùng",refused:"L5 chặn (va chạm)",no_ik:"không có nghiệm IK",untried:"chưa cần tính"}[p.verdict]||p.verdict;
  li.innerHTML=`<b><span class="sw2"></span>Góc kẹp ${Math.round(p.yaw_deg)}°</b><small></small>`;
  li.querySelector("small").textContent=`${label}${p.room_cm!=null?` · trống ${p.room_cm.toFixed(1)} cm cho ngón`:p.turn_deg?` · xoay ${p.turn_deg}°`:" · giữ hướng lúc gắp"}`;
  li.style.order=i;li.querySelector("b").insertAdjacentHTML("afterbegin",`<em class="rank">${i+1}</em>`);
  leg.appendChild(li);setTimeout(()=>li.classList.add("in"),n*350+50)});
 const rooms=st.plans.map(p=>p.room_cm).filter(v=>v!=null);
 if(rooms.length>1&&Math.min(...rooms)>=3)leg.insertAdjacentHTML("beforeend",'<li class="in why" style="order:99">Mọi góc đều có ≥ 3 cm trống cho ngón, nên L4 xếp theo góc xoay cổ tay ít nhất.</li>');
 else if(rooms.length>1)leg.insertAdjacentHTML("beforeend",'<li class="in why" style="order:99">L4 xếp các góc theo khoảng trống cho ngón kẹp (nhiều trước), tránh chạm vật bên cạnh.</li>');
 if(st.kind==="place")leg.insertAdjacentHTML("beforeend",'<li class="in why" style="order:99">Khi đặt, L4 thử giữ nguyên hướng lúc gắp trước, rồi mới xoay ±90°.</li>');
 for(const v of [top,side])el("polyline",{class:"real",points:""},v),el("circle",{class:"hand",r:4.5,cx:-20,cy:-20},v)}
function trajRender(T){if(!PATHS||!cur){return}$("traj").hidden=false;P=PATHS.runs[cur.key];if(!P){$("traj").hidden=true;return}
 let k=-1;P.steps.forEach((s,i)=>{if(s.t<=T)k=i});if(k!==stepShown)showStep(k);if(k<0||!P.measured)return;
 const from=P.steps[k].t,to=k+1<P.steps.length?P.steps[k+1].t:1e9,m=P.measured,seg=[];
 for(let i=0;i<m.t.length;i++){if(m.t[i]<from)continue;if(m.t[i]>Math.min(T,to))break;seg.push(m.p[i])}
 const [top,side]=[$("vtop"),$("vside")];
 for(const [v,f] of [[top,TOP],[side,SIDE]]){const real=v.querySelector(".real"),hand=v.querySelector(".hand");if(!real)continue;real.setAttribute("points",pts(seg,f));
  if(seg.length){const [x,y]=f(seg[seg.length-1]);hand.setAttribute("cx",x);hand.setAttribute("cy",y)}}}
const RUNS=JSON.parse(document.getElementById("pdata").textContent),BY={};RUNS.forEach((r,i)=>BY[r.key]=i);
const $=id=>document.getElementById(id),pv=$("pv"),tok=$("token"),stack=$("stack"),boxes={};document.querySelectorAll(".stack .lay").forEach(b=>boxes[b.dataset.l]=b);
const NAME={language:"L1",task:"L2",skill:"L3",motion:"L4",safety:"L5",perception:"Camera"};
let cur=null,t=0,playing=false,speed=1,last=0,shownIdx=-2,head=null,svg=null,parts=[];
RUNS.forEach((r,i)=>{const o=document.createElement("option");o.value=i;o.textContent=`${r.ok?"✓":"✗"} ${r.kind} · cảnh ${r.seed}`;$("pick").appendChild(o)});
function useVideo(){return cur&&cur.video&&!pv.error}
function load(i,auto){cur=RUNS[i];stepShown=-2;$("pick").value=i;$("pk").textContent=`${cur.kind} · cảnh ${cur.seed}`;$("ps").textContent=`“${cur.text}”`;
 pause();t=0;shownIdx=-2;$("novid").style.display=cur.video?"none":"flex";
 if(cur.video){pv.src=cur.video;pv.load()}else{pv.removeAttribute("src");pv.load()}
 const src=document.querySelector(`#${CSS.escape(cur.key)} .tl svg`);$("ptl").innerHTML="";
 if(src){svg=src.cloneNode(true);$("ptl").appendChild(svg);parts=[...svg.querySelectorAll("[data-tip]")];
  head=document.createElementNS("http://www.w3.org/2000/svg","line");head.setAttribute("class","head");svg.appendChild(head);
  svg.addEventListener("click",e=>{const r=svg.getBoundingClientRect(),vb=svg.viewBox.baseVal,x=(e.clientX-r.left)*vb.width/r.width;seek((x-+svg.dataset.left)/+svg.dataset.w*+svg.dataset.end)})}
 const ol=$("steps");ol.innerHTML="";cur.e.forEach((e,k)=>{const li=document.createElement("li");li.className=e.st;li.innerHTML=`<span class="tm">${e.s.toFixed(1)} s</span><span>${NAME[e.l]}</span><span></span>`;li.lastChild.textContent=e.say;li.onclick=()=>seek(e.s+0.01);ol.appendChild(li)});
 render();if(auto)play()}
function total(){return cur.end+1.6}
const isBar=e=>e.l==="safety"&&e.st==="ok"&&e.t>e.s;
// Instant steps stay in view for a moment (failures longer) before a running program takes over.
function index(T){let k=-1,bar=-1,inst=-1;for(let i=0;i<cur.e.length;i++){const e=cur.e[i];if(e.s>T)break;k=i;if(isBar(e))bar=i;else inst=i}
 if(inst>=0){const e=cur.e[inst],hold=(e.st==="fail"||e.st==="fixed")?2.2:0.9;if(T-e.s<hold)return inst}
 if(bar>=0&&T<cur.e[bar].t)return bar;return k}
function place(el){const a=stack.getBoundingClientRect(),b=el.getBoundingClientRect();
 const x=Math.max(b.left-a.left+8,b.left-a.left+b.width-tok.offsetWidth-34),y=b.top-a.top+(b.height-tok.offsetHeight)/2+4;
 tok.style.transform=`translate(${Math.max(0,x)}px,${y}px)`}
function render(){const k=index(t),e=k>=0?cur.e[k]:null;
 const counts={};cur.e.forEach((x,i)=>{if(i<=k)counts[x.l]=(counts[x.l]||0)+1});
 for(const l in boxes){boxes[l].classList.remove("on","fail","fixed","run");boxes[l].querySelector(".cnt").textContent=counts[l]?`×${counts[l]}`:""}
 const running=e&&isBar(e)&&t<e.t;
 if(e){const b=boxes[e.l];b.classList.add("on");if(e.st==="fail"||e.st==="fixed")b.classList.add(e.st);if(running)b.classList.add("run");
  if(k!==shownIdx){tok.textContent=running?"tay đang chạy…":e.job;tok.className="token "+(e.st==="fail"||e.st==="fixed"?e.st:"");tok.style.opacity=1;place(b);
   const now=$("now");now.className="now "+(e.st==="fail"||e.st==="fixed"?e.st:"");now.innerHTML=`<span class="t">${e.s.toFixed(1)} s</span>`;now.append(e.say);
   const lis=$("steps").children;[...lis].forEach((li,i)=>li.classList.toggle("cur",i===k));if(lis[k]&&$("steps").parentElement.open){const ol=$("steps");ol.scrollTop=lis[k].offsetTop-ol.clientHeight/2}
   shownIdx=k}}
 else{tok.style.opacity=0;$("now").className="now";$("now").textContent="Bấm ▶ để xem câu lệnh đi qua từng tầng.";shownIdx=-1}
 const done=t>=cur.end-0.05;$("badge").textContent=cur.verdict;$("badge").className="badge "+(cur.ok?"ok":"bad")+(done?" show":"");
 if(svg){const L=+svg.dataset.left,W=+svg.dataset.w,E=+svg.dataset.end,x=L+W*Math.min(t,E)/E;head.setAttribute("x1",x);head.setAttribute("x2",x);head.setAttribute("y1",+svg.dataset.top-4);head.setAttribute("y2",+svg.dataset.h+4);
  parts.forEach(p=>{const cx=+(p.getAttribute("cx")||p.getAttribute("x")||(p.querySelector("circle")||p).getAttribute("cx"));p.classList.toggle("future",cx>x+1)})}
 trajRender(t);
 $("scrub").value=Math.round(1000*t/total());$("clock").textContent=`${t.toFixed(1)} / ${cur.end.toFixed(1)} s`}
function frame(ts){if(!playing)return;const dt=(ts-last)/1000;last=ts;
 if(useVideo()&&!pv.paused)t=pv.currentTime;else if(!useVideo())t+=dt*speed;
 if(t>=total()){t=total();pause()}render();requestAnimationFrame(frame)}
function play(){if(t>=total()-0.01)seek(0);playing=true;$("pp").textContent="❚❚";$("pp").setAttribute("aria-label","Tạm dừng");
 if(useVideo()){pv.playbackRate=speed;pv.currentTime=t;pv.play().catch(()=>{})}last=performance.now();requestAnimationFrame(frame)}
function pause(){playing=false;pv.pause();$("pp").textContent="▶";$("pp").setAttribute("aria-label","Phát")}
function seek(T){t=Math.max(0,Math.min(total(),T));if(useVideo())pv.currentTime=t;shownIdx=-2;render()}
$("pp").onclick=()=>playing?pause():play();$("rs").onclick=()=>{seek(0);play()};
$("scrub").oninput=e=>seek(e.target.value/1000*total());$("pick").onchange=e=>load(+e.target.value,false);
pv.addEventListener("ended",()=>{t=total();pause();render()});
document.querySelectorAll(".spd button").forEach(b=>b.onclick=()=>{speed=+b.dataset.s;document.querySelectorAll(".spd button").forEach(x=>x.setAttribute("aria-pressed",x===b));pv.playbackRate=speed});
document.querySelectorAll("button.play").forEach(b=>b.onclick=()=>{load(BY[b.dataset.key],true);document.querySelector(".player").scrollIntoView({behavior:"smooth",block:"start"})});
addEventListener("resize",()=>{shownIdx=-2;render()});
{const q=new URLSearchParams(location.search);load(BY[q.get("run")]??BY[__DEFAULT__]??0,false);if(q.get("still"))document.body.classList.add("still");if(q.get("t"))seek(+q.get("t"))}
</script></body></html>
"""


def default_run(runs: list[dict]) -> str:
    """A run that shows the most: a slippery cube that was dropped, noticed and picked again, then placed."""
    good = [r for r in runs if r["success"] and any(e["step"] == "retry" for e in r["layers"]["trace"])]
    good.sort(key=lambda r: (r["condition"] != "cube_plastic", r["seconds"]["total"]))
    return (good or runs)[0]["key"]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--choose", action="store_true", help="only write web_keys.json in round3/test, round3/test31 and round3/test33/{soft,can}: the runs whose paths and videos the page needs")
    args = parser.parse_args()
    third, fourth, sixth = args.data / "round3/test", args.data / "round3/test31", args.data / "round3/test33"
    sixths = (sixth / "soft", sixth / "can")
    if args.choose:
        for part in filter(finished, (third, fourth, *sixths)):
            keys = [f"{r['condition']}_{r['key']}" for r in choose(part)]
            if part == fourth:
                keys += [f"v3_{r['key']}" for r in results_of(part) if (r["family"], r["condition"]) == ("far", "v3")][:FAR_PAIRS]
            if part in sixths:
                rows = [r for r in results_of(part) if r["family"] in ("hold", "can") and r["goals"][0]["object"] == "can"]
                keys += [k for c in ("full", "v32") for r in [r for r in rows if r["condition"] == c][:PAIRS_33] if (k := f"{c}_{r['key']}") not in keys]
            (part / "web_keys.json").write_text(json.dumps(keys))
            print(part.name, len(keys), "runs")
        return 0
    folder = args.data / "layer_trace"
    runs = [r for r in load(folder) if "layers" in r and "trace" in r["layers"]]
    first_round, runs = runs, runs + [r for part in sixths for r in load_round_three(part)] + load_round_three(fourth) + load_round_three(third)
    (args.out / "videos").mkdir(parents=True, exist_ok=True)
    cards, pdata = [], []
    for run in runs:
        source, name = (third if run["condition"].startswith("r3_") else fourth if run["condition"].startswith("r31_") else sixths["_can_" in run["key"]] if run["condition"].startswith("r33_") else folder) / "videos" / f"{run['key']}.mp4", None
        if source.exists():
            name = f"videos/{source.name}"
            shutil.copyfile(source, args.out / name)
        cards.append(card(run, name))
        pdata.append(player_data(run, name))
    def shown(source: Path, name: str) -> str | None:
        if not source.exists():
            return None
        shutil.copyfile(source, args.out / "videos" / name)
        return f"videos/{name}"

    def clip_of(key: str) -> str | None:
        return next((v for part in (third, fourth, *sixths) if (v := shown(part / "videos" / f"{key}.mp4", f"{key}.mp4"))), None)

    compared = round_three_data(third, clip_of)
    if compared:
        (args.out / "round3.json").write_text(json.dumps({**compared, "next": round_four_data(fourth, clip_of), "six": round_six_data(sixth, clip_of), "sealed": sealed_data(args.data / "report_study/plots/numbers.json"), "language": language_data(args.data / "report_study/plots/numbers.json"),
                                                          "weight": weight_data(args.data / "report_study/plots/numbers.json", args.data / "round3/test32"),
                                                          "can": can_data(args.data / "report_study/plots/numbers.json", args.data / "round3/testcan",
                                                                          lambda bench, key: shown(args.data / f"round3/testcan/{bench}/videos/{key}.mp4", f"can_{bench}_{key}.mp4"))}, ensure_ascii=False))
    if (folder / "paths.json").exists():
        paths = json.loads((folder / "paths.json").read_text())
        for part in (third, fourth, *sixths):
            if (part / "paths.json").exists():
                paths["runs"].update(json.loads((part / "paths.json").read_text())["runs"])
        text = json.dumps(paths, separators=(",", ":"))
        (args.out / "paths.js").write_text(f"window.PATHS_DATA={text};\n")
        (args.out / "paths.json").write_text(text)
    tiles, table = overview(first_round)
    kinds = [k for k in KIND if any(r["condition"] == k for r in runs)]
    filters = '<button aria-pressed="true" data-f="all">Tất cả</button>' + "".join(f'<button aria-pressed="false" data-f="{k}">{KIND[k]}</button>' for k in kinds) \
        + '<button aria-pressed="false" data-f="bad">Chỉ lượt sai</button>'
    page = (PAGE.replace("__N__", str(len(runs))).replace("__FIRST__", str(len(first_round))).replace("__ARCH__", layers_figure()).replace("__TILES__", tiles).replace("__SHARE__", spent(first_round))
            .replace("__PDATA__", json.dumps(pdata, ensure_ascii=False).replace("</", "<\\/"))
            .replace("__DEFAULT__", json.dumps(default_run(runs)))
            .replace("__TABLE__", table).replace("__FILTERS__", filters).replace("__CARDS__", "\n".join(cards)))
    (args.out / "lenh-qua-tang.html").write_text(page)
    table_rows = []
    for kind, label in KIND.items():
        group = [r for r in first_round if r["condition"] == kind]
        if group:
            stops = collections.Counter(r["layers"]["summary"]["stopped_at"] for r in group)
            table_rows.append({"kind": kind, "label": label, "ok": sum(r["success"] for r in group), "n": len(group),
                               "stopped": {k: n for k, n in stops.items() if k}, "retries": sum(e["step"] == "retry" for r in group for e in r["layers"]["trace"]),
                               "median_s": round(statistics.median(r["seconds"]["total"] for r in group), 1)})
    parts = {"language": 0.0, "perception": 0.0, "planning": 0.0, "motion": 0.0}
    for r in first_round:
        for k in parts:
            parts[k] += r["seconds"].get(k, 0.0)
    rows = json.loads((args.out / "runs.json").read_text())["rows"] if (args.out / "runs.json").exists() else []  # the table of all runs, for the counts on the front page
    (args.out / "trace-runs.json").write_text(json.dumps({"default": default_run(runs), "runs": pdata, "kinds": table_rows, "seconds": parts,
                                                          "mustRefuse": sorted(MUST_REFUSE),
                                                          "firstRound": len(first_round),
                                                          "table": {"runs": len(rows), "videos": sum(bool(r[-1]) for r in rows), "groups": len({r[0] for r in rows}), "mb": round((args.data / "report_study/so-lieu.csv").stat().st_size / 1e6, 1)} if rows else None,
                                                          "falseOk": sum(1 for r in first_round if r.get("claimed") and not r["success"])}, ensure_ascii=False))
    print(f"lenh-qua-tang.html: {len(runs)} runs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
