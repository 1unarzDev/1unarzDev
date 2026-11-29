"""Alternative looks for the contribution seabed (deep3): palettes per phase plus optional
Japanese set pieces. deep3.render() calls apply_palette() and extras() for the active LOOK."""
import math, random
from engine import Layer, mix as hmix

LOOK = 'moonlit'   # live look; 'classic' is the original scene

def _phases(day, kind):
    """Derive dawn/dusk/night from a day palette by tinting toward that light, so hues stay related."""
    from engine import mix
    tint = {'dawn': ('#c89ab8', .14, .18), 'dusk': ('#9a6a8a', .16, .32), 'night': ('#05060c', 0, .62)}
    out = {'day': day}
    for ph, (c, t, dk) in tint.items():
        pal = [mix(mix(x, c, t), '#05060c', dk * (0.6 if kind == 'glass' else 1)) for x in day]
        if kind == 'glass' and ph == 'night':
            pal = [mix(x, '#ffffff', .1) for x in day]          # the stones keep glowing at night
        out[ph] = pal
    return out


def _look(water, sand, glass, sonar, hud, fish2, kelp=None, grass=None, bands=14):
    return dict(bands=bands, elements=(), **({'kelp': kelp} if kelp else {}), **({'grass': grass} if grass else {}), DEEP=_phases(water, 'water'), SAND=_phases(sand, 'sand'),
                SEAGLASS=_phases(glass, 'glass'), sonar=sonar, hud=hud, fish2=fish2)


LOOKS = {
    'classic': dict(elements=()),
    # calm night-ocean: desaturated navy, slate sand, pale mint stones, soft aqua instruments
    # calm night-ocean, tuned to the 'quiet-moon' cards: deep saturated navy, dark slate sand,
    # glowing mint stones, instruments in the cards' marker aqua
    'moonlit': dict(_look(['#1f3d66', '#183256', '#112643', '#0a182d'], ['#0d121b', '#1f2836', '#3f4b5c', '#6f7d90'],
                          ['#3f948c', '#5cc4b4', '#a2eedc', '#f0fffa'], ('#a8e4dc', '#6fbcb6', '#eafcf8'), '#9fd6d2',
                          {'p': '#b8d4e0', 'P': '#e8f2f6'},
                          kelp=('#1e3236', '#2e4a4a', '#46666a', '#6a8c8a'), grass=('#1a3034', '#2a4848', '#466a66')),
                    shafts=0.55, hud_r='#f2b3c6'),   # right labels in the tide's blossom end
    # bridges to the plum cards: indigo-violet water, mauve sand, peach-to-cream stones, blush labels
    'dusk': _look(['#3a3a6e', '#2f2e5c', '#242248', '#171530'], ['#1a1626', '#3a3244', '#6e6070', '#b8a6aa'],
                  ['#9a6a78', '#d89a98', '#f6c6aa', '#fff0e0'], ('#f4c8c8', '#d89aa4', '#fff2ee'), '#f2b8c4',
                  {'p': '#e8c0cc', 'P': '#fff0f2'},
                  kelp=('#36283a', '#563c50', '#785a6a', '#a07c88'), grass=('#2c283c', '#463e58', '#6a5e7c')),
    # teal water with coral stones: the sakura's complement
    'reef': _look(['#1f5560', '#18464f', '#12363e', '#0a242a'], ['#121c1e', '#2e3a3a', '#6a6e62', '#bcb49c'],
                  ['#a85a5a', '#e08070', '#ffb494', '#fff0e2'], ('#ffd0bc', '#e8a08c', '#fff6ee'), '#ffb8a0',
                  {'p': '#9fd0c8', 'P': '#e0f4ee'},
                  kelp=('#2e3a2c', '#46563e', '#647452', '#8a9a6c'), grass=('#1e3a36', '#2e5650', '#4a786c')),
    # the current scene, toned down: softer blue, quieter sand, aqua stones, gentler instruments
    'refined': _look(['#2a5a8a', '#214b75', '#193a5d', '#0f2640'], ['#16202c', '#36404a', '#7a7466', '#c8b896'],
                     ['#3f8a86', '#62b2a8', '#a2dcc8', '#eefaf2'], ('#b4e8ea', '#82c4c8', '#effcfc'), '#a6e0e4',
                     {'p': '#9cc8e0', 'P': '#e0f0f8'},
                     kelp=('#30402e', '#46583c', '#627650', '#84986a'), grass=('#24402e', '#38583e', '#56784e')),
}

TORII = ["KKK.........................KKK",
         ".KKKKKKKKKKKKKKKKKKKKKKKKKKKKK.",
         "..KKKKKKKKKKKKKKKKKKKKKKKKKKK..",
         "...RRRRRRRRRRRRRRRRRRRRRRRRR...",
         ".....RRR.......R.......RRR.....",
         ".....RRR.......R.......RRR.....",
         "..RRRRRRRRRRRRRRRRRRRRRRRRRRR..",
         ".....RRR...............RRR.....",
         ".....RRR...............RRR.....",
         ".....RRR...............RRR.....",
         ".....RRR...............RRR.....",
         ".....RRR...............RRR.....",
         ".....RRR...............RRR.....",
         ".....RRR...............RRR.....",
         ".....RRR...............RRR.....",
         ".....RRR...............RRR.....",
         ".....RRR...............RRR.....",
         ".....RRR...............RRR.....",
         "....kRRRk.............kRRRk....",
         "....kkkkk.............kkkkk...."]
TORO = ["..KKK..",
        ".KKKKK.",
        "KKKKKKK",
        "..SLS..",
        "..SLS..",
        ".SSSSS.",
        "...S...",
        "...S...",
        "..SSS..",
        ".SSSSS."]


NEON = ('#9ffcff', '#5fe8f0', '#e8ffff', '#7df9ff', '#7ff7e0', '#d8fff6', '#f2fffb')
def _recolor_map(name):
    L = LOOKS.get(name, {})
    if 'sonar' not in L:
        return {}
    bright, mid, white = L['sonar']
    return dict(zip(NEON, (bright, mid, white, L['hud'], bright, white, white)))


def recolor(name, svg):
    for a, b in _recolor_map(name).items():
        svg = svg.replace(a, b)
    return svg


def apply_palette(deep3, name):
    """Swap deep3's per-phase palettes in place (restoring the originals for 'classic')."""
    from sprites import FISH2
    if not hasattr(FISH2, '_orig'):
        FISH2._orig = dict(FISH2.pal)
    FISH2.pal.clear(); FISH2.pal.update(FISH2._orig); FISH2.pal.update(LOOKS[name].get('fish2', {}))
    if not hasattr(deep3, '_ORIG'):
        deep3._ORIG = {k: {p: list(v) for p, v in getattr(deep3, k).items()} for k in ('DEEP', 'SAND', 'SEAGLASS')}
    L = LOOKS[name]
    for k in ('DEEP', 'SAND', 'SEAGLASS'):
        src = L.get(k) or deep3._ORIG[k]
        getattr(deep3, k).update({p: list(v) for p, v in src.items()})


def _quiet_spot(totals, top, step, W, lo, hi):
    """x of the lowest stretch of seabed among the quietest weeks, between lo and hi."""
    best = None
    for i, t in enumerate(totals):
        cx = int((i + .5) * step)
        if lo <= cx <= hi:
            score = t * 3 - top[cx]
            if best is None or score < best[0]:
                best = (score, cx)
    return best[1] if best else (lo + hi) // 2


def extras(name, phase, W, H, top, totals, step, water, css):
    """SVG for the look's set pieces, drawn over the terrain and under the sonar/HUD."""
    L = LOOKS[name]
    els = L['elements']
    out = ''
    night = phase in ('night', 'dusk')
    sink = lambda c, a: hmix(c, water, a)                     # underwater haze
    if 'seigaiha' in els:
        import motif
        sl = Layer()
        for y in range(26, 70):
            a = .30 * (1 - (y - 26) / 44) ** 1.2
            for x in range(W):
                if motif._seigaiha(x, y, R=8):
                    sl.set(x, y, hmix(water, '#f6e7c4', a))
        out += sl.svg()
    if 'torii' in els:
        x0 = _quiet_spot(totals, top, step, W, 140, 300)
        base = int(top[x0]) + 4                                # partly sunk into the sand
        tl = Layer()
        h = len(TORII)
        for j, row in enumerate(TORII):
            for i, ch in enumerate(row):
                if ch == '.':
                    continue
                x, y = x0 - len(row) // 2 + i, base - h + j
                if y >= int(top[min(W - 1, max(0, x))]) + 1:
                    continue                                   # buried
                c = {'K': '#2a2226', 'R': L['torii'], 'k': '#3a2a2a'}[ch]
                if ch == 'R' and (i == len(row) - 1 or row[min(len(row) - 1, i + 1)] == '.'):
                    c = hmix(c, '#000000', .3)                 # shaded right edge
                tl.set(x, y, sink(c, .35))
        out += tl.svg()
    if 'toro' in els:
        x0 = _quiet_spot(totals, top, step, W, 320, 400)
        base = int(top[x0])
        ll = Layer()
        glow = Layer()
        for j, row in enumerate(TORO):
            for i, ch in enumerate(row):
                if ch == '.':
                    continue
                x, y = x0 - 3 + i, base - len(TORO) + j
                if ch == 'L':
                    c = '#ffd88a' if night else '#a8987a'
                    if night:
                        glow.set(x, y, '#ffd88a')
                else:
                    c = {'K': '#4a4a52', 'S': '#7a7a82'}[ch]
                ll.set(x, y, c if ch == 'L' and night else sink(c, .35))
        out += ll.svg() + (glow.svg('filter="url(#b1)" opacity=".9"') if night else '')
    if 'petals' in els:
        rnd = random.Random(21)
        for k in range(16):
            x = rnd.randint(10, W - 10)
            floor = int(top[x]) - 2
            dur = rnd.uniform(16, 26)
            pl = Layer()
            pl.set(x, 0, '#ffb3cc')
            pl.set(x + 1, 0, '#ffd9e6' if k % 2 else '#f39ab8')
            if k % 3 == 0:
                pl.set(x, 1, '#f39ab8')
            css.append('@keyframes pf%d{0%%{transform:translate(0,-4px);opacity:0}6%%{opacity:.9}'
                       '50%%{transform:translate(%dpx,%dpx)}90%%{opacity:.9}100%%{transform:translate(%dpx,%dpx);opacity:0}}'
                       '.pf%d{animation:pf%d %.1fs steps(%d) %.1fs infinite}'
                       % (k, rnd.choice((-6, 6)), floor // 2, rnd.choice((-3, 3)), floor, k, k, dur, floor, -rnd.uniform(0, dur)))
            out += pl.svg('class="pf%d"' % k)
    return out
