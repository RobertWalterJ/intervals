#!/bin/bash
cd "$(dirname "$0")"
while [ ! -f a8_happy_baby.done ]; do sleep 20; done
mkdir -p _obsolete/raw8a_rocker1 && mv raw8a/ankle_rocker-* _obsolete/raw8a_rocker1/ && mv a8_ankle_rocker.done _obsolete/
./run_a8.sh ankle_rocker
echo done > fix8.done
