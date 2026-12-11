from PIL import Image
mv=['split_squat','tibialis_raise','downward_dog','side_plank']
for d in ('d1','d2'):
    s=Image.new('RGB',(2400,1800))
    for i,m in enumerate(mv):
        for k,c in enumerate(('dark','light','flood')): s.paste(Image.open(f'{m}-{d}-{c}.png'),(i*600,k*600))
    s.save(f'work/sheet-{d}.png')
