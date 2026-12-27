"""How far the hand strays from the path the safety layer checked while it carries something.

python hand_error.py DIR... [--json OUT]     DIR holds results/ and traces/ of hierarchy_study.py; one line per condition

A program is checked as straight lines between its waypoints in joint space. For every 25 Hz sample in which the hand
carries an object (jaw closed, object more than 15 mm up and moving with the hand): the distance of the tool point, by the
measured joints, from the nearest point of the leg it is on. A run counts with its median and its largest distance."""
import argparse, glob, json, sys, warnings
from pathlib import Path
import numpy as np
sys.path.insert(0, "/home/aclab/Projects/DoAn1_CE201.R11/control/VlaRunner")
from tool_frame import tool_pose

CARRIED = {"Cube_Red", "Cube_Blue", "Cube_Green", "Can"}

def tool(q): return tool_pose([float(v) for v in q])[1]

def of(path):
    data = np.load(path); meta = json.loads(str(data["meta"])); rows, sent = data["rows"].astype(float), data["sent"].astype(float); ids = meta["ids"]
    size = {o["id"]: o["size"] for o in meta["scene"]["objects"]}
    came, leg, line, off, low = sent[0, :6], sent[0, :6], None, [], []
    for n in range(1, len(rows)):
        row, cmd = rows[n], sent[n]
        if np.abs(cmd[:6] - leg).max() > 1e-6: came, leg, line = leg, cmd[:6], None
        if cmd[6] > 0.5 or row[7] < 0.25: continue
        hand, before = row[8:11], rows[n - 1, 8:11]
        up = False
        for k, i in enumerate(ids):
            if i in CARRIED:
                at, was = row[11 + 7 * k:14 + 7 * k], rows[n - 1, 11 + 7 * k:14 + 7 * k]
                up |= bool(np.linalg.norm(at - hand) < 0.05 and at[2] > size[i][2] / 2 + 0.015 and np.linalg.norm((at - was) - (hand - before)) < 0.002)
        if not up: continue
        if line is None: line = np.array([tool(came + t * (leg - came)) for t in np.linspace(0, 1, 25)])
        here = tool(row[1:7]); a, d = line[:-1], np.diff(line, axis=0); long = np.maximum((d * d).sum(1), 1e-12)
        near = a + np.clip(((here - a) * d).sum(1) / long, 0, 1)[:, None] * d; away = here - near; best = int(np.argmin((away * away).sum(1)))
        off.append(1000 * np.linalg.norm(away[best])); low.append(-1000 * away[best][2])
    out = {"condition": meta["condition"], "key": meta["scene"]["key"], "family": meta["scene"]["family"], "samples": len(off)}
    return out | ({"off_mm": round(float(np.median(off)), 2), "worst_mm": round(float(np.max(off)), 2), "low_mm": round(float(np.median(low)), 2), "lowest_mm": round(float(np.max(low)), 2)} if off else {})

if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    p = argparse.ArgumentParser(); p.add_argument("dirs", nargs="+"); p.add_argument("--json"); a = p.parse_args(); every = []
    for folder in a.dirs:
        with ProcessPoolExecutor(12) as pool: got = list(pool.map(of, sorted(glob.glob(folder + "/traces/*.npz")), chunksize=4))
        result = {(r["condition"], r["key"]): r for f in glob.glob(folder + "/results/*.jsonl") for r in map(json.loads, open(f))}
        got = [g for g in got if (g["condition"], g["key"]) in result]
        for g in got:
            r = result[g["condition"], g["key"]]; g.update(bench=Path(folder).name, error_mm=[round(1000 * x["error_m"], 2) for x in r["goals"]], success=r["success"])
        every += got
        for c in sorted({g["condition"] for g in got}):
            m = [g for g in got if g["condition"] == c and g["samples"]]; q = lambda k: "/".join(f"{v:.1f}" for v in np.percentile([g[k] for g in m], [50, 90]))
            first = [e for g in m if g["success"] for e in g["error_mm"]]
            print(f"{Path(folder).name:5s} {c:5s} n={len(m)} (trung vị/90%) lệch khỏi đường đã kiểm tra {q('off_mm')} mm, lớn nhất trong lượt {q('worst_mm')} mm, thấp hơn đường {q('low_mm')} mm, thấp nhất {q('lowest_mm')} mm; lệch chỗ đặt {np.median(first):.1f}/{np.percentile(first, 90):.1f} mm")
    if a.json: Path(a.json).write_text(json.dumps(every))
