"""A one-line live status under the title: a pulsing dot and the hour in Arlington. Re-rendered hourly by the Action (light + dark, for <picture>)."""
import fonts
from engine import Layer, svg_doc, mix as hmix
from paint import pixel_text

W, H = 440, 14
THEMES = {'dark': dict(text='#8b95a7', strong='#c9d2df', dot='#9fd6d2', ring='#9fd6d2'),
          'light': dict(text='#6a7385', strong='#2c3442', dot='#3fa8a2', ring='#3fa8a2')}


def render(theme, now):
    T = THEMES[theme]
    when = now.strftime('%-I %p')
    phase = 'night' if not (5 <= now.hour < 20) else 'dawn' if now.hour < 8 else 'day' if now.hour < 17 else 'dusk'
    parts = [(when, T['strong']), ('in Arlington, TX', T['text'])]
    from PIL import ImageFont
    f = ImageFont.truetype(fonts.SEMI(), 10)
    widths = [int(f.getlength(s) + .3 * len(s)) + 5 for s, _ in parts]   # +5: a space between parts
    x = W // 2 - (sum(widths) + 10) // 2 + 10
    L = Layer()
    for (s, c), w in zip(parts, widths):
        pixel_text(L, s, fonts.SEMI(), 10, x, 3, c, tracking=0.3)
        x += w
    dx = W // 2 - (sum(widths) + 10) // 2 + 2
    dot = Layer()
    for (ix, iy) in ((0, 0), (1, 0), (0, 1), (1, 1), (-1, 0), (2, 0), (-1, 1), (2, 1), (0, -1), (1, -1), (0, 2), (1, 2)):
        dot.set(dx + ix, 6 + iy, T['dot'])
    ring = Layer()
    for (ix, iy) in ((-2, 0), (3, 0), (-2, 1), (3, 1), (0, -2), (1, -2), (0, 3), (1, 3), (-1, -1), (2, -1), (-1, 2), (2, 2)):
        ring.set(dx + ix, 6 + iy, T['ring'])
    css = ('@keyframes pulse{0%{opacity:.9}70%{opacity:0}100%{opacity:0}}.pr{animation:pulse 2.4s ease-out infinite}'
           '@keyframes breathe{0%,100%{opacity:1}50%{opacity:.55}}.pd{animation:breathe 2.4s ease-in-out infinite}')
    body = ring.svg('class="pr"') + dot.svg('class="pd"') + L.svg()
    return svg_doc(W, H, body, style=css, title='%s in Arlington, TX' % when)


def main(now=None):
    import datetime as dt
    from zoneinfo import ZoneInfo
    now = now or dt.datetime.now(ZoneInfo('America/Chicago'))
    for th in THEMES:
        svg = render(th, now)
        open('../assets/clock-%s.svg' % th, 'w').write(svg)


if __name__ == '__main__':
    main()
