#!/bin/bash
cd "$(dirname "$0")"
PY=../../d/work/venv/bin/python
mkdir -p rawhbs
RAW=rawhbs $PY render_v8.py happy_baby 0.243590,0.743590 960 16 light a > log_hbd.txt 2>&1
RAW=raw8q $PY render_v8.py happy_baby 0,0.25,0.5,0.75 400 8 light j > log_j_happy_baby.txt 2>&1
echo done > hbd.done
