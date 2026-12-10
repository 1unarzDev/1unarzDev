"""'On repeat' panel: the most-played track of the past four weeks (pixelated cover, slow equaliser) and the top
artists, from stats.fm via fetch.py -> ../data/music.json + cover.jpg. Light + dark, for <picture>."""
import base64, io, json, os
import fonts
from engine import Layer, svg_doc, draw_text, mix as hmix, bayer
from paint import pixel_text

W, H = 300, 64
C = 46                                  # cover size in pixels, drawn at (9, 9)
THEMES = {'dark': dict(bg='#10141d', edge='#2a3244', ink='#eef2f8', dim='#8f9ab0', faint='#5d6779', acc='#f2b3c6'),
          'light': dict(bg='#f6f8fa', edge='#d0d7de', ink='#1f2328', dim='#59636e', faint='#9aa3ae', acc='#e679a8')}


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
    T = THEMES[theme]
    L = Layer()
    for y in range(H):
        for x in range(W):
            if not (9 <= x < 9 + C and 9 <= y < 9 + C):           # leave the cover's square open
                L.set(x, y, T['edge'] if x in (0, W - 1) or y in (0, H - 1) else T['bg'])
    for (x, y) in ((1, 1), (W - 2, 1), (1, H - 2), (W - 2, H - 2)):      # pixel-rounded corners
        L.set(x, y, T['edge'])
    # cover frame
    for i in range(-1, C + 1):
        for (x, y) in ((9 + i, 8), (9 + i, 9 + C), (8, 9 + i), (9 + C, 9 + i)):
            L.set(x, y, T['edge'])
    x0 = 9 + C + 10
    draw_text(L, x0, 10, 'ON REPEAT', T['acc'], font='3', spacing=1)
    pixel_text(L, fit(m['track'], 10, W - x0 - 10), fonts.SEMI(), 10, x0, 18, T['ink'], tracking=0.3)
    pixel_text(L, fit('%s · %d plays' % (m['artist'], m['plays']), 8, W - x0 - 10, fonts.SMALL()), fonts.SMALL(), 8,
               x0, 31, T['dim'], tracking=0.2)
    for x in range(x0, W - 9, 2):
        L.set(x, 43, T['edge'])
    draw_text(L, x0, 48, 'LATELY', T['faint'], font='3', spacing=1)
    pixel_text(L, fit(' · '.join(m['artists'][:3]), 8, W - x0 - 38, fonts.SMALL()), fonts.SMALL(), 8, x0 + 28, 46,
               T['dim'], tracking=0.2)

    # a seven-bar equaliser beside the label, stepping like the portfolio's
    eq, css = '', ''
    ex = x0 + 44
    for i, (lo, hi, dur) in enumerate(((1, 5, 1.3), (2, 6, 1.7), (1, 4, 1.1), (3, 6, 1.9), (1, 5, 1.4), (2, 4, 1.2),
                                       (1, 3, 1.6))):
        bar = Layer()
        for y in range(6):
            bar.set(ex + i * 2, 10 + y, T['acc'])
        eq += bar.svg('class="b%d"' % i)
        css += ('@keyframes q%d{0%%,100%%{transform:scaleY(%.2f)}50%%{transform:scaleY(%.2f)}}'
                '.b%d{transform-box:fill-box;transform-origin:bottom;animation:q%d %.1fs steps(4) infinite %.1fs}'
                % (i, lo / 6, hi / 6, i, i, dur, -i * .37))
    css += '@media (prefers-reduced-motion:reduce){[class^=b]{animation:none}}'
    img = ('<image x="9" y="9" width="%d" height="%d" style="image-rendering:pixelated" '
           'href="data:image/png;base64,%s"/>' % (C, C, cover)) if cover else ''
    title = 'On repeat: %s by %s. Lately: %s.' % (m['track'], m['artist'], ', '.join(m['artists'][:4]))
    return svg_doc(W, H, img + L.svg() + eq, style=css, title=title)


def main():
    m = json.load(open('../data/music.json'))
    for th in THEMES:
        cov = cover_png('../data/cover.jpg', THEMES[th]['bg']) if os.path.exists('../data/cover.jpg') else ''
        open('../assets/music-%s.svg' % th, 'w').write(render(th, m, cov))


if __name__ == '__main__':
    main()
