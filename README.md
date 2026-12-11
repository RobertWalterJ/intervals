# Intervals move animations: render pipeline

This branch holds the scripts and character files that render the move demonstration clips in `moves/` on `main`.
It shares no history with the app, and nothing here is built or deployed.

Start with `work/HANDOFF.md`: commands, visual standards, joint limits, current state and the queue.

## Setup on a new machine

1. Python 3.11 (bpy 5.0 needs exactly 3.11).
2. Make a virtual environment and install `requirements.txt` (bpy, numpy, pillow).
3. The scripts expect that Python at `d-work/../../d/work/venv/bin/python` (the path used in the cloud). On another
   machine, point the `PY=` line in the `run_*.sh` scripts at your venv's python (on Windows: `venv\Scripts\python.exe`),
   or run the `render_v8.py` commands from HANDOFF.md directly.
4. NVIDIA GPU: set `CYCLES_DEVICE=OPTIX` (RTX cards) or `CYCLES_DEVICE=CUDA` before rendering. Unset, Cycles uses the CPU.
5. Run everything from `work/`. Raw frames go into `raw*` folders there and finished clips into `../app/`;
   neither is kept in git.

## Character files

`work/*.blend` are the two figures (Ana and Kai) built with the MPFB2 add-on, with their rigs and muscle masks.
Bare variants have no hair or clothing.
