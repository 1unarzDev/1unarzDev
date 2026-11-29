"""Tiny pixel-art engine: pixel layers -> compact, crisp, animated SVG.

Everything GitHub can render inside an <img>: no JS, no external fonts.
Pixels are emitted as 1px-tall stroked runs grouped by colour, which keeps
files small. Motion uses CSS keyframes / SMIL that live inside the SVG.
"""
import math

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def hx(c):
    c = c.lstrip('#')
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def toh(rgb):
    return '#%02x%02x%02x' % tuple(max(0, min(255, int(round(v)))) for v in rgb)


def mix(a, b, t):
    a, b = hx(a), hx(b)
    return toh([a[i] + (b[i] - a[i]) * t for i in range(3)])


def mul(c, m):
    r = hx(c)
    return toh([r[i] * m[i] for i in range(3)])


def bayer(x, y):
    return (BAYER[y % 4][x % 4] + 0.5) / 16.0


def grad(stops, t, x, y, sub=4):
    """Dithered multi-stop gradient, t in [0,1]."""
    t = max(0.0, min(0.9999, t))
    p = t * (len(stops) - 1)
    i = int(p)
    f = p - i
    v = f * sub
    base = int(v)
    if (v - base) > bayer(x, y):
        base += 1
    return mix(stops[i], stops[i + 1], base / sub)


class Layer:
    def __init__(self):
        self.px = {}
        self.ids = {}

    def set(self, x, y, c, ident=None):
        if c is None:
            return
        x, y = int(x), int(y)
        self.px[(x, y)] = c
        if ident is not None:
            self.ids[(x, y)] = ident

    def get(self, x, y):
        return self.px.get((x, y))

    def bounds_clip(self, w, h):
        self.px = {k: v for k, v in self.px.items() if 0 <= k[0] < w and 0 <= k[1] < h}

    def paths(self):
        by_col = {}
        rows = {}
        for (x, y), c in self.px.items():
            rows.setdefault(y, []).append((x, c))
        for y, items in rows.items():
            items.sort()
            sx, sc, n, px_ = None, None, 0, None
            for x, c in items:
                if sc == c and px_ is not None and x == px_ + 1:
                    n += 1
                else:
                    if sc is not None:
                        by_col.setdefault(sc, []).append((sx, y, n))
                    sx, sc, n = x, c, 1
                px_ = x
            if sc is not None:
                by_col.setdefault(sc, []).append((sx, y, n))
        out = []
        for c, runs in by_col.items():
            d = ''.join('M%d %.1fh%d' % (x, y + 0.5, n) for x, y, n in runs)
            out.append('<path stroke="%s" d="%s"/>' % (c, d))
        return ''.join(out)

    def svg(self, attrs=''):
        if not self.px:
            return ''
        return '<g %s>%s</g>' % (attrs, self.paths())


def mask_rects(mask):
    """Set of (x,y) -> list of <rect> for a clipPath."""
    rows = {}
    for x, y in mask:
        rows.setdefault(y, []).append(x)
    out = []
    for y, xs in rows.items():
        xs.sort()
        s = p = xs[0]
        for x in xs[1:] + [None]:
            if x is not None and x == p + 1:
                p = x
                continue
            out.append('<rect x="%d" y="%d" width="%d" height="1"/>' % (s, y, p - s + 1))
            if x is not None:
                s = p = x
    return ''.join(out)


# ---------------------------------------------------------------- sprites
class Sprite:
    def __init__(self, rows, pal, emissive=''):
        w = max(len(r) for r in rows)
        self.rows = [r.ljust(w, '.') for r in rows]
        self.w, self.h = w, len(rows)
        self.pal = pal
        self.emissive = set(emissive)

    def cells(self):
        for j, r in enumerate(self.rows):
            for i, ch in enumerate(r):
                if ch != '.' and ch != ' ':
                    yield i, j, ch

    def flipped(self):
        return Sprite([r[::-1] for r in self.rows], self.pal, ''.join(self.emissive))

    def draw(self, layer, x, y, light=None, ident=None, only=None, skip=None):
        for i, j, ch in self.cells():
            if only and ch not in only:
                continue
            if skip and ch in skip:
                continue
            c = self.pal[ch]
            if light and ch not in self.emissive:
                c = light(c)
            layer.set(x + i, y + j, c, ident)

    def draw_sim(self, layer, x, y, edge, fill, only=None, skip=None):
        filled = set()
        for i, j, ch in self.cells():
            if only and ch not in only:
                continue
            if skip and ch in skip:
                continue
            filled.add((i, j))
        for i, j in filled:
            nb = [(i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)]
            if any(n not in filled for n in nb):
                layer.set(x + i, y + j, edge)
            elif (i + j) % 3 == 0:
                layer.set(x + i, y + j, fill)


# ---------------------------------------------------------------- fonts
F5 = {
    'A': '01110 10001 10001 11111 10001 10001 10001', 'B': '11110 10001 10001 11110 10001 10001 11110',
    'C': '01110 10001 10000 10000 10000 10001 01110', 'D': '11110 10001 10001 10001 10001 10001 11110',
    'E': '11111 10000 10000 11110 10000 10000 11111', 'F': '11111 10000 10000 11110 10000 10000 10000',
    'G': '01110 10001 10000 10111 10001 10001 01111', 'H': '10001 10001 10001 11111 10001 10001 10001',
    'I': '01110 00100 00100 00100 00100 00100 01110', 'J': '00111 00010 00010 00010 00010 10010 01100',
    'K': '10001 10010 10100 11000 10100 10010 10001', 'L': '10000 10000 10000 10000 10000 10000 11111',
    'M': '10001 11011 10101 10101 10001 10001 10001', 'N': '10001 10001 11001 10101 10011 10001 10001',
    'O': '01110 10001 10001 10001 10001 10001 01110', 'P': '11110 10001 10001 11110 10000 10000 10000',
    'Q': '01110 10001 10001 10001 10101 10010 01101', 'R': '11110 10001 10001 11110 10100 10010 10001',
    'S': '01111 10000 10000 01110 00001 00001 11110', 'T': '11111 00100 00100 00100 00100 00100 00100',
    'U': '10001 10001 10001 10001 10001 10001 01110', 'V': '10001 10001 10001 10001 10001 01010 00100',
    'W': '10001 10001 10001 10101 10101 10101 01010', 'X': '10001 10001 01010 00100 01010 10001 10001',
    'Y': '10001 10001 01010 00100 00100 00100 00100', 'Z': '11111 00001 00010 00100 01000 10000 11111',
    '0': '01110 10001 10011 10101 11001 10001 01110', '1': '00100 01100 00100 00100 00100 00100 01110',
    '2': '01110 10001 00001 00010 00100 01000 11111', '3': '11111 00010 00100 00010 00001 10001 01110',
    '4': '00010 00110 01010 10010 11111 00010 00010', '5': '11111 10000 11110 00001 00001 10001 01110',
    '6': '00110 01000 10000 11110 10001 10001 01110', '7': '11111 00001 00010 00100 01000 01000 01000',
    '8': '01110 10001 10001 01110 10001 10001 01110', '9': '01110 10001 10001 01111 00001 00010 01100',
    ' ': '00000 00000 00000 00000 00000 00000 00000', '.': '00000 00000 00000 00000 00000 01100 01100',
    '-': '00000 00000 00000 11111 00000 00000 00000', '>': '00000 00100 00010 11111 00010 00100 00000',
    ':': '00000 01100 01100 00000 01100 01100 00000', '/': '00001 00010 00010 00100 01000 01000 10000',
    '+': '00000 00100 00100 11111 00100 00100 00000', '#': '01010 11111 01010 01010 11111 01010 00000',
}
F3 = {
    'A': '010 101 111 101 101', 'B': '110 101 110 101 110', 'C': '011 100 100 100 011', 'D': '110 101 101 101 110',
    'E': '111 100 110 100 111', 'F': '111 100 110 100 100', 'G': '011 100 101 101 011', 'H': '101 101 111 101 101',
    'I': '111 010 010 010 111', 'J': '001 001 001 101 010', 'K': '101 101 110 101 101', 'L': '100 100 100 100 111',
    'M': '10001 11011 10101 10001 10001', 'N': '110 101 101 101 101', 'O': '010 101 101 101 010', 'P': '110 101 110 100 100',
    'Q': '010 101 101 110 011', 'R': '110 101 110 101 101', 'S': '011 100 010 001 110', 'T': '111 010 010 010 010',
    'U': '101 101 101 101 111', 'V': '101 101 101 101 010', 'W': '10001 10001 10101 11011 10001', 'X': '101 101 010 101 101',
    'Y': '101 101 010 010 010', 'Z': '111 001 010 100 111', '0': '111 101 101 101 111', '1': '010 110 010 010 111',
    '2': '110 001 010 100 111', '3': '110 001 010 001 110', '4': '101 101 111 001 001', '5': '111 100 110 001 110',
    '6': '011 100 111 101 111', '7': '111 001 010 010 010', '8': '111 101 111 101 111', '9': '111 101 111 001 110',
    '.': '000 000 000 000 010', ':': '000 010 000 010 000', '%': '101 001 010 100 101', '-': '000 000 111 000 000',
    '=': '000 111 000 111 000', '/': '001 001 010 100 100', ' ': '000 000 000 000 000', '>': '100 010 001 010 100',
    '<': '001 010 100 010 001', '+': '000 010 111 010 000', '*': '000 010 000 000 000', '_': '000 000 000 000 111',
    '|': '010 010 010 010 010', '#': '101 111 101 111 101', '!': '010 010 010 000 010', '?': '110 001 010 000 010',
    '@': '010 101 111 100 011', '(': '010 100 100 100 010', ')': '010 001 001 001 010', ',': '000 000 000 010 100',
}


def text_cells(s, font='5', scale=1, spacing=1):
    f = F5 if font == '5' else F3
    cx = 0
    out = []
    for ch in s.upper():
        g = f.get(ch, f[' ']).split()
        cw = len(g[0])
        for j, row in enumerate(g):
            for i, b in enumerate(row):
                if b == '1':
                    for sx in range(scale):
                        for sy in range(scale):
                            out.append((cx + i * scale + sx, j * scale + sy))
        cx += (cw + spacing) * scale
    return out, cx - spacing * scale


def draw_text(layer, x, y, s, color, font='5', scale=1, shadow=None, spacing=1):
    cells, w = text_cells(s, font, scale, spacing)
    if shadow:
        for i, j in cells:
            layer.set(x + i + 1, y + j + 1, shadow)
    for i, j in cells:
        layer.set(x + i, y + j, color)
    return w


def line(x0, y0, x1, y1):
    pts = []
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx + dy
    while True:
        pts.append((x0, y0))
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy
    return pts


def disc(cx, cy, r):
    out = []
    for y in range(int(cy - r - 1), int(cy + r + 2)):
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            if (x - cx + .5) ** 2 + (y - cy + .5) ** 2 <= r * r:
                out.append((x, y))
    return out


def ring(cx, cy, r):
    out = []
    for y in range(int(cy - r - 2), int(cy + r + 3)):
        for x in range(int(cx - r - 2), int(cx + r + 3)):
            d = math.hypot(x - cx + .5, y - cy + .5)
            if abs(d - r) < 0.55:
                out.append((x, y))
    return out


def corner_clip(w, h, r, cid='rc'):
    """clipPath with pixel-stepped rounded corners of radius r (in art pixels)."""
    rects = ['<rect x="0" y="%d" width="%d" height="%d"/>' % (r, w, h - 2 * r)]
    for y in range(r):
        inset = r - int(round(math.sqrt(r * r - (r - y - 0.5) ** 2)))
        for yy in (y, h - 1 - y):
            rects.append('<rect x="%d" y="%d" width="%d" height="1"/>' % (inset, yy, w - 2 * inset))
    return '<clipPath id="%s">%s</clipPath>' % (cid, ''.join(rects))


def svg_doc(w, h, body, style='', defs='', title='', corner=0):
    if corner:
        defs += corner_clip(w, h, corner)
        body = '<g clip-path="url(#rc)">%s</g>' % body
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" '
            'shape-rendering="crispEdges" fill="none" stroke-width="1">'
            '<title>%s</title><style>%s</style><defs>%s</defs>%s</svg>') % (
        w, h, w * 4, h * 4, title.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;'), style, defs, body)


def blink(name, period, on_from, on_to, delay=0):
    """CSS class for a step-wise opacity blink. on_from/on_to in 0..100 (%)."""
    kf = '@keyframes %s{0%%{opacity:0}%g%%{opacity:1}%g%%{opacity:0}100%%{opacity:0}}' % (name, on_from, on_to)
    if on_from == 0:
        kf = '@keyframes %s{0%%{opacity:1}%g%%{opacity:0}100%%{opacity:0}}' % (name, on_to)
    cls = '.%s{animation:%s %gs step-end infinite;animation-delay:%gs;opacity:0}' % (name, name, period, delay)
    return kf + cls
