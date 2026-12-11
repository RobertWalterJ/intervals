#!/bin/bash
# render one pose per move and build a contact sheet of the raw passes
cd "$(dirname "$0")/.."
A=${1:-17}; B=${2:-13}; C=${3:-0}; D=${4:-0}
for mf in "split_squat $A" "tibialis_raise $B" "downward_dog $C" "side_plank $D"; do set -- $mf; work/venv/bin/python figure3d.py $1 $2 --samples 40 2>&1 | grep -E "Error|Traceback|rendered|error|line " ; done
work/venv/bin/python - $A $B $C $D <<'PY'
from PIL import Image
import sys
fs=['work/raw/%s_%s_W.png'%(m,i) for m,i in zip(('split_squat','tibialis_raise','downward_dog','side_plank'),sys.argv[1:])]
s=Image.new('RGB',(600*len(fs),1800))
for i,f in enumerate(fs):
    for k,(v,bg) in enumerate((('W',(17,17,17)),('G',(244,244,244)),('T',(90,90,90)))):
        im=Image.open(f.replace('_W.png','_%s.png'%v)).convert('RGBA'); b=Image.new('RGBA',im.size,bg+(255,)); b.alpha_composite(im); s.paste(b.convert('RGB'),(i*600,k*600))
s.save('work/test.png')
PY
