#!/bin/bash
cd "$(dirname "$0")"
PY=../../d/work/venv/bin/python
export BAZ=105 BEL=15
RAW=raw9hb2 $PY render_v8.py happy_baby 0.243590 960 16 light a > log_hbs5.txt 2>&1
RAW=raw8q $PY render_v8.py happy_baby 0.243590 400 8 light j > log_hbs5j.txt 2>&1
cp joints_happy_baby.json joints_happy_baby_s4.json
echo done > hbs5.done
