#!/bin/bash
cd "$(dirname "$0")"
PY=../../d/work/venv/bin/python
export KAI=kai_v5
REFCHAR=kai_v5 REFTAG=k $PY render_v5k.py tibialis_raise 1 800 64 light r > log_v5rk.txt 2>&1
$PY render_v5k.py tibialis_raise 0,0.1667,0.3333,0.5,0.6667,0.8333,1 800 64 light,dark f > log_v5_tibialis_raise.txt 2>&1
until [ -f v5.done ]; do sleep 15; done
mkdir -p _obsolete/raw5_oldkai; mv raw5/side_plank-* _obsolete/raw5_oldkai/
$PY render_v5k.py side_plank 0,0.1667,0.3333,0.5,0.6667,0.8333,1 800 64 light,dark f > log_v5_side_plank.txt 2>&1
$PY render_v5k.py side_plank 1 400 40 light h > log_v5h_side_plank.txt 2>&1
echo done > v5k.done
