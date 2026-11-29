"""Japanese motifs painted across the 3x2 grid of skill cards in shared coordinates, so each card
continues its neighbours' pattern. Painted after the card background and before icon/text."""
import math, random
from engine import mix

GRID_W, GRID_H = 3, 2
PETAL, PETAL_HI, PETAL_LO = '#ffb3cc', '#fff0f5', '#e888ac'


def _seigaiha(gx, gy, R=9):
    """Wave scales: rows of circles R/2 apart, later rows occlude earlier ones; 3 concentric arcs."""
    best = None
    j0 = int(gy // (R / 2))
    for j in range(j0 - 1, j0 + 4):
        cy = j * R / 2
        off = (j % 2) * R
        i0 = int((gx - off) // (2 * R))
        for i in (i0 - 1, i0, i0 + 1):
            cx = i * 2 * R + off
            d = math.hypot(gx + .5 - cx, gy + .5 - cy)
            if d <= R and (best is None or j > best[0]):
                best = (j, d)
    if best is None:
        return 0
    d = best[1]
    return 1 if any(abs(d - r) < .55 for r in (R - .5, R - 3.5, R - 6.5)) else 0


def _shippo(gx, gy, R=8):
    """Interlocking circles: outlines of circles on a square lattice and its half-offset copy."""
    for ox in (0, R):
        cx = round((gx - ox) / (2 * R)) * 2 * R + ox
        cy = round((gy - ox) / (2 * R)) * 2 * R + ox
        for dx in (-2 * R, 0, 2 * R):
            for dy in (-2 * R, 0, 2 * R):
                if abs(math.hypot(gx + .5 - cx - dx, gy + .5 - cy - dy) - R * 1.414 / 1.414) < .55:
                    return 1
    return 0


def _pattern(L, fn, col, row, W, H, bg, tone, fade_to=40, a_top=.30):
    for y in range(2, min(H - 2, fade_to)):
        a = a_top * (1 - y / fade_to) ** 1.3
        for x in range(2, W - 2):
            gx, gy = col * W + x, row * H + y
            if fn(gx, gy):
                L.set(x, y, mix(bg, tone(x, y), a))


BLOSSOM = ["..P.P..",
           ".PPPPP.",
           "PPPhPPP",
           ".PhChP.",
           "PPPhPPP",
           ".PPPPP.",
           "..P.P.."]
BUD = [".p.", "pPp", ".p."]


def _sprite(L, spr, x, y, bg, a, pal):
    h, w = len(spr), len(spr[0])
    for j, rowc in enumerate(spr):
        for i, ch in enumerate(rowc):
            if ch in pal:
                L.set(x + i - w // 2, y + j - h // 2, mix(bg, pal[ch], a))


def _branch_y(gx, row, total):
    flip = gx if row == 0 else total - 1 - gx            # row 1's branch grows from the right
    return 3.0 + 1.6 * math.sin(flip / 29.0 + row * 2) + 0.7 * math.sin(flip / 9.0)


def _sakura(L, col, row, W, H, bg, bark, title_end, theme):
    total = GRID_W * W
    a = .95 if theme == 'dark' else .9
    pal = {'P': '#ffb3cc', 'h': '#ffd9e6', 'C': '#ffe9a8', 'p': '#f39ab8'}
    x0 = col * W
    # the branch: 2px near its root, 1px toward the tip, with a lit upper edge
    for x in range(2, W - 2):
        gx = x0 + x
        flip = gx if row == 0 else total - 1 - gx
        y = int(round(_branch_y(gx, row, total)))
        L.set(x, y, mix(bg, bark[1], a))
        if flip < total * 0.6:
            L.set(x, y + 1, mix(bg, bark[0], a))
    # twigs and blossom clusters in the open strip right of the title (x > title_end), y < 30
    rnd = random.Random(101 + col * 13 + row * 29)
    lo = max(title_end + 10, 40)
    n = 3 if W - 8 - lo > 40 else 2
    for k in range(n):
        if W - 10 <= lo:
            break
        x = int(lo + (k + .5) * (W - 10 - lo) / n + rnd.uniform(-4, 4))
        yb = int(round(_branch_y(x0 + x, row, total))) + 1
        ln = rnd.randint(5, 12)
        side = rnd.choice((-1, 1))
        tip = (x, yb)
        for t in range(ln):
            tip = (x + side * (t // 3), yb + t)
            L.set(tip[0], tip[1], mix(bg, bark[0], a * .9))
        _sprite(L, BLOSSOM, tip[0], min(tip[1] + 2, 25), bg, a, pal)
        if rnd.random() < .7:
            _sprite(L, BUD, tip[0] + side * 5, tip[1] - 3, bg, a, pal)


def paint(L, name, col, row, W, H, bg, tone, theme, title_end):
    """tone(x, y) -> the scheme colour at a local pixel; title_end -> x where the card title stops."""
    if name == 'seigaiha':
        _pattern(L, _seigaiha, col, row, W, H, bg, tone, a_top=.5 if theme == 'dark' else .55)
    elif name == 'shippo':
        _pattern(L, _shippo, col, row, W, H, bg, tone, a_top=.45 if theme == 'dark' else .5)
    elif name == 'grand':
        paint_grand(L, col, row, W, H, bg, theme)
    elif name == 'sakura':
        bark = ('#5a3c44', '#8c6670') if theme == 'dark' else ('#7a5560', '#a07884')
        _sakura(L, col, row, W, H, bg, bark, title_end, theme)


# ---- 'grand': one large sakura branch across the whole grid, faint, behind everything
_GRAND = None


def _grand_field(GW, GH):
    """Global {(x, y): kind} for the big branch: 'b' bark, 'p' petal, 'h' petal light, 'c' centre."""
    global _GRAND
    if _GRAND is not None:
        return _GRAND
    rnd = random.Random(7)
    px = {}

    def stamp(x, y, r, kind):
        for dx in range(-int(r) - 1, int(r) + 2):
            for dy in range(-int(r) - 1, int(r) + 2):
                if dx * dx + dy * dy <= r * r + .3:
                    px.setdefault((int(x + dx), int(y + dy)), kind) if kind != 'b' else px.__setitem__((int(x + dx), int(y + dy)), 'b')

    tips = []

    def grow(x, y, ang, length, th, depth):
        for s in range(int(length)):
            f = s / length
            ang += rnd.uniform(-.045, .045) + (0.004 if depth == 0 else 0)
            x += math.cos(ang)
            y += math.sin(ang)
            stamp(x, y, max(.5, th * (1 - .75 * f)) / 2, 'b')
            if depth < 2 and s > 8 and s % int(26 + 10 * depth + rnd.uniform(-4, 4)) == 0:
                side = rnd.choice((-1, 1))
                grow(x, y, ang + side * rnd.uniform(.5, .95), length * rnd.uniform(.28, .42) * (1 - f * .5),
                     th * (1 - .75 * f) * .6, depth + 1)
        tips.append((x, y))

    grow(-14, GH + 10, -0.52, GW * 1.15, 8.0, 0)
    for x, y in tips:
        for k in range(rnd.randint(2, 4)):
            bx, by = x + rnd.uniform(-7, 7), y + rnd.uniform(-6, 6)
            r = rnd.uniform(2.2, 3.4)
            for dx in range(-4, 5):
                for dy in range(-4, 5):
                    d = math.hypot(dx, dy)
                    a = math.atan2(dy, dx)
                    edge = r * (0.78 + 0.22 * abs(math.cos(2.5 * a)))   # five-lobed petals
                    if d <= edge:
                        kind = 'c' if d < .9 else ('h' if d < r * .55 else 'p')
                        px[(int(bx + dx), int(by + dy))] = kind
    _GRAND = px
    return px


def paint_grand(L, col, row, W, H, bg, theme):
    field_ = _grand_field(GRID_W * W, GRID_H * H)
    dark = theme == 'dark'
    pal = {'b': mix(bg, '#7a5662' if dark else '#8a6470', .30 if dark else .20),
           'p': mix(bg, '#ff9ec0', .26 if dark else .24),
           'h': mix(bg, '#ffd0e0', .30 if dark else .20),
           'c': mix(bg, '#ffe9a8', .38 if dark else .40)}
    for y in range(2, H - 2):
        for x in range(2, W - 2):
            k = field_.get((col * W + x, row * H + y))
            if k:
                L.set(x, y, pal[k])
