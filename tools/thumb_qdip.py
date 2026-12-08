"""Thumbnails and figures for the quantum deep image prior paper, taken from the extended version, files/quantum-fourier-dip-extended.pdf.

usage: python3 tools/thumb_qdip.py
Figures: Fig. 1 and three more (the still thumbnail is tools/thumb_qdip_circuit.py). Hover GIF: the four photos of Fig. 5, each as noisy,
standard recipe (best step) and hardware code (best step), with the PSNR printed in the paper.
"""
import io
import os

import fitz
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
FONT = '/System/Library/Fonts/Supplemental/Verdana.ttf'
DOC = fitz.open(os.path.join(ROOT, 'files', 'quantum-fourier-dip-extended.pdf'))
GW, GH = 660, 330
PSNR = [(20.8, 27.7, 27.3), (20.9, 29.9, 29.5), (20.3, 28.8, 28.3), (20.4, 32.2, 31.9)]  # Fig. 5, by row
COLS = [(1, 'Noisy'), (2, 'Standard'), (3, 'Hardware code')]


def out(*p):
    return os.path.join(ROOT, 'img', *p)


def crop(page, rect, dpi=420):
    pix = DOC[page - 1].get_pixmap(dpi=dpi, clip=fitz.Rect(*rect))
    return Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB')


def canvas(im, w=1200, h=600, m=20):
    s = min((w - 2 * m) / im.width, (h - 2 * m) / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    o = Image.new('RGB', (w, h), 'white')
    o.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    return o


def snap_white(p):
    pal = p.getpalette()
    for i in range(0, len(pal), 3):
        if min(pal[i:i + 3]) >= 244:
            pal[i:i + 3] = [255, 255, 255]
    p.putpalette(pal)
    return p


def gif():
    cells = sorted(DOC[23].get_image_info(xrefs=True), key=lambda k: (round(k['bbox'][1]), k['bbox'][0]))
    assert len(cells) == 24
    side, gap = 204, 10
    x0, y0 = (GW - 3 * side - 2 * gap) // 2, 58
    head, small = ImageFont.truetype(FONT, 20), ImageFont.truetype(FONT, 20)
    frames = []
    for row, values in enumerate(PSNR):
        im = Image.new('RGB', (GW, GH), 'white')
        d = ImageDraw.Draw(im)
        for j, ((col, label), db) in enumerate(zip(COLS, values)):
            x = x0 + j * (side + gap)
            raw = DOC.extract_image(cells[row * 6 + col]['xref'])['image']
            im.paste(Image.open(io.BytesIO(raw)).convert('RGB').resize((side, side), Image.LANCZOS), (x, y0))
            d.text((x + side / 2, y0 - 10), label, font=head, fill='#1c1c1c', anchor='ms')
            d.text((x + side / 2, y0 + side + 30), f'{db:.1f} dB', font=small, fill='#555555', anchor='ms')
        frames.append(snap_white(im.quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG)))
    path = out('thumbs', 'qdip-denoise.gif')
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=1500, loop=0, optimize=False, disposal=1)
    print(path, os.path.getsize(path) // 1024, 'KB', Image.open(path).n_frames, 'frames')


def main():
    os.makedirs(out('qdip'), exist_ok=True)
    fig1 = crop(5, (134, 115, 482, 293))
    # the still thumbnail is drawn by tools/thumb_qdip_circuit.py
    for im, p in [(fig1, ('qdip', 'circuit.webp')),
                  (crop(12, (148, 475, 472, 586)), ('qdip', 'psnr.webp')),
                  (crop(17, (147, 114, 464, 207)), ('qdip', 'hardware-code.webp')),
                  (crop(24, (136, 285, 480, 556)), ('qdip', 'denoising.webp'))]:
        im.save(out(*p), quality=90, method=6)
        print(out(*p), im.size)
    gif()


if __name__ == '__main__':
    main()
