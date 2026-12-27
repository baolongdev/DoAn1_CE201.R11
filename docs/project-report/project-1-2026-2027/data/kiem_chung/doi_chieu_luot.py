"""Đối chiếu từng lượt trong bảng tổng hợp (report_study/runs.json, so-lieu.csv) với tệp kết quả gốc.

Chạy trong thư mục data/:  python3 kiem_chung/doi_chieu_luot.py      (chỉ cần Python 3, không cần thư viện)

Mỗi lượt được so bằng: cảnh, câu lệnh, kết quả, số lần thử, sai số đặt, thời gian. Ngoài ra, kết quả đạt hay không
được tính lại từ các đại lượng thô khi tệp gốc có đủ dữ liệu, không lấy sẵn cột "success".
"""
import csv
import glob
import gzip
import json
import re
from collections import Counter, OrderedDict
from pathlib import Path

DATA = Path(__file__).resolve().parents[1]


def read(pattern):
    files = sorted(glob.glob(str(DATA / pattern)))
    assert files, pattern
    for name in files:
        with (gzip.open if name.endswith(".gz") else open)(name, "rt", encoding="utf-8") as f:
            yield from (json.loads(line) for line in f if line.strip())


def mm(v):
    return None if v is None else round(v * 1000, 1)


def sec(v):
    return None if v is None else round(v, 1)


raw, doubt = {}, []            # nhóm -> danh sách khóa của lượt; các lượt mà kết quả tính lại khác cột success


def add(group, r, attempts, error, seconds, again=None):
    raw.setdefault(group, []).append((r["seed"], r.get("text", r.get("task", "")), "Đạt" if r["success"] else "Hỏng", attempts, error, seconds))
    if again is not None:
        checked[group] += 1
        if bool(again) != bool(r["success"]):
            doubt.append((group, r.get("key", r["seed"]), r["success"], again))


checked = Counter()
for name in "pipeline_narrow pipeline_wide fixed_narrow fixed_wide plastic_wide lab_wide stack_wide can_narrow".split():
    limit = 0.02 if name.startswith("stack") else 0.04
    for r in read(f"method_study/{name}.jsonl"):
        e = r.get("place_err_m")
        # đủ gần đích và đã nhấc là điều kiện cần của một lượt đạt
        add("So sánh phương pháp", r, r.get("attempts"), mm(e) if r["lifted"] else None, sec(r["seconds"]["total"]), None if not r["success"] else r["lifted"] and e <= limit)
for r in read("smolvla/luot.jsonl"):
    if "phòng lab" in r["set"] or "thử nhỏ" in r["set"]:
        continue                                               # ba phép thử phụ, không nằm trong 6.892 lượt
    e = r["place_err_m"]
    add("SmolVLA", r, None, mm(e) if r["lifted"] else None, sec(r["duration_s"]), None if not r["success"] else r["lifted"] and e <= 0.04)
GROUP = {"ablation": "Bỏ từng thành phần", "calibration": "Camera lệch", "friction": "Độ trơn của khối", "mass": "Khối lượng", "workspace": "Vùng làm việc",
         "repeat": "Lặp lại cùng cảnh", "long": "Lệnh nhiều bước", "stop": "Dừng khi đang chạy", "refuse": "Từ chối lệnh"}


def scored(group, r):
    goals = r.get("goals") or []
    far = [g["error_m"] for g in goals if g.get("lifted") and g.get("error_m") is not None]
    again = None
    if goals and r.get("experiment") not in ("stop", "refuse"):
        again = all(g["ok"] for g in goals)
    add(group, r, r.get("attempts"), mm(max(far)) if far else None, sec((r.get("seconds") or {}).get("total")), again)


for r in read("report_study/results/*.jsonl"):
    if r["experiment"] in GROUP:
        scored(GROUP[r["experiment"]], r)
ROUND = {"test": "Bàn chưa sẵn sàng: bản cũ và bản 3", "test31": "Bản 3 và bản 3.1", "test32/*": "Bản 3.1 và bản 3.2", "testcan/*": "Lon 150 g, bản 3.1 và 3.2",
         "testcan_old/*": "Lon 150 g, bản đầu, đo thêm", "test33/*": "Bản 3.2 và bản 3.3"}
for folder, group in ROUND.items():
    for r in read(f"round3/{folder}/results/*.jsonl.gz"):
        far = [g["error_m"] for g in r.get("goals") or [] if r["reached"] and g.get("error_m") is not None]
        again = None if r["condition"] == "no" else r["reached"] and not r["hit"] and (r.get("let_go", True) if folder == "test33/*" else True)
        add(group, r, sum(x.get("attempts") or 0 for x in r["reports"]), mm(max(far)) if far else None, sec(r["seconds"]), again)
for r in read("round3/workspace*/workspace.jsonl.gz"):
    scored("Vùng làm việc, bản 3 và bản 3.1", r)

table = json.loads((DATA / "report_study/runs.json").read_text(encoding="utf-8"))["rows"]
with open(DATA / "report_study/so-lieu.csv", encoding="utf-8-sig", newline="") as f:
    sheet = list(csv.reader(f))[1:]
same = sum([("" if v is None else str(v)) for v in a[:9]] == b[:9] for a, b in zip(table, sheet))
print(f"runs.json: {len(table)} lượt; so-lieu.csv: {len(sheet)} lượt; giống nhau từng ô (trừ cột video): {same}")

groups = OrderedDict()
for row in table:
    groups.setdefault(row[0], []).append((row[2], row[3], row[4], row[5], row[6], row[7]))
print(f"\n| Nhóm | Bảng tổng hợp | Tệp gốc | Khớp | Đạt | Tính lại kết quả |\n|---|---:|---:|---:|---:|---:|")
total, bad = Counter(), 0
for group in list(groups) + [g for g in raw if g not in groups]:
    a, b = Counter(groups.get(group, [])), Counter(raw.get(group, []))
    match = sum((a & b).values())
    passed = sum(k[2] == "Đạt" for k in groups.get(group, []))
    n, m = sum(a.values()), sum(b.values())
    bad += n - match + m - match
    print(f"| {group} | {n} | {m} | {match} | {passed} | {checked[group]} |")
    for k in list((a - b).items())[:3]:
        print("   chỉ có trong bảng:", k)
    for k in list((b - a).items())[:3]:
        print("   chỉ có trong tệp gốc:", k)
    total.update(n=n, m=m, match=match, passed=passed, checked=checked[group])
print(f"| **Tổng** | {total['n']} | {total['m']} | {total['match']} | {total['passed']} | {total['checked']} |")
print(f"\nKết quả đạt hay không, tính lại từ dữ liệu thô: {total['checked']} lượt, khác cột success: {len(doubt)}")
for d in doubt[:10]:
    print("  ", d)
extra = Counter((r["set"], r["success"]) for r in read("smolvla/luot.jsonl") if "phòng lab" in r["set"] or "thử nhỏ" in r["set"])
print("\nBa phép thử phụ của SmolVLA:", {s: f"{extra[s, True]}/{extra[s, True] + extra[s, False]}" for s in dict.fromkeys(k[0] for k in extra)})
soft = list(read("round3/test33/soft/results/full.jsonl.gz"))
print(f"TN18 (Phụ lục A.3): {sum(r['success'] for r in soft)}/{len(soft)}; khối {sum(r['success'] for r in soft if r['family'] != 'hold')}/{sum(r['family'] != 'hold' for r in soft)}; hai câu lệnh {sum(r['success'] for r in soft if r['family'] == 'hold')}/{sum(r['family'] == 'hold' for r in soft)}")
print("\nKẾT QUẢ:", "khớp toàn bộ" if not bad and not doubt and same == len(table) == len(sheet) else "CÓ CHỖ LỆCH")
