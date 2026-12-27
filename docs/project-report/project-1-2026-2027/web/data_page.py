"""One table with every run (so-lieu.html, runs.json) and the same rows as so-lieu.csv next to the results."""

from __future__ import annotations

import csv
import json
import re
import shutil
from pathlib import Path

from gallery import GROUPS, WORDS

COLUMNS = ["Nhóm", "Điều kiện", "Cảnh", "Câu lệnh", "Kết quả", "Số lần thử", "Sai số đặt (mm)", "Thời gian (s)", "Ghi chú", "Video"]
METHODS = {"pipeline_narrow": "Pipeline, cảnh quen", "pipeline_wide": "Pipeline, cảnh lạ", "fixed_narrow": "Kịch bản cố định, cảnh quen", "fixed_wide": "Kịch bản cố định, cảnh lạ",
           "plastic_wide": "Pipeline, khối nhựa trơn", "lab_wide": "Pipeline, phòng lab", "stack_wide": "Pipeline, xếp chồng", "can_narrow": "Pipeline, lon 150 g"}


# Rounds 3 to 3.3 and the can (vlm_study/PROTOCOL.md, parts 7 to 13): the versions of the system, on tables that are not ready for the sentence.
FAMILY = {"detour": "vật lạ chắn đường", "occupied": "chỗ đặt có vật", "covered": "khối bị đè", "hemmed": "khối bị kẹp giữa", "goal": "đổi chỗ, xếp tháp, dọn chỗ", "plain": "cảnh thường",
          "word": "đổi một chữ trong câu", "far": "khối ở xa", "stack": "đặt lên khối khác", "slippery": "khối trơn", "can": "lon 150 g", "hold": "giữ vật giữa hai câu"}
ROUNDS = {"test": ("Bàn chưa sẵn sàng: bản cũ và bản 3", {"old": "bản cũ", "see": "bản 3, tắt xử lý khi bị chặn", "full": "bản 3", "no": "bản 3, người dùng đáp “không”"}),
          "test31": ("Bản 3 và bản 3.1", {"v3": "bản 3", "full": "bản 3.1", "see": "bản 3.1, tắt xử lý khi bị chặn"}),
          "test32/hard": ("Bản 3.1 và bản 3.2", {"v31": "bản 3.1, mô hình kẹp cũ", "full": "bản 3.2, mô hình kẹp cũ"}),
          "test32/soft": ("Bản 3.1 và bản 3.2", {"v31": "bản 3.1, đệm đàn hồi", "full": "bản 3.2, đệm đàn hồi"}),
          "testcan/hard": ("Lon 150 g, bản 3.1 và 3.2", {"v31": "bản 3.1, mô hình kẹp cũ", "full": "bản 3.2, mô hình kẹp cũ"}),
          "testcan/soft": ("Lon 150 g, bản 3.1 và 3.2", {"v31": "bản 3.1, đệm đàn hồi", "full": "bản 3.2, đệm đàn hồi"}),
          "testcan/rim": ("Lon 150 g, bản 3.1 và 3.2", {"v31": "bản 3.1, đệm đàn hồi, sửa lon lắc", "full": "bản 3.2, đệm đàn hồi, sửa lon lắc"}),
          "testcan_old/asis": ("Lon 150 g, bản đầu, đo thêm", {"old": "bản đầu, mô phỏng của bản đầu"}),
          "testcan_old/hard": ("Lon 150 g, bản đầu, đo thêm", {"old": "bản đầu, mô hình kẹp cũ"}),
          "testcan_old/rim": ("Lon 150 g, bản đầu, đo thêm", {"old": "bản đầu, đệm đàn hồi, sửa lon lắc"}),
          "test33/soft": ("Bản 3.2 và bản 3.3", {"v32": "bản 3.2", "full": "bản 3.3"}),
          "test33/can": ("Bản 3.2 và bản 3.3", {"v32": "bản 3.2", "full": "bản 3.3"})}
GRIDS = {"workspace_on_v3": "bản 3", "workspace_on": "bản 3.1", "workspace_v3": "bản 3, tắt kiểm tra vật cản", "workspace": "bản 3.1, tắt kiểm tra vật cản"}


def result(row: dict) -> str:
    return "Đạt" if row["success"] else "Hỏng"


def note(row: dict) -> str:
    if row.get("experiment") == "stop":
        return f"dừng sau {row['stop_s'] * 1000:.0f} ms, đi thêm {row['travel_mm']:.1f} mm".replace(".", ",") if row.get("stop_s") is not None else ""
    if not row["success"] and row.get("claimed"):
        return "Robot báo xong nhưng kết quả sai."
    return row.get("message") or ""


def rows(data: Path) -> list[list]:
    out = []
    number = lambda v, scale=1, digits=1: None if v is None else round(v * scale, digits)  # noqa: E731
    for name, title in METHODS.items():
        for r in map(json.loads, (data / "method_study" / f"{name}.jsonl").read_text().splitlines()):
            out.append(["So sánh phương pháp", title, r["seed"], r["text"], result(r), r.get("attempts"), number(r.get("place_err_m") if r["lifted"] else None, 1000), number(r["seconds"]["total"]), note(r), ""])
    for folder, name in ((data / "method_study/vla", lambda s: "SmolVLA v4"), (data / "report_study/vla", lambda s: "SmolVLA v5" if s.startswith("v5") else f"SmolVLA v4, {int(s[4:10]) // 1000} nghìn bước")):
        for path in sorted(folder.glob("*.json")):
            r, kind = json.loads(path.read_text()), "cảnh lạ" if "wide" in path.stem else "cảnh quen"
            video = f"videos/vla{5 if folder.parent.name == 'report_study' else 4}_{path.stem}.mp4"
            out.append(["SmolVLA", f"{name(path.stem)}, {kind}", r["seed"], r["task"], result(r), None, number(r.get("place_err_m") if r["lifted"] else None, 1000), number(r["duration_s"]), "" if r["success"] else "Hết giờ", video])
    for path in sorted((data / "report_study/results").glob("*.jsonl")):
        for r in map(json.loads, path.read_text().splitlines()):
            if r["experiment"] not in GROUPS:                  # random joint targets are not scored one by one
                continue
            condition, extra = ", ".join(WORDS.get(w, w) for w in r["condition"].split("/")), note(r)
            if r["experiment"] == "workspace":
                condition, extra = "lưới 132 vị trí", f"Vật ở ({', '.join(r['condition'].split(','))}) m. {extra}".strip()
            elif r["experiment"] == "friction":
                condition = "hệ số ma sát " + condition.replace(".", ",")
            condition = condition.replace("scene", "cảnh")
            errors = [g["error_m"] for g in r.get("goals") or [] if g.get("lifted") and g.get("error_m") is not None]
            out.append([GROUPS[r["experiment"]], condition, r["seed"], r.get("text", ""), result(r), r.get("attempts"), number(max(errors) if errors else None, 1000), number((r.get("seconds") or {}).get("total")), extra, f"videos/{r['key']}.mp4"])
    for folder, (group, versions) in ROUNDS.items():
        for path in sorted((data / "round3" / folder / "results").glob("*.jsonl")):
            for r in map(json.loads, path.read_text().splitlines()):
                errors = [g["error_m"] for g in r.get("goals") or [] if r["reached"] and g.get("error_m") is not None]
                extra = "Làm xê dịch vật khác." if r["hit"] else "Không động vào vật nào." if r["condition"] == "no" and r["success"] else note(r)
                out.append([group, f"{FAMILY[r['family']]}, {versions[r['condition']]}", r["seed"], r["text"], result(r), sum(rep.get("attempts") or 0 for rep in r["reports"]), number(max(errors) if errors else None, 1000), number(r["seconds"]), extra, "" if folder.startswith(("test32", "testcan")) else f"videos/{r['condition']}_{r['key']}.mp4"])
    for folder, version in GRIDS.items():
        for path in sorted((data / "round3" / folder / "results").glob("*.jsonl")):
            for r in map(json.loads, path.read_text().splitlines()):
                errors = [g["error_m"] for g in r.get("goals") or [] if g.get("lifted") and g.get("error_m") is not None]
                out.append(["Vùng làm việc, bản 3 và bản 3.1", version, r["seed"], r["text"], result(r), r.get("attempts"), number(max(errors) if errors else None, 1000), number((r.get("seconds") or {}).get("total")),
                            f"Vật ở ({', '.join(r['condition'].split(','))}) m. {note(r)}".strip(), ""])
    groups = list(dict.fromkeys(row[0] for row in out))
    amount = lambda text: [int(p) if p.isdigit() else p for p in re.split(r"(\d+)", text)]  # noqa: E731  5 mm before 10 mm
    return sorted(out, key=lambda row: (groups.index(row[0]), amount(row[1]), row[2]) if row[0] not in ("So sánh phương pháp", "SmolVLA") else (groups.index(row[0]), [], 0))


def publish(data: Path, site: Path) -> int:
    table = rows(data)
    for row in table:
        if row[-1] and not (site / row[-1]).exists():
            row[-1] = ""
    (site / "runs.json").write_text(json.dumps({"columns": COLUMNS, "rows": table}, ensure_ascii=False))
    shutil.copy2(Path(__file__).with_name("so-lieu.html"), site / "so-lieu.html")
    with (data / "report_study/so-lieu.csv").open("w", newline="", encoding="utf-8-sig") as f:
        csv.writer(f).writerows([COLUMNS, *table])
    (site / "tai-ve").mkdir(exist_ok=True)
    shutil.copy2(data / "report_study/so-lieu.csv", site / "tai-ve/so-lieu.csv")  # what the download buttons give
    return len(table)
