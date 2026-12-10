"""'On repeat' panel: the most-played track of the past four weeks (pixelated cover, slow equaliser) and the top
artists, from stats.fm via fetch.py -> ../data/music.json + cover.jpg. Light + dark, for <picture>."""
import base64, io, json, os
import fonts
from engine import Layer, svg_doc, draw_text, mix as hmix, bayer
from paint import pixel_text

W, H = 440, 64
C = 46                                  # cover size in pixels, drawn at (9, 9)
R = 5                                   # corner radius, in pixels
FAINT = {'dark': '#5d6779', 'light': '#9aa3ae'}


def palette(theme):
    """The cards' live colours (schemes.apply_live sets cards.THEMES and field.STOPS), so this reads as one more card."""
    import schemes, cards, field
    schemes.apply_live()
    T = dict(cards.THEMES[theme])
    T['faint'] = FAINT[theme]
    deep = lambda c: hmix(c, T['ink'], T['deepen'])
    T['grad'] = lambda x, y: field.stepped(x / W, x, y)        # dithered tide gradient, left to right
    T['at'] = lambda x: deep(field.flat(x / W))                 # flat accent at x, for marks and labels
    T['deep'] = deep
    return T


def inside(x, y):
    """Pixel-stepped rounded rectangle."""
    import math
    for cx, cy in ((R, R), (W - 1 - R, R), (R, H - 1 - R), (W - 1 - R, H - 1 - R)):
        if (x < R and cx == R or x > W - 1 - R and cx == W - 1 - R) and (y < R and cy == R or y > H - 1 - R and cy == H - 1 - R):
            return math.hypot(x - cx, y - cy) <= R + .35
    return 0 <= x < W and 0 <= y < H


def cover_png(path, bg):
    """Downsample the cover to C x C, ordered-dither it to a small palette, and lean it a touch toward the card."""
    from PIL import Image
    im = Image.open(path).convert('RGB').resize((C, C), Image.BOX)
    b = tuple(int(bg[i:i + 2], 16) for i in (1, 3, 5))
    px = im.load()
    for y in range(C):
        for x in range(C):
            r, g, bb = px[x, y]
            d = (bayer(x, y) - .5) * 20          # +-10 levels of ordered noise before posterising
            q = lambda v, k: max(0, min(255, int(round(((v * .88 + k * .12) + d) / 32) * 32)))
            px[x, y] = (q(r, b[0]), q(g, b[1]), q(bb, b[2]))
    buf = io.BytesIO()
    im.save(buf, 'PNG', optimize=True)
    return base64.b64encode(buf.getvalue()).decode()


def fit(s, size, maxw, font=None):
    from PIL import ImageFont
    f = ImageFont.truetype(font or fonts.SEMI(), size)
    if f.getlength(s) + .3 * len(s) <= maxw:
        return s
    while s and f.getlength(s + '…') + .3 * (len(s) + 1) > maxw:
        s = s[:-1]
    return s.rstrip() + '…'


def render(theme, m, cover):
    T = palette(theme)
    BG, EDGE, k = T['bg'], T['edge'], T['wash']
    L = Layer()
    for y in range(H):
        for x in range(W):
            if not inside(x, y) or (9 <= x < 9 + C and 9 <= y < 9 + C):
                continue
            if not all(inside(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                c = EDGE
            elif y < 30:                                         # the cards' soft wash along the top
                c = hmix(BG, T['grad'](x, y), k * (0.10 * (1 - y / 30) ** 1.5 + 0.02))
            else:
                c = BG
            L.set(x, y, c)
    for x in range(R, W - R):                                    # the cards' gradient highlight under the top edge
        L.set(x, 1, hmix(EDGE, T['deep'](T['grad'](x, 1)), .5))
    for i in range(-1, C + 1):                                   # cover frame
        for (x, y) in ((9 + i, 8), (9 + i, 9 + C), (8, 9 + i), (9 + C, 9 + i)):
            L.set(x, y, EDGE)

    # middle: the track
    x0, x1 = 9 + C + 10, 292
    draw_text(L, x0, 10, 'ON REPEAT', T['at'](x0), font='3', spacing=1)
    pixel_text(L, fit(m['track'], 10, x1 - x0 - 6), fonts.SEMI(), 10, x0, 18, T['ink'], tracking=0.3)
    pixel_text(L, fit('%s · %d plays' % (m['artist'], m['plays']), 8, x1 - x0 - 6, fonts.SMALL()), fonts.SMALL(), 8,
               x0, 31, T['dim'], tracking=0.2)
    for x in range(x0, x1 - 4, 2):
        L.set(x, 43, EDGE)
    draw_text(L, x0, 48, 'PAST 4 WEEKS', T['faint'], font='3', spacing=1)
    stats = '%s hours · %s streams' % (format(m.get('hours', 0), ','), format(m.get('streams', 0), ','))
    pixel_text(L, stats, fonts.SMALL(), 8, x0 + 54, 46, T['dim'], tracking=0.2)

    # right: who's been on lately
    for y in range(9, 9 + C, 2):
        L.set(x1 + 2, y, EDGE)
    x2 = x1 + 13
    draw_text(L, x2, 10, 'LATELY', T['at'](x2), font='3', spacing=1)
    for i, a in enumerate(m['artists'][:3]):
        draw_text(L, x2, 21 + i * 12, str(i + 1), T['faint'], font='3', spacing=1)
        pixel_text(L, fit(a, 8, W - x2 - 18, fonts.SMALL()), fonts.SMALL(), 8, x2 + 8, 18 + i * 12, T['dim'], tracking=0.2)

    # a seven-bar equaliser beside the label, stepping like the portfolio's, in the gradient at its spot
    eq, css = '', ''
    ex = x0 + 44
    for i, (lo, hi, dur) in enumerate(((1, 5, 1.3), (2, 6, 1.7), (1, 4, 1.1), (3, 6, 1.9), (1, 5, 1.4), (2, 4, 1.2),
                                       (1, 3, 1.6))):
        bar = Layer()
        for y in range(6):
            bar.set(ex + i * 2, 10 + y, T['at'](ex + i * 2))
        eq += bar.svg('class="b%d"' % i)
        css += ('@keyframes q%d{0%%,100%%{transform:scaleY(%.2f)}50%%{transform:scaleY(%.2f)}}'
                '.b%d{transform-box:fill-box;transform-origin:bottom;animation:q%d %.1fs steps(4) infinite %.1fs}'
                % (i, lo / 6, hi / 6, i, i, dur, -i * .37))
    css += '@media (prefers-reduced-motion:reduce){[class^=b]{animation:none}}'
    img = ('<image x="9" y="9" width="%d" height="%d" style="image-rendering:pixelated" '
           'href="data:image/png;base64,%s"/>' % (C, C, cover)) if cover else ''
    title = 'On repeat: %s by %s. Lately: %s. %s in the past four weeks.' % (
        m['track'], m['artist'], ', '.join(m['artists'][:3]), stats)
    return svg_doc(W, H, img + L.svg() + eq, style=css, title=title)


def main():
    m = json.load(open('../data/music.json'))
    for th in ('dark', 'light'):
        cov = cover_png('../data/cover.jpg', palette(th)['bg']) if os.path.exists('../data/cover.jpg') else ''
        open('../assets/music-%s.svg' % th, 'w').write(render(th, m, cov))


if __name__ == '__main__':
    main()
