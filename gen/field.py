"""One colour field across the skills panel and the cards: the title's 'simulation' cyan sweeping to
its 'reality.' sakura. Positions are global fractions of the whole middle section, so neighbouring
cards continue each other's gradient. stepped() is the pixel version (ordered-dither between bands)."""
import math
from engine import mix, bayer

STOPS = ['#6ef6ff', '#8fd2ff', '#b4b4ff', '#e0a8ec', '#ff9ec0']
BANDS = 9
STACK_SHARE = 0.45          # vertical share of the section taken by the skills panel


def t_at(gx, gy):
    return max(0.0, min(1.0, 0.8 * gx + 0.2 * gy))


def smooth(t):
    p = t * (len(STOPS) - 1)
    i = min(int(p), len(STOPS) - 2)
    return mix(STOPS[i], STOPS[i + 1], p - i)


def stepped(t, x, y):
    """Quantise t into BANDS and dither the boundary with a 4x4 Bayer matrix."""
    v = t * BANDS
    b = math.floor(v) + (1 if (v - math.floor(v)) > bayer(x, y) else 0)
    return smooth(min(BANDS, b) / BANDS)


def flat(t):
    return smooth(round(t * BANDS) / BANDS)


def card_t(col, row, x, y, w, h):
    gx = (col * w + x) / (3 * w)
    gy = STACK_SHARE + (1 - STACK_SHARE) * (row * h + y) / (2 * h)
    return t_at(gx, gy)


def stack_t(x, y, w, h):
    return t_at(x / w, STACK_SHARE * y / h)
