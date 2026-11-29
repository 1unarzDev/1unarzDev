"""Painterly pixel renderer (numpy). Bakes a lit, dithered raster; the SVG layers
animation, bloom and the CRANE sim sweep on top."""
import base64
import math
import io
import math

import numpy as np
from PIL import Image
from scipy.ndimage import zoom

from engine import BAYER

B4 = (np.array(BAYER, dtype=float) + 0.5) / 16.0


def bay(h, w):
    return np.tile(B4, (h // 4 + 1, w // 4 + 1))[:h, :w]


def hexa(c):
    c = c.lstrip('#')
    return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], dtype=float)


def ramp(colors, t):
    """Piecewise-linear colour ramp; t is an array in [0,1] -> (...,3)."""
    cs = np.array([hexa(c) for c in colors])
    t = np.clip(t, 0, 1) * (len(cs) - 1)
    i = np.clip(np.floor(t).astype(int), 0, len(cs) - 2)
    f = (t - i)[..., None]
    return cs[i] * (1 - f) + cs[i + 1] * f


def band(t, n, b):
    """Quantise t into n levels with ordered dithering between them."""
    return np.floor(np.clip(t, 0, 1) * (n - 1) + b) / (n - 1)


def fbm(h, w, cells, seed, weights=None):
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w))
    weights = weights or [0.5 ** i for i in range(len(cells))]
    for (cy, cx), wt in zip(cells, weights):
        gh, gw = int(h / cy) + 4, int(w / cx) + 4
        g = rng.random((gh, gw))
        z = zoom(g, (cy, cx), order=3, mode='wrap')
        out += wt * z[:h, :w]
    out -= out.min()
    return out / max(1e-9, out.max())


def fbm1(n, cells, seed):
    return fbm(1, n, [(1, c) for c in cells], seed)[0]


def mix(a, b, t):
    t = np.asarray(t, dtype=float)
    if t.ndim and t.shape[-1] != 3:
        t = t[..., None]
    return a * (1 - t) + b * t


def png_uri(rgb, alpha=None):
    arr = np.clip(rgb, 0, 255).astype(np.uint8)
    if alpha is not None:
        arr = np.dstack([arr, (np.clip(alpha, 0, 1) * 255).astype(np.uint8)])
        im = Image.fromarray(arr, 'RGBA')
    else:
        im = Image.fromarray(arr, 'RGB')
    buf = io.BytesIO()
    # quantise to an adaptive palette: pixel art compresses far better as indexed PNG
    if alpha is None:
        im = im.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    im.save(buf, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()


def pine_mask(h, w, trees, rng):
    """trees: list of (cx, base_y, height). Returns bool mask of layered pines."""
    m = np.zeros((h, w), bool)
    for cx, by, ht in trees:
        width = ht * rng.uniform(0.40, 0.52)
        tier = max(3, int(ht / rng.uniform(3.2, 4.5)))
        for r in range(int(ht)):
            y = int(by - ht + r)
            if y < 0 or y >= h:
                continue
            k = r / ht
            half = k * width / 2 * (0.84 + 0.16 * ((r % tier) / tier)) + 0.6
            half += rng.uniform(-0.6, 0.6) if r > 2 else 0
            x0, x1 = int(round(cx - half)), int(round(cx + half))
            m[y, max(0, x0):min(w, x1 + 1)] = True
        # trunk stub
        for y in range(int(by - 2), int(by) + 1):
            if 0 <= y < h and 0 <= int(cx) < w:
                m[y, int(cx)] = True
    return m


def rim(mask, ldir):
    """Pixels of mask whose neighbour toward the light (and above) is empty."""
    up = np.zeros_like(mask)
    up[1:] = mask[:-1]
    side = np.zeros_like(mask)
    if ldir > 0:
        side[:, :-1] = mask[:, 1:]
    else:
        side[:, 1:] = mask[:, :-1]
    return mask & (~up | ~side)


def flat(t, n):
    """Posterise without dithering: clean painterly bands."""
    return np.floor(np.clip(t, 0, 0.9999) * n) / max(1, n - 1)


def blobs_field(h, w, blobs):
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    f = np.zeros((h, w))
    for cx, cy, sx, sy, a, base in blobs:
        g = a * np.exp(-((xx - cx) / sx) ** 2 - ((yy - cy) / sy) ** 2)
        if base is not None:
            g = np.where(yy > base, g * np.exp(-((yy - base) / 1.5) ** 2), g)
        f += g
    return f


def big_pine(h, w, cx, top, rng, lean=0.0, reach=1.0, side_bias=0.0):
    """Dense silhouette pine: trunk, tightly stacked drooping tiers, needle clumps."""
    m = np.zeros((h, w), bool)
    for y in range(max(0, top), h):
        x = int(round(cx + lean * (y - top)))
        th = 1.2 + (y - top) / 80
        for dx in range(-int(th), int(th) + 1):
            if 0 <= x + dx < w:
                m[y, x + dx] = True
    y = top + 1
    k = 0
    while y < h - 6:
        frac = (y - top) / max(1, h - top)
        length = (5 + 30 * min(1, frac * 1.7)) * reach * rng.uniform(0.82, 1.12)
        for sgn in (-1, 1):
            L = length * (1 + side_bias * sgn)
            tx = cx + lean * (y - top)
            for i in range(int(L)):
                bx = tx + sgn * i
                by = y + (i / max(1, L)) ** 1.5 * (2.5 + L * 0.16)
                body = 1.9 * (1 - i / L) + 0.8
                needles = 1.2 + 2.0 * math.sin(i * 1.3 + k * 0.7) ** 2 * (1 - 0.6 * i / L)
                for d in range(-int(body), int(body + needles) + 1):
                    yy_ = int(round(by + d))
                    xx_ = int(round(bx))
                    if 0 <= yy_ < h and 0 <= xx_ < w:
                        m[yy_, xx_] = True
                # needle clumps hanging off the branch
                if i % 4 == 0 and i > 3:
                    for d in range(int(needles + 2), int(needles + 4 + 2 * (1 - i / L))):
                        yy_ = int(round(by + d))
                        xx_ = int(round(bx + sgn * 0.5 * (d % 2)))
                        if 0 <= yy_ < h and 0 <= xx_ < w:
                            m[yy_, xx_] = True
        y += int(rng.uniform(4, 7))
        k += 1
    return m


def pixel_text(layer, text, font_path, size, x, y, color, align='left', tracking=0.5, shadow=None):
    """Hard-edged (non-antialiased) text from a real font, written into a pixel Layer.
    (x, y) is the top-left of the text box for align='left', top-right for 'right',
    top-centre for 'center'. Returns the width in pixels."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype(font_path, size)
    # small fonts hint '.' flush against its neighbours (Three.js read as Threejs): give it a pixel of air
    advs = [font.getlength(c) + tracking + (2 if c == '.' and size <= 10 else 0) for c in text]
    base = font.getbbox('x')[3] - 1
    width = int(round(sum(advs) - tracking)) + 2
    hgt = size + 6
    im = Image.new('L', (width + 4, hgt), 0)
    d = ImageDraw.Draw(im)
    d.fontmode = '1'
    cx = 1
    for c, a in zip(text, advs):
        px = round(cx) + (1 if c == '.' and size <= 10 else 0)
        if c == '.' and size <= 10:
            d.rectangle((px, base - 1, px + 1, base), fill=255)  # hinting can drop the dot entirely
        else:
            d.text((px, 0), c, fill=255, font=font)
        cx += a
    arr = np.array(im) > 0
    ys, xs = np.nonzero(arr)
    if not len(xs):
        return 0
    x0 = x if align == 'left' else (x - width if align == 'right' else x - width // 2)
    top = ys.min()
    if shadow:
        for yy_, xx_ in zip(ys, xs):
            layer.set(x0 + xx_ + 1, y + yy_ - top + 1, shadow)
    for yy_, xx_ in zip(ys, xs):
        layer.set(x0 + xx_, y + yy_ - top, color)
    return width
