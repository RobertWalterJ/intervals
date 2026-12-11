#!/bin/bash
cd "$(dirname "$0")"
while [ ! -f a8_happy_baby.done ]; do sleep 20; done
pkill -CONT -f "render_v8.py dead_bug"
