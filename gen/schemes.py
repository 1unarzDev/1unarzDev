"""Colour schemes for the skills panel + cards. `python schemes.py OUTDIR` renders every scheme
(dark + light) into OUTDIR/<scheme>/ for side-by-side review; the live assets use SCHEME."""
import os, sys
import cards, stack

# category key for each stack row (cards use their own key)
ROW_KEY = {'LANGUAGES': 'lang', 'ROBOTICS': 'nav', 'ML / AI': 'learn', 'INFRA': 'infra', 'WEB': 'web', 'HARDWARE': 'design'}
SIM, REAL = '#6ef6ff', '#ff9ec0'   # the title's "simulation" cyan and "reality." sakura
SCHEMES = {
    'spectrum': dict(lang='#ffd27a', nav='#4dffb0', sim='#6ef6ff', learn='#c8a6ff', control='#ff9a6e',
                     infra='#7fb8ff', web='#b6f08a', design='#ffb0c8'),
    'muted': dict(lang='#cdbb94', nav='#94bfaa', sim='#93bfc6', learn='#aea5c6', control='#c6a08f',
                  infra='#98acc8', web='#a9bd9a', design='#c9a6b3'),
    'duo': dict(lang=SIM, nav=REAL, sim=SIM, learn=SIM, control=SIM, infra=SIM, web=SIM, design=REAL),
    'mono': {k: SIM for k in ('lang', 'nav', 'sim', 'learn', 'control', 'infra', 'web', 'design')},
    'ink': {k: '#a7b0c2' for k in ('lang', 'nav', 'sim', 'learn', 'control', 'infra', 'web', 'design')},
}
QUIET = '#a7b0c2'
SCHEMES['quiet'] = dict(SCHEMES['spectrum'])   # spectrum hues on markers only; neutral chips
SCHEMES['gradient'] = dict(SCHEMES['spectrum'])  # colours come from field.py instead

# Schemes drawn from the great branch (motif.py 'grand'): bark mauve, blossom pink, blossom-centre gold.
# 'base' overrides the card/panel ground per theme; 'stops' replaces the gradient field.
BARK, BLOOM, GOLD = '#b48a98', '#ff9ec0', '#f0c987'
SCHEMES['hanami'] = {k: BLOOM for k in SCHEMES['mono']}
SCHEMES['yozakura'] = dict(SCHEMES['spectrum'])
SCHEMES['kasumi'] = {k: BLOOM for k in SCHEMES['mono']}
SCHEMES['kinran'] = {k: GOLD for k in SCHEMES['mono']}
EXTRA = {
    'hanami': dict(base={'dark': dict(bg='#151118', edge='#35293a'), 'light': dict(bg='#fcf7f8', edge='#ead6dd')}),
    'yozakura': dict(field=True, stops=['#a8788a', '#cf8ca2', '#f29ab8', '#ffb6cb', '#ffd7a6'],
                     base={'dark': dict(bg='#170f17', edge='#3e2a38'), 'light': dict(bg='#fbf5f7', edge='#e9d2db')}),
    'kasumi': dict(chips='#b39aa4', base={'dark': dict(bg='#131217', edge='#2e2932'), 'light': dict(bg='#f8f6f7', edge='#e2d9dd')}),
    'kinran': dict(chips='#b39aa4', base={'dark': dict(bg='#141016', edge='#382c35'), 'light': dict(bg='#fbf8f4', edge='#e8ddd0')}),
}
MOON, BLOSSOM_SOFT, NEUTRAL = '#9fd6d2', '#f2b3c6', '#a3adbf'
SCHEMES['quiet-moon'] = {k: MOON for k in SCHEMES['mono']}
SCHEMES['quiet-bloom'] = {k: BLOSSOM_SOFT for k in SCHEMES['mono']}
SCHEMES['quiet-tide'] = dict(SCHEMES['spectrum'])
SCHEMES['quiet-mist'] = dict(lang='#d9c9a0', nav='#9fd0b8', sim='#9fd0d6', learn='#b9b0d8', control='#d8b0a0',
                             infra='#a8bcd8', web='#b8d0a8', design='#e0b4c4')
EXTRA.update({
    'quiet-moon': dict(chips=NEUTRAL), 'quiet-bloom': dict(chips=NEUTRAL), 'quiet-mist': dict(chips=NEUTRAL),
    'quiet-tide': dict(chips=NEUTRAL, field=True, stops=[MOON, '#a8c8dc', '#b8bcdc', '#d8b6d0', BLOSSOM_SOFT]),
})
import copy, field
_BASE = (copy.deepcopy(cards.THEMES), copy.deepcopy(stack.THEMES), list(field.STOPS))
SCHEME = 'quiet-tide'   # live scheme for the skills panel and cards
MOTIF = 'grand'         # live card motif (motif.py)


def apply(name):
    s = SCHEMES[name]
    ex = EXTRA.get(name, {})
    cards.CHIPS = stack.CHIPS = QUIET if name == 'quiet' else ex.get('chips')
    cards.FIELD = stack.FIELD = name == 'gradient' or ex.get('field', False)
    cards.THEMES.clear(); cards.THEMES.update(copy.deepcopy(_BASE[0]))
    stack.THEMES.clear(); stack.THEMES.update(copy.deepcopy(_BASE[1]))
    field.STOPS[:] = ex.get('stops', _BASE[2])
    for th, o in ex.get('base', {}).items():
        cards.THEMES[th].update(o)
        stack.THEMES[th].update(o)
    for c in cards.CARDS:
        c['accent'] = s[c['key']]
    stack.STACK[:] = [(cat, s[ROW_KEY[cat]], items) for cat, _, items in stack.STACK]


def render_to(out):
    os.makedirs(out, exist_ok=True)
    for theme in ('dark', 'light'):
        sfx = '' if theme == 'dark' else '-light'
        for c in cards.CARDS:
            i = cards.CARDS.index(c)
            open('%s/card-%s%s.svg' % (out, c['key'], sfx), 'w').write(cards.render(c, theme, (i % 3, i // 3)))
        open('%s/stack%s.svg' % (out, sfx), 'w').write(stack.render(theme=theme))


def apply_live():
    apply(SCHEME)
    cards.MOTIF = MOTIF


if __name__ == '__main__':
    for name in SCHEMES:
        apply(name)
        render_to(os.path.join(sys.argv[1], name))
        print(name)
