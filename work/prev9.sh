#!/bin/bash
# batch 3A preview: 5 frames at 400 px / 8 samples into raw9q, then the joint audit
cd "$(dirname "$0")"
PY=../../d/work/venv/bin/python
mkdir -p raw9q
for m in "$@"; do
  rm -f $m.pdone
  RAW=raw9q $PY render_v8.py $m 0,0.25,0.5,0.75,1 400 8 light a > log_p9_$m.txt 2>&1
  RAW=raw9q $PY render_v8.py $m 0,0.25,0.5,0.75,1 400 8 light j > log_j9_$m.txt 2>&1
  python3 jj.py $m > jj9_$m.txt 2>&1
  echo done > $m.pdone
done
