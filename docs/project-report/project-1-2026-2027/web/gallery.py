"""The list of videos for the web report: one per traced run, plus the SmolVLA rollouts."""

from __future__ import annotations

import json
import os
from pathlib import Path

GROUPS = {"ablation": "Bỏ từng thành phần", "calibration": "Camera lệch", "friction": "Độ trơn của khối", "mass": "Khối lượng", "workspace": "Vùng làm việc", "repeat": "Lặp lại cùng cảnh",
          "long": "Lệnh nhiều bước", "stop": "Dừng khi đang chạy", "refuse": "Từ chối lệnh"}
WORDS = {"full": "đủ thành phần", "no_retry": "bỏ thử lại", "no_check": "bỏ kiểm tra", "no_camera": "bỏ camera", "rubber": "cao su", "plastic": "nhựa trơn", "tower": "xếp tháp", "sort": "chia 3 khối",
         "hold": "lệnh dừng", "estop": "dừng khẩn cấp", "missing": "thiếu vật", "occupied": "chỗ đặt có vật", "too_far": "ngoài tầm với", "not_understood": "câu không hiểu"}


def clips(data: Path) -> list[tuple[Path, dict]]:
    found = []
    for path in sorted((data / "report_study/results").glob("*.jsonl")):
        for row in map(json.loads, path.read_text().splitlines()):
            video = data / "report_study/videos" / f"{row['key']}.mp4"
            if row["experiment"] in GROUPS and video.exists():
                condition = ", ".join(WORDS.get(w, w) for w in row["condition"].split("/"))
                found.append((video, {"group": GROUPS[row["experiment"]], "ok": bool(row["success"]), "title": f"{condition[:1].upper()}{condition[1:]}, cảnh {row['seed']}. Lệnh: “{row.get('text', '')}”."}))
    for folder, name in ((data / "method_study/vla", lambda stem: "SmolVLA v4"), (data / "report_study/vla", lambda stem: "SmolVLA v5" if stem.startswith("v5") else f"SmolVLA v4, {int(stem[4:10]) // 1000} nghìn bước")):
        for path in sorted(folder.glob("*.json")):
            row, video = json.loads(path.read_text()), path.with_suffix(".mp4")
            if video.exists():
                scene = "cảnh lạ" if "wide" in path.stem else "cảnh quen"
                found.append((video, {"group": name(path.stem), "ok": bool(row["success"]), "title": f"{scene[:1].upper()}{scene[1:]} {row['seed']}. Lệnh: “{row['task']}”."}))
    order = list(GROUPS.values())
    return sorted(found, key=lambda item: order.index(item[1]["group"]) if item[1]["group"] in order else len(order))


def publish(data: Path, site: Path) -> list[dict]:
    """Links, not copies: the videos stay where the experiments wrote them."""
    folder, out = site / "videos", []
    folder.mkdir(parents=True, exist_ok=True)
    for video, entry in clips(data):
        name = f"vla5_{video.name}" if video.parent.parent.name == "report_study" and video.parent.name == "vla" else f"vla4_{video.name}" if video.parent.name == "vla" else video.name
        if not (folder / name).exists():
            os.symlink(video.resolve(), folder / name)
        out.append({"src": f"videos/{name}", **entry})
    return out
