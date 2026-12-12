#!/bin/bash
# batch 3B preview: 5 frames at 400 px / 8 samples into raw10q, then the joint audit. usage: ./prev10.sh move [times]
cd "$(dirname "$0")"
PY=../../d/work/venv/bin/python
mkdir -p raw10q
m=$1; T=${2:-0,0.25,0.5,0.75,1}
rm -f $m.pdone
RAW=raw10q nice -n 5 $PY render_v8.py $m $T 400 8 light a > log_p10_$m.txt 2>&1
RAW=raw10q nice -n 5 $PY render_v8.py $m 0,0.0833,0.1667,0.25,0.3333,0.4167,0.5,0.5833,0.6667,0.75,0.8333,0.9167,1 400 8 light j > log_j10_$m.txt 2>&1
python3 jj.py $m > jj10_$m.txt 2>&1
echo done > $m.pdone
