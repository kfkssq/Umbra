"""Package UE-rendered frames into review GIFs without changing flame pixels."""
import json, sys
from pathlib import Path
project = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project / 'Saved/BannerPython'))
from PIL import Image, ImageDraw
out = project / 'Saved/FreeFireReview'
report = json.loads((out / 'capture.json').read_text())
assert report['result'] == 'passed', report
labels = ['1 - Small', '2 - Mid', '3 - Large', '4 - Torch']
stills = []
for i, entry in enumerate(report['systems']):
    frames = []
    times = [f['time'] for f in entry['frames']]
    durations = [max(20, round((b-a)*1000)) for a,b in zip(times,times[1:])]
    durations.append(durations[-1])
    for f in entry['frames']:
        im = Image.open(f['file']).convert('RGB')
        assert im.size == (960,540)
        canvas = Image.new('RGB', (960,580), '#10151c')
        canvas.paste(im,(0,40))
        ImageDraw.Draw(canvas).text((16,10), labels[i]+' | UE 5.8 PIE | original scale / fixed camera', fill='white',font_size=20)
        frames.append(canvas)
    frames[0].save(out / ('%d-%s.gif' % (i+1,labels[i].split()[-1])), save_all=True,
                   append_images=frames[1:], duration=durations, loop=0, optimize=False)
    stills.append(frames[len(frames)//2])
grid = Image.new('RGB',(1920,1160))
for i, im in enumerate(stills):
    grid.paste(im,((i%2)*960,(i//2)*580))
grid.save(out/'Comparison.png')
print('Packaged 4 GIFs and Comparison.png; capture timestamps preserved')
