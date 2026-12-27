"""The page "Ví dụ đa tầng": every multimodal run of layer_study, layer by layer, and the obstacle moves.

    python3 layers_page.py --data ~/robotarm-vla --out ~/robotarm-vla/report_web
Writes vi-du-da-tang.html and layers.json next to the web report. Standard library only; the
parser's first answer is recomputed with control/VlaRunner/command_parser.py (pure Python)."""

from __future__ import annotations

import argparse
import html
import re
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "control" / "VlaRunner"))
from command_parser import parse  # noqa: E402

NAMES = {"red_cube": "khối đỏ", "blue_cube": "khối xanh dương", "green_cube": "khối xanh lá", "can": "lon"}
PLACES = {"middle": "giữa", "left": "trái", "right": "phải"}
KIND = {"spatial": "Chọn theo vị trí", "semantic": "Mô tả màu bằng vật quen", "refuse": "Vật không có trên bàn"}
RULE = {"nearest_robot": "khối gần robot nhất", "farthest_robot": "khối xa robot nhất", "leftmost": "khối bên trái nhất", "rightmost": "khối bên phải nhất", "nearest_can": "khối gần lon nhất"}
CODES = {"vlm_refused": "từ chối: không có vật khớp", "vlm_invalid": "từ chối: câu trả lời không hợp lệ", "vlm_unreadable": "từ chối: không đọc được câu trả lời"}


def rows(folder: Path, name: str) -> list[dict]:
    return [json.loads(line) for path in sorted((folder / "results").glob(f"{name}.w*.jsonl")) for line in path.read_text().splitlines() if line.strip()]


def action_text(actions: list[dict]) -> str:
    out = []
    for a in actions:
        if a["action"] == "pick":
            out.append(f"gắp {NAMES[a['object']]}")
        elif a["action"] == "place":
            out.append(f"đặt {NAMES[a['object']]} " + (f"lên {NAMES[a['on']]}" if "on" in a else f"bên {PLACES.get(a['location'], a['location'])}"))
        else:
            out.append(a["action"])
    return " → ".join(out) or "không có"


def model_step(raw: str) -> str:
    first = raw.split("\n")[0]
    if first.startswith("(luật vị trí)"):
        rule = first.split(")")[1].strip()
        return f"Luật vị trí: “{RULE.get(rule, rule)}”, khối được chọn bằng toạ độ camera đo"
    if first.startswith("(luật)"):
        return "Luật: câu chỉ có chữ “khối”, không mô tả gì"
    if "|" in first:
        number, check = (part.strip() for part in first.split("|", 1))
        return f"VLM chọn số {html.escape(number)}, hỏi lại trả lời “{html.escape(check)}”"
    return f"VLM trả lời “{html.escape(first)}”" if first else "Không cần VLM"


def card(run: dict, video: str | None) -> str:
    first = parse(run["text"])
    lang = run.get("layers", {}).get("language", {})
    seen = lang.get("seen", {})
    rewritten = next((line[3:] for line in lang.get("raw", "").splitlines() if line.startswith("=> ")), "")
    goal = (run.get("goals") or [{}])[0]
    if run["condition"] == "refuse":
        verdict = ("ok", "Từ chối đúng") if run["success"] else ("bad", "Lẽ ra phải từ chối")
    else:
        verdict = ("ok", "Đạt") if run["success"] else ("bad", "Không đạt")
    steps = [
        ("1 · Luật đọc câu", f"{'hiểu' if first.ok else 'không hiểu'}: {html.escape(first.message or action_text(first.actions))}"),
        ("2 · Camera định vị", "; ".join(f"{NAMES[n]} ({v[0] * 100:.0f}, {v[1] * 100:.0f}) cm" for n, v in seen.items()) or "—"),
        ("3 · Chọn vật", model_step(lang.get("raw", "")) + (f" — {html.escape(CODES.get(lang.get('code'), ''))}" if lang.get("code") in CODES else "")),
        ("4 · Luật đọc lại", f"“{html.escape(rewritten)}” → {action_text(run.get('actions', []))}" if rewritten else html.escape(lang.get("message", "") or "—")),
        ("5 · IK, an toàn, chạy", "<br>".join(html.escape(e) for e in run.get("events", [])[1:]) or "không chạy (đã từ chối)"),
        ("6 · Camera kiểm tra", f"{run.get('attempts', 0)} lần thử; sai số đặt {goal['error_m'] * 1000:.0f} mm" if goal.get("error_m") is not None and run["condition"] != "refuse"
         else f"không vật nào xê dịch quá 5 mm" if run["condition"] == "refuse" and run["success"] else "—"),
    ]
    t = run.get("seconds", {})
    timing = " · ".join(f"{label} {t[k]:.2f} s" for k, label in (("language", "hiểu lệnh"), ("perception", "nhìn"), ("planning", "IK"), ("motion", "chuyển động")) if k in t)
    card.data = {"key": run["key"], "kind": run["condition"], "kindLabel": KIND[run["condition"]], "seed": run["seed"], "text": run["text"], "ok": verdict[0] == "ok",
                 "verdict": verdict[1], "video": video, "timing": timing,
                 "steps": [[a, html.unescape(re.sub(r"<br>", "\n", b))] for a, b in steps]}
    body = "".join(f"<tr><th>{a}</th><td>{b}</td></tr>" for a, b in steps)
    link = f'<a class="vid" href="{video}">Xem video</a>' if video else ""
    return (f'<article class="run" data-kind="{run["condition"]}"><header><span class="tag {verdict[0]}">{verdict[1]}</span><span class="kind">{KIND[run["condition"]]} · cảnh {run["seed"]}</span>{link}</header>'
            f'<p class="say">“{html.escape(run["text"])}”</p><table>{body}</table><p class="time">{timing}</p></article>')


def push_table(runs: list[dict], videos: dict[str, str]) -> str:
    by = {(r["seed"], r["condition"]): r for r in runs}
    out = []
    for seed in sorted({r["seed"] for r in runs}):
        off, on = by.get((seed, "off")), by.get((seed, "on"))
        if not off or not on:
            continue
        moved = ", ".join(f"{NAMES.get(n, n)} lệch {d['shift_mm']:.0f} mm" + (f", lật {d['tilt_deg']:.0f}°" if d["tilt_deg"] > 20 else "") for n, d in off["disturbed"].items())
        link = lambda r: f' · <a href="{videos[r["key"]]}">video</a>' if r["key"] in videos else ""  # noqa: E731
        out.append(f'<tr><td>{seed}</td><td class="bad">{html.escape(moved) or "không"}{link(off)}</td><td>{html.escape(on["result"].removeprefix("program rejected: "))}{link(on)}</td></tr>')
    return ("<table class=\"obs\"><thead><tr><th>Cảnh</th><th>Không gửi vật cản: điều xảy ra</th><th>Có gửi vật cản: máy chủ trả lời</th></tr></thead><tbody>"
            + "".join(out) + "</tbody></table>")


def obstacle_table(runs: list[dict]) -> str:
    by = {(r["seed"], r["condition"]): r["tried"] for r in runs}
    lines = []
    for seed in sorted({r["seed"] for r in runs}):
        if (seed, "off") not in by or (seed, "on") not in by:
            continue
        for k, (off, on) in enumerate(zip(by[(seed, "off")], by[(seed, "on")]), 1):
            if off["result"] == "no IK":
                continue
            touched = ", ".join(f"{NAMES.get(n, n)} {d['shift_mm']:.0f} mm/{d['tilt_deg']:.0f}°" for n, d in (off.get("disturbed") or {}).items())
            refused = on["result"].removeprefix("program rejected: ") if "rejected" in on["result"] else ""
            lines.append(f'<tr class="{"hit" if touched else ""}"><td>{seed}·{k}</td><td>{NAMES.get(off["near"], off["near"])}</td><td>{off["point"][2] * 100:.0f} cm</td>'
                         f'<td>{html.escape(touched) or "không"}</td><td>{html.escape(refused) or "cho chạy"}</td></tr>')
    return ("<table class=\"obs\"><thead><tr><th>Cảnh·lượt</th><th>Đi gần</th><th>Độ cao</th><th>Không gửi vật cản: vật bị chạm</th><th>Có gửi vật cản: máy chủ</th></tr></thead><tbody>"
            + "".join(lines) + "</tbody></table>")


PAGE = """<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ví dụ đa tầng · Đồ án 1</title>
<style>
:root{--bg:#f6f5f2;--card:#fff;--ink:#1d1d1b;--muted:#66655f;--line:#e2e0da;--accent:#1f5fa8;--ok:#1b7a4a;--bad:#b03030}
@media (prefers-color-scheme:dark){:root{--bg:#161615;--card:#21211f;--ink:#eceae4;--muted:#a3a19a;--line:#34332f;--accent:#7fb0e8;--ok:#5cc28b;--bad:#ee7a7a}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,"Segoe UI",Roboto,sans-serif}
main{max-width:1080px;margin:0 auto;padding:32px 18px 60px}a{color:var(--accent)}h1{font-size:24px;margin:0 0 6px}h2{font-size:18px;margin:36px 0 10px}
.sub{color:var(--muted);margin:0 0 18px}img.diagram{width:100%;background:#fff;border-radius:8px}
.filters{display:flex;gap:8px;flex-wrap:wrap;margin:14px 0}.filters button{border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:16px;padding:4px 12px;cursor:pointer}
.filters button[aria-pressed=true]{border-color:var(--accent);color:var(--accent);font-weight:600}
.runs{display:grid;grid-template-columns:repeat(auto-fill,minmax(480px,1fr));gap:12px}@media (max-width:560px){.runs{grid-template-columns:1fr}}
.run{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px}.run header{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.tag{font-size:12px;font-weight:700;padding:2px 8px;border-radius:10px}.tag.ok{color:var(--ok);border:1px solid var(--ok)}.tag.bad{color:var(--bad);border:1px solid var(--bad)}
.kind{color:var(--muted);font-size:13px}.vid{margin-left:auto;font-size:13px}.say{font-weight:600;margin:8px 0}
.run table{border-collapse:collapse;width:100%;font-size:13px}.run th{text-align:left;white-space:nowrap;color:var(--muted);font-weight:500;padding:3px 10px 3px 0;vertical-align:top;width:9.5em}
.run td{padding:3px 0;border-top:1px solid var(--line)}.run th{border-top:1px solid var(--line)}.time{color:var(--muted);font-size:12px;margin:6px 0 0}
.obs{border-collapse:collapse;width:100%;font-size:13px;background:var(--card)}.obs th,.obs td{border-bottom:1px solid var(--line);padding:4px 8px;text-align:left}.obs tr.hit td,.obs td.bad{color:var(--bad)}
.wrap{overflow-x:auto}.sum{display:flex;gap:10px;flex-wrap:wrap}.sum div{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 14px}.sum b{font-size:20px;display:block}
</style></head><body><main>
<p><a href="/">← Trang tổng</a> · <a href="./">Báo cáo</a></p>
<h1>Ví dụ đa tầng: từ câu lệnh tới chuyển động</h1>
<p class="sub">Mỗi thẻ là một lượt chạy thật trong mô phỏng: câu lệnh đi qua từng tầng, mỗi tầng ghi lại nó đã thấy gì và quyết định gì. Đáp án được chấm bằng vị trí thật của vật, robot không biết vị trí này.</p>
<img class="diagram" src="figures/so-do-tang-hieu-lenh.png" alt="Sơ đồ tầng hiểu lệnh">
<div class="sum">__SUMMARY__</div>
<h2>Lệnh cần nhìn mới hiểu được (__N__ lượt)</h2>
<div class="filters" role="group" aria-label="Lọc theo loại câu"><button aria-pressed="true" data-f="all">Tất cả</button><button aria-pressed="false" data-f="spatial">Chọn theo vị trí</button><button aria-pressed="false" data-f="semantic">Mô tả màu</button><button aria-pressed="false" data-f="refuse">Vật không có</button></div>
<div class="runs">__CARDS__</div>
<h2>Minh hoạ: tay kẹp quét ngang qua khối đỏ</h2>
<p class="sub">Chỉ để minh hoạ, không phải số liệu đo: ở 5 cảnh, tay kẹp đóng hạ xuống 3 cm cạnh khối đỏ rồi quét ngang qua nó. Mỗi cảnh chạy hai lần.</p>
<div class="wrap">__PUSH__</div>
<h2>Kiểm tra va chạm với vật trên bàn</h2>
<p class="sub">Cùng một chuyển động (tay mở đi xuống gần một vật rồi lên) chạy hai lần: không gửi và có gửi các vật camera thấy làm vật cản. Dòng đỏ: chuyển động làm vật xê dịch hơn 1 cm hoặc nghiêng hơn 20° khi không gửi.</p>
<div class="wrap">__OBSTACLES__</div>
</main><script>
document.querySelectorAll(".filters button").forEach(b=>b.addEventListener("click",()=>{document.querySelectorAll(".filters button").forEach(x=>x.setAttribute("aria-pressed",x===b));
document.querySelectorAll(".run").forEach(r=>{r.hidden=b.dataset.f!=="all"&&r.dataset.kind!==b.dataset.f})}));
</script></body></html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    folder = args.data / "layer_study"
    runs = sorted(rows(folder, "multimodal"), key=lambda r: (list(KIND).index(r["condition"]), r["seed"]))
    obstacles = rows(folder, "obstacles")
    (args.out / "videos").mkdir(parents=True, exist_ok=True)
    cards, data_cards = [], []
    for run in runs:
        source = folder / "videos" / f"{run['key']}.mp4"
        name = None
        if source.exists():
            name = f"videos/{source.name}"
            shutil.copyfile(source, args.out / name)
        cards.append(card(run, name))
        data_cards.append(card.data)
    push_folder, push_videos = args.data / "push_demo", {}
    push = rows(push_folder, "push")
    for run in push:
        source = push_folder / "videos" / f"{run['key']}.mp4"
        if source.exists():
            push_videos[run["key"]] = f"videos/{source.name}"
            shutil.copyfile(source, args.out / push_videos[run["key"]])
    wins = {k: (sum(r["success"] for r in runs if r["condition"] == k), sum(r["condition"] == k for r in runs)) for k in KIND}
    summary = "".join(f"<div><b>{w}/{n}</b>{KIND[k]}</div>" for k, (w, n) in wins.items() if n)
    page = PAGE.replace("__SUMMARY__", summary).replace("__N__", str(len(runs))).replace("__CARDS__", "\n".join(cards)).replace("__OBSTACLES__", obstacle_table(obstacles)).replace("__PUSH__", push_table(push, push_videos))
    (args.out / "vi-du-da-tang.html").write_text(page)
    push_rows = []
    by = {(r["seed"], r["condition"]): r for r in push}
    for seed in sorted({r["seed"] for r in push}):
        off, on = by.get((seed, "off")), by.get((seed, "on"))
        if off and on:
            push_rows.append({"seed": seed, "moved": [{"object": NAMES.get(n, n), "shift_mm": round(d["shift_mm"]), "tilt_deg": round(d["tilt_deg"])} for n, d in off["disturbed"].items()],
                              "server": on["result"].removeprefix("program rejected: "), "videoOff": push_videos.get(off["key"]), "videoOn": push_videos.get(on["key"])})
    moves = []
    pairs = {(r["seed"], r["condition"]): r["tried"] for r in obstacles}
    for seed in sorted({r["seed"] for r in obstacles}):
        if (seed, "off") in pairs and (seed, "on") in pairs:
            for k, (off, on) in enumerate(zip(pairs[(seed, "off")], pairs[(seed, "on")]), 1):
                if off["result"] != "no IK":
                    moves.append({"id": f"{seed}·{k}", "near": NAMES.get(off["near"], off["near"]), "height_cm": round(off["point"][2] * 100),
                                  "touched": ", ".join(f"{NAMES.get(n, n)} {d['shift_mm']:.0f} mm" for n, d in (off.get("disturbed") or {}).items()),
                                  "refused": on["result"].removeprefix("program rejected: ") if "rejected" in on["result"] else ""})
    (args.out / "layers.json").write_text(json.dumps({"kinds": KIND, "runs": data_cards, "push": push_rows, "moves": moves}, ensure_ascii=False))
    print(f"vi-du-da-tang.html: {len(runs)} runs, {len(obstacles)} obstacle runs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
