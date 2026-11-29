"""寺井 seal for the sign-off."""
import random
from engine import Layer, svg_doc
from sprites import TERA, I_WELL

def render():
    rnd = random.Random(5)
    w, h = 21, 33
    L = Layer()
    red, red2 = '#d9381e', '#c22e17'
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
            if (x, y) in glyph:
                continue  # carved: paper shows through
            if border or inner:
                if rnd.random() < (0.10 if border else 0.03):
                    continue  # worn ink
                L.set(x, y, red if (x * 3 + y) % 7 else red2)
    return svg_doc(w, h, L.svg(), title='寺井 (Terai) seal')

open('../assets/hanko.svg', 'w').write(render())
