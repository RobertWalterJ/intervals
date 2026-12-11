#!/bin/bash
cd "$(dirname "$0")"
PY=../../d/work/venv/bin/python
while [ ! -f hb3.done ] || [ ! -f d_bug.done ]; do sleep 30; done
REDO=1 $PY treat_fade.py happy_baby dead_bug > log_fade_tail.txt 2>&1
$PY contact_d.py >> log_fade_tail.txt 2>&1
echo done > tail.done
