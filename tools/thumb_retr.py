"""Images for the Wait or Switch (RETR) entry.

usage: python3 tools/thumb_retr.py PAPER.pdf VIDEO.mp4   (the accepted, 17-page version)
  img/retr/method-worlds.webp  Figures 1 and 2 side by side
  img/retr/slowdown.webp       Figure 3
  img/retr/episodes-all.webp   Figure 6
  img/thumbs/retr-run.webp     the side-by-side run as an animated 2:1 thumbnail, played on hover
The still thumbnail, img/thumbs/retr-results.webp, is a figure supplied by the authors, not built here.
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


# ---- Figures panel: Figures 1 + 2 side by side, Figure 3, Figure 6
flow, worlds = page(2, (450, 362, 775, 628)), page(4, (76, 402, 404, 548))
H = 760
flow, worlds = scale(flow, H / flow.height), scale(worlds, (H - 120) / worlds.height)
both = Image.new('RGB', (flow.width + 80 + worlds.width, H), 'white')
both.paste(flow, (0, 0)); both.paste(worlds, (flow.width + 80, (H - worlds.height) // 2))
scale(both, 2400 / both.width).save(f'{ROOT}/img/retr/method-worlds.webp', quality=88, method=6)
slow = page(6, (76, 74, 778, 234))
scale(slow, 2000 / slow.width).save(f'{ROOT}/img/retr/slowdown.webp', quality=88, method=6)
ep6 = page(12, (80, 345, 775, 572))
scale(ep6, 2400 / ep6.width).save(f'{ROOT}/img/retr/episodes-all.webp', quality=88, method=6)

# ---- moving: the two rooms at 3x speed, with readable names above them
# VIDEO is r_ok_turns_early.mp4 (968 x 544): timeout with fallback on the left, RETR on the right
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
