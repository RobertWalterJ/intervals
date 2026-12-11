#!/bin/bash
cd "$(dirname "$0")"
PY=../../d/work/venv/bin/python
export BAZ=108 BEL=15
RAW=raw9hb5 $PY render_v8.py happy_baby 0.243590 960 16 light a > log_hbs8.txt 2>&1
echo done > hbs8.done
