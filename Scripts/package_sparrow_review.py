"""Package UE-rendered frames as labeled animated review sheets (requires Pillow)."""
import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parents[1] / 'Saved/RogueReview/Final'
report = json.loads((root / 'render.json').read_text(encoding='utf8'))
font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 16)
small = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 13)
groups = {
    '01_primary': ['Primary_Fire_Slow', 'Primary_Fire_Med', 'Primary_Fire_Fast'],
    '02_movement': ['Jog_Fwd_Start', 'Jog_Fwd', 'Jog_Fwd_Stop', 'Jog_Bwd',
                    'Jog_Left', 'Jog_Right', 'Sprint_Fwd', 'Sprint_Bwd', 'idle',
                    'Turn_Left_90', 'Turn_Right_90', 'Jog_Fwd_Pivot180'],
    '03_bow_skills': ['RMB_Drawback', 'RMB_Loop', 'RMB_Fire', 'Q_Ability', 'Cast', 'Bound'],
    '04_r_skills': ['R_Ability_Slow_Fire', 'R_Ability_Med_Fire', 'R_Ability_Fast_Fire'],
}
rows = {row['name']: row for row in report['clips'] if row['status'] == 'rendered'}
outputs = []
for group, names in groups.items():
    if any(name not in rows for name in names):
        continue
    sources = {}
    for name in names:
        paths = sorted((root / 'frames' / name).glob('*.png'))
        assert len(paths) == rows[name]['frames'], (name, len(paths))
        sources[name] = [Image.open(path).convert('RGB').resize((320, 320)) for path in paths]
        # Identical captures indicate failed pose refresh; never deliver as an animation.
        if rows[name]['seconds'] > .2 and name != 'RMB_Loop':
            assert len({image.tobytes() for image in sources[name]}) > 1, name
    contact = Image.new('RGB', (1280, len(names) * 354), '#151c27')
    contact_draw = ImageDraw.Draw(contact)
    for row_index, name in enumerate(names):
        images = sources[name]
        for column, fraction in enumerate((0., .25, .5, .75)):
            contact.paste(images[min(int(len(images)*fraction), len(images)-1)], (column*320, row_index*354))
        contact_draw.text((10, row_index*354+325), name+' / preview 0%, 25%, 50%, 75%', font=font, fill='white')
    contact.save(root / (group + '_contact.jpg'), quality=90)
    width, height = 960, math.ceil(len(names) / 3) * 364 + 36
    count = max(len(images) for images in sources.values()) + 14
    frames = []
    for frame in range(count):
        canvas = Image.new('RGB', (width, height), '#151c27')
        draw = ImageDraw.Draw(canvas)
        draw.text((12, 9), 'SPARROW / 1x source speed / shorter clips hold until the group restarts', font=font, fill='#d8e7f6')
        for index, name in enumerate(names):
            x, y = (index % 3) * 320, 36 + (index // 3) * 364
            images = sources[name]
            canvas.paste(images[min(frame, len(images)-1)], (x, y))
            draw.text((x+10, y+321), name, font=font, fill='white')
            label = f"{rows[name]['seconds']:.3f}s | no gameplay or FX"
            if name == 'idle':
                label = '3s excerpt of 10s idle | no gameplay'
            elif name == 'Bound':
                label = 'Single-frame pose | NOT a movement skill'
            draw.text((x+10, y+343), label, font=small, fill='#a5b9cd')
        frames.append(canvas)
    # Shared palette avoids color flicker between GIF frames.
    palette = frames[len(frames)//2].quantize(colors=192)
    indexed = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in frames]
    output = root / (group + '.gif')
    indexed[0].save(output, save_all=True, append_images=indexed[1:], duration=50, loop=0, disposal=2)
    frames[len(frames)//3].save(root / (group + '_poster.jpg'), quality=90)
    outputs.append({'path': str(output), 'clips': names, 'frames': count, 'duration': count / 20})
    print(group, 'created', flush=True)
(root / 'media.json').write_text(json.dumps(outputs, indent=2), encoding='utf8')
