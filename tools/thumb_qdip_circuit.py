"""Thumbnail for the quantum deep image prior paper: our own drawing of the circuit in Fig. 1(a), in colors matched to the cavity QED thumbnail.

usage: python3 tools/thumb_qdip_circuit.py   (writes img/thumbs/qdip-circuit.webp, 1200 x 600 on white)
Same gates and wiring as the paper's figure: four qubits (two for x, two for y), the optional frame offsets R_Z(beta),
W(theta_0), then L layers of the encoding V(x, y) and W(theta_l), and a Z measurement on each qubit.
"""
import io
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
plt.rcParams.update({'font.family': 'DejaVu Sans', 'mathtext.fontset': 'dejavusans'})

INK = '#000000'
WIRE = '#374151'
MUTED = '#000000'   # was grey; the user asked for black labels
# (stroke, fill), taken from the inferno and viridis maps of the cavity QED thumbnail beside it
AMBER = ('#f08c00', '#ffefc2')   # trainable rotations R
TEAL = ('#1f9e89', '#d3f1ea')    # encoding R_Z(x)
MAGENTA = ('#c43c7a', '#fadbe8') # encoding R_Z(y)
INDIGO = ('#3b528b', '#dfe5f3')  # measurement Z
CZ = '#2d1160'                   # entangling gates
AMBER_TEXT = '#d46b08'           # labels in amber, dark enough to read

YS = [700, 525, 350, 175]       # the four wires, top to bottom
H = 96                          # gate height


def gate(ax, x, y, w, label, colors, dashed=False, size=23):
    stroke, fill = colors
    ax.add_patch(FancyBboxPatch((x - w / 2, y - H / 2), w, H, boxstyle='round,pad=0,rounding_size=12',
                                lw=3.4, ec=stroke, fc=fill, ls=(0, (4, 3)) if dashed else '-', zorder=3))
    ax.text(x, y, label, ha='center', va='center', fontsize=size, color=INK, zorder=4)


def cz(ax, x, a, b):
    ax.plot([x, x], [YS[a], YS[b]], color=CZ, lw=3.4, zorder=2, solid_capstyle='round')
    for i in (a, b):
        ax.add_patch(plt.Circle((x, YS[i]), 13, color=CZ, zorder=4))


def ring(ax, x0):
    """W(theta): the entangling ring 0-1, 1-2, 2-3, 3-0 on the wires after the rotations"""
    for k, (a, b) in enumerate([(0, 1), (1, 2), (2, 3), (0, 3)]):
        cz(ax, x0 + 53 * k, a, b)


def draw():
    fig = plt.figure(figsize=(20, 8.6), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(-20, 1980)
    ax.set_ylim(40, 900)
    ax.axis('off')

    # wires and their inputs
    for y, v in zip(YS, 'xxyy'):
        ax.plot([125, 1630], [y, y], color=WIRE, lw=2.6, zorder=1)
        ax.text(20, y, f'${v}$', ha='center', va='center', fontsize=28, color=TEAL[0] if v == 'x' else MAGENTA[0])
        ax.text(78, y, r'$|0\rangle$', ha='center', va='center', fontsize=26, color=INK)

    # frame offsets (hardware test only), then W(theta_0)
    for i, y in enumerate(YS):
        gate(ax, 242, y, 172, rf'$R_Z(\beta_{i})$', ('#9ca3af', '#ffffff'), dashed=True, size=21)
        gate(ax, 433, y, 112, '$R$', AMBER, size=26)
    ax.text(242, 842, 'frame offset\n(hardware test)', ha='center', va='center', fontsize=17, color=MUTED, linespacing=1.15)
    ring(ax, 540)
    ax.text(565, 852, r'$W(\theta_0)$', ha='center', va='center', fontsize=27, color=AMBER_TEXT)

    # the repeated layer: V(x, y), then W(theta_l), L times
    ax.add_patch(FancyBboxPatch((765, 100), 637, 700, boxstyle='round,pad=0,rounding_size=22',
                                lw=2.6, ec='#9ca3af', fc='#fafafa', ls=(0, (6, 4)), zorder=0))
    for i, y in enumerate(YS):
        gate(ax, 892, y, 182, r'$R_Z(x)$' if i < 2 else r'$R_Z(y)$', TEAL if i < 2 else MAGENTA, size=25)
        gate(ax, 1089, y, 112, '$R$', AMBER, size=26)
    ring(ax, 1196)
    ax.text(892, 852, r'$V(x,y)$', ha='center', va='center', fontsize=27, color=INK)
    ax.text(1221, 852, r'$W(\theta_\ell)$', ha='center', va='center', fontsize=27, color=AMBER_TEXT)
    ax.text(1402, 852, r'$\times L$', ha='center', va='center', fontsize=27, color=MUTED)

    # measure each qubit; the products of Z give 15 channels
    for y in YS:
        gate(ax, 1524, y, 94, '$Z$', INDIGO, size=26)
    ax.plot([1630, 1630], [YS[-1], YS[0]], color=WIRE, lw=2.6, zorder=1)
    ax.annotate('', xy=(1700, 437), xytext=(1642, 437),
                arrowprops=dict(arrowstyle='-|>', color=INDIGO[0], lw=3, mutation_scale=26))
    ax.text(1718, 462, '15 channels', ha='left', va='center', fontsize=26, color=INK)
    ax.text(1718, 408, r'$c_A(x,y)$', ha='left', va='center', fontsize=27, color=INK)

    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=100, facecolor='white')
    plt.close(fig)
    return Image.open(buf).convert('RGB')


def canvas(im, w=1200, h=600, m=24):
    s = min((w - 2 * m) / im.width, (h - 2 * m) / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    o = Image.new('RGB', (w, h), 'white')
    o.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    return o


if __name__ == '__main__':
    path = os.path.join(ROOT, 'img', 'thumbs', 'qdip-circuit.webp')
    canvas(draw()).save(path, quality=92, method=6)
    print(path)
