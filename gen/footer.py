"""Typeset footer: a short, specific 'off the clock' list and the 寺井 seal (light + dark)."""
import random
from engine import Layer, svg_doc
from sprites import TERA, I_WELL
from title import vector_text, ITALIC

W = 440
SEMI = '/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf'
THEMES = {'dark': dict(label='#7d8597', text='#b4bccb', head='#8a93a6'),
          'light': dict(label='#8a92a3', text='#4f5768', head='#7a8294')}
LINES = [
    'I run at dawn, train calisthenics, and ski the steepest runs I can find.',
    'Most summers I\u2019m in Funabashi, Japan, with my grandparents.',
]


def seal(x0, y0):
    rnd = random.Random(5)
    lay = Layer()
    w, h = 21, 33
    glyph = set()
    for gi, g in enumerate((TERA, I_WELL)):
        for j, row in enumerate(g):
            for i, ch in enumerate(row):
                if ch == '#':
                    glyph.add((5 + i, 5 + gi * 12 + j))
    for y in range(h):
        for x in range(w):
            border = x < 2 or x >= w - 2 or y < 2 or y >= h - 2
            inner = 3 <= x < w - 3 and 3 <= y < h - 3
            if (x, y) in glyph or not (border or inner) or rnd.random() < (0.1 if border else 0.03):
                continue
            lay.set(int(x0) + x, int(y0) + y, '#d9381e' if (x * 3 + y) % 7 else '#c22e17')
    return lay.svg()


def render(theme):
    T = THEMES[theme]
    H = 66
    body = ''
    for i, ln in enumerate(LINES):
        body += vector_text(ITALIC, ln, 8.4, W / 2, 10 + i * 12, T['text'], tracking=0.08)
    body += seal(W / 2 - 10.5, 30)
    return svg_doc(W, H, body, title=' '.join(LINES))


def main():
    for th in THEMES:
        open('../assets/footer-%s.svg' % th, 'w').write(render(th))


if __name__ == '__main__':
    main()
