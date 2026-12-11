#!/bin/bash
cd "$(dirname "$0")"
PY=../../d/work/venv/bin/python
export KAI=kai_v6 RAW=raw6a
mkdir -p raw6a
T13=0,0.0833,0.1667,0.25,0.3333,0.4167,0.5,0.5833,0.6667,0.75,0.8333,0.9167,1
while [ ! -f v6.done ]; do sleep 10; done
for m in split_squat pigeon downward_dog tibialis_raise side_plank; do
  $PY render_v6.py $m $T13 1280 32 light a > log_app_${m}.txt 2>&1
done
echo done > app.done
