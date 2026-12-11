#!/bin/bash
cd "$(dirname "$0")"
while [ ! -f a7_cat_cow.done ]; do sleep 20; done
mkdir -p _obsolete/raw7a_calf1 && mv raw7a/sl_calf_raise-* _obsolete/raw7a_calf1/ && mv a7_sl_calf_raise.done _obsolete/
./run_a7.sh sl_calf_raise
./run_c7.sh sl_calf_raise
../../d/work/venv/bin/python treat_b1.py sl_calf_raise > log_b1_calf2.txt 2>&1
echo done > calf2.done
