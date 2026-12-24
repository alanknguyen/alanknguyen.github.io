"""Images for the Wait or Switch (RETR) entry.

usage: python3 tools/thumb_retr.py PAPER.pdf VIDEO.mp4   (the accepted, 17-page version)
  img/retr/results.webp        Figures 2 and 4 of the paper combined, 2400 x 1200
  img/retr/slowdown.webp       Figure 3, 2000 wide
  img/thumbs/retr-results.webp the same at 1200 x 600, the still thumbnail
  img/thumbs/retr-run.webp     the side-by-side run as an animated 2:1 thumbnail, played on hover
Needs pdftoppm, ffmpeg and Pillow.
"""
import glob, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
pdf, video = sys.argv[1:3]
tmp = tempfile.mkdtemp()


def page(n, box):
    """crop a page at 600 dpi; the box is in an 850 x 1100 page frame"""
    subprocess.run(['pdftoppm', '-r', '600', '-f', str(n), '-l', str(n), '-singlefile', '-png', pdf, f'{tmp}/p{n}'], check=True)
    im = Image.open(f'{tmp}/p{n}.png').convert('RGB')
    k = im.width / 850
    return im.crop([round(v * k) for v in box])


def scale(im, s):
    return im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)


# ---- still: Figure 2's two worlds stacked on the left, Figure 4 (two episodes) on the right
robot, letter = page(4, (76, 402, 250, 548)), page(4, (270, 402, 402, 548))
episodes = page(6, (444, 340, 778, 531))
out = Image.new('RGB', (2400, 1200), 'white')
x = 30
for i, w in enumerate((robot, letter)):
    w = scale(w, 580 / w.height)
    out.paste(w, (x + (691 - w.width) // 2, 10 + i * 595))
e = scale(episodes, 1600 / episodes.width)
out.paste(e, (770, (1200 - e.height) // 2))
out.save(f'{ROOT}/img/retr/results.webp', quality=88, method=6)
out.resize((1200, 600), Image.LANCZOS).save(f'{ROOT}/img/thumbs/retr-results.webp', quality=90, method=6)

# ---- Figure 3 (slowdown in each outage scenario), for the Figures panel
slow = page(6, (76, 74, 778, 234))
scale(slow, 2000 / slow.width).save(f'{ROOT}/img/retr/slowdown.webp', quality=88, method=6)

# ---- moving: the two rooms at 3x speed, with readable names above them
subprocess.run(['ffmpeg', '-v', 'error', '-i', video, '-vf', 'setpts=PTS/3,fps=12,crop=968:412:0:72,scale=560:-2', f'{tmp}/f%04d.png'], check=True)
font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 19)
frames = []
for f in sorted(glob.glob(f'{tmp}/f*.png')):
    im = Image.open(f).convert('RGB')
    c = Image.new('RGB', (560, 280), 'black')
    c.paste(im, (0, 280 - im.height))
    d = ImageDraw.Draw(c)
    for t, cx, col in (('Timeout with fallback', 140, '#ff9a6b'), ('RETR', 421, '#7db2ff')):
        d.text((cx, 19), t, font=font, fill=col, anchor='mm')
    frames.append(c)
frames[0].save(f'{ROOT}/img/thumbs/retr-run.webp', save_all=True, append_images=frames[1:], loop=0, quality=70, method=6,
               duration=[83] * (len(frames) - 1) + [1500])
print(len(frames), 'frames')
