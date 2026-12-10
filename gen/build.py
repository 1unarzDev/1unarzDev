"""Render the README art and point it at the phase matching Arlington, TX time.

  python build.py          live: re-render the seabed from ../data/contrib.json, then swap phases
  python build.py swap     only copy hero/deep-<phase>.svg -> hero/deep.svg (stdlib only)
  python build.py all      full rebuild of every asset (needs the fonts named in the modules)
  python build.py <mode> <phase>   force a phase (dawn/day/dusk/night)

The GitHub Action runs `live` hourly; the hero art is static per phase, so only
the seabed (contributions + its HUD clock) and the clock line are re-rendered.
"""
import datetime as dt, os, shutil, sys
from zoneinfo import ZoneInfo

DEFAULT_STYLE = 'wire'
PHASES = ('dawn', 'day', 'dusk', 'night')
ORDER = [('dawn', 5, 8), ('day', 8, 17), ('dusk', 17, 20)]


def phase_now():
    h = dt.datetime.now(ZoneInfo('America/Chicago')).hour
    for name, a, b in ORDER:
        if a <= h < b:
            return name
    return 'night'


def render_deep():
    import deep3, clock
    clock.main()                 # the hour in Arlington, under the title
    import music
    if os.path.exists("../data/music.json"):
        music.main()             # on repeat, from stats.fm
    cal = deep3.load_calendar()
    for ph in PHASES:
        open('../assets/deep-%s.svg' % ph, 'w').write(deep3.render(ph, cal))


def render_all():
    import hero2, title, footer, cards, stack, schemes
    schemes.apply_live()
    import hanko  # noqa: F401  (renders on import)
    title.main()
    footer.main()
    cards.main()
    stack.main()
    for ph in hero2.PH:
        for st in hero2.STYLES:
            open('../assets/hero-%s-%s.svg' % (ph, st), 'w').write(hero2.render(ph, 'dither', st))
        shutil.copy('../assets/hero-%s-%s.svg' % (ph, DEFAULT_STYLE), '../assets/hero-%s.svg' % ph)
    render_deep()


def swap(ph):
    for part in ('hero', 'deep'):
        shutil.copy('../assets/%s-%s.svg' % (part, ph), '../assets/%s.svg' % part)
    print('phase:', ph)


def main(mode='live', force=None):
    if mode == 'all':
        render_all()
    elif mode == 'live':
        render_deep()
    elif mode != 'swap':
        sys.exit(__doc__)
    swap(force or phase_now())


if __name__ == '__main__':
    main(*sys.argv[1:3])
