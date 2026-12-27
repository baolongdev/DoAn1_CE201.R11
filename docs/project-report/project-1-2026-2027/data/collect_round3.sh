#!/bin/bash
# Copies the results of rounds 3 to 3.3 and of the two can tests from the machine that ran them (~/robotarm-vla/round3) into data/round3.
# Results are gzipped, one file per condition:  zcat round3/test31/results/full.jsonl.gz | head -1
set -euo pipefail
FROM=~/robotarm-vla/round3 TO=$(cd "$(dirname "$0")" && pwd)/round3
pack() { mkdir -p "$TO/$2"; for c in $(ls "$FROM/$1"/*.jsonl | sed 's#.*/##; s#\.w[0-9]*\.jsonl##' | sort -u); do cat "$FROM/$1/$c".w*.jsonl | gzip -9n > "$TO/$2/$c.jsonl.gz"; done; }
for part in test test31; do
  pack "$part/results" "$part/results"; gzip -9nc "$FROM/$part/scenes.json" > "$TO/$part/scenes.json.gz"; cp "$FROM/$part/LOCKED.sha256" "$TO/$part/"
done
for test in test32 testcan; do # one plan and one seal for all benches of a test
  for bench in "$FROM/$test"/*/results; do
    bench=$test/$(basename "$(dirname "$bench")"); pack "$bench/results" "$bench/results"; gzip -9nc "$FROM/$bench/scenes.json" > "$TO/$bench/scenes.json.gz"
  done
  cp "$FROM/$test/LOCKED.sha256" "$FROM/$test/PROTOCOL.locked.md" "$FROM/$test/hand.json" "$TO/$test/"
done
cp "$FROM/test32/lines.json" "$FROM/hand_error.py" "$TO/test32/"
for bench in soft can; do pack "test33/$bench/results" "test33/$bench/results"; gzip -9nc "$FROM/test33/$bench/scenes.json" > "$TO/test33/$bench/scenes.json.gz"; done # version 3.3 against 3.2
cp "$FROM"/test33/{LOCKED.sha256,PROTOCOL.locked.md,phan-tich.txt,turn.json} "$FROM/analyse33.py" "$TO/test33/"
for bench in asis hard rim; do pack "testcan_old/$bench/results" "testcan_old/$bench/results"; done # the first version with the can, measured afterwards; the scenes are those of testcan
cp "$FROM/testcan_old/rocking.csv" "$FROM/testcan_old/run.sh" "$TO/testcan_old/"
for grid in workspace workspace_v3 workspace_on workspace_on_v3; do [ -d "$FROM/$grid/results" ] && pack "$grid/results" "$grid"; done
mkdir -p "$TO/l1"; for f in "$FROM"/l1/v*.jsonl; do gzip -9nc "$f" > "$TO/l1/$(basename "$f").gz"; done
mkdir -p "$TO/l1_v9"; for f in "$FROM"/l1_v9/run/*.jsonl; do gzip -9nc "$f" > "$TO/l1_v9/$(basename "$f").gz"; done # version 9 of the language layer; the plan is part 12 of PROTOCOL.md
cp "$FROM/l1_v9/run/judge.txt" "$FROM/l1_v9/judge.py" "$FROM/l1_v9/LOCKED.sha256" "$TO/l1_v9/"
cp "$FROM/stop_latency.jsonl" "$FROM/reach.json" "$FROM/turn.json" "$TO/"
cp ~/robotarm-vla/vlm_study/PROTOCOL.md "$TO/../vlm_study/PROTOCOL.md"
du -sh "$TO"
