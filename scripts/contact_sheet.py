"""Planche contact des 8 graphiques pour contrôle visuel."""
from PIL import Image
import os

SRC = '/home/z/my-project/download/graphiques'
files = sorted(f for f in os.listdir(SRC) if f.endswith('.png'))
W = 880
thumbs = []
for f in files:
    im = Image.open(os.path.join(SRC, f))
    ratio = W / im.width
    im = im.resize((W, int(im.height * ratio)), Image.LANCZOS)
    thumbs.append((f, im))

cols, pad = 2, 16
rows = (len(thumbs) + cols - 1) // cols
row_h = [max(t[1].height for t in thumbs[r * cols:(r + 1) * cols]) for r in range(rows)]
canvas = Image.new('RGB', (cols * W + (cols + 1) * pad, sum(row_h) + (rows + 1) * pad), '#DDDDDD')
y = pad
for r in range(rows):
    x = pad
    for f, im in thumbs[r * cols:(r + 1) * cols]:
        canvas.paste(im, (x, y))
        x += W + pad
    y += row_h[r] + pad
out = '/tmp/render/contact_sheet.jpg'
os.makedirs('/tmp/render', exist_ok=True)
canvas.save(out, quality=62)
print(out, canvas.size, os.path.getsize(out) // 1024, 'Ko')
