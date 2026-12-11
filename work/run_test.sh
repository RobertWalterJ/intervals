#!/bin/bash
cd "$(dirname "$0")"
PY=../../d/work/venv/bin/python
T13=0,0.0833,0.1667,0.25,0.3333,0.4167,0.5,0.5833,0.6667,0.75,0.8333,0.9167,1
SKIP=1 RAW=rawtB nice -n 5 $PY render_v8.py cat_cow $T13 960 16 light a > log_tB.txt 2>&1
SKIP=1 RAW=rawtC nice -n 5 $PY render_v8.py cat_cow $T13 1280 16 light a > log_tC.txt 2>&1
echo done > test.done
