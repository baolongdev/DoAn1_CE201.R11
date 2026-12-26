#!/usr/bin/env bash
# The first version with the 150 g can on the 60 scenes of protocol part 11 (part 11e: added afterwards), three benches at once, six private servers each.
R=$HOME/robotarm-vla/round3; D=$R/testcan_old; PY=$HOME/robotarm-vla/venv/bin/python; export EGL_PLATFORM=surfaceless
bash $R/dev32/servers.sh $R/old_code/arm-server 6 8980 & A=$!; bash $R/dev32/servers.sh $R/bin/arm-server-v32 6 8986 & B=$!; bash $R/dev32/servers.sh $R/bin/arm-server-rim 6 8992 & C=$!
trap 'kill $A $B $C 2>/dev/null' EXIT; sleep 4
$PY $R/dev32/setup.py pads=hard first=8986 n=6; $PY $R/dev32/setup.py pads=soft first=8992 n=6
cd $R/can_code; J=()
for b in "asis 8980" "hard 8986" "rim 8992"; do set -- $b; for k in 0 1 2 3 4 5; do nice $PY VlaRunner/hierarchy_study.py run --out $D/$1 --url ws://127.0.0.1:$(($2+k))/ws --conditions old --code $R/old_code/VlaRunner --worker $k --workers 6 > $D/$1/old.$k.log 2>&1 & J+=($!); done; done
wait "${J[@]}"; for b in asis hard rim; do echo "$(date +%T) $b: $(cat $D/$b/results/*.jsonl | wc -l) dòng, đạt $(cat $D/$b/results/*.jsonl | grep -c '"success": true'), lỗi bàn thử $(cat $D/$b/old.*.log | grep -c '^RIG')"; done | tee $D/done.log
