"""Typeset title card: pixel-rendered Inter Display Black where 'simulation' is a CRANE
wireframe and 'reality.' is lit and blooming; Lora italic subline; Japanese caption.
Light and dark variants for <picture>."""
import fonts
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont, TTCollection
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

from engine import Layer, svg_doc
from paint import hexa, ramp, flat, png_uri

W, H = 440, 84

THEMES = {
    'dark': dict(ink='#efe8de', shadow='#05060c', wire='#6ef6ff', wire_fill='#2a7f96',
                 real=['#fff3d2', '#ffc98a', '#ff9a6e', '#e86a86'], sub='#b4bccb', jp='#7d8597', bloom=0.7),
    'light': dict(ink='#1d2230', shadow='#c9cfdb', wire='#0f8fb0', wire_fill='#9fd8e6',
                  real=['#ff9f45', '#f47a4e', '#e0566a', '#b8407a'], sub='#4f5768', jp='#8a92a3', bloom=0.25),
}

# Alternative ramps for "reality." (dark theme, light theme). 'classic' is THEMES as-is; the
# phase palettes take their colours from the hero sky of the same time of day.
REAL = {
    'classic': (None, None),
    'sakura': (['#fff4dc', '#ffcfb4', '#ff9ec0', '#e870a8'], ['#f6a07a', '#f2889e', '#e679a8', '#cf6ca2']),
    'gold': (['#fff7c8', '#ffd27a', '#ffa858', '#ff7a4a'], ['#e8a020', '#e88a2a', '#e06a2a', '#c04a2a']),
    'dawn': (['#ffe6b8', '#ffc8a0', '#eea0a8', '#b880b8'], ['#e88a5a', '#d8707a', '#b45e8e', '#7e4e98']),
    'day': (['#fffbe0', '#ffe08a', '#ffbe5a', '#f0943a'], ['#e8a018', '#e48a1e', '#d8701e', '#b85418']),
    'dusk': (['#ffd07a', '#f6874e', '#e05a62', '#a8407a'], ['#f07a2a', '#e05040', '#c03a5a', '#7e2a6a']),
    'night': (['#f4f6ff', '#cdd6ff', '#a4b0f4', '#8a86e0'], ['#5a6ad8', '#4a58c8', '#4a44b0', '#3a3090']),
}


PALETTE = 'sakura'  # chosen in the preview; see REAL for the alternatives


def text_mask(segments, size, tracking=0.6):
    font = ImageFont.truetype(fonts.BLACK(), size)
    total = sum(font.getlength(s) for s, _ in segments) + tracking * sum(len(s) for s, _ in segments)
    masks = []
    x = (W - total) / 2
    for s, kind in segments:
        im = Image.new('L', (W, H), 0)
        d = ImageDraw.Draw(im)
        d.fontmode = '1'
        cx = x
        for ch in s:
            d.text((round(cx), 4), ch, fill=255, font=font)
            cx += font.getlength(ch) + tracking
        masks.append((np.array(im) > 0, kind))
        x = cx
    return masks


def vector_text(path, text, size, cx, baseline, color, tracking=0.0, font_index=None, align='center', x0=None):
    f = TTCollection(path).fonts[font_index] if font_index is not None else TTFont(path)
    gs = f.getGlyphSet()
    cmap = f.getBestCmap()
    upem = f['head'].unitsPerEm
    sc = size / upem
    adv = [f['hmtx'][cmap[ord(c)]][0] * sc + tracking for c in text]
    width = sum(adv) - tracking
    x = cx - width / 2 if align == 'center' else (x0 if align == 'left' else x0 - width)
    parts = []
    for c, a in zip(text, adv):
        pen = SVGPathPen(gs)
        g = cmap.get(ord(c), cmap[ord(' ')])
        gs[g].draw(TransformPen(pen, (sc, 0, 0, -sc, x, baseline)))
        d = pen.getCommands()
        if d:
            parts.append(d)
        x += a
    return '<path fill="%s" shape-rendering="geometricPrecision" d="%s"/>' % (color, ''.join(parts))


def render(theme, palette='classic'):
    T = dict(THEMES[theme])
    ramp_ = REAL[palette][0 if theme == 'dark' else 1]
    if ramp_:
        T['real'] = ramp_
    segs = text_mask([('I bring ', 'ink'), ('simulation', 'wire'), (' to ', 'ink'), ('reality.', 'real')], 28)
    yy, xx = np.mgrid[0:H, 0:W]
    lay = Layer()
    glow = np.zeros((H, W))
    gcol = np.zeros((H, W, 3))
    all_m = np.zeros((H, W), bool)
    for m, _ in segs:
        all_m |= m
    ys = np.nonzero(all_m)[0]
    top, bot = ys.min(), ys.max()
    for m, kind in segs:
        if kind == 'ink':
            for y, x in zip(*np.nonzero(m)):
                if not all_m[min(H - 1, y + 1), min(W - 1, x + 1)]:
                    lay.set(x + 1, y + 1, T['shadow'])
            for y, x in zip(*np.nonzero(m)):
                lay.set(x, y, T['ink'])
        elif kind == 'wire':
            er = m.copy()
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                er &= np.roll(np.roll(m, dy, 0), dx, 1)
            edge = m & ~er
            for y, x in zip(*np.nonzero(er)):
                if (x + y) % 3 == 0:
                    lay.set(x, y, T['wire_fill'])
            for y, x in zip(*np.nonzero(edge)):
                lay.set(x, y, T['wire'])
            glow[edge] = 0.5
            gcol[edge] = hexa(T['wire'])
        else:
            t = (yy - top) / max(1, bot - top)
            col = ramp(T['real'], flat(t, 5))
            up = np.roll(m, 1, 0)
            for y, x in zip(*np.nonzero(m)):
                if not all_m[min(H - 1, y + 1), min(W - 1, x + 1)]:
                    lay.set(x + 1, y + 1, T['shadow'])
            for y, x in zip(*np.nonzero(m)):
                c = col[y, x]
                if not up[y, x]:
                    c = c * 0.5 + 255 * 0.5
                lay.set(x, y, '#%02x%02x%02x' % tuple(int(v) for v in np.clip(c, 0, 255)))
            glow[m] = 1.0
            gcol[m] = col[m]
    # a single CRANE-style bracket marking the word that becomes real
    bloom = ''
    if glow.any():
        src = png_uri(gcol, alpha=glow)
        bloom = ('<image width="%d" height="%d" href="%s" filter="url(#tb)" style="mix-blend-mode:%s" opacity="%g"/>'
                 % (W, H, src, 'screen' if theme == 'dark' else 'multiply', T['bloom']))
    sub = vector_text(fonts.ITALIC(), "Built in worlds that don’t exist, for the one that does.", 11.5, W / 2, 56,
                      T['sub'], tracking=0.15)
    jp = vector_text(fonts.CJK(), 'シミュレーションを、現実に。', 7, W / 2, 75, T['jp'], tracking=1.8, font_index=0)
    defs = '<filter id="tb" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="2.2"/></filter>'
    body = bloom + lay.svg() + sub + jp
    return svg_doc(W, H, body, defs=defs,
                   title="I bring simulation to reality. Built in worlds that don't exist, for the one that does.")


def main():
    for th in THEMES:
        svg = render(th, PALETTE)
        open('../assets/title-%s.svg' % th, 'w').write(svg)


if __name__ == '__main__':
    main()
